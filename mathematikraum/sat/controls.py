"""Small, native controls. Run before timing the three Kissat arms."""

from pathlib import Path
import json, random, sys
import live, native
from verify import need, drat


def main(binary, out):
    out.mkdir()
    results = {}
    for label, expected, (n, cs) in (
        ("root", "UNSAT", live.tseitin(8, random.Random(1), 1)),
        (
            "unit",
            "SAT",
            (3, live.parity_cnf([1, 2], 0) + live.parity_cnf([1, 2, 3], 1)),
        ),
        ("guards", "UNSAT", live.gated(8, random.Random(6), True)),
        ("sat", "SAT", live.gated(8, random.Random(5), False)),
    ):
        for mode in ("stock", "restricted", "hook"):
            key = label + "-" + mode
            folder = out / key
            r = native.native_run(
                binary, n, cs, mode == "hook", 5, folder, stock=mode == "stock"
            )
            results[key] = r
            need(
                r["status"] == expected and not r["protocol_error"], key + ": " + str(r)
            )
            if mode != "hook":
                need(not r["work"].get("calls") and not r["accepted"], "disabled hook")
            elif label == "unit":
                need(r["work"]["accept_unit"] > 0, "no accepted propagation")
            elif label == "root":
                need(
                    r["work"]["accept_conflict"] == 1 and r["empty_reason"],
                    "no root contradiction",
                )
            elif label == "guards":
                logs = (folder / "solver.log").read_text().splitlines()
                levels = [
                    int(l.split()[3]) for l in logs if l.startswith("c HALVETH QUERY ")
                ]
                need(any(x > y for x, y in zip(levels, levels[1:])), "no backtrack")
                need(r["audit"].get("conditional_xor", 0) > 0, "no guarded event")
                bad = out / "truncated.drat"
                proof = (folder / "proof.drat").read_bytes().splitlines()
                need(proof[-1] == b"0", "missing proof end")
                bad.write_bytes(b"\n".join(proof[:-1]) + b"\n")
                need(
                    not drat(folder / "augmented.cnf", bad, 3, out / "truncated.log"),
                    "truncated proof accepted",
                )
            print(
                key,
                r["status"],
                r["work"].get("calls", 0),
                r["accepted"],
                r["work"].get("skipped", 0),
            )
    (out / "results.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]))
