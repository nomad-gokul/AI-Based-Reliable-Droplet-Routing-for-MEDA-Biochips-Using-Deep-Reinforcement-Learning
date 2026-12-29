# Experiment 219: ours told the true move model, on the wrong-model boards (v1.0 headline)

| board | ours | ours, told the true model | best other | oracle minus ours | ours minus best other | oracle minus best other |
|---|---|---|---|---|---|---|
| V-soft-m07 | 45.1 % | 46.8 % | Health-aware A*: 36.6 % | +1.7 [+0.3, +3.0] | +8.6 [+6.2, +10.9] | +10.2 [+7.9, +12.6] |
| V-soft-m15 | 47.2 % | 47.7 % | Health-aware A*: 41.6 % | +0.4 [-0.9, +1.8] | +5.7 [+3.6, +7.8] | +6.1 [+3.9, +8.4] |
| V-hard-m07 | 42.3 % | 42.3 % | Shiro 2022: 41.1 % | +0.0 [-0.2, +0.2] | +1.1 [+0.5, +1.8] | +1.1 [+0.5, +1.8] |
| V-hard-m15 | 31.7 % | 31.3 % | Shiro 2022: 24.9 % | -0.4 [-1.2, +0.4] | +6.7 [+5.3, +8.2] | +6.3 [+4.8, +7.9] |
