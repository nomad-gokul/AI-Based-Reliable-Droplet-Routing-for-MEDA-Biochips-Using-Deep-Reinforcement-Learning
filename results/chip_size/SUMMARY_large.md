# Experiment 127: larger chips

## V-soft

| router | 30 x 30 (frozen) | 60 x 60 | 90 x 90 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 27.2 % | 45.7 % |
| Health-aware A* | 37.6 % | 17.8 % | 29.0 % |
| Shiro 2022 | 32.9 % | 12.0 % | 15.0 % |
| A* | 21.2 % | 5.7 % | 6.7 % |
| Keszocze 2017 | 21.2 % | 5.7 % | 6.7 % |

Kendall tau 30 x 30 vs 60 x 60, 90 x 90: 1.00, 1.00
Lead of our router over the next best: 30 x 30: +9.6 [+7.2, +11.9] vs Health-aware A*; 60 x 60: +9.3 [+6.5, +12.2] vs Health-aware A*; 90 x 90: +16.7 [+12.0, +21.7] vs Health-aware A*

## V-hard

| router | 30 x 30 (frozen) | 60 x 60 | 90 x 90 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 59.3 % | 70.2 % |
| Shiro 2022 | 48.1 % | 51.1 % | 56.3 % |
| Health-aware A* | 38.2 % | 35.6 % | 35.2 % |
| Keszocze 2017 | 37.9 % | 31.8 % | 29.2 % |
| A* | 31.1 % | 23.3 % | 20.0 % |

Kendall tau 30 x 30 vs 60 x 60, 90 x 90: 1.00, 1.00
Lead of our router over the next best: 30 x 30: +4.0 [+2.8, +5.2] vs Shiro 2022; 60 x 60: +8.2 [+6.5, +9.9] vs Shiro 2022; 90 x 90: +13.8 [+11.8, +15.9] vs Shiro 2022

