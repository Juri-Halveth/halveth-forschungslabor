"""Quellengebundener Offline-Kontext aus dem Mathematikraum für lokale CLI-Clients."""
import argparse
import hashlib
import json
import sys

from catalogue import FILES, cards, retrieve
from math_checks import CHECKS


SCHEMA = "halveth.math.context.v1"
STATUS_GUIDANCE = {
    "bewiesen": "Prüfe, ob Datentypen, Vorbedingungen und Quantoren des Satzes zum Programm passen.",
    "offen": "Verwende die Aussage als Forschungsfrage. Eine Korrektheits- oder Terminierungsgarantie braucht ein unabhängiges Argument.",
    "widerlegt": "Nutze das belegte Gegenbeispiel als Regressionstest, wenn seine Eingabe im spezifizierten Typ liegt.",
    "bedingt": "Führe jede zusätzliche Annahme als eigene Voraussetzung im Test- oder Spezifikationsvertrag.",
    "konstruktiv": "Übertrage das Verfahren mit seinen Eingabegrenzen und prüfe das tatsächlich implementierte Ergebnis.",
    "unabhaengig": "Binde jede Ableitung an das angegebene Axiomensystem und an mögliche Zusatzannahmen.",
    "ungeprueft": "Dokumentiere Aussage und Voraussetzungen und prüfe sie unabhängig, bevor du sie zur Begründung von Programmverhalten verwendest.",
}
CHECK_GUIDANCE = {
    "anteile": "Prüfe für den gesamten Eingabebereich die Erhaltung des Betrags und die Obergrenze aller Zwischenprodukte. Vergleiche zusätzlich den kompilierten Code mit einer unbegrenzten ganzzahligen Referenz.",
    "bezout": "Prüfe mit exakter Ganzzahlarithmetik, ob der berechnete ggT die Bézout-Gleichung erfüllt.",
    "crt": "Verifiziere jede Eingabekongruenz am Ergebnis und die Voraussetzung für Eindeutigkeit.",
    "fermat": "Nutze F₅ = 2³² + 1 als Regressionseingabe für einen Primzahltest. Der echte Teiler 641 und der ganzzahlige Quotient 6700417 bezeugen die Zusammengesetztheit.",
    "pascal": "Berechne die Koeffizienten mit der Pascal-Rekurrenz und vergleiche die Polynomauswertung mit einer direkten ganzzahligen Potenz.",
    "burnside": "Vergleiche die Anzahl der Rotationsklassen binärer Wörter mit der mittleren Fixpunktzahl aller zugelassenen Rotationen.",
    "catalan": "Zähle kurze Klammerwörter mit nichtnegativen Präfixsummen und Endsumme null und vergleiche die Anzahl mit der Catalan-Formel.",
    "cayley": "Setze kleine ganzzahlige 2×2-Matrizen in ihr charakteristisches Polynom ein und prüfe jeden Eintrag der resultierenden Matrix.",
    "trees": "Vergleiche bei kleinen einfachen Graphen die Determinante eines Laplace-Kofaktors mit der Anzahl vollständig aufgezählter Spannbäume.",
    "paths": "Erzeuge kleine Graphen mit nichtnegativen Gewichten und vergleiche die Distanz mit einer unabhängigen Berechnung.",
    "lagrange": "Rekonstruiere ein bekanntes Polynom aus verschiedenen Stützstellen und prüfe mit rationaler Arithmetik zusätzliche Werte.",
    "simpson": "Vergleiche die Quadratur für Monome von Grad null bis drei mit dem exakten Integral und teste ein Polynom vierten Grades als Gegenprobe.",
    "bayes": "Zähle in einem endlichen Wahrscheinlichkeitsraum günstige Fälle und Konditionierungsfälle separat. Prüfe den Quotienten gegen die Bayes-Formel.",
    "markov": "Prüfe die Zeilensummen der Übergangsmatrix und die Gleichung für eine stationäre Verteilung.",
    "hamming": "Prüfe für jedes der 16 Codewörter des (7,4)-Codes die Rekonstruktion des gesendeten Codeworts ohne Fehler und nach jedem einzelnen Bitfehler.",
    "lower_bound": "Teste bei sortierter Eingabe die Trennstelle zwischen Werten kleiner als dem Suchschlüssel und den übrigen Werten. Berücksichtige leere Folgen und Duplikate.",
    "mobius": "Erzeuge die Teilersummen einer bekannten ganzzahligen Folge und prüfe deren Rekonstruktion mit der Möbiusfunktion an jedem Index im Fenster.",
    "inclusion": "Zähle die Vereinigung kleiner Mengen explizit und vergleiche sie mit der Einschluss-Ausschluss-Formel, auch bei vollständiger Überlappung.",
    "simplex": "Erzeuge den Rand des 4-Simplex, entferne doppelte Teilflächen und vergleiche die Anzahlen nach Dimension und ihre alternierende Summe.",
    "collatz": "Setze für eine Simulation ein Schrittbudget und gib bei dessen Erreichen einen eigenen Ergebnisstatus aus.",
    "goldbach": "Dokumentiere die ganzzahlige Suchgrenze. Prüfe für jeden gefundenen Zeugen die Primzahleigenschaft und Summe.",
    "frageplan": "Vergleiche bei einer kleinen vollständig angegebenen Weltentabelle den Plan mit einem unabhängigen exakten Oracle unter derselben Kostenfunktion.",
}


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def context_card(row):
    if row["book"] not in FILES:
        raise ValueError("Für den Standardexport wird eine Karte aus dem kuratierten Paket benötigt.")
    key = row.get("check")
    if key is not None and (not isinstance(key, str) or key != "frageplan" and key not in CHECKS):
        raise ValueError(f"{row['id']} verweist auf eine nicht registrierte lokale Prüfroutine.")
    return {
        "id": row["id"], "title": row["title"], "year": row["year"], "date_note": row["date_note"],
        "field": row["field"], "kind": row["kind"], "statement": row["statement"],
        "status": row["status"], "usage": row["usage"], "deployment": row["deployment"],
        "assessment": row["assessment"],
        "sources": [{"title": source["title"], "url": source["url"]} for source in row["sources"]],
        "card_binding": {"file": f"data/{row['book']}.json", "id": row["id"],
                         "sha256": digest({k: v for k, v in row.items() if k != "book"})},
        "check": {"id": key, "state": "available_not_run" if key else "none_linked"},
        "programming_reuse": {
            "status_guidance": STATUS_GUIDANCE[row["status"]],
            "suggested_check": CHECK_GUIDANCE.get(key),
        },
    }


