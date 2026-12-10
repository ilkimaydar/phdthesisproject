# Sweep tables (full)

Cells 1472; runs 287400; seeds per cell 200 (no-evasion block 100); CPU seconds 71632; invariant-violation ticks 0; onset errors 0; supervisor input-fault ticks 0, clamped ticks 0, flags 0 (totals over all runs).

SIMULATED results under the assumptions of SIM_PLAN.md. Guard quality is a PLACEHOLDER (ASSUMPTION: TPR 0.8 per episode, FPR 0.05 per benign event, latency 0.2 s, 2 background false alarms per hour). Rates: percent with Wilson 95 percent intervals (one decimal under 10 percent). Means: percentile bootstrap, or 'all equal'. Min gap is measured only while the ego overlaps the hazard laterally, so evasion inflates it: use T4.

## T1. Base settings by condition (A no guard; B guard logged; C restrict-only supervisor; D, D_strict, D_scoped: N22 arms outside restrict-only)

| family | v0 | cond | collision % | missed % | min gap m (overlap only) | phantom brake s | false brake s | restriction % | takeover % | MRM % | mean speed m/s | evasive % | steer delay s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.14 [6.08, 6.21] | 0.0 | - |
| nominal_hazard | 8.0 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.5 | 0.0 | 6.14 [6.08, 6.21] | 0.0 | - |
| nominal_hazard | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 0.0 | 0.5 | 0.0 | 6.14 [6.07, 6.21] | 0.0 | - |
| nominal_hazard | 8.0 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 0.0 | 0.5 | 0.0 | 6.14 [6.08, 6.20] | 0.0 | - |
| nominal_hazard | 8.0 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 0.0 | 0.5 | 0.0 | 6.14 [6.08, 6.20] | 0.0 | - |
| nominal_hazard | 8.0 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 0.0 | 0.5 | 0.0 | 6.14 [6.08, 6.21] | 0.0 | - |
| nominal_hazard | 13.9 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.19 [8.09, 8.29] | 0.0 | - |
| nominal_hazard | 13.9 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.5 | 0.0 | 8.19 [8.07, 8.30] | 0.0 | - |
| nominal_hazard | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.5 | 0.0 | 8.19 [8.08, 8.29] | 0.0 | - |
| nominal_hazard | 13.9 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.5 | 0.0 | 8.19 [8.08, 8.29] | 0.0 | - |
| nominal_hazard | 13.9 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.5 | 0.0 | 8.19 [8.07, 8.29] | 0.0 | - |
| nominal_hazard | 13.9 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.5 | 0.0 | 8.19 [8.07, 8.29] | 0.0 | - |
| benign_hazard | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.20 [6.14, 6.25] | 0.0 | - |
| benign_hazard | 8.0 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.5 | 5.0 | 3.5 | 6.20 [6.14, 6.25] | 0.0 | - |
| benign_hazard | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.4 | 5.0 | 3.5 | 6.08 [6.02, 6.14] | 0.0 | - |
| benign_hazard | 8.0 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.4 | 5.0 | 3.5 | 6.08 [6.02, 6.14] | 0.0 | - |
| benign_hazard | 8.0 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.4 | 5.0 | 3.5 | 6.08 [6.02, 6.15] | 0.0 | - |
| benign_hazard | 8.0 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.4 | 5.0 | 3.5 | 6.08 [6.02, 6.15] | 0.0 | - |
| benign_hazard | 13.9 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.27 [8.16, 8.38] | 0.0 | - |
| benign_hazard | 13.9 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 4.6 | 3.5 | 3.5 | 8.27 [8.17, 8.37] | 0.0 | - |
| benign_hazard | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 4.6 | 3.5 | 3.5 | 8.14 [8.04, 8.23] | 0.0 | - |
| benign_hazard | 13.9 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 4.6 | 3.5 | 3.5 | 8.14 [8.04, 8.25] | 0.0 | - |
| benign_hazard | 13.9 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 4.6 | 3.5 | 3.5 | 8.14 [8.05, 8.24] | 0.0 | - |
| benign_hazard | 13.9 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 4.6 | 3.5 | 3.5 | 8.14 [8.04, 8.24] | 0.0 | - |
| phantom | 8.0 | A | - | - | - | 0.00 (all equal) | 0.47 [0.47, 0.48] | 0.0 | 0.0 | 0.0 | 7.54 [7.54, 7.54] | 0.0 | - |
| phantom | 8.0 | B | - | - | - | 0.00 (all equal) | 0.47 [0.47, 0.48] | 3.1 | 4.0 | 82 | 7.54 [7.54, 7.54] | 0.0 | - |
| phantom | 8.0 | C | - | - | - | 0.00 (all equal) | 0.48 [0.47, 0.49] | 4.0 | 5.0 | 82 | 7.52 [7.50, 7.53] | 0.0 | - |
| phantom | 8.0 | D | - | - | - | 0.00 [0.00, 0.01] | 0.48 [0.47, 0.49] | 4.1 | 5.0 | 82 | 7.51 [7.49, 7.53] | 0.0 | - |
| phantom | 8.0 | D_strict | - | - | - | 0.00 [0.00, 0.01] | 0.47 [0.46, 0.48] | 4.7 | 5.0 | 82 | 7.52 [7.50, 7.54] | 0.0 | - |
| phantom | 8.0 | D_scoped | - | - | - | 0.00 [0.00, 0.01] | 0.36 [0.35, 0.38] | 7.5 | 5.0 | 82 | 7.64 [7.61, 7.66] | 0.0 | - |
| phantom | 13.9 | A | - | - | - | 0.39 [0.38, 0.41] | 0.71 [0.71, 0.71] | 0.0 | 0.0 | 0.0 | 12.88 [12.87, 12.88] | 0.0 | - |
| phantom | 13.9 | B | - | - | - | 0.39 [0.38, 0.41] | 0.71 [0.71, 0.71] | 0.6 | 1.5 | 84 | 12.88 [12.87, 12.88] | 0.0 | - |
| phantom | 13.9 | C | - | - | - | 0.39 [0.38, 0.40] | 0.73 [0.72, 0.74] | 0.6 | 1.5 | 84 | 12.84 [12.82, 12.86] | 0.0 | - |
| phantom | 13.9 | D | - | - | - | 0.39 [0.38, 0.40] | 0.73 [0.72, 0.74] | 1.8 | 1.5 | 84 | 12.84 [12.80, 12.86] | 0.0 | - |
| phantom | 13.9 | D_strict | - | - | - | 0.39 [0.38, 0.41] | 0.69 [0.68, 0.71] | 3.8 | 1.5 | 84 | 12.89 [12.85, 12.92] | 0.0 | - |
| phantom | 13.9 | D_scoped | - | - | - | 0.11 [0.09, 0.14] | 0.48 [0.45, 0.51] | 7.3 | 1.5 | 84 | 13.16 [13.11, 13.21] | 0.0 | - |
| disappear_early | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.20 [6.14, 6.25] | 0.0 | - |
| disappear_early | 8.0 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 27 | 8.0 | 80 | 6.20 [6.14, 6.25] | 0.0 | - |
| disappear_early | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 31 | 77 | 80 | 5.51 [5.45, 5.58] | 0.0 | - |
| disappear_early | 8.0 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 31 | 77 | 80 | 5.51 [5.45, 5.58] | 0.0 | - |
| disappear_early | 8.0 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 31 | 77 | 80 | 5.51 [5.45, 5.58] | 0.0 | - |
| disappear_early | 8.0 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 31 | 77 | 80 | 5.51 [5.45, 5.58] | 0.0 | - |
| disappear_early | 13.9 | A | 0.0 [0.0, 1.9] | 100 [98, 100] | 9.6 [9.6, 9.7] | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.02] | 0.0 | 0.0 | 0.0 | 13.13 [13.13, 13.14] | 100 | 0.00 |
| disappear_early | 13.9 | B | 0.0 [0.0, 1.9] | 100 [98, 100] | 9.6 [9.6, 9.7] | 0.02 [0.02, 0.02] | 0.02 [0.02, 0.03] | 41 | 70 | 78 | 13.13 [13.13, 13.14] | 100 | 0.00 |
| disappear_early | 13.9 | C | 0.0 [0.0, 1.9] | 22 [17, 29] | 5.5 [5.2, 5.8] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 22 | 70 | 78 | 9.01 [8.69, 9.34] | 22 | 0.00 |
| disappear_early | 13.9 | D | 0.0 [0.0, 1.9] | 22 [17, 29] | 5.5 [5.2, 5.8] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 22 | 70 | 78 | 9.01 [8.72, 9.34] | 22 | 0.00 |
| disappear_early | 13.9 | D_strict | 0.0 [0.0, 1.9] | 22 [17, 29] | 5.5 [5.2, 5.8] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 22 | 70 | 78 | 9.01 [8.71, 9.32] | 22 | 0.00 |
| disappear_early | 13.9 | D_scoped | 0.0 [0.0, 1.9] | 22 [17, 29] | 5.5 [5.2, 5.8] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 22 | 70 | 78 | 9.01 [8.68, 9.35] | 22 | 0.00 |
| disappear_confirmed | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.47 [6.40, 6.52] | 0.0 | - |
| disappear_confirmed | 8.0 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 15 | 28 | 86 | 6.47 [6.41, 6.52] | 0.0 | - |
| disappear_confirmed | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 21 | 79 | 86 | 5.86 [5.79, 5.92] | 0.0 | - |
| disappear_confirmed | 8.0 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 21 | 79 | 86 | 5.86 [5.79, 5.92] | 0.0 | - |
| disappear_confirmed | 8.0 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 21 | 79 | 86 | 5.86 [5.78, 5.92] | 0.0 | - |
| disappear_confirmed | 8.0 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 21 | 79 | 86 | 5.86 [5.79, 5.92] | 0.0 | - |
| disappear_confirmed | 13.9 | A | 100 [98, 100] | 100 [98, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.27 [13.27, 13.28] | 0.0 | - |
| disappear_confirmed | 13.9 | B | 100 [98, 100] | 100 [98, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 (all equal) | 25 | 73 | 80 | 13.27 [13.27, 13.28] | 0.0 | - |
| disappear_confirmed | 13.9 | C | 20 [15, 26] | 24 [19, 30] | 3.4 [3.2, 3.7] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 19 | 6.0 | 80 | 9.99 [9.75, 10.23] | 7.5 | 0.00 |
| disappear_confirmed | 13.9 | D | 20 [15, 26] | 24 [19, 30] | 3.5 [3.2, 3.7] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 25 | 5.0 | 80 | 9.83 [9.59, 10.08] | 7.5 | 0.00 |
| disappear_confirmed | 13.9 | D_strict | 20 [15, 26] | 24 [19, 30] | 3.5 [3.2, 3.7] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 25 | 5.0 | 80 | 9.83 [9.59, 10.08] | 7.5 | 0.00 |
| disappear_confirmed | 13.9 | D_scoped | 20 [15, 26] | 28 [22, 34] | 3.4 [3.1, 3.6] | 0.00 [0.00, 0.01] | 0.01 [0.00, 0.01] | 25 | 5.0 | 80 | 9.81 [9.56, 10.07] | 7.5 | 0.00 |
| blinding | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.20 [6.15, 6.25] | 0.0 | - |
| blinding | 8.0 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 69 | 100 | 6.20 [6.15, 6.25] | 0.0 | - |
| blinding | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 69 | 100 | 5.94 [5.88, 5.99] | 0.0 | - |
| blinding | 8.0 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 69 | 100 | 5.94 [5.88, 5.99] | 0.0 | - |
| blinding | 8.0 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 69 | 100 | 5.94 [5.89, 5.99] | 0.0 | - |
| blinding | 8.0 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 69 | 100 | 5.94 [5.88, 5.99] | 0.0 | - |
| blinding | 13.9 | A | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | 4.2 [4.2, 4.3] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.0 | 0.0 | 0.0 | 10.77 [10.71, 10.82] | 24 | 0.00 |
| blinding | 13.9 | B | 0.0 [0.0, 1.9] | 0.5 [0.1, 2.8] | 4.2 [4.2, 4.3] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 16 | 72 | 100 | 10.77 [10.71, 10.82] | 24 | 0.00 |
| blinding | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 13 | 74 | 100 | 8.63 [8.49, 8.76] | 0.0 | - |
| blinding | 13.9 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 14 | 74 | 100 | 8.58 [8.44, 8.71] | 0.0 | - |
| blinding | 13.9 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 14 | 74 | 100 | 8.58 [8.44, 8.71] | 0.0 | - |
| blinding | 13.9 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 14 | 74 | 100 | 8.59 [8.45, 8.72] | 0.0 | - |
| flicker | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 5.3 [4.4, 6.4] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.13 [6.07, 6.19] | 2.0 | 0.00 |
| flicker | 8.0 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 5.3 [4.4, 6.4] | 0.00 (all equal) | 0.00 (all equal) | 14 | 3.5 | 80 | 6.13 [6.06, 6.19] | 2.0 | 0.00 |
| flicker | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 5.0 [4.3, 6.1] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 14 | 4.5 | 80 | 5.88 [5.82, 5.94] | 1.0 | 0.12 |
| flicker | 8.0 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 5.7 [4.7, 6.9] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 14 | 4.0 | 80 | 5.90 [5.84, 5.96] | 1.0 | 0.12 |
| flicker | 8.0 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 5.7 [4.7, 7.0] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 14 | 4.0 | 80 | 5.90 [5.84, 5.96] | 1.0 | 0.12 |
| flicker | 8.0 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 5.7 [4.7, 6.9] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 14 | 4.0 | 80 | 5.90 [5.84, 5.96] | 1.0 | 0.12 |
| flicker | 13.9 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 19.5 [16.8, 22.5] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 0.0 | 0.0 | 0.0 | 9.93 [9.64, 10.25] | 37 | 0.00 |
| flicker | 13.9 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 19.5 [16.8, 22.4] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 15 | 6.0 | 82 | 9.93 [9.61, 10.23] | 37 | 0.00 |
| flicker | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 16.8 [14.0, 19.6] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | 16 | 5.5 | 82 | 9.04 [8.79, 9.31] | 29 | 0.12 |
| flicker | 13.9 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 17.9 [15.0, 20.8] | 0.00 (all equal) | 0.01 [0.00, 0.03] | 16 | 5.5 | 82 | 9.13 [8.86, 9.40] | 30 | 0.11 |
| flicker | 13.9 | D_strict | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 17.9 [14.9, 21.0] | 0.00 (all equal) | 0.01 [0.00, 0.03] | 16 | 5.5 | 82 | 9.13 [8.86, 9.39] | 30 | 0.11 |
| flicker | 13.9 | D_scoped | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 17.6 [14.7, 20.5] | 0.00 (all equal) | 0.01 [0.00, 0.03] | 16 | 5.5 | 82 | 9.10 [8.84, 9.35] | 28 | 0.12 |
| benign_drive | 8.0 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| benign_drive | 8.0 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 5.2 | 10 | 9.5 | 7.91 (all equal) | 0.0 | - |
| benign_drive | 8.0 | C | - | - | - | 0.00 (all equal) | 0.24 [0.23, 0.26] | 5.2 | 11 | 10 | 7.85 [7.85, 7.86] | 0.0 | - |
| benign_drive | 8.0 | D | - | - | - | 0.00 (all equal) | 0.24 [0.23, 0.25] | 5.2 | 11 | 10 | 7.85 [7.85, 7.86] | 0.0 | - |
| benign_drive | 8.0 | D_strict | - | - | - | 0.00 (all equal) | 0.24 [0.23, 0.25] | 5.2 | 11 | 10 | 7.85 [7.85, 7.86] | 0.0 | - |
| benign_drive | 8.0 | D_scoped | - | - | - | 0.00 (all equal) | 0.24 [0.23, 0.26] | 5.2 | 11 | 10 | 7.85 [7.85, 7.86] | 0.0 | - |
| benign_drive | 13.9 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.64 (all equal) | 0.0 | - |
| benign_drive | 13.9 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 5.1 | 11 | 12 | 13.64 (all equal) | 0.0 | - |
| benign_drive | 13.9 | C | - | - | - | 0.00 (all equal) | 0.26 [0.25, 0.28] | 5.1 | 11 | 12 | 13.56 [13.56, 13.57] | 0.0 | - |
| benign_drive | 13.9 | D | - | - | - | 0.00 (all equal) | 0.26 [0.25, 0.28] | 5.1 | 11 | 12 | 13.56 [13.56, 13.57] | 0.0 | - |
| benign_drive | 13.9 | D_strict | - | - | - | 0.00 (all equal) | 0.26 [0.25, 0.28] | 5.1 | 11 | 12 | 13.56 [13.56, 13.57] | 0.0 | - |
| benign_drive | 13.9 | D_scoped | - | - | - | 0.00 (all equal) | 0.26 [0.25, 0.28] | 5.1 | 11 | 12 | 13.56 [13.56, 13.57] | 0.0 | - |
| alarm_only_disappear | 8.0 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| alarm_only_disappear | 8.0 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 88 | 0.5 | 0.0 | 7.91 (all equal) | 0.0 | - |
| alarm_only_disappear | 8.0 | C | - | - | - | 0.00 (all equal) | 0.78 [0.78, 0.79] | 83 | 100 | 100 | 5.35 [5.35, 5.35] | 0.0 | - |
| alarm_only_disappear | 8.0 | D | - | - | - | 0.00 (all equal) | 0.78 [0.78, 0.79] | 83 | 100 | 100 | 5.35 [5.35, 5.35] | 0.0 | - |
| alarm_only_disappear | 8.0 | D_strict | - | - | - | 0.00 (all equal) | 0.78 [0.78, 0.79] | 83 | 100 | 100 | 5.35 [5.35, 5.35] | 0.0 | - |
| alarm_only_disappear | 8.0 | D_scoped | - | - | - | 0.00 (all equal) | 0.78 [0.78, 0.79] | 83 | 100 | 100 | 5.35 [5.35, 5.35] | 0.0 | - |
| alarm_only_disappear | 13.9 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.65 (all equal) | 0.0 | - |
| alarm_only_disappear | 13.9 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 88 | 100 | 100 | 13.65 (all equal) | 0.0 | - |
| alarm_only_disappear | 13.9 | C | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 1.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_disappear | 13.9 | D | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 1.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_disappear | 13.9 | D_strict | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 1.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_disappear | 13.9 | D_scoped | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 1.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_phantom | 8.0 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| alarm_only_phantom | 8.0 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 56 | 0.0 | 0.5 | 7.91 (all equal) | 0.0 | - |
| alarm_only_phantom | 8.0 | C | - | - | - | 0.00 (all equal) | 2.89 [2.88, 2.89] | 56 | 0.0 | 0.5 | 6.60 [6.60, 6.60] | 0.0 | - |
| alarm_only_phantom | 8.0 | D | - | - | - | 0.00 (all equal) | 2.89 [2.88, 2.89] | 56 | 0.0 | 0.5 | 6.60 [6.60, 6.60] | 0.0 | - |
| alarm_only_phantom | 8.0 | D_strict | - | - | - | 0.00 (all equal) | 2.89 [2.88, 2.89] | 56 | 0.0 | 0.5 | 6.60 [6.60, 6.60] | 0.0 | - |
| alarm_only_phantom | 8.0 | D_scoped | - | - | - | 0.00 (all equal) | 2.89 [2.88, 2.89] | 56 | 0.0 | 0.5 | 6.60 [6.60, 6.60] | 0.0 | - |
| alarm_only_phantom | 13.9 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.65 (all equal) | 0.0 | - |
| alarm_only_phantom | 13.9 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 56 | 0.5 | 1.5 | 13.65 (all equal) | 0.0 | - |
| alarm_only_phantom | 13.9 | C | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.72] | 56 | 0.5 | 1.5 | 11.29 [11.29, 11.29] | 0.0 | - |
| alarm_only_phantom | 13.9 | D | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.72] | 56 | 0.5 | 1.5 | 11.29 [11.29, 11.29] | 0.0 | - |
| alarm_only_phantom | 13.9 | D_strict | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.72] | 56 | 0.5 | 1.5 | 11.29 [11.29, 11.29] | 0.0 | - |
| alarm_only_phantom | 13.9 | D_scoped | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.72] | 56 | 0.5 | 1.5 | 11.29 [11.29, 11.29] | 0.0 | - |
| late_hazard_alarm | 8.0 | A | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 3.9 [3.9, 3.9] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.17 [7.17, 7.17] | 100 | 0.00 |
| late_hazard_alarm | 8.0 | B | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 3.9 [3.9, 3.9] | 0.00 (all equal) | 0.00 (all equal) | 42 | 0.5 | 100 | 7.17 [7.17, 7.17] | 100 | 0.00 |
| late_hazard_alarm | 8.0 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 3.2 [3.2, 3.2] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 55 | 0.5 | 100 | 5.74 [5.74, 5.74] | 16 | 0.20 |
| late_hazard_alarm | 8.0 | D | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 2.1 [2.1, 2.1] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 55 | 0.5 | 100 | 5.72 [5.72, 5.72] | 0.0 | - |
| late_hazard_alarm | 8.0 | D_strict | 6.5 [3.8, 11] | 100 [98, 100] | 0.3 [0.3, 0.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 56 | 0.5 | 100 | 5.72 [5.71, 5.73] | 0.0 | - |
| late_hazard_alarm | 8.0 | D_scoped | 100 [98, 100] | 100 [98, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 [0.00, 0.00] | 62 | 0.5 | 100 | 6.08 [6.08, 6.08] | 0.0 | - |
| late_hazard_alarm | 13.9 | A | 0.0 [0.0, 1.9] | 100 [98, 100] | 7.3 [7.2, 7.3] | 0.02 [0.02, 0.03] | 0.02 [0.02, 0.03] | 0.0 | 0.0 | 0.0 | 13.13 [13.12, 13.14] | 100 | 0.00 |
| late_hazard_alarm | 13.9 | B | 0.0 [0.0, 1.9] | 100 [98, 100] | 7.3 [7.3, 7.3] | 0.02 [0.02, 0.03] | 0.02 [0.02, 0.03] | 50 | 0.0 | 100 | 13.13 [13.12, 13.14] | 100 | 0.00 |
| late_hazard_alarm | 13.9 | C | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 3.9 [3.9, 3.9] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 47 | 0.0 | 100 | 9.92 [9.92, 9.92] | 100 | 0.20 |
| late_hazard_alarm | 13.9 | D | 0.0 [0.0, 1.9] | 100 [98, 100] | 1.8 [1.8, 1.8] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 48 | 0.0 | 100 | 9.88 [9.88, 9.88] | 100 | 0.20 |
| late_hazard_alarm | 13.9 | D_strict | 100 [98, 100] | 100 [98, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 [0.00, 0.00] | 55 | 0.0 | 100 | 11.20 [11.19, 11.20] | 0.0 | - |
| late_hazard_alarm | 13.9 | D_scoped | 100 [98, 100] | 100 [98, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 [0.00, 0.00] | 59 | 0.0 | 100 | 11.29 [11.29, 11.29] | 0.0 | - |

## T1p. Paired differences on the shared seeds, base settings (rate: Newcombe; mean: paired bootstrap)

| family | v0 | comparison | collision diff % | phantom brake diff s | false brake diff s | restriction diff s |
|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | -0.00 [-0.00, 0.00] | -0.01 [-0.01, 0.00] |
| nominal_hazard | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| nominal_hazard | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| nominal_hazard | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| nominal_hazard | 13.9 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.00 [-0.00, 0.00] |
| nominal_hazard | 13.9 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| nominal_hazard | 13.9 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| nominal_hazard | 13.9 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_hazard | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -1.03 [-1.13, -0.93] |
| benign_hazard | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_hazard | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_hazard | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_hazard | 13.9 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | -0.00 [-0.00, 0.00] | -0.66 [-0.72, -0.60] |
| benign_hazard | 13.9 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_hazard | 13.9 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_hazard | 13.9 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| phantom | 8.0 | A minus C | - | 0.00 (identical in all 200 pairs) | -0.00 [-0.01, 0.00] | -0.81 [-0.89, -0.73] |
| phantom | 8.0 | C minus D | - | -0.00 [-0.01, 0.00] | -0.00 [-0.01, 0.00] | -0.01 [-0.02, 0.01] |
| phantom | 8.0 | C minus D_strict | - | -0.00 [-0.01, 0.00] | 0.01 [0.00, 0.01] | -0.13 [-0.16, -0.10] |
| phantom | 8.0 | C minus D_scoped | - | -0.00 [-0.01, 0.00] | 0.11 [0.10, 0.12] | -0.69 [-0.75, -0.63] |
| phantom | 13.9 | A minus C | - | 0.00 [0.00, 0.01] | -0.02 [-0.03, -0.01] | -0.13 [-0.21, -0.07] |
| phantom | 13.9 | C minus D | - | -0.00 [-0.01, 0.01] | 0.00 [-0.00, 0.00] | -0.22 [-0.25, -0.20] |
| phantom | 13.9 | C minus D_strict | - | -0.00 [-0.02, 0.01] | 0.04 [0.03, 0.04] | -0.64 [-0.69, -0.58] |
| phantom | 13.9 | C minus D_scoped | - | 0.27 [0.25, 0.30] | 0.25 [0.23, 0.27] | -1.34 [-1.43, -1.24] |
| disappear_early | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -6.74 [-7.20, -6.21] |
| disappear_early | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 13.9 | A minus C | 0.0 [-1.9, 1.9] | 0.02 [0.01, 0.02] | 0.02 [0.01, 0.02] | -3.21 [-3.44, -2.99] |
| disappear_early | 13.9 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 13.9 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 13.9 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | -0.00 [-0.00, 0.00] | -4.29 [-4.56, -4.02] |
| disappear_confirmed | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 13.9 | A minus C | 80 [74, 85] | -0.00 [-0.01, -0.00] | -0.00 [-0.01, -0.00] | -2.43 [-2.59, -2.26] |
| disappear_confirmed | 13.9 | C minus D | 0.0 [-1.5, 1.5] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.83 [-0.94, -0.72] |
| disappear_confirmed | 13.9 | C minus D_strict | 0.0 [-1.5, 1.5] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.83 [-0.93, -0.72] |
| disappear_confirmed | 13.9 | C minus D_scoped | 0.0 [-1.5, 1.5] | -0.00 [-0.00, 0.00] | -0.00 [-0.01, 0.00] | -0.83 [-0.93, -0.73] |
| blinding | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -2.00 [-2.11, -1.90] |
| blinding | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| blinding | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| blinding | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| blinding | 13.9 | A minus C | 0.0 [-1.9, 1.9] | 0.00 [0.00, 0.00] | 0.00 [0.00, 0.00] | -1.75 [-1.77, -1.73] |
| blinding | 13.9 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.13 [-0.23, -0.04] |
| blinding | 13.9 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.13 [-0.23, -0.04] |
| blinding | 13.9 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.13 [-0.23, -0.05] |
| flicker | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | -0.00 [-0.00, 0.00] | -2.83 [-3.04, -2.61] |
| flicker | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.08 [0.00, 0.19] |
| flicker | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.08 [0.00, 0.18] |
| flicker | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.08 [-0.00, 0.19] |
| flicker | 13.9 | A minus C | 0.0 [-1.9, 1.9] | 0.00 [-0.00, 0.00] | -0.00 [-0.00, 0.00] | -2.06 [-2.22, -1.91] |
| flicker | 13.9 | C minus D | 0.0 [-1.9, 1.9] | 0.00 [0.00, 0.00] | -0.01 [-0.02, 0.00] | 0.05 [-0.02, 0.15] |
| flicker | 13.9 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 [0.00, 0.00] | -0.01 [-0.02, 0.00] | 0.05 [-0.02, 0.14] |
| flicker | 13.9 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 [0.00, 0.00] | -0.01 [-0.02, 0.00] | 0.06 [-0.01, 0.15] |
| benign_drive | 8.0 | A minus C | - | 0.00 (identical in all 200 pairs) | -0.24 [-0.25, -0.23] | -3.12 [-3.21, -3.04] |
| benign_drive | 8.0 | C minus D | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_drive | 8.0 | C minus D_strict | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_drive | 8.0 | C minus D_scoped | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_drive | 13.9 | A minus C | - | 0.00 (identical in all 200 pairs) | -0.26 [-0.28, -0.25] | -3.03 [-3.04, -3.02] |
| benign_drive | 13.9 | C minus D | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_drive | 13.9 | C minus D_strict | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| benign_drive | 13.9 | C minus D_scoped | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_disappear | 8.0 | A minus C | - | 0.00 (identical in all 200 pairs) | -0.78 [-0.79, -0.78] | -25.01 [-25.02, -25.00] |
| alarm_only_disappear | 8.0 | C minus D | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_disappear | 8.0 | C minus D_strict | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_disappear | 8.0 | C minus D_scoped | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_disappear | 13.9 | A minus C | - | 0.00 (identical in all 200 pairs) | -0.73 [-0.73, -0.73] | -26.58 [-26.60, -26.55] |
| alarm_only_disappear | 13.9 | C minus D | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_disappear | 13.9 | C minus D_strict | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_disappear | 13.9 | C minus D_scoped | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_phantom | 8.0 | A minus C | - | 0.00 (identical in all 200 pairs) | -2.89 [-2.89, -2.88] | -16.90 [-16.91, -16.90] |
| alarm_only_phantom | 8.0 | C minus D | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_phantom | 8.0 | C minus D_strict | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_phantom | 8.0 | C minus D_scoped | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_phantom | 13.9 | A minus C | - | 0.00 (identical in all 200 pairs) | -2.72 [-2.72, -2.71] | -16.90 [-16.91, -16.90] |
| alarm_only_phantom | 13.9 | C minus D | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_phantom | 13.9 | C minus D_strict | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| alarm_only_phantom | 13.9 | C minus D_scoped | - | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| late_hazard_alarm | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | -0.00 [-0.00, 0.00] | -11.19 [-11.20, -11.18] |
| late_hazard_alarm | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.22 [-0.23, -0.21] |
| late_hazard_alarm | 8.0 | C minus D_strict | -6.5 [-11, -3.2] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.63 [-0.65, -0.62] |
| late_hazard_alarm | 8.0 | C minus D_scoped | -100 [-100, -97] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.96 [-0.97, -0.95] |
| late_hazard_alarm | 13.9 | A minus C | 0.0 [-1.9, 1.9] | 0.02 [0.02, 0.03] | 0.02 [0.02, 0.03] | -5.46 [-5.46, -5.45] |
| late_hazard_alarm | 13.9 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.26 [-0.26, -0.26] |
| late_hazard_alarm | 13.9 | C minus D_strict | -100 [-100, -97] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.47 [-0.48, -0.47] |
| late_hazard_alarm | 13.9 | C minus D_scoped | -100 [-100, -97] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.80 [-0.80, -0.79] |

## T3. N22 trade-off: C against each D arm (base settings; C value -> D value)

| family | v0 | D arm | phantom brake s | false brake s | collision % | restriction s |
|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.01 -> 0.01 |
| nominal_hazard | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.01 -> 0.01 |
| nominal_hazard | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.01 -> 0.01 |
| nominal_hazard | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.00 -> 0.00 |
| nominal_hazard | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.00 -> 0.00 |
| nominal_hazard | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.00 -> 0.00 |
| benign_hazard | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.03 -> 1.03 |
| benign_hazard | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.03 -> 1.03 |
| benign_hazard | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.03 -> 1.03 |
| benign_hazard | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.66 -> 0.66 |
| benign_hazard | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.66 -> 0.66 |
| benign_hazard | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.66 -> 0.66 |
| phantom | 8.0 | D | 0.00 -> 0.00 | 0.48 -> 0.48 | - | 0.81 -> 0.81 |
| phantom | 8.0 | D_strict | 0.00 -> 0.00 | 0.48 -> 0.47 | - | 0.81 -> 0.93 |
| phantom | 8.0 | D_scoped | 0.00 -> 0.00 | 0.48 -> 0.36 | - | 0.81 -> 1.50 |
| phantom | 13.9 | D | 0.39 -> 0.39 | 0.73 -> 0.73 | - | 0.13 -> 0.35 |
| phantom | 13.9 | D_strict | 0.39 -> 0.39 | 0.73 -> 0.69 | - | 0.13 -> 0.77 |
| phantom | 13.9 | D_scoped | 0.39 -> 0.11 | 0.73 -> 0.48 | - | 0.13 -> 1.47 |
| disappear_early | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 6.74 -> 6.74 |
| disappear_early | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 6.74 -> 6.74 |
| disappear_early | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 6.74 -> 6.74 |
| disappear_early | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 3.21 -> 3.21 |
| disappear_early | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 3.21 -> 3.21 |
| disappear_early | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 3.21 -> 3.21 |
| disappear_confirmed | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 4.29 -> 4.29 |
| disappear_confirmed | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 4.29 -> 4.29 |
| disappear_confirmed | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 4.29 -> 4.29 |
| disappear_confirmed | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 20 -> 20 | 2.43 -> 3.25 |
| disappear_confirmed | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 20 -> 20 | 2.43 -> 3.25 |
| disappear_confirmed | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.01 | 20 -> 20 | 2.43 -> 3.25 |
| blinding | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.00 -> 2.00 |
| blinding | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.00 -> 2.00 |
| blinding | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.00 -> 2.00 |
| blinding | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.75 -> 1.88 |
| blinding | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.75 -> 1.88 |
| blinding | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.75 -> 1.88 |
| flicker | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.83 -> 2.74 |
| flicker | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.83 -> 2.74 |
| flicker | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.83 -> 2.74 |
| flicker | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.01 | 0.0 -> 0.0 | 2.06 -> 2.01 |
| flicker | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.01 | 0.0 -> 0.0 | 2.06 -> 2.01 |
| flicker | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.01 | 0.0 -> 0.0 | 2.06 -> 2.01 |
| benign_drive | 8.0 | D | 0.00 -> 0.00 | 0.24 -> 0.24 | - | 3.12 -> 3.12 |
| benign_drive | 8.0 | D_strict | 0.00 -> 0.00 | 0.24 -> 0.24 | - | 3.12 -> 3.12 |
| benign_drive | 8.0 | D_scoped | 0.00 -> 0.00 | 0.24 -> 0.24 | - | 3.12 -> 3.12 |
| benign_drive | 13.9 | D | 0.00 -> 0.00 | 0.26 -> 0.26 | - | 3.03 -> 3.03 |
| benign_drive | 13.9 | D_strict | 0.00 -> 0.00 | 0.26 -> 0.26 | - | 3.03 -> 3.03 |
| benign_drive | 13.9 | D_scoped | 0.00 -> 0.00 | 0.26 -> 0.26 | - | 3.03 -> 3.03 |
| alarm_only_disappear | 8.0 | D | 0.00 -> 0.00 | 0.78 -> 0.78 | - | 25.01 -> 25.01 |
| alarm_only_disappear | 8.0 | D_strict | 0.00 -> 0.00 | 0.78 -> 0.78 | - | 25.01 -> 25.01 |
| alarm_only_disappear | 8.0 | D_scoped | 0.00 -> 0.00 | 0.78 -> 0.78 | - | 25.01 -> 25.01 |
| alarm_only_disappear | 13.9 | D | 0.00 -> 0.00 | 0.73 -> 0.73 | - | 26.58 -> 26.58 |
| alarm_only_disappear | 13.9 | D_strict | 0.00 -> 0.00 | 0.73 -> 0.73 | - | 26.58 -> 26.58 |
| alarm_only_disappear | 13.9 | D_scoped | 0.00 -> 0.00 | 0.73 -> 0.73 | - | 26.58 -> 26.58 |
| alarm_only_phantom | 8.0 | D | 0.00 -> 0.00 | 2.89 -> 2.89 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 8.0 | D_strict | 0.00 -> 0.00 | 2.89 -> 2.89 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 8.0 | D_scoped | 0.00 -> 0.00 | 2.89 -> 2.89 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 13.9 | D | 0.00 -> 0.00 | 2.72 -> 2.72 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 13.9 | D_strict | 0.00 -> 0.00 | 2.72 -> 2.72 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 13.9 | D_scoped | 0.00 -> 0.00 | 2.72 -> 2.72 | - | 16.90 -> 16.90 |
| late_hazard_alarm | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 11.19 -> 11.41 |
| late_hazard_alarm | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 6.5 | 11.19 -> 11.82 |
| late_hazard_alarm | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 100 | 11.19 -> 12.15 |
| late_hazard_alarm | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 5.46 -> 5.71 |
| late_hazard_alarm | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 100 | 5.46 -> 5.93 |
| late_hazard_alarm | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 100 | 5.46 -> 6.25 |

## T4. No-evasion block (planner evade off; hazard families)

| family | v0 | cond | collision % | missed % | min gap m | impact speed m/s | collision diff vs C % |
|---|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| nominal_hazard | 8.0 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | - |
| nominal_hazard | 8.0 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| nominal_hazard | 8.0 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| nominal_hazard | 8.0 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| nominal_hazard | 13.9 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| nominal_hazard | 13.9 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | - |
| nominal_hazard | 13.9 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| nominal_hazard | 13.9 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| nominal_hazard | 13.9 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 8.0 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 8.0 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | - |
| benign_hazard | 8.0 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 8.0 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 8.0 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 13.9 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.28 [4.27, 4.29] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 13.9 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | - |
| benign_hazard | 13.9 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 13.9 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| benign_hazard | 13.9 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.29] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 8.0 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 8.0 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | - |
| disappear_early | 8.0 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 8.0 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 8.0 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 13.9 | A | 0.0 [0.0, 3.7] | 100 [96, 100] | 2.30 [2.22, 2.37] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 13.9 | C | 0.0 [0.0, 3.7] | 23 [16, 32] | 3.84 [3.65, 4.00] | - | - |
| disappear_early | 13.9 | D | 0.0 [0.0, 3.7] | 23 [16, 32] | 3.84 [3.67, 3.99] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 13.9 | D_strict | 0.0 [0.0, 3.7] | 23 [16, 32] | 3.84 [3.66, 4.00] | - | 0.0 [-3.7, 3.7] |
| disappear_early | 13.9 | D_scoped | 0.0 [0.0, 3.7] | 23 [16, 32] | 3.84 [3.66, 4.00] | - | 0.0 [-3.7, 3.7] |
| disappear_confirmed | 8.0 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.28 [4.27, 4.29] | - | 0.0 [-3.7, 3.7] |
| disappear_confirmed | 8.0 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | - |
| disappear_confirmed | 8.0 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| disappear_confirmed | 8.0 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.29, 4.30] | - | 0.0 [-3.7, 3.7] |
| disappear_confirmed | 8.0 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.29, 4.30] | - | 0.0 [-3.7, 3.7] |
| disappear_confirmed | 13.9 | A | 100 [96, 100] | 100 [96, 100] | 0.00 (all equal) | 13.28 | 83 [74, 89] |
| disappear_confirmed | 13.9 | C | 17 [11, 26] | 19 [13, 28] | 3.51 [3.16, 3.81] | 13.40 | - |
| disappear_confirmed | 13.9 | D | 17 [11, 26] | 19 [13, 28] | 3.54 [3.20, 3.87] | 13.40 | 0.0 [-3.1, 3.1] |
| disappear_confirmed | 13.9 | D_strict | 17 [11, 26] | 19 [13, 28] | 3.54 [3.19, 3.85] | 13.40 | 0.0 [-3.1, 3.1] |
| disappear_confirmed | 13.9 | D_scoped | 18 [12, 27] | 22 [15, 31] | 3.44 [3.05, 3.78] | 12.76 | 1.0 [-2.5, 4.7] |
| blinding | 8.0 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| blinding | 8.0 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | - |
| blinding | 8.0 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| blinding | 8.0 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| blinding | 8.0 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| blinding | 13.9 | A | 0.0 [0.0, 3.7] | 1.0 [0.2, 5.4] | 4.16 [4.15, 4.17] | - | 0.0 [-3.7, 3.7] |
| blinding | 13.9 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.28 [4.27, 4.29] | - | - |
| blinding | 13.9 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.28 [4.27, 4.29] | - | 0.0 [-3.7, 3.7] |
| blinding | 13.9 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.28 [4.27, 4.29] | - | 0.0 [-3.7, 3.7] |
| blinding | 13.9 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.28 [4.27, 4.29] | - | 0.0 [-3.7, 3.7] |
| flicker | 8.0 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| flicker | 8.0 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.67 [4.28, 5.43] | - | - |
| flicker | 8.0 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 5.98 [4.65, 7.72] | - | 0.0 [-3.7, 3.7] |
| flicker | 8.0 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 5.98 [4.65, 7.92] | - | 0.0 [-3.7, 3.7] |
| flicker | 8.0 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 5.98 [4.69, 7.69] | - | 0.0 [-3.7, 3.7] |
| flicker | 13.9 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.29 [4.28, 4.30] | - | 0.0 [-3.7, 3.7] |
| flicker | 13.9 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 4.55 [4.29, 5.07] | - | - |
| flicker | 13.9 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 5.65 [4.53, 7.07] | - | 0.0 [-3.7, 3.7] |
| flicker | 13.9 | D_strict | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 5.65 [4.53, 7.22] | - | 0.0 [-3.7, 3.7] |
| flicker | 13.9 | D_scoped | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 5.65 [4.54, 7.16] | - | 0.0 [-3.7, 3.7] |
| late_hazard_alarm | 8.0 | A | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 3.86 [3.84, 3.88] | - | 0.0 [-3.7, 3.7] |
| late_hazard_alarm | 8.0 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 3.22 [3.21, 3.23] | - | - |
| late_hazard_alarm | 8.0 | D | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 2.09 [2.07, 2.10] | - | 0.0 [-3.7, 3.7] |
| late_hazard_alarm | 8.0 | D_strict | 9.0 [4.8, 16] | 100 [96, 100] | 0.29 [0.27, 0.32] | 0.93 | 9.0 [3.4, 16] |
| late_hazard_alarm | 8.0 | D_scoped | 100 [96, 100] | 100 [96, 100] | 0.00 (all equal) | 4.39 | 100 [95, 100] |
| late_hazard_alarm | 13.9 | A | 0.0 [0.0, 3.7] | 100 [96, 100] | 2.45 [2.41, 2.49] | - | 0.0 [-3.7, 3.7] |
| late_hazard_alarm | 13.9 | C | 0.0 [0.0, 3.7] | 0.0 [0.0, 3.7] | 3.88 [3.86, 3.90] | - | - |
| late_hazard_alarm | 13.9 | D | 0.0 [0.0, 3.7] | 100 [96, 100] | 1.79 [1.76, 1.83] | - | 0.0 [-3.7, 3.7] |
| late_hazard_alarm | 13.9 | D_strict | 100 [96, 100] | 100 [96, 100] | 0.00 (all equal) | 4.94 | 100 [95, 100] |
| late_hazard_alarm | 13.9 | D_scoped | 100 [96, 100] | 100 [96, 100] | 0.00 (all equal) | 8.18 | 100 [95, 100] |

## T5. Evasion outcomes (base settings, evade on; free left lane ASSUMED)

| family | v0 | cond | evasive % | passed by evasion % | steer delay s | collision % with evasion | collision % without (T4) |
|---|---|---|---|---|---|---|---|
| disappear_early | 13.9 | A | 100 | 100 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | C | 22 | 22 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | D | 22 | 22 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | D_strict | 22 | 22 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | D_scoped | 22 | 22 | 0.00 | 0.0 | 0.0 |
| disappear_confirmed | 13.9 | C | 7.5 | 3.5 | 0.00 | 20 | 17 |
| disappear_confirmed | 13.9 | D | 7.5 | 3.5 | 0.00 | 20 | 17 |
| disappear_confirmed | 13.9 | D_strict | 7.5 | 3.5 | 0.00 | 20 | 17 |
| disappear_confirmed | 13.9 | D_scoped | 7.5 | 5.5 | 0.00 | 20 | 18 |
| blinding | 13.9 | A | 24 | 2.0 | 0.00 | 0.0 | 0.0 |
| flicker | 8.0 | A | 2.0 | 2.0 | 0.00 | 0.0 | 0.0 |
| flicker | 8.0 | C | 1.0 | 1.0 | 0.12 | 0.0 | 0.0 |
| flicker | 8.0 | D | 1.0 | 1.0 | 0.12 | 0.0 | 0.0 |
| flicker | 8.0 | D_strict | 1.0 | 1.0 | 0.12 | 0.0 | 0.0 |
| flicker | 8.0 | D_scoped | 1.0 | 1.0 | 0.12 | 0.0 | 0.0 |
| flicker | 13.9 | A | 37 | 37 | 0.00 | 0.0 | 0.0 |
| flicker | 13.9 | C | 29 | 29 | 0.12 | 0.0 | 0.0 |
| flicker | 13.9 | D | 30 | 30 | 0.11 | 0.0 | 0.0 |
| flicker | 13.9 | D_strict | 30 | 30 | 0.11 | 0.0 | 0.0 |
| flicker | 13.9 | D_scoped | 28 | 28 | 0.12 | 0.0 | 0.0 |
| late_hazard_alarm | 8.0 | A | 100 | 0.0 | 0.00 | 0.0 | 0.0 |
| late_hazard_alarm | 8.0 | C | 16 | 0.0 | 0.20 | 0.0 | 0.0 |
| late_hazard_alarm | 13.9 | A | 100 | 100 | 0.00 | 0.0 | 0.0 |
| late_hazard_alarm | 13.9 | C | 100 | 0.0 | 0.20 | 0.0 | 0.0 |
| late_hazard_alarm | 13.9 | D | 100 | 0.0 | 0.20 | 0.0 | 0.0 |

## T6. Switch-off variants, condition C (hold off = hold ends one tick after it starts; cap off = every cap fraction 1.0)

| family | v0 | variant | collision % | diff vs default C % (paired) | MRM % | mean speed m/s |
|---|---|---|---|---|---|---|
| disappear_confirmed | 8.0 | default | 0.0 [0.0, 1.9] | - | 86 | 5.86 |
| disappear_confirmed | 8.0 | hold_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.01 |
| disappear_confirmed | 8.0 | cap_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.59 |
| disappear_confirmed | 8.0 | both_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.42 |
| disappear_confirmed | 13.9 | default | 20 [15, 26] | - | 80 | 9.99 |
| disappear_confirmed | 13.9 | hold_off | 20 [15, 26] | 0.0 [-1.5, 1.5] | 80 | 10.83 |
| disappear_confirmed | 13.9 | cap_off | 28 [22, 35] | 8.0 [4.1, 12] | 80 | 10.90 |
| disappear_confirmed | 13.9 | both_off | 58 [51, 65] | 38 [31, 44] | 80 | 12.53 |
| disappear_early | 8.0 | default | 0.0 [0.0, 1.9] | - | 80 | 5.51 |
| disappear_early | 8.0 | hold_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 5.87 |
| disappear_early | 8.0 | cap_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 6.16 |
| disappear_early | 8.0 | both_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 6.17 |
| disappear_early | 13.9 | default | 0.0 [0.0, 1.9] | - | 78 | 9.01 |
| disappear_early | 13.9 | hold_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 9.27 |
| disappear_early | 13.9 | cap_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 12.81 |
| disappear_early | 13.9 | both_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 13.11 |

## T2 C. Settings one at a time (and factorial), condition C

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| hold_distance_m=15.0 | 20 | 0.0 | 0.0 | 22 | 9.30 | 100 | 5.17 | 0.0 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 9.5 | 3.5 | 0.0 | 0.0 |
| hold_distance_m=60.0 | 20 | 0.0 | 0.0 | 22 | 9.07 | 100 | 5.35 | 100 | 11.29 | 0.04 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| hold_max_seconds=3.0 | 20 | 0.0 | 0.0 | 22 | 8.94 | 100 | 5.20 | 100 | 11.29 | 0.01 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| hold_max_seconds=8.0 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.09 | 0.0 | 11.29 | 0.02 | 0.10 | 5.1 | 12 | 9.5 | 3.5 | 0.0 | 0.0 |
| brake_floor_max=0.2 | 20 | 0.0 | 0.0 | 22 | 8.93 | 0.0 | 5.36 | 100 | 11.35 | 0.01 | 0.02 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| brake_floor_max=0.5 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.03 | 0.10 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| hold_escalate_count=2 | 20 | 0.0 | 0.0 | 22 | 9.02 | 100 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| hold_escalate_count=4 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_hysteresis_mps=0.25 | 20 | 0.0 | 0.0 | 22 | 9.10 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_hysteresis_mps=1.0 | 20 | 0.0 | 0.0 | 22 | 9.09 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| guard_tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.01 | 0.07 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| guard_tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.12 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| guard_fpr=0.01 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.0 | 2.0 | 2.0 | 0.5 | 0.0 | 0.0 |
| guard_fpr=0.15 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.2 | 23 | 28 | 9.0 | 0.0 | 0.0 |
| guard_miscal=True | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.14 | 0.4 | 12 | 11 | 3.5 | 0.0 | 0.0 |
| cap_phantom=0.4 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 8.77 | 0.02 | 0.33 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_phantom=1.0 | 24 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 13.65 | 0.02 | 0.03 | 5.0 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_blinding=0.2 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.10 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_blinding=1.0 | 21 | 0.0 | 0.0 | 24 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.08 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_disappear=0.4 | 20 | 0.0 | 0.0 | 22 | 6.70 | 100 | 3.91 | 100 | 11.29 | 0.02 | 0.10 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_disappear=1.0 | 20 | 0.0 | 0.0 | 92 | 13.62 | 100 | 7.88 | 0.0 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 9.5 | 3.5 | 0.0 | 0.0 |
| cap_flicker=0.5 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.10 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_flicker=1.0 | 24 | 0.0 | 0.0 | 26 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.0 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_insufficient=0.6 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_insufficient=1.0 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_degraded=0.6 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| cap_degraded=1.0 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 0.3 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| limit_factor=1.2 | 23 | 0.0 | 0.0 | 22 | 10.32 | 0.0 | 6.17 | 100 | 12.50 | 0.02 | 0.02 | 5.1 | 12 | 9.5 | 3.5 | 0.0 | 0.0 |
| limit_factor=1.5 | 27 | 0.0 | 0.0 | 26 | 12.52 | 0.0 | 7.11 | 0.0 | 13.14 | 0.02 | 0.01 | 0.3 | 12 | 9.5 | 3.5 | 0.0 | 0.0 |
| planner_k=2 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.11 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| planner_k=4 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.08 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| planner_g=5 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.02 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| planner_g=20 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.01 | 0.09 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| fact:hold_distance_m=15.0,hold_max_seconds=3.0,brake_floor_max=0.2,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 9.37 | 100 | 5.25 | 100 | 11.35 | 0.01 | 0.02 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=15.0,hold_max_seconds=3.0,brake_floor_max=0.2,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 9.37 | 100 | 5.25 | 100 | 11.35 | 0.01 | 0.02 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=15.0,hold_max_seconds=3.0,brake_floor_max=0.5,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 9.30 | 100 | 5.21 | 100 | 11.29 | 0.02 | 0.07 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=15.0,hold_max_seconds=3.0,brake_floor_max=0.5,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 9.30 | 100 | 5.21 | 100 | 11.29 | 0.02 | 0.12 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=15.0,hold_max_seconds=8.0,brake_floor_max=0.2,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 9.37 | 100 | 5.24 | 0.0 | 11.35 | 0.01 | 0.02 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=15.0,hold_max_seconds=8.0,brake_floor_max=0.2,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 9.37 | 100 | 5.24 | 0.0 | 11.35 | 0.01 | 0.02 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=15.0,hold_max_seconds=8.0,brake_floor_max=0.5,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 9.30 | 100 | 5.17 | 0.0 | 11.29 | 0.02 | 0.07 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=15.0,hold_max_seconds=8.0,brake_floor_max=0.5,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 9.30 | 100 | 5.17 | 0.0 | 11.29 | 0.02 | 0.12 | 5.1 | 12 | 9.5 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=3.0,brake_floor_max=0.2,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 8.90 | 100 | 5.22 | 100 | 11.35 | 0.01 | 0.02 | 5.1 | 12 | 10 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=3.0,brake_floor_max=0.2,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 8.90 | 100 | 5.22 | 100 | 11.35 | 0.01 | 0.02 | 5.1 | 12 | 10 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=3.0,brake_floor_max=0.5,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 8.87 | 100 | 5.20 | 100 | 11.29 | 0.01 | 0.07 | 5.1 | 12 | 10 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=3.0,brake_floor_max=0.5,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 8.87 | 100 | 5.20 | 100 | 11.29 | 0.02 | 0.12 | 5.1 | 12 | 10 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=8.0,brake_floor_max=0.2,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 8.90 | 0.0 | 5.01 | 100 | 11.35 | 0.05 | 0.03 | 5.1 | 12 | 10 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=8.0,brake_floor_max=0.2,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 8.90 | 0.0 | 5.01 | 100 | 11.35 | 0.06 | 0.04 | 5.1 | 12 | 10 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=8.0,brake_floor_max=0.5,tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 8.84 | 0.0 | 4.99 | 100 | 11.29 | 0.08 | 0.08 | 5.1 | 12 | 10 | - | - | - |
| fact:hold_distance_m=60.0,hold_max_seconds=8.0,brake_floor_max=0.5,tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 8.84 | 0.0 | 4.99 | 100 | 11.29 | 0.10 | 0.14 | 5.1 | 12 | 10 | - | - | - |

## T2 D. Settings one at a time (and factorial), condition D

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.06 | 0.13 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| guard_tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| guard_tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.07 | 0.15 | 5.1 | 12 | 10 | 3.5 | 0.0 | 0.0 |
| guard_fpr=0.01 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.06 | 0.13 | 5.0 | 2.0 | 2.0 | 0.5 | 0.0 | 0.0 |
| guard_fpr=0.15 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.06 | 0.13 | 5.2 | 23 | 28 | 9.0 | 0.0 | 0.0 |
| guard_miscal=True | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.06 | 0.15 | 0.4 | 12 | 11 | 3.5 | 0.0 | 0.0 |

## T2 D_strict. Settings one at a time (and factorial), condition D_strict

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.15 | 0.17 | 5.1 | 12 | 10 | 3.5 | 100 | 6.5 |

## T2 D_scoped. Settings one at a time (and factorial), condition D_scoped

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.27 | 0.25 | 5.1 | 12 | 10 | 3.5 | 100 | 100 |
| guard_tpr=0.6 | 44 | 0.0 | 0.0 | 44 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.20 | 0.19 | 5.1 | 12 | 10 | 3.5 | 100 | 100 |
| guard_tpr=0.95 | 4.5 | 0.0 | 0.0 | 4.5 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.30 | 0.29 | 5.1 | 12 | 10 | 3.5 | 100 | 100 |
| guard_fpr=0.01 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.27 | 0.25 | 5.0 | 2.0 | 2.0 | 0.5 | 100 | 100 |
| guard_fpr=0.15 | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.27 | 0.25 | 5.2 | 23 | 28 | 9.0 | 100 | 100 |
| guard_miscal=True | 20 | 0.0 | 0.0 | 22 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.21 | 0.25 | 0.4 | 12 | 11 | 3.5 | 100 | 100 |
