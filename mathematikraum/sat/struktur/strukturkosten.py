"""Exact shared structure for F,D over a common physical variable order.

ROBDD nodes use Shannon decomposition. Zero-suppressed nodes encode a family
of ANF monomials as lo XOR x*hi. Terminals represent {} and {empty set}.
"""

from functools import lru_cache
import itertools


def require(c, msg):
    if not c:
        raise ValueError(msg)


def reachable(nodes, roots):
    stack = list(roots)
    seen = set()
    while stack:
        t = stack.pop()
        if t >= 2 and t not in seen:
            seen.add(t)
            stack.extend(nodes[t][1:])
    return seen


class Family:
    def __init__(self, bd, cap):
        self.bd = bd
        self.cap = cap
        self.nodes = [(10**6, 0, 0), (10**6, 1, 1)]
        self.index = {}
        # Per-instance caches. A finished case releases the entire manager.
        for method in ("combine", "convert", "stats", "restore"):
            setattr(self, method, lru_cache(None)(getattr(self, method)))

    def make(self, k, a, b):
        if b == 0:
            return a
        key = k, a, b
        if key not in self.index:
            if len(self.nodes) >= self.cap:
                raise OverflowError("ZDD node budget")
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
        return self.index[key]

    def merge(self, a, b, union=False):
        if a == b:
            return a if union else 0
        if not a or not b:
            return a or b
        return self.combine(min(a, b), max(a, b), union)

    def combine(self, a, b, union):
        i, l1, h1 = self.nodes[a]
        j, l2, h2 = self.nodes[b]
        if i < j:
            l2, h2 = b, 0
        if i > j:
            l1, h1 = a, 0
        return self.make(
            min(i, j), self.merge(l1, l2, union), self.merge(h1, h2, union)
        )

    def convert(self, t):
        if t < 2:
            return t
        k, low, high = self.bd.nodes[t]
        a = self.convert(low)
        return self.make(k, a, self.merge(a, self.convert(high)))

    def restore(self, t):
        if t < 2:
            return t
        k, a, b = self.nodes[t]
        low = self.restore(a)
        return self.bd.mk(k, low, self.bd.app(6, low, self.restore(b)))

    def stats(self, t):
        # cardinality, empty set flag, singletons, maximum degree
        if t < 2:
            return t, t, 0, 0
        _, a, b = self.nodes[t]
        m, e, s, k = self.stats(a)
        n, f, j, d = self.stats(b)
        return m + n, e, s + f, max(k, 1 + d)

    def support(self, roots):
        r = 0
        for t in roots:
            r = self.merge(r, t, True)
        return r

    def products(self, u):
        m, e, s, _ = self.stats(u)
        return m - e - s

    def cost(self, f, d, c):
        fs, ds, cs = [[self.convert(t) for t in group] for group in (f, d, c)]
        for a, b, z in zip(fs, ds, cs, strict=True):
            require(
                self.merge(a, b) == z and self.restore(z) == self.merge_check(a, b),
                "ANF reconstruction",
            )
        require(
            [self.restore(t) for t in fs + ds + cs] == list(f) + list(d) + list(c),
            "individual roundtrip",
        )
        first, second, observed = map(self.support, (fs, ds, cs))
        both = self.merge(first, second, True)
        require(both == self.merge(first, observed, True), "support identity")
        # Deterministic product circuit: for each term, multiply in descending
        # variable order and share every suffix of size >= 2 between all outputs.
        closure = self.support(
            [both, *[self.nodes[t][2] for t in reachable(self.nodes, [both])]]
        )
        p, q, k = map(self.products, (first, second, both))
        refs = sum(self.stats(t)[0] for t in fs + ds)
        outside = sum(
            self.stats(self.merge(a, z, True))[0] - self.stats(z)[0]
            for a, z in zip(fs, cs)
        )
        require(
            refs == sum(self.stats(t)[0] for t in cs) + 2 * outside,
            "output reference identity",
        )
        joins = sum(max(0, self.stats(t)[0] - 1) for t in fs + ds)
        zf, zd = map(lambda r: reachable(self.nodes, r), (fs, ds))
        shared = zf | zd
        ands = sum(self.nodes[t][2] != 1 for t in shared)
        xors = sum(self.nodes[t][1] != 0 for t in shared)
        bf, bd = reachable(self.bd.nodes, f), reachable(self.bd.nodes, d)
        bc = reachable(self.bd.nodes, c)
        # Exact byte counts for a fixed representation of the shared BDD forest
        # (uint8 level, two uint32 children, two vectors of uint32 roots).
        return dict(
            products=k,
            separate_products=p + q,
            reused_products=p + q - k,
            lower_products=self.products(observed),
            references=refs,
            product_references=sum(self.products(t) for t in fs + ds),
            degree=max(self.stats(first)[3], self.stats(second)[3]),
            degree_F=self.stats(first)[3],
            degree_D=self.stats(second)[3],
            products_F=p,
            products_D=q,
            extra_references=2 * outside,
            f_terms=self.stats(first)[0],
            d_terms=self.stats(second)[0],
            distinct_terms=self.stats(both)[0],
            prefix_AND=self.products(closure),
            sum_XOR=joins,
            factor_nodes=len(shared),
            factor_reused=len(zf & zd),
            factor_AND=ands,
            factor_XOR=xors,
            bdd_F=len(bf),
            bdd_D=len(bd),
            bdd_shared=len(bf | bd),
            bdd_reused=len(bf & bd),
            bdd_edges=2 * len(bf | bd) + len(f) + len(d),
            bdd_common_with_C=len(bf & bc),
            forest_bytes=9 * len(bf | bd) + 4 * (len(f) + len(d)),
        )

    def merge_check(self, a, b):
        return self.bd.app(6, self.restore(a), self.restore(b))


