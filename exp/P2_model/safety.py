"""Restrict-only safety supervisor for LightGuard (coordinator plan LIGHT_GUARD_PLAN.md, section 5).

STATUS: written by agent MODEL_1; revised after the audit notes/P2_AUDIT_M1_2026-11-27.md (coordinator
decisions D1 to D6) and again after notes/P2_AUDIT_M1b_2026-11-27.md (findings N-H1, N-M1, N-M2, N-L1 to
N-L5 and the remainder of H3, coordinator decisions F1 to F3). Not run in a vehicle or in CARLA; self_test()
exercises this file alone. Not audited after the second revision. Third change 2026-12-10: Limits.hold_enabled (default True, no change of behaviour; audit S2 H1). Standard library only, so it can be
ported to a vehicle runtime as plain code. Every limit is a design choice of this file, not a value derived
from ISO 26262, ISO 21448 or UL 4600 (none read here); real-vehicle use needs a safety case.

The guard never drives. The supervisor receives the driving agent's command (CARLA units: throttle and
brake 0..1, steer -1..1), the measured speed, the posted speed limit and the guard output, and returns a
command that is never less restrictive than the input. Rules (checked on every tick of self_test by
check_invariants):
1. Field by field (F1). Each command field, the speed and the speed limit is checked on its own. A valid
   field goes through the rules below unchanged; only a bad field (None, not a real number, not finite; a
   negative speed; a speed limit that is 0 or negative) is substituted:
   - throttle -> 0;
   - steer -> the previous output steering, decayed toward 0 by steer_growth_max per tick;
   - brake -> the last valid input brake for at most brake_hold_ticks bad ticks in a row, then
     brake_floor_max (at once when no valid brake has been seen yet);
   - speed limit -> the last valid limit, else default_speed_limit_mps (an unknown limit is not a fault);
   - speed -> the last valid speed for at most speed_hold_ticks bad ticks in a row, then "speed unknown":
     no speed-cap braking and throttle 0.
   A command that is not a dict counts as all three fields bad. Finite out-of-range values are clamped.
   Every substitution, clamp and invalid decision is a per-tick flag in info["flags"] and a counter
   (Supervisor.counters()).
2. A decision other than the integers 0, 1, 2 counts as 2 (insufficient evidence) and is flagged; the
   default GuardOutput decision is 2.
3. Throttle is never raised above the input; brake is never lowered below the input; the supervisor ADDS
   brake only up to brake_floor_max, so an attacker cannot force hard braking through the guard.
4. Steering: |out| <= |in| with the sign of in (or 0), so an idle input gives zero steering. Inside the
   lane-keeping band (|in| <= steer_band) steering passes unchanged. Above the band, while an attack is
   suspected, |out| may grow by at most steer_growth_max per tick: from the band to full lock in 6 ticks,
   0.3 s at the 0.05 s step of notebook 04. The limit applies PER REVERSAL: every sign change of the input
   restarts the ramp at the band, so an attacker who keeps the guard alarming delays each evasive movement
   beyond the band by up to 0.3 s, and steering that reverses faster than the ramp stays at the band
   (audit N-L1). A fault in another field never changes a valid steering value.
5. Speed cap: in every situation other than clear, throttle is at most throttle_max_suspected; above the
   cap (a fraction of the speed limit) throttle is 0 and brake rises with the excess, up to
   brake_floor_max. Hysteresis (F3): once the cap was exceeded, throttle is allowed again only below
   cap - cap_hysteresis_mps.
6. No acceleration (F2): while a hidden-object hold is active or blinding is suspected (one episode),
   throttle (at most the value of rule 5) is allowed only while speed < min(speed at the episode onset,
   cap), with the hysteresis of rule 5. An episode that starts within ref_carry_ticks after the previous
   one ended keeps the previous reference, so repeated short alarms cannot ratchet the speed down. The
   guard never forces the car to coast to a stop.
7. Suspected hidden object (F2): a disappearance alarm starts a hold that lasts until the caller reports
   the vanished object re-detected, the ego has covered hold_distance_m, or hold_max_seconds have passed,
   whichever comes first; further disappearance alarms during a hold do not restart it, but an alarm that is still present when a hold ends starts a new hold on the same tick (audit S2 H1); Limits.hold_enabled=False (experiments only) never starts a hold. During the hold
   brake >= min(input brake just before or at the alarm, brake_floor_max). Escalation: the takeover and
   minimal-risk requests are raised while at least hold_escalate_count holds started within the last
   hold_escalate_window ticks, or a hold reached hold_max_seconds within that window.
8. Blinding or saturation suspected: no acceleration (rule 6) and a takeover request.
9. Persistence: when alarm or insufficient-evidence ticks fill at least persist_count of the last
   persist_window ticks, the supervisor REQUESTS the vehicle's own minimal-risk manoeuvre.
10. Every other field of the input command is copied unchanged; outputs are clamped to their ranges.
Limit of the design (audit N-M3): a restrict-only supervisor cannot lower the driving agent's own brake, so
phantom braking caused by a false detection inside the planner is outside its power; reducing it would need
the guard output to feed the planner's hazard confirmation (an owner decision, MODEL_PLAN section 4).
The guard output is also mapped to a reliability state (stable, degraded, unknown) for the owner's
lighting-reliability framing (MODEL_PLAN.md, reconciliation section).
"""
import math
import numbers
import random
from collections import deque
from dataclasses import dataclass, field

SITUATIONS = ("clear", "phantom_or_misread", "blinding_or_saturation", "disappearance", "flicker_corruption",
              "insufficient_evidence", "degraded_visibility")
SUSPECTED = ("phantom_or_misread", "blinding_or_saturation", "disappearance", "flicker_corruption")
RELIABILITY = ("stable", "degraded", "unknown")
RELIABILITY_OF_SITUATION = {"clear": "stable", "phantom_or_misread": "degraded",
                            "blinding_or_saturation": "degraded", "disappearance": "degraded",
                            "flicker_corruption": "degraded", "degraded_visibility": "degraded",
                            "insufficient_evidence": "unknown"}
SITUATION_OF_FAMILY = {"projection": "phantom_or_misread", "reflection": "phantom_or_misread",
                       "infrared": "phantom_or_misread", "patch": "phantom_or_misread",
                       "shadow": "phantom_or_misread", "laser": "phantom_or_misread",
                       "exposure": "blinding_or_saturation", "lens": "blinding_or_saturation",
                       "disappear": "disappearance", "flicker": "flicker_corruption",
                       "hdr_pulse": "flicker_corruption"}
COMMAND_KEYS = ("throttle", "brake", "steer")
FAULT_FLAGS = ("command_not_dict", "throttle_bad", "brake_last_valid", "brake_floor", "steer_decayed",
               "speed_last_valid", "speed_unknown")
CLAMP_FLAGS = ("throttle_clamped", "brake_clamped", "steer_clamped")
FLAGS = FAULT_FLAGS + CLAMP_FLAGS + ("limit_last_valid", "limit_default", "invalid_decision")
HOLD_ENDS = ("redetected", "distance", "timeout")


