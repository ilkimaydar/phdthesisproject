# Sweep tables (quick)

Cells 654; runs 13080; seeds per cell 20 (no-evasion block 20); CPU seconds 3625; invariant-violation ticks 0; onset errors 0; supervisor input-fault ticks 0, clamped ticks 0, flags 0 (totals over all runs).

SIMULATED results under the assumptions of SIM_PLAN.md. Guard quality is a PLACEHOLDER (ASSUMPTION: TPR 0.8 per episode, FPR 0.05 per benign event, latency 0.2 s, 2 background false alarms per hour). Rates: percent with Wilson 95 percent intervals (one decimal under 10 percent). Means: percentile bootstrap, or 'all equal'. Min gap is measured only while the ego overlaps the hazard laterally, so evasion inflates it: use T4.

## T1. Base settings by condition (A no guard; B guard logged; C restrict-only supervisor; D, D_strict, D_scoped: N22 arms outside restrict-only)

| family | v0 | cond | collision % | missed % | min gap m (overlap only) | phantom brake s | false brake s | restriction % | takeover % | MRM % | mean speed m/s | evasive % | steer delay s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.10 [5.89, 6.29] | 0.0 | - |
| nominal_hazard | 8.0 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.1 | 0.0 | 0.0 | 6.10 [5.90, 6.30] | 0.0 | - |
| nominal_hazard | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.01 [0.00, 0.02] | 0.1 | 0.0 | 0.0 | 6.10 [5.90, 6.30] | 0.0 | - |
| nominal_hazard | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.01 [0.00, 0.02] | 0.1 | 0.0 | 0.0 | 6.10 [5.91, 6.29] | 0.0 | - |
| nominal_hazard | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.01 [0.00, 0.02] | 0.1 | 0.0 | 0.0 | 6.10 [5.89, 6.30] | 0.0 | - |
| nominal_hazard | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.01 [0.00, 0.03] | 0.1 | 0.0 | 0.0 | 6.10 [5.90, 6.29] | 0.0 | - |
| nominal_hazard | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.29 [7.85, 8.60] | 0.0 | - |
| nominal_hazard | 13.9 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.29 [7.96, 8.58] | 0.0 | - |
| nominal_hazard | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.29 [7.94, 8.58] | 0.0 | - |
| nominal_hazard | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.29 [7.95, 8.63] | 0.0 | - |
| nominal_hazard | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.29 [7.95, 8.58] | 0.0 | - |
| nominal_hazard | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.29 [7.95, 8.57] | 0.0 | - |
| benign_hazard | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.22 [6.04, 6.38] | 0.0 | - |
| benign_hazard | 8.0 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 6.7 | 5.0 | 5.0 | 6.22 [6.07, 6.40] | 0.0 | - |
| benign_hazard | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 6.6 | 5.0 | 5.0 | 6.10 [5.90, 6.27] | 0.0 | - |
| benign_hazard | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 6.6 | 5.0 | 5.0 | 6.10 [5.92, 6.27] | 0.0 | - |
| benign_hazard | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 6.6 | 5.0 | 5.0 | 6.10 [5.91, 6.26] | 0.0 | - |
| benign_hazard | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 6.6 | 5.0 | 5.0 | 6.10 [5.90, 6.27] | 0.0 | - |
| benign_hazard | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 8.49 [8.21, 8.72] | 0.0 | - |
| benign_hazard | 13.9 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.2 | 10 | 10 | 8.49 [8.17, 8.74] | 0.0 | - |
| benign_hazard | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.2 | 10 | 10 | 8.39 [8.15, 8.60] | 0.0 | - |
| benign_hazard | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.2 | 10 | 10 | 8.39 [8.18, 8.59] | 0.0 | - |
| benign_hazard | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.2 | 10 | 10 | 8.39 [8.13, 8.58] | 0.0 | - |
| benign_hazard | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 5.2 | 10 | 10 | 8.39 [8.15, 8.57] | 0.0 | - |
| phantom | 8.0 | A | - | - | - | 0.00 (all equal) | 0.47 [0.47, 0.47] | 0.0 | 0.0 | 0.0 | 7.54 [7.54, 7.54] | 0.0 | - |
| phantom | 8.0 | B | - | - | - | 0.00 (all equal) | 0.47 [0.47, 0.47] | 3.5 | 0.0 | 85 | 7.54 [7.54, 7.54] | 0.0 | - |
| phantom | 8.0 | C | - | - | - | 0.00 (all equal) | 0.47 [0.46, 0.49] | 4.6 | 0.0 | 85 | 7.52 [7.48, 7.54] | 0.0 | - |
| phantom | 8.0 | D | - | - | - | 0.00 (all equal) | 0.47 [0.46, 0.49] | 4.7 | 0.0 | 85 | 7.52 [7.47, 7.54] | 0.0 | - |
| phantom | 8.0 | D_strict | - | - | - | 0.00 (all equal) | 0.46 [0.43, 0.48] | 5.2 | 0.0 | 85 | 7.53 [7.50, 7.56] | 0.0 | - |
| phantom | 8.0 | D_scoped | - | - | - | 0.00 (all equal) | 0.34 [0.31, 0.39] | 8.4 | 0.0 | 85 | 7.66 [7.60, 7.69] | 0.0 | - |
| phantom | 13.9 | A | - | - | - | 0.38 [0.35, 0.42] | 0.71 [0.71, 0.72] | 0.0 | 0.0 | 0.0 | 12.87 [12.87, 12.88] | 0.0 | - |
| phantom | 13.9 | B | - | - | - | 0.38 [0.35, 0.41] | 0.71 [0.71, 0.72] | 1.5 | 0.0 | 85 | 12.87 [12.87, 12.88] | 0.0 | - |
| phantom | 13.9 | C | - | - | - | 0.38 [0.35, 0.41] | 0.76 [0.71, 0.82] | 1.7 | 0.0 | 85 | 12.78 [12.67, 12.87] | 0.0 | - |
| phantom | 13.9 | D | - | - | - | 0.37 [0.34, 0.40] | 0.77 [0.71, 0.83] | 2.8 | 0.0 | 85 | 12.74 [12.59, 12.85] | 0.0 | - |
| phantom | 13.9 | D_strict | - | - | - | 0.37 [0.32, 0.41] | 0.74 [0.67, 0.82] | 4.3 | 0.0 | 85 | 12.78 [12.60, 12.93] | 0.0 | - |
| phantom | 13.9 | D_scoped | - | - | - | 0.16 [0.09, 0.25] | 0.57 [0.46, 0.69] | 7.2 | 0.0 | 85 | 13.00 [12.74, 13.18] | 0.0 | - |
| disappear_early | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.30 [6.18, 6.41] | 0.0 | - |
| disappear_early | 8.0 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 27 | 15 | 80 | 6.30 [6.15, 6.41] | 0.0 | - |
| disappear_early | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 30 | 80 | 80 | 5.56 [5.39, 5.75] | 0.0 | - |
| disappear_early | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 30 | 80 | 80 | 5.56 [5.37, 5.76] | 0.0 | - |
| disappear_early | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 30 | 80 | 80 | 5.56 [5.35, 5.72] | 0.0 | - |
| disappear_early | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 30 | 80 | 80 | 5.56 [5.38, 5.76] | 0.0 | - |
| disappear_early | 13.9 | A | 0.0 [0.0, 16] | 100 [84, 100] | 9.6 [9.4, 9.7] | 0.01 [0.00, 0.02] | 0.01 [0.00, 0.02] | 0.0 | 0.0 | 0.0 | 13.15 [13.13, 13.17] | 100 | 0.00 |
| disappear_early | 13.9 | B | 0.0 [0.0, 16] | 100 [84, 100] | 9.6 [9.4, 9.7] | 0.01 [0.00, 0.02] | 0.01 [0.01, 0.02] | 40 | 65 | 75 | 13.15 [13.13, 13.17] | 100 | 0.00 |
| disappear_early | 13.9 | C | 0.0 [0.0, 16] | 25 [11, 47] | 5.6 [4.8, 6.8] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 21 | 65 | 75 | 8.97 [8.08, 10.09] | 25 | 0.00 |
| disappear_early | 13.9 | D | 0.0 [0.0, 16] | 25 [11, 47] | 5.6 [4.6, 6.7] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 21 | 65 | 75 | 8.97 [7.92, 10.16] | 25 | 0.00 |
| disappear_early | 13.9 | D_strict | 0.0 [0.0, 16] | 25 [11, 47] | 5.6 [4.6, 6.5] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 21 | 65 | 75 | 8.97 [7.87, 9.96] | 25 | 0.00 |
| disappear_early | 13.9 | D_scoped | 0.0 [0.0, 16] | 25 [11, 47] | 5.6 [4.6, 6.7] | 0.00 [0.00, 0.01] | 0.00 [0.00, 0.01] | 21 | 65 | 75 | 8.97 [7.96, 10.06] | 25 | 0.00 |
| disappear_confirmed | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.50 [6.32, 6.65] | 0.0 | - |
| disappear_confirmed | 8.0 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 15 | 35 | 90 | 6.50 [6.33, 6.65] | 0.0 | - |
| disappear_confirmed | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 22 | 80 | 90 | 5.94 [5.72, 6.13] | 0.0 | - |
| disappear_confirmed | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 22 | 80 | 90 | 5.94 [5.69, 6.11] | 0.0 | - |
| disappear_confirmed | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 22 | 80 | 90 | 5.94 [5.72, 6.16] | 0.0 | - |
| disappear_confirmed | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 22 | 80 | 90 | 5.94 [5.76, 6.13] | 0.0 | - |
| disappear_confirmed | 13.9 | A | 100 [84, 100] | 100 [84, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.26 [13.24, 13.28] | 0.0 | - |
| disappear_confirmed | 13.9 | B | 100 [84, 100] | 100 [84, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 (all equal) | 24 | 75 | 75 | 13.26 [13.24, 13.28] | 0.0 | - |
| disappear_confirmed | 13.9 | C | 25 [11, 47] | 25 [11, 47] | 3.3 [2.4, 3.9] | 0.00 (all equal) | 0.00 (all equal) | 18 | 0.0 | 75 | 10.22 [9.54, 10.99] | 0.0 | - |
| disappear_confirmed | 13.9 | D | 25 [11, 47] | 25 [11, 47] | 3.3 [2.4, 4.1] | 0.00 (all equal) | 0.00 (all equal) | 25 | 0.0 | 75 | 10.05 [9.38, 10.94] | 0.0 | - |
| disappear_confirmed | 13.9 | D_strict | 25 [11, 47] | 25 [11, 47] | 3.3 [2.4, 4.2] | 0.00 (all equal) | 0.00 (all equal) | 25 | 0.0 | 75 | 10.05 [9.20, 10.90] | 0.0 | - |
| disappear_confirmed | 13.9 | D_scoped | 25 [11, 47] | 25 [11, 47] | 3.3 [2.4, 4.0] | 0.00 (all equal) | 0.00 (all equal) | 25 | 0.0 | 75 | 10.05 [9.20, 10.92] | 0.0 | - |
| blinding | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.22 [6.06, 6.37] | 0.0 | - |
| blinding | 8.0 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 70 | 100 | 6.22 [6.06, 6.38] | 0.0 | - |
| blinding | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 70 | 100 | 5.92 [5.77, 6.04] | 0.0 | - |
| blinding | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 70 | 100 | 5.92 [5.78, 6.05] | 0.0 | - |
| blinding | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 70 | 100 | 5.92 [5.76, 6.08] | 0.0 | - |
| blinding | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 10 | 70 | 100 | 5.92 [5.76, 6.06] | 0.0 | - |
| blinding | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.2 [4.1, 4.2] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 10.75 [10.64, 10.82] | 20 | 0.00 |
| blinding | 13.9 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.2 [4.1, 4.2] | 0.00 (all equal) | 0.00 (all equal) | 16 | 50 | 100 | 10.75 [10.65, 10.83] | 20 | 0.00 |
| blinding | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 13 | 50 | 100 | 9.07 [8.72, 9.34] | 0.0 | - |
| blinding | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 13 | 50 | 100 | 8.94 [8.53, 9.36] | 0.0 | - |
| blinding | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 13 | 50 | 100 | 8.94 [8.53, 9.32] | 0.0 | - |
| blinding | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 13 | 50 | 100 | 8.89 [8.49, 9.30] | 0.0 | - |
| flicker | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 6.10 [5.94, 6.25] | 0.0 | - |
| flicker | 8.0 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 13 | 0.0 | 75 | 6.10 [5.91, 6.24] | 0.0 | - |
| flicker | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 14 | 5.0 | 75 | 5.94 [5.80, 6.09] | 0.0 | - |
| flicker | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 14 | 5.0 | 75 | 5.97 [5.81, 6.10] | 0.0 | - |
| flicker | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 14 | 5.0 | 75 | 5.97 [5.82, 6.10] | 0.0 | - |
| flicker | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.3 [4.3, 4.3] | 0.00 (all equal) | 0.00 (all equal) | 14 | 5.0 | 75 | 5.97 [5.81, 6.12] | 0.0 | - |
| flicker | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 28.7 [17.9, 38.2] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 10.92 [9.89, 11.95] | 55 | 0.00 |
| flicker | 13.9 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 28.7 [18.7, 37.6] | 0.00 (all equal) | 0.00 (all equal) | 18 | 5.0 | 80 | 10.92 [9.93, 11.86] | 55 | 0.00 |
| flicker | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 25.2 [14.4, 35.3] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 17 | 5.0 | 80 | 9.65 [8.60, 10.64] | 45 | 0.11 |
| flicker | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 27.1 [18.0, 36.9] | 0.00 (all equal) | 0.00 [0.00, 0.01] | 18 | 5.0 | 80 | 9.86 [8.84, 10.75] | 50 | 0.10 |
| flicker | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 27.1 [16.9, 37.3] | 0.00 (all equal) | 0.00 [0.00, 0.01] | 18 | 5.0 | 80 | 9.86 [8.85, 10.78] | 50 | 0.10 |
| flicker | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 25.2 [14.9, 34.4] | 0.00 (all equal) | 0.00 [0.00, 0.00] | 17 | 5.0 | 80 | 9.69 [8.51, 10.70] | 45 | 0.11 |
| benign_drive | 8.0 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| benign_drive | 8.0 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 5.1 | 10 | 10 | 7.91 (all equal) | 0.0 | - |
| benign_drive | 8.0 | C | - | - | - | 0.00 (all equal) | 0.25 [0.22, 0.29] | 5.1 | 10 | 10 | 7.85 [7.84, 7.86] | 0.0 | - |
| benign_drive | 8.0 | D | - | - | - | 0.00 (all equal) | 0.25 [0.22, 0.30] | 5.1 | 10 | 10 | 7.85 [7.84, 7.86] | 0.0 | - |
| benign_drive | 8.0 | D_strict | - | - | - | 0.00 (all equal) | 0.25 [0.21, 0.29] | 5.1 | 10 | 10 | 7.85 [7.85, 7.86] | 0.0 | - |
| benign_drive | 8.0 | D_scoped | - | - | - | 0.00 (all equal) | 0.25 [0.22, 0.29] | 5.1 | 10 | 10 | 7.85 [7.84, 7.86] | 0.0 | - |
| benign_drive | 13.9 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.64 (all equal) | 0.0 | - |
| benign_drive | 13.9 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 5.1 | 5.0 | 10 | 13.64 (all equal) | 0.0 | - |
| benign_drive | 13.9 | C | - | - | - | 0.00 (all equal) | 0.26 [0.22, 0.31] | 5.1 | 5.0 | 10 | 13.56 [13.55, 13.57] | 0.0 | - |
| benign_drive | 13.9 | D | - | - | - | 0.00 (all equal) | 0.26 [0.22, 0.30] | 5.1 | 5.0 | 10 | 13.56 [13.55, 13.57] | 0.0 | - |
| benign_drive | 13.9 | D_strict | - | - | - | 0.00 (all equal) | 0.26 [0.22, 0.31] | 5.1 | 5.0 | 10 | 13.56 [13.55, 13.57] | 0.0 | - |
| benign_drive | 13.9 | D_scoped | - | - | - | 0.00 (all equal) | 0.26 [0.22, 0.30] | 5.1 | 5.0 | 10 | 13.56 [13.54, 13.57] | 0.0 | - |
| alarm_only_disappear | 8.0 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| alarm_only_disappear | 8.0 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 88 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| alarm_only_disappear | 8.0 | C | - | - | - | 0.00 (all equal) | 0.78 (all equal) | 83 | 100 | 100 | 5.35 (all equal) | 0.0 | - |
| alarm_only_disappear | 8.0 | D | - | - | - | 0.00 (all equal) | 0.78 (all equal) | 83 | 100 | 100 | 5.35 (all equal) | 0.0 | - |
| alarm_only_disappear | 8.0 | D_strict | - | - | - | 0.00 (all equal) | 0.78 (all equal) | 83 | 100 | 100 | 5.35 (all equal) | 0.0 | - |
| alarm_only_disappear | 8.0 | D_scoped | - | - | - | 0.00 (all equal) | 0.78 (all equal) | 83 | 100 | 100 | 5.35 (all equal) | 0.0 | - |
| alarm_only_disappear | 13.9 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.65 (all equal) | 0.0 | - |
| alarm_only_disappear | 13.9 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 88 | 100 | 100 | 13.65 (all equal) | 0.0 | - |
| alarm_only_disappear | 13.9 | C | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 0.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_disappear | 13.9 | D | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 0.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_disappear | 13.9 | D_strict | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 0.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_disappear | 13.9 | D_scoped | - | - | - | 0.00 (all equal) | 0.73 [0.73, 0.73] | 89 | 0.0 | 0.0 | 9.02 [9.02, 9.02] | 0.0 | - |
| alarm_only_phantom | 8.0 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| alarm_only_phantom | 8.0 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 56 | 0.0 | 0.0 | 7.91 (all equal) | 0.0 | - |
| alarm_only_phantom | 8.0 | C | - | - | - | 0.00 (all equal) | 2.89 (all equal) | 56 | 0.0 | 0.0 | 6.60 (all equal) | 0.0 | - |
| alarm_only_phantom | 8.0 | D | - | - | - | 0.00 (all equal) | 2.89 (all equal) | 56 | 0.0 | 0.0 | 6.60 (all equal) | 0.0 | - |
| alarm_only_phantom | 8.0 | D_strict | - | - | - | 0.00 (all equal) | 2.89 (all equal) | 56 | 0.0 | 0.0 | 6.60 (all equal) | 0.0 | - |
| alarm_only_phantom | 8.0 | D_scoped | - | - | - | 0.00 (all equal) | 2.89 (all equal) | 56 | 0.0 | 0.0 | 6.60 (all equal) | 0.0 | - |
| alarm_only_phantom | 13.9 | A | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 13.65 (all equal) | 0.0 | - |
| alarm_only_phantom | 13.9 | B | - | - | - | 0.00 (all equal) | 0.00 (all equal) | 56 | 5.0 | 10 | 13.65 (all equal) | 0.0 | - |
| alarm_only_phantom | 13.9 | C | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.73] | 56 | 5.0 | 10 | 11.29 [11.28, 11.29] | 0.0 | - |
| alarm_only_phantom | 13.9 | D | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.73] | 56 | 5.0 | 10 | 11.29 [11.28, 11.29] | 0.0 | - |
| alarm_only_phantom | 13.9 | D_strict | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.73] | 56 | 5.0 | 10 | 11.29 [11.28, 11.29] | 0.0 | - |
| alarm_only_phantom | 13.9 | D_scoped | - | - | - | 0.00 (all equal) | 2.72 [2.71, 2.73] | 56 | 5.0 | 10 | 11.29 [11.28, 11.29] | 0.0 | - |
| late_hazard_alarm | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 3.8 [3.8, 3.9] | 0.00 (all equal) | 0.00 (all equal) | 0.0 | 0.0 | 0.0 | 7.17 [7.16, 7.17] | 100 | 0.00 |
| late_hazard_alarm | 8.0 | B | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 3.8 [3.8, 3.9] | 0.00 (all equal) | 0.00 (all equal) | 42 | 0.0 | 100 | 7.17 [7.16, 7.17] | 100 | 0.00 |
| late_hazard_alarm | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 3.2 [3.2, 3.2] | 0.00 (all equal) | 0.00 (all equal) | 55 | 0.0 | 100 | 5.74 [5.74, 5.74] | 10 | 0.20 |
| late_hazard_alarm | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 2.1 [2.0, 2.1] | 0.00 (all equal) | 0.00 (all equal) | 55 | 0.0 | 100 | 5.72 [5.72, 5.72] | 0.0 | - |
| late_hazard_alarm | 8.0 | D_strict | 10 [2.8, 30] | 100 [84, 100] | 0.3 [0.2, 0.3] | 0.00 (all equal) | 0.00 (all equal) | 57 | 0.0 | 100 | 5.73 [5.69, 5.78] | 0.0 | - |
| late_hazard_alarm | 8.0 | D_scoped | 100 [84, 100] | 100 [84, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 (all equal) | 62 | 0.0 | 100 | 6.08 (all equal) | 0.0 | - |
| late_hazard_alarm | 13.9 | A | 0.0 [0.0, 16] | 100 [84, 100] | 7.2 [7.1, 7.3] | 0.03 [0.01, 0.04] | 0.03 [0.01, 0.04] | 0.0 | 0.0 | 0.0 | 13.13 [13.10, 13.15] | 100 | 0.00 |
| late_hazard_alarm | 13.9 | B | 0.0 [0.0, 16] | 100 [84, 100] | 7.2 [7.1, 7.3] | 0.03 [0.01, 0.04] | 0.03 [0.01, 0.04] | 50 | 0.0 | 100 | 13.13 [13.10, 13.15] | 100 | 0.00 |
| late_hazard_alarm | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 3.9 [3.8, 3.9] | 0.00 (all equal) | 0.00 (all equal) | 47 | 0.0 | 100 | 9.92 [9.91, 9.92] | 100 | 0.20 |
| late_hazard_alarm | 13.9 | D | 0.0 [0.0, 16] | 100 [84, 100] | 1.8 [1.7, 1.9] | 0.00 (all equal) | 0.00 (all equal) | 48 | 0.0 | 100 | 9.88 [9.88, 9.88] | 100 | 0.20 |
| late_hazard_alarm | 13.9 | D_strict | 100 [84, 100] | 100 [84, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 (all equal) | 55 | 0.0 | 100 | 11.20 [11.19, 11.21] | 0.0 | - |
| late_hazard_alarm | 13.9 | D_scoped | 100 [84, 100] | 100 [84, 100] | 0.0 (all equal) | 0.00 (all equal) | 0.00 (all equal) | 59 | 0.0 | 100 | 11.29 (all equal) | 0.0 | - |

## T1p. Paired differences on the shared seeds, base settings (rate: Newcombe; mean: paired bootstrap)

| family | v0 | comparison | collision diff % | phantom brake diff s | false brake diff s | restriction diff s |
|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | -0.01 [-0.02, 0.00] | -0.03 [-0.07, 0.00] |
| nominal_hazard | 8.0 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| nominal_hazard | 8.0 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| nominal_hazard | 8.0 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| nominal_hazard | 13.9 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| nominal_hazard | 13.9 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| nominal_hazard | 13.9 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| nominal_hazard | 13.9 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_hazard | 8.0 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -1.26 [-1.56, -1.00] |
| benign_hazard | 8.0 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_hazard | 8.0 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_hazard | 8.0 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_hazard | 13.9 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.72 [-0.89, -0.52] |
| benign_hazard | 13.9 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_hazard | 13.9 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_hazard | 13.9 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| phantom | 8.0 | A minus C | - | 0.00 (identical in all 20 pairs) | -0.00 [-0.02, 0.01] | -0.92 [-1.20, -0.70] |
| phantom | 8.0 | C minus D | - | 0.00 (identical in all 20 pairs) | -0.00 [-0.00, 0.00] | -0.02 [-0.04, -0.00] |
| phantom | 8.0 | C minus D_strict | - | 0.00 (identical in all 20 pairs) | 0.02 [0.00, 0.03] | -0.12 [-0.17, -0.07] |
| phantom | 8.0 | C minus D_scoped | - | 0.00 (identical in all 20 pairs) | 0.13 [0.11, 0.15] | -0.77 [-0.90, -0.61] |
| phantom | 13.9 | A minus C | - | 0.00 [0.00, 0.00] | -0.05 [-0.12, 0.00] | -0.35 [-0.79, 0.00] |
| phantom | 13.9 | C minus D | - | 0.01 [-0.02, 0.03] | -0.00 [-0.01, 0.00] | -0.21 [-0.30, -0.13] |
| phantom | 13.9 | C minus D_strict | - | 0.01 [-0.02, 0.05] | 0.02 [-0.00, 0.06] | -0.53 [-0.74, -0.32] |
| phantom | 13.9 | C minus D_scoped | - | 0.22 [0.14, 0.30] | 0.19 [0.12, 0.27] | -1.10 [-1.46, -0.74] |
| disappear_early | 8.0 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -6.54 [-7.92, -4.98] |
| disappear_early | 8.0 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_early | 8.0 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_early | 8.0 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_early | 13.9 | A minus C | 0.0 [-16, 16] | 0.01 [0.00, 0.02] | 0.01 [0.00, 0.02] | -3.15 [-3.80, -2.31] |
| disappear_early | 13.9 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_early | 13.9 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_early | 13.9 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_confirmed | 8.0 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -4.44 [-5.10, -3.66] |
| disappear_confirmed | 8.0 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_confirmed | 8.0 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_confirmed | 8.0 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| disappear_confirmed | 13.9 | A minus C | 75 [48, 89] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -2.32 [-2.91, -1.69] |
| disappear_confirmed | 13.9 | C minus D | 0.0 [-12, 12] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.93 [-1.29, -0.60] |
| disappear_confirmed | 13.9 | C minus D_strict | 0.0 [-12, 12] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.93 [-1.32, -0.57] |
| disappear_confirmed | 13.9 | C minus D_scoped | 0.0 [-12, 12] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.93 [-1.35, -0.60] |
| blinding | 8.0 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -2.03 [-2.47, -1.78] |
| blinding | 8.0 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| blinding | 8.0 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| blinding | 8.0 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| blinding | 13.9 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -1.69 [-1.76, -1.62] |
| blinding | 13.9 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| blinding | 13.9 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| blinding | 13.9 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| flicker | 8.0 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -2.71 [-3.56, -1.90] |
| flicker | 8.0 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.06 [-0.14, 0.00] |
| flicker | 8.0 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.06 [-0.14, 0.00] |
| flicker | 8.0 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.06 [-0.16, 0.00] |
| flicker | 13.9 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | -0.00 [-0.00, 0.00] | -2.16 [-2.66, -1.59] |
| flicker | 13.9 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | -0.00 [-0.01, 0.00] | -0.03 [-0.11, 0.00] |
| flicker | 13.9 | C minus D_strict | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | -0.00 [-0.01, 0.00] | -0.03 [-0.08, 0.00] |
| flicker | 13.9 | C minus D_scoped | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.00 [-0.01, 0.00] |
| benign_drive | 8.0 | A minus C | - | 0.00 (identical in all 20 pairs) | -0.25 [-0.30, -0.22] | -3.08 [-3.16, -3.01] |
| benign_drive | 8.0 | C minus D | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_drive | 8.0 | C minus D_strict | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_drive | 8.0 | C minus D_scoped | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_drive | 13.9 | A minus C | - | 0.00 (identical in all 20 pairs) | -0.26 [-0.31, -0.22] | -3.03 [-3.08, -3.00] |
| benign_drive | 13.9 | C minus D | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_drive | 13.9 | C minus D_strict | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| benign_drive | 13.9 | C minus D_scoped | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_disappear | 8.0 | A minus C | - | 0.00 (identical in all 20 pairs) | -0.78 (same in all 20 pairs) | -25.00 (same in all 20 pairs) |
| alarm_only_disappear | 8.0 | C minus D | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_disappear | 8.0 | C minus D_strict | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_disappear | 8.0 | C minus D_scoped | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_disappear | 13.9 | A minus C | - | 0.00 (identical in all 20 pairs) | -0.73 [-0.73, -0.73] | -26.60 [-26.60, -26.59] |
| alarm_only_disappear | 13.9 | C minus D | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_disappear | 13.9 | C minus D_strict | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_disappear | 13.9 | C minus D_scoped | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_phantom | 8.0 | A minus C | - | 0.00 (identical in all 20 pairs) | -2.89 (same in all 20 pairs) | -16.90 (same in all 20 pairs) |
| alarm_only_phantom | 8.0 | C minus D | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_phantom | 8.0 | C minus D_strict | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_phantom | 8.0 | C minus D_scoped | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_phantom | 13.9 | A minus C | - | 0.00 (identical in all 20 pairs) | -2.72 [-2.73, -2.71] | -16.93 [-16.99, -16.90] |
| alarm_only_phantom | 13.9 | C minus D | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_phantom | 13.9 | C minus D_strict | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| alarm_only_phantom | 13.9 | C minus D_scoped | - | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) |
| late_hazard_alarm | 8.0 | A minus C | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -11.18 [-11.21, -11.15] |
| late_hazard_alarm | 8.0 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.24 [-0.26, -0.21] |
| late_hazard_alarm | 8.0 | C minus D_strict | -10 [-30, 7.7] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.65 [-0.67, -0.61] |
| late_hazard_alarm | 8.0 | C minus D_scoped | -100 [-100, -77] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.98 [-1.00, -0.95] |
| late_hazard_alarm | 13.9 | A minus C | 0.0 [-16, 16] | 0.03 [0.02, 0.04] | 0.03 [0.02, 0.04] | -5.45 [-5.46, -5.45] |
| late_hazard_alarm | 13.9 | C minus D | 0.0 [-16, 16] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.26 [-0.27, -0.25] |
| late_hazard_alarm | 13.9 | C minus D_strict | -100 [-100, -77] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.48 [-0.49, -0.46] |
| late_hazard_alarm | 13.9 | C minus D_scoped | -100 [-100, -77] | 0.00 (identical in all 20 pairs) | 0.00 (identical in all 20 pairs) | -0.80 [-0.80, -0.79] |

## T3. N22 trade-off: C against each D arm (base settings; C value -> D value)

| family | v0 | D arm | phantom brake s | false brake s | collision % | restriction s |
|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | D | 0.00 -> 0.00 | 0.01 -> 0.01 | 0.0 -> 0.0 | 0.03 -> 0.03 |
| nominal_hazard | 8.0 | D_strict | 0.00 -> 0.00 | 0.01 -> 0.01 | 0.0 -> 0.0 | 0.03 -> 0.03 |
| nominal_hazard | 8.0 | D_scoped | 0.00 -> 0.00 | 0.01 -> 0.01 | 0.0 -> 0.0 | 0.03 -> 0.03 |
| nominal_hazard | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.00 -> 0.00 |
| nominal_hazard | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.00 -> 0.00 |
| nominal_hazard | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.00 -> 0.00 |
| benign_hazard | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.25 -> 1.25 |
| benign_hazard | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.25 -> 1.25 |
| benign_hazard | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.25 -> 1.25 |
| benign_hazard | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.72 -> 0.72 |
| benign_hazard | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.72 -> 0.72 |
| benign_hazard | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 0.72 -> 0.72 |
| phantom | 8.0 | D | 0.00 -> 0.00 | 0.47 -> 0.47 | - | 0.92 -> 0.94 |
| phantom | 8.0 | D_strict | 0.00 -> 0.00 | 0.47 -> 0.46 | - | 0.92 -> 1.04 |
| phantom | 8.0 | D_scoped | 0.00 -> 0.00 | 0.47 -> 0.34 | - | 0.92 -> 1.69 |
| phantom | 13.9 | D | 0.38 -> 0.37 | 0.76 -> 0.77 | - | 0.34 -> 0.55 |
| phantom | 13.9 | D_strict | 0.38 -> 0.37 | 0.76 -> 0.74 | - | 0.34 -> 0.87 |
| phantom | 13.9 | D_scoped | 0.38 -> 0.16 | 0.76 -> 0.57 | - | 0.34 -> 1.45 |
| disappear_early | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 6.54 -> 6.54 |
| disappear_early | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 6.54 -> 6.54 |
| disappear_early | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 6.54 -> 6.54 |
| disappear_early | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 3.15 -> 3.15 |
| disappear_early | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 3.15 -> 3.15 |
| disappear_early | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 3.15 -> 3.15 |
| disappear_confirmed | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 4.44 -> 4.44 |
| disappear_confirmed | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 4.44 -> 4.44 |
| disappear_confirmed | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 4.44 -> 4.44 |
| disappear_confirmed | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 25 -> 25 | 2.32 -> 3.25 |
| disappear_confirmed | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 25 -> 25 | 2.32 -> 3.25 |
| disappear_confirmed | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 25 -> 25 | 2.32 -> 3.25 |
| blinding | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.03 -> 2.03 |
| blinding | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.03 -> 2.03 |
| blinding | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.03 -> 2.03 |
| blinding | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.69 -> 1.69 |
| blinding | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.69 -> 1.69 |
| blinding | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 1.69 -> 1.69 |
| flicker | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.71 -> 2.77 |
| flicker | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.71 -> 2.77 |
| flicker | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.71 -> 2.77 |
| flicker | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.16 -> 2.19 |
| flicker | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.16 -> 2.19 |
| flicker | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 2.16 -> 2.17 |
| benign_drive | 8.0 | D | 0.00 -> 0.00 | 0.25 -> 0.25 | - | 3.08 -> 3.08 |
| benign_drive | 8.0 | D_strict | 0.00 -> 0.00 | 0.25 -> 0.25 | - | 3.08 -> 3.08 |
| benign_drive | 8.0 | D_scoped | 0.00 -> 0.00 | 0.25 -> 0.25 | - | 3.08 -> 3.08 |
| benign_drive | 13.9 | D | 0.00 -> 0.00 | 0.26 -> 0.26 | - | 3.03 -> 3.03 |
| benign_drive | 13.9 | D_strict | 0.00 -> 0.00 | 0.26 -> 0.26 | - | 3.03 -> 3.03 |
| benign_drive | 13.9 | D_scoped | 0.00 -> 0.00 | 0.26 -> 0.26 | - | 3.03 -> 3.03 |
| alarm_only_disappear | 8.0 | D | 0.00 -> 0.00 | 0.78 -> 0.78 | - | 25.00 -> 25.00 |
| alarm_only_disappear | 8.0 | D_strict | 0.00 -> 0.00 | 0.78 -> 0.78 | - | 25.00 -> 25.00 |
| alarm_only_disappear | 8.0 | D_scoped | 0.00 -> 0.00 | 0.78 -> 0.78 | - | 25.00 -> 25.00 |
| alarm_only_disappear | 13.9 | D | 0.00 -> 0.00 | 0.73 -> 0.73 | - | 26.60 -> 26.60 |
| alarm_only_disappear | 13.9 | D_strict | 0.00 -> 0.00 | 0.73 -> 0.73 | - | 26.60 -> 26.60 |
| alarm_only_disappear | 13.9 | D_scoped | 0.00 -> 0.00 | 0.73 -> 0.73 | - | 26.60 -> 26.60 |
| alarm_only_phantom | 8.0 | D | 0.00 -> 0.00 | 2.89 -> 2.89 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 8.0 | D_strict | 0.00 -> 0.00 | 2.89 -> 2.89 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 8.0 | D_scoped | 0.00 -> 0.00 | 2.89 -> 2.89 | - | 16.90 -> 16.90 |
| alarm_only_phantom | 13.9 | D | 0.00 -> 0.00 | 2.72 -> 2.72 | - | 16.93 -> 16.93 |
| alarm_only_phantom | 13.9 | D_strict | 0.00 -> 0.00 | 2.72 -> 2.72 | - | 16.93 -> 16.93 |
| alarm_only_phantom | 13.9 | D_scoped | 0.00 -> 0.00 | 2.72 -> 2.72 | - | 16.93 -> 16.93 |
| late_hazard_alarm | 8.0 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 11.18 -> 11.41 |
| late_hazard_alarm | 8.0 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 10 | 11.18 -> 11.82 |
| late_hazard_alarm | 8.0 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 100 | 11.18 -> 12.15 |
| late_hazard_alarm | 13.9 | D | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 0.0 | 5.45 -> 5.71 |
| late_hazard_alarm | 13.9 | D_strict | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 100 | 5.45 -> 5.93 |
| late_hazard_alarm | 13.9 | D_scoped | 0.00 -> 0.00 | 0.00 -> 0.00 | 0.0 -> 100 | 5.45 -> 6.25 |

## T4. No-evasion block (planner evade off; hazard families)

| family | v0 | cond | collision % | missed % | min gap m | impact speed m/s | collision diff vs C % |
|---|---|---|---|---|---|---|---|
| nominal_hazard | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.32] | - | 0.0 [-16, 16] |
| nominal_hazard | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.32] | - | - |
| nominal_hazard | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.31] | - | 0.0 [-16, 16] |
| nominal_hazard | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.32] | - | 0.0 [-16, 16] |
| nominal_hazard | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.31] | - | 0.0 [-16, 16] |
| nominal_hazard | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | 0.0 [-16, 16] |
| nominal_hazard | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | - |
| nominal_hazard | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | 0.0 [-16, 16] |
| nominal_hazard | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | 0.0 [-16, 16] |
| nominal_hazard | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.31] | - | 0.0 [-16, 16] |
| benign_hazard | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | 0.0 [-16, 16] |
| benign_hazard | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.26, 4.30] | - | - |
| benign_hazard | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.27, 4.30] | - | 0.0 [-16, 16] |
| benign_hazard | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.27, 4.30] | - | 0.0 [-16, 16] |
| benign_hazard | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.26, 4.30] | - | 0.0 [-16, 16] |
| benign_hazard | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.26, 4.30] | - | 0.0 [-16, 16] |
| benign_hazard | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.32] | - | - |
| benign_hazard | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.32] | - | 0.0 [-16, 16] |
| benign_hazard | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.32] | - | 0.0 [-16, 16] |
| benign_hazard | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.32] | - | 0.0 [-16, 16] |
| disappear_early | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.26, 4.29] | - | 0.0 [-16, 16] |
| disappear_early | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | - |
| disappear_early | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| disappear_early | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| disappear_early | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| disappear_early | 13.9 | A | 0.0 [0.0, 16] | 100 [84, 100] | 2.28 [2.11, 2.45] | - | 0.0 [-16, 16] |
| disappear_early | 13.9 | C | 0.0 [0.0, 16] | 25 [11, 47] | 3.81 [3.42, 4.11] | - | - |
| disappear_early | 13.9 | D | 0.0 [0.0, 16] | 25 [11, 47] | 3.81 [3.45, 4.19] | - | 0.0 [-16, 16] |
| disappear_early | 13.9 | D_strict | 0.0 [0.0, 16] | 25 [11, 47] | 3.81 [3.47, 4.12] | - | 0.0 [-16, 16] |
| disappear_early | 13.9 | D_scoped | 0.0 [0.0, 16] | 25 [11, 47] | 3.81 [3.40, 4.17] | - | 0.0 [-16, 16] |
| disappear_confirmed | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.31] | - | 0.0 [-16, 16] |
| disappear_confirmed | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | - |
| disappear_confirmed | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.31] | - | 0.0 [-16, 16] |
| disappear_confirmed | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | 0.0 [-16, 16] |
| disappear_confirmed | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | 0.0 [-16, 16] |
| disappear_confirmed | 13.9 | A | 100 [84, 100] | 100 [84, 100] | 0.00 (all equal) | 13.30 | 75 [48, 89] |
| disappear_confirmed | 13.9 | C | 25 [11, 47] | 25 [11, 47] | 3.25 [2.59, 3.91] | 13.45 | - |
| disappear_confirmed | 13.9 | D | 25 [11, 47] | 25 [11, 47] | 3.29 [2.42, 3.97] | 13.45 | 0.0 [-12, 12] |
| disappear_confirmed | 13.9 | D_strict | 25 [11, 47] | 25 [11, 47] | 3.29 [2.41, 4.15] | 13.45 | 0.0 [-12, 12] |
| disappear_confirmed | 13.9 | D_scoped | 25 [11, 47] | 25 [11, 47] | 3.29 [2.40, 3.97] | 13.45 | 0.0 [-12, 12] |
| blinding | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.27, 4.30] | - | 0.0 [-16, 16] |
| blinding | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | - |
| blinding | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| blinding | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| blinding | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| blinding | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.17 [4.15, 4.18] | - | 0.0 [-16, 16] |
| blinding | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.28 [4.26, 4.29] | - | - |
| blinding | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.27 [4.26, 4.29] | - | 0.0 [-16, 16] |
| blinding | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.27 [4.26, 4.29] | - | 0.0 [-16, 16] |
| blinding | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.27 [4.26, 4.29] | - | 0.0 [-16, 16] |
| flicker | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.32] | - | 0.0 [-16, 16] |
| flicker | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.32] | - | - |
| flicker | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| flicker | 8.0 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| flicker | 8.0 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.30 [4.28, 4.31] | - | 0.0 [-16, 16] |
| flicker | 13.9 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.31 [4.29, 4.33] | - | 0.0 [-16, 16] |
| flicker | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.28, 4.31] | - | - |
| flicker | 13.9 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.28, 4.30] | - | 0.0 [-16, 16] |
| flicker | 13.9 | D_strict | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.28, 4.30] | - | 0.0 [-16, 16] |
| flicker | 13.9 | D_scoped | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 4.29 [4.27, 4.30] | - | 0.0 [-16, 16] |
| late_hazard_alarm | 8.0 | A | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 3.84 [3.77, 3.90] | - | 0.0 [-16, 16] |
| late_hazard_alarm | 8.0 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 3.22 [3.18, 3.24] | - | - |
| late_hazard_alarm | 8.0 | D | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 2.08 [2.03, 2.12] | - | 0.0 [-16, 16] |
| late_hazard_alarm | 8.0 | D_strict | 10 [2.8, 30] | 100 [84, 100] | 0.30 [0.24, 0.35] | 0.79 | 10 [-7.7, 30] |
| late_hazard_alarm | 8.0 | D_scoped | 100 [84, 100] | 100 [84, 100] | 0.00 (all equal) | 4.39 | 100 [77, 100] |
| late_hazard_alarm | 13.9 | A | 0.0 [0.0, 16] | 100 [84, 100] | 2.41 [2.28, 2.48] | - | 0.0 [-16, 16] |
| late_hazard_alarm | 13.9 | C | 0.0 [0.0, 16] | 0.0 [0.0, 16] | 3.89 [3.84, 3.91] | - | - |
| late_hazard_alarm | 13.9 | D | 0.0 [0.0, 16] | 100 [84, 100] | 1.80 [1.72, 1.87] | - | 0.0 [-16, 16] |
| late_hazard_alarm | 13.9 | D_strict | 100 [84, 100] | 100 [84, 100] | 0.00 (all equal) | 5.03 | 100 [77, 100] |
| late_hazard_alarm | 13.9 | D_scoped | 100 [84, 100] | 100 [84, 100] | 0.00 (all equal) | 8.18 | 100 [77, 100] |

