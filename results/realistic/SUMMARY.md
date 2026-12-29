# Experiment 220: the most realistic board (30 x 60, Elfar move model, Shiro diagonal rule, 2 x 2 faults)

| board | settings | Health- and velocity-aware reshaping (ours) | Shiro 2022 | Keszocze 2017 | Health-aware A* | A* | lead of ours (95 % CI) |
|---|---|---|---|---|---|---|---|
| V-soft-elfar | 3 | 46.4 % | 25.4 % | 6.7 % | 37.2 % | 6.7 % | +9.2 [+6.8, +11.7] vs Health-aware A* |
| V-soft-elfar-30x60 | 1 | 48.0 % | 14.0 % | 2.3 % | 26.7 % | 2.3 % | +21.3 [+15.7, +27.0] vs Health-aware A* |
| V-soft-elfar-ds | 2 | 49.0 % | 22.7 % | 0.7 % | 13.5 % | 0.7 % | +26.3 [+22.5, +30.2] vs Shiro 2022 |
| V-soft-elfar-c2 | 3 | 47.9 % | 23.3 % | 9.3 % | 42.0 % | 9.3 % | +5.9 [+3.6, +8.2] vs Health-aware A* |
| V-soft-elfar-30x60-c2 | 3 | 52.8 % | 17.4 % | 5.8 % | 39.8 % | 5.8 % | +13.0 [+10.3, +15.7] vs Health-aware A* |
| V-soft-elfar-real | 2 | 48.7 % | 12.7 % | 1.0 % | 13.5 % | 1.0 % | +35.2 [+31.3, +39.0] vs Health-aware A* |
| V-hard-elfar | 5 | 30.9 % | 19.5 % | 8.7 % | 21.9 % | 7.1 % | +8.9 [+7.1, +10.7] vs Health-aware A* |
| V-hard-elfar-30x60 | 5 | 26.1 % | 12.9 % | 5.5 % | 14.8 % | 4.3 % | +11.3 [+9.5, +13.2] vs Health-aware A* |
| V-hard-elfar-ds | 6 | 41.7 % | 27.7 % | 3.9 % | 14.7 % | 3.0 % | +14.0 [+12.1, +16.0] vs Shiro 2022 |
| V-hard-elfar-c2 | 8 | 34.8 % | 20.3 % | 7.7 % | 28.3 % | 7.5 % | +6.5 [+5.1, +8.1] vs Health-aware A* |
| V-hard-elfar-30x60-c2 | 7 | 34.2 % | 16.3 % | 4.0 % | 19.2 % | 4.0 % | +15.0 [+13.1, +16.8] vs Health-aware A* |
| V-hard-elfar-real | 8 | 50.2 % | 30.1 % | 1.2 % | 11.4 % | 1.2 % | +20.0 [+18.2, +22.0] vs Shiro 2022 |

Over a chip's life (10 chips x 1,000 jobs, per-job success; Exp 221):

| track | ours | health-aware A* | Shiro 2022 | ours minus the better of the two (95 % CI, chips ahead) |
|---|---|---|---|---|
| L-elfar | 27.1 % | 23.4 % | 21.7 % | +3.7 [+2.9, +4.5], 10/10 |
| L-elfar-30x60 | 31.5 % | 22.9 % | 21.3 % | +8.6 [+7.4, +9.9], 10/10 |
| L-elfar-ds | 32.0 % | 16.1 % | 25.2 % | +6.8 [+6.0, +7.7], 10/10 |
| L-elfar-real | 37.5 % | 14.6 % | 27.4 % | +10.2 [+8.9, +11.3], 10/10 |
