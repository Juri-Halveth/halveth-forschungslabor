"""Kleiner Offline-Lesestand aus drei mathematischen arXiv-Atom-Abfragen."""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener


ROOT = Path(__file__).resolve().parent
SNAPSHOT = ROOT / "data" / "neuzugaenge.json"
CATEGORIES = ("math.NT", "math.CO", "math.FA")
LIMIT = 4
MAX_BYTES = 256 * 1024
STATUS = "Eingereichter Preprint / Beweisstatus ungeprüft"
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"
IDENTIFIER = re.compile(r"([0-9]{2}(?:0[1-9]|1[012])\.[0-9]{4,5})v([1-9][0-9]*)")
DOC = "https://info.arxiv.org/help/api/user-manual.html"


def query_url(category):
    if category not in CATEGORIES:
        raise ValueError(f"Unbekannter Feed {category!r}.")
    return "https://export.arxiv.org/api/query?" + urlencode({
        "search_query": "cat:" + category, "start": 0, "max_results": LIMIT,
        "sortBy": "submittedDate", "sortOrder": "descending",
    })


def instant(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError(f"Zeitangabe ohne Zeitzone {value!r}.")
    return result.astimezone(timezone.utc)


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def checksum(obj):
    data = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def decode_feed(raw, category):
    if len(raw) > MAX_BYTES or b"<!DOCTYPE" in raw.upper():
        raise ValueError("Die Antwort überschreitet das unterstützte Atom-Format.")
    root = ET.fromstring(raw)
    if root.tag != ATOM + "feed":
        raise ValueError("arXiv hat kein Atom-Dokument geliefert.")
    items = []
    for item in root.findall(ATOM + "entry"):
        uri = item.findtext(ATOM + "id", "")
        found = re.fullmatch(r"https?://arxiv\.org/abs/(.+)", uri)
        if not found or not IDENTIFIER.fullmatch(found[1]):
            raise ValueError(f"Ungültige Artikelkennung im Feed {category}.")
        primary = item.find(ARXIV + "primary_category")
        row = {
            "id": found[1],
            "title": " ".join(item.findtext(ATOM + "title", "").split()),
            "submitted": item.findtext(ATOM + "published"),
            "version_submitted": item.findtext(ATOM + "updated"),
            "primary_category": primary.get("term") if primary is not None else None,
            "categories": sorted({tag.attrib["term"] for tag in item.findall(ATOM + "category")}),
            "source": "https://arxiv.org/abs/" + found[1],
        }
        if not row["title"] or row["primary_category"] not in row["categories"] or category not in row["categories"]:
            raise ValueError(f"Fehlende Titel- oder Kategorieangabe für {row['id']}.")
        if instant(row["submitted"]) > instant(row["version_submitted"]):
            raise ValueError(f"Widersprüchliche Artikeldaten für {row['id']}.")
        items.append(row)
    if not 1 <= len(items) <= LIMIT:
        raise ValueError(f"{category} lieferte {len(items)} Einträge, erwartet sind 1 bis {LIMIT}.")
    return items


def validate(snapshot):
    data = snapshot["snapshot"]
    if checksum(data) != snapshot["snapshot_sha256"]:
        raise ValueError("Die Prüfsumme des Metadatenstands weicht ab.")
    if data["schema"] != 1 or data["status"] != STATUS or data["api_documentation"] != DOC:
        raise ValueError("Ungültiges Schema oder abweichende Beweisstufe.")
    feeds = data["feeds"]
    if [f["category"] for f in feeds] != list(CATEGORIES):
        raise ValueError("Der Stand enthält nicht alle vereinbarten Fachabfragen.")
    items = {r["id"]: r for r in data["entries"]}
    if len(items) != len(data["entries"]):
        raise ValueError("Eine Artikelversion ist doppelt eingetragen.")
    all_refs = set()
    captured = instant(data["captured"])
    for f in feeds:
        refs = f["entries"]
        when = instant(f["retrieved"])
        if (f["url"] != query_url(f["category"]) or when > captured
                or not re.fullmatch(r"[a-f0-9]{64}", f["atom_sha256"])
                or not 1 <= f["atom_bytes"] <= MAX_BYTES or not 1 <= len(refs) <= LIMIT
                or len(set(refs)) != len(refs)):
            raise ValueError(f"Ungültiger Quellbeleg für {f['category']}.")
        for key in refs:
            row = items.get(key)
            if not row or f["category"] not in row["categories"]:
                raise ValueError(f"Fehlende Artikelverbindung zu {key}.")
            published = instant(row["submitted"])
            updated = instant(row["version_submitted"])
            if (not IDENTIFIER.fullmatch(key) or not published <= updated <= when
                    or not row["title"].strip() or row["primary_category"] not in row["categories"]
                    or row["source"] != "https://arxiv.org/abs/" + key):
                raise ValueError(f"Widersprüchliche Artikelmetadaten für {key}.")
            all_refs.add(key)
    if all_refs != set(items):
        raise ValueError("Der Stand enthält Artikel ohne zugehörigen Quellbeleg.")
    return data


def current(path=SNAPSHOT):
    """Liest und prüft ausschließlich den lokalen Stand."""
    snapshot = json.loads(Path(path).read_text(encoding="utf-8"))
    validate(snapshot)
    return snapshot


class DirectFeed(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Nur die drei festen HTTPS-Endpunkte werden abgefragt.


@contextmanager
def update_lock():
    # Betriebssystem gibt die Sperre auch nach einem abgebrochenen Prozess frei.
    name = Path(tempfile.gettempdir()) / "halveth-arxiv-metadata.lock"
    with name.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise ValueError("Eine arXiv-Aktualisierung läuft bereits.") from exc
        else:
            import fcntl
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise ValueError("Eine arXiv-Aktualisierung läuft bereits.") from exc
        yield


def refresh(path=SNAPSHOT):
    path = Path(path)
    opener = build_opener(DirectFeed)
    with update_lock():
        combined = {}
        feeds = []
        for category in CATEGORIES:
            if feeds:
                time.sleep(3.2)
            url = query_url(category)
            request = Request(url, headers={"User-Agent": "HALVETH-Math-Room/1.0 (metadata reader)",
                                             "Accept": "application/atom+xml"})
            with opener.open(request, timeout=20) as response:
                raw = response.read(MAX_BYTES + 1)
            retrieved = stamp()
            rows = decode_feed(raw, category)
            for row in rows:
                if combined.setdefault(row["id"], row) != row:
                    raise ValueError(f"Zwei Feeds widersprechen sich für {row['id']}.")
            feeds.append({"category": category, "url": url, "retrieved": retrieved,
                          "atom_sha256": hashlib.sha256(raw).hexdigest(), "atom_bytes": len(raw),
                          "entries": [r["id"] for r in rows]})
        ordered = sorted(combined.values(), key=lambda r: (instant(r["submitted"]), r["id"]), reverse=True)
        data = {"schema": 1, "captured": stamp(), "status": STATUS, "api_documentation": DOC,
                "feeds": feeds, "entries": ordered}
        out = {"snapshot_sha256": checksum(data), "snapshot": data}
        validate(out)
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False,
                                         prefix=".arxiv-", suffix=".tmp") as tmp:
            dest = Path(tmp.name)
            try:
                json.dump(out, tmp, ensure_ascii=False, indent=2)
                tmp.write("\n")
                tmp.flush()
                os.fsync(tmp.fileno())
            except BaseException:
                tmp.close()
                dest.unlink(missing_ok=True)
                raise
        try:
            os.replace(dest, path)
        finally:
            dest.unlink(missing_ok=True)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, epilog=(
        "Je vier der nach Ersteinreichung jüngsten gelieferten Metadatentreffer für math.NT, math.CO und math.FA, "
        "einschließlich Querverweisen. Die Abfragen können zeitversetzt indiziert sein."))
    modes = p.add_mutually_exclusive_group()
    modes.add_argument("--aktualisieren", action="store_true", help="Drei feste arXiv-Abfragen ausführen und den letzten Lesestand ersetzen")
    modes.add_argument("--check", action="store_true", help="Prüfsumme, Quelle, Umfang und Zeitfelder offline prüfen")
    p.add_argument("--json", action="store_true", help="Strukturierte Ausgabe")
    args = p.parse_args(argv)
    try:
        result = refresh() if args.aktualisieren else current()
    except (OSError, ValueError, ET.ParseError, KeyError, TypeError) as exc:
        p.error(str(exc))
    data = result["snapshot"]
    if args.check:
        result = {"checked": True, "captured": data["captured"], "feeds": len(data["feeds"]),
                  "entries": len(data["entries"]), "snapshot_sha256": result["snapshot_sha256"]}
    if args.json or args.check:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return
    print(f"{len(data['entries'])} Artikelversionen · Erfasst {data['captured']}\n{STATUS}")
    print(f"Je höchstens {LIMIT} Treffer aus {', '.join(CATEGORIES)}, einschließlich Querverweisen.")
    for row in data["entries"]:
        print(f"\n{row['submitted'][:10]}  {row['id']}  {row['primary_category']}\n  {row['title']}\n  {row['source']}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
