#!/usr/bin/env python3
"""Headline counts of the mapping study under the third coding pass (audit round A_r1) next to the final coding.

Usage: python exp/P2_map/audit_robustness.py [--out exp/P2_map/audit_robustness_out.json]
Reads work/AUDIT/A_r1/R/batch_R_*.jsonl and R_threat/threat_R.jsonl (third pass), exp/P2_map/coding_final.jsonl and
threat_final.jsonl (final). Two views: (1) the final groups (11 attack defenses, 22 lighting-robustness methods, 2 undecided)
with the third-pass flags of the same records; (2) the third pass on its own (its own type and threat codes).
Flags counted as Y only; U and N are not Y. Standard library only.
"""
import glob
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
AUD = ROOT / "work" / "AUDIT" / "A_r1"
TP = ROOT / "exp" / "P2_map" / "third_pass"   # public copy of the third-pass codes (batch_R_*.jsonl, threat_R.jsonl, sample_key.json)
FLAGS = ["d_fa", "d_benign", "d_lat", "d_abst", "d_adapt", "d_real", "d_code"]


def load(path):
    out = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            out[r["paper_id"]] = r
    return out


def counts(recs, source):
    n = len(recs)
    res = {"n": n}
    for f in FLAGS:
        res[f] = sum(1 for r in recs if r[f] == "Y")
        res[f + "_unclear"] = sum(1 for r in recs if r[f] == "U")
    return res


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out_path = ROOT / "exp" / "P2_map" / "audit_robustness_out.json"
    if "--out" in sys.argv:
        out_path = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
    third = {}
    for f in sorted(glob.glob(str((TP if TP.exists() else AUD / "R") / "batch_R_*.jsonl"))):
        third.update(load(f))
    final = load(ROOT / "exp" / "P2_map" / "coding_final.jsonl")
    t3 = load((TP / "threat_R.jsonl") if TP.exists() else (AUD / "R_threat" / "threat_R.jsonl"))
    tf = load(ROOT / "exp" / "P2_map" / "threat_final.jsonl")
    res = {}
    for group in ("ATTACK", "LIGHTING", "U"):
        ids = sorted(i for i, r in tf.items() if r["d_threat"] == group)
        in_third_def = [i for i in ids if third[i]["include"] == "Y" and third[i]["type"] == "DEFENSE"]
        res["final_group_" + group] = {
            "ids": len(ids),
            "final_flags": counts([final[i] for i in ids], "final"),
            "third_flags_same_records": counts([third[i] for i in in_third_def], "third"),
            "records_third_pass_did_not_code_as_defense": [i for i in ids if i not in in_third_def],
        }
    own = {}
    for group in ("ATTACK", "LIGHTING", "BOTH", "U"):
        ids = sorted(i for i, r in t3.items() if r["d_threat"] == group)
        own[group] = {"ids": len(ids), "flags": counts([third[i] for i in ids], "third")}
    res["third_pass_own_groups"] = own
    res["third_pass_defense_records"] = sum(1 for r in third.values() if r["include"] == "Y" and r["type"] == "DEFENSE")
    res["third_tested_attack_Y_among_lighting_final"] = sum(1 for i, r in tf.items() if r["d_threat"] == "LIGHTING" and i in t3 and t3[i]["d_tested_attack"] == "Y")
    res["third_tested_attack_Y_among_all_third_lighting"] = sum(1 for i, r in t3.items() if r["d_threat"] == "LIGHTING" and r["d_tested_attack"] == "Y")
    res["third_lighting_n"] = sum(1 for r in t3.values() if r["d_threat"] == "LIGHTING")
    out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