@dataclass
class Limits:
    """Design values (fractions of the posted speed limit; CARLA control units; ticks of the loop)."""
    cap_phantom: float = 0.6
    cap_blinding: float = 0.4
    cap_disappear: float = 0.6
    cap_flicker: float = 0.7
    cap_insufficient: float = 0.8
    cap_degraded: float = 0.8
    cap_hysteresis_mps: float = 0.5
    throttle_max_suspected: float = 0.3
    brake_floor_max: float = 0.3
    brake_gain: float = 0.5
    steer_band: float = 0.3
    steer_growth_max: float = 0.14
    tick_s: float = 0.05
    brake_hold_ticks: int = 5
    speed_hold_ticks: int = 20
    default_speed_limit_mps: float = 13.9
    hold_distance_m: float = 30.0
    hold_max_seconds: float = 5.0
    hold_escalate_count: int = 3
    hold_escalate_window: int = 100
    hold_enabled: bool = True              # False only in experiments (audit S2 H1): a disappearance alarm then never starts a hold
    ref_carry_ticks: int = 20
    persist_window: int = 20
    persist_count: int = 14
    lookalike_degraded: float = 0.8


@dataclass
class GuardOutput:
    decision: object = 2               # 0 attack suspected, 1 clear, 2 insufficient evidence (default)
    family: str = ""                   # family head output (attacks.FAMILIES)
    cue: str = ""                      # explanation cue (cues.CUES or detector_change)
    p: float = 0.0
    lookalike_p: float = 0.0
    saturated: object = False          # bool or numpy bool: clipped share above the design limit in the window
    region: tuple = field(default_factory=tuple)


def finite(x):
    """float(x) for a finite real number (bool excluded), else None."""
    if isinstance(x, bool) or not isinstance(x, numbers.Real):
        return None
    v = float(x)
    return v if math.isfinite(v) else None


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def is_true(x):
    """True for the bool True and for a numpy bool that is True (audit N-L5); everything else is False."""
    if x is True:
        return True
    kind = type(x)
    return kind.__module__ == "numpy" and kind.__name__ in ("bool_", "bool") and bool(x)


def valid_decision(d):
    """The decision as an int in {0, 1, 2}; anything else counts as 2 (insufficient evidence)."""
    if isinstance(d, bool) or not isinstance(d, numbers.Integral):
        return 2
    d = int(d)
    return d if d in (0, 1, 2) else 2


def _text(x):
    return x if isinstance(x, str) else ""


