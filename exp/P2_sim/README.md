# exp/P2_sim - perception-fault closed-loop simulator (SIM_2)

A closed-loop simulator at the perception level (no rendering): pure Python, CPU only, deterministic. It serves the owner items N22 (guard feeding the planner) and N23 (supervisor settings). It drives the REAL restrict-only supervisor `exp/P2_model/safety.py` (imported read-only; pfsim.py also finds it in ../04_Models of the mirror) with a placeholder guard. Written by agent SIM_2. Revised after the audit of 2026-11-28 and again after a second audit of 2026-12-10 (hold switch `Limits.hold_enabled`, re-run of the switch-off block, corrected claims); not audited after the second revision. Results are SIMULATED results under the assumptions of SIM_PLAN.md, never vehicle results. Versions before the audit: SUPERSEDED_*.pre_audit_20261128.

| File | What it is |
|---|---|
| scenarios.py | scenario families, constants, onset timeline check, hashed noise |
| guard_model.py | guard stand-in with configurable quality (placeholders, ASSUMPTION) |
| planner.py | perception-driven planner (k of m confirmation, track drop after g ticks, braking, optional evasion); the three D arms (lenient, strict, alarm-scoped); tracker-based re-detection signal |
| pfsim.py | one closed-loop run under condition A, B, C, D, D_strict or D_scoped; metrics; supervisor counters |
| sweep.py | restartable `--quick` and `--full` sweeps; Wilson, bootstrap and paired intervals; CSV and Markdown tables |
| selfcheck.py | 12 checks (determinism, physics, onset, invariants, A equals B, hand case, resume, interval widths, no-evasion, mirror import, hold switch) |
| claims_check.py | recomputes 27 selected claims of SIM_RESULTS.md from the CSVs (typed expected values; a subset of the numbers) |
| switchoff_report.py | tables of the switch-off re-run (results/s2_switchoff) |
| build_sim_notebook.py | builds and checks P2_sim_01_supervisor_sweep.ipynb |
| P2_sim_01_supervisor_sweep.ipynb | Colab notebook (NOT RUN in Colab) |
| SIM_PLAN.md | question, model, every assumption, metrics, sweeps, limits |
| SIM_RESULTS.md | results from the local runs |
| results/ | s2_switchoff/ (44-cell re-run with the real hold switch, 200 seeds per cell); sweep_quick.csv and sweep_full.csv (one row per family, speed, condition and setting, with the seed count and, for paired blocks, per-seed values), *_meta.csv, *_tables.md, timeline.csv; SUPERSEDED_* older runs |

Run from the project folder (Python 3.10 or later, standard library):
```
python -B exp/P2_sim/selfcheck.py
python -B exp/P2_sim/sweep.py --quick --fresh
python -B exp/P2_sim/sweep.py --full --fresh      (about 75 minutes on the laptop with 16 workers)
python -B exp/P2_sim/sweep.py --full --resume     (after an interruption)
python -B exp/P2_sim/claims_check.py
python -B exp/P2_sim/build_sim_notebook.py
```
Sharing: the project folder is link-shared. The files here hold no personal data and no third-party data.
