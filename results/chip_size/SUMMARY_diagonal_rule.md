# Experiment 190: Shiro et al.'s diagonal rule (a diagonal move takes h + w steps)

## V-soft

| router | max(h, w) (frozen) | h + w |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 47.9 % |
| Health-aware A* | 37.6 % | 10.1 % |
| Shiro 2022 | 32.9 % | 29.4 % |
| A* | 21.2 % | 5.4 % |
| Keszocze 2017 | 21.2 % | 5.4 % |

Kendall tau against the frozen board: 0.80
Lead of our router over the next best: max(h, w): +9.6 [+7.2, +11.9] vs Health-aware A*; h + w: +18.4 [+15.7, +21.2] vs Shiro 2022

## V-hard

| router | max(h, w) (frozen) | h + w |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 47.3 % |
| Shiro 2022 | 48.1 % | 41.6 % |
| Health-aware A* | 38.2 % | 14.1 % |
| Keszocze 2017 | 37.9 % | 14.8 % |
| A* | 31.1 % | 10.9 % |

Kendall tau against the frozen board: 0.80
Lead of our router over the next best: max(h, w): +4.0 [+2.8, +5.2] vs Shiro 2022; h + w: +5.7 [+4.4, +7.0] vs Shiro 2022

## V-soft-elfar

| router | max(h, w) (frozen) | h + w |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | 49.0 % |
| Health-aware A* | 37.2 % | 13.5 % |
| Shiro 2022 | 25.4 % | 22.7 % |
| A* | 6.7 % | 0.7 % |
| Keszocze 2017 | 6.7 % | 0.7 % |

Kendall tau against the frozen board: 0.80
Lead of our router over the next best: max(h, w): +9.2 [+6.8, +11.7] vs Health-aware A*; h + w: +26.3 [+22.5, +30.2] vs Shiro 2022

## V-hard-elfar

| router | max(h, w) (frozen) | h + w |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | 41.7 % |
| Health-aware A* | 21.9 % | 14.7 % |
| Shiro 2022 | 19.5 % | 27.7 % |
| Keszocze 2017 | 8.7 % | 3.9 % |
| A* | 7.1 % | 3.0 % |

Kendall tau against the frozen board: 0.80
Lead of our router over the next best: max(h, w): +8.9 [+7.1, +10.7] vs Health-aware A*; h + w: +14.0 [+12.1, +16.0] vs Shiro 2022

## Chip life (10 chips x 1,000 jobs, per-job success)

| track | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |
|---|---|---|---|---|
| L-simple | 48.7 % | 38.9 % | 36.4 % | +9.8 [+8.9, +10.8], 10/10 |
| L-simple-ds | 46.4 % | 9.9 % | 30.7 % | +36.6 [+33.9, +39.4], 10/10 |
| L-elfar | 27.1 % | 23.4 % | 21.7 % | +3.7 [+2.9, +4.5], 10/10 |
| L-elfar-ds | 32.0 % | 16.1 % | 25.2 % | +15.9 [+14.8, +17.0], 10/10 |
