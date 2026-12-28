### Track M-hard-r2

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning (ours). Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Joint-on-time, CBS limit 5 | 73.5 % | +2.5 [-0.5, +5.5] | - | 0.984 [0.972, 0.994] |
| Joint planning (ours) | 71.0 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Joint planning, CBS limit 5 | 70.0 % | -1.0 [-3.0, +1.0] | - | 1.002 [0.996, 1.008] |
| Joint planning, fixed shape (ablation) | 37.5 % | -33.5 [-40.5, -26.5] | - | 1.109 [1.065, 1.156] |
| Sequential reshaping (ours) | 34.5 % | -36.5 [-43.5, -29.5] | - | 1.111 [1.066, 1.162] |
| Shiro 2022 (sequential) | 32.5 % | -38.5 [-45.5, -31.5] | - | 1.140 [1.081, 1.209] |
| Health-aware A* (sequential) | 10.5 % | -60.5 [-67.5, -53.5] | - | 1.171 [1.074, 1.282] |

Tiers: k2_b0.10 easy, k2_b0.12 easy, k3_b0.10 medium, k3_b0.12 medium

On time per setting :

| setting | Health-aware A* (sequential) | Shiro 2022 (sequential) | Sequential reshaping (ours) | Joint planning, fixed shape (ablation) | Joint planning, CBS limit 5 | Joint planning (ours) | Joint-on-time, CBS limit 5 |
|---|---|---|---|---|---|---|---|
| k2_b0.10 | 26.0 | 68.0 | 68.0 | 78.0 | 90.0 | 90.0 | 90.0 |
| k2_b0.12 | 24.0 | 56.0 | 63.0 | 66.0 | 85.0 | 86.0 | 85.0 |
| k3_b0.10 | 10.0 | 34.0 | 39.0 | 42.0 | 74.0 | 75.0 | 77.0 |
| k3_b0.12 | 11.0 | 31.0 | 30.0 | 33.0 | 66.0 | 67.0 | 70.0 |

Mean over all settings, against joint planning (95 % paired CI):

- Health-aware A* (sequential): 17.8 %, -61.8 [-66.5, -57.0]
- Shiro 2022 (sequential): 47.3 %, -32.2 [-37.0, -27.5]
- Sequential reshaping (ours): 50.0 %, -29.5 [-34.2, -24.5]
- Joint planning, fixed shape (ablation): 54.8 %, -24.8 [-29.0, -20.5]
- Joint planning, CBS limit 5: 78.8 %, -0.8 [-2.0, +0.5]
- Joint planning (ours): 79.5 %, +0.0 [+0.0, +0.0]
- Joint-on-time, CBS limit 5: 80.5 %, +1.0 [-0.8, +2.8]
