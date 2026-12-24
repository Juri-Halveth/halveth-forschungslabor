"""Scalar Lipschitz envelopes, synthetic decision benchmarks and an analytic orbit.

Inputs are integers or Fractions. Time and signal units must be consistent.
No network access, third-party packages, trained models or external datasets.
"""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from math import cos, sin, sqrt, pi
from pathlib import Path
import json


def rational(x):
    if type(x) not in (int, Q):
        raise TypeError("Pass integers or explicit fractions")
    return Q(x)


def knots(rows, speed):
    """Tight intervals at measured times, including coincident observations."""
    v = rational(speed)
    if v < 0:
        raise ValueError("Negative rate")
    intervals = {}
    for row in rows:
        t, y, error = map(rational, row)
        if error < 0:
            raise ValueError("Negative uncertainty")
        lo, hi = intervals.get(t, (y - error, y + error))
        intervals[t] = max(lo, y - error), min(hi, y + error)
    if not intervals:
        raise ValueError("Missing observations")
    times = sorted(intervals)
    # A forward sweep enforces all earlier constraints. A backward sweep
    # then enforces all later constraints, without changing the model.
    for order in (times, times[::-1]):
        prev = order[0]
        for t in order:
            slack = v * abs(t - prev)
            a, b = intervals[prev]
            lo, hi = intervals[t]
            lo, hi = max(lo, a - slack), min(hi, b + slack)
            if lo > hi:
                raise ValueError("Incompatible measurements and rate")
            intervals[t] = lo, hi
            prev = t
    return [(t, *intervals[t]) for t in times]


def bounds(rows, speed, time):
    """Sharp pointwise interval, allowing extrapolation."""
    return _bounds(knots(rows, speed), speed, rational(time))


def _bounds(data, speed, t):
    return (max(lo - speed * abs(s - t) for s, lo, _ in data),
            min(hi + speed * abs(s - t) for s, _, hi in data))


def decision(interval, threshold):
    """Classify the proposition x(t) >= threshold."""
    lo, hi = map(rational, interval)
    if lo > hi:
        raise ValueError("Empty interval")
    level = rational(threshold)
    return "true" if lo >= level else "false" if hi < level else "unknown"


def area(rows, speed):
    """Exact integral R of upper minus lower envelope, first to last sample."""
    data = knots(rows, speed)
    total = Q(0)
    for (a, lo, hi), (b, low, high) in zip(data, data[1:]):
        h = b - a
        total += h * (hi - lo + high - low) / 2
        if speed:
            # Add the two triangles bounded by each envelope and its chord.
            total += speed * h**2 / 2 - ((hi-high)**2 + (lo-low)**2) / (4*speed)
    return total


def observations(curve, chosen):
    return [(i, curve[i], 0) for i in sorted(chosen)]


def next_sample(curves, known, costs, speed):
    """Maximise expected area reduction per cost under a finite uniform prior.

    Known measurements are exact. Each prior entry is one synthetic path.
    Inconsistent paths are excluded before scoring any candidate.
    """
    if not curves or any(len(c) != len(costs) for c in curves):
        raise ValueError("Prior paths and costs must use the same grid")
    if any(rational(c) <= 0 for c in costs):
        raise ValueError("Costs must be positive")
    grid = range(len(costs))
    if not {0, len(costs)-1} <= known.keys() or not known.keys() < set(grid):
        raise ValueError("Require observed endpoints and an open interior point")
    consistent = [c for c in curves if all(c[i] == y for i, y in known.items())]
    if not consistent:
        raise ValueError("No matching prior path")
    for c in consistent:
        knots(observations(c, grid), speed)
    rows = [(i, y, 0) for i, y in known.items()]
    before = area(rows, speed)
    scores = {}
    for i in grid:
        if i not in known:
            expected = sum(area(rows + [(i, c[i], 0)], speed) for c in consistent) / len(consistent)
            scores[i] = (before - expected) / costs[i]
    best = max(scores, key=scores.get)  # Earliest time breaks ties.
    return best, scores[best]


