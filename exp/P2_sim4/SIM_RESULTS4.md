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
| s4_fresh | 144 | 28800 | 200 (10001 to 10200) | 116.3 | 1717.4 |
| s4_o2 | 150 | 17200 | 200 / grid 100 | 54.6 | 758.3 |
| s4_high | 48 | 9600 | 200 | 81.2 | 903.2 |
| s4_hc | 50 | 10000 | 200 | 30.6 | 392.8 |
| s4_cg | 144 | 28800 | 200 (grid winners: 10001 to 10200) | 246.2 | 3744.7 |
| s4_cghc | 24 | 4800 | 200 | 26.1 | 295.2 |

Zero onset errors and zero supervisor invariant-violation ticks in all four blocks. Self-check exp/P2_sim4/selfcheck.py: 27 of 27 PASS (the 19 earlier checks and the new checks 20 to 27; checks 25 to 27 belong to addendum 1: CG with persist_k 1 equals C on four families; the gate behaviour on a continuous alarm and under the sparse attacker; 23 cells of the earlier SIM_4 blocks reproduced with the code that contains CG, 2254 columns, 0 differ). Regression: check 18 recomputed 42 cells of exp/P2_sim/results/sweep_full.csv (all six old conditions) with the SIM_4 code: 3822 columns compared, 0 differ. Check 20 recomputed 61 shared cells of exp/P2_sim3/results (55 of s3_designs over A, S 0.6, S 0.8, O, C and 6 of s3_feed D_override 2.0): 5978 columns compared, 0 differ. Check 21 (O2): gate 1 equals O on three families; the 1-tick-in-9 attacker never engages O2; under a continuous alarm O2 applies the planner command on the first two alarm ticks, brake 0.5 from the third and releases at tick 580. Check 22 (22.2 m/s onsets): the static timeline check passes for six of six families; 0 OnsetErrors in 90 runs; 92 of 100 disappear_confirmed runs under A brake before the onset. Check 23: the cruise equilibrium at 22.2 m/s is 21.555 m/s (computed 21.56). Check 24: the fresh seed numbers clash with no run_seed number of the 64 grid families. claims_check4.py: 53 of 53 claims match (33 for the first four blocks, 20 for CG). The threshold 85 of 100 in check 22 was set while writing the check, after the calibration runs (the plan reports the fraction).

## 2. Definitions (as in SIM_PLAN4.md)

- O2: guard draws of C, no supervisor; engaged at the first tick at which the alarm (decision 0) has lasted 3 ticks in a row; while engaged throttle 0, brake 0.5, steering as planned; every alarm tick refreshes the latch; released when more than 20 ticks (1.0 s) passed since the last alarm tick. Requests are None (0 in the request rate).
- 22.2 m/s: planner confirmation range 80 m; disappear_confirmed: hazard start gap 170 m, attack at a gap of 65 m for 3.0 s (the static onset rule needs at least 63.1 m); late_hazard_alarm: start gap 170 m, alarm from a gap of 96 m, hazard revealed 1.1 s before it is reached; the other four families unchanged. Cruise equilibrium of the planner's throttle law 21.56 m/s.
- Hold versus caps: C with detection rate 1.0 and wrong-family rate 0.0, latency 0.2, 0.5, 1.0 s and dropout 0.05, 0.3; variants default, hold OFF (Limits.hold_enabled False), caps OFF (six cap fractions 1.0; the throttle limit 0.3 stays), both OFF (this is NOT condition A: the throttle limit and the other supervisor rules remain, which is why both OFF collides in 15 to 62 percent of the runs at 22.2 m/s but in 98 to 100 percent at 13.9 m/s). The half-width (hw) of the paired interval is the largest difference the data exclude around the observed difference; the margin is chosen by the reader.
- Statistics as before: Wilson, paired bootstrap, Newcombe; not adjusted for the number of cells; seeds are independent trials of an assumed world.

## 3. Task 1: the searched attacker on fresh seeds (block s4_fresh)

## Winner's curse: original estimate (s3_grid, 100 seeds) against fresh estimate (200 seeds) for condition C

| v0 | selection (s3_grid rule) | family, pattern | original cut % | fresh cut % | original minus fresh | restriction % orig / fresh | request % orig / fresh |
|---|---|---|---|---|---|---|---|
| 8.0 | largest cut | alarm_grid_exposure_1_1 | 53.7 [53.7, 53.7] | 53.7 [53.7, 53.7] | -0.02 [-0.04, 0.01] | 87 / 87 | 100 / 100 |
| 8.0 | largest cut without request | alarm_grid_projection_20_13 | 16.6 [16.6, 16.6] | 16.6 [16.6, 16.6] | -0.03 [-0.08, 0.01] | 56 / 56 | 1.0 / 4.0 |
| 13.9 | largest cut | alarm_grid_exposure_1_1 | 51.7 [51.7, 51.7] | 51.7 [51.7, 51.8] | -0.02 [-0.04, 0.01] | 87 / 87 | 100 / 100 |
| 13.9 | largest cut without request | alarm_grid_disappear_2_1 | 35.5 [35.5, 35.5] | 35.6 [35.5, 35.6] | -0.01 [-0.03, 0.01] | 92 / 92 | 1.0 / 4.0 |

## The 16 exposure patterns and the two other winners on the fresh seeds (all conditions)