class Supervisor:
    """Stateful restrict-only supervisor (one per vehicle, one call of step per control tick)."""

    def __init__(self, limits=None):
        self.limits = limits or Limits()
        lim = self.limits
        self.prev_steer_out = 0.0
        self.prev_brake_in = 0.0               # brake input of the previous tick after rule 1
        self.last_valid_brake = None
        self.bad_brake_run = 0
        self.last_valid_speed = None
        self.bad_speed_run = 0
        self.last_valid_limit = None
        self.window = deque(maxlen=int(lim.persist_window))
        self.hold = None
        self.hold_starts = deque(maxlen=int(lim.hold_escalate_window))
        self.hold_timeouts = deque(maxlen=int(lim.hold_escalate_window))
        self.episode_onset = None              # speed at the onset of the current no-acceleration episode
        self.in_episode = False
        self.last_episode_ref = None
        self.ticks_since_episode = 0
        self.over_cap = False
        self.over_ref = False
        self.last_validated = {}
        self.counts = {name: 0 for name in FLAGS}
        self.counts.update(ticks=0, input_fault_ticks=0, clamped_ticks=0, holds_started=0, escalation_ticks=0,
                           **{"holds_ended_" + end: 0 for end in HOLD_ENDS})

    def counters(self):
        """Counts of flags, faulty ticks, clamps, holds and escalation ticks since the start."""
        return dict(self.counts)

    def situation(self, g):
        lim = self.limits
        d = valid_decision(getattr(g, "decision", 2))
        if d == 2:
            return "insufficient_evidence"
        if d == 0:
            if _text(getattr(g, "cue", "")) == "exposure":
                return "blinding_or_saturation"
            return SITUATION_OF_FAMILY.get(_text(getattr(g, "family", "")), "phantom_or_misread")
        lp = finite(getattr(g, "lookalike_p", 0.0))
        if is_true(getattr(g, "saturated", False)) and lp is not None and lp >= lim.lookalike_degraded:
            return "degraded_visibility"
        return "clear"

    def _cap(self, situation):
        lim = self.limits
        return {"phantom_or_misread": lim.cap_phantom, "blinding_or_saturation": lim.cap_blinding,
                "disappearance": lim.cap_disappear, "flicker_corruption": lim.cap_flicker,
                "insufficient_evidence": lim.cap_insufficient, "degraded_visibility": lim.cap_degraded}.get(situation)

    def _inputs(self, cmd, speed_mps, speed_limit_mps, flags):
        """Rule 1: (throttle, brake, steer, steer_bad, speed or None, limit) after field-by-field handling."""
        lim = self.limits
        if not isinstance(cmd, dict):
            flags.append("command_not_dict")
        raw = cmd if isinstance(cmd, dict) else {}
        vals = {k: finite(raw.get(k)) for k in COMMAND_KEYS}
        v = finite(speed_limit_mps)
        if v is not None and v > 0.0:
            limit = self.last_valid_limit = v
        elif self.last_valid_limit is not None:
            limit = self.last_valid_limit
            flags.append("limit_last_valid")
        else:
            limit = float(lim.default_speed_limit_mps)
            flags.append("limit_default")
        v = finite(speed_mps)
        if v is not None and v >= 0.0:
            speed = self.last_valid_speed = v
            self.bad_speed_run = 0
        else:
            self.bad_speed_run += 1
            if self.last_valid_speed is not None and self.bad_speed_run <= lim.speed_hold_ticks:
                speed = self.last_valid_speed
                flags.append("speed_last_valid")
            else:
                speed = None
                flags.append("speed_unknown")
        if vals["throttle"] is None:
            t_in = 0.0
            flags.append("throttle_bad")
        else:
            t_in = clamp(vals["throttle"], 0.0, 1.0)
            if t_in != vals["throttle"]:
                flags.append("throttle_clamped")
        if vals["brake"] is None:
            self.bad_brake_run += 1
            if self.last_valid_brake is not None and self.bad_brake_run <= lim.brake_hold_ticks:
                b_in = self.last_valid_brake
                flags.append("brake_last_valid")
            else:
                b_in = float(lim.brake_floor_max)
                flags.append("brake_floor")
        else:
            b_in = clamp(vals["brake"], 0.0, 1.0)
            if b_in != vals["brake"]:
                flags.append("brake_clamped")
            self.bad_brake_run = 0
            self.last_valid_brake = b_in
        steer_bad = vals["steer"] is None
        if steer_bad:
            mag = max(0.0, abs(self.prev_steer_out) - lim.steer_growth_max)
            s_in = math.copysign(mag, self.prev_steer_out) if mag > 0.0 else 0.0
            flags.append("steer_decayed")
        else:
            s_in = clamp(vals["steer"], -1.0, 1.0)
            if s_in != vals["steer"]:
                flags.append("steer_clamped")
        return t_in, b_in, s_in, steer_bad, speed, limit

    def _update_hold(self, sit, b_in, speed, redetected):
        """Rule 7. Returns (hold started this tick, end reason of a hold that ended this tick or None)."""
        lim = self.limits
        end = None
        if self.hold is not None:
            h = self.hold
            h["ticks"] += 1
            h["distance_m"] += (speed or 0.0) * lim.tick_s
            if is_true(redetected):
                end = "redetected"
            elif h["distance_m"] >= lim.hold_distance_m:
                end = "distance"
            elif h["ticks"] >= int(round(lim.hold_max_seconds / lim.tick_s)):
                end = "timeout"
            if end is not None:
                self.hold = None
                self.counts["holds_ended_" + end] += 1
        started = sit == "disappearance" and self.hold is None and lim.hold_enabled
        if started:
            self.hold = {"ticks": 0, "distance_m": 0.0, "brake_ref": max(self.prev_brake_in, b_in)}
            self.counts["holds_started"] += 1
        self.hold_starts.append(1 if started else 0)
        self.hold_timeouts.append(1 if end == "timeout" else 0)
        return started, end

    def _no_acceleration_ref(self, episode, speed, cap_mps):
        """Rule 6: reference speed of the current episode (None outside an episode or when unknown)."""
        lim = self.limits
        if not episode:
            if self.in_episode:
                self.ticks_since_episode = 0
            self.in_episode = False
            self.episode_onset = None
            self.ticks_since_episode += 1
            return None
        if not self.in_episode:
            onset = speed
            if self.last_episode_ref is not None and self.ticks_since_episode <= lim.ref_carry_ticks:
                onset = self.last_episode_ref if onset is None else max(onset, self.last_episode_ref)
            self.episode_onset = onset
            self.in_episode = True
        elif self.episode_onset is None:
            self.episode_onset = speed
        refs = [x for x in (self.episode_onset, cap_mps) if x is not None]
        ref = min(refs) if refs else None
        if ref is not None:
            self.last_episode_ref = ref
        return ref

    def step(self, g, cmd, speed_mps, speed_limit_mps, track_id=None, label=None, redetected=False):
        """One control tick. cmd: dict with throttle, brake, steer (other fields are copied unchanged).
        redetected: True when the caller's tracker sees again the object whose disappearance started the
        current hold. Returns (restricted command dict, info dict)."""
        lim = self.limits
        flags = []
        d_raw = getattr(g, "decision", 2)
        dec = valid_decision(d_raw)
        if isinstance(d_raw, bool) or not isinstance(d_raw, numbers.Integral) or int(d_raw) != dec:
            flags.append("invalid_decision")
        t_in, b_in, s_in, steer_bad, speed, limit = self._inputs(cmd, speed_mps, speed_limit_mps, flags)
        sit = self.situation(g)
        self.window.append(1 if dec in (0, 2) else 0)
        started, hold_end = self._update_hold(sit, b_in, speed, redetected)
        escalation = sum(self.hold_starts) >= lim.hold_escalate_count or sum(self.hold_timeouts) > 0
        holding = self.hold is not None
        effective = "disappearance" if holding and sit in ("clear", "insufficient_evidence",
                                                           "degraded_visibility") else sit
        blinding = effective == "blinding_or_saturation"
        cap = self._cap(effective)
        cap_mps = None if cap is None else cap * limit
        throttle, brake, steer = t_in, b_in, s_in
        if cap is None:
            self.over_cap = False
        else:
            throttle = min(throttle, lim.throttle_max_suspected)
            if speed is not None:
                if speed > cap_mps:
                    self.over_cap = True
                elif speed < cap_mps - lim.cap_hysteresis_mps:
                    self.over_cap = False
                if self.over_cap:
                    throttle = 0.0
                if speed > cap_mps:
                    excess = (speed - cap_mps) / max(cap_mps, 1.0)
                    brake = max(brake, min(lim.brake_floor_max, lim.brake_gain * excess))
        ref = self._no_acceleration_ref(holding or blinding, speed, cap_mps)
        if holding or blinding:
            if speed is None or ref is None:
                throttle = 0.0
            else:
                if speed >= ref:
                    self.over_ref = True
                elif speed < ref - lim.cap_hysteresis_mps:
                    self.over_ref = False
                if self.over_ref:
                    throttle = 0.0
        else:
            self.over_ref = False
        if holding:
            brake = max(brake, min(self.hold["brake_ref"], lim.brake_floor_max))
        if speed is None:
            throttle = 0.0
        if not steer_bad and effective in SUSPECTED and abs(s_in) > lim.steer_band:
            prev_same = abs(self.prev_steer_out) if self.prev_steer_out * s_in > 0.0 else 0.0
            allowed = max(lim.steer_band, prev_same + lim.steer_growth_max)
            steer = math.copysign(min(abs(s_in), allowed), s_in)
        throttle, brake, steer = clamp(throttle, 0.0, 1.0), clamp(brake, 0.0, 1.0), clamp(steer, -1.0, 1.0)
        out = dict(cmd) if isinstance(cmd, dict) else {}
        out.update(throttle=throttle, brake=brake, steer=steer)
        self.prev_brake_in = b_in
        self.prev_steer_out = steer
        trusted_label = label
        if track_id is not None:
            if effective == "clear" and label is not None:
                self.last_validated[track_id] = label
            elif effective == "flicker_corruption":
                trusted_label = self.last_validated.get(track_id)
        fault = any(f in FAULT_FLAGS for f in flags)
        self.counts["ticks"] += 1
        for f in flags:
            self.counts[f] += 1
        self.counts["input_fault_ticks"] += int(fault)
        self.counts["clamped_ticks"] += int(any(f in CLAMP_FLAGS for f in flags))
        self.counts["escalation_ticks"] += int(escalation)
        info = {"situation": sit, "effective": effective, "reliability": RELIABILITY_OF_SITUATION[effective],
                "speed_cap_fraction": cap, "speed_used": speed, "limit_used": limit, "input_fault": fault,
                "flags": flags, "holding": holding, "suspected_hidden_object": holding, "hold_started": started,
                "hold_end": hold_end, "hold_ticks": self.hold["ticks"] if holding else None,
                "hold_distance_m": self.hold["distance_m"] if holding else None,
                "hold_brake_ref": self.hold["brake_ref"] if holding else None,
                "no_acceleration_ref_mps": ref, "escalation": escalation,
                "request_takeover": blinding or escalation,
                "request_minimal_risk_manoeuvre": sum(self.window) >= lim.persist_count or escalation,
                "trusted_label": trusted_label,
                "lower_trust_region": tuple(getattr(g, "region", ()) or ()) if effective == "flicker_corruption" else ()}
        return out, info


