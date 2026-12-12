"""Run one V5 proof and independent replay in the existing Linux Garden.

Use the same controller, limits, receipt inventory, retry and interrupt
semantics as research-v1. Keep the two queues and SAT counters separate.
"""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PINS = {
    "garden_research.py": "cf5d851462dd55a6e2a12e90939a74dbf6fa032c423f7f4ca308c92aebe6fad2",
    "garden_jobs.py": "6825c762e6d7b94c1668cbcd25713277b900d83c5c7f6fc69128603bf60e7094",
}
V4 = "b7269ea4367bc66ac09ef3b226c63547229ecd2e7d5548f92fdb6450b3730a4d"
REF = "35e4d554b71d21f981ffe62bbd40ff3733f6973ba68775ba919945e91402d6e4"


def garden(root):
    src = root / "src"
    for name, pin in PINS.items():
        with (src / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(f"Ungeprüfte Garden-Version {name}")
    sys.path.insert(0, str(src))
    import garden_research as g

    return g


def basepath(root):
    base = root
    for part in (".zero", "garden", "structure-v5"):
        base = base / part
        if base.is_symlink():
            raise ValueError("Verknüpfung im Garden-Verzeichnis")
    return base


def job(g, root, v4, ref, repeat):
    g.require(type(repeat) is int and repeat >= 0, "Ungültige Wiederholungsnummer")
    g.require(g.digest(v4) == V4 and g.digest(ref) == REF, "Falsches Eingabearchiv")
    sources = {
        f.name: g.digest(f)
        for f in sorted(HERE.iterdir())
        if f.is_file() and f.suffix in {".json", ".py", ".h", ".cpp"}
    }
    g.require("v5.py" in sources, "V5 fehlt")
    return dict(
        case="struktur",
        variant="V5",
        repetition_id=repeat,
        sha256=V4,
        references_sha256=REF,
        v4=str(v4),
        references=str(ref),
        garden=str(root),
        garden_sha256=PINS,
        sources=sources,
        tools={"python": sys.executable, "sha256": g.digest(sys.executable)},
        worker=str(Path(__file__).resolve()),
        hardware=g.hardware(),
        budget=dict(
            cpu=2,
            threads=1,
            cycle_s=7200,
            wall_s=900,
            memory_mib=2048,
            log_mib=4,
            proof_mib=128,
            certificate_mib=32,
            disk_reserve_mib=3072,
        ),
    )


def validate(g, j, root):
    expected = job(g, root, Path(j["v4"]), Path(j["references"]), j["repetition_id"])
    g.require(
        j == expected, "Quellstand oder Umgebung geändert. Neuen Auftrag starten."
    )


def worker():
    cwd = Path.cwd()
    j = json.loads((cwd / "job.json").read_bytes())
    root = Path(j["garden"])
    g = garden(root)
    validate(g, j, root)
    g.require(
        cwd.parent == basepath(root) / g.key(j) and cwd.name.isdigit(),
        "Falscher Garden-Auftrag",
    )
    run = cwd / "run"
    env = dict(
        os.environ,
        OPENBLAS_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        CUDA_VISIBLE_DEVICES="",
    )
    command = [
        sys.executable,
        "-B",
        str(HERE / "v5.py"),
        j["v4"],
        "--references",
        j["references"],
    ]
    result = run / "result.json"
    metrics = run / "metrics.json"
    for action, phase in (("--out", "V5_RUN"), ("--check", "V5_REPLAY")):
        g.save(cwd / "checkpoint.json", dict(phase=phase))
        subprocess.run(command + [action, str(run)], check=True, env=env)
        g.require(g.load(result)["status"] == "PROVED", "Invarianten nicht belegt")
        g.require(isinstance(g.load(metrics), dict), "Messprotokoll fehlt")
        observed = [g.digest(result), g.digest(metrics)]
        if action == "--out":
            hashes = observed
        else:
            g.require(hashes == observed, "Ergebnis beim Replay verändert")
    validate(g, j, root)
    g.save(
        cwd / "result.json",
        dict(
            source=j["sha256"],
            variant=j["variant"],
            execution="DONE",
            decision="V5_PROOF_REPLAYED",
            proof_sha256=hashes[0],
            metrics_sha256=hashes[1],
        ),
    )


def report(g, base):
    s = (
        g.load(base / "status.json")
        if (base / "status.json").exists()
        else {"phase": "READY"}
    )
    s["pause_requested"] = (base / "pause").exists()
    s["verified_v5"] = 0
    if s.get("running"):
        with (base / "active.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                pass
            else:
                s["phase"] = "CONTROLLER_LOST"
    if s["phase"] == "DONE":
        j = g.load(base / "request.json")
        summary = g.load(base / "results.json")
        (item,) = summary["jobs"]
        g.require(
            item["id"] == g.key(j) and item["attempt"].isdigit(), "Ungültige Kennung"
        )
        d = base / item["id"] / item["attempt"]
        if (
            s["cycle"] == summary["cycle"] == g.key([g.key(j)])
            and g.valid(d, j)
            and item["marker"] == g.digest(d / "complete.json")
            and item["result"] == g.load(d / "result.json")
            and item["result"]["decision"] == "V5_PROOF_REPLAYED"
        ):
            s.update(
                verified_v5=1,
                run=str(d / "run"),
                proof_sha256=item["result"]["proof_sha256"],
            )
        else:
            s["phase"] = "INVALIDATED"
    print(json.dumps(s, ensure_ascii=False))
    return 2 if s["phase"] in ("CONTROLLER_LOST", "INVALIDATED", "BLOCKED") else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "weiter", "pause", "status"))
    parser.add_argument("v4", nargs="?", type=Path)
    parser.add_argument("--references", type=Path)
    parser.add_argument("--garden", required=True, type=Path)
    parser.add_argument(
        "--repeat", type=int, help="Neue Nummer pro echter Messwiederholung"
    )
    a = parser.parse_args()
    root = a.garden.resolve(strict=True)
    g = garden(root)
    base = basepath(root)
    base.mkdir(parents=True, exist_ok=True)
    pause = base / "pause"
    req = base / "request.json"
    if a.action != "start" and any(
        v is not None for v in (a.v4, a.references, a.repeat)
    ):
        parser.error("Eingaben nur für start")
    if a.action == "status":
        return report(g, base)
    if a.action == "pause":
        if req.is_file():
            pause.touch()
        return report(g, base)
    with (base / "submit.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Garden V5 läuft bereits") from None
        if a.action == "start":
            if not a.v4 or not a.references:
                parser.error("V4 und --references erforderlich")
            g.require(not pause.exists(), "Pausiert. Mit weiter fortsetzen.")
            j = job(
                g,
                root,
                a.v4.resolve(strict=True),
                a.references.resolve(strict=True),
                a.repeat or 0,
            )
            g.save(req, j)
        else:
            # Clear only this queue's stop flag. An obsolete request must
            # still allow an explicit new start with new source bindings.
            pause.unlink(missing_ok=True)
            if not req.is_file():
                return report(g, base)
            j = g.load(req)
            validate(g, j, root)
        rc = g.process(base, [j])
        return report(g, base) or rc


if __name__ == "__main__":
    if len(sys.argv) == 1 and Path("job.json").is_file():
        worker()
    else:
        raise SystemExit(main())
