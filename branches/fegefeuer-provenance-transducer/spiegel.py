"""Spiegel 0.3. Statische schwache Komponente einer gefilterten Relation."""

import json
from collections import deque
from dataclasses import asdict, dataclass
from hashlib import sha256
from types import MappingProxyType

from fegefeuer_core import identifier


@dataclass(frozen=True)
class Edge:
    a: str
    b: str
    origin: str
    kind: str = "context"
    scope: str = "M1"
    since: int = 0
    until: int | None = None
    available: int = 0


def tick(x):
    if type(x) != int or x < 0:
        raise ValueError("Zeitindex")
    return x


@dataclass(frozen=True)
class Index:
    digest: str
    forward: object
    reverse: object
    records: tuple
    excluded: tuple


def prepare(nodes, edges, *, at=0, cutoff=0, scope="M1", kind="context"):
    """Gültigkeit [since,until), Quellenstand available <= cutoff. Zeit in Modellschritten."""
    tick(at)
    tick(cutoff)
    identifier(scope)
    identifier(kind)
    if type(nodes) not in (tuple, list) or not 1 <= len(nodes) <= 10000:
        raise ValueError("Knoten")
    if type(edges) not in (tuple, list) or len(edges) > 50000:
        raise ValueError("Kanten")
    f = {identifier(x): [] for x in nodes}
    if len(f) != len(nodes):
        raise ValueError("Doppelte ID")
    r = {x: [] for x in nodes}
    excluded = []
    for i, e in enumerate(edges):
        if type(e) != Edge:
            raise ValueError("Kantentyp")
        for value in (e.a, e.b, e.kind, e.scope, e.origin):
            identifier(value)
        if e.a not in f or e.b not in f:
            raise ValueError("Offener Endpunkt")
        tick(e.since)
        tick(e.available)
        if e.until is not None and tick(e.until) <= e.since:
            raise ValueError("Intervall")
        reasons = []
        if e.scope != scope:
            reasons.append("SCOPE")
        if e.kind != kind:
            reasons.append("KIND")
        if e.available > cutoff:
            reasons.append("NOT_YET_AVAILABLE")
        if at < e.since or (e.until is not None and at >= e.until):
            reasons.append("OUT_OF_TIME")
        if reasons:
            excluded.append((i, tuple(reasons)))
            continue
        f[e.a].append(e.b)
        r[e.b].append(e.a)
    payload = ["0.3", nodes, [asdict(e) for e in edges], at, cutoff, scope, kind]
    digest = sha256(json.dumps(payload, separators=(",", ":")).encode()).hexdigest()

    def freeze(d):
        return MappingProxyType({k: tuple(v) for k, v in d.items()})

    return Index(digest, freeze(f), freeze(r), tuple(edges), tuple(excluded))


class Search:
    """Ein Schritt prüft maximal page gerichtete Einträge eines Knotens, beide Richtungen zusammen."""

    def __init__(self, index, seed, page=25):
        if identifier(seed) not in index.forward:
            raise ValueError("Start")
        if type(page) != int or not 1 <= page <= 25:
            raise ValueError("Seitengröße")
        self._index = index
        self._page = page
        self._seen = {seed}
        self._todo = deque([(seed, 0)])
        self._steps = 0
        self._read = 0

    def advance(self, budget=20):
        if type(budget) != int or budget < 1:
            raise ValueError("Budget")
        idx = self._index
        for _ in range(budget):
            if not self._todo:
                break
            x, pos = self._todo.popleft()
            a, b = idx.forward[x], idx.reverse[x]
            size = len(a) + len(b)
            end = min(size, pos + self._page)
            for j in range(pos, end):
                y = a[j] if j < len(a) else b[j - len(a)]
                if y not in self._seen:
                    self._seen.add(y)
                    self._todo.append((y, 0))
            if end < size:
                self._todo.append((x, end))
            self._read += end - pos
            self._steps += 1
        return dict(
            state="FINITE_SNAPSHOT" if self._todo else "CLOSED_FILTERED_MODEL",
            nodes=sorted(self._seen),
            pending=list(self._todo),
            steps=self._steps,
            entries_read=self._read,
            model=idx.digest,
            page=self._page,
        )


def grant():
    # Synthetisches Beispiel. Originale, Kopien und Behauptungen bleiben getrennt.
    nodes = ["M1", "SDK", "v1", "v2", "copy", "review", "paid", "org", "other"]
    edges = [
        Edge("M1", "SDK", "application"),
        Edge("SDK", "v1", "delivery", until=5),
        Edge("SDK", "v2", "revision", since=5, available=7),
        Edge("v1", "copy", "delivery"),
        Edge("v1", "review", "evaluation", available=4),
        Edge("M1", "paid", "assertion", kind="payment_claim"),
        Edge("org", "M1", "directory", kind="organisation"),
        Edge("SDK", "other", "application", scope="M2"),
    ]
    return nodes, edges


if __name__ == "__main__":
    for t, c in [(4, 4), (5, 5), (5, 7)]:
        idx = prepare(*grant(), at=t, cutoff=c)
        print(t, c, Search(idx, "M1").advance(), idx.excluded)
