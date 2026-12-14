"""Independent checks for the original DIMACS bytes. No solver imports."""

from collections import Counter
import hashlib, itertools, re, subprocess
from pathlib import Path


def need(ok, why):
    if not ok:
        raise ValueError(why)


def dimacs(path, expected):
    path = Path(path)
    need(path.stat().st_size <= 32 * 1024**2, "input cap")
    data = path.read_bytes()
    need(hashlib.sha256(data).hexdigest() == expected, "CNF digest")
    n = m = None
    cs = []
    c = []
    for line in data.decode("ascii").splitlines():
        w = line.split()
        if not w or w[0] == "c":
            continue
        if w[0] == "p":
            need(
                n is None
                and len(w) == 4
                and w[1] == "cnf"
                and all(v.isdigit() for v in w[2:]),
                "header",
            )
            n, m = map(int, w[2:])
            need(n <= 100000 and m <= 1000000, "preflight")
            continue
        need(n is not None, "missing header")
        for s in w:
            need(re.fullmatch(r"0|-?[1-9][0-9]*", s), "literal syntax")
            l = int(s)
            need(abs(l) <= n, "literal index")
            if l:
                c.append(l)
            else:
                cs.append(tuple(c))
                c = []
    need(m == len(cs) and not c, "truncated DIMACS")
    return n, cs


def model(n, cs, lits):
    need(
        all(type(l) == int and 0 < abs(l) <= n for l in lits)
        and len(lits) == n
        and len({abs(l) for l in lits}) == n,
        "non-total assignment",
    )
    val = set(lits)
    need(all(val.intersection(c) for c in cs), "violated original clause")
    return True


def product(a, b):
    return {z for z, k in Counter(x | y for x in a for y in b).items() if k % 2}


def equation(c):
    need(len(c) <= 16, "polynomial expansion limit")
    p = {0}
    for l in c:
        v = 1 << (abs(l) - 1)
        p = product(p, {0, v} if l > 0 else {v})
    return p


def bits(x):
    while x:
        yield x & -x
        x &= x - 1


def substitute(poly, mapping):
    out = set()
    for term in poly:
        q = {0}
        for v in bits(term):
            need(len(q) * len(mapping[v]) <= 150000, "substitution cap")
            q = product(q, mapping[v])
        out ^= q
    return out


def terms(ts, n):
    need(
        all(type(k) == int and 0 <= k < 1 << n for k in ts) and len(set(ts)) == len(ts),
        "invalid monomial",
    )
    return set(ts)


def certificate(fs, c, n, sources=None):
    target = terms(c["goal"], n)
    need(target and all(v.bit_count() <= 1 for v in target), "expected affine goal")
    acc = set()
    for i, poly in c["factors"]:
        need(type(i) == int and 0 <= i < len(fs), "equation index")
        p = terms(poly, n)
        if sources is not None:
            need(all((i, j) in sources for j in p), "missing factor source")
        acc ^= product(fs[i], p)
    need(acc == target, "polynomial identity")
    return target


def replay(n, cs, record):
    """Compute every substitution from verified pivots. Never trust supplied fs."""
    free = [1 << i for i in range(n)]
    fs = list(map(equation, cs))
    derived = []
    monomials = sum(map(len, fs))
    count = 0
    contradiction = False
    for number, p in enumerate(record["proofs"]):
        d = len(free)
        need(
            not contradiction
            and p["variables"] == d
            and p["free_original_masks"] == free,
            "free variable mapping",
        )
        need(
            len(fs) == len(p["equations"])
            and all(terms(e, d) == f for f, e in zip(fs, p["equations"])),
            "CNF polynomial or substitution",
        )
        src = set()
        for i, t in p["sources"]:
            need(
                type(i) == type(t) == int and 0 <= i < len(fs) and 0 <= t < 1 << d,
                "source",
            )
            src.add((i, t))
        piv = {}
        for c in p["certificates"]:
            g = certificate(fs, c, d, src)
            count += 1
            if g == {0}:
                contradiction = True
                continue
            v = max(g)
            need(v not in piv or piv[v] == g, "ambiguous pivot")
            piv[v] = g
            derived.append([sum(free[t.bit_length() - 1] for t in g if t), int(0 in g)])
        remaining = [1 << i for i in range(d) if 1 << i not in piv]
        mapping = {v: {1 << j} for j, v in enumerate(remaining)}
        for v, g in sorted(piv.items()):
            mapping[v] = substitute(g - {v}, mapping)
        if "substitution" in p:
            need(
                p["substitution"] == [sorted(mapping[1 << i]) for i in range(d)],
                "declared substitution",
            )
        free = [free[v.bit_length() - 1] for v in remaining]
        if number + 1 < len(record["proofs"]):
            fs = [substitute(f, mapping) for f in fs]
    need(record["derived"] == derived, "affine projection")
    return dict(
        certificates=count,
        rank=n - len(free),
        monomials=monomials,
        contradiction=contradiction,
    )


