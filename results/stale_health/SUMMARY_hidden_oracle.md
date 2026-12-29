# Experiment 218: sensor-missed defects against an oracle that sees them (3 % of working electrodes)

| board | router | no defects | defects missed | defects seen (oracle) | cost of missing them (seen minus missed) |
|---|---|---|---|---|---|
| V-soft-elfar | Health- and velocity-aware reshaping (ours) | 46.4 % | 38.9 % | 42.8 % | +3.9 [+2.2, +5.6] |
| V-soft-elfar | Health-aware A* | 37.2 % | 29.0 % | 32.3 % | +3.3 [+1.8, +5.0] |
| V-soft-elfar | Shiro 2022 | 25.4 % | 20.7 % | 20.7 % | +0.0 [+0.0, +0.0] |
| V-hard-elfar | Health- and velocity-aware reshaping (ours) | 30.9 % | 25.0 % | 25.5 % | +0.5 [-0.5, +1.5] |
| V-hard-elfar | Health-aware A* | 21.9 % | 18.7 % | 18.7 % | +0.0 [-0.7, +0.7] |
| V-hard-elfar | Shiro 2022 | 19.5 % | 16.2 % | 16.2 % | +0.0 [+0.0, +0.0] |
