"""Bounded reference discovery. No generator metadata in analyze()."""

from collections import Counter
from functools import lru_cache
import time
from strukturkosten import Family, require, gates, rankings, question


def catalog(bd, x, y, kind):
    w = len(x)
    a = bd.app
    if kind in ("sub", "add", "xor", "and", "or", "zero", "lt", "eq"):
        return tuple(bd.reference(kind, x, y, w))
    if kind == "neg_x":
        return tuple(bd.reference("sub", [0] * w, x, w))
    if kind == "not_x":
        return tuple(a(6, 1, t) for t in x)
    if kind == "not_xor":
        return tuple(a(9, i, j) for i, j in zip(x, y))
    if kind == "shl_x":
        return (0, *x[:-1])
    if kind == "ror_x":
        return (*x[1:], x[0])
    if kind == "mux":
        return tuple(a(14, a(8, x[0], i), a(2, x[0], j)) for i, j in zip(x, y))
    if kind == "affine":
        return tuple(
            a(6, a(6, i, j), 1 if k == 0 else x[k - 1])
            for k, (i, j) in enumerate(zip(x, y))
        )
    if kind == "sparse":
        return tuple(a(6, i, a(8, y[k], x[(k + 1) % w])) for k, i in enumerate(x))
    if kind == "gate_mix":
        return tuple(
            a(6, a(8, i, j), x[(k + 1) % w]) for k, (i, j) in enumerate(zip(x, y))
        )
    if kind == "add_flip":
        v = bd.add(x, y, w)
        return (a(6, v[0], 1), *v[1:])
    raise ValueError("unsupported operation")


def evaluate(kind, x, y, w):
    m = (1 << w) - 1
    r = (x >> 1) | ((x & 1) << (w - 1))
    return {
        "add": x + y,
        "sub": x - y,
        "xor": x ^ y,
        "or": x | y,
        "and": x & y,
        "zero": 0,
        "lt": int(x < y),
        "eq": int(x == y),
        "neg_x": -x,
        "not_x": ~x,
        "not_xor": ~(x ^ y),
        "shl_x": x << 1,
        "ror_x": r,
        "mux": x if x & 1 else y,
        "affine": x ^ y ^ (x << 1) ^ 1,
        "sparse": x ^ (y & r),
        "gate_mix": (x & y) ^ r,
        "add_flip": (x + y) ^ 1,
    }[kind] & m


def summarize_mask(D, bd, order, c, f):
    w = len(f)
    d = [bd.app(6, i, j) for i, j in zip(c, f)]
    hist, work = D.histogram(bd, d, order)
    lengths = Counter()
    for m, (n, _) in hist.items():
        lengths[(m & ~(m << 1)).bit_count()] += n
    # Carry is explicit. Interpret modular subtraction in one extra bit.
    sub = bd.add(list(c) + [0], [bd.app(6, x, 1) for x in f] + [1], w + 1, 1)
    numeric, _ = D.histogram(bd, sub, order)
    signed = sorted(
        [m if m < 1 << w else m - (1 << (w + 1)), n] for m, (n, _) in numeric.items()
    )
    return dict(
        masks=sorted([m, n] for m, (n, _) in hist.items()),
        runs=sorted([k, v] for k, v in lengths.items()),
        numeric=signed,
        states=work,
    )


