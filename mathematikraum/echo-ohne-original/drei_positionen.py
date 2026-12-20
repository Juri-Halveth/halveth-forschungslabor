"""Independent exact reconstruction from four unlabelled echoes at three positions."""

import json
from fractions import Fraction as F
from itertools import product
from math import isqrt


def four_times(room, source, observer, gain, displacement, origin):
    position = observer + displacement
    if not (0 < source < room and 0 < position < room and gain > 0):
        raise ValueError("geometry outside two-mirror model")
    paths = (source + position, 2 * room - source - position,
             2 * room + source - position, 2 * room - source + position)
    return tuple(sorted(origin + gain * length for length in paths))


def features(times):
    if len(times) != 4:
        raise ValueError("four echoes including multiplicity required")
    a, b, c, d = sorted(map(F, times))
    if b >= c:
        raise ValueError("first and second reflection pairs overlap")
    return c + d - a - b, b - a, d - c


def exact_positive_root(value):
    if value <= 0:
        raise ValueError("positive clock scale required")
    top, bottom = isqrt(value.numerator), isqrt(value.denominator)
    if top * top != value.numerator or bottom * bottom != value.denominator:
        raise ValueError("no exact rational clock scale")
    return F(top, bottom)


def solve(three_records, delta):
    delta = F(delta)
    if delta <= 0 or len(three_records) != 3:
        raise ValueError("three ordered positions and positive displacement required")
    p0, p1, p2 = (features(record) for record in three_records)
    if p0[0] != p1[0] or p0[0] != p2[0]:
        raise ValueError("room period changed")
    period = p0[0]
    U0, Um, Ud = p0[1], p1[1], p2[1]
    V0, Vm, Vd = p0[2], p1[2], p2[2]
    gain = exact_positive_root(F(U0 * U0 - 2 * Um * Um + Ud * Ud,
                                 2 * delta * delta))
    if V0 * V0 - 2 * Vm * Vm + Vd * Vd != 2 * gain * gain * delta * delta:
        raise ValueError("second echo pair disagrees with movement")
    signed_u = (U0 * U0 - Ud * Ud + 4 * gain * gain * delta * delta) / (4 * gain * delta)
    signed_v = (V0 * V0 - Vd * Vd + 4 * gain * gain * delta * delta) / (4 * gain * delta)
    room = period / (2 * gain)
    source = (period - signed_u + signed_v) / (4 * gain)
    observer = (period - signed_u - signed_v) / (4 * gain)
    result = room, source, observer, gain
    for record, displacement in zip(three_records, (F(0), delta / 2, delta)):
        observed = sorted(map(F, record))
        predicted = four_times(room, source, observer, gain, displacement, 0)
        if tuple(t - observed[0] for t in observed) != tuple(
                t - predicted[0] for t in predicted):
            raise ValueError("reconstructed echoes disagree")
    return result


def main():
    delta = F(1, 2)
    count = 0
    for length in range(3, 11):
        for twice_source, twice_observer, gain in product(
                range(1, 2 * length), range(1, 2 * length - 1),
                (F(1, 3), F(1), F(3))):
            model = (F(length), F(twice_source, 2), F(twice_observer, 2), gain)
            records = tuple(four_times(model[0], model[1], model[2], gain,
                                       step, origin) for step, origin in
                            ((F(0), F(-5)), (delta / 2, F(8)), (delta, F(13))))
            assert solve(records, delta) == model
            count += 1

    example = (F(8), F(4), F(3), F(1))
    records = tuple(four_times(*example, step, 0)
                    for step in (F(0), delta / 2, delta))
    assert solve(records, delta) == example
    fractional = (F(17, 5), F(4, 5), F(7, 6), F(5, 11))
    fractional_delta = F(1, 7)
    fractional_records = tuple(four_times(*fractional, step, origin)
                               for step, origin in ((F(0), F(-2)),
                                                    (fractional_delta / 2, F(4)),
                                                    (fractional_delta, F(9))))
    assert solve(fractional_records, fractional_delta) == fractional
    for invalid in (records[0][:3], tuple(sorted(set(four_times(
            F(7), F(2), F(2), F(1), F(0), F(0)))))):
        try:
            features(invalid)
        except ValueError:
            pass
        else:
            raise RuntimeError("missing multiplicity was accepted")

    print(json.dumps({
        "exact_cases": count,
        "sample_relative_middle_position": [str(t - records[1][0]) for t in records[1]],
        "sample_recovered_room_source_observer_gain": [str(v) for v in solve(records, delta)],
        "non_grid_fractional_case_recovered": True,
        "missing_or_merged_echo_rejected": True,
        "claim_ceiling": "exact four-echo two-mirror model with three directed positions",
    }, indent=2))


if __name__ == "__main__":
    main()
