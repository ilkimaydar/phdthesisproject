# SIM_RESULTS4 - round-2 analyses after the blind review of paper B: fresh seeds, evidence-gated obey O2, 22.2 m/s, hold versus caps

STATUS (written by SIM_4, the continuation of SIM_3 and the agent that wrote the code; NOT AUDITED; fresh-agent audit required). SIMULATED results under the assumptions of SIM_PLAN.md, SIM_PLAN3.md and SIM_PLAN4.md (analysis plan hashed before the runs; sha256 in progress/SIM_3.log, line "SIM_PLAN4.md written"). The guard is a PLACEHOLDER model (detection 0.8, wrong-family 0.1, false alarm 0.05 per benign event, latency 0.2 s, dropout 0.05, 2 background alarms per hour unless a block says otherwise). Evasion into a free left lane is ASSUMED. Nothing here is a vehicle result. exp/P2_sim, exp/P2_sim3 and exp/P2_model were not edited; exp/P2_sim4 is a copy of the code of exp/P2_sim3.

## 0. Findings first (uncomfortable ones included)

1. "The caps carry the protection, the hold adds nothing" does not survive where the two mechanisms can differ; the 0-of-140 result was a property of the early alarm. With every alarm correct (detection 1.0, wrong-family 0.0), disappear_confirmed, 200 seeds per cell:
   - 13.9 m/s, latency 0.2 s or 0.5 s, dropout 0.05: default, hold only and caps only are equal within the data (0 to 1 collision of 200; the paired differences have half-widths of 1.9 to 2.1 points).
   - 13.9 m/s, latency 1.0 s, dropout 0.3: default 1 of 200, caps only (hold OFF) 159 of 200, hold only (caps OFF) 199 of 200. Removing the hold raises collisions by 79 points (95 percent interval 72 to 84); removing the caps by 99 points. Neither mechanism is redundant there.
   - 22.2 m/s: removing the caps raises collisions by 8 points (interval 4.4 to 13) already at latency 0.2 s and dropout 0.05 (16 of 200); with dropout 0.3 removing the hold adds 6.5 points (3.2 to 11) at latency 0.2 s.
   - The data exclude, at latency 0.2 s and dropout 0.05 at 13.9 m/s, a hold effect larger than 1.9 points (half-width of the paired interval); in the regimes above the effect is not small.
   So: the caps matter when the alarm is late or the speed is higher, the hold matters when the alarm drops out; "redundant in the early-alarm case" is what the data support.
