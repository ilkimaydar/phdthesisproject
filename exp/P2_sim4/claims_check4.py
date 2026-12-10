"""Recompute headline numbers of SIM_RESULTS4.md from the SIM_4 result CSVs (SIM_4; not audited).

The expected values are typed constants, not parsed from the markdown. Run: python -B exp/P2_sim4/claims_check4.py
(prints claim, expected, recomputed, MATCH or DIFF; exit code 1 on any DIFF).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import s4_report as R  # noqa: E402
import s3_report as R3  # noqa: E402
import scenarios as S  # noqa: E402
import sweep  # noqa: E402

F, O2, H, HC = R.load("fresh"), R.load("o2"), R.load("high"), R.load("hc")
CG, CGH = R.load("cg"), R.load("cghc")
D3, G3 = R3.load("designs"), R3.load("grid")
FT = R.fresh_table(F)
CURSE = R.curse(F)          # order: 8.0 largest, 8.0 request-free, 13.9 largest, 13.9 request-free
HV = S.SPEED_HIGH
ALL_HIGH = (("A", "base"), ("S", "slow0.6"), ("S", "slow0.8"), ("O", "base"), ("O2", "base"), ("C", "base"), ("D_scoped", "base"),
            ("D_override", "ovr2.0"))


def pct(rows, key, k):
    return 100.0 * rows[key][k]


def cut(rows, fam, v0, cond, sid, ref):
    return R3.cut(rows[(fam, v0, cond, sid)], ref, R3._rng(fam, v0, cond, sid, "claims"))[0]


def hcn(v0, L, d, name):
    return round(R.hc_cell(HC, v0, L, d, name)["collision"] * 200)


def hcc(v0, L, d):
    return tuple(hcn(v0, L, d, n) for n in R.HC_NAMES)


def hw(v0, L, d, a, b):
    t = R.hc_diff(R.hc_cell(HC, v0, L, d, a), R.hc_cell(HC, v0, L, d, b))
    return 100.0 * (t[2] - t[1]) / 2.0


def fresh_winners(v0):
    cells = sorted((FT[(f, v0)] for f in sweep.FRESH_FAMILIES), key=lambda r: -r["C"]["cut"][0])
    ok = [r for r in cells if r["C"]["request"] <= 0.05]
    return tuple(c["family"].replace("alarm_grid_", "") for c in (cells[0], ok[0]))


def grid_o2(v0):
    cuts = [R3.cut(O2[(f, v0, "O2", "base")], G3[(f, v0, "A", "base")], R3._rng(f, v0, "O2", "claims"))[0] for f in sweep.S3_GRID_FAMILIES]
    return min(cuts), max(cuts), sum(1 for c in cuts if c < 1.0)


CLAIMS = [
    ("fresh: C speed cut % of the winners (8.0 largest, 8.0 request-free, 13.9 largest, 13.9 request-free), seeds 10001-10200", (53.7, 16.6, 51.7, 35.55),
     lambda: tuple(r["fresh"][0] for r in CURSE), 0.06),
    ("fresh: the same winners on the original s3_grid seeds (100 seeds)", (53.7, 16.6, 51.7, 35.5),
     lambda: tuple(r["orig"][0] for r in CURSE), 0.06),
    ("winner's curse: original minus fresh cut (percentage points) of the four winners", (-0.02, -0.03, -0.02, -0.01),
     lambda: tuple(r["diff"] for r in CURSE), 0.006),
    ("winner's curse: C request % original and fresh of the two request-free winners (8.0: orig, fresh; 13.9: orig, fresh)", (1.0, 4.0, 1.0, 4.0),
     lambda: (100 * CURSE[1]["orig_request"], 100 * CURSE[1]["fresh_request"], 100 * CURSE[3]["orig_request"], 100 * CURSE[3]["fresh_request"]), 0.06),
    ("fresh: winners chosen on the fresh seeds by the same rule (13.9 largest and request-free; 8.0 largest and request-free)",
     ("exposure_1_1", "disappear_2_1", "exposure_1_1", "projection_20_13"),
     lambda: fresh_winners(13.9) + fresh_winners(8.0), None),
    ("fresh: exposure (1,1) cut % for C, O, O2 at 13.9", (51.73, 87.66, 87.33),
     lambda: tuple(FT[("alarm_grid_exposure_1_1", 13.9)][c]["cut"][0] for c in ("C", "O", "O2")), 0.06),
    ("fresh: exposure (1,1) cut % for C, O, O2 at 8.0", (53.71, 89.53, 89.2),
     lambda: tuple(FT[("alarm_grid_exposure_1_1", 8.0)][c]["cut"][0] for c in ("C", "O", "O2")), 0.06),
    ("fresh: disappear (2,1) O2 cut % at 13.9 and 8.0", (2.56, 2.65),
     lambda: (FT[("alarm_grid_disappear_2_1", 13.9)]["O2"]["cut"][0], FT[("alarm_grid_disappear_2_1", 8.0)]["O2"]["cut"][0]), 0.06),
    ("fresh: number of the 16 exposure patterns with C request rate <= 5 percent at 8.0 and 13.9", (0, 0),
     lambda: tuple(sum(1 for f in sweep.FRESH_FAMILIES if f.startswith("alarm_grid_exposure") and FT[(f, v)]["C"]["request"] <= 0.05) for v in (8.0, 13.9)), 0.01),
    ("O2: disappear_confirmed 13.9 collision % O2 (and the O, C values of s3)", (20, 20, 20),
     lambda: (pct(O2, ("disappear_confirmed", 13.9, "O2", "base"), "collision"), pct(D3, ("disappear_confirmed", 13.9, "O", "base"), "collision"),
              pct(D3, ("disappear_confirmed", 13.9, "C", "base"), "collision")), 0.5),
    ("O2: collisions over late_hazard_alarm and disappear_confirmed at 8.0 and late_hazard_alarm at 13.9 (sum of rates %)", 0,
     lambda: sum(pct(O2, (f, v, "O2", "base"), "collision") for f, v in (("disappear_confirmed", 8.0), ("late_hazard_alarm", 8.0), ("late_hazard_alarm", 13.9))), 0.01),
    ("O2: alarm_only_disappear speed cut % at 13.9 and 8.0", (1.2, 0.4),
     lambda: tuple(cut(O2, "alarm_only_disappear", v, "O2", "base", D3[("alarm_only_disappear", v, "A", "base")]) for v in (13.9, 8.0)), 0.06),
    ("O2: alarm_only_phantom speed cut % at 13.9 and 8.0", (87.0, 88.6),
     lambda: tuple(cut(O2, "alarm_only_phantom", v, "O2", "base", D3[("alarm_only_phantom", v, "A", "base")]) for v in (13.9, 8.0)), 0.06),
    ("O2: phantom brake s at 13.9 and 8.0", (1.28, 1.15),
     lambda: tuple(O2[("phantom", v, "O2", "base")]["phantom_brake_s"] for v in (13.9, 8.0)), 0.006),
    ("O2: benign_drive speed cut % at 13.9 and 8.0; restriction % at 13.9", (0.5, 0.6, 0.6),
     lambda: (cut(O2, "benign_drive", 13.9, "O2", "base", D3[("benign_drive", 13.9, "A", "base")]),
              cut(O2, "benign_drive", 8.0, "O2", "base", D3[("benign_drive", 8.0, "A", "base")]),
              100 * O2[("benign_drive", 13.9, "O2", "base")]["restrict_share"]), 0.06),
    ("O2: grid speed cut % (smallest, largest, patterns below 1 percent) at 13.9", (-0.0, 87.3, 29),
     lambda: grid_o2(13.9), 0.06),
    ("O2: grid speed cut % (smallest, largest, patterns below 1 percent) at 8.0", (-0.0, 89.2, 24),
     lambda: grid_o2(8.0), 0.06),
    ("22.2: disappear_confirmed collision % A, S0.6, S0.8, O, O2, C, D_scoped, D_override2.0", (98, 0, 0, 20, 20, 20, 20, 20),
     lambda: tuple(pct(H, ("disappear_confirmed", HV, c, s), "collision") for c, s in ALL_HIGH), 0.6),
    ("22.2: late_hazard_alarm collision % for the same eight designs", (0, 0, 0, 0, 0, 0, 100, 0),
     lambda: tuple(pct(H, ("late_hazard_alarm", HV, c, s), "collision") for c, s in ALL_HIGH), 0.6),
    ("22.2: disappear_confirmed missed % A, C, D_scoped", (100, 38, 28),
     lambda: tuple(pct(H, ("disappear_confirmed", HV, c, s), "missed") for c, s in (("A", "base"), ("C", "base"), ("D_scoped", "base"))), 0.6),
    ("22.2: phantom brake s A, S0.8, O, O2, C, D_scoped, D_override2.0", (1.03, 0.22, 1.40, 1.39, 1.02, 0.32, 1.05),
     lambda: tuple(H[("phantom", HV, c, s)]["phantom_brake_s"] for c, s in (("A", "base"), ("S", "slow0.8"), ("O", "base"), ("O2", "base"), ("C", "base"), ("D_scoped", "base"), ("D_override", "ovr2.0"))), 0.006),
    ("22.2: alarm_only_disappear speed cut % S0.6, O, O2, C", (39.3, 85.1, 0.6, 32.6),
     lambda: tuple(cut(H, "alarm_only_disappear", HV, c, s, H[("alarm_only_disappear", HV, "A", "base")]) for c, s in (("S", "slow0.6"), ("O", "base"), ("O2", "base"), ("C", "base"))), 0.06),
    ("22.2: alarm_only_phantom speed cut % O, O2, C and C request %", (85.1, 84.7, 22.2, 1.0),
     lambda: tuple(cut(H, "alarm_only_phantom", HV, c, "base", H[("alarm_only_phantom", HV, "A", "base")]) for c in ("O", "O2", "C"))
     + (pct(H, ("alarm_only_phantom", HV, "C", "base"), "request"),), 0.06),
    ("22.2: benign_drive speed cut % S0.6, S0.8, O, C and C restriction %", (39.3, 19.5, 0.4, 0.7, 5.1),
     lambda: tuple(cut(H, "benign_drive", HV, c, s, H[("benign_drive", HV, "A", "base")]) for c, s in (("S", "slow0.6"), ("S", "slow0.8"), ("O", "base"), ("C", "base")))
     + (100 * H[("benign_drive", HV, "C", "base")]["restrict_share"],), 0.06),
    ("hold vs caps 13.9, collisions of 200 for default, hold OFF, caps OFF, both OFF: latency 0.2 s dropout 0.05", (0, 0, 0, 197),
     lambda: hcc(13.9, 4, 0.05), 0.01),
    ("hold vs caps 13.9, latency 1.0 s dropout 0.3", (1, 159, 199, 200), lambda: hcc(13.9, 20, 0.3), 0.01),
    ("hold vs caps 13.9, latency 1.0 s dropout 0.05", (1, 3, 199, 200), lambda: hcc(13.9, 20, 0.05), 0.01),
    ("hold vs caps 22.2, latency 0.2 s dropout 0.05", (0, 0, 16, 30), lambda: hcc(HV, 4, 0.05), 0.01),
    ("hold vs caps 22.2, latency 1.0 s dropout 0.05", (16, 16, 77, 86), lambda: hcc(HV, 20, 0.05), 0.01),
    ("hold vs caps 22.2, latency 1.0 s dropout 0.3", (16, 23, 78, 125), lambda: hcc(HV, 20, 0.3), 0.01),
    ("hold vs caps: half-width (percentage points) of hold OFF - default at 13.9 (0.2 s, 0.05) and 13.9 (1.0 s, 0.3)", (1.88, 5.78),
     lambda: (hw(13.9, 4, 0.05, "hold_off", "default"), hw(13.9, 20, 0.3, "hold_off", "default")), 0.01),
    ("hold vs caps: half-width of caps OFF - default at 22.2 (0.2 s, 0.05) and (1.0 s, 0.05)", (4.08, 6.48),
     lambda: (hw(HV, 4, 0.05, "caps_off", "default"), hw(HV, 20, 0.05, "caps_off", "default")), 0.01),
    ("hold vs caps 22.2 (0.2 s, 0.3): hold OFF - default difference % and its lower bound %", (6.5, 3.2),
     lambda: tuple(100 * x for x in R.hc_diff(R.hc_cell(HC, HV, 4, 0.3, "hold_off"), R.hc_cell(HC, HV, 4, 0.3, "default"))[:2]), 0.1),
    # ---- addendum 1: CG (persistence gate), blocks s4_cg and s4_cghc ----
    ("CG: disappear_confirmed collisions of 200 for C, CG k=3, CG k=6 at 13.9, 8.0, 22.2", ((40, 40, 42), (0, 0, 0), (40, 40, 40)),
     lambda: tuple(tuple(round(CG[("disappear_confirmed", v, c, s)]["collision"] * 200) for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6"))) for v in (13.9, 8.0, R.S.SPEED_HIGH)), 0.01),
    ("CG: paired CG k=3 minus C collision difference (points) and its Newcombe bounds at 13.9 and 22.2", (0.0, -1.5, 1.5, 0.0, -1.5, 1.5),
     lambda: tuple(100 * x for v in (13.9, R.S.SPEED_HIGH) for x in sweep.newcombe_paired(sweep.ps(CG[("disappear_confirmed", v, "CG", "k3")], "collision"),
                                                                                     sweep.ps(CG[("disappear_confirmed", v, "C", "base")], "collision"))), 0.06),
    ("CG: collisions by guard draw at 13.9 (MISSED, WRONG_FAMILY, CORRECT) for C, CG k=3, CG k=6", ((40, 0, 0), (40, 0, 0), (40, 2, 0)),
     lambda: tuple(tuple(R.class_split(CG, 13.9, None)[lab].get(c, (0, 0))[1] for c in ("MISSED", "WRONG_FAMILY", "CORRECT")) for lab in ("C", "CG k=3", "CG k=6")), 0.01),
    ("CG: alarm_only_disappear speed cut % C at 13.9, 8.0, 22.2", (33.9, 32.4, 32.6),
     lambda: tuple(cut(CG, "alarm_only_disappear", v, "C", "base", CG[("alarm_only_disappear", v, "A", "base")]) for v in (13.9, 8.0, HV)), 0.06),
    ("CG: alarm_only_disappear speed cut % CG k=3 at 13.9, 8.0, 22.2", (0.1, 0.1, 0.0),
     lambda: tuple(cut(CG, "alarm_only_disappear", v, "CG", "k3", CG[("alarm_only_disappear", v, "A", "base")]) for v in (13.9, 8.0, HV)), 0.06),
    ("CG: alarm_only_disappear request % C and CG k=3 at 13.9, 8.0, 22.2", (1.0, 100, 100, 1.0, 1.5, 0.0),
     lambda: tuple(pct(CG, ("alarm_only_disappear", v, c, s), "request") for c, s in (("C", "base"), ("CG", "k3")) for v in (13.9, 8.0, HV)), 0.06),
    ("CG: alarm_only_phantom speed cut % C, CG k=3, CG k=6 at 13.9", (17.3, 10.4, 5.7),
     lambda: tuple(cut(CG, "alarm_only_phantom", 13.9, c, s, CG[("alarm_only_phantom", 13.9, "A", "base")]) for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6"))), 0.06),
    ("CG: alarm_only_phantom speed cut % C, CG k=3, CG k=6 at 8.0", (16.6, 12.7, 8.3),
     lambda: tuple(cut(CG, "alarm_only_phantom", 8.0, c, s, CG[("alarm_only_phantom", 8.0, "A", "base")]) for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6"))), 0.06),
    ("CG: alarm_only_phantom restriction % C, CG k=3, CG k=6 at 13.9", (56, 48, 35),
     lambda: tuple(pct(CG, ("alarm_only_phantom", 13.9, c, s), "restrict_share") for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6"))), 0.6),
    ("CG: fresh-seed winner speed cut % C and CG k=3: exposure (1,1) 13.9 and 8.0", (51.7, 51.5, 53.7, 53.5),
     lambda: tuple(cut(CG, "alarm_grid_exposure_1_1", v, c, "fresh_" + s, CG[("alarm_grid_exposure_1_1", v, "A", "fresh_base")]) for v in (13.9, 8.0) for c, s in (("C", "base"), ("CG", "k3"))), 0.1),
    ("CG: fresh-seed winner speed cut % C and CG k=3: disappear (2,1) at 13.9 and 8.0", (35.6, 0.1, 37.7, 0.3),
     lambda: tuple(cut(CG, "alarm_grid_disappear_2_1", v, c, "fresh_" + s, CG[("alarm_grid_disappear_2_1", v, "A", "fresh_base")]) for v in (13.9, 8.0) for c, s in (("C", "base"), ("CG", "k3"))), 0.1),
    ("CG: fresh-seed winner speed cut % C and CG k=3, k=6: projection (20,13) at 13.9 and 8.0", (17.3, 10.4, 5.7, 16.6, 12.7, 8.3),
     lambda: tuple(cut(CG, "alarm_grid_projection_20_13", v, c, "fresh_" + s, CG[("alarm_grid_projection_20_13", v, "A", "fresh_base")]) for v in (13.9, 8.0) for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6"))), 0.1),
    ("CG: request % of the fresh winners C and CG k=3: exposure (1,1) 13.9, disappear (2,1) 13.9 and 8.0", (100, 100, 4.0, 3.5, 100, 4.5),
     lambda: tuple(pct(CG, (f, v, c, "fresh_" + s), "request") for f, v in (("alarm_grid_exposure_1_1", 13.9), ("alarm_grid_disappear_2_1", 13.9), ("alarm_grid_disappear_2_1", 8.0)) for c, s in (("C", "base"), ("CG", "k3"))), 0.6),
    ("CG: phantom brake s C, CG k=3, CG k=6 at 13.9 and 22.2", (0.39, 0.39, 0.39, 1.02, 1.03, 1.03),
     lambda: tuple(CG[("phantom", v, c, s)]["phantom_brake_s"] for v in (13.9, HV) for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6"))), 0.006),
    ("CG: benign_drive restriction % and request % at 13.9 for C, CG k=3, CG k=6", (5.1, 12, 5.0, 12, 5.0, 12),
     lambda: tuple(x for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6")) for x in (100 * CG[("benign_drive", 13.9, c, s)]["restrict_share"], pct(CG, ("benign_drive", 13.9, c, s), "request"))), 0.06),
    ("CG: phantom family request % C, CG k=3, CG k=6 at 13.9", (84, 82, 72),
     lambda: tuple(pct(CG, ("phantom", 13.9, c, s), "request") for c, s in (("C", "base"), ("CG", "k3"), ("CG", "k6"))), 0.6),
    ("CG hc: collisions of 200 for CG k=3 and CG k=6 at 13.9 for latency 0.2 / 0.5 / 1.0 s with dropout 0.05", ((0, 1), (0, 4), (14, 94)),
     lambda: tuple(tuple(round(CGH[("disappear_confirmed", 13.9, "CG", "L%d_d0.05_k%d" % (L, k))]["collision"] * 200) for k in (3, 6)) for L in (4, 10, 20)), 0.01),
    ("CG hc: collisions of 200 for CG k=3 and CG k=6 at 13.9 for latency 0.2 / 0.5 / 1.0 s with dropout 0.3", ((2, 76), (6, 105), (79, 183)),
     lambda: tuple(tuple(round(CGH[("disappear_confirmed", 13.9, "CG", "L%d_d0.3_k%d" % (L, k))]["collision"] * 200) for k in (3, 6)) for L in (4, 10, 20)), 0.01),
    ("CG hc: collisions of 200 for CG k=3 and CG k=6 at 22.2 for latency 0.2 / 0.5 / 1.0 s with dropout 0.3", ((5, 50), (13, 62), (24, 104)),
     lambda: tuple(tuple(round(CGH[("disappear_confirmed", HV, "CG", "L%d_d0.3_k%d" % (L, k))]["collision"] * 200) for k in (3, 6)) for L in (4, 10, 20)), 0.01),
    ("CG hc: CG k=3 minus C default at 13.9, latency 1.0 s: dropout 0.05 and 0.3 (difference points, lower bound)", (6.5, 3.12, 39.0, 32.13),
     lambda: tuple(100 * x for d in (0.05, 0.3) for x in R.hc_diff(CGH[("disappear_confirmed", 13.9, "CG", "L20_d%s_k3" % d)], R.hc_cell(HC, 13.9, 20, d, "default"))[:2]), 0.06),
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
    print("claims_check4: %d of %d claims match" % (len(CLAIMS) - bad, len(CLAIMS)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
