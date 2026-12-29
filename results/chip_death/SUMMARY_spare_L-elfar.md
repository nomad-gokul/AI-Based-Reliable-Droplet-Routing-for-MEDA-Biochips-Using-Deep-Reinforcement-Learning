# Experiment 136: a spare position per site (L-elfar, 10 chips x 1,000 jobs)

| router | sites | success | successful jobs per chip | last success (mean) | equals stored result |
|---|---|---|---|---|---|
| hv-reshaping | fixed | 27.1 % | 271 | 694 | True |
| hv-reshaping | two per site | 29.3 % | 293 | 808 |  |
| health-astar | fixed | 23.4 % | 234 | 611 | True |
| health-astar | two per site | 25.5 % | 255 | 686 |  |

hv-reshaping: successful jobs with spare sites / fixed sites = x 1.08 [1.06, 1.10], higher on 10/10 chips

health-astar: successful jobs with spare sites / fixed sites = x 1.09 [1.07, 1.11], higher on 10/10 chips
ours minus health-aware A*, both with spare sites: +38 successful jobs per chip, ahead on 10/10 chips
