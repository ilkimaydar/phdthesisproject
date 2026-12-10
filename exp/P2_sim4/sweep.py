"""Supervisor, guard-quality and N22 sweeps of the perception-fault simulator (SIM_2; owner items N22 and N23).

STATUS: written by agent SIM_2; revised after the audit notes/P2_AUDIT_S1_2026-11-28.md (decisions D1 to D7); not
audited after the revision. SIMULATED results under stated assumptions (SIM_PLAN.md); guard quality numbers are
PLACEHOLDERS (ASSUMPTION) until the Colab notebooks of exp/P2_model have run.

Usage (run from the project folder; writes into exp/P2_sim/results unless --out is given):
  python -B exp/P2_sim/sweep.py --quick --fresh      (20 seeds per cell)
  python -B exp/P2_sim/sweep.py --full --fresh       (200 seeds per cell; no-evasion block 100 seeds)
  python -B exp/P2_sim/sweep.py --full --resume      (continue an interrupted run: cells already in the CSV are skipped)
  options: --workers N, --seeds N, --families a,b, --settings prefix1,prefix2, --max-cells N (stop after N new cells),
           --check-seeds N, --out DIR, --report-only, --plog LABEL (progress lines through scripts/plog.py)
Restartable: every finished cell is appended to results/sweep_<mode>.csv at once (flushed); --resume skips the cells
already written; a half-written last line is dropped (kept in sweep_<mode>.partial_lines.txt). --fresh renames an
existing CSV to SUPERSEDED_sweep_<mode>.csv.<UTC stamp> (nothing is deleted). Meta and tables are rebuilt from the
whole CSV at the end, so an interrupted and resumed run gives the same tables as an uninterrupted one.
Design: one factor at a time around safety.Limits defaults and the placeholder guard; in --full also the speed-cap
fractions, the posted-limit ratio, a planner sweep and a 2x2x2x2 factorial; a no-evasion block for all hazard
families; switch-off variants (hold off, cap off, both off) for the two disappearance families. Not the full product.
Statistics: Wilson 95 percent intervals for rates; percentile bootstrap for means (printed "all equal" when every
run has the same value); paired comparisons on the shared seeds: Newcombe (method 10, Wilson based) for differences
of rates, paired bootstrap for differences of means.
"""
import argparse
import csv
import datetime
import math
import os
import random
import subprocess
import sys
import time
import zlib
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pfsim                                    # noqa: E402  (finds safety.py, see pfsim.MODEL_CANDIDATES)
import safety                                   # noqa: E402
import scenarios as S                           # noqa: E402
from guard_model import GuardConfig             # noqa: E402
from planner import PlannerConfig               # noqa: E402

Z = 1.959963984540054
ALL_CONDS = ("A", "B", "C", "D", "D_strict", "D_scoped")          # the six old conditions (old blocks)
NEW_CONDS = ("S", "O", "D_override")                                   # SIM_3 conditions (blocks s3_*)
D_CONDS = ("D", "D_strict", "D_scoped")
SUP_FACTORS = (("hold_distance_m", (15.0, 60.0)), ("hold_max_seconds", (3.0, 8.0)), ("brake_floor_max", (0.2, 0.5)),
               ("hold_escalate_count", (2, 4)), ("cap_hysteresis_mps", (0.25, 1.0)))
CAP_FACTORS = (("cap_phantom", (0.4, 1.0)), ("cap_blinding", (0.2, 1.0)), ("cap_disappear", (0.4, 1.0)),
               ("cap_flicker", (0.5, 1.0)), ("cap_insufficient", (0.6, 1.0)), ("cap_degraded", (0.6, 1.0)))
CAP_NAMES = tuple(n for n, _ in CAP_FACTORS)
LIMIT_FACTORS = (1.2, 1.5)
GUARD_FACTORS = (("tpr", (0.6, 0.95)), ("fpr", (0.01, 0.15)), ("miscal", (True,)))
PLANNER_FACTORS = (("k", (2, 4)), ("g", (5, 20)))
FACTORIAL = (("hold_distance_m", (15.0, 60.0)), ("hold_max_seconds", (3.0, 8.0)), ("brake_floor_max", (0.2, 0.5)),
             ("tpr", (0.6, 0.95)))
FACTORIAL_FAMILIES = ("disappear_early", "disappear_confirmed", "blinding", "phantom", "benign_drive",
                      "alarm_only_disappear", "alarm_only_phantom")
SWITCH_FAMILIES = ("disappear_confirmed", "disappear_early")
HOLD_OFF = {"hold_enabled": False}              # the hold never starts (audit S2 H1: the first version of this switch was HOLD_SHORT)
HOLD_SHORT = {"hold_distance_m": 0.001}         # legacy: a hold ends by distance on the tick after it starts, but a new one starts at once while the alarm lasts
CAP_OFF = {n: 1.0 for n in CAP_NAMES}          # every cap fraction 1.0 (the throttle limit 0.3 still applies)
HAZARD_FAMILIES = tuple(f for f, s in S.FAMILIES.items() if s["hazard"])

RATES = ("collision", "missed", "takeover", "mrm", "evasive", "stopped", "passed", "request")
HAZARD_ONLY = ("collision", "missed", "stopped", "passed")
MEANS = ("impact_speed", "min_gap", "min_ttc", "phantom_events", "phantom_brake_s", "false_brake_s", "restrict_s",
         "restrict_share", "added_brake_s", "takeover_latency_s", "mrm_latency_s", "steer_delay_s", "alarm_per_hour",
         "mean_speed", "holds_started", "holds_timeout", "duration_s")
