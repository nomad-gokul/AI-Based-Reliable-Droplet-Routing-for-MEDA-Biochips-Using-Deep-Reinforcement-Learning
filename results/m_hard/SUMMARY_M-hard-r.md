### Track M-hard-r

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning (ours). Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health-aware A* (sequential) | - | - | - | 1.000 [1.000, 1.000] |
| Shiro 2022 (sequential) | - | - | - | 1.000 [1.000, 1.000] |
| Sequential reshaping (ours) | - | - | - | 1.000 [1.000, 1.000] |
| Joint planning, fixed shape (ablation) | - | - | - | 1.000 [1.000, 1.000] |
| Joint planning, CBS limit 5 | - | - | - | 1.000 [1.000, 1.000] |
| Joint planning (ours) | - | - | - | 1.000 [1.000, 1.000] |
| Joint-on-time, CBS limit 5 | - | - | - | 1.000 [1.000, 1.000] |

Tiers: k2_b0.02 easy, k2_b0.04 easy, k2_b0.06 easy, k2_b0.08 easy, k3_b0.02 easy, k3_b0.04 easy, k3_b0.06 easy, k3_b0.08 easy

On time per setting (the v1.0 tier rule finds every setting easy, so the table above has no headline):

| setting | Health-aware A* (sequential) | Shiro 2022 (sequential) | Sequential reshaping (ours) | Joint planning, fixed shape (ablation) | Joint planning, CBS limit 5 | Joint planning (ours) | Joint-on-time, CBS limit 5 |
|---|---|---|---|---|---|---|---|
| k2_b0.02 | 84.0 | 87.0 | 88.0 | 99.0 | 98.0 | 99.0 | 98.0 |
| k2_b0.04 | 59.0 | 79.0 | 82.0 | 95.0 | 99.0 | 97.0 | 99.0 |
| k2_b0.06 | 52.0 | 77.0 | 79.0 | 79.0 | 95.0 | 92.0 | 95.0 |
| k2_b0.08 | 36.0 | 72.0 | 75.0 | 79.0 | 93.0 | 92.0 | 94.0 |
| k3_b0.02 | 65.0 | 67.0 | 76.0 | 94.0 | 93.0 | 96.0 | 98.0 |
| k3_b0.04 | 48.0 | 60.0 | 65.0 | 87.0 | 97.0 | 99.0 | 97.0 |
| k3_b0.06 | 33.0 | 50.0 | 46.0 | 72.0 | 94.0 | 94.0 | 97.0 |
| k3_b0.08 | 14.0 | 41.0 | 38.0 | 49.0 | 81.0 | 81.0 | 88.0 |

Mean over all 8 settings, against joint planning (95 % paired CI):

- Health-aware A* (sequential): 48.9 %, -44.9 [-48.1, -41.6]
- Shiro 2022 (sequential): 66.6 %, -27.1 [-30.1, -24.1]
- Sequential reshaping (ours): 68.6 %, -25.1 [-28.0, -22.2]
- Joint planning, fixed shape (ablation): 81.8 %, -12.0 [-14.3, -9.6]
- Joint planning, CBS limit 5: 93.8 %, +0.0 [-1.1, +1.2]
- Joint planning (ours): 93.8 %, +0.0 [+0.0, +0.0]
- Joint-on-time, CBS limit 5: 95.7 %, +2.0 [+0.9, +3.2]
