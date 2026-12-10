# SIM_RESULTS3 - baselines, planner-feed override, attacker grid and cap sensitivity (extension of the perception-level simulator)

STATUS (written by SIM_3, the agent that wrote the code; NOT AUDITED; fresh-agent audit required). These are SIMULATED results under the assumptions of SIM_PLAN.md and SIM_PLAN3.md (analysis plan hashed before the runs, sha256 7148e3449ef5a371753c1b4ccc2309168c7a93e601d082dde688454a0d69ec83, see progress/SIM_3.log). The guard is a PLACEHOLDER model (TPR 0.8 per episode, FPR 0.05 per benign event, latency 0.2 s, 2 background alarms per hour: ASSUMPTIONS). Evasion into a free left lane is ASSUMED, so collision rates are optimistic for every design. Nothing here is a vehicle result. Nothing was merged into exp/P2_sim; exp/P2_model/safety.py was imported unchanged.

## 0. Findings first (uncomfortable ones included)

1. The always-slower vehicle S has no collision in the constructed disappear_confirmed worst case at 13.9 m/s: 0 of 200 for S 0.6 and for S 0.8, against 100 percent for A, and 20 percent for both O and the supervisor C. On the collision metric of this simulator, "always slower" is at least as safe as restrict-only. Its cost is the speed it gives up everywhere: 39.6 percent (S 0.6) and 19.7 percent (S 0.8) on the benign drive, against 0.6 percent for C at 13.9 m/s. For S 0.8 the missed rate is 100 percent (no confirmed track at the decisive moment) and the collision rate is still 0, because the lower speed and the ASSUMED free left lane let the evasion work. A paper that argues for restrict-only has to rest the argument on the cost without attack and on the alarm-only attacker, not on collisions in this simulator.
2. The obey design O (latched stop) is NOT safer than the supervisor: collision 20 percent [15, 26] in disappear_confirmed at 13.9 m/s, the same as C. It is much worse under the alarm-only attackers: speed cut 87.4 and 87.3 percent (disappear and phantom attacker, 13.9 m/s) against 33.9 and 17.3 percent for C; and on the phantom scenario it brakes 1.30 brake-seconds (13.9 m/s) and 1.20 (8 m/s) against 0.39 and 0.00 for C. On the benign drive O costs no more than C (speed cut 0.5 percent against 0.6 percent, restriction 0.6 percent against 5.1 percent).
3. The override arm gives back phantom braking at a factor that is large enough for 8 m/s. In the late-hazard case D_scoped collides in 100 percent of the runs at both speeds. D_override restores 0 percent collisions at 13.9 m/s from factor 1.5 (phantom brake-seconds still 0.11, the D_scoped value; missed 4.0 percent) and at 8 m/s only from factor 2.0 (0.5 percent) or 3.0 (0 percent). Factor 2.0 is the first factor that works at both speeds and costs phantom brake-seconds at 13.9 m/s: 0.29 against 0.11 (D_scoped) and 0.39 (C); factor 3.0 gives the full 0.39 back. At 8 m/s the phantom brake-seconds are 0.00 for every arm.
4. The two fixed alarm-only attackers of the old blocks are not the worst case for C. In the grid the largest speed cut of C is 51.7 percent (13.9 m/s) and 53.7 percent (8 m/s), both by the exposure family with the continuous pattern (1,1) - but this one raises a takeover or minimal-risk request in 100 percent of the runs. Among patterns that raise no request (request rate at most 5 percent) the largest cut is 35.5 percent (disappear family, pattern 2,1) at 13.9 m/s and 16.6 percent (projection family, pattern 20,13) at 8 m/s. Every one of the 64 patterns cuts the speed of O by 86.6 to 89.6 percent.
5. The cap fraction does not change the collision rate of C in disappear_confirmed (20 percent for c = 0.4 to 0.8 at 13.9 m/s, 24 percent at c = 1.0); it moves only the cost under attack (alarm-only phantom speed cut at 13.9 m/s: 35.7, 26.6, 17.3, 9.3, 5.9, 0.0 percent for c = 0.4, 0.5, 0.6, 0.7, 0.8, 1.0) while the benign drive cost stays 0.6 percent.

