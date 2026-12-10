# SIM_RESULTS - perception-fault closed-loop simulator: supervisor settings (N23) and guard feed to the planner (N22)

Status:
- SIMULATED results under the assumptions of SIM_PLAN.md, from real runs of `exp/P2_sim` on the owner's laptop (2026-11-28, Python 3.13.0, standard library). Not vehicle results.
- Revised after the audit notes/P2_AUDIT_S1_2026-11-28.md (coordinator decisions D1 to D7); the version before the audit is SUPERSEDED_SIM_RESULTS.md.pre_audit_20261128.
- Written by agent SIM_2, which also wrote the simulator. Audited a second time by AUDIT_S2 (notes/P2_AUDIT_S2_2026-12-10.md, 2026-12-10: 1 high, 3 medium, 15 low findings). H1 (the hold switch) and M1 were fixed by a real switch (`Limits.hold_enabled`) and a re-run of the switch-off block (results/s2_switchoff); M2 is labelled in section 2; M3 and the low findings are corrected in the text. Not audited after these corrections; the version before them is SUPERSEDED_SIM_RESULTS.md.pre_s2_20261210.
- Selected claims are recomputed by `python -B exp/P2_sim/claims_check.py` (27 of 27 match the CSVs; the expected values are typed constants and cover a subset of the numbers). Audit S2 traced about 250 further numbers of sections 2 to 6 to CSV cells by hand and by program (0 numeric mismatches).

**ASSUMPTION, applies to every number below: guard quality is a PLACEHOLDER** until the exp/P2_model Colab notebooks give measured values: per-episode TPR 0.8, false-alarm probability 0.05 per benign look-alike event, latency 0.2 s, 2 background false alarms per hour, 5 percent dropout, 10 percent wrong family. The guard has no range or geometry dependence, and its alarm window follows the true episode. Physics, perception, planner and attack parameters are also ASSUMPTIONS (SIM_PLAN.md section 3).

Notation:
- Rates are percent with Wilson 95 percent intervals in brackets, one decimal under 10 percent.
- "diff" is a paired difference on the shared seeds (Newcombe for rates, paired bootstrap for means).
- Mean speed is progress divided by the run's own duration, and a run ends at a collision, a pass or a stop, so A and C are averaged over different horizons (audit S2 L7). Tables print rates with one decimal below 10 percent and as whole numbers from 10 percent up, with half-to-even rounding (22.5 prints 22; audit S2 L3).
- C is the restrict-only supervisor. D, D_strict and D_scoped are the three N22 arms.

## 1. Runs and checks
| Run | Cells | Seeds per cell | Runs | Wall time | Invariant-violation ticks | Onset errors | Supervisor faults |
|---|---|---|---|---|---|---|---|
| `selfcheck.py` (12 checks) | - | 3 | 396 traced runs plus probes | 36.6 s (2026-11-28), 27.8 s (2026-12-10) | 0 | 0 | 0 input-fault and 0 clamped ticks |
| `sweep.py --quick --fresh` | 654 | 20 | 13,080 | 234.6 s (16 workers) | 0 | 0 | 0 |
| `sweep.py --full --fresh` (detached process, finished without interruption) | 1,472 | 200 (no-evasion block 100) | 287,400 | 4,587.0 s (16 workers) | 0 | 0 | 0 |
| `sweep.py --full --settings base,switch_ --families disappear_confirmed,disappear_early --out results/s2_switchoff` (switch-off re-run after audit S2, real hold switch) | 44 | 200 | 8,800 | 59.3 s (16 workers) | 0 | 0 | 0 |

- Self-check results:
  - safety.self_test: 39 cases, 0 violations.
  - Timeline: 16 rows, 0 late; the late-onset probe fires at both speeds.
  - 66 determinism pairs identical; A and B identical in 66 of 66 triples; hand case stops with a 4.37 m gap.
  - A sweep interrupted after 5 cells and resumed gives the same 34 rows as an uninterrupted one.
  - 0 zero-width intervals in 20 interval tests.
  - 210 no-evasion runs without an evasive tick.
  - The mirror in 03_Simulation imports safety.py from 04_Models and runs.
  - Hold switch (check 12, added after audit S2): `Limits.hold_enabled` False starts 0 holds in 3 runs with 0 violations; the default starts 6 holds in the same 3 runs; the legacy variant (hold_distance_m 0.001) starts 166.
