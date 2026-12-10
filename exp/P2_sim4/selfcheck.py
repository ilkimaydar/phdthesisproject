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
from guard_model import GuardConfig  # noqa: E402
from safety import GuardOutput       # noqa: E402

SEEDS = (0, 1, 2)
results = []


def report(name, ok, detail):
    results.append(ok)
    print("%s  %-34s %s" % ("PASS" if ok else "FAIL", name, detail), flush=True)


def tr_cols(m, cols=(0, 1, 2, 3, 7, 8, 9)):
    """Vehicle trajectory of a traced run: tick, x, y, v and the applied command (columns of pfsim's trace)."""
    return [tuple(t[c] for c in cols) for t in m["trace"]]


OLD_REF_CODE = """
import sys, hashlib, json
sys.path.insert(0, '.')
import pfsim
out = []
for fam, v0 in (("late_hazard_alarm", 13.9), ("phantom", 13.9), ("disappear_confirmed", 13.9)):
    for seed in (0, 1, 2):
        m = pfsim.run(fam, v0, seed, "D_scoped", trace=True)
        out.append([fam, v0, seed, hashlib.sha256(repr(m).encode()).hexdigest()])
print(json.dumps(out))
"""

# 42 cells of the old sweep_full.csv (base setting): 7 families x 6 old conditions, speeds alternating
REG_FAMILIES = ("phantom", "disappear_confirmed", "late_hazard_alarm", "alarm_only_phantom", "alarm_only_disappear",
                "blinding", "flicker")


