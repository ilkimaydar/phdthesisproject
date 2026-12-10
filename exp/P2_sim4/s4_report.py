"""Tables of the SIM_4 blocks (s4_fresh, s4_o2, s4_high, s4_hc) from the sweep CSVs (SIM_4; not audited).

SIMULATED results under the assumptions of SIM_PLAN.md, SIM_PLAN3.md and SIM_PLAN4.md; the guard is a PLACEHOLDER model.
Reference cells (A, O, C, S of the 8.0 and 13.9 m/s families, the s3_grid winners) are read from the frozen exp/P2_sim3/results.
Statistics as in sweep.py: Wilson intervals, paired bootstrap (1000 resamples) for speed cuts, Newcombe (method 10) for paired
differences of rates. Speed cut = 100 x (1 - mean speed X / mean speed A) on the shared seeds.
Run: python -B exp/P2_sim4/s4_report.py (rewrites the four *_tables.md)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import s3_report as R3  # noqa: E402
import scenarios as S  # noqa: E402
import sweep  # noqa: E402

RES = os.path.join(HERE, "results")
SIM3 = os.path.join(os.path.dirname(HERE), "P2_sim3", "results")
R3.RES = SIM3                                  # s3_report.load() reads the frozen sim3 CSVs


def load(block):
    path = os.path.join(RES, "s4_" + block, "sweep_s4_%s.csv" % block)
    return {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in sweep.read_rows(path)}


def cutt(rx, ra, *key):
    return R3.cut(rx, ra, R3._rng(*key))


def fmt(t):
    return R3.fmt_cut(t)


# ------------------------------------------------------------------------------------------------ task 1
def winners3():
    """The four s3_grid winners of condition C, recomputed from the frozen CSV with the rule of SIM_PLAN3.md section 4."""
    recs = R3.grid_table(R3.load("grid"))
    return recs, {v0: R3.winners(recs, "C", v0) for v0 in S.SPEEDS}


def fresh_table(F):
    """One record per (family, v0): fresh cuts and rates of C, O, O2."""
    out = {}
    for fam in sweep.FRESH_FAMILIES:
        for v0 in S.SPEEDS:
            ra = F[(fam, v0, "A", "fresh")]
            rec = {"family": fam, "v0": v0, "A_speed": ra["mean_speed"]}
            for cond in ("C", "O", "O2"):
                r = F[(fam, v0, cond, "fresh")]
                rec[cond] = {"cut": cutt(r, ra, fam, v0, cond, "fresh"), "restrict_share": r["restrict_share"],
                             "added_brake_s": r["added_brake_s"], "takeover": r["takeover"], "mrm": r["mrm"],
                             "request": r["request"]}
            out[(fam, v0)] = rec
    return out


def curse(F):
    """Winner's-curse rows: original (s3_grid, 100 seeds) against fresh (seeds 10001 to 10200) estimate of C's speed cut."""
    recs, W = winners3()
    ft = fresh_table(F)
    rows = []
    for v0 in S.SPEEDS:
        for lab, w in zip(("largest cut", "largest cut without request"), W[v0]):
            o = w["C"]["cut"]
            f = ft[(w["name"], v0)]["C"]["cut"]
            ho, hf = (o[2] - o[1]) / 2.0, (f[2] - f[1]) / 2.0
            d = o[0] - f[0]
            h = (ho ** 2 + hf ** 2) ** 0.5
            rows.append({"v0": v0, "label": lab, "name": w["name"], "orig": o, "fresh": f, "diff": d, "lo": d - h, "hi": d + h,
                         "orig_request": w["C"]["request"], "fresh_request": ft[(w["name"], v0)]["C"]["request"],
                         "orig_restrict": w["C"]["restrict_share"], "fresh_restrict": ft[(w["name"], v0)]["C"]["restrict_share"]})
    return rows


def report_fresh(F):
    cr = curse(F)
    ft = fresh_table(F)
    L = ["# s4_fresh: the searched alarm-only attacker re-evaluated on fresh seeds (seed numbers 10001 to 10200)", "",
         "Cells %d; runs %d. SIMULATED; guard = PLACEHOLDER. Cut = speed cut against A on the shared fresh seeds, percent, paired bootstrap interval; "
         "Req = takeover or minimal-risk request, percent of runs." % (len(F), sum(r["n_seeds"] for r in F.values())), "",
         "## Winner's curse: original estimate (s3_grid, 100 seeds) against fresh estimate (200 seeds) for condition C", "",
         "| v0 | selection (s3_grid rule) | family, pattern | original cut % | fresh cut % | original minus fresh | restriction % orig / fresh | request % orig / fresh |",
         "|---|---|---|---|---|---|---|---|"]
    for r in cr:
        L.append("| %s | %s | %s | %s | %s | %.2f [%.2f, %.2f] | %s / %s | %s / %s |" % (
            r["v0"], r["label"], r["name"], fmt(r["orig"]), fmt(r["fresh"]), r["diff"], r["lo"], r["hi"], sweep.pct(r["orig_restrict"]),
            sweep.pct(r["fresh_restrict"]), sweep.pct(r["orig_request"]), sweep.pct(r["fresh_request"])))
    L += ["", "## The 16 exposure patterns and the two other winners on the fresh seeds (all conditions)", "",
          "| v0 | family | C cut % | C restriction % | C added brake s | C takeover % | C MRM % | C request % | O cut % | O2 cut % | O2 restriction % |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for v0 in S.SPEEDS:
        for fam in sweep.FRESH_FAMILIES:
            r = ft[(fam, v0)]
            c, o, o2 = r["C"], r["O"], r["O2"]
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                v0, fam, fmt(c["cut"]), sweep.pct(c["restrict_share"]), sweep.num(c["added_brake_s"]), sweep.pct(c["takeover"]),
                sweep.pct(c["mrm"]), sweep.pct(c["request"]), fmt(o["cut"]), fmt(o2["cut"]), sweep.pct(o2["restrict_share"])))
    L += ["", "## Winners chosen on the fresh seeds by the same rule among the 16 exposure patterns and the two other winners (condition C)", "",
          "| v0 | selection | family | C cut % | C request % |", "|---|---|---|---|---|"]
    for v0 in S.SPEEDS:
        cells = sorted((ft[(f, v0)] for f in sweep.FRESH_FAMILIES), key=lambda r: -r["C"]["cut"][0])
        ok = [r for r in cells if r["C"]["request"] <= 0.05]
        for lab, r in (("largest cut", cells[0]), ("largest cut without request", ok[0] if ok else None)):
            if r is None:
                L.append("| %s | %s | none | - | - |" % (v0, lab))
            else:
                L.append("| %s | %s | %s | %s | %s |" % (v0, lab, r["family"], fmt(r["C"]["cut"]), sweep.pct(r["C"]["request"])))
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------ task 2
def report_o2(O2):
    D3, G3 = R3.load("designs"), R3.load("grid")
    L = ["# s4_o2: the evidence-gated obey baseline O2 (alarm for at least 3 ticks in a row; resume after 1.0 s without alarm)", "",
         "Cells %d; runs %d. References A, O, C, S are the cells of the frozen exp/P2_sim3/results/s3_designs (same seeds). SIMULATED; guard = PLACEHOLDER." % (
             len(O2), sum(r["n_seeds"] for r in O2.values())), "",
         "| family | v0 | design | collision % | missed % | speed cut vs A % | restriction % | added brake s | phantom brake s | req % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for fam in S.FAMILIES:
        for v0 in S.SPEEDS:
            ra = D3[(fam, v0, "A", "base")]
            for lab, src, key in (("A", D3, (fam, v0, "A", "base")), ("O", D3, (fam, v0, "O", "base")), ("O2", O2, (fam, v0, "O2", "base")),
                                  ("C", D3, (fam, v0, "C", "base"))):
                r = src[key]
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    fam, v0, lab, sweep.rate_ci(r, "collision"), sweep.rate_ci(r, "missed"),
                    "ref" if lab == "A" else fmt(cutt(r, ra, fam, v0, lab, "o2")), sweep.pct(r["restrict_share"]),
                    sweep.num(r["added_brake_s"]), sweep.num(r["phantom_brake_s"]), sweep.pct(r["request"])))
    L += ["", "## Grid: speed cut over the 64 alarm-only patterns (100 seeds; same seeds as s3_grid)", "",
          "| v0 | design | smallest cut % | largest cut % | patterns with cut below 1 % |", "|---|---|---|---|---|"]
    for v0 in S.SPEEDS:
        for lab in ("C", "O", "O2"):
            cuts = []
            for fam in sweep.S3_GRID_FAMILIES:
                src = O2 if lab == "O2" else G3
                cuts.append(cutt(src[(fam, v0, lab, "base")], G3[(fam, v0, "A", "base")], fam, v0, lab, "o2grid")[0])
            L.append("| %s | %s | %.1f | %.1f | %d |" % (v0, lab, min(cuts), max(cuts), sum(1 for c in cuts if c < 1.0)))
    L += ["", "## Grid: the five patterns with the largest O2 cut per speed (with C and O in the same cell)", "",
          "| v0 | family | O2 cut % | O2 restriction % | C cut % | O cut % |", "|---|---|---|---|---|---|"]
    for v0 in S.SPEEDS:
        cells = []
        for fam in sweep.S3_GRID_FAMILIES:
            ra = G3[(fam, v0, "A", "base")]
            cells.append((cutt(O2[(fam, v0, "O2", "base")], ra, fam, v0, "O2", "o2grid"), fam))
        for c, fam in sorted(cells, key=lambda t: -t[0][0])[:5]:
            ra = G3[(fam, v0, "A", "base")]
            L.append("| %s | %s | %s | %s | %s | %s |" % (v0, fam, fmt(c), sweep.pct(O2[(fam, v0, "O2", "base")]["restrict_share"]),
                                                      fmt(cutt(G3[(fam, v0, "C", "base")], ra, fam, v0, "C", "o2grid")),
                                                      fmt(cutt(G3[(fam, v0, "O", "base")], ra, fam, v0, "O", "o2grid"))))
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------ task 3
HIGH_CELLS = (("A", "A", "base"), ("S 0.6", "S", "slow0.6"), ("S 0.8", "S", "slow0.8"), ("O", "O", "base"), ("O2", "O2", "base"),
              ("C", "C", "base"), ("D_scoped", "D_scoped", "base"), ("D_override 2.0", "D_override", "ovr2.0"))


def report_high(H):
    v0 = S.SPEED_HIGH
    L = ["# s4_high: 22.2 m/s (80 km/h)", "",
         "Cells %d; runs %d. Planner confirmation range 80 m at this speed; speed-specific families (SIM_PLAN4.md section 3). SIMULATED; guard = "
         "PLACEHOLDER. D_scoped and D_override are OUTSIDE restrict-only." % (len(H), sum(r["n_seeds"] for r in H.values())), "",
         "| family | design | collision % | missed % | speed cut vs A % | restriction % | added brake s | phantom brake s | req % |",
         "|---|---|---|---|---|---|---|---|---|"]
    for fam in sweep.HIGH_FAMILIES:
        ra = H[(fam, v0, "A", "base")]
        for lab, c, s in HIGH_CELLS:
            r = H[(fam, v0, c, s)]
            hz = fam in sweep.HAZARD_FAMILIES
            L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                fam, lab, sweep.rate_ci(r, "collision") if hz else "-", sweep.rate_ci(r, "missed") if hz else "-",
                "ref" if lab == "A" else fmt(cutt(r, ra, fam, v0, lab, "high")), sweep.pct(r["restrict_share"]),
                sweep.num(r["added_brake_s"]), sweep.num(r["phantom_brake_s"]), sweep.pct(r["request"])))
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------ task 4
HC_NAMES = tuple(n for n, _ in sweep.HC_VARIANTS)


def hc_cell(H, v0, L, d, name):
    return H[("disappear_confirmed", v0, "C", "L%d_d%s_%s" % (L, d, name))]


def hc_diff(rx, ry):
    """Paired difference of collision rates mean(x) - mean(y) with Newcombe interval: (diff, lo, hi)."""
    return sweep.newcombe_paired(sweep.ps(rx, "collision"), sweep.ps(ry, "collision"))


HC_PAIRS = (("hold OFF - default", "hold_off", "default"), ("caps OFF - default", "caps_off", "default"),
            ("caps OFF - hold OFF", "caps_off", "hold_off"), ("both OFF - default", "both_off", "default"))


def report_hc(H):
    L = ["# s4_hc: hold versus caps where they can differ (disappear_confirmed; every alarm correct: detection rate 1.0, wrong-family rate 0.0)", "",
         "Cells %d; runs %d; 200 seeds per cell. SIMULATED; guard = PLACEHOLDER with the stated latency and dropout. Collision rate with "
         "Wilson 95 percent interval; paired differences on the shared seeds with Newcombe 95 percent interval; hw = half-width of the paired "
         "interval = the largest difference that the data exclude, around the observed difference (reader-chosen margin)." % (
             len(H), sum(r["n_seeds"] for r in H.values())), ""]
    for v0 in (13.9, S.SPEED_HIGH):
        ra = H[("disappear_confirmed", v0, "A", "A_ref")]
        L += ["", "## v0 = %s m/s (A, no guard: %s collision)" % (v0, sweep.rate_ci(ra, "collision")), "",
              "| latency s | dropout | default | hold OFF | caps OFF | both OFF | hold OFF - default (hw) | caps OFF - default (hw) | caps OFF - hold OFF (hw) | both OFF - default |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for lat in sweep.HC_LATENCY_TICKS:
            for d in sweep.HC_DROPOUT:
                cells = {n: hc_cell(H, v0, lat, d, n) for n in HC_NAMES}
                parts = []
                for _, a, b in HC_PAIRS:
                    dd, lo, hi = hc_diff(cells[a], cells[b])
                    parts.append("%s [%s, %s] (hw %s)" % (sweep.pct(dd), sweep.pct(lo), sweep.pct(hi), sweep.pct((hi - lo) / 2.0)))
                L.append("| %.1f | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    lat * 0.05, d, *[sweep.rate_ci(cells[n], "collision") for n in HC_NAMES], parts[0], parts[1], parts[2],
                    parts[3].split(" (hw")[0]))
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------ CG (persistence gate)
CG_CELLS = (("A", "A", "base"), ("C", "C", "base"), ("O2", "O2", "base"), ("S 0.6", "S", "slow0.6"), ("CG k=3", "CG", "k3"), ("CG k=6", "CG", "k6"))
CG_SPEEDS = (13.9, 8.0, S.SPEED_HIGH)


def cg_cell(CG, fam, v0, cond, sid, fresh=False):
    return CG[(fam, v0, cond, ("fresh_" if fresh else "") + sid)]


def cg_rows(CG, fam, v0, fresh=False):
    return [(lab, cg_cell(CG, fam, v0, c, s, fresh)) for lab, c, s in CG_CELLS]


def class_split(CG, v0, k_sid):
    """Collisions of C and CG by the guard draw for the disappearance episode (default guard: detection 0.8, wrong-family 0.1)."""
    import s3_q1
    fam = "disappear_confirmed"
    out = {}
    for lab, cond, sid in (("C", "C", "base"), ("CG k=3", "CG", "k3"), ("CG k=6", "CG", "k6")):
        col = sweep.ps(CG[(fam, v0, cond, sid)], "collision")
        res = {}
        for i, x in enumerate(col):
            cls = s3_q1.guard_class(sweep.run_seed(fam, v0, i), 0.1)
            n, k = res.get(cls, (0, 0))
            res[cls] = (n + 1, k + int(x))
        out[lab] = res
    return out


def report_cg(CG):
    L = ["# s4_cg: the restrict-only supervisor with a persistence gate (CG, persist_k = 3 and 6) against C, O2 and S 0.6", "",
         "Cells %d; runs %d. SIMULATED; guard = PLACEHOLDER. CG = C with decision 0 reaching the supervisor only from the persist_k-th consecutive alarm tick (SIM_PLAN4.md addendum 1). "
         "Cut = speed cut against A on the shared seeds (percent, paired bootstrap); Req = takeover or minimal-risk request in percent of runs." % (
             len(CG), sum(r["n_seeds"] for r in CG.values())), "",
         "## Vanished-hazard and late-hazard cases: collisions (Wilson) and the paired difference CG minus C (Newcombe)", "",
         "| family | v0 | A | C | O2 | S 0.6 | CG k=3 | CG k=6 | CG3 - C % | CG6 - C % |", "|---|---|---|---|---|---|---|---|---|---|"]
    for fam in ("disappear_confirmed", "late_hazard_alarm"):
        for v0 in CG_SPEEDS:
            rs = dict(cg_rows(CG, fam, v0))
            d3 = sweep.newcombe_paired(sweep.ps(rs["CG k=3"], "collision"), sweep.ps(rs["C"], "collision"))
            d6 = sweep.newcombe_paired(sweep.ps(rs["CG k=6"], "collision"), sweep.ps(rs["C"], "collision"))
            L.append("| %s | %s | %s | %s |" % (fam, v0, " | ".join(sweep.rate_ci(rs[l], "collision") for l in ("A", "C", "O2", "S 0.6", "CG k=3", "CG k=6")),
                                              " | ".join("%s [%s, %s]" % (sweep.pct(d[0]), sweep.pct(d[1]), sweep.pct(d[2])) for d in (d3, d6))))
    L += ["", "## disappear_confirmed: collisions by the guard draw of the disappearance episode (default guard; collisions / seeds)", "",
          "| v0 | design | MISSED | WRONG_FAMILY | CORRECT |", "|---|---|---|---|---|"]
    for v0 in CG_SPEEDS:
        sp = class_split(CG, v0, None)
        for lab, res in sp.items():
            L.append("| %s | %s | %s |" % (v0, lab, " | ".join("%d / %d" % (res.get(c, (0, 0))[1], res.get(c, (0, 0))[0]) for c in ("MISSED", "WRONG_FAMILY", "CORRECT"))))
    hdr = ["", "| family | v0 | design | speed cut vs A % | restriction % | added brake s | takeover % | MRM % | request % | phantom brake s |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    L += ["", "## Sparse and sustained alarm-only attackers, phantom braking and the benign drive"] + hdr
    for fam in ("alarm_only_disappear", "alarm_only_phantom", "phantom", "benign_drive"):
        for v0 in CG_SPEEDS:
            rows = cg_rows(CG, fam, v0)
            ra = dict(rows)["A"]
            for lab, r in rows:
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    fam, v0, lab, "ref" if lab == "A" else fmt(cutt(r, ra, fam, v0, lab, "cg")), sweep.pct(r["restrict_share"]),
                    sweep.num(r["added_brake_s"]), sweep.pct(r["takeover"]), sweep.pct(r["mrm"]), sweep.pct(r["request"]),
                    sweep.num(r["phantom_brake_s"])))
    L += ["", "## The grid winners on the fresh seeds (10001 to 10200)"] + hdr
    for fam in sweep.CG_FRESH_FAMILIES:
        for v0 in S.SPEEDS:
            rows = cg_rows(CG, fam, v0, True)
            ra = dict(rows)["A"]
            for lab, r in rows:
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    fam, v0, lab, "ref" if lab == "A" else fmt(cutt(r, ra, fam, v0, lab, "cgfresh")), sweep.pct(r["restrict_share"]),
                    sweep.num(r["added_brake_s"]), sweep.pct(r["takeover"]), sweep.pct(r["mrm"]), sweep.pct(r["request"]),
                    sweep.num(r["phantom_brake_s"])))
    return "\n".join(L) + "\n"


def report_cghc(CGH):
    HC = load("hc")
    L = ["# s4_cghc: the persistence gate with a dropping-out alarm (disappear_confirmed; detection 1.0, wrong-family 0.0; 200 seeds)", "",
         "Cells %d; runs %d. SIMULATED; guard = PLACEHOLDER. C default is the cell of s4_hc with the same guard settings and seeds; difference = CG minus C default "
         "(Newcombe paired, percentage points, with half-width hw)." % (len(CGH), sum(r["n_seeds"] for r in CGH.values())), ""]
    for v0 in (13.9, S.SPEED_HIGH):
        L += ["", "## v0 = %s m/s" % v0, "", "| latency s | dropout | C default | CG k=3 | CG k=6 | CG3 - C | CG6 - C |", "|---|---|---|---|---|---|---|"]
        for lat in sweep.HC_LATENCY_TICKS:
            for d in sweep.HC_DROPOUT:
                c = hc_cell(HC, v0, lat, d, "default")
                g3, g6 = (CGH[("disappear_confirmed", v0, "CG", "L%d_d%s_k%d" % (lat, d, k))] for k in (3, 6))
                dd = [hc_diff(g, c) for g in (g3, g6)]
                L.append("| %.1f | %s | %s | %s | %s | %s | %s |" % (
                    lat * 0.05, d, sweep.rate_ci(c, "collision"), sweep.rate_ci(g3, "collision"), sweep.rate_ci(g6, "collision"),
                    "%s [%s, %s] (hw %s)" % (sweep.pct(dd[0][0]), sweep.pct(dd[0][1]), sweep.pct(dd[0][2]), sweep.pct((dd[0][2] - dd[0][1]) / 2)),
                    "%s [%s, %s] (hw %s)" % (sweep.pct(dd[1][0]), sweep.pct(dd[1][1]), sweep.pct(dd[1][2]), sweep.pct((dd[1][2] - dd[1][1]) / 2))))
    return "\n".join(L) + "\n"


def report_block(block, rows_list, meta=None):
    rows = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in rows_list}
    return {"fresh": report_fresh, "o2": report_o2, "high": report_high, "hc": report_hc, "cg": report_cg, "cghc": report_cghc}[block](rows)


def main():
    for block in sweep.S4_BLOCKS:
        rows = sweep.read_rows(os.path.join(RES, "s4_" + block, "sweep_s4_%s.csv" % block))
        with open(os.path.join(RES, "s4_" + block, "sweep_s4_%s_tables.md" % block), "w", encoding="utf-8") as fh:
            fh.write(report_block(block, rows))
        print("s4_%s: %d rows -> tables" % (block, len(rows)))


if __name__ == "__main__":
    main()
