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
