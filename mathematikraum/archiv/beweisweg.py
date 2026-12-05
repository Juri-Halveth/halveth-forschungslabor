"""Kürzeste belegte Labelpfade und tatsächlich benutzte Grundannahmen eines formalen Beweises."""
from collections import Counter, deque
from contextlib import closing
import json

from proof_index import BOOKS, COMMIT, read_db


def walk(book, start, target=None):
    if book not in BOOKS:
        raise ValueError(f"Unbekanntes Beweisbuch {book}")
    with closing(read_db()) as db:
        nodes = {r["label"]: (r["kind"],r["line"],r["dependencies"])
                 for r in db.execute("SELECT label,kind,line,dependencies FROM entries WHERE book=?",(book,))}
    if start not in nodes or nodes[start][0]!="$p":
        raise ValueError("Ein bewiesenes Startlabel ($p) angeben.")
    if target is not None and target not in nodes:
        raise ValueError("Ziellabel gehört nicht zu diesem Buch.")
    parents = {start:None}
    todo = deque([start])
    kinds = Counter()
    primitives = []
    while todo:
        key = todo.popleft()
        kind,line,raw = nodes[key]
        kinds[kind] += 1
        if target is not None and key==target:
            break
        if kind=="$a":
            primitives.append(key)
        if kind=="$p":
            for step in json.loads(raw):
                if step not in parents:
                    parents[step]=key
                    todo.append(step)
    def location(label):
        kind,line,_ = nodes[label]
        return {"label":label,"art":kind,"zeile":line,
                "quelle":f"https://github.com/metamath/set.mm/blob/{COMMIT}/{book}.mm#L{line}"}
    if target is None:
        return {"buch":book,"start":start,"sha256":BOOKS[book],"erreichte_knoten":dict(kinds),
                "grundlagen":[location(v) for v in sorted(primitives)],
                "lesart":"$a umfasst logische Axiome, Definitionen und Syntaxregeln dieses Buches. "
                         "$e und $f sind wesentliche Hypothesen und Typangaben. Gezählt wird jedes besuchte Label einmal."}
    path=[]
    if target in parents:
        here=target
        while here is not None:
            path.append(location(here))
            here=parents[here]
    return {"buch":book,"start":start,"ziel":target,"sha256":BOOKS[book],
            "gefunden":bool(path),"pfad":path[::-1],
            "lesart":"Jeder Schritt folgt einem im Beweis verwendeten Label. Bei mehreren kürzesten Pfaden erscheint einer."}
