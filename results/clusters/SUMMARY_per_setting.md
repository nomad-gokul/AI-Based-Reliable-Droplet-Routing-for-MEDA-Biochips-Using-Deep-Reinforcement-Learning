# Experiment 210: ours against each other planner on every single setting (2 x 2 fault clusters)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft-c2 | 9 | 22 | 14 | 0 | b0.80 (excluded) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-c2 | 8 | 32 | 0 | 0 | b0.20 (hard) vs Shiro 2022: +3.3 [+1.3, +5.7] |
| V-soft-elfar-c2 | 9 | 21 | 15 | 0 | b0.70 (excluded) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-c2 | 8 | 31 | 1 | 0 | b0.12 (hard) vs Health-aware A*: +3.0 [-1.3, +7.3] |
| V-soft-30x60-c2 | 9 | 23 | 13 | 0 | b0.70 (stress) vs Health-aware A*: -0.3 [-1.0, +0.0] |
| V-hard-30x60-c2 | 8 | 31 | 1 | 0 | b0.20 (hard) vs Shiro 2022: +1.0 [-1.0, +3.0] |
| V-soft-elfar-30x60-c2 | 9 | 21 | 15 | 0 | b0.70 (excluded) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-30x60-c2 | 8 | 32 | 0 | 0 | b0.20 (excluded) vs Shiro 2022: +4.3 [+2.0, +7.0] |

All boards: 213 pairs ahead, 59 level, 0 behind.

Pairs where ours is behind:
- none
