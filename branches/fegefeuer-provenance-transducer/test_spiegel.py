import json
import unittest
from collections import deque
from statistics import median
from time import perf_counter

from reference import graphs, old, reference, star
from spiegel import Edge, Search, grant, prepare


def build(g):
    return prepare(list(g), [Edge(a, b, "fixture") for a in g for b in g[a]])


def bfs(g, seed):
    graph = {x: set() for x in g}
    for x in g:
        for y in g[x]:
            graph[x].add(y)
            graph[y].add(x)
    seen = {seed}
    q = deque([seed])
    while q:
        for y in graph[q.popleft()]:
            if y not in seen:
                seen.add(y)
                q.append(y)
    return seen


class TestSpiegel(unittest.TestCase):
    def test_graphs(self):
        count = 0
        for g in graphs():
            idx = build(g)
            for x in g:
                a = Search(idx, x).advance()
                self.assertEqual(set(a["nodes"]), reference(g, x))
                self.assertEqual(a["state"], "CLOSED_FILTERED_MODEL")
                count += 1
        self.assertEqual(count, 5120)

    def test_directed(self):
        ids = list("ABCD")
        pairs = [(a, b) for a in ids for b in ids if a != b]
        count = 0
        for mask in range(4096):
            g = {x: [] for x in ids}
            for i, (a, b) in enumerate(pairs):
                if mask >> i & 1:
                    g[a].append(b)
            idx = build(g)
            for x in ids:
                s = Search(idx, x, 1)
                result = s.advance(1)
                for _ in range(30):
                    if not result["pending"]:
                        break
                    result = s.advance(1)
                self.assertFalse(result["pending"])
                self.assertEqual(set(result["nodes"]), reference(g, x))
                count += 1
        self.assertEqual(count, 16384)

    def test_star(self):
        idx = build(star(30))
        s = Search(idx, "0")
        a = s.advance(20)
        self.assertEqual((len(a["nodes"]), len(a["pending"])), (26, 7))
        self.assertIn(("0", 25), a["pending"])
        self.assertEqual(a["state"], "FINITE_SNAPSHOT")
        b = s.advance(80)
        self.assertEqual(b, Search(idx, "0").advance(100))
        self.assertEqual(
            (len(b["nodes"]), b["pending"], b["entries_read"], b["steps"]),
            (30, [], 58, 31),
        )
        self.assertEqual(s.advance(), b)

    def test_seen_not_done(self):
        a = Search(build(star(30)), "0").advance(27)
        self.assertEqual(len(a["nodes"]), 30)
        self.assertEqual(a["state"], "FINITE_SNAPSHOT")

    def test_reverse_star(self):
        g = {str(i): ["0"] for i in range(100)}
        g["0"] = []
        self.assertEqual(len(Search(build(g), "0").advance(200)["nodes"]), 100)

    def test_provenance(self):
        idx = prepare(*grant(), at=4, cutoff=4)
        self.assertEqual(idx.records[1].origin, idx.records[3].origin)
        self.assertEqual(dict(idx.excluded)[5], ("KIND",))
        self.assertEqual(dict(idx.excluded)[7], ("SCOPE",))

    def test_time(self):
        results = []
        for t, c in [(4, 4), (5, 5), (5, 7)]:
            results.append(Search(prepare(*grant(), at=t, cutoff=c), "M1").advance())
        self.assertEqual(
            [x["nodes"] for x in results],
            [["M1", "SDK", "copy", "review", "v1"], ["M1", "SDK"], ["M1", "SDK", "v2"]],
        )
        self.assertEqual(len({x["model"] for x in results}), 3)

    def test_invalid(self):
        for e in [Edge("A", "X", "x"), Edge("A", "A", "x", until=0)]:
            with self.assertRaises(ValueError):
                prepare(["A"], [e])
        for bad in [True, 0, 26]:
            with self.assertRaises(ValueError):
                Search(build(star(3)), "0", bad)

    def test_loop(self):
        a = Search(build({"a": ["a", "b", "b"], "b": []}), "a", 1).advance()
        self.assertEqual(a["entries_read"], 6)
        self.assertEqual(a["nodes"], ["a", "b"])

    def test_original(self):
        import runpy
        from pathlib import Path

        m = runpy.run_path(str(Path(__file__).with_name("Spiegel-0.2.py")))
        idx = prepare(
            m["nodes"], [Edge(a, b, "fixture", k, s) for a, b, k, s in m["edges"]]
        )
        self.assertEqual(set(Search(idx, "LA").advance()["nodes"]), set(m["nodes"][:8]))


def bench():
    results = {}
    for size in (30, 100, 300):
        g = {str(i): [str(i + 1)] if i + 1 < size else [] for i in range(size)}
        idx = build(g)
        funcs = {
            "bfs": lambda: bfs(g, "0"),
            "v02": lambda: old(g, "0", size)[0],
            "v03_total": lambda: Search(build(g), "0").advance(size)["nodes"],
            "v03_prepared": lambda: Search(idx, "0").advance(size)["nodes"],
        }
        results[size] = {}
        for name, f in funcs.items():
            samples = []
            for _ in range(5):
                t = perf_counter()
                res = f()
                samples.append((perf_counter() - t) * 1000)
                if set(res) != set(g):
                    raise AssertionError(name)
            results[size][name] = round(median(samples), 4)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    unittest.main()
