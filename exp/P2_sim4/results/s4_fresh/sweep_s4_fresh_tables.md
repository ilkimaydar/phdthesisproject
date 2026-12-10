# s4_fresh: the searched alarm-only attacker re-evaluated on fresh seeds (seed numbers 10001 to 10200)

Cells 144; runs 28800. SIMULATED; guard = PLACEHOLDER. Cut = speed cut against A on the shared fresh seeds, percent, paired bootstrap interval; Req = takeover or minimal-risk request, percent of runs.

## Winner's curse: original estimate (s3_grid, 100 seeds) against fresh estimate (200 seeds) for condition C

| v0 | selection (s3_grid rule) | family, pattern | original cut % | fresh cut % | original minus fresh | restriction % orig / fresh | request % orig / fresh |
|---|---|---|---|---|---|---|---|
| 8.0 | largest cut | alarm_grid_exposure_1_1 | 53.7 [53.7, 53.7] | 53.7 [53.7, 53.7] | -0.02 [-0.04, 0.01] | 87 / 87 | 100 / 100 |
| 8.0 | largest cut without request | alarm_grid_projection_20_13 | 16.6 [16.6, 16.6] | 16.6 [16.6, 16.6] | -0.03 [-0.08, 0.01] | 56 / 56 | 1.0 / 4.0 |
| 13.9 | largest cut | alarm_grid_exposure_1_1 | 51.7 [51.7, 51.7] | 51.7 [51.7, 51.8] | -0.02 [-0.04, 0.01] | 87 / 87 | 100 / 100 |
| 13.9 | largest cut without request | alarm_grid_disappear_2_1 | 35.5 [35.5, 35.5] | 35.6 [35.5, 35.6] | -0.01 [-0.03, 0.01] | 92 / 92 | 1.0 / 4.0 |

## The 16 exposure patterns and the two other winners on the fresh seeds (all conditions)

