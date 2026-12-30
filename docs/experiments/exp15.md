# Experiment 15: A health-aware learned router by imitation

[<- Experiment 14](exp14.md) · [All experiments](README.md) · [Experiment 16 ->](exp16.md)

| | |
|---|---|
| **Question** | Can a learned agent that sees the health map clearly beat the same agent without it, and then beat health-aware A*? |
| **Result** | Imitation (BC + DAgger) + cautious fine-tuning: 0.740 with health vs 0.662 without (+8 pts). Does not beat health-aware A* (0.788); the exact optimum is only 0.796. Plain PPO stays at 0.65-0.69 whatever is changed. |
| **Type** | Positive and negative results |
| **When** | 1 Dec 2026 (phase: Learning) |
| **Scripts** | [`experiments/exp15_imitation_agent.py`](../../experiments/exp15_imitation_agent.py) |
| **Library code** | [`medaroute/rl.py`](../../medaroute/rl.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/exp15/`](../../results/exp15/) |

## Notes added when the research was frozen (30 Dec 2026)

- First called "Experiment 7" on a separate branch; renumbered to 15 when the branches were merged (PR #13). Results moved from `results/exp7/` to `results/exp15/`.

## Set-up, results and findings

Goal from the supervisor meeting: make the PPO agent that sees the health map clearly better than the one
that doesn't, and then better than health-aware A\*. Same task and the same 500 unseen test chips as
Experiment 4 (12×12, 50% degradable, pre-aged, deadline 1.5× the shortest path). Every variant changes one
thing; 500k PPO steps, one seed unless noted. Script: [`experiments/exp15_imitation_agent.py`](../../experiments/exp15_imitation_agent.py),
building blocks in [`medaroute/rl.py`](../../medaroute/rl.py).

**How much better than health-aware A\* can any router be?** With one droplet, a move from a position succeeds
with the same probability whatever its direction, so the router with the highest chance of arriving before the
deadline can be computed exactly by dynamic programming over (position, steps left) (`deadline_optimal` in
[`medaroute/routers.py`](../../medaroute/routers.py)). On the test chips it succeeds with probability
**0.796**, against **0.788** for health-aware A\*.
**Health-aware A\* is already within 1 point of the best possible router on this task**, so no learned agent
can beat it by a meaningful margin here; the realistic target is to match it.

| Method | Sees health | Test success (500 chips) |
|---|:---:|:---:|
| A\* |  | 0.644 |
| Health-aware A\* | ✓ | **0.788** |
| Best possible router (deadline-optimal upper bound) | ✓ | 0.796 |
| **Plain PPO** (trained from scratch) |  |  |
| Experiment 4 recipe (`base`, 3× training step limit) | ✓ | 0.670 |
| Experiment 4 recipe without the health map (`base-nohealth`) |  | 0.676 |
| + health penalty in the reward (`penalty`) | ✓ | 0.680 |
| 1.5× training deadline, as at test time (`slack`) | ✓ | 0.674 |
| 1.5× deadline + time-left channel (`time`) | ✓ | 0.690 |
| … + move-success channel (`prob`) | ✓ | 0.654 |
| … + health-based reward shaping (`shaping`) | ✓ | 0.676 |
| … + curriculum from fresh to worn chips (`curriculum`) | ✓ | 0.684 |
| **Imitation of health-aware A\*** (behaviour cloning + DAgger), then PPO |  |  |
| Imitation only, no PPO | ✓ | 0.746 ± 0.000 (2 seeds) |
| Imitation only, no PPO, without the health map (imitates plain A\*) |  | 0.662 ± 0.004 (2 seeds) |
| Imitation + PPO at the normal learning rate (`bc`) | ✓ | 0.692 |
| … with the cost-map channel too (`cost-bc`) | ✓ | 0.704 |
| … without the health map (`bc-nohealth`) |  | 0.680 |
| **Imitation + cautious fine-tuning, best checkpoint on validation chips (`bc-ft`)** | ✓ | **0.740 ± 0.002 (2 seeds)** |
| … without the health map (`bc-ft-nohealth`) |  | 0.662 ± 0.004 (2 seeds) |

<p align="center">
  <img src="../../results/exp15/exp15_degraded.png" width="90%" alt="Experiment 15: test success of every variant">
</p>

- **Plain PPO stays at 0.65–0.69 whatever we change.** The reward terms, the 1.5× training deadline, the extra
  input channels and the curriculum each move it by at most about 3 points, close to the ±2-point noise of
  500 test chips and of a single seed.
  Seeing the health map still doesn't help plain PPO (0.670 with it vs 0.676 without).
- **Imitating health-aware A\* is what makes the health map pay off.** Behaviour cloning alone reached 95% agreement
  with the expert but only 0.66 success, because it never saw the states that follow its own mistakes. With DAgger
  (the agent drives, health-aware A\* labels the states it reaches) the agent that sees the health map scores
  **0.740** vs **0.662** without it: **+8 points, the first clear gain from the health
  map**, and within 5 points of health-aware A\*.
- **PPO fine-tuning at the normal learning rate undoes most of that gain** (0.746 → 0.692); PPO drifts back to its own
  plateau. Cautious fine-tuning (10× lower learning rate, no entropy bonus, keep the best checkpoint on 200
  separate validation chips) keeps the imitation policy but doesn't improve on it. As health-aware A\* is
  already near-optimal, there is little left for PPO to find on this task.
- The cost-map channel didn't help on top of imitation (0.726 vs 0.746 imitation only).

**Health vs no health at each blockage level** (soft blockage with worn good electrodes, 12×12, agents trained on
0–90% blockage, 100 test chips per level, so each value is ±5 points):

| Blocked | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 80% | 90% | mean |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| A\* | 0.57 | 0.36 | 0.26 | 0.19 | 0.05 | 0.10 | 0.04 | 0.00 | 0.00 | 0.174 |
| Health-aware A\* | 0.69 | 0.46 | 0.37 | 0.24 | 0.11 | 0.13 | 0.05 | 0.01 | 0.00 | 0.229 |
| Best possible (upper bound) | 0.69 | 0.52 | 0.35 | 0.27 | 0.14 | 0.09 | 0.04 | 0.01 | 0.00 | 0.236 |
| Imitation + fine-tuning, with health map | 0.61 | 0.38 | 0.23 | 0.22 | 0.09 | 0.07 | 0.04 | 0.01 | 0.00 | 0.183 |
| Imitation + fine-tuning, without health map | 0.62 | 0.38 | 0.27 | 0.19 | 0.06 | 0.09 | 0.03 | 0.00 | 0.00 | 0.182 |

<p align="center"><img src="../../results/exp15/exp15_blockage.png" width="60%" alt="Health vs no-health agents vs blockage"></p>

- On blockage chips the two learned agents are level (0.183 vs 0.182 averaged over the levels)
  and both sit close to plain A\*. Here the agent without the health map still sees which electrodes are
  blocked, which is most of what matters, and one network has to cover 0–90% blockage. The upper bound again
  stays within a few points of health-aware A\* at every level.

## Protocol as documented in the script

`experiments/exp15_imitation_agent.py`:

```text
Experiment 15 - A health-aware learned router by imitation (behaviour cloning + DAgger) and cautious PPO fine-tuning.

Each run trains one PPO agent (one variant, one seed) and tests it on a fixed set of unseen
chips. Variants switch on the planned improvements one at a time, so their effect can be
measured (see VARIANTS below):

  slack 1.5      train with the same 1.5x deadline used at test time (Experiment 4 used 3x)
  "time"         observation channel: fraction of the step budget left
  "prob"         observation channel: move-success probability at every position
  "cost"         observation channel: health-aware A*'s cost-to-go map
  penalty        reward term: -penalty * (1 - move-success probability) every step
  shaping        potential-based reward shaping with health-aware cost-to-go
  bc             warm start by imitating health-aware A* (plain A* for no-health agents):
                 behaviour cloning, then DAgger rounds
  curriculum     start on easy chips, reach the target difficulty halfway through training
  select         keep the checkpoint that scores best on separate validation chips (scored
                 before training, every 50k steps and at the end); used with a lower learning
                 rate and no entropy bonus to fine-tune an imitation policy (bc-ft)

Settings (--setting):
  degraded : Experiment 4's task. 12x12 chips, 50% degradable, pre-aged; the same 500 test chips
  blockage : Experiment 6's soft, worn 12x12 chip; trained on 0-90% blockage, tested at 10...90%
             (200 chips per level, the same chips as exp6), so health vs no-health can be
             compared at each blockage level

Every test also runs A* and health-aware A* on the same chips, and computes the deadline-optimal
upper bound (an exact dynamic programme: the best success probability any router can reach).

  python experiments/exp15_imitation_agent.py --variant base --timesteps 20000 --eval_episodes 50  # smoke test
  python experiments/exp15_imitation_agent.py --variant prob --seed 0                               # one run
  python experiments/exp15_imitation_agent.py --report                                              # tables and figures

Outputs: results/exp15/runs/<setting>_<variant>_s<seed>.json (+ model .zip and training log,
not committed), and with --report results/exp15/exp15_<setting>.csv and figures.
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp15_imitation_agent.py --variant bc-ft   # 15: trains and tests the main imitation agent (imitation + cautious PPO fine-tuning) (~50 min)
python experiments/exp15_imitation_agent.py --setting blockage --variant bc-ft --eval_episodes 100   # 15: same agent on blockage chips, tested at 10–90% (~55 min)
python experiments/exp15_imitation_agent.py --report   # 15: collects all runs into a table and figures (seconds)
python experiments/exp15_imitation_agent.py --variant base --timesteps 20000 --eval_episodes 50  # smoke test
python experiments/exp15_imitation_agent.py --variant prob --seed 0                               # one run
python experiments/exp15_imitation_agent.py --report                                              # tables and figures
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp15_imitation_agent.py`**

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

## Result files in the repository

- `results/exp15/` (25 files): `baselines_blockage_100.json`, `baselines_degraded_default.json`, `exp15_blockage.csv`, `exp15_blockage.png`, `exp15_blockage_learning.png`, `exp15_degraded.csv`, `exp15_degraded.png`, `exp15_degraded_learning.png`, `runs/` (17 files)
