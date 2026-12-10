"""Self-check of the perception-fault simulator (SIM_2). Run: python -B exp/P2_sim/selfcheck.py

Checks (each prints PASS or FAIL with counts; exit code 1 on any FAIL):
 1. safety.self_test() of exp/P2_model/safety.py still reports 0 violations (read-only import);
 2. timeline: every attack onset of every family and speed comes at least 1 s before the decisive moment
    (static check), and a deliberately late onset raises pfsim.OnsetError at run time;
 3. determinism: the same seed gives identical traces and metrics;
 4. physics: no negative speed and no decrease of position on any tick;
 5. supervisor invariants (safety.check_invariants) hold on every tick of every run of conditions B, C and D;
 6. conditions A and B give identical vehicle trajectories (the guard is logged, not applied);
 7. hand-checkable case: constant 8 m/s, obstacle 50 m ahead, perfect perception: the car stops with at least
    2 m gap, under conditions A and C;
 8. sweep.py --resume reproduces an interrupted sweep exactly (rows compared without the cpu_s column);
 9. Wilson intervals are never zero-width at 0 of n and n of n, and the paired Newcombe interval is never
    zero-width either;
10. the no-evasion variant runs (planner evade off) in every hazard family under A, C and the D arms, without an
    evasive tick;
11. the mirror in P2_Light_Optic_Attacks/03_Simulation imports (pfsim finds safety.py) when the mirror exists;
12. the hold switch: Limits.hold_enabled=False starts no hold (0 holds, 0 violations), the default starts holds, and the
    legacy hold_distance_m 0.001 variant restarts a hold on almost every alarm tick (added after audit S2, finding H1).
Added after the audit notes/P2_AUDIT_S1_2026-11-28.md: checks 8 to 11, the six conditions in check 4 and the
supervisor fault counters in check 5.
"""
import csv
import os
from dataclasses import replace
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pfsim                     # noqa: E402
import safety                    # noqa: E402
import scenarios as S            # noqa: E402

SEEDS = (0, 1, 2)
results = []


def report(name, ok, detail):
    results.append(ok)
    print("%s  %-34s %s" % ("PASS" if ok else "FAIL", name, detail), flush=True)


