# Experiment 210: 2 x 2 fault clusters

## V-soft

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 49.3 % |
| Health-aware A* | 37.6 % | 43.0 % |
| Shiro 2022 | 32.9 % | 28.8 % |
| A* | 21.2 % | 19.7 % |
| Keszocze 2017 | 21.2 % | 19.7 % |

Kendall tau scattered vs clustered: 1.00
Lead of our router over the next best: scattered: +9.6 [+7.2, +11.9] vs Health-aware A*; clustered: +6.3 [+4.2, +8.4] vs Health-aware A*

## V-hard

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 63.3 % |
| Shiro 2022 | 48.1 % | 56.2 % |
| Health-aware A* | 38.2 % | 54.0 % |
| Keszocze 2017 | 37.9 % | 41.1 % |
| A* | 31.1 % | 40.7 % |

Kendall tau scattered vs clustered: 1.00
Lead of our router over the next best: scattered: +4.0 [+2.8, +5.2] vs Shiro 2022; clustered: +7.1 [+5.9, +8.2] vs Shiro 2022

## V-soft-elfar

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | 47.9 % |
| Health-aware A* | 37.2 % | 42.0 % |
| Shiro 2022 | 25.4 % | 23.3 % |
| A* | 6.7 % | 9.3 % |
| Keszocze 2017 | 6.7 % | 9.3 % |

Kendall tau scattered vs clustered: 1.00
Lead of our router over the next best: scattered: +9.2 [+6.8, +11.7] vs Health-aware A*; clustered: +5.9 [+3.6, +8.2] vs Health-aware A*

## V-hard-elfar

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | 34.8 % |
| Health-aware A* | 21.9 % | 28.3 % |
| Shiro 2022 | 19.5 % | 20.2 % |
| Keszocze 2017 | 8.7 % | 7.7 % |
| A* | 7.1 % | 7.5 % |

Kendall tau scattered vs clustered: 1.00
Lead of our router over the next best: scattered: +8.9 [+7.1, +10.7] vs Health-aware A*; clustered: +6.5 [+5.1, +8.1] vs Health-aware A*

## V-soft-30x60

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 43.3 % | 51.9 % |
| Health-aware A* | 30.7 % | 42.6 % |
| Shiro 2022 | 27.3 % | 21.1 % |
| A* | 13.3 % | 11.9 % |
| Keszocze 2017 | 13.3 % | 11.9 % |

Kendall tau scattered vs clustered: 1.00
Lead of our router over the next best: scattered: +12.7 [+10.3, +15.1] vs Health-aware A*; clustered: +9.3 [+6.9, +11.8] vs Health-aware A*

## V-hard-30x60

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 57.5 % | 62.0 % |
| Shiro 2022 | 49.1 % | 51.5 % |
| Health-aware A* | 38.1 % | 45.8 % |
| Keszocze 2017 | 33.9 % | 28.7 % |
| A* | 27.8 % | 28.5 % |

Kendall tau scattered vs clustered: 1.00
Lead of our router over the next best: scattered: +8.4 [+6.8, +10.1] vs Shiro 2022; clustered: +10.5 [+9.2, +11.9] vs Shiro 2022

## V-soft-elfar-30x60

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 48.0 % | 52.8 % |
| Health-aware A* | 26.7 % | 39.8 % |
| Shiro 2022 | 14.0 % | 17.4 % |
| A* | 2.3 % | 5.8 % |
| Keszocze 2017 | 2.3 % | 5.8 % |

Kendall tau scattered vs clustered: 1.00
Lead of our router over the next best: scattered: +21.3 [+15.7, +27.0] vs Health-aware A*; clustered: +13.0 [+10.3, +15.7] vs Health-aware A*

## V-hard-elfar-30x60

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 26.1 % | 34.2 % |
| Health-aware A* | 14.8 % | 19.2 % |
| Shiro 2022 | 12.9 % | 16.3 % |
| Keszocze 2017 | 5.5 % | 4.0 % |
| A* | 4.3 % | 4.0 % |

Kendall tau scattered vs clustered: 0.80
Lead of our router over the next best: scattered: +11.3 [+9.5, +13.2] vs Health-aware A*; clustered: +15.0 [+13.1, +16.8] vs Health-aware A*

