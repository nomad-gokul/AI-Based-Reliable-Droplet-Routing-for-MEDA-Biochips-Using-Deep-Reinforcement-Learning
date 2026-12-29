# Experiment 182: the fabricated chip's shape, 30 x 60 against 30 x 30

## V-soft

| router | 30 x 30 (frozen) | 30 x 60 |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 43.3 % |
| Health-aware A* | 37.6 % | 30.7 % |
| Shiro 2022 | 32.9 % | 27.3 % |
| A* | 21.2 % | 13.3 % |
| Keszocze 2017 | 21.2 % | 13.3 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: 30 x 30: +9.6 [+7.2, +11.9] vs Health-aware A*; 30 x 60: +12.7 [+10.3, +15.1] vs Health-aware A*

## V-hard

| router | 30 x 30 (frozen) | 30 x 60 |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 57.5 % |
| Shiro 2022 | 48.1 % | 49.1 % |
| Health-aware A* | 38.2 % | 38.1 % |
| Keszocze 2017 | 37.9 % | 33.9 % |
| A* | 31.1 % | 27.8 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: 30 x 30: +4.0 [+2.8, +5.2] vs Shiro 2022; 30 x 60: +8.4 [+6.8, +10.1] vs Shiro 2022

## V-soft-elfar

| router | 30 x 30 (frozen) | 30 x 60 |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | 48.0 % |
| Health-aware A* | 37.2 % | 26.7 % |
| Shiro 2022 | 25.4 % | 14.0 % |
| A* | 6.7 % | 2.3 % |
| Keszocze 2017 | 6.7 % | 2.3 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: 30 x 30: +9.2 [+6.8, +11.7] vs Health-aware A*; 30 x 60: +21.3 [+15.7, +27.0] vs Health-aware A*

## V-hard-elfar

| router | 30 x 30 (frozen) | 30 x 60 |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | 26.1 % |
| Health-aware A* | 21.9 % | 14.8 % |
| Shiro 2022 | 19.5 % | 12.9 % |
| Keszocze 2017 | 8.7 % | 5.5 % |
| A* | 7.1 % | 4.3 % |

Kendall tau against the frozen board: 1.00
Lead of our router over the next best: 30 x 30: +8.9 [+7.1, +10.7] vs Health-aware A*; 30 x 60: +11.3 [+9.5, +13.2] vs Health-aware A*

