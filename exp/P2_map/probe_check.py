#!/usr/bin/env python3
"""Check a probe file: required keys, allowed values, evidence phrases of at most 12 words that occur in the paper's full text.
Usage: python exp/P2_map/probe_check.py work/MAP/PROBE/probe_X.jsonl
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
FLAGS = ["fa", "benign", "lat", "abst", "adapt", "real", "code"]


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[\u2018\u2019]", "'", re.sub(r"[\u201c\u201d]", '"', s))).strip().lower()


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    problems, n = [], 0
    for ln, line in enumerate(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        n += 1
        try:
            r = json.loads(line)
        except json.JSONDecodeError as e:
            problems.append("line %d: bad JSON %s" % (ln, e))
            continue
        pid = r.get("paper_id")
        ft = ROOT / "work" / "MAP" / "fulltext" / ("%s.txt" % pid)
        text = norm(ft.read_text(encoding="utf-8")) if ft.exists() else None
        if text is None:
            problems.append("line %d: no full text for %s" % (ln, pid))
        for f in FLAGS:
            v, ev = r.get("d_" + f), (r.get("ev_" + f) or "")
            if v not in ("Y", "N", "U"):
                problems.append("line %d %s: d_%s=%r" % (ln, pid, f, v))
            if v == "Y" and not ev.strip():
                problems.append("line %d %s: d_%s=Y needs ev_%s" % (ln, pid, f, f))
            if v != "Y" and ev.strip():
                problems.append("line %d %s: ev_%s filled but flag is not Y" % (ln, pid, f))
            if len(ev.split()) > 12:
                problems.append("line %d %s: ev_%s longer than 12 words" % (ln, pid, f))
            if ev.strip() and text is not None and norm(ev) not in text:
                problems.append("line %d %s: ev_%s phrase not found in the full text: %r" % (ln, pid, f, ev[:60]))
        if r.get("read") != "FULLTEXT":
            problems.append("line %d %s: read must be FULLTEXT" % (ln, pid))
    print("records", n, "problems", len(problems))
    for p in problems[:50]:
        print("PROBLEM", p)
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