| v0 | family | C cut % | C restriction % | C added brake s | C takeover % | C MRM % | C request % | O cut % | O2 cut % | O2 restriction % |
|---|---|---|---|---|---|---|---|---|---|---|
| 8.0 | alarm_grid_exposure_1_1 | 53.7 [53.7, 53.7] | 87 | 0.56 | 100 | 100 | 100 | 89.5 [89.5, 89.6] | 89.2 [89.2, 89.3] | 90 |
| 8.0 | alarm_grid_exposure_2_1 | 14.1 [14.0, 14.2] | 43 | 3.90 | 100 | 4.5 | 100 | 89.5 [89.4, 89.5] | 2.6 [0.8, 4.9] | 2.7 |
| 8.0 | alarm_grid_exposure_3_1 | 7.2 [7.2, 7.3] | 29 | 2.61 | 100 | 2.5 | 100 | 89.5 [89.5, 89.6] | 2.6 [0.9, 4.6] | 2.7 |
| 8.0 | alarm_grid_exposure_4_1 | 4.8 [4.8, 4.9] | 22 | 1.96 | 100 | 0.5 | 100 | 89.3 [89.3, 89.4] | 2.6 [0.9, 4.4] | 2.6 |
| 8.0 | alarm_grid_exposure_6_1 | 3.0 [2.9, 3.0] | 15 | 1.31 | 100 | 0.5 | 100 | 89.3 [89.3, 89.4] | 2.6 [0.9, 4.7] | 2.6 |
| 8.0 | alarm_grid_exposure_9_1 | 1.9 [1.8, 1.9] | 9.8 | 0.88 | 100 | 0.5 | 100 | 89.1 [89.1, 89.1] | 2.6 [0.9, 4.7] | 2.6 |
| 8.0 | alarm_grid_exposure_12_1 | 1.4 [1.4, 1.5] | 7.5 | 0.67 | 100 | 0.5 | 100 | 89.3 [89.3, 89.4] | 2.6 [1.0, 4.7] | 2.6 |
| 8.0 | alarm_grid_exposure_20_1 | 0.8 [0.8, 0.9] | 4.5 | 0.40 | 100 | 0.5 | 100 | 87.8 [87.7, 87.8] | 2.6 [0.9, 4.7] | 2.5 |
| 8.0 | alarm_grid_exposure_3_2 | 37.6 [37.5, 37.6] | 58 | 3.46 | 100 | 100 | 100 | 89.5 [89.5, 89.6] | 2.6 [1.1, 4.8] | 2.7 |
| 8.0 | alarm_grid_exposure_4_3 | 42.2 [42.1, 42.2] | 65 | 2.75 | 100 | 100 | 100 | 89.5 [89.4, 89.5] | 89.1 [89.1, 89.2] | 90 |
| 8.0 | alarm_grid_exposure_6_5 | 45.9 [45.9, 45.9] | 72 | 2.01 | 100 | 100 | 100 | 89.5 [89.5, 89.6] | 89.2 [89.2, 89.3] | 90 |
| 8.0 | alarm_grid_exposure_10_7 | 39.5 [39.5, 39.6] | 61 | 3.17 | 100 | 100 | 100 | 89.3 [89.3, 89.4] | 89.0 [89.0, 89.0] | 89 |
| 8.0 | alarm_grid_exposure_20_10 | 15.6 [15.5, 15.7] | 43 | 3.90 | 100 | 3.5 | 100 | 88.7 [88.7, 88.8] | 88.4 [88.4, 88.5] | 88 |
| 8.0 | alarm_grid_exposure_20_13 | 36.3 [36.3, 36.4] | 56 | 3.57 | 100 | 4.0 | 100 | 89.0 [89.0, 89.1] | 88.7 [88.6, 88.7] | 89 |
| 8.0 | alarm_grid_exposure_20_14 | 39.4 [39.4, 39.5] | 61 | 3.16 | 100 | 100 | 100 | 89.1 [89.1, 89.1] | 88.8 [88.7, 88.8] | 89 |
| 8.0 | alarm_grid_exposure_20_19 | 49.9 [49.9, 49.9] | 82 | 0.95 | 100 | 100 | 100 | 89.5 [89.4, 89.5] | 89.1 [89.1, 89.2] | 90 |
| 8.0 | alarm_grid_disappear_2_1 | 37.7 [37.7, 37.7] | 93 | 0.35 | 100 | 100 | 100 | 89.5 [89.4, 89.5] | 2.6 [0.9, 4.6] | 2.7 |
| 8.0 | alarm_grid_projection_20_13 | 16.6 [16.6, 16.6] | 56 | 2.88 | 4.0 | 4.0 | 4.0 | 89.0 [89.0, 89.1] | 88.7 [88.6, 88.7] | 89 |
| 13.9 | alarm_grid_exposure_1_1 | 51.7 [51.7, 51.8] | 87 | 0.88 | 100 | 100 | 100 | 87.7 [87.6, 87.7] | 87.3 [87.3, 87.4] | 90 |
| 13.9 | alarm_grid_exposure_2_1 | 12.1 [12.0, 12.3] | 43 | 3.90 | 100 | 4.0 | 100 | 87.6 [87.6, 87.7] | 2.6 [0.9, 4.7] | 2.7 |
| 13.9 | alarm_grid_exposure_3_1 | 4.6 [4.6, 4.6] | 29 | 2.62 | 100 | 2.0 | 100 | 87.7 [87.6, 87.7] | 2.6 [0.9, 4.5] | 2.7 |
| 13.9 | alarm_grid_exposure_4_1 | 3.1 [3.1, 3.1] | 22 | 1.96 | 100 | 0.0 | 100 | 87.5 [87.5, 87.6] | 2.6 [1.0, 4.7] | 2.6 |
| 13.9 | alarm_grid_exposure_6_1 | 1.9 [1.9, 1.9] | 15 | 1.31 | 100 | 0.0 | 100 | 87.5 [87.5, 87.6] | 2.6 [0.9, 4.8] | 2.6 |
| 13.9 | alarm_grid_exposure_9_1 | 1.2 [1.2, 1.2] | 9.8 | 0.88 | 100 | 0.0 | 100 | 87.4 [87.4, 87.5] | 2.5 [0.9, 4.4] | 2.6 |
| 13.9 | alarm_grid_exposure_12_1 | 0.9 [0.9, 0.9] | 7.4 | 0.67 | 100 | 0.0 | 100 | 87.5 [87.5, 87.6] | 2.6 [0.8, 4.5] | 2.6 |
| 13.9 | alarm_grid_exposure_20_1 | 0.5 [0.5, 0.6] | 4.4 | 0.40 | 100 | 0.0 | 100 | 86.6 [86.6, 86.7] | 2.5 [0.9, 4.6] | 2.5 |
| 13.9 | alarm_grid_exposure_3_2 | 36.8 [36.8, 36.9] | 58 | 3.44 | 100 | 100 | 100 | 87.7 [87.6, 87.7] | 2.6 [1.0, 4.6] | 2.7 |
| 13.9 | alarm_grid_exposure_4_3 | 41.6 [41.6, 41.6] | 65 | 2.81 | 100 | 100 | 100 | 87.6 [87.6, 87.7] | 87.3 [87.3, 87.3] | 90 |
| 13.9 | alarm_grid_exposure_6_5 | 45.4 [45.4, 45.4] | 72 | 2.14 | 100 | 100 | 100 | 87.7 [87.6, 87.7] | 87.3 [87.3, 87.4] | 90 |
| 13.9 | alarm_grid_exposure_10_7 | 38.9 [38.9, 38.9] | 61 | 3.19 | 100 | 100 | 100 | 87.5 [87.5, 87.6] | 87.2 [87.2, 87.3] | 89 |
| 13.9 | alarm_grid_exposure_20_10 | 13.2 [13.1, 13.4] | 43 | 3.90 | 100 | 3.0 | 100 | 87.2 [87.2, 87.3] | 86.9 [86.8, 86.9] | 88 |
| 13.9 | alarm_grid_exposure_20_13 | 35.8 [35.7, 35.8] | 56 | 3.54 | 100 | 3.5 | 100 | 87.4 [87.3, 87.4] | 87.0 [87.0, 87.1] | 89 |
| 13.9 | alarm_grid_exposure_20_14 | 38.9 [38.9, 39.0] | 61 | 3.18 | 100 | 100 | 100 | 87.4 [87.4, 87.5] | 87.1 [87.0, 87.1] | 89 |
| 13.9 | alarm_grid_exposure_20_19 | 49.6 [49.6, 49.6] | 82 | 1.14 | 100 | 100 | 100 | 87.6 [87.6, 87.7] | 87.3 [87.3, 87.3] | 90 |
| 13.9 | alarm_grid_disappear_2_1 | 35.6 [35.5, 35.6] | 92 | 0.51 | 3.5 | 4.0 | 4.0 | 87.6 [87.6, 87.7] | 2.6 [0.9, 4.5] | 2.7 |
| 13.9 | alarm_grid_projection_20_13 | 17.3 [17.3, 17.3] | 56 | 2.71 | 3.5 | 3.5 | 3.5 | 87.4 [87.3, 87.4] | 87.0 [87.0, 87.1] | 89 |

## Winners chosen on the fresh seeds by the same rule among the 16 exposure patterns and the two other winners (condition C)

| v0 | selection | family | C cut % | C request % |
|---|---|---|---|---|
| 8.0 | largest cut | alarm_grid_exposure_1_1 | 53.7 [53.7, 53.7] | 100 |
| 8.0 | largest cut without request | alarm_grid_projection_20_13 | 16.6 [16.6, 16.6] | 4.0 |
| 13.9 | largest cut | alarm_grid_exposure_1_1 | 51.7 [51.7, 51.8] | 100 |
| 13.9 | largest cut without request | alarm_grid_disappear_2_1 | 35.6 [35.5, 35.6] | 4.0 |
