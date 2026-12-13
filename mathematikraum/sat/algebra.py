"""Bounded XOR operations. All variable bits are numbered from DIMACS literal 1."""

from collections import Counter
import itertools
from verify import need, witness, bits


def eliminate(rows, variant="off"):
    need(variant in ("off", "shortest_first", "low_pivot"), "unknown order")
    order = range(len(rows))
    if variant == "shortest_first":
        order = sorted(order, key=lambda i: rows[i][0].bit_count())
    basis = {}
    total = 0
    bad = None
    for i in order:
        m, b = rows[i]
        proof = 1 << i
        while m:
            v = m & -m if variant == "low_pivot" else 1 << (m.bit_length() - 1)
            if v not in basis:
                basis[v] = (m, b, proof)
                break
            a, e, c = basis[v]
            m ^= a
            b ^= e
            proof ^= c
            total += 1
        if not m and b and bad is None:
            bad = proof
    return basis, bad, total


def proof_ids(code):
    return [v.bit_length() - 1 for v in bits(code)]


def parameterize(n, basis, low=False):
    free = [1 << i for i in range(n) if 1 << i not in basis]
    mp = {v: (1 << i, 0) for i, v in enumerate(free)}
    for v, (mask, rhs, _) in sorted(basis.items(), reverse=low):
        m = 0
        for u in bits(mask ^ v):
            a, b = mp[u]
            m ^= a
            rhs ^= b
        mp[v] = (m, rhs)
    return [mp[1 << i] for i in range(n)], free


def check_parameters(n, rows, basis, mp, free):
    # Triangular, independent pivot equations lower-bound rank. An injective
    # affine map of the remaining bits satisfying every row proves equality.
    need(len(mp) == n and len(free) == n - len(basis), "dimension")
    need(
        all(v == mask & -mask for v, (mask, _, _) in basis.items())
        or all(v == 1 << (mask.bit_length() - 1) for v, (mask, _, _) in basis.items()),
        "triangular pivots",
    )
    for v, (mask, b, pr) in basis.items():
        need(v & mask and v.bit_count() == 1, "pivot")
        witness(rows, proof_ids(pr), (mask, b))
    for j, v in enumerate(free):
        need(mp[v.bit_length() - 1] == (1 << j, 0), "free bit")
    for mask, b in rows:
        out = 0
        for v in bits(mask):
            a, e = mp[v.bit_length() - 1]
            out ^= a
            b ^= e
        need((out, b) == (0, 0), "affine substitution")


def lift(mp, values):
    return [
        (i + 1) * (1 if (m & values).bit_count() % 2 ^ b else -1)
        for i, (m, b) in enumerate(mp)
    ]


def encode(n, rows):
    # Same truth table and extension order as the historical CNF translation.
    out = []
    for mask, rhs in rows:
        ids = [v.bit_length() for v in bits(mask)]
        if not ids:
            if rhs:
                out.append(())
            continue
        a = ids[0]
        for b in ids[1:]:
            n += 1
            out.extend([(a, b, -n), (a, -b, n), (-a, b, n), (-a, -b, -n)])
            a = n
        out.append((a if rhs else -a,))
    return n, out


def transfer(cs, mp, d):
    # Define one output variable per original variable. Every original clause
    # remains present, using the reconstructed outputs rather than free bits.
    equations = [(mask | (1 << (i + d)), rhs) for i, (mask, rhs) in enumerate(mp)]
    nn, defs = encode(d + len(mp), equations)
    return nn, defs + [
        tuple((abs(l) + d) * (1 if l > 0 else -1) for l in c) for c in cs
    ]


def to_cnf(n, cs):
    return (
        f"p cnf {n} {len(cs)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cs)
    ).encode()


def to_xor(n, rows, other):
    out = [f"p cnf {n} {len(other) + len(rows)}"]
    for mask, b in rows:
        ids = [x.bit_length() for x in bits(mask)]
        if not b:
            ids[0] *= -1
        out.append("x" + " ".join(map(str, ids)) + " 0")
    for c in other:
        out.append(" ".join(map(str, c)) + " 0")
    return ("\n".join(out) + "\n").encode()
