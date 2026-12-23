# Experiment 29: tracks LG and L through the runner

## Part 2: benchmark v1.0

LG v1.0 run: 1 s
### LG_v1_n2_d0.5
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Health-aware planner                         5    89.4%    +0.0 [+0.0, +0.0]   2000      +0.0 [+0.0, +0.0]      7.8       0.0  470.6
Planner (health-blind)                       5    88.7%    -0.7 [-1.0, -0.4]   2000      +0.0 [+0.0, +0.0]      7.8       0.0  445.0
Static router (Liang baseline)               5    64.7% -24.7 [-25.8, -23.8]    879 -1121.0 [-1587.8, -536.2]      1.8       0.0  473.8
```
### LG_v1_n3_d0.5
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Health-aware planner                         5    68.6%    +0.0 [+0.0, +0.0]   1497      +0.0 [+0.0, +0.0]      2.8       0.0  584.8
Planner (health-blind)                       5    67.4%    -1.2 [-2.2, -0.1]   1205 -292.4 [-982.2, +325.0]      2.8       0.0  571.0
Static router (Liang baseline)               5    25.2% -43.4 [-44.6, -42.0]     50 -1447.0 [-1844.8, -1049.2]      0.2       0.0  565.2
```
### LG_v1_n4_d0.5
```
reference: Health-aware planner; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Health-aware planner                         5    45.6%    +0.0 [+0.0, +0.0]     60      +0.0 [+0.0, +0.0]      1.0       0.0  656.6
Planner (health-blind)                       5    44.4%    -1.3 [-2.3, -0.5]     51     -8.6 [-27.0, +2.8]      1.0       0.0  649.8
Static router (Liang baseline)               5     6.2% -39.5 [-40.3, -38.6]     50    -10.0 [-28.0, +0.0]      0.2       0.0  632.4
```
### LG_v1_pooled
```
reference: Health-aware planner; settings: 3
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Health-aware planner                        15    67.9%    +0.0 [+0.0, +0.0]   1186      +0.0 [+0.0, +0.0]      3.9       0.0  570.7
Planner (health-blind)                      15    66.8%    -1.1 [-1.6, -0.6]   1085 -100.3 [-333.9, +106.0]      3.9       0.0  555.3
Static router (Liang baseline)              15    32.0% -35.8 [-36.4, -35.2]    326 -859.3 [-1066.6, -627.3]      0.7       0.0  557.1
```
L v1.0 run: 162 s
### L_v1_simple
```
reference: Health- and velocity-aware reshaping; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Health- and velocity-aware reshaping        10    48.3%    +0.0 [+0.0, +0.0]    356      +0.0 [+0.0, +0.0]    104.9       0.0  194.2
+ wear anticipation (new)                   10    47.3%    -1.0 [-1.9, -0.2]    327    -29.3 [-62.3, +0.4]     93.2       0.0  181.4
Health-aware A* (fixed shape)               10    38.2%  -10.1 [-10.9, -9.3]    261  -94.8 [-127.7, -61.5]     73.0       0.0  193.9
Velocity-aware routing [Shiro 2022]         10    35.6% -12.7 [-14.1, -11.3]    250 -105.8 [-145.9, -66.1]     80.6       0.0  205.1
```
### L_v1_elfar
```
reference: Health- and velocity-aware reshaping; settings: 1
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Health- and velocity-aware reshaping        10    25.7%    +0.0 [+0.0, +0.0]    270      +0.0 [+0.0, +0.0]    100.3       0.0  244.3
Health-aware A* (fixed shape)               10    22.4%    -3.2 [-3.9, -2.5]    236   -34.2 [-47.4, -22.4]     82.4       0.0  290.5
Velocity-aware routing [Shiro 2022]         10    19.5%    -6.2 [-6.7, -5.6]    210   -60.5 [-71.5, -49.2]     86.1       0.0  276.5
+ wear anticipation (new)                   10    16.8%   -8.9 [-10.2, -7.5]    170 -100.4 [-118.4, -82.9]     28.8       0.0  319.7
```
### L_v1_pooled
```
reference: Health- and velocity-aware reshaping; settings: 2
router                                   chips  on-time         vs ref (pts)   life          vs ref (jobs) 1st fail reads/job   dead
Health- and velocity-aware reshaping        20    37.0%    +0.0 [+0.0, +0.0]    313      +0.0 [+0.0, +0.0]    102.6       0.0  219.2
+ wear anticipation (new)                   20    32.0%    -4.9 [-5.7, -4.1]    248   -64.9 [-83.6, -47.1]     61.0       0.0  250.6
Health-aware A* (fixed shape)               20    30.3%    -6.7 [-7.2, -6.1]    249   -64.5 [-82.1, -47.0]     77.7       0.0  242.2
Velocity-aware routing [Shiro 2022]         20    27.6%   -9.4 [-10.2, -8.6]    230  -83.2 [-104.2, -62.8]     83.3       0.0  240.8
```
