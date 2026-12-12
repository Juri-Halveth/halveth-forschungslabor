"""Interventions at the two low-bit sum inputs. Independent high-column transfer."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from strukturkosten import require


def larger(w):
    # Frozen V4 carry family. The low byte includes every trigger variable.
    # Enumerate byte pairs once; above bit 7 only the two carries and mask matter.
    state = Counter()
    for x in range(256):
        a, b = int(x & 112 == 112), int(x & 224 == 224)
        for y in range(256):
            f = x + y
            c = (x ^ a) + (y ^ b)
            state[(f >> 8, c >> 8, (c ^ f) & 255)] += 1
    work = 0
    peak = len(state)
    for k in range(8, w):
        new = Counter()
        for (p, q, m), n in state.items():
            for z, mult in enumerate((1, 2, 1)):
                t = z + p
                u = z + q
                new[(t >> 1, u >> 1, m | (((t ^ u) & 1) << k))] += mult * n
                work += 1
        state = new
        peak = max(peak, len(state))
    hist = Counter()
    for (_, _, m), n in state.items():
        hist[m] += n
    total = 1 << (2 * w)
    different = total - hist[0]
    require(
        different == 5 * (1 << (2 * w - 5)) and sum(hist.values()) == total,
        "large count identity",
    )
    return dict(
        width=w,
        inputs=2 * w,
        total=total,
        different=different,
        peak=peak,
        updates=work,
        masks=sorted([m, n] for m, n in hist.items()),
        all_changed=hist[(1 << w) - 1],
    )


def repairs(D, raw, outputs, lay):
    net, pins, _ = D.E.normalize(raw, outputs)
    order = [i for pair in lay for i in pair]
    incoming = defaultdict(dict)
    for t, (op, a, b) in net.items():
        incoming[tuple(sorted((a, b)))][op] = t
    # Match the OR, NAND, AND realization of the first sum and its generate term.
    low = outputs[0]
    op, x, y = net[low]
    require(
        op == 8 and {net[x][0], net[y][0]} == {7, 14} and net[x][1:] == net[y][1:],
        "first cell",
    )
    pair = net[x][1:]
    generate = incoming[pair][8]
    require(all(t in net for t in pair) and set(pins) == set(order), "low pair")
    bd = D.R.BDD(cap=200000)
    wire = bd.wires(net, order)
    a = [wire(i) for i in order[::2]]
    b = [wire(i) for i in order[1::2]]
    ref = bd.add(a, b, len(outputs))

    @lru_cache(None)
    def count(t, k=0):
        if t < 2:
            return t << (len(pins) - k)
        lev, low, h = bd.nodes[t]
        return (count(low, lev + 1) + count(h, lev + 1)) << (lev - k)

    choices = []
    for repl in product([None, *lay[0]], repeat=2):
        patched = dict(net)
        for site, p in zip(pair, repl):
            if p is not None:
                patched[site] = (12, p, lay[1][0])
        root = bd.wires(patched, order)
        diff = 0
        for t, z in zip(outputs, ref):
            diff = bd.app(14, diff, bd.app(6, root(t), z))
        choices.append(
            dict(
                replacement=list(repl),
                cost=sum(t is not None for t in repl),
                different=count(diff),
            )
        )
    ok = [q for q in choices if not q["different"]]
    if ok:
        require(
            len(ok) == 2 and min(q["cost"] for q in ok) == 2, "local repair minimum"
        )
    # Pair by smaller support of the input delta; report if a tie is possible.
    links = []
    for p in (lay[0], lay[0][::-1]):
        roots = [bd.app(6, wire(site), wire(i)) for site, i in zip(pair, p)]
        link = [count(t) for t in roots]
        both = bd.app(8, *roots)
        cancel = bd.app(8, both, bd.app(6, wire(p[0]), wire(p[1])))
        links.append(
            dict(
                inputs=p,
                trigger_counts=link,
                overlap=count(both),
                cancel=count(cancel),
                predicate=D.compress(bd, roots, order, list(range(1, len(order) + 1))),
            )
        )
    links.sort(key=lambda t: sum(t["trigger_counts"]))
    q = links[0]
    if ok:
        require(
            sum(q["trigger_counts"]) - q["overlap"] - q["cancel"]
            == choices[0]["different"],
            "overlap",
        )
    reach = [D.cone(net, z) for z in outputs]
    return dict(
        sites=pair,
        generate=generate,
        shared_by=sum(generate in cone for cone in reach),
        pairings=links,
        repairs=choices,
        minimum_in_family=2 if ok else None,
        number_of_minimizers=len(ok),
    )


def run(D, base, word, plan):
    r = word["ripple-carry"]
    large = [larger(w) for w in [32, *plan["budgets"]["larger_widths"]]]
    require(
        large[0]["masks"] == r["mask_statistics"][0][1]["masks"], "64-input comparison"
    )
    cases = {}
    for name in ["ripple-carry", "ripple-two", "ripple-shift"]:
        row = word[name]
        probes = [
            repairs(D, D.read(base / (name + ".cnf")), row["outputs"], layout)
            for layout in row["layouts"]
        ]
        surviving = [i for i, p in enumerate(probes) if p["number_of_minimizers"]]
        require(len(surviving) == 1, "structural layout ambiguity")
        cases[name] = dict(layouts=probes, feasible=surviving)
    return dict(transfer=large, interventions=cases)
