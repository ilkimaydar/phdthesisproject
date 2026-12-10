#!/usr/bin/env python3
"""Validate the threat file of the third coding pass (audit round A_r1) without revealing which records the final coding calls defenses.

Usage: python exp/P2_map/audit_check.py FILE.jsonl
Checks keys, values, the 12-word limit and the evidence rules of briefs/MAP_THREAT.md, and that every id is in work/AUDIT/A_r1/R/sample_ids.txt.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ids = set((ROOT / "work" / "AUDIT" / "A_r1" / "R" / "sample_ids.txt").read_text(encoding="utf-8").strip().split(","))
    seen, problems = set(), []
    for ln, line in enumerate(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        r = json.loads(line)
        pid = r.get("paper_id")
        if pid in seen:
            problems.append("line %d: duplicate %s" % (ln, pid))
        seen.add(pid)
        if pid not in ids:
            problems.append("line %d: %s is not in the sample" % (ln, pid))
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
    print("records", len(seen), "problems", len(problems))
    for p in problems[:40]:
        print("PROBLEM", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