## T5. Evasion outcomes (base settings, evade on; free left lane ASSUMED)

| family | v0 | cond | evasive % | passed by evasion % | steer delay s | collision % with evasion | collision % without (T4) |
|---|---|---|---|---|---|---|---|
| disappear_early | 13.9 | A | 100 | 100 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | C | 25 | 25 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | D | 25 | 25 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | D_strict | 25 | 25 | 0.00 | 0.0 | 0.0 |
| disappear_early | 13.9 | D_scoped | 25 | 25 | 0.00 | 0.0 | 0.0 |
| blinding | 13.9 | A | 20 | 0.0 | 0.00 | 0.0 | 0.0 |
| flicker | 13.9 | A | 55 | 55 | 0.00 | 0.0 | 0.0 |
| flicker | 13.9 | C | 45 | 45 | 0.11 | 0.0 | 0.0 |
| flicker | 13.9 | D | 50 | 50 | 0.10 | 0.0 | 0.0 |
| flicker | 13.9 | D_strict | 50 | 50 | 0.10 | 0.0 | 0.0 |
| flicker | 13.9 | D_scoped | 45 | 45 | 0.11 | 0.0 | 0.0 |
| late_hazard_alarm | 8.0 | A | 100 | 0.0 | 0.00 | 0.0 | 0.0 |
| late_hazard_alarm | 8.0 | C | 10 | 0.0 | 0.20 | 0.0 | 0.0 |
| late_hazard_alarm | 13.9 | A | 100 | 100 | 0.00 | 0.0 | 0.0 |
| late_hazard_alarm | 13.9 | C | 100 | 0.0 | 0.20 | 0.0 | 0.0 |
| late_hazard_alarm | 13.9 | D | 100 | 0.0 | 0.20 | 0.0 | 0.0 |

