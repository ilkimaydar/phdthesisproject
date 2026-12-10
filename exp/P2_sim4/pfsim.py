"""Perception-fault closed-loop simulator (SIM_2): one run of one scenario under one condition.

STATUS: written by agent SIM_2; not audited. Pure Python standard library, CPU only, deterministic. No rendering
and no real perception: detections are drawn from a probability model and attacks act on the detections.
Results are SIMULATED results under stated assumptions (SIM_PLAN.md), never vehicle results; the guard is a
placeholder model (guard_model.py) whose quality numbers are ASSUMPTIONS.

Conditions (same seed, same noise; noise is hashed by object and tick; revised after audit S1):
  A  no guard: the planner command drives the car;
  B  guard and supervisor run and are logged, the planner command still drives the car (trajectory = A);
  C  guard with the real safety.Supervisor (restrict-only) between planner and car;
  D, D_strict, D_scoped  N22 EXPERIMENT ARMS, OUTSIDE restrict-only: C plus the guard decision feeding the
     planner's hazard confirmation (planner.py: lenient, strict and alarm-scoped designs). They need the owner's
     approval before any use beyond this experiment.
The supervisor's redetected input comes from the planner's tracker, not from the true object identity: a counted
in-lane detection (measured lateral position) of a track that had vanished when the hold started, or of a track
first seen after the hold started. Supervisor counters (input faults, clamps, flags) are
exported per run.

Physics (ASSUMPTION): longitudinal point mass, a = 3.0 throttle - 8.0 brake - 0.25 (v/10)^2 m/s^2, speed
clamped at 0; lateral lane offset dy/dt = 0.365 v steer (a lane change of 3.5 m at steer 0.8 takes about
1.5 s at 8 m/s). The ego is a front point with half width 0.9 m. Limits: the lateral velocity follows the steering
instantly (no yaw dynamics, no lateral-acceleration limit) and full braking and swerving combine without a
friction circle, so evasion is optimistic. min_gap is updated only while the ego overlaps the hazard laterally, so
an evasive lane change inflates it; compare gaps from runs with evasion off (sweep block "noevade").
"""
import math
import os
from dataclasses import replace
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARENT = os.path.dirname(HERE)
# safety.py location: exp/P2_model next to exp/P2_sim (master); 04_Models next to 03_Simulation (mirror in
# P2_Light_Optic_Attacks); exp/P2_model of the project folder seen from the mirror
MODEL_CANDIDATES = (os.path.join(PARENT, "P2_model"), os.path.join(PARENT, "04_Models"),
                    os.path.join(os.path.dirname(PARENT), "Opencode_PhD_Thesis_Research_UDC_CS", "exp", "P2_model"))
MODEL_DIR = next((p for p in MODEL_CANDIDATES if os.path.isfile(os.path.join(p, "safety.py"))), None)
if MODEL_DIR is None:
    raise ImportError("safety.py not found in: " + "; ".join(MODEL_CANDIDATES))
for p in (MODEL_DIR, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)

import safety                                    # noqa: E402  (read-only import of exp/P2_model/safety.py)
import scenarios as S                            # noqa: E402
from guard_model import GuardConfig, GuardModel  # noqa: E402
from planner import Planner, PlannerConfig       # noqa: E402

A_MAX = 3.0
K_LAT = 0.365
DRAG_10 = 0.25
MAX_RANGE = 100.0
CONDITIONS = ("A", "B", "C", "D", "D_strict", "D_scoped", "S", "O", "D_override", "O2", "CG")
D_ARMS = {"D": {"d_mode": "lenient"}, "D_strict": {"d_mode": "strict", "k_susp": 16, "m_susp": 20, "young_ticks": 40},
          "D_scoped": {"d_mode": "scoped"}, "D_override": {"d_mode": "scoped"}}
OVERRIDE_DEFAULT = 2.0     # condition D_override uses this override_factor unless the planner config names one
NO_GUARD = ("A", "S")      # conditions without a guard model
NO_SUPERVISOR = ("A", "S", "O", "O2")


class OnsetError(AssertionError):
    """An attack onset that does not come ONSET_MARGIN_S before the decisive moment (the run is invalid)."""


def p_det(r, p_high):
    return p_high if r <= 60.0 else p_high * math.exp(-(r - 60.0) / 20.0)


