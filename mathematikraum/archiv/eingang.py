"""Quellengebundene private Arbeitsschubladen. Eigene Entwürfe bleiben als solche erkennbar."""
import argparse
import hashlib
import json
import os
import re
import sqlite3
import unicodedata
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parent
FIELDS={"id","title","year","date_note","field","statement","assumptions","evidence","sources","tags"}


def plain(text):
    return isinstance(text,str) and 0<len(text.strip())<=16384 and all(
        unicodedata.category(c) not in {"Cc","Cf","Cs"} for c in text)


def canonical(path):
    with path.open("rb") as stream:
        raw=stream.read(256001)
    if len(raw)>256000: raise ValueError("Ein Paket darf höchstens 256000 Bytes enthalten.")
    def unique(pairs):
        obj={}
        for key,value in pairs:
            if key in obj: raise ValueError(f"Doppeltes JSON-Feld {key}")
            obj[key]=value
        return obj
    r=json.loads(raw.decode("utf-8-sig"),object_pairs_hook=unique)
    if not isinstance(r,dict) or set(r)!=FIELDS: raise ValueError("Pflichtfelder siehe eingang-beispiel.json")
    if not all(plain(r[k]) for k in ("id","title","date_note","field","statement","assumptions","evidence")):
        raise ValueError("Text fehlt, ist zu lang oder enthält Steuerzeichen.")
    if not re.fullmatch("eigen-[a-z0-9]+(?:-[a-z0-9]+)*",r["id"]): raise ValueError("Kennung eigen-... erforderlich.")
    if type(r["year"]) is not int or not -100000<=r["year"]<=9999: raise ValueError("Zeitanker ungültig.")
    if not isinstance(r["tags"],list) or not all(plain(t) for t in r["tags"]): raise ValueError("Stichworte ungültig.")
    if not isinstance(r["sources"],list) or not r["sources"]: raise ValueError("Quellen fehlen.")
    for src in r["sources"]:
        if not isinstance(src,dict) or set(src)!={"title","url"} or not all(plain(v) for v in src.values()):
            raise ValueError("Jede Quelle benötigt Titel und URL.")
        address=urlparse(src["url"])
        if address.scheme!="https" or not address.hostname or address.username or address.password:
            raise ValueError("Öffentliche HTTPS-Quellenadresse ohne Zugangsdaten erforderlich.")
    return json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(",",":")), hashlib.sha256(raw).hexdigest()


def location():
    return Path(os.environ.get("HALVETH_MATH_EINGANG",str(ROOT/"personal"/"eingang.sqlite")))


def add(path):
    body,raw_hash=canonical(path)
    packet=json.loads(body)
    h=hashlib.sha256(body.encode()).hexdigest()
    db=location()
    db.parent.mkdir(exist_ok=True,parents=True)
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("""CREATE TABLE IF NOT EXISTS versions (
                        seq INTEGER PRIMARY KEY, id TEXT, body TEXT, digest TEXT UNIQUE,
                        input_bytes_sha256 TEXT, recorded TEXT)""")
        con.execute("INSERT OR IGNORE INTO versions(id,body,digest,input_bytes_sha256,recorded) VALUES(?,?,?,?,?)",
                    (packet["id"],body,h,raw_hash,datetime.now(timezone.utc).isoformat()))
        return dict(id=packet["id"],digest=h,revisions=con.execute(
            "SELECT count(*) FROM versions WHERE id=?",(packet["id"],)).fetchone()[0])


def entries(key=None):
    db=location()
    if not db.is_file(): return []
    with closing(sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True)) as con:
        if key:
            rows=con.execute("SELECT body,digest,input_bytes_sha256,recorded FROM versions WHERE id=? ORDER BY seq",(key,))
        else:
            rows=con.execute("""SELECT body,digest,input_bytes_sha256,recorded FROM versions
                                WHERE seq IN (SELECT max(seq) FROM versions GROUP BY id) ORDER BY id""")
        return [dict(json.loads(body),digest=h,input_bytes_sha256=raw,recorded=stamp) for body,h,raw,stamp in rows]


def drawers():
    return [dict(r,book="eingang",status="ungeprueft",kind="entwurf",usage="unbekannt",deployment="unbekannt",
                 assessment=f"Voraussetzungen: {r['assumptions']} · Eigene Belegangabe: {r['evidence']}")
            for r in entries()]


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("aufnehmen").add_argument("datei",type=Path)
    sub.add_parser("liste")
    sub.add_parser("historie").add_argument("id")
    a=p.parse_args()
    result=add(a.datei) if a.action=="aufnehmen" else entries(getattr(a,"id",None))
    print(json.dumps(result,ensure_ascii=True,indent=2))
