# Experiment 238: planning time per task against chip size (ms, median / 90th percentile over 30 tasks at each board's middle setting)

| router | V-soft-elfar | V-soft-elfar-s60 | V-soft-s90 | V-soft-elfar-real | V-hard-elfar-real |
|---|---|---|---|---|---|
| astar | 1.2 / 4.2 | 5.1 / 11.2 | 7.3 / 13.7 | 2.0 / 7.6 | 1.8 / 5.0 |
| health-astar | 4.9 / 11.4 | 15.5 / 32.1 | 17.1 / 36.4 | 9.1 / 26.6 | 3.4 / 8.2 |
| keszocze2017 | 3.0 / 8.5 | 9.5 / 32.5 | 12.2 / 33.5 | 4.8 / 17.2 | 5.3 / 16.6 |
| shiro2022 | 5.6 / 13.7 | 19.7 / 40.6 | 20.1 / 68.7 | 12.1 / 35.3 | 8.2 / 28.7 |
| hv-reshaping | 18.2 / 38.8 | 55.7 / 116.9 | 59.5 / 132.8 | 39.5 / 92.6 | 13.3 / 32.1 |
| deadline-dp | 85.4 / 129.3 | 446.2 / 581.7 | 989.2 / 1624.7 | 217.2 / 335.9 | 114.2 / 170.7 |

Chip sizes: V-soft-elfar 30 x 30, V-soft-elfar-s60 60 x 60, V-soft-s90 90 x 90, V-soft-elfar-real 30 x 60, V-hard-elfar-real 30 x 60
