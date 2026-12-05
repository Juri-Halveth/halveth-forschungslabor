"""Wiedijks 100 Listeneinträge mit dem lokalen Metamath-Bestand vergleichen."""
import argparse
from array import array
from bisect import bisect_left
import hashlib
import json
import re
import sys
from collections import Counter
from contextlib import closing
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from proof_index import TOKENS, read_db
from verify_books import BOOKS, CHECKER, COMMIT, ROOT, VERIFIER_COMMIT, VENDOR


DATA = ROOT / "data" / "klassiker.json"
MARKER = re.compile(r"\b100\s+proof\s*#\s*(\d+)\b", re.I)
ROLES = {
    "listenfassung": "Vom Metamath-Register angeführte Fassung",
    "variante": "Gesonderte Fassung oder Beweisvariante",
    "konkrete_fassung": "Konkrete formale Aussage zum Listentitel",
    "spezialfall": "Spezialfall",
    "teilaussage": "Teilaussage zum Listentitel",
    "hilfslemma": "Hilfslemma",
    "logikvergleich": "Aussage über benötigte logische Voraussetzungen",
    "zusatzhypothese": "Lokaler Beweis unter zusätzlicher Hypothese",
}


def _data():
    dataset = json.loads(DATA.read_text(encoding="utf-8"))
    if dataset["corpus_commit"] != COMMIT:
        raise ValueError("Der Beweisquellstand weicht vom Zuordnungsstand ab.")
    if [r["number"] for r in dataset["theorems"]] != list(range(1, 101)):
        raise ValueError("Die externe Nummerierung 1–100 ist unvollständig.")
    return dataset


def _local(db, number, ref):
    book, label = ref["book"], ref["label"]
    row = db.execute(
        "SELECT kind,line,end_line,statement,mandatory,description,start_byte,end_byte "
        "FROM entries WHERE book=? AND label=?", (book, label)
    ).fetchone()
    if row is None or row["kind"] != "$p":
        raise ValueError(f"{book}:{label} fehlt als geprüfter Beweissatz im Index.")
    if ref["role"] not in ROLES or not (ref["register"] or ref["marker"]):
        raise ValueError(f"{book}:{label} hat eine unbelegte Zuordnung.")
    marked = number in {int(x) for x in MARKER.findall(row["description"])}
    if marked != ref["marker"]:
        raise ValueError(f"{book}:{label} weicht vom nummerierten Quellkommentar ab.")
    return row


def summary():
    rows = _data()["theorems"]
    refs = [ref for row in rows for ref in row["labels"]]
    bound = sum(bool(r["labels"]) for r in rows)
    return {
        "titles": len(rows), "with_local_mapping": bound,
        "external_only_in_register": len(rows) - bound, "local_labels": len(refs),
        "metamath_register_links": sum(r["register"] for r in refs),
        "numbered_source_comments": sum(r["marker"] for r in refs),
        "roles": dict(sorted(Counter(r["role"] for r in refs).items())),
    }


def entry(number):
    if type(number) is not int or not 1 <= number <= 100:
        raise ValueError("Die Listennummer muss zwischen 1 und 100 liegen.")
    data = _data()
    card = dict(data["theorems"][number - 1])
    card["checked"] = data["checked"]
    card["wiedijk"] = f"{data['sources']['wiedijk']['url']}#{number}"
    card["metamath"] = f"{data['sources']['metamath']['url']}#{number}"
    card["status"] = "LOKALE_ZUORDNUNG" if card["labels"] else "EXTERN_VERZEICHNET"
    labels = []
    with closing(read_db()) as db:
        for ref in card["labels"]:
            r = _local(db, number, ref)
            book = ref["book"]
            labels.append(dict(ref, line=r["line"], end_line=r["end_line"],
                               statement=r["statement"], hypotheses=json.loads(r["mandatory"]),
                               role_description=ROLES[ref["role"]],
                               source_url=(f"https://github.com/metamath/set.mm/blob/{COMMIT}/"
                                           f"{book}.mm#L{r['line']}-L{r['end_line']}")))
    card["labels"] = labels
    return card