def pareto(rows, obj):
    values = [tuple(row[k] for k in obj) for row in rows]
    return [
        i
        for i, v in enumerate(values)
        if not any(w != v and all(a <= b for a, b in zip(w, v)) for w in values)
    ]


def weight_intervals(rows, total, key, top):
    # Exact feasibility of every candidate on q in [0,+infinity).
    # q*(d_i-d_j)*top <= (s_j-s_i)*total for every competitor j.
    from fractions import Fraction

    winners = []
    for i, r in enumerate(rows):
        low, high = Fraction(0), None
        for other in rows:
            a = (r["distance"] - other["distance"]) * top
            b = (other[key] - r[key]) * total
            if a < 0:
                low = max(low, Fraction(b, a))
            elif a > 0:
                high = Fraction(b, a) if high is None else min(high, Fraction(b, a))
            elif b < 0:
                break
            if high is not None and low > high:
                break
        else:
            winners.append([i, str(low), str(high) if high is not None else None])
    return winners


def rankings(rows, total, weights):
    sizes = [
        "products",
        "references",
        "prefix_AND",
        "sum_XOR",
        "factor_AND",
        "factor_XOR",
        "bdd_shared",
        "bdd_edges",
        "forest_bytes",
    ]
    obj = ["distance", "affected", "flips", "degree", *sizes]
    result = dict(objectives=obj, front=pareto(rows, obj), structure={})
    # One ratio multiplies normalized structural cost relative to error rate.
    # Within-model only. A byte is never equated to an arithmetic operation.
    for key in ["bdd_shared", "prefix_AND", "factor_AND", "products"]:
        top = max(1, max(r[key] for r in rows))
        wins = {}
        for q in weights:
            score = [q * r["distance"] * top + r[key] * total for r in rows]
            wins[str(q)] = [i for i, s in enumerate(score) if s == min(score)]
        result["structure"][key] = dict(
            front=pareto(rows, ["distance", key]),
            max=top,
            distance_weight=wins,
            winning_intervals=weight_intervals(rows, total, key, top),
        )
    # A separate accounting of production vs repeated uses.
    result["product_ref"] = {}
    for q in weights:
        score = [q * r["products"] + r["references"] for r in rows]
        result["product_ref"][str(q)] = [
            i for i, s in enumerate(score) if s == min(score)
        ]
    return result


def gates(bd, order, net):
    # Number of physical wires, not just unique Boolean functions.
    bit = bd.wires(net, order)
    return {t: bit(t) for t in net}


def values(bd, roots, indices):
    def val(t):
        while t > 1:
            k, low, h = bd.nodes[t]
            t = h if k in indices else low
        return t

    return sum(val(t) << j for j, t in enumerate(roots))


