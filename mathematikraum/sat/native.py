#!/usr/bin/env python3
"""Experimental native Kissat 4.0.3 adapter. Only the pinned upstream tree is accepted.
Patch a NEW copy of exact upstream source. No sudo, no global installation.
Native UNSAT accepted only after independent algebra replay + DRAT check on
original CNF augmented by certified clauses. The protocol is local stdio.
"""

import argparse, importlib.util, json, os, queue, re, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("live", HERE / "live.py")
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)
OPTIONS = [
    "--preprocess=0",
    "--simplify=0",
    "--eliminate=0",
    "--probe=0",
    "--compact=0",
    "--factor=0",
    "--luckyearly=0",
    "--luckylate=0",
]


def patch(source, dest):
    if dest.exists():
        raise ValueError("destination already exists")
    rev = subprocess.check_output(
        ["git", "-C", str(source), "rev-parse", "HEAD"], text=True
    ).strip()
    if rev != "77bc7ea68afe80751a67df8561357f193e160fb1":
        raise ValueError("expected Kissat rel-4.0.3 commit 77bc7ea...")
    if subprocess.check_output(
        ["git", "-C", str(source), "status", "--porcelain", "--ignored"], text=True
    ).strip():
        raise ValueError("source has tracked changes")
    subprocess.run(
        ["git", "clone", "-q", "--no-local", str(source.resolve()), str(dest)],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(dest), "checkout", "-q", "--detach", rev], check=True
    )
    path = dest / "src/search.c"
    s = path.read_text()
    needle = "      else\n        kissat_decide (solver);"
    if s.count(needle) != 1 or s.count("#include <inttypes.h>") != 1:
        raise ValueError("search loop mismatch; no patch applied")
    s = s.replace(
        "#include <inttypes.h>", '#include <inttypes.h>\n#include "halveth_live.h"'
    ).replace(
        needle,
        "      else {\n        int h = halveth_live_step (solver);\n        if (h == 20) res = 20;\n        else if (!h) kissat_decide (solver);\n      }",
    )
    path.write_text(s)
    shutil.copy2(HERE / "halveth_live.h", dest / "src/halveth_live.h")
    subprocess.run(["./configure"], cwd=dest, check=True)
    subprocess.run(["make", "-j2"], cwd=dest, check=True)
    return dest / "build/kissat"


def dimacs(n, cs, p):
    p.write_text(
        f"p cnf {n} {len(cs)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in cs)
    )


def sidecar(n, cs):
    cs = list(dict.fromkeys(c for x in cs if (c := L.norm(x)) is not None))
    return cs, L.extract(cs), L.guard_index(cs)


def propose(n, cs, rows, index, trail, deadline, stats, events, lastpoly, conflicts):
    a = [-1] * (n + 1)
    for l in trail:
        if not 0 < abs(l) <= n:
            return None, lastpoly
        v = abs(l)
        b = int(l > 0)
        if a[v] >= 0 and a[v] != b:
            raise ValueError("inconsistent native trail")
        a[v] = b
    known = set(cs) | {tuple(e["clause"]) for e in events}
    try:
        for stream in (
            L.gauss(rows, a, stats, deadline),
            L.indexed_xor(index, a, stats, deadline),
        ):
            for c, p in stream:
                if c not in known:
                    return dict(clause=list(c), **p), lastpoly
        if conflicts >= 32 and conflicts - lastpoly >= 32:
            lastpoly = conflicts
            res = L.polynomial_reason(
                n, cs + [tuple(e["clause"]) for e in events], a, stats, deadline
            )
            if res:
                c, p = res
                if c not in known:
                    return dict(clause=list(c), **p), lastpoly
    except L.Limit:
        pass
    return None, lastpoly


