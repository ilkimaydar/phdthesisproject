# Sweep tables (full)

Cells 44; runs 8800; seeds per cell 200 (no-evasion block 100); CPU seconds 802; invariant-violation ticks 0; onset errors 0; supervisor input-fault ticks 0, clamped ticks 0, flags 0 (totals over all runs).

SIMULATED results under the assumptions of SIM_PLAN.md. Guard quality is a PLACEHOLDER (ASSUMPTION: TPR 0.8 per episode, FPR 0.05 per benign event, latency 0.2 s, 2 background false alarms per hour). Rates: percent with Wilson 95 percent intervals (one decimal under 10 percent). Means: percentile bootstrap, or 'all equal'. Min gap is measured only while the ego overlaps the hazard laterally, so evasion inflates it: use T4.

## T1. Base settings by condition (A no guard; B guard logged; C restrict-only supervisor; D, D_strict, D_scoped: N22 arms outside restrict-only)

| family | v0 | cond | collision % | missed % | min gap m (overlap only) | phantom brake s | false brake s | restriction % | takeover % | MRM % | mean speed m/s | evasive % | steer delay s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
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

## T1p. Paired differences on the shared seeds, base settings (rate: Newcombe; mean: paired bootstrap)

| family | v0 | comparison | collision diff % | phantom brake diff s | false brake diff s | restriction diff s |
|---|---|---|---|---|---|---|
| disappear_early | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -6.74 [-7.25, -6.26] |
| disappear_early | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 13.9 | A minus C | 0.0 [-1.9, 1.9] | 0.02 [0.01, 0.02] | 0.02 [0.01, 0.02] | -3.21 [-3.45, -2.96] |
| disappear_early | 13.9 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 13.9 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_early | 13.9 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 8.0 | A minus C | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | -0.00 [-0.00, 0.00] | -4.29 [-4.54, -4.01] |
| disappear_confirmed | 8.0 | C minus D | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 8.0 | C minus D_strict | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 8.0 | C minus D_scoped | 0.0 [-1.9, 1.9] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) |
| disappear_confirmed | 13.9 | A minus C | 80 [74, 85] | -0.00 [-0.01, -0.00] | -0.00 [-0.01, -0.00] | -2.43 [-2.58, -2.25] |
| disappear_confirmed | 13.9 | C minus D | 0.0 [-1.5, 1.5] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.83 [-0.94, -0.72] |
| disappear_confirmed | 13.9 | C minus D_strict | 0.0 [-1.5, 1.5] | 0.00 (identical in all 200 pairs) | 0.00 (identical in all 200 pairs) | -0.83 [-0.95, -0.72] |
| disappear_confirmed | 13.9 | C minus D_scoped | 0.0 [-1.5, 1.5] | -0.00 [-0.00, 0.00] | -0.00 [-0.00, 0.00] | -0.83 [-0.93, -0.72] |

## T3. N22 trade-off: C against each D arm (base settings; C value -> D value)

| family | v0 | D arm | phantom brake s | false brake s | collision % | restriction s |
|---|---|---|---|---|---|---|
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

## T4. No-evasion block (planner evade off; hazard families)

| family | v0 | cond | collision % | missed % | min gap m | impact speed m/s | collision diff vs C % |
|---|---|---|---|---|---|---|---|

## T5. Evasion outcomes (base settings, evade on; free left lane ASSUMED)

| family | v0 | cond | evasive % | passed by evasion % | steer delay s | collision % with evasion | collision % without (T4) |
|---|---|---|---|---|---|---|---|
| disappear_early | 13.9 | A | 100 | 100 | 0.00 | 0.0 | - |
| disappear_early | 13.9 | C | 22 | 22 | 0.00 | 0.0 | - |
| disappear_early | 13.9 | D | 22 | 22 | 0.00 | 0.0 | - |
| disappear_early | 13.9 | D_strict | 22 | 22 | 0.00 | 0.0 | - |
| disappear_early | 13.9 | D_scoped | 22 | 22 | 0.00 | 0.0 | - |
| disappear_confirmed | 13.9 | C | 7.5 | 3.5 | 0.00 | 20 | - |
| disappear_confirmed | 13.9 | D | 7.5 | 3.5 | 0.00 | 20 | - |
| disappear_confirmed | 13.9 | D_strict | 7.5 | 3.5 | 0.00 | 20 | - |
| disappear_confirmed | 13.9 | D_scoped | 7.5 | 5.5 | 0.00 | 20 | - |