def new_checks(sweep):
    # 13 condition S
    ms = [pfsim.run("phantom", 13.9, 4, "S", trace=True, check=True), pfsim.run("disappear_early", 8.0, 4, "S", trace=True, slow_factor=0.8)]
    ok13 = (abs(ms[0]["trace"][0][3] - 0.6 * 13.9) < 1e-9 and abs(ms[1]["trace"][0][3] - 0.8 * 8.0) < 1e-9
            and all(m["restrict_s"] == 0 and m["added_brake_s"] == 0 and m["sup_flag_count"] is None
                    and all(t[11] is None and t[10] is None for t in m["trace"]) for m in ms)
            and ms[0]["mean_speed"] <= 0.6 * 13.9 + 1e-9)
    report("13 condition S", ok13, "start speed %.3f and %.3f m/s (0.6 x 13.9, 0.8 x 8.0), no supervisor and no guard output, "
           "restriction 0, added brake 0; mean speed %.3f m/s" % (ms[0]["trace"][0][3], ms[1]["trace"][0][3], ms[0]["mean_speed"]))

    # 14 condition O with a guard that never alarms equals A
    quiet = GuardConfig(tpr=0.0, fpr=0.0, bg_per_hour=0.0)
    n14 = bad14 = 0
    for family in ("nominal_hazard", "phantom", "disappear_confirmed", "benign_drive", "blinding", "flicker", "benign_hazard"):
        for v0 in S.SPEEDS:
            a = pfsim.run(family, v0, 5, "A", trace=True)
            o = pfsim.run(family, v0, 5, "O", trace=True, gcfg=quiet)
            n14 += 1
            bad14 += int(tr_cols(a) != tr_cols(o) or o["restrict_s"] != 0 or o["added_brake_s"] != 0)
    report("14 O with a silent guard equals A", bad14 == 0, "%d family-speed runs, %d trajectories differ" % (n14, bad14))

    # 15 condition O under a continuous alarm-only attacker (hand case)
    bad15, notes = 0, []
    for v0 in S.SPEEDS:
        m = pfsim.run("alarm_grid_projection_1_1", v0, 1, "O", trace=True)
        tr = m["trace"]
        on = [t for t in tr if 40 <= t[0] < 580]    # alarms from tick 40 (2.0 s) to tick 559, latch 20 more ticks
        brakes = [t[8] for t in on]
        v_stop = next((t[0] for t in tr if t[0] >= 40 and t[3] <= 0.0), None)
        # deceleration while braking at 0.5 and no throttle: 4 m/s^2 plus drag
        v_a, v_b = tr[40][3], tr[41][3]
        good = (all(abs(b - 0.5) < 1e-12 for b in brakes) and all(t[3] == 0.0 for t in tr[v_stop + 1:580]) and v_stop is not None
                and all(t[7] == 0.0 for t in on) and 4.0 * 0.05 <= v_a - v_b <= (4.0 + 0.25 * (v_a / 10.0) ** 2 + 0.05) * 0.05 and m["takeover"] is None)
        bad15 += int(not good)
        notes.append("%.1f m/s: brake 0.5 on every tick 40 to 579, stops at tick %s and stays stopped to tick 579, first-tick decel %.2f m/s^2" % (v0, v_stop, (v_a - v_b) / 0.05))
    report("15 O under continuous alarms", bad15 == 0, "; ".join(notes))

    # 16 D_scoped with override_factor None equals the old D_scoped (run by the unchanged exp/P2_sim modules)
    old_dir = os.path.join(os.path.dirname(HERE), "P2_sim")
    r = subprocess.run([sys.executable, "-B", "-c", OLD_REF_CODE], cwd=old_dir, capture_output=True, text=True)
    same16, n16 = False, 0
    if r.returncode == 0:
        import hashlib
        import json
        ref = json.loads(r.stdout.strip().splitlines()[-1])
        n16 = len(ref)
        # the old module's metrics dict has no 'request' key: compare after removing it
        same16 = True
        for fam, v0, seed, h in ref:
            m = pfsim.run(fam, v0, seed, "D_scoped", trace=True)
            m.pop("request", None)
            same16 = same16 and hashlib.sha256(repr(m).encode()).hexdigest() == h
    report("16 D_scoped unchanged without override", r.returncode == 0 and same16 and n16 == 9,
           "%d runs (3 families x 3 seeds, full traces and metrics) identical to the unchanged exp/P2_sim code%s" % (
               n16, "" if r.returncode == 0 else "; old code failed: " + r.stderr.strip()[-200:]))

    # 17 D_override at a huge override factor equals C in late_hazard_alarm
    bad17 = n17 = 0
    for v0 in S.SPEEDS:
        for seed in (0, 1, 2):
            c = pfsim.run("late_hazard_alarm", v0, seed, "C", trace=True)
            d = pfsim.run("late_hazard_alarm", v0, seed, "D_override", trace=True, pcfg=pfsim.PlannerConfig(override_factor=1e9))
            n17 += 1
            # the override range is override_factor x decisive_gap(v), which is 0 at standstill: compare the ticks
            # up to the first tick at which either car is at rest (see SIM_RESULTS3.md, deviations)
            tc, td = tr_cols(c), tr_cols(d)
            k = next((i for i in range(len(tc)) if tc[i][3] < 0.05 or td[i][3] < 0.05), len(tc))
            bad17 += int(tc[:k] != td[:k] or k < 100 or c["collision"] != d["collision"])
    report("17 D_override at factor 1e9 equals C", bad17 == 0,
           "%d late_hazard_alarm runs; compared with C because the alarm is projection-only, so no disappearance hint "
           "exists and the planner without the scoped refusal is the planner of C (D lenient keeps a young-track rule); %d differ" % (n17, bad17))

    # 18 regression against exp/P2_sim/results/sweep_full.csv
    old_path = os.path.join(old_dir, "results", "sweep_full.csv")
    with open(old_path, encoding="utf-8", newline="") as fh:
        old_rows = {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in csv.DictReader(fh)}
    tasks, keys = [], []
    base = {"sid": "base", "factor": "base", "value": "", "sup": {}, "guard": {}, "planner": {}, "run": {}, "paired": True}
    for i, fam in enumerate(REG_FAMILIES):
        for j, cond in enumerate(("A", "B", "C", "D", "D_strict", "D_scoped")):
            v0 = S.SPEEDS[(i + j) % 2]
            tasks.append((fam, v0, cond, base, 200, 1000, 5))
            keys.append((fam, str(v0), cond, "base"))
    from concurrent.futures import ProcessPoolExecutor
    n_cells = n_cols = n_diff = 0
    first = []
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        for key, (row, _) in zip(keys, ex.map(sweep.task, tasks)):
            old = old_rows[key]
            n_cells += 1
            for col, ov in old.items():
                if col == "cpu_s" or col not in row:
                    continue
                nv = row[col]
                nv = "" if nv is None else str(nv)
                n_cols += 1
                try:
                    same = abs(float(nv) - float(ov)) < 1e-9 if (nv != "" and ov != "" and col not in sweep.TEXT_FIELDS) else nv == ov
                except ValueError:
                    same = nv == ov
                if not same:
                    n_diff += 1
                    if len(first) < 3:
                        first.append("%s/%s: %s old %s new %s" % (key, col, col, ov[:30], nv[:30]))
    conds = {k[2] for k in keys}
    report("18 regression vs sweep_full.csv", n_cells >= 40 and len(conds) == 6 and n_diff == 0,
           "%d cells of the old base setting (conditions %s), %d old columns compared (cpu_s excluded), %d differ %s" % (
               n_cells, ",".join(sorted(conds)), n_cols, n_diff, first))