def context_for(question, limit=6):
    """Export a deterministic, source-bound result from the public card catalogue."""
    if not isinstance(question, str) or not question.strip() or len(question) > 2048:
        raise ValueError("Die Frage muss 1 bis 2048 Zeichen enthalten, darunter mindestens ein sichtbares Zeichen.")
    question.encode("utf-8")
    if any((ord(char) < 32 and char not in "\r\n\t") or ord(char) == 127 for char in question):
        raise ValueError("Die Frage enthält ein unzulässiges Steuerzeichen.")
    if type(limit) is not int or not 1 <= limit <= 50:
        raise ValueError("Das Trefferlimit muss eine ganze Zahl zwischen 1 und 50 sein.")
    rows = cards()
    matches = retrieve(rows, question)
    return {
        "schema": SCHEMA, "query": question, "limit": limit,
        "catalogue": {"count": len(rows), "sha256": digest(rows)},
        "retrieval": "catalogue.retrieve", "total": len(matches), "returned": min(len(matches), limit),
        "entries": [context_card(row) for row in matches[:limit]], "components": None,
    }


def receipt(context):
    return {"schema": "halveth.math.context-receipt.v1", "context_sha256": digest(context),
            "catalogue_sha256": context["catalogue"]["sha256"], "total": context["total"],
            "returned": context["returned"],
            "first_card": context["entries"][0]["id"] if context["entries"] else None}


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("frage")
    cli.add_argument("--limit", type=int, default=6)
    cli.add_argument("--receipt", action="store_true", help="kurzen SHA-256-Beleg ausgeben")
    args = cli.parse_args(argv)
    try:
        context = context_for(args.frage, args.limit)
        sys.stdout.buffer.write(canonical(receipt(context) if args.receipt else context) + b"\n")
    except (ValueError, OSError, RecursionError) as err:
        cli.exit(2, f"Kontext konnte nicht erstellt werden: {err}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
