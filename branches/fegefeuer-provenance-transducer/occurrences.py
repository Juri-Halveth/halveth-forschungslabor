"""One case, two layers. Only payload bytes are deduplicated.

IDs refer to occurrences. Two source labels never prove independence.
"""
from collections import defaultdict
import base64
import json
from evidence import review, utc
from fegefeuer_core import digest, pack, MAX_RECORDS


def _order(ids, edges):
    """Topological order for derivations only. Disputes can be mutual."""
    pending = {key: set() for key in ids}
    for child, parent, kind in edges:
        if kind == "derived_from":
            pending[child].add(parent)
    order = []
    while pending:
        ready = {k for k, deps in pending.items() if not deps}
        if not ready:
            raise ValueError("cyclic provenance")
        order.extend(sorted(ready))
        pending = {k: v - ready for k, v in pending.items() if k not in ready}
    return order


def _annotate(findings, order, edges):
    """Only use visible relations. Keep declarations separate from traced roots."""
    if not edges:
        return
    origins = {r["id"]: r["origin"] for f in findings for r in f["history"]}
    parents, disputes = defaultdict(set), defaultdict(set)
    involved = set()
    for child, parent, kind in edges:
        if kind == "derived_from":
            parents[child].add(parent)
            involved.update((child, parent))
        elif kind == "disputes":
            for rid in (child, parent):
                disputes[rid].add((child, parent))
    roots, labels = {}, {}
    for rid in order:
        if rid not in involved:
            continue
        deps = parents[rid]
        roots[rid] = set().union(*(roots[p] for p in deps)) if deps else {rid}
        labels[rid] = {origins[rid]}.union(*(labels[p] for p in deps))
    for f in findings:
        ids = {r["id"] for r in f["history"]}
        contested = sorted(set().union(*(disputes[i] for i in ids)))
        traced = sorted(ids & involved)
        if not (contested or traced):
            continue
        conflicts = [i for i in traced if len(labels[i] - {"UNKNOWN"}) > 1]
        unknown = [i for i in traced if "UNKNOWN" in labels[i]]
        f["relation_review"] = {
            "disputes": [list(pair) for pair in contested],
            "roots": {i: sorted(roots[i]) for i in traced},
            "origin_conflicts": conflicts,
            "unknown_origins": unknown,
        }
        f["needs_review"] |= bool(contested or conflicts or unknown)


def ledger(case, payloads, edges=()):
    """Validate all records. Exclude out-of-scope/future data from the view."""
    result = review(case)
    rows = {r["id"]: r for r in case["records"]}
    if rows.keys() != payloads.keys() or len(edges) > MAX_RECORDS:
        raise ValueError("one payload per id, bounded relations")
    references, storage = {}, {}
    for rid, data in payloads.items():
        key = digest(data)
        if storage.setdefault(key, data) != data:
            raise ValueError("different bytes under one digest")
        references[rid] = key
    links = set()
    for child, parent, kind in edges:
        if child not in rows or parent not in rows or child == parent:
            raise ValueError("invalid occurrence reference")
        if kind not in {"derived_from", "disputes", "supports"}:
            raise ValueError("invalid relation")
        if kind == "derived_from" and utc(rows[child]["available"]) < utc(rows[parent]["available"]):
            raise ValueError("derivation predates availability")
        links.add((child, parent, kind))
    order = _order(rows, links)
    ids = sorted(rows.keys() - result["excluded"].keys())
    visible = [list(x) for x in sorted(links) if x[0] in ids and x[1] in ids]
    _annotate(result["findings"], order, visible)
    groups = defaultdict(list)
    occurrences = []
    for rid in ids:
        groups[references[rid]].append(rid)
        occurrences.append(dict(rows[rid], blob=references[rid]))
    # Exercise a complete byte round trip. Never put payload contents in the report.
    wire = pack([occurrences, visible,
                 {k: base64.b64encode(storage[k]).decode("ascii") for k in groups}])
    restored, restored_links, encoded = json.loads(wire)
    hydrated = {k: base64.b64decode(value, validate=True) for k, value in encoded.items()}
    if hydrated.keys() != groups.keys() or any(digest(v) != k for k, v in hydrated.items()):
        raise ValueError("round trip changed blob table")
    for row in restored:
        key = row.pop("blob")
        if hydrated[key] != payloads[row["id"]]:
            raise ValueError("round trip changed payload")
    after = review(dict(case, records=restored))["findings"] if restored else []
    _annotate(after, _order(ids, restored_links), restored_links)
    if (restored_links != visible or pack(after) != pack(result["findings"])
            or restored != [rows[i] for i in ids]):
        raise ValueError("round trip changed observations or decisions")
    total = sum(len(payloads[r]) for r in ids)
    unique = sum(len(storage[k]) for k in groups)
    return {
        "schema": "halveth.occurrence.v1",
        "scope": result["scope"], "cutoff": result["cutoff"],
        "occurrences": occurrences,
        "blobs": {k: {"size": len(storage[k]), "ids": v} for k, v in groups.items()},
        "relations": visible,
        "excluded": result["excluded"], "findings": result["findings"],
        "shared_origin": sorted({r["origin"] for r in occurrences if r["origin"] != "UNKNOWN"
                                 and sum(x["origin"] == r["origin"] for x in occurrences) > 1}),
        "metrics": {"raw_bytes": total, "unique_bytes": unique,
                    "payload_saving": None if total == 0 else (total - unique) / total,
                    "lost_ids": len(ids) - len({r["id"] for r in occurrences}),
                    "decision_changes": int(after != result["findings"])},
    }
