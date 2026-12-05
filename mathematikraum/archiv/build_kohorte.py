"""Rebuild the reduced Erdős data from three pinned Git blobs. Build dependency: PyYAML."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile

import yaml


ROOT = Path(__file__).resolve().parent
REPO = Path("erdosproblems.git")
SOURCE = "https://github.com/teorth/erdosproblems"
FILENAME = "data/problems.yaml"
CUTS = (
    ("2025-12-05", "46d0eced53d973b170bafaf7640e6de651f28fff"),
    ("2026-06-05", "fef221ab2dceced4e464bad2f76787ea7a2fc5b2"),
    ("2026-12-05", "c1515ff370fa57e80c2122d72eeb4489f3529917"),
)
NUMBER_LINE = re.compile(r'^- number:\s*["\']?(\d+)["\']?\s*$')


def git(repo, *args):
    return subprocess.check_output(["git", "--git-dir", str(repo), *args])


def observation(row, line):
    combined = row["status"]
    state = combined["state"].removesuffix(" (Lean)")
    informal = row.get("informal_status")
    if informal is not None and informal["state"] != state:
        raise ValueError(f"Widersprüchliche Statusfelder bei #{row['number']}")
    item = {
        "state": state,
        "raw": combined["state"],
        "updated": str((informal or combined)["last_update"]),
        "line": line,
        "tags": row.get("tags", []),
    }
    if "formal_status" in row:
        item["formal_solution"] = row["formal_status"]["state"]
    return item


def snapshot(repo, date, revision):
    source = git(repo, "show", f"{revision}:{FILENAME}")
    lines = []
    for line, label in enumerate(source.decode("utf-8").splitlines(), 1):
        match = NUMBER_LINE.fullmatch(label)
        if match:
            lines.append((int(match[1]), line))
    parsed = yaml.safe_load(source)
    if len(parsed) != len(lines):
        raise ValueError(f"Unerwartete YAML-Zeilenstruktur in {revision}")
    originals = {}
    records = {}
    duplicates = []
    for row, (expect, line) in zip(parsed, lines, strict=True):
        number = int(row["number"])
        if number != expect:
            raise ValueError(f"YAML-Zeilenadresse bei #{number} inkonsistent")
        if number in originals:
            if originals[number] != row:
                raise ValueError(f"Widersprüchliche Dublette #{number} in {revision}")
            duplicates.append({"number": number, "first_line": records[number]["line"], "line": line})
            continue
        originals[number] = row
        records[number] = observation(row, line)
    meta = {
        "cut_utc": f"{date}T00:00:00Z",
        "commit": revision,
        "committed": git(repo, "show", "-s", "--format=%cI", revision).decode().strip(),
        "git_blob": git(repo, "rev-parse", f"{revision}:{FILENAME}").decode().strip(),
        "sha256": hashlib.sha256(source).hexdigest(),
        "rows": len(parsed),
        "ids": len(records),
        "duplicates": duplicates,
    }
    return meta, records


def atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
    try:
        temp.write_bytes(data)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def build(repo, output):
    snapshots = [snapshot(repo, date, commit) for date, commit in CUTS]
    license_bytes = git(repo, "show", f"{CUTS[-1][1]}:LICENSE")
    data = {
        "schema": "halveth.erdos-kohorte.v1",
        "credit": "Erdős problems database contributors",
        "repository": SOURCE,
        "path": FILENAME,
        "license": "Apache-2.0",
        "license_sha256": hashlib.sha256(license_bytes).hexdigest(),
        "snapshots": [meta for meta, records in snapshots],
        "records": {},
    }
    ids = sorted(set.union(*(set(records) for meta, records in snapshots)))
    for number in ids:
        data["records"][str(number)] = [records.get(number) for meta, records in snapshots]
    encoded = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    atomic_write(output / "data" / "erdos-staende.json", (encoded + "\n").encode())
    atomic_write(output / "vendor" / "erdos-LICENSE", license_bytes)
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=REPO, help="Pfad zum bare Git-Archiv")
    parser.add_argument("--output", type=Path, default=ROOT, help="Zielverzeichnis")
    args = parser.parse_args(argv)
    data = build(args.repo, args.output)
    for item in data["snapshots"]:
        print(f"{item['cut_utc']}   {item['ids']} IDs   SHA-256 {item['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
