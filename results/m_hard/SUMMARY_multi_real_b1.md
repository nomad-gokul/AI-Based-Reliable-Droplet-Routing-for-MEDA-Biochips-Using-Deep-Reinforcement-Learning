# Experiment 287: several droplets on the realistic board with a 1-bit sensor (2 x deadline, mean over settings)

| router | 2 droplets | 4 droplets | 6 droplets |
|---|---|---|---|
| Planning in time (ours) | 95.0 % | 93.8 % | 93.7 % |
| Health-aware A* (sequential) | 48.8 % (-46.2 [-58.7, -33.8]) | 26.2 % (-67.5 [-78.7, -56.2]) | 10.0 % (-83.7 [-91.2, -75.0]) |
| Shiro 2022 (sequential) | 75.0 % (-20.0 [-30.0, -11.2]) | 47.5 % (-46.2 [-57.5, -35.0]) | 28.8 % (-65.0 [-75.0, -55.0]) |
| Sequential reshaping (ours) | 90.0 % (-5.0 [-11.2, +0.0]) | 60.0 % (-33.8 [-45.0, -23.8]) | 43.8 % (-50.0 [-61.3, -38.8]) |

Brackets: minus planning in time (ours), 95 % paired bootstrap CI over tasks.
