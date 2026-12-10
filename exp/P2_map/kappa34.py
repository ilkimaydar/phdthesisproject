#!/usr/bin/env python3
"""Cohen's kappa of the seven defense evidence flags between the two first coding passes, on the records that BOTH passes coded as
included defenses (34 records), plus the raw agreement and the label counts (audit A_r5 lens A, finding M1).

Usage: python exp/P2_map/kappa34.py [--out exp/P2_map/kappa34_out.json]
Reads exp/P2_map/coder_C1.jsonl and coder_C2.jsonl (the two independent passes before adjudication). agreement.json holds the
older figures on a base of 36 records (two of them coded as defenses by one pass only); the paper quotes this base of 34.
Kappa is undefined (printed as null) when both passes use one single label for the flag. Standard library only.
"""
import json
import pathlib
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
FLAGS = ["d_fa", "d_benign", "d_lat", "d_abst", "d_adapt", "d_real", "d_code"]


def load(path):
    out = {}
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            out[r["paper_id"]] = r
    return out


def kappa(pairs):
    n = len(pairs)
    po = sum(1 for a, b in pairs if a == b) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb.get(k, 0) for k in ca) / (n * n)
    if pe >= 1.0:
        return None
    return (po - pe) / (1.0 - pe)


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out_path = ROOT / "exp" / "P2_map" / "kappa34_out.json"
    if "--out" in sys.argv:
        out_path = pathlib.Path(sys.argv[sys.argv.index("--out") + 1])
    c1 = load(ROOT / "exp" / "P2_map" / "coder_C1.jsonl")
    c2 = load(ROOT / "exp" / "P2_map" / "coder_C2.jsonl")
    both = sorted(i for i in c1 if i in c2 and all(c[i].get("include") == "Y" and c[i].get("type") == "DEFENSE" for c in (c1, c2)))
    one = sorted(i for i in c1 if i in c2 and i not in both and any(c[i].get("include") == "Y" and c[i].get("type") == "DEFENSE" for c in (c1, c2)))
    res = {"records_both_defense": len(both), "records_one_pass_defense": len(one), "ids_one_pass_only": one, "flags": {}}
    for f in FLAGS:
        pairs = [(c1[i][f], c2[i][f]) for i in both]
        k = kappa(pairs)
        agree = sum(1 for a, b in pairs if a == b)
        res["flags"][f] = {"n": len(pairs), "agree": agree, "agree_pct": round(100.0 * agree / len(pairs), 1),
                           "kappa": None if k is None else round(k, 3), "pass1": dict(Counter(a for a, _ in pairs)), "pass2": dict(Counter(b for _, b in pairs))}
    out_path.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
    print("records coded as defenses by both passes:", len(both), "| by one pass only:", len(one), one)
    for f, v in res["flags"].items():
        print("%-9s n=%d agree=%d (%.1f%%) kappa=%s  pass1=%s pass2=%s" % (f, v["n"], v["agree"], v["agree_pct"], v["kappa"], v["pass1"], v["pass2"]))
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
