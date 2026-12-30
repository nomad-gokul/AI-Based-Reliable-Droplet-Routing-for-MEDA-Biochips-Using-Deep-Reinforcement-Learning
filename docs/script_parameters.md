# Command-line options of every script

Generated from the `argparse` definitions in `experiments/`. Defaults are the values used for the reported results unless an experiment page says otherwise.

## `experiments/build_leaderboard_v1.py`

> Build the v1.0 leaderboard page (benchmark/LEADERBOARD.md) from the scored files of the runner

_No command-line options (settings are fixed in the script)._

## `experiments/build_tasksets_v1.py`

> Build the frozen benchmark task sets v1.0 (backlog Q1) and their manifest.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |

## `experiments/check_frozen_tasks.py`

> Maintainer check: every frozen track (medabench/tasks/*.json) still builds the same tasks. Rebuilds the first and the

_No command-line options (settings are fixed in the script)._

## `experiments/exp100_holm.py`

> Experiment 100: family-wise error control for the v1.0 leaderboard claims. For V-soft, V-hard (slack 1.5) and M

_No command-line options (settings are fixed in the script)._

## `experiments/exp101_per_setting.py`

> Experiment 101: does ours win in every headline setting, not just on average? For the six boards of Exp 100, the

_No command-line options (settings are fixed in the script)._

## `experiments/exp102_sequence_tests.py`

> Experiment 102: the chip-life tracks L-simple and L-elfar, ours against every other router, chip by chip: mean

_No command-line options (settings are fixed in the script)._

## `experiments/exp103_wear_rate.py`

> Experiment 103: the chip-life lead under faster and slower wear. L-elfar with Elfar's per-electrode c multiplied by

_No command-line options (settings are fixed in the script)._

## `experiments/exp105_stale_health.py`

> Experiment 105: how often must the chip's health be read? L-elfar (3-bit sensor), with the router's health map

_No command-line options (settings are fixed in the script)._

## `experiments/exp106_tier_choice.py`

> Experiment 106: do the headline gains depend on how the headline settings are chosen? v1.0 picks medium and hard

_No command-line options (settings are fixed in the script)._

## `experiments/exp107_m_hard_elfar_b1.py`

> Experiment 107: M-hard under the frontier move model with a 1-bit health sensor (track M-hard-elfar-b1), one die, fast routers (headline settings of M-hard:

_No command-line options (settings are fixed in the script)._

## `experiments/exp108_m_hard_b1_midpoint.py`

> Experiment 108: joint planning on the bin-midpoint estimate of the 1-bit sensor (track M-hard-elfar-b1), 3 dice per task (headline settings of M-hard:

_No command-line options (settings are fixed in the script)._

## `experiments/exp109_large_chip.py`

> Experiment 109: a 60 x 60 chip with 8 droplets (track M-k4's construction with size 60 and k = 8; 30 and 50 %

_No command-line options (settings are fixed in the script)._

## `experiments/exp109_summary.py`

> Experiment 109 summary: sequential routers from results/large_chip/jobs.jsonl, joint planning from

_No command-line options (settings are fixed in the script)._

## `experiments/exp10_published_baselines.py`

> Experiment 10 - Health-aware reshaping vs published MEDA routers, with a

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--mode` | `"soft"` | ["soft", "hard"] |  |
| `--levels` | `None` | float (nargs +) |  |
| `--n` | `300` | int |  |
| `--size` | `30` | int |  |
| `--volume` | `12` | int |  |
| `--slack` | `1.5` | float |  |
| `--seed_offset` | `0` | int |  |
| `--summary` | `flag` |  | combine finished runs into charts |
| `--model` | `"mean"` | ["mean", "elfar"] | move success: mean health under the droplet, or Elfar et al.'s frontier-set model                      "with a 3-bit health sensor (results go to results/published_baselines_elfar/) |
| `--out` | `None` |  |  |

## `experiments/exp111_where_wear_goes.py`

> Experiment 111: where the wear goes over a chip's life. From the stored L-elfar and L-simple results (10 chips x

_No command-line options (settings are fixed in the script)._

## `experiments/exp112_m_hard_elfar_fast.py`

> Experiment 112: the fast routers on M-hard-elfar (frontier model, 3-bit sensor), one die (headline settings of M-hard:

_No command-line options (settings are fixed in the script)._

## `experiments/exp113_on_time_midpoint.py`

> Experiment 113: the deadline-aware plan choice on the midpoint reading. joint-on-time-fast-mid on M-hard-elfar

_No command-line options (settings are fixed in the script)._

## `experiments/exp114_on_time_mid_dice.py`

> Experiment 114: Exp 113's 1-bit result with 3 dice per task: joint-on-time-fast-mid on M-hard-elfar-b1 against

_No command-line options (settings are fixed in the script)._

## `experiments/exp115_m_hard_r.py`

> Experiment 115: track M-hard-r (v1.1 proposal 9): M-hard with only routable tasks (a task where some droplet's goal

_No command-line options (settings are fixed in the script)._

## `experiments/exp116_m_hard_r2.py`

> Experiment 116: track M-hard-r2: M-hard-r with walls at 10 and 12 % (a task where some droplet's goal

_No command-line options (settings are fixed in the script)._

## `experiments/exp117_m_hard_r2_dice.py`

> Experiment 117: M-hard-r2's headline (3 droplets, 10 and 12 % walls) with 3 dice per task, fast routers, paired task

_No command-line options (settings are fixed in the script)._

## `experiments/exp118_m_hard_r2_fresh.py`

> Experiment 118: a fresh task set for M-hard-r2 (track M-hard-r2-alt1) (a task where some droplet's goal

_No command-line options (settings are fixed in the script)._

## `experiments/exp119_v_hard_r.py`

> Experiment 119: track V-hard-r: V-hard with only routable tasks (a task whose goal cannot be reached with reshaping

_No command-line options (settings are fixed in the script)._

## `experiments/exp11_lifetime_wear.py`

> Experiment 11 - Chip lifetime with reshaping, and wear-anticipating routing.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `[0]` | int (nargs +) |  |
| `--tasks` | `1500` | int |  |
| `--size` | `30` | int |  |
| `--lam` | `5.0` | float |  |
| `--slack` | `1.5` | float |  |
| `--summary` | `flag` |  |  |
| `--model` | `"simple"` | ["simple", "elfar"] | simple: this repo's decay model; elfar: D = tau ** (n / c) with Elfar et al.'s measured                      "parameters, frontier-set move success and a 3-bit health sensor (results_wear_elfar/) |
| `--out` | `None` |  |  |

## `experiments/exp120_v_hard_elfar_r.py`

> Experiment 120: track V-hard-elfar-r: V-hard-elfar (frontier model, 3-bit sensor) with only routable tasks (a task whose goal cannot be reached with reshaping

_No command-line options (settings are fixed in the script)._

## `experiments/exp121_dice_design.py`

> Experiment 121: how many dice should a benchmark task get? From the stored 5-dice results, the paired difference

_No command-line options (settings are fixed in the script)._

## `experiments/exp123_routable_dice.py`

> Experiment 123: the candidate v1.1 single-droplet walled tracks (V-hard-r, V-hard-elfar-r) with 3 dice per task

_No command-line options (settings are fixed in the script)._

## `experiments/exp124_elfar_boards_dice.py`

> Experiment 124: the frozen Elfar-model boards V-soft-elfar and V-hard-elfar with 3 dice per task (`--die 0/1/2`),

_No command-line options (settings are fixed in the script)._

## `experiments/exp126_plan_time_size.py`

> Experiment 126: planning time of the single-droplet routers as the chip grows (V-hard's construction with

_No command-line options (settings are fixed in the script)._

## `experiments/exp127_large_single.py`

> Experiment 127: the leaderboard on larger chips (60 x 60 and 90 x 90 against the frozen 30 x 30)

_No command-line options (settings are fixed in the script)._

## `experiments/exp128_life_s60.py`

> Experiment 128: chip life on a 60 x 60 chip (L-simple-s60, L-elfar-s60: the L tracks' construction, 6 sites,

_No command-line options (settings are fixed in the script)._

## `experiments/exp129_route_length.py`

> Experiment 129: does our router's lead grow with route length? All tasks of V-soft and V-hard at 30 x 30 (frozen),

_No command-line options (settings are fixed in the script)._

## `experiments/exp12_multi_reshaping.py`

> Experiment 12 - Several shape-changing droplets at once.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--n` | `200` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `"all"` |  | name of this run's result file |
| `--summary` | `flag` |  | combine all result files into the chart |
| `--out` | `os.path.join(HERE, "..", "results", "multi_reshaping")` |  |  |

## `experiments/exp130_ablation_length.py`

> Experiment 130: which part of our router carries the gain on long routes? Exp 35's 2 x 2 x 2 ablation (health,

_No command-line options (settings are fixed in the script)._

## `experiments/exp131_late_or_lost.py`

> Experiment 131: on long routes, do the other routers fail by arriving late or by not arriving? V-soft and V-hard

_No command-line options (settings are fixed in the script)._

## `experiments/exp132_deadline_size.py`

> Experiment 132: the lead by chip size under tighter and looser deadlines. V-soft and V-hard at 30 x 30, 60 x 60 and

_No command-line options (settings are fixed in the script)._

## `experiments/exp133_multi_deadline.py`

> Experiment 133: does joint planning's lead depend on the deadline? Multi-droplet tracks M (2-3 droplets), M-k4,

_No command-line options (settings are fixed in the script)._

## `experiments/exp134_life_3k.py`

> Experiment 134: chip life over 3,000 jobs (L-simple-3k, L-elfar-3k: the L tracks with 3,000 jobs per chip; the

_No command-line options (settings are fixed in the script)._

## `experiments/exp135_why_chips_die.py`

> Experiment 135: why every L-elfar chip stops working after about 700 jobs whatever the router. Ours and health-aware

_No command-line options (settings are fixed in the script)._

## `experiments/exp136_spare_sites.py`

> Experiment 136: how much chip life would a spare position per site give? the L-elfar chips (10), 1,000 jobs (the

_No command-line options (settings are fixed in the script)._

## `experiments/exp137_optimum_large.py`

> Experiment 137: is our router still near the best possible on-time rate on large chips? Exp 56's exact values (no

_No command-line options (settings are fixed in the script)._

## `experiments/exp138_assay_large.py`

> Experiment 138: the three published bioassays on a 48 x 48 chip (A-*-s48: the A tracks' assays, deadline, chips and

_No command-line options (settings are fixed in the script)._

## `experiments/exp139_holm_new.py`

> Experiment 139: family-wise error control for the claims added on 29 December (Exps 127, 128, 134, 138). One-sided

_No command-line options (settings are fixed in the script)._

## `experiments/exp13_joint_multi.py`

> Experiment 13 - Joint planning of several shape-changing droplets.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--n` | `200` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `"all"` |  |  |
| `--summary` | `flag` |  |  |
| `--out` | `os.path.join(HERE, "..", "results", "joint_multi")` |  |  |

## `experiments/exp140_elfar_large.py`

> Experiment 140: the Elfar-model boards on a 60 x 60 chip against the frozen 30 x 30

_No command-line options (settings are fixed in the script)._

## `experiments/exp141_m_hard_s60.py`

> Experiment 141: several droplets on a 60 x 60 walled chip. Track M-hard-r-s60: M-hard-r (routable tasks only; a task where some droplet's goal

_No command-line options (settings are fixed in the script)._

## `experiments/exp142_crowding.py`

> Experiment 142: does joint planning's lead follow crowding? For every setting of the stored multi-droplet tracks

_No command-line options (settings are fixed in the script)._

## `experiments/exp143_scaling_table.py`

> Experiment 143: one table of how the leads scale with chip size, from stored results only.

_No command-line options (settings are fixed in the script)._

## `experiments/exp144_deadline_elfar.py`

> Experiment 144: does Exp 132's limit (on walled chips at 2 x or looser deadlines Shiro 2022 is level) hold under

_No command-line options (settings are fixed in the script)._

## `experiments/exp145_late_or_lost_elfar.py`

> Experiment 145: Exp 131's late-or-lost breakdown under Elfar's move model (V-soft-elfar and V-hard-elfar at 30 x 30

_No command-line options (settings are fixed in the script)._

## `experiments/exp146_sensor_bias.py`

> Experiment 146: a biased health sensor. V-soft-elfar and V-hard-elfar (Elfar's frontier move model, 3-bit sensor)

_No command-line options (settings are fixed in the script)._

## `experiments/exp147_self_calibrating.py`

> Experiment 147: a router that corrects a biased sensor itself (hv-calibrated: online offset estimate from move

_No command-line options (settings are fixed in the script)._

## `experiments/exp148_calibrated_life.py`

> Experiment 148: the sensor-offset estimate carried across a chip's life. L-elfar-bm25 (L-elfar's chips, sites and

_No command-line options (settings are fixed in the script)._

## `experiments/exp149_calibration_bias_sizes.py`

> Experiment 149: the per-chip offset estimate (hv-calibrated-chip) under other sensor offsets over a chip's life.

_No command-line options (settings are fixed in the script)._

## `experiments/exp14_bioassays.py`

> Experiment 14 - Published bioassays on a degrading MEDA chip.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--assay` | `"invitro"` | list(ASSAYS) |  |
| `--chips` | `[0]` | int (nargs +) |  |
| `--runs` | `60` | int |  |
| `--size` | `24` | int |  |
| `--slack` | `1.5` | float |  |
| `--op_time` | `5` | int |  |
| `--summary` | `flag` |  |  |
| `--out` | `os.path.join(ROOT, "results", "bioassays")` |  |  |

## `experiments/exp150_calibration_per_electrode.py`

> Experiment 150: self-calibration when the sensor error differs per electrode. L-elfar with a fixed per-electrode

_No command-line options (settings are fixed in the script)._

## `experiments/exp151_calibration_assays.py`

> Experiment 151: self-calibration on the published bioassays. A-pcr, A-invitro and A-protein with 20 chips

_No command-line options (settings are fixed in the script)._

## `experiments/exp152_drifting_sensor.py`

> Experiment 152: self-calibration with a drifting sensor. L-elfar-drift: L-elfar with the health reading 0.0004 lower

_No command-line options (settings are fixed in the script)._

## `experiments/exp153_calibration_1bit.py`

> Experiment 153: with a 1-bit sensor, does self-calibration find the bin-midpoint correction by itself? L-elfar-b1

_No command-line options (settings are fixed in the script)._

## `experiments/exp154_holm_calibration.py`

> Experiment 154: Holm correction for the self-calibration claims ("hv-calibrated-chip beats ours" on every biased,

_No command-line options (settings are fixed in the script)._

## `experiments/exp155_calibration_noise.py`

> Experiment 155: self-calibration with a noisy sensor (L-elfar-n05/-n10/-n20: every reading gets fresh N(0, sigma)

_No command-line options (settings are fixed in the script)._

## `experiments/exp156_calibration_gain.py`

> Experiment 156: self-calibration when the sensor has the wrong gain (L-elfar-x07, -x05: every reading is multiplied

_No command-line options (settings are fixed in the script)._

## `experiments/exp157_calibration_astar.py`

> Experiment 157: is self-calibration a general add-on? health-astar-calibrated-chip (health-aware A* with the same

_No command-line options (settings are fixed in the script)._

## `experiments/exp158_calibration_settings.py`

> Experiment 158: sensitivity of hv-calibrated-chip to its two settings: the window (how many of the most recent move

_No command-line options (settings are fixed in the script)._

## `experiments/exp159_hidden_defects.py`

> Experiment 159: defects the sensor misses. V-soft-elfar-h03 and V-hard-elfar-h03: the Elfar-model boards with 3 % of

_No command-line options (settings are fixed in the script)._

## `experiments/exp15_imitation_agent.py`

> Experiment 15 - A health-aware learned router by imitation (behaviour cloning + DAgger) and cautious PPO fine-tuning.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--setting` | `"degraded"` | ["degraded", "blockage"] |  |
| `--variant` | `"prob"` | list(VARIANTS) |  |
| `--seed` | `0` | int |  |
| `--timesteps` | `500_000` | int |  |
| `--n_envs` | `8` | int |  |
| `--threads` | `1` | int | torch CPU threads (1 lets several runs share a CPU) |
| `--bc_episodes` | `3000` | int |  |
| `--dagger_rounds` | `4` | int | DAgger rounds after behaviour cloning |
| `--eval_episodes` | `None` | int | test chips (default 500 for degraded, 200 per level for blockage) |
| `--eval_only` | `flag` |  | re-test a saved model |
| `--report` | `flag` |  | collect all runs into tables and figures |
| `--out` | `os.path.join(HERE, "..", "results", "exp15")` |  |  |

## `experiments/exp160_defect_posterior.py`

> Experiment 160: a per-electrode Bayesian belief in sensor-missed defects (hv-defect-posterior) on Exp 159's tracks,

_No command-line options (settings are fixed in the script)._

## `experiments/exp161_defects_life.py`

> Experiment 161: sensor-missed defects over a chip's life, and a defect belief kept across the chip's jobs.

_No command-line options (settings are fixed in the script)._

## `experiments/exp163_learned_faulty_sensor.py`

> Experiment 163: the learned Elfar 2023 router (rebuilt, Exp 34) with a faulty sensor over a chip's life. L-elfar with

_No command-line options (settings are fixed in the script)._

## `experiments/exp164_calibration_by_age.py`

> Experiment 164: when in a chip's life does self-calibration pay? Per-job success of hv-calibrated-chip minus ours

_No command-line options (settings are fixed in the script)._

## `experiments/exp165_calibration_large_chip.py`

> Experiment 165: per-task self-calibration on a 60 x 60 chip, where a single task has more moves to learn from.

_No command-line options (settings are fixed in the script)._

## `experiments/exp166_reshape_count.py`

> Experiment 166: how many reshapes does ours make? On the tasks every one of the five planners delivers (so the task

_No command-line options (settings are fixed in the script)._

## `experiments/exp167_multi_life.py`

> Experiment 167: several droplets over a chip's life. L-elfar's chips, six sites and Elfar wear (10 chips); every job

_No command-line options (settings are fixed in the script)._

## `experiments/exp169_holm_late.py`

> Experiment 169: Holm correction for the "ours beats X" claims added after Exp 139: the Elfar-model boards on 60 x 60

_No command-line options (settings are fixed in the script)._

## `experiments/exp16_lifetime_benchmark.py`

> Experiment 16 - Chip-lifetime benchmark: can a router keep the chip usable for longer?

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--part` | `"routers"` | ["routers", "sites", "agents"] |  |
| `--chips` | `10` | int |  |
| `--tasks` | `None` | int | default 3000 (30x30) or 1000 (agents, 12x12) |
| `--slack` | `1.5` | float |  |
| `--workers` | `4` | int |  |
| `--window` | `100` | int |  |
| `--out` | `os.path.join(HERE, "..", "results", "exp16")` |  |  |

## `experiments/exp172_calibration_wear.py`

> Experiment 172: self-calibration under other wear rates and depths. L-elfar's wear variants (Exps 103-104: Elfar's c

_No command-line options (settings are fixed in the script)._

## `experiments/exp173_sudden_fault.py`

> Experiment 173: a sensor that fails suddenly. L-elfar-step: the health sensor is correct for the first 150 jobs of

_No command-line options (settings are fixed in the script)._

## `experiments/exp174_window_500.py`

> Experiment 174: is a 500-attempt calibration window a safe default? Exp 173 found it recovers faster from a sudden

_No command-line options (settings are fixed in the script)._

## `experiments/exp175_model_mismatch.py`

> Experiment 175: a wrong move model. On L-elfar-m07 / -m15 the true step success is p ** 0.7 (steps succeed more often

_No command-line options (settings are fixed in the script)._

## `experiments/exp176_model_mismatch_boards.py`

> Experiment 176: a wrong move model on the single-droplet Elfar boards. V-soft-elfar and V-hard-elfar with the true

_No command-line options (settings are fixed in the script)._

## `experiments/exp177_holm_dec29.py`

> Experiment 177: Holm correction for the "ours beats X" claims added after Exp 169: self-calibration against ours under

_No command-line options (settings are fixed in the script)._

## `experiments/exp178_model_mismatch_mean.py`

> Experiment 178: a wrong move model under the mean-health model. V-soft and V-hard with the true step success

_No command-line options (settings are fixed in the script)._

## `experiments/exp179_calibration_two.py`

> Experiment 179: a two-parameter self-calibration. hv-calibrated2 estimates a sensor offset d and a move-model exponent

_No command-line options (settings are fixed in the script)._

## `experiments/exp17_figures.py`

> Figures for Experiment 17 (sensing-aware routing). Writes results/sensing/*.png.

_No command-line options (settings are fixed in the script)._

## `experiments/exp17_sensing_lifetime.py`

> Experiment 17 - Sensing-aware routing over a chip's life.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--size` | `30` | int |  |
| `--ports` | `6` | int |  |
| `--tasks` | `1500` | int |  |
| `--chips` | `list(range(20))` | int (nargs +) |  |
| `--policies` | `list(POLICIES)` | (nargs +) |  |
| `--omega` | `1.0` | float | charge cycles per health read |
| `--bits` | `2` | int | health sensor resolution (Elfar DATE 2021: 2) |
| `--fault` | `5e-5` | float | sudden-fault hazard per charge cycle |
| `--params` | `"pcb"` | ["pcb", "sim"] | pcb: tau 0.5-0.7, c 500-800 (Elfar et al. TCAD 2023, measured);                      "sim: tau 0.5-0.9, c 200-500 (Elfar et al. DATE 2021 simulations) |
| `--defects` | `0.0` | float | fraction of dead electrodes at start, 2x2 clusters |
| `--k` | `1.0` | float | true wear D = exp(-(lam n)^k); the controller assumes k = 1 (k != 1: model mismatch) |
| `--a_min` | `1.0` | float | initial health of each electrode ~ U(a_min, 1), unknown to the controller |
| `--period` | `25` | int |  |
| `--eta` | `0.5` | float | read threshold (time steps) |
| `--slack` | `1.5` | float |  |
| `--tag` | `None` |  |  |
| `--summary` | `flag` |  |  |

## `experiments/exp17_summary.py`

> Summary of Experiment 17 runs: per regime and method, mean over chips of

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--tags` |  | (nargs *) |  |
| `--ref` | `"ours"` |  |  |
| `--window` | `50` | int |  |
| `--out` | `os.path.join(ROOT, "SUMMARY.md")` |  |  |

## `experiments/exp180_model_mismatch_multi.py`

> Experiment 180: several droplets with a wrong move model. M-hard-r (mean-health model, routable tasks only, walls 2-8 %,

_No command-line options (settings are fixed in the script)._

## `experiments/exp181_deadline_headline.py`

> Experiment 181: Exps 132 and 144 measured the lead by deadline over every task some router meets at that deadline.

_No command-line options (settings are fixed in the script)._

## `experiments/exp182_chip_30x60.py`

> Experiment 182: the fabricated chip's shape. Every track so far is square; the fabricated MEDA biochip is 60 x 30

_No command-line options (settings are fixed in the script)._

## `experiments/exp183_life_30x60.py`

> Experiment 183: chip life on the fabricated chip's 30 x 60 shape (L-simple-30x60, L-elfar-30x60: the lifetime tracks

_No command-line options (settings are fixed in the script)._

## `experiments/exp184_multi_30x60.py`

> Experiment 184: several droplets on the fabricated chip's 30 x 60 shape. M-hard-r-30x60: M-hard-r (mean-health model,

_No command-line options (settings are fixed in the script)._

## `experiments/exp185_calibration_30x60.py`

> Experiment 185: self-calibration on the fabricated chip's 30 x 60 shape. L-elfar-30x60 with a correct sensor and

_No command-line options (settings are fixed in the script)._

## `experiments/exp186_optimum_30x60.py`

> Experiment 186: is our router near the best possible on-time rate on the fabricated chip's 30 x 60 shape? Exp 137's

_No command-line options (settings are fixed in the script)._

## `experiments/exp187_assay_30x60.py`

> Experiment 187: the three published bioassays on the fabricated chip's 30 x 60 shape (A-*-30x60: the A tracks'

_No command-line options (settings are fixed in the script)._

## `experiments/exp188_assay_calibration_30x60.py`

> Experiment 188: self-calibration on the published bioassays at 30 x 60. A-*-30x60 with a correct sensor and

_No command-line options (settings are fixed in the script)._

## `experiments/exp189_multi_elfar_30x60.py`

> Experiment 189: several droplets on the 30 x 60 chip under Elfar's frontier move model and a 3-bit sensor

_No command-line options (settings are fixed in the script)._

## `experiments/exp18_figure.py`

> Bar chart of Experiment 18: on-time jobs per method and defect setting.

_No command-line options (settings are fixed in the script)._

## `experiments/exp18_hidden_defects.py`

> Experiment 18 - Electrode defects that health sensing cannot see.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--size` | `30` | int |  |
| `--ports` | `6` | int |  |
| `--tasks` | `1000` | int |  |
| `--chips` | `list(range(10))` | int (nargs +) |  |
| `--policies` | `list(POLICIES)` | (nargs +) |  |
| `--hidden` | `0.05` | float | share of hidden defective electrodes |
| `--cluster` | `1` | int | defects come in cluster x cluster blocks |
| `--prior` | `0.05` | float | defect share the controller assumes |
| `--fault` | `5e-5` | float |  |
| `--bits` | `2` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `None` |  |  |

## `experiments/exp18_summary.py`

> Summarise Experiment 18 runs: mean over chips with a 95% bootstrap interval of

_No command-line options (settings are fixed in the script)._

## `experiments/exp190_diagonal_rule.py`

> Experiment 190: Shiro et al.'s diagonal rule. The benchmark charges a diagonal move max(h, w) steps; Shiro et al.

_No command-line options (settings are fixed in the script)._

## `experiments/exp191_reshape_one.py`

> Experiment 191: one-step reshapes. The benchmark charges a reshape the new shape's longer side; the text of Shiro et

_No command-line options (settings are fixed in the script)._

## `experiments/exp192_reshape_anchor.py`

> Experiment 192: anchored reshapes. In the benchmark's move model a reshape may move each edge of the droplet by one

_No command-line options (settings are fixed in the script)._

## `experiments/exp193_assay_30x60_ds.py`

> Experiment 193: the most realistic set-up here: the three published bioassays on the fabricated chip's 30 x 60 shape

_No command-line options (settings are fixed in the script)._

## `experiments/exp194_optimum_ds.py`

> Experiment 194: is our router near the best possible on-time rate under Shiro et al.'s diagonal rule? Exp 137's exact

_No command-line options (settings are fixed in the script)._

## `experiments/exp196_ablation_30x60.py`

> Experiment 196: the health x speed x shape ablation (Exp 35) on the fabricated chip's 30 x 60 shape. The eight corners

_No command-line options (settings are fixed in the script)._

## `experiments/exp197_ablation_ds.py`

> Experiment 197: the health x speed x shape ablation (Exp 35) under Shiro et al.'s diagonal rule. The eight corners

_No command-line options (settings are fixed in the script)._

## `experiments/exp198_calibration_ds.py`

> Experiment 198: self-calibration under Shiro et al.'s diagonal rule. L-elfar-ds with a correct sensor and

_No command-line options (settings are fixed in the script)._

## `experiments/exp199_sudden_fault_30x60.py`

> Experiment 199: a sensor that fails suddenly on the 30 x 60 chip. L-elfar-30x60-step: the health sensor is correct for the first 150 jobs of

_No command-line options (settings are fixed in the script)._

## `experiments/exp19_rl_headroom.py`

> Experiment 19 - Where could a learned (deep RL) router beat our planners at all?

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--levels` | `[0.2, 0.3, 0.4]` | float (nargs +) |  |
| `--n` | `100` | int |  |
| `--reps` | `3` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `"all"` |  |  |
| `--summary` | `flag` |  |  |

## `experiments/exp1_visualize.py`

> Experiment 1 - Environment demonstration.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--size` | `30` | int |  |
| `--frac` | `0.5` | float |  |
| `--pre_age` | `15` | int |  |
| `--seed` | `7` | int |  |
| `--out` | `"results"` |  |  |

## `experiments/exp200_deadline_30x60.py`

> Experiment 200: does the lead depend on the deadline on the fabricated chip's 30 x 60 shape and under Shiro et al.'s

_No command-line options (settings are fixed in the script)._

## `experiments/exp201_plan_time_30x60.py`

> Experiment 201: planning time on the fabricated chip's 30 x 60 shape and under Shiro et al.'s diagonal rule. For

_No command-line options (settings are fixed in the script)._

## `experiments/exp202_hidden_30x60.py`

> Experiment 202: defects the sensor misses, on the 30 x 60 chip. V-soft-elfar-30x60-h03 and V-hard-elfar-30x60-h03: the Elfar-model 30 x 60 boards with 3 % of

_No command-line options (settings are fixed in the script)._

## `experiments/exp203_fresh_30x60.py`

> Experiment 203: is the 30 x 60 leaderboard a property of the routers or of its frozen task set? One fresh task set

_No command-line options (settings are fixed in the script)._

## `experiments/exp204_multi_30x60_fresh.py`

> Experiment 204: several droplets on the 30 x 60 chip, fresh task set. M-hard-r-30x60-alt1: M-hard-r-30x60 (mean-health model,

_No command-line options (settings are fixed in the script)._

## `experiments/exp205_per_setting_30x60.py`

> Experiment 205: is ours ever behind on a single setting, easy ones included? For every blockage level of the four

_No command-line options (settings are fixed in the script)._

## `experiments/exp206_per_setting_30x30.py`

> Experiment 206: Exp 205's per-setting check on the frozen 30 x 30 benchmark boards (results/published_v1, all six

_No command-line options (settings are fixed in the script)._

## `experiments/exp207_per_setting_multi.py`

> Experiment 207: Exp 205's per-setting check for several droplets. Joint planning (ours) against the three

_No command-line options (settings are fixed in the script)._

## `experiments/exp208_per_setting_slack.py`

> Experiment 208: Exp 205's per-setting check at other deadlines. Ours against each other planner on every blockage

_No command-line options (settings are fixed in the script)._

## `experiments/exp209_multi_ds.py`

> Experiment 209: several droplets under Shiro et al.'s diagonal rule. M-hard-r-ds: M-hard-r (mean-health model,

_No command-line options (settings are fixed in the script)._

## `experiments/exp20_rl_multi.py`

> Experiment 20 - A learned controller (PPO) on top of the joint plan for several droplets.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `cmd` |  | ["tasks", "collect", "critic", "ppo", "test", "summary"] |  |
| `--set` | `"train"` |  |  |
| `--droplets` | `3` | int |  |
| `--force` | `flag` |  | redo a step that already has results |
| `--size` | `30` | int |  |
| `--first` | `0` | int |  |
| `--n` | `100` | int |  |
| `--seed` | `0` | int |  |
| `--workers` | `max(1, mp.cpu_count() - 1)` | int |  |
| `--iters` | `300` | int |  |
| `--episodes` | `96` | int |  |
| `--epochs` | `4` | int |  |
| `--lr` | `1e-3` | float |  |
| `--lr_ppo` | `3e-4` | float |  |
| `--ent` | `0.01` | float |  |
| `--smooth` | `0.15` | float | label smoothing of the executor warm start (keeps exploring) |
| `--sel_smooth` | `0.6` | float | label smoothing of the plan-selector warm start |
| `--bc_episodes` | `400` | int |  |
| `--bc_epochs` | `30` | int |  |
| `--val` | `90` | int |  |
| `--val_dice` | `4` | int |  |
| `--eval_every` | `10` | int |  |
| `--dice` | `5` | int |  |
| `--train_dice` | `32` | int |  |

## `experiments/exp210_clusters.py`

> Experiment 210 (and 211 on 30 x 60): dead electrodes in aligned 2 x 2 clusters of the same density (Elfar et al., TCAD 2022 Sec. VII)

_No command-line options (settings are fixed in the script)._

## `experiments/exp212_cluster_size.py`

> Experiment 212: does the lead depend on how clustered the faults are? V-soft, V-hard and the two Elfar boards with

_No command-line options (settings are fixed in the script)._

## `experiments/exp213_ablation_c4.py`

> Experiment 213: the health x speed x shape ablation (Exp 35) with 4 x 4 fault clusters (Exp 212). The eight corners

_No command-line options (settings are fixed in the script)._

## `experiments/exp214_multi_c2.py`

> Experiment 214: several droplets with walls in 2 x 2 clusters. M-hard-r-c2: M-hard-r (mean-health model,

_No command-line options (settings are fixed in the script)._

## `experiments/exp215_tight_deadline_dice.py`

> Experiment 215: is the narrow lead on V-hard-elfar at a tight deadline (1.25 T: +3.3 [-0.3, +7.3] over health-aware

_No command-line options (settings are fixed in the script)._

## `experiments/exp216_size_vs_length.py`

> Experiment 216: is the small-chip limit only about route length? On V-soft and V-hard at chip sides 20, 30, 45, 60 and

_No command-line options (settings are fixed in the script)._

## `experiments/exp217_optimum_clusters.py`

> Experiment 217: is there room above ours when faults are clustered? The deadline-aware DP (the on-time optimum for a

_No command-line options (settings are fixed in the script)._

## `experiments/exp218_hidden_oracle.py`

> Experiment 218: how much do sensor-missed defects cost, against a router that could see them? V-soft-elfar-h03 and

_No command-line options (settings are fixed in the script)._

## `experiments/exp219_known_model_boards.py`

> Experiment 219: on the boards with a wrong move model (true step success p ** 0.7 or p ** 1.5 while the routers plan

_No command-line options (settings are fixed in the script)._

## `experiments/exp21_liang_benchmark.py`

> Experiment 21 - our planner against Liang et al.'s multi-agent RL router, in THEIR simulator.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--part` | `"plan"` | ["plan", "train", "marl", "summary"] |  |
| `--agents` | `[2, 3, 4]` | int (nargs +) |  |
| `--degrade` | `[0.0, 0.5, 1.0]` | float (nargs +) |  |
| `--chips` | `[0, 1, 2, 3, 4]` | int (nargs +) |  |
| `--games` | `2000` | int |  |
| `--seed` | `0` | int |  |
| `--steps` | `500_000` | int |  |
| `--threads` | `0` | int | torch threads per run (0 = all but one core) |
| `--envs` | `8` | int |  |
| `--health` | `flag` |  | MARL with the health map as input |

## `experiments/exp220_realistic_board.py`

> Experiment 220: every realism option at once. V-soft-elfar-real and V-hard-elfar-real: the fabricated chip's 30 x 60

_No command-line options (settings are fixed in the script)._

## `experiments/exp222_multi_real.py`

> Experiment 222: several droplets with every realism option. M-hard-r-real: M-hard-r-elfar-30x60 (frontier model,

_No command-line options (settings are fixed in the script)._

## `experiments/exp223_multi_real_parts.py`

> Experiment 223: which realistic option makes M-hard-r-real easier (Exp 222)? M-hard-r-elfar-30x60 with only the diagonal

_No command-line options (settings are fixed in the script)._

## `experiments/exp224_calibration_real.py`

> Experiment 224: self-calibration on the realistic chip-life track. L-elfar-real (30 x 60, Elfar wear and move model,

_No command-line options (settings are fixed in the script)._

## `experiments/exp225_known_offset.py`

> Experiment 225: how close does self-calibration get to a router told the sensor's true error? On the chip-life tracks

_No command-line options (settings are fixed in the script)._

## `experiments/exp228_assay_calibration_real.py`

> Experiment 228: self-calibration on the published bioassays in the realistic setting (30 x 60, Shiro et al.'s diagonal

_No command-line options (settings are fixed in the script)._

## `experiments/exp229_sudden_fault_real.py`

> Experiment 229: a sensor that fails suddenly on the realistic chip-life track. L-elfar-real-step: the health sensor is correct for the first 150 jobs of

_No command-line options (settings are fixed in the script)._

## `experiments/exp22_reshape_headroom.py`

> Experiment 22 - how much could droplet reshaping help in Liang et al.'s simulator? (backlog A1)

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--agents` | `2` | int |  |
| `--degrade` | `[0.5, 1.0]` | float (nargs +) |  |
| `--chips` | `[0, 1, 2, 3, 4]` | int (nargs +) |  |
| `--games` | `2000` | int |  |
| `--procs` | `10` | int |  |

## `experiments/exp230_fresh_real.py`

> Experiment 230: is the realistic boards' lead a property of the routers or of their frozen task sets? One fresh task set

_No command-line options (settings are fixed in the script)._

## `experiments/exp231_ablation_real.py`

> Experiment 231: the health x speed x shape ablation (Exp 35) on the most realistic boards (Exp 220). The eight corners

_No command-line options (settings are fixed in the script)._

## `experiments/exp232_ablation_real_fresh.py`

> Experiment 232: the realistic-board ablation (Exp 231) repeated on fresh task sets (Exp 230). The eight corners

_No command-line options (settings are fixed in the script)._

## `experiments/exp233_per_setting_real_fresh.py`

> Experiment 233: the per-setting check (Exp 205) on the fresh realistic task sets (Exp 230). Ours against each other

_No command-line options (settings are fixed in the script)._

## `experiments/exp234_optimum_real.py`

> Experiment 234: is there room above ours on the most realistic boards (Exp 220)? The deadline-aware DP (the on-time

_No command-line options (settings are fixed in the script)._

## `experiments/exp235_diagonal_mechanism.py`

> Experiment 235: why does health x speed turn positive under Shiro et al.'s diagonal rule (log 2026-12-30 (11))?

_No command-line options (settings are fixed in the script)._

## `experiments/exp236_ablation_life_real.py`

> Experiment 236: the health x speed x shape ablation over a chip's life on the realistic track L-elfar-real (Exp 221).

_No command-line options (settings are fixed in the script)._

## `experiments/exp237_deadline_real.py`

> Experiment 237: does the realistic boards' lead (Exp 220) hold at other deadlines? Headline on time within ceil(s T),

_No command-line options (settings are fixed in the script)._

## `experiments/exp238_decision_time_scale.py`

> Experiment 238: planning time against chip size (Exp 43 on larger and realistic boards). Wall-clock time of one

_No command-line options (settings are fixed in the script)._

## `experiments/exp23_tier_calibration.py`

> Experiment 23 - Difficulty tiers for the MEDA routing benchmark, from stored reference results.

_No command-line options (settings are fixed in the script)._

## `experiments/exp240_wear_ablation.py`

> Experiment 240: does each part keep the chip healthier over its life (log 2026-12-30 (20))? From the chip-life result

_No command-line options (settings are fixed in the script)._

## `experiments/exp241_fresh_chips_life.py`

> Experiment 241: does the realistic chip-life lead (Exp 221) hold on ten fresh chips? L-elfar-real-alt1 is L-elfar-real

_No command-line options (settings are fixed in the script)._

## `experiments/exp242_multi_real_fresh.py`

> Experiment 242: Exp 222 on a fresh task set. M-hard-r-real-alt1 is M-hard-r-real (several droplets with every

_No command-line options (settings are fixed in the script)._

## `experiments/exp243_coarse_sensor_real.py`

> Experiment 243: does the realistic boards' lead survive a 1-bit health sensor? V-soft-elfar-real-b1 and

_No command-line options (settings are fixed in the script)._

## `experiments/exp244_fast_wear_real.py`

> Experiment 244: the realistic chip-life lead (Exp 221) under faster wear. L-elfar-real-w05 and -w03 are L-elfar-real

_No command-line options (settings are fixed in the script)._

## `experiments/exp245_formal_synthesis_objective.py`

> Experiment 245: ours against a stand-in for Elfar et al.'s formal-synthesis objective (DATE 2021, TCAD 2022), the

_No command-line options (settings are fixed in the script)._

## `experiments/exp246_prior_objective_assays.py`

> Experiment 246: the closest prior objective (Exp 245's stand-in for Elfar et al.'s min-expected-cycles synthesis with

_No command-line options (settings are fixed in the script)._

## `experiments/exp247_prior_objective_ties.py`

> Experiment 247: is Exp 245's stand-in for Elfar et al.'s objective handicapped by its ties? Under step cost 1 / p many

_No command-line options (settings are fixed in the script)._

## `experiments/exp248_expected_time_exact.py`

> Experiment 248: is our router's plan the exact minimum expected time? On the benchmark's executor a failed step costs

_No command-line options (settings are fixed in the script)._

## `experiments/exp249_first_everywhere.py`

> Experiment 249: is ours first on every single-droplet track that has all five planners? A sweep over every frozen

_No command-line options (settings are fixed in the script)._

## `experiments/exp24_multi_deadline.py`

> Experiment 24 - Which deadline for the multi-droplet track? (benchmark backlog item P1b)

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--procs` | `14` | int |  |
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--summary` | `flag` |  |  |

## `experiments/exp250_first_life.py`

> Experiment 250: is ours first over chip life on every chip-life track? A sweep over every frozen chip-life track

_No command-line options (settings are fixed in the script)._

## `experiments/exp251_first_assays.py`

> Experiment 251: is ours first on every bioassay track? A sweep over every frozen bioassay track with results for ours

_No command-line options (settings are fixed in the script)._

## `experiments/exp252_first_multi.py`

> Experiment 252: is joint planning first on every multi-droplet track? A sweep over every frozen multi-droplet track

_No command-line options (settings are fixed in the script)._

## `experiments/exp253_volume_real.py`

> Experiment 253: does the realistic boards' lead (Exp 220) hold with a larger droplet? V-soft-elfar-real-v20 and

_No command-line options (settings are fixed in the script)._

## `experiments/exp254_prior_objective_multi.py`

> Experiment 254: the closest prior objective with several droplets. Joint planning with the cycle-count step cost 1 / p

_No command-line options (settings are fixed in the script)._

## `experiments/exp255_pick_on_time.py`

> Experiment 255: can a cheap deadline-aware choice close the last points between ours and the on-time optimum?

_No command-line options (settings are fixed in the script)._

## `experiments/exp256_adaptive.py`

> Experiment 256: does re-choosing the route after each failure, for the time left, close the gap to the optimum?

_No command-line options (settings are fixed in the script)._

## `experiments/exp257_noise_real.py`

> Experiment 257: does the realistic boards' lead (Exp 220) hold with a noisy health sensor? V-soft-elfar-real-n20 and

_No command-line options (settings are fixed in the script)._

## `experiments/exp258_meanhealth_real.py`

> Experiment 258: are the realistic boards' results (Exp 220) tied to Elfar et al.'s move model? V-soft-real and

_No command-line options (settings are fixed in the script)._

## `experiments/exp259_meanhealth_life_real.py`

> Experiment 259: realistic chip life under the mean-health model. L-simple-real is L-simple-30x60 (Exp 183) with

_No command-line options (settings are fixed in the script)._

## `experiments/exp25_hidden_defects_jobs.py`

> Experiment 25 - Experiment 18 (hidden defects) re-run with per-job data saved (backlog P2c).

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--tags` |  | (nargs *) |  |

## `experiments/exp260_multi_meanhealth_real.py`

> Experiment 260: several droplets on the realistic board under the mean-health model. M-hard-r-real-mh is M-hard-r-30x60

_No command-line options (settings are fixed in the script)._

## `experiments/exp261_prior_objective_meanhealth.py`

> Experiment 261: the closest prior objective (Exps 245, 247) on the realistic options under the mean-health model:

_No command-line options (settings are fixed in the script)._

## `experiments/exp262_assays_meanhealth_real.py`

> Experiment 262: are the realistic bioassay results tied to Elfar et al.'s move model? A-pcr-real-mh, A-invitro-real-mh

_No command-line options (settings are fixed in the script)._

## `experiments/exp263_prior_ties_assays.py`

> Experiment 263: is the closest prior objective's bioassay loss (Exps 246, 262) only its ties? On a fresh chip every step

_No command-line options (settings are fixed in the script)._

## `experiments/exp264_cycles_vs_time.py`

> Experiment 264: how much slower is a min-expected-cycles plan than a least-time plan on a fresh chip? Exp 263 found the

_No command-line options (settings are fixed in the script)._

## `experiments/exp265_ties_wear_off.py`

> Experiment 265: why breaking ties by time helps the closest prior objective on single transports (Exp 264, 1.18 x the

_No command-line options (settings are fixed in the script)._

## `experiments/exp26_aspect_ratio.py`

> Experiment 26 - Does the reshaping gain survive Elfar's 2:1 aspect-ratio limit? (backlog S1b)

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--chips` | `list(range(2, 12))` | int (nargs +) |  |
| `--tasks` | `1000` | int |  |
| `--settings` | `list(SETTINGS)` | (nargs +) |  |
| `--models` | `["simple", "elfar"]` | (nargs +) |  |

## `experiments/exp26_summary.py`

> Summarise Experiment 26 (aspect ratio 2 vs 3).  python experiments/exp26_summary.py

_No command-line options (settings are fixed in the script)._

## `experiments/exp27_runner_check.py`

> Experiment 27 - The benchmark runner reproduces the stored results (backlog Q2 / R3, first part).

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |

## `experiments/exp28_seq_runner.py`

> Experiment 28 - Sequence tracks D and S through the benchmark runner (backlog Q2b, R3 part 2).

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--part` | `[1, 2]` | int (nargs +) |  |

## `experiments/exp29_lg_l_runner.py`

> Experiment 29 - Tracks LG (Liang meda-env) and L (lifetime wear) through the benchmark runner

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--part` | `[1, 2]` | int (nargs +) |  |

## `experiments/exp2_degradation_levels.py`

> Experiment 2 - Baselines across degradation levels.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.0, 0.1, 0.3, 0.5, 0.7]` | float (nargs +) |  |
| `--n` | `500` | int | chips (tasks) per level |
| `--size` | `30` | int |  |
| `--pre_age` | `15` | int |  |
| `--slack` | `1.5` | float |  |
| `--out` | `"results"` |  |  |

## `experiments/exp30_r_runner.py`

> Experiment 30 - Track R (reshaping under blockage, Exp 9) through the benchmark runner.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |

## `experiments/exp31_ml_runner.py`

> Experiment 31 - Track ML (4 droplets on 30x30, 3 droplets on 40x40; the Exp 20 test tasks)

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |

## `experiments/exp32_tier_rule.py`

> Experiment 32 - Which tier rule? (backlog Q2c). Analysis of stored runner results only.

_No command-line options (settings are fixed in the script)._

## `experiments/exp33_ppo_board.py`

> Experiment 33 - Learned routers on the benchmark (backlog R1): Exp 7's PPO agents on track B soft12.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `9` | int |  |

## `experiments/exp34_published_routers.py`

> Experiment 34: the published MEDA routers on the v1.0 benchmark rules.

_No command-line options (settings are fixed in the script)._

## `experiments/exp35_ablation.py`

> Experiment 35: where does the reshaping router's gain come from? A 2 x 2 x 2 ablation.

_No command-line options (settings are fixed in the script)._

## `experiments/exp36_deadline_sensitivity.py`

> Experiment 36: does the ranking of the routers depend on the deadline?

_No command-line options (settings are fixed in the script)._

## `experiments/exp37_sensor_bits.py`

> Experiment 37: how precise must the health sensor be?

_No command-line options (settings are fixed in the script)._

## `experiments/exp38_time_reward.py`

> Experiment 38: does a time-aware reward close the gap between deep RL and the planners?

_No command-line options (settings are fixed in the script)._

## `experiments/exp3_lifetime.py`

> Experiment 3 - Chip lifetime.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `10` | int |  |
| `--tasks` | `3000` | int |  |
| `--size` | `30` | int |  |
| `--frac` | `0.5` | float |  |
| `--ports` | `6` | int |  |
| `--slack` | `1.5` | float |  |
| `--window` | `100` | int |  |
| `--out` | `"results"` |  |  |

## `experiments/exp3_wear_analysis.py`

> Experiment 3b - Why mean chip health hides the lifetime gain.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `10` | int |  |
| `--tasks` | `3000` | int |  |
| `--size` | `30` | int |  |
| `--frac` | `0.5` | float |  |
| `--ports` | `6` | int |  |
| `--slack` | `1.5` | float |  |
| `--dead` | `0.1` | float | an electrode is dead below this health |
| `--out` | `os.path.join(HERE, "..", "results", "exp3_wear_analysis")` |  |  |

## `experiments/exp40_task_budget.py`

> Experiment 40: how many tasks per setting does the benchmark need?

_No command-line options (settings are fixed in the script)._

## `experiments/exp41_fresh_task_sets.py`

> Experiment 41: is the leaderboard a property of the routers or of the frozen task set?

_No command-line options (settings are fixed in the script)._

## `experiments/exp42_critic_ml.py`

> Experiment 42: the learned plan critic (Experiment 20) on track ML, with paired confidence intervals.

_No command-line options (settings are fixed in the script)._

## `experiments/exp43_decision_time.py`

> Experiment 43: decision time of each router.

_No command-line options (settings are fixed in the script)._

## `experiments/exp44_reachable.py`

> Experiment 44: how many tasks can be routed at all?

_No command-line options (settings are fixed in the script)._

## `experiments/exp45_chip_size.py`

> Experiment 45: does the leaderboard depend on chip size? (20 x 20 and 45 x 45 against the frozen 30 x 30)

_No command-line options (settings are fixed in the script)._

## `experiments/exp46_unit_speed.py`

> Experiment 46: does the reshaping gain depend on the shape-dependent speed model?

_No command-line options (settings are fixed in the script)._

## `experiments/exp47_assay_deadline.py`

> Experiment 47: which run deadline makes the bioassay track discriminate between routers?

_No command-line options (settings are fixed in the script)._

## `experiments/exp48_gain_by_level.py`

> Experiment 48: at which blockage levels does the reshaping router gain?

_No command-line options (settings are fixed in the script)._

## `experiments/exp49_sensor_aware.py`

> Experiment 49: a sensor-aware health estimate for coarse sensors.

_No command-line options (settings are fixed in the script)._

## `experiments/exp4_ppo.py`

> Experiment 4 - PPO agent, with vs without the electrode-health map.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--size` | `12` | int | chip is size x size microelectrodes |
| `--frac` | `0.5` | float | fraction of degradable electrodes |
| `--pre_age` | `15` | int |  |
| `--slack` | `1.5` | float | test deadline = slack x shortest path |
| `--train_slack` | `3.0` | float | episode limit during training |
| `--timesteps` | `500_000` | int |  |
| `--n_envs` | `8` | int |  |
| `--eval_episodes` | `500` | int |  |
| `--only` | `None` | ["health", "nohealth"] |  |
| `--eval_only` | `flag` |  |  |
| `--seed` | `0` | int |  |
| `--out` | `"results"` |  |  |

## `experiments/exp50_dice.py`

> Experiment 50: how much of the benchmark's uncertainty comes from the move-outcome dice?

_No command-line options (settings are fixed in the script)._

## `experiments/exp51_portable_fingerprints.py`

> Experiment 51: chip fingerprints that hold on every machine.

_No command-line options (settings are fixed in the script)._

## `experiments/exp52_liang_reshape_planner.py`

> Experiment 52 - a health-aware reshaping planner in Liang et al.'s simulator (backlog S2 / A2).

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--agents` | `[2]` | int (nargs +) |  |
| `--degrade` | `[0.5, 1.0]` | float (nargs +) |  |
| `--chips` | `[0, 1, 2, 3, 4]` | int (nargs +) |  |
| `--games` | `2000` | int |  |
| `--procs` | `4` | int |  |

## `experiments/exp53_liang_blocked_reshape.py`

> Experiment 53 - reshaping in Liang et al.'s simulator on chips with blocked patches (backlog S2, second part).

_No command-line options (settings are fixed in the script)._

## `experiments/exp54_droplet_volume.py`

> Experiment 54: does the leaderboard depend on droplet size? (6, 20 and 24 electrodes against the frozen 12)

_No command-line options (settings are fixed in the script)._

## `experiments/exp55_sensor_noise.py`

> Experiment 55: is the ranking robust to a noisy health sensor?

_No command-line options (settings are fixed in the script)._

## `experiments/exp56_deadline_optimum.py`

> Experiment 56: how far is each router from the best on-time rate any router can reach?

_No command-line options (settings are fixed in the script)._

## `experiments/exp57_sensing_gap.py`

> Experiment 57: how much on-time rate does the imperfect sensor cost? (Elfar et al.'s move model)

_No command-line options (settings are fixed in the script)._

## `experiments/exp58_deadline_dp_board.py`

> Experiment 58: the deadline-aware optimal policy on the dice-based board, including the lifetime tracks.

_No command-line options (settings are fixed in the script)._

## `experiments/exp59_optimum_by_deadline.py`

> Experiment 59: does the gap to the optimum grow with a tighter deadline? (which deadline keeps V discriminative)

_No command-line options (settings are fixed in the script)._

## `experiments/exp60_multi_headroom.py`

> Experiment 60: where is the headroom on the multi-droplet track?

_No command-line options (settings are fixed in the script)._

## `experiments/exp61_joint_on_time.py`

> Experiment 61: choosing the joint plan by its exact on-time probability (track M).

_No command-line options (settings are fixed in the script)._

## `experiments/exp62_speed_model_mismatch.py`

> Experiment 62: what a wrong speed model costs our router.

_No command-line options (settings are fixed in the script)._

## `experiments/exp63_four_droplets.py`

> Experiment 63: four droplets at once (track variant M-k4: 30, 40, 50 % blocked, 100 tasks each, deadline 2 x).

_No command-line options (settings are fixed in the script)._

## `experiments/exp64_five_dice_board.py`

> Experiment 64: the single-droplet board with 5 dice per task.

_No command-line options (settings are fixed in the script)._

## `experiments/exp66_assay_life.py`

> Experiment 66: the bioassay track scored as chip life, with 20 chips.

_No command-line options (settings are fixed in the script)._

## `experiments/exp67_usage_spreading.py`

> Experiment 67: spreading actuations to keep a wearing chip alive (L-simple, L-elfar; 10 chips x 1,000 jobs).

_No command-line options (settings are fixed in the script)._

## `experiments/exp68_four_droplets_dice.py`

> Experiment 68: four droplets with 5 dice per task (M-k4, 300 tasks): joint planning against joint planning with the

_No command-line options (settings are fixed in the script)._

## `experiments/exp69_planning_time_new.py`

> Experiment 69: planning time of the routers added on 27 Dec (deadline-dp on V-soft; joint-on-time on M, M-k4).

_No command-line options (settings are fixed in the script)._

## `experiments/exp6_blockage_sweep.py`

> Experiment 6 - Routing performance vs. blockage percentage.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]` | float (nargs +) |  |
| `--mode` | `"soft"` | ["soft", "hard"] |  |
| `--n` | `300` | int | chips (one task each) per level |
| `--size` | `30` | int |  |
| `--radius` | `None` | int | droplet radius (default 1 soft, 0 hard) |
| `--slack` | `1.5` | float |  |
| `--worn` | `flag` |  | good electrodes are also partly worn (50%% degradable, pre-aged 15) |
| `--ppo` | `flag` |  |  |
| `--ppo_steps` | `500_000` | int |  |
| `--out` | `os.path.join(HERE, "..", "results", "blockage_sweep")` |  |  |

## `experiments/exp70_m_five_dice.py`

> Experiment 70: the multi-droplet board (M) with 5 dice per task, every router.

_No command-line options (settings are fixed in the script)._

## `experiments/exp72_exact_choice_ml.py`

> Experiment 72: exact on-time plan choice against the learned plan critic, on track ML (Exp 20 / 42 set-up).

_No command-line options (settings are fixed in the script)._

## `experiments/exp73_liang_four_droplet_failures.py`

> Experiment 73: why the Experiment 21 planner fails with 4 droplets in Liang et al.'s simulator (backlog S4).

_No command-line options (settings are fixed in the script)._

## `experiments/exp74_liang_windowed.py`

> Experiment 74: windowed space-time planning in Liang et al.'s simulator (fixing the deadlocks of Exp 73).

_No command-line options (settings are fixed in the script)._

## `experiments/exp75_lg_board.py`

> Experiment 75: the windowed space-time planner (Exp 74) on the frozen LG board (v1.0 scoring of Exp 29).

_No command-line options (settings are fixed in the script)._

## `experiments/exp77_windowed_blind.py`

> Experiment 77: how much of the windowed planner's gain in Liang et al.'s simulator is health-awareness?

_No command-line options (settings are fixed in the script)._

## `experiments/exp78_window_size.py`

> Experiment 78: sensitivity of the windowed planner to its window (Liang et al.'s simulator, degrade 0.5, 4 droplets,

_No command-line options (settings are fixed in the script)._

## `experiments/exp79_catchup.py`

> Experiment 79: a cheap catch-up rule against the deadline-aware DP (V-hard-elfar, V-soft; 5 dice per task).

_No command-line options (settings are fixed in the script)._

## `experiments/exp7_health_ppo.py`

> Experiment 7 - Making the health-aware PPO agent beat PPO without health.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--variant` |  | list(VARIANTS) |  |
| `--seed` | `0` | int |  |
| `--steps` | `500_000` | int |  |
| `--threads` | `2` | int |  |
| `--runs` |  | (nargs +) | variant:seed ... |
| `--n` | `300` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `"screen"` |  |  |
| `--threads` | `4` | int |  |
| `--tags` |  | (nargs +) |  |
| `--tag` | `"final"` |  |  |
| `--n` | `300` | int |  |
| `--slack` | `1.5` | float |  |

## `experiments/exp7b_optimal_bound.py`

> Experiment 7b - How much better than health-aware A* can ANY single-droplet router be?

_No command-line options (settings are fixed in the script)._

## `experiments/exp80_dp_midpoint.py`

> Experiment 80: the deadline-aware DP with a 1-bit health sensor, planning on the sensed value or on the bin-midpoint

_No command-line options (settings are fixed in the script)._

## `experiments/exp81_m_hard.py`

> Experiment 81: several droplets on chips with walls (track variant M-hard: 2 or 3 droplets, 2-8 % walls, graded

_No command-line options (settings are fixed in the script)._

## `experiments/exp85_plan_choice_slack.py`

> Experiment 85: does the deadline-aware plan choice help at other deadlines? (track M, exact values, no dice)

_No command-line options (settings are fixed in the script)._

## `experiments/exp86_m_hard_dice.py`

> Experiment 86: M-hard with 5 dice per task for the decomposition of Exps 81-84 (headline settings of M-hard:

_No command-line options (settings are fixed in the script)._

## `experiments/exp87_m_hard_routable.py`

> Experiment 87: how many M-hard tasks can be routed at all, and the 5-dice results of Experiment 86 on the routable

_No command-line options (settings are fixed in the script)._

## `experiments/exp88_m_hard_elfar.py`

> Experiment 88: M-hard under Elfar et al.'s frontier move model with a 3-bit health sensor (track M-hard-elfar, same tasks), 3 dice per task, routable tasks only (headline settings of M-hard:

_No command-line options (settings are fixed in the script)._

## `experiments/exp89_v_hard_routable.py`

> Experiment 89: the single-droplet walled track V-hard scored on routable tasks only (goal reachable with reshaping,

_No command-line options (settings are fixed in the script)._

## `experiments/exp8_multi_droplet.py`

> Experiment 8 - First step towards multi-droplet routing.

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--n` | `200` | int | tasks per level |
| `--size` | `20` | int |  |
| `--slack` | `1.5` | float |  |
| `--out` | `os.path.join(HERE, "..", "results", "multi_droplet")` |  |  |

## `experiments/exp90_m_hard_deadline.py`

> Experiment 90: M-hard router ranking at other deadlines (1.5, 2, 3 and 4 x the least time), routable tasks of the

_No command-line options (settings are fixed in the script)._

## `experiments/exp91_seq_failures.py`

> Experiment 91: why sequential routing fails on routable M-hard tasks. For every routable headline task that a router

_No command-line options (settings are fixed in the script)._

## `experiments/exp93_serial_routable.py`

> Experiment 93: M-hard tasks that can be routed one droplet at a time (the others parked at their starts or goals,

_No command-line options (settings are fixed in the script)._

## `experiments/exp94_cbs_budget.py`

> Experiment 94: joint planning under a planning-time budget. The CBS node limit (120 in joint-hv-reshaping) set to

_No command-line options (settings are fixed in the script)._

## `experiments/exp97_five_droplets.py`

> Experiment 97: five droplets (the most the 30 x 30 chip places; 30, 40, 50 % blocked, 100 tasks each, one die), as

_No command-line options (settings are fixed in the script)._

## `experiments/exp98_on_time_fast.py`

> Experiment 98: joint-on-time with a CBS limit of 5 (joint-on-time-fast) against joint-on-time on M and M-k4

_No command-line options (settings are fixed in the script)._

## `experiments/exp99_five_droplets_dice.py`

> Experiment 99: five droplets with 3 dice per task, fast routers only (as Exp 97: 30-50 % blocked, 100 tasks per

_No command-line options (settings are fixed in the script)._

## `experiments/exp9_reshaping.py`

> Experiment 9 - Health-aware droplet reshaping (prototype).

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]` | float (nargs +) |  |
| `--mode` | `"soft"` | ["soft", "hard"] |  |
| `--n` | `300` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--seed_offset` | `0` | int | use a different set of chips and tasks |
| `--tag` | `None` |  | file-name tag (default: the mode) |
| `--out` | `os.path.join(HERE, "..", "results", "reshaping")` |  |  |

## `experiments/exp9_summary.py`

> Experiment 9 summary: combines the three independent task sets of exp9_reshaping.py

_No command-line options (settings are fixed in the script)._

## `experiments/make_figures.py`

> Figures for the main findings, rebuilt from stored results (backlog T3). Writes PNG (200 dpi) and PDF to figures/.

_No command-line options (settings are fixed in the script)._

## `experiments/run_exp20_big.py`

> Bigger run of Experiment 20 (learned plan critic) for the paper:

_No command-line options (settings are fixed in the script)._

## `experiments/run_sensing_all.py`

> Runs every configuration of Experiment 17 (sensing-aware routing) in parallel,

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `10` | int |  |
| `--tasks` | `600` | int |  |
| `--workers` | `max(1, (os.cpu_count() or 2) - 1)` | int |  |

## `experiments/score_sequence_tracks.py`

> Backlog P2b: score the stored sequence-track runs with medaroute.seq_scoring.

_No command-line options (settings are fixed in the script)._

## `experiments/score_track_d.py`

> Score benchmark track D (hidden defects) from the Experiment 25 per-job re-runs of Exp 18

_No command-line options (settings are fixed in the script)._

## `experiments/train_rl_baselines.py`

> Retrain the two learned routers from the literature for the benchmark (medabench/learned.py).

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `router` |  | sorted(ENVS) |  |
| `--steps` | `1_500_000` | int |  |
| `--envs` | `8` | int |  |
| `--seed` | `0` | int |  |
| `--threads` | `4` | int |  |
| `--gamma` | `0.99` | float |  |
| `--max-use` | `None` | int | liang2021: most prior actuations per electrode |
| `--init` | `flag` |  | continue from the saved weights |
| `--out` | `None` |  | where to save the weights (default: medabench/models) |
| `--log` | `None` |  | training log name (default: the router) |

