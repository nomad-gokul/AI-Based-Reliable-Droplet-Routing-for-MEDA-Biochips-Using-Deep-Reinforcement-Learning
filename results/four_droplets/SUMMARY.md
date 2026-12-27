# Experiment 63: four droplets (M-k4)

| setting | Health-aware A* (sequential) | Sequential reshaping (ours) | Joint planning (ours) | Joint planning, plan chosen for the deadline |
|---|---|---|---|---|
| k4_b0.30 | 44.0 % | 49.0 % | 91.0 % | 94.0 % |
| k4_b0.40 | 23.0 % | 36.0 % | 74.0 % | 79.0 % |
| k4_b0.50 | 14.0 % | 17.0 % | 35.0 % | 35.0 % |

Mean over the three settings, and difference from joint planning (pts, 95 % paired CI):

- Health-aware A* (sequential): 27.0 %, -39.7 [-45.7, -33.7]
- Sequential reshaping (ours): 34.0 %, -32.7 [-38.7, -26.7]
- Joint planning (ours): 66.7 %, +0.0 [+0.0, +0.0]
- Joint planning, plan chosen for the deadline: 69.3 %, +2.7 [-0.3, +5.7]

## 5 dice per task (Experiment 68)

| setting | joint planning | plan chosen for the deadline |
|---|---|---|
| 30% | 92.0 % | 94.6 % |
| 40% | 72.0 % | 76.8 % |
| 50% | 31.8 % | 31.6 % |
| mean | 65.3 % | 67.7 % |

Difference: +2.4 [+0.6, +4.1] pts.
