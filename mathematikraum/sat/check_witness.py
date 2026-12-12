"""Verify an XOR refutation from the original CNF without external libraries."""

import hashlib, itertools, json, sys
from pathlib import Path


def check(cnf, proof):
    data = Path(cnf).read_bytes()
    p = json.loads(Path(proof).read_text(encoding="utf8"))
    pinned = "8e18f556aac81645e8b9f285552e4b42e51710340a419ffddc44c4a79c5811aa"
    if hashlib.sha256(data).hexdigest() != pinned or p["sha256"] != pinned:
        raise ValueError("wrong original")
    clauses = set()
    count = 0
    for line in data.decode("ascii").splitlines():
        if not line or line.startswith(("p ", "c ")):
            continue
        *ls, end = map(int, line.split())
        if end != 0 or not all(1 <= abs(v) <= 576 for v in ls):
            raise ValueError("literal")
        clauses.add(frozenset(ls))
        count += 1
    if count != 8464:
        raise ValueError("clause count")
    odd = set()
    rhs = 0
    for variables, bit in p["rows"]:
        if (
            not 1 <= len(variables) <= 5
            or len(set(variables)) != len(variables)
            or bit not in (0, 1)
            or not all(type(v) == int and 1 <= v <= 576 for v in variables)
        ):
            raise ValueError("invalid parity")
        for assignment in itertools.product((0, 1), repeat=len(variables)):
            if sum(assignment) % 2 == bit:
                continue
            forbidden = frozenset(-v if b else v for b, v in zip(assignment, variables))
            if forbidden not in clauses:
                raise ValueError("missing original clause")
        odd.symmetric_difference_update(variables)
        rhs ^= bit
    if odd or rhs != 1:
        raise ValueError("no contradiction")
    print(f"UNSAT verified from {len(p['rows'])} equations: 0 = 1 (mod 2)")


if __name__ == "__main__":
    check(*sys.argv[1:])
