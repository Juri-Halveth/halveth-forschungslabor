"""Phases 12–13. Exact binary decisions for a pair of independent OR trees."""

import json
from collections import defaultdict
from fractions import Fraction as F
from itertools import product

from fackel import survival_limit, two_generations

S, M = F(3, 4), F(1, 4)


def pair_scores(zero, one, views):
    """Joint masses for observation and XOR, with four equiprobable root pairs."""
    tables = {name: defaultdict(lambda: [0, 0]) for name in views}
    for a, b in product(zero.keys() | one.keys(), repeat=2):
        u, v = zero.get(a, 0), one.get(a, 0)
        w, z = zero.get(b, 0), one.get(b, 0)
        same, different = (u*w + v*z) * F(1, 4), (u*z + v*w) * F(1, 4)
        for name, view in views.items():
            weights = tables[name][view(a, b)]
            weights[0] += same
            weights[1] += different
    return tables


def accuracy(table):
    assert sum(sum(row) for row in table.values()) == 1
    return sum(max(row) for row in table.values())


def generation(n):
    if n == 1:
        def tree(bit):
            kernel = {None: 1-S, 0: S*(1-M)*(1-bit), 1: S*(M+(1-M)*bit)}
            return {(a, b): kernel[a]*kernel[b] for a, b in product(kernel, repeat=2)}
    elif n == 2:
        def tree(bit):
            return two_generations(bit, S, M)
    else:
        raise ValueError("full enumeration only for generations 1 and 2")

    tables = pair_scores(tree(0), tree(1), {
        "full": lambda a, b: (a, b),
        "unnamed": lambda a, b: frozenset((a, b)),
        "pooled": lambda a, b: ((a+b).count(0), (a+b).count(1)),
        "zeros": lambda a, b: (a+b).count(0),
        "none": lambda a, b: None,
        "only_A": lambda a, b: a,
        "any_zero": lambda a, b: 0 in a or 0 in b,
        "decision": lambda a, b: (0 in a) ^ (0 in b),
    })
    scores = {name: accuracy(table) for name, table in tables.items()}
    assert len(tables["full"]) == 3**(2**(n+1))
    assert scores["only_A"] == scores["none"] == F(1, 2)
    assert scores["full"] == scores["unnamed"] == scores["decision"]
    assert sum(row[bit] for bit, row in tables["decision"].items()) == scores["full"]
    r = 1
    for _ in range(n):
        r = 1 - (1 - S*(1-M)*r)**2
    assert scores["full"] == (1+r*r)/2
    assert scores["any_zero"] == F(1, 2) + r*r/4
    return {key: str(value) for key, value in scores.items()}


def combine(a, b):
    return tuple(x+y for x, y in zip(a, b, strict=True))


def counts(depth, s, m, visible, reveal_hidden=False):
    """Count zeros and ones at a cut, keeping each cut node with probability visible."""
    laws = [{(0, 0): 1-visible, (1-bit, bit): visible} for bit in (0, 1)]
    empty = (0, 0)
    if reveal_hidden:
        # An active subtree with no clean path can still produce ones.
        empty = (0, 0, 0)
        laws = [{(0, 0, 1): 1-visible, (1-bit, bit, 0): visible} for bit in (0, 1)]
    for _ in range(depth):
        children = []
        for parent in (0, 1):
            branch = defaultdict(F)
            branch[empty] = 1-s
            for extra, weight in ((0, 1-m), (1, m)):
                for key, mass in laws[parent | extra].items():
                    branch[key] += s*weight*mass
            pair = defaultdict(F)
            for a, b in product(branch, repeat=2):
                pair[combine(a, b)] += branch[a]*branch[b]
            children.append(pair)
        laws = children
    return pair_scores(*laws, {"pooled": combine, "zeros": lambda a, b: a[0]+b[0]})


def main():
    exact = [generation(n) for n in (1, 2)]
    for n, scores in enumerate(exact, 1):
        for name, table in counts(n, S, M, F(1)).items():
            assert accuracy(table) == F(scores[name])

    decisions = []
    for n, s, z in ((1, F(1, 2), 2), (1, S, 2), (2, S, 3), (3, S, 3)):
        same, different = counts(n, s, M, F(1))["zeros"][z]
        assert same != different
        decisions.append(int(different > same))
    assert decisions == [0, 1, 0, 1]

    # Either of the two children can provide a clean path.
    one_step = 1 - (1 - S*(1-M))**2
    for d in (1, 2):
        actual = counts(d+1, S, M, F(1))
        for view in ("zeros", "pooled"):
            oracle = counts(d, S, M, one_step, view == "pooled")
            assert accuracy(actual[view]) <= accuracy(oracle[view])

    r = survival_limit(S*(1-M))
    upper = [accuracy(counts(d, S, M, r, True)["pooled"]) for d in (1, 2, 3)]
    zero_upper = [accuracy(counts(d, S, M, r)["zeros"]) for d in (1, 2, 3, 4)]
    lower = F(1, 2) + r*r/4
    assert lower <= min(zero_upper) <= min(upper) <= (1+r*r)/2
    print(json.dumps({
        "exact_scores": exact, "zero_count_decisions": decisions,
        "full_limit": str((1+r*r)/2), "any_zero_limit": str(lower),
        "pooled_upper_by_cut": [str(v) for v in upper],
        "zero_count_upper_by_cut": [str(v) for v in zero_upper],
        "zero_count_upper_percent_approx": float(100*min(zero_upper)),
        "pooled_limit_percent_bounds_approx": [float(100*v) for v in (lower, min(upper))]
    }, indent=2))


if __name__ == "__main__":
    main()
