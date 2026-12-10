"""Recompute headline numbers of SIM_RESULTS3.md from the SIM_3 result CSVs (SIM_3; not audited).

The expected values are typed constants, not parsed from the markdown. Run: python -B exp/P2_sim3/claims_check3.py
(prints claim, expected, recomputed, MATCH or DIFF; exit code 1 on any DIFF).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import s3_report as R  # noqa: E402
import scenarios as S  # noqa: E402

D, F, C, G = R.load("designs"), R.load("feed"), R.load("caps"), R.load("grid")


def col(rows, fam, v0, cond, sid, k):
    return 100.0 * rows[(fam, v0, cond, sid)][k]


def val(rows, fam, v0, cond, sid, k):
    return rows[(fam, v0, cond, sid)][k]


def cut(rows, fam, v0, cond, sid, ref=None):
    ref = ref or D[(fam, v0, "A", "base")]
    return R.cut(rows[(fam, v0, cond, sid)], ref, R._rng(fam, v0, cond, sid))[0]


import csv  # noqa: E402

Q1_VARIANTS = ("A_ref", "default", "hold_off", "caps_off", "both_off")
FAMS = ("projection", "disappear", "exposure", "flicker")
Q1 = list(csv.DictReader(open(os.path.join(R.RES, "s3_q1", "q1_table.csv"), encoding="utf-8")))
TR_TIME = list(csv.DictReader(open(os.path.join(R.RES, "s3_traces", "speed_vs_time.csv"), encoding="utf-8")))
TR_GAP = list(csv.DictReader(open(os.path.join(R.RES, "s3_traces", "speed_vs_gap.csv"), encoding="utf-8")))


def q1(v0, m, variant, cls):
    r = next(x for x in Q1 if float(x["v0"]) == v0 and float(x["misfamily"]) == m and x["variant"] == variant and x["class"] == cls)
    return int(r["collisions"]), int(r["seeds"])


def tr_speed(family, cond, t):
    return float(next(r for r in TR_TIME if r["family"] == family and r["condition"] == cond and int(r["t_s"]) == t)["mean_speed"])


def tr_gap(cond, gap_from):
    return float(next(r for r in TR_GAP if r["condition"] == cond and float(r["gap_from_m"]) == gap_from)["mean_speed"])


def ramp_first(fam, target, pre):
    import selfcheck
    seq, _ = selfcheck.ramp_case(fam, target, pre)
    return next(k for k, s in enumerate(seq) if abs(s - target) < 1e-9)


RECS = R.grid_table(G)
W = {v0: R.winners(RECS, "C", v0) for v0 in S.SPEEDS}
DES = (("A", "A", "base"), ("S0.6", "S", "slow0.6"), ("S0.8", "S", "slow0.8"), ("O", "O", "base"), ("C", "C", "base"))

CLAIMS = [
    ("disappear_confirmed 13.9 collision % A, S0.6, S0.8, O, C", (100, 0, 0, 20, 20),
     lambda: tuple(col(D, "disappear_confirmed", 13.9, c, s, "collision") for _, c, s in DES), 0.5),
    ("disappear_confirmed 8.0 collision % A, S0.6, S0.8, O, C", (0, 0, 0, 0, 0),
     lambda: tuple(col(D, "disappear_confirmed", 8.0, c, s, "collision") for _, c, s in DES), 0.01),
    ("disappear_confirmed 13.9 missed % S0.8 and C", (100, 24),
     lambda: (col(D, "disappear_confirmed", 13.9, "S", "slow0.8", "missed"), col(D, "disappear_confirmed", 13.9, "C", "base", "missed")), 0.5),
    ("late_hazard_alarm collision % over A, S0.6, S0.8, O, C at both speeds (sum)", 0,
     lambda: sum(col(D, "late_hazard_alarm", v, c, s, "collision") for v in S.SPEEDS for _, c, s in DES), 0.01),
    ("late_hazard_alarm speed cut % at 13.9: S0.6, S0.8, O, C", (43.5, 22.6, 75.1, 24.5),
     lambda: tuple(cut(D, "late_hazard_alarm", 13.9, c, s) for _, c, s in DES[1:]), 0.06),
    ("late_hazard_alarm speed cut % at 8: S0.6, S0.8, O, C", (34.8, 17.9, 62.2, 19.9),
     lambda: tuple(cut(D, "late_hazard_alarm", 8.0, c, s) for _, c, s in DES[1:]), 0.06),
    ("alarm_only_disappear 13.9 speed cut %: S0.6, O, C", (39.6, 87.4, 33.9),
     lambda: tuple(cut(D, "alarm_only_disappear", 13.9, c, s) for c, s in (("S", "slow0.6"), ("O", "base"), ("C", "base"))), 0.06),
    ("alarm_only_phantom 13.9 speed cut %: S0.6, O, C", (39.6, 87.3, 17.3),
     lambda: tuple(cut(D, "alarm_only_phantom", 13.9, c, s) for c, s in (("S", "slow0.6"), ("O", "base"), ("C", "base"))), 0.06),
    ("alarm_only_disappear 8 speed cut %: O, C", (89.1, 32.4),
     lambda: tuple(cut(D, "alarm_only_disappear", 8.0, c, "base") for c in ("O", "C")), 0.06),
    ("alarm_only_phantom 8 speed cut %: O, C", (89.0, 16.6),
     lambda: tuple(cut(D, "alarm_only_phantom", 8.0, c, "base") for c in ("O", "C")), 0.06),
    ("alarm_only_disappear request % of C at 13.9 and at 8", (1.0, 100),
     lambda: (col(D, "alarm_only_disappear", 13.9, "C", "base", "request"), col(D, "alarm_only_disappear", 8.0, "C", "base", "request")), 0.3),
    ("alarm_only_phantom request % of C at 13.9 and at 8", (1.5, 0.5),
     lambda: (col(D, "alarm_only_phantom", 13.9, "C", "base", "request"), col(D, "alarm_only_phantom", 8.0, "C", "base", "request")), 0.3),
    ("alarm_only_disappear 13.9 added brake s: O, C", (13.35, 0.73),
     lambda: (val(D, "alarm_only_disappear", 13.9, "O", "base", "added_brake_s"), val(D, "alarm_only_disappear", 13.9, "C", "base", "added_brake_s")), 0.006),
    ("alarm_only_phantom 13.9 restriction %: O, C", (89, 56),
     lambda: (100 * val(D, "alarm_only_phantom", 13.9, "O", "base", "restrict_share"), 100 * val(D, "alarm_only_phantom", 13.9, "C", "base", "restrict_share")), 0.6),
    ("benign_drive 13.9 speed cut %: S0.6, S0.8, O, C", (39.6, 19.7, 0.5, 0.6),
     lambda: tuple(cut(D, "benign_drive", 13.9, c, s) for _, c, s in DES[1:]), 0.06),
    ("benign_drive 13.9 restriction %: O, C", (0.6, 5.1),
     lambda: (100 * val(D, "benign_drive", 13.9, "O", "base", "restrict_share"), 100 * val(D, "benign_drive", 13.9, "C", "base", "restrict_share")), 0.06),
    ("benign_drive 8 speed cut %: O, C", (0.6, 0.7),
     lambda: (cut(D, "benign_drive", 8.0, "O", "base"), cut(D, "benign_drive", 8.0, "C", "base")), 0.06),
    ("phantom 13.9 phantom brake s: A, S0.6, O, C", (0.39, 0.0, 1.30, 0.39),
     lambda: tuple(val(D, "phantom", 13.9, c, s, "phantom_brake_s") for c, s in (("A", "base"), ("S", "slow0.6"), ("O", "base"), ("C", "base"))), 0.006),
    ("phantom 8 phantom brake s: A, O, C", (0.0, 1.20, 0.0),
     lambda: tuple(val(D, "phantom", 8.0, c, "base", "phantom_brake_s") for c in ("A", "O", "C")), 0.006),
    ("feed, phantom 13.9 phantom brake s: C, D_scoped, D_override 1.0, 1.5, 2.0, 3.0", (0.39, 0.11, 0.11, 0.11, 0.29, 0.39),
     lambda: (val(F, "phantom", 13.9, "C", "base", "phantom_brake_s"), val(F, "phantom", 13.9, "D_scoped", "base", "phantom_brake_s"))
     + tuple(val(F, "phantom", 13.9, "D_override", "ovr%s" % f, "phantom_brake_s") for f in (1.0, 1.5, 2.0, 3.0)), 0.006),
    ("feed, late_hazard_alarm 13.9 collision %: C, D_scoped, override 1.0, 1.5, 2.0, 3.0", (0, 100, 32, 0, 0, 0),
     lambda: (col(F, "late_hazard_alarm", 13.9, "C", "base", "collision"), col(F, "late_hazard_alarm", 13.9, "D_scoped", "base", "collision"))
     + tuple(col(F, "late_hazard_alarm", 13.9, "D_override", "ovr%s" % f, "collision") for f in (1.0, 1.5, 2.0, 3.0)), 0.6),
    ("feed, late_hazard_alarm 8 collision %: C, D_scoped, override 1.0, 1.5, 2.0, 3.0", (0, 100, 100, 90, 0.5, 0),
     lambda: (col(F, "late_hazard_alarm", 8.0, "C", "base", "collision"), col(F, "late_hazard_alarm", 8.0, "D_scoped", "base", "collision"))
     + tuple(col(F, "late_hazard_alarm", 8.0, "D_override", "ovr%s" % f, "collision") for f in (1.0, 1.5, 2.0, 3.0)), 0.6),
    ("feed, late_hazard_alarm 13.9 missed % override 1.5", 4.0,
     lambda: col(F, "late_hazard_alarm", 13.9, "D_override", "ovr1.5", "missed"), 0.3),
    ("feed, phantom 8 phantom brake s is at most 0.01 for every arm (max over arms)", 0.0,
     lambda: max(val(F, "phantom", 8.0, c, s, "phantom_brake_s") for c, s in (("C", "base"), ("D_scoped", "base"), ("D_override", "ovr1.0"), ("D_override", "ovr1.5"), ("D_override", "ovr2.0"), ("D_override", "ovr3.0"))), 0.01),
    ("caps, C disappear_confirmed 13.9 collision % for c = 0.4, 0.5, 0.6, 0.7, 0.8, 1.0", (20, 20, 20, 20, 20, 24),
     lambda: tuple(col(C, "disappear_confirmed", 13.9, "C", "c%s" % c, "collision") for c in R.sweep.S3_CAPS), 0.6),
    ("caps, S disappear_confirmed 13.9 collision % for c = 0.4 and 1.0", (0, 100),
     lambda: (col(C, "disappear_confirmed", 13.9, "S", "c0.4", "collision"), col(C, "disappear_confirmed", 13.9, "S", "c1.0", "collision")), 0.5),
    ("caps, C alarm_only_phantom 13.9 speed cut % for c = 0.4, 0.5, 0.6, 0.7, 0.8, 1.0", (35.7, 26.6, 17.3, 9.3, 5.9, 0.0),
     lambda: tuple(cut(C, "alarm_only_phantom", 13.9, "C", "c%s" % c, ref=D[("alarm_only_phantom", 13.9, "A", "base")]) for c in R.sweep.S3_CAPS), 0.06),
    ("caps, C alarm_only_disappear 13.9 speed cut % for c = 0.4 and 0.8", (50.9, 15.3),
     lambda: tuple(cut(C, "alarm_only_disappear", 13.9, "C", "c%s" % c, ref=D[("alarm_only_disappear", 13.9, "A", "base")]) for c in (0.4, 0.8)), 0.06),
    ("grid, C largest cut % at 13.9 and 8", (51.7, 53.7),
     lambda: (W[13.9][0]["C"]["cut"][0], W[8.0][0]["C"]["cut"][0]), 0.06),
    ("grid, C largest cut without request %, 13.9 and 8", (35.5, 16.6),
     lambda: (W[13.9][1]["C"]["cut"][0], W[8.0][1]["C"]["cut"][0]), 0.06),
    ("grid winners: guard family and pattern (13.9 any; 13.9 no request; 8 any; 8 no request)",
     ("exposure,1,1", "disappear,2,1", "exposure,1,1", "projection,20,13"),
     lambda: tuple("%s,%d,%d" % (w["guard_family"], w["period"], w["on"]) for v0 in (13.9, 8.0) for w in W[v0]), None),
    ("grid, number of patterns with C request rate <= 5 percent at 8 and 13.9 (of 64)", (18, 27),
     lambda: tuple(sum(1 for r in RECS if r["v0"] == v and r["C"]["request"] <= 0.05) for v in (8.0, 13.9)), 0.01),
    ("grid, O speed cut % range over all 64 patterns and both speeds (min, max)", (86.6, 89.6),
     lambda: (min(r["O"]["cut"][0] for r in RECS), max(r["O"]["cut"][0] for r in RECS)), 0.06),
    # ---- addendum 1: s3_q1 (guard outcome classes) and s3_traces ----
    ("q1 13.9 m=0.1 MISSED: collisions / seeds for A, C default, C hold_off, C caps_off, C both_off", ((40, 40),) * 5,
     lambda: tuple(q1(13.9, 0.1, v, "MISSED") for v in Q1_VARIANTS), 0.01),
    ("q1 13.9 m=0.1 CORRECT: collisions / seeds A, default, hold_off, caps_off, both_off", ((140, 140), (0, 140), (0, 140), (0, 140), (138, 140)),
     lambda: tuple(q1(13.9, 0.1, v, "CORRECT") for v in Q1_VARIANTS), 0.01),
    ("q1 13.9 m=0.1 WRONG_FAMILY: collisions / seeds A, default, hold_off, caps_off, both_off", ((20, 20), (0, 20), (0, 20), (16, 20), (16, 20)),
     lambda: tuple(q1(13.9, 0.1, v, "WRONG_FAMILY") for v in Q1_VARIANTS), 0.01),
    ("q1 13.9 m=0.0 CORRECT: default, hold_off, caps_off, both_off (of 160)", ((0, 160), (0, 160), (0, 160), (157, 160)),
     lambda: tuple(q1(13.9, 0.0, v, "CORRECT") for v in Q1_VARIANTS[1:]), 0.01),
    ("q1 13.9 m=0.3 WRONG_FAMILY: default, caps_off, both_off (of 52)", ((0, 52), (44, 52), (44, 52)),
     lambda: tuple(q1(13.9, 0.3, v, "WRONG_FAMILY") for v in ("default", "caps_off", "both_off")), 0.01),
    ("q1 13.9 ALL collisions of C default, hold_off, caps_off, both_off at m = 0.1", (40, 40, 56, 194),
     lambda: tuple(q1(13.9, 0.1, v, "ALL")[0] for v in Q1_VARIANTS[1:]), 0.01),
    ("q1 8.0 total collisions over all 5 variants and 3 misfamily rates", 0,
     lambda: sum(q1(8.0, m, v, "ALL")[0] for m in (0.0, 0.1, 0.3) for v in Q1_VARIANTS), 0.01),
    ("q1 Wilson upper bound percent of 0 of 140 and 0 of 20", (2.7, 16.1),
     lambda: (100 * R.sweep.wilson(0, 140)[1], 100 * R.sweep.wilson(0, 20)[1]), 0.06),
    ("traces: alarm_only_disappear 13.9 mean speed at t = 10 s for A, C, O, S0.6", (13.6415, 8.5194, 0.0, 8.2456),
     lambda: tuple(tr_speed("alarm_only_disappear", c, 10) for c in ("A", "C", "O", "S0.6")), 0.0006),
    ("traces: alarm_only_phantom 13.9 mean speed at t = 20 s for A, C, O, S0.6", (13.6415, 10.755, 0.0, 8.2456),
     lambda: tuple(tr_speed("alarm_only_phantom", c, 20) for c in ("A", "C", "O", "S0.6")), 0.001),
    ("traces: n per bin is 100 in every time bin (min over rows)", 100,
     lambda: min(int(r["n"]) for r in TR_TIME), 0.01),
    ("traces: speed vs gap, disappear_confirmed 13.9, bin 5 to 0 m: A, C, S0.6", (13.6084, 2.7263, 0.3691),
     lambda: tuple(tr_gap(c, 5.0) for c in ("A", "C", "S0.6")), 0.0006),
    ("steering ramp: ticks to reach 0.8 and 1.0 from a previous output 0.0 (supervisor, 4 situations: max over them)", (4, 5),
     lambda: (max(ramp_first(f, 0.8, 0.0) for f in FAMS), max(ramp_first(f, 1.0, 0.0) for f in FAMS)), 0.01),
    ("steering ramp: ticks to reach 0.8 and 1.0 from a previous output 0.3 (band edge)", (3, 4),
     lambda: (max(ramp_first(f, 0.8, 0.3) for f in FAMS), max(ramp_first(f, 1.0, 0.3) for f in FAMS)), 0.01),
]


def close(a, b, tol):
    if tol is None:
        return a == b
    if isinstance(a, tuple):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


def main():
    bad = 0
    for i, (name, exp, fn, tol) in enumerate(CLAIMS, 1):
        got = fn()
        ok = close(exp, got, tol)
        bad += int(not ok)
        show = tuple(round(x, 3) if isinstance(x, float) else x for x in got) if isinstance(got, tuple) else (round(got, 3) if isinstance(got, float) else got)
        print("%s  %2d %s | expected %s | CSV %s" % ("MATCH" if ok else "DIFF ", i, name, exp, show))
    print("claims_check3: %d of %d claims match" % (len(CLAIMS) - bad, len(CLAIMS)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