BOOT = ("min_gap", "phantom_brake_s", "false_brake_s", "restrict_share", "mean_speed")
COUNTERS = ("sup_input_fault_ticks", "sup_clamped_ticks", "sup_flag_count")
PAIRED = ("collision", "missed", "min_gap", "phantom_brake_s", "false_brake_s", "restrict_s", "mean_speed", "added_brake_s", "restrict_share")
KEY = ("family", "v0", "condition", "setting")
FIELDS = (["family", "v0", "condition", "setting", "factor", "value", "n_seeds", "onset_errors", "violations", "cpu_s",
           "guard_quality"]
          + [x for k in RATES for x in (k, k + "_lo", k + "_hi", k + "_n")]
          + [x for k in MEANS for x in (k, k + "_n")]
          + [x for k in BOOT for x in (k + "_lo", k + "_hi")]
          + [k + "_sum" for k in COUNTERS] + ["ps_" + k for k in PAIRED])
TEXT_FIELDS = ("family", "condition", "setting", "factor", "value", "guard_quality") + tuple("ps_" + k for k in PAIRED)


def setting(sid, factor, value, conds, sup=None, guard=None, planner=None, run=None, fams=None, seeds=None,
            paired=False):
    return {"sid": sid, "factor": factor, "value": value, "conds": conds, "sup": sup or {}, "guard": guard or {},
            "planner": planner or {}, "run": run or {}, "fams": fams, "seeds": seeds, "paired": paired}


def settings(mode):
    full = mode == "full"
    out = [setting("base", "base", "", ALL_CONDS, paired=True),
           setting("noevade", "noevade", "planner evade False", ("A", "C") + D_CONDS, planner={"evade": False},
                   fams=HAZARD_FAMILIES, seeds=100 if full else None, paired=True)]
    for name, ov in (("switch_hold_off", HOLD_OFF), ("switch_cap_off", CAP_OFF), ("switch_both_off", dict(HOLD_OFF, **CAP_OFF)),
                     ("switch_hold_short", HOLD_SHORT), ("switch_both_short", dict(HOLD_SHORT, **CAP_OFF))):
        out.append(setting(name, "switch_off", name[7:], ("C",), sup=ov, fams=SWITCH_FAMILIES, paired=True))
    for name, values in SUP_FACTORS:
        for val in values:
            out.append(setting("%s=%s" % (name, val), name, val, ("C",), sup={name: val}))
    for name, values in GUARD_FACTORS:
        for val in values:
            out.append(setting("guard_%s=%s" % (name, val), "guard_" + name, val,
                               ("C", "D", "D_scoped") if full else ("C", "D_scoped"), guard={name: val}))
    if full:
        for name, values in CAP_FACTORS:
            for val in values:
                out.append(setting("%s=%s" % (name, val), name, val, ("C",), sup={name: val}))
        for lf in LIMIT_FACTORS:
            out.append(setting("limit_factor=%s" % lf, "limit_factor", lf, ("C",), run={"limit_factor": lf}))
        for name, values in PLANNER_FACTORS:
            for val in values:
                out.append(setting("planner_%s=%s" % (name, val), "planner_" + name, val, ("A", "C"),
                                   planner={name: val}))
        names = [n for n, _ in FACTORIAL]
        combos = [[]]
        for _, values in FACTORIAL:
            combos = [c + [v] for c in combos for v in values]
        for combo in combos:
            sup = {n: v for n, v in zip(names, combo) if n != "tpr"}
            sid = "fact:" + ",".join("%s=%s" % (n, v) for n, v in zip(names, combo))
            out.append(setting(sid, "factorial", "", ("C",), sup=sup, guard={"tpr": combo[-1]}, fams=FACTORIAL_FAMILIES))
    return out


# ------------------------------------------------------------------------------------- SIM_3 blocks
S3_BLOCKS = ("designs", "feed", "caps", "grid")
S3_FEED_FAMILIES = ("phantom", "late_hazard_alarm", "disappear_confirmed", "disappear_early", "nominal_hazard",
                    "benign_hazard", "benign_drive")
S3_CAP_FAMILIES = ("disappear_confirmed", "phantom", "alarm_only_disappear", "alarm_only_phantom", "benign_drive")
S3_CAPS = (0.4, 0.5, 0.6, 0.7, 0.8, 1.0)
S3_OVERRIDES = (1.0, 1.5, 2.0, 3.0)
S3_GRID_FAMILIES = tuple(S.GRID_FAMILIES)


def s3_settings(block):
    """Settings of a SIM_3 block (SIM_PLAN3.md section 2). Every setting is paired (the paired columns are filled)."""
    if block == "designs":
        return [setting("base", "base", "", ("A", "O", "C"), paired=True, fams=tuple(S.FAMILIES)),
                setting("slow0.6", "slow_factor", 0.6, ("S",), run={"slow_factor": 0.6}, paired=True, fams=tuple(S.FAMILIES)),
                setting("slow0.8", "slow_factor", 0.8, ("S",), run={"slow_factor": 0.8}, paired=True, fams=tuple(S.FAMILIES))]
    if block == "feed":
        out = [setting("base", "base", "", ("C", "D_scoped"), paired=True, fams=S3_FEED_FAMILIES)]
        for f in S3_OVERRIDES:
            out.append(setting("ovr%s" % f, "override_factor", f, ("D_override",), planner={"override_factor": f},
                               paired=True, fams=S3_FEED_FAMILIES))
        return out
    if block == "caps":
        out = []
        for c in S3_CAPS:
            out.append(setting("c%s" % c, "cap_fraction", c, ("C",), sup={"cap_phantom": c, "cap_disappear": c},
                               paired=True, fams=S3_CAP_FAMILIES))
            out.append(setting("c%s" % c, "cap_fraction", c, ("S",), run={"slow_factor": c}, paired=True,
                               fams=S3_CAP_FAMILIES))
        return out
    if block == "grid":
        return [setting("base", "base", "", ("A", "C", "O"), paired=True, fams=S3_GRID_FAMILIES, seeds=100)]
    raise ValueError(block)


