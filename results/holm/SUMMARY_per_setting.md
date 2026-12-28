# Experiment 101: ours against each router, setting by setting (headline settings, one die)

| board | other router | settings | ours ahead | level | ours behind | worst setting (pts) |
|---|---|---|---|---|---|---|
| V-soft | A* | 3 | 3 | 0 | 0 | +11.3 (b0.50) |
| V-soft | Health-aware A* | 3 | 2 | 1 | 0 | +2.0 (b0.50) |
| V-soft | Keszocze 2017 | 3 | 3 | 0 | 0 | +11.3 (b0.50) |
| V-soft | Shiro 2022 | 3 | 3 | 0 | 0 | +5.7 (b0.50) |
| V-soft | Elfar 2023 (deep RL, rebuilt) | 3 | 3 | 0 | 0 | +16.3 (b0.50) |
| V-soft | Elfar 2023 + time-aware reward (ours, Exp 38) | 3 | 3 | 0 | 0 | +16.7 (b0.50) |
| V-hard | A* | 6 | 6 | 0 | 0 | +7.7 (b0.12) |
| V-hard | Health-aware A* | 6 | 6 | 0 | 0 | +7.7 (b0.12) |
| V-hard | Keszocze 2017 | 6 | 6 | 0 | 0 | +2.7 (b0.12) |
| V-hard | Shiro 2022 | 6 | 3 | 3 | 0 | +0.3 (b0.10) |
| V-hard | Elfar 2023 (deep RL, rebuilt) | 6 | 6 | 0 | 0 | +15.7 (b0.12) |
| V-hard | Elfar 2023 + time-aware reward (ours, Exp 38) | 6 | 6 | 0 | 0 | +17.7 (b0.12) |
| M | Health-aware A* (sequential) | 6 | 6 | 0 | 0 | +6.0 (k2_b0.60) |
| M | Shiro 2022 (sequential) | 6 | 6 | 0 | 0 | +12.0 (k3_b0.60) |
| M | Sequential reshaping (ours) | 6 | 5 | 1 | 0 | +1.0 (k2_b0.60) |
| M | Liang 2021 (multi-agent RL, rebuilt) | 6 | 6 | 0 | 0 | +13.5 (k3_b0.60) |
| M | Liang 2021 + health map (ours, Exp 39) | 6 | 6 | 0 | 0 | +13.5 (k3_b0.60) |
| V-soft-elfar | A* | 3 | 3 | 0 | 0 | +15.3 (b0.40) |
| V-soft-elfar | Health-aware A* | 3 | 3 | 0 | 0 | +4.0 (b0.40) |
| V-soft-elfar | Keszocze 2017 | 3 | 3 | 0 | 0 | +15.3 (b0.40) |
| V-soft-elfar | Shiro 2022 | 3 | 3 | 0 | 0 | +9.0 (b0.40) |
| V-soft-elfar | Elfar 2023 (deep RL, rebuilt) | 3 | 3 | 0 | 0 | +15.3 (b0.40) |
| V-soft-elfar | Elfar 2023 + time-aware reward (ours, Exp 38) | 3 | 3 | 0 | 0 | +14.7 (b0.40) |
| V-hard-elfar | A* | 5 | 5 | 0 | 0 | +11.7 (b0.10) |
| V-hard-elfar | Health-aware A* | 5 | 5 | 0 | 0 | +7.0 (b0.08) |
| V-hard-elfar | Keszocze 2017 | 5 | 5 | 0 | 0 | +7.3 (b0.10) |
| V-hard-elfar | Shiro 2022 | 5 | 5 | 0 | 0 | +5.0 (b0.08) |
| V-hard-elfar | Elfar 2023 (deep RL, rebuilt) | 5 | 5 | 0 | 0 | +15.7 (b0.10) |
| V-hard-elfar | Elfar 2023 + time-aware reward (ours, Exp 38) | 5 | 5 | 0 | 0 | +15.7 (b0.10) |
| M-2to1 | Health-aware A* (sequential) | 6 | 6 | 0 | 0 | +5.5 (k2_b0.60) |
| M-2to1 | Shiro 2022 (sequential) | 6 | 6 | 0 | 0 | +13.0 (k3_b0.60) |
| M-2to1 | Sequential reshaping (ours) | 6 | 5 | 1 | 0 | +0.0 (k2_b0.60) |
| M-2to1 | Liang 2021 (multi-agent RL, rebuilt) | 6 | 6 | 0 | 0 | +15.0 (k3_b0.60) |
| M-2to1 | Liang 2021 + health map (ours, Exp 39) | 6 | 6 | 0 | 0 | +15.0 (k3_b0.60) |

All boards: 162 setting comparisons, ours ahead in 156, level in 6, behind in 0.