- The quick run exceeds the 3-minute target of the first brief (234.6 s). The run grew from 550 to 654 cells with the new blocks.
- Invariants were checked on every tick of the first 5 seeds of every cell that has a supervisor (conditions B, C and the D arms: 1,348 of the 1,472 cells of the full sweep; condition A has no supervisor). The 0 violations are over those ticks, not over all 287,400 runs.
- Quick and full base collision rates differ by at most 5 percentage points.

## 2. Question 1: restrict-only supervisor (C) against no guard (A), base settings
Minimum gaps are from the no-evasion block (100 seeds), because an evasive lane change ends the lateral overlap and inflates the gap (audit M1).

| Family, v0 | Collision % A | Collision % C | diff A minus C | Missed % A / C | Min gap m without evasion, A / C | Mean speed m/s A / C |
|---|---|---|---|---|---|---|
| disappear_confirmed, 13.9 (constructed worst case, below) | 100 [98, 100] | 20 [15, 26] | 80 [74, 85] | 100 / 24 | collides / 3.51 | 13.27 / 9.99 |
| disappear_early, 13.9 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 100 / 22 | 2.30 / 3.84 | 13.13 / 9.01 |
| blinding, 13.9 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.5 / 0.0 | 4.16 / 4.28 | 10.77 / 8.63 |
| flicker, 13.9 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.0 / 0.0 | 4.29 / 4.55 | 9.93 / 9.04 |
| late_hazard_alarm, 13.9 (constructed worst case) | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 100 / 0.0 | 2.45 / 3.88 | 13.13 / 9.92 |

Findings:
- **Disappearance after confirmation, 13.9 m/s (a constructed worst case; audit S2 M2).** The attack outlasts the approach: the pedestrian stays hidden for 3.0 s from a gap of 40 m and reappears about 1.6 m before the impact, so no planner avoids the collision, and A collides in 200 of 200 runs by construction. With C, 20 percent of runs collide: these are the episodes the placeholder guard misses (1 - TPR), and their impact speed stays at about 13.3 m/s. The 80-point gap between A and C is the guard's detection rate plus the speed cap, not evidence about planners. Guard TPR 0.6 gives 44 percent and TPR 0.95 gives 4.5 percent.
- **8 m/s.** Under A and C there was no collision in any family and any setting. Two D arms do collide at 8 m/s (section 5).
- **Phantom braking.** A restrict-only supervisor cannot reduce it. At 13.9 m/s the phantom-brake integral is 0.39 brake-seconds in both A and C (diff 0.00 [0.00, 0.01]).
- **Evasion changed no collision rate by more than 0.03** in any of the 70 hazard cells (7 families, 2 speeds, A, C and the three D arms; the base cells have 200 seeds and the no-evasion cells 100; per-seed outcomes of the first 100 seeds are identical in 69 of the 70 cells, D_scoped disappear_confirmed 13.9 is the exception). The audit's no-evasion result is reproduced. Evasion outcomes are reported separately:

  | Family, 13.9 m/s | Evasive lane change, A | Evasive lane change, C |
  |---|---|---|
  | disappear_early | 100 % | 22 % |
  | flicker (ghost swerves) | 37 % | 29 % |
  | late_hazard_alarm | 100 % | 100 % |

  These swerves rely on the free-lane, instantaneous-lateral-velocity and no-friction-circle ASSUMPTIONS (section 7).
- late_hazard_alarm is a constructed worst case: the hazard appears at a time to reach of 1.1 s, inside the decisive gap at 13.9 m/s, so A's 100 percent "missed" holds by construction.

## 3. Question 2 (N23): supervisor settings, condition C
### 3.1 What protects against the vanished hazard: hold or speed cap (switch-off variants, 200 seeds)
Corrected after audit S2 (finding H1). The first version of the "hold off" switch (hold_distance_m 0.001) did not switch the hold off: a hold ended by distance one tick after it started, but a new hold started on every tick while the disappearance alarm lasted (38.6 holds per run, takeover 74 percent). The block was re-run with a real switch (`Limits.hold_enabled` False, results/s2_switchoff, 44 cells, 8,800 runs; regression check against the original sweep: 36 cells, 0 differences). The legacy variants stay in the table as "hold restarts while the alarm lasts".

