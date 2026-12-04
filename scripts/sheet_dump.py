#!/usr/bin/env python3
"""Merge saved Sheet readCells results into one rows JSON (list of lists, header first).

Usage: python3 -I scripts/sheet_dump.py OUT.json RESULT_FILE [RESULT_FILE ...]

Each RESULT_FILE is a Claude Docs readCells result saved to disk (large reads are
saved automatically under .../tool-results/). Accepts the raw result object, an object
with a "value" key, or a JSON array of {type, text} blocks wrapping either.
"""
import json
import sys


def load(path):
    text = open(path, encoding="utf-8").read()
    try:
        data = json.loads(text)
    except ValueError:
        data = json.loads(text[text.find("{"):text.rfind("}") + 1])
    if isinstance(data, list) and data and isinstance(data[0], dict) and "text" in data[0]:
        inner = data[0]["text"]
        data = json.loads(inner[inner.find("{"):inner.rfind("}") + 1])
    return data.get("value", data)


def main():
    out, files = sys.argv[1], sys.argv[2:]
    rows, width, revs = {}, 0, set()
    for f in files:
        v = load(f)
        revs.add(v.get("revision"))
        for k, r in v["rows"].items():
            rows[int(k)] = r
            width = max(width, len(r))
    if not rows:
        sys.exit("no rows found")
    last = max(rows)
    table = [(rows.get(i) or []) + [None] * (width - len(rows.get(i) or [])) for i in range(1, last + 1)]
    json.dump(table, open(out, "w", encoding="utf-8"))
    print(f"{len(table)} rows (header + {len(table) - 1}), revisions {sorted(r for r in revs if r is not None)}")
    if len(revs) > 1:
        print("WARNING: reads came from different revisions; someone edited during the read")


if __name__ == "__main__":
    main()
