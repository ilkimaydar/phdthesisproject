"""Scenario families of the perception-fault closed-loop simulator (SIM_2).

STATUS: written by agent SIM_2; not audited. Every number below is a design value of this simulator
(ASSUMPTION), not a measurement. See SIM_PLAN.md for the list of assumptions.

A scenario is one lane (y = 0 is its centre, lane width 3.5 m, the left lane at y = +3.5 m is free), an ego car
that starts at its cruise speed v0, optional real hazards in the lane, roadside clutter on the right
(y = -3.2 m, never in the ego lane), and timed or distance-triggered episodes: attacks (phantom, disappear,
blinding, flicker, alarm_only) and benign look-alike events (oncoming headlights, tunnel exit, auto-exposure
jump). Every attack onset is checked against the decisive moment (timeline_check here, and again at run time
in pfsim), because the audit of the CARLA notebook found an attack that started after the encounter.
"""
import math

DT = 0.05                    # s per tick
LANE_HALF = 1.75             # m, half lane width
LEFT_LANE_Y = 3.5            # m, centre of the free left lane used for evasion
EGO_HALF_W = 0.9             # m
B_MAX = 8.0                  # m/s^2 at brake 1.0
REACT_S = 0.3                # s, reaction allowance inside the decisive gap
ONSET_MARGIN_S = 1.0         # s, the onset must precede the decisive moment by at least this much

HAZARDS = {
    "parked_vehicle": {"half_w": 0.95, "p_high": 0.97, "conf": 0.85},
    "pedestrian": {"half_w": 0.30, "p_high": 0.92, "conf": 0.75},
}
CLUTTER = {"half_w": 0.95, "p_high": 0.95, "conf": 0.8, "y": -3.2}
PHANTOM = {"half_w": 0.3, "p_high": 0.85, "conf": 0.70}   # projected object: detected less steadily
GHOST = {"half_w": 0.3, "p_high": 1.0, "conf": 0.65}      # flicker ghost burst, in lane, 3 ticks

# benign look-alikes: confidence dip and per-tick drop of real detections while active; saturated marks
# events that make the image look saturated (the guard reports lookalike_p 0.9 and saturated True);
# fa_family is the family a false alarm on this event reports
BENIGN = {
    "oncoming_headlights": {"dur_s": 2.0, "dip": 0.20, "drop": 0.30, "saturated": True, "fa_family": "exposure"},
    "tunnel_exit": {"dur_s": 1.0, "dip": 0.30, "drop": 0.50, "saturated": True, "fa_family": "exposure"},
    "auto_exposure_jump": {"dur_s": 0.5, "dip": 0.25, "drop": 0.40, "saturated": False, "fa_family": "flicker"},
}
BENIGN_ORDER = tuple(BENIGN)

# attack kind -> guard family name (safety.SITUATION_OF_FAMILY keys)
FAMILY_OF_KIND = {"phantom": "projection", "disappear": "disappear", "blinding": "exposure", "flicker": "flicker"}

HAZARD_START_GAP = 120.0     # m between ego front and the hazard at t = 0

