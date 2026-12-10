#!/usr/bin/env python3
"""Validate a threat-coding file (briefs/MAP_THREAT.md). Usage: python exp/P2_map/threat_check.py FILE.jsonl"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ids = set((ROOT / "work" / "MAP" / "defense_ids.txt").read_text(encoding="utf-8").strip().split(","))
    seen, problems = set(), []
    for ln, line in enumerate(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        r = json.loads(line)
        pid = r.get("paper_id")
        seen.add(pid)
        if pid not in ids:
            problems.append("line %d: %s is not a defense id" % (ln, pid))
        if r.get("d_threat") not in ("ATTACK", "LIGHTING", "BOTH", "U"):
            problems.append("line %d %s: d_threat=%r" % (ln, pid, r.get("d_threat")))
        if r.get("d_tested_attack") not in ("Y", "N", "U"):
            problems.append("line %d %s: d_tested_attack=%r" % (ln, pid, r.get("d_tested_attack")))
        if r.get("d_threat") in ("ATTACK", "BOTH") and not (r.get("ev_threat") or "").strip():
            problems.append("line %d %s: ATTACK/BOTH needs ev_threat" % (ln, pid))
        if r.get("d_tested_attack") == "Y" and not (r.get("ev_tested") or "").strip():
            problems.append("line %d %s: d_tested_attack=Y needs ev_tested" % (ln, pid))
        for k in ("ev_threat", "ev_tested"):
            if len((r.get(k) or "").split()) > 12:
                problems.append("line %d %s: %s longer than 12 words" % (ln, pid, k))
        if len((r.get("note") or "").split()) > 25:
            problems.append("line %d %s: note longer than 25 words" % (ln, pid))
    missing = ids - seen
    if missing:
        problems.append("missing ids: %s" % sorted(missing))
    print("records", len(seen), "problems", len(problems))
    for p in problems[:40]:
        print("PROBLEM", p)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