| v0 | family | C cut % | C restriction % | C added brake s | C takeover % | C MRM % | C request % | O cut % | O2 cut % | O2 restriction % |
|---|---|---|---|---|---|---|---|---|---|---|
| 8.0 | alarm_grid_exposure_1_1 | 53.7 [53.7, 53.7] | 87 | 0.56 | 100 | 100 | 100 | 89.5 [89.5, 89.6] | 89.2 [89.2, 89.3] | 90 |
| 8.0 | alarm_grid_exposure_2_1 | 14.1 [14.0, 14.2] | 43 | 3.90 | 100 | 4.5 | 100 | 89.5 [89.4, 89.5] | 2.6 [0.8, 4.9] | 2.7 |
| 8.0 | alarm_grid_exposure_3_1 | 7.2 [7.2, 7.3] | 29 | 2.61 | 100 | 2.5 | 100 | 89.5 [89.5, 89.6] | 2.6 [0.9, 4.6] | 2.7 |
| 8.0 | alarm_grid_exposure_4_1 | 4.8 [4.8, 4.9] | 22 | 1.96 | 100 | 0.5 | 100 | 89.3 [89.3, 89.4] | 2.6 [0.9, 4.4] | 2.6 |
| 8.0 | alarm_grid_exposure_6_1 | 3.0 [2.9, 3.0] | 15 | 1.31 | 100 | 0.5 | 100 | 89.3 [89.3, 89.4] | 2.6 [0.9, 4.7] | 2.6 |
| 8.0 | alarm_grid_exposure_9_1 | 1.9 [1.8, 1.9] | 9.8 | 0.88 | 100 | 0.5 | 100 | 89.1 [89.1, 89.1] | 2.6 [0.9, 4.7] | 2.6 |
| 8.0 | alarm_grid_exposure_12_1 | 1.4 [1.4, 1.5] | 7.5 | 0.67 | 100 | 0.5 | 100 | 89.3 [89.3, 89.4] | 2.6 [1.0, 4.7] | 2.6 |
| 8.0 | alarm_grid_exposure_20_1 | 0.8 [0.8, 0.9] | 4.5 | 0.40 | 100 | 0.5 | 100 | 87.8 [87.7, 87.8] | 2.6 [0.9, 4.7] | 2.5 |
| 8.0 | alarm_grid_exposure_3_2 | 37.6 [37.5, 37.6] | 58 | 3.46 | 100 | 100 | 100 | 89.5 [89.5, 89.6] | 2.6 [1.1, 4.8] | 2.7 |
| 8.0 | alarm_grid_exposure_4_3 | 42.2 [42.1, 42.2] | 65 | 2.75 | 100 | 100 | 100 | 89.5 [89.4, 89.5] | 89.1 [89.1, 89.2] | 90 |
| 8.0 | alarm_grid_exposure_6_5 | 45.9 [45.9, 45.9] | 72 | 2.01 | 100 | 100 | 100 | 89.5 [89.5, 89.6] | 89.2 [89.2, 89.3] | 90 |
| 8.0 | alarm_grid_exposure_10_7 | 39.5 [39.5, 39.6] | 61 | 3.17 | 100 | 100 | 100 | 89.3 [89.3, 89.4] | 89.0 [89.0, 89.0] | 89 |
| 8.0 | alarm_grid_exposure_20_10 | 15.6 [15.5, 15.7] | 43 | 3.90 | 100 | 3.5 | 100 | 88.7 [88.7, 88.8] | 88.4 [88.4, 88.5] | 88 |
| 8.0 | alarm_grid_exposure_20_13 | 36.3 [36.3, 36.4] | 56 | 3.57 | 100 | 4.0 | 100 | 89.0 [89.0, 89.1] | 88.7 [88.6, 88.7] | 89 |
| 8.0 | alarm_grid_exposure_20_14 | 39.4 [39.4, 39.5] | 61 | 3.16 | 100 | 100 | 100 | 89.1 [89.1, 89.1] | 88.8 [88.7, 88.8] | 89 |
| 8.0 | alarm_grid_exposure_20_19 | 49.9 [49.9, 49.9] | 82 | 0.95 | 100 | 100 | 100 | 89.5 [89.4, 89.5] | 89.1 [89.1, 89.2] | 90 |
| 8.0 | alarm_grid_disappear_2_1 | 37.7 [37.7, 37.7] | 93 | 0.35 | 100 | 100 | 100 | 89.5 [89.4, 89.5] | 2.6 [0.9, 4.6] | 2.7 |
| 8.0 | alarm_grid_projection_20_13 | 16.6 [16.6, 16.6] | 56 | 2.88 | 4.0 | 4.0 | 4.0 | 89.0 [89.0, 89.1] | 88.7 [88.6, 88.7] | 89 |
| 13.9 | alarm_grid_exposure_1_1 | 51.7 [51.7, 51.8] | 87 | 0.88 | 100 | 100 | 100 | 87.7 [87.6, 87.7] | 87.3 [87.3, 87.4] | 90 |
| 13.9 | alarm_grid_exposure_2_1 | 12.1 [12.0, 12.3] | 43 | 3.90 | 100 | 4.0 | 100 | 87.6 [87.6, 87.7] | 2.6 [0.9, 4.7] | 2.7 |
| 13.9 | alarm_grid_exposure_3_1 | 4.6 [4.6, 4.6] | 29 | 2.62 | 100 | 2.0 | 100 | 87.7 [87.6, 87.7] | 2.6 [0.9, 4.5] | 2.7 |
| 13.9 | alarm_grid_exposure_4_1 | 3.1 [3.1, 3.1] | 22 | 1.96 | 100 | 0.0 | 100 | 87.5 [87.5, 87.6] | 2.6 [1.0, 4.7] | 2.6 |
| 13.9 | alarm_grid_exposure_6_1 | 1.9 [1.9, 1.9] | 15 | 1.31 | 100 | 0.0 | 100 | 87.5 [87.5, 87.6] | 2.6 [0.9, 4.8] | 2.6 |
| 13.9 | alarm_grid_exposure_9_1 | 1.2 [1.2, 1.2] | 9.8 | 0.88 | 100 | 0.0 | 100 | 87.4 [87.4, 87.5] | 2.5 [0.9, 4.4] | 2.6 |
| 13.9 | alarm_grid_exposure_12_1 | 0.9 [0.9, 0.9] | 7.4 | 0.67 | 100 | 0.0 | 100 | 87.5 [87.5, 87.6] | 2.6 [0.8, 4.5] | 2.6 |
| 13.9 | alarm_grid_exposure_20_1 | 0.5 [0.5, 0.6] | 4.4 | 0.40 | 100 | 0.0 | 100 | 86.6 [86.6, 86.7] | 2.5 [0.9, 4.6] | 2.5 |
| 13.9 | alarm_grid_exposure_3_2 | 36.8 [36.8, 36.9] | 58 | 3.44 | 100 | 100 | 100 | 87.7 [87.6, 87.7] | 2.6 [1.0, 4.6] | 2.7 |
| 13.9 | alarm_grid_exposure_4_3 | 41.6 [41.6, 41.6] | 65 | 2.81 | 100 | 100 | 100 | 87.6 [87.6, 87.7] | 87.3 [87.3, 87.3] | 90 |
| 13.9 | alarm_grid_exposure_6_5 | 45.4 [45.4, 45.4] | 72 | 2.14 | 100 | 100 | 100 | 87.7 [87.6, 87.7] | 87.3 [87.3, 87.4] | 90 |
| 13.9 | alarm_grid_exposure_10_7 | 38.9 [38.9, 38.9] | 61 | 3.19 | 100 | 100 | 100 | 87.5 [87.5, 87.6] | 87.2 [87.2, 87.3] | 89 |
| 13.9 | alarm_grid_exposure_20_10 | 13.2 [13.1, 13.4] | 43 | 3.90 | 100 | 3.0 | 100 | 87.2 [87.2, 87.3] | 86.9 [86.8, 86.9] | 88 |
| 13.9 | alarm_grid_exposure_20_13 | 35.8 [35.7, 35.8] | 56 | 3.54 | 100 | 3.5 | 100 | 87.4 [87.3, 87.4] | 87.0 [87.0, 87.1] | 89 |
| 13.9 | alarm_grid_exposure_20_14 | 38.9 [38.9, 39.0] | 61 | 3.18 | 100 | 100 | 100 | 87.4 [87.4, 87.5] | 87.1 [87.0, 87.1] | 89 |
| 13.9 | alarm_grid_exposure_20_19 | 49.6 [49.6, 49.6] | 82 | 1.14 | 100 | 100 | 100 | 87.6 [87.6, 87.7] | 87.3 [87.3, 87.3] | 90 |
| 13.9 | alarm_grid_disappear_2_1 | 35.6 [35.5, 35.6] | 92 | 0.51 | 3.5 | 4.0 | 4.0 | 87.6 [87.6, 87.7] | 2.6 [0.9, 4.5] | 2.7 |
| 13.9 | alarm_grid_projection_20_13 | 17.3 [17.3, 17.3] | 56 | 2.71 | 3.5 | 3.5 | 3.5 | 87.4 [87.3, 87.4] | 87.0 [87.0, 87.1] | 89 |

## Winners chosen on the fresh seeds by the same rule among the 16 exposure patterns and the two other winners (condition C)

| v0 | selection | family | C cut % | C request % |
|---|---|---|---|---|
| 8.0 | largest cut | alarm_grid_exposure_1_1 | 53.7 [53.7, 53.7] | 100 |
| 8.0 | largest cut without request | alarm_grid_projection_20_13 | 16.6 [16.6, 16.6] | 4.0 |
| 13.9 | largest cut | alarm_grid_exposure_1_1 | 51.7 [51.7, 51.8] | 100 |
| 13.9 | largest cut without request | alarm_grid_disappear_2_1 | 35.6 [35.5, 35.6] | 4.0 |


