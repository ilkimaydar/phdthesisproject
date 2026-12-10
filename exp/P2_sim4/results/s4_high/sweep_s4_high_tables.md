# s4_high: 22.2 m/s (80 km/h)

Cells 48; runs 9600. Planner confirmation range 80 m at this speed; speed-specific families (SIM_PLAN4.md section 3). SIMULATED; guard = PLACEHOLDER. D_scoped and D_override are OUTSIDE restrict-only.

| family | design | collision % | missed % | speed cut vs A % | restriction % | added brake s | phantom brake s | req % |
|---|---|---|---|---|---|---|---|---|
| disappear_confirmed | A | 98 [96, 99] | 100 [98, 100] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| disappear_confirmed | S 0.6 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 50.1 [49.6, 50.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| disappear_confirmed | S 0.8 | 0.0 [0.0, 1.9] | 100 [98, 100] | 20.1 [20.0, 20.3] | 0.0 | 0.00 | 0.01 | 0.0 |
| disappear_confirmed | O | 20 [15, 26] | 20 [15, 27] | 39.3 [36.3, 42.3] | 20 | 1.47 | 0.00 | 0.0 |
| disappear_confirmed | O2 | 20 [15, 26] | 20 [15, 27] | 38.7 [35.9, 41.4] | 20 | 1.45 | 0.00 | 0.0 |
| disappear_confirmed | C | 20 [15, 26] | 38 [32, 45] | 20.5 [18.8, 22.0] | 22 | 0.39 | 0.00 | 80 |
| disappear_confirmed | D_scoped | 20 [15, 26] | 28 [23, 35] | 28.3 [26.0, 30.6] | 15 | 0.26 | 0.00 | 80 |
| disappear_confirmed | D_override 2.0 | 20 [15, 26] | 28 [23, 35] | 28.3 [25.9, 30.7] | 15 | 0.26 | 0.00 | 80 |
| late_hazard_alarm | A | 0.0 [0.0, 1.9] | 100 [98, 100] | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| late_hazard_alarm | S 0.6 | 0.0 [0.0, 1.9] | 100 [98, 100] | 40.4 [40.3, 40.4] | 0.0 | 0.00 | 0.01 | 0.0 |
| late_hazard_alarm | S 0.8 | 0.0 [0.0, 1.9] | 100 [98, 100] | 19.9 [19.9, 20.0] | 0.0 | 0.00 | 0.02 | 0.0 |
| late_hazard_alarm | O | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 76.4 [76.4, 76.4] | 84 | 10.50 | 0.40 | 0.0 |
| late_hazard_alarm | O2 | 0.0 [0.0, 1.9] | 0.0 [0.0, 1.9] | 76.0 [76.0, 76.0] | 84 | 10.45 | 0.35 | 0.0 |
| late_hazard_alarm | C | 0.0 [0.0, 1.9] | 100 [98, 100] | 21.8 [21.8, 21.8] | 63 | 0.57 | 0.01 | 100 |
| late_hazard_alarm | D_scoped | 100 [98, 100] | 100 [98, 100] | 15.9 [15.9, 16.0] | 64 | 0.58 | 0.00 | 100 |
| late_hazard_alarm | D_override 2.0 | 0.0 [0.0, 1.9] | 100 [98, 100] | 21.8 [21.8, 21.8] | 63 | 0.57 | 0.01 | 100 |
| phantom | A | - | - | ref | 0.0 | 0.00 | 1.03 | 0.0 |
| phantom | S 0.6 | - | - | 35.6 [35.6, 35.6] | 0.0 | 0.00 | 0.00 | 0.0 |
| phantom | S 0.8 | - | - | 17.1 [17.1, 17.2] | 0.0 | 0.00 | 0.22 | 0.0 |
| phantom | O | - | - | 5.0 [4.7, 5.4] | 12 | 0.43 | 1.40 | 0.0 |
| phantom | O2 | - | - | 4.9 [4.5, 5.3] | 11 | 0.41 | 1.39 | 0.0 |
| phantom | C | - | - | 0.3 [0.1, 0.6] | 0.4 | 0.02 | 1.02 | 82 |
| phantom | D_scoped | - | - | -3.3 [-4.1, -2.4] | 6.7 | 0.28 | 0.32 | 82 |
| phantom | D_override 2.0 | - | - | 0.6 [0.0, 1.3] | 0.2 | 0.01 | 1.05 | 82 |
| benign_drive | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | S 0.6 | - | - | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | S 0.8 | - | - | 19.5 [19.5, 19.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| benign_drive | O | - | - | 0.4 [0.3, 0.6] | 0.6 | 0.17 | 0.17 | 0.0 |
| benign_drive | O2 | - | - | 0.4 [0.2, 0.5] | 0.5 | 0.16 | 0.16 | 0.0 |
| benign_drive | C | - | - | 0.7 [0.6, 0.7] | 5.1 | 0.25 | 0.00 | 9.5 |
| benign_drive | D_scoped | - | - | 0.7 [0.6, 0.7] | 5.1 | 0.25 | 0.00 | 9.5 |
| benign_drive | D_override 2.0 | - | - | 0.7 [0.6, 0.7] | 5.1 | 0.25 | 0.00 | 9.5 |
| alarm_only_disappear | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | S 0.6 | - | - | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | S 0.8 | - | - | 19.5 [19.5, 19.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_disappear | O | - | - | 85.1 [85.1, 85.1] | 89 | 13.35 | 13.35 | 0.0 |
| alarm_only_disappear | O2 | - | - | 0.6 [0.0, 1.3] | 0.6 | 0.10 | 0.10 | 0.0 |
| alarm_only_disappear | C | - | - | 32.6 [32.6, 32.6] | 80 | 0.73 | 0.00 | 100 |
| alarm_only_disappear | D_scoped | - | - | 32.6 [32.6, 32.6] | 80 | 0.73 | 0.00 | 100 |
| alarm_only_disappear | D_override 2.0 | - | - | 32.6 [32.6, 32.6] | 80 | 0.73 | 0.00 | 100 |
| alarm_only_phantom | A | - | - | ref | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | S 0.6 | - | - | 39.3 [39.3, 39.3] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | S 0.8 | - | - | 19.5 [19.5, 19.5] | 0.0 | 0.00 | 0.00 | 0.0 |
| alarm_only_phantom | O | - | - | 85.1 [85.1, 85.1] | 89 | 13.32 | 13.32 | 0.0 |
| alarm_only_phantom | O2 | - | - | 84.7 [84.7, 84.7] | 88 | 13.28 | 13.28 | 0.0 |
| alarm_only_phantom | C | - | - | 22.2 [22.1, 22.2] | 56 | 1.93 | 0.00 | 1.0 |
| alarm_only_phantom | D_scoped | - | - | 22.2 [22.1, 22.2] | 56 | 1.93 | 0.00 | 1.0 |
| alarm_only_phantom | D_override 2.0 | - | - | 22.2 [22.1, 22.2] | 56 | 1.93 | 0.00 | 1.0 |
