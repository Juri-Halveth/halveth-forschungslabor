"""Oracles for the synthetic measurement gap experiments. No external data."""
from fractions import Fraction as Q
import importlib.util
import itertools
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "mathematikraum/restinformation/beobachtungsluecke.py"
SPEC = importlib.util.spec_from_file_location("beobachtungsluecke", SOURCE)
gap = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gap)


class Envelopes(unittest.TestCase):
    def test_constant_signal_and_equal_spacing(self):
        for times in ([0, 4], [0, 1, 3, 4], [0, 1, 2, 3, 4]):
            rows = [(i, 1, Q(1, 4)) for i in times]
            expected = 2 + Q(3, 2)*sum((b-a)**2 for a, b in zip(times, times[1:]))
            self.assertEqual(gap.area(rows[::-1], 3), expected)
        self.assertEqual(gap.area([(0, 1, 2), (4, 3, 1)], 0), 4)

    def test_unmeasured_times_and_noisy_duplicates(self):
        rows = [(0, 0, 1), (0, 1, 1), (2, 3, 0)]
        self.assertEqual(gap.bounds(rows, 1, 1), (2, 2))
        self.assertEqual(gap.bounds(rows, 1, -1), (0, 2))
        self.assertEqual(gap.area(rows, 1), 0)
        self.assertEqual(gap.decision((1, 2), 1), "true")
        self.assertEqual(gap.decision((0, 1), 1), "unknown")
        self.assertEqual(gap.decision((0, 1), 2), "false")

    def test_infeasible_inputs_are_not_confidence_intervals(self):
        for rows, v in [([], 1), ([(0, 0, -1)], 1), ([(0, 0, 0)], -1),
                        ([(0, 0, 0), (0, 1, 0)], 2), ([(0, 1, 0), (2, 4, 0)], 1)]:
            with self.assertRaises(ValueError):
                gap.area(rows, v)
        with self.assertRaises(TypeError):
            gap.area([(0, 2, 0)], float("nan"))

    def test_area_against_independent_piecewise_linear_oracle(self):
        # Integer data and unit rate imply kinks only at half-integer grid points.
        checked = 0
        for y in itertools.product(range(-1, 2), repeat=3):
            for e in itertools.product((0, 1), repeat=3):
                rows = list(zip((0, 1, 3), y, e))
                widths = []
                for i in range(7):
                    t = Q(i, 2)
                    lo = max(m-d-abs(s-t) for s, m, d in rows)
                    hi = min(m+d+abs(s-t) for s, m, d in rows)
                    widths.append(hi-lo)
                if min(widths) < 0:
                    with self.assertRaises(ValueError):
                        gap.area(rows, 1)
                else:
                    checked += 1
                    trapezoids = sum((a+b)/4 for a, b in zip(widths, widths[1:]))
                    self.assertEqual(gap.area(rows, 1), trapezoids)
        self.assertGreater(checked, 100)


class Benchmarks(unittest.TestCase):
    def test_prior_is_conditioned_and_costs_matter(self):
        curves = [[0]*5]
        self.assertEqual(gap.next_sample(curves, {0:0, 4:0}, [1]*5, 1), (2, 4))
        self.assertEqual(gap.next_sample(curves, {0:0, 4:0}, [1,1,3,1,1], 1), (1, 3))
        with self.assertRaises(ValueError):
            gap.next_sample(curves, {0:0, 4:1}, [1]*5, 1)
        with self.assertRaises(ValueError):
            gap.next_sample(curves, {0:0, 4:0}, [0]*5, 1)

    def test_controlled_sampling(self):
        rows = gap.sampling_benchmark()
        self.assertEqual([x["adaptive_R"] for x in rows], [7, 7, 10])
        self.assertEqual([x["uniform_rounded_R"] for x in rows], [7, 8, 10])
        self.assertEqual([x["covered_of_9"] for x in rows], [9, 9, 9])
        self.assertEqual([x["steps"][1]["index"] for x in rows], [6, 6, 5])

    def test_three_body_oracle_and_convergence(self):
        orbit = gap.three_body()
        self.assertLess(orbit["max_force_residual"], 1e-12)
        curves = orbit["curves"]
        for a in curves:
            self.assertEqual(a["covered"], a["tested"])
        for a, b in zip(curves, curves[1:]):
            self.assertLess(b["R"], a["R"])
            self.assertLess(b["linear_MAE"], a["linear_MAE"])


if __name__ == "__main__":
    unittest.main()