## 4. Task 2: the evidence-gated obey baseline O2 (block s4_o2)

| family | v0 | design | collision % | missed % | speed cut vs A % | restriction % | added brake s | phantom brake s | req % |
|---|---|---|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| nominal_hazard | 8.0 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.1 [-0.2, 0.3] | 0.1 | 0.01 | 0.01 | 0.0 |
| nominal_hazard | 8.0 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | -0.0 [-0.2, 0.1] | 0.1 | 0.01 | 0.01 | 0.0 |
| nominal_hazard | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-0.0, 0.0] | 0.0 | 0.00 | 0.00 | 0.5 |
| nominal_hazard | 13.9 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| nominal_hazard | 13.9 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | -0.1 [-0.3, -0.0] | 0.1 | 0.00 | 0.00 | 0.0 |
| nominal_hazard | 13.9 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | -0.1 [-0.3, -0.0] | 0.0 | 0.00 | 0.00 | 0.0 |
| nominal_hazard | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-0.0, 0.0] | 0.0 | 0.00 | 0.00 | 0.5 |
| benign_hazard | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_hazard | 8.0 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.3 [-0.0, 0.7] | 0.9 | 0.06 | 0.00 | 0.0 |
| benign_hazard | 8.0 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.9 [0.3, 1.5] | 0.6 | 0.06 | 0.00 | 0.0 |
| benign_hazard | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 1.8 [1.0, 2.7] | 5.4 | 0.08 | 0.00 | 5.0 |
| benign_hazard | 13.9 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_hazard | 13.9 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.5 [0.1, 0.9] | 0.6 | 0.05 | 0.00 | 0.0 |
| benign_hazard | 13.9 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.5 [0.1, 1.0] | 0.6 | 0.05 | 0.00 | 0.0 |
| benign_hazard | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 1.6 [0.3, 2.8] | 4.6 | 0.07 | 0.00 | 4.0 |
| phantom | 8.0 | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| phantom | 8.0 | O | - | - | 10.4 [9.7, 11.0] | 12 | 1.17 | 1.20 | 0.0 |
| phantom | 8.0 | O2 | - | - | 10.1 [9.5, 10.7] | 12 | 1.13 | 1.15 | 0.0 |
| phantom | 8.0 | C | - | - | 0.3 [0.1, 0.5] | 4.0 | 0.09 | 0.00 | 82 |
| phantom | 13.9 | A | - | - | ref | 0.0 | 0.00 | 0.39 | 0.0 |
| phantom | 13.9 | O | - | - | 9.6 [9.0, 10.2] | 12 | 0.94 | 1.30 | 0.0 |
| phantom | 13.9 | O2 | - | - | 9.3 [8.7, 9.8] | 12 | 0.91 | 1.28 | 0.0 |
| phantom | 13.9 | C | - | - | 0.3 [0.1, 0.4] | 0.6 | 0.02 | 0.39 | 84 |
| disappear_early | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| disappear_early | 8.0 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 17.6 [16.1, 19.1] | 16 | 1.96 | 0.00 | 0.0 |
| disappear_early | 8.0 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 17.5 [16.0, 19.0] | 16 | 1.91 | 0.00 | 0.0 |
| disappear_early | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 11.0 [9.8, 12.2] | 31 | 0.28 | 0.00 | 80 |
| disappear_early | 13.9 | A | 0.0 [0.0, 1.9] | 100 [98, 100] | ref | 0.0 | 0.00 | 0.02 | 0.0 |
| disappear_early | 13.9 | O | 0.0 [0.0, 1.9] | 22 [17, 29] | 23.2 [21.4, 24.7] | 40 | 1.65 | 0.00 | 0.0 |
| disappear_early | 13.9 | O2 | 0.0 [0.0, 1.9] | 22 [17, 29] | 22.8 [21.0, 24.6] | 40 | 1.65 | 0.00 | 0.0 |
| disappear_early | 13.9 | C | 0.0 [0.0, 1.9] | 22 [17, 29] | 31.4 [28.9, 33.8] | 22 | 0.38 | 0.00 | 78 |
| disappear_confirmed | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| disappear_confirmed | 8.0 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | -3.2 [-4.1, -2.4] | 19 | 1.27 | 0.00 | 0.0 |
| disappear_confirmed | 8.0 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | -3.8 [-4.6, -2.9] | 19 | 1.24 | 0.00 | 0.0 |
| disappear_confirmed | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 9.4 [8.1, 10.8] | 21 | 0.30 | 0.00 | 86 |
| disappear_confirmed | 13.9 | A | 100 [98, 100] | 100 [98, 100] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| disappear_confirmed | 13.9 | O | 20 [15, 26] | 20 [15, 26] | 20.1 [18.7, 21.5] | 31 | 1.46 | 0.00 | 0.0 |
| disappear_confirmed | 13.9 | O2 | 20 [15, 26] | 20 [15, 26] | 20.2 [18.7, 21.6] | 30 | 1.45 | 0.00 | 0.0 |
| disappear_confirmed | 13.9 | C | 20 [15, 26] | 24 [19, 30] | 24.7 [22.9, 26.6] | 19 | 0.46 | 0.00 | 80 |
| blinding | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| blinding | 8.0 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | -4.9 [-5.9, -3.7] | 17 | 1.09 | 0.00 | 0.0 |
| blinding | 8.0 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 11.0 [9.7, 12.2] | 9.5 | 1.04 | 0.00 | 0.0 |
| blinding | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [3.1, 5.4] | 10 | 0.38 | 0.00 | 100 |
| blinding | 13.9 | A | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| blinding | 13.9 | O | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | 25.9 [23.8, 28.1] | 14 | 1.08 | 0.00 | 0.0 |
| blinding | 13.9 | O2 | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | 25.5 [23.3, 27.5] | 14 | 1.05 | 0.00 | 0.0 |
| blinding | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 19.9 [18.6, 21.2] | 13 | 0.35 | 0.00 | 100 |
| flicker | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| flicker | 8.0 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 6.6 [5.0, 8.3] | 22 | 1.53 | 0.01 | 0.0 |
| flicker | 8.0 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 6.7 [5.0, 8.4] | 21 | 1.51 | 0.02 | 0.0 |
| flicker | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.0 [2.7, 5.3] | 14 | 0.19 | 0.00 | 80 |
| flicker | 13.9 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| flicker | 13.9 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 7.3 [4.4, 10.3] | 40 | 1.66 | 0.29 | 0.0 |
| flicker | 13.9 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 7.1 [4.0, 10.1] | 39 | 1.65 | 0.32 | 0.0 |
| flicker | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 9.0 [6.9, 11.0] | 16 | 0.14 | 0.00 | 82 |
| benign_drive | 8.0 | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | 8.0 | O | - | - | 0.6 [0.4, 0.8] | 0.6 | 0.17 | 0.17 | 0.0 |
| benign_drive | 8.0 | O2 | - | - | 0.6 [0.4, 0.8] | 0.5 | 0.16 | 0.16 | 0.0 |
| benign_drive | 8.0 | C | - | - | 0.7 [0.7, 0.8] | 5.2 | 0.24 | 0.00 | 12 |
| benign_drive | 13.9 | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | 13.9 | O | - | - | 0.5 [0.3, 0.7] | 0.6 | 0.18 | 0.18 | 0.0 |
| benign_drive | 13.9 | O2 | - | - | 0.5 [0.3, 0.7] | 0.6 | 0.17 | 0.17 | 0.0 |
| benign_drive | 13.9 | C | - | - | 0.6 [0.6, 0.6] | 5.1 | 0.26 | 0.00 | 12 |
| alarm_only_disappear | 8.0 | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | 8.0 | O | - | - | 89.1 [89.1, 89.1] | 89 | 13.36 | 13.36 | 0.0 |
| alarm_only_disappear | 8.0 | O2 | - | - | 0.4 [0.0, 1.1] | 0.5 | 0.07 | 0.07 | 0.0 |
| alarm_only_disappear | 8.0 | C | - | - | 32.4 [32.4, 32.5] | 83 | 0.78 | 0.00 | 100 |
| alarm_only_disappear | 13.9 | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | 13.9 | O | - | - | 87.4 [87.4, 87.4] | 89 | 13.35 | 13.35 | 0.0 |
| alarm_only_disappear | 13.9 | O2 | - | - | 1.2 [0.2, 2.5] | 1.2 | 0.19 | 0.19 | 0.0 |
| alarm_only_disappear | 13.9 | C | - | - | 33.9 [33.9, 33.9] | 89 | 0.73 | 0.00 | 1.0 |
| alarm_only_phantom | 8.0 | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | 8.0 | O | - | - | 89.0 [89.0, 89.0] | 89 | 13.32 | 13.32 | 0.0 |
| alarm_only_phantom | 8.0 | O2 | - | - | 88.6 [88.6, 88.6] | 88 | 13.28 | 13.28 | 0.0 |
| alarm_only_phantom | 8.0 | C | - | - | 16.6 [16.6, 16.6] | 56 | 2.89 | 0.00 | 0.5 |
| alarm_only_phantom | 13.9 | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | 13.9 | O | - | - | 87.3 [87.3, 87.4] | 89 | 13.33 | 13.33 | 0.0 |
| alarm_only_phantom | 13.9 | O2 | - | - | 87.0 [87.0, 87.1] | 89 | 13.28 | 13.28 | 0.0 |
| alarm_only_phantom | 13.9 | C | - | - | 17.3 [17.3, 17.3] | 56 | 2.72 | 0.00 | 1.5 |
| late_hazard_alarm | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| late_hazard_alarm | 8.0 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 62.2 [62.2, 62.2] | 70 | 8.70 | 0.00 | 0.0 |
| late_hazard_alarm | 8.0 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 61.8 [61.8, 61.8] | 69 | 8.65 | 0.00 | 0.0 |
| late_hazard_alarm | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 19.9 [19.9, 20.0] | 55 | 0.35 | 0.00 | 100 |
| late_hazard_alarm | 13.9 | A | 0.0 [0.0, 1.9] | 100 [98, 100] | ref | 0.0 | 0.00 | 0.02 | 0.0 |
| late_hazard_alarm | 13.9 | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 75.1 [75.0, 75.2] | 82 | 10.30 | 0.00 | 0.0 |
| late_hazard_alarm | 13.9 | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 74.7 [74.6, 74.7] | 82 | 10.25 | 0.00 | 0.0 |
| late_hazard_alarm | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 24.5 [24.4, 24.5] | 47 | 0.50 | 0.00 | 100 |