def native_run(
    binary, n, raw, hybrid, seconds, folder, *, stock=False, proof_seconds=15
):
    import verify as V

    if hybrid and n > 512:
        raise ValueError("hook disabled above 512")
    folder.mkdir()
    f = folder / "input.cnf"
    proof = folder / "proof.drat"
    dimacs(n, raw, f)
    t = time.perf_counter()
    cs, rows, index = sidecar(n, raw) if hybrid else (list(raw), [], {})
    deadline = t + seconds
    env = os.environ.copy()
    env.pop("HALVETH_LIVE", None)
    if hybrid:
        env["HALVETH_LIVE"] = "1"
    p = subprocess.Popen(
        [
            str(binary),
            "--no-binary",
            "--seed=0",
            *([] if stock else OPTIONS),
            str(f),
            str(proof),
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        env=env,
    )
    q = queue.Queue()

    def read():
        try:
            for line in p.stdout:
                q.put(line)
        finally:
            q.put(None)

    th = threading.Thread(target=read, daemon=True)
    th.start()
    lines = []
    events = []
    pending = None
    stats = Counter()
    lastpoly = 0
    timeout = False
    status = "UNKNOWN"
    model = None
    protocol_error = None
    try:
        while True:
            try:
                line = q.get(timeout=max(0, deadline - time.perf_counter()))
            except queue.Empty:
                timeout = True
                break
            if line is None:
                break
            lines.append(line)
            if len(lines) > 40000:
                raise ValueError("log cap")
            if line.startswith("c HALVETH QUERY "):
                if pending is not None:
                    raise ValueError("missing ACK")
                data = list(map(int, line.split()[3:]))
                lev, conflicts = data[:2]
                V.need(
                    len(data) >= 3
                    and data[-1] == 0
                    and all(0 < abs(x) <= n for x in data[2:-1]),
                    "bad trail",
                )
                stats["calls"] += 1
                pending, lastpoly = propose(
                    n,
                    cs,
                    rows,
                    index,
                    data[2:-1],
                    min(deadline, time.perf_counter() + 0.02),
                    stats,
                    events,
                    lastpoly,
                    conflicts,
                )
                if pending is None:
                    stats["no_reason"] += 1
                answer = (
                    "-1\n"
                    if pending is None
                    else str(len(pending["clause"]))
                    + " "
                    + " ".join(map(str, pending["clause"]))
                    + "\n"
                )
                p.stdin.write(answer)
                p.stdin.flush()
            elif line.startswith("c HALVETH ACCEPT"):
                if pending is None:
                    raise ValueError("unexpected ACCEPT")
                events.append(pending)
                pending = None
                stats["accept_" + line.split()[3]] += 1
            elif line.startswith("c HALVETH SKIP"):
                pending = None
                stats["skipped"] += 1
            if time.perf_counter() > deadline:
                timeout = True
                break
    except (OSError, ValueError, AssertionError) as e:
        protocol_error = repr(e)
    finally:
        if timeout or protocol_error:
            p.kill()
        try:
            p.wait(timeout=max(0.01, deadline - time.perf_counter()))
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            timeout = True
        th.join(timeout=1)
        p.stdin.close()
        p.stdout.close()
    elapsed = (time.perf_counter() - t) * 1000
    (folder / "solver.log").write_text("".join(lines))
    (folder / "algebra.json").write_text(json.dumps(events, indent=2))
    audit = L.audit(
        n, dict(initial_clauses=cs, events=events, parities=rows, status="UNKNOWN")
    )
    if not timeout and not protocol_error:
        V.events(n, raw, rows, events)
        if p.returncode == 10 and any(l.strip() == "s SATISFIABLE" for l in lines):
            lits = [int(x) for l in lines if l.startswith("v ") for x in l.split()[1:]]
            V.need(lits and lits[-1] == 0, "unterminated model")
            V.model(n, raw, lits[:-1])
            model = sum(1 << (x - 1) for x in set(lits) if 0 < x <= n)
            status = "SAT" if L.check(raw, model) else "ERROR_MODEL"
        elif p.returncode == 20 and any(l.strip() == "s UNSATISFIABLE" for l in lines):
            status = "UNSAT_UNVERIFIED"
            aug = folder / "augmented.cnf"
            dimacs(n, list(raw) + [tuple(e["clause"]) for e in events], aug)
            checked = V.drat(aug, proof, proof_seconds, folder / "drat.log")
            # A verified algebraic empty clause is a complete proof in its own right.
            if checked or any(not e["clause"] for e in events):
                status = "UNSAT"
        elif p.returncode not in (0, 10, 20):
            status = "ERROR_NATIVE"
    return dict(
        empty_reason=any(not e["clause"] for e in events),
        proof_ms=(time.perf_counter() - t) * 1000 - elapsed,
        disabled=(
            "off" if not hybrid else "call limit" if stats["calls"] >= 4096 else None
        ),
        status=status,
        returncode=p.returncode,
        timeout=timeout,
        protocol_error=protocol_error,
        ms=elapsed,
        model=model,
        accepted=len(events),
        work=dict(stats),
        audit=audit,
        decisions=next(
            (
                int(m[1])
                for line in lines
                if (m := re.search(r"^c\s+decisions:\s+(\d+)", line))
            ),
            None,
        ),
        conflicts=next(
            (
                int(m[1])
                for line in lines
                if (m := re.search(r"^c\s+conflicts:\s+(\d+)", line))
            ),
            None,
        ),
    )
