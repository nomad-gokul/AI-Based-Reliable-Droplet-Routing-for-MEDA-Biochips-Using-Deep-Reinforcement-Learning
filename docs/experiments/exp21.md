# Experiment 21: Inside Liang et al.'s published simulator (meda-env)

[<- Experiment 20](exp20.md) · [All experiments](README.md) · [Experiment 22 ->](exp22.md)

| | |
|---|---|
| **Question** | How do our planners compare with Liang et al.'s baseline (and their MARL) inside their own released simulator? |
| **Result** | Clean games, 2 droplets on a wearing chip: 40.2 % (health-aware planner) vs 32.0 % (health-blind) vs 24.5 % (their static router); fresh chip, 3 droplets: 70.2 vs 30.0. Retraining their MARL on a CPU reached only random level (negative; no claim about their trained agents). |
| **Type** | Positive and negative results |
| **When** | 7 Dec 2026 (phase: External validation) |
| **Scripts** | [`experiments/exp21_liang_benchmark.py`](../../experiments/exp21_liang_benchmark.py) |
| **Library code** | [`medaroute/liang_env.py`](../../medaroute/liang_env.py), [`medaroute/liang_marl.py`](../../medaroute/liang_marl.py) |
| **Results** | `results/liang_benchmark/` (on the laptop; see notes) |

## Notes added when the research was frozen (30 Dec 2026)

- Code is on branch `liang-benchmark` (draft PR #19) and on `research-daily`. The raw result files (`games.csv` about 12 MB, `summary.csv`, training logs) were produced on the laptop in `C:\Users\Gokul\meda-liang\results\liang_benchmark\` and are not committed yet. Experiment 29 re-ran every planner game through the benchmark runner and reproduced all 180,000 games exactly; those files are in `results/runner_lg_l/`.
- Liang et al.'s `meda.py` is downloaded at a fixed commit (e0ba12a, Apache-2.0) into `data/liang_meda_env/` on first use; it is not redistributed.

## Set-up, results and findings

Liang et al. (ICML 2021) released the MEDA simulator their multi-agent RL router was trained in
([tcliang-tw/meda-env](https://github.com/tcliang-tw/meda-env), Apache-2.0). Their paper compares the RL agents only with a static
router, by total reward. [`exp21_liang_benchmark.py`](../../experiments/exp21_liang_benchmark.py) downloads their `meda.py` (fixed commit) and
runs every router in it unchanged ([`medaroute/liang_env.py`](../../medaroute/liang_env.py)): 30×60 chip, 7×7 droplets, their wear model
(τ^⌊n/50⌋, τ ~ U[0.6, 1)), their contamination distance. One fresh chip per run, 2,000 games in a row on it (the chip wears as it is used),
5 chips, the same tasks for every router. **Clean** = every droplet arrived within their step limit and no two droplets came too close.

| Clean games (%), mean of 5 chips | Their baseline router | Our planner, health-blind | **Our planner, health-aware** |
|---|:---:|:---:|:---:|
| 2 droplets, fresh chip | 68.0 | 89.4 | **89.4** |
| 3 droplets, fresh chip | 30.0 | 70.2 | **70.2** |
| 4 droplets, fresh chip | 8.5 | 48.2 | **48.2** |
| 2 droplets, every electrode wears | 24.5 | 32.0 | **40.2** |
| 3 droplets, every electrode wears | 5.4 | 11.2 | **14.7** |
| 4 droplets, every electrode wears | 0.7 | 4.2 | **5.3** |

- Their baseline always delivers every droplet on a fresh chip, but with 4 droplets 91.5% of its games have a contamination risk.
  Our planner pays for spacing with arrivals (66–95% of games with every droplet delivered on a fresh chip).
- On wearing chips the health map decides the margin (+8.2 points clean with 2 droplets), and that is the input their RL agents do not observe.
- **Negative result:** retraining their RL agents (PyTorch port of their concurrent PPO, [`medaroute/liang_marl.py`](../../medaroute/liang_marl.py))
  on a 16-thread laptop CPU reached only random-level success after 133k steps per seed (3 seeds, logs in
  [`results/liang_benchmark/`](../../results/liang_benchmark/)); their paper reports needing ~100k–200k games. We make no claim about their trained agents.

## Protocol as documented in the script

`experiments/exp21_liang_benchmark.py`:

```text
Experiment 21 - our planner against Liang et al.'s multi-agent RL router, in THEIR simulator.

Liang et al. (ICML 2021) released the MEDA multi-droplet simulator their MARL agents were
trained in (github.com/tcliang-tw/meda-env). Their paper compares the MARL agents only
with a static offline router, by total reward. Here every router runs in their
simulator, unchanged (medaroute/liang_env.py), on the same stored task sequences:

  Static router      their own baseline (offline x/y routes, retried when a move fails)
  MARL (Liang 2021)  their concurrent PPO agents, retrained with their settings
                     (medaroute/liang_marl.py); observation without health, as published
  MARL + health      the same agents with the health map as a 4th input (our addition)
  Planner            online cost-to-go planner, health-blind (expected steps with p = 1)
  Health planner     the same planner with their move-success model (1 / mean health)

Protocol (their degradation evaluation): one fresh chip per run, 2,000 routing games in a
row on it, so the chip wears as it is used; 30 x 60 electrodes, 7 x 7 droplets,
health tau^floor(n/50) with tau ~ U[0.6, 1) on a fraction `per_degrade` of electrodes.
Every router gets the same chip (same decay factors) and the same 2,000 tasks.
Reported: games where every droplet arrived within their step limit (w + l = 90),
games with a contamination risk (two droplets closer than 1.5 (r_i + r_j)), clean games
(every droplet arrived AND no contamination risk at any step), and their score.
(An electrode loses health only every 50 actuations, so wear shows after hundreds of games.)

  python experiments/exp21_liang_benchmark.py --part plan                 # planners, all settings
  python experiments/exp21_liang_benchmark.py --part train --agents 2 --degrade 1.0 --seed 0 --steps 500000 --threads 5
  python experiments/exp21_liang_benchmark.py --part marl                 # evaluate every trained model
  python experiments/exp21_liang_benchmark.py --part summary
Outputs: results/liang_benchmark/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp21_liang_benchmark.py --part plan                 # planners, all settings
python experiments/exp21_liang_benchmark.py --part train --agents 2 --degrade 1.0 --seed 0 --steps 500000 --threads 5
python experiments/exp21_liang_benchmark.py --part marl                 # evaluate every trained model
python experiments/exp21_liang_benchmark.py --part summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp21_liang_benchmark.py`**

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
