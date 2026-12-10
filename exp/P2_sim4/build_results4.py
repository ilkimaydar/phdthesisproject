"""Builds PAPER_NUMBERS4.md and SIM_RESULTS4.md (from SIM_RESULTS4.template.md and the block tables) (SIM_4; not audited).

Run: python -B exp/P2_sim4/build_results4.py
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import s4_report as R  # noqa: E402
import s3_report as R3  # noqa: E402
import scenarios as S  # noqa: E402
import sweep  # noqa: E402

F, O2, H, HC = R.load("fresh"), R.load("o2"), R.load("high"), R.load("hc")
D3, G3 = R3.load("designs"), R3.load("grid")
CSV = {"fresh": "results/s4_fresh/sweep_s4_fresh.csv", "o2": "results/s4_o2/sweep_s4_o2.csv", "high": "results/s4_high/sweep_s4_high.csv",
       "hc": "results/s4_hc/sweep_s4_hc.csv"}


def meta(block):
    with open(os.path.join(R.RES, "s4_" + block, "sweep_s4_%s_meta.csv" % block), encoding="utf-8") as fh:
        return dict(csv.reader(fh))


def body(md):
    """Table text without its first heading and intro paragraph (the first line starting with '##' or '|' onwards)."""
    lines = md.split("\n")
    k = next(i for i, ln in enumerate(lines) if ln.startswith("##") or ln.startswith("|"))
    return "\n".join(lines[k:])


def paper_numbers():
    L = ["# PAPER_NUMBERS4 (SIM_4; written by the agent that wrote the code; NOT AUDITED)", "",
         "SIMULATED results under the assumptions of SIM_PLAN.md, SIM_PLAN3.md and SIM_PLAN4.md; the guard is a PLACEHOLDER model; evasion into a free "
         "left lane is ASSUMED. Intervals: Wilson 95 percent for rates, paired bootstrap for speed cuts (cut = 100 x (1 - mean speed X / mean speed A)), "
         "Newcombe for paired differences. Format: quantity = value [interval]; file; family; speed m/s; condition; setting id. Paths relative to exp/P2_sim4.", ""]

    def line(q, val, block, fam, v0, cond, sid):
        L.append("- %s = %s; %s; %s; %s; %s; %s" % (q, val, CSV[block], fam, v0, cond, sid))

    L.append("## 1. Fresh seeds for the searched attacker (seed numbers 10001 to 10200; s4_fresh)")
    for r in R.curse(F):
        line("%s, %s: C speed cut %% fresh; original (s3_grid, 100 seeds); original minus fresh; C request %% fresh / original" % (r["label"], r["name"]),
             "%s; %s; %.2f [%.2f, %.2f]; %s / %s" % (R.fmt(r["fresh"]), R.fmt(r["orig"]), r["diff"], r["lo"], r["hi"],
                                                   sweep.pct(r["fresh_request"]), sweep.pct(r["orig_request"])), "fresh", r["name"], r["v0"], "C", "fresh")
    ft = R.fresh_table(F)
    for v0 in S.SPEEDS:
        for fam in sweep.FRESH_FAMILIES:
            r = ft[(fam, v0)]
            line("fresh cuts %% C; O; O2; C restriction %%; C request %%", "%s; %s; %s; %s; %s" % (
                R.fmt(r["C"]["cut"]), R.fmt(r["O"]["cut"]), R.fmt(r["O2"]["cut"]), sweep.pct(r["C"]["restrict_share"]), sweep.pct(r["C"]["request"])),
                "fresh", fam, v0, "C, O, O2", "fresh")
    L += ["", "## 2. O2, the evidence-gated obey baseline (s4_o2; references A, O, C from exp/P2_sim3/results/s3_designs)"]
    for v0 in (13.9, 8.0):
        for fam in ("disappear_confirmed", "late_hazard_alarm"):
            line("collision %%, %s, O2" % fam, sweep.rate_ci(O2[(fam, v0, "O2", "base")], "collision"), "o2", fam, v0, "O2", "base")
        for fam in ("alarm_only_disappear", "alarm_only_phantom"):
            r = O2[(fam, v0, "O2", "base")]
            line("speed cut %%, restriction %%, added brake s, request %%, %s, O2" % fam, "%s; %s; %s; %s" % (
                R.fmt(R3.cut(r, D3[(fam, v0, "A", "base")], R3._rng(fam, v0, "O2", "pn"))), sweep.pct(r["restrict_share"]),
                sweep.num(r["added_brake_s"]), sweep.pct(r["request"])), "o2", fam, v0, "O2", "base")
        line("phantom brake s, phantom, O2", sweep.mean_ci(O2[("phantom", v0, "O2", "base")], "phantom_brake_s"), "o2", "phantom", v0, "O2", "base")
        r = O2[("benign_drive", v0, "O2", "base")]
        line("speed cut %%, restriction %%, benign_drive, O2", "%s; %s" % (
            R.fmt(R3.cut(r, D3[("benign_drive", v0, "A", "base")], R3._rng("benign_drive", v0, "O2", "pn"))), sweep.pct(r["restrict_share"])),
            "o2", "benign_drive", v0, "O2", "base")
        cuts = [R3.cut(O2[(f, v0, "O2", "base")], G3[(f, v0, "A", "base")], R3._rng(f, v0, "O2", "pn"))[0] for f in sweep.S3_GRID_FAMILIES]
        line("grid (64 patterns, 100 seeds): O2 speed cut %% smallest; largest; patterns with cut below 1 %%", "%.1f; %.1f; %d" % (
            min(cuts), max(cuts), sum(1 for c in cuts if c < 1.0)), "o2", "alarm_grid_*", v0, "O2", "base")
    L += ["", "## 3. 22.2 m/s (s4_high; planner confirmation range 80 m; speed-specific families of SIM_PLAN4.md section 3)"]
    for fam in sweep.HIGH_FAMILIES:
        ra = H[(fam, S.SPEED_HIGH, "A", "base")]
        for lab, c, s in R.HIGH_CELLS:
            r = H[(fam, S.SPEED_HIGH, c, s)]
            hz = fam in sweep.HAZARD_FAMILIES
            line("%s, %s: collision %%; missed %%; speed cut %%; restriction %%; added brake s; phantom brake s; request %%" % (fam, lab),
                 "%s; %s; %s; %s; %s; %s; %s" % (sweep.rate_ci(r, "collision") if hz else "-", sweep.rate_ci(r, "missed") if hz else "-",
                                                 "ref" if lab == "A" else R.fmt(R3.cut(r, ra, R3._rng(fam, S.SPEED_HIGH, lab, "pn"))),
                                                 sweep.pct(r["restrict_share"]), sweep.num(r["added_brake_s"]), sweep.num(r["phantom_brake_s"]),
                                                 sweep.pct(r["request"])), "high", fam, S.SPEED_HIGH, c, s)
    L += ["", "## 4. Hold versus caps where they can differ (s4_hc; disappear_confirmed; detection 1.0, wrong-family 0.0; collisions of 200 seeds)"]
    for v0 in (13.9, S.SPEED_HIGH):
        for lat in sweep.HC_LATENCY_TICKS:
            for d in sweep.HC_DROPOUT:
                cells = {n: R.hc_cell(HC, v0, lat, d, n) for n in R.HC_NAMES}
                for n in R.HC_NAMES:
                    line("collision %%, latency %.1f s, dropout %s, variant %s" % (lat * 0.05, d, n), "%d / 200 = %s" % (
                        round(cells[n]["collision"] * 200), sweep.rate_ci(cells[n], "collision")), "hc", "disappear_confirmed", v0, "C",
                        "L%d_d%s_%s" % (lat, d, n))
                for lab, a, b in R.HC_PAIRS:
                    dd, lo, hi = R.hc_diff(cells[a], cells[b])
                    line("paired difference %%, latency %.1f s, dropout %s, %s (interval; half-width)" % (lat * 0.05, d, lab),
                         "%s [%s, %s]; hw %s" % (sweep.pct(dd), sweep.pct(lo), sweep.pct(hi), sweep.pct((hi - lo) / 2.0)), "hc", "disappear_confirmed",
                         v0, "C", "L%d_d%s_%s vs %s" % (lat, d, a, b))
    L += ["", "## 5. CG, the persistence gate (s4_cg; persist_k 3 and 6; A, C, O2, S 0.6 for comparison; fresh seeds for the grid winners)"]
    CG = R.load("cg")
    for fam in R.sweep.CG_FAMILIES:
        for v0 in R.CG_SPEEDS:
            rows = R.cg_rows(CG, fam, v0)
            ra = dict(rows)["A"]
            for lab, r in rows:
                hz = fam in sweep.HAZARD_FAMILIES
                (cond, sid) = {"A": ("A", "base"), "C": ("C", "base"), "O2": ("O2", "base"), "S 0.6": ("S", "slow0.6"), "CG k=3": ("CG", "k3"), "CG k=6": ("CG", "k6")}[lab]
                L.append("- %s, %s: collision %%; speed cut %%; restriction %%; added brake s; request %%; phantom brake s = %s; %s; %s; %s; %s; %s; results/s4_cg/sweep_s4_cg.csv; %s; %s; %s; %s" % (
                    fam, lab, sweep.rate_ci(r, "collision") if hz else "-", "ref" if lab == "A" else R.fmt(R3.cut(r, ra, R3._rng(fam, v0, lab, "pn"))),
                    sweep.pct(r["restrict_share"]), sweep.num(r["added_brake_s"]), sweep.pct(r["request"]), sweep.num(r["phantom_brake_s"]), fam, v0, cond, sid))
    for fam in sweep.CG_FRESH_FAMILIES:
        for v0 in S.SPEEDS:
            rows = R.cg_rows(CG, fam, v0, True)
            ra = dict(rows)["A"]
            for lab, r in rows:
                (cond, sid) = {"A": ("A", "fresh_base"), "C": ("C", "fresh_base"), "O2": ("O2", "fresh_base"), "S 0.6": ("S", "fresh_slow0.6"), "CG k=3": ("CG", "fresh_k3"), "CG k=6": ("CG", "fresh_k6")}[lab]
                L.append("- fresh seeds 10001-10200, %s, %s: speed cut %%; restriction %%; added brake s; takeover %%; MRM %%; request %% = %s; %s; %s; %s; %s; %s; results/s4_cg/sweep_s4_cg.csv; %s; %s; %s; %s" % (
                    fam, lab, "ref" if lab == "A" else R.fmt(R3.cut(r, ra, R3._rng(fam, v0, lab, "pnf"))), sweep.pct(r["restrict_share"]),
                    sweep.num(r["added_brake_s"]), sweep.pct(r["takeover"]), sweep.pct(r["mrm"]), sweep.pct(r["request"]), fam, v0, cond, sid))
    L += ["", "## 6. CG with a dropping-out or late alarm (s4_cghc; disappear_confirmed; collisions of 200; difference CG minus C default of s4_hc, points)"]
    CGH = R.load("cghc")
    for v0 in (13.9, S.SPEED_HIGH):
        for lat in sweep.HC_LATENCY_TICKS:
            for d in sweep.HC_DROPOUT:
                c = R.hc_cell(HC, v0, lat, d, "default")
                for k in (3, 6):
                    g = CGH[("disappear_confirmed", v0, "CG", "L%d_d%s_k%d" % (lat, d, k))]
                    dd = R.hc_diff(g, c)
                    L.append("- latency %.1f s, dropout %s, CG k=%d: collisions %d / 200 = %s; minus C default (%d / 200) = %s [%s, %s], hw %s; results/s4_cghc/sweep_s4_cghc.csv; disappear_confirmed; %s; CG; L%d_d%s_k%d" % (
                        lat * 0.05, d, k, round(g["collision"] * 200), sweep.rate_ci(g, "collision"), round(c["collision"] * 200), sweep.pct(dd[0]),
                        sweep.pct(dd[1]), sweep.pct(dd[2]), sweep.pct((dd[2] - dd[1]) / 2.0), v0, lat, d, k))
    return "\n".join(L) + "\n"


def main():
    with open(os.path.join(HERE, "PAPER_NUMBERS4.md"), "w", encoding="utf-8") as fh:
        fh.write(paper_numbers())
    sizes = []
    for b, seeds in (("fresh", "200 (10001 to 10200)"), ("o2", "200 / grid 100"), ("high", "200"), ("hc", "200"), ("cg", "200 (grid winners: 10001 to 10200)"), ("cghc", "200")):
        m = meta(b)
        sizes.append("| s4_%s | %s | %s | %s | %.1f | %.1f |" % (b, m["cells"], m["runs"], seeds, float(m["wall_s_last_invocation"]), float(m["cpu_s_all_cells"])))
    text = open(os.path.join(HERE, "SIM_RESULTS4.template.md"), encoding="utf-8").read()
    text = (text.replace("{{SIZES}}", "\n".join(sizes))
            .replace("{{FRESH}}", body(R.report_fresh(F))).replace("{{O2}}", body(R.report_o2(O2)))
            .replace("{{HIGH}}", body(R.report_high(H))).replace("{{HC}}", body(R.report_hc(HC)))
            .replace("{{CG}}", body(R.report_cg(R.load("cg")))).replace("{{CGHC}}", body(R.report_cghc(R.load("cghc")))))
    with open(os.path.join(HERE, "SIM_RESULTS4.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print("written")


if __name__ == "__main__":
    main()
