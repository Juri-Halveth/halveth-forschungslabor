"""Replay the bundled unmodified Metamath verifier. No network or plugins."""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENDOR = ROOT / "vendor"
BOOKS = dict(hol="9120e8eaf5ec0e85ea727d06c5652cf93b32b11f5a34e7342202793eb8b4d583",
             ql="6382863fd8ad377630da7f746e257befcd2eb7ebbcbdec2854610a79f3097c95",
             nf="4e2bf13a036cba979978066732961b4eadbcd5d2031076611deb9640e53d9a6a",
             iset="29119c4905708ee4159a689f21d5f4c231b3e3d7c9fbcad4115c2b544cbbf0df",
             set="dc5ae229d8c4b6d0b97111d6c527b2a87739222bd5625772b05a5caddf6ed4b0")
CHECKER = "a1586636b9f3b8378932e129a1a8299dab8ad39098eca22480583947d1f644b8"
COMMIT = "3f271aac00841cabae13940d753ef96671bc7c48"
VERIFIER_COMMIT = "63a2aa3815cd5bf67892dbfc7f2048cbb177524c"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(book):
    checker = VENDOR / "verifier-mmverify.py"
    source = VENDOR / (book + ".mm")
    if digest(checker) != CHECKER or digest(source) != BOOKS[book]:
        raise ValueError("Quellbytes weichen vom festgeschriebenen Stand ab")
    cmd = [sys.executable, "-I", str(checker), "-v", "2"]
    control = subprocess.run(cmd, input="$c |- a b $. ax $a |- a $. bad $p |- b $= ax $.",
                             capture_output=True, text=True)
    if control.returncode == 0 or "does not match" not in control.stderr:
        raise RuntimeError("Negativkontrolle fehlgeschlagen: " + control.stderr[-500:])
    start = time.monotonic()
    run = subprocess.run([*cmd, str(source)], capture_output=True, text=True)
    lines = run.stderr.splitlines()
    passed = run.returncode == 0 and lines[-1:] == ["No errors were found."]
    if not passed:
        raise RuntimeError(run.stderr[-1200:])
    record = dict(book=book, source_sha256=BOOKS[book], verifier_sha256=CHECKER,
                  corpus_commit=COMMIT, verifier_commit=VERIFIER_COMMIT,
                  python=sys.version.split()[0], checked=sum(l.startswith("Verify: ") for l in lines),
                  run_seconds=round(time.monotonic()-start, 3), negative_control="rejected",
                  completed=datetime.now(timezone.utc).isoformat(), result="passed")
    dest = ROOT / "lokaler-aufbau" / "pruefungen" / (book + ".json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(record, indent=2), encoding="utf-8")
    tmp.replace(dest)
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("book", nargs="?", choices=[*BOOKS, "all"], default="all")
    arg = parser.parse_args()
    for book in BOOKS if arg.book == "all" else [arg.book]:
        print(json.dumps(verify(book)), flush=True)
