# Routers and learned agents

Every routing method implemented in the project: what it optimises, what it may see, where the
code is, and in which experiments it was used. Published methods are reimplemented inside our
simulator, so all routers run on identical chips, tasks and dice.

## 1. Classical single-droplet planners

| Router | Step cost | Sees health | Reshapes | Code | Experiments |
|---|---|:---:|:---:|---|---|
| **A\*** | 1 per move (fewest moves) | | | `routers.astar` | 1-4, 6-16, benchmark B, R |
| **Health-aware A\* (HA\*)** | 1/p, p = move-success probability (expected number of attempts); p floored at 1e-3 | ✓ | | `routers.health_astar`, `shapes.COSTS["health"]` | all |
| **Wear-aware A\*** | expected time plus a charge for the wear the route causes; decay factor estimated as health^(1/k) after k wear events, electrodes still at full health after a wear event are treated as non-degrading; time budget allows detours only when the deadline leaves slack; settings tuned on 4 validation chips | ✓ | | `routers.make_wear_astar` | 16 |
| **Deadline-optimal router** (upper bound) | maximises the probability of arriving before the deadline; exact dynamic programming over (position, steps left) on a chip that does not change during the task | ✓ | | `routers.deadline_optimal`, `exp7b_optimal_bound.py` | 7b, 15, 19 |
| **Reshaping A\*** | 1 per step, shapes 3x3 / 2x4 / 4x2 | | ✓ | `reshape9.py`, `exp9_reshaping.py` | 9, benchmark R |
| **Health-aware reshaping A\*** | 1/p of the current footprint; a reshape takes one cycle and costs 1/p of the new footprint; back to 3x3 at the goal | ✓ | ✓ | same | 9, benchmark R |
| **Exact MEDA routing** (Keszocze et al., ASP-DAC 2017) | fewest steps with reshaping; solved exactly with A\* (same optimum as their SMT formulation for one droplet); safety margin around blockages set to 0 (our blockages are single electrodes) | | ✓ | `shapes.plan(cost="unit")` | 10, 14 |
| **Velocity-aware routing** (Shiro et al., IEEE Access 2022) | least time with shape-dependent speed (`time` cost); solved exactly (same optimum as their integer program) | | ✓ | `shapes.plan(cost="time")` | 10-14, 24, benchmark |
| **Health- and velocity-aware reshaping** (ours) | least expected time: duration / p (`health_time` cost) over (position, shape) | ✓ | ✓ | `shapes.plan(cost="health_time")`; exact Dijkstra on a prebuilt state graph in `fastplan.py` (about 20x faster, identical costs) | 10-18, 26, benchmark |
| **+ wear anticipation** (ours, negative) | adds lambda x (estimated wear-rate) to the step cost, lambda = 2 tuned on a separate chip; decay factors estimated from sensed health and own decay events | ✓ | ✓ | `exp11_lifetime_wear.py`, `lifetime_wear.py` | 11, 26, benchmark L |

## 2. Multi-droplet planners (`medaroute/multi.py`)

| Router | How it works | Experiments |
|---|---|---|
| **Wait and re-plan** (Exp 8) | each droplet follows its own route; a droplet whose next move would come too close waits; after 3 waits it re-plans around the others | 8 |
| **Priority planning** (Exp 8) | droplets plan one after another (longest first); later ones pay extra for passing close to earlier routes | 8 |
| **Sequential / prioritised planning** (Exp 12) | same step cost as the single-droplet router; common clock; wait when a step would bring droplets too close; re-plan around each other after 6 time steps of waiting. Run with HA\* (fixed shape), Shiro 2022 and our reshaping cost | 12, 13, 24, 31, benchmark M, ML |
| **Joint planning** (ours, Exp 13) | Conflict-Based Search (Sharon et al., AIJ 2015) in space and time, health- and velocity-aware step cost, changing shapes; time = ceil(duration / p) per step; conflict = two droplets closer than one free electrode at overlapping times; node limit 120, then prioritised planning in space-time trying every order, then sequential. Executed with an **action dependency graph** (Hönig et al., 2019): a droplet starts a step only after every conflicting earlier step of another droplet has finished. Joint re-planning if no droplet can start for 12 time steps (never triggered) | 13, 19, 20, 24, 31, benchmark M, ML |

## 3. Sensing-aware and defect-aware controllers

Sensing policies (`medaroute/sensing.py`, `POLICIES`), Experiment 17 and benchmark track S:

| Policy | What it reads | Belief |
|---|---|---|
| `oracle` | nothing; knows the true health (bound, not realisable) | - |
| `blind` | nothing; fixed-shape least-time routing (Shiro-style) | - |
| `counts` | nothing | actuation counts only |
| `none` | nothing | counts + outcome of every move |
| `full_step` | every electrode before every step (Elfar et al. DATE 2022 / TCAD 2023 setting) | from reads |
| `full_job` | every electrode before every job (Elfar et al. DATE 2021 setting) | from reads |
| `periodic` | every electrode every 25 jobs (swept 5, 10, 50, 100) | counts + outcomes + reads |
| **`ours`** | only electrodes where abs(d expected route time / dD) x belief std > eta (eta = 0.5 default, swept 0.1-2), up to 3 plan-read-replan rounds per job; after 2 failed attempts on a step, read that step's frontier | counts + outcomes + reads |
| `ours_noreshape`, `ours_nooutcome` | ablations | - |
| `route_all` | every frontier electrode of the planned route | - |
| `random` | 20 random electrodes per job | - |

Defect policies (`medaroute/hidden_faults.py`, Experiment 18 and track D): `oracle` (knows every
defect), `elfar` (full read before every job), `counts` (no defect knowledge), `blacklist`
(failure-count rule), **`ours`** (exact Bayes update of a per-electrode defect probability after
every move, success or failure; the planner uses expected health = predicted wear x P(not
defective); no extra reads).

