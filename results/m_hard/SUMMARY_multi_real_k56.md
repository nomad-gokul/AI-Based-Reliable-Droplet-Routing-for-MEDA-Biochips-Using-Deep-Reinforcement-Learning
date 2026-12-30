# Experiment 274: five and six droplets on the realistic board (2 x deadline, mean over settings)

| router | 5 droplets | 6 droplets |
|---|---|---|
| Joint planning, CBS limit 5 | 96.2 % | 93.7 % |
| Health-aware A* (sequential) | 13.7 % (-82.5 [-90.0, -73.8]) | 6.2 % (-87.5 [-93.8, -80.0]) |
| Shiro 2022 (sequential) | 41.2 % (-55.0 [-66.2, -43.8]) | 28.8 % (-65.0 [-75.0, -55.0]) |
| Sequential reshaping (ours) | 61.3 % (-35.0 [-45.0, -25.0]) | 42.5 % (-51.2 [-61.3, -40.0]) |

Brackets: minus joint planning (CBS limit 5), 95 % paired bootstrap CI over tasks.
