# Experiment 158: self-calibration settings (10 chips x 1,000 jobs)

| track | settings | per-job success | minus the default (95 % CI) |
|---|---|---|---|
| L-elfar-bm25 | window 2,000, every 8 (default) | 27.7 % |  |
| L-elfar-bm25 | window 500, every 8 | 27.8 % | +0.1 [-0.3, +0.5] |
| L-elfar-bm25 | window 8,000, every 8 | 27.4 % | -0.3 [-0.6, -0.1] |
| L-elfar-bm25 | window 2,000, every 32 | 27.7 % | +0.0 [-0.3, +0.3] |
| L-elfar-bm25 | window 2,000, every 2 | 27.8 % | +0.1 [-0.4, +0.4] |
| L-elfar-drift | window 2,000, every 8 (default) | 27.6 % |  |
| L-elfar-drift | window 500, every 8 | 27.4 % | -0.2 [-0.6, +0.1] |
| L-elfar-drift | window 8,000, every 8 | 27.1 % | -0.5 [-0.7, -0.3] |
| L-elfar-drift | window 2,000, every 32 | 27.3 % | -0.3 [-0.6, -0.0] |
| L-elfar-drift | window 2,000, every 2 | 27.5 % | -0.1 [-0.3, +0.2] |
