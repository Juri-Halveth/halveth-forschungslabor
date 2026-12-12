"""Frozen V5 independent architectures, hidden interfaces and bounded proof orders.

Call run() after putting the unmodified V4 root on sys.path. No oracle arguments
cross the discover(raw) boundary. The returned receipt is deterministic.
"""

from collections import Counter, defaultdict
from functools import reduce
from itertools import product
from math import gcd
import hashlib
import json
import time
from delta import E, R, L

PLAN_TEXT = '{"v":1,"seed":26121251,"families":["ripple","prefix","rows","carry_save","wallace","dadda","sparse","dense"],"dev":[3],"holdout":[4,6,8],"encoding":"xor-or-nand; scrambled complete triples","hidden_ports":"sinks with unique one/two-hot labels or UNKNOWN","negative":["missing","duplicate","contradiction","modified_proof","dead_outputs","symmetric_inputs"],"orders":["depth","place","fanout","support","dfs","cancellation","local"],"term_cap":4096,"operation_cap":50000,"bdd_cap":45000,"oracle_after":"packed exhaustive <=16 inputs","stress":["parity_product","or_all","shared_cancellation"],"regression":"separate V4 suite"}\n'
PLAN = json.loads(PLAN_TEXT)
PLAN_HASH = "471df5201141510ef2176bde13ba43a806ff800ccbefa9615df1bce12b0d7658"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode(
        "ascii"
    )


need = R.require


