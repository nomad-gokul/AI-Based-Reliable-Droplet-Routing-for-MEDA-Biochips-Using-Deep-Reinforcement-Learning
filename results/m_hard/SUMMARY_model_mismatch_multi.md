# Experiment 180: several droplets with a wrong move model (M-hard-r, 2 x deadline, mean over settings)

| router | p ** 0.7 | p (frozen) | p ** 1.5 |
|---|---|---|---|
| Joint-on-time, CBS limit 5 | 98.2 % (+0.5 [-0.0, +1.1]) | 95.7 % (+2.0 [+0.9, +3.2]) | 77.9 % (+3.8 [+1.9, +5.6]) |
| Joint planning (ours) | 97.7 % | 93.8 % | 74.1 % |
| Sequential reshaping (ours) | 72.6 % (-25.1 [-28.1, -22.2]) | 68.6 % (-25.1 [-28.0, -22.2]) | 52.4 % (-21.8 [-24.9, -18.7]) |
| Shiro 2022 (sequential) | 71.1 % (-26.6 [-29.6, -23.6]) | 66.6 % (-27.1 [-30.1, -24.1]) | 44.5 % (-29.6 [-33.0, -26.1]) |
| Health-aware A* (sequential) | 53.5 % (-44.2 [-47.4, -41.0]) | 48.9 % (-44.9 [-48.1, -41.6]) | 34.5 % (-39.6 [-43.2, -35.9]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
