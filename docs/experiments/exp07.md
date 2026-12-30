# Experiment 7: A health-aware PPO that beats both PPO agents (and 7b: exact optimum)

[<- Experiment 6](exp06.md) · [All experiments](README.md) · [Experiment 8 ->](exp08.md)

| | |
|---|---|
| **Question** | Can a PPO agent that sees health beat PPO without health, and how close can any router get to the optimum? |
| **Result** | Droplet-centred view + cost-to-go + warm start beats both PPO baselines at every level over 3 seeds (187 vs 148/151 at 40 %), but stays below health-aware A* (194). The exact deadline-optimal router beats health-aware A* by at most 4 of 300 tasks. |
| **Type** | Positive and negative results |
| **When** | Oct - Nov 2026 (phase: Learning) |
| **Scripts** | [`experiments/exp7_health_ppo.py`](../../experiments/exp7_health_ppo.py), [`experiments/exp7b_optimal_bound.py`](../../experiments/exp7b_optimal_bound.py) |
| **Library code** | [`medaroute/blockage.py`](../../medaroute/blockage.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/health_ppo/`](../../results/health_ppo/) |

## Set-up, results and findings

Same benchmark as Experiment 6 with PPO: 12×12 chip, 3×3 droplet, 300 tasks per blockage level (the
**same tasks** as Experiment 6, so A\* and health-aware A\* give identical numbers). Every agent is trained for
500k steps on chips with random 0–90% blockage. The two baselines are the agents of Experiments 4 and 6:
**PPO (no health)** sees only the droplet and the goal, **PPO (health map)** also sees the blockage map.

**What we tried** (one seed each, then the best over 3 seeds; [`exp7_health_ppo.py`](../../experiments/exp7_health_ppo.py)):

| Idea | Effect |
|---|---|
| Reward shaping with the health-aware cost-to-go (each move is rewarded by the expected time it saves) | ≈ no change |
| Giving the agent health-aware A\*'s cost-to-go map and move-success map as extra input channels | ≈ no change |
| Warm start by imitating health-aware A\* (behaviour cloning, 96% agreement) | small gain, still ≈ plain A\* |
| **Droplet-centred view**: an 11×11 window around the droplet, cost-to-go relative to the droplet's own | **large gain**: the same imitation now reaches near health-aware A\* |

The key problem was not the reward or the information, but *where* it was shown. On the full-chip image the
network must learn the same "look at your neighbours" rule separately for each of the 100 droplet positions; in a
window centred on the droplet, one rule works everywhere. The final agent (**Health-aware PPO**) uses the droplet-centred
view, the cost-to-go map, a steps-left channel, shaped reward, the real 1.5× deadline in training, and a warm start from health-aware A\*.

Tasks meeting the deadline (out of 300; PPO rows are the mean of 3 seeds):

| Blocked | A\* | Health-aware A\* | PPO (no health) | PPO (health map) | **Health-aware PPO** | Imitation only | No warm start (1 seed) |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 10% | 288 | 294 | 285 | 282 | **292** | 293 | 290 |
| 20% | 274 | 283 | 266 | 262 | **283** | 282 | 269 |
| 30% | 199 | 229 | 194 | 192 | **220** | 218 | 207 |
| 40% | 156 | 194 | 148 | 151 | **187** | 183 | 179 |
| 50% | 92 | 121 | 94 | 87 | **114** | 115 | 105 |
| 60% | 44 | 63 | 37 | 38 | **57** | 58 | 45 |
| 70% | 19 | 33 | 17 | 17 | **29** | 28 | 20 |
| 80% | 10 | 14 | 9 | 6 | **13** | 13 | 12 |
| 90% | 5 | 5 | 3 | 1 | **4** | 5 | 3 |

<p align="center"><img src="../../results/health_ppo/count_final.png" width="100%" alt="Successful tasks: PPO agents vs A*"></p>

- **Health-aware PPO beats both PPO baselines at every blockage level**, within the deadline and eventually.
  Its *worst* seed beats the *best* seed of both baselines at every level. Eventually-delivered tasks at 80% blocked: 223 vs 164 / 133.
- On the tasks every method solved, it is faster than both baselines at 40% and from 60% blocked upwards (e.g. 14.2 vs 15.8–16.0 steps at 60%),
  but 2–5% slower at 10–30% and 50% blocked when it is given a 10× budget, a setting it was not trained for ([`steps_final.png`](../../results/health_ppo/steps_final.png)).
- It stays below health-aware A\* (187 vs 194 at 40%, 57 vs 63 at 60%). Most of the gain comes from the droplet-centred view and the warm start;
  PPO fine-tuning on top of the imitation adds little (compare "Imitation only").

**Why no single-droplet router can beat health-aware A\* by much here** ([`exp7b_optimal_bound.py`](../../experiments/exp7b_optimal_bound.py)).
On a chip that does not change during the task, the router that *maximises the chance of meeting the deadline* can be computed
exactly by dynamic programming over (position, steps left). On the same tasks it beats health-aware A\* by at most 4 tasks in 300
(e.g. 125 vs 121 at 50% blocked, [`optimal_bound.csv`](../../results/health_ppo/optimal_bound.csv)). So health-aware A\* is
already near-optimal for one droplet on a fixed chip, and a learned router can only pay off where that planner stops being
optimal: chips that wear *during* routing, several droplets, or richer droplet actions such as reshaping (Experiment 9).

## Protocol as documented in the script

`experiments/exp7_health_ppo.py`:

```text
Experiment 7 - Making the health-aware PPO agent beat PPO without health.

Same benchmark as Experiment 6 with PPO: 12x12 chip, 3x3 droplet, each
electrode blocked with probability b (10 ... 90 %), a move succeeds with
probability = share of good electrodes under the droplet. Every agent is
trained on chips with random 0-90 % blockage, and all methods are tested on
the SAME 300 tasks per blockage level as Experiment 6.

PPO variants (same network, same training budget):
  nohealth       sees droplet + goal only                          (baseline)
  health         + the blockage/health map; exp6 training rules    (baseline)
  shaped         health map + health-aware reward shaping, 2x training limit
  costmap        + move-success map and health-aware cost-to-go map
  costmap_shaped costmap + reward shaping
  full           costmap + shaping + warm start by imitating health-aware A*

  python experiments/exp7_health_ppo.py train --variant full --seed 0 --steps 500000
  python experiments/exp7_health_ppo.py eval --runs nohealth:0 health:0 full:0
Outputs go to results/health_ppo/ (models in results/health_ppo/models/).
```

`experiments/exp7b_optimal_bound.py`:

```text
Experiment 7b - How much better than health-aware A* can ANY single-droplet router be?

On a chip that does not change during the task, the router that maximises the
chance of arriving before the deadline can be computed exactly by dynamic
programming over (droplet position, steps left):

  V_t(u) = max over moves a of  p(u) * V_{t-1}(u + a) + (1 - p(u)) * V_{t-1}(u)
  V_t(goal) = 1,  V_0(u) = 0 elsewhere

(a failed move leaves the droplet where it is). This is an upper bound for every
router that moves one 3x3 droplet in the 8 directions, learned ones included.
It is run on Experiment 6/7's exact tasks (12x12 chip, 300 tasks per level).

  python experiments/exp7b_optimal_bound.py
Output: results/health_ppo/optimal_bound.csv
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp7_health_ppo.py train --variant ego_bc --seed 0   # 7: trains one PPO variant (see the file for all variants) (~25–60 min)
python experiments/exp7_health_ppo.py eval --runs nohealth:0 health:0 ego_bc:0   # 7: tests trained agents on Experiment 6's 300 tasks per level (~5 min per agent)
python experiments/exp7_health_ppo.py train --variant full --seed 0 --steps 500000
python experiments/exp7_health_ppo.py eval --runs nohealth:0 health:0 full:0
python experiments/exp7b_optimal_bound.py   # 7b: exact best-possible router on the same tasks (~30 s)
python experiments/exp7b_optimal_bound.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp7_health_ppo.py`**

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

**`exp7b_optimal_bound.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/health_ppo/` (13 files): `count_ablation.png`, `count_final.png`, `count_screen.png`, `optimal_bound.csv`, `runs_ablation.csv`, `runs_final.csv`, `runs_screen.csv`, `steps_ablation.png`, `steps_final.png`, `steps_screen.png`, `summary_ablation.csv`, `summary_final.csv`, `summary_screen.csv`
