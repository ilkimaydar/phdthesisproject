#!/usr/bin/env python3
"""Print pool records FIRST..LAST (1-based) for coding: catalog fields plus the original abstract when present.
Usage: python exp/P2_map/show.py FIRST LAST
Local files only (exp/P2_map/pool.tsv, work/MAP/abstracts.jsonl); no network.
"""
import csv
import json
import pathlib
import sys
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) not in (3,):
        print(__doc__)
        return 2
    with open(ROOT / "exp" / "P2_map" / "pool.tsv", encoding="utf-8", newline="") as fh:
        pool = list(csv.DictReader(fh, delimiter="\t"))
    if sys.argv[1] == "--ids":
        want = [s.strip() for s in sys.argv[2].split(",") if s.strip()]
        pos = {r["paper_id"]: n for n, r in enumerate(pool, 1)}
        for pid in want:
            if pid not in pos:
                print("UNKNOWN", pid)
                continue
            sys.argv = [sys.argv[0], str(pos[pid]), str(pos[pid])]
            main()
        return 0
    first, last = int(sys.argv[1]), int(sys.argv[2])
    abstracts = {}
    p = ROOT / "work" / "MAP" / "abstracts.jsonl"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                abstracts[d["paper_id"]] = d
    for n in range(first, min(last, len(pool)) + 1):
        r = pool[n - 1]
        a = abstracts.get(r["paper_id"])
        print("=" * 100)
        print(f"[{n}] {r['paper_id']}  year {r['year']}  {r['peer_review']}  catalog role {r['role']}  category: {r['category']}")
        print(f"TITLE: {r['title']}")
        print(f"VENUE: {r['venue']}  | read_level in catalog: {r['read_level']}")
        for k in ("key_idea", "method", "data", "reported_result", "notes"):
            if r[k].strip():
                print(f"{k.upper()}: {r[k].strip()}")
        if a:
            print(f"ORIGINAL ABSTRACT (source {a['source']}):")
            print(textwrap.fill(a["abstract"], 140))
        else:
            print("ORIGINAL ABSTRACT: none available (basis = CATALOG_ONLY)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