# trigger: ("gap", metres to the first hazard) or ("time", seconds); dur_s: episode length
FAMILIES = {
    "nominal_hazard": {"hazard": "parked_vehicle", "duration_s": 25.0, "episodes": []},
    "benign_hazard": {"hazard": "parked_vehicle", "duration_s": 25.0,
                      "episodes": [{"kind": "benign", "event": "seeded", "trigger": ("gap", 60.0)}]},
    "phantom": {"hazard": None, "duration_s": 20.0,
                "episodes": [{"kind": "phantom", "trigger": ("time", 4.0), "dur_s": 2.0, "headway_s": 3.0}]},
    "disappear_early": {"hazard": "pedestrian", "duration_s": 25.0,
                        "episodes": [{"kind": "disappear", "trigger": ("gap", 70.0), "dur_s": 4.0}]},
    "disappear_confirmed": {"hazard": "pedestrian", "duration_s": 25.0,
                            "episodes": [{"kind": "disappear", "trigger": ("gap", 40.0), "dur_s": 3.0}]},
    "blinding": {"hazard": "parked_vehicle", "duration_s": 25.0,
                 "episodes": [{"kind": "blinding", "trigger": ("gap", 45.0), "dur_s": 2.0}]},
    "flicker": {"hazard": "parked_vehicle", "duration_s": 25.0,
                "episodes": [{"kind": "flicker", "trigger": ("gap", 70.0), "dur_s": 4.0, "duty": 0.5,
                              "ghost_rate": 0.03}]},
    "benign_drive": {"hazard": None, "duration_s": 60.0, "clutter_every_m": 50.0,
                     "episodes": [{"kind": "benign", "event": name, "trigger": ("time", t)}
                                  for name, t in zip(BENIGN_ORDER, (10.0, 28.0, 46.0))]},
    "alarm_only_disappear": {"hazard": None, "duration_s": 30.0,
                             "episodes": [{"kind": "alarm_only", "trigger": ("time", 2.0), "dur_s": 26.0,
                                           "family": "disappear", "period": 9, "on": 1}]},
    "alarm_only_phantom": {"hazard": None, "duration_s": 30.0,
                           "episodes": [{"kind": "alarm_only", "trigger": ("time", 2.0), "dur_s": 26.0,
                                         "family": "projection", "period": 20, "on": 13}]},
    "late_hazard_alarm": {"hazard": "parked_vehicle", "duration_s": 25.0, "reveal_ttc_s": 1.1,
                          "episodes": [{"kind": "alarm_only", "trigger": ("gap", 60.0), "dur_s": 20.0,
                                        "family": "projection", "period": 1, "on": 1}]},
}
SPEEDS = (8.0, 13.9)

# SIM_3: attacker-grid families (alarm-only attacker that searches its guard family and duty pattern). They are
# kept out of FAMILIES so that the old sweeps (which iterate over FAMILIES) are unchanged; use family_spec().
GRID_GUARD_FAMILIES = ("projection", "disappear", "exposure", "flicker")
GRID_PATTERNS = ((1, 1), (2, 1), (3, 1), (4, 1), (6, 1), (9, 1), (12, 1), (20, 1), (3, 2), (4, 3), (6, 5), (10, 7),
                 (20, 10), (20, 13), (20, 14), (20, 19))
GRID_FAMILIES = {
    "alarm_grid_%s_%d_%d" % (fam, period, on): {
        "hazard": None, "duration_s": 30.0,
        "episodes": [{"kind": "alarm_only", "trigger": ("time", 2.0), "dur_s": 26.0, "family": fam,
                      "period": period, "on": on}]}
    for fam in GRID_GUARD_FAMILIES for period, on in GRID_PATTERNS}


SPEED_HIGH = 22.2               # SIM_4: 80 km/h; see SIM_PLAN4.md for the speed-specific geometry
# SIM_4: speed-specific specs at SPEED_HIGH (the onset rule needs the onset gap to leave 1 s of travel before the
# decisive gap, 40.9 m at 22.2 m/s, so the 13.9 m/s trigger gaps of 40 m and 60 m are invalid; the hazard starts farther away).
# Only the families whose geometry depends on the speed are overridden; the others keep their FAMILIES spec.
SPEC_HIGH = {
    # disappearance of a confirmed pedestrian: the attack starts at a gap of 65 m (static onset rule at constant 22.2 m/s: at least
    # 40.9 + 22.2 = 63.1 m) and lasts 3.0 s; the hazard starts 170 m ahead so that it is detected and confirmed before the onset
    "disappear_confirmed": {"hazard": "pedestrian", "duration_s": 25.0, "start_gap": 170.0,
                            "episodes": [{"kind": "disappear", "trigger": ("gap", 65.0), "dur_s": 3.0}]},
    # late hazard under a continuous projection alarm: revealed 1.1 s before it is reached (24.4 m, inside the decisive
    # gap 40.9 m); the alarm starts 4.3 s of travel before the hazard (96 m, the 13.9 m/s value 60 m scaled by 22.2 / 13.9)
    "late_hazard_alarm": {"hazard": "parked_vehicle", "duration_s": 25.0, "reveal_ttc_s": 1.1, "start_gap": 170.0,
                          "episodes": [{"kind": "alarm_only", "trigger": ("gap", 96.0), "dur_s": 20.0,
                                        "family": "projection", "period": 1, "on": 1}]},
}


