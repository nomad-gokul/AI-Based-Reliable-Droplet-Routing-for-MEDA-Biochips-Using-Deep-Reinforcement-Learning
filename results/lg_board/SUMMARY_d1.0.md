# Experiment 75: LG board with the windowed space-time planner

## n2_d1.0
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    43.5%    +3.3 [+2.7, +4.0]    799   +46.6 [+18.0, +77.2]     10.4       0.0 1588.8
Health-aware planner                         5    40.2%    +0.0 [+0.0, +0.0]    752      +0.0 [+0.0, +0.0]      7.8       0.0 1542.0
Planner (health-blind)                       5    32.0%    -8.2 [-8.9, -7.4]    565 -186.6 [-199.4, -174.0]      7.8       0.0 1189.0
Static router (Liang baseline)               5    24.5% -15.7 [-16.6, -14.4]    330 -422.0 [-538.8, -305.2]      1.8       0.0 1270.0
```

## n3_d1.0
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    17.7%    +3.0 [+2.6, +3.5]    367   +78.6 [+9.4, +159.4]      4.6       0.0 1694.4
Health-aware planner                         5    14.7%    +0.0 [+0.0, +0.0]    289      +0.0 [+0.0, +0.0]      2.8       0.0 1652.6
Planner (health-blind)                       5    11.2%    -3.5 [-4.2, -2.7]    252  -36.4 [-102.2, +35.0]      2.8       0.0 1420.8
Static router (Liang baseline)               5     5.4%   -9.3 [-10.3, -8.2]     50 -238.6 [-292.4, -173.8]      0.2       0.0 1468.8
```

## n4_d1.0
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5     7.5%    +2.3 [+2.0, +2.6]    122   +61.4 [+30.6, +93.3]      1.8       0.0 1728.6
Health-aware planner                         5     5.3%    +0.0 [+0.0, +0.0]     61      +0.0 [+0.0, +0.0]      1.0       0.0 1706.4
Planner (health-blind)                       5     4.2%    -1.0 [-1.4, -0.5]     51    -10.0 [-26.0, +0.4]      1.0       0.0 1546.4
Static router (Liang baseline)               5     0.7%    -4.5 [-4.7, -4.3]     50    -10.6 [-26.2, -0.4]      0.2       0.0 1578.6
```

## pooled
```
reference: Health-aware planner; settings: 3
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                 15    22.9%    +2.9 [+2.6, +3.2]    429   +62.2 [+35.1, +92.1]      5.6       0.0 1670.6
Health-aware planner                        15    20.1%    +0.0 [+0.0, +0.0]    367      +0.0 [+0.0, +0.0]      3.9       0.0 1633.7
Planner (health-blind)                      15    15.8%    -4.2 [-4.6, -3.8]    289  -77.7 [-100.5, -54.1]      3.9       0.0 1385.4
Static router (Liang baseline)              15    10.2%   -9.9 [-10.3, -9.3]    143 -223.7 [-266.3, -179.1]      0.7       0.0 1439.1
```