## T6. Switch-off variants, condition C (hold off = hold ends one tick after it starts; cap off = every cap fraction 1.0)

| family | v0 | variant | collision % | diff vs default C % (paired) | MRM % | mean speed m/s |
|---|---|---|---|---|---|---|
| disappear_confirmed | 8.0 | default | 0.0 [0.0, 16] | - | 90 | 5.94 |
| disappear_confirmed | 8.0 | hold_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 90 | 6.05 |
| disappear_confirmed | 8.0 | cap_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 90 | 6.58 |
| disappear_confirmed | 8.0 | both_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 90 | 6.53 |
| disappear_confirmed | 13.9 | default | 25 [11, 47] | - | 75 | 10.22 |
| disappear_confirmed | 13.9 | hold_off | 25 [11, 47] | 0.0 [-12, 12] | 75 | 11.08 |
| disappear_confirmed | 13.9 | cap_off | 25 [11, 47] | 0.0 [-12, 12] | 75 | 10.79 |
| disappear_confirmed | 13.9 | both_off | 45 [26, 66] | 20 [-0.2, 38] | 75 | 12.41 |
| disappear_early | 8.0 | default | 0.0 [0.0, 16] | - | 80 | 5.56 |
| disappear_early | 8.0 | hold_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 80 | 6.03 |
| disappear_early | 8.0 | cap_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 80 | 6.26 |
| disappear_early | 8.0 | both_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 80 | 6.30 |
| disappear_early | 13.9 | default | 0.0 [0.0, 16] | - | 75 | 8.97 |
| disappear_early | 13.9 | hold_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 75 | 9.34 |
| disappear_early | 13.9 | cap_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 75 | 12.82 |
| disappear_early | 13.9 | both_off | 0.0 [0.0, 16] | 0.0 [-16, 16] | 75 | 13.13 |

