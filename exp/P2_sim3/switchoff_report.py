"""Switch-off block re-run after audit S2 (finding H1): table and regression check.

Run: python -B exp/P2_sim/switchoff_report.py   (reads results/s2_switchoff/sweep_full.csv and results/sweep_full.csv)
Prints the switch-off table (collision with Wilson interval, paired difference against the default C by Newcombe, holds started,
takeover and minimal-risk request rates, mean speed) and the regression check: every base cell of the re-run must equal the same cell
of the original sweep, which proves that the new Limits.hold_enabled switch (default True) changes nothing else.
Writes results/s2_switchoff/switchoff_table.md.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sweep  # noqa: E402

RES = os.path.join(HERE, "results")
NEW = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in sweep.read_rows(os.path.join(RES, "s2_switchoff", "sweep_full.csv"))}
OLD = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in sweep.read_rows(os.path.join(RES, "sweep_full.csv"))}
VARIANTS = (("base", "default (hold and caps)"), ("switch_hold_off", "hold OFF (no hold ever starts), caps on"),
            ("switch_cap_off", "caps OFF (all fractions 1.0), hold on"), ("switch_both_off", "hold OFF and caps OFF"),
            ("switch_hold_short", "legacy hold_distance_m 0.001 (hold restarts while the alarm lasts)"),
            ("switch_both_short", "legacy hold_distance_m 0.001 and caps OFF"))
KEYS = ("collision", "missed", "min_gap", "phantom_brake_s", "false_brake_s", "restrict_s", "mean_speed", "holds_started", "takeover", "mrm", "impact_speed")


def main():
    lines = ["| family | v0 | variant | collision % [95% CI] | diff vs default C % (paired) | holds started per run | takeover % | MRM % | mean speed m/s |",
             "|---|---|---|---|---|---|---|---|---|"]
    for fam in ("disappear_confirmed", "disappear_early"):
        for v0 in (13.9, 8.0):
            c = NEW[(fam, v0, "C", "base")]
            for sid, label in VARIANTS:
                r = NEW[(fam, v0, "C", sid)]
                diff = "-" if sid == "base" else sweep.diff_rate(r, c)
                lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    fam, v0, label, sweep.rate_ci(r, "collision"), diff, sweep.num(r["holds_started"], 2), sweep.pct(r["takeover"]),
                    sweep.pct(r["mrm"]), sweep.num(r["mean_speed"])))
    text = "\n".join(lines)
    print(text)
    bad = 0
    n = 0
    for (fam, v0, cond, sid), r in NEW.items():
        if sid != "base":
            continue
        o = OLD[(fam, v0, cond, sid)]
        n += 1
        for k in KEYS:
            a, b = r.get(k), o.get(k)
            if (a is None) != (b is None) or (a is not None and abs(a - b) > 1e-9):
                bad += 1
                print("REGRESSION", fam, v0, cond, sid, k, a, b)
        if r["n_seeds"] != o["n_seeds"]:
            bad += 1
    for sid in ("switch_cap_off", "switch_hold_short", "switch_both_short"):
        for fam in ("disappear_confirmed", "disappear_early"):
            for v0 in (13.9, 8.0):
                key = (fam, v0, "C", sid.replace("short", "off") if sid != "switch_cap_off" else sid)
                r, o = NEW[(fam, v0, "C", sid)], OLD.get(key)
                n += 1
                for k in KEYS:
                    if o is not None and (r.get(k) is None) == (o.get(k) is None) and r.get(k) is not None and abs(r[k] - o[k]) > 1e-9:
                        bad += 1
                        print("REGRESSION legacy", fam, v0, sid, k, r.get(k), o.get(k))
    print("\nregression check: %d cells compared with the original sweep (base cells and the legacy and cap-off variants), %d differences" % (n, bad))
    with open(os.path.join(RES, "s2_switchoff", "switchoff_table.md"), "w", encoding="utf-8") as fh:
        fh.write("# Switch-off block re-run (2026-12-10, after audit S2 finding H1)\n\n" + text + "\n\nregression check: %d cells compared, %d differences\n" % (n, bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
