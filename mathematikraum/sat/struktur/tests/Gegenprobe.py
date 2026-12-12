"""HALVETH V5.1 independent catalog and ANF check.

Usage: python3 -B Gegenprobe.py ../run/result.json
Writes a new receipt to stdout only. Requires no project modules.
The supplied forests are inputs to this check. CNF provenance, V4 proof
reconstruction and access to a correct external oracle are separate.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("ascii")
    ).hexdigest()


def catalog(op, a, b, w):
    mask = (1 << w) - 1

    def rot(x):
        return (x // 2) | ((x % 2) << (w - 1))

    return {
        "add": a + b,
        "xor": a ^ b,
        "or": a | b,
        "and": a & b,
        "zero": 0,
        "sub": a - b,
        "neg_x": -a,
        "not_x": ~a,
        "not_xor": ~(a ^ b),
        "lt": int(a < b),
        "eq": int(a == b),
        "shl_x": a * 2,
        "ror_x": rot(a),
        "mux": a if a & 1 else b,
        "affine": a ^ b ^ (a * 2) ^ 1,
        "sparse": a ^ (b & rot(a)),
        "gate_mix": (a & b) ^ rot(a),
        "add_flip": (a + b) ^ 1,
    }[op] & mask


def pred(row, v, active):
    ans = set()
    for j, u, kind in row["labels"]:
        layout = v["layouts"][j]
        a, b = [
            sum(1 << bit for bit, pair in enumerate(layout) if pair[p] in active)
            for p in (u, 1 - u)
        ]
        ans.add(catalog(kind, a, b, len(layout)))
    require(len(ans) == 1, "word aliases")
    return ans.pop()


def actual(v, active):
    wires = [0, 1]
    for k, left, right in v["forest"]["nodes"]:
        wires.append(wires[right if k in active else left])
    return sum(wires[root] << i for i, root in enumerate(v["forest"]["roots"]))


def product(row, v, active):
    pins = v["bus"]
    w = len(pins) // 2
    x, y = [
        sum(1 << j for j, p in enumerate(group) if p in active)
        for group in (pins[:w], pins[w:])
    ]
    p = x * y
    k = v["offset"]
    values = dict(
        target=(p >> k) & 1,
        adjacent_lower=(p >> (k - 1)) & 1,
        adjacent_upper=(p >> (k + 1)) & 1,
        not_target=1 - ((p >> k) & 1),
        zero=0,
        one=1,
        lsb_x=x & 1,
        lsb_y=y & 1,
        xor_lsb=(x ^ y) & 1,
        and_lsb=x & y & 1,
        lt=int(x < y),
    )
    ans = {values[label] for label in row["labels"]}
    require(len(ans) == 1, "product aliases")
    return ans.pop()


def trichotomy(v):
    """Two zero outputs per disjoint comparison triple, plus the zero class."""
    groups = v["question"]["comparison_classes"]
    labels = [set(map(tuple, row["labels"])) for row in v["rows"]]
    zeros = [
        i for i, row in enumerate(labels) if any(label[2] == "zero" for label in row)
    ]
    require(
        len(zeros) == 1 and len(groups) == len(v["layouts"]), "zero or comparison count"
    )
    indices = set(zeros)
    for j, (eq, lt, gt) in enumerate(groups):
        require(
            (j, 0, "eq") in labels[eq]
            and (j, 0, "lt") in labels[lt]
            and (j, 1, "lt") in labels[gt],
            "trichotomy",
        )
        indices.update([eq, lt, gt])
    require(len(indices) == 1 + 3 * len(groups), "overlapping comparisons")
    return 1 + 2 * len(groups)


def tree_check(v, is_product):
    q = v["question"]
    if is_product:
        root = v["adaptive"]
        rows = v["classes"]
        oracle = product
        pins = v["bus"]
        bucket = (len(rows) + 1) // 2
        floor = (len(rows) - 1).bit_length()
        reported = v
    else:
        root = q["adaptive"]
        rows = v["rows"]
        oracle = pred
        pins = [p for pair in v["layouts"][0] for p in pair]
        require(
            all(
                sorted(pins) == sorted(p for pair in layout for p in pair)
                for layout in v["layouts"]
            ),
            "word interface",
        )
        bucket = trichotomy(v)
        # Those remaining in the zero bucket always give binary answers.
        floor = 1 + (bucket - 1).bit_length()
        reported = q
        require(
            q["lower_bound"] == bucket and q["scope"] == "global_minimax",
            "word minimax",
        )
    require(len(set(pins)) == len(pins), "duplicate input")
    require(
        root["active"] == q["active"] and q["independent_answer"] == "REQUIRED",
        "question source",
    )
    first = [oracle(row, v, q["active"]) for row in rows]
    require(
        first == q["predictions" if is_product else "reference_values"], "first query"
    )
    require(
        max(Counter(first).values()) == bucket == q["largest_group"], "first bucket"
    )
    paths = {}

    def walk(node, items, answers):
        if "index" in node:
            require(node["depth"] == 0 and items == [node["index"]], "isolated class")
            paths[items[0]] = answers
            return 0
        active = node["active"]
        require(
            set(active) <= set(pins) and len(active) == len(set(active)), "query pins"
        )
        by_answer = {}
        for i in items:
            by_answer.setdefault(oracle(rows[i], v, active), []).append(i)
        children = (
            dict(enumerate(node["branches"])) if is_product else dict(node["branches"])
        )
        require(
            len(children) == len(node["branches"])
            and children.keys() == by_answer.keys()
            and len(children) > 1,
            "branch coverage",
        )
        depth = 1 + max(
            walk(children[a], part, answers + [a]) for a, part in by_answer.items()
        )
        require(node["depth"] == depth, "declared depth")
        return depth

    depth = walk(root, list(range(len(rows))), [])
    require(
        len(paths) == len(rows)
        and depth == floor == reported["depth_lower_bound"]
        and reported["optimal_depth"],
        "optimal tree",
    )
    record = dict(
        classes=len(rows),
        paths=len(paths),
        depth=depth,
        bucket=bucket,
        path_sha256=digest([paths[i] for i in range(len(rows))]),
    )
    if not is_product:
        node = root
        log = []
        while "index" not in node:
            observed = actual(v, node["active"])
            if not log:
                require(observed == q["observed"], "first observation")
            log.append(observed)
            branches = dict(node["branches"])
            if observed not in branches:
                record["observed_C"] = dict(
                    status="OUTSIDE_BRANCH",
                    step=len(log),
                    observed=log,
                    active=node["active"],
                    allowed=sorted(branches),
                )
                break
            node = branches[observed]
        else:
            record["observed_C"] = dict(
                status="LEAF", observed=log, index=node["index"]
            )
    return record


def transform(v, w):
    n = 1 << (2 * w)
    allmask = (1 << n) - 1
    for i in range(2 * w):
        shift = 1 << i
        low_mask = allmask // ((1 << shift) + 1)
        v ^= (v & low_mask) << shift
    result = set()
    while v:
        a = v & (-v)
        result.add(a.bit_length() - 1)
        v -= a
    return result


def anns(vec, w):
    tab = [bytearray(1 << (2 * w - 3)) for _ in range(w)]
    for i, x in enumerate(vec):
        for j, arr in enumerate(tab):
            arr[i // 8] |= ((x >> j) & 1) << (i % 8)
    return [transform(int.from_bytes(b, "little"), w) for b in tab]


def construct(groups):
    pool = {}

    def rec(g):
        if not g:
            return 0
        if len(g) == 1 and 0 in g:
            return 1
        lead = min(m & -m for m in g if m)
        a = rec({m for m in g if not (m & lead)})
        b = rec({m ^ lead for m in g if m & lead})
        return pool.setdefault((lead, a, b), len(pool) + 2)

    for g in groups:
        rec(g)
    return len(pool), sum(a != 0 for _, a, b in pool), sum(b != 1 for _, a, b in pool)


def product_count(g):
    return sum(m.bit_count() >= 2 for m in g)


def small_costs(v):
    """Expand all 2^16 assignments and transform truth tables by Mobius XOR."""
    pins = [p for pair in v["layouts"][0] for p in pair]
    require(len(pins) == 16 and len(v["layouts"]) == 1, "small layout")
    n = 1 << len(pins)
    w = 8
    cmasks = [0, (1 << n) - 1]
    for k, left, right in v["forest"]["nodes"]:
        shift = 1 << pins.index(k)
        low = cmasks[1] // ((1 << shift) + 1)
        cmasks.append((cmasks[left] & low) | (cmasks[right] & (low << shift)))
    cs = [transform(cmasks[t], w) for t in v["forest"]["roots"]]
    require(len(cs) == w, "small word width")
    numbers = [sum(((i >> (2 * k)) & 1) << k for k in range(w)) for i in range(n)]
    observed = [0] * n
    for bit, root in enumerate(v["forest"]["roots"]):
        raw = cmasks[root].to_bytes(n // 8, "little")
        for i in range(n):
            observed[i] |= ((raw[i // 8] >> (i % 8)) & 1) << bit
    checks = []
    for row in v["rows"]:
        idx, s, kind = row["labels"][0]
        require(idx == 0 and s in (0, 1), "small word ordering")
        answers = [
            catalog(kind, numbers[i >> s], numbers[i >> (1 - s)], w) for i in range(n)
        ]
        fs = anns(answers, w)
        ds = [f ^ c for f, c in zip(fs, cs, strict=True)]
        u = set.union(*fs, *ds)
        closure = set()
        for m in u:
            while m:
                closure.add(m)
                m &= m - 1
        nodes, xors, ands = construct(fs + ds)
        exact = dict(
            lower_products=product_count(set.union(*cs)),
            products=product_count(u),
            prefix_AND=product_count(closure),
            sum_XOR=sum(max(0, len(t) - 1) for t in fs + ds),
            factor_nodes=nodes,
            factor_XOR=xors,
            factor_AND=ands,
            references=sum(map(len, fs + ds)),
            distance=sum(c != f for c, f in zip(observed, answers, strict=True)),
            flips=sum(
                (c ^ f).bit_count() for c, f in zip(observed, answers, strict=True)
            ),
        )
        for key, val in exact.items():
            require(int(row[key]) == val, "direct cost mismatch: " + key)
        checks.append(exact)
    return dict(
        assignments=n,
        classes=len(checks),
        fields=sorted(checks[0]),
        verified_sha256=digest(checks),
    )


def run(raw):
    d = json.loads(raw)
    require(d["schema"] == "halveth.struktur.v5.1", "V5.1 required")
    words = {k: tree_check(v, False) for k, v in sorted(d["words"].items())}
    products = {k: tree_check(v, True) for k, v in sorted(d["products"].items())}
    costs = {k: small_costs(d["words"][k]) for k in ("case-061", "mix-case-061")}
    counts = dict(
        word_paths=sum(v["paths"] for v in words.values()),
        product_paths=sum(v["paths"] for v in products.values()),
        expanded_classes=sum(v["classes"] for v in costs.values()),
    )
    require(
        counts == dict(word_paths=359, product_paths=88, expanded_classes=56),
        "unexpected coverage",
    )
    outside = sorted(
        k for k, v in words.items() if v["observed_C"]["status"] == "OUTSIDE_BRANCH"
    )
    require(outside == ["ripple-shift", "ripple-two"], "observed C coverage")
    return dict(
        schema="halveth.v5.1.independent-catalog-check",
        status="PASS",
        counts=counts,
        input_sha256=hashlib.sha256(raw).hexdigest(),
        scope="Scalar catalog answers, word forest observations and two full 8-bit ANF checks. No independent CNF or intent claim.",
        observed_C_outside=outside,
        word_trees=words,
        product_trees=products,
        anf=costs,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("result", type=Path)
    args = parser.parse_args()
    with args.result.open("rb") as f:
        raw = f.read(8_000_001)
    require(len(raw) <= 8_000_000, "result size")
    print(json.dumps(run(raw), ensure_ascii=True, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
