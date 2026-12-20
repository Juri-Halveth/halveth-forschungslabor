"""Exact labelled-path model for one controlled observer displacement."""

import json
from fractions import Fraction as F


PATHS = ("left", "right", "even_plus", "even_minus", "left_next")


def observe(length, source, observer, gain, origin):
    if not (0 < source < length and 0 < observer < length and gain > 0):
        raise ValueError("invalid room, source, observer or gain")
    distances = (
        source + observer,
        2 * length - source - observer,
        2 * length + source - observer,
        2 * length - source + observer,
        2 * length + source + observer,
    )
    return {name: origin + gain * distance
            for name, distance in zip(PATHS, distances)}


def solve(first, second, displacement):
    displacement = F(displacement)
    if displacement == 0:
        raise ValueError("nonzero known displacement required")
    odd_gap_first = first["right"] - first["left"]
    odd_gap_second = second["right"] - second["left"]
    even_gap_first = first["even_plus"] - first["even_minus"]
    even_gap_second = second["even_plus"] - second["even_minus"]
    gain = (odd_gap_first - odd_gap_second) / (2 * displacement)
    if gain <= 0 or even_gap_first - even_gap_second != 2 * gain * displacement:
        raise ValueError("movement contrasts disagree")
    period = first["left_next"] - first["left"]
    if second["left_next"] - second["left"] != period:
        raise ValueError("room period changed")
    length = period / (2 * gain)
    source_plus_observer = length - odd_gap_first / (2 * gain)
    source_minus_observer = even_gap_first / (2 * gain)
    source = (source_plus_observer + source_minus_observer) / 2
    observer = (source_plus_observer - source_minus_observer) / 2
    if not (0 < source < length and 0 < observer < length
            and 0 < observer + displacement < length):
        raise ValueError("reconstructed geometry outside room")
    for data, position in ((first, observer), (second, observer + displacement)):
        origin = data["left"] - gain * (source + position)
        if observe(length, source, position, gain, origin) != data:
            raise ValueError("labelled echoes inconsistent")
    return length, source, observer, gain


def main():
    delta = F(1, 2)
    first = observe(F(7), F(2), F(1), F(3), F(11))
    second = observe(F(7), F(2), F(3, 2), F(3), F(7))
    result = solve(first, second, delta)
    assert result == (F(7), F(2), F(1), F(3))

    altered = dict(second)
    altered["even_plus"] += 1
    try:
        solve(first, altered, delta)
    except ValueError:
        pass
    else:
        raise RuntimeError("changed even path was accepted")

    count = 0
    for length in range(3, 11):
        for twice_source in range(1, 2 * length):
            for twice_observer in range(1, 2 * length - 1):
                for gain in (F(1, 3), F(1), F(3)):
                    source, observer = F(twice_source, 2), F(twice_observer, 2)
                    a = observe(F(length), source, observer, gain, F(-5))
                    b = observe(F(length), source, observer + delta, gain, F(13))
                    assert solve(a, b, delta) == (length, source, observer, gain)
                    count += 1

    print(json.dumps({
        "labelled_first": {key: str(value) for key, value in first.items()},
        "labelled_second": {key: str(value) for key, value in second.items()},
        "known_observer_displacement": str(delta),
        "recovered_length_source_observer_gain": [str(value) for value in result],
        "exact_parameter_cases": count,
        "changed_even_path_rejected": True,
        "claim_ceiling": "relative geometry with correctly matched echo families",
    }, indent=2))


if __name__ == "__main__":
    main()
