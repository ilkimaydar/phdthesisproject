#!/usr/bin/env python3
"""Counts and tables of the mapping study (paper 1) from the final coding table.

Usage: python exp/P2_map/analyze.py CODING.jsonl [--agreement work/MAP/agreement.json] [--out exp/P2_map/analysis_out.json] [--md exp/P2_map/analysis_tables.md]
Reads exp/P2_map/pool.tsv (year, venue, peer review) and the coding file; writes a flat JSON of every number the paper may
quote (keys like attack_by_mech.PROJECTED) and a Markdown file with the tables. Standard library only, no network.
Evidence flags are counted three ways: Y (evidence phrase found), "possible" (Y or U) and N. Percentages of Y are lower
bounds because an abstract or a catalog row may omit what the paper reports; Wilson 95 percent intervals describe the
sampling of the 36-ish defenses only, not the omission.
"""
import csv
import json
import math
import pathlib
import sys
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
MECH = ["PROJECTED", "LASER_SPOT", "FLICKER_RS", "FLARE_EXPOSURE", "REFLECTION", "INFRARED", "SHADOW_NATURAL", "CAMERA_OPTICS", "MULTI", "OTHER_LIGHT"]
TYPES = ["ATTACK", "DEFENSE", "BENIGN", "RESOURCE"]
FLAGS = ["fa", "benign", "lat", "abst", "adapt", "real", "code"]
FLAG_TEXT = {"fa": "false alarms or clean-input effect stated", "benign": "tested on benign lighting", "lat": "latency or runtime stated",
             "abst": "abstain or warning level", "adapt": "adaptive attacker", "real": "real recordings of real attacks", "code": "code or data released"}


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def load(p):
    return {json.loads(l)["paper_id"]: json.loads(l) for l in pathlib.Path(p).read_text(encoding="utf-8").splitlines() if l.strip()}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        return 2
    coding = load(a[0])
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    out_json = opt("--out", str(ROOT / "exp" / "P2_map" / "analysis_out.json"))
    out_md = opt("--md", str(ROOT / "exp" / "P2_map" / "analysis_tables.md"))
    agree = opt("--agreement", "")
    with open(ROOT / "exp" / "P2_map" / "pool.tsv", encoding="utf-8", newline="") as fh:
        pool = {r["paper_id"]: r for r in csv.DictReader(fh, delimiter="\t")}
    O = {}
    inc = {i: r for i, r in coding.items() if r["include"] == "Y"}
    exc = {i: r for i, r in coding.items() if r["include"] == "N"}
    O["pool"] = len(coding)
    O["included"] = len(inc)
    O["excluded"] = len(exc)
    for k, v in Counter(r["exclude_reason"] for r in exc.values()).items():
        O["excluded_by_reason." + str(k)] = v
    coded = {i: r for i, r in inc.items() if r["type"] != "SURVEY"}
    O["surveys"] = sum(1 for r in inc.values() if r["type"] == "SURVEY")
    O["coded_records"] = len(coded)
    for t in TYPES:
        O["type." + t] = sum(1 for r in coded.values() if r["type"] == t)
    for m in MECH:
        for t in TYPES:
            O["mech_by_type.%s.%s" % (m, t)] = sum(1 for r in coded.values() if r["mechanism"] == m and r["type"] == t)
        O["mech_total." + m] = sum(1 for r in coded.values() if r["mechanism"] == m)
    peer = Counter(pool[i]["peer_review"] for i in coded)
    for k, v in peer.items():
        O["peer_review." + k] = v
    years = Counter()
    ytype = defaultdict(Counter)
    for i, r in coded.items():
        y = pool[i]["year"]
        years[y] += 1
        ytype[y][r["type"]] += 1
    for y in sorted(years):
        O["year.%s.total" % y] = years[y]
        for t in TYPES:
            O["year.%s.%s" % (y, t)] = ytype[y][t]
    # attacks
    att = [r for r in coded.values() if r["type"] == "ATTACK"]
    for f in ["a_phys", "a_motion", "a_stealth", "a_commercial"]:
        c = Counter(r[f] for r in att)
        for v in ("Y", "N", "U"):
            O["attack.%s.%s" % (f, v)] = c.get(v, 0)
        k = c.get("Y", 0)
        lo, hi = wilson(k, len(att))
        O["attack.%s.Y_pct" % f] = round(100 * k / len(att), 1) if att else None
        O["attack.%s.Y_ci_lo" % f], O["attack.%s.Y_ci_hi" % f] = (round(100 * lo, 1), round(100 * hi, 1)) if lo is not None else (None, None)
        O["attack.%s.possible_pct" % f] = round(100 * (c.get("Y", 0) + c.get("U", 0)) / len(att), 1) if att else None
    O["attack.n"] = len(att)
    for m in MECH:
        sub = [r for r in att if r["mechanism"] == m]
        O["attack_phys_by_mech.%s.n" % m] = len(sub)
        O["attack_phys_by_mech.%s.Y" % m] = sum(1 for r in sub if r["a_phys"] == "Y")
    O["attack.medium." + "PHYSICAL"] = sum(1 for r in att if r["medium"] == "PHYSICAL")
    O["attack.medium.SIMULATED"] = sum(1 for r in att if r["medium"] == "SIMULATED")
    O["attack.medium.BOTH"] = sum(1 for r in att if r["medium"] == "BOTH")
    for t in ("CLASSIFICATION", "DETECTION", "SEG_LANE", "TRACKING_FLOW", "PIPELINE", "OTHER", "NA"):
        O["task_attack." + t] = sum(1 for r in att if r["task"] == t)
    # defenses
    dfn = [r for r in coded.values() if r["type"] == "DEFENSE"]
    O["defense.n"] = len(dfn)
    for fam in ("DETECTOR", "RESTORATION", "OPTICAL_HW", "TRAINING", "CONSISTENCY", "MONITOR", "OTHER"):
        O["defense_family." + fam] = sum(1 for r in dfn if r["d_family"] == fam)
    for f in FLAGS:
        c = Counter(r["d_" + f] for r in dfn)
        k = c.get("Y", 0)
        O["defense.%s.Y" % f], O["defense.%s.U" % f], O["defense.%s.N" % f] = k, c.get("U", 0), c.get("N", 0)
        O["defense.%s.Y_pct" % f] = round(100 * k / len(dfn), 1) if dfn else None
        O["defense.%s.possible_pct" % f] = round(100 * (k + c.get("U", 0)) / len(dfn), 1) if dfn else None
        lo, hi = wilson(k, len(dfn))
        O["defense.%s.Y_ci_lo" % f], O["defense.%s.Y_ci_hi" % f] = (round(100 * lo, 1), round(100 * hi, 1)) if lo is not None else (None, None)
    four = ["fa", "benign", "lat", "abst"]
    lists = {}
    O["defense.all_four_Y"] = sum(1 for r in dfn if all(r["d_" + f] == "Y" for f in four))
    O["defense.none_of_four_Y"] = sum(1 for r in dfn if not any(r["d_" + f] == "Y" for f in four))
    O["defense.benign_and_lat_Y"] = sum(1 for r in dfn if r["d_benign"] == "Y" and r["d_lat"] == "Y")
    O["defense.fa_or_benign_Y"] = sum(1 for r in dfn if r["d_fa"] == "Y" or r["d_benign"] == "Y")
    for m in MECH:
        sub = [r for r in dfn if r["mechanism"] == m]
        O["defense_by_mech.%s.n" % m] = len(sub)
        O["defense_by_mech.%s.benign_Y" % m] = sum(1 for r in sub if r["d_benign"] == "Y")
        O["defense_by_mech.%s.fa_Y" % m] = sum(1 for r in sub if r["d_fa"] == "Y")
        O["defense_by_mech.%s.real_Y" % m] = sum(1 for r in sub if r["d_real"] == "Y")
    # threat split of the defenses (exp/P2_map/threat_final.jsonl, coded by two agents)
    thr_path = ROOT / "exp" / "P2_map" / "threat_final.jsonl"
    thr = load(thr_path) if thr_path.exists() else {}
    groups = {}
    for r in dfn:
        groups.setdefault(thr.get(r["paper_id"], {}).get("d_threat", "NOT_CODED"), []).append(r)
    for g in ("ATTACK", "LIGHTING", "U"):
        sub = groups.get(g, [])
        O["dfg.%s.n" % g] = len(sub)
        for f in FLAGS:
            c = Counter(r["d_" + f] for r in sub)
            O["dfg.%s.%s.Y" % (g, f)], O["dfg.%s.%s.U" % (g, f)], O["dfg.%s.%s.N" % (g, f)] = c.get("Y", 0), c.get("U", 0), c.get("N", 0)
            O["dfg.%s.%s.Y_pct" % (g, f)] = round(100 * c.get("Y", 0) / len(sub), 1) if sub else None
        O["dfg.%s.tested_attack.Y" % g] = sum(1 for r in sub if thr.get(r["paper_id"], {}).get("d_tested_attack") == "Y")
        O["dfg.%s.all_four_Y" % g] = sum(1 for r in sub if all(r["d_" + f] == "Y" for f in four))
        O["dfg.%s.none_of_four_Y" % g] = sum(1 for r in sub if not any(r["d_" + f] == "Y" for f in four))
        O["dfg.%s.fa_or_benign_Y" % g] = sum(1 for r in sub if r["d_fa"] == "Y" or r["d_benign"] == "Y")
        for fam in ("DETECTOR", "RESTORATION", "OPTICAL_HW", "TRAINING", "CONSISTENCY", "MONITOR", "OTHER"):
            O["dfg.%s.family.%s" % (g, fam)] = sum(1 for r in sub if r["d_family"] == fam)
        for m in MECH:
            O["dfg.%s.mech.%s" % (g, m)] = sum(1 for r in sub if r["mechanism"] == m)
        lo, hi = wilson(0, len(sub)) if sub else (None, None)
        O["dfg.%s.zero_ci_hi" % g] = round(100 * hi, 1) if hi is not None else None
    lists["attack_defense_ids"] = sorted(r["paper_id"] for r in groups.get("ATTACK", []))
    lists["lighting_defense_ids"] = sorted(r["paper_id"] for r in groups.get("LIGHTING", []))
    lists["undecided_threat_defense_ids"] = sorted(r["paper_id"] for r in groups.get("U", []))
    # benign look-alike studies
    ben = [r for r in coded.values() if r["type"] == "BENIGN"]
    O["benign.n"] = len(ben)
    for e in ("FLICKER_PWM", "FLARE_GLARE", "EXPOSURE_HDR", "LOW_LIGHT_NIGHT", "SHADOW", "HEADLIGHT_EMERGENCY", "OTHER"):
        O["benign_effect." + e] = sum(1 for r in ben if r["b_effect"] == e)
    for d in ("REAL", "SYNTHETIC", "BOTH", "NA"):
        O["benign_data." + d] = sum(1 for r in ben if r["b_data"] == d)
    for m in MECH:
        O["mirror.%s.attacks" % m] = sum(1 for r in att if r["mechanism"] == m)
        O["mirror.%s.defenses" % m] = sum(1 for r in dfn if r["mechanism"] == m)
        O["mirror.%s.benign_studies" % m] = sum(1 for r in ben if r["mechanism"] == m)
        O["mirror.%s.defenses_benign_Y" % m] = sum(1 for r in dfn if r["mechanism"] == m and r["d_benign"] == "Y")
        O["mirror.%s.attack_defenses" % m] = sum(1 for r in groups.get("ATTACK", []) if r["mechanism"] == m)
        O["mirror.%s.attack_defenses_benign_Y" % m] = sum(1 for r in groups.get("ATTACK", []) if r["mechanism"] == m and r["d_benign"] == "Y")
        O["mirror.%s.lighting_defenses" % m] = sum(1 for r in groups.get("LIGHTING", []) if r["mechanism"] == m)
        O["mirror.%s.lighting_studies" % m] = O["mirror.%s.benign_studies" % m] + O["mirror.%s.lighting_defenses" % m]
    O["resource.n"] = sum(1 for r in coded.values() if r["type"] == "RESOURCE")
    O["basis.ABSTRACT"] = sum(1 for r in inc.values() if r["basis"] == "ABSTRACT")
    O["basis.CATALOG_ONLY"] = sum(1 for r in inc.values() if r["basis"] == "CATALOG_ONLY")
    O["confidence.L"] = sum(1 for r in inc.values() if r["confidence"] == "L")
    # lists for citing
    lists.update({
        "survey_ids": sorted(i for i, r in inc.items() if r["type"] == "SURVEY"),
        "defense_ids": sorted(i for i, r in coded.items() if r["type"] == "DEFENSE"),
        "benign_ids": sorted(i for i, r in coded.items() if r["type"] == "BENIGN"),
        "defense_benign_Y_ids": sorted(r["paper_id"] for r in dfn if r["d_benign"] == "Y"),
        "defense_fa_Y_ids": sorted(r["paper_id"] for r in dfn if r["d_fa"] == "Y"),
        "defense_lat_Y_ids": sorted(r["paper_id"] for r in dfn if r["d_lat"] == "Y"),
        "defense_abst_Y_ids": sorted(r["paper_id"] for r in dfn if r["d_abst"] == "Y"),
        "defense_real_Y_ids": sorted(r["paper_id"] for r in dfn if r["d_real"] == "Y"),
        "defense_adapt_Y_ids": sorted(r["paper_id"] for r in dfn if r["d_adapt"] == "Y"),
        "defense_all_four_Y_ids": sorted(r["paper_id"] for r in dfn if all(r["d_" + f] == "Y" for f in four)),
        "attack_commercial_Y_ids": sorted(r["paper_id"] for r in att if r["a_commercial"] == "Y"),
    })
    if agree and pathlib.Path(agree).exists():
        ag = json.loads(pathlib.Path(agree).read_text(encoding="utf-8"))
        O["agreement.records_both"] = ag["records_both"]
        O["agreement.include_disagreements"] = ag["include_disagreements"]
        O["agreement.items"] = ag["items"]
        for f, s in ag["fields"].items():
            O["agreement.%s.kappa" % f] = s["kappa"]
            O["agreement.%s.pct" % f] = s["percent_agreement"]
            O["agreement.%s.n" % f] = s["n"]
    pathlib.Path(out_json).write_text(json.dumps({"numbers": O, "lists": lists}, ensure_ascii=False, indent=1), encoding="utf-8")
    # markdown tables
    L = ["# Analysis tables (generated by exp/P2_map/analyze.py)\n"]
    L.append("Pool %d, included %d (surveys %d), coded records %d; excluded %d.\n" % (O["pool"], O["included"], O["surveys"], O["coded_records"], O["excluded"]))
    L.append("\n## Mechanism by type\n| Mechanism | ATTACK | DEFENSE | BENIGN | RESOURCE | Total |\n|---|---|---|---|---|---|")
    for m in MECH:
        L.append("| %s | %s | %d |" % (m, " | ".join(str(O["mech_by_type.%s.%s" % (m, t)]) for t in TYPES), O["mech_total." + m]))
    L.append("\n## Defense evidence flags (n=%d)\n| Flag | Y | U | N | Y %% | possible %% |\n|---|---|---|---|---|---|" % len(dfn))
    for f in FLAGS:
        L.append("| %s | %d | %d | %d | %s | %s |" % (FLAG_TEXT[f], O["defense.%s.Y" % f], O["defense.%s.U" % f], O["defense.%s.N" % f], O["defense.%s.Y_pct" % f], O["defense.%s.possible_pct" % f]))
    L.append("\n## Defense evidence by threat\n| Threat | n | " + " | ".join(FLAGS) + " | attack tested |\n|---|---|" + "---|" * (len(FLAGS) + 1))
    for g in ("ATTACK", "LIGHTING", "U"):
        L.append("| %s | %d | %s | %d |" % (g, O["dfg.%s.n" % g], " | ".join(str(O["dfg.%s.%s.Y" % (g, f)]) for f in FLAGS), O["dfg.%s.tested_attack.Y" % g]))
    L.append("\n## Attacks (n=%d)\n| Descriptor | Y | U | N | Y %% |\n|---|---|---|---|---|" % len(att))
    for f in ["a_phys", "a_motion", "a_stealth", "a_commercial"]:
        L.append("| %s | %d | %d | %d | %s |" % (f, O["attack.%s.Y" % f], O["attack.%s.U" % f], O["attack.%s.N" % f], O["attack.%s.Y_pct" % f]))
    L.append("\n## Mirror table (benign look-alike coverage per mechanism)\n| Mechanism | attacks | defenses | defenses tested on benign lighting | benign-effect studies |\n|---|---|---|---|---|")
    for m in MECH:
        L.append("| %s | %d | %d | %d | %d |" % (m, O["mirror.%s.attacks" % m], O["mirror.%s.defenses" % m], O["mirror.%s.defenses_benign_Y" % m], O["mirror.%s.benign_studies" % m]))
    L.append("\n## Per year (coded records)\n| Year | ATTACK | DEFENSE | BENIGN | RESOURCE |\n|---|---|---|---|---|")
    for y in sorted(years):
        L.append("| %s | %s |" % (y, " | ".join(str(O["year.%s.%s" % (y, t)]) for t in TYPES)))
    pathlib.Path(out_md).write_text("\n".join(L) + "\n", encoding="utf-8")
    print("wrote", out_json, "and", out_md)
    print("included", O["included"], "coded", O["coded_records"], "attacks", O["attack.n"], "defenses", O["defense.n"], "benign", O["benign.n"], "resource", O["resource.n"], "surveys", O["surveys"])
    for f in FLAGS:
        print("defense flag %-7s Y=%d U=%d N=%d  Y%%=%s" % (f, O["defense.%s.Y" % f], O["defense.%s.U" % f], O["defense.%s.N" % f], O["defense.%s.Y_pct" % f]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
