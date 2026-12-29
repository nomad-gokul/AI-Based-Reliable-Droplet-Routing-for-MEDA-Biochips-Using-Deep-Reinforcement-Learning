# Experiment 192: anchored reshapes (a reshape keeps the centre within half a cell)

## V-soft

| router | free reshapes (frozen) | anchored reshapes |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 47.1 % |
| Health-aware A* | 37.6 % | 37.6 % |
| Shiro 2022 | 32.9 % | 32.9 % |
| A* | 21.2 % | 21.2 % |
| Keszocze 2017 | 21.2 % | 21.2 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: free: +9.6 [+7.2, +11.9] vs Health-aware A*; anchored: +9.6 [+7.2, +11.9] vs Health-aware A*

## V-hard

| router | free reshapes (frozen) | anchored reshapes |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 52.1 % |
| Shiro 2022 | 48.1 % | 48.1 % |
| Health-aware A* | 38.2 % | 38.2 % |
| Keszocze 2017 | 37.9 % | 37.9 % |
| A* | 31.1 % | 31.1 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: free: +4.0 [+2.8, +5.2] vs Shiro 2022; anchored: +4.0 [+2.8, +5.2] vs Shiro 2022

## V-soft-elfar

| router | free reshapes (frozen) | anchored reshapes |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | 46.4 % |
| Health-aware A* | 37.2 % | 37.2 % |
| Shiro 2022 | 25.4 % | 25.4 % |
| A* | 6.7 % | 6.7 % |
| Keszocze 2017 | 6.7 % | 6.7 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: free: +9.2 [+6.8, +11.7] vs Health-aware A*; anchored: +9.2 [+6.8, +11.7] vs Health-aware A*

## V-hard-elfar

| router | free reshapes (frozen) | anchored reshapes |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | 30.9 % |
| Health-aware A* | 21.9 % | 21.9 % |
| Shiro 2022 | 19.5 % | 19.5 % |
| Keszocze 2017 | 8.7 % | 8.7 % |
| A* | 7.1 % | 7.1 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: free: +8.9 [+7.1, +10.7] vs Health-aware A*; anchored: +8.9 [+7.1, +10.7] vs Health-aware A*

## Chip life (10 chips x 1,000 jobs, per-job success)

| track | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |
|---|---|---|---|---|
| L-simple | 48.7 % | 38.9 % | 36.4 % | +9.8 [+8.9, +10.8], 10/10 |
| L-simple-ra | 48.7 % | 38.9 % | 36.4 % | +9.8 [+8.9, +10.8], 10/10 |
| L-elfar | 27.1 % | 23.4 % | 21.7 % | +3.7 [+2.9, +4.5], 10/10 |
| L-elfar-ra | 27.1 % | 23.4 % | 21.7 % | +3.7 [+2.9, +4.5], 10/10 |
