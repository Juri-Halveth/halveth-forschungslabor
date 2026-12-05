"""Offline-Suche in den geprüften Metamath-Büchern. Alle Bytebereiche sind [Start, Ende)."""
import argparse
import bisect
import hashlib
import itertools
import json
import os
import re
import sqlite3
import tempfile
from array import array
from contextlib import closing
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from verify_books import BOOKS, CHECKER, COMMIT, ROOT, VERIFIER_COMMIT, VENDOR, digest

DATABASE = ROOT / "lokaler-aufbau" / "proofs.sqlite"
TOKENS = re.compile(rb"\$\((?=\s).*?\$\)(?=\s|$)|\S+", re.S)
CONTRIBUTION = re.compile(r"\(Contributed by\b[^()]{0,800}?,\s*(\d{1,2})-([A-Za-z]{3})-(\d{4})\.?\s*\)", re.I)
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()

SCHEMA = """
CREATE TABLE books (book TEXT PRIMARY KEY, sha TEXT NOT NULL, receipt TEXT NOT NULL,
                    proof_count INTEGER NOT NULL);
CREATE TABLE scopes (book TEXT NOT NULL, id INTEGER NOT NULL, end_byte INTEGER NOT NULL,
                     PRIMARY KEY(book,id)) WITHOUT ROWID;
CREATE TABLE entries (
    book TEXT NOT NULL, label TEXT NOT NULL, kind TEXT NOT NULL,
    line INTEGER NOT NULL, end_line INTEGER NOT NULL,
    start_byte INTEGER NOT NULL, end_byte INTEGER NOT NULL, scope INTEGER NOT NULL,
    statement TEXT NOT NULL, description TEXT NOT NULL, date TEXT,
    dependencies TEXT NOT NULL, mandatory TEXT NOT NULL, PRIMARY KEY(book,label)
) WITHOUT ROWID;
CREATE INDEX entry_context ON entries(book,kind,start_byte);
CREATE INDEX entry_time ON entries(kind,date,book,label);
"""


def contribution(comment):
    match = CONTRIBUTION.search(comment)
    if not match:
        return None
    day, month, year = match.groups()
    try:
        return date(int(year), MONTHS.index(month.lower()) + 1, int(day)).isoformat()
    except ValueError:
        return None


def used_labels(steps, hypotheses):
    """Direct proof steps, in first-use order. Z entries reuse previous subproofs."""
    if not steps:
        raise ValueError("Leerer Beweis")
    if steps[0] != b"(":
        return list(dict.fromkeys(steps))
    closing_paren = steps.index(b")")
    labels = hypotheses + steps[1:closing_paren]
    used = {}
    high = saved = 0
    for block in steps[closing_paren + 1:]:
        for ch in block:
            if 65 <= ch <= 84:
                i = high * 20 + ch - 65
                high = 0
                if i < len(labels):
                    used[labels[i]] = None
                elif i >= len(labels) + saved:
                    raise ValueError("Beweisreferenz außerhalb der Tabelle")
            elif 85 <= ch <= 89:
                high = high * 5 + ch - 84
            elif ch == 90 and high == 0:
                saved += 1
            else:
                raise ValueError("Ungültiges komprimiertes Beweiszeichen")
    if high:
        raise ValueError("Unvollständige Referenz")
    return list(used)


def labels_json(labels):
    return json.dumps([v.decode("utf-8") for v in labels], separators=(",", ":"), ensure_ascii=False)


@dataclass
class Frame:
    id: int
    floating: list = field(default_factory=list)
    essential: list = field(default_factory=list)


