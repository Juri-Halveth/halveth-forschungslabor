"""Quellenurteile und eigenes, lokales Prognosetagebuch für mathematische Fragen."""

import argparse
import calendar
import json
import sqlite3
import sys
import uuid
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parent
ALIAS = {"labor-collatz": "collatz"}
AS_OF = "2026-12-05"
TARGET = "2031-12-05"
APP_ID = 0x484D4631
EVENTS = {
    "entscheidung": "veröffentlicht eine begründete mathematische Entscheidung der Aussage, positiv oder negativ",
    "bestaetigung": "veröffentlicht einen Beweis der positiven Aussage bzw. der Ja-Antwort",
    "widerlegung": "veröffentlicht eine Widerlegung der positiven Aussage bzw. einen Beweis der Nein-Antwort",
}


def load_catalog():
    cards = {}
    for book in ("frontier", "history", "labor"):
        entries = json.loads((ROOT / "data" / f"{book}.json").read_text(encoding="utf-8-sig"))
        for card in entries:
            if card["status"] == "offen":
                if card["id"] in cards:
                    raise ValueError(f"Doppelte Karten-ID {card['id']}")
                cards[card["id"]] = card
    assessments = json.loads((ROOT / "data" / "assessments.json").read_text(encoding="utf-8-sig"))
    return cards, assessments


def addressed_card(cards, name):
    if name not in cards:
        raise ValueError(f"Keine offene Karte mit der ID {name}")
    preferred = ALIAS.get(name, name)
    return preferred if preferred in cards else name


def percentage(value):
    try:
        number = Decimal(value)
        if not number.is_finite() or not 0 <= number <= 100:
            raise ValueError
        # Thousandths of a percentage point are retained exactly in the database.
        if number != number.quantize(Decimal("0.001")):
            raise ValueError
        return int(number * 1000)
    except (ValueError, InvalidOperation):
        raise argparse.ArgumentTypeError("0 bis 100 Prozent mit höchstens drei Nachkommastellen erforderlich.")


def source_url(value):
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or any(ch.isspace() for ch in value):
        raise argparse.ArgumentTypeError("Eine öffentliche HTTPS-Quellenadresse ohne Zugangsdaten ist erforderlich.")
    return value


def local_date(value):
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Datum im Format JJJJ-MM-TT erforderlich.")


def five_years(start):
    year = start.year + 5
    return date(year, start.month, min(start.day, calendar.monthrange(year, start.month)[1]))


def show(name, cards, assessments):
    canonical = addressed_card(cards, name)
    record = assessments.get(name)
    print(f"{cards[name]['title']} [{name}]")
    print(f"Aussage: {cards[name]['statement']}")
    if canonical != name:
        print(f"Dieselbe Prognosefrage wird unter {canonical} geführt.")
    if record is None:
        print("Für diese offene Karte steht das datierte Quellenurteil aus.")
        return
    print(f"Quellenurteil vom {AS_OF}, Horizont bis {TARGET}")
    for key, label in (("basis", "Beleg"), ("obstacle", "Offener Schritt"), ("outlook", "Ausblick")):
        print(f"{label}: {record[key]}")
    print("Quellen:")
    print("\n".join(record["sources"]))


def open_ledger(path, mode):
    uri = path.expanduser().resolve().as_uri() + f"?mode={mode}"
    con = sqlite3.connect(uri, uri=True, timeout=5)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        if mode == "rwc":
            con.execute("BEGIN IMMEDIATE")
        kind = con.execute("PRAGMA application_id").fetchone()[0]
        if mode == "rwc" and kind == 0 and not con.execute("SELECT 1 FROM sqlite_schema LIMIT 1").fetchone():
            con.execute(f"PRAGMA application_id = {APP_ID}")
            con.execute("""CREATE TABLE forecasts (
                id TEXT PRIMARY KEY, created TEXT NOT NULL, until_day TEXT NOT NULL,
                card TEXT NOT NULL, statement TEXT NOT NULL, event TEXT NOT NULL,
                milli_percent INTEGER NOT NULL CHECK(milli_percent BETWEEN 0 AND 100000),
                source TEXT NOT NULL, reason TEXT NOT NULL
            )""")
            con.execute("""CREATE TABLE outcomes (
                id TEXT PRIMARY KEY REFERENCES forecasts(id), recorded TEXT NOT NULL,
                observed_day TEXT NOT NULL, outcome INTEGER NOT NULL CHECK(outcome IN (0,1)),
                source TEXT NOT NULL, note TEXT NOT NULL
            )""")
        elif kind != APP_ID:
            raise ValueError("Die gewählte Datenbank gehört nicht zum HALVETH-Prognosetagebuch.")
        con.commit()
        con.row_factory = sqlite3.Row
        return con
    except Exception:
        con.close()
        raise


def text_arg(value):
    text = value.strip()
    if not text:
        raise argparse.ArgumentTypeError("Leere Begründung.")
    return text


