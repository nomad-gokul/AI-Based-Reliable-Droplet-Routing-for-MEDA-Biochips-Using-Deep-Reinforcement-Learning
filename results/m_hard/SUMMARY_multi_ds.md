# Experiment 209: several droplets under Shiro et al.'s diagonal rule (M-hard-r, 2 x deadline, mean over settings)

| router | max(h, w) (frozen) | h + w |
|---|---|---|
| Joint planning (ours) | 93.8 % | 95.4 % |
| Sequential reshaping (ours) | 68.6 % (-25.1 [-28.0, -22.2]) | 71.6 % (-23.8 [-26.6, -20.9]) |
| Shiro 2022 (sequential) | 66.6 % (-27.1 [-30.1, -24.1]) | 69.1 % (-26.2 [-29.2, -23.2]) |
| Health-aware A* (sequential) | 48.9 % (-44.9 [-48.1, -41.6]) | 32.8 % (-62.6 [-65.9, -59.4]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