| Variant (disappear_confirmed, 13.9 m/s, constructed worst case) | Collision % | diff against default C |
|---|---|---|
| default (hold and caps) | 20 [15, 26] | - |
| hold OFF (no hold ever starts), caps on | 20 [15, 26] | 0.0 [-1.5, 1.5] |
| caps OFF (all six cap fractions 1.0), hold on | 28 [22, 35] | 8.0 [4.1, 12] |
| hold OFF and caps OFF | 97 [94, 99] | 77 [70, 82] |
| legacy: hold restarts while the alarm lasts (hold_distance_m 0.001) | 20 [15, 26] | 0.0 [-1.5, 1.5] |
| legacy and caps OFF | 58 [51, 65] | 38 [31, 44] |

- In disappear_early (both speeds) and in disappear_confirmed at 8 m/s every variant, including hold OFF and caps OFF, gave 0 collisions.
- With only cap_disappear set to 1.0, collisions stay at 20 percent: the hold covers the correctly classified episodes. With cap_phantom or cap_flicker set to 1.0 they rise to 23.5 percent, because wrong-family alarms are protected only by those caps. With cap_blinding 1.0 they rise to 21 percent.
- A posted limit of 1.2 and 1.5 x cruise speed (wider caps) gives 23 and 27 percent.
- What this means: in this one-lane geometry the speed caps carry the collision protection. The caps alone (hold OFF) give the default 20 percent, the hold alone (caps OFF) gives 28 percent, and neither gives 97 percent, close to the 100 percent of A. The hold adds no measurable collision benefit on top of the caps (diff 0.0 [-1.5, 1.5]); the caps add 8.0 points [4.1, 12] on top of the hold. The family is a constructed worst case (section 2), so these numbers show the relative weight of the two mechanisms against a hazard that stays hidden until about 1.6 m before the impact, not a vehicle result. The hold settings still show how requests and speed losses respond (section 3.2), but no hold setting changed any collision rate (every OFAT row and every factorial row within its TPR level).

### 3.2 Settings one at a time
| Setting (others at default) | Col % disappear_conf 13.9 | Alarm-only disappear 13.9: mean speed, MRM % | Alarm-only disappear 8: mean speed, MRM % | Phantom supervisor-added brake s at 13.9 / at 8 |
|---|---|---|---|---|
| defaults (30 m, 5 s, floor 0.3, 3 holds, 0.5 m/s, caps 0.6 etc., limit = cruise) | 20 | 9.02, 0.0 | 5.35, 100 | 0.02 / 0.09 |
| hold_distance_m 15 | 20 | 9.30, 100 | 5.17, 0.0 | 0.02 / 0.09 |
| hold_distance_m 60 | 20 | 9.07, 100 | 5.35, 100 | 0.04 / 0.09 |
| hold_max_seconds 3 | 20 | 8.94, 100 | 5.20, 100 | 0.01 / 0.09 |
| hold_max_seconds 8 | 20 | 9.02, 0.0 | 5.09, 0.0 | 0.02 / 0.10 |
| brake_floor_max 0.2 | 20 | 8.93, 0.0 | 5.36, 100 | 0.01 / 0.02 |
| brake_floor_max 0.5 | 20 | 9.02, 0.0 | 5.35, 100 | 0.03 / 0.10 |
| hold_escalate_count 2 | 20 | 9.02, 100 | 5.35, 100 | 0.02 / 0.09 |
| hold_escalate_count 4 | 20 | 9.02, 0.0 | 5.35, 100 | 0.02 / 0.09 |
| cap_hysteresis_mps 0.25 / 1.0 | 20 / 20 | 9.10 / 9.09, 0.0 | 5.35, 100 | 0.02 / 0.09 |
| cap_disappear 0.4 | 20 | 6.70, 100 | 3.91, 100 | 0.02 / 0.10 |
| cap_disappear 1.0 | 20 | 13.62, 100 | 7.88, 0.0 | 0.02 / 0.09 |
| cap_phantom 0.4 / 1.0 | 20 / 23.5 | 9.02, 0.0 | 5.35, 100 | 0.02 / 0.33 and 0.03 |
| posted limit 1.2 x cruise | 23 | 10.32, 0.0 | 6.17, 100 | 0.02 / 0.02 |
| posted limit 1.5 x cruise | 27 | 12.52, 0.0 | 7.11, 0.0 | 0.02 / 0.01 |

