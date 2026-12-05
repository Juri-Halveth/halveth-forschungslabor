"""MSC-Fachschubladen mit lokaler Lehrkartenzuordnung. Funktioniert offline."""

import argparse
import csv
import json
import re
import sys
from copy import deepcopy
from functools import lru_cache
from pathlib import Path

import catalogue


ROOT = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def _atlas():
    dataset = json.loads((ROOT / "data/msc_karten.json").read_text(encoding="utf-8"))
    with (ROOT / dataset["classification"]["local"]).open(encoding="iso-8859-1", newline="") as src:
        rows = {r["code"]: r["text"] for r in csv.DictReader(src, delimiter="\t")}
    source_heads = {k[:2] for k in rows if re.fullmatch(r"[0-9]{2}-XX", k)}
    drawers = {}
    for spec in dataset["subjects"]:
        code = spec["code"]
        example = spec["example"]
        if code in drawers or code not in source_heads:
            raise ValueError(f"Doppelte oder ungültige MSC-Hauptklasse {code!r}")
        if not re.fullmatch(re.escape(code)+r"[A-Z]\d\d", example) or example not in rows:
            raise ValueError(f"Unpassende oder fehlende Unterklasse {example!r} in {code}")
        drawers[code] = {
            "code": code, "name": spec["name"], "msc_name": rows[code+"-XX"],
            "question": spec["question"], "example_code": example, "example_name": rows[example],
            "source": dataset["classification"], "entry": spec["entry"],
            "entry_checked": dataset["entries_checked"], "cards": [],
        }
    if set(drawers) != source_heads:
        raise ValueError(f"Fachschubladen fehlen für {sorted(source_heads-set(drawers))}")
    cards = {r["id"]: r for r in catalogue.cards()}
    mapped = set()
    for assignment in dataset["assignments"]:
        key, codes = assignment["id"], assignment["classes"]
        if key in mapped or key not in cards:
            raise ValueError(f"Doppelte oder verwaiste Lehrkartenzuordnung {key!r}")
        if not codes or len(codes) != len(set(codes)) or not set(codes).issubset(drawers):
            raise ValueError(f"Ungültige Fachzuordnung für {key}")
        if not assignment["reason"].strip():
            raise ValueError(f"Die fachliche Begründung fehlt für {key}")
        mapped.add(key)
        item = {field: cards[key][field] for field in ("id", "title", "year")}
        for code in codes:
            drawers[code]["cards"].append(dict(item, reason=assignment["reason"]))
    for drawer in drawers.values():
        drawer["cards"].sort(key=lambda row: (row["year"], row["id"]))
        drawer["card_count"] = len(drawer["cards"])
        drawer["coverage"] = "LEHRKARTEN_ZUGEORDNET" if drawer["cards"] else "KLASSIFIKATION_UND_EINSTIEG"
    return drawers, sorted(set(cards)-mapped), len(cards)


def _code(value):
    value = str(value).strip().upper()
    if not re.fullmatch(r"[0-9]{2}(-XX)?", value):
        raise ValueError("Eine zweistellige MSC-Hauptklasse eingeben, etwa 03 oder 03-XX.")
    return value[:2]


def subject(code):
    """Return one independent copy, including all card IDs, rationales and source URLs."""
    code = _code(code)
    drawers, _, _ = _atlas()
    if code not in drawers:
        raise ValueError(f"{code} ist keine vorhandene MSC-2020-Hauptklasse.")
    return deepcopy(drawers[code])


def summary():
    drawers, unmapped, total = _atlas()
    return {
        "subjects": len(drawers),
        "subjects_with_cards": sum(bool(d["cards"]) for d in drawers.values()),
        "distinct_cards": total,
        "assigned_cards": total-len(unmapped),
        "unassigned": list(unmapped),
        "assignments": sum(d["card_count"] for d in drawers.values()),
    }


def _print_subject(drawer):
    print(f"{drawer['code']}-XX   {drawer['name']}  ·  {drawer['msc_name']}")
    print(drawer["question"])
    print(f"Beispiel aus MSC2020    {drawer['example_code']}   {drawer['example_name']}")
    print(f"Klassifikation    {drawer['source']['url']}")
    print(f"Einstieg    {drawer['entry']['title']}\n            {drawer['entry']['url']}")
    if not drawer["cards"]:
        print("Für dieses Fach enthält der Lehrkatalog bislang keine zugeordnete Karte.")
        return
    print(f"Redaktionell zugeordnete Lehrkarten    {drawer['card_count']}")
    for row in drawer["cards"]:
        print(f"  {row['year']:>5}  {row['id']}  ·  {row['title']}\n         {row['reason']}")


def _print_index():
    drawers, _, _ = _atlas()
    counts = summary()
    print("HALVETH  /  FACHATLAS  /  MSC 2020")
    print(f"{counts['subjects']} Fachschubladen, davon {counts['subjects_with_cards']} mit Lehrkarten.")
    print(f"{counts['assigned_cards']} von {counts['distinct_cards']} Lehrkarten sind redaktionell zugeordnet.")
    print(f"Über Mehrfachzuordnungen entstehen {counts['assignments']} Karte-Fach-Verbindungen.")
    if counts["unassigned"]:
        print("Neu eingetroffen und noch offen: " + ", ".join(counts["unassigned"]))
    print("Nr   Fach                                           Lehrkarten")
    for key in sorted(drawers):
        drawer = drawers[key]
        print(f"{key}   {drawer['name']:<47} {drawer['card_count']:>3}")
    print("Eine Fachschublade öffnen: python fachatlas.py 03")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code", nargs="?", help="Zweistellige Hauptklasse, z. B. 03")
    parser.add_argument("--json", action="store_true", help="Strukturierte Ausgabe für andere Werkzeuge")
    args = parser.parse_args(argv)
    try:
        if args.code is not None:
            drawer = subject(args.code)
            if args.json:
                print(json.dumps(drawer, ensure_ascii=False, indent=2))
            else:
                _print_subject(drawer)
        elif args.json:
            print(json.dumps(summary(), ensure_ascii=False, indent=2))
        else:
            _print_index()
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    if not sys.stdout.isatty() and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
