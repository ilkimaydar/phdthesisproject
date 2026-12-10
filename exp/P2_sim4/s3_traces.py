"""Block s3_traces (SIM_3, SIM_PLAN3.md addendum 1; not audited): time series for a figure.

1. speed_vs_time.csv: mean speed in 1 s bins (0..29 s) under the two fixed alarm-only attackers at 13.9 m/s for A, C, O,
   S (slow_factor 0.6), 100 seeds per cell, with n per bin; example_traces.csv: seed index 1 of each cell.
2. speed_vs_gap.csv: disappear_confirmed at 13.9 m/s for A, C, S 0.6: mean speed against the gap to the hazard, 5 m bins
   from 120 m to 0.
SIMULATED; guard = PLACEHOLDER. Run: python -B exp/P2_sim3/s3_traces.py (writes results/s3_traces/)
"""
import csv
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import pfsim  # noqa: E402
import scenarios as S  # noqa: E402
import sweep  # noqa: E402

OUT = os.path.join(HERE, "results", "s3_traces")
V0 = 13.9
N = 100
TICKS_PER_S = int(round(1.0 / S.DT))
TIME_CELLS = [(f, c) for f in ("alarm_only_disappear", "alarm_only_phantom") for c in ("A", "C", "O", "S")]
GAP_CELLS = [("disappear_confirmed", c) for c in ("A", "C", "S")]


def one(args):
    """Per-run series of one cell: speed per tick and position per tick for each seed index."""
    family, cond = args
    out = []
    for i in range(N):
        m = pfsim.run(family, V0, sweep.run_seed(family, V0, i), cond, trace=True, slow_factor=0.6)
        out.append([(t[0], t[1], t[3], t[7], t[8]) for t in m["trace"]])
    return family, cond, out


def mean(xs):
    return sum(xs) / len(xs)


def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=os.cpu_count() or 1) as ex:
        res = list(ex.map(one, TIME_CELLS + GAP_CELLS))
    series = {(f, c): r for f, c, r in res}
    rows, ex_rows = [], []
    for f, c in TIME_CELLS:
        runs = series[(f, c)]
        for k in range(30):
            vals = []
            for tr in runs:
                seg = [t[2] for t in tr if k * TICKS_PER_S <= t[0] < (k + 1) * TICKS_PER_S]
                if seg:
                    vals.append(mean(seg))
            rows.append({"family": f, "v0": V0, "condition": "S0.6" if c == "S" else c, "t_s": k,
                         "mean_speed": round(mean(vals), 4) if vals else None, "n": len(vals)})
        seed1 = sweep.run_seed(f, V0, 1)
        for t in runs[1]:
            ex_rows.append({"family": f, "v0": V0, "condition": "S0.6" if c == "S" else c, "seed": seed1, "tick": t[0],
                            "t_s": round(t[0] * S.DT, 2), "x": round(t[1], 3), "v": round(t[2], 4),
                            "applied_throttle": round(t[3], 4), "applied_brake": round(t[4], 4)})
    with open(os.path.join(OUT, "speed_vs_time.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["family", "v0", "condition", "t_s", "mean_speed", "n"])
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(OUT, "example_traces.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(ex_rows[0].keys()))
        w.writeheader()
        w.writerows(ex_rows)
    g_rows = []
    for f, c in GAP_CELLS:
        runs = series[(f, c)]
        for j in range(24):
            hi, lo = S.HAZARD_START_GAP - 5 * j, S.HAZARD_START_GAP - 5 * (j + 1)
            vals = []
            for tr in runs:
                seg = [t[2] for t in tr if lo < S.HAZARD_START_GAP - t[1] <= hi]
                if seg:
                    vals.append(mean(seg))
            g_rows.append({"family": f, "v0": V0, "condition": "S0.6" if c == "S" else c, "gap_from_m": hi, "gap_to_m": lo,
                           "mean_speed": round(mean(vals), 4) if vals else None, "n": len(vals)})
    with open(os.path.join(OUT, "speed_vs_gap.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["family", "v0", "condition", "gap_from_m", "gap_to_m", "mean_speed", "n"])
        w.writeheader()
        w.writerows(g_rows)
    print("s3_traces: %d time rows, %d example rows, %d gap rows, %.1f s" % (len(rows), len(ex_rows), len(g_rows), time.perf_counter() - t0))


if __name__ == "__main__":
    main()
