# Experiment 100: Holm-corrected one-sided tests of the leaderboard claims

34 comparisons; 20,000 bootstrap resamples; p below 1/20,001 shows as that bound.

| board | ours beats | gain (pts) | p | Holm-adjusted p |
|---|---|---|---|---|
| V-soft | A* | +25.9 | 5e-05 | 0.0017 |
| V-soft | Health-aware A* | +9.6 | 5e-05 | 0.0017 |
| V-soft | Keszocze 2017 | +25.9 | 5e-05 | 0.0017 |
| V-soft | Shiro 2022 | +14.2 | 5e-05 | 0.0017 |
| V-soft | Elfar 2023 (deep RL, rebuilt) | +41.3 | 5e-05 | 0.0017 |
| V-soft | Elfar 2023 + time-aware reward (ours, Exp 38) | +43.2 | 5e-05 | 0.0017 |
| V-hard | A* | +20.9 | 5e-05 | 0.0017 |
| V-hard | Health-aware A* | +13.9 | 5e-05 | 0.0017 |
| V-hard | Keszocze 2017 | +14.2 | 5e-05 | 0.0017 |
| V-hard | Shiro 2022 | +4.0 | 5e-05 | 0.0017 |
| V-hard | Elfar 2023 (deep RL, rebuilt) | +45.4 | 5e-05 | 0.0017 |
| V-hard | Elfar 2023 + time-aware reward (ours, Exp 38) | +46.7 | 5e-05 | 0.0017 |
| M | Health-aware A* (sequential) | +17.2 | 5e-05 | 0.0017 |
| M | Shiro 2022 (sequential) | +21.8 | 5e-05 | 0.0017 |
| M | Sequential reshaping (ours) | +11.4 | 5e-05 | 0.0017 |
| M | Liang 2021 (multi-agent RL, rebuilt) | +41.1 | 5e-05 | 0.0017 |
| M | Liang 2021 + health map (ours, Exp 39) | +44.8 | 5e-05 | 0.0017 |
| V-soft-elfar | A* | +39.8 | 5e-05 | 0.0017 |
| V-soft-elfar | Health-aware A* | +9.2 | 5e-05 | 0.0017 |
| V-soft-elfar | Keszocze 2017 | +39.8 | 5e-05 | 0.0017 |
| V-soft-elfar | Shiro 2022 | +21.0 | 5e-05 | 0.0017 |
| V-soft-elfar | Elfar 2023 (deep RL, rebuilt) | +39.8 | 5e-05 | 0.0017 |
| V-soft-elfar | Elfar 2023 + time-aware reward (ours, Exp 38) | +41.8 | 5e-05 | 0.0017 |
| V-hard-elfar | A* | +23.7 | 5e-05 | 0.0017 |
| V-hard-elfar | Health-aware A* | +8.9 | 5e-05 | 0.0017 |
| V-hard-elfar | Keszocze 2017 | +22.1 | 5e-05 | 0.0017 |
| V-hard-elfar | Shiro 2022 | +11.4 | 5e-05 | 0.0017 |
| V-hard-elfar | Elfar 2023 (deep RL, rebuilt) | +26.7 | 5e-05 | 0.0017 |
| V-hard-elfar | Elfar 2023 + time-aware reward (ours, Exp 38) | +27.4 | 5e-05 | 0.0017 |
| M-2to1 | Health-aware A* (sequential) | +16.1 | 5e-05 | 0.0017 |
| M-2to1 | Shiro 2022 (sequential) | +24.4 | 5e-05 | 0.0017 |
| M-2to1 | Sequential reshaping (ours) | +10.5 | 5e-05 | 0.0017 |
| M-2to1 | Liang 2021 (multi-agent RL, rebuilt) | +44.0 | 5e-05 | 0.0017 |
| M-2to1 | Liang 2021 + health map (ours, Exp 39) | +48.4 | 5e-05 | 0.0017 |

Claims that survive at family-wise 5 %: 34 of 34.
