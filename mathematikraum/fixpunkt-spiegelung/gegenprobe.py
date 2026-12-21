"""Finite illustrations of the integer reflection theorem; not its proof."""

import json
import math


def reflect(center_twice: int, value: int) -> int:
    return center_twice - value


def main() -> None:
    window = range(-50, 51)
    observations = []
    for c in (0, 1):
        fixed = [n for n in window if reflect(c, n) == n]
        involution_holds_in_window = all(
            reflect(c, reflect(c, n)) == n for n in window
        )
        observations.append(
            {"c": c, "fixed_in_window": fixed,
             "involution_holds_in_window": involution_holds_in_window}
        )
    assert observations[0]["fixed_in_window"] == [0]
    assert observations[1]["fixed_in_window"] == []
    assert all(item["involution_holds_in_window"] for item in observations)
    print(json.dumps({
        "scope": "finite illustrations on integers -50 through 50",
        "reflections": observations,
        "pi_roots": [{"k": k, "value": math.exp(math.log(math.pi) / 2**k)}
                     for k in (0, 1, 2, 4, 8, 16, 32)],
        "claim_ceiling": "finite calculation; infinite result follows from written algebraic proof",
    }, indent=2))


if __name__ == "__main__":
    main()
