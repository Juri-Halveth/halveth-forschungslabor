"""Exact local counterexample for unknown-source reconstruction."""

import json
from math import gcd


def project(row: tuple[int, int, int], source: tuple[int, int, int]) -> int:
    return sum(weight * value for weight, value in zip(row, source, strict=True))


def shape_without_source(trace: tuple[int, ...]) -> tuple[int, tuple[int, ...]]:
    """Return first visible index and gain-normalized shape from a trace alone."""
    if not trace or not any(trace):
        raise ValueError("trace has no visible signal")
    start = next(index for index, value in enumerate(trace) if value)
    end = len(trace) - next(index for index, value in enumerate(reversed(trace)) if value)
    segment = trace[start:end]
    unit = gcd(*segment)
    return start, tuple(value // unit for value in segment)


def recorded_trace(source: tuple[int, ...], emission: int, travel: int, gain: int) -> tuple[int, ...]:
    if emission < 0 or travel < 0 or gain <= 0:
        raise ValueError("invalid synthetic trace parameters")
    return (0,) * (emission + travel) + tuple(gain * value for value in source) + (0,) * 3


def main() -> None:
    first = (1, 1, 0)
    second = (0, 1, 1)
    redundant = (1, 2, 1)
    distinguishing = (1, 0, 1)
    observed = (5, 8)

    def candidate(t: int) -> tuple[int, int, int]:
        return (5 - t, t, 8 - t)

    bounded = [candidate(t) for t in range(0, 6)]
    assert len(bounded) == 6
    assert all((project(first, s), project(second, s)) == observed for s in bounded)
    assert candidate(3) != candidate(2)
    assert {project(redundant, s) for s in bounded} == {13}
    distinguished = [s for s in bounded if project(distinguishing, s) == 7]
    impossible_integer = [s for s in bounded if project(distinguishing, s) == 8]
    assert distinguished == [(2, 3, 5)]
    assert impossible_integer == []

    assert (13 - 8) % 2 == 1  # no integer t solves 13 - 2t = 8
    assert redundant == tuple(a + b for a, b in zip(first, second, strict=True))

    # A fixture produces traces; the comparator below receives only traces.
    hidden_fixture = (2, 0, 3, 1, 0, 4, 0, 1)
    trace_a = recorded_trace(hidden_fixture, emission=0, travel=2, gain=2)
    trace_b = recorded_trace(hidden_fixture, emission=0, travel=5, gain=3)
    control = recorded_trace((1, 0, 3, 1, 0, 4, 0, 2), emission=0, travel=5, gain=3)
    alternate_a = recorded_trace(hidden_fixture, emission=1, travel=1, gain=2)
    alternate_b = recorded_trace(hidden_fixture, emission=1, travel=4, gain=3)
    assert (trace_a, trace_b) == (alternate_a, alternate_b)
    first_a, shape_a = shape_without_source(trace_a)
    first_b, shape_b = shape_without_source(trace_b)
    _, control_shape = shape_without_source(control)
    assert shape_a == shape_b and shape_a != control_shape
    assert first_b - first_a == 3

    print(json.dumps({
        "model": "synthetic exact integer source; known linear observation operators",
        "first_two_observations": list(observed),
        "distinct_unbounded_witnesses": [candidate(3), candidate(2)],
        "nonnegative_bounded_candidates": bounded,
        "redundant_third_observation": {"value": 13, "remaining": len(bounded)},
        "distinguishing_third_observation": {"value": 7, "remaining": distinguished},
        "negative_control": {"value": 8, "remaining_integer_candidates": impossible_integer},
        "source_free_trace_comparison": {
            "same_normalized_shape": shape_a == shape_b,
            "relative_first_visible_sample": first_b - first_a,
            "different_shape_control_rejected": shape_a != control_shape,
            "two_emission_time_histories_same_traces": (trace_a, trace_b) == (alternate_a, alternate_b),
            "emission_time_identified": False,
            "common_historical_source_proven": False,
        },
        "claim_ceiling": "exact result for declared model; no historical source identified",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
