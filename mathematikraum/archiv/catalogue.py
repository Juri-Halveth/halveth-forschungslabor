"""Offline subject drawers, source retrieval and personal reading journal."""
import csv
import json
import math
import re
import sqlite3
import unicodedata
from collections import Counter
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
FILES = ("history", "frontier", "labor", "halveth", "breite", "anwendung")
STATUS = ("bewiesen", "offen", "widerlegt", "bedingt", "konstruktiv", "unabhaengig", "ungeprueft")
RELATED = (("collatz","labor-collatz"), ("euler-potenzsummen","euler-powers-fifth"),
           ("kepler-packing","kepler-packung"), ("euclid-gcd","labor-bezout"),
           ("dijkstra-path","labor-paths"), ("yang-hui-binomial","labor-pascal"),
           ("p-vs-np","halveth-frageplan"), ("labor-markov","metropolis"))
STOP = set("an am im in zu die der dem den das des wie kann ich eine einen einem einer ist sind mit und von zur zum für mir sich was welche welcher einem bei oder als wird es hat gibt nach machen".split())
SYNONYMS = {"coding":"programmverifikation algorithmen korrektheit", "security":"invariante codierung zertifikat korrektheit",
            "sicherheit":"invariante codierung korrektheit", "hacking":"invariante korrektheit",
            "bounty":"invariante korrektheit", "sortiert":"suche korrektheit", "fehler":"fehlerkorrektur codierung",
            "kugel":"kugelpackung packung", "primzahl":"primzahlen", "fft":"fourier",
            "wege":"graphentheorie distanz", "biologie":"wahrscheinlichkeit stochastik modellierung",
            "programmierung":"programmverifikation korrektheit invariante",
            "knotenauflosung":"graphentheorie pfad distanz",
            "fehlertoleranz":"codierung fehlerkorrektur"}


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def validate(row):
    for key in ("id","title","date_note","field","statement","assessment"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"Leeres Pflichtfeld {key}")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",row["id"]):
        raise ValueError("ID muss ein Kleinbuchstaben-/Ziffern-Slug sein")
    if type(row.get("year")) is not int:
        raise ValueError("Ganzzahliger Zeitanker erforderlich")
    for key, allowed in {"kind":("satz","vermutung","verfahren","modell","gegenbeispiel"),"status":STATUS,
                         "usage":("belegt","unbekannt","experimentell"),"deployment":("belegt","unbekannt","lokal")}.items():
        if row.get(key) not in allowed:
            raise ValueError(f"{row['id']}: ungültiges Feld {key}")
    if not isinstance(row.get("tags"),list) or not all(isinstance(t,str) for t in row["tags"]):
        raise ValueError("Stichworte müssen eine Textliste bilden")
    if not isinstance(row.get("sources"),list) or not row["sources"]:
        raise ValueError("Quellen fehlen")
    for source in row["sources"]:
        if not source.get("title") or not source.get("url"):
            raise ValueError("Quellenangabe unvollständig")
        url = urlparse(source["url"])
        if url.scheme in ("https","http") and url.netloc:
            continue
        path = (ROOT / source["url"]).resolve()
        if url.scheme or not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Unbekannte Quelle {source['url']}")


def cards():
    rows = []
    for book in FILES:
        for row in read(f"data/{book}.json"):
            validate(row)
            rows.append(dict(row, book=book))
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Kollidierende Paketkennungen")
    return sorted(rows, key=lambda row: (row["year"],row["id"]))


def norm(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(c))


def words(text):
    stems = {
        "binare": "binar", "binaren": "binar", "binaer": "binar", "binaere": "binar",
        "binaeren": "binar", "binarsuche": "einfugesuche", "binaersuche": "einfugesuche",
        "sortierten": "sortiert", "sortierte": "sortiert", "sortierter": "sortiert",
        "liste": "folge", "listen": "folge", "suchschlussel": "suchwert",
    }
    return [stems.get(term, term) for term in re.findall(r"[a-z0-9]+", norm(text))]


def retrieve(rows, question):
    terms = [t for t in words(question) if t not in {norm(w) for w in STOP}]
    if not terms:
        return []
    expansion = {word for t in terms for word in words(SYNONYMS.get(t,""))} - set(terms)
    weights = dict.fromkeys(expansion, 0.45) | dict.fromkeys(terms,1.0)
    docs = []
    for r in rows:
        docs.append([set(words(s)) for s in (r["id"]+" "+r["title"],r["field"]+" "+" ".join(r["tags"]),
                                            r["statement"],r["assessment"],r["status"]+" "+r["usage"])])
    df = Counter(term for doc in docs for term in set.union(*doc))
    found = []
    for r,doc in zip(rows,docs):
        score = sum(weight * math.log1p((len(rows)+1)/(1+df[t])) *
                    sum(mult for bag,mult in zip(doc,(5,3,2,1,1)) if t in bag)
                    for t,weight in weights.items())
        if score:
            found.append((score,r))
    return [r for _,r in sorted(found, key=lambda pair:(-pair[0],pair[1]["id"]))]


def check(row):
    from math_checks import CHECKS
    key = row.get("check")
    if key == "frageplan":
        from fractions import Fraction
        from erste_frage import cost_frontier
        from pruefe_erste_frage import make_oracle, partitions
        source = read("data/frageplan-tabelle.json")
        costs = cost_frontier(tuple(source["labels"]))
        score = min(20 * e + q + r for e, q, r in costs)
        independent = make_oracle(*partitions(source))
        witness = independent((Fraction(5, 7), Fraction(1, 7)))["global"]
        return dict(ok=score == witness[0], result=f"Minimaler Gesamtscore {score}, Partitionskontrolle {witness[0]}.",
                    scope="16 vollständig angegebene Welten, Gewichte (5,1,1), vier binäre Merkmale.")
    if key is None:
        return dict(ok=None,result="Literaturkarte. Eine lokale Nachrechnung ist separat ausgewiesen, sobald vorhanden.",scope=row["statement"])
    return CHECKS[key]()


def subjects(prefix=""):
    with (ROOT/"vendor/MSC_2020.csv").open(encoding="latin-1",newline="") as stream:
        rows = list(csv.DictReader(stream,delimiter="\t"))
    if not prefix:
        return [r for r in rows if re.fullmatch(r"\d{2}-XX",r["code"])]
    return [r for r in rows if r["code"].upper().startswith(prefix.upper()) or norm(prefix) in norm(r["text"])]


def related(row):
    return [b if a==row["id"] else a for a,b in RELATED if row["id"] in (a,b)]


def journal(db, entry=None, note=None):
    db.parent.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, stamp TEXT, card TEXT, note TEXT)")
        if entry:
            con.execute("INSERT INTO notes(stamp,card,note) VALUES(?,?,?)",
                        (datetime.now(timezone.utc).isoformat(timespec="seconds"),entry,note))
        return [dict(zip(("zeit","karte","notiz"),pair)) for pair in con.execute(
            "SELECT stamp,card,note FROM notes ORDER BY id DESC")]