class Generator:
    """All emitted binary gates have a unique functional output on the triple."""

    def __init__(self, w, alternate):
        self.w = w
        self.alt = alternate
        self.net = {}
        self.x = list(range(1, w + 1))
        self.y = list(range(w + 1, 2 * w + 1))

    def gate(self, op, a, b):
        need(a and b and a != b, "two inputs")
        z = 2 * self.w + 1 + len(self.net)
        self.net[z] = op, a, b
        return z

    def xor(self, a, b):
        if self.alt:
            return self.gate(14, self.gate(2, a, b), self.gate(4, a, b))
        return self.gate(8, self.gate(14, a, b), self.gate(7, a, b))

    def add3(self, terms):
        if len(terms) <= 1:
            return (terms or [0])[0], 0
        a, b = terms[:2]
        s = self.xor(a, b)
        c = self.gate(8, a, b)
        if len(terms) == 3:
            d = terms[2]
            return self.xor(s, d), self.gate(14, c, self.gate(8, s, d))
        return s, c

    def ripple(self, x, y):
        carry = 0
        out = []
        for a, b in zip(x, y, strict=True):
            s, carry = self.add3([i for i in [a, b, carry] if i])
            out.append(s)
        return out

    def prefix(self):
        # Parallel doubling of generate/propagate spans, one old layer per round.
        g = [self.gate(8, x, y) for x, y in zip(self.x, self.y)]
        p = bit = [self.xor(x, y) for x, y in zip(self.x, self.y)]
        d = 1
        while d < self.w:
            g, p = (
                g[:d]
                + [
                    self.gate(14, g[i], self.gate(8, p[i], g[i - d]))
                    for i in range(d, self.w)
                ],
                p[:d] + [self.gate(8, p[i], p[i - d]) for i in range(d, self.w)],
            )
            d *= 2
        return [bit[0]] + [self.xor(bit[i], g[i - 1]) for i in range(1, self.w)]

    def multiply(self, style):
        n = 2 * self.w
        rows = [
            [0] * i + [self.gate(8, x, y) for x in self.x] + [0] * (self.w - i)
            for i, y in enumerate(self.y)
        ]
        if style == "rows":
            return reduce(self.ripple, rows)
        if style == "carry_save":
            while len(rows) > 2:
                sums, carry = zip(
                    *(self.add3([t for t in col if t]) for col in zip(*rows[:3]))
                )
                rows = [list(sums), [0] + list(carry[:-1])] + rows[3:]
            return self.ripple(*rows)
        cols = [[p for p in bits if p] for bits in zip(*rows)]
        targets = [2]
        while targets[-1] < self.w:
            targets.append(3 * targets[-1] // 2)
        targets.pop()
        while max(map(len, cols)) > 2:
            limit = targets.pop() if style == "dadda" else 2
            stage = [[] for _ in cols]
            for i, old in enumerate(cols):
                while (
                    len(old) >= 3
                    if style == "wallace"
                    else len(old) + len(stage[i]) > limit
                ):
                    take = (
                        3
                        if style == "wallace"
                        else min(3, len(old) + len(stage[i]) - limit + 1)
                    )
                    need(len(old) >= take and i + 1 < n, "compression schedule")
                    s, c = self.add3(old[:take])
                    old = old[take:]
                    stage[i].append(s)
                    stage[i + 1].append(c)
                stage[i].extend(old)
            cols = stage
        return self.ripple(*zip(*(col + [0] * (2 - len(col)) for col in cols)))

    def build(self, family):
        if family == "ripple":
            return self.ripple(self.x, self.y)
        if family == "prefix":
            return self.prefix()
        if family == "sparse":
            t = [self.gate(8, a, b) for a, b in zip(self.x, self.y)]
            # Shared and duplicated products cancel in GF(2).
            extra = self.gate(8, self.x[0], self.y[0])
            return [reduce(self.xor, t + [t[0], extra])]
        if family == "dense":
            return [reduce(lambda a, b: self.gate(14, a, b), self.x + self.y)]
        return self.multiply(family)

    def dimacs(self, outs, seed, dead=False):
        # Restrict to reachable gates except the dedicated dead-sink control.
        keep = set(outs)
        if dead:
            keep.add(self.gate(8, self.x[-1], self.y[0]))
        for z in reversed(self.net):
            if z in keep:
                keep.update(self.net[z][1:])
        need(keep.issuperset(self.x + self.y) and 0 not in keep, "generator interface")
        ids = {v: i + 1 for i, v in enumerate(sorted(keep))}
        clauses = []
        for z, (op, a, b) in self.net.items():
            if z not in ids:
                continue
            for u, v in product((0, 1), repeat=2):
                k = op >> (2 * u + v) & 1
                clauses.append(
                    f"{-ids[a] if u else ids[a]} {-ids[b] if v else ids[b]} {ids[z] if k else -ids[z]} 0"
                )
        raw = (
            f"p cnf {len(ids)} {len(clauses)}\n" + "\n".join(clauses) + "\n"
        ).encode()
        raw, idx = E.shuffle(raw, seed)
        return raw, (idx[: 2 * self.w], [idx[ids[o] - 1] for o in outs])


def fixture(i, w, dead=False):
    family = PLAN["families"][i]
    gen = Generator(w, (i + w) % 2)
    return gen.dimacs(gen.build(family), PLAN["seed"] + 100 * w + i, dead)


def freeze():
    need(sha(PLAN_TEXT.encode()) == PLAN_HASH, "plan changed")
    return {
        f"{phase}-{w}-{i}": sha(fixture(i, w)[0])
        for phase in ("dev", "holdout")
        for w in PLAN[phase]
        for i in range(len(PLAN["families"]))
    }


FROZEN_HASH = "0651443fefba3e422effabf263b34033123cfeecd9c102e6b898475dc44c7535"


def validate(raw):
    # This experiment accepts exactly four distinct forbidden rows per gate.
    lines = raw.decode("ascii").splitlines()
    need(len(raw) < 1000000 and len(lines) <= 25000, "input budget")
    groups = defaultdict(set)
    for line in lines[1:]:
        *vals, end = map(int, line.split())
        need(len(vals) == 3 and end == 0, "gate clause")
        groups[tuple(sorted(map(abs, vals)))].add(tuple(sorted(vals)))
    need(
        len(lines) - 1 == 4 * len(groups) and all(len(c) == 4 for c in groups.values()),
        "malformed group",
    )
    rawnet, pins, stats = E.normalize(raw, [])
    if stats["forced"] != stats["groups"]:
        return None
    sinks = sorted(set(rawnet) - {t for _, a, b in rawnet.values() for t in (a, b)})
    need(4 <= len(pins) <= 16, "input count")
    return rawnet, pins, sinks


def infer(rawnet, pins, sinks):
    """No known outputs, operation, layout or original numbering.
    Only recognize full words whose every output is a sink, plus one ANF output.
    """
    w = len(pins) // 2
    g, idx = E.renumber(rawnet, pins)
    if len(sinks) == 1:
        return [("anf", pins, sinks)], 0
    if len(sinks) == w:
        # Two equal-weight inputs route to one output. Their simultaneous pulse
        # labels the successor output by its carry, including wrap at the top.
        one = [(1 << j, 0) for j in range(w)] + [(0, 1 << j) for j in range(w)]
        v, _ = R.signatures(g, w, one)
        groups = {t: list(R.bits(v[idx[t]])) for t in sinks}
        if sorted(sum(groups.values(), [])) != list(range(2 * w)) or any(
            len(group) != 2 for group in groups.values()
        ):
            return [], len(one)
        both = [sum(1 << j for j in groups[t]) for t in sinks]
        v, _ = R.signatures(g, w, [(u % (1 << w), u >> w) for u in both])
        order = []
        for i in range(w):
            target = 0 if not order else 1 << sinks.index(order[-1])
            hit = [t for t in sinks if v[idx[t]] == target and t not in order]
            if len(hit) != 1:
                return [], 3 * w
            order.extend(hit)
        return [
            ("add", [pins[groups[t][j]] for j in (0, 1) for t in order], order)
        ], 3 * w
    if len(sinks) != 2 * w:
        return [], 0
    # Discover matching diagonals on unordered primary pairs (V3).
    d = L.diagonals(g, w)
    probes = w * (2 * w - 1)
    answers = []
    seen = set()
    # Array of pulse pairs singles out bit positions 0..2w-2. The remaining
    # output is constrained by an all-ones pulse. Four-hot carry breaks reversal.
    samples = [(1 << i, 1 << j) for i in range(w) for j in range(w)] + [
        (3, 3),
        ((1 << w) - 1, (1 << w) - 1),
    ]
    wanted = [
        sum(((a * b >> k) & 1) << i for i, (a, b) in enumerate(samples))
        for k in range(2 * w)
    ]
    for bus in L.traces(d, w, pins):
        bus = list(sum(sorted([tuple(bus[:w]), tuple(bus[w:])]), ()))
        if tuple(bus) in seen:
            continue
        seen.add(tuple(bus))
        if len(seen) > 16:
            raise R.Limit("layout budget")
        net, mp = E.renumber(rawnet, bus)
        vals, _ = R.signatures(net, w, samples)
        probes += len(samples)
        sig = {vals[mp[s]]: s for s in sinks}
        if len(sig) == 2 * w and all(a in sig for a in wanted):
            answers.append(("mul", bus, [sig[a] for a in wanted]))
    return answers, probes


def schedule(net, ports, n, mode):
    """Pass an admissible elimination order by inverse topological numbering."""
    depth = {i: 0 for i in range(1, n + 1)}
    support = {i: 1 << (i - 1) for i in depth}
    place = {t: i for i, t in enumerate(ports)}
    uses = Counter()
    for z, (_, a, b) in net.items():
        depth[z] = 1 + max(depth[a], depth[b])
        support[z] = support[a] | support[b]
        uses.update((a, b))
    for z in reversed(net):
        for t in net[z][1:]:
            place[t] = min(place.get(t, len(ports)), place.get(z, len(ports)))
    if mode == "dfs":
        order = []
        visited = set()

        def visit(t):
            if t not in net or t in visited:
                return
            visited.add(t)
            for x in net[t][1:]:
                visit(x)
            order.append(t)

        for t in ports + list(net):
            visit(t)
    elif mode in ("fanout", "cancellation"):
        # Backwards from output frontier. Prioritize a parent about to lose
        # its last outstanding consumer. For cancellation, prefer siblings
        # whose parent support overlaps the last expanded term.
        ready = {i for i in net if not uses[i]}
        last = 0
        order = []

        def key(z):
            closes = sum(uses[t] == 1 for t in net[z][1:])
            if mode == "fanout":
                return closes, depth[z], z
            return (
                (support[z] & last).bit_count(),
                -((support[z] ^ last).bit_count()),
                closes,
                z,
            )

        while ready:
            i = max(ready, key=key)
            ready.remove(i)
            order.append(i)
            last = support[i]
            for t in net[i][1:]:
                uses[t] -= 1
                if t in net and not uses[t]:
                    ready.add(t)
        order.reverse()
    else:

        def key(z):
            level = (
                place[z]
                if mode == "place"
                else support[z].bit_count()
                if mode == "support"
                else 0
            )
            return level, depth[z], z

        order = sorted(net, key=key)
    need(len(order) == len(net), "order coverage")
    ids = {i: i for i in range(1, n + 1)}
    g = {}
    for i in order:
        op, a, b = net[i]
        need(a in ids and b in ids, "order")
        k = ids[i] = len(ids) + 1
        g[k] = op, ids[a], ids[b]
    return g, [ids[t] for t in ports], sha(encode(order))


def expand(net, ports, w, kind, mode):
    g, z, order = schedule(net, ports, 2 * w, mode)
    modulus = 1 << len(z)
    terms = [(1 << (t - 1), 1 << k) for k, t in enumerate(z)]
    if kind != "anf":
        terms.extend((m, -c) for m, c in R.spec_terms(kind, w))
    result = dict(order_sha256=order)
    try:
        if mode == "local":
            import local_linear as loc

            rows, cut = loc.identities(g, 2 * w)
            terms, stats = loc.eliminate(
                g, rows, terms, modulus, 2 * w, cap=PLAN["operation_cap"]
            )
            result.update(**cut, **stats, identities_sha256=sha(encode(rows)))
        data = R.reduce_poly(
            g, terms, modulus, term_cap=PLAN["term_cap"], work_cap=PLAN["operation_cap"]
        )
        rem = sorted(data.pop("remainder"))
        result.update(
            **data, remainder_terms=len(rem), remainder_sha256=sha(encode(rem))
        )
        if kind != "anf":
            result["status"] = "PROVED" if not rem else "COUNTEREXAMPLE"
            return result, None
        need(all(c == 1 and 0 <= m < 1 << (2 * w) for m, c in rem), "unexpanded ANF")
        result.update(
            status="PROVED", degree=max((m.bit_count() for m, c in rem), default=0)
        )
        return result, [m for m, c in rem]
    except R.Limit as e:
        result.update(status="RESOURCE_LIMIT", reason=str(e))
        return result, None


def diagram(net, ports, w, kind):
    bd = R.BDD(cap=PLAN["bdd_cap"])
    try:
        bit = bd.wires(net, [i for k in range(w) for i in (k + 1, k + w + 1)])
        roots = [bit(t) for t in ports]
        if kind == "anf":
            any_input = reduce(
                lambda a, b: bd.app(14, a, b), map(bit, range(1, 2 * w + 1))
            )
            match = roots == [any_input]
            return dict(
                nodes=len(bd.nodes),
                status="PROVED" if match else "UNKNOWN",
                target="OR_all",
            )
        target = bd.reference(
            kind,
            [bit(i + 1) for i in range(w)],
            [bit(i + w + 1) for i in range(w)],
            len(roots),
        )
        return dict(
            nodes=len(bd.nodes),
            status="PROVED" if roots == target else "COUNTEREXAMPLE",
            target=kind,
        )
    except R.Limit as e:
        return dict(nodes=len(bd.nodes), status="RESOURCE_LIMIT", reason=str(e))


def discover(raw):
    result = dict(sha256=sha(raw), bytes=len(raw))
    try:
        oriented = validate(raw)
        if not oriented:
            return dict(result, status="UNKNOWN", reason="ambiguous orientation")
        rawnet, pins, sinks = oriented
        w = len(pins) // 2
        specs, queries = infer(rawnet, pins, sinks)
        result.update(
            variables=len(rawnet) + len(pins),
            clauses=4 * len(rawnet),
            inputs=len(pins),
            probes=queries,
            candidates=len(specs),
            solutions=[],
        )
        for kind, bus, out in specs:
            net, mp = E.renumber(rawnet, bus)
            ports = [mp[i] for i in out]
            methods = {}
            polynomial = None
            for mode in PLAN["orders"]:
                data, anf = expand(net, ports, w, kind, mode)
                methods[mode] = data
                if anf is not None:
                    need(polynomial is None or polynomial == anf, "ANF order mismatch")
                    polynomial = anf
            bdd = diagram(net, ports, w, kind)
            states = {s["status"] for s in methods.values()} | {bdd["status"]}
            need(not {"COUNTEREXAMPLE", "PROVED"} <= states, "proof conflict")
            result["solutions"].append(
                dict(
                    kind=kind,
                    bus=bus,
                    outputs=out,
                    methods=methods,
                    bdd=bdd,
                    anf=polynomial,
                    status=next(
                        s
                        for s in (
                            "PROVED",
                            "COUNTEREXAMPLE",
                            "RESOURCE_LIMIT",
                            "UNKNOWN",
                        )
                        if s in states
                    ),
                )
            )
        hits = [q for q in result["solutions"] if q["status"] == "PROVED"]
        result["status"] = "PROVED" if len(hits) == 1 else "UNKNOWN"
        if not hits and any(
            q["status"] == "RESOURCE_LIMIT" for q in result["solutions"]
        ):
            result["status"] = "RESOURCE_LIMIT"
        return result
    except R.Limit as e:
        return dict(result, status="RESOURCE_LIMIT", reason=str(e))


def packed(raw, bus):
    """Independent post-discovery interpreter. Recover gate outputs by
    propagation from the external pins and evaluate every source clause."""
    n = len(bus)
    size = 1 << n
    full = (1 << size) - 1
    v = {p: (full // ((1 << (1 << k)) + 1)) << (1 << k) for k, p in enumerate(bus)}
    groups = defaultdict(list)
    for row in raw.decode().splitlines()[1:]:
        *ls, _ = map(int, row.split())
        groups[tuple(sorted(map(abs, ls)))].append(ls)
    steps = 0
    while groups:
        before = len(groups)
        for group in list(groups):
            free = [p for p in group if p not in v]
            if len(free) != 1:
                continue
            z = free[0]
            vals = [0, 0]
            for row in groups.pop(group):
                mask = full
                for lit in row:
                    if abs(lit) == z:
                        out = int(lit > 0)
                    else:
                        mask &= v[abs(lit)] ^ (full if lit > 0 else 0)
                vals[out] |= mask
                steps += 1
            need((vals[0] ^ vals[1]) == full, "inconsistent truth table")
            v[z] = vals[1]
        need(len(groups) < before, "unreachable gates")
    need(len(v) == int(raw.split()[2]), "wire coverage")
    return v, steps


def check(raw, d):
    try:
        # Exact byte-level replay of the bounded search. Includes the
        # substitution schedule and cut identities, not only the conclusion.
        if encode(discover(raw)) != encode(d):
            return "INVALID_CERTIFICATE"
        return d["status"]
    except (ValueError, TypeError, KeyError, IndexError, RecursionError, R.Limit):
        return "INVALID_CERTIFICATE"


def oracle(raw, hidden, family, w, d):
    bus, ports = hidden
    v, steps = packed(raw, bus)
    domain = 1 << (2 * w)
    mask = (1 << w) - 1
    if family in ("ripple", "prefix"):
        kind = "add"
        expected = [((a & mask) + (a >> w)) & mask for a in range(domain)]
    elif family == "sparse":
        kind = "anf"
        expected = [((a & mask) & (a >> w)).bit_count() & 1 for a in range(domain)]
    elif family == "dense":
        kind = "anf"
        expected = [int(a != 0) for a in range(domain)]
    else:
        kind = "mul"
        expected = [(a & mask) * (a >> w) for a in range(domain)]
    for j, z in enumerate(ports):
        pat = bytearray(domain // 8)
        for i, u in enumerate(expected):
            pat[i // 8] |= (u >> j & 1) << (i % 8)
        need(int.from_bytes(pat, "little") == v[z], "fixture fails direct arithmetic")
    matched = 0
    for sol in d.get("solutions", []):
        if sol["status"] != "PROVED":
            continue
        matched += 1
        need(sol["outputs"] == ports and sol["kind"] == kind, "wrong output")
        guess = sol["bus"]
        need(set(guess) == set(bus), "wrong pin set")
        if kind == "mul":
            need(guess in [bus, bus[w:] + bus[:w]], "factor weights")
        if kind == "add":
            need(
                all({bus[i], bus[i + w]} == {guess[i], guess[i + w]} for i in range(w)),
                "addition weights",
            )
        if kind == "anf":
            if family == "sparse":
                canonical = sorted(
                    (1 << guess.index(a)) | (1 << guess.index(b))
                    for a, b in zip(bus[:w], bus[w:])
                )
                need(sol["anf"] == canonical, "wrong sparse ANF")
            else:
                need(
                    sol["bdd"].get("target") == "OR_all"
                    and sol["bdd"]["status"] == "PROVED",
                    "dense OR proof",
                )
                if sol["anf"] is not None:
                    need(sol["anf"] == list(range(1, domain)), "wrong dense ANF")
    return dict(
        assignments=domain,
        clauses=steps,
        matching_proofs=matched,
        source_sha256=sha(encode(hidden)),
    )


def negative():
    raw, _ = fixture(0, 3)
    lines = raw.decode("ascii").splitlines()

    def change(replace):
        modified = lines[:]
        if replace is None:
            modified.pop()
            modified[0] = f"p cnf {int(lines[0].split()[2])} {len(modified) - 1}"
        else:
            modified[1] = replace
        return ("\n".join(modified) + "\n").encode()

    controls = {}
    same = next(
        line
        for line in lines[2:]
        if {abs(int(t)) for t in line.split()}
        == {abs(int(t)) for t in lines[1].split()}
    )
    first = lines[1].split()
    # Triple variables are scrambled. Choose a missing forbidden row rather
    # than duplicating an existing clause.
    first_three = list(map(int, first[:3]))
    placed = {tuple(sorted(map(int, line.split()))) for line in lines[1:]}
    for k in range(3):
        opposite = first_three.copy()
        opposite[k] *= -1
        if tuple(sorted(opposite + [0])) not in placed:
            break
    else:
        raise ValueError("no contradiction witness")
    conflict = lines[1:] + [" ".join(map(str, opposite + [0]))]
    # Exclude an additional admissible assignment on the same triple.
    conflict = [f"p cnf {int(lines[0].split()[2])} {len(conflict)}"] + conflict
    for key, case in [
        ("missing", change(None)),
        ("duplicate", change(same)),
        ("contradiction", ("\n".join(conflict) + "\n").encode()),
    ]:
        controls[key] = check(case, discover(raw))
        need(controls[key] == "INVALID_CERTIFICATE", "bad input accepted")
    proof = discover(raw)
    need(proof["status"] == "PROVED", "development case failed")
    proof["solutions"][0]["methods"]["local"]["identities_sha256"] = "0" * 64
    controls["modified_proof"] = check(raw, proof)
    need(
        controls["modified_proof"] == "INVALID_CERTIFICATE",
        "modified derivation accepted",
    )
    controls["dead_outputs"] = discover(fixture(0, 3, dead=True)[0])["status"]
    controls["symmetric_inputs"] = discover(
        b"p cnf 3 4\n1 2 -3 0\n1 -2 3 0\n-1 2 3 0\n-1 -2 -3 0\n"
    )["status"]
    need(
        controls["dead_outputs"] == controls["symmetric_inputs"] == "UNKNOWN",
        "hidden interface overclaim",
    )
    need(set(controls) == set(PLAN["negative"]), "control set changed")
    return controls


def pivot_control():
    """For m=2^k, a=2^v*u with odd u. Bezout gives a unit iff v=0.
    Multiplication by odd u^-1 preserves the row. Eliminate a coefficient b
    with q=floor(b/2^v), retaining b mod 2^v. Never divide the row by 2^v.
    For every even a, both 0 and 2^(k-1) solve ax=0, forbidding inversion.
    """
    units = nonunits = remainders = 0
    for k in range(1, 9):
        m = 1 << k
        for a in range(1, m):
            d = gcd(a, m)
            need((a & -a) == d and a * pow(a // d, -1, m) % m == d, "normalization")
            if d == 1:
                units += 1
                need(a * pow(a, -1, m) % m == 1, "odd unit")
            else:
                nonunits += 1
                need(a * (m // 2) % m == 0, "nonunit witness")
                try:
                    pow(a, -1, m)
                except ValueError:
                    pass
                else:
                    raise ValueError("inverted nonunit")
            for b in range(m):
                need(
                    (b - a * pow(a // d, -1, m) * (b // d)) % m == b % d, "elimination"
                )
                remainders += 1
    fa = []
    for a, b, c in product((0, 1), repeat=3):
        s = a ^ b ^ c
        u = (a & b) | ((a ^ b) & c)
        need(a + b + c == s + 2 * u, "adder identity")
        fa.append([a, b, c, s, u])
    return dict(
        powers=[1, 8],
        units=units,
        nonunits=nonunits,
        coefficient_pairs=remainders,
        full_adder=fa,
    )


def parity(w, interleaved):
    """Inner product has degree two. Grouped order retains every X prefix."""
    b = R.BDD(cap=PLAN["bdd_cap"])
    order = (
        [i for j in range(1, w + 1) for i in (j, j + w)]
        if interleaved
        else list(range(1, 2 * w + 1))
    )
    bit = b.wires({}, order)
    root = 0
    try:
        for i in range(1, w + 1):
            root = b.app(6, root, b.app(8, bit(i), bit(i + w)))
        used = set()

        def visit(t):
            if t >= 2 and t not in used:
                used.add(t)
                visit(b.nodes[t][1])
                visit(b.nodes[t][2])

        visit(root)
        need(
            len(used) == (4 * w - 2 if interleaved else 5 * (1 << (w - 1)) - 3),
            "inner product BDD",
        )
        return dict(status="PROVED", reachable=len(used), allocated=len(b.nodes))
    except R.Limit:
        return dict(status="RESOURCE_LIMIT", allocated=len(b.nodes))


def stress():
    # An OR of n independent inputs has 2^n-1 nonempty monomials, by
    # OR(P,x)=P+x+Px. Compute shared cancellation before ANF expansion.
    cases = []
    for n in (4, 8, 12, 16, 24, 32, 64):
        g = Generator(n // 2, False)

        def chain():
            return reduce(lambda a, b: g.gate(14, a, b), g.x + g.y)

        out = chain()
        second = chain()
        final = g.gate(6, out, second)
        root = g.gate(6, final, 1)

        def cost(net, t):
            try:
                result = R.reduce_poly(
                    net,
                    [(1 << (t - 1), 1)],
                    2,
                    term_cap=PLAN["term_cap"],
                    work_cap=PLAN["operation_cap"],
                )
                return dict(
                    status="PROVED",
                    terms=len(result["remainder"]),
                    peak=result["peak_terms"],
                    expanded=result["terms_expanded"],
                )
            except R.Limit:
                return dict(status="RESOURCE_LIMIT")

        dense = cost(g.net, out)
        if dense["status"] == "PROVED":
            need(dense["terms"] == (1 << n) - 1, "OR support")
        old = cost(g.net, root)
        # Exact structural hash-consing by full tuples, no digest collisions.
        labels = {i: i for i in range(1, n + 1)}
        shared = {}
        for i, (op, a, b) in g.net.items():
            label = op, labels[a], labels[b]
            labels[i] = shared.setdefault(label, n + len(shared) + 1)
        need(
            labels[out] == labels[second]
            and all(((6 >> (3 * i)) & 1) == 0 for i in (0, 1)),
            "XOR cancellation",
        )
        b = R.BDD(cap=PLAN["bdd_cap"])
        bit = b.wires(g.net, list(range(1, n + 1)))
        need(bit(root) == bit(1), "cancellation cross-check")
        cases.append(
            dict(
                inputs=n,
                or_gates=n - 1,
                or_monomials=str((1 << n) - 1),
                or_expansion=dense,
                cancelled_raw=old,
                after_sharing=dict(degree=1, terms=1, expansions=0),
                bdd_allocated=len(b.nodes),
            )
        )
    return dict(
        parity_product=[
            dict(w=w, interleaved=parity(w, True), grouped=parity(w, False))
            for w in (3, 4, 6, 8, 10, 12, 16)
        ],
        or_and_cancellation=cases,
    )


def run(timings=None):
    """Emit deterministic proof receipts. Optional timings dict is never replayed."""
    frozen = freeze()
    need(sha(encode(frozen)) == FROZEN_HASH, "fixture regeneration mismatch")
    rows = []
    for phase in ("dev", "holdout"):
        for w in PLAN[phase]:
            for i, family in enumerate(PLAN["families"]):
                case = f"{phase}-{w}-{i}"
                raw, hidden = fixture(i, w)
                need(sha(raw) == frozen[case], "wrong fixture")
                t0 = time.perf_counter_ns()
                d = discover(raw)
                t1 = time.perf_counter_ns()
                need(check(raw, d) == d["status"], "replay failed")
                t2 = time.perf_counter_ns()
                audit = oracle(raw, hidden, family, w, d)
                t3 = time.perf_counter_ns()
                rows.append(
                    dict(
                        case=case,
                        family=family,
                        w=w,
                        phase=phase,
                        proof=d,
                        proof_bytes=len(encode(d)),
                        audit=audit,
                    )
                )
                if timings is not None:
                    timings[case] = dict(
                        discover_ns=t1 - t0, replay_ns=t2 - t1, oracle_ns=t3 - t2
                    )
    summary = {}
    for phase in ("dev", "holdout"):
        part = [r for r in rows if r["phase"] == phase]
        summary[phase] = dict(
            cases=len(part),
            proved=sum(r["proof"]["status"] == "PROVED" for r in part),
            assignments=sum(r["audit"]["assignments"] for r in part),
            by_method={
                label: dict(
                    Counter(
                        sol["methods"][label]["status"]
                        for row in part
                        for sol in row["proof"]["solutions"]
                    )
                )
                for label in PLAN["orders"]
            },
        )
    return dict(
        schema="halveth.arch.v5",
        plan=PLAN,
        plan_sha256=PLAN_HASH,
        fixtures_sha256=FROZEN_HASH,
        summary=summary,
        rows=rows,
        negative=negative(),
        pivot=pivot_control(),
        stress=stress(),
    )