# ------------------------------------------------------------------------------------- SIM_4 blocks
S4_BLOCKS = ("fresh", "o2", "high", "hc", "cg", "cghc")
FRESH_SEEDS = tuple(range(10001, 10201))          # seed numbers not used by any earlier sweep (task 1)
FRESH_FAMILIES = (tuple("alarm_grid_exposure_%d_%d" % p for p in S.GRID_PATTERNS)
                  + ("alarm_grid_disappear_2_1", "alarm_grid_projection_20_13"))
HIGH_FAMILIES = ("disappear_confirmed", "late_hazard_alarm", "phantom", "benign_drive", "alarm_only_disappear", "alarm_only_phantom")
HIGH_PLANNER = {"r_conf": 80.0}                  # confirmation range 3.6 s of travel at 22.2 m/s (50 m at 13.9 m/s)
HC_LATENCY_TICKS = (4, 10, 20)                   # 0.2 s, 0.5 s, 1.0 s
HC_DROPOUT = (0.05, 0.3)
HC_VARIANTS = (("default", {}), ("hold_off", HOLD_OFF), ("caps_off", CAP_OFF), ("both_off", dict(HOLD_OFF, **CAP_OFF)))


CG_FAMILIES = ("disappear_confirmed", "late_hazard_alarm", "phantom", "benign_drive", "alarm_only_disappear", "alarm_only_phantom")
CG_FRESH_FAMILIES = ("alarm_grid_exposure_1_1", "alarm_grid_disappear_2_1", "alarm_grid_projection_20_13")
CG_SPEEDS = (8.0, 13.9, S.SPEED_HIGH)


def s4_settings(block):
    """Settings of a SIM_4 block (SIM_PLAN4.md section 2). Speeds of a block are in S4_SPEEDS."""
    if block == "fresh":
        return [setting("fresh", "fresh_seeds", "10001-10200", ("A", "C", "O", "O2"), paired=True, fams=FRESH_FAMILIES,
                        seeds=len(FRESH_SEEDS))]
    if block == "o2":
        return [setting("base", "base", "", ("O2",), paired=True, fams=tuple(S.FAMILIES)),
                setting("base", "base", "", ("O2",), paired=True, fams=S3_GRID_FAMILIES, seeds=100)]
    if block == "high":
        fams = HIGH_FAMILIES
        out = [setting("base", "base", "", ("A", "O", "O2", "C", "D_scoped"), paired=True, planner=HIGH_PLANNER, fams=fams),
               setting("slow0.6", "slow_factor", 0.6, ("S",), run={"slow_factor": 0.6}, paired=True, planner=HIGH_PLANNER, fams=fams),
               setting("slow0.8", "slow_factor", 0.8, ("S",), run={"slow_factor": 0.8}, paired=True, planner=HIGH_PLANNER, fams=fams),
               setting("ovr2.0", "override_factor", 2.0, ("D_override",), planner=dict(HIGH_PLANNER, override_factor=2.0),
                       paired=True, fams=fams)]
        return out
    if block == "cg":
        out = []
        for pre, extra in (("", {}), ("fresh_", {"seed_numbers": FRESH_SEEDS, "speeds": S.SPEEDS})):
            fams = CG_FAMILIES if not pre else CG_FRESH_FAMILIES
            for st in (setting(pre + "base", "base", "", ("A", "C", "O2"), paired=True, fams=fams),
                       setting(pre + "slow0.6", "slow_factor", 0.6, ("S",), run={"slow_factor": 0.6}, paired=True, fams=fams),
                       setting(pre + "k3", "persist_k", 3, ("CG",), run={"persist_k": 3}, paired=True, fams=fams),
                       setting(pre + "k6", "persist_k", 6, ("CG",), run={"persist_k": 6}, paired=True, fams=fams)):
                out.append(dict(st, **extra) if extra else dict(st, speeds=CG_SPEEDS))
        return out
    if block == "cghc":
        out = []
        for L in HC_LATENCY_TICKS:
            for d in HC_DROPOUT:
                for k in (3, 6):
                    out.append(setting("L%d_d%s_k%d" % (L, d, k), "persist_k", k, ("CG",), run={"persist_k": k},
                                       guard={"tpr": 1.0, "misfamily": 0.0, "latency_ticks": L, "dropout": d}, paired=True,
                                       fams=("disappear_confirmed",)))
        return out
    if block == "hc":
        out = []
        for L in HC_LATENCY_TICKS:
            for d in HC_DROPOUT:
                for name, ov in HC_VARIANTS:
                    out.append(setting("L%d_d%s_%s" % (L, d, name), "hold_vs_caps", "%s s, %s, %s" % (L * 0.05, d, name), ("C",), sup=ov,
                                       guard={"tpr": 1.0, "misfamily": 0.0, "latency_ticks": L, "dropout": d}, paired=True,
                                       fams=("disappear_confirmed",)))
        out.append(setting("A_ref", "reference", "", ("A",), paired=True, fams=("disappear_confirmed",)))
        return out
    raise ValueError(block)


