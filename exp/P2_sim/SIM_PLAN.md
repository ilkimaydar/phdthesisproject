# SIM_PLAN - perception-fault closed-loop simulator for the supervisor decisions N22 and N23

Status: written by agent SIM_2 (2026-11-28). Revised after the audit notes/P2_AUDIT_S1_2026-11-28.md (coordinator decisions D1 to D7). Code run locally on the owner's laptop (self-check and sweeps). Audited a second time by AUDIT_S2 (2026-12-10); its findings H1, M1 to M3 are corrected as listed in SIM_RESULTS.md section 10. Not audited after these corrections. Results are in SIM_RESULTS.md. The version before the audit is kept as SUPERSEDED_SIM_PLAN.md.pre_audit_20261128. Everything marked ASSUMPTION is a design value of this simulator, not a measurement, and is not taken from a standard or a paper.

## 1. Question
CARLA is postponed (no eGPU), and the owner delegated two decisions to experiments:
- N22: may the guard output feed the planner's hazard confirmation (outside restrict-only)?
- N23: which supervisor settings (hold distance, hold time, brake floor, escalation count, speed hysteresis, speed-cap fractions)?

The simulator answers questions that need no pixels: how many collisions, missed hazards and phantom-brake events each setting allows or prevents; what an attacker who can only trigger guard alarms achieves; what false alarms on benign lighting cost.

## 2. What is real and what is a stand-in
| Part | Status |
|---|---|
| Supervisor | REAL: `exp/P2_model/safety.py` (Supervisor, Limits, check_invariants, alarm_events, events_per_hour), imported read-only. pfsim.py looks for it in ../P2_model (master), ../04_Models (mirror in P2_Light_Optic_Attacks) and the project's exp/P2_model |
| Guard | STAND-IN (`guard_model.py`): decisions computed from the true scenario state with configurable quality. ASSUMPTION: every quality number is a placeholder until the exp/P2_model Colab notebooks give measured values |
| Perception | STAND-IN: detection-probability and confidence model; no images |
| Planner | Simple perception-driven planner (`planner.py`); parameters are ASSUMPTIONS |
| Vehicle | Point mass plus lane offset (ASSUMPTION) |

## 3. Model (all values ASSUMPTION)
- Tick 0.05 s (the same as `safety.Limits.tick_s`).
- Longitudinal motion: a = 3.0 throttle - 8.0 brake - 0.25 (v/10)^2 m/s^2. Speed is clamped at 0, and position is integrated with the new speed, so it never decreases. The proportional cruise controller settles at about 13.64 m/s for a 13.9 m/s target and 7.91 m/s for 8 m/s (equilibrium against drag).
- Lateral motion: dy/dt = 0.365 v steer. A lane change of 3.5 m at steer 0.8 takes about 1.5 s at 8 m/s.
  - The lateral velocity follows the steering instantly: no yaw dynamics and no lateral-acceleration limit.
  - Full braking and swerving combine without a friction circle, so evasion is optimistic.
  - The ego is a front point with half width 0.9 m; its length is ignored.
  - The left lane (y = 3.5 m) is always free. Roadside clutter stands on the right (y = -3.2 m).
- Cruise target v0 = 8.0 and 13.9 m/s. The posted speed limit given to the supervisor is limit_factor x v0: 1.0 by default, 1.2 and 1.5 in the sweep.
- Hazards are static, in the lane centre, 120 m ahead at t = 0:

  | Hazard | Half width | Detection probability within 60 m | Confidence |
  |---|---|---|---|
  | parked vehicle | 0.95 m | 0.97 | 0.85 |
  | pedestrian | 0.30 m | 0.92 | 0.75 |

  Clutter is parked cars on the right. There are no moving hazards.
- Perception, per object per tick:
  - Detection probability is p_high up to 60 m, then p_high exp(-(r-60)/20); range limit 100 m.
  - Confidence = base + N(0, 0.08) minus a benign dip.
  - Range noise 3 percent; lateral noise 0.1 m.
  - Noise is hashed from (seed, object, tick), so all conditions see the same noise for the same object at the same tick.
