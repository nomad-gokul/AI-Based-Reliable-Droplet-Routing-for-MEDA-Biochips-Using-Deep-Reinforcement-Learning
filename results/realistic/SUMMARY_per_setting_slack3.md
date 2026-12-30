# Experiment 237: ours against each other planner on every single setting, deadline 3 T (realistic boards, frozen and fresh)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft-elfar-real | 9 | 27 | 9 | 0 | b0.10 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-real | 8 | 30 | 2 | 0 | b0.02 (easy) vs Shiro 2022: +0.7 [+0.0, +1.7] |
| V-soft-elfar-real-alt1 | 9 | 26 | 10 | 0 | b0.80 (excluded) vs Health-aware A*: +0.0 [-1.0, +1.0] |
| V-hard-elfar-real-alt1 | 8 | 27 | 5 | 0 | b0.02 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |

All boards: 110 pairs ahead, 26 level, 0 behind.

Pairs where ours is behind:
- none
