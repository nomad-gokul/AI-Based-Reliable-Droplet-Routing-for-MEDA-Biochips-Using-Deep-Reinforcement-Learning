# MEDA routing benchmark: frozen task sets

`v1.0/` holds the frozen task sets: one `.npz` per (track, setting) plus `manifest.json` with the
SHA-256 of every file. Built by `experiments/build_tasksets_v1.py`; generators and seeds in
`medaroute/tasksets.py`.

| Track | Settings in v1.0 | Tasks per setting | Stored per task | Source of the generator |
|---|---|---|---|---|
| B blockage sweep | `soft`, `soft_worn`, `hard_worn` x b = 0.10 ... 0.90 | 300 | seed, start, goal, least steps (-1 = goal unreachable) | Exp 6 |
| R reshaping under blockage | `soft`, `hard` x b = 0.10 ... 0.90 | 300 | seed, start, goal | Exp 9 |
| M multi-droplet (30x30) | k = 2, 3 droplets x b = 0.10 ... 0.80 | 200 | seed, k starts, k goals, least time | Exp 12 / 13 |
| D hidden defects (sequence) | hidden 5 %, cluster 1 or 2 | 10 chips x 1,000 jobs | per chip: 6 sites, the job list | Exp 18 (the first 400 jobs are the Exp 18 jobs) |

The chips themselves (health and blocked maps, hidden-defect maps) are **not stored**: they are
regenerated from the seeds, and `load(track, setting, chips=True)` refuses them if their SHA-256
differs from the fingerprint frozen in the file. Any change in the generator code therefore fails
loudly instead of silently changing the benchmark.

    from medaroute import tasksets
    ts = tasksets.load("M", "k3_b0.50", chips=True)
    ts["start"], ts["goal"], ts["least_time"], ts["chips"]

Deadline rule (all tracks): a task is on time if the droplet(s) arrive with `t <= ceil(s * T)`,
T = least time on the task's fresh chip, s = 1.5 (B, R, D) or 2.0 (M); eventual budget 10 T.

Still to come (backlog Q1b): tracks L, S, A, LG and the 4-droplet / 40x40 multi-droplet sets.