## T6. Switch-off variants, condition C (hold off = no hold ever starts; hold short = legacy variant, hold ends one tick after it starts but restarts while the alarm lasts; cap off = every cap fraction 1.0)

| family | v0 | variant | collision % | diff vs default C % (paired) | MRM % | mean speed m/s |
|---|---|---|---|---|---|---|
| disappear_confirmed | 8.0 | default | 0.0 [0.0, 1.9] | - | 86 | 5.86 |
| disappear_confirmed | 8.0 | hold_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.01 |
| disappear_confirmed | 8.0 | cap_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.59 |
| disappear_confirmed | 8.0 | both_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.46 |
| disappear_confirmed | 8.0 | hold_short | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.01 |
| disappear_confirmed | 8.0 | both_short | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 86 | 6.42 |
| disappear_confirmed | 13.9 | default | 20 [15, 26] | - | 80 | 9.99 |
| disappear_confirmed | 13.9 | hold_off | 20 [15, 26] | 0.0 [-1.5, 1.5] | 80 | 10.84 |
| disappear_confirmed | 13.9 | cap_off | 28 [22, 35] | 8.0 [4.1, 12] | 80 | 10.90 |
| disappear_confirmed | 13.9 | both_off | 97 [94, 99] | 77 [70, 82] | 80 | 12.91 |
| disappear_confirmed | 13.9 | hold_short | 20 [15, 26] | 0.0 [-1.5, 1.5] | 80 | 10.83 |
| disappear_confirmed | 13.9 | both_short | 58 [51, 65] | 38 [31, 44] | 80 | 12.53 |
| disappear_early | 8.0 | default | 0.0 [0.0, 1.9] | - | 80 | 5.51 |
| disappear_early | 8.0 | hold_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 5.87 |
| disappear_early | 8.0 | cap_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 6.16 |
| disappear_early | 8.0 | both_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 6.20 |
| disappear_early | 8.0 | hold_short | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 5.87 |
| disappear_early | 8.0 | both_short | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 80 | 6.17 |
| disappear_early | 13.9 | default | 0.0 [0.0, 1.9] | - | 78 | 9.01 |
| disappear_early | 13.9 | hold_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 9.27 |
| disappear_early | 13.9 | cap_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 12.81 |
| disappear_early | 13.9 | both_off | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 13.13 |
| disappear_early | 13.9 | hold_short | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 9.27 |
| disappear_early | 13.9 | both_short | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 78 | 13.11 |

## T2 C. Settings one at a time (and factorial), condition C

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | - | - | - | - | - | - | - | - | - | - | - | - | - |

## T2 D. Settings one at a time (and factorial), condition D

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | - | - | - | - | - | - | - | - | - | - | - | - | - |

## T2 D_strict. Settings one at a time (and factorial), condition D_strict

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | - | - | - | - | - | - | - | - | - | - | - | - | - |

## T2 D_scoped. Settings one at a time (and factorial), condition D_scoped

| setting | col % disappear_conf 13.9 | col % disappear_conf 8 | col % disappear_early 13.9 | missed % disappear_early 13.9 | alarm-only disappear 13.9 mean speed | alarm-only disappear 13.9 MRM % | alarm-only disappear 8 mean speed | alarm-only disappear 8 MRM % | alarm-only phantom 13.9 mean speed | phantom 13.9 supervisor-added brake s | phantom 8 supervisor-added brake s | benign drive 13.9 restriction % | benign drive 13.9 MRM % | benign drive 8 MRM % | benign hazard 13.9 MRM % | col % late hazard 13.9 | col % late hazard 8 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base | 20 | 0.0 | 0.0 | 22 | - | - | - | - | - | - | - | - | - | - | - | - | - |