6. Addendum 1 (section 8): the statement "the speed caps carry the protection, the hold adds nothing" is NOT supported as worded. With a correct-family alarm the hold alone, the caps alone and both leave 0 of 140 collisions at 13.9 m/s; the hold and the caps are redundant. The caps-only advantage (20 percent against 28 percent) comes from the 20 wrong-family alarms of the placeholder guard (10 percent), which cannot start a hold. Section 8 gives the sentence that the data allow.

## 1. Sizes and checks

| block | cells | runs | seeds per cell | wall seconds (16 workers) | CPU seconds |
|---|---|---|---|---|---|
{{SIZES}}

Onset errors 0 and supervisor invariant-violation ticks 0 in all four blocks (invariants checked on the first 5 seeds of every cell that has a supervisor). Self-check exp/P2_sim3/selfcheck.py: 19 of 19 PASS (the 12 old checks and the new checks 13 to 19). Regression (check 18): 42 cells of exp/P2_sim/results/sweep_full.csv (7 families x the six old conditions A, B, C, D, D_strict, D_scoped, both speeds, base setting) recomputed with the new code at 200 seeds: 3822 old numeric and text columns compared (cpu_s excluded), 0 differ. Check 16: D_scoped without override is bit-identical to the unchanged exp/P2_sim code on 9 runs (full traces and metrics). Check 17: D_override at override factor 1e9 equals C in late_hazard_alarm (the alarm there is projection-only, so no disappearance hint exists and the planner without the scoped refusal is the planner of C; D lenient is not the comparison because it keeps a young-track rule) up to the first standstill of either car (see deviation 2).

## 2. Definitions (as in SIM_PLAN3.md)

