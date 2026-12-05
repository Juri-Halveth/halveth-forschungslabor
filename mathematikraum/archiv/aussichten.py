"""Subjektive Dreifachprognosen mit getrennt belegtem Mathematikstand bis 2031."""
import argparse
import json
import sys

from catalogue import cards, read


OUTCOMES = ("ja", "nein", "offen")
MODEL_FIELDS = ("question", "yes", "no", "reason", "revision")


def load():
    dataset = read("data/prognosemodelle.json")
    assessments = read("data/assessments.json")
    index = {row["id"]: row for row in cards()}
    for key, model in dataset["models"].items():
        if key not in index or key not in assessments or not assessments[key].get("sources"):
            raise ValueError(f"{key} fehlt eine Karte oder verknüpfte Fachquelle.")
        if any(not isinstance(model.get(name), str) or not model[name].strip() for name in MODEL_FIELDS):
            raise ValueError(f"{key} fehlt eine Ereignisdefinition oder Begründung.")
        weights = model.get("weights", {})
        if (set(weights) != set(OUTCOMES)
                or any(type(w) is not int or not 0 <= w <= 100 for w in weights.values())
                or sum(weights.values()) != 100):
            raise ValueError(f"{key} braucht drei ganzzahlige Gewichte mit Summe 100.")
    for alias, target in dataset["aliases"].items():
        if alias not in index or alias in dataset["models"] or target not in dataset["models"]:
            raise ValueError(f"Ungebundener oder mehrdeutiger Prognosealias {alias}.")
    return dataset, assessments, index


def materialize(data, card_id):
    dataset, assessments, index = data
    key = dataset["aliases"].get(card_id, card_id)
    if key not in dataset["models"]:
        raise ValueError(f"Für {card_id} liegt in diesem Stand keine subjektive Dreifachprognose vor.")
    card, assessment = index[key], assessments[key]
    return {
        "id": key, "requested_card": card_id, "aliases": [a for a, t in dataset["aliases"].items() if t == key],
        "schema": dataset["schema"], "as_of": dataset["as_of"], "deadline_utc": dataset["deadline_utc"],
        "unit": dataset["unit"], "interpretation": dataset["interpretation"], "method": dataset["method"],
        "resolution": dataset["resolution"], "otherwise": dataset["otherwise"],
        **dataset["models"][key],
        "evidence": {
            "title": card["title"], "status": card["status"], "year": card["year"],
            "date_note": card["date_note"], "basis": assessment["basis"],
            "obstacle": assessment["obstacle"], "source_outlook": assessment["outlook"],
            "sources": list(dict.fromkeys([*assessment["sources"], *(s["url"] for s in card["sources"])])),
        },
    }


def record_for(card_id):
    """Vollständiges JSON-kompatibles Objekt; ein Alias liefert das Modell derselben Aussage."""
    return materialize(load(), card_id)


def all_records():
    data = load()
    return [materialize(data, k) for k in sorted(data[0]["models"])]


def render(record):
    evidence = record["evidence"]
    weights = record["weights"]
    return "\n".join((
        record["question"],
        f"Subjektives Fünfjahresmodell vom {record['as_of']} bis {record['deadline_utc']}",
        f"Ja {weights['ja']} % | Nein {weights['nein']} % | Offen {weights['offen']} %",
        f"Ja · {record['yes']}", f"Nein · {record['no']}", f"Offen · {record['otherwise']}",
        f"Auflösung · {record['resolution']}",
        f"Modellannahme · {record['reason']}", record["interpretation"],
        f"Neue Evidenz · {record['revision']}",
        f"Katalogstatus {evidence['status']} · Jahresanker {evidence['year']} · {evidence['date_note']}",
        f"Quellenstand · {evidence['basis']}", f"Beweislücke · {evidence['obstacle']}",
        f"Zeiturteil aus den Quellen · {evidence['source_outlook']}",
        *evidence["sources"],
    ))


def render_for(card_id):
    return render(record_for(card_id))


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("id", nargs="?", help="Karten-ID oder Alias. Ohne ID erscheinen alle Modelle.")
    cli.add_argument("--json", action="store_true", help="Vollständige Modelle maschinenlesbar ausgeben")
    args = cli.parse_args(argv)
    try:
        if args.id:
            row = record_for(args.id)
            print(json.dumps(row, ensure_ascii=False, indent=2) if args.json else render(row))
            return 0
        rows = all_records()
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            print(f"{len(rows)} verschiedene Fragen · subjektive Szenariogewichte in Prozent · "
                  f"Stand {rows[0]['as_of']} · bis {rows[0]['deadline_utc']}")
            print("Details, Entscheidungsregeln und Belege mit aussichten.py KARTEN-ID.")
            print("   Ja   Nein   Offen   Karten-ID und Fragestellung")
            for row in rows:
                w = row["weights"]
                print(f"{w['ja']:5} {w['nein']:6} {w['offen']:7}   {row['id']}  {row['question']}")
    except (ValueError, KeyError, OSError) as exc:
        cli.exit(2, f"Prognose kann nicht gelesen werden: {exc}\n")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
