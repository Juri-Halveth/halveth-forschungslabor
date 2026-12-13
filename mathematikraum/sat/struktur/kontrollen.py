"""Independent elementary controls for the symbolic cost and reference models."""

from strukturkosten import Family, require, values
from wort import catalog, evaluate, analyze


def mobius(v, n):
    bits = [(v >> i) & 1 for i in range(1 << n)]
    for j in range(n):
        for i in range(1 << n):
            if (i >> j) & 1:
                bits[i] ^= bits[i ^ (1 << j)]
    return {i for i, b in enumerate(bits) if b}


def run(D, Ref, plan):
    bd = D.R.BDD()
    s = Family(bd, 10000)

    def table(v, k=0, row=0):
        if k == 3:
            return (v >> row) & 1
        return bd.mk(k, table(v, k + 1, row), table(v, k + 1, row | (1 << k)))

    def unpack(t):
        if t < 2:
            return {0} if t else set()
        k, a, b = s.nodes[t]
        return unpack(a) | {m | (1 << k) for m in unpack(b)}

    roots = [table(v) for v in range(256)]
    ts = [s.convert(t) for t in roots]
    sets = [mobius(v, 3) for v in range(256)]
    for i, t in enumerate(ts):
        require(
            unpack(t) == sets[i] and s.restore(t) == roots[i], "independent transform"
        )
    for c in range(256):
        for f in range(256):
            d = c ^ f
            k = s.merge(ts[f], ts[d], True)
            require(
                s.merge(ts[c], ts[f]) == ts[d]
                and s.products(k) == sum(m.bit_count() >= 2 for m in sets[c] | sets[f]),
                "union counts",
            )
            require(
                len(sets[f]) + len(sets[d])
                == len(sets[c]) + 2 * len(sets[f] - sets[c]),
                "reference bound",
            )
    examples = []
    for f in (128, 0):
        r = s.cost([roots[f]], [roots[136 ^ f]], [roots[136]])
        examples.append(dict(f=f, d=(136 ^ f).bit_count(), K=r["products"]))
    require(
        examples[0]["d"] < examples[1]["d"] and examples[0]["K"] > examples[1]["K"],
        "cost counterexample",
    )
    counts = 0
    for w in (2, 3, 4):
        x = [bd.mk(2 * i, 0, 1) for i in range(w)]
        y = [bd.mk(2 * i + 1, 0, 1) for i in range(w)]
        for kind in plan["word"]:
            f = catalog(bd, x, y, kind)
            for i in range(1 << w):
                for j in range(1 << w):
                    active = {
                        2 * k + p
                        for k in range(w)
                        for p, v in enumerate((i, j))
                        if (v >> k) & 1
                    }
                    require(
                        values(bd, f, active) == evaluate(kind, i, j, w),
                        "catalog scalar oracle",
                    )
                    counts += 1
    # Explicit, external specification ADD. Removing carry gives XOR.
    c = Ref.Circuit(2)
    pins = c.word("xor")
    result = analyze(D, Ref, c.data(), pins, plan)

    def distance(label):
        return next(
            r["distance"] for r in result["rows"] if [0, 0, label] in r["labels"]
        )

    intent = dict(
        spec="add", observed="xor", d_spec=distance("add"), d_xor=distance("xor")
    )
    require(intent["d_spec"] == 4 and intent["d_xor"] == 0, "intent control")
    c = Ref.Circuit(2)
    pins = c.word("xor")
    pins[1] = c.xor(pins[1], c.gate(8, c.gate(8, 1, 3), 2))
    t = analyze(D, Ref, c.data(), pins, plan)
    require(t["status"] == "AMBIGUOUS_IN_CATALOG" and t["distance"] == 2, "tie control")
    return dict(
        anf_functions=256,
        ordered_pairs=65536,
        scalar_checks=counts,
        observed=136,
        distance_vs_cost=examples,
        intent=intent,
        tie=dict(
            status=t["status"],
            distance=t["distance"],
            winners=[t["rows"][i]["labels"] for i in t["winners"]],
        ),
    )