def tracker(args, cards):
    now = datetime.now(timezone.utc)
    day = now.date()
    if args.cmd == "add":
        canonical = addressed_card(cards, args.card)
        end = args.until or five_years(day)
        if end <= day:
            raise ValueError("Der letzte Tag muss nach dem heutigen UTC-Datum liegen.")
        key = str(uuid.uuid4())
        with closing(open_ledger(args.ledger, "rwc")) as con, con:
            con.execute("INSERT INTO forecasts VALUES (?,?,?,?,?,?,?,?,?)", (
                key, now.isoformat(), end.isoformat(), canonical, cards[canonical]["statement"],
                args.event, args.percent, args.source, args.reason))
        print(f"{key} | subjektiv | {canonical} | {Decimal(args.percent)/1000}% | vom {day + timedelta(days=1)} bis einschließlich {end} UTC")
        print(f"Entscheidungsregel: Die vorher festgelegte Quelle {EVENTS[args.event]}.")
        print(args.source)
        return
    if args.cmd == "history":
        with closing(open_ledger(args.ledger, "ro")) as con:
            query = """SELECT f.*, o.outcome, o.observed_day, o.source AS result_source,
                       o.note AS result_note FROM forecasts AS f LEFT JOIN outcomes AS o
                       USING(id) ORDER BY created, id"""
            for entry in con.execute(query):
                row = dict(entry)
                p = Decimal(row.pop("milli_percent")) / 100000
                row["subjective_percent"] = str(p * 100)
                row["brier"] = None if row["outcome"] is None else str((p - row["outcome"]) ** 2)
                print(json.dumps(row, ensure_ascii=False))
        return
    with closing(open_ledger(args.ledger, "rw")) as con, con:
        con.execute("BEGIN IMMEDIATE")
        item = con.execute("SELECT * FROM forecasts WHERE id=?", (args.id,)).fetchone()
        if item is None:
            raise ValueError("Prognose-ID unbekannt.")
        if con.execute("SELECT 1 FROM outcomes WHERE id=?", (args.id,)).fetchone():
            raise ValueError("Ein Ergebnis wurde bereits dokumentiert.")
        end = date.fromisoformat(item["until_day"])
        start = datetime.fromisoformat(item["created"]).date()
        if args.observed <= start or args.observed > day:
            raise ValueError("Das Belegdatum muss nach dem UTC-Erfassungstag liegen und darf nicht in der Zukunft liegen.")
        result = int(args.outcome == "ja")
        if result and args.observed > end:
            raise ValueError("Das positive Ereignis muss spätestens am letzten Tag des Horizonts eingetreten sein.")
        if not result and args.observed <= end:
            raise ValueError("Ein negatives Ergebnis kann erst nach dem letzten vollständigen UTC-Tag festgestellt werden.")
        con.execute("INSERT INTO outcomes VALUES (?,?,?,?,?,?)", (
            args.id, now.isoformat(), args.observed.isoformat(), result, args.source, args.note))
        score = (Decimal(item["milli_percent"]) / 100000 - result) ** 2
        print(f"Manuell beurteilt. Brier-Fehler dieser Prognose: {score} (0 ist der kleinste Fehler).")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, epilog="Quellenurteile sind datiert. Prozentwerte stammen ausschließlich vom Benutzer. UTC-Tagesgrenzen.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="Offene Fragen mit zusammengehörigen Karten auflisten")
    item = sub.add_parser("show", help="Beleg, offenen Schritt und Fünfjahresurteil anzeigen")
    item.add_argument("card")
    track = sub.add_parser("add", help="Neue eigene Wahrscheinlichkeit und Entscheidungskriterium festlegen")
    track.add_argument("card")
    track.add_argument("--event", choices=EVENTS, required=True)
    track.add_argument("--percent", type=percentage, required=True, help="Eigener subjektiver Prozentwert")
    track.add_argument("--until", type=local_date, help="Letzter UTC-Tag, standardmäßig fünf Kalenderjahre ab heute")
    track.add_argument("--source", type=source_url, required=True, help="Vorab festgelegte Quelle für die spätere Entscheidung")
    track.add_argument("--reason", type=text_arg, required=True, help="Begründung der eigenen Prognose")
    resolve = sub.add_parser("settle", help="Manuell bekanntes Ergebnis mit datiertem Beleg eintragen")
    resolve.add_argument("id", help="Prognose-ID aus add oder history")
    resolve.add_argument("--outcome", choices=("ja", "nein"), required=True)
    resolve.add_argument("--observed", type=local_date, required=True, help="UTC-Datum des positiven Ereignisses bzw. der Negativfeststellung")
    resolve.add_argument("--source", type=source_url, required=True, help="Beleg für die Entscheidung nach der vorher festgelegten Regel")
    resolve.add_argument("--note", type=text_arg, required=True, help="Warum der Beleg das festgelegte Ereignis entscheidet")
    history = sub.add_parser("history", help="Gespeicherte Prognosen, Quellen und gegebenenfalls Brier-Werte zeigen")
    for command in (track, resolve, history):
        command.add_argument("--ledger", type=Path, required=True, help="Eigene lokale SQLite-Datei für dieses Tagebuch")
    args = parser.parse_args(argv)
    try:
        if args.cmd in ("history", "settle"):
            tracker(args, {})
            return 0
        cards, assessments = load_catalog()
        if args.cmd == "list":
            groups = {}
            for name in sorted(cards):
                groups.setdefault(addressed_card(cards, name), []).append(name)
            for canonical, names in sorted(groups.items()):
                print(f"{canonical} | {cards[canonical]['title']} | Karten: {', '.join(names)}")
            print(f"{len(groups)} unterschiedliche Fragen in {len(cards)} offenen Karten.")
        elif args.cmd == "show":
            show(args.card, cards, assessments)
        else:
            tracker(args, cards)
        return 0
    except (ValueError, KeyError, OSError, sqlite3.Error) as exc:
        print(f"Fehler: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    for console_stream in (sys.stdout, sys.stderr):
        if hasattr(console_stream, "reconfigure"):
            console_stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
