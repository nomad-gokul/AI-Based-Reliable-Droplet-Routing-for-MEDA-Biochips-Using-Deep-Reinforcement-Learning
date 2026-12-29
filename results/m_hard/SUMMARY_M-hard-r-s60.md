### Track M-hard-r-s60

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning (ours). Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health-aware A* (sequential) | - | - | - | 1.000 [1.000, 1.000] |
| Shiro 2022 (sequential) | - | - | - | 1.000 [1.000, 1.000] |
| Sequential reshaping (ours) | - | - | - | 1.000 [1.000, 1.000] |
| Joint planning (ours) | - | - | - | 1.000 [1.000, 1.000] |
| Joint-on-time, CBS limit 5 | - | - | - | 1.000 [1.000, 1.000] |

Tiers: k2_b0.06 easy, k2_b0.08 easy, k3_b0.06 easy, k3_b0.08 easy

On time per setting :

| setting | Health-aware A* (sequential) | Shiro 2022 (sequential) | Sequential reshaping (ours) | Joint planning (ours) | Joint-on-time, CBS limit 5 |
|---|---|---|---|---|---|
| k2_b0.06 | 48.0 | 88.0 | 86.0 | 100.0 | 100.0 |
| k2_b0.08 | 16.0 | 82.0 | 86.0 | 98.0 | 98.0 |
| k3_b0.06 | 26.0 | 86.0 | 84.0 | 100.0 | 100.0 |
| k3_b0.08 | 6.0 | 68.0 | 64.0 | 96.0 | 96.0 |

Mean over all settings, against joint planning (95 % paired CI):

- Health-aware A* (sequential): 24.0 %, -74.5 [-80.5, -68.5]
- Shiro 2022 (sequential): 81.0 %, -17.5 [-22.5, -12.5]
- Sequential reshaping (ours): 80.0 %, -18.5 [-24.0, -13.5]
- Joint planning (ours): 98.5 %, +0.0 [+0.0, +0.0]
- Joint-on-time, CBS limit 5: 98.5 %, +0.0 [+0.0, +0.0]
