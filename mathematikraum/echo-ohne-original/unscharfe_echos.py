"""Conservative exact clock-scale interval under bounded timestamp error."""

import json
from fractions import Fraction as F

from drei_positionen import four_times, features


def squared_scale_interval(records, displacement, timestamp_error):
    delta, error = F(displacement), F(timestamp_error)
    if delta <= 0 or error < 0 or len(records) != 3:
        raise ValueError("invalid movement or error bound")
    gaps = []
    for record in records:
        a, b, c, d = sorted(map(F, record))
        features(record)  # Four observations, including coincident echoes.
        if min(b - a, c - b, d - c) <= 2 * error:
            raise ValueError("echo ordering cannot be certified")
        observed_gap = b - a
        gaps.append((max(F(0), observed_gap - 2 * error),
                     observed_gap + 2 * error))
    (l0, h0), (lm, hm), (ld, hd) = gaps
    lower_q = l0 * l0 - 2 * hm * hm + ld * ld
    upper_q = h0 * h0 - 2 * lm * lm + hd * hd
    return lower_q / (2 * delta * delta), upper_q / (2 * delta * delta)


def main():
    delta, epsilon = F(1, 2), F(1, 100)
    model = F(8), F(4), F(3), F(1)
    exact = tuple(four_times(*model, step, 0)
                  for step in (F(0), delta / 2, delta))
    perturbations = ((F(1, 200), -F(1, 200), F(0), F(1, 200)),
                     (-F(1, 200), F(0), F(1, 200), F(0)),
                     (F(0), F(1, 200), -F(1, 200), F(0)))
    noisy = tuple(tuple(t + e for t, e in zip(row, changes))
                  for row, changes in zip(exact, perturbations))
    low, high = squared_scale_interval(noisy, delta, epsilon)
    assert low <= 1 <= high and low > 0

    missing = noisy[0][:3]
    try:
        squared_scale_interval((missing, noisy[1], noisy[2]), delta, epsilon)
    except ValueError:
        pass
    else:
        raise RuntimeError("missing echo was accepted")

    print(json.dumps({
        "timestamp_error_bound": str(epsilon),
        "true_scale_squared": "1",
        "conservative_scale_squared_interval": [str(low), str(high)],
        "missing_echo_rejected": True,
        "claim_ceiling": "bounded interval for a known four-echo pairing, not noisy geometry recovery",
    }, indent=2))


if __name__ == "__main__":
    main()