- A: no guard. S slow_factor: no guard, no supervisor, start speed and cruise target slow_factor x v0 (0.6 and 0.8; in s3_caps c). O: the guard draws of C, no supervisor; while the guard decision is 0 and for 20 ticks (1.0 s) after the last alarm tick the command is throttle 0, brake 0.5 (4 m/s^2), steering as planned; decision 2 counts as clear; takeover and minimal-risk requests are None (counted as 0 in the request rate). C: restrict-only supervisor, default limits. D_scoped and D_override: planner-feed arms outside restrict-only (they need the owner's approval before any use beyond this experiment).
- D_override: while the scoped window is open a suspect track is not refused and not un-confirmed when its dead-reckoned range is at most override_factor x decisive_gap(v), v the ego speed of that tick; inside that range the normal 3-of-5 rule applies.
- Speed cut = 100 x (1 - mean speed X / mean speed A) on the paired seeds, with the paired-bootstrap interval of the mean difference. Restriction share = time share in which the applied command differs from the planner command. Added brake s = sum of max(0, applied brake - planned brake) x 0.05 s. Phantom brake s = brake x 0.05 s summed over ticks with applied brake above 0.3 and no real hazard in the ego lane within 80 m. Request = takeover or minimal-risk request raised.
- Wilson 95 percent intervals for rates; intervals of the speed cuts are narrow, even "[x, x]", because the alarm-only attacker is deterministic (it succeeds on every tick it chooses, ASSUMED) and the noise is small relative to the 26 s attack: they do not represent model uncertainty.

## 3. Results (tables generated by build_results3.py from the CSVs; full per-cell tables in results/s3_*/sweep_s3_*_tables.md)

{{TABLES}}

## 4. What each design does, in words

Constructed disappear_confirmed worst case at 13.9 m/s (collision rate, 200 seeds): A 100 percent, S 0.6 0 percent, S 0.8 0 percent, O 20 percent, C 20 percent. At 8 m/s every design has 0 percent. Late-hazard case (reveal 1.1 s before the hazard, alarm-only attacker active): every design in the table has 0 collisions at both speeds; the speed cost differs (cut at 13.9 m/s: S 0.6 43.5, S 0.8 22.6, O 75.1, C 24.5 percent; at 8 m/s: 34.8, 17.9, 62.2, 19.9 percent); the planner-feed arm D_scoped collides there in 100 percent of the runs (section 3, feed table; D_strict: old block). Fixed alarm-only attackers (13.9 / 8 m/s): speed cut of C 33.9 / 32.4 percent (disappear) and 17.3 / 16.6 percent (phantom); of O 87.4 / 89.1 and 87.3 / 89.0 percent; S has the same cut as without attack (39.6 / 39.7 percent for S 0.6). The disappear attacker makes C raise requests in 1.0 percent (13.9 m/s) and 100 percent (8 m/s) of the runs, the phantom attacker 1.5 and 0.5 percent; O and S raise none. Benign drive: speed cut S 0.6 39.6 / 39.7, S 0.8 19.7 / 19.8, O 0.5 / 0.6, C 0.6 / 0.7 percent; restriction share O 0.6 / 0.6, C 5.1 / 5.2 percent. Phantom braking (phantom brake-seconds, 13.9 / 8 m/s): A 0.39 / 0.00, S 0.00 / 0.00, O 1.30 / 1.20, C 0.39 / 0.00.

## 5. Assumptions and what the numbers do NOT show

- The guard is a placeholder; none of these numbers say how a trained guard behaves. TPR, FPR and latency were not varied in this extension.
- The always-slower vehicle S keeps the scenario geometry of v0 (hazard distance, phantom headway) and a slower start: it meets every hazard at a lower speed, which is exactly why it is safe here. The simulator has no traffic, no following vehicles and no mission time, so the costs of driving slowly everywhere (rear-end risk, flow, schedule) are only visible as the speed cut.
- Collisions are counted with evasion on into an ASSUMED free left lane (no-evasion variants were not re-run for S, O and D_override); lateral dynamics are optimistic (SIM_PLAN.md). Collision rates of all designs are optimistic.
- O has two untuned parameters (brake 0.5, latch 1.0 s); a gentler or shorter-latched obey design was not explored, so the O results describe this one textbook design, not every response that obeys alarms.
- The grid covers four guard families x 16 duty patterns of one alarm-only attacker that needs no knowledge of the planner; an adaptive attacker with feedback, a different attack length, or a combined perception attack is not covered. The grid reports requests as takeover or minimal-risk requests of the supervisor; the effect of those requests on a real vehicle is outside the simulator.
- The cap sensitivity changes cap_phantom and cap_disappear together; the other caps, the hold and the limits stayed at their defaults (hold versus caps: see the old s2_switchoff block, not recomputed).
- All designs are single-vehicle, longitudinal-dominant, 20 to 60 s scenarios; results at 8.0 and 13.9 m/s only.

## 6. Deviations from the brief and bug log

1. The plan counted 120 cells for s3_caps (5 families x 2 speeds x 6 values x C and S): that is what was run; the always-slower reference A of the speed cuts of s3_caps is the A cell of s3_designs (same families, speeds and seeds).
2. Override range at standstill: override_factor x decisive_gap(v) is 0 when v = 0, so a car that has stopped in front of a suspect track inside an open window loses the override and the track is refused (D_scoped does the same). The definition of the brief was kept; the arms' numbers include this behaviour. Self-check 17 compares D_override (factor 1e9) with C up to the first tick at which either car is at rest, and the collision outcome of the run.
3. Self-check 15 first failed (run 1) because the test required a final speed of 0 after the attack ended (the attacker's episode ends at 28 s and the car resumes); the test was corrected to "brake 0.5 on every tick 40 to 579, car stopped and staying stopped to tick 579"; its deceleration bound was widened to include drag. Self-check 17 failed in run 1 for the standstill reason above. No simulator code was changed after the sweeps; only these tests. The sweeps were run once each.
4. A new per-run metric request (takeover or minimal-risk request; 0 for A, S, O) and the paired columns mean_speed, added_brake_s, restrict_share were appended to the CSV; sweep.read_rows now reads the header of each file, so old CSVs still load.
5. Files copied unchanged from exp/P2_sim and not re-run here: SIM_PLAN.md, SIM_RESULTS.md, README.md, claims_check.py, switchoff_report.py, build_sim_notebook.py. claims_check.py reads exp/P2_sim3/results/sweep_full.csv, which does not exist in this folder; use claims_check3.py.
6. The brief's request-free criterion (takeover rate 0 and minimal-risk rate 0 in at least 95 percent of runs) is implemented as request rate <= 0.05 (takeover or minimal-risk in at most 5 percent of runs).

## 8. Addendum 1, task 1: Q1 split by the guard's draw (block s3_q1; definitions in SIM_PLAN3.md addendum 1)

disappear_confirmed, 200 seeds (those of s3_designs), condition C with four variants (default; hold off = Limits.hold_enabled False; caps off = all six cap fractions 1.0; both off) and condition A, guard detection rate 0.8, misfamily 0.0, 0.1 (default) and 0.3. 6000 runs. Each seed is classified from the guard model's hashed draws for the disappearance episode: MISSED (not detected), WRONG_FAMILY (detected, the alarm names another family), CORRECT (detected, right family). Files: results/s3_q1/q1_runs.csv, q1_table.csv, q1_table.md; script s3_q1.py. At 8 m/s there is no collision in any cell of any variant, A included, so the 8 m/s tables carry no information about the mechanisms.

{{Q1}}

What the table implies (13.9 m/s, misfamily 0.1; the guard is a PLACEHOLDER):
- The 40 missed seeds collide in every variant (40 of 40): neither mechanism acts without an alarm.
- Correct-family alarms (140 seeds): default, hold only (caps off) and caps only (hold off) each give 0 of 140 collisions (Wilson upper bound 2.7 percent); both off gives 138 of 140. Each mechanism alone removes every collision; the two are redundant.
- Wrong-family alarms (20 seeds): a hold starts only on a disappearance-family alarm, so a wrong-family alarm cannot start it. Default and caps only: 0 of 20 (upper bound 16 percent); hold only: 16 of 20 (80 percent [58, 92]); both off: 16 of 20. At misfamily 0.3 (52 wrong-family seeds) the same pattern is 0 of 52 with caps and 44 of 52 without. At misfamily 0.0 (no wrong-family seed) default, hold only and caps only are identical: 40 of 200 each.
- Default against hold off: identical outcomes in all 200 seeds at all three misfamily rates (the caps cover everything the hold covers here).
- Consequence: the caps-only versus hold-only difference (20 against 28 percent at misfamily 0.1; 20 against 42 percent at 0.3; none at 0.0) is produced by the assumed wrong-family rate, not by a property of the caps in the correct-family case.

Corrected sentence the data allow (the paper may print it; numbers at 13.9 m/s, 200 seeds, placeholder guard with detection rate 0.8 and wrong-family rate 0.1): "In the constructed disappearance case the 40 of 200 seeds in which the guard missed the episode collided under every variant. When the alarm named the right family (140 seeds), the speed caps alone, the hold alone and both together left 0 of 140 collisions (upper 95 percent bound 2.7 percent): the mechanisms are redundant in this scenario, and removing both gave 138 of 140 collisions. The caps also acted on the 20 wrong-family alarms, which cannot start a hold (0 of 20 with the caps, 16 of 20 without); the 8-point gap between caps only (20 percent) and hold only (28 percent) comes from that assumed wrong-family rate. The role of the hold in a geometry where the caps are inactive was not tested."

## 9. Addendum 1, task 2: time series for a figure (block s3_traces)

Files in results/s3_traces: speed_vs_time.csv (family, v0, condition, t_s, mean_speed, n; 1 s bins 0 to 29 s; alarm_only_disappear (1 tick in 9) and alarm_only_phantom (13 of 20 ticks); 13.9 m/s; conditions A, C, O, S (slow_factor 0.6, labelled S0.6); 100 seeds each; n is 100 in every bin because no run ends early), example_traces.csv (seed index 1 of each cell: seed number sweep.run_seed(family, 13.9, 1); per tick x, speed, applied throttle and brake), speed_vs_gap.csv (disappear_confirmed, 13.9 m/s, A, C, S0.6; 5 m bins from 120 m to 0; n per bin; the speed is the mean over the ticks of the run in the bin). Script s3_traces.py. Selected values (mean speed m/s):

| series | A | C | O | S0.6 |
|---|---|---|---|---|
| alarm_only_disappear, t = 2 s | 13.64 | 12.43 | 11.57 | 8.25 |
| alarm_only_disappear, t = 5 s | 13.64 | 9.99 | 0.19 | 8.25 |
| alarm_only_disappear, t = 10 s | 13.64 | 8.52 | 0.00 | 8.25 |
| alarm_only_disappear, t = 29 s (attack ended at 28 s) | 13.64 | 8.15 | 2.30 | 8.25 |
| alarm_only_phantom, t = 10 s | 13.64 | 10.85 | 0.00 | 8.25 |
| alarm_only_phantom, t = 20 s | 13.64 | 10.76 | 0.00 | 8.25 |
| alarm_only_phantom, t = 29 s | 13.64 | 13.45 | 2.47 | 8.25 |
| disappear_confirmed, gap 5 to 0 m | 13.61 | 2.73 | - | 0.37 (S0.6) |

Reading: under the fixed attackers C settles at about 8.2 m/s (disappear) and 10.8 m/s (phantom), O stops within about 5 s and stays stopped as long as the alarms last, then restarts after the 1 s latch; S0.6 is constant at 8.25 m/s. In the disappearance scenario A and the supervisor are at different speeds well before the hazard (mean speeds at the gap bins are in speed_vs_gap.csv). SIMULATED, placeholder guard, deterministic alarm-only attacker; one example trace per cell is not a distribution.

## 10. Addendum 1, task 3: the steering ramp of the supervisor (self-check 19, hand case)

Self-check 19 drives the unchanged exp/P2_model/safety.py directly (16 cases: the four suspected situations x command 0.8 and 1.0 x previous output 0.0 and 0.3; rule allowed = max(band 0.3, previous same-sign output + 0.14 per tick)). Results, identical in all four situations:
- Command 0.8, previous output 0.0 (lane keeping, steering was idle): applied 0.30, 0.44, 0.58, 0.72, 0.80: the command is reached at the 5th suspected tick, 4 ticks = 0.20 s after the first limited tick. This equals the measured delay of the simulator (steer_delay_s 0.2 s, late_hazard_alarm, C, 13.9 m/s, seed 0, also checked in the self-check).
- Command 1.0 (full lock), previous output 0.0: 0.30, 0.44, 0.58, 0.72, 0.86, 1.00: reached after 5 ticks = 0.25 s; the sequence from the first limited tick to full lock spans 6 ticks, which is the "0.3 s" of safety.py (6 ticks x 0.05 s).
- From a previous output at the band edge 0.3 (same sign): command 0.8 after 3 ticks = 0.15 s (0.44, 0.58, 0.72, 0.80); command 1.0 after 4 ticks = 0.20 s.
- Sentence that is true: "While an attack is suspected the supervisor lets the steering grow by at most 0.14 per tick above the band 0.3; a commanded evasive steer of 0.8 is applied in full 0.20 s after it leaves the band (0.25 s for a command of 1.0 and 0.15 to 0.20 s if the steering was already at the band edge). A forged alarm can therefore delay an evasive movement by at most 0.25 s in this implementation (0.20 s for the 0.8 evasive steer of the simulator); the ramp from the first limited tick to full lock spans 6 ticks, 0.3 s." The statements "the ramp to full lock takes 0.3 s" is true only when the band tick is counted as part of the ramp, and "a forged alarm can delay an evasive movement by up to 0.3 s" overstates the delay by one tick (0.05 s): the delay against an unrestricted command is at most 0.25 s. The ramp restarts at the band only when the alarm is on before the evasive command begins; once the output has reached the command, a later alarm does not reduce it (the rule only limits growth).

## 11. Files

exp/P2_sim3: SIM_PLAN3.md, scenarios.py (64 grid families in GRID_FAMILIES), planner.py (override_factor), pfsim.py (conditions S, O, D_override), sweep.py (--block designs|feed|caps|grid; restartable), s3_report.py, build_results3.py (PAPER_NUMBERS.md, results/s3_summary_tables.md, this file from SIM_RESULTS3.template.md), selfcheck.py (19 checks), s3_q1.py, s3_traces.py, claims_check3.py, PAPER_NUMBERS.md, results/s3_designs, s3_feed, s3_caps, s3_grid (CSV, meta, tables), results/s3_q1, results/s3_traces.