def s4_speeds(block, sid=None):
    """Speeds of a SIM_4 block: high = 22.2 only; hc = 13.9 and 22.2 (planner r_conf 80 at 22.2); the others 8.0 and 13.9."""
    return {"high": (S.SPEED_HIGH,), "hc": (13.9, S.SPEED_HIGH), "cghc": (13.9, S.SPEED_HIGH), "cg": CG_SPEEDS}.get(block, S.SPEEDS)


def run_seed(family, v0, i):
    return (zlib.crc32(("%s|%s" % (family, v0)).encode()) % 100000) * 1000 + i


def wilson(k, n):
    if n == 0:
        return None, None
    p = k / n
    den = 1.0 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / den
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / den
    return max(0.0, centre - half), min(1.0, centre + half)


def newcombe_paired(x, y):
    """95 percent interval of mean(x) - mean(y) for paired 0/1 lists (Newcombe 1998, method 10)."""
    pairs = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    n = len(pairs)
    if n == 0:
        return None, None, None
    a = sum(1 for p, q in pairs if p and q)
    b = sum(1 for p, q in pairs if p and not q)
    c = sum(1 for p, q in pairs if q and not p)
    d = n - a - b - c
    p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n)
    l2, u2 = wilson(a + c, n)
    num = a * d - b * c
    if num > 0:
        num = max(num - n / 2.0, 0.0)
    den = (a + b) * (c + d) * (a + c) * (b + d)
    phi = num / math.sqrt(den) if den > 0 else 0.0
    diff = p1 - p2
    lo = diff - math.sqrt(max(0.0, (p1 - l1) ** 2 - 2 * phi * (p1 - l1) * (u2 - p2) + (u2 - p2) ** 2))
    hi = diff + math.sqrt(max(0.0, (u1 - p1) ** 2 - 2 * phi * (u1 - p1) * (p2 - l2) + (p2 - l2) ** 2))
    return diff, max(-1.0, lo), min(1.0, hi)


def boot_ci(values, rng, b):
    vals = [x for x in values if x is not None]
    n = len(vals)
    if n == 0:
        return None, None
    stats = sorted(sum(rng.choices(vals, k=n)) / n for _ in range(b))
    return stats[int(0.025 * (b - 1))], stats[int(0.975 * (b - 1))]


def paired_boot(x, y, rng, b):
    diffs = [p - q for p, q in zip(x, y) if p is not None and q is not None]
    n = len(diffs)
    if n == 0:
        return None, None, None, 0
    mu = sum(diffs) / n
    if all(abs(d - diffs[0]) < 1e-12 for d in diffs):
        return mu, None, None, n
    stats = sorted(sum(rng.choices(diffs, k=n)) / n for _ in range(b))
    return mu, stats[int(0.025 * (b - 1))], stats[int(0.975 * (b - 1))], n


def task(args):
    family, v0, cond, st, n_seeds, b, check = args
    limits = replace(safety.Limits(), **st["sup"])
    gcfg = replace(GuardConfig(), **st["guard"])
    pcfg = replace(PlannerConfig(), **st["planner"])
    runs, onset_errors = [], []
    t0 = time.perf_counter()
    seed_list = list(st["seed_numbers"]) if st.get("seed_numbers") else [run_seed(family, v0, i) for i in range(n_seeds)]
    for i, seed in enumerate(seed_list):
        try:
            if abs(v0 - S.SPEED_HIGH) < 1e-9 and "r_conf" not in st["planner"]:
                pcfg_i = replace(pcfg, **HIGH_PLANNER)         # SIM_4: 22.2 m/s always runs with the confirmation range 80 m
            else:
                pcfg_i = pcfg
            runs.append(pfsim.run(family, v0, seed, cond, limits, gcfg, pcfg_i,
                                  check=bool(check) and i < check, **st["run"]))
        except pfsim.OnsetError as exc:
            onset_errors.append(str(exc))
            runs.append(None)
    ok = [r for r in runs if r is not None]
    row = {"family": family, "v0": v0, "condition": cond, "setting": st["sid"], "factor": st["factor"],
           "value": st["value"], "n_seeds": len(ok), "onset_errors": len(onset_errors),
           "violations": sum(r["violations"] for r in ok), "cpu_s": round(time.perf_counter() - t0, 3),
           "guard_quality": "no guard" if cond in pfsim.NO_GUARD else "PLACEHOLDER (ASSUMPTION)"}
    rng = random.Random(zlib.crc32(("%s|%s|%s|%s" % (family, v0, cond, st["sid"])).encode()))
    hazard = family in HAZARD_FAMILIES
    for k in RATES:
        vals = [r[k] for r in ok if r.get(k) is not None]
        if (k in HAZARD_ONLY and not hazard) or not vals:
            row[k] = row[k + "_lo"] = row[k + "_hi"] = None
            row[k + "_n"] = 0
            continue
        lo, hi = wilson(sum(vals), len(vals))
        row[k], row[k + "_lo"], row[k + "_hi"], row[k + "_n"] = round(sum(vals) / len(vals), 5), round(lo, 5), round(hi, 5), len(vals)
    for k in MEANS:
        vals = [r.get(k) for r in ok if r.get(k) is not None]
        row[k] = round(sum(vals) / len(vals), 5) if vals else None
        row[k + "_n"] = len(vals)
    for k in BOOT:
        lo, hi = boot_ci([r.get(k) for r in ok], rng, b)
        row[k + "_lo"], row[k + "_hi"] = (None if lo is None else round(lo, 5)), (None if hi is None else round(hi, 5))
    for k in COUNTERS:
        vals = [r.get(k) for r in ok if r.get(k) is not None]
        row[k + "_sum"] = sum(vals) if vals else None
    for k in PAIRED:
        row["ps_" + k] = (";".join("" if (r is None or r.get(k) is None) else ("%.4f" % r[k]).rstrip("0").rstrip(".")
                                   for r in runs) if st["paired"] else None)
    return row, onset_errors[:3]


