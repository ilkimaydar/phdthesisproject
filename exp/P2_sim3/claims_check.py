"""Recompute SELECTED claims of SIM_RESULTS.md from the result CSVs (SIM_2; added after audit S1; extended after audit S2).

The expected values are typed constants below, not parsed from the markdown, and the list covers a subset of the numbers of
SIM_RESULTS.md (audit S2 finding M3). Claims 22 to 27 read the switch-off re-run in results/s2_switchoff.

Run: python -B exp/P2_sim/claims_check.py   (prints claim, value in the text, value from the CSV, MATCH or not; exit 1
if a current claim does not match). Two claims of the version before the audit are included as RETRACTED claims: the
CSV contradicts them, and SIM_RESULTS.md no longer makes them.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sweep  # noqa: E402  (read_rows, newcombe_paired)

RES = os.path.join(HERE, "results")
FULL = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in sweep.read_rows(os.path.join(RES, "sweep_full.csv"))}
QUICK = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in sweep.read_rows(os.path.join(RES, "sweep_quick.csv"))}
S2 = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in sweep.read_rows(os.path.join(RES, "s2_switchoff", "sweep_full.csv"))}


def v(fam, v0, cond, sid, key, src=FULL):
    return src[(fam, float(v0), cond, sid)][key]


def paired_rate(fam, v0, cx, cy, sid="base", sy=None):
    x = sweep.ps(FULL[(fam, float(v0), cx, sid)], "collision")
    y = sweep.ps(FULL[(fam, float(v0), cy, sy or sid)], "collision")
    return sweep.newcombe_paired(x, y)


def paired_mean(fam, v0, cx, cy, key):
    x = sweep.ps(FULL[(fam, float(v0), cx, "base")], key)
    y = sweep.ps(FULL[(fam, float(v0), cy, "base")], key)
    d = [p - q for p, q in zip(x, y) if p is not None and q is not None]
    return sum(d) / len(d)


HAZ = sweep.HAZARD_FAMILIES
CLAIMS = [
    ("disappear_confirmed 13.9: collision % A / C (base)", (100, 20),
     lambda: (100 * v("disappear_confirmed", 13.9, "A", "base", "collision"), 100 * v("disappear_confirmed", 13.9, "C", "base", "collision")), 0.5),
    ("disappear_confirmed 13.9: paired A minus C collision difference % (Newcombe)", (80, 74, 85),
     lambda: tuple(100 * x for x in paired_rate("disappear_confirmed", 13.9, "A", "C")), 0.6),
    ("disappear_confirmed 13.9, C: collision % at guard TPR 0.6 / 0.95", (44, 4.5),
     lambda: (100 * v("disappear_confirmed", 13.9, "C", "guard_tpr=0.6", "collision"), 100 * v("disappear_confirmed", 13.9, "C", "guard_tpr=0.95", "collision")), 0.5),
    ("disappear_confirmed 13.9, C, ORIGINAL sweep (legacy variants, the hold restarts while the alarm lasts): collision % default / hold short / cap off / both short", (20, 20, 28, 58),
     lambda: tuple(100 * v("disappear_confirmed", 13.9, "C", s, "collision") for s in ("base", "switch_hold_off", "switch_cap_off", "switch_both_off")), 0.6),
    ("disappear_confirmed 13.9, C: collision % with cap_disappear 1.0 / cap_phantom 1.0 / cap_flicker 1.0", (20, 23.5, 23.5),
     lambda: tuple(100 * v("disappear_confirmed", 13.9, "C", s, "collision") for s in ("cap_disappear=1.0", "cap_phantom=1.0", "cap_flicker=1.0")), 0.6),
    ("disappear_confirmed 13.9, C: collision % posted limit 1.0 / 1.2 / 1.5 x cruise", (20, 23, 27),
     lambda: tuple(100 * v("disappear_confirmed", 13.9, "C", s, "collision") for s in ("base", "limit_factor=1.2", "limit_factor=1.5")), 0.6),
    ("phantom 13.9: phantom-brake brake-s C / D / D_strict / D_scoped", (0.39, 0.39, 0.39, 0.11),
     lambda: tuple(v("phantom", 13.9, c, "base", "phantom_brake_s") for c in ("C", "D", "D_strict", "D_scoped")), 0.006),
    ("phantom 13.9: paired C minus D_scoped phantom-brake reduction brake-s", 0.27,
     lambda: paired_mean("phantom", 13.9, "C", "D_scoped", "phantom_brake_s"), 0.006),
    ("phantom 13.9: false-brake brake-s C / D_scoped; restriction s C / D_scoped", (0.73, 0.48, 0.13, 1.47),
     lambda: (v("phantom", 13.9, "C", "base", "false_brake_s"), v("phantom", 13.9, "D_scoped", "base", "false_brake_s"),
              v("phantom", 13.9, "C", "base", "restrict_s"), v("phantom", 13.9, "D_scoped", "base", "restrict_s")), 0.006),
    ("late_hazard_alarm: collision % D / D_strict / D_scoped at 13.9 then at 8", (0, 100, 100, 0, 6.5, 100),
     lambda: tuple(100 * v("late_hazard_alarm", s, c, "base", "collision") for s in (13.9, 8.0) for c in ("D", "D_strict", "D_scoped")), 0.3),
    ("late_hazard_alarm: D_scoped impact speed m/s at 13.9 / 8 (base, evasion on)", (8.2, 4.4),
     lambda: (v("late_hazard_alarm", 13.9, "D_scoped", "base", "impact_speed"), v("late_hazard_alarm", 8.0, "D_scoped", "base", "impact_speed")), 0.06),
    ("no-evasion block: A collisions in hazard families other than disappear_confirmed 13.9 (count of non-zero cells)", 0,
     lambda: sum(1 for f in HAZ for s in (8.0, 13.9) if not (f == "disappear_confirmed" and s == 13.9) and v(f, s, "A", "noevade", "collision") > 0), 0),
    ("no-evasion block: min gap m A disappear_early 13.9 / A late_hazard 13.9 / C late_hazard 13.9", (2.30, 2.45, 3.88),
     lambda: (v("disappear_early", 13.9, "A", "noevade", "min_gap"), v("late_hazard_alarm", 13.9, "A", "noevade", "min_gap"),
              v("late_hazard_alarm", 13.9, "C", "noevade", "min_gap")), 0.006),
    ("base and no-evasion: collision rate unchanged by evasion in every hazard cell of A, C and the D arms (count of differing cells, |diff| > 0.03)", 0,
     lambda: sum(1 for f in HAZ for s in (8.0, 13.9) for c in ("A", "C", "D", "D_strict", "D_scoped")
                 if abs(v(f, s, c, "base", "collision") - v(f, s, c, "noevade", "collision")) > 0.03), 0),
    ("alarm-only disappear, C: mean speed A / C at 13.9; MRM % C at 13.9; mean speed C at 8; MRM % C at 8", (13.65, 9.02, 0, 5.35, 100),
     lambda: (v("alarm_only_disappear", 13.9, "A", "base", "mean_speed"), v("alarm_only_disappear", 13.9, "C", "base", "mean_speed"),
              100 * v("alarm_only_disappear", 13.9, "C", "base", "mrm"), v("alarm_only_disappear", 8.0, "C", "base", "mean_speed"),
              100 * v("alarm_only_disappear", 8.0, "C", "base", "mrm")), 0.006),
    ("alarm-only disappear, C: MRM % at 13.9 and 8 for hold_max 3 / hold_distance 60 / escalate 2", (100, 100, 100, 100, 100, 100),
     lambda: tuple(100 * v("alarm_only_disappear", s, "C", sid, "mrm") for sid in ("hold_max_seconds=3.0", "hold_distance_m=60.0", "hold_escalate_count=2") for s in (13.9, 8.0)), 0.01),
    ("benign drive 13.9, C: MRM % at FPR 0.01 / 0.05 / 0.15", (2.0, 11.5, 23),
     lambda: tuple(100 * v("benign_drive", 13.9, "C", s, "mrm") for s in ("guard_fpr=0.01", "base", "guard_fpr=0.15")), 0.6),
    ("phantom, C: supervisor-added brake brake-s at floor 0.2 / 0.3 / 0.5, 13.9 then 8", (0.011, 0.019, 0.030, 0.023, 0.095, 0.100),
     lambda: tuple(v("phantom", s, "C", sid, "added_brake_s") for s in (13.9, 8.0) for sid in ("brake_floor_max=0.2", "base", "brake_floor_max=0.5")), 0.006),
    ("all full cells: invariant-violation ticks, onset errors, supervisor input-fault and clamped ticks", (0, 0, 0, 0),
     lambda: (sum(r["violations"] for r in FULL.values()), sum(r["onset_errors"] for r in FULL.values()),
              sum(r["sup_input_fault_ticks_sum"] or 0 for r in FULL.values()), sum(r["sup_clamped_ticks_sum"] or 0 for r in FULL.values())), 0),
    ("A and C at 8 m/s: collisions in any family and setting (count of non-zero cells)", 0,
     lambda: sum(1 for k, r in FULL.items() if k[1] == 8.0 and k[2] in ("A", "C") and (r["collision"] or 0) > 0), 0),
    ("quick versus full: largest difference of a base collision rate", "<= 0.15",
     lambda: max(abs((r["collision"] or 0) - (FULL[k]["collision"] or 0)) for k, r in QUICK.items() if k[3] == "base" and k in FULL), None),
    ("S2 re-run, disappear_confirmed 13.9, C: collision % default / hold OFF / caps OFF / hold and caps OFF", (20, 20, 28, 97),
     lambda: tuple(100 * v("disappear_confirmed", 13.9, "C", s, "collision", S2) for s in ("base", "switch_hold_off", "switch_cap_off", "switch_both_off")), 0.6),
    ("S2 re-run, disappear_confirmed 13.9, C: paired difference in points against the default for hold OFF / caps OFF / both OFF (Newcombe)", (0.0, 8.0, 77.0),
     lambda: tuple(100 * sweep.newcombe_paired(sweep.ps(S2[("disappear_confirmed", 13.9, "C", s)], "collision"), sweep.ps(S2[("disappear_confirmed", 13.9, "C", "base")], "collision"))[0]
                   for s in ("switch_hold_off", "switch_cap_off", "switch_both_off")), 0.6),
    ("S2 re-run: collisions in disappear_early (both speeds) and disappear_confirmed 8 m/s over all six variants (count of non-zero cells)", 0,
     lambda: sum(1 for f, s in (("disappear_early", 13.9), ("disappear_early", 8.0), ("disappear_confirmed", 8.0)) for sid in
                 ("base", "switch_hold_off", "switch_cap_off", "switch_both_off", "switch_hold_short", "switch_both_short") if S2[(f, s, "C", sid)]["collision"] > 0), 0),
    ("S2 re-run: holds started per run in the hold-OFF variants (largest over the 8 cells)", 0,
     lambda: max(S2[(f, s, "C", sid)]["holds_started"] for f in ("disappear_confirmed", "disappear_early") for s in (13.9, 8.0) for sid in ("switch_hold_off", "switch_both_off")), 0),
    ("S2 re-run regression: base cells of the re-run against the same cells of the original sweep (count of differing values among collision, mean speed, min gap, phantom brake, holds started)", 0,
     lambda: sum(1 for (f, s, c, sid), r in S2.items() if sid == "base" for k in ("collision", "mean_speed", "min_gap", "phantom_brake_s", "holds_started")
                 if (r[k] is None) != (FULL[(f, s, c, sid)][k] is None) or (r[k] is not None and abs(r[k] - FULL[(f, s, c, sid)][k]) > 1e-9)), 0),
    ("S2 re-run: legacy variants reproduce the original rows: collision % default / hold short / caps off / both short at disappear_confirmed 13.9", (20, 20, 28, 58),
     lambda: tuple(100 * v("disappear_confirmed", 13.9, "C", s, "collision", S2) for s in ("base", "switch_hold_short", "switch_cap_off", "switch_both_short")), 0.6),
]
RETRACTED = [
    ("RETRACTED (pre-audit text): at 8 m/s no family produced a collision in ANY condition (largest collision rate at 8 m/s)", 0,
     lambda: max((r["collision"] or 0) for k, r in FULL.items() if k[1] == 8.0 and k[3] == "base")),
    ("RETRACTED (pre-audit text): A avoids collision ONLY by evasion in disappear_early and late_hazard 13.9 (A collision % without evasion)",
     "100 expected if true", lambda: (100 * v("disappear_early", 13.9, "A", "noevade", "collision"), 100 * v("late_hazard_alarm", 13.9, "A", "noevade", "collision"))),
]


def close(text, value, tol):
    if tol is None:
        return value <= 0.15
    if isinstance(text, tuple):
        return len(text) == len(value) and all(abs(a - b) <= tol + 1e-9 for a, b in zip(text, value))
    return abs(text - value) <= tol + 1e-9


def fmt(x):
    if isinstance(x, tuple):
        return "(" + ", ".join("%.4g" % y for y in x) + ")"
    return "%.4g" % x if isinstance(x, float) else str(x)


def main():
    bad = 0
    for i, (claim, text, fn, tol) in enumerate(CLAIMS, 1):
        value = fn()
        ok = close(text, value, tol)
        bad += 0 if ok else 1
        print("%2d %-5s %s | text %s | CSV %s" % (i, "MATCH" if ok else "DIFF", claim, fmt(text), fmt(value)))
    for claim, text, fn in RETRACTED:
        print("   CONTRADICTED %s | old text %s | CSV %s" % (claim, fmt(text), fmt(fn())))
    print("claims: %d of %d match; %d retracted claims shown as contradicted" % (len(CLAIMS) - bad, len(CLAIMS), len(RETRACTED)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
