"""Builder of P2_sim_01_supervisor_sweep.ipynb (SIM_2). Run: python -B exp/P2_sim/build_sim_notebook.py [--check]

Writes the notebook next to this file, then parses (ast) and compiles every code cell; --check only checks the
existing notebook. Standard library only. The notebook carries a NOT RUN banner until someone runs it.
Revised after the audit notes/P2_AUDIT_S1_2026-11-28.md (M5, L10, D6): run times from measured CPU seconds,
workers = os.cpu_count(), no bytecode written into Drive, no search over the whole Drive, restartable sweep.
"""
import ast
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(HERE, "P2_sim_01_supervisor_sweep.ipynb")

# Measured on the owner's laptop (sum of per-cell CPU seconds in results/sweep_<mode>_meta.csv, 16 worker processes
# on 10 cores, so per-process seconds include contention); one worker on a Colab CPU may differ.
QUICK_CPU_S = 3625
FULL_CPU_S = 71632

CELLS = [
    ("markdown", """# P2_sim_01 - perception-fault closed-loop simulator: supervisor sweeps (N22, N23)

**STATUS: NOT RUN in Colab** (no run log exists for this notebook). The same code was run locally by agent SIM_2 on
the owner's laptop; those outputs are in `exp/P2_sim/results` and `SIM_RESULTS.md`. Not audited after the revision of
2026-11-28 (audit notes/P2_AUDIT_S1_2026-11-28.md).

What it does: runs the self-check of the pure-Python simulator (`exp/P2_sim`), then the `--quick` sweep (20 seeds per
cell, 654 cells) or the `--full` sweep (200 seeds per cell, 1,472 cells), shows the tables and plots one closed-loop
trace. No download, no dataset, no GPU: standard library plus matplotlib for the plot.

How long (measured CPU seconds summed over cells on the laptop: quick about %(q)d s, full about %(f)d s):
at ONE worker the quick sweep takes about %(qm)d min and the full sweep about %(fh)d h. The sweep uses
WORKERS = os.cpu_count() processes; a standard Colab runtime has 2 cores, so use a high-CPU runtime for the full
sweep. The sweep is restartable: run the sweep cell again after a disconnect and it continues (--resume).
Self-check: about 40 s.

Where it writes: OUT_DIR on the Colab disk (`/content/p2_sim_results`); nothing is written to Drive unless
COPY_TO_DRIVE is True (the results are our own simulated numbers, no third-party data). Python bytecode is not written
(sys.dont_write_bytecode), so no __pycache__ appears in Drive.

All results are SIMULATED results under the assumptions of `exp/P2_sim/SIM_PLAN.md`; the guard is a placeholder
model whose quality numbers (TPR, FPR, latency, background alarms) are ASSUMPTIONS until the exp/P2_model notebooks
have run. They are never vehicle results. The planner cruises at about 13.64 m/s for a 13.9 m/s target and 7.91 m/s
for 8 m/s (equilibrium against drag)."""),
    ("code", """# Settings
import os
MODE = "quick"                  # "quick" or "full"
WORKERS = os.cpu_count()        # sweep processes (2 on a standard Colab runtime; use a high-CPU runtime for full)
OUT_DIR = "/content/p2_sim_results"
COPY_TO_DRIVE = False           # True copies the result files into exp/P2_sim/results_colab in the project folder
DRIVE_ROOT = "/content/drive/MyDrive/US/Documents/Projects/PhD_Thesis_Research_UDC_CS"
"""),
    ("code", """# Drive mount (Colab only) and project location: explicit paths, no search over the whole Drive
import sys
sys.dont_write_bytecode = True
try:
    from google.colab import drive
    drive.mount("/content/drive")
except ImportError:
    print("not in Colab")
CANDIDATES = [os.path.join(DRIVE_ROOT, "Opencode_PhD_Thesis_Research_UDC_CS", "exp", "P2_sim"),
              os.path.join(DRIVE_ROOT, "P2_Light_Optic_Attacks", "03_Simulation"),
              os.path.join(os.getcwd(), "exp", "P2_sim")]
SIM_DIR = next((p for p in CANDIDATES if os.path.isfile(os.path.join(p, "pfsim.py"))), None)
if SIM_DIR is None:
    raise SystemExit("pfsim.py not found in: " + "; ".join(CANDIDATES) + " (set DRIVE_ROOT)")
print("simulator folder:", SIM_DIR)
"""),
    ("code", """# Self-check: determinism, physics, onset before the decisive moment, supervisor invariants, A equals B, hand case,
# --resume, interval widths, no-evasion variant, mirror import
import subprocess, time
t0 = time.time()
res = subprocess.run([sys.executable, "-B", os.path.join(SIM_DIR, "selfcheck.py")], capture_output=True, text=True)
print(res.stdout[-5000:], res.stderr[-2000:])
print("selfcheck exit code", res.returncode, "in %.0f s" % (time.time() - t0))
assert res.returncode == 0, "selfcheck failed: do not use the sweep results"
"""),
    ("code", """# Sweep (restartable): writes sweep_<mode>.csv cell by cell, then sweep_<mode>_meta.csv, sweep_<mode>_tables.md,
# timeline.csv into OUT_DIR; run this cell again after a disconnect to continue
os.makedirs(OUT_DIR, exist_ok=True)
resume = os.path.isfile(os.path.join(OUT_DIR, "sweep_%s.csv" % MODE))
cmd = [sys.executable, "-B", os.path.join(SIM_DIR, "sweep.py"), "--" + MODE, "--out", OUT_DIR,
       "--workers", str(WORKERS), "--resume" if resume else "--fresh"]
t0 = time.time()
res = subprocess.run(cmd, capture_output=True, text=True)
print(res.stdout[-3000:], res.stderr[-3000:])
print("sweep exit code", res.returncode, "in %.0f s" % (time.time() - t0))
assert res.returncode == 0, "sweep failed (invariant violation, onset error or crash)"
"""),
    ("code", """# Tables
from IPython.display import Markdown, display
with open(os.path.join(OUT_DIR, "sweep_%s_tables.md" % MODE), encoding="utf-8") as fh:
    display(Markdown(fh.read()))
"""),
    ("code", """# One closed-loop trace in light mode: disappearance after confirmation at 13.9 m/s, conditions A and C
sys.path.insert(0, SIM_DIR)
import pfsim
import matplotlib.pyplot as plt
plt.style.use("default")
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
for cond, colour in (("A", "tab:red"), ("C", "tab:blue")):
    m = pfsim.run("disappear_confirmed", 13.9, 1, cond, trace=True)
    t = [r[0] * 0.05 for r in m["trace"]]
    ax[0].plot(t, [r[3] for r in m["trace"]], color=colour, label="%s (collision %d)" % (cond, m["collision"]))
    ax[1].plot(t, [120.0 - r[1] for r in m["trace"]], color=colour, label=cond)
ax[0].set_xlabel("time s"); ax[0].set_ylabel("speed m/s"); ax[0].legend()
ax[1].set_xlabel("time s"); ax[1].set_ylabel("gap to the pedestrian m"); ax[1].axhline(0.0, color="k", lw=0.8)
ax[1].legend()
fig.suptitle("Simulated (placeholder guard quality, ASSUMPTION); not a vehicle result")
plt.tight_layout(); plt.show()
"""),
    ("code", """# Optional copy of the result files into the project folder (own simulated numbers only)
import shutil
if COPY_TO_DRIVE:
    dst = os.path.join(os.path.dirname(os.path.dirname(SIM_DIR)), "exp", "P2_sim", "results_colab") \\
        if os.path.basename(SIM_DIR) == "03_Simulation" else os.path.join(SIM_DIR, "results_colab")
    os.makedirs(dst, exist_ok=True)
    for f in os.listdir(OUT_DIR):
        shutil.copy2(os.path.join(OUT_DIR, f), os.path.join(dst, f))
    print("copied", len(os.listdir(OUT_DIR)), "files to", dst)
else:
    print("COPY_TO_DRIVE is False: results stay in", OUT_DIR)
"""),
    ("markdown", """## Reading the results
- Condition A: no guard. B: guard and supervisor logged, not applied (trajectory identical to A, checked). C: the
  real restrict-only `safety.Supervisor`. D, D_strict, D_scoped: N22 experiment arms, OUTSIDE restrict-only (the guard
  feeds the planner's hazard confirmation: lenient, strict and alarm-scoped designs); they need the owner's approval
  before any use beyond this experiment.
- Guard quality is a placeholder (ASSUMPTION). Re-run with the measured TPR, FPR and latency from the exp/P2_model
  notebooks before drawing conclusions.
- Limits: point-mass physics; instantaneous lateral velocity and no friction circle between braking and swerving
  (evasion is optimistic; min gap is inflated by evasion, see table T4 without evasion); no real perception; one
  straight lane with a free left lane; perfect track association; static hazards; a guard model without range or
  geometry dependence whose alarm window follows the true episode. See SIM_PLAN.md and SIM_RESULTS.md."""),
]


