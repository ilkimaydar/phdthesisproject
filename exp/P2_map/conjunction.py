#!/usr/bin/env python3
"""Conjunction count of paper 1: how many defenses report BOTH a test against a deliberate light attack AND a test on benign-lighting
hard negatives. Independent of the grouping into attack defenses and lighting-robustness methods.

Usage: python exp/P2_map/conjunction.py
Reads coding_final.jsonl (d_benign: Y, N or U, abstract level), threat_final.jsonl (d_tested_attack: Y, N or U) and probe_P1.jsonl and
probe_P2.jsonl (full-text d_benign). Prints the counts and writes conjunction_out.json. Standard library only.
Also prints the attack settings cross-table (a_phys against medium, task counts) used to reconcile the text of the paper.
"""
import collections
import json
import pathlib
import sys

D = pathlib.Path(__file__).resolve().parent


def jl(name):
    return [json.loads(l) for l in (D / name).read_text(encoding="utf-8").splitlines() if l.strip()]


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return round(100 * max(0.0, c - h), 1), round(100 * min(1.0, c + h), 1)


def extra(final, ids, probe):
    """Probe recall with Wilson intervals, the upper limit for 0 of 3 probed attack defenses, low-confidence records by type."""
    pr = json.loads((D / "probe_out.json").read_text(encoding="utf-8"))["flags"]
    o = {}
    for f in ("fa", "code"):
        k, n = pr[f]["both_Y"], pr[f]["fulltext_Y"]
        o["recall_%s" % f] = {"k": k, "n": n, "pct": round(100 * k / n, 1), "wilson95": wilson(k, n)}
    o["zero_of_3_upper"] = wilson(0, 3)[1]
    o["zero_of_11_upper"] = wilson(0, 11)[1]
    inc = [r for r in final.values() if r["include"] == "Y"]
    o["low_conf_by_type"] = dict(collections.Counter(r["type"] for r in inc if r["confidence"] == "L"))
    o["low_conf_total"] = sum(r["confidence"] == "L" for r in inc)
    att_def = [i for i in ids if i in set(i for i in ids if json.loads(next(l for l in (D / "threat_final.jsonl").read_text(encoding="utf-8").splitlines() if json.loads(l)["paper_id"] == i))["d_threat"] == "ATTACK")]
    o["low_conf_attack_defenses"] = sum(final[i]["confidence"] == "L" for i in att_def)
    return o


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    final = {r["paper_id"]: r for r in jl("coding_final.jsonl")}
    threat = {r["paper_id"]: r for r in jl("threat_final.jsonl")}
    probe = {r["paper_id"]: r for f in ("probe_P1.jsonl", "probe_P2.jsonl") for r in jl(f)}
    ids = sorted(i for i, r in final.items() if r["include"] == "Y" and r["type"] == "DEFENSE")
    out = {"defenses": len(ids)}
    assert set(ids) == set(threat), "threat file and defense list differ"
    ta = {i: threat[i]["d_tested_attack"] for i in ids}
    bn = {i: final[i]["d_benign"] for i in ids}
    out["tested_attack_Y"] = sum(v == "Y" for v in ta.values())
    out["tested_attack_U"] = sum(v == "U" for v in ta.values())
    out["benign_Y"] = sum(v == "Y" for v in bn.values())
    out["benign_U"] = sum(v == "U" for v in bn.values())
    out["both_Y"] = sum(ta[i] == "Y" and bn[i] == "Y" for i in ids)
    out["both_Y_or_U"] = sum(ta[i] in ("Y", "U") and bn[i] in ("Y", "U") for i in ids)
    out["tested_attack_Y_benign_unclear"] = sum(ta[i] == "Y" and bn[i] == "U" for i in ids)
    out["benign_Y_ids"] = sorted(i for i in ids if bn[i] == "Y")
    out["benign_Y_tested_attack"] = {i: ta[i] for i in out["benign_Y_ids"]}
    pids = [i for i in ids if i in probe]
    out["probed"] = len(pids)
    out["probe_benign_Y"] = sum(probe[i]["d_benign"] == "Y" for i in pids)
    out["probe_benign_U"] = sum(probe[i]["d_benign"] == "U" for i in pids)
    out["probe_tested_attack_Y"] = sum(ta[i] == "Y" for i in pids)
    out["probe_both_Y"] = sum(ta[i] == "Y" and probe[i]["d_benign"] == "Y" for i in pids)
    out["probe_both_Y_or_U"] = sum(ta[i] in ("Y", "U") and probe[i]["d_benign"] in ("Y", "U") for i in pids)
    att = [r for r in final.values() if r["include"] == "Y" and r["type"] == "ATTACK"]
    out["attacks"] = len(att)
    out["a_phys_by_medium"] = {"%s|%s" % k: v for k, v in sorted(collections.Counter((r["a_phys"], r["medium"]) for r in att).items())}
    out["task_attack"] = dict(collections.Counter(r["task"] for r in att))
    out.update(extra(final, ids, probe))
    (D / "conjunction_out.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for k, v in out.items():
        print(k, v)
    return 0


if __name__ == "__main__":
    sys.exit(main())
