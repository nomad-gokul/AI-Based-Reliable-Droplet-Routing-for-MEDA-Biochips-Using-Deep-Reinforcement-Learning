# Experiment 206: ours against each other planner on every single setting (frozen 30 x 30 boards and fresh sets)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft | 9 | 33 | 21 | 0 | b0.70 (stress) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard | 8 | 40 | 8 | 0 | b0.15 (excluded) vs Shiro 2022: +0.0 [-1.0, +1.0] |
| V-soft-elfar | 9 | 28 | 26 | 0 | b0.60 (stress) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar | 8 | 40 | 8 | 0 | b0.20 (excluded) vs Health-aware A*: -0.3 [-1.7, +0.7] |
| V-soft-alt1 | 9 | 26 | 19 | 0 | b0.60 (stress) vs Health-aware A*: +0.0 [-1.7, +1.7] |
| V-soft-alt2 | 9 | 29 | 16 | 0 | b0.80 (stress) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-alt1 | 8 | 31 | 9 | 0 | b0.20 (excluded) vs Keszocze 2017: +0.0 [+0.0, +0.0] |
| V-hard-alt2 | 8 | 33 | 7 | 0 | b0.20 (excluded) vs Keszocze 2017: +0.3 [+0.0, +1.0] |

All boards: 260 pairs ahead, 114 level, 0 behind.

Pairs where ours is behind:
- none
