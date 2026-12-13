"""Exact catalog for high product bits using a proved V4 cut and interval counts."""

from collections import Counter
from functools import lru_cache


LABELS = (
    "target",
    "adjacent_lower",
    "adjacent_upper",
    "not_target",
    "zero",
    "one",
    "lsb_x",
    "lsb_y",
    "xor_lsb",
    "and_lsb",
    "lt",
)


def floor_sum(n, m, a, b):
    """Sum floor((a*i+b)/m) over 0 <= i < n by Euclidean reciprocity."""
    if min(n, a, b) < 0 or m <= 0:
        raise ValueError("floor_sum domain")
    total = 0
    while True:
        q, a = divmod(a, m)
        r, b = divmod(b, m)
        total += q * n * (n - 1) // 2 + r * n
        # Count positive horizontal levels under the residual line. For
        # h=1..t the contribution is n-ceil((m*h-b)/a). Reverse h=t-i.
        t, c = divmod(a * n + b, m)
        if not t:
            return total
        n, m, a, b = t, a, m, c


def bit_count(n, a, b, j):
    m = 1 << j
    return floor_sum(n, m, a, b) - 2 * floor_sum(n, 2 * m, a, b)


@lru_cache(maxsize=12)
def product_rows(w, j):
    """Number of ones at position j in each product row."""
    size = 1 << w
    return tuple(bit_count(size, x, 0, j) for x in range(size))


def scalar_formulas(x, y, k):
    p = x * y
    target = (p >> k) & 1
    return (
        target,
        (p >> (k - 1)) & 1,
        (p >> (k + 1)) & 1,
        1 - target,
        0,
        1,
        x & 1,
        y & 1,
        (x ^ y) & 1,
        (x & y) & 1,
        int(x < y),
    )


