#!/usr/bin/env python3
"""Compare abstract-level coding with full-text coding of the same defenses (validity probe of paper 1).

Usage: python exp/P2_map/probe_compare.py FINAL_CODING.jsonl PROBE_DIR [--out exp/P2_map/probe_out.json]
PROBE_DIR holds *.jsonl files with one record per probed defense: paper_id and the seven flags d_fa, d_benign, d_lat, d_abst,
d_adapt, d_real, d_code (Y, N or U) with ev_* phrases, coded from the FULL TEXT only. For every flag the script reports, over the
probed papers: full-text Y, how many of those the abstract-level coding also marked Y (recall of the abstract-level coding), how
many abstract-level Y the full text does not confirm, and the Y rate by abstract and by full text on the same papers.
"""
import json
import pathlib
import sys

FLAGS = ["fa", "benign", "lat", "abst", "adapt", "real", "code"]


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    if len(a) < 2:
        print(__doc__)
        return 2
    final = {json.loads(l)["paper_id"]: json.loads(l) for l in pathlib.Path(a[0]).read_text(encoding="utf-8").splitlines() if l.strip()}
    probe = {}
    for f in sorted(pathlib.Path(a[1]).glob("*.jsonl")):
        for l in f.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                probe[r["paper_id"]] = r
    out_path = a[a.index("--out") + 1] if "--out" in a else str(pathlib.Path(__file__).parent / "probe_out.json")
    ids = [i for i in probe if i in final and final[i].get("type") == "DEFENSE"]
    res = {"probed": len(ids), "flags": {}}
    print("probed defenses:", len(ids))
    for f in FLAGS:
        ft = [i for i in ids if probe[i].get("d_" + f) == "Y"]
        ab = [i for i in ids if final[i].get("d_" + f) == "Y"]
        both = [i for i in ft if final[i].get("d_" + f) == "Y"]
        extra_abs = [i for i in ab if probe[i].get("d_" + f) != "Y"]
        res["flags"][f] = {"fulltext_Y": len(ft), "abstract_Y": len(ab), "both_Y": len(both), "abstract_recall_of_fulltext_Y": round(len(both) / len(ft), 3) if ft else None,
                           "abstract_Y_not_confirmed_by_fulltext": len(extra_abs), "fulltext_only_ids": sorted(set(ft) - set(both)), "unconfirmed_abstract_ids": sorted(extra_abs)}
        print("%-7s fulltext Y %2d | abstract Y %2d | both %2d | recall %s | abstract-only %d" % (
            f, len(ft), len(ab), len(both), res["flags"][f]["abstract_recall_of_fulltext_Y"], len(extra_abs)))
    pathlib.Path(out_path).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
