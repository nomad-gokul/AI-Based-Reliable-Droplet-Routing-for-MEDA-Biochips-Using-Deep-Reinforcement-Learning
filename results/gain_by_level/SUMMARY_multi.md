# Experiment 207: joint planning against the sequential routers on every single setting (several droplets, 2 x deadline)

| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
|---|---|---|---|---|---|
| M-hard | 8 | 24 | 0 | 0 | k2_b0.08 (medium) vs Sequential reshaping (ours): +9.0 [+4.0, +15.0] |
| M-hard-r | 8 | 24 | 0 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +11.0 [+5.0, +18.0] |
| M-hard-r2 | 4 | 12 | 0 | 0 | k2_b0.10 (easy) vs Sequential reshaping (ours): +22.0 [+13.0, +31.0] |
| M-hard-r-s60 | 4 | 12 | 0 | 0 | k2_b0.06 (easy) vs Shiro 2022 (sequential): +12.0 [+4.0, +22.0] |
| M-hard-r-m07 | 8 | 24 | 0 | 0 | k2_b0.02 (easy) vs Shiro 2022 (sequential): +8.0 [+3.0, +13.0] |
| M-hard-r-m15 | 8 | 23 | 1 | 0 | k2_b0.02 (medium) vs Sequential reshaping (ours): +8.0 [+0.0, +16.0] |
| M-hard-r-30x60 | 8 | 20 | 4 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +4.0 [+0.0, +10.0] |
| M-hard-r-elfar-30x60 | 8 | 22 | 2 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +8.0 [+2.0, +16.0] |
| M-hard-r-30x60-alt1 | 8 | 20 | 4 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +2.0 [+0.0, +6.0] |
| M-hard-r-ds | 8 | 24 | 0 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +11.0 [+5.0, +18.0] |
| M-hard-r-c2 | 8 | 24 | 0 | 0 | k2_b0.02 (easy) vs Health-aware A* (sequential): +11.0 [+5.0, +17.0] |
| M-hard-r-real | 8 | 20 | 4 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +2.0 [-4.0, +10.0] |

All boards: 249 pairs ahead, 15 level, 0 behind.

Pairs where ours is behind:
- none