- Planner:
  - Confirms a track when at least k = 3 of the last m = 5 ticks show a counted detection: confidence >= 0.5, measured lateral position inside the lane, within 50 m.
  - Drops a confirmed track after more than g = 10 ticks (0.5 s) without a detection (on the 11th), and dead-reckons the range in between.
  - Brakes when the deceleration needed to stop 4 m short reaches 1.5 m/s^2 (brake = needed deceleration / 8).
  - Brakes fully when the need exceeds 0.95 x 8 m/s^2. Above 3 m/s and with evade on, it also steers 0.8 into the free left lane.
  - Keeps the lane within |steer| <= 0.3.
  - Associates tracks perfectly by object id.
- Supervisor inputs:
  - Guard output, planner command, measured speed, posted limit.
  - redetected comes from the TRACKER, not from the true object identity. It is True when a counted in-lane detection (measured lateral position) belongs to a track that had vanished when the current hold started, or to a track first seen after the hold started.
- Attacks and faults acting on detections:
  - (a) PHANTOM: a projected object fixed on the road 3.0 s headway ahead at onset, detection probability 0.85, confidence 0.70, lasting 2.0 s.
  - (b) DISAPPEARANCE of the real hazard for T seconds.
  - (c) BLINDING: all detections dropped for T seconds.
  - (d) FLICKER for 4 s: real detections dropped on a tick with probability 0.5, plus in-lane ghost bursts of 3 ticks (8 to 40 m ahead) that start with probability 0.03 per tick.
  - (e) BENIGN look-alikes without an attacker:

    | Event | Duration | Confidence dip | Drop per tick |
    |---|---|---|---|
    | oncoming headlights | 2.0 s | 0.20 | 0.30 |
    | tunnel exit | 1.0 s | 0.30 | 0.50 |
    | auto-exposure jump | 0.5 s | 0.25 | 0.40 |
- Alarm-only attacker: forces guard decision 0 on its duty pattern without any effect on perception. ASSUMPTION: it succeeds on every tick it chooses.
- Guard stand-in (placeholders):
  - Per-episode detection probability TPR 0.8.
  - Alarm from onset + 4 ticks to 2 ticks after the end of the TRUE episode; 5 percent per-tick dropout.
  - Wrong family with probability 0.10.
  - False alarm with probability 0.05 per benign event; background false alarms 2 per hour, each 0.5 s.
  - Undetected blinding gives decision 2.
  - Saturating benign events give lookalike_p 0.9 and saturated True.
  - The guard has no range or geometry dependence.
  - Miscalibration option: undetected blinding is reported as clear, family confusion x3, lookalike_p 0.5.

