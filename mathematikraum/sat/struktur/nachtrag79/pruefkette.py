"""One replay of the current V5 sources. --voll includes frozen historical suites."""

import argparse
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from pruefen import ROOT, V5, pinned, replay

ARCHIVES = {
    "Funktionsrekonstruktion-V5": V5,
    "Reissverschluss-2026-12-12": "48b78913f2c303597833ad62afedfc9987c41d32b1f04eb26ef89f225a2b2218",
    "Rueckwaerts-83-2026-12-12": "4b8440c61278319e7f369957939aded9f36866df28a992127632492865fcb4ac",
    "Schaltungsrekonstruktion-77": "d714bc3ecff8adef47845a44c5c9cdc95aca73814edd7abff448d9af2bf64aad",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument(
        "--voll", action="store_true", help="Includes the exhaustive lower bound"
    )
    args = parser.parse_args()
    if sys.flags.optimize:
        parser.error("Run with assertions enabled")
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        for label, digest in ARCHIVES.items():
            name = "HALVETH-" + label + ".zip"
            data = pinned(args.archives / name, digest, 64 << 20)
            with ZipFile(BytesIO(data)) as archive:
                archive.extractall(base)
            if not args.voll:
                break
            (base / name).write_bytes(data)

        def run(folder, *cmd):
            print("Checking", folder.name, *cmd, flush=True)
            subprocess.run(
                [sys.executable, "-B", *cmd], cwd=folder, check=True, timeout=900
            )

        v5 = base / "HALVETH-Funktionsrekonstruktion-V5"
        v4 = v5 / "inputs/HALVETH-Funktionsrekonstruktion-V4.zip"
        ref = v5 / "inputs/HALVETH-REFERENZ-VERGLEICH.zip"
        run(v5, ROOT / "v5.py", v4, "--references", ref, "--check", "run")
        print(replay(args.archives / (v5.name + ".zip"), args.supplement, args.voll))
        if args.voll:
            subprocess.run(["bash", "pruefen.sh"], cwd=v5, check=True, timeout=900)
            with ZipFile(v4) as archive:
                archive.extractall(base)
            run(base / v4.stem, "check.py", "--full")
            run(base / "Schaltungsrekonstruktion-77", "check.py")
            old = base / "Reissverschluss"
            run(old, "verify.py")
            run(old, "check_cnf.py")
            run(
                old,
                ROOT.parent / "check_witness.py",
                "0009.cnf",
                "original-witness.json",
            )
            run(
                base / "Rueckwaerts-83",
                "verify_all.py",
                "--full",
                "--original",
                base / "HALVETH-Reissverschluss-2026-12-12.zip",
            )
    print("PASS", "full" if args.voll else "V5 + 79")


if __name__ == "__main__":
    main()
