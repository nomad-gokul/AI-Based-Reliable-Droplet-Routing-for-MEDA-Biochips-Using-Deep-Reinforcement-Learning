# Experiment 42: The learned plan critic on track ML with paired CIs

[<- Experiment 41](exp41.md) · [All experiments](README.md) · [Experiment 43 ->](exp43.md)

| | |
|---|---|
| **In one line** | The learned plan critic on track ML with paired CIs |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp42_critic_ml.py`](../../experiments/exp42_critic_ml.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/rl_multi`](../../results/rl_multi), [`results/critic_ml/SUMMARY.md`](../../results/critic_ml/SUMMARY.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (5): the learned plan critic on track ML with paired CIs (Experiment 42); what the published claims look like on the benchmark

Experiment 42 (stored Exp 20 test results, 600 ML tasks x 8 dice, 1.5 T, Exp 20 executor; paired bootstrap over
tasks, stratified by setting)
- Learned plan critic vs the joint plan of Exp 13: +3.8 [+2.5, +5.1] (seed 0), +3.5 [+2.2, +4.9] (seed 1),
  +3.8 [+2.4, +5.2] (seed 2) points of tasks with every droplet on time; simulation pick with 40 runs per plan +4.2
  [+3.1, +5.6]; best plan for the dice (an upper bound) +7.1. Decision time 0.1 ms for the critic against 1.4 s for
  40 simulations per plan.
- With Exp 38 this gives a consistent picture: learning does not pay for step-level control of one droplet (the
  rebuilt DRL policy, with or without a time reward, and the PPO agents of Exp 7 stay below the planners), and it
  does pay for choosing among joint plans of several droplets, where it matches 40 simulations per plan at a
  10,000th of the cost.

Published claims on the benchmark (from Exps 34 and 38, no new runs)
- Elfar et al. report that their DRL router delivers more droplets than a shortest-path baseline: reproduced on their
  own chips (96.7 % against 85.7 % for A*), but at the 1.5 T deadline it meets 13.3 % against 18.0 % for A* and
  37.0 % for health-aware A*.
- Shiro et al. report faster routes than shape-agnostic routing: reproduced (time relative to health-aware A* 1.11
  against 1.22 for A* = Keszocze on V-soft), and Shiro 2022 is second on chips with walls.
- Each paper's claim holds on its own metric; the benchmark's fixed deadline, health model and 2:1 shapes change the
  ranking. This is the case for a shared benchmark in one paragraph.

Files: `experiments/exp42_critic_ml.py`, `results/critic_ml/SUMMARY.md`.

## Protocol as documented in the script

`experiments/exp42_critic_ml.py`:

```text
Experiment 42: the learned plan critic (Experiment 20) on track ML, with paired confidence intervals.

Reads the stored Exp 20 test results (results/rl_multi/{k4_s30,k3_s40}/test_results.jsonl: for each of
the 600 frozen ML tasks, the share of 8 test dice on which every droplet is on time with a 1.5 T budget,
Exp 20's executor) and compares each critic seed, and the simulation picks, with the joint plan of
Experiment 13 on the same tasks and dice: per setting and pooled with equal weight per setting, with a
95 % paired bootstrap over tasks (stratified by setting). This puts the critic on the leaderboard in the
benchmark's statistics; it is scored at 1.5 T as in Exp 20, not at the v1.0 multi-droplet 2 T.

    python experiments/exp42_critic_ml.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp42_critic_ml.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp42_critic_ml.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/rl_multi` (27 files): `big_run.log`, `critic_seed0.pkl`, `critic_seed1.pkl`, `critic_seed2.pkl`, `critic_seed3.pkl`, `critic_seed4.pkl`, `experience.pkl`, `k3_s40/` (8 files), `k4_s30/` (8 files), `rl_multi.png`, `summary.csv`, `summary.txt`, `test_results.jsonl`
