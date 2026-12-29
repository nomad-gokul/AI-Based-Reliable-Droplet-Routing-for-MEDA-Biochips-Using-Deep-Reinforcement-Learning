# Experiment 178: a wrong move model, mean-health model (true step success p ** 0.7 / p / p ** 1.5)

## V-soft

| router | p ** 0.7 | p (frozen) | p ** 1.5 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 45.1 % | 47.1 % | 47.2 % |
| Health-aware A* | 36.6 % | 37.6 % | 41.6 % |
| Shiro 2022 | 35.1 % | 32.9 % | 33.9 % |
| A* | 21.3 % | 21.2 % | 23.2 % |
| Keszocze 2017 | 21.3 % | 21.2 % | 23.2 % |

Kendall tau against the frozen board: 1.00, 1.00
Lead of our router over the next best: p ** 0.7: +8.6 [+6.2, +10.9] vs Health-aware A*; p: +9.6 [+7.2, +11.9] vs Health-aware A*; p ** 1.5: +5.7 [+3.6, +7.8] vs Health-aware A*

## V-hard

| router | p ** 0.7 | p (frozen) | p ** 1.5 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 42.3 % | 52.1 % | 31.7 % |
| Shiro 2022 | 41.1 % | 48.1 % | 24.9 % |
| Health-aware A* | 27.7 % | 38.2 % | 22.8 % |
| Keszocze 2017 | 37.3 % | 37.9 % | 17.1 % |
| A* | 25.5 % | 31.1 % | 14.8 % |

Kendall tau against the frozen board: 0.80, 1.00
Lead of our router over the next best: p ** 0.7: +1.1 [+0.5, +1.8] vs Shiro 2022; p: +4.0 [+2.8, +5.2] vs Shiro 2022; p ** 1.5: +6.7 [+5.3, +8.2] vs Shiro 2022

## Chip life (L-simple, 10 chips x 1,000 jobs, per-job success)

| true step success | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |
|---|---|---|---|---|
| p ** 0.7 | 75.4 % | 63.6 % | 64.2 % | +11.8 [+10.1, +13.6], 10/10 |
| p | 48.7 % | 38.9 % | 36.4 % | +9.8 [+8.9, +10.8], 10/10 |
| p ** 1.5 | 23.7 % | 18.6 % | 16.9 % | +5.1 [+4.4, +5.8], 10/10 |
