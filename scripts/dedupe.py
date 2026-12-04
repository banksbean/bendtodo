#!/usr/bin/env python3
"""Check candidate events against the Sheet for duplicates and possible moves.

Usage: python3 -I scripts/dedupe.py rows.json candidates.tsv

candidates.tsv: one event per line, tab-separated: date (YYYY-MM-DD), title, when, price, link,
then optional venue. Prints one line per candidate, starting with:
  NEW          not in the Sheet
  DUP-link     same link as row N (tracking parameters, http/https and www ignored)
  DUP-date     same date and mostly the same title words as row N
  MAYBE-moved  same performer/title words as row N on another date (check: other date of a
               series, or a real move per runbook step 2b)
Title matching is word overlap, so read every DUP-date and MAYBE line before trusting it:
generic words ("holiday market", "first friday") can match different events.
"""
import json
import re
import sys

STOP = set("the at a an and with w presents tour of room domino midtown ballroom annex in for "
           "live night feat featuring on to by".split())
TRACK = re.compile(r"^(utm_|aff=|ref=|fbclid|_gl=|_eboga|sessionid|mc_)")


def text(v):
    if isinstance(v, dict):
        return str(v.get("date") or v.get("value") or v.get("markdown") or "")
    return "" if v is None else str(v)


def norm_link(u):
    u = text(u).strip().lower()
    u = re.sub(r"^https?://(www\.)?", "", u)
    u = re.sub(r"#.*$", "", u)
    if "?" in u:
        base, q = u.split("?", 1)
        q = "&".join(p for p in q.split("&") if p and not TRACK.match(p))
        u = base + ("?" + q if q else "")
    return u.rstrip("/")


def words(t):
    t = text(t).lower().replace("w/", "with")
    return {w for w in re.findall(r"[a-z0-9]+", t) if w not in STOP and len(w) > 1}


def main():
    rows = json.load(open(sys.argv[1], encoding="utf-8"))
    by_link, by_date, all_rows = {}, {}, []
    for i, r in enumerate(rows[1:], start=2):
        by_link.setdefault(norm_link(r[10]), i)
        by_date.setdefault(text(r[0]), []).append(i)
        all_rows.append((i, r))
    for line in open(sys.argv[2], encoding="utf-8"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 5 or not p[0].strip():
            continue
        date, title, link = p[0].strip(), p[1], p[4]
        out = "NEW"
        nl = norm_link(link)
        if nl and nl in by_link:
            out = f"DUP-link row {by_link[nl]}"
        else:
            t = words(title)
            for i in by_date.get(date, []):
                u = words(rows[i - 1][1])
                if t and u and len(t & u) / min(len(t), len(u)) >= 0.5:
                    out = f"DUP-date row {i} ({text(rows[i - 1][1])[:50]})"
                    break
            if out == "NEW":
                for i, r in all_rows:
                    u = words(r[1])
                    if t and u and len(t & u) >= 2 and len(t & u) / min(len(t), len(u)) >= 0.75:
                        out = f"MAYBE-moved row {i} {text(r[0])} ({text(r[1])[:50]})"
                        break
        print(f"{out} | {date} {title[:60]}")


if __name__ == "__main__":
    main()
