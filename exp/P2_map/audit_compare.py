#!/usr/bin/env python3
"""Compare the third coding pass (audit round A_r1) with the final coding of the mapping study.

Usage: python exp/P2_map/audit_compare.py [--out exp/P2_map/audit_sample_out.json]
Reads work/AUDIT/A_r1/R/batch_R_*.jsonl, work/AUDIT/A_r1/R_threat/threat_R.jsonl, exp/P2_map/coding_final.jsonl,
exp/P2_map/threat_final.jsonl and work/AUDIT/A_r1/sample_key.json. For every field: n compared, exact agreement,
Cohen's kappa; for the evidence flags also Y-versus-not-Y agreement and kappa (N and U are close neighbours).
Prints the disagreements (id, field, third pass, final). Writes the numbers as JSON. Standard library only.
"""
import glob
import json
import pathlib
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
AUD = ROOT / "work" / "AUDIT" / "A_r1"
TP = ROOT / "exp" / "P2_map" / "third_pass"   # public copy of the third-pass codes (batch_R_*.jsonl, threat_R.jsonl, sample_key.json)
FLAGS = ["d_fa", "d_benign", "d_lat", "d_abst", "d_adapt", "d_real", "d_code"]
ATTACK_FLAGS = ["a_phys", "a_motion", "a_stealth", "a_commercial"]
FIELDS_ALL = ["include"]
FIELDS_INC = ["type"]
FIELDS_SET = ["mechanism", "medium", "task"]


def load(path):
    out = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            out[r["paper_id"]] = r
    return out


def kappa(pairs):
    n = len(pairs)
    if n == 0:
        return None
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    if pe >= 1.0:
        return 1.0 if po == 1.0 else None
    return (po - pe) / (1.0 - pe)


def stat(pairs):
    n = len(pairs)
    if n == 0:
        return {"n": 0}
    agree = sum(1 for a, b in pairs if a == b)
    k = kappa(pairs)
    return {"n": n, "agree": agree, "agree_pct": round(100.0 * agree / n, 1), "kappa": None if k is None else round(k, 3)}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out_path = ROOT / "exp" / "P2_map" / "audit_sample_out.json"
    if "--out" in sys.argv:
        out_path = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
    third = {}
    for f in sorted(glob.glob(str((TP if TP.exists() else AUD / "R") / "batch_R_*.jsonl"))):
        third.update(load(f))
    final = load(ROOT / "exp" / "P2_map" / "coding_final.jsonl")
    key = json.loads(((TP if TP.exists() else AUD) / "sample_key.json").read_text(encoding="utf-8"))
    ids = sorted(key["strata"])
    missing = [i for i in ids if i not in third]
    res = {"sample": len(ids), "third_pass_records": len(third), "missing": missing, "fields": {}}
    diffs = []

    def add(name, pairs_ids, a_get, b_get, binary=False):
        pairs = []
        for pid in pairs_ids:
            a, b = a_get(pid), b_get(pid)
            if binary:
                a, b = (a == "Y"), (b == "Y")
            pairs.append((a, b))
            if a != b:
                diffs.append((pid, name, a_get(pid), b_get(pid)))
        res["fields"][name] = stat(pairs)

    have = [i for i in ids if i in third]
    add("include", have, lambda p: third[p]["include"], lambda p: final[p]["include"])
    both_inc = [i for i in have if third[i]["include"] == "Y" and final[i]["include"] == "Y"]
    res["include_both_Y"] = len(both_inc)
    add("type", both_inc, lambda p: third[p]["type"], lambda p: final[p]["type"])
    coded = [i for i in both_inc if third[i]["type"] != "SURVEY" and final[i]["type"] != "SURVEY"]
    for f in FIELDS_SET:
        add(f, coded, lambda p, f=f: third[p][f], lambda p, f=f: final[p][f])
    att = [i for i in coded if third[i]["type"] == "ATTACK" and final[i]["type"] == "ATTACK"]
    for f in ATTACK_FLAGS:
        add(f, att, lambda p, f=f: third[p][f], lambda p, f=f: final[p][f])
        add(f + "_Y_vs_notY", att, lambda p, f=f: third[p][f], lambda p, f=f: final[p][f], binary=True)
    dfn = [i for i in coded if third[i]["type"] == "DEFENSE" and final[i]["type"] == "DEFENSE"]
    res["defense_both"] = len(dfn)
    add("d_family", dfn, lambda p: third[p]["d_family"], lambda p: final[p]["d_family"])
    for f in FLAGS:
        add(f, dfn, lambda p, f=f: third[p][f], lambda p, f=f: final[p][f])
        add(f + "_Y_vs_notY", dfn, lambda p, f=f: third[p][f], lambda p, f=f: final[p][f], binary=True)
    tpath = (TP / "threat_R.jsonl") if TP.exists() else (AUD / "R_threat" / "threat_R.jsonl")
    if tpath.exists():
        t3 = load(tpath)
        tf = load(ROOT / "exp" / "P2_map" / "threat_final.jsonl")
        both = [i for i in dfn if i in t3 and i in tf]
        res["threat_both"] = len(both)
        add("d_threat", both, lambda p: t3[p]["d_threat"], lambda p: tf[p]["d_threat"])
        add("d_threat_ATTACK_vs_other", both, lambda p: "Y" if t3[p]["d_threat"] in ("ATTACK", "BOTH") else "N", lambda p: "Y" if tf[p]["d_threat"] in ("ATTACK", "BOTH") else "N", binary=True)
        add("d_tested_attack", both, lambda p: t3[p]["d_tested_attack"], lambda p: tf[p]["d_tested_attack"])
        res["threat_counts_third"] = dict(Counter(t3[i]["d_threat"] for i in t3))
        res["threat_counts_final_same_ids"] = dict(Counter(tf[i]["d_threat"] for i in t3 if i in tf))
    res["flag_counts_third_on_defenses_coded_defense_by_both"] = {f: dict(Counter(third[i][f] for i in dfn)) for f in FLAGS}
    res["flag_counts_final_on_same_defenses"] = {f: dict(Counter(final[i][f] for i in dfn)) for f in FLAGS}
    out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    print("sample", len(ids), "third pass", len(third), "missing", len(missing))
    for name, s in res["fields"].items():
        print("%-28s n=%-3s agree=%-4s %5s%%  kappa=%s" % (name, s.get("n"), s.get("agree"), s.get("agree_pct"), s.get("kappa")))
    print("disagreements:", len(diffs))
    for d in diffs:
        print("DIFF\t%s\t%s\tthird=%s\tfinal=%s" % d)
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
