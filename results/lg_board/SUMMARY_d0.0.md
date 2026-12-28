# Experiment 75: LG board with the windowed space-time planner

## n2_d0.0
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    94.5%    +5.1 [+4.6, +5.6]   2000      +0.0 [+0.0, +0.0]     10.4       0.0    0.0
Health-aware planner                         5    89.4%    +0.0 [+0.0, +0.0]   2000      +0.0 [+0.0, +0.0]      7.8       0.0    0.0
Planner (health-blind)                       5    89.4%    +0.0 [+0.0, +0.0]   2000      +0.0 [+0.0, +0.0]      7.8       0.0    0.0
Static router (Liang baseline)               5    68.0% -21.4 [-22.4, -20.4]   1556 -443.8 [-1147.8, +0.0]      1.8       0.0    0.0
```

## n3_d0.0
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    81.8% +11.6 [+11.1, +11.9]   2000 +560.8 [+0.0, +1210.4]      4.6       0.0    0.0
Health-aware planner                         5    70.2%    +0.0 [+0.0, +0.0]   1439      +0.0 [+0.0, +0.0]      2.8       0.0    0.0
Planner (health-blind)                       5    70.2%    +0.0 [+0.0, +0.0]   1439      +0.0 [+0.0, +0.0]      2.8       0.0    0.0
Static router (Liang baseline)               5    30.0% -40.2 [-41.1, -39.6]     50 -1389.2 [-1950.0, -739.6]      0.2       0.0    0.0
```

## n4_d0.0
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    63.5% +15.3 [+14.3, +16.5]    921 +869.8 [+391.2, +1348.4]      1.8       0.0    0.0
Health-aware planner                         5    48.2%    +0.0 [+0.0, +0.0]     51      +0.0 [+0.0, +0.0]      1.0       0.0    0.0
Planner (health-blind)                       5    48.2%    +0.0 [+0.0, +0.0]     51      +0.0 [+0.0, +0.0]      1.0       0.0    0.0
Static router (Liang baseline)               5     8.5% -39.7 [-40.6, -38.8]     50      -1.0 [-3.0, +0.0]      0.2       0.0    0.0
```

## pooled
```
reference: Health-aware planner; settings: 3
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                 15    79.9% +10.7 [+10.2, +11.1]   1640 +476.9 [+222.2, +749.4]      5.6       0.0    0.0
Health-aware planner                        15    69.3%    +0.0 [+0.0, +0.0]   1163      +0.0 [+0.0, +0.0]      3.9       0.0    0.0
Planner (health-blind)                      15    69.3%    +0.0 [+0.0, +0.0]   1163      +0.0 [+0.0, +0.0]      3.9       0.0    0.0
Static router (Liang baseline)              15    35.5% -33.8 [-34.3, -33.3]    552 -611.3 [-915.6, -337.0]      0.7       0.0    0.0
```

