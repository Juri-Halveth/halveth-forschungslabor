"""Exhaustive field-selection, erasure and one-bit-error limits for 4x4 grids."""

import json
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction

from schatten_und_ketten import groups


def collision_differences(grouping):
    differences = set()
    pairs = 0
    for candidates in grouping.values():
        for i, first in enumerate(candidates):
            for second in candidates[i + 1:]:
                differences.add(first ^ second)
                pairs += 1
    return tuple(sorted(differences)), pairs


def field_selections(differences, cells=16):
    counts = [[0] * (cells + 1) for _ in range(3)]
    minimum = [None] * 3
    optimal = [[], [], []]
    for selected in range(1 << cells):
        size = selected.bit_count()
        distance = min((selected & difference).bit_count()
                       for difference in differences)
        for threshold in (1, 2, 3):
            if distance < threshold:
                continue
            counts[threshold - 1][size] += 1
            index = threshold - 1
            if minimum[index] is None or size < minimum[index]:
                minimum[index] = size
                optimal[index] = [selected]
            elif size == minimum[index]:
                optimal[index].append(selected)
    return counts, minimum, optimal


def survival_probability(counts, survive):
    cells = len(counts) - 1
    return sum((count * survive**size * (1 - survive)**(cells - size)
                for size, count in enumerate(counts)), Fraction(0))


def random_original_identifiability(grouping, survive):
    # Inclusion-exclusion: a surviving field must hit every difference
    # between the chosen original and another member of its projection fiber.
    no_survivor_in = [(1 - survive)**size for size in range(17)]
    total = Fraction(0)
    for candidates in grouping.values():
        for original in candidates:
            differences = [original ^ other for other in candidates
                           if other != original]
            success = Fraction(0)
            for subset in range(1 << len(differences)):
                union = 0
                sign = 1
                for index, difference in enumerate(differences):
                    if (subset >> index) & 1:
                        union |= difference
                        sign = -sign
                success += sign * no_survivor_in[union.bit_count()]
            total += success
    return total / (1 << 16)


def main():
    three = groups(4, 3)
    four = groups(4, 4)
    fibers = Counter(map(len, three.values()))
    assert dict(sorted(fibers.items())) == {1: 54272, 2: 4016, 3: 672,
                                            4: 264, 5: 32}
    diff3, pair_count = collision_differences(three)
    diff4, pair_count_four = collision_differences(four)
    assert (len(diff3), pair_count, len(diff4), pair_count_four) == (13, 7936, 1, 256)

    counts3, minimum3, optimal3 = field_selections(diff3)
    counts4, minimum4, optimal4 = field_selections(diff4)
    assert minimum3 == [3, 4, 7]
    assert [len(options) for options in optimal3] == [8, 2, 24]
    assert minimum4 == [1, 2, 3]
    assert [len(options) for options in optimal4] == [8, 28, 56]
    marked_three = sum(1 << cell for cell in (2, 6, 7))
    marked_four = sum(1 << cell for cell in (2, 6, 7, 12))
    assert marked_three in optimal3[0] and marked_four in optimal3[1]
    assert counts3[0][3:5] == [8, 522]

    # Each of the 16 field records survives independently with probability 0.0001.
    # The three direction sums are assumed intact and always available.
    survive = Fraction(1, 10000)
    probability = survival_probability(counts3[0], survive)
    random_original_probability = random_original_identifiability(three, survive)
    with localcontext() as context:
        context.prec = 25
        probability_decimal = str(Decimal(probability.numerator) /
                                  Decimal(probability.denominator))
        random_original_decimal = str(Decimal(random_original_probability.numerator) /
                                      Decimal(random_original_probability.denominator))

    print(json.dumps({
        "model": "exact 4x4 binary grids; row, column and row+column sums intact",
        "fiber_size_distribution": dict(sorted(fibers.items())),
        "colliding_pairs": pair_count,
        "distinct_collision_differences": len(diff3),
        "minimum_fields_for_exact_known_erasure_unknown_error": minimum3,
        "number_of_optimal_selections": [len(x) for x in optimal3],
        "given_three_fields_optimal": True,
        "given_four_fields_optimal_for_known_erasure": True,
        "four_directions_minimum_fields": minimum4,
        "four_directions_optimal_selection_counts": [len(x) for x in optimal4],
        "random_exactly_three_survivors_success": "8/560 = 1/70",
        "random_exactly_four_survivors_success": "522/1820 = 261/910",
        "independent_field_survival_probability": "1/10000",
        "universal_reconstruction_probability_decimal": probability_decimal,
        "uniform_random_original_identifiable_probability_decimal": random_original_decimal,
        "claim_ceiling": "finite model with intact projections, independent field survival and uniform original prior for the second probability",
    }, indent=2))


if __name__ == "__main__":
    main()