def build_tasks(mode, n_seeds, b, check, families=None, prefixes=None, seeds_fixed=False):
    tasks = []
    for st in (s3_settings(mode[3:]) if mode.startswith("s3_") else s4_settings(mode[3:]) if mode.startswith("s4_") else settings(mode)):
        if mode == "s4_fresh":
            st = dict(st, seed_numbers=FRESH_SEEDS)
        if prefixes and not any(st["sid"].startswith(p) for p in prefixes):
            continue
        n = n_seeds if (seeds_fixed or not st["seeds"]) else st["seeds"]
        for family in (st["fams"] or tuple(S.FAMILIES)):
            if families and family not in families:
                continue
            for v0 in (st.get("speeds") or (s4_speeds(mode[3:]) if mode.startswith("s4_") else S.SPEEDS)):
                for cond in st["conds"]:
                    tasks.append((family, v0, cond, st, n, b, check))
    return tasks


def timeline_rows():
    rows, ok = [], True
    for family in S.FAMILIES:
        for v0 in S.SPEEDS:
            good, r = S.timeline_check(family, v0)
            ok = ok and good
            rows += r
    return ok, rows


def read_rows(path, repair=False):
    """Rows of a results CSV as dicts with numbers converted; a half-written last line is dropped (repair=True
    rewrites the file without it and keeps the dropped text in <name>.partial_lines.txt)."""
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8", newline="") as fh:
        lines = fh.read().splitlines(keepends=True)
    if not lines:
        return []
    good, bad = [lines[0]], []
    rows = []
    header = next(csv.reader([lines[0]]))          # the file's own header (old CSVs have fewer columns than FIELDS)
    for ln in lines[1:]:
        rec = next(csv.reader([ln]), [])
        if len(rec) != len(header) or not ln.endswith(("\n", "\r")):
            bad.append(ln)
            continue
        good.append(ln)
        rows.append(dict(zip(header, rec)))
    if bad and repair:
        with open(path + ".partial_lines.txt", "a", encoding="utf-8") as fh:
            fh.writelines(x if x.endswith("\n") else x + "\n" for x in bad)
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.writelines(good)
    for r in rows:
        for k, v in list(r.items()):
            if v == "":
                r[k] = None
            elif k not in TEXT_FIELDS:
                r[k] = float(v)
    return rows


def plog(label, text):
    script = os.path.join(os.path.dirname(os.path.dirname(HERE)), "scripts", "plog.py")
    if label and os.path.isfile(script):
        subprocess.run([sys.executable, "-B", script, label, label, text], cwd=os.path.dirname(os.path.dirname(HERE)),
                       capture_output=True)


# ---------------------------------------------------------------------------------------------- report
def pct(x):
    if x is None:
        return "-"
    v = 100.0 * x
    return ("%.1f" % v) if abs(v) < 10.0 else ("%.0f" % v)


def num(x, nd=2):
    return "-" if x is None else "%.*f" % (nd, x)


def rate_ci(r, k):
    if r is None or r.get(k) is None:
        return "-"
    return "%s [%s, %s]" % (pct(r[k]), pct(r[k + "_lo"]), pct(r[k + "_hi"]))


def mean_ci(r, k, nd=2):
    if r is None or r.get(k) is None:
        return "-"
    lo, hi = r.get(k + "_lo"), r.get(k + "_hi")
    if lo is None:
        return num(r[k], nd)
    if abs(hi - lo) < 1e-12:
        return "%s (all equal)" % num(r[k], nd)
    return "%s [%s, %s]" % (num(r[k], nd), num(lo, nd), num(hi, nd))


def ps(r, k):
    s = r.get("ps_" + k) if r else None
    if not s:
        return None
    return [None if x == "" else float(x) for x in s.split(";")]


def diff_rate(rx, ry, k="collision"):
    x, y = ps(rx, k), ps(ry, k)
    if x is None or y is None:
        return "-"
    d, lo, hi = newcombe_paired(x, y)
    return "-" if d is None else "%s [%s, %s]" % (pct(d), pct(lo), pct(hi))


def diff_mean(rx, ry, k, rng, b, nd=2):
    x, y = ps(rx, k), ps(ry, k)
    if x is None or y is None:
        return "-"
    mu, lo, hi, n = paired_boot(x, y, rng, b)
    if mu is None:
        return "-"
    if lo is None:
        return "%s (identical in all %d pairs)" % (num(mu, nd), n) if abs(mu) < 1e-12 else "%s (same in all %d pairs)" % (num(mu, nd), n)
    return "%s [%s, %s]" % (num(mu, nd), num(lo, nd), num(hi, nd))