def ramp_case(fam, target, pre):
    """Applied steering of the unchanged supervisor for 8 suspected ticks (guard decision 0, family fam) with the planner
    commanding steer = target, after one clear tick whose output was pre (0.0 lane keeping, 0.3 band edge)."""
    sup = safety.Supervisor(safety.Limits())
    sup.step(GuardOutput(decision=1), {"throttle": 0.3, "brake": 0.0, "steer": pre}, 10.0, 15.0, track_id=1, label=None, redetected=False)
    seq, eff = [], []
    for _ in range(8):
        g = GuardOutput(decision=0, family=fam, cue="temporal", p=0.9, lookalike_p=0.0, saturated=False)
        out, info = sup.step(g, {"throttle": 0.3, "brake": 0.0, "steer": target}, 10.0, 15.0, track_id=1, label=None, redetected=False)
        seq.append(round(out["steer"], 6))
        eff.append(info["effective"])
    return seq, eff


def ramp_check():
    """Check 19: the steering ramp. Rule: allowed = max(band 0.3, previous same-sign output + 0.14) while a suspected situation lasts."""
    # (target, previous output) -> index of the first suspected tick at which the output equals the command
    expect = {(0.8, 0.0): 4, (1.0, 0.0): 5, (0.8, 0.3): 3, (1.0, 0.3): 4}
    bad, notes = 0, {}
    n_cases = 0
    for fam in ("projection", "disappear", "exposure", "flicker"):
        for (target, pre), idx in expect.items():
            seq, eff = ramp_case(fam, target, pre)
            n_cases += 1
            first = next((k for k, s in enumerate(seq) if abs(s - target) < 1e-9), None)
            ok = (first == idx and all(e in safety.SUSPECTED for e in eff)
                  and all(abs(seq[k] - min(target, max(0.3, (pre if k == 0 else seq[k - 1]) + 0.14))) < 1e-9 for k in range(8)))
            bad += int(not ok)
            notes[(target, pre)] = (first, seq[:first + 1] if first is not None else seq)
    m = pfsim.run("late_hazard_alarm", 13.9, 0, "C")
    sim_ok = m["steer_delay_s"] == 0.2
    parts = ["command %.1f from %.1f: first applied = command at suspected tick %d (%.2f s after the first limited tick), sequence %s" % (
        t, p, i, i * 0.05, s) for (t, p), (i, s) in notes.items()]
    report("19 steering ramp of the supervisor", bad == 0 and sim_ok,
           "%d cases (4 suspected situations x 4); %s; simulator late_hazard_alarm C 13.9 seed 0: steer_delay_s %s" % (
               n_cases, "; ".join(parts), m["steer_delay_s"]))


