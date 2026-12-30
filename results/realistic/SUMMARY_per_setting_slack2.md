# Experiment 237: ours against each other planner on every single setting, deadline 2 T (realistic boards, frozen and fresh)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| V-soft-elfar-real | 9 | 27 | 9 | 0 | b0.80 (excluded) vs Health-aware A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-real | 8 | 32 | 0 | 0 | b0.20 (hard) vs Shiro 2022: +5.3 [+2.7, +8.3] |
| V-soft-elfar-real-alt1 | 9 | 28 | 8 | 0 | b0.80 (excluded) vs A*: +0.0 [+0.0, +0.0] |
| V-hard-elfar-real-alt1 | 8 | 32 | 0 | 0 | b0.20 (hard) vs Shiro 2022: +3.7 [+1.7, +6.0] |

All boards: 119 pairs ahead, 17 level, 0 behind.

Pairs where ours is behind:
- none
