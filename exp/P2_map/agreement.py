#!/usr/bin/env python3
"""Agreement between the two independent coders and the adjudication worklist.

Usage: python exp/P2_map/agreement.py C1.jsonl C2.jsonl [--write-items OUT.jsonl] [--json OUT.json]
Prints percent agreement and Cohen's kappa per field (on the records where both coders have a value for the field) and
writes the adjudication items: every record where the include decision differs, and for records both coders include,
every record with at least one differing codebook field (free-text fields ignored).
"""
import csv
import json
import pathlib
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
FIELDS = ["include", "type", "mechanism", "medium", "task", "a_phys", "a_motion", "a_stealth", "a_commercial", "d_family",
          "d_fa", "d_benign", "d_lat", "d_abst", "d_adapt", "d_real", "d_code", "b_effect", "b_data"]
EVID = {"d_fa": "ev_fa", "d_benign": "ev_benign", "d_lat": "ev_lat", "d_abst": "ev_abst", "d_adapt": "ev_adapt", "d_real": "ev_real", "d_code": "ev_code"}


def load(p):
    d = {}
    for line in pathlib.Path(p).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            d[r["paper_id"]] = r
    return d


def kappa(pairs):
    n = len(pairs)
    if n == 0:
        return None, None, 0
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum((ca[c] / n) * (cb[c] / n) for c in set(ca) | set(cb))
    k = 1.0 if pe == 1 else (po - pe) / (1 - pe)
    return po, k, n


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__)
        return 2
    c1, c2 = load(a[0]), load(a[1])
    ids = [i for i in c1 if i in c2]
    out_items = a[a.index("--write-items") + 1] if "--write-items" in a else None
    out_json = a[a.index("--json") + 1] if "--json" in a else None
    with open(ROOT / "exp" / "P2_map" / "pool.tsv", encoding="utf-8", newline="") as fh:
        pos = {r["paper_id"]: n for n, r in enumerate(csv.DictReader(fh, delimiter="\t"), 1)}
    stats = {}
    print("records coded by both:", len(ids), " only C1:", len(set(c1) - set(c2)), " only C2:", len(set(c2) - set(c1)))
    for f in FIELDS:
        pairs = []
        for i in ids:
            x, y = c1[i].get(f), c2[i].get(f)
            if f != "include" and not (c1[i].get("include") == "Y" and c2[i].get("include") == "Y"):
                continue
            if x is None and y is None:
                continue
            pairs.append((x, y))
        po, k, n = kappa(pairs)
        if n:
            stats[f] = {"n": n, "percent_agreement": round(100 * po, 1), "kappa": round(k, 3)}
            print("%-14s n=%3d  agreement %5.1f%%  kappa %.3f" % (f, n, 100 * po, k))
    # binary Y versus not-Y for flags
    for f in [x for x in FIELDS if x.startswith("d_") and x != "d_family"]:
        pairs = []
        for i in ids:
            if c1[i].get("type") == "DEFENSE" and c2[i].get("type") == "DEFENSE":
                pairs.append((c1[i].get(f) == "Y", c2[i].get(f) == "Y"))
        po, k, n = kappa(pairs)
        if n:
            stats[f + "_Y_vs_notY"] = {"n": n, "percent_agreement": round(100 * po, 1), "kappa": round(k, 3)}
            print("%-14s n=%3d  agreement %5.1f%%  kappa %.3f   (Y versus not Y)" % (f + "*", n, 100 * po, k))
    items = []
    for i in ids:
        r1, r2 = c1[i], c2[i]
        if r1["include"] != r2["include"]:
            items.append({"paper_id": i, "position": pos[i], "reason": "include differs", "fields": ["include"], "c1": r1, "c2": r2})
            continue
        if r1["include"] == "Y":
            diff = [f for f in FIELDS[1:] if r1.get(f) != r2.get(f)]
            if diff:
                items.append({"paper_id": i, "position": pos[i], "reason": "fields differ", "fields": diff, "c1": r1, "c2": r2})
    inc_dis = sum(1 for x in items if x["reason"] == "include differs")
    both_inc = sum(1 for i in ids if c1[i]["include"] == "Y" and c2[i]["include"] == "Y")
    print("both include:", both_inc, " include disagreements:", inc_dis, " records with field disagreements:", len(items) - inc_dis, " adjudication items:", len(items))
    if out_items:
        with open(out_items, "w", encoding="utf-8", newline="\n") as fh:
            for it in items:
                fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        print("items written to", out_items)
    if out_json:
        with open(out_json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"records_both": len(ids), "both_include": both_inc, "include_disagreements": inc_dis, "items": len(items), "fields": stats}, fh, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
