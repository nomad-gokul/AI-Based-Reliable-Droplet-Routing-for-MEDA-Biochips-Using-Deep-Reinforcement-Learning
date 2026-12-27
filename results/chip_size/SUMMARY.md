# Experiment 45: chip size

## V-soft

| router | 30 x 30 (frozen) | 20 x 20 | 45 x 45 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 36.9 % | 46.3 % |
| Health-aware A* | 37.6 % | 32.4 % | 35.7 % |
| Shiro 2022 | 32.9 % | 29.8 % | 29.7 % |
| A* | 21.2 % | 20.7 % | 16.1 % |
| Keszocze 2017 | 21.2 % | 20.7 % | 16.1 % |

Kendall tau 30 x 30 vs 20 x 20, 45 x 45: 1.00, 1.00
Lead of our router over the next best: 30 x 30: +9.6 [+7.2, +11.9] vs Health-aware A*; 20 x 20: +4.5 [+2.9, +6.1] vs Health-aware A*; 45 x 45: +10.7 [+8.3, +13.1] vs Health-aware A*

## V-hard

| router | 30 x 30 (frozen) | 20 x 20 | 45 x 45 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 49.0 % | 58.7 % |
| Shiro 2022 | 48.1 % | 46.0 % | 50.1 % |
| Health-aware A* | 38.2 % | 38.0 % | 36.7 % |
| Keszocze 2017 | 37.9 % | 39.3 % | 35.7 % |
| A* | 31.1 % | 32.9 % | 26.8 % |

Kendall tau 30 x 30 vs 20 x 20, 45 x 45: 0.80, 1.00
Lead of our router over the next best: 30 x 30: +4.0 [+2.8, +5.2] vs Shiro 2022; 20 x 20: +3.0 [+2.0, +3.9] vs Shiro 2022; 45 x 45: +8.7 [+7.0, +10.3] vs Shiro 2022