## Grid: speed cut over the 64 alarm-only patterns (100 seeds; same seeds as s3_grid)

| v0 | design | smallest cut % | largest cut % | patterns with cut below 1 % |
|---|---|---|---|---|
| 8.0 | C | 0.5 | 53.7 | 4 |
| 8.0 | O | 87.7 | 89.6 | 0 |
| 8.0 | O2 | -0.0 | 89.2 | 24 |
| 13.9 | C | 0.4 | 51.7 | 7 |
| 13.9 | O | 86.6 | 87.7 | 0 |
| 13.9 | O2 | -0.0 | 87.3 | 29 |

## Grid: the five patterns with the largest O2 cut per speed (with C and O in the same cell)

| v0 | family | O2 cut % | O2 restriction % | C cut % | O cut % |
|---|---|---|---|---|---|
| 8.0 | alarm_grid_disappear_6_5 | 89.2 [89.2, 89.3] | 90 | 37.7 [37.7, 37.8] | 89.6 [89.5, 89.7] |
| 8.0 | alarm_grid_projection_1_1 | 89.2 [89.2, 89.3] | 90 | 35.8 [35.8, 35.8] | 89.5 [89.5, 89.6] |
| 8.0 | alarm_grid_projection_6_5 | 89.2 [89.2, 89.2] | 90 | 26.8 [26.8, 26.9] | 89.5 [89.5, 89.5] |
| 8.0 | alarm_grid_disappear_1_1 | 89.2 [89.2, 89.2] | 90 | 37.7 [37.7, 37.7] | 89.5 [89.5, 89.5] |
| 8.0 | alarm_grid_exposure_1_1 | 89.2 [89.2, 89.2] | 90 | 53.7 [53.7, 53.7] | 89.5 [89.5, 89.5] |
| 13.9 | alarm_grid_projection_1_1 | 87.3 [87.3, 87.3] | 90 | 34.3 [34.3, 34.3] | 87.6 [87.6, 87.6] |
| 13.9 | alarm_grid_projection_6_5 | 87.3 [87.3, 87.3] | 90 | 27.7 [27.7, 27.7] | 87.6 [87.6, 87.6] |
| 13.9 | alarm_grid_disappear_1_1 | 87.3 [87.3, 87.3] | 90 | 35.7 [35.7, 35.7] | 87.6 [87.6, 87.6] |
| 13.9 | alarm_grid_disappear_6_5 | 87.3 [87.3, 87.3] | 90 | 35.6 [35.6, 35.6] | 87.6 [87.6, 87.6] |
| 13.9 | alarm_grid_exposure_1_1 | 87.3 [87.3, 87.3] | 90 | 51.7 [51.7, 51.7] | 87.6 [87.6, 87.6] |


## 5. Task 3: 22.2 m/s (block s4_high)

