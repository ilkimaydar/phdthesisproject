#!/usr/bin/env python3
"""Build the screening pool for the mapping study (paper A): catalog rows that may concern light and cameras.

Reads catalog/P2_*_catalog.csv (every label), merges duplicate records (same DOI, arXiv id or normalised title),
keeps a row when it comes from the three light-attack harvests (LIT_OPT, LIT_OPT2, LIT_OPT3) or when a light keyword
score on title, key idea, method and category is at least 2. Writes exp/P2_map/pool.tsv (UTF-8, tab separated).
No network access. Usage: python exp/P2_map/build_candidates.py
"""
import csv
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "exp", "P2_map", "pool.tsv")
KW = re.compile(
    r"\b(laser|infrared|near-infrared|nir|flicker\w*|flare|glare|projector\w*|projection|projected|illuminat\w*|exposure|hdr|"
    r"rolling[- ]shutter|reflect\w*|retroreflect\w*|shadow\w*|leds?|headlights?|lens|optical|photon\w*|light|lighting|lights|"
    r"sunlight|strobe|pulsed|ghost\w*|brightness|dazzl\w*|blinding|low-light|night)\b", re.I)
HARVESTS = {"LIT_OPT", "LIT_OPT2", "LIT_OPT3"}
FIELDS = ["paper_id", "aliases", "labels", "title", "first_author", "venue", "year", "doi", "arxiv_id", "role", "category",
          "peer_review", "read_level", "relevance", "verification_status", "key_idea", "method", "data", "reported_result",
          "relation_to_project", "notes", "score"]


def norm_title(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def main():
    rows = {}
    labels = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "catalog", "P2_*_catalog.csv"))):
        lab = os.path.basename(f)[3:-12]
        with open(f, encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                rows.setdefault(r["paper_id"], r)
                labels.setdefault(r["paper_id"], set()).add(lab)
    groups = {}
    for pid, r in rows.items():
        key = None
        if r["doi"].strip():
            key = "doi:" + r["doi"].strip().lower()
        elif r["arxiv_id"].strip():
            key = "arxiv:" + re.sub(r"v\d+$", "", r["arxiv_id"].strip().lower())
        else:
            key = "title:" + norm_title(r["title"])
        groups.setdefault(key, []).append(pid)
    # second pass: merge groups that share an arXiv id or title with another group
    by_title = {}
    merged = {}
    for key, pids in groups.items():
        t = norm_title(rows[pids[0]]["title"])
        by_title.setdefault(t, []).append(key)
    for t, keys in by_title.items():
        allp = [p for k in keys for p in groups[k]]
        merged[tuple(sorted(set(allp)))] = t
    out = []
    for pids in merged:
        pids = sorted(pids, key=lambda s: int(re.sub(r"\D", "", s) or 0))
        base = rows[pids[0]]
        labs = sorted(set(l for p in pids for l in labels[p]))
        text = " ".join(base[k] for k in ("title", "key_idea", "method", "category"))
        score = len(KW.findall(text))
        in_harvest = bool(set(labs) & HARVESTS)
        if in_harvest or score >= 2:
            rec = {k: base.get(k, "") for k in FIELDS if k in base}
            rec["aliases"] = ";".join(pids[1:])
            rec["labels"] = ";".join(labs)
            rec["score"] = str(score)
            out.append(rec)
    out.sort(key=lambda r: int(re.sub(r"\D", "", r["paper_id"]) or 0))
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        for r in out:
            for k in FIELDS:
                r[k] = (r.get(k) or "").replace("\t", " ").replace("\r", " ").replace("\n", " ")
            w.writerow(r)
    n_arx = sum(1 for r in out if r["arxiv_id"].strip())
    n_doi = sum(1 for r in out if r["doi"].strip())
    print("catalog rows", len(rows), "merged records", len(merged), "pool", len(out), "with arXiv id", n_arx, "with DOI", n_doi)
    print("from harvests", sum(1 for r in out if set(r["labels"].split(";")) & HARVESTS))


if __name__ == "__main__":
    sys.exit(main())
