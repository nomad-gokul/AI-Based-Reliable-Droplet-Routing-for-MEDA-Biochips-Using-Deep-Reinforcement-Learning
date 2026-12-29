# Experiment 208: ours against each other planner on every single setting, deadline 3 T (30 x 30 and 30 x 60 boards)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft | 9 | 32 | 22 | 0 | b0.10 (easy) vs A*: +0.0 [+0.0, +0.0] |
| V-hard | 8 | 26 | 22 | 0 | b0.02 (easy) vs Keszocze 2017: +0.0 [+0.0, +0.0] |
| V-soft-elfar | 9 | 38 | 16 | 0 | b0.10 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar | 8 | 41 | 7 | 0 | b0.02 (easy) vs Health-aware A*: +0.3 [+0.0, +1.0] |
| V-soft-30x60 | 9 | 17 | 19 | 0 | b0.10 (easy) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-30x60 | 8 | 12 | 20 | 0 | b0.02 (easy) vs A*: +0.0 [+0.0, +0.0] |
| V-soft-elfar-30x60 | 9 | 21 | 15 | 0 | b0.80 (excluded) vs Health-aware A*: -0.3 [-1.0, +0.0] |
| V-hard-elfar-30x60 | 8 | 26 | 6 | 0 | b0.15 (excluded) vs Shiro 2022: +0.0 [+0.0, +0.0] |

All boards: 213 pairs ahead, 127 level, 0 behind.

Pairs where ours is behind:
- none
