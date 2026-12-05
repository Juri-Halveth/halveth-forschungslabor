"""Build only this example and execute its compiled contracts in Foundry's local test EVM."""

import argparse
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent
SEED = "0x48414c56455448"
RUNS = 1024
MAX = 2**256 - 1
DENOMINATOR = 10_000
INPUTS = ("src/Anteile.sol", "test/Anteile.t.sol", "foundry.toml")


def digest(blob):
    return sha256(blob).hexdigest()


def vectors():
    amounts = (0, 1, 9999, 10000, 10001, 2**128 + 1234, 2**255 - 1, 2**255, MAX - 1, MAX)
    rates = (0, 1, 3, 3333, 5000, 9999, 10000)
    out = []
    for total, bps in product(amounts,rates):
        allocated = total * bps // DENOMINATOR  # Direct reference, unlimited integer arithmetic.
        out.append((total,bps,allocated,total-allocated))
    return out


def vector_source(rows):
    calls = "\n".join(f"        check({t}, {b}, {a}, {r});" for t,b,a,r in rows)
    return """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;
import {Anteile} from "../src/Anteile.sol";
contract PythonVectorsTest {
    function check(uint256 total, uint256 bps, uint256 amount, uint256 remainder) private pure {
        (uint256 share, uint256 rest) = Anteile.split(total, bps);
        assert(share == amount && rest == remainder);
    }
    function test_python_exact_vectors() public pure {
""" + calls + "\n    }\n}\n"


def check_domain():
    """For each tail and rate check both endpoints of the affine quotient interval."""
    count = 0
    for r in range(DENOMINATOR):
        q_max = (MAX-r) // DENOMINATOR
        top_amount = q_max*DENOMINATOR + r
        if not (top_amount <= MAX < top_amount+DENOMINATOR):
            raise AssertionError(f"Unvollständiges Quotientenintervall für r={r}")
        for bps in range(DENOMINATOR+1):
            tail_product = r*bps
            small, leftover = divmod(tail_product,DENOMINATOR)
            high_product = q_max*bps
            high_share = high_product + small
            # At q=0 share=small. At q=q_max share=high_share. For fixed r,bps
            # all variable products, sums and the gap total-share are affine in q.
            if not (0 <= tail_product <= MAX and 0 <= small <= r and
                    0 <= high_product <= MAX and high_share <= top_amount and
                    0 <= leftover < DENOMINATOR and
                    top_amount*bps == DENOMINATOR*high_share + leftover):
                raise AssertionError(f"Gegenbeispiel bei Rest {r}, Basispunkten {bps}")
            count += 1
    return {
        "status":"PASSED",
        "residue_rate_pairs":count,
        "amounts_per_rate":str(MAX+1),
        "valid_rates":DENOMINATOR+1,
        "numeric_scope":"Python-Ganzzahlarithmetik. Jede Restklasse und jeder gültige Satz, je die Randquotienten 0 und floor((2^256-1-r)/10000).",
        "extension":"Für feste r und bps sind Blockprodukt, Anteil, Restbetrag und Rundungsidentität affin im Quotienten. Die geprüften Ränder schließen das gesamte ganzzahlige Intervall ein.",
    }