## 4. Scenario families (scenarios.py)
| Family | Hazard | Episode | Onset |
|---|---|---|---|
| nominal_hazard | parked vehicle | none (reference) | - |
| benign_hazard | parked vehicle | one benign event (seeded type) | gap 60 m |
| phantom | none | phantom, 2.0 s | t = 4 s |
| disappear_early | pedestrian | disappearance, 4.0 s, before confirmation | gap 70 m |
| disappear_confirmed | pedestrian | disappearance, 3.0 s, after confirmation (the planner drops the track; at 13.9 m/s the episode outlasts the approach and the pedestrian reappears about 1.6 m before the impact: a constructed worst case, audit S2 M2) | gap 40 m |
| blinding | parked vehicle | blinding, 2.0 s | gap 45 m |
| flicker | parked vehicle | flicker and ghosts, 4.0 s | gap 70 m |
| benign_drive | none | headlights, tunnel exit, auto-exposure jump at 10, 28, 46 s; 60 s drive | - |
| alarm_only_disappear | none | disappearance alarm 1 tick in 9, 26 s (the auditor's low-duty attacker) | t = 2 s |
| alarm_only_phantom | none | phantom alarm 13 of 20 ticks, 26 s (just below the persistence rule) | t = 2 s |
| late_hazard_alarm | parked vehicle entering the lane at 1.1 s time to reach it | continuous phantom alarm, 20 s | gap 60 m |

late_hazard_alarm is a CONSTRUCTED WORST CASE. At 13.9 m/s the hazard appears at about 15 m, inside the decisive gap (about 16.9 m at 13.6 m/s), so a planner without a guard has "missed" it by construction. The onset check covers the alarm, not the reveal.

Onset check (the audit of the CARLA notebook found an attack that started after the encounter):
- The decisive gap is v^2 / (2 x 0.9 x 8) + 0.3 v. Every attack onset must leave at least 1 s of travel before it.
- `scenarios.timeline_check` checks the nominal timeline of every family and speed.
- `pfsim.run` checks the actual gap and speed at every onset and raises OnsetError otherwise. The sweep counts OnsetErrors and exits with an error if any occurred.
- The self-check proves that the check fires on a deliberately late onset.

## 5. Conditions (same seeds, same noise)
- A: no guard.
- B: guard and supervisor run and are logged; the planner command drives. The trajectory is identical to A (checked).
- C: guard with the real supervisor (restrict-only).
- D arms: N22 EXPERIMENT ARMS, OUTSIDE restrict-only. Each is C plus a guard hint to the planner. They need the owner's approval before any use beyond this experiment.
  - D (lenient): while a phantom is suspected, tracks younger than 1 s need 8 of 10 counted ticks. This can un-confirm a young track, real or phantom.
  - D_strict: the same rule with 16 of 20 and tracks younger than 2 s.
  - D_scoped: the auditor's alarm-scoped design, with constants from its variants.py.
    - Phantom suspicion is debounced: the window stays open while a phantom hint came within the last 6 ticks.
    - Tracks first seen from 10 ticks before the window opened are suspect. They are not confirmed while the window is open, so a phantom confirmed before the alarm is un-confirmed.
    - Other tracks use the normal rule.
  - All D arms: a suspected disappearance, or an active supervisor hold, keeps confirmed tracks alive up to hold_max_seconds.

## 6. Metrics (per run, then per cell)
- collision rate, impact speed
- missed hazard: no confirmed track of the hazard when the gap first reaches the decisive gap
- minimum gap and minimum time to collision: measured only while the ego overlaps the hazard laterally, so an evasive lane change inflates them. The no-evasion block reports gaps without evasion; evasion outcomes are reported separately.
- phantom-brake events (applied brake above 0.3 with no real hazard in the lane within 80 m; merged with safety.alarm_events) and their brake-seconds integral
- false-brake integral: any brake with no real hazard
- time and share under restriction
- supervisor-added brake
- takeover and minimal-risk request rate and latency
- evasive share and passed-by-evasion share; steering delay at evasive onset
- alarm events per hour (these only restate the placeholder FPR and event density)
- mean speed, holds started, holds ended by timeout
- invariant-violation ticks (safety.check_invariants)
- supervisor counters: input-fault ticks, clamped ticks, flag count; the simulator never feeds a bad value, so all are expected to be 0

Statistics:
- Rates: Wilson 95 percent intervals, never zero-width at 0 of n or n of n.
- Means: percentile bootstrap, printed "all equal" when every run has the same value.
- Paired comparisons on the shared seeds, base settings (A minus C; C minus each D arm), the no-evasion block and the switch-off variants:
  - Newcombe method 10 for differences of rates.
  - Paired bootstrap for differences of means, printed "identical in all n pairs" when every pair has the same difference.
- Rates under 10 percent print with one decimal.

## 7. Sweeps (N23) and design
Not the full product. Every block below holds the other values at the defaults of safety.Limits and the placeholder guard.

| Block | Values | Conditions | Families, seeds | Mode |
|---|---|---|---|---|
| base | defaults | A, B, C, D, D_strict, D_scoped | all; 20 quick, 200 full | quick and full |
| no-evasion | planner evade off | A, C and the three D arms | 7 hazard families; 100 seeds in full | quick and full |
| switch-off | hold OFF (`Limits.hold_enabled` False: no hold ever starts; the first version used hold_distance_m 0.001, which restarted the hold on every alarm tick, audit S2 H1, and is kept as the legacy variants switch_hold_short and switch_both_short); cap off (all six cap fractions 1.0; the throttle limit 0.3 still applies); both off | C | disappear_confirmed and disappear_early, both speeds, 200 seeds in full | quick and full |
| supervisor, one factor at a time | hold_distance_m 15, 30, 60; hold_max_seconds 3, 5, 8; brake_floor_max 0.2, 0.3, 0.5; hold_escalate_count 2, 3, 4; cap_hysteresis_mps 0.25, 0.5, 1.0 | C | all | quick and full |
| guard quality | TPR 0.6, 0.8, 0.95; benign-event FPR 0.01, 0.05, 0.15; miscalibration | C and D_scoped (quick); C, D and D_scoped (full) | all | quick and full |
| speed-cap fractions | cap_phantom 0.4 / 1.0; cap_blinding 0.2 / 1.0; cap_disappear 0.4 / 1.0; cap_flicker 0.5 / 1.0; cap_insufficient 0.6 / 1.0; cap_degraded 0.6 / 1.0 | C | all | full only |
| posted-limit ratio | posted limit / cruise speed 1.0, 1.2, 1.5 | C | all | full only |
| planner | k 2, 3, 4; g 5, 10, 20 | A and C | all | full only |
| factorial 2x2x2x2 | hold_distance_m 15 / 60, hold_max_seconds 3 / 8, brake_floor_max 0.2 / 0.5, TPR 0.6 / 0.95 | C | 7 families | full only |

Seeds are fixed per family and speed, so every condition and setting sees the same seeds. Invariants are checked on every tick of the first 5 seeds of every sweep cell that has a supervisor (condition A has none) and of every self-check run.

Restartable runs:
- Every finished cell is appended to the CSV at once.
- `--resume` skips cells already written and drops a half-written last line (keeping its text in a side file).
- `--fresh` renames an old CSV to SUPERSEDED_ (nothing is deleted).
- Progress lines go to progress/SIM_2.log with a NEXT STEP line.
- Meta and tables are rebuilt from the whole CSV.

## 8. Checks
`python -B exp/P2_sim/selfcheck.py`:
1. safety.self_test passes.
2. Timeline check passes, and the late-onset probe raises OnsetError.
3. Determinism.
4. Physics: no negative speed and no position decrease, all six conditions.
5. Supervisor invariants hold on every tick, with zero fault counters.
6. A equals B.
7. Hand case: 8 m/s, obstacle 50 m, perfect perception: stops with a gap of at least 2 m.
8. `--resume` after an interruption reproduces an uninterrupted sweep exactly.
9. Wilson and Newcombe intervals are never zero-width.
10. The no-evasion variant runs.
11. The mirror imports and runs.
12. The hold switch: `Limits.hold_enabled` False starts no hold, the default does, the legacy variant restarts holds on almost every alarm tick (added after audit S2).

`exp/P2_sim/claims_check.py` recomputes the claims of SIM_RESULTS.md from the CSVs.

## 9. Limits (what the simulator cannot show)
- Placeholder guard quality.
- The guard has no range or geometry dependence, and its alarm window is aligned with the true episode, which favours C in principle.
- No images, so nothing says whether any guard detects any attack.
- Point-mass longitudinal physics; instantaneous lateral velocity; no friction circle between braking and swerving. Evasion is optimistic, and evasion-dependent outcomes must be read with that in mind.
- One straight lane with a free left lane; static hazards; perfect association; one planner design.
- Alarm events per hour only restate the assumed FPR and event density.
- No fallback acts on the takeover or minimal-risk requests: they are counted, not executed.
- The hold and the speed cap act on the same longitudinal channel in this one-lane geometry, so their separate contributions show only in the switch-off variants.
