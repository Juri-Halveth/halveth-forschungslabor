"""Exact countermodels for an echo room with unknown length and clock scale."""

import json
from fractions import Fraction as F


def echoes(x, length, clock_over_speed, clock_origin, count=5):
    assert 0 < x < length and clock_over_speed > 0
    distances = []
    for reflection_pair in range(1, count + 1):
        distances.extend((2 * reflection_pair * length - x,
                          2 * reflection_pair * length + x))
    return tuple(clock_origin + clock_over_speed * distance
                 for distance in distances[:count])


def main():
    observed = (F(47), F(59), F(89), F(101), F(131))
    ratio = (observed[1] - observed[0]) / (observed[2] - observed[0])
    assert ratio == F(2, 7)

    models = []
    for length in (F(7), F(14), F(21)):
        x = ratio * length
        clock_over_speed = (observed[2] - observed[0]) / (2 * length)
        clock_origin = observed[0] - clock_over_speed * (2 * length - x)
        assert echoes(x, length, clock_over_speed, clock_origin) == observed
        models.append({"length": str(length), "source_x": str(x),
                       "clock_over_speed": str(clock_over_speed),
                       "clock_origin": str(clock_origin)})

    # Even arbitrarily many complete echoes cannot break this scale symmetry.
    assert echoes(F(2), F(7), F(3), F(11), 30) == echoes(
        F(4), F(14), F(3, 2), F(11), 30)

    shifted_origin = echoes(F(2), F(7), F(3), F(11), 5)[1:]
    mirrored = echoes(F(5), F(7), F(3), F(32), 4)
    assert shifted_origin == mirrored == observed[1:]

    print(json.dumps({
        "observed_echoes": [str(t) for t in observed],
        "identified_if_first_echo_known": {"x_over_length": str(ratio),
                                           "clock_scaled_room_roundtrip": "42"},
        "distinct_rooms_same_echoes": models,
        "phase_ambiguity_after_missing_first_echo": {
            "same_four_times": [str(t) for t in mirrored],
            "source_candidates_at_length_7": ["2", "5"],
        },
        "claim_ceiling": "exact model counterexample; physical room size not identified",
    }, indent=2))


if __name__ == "__main__":
    main()
