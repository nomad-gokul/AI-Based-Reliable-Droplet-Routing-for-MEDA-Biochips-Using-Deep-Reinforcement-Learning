# Experiment 109: 60 x 60 chip, 8 droplets (30 and 50 % blocked, 15 tasks each, one die)

| router | on time | vs joint planning (limit 5) | without the 2 stopped tasks | s per task, median | max |
|---|---|---|---|---|---|
| seq-health-astar | 20.0 % | -46.7 [-63.3, -30.0] | 20.5 % (-48.7 [-66.9, -31.0]) | 0.2 | 1 |
| seq-hv-reshaping | 33.3 % | -33.3 [-50.0, -16.7] | 33.8 % (-35.4 [-53.6, -17.7]) | 1.7 | 5 |
| joint-hv-nodes-5 | 66.7 % | +0.0 [+0.0, +0.0] | 69.2 % (+0.0 [+0.0, +0.0]) | 11.8 | 866 (+2 stopped at 40 min) |