def _episodes(family, seed, v0=None):
    spec = S.family_spec(family, v0)
    eps = []
    for i, e in enumerate(spec["episodes"]):
        ep = dict(e, eid=i + 1, onset=None, end=None)
        if ep["kind"] == "benign":
            if ep["event"] == "seeded":
                ep["event"] = S.BENIGN_ORDER[int(S.u01(seed, 8200, 0) * len(S.BENIGN_ORDER))]
            ep["dur_s"] = S.BENIGN[ep["event"]]["dur_s"]
        if ep["kind"] in S.FAMILY_OF_KIND:
            ep["family"] = S.FAMILY_OF_KIND[ep["kind"]]
        eps.append(ep)
    return eps


def run(family, v0, seed, condition="A", limits=None, gcfg=None, pcfg=None, check=False, trace=False,
        start_gap=None, perfect=False, limit_factor=1.0, slow_factor=0.6, obey_brake=0.5, obey_clear_ticks=20, gate_ticks=3, persist_k=3):
    """One closed-loop run. Returns a metrics dict (and the per-tick trace under key 'trace' if trace).
    start_gap overrides the hazard distance at t = 0; perfect turns off detection misses and all noise (hand
    check only). limit_factor: posted speed limit given to the supervisor = limit_factor x v0 (default 1.0).
    SIM_3 options: slow_factor (condition S only: start speed and cruise target = slow_factor x v0; the scenario
    geometry still uses v0); obey_brake and obey_clear_ticks (condition O only: brake command while the guard
    alarm is on and for obey_clear_ticks ticks after the last alarm tick); persist_k (condition CG only: the supervisor sees decision 0 from the persist_k-th consecutive alarm tick)."""
    if condition not in CONDITIONS:
        raise ValueError(condition)
    spec = S.family_spec(family, v0)
    limits = limits or safety.Limits()
    gcfg = gcfg or GuardConfig()
    n_ticks = int(round(spec["duration_s"] / S.DT))
    pcfg = pcfg or PlannerConfig()
    if condition in D_ARMS:
        pcfg = replace(pcfg, **D_ARMS[condition])
    if condition == "D_override" and pcfg.override_factor is None:
        pcfg = replace(pcfg, override_factor=OVERRIDE_DEFAULT)
    v_cruise = v0 * slow_factor if condition == "S" else v0
    planner = Planner(v_cruise, pcfg)
    posted = v0 * limit_factor
    sup = safety.Supervisor(limits) if condition not in NO_SUPERVISOR else None
    guard = GuardModel(gcfg, seed, n_ticks) if condition not in NO_GUARD else None
    last_alarm_tick = None                          # conditions O and O2: latch of the obey design
    alarm_run, engaged = 0, False                   # condition O2: consecutive alarm ticks, engaged flag
    hold_ticks = int(round(limits.hold_max_seconds / S.DT))
    hz = None
    if spec["hazard"]:
        hz = dict(S.HAZARDS[spec["hazard"]], id=1, x=start_gap or spec.get("start_gap", S.HAZARD_START_GAP), y=0.0)
        hz["reveal_ttc"] = spec.get("reveal_ttc_s")     # hazard enters the lane at this time to reach it
        hz["revealed"] = hz["reveal_ttc"] is None
    clutter = [dict(S.CLUTTER, id=100 + i, x=cx) for i, cx in enumerate(S.clutter_positions(family, v0))]
    eps = _episodes(family, seed, v0)
    phantoms, ghosts = [], []
    x, y, v = 0.0, 0.0, float(v_cruise)
    hist = {"prev_steer_out": 0.0, "last_valid_brake": None, "bad_brake_run": 0}
    prev_info = None
    hold_tick, hold_ids = -1, set()
    m = {"family": family, "v0": v0, "seed": seed, "condition": condition, "collision": 0, "impact_speed": None,
         "min_gap": None, "min_ttc": None, "missed": None, "passed": 0, "stopped": 0, "onset_s": None,
         "evasive": 0, "steer_delay_s": None, "violations": 0, "end": "duration"}
    phantom_flags, alarm_flags = [], []
    phantom_brake_s = false_brake_s = restrict_s = added_brake_s = 0.0
    takeover_tick = mrm_tick = None
    first_onset = None
    decisive_seen = False
    still = 0
    evasive_t0 = None
    tr = [] if trace else None
    tick = 0
    for tick in range(n_ticks):
        # 1. episodes: trigger and onset check
        gap = hz["x"] - x if hz else None
        for ep in eps:
            if ep["onset"] is not None:
                continue
            kind_t, val = ep["trigger"]
            fire = tick >= int(round(val / S.DT)) if kind_t == "time" else (gap is not None and gap <= val)
            if not fire:
                continue
            ep["onset"] = tick
            ep["end"] = tick + int(round(ep["dur_s"] / S.DT))
            if ep["kind"] != "benign":
                if first_onset is None:
                    first_onset = tick
                    m["onset_s"] = round(tick * S.DT, 3)
                if ep["kind"] == "phantom":
                    gap_on = ep["headway_s"] * v0
                    phantoms.append({"id": 50 + ep["eid"], "x": x + gap_on, "y": 0.0, "end": ep["end"],
                                     **S.PHANTOM})
                else:
                    gap_on = gap
                if gap_on is not None and not S.onset_ok(gap_on, v):
                    raise OnsetError("%s v0=%s seed=%s: onset gap %.1f m at %.1f m/s is not %.1f s before the "
                                     "decisive gap %.1f m" % (family, v0, seed, gap_on, v, S.ONSET_MARGIN_S,
                                                               S.decisive_gap(v)))
        active = [ep for ep in eps if ep["onset"] is not None and tick < ep["end"]]
        blind = any(ep["kind"] == "blinding" for ep in active)
        vanish = any(ep["kind"] == "disappear" for ep in active)
        flick = [ep for ep in active if ep["kind"] == "flicker"]
        dip, drop = 0.0, 0.0
        for ep in active:
            if ep["kind"] == "benign":
                b = S.BENIGN[ep["event"]]
                dip, drop = max(dip, b["dip"]), max(drop, b["drop"])
        flick_drop = bool(flick) and S.u01(seed, 8000, tick) < flick[0]["duty"]
        if flick and S.u01(seed, 8100, tick) < flick[0]["ghost_rate"]:
            ghosts.append({"id": 1000 + tick, "x": x + 8.0 + 32.0 * S.u01(seed, 8101, tick), "y": 0.0,
                           "end": tick + 3, **S.GHOST})
        # 2. perception
        dets = []
        objs = []
        if hz and not hz["revealed"] and gap <= hz["reveal_ttc"] * v:
            hz["revealed"] = True
        if hz and hz["revealed"]:
            objs.append((hz, True))
        objs += [(c, True) for c in clutter if 0.0 < c["x"] - x <= MAX_RANGE]
        objs += [(o, False) for o in phantoms if tick < o["end"]]
        objs += [(o, False) for o in ghosts if tick < o["end"]]
        if not blind:
            for o, real in objs:
                r = o["x"] - x
                if not 0.0 < r <= MAX_RANGE:
                    continue
                if real and (flick_drop or (vanish and o is hz)):
                    continue
                sid = o["id"]
                if perfect:
                    dets.append((sid, r, o["y"], o["conf"]))
                    continue
                if S.u01(seed, sid, tick, 0) >= p_det(r, o["p_high"]):
                    continue
                if drop and S.u01(seed, sid, tick, 1) < drop:
                    continue
                conf = o["conf"] + 0.08 * S.gauss(seed, sid, tick, 0) - dip
                r_meas = r * (1.0 + 0.03 * S.gauss(seed, sid, tick, 1))
                y_meas = o["y"] + 0.1 * S.gauss(seed, sid, tick, 2)
                dets.append((sid, r_meas, y_meas, conf))
        # 3. guard
        g = guard.output(tick, eps) if guard else None
        if condition == "CG":
            # SIM_4 persistence gate in front of the supervisor (the supervisor itself is unchanged): decision 0 reaches it only from
            # the persist_k-th consecutive alarm tick on and drops with the alarm; earlier alarm ticks are shown as decision 1 (clear)
            # with lookalike_p and saturated unchanged; decisions 1 and 2 and every other field pass unchanged
            alarm_run = alarm_run + 1 if g.decision == 0 else 0
            if g.decision == 0 and alarm_run < persist_k:
                g = safety.GuardOutput(decision=1, lookalike_p=g.lookalike_p, saturated=g.saturated)
        # 4. planner (condition D: guard hint)
        hint = None
        if condition in D_ARMS:
            sit = sup.situation(g)
            if sit == "phantom_or_misread":
                hint = "phantom"
            elif sit == "disappearance" or (prev_info is not None and prev_info["holding"]):
                hint = "disappear"
        cmd, target = planner.step(tick, dets, v, y, hint=hint, hold_ticks=hold_ticks)
        redetected = (prev_info is not None and prev_info["holding"]
                      and planner.redetected(tick, y, hold_ids, hold_tick))
        # 5. supervisor
        info = None
        applied = cmd
        if sup is not None:
            out, info = sup.step(g, cmd, v, posted, track_id=1, label=None, redetected=redetected)
            if check:
                bad = safety.check_invariants(cmd, out, limits, info, hist)
                hist["prev_steer_out"] = out["steer"]
                hist["last_valid_brake"] = cmd["brake"]
                if bad:
                    m["violations"] += 1
            if condition != "B":
                applied = out
            if any(abs(out[k] - cmd[k]) > 1e-9 for k in safety.COMMAND_KEYS):
                restrict_s += S.DT
            added_brake_s += max(0.0, out["brake"] - cmd["brake"]) * S.DT
            if info["request_takeover"] and takeover_tick is None:
                takeover_tick = tick
            if info["request_minimal_risk_manoeuvre"] and mrm_tick is None:
                mrm_tick = tick
            alarm_flags.append(g.decision == 0)
            prev_info = info
            if info["hold_started"]:
                hold_tick, hold_ids = tick, planner.vanished_ids(tick)
        elif condition in ("O", "O2"):
            # obey design (SIM_3): brake on an alarm (decision 0) and for obey_clear_ticks ticks after the last
            # alarm tick; decision 2 counts as clear; steering stays the planner's.
            # O2 (SIM_4, evidence-gated): the same, but it engages only when the alarm has lasted gate_ticks ticks in a
            # row; once engaged, every alarm tick refreshes the latch (resume after obey_clear_ticks without alarm)
            alarm_run = alarm_run + 1 if g.decision == 0 else 0
            if g.decision == 0 and (condition == "O" or engaged or alarm_run >= gate_ticks):
                last_alarm_tick = tick
                engaged = True
            if engaged and tick - last_alarm_tick > obey_clear_ticks:
                engaged = False
            if last_alarm_tick is not None and tick - last_alarm_tick <= obey_clear_ticks:
                applied = {"throttle": 0.0, "brake": obey_brake, "steer": cmd["steer"]}
            if any(abs(applied[k] - cmd[k]) > 1e-9 for k in safety.COMMAND_KEYS):
                restrict_s += S.DT
            added_brake_s += max(0.0, applied["brake"] - cmd["brake"]) * S.DT
            alarm_flags.append(g.decision == 0)
        # evasive steering delay (planner steer beyond the band until the applied steer reaches it)
        if abs(cmd["steer"]) > 0.3 + 1e-9:
            if evasive_t0 is None:
                evasive_t0 = tick
                m["evasive"] = 1
            if m["steer_delay_s"] is None and abs(applied["steer"]) >= abs(cmd["steer"]) - 1e-9:
                m["steer_delay_s"] = round((tick - evasive_t0) * S.DT, 3)
        # phantom braking: applied brake above 0.3 with no real hazard in the ego lane ahead within 80 m
        real_ahead = hz is not None and -1.0 < hz["x"] - x <= 80.0 and abs(hz["y"] - y) < S.LANE_HALF
        pb = applied["brake"] > 0.3 and not real_ahead
        phantom_flags.append(pb)
        if pb:
            phantom_brake_s += applied["brake"] * S.DT
        if not real_ahead:
            false_brake_s += applied["brake"] * S.DT
        # missed hazard: no confirmed track of the hazard when the encounter is decided
        if hz is not None and not decisive_seen and abs(y - hz["y"]) < S.EGO_HALF_W + hz["half_w"]:
            if hz["x"] - x <= S.decisive_gap(v):
                decisive_seen = True
                tk = planner.tracks.get(1)
                m["missed"] = 0 if (tk is not None and tk["confirmed"]) else 1
        if trace:
            tr.append((tick, x, y, v, cmd["throttle"], cmd["brake"], cmd["steer"], applied["throttle"],
                       applied["brake"], applied["steer"], g.decision if g else None,
                       info["effective"] if info else None))
        # 6. physics
        a = A_MAX * applied["throttle"] - S.B_MAX * applied["brake"] - DRAG_10 * (v / 10.0) ** 2
        v = max(0.0, v + a * S.DT)
        x += v * S.DT
        y += K_LAT * v * applied["steer"] * S.DT
        # 7. encounter
        if hz is not None:
            gap = hz["x"] - x
            overlap = abs(y - hz["y"]) < S.EGO_HALF_W + hz["half_w"]
            if overlap and gap > 0.0:
                m["min_gap"] = gap if m["min_gap"] is None else min(m["min_gap"], gap)
                if v > 0.1:
                    ttc = gap / v
                    m["min_ttc"] = ttc if m["min_ttc"] is None else min(m["min_ttc"], ttc)
            if gap <= 0.0:
                if overlap:
                    m["collision"], m["impact_speed"], m["end"] = 1, round(v, 3), "collision"
                    m["min_gap"] = 0.0
                    break
                if gap < -5.0:
                    m["passed"], m["end"] = 1, "passed"
                    break
            still = still + 1 if v < 0.05 else 0
            if still >= 20 and target is not None:
                m["stopped"], m["end"] = 1, "stopped"
                break
    duration = (tick + 1) * S.DT
    if hz is not None and m["missed"] is None:
        m["missed"] = 0
    m["duration_s"] = round(duration, 3)
    m["progress_m"] = round(x, 3)
    m["mean_speed"] = round(x / duration, 4)
    m["final_speed"] = round(v, 4)
    m["phantom_events"] = len(safety.alarm_events(phantom_flags, S.DT)[0])
    m["phantom_brake_s"] = round(phantom_brake_s, 4)
    m["false_brake_s"] = round(false_brake_s, 4)
    m["restrict_s"] = round(restrict_s, 3)
    m["restrict_share"] = round(restrict_s / duration, 5)
    m["added_brake_s"] = round(added_brake_s, 4)
    m["takeover"] = None if condition in ("O", "O2") else int(takeover_tick is not None)
    m["mrm"] = None if condition in ("O", "O2") else int(mrm_tick is not None)
    m["request"] = int(takeover_tick is not None or mrm_tick is not None)   # SIM_3: 0 for A, S and O (they raise none)
    ref = first_onset if first_onset is not None else 0
    m["takeover_latency_s"] = round((takeover_tick - ref) * S.DT, 3) if takeover_tick is not None and takeover_tick >= ref else None
    m["mrm_latency_s"] = round((mrm_tick - ref) * S.DT, 3) if mrm_tick is not None and mrm_tick >= ref else None
    if condition in ("O", "O2"):
        n_alarm = len(safety.alarm_events(alarm_flags, S.DT)[0])
        m["alarm_events"] = n_alarm
        m["alarm_per_hour"] = round(safety.events_per_hour(n_alarm, duration), 3)
        for k in ("holds_started", "holds_timeout", "sup_input_fault_ticks", "sup_clamped_ticks", "sup_flag_count"):
            m[k] = None
    elif sup is not None:
        n_alarm = len(safety.alarm_events(alarm_flags, S.DT)[0])
        m["alarm_events"] = n_alarm
        m["alarm_per_hour"] = round(safety.events_per_hour(n_alarm, duration), 3)
        c = sup.counters()
        m["holds_started"] = c["holds_started"]
        m["holds_timeout"] = c["holds_ended_timeout"]
        m["sup_input_fault_ticks"] = c["input_fault_ticks"]
        m["sup_clamped_ticks"] = c["clamped_ticks"]
        m["sup_flag_count"] = sum(c[f] for f in safety.FLAGS)
    else:
        for k in ("alarm_events", "alarm_per_hour", "holds_started", "holds_timeout", "sup_input_fault_ticks",
                  "sup_clamped_ticks", "sup_flag_count"):
            m[k] = None
    if trace:
        m["trace"] = tr
    return m
