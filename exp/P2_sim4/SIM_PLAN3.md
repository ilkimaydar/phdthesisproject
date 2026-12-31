# SIM_PLAN3 - extension of the perception-level simulator after a blind review of the paper draft (one venue name removed in this public copy)

STATUS: written by agent SIM_3 before any new sweep; this is an internal analysis plan, hashed before the runs (the sha256 is in progress/SIM_3.log); it is NOT a public registration. Not audited. Everything below extends SIM_PLAN.md (the old plan; its assumptions stay in force). Results are SIMULATED results under stated assumptions; the guard is a PLACEHOLDER model (TPR 0.8 per episode, FPR 0.05 per benign event, latency 0.2 s, 2 background alarms per hour, ASSUMPTIONS). A definition or parameter below is not changed after results were seen; a bug fix is allowed and is logged with old and new numbers.

Work folder: exp/P2_sim3 (copy of exp/P2_sim; exp/P2_sim and exp/P2_model are read-only for this task). Results in exp/P2_sim3/results/s3_<block>/. With every new option unset, the conditions A, B, C, D, D_strict, D_scoped reproduce exp/P2_sim/results/sweep_full.csv (selfcheck 18).

## 1. New conditions (same seeds and noise as the old ones; seed = sweep.run_seed(family, v0, i))

| name | definition | parameters (defaults) |
|---|---|---|
| S (always slower) | no guard, no supervisor; ego starts at slow_factor x v0 and the planner cruise target is slow_factor x v0; the scenario geometry (hazard distances, clutter, phantom headway) still uses v0; everything else as A | run parameter slow_factor (0.6); also run at 0.8; in block s3_caps at c |
| O (obey, latched stop) | the guard draws of C, no supervisor. While the guard decision is 0, and for obey_clear_ticks ticks after the last tick with decision 0, the applied command is throttle 0, brake obey_brake, steering as the planner commands; otherwise the planner command. Decision 2 counts as clear. Metrics as for C where they exist (restrict_s, added_brake_s, phantom brake, alarm_events); takeover and mrm are None | run parameters obey_brake (0.5 = 4 m/s^2), obey_clear_ticks (20 ticks = 1.0 s) |
| D_override (feed arm, OUTSIDE restrict-only) | D_scoped plus an emergency override in planner.py: while the scoped window is open, a suspect track (first seen from scoped_pre ticks before the window opened) is not refused and not un-confirmed when its dead-reckoned range is at most override_factor x scenarios.decisive_gap(v) (v = ego speed this tick); inside that range it follows the normal k-of-m rule; beyond it, it is refused as in D_scoped | PlannerConfig.override_factor (None = off, D_scoped unchanged); D_override sets 2.0 unless the setting names a value; run at 1.0, 1.5, 2.0, 3.0 |

New per-run metric: request = 1 when a takeover or a minimal-risk request was raised (None for A, S, O is treated as 0 when summarised: O and S raise none). New CSV columns are appended (names: request, request_lo, request_hi, request_n in the RATES group; ps_mean_speed, ps_added_brake_s in the paired group); old columns keep their names and values.

## 2. Blocks (200 seeds per cell unless stated; speeds 8.0 and 13.9; 16 workers; restartable with --resume; check_invariants on the first 5 seeds of every cell with a supervisor)

| block | families | conditions and settings (setting id) | cells |
|---|---|---|---|
| s3_designs | all 11 families of scenarios.FAMILIES | A (base), S slow_factor 0.6 (slow0.6), S 0.8 (slow0.8), O (base), C (base) | 11 x 2 x 5 = 110 |
| s3_feed | phantom, late_hazard_alarm, disappear_confirmed, disappear_early, nominal_hazard, benign_hazard, benign_drive | C and D_scoped (base); D_override at override_factor 1.0, 1.5, 2.0, 3.0 (ovr1.0, ovr1.5, ovr2.0, ovr3.0) | 7 x 2 x 6 = 84 |
| s3_caps | disappear_confirmed, phantom, alarm_only_disappear, alarm_only_phantom, benign_drive | C with cap_phantom = cap_disappear = c (setting c<c>), other caps default; and S at slow_factor = c (setting c<c>, no guard); c in 0.4, 0.5, 0.6, 0.7, 0.8, 1.0 | 5 x 2 x 6 x 2 = 120 |
| s3_grid (100 seeds) | 64 new families alarm_grid_<family>_<period>_<on>, no hazard, duration 30 s, one alarm_only episode from t = 2.0 s for 26 s; family in projection, disappear, exposure, flicker; (period, on) in (1,1) (2,1) (3,1) (4,1) (6,1) (9,1) (12,1) (20,1) (3,2) (4,3) (6,5) (10,7) (20,10) (20,13) (20,14) (20,19) | A, C, O (grid) | 64 x 2 x 3 = 384 |

