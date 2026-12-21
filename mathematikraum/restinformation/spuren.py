"""Phase 18. Exact, fixed-length inference from three aligned noisy bit streams."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb

from urspruenge import PARTS, check, intervene, law


def category(row):
    # 0 = unanimous, 1/2/3 = A/B/C alone differs
    if len(row) != 3 or any(x not in (0, 1) for x in row):
        raise ValueError("expected three bits")
    return 0 if len(set(row)) == 1 else row.index(int(sum(row) == 1)) + 1


def weights(part):
    # Independent flips with probability 1/10. Denominator 1000 per round.
    raw = Counter()
    for original, mass in law(part).items():
        for errors in product((0, 1), repeat=3):
            row = tuple(x ^ y for x, y in zip(original, errors))
            raw[row] += mass * 9**(3-sum(errors))
    bins = [0]*4
    for row, w in raw.items():
        check(w == raw[tuple(1-x for x in row)])
        bins[category(row)] += w
    check(sum(bins) == 1000 and all(w.denominator == 1 for w in bins))
    return tuple(map(int, bins))


TABLE = {p: weights(p) for p in PARTS}


def decide(scores):
    ranked = sorted(scores, key=scores.get, reverse=True)
    first, second = ranked[:2]
    return first if scores[first] >= 80*scores[second] else "open"


def infer(rows):
    scores = dict.fromkeys(PARTS, 1)
    for row in rows:
        k = category(row)
        for p in PARTS:
            scores[p] *= TABLE[p][k]
    return decide(scores)


def coincidence(rows):
    """Conditional null probability of exact agreement or better, ties included.

    The statistic is binary: all channels identical throughout the block, or not.
    Under independent iid streams, conditioning on each ones count removes bias.
    """
    rows = list(rows)
    if not rows:
        raise ValueError("empty block")
    if any(category(row) for row in rows):
        return F(1)
    return F(1, comb(len(rows), sum(row[0] for row in rows))**2)


def evaluate(n):
    # Multinomial enumeration. Same category counts imply identical decisions.
    powers = {p: [[w**j for j in range(n+1)] for w in TABLE[p]] for p in PARTS}
    totals = {p: Counter() for p in PARTS}
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                d = n-a-b-c
                multiplicity = comb(n,a)*comb(n-a,b)*comb(n-a-b,c)
                scores = {p: x[a]*y[b]*z[c]*t[d] for p,(x,y,z,t) in powers.items()}
                answer = decide(scores)
                for p, score in scores.items():
                    totals[p][answer] += multiplicity*score
    for p, counts in totals.items():
        check(sum(counts.values()) == 1000**n)
        check(sum(v for k,v in counts.items() if k not in (p,"open"))*20 <= 1000**n)
    return totals


def main():
    for i in range(3):
        check(sorted(Counter(intervene(p,i) for p in PARTS).values()) == [1,1,1,2])
    for i,j in combinations(range(3),2):
        check(len({(intervene(p,i),intervene(p,j)) for p in PARTS}) == 5)
    check(TABLE["000"] == (730,90,90,90))
    check(TABLE["001"] == (410,90,90,410))
    check(TABLE["012"] == (250,)*4)
    check(infer([]) == "open")
    # Enumeration cross-check: all 8^3 observed sequences with direct row likelihoods.
    short = evaluate(3)
    direct = {p: Counter() for p in PARTS}
    for rows in product(tuple(product((0,1), repeat=3)), repeat=3):
        answer = infer(rows)
        for p in PARTS:
            w = 1
            for row in rows:
                w *= TABLE[p][category(row)]
            direct[p][answer] += w
    check(all(direct[p] == Counter({k:8*v for k,v in short[p].items()}) for p in PARTS))
    bits = tuple(map(int, "01101001"))
    check(infer(zip(bits,bits,bits)) == "000")
    check(infer([(0,0,0)]*8) == "000")  # also possible from three constant sources
    check(coincidence(zip(bits,bits,bits)) == F(1,4900))
    check(coincidence([(0,0,0)]*8) == 1)
    balanced = [s for s in product((0,1), repeat=8) if sum(s) == 4]
    check(sum(bits == y == z for y,z in product(balanced,repeat=2)) == 1)
    print("conditional coincidence", coincidence(zip(bits,bits,bits)),
          coincidence([(0,0,0)]*8))
    print("rounds true correct% open% wrong%")
    for n in (8, 32, 64):
        for p, counts in evaluate(n).items():
            right = F(counts[p],1000**n)
            unknown = F(counts["open"],1000**n)
            print(n, p, *(f"{100*float(x):.6f}" for x in (right, unknown, 1-right-unknown)))


if __name__ == "__main__":
    main()
