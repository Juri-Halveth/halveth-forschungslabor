"""Exact local countermodels for unsynchronized echo observations."""

import json
from fractions import Fraction


POSITIONS = {"A": 0, "B": 7, "C": 3, "D": 5}


def observe(source_x, emissions, offsets, rates, changed_paths=None):
    changed_paths = changed_paths or {}
    return {
        sensor: tuple(
            rates[sensor] * (
                emitted + abs(position - source_x)
                + changed_paths.get((sensor, index), 0)
            ) + offsets[sensor]
            for index, emitted in enumerate(emissions)
        )
        for sensor, position in POSITIONS.items()
    }


def interval_ratios(records):
    return {
        sensor: Fraction(times[1] - times[0], times[2] - times[1])
        for sensor, times in records.items()
    }


def main():
    unit_rates = {sensor: 1 for sensor in POSITIONS}
    offsets_x2 = {"A": 2, "B": 2, "C": 5, "D": 1}
    two = observe(2, (0, 4), offsets_x2, unit_rates)
    offsets_x4 = {
        sensor: times[0] - abs(POSITIONS[sensor] - 4)
        for sensor, times in two.items()
    }
    alternate = observe(4, (0, 4), offsets_x4, unit_rates)
    assert two == alternate and offsets_x2 != offsets_x4
    local_gaps = {sensor: times[1] - times[0] for sensor, times in two.items()}
    assert set(local_gaps.values()) == {4}

    rates = {"A": 1, "B": 2, "C": 3, "D": 4}
    three = observe(2, (0, 4, 10), offsets_x2, rates)
    ratios = interval_ratios(three)
    assert set(ratios.values()) == {Fraction(2, 3)}
    changed = observe(2, (0, 4, 10), offsets_x2, rates, {("D", 2): 1})
    changed_ratios = interval_ratios(changed)
    assert all(changed_ratios[s] == Fraction(2, 3) for s in ("A", "B", "C"))
    assert changed_ratios["D"] != Fraction(2, 3)
    hidden_change = observe(2, (0, 4, 10), offsets_x2, rates,
                            {("D", 1): 2, ("D", 2): 5})
    hidden_ratios = interval_ratios(hidden_change)
    assert hidden_ratios["D"] == Fraction(2, 3)

    print(json.dumps({
        "model": "synthetic direct travel, stationary paths except named control",
        "two_events": {
            "observed_times": two,
            "source_x2_offsets": offsets_x2,
            "source_x4_offsets_same_times": offsets_x4,
            "local_intervals": local_gaps,
            "source_position_identified": False,
        },
        "three_events_affine_clocks": {
            "rates": rates,
            "observed_times": three,
            "within_sensor_interval_ratios": {
                sensor: str(value) for sensor, value in ratios.items()
            },
            "changed_path_at_D_third_event_ratio": str(changed_ratios["D"]),
            "hidden_path_changes_at_D_ratio": str(hidden_ratios["D"]),
        },
        "claim_ceiling": "model-relative invariants; no historical common-source proof",
    }, indent=2))


if __name__ == "__main__":
    main()