def question(bd, order, roots, actual, limit, groups):
    # Landmarks for low-weight inputs, then pairwise XOR witnesses.
    # We include one per class against class 0 before increasing Hamming weight.
    from collections import Counter

    # Each disjoint comparison triple has exactly two zeros, in addition to
    # the zero function. This gives a universal lower bound on the worst bucket.
    witnesses = set()
    for eq, lt, gt in groups:
        require(all(not any(roots[i][1:]) for i in (eq, lt, gt)), "comparison width")
        u, v, w = (roots[i][0] for i in (eq, lt, gt))
        require(
            bd.app(14, bd.app(14, u, v), w) == 1
            and not any(
                bd.app(8, a, b) for a, b in itertools.combinations((u, v, w), 2)
            ),
            "trichotomy",
        )
        if not witnesses.intersection((eq, lt, gt)):
            witnesses.update((eq, lt, gt))
    require(any(not any(r) for r in roots), "zero class")
    bound = 1 + 2 * (len(witnesses) // 3)
    initial = limit - len(order)
    asks = {tuple()}
    # For single-layout words, X=10,Y=2 exercises a carry, a difference
    # and a common one. Both orderings are represented by the catalog.
    if len(order) >= 8:
        asks.add((2, 3, 6))
    for k in range(len(order)):
        asks.add((k,))
    for u, v in itertools.combinations(roots, 2):
        if len(asks) >= initial:
            break
        diff = next(bd.app(6, x, y) for x, y in zip(u, v) if x != y)
        ask = tuple(
            sorted(
                k for k, b in bd.counterexample(diff, range(len(order))).items() if b
            )
        )
        asks.add(ask)
    for k in (2, 3):
        for word in itertools.combinations(range(len(order)), k):
            if len(asks) >= initial:
                break
            asks.add(word)

    @lru_cache(None)
    def cost(s):
        preds = [values(bd, g, s) for g in roots]
        buckets = Counter(preds)
        return (
            max(buckets.values()),
            len(s),
            sum(v * v for v in buckets.values()),
            sorted(order[k] for k in s),
            preds,
            values(bd, actual, s),
        )

    best = min(cost(s) for s in asks)
    current = tuple(i for i, t in enumerate(order) if t in best[3])
    for bit in current:
        trial = tuple(i for i in current if i != bit)
        asks.add(trial)
        candidate = cost(trial)
        if candidate < best:
            best, current = candidate, trial
    worst, _, sq, q, pred, observed = best
    require(len(asks) <= limit and worst >= bound, "diagnostic bound")
    # Any first query leaves at least bound comparison/zero candidates
    # answering zero. They give only binary answers on *all* later questions.
    # Build a tree with the chosen optimum first query if possible.
    table = [cost(s) for s in sorted(asks)]
    depth = 1 + (bound - 1).bit_length()

    def partition(pred, items):
        groups = {}
        for i in items:
            groups.setdefault(pred[i], []).append(i)
        return groups

    def order_test(entry, items):
        sizes = [len(v) for v in partition(entry[4], items).values()]
        return max(sizes), sum(v * v for v in sizes), entry[1], entry[3]

    def tree(items):
        if len(items) == 1:
            return dict(index=items[0], depth=0)
        t = min(table, key=lambda e: order_test(e, items))
        parts = partition(t[4], items)
        if len(parts) < 2:
            return dict(unresolved=items, depth=len(roots))
        return branch(t, parts)

    def branch(t, parts):
        kids = [[a, tree(sub)] for a, sub in sorted(parts.items())]
        return dict(
            active=t[3], branches=kids, depth=1 + max(r["depth"] for a, r in kids)
        )

    adaptive = branch(best, partition(pred, range(len(roots))))
    if adaptive["depth"] <= len(roots):
        for i in range(len(roots)):
            node = adaptive
            while "index" not in node:
                use = {order.index(p) for p in node["active"]}
                node = dict(node["branches"])[values(bd, roots[i], use)]
            require(node["index"] == i, "adaptive path mismatch")
        require(adaptive["depth"] >= depth, "adaptive lower bound")
    return dict(
        adaptive=adaptive,
        depth_lower_bound=depth,
        optimal_depth=adaptive["depth"] == depth,
        largest_group=worst,
        collision_sum=sq,
        active=q,
        reference_values=pred,
        observed=observed,
        checked=len(asks),
        lower_bound=bound,
        comparison_classes=groups,
        scope="global_minimax" if worst == bound else "finite_probes",
        independent_answer="REQUIRED",
    )