def sampling_benchmark():
    """Compare four exact samples on nine grid points, without look-ahead."""
    prior = [(0, 0, 1, 2, 1, 2, 2, 1, 0),
             (0, 1, 1, 2, 2, 1, 0, 1, 0),
             (0, 1, 0, 0, 0, 1, 0, 1, 0)]
    random_pairs = list(combinations(range(1, 8), 2))
    results = []
    for curve in prior:
        steps = []
        chosen = {0: curve[0], 8: curve[-1]}
        for _ in range(2):
            i, gain = next_sample(prior, chosen, [1]*9, 1)
            steps.append({"index": i, "expected_gain": gain})
            chosen[i] = curve[i]
        rows = observations(curve, chosen)
        possible = [bounds(rows, 1, i) for i in range(9)]
        results.append({
            "signal": curve,
            "chosen": sorted(chosen),
            "steps": steps,
            "adaptive_R": area(rows, 1),
            "uniform_rounded_R": area(observations(curve, [0, 3, 5, 8]), 1),
            "random_mean_R": sum(area(observations(curve, [0, a, b, 8]), 1)
                                 for a, b in random_pairs) / len(random_pairs),
            "covered_of_9": sum(lo <= y <= hi for (lo, hi), y in zip(possible, curve)),
            "threshold_1_unknown": sum(decision(iv, 1) == "unknown" for iv in possible),
        })
    return results


def three_body():
    """Analytic rotating equilateral triangle, radius=omega=1, G*m=sqrt(3).

    Compare linear gap interpolation and feasible intervals for one coordinate.
    The analytic solution avoids conflating integration and sampling errors.
    """
    def positions(t):
        return [(cos(t + j*2*pi/3), sin(t + j*2*pi/3)) for j in range(3)]

    def residual(t):
        points = positions(t)
        return max(abs(a[k] + sqrt(3)*sum((b[k] - a[k])/sqrt(sum(
            (u-v)**2 for u, v in zip(a, b)))**3 for b in points if b != a))
                   for a in points for k in (0, 1))

    truth = [Q(round(positions(i/64)[0][0]*10**12), 10**12) for i in range(257)]
    curves = []
    for step in (64, 32, 16, 8):
        rows = [(Q(i, 64), truth[i], Q(1, 10**11)) for i in range(0, 257, step)]
        errors, widths, covered = [], [], 0
        data = knots(rows, 1)
        for i, y in enumerate(truth):
            if i % step == 0:
                continue
            j = i - i % step
            interp = truth[j] + (truth[j+step] - truth[j]) * Q(i-j, step)
            t = Q(i, 64)
            lo, hi = _bounds(data, 1, t)
            covered += lo <= y <= hi
            errors.append(abs(interp-y))
            widths.append(hi-lo)
        curves.append({"gap": Q(step, 64), "tested": len(errors), "covered": covered,
                       "linear_MAE": float(sum(errors)/len(errors)),
                       "mean_width": float(sum(widths)/len(widths)), "R": area(rows, 1)})
    return {"max_force_residual": max(residual(i/64) for i in range(257)), "curves": curves}


def receipt():
    return {
        "value": {"sampling": sampling_benchmark(), "three_body": three_body()},
        "source": "synthetic 9-point prior and analytic rotating triangle",
        "version": "observation-gap/1",
        "assumptions": ["|dx/dt| <= 1", "sampling: uniform prior on three paths, unit costs",
                        "orbit: G*m=sqrt(3), radius=omega=1, t in [0,4], held-out grid 1/64"],
        "uncertainty": "sampling: exact. orbit: assumed measurement tolerance 1e-11, rounded oracle",
        "reproduction": {"script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                         "command": "python mathematikraum/restinformation/beobachtungsluecke.py"},
    }


if __name__ == "__main__":
    print(json.dumps(receipt(), default=str, sort_keys=True, indent=2, allow_nan=False))
