"""One case, two layers. Only payload bytes are deduplicated.

IDs refer to occurrences. Two source labels never prove independence.
"""
from collections import defaultdict
from evidence import review, utc
from fegefeuer_core import digest, pack, MAX_RECORDS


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
    # Topological check for provenance only. Disputes can be mutual.
    pending = {key: set() for key in rows}
    for child, parent, kind in links:
        if kind == "derived_from":
            pending[child].add(parent)
    while pending:
        ready = {k for k, deps in pending.items() if not deps}
        if not ready:
            raise ValueError("cyclic provenance")
        pending = {k: v - ready for k, v in pending.items() if k not in ready}
    ids = sorted(rows.keys() - result["excluded"].keys())
    groups = defaultdict(list)
    occurrences = []
    for rid in ids:
        groups[references[rid]].append(rid)
        occurrences.append(dict(rows[rid], blob=references[rid]))
    # Rehydrate before evaluating the decisions again.
    restored = [{k: v for k, v in row.items() if k != "blob"} for row in occurrences]
    after = review(dict(case, records=restored))["findings"] if restored else []
    changed = [rid for rid in ids if storage[references[rid]] != payloads[rid]]
    if changed or pack(after) != pack(result["findings"]) or restored != [rows[i] for i in ids]:
        raise ValueError("round trip changed observations or decisions")
    total = sum(len(payloads[r]) for r in ids)
    unique = sum(len(storage[k]) for k in groups)
    return {
        "schema": "halveth.occurrence.v1",
        "scope": result["scope"], "cutoff": result["cutoff"],
        "occurrences": occurrences,
        "blobs": {k: {"size": len(storage[k]), "ids": v} for k, v in groups.items()},
        "relations": [list(x) for x in sorted(links) if x[0] in ids and x[1] in ids],
        "excluded": result["excluded"], "findings": result["findings"],
        "shared_origin": sorted({r["origin"] for r in occurrences if r["origin"] != "UNKNOWN"
                                 and sum(x["origin"] == r["origin"] for x in occurrences) > 1}),
        "metrics": {"raw_bytes": total, "unique_bytes": unique,
                    "payload_saving": None if total == 0 else (total - unique) / total,
                    "lost_ids": len(ids) - len({r["id"] for r in occurrences}),
                    "decision_changes": int(after != result["findings"])},
    }