class RegisterHTML(HTMLParser):
    """Die drei Quellen verwenden verschiedene HTML-Elemente für ihre Listennummern."""
    def __init__(self, source):
        super().__init__()
        self.source = source
        self.items = {}
        self.current = None

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        expected, prop = {"wiedijk": ("li", "id"), "metamath": ("a", "name"),
                          "lean": ("h5", "id")}[self.source]
        number = props.get(prop, "") or ""
        if tag == expected and number.isascii() and number.isdigit():
            self.current = int(number)
            if self.current in self.items:
                raise ValueError(f"{self.source}: doppelte Nummer {number}.")
            self.items[self.current] = []
        href = props.get("href")
        if tag != "a" or self.current is None or not href:
            return
        if self.source == "wiedijk" and href.startswith("https://leanprover-community.github.io/100.html#"):
            self.items[self.current].append(href)
        if self.source == "metamath":
            url = urlsplit(urljoin("https://us.metamath.org/", href))
            found = re.fullmatch(r"/(mpeuni|ileuni)/([\w.-]+)\.html", url.path)
            if url.hostname == "us.metamath.org" and found:
                self.items[self.current].append(("set" if found[1] == "mpeuni" else "iset", found[2]))

    def handle_endtag(self, tag):
        if self.source == "metamath" and tag == "li":
            self.current = None


def _check_sources(paths, data):
    if len(paths) != 3:
        raise ValueError("Quellenreihenfolge: Wiedijk, Metamath, Lean.")
    for name, file in zip(("wiedijk", "metamath", "lean"), paths):
        raw = Path(file).read_bytes()
        if hashlib.sha256(raw).hexdigest() != data["sources"][name]["sha256"]:
            raise ValueError(f"Die übergebene HTML-Datei entspricht nicht der Quelle {name}.")
        parser = RegisterHTML(name)
        parser.feed(raw.decode("latin-1"))  # Nummern und Beweisadressen im Original sind ASCII.
        parser.close()
        if set(parser.items) != set(range(1, 101)):
            raise ValueError(f"{name}: Zielanker für 1–100 unvollständig.")
        for r in data["theorems"]:
            listed = parser.items[r["number"]]
            if name == "wiedijk" and listed != [r["lean"]]:
                raise ValueError(f"Wiedijk-Verbindung zu Nr. {r['number']} weicht ab.")
            if name == "metamath":
                refs = [(x["book"], x["label"]) for x in r["labels"] if x["register"]]
                if refs != listed:
                    raise ValueError(f"Metamath-Verbindungen zu Nr. {r['number']} weichen ab.")