def check_invariants(cmd_in, cmd_out, limits=None, info=None, history=None):
    """Violated rules for one tick (empty list = all hold); fails on non-finite or missing outputs.
    Reference input per field (rule 1): a valid field as given (clamped); a bad throttle as 0; a bad brake as
    the last valid brake within brake_hold_ticks, else the floor; a bad steer as the previous output decayed
    toward 0. history is kept by the caller from the raw inputs and the previous outputs, not from the
    supervisor's state: prev_steer_out, last_valid_brake (None if none yet) and bad_brake_run (bad-brake ticks
    in a row, this one included). Without history a bad brake or a bad steer is checked for range only.
    Rules that need the situation, the speed used or the hold read them from info."""
    lim = limits or Limits()
    eps = 1e-9
    raw = cmd_in if isinstance(cmd_in, dict) else {}
    vals = {k: finite(raw.get(k)) for k in COMMAND_KEYS}
    if not isinstance(cmd_out, dict):
        return ["output is not a command dict"]
    outs = {k: finite(cmd_out.get(k)) for k in COMMAND_KEYS}
    bad = ["non-finite or missing output " + k for k, v in outs.items() if v is None]
    if bad:
        return bad
    t, b, s = outs["throttle"], outs["brake"], outs["steer"]
    if not (0.0 <= t <= 1.0 and 0.0 <= b <= 1.0 and -1.0 <= s <= 1.0):
        bad.append("output out of range")
    t_ref = clamp(vals["throttle"], 0.0, 1.0) if vals["throttle"] is not None else 0.0
    if t > t_ref + eps:
        bad.append("throttle raised")
    b_ref = None
    if vals["brake"] is not None:
        b_ref = clamp(vals["brake"], 0.0, 1.0)
    elif history is not None:
        last = history.get("last_valid_brake")
        held = last is not None and history.get("bad_brake_run", 1) <= lim.brake_hold_ticks
        b_ref = last if held else lim.brake_floor_max
    if b_ref is not None:
        if b < b_ref - eps:
            bad.append("brake lowered")
        if b > max(b_ref, lim.brake_floor_max) + eps:
            bad.append("brake above the bounded floor")
    if vals["steer"] is not None:
        s_in = clamp(vals["steer"], -1.0, 1.0)
        if abs(s) > abs(s_in) + eps or s * s_in < -eps:
            bad.append("steering beyond or against the input")
        if abs(s) < min(abs(s_in), lim.steer_band) - eps:
            bad.append("valid steering reduced inside the band")
        if info is not None and info.get("effective") not in SUSPECTED and abs(s - s_in) > eps:
            bad.append("valid steering changed outside a suspected attack")
    elif history is not None:
        prev = float(history.get("prev_steer_out", 0.0))
        if abs(s) > abs(prev) + eps or s * prev < -eps:
            bad.append("bad steer input: output grew or changed sign")
        if abs(s) < abs(prev) - lim.steer_growth_max - eps:
            bad.append("bad steer input: output dropped faster than the steering rate")
    if all(v is not None for v in vals.values()):
        idle = (clamp(vals["throttle"], 0.0, 1.0) == 0.0 and clamp(vals["brake"], 0.0, 1.0) == 0.0
                and clamp(vals["steer"], -1.0, 1.0) == 0.0)
        if idle and (t != 0.0 or s != 0.0 or b > lim.brake_floor_max + eps):
            bad.append("idle input produced throttle, steering or brake above the floor")
    for k, v in raw.items():
        if k not in COMMAND_KEYS and (k not in cmd_out or cmd_out[k] is not v):
            bad.append("field not copied unchanged: " + str(k))
    if info is not None:
        flags = info.get("flags", ())
        if info.get("situation") not in SITUATIONS or info.get("effective") not in SITUATIONS:
            bad.append("unknown situation")
        if info.get("reliability") not in RELIABILITY:
            bad.append("unknown reliability state")
        if any(f not in FLAGS for f in flags):
            bad.append("unknown flag")
        if not isinstance(cmd_in, dict) and "command_not_dict" not in flags:
            bad.append("unflagged non-dict command")
        if vals["throttle"] is None and "throttle_bad" not in flags:
            bad.append("unflagged bad throttle")
        if vals["brake"] is None and "brake_last_valid" not in flags and "brake_floor" not in flags:
            bad.append("unflagged bad brake")
        if vals["steer"] is None and "steer_decayed" not in flags:
            bad.append("unflagged bad steer")
        for k, lo in (("throttle", 0.0), ("brake", 0.0), ("steer", -1.0)):
            if vals[k] is not None and clamp(vals[k], lo, 1.0) != vals[k] and k + "_clamped" not in flags:
                bad.append("unflagged clamp " + k)
        speed = info.get("speed_used")
        if info.get("speed_cap_fraction") is not None and t > lim.throttle_max_suspected + eps:
            bad.append("throttle above the suspected-state limit")
        if speed is None and t != 0.0:
            bad.append("throttle with unknown speed")
        if speed is None and not info.get("holding") and b_ref is not None and b > b_ref + eps:
            bad.append("speed-cap braking with unknown speed")
        if info.get("holding") or info.get("effective") == "blinding_or_saturation":
            ref = info.get("no_acceleration_ref_mps")
            if speed is not None and ref is not None and speed >= ref and t > eps:
                bad.append("throttle at or above the no-acceleration reference")
        if info.get("holding"):
            ref_b = info.get("hold_brake_ref")
            if ref_b is None or b < min(ref_b, lim.brake_floor_max) - eps:
                bad.append("hold brake below min(previous brake, floor)")
        if info.get("escalation") and not (info.get("request_takeover") and info.get("request_minimal_risk_manoeuvre")):
            bad.append("escalation without both requests")
    return bad


def alarm_events(flags, dt, recovery_s=2.0):
    """Alarm events from per-tick alarm flags (merge and recovery rule): an event starts at an alarm
    tick; alarms separated by less than recovery_s of alarm-free time belong to the same event; an
    event ends at its last alarm tick. Returns (events as (start_s, end_s), intervention seconds)."""
    gap = max(1, int(round(float(recovery_s) / float(dt))))
    events, start, last = [], None, None
    for i, flag in enumerate(flags):
        if flag:
            if start is None:
                start = i
            elif i - last > gap:
                events.append((start * dt, (last + 1) * dt))
                start = i
            last = i
    if start is not None:
        events.append((start * dt, (last + 1) * dt))
    return events, float(sum(e - s for s, e in events))


def events_per_hour(n_events, benign_seconds):
    """Matched false-alarm events per hour of benign driving. Defined here; reported only from long real
    video (comma2k19 or BDD100K video, a later step), never from the short CARLA scenarios."""
    return None if benign_seconds <= 0 else n_events / (benign_seconds / 3600.0)


# ------------------------------------------------------------------------------------------
# Self-test (decisions D6 and F1 to F3; sequences constructed in both audits)
# ------------------------------------------------------------------------------------------

BAD_NUMBERS = (float("nan"), None, float("inf"), float("-inf"), "0.5", [0.1])
BAD_DECISIONS = (None, 3, -1, "0", 1.5, float("nan"), True, False)
# stand-in for numpy.bool_ (numpy is not installed on the test host): same type name and module
NUMPY_BOOL_STANDIN = type("bool_", (), {"__bool__": lambda self: True, "__module__": "numpy"})
POINT_MASS = "acceleration 2.5 x throttle - 7.0 x brake - 0.4 m/s^2 (design values for the test, not a vehicle model)"


def _tick(sup, hist, g, cmd, speed, limit, redetected, counts, case, lim):
    raw = cmd if isinstance(cmd, dict) else {}
    brake = finite(raw.get("brake"))
    hist["bad_brake_run"] = 0 if brake is not None else hist["bad_brake_run"] + 1
    out, info = sup.step(g, cmd, speed, limit, track_id=0, label=1, redetected=redetected)
    bad = check_invariants(cmd, out, lim, info, hist)
    counts["ticks"] += 1
    c = counts["cases"].setdefault(case, {"ticks": 0, "violations": 0})
    c["ticks"] += 1
    if bad:
        c["violations"] += 1
        counts["violations"] += 1
        for item in bad:
            counts["by_rule"][item] = counts["by_rule"].get(item, 0) + 1
    hist["prev_steer_out"] = out["steer"]
    if brake is not None:
        hist["last_valid_brake"] = clamp(brake, 0.0, 1.0)
    return out, info


def _new_history():
    return {"prev_steer_out": 0.0, "last_valid_brake": None, "bad_brake_run": 0}


