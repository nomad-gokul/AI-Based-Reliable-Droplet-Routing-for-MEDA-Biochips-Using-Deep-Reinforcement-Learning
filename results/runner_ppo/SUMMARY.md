# Experiment 33: Exp 7's PPO agents on track B soft12

99 of 99 setting x router rows equal Exp 7 (on-time with '<=', eventual)

## v1.0 score (1.5x, reference health-aware A*)

```
deadline 1.5x, reference: Health-aware A*; tiers: easy 2, medium 3, hard 2, stress 1, excluded 1

router                                                medium+hard on-time     vs ref (pts, 95% CI)  stress eventual      time / ref (95% CI)
Health-aware A*                                                     42.7%        +0.0 [+0.0, +0.0]            79.3%     1.000 [1.000, 1.000]
Health-aware PPO (warm start), seed 2                               40.6%        -2.1 [-2.9, -1.2]            76.3%     1.043 [1.035, 1.052]
Health-aware PPO (warm start), seed 0                               40.6%        -2.1 [-3.0, -1.2]            75.0%     1.033 [1.027, 1.039]
Health-aware PPO (warm start), seed 1                               40.2%        -2.5 [-3.4, -1.5]            71.7%     1.101 [1.088, 1.115]
PPO (health map), seed 2                                            34.2%       -8.5 [-10.0, -7.0]            55.3%     1.143 [1.129, 1.158]
A*                                                                  34.0%       -8.7 [-10.1, -7.3]            62.0%     1.136 [1.123, 1.150]
PPO (no health), seed 1                                             33.1%       -9.6 [-11.2, -8.1]            55.0%     1.160 [1.145, 1.176]
PPO (health map), seed 0                                            32.9%       -9.7 [-11.3, -8.2]            34.0%     1.164 [1.147, 1.182]
PPO (no health), seed 2                                             32.6%      -10.1 [-11.7, -8.5]            53.0%     1.165 [1.149, 1.181]
PPO (no health), seed 0                                             32.3%      -10.3 [-11.9, -8.8]            56.0%     1.163 [1.148, 1.178]
PPO (health map), seed 1                                            29.9%     -12.8 [-14.5, -11.1]            43.3%     1.184 [1.168, 1.201]
```

## Seed means

- soft12_b0.10 PPO (no health): mean over 3 seeds 94.9 % (min 94.7, max 95.0)
- soft12_b0.10 PPO (health map): mean over 3 seeds 94.1 % (min 93.3, max 94.7)
- soft12_b0.10 Health-aware PPO (warm start): mean over 3 seeds 97.3 % (min 97.0, max 97.7)
- soft12_b0.20 PPO (no health): mean over 3 seeds 88.7 % (min 87.7, max 89.3)
- soft12_b0.20 PPO (health map): mean over 3 seeds 87.4 % (min 86.0, max 89.0)
- soft12_b0.20 Health-aware PPO (warm start): mean over 3 seeds 94.3 % (min 94.0, max 94.7)
- soft12_b0.30 PPO (no health): mean over 3 seeds 64.7 % (min 63.3, max 65.7)
- soft12_b0.30 PPO (health map): mean over 3 seeds 63.9 % (min 58.7, max 67.3)
- soft12_b0.30 Health-aware PPO (warm start): mean over 3 seeds 73.2 % (min 72.7, max 74.0)
- soft12_b0.40 PPO (no health): mean over 3 seeds 49.4 % (min 48.3, max 50.0)
- soft12_b0.40 PPO (health map): mean over 3 seeds 50.3 % (min 47.0, max 52.3)
- soft12_b0.40 Health-aware PPO (warm start): mean over 3 seeds 62.4 % (min 62.3, max 62.7)
- soft12_b0.50 PPO (no health): mean over 3 seeds 31.4 % (min 30.0, max 32.3)
- soft12_b0.50 PPO (health map): mean over 3 seeds 29.1 % (min 27.3, max 32.0)
- soft12_b0.50 Health-aware PPO (warm start): mean over 3 seeds 38.0 % (min 36.3, max 39.0)
- soft12_b0.60 PPO (no health): mean over 3 seeds 12.2 % (min 11.7, max 12.7)
- soft12_b0.60 PPO (health map): mean over 3 seeds 12.8 % (min 11.7, max 14.0)
- soft12_b0.60 Health-aware PPO (warm start): mean over 3 seeds 19.1 % (min 18.7, max 19.3)
- soft12_b0.70 PPO (no health): mean over 3 seeds 5.6 % (min 5.0, max 6.0)
- soft12_b0.70 PPO (health map): mean over 3 seeds 5.6 % (min 4.7, max 6.0)
- soft12_b0.70 Health-aware PPO (warm start): mean over 3 seeds 9.6 % (min 9.3, max 10.0)
- soft12_b0.80 PPO (no health): mean over 3 seeds 2.9 % (min 2.3, max 3.3)
- soft12_b0.80 PPO (health map): mean over 3 seeds 2.1 % (min 1.3, max 3.3)
- soft12_b0.80 Health-aware PPO (warm start): mean over 3 seeds 4.3 % (min 4.0, max 4.7)
- soft12_b0.90 PPO (no health): mean over 3 seeds 1.0 % (min 1.0, max 1.0)
- soft12_b0.90 PPO (health map): mean over 3 seeds 0.4 % (min 0.3, max 0.7)
- soft12_b0.90 Health-aware PPO (warm start): mean over 3 seeds 1.4 % (min 1.3, max 1.7)