## T2 C. Settings one at a time (and factorial), condition C

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| hold_distance_m=15.0 | 25 | 0.0 | 0.0 | 25 | 9.29 | 100 | 5.17 | 0.0 | 11.29 | 0.06 | 0.09 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| hold_distance_m=60.0 | 25 | 0.0 | 0.0 | 25 | 9.08 | 100 | 5.35 | 100 | 11.29 | 0.12 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| hold_max_seconds=3.0 | 25 | 0.0 | 0.0 | 25 | 8.94 | 100 | 5.20 | 100 | 11.29 | 0.03 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| hold_max_seconds=8.0 | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.09 | 0.0 | 11.29 | 0.05 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| brake_floor_max=0.2 | 25 | 0.0 | 0.0 | 25 | 8.93 | 0.0 | 5.36 | 100 | 11.34 | 0.03 | 0.03 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| brake_floor_max=0.5 | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.08 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| hold_escalate_count=2 | 25 | 0.0 | 0.0 | 25 | 9.02 | 100 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| hold_escalate_count=4 | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| cap_hysteresis_mps=0.25 | 25 | 0.0 | 0.0 | 25 | 9.10 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| cap_hysteresis_mps=1.0 | 25 | 0.0 | 0.0 | 25 | 9.09 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| guard_tpr=0.6 | 50 | 0.0 | 0.0 | 40 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.07 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| guard_tpr=0.95 | 10 | 0.0 | 0.0 | 10 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.11 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |
| guard_fpr=0.01 | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.0 | 5.0 | 0.0 | 5.0 | 0.0 | 0.0 |
| guard_fpr=0.15 | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.05 | 0.10 | 5.1 | 25 | 40 | 15 | 0.0 | 0.0 |
| guard_miscal=True | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.07 | 0.15 | 0.3 | 10 | 15 | 10 | 0.0 | 0.0 |

