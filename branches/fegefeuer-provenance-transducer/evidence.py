"""Local review of manually classified evidence. Python 3.11+."""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from fegefeuer_core import identifier, MAX_BYTES, MAX_RECORDS


def utc(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("timestamp requires an offset")
    return stamp.astimezone(timezone.utc)


def review(case):
    if not isinstance(case, dict) or set(case) != {"cutoff", "scope", "records"}:
        raise ValueError("expected cutoff, scope, records")
    cutoff = utc(case["cutoff"])
    scope = identifier(case["scope"])
    rows = case["records"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_RECORDS:
        raise ValueError("invalid record count")
    seen, groups, excluded = set(), {}, {}
    fields = set("id scope claim role origin source event available verdict".split())
    for row in rows:
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError("invalid evidence fields")
        for key in fields - {"event", "available"}:
            identifier(row[key])
        rid = row["id"]
        if rid in seen:
            raise ValueError("duplicate id " + rid)
        seen.add(rid)
        event, available = utc(row["event"]), utc(row["available"])
        if available < event or row["verdict"] not in ("supports", "disputes", "open"):
            raise ValueError("invalid chronology or verdict " + rid)
        if row["scope"] != scope:
            excluded[rid] = "other scope"
        elif available > cutoff:
            excluded[rid] = "after cutoff"
        else:
            groups.setdefault((row["claim"], row["role"]), []).append(row)

    findings = []
    for (claim, role), history in sorted(groups.items()):
        history.sort(key=lambda r: (utc(r["event"]), r["id"]))
        latest = utc(history[-1]["event"])
        current = sorted({r["verdict"] for r in history if utc(r["event"]) == latest})
        origins = {}
        for r in history:
            # Unknown provenance cannot establish an additional origin.
            if r["origin"] != "UNKNOWN":
                origins.setdefault(r["origin"], []).append(r["id"])
        findings.append(dict(claim=claim, role=role, history=history,
                             latest_observations=current, declared_origins=origins,
                             needs_review=len({r["verdict"] for r in history}) > 1
                             or "open" in current or any(r["origin"] == "UNKNOWN" for r in history)))
    return dict(scope=scope, cutoff=cutoff.isoformat(), excluded=excluded, findings=findings)


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate JSON key")
    return dict(pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    try:
        with parser.parse_args().case.open("rb") as stream:
            raw = stream.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("input too large")
        result = review(json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique))
        print(json.dumps(result, indent=2, sort_keys=True))
    except (ValueError, OSError, OverflowError, RecursionError) as error:
        sys.exit(f"Invalid evidence: {error}")