## 4. Learned agents

| Agent | Method | Code | Experiments | Outcome |
|---|---|---|---|---|
| PPO (no health / health map) | Stable-Baselines3 PPO, small 3-layer CNN, 300k steps, 12x12 chips, 50 % degradable | `exp4_ppo.py` | 4 | 0.684 / 0.662 vs HA\* 0.788 |
| PPO on blockage chips | 500k steps on 0-90 % blockage, 12x12 | `exp6_blockage_sweep.py --ppo` | 6 | about like A\* |
| Health-aware PPO | droplet-centred 11x11 window, cost-to-go map relative to the droplet, steps-left channel, shaped reward, 1.5x deadline in training, warm start by behaviour cloning of HA\*, 500k steps, 3 seeds | `exp7_health_ppo.py`, `blockage.py` | 7, 33 | beats both PPO baselines; below HA\* |
| Imitation agent | behaviour cloning + DAgger of HA\*, then cautious PPO fine-tuning (10x lower learning rate, no entropy bonus, best checkpoint on 200 validation chips); variants `base`, `penalty`, `slack`, `time`, `prob`, `shaping`, `curriculum`, `bc`, `cost-bc`, `bc-ft` (with and without health) | `exp15_imitation_agent.py`, `rl.py` | 15, 16 | 0.740 with health vs 0.662 without |
| PPO executor for several droplets | actions wait / planned move / detour; warm-started as an exact copy of the planner; PPO on the 0/1 reward with common-random-number advantages | `rl_multi.py`, `exp20_rl_multi.py` | 20 | no gain (negative) |
| **Learned plan critic** | MLP (2 hidden layers of 64) on 19 features of a candidate joint plan (planned finish times vs deadline, planned waits, worst and mean move-success on each route); Monte-Carlo value learning on 264,704 simulated runs (1,200 training tasks x 7 candidates x 32 dice); picks one of 7 candidates (CBS plan + prioritised plans in every order) | `rl_multi.py`, `exp20_rl_multi.py`, `run_exp20_big.py` | 20 | +4.5 pts over joint planning |
| Liang et al. MARL (retrained) | PyTorch port of their concurrent PPO, their VGG-style CNN, PPO2 defaults; observation without health (as published) and with health as a 4th input | `liang_marl.py`, `exp21_liang_benchmark.py` | 21 | under-trained (133k steps/seed), random level |
| Liang et al. static router | their offline x/y routes, retried on failure | their `meda.py` | 21, 29 | baseline |
| Our planner in meda-env | online cost-to-go, health-blind (p = 1) or health-aware (1 / mean health) | `liang_env.py` | 21, 22, 29 | best in their simulator |

## 5. Routers registered in the `medabench` package (Experiments 34-265)

61 routers are registered by name in `medabench/routers.py` and `medabench/multi.py`; the full
table with each router's description, citation and whether it uses health and reshapes is in
[`tracks_and_routers.md`](tracks_and_routers.md#registered-routers). The main ones:

| Name | What it is |
|---|---|
| `astar`, `health-astar`, `keszocze2017`, `shiro2022` | the classical and published single-droplet routers of section 1, on the benchmark's move model |
| `elfar2023` | Elfar et al., TCAD 2023 deep RL rebuilt from the paper and retrained on CPU (PPO, 8 workers, learning rate 3.5e-4 x 0.7 whenever success passes 0.99, 2 million steps; multi-step moves up to the droplet's reliable distance) |
| `liang2021`, `liang2021-health` | Liang et al., ICML 2021 decentralised PPO with parameter sharing, retrained (2 + 1.5 million steps); and our extension with a health-map input |
| `hv-reshaping` | ours: health- and velocity-aware reshaping (exact minimum expected time, Exp 248) |
| `hv-reshaping-mid` | ours planning on the middle of each sensor bin (fix for coarse sensors, Exp 49) |
| `hv-calibrated-chip` (+ window variants), `hv-calibrated2` | ours with per-chip self-calibration of the sensor offset (and of a move-model exponent) from move outcomes (Exps 147-179) |
| `hv-pick-on-time`, `hv-catchup` | ours with the route chosen for the deadline (Exp 255) or a catch-up rule (Exp 79, negative) |
| `hv-known-*` | ours told the true move model or sensor offset (analysis bounds, Exps 179, 219, 225) |
| `hv-failaware`, `hv-defect-posterior`, `hv-defect-posterior-chip` | sensor-missed defect handling (Exps 159-161, negative) |
| `hv-wear-*` | usage-spreading penalties (Exp 67, negative) |
| `seq-health-astar`, `seq-shiro2022`, `seq-hv-reshaping` | prioritised multi-droplet planning with each step cost (Exp 12) |
| `joint-hv-reshaping` | joint CBS + action dependency graph (Exp 13) |
| `joint-on-time`, `joint-on-time-fast` | joint planning with the candidate plan chosen by its exact on-time probability (Exp 61), with a 5-node CBS limit (Exp 98) |
| `joint-on-time-fast-calibrated`, `joint-on-time-fast-mid` | the same with self-calibration (Exp 171) or bin-midpoint health (Exp 113) |
| `joint-fixed-shape`, `joint-health-only`, `joint-time-only`, `joint-hv-nodes-*` | ablations and search-limit variants (Exps 82-84, 94) |
| `joint-on-time-rollout`, `joint-on-time-replan`, `joint-on-time-wide`, `joint-on-time-serial` | plan-choice variants that did not help or were diagnostics (Exps 65, 71, 76, 93) |

The exact deadline-aware optimum (dynamic programming over position, shape and time left) is
used as an upper bound in Exps 56-59, 137, 186, 194, 234 and 255.
