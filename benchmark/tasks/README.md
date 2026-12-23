# MEDA routing benchmark: frozen task sets

`v1.0/` holds the frozen task sets: one `.npz` per (track, setting) plus `manifest.json` with the
SHA-256 of every file. Built by `experiments/build_tasksets_v1.py`; generators and seeds in
`medaroute/tasksets.py`.

| Track | Settings in v1.0 | Tasks per setting | Stored per task | Source of the generator |
|---|---|---|---|---|
| B blockage sweep | `soft`, `soft_worn`, `hard_worn` x b = 0.10 ... 0.90 | 300 | seed, start, goal, least steps (-1 = goal unreachable) | Exp 6 |
| R reshaping under blockage | `soft` x b = 0.10 ... 0.90; `hard` x b = 0.02 ... 0.20 (Exp 9's levels) | 300 | seed, start, goal, least steps of a reshaping droplet | Exp 9 |
| ML multi-droplet, large | 4 droplets on 30x30, 3 droplets on 40x40, b = 0.2, 0.3, 0.4 | 100 (minus chips where the droplets cannot be placed) | as M, plus the Exp 20 task index | Exp 20 (test tasks) |
| S sensing cost (sequence) | wear parameters `pcb` (Elfar TCAD 2023) and `sim` (Elfar TCAD 2022) | 20 chips x 1,500 jobs | per chip: sites, job list, least time T_r3 and T_r2 | Exp 17 |
| L lifetime wear (sequence) | `simple` and `elfar` wear | chips 2-11 x 1,500 jobs | per chip: sites, job list, T_r3, T_r2 | Exp 11 |
| LG Liang meda-env | n = 2, 3, 4 droplets x per_degrade 0, 0.5, 1.0 | 5 chips x 2,000 games | per game: droplet starts and goals (cell centres) | Exp 21 (needs Liang's `meda.py`) |
| M multi-droplet (30x30) | k = 2, 3 droplets x b = 0.10 ... 0.80 | 200 | seed, k starts, k goals, least time | Exp 12 / 13 |
| D hidden defects (sequence) | hidden 5 %, cluster 1 or 2 | 10 chips x 1,000 jobs | per chip: 6 sites, the job list, T_r3, T_r2 | Exp 18 (the first 400 jobs are the Exp 18 jobs) |

The chips themselves (health and blocked maps, hidden-defect maps) are **not stored**: they are
regenerated from the seeds, and `load(track, setting, chips=True)` refuses them if their SHA-256
differs from the fingerprint frozen in the file. Any change in the generator code therefore fails
loudly instead of silently changing the benchmark.

    from medaroute import tasksets
    ts = tasksets.load("M", "k3_b0.50", chips=True)
    ts["start"], ts["goal"], ts["least_time"], ts["chips"]

Deadline rule (all tracks): a task is on time if the droplet(s) arrive with `t <= ceil(s * T)`,
T = least time on the task's fresh chip, s = 1.5 (B, R, D, S, L) or 2.0 (M, ML); eventual budget 10 T.
Sequence tracks store T twice: `T_r3` (volume-12 shapes up to aspect ratio 3, the deadline of
Exps 11, 17, 18) and `T_r2` (only 3x4 and 4x3, Elfar's 2:1 limit), proposed as the v1.0 deadline.
LG keeps Liang et al.'s own step limit.

Still to come: track A (bioassays; needs the UCR MFSimStatic assay files, academic licence, not
redistributed) and train / validation seed ranges.
