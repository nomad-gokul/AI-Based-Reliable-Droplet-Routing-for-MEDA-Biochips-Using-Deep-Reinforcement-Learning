# Experiment 286: four to six droplets on the realistic board, fresh task set (2 x deadline, mean over settings)

| router | 4 droplets | 5 droplets | 6 droplets |
|---|---|---|---|
| Planning in time (ours) | 96.2 % | 95.0 % | 88.8 % |
| Health-aware A* (sequential) | 26.2 % (-70.0 [-80.0, -60.0]) | 16.2 % (-78.8 [-87.5, -70.0]) | 12.5 % (-76.2 [-85.0, -66.3]) |
| Shiro 2022 (sequential) | 58.8 % (-37.5 [-47.5, -27.5]) | 47.5 % (-47.5 [-58.8, -36.3]) | 32.5 % (-56.2 [-67.5, -43.8]) |
| Sequential reshaping (ours) | 65.0 % (-31.2 [-42.5, -21.2]) | 57.5 % (-37.5 [-47.5, -27.5]) | 46.2 % (-42.5 [-53.8, -31.2]) |

Brackets: minus planning in time (ours), 95 % paired bootstrap CI over tasks.