The 64 grid families live in scenarios.GRID_FAMILIES (looked up through scenarios.family_spec); scenarios.FAMILIES keeps the 11 old families so that the old sweeps are unchanged. The old result files are not touched.

## 3. Statistics (as sweep.py)
Wilson 95 percent intervals for rates; percentile bootstrap (1000 resamples) for means; paired comparisons on shared seeds: Newcombe method 10 for rate differences, paired bootstrap for mean differences. Speed cut of a design X against A in a cell: cut = 100 x (1 - mean_speed_X / mean_speed_A) (ratio of cell means; the interval is the paired bootstrap interval of the mean difference X minus A divided by mean_speed_A). Restriction share = restrict_s / duration. Added brake-seconds = sum over ticks of max(0, applied brake - planner brake) x 0.05 s. Phantom brake = applied brake above 0.3 with no real hazard in the ego lane within 80 m, summed as brake x dt (as sweep.py, key phantom_brake_s).

## 4. Grid winners (condition C, per speed)
Over the 64 grid cells (4 guard families x 16 patterns) at one speed: (a) the cell with the largest cut; (b) the cell with the largest cut among cells with request rate (takeover or minimal-risk) at most 0.05, that is at least 95 percent of runs raise no request. Ties: the first in the order of the list above. O and A are reported beside them.

## 5. Report quantities (SIM_RESULTS3.md): per design (A, S 0.6, S 0.8, O, C) and per speed: collision rate in disappear_confirmed and late_hazard_alarm; mean speed relative to A, restriction share, added brake-seconds and requests under alarm_only_disappear and alarm_only_phantom; mean speed relative to A and restriction share on benign_drive; phantom brake-seconds in phantom. Feed arms: phantom brake-seconds and late-hazard collision rate per override factor. Cap sensitivity: collision rate (disappear_confirmed) and attacker speed cut per c next to S at slow_factor c.

## 6. Self-check (selfcheck.py): 12 old checks plus
13 S has no supervisor, starts at slow_factor x v0, restriction counters 0; 14 O with a never-alarming guard (tpr 0, fpr 0, bg_per_hour 0) gives a trajectory identical to A; 15 O under a continuous alarm-only attacker brakes at 0.5 and stops (hand case); 16 D_scoped with override_factor None equals the old D_scoped (exact, 3 runs; against a copy of the old pfsim logic: the old exp/P2_sim results are compared by the regression of check 18 and by recomputation of exp/P2_sim modules in a subprocess); 17 D_override at a huge override_factor equals C in the late_hazard_alarm case (the alarm there is projection-only, so no disappearance hint exists and the planner without the scoped refusal is the C planner; D lenient is not the comparison because it keeps a young-track rule); 18 regression against exp/P2_sim/results/sweep_full.csv: at least 40 cells covering all six old conditions, all numeric columns equal (cpu_s excluded).

## 7. Deliverables
exp/P2_sim3/SIM_RESULTS3.md (tables, sizes, status block written by SIM_3 and not audited, assumptions, what the numbers do not show), claims_check3.py (at least 25 typed claims), PAPER_NUMBERS.md, results/s3_*/ CSVs and tables. Nothing is merged into exp/P2_sim.


---

## ADDENDUM 1 (2026-12-10, after the audits of paper B; internal analysis plan hashed before the runs of tasks 1 and 2; NOT a public registration)

