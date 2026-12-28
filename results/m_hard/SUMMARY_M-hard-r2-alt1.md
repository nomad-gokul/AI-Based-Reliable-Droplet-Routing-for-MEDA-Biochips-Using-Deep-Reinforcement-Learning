### Track M-hard-r2-alt1

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning, CBS limit 5. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Joint-on-time, CBS limit 5 | 76.0 % | +4.5 [+2.0, +7.5] | - | 0.977 [0.963, 0.989] |
| Joint planning, CBS limit 5 | 71.5 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Sequential reshaping (ours) | 35.5 % | -36.0 [-43.5, -28.5] | - | 1.052 [1.020, 1.086] |
| Health-aware A* (sequential) | 6.5 % | -65.0 [-72.0, -58.0] | - | 1.124 [0.970, 1.370] |

Tiers: k2_b0.10 easy, k2_b0.12 easy, k3_b0.10 medium, k3_b0.12 medium

On time per setting :

| setting | Health-aware A* (sequential) | Sequential reshaping (ours) | Joint planning, CBS limit 5 | Joint-on-time, CBS limit 5 |
|---|---|---|---|---|
| k2_b0.10 | 20.0 | 64.0 | 91.0 | 91.0 |
| k2_b0.12 | 22.0 | 67.0 | 91.0 | 91.0 |
| k3_b0.10 | 6.0 | 38.0 | 72.0 | 78.0 |
| k3_b0.12 | 7.0 | 33.0 | 71.0 | 74.0 |

Mean over all settings, against joint planning (95 % paired CI):

- Health-aware A* (sequential): 13.8 %, -67.5 [-72.0, -62.8]
- Sequential reshaping (ours): 50.5 %, -30.8 [-35.8, -26.0]
- Joint planning, CBS limit 5: 81.2 %, +0.0 [+0.0, +0.0]
- Joint-on-time, CBS limit 5: 83.5 %, +2.3 [+0.8, +4.0]
