# Experiment 146: a biased health sensor (Elfar's move model, 3 bits)

| track | sensor | ours | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* | ours minus Shiro 2022 |
|---|---|---|---|---|---|---|---|
| V-soft-elfar | exact reading | 46.4 % | 37.2 % | 25.4 % | 6.7 % | +9.2 [+6.8, +11.7] | +21.0 [+18.1, +24.0] |
| V-soft-elfar | reads +0.25 | 45.6 % | 36.6 % | 25.4 % | 6.7 % | +9.0 [+6.4, +11.4] | +20.1 [+17.2, +23.0] |
| V-soft-elfar | reads -0.25 | 41.2 % | 37.8 % | 25.4 % | 6.7 % | +3.4 [+0.8, +6.1] | +15.8 [+13.0, +18.6] |
| V-hard-elfar | exact reading | 30.9 % | 21.9 % | 19.5 % | 7.1 % | +8.9 [+7.1, +10.7] | +11.4 [+9.3, +13.3] |
| V-hard-elfar | reads +0.25 | 30.5 % | 22.2 % | 19.5 % | 7.1 % | +8.3 [+6.6, +10.0] | +11.0 [+9.2, +12.9] |
| V-hard-elfar | reads -0.25 | 22.7 % | 19.5 % | 19.5 % | 7.1 % | +3.2 [+1.4, +5.0] | +3.2 [+1.3, +5.1] |