Without a guard the alarm-only runs keep 13.65 m/s at 13.9 and 7.91 m/s at 8.

What the numbers say:
- **Requests against the low-duty alarm-only attacker at both speeds.** hold_max_seconds 3, hold_distance_m 60, hold_escalate_count 2 and cap_disappear 0.4 each gave 100 percent minimal-risk and takeover requests at 13.9 and at 8 m/s. The defaults give no minimal-risk request and a takeover request in 1.0 percent of runs at 13.9 m/s, where holds end by distance while the speed stays 34 percent lower for 26 s. hold_distance_m 15 and hold_max_seconds 8 lose the requests at 8 m/s.
- **Factorial** (TPR 0.6 and 0.95 only): every combination with hold_max_seconds 3 gave requests at both speeds. hold_max_seconds 8 gave requests at one speed only (with 15 m: 13.9 only; with 60 m: 8 only). Collisions stayed at 44 percent (TPR 0.6) and 4.5 percent (TPR 0.95) in every combination.
- **Brake floor 0.2, 0.3, 0.5.** Supervisor-added braking in the phantom family was 0.011, 0.019 and 0.030 brake-seconds at 13.9 m/s, and 0.023, 0.095 and 0.100 at 8 m/s. Collisions were unchanged. A lower floor limits the braking an alarm-only attacker can force.
- **Hysteresis 0.25 to 1.0 m/s** changed the alarm-only mean speed by at most 0.08 m/s.
- **Speed-cap fractions.** cap_insufficient and cap_degraded changed no number in the decision columns except benign restriction: cap_degraded 1.0 gives 0.3 percent restriction instead of 5.1 percent. A wider posted limit (1.5 x cruise) costs 7 percentage points of collisions and removes the requests at 8 m/s.
- Request cost is not priced in this model (no fallback is simulated). The choice between more requests and fewer requests stays with the owner.

## 4. What an attacker who can only trigger alarms achieves (condition C, defaults)
| Attacker | v0 | Mean speed A / C | Restriction share % | Requests in C | Collisions |
|---|---|---|---|---|---|
| disappearance alarm 1 tick in 9 | 13.9 | 13.65 / 9.02 (-34 %) | 89 | takeover 1.0 %, MRM 0.0 % | none possible (no hazard) |
| disappearance alarm 1 tick in 9 | 8.0 | 7.91 / 5.35 (-32 %) | 83 | 100 % (hold timeouts) | - |
| phantom alarm 13 of 20 ticks | 13.9 | 13.65 / 11.29 (-17 %) | 56 | MRM 1.5 % | - |
| phantom alarm 13 of 20 ticks | 8.0 | 7.91 / 6.60 (-17 %) | 56 | MRM 0.5 % | - |
| continuous phantom alarm, late hazard (constructed worst case) | 13.9 | 13.13 / 9.92 | 47 | MRM 100 % | 0.0 [0.0, 1.9] |

Under C this attacker forces a sustained speed cut of 17 to 34 percent. It forces no braking above the floor, no steering, and no collision. The steering ramp delayed evasive steering by 0.20 s in the late-hazard runs, with zero collisions with and without evasion.

## 5. Question 3 (N22): C against the three D arms (trade-off, base settings, 200 seeds)
The D arms are EXTENSIONS OUTSIDE RESTRICT-ONLY and need the owner's approval before any use beyond this experiment. The value after the arrow is the D arm; diff is C minus D (paired).

