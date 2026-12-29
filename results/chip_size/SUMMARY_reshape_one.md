# Experiment 191: one-step reshapes

## V-soft

| router | reshape = longer side (frozen) | reshape = 1 step |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 50.7 % |
| Health-aware A* | 37.6 % | 0.0 % |
| Shiro 2022 | 32.9 % | 30.3 % |
| A* | 21.2 % | 0.0 % |
| Keszocze 2017 | 21.2 % | 0.0 % |

Kendall tau against the frozen board: 0.60
Lead of our router over the next best: longer side: +9.6 [+7.2, +11.9] vs Health-aware A*; 1 step: +20.3 [+17.8, +23.0] vs Shiro 2022

## V-hard

| router | reshape = longer side (frozen) | reshape = 1 step |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 42.8 % |
| Shiro 2022 | 48.1 % | 37.6 % |
| Health-aware A* | 38.2 % | 0.1 % |
| Keszocze 2017 | 37.9 % | 0.3 % |
| A* | 31.1 % | 0.1 % |

Kendall tau against the frozen board: 0.60
Lead of our router over the next best: longer side: +4.0 [+2.8, +5.2] vs Shiro 2022; 1 step: +5.2 [+4.1, +6.3] vs Shiro 2022

## V-soft-elfar

| router | reshape = longer side (frozen) | reshape = 1 step |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | 54.7 % |
| Health-aware A* | 37.2 % | 0.0 % |
| Shiro 2022 | 25.4 % | 13.7 % |
| A* | 6.7 % | 0.0 % |
| Keszocze 2017 | 6.7 % | 0.0 % |

Kendall tau against the frozen board: 0.60
Lead of our router over the next best: longer side: +9.2 [+6.8, +11.7] vs Health-aware A*; 1 step: +41.0 [+37.2, +44.8] vs Shiro 2022

## V-hard-elfar

| router | reshape = longer side (frozen) | reshape = 1 step |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | 46.6 % |
| Health-aware A* | 21.9 % | 0.1 % |
| Shiro 2022 | 19.5 % | 27.0 % |
| Keszocze 2017 | 8.7 % | 0.2 % |
| A* | 7.1 % | 0.0 % |

Kendall tau against the frozen board: 0.60
Lead of our router over the next best: longer side: +8.9 [+7.1, +10.7] vs Health-aware A*; 1 step: +19.6 [+17.7, +21.6] vs Shiro 2022

## Chip life (10 chips x 1,000 jobs, per-job success)

| track | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |
|---|---|---|---|---|
| L-simple | 48.7 % | 38.9 % | 36.4 % | +9.8 [+8.9, +10.8], 10/10 |
| L-simple-r1 | 70.6 % | 0.0 % | 40.4 % | +70.6 [+66.5, +75.1], 10/10 |
| L-elfar | 27.1 % | 23.4 % | 21.7 % | +3.7 [+2.9, +4.5], 10/10 |
| L-elfar-r1 | 72.9 % | 0.4 % | 48.4 % | +72.5 [+70.8, +74.2], 10/10 |