def check(source_files=()):
    data = _data()
    references = [(r["number"], ref) for r in data["theorems"] for ref in r["labels"]]
    keys = [(ref["book"], ref["label"]) for _, ref in references]
    if len(set(keys)) != len(keys):
        raise ValueError("Doppelte lokale Referenz im Klassikerregister.")
    for r in data["theorems"]:
        if not r["title"].strip() or r["lean"] != f"{data['sources']['lean']['url']}#{r['number']}":
            raise ValueError(f"Unvollständige externe Adresse bei Nr. {r['number']}.")
    if source_files:
        _check_sources(source_files, data)
    with closing(read_db()) as db:
        for book in sorted({b for b, _ in keys}):
            raw = (VENDOR / (book + ".mm")).read_bytes()
            meta = db.execute("SELECT sha,receipt,proof_count FROM books WHERE book=?", (book,)).fetchone()
            receipt = json.loads((ROOT / "evidence" / (book + ".json")).read_text(encoding="utf-8"))
            if meta is None or hashlib.sha256(raw).hexdigest() != meta["sha"] or meta["sha"] != BOOKS[book]:
                raise ValueError(f"{book}: Originalquelle und Index sind nicht gebunden.")
            expected = {
                "book": book, "corpus_commit": COMMIT, "result": "passed", "negative_control": "rejected",
                "source_sha256": BOOKS[book], "checked": meta["proof_count"],
                "verifier_commit": VERIFIER_COMMIT, "verifier_sha256": CHECKER,
            }
            if any(proof.get(k) != v for proof in (receipt, json.loads(meta["receipt"]))
                   for k, v in expected.items()):
                raise ValueError(f"{book}: Prüfbeleg weicht vom geprüften Stand ab.")
            newlines = array("I", (m.start() for m in re.finditer(b"\n", raw)))
            for number, ref in references:
                if ref["book"] != book:
                    continue
                r = _local(db, number, ref)
                lines = (1 + bisect_left(newlines, r["start_byte"]), 1 + bisect_left(newlines, r["end_byte"] - 1))
                if lines != (r["line"], r["end_line"]):
                    raise ValueError(f"{book}:{ref['label']} hat einen abweichenden Zeilenverweis.")
                tokens = (m[0] for m in TOKENS.finditer(raw, r["start_byte"], r["end_byte"])
                          if not m[0].startswith(b"$("))
                if next(tokens, None) != ref["label"].encode() or next(tokens, None) != b"$p":
                    raise ValueError(f"{book}:{ref['label']} hat keinen passenden Quellanfang.")
                statement = []
                for token in tokens:
                    if token == b"$=":
                        break
                    statement.append(token)
                else:
                    raise ValueError(f"Die Beweisanweisung für {book}:{ref['label']} fehlt.")
                if b" ".join(statement).decode() != r["statement"] or raw[r["end_byte"]-2:r["end_byte"]] != b"$.":
                    raise ValueError(f"Die Formel oder ihr Abschluss weicht bei {book}:{ref['label']} ab.")
    return dict(summary(), originals_checked=sorted({b for b, _ in keys}), html_snapshots_checked=len(source_files))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, epilog=(
        "Ohne Nummer erscheinen alle Titel. Die Nummer stammt aus Wiedijks "
        "Register. Die Auswahl ist endlich. Externe Formalisierungen sind als Quellen verlinkt."))
    group = p.add_mutually_exclusive_group()
    group.add_argument("nummer", type=int, nargs="?")
    group.add_argument("--check", action="store_true", help="Originalbytes, Formeln und lokale Prüfbelege abgleichen")
    p.add_argument("--quellen", nargs=3, metavar=("WIEDIJK", "METAMATH", "LEAN"),
                   help="Bei --check zusätzlich HTML-Hashes, alle Zielanker und jede Registerverknüpfung prüfen")
    p.add_argument("--json", action="store_true", help="Maschinenlesbarer Export der gewählten Ansicht")
    args = p.parse_args(argv)
    if args.quellen and not args.check:
        p.error("--quellen ist ein Zusatz zu --check.")
    try:
        if args.check:
            result = check(args.quellen or ())
        elif args.nummer is not None:
            result = entry(args.nummer)
        else:
            result = {"summary": summary(), "theorems": [
                {"number": r["number"], "title": r["title"], "local_count": len(r["labels"])}
                for r in _data()["theorems"]]}
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    if args.json or args.check:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.nummer is None:
        stats = result["summary"]
        print(f"{stats['titles']} Titel · {stats['with_local_mapping']} mit lokaler Zuordnung · "
              f"{stats['external_only_in_register']} mit externem Nachweis im Register")
        for r in result["theorems"]:
            local = f"{r['local_count']} lokale Labels" if r["local_count"] else "extern"
            print(f"{r['number']:3}  {r['title']}  [{local}]")
    else:
        print(f"{result['number']}. {result['title']}   {result['status']}")
        if "scope" in result:
            print(result["scope"])
        print(f"Wiedijk   {result['wiedijk']}\nLean      {result['lean']}\nMetamath  {result['metamath']}")
        for ref in result["labels"]:
            print(f"\n{ref['book']}:{ref['label']}   {ref['role_description']}")
            print(f"  {ref['statement']}\n  {ref['source_url']}")
            print(f"  Beweis und Hypothesen öffnen: python proof_index.py show {ref['book']} {ref['label']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