def analyze(D, Ref, raw, outputs, plan, times=None):
    net, pins, _ = D.E.normalize(raw, outputs)
    layouts, responses, extra, missing = Ref.layouts(D, net, pins, outputs)
    order = [t for pair in layouts[0] for t in pair]
    n = len(pins)
    w = n // 2
    bd = D.R.BDD(cap=plan["budgets"]["bdd_nodes"])
    wires = gates(bd, order, net)
    bit = bd.wires(net, order)
    c = tuple(wires[t] for t in outputs)
    family = Family(bd, bd.cap)
    classes = {}
    for i, layout in enumerate(layouts):
        for swap in range(2):
            x = [bit(t[swap]) for t in layout]
            y = [bit(t[1 - swap]) for t in layout]
            for kind in plan["word"]:
                roots = catalog(bd, x, y, kind)
                classes.setdefault(roots, []).append([i, swap, kind])

    @lru_cache(None)
    def count(t, k=0):
        if t < 2:
            return t << (n - k)
        j, a, b = bd.nodes[t]
        return (count(a, j + 1) + count(b, j + 1)) << (j - k)

    def check_point(active):
        s = set(active)
        vals = {t: int(t in s) for t in order}
        g, mp = D.E.renumber(net, order)
        v = [0] + [vals[t] for t in order]
        for op, a, b in g.values():
            v.append(op >> (2 * v[a] + v[b]) & 1)
        result = sum(v[mp[t]] << i for i, t in enumerate(outputs))
        refs = []
        for labels in classes.values():
            i, swap, kind = labels[0]
            x, y = [
                sum(vals[p[j]] << k for k, p in enumerate(layouts[i]))
                for j in (swap, 1 - swap)
            ]
            refs.append(evaluate(kind, x, y, w))
        return result, refs

    total = 1 << n
    observed_set = set(wires.values())
    rows = []
    for idx, (f, labels) in enumerate(classes.items()):
        start = time.perf_counter()
        diff = 0
        d = tuple(bd.app(6, a, b) for a, b in zip(c, f))
        for t in d:
            diff = bd.app(14, diff, t)
        dist = count(diff)
        witness = None
        if dist:
            active = sorted(p for p, b in bd.counterexample(diff, order).items() if b)
            got, pred = check_point(active)
            require(got != pred[idx], "failed scalar witness")
            witness = dict(active=active, got=got, expected=pred[idx])
        r = family.cost(f, d, c)
        # Shared structure compared with the observed network. Structural
        # correspondence is restricted to exact Boolean wire matches.
        r.update(
            labels=labels,
            wire_matches=sum(t in observed_set for t in f),
            distance=dist,
            affected=sum(t != 0 for t in d),
            flips=sum(count(t) for t in d),
            witness=witness,
            verdict="COUNTEREXAMPLE" if dist else "PROVED",
        )
        rows.append(r)
        if times is not None:
            times.append(round(1000 * (time.perf_counter() - start), 3))
    best = min(r["distance"] for r in rows)
    winners = [i for i, r in enumerate(rows) if r["distance"] == best]
    ids = {
        tuple(label): i for i, labels in enumerate(classes.values()) for label in labels
    }
    groups = [
        [ids[j, 0, "eq"], ids[j, 0, "lt"], ids[j, 1, "lt"]] for j in range(len(layouts))
    ]
    q = question(
        bd, order, list(classes), c, plan["budgets"]["question_probes"], groups
    )
    got, refs = check_point(q["active"])
    require(
        got == q["observed"] and q["reference_values"] == refs, "minimax diagnostic"
    )
    # Output C once. Replay reconstructs every reference and residual.
    # Bind the full common forest too, without storing redundant subgraphs.
    import hashlib
    import json

    roots = (
        list(c)
        + [t for f in classes for t in f]
        + [bd.app(6, u, v) for f in classes for u, v in zip(c, f)]
    )
    forest = D.compress(bd, roots, order, list(range(1, n + 1)))
    encoded = json.dumps(forest, separators=(",", ":")).encode("ascii")
    observed = D.compress(bd, list(c), order, list(range(1, n + 1)))
    add = [
        (i, f)
        for i, (f, labels) in enumerate(classes.items())
        if any(k == "add" for _, _, k in labels)
    ]
    comparisons = []
    for i, f in add:
        if i not in winners:
            continue
        try:
            mask = summarize_mask(D, bd, order, c, f)
            require(
                sum(k for m, k in mask["masks"] if m) == rows[i]["distance"],
                "histogram",
            )
            comparisons.append([i, mask])
        except D.R.Limit as e:
            comparisons.append([i, dict(status="RESOURCE_LIMIT", reason=str(e))])
    queries = []
    if len(add) > 1:
        for j in extra:
            got, refs = check_point([j])
            queries.append(
                dict(active=[j], observed=got, answers=[[i, refs[i]] for i, _ in add])
            )
    return dict(
        status="UNIQUE_IN_CATALOG" if len(winners) == 1 else "AMBIGUOUS_IN_CATALOG",
        layouts=layouts,
        one_hot=responses,
        missing=missing,
        winners=winners,
        distance=best,
        rows=rows,
        total=total,
        metrics=rankings(rows, total, plan["budgets"]["weight_ratios"]),
        bdd_created=len(bd.nodes),
        apply=len(bd.cache),
        zdd_created=len(family.nodes),
        question=q,
        pin_queries=queries,
        forest=observed,
        mask_statistics=comparisons,
        full_forest=dict(
            nodes=len(forest["nodes"]),
            bytes=len(encoded),
            sha256=hashlib.sha256(encoded).hexdigest(),
        ),
    )