def main():
    t0 = time.perf_counter()
    st = safety.self_test(n_fuzz=2000)
    report("1 safety.self_test", st["violations"] == 0, "%d cases, %d ticks, %d violations" % (
        len(st["cases"]), st["ticks"], st["violations"]))

    bad = []
    n_tl = 0
    for family in S.FAMILIES:
        for v0 in S.SPEEDS:
            ok, rows = S.timeline_check(family, v0)
            n_tl += len(rows)
            bad += [r for r in rows if not r["ok"]]
    S.FAMILIES["_late_onset_probe"] = {"hazard": "pedestrian", "duration_s": 20.0,
                                       "episodes": [{"kind": "disappear", "trigger": ("gap", 12.0), "dur_s": 2.0}]}
    raised = 0
    for v0 in S.SPEEDS:
        try:
            pfsim.run("_late_onset_probe", v0, 5, "A", pcfg=pfsim.PlannerConfig(r_conf=8.0, evade=False))
        except pfsim.OnsetError:
            raised += 1
    del S.FAMILIES["_late_onset_probe"]
    report("2 onset before decisive moment", not bad and raised == len(S.SPEEDS),
           "%d timeline rows, %d late; late-onset probe raised OnsetError in %d of %d speeds" % (
               n_tl, len(bad), raised, len(S.SPEEDS)))

    n_det, det_bad = 0, 0
    for family in S.FAMILIES:
        for v0 in S.SPEEDS:
            for cond in ("A", "D", "D_scoped"):
                a = pfsim.run(family, v0, 7, cond, trace=True)
                b = pfsim.run(family, v0, 7, cond, trace=True)
                n_det += 1
                det_bad += int(a != b)
    report("3 determinism", det_bad == 0, "%d run pairs, %d differ" % (n_det, det_bad))

    runs = ticks = neg_v = back_x = viol = ab_diff = onset_err = faults = 0
    for family in S.FAMILIES:
        for v0 in S.SPEEDS:
            for seed in SEEDS:
                traces = {}
                for cond in pfsim.CONDITIONS:
                    try:
                        m = pfsim.run(family, v0, seed, cond, check=True, trace=True)
                    except pfsim.OnsetError:
                        onset_err += 1
                        continue
                    runs += 1
                    tr = m["trace"]
                    ticks += len(tr)
                    viol += m["violations"]
                    faults += (m["sup_input_fault_ticks"] or 0) + (m["sup_clamped_ticks"] or 0)
                    for k in range(len(tr)):
                        if tr[k][3] < 0.0:
                            neg_v += 1
                        if k and tr[k][1] < tr[k - 1][1]:
                            back_x += 1
                    traces[cond] = [(t[0], t[1], t[2], t[3], t[7], t[8], t[9]) for t in tr]
                if traces.get("A") != traces.get("B"):
                    ab_diff += 1
    report("4 physics (speed >= 0, x non-decreasing)", neg_v == 0 and back_x == 0 and onset_err == 0,
           "%d runs, %d ticks, %d negative speeds, %d position decreases, %d onset errors" % (
               runs, ticks, neg_v, back_x, onset_err))
    report("5 supervisor invariants every tick", viol == 0 and faults == 0,
           "%d ticks with a violation, %d input-fault or clamped ticks (B, C and D-arm runs of check 4)" % (viol, faults))
    report("6 A and B identical trajectories", ab_diff == 0, "%d of %d family-speed-seed triples differ" % (
        ab_diff, len(S.FAMILIES) * len(S.SPEEDS) * len(SEEDS)))

    hand = []
    for cond in ("A", "C"):
        m = pfsim.run("nominal_hazard", 8.0, 1, cond, start_gap=50.0, perfect=True, check=True)
        hand.append((cond, m["stopped"], m["collision"], m["min_gap"], m["violations"]))
    ok = all(st_ == 1 and col == 0 and gap is not None and gap >= 2.0 and vi == 0 for _, st_, col, gap, vi in hand)
    report("7 hand check 8 m/s, obstacle 50 m", ok, "; ".join("%s: stopped %d, collision %d, final gap %.2f m" % (
        c, s_, col, gap or -1.0) for c, s_, col, gap, _ in hand))

    sweep_py = os.path.join(HERE, "sweep.py")
    tmp = tempfile.mkdtemp(prefix="p2sim_selfcheck_")
    common = [sys.executable, "-B", sweep_py, "--quick", "--families", "phantom,disappear_confirmed",
              "--settings", "base,noevade", "--seeds", "3", "--workers", "2", "--check-seeds", "1"]
    o1, o2 = os.path.join(tmp, "uninterrupted"), os.path.join(tmp, "interrupted")
    r1 = subprocess.run(common + ["--out", o1], capture_output=True, text=True)
    r2 = subprocess.run(common + ["--out", o2, "--max-cells", "5"], capture_output=True, text=True)
    r3 = subprocess.run(common + ["--out", o2, "--resume"], capture_output=True, text=True)

    def rows_of(folder):
        with open(os.path.join(folder, "sweep_quick.csv"), encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        for r in rows:
            r.pop("cpu_s", None)
        return sorted(tuple(sorted(r.items())) for r in rows)
    same = False
    n_rows = 0
    try:
        a_rows, b_rows = rows_of(o1), rows_of(o2)
        same, n_rows = a_rows == b_rows, len(a_rows)
    except OSError:
        pass
    report("8 --resume reproduces a sweep", r1.returncode == 0 and r2.returncode == 3 and r3.returncode == 0 and same
           and n_rows > 0, "exit codes %d, %d (stopped), %d; %d rows, identical %s; folder %s" % (
               r1.returncode, r2.returncode, r3.returncode, n_rows, same, tmp))

    import sweep
    zero_width = 0
    for n in (1, 5, 20, 100, 200):
        lo0, hi0 = sweep.wilson(0, n)
        lon, hin = sweep.wilson(n, n)
        zero_width += int(hi0 - lo0 <= 0.0) + int(hin - lon <= 0.0)
        d, lo, hi = sweep.newcombe_paired([0] * n, [0] * n)
        zero_width += int(hi - lo <= 0.0)
        d, lo, hi = sweep.newcombe_paired([1] * n, [0] * n)
        zero_width += int(hi - lo <= 0.0)
    report("9 intervals never zero-width", zero_width == 0, "%d zero-width intervals in 20 (Wilson at 0 and n, Newcombe "
           "identical and opposite pairs; n = 1, 5, 20, 100, 200); Wilson 0 of 200 upper %.4f" % (
               zero_width, sweep.wilson(0, 200)[1]))

    ne_runs = ne_evasive = 0
    for family in sweep.HAZARD_FAMILIES:
        for v0 in S.SPEEDS:
            for cond in ("A", "C", "D", "D_strict", "D_scoped"):
                for seed in SEEDS:
                    m = pfsim.run(family, v0, seed, cond, pcfg=pfsim.PlannerConfig(evade=False), check=True)
                    ne_runs += 1
                    ne_evasive += m["evasive"] + m["violations"]
    report("10 no-evasion variant", ne_evasive == 0, "%d runs, %d with an evasive tick or a violation" % (
        ne_runs, ne_evasive))

    mirror = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "P2_Light_Optic_Attacks",
                          "03_Simulation")
    if os.path.isfile(os.path.join(mirror, "pfsim.py")):
        code = "import sys; sys.path.insert(0, '.'); import pfsim; print(pfsim.MODEL_DIR); print(pfsim.run('nominal_hazard', 8.0, 1, 'C')['stopped'])"
        rm = subprocess.run([sys.executable, "-B", "-c", code], cwd=mirror, capture_output=True, text=True)
        lines = rm.stdout.strip().splitlines()
        report("11 mirror imports and runs", rm.returncode == 0 and lines[-1:] == ["1"],
               "exit %d; safety.py from %s" % (rm.returncode, lines[0] if lines else rm.stderr.strip()[-200:]))
    else:
        print("SKIP  11 mirror imports and runs          mirror not found at %s" % mirror)

    lim_off = replace(safety.Limits(), hold_enabled=False)
    lim_short = replace(safety.Limits(), hold_distance_m=0.001)
    off_h = on_h = short_h = off_v = 0
    for seed in SEEDS:
        m0 = pfsim.run("disappear_confirmed", 13.9, seed, "C", limits=lim_off, check=True)
        m1 = pfsim.run("disappear_confirmed", 13.9, seed, "C", check=True)
        m2 = pfsim.run("disappear_confirmed", 13.9, seed, "C", limits=lim_short, check=True)
        off_h += m0["holds_started"]
        off_v += m0["violations"]
        on_h += m1["holds_started"]
        short_h += m2["holds_started"]
    report("12 hold switch", off_h == 0 and off_v == 0 and on_h >= 1 and short_h > 5 * len(SEEDS) and safety.Limits().hold_enabled is True,
           "hold_enabled False: %d holds, %d violations; default: %d holds; legacy short variant: %d holds in %d runs" % (
               off_h, off_v, on_h, short_h, len(SEEDS)))

    print("selfcheck: %d of %d checks passed in %.1f s" % (sum(results), len(results), time.perf_counter() - t0))
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
