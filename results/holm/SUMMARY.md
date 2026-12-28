# Experiment 100: Holm-corrected one-sided tests of the leaderboard claims

17 comparisons; 20,000 bootstrap resamples; p below 1/20,001 shows as that bound.

| board | ours beats | gain (pts) | p | Holm-adjusted p |
|---|---|---|---|---|
| V-soft | A* | +25.9 | 5e-05 | 0.00085 |
| V-soft | Health-aware A* | +9.6 | 5e-05 | 0.00085 |
| V-soft | Keszocze 2017 | +25.9 | 5e-05 | 0.00085 |
| V-soft | Shiro 2022 | +14.2 | 5e-05 | 0.00085 |
| V-soft | Elfar 2023 (deep RL, rebuilt) | +41.3 | 5e-05 | 0.00085 |
| V-soft | Elfar 2023 + time-aware reward (ours, Exp 38) | +43.2 | 5e-05 | 0.00085 |
| V-hard | A* | +20.9 | 5e-05 | 0.00085 |
| V-hard | Health-aware A* | +13.9 | 5e-05 | 0.00085 |
| V-hard | Keszocze 2017 | +14.2 | 5e-05 | 0.00085 |
| V-hard | Shiro 2022 | +4.0 | 5e-05 | 0.00085 |
| V-hard | Elfar 2023 (deep RL, rebuilt) | +45.4 | 5e-05 | 0.00085 |
| V-hard | Elfar 2023 + time-aware reward (ours, Exp 38) | +46.7 | 5e-05 | 0.00085 |
| M | Health-aware A* (sequential) | +17.2 | 5e-05 | 0.00085 |
| M | Shiro 2022 (sequential) | +21.8 | 5e-05 | 0.00085 |
| M | Sequential reshaping (ours) | +11.4 | 5e-05 | 0.00085 |
| M | Liang 2021 (multi-agent RL, rebuilt) | +41.1 | 5e-05 | 0.00085 |
| M | Liang 2021 + health map (ours, Exp 39) | +44.8 | 5e-05 | 0.00085 |

Claims that survive at family-wise 5 %: 17 of 17.
