#!/usr/bin/env python3
"""Draw the stratified sample for the third coding pass of the mapping study (audit round A_r1).

Usage: python exp/P2_map/make_audit_sample.py [--seed 20261210]
Sample: all defenses of the final coding, plus random samples of the other included types and of the exclusion reasons.
Writes work/AUDIT/A_r1/R/sample_ids.txt (comma-separated, shuffled: the third coder sees this file only) and
work/AUDIT/A_r1/sample_key.json (strata; the third coder must not read it). Standard library only.
"""
import json
import pathlib
import random
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PLAN = {"ATTACK": 8, "BENIGN": 5, "RESOURCE": 3, "SURVEY": 2}
EXCL = {"NO_LIGHT_MEDIUM": 4, "NO_PERCEPTION": 3, "NO_CAMERA": 1, "OTHER": 2}


def main():
    seed = 20261210
    if "--seed" in sys.argv:
        seed = int(sys.argv[sys.argv.index("--seed") + 1])
    rng = random.Random(seed)
    final = [json.loads(l) for l in (ROOT / "exp" / "P2_map" / "coding_final.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    chosen = {}
    for r in final:
        if r["include"] == "Y" and r["type"] == "DEFENSE":
            chosen[r["paper_id"]] = "DEFENSE"
    for t, n in PLAN.items():
        pool = sorted(r["paper_id"] for r in final if r["include"] == "Y" and r["type"] == t)
        for pid in rng.sample(pool, min(n, len(pool))):
            chosen[pid] = t
    for reason, n in EXCL.items():
        pool = sorted(r["paper_id"] for r in final if r["include"] == "N" and r["exclude_reason"] == reason)
        for pid in rng.sample(pool, min(n, len(pool))):
            chosen[pid] = "EXCL_" + reason
    ids = sorted(chosen)
    rng.shuffle(ids)
    out = ROOT / "work" / "AUDIT" / "A_r1"
    (out / "R").mkdir(parents=True, exist_ok=True)
    (out / "R" / "sample_ids.txt").write_text(",".join(ids) + "\n", encoding="utf-8", newline="\n")
    (out / "sample_key.json").write_text(json.dumps({"seed": seed, "n": len(ids), "strata": chosen}, indent=1), encoding="utf-8", newline="\n")
    counts = {}
    for v in chosen.values():
        counts[v] = counts.get(v, 0) + 1
    print("seed", seed, "sample", len(ids), counts)


if __name__ == "__main__":
    sys.exit(main())
