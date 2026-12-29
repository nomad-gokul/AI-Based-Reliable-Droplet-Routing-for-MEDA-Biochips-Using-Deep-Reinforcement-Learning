# Experiment 140: Elfar-model boards on 60 x 60

## V-soft-elfar

| router | 30 x 30 (frozen) | 60 x 60 |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | 49.7 % |
| Health-aware A* | 37.2 % | 30.3 % |
| Shiro 2022 | 25.4 % | 11.7 % |
| A* | 6.7 % | 0.3 % |
| Keszocze 2017 | 6.7 % | 0.3 % |

Kendall tau 30 x 30 vs 60 x 60: 1.00
Lead of our router over the next best: 30 x 30: +9.2 [+6.8, +11.7] vs Health-aware A*; 60 x 60: +19.3 [+14.0, +24.7] vs Health-aware A*

## V-hard-elfar

| router | 30 x 30 (frozen) | 60 x 60 |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | 24.3 % |
| Health-aware A* | 21.9 % | 12.6 % |
| Shiro 2022 | 19.5 % | 10.4 % |
| Keszocze 2017 | 8.7 % | 2.6 % |
| A* | 7.1 % | 2.1 % |

Kendall tau 30 x 30 vs 60 x 60: 1.00
Lead of our router over the next best: 30 x 30: +8.9 [+7.1, +10.7] vs Health-aware A*; 60 x 60: +11.8 [+9.7, +13.9] vs Health-aware A*

