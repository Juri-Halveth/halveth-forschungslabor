"""Verify the frozen 79 supplement against the current V5 pool and paths."""

import argparse
from collections import Counter
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import rueckwaerts as pool  # noqa: E402

V5 = "c3d4829100590f429ea7b36b7db6be61fd6ce8263dbc17e0ef2f3af00b598266"
SUPPLEMENT = "8786740018823c981fd71e5fc0eff7ee0c442384998941c0d08c287d29925b48"
RESULT = "fbe92ced0e011718d13c323479d06fdd4126ad8f9e5ae4a7a4b7154fec0d2685"


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def pinned(path, digest, limit):
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    check(len(raw) <= limit and hashlib.sha256(raw).hexdigest() == digest, path.name)
    return raw


def edge(columns, left, right):
    delta = [i for i in range(len(columns)) if left[i] != right[i]]
    tags = {left[i] ^ right[i] for i in delta}
    return len(tags) == 1 and pool.combine(columns[i] for i in delta) == 0


def join(receipt, bridge):
    columns, targets, plans, _ = pool.fixture()
    start, goal = map(bytes, plans[5:7])
    check(
        receipt["pool_sha256"] == pool.FIXTURE and receipt["source_sha256"] == V5,
        "pool",
    )
    seen = set()
    for run in receipt["runs"]:
        states = []
        for i, row in enumerate(run["states"]):
            p = bytes.fromhex(row["mask"])
            parent = row["parent"]
            check(pool.apply(columns, p, 7) == targets, "identity")
            check(pool.score(p) == row["cost"] and row["cost"][0] <= 79, "cost")
            check(type(parent) is int, "parent")
            if i:
                check(0 <= parent < i and edge(columns, states[parent], p), "edge")
            else:
                check(parent == -1 and p == start, "root")
            states.append(p)
        seen.update(states)
    counts = Counter(pool.score(p)[0] for p in seen)
    check(counts == {77: 7, 78: 106, 79: 1970} and goal not in seen, "coverage")
    neighbours = {p for p in seen if edge(columns, p, goal)}
    direct = sorted(pool.score(p) for p in neighbours)
    check(direct == [[79, t] for t in (193, 198, 215, 223)], "target links")
    paths = set()
    peaks = Counter()
    for cert in bridge["certificates"]:
        route = [start]
        for step in cert["steps"]:
            p = bytearray(route[-1])
            ids = step["indices"]
            check(
                ids == sorted(set(ids)) and all(0 <= i < len(p) for i in ids), "indices"
            )
            for i in ids:
                p[i] ^= step["tag"]
            check(edge(columns, route[-1], p), "bridge step")
            route.append(bytes(p))
        check(len(route) == 6 and route[-1] == goal and set(route[:-1]) <= seen, "path")
        costs = list(map(pool.score, route))
        check(costs == cert["costs"], "path costs")
        peaks[max(t for k, t in costs)] += 1
        paths.add(tuple(route))
    check(len(paths) == 9 and peaks == {208: 4, 211: 2, 215: 3}, "shortest paths")
    return dict(
        counts=dict(sorted(counts.items())),
        links=direct,
        shortest_paths=len(paths),
        shortest_predecessors=len({p[-2] for p in paths}),
        minimum_peak_T=min(peaks),
        component_79="UNKNOWN",
        optimum="UNKNOWN",
    )


def replay(v5, supplement, full):
    # Only the reviewed, byte-pinned package is executable. Copy the checked
    # bytes to a temporary directory so the caller's files can stay read-only.
    raw = pinned(v5, V5, 64 << 20)
    with ZipFile(BytesIO(raw)) as archive:
        result = archive.read("HALVETH-Funktionsrekonstruktion-V5/run/result.json")
        check(hashlib.sha256(result).hexdigest() == RESULT, "result")
    extra = pinned(supplement, SUPPLEMENT, 1 << 20)
    summary = None
    with tempfile.TemporaryDirectory() as work:
        root = Path(work)
        (root / "v5.zip").write_bytes(raw)
        with ZipFile(BytesIO(extra)) as archive:
            base = "HALVETH-79-NACHTRAG/"
            manifest = archive.read(base + "SHA256SUMS.txt").decode().splitlines()
            check(len(manifest) == 4, "manifest")
            for line in manifest:
                expected, name = line.split(maxsplit=1)
                name = name.lstrip("*")
                data = archive.read(base + name)
                check(hashlib.sha256(data).hexdigest() == expected, name)
                if name in {"pruefen.py", "frontier.cpp", "ERGEBNIS.json"}:
                    (root / name).write_bytes(data)
        receipt = json.loads((root / "ERGEBNIS.json").read_bytes())
        summary = join(receipt, json.loads(result)["reverse"]["bridge"])
        flag = "--check" if full else "--verify-only"
        subprocess.run(
            [sys.executable, "-I", "-B", "pruefen.py", "v5.zip", flag],
            cwd=root,
            check=True,
            stdout=sys.stderr,
            timeout=600,
        )
        scan = receipt["terminal_76"]
        check(scan["checked"] == 2083 and not scan["found"], "terminal scan")
        summary.update(
            recomputed_expansions=full,
            terminal_checked=scan["checked"],
            direct_at_most_76=len(scan["found"]),
            controls=receipt["controls"],
        )
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v5", type=Path)
    parser.add_argument("supplement", type=Path)
    parser.add_argument(
        "--full", action="store_true", help="Repeat both frozen queue orders"
    )
    args = parser.parse_args()
    print(json.dumps(replay(args.v5, args.supplement, args.full), sort_keys=True))
