"""Rückwärtsrechnung für mehrere Ziele über GF(2). Siehe Historie.md."""

import hashlib
import itertools
import json
import sys
from collections import Counter
from functools import reduce
from operator import xor
from pathlib import Path


FIXTURE = "0b2090861cfd05bc0f371671b531997def72af5c3734c97409bd74629820f6ee"
COSTS = [
    [113, 395],
    [160, 250],
    [100, 350],
    [85, 260],
    [83, 246],
    [77, 201],
    [78, 195],
    [79, 187],
]


def require(condition):
    if not condition:
        raise ValueError("Invariante der Rückwärtsrechnung verletzt")


def score(plan):
    return [sum(map(bool, plan)), sum(m.bit_count() for m in plan)]


def combine(seq):
    return reduce(xor, seq, 0)


def apply(columns, plan, n):
    require(len(columns) == len(plan) and all(0 <= m < 1 << n for m in plan))
    return [combine(a for a, m in zip(columns, plan) if m >> b & 1) for b in range(n)]


def divide(pivots, x):
    """Eliminate even below a missing pivot. This gives a linear remainder."""
    remainder = coeffs = 0
    while x:
        k = x.bit_length() - 1
        if k in pivots:
            v, c = pivots[k]
            x ^= v
            coeffs ^= c
        else:
            remainder |= 1 << k
            x ^= 1 << k
    return remainder, coeffs


def basis(columns):
    pivots = {}
    for i, x in enumerate(columns):
        r, c = divide(pivots, x)
        if r:
            pivots[r.bit_length() - 1] = r, c ^ (1 << i)
    return pivots


def repair(columns, original, keep, n):
    """Reconstruct all masks for a prescribed independent support, or reject."""
    removed = [0 if i in keep else m for i, m in enumerate(original)]
    pivots = basis(columns[i] for i in keep)
    require(len(pivots) == len(keep))
    result = [m ^ z for m, z in zip(original, removed)]
    for bit, loss in enumerate(apply(columns, removed, n)):
        remainder, coefficients = divide(pivots, loss)
        if remainder:
            return None
        for j, i in enumerate(keep):
            result[i] ^= ((coefficients >> j) & 1) << bit
    require(apply(columns, result, n) == apply(columns, original, n))
    return result


def quotient(columns, plan):
    active = [i for i, m in enumerate(plan) if m]
    outside = [i for i, m in enumerate(plan) if not m]
    pivots = basis(columns[i] for i in active)
    require(len(pivots) == len(active))
    residues, lifts = zip(*(divide(pivots, columns[i]) for i in outside))
    axes = sorted(basis(residues))
    short = [sum(((v >> k) & 1) << j for j, k in enumerate(axes)) for v in residues]
    require(len(basis(short)) == len(axes) == len(basis(columns)) - len(active))
    return active, outside, short, lifts


def fixture():
    raw = (
        Path(__file__)
        .with_name("produktpool.json")
        .read_bytes()
        .replace(b"\r\n", b"\n")
    )
    require(hashlib.sha256(raw).hexdigest() == FIXTURE)
    data = json.loads(raw)
    columns = [
        combine(1 << (m | t) for t in f)
        for f in data["f"]
        for m in range(128)
        if m.bit_count() <= 2
    ]
    targets = [combine(1 << m for m in g) for g in data["goals"]]
    require(len(columns) == 290 and len(basis(columns)) == 119)
    require(len(targets) == len(basis(targets)) == 7)
    return columns, targets, data["plans"], data["dependencies"]


