# Experiment 176: a wrong move model on the Elfar boards (true step success p ** 0.7 / p / p ** 1.5)

## V-soft-elfar

| router | p ** 0.7 | p (frozen) | p ** 1.5 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 40.9 % | 46.4 % | 34.8 % |
| Health-aware A* | 32.7 % | 37.2 % | 25.0 % |
| Shiro 2022 | 19.2 % | 25.4 % | 12.8 % |
| A* | 5.1 % | 6.7 % | 2.0 % |
| Keszocze 2017 | 5.1 % | 6.7 % | 2.0 % |

Kendall tau against the frozen board: 1.00, 1.00
Lead of our router over the next best: p ** 0.7: +8.2 [+5.8, +10.7] vs Health-aware A*; p: +9.2 [+6.8, +11.7] vs Health-aware A*; p ** 1.5: +9.8 [+6.8, +12.8] vs Health-aware A*

## V-hard-elfar

| router | p ** 0.7 | p (frozen) | p ** 1.5 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.2 % | 30.9 % | 13.4 % |
| Health-aware A* | 34.5 % | 21.9 % | 9.9 % |
| Shiro 2022 | 37.7 % | 19.5 % | 6.9 % |
| Keszocze 2017 | 21.3 % | 8.7 % | 1.9 % |
| A* | 16.9 % | 7.1 % | 1.7 % |

Kendall tau against the frozen board: 0.80, 1.00
Lead of our router over the next best: p ** 0.7: +8.5 [+6.7, +10.3] vs Shiro 2022; p: +8.9 [+7.1, +10.7] vs Health-aware A*; p ** 1.5: +3.6 [+1.8, +5.3] vs Health-aware A*

