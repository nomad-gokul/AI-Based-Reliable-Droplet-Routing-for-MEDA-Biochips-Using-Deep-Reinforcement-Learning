# Experiment 4: First PPO agents (with and without the health map)

[<- Experiment 3](exp03.md) · [All experiments](README.md) · [Experiment 6 ->](exp06.md)

| | |
|---|---|
| **Question** | Can a PPO agent learn to route, and does the health map help it? |
| **Result** | Both agents learn (0.684 / 0.662 test success) and beat A* (0.644) but not health-aware A* (0.788); the health map did not help yet. |
| **Type** | Negative result |
| **When** | Sep 2026 (phase: Foundations) |
| **Scripts** | [`experiments/exp4_ppo.py`](../../experiments/exp4_ppo.py) |
| **Library code** | [`medaroute/env.py`](../../medaroute/env.py) |
| **Results** | [`results/exp4_eval.csv`](../../results/exp4_eval.csv), [`results/exp4_eval.png`](../../results/exp4_eval.png), [`results/exp4_learning_curve.png`](../../results/exp4_learning_curve.png) |

## Set-up, results and findings

Two PPO agents (Stable-Baselines3, small 3-layer CNN) trained for 300k steps each on
12×12 chips with 50% degradable electrodes, a new random pre-aged chip every episode.
One agent sees the electrode health map; the other doesn't. All four methods are then tested
on the **same 500 unseen chips**.

| Method | Test success rate | Routing time of successful tasks (cycles) |
|---|:---:|:---:|
| A\* | 0.644 | 9.0 |
| **Health-aware A\*** | **0.788** | **8.8** |
| PPO without health map | 0.684 | 9.1 |
| PPO with health map | 0.662 | 9.1 |

<p align="center">
  <img src="../../results/exp4_learning_curve.png" width="49%" alt="PPO training curves">
  <img src="../../results/exp4_eval.png" width="49%" alt="Test success of all four methods">
</p>

- **Both agents learn to route:** training success climbs from ~0 to ~99–100% (left), and on unseen chips both beat plain A\*.
- **Neither beats health-aware A\* yet, and the health map hasn't helped so far.** The agent with the health channel
  learns more slowly (90% training success after ~160k steps vs ~100k), so it has less time left to refine its policy.
- The training step limit (3× shortest path) is looser than the test deadline (1.5×), and health affects the reward only
  indirectly through failed moves. These are the first things to change (see [Next steps](../../README.md#next-steps)).
- With 500 test tasks the standard error is about ±2 percentage points and only one seed was trained, so the gaps
  between the PPO agents and A\* are not yet conclusive.

> Numbers are from a CPU run of `exp4_ppo.py --timesteps 300000`. RL training is not bit-for-bit reproducible across
> hardware, so a GPU run gives slightly different values (the report's Colab run got 0.690 and 0.650).

## Protocol as documented in the script

`experiments/exp4_ppo.py`:

```text
Experiment 4 - PPO agent, with vs without the electrode-health map.

  * "PPO (no health)" : observation = droplet, goal, blocked  (Liang et al. style)
  * "PPO (health)"    : observation + electrode health map    (Elfar et al. style)

Each agent is trained with PPO (Stable-Baselines3) and a small CNN on random
pre-aged chips (a new chip every episode). Both are then evaluated next to
A* and health-aware A* on the SAME set of test chips and tasks.

Outputs (results/):
  exp4_model_health.zip, exp4_model_nohealth.zip  trained agents
  exp4_monitor_*.monitor.csv                      training logs
  exp4_learning_curve.png                         training success rate
  exp4_eval.csv, exp4_eval.png                    test comparison

Examples:
  python experiments/exp4_ppo.py --timesteps 20000           # quick smoke test
  python experiments/exp4_ppo.py                             # full run (use a GPU)
  python experiments/exp4_ppo.py --only health --timesteps 1000000
  python experiments/exp4_ppo.py --eval_only                 # re-evaluate saved models
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp4_ppo.py --timesteps 300000   # 4: trains and evaluates both PPO agents (~12 min)
python experiments/exp4_ppo.py --timesteps 20000           # quick smoke test
python experiments/exp4_ppo.py                             # full run (use a GPU)
python experiments/exp4_ppo.py --only health --timesteps 1000000
python experiments/exp4_ppo.py --eval_only                 # re-evaluate saved models
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp4_ppo.py`**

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
