"""Reproduce the second kernel run with a locally built Metamath C executable."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BOOKS = {
    "hol": "9120e8eaf5ec0e85ea727d06c5652cf93b32b11f5a34e7342202793eb8b4d583",
    "ql": "6382863fd8ad377630da7f746e257befcd2eb7ebbcbdec2854610a79f3097c95",
    "nf": "4e2bf13a036cba979978066732961b4eadbcd5d2031076611deb9640e53d9a6a",
    "iset": "29119c4905708ee4159a689f21d5f4c231b3e3d7c9fbcad4115c2b544cbbf0df",
    "set": "dc5ae229d8c4b6d0b97111d6c527b2a87739222bd5625772b05a5caddf6ed4b0",
}
CONTROL = """$c wff pair $.
$v x y u v $.
vx $f wff x $.
vy $f wff y $.
vu $f wff u $.
vv $f wff v $.
${
$d x y $.
ax-pair $a wff pair x y $.
$}
${
$d u v $.
pair-test $p wff pair u v $= vu vv ax-pair $.
$}
"""
STRONG_PASS = re.compile(r"^All proofs in the database were verified(?: in [0-9.]+ s)?\.$", re.M)
DIAGNOSTIC = re.compile(r"^\s*\??(?:Error|Warning|Fatal error|Internal error)\b", re.M | re.I)
COUNTS = re.compile(r"The source has (\d+) statements; (\d+) are \$a and (\d+) are \$p\.")


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inspect(executable, path, expected_hash):
    before = file_hash(path)
    if before != expected_hash:
        raise ValueError(f"{path.name}: Eingangsbytes weichen vom gebundenen SHA-256 ab.")
    started = time.monotonic()
    run = subprocess.run(
        [executable, "set scroll continuous", "read " + path.name, "verify proof *", "exit"],
        cwd=path.parent, stdin=subprocess.DEVNULL, capture_output=True, timeout=900,
    )
    elapsed = round(time.monotonic() - started, 3)
    if before != file_hash(path):
        raise ValueError(f"{path.name}: Eingangsbytes wurden während der Prüfung verändert.")
    stdout = run.stdout.decode("utf-8").replace("\r\n", "\n")
    setup, separator, proof = stdout.partition("MM> verify proof *\n")
    counts = COUNTS.search(setup)
    if (run.returncode or run.stderr or not separator or counts is None
            or f'{path.stat().st_size} bytes were read into the source buffer.' not in setup
            or "No errors were found.  However, proofs were not checked." not in setup
            or DIAGNOSTIC.search(setup) or not proof.rstrip().endswith("MM> exit")):
        raise RuntimeError(f"{path.name}: unvollständiger Prüflauf (Exit {run.returncode}). {stdout[-400:]}")
    statements, axioms, theorems = map(int, counts.groups())
    matched = STRONG_PASS.search(proof)
    info = {
        "file": path.name, "bytes": path.stat().st_size, "sha256": before, "exit_code": run.returncode,
        "verifier_banner": setup.splitlines()[0], "statements": statements, "axioms": axioms, "theorems": theorems,
        "kernel_summary": matched.group() if matched else None, "diagnostic": bool(DIAGNOSTIC.search(proof)),
        "stdout_sha256": hashlib.sha256(run.stdout).hexdigest(),
        "duration_wall_seconds": elapsed,
    }
    return info, proof


def run_all(executable):
    executable = Path(executable).resolve(strict=True)
    initial_hash = file_hash(executable)
    controls = []
    with tempfile.TemporaryDirectory(prefix="math-cc-control-") as name:
        cases = {
            "positive": (CONTROL, None),
            "disjoint": (CONTROL.replace("$d u v $.\n", ""), "disjoint variable ($d) violation"),
            "conclusion": (CONTROL.replace("$p wff pair u v", "$p wff pair v u"), "does not match the statement being proved"),
        }
        for tag, (source, expected) in cases.items():
            path = Path(name) / (tag + ".mm")
            raw = source.encode("ascii")
            path.write_bytes(raw)
            info, proof = inspect(executable, path, hashlib.sha256(raw).hexdigest())
            if expected is None:
                passed = not info["diagnostic"] and bool(info["kernel_summary"])
            else:
                passed = info["diagnostic"] and expected in " ".join(proof.split())
            if not passed or info["theorems"] != 1:
                raise RuntimeError(f"Kontrolle {tag} lieferte nicht das erwartete Ergebnis: {proof}")
            info.update(control=tag, expected_diagnostic=expected, observed="rejected" if expected else "accepted")
            if expected:
                diagnostic = DIAGNOSTIC.search(proof)
                lines = proof[diagnostic.start():].strip().splitlines()
                info["diagnostic_excerpt"] = [
                    line for line in lines if line and not line.startswith((".", "All proofs", "MM>"))
                ][:12]
            controls.append(info)
    books = []
    for book, bound in BOOKS.items():
        info, proof = inspect(executable, ROOT / "vendor" / (book + ".mm"), bound)
        if info["diagnostic"] or not info["kernel_summary"] or info["theorems"] < 1:
            raise RuntimeError(f"Keine fehlerfreie vollständige Beweisprüfung für {book}: {proof[-600:]}")
        books.append(info)
    if initial_hash != file_hash(executable):
        raise ValueError("Prüferbytes wurden zwischen den Läufen verändert.")
    return {
        "schema": "halveth.math.second-kernel.v1", "completed_utc": datetime.now(timezone.utc).isoformat(),
        "executable_sha256": initial_hash, "replay_script_sha256": file_hash(Path(__file__)),
        "commands_after_start": ["set scroll continuous", "read <file>.mm", "verify proof *", "exit"],
        "acceptance": "Fehlerfreie Lesephase mit Byteanzahl und Zählwerten, VERIFY PROOF * ohne Fehler oder Warnung, positive Vollprüfungszeile und ordentlich beendeter Prozess. Quellen und Binärdaten vor und nach Ausführung per SHA-256 gebunden.",
        "books": books, "controls": controls, "total_theorem_occurrences": sum(x["theorems"] for x in books),
        "scope": "Formal ableitbar im jeweiligen Axiomen- und Variablenkontext. Die Summe zählt Theoremvorkommen in fünf Datenbanken, auch wenn Inhalte einander überlappen.",
    }


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("executable", type=Path, help="Pfad zum lokal kompilierten C-Prüfer")
    args = cli.parse_args(argv)
    try:
        result = run_all(args.executable)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as err:
        cli.exit(1, f"Kernelprüfung fehlgeschlagen: {err}\n")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
