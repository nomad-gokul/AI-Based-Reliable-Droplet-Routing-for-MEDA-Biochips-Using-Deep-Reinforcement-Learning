# Experiment 208: ours against each other planner on every single setting, deadline 1.25 T (30 x 30 and 30 x 60 boards)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft | 9 | 29 | 25 | 0 | b0.70 (stress) vs A*: +0.0 [+0.0, +0.0] |
| V-hard | 8 | 37 | 11 | 0 | b0.20 (excluded) vs Shiro 2022: -0.3 [-1.0, +0.0] |
| V-soft-elfar | 9 | 23 | 31 | 0 | b0.40 (stress) vs Health-aware A*: +0.0 [-1.7, +1.7] |
| V-hard-elfar | 8 | 29 | 19 | 0 | b0.08 (stress) vs Health-aware A*: -0.3 [-2.7, +2.0] |
| V-soft-30x60 | 9 | 16 | 20 | 0 | b0.50 (stress) vs Health-aware A*: -0.3 [-1.0, +0.0] |
| V-hard-30x60 | 8 | 23 | 9 | 0 | b0.15 (excluded) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-soft-elfar-30x60 | 9 | 12 | 24 | 0 | b0.40 (stress) vs Shiro 2022: -0.3 [-2.0, +1.0] |
| V-hard-elfar-30x60 | 8 | 15 | 17 | 0 | b0.15 (excluded) vs Health-aware A*: +0.0 [+0.0, +0.0] |

All boards: 184 pairs ahead, 156 level, 0 behind.

Pairs where ours is behind:
- none