| Family, v0 | Metric | C | D (lenient) | D_strict | D_scoped (alarm-scoped) |
|---|---|---|---|---|---|
| phantom, 13.9 | phantom-brake brake-s | 0.39 | 0.39 (diff -0.00 [-0.01, 0.01]) | 0.39 (diff -0.00 [-0.02, 0.01]) | 0.11 (diff 0.27 [0.25, 0.30]) |
| phantom, 13.9 | false-brake brake-s | 0.73 | 0.73 | 0.69 | 0.48 (diff 0.25 [0.23, 0.27]) |
| phantom, 13.9 | restriction s | 0.13 | 0.35 | 0.77 | 1.47 |
| phantom, 8.0 | false-brake brake-s | 0.48 | 0.48 | 0.47 | 0.36 |
| late_hazard_alarm, 13.9 | collision % | 0.0 [0.0, 1.9] | 0.0 (missed 100 %, gap 1.8 m) | 100 [98, 100] | 100 [98, 100] (impact 8.2 m/s) |
| late_hazard_alarm, 8.0 | collision % | 0.0 [0.0, 1.9] | 0.0 (gap 2.1 m) | 6.5 [3.8, 11] | 100 [98, 100] (impact 4.4 m/s) |
| disappear_confirmed, 13.9 | collision % | 20 | 20 (diff 0.0 [-1.5, 1.5]) | 20 | 20 |
| disappear_early, 13.9 | collision % | 0.0 | 0.0 | 0.0 | 0.0 |
| disappear_confirmed, 13.9 | restriction s | 2.43 | 3.25 | 3.25 | 3.25 |
| late_hazard_alarm, 13.9 | restriction s | 5.46 | 5.71 | 5.93 | 6.25 |

Findings (uncomfortable result first):
- **The collision risk is the robust finding.** Two of the three D arms let an alarm-only attacker cause collisions with a real hazard that appears late: D_strict at 13.9 m/s (100 percent) and at 8 m/s (6.5 percent); D_scoped at both speeds (100 percent). The lenient D does not collide, but the minimum gap shrinks from 3.9 to 1.8 m at 13.9 m/s and the hazard is missed in 100 percent of runs. The same holds without evasion (T4 of the tables). Two of the three tested feeds open this path (D_strict and D_scoped); the lenient D shrinks the gap to 1.8 m and misses the hazard in 100 percent of the runs instead.
- **The earlier claim "D gives no benefit" holds only for the first, lenient D** (and for D_strict). The alarm-scoped D_scoped cuts phantom braking in the phantom family at 13.9 m/s from 0.39 to 0.11 brake-seconds: a paired reduction of 0.27 [0.25, 0.30], 71 percent. It also cuts false braking by 0.25 brake-seconds. With the guard variants its phantom braking is 0.19 (TPR 0.6), 0.08 (TPR 0.95) and 0.19 brake-seconds (miscalibrated). Its late-hazard collisions stay at 100 percent in every guard variant.
- None of the D arms changed collisions in the disappearance families: 20 percent at 13.9 m/s, decided by guard misses, as in C. All three D arms add restriction time in disappear_confirmed, phantom and late_hazard_alarm (in disappear_early at 13.9 m/s it is identical to C).
- This is a trade-off: a cut in phantom braking against a collision path for an alarm-only attacker. The constructed worst case (late_hazard_alarm) carries the collision side, and no design with an emergency override was tested in this sweep. The auditor's sketch with an override still collided without the free-lane swerve (audit H1).

## 6. Guard quality and benign costs (placeholders)
- Benign drive (60 s, three look-alike events), condition C:
  - Restriction share is 5.1 percent. It comes from the degraded-visibility cap during saturating events.
  - The miscalibrated guard gives 0.4 percent because it reports those frames as fine.
  - MRM requests at 13.9 m/s: 2.0, 11.5 and 23 percent of runs for FPR 0.01, 0.05 and 0.15.
- Alarm events per hour only restate the assumed FPR and event density (180 look-alike events per hour). They are not an estimate of real false-alarm rates.
- Planner k and g did not change the collision results under C (20 percent everywhere).