def notebook():
    cells = []
    for kind, src in CELLS:
        if kind == "markdown" and "%(q)d" in src:
            src = src % {"q": QUICK_CPU_S, "f": FULL_CPU_S, "qm": round(QUICK_CPU_S / 60.0),
                         "fh": round(FULL_CPU_S / 3600.0)}
        lines = src.strip("\n").split("\n")
        source = [ln + "\n" for ln in lines[:-1]] + [lines[-1]]
        cell = {"cell_type": kind, "metadata": {}, "source": source}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
        cells.append(cell)
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                                        "name": "python3"},
                                         "language_info": {"name": "python"}, "colab": {"provenance": []}},
            "nbformat": 4, "nbformat_minor": 5}


def check(path):
    with open(path, encoding="utf-8") as fh:
        nb = json.load(fh)
    n_code = ok = 0
    problems = []
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "code":
            continue
        n_code += 1
        src = "".join(c["source"])
        try:
            ast.parse(src)
            compile(src, "cell%d" % i, "exec")
            ok += 1
        except SyntaxError as exc:
            problems.append("cell %d: %s" % (i, exc))
    text = "".join("".join(c["source"]) for c in nb["cells"])
    banner = "NOT RUN" in "".join(nb["cells"][0]["source"])
    no_glob = "glob" not in text
    bytecode_off = "sys.dont_write_bytecode = True" in text
    print("cells %d, code cells %d, parse and compile %d of %d, NOT RUN banner %s, no glob %s, bytecode off %s" % (
        len(nb["cells"]), n_code, ok, n_code, banner, no_glob, bytecode_off))
    for p in problems:
        print("PROBLEM", p)
    return not problems and banner and no_glob and bytecode_off


if __name__ == "__main__":
    if "--check" not in sys.argv:
        with open(NB, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(notebook(), fh, indent=1, ensure_ascii=True)
            fh.write("\n")
        print("wrote", NB)
    sys.exit(0 if check(NB) else 1)