STATUS: written by SIM_3; not audited. Requested by the coordinator after audit finding A-M1 (lens A) and weakness W2 / flag I-1 (lens C). Definitions below are fixed before the runs; a bug fix is logged with old and new numbers. The addendum adds blocks s3_q1 and s3_traces and a self-check 19; it changes nothing above.

### Task 1: block s3_q1 (collision rate by the guard's draw for the disappearance episode)
- Cell family: disappear_confirmed; speeds 13.9 and 8.0; seeds sweep.run_seed("disappear_confirmed", v0, i), i = 0..199 (the seeds of s3_designs).
- Conditions: C with four variants: default; hold_off (Limits.hold_enabled False); caps_off (the six cap fractions cap_phantom, cap_blinding, cap_disappear, cap_flicker, cap_insufficient, cap_degraded all 1.0; the throttle limit 0.3 stays); both_off (both). Reference: condition A (no guard).
- Guard: placeholder with detection rate tpr 0.8 and guard misfamily m in {0.0, 0.1 (default), 0.3}; all else default. Condition A has no guard: its runs do not depend on m; they are run once per speed and classified under each m.
- Class of a seed, from guard_model's hashed draws for the disappearance episode (episode id 1; GuardModel.detected(1, "disappear") and GuardModel._family("disappear", 1), no CSV): MISSED = not detected; WRONG_FAMILY = detected and the alarm names another family; CORRECT = detected and the alarm names disappear. The detection draw does not depend on m; the family draw does.
- Output per class and variant: seeds, collisions, collision rate with Wilson 95 percent interval (sweep.wilson). Files: results/s3_q1/q1_runs.csv (one row per run), results/s3_q1/q1_table.csv and q1_table.md. Script exp/P2_sim3/s3_q1.py.
- Reading rule fixed in advance: the paper sentence on "caps carry the protection, the hold adds nothing" is judged by the CORRECT class (0 collisions per variant means each mechanism alone suffices) and the WRONG_FAMILY class (a hold cannot start on a wrong-family alarm).

### Task 2: block s3_traces (time series for a figure)
- Speed against time: families alarm_only_disappear (1 alarm tick in 9) and alarm_only_phantom (13 of 20 ticks); v0 13.9; conditions A, C, O, S (slow_factor 0.6); seeds sweep.run_seed(family, 13.9, i), i = 0..99. Bin k (k = 0..29) holds the ticks with k <= t < k+1 s (20 ticks); the run value of a bin is the mean over its ticks of the speed at the start of the tick; mean_speed is the mean of the run values over the runs that have ticks in the bin, n is their number. File results/s3_traces/speed_vs_time.csv (columns family, v0, condition, t_s (bin start), mean_speed, n).
- Example trace: seed index i = 1 of the same cells (the second seed of each cell, seed number sweep.run_seed(family, 13.9, 1)) for each condition: results/s3_traces/example_traces.csv (family, v0, condition, seed, tick, t_s, x, v, applied_throttle, applied_brake).
- Speed against gap: disappear_confirmed, v0 13.9, conditions A, C, S (slow_factor 0.6), 100 seeds (i = 0..99). Gap = HAZARD_START_GAP - x at the start of a tick (hazard distance, ego front); bin j (j = 0..23) holds gaps in (120 - 5(j+1), 120 - 5j]; the run value is the mean speed over its ticks in the bin; n is the number of runs with ticks in the bin (a collided run stops contributing). File results/s3_traces/speed_vs_gap.csv (family, v0, condition, gap_from_m, gap_to_m, mean_speed, n).

### Task 3: self-check 19 (steering ramp of the supervisor, hand case)
Unmodified exp/P2_model/safety.py is driven directly: the guard says decision 0 with each of the four families (the four suspected situations); the input steer is 0.8 and then 1.0; the previous output is 0.0 (lane keeping) and 0.3 (band edge); growth 0.14 per tick, band 0.3. Expected by the rule allowed = max(band, previous + 0.14): first-tick output sequences are computed and the tick count to reach the command is reported. A pfsim run (late_hazard_alarm, C, 13.9) checks the measured steer delay of the simulator.