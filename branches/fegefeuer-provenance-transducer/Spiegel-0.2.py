"""Spiegel 0.2 | Neben fegefeuer_core.py ablegen und mit Python 3.11+ starten.
Quelle: halveth-forschungslabor, 155fb0265b0812a6fda05de21b1b8faa0cc64fcb
branches/fegefeuer-provenance-transducer
"""

import unittest
from collections import deque

from fegefeuer_core import explore

nodes = "LA A S B LB T C LC X LX".split()
edges = [
    (x, y, "context", "M1")
    for x, y in [
        ("A", "LA"),
        ("S", "A"),
        ("S", "B"),
        ("B", "LB"),
        ("T", "B"),
        ("T", "C"),
        ("C", "LC"),
        ("X", "LX"),
    ]
]
edges += [("S", "X", "organisation", "M1"), ("B", "LX", "context", "M2")]


def model(records):
    g = {x: [] for x in nodes}
    for a, b, kind, scope in records:
        if a not in g or b not in g:
            raise ValueError("Offener Endpunkt")
        if (kind, scope) == ("context", "M1"):
            g[a].append(b)
    return g


def search(g, seed, limit=20):
    if type(limit) != int or limit < 1 or seed not in g:
        raise ValueError("Start oder Budget")
    q = deque([seed])
    seen = {seed}
    receipts = []
    pending = []
    while q and len(receipts) < limit:
        x = q.popleft()
        pair = [explore(g, x, depth=1, direction=d) for d in ("INCOMING", "OUTGOING")]
        receipts.append(pair)
        for r in pair:
            pending.extend(r["deferred"])
            for y in r["nodes"]:
                if y not in seen:
                    seen.add(y)
                    q.append(y)
    return seen, list(q), pending, receipts


class Spiegel(unittest.TestCase):
    def test_once(self):
        g = model(edges)
        back = explore(g, "LA", direction="INCOMING", depth=4)["nodes"]
        once = set().union(*(explore(g, x, depth=4)["nodes"] for x in back))
        self.assertEqual(once, set("LA A S B LB".split()))

    def test_fixed(self):
        s, q, p, r = search(model(edges), "LA")
        self.assertEqual(s, set(nodes[:8]))
        self.assertFalse(q or p)
        self.assertEqual(len(r), 8)

    def test_scope_and_type(self):
        self.assertFalse({"LX", "X"} & search(model(edges), "LA")[0])

    def test_order_and_cycle(self):
        self.assertEqual(
            search(model(list(reversed(edges)) + [("LA", "A", "context", "M1")]), "LA")[
                0
            ],
            set(nodes[:8]),
        )

    def test_budget(self):
        self.assertTrue(search(model(edges), "LA", 2)[1])

    def test_branch_limit(self):
        g = {str(i): [] for i in range(30)}
        g["0"] = list(g)[1:]
        self.assertTrue(search(g, "0")[2])

    def test_open(self):
        with self.assertRaises(ValueError):
            model([("missing", "LA", "context", "M1")])


if __name__ == "__main__":
    unittest.main()
