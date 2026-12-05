"""Erfahrungen mit nachgerechneten Lehrkarten im eigenen Lernjournal wiederfinden."""
import hashlib
import json
import os
import platform
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

from catalogue import ROOT, check, retrieve
from wissen_api import CHECK_GUIDANCE, canonical


def _db():
    return Path(os.environ.get("HALVETH_MATH_JOURNAL", str(ROOT/"personal"/"lernen.sqlite")))


def binding(card):
    files = ["catalogue.py", "lernstand.py", "math_checks.py", "wissen_api.py"]
    if card.get("check") == "frageplan":
        files += ["erste_frage.py", "pruefe_erste_frage.py", "data/frageplan-tabelle.json"]
    return {"karte": hashlib.sha256(canonical(card)).hexdigest(),
            "code": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}}


def apply(card):
    key = card.get("check")
    if not key:
        raise ValueError("Für diese Aussage ist keine lokale Rechenprobe hinterlegt.")
    before = binding(card)
    test = check(card)
    if before != binding(card):
        raise ValueError("Der gebundene Code wurde während der Prüfung geändert. Erneut aufrufen.")
    result = {"zeit": datetime.now(timezone.utc).isoformat(), "karte": card["id"],
              "behauptung": card["statement"], "beweisstand": card["status"],
              "vorgang": "lokale_nachrechnung", "ergebnis": test, "bindung": before,
              "python": platform.python_version(), "programmierbezug": CHECK_GUIDANCE.get(key)}
    db = _db()
    db.parent.mkdir(exist_ok=True, parents=True)
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("CREATE TABLE IF NOT EXISTS work (nr INTEGER PRIMARY KEY, card TEXT, record TEXT)")
        conn.execute("INSERT INTO work(card,record) VALUES(?,?)", (card["id"],canonical(result).decode()))
    return result


def experience(rows, query="", limit=10):
    if not 1<=limit<=100:
        raise ValueError("Limit muss zwischen 1 und 100 liegen.")
    db = _db()
    if not db.is_file():
        return []
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as conn:
        if not conn.execute("SELECT 1 FROM sqlite_schema WHERE name='work' AND type='table'").fetchone():
            return []
        latest = {key: json.loads(raw) for key, raw in conn.execute(
            "SELECT card,record FROM work WHERE nr IN (SELECT MAX(nr) FROM work GROUP BY card) ORDER BY nr DESC")}
    known = {r["id"]:r for r in rows}
    practiced = [known[key] for key in latest if key in known]
    chosen = retrieve(practiced, query) if query.strip() else practiced
    result=[]
    for r in chosen[:limit]:
        record=latest[r["id"]]
        result.append(dict(record, versionsgleich=(binding(r)==record["bindung"])))
    return result
