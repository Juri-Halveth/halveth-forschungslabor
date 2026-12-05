"""Quellengebundene Ereignisse aus der Geschichte ausgewählter Katalogkarten."""
import argparse
import json
import re
import sys
from datetime import date
from urllib.parse import urlsplit

from catalogue import FILES, read


EVENT_TYPES = {
    "formulierung", "teilresultat", "rechnung", "ankuendigung", "preprint",
    "beweispublikation", "widerlegung", "formalisierung", "anerkennung", "nutzung", "revision",
}


def _date_fields(value):
    """Bewahre überlieferte Genauigkeit. Ein blanker Monat bedeutet keinen Januartermin."""
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", value):
        raise ValueError(f"Ungültiges Ereignisdatum {value!r}")
    parts = list(map(int, value.split("-")))
    date(*(parts + [1] * (3 - len(parts))))
    return parts[0], ("Jahr", "Monat", "Tag")[len(parts) - 1]


def timeline(id=None):
    """Chronik einer Karte oder aller erfassten Ereignisse, ohne verwandte Sätze einzumischen."""
    known = {row["id"] for book in FILES for row in read(f"data/{book}.json")}
    if id is not None and id not in known:
        raise ValueError(f"Unbekannte Karten-ID {id!r}")
    result = []
    seen = set()
    for row in read("data/ereignisse.json"):
        key = row["event_id"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key) or key in seen:
            raise ValueError(f"Ungültige oder doppelte Ereignis-ID {key!r}")
        seen.add(key)
        direct, related = row["card_ids"], row["related_card_ids"]
        if not direct or not all(isinstance(ids, list) and len(ids) == len(set(ids)) for ids in (direct, related)):
            raise ValueError(f"{key}: ungültige Kartenliste")
        if (set(direct) | set(related)) - known or set(direct) & set(related):
            raise ValueError(f"{key}: unbekannte oder mehrdeutige Kartenverknüpfung")
        if row["event_type"] not in EVENT_TYPES or not row["status_at_event"].strip() or not row["description"].strip():
            raise ValueError(f"{key}: unvollständiges Ereignis")
        if not row["sources"]:
            raise ValueError(f"{key}: Beleg fehlt")
        for source in row["sources"]:
            url = urlsplit(source["url"])
            if not source["title"].strip() or url.scheme != "https" or not url.netloc:
                raise ValueError(f"{key}: ungültiger Beleg")
        year, precision = _date_fields(row["date"])
        if id is None or id in direct:
            result.append(dict(row, year=year, precision=precision))
    # ISO-Text sortiert nach bekanntem Präfix; ID ist nur ein stabiler Tie-Break.
    return sorted(result, key=lambda row: (row["date"], row["event_id"]))


def main(argv=None):
    args = argparse.ArgumentParser(description=__doc__, epilog=(
        "Jahr und Monat bleiben in der Genauigkeit des Belegs. Bei überlappenden "
        "Zeitangaben ist die Anzeigereihenfolge innerhalb des Intervalls offen."))
    args.add_argument("id", nargs="?", help="Karten-ID (ohne ID gesamte Chronik)")
    args.add_argument("--json", action="store_true", help="Strukturierte Ereignisse mit Quellen")
    options = args.parse_args(argv)
    try:
        rows = timeline(options.id)
    except ValueError as exc:
        args.error(str(exc))
    if options.json:
        print(json.dumps(rows, ensure_ascii=True, indent=2))
        return
    print(f"{len(rows)} Ereignisse" + (f" für {options.id}" if options.id else ""))
    for row in rows:
        print(f"\n{row['date']}  {row['event_type']}  |  {row['status_at_event']}")
        print(f"  {row['description']}")
        print(f"  Karten: {', '.join(row['card_ids'])}")
        if row["related_card_ids"]:
            print(f"  Verwandte Karten: {', '.join(row['related_card_ids'])}")
        for source in row["sources"]:
            print(f"  {source['title']}  {source['url']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