2. The evidence-gated obey baseline O2 is better than restrict-only against the paper's fixed disappearance attacker (1 alarm tick in 9): speed cut 1.2 percent at 13.9 m/s and 0.4 percent at 8 m/s for O2 against 33.9 and 32.4 percent for C, because O2 never engages on isolated ticks. It is as bad as the plain obey design against a sustained attacker: 87.0 and 88.6 percent speed cut under the phantom attacker (13 of 20 ticks) against 17.3 and 16.6 percent for C, and up to 87.3 percent (13.9 m/s) and 89.2 percent (8 m/s) in the grid patterns with alarms of 3 or more consecutive ticks (O2 cut below 1 percent in 29 of 64 patterns at 13.9 m/s and 24 of 64 at 8 m/s). The O2 collision rate in disappear_confirmed is 20 percent at 13.9 m/s, the same as O and C. The review question "would an evidence-gated obey design make restrict-only unnecessary" is answered: not against a sustained attacker; but the fixed attacker of the paper is the one that favours O2.
3. The searched attacker's maximum is not a seed artefact. On 200 fresh seeds (10001 to 10200) the four winners of the grid change by at most 0.03 percentage points (13.9 m/s: 51.7 percent exposure (1,1) and 35.6 percent disappear (2,1) request-free; 8 m/s: 53.7 and 16.6 percent). The "winner's curse" is zero for the speed cut because the alarm-only attacker is deterministic; what moves is the request rate of the request-free winners: 1.0 percent on the original seeds, 4.0 percent on the fresh seeds (still under the 5 percent threshold, but close). None of the 16 exposure patterns is request-free at either speed.
4. At 22.2 m/s the structure of the constructed worst case is unchanged and so are the weaknesses: A collides in 98 percent, every guard-based design in 20 percent (the guard's miss rate), the always-slower vehicle S 0.6 and S 0.8 in 0 percent (cost: 39.3 and 19.5 percent speed on the benign drive against 0.7 percent for C). The override arm D_override 2.0 keeps the late-hazard collision rate at 0 (D_scoped 100 percent) but at 22.2 m/s it gives back all the phantom braking: 1.05 brake-seconds against 1.02 for C, while D_scoped has 0.32 (a cut of about 69 percent from C). At 13.9 m/s the same factor kept 0.29 of C's 0.39.
5. The calibration of the 22.2 m/s geometry used the first 60 to 100 seeds of the same cells, and the planner needed a changed confirmation range (80 m instead of 50 m) there. In 92 of 100 disappear_confirmed runs under A the planner had commanded braking before the attack (a confirmed track); the "constructed worst case" collides in 98 percent of the runs under A, not 100 percent.

## 0a. Addendum 1: the persistence gate CG (restrict-only supervisor C with decision 0 passed on only from the 3rd, or 6th, consecutive alarm tick) - findings first

1. The gate is not free. With a guard whose alarm drops out or comes late, the gate delays the supervisor and collisions rise in the vanished-hazard case (disappear_confirmed, detection 1.0, correct family, 200 seeds). At 13.9 m/s, latency 1.0 s: CG k=3 collides in 14 of 200 runs at dropout 0.05 (C default: 1 of 200; difference 6.5 points, interval 3.1 to 11) and in 79 of 200 at dropout 0.3 (C: 1 of 200; 39 points, 32 to 46). With k = 6 it is worse: 76 of 200 at latency 0.2 s and dropout 0.3. At 22.2 m/s CG k=3 collides in 24 of 200 (latency 1.0 s, dropout 0.3) against 16 of 200 for C. With the default guard (dropout 0.05, latency 0.2 s) the gate costs nothing measurable: disappear_confirmed 40 of 200 for C and CG k=3 at 13.9 and 22.2 m/s (paired difference 0.0, interval -1.5 to 1.5), 42 of 200 for k=6 at 13.9 m/s (the two extra collisions are wrong-family seeds, 2 of 20).
2. The gate does not remove the cost of a SUSTAINED alarm. The continuous exposure pattern (1,1) still cuts speed by 51.5 percent at 13.9 m/s and 53.5 percent at 8 m/s with CG k=3 (C: 51.7 and 53.7), with requests in 100 percent of the runs. The "17 to 52 percent" exposure of C against sustained alarms remains for CG: alarm_only_phantom (13 of 20 ticks) 10.4 percent (k=3) and 5.7 percent (k=6) at 13.9 m/s against 17.3 percent for C; the gate only removes the first ticks of each alarm burst.
3. The gate removes the exposure to SPARSE alarms: alarm_only_disappear (1 tick in 9) cut 0.1 percent at 13.9 and 8 m/s and 0.0 percent at 22.2 m/s for CG k=3 against 33.9, 32.4 and 32.6 percent for C; the fresh-seed winner disappear (2,1): 0.1 percent (13.9 m/s) and 0.3 percent (8 m/s) against 35.6 and 37.7 percent. The request rate under the 1-in-9 attacker is 1.0, 1.5 and 0.0 percent for CG k=3 (C: 1.0, 100 and 100 percent). Against a sparse attacker O2 loses 1.2, 0.4 and 0.6 percent, CG 0.1, 0.1 and 0.0.
4. Nothing else changes: phantom brake-seconds equal C (0.39 at 13.9 m/s; 1.03 against 1.02 at 22.2 m/s); benign-drive restriction share 5.0 percent (C 5.1) and request rate 12 percent at 13.9 m/s for C, CG 3 and CG 6; collisions in disappear_confirmed unchanged (above).
5. Reading rule of the plan (dominance): in the regime of the placeholder default guard (latency 0.2 s, dropout 0.05) CG k=3 is not worse than C on any measured axis and better on the sparse-attacker speed cut, the sustained phantom attacker (10.4 against 17.3 percent) and the request rate at 8 and 22.2 m/s; it dominates O2 (O2 loses 87 to 89 percent under sustained alarms, CG 5.7 to 12.7 percent; the collision rates are equal) but it does not dominate S 0.6 (S has 0 collisions in the vanished-hazard case and loses 39 to 40 percent of the speed everywhere). Outside that regime (late or dropping alarms) CG trades collisions for availability.

## 1. Sizes and checks

| block | cells | runs | seeds per cell | wall seconds (16 workers) | CPU seconds |
|---|---|---|---|---|---|
{{SIZES}}

Zero onset errors and zero supervisor invariant-violation ticks in all four blocks. Self-check exp/P2_sim4/selfcheck.py: 27 of 27 PASS (the 19 earlier checks and the new checks 20 to 27; checks 25 to 27 belong to addendum 1: CG with persist_k 1 equals C on four families; the gate behaviour on a continuous alarm and under the sparse attacker; 23 cells of the earlier SIM_4 blocks reproduced with the code that contains CG, 2254 columns, 0 differ). Regression: check 18 recomputed 42 cells of exp/P2_sim/results/sweep_full.csv (all six old conditions) with the SIM_4 code: 3822 columns compared, 0 differ. Check 20 recomputed 61 shared cells of exp/P2_sim3/results (55 of s3_designs over A, S 0.6, S 0.8, O, C and 6 of s3_feed D_override 2.0): 5978 columns compared, 0 differ. Check 21 (O2): gate 1 equals O on three families; the 1-tick-in-9 attacker never engages O2; under a continuous alarm O2 applies the planner command on the first two alarm ticks, brake 0.5 from the third and releases at tick 580. Check 22 (22.2 m/s onsets): the static timeline check passes for six of six families; 0 OnsetErrors in 90 runs; 92 of 100 disappear_confirmed runs under A brake before the onset. Check 23: the cruise equilibrium at 22.2 m/s is 21.555 m/s (computed 21.56). Check 24: the fresh seed numbers clash with no run_seed number of the 64 grid families. claims_check4.py: 53 of 53 claims match (33 for the first four blocks, 20 for CG). The threshold 85 of 100 in check 22 was set while writing the check, after the calibration runs (the plan reports the fraction).

## 2. Definitions (as in SIM_PLAN4.md)

- O2: guard draws of C, no supervisor; engaged at the first tick at which the alarm (decision 0) has lasted 3 ticks in a row; while engaged throttle 0, brake 0.5, steering as planned; every alarm tick refreshes the latch; released when more than 20 ticks (1.0 s) passed since the last alarm tick. Requests are None (0 in the request rate).
- 22.2 m/s: planner confirmation range 80 m; disappear_confirmed: hazard start gap 170 m, attack at a gap of 65 m for 3.0 s (the static onset rule needs at least 63.1 m); late_hazard_alarm: start gap 170 m, alarm from a gap of 96 m, hazard revealed 1.1 s before it is reached; the other four families unchanged. Cruise equilibrium of the planner's throttle law 21.56 m/s.
- Hold versus caps: C with detection rate 1.0 and wrong-family rate 0.0, latency 0.2, 0.5, 1.0 s and dropout 0.05, 0.3; variants default, hold OFF (Limits.hold_enabled False), caps OFF (six cap fractions 1.0; the throttle limit 0.3 stays), both OFF (this is NOT condition A: the throttle limit and the other supervisor rules remain, which is why both OFF collides in 15 to 62 percent of the runs at 22.2 m/s but in 98 to 100 percent at 13.9 m/s). The half-width (hw) of the paired interval is the largest difference the data exclude around the observed difference; the margin is chosen by the reader.
- Statistics as before: Wilson, paired bootstrap, Newcombe; not adjusted for the number of cells; seeds are independent trials of an assumed world.

## 3. Task 1: the searched attacker on fresh seeds (block s4_fresh)

{{FRESH}}

## 4. Task 2: the evidence-gated obey baseline O2 (block s4_o2)

{{O2}}

## 5. Task 3: 22.2 m/s (block s4_high)

{{HIGH}}

## 6. Task 4: hold versus caps where they can differ (block s4_hc)

{{HC}}

## 6a. Addendum 1: the persistence gate CG (block s4_cg, plan addendum 1)

CG = condition C with a gate in pfsim.py: decision 0 reaches the supervisor only from the persist_k-th consecutive alarm tick on (persist_k 3 = 0.15 s; sensitivity row 6 = 0.30 s) and drops with the alarm; earlier alarm ticks are shown as clear; safety.py is untouched. Six families at 8.0, 13.9 and 22.2 m/s plus the fresh-seed grid winners at 8.0 and 13.9 m/s, conditions A, C, O2, S 0.6, CG 3, CG 6, 200 seeds; 144 cells, 28,800 runs.

{{CG}}

### The gate with a dropping-out or late alarm (block s4_cghc; detection 1.0, wrong-family 0.0; C default of block s4_hc as reference)

{{CGHC}}

## 7. What each result implies for the sentences of paper B

| sentence or claim of paper B | status after this round | why |
|---|---|---|
| "The speed caps carry the protection; the hold adds nothing (measurable)" | WEAKENED to "redundant when the alarm is early and correct; not redundant otherwise" | 13.9 m/s, latency 1.0 s, dropout 0.3: default 1 of 200, hold OFF 159, caps OFF 199; 22.2 m/s: removing the caps +8 points at latency 0.2 s. The earlier 0 of 140 was the early-alarm regime. |
| The attacker maximum of 51.7 percent (13.9 m/s) is "a search optimum on the same seeds" | SURVIVES (winner's curse about 0 points); caveat stays that it is one attacker model searched over 64 patterns | fresh-seed cuts differ by at most 0.03 points |
| "36 percent without a request" | SURVIVES numerically (35.6 percent on fresh seeds) but the request rate of that pattern is 4.0 percent on fresh seeds against 1.0 percent, and no exposure pattern is request-free; the threshold remains fragile | s4_fresh |
| Restrict-only against "obey" baselines | WEAKENED: against sustained alarms C is better than O and O2 (17 to 52 percent against 87 to 89 percent speed cut); against isolated alarms (the paper's fixed disappearance attacker, 1 tick in 9) the gated baseline O2 loses 1.2 percent, C 33.9 percent | s4_o2 |
| "Q1: 100 to 20 percent" | UNCHANGED as a restatement of the assumed miss rate; at 22.2 m/s A is 98 percent and every guard design 20 percent; S 0.6 and S 0.8 give 0 percent | s4_high |
| "The 0.6 percent benign cost" | UNCHANGED, still conditional on the placeholder false-alarm rates; at 22.2 m/s it is 0.7 percent (S 0.6 39.3, S 0.8 19.5, O and O2 0.4 percent). Not tested here: sensitivity to false-alarm rates | s4_high |
| Feed arms: "alarm-scoped feed cut phantom braking by 71 percent" and the override factor 2.0 | SURVIVES at 13.9 m/s for D_scoped; at 22.2 m/s D_scoped cuts about 69 percent (0.32 against 1.02) but collides in 100 percent of the late-hazard runs, and D_override 2.0 (0 percent collisions) returns all of the phantom braking (1.05) | s4_high |
| "Results at 8.0 and 13.9 m/s only" limit | PARTLY ADDRESSED: one higher speed added; no lead vehicle, no friction limit, no measured guard | s4_high |
| "Restrict-only is exposed to alarm-only attackers" (availability) | CHANGED: the exposure to sparse alarms is a property of the supervisor's trigger rule, not of alarm-driven responses: a 3-tick persistence gate in front of the same supervisor removes it (35.6 to 0.1 percent speed cut for the (2,1) pattern) at no measured collision cost with the default guard; the exposure to sustained alarms stays (exposure (1,1): 51.5 percent) | s4_cg |
| "Restrict-only plus an evidence gate" as a design | NEW, with a stated price: CG k=3 equals C on collisions, phantom braking and benign cost with the default guard and is better against sparse attackers; with a late or dropping alarm it raises collisions (13.9 m/s, latency 1.0 s: 14 of 200 at dropout 0.05, 79 of 200 at dropout 0.3, C 1 of 200); it dominates O2 on the measured axes, not S 0.6 on collisions | s4_cg, s4_cghc |
| Hold effect "no measurable benefit" with an interval of (-1.5, 1.5) | REPLACE by the half-widths of s4_hc (1.9 to 6.5 points) and by the regimes where the difference is large | s4_hc |

## 8. Assumptions and what the numbers do NOT show

- The guard is a placeholder with an alarm window that follows the true episode (detection and wrong-family rates, latency and dropout are parameters, not measurements); the hold-versus-caps result describes this guard family only. Not run: sensitivity of the benign cost to the false-alarm rate (review weakness 1), a measured alarm trace, a moving or lead vehicle, a friction circle.
- The 22.2 m/s geometry is a design choice of this plan (planner confirmation range 80 m, hazard start gap 170 m, attack gap 65 m, late-hazard alarm gap 96 m); another choice would give other numbers. The planner change affects all conditions of that speed. The calibration of the geometry used trial runs on the first seeds of the disappear_confirmed cell.
- The fresh-seed run tests seed variation only; the attacker, the pattern family and the alarm-only assumption (the attacker succeeds on every tick it chooses and has no effect on perception) are unchanged, so the zero winner's curse says nothing about a different attacker or a trained guard.
- both OFF keeps the throttle limit and the other supervisor rules; it is not the unguarded vehicle.
- O2 has fixed parameters (gate 3 ticks, brake 0.5, clear 1.0 s); other gates were not explored (a 3-tick gate is defeated by an attacker that holds the alarm 3 ticks).
- Collisions are counted with evasion into an ASSUMED free left lane; the point-mass lateral model is optimistic.
- Intervals describe seed variation in a nearly deterministic world and are not adjusted for the number of cells.

## 9. Deviations from the brief and the plan

0. Addendum 1 (CG): all six families were run at 22.2 m/s (the brief named disappear_confirmed at 22.2 m/s only); the fresh-seed grid winners were run at both speeds (three families, the four winners are among them); block s4_cghc was added (the gate with dropout and latency) because a persistence gate delays an alarm with dropouts; the alarm events and the trace decision of CG are those of the gated output.

1. The speed-specific 22.2 m/s geometry was chosen from calibration runs before the plan was hashed (stated in the plan); those seeds are part of the block.
2. The planner confirmation range at 22.2 m/s is 80 m (the brief did not mention the planner); the plan lists it.
3. The threshold of 85 of 100 in selfcheck 22 was fixed when the check was written; the plan only asked to report the fraction (it is 92 of 100).
4. Task 1 context runs: the 16 patterns of the exposure family and the two non-exposure winners (18 families, 144 cells); the winners disappear (2,1) and projection (20,13) are also run at the other speed.
5. O2 in the grid patterns of task 1 is in s4_fresh (fresh seeds); the 64 patterns with the original seeds are in s4_o2.
6. Files copied from exp/P2_sim3 and not re-run here: SIM_PLAN.md, SIM_PLAN3.md, SIM_RESULTS.md, SIM_RESULTS3.md, PAPER_NUMBERS.md, README.md, claims_check.py, claims_check3.py, s3_report.py, s3_q1.py, s3_traces.py, build_results3.py, switchoff_report.py, build_sim_notebook.py (they read results folders that do not exist in exp/P2_sim4 or belong to exp/P2_sim3; use claims_check4.py).

## 10. Files

exp/P2_sim4: SIM_PLAN4.md (with addendum 1), scenarios.py (SPEC_HIGH, family_spec(family, v0)), pfsim.py (conditions O2 and CG), sweep.py (--block s4_fresh|s4_o2|s4_high|s4_hc|s4_cg|s4_cghc; fixed seed lists), s4_report.py, build_results4.py (PAPER_NUMBERS4.md and this file from SIM_RESULTS4.template.md), selfcheck.py (27 checks), claims_check4.py (53 claims), PAPER_NUMBERS4.md, results/s4_fresh, s4_o2, s4_high, s4_hc, s4_cg, s4_cghc (CSV, meta, tables).