def neighbourhood(columns, plan, n, dependencies, depth):
    """Bound cancellations before generating masks. List length bound via U(h)."""
    active, outside, residues, lifts = quotient(columns, plan)
    classes = [0] * (1 << n)
    for j, i in enumerate(active):
        classes[plan[i]] |= 1 << j
    total = [m.bit_count() for m in classes]
    tags = range(1, 1 << n)
    triples = [(a, c, a ^ c) for a, c in itertools.combinations(tags, 2)]
    cap = max(total[a] + total[b] + total[c] for a, c, b in triples)
    require(depth >= max(max(total), 2 * cap // 3) or depth == len(outside))
    inventory, directions, limits = Counter(), [], {}
    for ids in dependencies:
        require(0 < len(ids) <= depth and ids == sorted(set(ids)))
        require(0 <= ids[0] and ids[-1] < len(outside))
        require(combine(residues[j] for j in ids) == 0)
        h = sum(1 << j for j in ids)
        x = combine(lifts[j] for j in ids)
        directions.append((len(ids), h, x))
        inventory[len(ids)] += 1
    directions.sort()
    require(len(directions) == len(set(directions)))
    targets = apply(columns, plan, n)

    def update(changes):
        result = plan[:]
        for (_, h, x), tag in changes:
            for ids, mask in ((active, x), (outside, h)):
                for j, i in enumerate(ids):
                    if mask >> j & 1:
                        result[i] ^= tag
        require(apply(columns, result, n) == targets)
        require(len(basis(a ^ b for a, b in zip(plan, result))) == len(changes))
        return result

    rank_one = exits = 0
    best_exit = None
    short = pairs = surviving = rank_two = 0
    best = score(plan)
    for i, first in enumerate(directions):
        s, h, x = first
        inside = [(x & m).bit_count() for m in classes]
        if s <= max(total) or best_exit is None or s - max(total) <= best_exit[0]:
            for a in tags:
                increase = s - inside[a]
                if increase <= 0:
                    rank_one += 1
                    best = min(best, score(update([(first, a)])))
                elif best_exit is None or increase <= best_exit[0]:
                    if best_exit is None or increase < best_exit[0]:
                        exits, best_exit = 0, None
                    exits += 1
                    proposal = [increase, score(update([(first, a)])), hex(h), a]
                    if best_exit is None or proposal < best_exit:
                        best_exit = proposal
        # A rank-two space has three nonzero directions. Choose the shortest first.
        bound = max(inside[a] + inside[c] + total[b] - inside[b] for a, c, b in triples)
        limits[s] = max(limits.get(s, 0), bound)
        max_second = bound - (s + 1) // 2
        if max_second < s:
            continue
        require(max_second <= depth or depth == len(outside))
        short += 1
        for second in directions[i + 1 :]:
            t, g, y = second
            if t > max_second:
                break
            if ((h ^ g).bit_count(), h ^ g) <= (t, g):
                continue
            opened = (h | g).bit_count()
            if opened > bound:
                continue
            pairs += 1
            left, right, both = (
                [(m & p).bit_count() for m in classes] for p in (x & ~y, y & ~x, x & y)
            )
            if max(left) + max(right) + max(both) < opened:
                continue
            surviving += 1
            for a, b in itertools.permutations(tags, 2):
                closed = left[a] + right[b] + both[a ^ b]
                if closed >= opened:
                    rank_two += 1
                    cost = score(update([(first, a), (second, b)]))
                    require(cost[0] == len(active) + opened - closed)
                    best = min(best, cost)
    require(depth == len(outside) or best_exit[0] < depth + 1 - max(total))
    return dict(
        quotient_rank=len(basis(residues)),
        depth=depth,
        directions=len(directions),
        by_weight=[inventory[i] for i in range(1, depth + 1)],
        closing_cap=cap,
        caps_by_weight={str(k): v for k, v in limits.items()},
        shortest_candidates=short,
        spaces=pairs,
        after_partition=surviving,
        nonincreasing_rank1=rank_one,
        nonincreasing_rank2=rank_two,
        best=best,
        nearest_rank1_exits=exits,
        sample_exit=best_exit,
    )


def tiny_sums(residues, cap):
    """Enumerate cancellation sets up to size five. Split off first two terms."""
    require(1 <= cap <= 5)
    pairs = {}
    for i, x in enumerate(residues):
        if not x:
            yield (i,)
        for j in range(i + 1, len(residues)):
            y = x ^ residues[j]
            if not y and cap >= 2:
                yield i, j
            pairs.setdefault(y, []).append((i, j))
    for size in range(1, cap - 1):
        for suffix in itertools.combinations(range(len(residues)), size):
            if size == 3:
                i, j, k = suffix
                y = residues[i] ^ residues[j] ^ residues[k]
            else:
                y = combine(residues[i] for i in suffix)
            for a, b in pairs.get(y, ()):
                if b < suffix[0]:
                    yield (a, b) + suffix


def rank_one_component(columns, start, n, limit):
    """Breadth first, including ties. Stop explicitly if the model no longer fits."""
    targets = apply(columns, start, n)
    states, edges = [start], []
    for pos, plan in enumerate(states):
        active, outside, residues, lifts = quotient(columns, plan)
        slack = limit - len(active)
        cap = max(Counter(plan[i] for i in active).values()) + slack
        require(0 <= slack <= 1 and len(states) <= 32)
        adjacent = []
        for ids in tiny_sums(residues, cap):
            lift = combine(lifts[d] for d in ids)
            support = [i for j, i in enumerate(active) if lift >> j & 1]
            frequencies = Counter(plan[i] for i in support)
            support.extend(outside[d] for d in ids)
            for tag in range(1, 1 << n):
                if len(ids) - frequencies[tag] > slack:
                    continue
                new = plan[:]
                for i in support:
                    new[i] ^= tag
                require(apply(columns, new, n) == targets and score(new)[0] <= limit)
                if new not in states:
                    states.append(new)
                adjacent.append(states.index(new))
        edges.append(sorted(adjacent))
        require(pos not in adjacent and len(set(adjacent)) == len(adjacent))
    require(all(i in edges[j] for i, row in enumerate(edges) for j in row))
    return dict(limit=limit, costs=list(map(score, states)), adjacency=edges)


def control():
    # The independent 8-to-6 example from the rank-two supplement.
    plan = [1, 1, 2, 2, 3, 3, 3, 3] + [0] * 6
    q, c = [1, 2, 4, 7, 8, 11], [243, 0, 0, 0, 252, 0]
    columns = [1 << i for i in range(8)] + [(r << 8) | x for r, x in zip(q, c)]
    deps = [
        list(d)
        for s in range(1, 7)
        for d in itertools.combinations(range(6), s)
        if not combine(q[i] for i in d)
    ]
    require(sorted(tiny_sums(q, 5)) == sorted(tuple(d) for d in deps if len(d) <= 5))
    result = neighbourhood(columns, plan, 2, deps, 6)
    require(result["best"] == [6, 8] and result["nonincreasing_rank2"] == 1)
    return result


def rank_moves(s, t):
    """Generate every rank-decreasing rank-one move from s toward t."""
    delta = [x ^ y for x, y in zip(s, t)]
    tags = [0]
    for v, _ in basis(delta).values():
        tags.extend([x ^ v for x in tags])
    rep = {x: j for j, x in enumerate(tags)}
    coords = [rep[x] for x in delta]
    count = [Counter() for x in tags]
    for x, c in zip(s, coords):
        count[c][x] += 1
    for i in range(1, len(tags)):
        selected = [c for c in range(len(tags)) if (c & i).bit_count() % 2]
        baseline = sum(bool(v) for v in s) + sum(count[k][0] for k in selected)
        for j in selected:
            cost = baseline - sum(count[k][tags[j]] for k in selected)
            yield cost, tags[j], selected, coords


def paths(s, t, n, cap, peak=0):
    if n == 0:
        require(s == t)
        yield peak, [s]
        return
    for cost, tag, selected, coords in rank_moves(s, t):
        if cost <= cap:
            updated = [x ^ tag if c in selected else x for x, c in zip(s, coords)]
            require(score(updated)[0] == cost)
            for total, tail in paths(updated, t, n - 1, cap, max(peak, cost)):
                yield total, [s] + tail


def bridge79(A, B, start, end):
    """Minimize the peak before the length. Endpoints are exact mask plans."""

    def neighbours(p):
        active, outside, q, lifts = quotient(A, p)
        cap = max(Counter(m for m in p if m).values()) + 79 - len(active)
        require(cap == 6)
        # Split sorted index sets of size 4..6 after the first three indices.
        table = {}
        deps = []
        for size in range(1, 4):
            for ids in itertools.combinations(range(len(q)), size):
                v = combine(q[k] for k in ids)
                if not v:
                    deps.append(ids)
                if size == 3:
                    if v in table:
                        table[v] = (ids, table[v])
                    else:
                        table[v] = (ids, None)
        for size in range(1, 4):
            for ids in itertools.combinations(range(3, len(q)), size):
                v = combine(q[k] for k in ids)
                bucket = table.get(v)
                while bucket:
                    triple, bucket = bucket
                    if triple[2] < ids[0]:
                        deps.append(triple + ids)
        del table
        for ids in deps:
            lift = combine(lifts[d] for d in ids)
            support = [i for k, i in enumerate(active) if lift >> k & 1] + [
                outside[d] for d in ids
            ]
            freq = Counter(p[i] for i in support)
            for tag in range(1, 128):
                if len(active) + len(ids) - freq[tag] <= 79:
                    new = p[:]
                    for i in support:
                        new[i] ^= tag
                    require(apply(A, new, 7) == B and score(new)[0] <= 79)
                    yield new

    def enumerate_five():
        before, after = list(neighbours(start)), list(neighbours(end))
        lengths = Counter()
        found = []
        for s in before:
            for t in after:
                r = len(basis(a ^ b for a, b in zip(s, t)))
                lengths[r] += 1
                if r == 3:
                    for _, path in paths(s, t, 3, 79):
                        found.append([start] + path + [end])
                if r == 2:
                    left, right = list(neighbours(s)), list(neighbours(t))
                    for u in left:
                        for v in right:
                            if len(basis(a ^ b for a, b in zip(u, v))) == 1:
                                found.append([start, s, u, v, t, end])
        require(min(lengths) == 2)
        require(len(found) == len(set(tuple(map(bytes, path)) for path in found)))
        return lengths, found

    def order(path):
        weights = [score(p)[1] for p in path]
        return max(weights), sum(weights), weights, path

    def evidence(path):
        require(path[0] == start and path[-1] == end and len(path) == 6)
        require(all(apply(A, p, 7) == B and score(p)[0] <= 79 for p in path))
        steps = []
        for p, q in zip(path, path[1:]):
            (tag,) = {x ^ y for x, y in zip(p, q) if x != y}
            ids = [i for i in range(len(A)) if p[i] != q[i]]
            require(combine(A[i] for i in ids) == 0)
            steps.append(dict(tag=tag, indices=ids))
        return dict(costs=list(map(score, path)), steps=steps)

    require(len(basis(x ^ y for x, y in zip(start, end))) == 4)
    four = Counter(peak for peak, _ in paths(start, end, 4, len(A)))
    require(sum(four.values()) == 20160 and min(four) == 81)
    ranks, found = enumerate_five()
    peaks = Counter(order(p)[0] for p in found)
    require(peaks == {208: 4, 211: 2, 215: 3})
    return dict(
        peak_K_four_steps=dict(four),
        pair_ranks=dict(ranks),
        shortest_length_at_79=5,
        peaks=dict(peaks),
        paths=len(found),
        certificates=[evidence(p) for p in sorted(found, key=order)],
    )


def run():
    columns, targets, plans, deps = fixture()
    require(list(map(score, plans)) == COSTS)
    require(all(apply(columns, p, 7) == targets for p in plans))
    bridges = []
    initial = plans[4]
    for p in plans[5:]:
        keep = [i for i, m in enumerate(p) if m]
        require(repair(columns, initial, keep, 7) == p)
        require(repair(columns, initial, keep[1:], 7) is None)
        bridges.append(
            dict(
                cost=score(p),
                removed=sum(m and not u for m, u in zip(initial, p)),
                added=sum(not m and bool(u) for m, u in zip(initial, p)),
                rank=len(basis(m ^ u for m, u in zip(initial, p))),
            )
        )
    at77 = neighbourhood(columns, plans[5], 7, deps, 7)
    require(at77["nonincreasing_rank1"] == at77["nonincreasing_rank2"] == 0)
    components = [rank_one_component(columns, p, 7, 78) for p in plans[5:7]]
    require(
        len(components[0]["costs"]) == 5 and min(components[0]["costs"]) == COSTS[5]
    )
    require(len(components[0]["adjacency"][0]) == at77["nearest_rank1_exits"] == 4)
    require(COSTS[6] not in components[0]["costs"])
    return dict(
        bridge=bridge79(columns, targets, plans[5], plans[6]),
        fixture_sha256_lf=FIXTURE,
        pool=290,
        targets=7,
        costs=COSTS,
        reverse_from_83=bridges,
        at_77=at77,
        rank_one_components=components,
        rank_two_control=control(),
        direction_source="fixture_verified_membership",
        full_enumeration="rangzwei.cpp + --check-directions",
    )


def main(argv):
    if not argv:
        print(json.dumps(run(), sort_keys=True, indent=2))
    elif argv == ["--quotient"]:
        columns, _, plans, _ = fixture()
        print(*quotient(columns, plans[5])[2])
    elif argv == ["--check-directions"]:
        _, _, _, deps = fixture()
        actual = [list(map(int, line.split())) for line in sys.stdin]
        require(sorted(actual, key=lambda a: (len(a), a)) == deps)
        print(
            json.dumps(
                dict(
                    fixture_sha256_lf=FIXTURE,
                    directions=len(actual),
                    exact_list_match=True,
                )
            )
        )
    else:
        raise SystemExit("rueckwaerts.py [--quotient | --check-directions]")


if __name__ == "__main__":
    main(sys.argv[1:])
