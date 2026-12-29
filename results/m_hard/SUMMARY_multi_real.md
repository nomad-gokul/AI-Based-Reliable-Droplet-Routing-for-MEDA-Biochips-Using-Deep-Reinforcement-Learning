# Experiment 222: several droplets with every realism option (M-hard-r-real, 2 x deadline, mean over settings)

| router | 30 x 60, Elfar model | + h + w diagonals, 2 x 2 walls |
|---|---|---|
| Joint planning (ours) | 84.5 % | 98.3 % |
| Sequential reshaping (ours) | 66.8 % (-17.8 [-22.0, -13.7]) | 89.8 % (-8.5 [-11.5, -5.8]) |
| Health-aware A* (sequential) | 35.5 % (-49.0 [-54.0, -43.8]) | 45.0 % (-53.2 [-58.2, -48.5]) |
| Shiro 2022 (sequential) | 31.8 % (-52.8 [-57.8, -47.5]) | 74.2 % (-24.0 [-28.2, -20.0]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
