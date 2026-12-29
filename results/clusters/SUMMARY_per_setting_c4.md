# Experiment 212: ours against each other planner on every single setting (4 x 4 fault clusters)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft-c4 | 9 | 29 | 7 | 0 | b0.80 (excluded) vs Health-aware A*: -0.3 [-1.3, +0.0] |
| V-hard-c4 | 8 | 32 | 0 | 0 | b0.04 (medium) vs Shiro 2022: +5.0 [+1.7, +8.7] |
| V-soft-elfar-c4 | 9 | 25 | 11 | 0 | b0.70 (excluded) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-c4 | 8 | 32 | 0 | 0 | b0.10 (medium) vs Health-aware A*: +6.0 [+2.3, +10.3] |

All boards: 118 pairs ahead, 18 level, 0 behind.

Pairs where ours is behind:
- none
