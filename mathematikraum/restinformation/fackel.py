"""One origin bit, fresh descendants and optional unobserved OR inputs."""

import json
from fractions import Fraction as F
from itertools import product


def survival_limit(edge):
    if not 0 <= edge <= 1:
        raise ValueError("invalid edge probability")
    return F(0) if edge <= F(1, 2) else (2 * edge - 1) / edge**2


def survival_bounds(edge, depth, digits=24):
    """Enclose the depth-n recursion with outward rounding on [0,1]."""
    if not 0 <= edge <= 1 or depth < 0:
        raise ValueError("invalid edge probability or depth")
    scale = 10**digits
    a, b = edge.numerator, edge.denominator
    divisor = scale * b**2

    def numerator(x):
        return a * x * (2 * b * scale - a * x)

    low = high = scale
    for _ in range(depth):
        updated = numerator(low) // divisor, -(-numerator(high) // divisor)
        if updated == (low, high):
            break  # The same enclosure remains valid at every later depth.
        low, high = updated
    return F(low, scale), F(high, scale)


def two_generations(bit, edge, mixing):
    """Enumerate all six edges. None denotes a lost branch."""
    events = ((None, 1 - edge), (0, edge * (1 - mixing)), (1, edge * mixing))
    outcomes = {}
    for history in product(events, repeat=6):
        nodes = [bit]
        weight = F(1)
        for i, (extra, chance) in enumerate(history):
            parent = nodes[i // 2]
            nodes.append(None if parent is None or extra is None else parent | extra)
            weight *= chance
        leaves = tuple(nodes[-4:])
        if weight:
            outcomes[leaves] = outcomes.get(leaves, 0) + weight
    assert sum(outcomes.values()) == 1
    return outcomes


def main():
    edge = F(3, 4)
    results = {}
    for mixing in (F(0), F(1, 4)):
        zero, one = (two_generations(bit, edge, mixing) for bit in (0, 1))
        effective = edge * (1 - mixing)
        expected = 1 - (1 - effective * (1 - (1 - effective)**2))**2
        certain_zero = sum(w for leaves, w in zero.items() if leaves not in one)
        certain_one = sum(w for leaves, w in one.items() if leaves not in zero)
        assert certain_zero == expected
        assert certain_one == (0 if mixing else expected)
        low, high = survival_bounds(effective, 10**6)
        limit = survival_limit(effective)
        assert low <= limit <= high and high - low < F(1, 10**20)
        results[str(mixing)] = {
            "depth_2_identified_given_zero": str(certain_zero),
            "depth_2_identified_given_one": str(certain_one),
            "depth_1000000_identified_given_zero_bounds": [str(low), str(high)],
            "limit_identified_given_zero": str(limit),
            "limit_identified_given_one": str(0 if mixing else limit),
            "limit_uniform_bit_identified": str(limit / 2 if mixing else limit),
        }
    assert survival_limit(F(1, 10000)) == survival_limit(F(1, 2)) == 0
    print(json.dumps({"edge_survival": str(edge), "by_hidden_OR_probability": results},
                     indent=2))


if __name__ == "__main__":
    main()
