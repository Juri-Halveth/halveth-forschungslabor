"""HALVETH V5. Deterministic reconstruction, exact finite controls and replay."""

import argparse
import gc
import hashlib
import json
from pathlib import Path
import platform
import sys
import tempfile
import time
import zipfile

import kontrollen
import produktbit
import rueckwaerts
import uebertrag
import wort
from strukturkosten import require

HERE = Path(__file__).resolve().parent
PLAN = "56c89e9d2682867b81427ccfcd3b40b56542c7cfa3a23850171b43434ef7589b"
MAX_CERT = 32 * 1024**2


def portable(item):
    if type(item) is int and abs(item) > 2**53 - 1:
        return str(item)
    if isinstance(item, dict):
        return {str(k): portable(v) for k, v in item.items()}
    if isinstance(item, (tuple, list)):
        return [portable(v) for v in item]
    return item


def encode(item):
    return (
        json.dumps(
            portable(item), sort_keys=True, allow_nan=False, separators=(",", ":")
        )
        + "\n"
    ).encode("ascii")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def store(where, raw):
    require(len(raw) <= MAX_CERT, "size limit")
    tmp = where.with_suffix(".partial")
    tmp.write_bytes(raw)
    tmp.replace(where)


def load(v4, reference, tmp, plan):
    for path, key, limit in ((reference, "reference", 65536), (v4, "v4", 3000000)):
        require(
            path.stat().st_size <= limit and sha(path.read_bytes()) == plan[key],
            "input mismatch " + key,
        )
    with zipfile.ZipFile(reference) as z:
        require(
            all((tmp / name).resolve().is_relative_to(tmp) for name in z.namelist()),
            "archive boundary",
        )
        z.extractall(tmp)
    ref = tmp / "HALVETH-REFERENZ-VERGLEICH"
    lines = (ref / "SHA256SUMS.txt").read_text(encoding="utf8").splitlines()
    require(len(lines) == 3, "reference entries")
    for line in lines:
        h, f = line.split("  ", 1)
        require(sha((ref / f).read_bytes()) == h, "reference mismatch")
    sys.path.insert(0, str(ref))
    import references as Ref

    root, D = Ref.load_v4(v4, tmp)
    return root / "belege", D, Ref


def compare_previous(base, D, words, products):
    # Previous answers enter the computation only after discovery.
    checked = {}
    for name, row in {**words, **products}.items():
        old = json.loads(D.read(base / (name + ".json")))
        require(
            old["sha256"] == row["sha256"] and old["outputs"] == row["outputs"],
            "instance binding",
        )
        ref = old["reference"]
        p = ref["pins"]
        w = len(p) // 2
        if name in words:
            layout = tuple(tuple(sorted(pair)) for pair in zip(p[:w], p[w:]))
            index = row["layouts"].index(layout)
            winner = next(
                i for i, t in enumerate(row["rows"]) if [index, 0, "add"] in t["labels"]
            )
            mask = next(m for i, m in row["mask_statistics"] if i == winner)
            require(
                mask["masks"] == sorted([m["mask"], m["count"]] for m in old["masks"]),
                "V4 mask",
            )
            require(row["winners"] == [winner] and ref["kind"] == "add", "word nearest")
        else:
            require(
                row["bus"] in (p, p[w:] + p[:w])
                and row["offset"] == ref["offset"]
                and ref["kind"] == "mul",
                "product reference",
            )
            require(row["winners"] == [["target"]], "product nearest")
        require(
            row["distance"] == old["different"] and old["total"] == row["total"],
            "V4 regression",
        )
        checked[name] = dict(
            v4=sha(D.read(base / (name + ".json"))), same_distance=True, nearest=True
        )
    require(len(checked) == 20 and len(words) == 12 and len(products) == 8, "coverage")
    return checked


