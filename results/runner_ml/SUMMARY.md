# Experiment 31: track ML through the runner

Part 1: 600 of 600 tasks give Exp 20's 'Joint plan (Exp 13)' test value exactly (328 s)

Part 2 run: 374 s

## v1.0 (2x, t <= D), reference joint planning

```
deadline 2.0x, reference: Joint planning + joint re-planning (new); tiers: easy 5, medium 1

router                                                medium+hard on-time     vs ref (pts, 95% CI)  stress eventual      time / ref (95% CI)
Joint planning + joint re-planning (new)                            74.0%        +0.0 [+0.0, +0.0]                -     1.000 [1.000, 1.000]
Sequential reshaping (Experiment 12)                                36.0%     -38.0 [-49.0, -27.0]                -     1.283 [1.214, 1.357]
Health-aware A* (fixed shape) (sequential)                          27.0%     -47.0 [-58.0, -36.0]                -     1.371 [1.296, 1.451]
Velocity-aware routing [Shiro 2022] (sequential)                    25.0%     -49.0 [-59.0, -38.0]                -     1.372 [1.301, 1.446]
```
