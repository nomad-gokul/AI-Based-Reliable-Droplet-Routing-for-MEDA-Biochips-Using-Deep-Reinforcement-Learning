# Experiment 285: four to six droplets on the realistic board, mean-health model (2 x deadline, mean over settings)

| router | 4 droplets | 5 droplets | 6 droplets |
|---|---|---|---|
| Planning in time (ours) | 97.5 % | 97.5 % | 96.2 % |
| Health-aware A* (sequential) | 32.5 % (-65.0 [-75.0, -55.0]) | 13.8 % (-83.7 [-91.2, -76.2]) | 11.2 % (-85.0 [-92.5, -77.5]) |
| Shiro 2022 (sequential) | 62.5 % (-35.0 [-46.2, -25.0]) | 60.0 % (-37.5 [-47.5, -27.5]) | 52.5 % (-43.7 [-53.8, -33.8]) |
| Sequential reshaping (ours) | 78.8 % (-18.7 [-27.5, -10.0]) | 65.0 % (-32.5 [-42.5, -23.7]) | 57.5 % (-38.7 [-48.8, -28.7]) |

Brackets: minus planning in time (ours), 95 % paired bootstrap CI over tasks.
