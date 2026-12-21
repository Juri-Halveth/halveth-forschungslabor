"""Exhaustive binary-grid shadow projections and deterministic-chain checks."""

import json
from collections import defaultdict


def projections(mask, size):
    rows = [0] * size
    columns = [0] * size
    slash = [0] * (2 * size - 1)  # top right to bottom left: row + column
    backslash = [0] * (2 * size - 1)  # top left to bottom right
    for row in range(size):
        for column in range(size):
            bit = (mask >> (row * size + column)) & 1
            rows[row] += bit
            columns[column] += bit
            slash[row + column] += bit
            backslash[row - column + size - 1] += bit
    return tuple(map(tuple, (rows, columns, slash, backslash)))


def groups(size, directions):
    result = defaultdict(list)
    for mask in range(1 << (size * size)):
        result[projections(mask, size)[:directions]].append(mask)
    return result


def stats(grouping):
    lengths = [len(candidates) for candidates in grouping.values()]
    return {"distinct_traces": len(lengths),
            "uniquely_reconstructed_originals": lengths.count(1),
            "largest_ambiguity_class": max(lengths)}


def with_cell(grouping, cell):
    return sum(len({(mask >> cell) & 1 for mask in candidates})
               for candidates in grouping.values())


def property_survives(grouping, property_fn):
    return all(len({property_fn(mask) for mask in candidates}) == 1
               for candidates in grouping.values())


def main():
    three = [groups(3, directions) for directions in range(1, 5)]
    four = [groups(4, directions) for directions in range(1, 5)]
    assert [stats(g)["distinct_traces"] for g in three] == [64, 328, 504, 512]
    assert [stats(g)["uniquely_reconstructed_originals"] for g in three] == [8, 230, 496, 512]
    assert [stats(g)["distinct_traces"] for g in four][2] == 59256
    assert stats(four[3]) == {"distinct_traces": 65280,
                              "uniquely_reconstructed_originals": 65024,
                              "largest_ambiguity_class": 2}
    assert [with_cell(three[2], i) for i in (0, 1, 2, 4, 6)] == [504, 512, 512, 504, 512]
    assert max(with_cell(four[2], i) for i in range(16)) == 62096
    assert max(with_cell(four[3], i) for i in range(16)) == 65536

    past_a = (1 << 2) | (1 << 3) | (1 << 7)
    past_b = (1 << 1) | (1 << 5) | (1 << 6)
    assert projections(past_a, 3)[:3] == projections(past_b, 3)[:3]
    assert projections(past_a, 3)[3] != projections(past_b, 3)[3]
    assert ((past_a >> 1) & 1) != ((past_b >> 1) & 1)
    assert not property_survives(three[2], lambda mask: (mask >> 1) & 1)
    assert property_survives(three[2], lambda mask: mask.bit_count())
    assert all(len(candidates) == 1 for candidates in three[3].values())

    print(json.dumps({
        "direction_order": ["rows", "columns", "slash_row_plus_column",
                            "backslash_row_minus_column"],
        "three_by_three": [stats(g) for g in three],
        "three_direction_plus_cell_distinct": {
            "top_left": with_cell(three[2], 0),
            "top_middle": with_cell(three[2], 1),
            "top_right": with_cell(three[2], 2),
            "center": with_cell(three[2], 4),
            "bottom_left": with_cell(three[2], 6),
        },
        "four_by_four_three_directions": stats(four[2]),
        "four_by_four_best_single_cell_distinct": max(
            with_cell(four[2], i) for i in range(16)),
        "four_by_four_four_directions": stats(four[3]),
        "four_by_four_four_directions_plus_best_cell_distinct": max(
            with_cell(four[3], i) for i in range(16)),
        "example_same_three_direction_trace": True,
        "example_top_middle_bit_differs": True,
        "shaded_cell_count_survives_three_directions": True,
        "top_middle_bit_survives_three_directions_alone": False,
        "claim_ceiling": "finite exact binary grids; no physical material experiment",
    }, indent=2))


if __name__ == "__main__":
    main()
