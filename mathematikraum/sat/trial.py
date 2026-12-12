"""One fixed local job. Outputs and phase records are private Garden sidecars."""

import hashlib, json, os, re, resource, signal, subprocess, sys, time
from pathlib import Path
import algebra as A
import live, native, verify as V

HERE = Path(__file__).resolve().parent


def save(p, v):
    tmp = p.with_suffix(".tmp")
    with tmp.open("w") as f:
        json.dump(v, f, sort_keys=True, allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(p)


def filehash(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_fratarc(cnf, proof, tool, seconds):
    deadline = time.monotonic() + seconds
    if not proof.is_file() or not proof.stat().st_size:
        return False
    for command, name, marker in [
        ([tool, "elab", proof, cnf, "proof.lrat", "-v"], "elab.log", "VERIFIED"),
        (["lrat-check", cnf, "proof.lrat"], "lrat.log", "c VERIFIED"),
    ]:
        try:
            with open(name, "wb") as out:
                p = subprocess.run(
                    command,
                    stdout=out,
                    stderr=subprocess.STDOUT,
                    timeout=max(0, deadline - time.monotonic()),
                )
        except subprocess.TimeoutExpired:
            return False
        if (
            p.returncode != 0
            or marker not in Path(name).read_text(errors="replace").splitlines()
        ):
            return False
    return True


def run(job, tick):
    start = time.monotonic()
    mode = job["variant"]
    cnf = Path(job["input"])
    cfg = job["budget"]
    deadline = start + cfg["allowance_s"]
    r = dict(
        decision="UNKNOWN",
        variant=mode,
        execution="DONE",
        source=job["sha256"],
        phase_ms={},
        added_variables=0,
        added_clauses=0,
    )
    last = start

    def phase(label, **kw):
        nonlocal last
        now = time.monotonic()
        r["phase_ms"][label] = round((now - last) * 1000, 4)
        r.update(kw)
        tick(label, r)
        last = now

    def finish():
        now = time.monotonic()
        r["total_ms"] = round((now - start) * 1000, 4)
        r["max_self_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        r["max_child_kib"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
        if job.get("expected") and r["decision"] in (
            "SAT_MODEL_VERIFIED",
            "UNSAT_PROOF_VERIFIED",
        ):
            V.need(r["decision"].split("_")[0] == job["expected"], "wrong decision")
        return r

    n, cs = V.dimacs(cnf, job["sha256"])
    phase("parse", variables=n, clauses=len(cs))
    V.need(n <= 4096 and len(cs) <= 60000, "outside bounded queue")
    phase("preflight")
    if mode in ("stock", "restricted", "hook"):
        if n > 512 and mode == "hook":
            phase("disabled", execution="BLOCKED", reason="512 variable hook bound")
            return finish()
        phase("solver_start")
        res = native.native_run(
            Path(job["tools"]["kissat"]),
            n,
            cs,
            mode == "hook",
            max(0.001, deadline - time.monotonic()),
            Path("native"),
            stock=mode == "stock",
            proof_seconds=cfg["proof_s"],
        )
        phase("solver_end", native=res)
        if res["timeout"]:
            r["execution"] = "TIMEOUT"
        elif res["status"] == "SAT":
            r["decision"] = "SAT_MODEL_VERIFIED"
        elif res["status"] == "UNSAT":
            r["decision"] = "UNSAT_PROOF_VERIFIED"
        elif res["status"] == "UNSAT_UNVERIFIED":
            r["decision"] = "UNSAT_UNVERIFIED"
        else:
            r["execution"] = "INVALID_RESULT"
        return finish()
    path = cnf
    nt = n
    mp = None
    rows = None
    if mode in ("augmented", "parameters"):
        import benchmark as B

        # The historical run was stopped by its 3,000-column budget.
        alg = B.algebra(n, cs, min(3, deadline - time.monotonic()))
        record = {k: alg[k] for k in ("derived", "proofs")}
        save(Path("algebra.json"), record)
        phase("algebra", work=alg["work"], trace=alg["trace"])
        record = json.loads(Path("algebra.json").read_text())
        audit = V.replay(n, cs, record)
        V.need(
            audit["rank"] == 207
            and record["derived"]
            == json.loads(Path(job["historical"]).read_text())["derived"],
            "legacy rank/row mismatch",
        )
        phase("certificate", audit=audit)
        if mode == "augmented":
            nt, extra = A.encode(n, record["derived"])
            data = A.to_cnf(nt, cs + extra)
            V.need(
                hashlib.sha256(data).hexdigest() == job["old_augmented"],
                "historical CNF",
            )
        else:
            basis, bad, _ = A.eliminate(record["derived"])
            V.need(bad is None, "conflict at rank 207")
            mp, free = A.parameterize(n, basis)
            A.check_parameters(n, record["derived"], basis, mp, free)
            nt, translated = A.transfer(cs, mp, len(free))
            data = A.to_cnf(nt, translated)
            save(Path("inverse.json"), dict(free=free, mapping=mp))
            r.update(free=len(free), added_clauses=len(translated) - len(cs))
        path = Path("translated.cnf")
        path.write_bytes(data)
        phase(
            "translation",
            added_variables=nt - n,
            added_clauses=len(extra) if mode == "augmented" else r["added_clauses"],
            target_sha256=filehash(path),
        )
    elif mode in ("stable", "off", "candidate", "cms-xor"):
        rows = live.extract([c for raw in cs if (c := live.norm(raw)) is not None])
        phase("recognition", equations=len(rows))
        if mode != "cms-xor":
            variant = job["ordering"] if mode == "candidate" else "off"
            basis, bad, total = A.eliminate(rows, variant)
            proof = A.proof_ids(bad) if bad else []
            save(Path("elimination.json"), dict(rows=rows, contradiction=proof))
            phase("algebra", rank=len(basis), row_xors=total, proof_terms=len(proof))
        residual = V.groups(n, cs, rows)
        if mode == "cms-xor":
            phase("certificate", residual=len(residual))
            path = Path("xor.cnf")
            path.write_bytes(A.to_xor(n, rows, residual))
            phase("translation", target_sha256=filehash(path))
        elif bad:
            V.witness(rows, proof, (0, 1))
            phase(
                "certificate",
                residual=len(residual),
                decision="UNSAT_PROOF_VERIFIED",
                method="original XOR combination",
            )
            return finish()
        else:
            solution, free = A.parameterize(n, basis, variant == "low_pivot")
            A.check_parameters(n, rows, basis, solution, free)
            phase("certificate", residual=len(residual), free=len(free))
            lits = A.lift(solution, 0)
            if all(set(lits).intersection(c) for c in cs):
                V.model(n, cs, lits)
                save(Path("model.json"), lits)
                phase("backprojection", decision="SAT_MODEL_VERIFIED")
                return finish()
            if not free:
                # Every pivot is a verified consequence, and no variables are free.
                i = next(i for i, c in enumerate(cs) if not set(lits).intersection(c))
                save(Path("unique.json"), dict(basis=basis, model=lits, violated=i))
                phase("backprojection", decision="UNSAT_PROOF_VERIFIED", violated=i)
                return finish()
            r["fallback"] = "CMS original, residual constraints"
    else:
        V.need(mode in ("cms", "cms-frat"), "unknown arm")
    want_proof = mode == "cms-frat" or job["case"] != "0009"
    proof = Path("proof.frat")
    cmd = [job["tools"]["cms"], "--threads=1", "--random=0", str(path)] + (
        [str(proof)] if want_proof else []
    )
    phase("solver_start", command=cmd, proof_enabled=want_proof)
    try:
        with open("solver.log", "wb") as f:
            proc = subprocess.run(
                cmd,
                stdout=f,
                stderr=subprocess.STDOUT,
                timeout=max(0.001, deadline - time.monotonic()),
            )
    except subprocess.TimeoutExpired:
        phase("solver_end", execution="TIMEOUT")
        return finish()
    log = Path("solver.log").read_text(errors="replace")
    phase(
        "solver_end",
        returncode=proc.returncode,
        counters={
            k: int(v)
            for k, v in re.findall(r"^c (decisions|conflicts)\s*:\s*(\d+)", log, re.M)
        },
    )
    if proc.returncode == 10 and "s SATISFIABLE" in log.splitlines():
        ls = [
            int(x)
            for l in log.splitlines()
            if l.startswith("v ")
            for x in l.split()[1:]
        ]
        V.need(ls and ls.pop() == 0, "truncated model")
        V.model(nt, [], ls)
        if mp is None:
            lits = [l for l in ls if abs(l) <= n]
        else:
            lits = A.lift(mp, sum(1 << (l - 1) for l in ls if 0 < l <= len(free)))
        V.model(n, cs, lits)
        save(Path("model.json"), lits)
        phase("backprojection", decision="SAT_MODEL_VERIFIED")
    elif proc.returncode == 20 and "s UNSATISFIABLE" in log.splitlines():
        r["decision"] = "UNSAT_UNVERIFIED"
        if want_proof:
            if verify_fratarc(path, proof, job["tools"]["frat"], cfg["proof_s"]):
                r.update(decision="UNSAT_PROOF_VERIFIED", method="CMS FRAT + LRAT")
            phase("proof")
        elif job["case"] == "0009":
            # Independent original refutation. This does not certify the CMS trace.
            rows = live.extract([live.norm(c) for c in cs])
            V.groups(n, cs, rows)
            _, bad, _ = A.eliminate(rows)
            if bad:
                ids = A.proof_ids(bad)
                V.witness(rows, ids, (0, 1))
                save(Path("independent.json"), dict(rows=rows, indices=ids))
                phase(
                    "proof",
                    method="independent original XOR refutation",
                    solver_proof=False,
                    decision="UNSAT_PROOF_VERIFIED",
                )
    else:
        r.update(
            execution="FILE_SIZE_LIMIT"
            if proc.returncode == -signal.SIGXFSZ
            else "INVALID_RESULT"
        )
    return finish()


def main():
    spec = json.loads(Path("job.json").read_text())
    group = Path("/sys/fs/cgroup") / Path("/proc/self/cgroup").read_text().split("::")[
        -1
    ].strip().lstrip("/")
    cap = spec["budget"]["memory_mib"] * 1024**2
    V.need(int((group / "memory.max").read_text()) == cap, "memory cgroup missing")
    V.need(os.sched_getaffinity(0) == {spec["budget"]["cpu"]}, "unexpected affinity")

    def checkpoint(label, data):
        save(Path(f"phase-{label}.json"), data)
        save(Path("checkpoint.json"), {"phase": label, "ts": time.time()})

    if spec.get("probe"):
        checkpoint("algebra", {"preserved": True})
        child = subprocess.Popen([sys.executable, "-c", "import time;time.sleep(40)"])
        save(Path("child.json"), [os.getpid(), child.pid])
        time.sleep(40)
        return
    r = run(spec, checkpoint)
    r["cgroup_peak_bytes"] = int((group / "memory.peak").read_text())
    save(Path("result.json"), r)


if __name__ == "__main__":
    main()
