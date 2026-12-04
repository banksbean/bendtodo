#!/usr/bin/env python3
"""Print the IDs already handled per source, for pasting into in-page pull scripts.

Usage: python3 -I scripts/known_ids.py rows.json [skipped.json]

rows.json: the Unfiltered tab (sheet_dump.py output). skipped.json: the Skipped IDs tab
(Source, ID, Title, Date, Reason, Skipped on), same format. Output: one line per source,
"key=id1,id2,...". A listing whose ID is on its line is either in the Sheet already or was
skipped by an earlier run, so the pull script should not return it.
"""
import json
import re
import sys

PATTERNS = {
    "sw": r"bendsource\.com/.*[?&]oid=(\d+)",
    "eb": r"eventbrite\.com/e/[^?#\s]*?(\d{9,})",
    "dpl": r"libnet\.info/event/(\d+)",
    "tixr": r"tixr\.com/.*/events/[^?#\s]*?-(\d{5,})",
    "tower": r"towertheatre\.org/event/([^/?#\s]+)",
}
SKIP_SOURCE = {
    "Source Weekly calendar": "sw", "Eventbrite": "eb", "Deschutes Public Library": "dpl",
    "Volcanic Theatre Pub (TIXR)": "tixr", "Tower Theatre": "tower",
}


def text(v):
    if isinstance(v, dict):
        return str(v.get("value") or v.get("markdown") or "")
    return "" if v is None else str(v)


def main():
    known = {k: set() for k in PATTERNS}
    rows = json.load(open(sys.argv[1], encoding="utf-8"))
    for r in rows[1:]:
        link = text(r[10]) if len(r) > 10 else ""
        for k, p in PATTERNS.items():
            m = re.search(p, link)
            if m:
                known[k].add(m.group(1))
    if len(sys.argv) > 2:
        for r in json.load(open(sys.argv[2], encoding="utf-8"))[1:]:
            k = SKIP_SOURCE.get(text(r[0]))
            if k and r[1] is not None:
                v = r[1]
                known[k].add(str(int(v)) if isinstance(v, (int, float)) else text(v).strip())
    for k in PATTERNS:
        print(f"{k}=" + ",".join(sorted(known[k])))


if __name__ == "__main__":
    main()