def compute(base, D, Ref, plan, folder, start):
    import architektur

    timings = {}

    def timed(name, fn, *args):
        gc.collect()
        t = time.perf_counter_ns()
        try:
            value = fn(*args)
        except D.R.Limit as e:
            raise OverflowError(str(e)) from e
        raw = encode(value)
        timings[name] = dict(
            elapsed_ns=time.perf_counter_ns() - t, proof_bytes=len(raw)
        )
        print(name, len(raw), sha(raw)[:12], flush=True)
        if folder:
            store(folder / "stages" / (name + ".json"), raw)
        if time.perf_counter() - start > plan["budgets"]["wall_seconds"]:
            raise TimeoutError
        return value

    words = {}
    products = {}
    cases = [
        (r["name"], r["sha256"], r["outputs"])
        for r in json.loads(D.read(base / "runs.json"))
    ]
    for name, h, outputs in cases:
        raw = D.read(base / (name + ".cnf"))
        require(sha(raw) == h, "CNF mismatch")
        header = next(
            line for line in raw.splitlines() if line.startswith(b"p cnf ")
        ).split()
        if len(outputs) == 1:
            row = products[name] = timed(
                name, produktbit.compare, D, raw, outputs, plan
            )
        else:
            by_class = []
            row = words[name] = timed(
                name, wort.analyze, D, Ref, raw, outputs, plan, by_class
            )
            timings[name]["class_ms"] = by_class
        row.update(
            sha256=h,
            outputs=outputs,
            variables=int(header[2]),
            clauses=int(header[3]),
            cnf_bytes=len(raw),
        )
    result = dict(
        schema="halveth.struktur.v5.1",
        plan_sha256=PLAN,
        v4_sha256=plan["v4"],
        reference_sha256=plan["reference"],
        scope="finite invariant checks and canonical replay, no inference of intent",
        words=words,
        products=products,
    )
    result["carry"] = timed("carry", uebertrag.run, D, base, words, plan)
    result["comparison"] = timed(
        "comparison", compare_previous, base, D, words, products
    )
    result["controls"] = timed("controls", kontrollen.run, D, Ref, plan)
    profile = {}
    arch = timed("architectures", architektur.run, profile)
    require(
        arch["plan_sha256"] == plan["architectures"]
        and arch["summary"]["holdout"]["proved"] == 24,
        "holdout",
    )
    result["architecture"] = arch
    timings["architectures"]["by_case"] = profile
    result["reverse"] = timed("reverse", rueckwaerts.run)
    result["summary"] = dict(
        words=len(words),
        word_classes=sum(len(r["rows"]) for r in words.values()),
        labels=sum(len(t["labels"]) for r in words.values() for t in r["rows"]),
        optimal_trees=sum(r["question"]["optimal_depth"] for r in words.values()),
        products=len(products),
        product_classes=sum(len(r["classes"]) for r in products.values()),
        same_nearest=len(result["comparison"]),
        holdout=arch["summary"]["holdout"]["proved"],
    )
    result["status"] = "PROVED"
    return encode(result), timings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v4", type=Path)
    parser.add_argument("--references", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="new directory")
    mode.add_argument(
        "--check", type=Path, help="recompute and compare the entire proof"
    )
    a = parser.parse_args()
    require(sys.flags.optimize == 0, "omit -O")
    start = time.perf_counter()
    data = (HERE / "plan.json").read_bytes().replace(b"\r\n", b"\n")
    require(sha(data) == PLAN, "changed experiment plan")
    plan = json.loads(data)
    path = (a.out or a.check) / "result.json"
    if a.check:
        require(0 < path.stat().st_size <= MAX_CERT, "certificate size")
    with tempfile.TemporaryDirectory() as t:
        base, D, Ref = load(a.v4, a.references, Path(t).resolve(), plan)
        if a.out:
            a.out.mkdir()
            (a.out / "stages").mkdir()
            store(
                a.out / "binding.json",
                encode(dict(plan=PLAN, inputs=[plan["v4"], plan["reference"]])),
            )
        raw, timings = compute(base, D, Ref, plan, a.out, start)
    if a.check:
        require(raw == path.read_bytes(), "canonical proof mismatch")
    else:
        store(path, raw)
    report = dict(
        python=platform.python_version(),
        os=platform.system(),
        proof_bytes=len(raw),
        stages=timings,
        elapsed_ns=round((time.perf_counter() - start) * 1e9),
        process_ns=time.process_time_ns(),
    )
    if sys.platform.startswith("linux"):
        import resource

        report["peak_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if a.out:
        store(a.out / "metrics.json", encode(report))
    print(
        json.dumps(
            dict(
                status="PROVED",
                mode="replay" if a.check else "run",
                sha256=sha(raw),
                summary=json.loads(raw)["summary"],
                milliseconds=report["elapsed_ns"] // 1000000,
                peak_rss_kib=report.get("peak_rss_kib"),
            )
        )
    )


if __name__ == "__main__":
    try:
        main()
    except (MemoryError, TimeoutError, OverflowError) as e:
        print(json.dumps(dict(status="RESOURCE_LIMIT", reason=str(e))))
        sys.exit(3)
    except (ValueError, KeyError, StopIteration, AssertionError, IndexError) as e:
        print(
            json.dumps(
                dict(
                    status="INVALID_CERTIFICATE"
                    if "--check" in sys.argv
                    else "UNKNOWN",
                    reason=str(e),
                )
            )
        )
        sys.exit(2)
