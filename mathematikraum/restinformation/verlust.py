"""Phase 10. Exact finite counting with a bounded tail, no sampling."""

import json
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations
from math import comb

CELLS = tuple(1 << i for i in range(16))
ALL = sum(CELLS)
LINES = tuple(sum(bit for i, bit in enumerate(CELLS) if key(i) == j)
              for key, width in ((lambda i: i // 4, 4), (lambda i: i % 4, 4),
                                 (lambda i: sum(divmod(i, 4)), 7))
              for j in range(width))
CHANNELS = LINES + CELLS  # Keep the two single-cell diagonals as separate records.
P = Fraction(1, 10000)
LIMIT = 8


def singletons(lines, known):
    """Count originals with a unique observation. Subtract known cells first."""
    unknown = ALL ^ known
    steps = [0] * 16
    stride = 1
    for line in lines:
        remaining = line & unknown
        for i, bit in enumerate(CELLS):
            if bit & remaining:
                steps[i] += stride
        stride *= 1 + remaining.bit_count()

    # Each bit index encodes a vector of line sums in mixed radix.
    reachable, multiple = 1, 0
    for i, step in enumerate(steps):
        if CELLS[i] & unknown:
            shifted = reachable << step
            multiple |= (multiple << step) | (reachable & shifted)
            reachable |= shifted
    return (reachable ^ multiple).bit_count() << known.bit_count()


def small_sets():
    coverage, unique = Counter(), Counter()
    for n in range(LIMIT + 1):
        for lines in combinations(LINES, n):
            covered = 0
            for line in lines:
                covered |= line
            required = ALL ^ covered
            base = n + required.bit_count()
            if base > LIMIT:
                continue
            optional = [bit for bit in CELLS if bit & covered]
            for extra in range(LIMIT - base + 1):
                for fields in combinations(optional, extra):
                    coverage[base + extra] += 1
                    unique[base + extra] += singletons(lines, required | sum(fields))
    return coverage, unique


def distributions():
    # For each cell subset count records touching it. As an original this
    # gives positive readings. As forbidden cells this gives inclusion-exclusion.
    positive, signed = Counter(), Counter()
    for mask in range(1 << 16):
        hits = sum(bool(mask & channel) for channel in CHANNELS)
        positive[hits] += 1
        signed[31 - hits] += (-1) ** mask.bit_count()
    covers = [sum(weight * comb(available, k) for available, weight in signed.items())
              for k in range(32)]
    return positive, covers


def decimal(value):
    with localcontext() as context:
        context.prec = 24
        return str(Decimal(value.numerator) / Decimal(value.denominator))


def main():
    positive, covers = distributions()
    coverage, unique = small_sets()
    assert covers[:9] == [0, 0, 0, 0, 2, 54, 702, 6622, 50799]
    assert all(coverage[k] == covers[k] for k in range(LIMIT + 1))
    assert unique[4] == 32  # 16 constant-row patterns and 16 constant-column patterns
    q = 1 - P
    existence = sum(n * (1 - q**hits) for hits, n in positive.items()) / 65536
    mass = [P**k * q**(31-k) for k in range(32)]
    lower = sum(total * mass[k] for k, total in unique.items()) / 65536
    upper = lower + sum(covers[k] * mass[k] for k in range(LIMIT + 1, 32))
    assert Fraction("4.9186089488e-20") <= lower <= upper <= Fraction("4.9186089996e-20")
    print(json.dumps({
        "survival_per_record": str(P), "uniform_originals": 65536,
        "any_record": decimal(1 - q**31), "positive_witness": decimal(existence),
        "covering_sets_by_size": covers, "unique_original_set_pairs": dict(sorted(unique.items())),
        "unique_probability_bounds_rounded": [decimal(lower), decimal(upper)],
        "unique_bounds_exact": [str(lower), str(upper)],
        "existence_to_unique_ratio_rounded": [decimal(existence / upper), decimal(existence / lower)]
    }, indent=2))


if __name__ == "__main__":
    main()