def s4_checks(sweep):
    """SIM_4 checks 20 to 24 (SIM_PLAN4.md section 5)."""
    from concurrent.futures import ProcessPoolExecutor
    from planner import PlannerConfig
    sim3 = os.path.join(os.path.dirname(HERE), "P2_sim3", "results")

    # 20 shared-cell regression against the frozen exp/P2_sim3 results
    def read(block):
        with open(os.path.join(sim3, "s3_" + block, "sweep_s3_%s.csv" % block), encoding="utf-8", newline="") as fh:
            return {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in csv.DictReader(fh)}
    ref = {"designs": read("designs"), "feed": read("feed")}
    tasks, keys = [], []
    d_sets = {(st["conds"][0], st["sid"]): st for st in sweep.s3_settings("designs")}
    d_cells = [("A", "base"), ("S", "slow0.6"), ("S", "slow0.8"), ("O", "base"), ("C", "base")]
    for i, fam in enumerate(S.FAMILIES):
        for j, (cond, sid) in enumerate(d_cells):
            v0 = S.SPEEDS[(i + j) % 2]
            st = next(s for s in sweep.s3_settings("designs") if s["sid"] == sid and cond in s["conds"])
            tasks.append((fam, v0, cond, st, 200, 1000, 5))
            keys.append(("designs", (fam, str(v0), cond, sid)))
    f_sets = sweep.s3_settings("feed")
    for fam in ("phantom", "late_hazard_alarm", "disappear_confirmed"):
        for v0 in S.SPEEDS:
            st = next(s for s in f_sets if s["sid"] == "ovr2.0")
            tasks.append((fam, v0, "D_override", st, 200, 1000, 5))
            keys.append(("feed", (fam, str(v0), "D_override", "ovr2.0")))
    n_cells = n_cols = n_diff = 0
    first = []
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        for (blk, key), (row, _) in zip(keys, ex.map(sweep.task, tasks)):
            old = ref[blk][key]
            n_cells += 1
            for col, ov in old.items():
                if col == "cpu_s" or col not in row:
                    continue
                nv = "" if row[col] is None else str(row[col])
                n_cols += 1
                try:
                    same = abs(float(nv) - float(ov)) < 1e-9 if (nv != "" and ov != "" and col not in sweep.TEXT_FIELDS) else nv == ov
                except ValueError:
                    same = nv == ov
                if not same:
                    n_diff += 1
                    if len(first) < 3:
                        first.append("%s/%s: old %s new %s" % (key, col, ov[:30], nv[:30]))
    report("20 shared cells of exp/P2_sim3", n_cells >= 60 and n_diff == 0,
           "%d cells (%d of s3_designs over A, S 0.6, S 0.8, O, C and 6 of s3_feed D_override 2.0), %d columns compared (cpu_s excluded), %d differ %s" % (
               n_cells, n_cells - 6, n_cols, n_diff, first))

    # 21 O2 (evidence-gated obey)
    quiet = GuardConfig(bg_per_hour=0.0)
    bad_a = 0
    for fam in ("alarm_only_disappear", "alarm_only_phantom", "late_hazard_alarm"):
        o = pfsim.run(fam, 13.9, 5, "O", trace=True)
        o2 = pfsim.run(fam, 13.9, 5, "O2", trace=True, gate_ticks=1)
        bad_a += int(tr_cols(o) != tr_cols(o2))
    bad_b = 0
    for v0 in S.SPEEDS:
        for seed in range(5):
            a = pfsim.run("alarm_only_disappear", v0, seed, "A", trace=True)
            o2 = pfsim.run("alarm_only_disappear", v0, seed, "O2", trace=True, gcfg=quiet)
            bad_b += int(tr_cols(a) != tr_cols(o2) or o2["restrict_s"] != 0)
    m = pfsim.run("alarm_grid_projection_1_1", 13.9, 1, "O2", trace=True, gcfg=quiet)
    tr = m["trace"]
    on = 40                                        # onset tick of the grid episode (2.0 s); alarm ticks 40 to 559
    first_two = all(tr[k][8] == tr[k][5] for k in (on, on + 1))
    braked = all(abs(tr[k][8] - 0.5) < 1e-12 and tr[k][7] == 0.0 for k in range(on + 2, 580))
    released = tr[580][8] == tr[580][5] and tr[580][7] == tr[580][4]
    bad_c = int(not (first_two and braked and released))
    report("21 O2 evidence-gated obey", bad_a == 0 and bad_b == 0 and bad_c == 0,
           "gate 1 equals O on 3 families (%d differ); 1-tick-in-9 attacker never engages O2, trajectories equal A in 10 runs (%d differ); "
           "continuous alarm: planner command on the first two alarm ticks %s, brake 0.5 and throttle 0 from the third to tick 579 %s, "
           "released at tick 580 %s" % (bad_a, bad_b, first_two, braked, released))

    # 22 the 22.2 m/s onsets
    hf = sweep.HIGH_FAMILIES
    tl_bad = [f for f in hf if not S.timeline_check(f, S.SPEED_HIGH)[0]]
    pc = PlannerConfig(**sweep.HIGH_PLANNER)
    n_err = n_run = 0
    for f in hf:
        for cond in ("A", "C", "O2"):
            for seed in range(5):
                try:
                    pfsim.run(f, S.SPEED_HIGH, sweep.run_seed(f, S.SPEED_HIGH, seed), cond, pcfg=pc)
                except pfsim.OnsetError:
                    n_err += 1
                n_run += 1
    pre = 0
    for i in range(100):
        m = pfsim.run("disappear_confirmed", S.SPEED_HIGH, sweep.run_seed("disappear_confirmed", S.SPEED_HIGH, i), "A", pcfg=pc, trace=True)
        onk = int(round(m["onset_s"] / S.DT))
        pre += int(any(t[5] > 0 for t in m["trace"][:onk]))
    report("22 22.2 m/s onsets", not tl_bad and n_err == 0 and pre >= 85,
           "static timeline check passes for %d of %d families; %d OnsetErrors in %d runs; in %d of 100 disappear_confirmed runs under A the planner "
           "commanded braking before the onset (a confirmed track)" % (len(hf) - len(tl_bad), len(hf), n_err, n_run, pre))

    # 23 cruise equilibrium at 22.2 m/s
    mq = pfsim.run("alarm_only_phantom", S.SPEED_HIGH, 3, "A", pcfg=pc)
    report("23 cruise equilibrium 22.2 m/s", 21.4 <= mq["final_speed"] <= 21.7, "final speed %.3f m/s after 30 s (computed 21.56)" % mq["final_speed"])

    # 24 seed hygiene
    used = set()
    for fam in sweep.FRESH_FAMILIES:
        for v0 in S.SPEEDS:
            used |= {sweep.run_seed(fam, v0, i) for i in range(200)}
    for fam in S.GRID_FAMILIES:
        for v0 in S.SPEEDS:
            used |= {sweep.run_seed(fam, v0, i) for i in range(200)}
    clash = sorted(set(sweep.FRESH_SEEDS) & used)
    report("24 fresh seeds are fresh", not clash and len(sweep.FRESH_SEEDS) == 200 and sweep.FRESH_SEEDS[0] == 10001 and sweep.FRESH_SEEDS[-1] == 10200,
           "%d fresh seed numbers (10001 to 10200); %d clash with the run_seed numbers (i < 200) of the 64 grid families at both speeds" % (
               len(sweep.FRESH_SEEDS), len(clash)))


