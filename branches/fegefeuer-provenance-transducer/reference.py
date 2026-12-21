"""Vergleich mit Vereinigung disjunkter Mengen. Keine externe Bibliothek."""

import json
import runpy
from itertools import combinations
from pathlib import Path
from time import perf_counter

old = runpy.run_path(str(Path(__file__).with_name("Spiegel-0.2.py")))["search"]


def reference(g, start):
    groups = {v: {v} for v in g}
    for v, targets in g.items():
        for w in targets:
            union = groups[v] | groups[w]
            for u in union:
                groups[u] = union
    return groups[start]


def graphs():
    ids = list("ABCDE")
    pairs = list(combinations(ids, 2))
    for mask in range(1 << len(pairs)):
        g = {v: [] for v in ids}
        for i, (u, v) in enumerate(pairs):
            if mask >> i & 1:
                g[u].append(v)
        yield g


def star(n):
    g = {str(i): [] for i in range(n)}
    g["0"] = list(g)[1:]
    return g


def check_old():
    t = perf_counter()
    count = 0
    for g in graphs():
        for seed in g:
            actual, q, p, _ = old(g, seed)
            if actual != reference(g, seed) or q or p:
                raise AssertionError((g, seed))
            count += 1
    stats = {"comparisons": count, "seconds": perf_counter() - t}
    for b in (20, 100):
        g = star(30)
        seen, q, p, _ = old(g, "0", b)
        stats[str(b)] = [len(seen), len(q), len(p), sorted(set(g) - seen)]
    print(json.dumps(stats))


if __name__ == "__main__":
    check_old()
