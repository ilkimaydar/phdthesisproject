"""Abstract guard (stand-in for the LightGuard model, which is not trained yet).

STATUS: written by agent SIM_2; not audited. ASSUMPTION: every quality number here (TPR, FPR, latency,
background false-alarm rate, dropout, family confusion, miscalibration) is a PLACEHOLDER. The real values come
from the Colab notebooks of exp/P2_model after the owner runs them. Every result table built on this model
must say so.

The guard sees the TRUE scenario state (which attack or benign event is active) and turns it into the
decision a real guard would output, with configurable quality:
- attack episode: detected with probability tpr[family] (drawn once per episode); a detected episode raises
  decision 0 from onset + latency_ticks until off_ticks after its end, with a per-tick dropout to decision 1;
  the reported family is wrong with probability misfamily;
- undetected blinding: decision 2 (insufficient evidence: the frame holds no usable content);
  a miscalibrated guard reports 1 (clear) instead and confuses families more often;
- benign look-alike event: a false alarm with probability fpr (per event); saturating events (headlights,
  tunnel exit) report lookalike_p 0.9 and saturated True, which safety.Supervisor maps to degraded_visibility
  (the miscalibrated guard reports lookalike_p 0.5, i.e. it is overconfident that the frame is fine);
- background false alarms: a Poisson process with bg_per_hour events per hour, bg_ticks long each;
- alarm_only attacker: the attacker forces decision 0 with its chosen family on its duty pattern (ASSUMPTION:
  the attacker succeeds on every tick it chooses; it has no effect on perception).
All randomness is hashed from (seed, episode or tick), so conditions B, C and D see the same guard draws.
"""
from dataclasses import dataclass, field

import scenarios as S
from safety import GuardOutput

FAMILIES = ("projection", "disappear", "exposure", "flicker")


@dataclass
class GuardConfig:
    tpr: float = 0.8                 # per-episode detection probability (all families unless tpr_by_family)
    tpr_by_family: dict = field(default_factory=dict)
    fpr: float = 0.05                # false-alarm probability per benign look-alike event
    latency_ticks: int = 4           # 0.2 s from onset to the first alarm tick
    off_ticks: int = 2               # alarm tail after the episode ends
    dropout: float = 0.05            # per-tick chance that a detected episode shows decision 1
    misfamily: float = 0.10          # chance that an alarm reports a wrong family
    bg_per_hour: float = 2.0         # background false-alarm events per hour of driving
    bg_ticks: int = 10               # length of a background false alarm
    miscal: bool = False             # overconfident guard (see module text)


def _cue(family):
    return "exposure" if family == "exposure" else "temporal"


class GuardModel:
    def __init__(self, cfg, seed, n_ticks):
        self.cfg = cfg
        self.seed = seed
        p_tick = cfg.bg_per_hour * S.DT / 3600.0
        self.bg = [False] * (n_ticks + 1)
        self.bg_family = [""] * (n_ticks + 1)
        for t in range(n_ticks + 1):
            if p_tick > 0.0 and S.u01(seed, 7001, t) < p_tick:
                fam = FAMILIES[int(S.u01(seed, 7002, t) * len(FAMILIES))]
                for j in range(t, min(n_ticks + 1, t + cfg.bg_ticks)):
                    self.bg[j], self.bg_family[j] = True, fam
        self.misfamily = min(1.0, cfg.misfamily * (3.0 if cfg.miscal else 1.0))

    def _family(self, true_family, eid):
        if S.u01(self.seed, 7100 + eid, 0, 1) < self.misfamily:
            others = [f for f in FAMILIES if f != true_family]
            return others[int(S.u01(self.seed, 7100 + eid, 0, 2) * len(others))]
        return true_family

    def detected(self, eid, family):
        tpr = self.cfg.tpr_by_family.get(family, self.cfg.tpr)
        return S.u01(self.seed, 7100 + eid, 0, 0) < tpr

    def output(self, tick, episodes):
        """episodes: list of dicts with eid, kind, family, onset, end (tick or None while running), event
        (benign name) and pattern (alarm_only). Returns a safety.GuardOutput."""
        cfg = self.cfg
        alarm, insufficient, lookalike, saturated = None, False, 0.0, False
        for ep in episodes:
            onset, end = ep["onset"], ep["end"]
            if onset is None or tick < onset:
                continue
            active = end is None or tick < end
            kind = ep["kind"]
            if kind == "alarm_only":
                if active and (tick - onset) % ep["period"] < ep["on"]:
                    alarm = ep["family"]
                continue
            if kind == "benign":
                spec = S.BENIGN[ep["event"]]
                if active and spec["saturated"]:
                    lookalike, saturated = (0.5 if cfg.miscal else 0.9), True
                fa = S.u01(self.seed, 7100 + ep["eid"], 0, 0) < cfg.fpr
                if fa and onset + cfg.latency_ticks <= tick and (active or tick < end + cfg.off_ticks):
                    if S.u01(self.seed, 7200, tick) >= cfg.dropout:
                        alarm = alarm or self._family(spec["fa_family"], ep["eid"])
                continue
            fam = S.FAMILY_OF_KIND[kind]
            if not self.detected(ep["eid"], fam):
                if kind == "blinding" and active and not cfg.miscal:
                    insufficient = True
                continue
            if onset + cfg.latency_ticks <= tick and (active or tick < end + cfg.off_ticks):
                if S.u01(self.seed, 7200, tick) >= cfg.dropout:
                    alarm = alarm or self._family(fam, ep["eid"])
        if alarm is None and self.bg[min(tick, len(self.bg) - 1)]:
            alarm = self.bg_family[min(tick, len(self.bg) - 1)]
        if alarm is not None:
            return GuardOutput(decision=0, family=alarm, cue=_cue(alarm), p=0.9, lookalike_p=lookalike,
                               saturated=saturated)
        if insufficient:
            return GuardOutput(decision=2, lookalike_p=lookalike, saturated=saturated)
        return GuardOutput(decision=1, lookalike_p=lookalike, saturated=saturated)