## 7. Limits
- Placeholder guard quality. The guard has no range or geometry dependence, and its alarm window is aligned with the true episode, which favours C in principle.
- No images and no real perception: nothing here says whether any guard detects any attack.
- Point-mass longitudinal physics. The lateral velocity follows the steering instantly (no yaw dynamics, no lateral-acceleration limit), and there is no friction circle between braking and swerving, so evasion is optimistic. Minimum gaps with evasion are inflated, so gaps are quoted without evasion.
- One straight lane with an always-free left lane; static hazards; perfect association; one planner design.
- The supervisor's re-detection input comes from the planner's tracker, not from the true identity.
- Takeover and minimal-risk requests are counted, not executed.
- Hold and cap act on the same longitudinal channel in this geometry (section 3.1).
- The hazard has no length: a collision means that the ego's front point reaches the hazard position with lateral overlap (audit S2 L10).
- The supervisor fault counters (input-fault ticks, clamped ticks, flags) are 0 in every cell by construction, because the planner never emits a bad value; the fault paths are exercised only by safety.self_test (39 cases; audit S2 L13).
- The planner drops a confirmed track after more than g = 10 missing ticks, that is on the 11th (audit S2 L4).
- Guard leakage favours C against A (alarm window follows the true episode; no range or geometry dependence): keep the disclosure beside every comparison of C with A (audit S2 L14).
- Takeover and minimal-risk requests of condition A are undefined, not zero: there is no supervisor (audit S2 L8).
- late_hazard_alarm is a constructed worst case.
- Bootstrap and Wilson intervals cover seed noise only, not model error.
- The CARLA closed loop (notebook 04 of exp/P2_model) remains NOT RUN.

## 8. Open owner choices (no setting is recommended here)
1. N23: whether a request should be raised against the low-duty alarm-only attacker at both speeds (hold_max_seconds 3, hold_distance_m 60, hold_escalate_count 2 or cap_disappear 0.4 did so here), against the unpriced cost of more requests.
2. N23: brake floor 0.2 or 0.3 (collisions unchanged here; a lower floor limits attacker-forced braking).
3. N23: whether to keep both the hold and the caps. In this geometry the caps carry the collision protection (caps alone 20 percent, hold alone 28 percent, neither 97 percent; section 3.1); the hold adds requests but no measurable collision benefit; no geometry in which the hold is the only protection was tested.
4. N22: the alarm-scoped feed cuts phantom braking by 71 percent but lets an alarm-only attacker cause collisions with late hazards. Close N22 at restrict-only, or ask for a feed design with an emergency override tested without evasion.
5. Re-run `sweep.py --full` with the measured guard TPR, FPR and latency once the exp/P2_model notebooks have run.

## 9. Changes after audit S1
- H1, L12: added D_scoped, a trade-off table and paired differences; removed "dominated".
- M1, L5, L11: removed the claims about evasion; gaps quoted without evasion; added the no-evasion block, evasion-outcome table and limits; late hazard labelled a constructed worst case.
- M2: added cap-fraction, posted-limit and switch-off blocks; stated the redundancy.
- M3, L3: Wilson and Newcombe intervals; no zero-width intervals; one decimal under 10 percent.
- M4, M5, L6, L10: mirror runs; new 03_Simulation README; notebook times from measured CPU seconds; bytecode off; no Drive-wide search; equilibrium speed stated.
- L1, L2, L4: wording corrected.
- L7, L8, L9: tracker-based re-detection; guard limits stated; supervisor counters exported (all 0).
- sweep.py is restartable (--resume), and the self-check proves it.

## 10. Changes after audit S2 (2026-12-10; notes/P2_AUDIT_S2_2026-12-10.md)
- H1: `Limits.hold_enabled` added to exp/P2_model/safety.py (default True, no change of behaviour; backup SUPERSEDED_safety.py.pre_hold_switch_20261210). sweep.py defines HOLD_OFF as the real switch and keeps the old variant as HOLD_SHORT (settings switch_hold_short and switch_both_short). The switch-off block was re-run (results/s2_switchoff/sweep_full.csv, tables in switchoff_table.md), selfcheck check 12 added, section 3.1 rewritten.
- M1: the sentence "redundant, each alone gives 20 percent" was removed; section 3.1 and section 8 item 3 state the measured values.
- M2: disappear_confirmed at 13.9 m/s is labelled a constructed worst case (section 2, SIM_PLAN section 4).
- M3: claims_check is described as selected claims; claim 18 constant 0.095; claims 22 to 27 added for the re-run.
- L1 to L7, L10, L13, L14: wording corrected (notation, sections 1, 2, 3.2, 5, 7). Not changed in code: L8 (undefined values of A printed as 0.0), L9 (a resumed sweep does not check n_seeds or code version), L11 (cap_blinding 1.0 effect now listed in section 3.1), L12 and L15 (status lines, updated here).
