# Experiment 20: A learned plan critic for several droplets

[<- Experiment 19](exp19.md) · [All experiments](README.md) · [Experiment 21 ->](exp21.md)

| | |
|---|---|
| **Question** | Can a learned value function choose among candidate joint plans better than the joint planner? |
| **Result** | Critic beats the joint planner on all 300 three-droplet tasks: 58.5 % vs 54.0 % (+4.5 pts, CI +3.0..+6.2; 30 % blocked +8.6), equal to a 40-runs-per-plan simulation pick at 0.1 ms vs 388 ms. Holds for 4 droplets and a 40x40 chip. End-to-end PPO executor did not beat the planner (negative). |
| **Type** | Positive result |
| **When** | 1 Dec 2026 (phase: Learning) |
| **Scripts** | [`experiments/exp20_rl_multi.py`](../../experiments/exp20_rl_multi.py), [`experiments/run_exp20_big.py`](../../experiments/run_exp20_big.py) |
| **Library code** | [`medaroute/rl_multi.py`](../../medaroute/rl_multi.py), [`medaroute/multi.py`](../../medaroute/multi.py) |
| **Results** | [`results/rl_multi/`](../../results/rl_multi/) |

## Set-up, results and findings

The joint planner (Experiment 13) minimises the *sum of expected* routing times. The real goal is that *every*
droplet arrives before the deadline while moves fail at random; solving that exactly is intractable. For each task
we build 7 candidate joint plans (the CBS plan and prioritised plans in every droplet order) and let a learned critic
pick one. The critic is a small neural network (2 hidden layers of 64) that reads 19 features of a plan (planned finish times against the
deadline, planned waits, the worst and mean move-success chance on each droplet's route) and predicts the chance that every droplet
arrives on time. It is trained by Monte-Carlo value learning on **264,704 simulated runs** (1,200 training tasks ×
every candidate × 32 dice); none of the test tasks or dice are used in training
([`medaroute/rl_multi.py`](../../medaroute/rl_multi.py), [`exp20_rl_multi.py`](../../experiments/exp20_rl_multi.py)).

Test: all 300 three-droplet tasks of Experiment 13 (100 per blockage level), 8 dice each, paired with the planner:

| Blocked | Joint plan (Exp 13) | Simulation pick (10 runs/plan) | Simulation pick (40 runs/plan) | **Learned critic** (3 seeds) | Best candidate in hindsight |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 20% | 85.0% | 87.9% | 88.2% | **87.9%** (+2.9 pts, CI +0.7 to +5.3) | 90.6% |
| 30% | 53.9% | 61.9% | 62.3% | **62.5%** (+8.6 pts, CI +5.3 to +12.2) | 66.0% |
| 40% | 23.0% | 24.0% | 24.5% | **25.1%** (+2.1 pts, CI −0.1 to +4.5) | 28.9% |
| all | 54.0% | 57.9% | 58.3% | **58.5%** (+4.5 pts, CI +3.0 to +6.2) | 61.8% |
| decision time | – | 97 ms | 388 ms | **0.1 ms** | – |

<p align="center"><img src="../../results/rl_multi/rl_multi.png" width="85%" alt="Learned plan critic vs joint planner, 3 droplets"></p>

- **The learned critic beats our best multi-droplet planner** with every seed (58.9%, 58.1%, 58.5%), and most at 30%
  blocked (+8.6 points, +16% more tasks with every droplet on time). It closes 57% of the gap to the best candidate in hindsight.
- It is as good as a planner that **simulates every candidate 40 times** before choosing, but decides in 0.1 ms instead of
  388 ms. The candidate plans themselves still have to be built (about 1 s per task in Python) for both.
**Bigger run on more droplets and a larger chip** ([`run_exp20_big.py`](../../experiments/run_exp20_big.py), 1,200 training
and 300 new test tasks per set-up, 20/30/40% blocked, 8 dice per test task):

| Set-up | Joint plan (CBS, as Exp 13) | Simulation pick, 40 runs/plan | **Learned critic** | Best candidate in hindsight |
|---|:---:|:---:|:---:|:---:|
| 3 droplets, 30×30, 5 seeds | 54.0% | 58.3% (945 ms) | **58.4%** (+4.4 pts, CI +2.9 to +6.1; seeds 58.0–58.9%) | 61.8% |
| 4 droplets, 30×30, 3 seeds | 45.4% | 50.2% (1,591 ms) | **48.9%** (+3.5 pts, CI +1.4 to +5.7; seeds 48.7–49.2%) | 53.6% |
| 3 droplets, 40×40, 3 seeds | 60.8% | 64.5% (1,232 ms) | **64.6%** (+3.8 pts, CI +2.3 to +5.5; seeds 64.5–64.9%) | 66.8% |

Every seed in every set-up beats the joint planner. The critic matches the 40-run simulation pick with 3 droplets
(both chip sizes); with 4 droplets it is 1.3 points behind it, at about 0.1 ms instead of 1.6 s per decision.

- **Honest limits.** The win comes from a learned *value* (one decision per task), not from end-to-end deep RL.
  A PPO controller that also steers the droplets step by step (wait, take the planned move, or detour), warm-started as an
  exact copy of the planner, did **not** improve on it in training: those decisions are worth at most ~1–3 points
  (Experiment 19) and the 0/1 reward was too noisy. Simulation only; up to 4 droplets tested.

## Protocol as documented in the script

`experiments/exp20_rl_multi.py`:

```text
Experiment 20 - A learned controller (PPO) on top of the joint plan for several droplets.

See medaroute/rl_multi.py for the controller. Training:
  1. behaviour cloning: copy Experiment 13's executor (follow the plan, else wait)
  2. PPO on the real reward (1 if every droplet arrives within the deadline), with
     common random numbers: in every training run the advantage is the policy's
     outcome minus the planner's outcome on the same chip and the same dice
     (a valid baseline: it does not depend on the policy's actions)
  3. the weights that score best on validation tasks (never the test tasks) are kept
Test: Experiment 13's tasks (3 droplets, 30x30, 20/30/40% blocked), several dice per task,
paired comparison with the planner and with hand-made rules.

  python experiments/exp20_rl_multi.py tasks --set train --first 9000000 --n 400
  python experiments/exp20_rl_multi.py tasks --set test --n 100
  python experiments/exp20_rl_multi.py train --seed 0 --iters 300
  python experiments/exp20_rl_multi.py test --seed 0
  python experiments/exp20_rl_multi.py summary
Outputs: results/rl_multi/
```

`experiments/run_exp20_big.py`:

```text
Bigger run of Experiment 20 (learned plan critic) for the paper:
  3 droplets, 30x30 chip, 5 critic seeds (Experiment 13's test tasks)
  4 droplets, 30x30 chip, 3 critic seeds (new test tasks)
  3 droplets, 40x40 chip, 3 critic seeds (new test tasks)
Every set-up: 1,200 training tasks, 300 test tasks (100 per blockage level 20/30/40%), 8 dice per test task.
Already built tasks and finished steps are skipped, so the run can be restarted after a stop.

  python experiments/run_exp20_big.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp20_rl_multi.py tasks --set train --first 9000000 --n 400
python experiments/exp20_rl_multi.py tasks --set test --n 100
python experiments/exp20_rl_multi.py train --seed 0 --iters 300
python experiments/exp20_rl_multi.py test --seed 0
python experiments/exp20_rl_multi.py summary
python experiments/run_exp20_big.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp20_rl_multi.py`**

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

**`run_exp20_big.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/rl_multi/` (27 files): `big_run.log`, `critic_seed0.pkl`, `critic_seed1.pkl`, `critic_seed2.pkl`, `critic_seed3.pkl`, `critic_seed4.pkl`, `experience.pkl`, `k3_s40/` (8 files), `k4_s30/` (8 files), `rl_multi.png`, `summary.csv`, `summary.txt`, `test_results.jsonl`