def index_book(db, book):
    source = VENDOR / (book + ".mm")
    raw = source.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    fresh = ROOT / "lokaler-aufbau" / "pruefungen" / (book + ".json")
    bound = fresh if fresh.exists() else ROOT / "evidence" / (book + ".json")
    receipt_raw = bound.read_text(encoding="utf-8")
    receipt = json.loads(receipt_raw)
    expected = dict(book=book, source_sha256=BOOKS[book], verifier_sha256=CHECKER,
                    corpus_commit=COMMIT, verifier_commit=VERIFIER_COMMIT,
                    negative_control="rejected", result="passed")
    if sha != BOOKS[book] or any(receipt.get(k) != v for k, v in expected.items()):
        raise ValueError(f"{book}: Stand und Prüfbeleg stimmen nicht überein")
    line_breaks = array("I", (m.start() for m in re.finditer(b"\n", raw)))
    scopes = [Frame(0)]
    scopes_done = []
    scope_count = 0
    proof_count = 0
    rows = []
    comment = ""
    label = None
    matches = iter(TOKENS.finditer(raw))
    for match in matches:
        tok = match[0]
        if tok.startswith(b"$("):
            comment = " ".join(tok[2:-2].decode("utf-8").split())
            continue
        if not tok.startswith(b"$"):
            if label is not None:
                raise ValueError(f"{book}: zwei Labels hintereinander")
            label, start = tok, match.start()
            continue
        if tok == b"${":
            scope_count += 1
            scopes.append(Frame(scope_count))
        elif tok == b"$}":
            scopes_done.append((book, scopes.pop().id, match.start()))
        elif tok in (b"$c", b"$v", b"$d", b"$e", b"$f", b"$a", b"$p"):
            if tok in (b"$c", b"$v", b"$d"):
                label, start = None, match.start()
            elif label is None:
                raise ValueError(f"{book}: Label fehlt bei {match.start()}")
            content = []
            for end in matches:
                if end[0] == b"$.":
                    break
                if not end[0].startswith(b"$("):
                    content.append(end[0])
            else:
                raise ValueError(f"{book}: fehlendes Satzende")
            dependencies = []
            mandatory = []
            if tok == b"$e":
                scopes[-1].essential.append((label, content))
            elif tok == b"$f":
                scopes[-1].floating.append((label, content[1]))
            elif tok in (b"$p", b"$a"):
                if tok == b"$p":
                    eq = content.index(b"$=")
                    content, proof = content[:eq], content[eq+1:]
                    proof_count += 1
                essentials = [hyp for scope in scopes for hyp in scope.essential]
                names = set(content)
                for _, formula in essentials:
                    names.update(formula)
                mandatory = [name for scope in scopes for name, var in scope.floating if var in names]
                mandatory.extend(name for name, _ in essentials)
                if tok == b"$p":
                    dependencies = used_labels(proof, mandatory)
            if tok not in (b"$c", b"$v"):
                label_text = label.decode() if label else f"@d:{start}"
                rows.append((book, label_text, tok.decode(), bisect.bisect_left(line_breaks, start) + 1,
                             bisect.bisect_left(line_breaks, end.start()) + 1, start, end.end(),
                             scopes[-1].id, b" ".join(content).decode(), comment, contribution(comment),
                             labels_json(dependencies), labels_json(mandatory)))
            if len(rows) >= 500:
                db.executemany("INSERT INTO entries VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
                rows.clear()
        else:
            raise ValueError(f"{book}: unerwartete Direktive {tok!r}")
        label = None
        comment = ""
    if label is not None or len(scopes) != 1 or proof_count != receipt["checked"]:
        raise ValueError(f"{book}: Zahl der $p-Sätze oder Blockgrenzen weichen vom Beleg ab")
    db.executemany("INSERT INTO entries VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", rows)
    scopes_done.append((book, 0, len(raw)))
    db.executemany("INSERT INTO scopes VALUES (?,?,?)", scopes_done)
    db.execute("INSERT INTO books VALUES (?,?,?,?)", (book, sha, receipt_raw, proof_count))


def build():
    if digest(VENDOR / "verifier-mmverify.py") != CHECKER:
        raise ValueError("Prüferstand stimmt nicht mit dem Beleg überein")
    DATABASE.parent.mkdir(exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=".proofs-", suffix=".sqlite", dir=DATABASE.parent)
    os.close(fd)
    try:
        with closing(sqlite3.connect(name)) as db:
            db.executescript(SCHEMA)
            for book in BOOKS:
                index_book(db, book)
            db.commit()
            if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
                raise ValueError("SQLite-Integritätsprüfung fehlgeschlagen")
        os.replace(name, DATABASE)
    finally:
        Path(name).unlink(missing_ok=True)


def read_db():
    if not DATABASE.exists():
        raise ValueError("Für die Beweissuche im Archivordner einmal python paket.py einrichten ausführen.")
    db = sqlite3.connect(DATABASE.resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def stats():
    with closing(read_db()) as db:
        return dict(db.execute("SELECT book, proof_count FROM books ORDER BY book"))


def as_dict(row):
    item = dict(row)
    item["dependencies"] = json.loads(item["dependencies"])
    item["mandatory_hypotheses"] = json.loads(item.pop("mandatory"))
    item["source_url"] = (f"https://github.com/metamath/set.mm/blob/{COMMIT}/"
                          f"{item['book']}.mm#L{item['line']}-L{item['end_line']}")
    item["source_sha256"] = BOOKS[item["book"]]
    return item


def search(query, limit=15, offset=0):
    """Literal substring in book, label, formula, or description. Only proven $p rows."""
    if not isinstance(query, str) or not isinstance(limit, int) or not isinstance(offset, int):
        raise TypeError("Suchtext und ganzzahlige Seitengröße/Position erforderlich")
    if not 0 <= limit <= 1000 or offset < 0:
        raise ValueError("Seitengröße 0–1000 und Position ≥0 erforderlich")
    with closing(read_db()) as db:
        rows = db.execute("""
            SELECT * FROM entries WHERE kind='$p' AND (?='' OR book=? OR
            instr(lower(label),lower(?))>0 OR instr(lower(description),lower(?))>0 OR
            instr(statement,?)>0) ORDER BY (label=?) DESC, date IS NULL, date,book,label
            LIMIT ? OFFSET ?
        """, (query, query, query, query, query, query, limit, offset))
        return [as_dict(row) for row in rows]


def show(book, label):
    """Open one label, including dependencies of type $a/$e/$f and active $d constraints."""
    if book not in BOOKS:
        return None
    with closing(read_db()) as db:
        row = db.execute("SELECT * FROM entries WHERE book=? AND label=?", (book,label)).fetchone()
        if row is None:
            return None
        item = as_dict(row)
        item["verifier_receipt"] = json.loads(db.execute(
            "SELECT receipt FROM books WHERE book=?", (book,)).fetchone()[0])
        context = db.execute("""
            SELECT e.kind,e.label,e.statement,e.line FROM entries e JOIN scopes s
            ON s.book=e.book AND s.id=e.scope
            WHERE e.book=? AND e.kind IN ('$d','$f','$e') AND e.start_byte<? AND s.end_byte>?
            ORDER BY e.start_byte
        """, (book,item["start_byte"],item["start_byte"]))
        item["active_context"] = [dict(record) for record in context]
    path = VENDOR / (book + ".mm")
    # Hash and extract from the same immutable bytes before presenting an original source slice.
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != item["source_sha256"]:
        raise ValueError(f"{book}: Originalquelle seit dem Indexbau verändert")
    item["source_text"] = raw[item["start_byte"]:item["end_byte"]].decode("utf-8")
    mandatory = set(item["mandatory_hypotheses"])
    variables = {h["statement"].split()[1] for h in item["active_context"]
                 if h["kind"] == "$f" and h["label"] in mandatory}
    pairs = {tuple(sorted(pair)) for h in item["active_context"] if h["kind"] == "$d"
             for pair in itertools.combinations((v for v in h["statement"].split() if v in variables),2)}
    item["distinct_pairs"] = sorted(pairs)
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("build")
    commands.add_parser("stats")
    lookup = commands.add_parser("search")
    lookup.add_argument("query")
    lookup.add_argument("--limit", type=int, default=15)
    lookup.add_argument("--offset", type=int, default=0)
    detail = commands.add_parser("show")
    detail.add_argument("book", choices=BOOKS)
    detail.add_argument("label")
    args = parser.parse_args()
    if args.action == "build":
        build()
    if args.action in ("stats", "build"):
        result = stats()
    elif args.action == "search":
        result = search(args.query, args.limit, args.offset)
    else:
        result = show(args.book, args.label)
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
