# Switch-off block re-run (2026-12-10, after audit S2 finding H1)

| family | v0 | variant | collision % [95% CI] | diff vs default C % (paired) | holds started per run | takeover % | MRM % | mean speed m/s |
|---|---|---|---|---|---|---|---|---|
| disappear_confirmed | 13.9 | default (hold and caps) | 20 [15, 26] | - | 1.40 | 6.0 | 80 | 9.99 |
| disappear_confirmed | 13.9 | hold OFF (no hold ever starts), caps on | 20 [15, 26] | 0.0 [-1.5, 1.5] | 0.00 | 3.5 | 80 | 10.84 |
| disappear_confirmed | 13.9 | caps OFF (all fractions 1.0), hold on | 28 [22, 35] | 8.0 [4.1, 12] | 1.40 | 3.5 | 80 | 10.90 |
| disappear_confirmed | 13.9 | hold OFF and caps OFF | 97 [94, 99] | 77 [70, 82] | 0.00 | 3.5 | 80 | 12.91 |
| disappear_confirmed | 13.9 | legacy hold_distance_m 0.001 (hold restarts while the alarm lasts) | 20 [15, 26] | 0.0 [-1.5, 1.5] | 38.62 | 74 | 80 | 10.83 |
| disappear_confirmed | 13.9 | legacy hold_distance_m 0.001 and caps OFF | 58 [51, 65] | 38 [31, 44] | 38.62 | 74 | 80 | 12.53 |
| disappear_confirmed | 8.0 | default (hold and caps) | 0.0 [0.0, 1.9] | - | 1.56 | 79 | 86 | 5.86 |
| disappear_confirmed | 8.0 | hold OFF (no hold ever starts), caps on | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.00 | 1.5 | 86 | 6.01 |
| disappear_confirmed | 8.0 | caps OFF (all fractions 1.0), hold on | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 1.56 | 6.5 | 86 | 6.59 |
| disappear_confirmed | 8.0 | hold OFF and caps OFF | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.00 | 1.5 | 86 | 6.46 |
| disappear_confirmed | 8.0 | legacy hold_distance_m 0.001 (hold restarts while the alarm lasts) | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 43.20 | 80 | 86 | 6.01 |
| disappear_confirmed | 8.0 | legacy hold_distance_m 0.001 and caps OFF | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 43.20 | 80 | 86 | 6.42 |
| disappear_early | 13.9 | default (hold and caps) | 0.0 [0.0, 1.9] | - | 2.06 | 70 | 78 | 9.01 |
| disappear_early | 13.9 | hold OFF (no hold ever starts), caps on | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.00 | 2.0 | 78 | 9.27 |
| disappear_early | 13.9 | caps OFF (all fractions 1.0), hold on | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 2.06 | 70 | 78 | 12.81 |
| disappear_early | 13.9 | hold OFF and caps OFF | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.00 | 2.0 | 78 | 13.13 |
| disappear_early | 13.9 | legacy hold_distance_m 0.001 (hold restarts while the alarm lasts) | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 51.17 | 71 | 78 | 9.27 |
| disappear_early | 13.9 | legacy hold_distance_m 0.001 and caps OFF | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 51.17 | 71 | 78 | 13.11 |
| disappear_early | 8.0 | default (hold and caps) | 0.0 [0.0, 1.9] | - | 1.49 | 77 | 80 | 5.51 |
| disappear_early | 8.0 | hold OFF (no hold ever starts), caps on | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.00 | 3.0 | 80 | 5.87 |
| disappear_early | 8.0 | caps OFF (all fractions 1.0), hold on | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 1.50 | 3.0 | 80 | 6.16 |
| disappear_early | 8.0 | hold OFF and caps OFF | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 0.00 | 3.0 | 80 | 6.20 |
| disappear_early | 8.0 | legacy hold_distance_m 0.001 (hold restarts while the alarm lasts) | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 55.67 | 78 | 80 | 5.87 |
| disappear_early | 8.0 | legacy hold_distance_m 0.001 and caps OFF | 0.0 [0.0, 1.9] | 0.0 [-1.9, 1.9] | 55.67 | 78 | 80 | 6.17 |

regression check: 36 cells compared, 0 differences