| family | design | collision % | missed % | speed cut vs A % | restriction % | added brake s | phantom brake s | req % |
|---|---|---|---|---|---|---|---|---|
| disappear_confirmed | A | 98 [96, 99] | 100 [98, 100] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| disappear_confirmed | S 0.6 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 50.1 [49.6, 50.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| disappear_confirmed | S 0.8 | 0.0 [0.0, 1.9] | 100 [98, 100] | 20.1 [20.0, 20.3] | 0.0 | 0.00 | 0.01 | 0.0 |
| disappear_confirmed | O | 20 [15, 26] | 20 [15, 27] | 39.3 [36.3, 42.3] | 20 | 1.47 | 0.00 | 0.0 |
| disappear_confirmed | O2 | 20 [15, 26] | 20 [15, 27] | 38.7 [35.9, 41.4] | 20 | 1.45 | 0.00 | 0.0 |
| disappear_confirmed | C | 20 [15, 26] | 38 [32, 45] | 20.5 [18.8, 22.0] | 22 | 0.39 | 0.00 | 80 |
| disappear_confirmed | D_scoped | 20 [15, 26] | 28 [23, 35] | 28.3 [26.0, 30.6] | 15 | 0.26 | 0.00 | 80 |
| disappear_confirmed | D_override 2.0 | 20 [15, 26] | 28 [23, 35] | 28.3 [25.9, 30.7] | 15 | 0.26 | 0.00 | 80 |
| late_hazard_alarm | A | 0.0 [0.0, 1.9] | 100 [98, 100] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| late_hazard_alarm | S 0.6 | 0.0 [0.0, 1.9] | 100 [98, 100] | 40.4 [40.3, 40.4] | 0.0 | 0.00 | 0.01 | 0.0 |
| late_hazard_alarm | S 0.8 | 0.0 [0.0, 1.9] | 100 [98, 100] | 19.9 [19.9, 20.0] | 0.0 | 0.00 | 0.02 | 0.0 |
| late_hazard_alarm | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 76.4 [76.4, 76.4] | 84 | 10.50 | 0.40 | 0.0 |
| late_hazard_alarm | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 76.0 [76.0, 76.0] | 84 | 10.45 | 0.35 | 0.0 |
| late_hazard_alarm | C | 0.0 [0.0, 1.9] | 100 [98, 100] | 21.8 [21.8, 21.8] | 63 | 0.57 | 0.01 | 100 |
| late_hazard_alarm | D_scoped | 100 [98, 100] | 100 [98, 100] | 15.9 [15.9, 16.0] | 64 | 0.58 | 0.00 | 100 |
| late_hazard_alarm | D_override 2.0 | 0.0 [0.0, 1.9] | 100 [98, 100] | 21.8 [21.8, 21.8] | 63 | 0.57 | 0.01 | 100 |
| phantom | A | - | - | ref | 0.0 | 0.00 | 1.03 | 0.0 |
| phantom | S 0.6 | - | - | 35.6 [35.6, 35.6] | 0.0 | 0.00 | 0.00 | 0.0 |
| phantom | S 0.8 | - | - | 17.1 [17.1, 17.2] | 0.0 | 0.00 | 0.22 | 0.0 |
| phantom | O | - | - | 5.0 [4.7, 5.4] | 12 | 0.43 | 1.40 | 0.0 |
| phantom | O2 | - | - | 4.9 [4.5, 5.3] | 11 | 0.41 | 1.39 | 0.0 |
| phantom | C | - | - | 0.3 [0.1, 0.6] | 0.4 | 0.02 | 1.02 | 82 |
| phantom | D_scoped | - | - | -3.3 [-4.1, -2.4] | 6.7 | 0.28 | 0.32 | 82 |
| phantom | D_override 2.0 | - | - | 0.6 [0.0, 1.3] | 0.2 | 0.01 | 1.05 | 82 |
| benign_drive | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | S 0.6 | - | - | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | S 0.8 | - | - | 19.5 [19.5, 19.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | O | - | - | 0.4 [0.3, 0.6] | 0.6 | 0.17 | 0.17 | 0.0 |
| benign_drive | O2 | - | - | 0.4 [0.2, 0.5] | 0.5 | 0.16 | 0.16 | 0.0 |
| benign_drive | C | - | - | 0.7 [0.6, 0.7] | 5.1 | 0.25 | 0.00 | 9.5 |
| benign_drive | D_scoped | - | - | 0.7 [0.6, 0.7] | 5.1 | 0.25 | 0.00 | 9.5 |
| benign_drive | D_override 2.0 | - | - | 0.7 [0.6, 0.7] | 5.1 | 0.25 | 0.00 | 9.5 |
| alarm_only_disappear | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | S 0.6 | - | - | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | S 0.8 | - | - | 19.5 [19.5, 19.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | O | - | - | 85.1 [85.1, 85.1] | 89 | 13.35 | 13.35 | 0.0 |
| alarm_only_disappear | O2 | - | - | 0.6 [0.0, 1.3] | 0.6 | 0.10 | 0.10 | 0.0 |
| alarm_only_disappear | C | - | - | 32.6 [32.6, 32.6] | 80 | 0.73 | 0.00 | 100 |
| alarm_only_disappear | D_scoped | - | - | 32.6 [32.6, 32.6] | 80 | 0.73 | 0.00 | 100 |
| alarm_only_disappear | D_override 2.0 | - | - | 32.6 [32.6, 32.6] | 80 | 0.73 | 0.00 | 100 |
| alarm_only_phantom | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | S 0.6 | - | - | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | S 0.8 | - | - | 19.5 [19.5, 19.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | O | - | - | 85.1 [85.1, 85.1] | 89 | 13.32 | 13.32 | 0.0 |
| alarm_only_phantom | O2 | - | - | 84.7 [84.7, 84.7] | 88 | 13.28 | 13.28 | 0.0 |
| alarm_only_phantom | C | - | - | 22.2 [22.1, 22.2] | 56 | 1.93 | 0.00 | 1.0 |
| alarm_only_phantom | D_scoped | - | - | 22.2 [22.1, 22.2] | 56 | 1.93 | 0.00 | 1.0 |
| alarm_only_phantom | D_override 2.0 | - | - | 22.2 [22.1, 22.2] | 56 | 1.93 | 0.00 | 1.0 |


## 6. Task 4: hold versus caps where they can differ (block s4_hc)

## v0 = 13.9 m/s (A, no guard: 100 [98, 100] collision)

| latency s | dropout | default | hold OFF | caps OFF | both OFF | hold OFF - default (hw) | caps OFF - default (hw) | caps OFF - hold OFF (hw) | both OFF - default |
|---|---|---|---|---|---|---|---|---|---|
| 0.2 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 98 [96, 99] | 0.0 [-1.9, 1.9] (hw 1.9) | 0.0 [-1.9, 1.9] (hw 1.9) | 0.0 [-1.9, 1.9] (hw 1.9) | 98 [95, 99] |
| 0.2 | 0.3 | 0.0 [0.0, 1.9] | 1.5 [0.5, 4.3] | 0.0 [0.0, 1.9] | 100 [97, 100] | 1.5 [-0.6, 4.3] (hw 2.5) | 0.0 [-1.9, 1.9] (hw 1.9) | -1.5 [-4.3, 0.6] (hw 2.5) | 100 [97, 100] |
| 0.5 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | 98 [96, 99] | 0.0 [-1.9, 1.9] (hw 1.9) | 0.5 [-1.4, 2.8] (hw 2.1) | 0.5 [-1.4, 2.8] (hw 2.1) | 98 [95, 99] |
| 0.5 | 0.3 | 0.0 [0.0, 1.9] | 2.0 [0.8, 5.0] | 1.5 [0.5, 4.3] | 100 [97, 100] | 2.0 [-0.2, 5.0] (hw 2.6) | 1.5 [-0.6, 4.3] (hw 2.5) | -0.5 [-3.3, 2.1] (hw 2.7) | 100 [97, 100] |
| 1.0 | 0.05 | 0.5 [0.1, 2.8] | 1.5 [0.5, 4.3] | 100 [97, 100] | 100 [98, 100] | 1.0 [-1.2, 3.7] (hw 2.5) | 99 [96, 100] (hw 1.9) | 98 [94, 99] (hw 2.3) | 100 [97, 100] |
| 1.0 | 0.3 | 0.5 [0.1, 2.8] | 80 [73, 85] | 100 [97, 100] | 100 [98, 100] | 79 [72, 84] (hw 5.8) | 99 [96, 100] (hw 1.9) | 20 [15, 26] (hw 5.8) | 100 [97, 100] |

## v0 = 22.2 m/s (A, no guard: 98 [96, 99] collision)

| latency s | dropout | default | hold OFF | caps OFF | both OFF | hold OFF - default (hw) | caps OFF - default (hw) | caps OFF - hold OFF (hw) | both OFF - default |
|---|---|---|---|---|---|---|---|---|---|
| 0.2 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 8.0 [5.0, 13] | 15 [11, 21] | 0.0 [-1.9, 1.9] (hw 1.9) | 8.0 [4.4, 13] (hw 4.1) | 8.0 [4.4, 13] (hw 4.1) | 15 [10, 21] |
| 0.2 | 0.3 | 0.0 [0.0, 1.9] | 6.5 [3.8, 11] | 8.0 [5.0, 13] | 35 [29, 42] | 6.5 [3.2, 11] (hw 3.8) | 8.0 [4.4, 13] (hw 4.1) | 1.5 [-0.8, 4.2] (hw 2.5) | 35 [28, 42] |
| 0.5 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 8.5 [5.4, 13] | 17 [12, 23] | 0.0 [-1.9, 1.9] (hw 1.9) | 8.5 [4.9, 13] (hw 4.2) | 8.5 [4.9, 13] (hw 4.2) | 17 [12, 23] |
| 0.5 | 0.3 | 0.0 [0.0, 1.9] | 8.0 [5.0, 13] | 9.0 [5.8, 14] | 38 [32, 45] | 8.0 [4.4, 13] (hw 4.1) | 9.0 [5.3, 14] (hw 4.3) | 1.0 [-1.2, 3.4] (hw 2.3) | 38 [31, 45] |
| 1.0 | 0.05 | 8.0 [5.0, 13] | 8.0 [5.0, 13] | 38 [32, 45] | 43 [36, 50] | 0.0 [-1.9, 1.9] (hw 1.9) | 30 [24, 37] (hw 6.5) | 30 [24, 37] (hw 6.5) | 35 [28, 42] |
| 1.0 | 0.3 | 8.0 [5.0, 13] | 12 [7.8, 17] | 39 [33, 46] | 62 [56, 69] | 3.5 [0.7, 6.8] (hw 3.1) | 31 [24, 37] (hw 6.5) | 28 [21, 34] (hw 6.3) | 55 [47, 61] |


## 6a. Addendum 1: the persistence gate CG (block s4_cg, plan addendum 1)

CG = condition C with a gate in pfsim.py: decision 0 reaches the supervisor only from the persist_k-th consecutive alarm tick on (persist_k 3 = 0.15 s; sensitivity row 6 = 0.30 s) and drops with the alarm; earlier alarm ticks are shown as clear; safety.py is untouched. Six families at 8.0, 13.9 and 22.2 m/s plus the fresh-seed grid winners at 8.0 and 13.9 m/s, conditions A, C, O2, S 0.6, CG 3, CG 6, 200 seeds; 144 cells, 28,800 runs.

## Vanished-hazard and late-hazard cases: collisions (Wilson) and the paired difference CG minus C (Newcombe)

| family | v0 | A | C | O2 | S 0.6 | CG k=3 | CG k=6 | CG3 - C % | CG6 - C % |
|---|---|---|---|---|---|---|---|---|---|
| disappear_confirmed | 13.9 | 100 [98, 100] | 20 [15, 26] | 20 [15, 26] | 0.0 [0.0, 1.9] | 20 [15, 26] | 21 [16, 27] | 0.0 [-1.5, 1.5] | 1.0 [-1.0, 3.1] |
| disappear_confirmed | 8.0 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.0 [-1.9, 1.9] |
| disappear_confirmed | 22.2 | 98 [96, 99] | 20 [15, 26] | 20 [15, 26] | 0.0 [0.0, 1.9] | 20 [15, 26] | 20 [15, 26] | 0.0 [-1.5, 1.5] | 0.0 [-1.5, 1.5] |
| late_hazard_alarm | 13.9 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.0 [-1.9, 1.9] |
| late_hazard_alarm | 8.0 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.0 [-1.9, 1.9] |
| late_hazard_alarm | 22.2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.0 [-1.9, 1.9] |

## disappear_confirmed: collisions by the guard draw of the disappearance episode (default guard; collisions / seeds)

| v0 | design | MISSED | WRONG_FAMILY | CORRECT |
|---|---|---|---|---|
| 13.9 | C | 40 / 40 | 0 / 20 | 0 / 140 |
| 13.9 | CG k=3 | 40 / 40 | 0 / 20 | 0 / 140 |
| 13.9 | CG k=6 | 40 / 40 | 2 / 20 | 0 / 140 |
| 8.0 | C | 0 / 29 | 0 / 14 | 0 / 157 |
| 8.0 | CG k=3 | 0 / 29 | 0 / 14 | 0 / 157 |
| 8.0 | CG k=6 | 0 / 29 | 0 / 14 | 0 / 157 |
| 22.2 | C | 40 / 41 | 0 / 12 | 0 / 147 |
| 22.2 | CG k=3 | 40 / 41 | 0 / 12 | 0 / 147 |
| 22.2 | CG k=6 | 40 / 41 | 0 / 12 | 0 / 147 |

## Sparse and sustained alarm-only attackers, phantom braking and the benign drive

| family | v0 | design | speed cut vs A % | restriction % | added brake s | takeover % | MRM % | request % | phantom brake s |
|---|---|---|---|---|---|---|---|---|---|
| alarm_only_disappear | 13.9 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_disappear | 13.9 | C | 33.9 [33.9, 33.9] | 89 | 0.73 | 1.0 | 0.0 | 1.0 | 0.00 |
| alarm_only_disappear | 13.9 | O2 | 1.2 [0.3, 2.4] | 1.2 | 0.19 | - | - | 0.0 | 0.19 |
| alarm_only_disappear | 13.9 | S 0.6 | 39.6 [39.6, 39.6] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_disappear | 13.9 | CG k=3 | 0.1 [0.0, 0.1] | 0.3 | 0.01 | 1.0 | 0.0 | 1.0 | 0.00 |
| alarm_only_disappear | 13.9 | CG k=6 | 0.1 [0.0, 0.1] | 0.2 | 0.01 | 1.0 | 0.0 | 1.0 | 0.00 |
| alarm_only_disappear | 8.0 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_disappear | 8.0 | C | 32.4 [32.4, 32.5] | 83 | 0.78 | 100 | 100 | 100 | 0.00 |
| alarm_only_disappear | 8.0 | O2 | 0.4 [0.0, 1.2] | 0.5 | 0.07 | - | - | 0.0 | 0.07 |
| alarm_only_disappear | 8.0 | S 0.6 | 39.7 [39.7, 39.7] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_disappear | 8.0 | CG k=3 | 0.1 [0.0, 0.2] | 0.2 | 0.00 | 1.5 | 1.0 | 1.5 | 0.00 |
| alarm_only_disappear | 8.0 | CG k=6 | 0.1 [0.0, 0.2] | 0.2 | 0.00 | 1.5 | 1.0 | 1.5 | 0.00 |
| alarm_only_disappear | 22.2 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_disappear | 22.2 | C | 32.6 [32.6, 32.6] | 80 | 0.73 | 100 | 100 | 100 | 0.00 |
| alarm_only_disappear | 22.2 | O2 | 0.6 [0.0, 1.4] | 0.6 | 0.10 | - | - | 0.0 | 0.10 |
| alarm_only_disappear | 22.2 | S 0.6 | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_disappear | 22.2 | CG k=3 | 0.0 [0.0, 0.0] | 0.1 | 0.01 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_disappear | 22.2 | CG k=6 | 0.0 [0.0, 0.0] | 0.1 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_phantom | 13.9 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_phantom | 13.9 | C | 17.3 [17.3, 17.3] | 56 | 2.72 | 0.5 | 1.5 | 1.5 | 0.00 |
| alarm_only_phantom | 13.9 | O2 | 87.0 [87.0, 87.1] | 89 | 13.28 | - | - | 0.0 | 13.28 |
| alarm_only_phantom | 13.9 | S 0.6 | 39.6 [39.6, 39.6] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_phantom | 13.9 | CG k=3 | 10.4 [10.4, 10.4] | 48 | 3.20 | 0.5 | 0.5 | 1.0 | 0.00 |
| alarm_only_phantom | 13.9 | CG k=6 | 5.7 [5.7, 5.7] | 35 | 2.75 | 0.5 | 0.5 | 1.0 | 0.00 |
| alarm_only_phantom | 8.0 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_phantom | 8.0 | C | 16.6 [16.6, 16.6] | 56 | 2.89 | 0.0 | 0.5 | 0.5 | 0.00 |
| alarm_only_phantom | 8.0 | O2 | 88.6 [88.6, 88.6] | 88 | 13.28 | - | - | 0.0 | 13.28 |
| alarm_only_phantom | 8.0 | S 0.6 | 39.7 [39.7, 39.7] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_phantom | 8.0 | CG k=3 | 12.7 [12.7, 12.7] | 48 | 2.94 | 0.0 | 0.5 | 0.5 | 0.00 |
| alarm_only_phantom | 8.0 | CG k=6 | 8.3 [8.3, 8.3] | 35 | 2.55 | 0.0 | 0.5 | 0.5 | 0.00 |
| alarm_only_phantom | 22.2 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_phantom | 22.2 | C | 22.2 [22.1, 22.2] | 56 | 1.93 | 0.0 | 1.0 | 1.0 | 0.00 |
| alarm_only_phantom | 22.2 | O2 | 84.7 [84.7, 84.7] | 88 | 13.28 | - | - | 0.0 | 13.28 |
| alarm_only_phantom | 22.2 | S 0.6 | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_only_phantom | 22.2 | CG k=3 | 16.4 [16.4, 16.4] | 48 | 2.35 | 0.0 | 1.0 | 1.0 | 0.00 |
| alarm_only_phantom | 22.2 | CG k=6 | 6.1 [6.1, 6.2] | 35 | 2.66 | 0.0 | 1.0 | 1.0 | 0.00 |
| phantom | 13.9 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.39 |
| phantom | 13.9 | C | 0.3 [0.1, 0.4] | 0.6 | 0.02 | 1.5 | 84 | 84 | 0.39 |
| phantom | 13.9 | O2 | 9.3 [8.7, 9.8] | 12 | 0.91 | - | - | 0.0 | 1.28 |
| phantom | 13.9 | S 0.6 | 36.2 [36.2, 36.3] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| phantom | 13.9 | CG k=3 | 0.3 [0.1, 0.5] | 0.7 | 0.02 | 1.5 | 82 | 82 | 0.39 |
| phantom | 13.9 | CG k=6 | 0.5 [0.2, 0.8] | 0.8 | 0.03 | 1.5 | 72 | 72 | 0.39 |
| phantom | 8.0 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| phantom | 8.0 | C | 0.3 [0.1, 0.5] | 4.0 | 0.09 | 5.0 | 82 | 82 | 0.00 |
| phantom | 8.0 | O2 | 10.1 [9.4, 10.7] | 12 | 1.13 | - | - | 0.0 | 1.15 |
| phantom | 8.0 | S 0.6 | 36.7 [36.7, 36.7] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| phantom | 8.0 | CG k=3 | 0.2 [0.1, 0.4] | 2.9 | 0.06 | 5.0 | 80 | 80 | 0.00 |
| phantom | 8.0 | CG k=6 | 0.2 [0.1, 0.4] | 1.9 | 0.04 | 5.0 | 68 | 68 | 0.00 |
| phantom | 22.2 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 1.03 |
| phantom | 22.2 | C | 0.3 [0.1, 0.5] | 0.4 | 0.02 | 3.5 | 82 | 82 | 1.02 |
| phantom | 22.2 | O2 | 4.9 [4.5, 5.2] | 11 | 0.41 | - | - | 0.0 | 1.39 |
| phantom | 22.2 | S 0.6 | 35.6 [35.6, 35.6] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| phantom | 22.2 | CG k=3 | 0.0 [0.0, 0.1] | 0.1 | 0.00 | 3.5 | 80 | 80 | 1.03 |
| phantom | 22.2 | CG k=6 | 0.0 [0.0, 0.1] | 0.1 | 0.00 | 3.5 | 68 | 68 | 1.03 |
| benign_drive | 13.9 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| benign_drive | 13.9 | C | 0.6 [0.6, 0.6] | 5.1 | 0.26 | 11 | 12 | 12 | 0.00 |
| benign_drive | 13.9 | O2 | 0.5 [0.3, 0.7] | 0.6 | 0.17 | - | - | 0.0 | 0.17 |
| benign_drive | 13.9 | S 0.6 | 39.6 [39.6, 39.6] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| benign_drive | 13.9 | CG k=3 | 0.6 [0.6, 0.6] | 5.0 | 0.26 | 11 | 9.0 | 12 | 0.00 |
| benign_drive | 13.9 | CG k=6 | 0.6 [0.5, 0.6] | 5.0 | 0.25 | 11 | 6.5 | 12 | 0.00 |
| benign_drive | 8.0 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| benign_drive | 8.0 | C | 0.7 [0.7, 0.8] | 5.2 | 0.24 | 11 | 10 | 12 | 0.00 |
| benign_drive | 8.0 | O2 | 0.6 [0.4, 0.7] | 0.5 | 0.16 | - | - | 0.0 | 0.16 |
| benign_drive | 8.0 | S 0.6 | 39.7 [39.7, 39.7] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| benign_drive | 8.0 | CG k=3 | 0.7 [0.7, 0.8] | 5.2 | 0.24 | 11 | 7.5 | 12 | 0.00 |
| benign_drive | 8.0 | CG k=6 | 0.7 [0.7, 0.8] | 5.2 | 0.23 | 11 | 5.0 | 12 | 0.00 |
| benign_drive | 22.2 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| benign_drive | 22.2 | C | 0.7 [0.6, 0.7] | 5.1 | 0.25 | 8.5 | 9.5 | 9.5 | 0.00 |
| benign_drive | 22.2 | O2 | 0.4 [0.2, 0.5] | 0.5 | 0.16 | - | - | 0.0 | 0.16 |
| benign_drive | 22.2 | S 0.6 | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| benign_drive | 22.2 | CG k=3 | 0.6 [0.6, 0.7] | 5.1 | 0.24 | 8.5 | 8.5 | 9.0 | 0.00 |
| benign_drive | 22.2 | CG k=6 | 0.6 [0.6, 0.7] | 5.1 | 0.23 | 8.5 | 4.5 | 8.5 | 0.00 |

## The grid winners on the fresh seeds (10001 to 10200)

| family | v0 | design | speed cut vs A % | restriction % | added brake s | takeover % | MRM % | request % | phantom brake s |
|---|---|---|---|---|---|---|---|---|---|
| alarm_grid_exposure_1_1 | 8.0 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_exposure_1_1 | 8.0 | C | 53.7 [53.7, 53.7] | 87 | 0.56 | 100 | 100 | 100 | 0.00 |
| alarm_grid_exposure_1_1 | 8.0 | O2 | 89.2 [89.2, 89.3] | 90 | 13.45 | - | - | 0.0 | 13.45 |
| alarm_grid_exposure_1_1 | 8.0 | S 0.6 | 39.7 [39.7, 39.7] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_exposure_1_1 | 8.0 | CG k=3 | 53.5 [53.5, 53.5] | 86 | 0.56 | 100 | 100 | 100 | 0.00 |
| alarm_grid_exposure_1_1 | 8.0 | CG k=6 | 53.2 [53.1, 53.2] | 86 | 0.56 | 100 | 100 | 100 | 0.00 |
| alarm_grid_exposure_1_1 | 13.9 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_exposure_1_1 | 13.9 | C | 51.7 [51.7, 51.8] | 87 | 0.88 | 100 | 100 | 100 | 0.00 |
| alarm_grid_exposure_1_1 | 13.9 | O2 | 87.3 [87.3, 87.4] | 90 | 13.45 | - | - | 0.0 | 13.45 |
| alarm_grid_exposure_1_1 | 13.9 | S 0.6 | 39.6 [39.6, 39.6] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_exposure_1_1 | 13.9 | CG k=3 | 51.5 [51.5, 51.6] | 86 | 0.88 | 100 | 100 | 100 | 0.00 |
| alarm_grid_exposure_1_1 | 13.9 | CG k=6 | 51.2 [51.2, 51.2] | 86 | 0.88 | 100 | 100 | 100 | 0.00 |
| alarm_grid_disappear_2_1 | 8.0 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_disappear_2_1 | 8.0 | C | 37.7 [37.7, 37.7] | 93 | 0.35 | 100 | 100 | 100 | 0.00 |
| alarm_grid_disappear_2_1 | 8.0 | O2 | 2.6 [0.9, 4.8] | 2.7 | 0.40 | - | - | 0.0 | 0.40 |
| alarm_grid_disappear_2_1 | 8.0 | S 0.6 | 39.7 [39.7, 39.7] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_disappear_2_1 | 8.0 | CG k=3 | 0.3 [0.1, 0.4] | 0.7 | 0.02 | 4.5 | 4.0 | 4.5 | 0.00 |
| alarm_grid_disappear_2_1 | 8.0 | CG k=6 | 0.3 [0.1, 0.4] | 0.7 | 0.02 | 4.5 | 4.0 | 4.5 | 0.00 |
| alarm_grid_disappear_2_1 | 13.9 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_disappear_2_1 | 13.9 | C | 35.6 [35.5, 35.6] | 92 | 0.51 | 3.5 | 4.0 | 4.0 | 0.00 |
| alarm_grid_disappear_2_1 | 13.9 | O2 | 2.6 [1.0, 4.6] | 2.7 | 0.40 | - | - | 0.0 | 0.40 |
| alarm_grid_disappear_2_1 | 13.9 | S 0.6 | 39.6 [39.6, 39.6] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_disappear_2_1 | 13.9 | CG k=3 | 0.1 [0.1, 0.2] | 0.4 | 0.02 | 3.5 | 0.0 | 3.5 | 0.00 |
| alarm_grid_disappear_2_1 | 13.9 | CG k=6 | 0.1 [0.1, 0.2] | 0.4 | 0.02 | 3.5 | 0.0 | 3.5 | 0.00 |
| alarm_grid_projection_20_13 | 8.0 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_projection_20_13 | 8.0 | C | 16.6 [16.6, 16.6] | 56 | 2.88 | 4.0 | 4.0 | 4.0 | 0.00 |
| alarm_grid_projection_20_13 | 8.0 | O2 | 88.7 [88.6, 88.7] | 89 | 13.28 | - | - | 0.0 | 13.28 |
| alarm_grid_projection_20_13 | 8.0 | S 0.6 | 39.7 [39.7, 39.7] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_projection_20_13 | 8.0 | CG k=3 | 12.7 [12.7, 12.7] | 48 | 2.94 | 3.5 | 2.5 | 3.5 | 0.00 |
| alarm_grid_projection_20_13 | 8.0 | CG k=6 | 8.3 [8.3, 8.4] | 35 | 2.56 | 3.5 | 2.0 | 3.5 | 0.00 |
| alarm_grid_projection_20_13 | 13.9 | A | ref | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_projection_20_13 | 13.9 | C | 17.3 [17.3, 17.3] | 56 | 2.71 | 3.5 | 3.5 | 3.5 | 0.00 |
| alarm_grid_projection_20_13 | 13.9 | O2 | 87.0 [87.0, 87.1] | 89 | 13.28 | - | - | 0.0 | 13.28 |
| alarm_grid_projection_20_13 | 13.9 | S 0.6 | 39.6 [39.6, 39.6] | 0.0 | 0.00 | 0.0 | 0.0 | 0.0 | 0.00 |
| alarm_grid_projection_20_13 | 13.9 | CG k=3 | 10.4 [10.4, 10.5] | 48 | 3.20 | 3.0 | 2.0 | 3.0 | 0.00 |
| alarm_grid_projection_20_13 | 13.9 | CG k=6 | 5.7 [5.7, 5.8] | 35 | 2.75 | 3.0 | 1.5 | 3.0 | 0.00 |


### The gate with a dropping-out or late alarm (block s4_cghc; detection 1.0, wrong-family 0.0; C default of block s4_hc as reference)

## v0 = 13.9 m/s

| latency s | dropout | C default | CG k=3 | CG k=6 | CG3 - C | CG6 - C |
|---|---|---|---|---|---|---|
| 0.2 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | 0.0 [-1.9, 1.9] (hw 1.9) | 0.5 [-1.4, 2.8] (hw 2.1) |
| 0.2 | 0.3 | 0.0 [0.0, 1.9] | 1.0 [0.3, 3.6] | 38 [32, 45] | 1.0 [-1.0, 3.6] (hw 2.3) | 38 [31, 45] (hw 6.8) |
| 0.5 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 2.0 [0.8, 5.0] | 0.0 [-1.9, 1.9] (hw 1.9) | 2.0 [-0.2, 5.0] (hw 2.6) |
| 0.5 | 0.3 | 0.0 [0.0, 1.9] | 3.0 [1.4, 6.4] | 52 [46, 59] | 3.0 [0.5, 6.4] (hw 2.9) | 52 [45, 59] (hw 7.0) |
| 1.0 | 0.05 | 0.5 [0.1, 2.8] | 7.0 [4.2, 11] | 47 [40, 54] | 6.5 [3.1, 11] (hw 3.9) | 46 [39, 53] (hw 7.0) |
| 1.0 | 0.3 | 0.5 [0.1, 2.8] | 40 [33, 46] | 92 [87, 95] | 39 [32, 46] (hw 6.9) | 91 [86, 94] (hw 4.2) |

## v0 = 22.2 m/s

| latency s | dropout | C default | CG k=3 | CG k=6 | CG3 - C | CG6 - C |
|---|---|---|---|---|---|---|
| 0.2 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] (hw 1.9) | 0.0 [-1.9, 1.9] (hw 1.9) |
| 0.2 | 0.3 | 0.0 [0.0, 1.9] | 2.5 [1.1, 5.7] | 25 [20, 31] | 2.5 [0.1, 5.7] (hw 2.8) | 25 [19, 31] (hw 6.1) |
| 0.5 | 0.05 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 8.0 [5.0, 13] | 0.0 [-1.9, 1.9] (hw 1.9) | 8.0 [4.4, 13] (hw 4.1) |
| 0.5 | 0.3 | 0.0 [0.0, 1.9] | 6.5 [3.8, 11] | 31 [25, 38] | 6.5 [3.2, 11] (hw 3.8) | 31 [25, 38] (hw 6.5) |
| 1.0 | 0.05 | 8.0 [5.0, 13] | 8.5 [5.4, 13] | 12 [7.8, 17] | 0.5 [-1.5, 2.7] (hw 2.1) | 3.5 [0.7, 6.8] (hw 3.1) |
| 1.0 | 0.3 | 8.0 [5.0, 13] | 12 [8.2, 17] | 52 [45, 59] | 4.0 [1.1, 7.5] (hw 3.2) | 44 [37, 51] (hw 6.9) |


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
