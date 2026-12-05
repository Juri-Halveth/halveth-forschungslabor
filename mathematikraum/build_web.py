"""Build browser data from the public cards and verified offline proof index."""
import hashlib
import json
import re
import sys
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "archiv"
sys.path.insert(0, str(ARCHIVE))
from catalogue import cards
from proof_index import read_db
from verify_books import BOOKS, COMMIT

def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)

def write_script(path, assignment, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(assignment + compact(data) + ";\n", encoding="utf-8", newline="\n")

def source_url(value):
    if not isinstance(value, str) or re.search(r"[\s\\\x00-\x1f\x7f]", value):
        raise ValueError("Ungültige Quellenadresse")
    parts = urlsplit(value)
    if parts.scheme == "https" and parts.hostname and not (parts.username or parts.password):
        return value
    if not re.fullmatch(r"[a-zA-Z0-9_./-]+", value) or any(t in ("", ".", "..") for t in value.split("/")):
        raise ValueError(f"Unerwartete Quellenadresse: {value}")
    if not (ARCHIVE / value).is_file():
        raise ValueError(f"Fehlende Quelle: {value}")
    return "../archiv/" + value

def catalogue_export():
    public = cards()
    export = []
    for row in public:
        export.append(dict(id=row["id"], title=row["title"], claim=row["statement"],
                           status=row["status"], assessment=row["assessment"],
                           assumptions=row.get("assumptions", []), limits=row.get("limits", []),
                           check=row.get("check"), sources=[
                               dict(label=s["title"], url=source_url(s["url"])) for s in row["sources"]]))
    digest = hashlib.sha256(compact(public).encode()).hexdigest()
    snapshot = json.loads((ARCHIVE / "quellmanifest.json").read_text(encoding="utf-8"))["date"]
    write_script(ROOT / "catalog/catalog.js", "globalThis.MATH_CATALOG=", dict(
        schemaVersion=1, snapshotDate=snapshot, catalogueSha256=digest, cards=export))
    return len(export)

def proof_export(db, book):
    """Sweep lexically scoped distinct-variable declarations in source order."""
    floating = {r[0] for r in db.execute("SELECT label FROM entries WHERE book=? AND kind='$f'", (book,))}
    hypotheses = dict(db.execute("SELECT label,statement FROM entries WHERE book=? AND kind IN ('$e','$f')", (book,)))
    declarations = iter(db.execute("""
        SELECT e.start_byte,s.end_byte,e.statement FROM entries e JOIN scopes s
        ON e.book=s.book AND e.scope=s.id WHERE e.book=? AND e.kind='$d' ORDER BY e.start_byte
    """, (book,)))
    pending = next(declarations, None)
    active = []
    shards = [{} for _ in range(16)]
    records = db.execute("""
        SELECT label,statement,mandatory,start_byte,line,end_line FROM entries
        WHERE book=? AND kind='$p' ORDER BY start_byte
    """, (book,))
    for label, statement, mandatory, position, first, last in records:
        while pending and pending[0] < position:
            active.append((pending[1], pending[2].split()))
            pending = next(declarations, None)
        active = [(end, names) for end, names in active if end > position]
        labels = json.loads(mandatory)
        # A floating hypothesis declares exactly one variable. For required $d
        # constraints retain only variables occurring in mandatory hypotheses.
        variables = {hypotheses[h].split()[1] for h in labels if h in floating}
        conditions = [f"{h}: {hypotheses[h]}" for h in labels]
        for _, names in active:
            relevant = [n for n in names if n in variables]
            if len(relevant) > 1:
                conditions.append("$d " + " ".join(relevant))
        source = f"https://github.com/metamath/set.mm/blob/{COMMIT}/{book}.mm#L{first}-L{last}"
        shards[sum(label.encode()) % 16][label] = dict(
            id=book+"/"+label, title=f"{book}.mm · {label}", claim=statement,
            status="bewiesen", assumptions=conditions, limits=["Im Axiomensystem des angegebenen Buches."],
            assessment="Formal geprüfter Metamath-Satz.", sources=[dict(label="Beweis im Original",url=source)])
    for i, shard in enumerate(shards):
        key = f"{book}/{i:x}"
        write_script(ROOT / "beweise" / (key+".js"), f"globalThis.MATH_PROOFS??={{}};globalThis.MATH_PROOFS[{json.dumps(key)}]=", shard)
    labels = sorted(label for shard in shards for label in shard)
    write_script(ROOT / "beweise" / book / "labels.js",
                 f"globalThis.MATH_LABELS??={{}};globalThis.MATH_LABELS[{json.dumps(book)}]=", labels)
    return sum(map(len, shards))

if __name__ == "__main__":
    print(f"{catalogue_export()} Karten")
    with closing(read_db()) as db:
        for b in BOOKS:
            digest, expected = db.execute("SELECT sha,proof_count FROM books WHERE book=?", (b,)).fetchone()
            if digest != BOOKS[b] or proof_export(db, b) != expected:
                raise ValueError("Unstimmiger Buchindex: " + b)
            print(f"{b}: {expected}")
