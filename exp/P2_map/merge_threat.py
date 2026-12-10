#!/usr/bin/env python3
"""Merge the two threat-coding files (briefs/MAP_THREAT.md) into exp/P2_map/threat_final.jsonl.

Usage: python exp/P2_map/merge_threat.py T1.jsonl T2.jsonl OUT.jsonl
Equal records are copied. Where the coders differ, the coordinator rule applies: d_threat is ATTACK only when the text names a
deliberate attacker or attack (evidence phrase); otherwise U (laser flare or dazzle without an attacker stays U). The adjudicated
ids are listed in the file adjudicated_threat.txt next to OUT.
"""
import json
import pathlib
import sys


def load(p):
    return {json.loads(l)["paper_id"]: json.loads(l) for l in pathlib.Path(p).read_text(encoding="utf-8").splitlines() if l.strip()}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 4:
        print(__doc__)
        return 2
    t1, t2 = load(sys.argv[1]), load(sys.argv[2])
    out, adj = [], []
    for pid in t1:
        a, b = t1[pid], t2[pid]
        if (a["d_threat"], a["d_tested_attack"]) == (b["d_threat"], b["d_tested_attack"]):
            out.append(a)
            continue
        adj.append(pid)
        r = dict(b if b["d_threat"] == "U" or a["d_threat"] == "U" else a)
        r["d_threat"] = "U" if "U" in (a["d_threat"], b["d_threat"]) else r["d_threat"]
        r["d_tested_attack"] = "U" if "U" in (a["d_tested_attack"], b["d_tested_attack"]) else r["d_tested_attack"]
        if r["d_threat"] == "U":
            r["ev_threat"], r["ev_tested"] = "", ""
        r["note"] = "coordinator rule: no deliberate attacker named, so U"
        out.append(r)
    path = pathlib.Path(sys.argv[3])
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in out) + "\n", encoding="utf-8")
    (path.parent / "adjudicated_threat.txt").write_text(",".join(adj) + "\n", encoding="utf-8")
    print("records", len(out), "adjudicated", adj)
    return 0


if __name__ == "__main__":
    sys.exit(main())