T2_COLS = (("disappear_confirmed", 13.9, "collision", "col % disappear_conf 13.9"),
           ("disappear_confirmed", 8.0, "collision", "col % disappear_conf 8"),
           ("disappear_early", 13.9, "collision", "col % disappear_early 13.9"),
           ("disappear_early", 13.9, "missed", "missed % disappear_early 13.9"),
           ("alarm_only_disappear", 13.9, "mean_speed", "alarm-only disappear 13.9 mean speed"),
           ("alarm_only_disappear", 13.9, "mrm", "alarm-only disappear 13.9 MRM %"),
           ("alarm_only_disappear", 8.0, "mean_speed", "alarm-only disappear 8 mean speed"),
           ("alarm_only_disappear", 8.0, "mrm", "alarm-only disappear 8 MRM %"),
           ("alarm_only_phantom", 13.9, "mean_speed", "alarm-only phantom 13.9 mean speed"),
           ("phantom", 13.9, "added_brake_s", "phantom 13.9 supervisor-added brake s"),
           ("phantom", 8.0, "added_brake_s", "phantom 8 supervisor-added brake s"),
           ("benign_drive", 13.9, "restrict_share", "benign drive 13.9 restriction %"),
           ("benign_drive", 13.9, "mrm", "benign drive 13.9 MRM %"),
           ("benign_drive", 8.0, "mrm", "benign drive 8 MRM %"),
           ("benign_hazard", 13.9, "mrm", "benign hazard 13.9 MRM %"),
           ("late_hazard_alarm", 13.9, "collision", "col % late hazard 13.9"),
           ("late_hazard_alarm", 8.0, "collision", "col % late hazard 8"))
PCT_KEYS = ("collision", "missed", "mrm", "takeover", "restrict_share", "evasive", "passed", "stopped")


