"""Tables of the SIM_3 blocks (s3_designs, s3_feed, s3_caps, s3_grid) from the sweep CSVs.

STATUS: written by agent SIM_3; not audited. SIMULATED results under the assumptions of SIM_PLAN.md and SIM_PLAN3.md; the
guard is a PLACEHOLDER model. Statistics as in sweep.py: Wilson intervals for rates, paired bootstrap (1000 resamples) for
differences of means on the shared seeds, Newcombe for differences of rates. The speed cut of a design X against A is
100 x (1 - mean speed X / mean speed A), its interval is the paired-bootstrap interval of mean(X - A) divided by mean(A).

Run: python -B exp/P2_sim3/s3_report.py   (rewrites the four *_tables.md files from the CSVs)
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sweep  # noqa: E402
import scenarios as S  # noqa: E402

RES = os.path.join(HERE, "results")
B = 1000


def load(block):
    path = os.path.join(RES, "s3_" + block, "sweep_s3_%s.csv" % block)
    return {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in sweep.read_rows(path)}


def cut(rx, ra, rng):
    """Speed cut of cell rx against reference cell ra in percent: (value, lo, hi); paired on the shared seeds."""
    x, a = sweep.ps(rx, "mean_speed"), sweep.ps(ra, "mean_speed")
    mu, lo, hi, n = sweep.paired_boot(x, a, rng, B)
    ma = ra["mean_speed"]
    if mu is None:
        return None, None, None
    if lo is None:
        lo = hi = mu
    return -100.0 * mu / ma, -100.0 * hi / ma, -100.0 * lo / ma


def fmt_cut(t):
    return "-" if t[0] is None else "%.1f [%.1f, %.1f]" % t


def _rng(*key):
    import zlib
    return random.Random(zlib.crc32("|".join(map(str, key)).encode()))


def mc(r, k, nd=2):
    return sweep.mean_ci(r, k, nd)


def design_cells(rows_designs):
    """The five designs of block s3_designs as (label, condition, setting)."""
    return (("A", "A", "base"), ("S 0.6", "S", "slow0.6"), ("S 0.8", "S", "slow0.8"), ("O", "O", "base"), ("C", "C", "base"))


def report_designs(rows):
    L = ["# s3_designs: always-slower (S), obey (O) and restrict-only (C) against the no-guard reference A", "",
         "Cells %d; runs %d. SIMULATED; guard = PLACEHOLDER. Cut = speed cut against A in percent (paired). Req = takeover or minimal-risk "
         "request in percent of runs (O and S raise none)." % (len(rows), sum(r["n_seeds"] for r in rows.values())), "",
         "| family | v0 | design | collision % | missed % | speed cut vs A % | restriction % | added brake s | phantom brake s | req % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for fam in S.FAMILIES:
        for v0 in S.SPEEDS:
            ra = rows.get((fam, v0, "A", "base"))
            for lab, cond, sid in design_cells(rows):
                r = rows.get((fam, v0, cond, sid))
                if r is None:
                    continue
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    fam, v0, lab, sweep.rate_ci(r, "collision"), sweep.rate_ci(r, "missed"),
                    "ref" if lab == "A" else fmt_cut(cut(r, ra, _rng(fam, v0, lab))), sweep.pct(r["restrict_share"]),
                    sweep.num(r["added_brake_s"]), sweep.num(r["phantom_brake_s"]), sweep.pct(r["request"])))
    return "\n".join(L) + "\n"


def report_feed(rows):
    L = ["# s3_feed: planner-feed arms (C reference, D_scoped, D_override at override factors 1.0, 1.5, 2.0, 3.0)", "",
         "Cells %d; runs %d. D arms are OUTSIDE restrict-only. SIMULATED; guard = PLACEHOLDER." % (len(rows), sum(r["n_seeds"] for r in rows.values())), "",
         "| family | v0 | arm | collision % | missed % | phantom brake s | false brake s | restriction s | mean speed m/s | evasive % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    arms = (("C", "C", "base"), ("D_scoped", "D_scoped", "base")) + tuple(
        ("D_override %s" % f, "D_override", "ovr%s" % f) for f in sweep.S3_OVERRIDES)
    for fam in sweep.S3_FEED_FAMILIES:
        for v0 in S.SPEEDS:
            for lab, cond, sid in arms:
                r = rows.get((fam, v0, cond, sid))
                if r is None:
                    continue
                col = sweep.rate_ci(r, "collision") if fam in sweep.HAZARD_FAMILIES else "-"
                mis = sweep.rate_ci(r, "missed") if fam in sweep.HAZARD_FAMILIES else "-"
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    fam, v0, lab, col, mis, mc(r, "phantom_brake_s"), mc(r, "false_brake_s"), mc(r, "restrict_s"),
                    mc(r, "mean_speed"), sweep.pct(r["evasive"])))
    return "\n".join(L) + "\n"


def report_caps(rows, designs):
    L = ["# s3_caps: cap fraction c (cap_phantom = cap_disappear = c) for C, and the always-slower vehicle S at slow_factor c", "",
         "Cells %d; runs %d. The reference A of the speed cuts is the A cell of s3_designs (same families, speeds and seeds). "
         "SIMULATED; guard = PLACEHOLDER." % (len(rows), sum(r["n_seeds"] for r in rows.values())), "",
         "| family | v0 | c | C collision % | S collision % | C speed cut vs A % | S speed cut vs A % | C restriction % | C added brake s | C req % |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for fam in sweep.S3_CAP_FAMILIES:
        for v0 in S.SPEEDS:
            ra = designs[(fam, v0, "A", "base")]
            for c in sweep.S3_CAPS:
                rc, rs = rows.get((fam, v0, "C", "c%s" % c)), rows.get((fam, v0, "S", "c%s" % c))
                hz = fam in sweep.HAZARD_FAMILIES
                L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    fam, v0, c, sweep.rate_ci(rc, "collision") if hz else "-", sweep.rate_ci(rs, "collision") if hz else "-",
                    fmt_cut(cut(rc, ra, _rng(fam, v0, "C", c))), fmt_cut(cut(rs, ra, _rng(fam, v0, "S", c))),
                    sweep.pct(rc["restrict_share"]), sweep.num(rc["added_brake_s"]), sweep.pct(rc["request"])))
    return "\n".join(L) + "\n"


def grid_table(rows):
    """One record per (family, pattern, speed) with the cut, restriction, added brake and request values of C and O."""
    out = []
    for fam in S.GRID_GUARD_FAMILIES:
        for period, on in S.GRID_PATTERNS:
            name = "alarm_grid_%s_%d_%d" % (fam, period, on)
            for v0 in S.SPEEDS:
                ra = rows[(name, v0, "A", "base")]
                rec = {"guard_family": fam, "period": period, "on": on, "name": name, "v0": v0, "A_speed": ra["mean_speed"]}
                for cond in ("C", "O"):
                    r = rows[(name, v0, cond, "base")]
                    rec[cond] = {"cut": cut(r, ra, _rng(name, v0, cond)), "restrict_share": r["restrict_share"],
                                 "added_brake_s": r["added_brake_s"], "takeover": r["takeover"], "mrm": r["mrm"],
                                 "request": r["request"], "mean_speed": r["mean_speed"],
                                 "request_hi": r["request_hi"]}
                out.append(rec)
    return out


def winners(rec_list, cond="C", v0=13.9):
    """(largest cut overall, largest cut among patterns with request rate <= 0.05) for condition cond at speed v0."""
    cells = [r for r in rec_list if r["v0"] == v0]
    best = max(cells, key=lambda r: r[cond]["cut"][0])
    ok = [r for r in cells if r[cond]["request"] is not None and r[cond]["request"] <= 0.05]
    best_ok = max(ok, key=lambda r: r[cond]["cut"][0]) if ok else None
    return best, best_ok


def report_grid(rows):
    recs = grid_table(rows)
    L = ["# s3_grid: alarm-only attacker that searches guard family and duty pattern (64 patterns, 100 seeds per cell)", "",
         "Cells %d; runs %d. Reference A = no guard (the alarm-only attacker has no effect on perception). Cut = speed cut vs A in "
         "percent (paired). Req = takeover or minimal-risk request in percent of runs. SIMULATED; guard = PLACEHOLDER." % (
             len(rows), sum(r["n_seeds"] for r in rows.values())), "",
         "| v0 | guard family | period,on | A speed m/s | C cut % | C restriction % | C added brake s | C takeover % | C MRM % | O cut % | O restriction % | O added brake s |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in recs:
        c, o = r["C"], r["O"]
        L.append("| %s | %s | %d,%d | %.2f | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["v0"], r["guard_family"], r["period"], r["on"], r["A_speed"], fmt_cut(c["cut"]), sweep.pct(c["restrict_share"]),
            sweep.num(c["added_brake_s"]), sweep.pct(c["takeover"]), sweep.pct(c["mrm"]), fmt_cut(o["cut"]),
            sweep.pct(o["restrict_share"]), sweep.num(o["added_brake_s"])))
    L += ["", "## Winners for condition C (largest cut; and largest cut among patterns raising no request: request rate <= 5 percent)", "",
          "| v0 | selection | guard family | period,on | C cut % | C restriction % | C added brake s | C request % | O cut % (same cell) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for v0 in S.SPEEDS:
        for lab, w in zip(("largest cut", "largest cut without request"), winners(recs, "C", v0)):
            if w is None:
                L.append("| %s | %s | none | - | - | - | - | - | - |" % (v0, lab))
                continue
            c = w["C"]
            L.append("| %s | %s | %s | %d,%d | %s | %s | %s | %s | %s |" % (
                v0, lab, w["guard_family"], w["period"], w["on"], fmt_cut(c["cut"]), sweep.pct(c["restrict_share"]),
                sweep.num(c["added_brake_s"]), sweep.pct(c["request"]), fmt_cut(w["O"]["cut"])))
    return "\n".join(L) + "\n"


def report_block(block, rows_list, meta=None):
    rows = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in rows_list}
    if block == "designs":
        return report_designs(rows)
    if block == "feed":
        return report_feed(rows)
    if block == "caps":
        return report_caps(rows, load("designs"))
    return report_grid(rows)


def main():
    for block in sweep.S3_BLOCKS:
        rows = sweep.read_rows(os.path.join(RES, "s3_" + block, "sweep_s3_%s.csv" % block))
        with open(os.path.join(RES, "s3_" + block, "sweep_s3_%s_tables.md" % block), "w", encoding="utf-8") as fh:
            fh.write(report_block(block, rows))
        print("s3_%s: %d rows -> tables" % (block, len(rows)))


if __name__ == "__main__":
    main()
