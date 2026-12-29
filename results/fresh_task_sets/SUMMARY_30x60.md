# Experiment 203: fresh task sets on the 30 x 60 chip

## V-soft-30x60

| router | frozen | fresh |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 43.3 % | 46.6 % |
| Health-aware A* | 30.7 % | 32.2 % |
| Shiro 2022 | 27.3 % | 29.2 % |
| A* | 13.3 % | 15.0 % |
| Keszocze 2017 | 13.3 % | 15.0 % |

Kendall tau frozen vs fresh: 1.00
Lead of our router over the next best: frozen: +12.7 [+10.3, +15.1] vs Health-aware A*; fresh: +14.3 [+11.9, +16.9] vs Health-aware A*

## V-hard-30x60

| router | frozen | fresh |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 57.5 % | 55.3 % |
| Shiro 2022 | 49.1 % | 47.3 % |
| Health-aware A* | 38.1 % | 35.1 % |
| Keszocze 2017 | 33.9 % | 31.1 % |
| A* | 27.8 % | 24.6 % |

Kendall tau frozen vs fresh: 1.00
Lead of our router over the next best: frozen: +8.4 [+6.8, +10.1] vs Shiro 2022; fresh: +8.1 [+6.5, +9.6] vs Shiro 2022

## V-soft-elfar-30x60

| router | frozen | fresh |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 48.0 % | 47.1 % |
| Health-aware A* | 26.7 % | 31.9 % |
| Shiro 2022 | 14.0 % | 22.1 % |
| A* | 2.3 % | 4.7 % |
| Keszocze 2017 | 2.3 % | 4.7 % |

Kendall tau frozen vs fresh: 1.00
Lead of our router over the next best: frozen: +21.3 [+15.7, +27.0] vs Health-aware A*; fresh: +15.2 [+12.3, +18.0] vs Health-aware A*

## V-hard-elfar-30x60

| router | frozen | fresh |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 26.1 % | 29.8 % |
| Health-aware A* | 14.8 % | 15.0 % |
| Shiro 2022 | 12.9 % | 14.8 % |
| Keszocze 2017 | 5.5 % | 5.6 % |
| A* | 4.3 % | 4.4 % |

Kendall tau frozen vs fresh: 1.00
Lead of our router over the next best: frozen: +11.3 [+9.5, +13.2] vs Health-aware A*; fresh: +14.8 [+12.6, +17.2] vs Health-aware A*

