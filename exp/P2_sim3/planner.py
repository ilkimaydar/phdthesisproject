"""Perception-driven longitudinal and lateral planner of the simulator (SIM_2).

STATUS: written by agent SIM_2; revised after the audit notes/P2_AUDIT_S1_2026-11-28.md (H1, D1); not audited after
the revision. All parameters are design values (ASSUMPTION).

Detections arrive as (object id, measured range, measured lateral position, confidence). The tracker associates
by object id (perfect association, ASSUMPTION). A detection counts when its confidence is at least conf_min and
the object lies in the ego lane (measured lateral position) within r_conf. A track is CONFIRMED when at least k of
its last m ticks counted; a confirmed track whose detections stop for more than g ticks is DROPPED (the realistic
failure a disappearance attack exploits). Between detections the range is dead-reckoned with the ego speed.
Control: brake for the nearest confirmed in-lane track when the deceleration needed to stop margin_m short of it
reaches brake_start (comfort braking that tracks the needed deceleration; it becomes emergency braking when the
need exceeds comfort); when stopping is impossible (need above 0.95 B_MAX) brake fully and, if evade is on, steer
evasively (steer 0.8) into the free left lane. Otherwise track the cruise speed (equilibrium against drag: about
13.64 m/s for a 13.9 m/s target, 7.91 m/s for 8 m/s). Lane keeping stays inside the supervisor band (|steer| <= 0.3).

hint (condition D arms only, the N22 experiment, OUTSIDE restrict-only):
- d_mode "lenient" (condition D): a suspected phantom makes tracks younger than young_ticks need k_susp of m_susp;
  this re-evaluation can also un-confirm a young track that was already confirmed;
- d_mode "strict" (condition D_strict): the same rule with k_susp 16 of m_susp 20 and young_ticks 40;
- d_mode "scoped" (condition D_scoped; the auditor's alarm-scoped design, constants from its variants.py): phantom
  suspicion is debounced (the window stays open while a phantom hint came within the last scoped_debounce ticks);
  tracks first seen from scoped_pre ticks before the window opened are SUSPECT and are not confirmed while the
  window is open (a suspect track confirmed before the alarm is un-confirmed); other tracks use the normal rule;
- d_mode "scoped" with override_factor set (condition D_override, SIM_3): inside the scoped window a suspect track is
  not refused and not un-confirmed once its dead-reckoned range is at most override_factor x S.decisive_gap(v)
  (emergency override); beyond that range it is refused as in D_scoped; override_factor None = D_scoped exactly;
- in every D arm a suspected disappearance (or an active supervisor hold) keeps confirmed tracks alive up to
  hold_ticks after their last detection instead of g.
"""
from collections import deque
from dataclasses import dataclass

import scenarios as S

D_MODES = ("lenient", "strict", "scoped")


@dataclass
class PlannerConfig:
    k: int = 3
    m: int = 5
    g: int = 10                  # ticks without detection before a confirmed track is dropped (0.5 s)
    r_conf: float = 50.0         # m, confirmation range
    conf_min: float = 0.5
    margin_m: float = 4.0        # stop this far before the object
    brake_start: float = 1.5     # m/s^2 needed deceleration at which braking starts
    evade: bool = True
    evade_steer: float = 0.8
    d_mode: str = "lenient"      # condition D arm (set by pfsim from the condition name)
    k_susp: int = 8              # lenient and strict arms
    m_susp: int = 10
    young_ticks: int = 20
    scoped_debounce: int = 6     # scoped arm (auditor variants.py)
    scoped_pre: int = 10
    override_factor: float = None  # SIM_3: emergency override of the scoped arm (None = off); see step()


