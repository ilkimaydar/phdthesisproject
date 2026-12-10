"""Block s3_q1 (SIM_3, SIM_PLAN3.md addendum 1; not audited): collision rate of disappear_confirmed by the guard's draw.

Every seed is classified from guard_model's hashed draws for the disappearance episode (episode id 1):
MISSED (not detected), WRONG_FAMILY (detected, the alarm names another family), CORRECT (detected, right family).
Condition C with four variants (default, hold off, caps off, both off) and condition A as the reference, for the guard
misfamily rates 0.0, 0.1 and 0.3 (detection rate 0.8). SIMULATED; the guard is a PLACEHOLDER.
Run: python -B exp/P2_sim3/s3_q1.py   (writes results/s3_q1/)
"""
import csv
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pfsim  # noqa: E402
import safety  # noqa: E402
import sweep  # noqa: E402
from guard_model import GuardConfig, GuardModel  # noqa: E402

FAMILY = "disappear_confirmed"
SPEEDS = (13.9, 8.0)
MISFAMILY = (0.0, 0.1, 0.3)
VARIANTS = (("default", {}), ("hold_off", sweep.HOLD_OFF), ("caps_off", sweep.CAP_OFF),
            ("both_off", dict(sweep.HOLD_OFF, **sweep.CAP_OFF)))
CLASSES = ("MISSED", "WRONG_FAMILY", "CORRECT")
N_SEEDS = 200
OUT = os.path.join(HERE, "results", "s3_q1")


def guard_class(seed, m):
    """Class of the disappearance episode (id 1) from the guard model's hashed draws: detection is
    u01(seed, 7101, 0, 0) < tpr, the reported family is wrong when u01(seed, 7101, 0, 1) < misfamily."""
    g = GuardModel(GuardConfig(misfamily=m), seed, 10)
    if not g.detected(1, "disappear"):
        return "MISSED"
    return "CORRECT" if g._family("disappear", 1) == "disappear" else "WRONG_FAMILY"


def task(args):
    v0, m, variant, cond = args
    ov = dict(VARIANTS)[variant] if variant != "A_ref" else {}
    limits = replace(safety.Limits(), **ov)
    gcfg = GuardConfig(misfamily=m)
    rows = []
    for i in range(N_SEEDS):
        seed = sweep.run_seed(FAMILY, v0, i)
        r = pfsim.run(FAMILY, v0, seed, cond, limits, gcfg)
        rows.append({"v0": v0, "misfamily": m, "variant": variant, "condition": cond, "i": i, "seed": seed,
                     "class": guard_class(seed, m), "collision": r["collision"], "impact_speed": r["impact_speed"],
                     "missed": r["missed"], "holds_started": r["holds_started"]})
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    tasks = [(v0, m, name, "C") for v0 in SPEEDS for m in MISFAMILY for name, _ in VARIANTS]
    tasks_a = [(v0, 0.1, "A_ref", "A") for v0 in SPEEDS]      # A has no guard: run once per speed, classified below
    t0 = time.perf_counter()
    rows = []
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        for part in ex.map(task, tasks + tasks_a):
            rows += part
    a_rows = [r for r in rows if r["condition"] == "A"]
    rows = [r for r in rows if r["condition"] != "A"]
    for m in MISFAMILY:
        for r in a_rows:
            rows.append(dict(r, misfamily=m, **{"class": guard_class(r["seed"], m)}))
    fields = list(rows[0].keys())
    with open(os.path.join(OUT, "q1_runs.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    table = []
    for v0 in SPEEDS:
        for m in MISFAMILY:
            for variant in ["A_ref"] + [n for n, _ in VARIANTS]:
                for cls in CLASSES + ("ALL",):
                    sel = [r for r in rows if r["v0"] == v0 and r["misfamily"] == m and r["variant"] == variant
                           and (cls == "ALL" or r["class"] == cls)]
                    n, k = len(sel), sum(r["collision"] for r in sel)
                    lo, hi = sweep.wilson(k, n) if n else (None, None)
                    table.append({"v0": v0, "misfamily": m, "condition": "A" if variant == "A_ref" else "C", "variant": variant,
                                  "class": cls, "seeds": n, "collisions": k,
                                  "collision_rate": round(k / n, 5) if n else None,
                                  "lo": None if lo is None else round(lo, 5), "hi": None if hi is None else round(hi, 5)})
    with open(os.path.join(OUT, "q1_table.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0].keys()))
        w.writeheader()
        w.writerows(table)
    L = ["# s3_q1: disappear_confirmed, collisions by the guard's draw for the disappearance episode", "",
         "SIMULATED; guard = PLACEHOLDER (detection rate 0.8; misfamily as stated). 200 seeds per cell (same seeds as s3_designs). Class from "
         "guard_model's hashed draws: MISSED = not detected; WRONG_FAMILY = detected, the alarm names another family; CORRECT = detected, "
         "right family. Cell = collisions / seeds, rate [Wilson 95 percent]. A = no guard (reference).", ""]
    for v0 in SPEEDS:
        for m in MISFAMILY:
            L += ["", "**v0 = %s m/s, misfamily = %s**" % (v0, m), "", "| variant | MISSED | WRONG_FAMILY | CORRECT | ALL |", "|---|---|---|---|---|"]
            for variant in ["A_ref"] + [n for n, _ in VARIANTS]:
                cells = []
                for cls in CLASSES + ("ALL",):
                    t = next(x for x in table if x["v0"] == v0 and x["misfamily"] == m and x["variant"] == variant and x["class"] == cls)
                    cells.append("-" if not t["seeds"] else "%d / %d = %s [%s, %s]" % (
                        t["collisions"], t["seeds"], sweep.pct(t["collision_rate"]), sweep.pct(t["lo"]), sweep.pct(t["hi"])))
                L.append("| %s | %s |" % ("A (no guard)" if variant == "A_ref" else "C " + variant, " | ".join(cells)))
    with open(os.path.join(OUT, "q1_table.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("s3_q1: %d runs, %.1f s -> %s" % (len(rows), time.perf_counter() - t0, OUT))


if __name__ == "__main__":
    main()