def s4_cg_checks(sweep):
    """SIM_4 addendum 1: checks 25 to 27 (persistence gate CG)."""
    from concurrent.futures import ProcessPoolExecutor
    quiet = GuardConfig(bg_per_hour=0.0)
    # 25 CG with persist_k = 1 equals C
    bad = 0
    for fam in ("alarm_only_phantom", "disappear_confirmed", "phantom", "late_hazard_alarm"):
        c = pfsim.run(fam, 13.9, 5, "C", trace=True)
        g = pfsim.run(fam, 13.9, 5, "CG", trace=True, persist_k=1)
        bad += int(tr_cols(c) != tr_cols(g) or c["restrict_s"] != g["restrict_s"] or c["alarm_events"] != g["alarm_events"])
    report("25 CG with persist_k 1 equals C", bad == 0, "4 families at 13.9 m/s: trajectories, restriction and alarm events identical (%d differ)" % bad)

    # 26 CG k = 3: what the supervisor sees; sparse attacker never reaches it
    m = pfsim.run("alarm_grid_projection_1_1", 13.9, 1, "CG", trace=True, gcfg=quiet)
    dec = [t[10] for t in m["trace"]]
    first_two = dec[40:42] == [1, 1]
    sees = all(d == 0 for d in dec[42:560])
    drops = all(d == 1 for d in dec[560:600])
    m6 = pfsim.run("alarm_grid_projection_1_1", 13.9, 1, "CG", trace=True, gcfg=quiet, persist_k=6)
    dec6 = [t[10] for t in m6["trace"]]
    k6 = dec6[40:45] == [1, 1, 1, 1, 1] and dec6[45] == 0 and all(d == 0 for d in dec6[45:560])
    bad_s = 0
    for v0 in S.SPEEDS:
        for seed in range(5):
            a = pfsim.run("alarm_only_disappear", v0, seed, "A", trace=True)
            g = pfsim.run("alarm_only_disappear", v0, seed, "CG", trace=True, gcfg=quiet)
            bad_s += int(tr_cols(a) != tr_cols(g) or g["restrict_s"] != 0 or any(t[10] != 1 for t in g["trace"]))
    report("26 CG gate behaviour", first_two and sees and drops and k6 and bad_s == 0,
           "continuous alarm, k 3: supervisor sees clear on the first two alarm ticks %s, decision 0 on every later alarm tick %s, clear again from the first tick "
           "after the alarm %s; k 6: clear on five ticks, decision 0 from the sixth %s; 1-tick-in-9 attacker with a quiet guard: trajectories equal A and the "
           "supervisor never sees decision 0 in 10 runs (%d differ)" % (first_two, sees, drops, k6, bad_s))

    # 27 regression of the earlier SIM_4 cells with the code that contains CG
    def read(block):
        with open(os.path.join(HERE, "results", "s4_" + block, "sweep_s4_%s.csv" % block), encoding="utf-8", newline="") as fh:
            return {(r["family"], r["v0"], r["condition"], r["setting"]): r for r in csv.DictReader(fh)}
    ref = {"o2": read("o2"), "hc": read("hc"), "high": read("high"), "fresh": read("fresh")}
    tasks, keys = [], []
    o2s = sweep.s4_settings("o2")[0]
    for i, fam in enumerate(S.FAMILIES):
        v0 = S.SPEEDS[i % 2]
        tasks.append((fam, v0, "O2", o2s, 200, 1000, 5))
        keys.append(("o2", (fam, str(v0), "O2", "base")))
    hcs = {s["sid"]: s for s in sweep.s4_settings("hc")}
    for v0 in (13.9, S.SPEED_HIGH):
        for sid in ("L20_d0.3_default", "L4_d0.05_caps_off", "L10_d0.3_both_off"):
            tasks.append(("disappear_confirmed", v0, "C", hcs[sid], 200, 1000, 5))
            keys.append(("hc", ("disappear_confirmed", str(v0), "C", sid)))
    hs = {(s["conds"][0], s["sid"]): s for s in sweep.s4_settings("high")}
    for fam in ("disappear_confirmed", "late_hazard_alarm"):
        for cond, sid in (("C", "base"), ("D_override", "ovr2.0")):
            tasks.append((fam, S.SPEED_HIGH, cond, next(s for s in sweep.s4_settings("high") if sid == s["sid"] and cond in s["conds"]), 200, 1000, 5))
            keys.append(("high", (fam, str(S.SPEED_HIGH), cond, sid)))
    fs = sweep.s4_settings("fresh")[0]
    fs = dict(fs, seed_numbers=sweep.FRESH_SEEDS)
    for fam in ("alarm_grid_exposure_1_1", "alarm_grid_disappear_2_1"):
        tasks.append((fam, 13.9, "C", fs, 200, 1000, 5))
        keys.append(("fresh", (fam, "13.9", "C", "fresh")))
    n_cells = n_cols = n_diff = 0
    first = []
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        for (blk, key), (row, _) in zip(keys, ex.map(sweep.task, tasks)):
            old = ref[blk][key]
            n_cells += 1
            for col, ov in old.items():
                if col == "cpu_s" or col not in row:
                    continue
                nv = "" if row[col] is None else str(row[col])
                n_cols += 1
                try:
                    same = abs(float(nv) - float(ov)) < 1e-9 if (nv != "" and ov != "" and col not in sweep.TEXT_FIELDS) else nv == ov
                except ValueError:
                    same = nv == ov
                if not same:
                    n_diff += 1
                    if len(first) < 3:
                        first.append("%s: %s old %s new %s" % (key, col, ov[:30], nv[:30]))
    report("27 earlier SIM_4 cells reproduced", n_cells >= 20 and n_diff == 0,
           "%d cells of s4_o2, s4_hc, s4_high and s4_fresh recomputed with the code that contains CG, %d columns compared (cpu_s excluded), %d differ %s" % (
               n_cells, n_cols, n_diff, first))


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

    new_checks(sweep)
    ramp_check()
    s4_checks(sweep)
    s4_cg_checks(sweep)

    print("selfcheck: %d of %d checks passed in %.1f s" % (sum(results), len(results), time.perf_counter() - t0))
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
