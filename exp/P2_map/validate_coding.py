#!/usr/bin/env python3
"""Validate coding files against exp/P2_map/CODEBOOK.md and merge batch files.

Usage:
  python exp/P2_map/validate_coding.py FILE_OR_DIR [FILE_OR_DIR ...]      validate; print problems and counts
  python exp/P2_map/validate_coding.py --merge DIR OUT.jsonl              validate, then merge DIR/*.jsonl (later lines win)
Exit code 0 when no problem is found.
"""
import csv
import glob
import json
import os
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
KEYS = ["paper_id", "include", "exclude_reason", "type", "secondary_type", "mechanism", "medium", "task", "a_phys", "a_motion",
        "a_stealth", "a_commercial", "d_family", "d_fa", "d_benign", "d_lat", "d_abst", "d_adapt", "d_real", "d_code", "ev_fa",
        "ev_benign", "ev_lat", "ev_abst", "ev_adapt", "ev_real", "ev_code", "b_effect", "b_data", "basis", "confidence", "note"]
ENUM = {
    "include": {"Y", "N"},
    "exclude_reason": {"NO_LIGHT_MEDIUM", "NO_CAMERA", "NO_PERCEPTION", "OTHER", "", None},
    "type": {"ATTACK", "DEFENSE", "BENIGN", "RESOURCE", "SURVEY", None},
    "secondary_type": {"ATTACK", "DEFENSE", "BENIGN", "RESOURCE", "", None},
    "mechanism": {"PROJECTED", "LASER_SPOT", "FLICKER_RS", "FLARE_EXPOSURE", "REFLECTION", "INFRARED", "SHADOW_NATURAL",
                  "CAMERA_OPTICS", "MULTI", "OTHER_LIGHT", None},
    "medium": {"PHYSICAL", "SIMULATED", "BOTH", "NA", None},
    "task": {"CLASSIFICATION", "DETECTION", "SEG_LANE", "TRACKING_FLOW", "PIPELINE", "OTHER", "NA", None},
    "a_phys": {"Y", "N", "U", None}, "a_motion": {"Y", "N", "U", None}, "a_stealth": {"Y", "N", "U", None},
    "a_commercial": {"Y", "N", "U", None},
    "d_family": {"DETECTOR", "RESTORATION", "OPTICAL_HW", "TRAINING", "CONSISTENCY", "MONITOR", "OTHER", None},
    "d_fa": {"Y", "N", "U", None}, "d_benign": {"Y", "N", "U", None}, "d_lat": {"Y", "N", "U", None},
    "d_abst": {"Y", "N", "U", None}, "d_adapt": {"Y", "N", "U", None}, "d_real": {"Y", "N", "U", None}, "d_code": {"Y", "N", "U", None},
    "b_effect": {"FLICKER_PWM", "FLARE_GLARE", "EXPOSURE_HDR", "LOW_LIGHT_NIGHT", "SHADOW", "HEADLIGHT_EMERGENCY", "OTHER", None},
    "b_data": {"REAL", "SYNTHETIC", "BOTH", "NA", None},
    "basis": {"ABSTRACT", "CATALOG_ONLY", None},
    "confidence": {"H", "M", "L", None},
}
FLAGS = ["fa", "benign", "lat", "abst", "adapt", "real", "code"]


def pool_ids():
    with open(ROOT / "exp" / "P2_map" / "pool.tsv", encoding="utf-8", newline="") as fh:
        return [r["paper_id"] for r in csv.DictReader(fh, delimiter="\t")]


def check(rec, line_ref, ids):
    problems = []
    for k in KEYS:
        if k not in rec:
            problems.append(f"{line_ref}: missing key {k}")
    for k in rec:
        if k not in KEYS:
            problems.append(f"{line_ref}: unknown key {k}")
    for k, allowed in ENUM.items():
        if k in rec and rec[k] not in allowed:
            problems.append(f"{line_ref}: {k}={rec[k]!r} not allowed")
    if rec.get("paper_id") not in ids:
        problems.append(f"{line_ref}: paper_id {rec.get('paper_id')!r} not in the pool")
    if rec.get("include") == "N" and not rec.get("exclude_reason"):
        problems.append(f"{line_ref}: include N needs exclude_reason")
    if rec.get("include") == "Y":
        t = rec.get("type")
        if t is None:
            problems.append(f"{line_ref}: included record needs type")
        if t != "SURVEY":
            for k in ("mechanism", "medium", "task"):
                if rec.get(k) is None:
                    problems.append(f"{line_ref}: included record needs {k}")
        if rec.get("basis") is None or rec.get("confidence") is None:
            problems.append(f"{line_ref}: included record needs basis and confidence")
        if t == "ATTACK":
            for k in ("a_phys", "a_motion", "a_stealth", "a_commercial"):
                if rec.get(k) is None:
                    problems.append(f"{line_ref}: ATTACK needs {k}")
        if t == "DEFENSE":
            if rec.get("d_family") is None:
                problems.append(f"{line_ref}: DEFENSE needs d_family")
            for f in FLAGS:
                if rec.get("d_" + f) is None:
                    problems.append(f"{line_ref}: DEFENSE needs d_{f}")
        if t == "BENIGN":
            if rec.get("b_effect") is None:
                problems.append(f"{line_ref}: BENIGN needs b_effect")
    for f in FLAGS:
        ev = rec.get("ev_" + f) or ""
        flag = rec.get("d_" + f)
        if flag == "Y" and not ev.strip():
            problems.append(f"{line_ref}: d_{f}=Y needs ev_{f}")
        if flag != "Y" and ev.strip():
            problems.append(f"{line_ref}: ev_{f} filled but d_{f} is not Y")
        if len(ev.split()) > 12:
            problems.append(f"{line_ref}: ev_{f} has {len(ev.split())} words (max 12)")
    if len((rec.get("note") or "").split()) > 25:
        problems.append(f"{line_ref}: note longer than 25 words")
    return problems


def load(path):
    recs = []
    for n, line in enumerate(pathlib.Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            recs.append((f"{os.path.basename(path)}:{n}", json.loads(line)))
        except json.JSONDecodeError as e:
            recs.append((f"{os.path.basename(path)}:{n}", {"__error__": str(e)}))
    return recs


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    merge = None
    if args and args[0] == "--merge":
        if len(args) != 3:
            print(__doc__)
            return 2
        merge = (args[1], args[2])
        args = [args[1]]
    if not args:
        print(__doc__)
        return 2
    files = []
    for a in args:
        files += sorted(glob.glob(os.path.join(a, "*.jsonl"))) if os.path.isdir(a) else [a]
    ids = set(pool_ids())
    problems, seen = [], {}
    for f in files:
        for ref, rec in load(f):
            if "__error__" in rec:
                problems.append(f"{ref}: bad JSON {rec['__error__']}")
                continue
            problems += check(rec, ref, ids)
            seen[rec.get("paper_id")] = rec
    inc = sum(1 for r in seen.values() if r.get("include") == "Y")
    print(f"files {len(files)}  records {len(seen)}  included {inc}  excluded {len(seen) - inc}  problems {len(problems)}")
    for p in problems[:60]:
        print("PROBLEM", p)
    if len(problems) > 60:
        print(f"... {len(problems) - 60} more")
    if merge and not problems:
        order = {pid: i for i, pid in enumerate(pool_ids())}
        with open(merge[1], "w", encoding="utf-8", newline="\n") as fh:
            for pid in sorted(seen, key=lambda p: order.get(p, 10 ** 9)):
                fh.write(json.dumps(seen[pid], ensure_ascii=False) + "\n")
        print("merged to", merge[1])
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
