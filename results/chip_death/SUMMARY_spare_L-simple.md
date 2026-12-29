# Experiment 136: a spare position per site (L-simple, 10 chips x 1,000 jobs)

| router | sites | success | successful jobs per chip | last success (mean) | equals stored result |
|---|---|---|---|---|---|
| hv-reshaping | fixed | 48.7 % | 487 | 997 | True |
| hv-reshaping | two per site | 52.5 % | 525 | 998 |  |
| health-astar | fixed | 38.9 % | 389 | 996 | True |
| health-astar | two per site | 42.6 % | 426 | 997 |  |

hv-reshaping: successful jobs with spare sites / fixed sites = x 1.09 [1.03, 1.16], higher on 8/10 chips

health-astar: successful jobs with spare sites / fixed sites = x 1.11 [1.04, 1.18], higher on 9/10 chips
ours minus health-aware A*, both with spare sites: +99 successful jobs per chip, ahead on 10/10 chips
