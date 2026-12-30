# How to reproduce everything

## 1. Environment

- Python 3.10 or newer. Dependencies (`requirements.txt`): numpy >= 1.24, gymnasium >= 0.29,
  matplotlib >= 3.7, torch >= 2.0, stable-baselines3 >= 2.3, scipy >= 1.10. The planners and the
  benchmark need only numpy, gymnasium and scipy; torch and stable-baselines3 are needed only for
  the learning experiments (4, 6 with `--ppo`, 7, 15, 16 agents, 20, 21, 33).
- Hardware used: a laptop with an AMD Ryzen 7 (16 threads, no GPU) for Experiments 1-4 (also
  Colab), 21-33 and the bigger Exp 20 run; 4-core cloud machines for Experiments 6-20. Run times
  below are for those machines.
- Liang et al.'s simulator (Exps 21, 22, 29, track LG) is downloaded automatically at a fixed
  commit into `data/liang_meda_env/` (needs internet once).
- The UCR MFSimStatic assay files (Exp 14, track A) are downloaded on first use (academic licence,
  not redistributed).

```bash
git clone https://github.com/nomad-gokul/AI-Based-Reliable-Droplet-Routing-for-MEDA-Biochips-Using-Deep-Reinforcement-Learning.git
cd AI-Based-Reliable-Droplet-Routing-for-MEDA-Biochips-Using-Deep-Reinforcement-Learning
python -m venv .venv && . .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install .                                     # optional: the medabench package and command line
```

No local Python: open `run_experiments.ipynb` in Google Colab (Experiments 1-4).

## 2. Tests

```bash
python -m pytest -q
```

