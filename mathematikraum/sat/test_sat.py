import copy, hashlib, itertools, json, random, tempfile, unittest
from pathlib import Path
import algebra as A, benchmark as B, live, native, verify as V


class Checks(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.p = Path(self.t.name) / "original.cnf"
        self.p.write_bytes(b"p cnf 2 2\n1 2 0\n-1 -2 0\n")
        self.h = hashlib.sha256(self.p.read_bytes()).hexdigest()
        self.n, self.cs = V.dimacs(self.p, self.h)
        self.cert = json.loads(json.dumps(B.algebra(self.n, self.cs, 1)))

    def test_original(self):
        self.assertRaises(ValueError, V.dimacs, self.p, "0" * 64)
        self.p.write_bytes(self.p.read_bytes().replace(b"1 2 0", b"1 -2 0"))
        self.assertRaises(ValueError, V.dimacs, self.p, self.h)
        self.assertRaises(ValueError, V.replay, 2, [(1, -2), (-1, -2)], self.cert)

    def test_derived(self):
        self.assertEqual(1, V.replay(2, self.cs, self.cert)["rank"])
        for mutate in (
            "free_original_masks",
            "equations",
            "certificates",
            "substitution",
            "sources",
        ):
            bad = copy.deepcopy(self.cert)
            p = bad["proofs"][0]
            if mutate == "free_original_masks":
                p[mutate].reverse()
            elif mutate == "equations":
                p[mutate][0] = []
            elif mutate == "certificates":
                p[mutate][0]["factors"][0][0] = -1
            elif mutate == "substitution":
                p[mutate] = [[1], [1]]
            else:
                p[mutate][0] = [-1, 0]
            with self.subTest(field=mutate):
                self.assertRaises(ValueError, V.replay, 2, self.cs, bad)

    def test_poly_partial_core(self):
        from collections import Counter
        from time import perf_counter

        cs = [(-4, 1, 2), (-4, 1, -2), (-5, 2, 3)]
        trail = [-1, -1, -1, -1, 1, 1]
        clause, evidence = live.polynomial_reason(
            5, cs, trail, Counter(), perf_counter() + 5
        )
        self.assertEqual(set(clause), {1, -4})
        self.assertEqual(len(evidence["clauses"]), 3)
        event = dict(evidence, clause=list(clause))
        V.events(5, cs, [], [event])
        # Each participating factor must still be justified by its source.
        missing = dict(event, assumptions=[], clause=[1])
        self.assertRaises(ValueError, V.events, 5, cs, [], [missing])
        extra = copy.deepcopy(event)
        extra["certificate"]["factors"].append([2, [0]])
        self.assertRaises(ValueError, V.events, 5, cs, [], [extra])
        for field, value in [("clauses", 99), ("residuals", [2, -3])]:
            bad = copy.deepcopy(event)
            bad[field][-1] = value
            self.assertRaises(ValueError, V.events, 5, cs, [], [bad])

    def test_guard(self):
        cs = [(1, 2, -3), (-1, -2, -3)]
        e = dict(
            kind="conditional_xor",
            rows=[dict(mask=3, rhs=1, clause_ids=[0, 1], guards=[-3])],
            clause=[1, 2, -3],
            mask=3,
            rhs=1,
        )
        V.events(3, cs, [], [e])
        for bad in (
            dict(e, clause=[1, 2]),
            dict(e, rows=[dict(e["rows"][0], guards=[])]),
        ):
            self.assertRaises(ValueError, V.events, 3, cs, [], [bad])

    def test_renaming_and_redundancy(self):
        for cs in [self.cs, [(2, 1), (-2, -1)], self.cs + self.cs[:1]]:
            z = json.loads(json.dumps(B.algebra(2, cs, 1)))
            self.assertEqual(1, V.replay(2, cs, z)["rank"])
            V.model(2, cs, [1, -2])
        self.assertRaises(ValueError, V.model, 2, self.cs, [1])
        self.assertRaises(ValueError, V.model, 2, self.cs, [1, 2])

    def test_proof_end(self):
        f = self.p.with_suffix(".drat")
        f.write_bytes(b"1 0\n")
        self.assertFalse(V.drat(self.p, f, 1, f.with_suffix(".log")))

    def test_truth_and_projection(self):
        rng = random.Random(741)
        for n in range(1, 7):
            for sample in range(25):
                rows = [
                    (rng.randrange(1, 1 << n), rng.randrange(2))
                    for _ in range(rng.randrange(n + 3))
                ]
                truth = {
                    k
                    for k in range(1 << n)
                    if all((k & m).bit_count() % 2 == b for m, b in rows)
                }
                for arm in ("off", "shortest_first", "low_pivot"):
                    basis, bad, _ = A.eliminate(rows, arm)
                    if bad:
                        V.witness(rows, A.proof_ids(bad), (0, 1))
                        self.assertFalse(truth)
                    else:
                        mp, free = A.parameterize(n, basis, arm == "low_pivot")
                        A.check_parameters(n, rows, basis, mp, free)
                        self.assertEqual(
                            truth,
                            {
                                sum(1 << (v - 1) for v in A.lift(mp, x) if v > 0)
                                for x in range(1 << len(free))
                            },
                        )

    def test_cnf_extensions(self):
        for n in range(1, 5):
            for mask, rhs in itertools.product(range(1 << n), range(2)):
                d, cs = A.encode(n, [(mask, rhs)])
                for x in range(1 << n):
                    found = any(
                        live.check(cs, x | (y << n)) for y in range(1 << (d - n))
                    )
                    self.assertEqual(found, (mask & x).bit_count() % 2 == rhs)

    def test_transfer(self):
        basis, _, _ = A.eliminate([(3, 1)])
        mp, free = A.parameterize(2, basis)
        for extra in ([(1,)], [(2,)], [(1,), (2,)]):
            nn, cs = A.transfer(self.cs + extra, mp, 1)
            projected = {x & 1 for x in range(1 << nn) if live.check(cs, x)}
            self.assertEqual(
                projected, {x & 1 for x in range(4) if live.check(self.cs + extra, x)}
            )

    def test_multiline(self):
        self.p.write_bytes(b"p cnf 2 1\n1\n-2 0\n")
        self.assertEqual(
            (2, [(1, -2)]),
            V.dimacs(self.p, hashlib.sha256(self.p.read_bytes()).hexdigest()),
        )


if __name__ == "__main__":
    unittest.main()
