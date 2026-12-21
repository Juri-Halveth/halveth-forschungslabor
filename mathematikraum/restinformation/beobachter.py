"""Phase 14. Learn a stationary binary channel from fresh two-child probes."""

import json
from fractions import Fraction as F
from itertools import product
from operator import and_, or_

from beziehungsbit import S, M, pair_scores


def children(law, rate, parent):
    """Two independent attempts. Missing is distinct from a measured zero."""
    p = {None: 1-S, 0: F(0), 1: F(0)}
    for noise, weight in enumerate((1-rate, rate)):
        p[law(parent, noise)] += S*weight
    return {(a, b): p[a]*p[b] for a, b in product(p, repeat=2)}


def history(law, rate):
    tables = pair_scores(children(law, rate, 0), children(law, rate, 1),
                         {"full": lambda a, b: (a, b)})
    return tables["full"][(0, 1), (1, 1)]


def posterior(masses):
    if not sum(masses):
        raise ValueError("outside both hypotheses")
    return masses[1] / sum(masses)


def update(trials, independent_past=False):
    # Equal prior over the two laws, independent of the two fair roots.
    weights = []
    models = ((or_, M), (and_, 1-M))
    for law, rate in models:
        likelihood = F(1, 2)
        for parent, result in trials:
            likelihood *= children(law, rate, parent)[result]
        past = models if independent_past else ((law, rate),)
        for model in past:
            weights.append([likelihood*w/len(past) for w in history(*model)])
    return posterior([sum(pair) for pair in zip(*weights)])


def learn(law, rate, rounds):
    # One 0 and one 1 per round, each with two children.
    # Stop on the first diagnostic flip. Otherwise retain both hypotheses.
    undecided = F(1)
    for _ in range(rounds):
        for parent in (0, 1):
            same = F(0)
            for result, mass in children(law, rate, parent).items():
                if 1-parent in result:
                    inferred = or_ if parent == 0 else and_
                    assert not mass or inferred is law
                else:
                    same += mass
            undecided *= same
    return 1-undecided


def main():
    cases = {}
    for law, rate in product((or_, and_), (M, 1-M)):
        value = posterior(history(law, rate))
        assert value == (1/(1+rate**2) if law is or_ else 0)
        cases[f"{law.__name__} p={rate}"] = str(value)
    before = update([])
    after = update([(0, (0, 0))])
    assert before == F(8, 13) and after == F(16, 33)
    assert update([(0, (None, None))]) == before
    assert update([(0, (None, 1))]) == F(16, 17)
    assert update([(1, (0, None))]) == 0
    independent = update([(1, (0, None))], independent_past=True)
    assert independent == before
    try:
        update([(0, (1, None)), (1, (None, 0))])
    except ValueError:
        pass
    else:
        raise AssertionError("contradictory probes accepted")
    results = {}
    for rounds in (1, 4, 8, 16):
        probability = learn(or_, M, rounds)
        assert probability == learn(and_, 1-M, rounds) == 1-(1-S*M)**(2*rounds)
        results[rounds] = float(100*probability)
    print(json.dumps({"historical_xor_one": cases,
                      "two_law_prior_after_history": str(before),
                      "after_zero_returns_two_zeros": str(after),
                      "after_AND_witness_if_past_independent": str(independent),
                      "law_identified_percent_by_round": results}, indent=2))


if __name__ == "__main__":
    main()