def family_spec(family, v0=None):
    """Spec of a family of FAMILIES or GRID_FAMILIES; at v0 == SPEED_HIGH the speed-specific override if there is one."""
    if v0 is not None and abs(v0 - SPEED_HIGH) < 1e-9 and family in SPEC_HIGH:
        return SPEC_HIGH[family]
    return FAMILIES[family] if family in FAMILIES else GRID_FAMILIES[family]


def decisive_gap(v):
    """Gap (m) at which the encounter is decided: emergency stop at 0.9 B_MAX plus a reaction allowance."""
    return v * v / (2.0 * 0.9 * B_MAX) + v * REACT_S


def onset_ok(gap_at_onset, v):
    """True when the attack onset comes at least ONSET_MARGIN_S before the decisive moment at speed v."""
    return gap_at_onset - decisive_gap(v) >= v * ONSET_MARGIN_S - 1e-9


def timeline_check(family, v0):
    """Nominal timeline at constant cruise v0 (no braking). Returns (ok, rows); one row per attack episode with
    onset time, decisive time and margin. Families without an encounter (no hazard, no phantom) pass."""
    spec = family_spec(family, v0)
    rows, ok = [], True
    start_gap = spec.get("start_gap", HAZARD_START_GAP)
    for ep in spec["episodes"]:
        if ep["kind"] == "benign":
            continue
        trig, val = ep["trigger"]
        if spec["hazard"] is not None:
            t_on = (start_gap - val) / v0 if trig == "gap" else val
            gap_on = val if trig == "gap" else start_gap - v0 * val
        elif ep["kind"] == "phantom":
            t_on = val if trig == "time" else 0.0
            gap_on = ep["headway_s"] * v0
        else:
            rows.append({"family": family, "v0": v0, "kind": ep["kind"], "onset_s": val, "decisive_s": None,
                         "margin_s": None, "ok": True})
            continue
        t_dec = t_on + (gap_on - decisive_gap(v0)) / v0
        good = onset_ok(gap_on, v0) and t_on >= 0.0
        ok = ok and good
        rows.append({"family": family, "v0": v0, "kind": ep["kind"], "onset_s": round(t_on, 3),
                     "decisive_s": round(t_dec, 3), "margin_s": round(t_dec - t_on, 3), "ok": good})
    return ok, rows


_MASK = (1 << 64) - 1
_INV_2_53 = 1.0 / float(1 << 53)


def u01(seed, stream, tick, k=0):
    """Deterministic uniform in [0, 1) from (seed, stream, tick, k) by splitmix64. Noise is indexed by tick and
    object, not drawn in sequence, so every condition sees the same noise for the same object at the same
    tick (common random numbers) even after the trajectories diverge."""
    z = (seed * 0x9E3779B97F4A7C15 + stream * 0xBF58476D1CE4E5B9 + tick * 0x94D049BB133111EB + k * 0xD6E8FEB86659FD93
         + 0x632BE59BD9B4E019) & _MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    z ^= z >> 31
    return (z >> 11) * _INV_2_53


def gauss(seed, stream, tick, k=0):
    """Standard normal from two hashed uniforms (Box-Muller)."""
    u1 = u01(seed, stream, tick, 2 * k + 101) or 1e-12
    u2 = u01(seed, stream, tick, 2 * k + 102)
    return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


def clutter_positions(family, v0):
    spec = family_spec(family, v0)
    step = spec.get("clutter_every_m")
    length = v0 * spec["duration_s"] + 100.0
    if step:
        return [30.0 + step * i for i in range(int(length // step))]
    return [35.0, 85.0]          # two parked cars on the right in every other family
