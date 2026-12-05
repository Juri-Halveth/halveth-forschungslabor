"""Lokale Anschlüsse an den gemeinsamen Mathematikraum. Python 3.11+."""
import argparse
import contextlib
from hashlib import sha256
import io
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ARCHIV = HERE.parent / "archiv"
sys.path.insert(0, str(ARCHIV))
from wissen_api import canonical, context_for, receipt


def require(condition, message):
    if not condition:
        raise ValueError(message)


def room_receipt(question):
    context = context_for(question, limit=1)
    require(context["returned"] == 1, "Die Suche im Mathematikraum hat keine Karte geliefert.")
    return receipt(context)


def nova(root, question):
    require((root / "nova/src/halveth_nova/engine.py").is_file(), "NOVA-Quelldatei fehlt.")
    sys.path.insert(0, str(root / "nova/src"))
    from halveth_nova.engine import NovaEngine

    reference = room_receipt(question)
    blob = canonical(reference) + b"\n"
    with tempfile.TemporaryDirectory() as folder:
        engine = NovaEngine(Path(folder))
        engine.init("mathematikraum")
        record = engine.store.ingest_bytes("mathematikraum/kontextbeleg.json", blob)
        matches = engine.search(reference["first_card"])
        require(record["digest"] == sha256(blob).hexdigest(), "NOVA-Quelldigest abweichend.")
        require(any(hit["source_id"] == record["source_id"] for hit in matches), "Beleg nicht wiedergefunden.")
        require(engine.store.verify()["ok"], "NOVA-Verifikation fehlgeschlagen.")
    return {"receipt": reference, "sourceSha256": record["digest"], "foundAndVerified": True}


def garden(root, question):
    require((root / "src/garden_live.py").is_file() and (root / "src/garden.py").is_file(),
            "Garden-Quelldateien fehlen.")
    sys.path.insert(0, str(root / "src"))
    import garden as native
    import garden_live

    expected = room_receipt(question)
    with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
        workspace = Path(folder)
        native.init(workspace)
        native.append(workspace, "seed", "Mathematikraum")
        command = [sys.executable, "-B", str(ARCHIV / "wissen_api.py"), question, "--limit", "1", "--receipt"]
        rc = garden_live.run_command(workspace, "Mathematikraum", command, native.read, native.store)
        require(rc == 0, "Garden meldet einen fehlgeschlagenen Archivaufruf.")
        events = garden_live.read_runs(workspace, native.store)
        require([event["kind"] for event in events] == ["run-start", "run-end"], "Laufbeleg unvollständig.")
        recorded = json.loads(events[-1]["output"])
        require(events[-1]["exitCode"] == 0 and recorded == expected, "Garden-Beleg weicht vom Archiv ab.")
    return {"receipt": recorded, "verifiedRunEvents": len(events), "exitCode": rc}


def halveth_ai(root, question):
    command = [sys.executable, "-B", str(root / "katalog.py"), "suchen",
               "halveth-forschungslabor", "--kurz", "--limit", "1", "--json"]
    response = subprocess.run(command, capture_output=True, check=True, timeout=30)
    query = json.loads(response.stdout)
    require(query.get("ok") is True and query.get("command") == "suchen" and query.get("returned") == 1
            and len(query["entries"]) == 1 and query["entries"][0]["visibility"] == "public",
            "Die öffentliche Forschungslabor-Komponente wurde nicht gefunden.")
    component = query["entries"][0]["id"]
    require(component == "github:repo:1426932134", "Die Suchantwort verweist auf ein anderes Projekt.")
    return {"receipt": room_receipt(question), "componentId": component,
            "relation": "component_resolved_then_room_queried",
            "katalogScriptSha256": sha256((root / "katalog.py").read_bytes()).hexdigest()}


def question_plan(bits):
    from erste_frage import root_options

    require(len(bits) == 16 and all(type(bit) is int and bit in (0, 1) for bit in bits),
            "Der Vier-Bit-Planer benötigt genau 16 binäre Zielwerte.")
    names = ["A", "B", "C", "D"]
    options = root_options(bits, names)
    costs = {}
    for width in range(3):
        for indices in combinations(range(4), width):
            name = "+".join(names[i] for i in indices) or "stop"
            # Fix the first bundle and stop directly afterwards in all 16 worlds.
            required_cost = (16 * width, 16 if width else 0)
            allowed = [e for e, q, r in options[name] if (q, r) == required_cost]
            require(bool(allowed), "Die Aktion fehlt im vereinbarten Kostenfenster.")
            costs[name] = min(allowed)
            groups = {}
            for world, bit in enumerate(bits):
                answer = tuple((world >> i) & 1 for i in indices)
                groups.setdefault(answer, []).append(bit)
            oracle = sum(min(group.count(0), group.count(1)) for group in groups.values())
            require(costs[name] == oracle, "Abweichung zwischen Planer und direkter Zählung.")
    reference = room_receipt("HALVETH Abfragebündel Wahrheitstabellen")
    require(reference["first_card"] == "halveth-frageplan", "Der referenzierte Fragenplaner fehlt.")
    return {"labelsByWorld": bits, "worlds": len(bits), "errorsAfterAction": costs, "roomReceipt": reference}


def sync_pair(root):
    require((root / "paarzeugen.py").is_file(), "SYNC-Quelldatei fehlt.")
    sys.path.insert(0, str(root))
    from paarzeugen import attached_example, set_trace

    example = attached_example()
    rows = (example["A"], example["B"])
    labels = []
    for world in range(16):
        word = "".join("AB"[world >> index & 1] for index in range(4))
        labels.append(int(len(set_trace(rows, range(4), word)[-1]) == 1))
    return {"target": "Vier Buchstaben setzen alle vier Startzustände auf einen Zustand zurück.",
            "transitions": rows, "planner": question_plan(labels),
            "sourceSha256": sha256((root / "paarzeugen.py").read_bytes()).hexdigest()}


def lucineta(root):
    model = root / "universum/lucineta/tminus-tplus.mjs"
    command = ["node", str(HERE / "zellentabelle.mjs"), str(model)]
    response = subprocess.run(command, capture_output=True, check=True, timeout=30)
    family = json.loads(response.stdout)
    return {"modelId": family["modelId"], "freeCellIndices": family["freeCellIndices"],
            "target": "Zelle 1 nach zwei Schritten, alle fünf übrigen Startzellen sind tot.",
            "planner": question_plan(family["labels"]), "sourceSha256": sha256(model.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="system", required=True)
    for name in ("nova", "garden", "halveth-ai", "sync", "lucineta"):
        action = actions.add_parser(name)
        action.add_argument("source", type=Path, help="Lokales Quellverzeichnis des gewählten Systems")
        if name in ("nova", "garden", "halveth-ai"):
            action.add_argument("--frage", default="Hamming")
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    if args.system in ("sync", "lucineta"):
        measurement = {"sync": sync_pair, "lucineta": lucineta}[args.system](source)
    else:
        measurement = {"nova": nova, "garden": garden, "halveth-ai": halveth_ai}[args.system](source, args.frage)
    report = {"schema": "halveth.math.anbindung.v1", "system": args.system, "measurement": measurement}
    print(json.dumps(report, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