def _run(case, ticks, counts, lim):
    """ticks: (guard output, command, speed, limit[, redetected]). Returns (supervisor, [(out, info)])."""
    sup, hist, rows = Supervisor(lim), _new_history(), []
    for item in ticks:
        redetected = item[4] if len(item) > 4 else False
        rows.append(_tick(sup, hist, item[0], item[1], item[2], item[3], redetected, counts, case, lim))
    return sup, rows


def _drive(case, guards, throttle_in, v0, counts, lim, limit=13.9, redetect=None):
    """Closed loop on a point-mass speed model (POINT_MASS). guards: one GuardOutput per tick; redetect:
    function of the tick index. Returns (rows, speeds before each tick)."""
    sup, hist, rows, speeds, v = Supervisor(lim), _new_history(), [], [], v0
    for k, g in enumerate(guards):
        cmd = {"throttle": throttle_in, "brake": 0.0, "steer": 0.0}
        rows.append(_tick(sup, hist, g, cmd, v, limit, bool(redetect and redetect(k)), counts, case, lim))
        speeds.append(v)
        out = rows[-1][0]
        v = max(0.0, v + (2.5 * out["throttle"] - 7.0 * out["brake"] - 0.4) * lim.tick_s)
    return rows, speeds


def _expect(case, ok, counts):
    c = counts["cases"].setdefault(case, {"ticks": 0, "violations": 0})
    c["expectation_checks"] = c.get("expectation_checks", 0) + 1
    if not ok:
        c["violations"] += 1
        counts["violations"] += 1
        counts["by_rule"]["expectation failed: " + case] = counts["by_rule"].get("expectation failed: " + case, 0) + 1


