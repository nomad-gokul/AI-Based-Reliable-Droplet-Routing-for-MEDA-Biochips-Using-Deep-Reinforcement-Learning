# Experiment 214: several droplets with walls in 2 x 2 clusters (M-hard-r, 2 x deadline, mean over settings)

| router | scattered (frozen) | 2 x 2 clusters |
|---|---|---|
| Joint planning (ours) | 93.8 % | 97.5 % |
| Sequential reshaping (ours) | 68.6 % (-25.1 [-28.0, -22.2]) | 73.5 % (-24.0 [-26.9, -21.1]) |
| Shiro 2022 (sequential) | 66.6 % (-27.1 [-30.1, -24.1]) | 73.9 % (-23.6 [-26.6, -20.6]) |
| Health-aware A* (sequential) | 48.9 % (-44.9 [-48.1, -41.6]) | 69.5 % (-28.0 [-31.0, -25.0]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