class Planner:
    def __init__(self, v0, cfg=None):
        self.v0 = v0
        self.cfg = cfg or PlannerConfig()
        self.tracks = {}
        self.evading = False
        self.lane_y = 0.0
        self.last_ph = -10 ** 9
        self.win_start = None

    def step(self, tick, dets, v, y, hint=None, hold_ticks=100):
        cfg = self.cfg
        n = max(cfg.m, cfg.m_susp)
        seen = set()
        for oid, r, yd, conf in dets:
            if conf < cfg.conf_min:
                continue
            counts = 0.0 < r <= cfg.r_conf and abs(yd - y) < S.LANE_HALF
            tr = self.tracks.get(oid)
            if tr is None:
                tr = self.tracks[oid] = {"hist": deque(maxlen=n), "confirmed": False, "first": tick,
                                         "last": tick, "r": r, "y": yd}
            tr["hist"].append(1 if counts else 0)
            tr["last"], tr["r"], tr["y"] = tick, r, yd
            seen.add(oid)
        phantom_hint = hint == "phantom"
        scoped = cfg.d_mode == "scoped"
        if scoped and phantom_hint:
            if self.win_start is None or tick - self.last_ph > cfg.scoped_debounce:
                self.win_start = tick
            self.last_ph = tick
        window = scoped and self.win_start is not None and tick - self.last_ph <= cfg.scoped_debounce
        g = hold_ticks if hint == "disappear" else cfg.g
        for oid in list(self.tracks):
            tr = self.tracks[oid]
            if oid not in seen:
                tr["hist"].append(0)
                tr["r"] -= v * S.DT
            hist = list(tr["hist"])
            if scoped:
                if window and tr["first"] >= self.win_start - cfg.scoped_pre:
                    # SIM_3 override: a suspect track whose dead-reckoned range is within override_factor x the
                    # decisive gap follows the normal k-of-m rule (it is neither refused nor un-confirmed)
                    if cfg.override_factor is not None and tr["r"] <= cfg.override_factor * S.decisive_gap(v):
                        if not tr["confirmed"]:
                            tr["confirmed"] = sum(hist[-cfg.m:]) >= cfg.k
                    else:
                        tr["confirmed"] = False
                elif not tr["confirmed"]:
                    tr["confirmed"] = sum(hist[-cfg.m:]) >= cfg.k
            elif phantom_hint and tick - tr["first"] < cfg.young_ticks:
                tr["confirmed"] = sum(hist[-cfg.m_susp:]) >= cfg.k_susp
            elif not tr["confirmed"]:
                tr["confirmed"] = sum(hist[-cfg.m:]) >= cfg.k
            if tick - tr["last"] > (g if tr["confirmed"] else cfg.m) or tr["r"] < -10.0:
                del self.tracks[oid]
        target = None
        for tr in self.tracks.values():
            if tr["confirmed"] and tr["r"] > -1.0 and abs(tr["y"] - y) < S.LANE_HALF:
                if target is None or tr["r"] < target["r"]:
                    target = tr
        throttle, brake = max(0.0, min(1.0, 0.6 * (self.v0 - v))), 0.0
        evasive_now = False
        if target is not None:
            r_eff = target["r"] - cfg.margin_m
            need = v * v / (2.0 * max(r_eff, 0.1)) if v > 0.0 else 0.0
            if r_eff <= 0.5:
                throttle, brake = 0.0, (0.4 if v < 0.5 else 1.0)
            elif need >= 0.95 * S.B_MAX:
                throttle, brake = 0.0, 1.0
                evasive_now = cfg.evade and v > 3.0
            elif need >= cfg.brake_start:
                throttle, brake = 0.0, min(1.0, need / S.B_MAX)
        if evasive_now and not self.evading and self.lane_y == 0.0:
            self.evading = True
        if self.evading and y >= S.LEFT_LANE_Y - 0.3:
            self.evading, self.lane_y = False, S.LEFT_LANE_Y
        if self.evading:
            steer = cfg.evade_steer
        else:
            steer = max(-0.3, min(0.3, 0.4 * (self.lane_y - y)))
        return {"throttle": throttle, "brake": brake, "steer": steer}, target

    def vanished_ids(self, tick):
        """Ids of confirmed tracks that were not seen this tick (the candidates for 'the vanished object')."""
        return {oid for oid, tr in self.tracks.items() if tr["confirmed"] and tr["last"] < tick}

    def redetected(self, tick, y, ids, since):
        """The supervisor's re-detection input, from the tracker and not from the true object identity: True when,
        this tick, a counted detection (measured lateral position inside the ego lane, within r_conf) belongs to a
        track that had vanished when the hold started (ids) or to a track first seen after the hold started."""
        for oid, tr in self.tracks.items():
            if tr["last"] == tick and tr["hist"] and tr["hist"][-1] == 1 and abs(tr["y"] - y) < S.LANE_HALF:
                if oid in ids or tr["first"] > since:
                    return True
        return False
