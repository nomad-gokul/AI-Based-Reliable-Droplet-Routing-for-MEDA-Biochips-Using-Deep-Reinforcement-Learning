# Experiment 58: deadline-aware DP on the dice-based board

## Single droplet (headline on time, frozen tiers)

| track | DP | ours | ours + midpoint | health-aware A* | DP minus ours (pts, 95 % CI) |
|---|---|---|---|---|---|
| V-soft | 48.7 % | 47.1 % | nan % | 37.6 % | +1.6 [+0.2, +2.9] |
| V-hard | 52.7 % | 52.1 % | nan % | 38.2 % | +0.6 [-0.0, +1.3] |
| V-soft-elfar | 47.6 % | 46.4 % | 47.1 % | 37.2 % | +1.1 [-0.4, +2.8] |
| V-hard-elfar | 33.3 % | 30.9 % | 31.2 % | 21.9 % | +2.4 [+1.1, +3.7] |

## Lifetime (10 chips x 1,000 jobs): on-time jobs, jobs before the first late job, on-time lead over health-aware A*

| track | router | on time | first late job | lead over health-aware A* (pts, 95 % CI over chips) |
|---|---|---|---|---|
| L-simple | deadline-aware DP (optimal on the sensed model) | 49.3 % | 81 | +10.4 [+9.6, +11.2] |
| L-simple | Health- and velocity-aware reshaping (ours) | 48.7 % | 105 | +9.8 [+8.9, +10.8] |
| L-simple | Health-aware A* | 38.9 % | 73 | +0.0 [+0.0, +0.0] |
| L-elfar | ours + bin-midpoint estimate | 27.8 % | 103 | +4.3 [+3.4, +5.2] |
| L-elfar | deadline-aware DP (optimal on the sensed model) | 27.5 % | 110 | +4.1 [+3.4, +4.6] |
| L-elfar | Health- and velocity-aware reshaping (ours) | 27.1 % | 100 | +3.7 [+2.8, +4.5] |
| L-elfar | Health-aware A* | 23.4 % | 82 | +0.0 [+0.0, +0.0] |
