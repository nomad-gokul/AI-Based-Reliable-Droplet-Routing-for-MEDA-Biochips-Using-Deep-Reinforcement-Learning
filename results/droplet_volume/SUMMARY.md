# Experiment 54: droplet volume

## V-soft

| router | 12 (frozen) | 6 | 20 | 24 |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 50.7 % | 44.4 % | 43.0 % |
| Health-aware A* | 37.6 % | 36.6 % | 39.7 % | 32.3 % |
| Shiro 2022 | 32.9 % | 28.6 % | 35.8 % | 34.6 % |
| A* | 21.2 % | 15.1 % | 24.0 % | 21.6 % |

Kendall tau 12 vs 6, 20, 24: 1.00, 1.00, 0.67
Lead of our router over the next best: 12: +9.6 [+7.2, +11.9] vs Health-aware A*; 6: +14.1 [+11.4, +17.0] vs Health-aware A*; 20: +4.8 [+3.0, +6.7] vs Health-aware A*; 24: +8.4 [+6.4, +10.6] vs Shiro 2022

## V-hard

| router | 12 (frozen) | 6 | 20 | 24 |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 61.0 % | 43.3 % | 41.8 % |
| Shiro 2022 | 48.1 % | 50.2 % | 40.3 % | 39.1 % |
| Health-aware A* | 38.2 % | 40.9 % | 33.8 % | 28.2 % |
| A* | 31.1 % | 27.1 % | 29.5 % | 24.3 % |

Kendall tau 12 vs 6, 20, 24: 1.00, 1.00, 1.00
Lead of our router over the next best: 12: +4.0 [+2.8, +5.2] vs Shiro 2022; 6: +10.8 [+9.3, +12.2] vs Shiro 2022; 20: +3.0 [+2.1, +4.0] vs Shiro 2022; 24: +2.7 [+1.9, +3.7] vs Shiro 2022

