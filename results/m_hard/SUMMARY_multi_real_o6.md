# Experiment 292: several droplets with a weaker shape-speed link (2 x deadline, mean over settings)

| router | 2 droplets | 4 droplets | 6 droplets |
|---|---|---|---|
| Planning in time (ours) | 92.5 % | 87.5 % | 86.2 % |
| Health-aware A* (sequential) | 71.2 % (-21.3 [-31.2, -12.5]) | 42.5 % (-45.0 [-56.2, -33.8]) | 26.2 % (-60.0 [-71.2, -48.8]) |
| Shiro 2022 (sequential) | 43.8 % (-48.8 [-58.8, -37.5]) | 31.2 % (-56.2 [-67.5, -45.0]) | 13.8 % (-72.5 [-82.5, -61.3]) |
| Sequential reshaping (ours) | 81.2 % (-11.3 [-18.8, -3.8]) | 61.2 % (-26.2 [-36.3, -15.0]) | 37.5 % (-48.8 [-60.0, -37.5]) |

Brackets: minus planning in time (ours), 95 % paired bootstrap CI over tasks.
