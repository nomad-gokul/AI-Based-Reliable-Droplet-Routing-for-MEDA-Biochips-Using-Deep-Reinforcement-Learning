# Experiment 184: several droplets on a 30 x 60 chip (M-hard-r, 2 x deadline, mean over settings)

| router | 30 x 30 (frozen) | 30 x 60 |
|---|---|---|
| Joint-on-time, CBS limit 5 | 95.7 % (+2.0 [+0.9, +3.2]) | 97.8 % (+0.8 [-0.5, +2.0]) |
| Joint planning (ours) | 93.8 % | 97.0 % |
| Sequential reshaping (ours) | 68.6 % (-25.1 [-28.0, -22.2]) | 76.5 % (-20.5 [-24.2, -17.0]) |
| Shiro 2022 (sequential) | 66.6 % (-27.1 [-30.1, -24.1]) | 76.0 % (-21.0 [-25.0, -17.2]) |
| Health-aware A* (sequential) | 48.9 % (-44.9 [-48.1, -41.6]) | 55.5 % (-41.5 [-45.8, -37.2]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
