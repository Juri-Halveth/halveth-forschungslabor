"""Phases 15/16: ordered pairs, conditional on complete observations."""
import json
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb

from beziehungsbit import pair_scores


def channel(p, shared=False):
    """For shared pairs both children copy the same Bernoulli draw."""
    if not 0 <= p <= 1:
        raise ValueError("invalid probability")
    mixed = 0 if shared else p*(1-p)
    return {(0, 0): 1-p-mixed, (0, 1): mixed,
            (1, 0): mixed, (1, 1): p-mixed}


def masses(zero, one):
    # Direct enumeration of the four possible root assignments.
    rows = (zero, one)
    result = [F(0), F(0)]
    for i, j in product(range(2), repeat=2):
        result[i ^ j] += rows[i][0, 1]*rows[j][1, 1]/4
    return result


def grid():
    counts = Counter()
    for i, j in product(range(101), repeat=2):
        a, b = F(i, 100), F(j, 100)
        same, diff = masses(channel(a), channel(b))
        assert 4*(same-diff) == (a-b)**2*(a+b)*(1-a-b)
        if not same+diff:
            counts["impossible"] += 1
        elif same == diff:
            counts["tie"] += 1
        else:
            counts["different" if diff > same else "same"] += 1
    assert counts == dict(same=5000, different=5000, tie=197, impossible=4)
    return counts


def alarm(sequence):
    if len(sequence) != 8 or any(pair not in ((0,0),(0,1),(1,0),(1,1))
                                 for pair in sequence):
        raise ValueError("need eight complete binary pairs")
    return all(x == y for x, y in sequence) and 3 <= sequence.count((1,1)) <= 5


def check_alarm():
    # Exhaust all ordered sequences. Counts by number of individual ones.
    hits = Counter(sum(x+y for x, y in seq)
                   for seq in product(tuple(channel(F(1,2))), repeat=8)
                   if alarm(seq))
    assert hits == {2*j: comb(8,j) for j in (3,4,5)}
    for i in range(101):
        p = F(i,100)
        q = p*(1-p)
        rate = sum(n*p**s*(1-p)**(16-s) for s,n in hits.items())
        assert rate == 56*q**6*(1-4*q+2*q*q)+70*q**8
    return sum(hits.values())


def main():
    if not __debug__:
        raise RuntimeError("run without -O")
    counts = grid()
    zero = channel(F(1,4))
    answers = []
    for shared in (False, True):
        one = channel(F(1,2), shared)
        for k in (0,1):
            assert sum(w for pair,w in one.items() if pair[k]) == F(1,2)
        weights = masses(zero, one)
        ref = pair_scores(zero, one, {"full": lambda x,y: (x,y)})
        assert weights == ref["full"][(0,1),(1,1)]
        answers.append(weights[1]/sum(weights))
    assert answers == [F(16,35), F(8,9)]
    hits = check_alarm()
    print(json.dumps(dict(grid=counts, xor_one=list(map(str, answers)),
                          max_false_alarm=str(F(hits,2**16)),
                          shared_power=str(F(hits,2**8))), indent=2))


if __name__ == "__main__":
    main()
