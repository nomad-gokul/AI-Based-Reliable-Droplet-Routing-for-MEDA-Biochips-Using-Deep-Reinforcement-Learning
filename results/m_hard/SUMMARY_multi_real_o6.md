# Experiment 292: several droplets with a weaker shape-speed link (2 x deadline, mean over settings)

| router | 2 droplets | 4 droplets | 6 droplets |
|---|---|---|---|
| Planning in time (ours) | 100.0 % | 98.8 % | 97.5 % |
| Health-aware A* (sequential) | 97.5 % (-2.5 [-6.2, +0.0]) | 93.8 % (-5.0 [-11.2, +0.0]) | 78.8 % (-18.8 [-26.3, -11.2]) |
| Shiro 2022 (sequential) | 91.2 % (-8.8 [-15.0, -3.8]) | 91.2 % (-7.5 [-15.0, -1.3]) | 80.0 % (-17.5 [-25.0, -10.0]) |
| Sequential reshaping (ours) | 98.8 % (-1.3 [-3.8, +0.0]) | 97.5 % (-1.2 [-3.8, +0.0]) | 92.5 % (-5.0 [-10.0, -1.2]) |

Brackets: minus planning in time (ours), 95 % paired bootstrap CI over tasks.