def report(rows, mode, meta):
    idx = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in rows}
    b = 500
    rng = random.Random(20261128)
    L = ["# Sweep tables (%s)" % mode, "",
         "Cells %d; runs %d; seeds per cell %s (no-evasion block %s); CPU seconds %.0f; invariant-violation ticks %d; "
         "onset errors %d; supervisor input-fault ticks %s, clamped ticks %s, flags %s (totals over all runs)." % (
             len(rows), sum(r["n_seeds"] for r in rows), meta.get("seeds_per_cell"), meta.get("noevade_seeds"),
             sum(r["cpu_s"] for r in rows), sum(r["violations"] for r in rows), sum(r["onset_errors"] for r in rows),
             *[int(sum(r[k + "_sum"] or 0 for r in rows)) for k in COUNTERS]), "",
         "SIMULATED results under the assumptions of SIM_PLAN.md. Guard quality is a PLACEHOLDER (ASSUMPTION: TPR 0.8 "
         "per episode, FPR 0.05 per benign event, latency 0.2 s, 2 background false alarms per hour). Rates: percent "
         "with Wilson 95 percent intervals (one decimal under 10 percent). Means: percentile bootstrap, or 'all equal'. "
         "Min gap is measured only while the ego overlaps the hazard laterally, so evasion inflates it: use T4.", "",
         "## T1. Base settings by condition (A no guard; B guard logged; C restrict-only supervisor; D, D_strict, "
         "D_scoped: N22 arms outside restrict-only)", "",
         "| family | v0 | cond | collision % | missed % | min gap m (overlap only) | phantom brake s | false brake s | "
         "restriction % | takeover % | MRM % | mean speed m/s | evasive % | steer delay s |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for family in S.FAMILIES:
        for v0 in S.SPEEDS:
            for cond in ALL_CONDS:
                r = idx.get((family, v0, cond, "base"))
                if r is None:
                    continue
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    family, v0, cond, rate_ci(r, "collision"), rate_ci(r, "missed"), mean_ci(r, "min_gap", 1),
                    mean_ci(r, "phantom_brake_s"), mean_ci(r, "false_brake_s"), pct(r["restrict_share"]),
                    pct(r["takeover"]), pct(r["mrm"]), mean_ci(r, "mean_speed"), pct(r["evasive"]),
                    num(r["steer_delay_s"])))
    L += ["", "## T1p. Paired differences on the shared seeds, base settings (rate: Newcombe; mean: paired bootstrap)",
          "", "| family | v0 | comparison | collision diff % | phantom brake diff s | false brake diff s | restriction diff s |",
          "|---|---|---|---|---|---|---|"]
    for family in S.FAMILIES:
        for v0 in S.SPEEDS:
            for x, y in (("A", "C"),) + tuple(("C", d) for d in D_CONDS):
                rx, ry = idx.get((family, v0, x, "base")), idx.get((family, v0, y, "base"))
                if rx is None or ry is None:
                    continue
                L.append("| %s | %s | %s minus %s | %s | %s | %s | %s |" % (
                    family, v0, x, y, diff_rate(rx, ry) if family in HAZARD_FAMILIES else "-",
                    diff_mean(rx, ry, "phantom_brake_s", rng, b), diff_mean(rx, ry, "false_brake_s", rng, b),
                    diff_mean(rx, ry, "restrict_s", rng, b)))
    L += ["", "## T3. N22 trade-off: C against each D arm (base settings; C value -> D value)", "",
          "| family | v0 | D arm | phantom brake s | false brake s | collision % | restriction s |", "|---|---|---|---|---|---|---|"]
    for family in S.FAMILIES:
        for v0 in S.SPEEDS:
            c = idx.get((family, v0, "C", "base"))
            for d in D_CONDS:
                r = idx.get((family, v0, d, "base"))
                if c is None or r is None:
                    continue
                col = "-" if family not in HAZARD_FAMILIES else "%s -> %s" % (pct(c["collision"]), pct(r["collision"]))
                L.append("| %s | %s | %s | %s -> %s | %s -> %s | %s | %s -> %s |" % (
                    family, v0, d, num(c["phantom_brake_s"]), num(r["phantom_brake_s"]), num(c["false_brake_s"]),
                    num(r["false_brake_s"]), col, num(c["restrict_s"]), num(r["restrict_s"])))
    L += ["", "## T4. No-evasion block (planner evade off; hazard families)", "",
          "| family | v0 | cond | collision % | missed % | min gap m | impact speed m/s | collision diff vs C % |",
          "|---|---|---|---|---|---|---|---|"]
    for family in HAZARD_FAMILIES:
        for v0 in S.SPEEDS:
            c = idx.get((family, v0, "C", "noevade"))
            for cond in ("A", "C") + D_CONDS:
                r = idx.get((family, v0, cond, "noevade"))
                if r is None:
                    continue
                dv = "-" if cond == "C" or c is None else (diff_rate(r, c) if cond != "A" else diff_rate(r, c))
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    family, v0, cond, rate_ci(r, "collision"), rate_ci(r, "missed"), mean_ci(r, "min_gap", 2),
                    num(r["impact_speed"]), dv))
    L += ["", "## T5. Evasion outcomes (base settings, evade on; free left lane ASSUMED)", "",
          "| family | v0 | cond | evasive % | passed by evasion % | steer delay s | collision % with evasion | "
          "collision % without (T4) |", "|---|---|---|---|---|---|---|---|"]
    for family in HAZARD_FAMILIES:
        for v0 in S.SPEEDS:
            for cond in ("A", "C") + D_CONDS:
                r, q = idx.get((family, v0, cond, "base")), idx.get((family, v0, cond, "noevade"))
                if r is None or not r["evasive"]:
                    continue
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    family, v0, cond, pct(r["evasive"]), pct(r["passed"]), num(r["steer_delay_s"]),
                    pct(r["collision"]), "-" if q is None else pct(q["collision"])))
    L += ["", "## T6. Switch-off variants, condition C (hold off = no hold ever starts; hold short = legacy variant, hold ends one tick "
              "after it starts but restarts while the alarm lasts; cap off = every cap fraction 1.0)", "",
          "| family | v0 | variant | collision % | diff vs default C % (paired) | MRM % | mean speed m/s |",
          "|---|---|---|---|---|---|---|"]
    for family in SWITCH_FAMILIES:
        for v0 in S.SPEEDS:
            c = idx.get((family, v0, "C", "base"))
            for sid in ("base", "switch_hold_off", "switch_cap_off", "switch_both_off", "switch_hold_short", "switch_both_short"):
                r = idx.get((family, v0, "C", sid))
                if r is None:
                    continue
                L.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                    family, v0, "default" if sid == "base" else sid[7:], rate_ci(r, "collision"),
                    "-" if sid == "base" else diff_rate(r, c), pct(r["mrm"]), num(r["mean_speed"])))
    for cond in ("C",) + D_CONDS:
        sids = []
        for r in rows:
            if r["condition"] == cond and r["setting"] not in sids and r["factor"] not in ("noevade", "switch_off"):
                sids.append(r["setting"])
        if not sids:
            continue
        L += ["", "## T2 %s. Settings one at a time (and factorial), condition %s" % (cond, cond), "",
              "| setting | " + " | ".join(c[3] for c in T2_COLS) + " |", "|---|" + "---|" * len(T2_COLS)]
        for sid in sids:
            vals = []
            for fam, v0, k, _ in T2_COLS:
                rr = idx.get((fam, v0, cond, sid))
                v = None if rr is None else rr.get(k)
                vals.append(pct(v) if k in PCT_KEYS else num(v))
            L.append("| %s | %s |" % (sid, " | ".join(vals)))
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    grp = ap.add_mutually_exclusive_group(required=True)
    grp.add_argument("--quick", action="store_true")
    grp.add_argument("--full", action="store_true")
    grp.add_argument("--block", choices=tuple("s3_" + b for b in S3_BLOCKS) + tuple("s4_" + b for b in S4_BLOCKS),
                     help="SIM_3 block (s3_designs, s3_feed, s3_caps, s3_grid) or SIM_4 block (s4_fresh, s4_o2, s4_high, s4_hc)")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--seeds", type=int, default=None, help="seeds per cell for every setting (overrides blocks)")
    ap.add_argument("--families", default=None)
    ap.add_argument("--settings", default=None, help="comma list of setting-id prefixes")
    ap.add_argument("--max-cells", type=int, default=None, help="stop after this many new cells (exit code 3)")
    ap.add_argument("--check-seeds", type=int, default=5,
                    help="run safety.check_invariants on every tick of the first N seeds of every cell (0 = off)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--report-only", action="store_true")
    ap.add_argument("--plog", default=None, help="progress label for scripts/plog.py (for example SIM_2)")
    a = ap.parse_args()
    mode = a.block if a.block else ("full" if a.full else "quick")
    if a.out is None:
        if os.path.basename(HERE) not in ("P2_sim", "P2_sim3", "P2_sim4"):
            sys.exit("run sweep.py from exp/P2_sim or exp/P2_sim3 or give --out (the mirror folder gets no results folder)")
        a.out = os.path.join(HERE, "results", mode) if a.block else os.path.join(HERE, "results")
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "sweep_%s.csv" % mode)
    meta_path = os.path.join(a.out, "sweep_%s_meta.csv" % mode)
    n_seeds = a.seeds or (200 if (a.full or a.block) else 20)
    b = 1000 if (a.full or a.block) else 300
    if not a.report_only:
        ok, tl = timeline_rows()
        if not ok:
            print("TIMELINE CHECK FAILED (onset not before the decisive moment):", [r for r in tl if not r["ok"]])
            sys.exit(2)
        with open(os.path.join(a.out, "timeline.csv"), "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(tl[0].keys()))
            w.writeheader()
            w.writerows(tl)
        if os.path.isfile(path) and not a.resume:
            if not a.fresh:
                sys.exit("%s exists: use --resume to continue it or --fresh to start over (the old file is renamed)" % path)
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            os.replace(path, os.path.join(a.out, "SUPERSEDED_sweep_%s.csv.%s" % (mode, stamp)))
        done = {tuple(str(r[k]) for k in KEY) for r in read_rows(path, repair=True)}
        tasks = build_tasks(mode, n_seeds, b, a.check_seeds, a.families and a.families.split(","),
                            a.settings and a.settings.split(","), seeds_fixed=a.seeds is not None)
        todo = [t for t in tasks if (t[0], str(float(t[1])), t[2], t[3]["sid"]) not in done]
        print("mode %s: %d cells planned, %d already in %s, %d to run on %d workers" % (
            mode, len(tasks), len(tasks) - len(todo), path, len(todo), a.workers), flush=True)
        t0 = time.perf_counter()
        new = 0
        errors = []
        stopped = False
        if todo:
            new_file = not os.path.isfile(path)
            fh = open(path, "a", newline="", encoding="utf-8")
            w = csv.DictWriter(fh, fieldnames=FIELDS)
            if new_file:
                w.writeheader()
                fh.flush()
            ex = ProcessPoolExecutor(max_workers=a.workers)
            try:
                futs = [ex.submit(task, t) for t in todo]
                for fut in as_completed(futs):
                    row, errs = fut.result()
                    row = {k: row.get(k) for k in FIELDS}
                    w.writerow(row)
                    new += 1
                    fh.flush()
                    if new % 20 == 0:
                        os.fsync(fh.fileno())
                    errors += errs
                    if new % 100 == 0 or new == len(todo):
                        msg = "sweep %s: %d of %d remaining cells written (%d total planned), %.0f s" % (
                            mode, new, len(todo), len(tasks), time.perf_counter() - t0)
                        print("  " + msg, flush=True)
                        plog(a.plog, msg + "; NEXT STEP: if interrupted, rerun the same sweep.py command with --resume (mode %s)" % mode)
                    if a.max_cells and new >= a.max_cells:
                        stopped = True
                        break
            finally:
                ex.shutdown(wait=True, cancel_futures=True)
                fh.close()
        if stopped:
            print("stopped after %d new cells (--max-cells); continue with --resume" % new)
            sys.exit(3)
        wall = time.perf_counter() - t0
        rows = read_rows(path)
        meta = {"mode": mode, "cells": len(rows), "seeds_per_cell": n_seeds,
                "noevade_seeds": (n_seeds if a.seeds else (100 if a.full else n_seeds)),
                "runs": int(sum(r["n_seeds"] for r in rows)), "wall_s_last_invocation": round(wall, 1),
                "cells_this_invocation": new, "cpu_s_all_cells": round(sum(r["cpu_s"] for r in rows), 1),
                "workers": a.workers, "invariant_checked_seeds_per_cell": min(a.check_seeds, n_seeds),
                "invariant_violation_ticks": int(sum(r["violations"] for r in rows)),
                "onset_errors": int(sum(r["onset_errors"] for r in rows)), "bootstrap_resamples": b,
                "python": sys.version.split()[0], "timeline_rows": len(tl), "timeline_ok": ok}
        with open(meta_path, "w", newline="", encoding="utf-8") as fh:
            mw = csv.writer(fh)
            mw.writerow(["key", "value"])
            for k, v in meta.items():
                mw.writerow([k, v])
        print("done: %d cells (%d new), %d runs, %.1f s this invocation, invariant violation ticks %d, onset errors %d -> %s" % (
            len(rows), new, meta["runs"], wall, meta["invariant_violation_ticks"], meta["onset_errors"], path))
        if errors:
            print("ONSET ERRORS (first ones):", errors[:5])
    rows = read_rows(path)
    meta = dict(csv.reader(open(meta_path, encoding="utf-8"))) if os.path.isfile(meta_path) else {}
    with open(os.path.join(a.out, "sweep_%s_tables.md" % mode), "w", encoding="utf-8") as fh:
        if a.block and a.block.startswith("s3_"):
            import s3_report                              # SIM_3 block tables (written after the sweep code)
            fh.write(s3_report.report_block(a.block[3:], rows, meta))
        elif a.block:
            import s4_report                              # SIM_4 block tables
            fh.write(s4_report.report_block(a.block[3:], rows, meta))
        else:
            fh.write(report(rows, mode, meta))
    print("tables written from %d rows" % len(rows))
    bad = sum(r["violations"] for r in rows) + sum(r["onset_errors"] for r in rows)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