def run(forge):
    # Ignore inherited Foundry options, including RPC profiles. Both files under
    # test are our own. The ephemeral build root has no framework or dependencies.
    env = {k:v for k,v in os.environ.items() if not k.startswith(("DAPP_","FOUNDRY_"))}
    env["NO_COLOR"] = "1"
    version = subprocess.check_output([forge, "--version"], env=env, encoding="utf-8")
    rows = vectors()
    generated = vector_source(rows).encode("utf-8")
    with TemporaryDirectory(prefix="anteile-") as temp:
        work = Path(temp)
        for name in INPUTS:
            dest = work / name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
        (work / "test" / "PythonVectors.t.sol").write_bytes(generated)
        cmd = [forge, "test", "--root", ".", "--offline", "--use", "0.8.28", "--no-cache",
               "--fuzz-seed", SEED, "--fuzz-runs", str(RUNS), "--json"]
        proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, encoding="utf-8")
        if proc.returncode:
            raise RuntimeError(f"Lokaler Forge-Test fehlgeschlagen ({proc.returncode}).\n{proc.stdout}\n{proc.stderr}")
        report = json.loads(proc.stdout)
        tests = {}
        for suite, body in report.items():
            tests.update({f"{suite}/{method}": data["status"] for method,data in body["test_results"].items()})
        expected = {
            "test/Anteile.t.sol:AnteileTest/testFuzz_split(uint256,uint16)",
            "test/Anteile.t.sol:AnteileTest/test_invalid_basis_points()",
            "test/Anteile.t.sol:AnteileTest/test_limits()",
            "test/PythonVectors.t.sol:PythonVectorsTest/test_python_exact_vectors()",
        }
        fuzz = report["test/Anteile.t.sol:AnteileTest"]["test_results"]["testFuzz_split(uint256,uint16)"]
        if set(tests) != expected or set(tests.values()) != {"Success"} or fuzz["kind"]["Fuzz"]["runs"] != RUNS:
            raise ValueError(f"Unerwartetes EVM-Testergebnis {tests}")
        executables = {}
        compiler_source_hash = None
        solc = None
        for path in ("Anteile.t.sol/AnteileTest.json", "PythonVectors.t.sol/PythonVectorsTest.json"):
            artifact = json.loads((work / "out" / path).read_bytes())
            solc = artifact["metadata"]["compiler"]["version"]
            if solc != "0.8.28+commit.7893614a" or artifact["metadata"]["settings"]["evmVersion"] != "cancun":
                raise ValueError("Compiler oder EVM-Ziel weichen vom Prüfvertrag ab")
            source_hash = artifact["metadata"]["sources"]["src/Anteile.sol"]["keccak256"]
            if compiler_source_hash is not None and source_hash != compiler_source_hash:
                raise ValueError("Die zwei Artefakte binden verschiedene Bibliotheksquellen")
            compiler_source_hash = source_hash
            bytecode = bytes.fromhex(artifact["deployedBytecode"]["object"].removeprefix("0x"))
            executables[path] = {"size":len(bytecode),"sha256":digest(bytecode)}
    return {
        "schema":"halveth.anteile.pruefung.v1",
        "status":"PASSED",
        "scope":"Kompilierte interne Bibliotheksfunktion, eingebettet in zwei eigene Testverträge und lokal in der Forge-EVM ausgeführt.",
        "toolchain":{"forge":version.splitlines(), "solc":solc, "evm_version":"cancun"},
        "offline":True,
        "seed":SEED,
        "valid_fuzz_runs":RUNS,
        "directed_bitwise_vectors":63,
        "python_bigint_vectors":len(rows),
        "invalid_rate_vectors":3,
        "inputs_sha256":{name:digest((ROOT/name).read_bytes()) for name in (*INPUTS,"pruefen.py")},
        "generated_test_sha256":digest(generated),
        "library_keccak256_in_compiler_metadata":compiler_source_hash,
        "test_runtime_bytecode":executables,
        "tests":dict(sorted(tests.items())),
        "falsifier":"Ein gültiges Paar mit Revert, abweichendem Rundungswert, fehlerhafter Restbildung oder falschem Summentest. Ungültige Basispunkte mit anderem Ergebnis oder fehlendem benutzerdefiniertem Fehler.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,help="Abgelegter JSON-Prüfbeleg")
    parser.add_argument("--alle-reste",action="store_true",help="Zusätzlich alle 100.010.000 Rest/Basispunkt-Paare und die Quotientenränder prüfen")
    args = parser.parse_args(argv)
    forge = shutil.which("forge")
    if forge is None:
        parser.exit(2,"Benötigt werden lokales Forge und solc 0.8.28 im Forge-Compiler-Cache.\n")
    receipt = run(forge)
    if args.alle_reste:
        receipt["whole_domain_certificate"] = check_domain()
    result = json.dumps(receipt,ensure_ascii=False,indent=2) + "\n"
    if args.out:
        args.out.write_text(result,encoding="utf-8",newline="\n")
    else:
        print(result,end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
