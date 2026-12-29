# Experiment 205: ours against each other planner on every single setting (30 x 60, diagonal rule, fresh sets)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft-30x60 | 9 | 20 | 16 | 0 | b0.60 (stress) vs Health-aware A*: +0.0 [-1.0, +1.0] |
| V-hard-30x60 | 8 | 22 | 10 | 0 | b0.15 (excluded) vs Health-aware A*: +0.0 [-1.0, +1.0] |
| V-soft-elfar-30x60 | 9 | 18 | 18 | 0 | b0.60 (stress) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-30x60 | 8 | 24 | 8 | 0 | b0.15 (excluded) vs Health-aware A*: +0.0 [-1.0, +1.0] |
| V-soft-ds | 9 | 19 | 17 | 0 | b0.10 (easy) vs Shiro 2022: +0.0 [+0.0, +0.0] |
| V-hard-ds | 8 | 27 | 5 | 0 | b0.20 (excluded) vs Shiro 2022: +0.0 [+0.0, +0.0] |
| V-soft-elfar-ds | 9 | 20 | 16 | 0 | b0.70 (stress) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-ds | 8 | 27 | 5 | 0 | b0.15 (excluded) vs Shiro 2022: +0.0 [-1.7, +2.0] |
| V-soft-30x60-alt1 | 9 | 21 | 15 | 0 | b0.10 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-30x60-alt1 | 8 | 25 | 7 | 0 | b0.15 (excluded) vs Shiro 2022: +0.0 [+0.0, +0.0] |
| V-soft-elfar-30x60-alt1 | 9 | 18 | 18 | 0 | b0.70 (stress) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-30x60-alt1 | 8 | 24 | 8 | 0 | b0.15 (excluded) vs Shiro 2022: -0.3 [-1.0, +0.0] |

All boards: 265 pairs ahead, 143 level, 0 behind.

Pairs where ours is behind:
- none
