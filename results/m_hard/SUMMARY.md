# Experiment 81: several droplets on walled chips (M-hard)

Tiers: k2_b0.02 easy, k2_b0.04 easy, k2_b0.06 easy, k2_b0.08 medium, k3_b0.02 easy, k3_b0.04 easy, k3_b0.06 medium, k3_b0.08 hard

| router | headline on time | vs joint planning (pts, 95 % CI) |
|---|---|---|
| Joint planning, plan chosen for the deadline | 53.0 % | +2.7 [+1.0, +4.7] |
| Joint planning (ours) | 50.3 % | +0.0 [+0.0, +0.0] |
| Joint planning, speed ignored (ablation) | 50.0 % | -0.3 [-2.7, +2.0] |
| Joint planning, health ignored (ablation) | 49.3 % | -1.0 [-3.0, +1.0] |
| Joint planning, fixed shape (ablation) | 37.0 % | -13.3 [-17.7, -9.3] |
| Shiro 2022 (sequential) | 29.3 % | -21.0 [-25.7, -16.7] |
| Sequential reshaping (ours) | 28.0 % | -22.3 [-27.3, -17.7] |
| Health-aware A* (sequential) | 14.3 % | -36.0 [-41.3, -30.7] |

## 5 dice per task (Experiment 86)

| router | on time | vs joint planning (pts, 95 % CI) |
|---|---|---|
| seq-health-astar | 13.9 % | -36.5 [-41.5, -31.7] |
| seq-hv-reshaping | 29.5 % | -20.9 [-25.0, -17.1] |
| joint-fixed-shape | 37.1 % | -13.4 [-17.1, -9.9] |
| joint-hv-reshaping | 50.5 % | +0.0 [+0.0, +0.0] |
| joint-on-time | 52.2 % | +1.7 [+0.7, +2.9] |

## Frontier model, 3-bit sensor, 3 dice (Experiment 88; all tasks)

| router | on time | vs joint planning (pts, 95 % CI) |
|---|---|---|
| seq-health-astar | 7.7 % | -29.9 [-34.3, -25.4] |
| seq-hv-reshaping | 20.7 % | -16.9 [-20.8, -13.3] |
| joint-fixed-shape | 24.2 % | -13.3 [-17.1, -9.8] |
| joint-hv-reshaping | 37.6 % | +0.0 [+0.0, +0.0] |

Routable tasks only (Experiment 88):

| router | on time (routable) | vs joint planning |
|---|---|---|
| seq-health-astar | 12.7 % | -52.6 [-58.9, -46.2] |
| seq-hv-reshaping | 37.0 % | -28.3 [-34.3, -22.1] |
| joint-fixed-shape | 41.9 % | -23.4 [-29.8, -17.1] |
| joint-hv-reshaping | 65.3 % | +0.0 [+0.0, +0.0] |

## Frontier model, 1-bit sensor, one die (Experiment 107; all tasks)

| router | on time | vs joint planning (pts, 95 % CI) |
|---|---|---|
| seq-health-astar | 7.0 % | -24.0 [-29.0, -19.0] |
| seq-hv-reshaping | 19.7 % | -11.3 [-15.7, -7.0] |
| joint-hv-nodes-5 | 31.0 % | +0.0 [+0.0, +0.0] |
| joint-on-time-fast | 32.0 % | +1.0 [-1.0, +3.0] |

Routable tasks only (Experiment 107):

| router | on time (routable) | vs joint planning (limit 5) |
|---|---|---|
| seq-health-astar | 11.0 % | -42.9 [-51.1, -34.9] |
| seq-hv-reshaping | 34.7 % | -19.2 [-27.0, -11.5] |
| joint-hv-nodes-5 | 53.9 % | +0.0 [+0.0, +0.0] |
| joint-on-time-fast | 55.0 % | +1.1 [-2.0, +4.4] |

## 1-bit sensor, midpoint reading (Experiment 108; all tasks)

| router | on time | vs joint planning (pts, 95 % CI) |
|---|---|---|
| joint-hv-nodes-5 | 31.0 % | +0.0 [+0.0, +0.0] |
| joint-hv-nodes-5-mid | 34.3 % | +3.3 [-0.7, +7.7] |

Routable tasks only (Experiment 108):

| router | on time (routable) | vs joint planning (limit 5) |
|---|---|---|
| joint-hv-nodes-5 | 53.9 % | +0.0 [+0.0, +0.0] |
| joint-hv-nodes-5-mid | 59.5 % | +5.6 [-1.5, +13.0] |

## 1-bit sensor, midpoint reading (Experiment 108, 3 dice; all tasks)

| router | on time | vs joint planning (pts, 95 % CI) |
|---|---|---|
| joint-hv-nodes-5 | 31.3 % | +0.0 [+0.0, +0.0] |
| joint-hv-nodes-5-mid | 34.9 % | +3.6 [+0.9, +6.6] |

Routable tasks only (Experiment 108, 3 dice):

| router | on time (routable) | vs joint planning (limit 5) |
|---|---|---|
| joint-hv-nodes-5 | 55.2 % | +0.0 [+0.0, +0.0] |
| joint-hv-nodes-5-mid | 60.8 % | +5.6 [+0.8, +10.6] |

## Frontier model, 3-bit sensor, fast routers, one die (Experiment 112; all tasks)

| router | on time | vs joint planning (pts, 95 % CI) |
|---|---|---|
| joint-hv-nodes-5 | 35.7 % | +0.0 [+0.0, +0.0] |
| joint-on-time-fast | 36.7 % | +1.0 [-1.3, +3.3] |

Routable tasks only (Experiment 112):

| router | on time (routable) | vs joint planning (limit 5) |
|---|---|---|
| joint-hv-nodes-5 | 62.2 % | +0.0 [+0.0, +0.0] |
| joint-on-time-fast | 63.8 % | +1.6 [-2.4, +5.8] |
