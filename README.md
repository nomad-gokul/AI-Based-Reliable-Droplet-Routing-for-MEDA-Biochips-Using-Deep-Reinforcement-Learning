<div align="center">

# AI-Based Reliable Droplet Routing for MEDA Biochips

**Moving droplets across a lab-on-a-chip whose electrodes wear out with use,
using health-aware path planning and deep reinforcement learning.**

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](requirements.txt)
[![Gymnasium](https://img.shields.io/badge/env-Gymnasium-0081a5)](medaroute/env.py)
[![Stable-Baselines3](https://img.shields.io/badge/RL-Stable--Baselines3%20PPO-orange)](experiments/exp4_ppo.py)
[![Tests](https://img.shields.io/badge/tests-145%20passing-brightgreen)](tests/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

B.Tech Project · Department of Computer Science and Engineering ·
Netaji Subhas University of Technology (NSUT) · Supervisor: Dr. Ankur Gupta

</div>

---

> [!NOTE]
> **Full documentation** of every experiment (1-265), every finding (including negative results), the simulator,
> the routers, the benchmark and how to reproduce each result is in [`docs/`](docs/README.md). Start with the
> [documentation index](docs/README.md), the [findings](docs/findings.md) and the
> [experiment index](docs/experiments/README.md).

## Key results at a glance

> [!IMPORTANT]
> **Where deep RL beats our planners (Experiments 19 and 20, December 2026).** For one droplet, the exact best
> possible router beats health-aware A\* by at most 4 tasks in 300, so no learned router can win there
> (Experiment 7b). Measuring this room everywhere (Experiment 19) showed the one place with real room: **choosing
> the joint plan for several droplets**. A learned plan critic, a neural network trained on 265,000 simulated runs
> to predict which candidate joint plan gets every droplet there on time, beats our best planner (Experiment 13) on
> its own 300 three-droplet tasks, with all 3 training seeds:
>
> | 3 droplets, 30×30 chip, 100 tasks × 8 dice per level | Joint plan (Exp 13) | Simulation pick, 40 runs per plan | **Learned plan critic** |
> |---|:---:|:---:|:---:|
> | All droplets on time, 30% blocked | 53.9% | 62.3% | **62.5%** (+8.6 pts) |
> | All droplets on time, all levels | 54.0% | 58.3% | **58.5%** (+4.5 pts, 95% CI +3.0 to +6.2) |
> | Decision time per task | – | 388 ms | **0.1 ms** |
>
> The critic matches a planner that simulates every candidate plan 40 times, about 4,000× faster at decision time.
> Plain end-to-end PPO did **not** beat the planner (reported as a negative result).

> [!IMPORTANT]
> **Against published MEDA routers (Experiments 10–14).** With a realistic droplet (same volume while it changes shape,
> speed that depends on its shape) our health- and velocity-aware reshaping router beats two published routers, the exact
> MEDA router of Keszocze et al. (ASP-DAC 2017) and the shape-dependent-speed router of Shiro et al. (IEEE Access 2022),
> reimplemented on the same chips and tasks, at every blockage level:
>
> | 30×30 chip, mean of 3 task sets of 300 | Keszocze 2017 | Shiro 2022 | **New** |
> |---|:---:|:---:|:---:|
> | Deadline met, 40% blocked | 46 | 79 | **125** |
> | Delivered at all, 90% blocked | 12 | 17 | **162** |
> | Share of 1,000 back-to-back tasks met on a wearing chip (10 chips) | – | 38% | **49%** |
> | 3 droplets at once, 20% blocked, deadline met (of 200), joint planning | – | 83 | **162** |
>
> Planning several droplets jointly (Experiment 13) adds 41–65% more on-time tasks with 3 droplets at 10–30% blocked.
> The ranking holds under Elfar et al.'s published degradation model, where the margins grow (e.g. 140 vs 61 on-time tasks at 30% blocked),
> and on published in-vitro, protein and PCR bioassays (Experiment 14). A paper draft is in [`paper/draft.md`](paper/draft.md).
> An extra wear-anticipating cost did **not** improve chip lifetime (Experiment 11, reported as a negative result).

> [!IMPORTANT]
> **New finding (November 2026): health-aware droplet reshaping.** A MEDA droplet can change
> shape (3×3 → 2×4 or 4×2 and back) to slip between blocked electrodes. Adding the droplet's
> shape to the health-aware planner (it picks the shape *and* the route by expected routing time)
> gives the largest gain in this project. Averaged over 3 independent sets of 300 tasks on a 30×30 chip:
>
> | | Health-aware A\* (3×3 only) | **Health-aware reshaping A\*** | Gain |
> |---|:---:|:---:|:---:|
> | Deadline met, 50% blocked | 90 | **137** | **+52%** |
> | Delivered at all, 90% blocked | 87 | **220** | **2.5×** |
> | Deadline met, 10% blocked electrodes as walls | 71 | **258** | **3.6×** |
>
> Reshaping *without* health-awareness gives no gain at all when the droplet may sit on blocked
> electrodes: the gain comes from combining the two. We found no earlier work that does this
> (see [Experiment 9](#experiment-9-health-aware-droplet-reshaping)).

<p align="center">
  <img src="results/reshaping/reshaping_summary_soft.png" width="100%" alt="Successful tasks with and without health-aware reshaping">
</p>

> [!NOTE]
> **Health-aware PPO now clearly beats both PPO agents.** Showing the agent a window centred on the droplet with
> the health-aware cost-to-go map, and warm-starting it from health-aware A\*, makes the learned router
> beat PPO without health and PPO with the plain health map at **every** blockage level, over 3 seeds
> each (its worst seed beats both baselines' best seed): e.g. 187 vs 148 / 151 tasks at 40% blocked.
> It comes close to health-aware A\* (194 at 40% blocked). An exact calculation shows why it cannot do much better: on a fixed
> chip, the best possible single-droplet router beats health-aware A\* by at most 4 tasks in 300
> ([Experiment 7](#experiment-7-a-health-aware-ppo-that-beats-both-ppo-agents)).

> [!IMPORTANT]
> **Reading electrode health pays off, and it matters more the more worn the chip is.**
>
> | | Plain A\* | Health-aware A\* | Gain |
> |---|:---:|:---:|:---:|
> | Success on a heavily worn chip (70% degradable electrodes) | 22.8% | **49.2%** | **2.2× more tasks completed** |
> | Tasks before the first failure on a fresh chip | 241 | **397** | **~65% longer chip life** |
> | Share of 3,000 back-to-back tasks completed | 47% | **72%** | **+25 points** |
>
> Even the health-aware router keeps declining as the chip wears out: it reacts to the
> current health but can't anticipate the wear its own routes cause. That gap is what the
> deep reinforcement learning router is meant to close.

> [!NOTE]
> **The health-aware learned router now clearly beats the one without health.** An agent that imitates
> health-aware A\* (behaviour cloning + DAgger) and sees the health map completes **74%** of 500 unseen test tasks,
> against **66%** for the same agent without the health map and **64%** for plain A\*; plain PPO stays at 65–69%
> however it is trained. It does not beat health-aware A\* (**79%**), and no router can by much: the exact
> deadline-optimal router reaches only **79.6%**, so health-aware A\* is already near-optimal on this task
> (see [Experiment 15](#experiment-15-a-health-aware-learned-router-by-imitation)).

> [!NOTE]
> **New focus: performance vs blockage percentage.** Following our supervisor's feedback
> (see [below](#supervisor-feedback-and-new-direction)), the project now measures every router
> as 10% to 90% of the electrodes are blocked. Health-aware A\* stays ahead at every level:
> at 40% blocked it meets the deadline on **62%** of tasks vs **31%** for plain A\*, and at
> 80% blocked it still delivers **82%** of droplets (no deadline) vs **29%**.

<p align="center">
  <img src="results/blockage_sweep/blockage_success_soft_30.png" width="49%" alt="Success rate vs blockage percentage">
  <img src="results/blockage_sweep/blockage_success_nodeadline_soft_30.png" width="49%" alt="Success rate vs blockage percentage, no deadline">
</p>

<p align="center">
  <img src="results/exp2_success.png" width="49%" alt="Success rate vs degradation level">
  <img src="results/exp3_lifetime.png" width="49%" alt="Chip lifetime">
</p>

---

## Contents

1. [Supervisor feedback and new direction](#supervisor-feedback-and-new-direction)
2. [The problem](#the-problem)
3. [Our approach](#our-approach)
4. [Repository layout](#repository-layout)
5. [Getting started](#getting-started)
6. [Results in detail](#results-in-detail) (new: [7](#experiment-7-a-health-aware-ppo-that-beats-both-ppo-agents), [8](#experiment-8-first-step-towards-multi-droplet-routing), [9](#experiment-9-health-aware-droplet-reshaping), [10](#experiment-10-comparison-with-published-meda-routers-with-a-realistic-droplet), [11](#experiment-11-chip-lifetime-with-reshaping-and-wear-anticipation-a-negative-result), [12](#experiment-12-several-shape-changing-droplets-at-once), [13](#experiment-13-joint-planning-of-several-droplets), [14](#experiment-14-published-degradation-model-and-published-bioassays), [15](#experiment-15-a-health-aware-learned-router-by-imitation), [16](#experiment-16-chip-lifetime-benchmark-and-wear-aware-a))
7. [Simulator details](#simulator-details)
8. [Next steps](#next-steps)
9. [Authors](#authors)
10. [References and license](#references-and-license)

---

## Supervisor feedback and new direction

After reviewing Experiments 1 to 4, Dr. Ankur Gupta raised three questions (September 2026).
This section records each question, our answer, and how it changes the project.

### 1. How is "health" defined?

*Question:* is chip health the average of every electrode's health, or the number of good
electrodes divided by all electrodes (good vs blocked)?

*Answer:* in Experiments 1 to 4, health is a **continuous value per electrode** between 0 and 1,
not a good/blocked label.

- Every electrode starts at health 1.0. A fraction of electrodes is *degradable*: each gets a decay
  factor in [0.6, 1.0], and every 50 actuations its health is multiplied by that factor
  ([`medaroute/env.py`](medaroute/env.py), `_wear`). The other electrodes never degrade.
- A move succeeds with probability = **mean health of the 3×3 electrodes under the droplet**.
- The only chip-level number reported so far (Experiment 3) is the **mean health of all electrodes**.
- The "10% / 30% / 50% / 70%" levels in Experiment 2 are the **fraction of degradable electrodes**,
  not a blockage or health percentage.

*Change:* we now also use the supervisor's definition. An electrode is either **good** (health 1)
or **blocked** (health 0), and **chip health = good electrodes ÷ all electrodes = 1 − blockage**.
With binary electrodes, the mean health and the good-electrode fraction are the same number.

### 2. Focus on blockage percentage

*Request:* show how health-aware A\* performs as the blockage goes 10%, 20%, 30%, … 90%.

*Change:* the new [Experiment 6](#experiment-6-routing-vs-blockage-percentage) does exactly this
for plain A\*, health-aware A\* and a PPO agent. **Blockage percentage is now the main axis of the project.**
Health-aware A\* beats plain A\* at every blockage level, and PPO currently performs about like plain A\*.

### 3. Why is mean chip health similar for A\* and health-aware A\* in the lifetime experiment?

*Answer:* the router is working; the metric hides it (see
[Experiment 3b](#experiment-3b-why-mean-health-hides-the-lifetime-gain)). Health-aware A\* does
*less* total work and ends with *fewer* dead electrodes, but it spreads its wear over ~40% more
electrodes. Wear is multiplicative and stops at zero: once A\* has worn out an electrode on its
fixed straight corridors, using it again cannot lower the average further. Health-aware A\* instead
wears many electrodes a little, so the chip-wide average comes out slightly lower (0.755 vs 0.79)
even though the chip lasts ~65% longer. The average is further diluted by the electrodes that never
degrade and the ones no route uses.

*Change:* lifetime is now reported with metrics that reflect usability: **number of dead electrodes**,
**mean health of the electrodes routes actually use**, and **success rate over time**.

### Where the project goes from here

1. Blockage percentage (10–90%) is the headline benchmark for every router.
2. Lifetime results use dead-electrode count and used-electrode health instead of chip-wide mean health.
3. **Make the health-aware PPO agent beat the PPO agent without health, and then health-aware A\*.**
   Done for the first part in [Experiment 15](#experiment-15-a-health-aware-learned-router-by-imitation): with an imitation
   warm start the agent that sees the health map is 8 points better than the one that doesn't (2 seeds each). The second part is
   not achievable on single-droplet deadline routing, where health-aware A\* is within 1 point of the best
   possible router; see [Next steps](#next-steps) for where a learned router can still win.

---

## The problem

**Microfluidic biochips** (labs-on-a-chip) run lab procedures such as diluting,
mixing and detecting, on a device the size of a coin. A **MEDA** (Micro-Electrode-Dot-Array)
biochip does this by moving tiny droplets across a grid of thousands of microelectrodes:
switching on the electrodes next to a droplet pulls it one step in that direction.

The catch is that **microelectrodes degrade the more they are used** (charge trapping).
A worn electrode may fail to move the droplet, so the move has to be retried. That wastes
time, and a bioassay has deadlines. A router that always takes the shortest path keeps
driving droplets over the same electrodes and wears out whole corridors of the chip.

**Goal:** route droplets so that tasks finish on time *and* the chip stays usable for as long as possible.

## Our approach

```mermaid
flowchart LR
    A["1. MEDA simulator<br/>Gymnasium env with<br/>use-dependent wear"] --> B["2. Classical baselines<br/>A* and health-aware A*"]
    B --> C["3. DRL router<br/>PPO + small CNN,<br/>with / without health map"]
    C --> D["4. Curriculum learning<br/>chip size and<br/>degradation level"]
```

| Router | What it optimises | Knows electrode health? |
|---|---|:---:|
| **A\*** | Fewest moves (every move costs 1) | ✗ |
| **Health-aware A\*** | Expected routing time: leaving a cell costs `1/p`, where `p` is the move-success probability, i.e. the expected number of actuation cycles | ✓ |
| **PPO (no health map)** | Learned policy; sees droplet, goal and blocked cells (Liang et al. style) | ✗ |
| **PPO (health map)** | Learned policy; also sees the electrode health map (Elfar et al. style) | ✓ |

A task **succeeds** if the droplet reaches its goal within a deadline of **1.5 × its shortest-path length**.

---

## Repository layout

```
.
├── medaroute/
│   ├── env.py                      MEDA chip simulator (Gymnasium environment)
│   ├── routers.py                  A*, health-aware A*, wear-aware A*, the deadline-optimal upper bound,
│   │                               and an executor that runs a plan on the chip
│   ├── blockage.py                 blocked-electrode chip (soft / hard / worn), cost-to-go map and
│   │                               PPO observation options
│   ├── shapes.py                   volume-preserving reshaping, shape-dependent speed, planners and executor
│   ├── multi.py                    several droplets: sequential and joint (CBS) planning, dependency-graph execution
│   ├── rl.py                       imitation-agent building blocks: task wrapper, extra input channels,
│   │                               reward shaping, curriculum, behaviour cloning + DAgger
│   ├── lifetime.py                 chip-lifetime benchmark: many tasks on one wearing chip
│   └── rl_multi.py                 learned controller for several droplets: plan critic, PPO executor
├── medabench/                      routing benchmark: router interface and registry, frozen tracks, scorer
│   ├── api.py                      Router base class, ChipView (what a router sees), Actuator (fair executor)
│   ├── routers.py                  the built-in routers registered for the benchmark
│   ├── multi.py                    multi-droplet executor (MultiActuator) and multi-droplet routers
│   ├── bioassay.py                 bioassay tracks: UCR MFSimStatic assays run on a wearing chip
│   ├── learned.py                  Elfar et al. 2023 and Liang et al. 2021 rebuilt as learned routers
│   ├── models/                     their trained weights (experiments/train_rl_baselines.py)
│   ├── tracks.py                   blockage, lifetime, multi-droplet and bioassay tracks, from fixed seeds
│   ├── score.py                    score a router on a track; build docs/benchmark_results.md
│   └── tasks/                      fingerprints of every frozen task
├── experiments/
│   ├── exp1_visualize.py           1: both routers' paths on one worn chip
│   ├── exp2_degradation_levels.py  2: success rate / routing time vs degradation level
│   ├── exp3_lifetime.py            3: success rate as one chip wears out over 3,000 tasks
│   ├── exp3_wear_analysis.py       3b: how each router wears the chip (dead electrodes, used electrodes)
│   ├── exp4_ppo.py                 4: PPO agents with vs without the health map
│   ├── exp6_blockage_sweep.py      6: A*, health-aware A* and PPO vs blockage 10–90%
│   ├── exp7_health_ppo.py          7: PPO variants (cost map, shaping, droplet view, warm start) vs blockage
│   ├── exp7b_optimal_bound.py      7b: exact best-possible single-droplet router (upper bound)
│   ├── exp8_multi_droplet.py       8: 2–3 droplets routed at once, kept apart
│   ├── exp9_reshaping.py           9: health-aware droplet reshaping (3x3 / 2x4 / 4x2)
│   ├── exp9_summary.py             9: combines the 3 task sets into one chart
│   ├── exp10_published_baselines.py  10: new router vs Keszocze 2017 and Shiro 2022, realistic droplet
│   ├── exp11_lifetime_wear.py      11: chip lifetime with reshaping, wear-anticipating routing
│   ├── exp12_multi_reshaping.py    12: 2–3 shape-changing droplets at once
│   ├── exp13_joint_multi.py        13: joint planning of several droplets (conflict-based search)
│   ├── exp14_bioassays.py          14: published bioassays (in-vitro, protein, PCR) on a degrading chip
│   ├── exp15_imitation_agent.py    15: health-aware learned router by imitation + cautious PPO fine-tuning
│   ├── exp16_lifetime_benchmark.py 16: chip-lifetime benchmark: wear-aware A*, the fixed sites, learned agents
│   ├── exp19_rl_headroom.py        19: how much room any learned router has over our planners (upper bounds)
│   ├── exp20_rl_multi.py           20: learned plan critic and PPO controller for 3 droplets
│   └── train_rl_baselines.py       retrains the benchmark's learned routers (Elfar 2023, Liang 2021)
├── paper/draft.md                  short paper draft of Experiments 7–14
├── results/                        figures and CSV files produced by the experiments
├── tests/                          pytest checks for the chip, its dynamics and the routers
├── run_experiments.ipynb           Google Colab notebook that runs everything
├── report/BTP_report_Final.pdf     mid-semester project report
├── CONTRIBUTORS.md
└── LICENSE
```

---

## Getting started

### Install

```bash
git clone https://github.com/nomad-gokul/AI-Based-Reliable-Droplet-Routing-for-MEDA-Biochips-Using-Deep-Reinforcement-Learning.git
cd AI-Based-Reliable-Droplet-Routing-for-MEDA-Biochips-Using-Deep-Reinforcement-Learning
pip install -r requirements.txt
```

### Check that everything works

```bash
python -m pytest        # a few seconds
```

### Reproduce the results

| Command | What it does | Time (4-core CPU) |
|---|---|---|
| `python experiments/exp1_visualize.py` | 1: draws both routers' paths on one worn chip | ~2 s |
| `python experiments/exp2_degradation_levels.py` | 2: 500 chips × 5 degradation levels | ~15 s |
| `python experiments/exp3_lifetime.py` | 3: 10 chips × 3,000 tasks each | ~1 min |
| `python experiments/exp3_wear_analysis.py` | 3b: re-runs Experiment 3 and measures wear per router | ~3 min |
| `python experiments/exp4_ppo.py --timesteps 300000` | 4: trains and evaluates both PPO agents | ~12 min |
| `python experiments/exp6_blockage_sweep.py --mode soft` | 6: A\* vs health-aware A\*, 10–90% blocked, 30×30 | ~3 min |
| `python experiments/exp6_blockage_sweep.py --mode soft --worn` | 6: same, with the good electrodes also partly worn | ~3 min |
| `python experiments/exp6_blockage_sweep.py --mode hard --worn` | 6: blocked electrodes are walls the droplet cannot cross | ~2 min |
| `python experiments/exp6_blockage_sweep.py --size 12 --ppo --ppo_steps 500000` | 6: adds a PPO agent (12×12 chip) | ~20 min |
| `python experiments/exp7_health_ppo.py train --variant ego_bc --seed 0` | 7: trains one PPO variant (see the file for all variants) | ~25–60 min |
| `python experiments/exp7_health_ppo.py eval --runs nohealth:0 health:0 ego_bc:0` | 7: tests trained agents on Experiment 6's 300 tasks per level | ~5 min per agent |
| `python experiments/exp7b_optimal_bound.py` | 7b: exact best-possible router on the same tasks | ~30 s |
| `python experiments/exp8_multi_droplet.py` | 8: 2 and 3 droplets at once, 20×20 chip | ~5 min |
| `python experiments/exp9_reshaping.py --mode soft` | 9: health-aware reshaping, 10–90% blocked (add `--seed_offset 1` for new tasks) | ~3 min |
| `python experiments/exp9_reshaping.py --mode hard --levels 0.02 0.04 0.06 0.08 0.1 0.12 0.15 0.2` | 9: same with blocked electrodes as walls | ~3 min |
| `python experiments/exp10_published_baselines.py --mode soft --seed_offset 0` (then `--mode hard`, offsets 1 and 2, and `--summary`) | 10: new router vs published routers | ~3 min per run |
| `python experiments/exp11_lifetime_wear.py --chips 2 3 4 5 6 7 8 9 10 11 --tasks 1000 --lam 2` (then `--summary`) | 11: chip lifetime with reshaping | ~3 min per chip |
| `python experiments/exp12_multi_reshaping.py` (then `--summary`) | 12: 2–3 shape-changing droplets | ~40 min |
| `python experiments/exp13_joint_multi.py --droplets 3 --levels 0.3 --tag k3_3` (one window per level, then `--summary`) | 13: joint planning of several droplets | ~1.5 h in 10 windows |
| `python experiments/exp14_bioassays.py --assay invitro --chips 0` (also `protein`, `pcr --runs 150`; then `--summary`) | 14: published bioassays on a degrading chip | ~10–15 min per chip |
| `python experiments/exp10_published_baselines.py --model elfar ...` / `exp11_lifetime_wear.py --model elfar ...` | 14: Experiments 10 and 11 under Elfar et al.'s degradation model | as above |
| `python experiments/exp15_imitation_agent.py --variant bc-ft` | 15: trains and tests the main imitation agent (imitation + cautious PPO fine-tuning) | ~50 min |
| `python experiments/exp15_imitation_agent.py --setting blockage --variant bc-ft --eval_episodes 100` | 15: same agent on blockage chips, tested at 10–90% | ~55 min |
| `python experiments/exp15_imitation_agent.py --report` | 15: collects all runs into a table and figures | seconds |
| `python experiments/exp16_lifetime_benchmark.py --part routers` | 16: A\*, health-aware A\*, wear-aware A\* (10 chips × 3,000 tasks) | ~4 min |
| `python experiments/exp16_lifetime_benchmark.py --part sites` | 16: how much lifetime is lost at the fixed sites | ~4 min |
| `python experiments/exp16_lifetime_benchmark.py --part agents` | 16: Experiment 15's agents on a 12×12 lifetime benchmark (needs their models) | ~5 min |

There is no Experiment 5 in this repository (that number was used for an animated demo that was never committed).
Experiments 15 and 16 were first called "Experiment 7" and "Experiment 8" on a separate branch; they were renumbered
when the two branches were merged, and their results moved from `results/exp7/` and `results/exp8/` to
[`results/exp15/`](results/exp15/) and [`results/exp16/`](results/exp16/). Trained models are not committed: if you
trained Experiment 15 agents before the renumbering, move `results/exp7/runs/` to `results/exp15/runs/`.

Figures and CSV files are written to `results/`. Every script takes command-line options
(chip size, degradation fraction, number of chips, deadline slack, …); run it with `--help` to list them.

**No local Python?** Open [`run_experiments.ipynb`](run_experiments.ipynb) in Google Colab
and run the cells top to bottom (select a T4 GPU runtime for Experiment 4).

### Use the simulator in your own code

```python
from medaroute.env import MEDARoutingEnv
from medaroute.routers import ROUTERS, run_router

env = MEDARoutingEnv(30, 30, frac_degradable=0.5, pre_age_max=15)
obs, info = env.reset(seed=0)          # obs: 4 x 30 x 30 (droplet, goal, blocked, health)
result = run_router(env, ROUTERS["Health-aware A*"])
print(result)                          # success, steps taken, planned path length
```

### Benchmark your own router

The [`medabench`](medabench/) package compares any MEDA router with the ones in this repository on frozen
tasks, with one command. See [docs/benchmark.md](docs/benchmark.md) for the tracks and how to add a router,
and [docs/benchmark_results.md](docs/benchmark_results.md) for the current table.

```bash
python -m medabench.score --list
python -m medabench.score --router hv-reshaping --track blockage-soft
python -m medabench.score --table
```

---

## Results in detail

All numbers below come from running the scripts in this repository with their default
settings. The raw numbers are in the CSV files in [`results/`](results/).

### Experiment 1: the two baselines on one task

<p align="center"><img src="results/exp1_paths.png" width="520" alt="Paths of A* and health-aware A*"></p>

A 30×30 chip where half the electrodes can degrade (red = worn, green = healthy).
Both routers need **23 moves**, but A\* (dashed) goes straight through weak electrodes
while health-aware A\* (solid) curves around them. Expected routing time drops from
**~33 to ~29 cycles (about 12% faster)** without a longer path.

### Experiment 2: success rate vs degradation level

500 pre-aged 30×30 chips per level, one random task each; both routers solve identical copies of each chip.

| Degradable electrodes | A\* success | Health-aware A\* success | Gain | A\* time (cycles) | Health-aware A\* time (cycles) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 0%  | 1.000 | 1.000 | – | 14.6 | 14.6 |
| 10% | 0.994 | **1.000** | +0.6 pts | 15.4 | **14.8** |
| 30% | 0.918 | **0.970** | +5.2 pts | 17.5 | **16.3** |
| 50% | 0.634 | **0.848** | +21.4 pts | 19.2 | **18.6** |
| 70% | 0.228 | **0.492** | **+26.4 pts** | 18.2 | 19.8 |

<p align="center">
  <img src="results/exp2_success.png" width="49%" alt="Success rate vs degradation">
  <img src="results/exp2_steps.png" width="49%" alt="Routing time vs degradation">
</p>

- Both routers plan paths of almost the same length (14.2–14.6 moves), so the difference comes entirely from *where* the path goes.
- Plain A\* collapses as the chip degrades, from 91.8% success at 30% to 22.8% at 70%.
- At 70%, health-aware A\* looks slightly slower only because it also finishes the harder tasks that A\* fails.

### Experiment 3: chip lifetime

10 fresh 30×30 chips (50% degradable), each running 3,000 tasks between six fixed
reservoir/mixer sites, as a real bioassay would. Both routers get the same chips and task sequences.

| Router | Tasks before first failure | Overall success |
|---|:---:|:---:|
| A\* | 241 ± 43 | 0.47 ± 0.05 |
| **Health-aware A\*** | **397 ± 110** | **0.72 ± 0.04** |

<p align="center"><img src="results/exp3_lifetime.png" width="75%" alt="Rolling success rate over 3000 tasks"></p>
<p align="center"><img src="results/exp3_health.png" width="85%" alt="Electrode health after 3000 tasks"></p>

- A\* keeps using the same straight corridors between sites until they die; health-aware A\* spreads the wear over a larger area.
- Health-aware A\* still declines steadily: it reacts to current health but cannot plan for the wear its own routes will cause. **This is the main motivation for a learned (DRL) router.**
- "Tasks before first failure" varies a lot between chips (one unlucky failure ends the count), so overall success is the more stable metric.

### Experiment 3b: why mean health hides the lifetime gain

`exp3_wear_analysis.py` re-runs Experiment 3 with the same chips and task sequences and records
how each router wears the chip. Means over the 10 chips:

| | A\* | Health-aware A\* |
|---|:---:|:---:|
| Overall success | 0.47 | **0.72** |
| Tasks before first failure | 241 | **397** |
| Total actuations (droplet steps) | 60,475 | **57,019** |
| Electrodes used at least once | 472 | 659 |
| Mean health, all 900 electrodes | **0.79** | 0.755 |
| Dead electrodes (health < 0.1) | 144 | **127** |
| Mean health of the electrodes used | 0.60 | **0.67** |

<p align="center"><img src="results/exp3_wear_analysis/exp3_wear_analysis.png" width="95%" alt="Wear metrics per router"></p>

- Health-aware A\* has fewer dead electrodes on **all 10 chips**, and needs fewer actuations in total.
- It uses ~40% more electrodes, wearing each one a little instead of wearing out a few corridors completely.
  Because health is multiplicative and floors at zero, that lowers the chip-wide *average* even though
  the chip stays usable much longer.
- So chip-wide mean health is a poor lifetime metric. We now report dead electrodes, health of the used
  electrodes, and success over time.

### Experiment 4: first PPO agents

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
  <img src="results/exp4_learning_curve.png" width="49%" alt="PPO training curves">
  <img src="results/exp4_eval.png" width="49%" alt="Test success of all four methods">
</p>

- **Both agents learn to route:** training success climbs from ~0 to ~99–100% (left), and on unseen chips both beat plain A\*.
- **Neither beats health-aware A\* yet, and the health map hasn't helped so far.** The agent with the health channel
  learns more slowly (90% training success after ~160k steps vs ~100k), so it has less time left to refine its policy.
- The training step limit (3× shortest path) is looser than the test deadline (1.5×), and health affects the reward only
  indirectly through failed moves. These are the first things to change (see [Next steps](#next-steps)).
- With 500 test tasks the standard error is about ±2 percentage points and only one seed was trained, so the gaps
  between the PPO agents and A\* are not yet conclusive.

> Numbers are from a CPU run of `exp4_ppo.py --timesteps 300000`. RL training is not bit-for-bit reproducible across
> hardware, so a GPU run gives slightly different values (the report's Colab run got 0.690 and 0.650).

### Experiment 6: routing vs blockage percentage

Each electrode is independently **blocked** (health 0) with probability *b*, otherwise **good** (health 1),
so chip health = 1 − *b*. *b* is swept from 10% to 90%, with 300 random chips (one task each) per level;
every method gets the same chip and task. Success is measured two ways: within the bioassay deadline
(1.5× the shortest path), and with no real deadline (10× budget).

**Main setting** (30×30 chip, 3×3 droplet; the droplet may sit on blocked electrodes and a move succeeds
with probability = share of good electrodes under it, the same physics as the rest of the simulator):

| Blocked | A\* (deadline) | Health-aware A\* (deadline) | A\* (no deadline) | Health-aware A\* (no deadline) |
|:---:|:---:|:---:|:---:|:---:|
| 10% | 0.99 | **1.00** | 1.00 | 1.00 |
| 20% | 0.90 | **0.97** | 1.00 | 1.00 |
| 30% | 0.63 | **0.86** | 1.00 | 1.00 |
| 40% | 0.31 | **0.62** | 1.00 | 1.00 |
| 50% | 0.11 | **0.28** | 0.97 | **1.00** |
| 60% | 0.04 | **0.10** | 0.86 | **0.99** |
| 70% | 0.01 | **0.02** | 0.66 | **0.95** |
| 80% | 0.00 | 0.00 | 0.29 | **0.82** |
| 90% | 0.00 | 0.00 | 0.03 | **0.27** |

<p align="center">
  <img src="results/blockage_sweep/blockage_success_soft_30.png" width="49%" alt="Deadline success vs blockage">
  <img src="results/blockage_sweep/blockage_steps_soft_30.png" width="49%" alt="Routing time vs blockage">
</p>

Number of successful tasks out of the same 300 tasks per level, within the deadline (left) and eventually (right):

<p align="center"><img src="results/blockage_sweep/blockage_count_soft_30.png" width="100%" alt="Successful tasks per blockage level"></p>

**With PPO** (12×12 chip; one PPO agent trained for 500k steps on chips with random 0–90% blockage,
observing the blockage map). Deadline success:

| Blocked | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 80% | 90% |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| A\* | 0.96 | 0.91 | 0.66 | 0.52 | 0.31 | 0.15 | 0.06 | 0.03 | 0.02 |
| **Health-aware A\*** | **0.98** | **0.94** | **0.76** | **0.65** | **0.40** | **0.21** | **0.11** | **0.05** | **0.02** |
| PPO | 0.94 | 0.89 | 0.65 | 0.49 | 0.28 | 0.11 | 0.06 | 0.03 | 0.00 |

<p align="center"><img src="results/blockage_sweep/blockage_success_soft_12_ppo.png" width="60%" alt="A*, health-aware A* and PPO vs blockage"></p>

- **Health-aware A\* wins at every blockage level.** Its advantage is largest between 20% and 50% blocked
  when a deadline applies, and between 60% and 90% when it does not.
- **Health-aware A\* is also faster at every blockage level.** Routing time is compared on the same tasks:
  only tasks that every method solved count (the `n` under each point). Averaging each method over its own
  successes would be misleading, because health-aware A\* also completes long, hard tasks that A\* fails.
  On the same tasks it needs 6% fewer steps at 10% blocked, 17% at 40%, 27% at 70% and 21% at 80%, and it is
  the faster router on 45–78% of tasks, against 0–6% for A\* (the rest are ties).
- **PPO performs about like plain A\*** and stays below health-aware A\*, the same picture as Experiment 4.
- Two further chip models are in [`results/blockage_sweep/`](results/blockage_sweep/):
  `*_soft_30_worn` (blocked electrodes plus partly worn good ones: same ranking, larger gaps) and
  `*_hard_30_worn` (blocked electrodes are walls a 1×1 droplet cannot cross: health-aware A\* meets the
  deadline on 84% of tasks at 10% blocked vs 10% for A\*; above ~60% blocked most goals are cut off
  entirely, see the `reachable_tasks` column, so no router can succeed).
- With walls and no partial wear, A\* and health-aware A\* would plan identical routes: health-awareness
  pays off only when electrode health is graded, not purely good/blocked.


### Experiment 7: a health-aware PPO that beats both PPO agents

Same benchmark as Experiment 6 with PPO: 12×12 chip, 3×3 droplet, 300 tasks per blockage level (the
**same tasks** as Experiment 6, so A\* and health-aware A\* give identical numbers). Every agent is trained for
500k steps on chips with random 0–90% blockage. The two baselines are the agents of Experiments 4 and 6:
**PPO (no health)** sees only the droplet and the goal, **PPO (health map)** also sees the blockage map.

**What we tried** (one seed each, then the best over 3 seeds; [`exp7_health_ppo.py`](experiments/exp7_health_ppo.py)):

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

<p align="center"><img src="results/health_ppo/count_final.png" width="100%" alt="Successful tasks: PPO agents vs A*"></p>

- **Health-aware PPO beats both PPO baselines at every blockage level**, within the deadline and eventually.
  Its *worst* seed beats the *best* seed of both baselines at every level. Eventually-delivered tasks at 80% blocked: 223 vs 164 / 133.
- On the tasks every method solved, it is faster than both baselines at 40% and from 60% blocked upwards (e.g. 14.2 vs 15.8–16.0 steps at 60%),
  but 2–5% slower at 10–30% and 50% blocked when it is given a 10× budget, a setting it was not trained for ([`steps_final.png`](results/health_ppo/steps_final.png)).
- It stays below health-aware A\* (187 vs 194 at 40%, 57 vs 63 at 60%). Most of the gain comes from the droplet-centred view and the warm start;
  PPO fine-tuning on top of the imitation adds little (compare "Imitation only").

**Why no single-droplet router can beat health-aware A\* by much here** ([`exp7b_optimal_bound.py`](experiments/exp7b_optimal_bound.py)).
On a chip that does not change during the task, the router that *maximises the chance of meeting the deadline* can be computed
exactly by dynamic programming over (position, steps left). On the same tasks it beats health-aware A\* by at most 4 tasks in 300
(e.g. 125 vs 121 at 50% blocked, [`optimal_bound.csv`](results/health_ppo/optimal_bound.csv)). So health-aware A\* is
already near-optimal for one droplet on a fixed chip, and a learned router can only pay off where that planner stops being
optimal: chips that wear *during* routing, several droplets, or richer droplet actions such as reshaping (Experiment 9).

### Experiment 8: first step towards multi-droplet routing

2 or 3 droplets (3×3) move on a 20×20 chip at the same time and must never touch (centres at least 4 apart, otherwise they would merge).
A droplet whose next move would come too close waits; after 3 waits it re-plans around the other droplets. A task succeeds when every droplet
has arrived ([`exp8_multi_droplet.py`](experiments/exp8_multi_droplet.py), 200 tasks per level). **Priority** = droplets plan one after another (longest first)
and later ones pay extra for passing close to earlier routes.

| Droplets, blocked | A\* | Health-aware A\* | Health-aware A\* + priority |
|---|:---:|:---:|:---:|
| 2 droplets, 30%, deadline met | 78 | 101 | **114** |
| 2 droplets, 70%, all delivered | 101 | **183** | 182 |
| 3 droplets, 20%, deadline met | 62 | 67 | **91** |
| 3 droplets, 70%, all delivered | 58 | 146 | **150** |

<p align="center">
  <img src="results/multi_droplet/multi_count_3.png" width="100%" alt="Three droplets at once vs blockage">
</p>

- Health-aware routing keeps its advantage with several droplets on the chip, and the gap grows with blockage.
- Simple priority planning helps most on lightly blocked chips, where droplets mainly get in each other's way.
- This is a baseline for joint (multi-agent) routing; the 2-droplet charts are in [`results/multi_droplet/`](results/multi_droplet/).

### Experiment 9: health-aware droplet reshaping

On MEDA the same droplet can occupy a 3×3, 2×4 or 4×2 block of microelectrodes. A thin droplet can pass between blocked electrodes
where a 3×3 droplet cannot, or covers fewer blocked electrodes and so moves more reliably. [`exp9_reshaping.py`](experiments/exp9_reshaping.py)
adds the shape to the planner's state: **health-aware reshaping A\*** chooses route *and* shape to minimise expected routing time
(a move costs 1/p of the current footprint, a reshape takes one cycle and costs 1/p of the new footprint), and changes back to 3×3 at the goal.
**Reshaping A\*** may reshape but ignores health (every step costs 1).

Two chip models, 30×30, 300 tasks per level, three independent task sets (numbers are their mean; deadline = 1.5× the shortest route of a
droplet that may reshape, the same for every method):

*Soft:* the droplet may cover blocked electrodes; a move succeeds with probability = share of good electrodes under it (Experiment 6's model).

| Blocked | A\* deadline | Health-aware A\* deadline | **Health-aware reshaping A\* deadline** | A\* delivered | Health-aware A\* delivered | **Reshaping, delivered** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 30% | 189 | 259 | **275** | 300 | 300 | 300 |
| 40% | 101 | 179 | **225** | 298 | 300 | 300 |
| 50% | 31 | 90 | **137** | 290 | 299 | 300 |
| 60% | 11 | 31 | **62** | 263 | 295 | 300 |
| 70% | 1 | 5 | **11** | 190 | 289 | 300 |
| 80% | 1 | 0 | 0 | 81 | 248 | **294** |
| 90% | 0 | 0 | 0 | 11 | 87 | **220** |

*Hard:* blocked electrodes are walls the droplet may never cover, and the good electrodes are partly worn (50% degradable, pre-aged).

| Blocked | A\* deadline | Health-aware A\* deadline | Reshaping A\* deadline | **Health-aware reshaping A\* deadline** | 3×3 can reach goal | **Reshaping can reach goal** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 4% | 179 | 220 | 205 | **274** | 294 | 300 |
| 8% | 99 | 118 | 206 | **268** | 209 | 299 |
| 10% | 61 | 71 | 201 | **258** | 123 | 293 |
| 12% | 45 | 50 | 184 | **230** | 79 | 268 |
| 15% | 18 | 19 | 126 | **165** | 30 | 197 |

<p align="center">
  <img src="results/reshaping/reshaping_summary_hard.png" width="100%" alt="Reshaping with blocked electrodes as walls">
</p>
<p align="center">
  <img src="results/reshaping/reshaping_example_soft.png" width="45%" alt="Example route with reshaping">
</p>

- **Health-aware reshaping wins at every blockage level in both chip models**, and the result holds on all three task sets
  (the error bars show the lowest and highest) and on a 12×12 chip ([`reshaping_results_soft_12.csv`](results/reshaping/reshaping_results_soft_12.csv):
  183 vs 76 delivered at 90% blocked).
- It is also faster on the tasks every method solved (first task set): 20.5 vs 22.1 cycles at 40% blocked, 31.5 vs 38.0 at 70%, 36.5 vs 46.0 at 80% (soft).
- **Health information and reshaping need each other.** In the soft model, reshaping without health never reshapes (it has no reason to) and equals A\*.
  In the hard model, reshaping alone opens routes, but health-aware reshaping meets the deadline on about 25–35% more tasks again.
- The droplet reshapes 3–9 times per task on heavily blocked chips, and almost never on lightly blocked ones (reshaping costs a cycle).

**Position in the literature.** Shape-changing routing on MEDA has been studied for speed (Shape-Dependent Velocity Based Droplet Routing,
IEEE Access 2022; Hamachiyo et al., Biosensors 2025), and health-aware routing for degraded electrodes (Elfar et al., DATE 2021/2022, TCAD 2023), but we
found no work that combines droplet reshaping with electrode health. Limitations of this first model: a 2×4 droplet covers 8 electrodes instead of 9,
the reshape is modelled as one actuation cycle, and droplet speed does not depend on its shape. Experiment 10 removes all three.

### Experiment 10: comparison with published MEDA routers, with a realistic droplet

[`exp10_published_baselines.py`](experiments/exp10_published_baselines.py) and [`medaroute/shapes.py`](medaroute/shapes.py) make the droplet model
follow the MEDA literature and compare against two published routers, reimplemented inside our simulator so that all
routers run on exactly the same chips and tasks:

| Model element | Source |
|---|---|
| The droplet keeps its volume: 12 electrodes as 3×4, 4×3, 2×6 or 6×2 (aspect ratio ≤ 3) | shape library of Keszocze et al. (ASP-DAC 2017), volume conservation of Shiro et al. |
| One step moves every edge of the droplet by at most one electrode, so a reshape can also shift it | Keszocze et al. 2017, constraint (1) |
| Speed depends on shape: a horizontal move takes *w* time steps, a vertical one *h*, a diagonal one max(*w*, *h*) | Shiro et al. (IEEE Access 2022), formula 10 of the Biosensors 2025 follow-up |
| A reshape takes max(*w′*, *h′*) time steps of the new shape | our conservative choice (the papers' morph formula is ambiguous) |
| A move succeeds with probability = mean health under the droplet; a failed attempt costs its full time | this project / Elfar et al. |

Routers (each is solved *exactly* for its own cost model with A\*, so the published methods are given their best possible result):

| Router | Reshaping | Shape-dependent speed | Electrode health |
|---|:---:|:---:|:---:|
| A\* (fixed 3×4 shape) | | | |
| Health-aware A\* (fixed shape) | | | ✓ |
| **Exact MEDA routing** (Keszocze et al., ASP-DAC 2017): fewest steps | ✓ | | |
| **Velocity-aware routing** (Shiro et al., IEEE Access 2022): least time | ✓ | ✓ | |
| **Health- and velocity-aware reshaping (new)**: least expected time, duration ÷ p | ✓ | ✓ | ✓ |

Deadline: 1.5× the least possible time on that chip (ignoring health), the same for every router. 30×30 chips, 300 tasks per level,
mean of 3 independent task sets. Tasks meeting the deadline (soft blockage) / delivered eventually:

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 20% | 189 / 300 | 240 / 300 | 189 / 300 | 265 / 300 | **283** / 300 |
| 30% | 111 / 300 | 166 / 300 | 111 / 300 | 179 / 300 | **226** / 300 |
| 40% | 46 / 300 | 92 / 300 | 46 / 300 | 79 / 300 | **125** / 300 |
| 50% | 19 / 299 | 36 / 300 | 19 / 299 | 31 / 299 | **50** / 300 |
| 70% | 0 / 244 | 2 / 292 | 0 / 244 | 0 / 247 | **3 / 299** |
| 80% | 0 / 131 | 1 / 278 | 0 / 131 | 0 / 129 | **1 / 294** |
| 90% | 0 / 12 | 0 / 104 | 0 / 12 | 0 / 17 | **0 / 162** |

With blocked electrodes as walls (good electrodes partly worn), tasks meeting the deadline:

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 2% | 138 | 186 | 140 | 204 | **228** |
| 6% | 103 | 124 | 140 | 202 | **218** |
| 10% | 42 | 49 | 111 | 154 | **165** |
| 15% | 12 | 14 | 37 | 50 | **53** |

<p align="center"><img src="results/published_baselines/published_baselines_soft.png" width="100%" alt="New router vs published MEDA routers, soft blockage"></p>
<p align="center"><img src="results/published_baselines/published_baselines_hard.png" width="100%" alt="New router vs published MEDA routers, walls"></p>

- **The new router beats both published routers at every blockage level, in both chip models, on all three task sets**, and it is the
  fastest on the tasks every router solved (e.g. 74.8 vs 83.6 time steps for Shiro et al. at 40% blocked, soft).
- With the realistic droplet the gains are smaller than in Experiment 9, because Shiro et al.'s router already exploits shape-dependent
  speed. The gain over it is largest where health matters: +58% deadline successes at 40% blocked (soft), 9.5× more deliveries at 90%.
  With walls, where geometry dominates, it is 6–12% over Shiro et al.
- On soft chips Keszocze et al.'s fewest-steps router never reshapes (it has no reason to) and equals A\*.
- Reimplementation notes: the published methods are re-solved exactly (A\*/Dijkstra) for one droplet, which gives the same optimum as their
  SMT / integer-programming formulations; Keszocze et al.'s safety margin around blockages is set to 0, because our blockages are single
  scattered electrodes rather than rectangular modules. Results of their original benchmarks are not reproduced here.

### Experiment 11: chip lifetime with reshaping, and wear anticipation (a negative result)

[`exp11_lifetime_wear.py`](experiments/exp11_lifetime_wear.py): 10 fresh 30×30 chips (50% degradable electrodes) each run 1,000 back-to-back
tasks between 6 fixed sites, with the 12-electrode droplet of Experiment 10. Every time step a droplet spends on a move actuates (wears) the electrodes under it.
We also tested a **wear-anticipating** router: the controller estimates each electrode's decay factor from the health it senses and the number
of decay events its own actuations have caused, and adds a cost for using electrodes that are likely to wear fast (λ = 2, tuned on a separate chip).

| Router | Tasks meeting the deadline | Tasks before first failure | Success in the last 500 tasks |
|---|:---:|:---:|:---:|
| Health-aware A\* (fixed shape) | 33% | 26 | 18% |
| Velocity-aware routing [Shiro 2022] | 38% | 71 | 20% |
| **Health- and velocity-aware reshaping** | **49%** | 92 | **29%** |
| + wear anticipation | 47% | **95** | 28% |

<p align="center"><img src="results/lifetime_wear/lifetime_wear.png" width="95%" alt="Chip lifetime with reshaping"></p>

- Over a chip's life, health- and velocity-aware reshaping completes **47% more tasks than health-aware A\*** and 29% more than Shiro et al.
- **Wear anticipation did not help**: it beat the reactive router on only 3 of 10 chips, and is 1.5 points lower on average (within the spread).
  With fixed sites, most traffic must cross the same regions, and reacting to the sensed health already steers droplets away from worn electrodes.
  We report this as a negative result: anticipating wear needs either more freedom of where to route (e.g. moving the sites) or a better wear model.

### Experiment 12: several shape-changing droplets at once

[`exp12_multi_reshaping.py`](experiments/exp12_multi_reshaping.py): 2 or 3 droplets of Experiment 10 on one 30×30 blockage chip. Droplets keep at least one
free electrode between them (the fluidic constraint of Keszocze et al.); they run on a common clock, wait when a step would bring them too close,
and re-plan around each other after 6 time steps of waiting. All routers use the same prioritised planning; only the step cost differs.
200 tasks per level; a task succeeds when every droplet has arrived.

| Droplets, blocked | Health-aware A\* | Shiro 2022 | **New** |
|---|:---:|:---:|:---:|
| 2 droplets, 30%, deadline met | 58 | 67 | **102** |
| 2 droplets, 40%, deadline met | 24 | 27 | **48** |
| 2 droplets, 80%, all delivered | 167 | 39 | **191** |
| 3 droplets, 20%, deadline met | 69 | 83 | **98** |
| 3 droplets, 40%, deadline met | 15 | 8 | **27** |
| 3 droplets, 80%, all delivered | 142 | 15 | **179** |

<p align="center"><img src="results/multi_reshaping/multi_reshaping.png" width="100%" alt="Several shape-changing droplets at once"></p>

- The advantage carries over to several droplets: the new router has the most (or equal most) successes at every level but one (3 droplets, 60% blocked:
  1 deadline success for health-aware A\*, 0 for the others), and is the fastest on the tasks all routers solved.
- Shiro et al.'s health-unaware router collapses at high blockage with several droplets (39 of 200 delivered at 80%), because droplets waiting
  on bad electrodes block each other.
- Planning is still one droplet after another here; Experiment 13 plans them jointly.

### Experiment 13: joint planning of several droplets

[`exp13_joint_multi.py`](experiments/exp13_joint_multi.py) and [`medaroute/multi.py`](medaroute/multi.py) plan all droplets **together**:

- **Conflict-Based Search** (Sharon et al., AIJ 2015) in space and time, with the health- and velocity-aware step cost of Experiment 10
  and the droplets' changing shapes. Time in the plan is the expected time of each step, ⌈duration ÷ p⌉. A conflict is two droplets
  closer than one free electrode at overlapping times. If the search does not finish within 120 nodes, it falls back to prioritised
  planning in space and time, trying every planning order (a droplet resting at its goal can cut off a later droplet in one order but not
  in another). Only if no order works are the droplets routed one after another as in Experiment 12.
- **Execution with an action dependency graph** (Hönig et al., 2019): a droplet starts a step only after every step of another droplet that the plan
  put earlier at a conflicting place has finished. Moves fail at random, so the plan's timing is never exact; the dependency graph keeps its
  *order*, which is what avoids collisions and blocking. If no droplet can start a step for 12 time steps, all droplets are re-planned jointly
  from where they are.

Same chips, droplets and random streams as Experiment 12 (200 tasks per level). Tasks meeting the deadline:

| Droplets, blocked | Health-aware A\* | Shiro 2022 | Sequential reshaping (Exp. 12) | **Joint planning** |
|---|:---:|:---:|:---:|:---:|
| 2 droplets, 10% | 152 | 163 | 171 | **197** |
| 2 droplets, 20% | 115 | 141 | 156 | **176** |
| 2 droplets, 30% | 58 | 67 | 102 | **122** |
| 2 droplets, 40% | 24 | 27 | 48 | **52** |
| 3 droplets, 10% | 109 | 130 | 134 | **189** |
| 3 droplets, 20% | 69 | 83 | 98 | **162** |
| 3 droplets, 30% | 48 | 52 | 66 | **103** |
| 3 droplets, 40% | 15 | 8 | 27 | **35** |

<p align="center"><img src="results/joint_multi/joint_multi.png" width="100%" alt="Joint vs sequential planning of several droplets"></p>

- **Joint planning gives the largest multi-droplet gain**: with 3 droplets it meets the deadline on 41–65% more tasks than sequential
  planning at 10–30% blocked, and on the tasks both solved it is 12–20% faster at every level from 10% to 80% (e.g. 94.4 vs 114.7 time steps at 30%).
  With 2 droplets the gain is smaller (+8–20% deadline successes at 10–40%, 6–10% faster).
- **Every droplet is delivered** on all 200 tasks at every level up to 70% blocked, as with sequential planning, and on more tasks at 80%
  (3 droplets: 197 vs 179; 2 droplets: 197 vs 191). A first version failed on up to 5% of 3-droplet tasks because, after the search hit its
  node limit, the fallback tried only one planning order and found no plan; trying every order removed all of these failures.
- The joint re-planning step never triggered in these runs (the dependency graph never stalled), so a run without it gave identical
  results (kept in [`joint_multi_results.csv`](results/joint_multi/joint_multi_results.csv)). It is a safeguard, not the source of the gain.
- **Cost:** planning takes 1.7–5 s per task with 2 droplets and 5–19 s with 3 droplets in Python, growing with blockage. Conflict-based search
  finished within its node limit on 76–86% of the 3-droplet tasks and 95–100% of the 2-droplet tasks; the rest used the fallback.
- At 50% blocked and above almost no task meets the deadline with several droplets for any router; there joint planning mainly makes routing faster.

### Experiment 14: published degradation model and published bioassays

**Published degradation model.** [`medaroute/shapes.py`](medaroute/shapes.py) (`FrontierChip`) implements the MEDA model of Elfar et al.
(DATE 2021; IEEE TCAD 2023): electrode health *D* = τ^(*n*/*c*) after *n* actuations, with τ ∈ [0.5, 0.7] and *c* ∈ [500, 800]
(estimated by Elfar et al. from electrode degradation they monitored on PCB-based digital microfluidic chips).
A step succeeds with probability equal to the mean health of its *frontier set*, the electrodes that pull the droplet; a diagonal move needs
both of its frontier sets. The router senses health through a 3-bit sensor. Experiments 10 and 11 were rerun with it
(`--model elfar`; results in [`results/published_baselines_elfar/`](results/published_baselines_elfar/) and
[`results/lifetime_wear_elfar/`](results/lifetime_wear_elfar/)).

Tasks meeting the deadline / delivered eventually, mean of 3 task sets of 300 (soft blockage):

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 10% | 156 / 294 | 270 / 300 | 156 / 294 | 258 / 298 | **294 / 300** |
| 20% | 42 / 264 | 176 / 300 | 42 / 264 | 146 / 281 | **243 / 300** |
| 30% | 11 / 186 | 77 / 300 | 11 / 186 | 61 / 234 | **140 / 300** |
| 40% | 2 / 106 | 27 / 300 | 2 / 106 | 19 / 164 | **43 / 300** |
| 60% | 0 / 8 | 0 / 276 | 0 / 8 | 1 / 34 | **1 / 297** |
| 80% | 0 / 0 | 0 / 10 | 0 / 0 | 0 / 0 | **0 / 120** |

<p align="center"><img src="results/published_baselines_elfar/published_baselines_soft.png" width="100%" alt="Published routers under Elfar et al.'s model"></p>

- The ranking holds, and the margins grow: at 30% blocked 140 vs 61 tasks meet the deadline (Shiro et al.); at 80% blocked 120 tasks are
  delivered against at most 10 for any other router. With walls the new router leads Shiro et al. by 44–72% at 2–12% blocked
  (e.g. 146 vs 85 at 2%, [`published_baselines_hard.png`](results/published_baselines_elfar/published_baselines_hard.png)).
- Chip lifetime under this model (10 chips, 1,000 tasks): **29.7%** of tasks meet the deadline with the new router, against 22.4% (Shiro et al.)
  and 21.0% (health-aware A\*); first failure at task 105 vs 85 and 38. Wear anticipation was again worse (26.8%, better on 0 of 10 chips).

**Published bioassays.** [`exp14_bioassays.py`](experiments/exp14_bioassays.py) runs the multiplexed in-vitro diagnostics (4 samples × 4
reagents), protein and PCR benchmark assays of the UCR DMFB synthesis simulator ([MFSimStatic](https://github.com/UCRMicrofluidics/MFSimStatic),
downloaded on first use, academic licence) on a 24×24 MEDA chip with the published degradation model. Each assay runs again and again on the
same chip, as in Elfar et al.'s probability-of-success experiments. A run succeeds if it finishes within 1.5× its ideal time. Reservoirs,
mixers and detectors have a fixed layout, and operations run in graph order, one transport at a time, the same for every router.

| Successful runs per chip (mean of 5 chips) | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|---|:---:|:---:|:---:|:---:|:---:|
| In-vitro, 64 transports per run (of 60 runs) | 2.0 | 2.8 | 2.0 | 2.8 | **3.6** |
| Protein, 107 transports per run (of 60 runs) | 1.0 | **2.0** | 1.0 | 1.0 | **2.0** |
| PCR, 14 transports per run (of 150 runs) | 7.2 | 11.8 | 7.2 | 11.0 | **14.8** |

<p align="center"><img src="results/bioassays/bioassays.png" width="100%" alt="Published bioassays on a degrading chip"></p>

- The new router completes the most runs on every assay: 25–29% more than the best other router on in-vitro and PCR; on protein it ties health-aware A\*.
- **Realistic caveat:** the absolute numbers are small. Under the published wear rates the large assays wear out the electrodes at the fixed module
  sites within a few runs for every router, because every transport ends at the same few sites. The original benchmark placements are not public,
  so the layout is ours; moving modules between runs would be the obvious remedy and is a synthesis question, not a routing one.

**Paper draft:** [`paper/draft.md`](paper/draft.md) summarises Experiments 7–14 as a short paper (problem, gap, method, comparison with
Keszocze 2017 and Shiro 2022, lifetime, multi-droplet and bioassay results, negative results, limitations).

### Experiment 15: a health-aware learned router by imitation

Goal from the supervisor meeting: make the PPO agent that sees the health map clearly better than the one
that doesn't, and then better than health-aware A\*. Same task and the same 500 unseen test chips as
Experiment 4 (12×12, 50% degradable, pre-aged, deadline 1.5× the shortest path). Every variant changes one
thing; 500k PPO steps, one seed unless noted. Script: [`experiments/exp15_imitation_agent.py`](experiments/exp15_imitation_agent.py),
building blocks in [`medaroute/rl.py`](medaroute/rl.py).

**How much better than health-aware A\* can any router be?** With one droplet, a move from a position succeeds
with the same probability whatever its direction, so the router with the highest chance of arriving before the
deadline can be computed exactly by dynamic programming over (position, steps left) (`deadline_optimal` in
[`medaroute/routers.py`](medaroute/routers.py)). On the test chips it succeeds with probability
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
  <img src="results/exp15/exp15_degraded.png" width="90%" alt="Experiment 15: test success of every variant">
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

<p align="center"><img src="results/exp15/exp15_blockage.png" width="60%" alt="Health vs no-health agents vs blockage"></p>

- On blockage chips the two learned agents are level (0.183 vs 0.182 averaged over the levels)
  and both sit close to plain A\*. Here the agent without the health map still sees which electrodes are
  blocked, which is most of what matters, and one network has to cover 0–90% blockage. The upper bound again
  stays within a few points of health-aware A\* at every level.

### Experiment 16: chip-lifetime benchmark and wear-aware A\*

Can a router keep the chip usable for longer by planning for the wear its own routes cause? A fresh 30×30 chip
(50% degradable) runs 3,000 tasks between 6 fixed sites with a 1.5× deadline: the same 10 chips and task sequences
as Experiment 3, now run through the reusable benchmark in [`medaroute/lifetime.py`](medaroute/lifetime.py).
"Usable life" is the number of tasks until the rolling success rate over 100 tasks first drops below 70%.

**Wear-aware A\*** ([`medaroute/routers.py`](medaroute/routers.py)) charges each position for the wear the droplet
will cause there as well as for its expected time. The controller drives every electrode, so it knows how often each
one has been actuated; after k wear events an electrode's health is decay^k, so its decay factor can be estimated as
health^(1/k). Electrodes that are still at full health after a wear event are recognised as never degrading, and
routes are steered onto them. A time budget lets it detour only when the deadline leaves slack. Its settings were
chosen on 4 separate validation chips.

| Router (10 chips × 3,000 tasks) | Overall success | Usable life (tasks) | Blocked electrodes at the end |
|---|:---:|:---:|:---:|
| A\* | 0.472 ± 0.050 | 682 | 15.9% |
| Health-aware A\* | 0.716 ± 0.037 | 1324 | 14.1% |
| **Wear-aware A\*** | 0.715 ± 0.041 | 1396 | 13.9% |
| Wear-aware A\* with the true decay factors (analysis only) | 0.722 ± 0.039 | 1411 | 13.5% |

<p align="center"><img src="results/exp16/exp16_routers.png" width="95%" alt="Lifetime: rolling success and blocked electrodes over time"></p>

- **Wear-aware routing barely changes chip life.** Wear-aware A\* matches health-aware A\* (0.715 vs 0.716), and even
  the version that knows every electrode's true decay factor gains less than 1 point (0.722). The blocked percentage
  grows almost identically for all three (right).

**Why: the chip wears out where no router can avoid it.** Every task starts and ends on one of the 6 sites, so the
electrodes at and around the sites are used by every route. Making them wear-free shows how much of the lost
lifetime they account for (health-aware A\*, same chips):

| Electrodes made wear-free | Overall success | Usable life (tasks) |
|---|:---:|:---:|
| None (normal chip) | 0.716 | 1324 |
| The sites' own electrodes (within 1 cell) | 0.879 | 2655 |
| Within 2 cells of each site | 0.956 | 3000 |
| Within 4 cells of each site | 0.998 | 3000 |

<p align="center"><img src="results/exp16/exp16_sites.png" width="80%" alt="Lifetime vs electrodes made wear-free around the sites"></p>

- Of the success health-aware A\* loses over 3,000 tasks (1 − 0.716), the sites' own electrodes (r = 1), which no
  route can avoid, account for 57%, and the ring around them (r = 2), which routes could at most spread over,
  for another 27%.
- So on this benchmark a better *router* has little room. The lever is *where the sites are*: on a MEDA chip
  mixing can happen anywhere, so moving mixer sites off worn electrodes is a scheduling decision that routing
  cannot make.

**The learned agents of Experiment 15** (trained on single tasks, not for lifetime), on a 12×12 version of the
benchmark with 4 sites (10 chips × 1,000 tasks):

| Router | Overall success | Usable life (tasks) |
|---|:---:|:---:|
| A\* | 0.670 | 487 |
| Health-aware A\* | 0.782 | 674 |
| Wear-aware A\* | 0.783 | 696 |
| PPO, Experiment 4 recipe | 0.632 | 446 |
| Imitation + fine-tuning, **with** health map (2 seeds) | 0.738 | 591 |
| Imitation + fine-tuning, without health map (2 seeds) | 0.633 | 442 |

<p align="center"><img src="results/exp16/exp16_agents.png" width="60%" alt="Experiment 15 agents on the lifetime benchmark"></p>

- The ranking of Experiment 15 carries over to a wearing chip: the agent that sees the health map stays about
  10 points ahead of the same agent without it, and about 4 points behind health-aware A\*.

---

### Experiment 19: where could a learned router win at all?

A learned router can only beat a planner if the *best possible* router is clearly better than that planner. So
before training more agents we measured that room with upper bounds
([`exp19_rl_headroom.py`](experiments/exp19_rl_headroom.py), same tasks as the earlier experiments, common random numbers).

| Setting | Our best planner | Upper bound | Room |
|---|:---:|:---:|:---:|
| One droplet, 40% blocked (Exp 7b, of 300) | 194 | 195 (exact optimum) | **+1** |
| One droplet, 50% blocked | 121 | 125 | +4 |
| 2 droplets, 30% blocked: who goes first while moving | 59.0% | 59.3% (best order in hindsight) | +0.3 pts |
| 2 droplets, 40% blocked: who goes first | 26.7% | 28.0% | +1.3 pts |
| 3 droplets, 30% blocked: who goes first | 50.3% | 53.3% | +3.0 pts |
| 2 droplets, 30% / 40%: each droplet alone on the chip | 59.0% / 26.7% | 70.3% / 39.3% | +11 / +13 pts (mostly unavoidable) |
| 3 droplets, 30% / 40%: each droplet alone on the chip | 50.3% / 16.3% | 73.7% / 30.3% | +23 / +14 pts (mostly unavoidable) |
| 3 droplets, all levels: which joint plan to run (Exp 20) | 54.0% | 61.8% (best candidate in hindsight) | **+7.9 pts** |

- **One droplet:** nothing to win. Our best PPO (Experiment 7) is already close to the proven optimum (187 vs 195 tasks at 40% blocked).
- **Execution decisions** (which droplet goes first when plans meet) are worth at most 1.3 points with 2 droplets
  and 3 points with 3, even for an all-knowing chooser. **Re-planning after every failed move hurts**: −10 to −18
  points (the droplets have to stop while the new plan is made).
- **The real room is in choosing the joint plan** for 3 droplets: up to +7.9 points. Experiment 20 goes after it.

### Experiment 20: a learned plan critic for several droplets

The joint planner (Experiment 13) minimises the *sum of expected* routing times. The real goal is that *every*
droplet arrives before the deadline while moves fail at random; solving that exactly is intractable. For each task
we build 7 candidate joint plans (the CBS plan and prioritised plans in every droplet order) and let a learned critic
pick one. The critic is a small neural network (2 hidden layers of 64) that reads 19 features of a plan (planned finish times against the
deadline, planned waits, the worst and mean move-success chance on each droplet's route) and predicts the chance that every droplet
arrives on time. It is trained by Monte-Carlo value learning on **264,704 simulated runs** (1,200 training tasks ×
every candidate × 32 dice); none of the test tasks or dice are used in training
([`medaroute/rl_multi.py`](medaroute/rl_multi.py), [`exp20_rl_multi.py`](experiments/exp20_rl_multi.py)).

Test: all 300 three-droplet tasks of Experiment 13 (100 per blockage level), 8 dice each, paired with the planner:

| Blocked | Joint plan (Exp 13) | Simulation pick (10 runs/plan) | Simulation pick (40 runs/plan) | **Learned critic** (3 seeds) | Best candidate in hindsight |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 20% | 85.0% | 87.9% | 88.2% | **87.9%** (+2.9 pts, CI +0.7 to +5.3) | 90.6% |
| 30% | 53.9% | 61.9% | 62.3% | **62.5%** (+8.6 pts, CI +5.3 to +12.2) | 66.0% |
| 40% | 23.0% | 24.0% | 24.5% | **25.1%** (+2.1 pts, CI −0.1 to +4.5) | 28.9% |
| all | 54.0% | 57.9% | 58.3% | **58.5%** (+4.5 pts, CI +3.0 to +6.2) | 61.8% |
| decision time | – | 97 ms | 388 ms | **0.1 ms** | – |

<p align="center"><img src="results/rl_multi/rl_multi.png" width="85%" alt="Learned plan critic vs joint planner, 3 droplets"></p>

- **The learned critic beats our best multi-droplet planner** with every seed (58.9%, 58.1%, 58.5%), and most at 30%
  blocked (+8.6 points, +16% more tasks with every droplet on time). It closes 57% of the gap to the best candidate in hindsight.
- It is as good as a planner that **simulates every candidate 40 times** before choosing, but decides in 0.1 ms instead of
  388 ms. The candidate plans themselves still have to be built (about 1 s per task in Python) for both.
**Bigger run on more droplets and a larger chip** ([`run_exp20_big.py`](experiments/run_exp20_big.py), 1,200 training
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

### Experiment 21: a test inside Liang et al.'s published simulator

Liang et al. (ICML 2021) released the MEDA simulator their multi-agent RL router was trained in
([tcliang-tw/meda-env](https://github.com/tcliang-tw/meda-env), Apache-2.0). Their paper compares the RL agents only with a static
router, by total reward. [`exp21_liang_benchmark.py`](experiments/exp21_liang_benchmark.py) downloads their `meda.py` (fixed commit) and
runs every router in it unchanged ([`medaroute/liang_env.py`](medaroute/liang_env.py)): 30×60 chip, 7×7 droplets, their wear model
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
- **Negative result:** retraining their RL agents (PyTorch port of their concurrent PPO, [`medaroute/liang_marl.py`](medaroute/liang_marl.py))
  on a 16-thread laptop CPU reached only random-level success after 133k steps per seed (3 seeds, logs in
  [`results/liang_benchmark/`](results/liang_benchmark/)); their paper reports needing ~100k–200k games. We make no claim about their trained agents.

## Simulator details

The chip model follows Liang et al. (ICML 2021, [`tcliang-tw/meda-env`](https://github.com/tcliang-tw/meda-env)).
Their code needs TensorFlow 1 and the old `stable_baselines`, so it was reimplemented on Gymnasium.

| Aspect | Model |
|---|---|
| Droplet | Square block of microelectrodes (3×3 by default) that moves in 8 directions |
| Move success | Probability = mean health of the electrodes under the droplet; a failed move leaves it in place and is retried |
| Wear | A fraction of electrodes is degradable, each with a decay factor in [0.6, 1.0]; every 50 actuations its health is multiplied by that factor |
| Observation | 4 × H × W: droplet, goal, blocked cells, electrode health map (`observe_health=False` drops the health channel for the ablation) |
| Reward | +1 at the goal, −0.05 for a step that gets closer, −0.1 otherwise |

Differences from meda-env: one-microelectrode steps (finer MEDA control), exact goal overlap,
health updated after every step, optional pre-aged chips (`pre_age_max`) and fixed
reservoir/mixer sites (`task_mode="ports"`).

---

## Next steps

**Main goal: make the health-aware PPO agent clearly better than the PPO agent without health,
and then better than health-aware A\*.** Today the agent that sees the health map does no better
(66% vs 68% in Experiment 4), so the extra information is not being used yet. Planned changes:

- [x] Add a health term to the reward (potential-based shaping with the health-aware cost-to-go, Experiment 7)
- [x] Train with the same 1.5× deadline used at test time (Experiment 7, deadline-aware variants)
- [x] Compare health vs no-health at each blockage level over 3 seeds (Experiment 7)
- [x] Give the agent health-aware A\*'s cost map as an extra input, and warm-start it by imitating health-aware A\*
- [x] Droplet-centred observation: the change that made health-aware PPO clearly beat both PPO agents
- [ ] Curriculum over blockage percentage (start easy, increase blockage as the agent improves)

**New directions opened by Experiments 7–9:**

- [ ] Learned *reshaping* router: give the PPO agent the reshape actions of Experiment 9. On a fixed chip the
      planner is already near-optimal, so the learned router matters where the chip changes during routing.
- [x] Reshaping with wear over time (chip lifetime, Experiment 11)
- [x] Multi-droplet routing with reshaping (Experiment 12, prioritised planning)
- [x] Shape-dependent droplet speed and volume-preserving shapes (Experiment 10)
- [x] Compare against published MEDA routers (Keszocze 2017, Shiro 2022; Experiment 10)
- [x] Joint planning of several droplets instead of one after another (Experiment 13)
- [x] Remove the joint planner's failed deliveries (Experiment 13: try every planning order; joint re-planning as a safeguard)
- [ ] Faster joint planning (3 droplets take 5–19 s per task in Python)
- [ ] Wear anticipation that works: moving the sites, or a learned wear model (Experiment 11 was negative)
- [x] Published degradation model (Elfar et al.) and published bioassays (in-vitro, protein, PCR) (Experiment 14)
- [ ] Compare with Elfar et al.'s DRL router on their own benchmark (their code is not public)
- [x] Run our planner inside Liang et al.'s published simulator (Experiment 21); retraining their RL agents needs a GPU
- [ ] Module placement that moves between bioassay runs to spread wear (Experiment 14's limit)

Other work following the supervisor's feedback:

**Status of the imitation agent (Experiment 15).** The agent that sees the health map is now clearly better
than the one that doesn't (74% vs 66%), but it does not beat health-aware A\* (79%), and on this task no router
can by more than about 1 point.

- [x] Add a health term to the reward: `degrade_penalty` and potential-based shaping with health-aware
      cost-to-go (`penalty`, `shaping`); each changes plain PPO by at most ~2 points
- [x] Train with the same 1.5× deadline used at test time (`slack`, `time`); about +2 points with the time-left channel
- [x] Give the agent health-aware A\*'s cost map as an extra input (`cost`, `cost-bc`): no gain on top of imitation
- [x] Warm-start by imitating health-aware A\* (behaviour cloning + DAgger, `bc-ft`): the main gain, +8 points
      over the no-health agent
- [x] Curriculum over chip wear (`curriculum`); a curriculum over blockage percentage is supported
      (`--setting blockage`) but was not run
- [x] Compare health vs no-health at each blockage level: level on blockage chips (Experiment 15)
- [ ] Train for 1–2 M steps over 3–5 seeds (done: 500k steps, 2 seeds for the main comparison, 1 for the others)

**Where a learned router can still beat health-aware A\*.** Health-aware A\* is near-optimal for one droplet,
one task and a fixed deadline, because it plans on the health the chip has *now*. It cannot plan for the wear its
own routes cause, nor for several droplets sharing the chip. Those are the objectives to give the RL agent next:

- [x] Lifetime benchmark with wear tracked over time, and a stronger lifetime baseline: wear-aware A\*, which
      charges routes for the wear they cause (Experiment 16)
- [x] Evaluate the learned router on the lifetime benchmark (Experiment 16): same ranking as Experiment 15
- [x] Track how the blocked percentage grows over time for each router (Experiment 16)
- [ ] ~~Train the learned router with a lifetime reward~~: on this benchmark even wear-aware routing that knows the
      true decay factors gains under 1 point, so there is little for a lifetime-trained router to find
- [ ] **Move the mixer sites as the chip wears** (Experiment 16 shows most of the lifetime is lost at the fixed
      sites): a site-relocation policy, classical or learned, on the lifetime benchmark
- [ ] Multiple droplets routed at once (Liang et al.'s multi-agent setting)
- [ ] Close the remaining 4-point gap of the imitation agent (larger network, more DAgger data), and train
      separate agents per blockage range

Done after the supervisor's feedback:

- [x] Define chip health as good electrodes ÷ all electrodes and sweep blockage 10–90% (Experiment 6)
- [x] Explain the Experiment 3 mean-health result and add better lifetime metrics (Experiment 3b)

---

## Authors

| Name | Roll number |
|---|---|
| Gokul Kumar | 2023UCA1919 |
| Mohammed Eshaan | 2023UCA1960 |
| Kashika Puri | 2023UCA1885 |

Supervised by **Dr. Ankur Gupta**, Department of Computer Science and Engineering, NSUT.
The full mid-semester report is in [`report/BTP_report_Final.pdf`](report/BTP_report_Final.pdf).
See also [`CONTRIBUTORS.md`](CONTRIBUTORS.md).

## References and license

- T.-C. Liang, J. Zhou, Y.-S. Chan, T.-Y. Ho, K. Chakrabarty and C.-Y. Lee, "Parallel droplet control in MEDA biochips using multi-agent reinforcement learning," *Proc. 38th ICML*, PMLR vol. 139, pp. 6588–6599, 2021.
- M. Elfar, Y.-C. Chang, H. H.-Y. Ku, T.-C. Liang, K. Chakrabarty and M. Pajic, "Deep reinforcement learning-based approach for efficient and reliable droplet routing on MEDA biochips," *IEEE Trans. CAD*, vol. 42, no. 4, pp. 1212–1222, 2023.
- The full reference list is in the [report](report/BTP_report_Final.pdf); the paper draft's references, checked against the
  publishers' records, are in [`paper/draft.md`](paper/draft.md#references).

Released under the [MIT License](LICENSE).
