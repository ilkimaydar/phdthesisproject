#!/usr/bin/env python3
"""Merge the two coders and the adjudicator into the final coding table of the mapping study.

Usage: python exp/P2_map/merge_final.py C1.jsonl C2.jsonl ADJ_DIR OUT_PREFIX
Final record of a paper = the adjudicator's record when one exists, else the (identical) coder records. Fails when the coders
differ on a codebook field and no adjudicated record exists. Writes OUT_PREFIX.jsonl and OUT_PREFIX.tsv (the public table: ids,
title, year, venue, identifiers, codes, evidence phrases).
"""
import csv
import glob
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from agreement import FIELDS  # noqa: E402


def load(p):
    return {json.loads(l)["paper_id"]: json.loads(l) for l in pathlib.Path(p).read_text(encoding="utf-8").splitlines() if l.strip()}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) != 5:
        print(__doc__)
        return 2
    c1, c2 = load(sys.argv[1]), load(sys.argv[2])
    adj = {}
    for f in sorted(glob.glob(os.path.join(sys.argv[3], "*.jsonl"))):
        adj.update(load(f))
    with open(ROOT / "exp" / "P2_map" / "pool.tsv", encoding="utf-8", newline="") as fh:
        pool = list(csv.DictReader(fh, delimiter="\t"))
    final, errors, n_adj = {}, [], 0
    for r in pool:
        pid = r["paper_id"]
        if pid in adj:
            final[pid] = adj[pid]
            n_adj += 1
            continue
        a, b = c1[pid], c2[pid]
        diff = [f for f in FIELDS if a.get(f) != b.get(f)]
        if diff:
            errors.append((pid, diff))
        final[pid] = a
    if errors:
        for e in errors:
            print("UNADJUDICATED", e)
        return 1
    prefix = sys.argv[4]
    with open(prefix + ".jsonl", "w", encoding="utf-8", newline="\n") as fh:
        for r in pool:
            fh.write(json.dumps(final[r["paper_id"]], ensure_ascii=False) + "\n")
    cols = ["paper_id", "title", "first_author", "year", "venue", "peer_review", "doi", "arxiv_id", "include", "exclude_reason", "type", "secondary_type",
            "mechanism", "medium", "task", "a_phys", "a_motion", "a_stealth", "a_commercial", "d_family", "d_fa", "d_benign", "d_lat", "d_abst", "d_adapt",
            "d_real", "d_code", "ev_fa", "ev_benign", "ev_lat", "ev_abst", "ev_adapt", "ev_real", "ev_code", "b_effect", "b_data", "basis", "confidence"]
    with open(prefix + ".tsv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(cols)
        for r in pool:
            f = final[r["paper_id"]]
            row = []
            for c in cols:
                v = r.get(c) if c in ("title", "first_author", "year", "venue", "peer_review", "doi", "arxiv_id") or c == "paper_id" else f.get(c)
                row.append("" if v is None else str(v).replace("\t", " ").replace("\n", " "))
            w.writerow(row)
    print("final records", len(final), "adjudicated", n_adj, "written", prefix + ".jsonl/.tsv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