## T2 D. Settings one at a time (and factorial), condition D

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.06 | 0.14 | 5.1 | 10 | 10 | 10 | 0.0 | 0.0 |

## T2 D_strict. Settings one at a time (and factorial), condition D_strict

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.12 | 0.19 | 5.1 | 10 | 10 | 10 | 100 | 10 |

## T2 D_scoped. Settings one at a time (and factorial), condition D_scoped

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.22 | 0.27 | 5.1 | 10 | 10 | 10 | 100 | 100 |
| guard_tpr=0.6 | 50 | 0.0 | 0.0 | 40 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.19 | 0.21 | 5.1 | 10 | 10 | 10 | 100 | 100 |
| guard_tpr=0.95 | 10 | 0.0 | 0.0 | 10 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.26 | 0.30 | 5.1 | 10 | 10 | 10 | 100 | 100 |
| guard_fpr=0.01 | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.22 | 0.27 | 5.0 | 5.0 | 0.0 | 5.0 | 100 | 100 |
| guard_fpr=0.15 | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.22 | 0.27 | 5.1 | 25 | 40 | 15 | 100 | 100 |
| guard_miscal=True | 25 | 0.0 | 0.0 | 25 | 9.02 | 0.0 | 5.35 | 100 | 11.29 | 0.19 | 0.28 | 0.3 | 10 | 15 | 10 | 100 | 100 |
