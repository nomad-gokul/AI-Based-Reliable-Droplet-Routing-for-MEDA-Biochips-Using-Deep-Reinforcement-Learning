# Experiment 208: ours against each other planner on every single setting, deadline 2 T (30 x 30 and 30 x 60 boards)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft | 9 | 37 | 17 | 0 | b0.10 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard | 8 | 35 | 13 | 0 | b0.12 (hard) vs Shiro 2022: +0.0 [+0.0, +0.0] |
| V-soft-elfar | 9 | 33 | 21 | 0 | b0.10 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar | 8 | 44 | 4 | 0 | b0.20 (excluded) vs Shiro 2022: +0.3 [+0.0, +1.0] |
| V-soft-30x60 | 9 | 21 | 15 | 0 | b0.10 (easy) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-30x60 | 8 | 19 | 13 | 0 | b0.06 (easy) vs Shiro 2022: +0.0 [-1.0, +1.0] |
| V-soft-elfar-30x60 | 9 | 20 | 16 | 0 | b0.10 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-30x60 | 8 | 26 | 6 | 0 | b0.20 (excluded) vs Keszocze 2017: +0.0 [+0.0, +0.0] |

All boards: 235 pairs ahead, 105 level, 0 behind.

Pairs where ours is behind:
- none