16 test files ([code reference](code_reference.md#tests-tests)). The latest full run recorded in
the research log (30 Dec 2026) gave 145 passed, 4 skipped. The PPO test needs the trained Exp 7
models (`results/health_ppo/models/`, kept on the laptop, or set `MEDA_PPO_MODELS`); tests that need
files that are not present are skipped.

Some tests check the frozen benchmark against stored results: every task set's checksum and chip
fingerprint, Exp 6 reachability on all 27 B settings, Exp 24 least times on all 3,200 M tasks,
Exp 17 per-job flags on 113 chip x policy files, Exp 11 per-job results under both wear models,
Exp 21 games, Exp 9 reachable counts.

## 3. Every experiment

All commands run from the repository root. Each experiment page lists every option of its
scripts; [`script_parameters.md`](script_parameters.md) lists all of them in one place.

| Exp | Command(s) | Time | Output |
|---|---|---|---|
| 1 | `python experiments/exp1_visualize.py` | ~2 s | `results/exp1_paths.png` |
| 2 | `python experiments/exp2_degradation_levels.py` | ~15 s | `results/exp2_*` |
| 3 | `python experiments/exp3_lifetime.py` | ~1 min | `results/exp3_*` |
| 3b | `python experiments/exp3_wear_analysis.py` | ~3 min | `results/exp3_wear_analysis/` |
| 4 | `python experiments/exp4_ppo.py --timesteps 300000` | ~12 min | `results/exp4_*` |
| 6 | `python experiments/exp6_blockage_sweep.py --mode soft` (also `--mode soft --worn`, `--mode hard --worn`, `--size 12 --ppo --ppo_steps 500000`) | 2-20 min each | `results/blockage_sweep/` |
| 7 | `python experiments/exp7_health_ppo.py train --variant ego_bc --seed 0` (each variant and seed), then `eval --runs nohealth:0 health:0 ego_bc:0 ...` | 25-60 min per agent | `results/health_ppo/` |
| 7b | `python experiments/exp7b_optimal_bound.py` | ~30 s | `results/health_ppo/optimal_bound.csv` |
| 8 | `python experiments/exp8_multi_droplet.py` | ~5 min | `results/multi_droplet/` |
| 9 | `python experiments/exp9_reshaping.py --mode soft` with `--seed_offset 0`, `1`, `2`; `--mode hard --levels 0.02 0.04 0.06 0.08 0.1 0.12 0.15 0.2`; then `exp9_summary.py` | ~3 min each | `results/reshaping/` |
| 10 | `python experiments/exp10_published_baselines.py --mode soft --seed_offset 0` (and 1, 2; `--mode hard`), then `--summary` | ~3 min each | `results/published_baselines/` |
| 11 | `python experiments/exp11_lifetime_wear.py --chips 2 3 4 5 6 7 8 9 10 11 --tasks 1000 --lam 2`, then `--summary` | ~3 min per chip | `results/lifetime_wear/` |
| 12 | `python experiments/exp12_multi_reshaping.py`, then `--summary` | ~40 min | `results/multi_reshaping/` |
| 13 | `python experiments/exp13_joint_multi.py --droplets 3 --levels 0.3 --tag k3_3` (one window per level), then `--summary` | ~1.5 h in 10 windows | `results/joint_multi/` |
| 14 | `python experiments/exp14_bioassays.py --assay invitro --chips 0` (also `protein`, `pcr --runs 150`, chips 0-4), then `--summary`; Exps 10 and 11 again with `--model elfar` | 10-15 min per chip | `results/bioassays/`, `results/*_elfar/` |
| 15 | `python experiments/exp15_imitation_agent.py --variant bc-ft` (each variant), `--setting blockage --variant bc-ft --eval_episodes 100`, then `--report` | ~50 min per variant | `results/exp15/` |
| 16 | `python experiments/exp16_lifetime_benchmark.py --part routers` (also `--part sites`, `--part agents`) | ~4-5 min each | `results/exp16/` |
| 17 | `python experiments/run_sensing_all.py` (every regime, restartable), or `exp17_sensing_lifetime.py --chips ... --tasks 1500`; then `exp17_summary.py`, `exp17_figures.py` | not recorded (818 chip runs) | `results/sensing/` |
| 18 | `python experiments/exp18_hidden_defects.py --hidden 0.05 --cluster 2 --tasks 400 --fault 0 --chips 0 1 2 3 4 5 6 7 --tag h0.05_c2` (each setting), then `exp18_summary.py`, `exp18_figure.py` | ~15 min per setting | `results/hidden_defects/` |
| 19 | `python experiments/exp19_rl_headroom.py --droplets 2 3 --levels 0.2 0.3 0.4 --n 100 --tag a`, then `--summary` | not recorded | `results/rl_headroom/` |
| 20 | `python experiments/exp20_rl_multi.py tasks --set train --first 9000000 --n 400`; `tasks --set test --n 100`; `collect`; `critic`; `test`; `summary` (see the page); bigger run `run_exp20_big.py` | ~66 min (big run, 16 threads) | `results/rl_multi/` |
| 21 | `python experiments/exp21_liang_benchmark.py --part plan`; `--part train ...`; `--part marl`; `--part summary` | MARL training ~55 steps/s on the laptop | `results/liang_benchmark/` |
| 22 | `python experiments/exp22_reshape_headroom.py` | 87 s on 10 processes | `results/liang_reshape/` |
| 23 | `python experiments/exp23_tier_calibration.py` | ~1 s | `results/benchmark_tiers/` |
| 24 | `python experiments/exp24_multi_deadline.py --procs 14`, then `--summary` | 19 min on 15 processes | `results/multi_deadline/` |
| P2, P2b | `python -m medaroute.scoring ...`; `python experiments/score_sequence_tracks.py` | seconds / ~2 min | `results/benchmark_scoring/` |
| 25 | `python experiments/exp25_hidden_defects_jobs.py --workers 14`, then `score_track_d.py` | 26 min on 14 processes | `results/hidden_defects_jobs/`, `results/benchmark_scoring/seq_D_*` |
| 26 | `python experiments/exp26_aspect_ratio.py --workers 14`, then `exp26_summary.py` | 15 min on 14 processes | `results/aspect_ratio/` |
| Q1 | `python experiments/build_tasksets_v1.py` | 22 s | `benchmark/tasks/v1.0/` |
| 27 | `python experiments/exp27_runner_check.py --workers 14` | 47 min | `results/runner_check/` |
| 28 | `python experiments/exp28_seq_runner.py --workers 14 --part 1 2` | ~44 min (part 1), ~17 min (part 2) | `results/runner_seq/` |
| 29 | `python experiments/exp29_lg_l_runner.py --workers 14 --part 1 2` | 31-271 s per LG setting (part 1) | `results/runner_lg_l/` |
| 30 | `python experiments/exp30_r_runner.py --workers 14` | 15 s | `results/runner_r/` |
| 31 | `python experiments/exp31_ml_runner.py --workers 14` | 12 min | `results/runner_ml/` |
| 32 | `python experiments/exp32_tier_rule.py` | seconds | `results/tier_rule/` |
| 33 | `python experiments/exp33_ppo_board.py --workers 9` (needs the Exp 7 models) | 8 min | `results/runner_ppo/` |
| Leaderboard | `python experiments/build_leaderboard_v1.py` | seconds | `benchmark/LEADERBOARD.md` |

Every script takes `--help`. The RL experiments are not bit-for-bit reproducible across hardware
(for example, Exp 4 on a Colab GPU gave 0.690 / 0.650 instead of 0.684 / 0.662).

## 3b. Experiments 34-265 (the `medabench` package)

These experiments first score routers on tracks, then an analysis script reads the stored per-task
results (`results/benchmark/<track>/<router>.npz`) and writes `results/<experiment>/SUMMARY.md`.

```bash
python -m medabench.score --list                                  # routers and tracks
python -m medabench.score --router hv-reshaping --track V-soft     # one router on one track (add --jobs N)
python -m medabench.score --router hv-reshaping --track V-soft --quick   # smoke run on the first tasks
python experiments/exp134_life_3k.py                              # an analysis script (each page names its own)
bash experiments/reproduce_dec27.sh                               # every analysis of Exps 34-265 from the stored results
python experiments/check_frozen_tasks.py                          # every frozen track still builds the same tasks
python experiments/make_figures.py                                # the paper figures in figures/
python experiments/train_rl_baselines.py elfar2023 --steps 2000000   # retrain the learned baselines (see the script)
```

Each experiment page names the tracks and routers it needs in its "Protocol" section. The
bioassay tracks download the UCR MFSimStatic assay files into `data/assays/` on first use.
The latest full test run recorded in the research log: 145 passed, 4 skipped.

## 4. Files that are not in the repository

These were produced on the project laptop (worktrees under `C:\Users\Gokul\`) and are too large
or not yet committed. Each can be rebuilt by the script named.

| Files | Size | Where | Rebuilt by |
|---|---|---|---|
| Trained PPO / imitation models (Exps 4, 6, 7, 15) | ~28 MB each | `results/health_ppo/models/`, `results/exp15/runs/` | the training commands above |
| Exp 21 result files (`games.csv`, `summary.csv`, MARL logs) | ~12 MB | `C:\Users\Gokul\meda-liang\results\liang_benchmark\` | `exp21_liang_benchmark.py` (the planner games are also reproduced in `results/runner_lg_l/`) |
| Exp 20 task cache | - | created by `exp20_rl_multi.py tasks` | `exp20_rl_multi.py tasks` |
| Exp 25 per-job `.npz`, `seq_D_jobs.csv` | 6.6 + 5.8 MB | `C:\Users\Gokul\meda-research\results\...` | `exp25_hidden_defects_jobs.py`, `score_track_d.py` (~27 min) |
| `seq_S_jobs.csv`, `seq_L_jobs.csv` | 18 + 5 MB | same | `score_sequence_tracks.py` (~2 min) |
| `exp24_long.csv` | 840 KB | same | `scoring.wide_to_long` |
| Runner chip-run caches (Exps 28, 29) | - | `C:\Users\Gokul\meda-research\results\runner_seq\cache\` | the runner scripts |
| Liang `meda.py` | - | `data/liang_meda_env/` (gitignored) | downloaded on first use |

## 5. Laptop launchers

`run_sensing.bat` starts the Exp 17 run in a visible window on Windows. The presentation demos
(animated reshaping comparison, one-click demo menu) were kept outside the repository.
