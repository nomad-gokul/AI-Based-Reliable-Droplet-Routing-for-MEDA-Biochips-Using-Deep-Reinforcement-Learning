# Experiment 237: ours against each other planner on every single setting, deadline 1.25 T (realistic boards, frozen and fresh)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft-elfar-real | 9 | 16 | 20 | 0 | b0.60 (stress) vs Health-aware A*: -0.3 [-1.0, +0.0] |
| V-hard-elfar-real | 8 | 31 | 1 | 0 | b0.20 (excluded) vs Shiro 2022: +1.3 [-0.3, +3.0] |
| V-soft-elfar-real-alt1 | 9 | 18 | 18 | 0 | b0.70 (excluded) vs Shiro 2022: +0.0 [+0.0, +0.0] |
| V-hard-elfar-real-alt1 | 8 | 30 | 2 | 0 | b0.20 (excluded) vs Shiro 2022: +1.3 [+0.0, +3.0] |

All boards: 95 pairs ahead, 41 level, 0 behind.

Pairs where ours is behind:
- none