def parity(mask, rhs):
    ids = [v.bit_length() for v in bits(mask)]
    need(len(ids) <= 12 and rhs in (0, 1), "parity width or bit")
    return {
        frozenset(-i if b else i for i, b in zip(ids, bs))
        for bs in itertools.product((0, 1), repeat=len(ids))
        if sum(bs) % 2 != rhs
    }


def groups(n, cs, rows):
    pool = {frozenset(c) for c in cs}
    used = set()
    for mask, b in rows:
        need(type(mask) == int and 0 < mask < 1 << n, "xor index")
        required = parity(mask, b)
        need(required <= pool, "missing XOR clause")
        used.update(required)
    return [c for c in cs if frozenset(c) not in used]


def witness(rows, indices, goal):
    m = b = 0
    for i in indices:
        need(type(i) == int and 0 <= i < len(rows), "proof index")
        x, y = rows[i]
        m ^= x
        b ^= y
    need((m, b) == tuple(goal), "GF(2) witness")


def events(n, original, rows, log):
    groups(n, original, rows)
    cs = list(
        dict.fromkeys(frozenset(c) for c in original if not any(-l in c for l in c))
    )
    for e in log:
        c = frozenset(e["clause"])
        guards = set()
        need(all(type(v) == int and 1 <= abs(v) <= n for v in c), "event literal")
        if e["kind"] == "conditional_xor":
            local = []
            for r in e["rows"]:
                g = set(r["guards"])
                guards.update(g)
                need(
                    all(
                        1 <= abs(l) <= n and not (r["mask"] >> (abs(l) - 1) & 1)
                        for l in g
                    ),
                    "guard alias",
                )
                res = []
                for j in r["clause_ids"]:
                    need(type(j) == int and 0 <= j < len(cs), "guard index")
                    res.append(cs[j] - g)
                groups(n, res, [(r["mask"], r["rhs"])])
                local.append((r["mask"], r["rhs"]))
            witness(local, range(len(local)), (e["mask"], e["rhs"]))
        elif e["kind"] == "xor":
            witness(rows, e["source_ids"], (e["mask"], e["rhs"]))
        elif e["kind"] == "poly":
            vs = e["variables"]
            ass = set(e["assumptions"])
            need(
                len(set(vs)) == len(vs)
                and all(1 <= v <= n for v in vs)
                and not set(vs) & {abs(l) for l in ass},
                "polynomial map",
            )
            # Factor indices address the local core, not the original clause list.
            # Only participating equations contribute assumptions to the proof.
            used = {i for i, _ in e["certificate"]["factors"]}
            fs = []
            core = zip(e["clauses"], e["residuals"], strict=True)
            for i, (j, res) in enumerate(core):
                need(type(j) is int and 0 <= j < len(cs), "clause index")
                need(set(res) <= cs[j], "residual clause")
                if i in used:
                    need(set(res) == cs[j] - ass, "conditional equation")
                fs.append(
                    equation(
                        [(vs.index(abs(l)) + 1) * (1 if l > 0 else -1) for l in res]
                    )
                )
            g = certificate(fs, e["certificate"], len(vs))
            need(len(g - {0}) <= 1, "non-unit goal")
            if g != {0}:
                ass.add(vs[max(g).bit_length() - 1] * (1 if 0 in g else -1))
            need(c == ass, "polynomial guards")
            cs.append(c)
            continue
        else:
            raise ValueError("unsupported event")
        need(
            guards <= c and c - guards in parity(e["mask"], e["rhs"]),
            "missing guard or wrong consequence",
        )
        cs.append(c)


def drat(cnf, proof, timeout, log):
    """Require an explicit final empty addition in textual DRAT, even for trivial input."""
    if not proof.is_file() or not 0 < proof.stat().st_size <= 128 * 1024**2:
        return False
    last = None
    with proof.open("rb") as f:
        for line in f:
            if not line.startswith((b"d ", b"c ")) and line.strip():
                last = line.strip()
    if last != b"0":
        return False
    try:
        with log.open("wb") as out:
            p = subprocess.run(
                ["drat-trim", str(cnf), str(proof)],
                stdout=out,
                stderr=subprocess.STDOUT,
                timeout=timeout,
            )
    except subprocess.TimeoutExpired:
        return False
    return (
        p.returncode == 0
        and b"s VERIFIED" in log.read_bytes().replace(b"\r", b"\n").splitlines()
    )
