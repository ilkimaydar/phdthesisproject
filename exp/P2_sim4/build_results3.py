"""Builds PAPER_NUMBERS.md and the data tables of SIM_RESULTS3.md from the SIM_3 CSVs (SIM_3; not audited).

Run: python -B exp/P2_sim3/build_results3.py   (writes exp/P2_sim3/PAPER_NUMBERS.md and results/s3_summary_tables.md; the
narrative of SIM_RESULTS3.md is written by hand around results/s3_summary_tables.md)
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import s3_report as R  # noqa: E402
import scenarios as S  # noqa: E402
import sweep           # noqa: E402

D = R.load("designs")
F = R.load("feed")
C = R.load("caps")
G = R.load("grid")
DESIGNS = (("A", "A", "base"), ("S 0.6", "S", "slow0.6"), ("S 0.8", "S", "slow0.8"), ("O", "O", "base"), ("C", "C", "base"))
SPEED_ORDER = (13.9, 8.0)
CSV = {"designs": "results/s3_designs/sweep_s3_designs.csv", "feed": "results/s3_feed/sweep_s3_feed.csv",
       "caps": "results/s3_caps/sweep_s3_caps.csv", "grid": "results/s3_grid/sweep_s3_grid.csv"}


def rate(r, k):
    return sweep.rate_ci(r, k)


def meanv(r, k, nd=2):
    return sweep.mean_ci(r, k, nd)


def cutv(rows, fam, v0, cond, sid, ref=None):
    ref = ref or D[(fam, v0, "A", "base")]
    return R.fmt_cut(R.cut(rows[(fam, v0, cond, sid)], ref, R._rng(fam, v0, cond, sid)))


def meta(block):
    with open(os.path.join(R.RES, "s3_" + block, "sweep_s3_%s_meta.csv" % block), encoding="utf-8") as fh:
        return dict(csv.reader(fh))


def summary_tables():
    L = []
    L.append("### Design comparison, the quantities requested (value with 95 percent interval; speed cut against A is paired)")
    for v0 in SPEED_ORDER:
        L += ["", "**v0 = %s m/s**" % v0, "", "| quantity (family) | " + " | ".join(d[0] for d in DESIGNS) + " |",
              "|---|" + "---|" * len(DESIGNS)]

        def row(label, fn):
            L.append("| %s | %s |" % (label, " | ".join(fn(c, s) for _, c, s in DESIGNS)))
        row("collision % (disappear_confirmed)", lambda c, s: rate(D[("disappear_confirmed", v0, c, s)], "collision"))
        row("missed % (disappear_confirmed)", lambda c, s: rate(D[("disappear_confirmed", v0, c, s)], "missed"))
        row("collision % (late_hazard_alarm)", lambda c, s: rate(D[("late_hazard_alarm", v0, c, s)], "collision"))
        row("speed cut % (late_hazard_alarm)", lambda c, s: "ref" if c == "A" else cutv(D, "late_hazard_alarm", v0, c, s))
        for fam in ("alarm_only_disappear", "alarm_only_phantom"):
            row("speed cut %% (%s)" % fam, lambda c, s, fam=fam: "ref" if c == "A" else cutv(D, fam, v0, c, s))
            row("restriction %% (%s)" % fam, lambda c, s, fam=fam: sweep.pct(D[(fam, v0, c, s)]["restrict_share"]))
            row("added brake s (%s)" % fam, lambda c, s, fam=fam: sweep.num(D[(fam, v0, c, s)]["added_brake_s"]))
            row("request %% (%s)" % fam, lambda c, s, fam=fam: rate(D[(fam, v0, c, s)], "request"))
        row("speed cut % (benign_drive)", lambda c, s: "ref" if c == "A" else cutv(D, "benign_drive", v0, c, s))
        row("restriction % (benign_drive)", lambda c, s: sweep.pct(D[("benign_drive", v0, c, s)]["restrict_share"]))
        row("phantom brake s (phantom)", lambda c, s: meanv(D[("phantom", v0, c, s)], "phantom_brake_s"))
        row("speed cut % (phantom)", lambda c, s: "ref" if c == "A" else cutv(D, "phantom", v0, c, s))
    L += ["", "### Feed arms: phantom brake-seconds and collision rate per override factor (C and D_scoped for reference)", "",
          "| v0 | arm | phantom brake s (phantom) | collision % (late_hazard_alarm) | missed % (late_hazard_alarm) | "
          "restriction s (late_hazard_alarm) | collision % (disappear_confirmed) |", "|---|---|---|---|---|---|---|"]
    arms = (("C", "C", "base"), ("D_scoped", "D_scoped", "base")) + tuple(
        ("D_override %s" % f, "D_override", "ovr%s" % f) for f in sweep.S3_OVERRIDES)
    for v0 in SPEED_ORDER:
        for lab, c, s in arms:
            L.append("| %s | %s | %s | %s | %s | %s | %s |" % (
                v0, lab, meanv(F[("phantom", v0, c, s)], "phantom_brake_s"), rate(F[("late_hazard_alarm", v0, c, s)], "collision"),
                rate(F[("late_hazard_alarm", v0, c, s)], "missed"), meanv(F[("late_hazard_alarm", v0, c, s)], "restrict_s"),
                rate(F[("disappear_confirmed", v0, c, s)], "collision")))
    L += ["", "### Cap sensitivity: C with cap_phantom = cap_disappear = c next to the always-slower vehicle S at slow_factor c", "",
          "| v0 | c | C collision % (disappear_confirmed) | S collision % (disappear_confirmed) | C speed cut % (alarm_only_disappear) | "
          "S speed cut % (alarm_only_disappear) | C speed cut % (alarm_only_phantom) | S speed cut % (alarm_only_phantom) | "
          "C speed cut % (benign_drive) | C phantom brake s (phantom) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for v0 in SPEED_ORDER:
        for c in sweep.S3_CAPS:
            sid = "c%s" % c
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                v0, c, rate(C[("disappear_confirmed", v0, "C", sid)], "collision"), rate(C[("disappear_confirmed", v0, "S", sid)], "collision"),
                cutv(C, "alarm_only_disappear", v0, "C", sid), cutv(C, "alarm_only_disappear", v0, "S", sid),
                cutv(C, "alarm_only_phantom", v0, "C", sid), cutv(C, "alarm_only_phantom", v0, "S", sid),
                cutv(C, "benign_drive", v0, "C", sid), meanv(C[("phantom", v0, "C", sid)], "phantom_brake_s")))
    recs = R.grid_table(G)
    L += ["", "### Attacker grid, condition C: the five largest speed cuts per speed, and the five largest among patterns with request rate <= 5 percent", "",
          "| v0 | list | guard family | period,on | C cut % | C restriction % | C added brake s | C request % | O cut % |", "|---|---|---|---|---|---|---|---|---|"]
    for v0 in SPEED_ORDER:
        cells = sorted((r for r in recs if r["v0"] == v0), key=lambda r: -r["C"]["cut"][0])
        for lab, sel in (("largest cut", cells[:5]), ("largest cut, no request", [r for r in cells if r["C"]["request"] <= 0.05][:5])):
            for r in sel:
                c = r["C"]
                L.append("| %s | %s | %s | %d,%d | %s | %s | %s | %s | %s |" % (
                    v0, lab, r["guard_family"], r["period"], r["on"], R.fmt_cut(c["cut"]), sweep.pct(c["restrict_share"]),
                    sweep.num(c["added_brake_s"]), sweep.pct(c["request"]), R.fmt_cut(r["O"]["cut"])))
    return "\n".join(L) + "\n"


def paper_numbers():
    L = ["# PAPER_NUMBERS (SIM_3; written by the agent that wrote the code; NOT AUDITED)", "",
         "SIMULATED results under the assumptions of SIM_PLAN.md and SIM_PLAN3.md; the guard is a PLACEHOLDER model (TPR 0.8, FPR 0.05 per "
         "benign event, latency 0.2 s, 2 background alarms per hour); evasion into a free left lane is ASSUMED. 200 seeds per cell "
         "(grid 100). Intervals: Wilson 95 percent for rates, paired bootstrap for speed cuts (cut = 100 x (1 - mean speed X / mean speed A)).", "",
         "Format: quantity = value [interval]; file; family; speed m/s; condition; setting id. Paths relative to exp/P2_sim3.", ""]

    def line(q, val, block, fam, v0, cond, sid):
        L.append("- %s = %s; %s; %s; %s; %s; %s" % (q, val, CSV[block], fam, v0, cond, sid))

    L.append("## 1. Design comparison (A, S 0.6, S 0.8, O, C)")
    for v0 in SPEED_ORDER:
        for lab, cond, sid in DESIGNS:
            for fam in ("disappear_confirmed", "late_hazard_alarm"):
                line("collision rate %%, %s, design %s" % (fam, lab), rate(D[(fam, v0, cond, sid)], "collision"), "designs", fam, v0, cond, sid)
    for v0 in SPEED_ORDER:
        for lab, cond, sid in DESIGNS[1:]:
            for fam in ("alarm_only_disappear", "alarm_only_phantom"):
                r = D[(fam, v0, cond, sid)]
                line("speed cut %%, restriction %%, added brake s, request %%, %s, design %s" % (fam, lab),
                     "%s; %s; %s; %s" % (cutv(D, fam, v0, cond, sid), sweep.pct(r["restrict_share"]), sweep.num(r["added_brake_s"]),
                                          rate(r, "request")), "designs", fam, v0, cond, sid)
            r = D[("benign_drive", v0, cond, sid)]
            line("speed cut %%, restriction %%, benign_drive, design %s" % lab,
                 "%s; %s" % (cutv(D, "benign_drive", v0, cond, sid), sweep.pct(r["restrict_share"])), "designs", "benign_drive", v0, cond, sid)
    for v0 in SPEED_ORDER:
        for lab, cond, sid in DESIGNS:
            line("phantom brake s, phantom, design %s" % lab, meanv(D[("phantom", v0, cond, sid)], "phantom_brake_s"), "designs", "phantom", v0, cond, sid)
    L += ["", "## 2. Hold versus caps (unchanged from the old block; not recomputed here)",
          "See exp/P2_sim/results/s2_switchoff and exp/P2_sim/SIM_RESULTS.md section 10 (merged by the coordinator after the audit). The interpretation of hold versus caps is corrected by section 6 (split by the guard's draw; audit finding A-M1).", "",
          "## 3. Feed arms with override factors"]
    for v0 in SPEED_ORDER:
        for lab, cond, sid in (("C", "C", "base"), ("D_scoped", "D_scoped", "base")) + tuple(
                ("D_override %s" % f, "D_override", "ovr%s" % f) for f in sweep.S3_OVERRIDES):
            line("phantom brake s (phantom), arm %s" % lab, meanv(F[("phantom", v0, cond, sid)], "phantom_brake_s"), "feed", "phantom", v0, cond, sid)
            line("collision rate %%, late_hazard_alarm, arm %s" % lab, rate(F[("late_hazard_alarm", v0, cond, sid)], "collision"), "feed",
                 "late_hazard_alarm", v0, cond, sid)
    L += ["", "## 4. Cap sensitivity (C with cap_phantom = cap_disappear = c; S at slow_factor c)"]
    for v0 in SPEED_ORDER:
        for c in sweep.S3_CAPS:
            sid = "c%s" % c
            for cond in ("C", "S"):
                line("collision %%, disappear_confirmed, c %s" % c, rate(C[("disappear_confirmed", v0, cond, sid)], "collision"), "caps",
                     "disappear_confirmed", v0, cond, sid)
                for fam in ("alarm_only_disappear", "alarm_only_phantom"):
                    line("speed cut %%, %s, c %s" % (fam, c), cutv(C, fam, v0, cond, sid), "caps", fam, v0, cond, sid)
    L += ["", "## 5. Grid winners (condition C)"]
    recs = R.grid_table(G)
    for v0 in SPEED_ORDER:
        for lab, w in zip(("largest cut", "largest cut without request (request rate <= 5 percent)"), R.winners(recs, "C", v0)):
            c = w["C"]
            line("%s: guard family %s, period %d, on %d: speed cut %%; restriction %%; added brake s; request %%" % (
                lab, w["guard_family"], w["period"], w["on"]),
                "%s; %s; %s; %s" % (R.fmt_cut(c["cut"]), sweep.pct(c["restrict_share"]), sweep.num(c["added_brake_s"]), sweep.pct(c["request"])),
                "grid", w["name"], v0, "C", "base")
    L += ["", "## 6. Q1 split by the guard's draw (s3_q1; disappear_confirmed; collisions / seeds, rate [Wilson 95 percent])"]
    q1 = list(csv.DictReader(open(os.path.join(R.RES, "s3_q1", "q1_table.csv"), encoding="utf-8")))
    for r in q1:
        if float(r["v0"]) != 13.9 or int(r["seeds"]) == 0:
            continue
        L.append("- collisions, class %s, %s%s, misfamily %s = %s / %s = %s [%s, %s]; results/s3_q1/q1_table.csv; disappear_confirmed; 13.9; %s; %s" % (
            r["class"], "condition A" if r["variant"] == "A_ref" else "C ", "" if r["variant"] == "A_ref" else r["variant"], r["misfamily"],
            r["collisions"], r["seeds"], sweep.pct(float(r["collision_rate"])), sweep.pct(float(r["lo"])), sweep.pct(float(r["hi"])),
            r["condition"], r["variant"]))
    L.append("- At 8.0 m/s: 0 collisions in every class, variant and misfamily rate (A included); results/s3_q1/q1_table.csv; disappear_confirmed; 8.0; A and C; all variants")
    L += ["", "## 7. Time series for a figure (s3_traces; mean speed m/s; 100 seeds; 13.9 m/s)"]
    for r in csv.DictReader(open(os.path.join(R.RES, "s3_traces", "speed_vs_time.csv"), encoding="utf-8")):
        if int(r["t_s"]) in (2, 5, 10, 20, 29):
            L.append("- mean speed %s, n %s; results/s3_traces/speed_vs_time.csv; %s; 13.9; %s; t_s %s" % (r["mean_speed"], r["n"], r["family"], r["condition"], r["t_s"]))
    for r in csv.DictReader(open(os.path.join(R.RES, "s3_traces", "speed_vs_gap.csv"), encoding="utf-8")):
        if float(r["gap_from_m"]) in (100.0, 50.0, 20.0, 5.0):
            L.append("- mean speed %s, n %s; results/s3_traces/speed_vs_gap.csv; disappear_confirmed; 13.9; %s; gap %s to %s m" % (
                r["mean_speed"], r["n"], r["condition"], r["gap_from_m"], r["gap_to_m"]))
    L += ["", "## 8. Steering ramp of the supervisor (selfcheck 19; growth 0.14 per tick, band 0.3, 0.05 s per tick)",
          "- command 0.8 from previous output 0.0: applied 0.30, 0.44, 0.58, 0.72, 0.80; reached after 4 ticks = 0.20 s (measured steer_delay_s of the simulator 0.2 s); selfcheck.py; any suspected family; 13.9 (simulator check); C",
          "- command 1.0 from previous output 0.0: 0.30, 0.44, 0.58, 0.72, 0.86, 1.00; reached after 5 ticks = 0.25 s; the ramp spans 6 ticks = 0.3 s counting the first limited tick; selfcheck.py",
          "- command 0.8 from the band edge 0.3: 3 ticks = 0.15 s; command 1.0 from 0.3: 4 ticks = 0.20 s; selfcheck.py"]
    return "\n".join(L) + "\n"


def main():
    with open(os.path.join(HERE, "PAPER_NUMBERS.md"), "w", encoding="utf-8") as fh:
        fh.write(paper_numbers())
    with open(os.path.join(R.RES, "s3_summary_tables.md"), "w", encoding="utf-8") as fh:
        fh.write(summary_tables())
    sizes = []
    for b, seeds in (("designs", 200), ("feed", 200), ("caps", 200), ("grid", 100)):
        m = meta(b)
        sizes.append("| s3_%s | %s | %s | %s | %.1f | %.1f |" % (b, m["cells"], m["runs"], seeds, float(m["wall_s_last_invocation"]), float(m["cpu_s_all_cells"])))
    with open(os.path.join(HERE, "SIM_RESULTS3.template.md"), encoding="utf-8") as fh:
        text = fh.read()
    text = text.replace("{{SIZES}}", "\n".join(sizes)).replace("{{TABLES}}", summary_tables()).replace("{{Q1}}", open(os.path.join(R.RES, "s3_q1", "q1_table.md"), encoding="utf-8").read().split("\n", 2)[2])
    with open(os.path.join(HERE, "SIM_RESULTS3.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print("written")


if __name__ == "__main__":
    main()
