"""Materialize a one-time corpus from the existing deterministic family generators."""

from pathlib import Path
import hashlib, json, random, sys
import benchmark as b


def freeze(dest):
    dest.mkdir(exist_ok=False)
    rows = []
    for i, kind in enumerate(("parity-even", "parity-odd", "pigeonhole", "planted3")):
        seed = 27182818 + i
        rng = random.Random(seed)
        if i < 2:
            n, cs = b.tseitin(24, rng, i, True)
        elif i == 2:
            n, cs = b.pigeon(4, rng, False)
        else:
            n, cs = b.rand3(44, rng, True)
        data = (
            f"p cnf {n} {len(cs)}\n"
            + "".join(" ".join(map(str, c)) + " 0\n" for c in cs)
        ).encode()
        (dest / f"{kind}.cnf").write_bytes(data)
        rows.append(
            dict(
                name=kind,
                seed=seed,
                sha256=hashlib.sha256(data).hexdigest(),
                expected=("SAT", "UNSAT", "UNSAT", "SAT")[i],
            )
        )
    plan = dict(
        schema="halveth.sat.freeze.1",
        selection="One new seed per family, all included. 0009 is development only.",
        cases=rows,
        repetitions=5,
        order="forward even, reverse odd",
        threads=1,
        cpu=2,
        solver_seed=0,
        cold="fresh worker and solver per job, no parsed or result cache, OS page cache retained",
        allowance_s=12,
        proof_s=15,
        wall_s=32,
        cycle_s=7200,
        memory_mib=2048,
        log_mib=4,
        proof_mib=128,
        input_mib=32,
        certificate_mib=32,
        disk_reserve_mib=3072,
        download_mib=0,
        variants=["cms", "stable", "off", "candidate", "stock", "restricted", "hook"],
        target="paired total time to verified decision vs stable and off on structural parity cases",
        acceptance="same verified decisions, >=10% median gain and 4/5 wins on each target, <=5% time and <=10% memory regression on each other case; no gain from skips, missing or uncertain evidence",
    )
    (dest / "plan.json").write_text(json.dumps(plan, indent=2) + "\n")


if __name__ == "__main__":
    freeze(Path(sys.argv[1]))