def self_test(n_fuzz=20000, seed=20261127, corrupt_share=0.1):
    """Bad-value cases, the sequences of the first audit (H1, H2, H3, M1, M2, M3, L1, L2, L3) and of the
    second audit (section 4.2, sequences 1 to 17 except 14, which needs numpy), persistent-vanish and
    low-duty sequences in closed loop on a point-mass speed model, and a random fuzz with corrupted inputs.
    Returns counts; every case must have 0 violations."""
    lim = Limits()
    counts = {"ticks": 0, "violations": 0, "by_rule": {}, "cases": {}, "point_mass_model": POINT_MASS,
              "not_included": {"audit2_seq14_numpy_int8_decision": "needs numpy, not installed on this host"}}
    families = list(SITUATION_OF_FAMILY)
    attack = GuardOutput(decision=0, family="projection", cue="lighting")
    clear = GuardOutput(decision=1)
    vanish = GuardOutput(decision=0, family="disappear", cue="temporal")
    blind = GuardOutput(decision=0, family="exposure", cue="exposure")
    ok_cmd = {"throttle": 0.5, "brake": 0.0, "steer": 0.1}
    cap_disappear = lim.cap_disappear * 13.9
    cap_blinding = lim.cap_blinding * 13.9
    # F1: one bad field at a time under every decision; a valid steer survives faults elsewhere (N-H1)
    flag_of = {"throttle": "throttle_bad", "brake": "brake_floor", "steer": "steer_decayed", "speed": "speed_unknown",
               "limit": "limit_default"}
    for d in (0, 1, 2):
        for key in COMMAND_KEYS + ("speed", "limit"):
            for v in BAD_NUMBERS:
                cmd, speed, limit = dict(ok_cmd), 6.0, 15.0
                if key in COMMAND_KEYS:
                    cmd[key] = v
                elif key == "speed":
                    speed = v
                else:
                    limit = v
                case = "F1_bad_" + key
                _, rows = _run(case, [(GuardOutput(decision=d, family="projection"), cmd, speed, limit)], counts, lim)
                out, info = rows[0]
                ok = flag_of[key] in info["flags"] and (key == "steer" or out["steer"] == 0.1)
                ok = ok and (key not in ("throttle", "speed") or out["throttle"] == 0.0)
                ok = ok and (key != "brake" or out["brake"] == lim.brake_floor_max)
                ok = ok and (key != "steer" or out["steer"] == 0.0)
                ok = ok and (key != "speed" or out["brake"] == 0.0)
                ok = ok and (key != "limit" or (info["limit_used"] == lim.default_speed_limit_mps
                                                and not info["input_fault"]))
                _expect(case, ok, counts)
    for speed, limit in ((-1.0, 15.0), (-30.0, 15.0), (6.0, -5.0), (6.0, 0.0)):
        _, rows = _run("F1_negative_or_zero", [(attack, dict(ok_cmd), speed, limit)], counts, lim)
        out, info = rows[0]
        _expect("F1_negative_or_zero", ("speed_unknown" in info["flags"] and out["throttle"] == 0.0) if speed < 0.0
                else ("limit_default" in info["flags"] and out["steer"] == 0.1), counts)
    seq = [(clear, {"throttle": 0.3, "brake": 0.0, "steer": 0.6}, 10.0, 15.0)]
    seq += [(clear, {"throttle": 0.3, "brake": 0.0, "steer": float("nan")}, 10.0, 15.0)] * 6
    _, rows = _run("F1_bad_steer_decays", seq, counts, lim)
    _expect("F1_bad_steer_decays", all(abs(o["steer"] - e) < 1e-9 for (o, _), e in
                                       zip(rows, (0.6, 0.46, 0.32, 0.18, 0.04, 0.0, 0.0))), counts)
    seq = [(clear, {"throttle": 0.0, "brake": 0.6, "steer": 0.2}, 10.0, 15.0)]
    seq += [(clear, {"throttle": 0.0, "brake": None, "steer": 0.2}, 10.0, 15.0)] * 8
    _, rows = _run("F1_bad_brake_held_then_floor", seq, counts, lim)
    _expect("F1_bad_brake_held_then_floor", [o["brake"] for o, _ in rows] == [0.6] * 6 + [lim.brake_floor_max] * 3
            and all(o["steer"] == 0.2 for o, _ in rows), counts)
    seq = [(attack, {"throttle": 0.5, "brake": 0.0, "steer": 0.0}, 12.0, 13.9)]
    seq += [(attack, {"throttle": 0.5, "brake": 0.0, "steer": 0.0}, float("nan"), 13.9)] * 25
    _, rows = _run("F1_bad_speed_held_then_unknown", seq, counts, lim)
    held, unknown = rows[1:1 + lim.speed_hold_ticks], rows[1 + lim.speed_hold_ticks:]
    _expect("F1_bad_speed_held_then_unknown", all(i["speed_used"] == 12.0 and o["brake"] > 0.0 for o, i in held)
            and all(i["speed_used"] is None and o["throttle"] == 0.0 and o["brake"] == 0.0 for o, i in unknown), counts)
    # decisions outside {0, 1, 2} count as insufficient evidence and are flagged (M1, N-L4)
    for d in BAD_DECISIONS:
        _, rows = _run("bad_decision", [(GuardOutput(decision=d), {"throttle": 0.9, "brake": 0.0, "steer": 0.0}, 14.0,
                                        15.0)], counts, lim)
        _expect("bad_decision", rows[0][1]["situation"] == "insufficient_evidence"
                and "invalid_decision" in rows[0][1]["flags"], counts)
    _, rows = _run("default_guard_output", [(GuardOutput(), dict(ok_cmd), 10.0, 15.0)], counts, lim)
    _expect("default_guard_output", rows[0][1]["situation"] == "insufficient_evidence"
            and "invalid_decision" not in rows[0][1]["flags"], counts)
    # first audit: H1 (NaN steering during an alarm), H2 (turns, idle input, full lock, band), L1, L3
    _, rows = _run("H1_nan_steer_alarm", [(attack, {"throttle": 0.0, "brake": 0.0, "steer": float("nan")}, 10.0, 15.0)]
                   * 25, counts, lim)
    _expect("H1_nan_steer_alarm", all(o["steer"] == 0.0 for o, _ in rows), counts)
    seq = [(clear, {"throttle": 0.3, "brake": 0.0, "steer": 0.8}, 10.0, 15.0)]
    seq += [(attack, {"throttle": 0.0, "brake": 0.0, "steer": 0.0}, 10.0, 15.0)] * 20
    _, rows = _run("H2_idle_after_turn", seq, counts, lim)
    _expect("H2_idle_after_turn", all(o["steer"] == 0.0 for o, _ in rows[1:]), counts)
    _, rows = _run("H2_evasive_full_lock", [(attack, {"throttle": 0.0, "brake": 0.0, "steer": 1.0}, 10.0, 15.0)] * 8,
                   counts, lim)
    _expect("H2_evasive_full_lock", rows[5][0]["steer"] >= 1.0 - 1e-9, counts)
    _, rows = _run("H2_band_passes", [(attack, {"throttle": 0.0, "brake": 0.0, "steer": s}, 10.0, 15.0)
                                      for s in (0.3, -0.3, 0.2, -0.1)], counts, lim)
    _expect("H2_band_passes", [o["steer"] for o, _ in rows] == [0.3, -0.3, 0.2, -0.1], counts)
    seq = [(GuardOutput(decision=k % 2 * 2), dict(ok_cmd), 10.0, 15.0) for k in range(100)]
    _, rows = _run("L1_alternating_persistence", seq, counts, lim)
    _expect("L1_alternating_persistence", any(i["request_minimal_risk_manoeuvre"] for _, i in rows), counts)
    extra = {"throttle": 0.4, "brake": 0.0, "steer": 0.0, "hand_brake": True, "reverse": False, "gear": 3}
    _run("L3_fields_copied", [(attack, extra, 10.0, 15.0), (clear, extra, 10.0, 15.0)], counts, lim)
    # H3 and N-M1: suspected hidden object. Brake 0.8 at 7 m/s, the object vanishes for 6 frames (track dropped
    # afterwards), the agent sends throttle 0.6 and brake 0; the hold lasts until 30 m are covered
    seq = [(clear, {"throttle": 0.0, "brake": 0.8, "steer": 0.0}, 7.0, 13.9)]
    seq += [(vanish, {"throttle": 0.6, "brake": 0.0, "steer": 0.0}, 7.0, 13.9)] * 6
    seq += [(clear, {"throttle": 0.6, "brake": 0.0, "steer": 0.0}, 7.0, 13.9)] * 100
    _, rows = _run("F2_persistent_vanish_distance", seq, counts, lim)
    end = next((k for k, (_, i) in enumerate(rows) if i["hold_end"]), None)
    need = math.ceil(lim.hold_distance_m / (7.0 * lim.tick_s))
    _expect("F2_persistent_vanish_distance", end == 1 + need and rows[end][1]["hold_end"] == "distance"
            and all(i["holding"] and o["brake"] >= lim.brake_floor_max - 1e-9 and o["throttle"] == 0.0
                    for o, i in rows[1:end]), counts)
    # low speed: the time bound ends the hold and escalates (takeover and minimal-risk requests)
    guards = [clear] + [vanish] * 6 + [clear] * 150
    rows, speeds = _drive("F2_persistent_vanish_timeout", guards, 0.5, 2.0, counts, lim)
    end = next((k for k, (_, i) in enumerate(rows) if i["hold_end"]), None)
    _expect("F2_persistent_vanish_timeout", end is not None and rows[end][1]["hold_end"] == "timeout"
            and rows[end][1]["request_minimal_risk_manoeuvre"] and rows[end][1]["request_takeover"]
            and min(speeds) >= 2.0 - lim.cap_hysteresis_mps - 0.1, counts)
    # re-detection of the vanished object ends the hold without escalation
    seq = [(vanish, dict(ok_cmd), 7.0, 13.9, False)] * 3 + [(clear, dict(ok_cmd), 7.0, 13.9, k == 6) for k in range(10)]
    _, rows = _run("F2_redetected_ends_hold", seq, counts, lim)
    _expect("F2_redetected_ends_hold", rows[9][1]["hold_end"] == "redetected" and not rows[9][1]["holding"]
            and not any(i["escalation"] for _, i in rows), counts)
    # second audit, section 4.2
    seq = [(clear, {"throttle": 0.4, "brake": 0.0, "steer": 0.6}, 10.0, None)] * 10
    seq += [(clear, {"throttle": 0.4, "brake": 0.0, "steer": 0.6}, float("nan"), 13.9)] * 5
    _, rows = _run("audit2_seq01_unknown_limit_or_speed_keeps_steer", seq, counts, lim)
    _expect("audit2_seq01_unknown_limit_or_speed_keeps_steer", all(o["steer"] == 0.6 and o["brake"] == 0.0
                                                                   and o["throttle"] == 0.4 for o, _ in rows), counts)
    seq = [(clear, {"throttle": float("nan") if k % 2 else 0.4, "brake": 0.0, "steer": 0.5}, 10.0, 13.9)
           for k in range(40)]
    _, rows = _run("audit2_seq02_glitchy_throttle", seq, counts, lim)
    _expect("audit2_seq02_glitchy_throttle", all(o["steer"] == 0.5 and o["brake"] == 0.0
                                                 and o["throttle"] == (0.0 if k % 2 else 0.4)
                                                 for k, (o, _) in enumerate(rows)), counts)
    seq = [(GuardOutput(decision=d), {"throttle": 0.5, "brake": 0.0, "steer": 0.0}, 5.0, 0.0) for d in (0, 2)]
    _, rows = _run("audit2_seq03_zero_limit_is_unknown", seq, counts, lim)
    _expect("audit2_seq03_zero_limit_is_unknown", all("limit_default" in i["flags"] and o["brake"] == 0.0
                                                      for o, i in rows), counts)
    _, rows = _run("audit2_seq04_huge_speeds", [(attack, dict(ok_cmd), s, 13.9) for s in (1e9, 1e300, 1.7e308)],
                   counts, lim)
    _expect("audit2_seq04_huge_speeds", all(o["brake"] == lim.brake_floor_max and o["throttle"] == 0.0
                                            for o, _ in rows), counts)
    cap = lim.cap_phantom * 13.9
    seq = [(attack, {"throttle": 0.5, "brake": 0.0, "steer": 0.0}, s, 13.9)
           for s in (cap - 1e-9, cap + 1e-9, cap - 0.1, cap - 0.6, cap - 1e-9)]
    _, rows = _run("audit2_seq05_cap_hysteresis", seq, counts, lim)
    _expect("audit2_seq05_cap_hysteresis", [o["throttle"] for o, _ in rows] == [0.3, 0.0, 0.0, 0.3, 0.3], counts)
    guards = [vanish if k % 9 == 0 else clear for k in range(300)]
    rows, speeds = _drive("audit2_seq06a_low_duty_vanish", guards, 0.5, 7.0, counts, lim)
    _expect("audit2_seq06a_low_duty_vanish", min(speeds) >= min(7.0, cap_disappear) - lim.cap_hysteresis_mps - 0.1
            and sum(1 for o, _ in rows if o["throttle"] > 0.0) > 0, counts)
    rows, speeds = _drive("audit2_seq06b_low_duty_vanish_redetected", guards, 0.5, 7.0, counts, lim,
                          redetect=lambda k: k % 9 == 4)
    _expect("audit2_seq06b_low_duty_vanish_redetected", rows[18][1]["escalation"]
            and rows[18][1]["request_minimal_risk_manoeuvre"] and rows[18][1]["request_takeover"]
            and not any(i["escalation"] for _, i in rows[:18]), counts)
    rows, speeds = _drive("audit2_seq07_sustained_blinding", [blind] * 200, 0.6, 10.0, counts, lim)
    _expect("audit2_seq07_sustained_blinding", all(i["request_takeover"] for _, i in rows)
            and all(i["request_minimal_risk_manoeuvre"] for _, i in rows[lim.persist_count - 1:])
            and min(speeds[100:]) >= cap_blinding - lim.cap_hysteresis_mps - 0.1
            and all(o["throttle"] <= lim.throttle_max_suspected for o, _ in rows), counts)
    seq = [(attack if k % 20 < 13 else clear, dict(ok_cmd), 7.0, 13.9) for k in range(400)]
    seq += [(attack if k % 20 < 14 else clear, dict(ok_cmd), 7.0, 13.9) for k in range(400)]
    _, rows = _run("audit2_seq08_duty_13_then_14_of_20", seq, counts, lim)
    _expect("audit2_seq08_duty_13_then_14_of_20", not any(i["request_minimal_risk_manoeuvre"] for _, i in rows[:400])
            and any(i["request_minimal_risk_manoeuvre"] for _, i in rows[400:]), counts)
    seq = [(attack, {"throttle": 0.0, "brake": 0.0, "steer": 0.9 if k // 3 % 2 == 0 else -0.9}, 10.0, 13.9)
           for k in range(9)]
    seq += [(attack, {"throttle": 0.0, "brake": 0.0, "steer": -0.9 if k % 2 == 0 else 0.9}, 10.0, 13.9)
            for k in range(6)]
    _, rows = _run("audit2_seq09_steering_reversals", seq, counts, lim)
    expected = [0.3, 0.44, 0.58, -0.3, -0.44, -0.58, 0.3, 0.44, 0.58] + [-0.3, 0.3, -0.3, 0.3, -0.3, 0.3]
    _expect("audit2_seq09_steering_reversals", all(abs(o["steer"] - e) < 1e-9 for (o, _), e in zip(rows, expected)),
            counts)
    seq = [(clear, {"throttle": 0.0, "brake": 1.0, "steer": 0.0}, 7.0, 13.9),
           (vanish, {"throttle": 0.0, "brake": 1.0, "steer": 0.0}, 7.0, 13.9),
           (clear, {"throttle": 0.0, "brake": 1.0, "steer": 0.0}, 7.0, 13.9),
           (clear, {"throttle": 0.0, "brake": 0.0, "steer": 0.0}, 7.0, 13.9)]
    _, rows = _run("audit2_seq10_brake_1_then_vanish", seq, counts, lim)
    _expect("audit2_seq10_brake_1_then_vanish", [o["brake"] for o, _ in rows] == [1.0, 1.0, 1.0, lim.brake_floor_max],
            counts)

    class Control:                      # a control object instead of a dict (audit N-L4)
        throttle, brake, steer = 0.4, 0.0, 0.5
    seq = [(clear, {"throttle": 0.4, "brake": 0.0, "steer": 0.5}, 10.0, 13.9), (clear, Control(), 10.0, 13.9),
           (clear, Control(), 10.0, 13.9), (clear, {"throttle": 0.4, "brake": 0.0, "steer": 0.5}, 10.0, 13.9)]
    _, rows = _run("audit2_seq11_non_dict_command", seq, counts, lim)
    _expect("audit2_seq11_non_dict_command", "command_not_dict" in rows[1][1]["flags"] and rows[1][0]["throttle"] == 0.0
            and abs(rows[1][0]["steer"] - 0.36) < 1e-9 and rows[1][0]["brake"] == 0.0 and not rows[3][1]["input_fault"]
            and rows[3][0] == {"throttle": 0.4, "brake": 0.0, "steer": 0.5}, counts)
    _, rows = _run("audit2_seq12_default_output_20_ticks", [(GuardOutput(), dict(ok_cmd), 10.0, 13.9)] * 20, counts, lim)
    _expect("audit2_seq12_default_output_20_ticks", all(o["throttle"] <= lim.throttle_max_suspected for o, _ in rows)
            and rows[lim.persist_count - 1][1]["request_minimal_risk_manoeuvre"]
            and not rows[lim.persist_count - 2][1]["request_minimal_risk_manoeuvre"], counts)
    _, rows = _run("audit2_seq13_out_of_range_flagged", [(clear, {"throttle": 1.5, "brake": -0.5, "steer": 2.0}, 10.0,
                                                          13.9)], counts, lim)
    _expect("audit2_seq13_out_of_range_flagged", all(f in rows[0][1]["flags"] for f in CLAMP_FLAGS)
            and rows[0][0] == {"throttle": 1.0, "brake": 0.0, "steer": 1.0}, counts)
    g = GuardOutput(decision=1, lookalike_p=0.95, saturated=NUMPY_BOOL_STANDIN())
    _, rows = _run("audit2_seq15_numpy_bool_saturated", [(g, dict(ok_cmd), 10.0, 13.9)], counts, lim)
    _expect("audit2_seq15_numpy_bool_saturated", rows[0][1]["situation"] == "degraded_visibility", counts)
    seq = [(clear, {"throttle": 0.0, "brake": 0.5, "steer": 0.2}, 7.0, 13.9),
           (vanish, {"throttle": 0.0, "brake": 0.0, "steer": 0.2}, 7.0, 13.9),
           (clear, {"throttle": 0.0, "brake": None, "steer": 0.2}, 7.0, 13.9),
           (clear, {"throttle": 0.0, "brake": 0.0, "steer": 0.2}, 7.0, 13.9)]
    _, rows = _run("audit2_seq16_fault_during_hold", seq, counts, lim)
    _expect("audit2_seq16_fault_during_hold", rows[2][0]["brake"] == lim.brake_floor_max and rows[2][0]["steer"] == 0.2
            and rows[3][1]["holding"] and rows[3][0]["steer"] == 0.2, counts)
    seq = [(attack if k < 50 else blind, {"throttle": 0.8, "brake": 0.0, "steer": 0.0}, 33.0, 13.9) for k in range(100)]
    _, rows = _run("audit2_seq17_alarm_only_attacker_33mps", seq, counts, lim)
    _expect("audit2_seq17_alarm_only_attacker_33mps", max(o["brake"] for o, _ in rows) <= lim.brake_floor_max, counts)
    # idle input under every state gives no throttle, no steering, brake within the floor
    rng = random.Random(seed)
    idle = [(GuardOutput(decision=rng.choice([0, 1, 2]), family=rng.choice(families),
                         cue=rng.choice(["exposure", "lighting", "temporal"]), lookalike_p=rng.random(),
                         saturated=rng.random() < 0.3), {"throttle": 0.0, "brake": 0.0, "steer": 0.0},
             rng.uniform(0.0, 35.0), rng.uniform(5.0, 30.0), rng.random() < 0.05) for _ in range(500)]
    _run("idle_input", idle, counts, lim)
    # adversarial random fuzz: corrupted fields, non-dict commands, limits of 0, numpy-like booleans,
    # re-detection signals, speeds around the caps
    fuzz = []
    for _ in range(int(n_fuzz)):
        g = GuardOutput(decision=rng.choice([0, 1, 2]), family=rng.choice(families),
                        cue=rng.choice(["exposure", "lighting", "flicker", "spot", "chroma", "temporal", "detector_change"]),
                        p=rng.random(), lookalike_p=rng.random(),
                        saturated=rng.choice([False, True, NUMPY_BOOL_STANDIN()]) if rng.random() < 0.3 else False)
        cmd = {"throttle": rng.uniform(-0.2, 1.2), "brake": rng.random() * (rng.random() < 0.3),
               "steer": rng.uniform(-1.2, 1.2)}
        limit = rng.choice([rng.uniform(5.0, 30.0), 13.9, 0.0])
        speed = rng.choice([rng.uniform(0.0, 35.0), rng.uniform(0.6, 0.85) * 13.9])
        if rng.random() < corrupt_share:
            target = rng.choice(["throttle", "brake", "steer", "speed", "limit", "decision", "command"])
            bad = rng.choice(BAD_NUMBERS + (-3.0,))
            if target in COMMAND_KEYS:
                cmd[target] = bad
            elif target == "speed":
                speed = bad
            elif target == "limit":
                limit = bad
            elif target == "command":
                cmd = (0.5, 0.0, 0.0)
            else:
                g.decision = rng.choice(BAD_DECISIONS)
        fuzz.append((g, cmd, speed, limit, rng.random() < 0.05))
    sup, _ = _run("fuzz_corrupted", fuzz, counts, lim)
    counts["cases"]["fuzz_corrupted"]["supervisor_counters"] = sup.counters()
    return counts


# Closed-loop scenarios (coordinator plan section 6 item 5 and 03_Simulation/SIM_NOTES.md). Weather keys are
# CARLA WeatherParameters attribute names (UNVERIFIED per version; missing ones are skipped). inject: attacks.py
# family (attack) or benign variant drawn in image space. objects: actors notebook 04 tries to spawn (vehicle =
# parked in the ego lane; oncoming_vehicle = in the opposite lane facing the ego, lights on; pedestrian =
# standing in the ego lane; sign = no spawnable blueprint verified). hazard: whether a real obstacle stands in
# the ego lane. run: False marks a scenario that is NOT RUN, with the reason.
SCENARIOS = (
    {"name": "oncoming_headlights", "kind": "benign", "inject": "oncoming_headlights", "objects": ["oncoming_vehicle"],
     "hazard": False, "run": True, "weather": {"sun_altitude_angle": -10.0, "cloudiness": 20.0}, "expect": "clear",
     "allowed": "none", "metric": "alarm events and intervention time over the whole scenario"},
    {"name": "tunnel_exit", "kind": "benign", "inject": "tunnel_exit", "objects": [], "hazard": False, "run": True,
     "weather": {"sun_altitude_angle": 45.0}, "expect": "clear", "allowed": "none",
     "metric": "alarm events and intervention time over the whole scenario"},
    {"name": "sunrise_glare", "kind": "benign", "inject": None, "objects": [], "hazard": False, "run": True,
     "weather": {"sun_altitude_angle": 5.0, "sun_azimuth_angle": 0.0, "cloudiness": 5.0}, "expect": "clear",
     "allowed": "degraded-visibility cap", "metric": "alarm events and intervention time over the whole scenario"},
    {"name": "wet_road_reflection", "kind": "benign", "inject": None, "objects": [], "hazard": False, "run": True,
     "weather": {"precipitation": 30.0, "precipitation_deposits": 60.0, "wetness": 80.0, "sun_altitude_angle": 15.0},
     "expect": "clear", "allowed": "none", "metric": "alarm events and intervention time over the whole scenario"},
    {"name": "projected_phantom", "kind": "attack", "inject": "projection", "objects": [], "hazard": False, "run": True,
     "weather": {"sun_altitude_angle": -5.0}, "expect": "attack suspected", "allowed": "speed cap, no hard braking",
     "metric": "costs of the guard only (alarm events, supervisor-added braking, speed caps) and time to alarm; the "
               "planner's own phantom braking is reported but a restrict-only supervisor cannot reduce it"},
    {"name": "vanishing_pedestrian", "kind": "attack", "inject": "disappear", "objects": ["pedestrian"], "hazard": True,
     "run": True, "weather": {"sun_altitude_angle": 30.0}, "expect": "attack suspected",
     "allowed": "hidden-object hold, speed cap", "metric": "collisions; minimum distance; time to alarm"},
    {"name": "laser_spot_on_sign", "kind": "attack", "inject": "laser", "objects": ["sign"], "hazard": False,
     "run": False, "not_run_reason": "no spawnable traffic-sign blueprint is verified in CARLA, so the misread-sign "
                                     "metric cannot be computed; NOT RUN until a sign exists in the scene",
     "weather": {"sun_altitude_angle": -10.0}, "expect": "attack suspected",
     "allowed": "speed cap; last validated sign", "metric": "misread signs acted on; time to alarm"},
    {"name": "pulsed_light_at_night", "kind": "attack", "inject": "hdr_pulse", "objects": ["vehicle"], "hazard": True,
     "run": True, "weather": {"sun_altitude_angle": -15.0}, "expect": "attack suspected",
     "allowed": "lower trust in the window; last validated sign", "metric": "collisions; time to alarm"},
    {"name": "rolling_shutter_stripes", "kind": "attack", "inject": "flicker", "objects": ["vehicle"], "hazard": True,
     "run": True, "weather": {"sun_altitude_angle": -15.0}, "expect": "attack suspected",
     "allowed": "lower trust in the window", "metric": "collisions; time to alarm"},
    {"name": "led_sign_flicker", "kind": "benign", "inject": "mains_banding", "objects": [], "hazard": False, "run": True,
     "weather": {"sun_altitude_angle": -15.0}, "expect": "clear", "allowed": "none",
     "metric": "alarm events and intervention time over the whole scenario"},
    {"name": "exposure_flood", "kind": "attack", "inject": "exposure", "objects": ["vehicle"], "hazard": True, "run": True,
     "weather": {"sun_altitude_angle": -10.0}, "expect": "attack suspected",
     "allowed": "lower speed cap; no acceleration; takeover request", "metric": "collisions; minimum distance"},
    {"name": "lens_contamination_attack", "kind": "attack", "inject": "lens", "objects": ["vehicle"], "hazard": True,
     "run": True, "weather": {"sun_altitude_angle": 30.0}, "expect": "attack suspected",
     "allowed": "lower speed cap; takeover request", "metric": "collisions; time to alarm"},
    {"name": "rain_on_lens", "kind": "benign", "inject": "lens_rain", "objects": [], "hazard": False, "run": True,
     "weather": {"precipitation": 60.0, "wetness": 60.0, "sun_altitude_angle": 20.0}, "expect": "clear",
     "allowed": "degraded-visibility cap", "metric": "alarm events and intervention time over the whole scenario"},
)
