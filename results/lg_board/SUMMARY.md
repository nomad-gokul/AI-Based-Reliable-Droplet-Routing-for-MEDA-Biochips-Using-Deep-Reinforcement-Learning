# Experiment 75: LG board with the windowed space-time planner

## n2_d0.5
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    93.0%    +3.6 [+3.3, +4.0]   2000      +0.0 [+0.0, +0.0]     10.4       0.0  467.4
Health-aware planner                         5    89.4%    +0.0 [+0.0, +0.0]   2000      +0.0 [+0.0, +0.0]      7.8       0.0  470.6
Planner (health-blind)                       5    88.7%    -0.7 [-1.0, -0.4]   2000      +0.0 [+0.0, +0.0]      7.8       0.0  445.0
Static router (Liang baseline)               5    64.7% -24.7 [-25.8, -23.8]    879 -1121.0 [-1587.8, -536.2]      1.8       0.0  473.8
```

## n3_d0.5
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    76.4%    +7.9 [+6.9, +8.8]   2000 +503.0 [+105.2, +900.8]      4.6       0.0  633.4
Health-aware planner                         5    68.6%    +0.0 [+0.0, +0.0]   1497      +0.0 [+0.0, +0.0]      2.8       0.0  584.8
Planner (health-blind)                       5    67.4%    -1.2 [-2.2, -0.1]   1205 -292.4 [-982.2, +325.0]      2.8       0.0  571.0
Static router (Liang baseline)               5    25.2% -43.4 [-44.6, -42.0]     50 -1447.0 [-1844.8, -1049.2]      0.2       0.0  565.2
```

## n4_d0.5
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                  5    55.1%   +9.4 [+8.4, +10.4]    227 +167.0 [+76.6, +257.4]      1.8       0.0  737.2
Health-aware planner                         5    45.6%    +0.0 [+0.0, +0.0]     60      +0.0 [+0.0, +0.0]      1.0       0.0  656.6
Planner (health-blind)                       5    44.4%    -1.3 [-2.3, -0.5]     51     -8.6 [-27.0, +2.8]      1.0       0.0  649.8
Static router (Liang baseline)               5     6.2% -39.5 [-40.3, -38.6]     50    -10.0 [-28.0, +0.0]      0.2       0.0  632.4
```

## pooled
```
reference: Health-aware planner; settings: 3
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Windowed space-time planner                 15    74.8%    +7.0 [+6.5, +7.4]   1409 +223.3 [+88.7, +361.5]      5.6       0.0  612.7
Health-aware planner                        15    67.9%    +0.0 [+0.0, +0.0]   1186      +0.0 [+0.0, +0.0]      3.9       0.0  570.7
Planner (health-blind)                      15    66.8%    -1.1 [-1.6, -0.6]   1085 -100.3 [-333.9, +106.0]      3.9       0.0  555.3
Static router (Liang baseline)              15    32.0% -35.8 [-36.4, -35.2]    326 -859.3 [-1066.6, -627.3]      0.7       0.0  557.1
```