def exhaustive(D, net, bus, out, k):
    """Evaluate every gate bit-parallel, then the eleven formulas scalarly."""
    w = len(bus) // 2
    size = 1 << w
    count = size * size
    mask = (1 << count) - 1
    g, idx = D.E.renumber(net, bus)
    values = [0]
    for level in range(2 * w):
        half = 1 << level
        values.append((mask // ((1 << half) + 1)) << half)
    for op, a, b in g.values():
        truth = 0
        for u in range(4):
            if op >> u & 1:
                left = values[a] if u & 2 else mask ^ values[a]
                right = values[b] if u & 1 else mask ^ values[b]
                truth |= left & right
        values.append(truth)
    actual = values[idx[out]].to_bytes((count + 7) // 8, "little")
    d = [0] * len(LABELS)
    for i in range(count):
        z = actual[i // 8] >> (i % 8) & 1
        for col, t in enumerate(scalar_formulas(i % size, i // size, k)):
            d[col] += t ^ z
    return d


def residual_checker(D, diagram, bus):
    """Check each row against the original interleaved V4 proof diagram.

    Only X coordinates are fixed. At a Y node the two child masses, counted
    over all Y, are averaged since neither child can depend on that bit.
    A mass check plus every minority witness proves the exception set.
    """
    w = len(bus) // 2
    size = 1 << w
    (root,) = diagram["roots"]
    pos = {pin: i for i, pin in enumerate(bus)}
    nodes = [None, None] + [(pos[pin], a, b) for pin, a, b in diagram["nodes"]]

    def check(x, bg, flips):
        masses = [0, size]
        for j, a, b in nodes[2:]:
            if j < w:
                masses.append(masses[b if x >> j & 1 else a])
            else:
                masses.append((masses[a] + masses[b]) // 2)
        D.need(masses[root] == (size - len(flips) if bg else len(flips)), "row mass")
        for y in flips:
            point = x + (y << w)
            t = root
            while t > 1:
                j, a, b = nodes[t]
                t = b if point >> j & 1 else a
            D.need(t != bg, "row exception")

    return check


def independent_row(size, x, k, p, bg, flips):
    # For adjacent bits j-1 and j their XOR is bit j of xy+2**(j-1).
    # The odd-Y progression uses y=2i+1. The complement of X<Y is y<=x.
    lo = bit_count(size, x, 1 << (k - 1), k)
    hi = bit_count(size, x, 1 << k, k + 1)
    odd = bit_count(size // 2, 2 * x, x, k)
    triangle = bit_count(x + 1, x, 0, k)
    parity = p + size // 2 - 2 * odd
    row = [
        0,
        lo,
        hi,
        size,
        p,
        size - p,
        size - p if x & 1 else p,
        parity,
        size - parity if x & 1 else parity,
        parity if x & 1 else p,
        size - 1 - x - p + 2 * triangle,
    ]
    if bg:
        row = [size - d for d in row]
    for y in flips:
        v = scalar_formulas(x, y, k)
        before = v[0] ^ bg
        for i, z in enumerate(v):
            row[i] += 1 if z == before else -1
    return row


def residual_rows(D, net, ref, out, bus):
    # Re-order the diagram so that the shorter description is on the outside.
    # Choose the cheaper of approximating each row by zero and by one, then
    # preserve the entire exception set. No labeling from a generator is used.
    n = len(bus)
    w = n // 2
    bd = D.R.BDD(cap=60000)
    cut = dict(net)
    cut[ref["cut"]] = (0, bus[0], bus[1])
    root = bd.wires(cut, bus)(out)

    @lru_cache(None)
    def cnt(t, k):
        if t < 2:
            return t << (n - k)
        j, a, b = bd.nodes[t]
        return (cnt(a, j + 1) + cnt(b, j + 1)) << (j - k)

    @lru_cache(None)
    def minority(t, k):
        j, a, b = bd.nodes[t]
        if j >= w:
            count = cnt(t, w)
            return min(count, (1 << w) - count) << (w - k)
        return (minority(a, j + 1) + minority(b, j + 1)) << (j - k)

    return minority(root, 0), bd, root, cnt


def split_tree(queries, indices):
    """Use only the realizable signatures. Optimal if the binary bound is met."""
    if len(indices) == 1:
        return dict(index=indices[0], depth=0)

    def score(entry):
        votes = entry[3]
        count = sum(votes[i] for i in indices)
        return max(count, len(indices) - count), entry[1], entry[2]

    selected = min(queries, key=score)
    if score(selected)[0] >= len(indices):
        raise ValueError("indistinguishable classes")
    children = [
        split_tree(queries, [i for i in indices if selected[3][i] == a])
        for a in range(2)
    ]
    return dict(
        active=selected[2],
        depth=1 + max(t["depth"] for t in children),
        branches=children,
    )


def macro(name):
    # Fixed arithmetic representation with one word product P, a residual E
    # (ROBDD) and scalar XOR. P[k-1],P[k],P[k+1] are taps, not extra products.
    expr = {
        "target": ["P"],
        "adjacent_lower": ["L"],
        "adjacent_upper": ["H"],
        "not_target": ["P", "1"],
        "zero": [],
        "one": ["1"],
        "lsb_x": ["X"],
        "lsb_y": ["Y"],
        "xor_lsb": ["X", "Y"],
        "and_lsb": ["A"],
        "lt": ["T"],
    }
    f = expr[name]
    d = sorted(set(f) ^ {"P", "E"})
    return dict(
        F=f,
        D=d,
        word_mul=1,
        used_taps=len((set(f) | set(d)) & {"P", "L", "H"}),
        separate_mul=sum(bool(set(s) & {"P", "L", "H"}) for s in (f, d)),
        residuals=1,
        xors=sum(max(0, len(s) - 1) for s in (f, d)),
        scalar_and=int("A" in f),
        word_less=int("T" in f),
        references=len(f) + len(d),
    )


def compare(D, raw, outputs, plan):
    proof = D.solve(raw, outputs)
    D.replay(raw, outputs, proof)
    ref = proof["reference"]
    pins = ref["pins"]
    k = ref["offset"]
    w = len(pins) // 2
    size = 1 << w
    D.need(2 <= k <= 2 * w - 2 and w <= 16 and ref["kind"] == "mul", "product scope")
    net, _, _ = D.E.normalize(raw, outputs)
    options = []
    for bus in (pins, pins[w:] + pins[:w]):
        options.append((*residual_rows(D, net, ref, outputs[0], bus), bus))
    minor, bd, root, cnt, bus = min(options, key=lambda o: (o[0], o[-1]))
    if minor > plan["budgets"]["anf_terms"]:
        raise D.R.Limit("row exceptions")
    width = 1 << (k - 1)

    def vector(q, i, j, lt):
        return (
            (q >> 1) & 1,
            q & 1,
            (q >> 2) & 1,
            1 - ((q >> 1) & 1),
            0,
            1,
            i,
            j,
            i ^ j,
            i & j,
            lt,
        )

    kinds = plan["product"]
    D.need(tuple(kinds) == LABELS, "product label order")
    marginal = [product_rows(w, j) for j in (k, k - 1, k + 1)]
    independent = [0] * len(LABELS)
    check_row = residual_checker(D, proof["diagram"], bus)
    # Cells have constant three-bit product window, operand parity and comparison.
    cells = Counter()
    examples = {}
    intervals = 0
    exc_count = 0

    def exceptions(t, level, y, background):
        if t < 2 and t == background:
            return
        if level == 2 * w:
            yield y
            return
        j, a, b = bd.nodes[t]
        yield from exceptions(a if j == level else t, level + 1, y, background)
        yield from exceptions(
            b if j == level else t, level + 1, y + (1 << (level - w)), background
        )

    for x in range(size):
        t = root
        while t > 1:
            j, a, b = bd.nodes[t]
            if j >= w:
                break
            t = b if x >> j & 1 else a
        count = cnt(t, w)
        bg = int(2 * count > size)
        flips = set(exceptions(t, w, 0, bg)) if count not in (0, size) else set()
        exc_count += len(flips)
        check_row(x, bg, flips)
        for i, d in enumerate(independent_row(size, x, k, marginal[0][x], bg, flips)):
            independent[i] += d
        low = 0
        while low < size:
            intervals += 1
            if intervals > plan["budgets"]["interval_steps"]:
                raise D.R.Limit("interval budget")
            q = x * low // width
            end = min(
                size,
                ((q + 1) * width + x - 1) // x if x else size,
                x + 1 if low <= x else size,
            )
            for y in range(low, min(low + 2, end)):
                key = (q & 7, x & 1, y & 1, int(low > x), bg)
                cells[key] += (end - y + 1) // 2
                if key not in examples:
                    yy = y
                    while yy < end and yy in flips:
                        yy += 2
                    if yy < end:
                        examples[key] = (x, yy)
            low = end
        for y in flips:
            pre = ((x * y // width) & 7, x & 1, y & 1, int(y > x))
            cells[pre + (bg,)] -= 1
            cells[pre + (1 - bg,)] += 1
            examples[pre + (1 - bg,)] = (x, y)
    D.need(
        exc_count == minor
        and sum(cells.values()) == size**2
        and min(cells.values()) >= 0,
        "cell mass",
    )
    hist = Counter()
    signatures = []
    for key, count in sorted(cells.items()):
        if not count:
            continue
        q, i, j, lt, flip = key
        v = vector(q, i, j, lt)
        actual = v[0] ^ flip
        hist[flip] += count
        signatures.append((v, actual, count, examples[key]))
    D.need(hist[1] == proof["different"], "cut count mismatch")
    ones = {label: sum(row) for label, row in zip(LABELS[:3], marginal, strict=True)}
    for i, name in enumerate(LABELS[:3]):
        D.need(
            ones[name] == sum(v[i] * c for v, _, c, _ in signatures), "product bit mass"
        )
    # Prove distinctness extensionally. Equivalent labels share one class.
    classes = {}
    for col, name in enumerate(kinds):
        sig = tuple(v[col] for v, _, _, _ in signatures)
        classes.setdefault(sig, []).append(name)

    def active(x, y):
        return sorted(t for i, t in enumerate(bus) if (x | (y << w)) >> i & 1)

    results = []
    for sig, names in classes.items():
        differences = [
            (point, z, val, c)
            for z, (_, val, c, point) in zip(sig, signatures)
            if z != val
        ]
        d = sum(t[-1] for t in differences)
        witness = None
        if differences:
            (x, y), z, val, _ = differences[0]
            m = x | (y << w)
            g, p = D.E.renumber(net, bus)
            a = [0] + [(m >> i) & 1 for i in range(2 * w)]
            for op, u, v in g.values():
                a.append(op >> (2 * a[u] + a[v]) & 1)
            D.need(a[p[outputs[0]]] == val and z != val, "counterexample")
            witness = dict(active=active(x, y), expected=z, observed=val)
        costs = [macro(name) for name in names]
        for cost in costs:
            for (v, actual, _, _), expected in zip(signatures, sig):
                terms = dict(
                    zip("PLH", v[:3]), E=actual ^ v[0], X=v[6], Y=v[7], A=v[9], T=v[10]
                )
                terms["1"] = 1
                f_value, d_value = [
                    sum(terms[t] for t in cost[field]) % 2 for field in ("F", "D")
                ]
                D.need(
                    f_value == expected and f_value ^ d_value == actual,
                    "arithmetic taps",
                )
        results.append(dict(labels=names, d=d, witness=witness, macro=costs))
    distances = dict(zip(LABELS, independent, strict=True))
    D.need(
        distances == {n: r["d"] for r in results for n in r["labels"]},
        "floor_sum distances",
    )
    if w <= 8:
        D.need(
            exhaustive(D, net, bus, outputs[0], k) == independent,
            "exhaustive distances",
        )
    audit = dict(
        method="euclidean_floor_sum",
        product_ones=ones,
        distances=distances,
        residual_rows_checked=size,
        exhaustive_assignments=size**2 if w <= 8 else 0,
    )
    best = min(r["d"] for r in results)
    winners = [r["labels"] for r in results if r["d"] == best]
    # Minimize the largest answer bucket over the full realized signature set.
    queries = []
    for i, (_, val, _, (x, y)) in enumerate(signatures):
        votes = [s[i] for s in classes]
        queries.append(
            (
                max(sum(votes), len(votes) - sum(votes)),
                x.bit_count() + y.bit_count(),
                active(x, y),
                votes,
                val,
            )
        )
    worst, _, ask, votes, seen = min(queries)
    tree = split_tree(queries, list(range(len(classes))))
    bound = (len(classes) - 1).bit_length()
    D.need(tree["depth"] >= bound, "binary depth")
    from strukturkosten import reachable, pareto

    metrics = [
        "d",
        "word_mul",
        "residuals",
        "scalar_and",
        "word_less",
        "used_taps",
        "xors",
        "references",
    ]
    front = pareto([dict(d=row["d"], **row["macro"][0]) for row in results], metrics)
    return dict(
        status="UNIQUE_IN_CATALOG" if len(winners) == 1 else "AMBIGUOUS_IN_CATALOG",
        bus=bus,
        offset=k,
        cut=ref["cut"],
        proof=ref["proof"],
        distance=best,
        winners=winners,
        measured=hist[1],
        rows=size,
        total=size**2,
        intervals=intervals,
        exceptions=minor,
        cells=len(signatures),
        classes=results,
        question=dict(
            active=ask,
            predictions=votes,
            largest_group=worst,
            observed=seen,
            independent_answer="REQUIRED",
            domain="all",
        ),
        adaptive=tree,
        depth_lower_bound=bound,
        optimal_depth=tree["depth"] == bound,
        macro_profile=dict(
            residual_nodes=len(reachable(bd.nodes, [root])),
            objectives=metrics,
            front=front,
        ),
        crosscheck=audit,
        cell_certificate=[list(key) + [v] for key, v in sorted(cells.items()) if v],
    )
