# Code reference

Every module of the `medaroute` and `medabench` packages and every script, with the description from its own docstring.

## Library: `medaroute/`

### [`medaroute/__init__.py`](../medaroute/__init__.py)

### [`medaroute/blockage.py`](../medaroute/blockage.py)

```text
Blocked-electrode chips (the supervisor's health definition) and the
observation / reward options used to train health-aware PPO agents.

BlockageEnv is the chip model of experiments/exp6_blockage_sweep.py: every
electrode is good (health 1) or blocked (health 0), so blockage b = share of
blocked electrodes and chip health = 1 - b.
  mode="soft"  the droplet may sit on blocked electrodes; a move succeeds with
               probability = share of good electrodes under the droplet
  mode="hard"  a blocked electrode is a wall the droplet may never cover
  worn=True    the good electrodes are also partly worn (50 % degradable,
               pre-aged 15), so their health is between 0 and 1

HealthPPOEnv adds, for the learned routers:
  obs="none"  droplet, goal                       (PPO without health)
  obs="map"   droplet, goal, blockage/health map  (PPO with health, as in exp6)
  obs="rich"  ... plus the move-success map and the health-aware cost-to-go map
  obs="rich_time"  ... plus a plane with the steps left before the deadline
  obs="ego"   the same information in an 11x11 window centred on the droplet,
              with the cost-to-go relative to the droplet's own
  shaping=k   potential-based reward shaping with the health-aware cost-to-go,
              so every move is rewarded by how much expected routing time it saves
```

Public functions and classes:

- `BlockageEnv`: Binary chip: each electrode is blocked with probability `blockage`
- `cost_to_go()`: Expected actuation cycles from every droplet centre to env.goal when
- `HealthPPOEnv`

### [`medaroute/cli.py`](../medaroute/cli.py)

```text
medabench: command line of the MEDA routing benchmark (backlog Q3).

  medabench list                                   tracks, settings and task counts of v1.0
  medabench verify [--chips]                       file checksums (and regenerated chip fingerprints)
  medabench run --track B --settings soft_b0.30 --router my_module:my_planner --out results.csv
                [--name mine] [--no-reference] [--workers 1]
  medabench score results.csv --ref "Health-aware A*" [--slack 1.5]

`run` takes a router as module:function (the module must be importable, e.g. from the current
directory). Track B, R: planner(env, start, goal) -> actions (B) or the Exp 9 interface (R is
reference-only for now). Tracks M, ML: route(chip, S, G, budget, rng) -> (all arrived, time).
The track's reference routers are run as well unless --no-reference is given.
```

Public functions and classes:

- `cmd_list()`
- `cmd_verify()`
- `cmd_run()`
- `cmd_score()`
- `main()`

### [`medaroute/env.py`](../medaroute/env.py)

```text
MEDA biochip droplet-routing environment (single droplet), Gymnasium API.

Chip model follows Liang et al., "Parallel Droplet Control in MEDA Biochips
using Multi-Agent Reinforcement Learning" (ICML 2021) and their meda-env code:
  * a droplet is a square block of microelectrodes (side = 2r + 1)
  * it can move in 8 directions (N, E, S, W and the diagonals)
  * a move succeeds with probability = mean health of the electrodes under it
  * a fraction of electrodes is "degradable": each gets a decay factor in
    [0.6, 1.0]; every `usage_threshold` actuations its health is multiplied
    by that factor (charge trapping)
  * reward: +1 at the goal, -0.05 for a step that gets closer, -0.1 otherwise

Following Elfar et al. (IEEE TCAD 2023), the observation can include the
electrode health map as an extra channel (observe_health=True).

Deliberate differences from meda-env (documented for the report):
  * the droplet moves one microelectrode per step (meda-env: 3 orthogonal,
    2 diagonal), which is closer to MEDA's fine-grained control
  * success means the droplet exactly covers the goal footprint
  * health is updated after every step, so wear accumulates within a task
  * `pre_age_max` optionally starts a chip already partly worn, and
    `task_mode="ports"` draws tasks between fixed reservoir/mixer sites
  * `actuations` counts every actuation of every electrode since the chip was
    made (the controller drives the electrodes, so it knows these counts)
```

Public functions and classes:

- `MEDARoutingEnv`

### [`medaroute/fastplan.py`](../medaroute/fastplan.py)

```text
Fast exact planner for the reshaping router (same model and costs as
medaroute.shapes.plan with a FrontierChip without walls), for long lifetime runs.

The state graph (position x shape) and every edge's frontier rectangles are fixed
for a chip size, so they are built once. For a new health map only the edge costs
change: each is one or two rectangle sums from a 2-D prefix sum, computed for all
edges at once. The least-cost path is then found by scipy's Dijkstra.
```

Public functions and classes:

- `StateGraph`

### [`medaroute/hidden_faults.py`](../medaroute/hidden_faults.py)

```text
Routing around electrode defects that health sensing cannot see (Experiment 18).

Why: Elfar et al. (IEEE TCAD 42(4), 2023, Sec. VI.C) report that on their boards
"around 5% of electrodes suffer from inherent defects" (coating and manufacturing
defects) that, unlike ageing, "cannot be easily sensed", so "the information about
these defects is not provided to the DRL routing agent". No mechanism for them is
described; the health map simply says those electrodes are fine. Liang et al.
(IEEE TCAD 2020) list "real-time feedback and probability models" as future work
for health sensing. Nobody, as far as we could find, localises such defects online
from what the controller already observes: whether each droplet move worked.

Model: a hidden defect is an electrode that gives no EWOD force (health 0 when
actuated) while its health read reports normal ageing. A move succeeds with
probability = mean health of its frontier set (same model as medaroute.sensing),
so one dead electrode in a 3-4 electrode frontier only lowers the success chance
to 2/3 or 3/4: a failure does not say which electrode is to blame.

Controller methods (all use the same reshaping planner):
  oracle       true health including the defects (upper bound)
  elfar        reads the whole health map before every job and routes on it
               (Elfar et al. DATE 2021 / TCAD 2023 style); defects stay invisible
  counts       routes on the health predicted from known actuation counts
  blacklist    counts + a common error-recovery rule: an electrode whose frontier
               failed T more times than it succeeded is marked dead
  ours         counts + a Bayesian probability of being defective per electrode,
               updated from every move outcome (assumed-density filtering); the
               planner uses expected health = predicted wear x P(not defective)
```

Public functions and classes:

- `HiddenChip`: TrueChip plus electrodes that are dead when actuated but read as healthy.
- `DefectRouter`

### [`medaroute/liang_env.py`](../medaroute/liang_env.py)

```text
The published MEDA multi-droplet benchmark of Liang et al. (ICML 2021), used unchanged.

Liang, Zhou, Chan, Ho, Chakrabarty, Lee, "Parallel Droplet Control in MEDA Biochips
using Multi-Agent Reinforcement Learning", ICML 2021, released their simulator at
github.com/tcliang-tw/meda-env (Apache-2.0). This module downloads their meda.py
(pinned commit) on first use and imports it as it is. Only three things are adapted
so that the 2021 file runs today, none of which changes the simulation:
  * `gym` is mapped to `gymnasium` and PettingZoo's ParallelEnv to a plain base class
    when those packages are missing (only the class names are used);
  * their `random.seed(datetime.now())` (rejected by Python >= 3.11) receives an
    integer seed instead, which also makes runs reproducible.

Their simulator (meda.py):
  * chip w x l microelectrodes (30 x 60 in the paper), droplets 7 x 7 electrodes;
  * 8 actions: N/E/S/W move 3 electrodes, diagonals move 2 + 2;
  * a move succeeds with probability = mean health of the electrodes under the droplet;
  * health = tau^floor(n/50), tau ~ U[0.6, 1) per degradable electrode, n = actuations
    (a fraction `per_degrade` of the electrodes is degradable);
  * a droplet reaches its goal when its centre is closer than 6 to the goal centre;
  * "too close" (centres closer than 1.5 x (r_i + r_j) = 9) is the contamination
    event the MARL agents are trained to avoid (reward -0.8);
  * an episode lasts at most w + l steps.

Their agents observe only droplet / goal / other-droplet images, not electrode health.
```

Public functions and classes:

- `load()`: Download (once) and import Liang et al.'s meda.py unchanged.
- `make_env()`: Their MEDAEnv with a reproducible seed (chip degradation map + tasks).
- `task_list()`: n task sets drawn with their own generator, stored so every method gets the same.
- `set_task()`: Their reset(), but with a stored task instead of a fresh random one.
- `move_prob_map()`: Their move success probability for every droplet centre: mean health of 7 x 7.
- `CostToGo`: Expected number of steps to the goal from every droplet centre.
- `PlannerAgent`: Online planner for several droplets (no learning).
- `run_episode()`: One episode of their step() with a stored task. policy(env, obs) -> list of actions.
- `StaticRouter`: Their baseline (BaseLineRouter in meda.py): an offline route per droplet, planned
- `footprint()`: (y_min, y_max, x_min, x_max) of an h x w rectangle around centre (yc, xc), shifted
- `shaped_droplet_class()`: A subclass of their Droplet that may be a rectangle. Their class only allows squares;
- `enable_reshaping()`: Let the droplets of their env change shape. Actions 0-7 are their moves; action 8 + k
- `step_shaped()`: Their env.step() with actions in 0 .. 8 + len(SHAPES) - 1 (one per droplet).
- `shape_prob_maps()`: Move-success probability of every shape at every centre (y, x): mean health of the
- `ShapedCostToGo`: Expected steps to the goal over (shape, centre) in their simulator with reshaping.
- `ShapedPlannerAgent`: PlannerAgent over (shape, centre): the same urgency order and spacing penalty, with
- `WindowedPlanner`: Windowed prioritised planning in space and time for Liang et al.'s simulator.

### [`medaroute/liang_marl.py`](../medaroute/liang_marl.py)

```text
Retraining Liang et al.'s (ICML 2021) multi-agent RL droplet router in their own simulator.

Their code (stable-baselines 2 on TensorFlow 1) no longer installs, and no trained
models were released, so the agents are retrained here in PyTorch with their settings:
  * concurrent learning: one independent PPO learner per droplet (their default
    `--method concurrent`), all droplets acting in lock-step in the same chip;
  * their observation (w x l x 3 image: other droplets / own goal / own droplet, no
    health), their reward (+1 arrive, -0.05 closer, -0.1 otherwise, -0.8 too close),
    their 8 actions and their episode limit (w + l steps);
  * their network: three VGG blocks (2 x conv3x3 32, pool, 2 x 64, pool, 2 x 128, pool)
    with linear policy and value heads, as in their my_net.VggCnnPolicy;
  * stable-baselines PPO2 defaults: lr 2.5e-4, 128 steps per env, 4 epochs, 4
    minibatches, clip 0.2, entropy 0.01, value 0.5, gamma 0.99, GAE 0.95, grad-norm 0.5.
Differences, stated plainly: several chip copies run in parallel (N_ENVS) to make
training affordable, and episodes end together (when every droplet has arrived or
the step limit is reached) instead of each droplet getting a new task when it arrives.
The option `health=True` adds the electrode-health map as a fourth input channel
(not in their paper; used to ask whether the missing health input is the reason).
```

Public functions and classes:

- `VggPolicy`
- `observe()`: Exactly their getOneObs(i) (layer 0 other droplets, 1 own goal, 2 own droplet),
- `MARL`: Independent (concurrent) PPO learners, one per droplet, as in Liang et al.

### [`medaroute/lifetime.py`](../medaroute/lifetime.py)

```text
Chip-lifetime benchmark (Experiments 3 and 8).

A fresh chip executes a long sequence of routing tasks between a few fixed sites
(reservoirs / mixers), as a real bioassay would, and its electrodes wear out as they
are used. Every router gets the same chip and the same task sequence. Besides the
success of every task, the benchmark records how the chip degrades over time.

  run_lifetime(base_env, route, n_tasks)  ->  per-task results and wear snapshots

`route(env)` runs one task on the env (already reset, deadline set) and returns a
dict with "success"; `planner_route` and `agent_route` adapt a classical planner or
a trained agent.
```

Public functions and classes:

- `lifetime_chip()`: A fresh chip with fixed sites; seed 500 + c are Experiment 3's test chips.
- `planner_route()`
- `agent_route()`: A trained agent of Experiment 15 as a route function.
- `wear_snapshot()`: How worn the chip is. An electrode is 'dead' (blocked) below `dead` health.
- `run_lifetime()`: Run `n_tasks` tasks on a copy of `base_env` (same chip and task sequence for
- `usable_life()`: Tasks until the rolling success rate over `window` tasks first falls below
- `summarise()`

### [`medaroute/lifetime_wear.py`](../medaroute/lifetime_wear.py)

```text
Track L (lifetime wear) for the benchmark runner: the wearing chip and the four routers of
Experiment 11 (experiments/exp11_lifetime_wear.py), as package code so the runner does not
import an experiment script. Behaviour is identical to Exp 11 (tested against its stored per-job
results in tests/test_runner.py).

  simple wear: half of the electrodes decay, factor U(0.6, 1.0) every 50 actuations
  elfar wear:  D = tau ** (n / c), Elfar et al.'s measured tau, c; frontier-set moves; 3-bit sensor
```

Public functions and classes:

- `WearingChip`: Exp 11's WearingChip, with the wear model as an argument.
- `route()`: The plan of one of the four Exp 11 routers on the current chip.
- `run_chip()`: One chip's job sequence.

### [`medaroute/multi.py`](../medaroute/multi.py)

```text
Routing several shape-changing droplets at once (Experiments 12 and 13).

Two droplets must keep at least one free electrode between them (the fluidic
constraint of Keszocze et al., ASP-DAC 2017), so they never merge.

* route_sequential: plan one droplet after another (longest first); later
  droplets pay extra for passing close to earlier routes. While executing, a
  droplet waits if its next step would come too close and re-plans around the
  others after WAIT_REPLAN time steps of waiting.        (Experiment 12)
* route_joint: plan all droplets together with Conflict-Based Search (Sharon et
  al., AIJ 2015) in space and time, then execute the plan with an action
  dependency graph (Hoenig et al., ICAPS 2019 / RA-L 2019): a droplet starts a
  step only when every step of another droplet that the plan put earlier at a
  conflicting place has finished. This keeps the plan's order even when moves
  fail and take longer than planned.                     (Experiment 13)

Time in the joint plan is the expected time of a step, ceil(duration / p).
```

Public functions and classes:

- `rect()`
- `bbox()`
- `rects_close()`
- `too_close()`
- `zone_mask()`
- `overlap_table()`
- `sample_task()`
- `route_sequential()`
- `cost_to_go()`: Exact single-droplet cost-to-go to `goal` for every state (reverse
- `low_level()`: Space-time A* for one droplet under constraints [(rect, a, b)]: the
- `cbs()`: Conflict-Based Search. Returns (timed steps per droplet, sum of costs,
- `execute_joint()`: Execute a joint plan with an action dependency graph (Hoenig et al. 2019).

### [`medaroute/reshape9.py`](../medaroute/reshape9.py)

```text
Track R (reshaping under blockage) for the benchmark runner: Experiment 9's chip, planner and
executor (experiments/exp9_reshaping.py) as package code. A 3x3 droplet may reshape to 2x4 or 4x2
(one time step, success = mean health of the new footprint); moves succeed with the mean health
under the current footprint; no wear within a task. Tested against Exp 9's stored results.
```

Public functions and classes:

- `Chip`
- `plan()`
- `execute()`: Returns (arrived, time). A failed move or reshape is retried; success iff done by `budget`.

### [`medaroute/rl.py`](../medaroute/rl.py)

```text
Reinforcement-learning building blocks for the health-aware imitation agent (Experiment 15).

* SmallCNN           : 3-layer CNN feature extractor for small chips
* RoutingTask        : Gymnasium wrapper; every episode is a new chip and task, the step limit
                       is `slack` x the shortest path, with optional extra observation channels,
                       a health-based reward term and a curriculum hook
* add_channels       : the extra observation channels
      "time" : fraction of the step budget left (lets the agent know the deadline)
      "prob" : move-success probability at every droplet centre (mean health under the droplet)
      "cost" : health-aware A*'s cost-to-go to the goal (expected cycles, scaled to [0, 1])
* imitate            : behaviour cloning + DAgger from a classical router (warm start for PPO)
* CurriculumCallback : raises the chip difficulty from easy to the target during training
* run_agent          : run a trained model on an environment (closed loop)

The observation always starts with the environment's own channels (droplet, goal, blocked,
and electrode health when observe_health=True); the extra channels are appended after them.
```

Public functions and classes:

- `SmallCNN`: 3 conv layers (3x3, padding 1) -> linear. Works on small grids,
- `CostCache`: Health-aware cost-to-go for the current goal, recomputed only when health changes.
- `add_channels()`: Append the requested feature channels to the environment's observation.
- `RoutingTask`: One episode = a new chip and task. The step limit is `slack` x the shortest path,
- `CurriculumCallback`: Raise the environments' difficulty linearly from `start` to 1 over the first
- `BestCheckpoint`: Score the policy with `score_fn(model)` (on validation chips, never the test chips)
- `expert_mask()`: Boolean mask of the expert's optimal actions: every valid move to a neighbour with
- `collect_expert()`: Label states with the classical router's optimal actions (health-aware A* or plain
- `pretrain_bc()`: Supervised pre-training in two stages, so that PPO fine-tuning starts from a working
- `imitate()`: Behaviour cloning on expert episodes, then DAgger rounds: the learner drives, the
- `run_agent()`: Run the model on `env` (already reset, with max_steps set) until the episode ends.

### [`medaroute/rl_multi.py`](../medaroute/rl_multi.py)

```text
A learned controller on top of the joint plan for several droplets (Experiment 20).

The joint planner (Conflict-Based Search + action dependency graph, Experiment 13)
optimises the *sum of expected* routing times. The real goal is different: every
droplet must arrive before the deadline, and moves fail at random. Solving that
exactly is intractable (joint state of all droplets x time x outcomes), so this is
where a learned policy has a structural chance to beat the planner.

The controller runs the joint plan as Experiment 13 does. Whenever a droplet
cannot simply continue (the plan says wait for another droplet, its next planned
move is physically blocked, or the move has just failed twice in a row) the policy
chooses one of five options:
  0 take the planned next move now (only if it is physically free)
  1 wait one time step
  2-4 one of the three best other moves/reshapes by the droplet's own health- and
      time-aware cost-to-go (the droplet then leaves the joint plan and follows its
      own cost-to-go; the others no longer wait for it)
Choosing 0 when the plan allows it and 1 otherwise reproduces Experiment 13 exactly,
so the policy is warm-started from that and PPO then optimises the real reward
(1 if every droplet arrives within the deadline).
```

Public functions and classes:

- `Task`: A chip, droplets, deadline, the joint plan and every droplet's cost-to-go.
- `run_episode()`: Execute the task. policy(features, mask) -> action. record: list collecting
- `features()`
- `planner_policy()`: Experiment 13's behaviour: follow the plan when it allows it, else wait.
- `candidate_plans()`: The CBS plan plus prioritised space-time plans in up to `max_orders` droplet orders
- `plan_features()`: Features of one joint plan, for the learned plan selector.

### [`medaroute/routers.py`](../medaroute/routers.py)

```text
Classical baseline routers for the MEDA environment.

* astar        : plain A*; every move costs 1 (ignores electrode health)
* health_astar : health-aware A*; leaving a position costs 1 / p, where p is
                 the move-success probability there. Since failed moves are
                 retried, 1 / p is the expected number of actuation cycles
                 needed, so the planner minimises expected routing time.

* wear_astar   : wear-aware A* (see make_wear_astar); also charges each position
                 for the electrode wear the droplet will cause there, estimated from
                 the actuation counts and the observed health

All use the Chebyshev distance as heuristic, which is admissible for
8-directional moves with cost >= 1.
```

Public functions and classes:

- `astar()`
- `health_astar()`
- `footprint_mean()`: Mean of `arr` under the droplet for every droplet centre (NaN where invalid).
- `estimate_decay()`: Per-electrode decay factor estimated from what the controller observes.
- `wear_cost_map()`: Cost of leaving each position: expected cycles there (1 / p) times
- `expected_cycles()`: Expected actuation cycles to execute `path` from `start` (retrying failed moves).
- `make_wear_astar()`: Wear-aware A*: minimises expected time plus lam x expected electrode wear.
- `run_router()`: Plan once on the current chip state, then execute on the environment.
- `cost_to_go()`: Expected actuation cycles from every droplet centre to `goal` (default: env.goal),
- `greedy_action()`: Action towards the valid neighbour with the lowest cost-to-go (None if no route).
- `deadline_optimal()`: Exact dynamic programme for the policy that maximises the probability of reaching
- `run_deadline_optimal()`: Execute the deadline-optimal policy for the env's step budget (env.max_steps).

### [`medaroute/runner.py`](../medaroute/runner.py)

```text
Benchmark runner (backlog Q2): run routers on the frozen task sets (medaroute/tasksets.py) and
write the long results format of medaroute/scoring.py:

    track, setting, task, router, ok, t, T

  ok  1 if the droplet(s) arrived within the eventual budget (10 T)
  t   finishing time (time steps)
  T   the task's least time (B: least steps of the 3x3 droplet; M: least time of the slowest droplet)

Each task is run ONCE with the eventual budget; the on-time flag is computed by the scorer from t
and T, so one run serves every deadline rule (the routers here plan once and do not look at the
deadline, so the run up to the deadline is the same as a run with the deadline as budget).

Router interfaces (v0):
  track B, R  planner(env, start, goal) -> list of actions (medaroute.routers.ROUTERS style); the
              runner executes it with medaroute.routers.run_router on a copy of the task's env
  track M     route(chip, S, G, budget, rng) -> (all arrived, finishing time), as
              medaroute.multi.route_sequential (see M_ROUTERS)

    python -m medaroute.runner --track B --settings soft_b0.30 --out results.csv
```

Public functions and classes:

- `b_routers()`
- `b_env()`: The Gymnasium environment (medaroute.blockage.BlockageEnv) of frozen task k of a track-B
- `run_B()`
- `run_B_agents()`: Learned step-by-step agents (Stable-Baselines3 PPO, Exp 7) on a frozen track-B setting: the
- `run_R()`: Exp 9's four routers (medaroute.reshape9) on a frozen R task set; one run per task with the
- `m_routers()`: The four Exp 24 reference routers, named as in Exp 24.
- `run_M()`
- `run_LG()`: Track LG: Liang et al.'s meda-env (unchanged), one chip, its frozen games in order (the chip
- `run_seq()`: One chip of a sequence track (D, S or L): the policy routes the chip's whole job list in order.
- `run_sequence()`: All (setting, policy, chip) runs of a sequence track -> the job file and chip-end file of
- `run_ML()`: The Exp 24 reference routers on the large multi-droplet tasks (4 droplets on 30x30, 3 on
- `exp20_joint_baseline()`: Exp 20's 'Joint plan (Exp 13)' test value of frozen ML task j: mean success over its 8 test
- `run()`: Track M is split into chunks of `chunk` tasks so slow settings do not hold up the pool.
- `main()`

### [`medaroute/scoring.py`](../medaroute/scoring.py)

```text
Scoring for the MEDA routing benchmark (backlog item P2; definitions in docs/research/benchmark_metrics.md).

Input: a results file in the benchmark's long format, one row per (setting, task, router):

    track, setting, task, router, ok, t, T      (+ optional: violations, reads, decision_ms)

  ok   1 if every droplet arrived within the eventual budget (10 x T), else 0
  t    finishing time of the last droplet (time steps); ignored when ok = 0
  T    least possible time of the task on a fresh chip (the deadline reference)

Metrics (per setting and router; a "setting" is one track configuration, e.g. "k3_b0.4"):
  on_time      share of tasks with ok = 1 and t <= ceil(slack * T)  (v1.0 rule, decided in P2c);
               rule="<" gives t < ceil(slack * T), the rule of the multi-droplet harness (Exps 12-24).
               Exp 6 (track B) used "<=" (its env counts arrival on the last allowed step).
  eventual     share of tasks with ok = 1
  paired time  geometric mean of t_router / t_ref over tasks BOTH routers solved (ok = 1); < 1 is faster
  CIs          95 % paired bootstrap over tasks (stratified by setting for pooled numbers),
               on the difference router - reference, with the same resampled tasks for both

    python -m medaroute.scoring results.csv --ref "Joint planning" --slack 2.0 [--tiers tiers.csv]
```

Public functions and classes:

- `load()`: Read a long-format results file -> {setting: {router: dict(task=..., ok=..., t=..., T=...)}}.
- `wide_to_long()`: Convert Experiment 24's per_task.csv (one column pair per router) to the long format.
- `on_time()`: Per-task 0/1: solved and finished by ceil(slack * T) (rule "<="; v1.0) or before it
- `eventual()`
- `paired_ratio()`: t_router / t_ref per task, only on tasks both solved (NaN elsewhere).
- `bootstrap_diff()`: Stratified paired bootstrap.
- `tiers_from_results()`: Tier of each setting by the rule of benchmark_spec.md section 4 (best router in this file).
- `load_tiers()`
- `score()`: Per-setting table and the leaderboard (headline = medium + hard on-time; stress = eventual).
- `fmt_ci()`
- `main()`

### [`medaroute/sensing.py`](../medaroute/sensing.py)

```text
Sensing-aware droplet routing on degrading MEDA biochips (Experiment 17).

Why: health-aware MEDA routers (Elfar et al., DATE 2021; DATE 2022; IEEE TCAD 2023)
read the b-bit health of every microelectrode, per routing job or per step. But a
health read charges and discharges the electrode, and Liang et al. (IEEE TCAD 2020)
found that sensing makes up to 94% of all microelectrode charging on a MEDA chip.
Elfar et al. also note that the degradation parameters are "generally unknown".
This module models that cost and routes with a *belief* about every electrode's
wear rate, sensing only where a reading can change the route.

Model (Elfar et al.):
  * health of electrode i after n_i charge cycles: D_i = tau_i ** (n_i / c_i)
    = exp(-lam_i * n_i), lam_i = -ln(tau_i) / c_i, tau ~ U(0.5, 0.7), c ~ U(500, 800)
  * sudden faults (Elfar et al., DATE 2021): an electrode fails (D = 0) with a small
    hazard per charge cycle
  * a move succeeds with probability = mean health of its frontier set; a diagonal
    move needs both frontier sets; a reshape uses the electrodes it adds
  * a b-bit health read returns floor(2**b * D) (capped at 2**b - 1)
  * every attempt of a step actuates the target footprint for `dur` cycles; every
    health read of an electrode adds `omega` charge cycles to it (omega = 1: a read
    charges the electrode like one actuation cycle, as counted by Liang et al.)

The controller knows every n_i (it issues all actuations and reads) but not lam_i
or which electrodes have failed. Its belief per electrode is a distribution over K
equal-prior-mass bins of lam plus a 'failed' state, updated
  * by health reads (likelihood of the quantised reading), and
  * by move outcomes (assumed-density filtering: each frontier electrode's
    likelihood with the other electrodes of the set at their expected health), and
  * by the fault hazard as charge cycles accumulate (prediction step).

Sensing policies decide which electrodes to read before and during a job; the
router is the expected-time reshaping A* of medaroute.shapes on the belief mean.
```

Public functions and classes:

- `graph()`
- `lambda_bins()`: K equal-mass bins of lam = -ln(tau)/c under the published parameter ranges;
- `TrueChip`: Ground truth: per-electrode wear rate, charge counts and fault times.
- `Belief`: Per-electrode distribution over K wear-rate bins (x A initial-health levels
- `frontier_sets()`: Index arrays (ys, xs) of the frontier set(s) of step u -> v (FrontierChip model).
- `model_chip()`
- `sensitivity_scores()`: First-order change of the plan's expected time E = sum d/p per unit of
- `Router`: One routing method = sensing policy + planner (shared code).
- `model_chip_footprint()`
- `run_job()`: Route one droplet from s to g. Returns (met deadline, delivered, time).

### [`medaroute/seq_scoring.py`](../medaroute/seq_scoring.py)

```text
Scoring for the benchmark's SEQUENCE tracks L, S, D, A (backlog item P2b; definitions in
docs/research/benchmark_metrics.md, section "Sequence tracks").

In a sequence track one chip runs a whole job list and wears as it goes, so the unit of
replication is the CHIP, not the job: jobs on one chip are not independent. All CIs here are
paired bootstrap over chips (stratified by setting when settings are pooled).

Input 1, the job file (long format, one row per setting, chip, router, job):

    track, setting, chip, router, job, ok, got, t, reads

  ok     1 if the job met its deadline (the router's harness decides; stored, not recomputed)
  got    1 if the droplet was delivered at all within the eventual budget ("" if not recorded)
  t      routing time of the job ("" if not recorded)
  reads  electrode health reads spent during this job (0 for routers that never read)

Input 2 (optional), the chip-end file, one row per setting, chip, router:

    track, setting, chip, router, dead

  dead   electrodes with health < 0.1 at the end of the sequence

Per-chip metrics (then averaged over chips):
  on_time       share of jobs with ok = 1
  eventual      share of jobs with got = 1
  first_fail    jobs before the first job with ok = 0 (the whole sequence if none)
  life          usable life: jobs until the rolling share of ok = 1 over `window` jobs first
                drops below `level` (the whole sequence if never); default window 50, level 0.5
  late_on_time  share of ok = 1 over the last third of the sequence (how a worn chip is used)
  reads_per_job health reads per job (sensing cost; one read = one electrode)
  dead          dead electrodes at the end (from the chip-end file)

    python -m medaroute.seq_scoring jobs.csv --ref ours [--end end.csv] [--out prefix]
```

Public functions and classes:

- `load()`: -> {setting: {router: {chip: dict(ok, got, t, reads arrays, dead)}}}; checks the pairing.
- `paired_chips()`: Chips both routers ran in setting s, with the same job count (refuses a mismatch).
- `first_fail()`
- `usable_life()`: Jobs until the rolling share of ok over `window` jobs first drops below `level`
- `chip_metrics()`
- `bootstrap_chips()`: groups: list of (a, b) per setting, arrays over the paired chips. Point and 95 % CI of
- `score()`: Per-setting table (means over chips) and a pooled table vs the reference router.
- `exp17_to_long()`: Experiment 17/18-style folders: <root>/<tag>/chipNN_<policy>.npz with met, got, time,
- `exp11_to_long()`: Experiment 11 folders (results/lifetime_wear*): chipN.csv (one row per method, in the
- `fmt()`
- `main()`

### [`medaroute/shapes.py`](../medaroute/shapes.py)

```text
Volume-preserving droplet reshaping with a shape-dependent speed, on a chip
whose electrodes have a health in [0, 1] (0 = blocked).

Models taken from the MEDA literature:
  * shapes: a droplet keeps its volume (number of electrodes covered),
    w * h = V, with the aspect ratio limited to 3 (Keszocze et al., ASP-DAC 2017,
    restrict shapes to a library because the volume does not change);
    V = 12 gives 3x4, 4x3, 2x6, 6x2
  * one step: every edge of the droplet's rectangle moves by at most one
    electrode (Keszocze et al. 2017, constraint (1)), so a step is a move in one
    of 8 directions or a reshape (which may also shift the droplet by one)
  * speed (Shiro et al., IEEE Access 2022; Biosensors 2025, formula 10): the speed
    is proportional to the number of electrodes on the droplet's leading edge and
    inversely proportional to its volume, so a horizontal move takes w time steps,
    a vertical move h, a diagonal move max(w, h). A reshape is charged max(w', h')
    of the new shape (a conservative choice: the papers' morph formula is ambiguous).
  * reliability (this repository / Elfar et al.): an attempted move succeeds with
    probability = mean health of the electrodes under the droplet (a reshape: under
    the new footprint); a failed attempt costs its full duration and is retried.

States are (y, x, s): top-left corner and shape index into chip.shapes (h, w).
```

Public functions and classes:

- `shape_library()`
- `ShapeChip`
- `FrontierChip`: The MEDA model of Elfar et al. (DATE 2021, TCAD 2022; DATE 2022):
- `elfar_degradation()`: Per-electrode degradation parameters measured by Elfar et al. (DATE 2022).
- `plan()`: Least-cost route from start to goal state. extra(state) adds a per-step
- `execute()`: Run a plan; a failed attempt costs its duration and is retried.

### [`medaroute/tasksets.py`](../medaroute/tasksets.py)

```text
Frozen, versioned benchmark task sets (backlog Q1), v1.0.

A task set is one (track, setting): a list of tasks, each a chip plus droplet starts and goals.
The task files hold the SEEDS, the starts and goals and the least time per task, plus a SHA-256
fingerprint of the full chip arrays (health, blocked) the generator makes from those seeds. The
chip arrays themselves are not stored (worn chips are float maps: 300 tasks x 900 cells x 9
levels x 3 sub-tracks would be ~60 MB); `load(..., chips=True)` regenerates them and refuses to
return them if the fingerprint differs, so any change in the generator code is caught.

Generators are the ones of the experiments whose numbers the benchmark reproduces:
  B  (blockage sweep)       Exp 6:  BlockageEnv(b, mode, worn), reset(seed = 100000 * li + j),
                                    30x30, plus soft12 = Exp 6's 12x12 soft setting (Exp 7's PPO tasks)
                                    tasks without a start (pos None) are skipped, as in Exp 6
  R  (reshaping, blockage)  Exp 9:  make_chip(b, seed = 900000 + 10000 * li + i), and the least
                                    steps of a reshaping droplet from Exp 9's planner (both copied
                                    below: Exp 9 runs its sweep on import); -1 = goal unreachable
  M  (multi-droplet)        Exp 12/13: seed = 7000000 + 100000 k + 1000 * round(100 b) + i
  D  (hidden defects)       Exp 18: per chip c: sites and job list from seed 10000 + c, chip from
                                    20000 + c, move dice 30000 + c, router 40000 + c
  S  (sensing cost)         Exp 17: the same sites / job lists as D; chip TrueChip(seed 20000 + c)
                                    with the pcb or sim wear parameters
  ML (multi-droplet, large) Exp 20 test tasks: k4 on 30x30 and k3 on 40x40, b = 0.2-0.4, i = 0-99;
                                    seed as M (+ 10000000 * size when size != 30); chips where the
                                    droplets cannot be placed are skipped, as in Exp 20
  LG (Liang meda-env)       Exp 21: make_env(30, 60, n, degrade, seed = chip), task_list(env, 2000,
                                    chip), chips 0-4; needs data/liang_meda_env/meda.py
  L  (lifetime wear)        Exp 11: sites from Exp 11's own make_ports (seed 10000 + c, sep 8),
                                    chip WearingChip(seed 20000 + c), chips 2-11
Sequence tracks (D, S, L) store the least time of every job on a FRESH chip twice: T_r3 with the
volume-12 library of max aspect ratio 3 (the Exp 11 / 17 / 18 deadline) and T_r2 with Elfar's 2:1
library (3x4, 4x3 only), the v1.0 deadline (Exp 26: the deadline moves with the library).
Index: benchmark/tasks/v1.0/manifest.json (one entry per file, with its own SHA-256).

    from medaroute import tasksets
    ts = tasksets.load("B", "soft_b0.30")             # checks the file checksum
    ts = tasksets.load("B", "soft_b0.30", chips=True) # + regenerates and checks the chips
```

Public functions and classes:

- `gen_B()`: Exp 6 tasks of level index li: yields (seed, env) for the first n chips with a task.
- `build_B()`
- `chips_B()`
- `build_R()`
- `chips_R()`
- `build_ML()`: Exp 20 test tasks (experiments/exp20_rl_multi.py _build_one).
- `chips_ML()`
- `build_LG()`
- `chips_LG()`
- `build_M()`
- `chips_M()`
- `build_D()`
- `build_S()`
- `chips_S()`
- `build_L()`
- `chips_L()`
- `settings()`: Every (track, setting name, builder kwargs) of v1.0.
- `path_of()`
- `save()`
- `manifest()`
- `regenerate_chips()`: The chip arrays of a task set, regenerated from its seeds (d = the loaded file).
- `load()`: The task set as a dict; checks the file against the manifest and, with chips=True,

## Library: `medabench/`

### [`medabench/__init__.py`](../medabench/__init__.py)

```text
MEDA routing benchmark.

One place to compare droplet routers for MEDA biochips on the same chips,
tasks and metrics. A router is a class with a `plan` method (or a `route`
method for routers that act online); register it, then score it on any track.
Multi-droplet routers subclass MultiRouter (medabench/multi.py).

    python -m medabench.score --router my-router --track blockage-soft

See docs/benchmark.md.
```

### [`medabench/api.py`](../medabench/api.py)

```text
The router interface every benchmark entry implements.
```

Public functions and classes:

- `RouteResult`
- `ChipView`: What a controller can know about the chip: the layout, the droplet
- `step_duration()`: Time steps a move or reshape takes (shape-dependent speed, Shiro et al. 2022; unit=True: 1).
- `legal_step()`: One step: every edge of the droplet's rectangle moves by at most one electrode.
- `Actuator`: Runs moves on the real chip for a router. Each attempt costs its duration
- `Router`: Base class for a benchmark router.
- `run_task()`: Score one routing task: the same executor and random numbers for every router.

### [`medabench/bioassay.py`](../medabench/bioassay.py)

```text
Bioassay tracks: published bioassays run again and again on one degrading chip.

The bioassays are the sequencing graphs distributed with the UCR DMFB static
synthesis simulator (MFSimStatic, github.com/UCRMicrofluidics), the standard
benchmarks of DMFB and MEDA synthesis papers. They are downloaded into
data/assays/ on first use (academic non-commercial licence; not redistributed).

Synthesis is fixed and the same for every router (Experiment 14): one reservoir
per fluid on the chip edge, 4 mixer and 2 detector sites inside, one output port;
operations run in graph order, one droplet transport at a time. Mixing and
detecting take 5 time steps and wear the module electrodes. Every transport is
one single-droplet routing task for the router under test, on Elfar et al.'s
degradation model with a 3-bit health sensor; the chip wears with every attempt.

A run succeeds if it finishes within 1.5x its ideal time (every transport at its
least possible time on a fresh chip, plus operation times); a transport that
cannot finish within 10x its least time aborts the run.
```

Public functions and classes:

- `assay_file()`
- `load_dag()`: Parse an MFSimStatic DAG file: NODE (id, TYPE, ...) and EDGE (from, to).
- `layout()`: Reservoirs spread along the chip edge, modules on an inner grid (width: a rectangular chip, Exp 187).
- `ElfarChip`: A chip on Elfar et al.'s degradation model that wears with use.
- `SimpleAssayChip`: A chip on the mean-health model that wears with use (Experiment 262): track L-simple's wear (half of the
- `run_assay()`: Execute the bioassay once. transport_fn(src, dst, T) routes one droplet
- `ideal_time()`: Least possible time of one run on a fresh chip: transports at their least
- `run_router_assay()`: One run of the bioassay with `router` doing every transport.

### [`medabench/learned.py`](../medabench/learned.py)

```text
Learned routers from the literature, rebuilt from their papers and retrained here.

Neither paper released code or trained models, so both are reimplemented from the
text. Every detail a paper leaves out is filled with a stated default (docs/benchmark.md,
"Learned routers"). Both are trained on their *own* paper's chip distribution, never
on the benchmark tracks, and only at the benchmark's 30 x 30 scale on CPU.

  elfar2023  Elfar, Liang, Chakrabarty, Pajic, "Adaptive droplet routing for MEDA
             biochips via deep reinforcement learning", IEEE TCAD 2023.
             Single droplet. Observes the sensed health map (masked to the chip),
             the droplet and the goal; 8 directions, each a multi-step move of up to
             the droplet's reliable distance, capped so it does not pass the goal;
             reward = progress + goal bonus + invalid-action penalty; PPO.
  liang2021  Liang, Elfar, Chakrabarty, Pajic, "Parallel droplet control in MEDA
             biochips using multi-agent reinforcement learning", ICML 2021.
             Several droplets, one shared (parameter-sharing) policy, each droplet
             acting on its own view: itself, its goal, the other droplets (no health
             map); 8 one-electrode moves; reward +1 goal, -0.05 closer, -0.1
             otherwise, -0.8 for coming too close to another droplet; PPO.

Inference never sees the true degradation: only the ChipView, like every router.
The trained weights are in medabench/models/; experiments/train_rl_baselines.py
retrains them.
```

Public functions and classes:

- `make_cnn()`: The CNN feature extractor (neither paper's layer table survives in the
- `policy_kwargs()`
- `Policy`: A trained policy loaded for inference (CPU, one thread, deterministic).
- `elfar_obs()`: 3 x 30 x 30: health masked to the chip's hazard bounds, droplet, goal.
- `elfar_reach()`: Electrodes a multi-step action moves: up to the droplet's reliable distance
- `ElfarEnv`: Training environment on Elfar et al.'s chip distribution: Elfar degradation
- `Elfar2023`
- `ElfarTimeEnv`: ElfarEnv with one change to the reward: every electrode move the action attempts costs
- `Elfar2023Time`: Not a published router: Elfar 2023's network, observation and actions, trained with a reward
- `liang_obs()`: 3 x 30 x 30: this droplet, its goal, the other droplets (where they are and
- `LiangEnv`: Training environment on Liang et al.'s chip distribution: every electrode has
- `Liang2021`
- `health_channel()`: 1 x 30 x 30: the health the router sees, 0 outside the chip.
- `LiangHealthEnv`: LiangEnv plus two changes, so that a health map can be learned and is worth reading: the policy
- `Liang2021Health`: Not a published router: Liang 2021's shared policy with a health-map channel, trained on chips

### [`medabench/multi.py`](../medabench/multi.py)

```text
Several droplets on one chip: the common executor and the multi-droplet routers.

Droplets move on a common clock. Each time step the executor first finishes the
attempts that are due (in droplet order, drawing one random number each from the
task's stream), then asks the router which droplets start a step. A step takes
its shape-dependent duration and succeeds with the true success probability.

Two droplets must keep at least one free electrode between them (the fluidic
constraint of Keszocze et al., ASP-DAC 2017), or they merge. The executor checks
every step a router starts against the other droplets' footprints and the
footprints they are moving into; a step that would merge two droplets fails the
task on the spot. Waiting, re-planning and the order between droplets are the
router's job.
```

Public functions and classes:

- `MultiActuator`: Runs the droplets' steps on the real chip, the same for every router.
- `MultiRouter`: Base class for a router that moves several droplets at once.
- `run_multi()`: Score one multi-droplet task. Returns (every droplet delivered, time,
- `SeqHealthAStar`
- `SeqShiro2022`
- `SeqHVReshaping`
- `JointHVReshaping`: Joint planning (Experiment 13): Conflict-Based Search in space and time
- `JointOnTime`: Joint planning that chooses its plan for the deadline: candidates are the CBS plan and prioritised
- `JointOnTimeRollout`: joint-on-time, but the best few candidate plans (by exact value) are compared by simulating their
- `JointOnTimeWide`: joint-on-time with candidates built under three step costs (expected time, time, health) (Experiment 71).
- `JointOnTimeReplan`: joint-on-time that also re-plans (with the same deadline-aware choice, for the time left) once a droplet
- `JointFixedShape`: Joint planning with the droplets' shape fixed (CBS + ADG, health- and velocity-aware cost, no reshapes):
- `JointTimeOnly`: Joint planning with reshaping but the time-only step cost (health ignored when planning): the ablation that
- `JointHealthOnly`: Joint planning with reshaping and the health-only step cost 1 / p (speed ignored): the ablation that isolates
- `JointOnTimeSerial`: joint-on-time that, when CBS finds no joint plan, moves the droplets one at a time with the others parked
- `JointOnTimeFast`: joint-on-time with a CBS limit of 5 nodes (Experiments 94-98): the fast setting of the deadline-aware
- `JointNodes5Midpoint`: Joint planning with a 5-node CBS limit, planning on the bin-midpoint health estimate of a b-bit sensor
- `JointOnTimeFastMidpoint`: joint-on-time-fast planning (and computing on-time values) on the bin-midpoint estimate of a b-bit sensor
- `JointOnTimeFastCalibrated`: joint-on-time-fast planning on the sensed health shifted by one chip-wide offset d, estimated from the

### [`medabench/registry.py`](../medabench/registry.py)

```text
Router registry: `@register` a Router subclass, then score it by name.
```

Public functions and classes:

- `register()`
- `get_router()`
- `available_routers()`: Registered router names; kind "single" or "multi" keeps only routers of that kind.

### [`medabench/routers.py`](../medabench/routers.py)

```text
Built-in routers. Each is the exact optimum of its own step cost, found with
A* over (position, shape) states (medaroute/shapes.py).
```

Public functions and classes:

- `AStar`
- `HealthAStar`
- `Keszocze2017`
- `Shiro2022`
- `HealthVelocityReshaping`
- `AblTimeFixed`
- `AblHealthTimeFixed`
- `AblHealthReshape`
- `AblHealthReshapeTB`
- `HVPickOnTime`: Ours plus a deadline-aware choice among candidate routes: plans under several step costs (expected time, two
- `HVAdaptive`: Ours, re-choosing the route after every failed step for the time left: at the start and after each failure,
- `HVReshapingMidpoint`: Our router, planning on the expected health within each sensor bin instead of its lower edge.
- `HealthAStarMidpoint`: Health-aware A* (fixed shape, step cost 1 / p) with the same bin-midpoint estimate (Experiment 49).
- `DeadlineDP`: The policy that maximises the probability of arriving on time, by dynamic programming over
- `HVReshapingShiroModel`: Our router planning with Shiro et al.'s shape-dependent speed whatever the chip's real speed is,
- `HVCatchUp`: Our router with one deadline rule: before each step, if the expected time of the rest of the current route
- `DeadlineDPMidpoint`: deadline-dp planning on the bin-midpoint health estimate of a b-bit sensor (Experiment 80, after Exp 49).
- `HVCalibrated`: Our router with an online correction of a constant sensor offset. It plans on the reading r shifted by d
- `HVCalibratedChip`: hv-calibrated with the offset estimate carried across the tasks of a chip (Experiment 148).
- `HealthAStarCalibratedChip`: Health-aware A* (fixed shape, step cost 1 / p) with the same per-chip sensor-offset estimate (Experiment 157).
- `HVKnownOffset`: Ours told the sensor's true offset: plans on the reading + 0.25, the bias of the -bm25 tracks. An upper bound
- `HVCalibrated2`: hv-calibrated-chip with a second parameter: the move model's exponent k. Planning and the likelihood use
- `HVFailAware`: Our router that stops trusting the sensor where moves keep failing. When the same move has failed n times
- `HVDefectPosterior`: Our router with a per-electrode belief that an electrode is a defect the sensor misses (Experiment 160).
- `HVDefectPosteriorChip`: hv-defect-posterior with the belief kept across the tasks of a chip (Experiment 161).

### [`medabench/score.py`](../medabench/score.py)

```text
Score routers on benchmark tracks and build the results table.

  python -m medabench.score --router hv-reshaping --track blockage-soft
  python -m medabench.score --router joint-hv-reshaping --track multi-droplet --jobs 4
  python -m medabench.score --router all --track all --quick     # smoke run
  python -m medabench.score --table                               # docs/benchmark_results.md
  python -m medabench.score --list

Results go to results/benchmark/<track>/<router>.json (summary) and .npz (per task).
A --quick run uses the first tasks of each track only; it is marked as such and
left out of the results table.
```

Public functions and classes:

- `wilson()`: 95% Wilson interval for k successes out of n.
- `load_manifest()`
- `check()`
- `score_single()`
- `score_lifetime()`
- `score_multi()`
- `score_bioassay()`
- `git_commit()`
- `score()`
- `freeze()`: Write the task fingerprints of a track (maintainers only).
- `table()`
- `main()`

### [`medabench/tracks.py`](../medabench/tracks.py)

```text
Benchmark tracks: how each chip and task is generated, from fixed seeds.

The generators reproduce the repository's experiments exactly, so the built-in
routers' benchmark scores equal the published experiment results:

  blockage-*      Experiment 10 (single droplet, blockage sweep, seed offset 0)
  lifetime-*      Experiment 11 (one chip wears out over 1,000 back-to-back tasks)
  multi-droplet   Experiments 12 and 13 (2 or 3 droplets at once on a blockage chip)
  bioassay-*      Experiment 14 (published bioassays run again and again on one chip)

Every generated task is fingerprinted in medabench/tasks/<track>.json, and the
scorer refuses to run if a generator no longer reproduces those fingerprints.
```

Public functions and classes:

- `shapes_and_base()`: The droplet's shape library and the index of its start shape (the squarest h <= w shape:
- `Track`
- `get_track()`
- `single_seed()`
- `make_single()`: One task of a blockage track: (chip, start, goal, deadline budget, delivery budget, seed, fingerprint).
- `WearingChip`: A chip that wears with use (Experiment 11).
- `make_ports()`
- `make_lifetime()`: A wearing chip, its 6 sites, the task order and the executor's random numbers.
- `multi_seed()`
- `make_multi()`: One task of the multi-droplet track: (chip, starts, goals, deadline budget,
- `make_bioassay()`: A fresh wearing chip for a bioassay track, the executor's random numbers,

## Scripts: `experiments/`

- [`build_leaderboard_v1.py`](../experiments/build_leaderboard_v1.py): Build the v1.0 leaderboard page (benchmark/LEADERBOARD.md) from the scored files of the runner
- [`build_tasksets_v1.py`](../experiments/build_tasksets_v1.py): Build the frozen benchmark task sets v1.0 (backlog Q1) and their manifest.
- [`check_frozen_tasks.py`](../experiments/check_frozen_tasks.py): Maintainer check: every frozen track (medabench/tasks/*.json) still builds the same tasks. Rebuilds the first and the
- [`exp100_holm.py`](../experiments/exp100_holm.py): Experiment 100: family-wise error control for the v1.0 leaderboard claims. For V-soft, V-hard (slack 1.5) and M
- [`exp101_per_setting.py`](../experiments/exp101_per_setting.py): Experiment 101: does ours win in every headline setting, not just on average? For the six boards of Exp 100, the
- [`exp102_sequence_tests.py`](../experiments/exp102_sequence_tests.py): Experiment 102: the chip-life tracks L-simple and L-elfar, ours against every other router, chip by chip: mean
- [`exp103_wear_rate.py`](../experiments/exp103_wear_rate.py): Experiment 103: the chip-life lead under faster and slower wear. L-elfar with Elfar's per-electrode c multiplied by
- [`exp105_stale_health.py`](../experiments/exp105_stale_health.py): Experiment 105: how often must the chip's health be read? L-elfar (3-bit sensor), with the router's health map
- [`exp106_tier_choice.py`](../experiments/exp106_tier_choice.py): Experiment 106: do the headline gains depend on how the headline settings are chosen? v1.0 picks medium and hard
- [`exp107_m_hard_elfar_b1.py`](../experiments/exp107_m_hard_elfar_b1.py): Experiment 107: M-hard under the frontier move model with a 1-bit health sensor (track M-hard-elfar-b1), one die, fast routers (headline settings of M-hard:
- [`exp108_m_hard_b1_midpoint.py`](../experiments/exp108_m_hard_b1_midpoint.py): Experiment 108: joint planning on the bin-midpoint estimate of the 1-bit sensor (track M-hard-elfar-b1), 3 dice per task (headline settings of M-hard:
- [`exp109_large_chip.py`](../experiments/exp109_large_chip.py): Experiment 109: a 60 x 60 chip with 8 droplets (track M-k4's construction with size 60 and k = 8; 30 and 50 %
- [`exp109_summary.py`](../experiments/exp109_summary.py): Experiment 109 summary: sequential routers from results/large_chip/jobs.jsonl, joint planning from
- [`exp10_published_baselines.py`](../experiments/exp10_published_baselines.py): Experiment 10 - Health-aware reshaping vs published MEDA routers, with a
- [`exp111_where_wear_goes.py`](../experiments/exp111_where_wear_goes.py): Experiment 111: where the wear goes over a chip's life. From the stored L-elfar and L-simple results (10 chips x
- [`exp112_m_hard_elfar_fast.py`](../experiments/exp112_m_hard_elfar_fast.py): Experiment 112: the fast routers on M-hard-elfar (frontier model, 3-bit sensor), one die (headline settings of M-hard:
- [`exp113_on_time_midpoint.py`](../experiments/exp113_on_time_midpoint.py): Experiment 113: the deadline-aware plan choice on the midpoint reading. joint-on-time-fast-mid on M-hard-elfar
- [`exp114_on_time_mid_dice.py`](../experiments/exp114_on_time_mid_dice.py): Experiment 114: Exp 113's 1-bit result with 3 dice per task: joint-on-time-fast-mid on M-hard-elfar-b1 against
- [`exp115_m_hard_r.py`](../experiments/exp115_m_hard_r.py): Experiment 115: track M-hard-r (v1.1 proposal 9): M-hard with only routable tasks (a task where some droplet's goal
- [`exp116_m_hard_r2.py`](../experiments/exp116_m_hard_r2.py): Experiment 116: track M-hard-r2: M-hard-r with walls at 10 and 12 % (a task where some droplet's goal
- [`exp117_m_hard_r2_dice.py`](../experiments/exp117_m_hard_r2_dice.py): Experiment 117: M-hard-r2's headline (3 droplets, 10 and 12 % walls) with 3 dice per task, fast routers, paired task
- [`exp118_m_hard_r2_fresh.py`](../experiments/exp118_m_hard_r2_fresh.py): Experiment 118: a fresh task set for M-hard-r2 (track M-hard-r2-alt1) (a task where some droplet's goal
- [`exp119_v_hard_r.py`](../experiments/exp119_v_hard_r.py): Experiment 119: track V-hard-r: V-hard with only routable tasks (a task whose goal cannot be reached with reshaping
- [`exp11_lifetime_wear.py`](../experiments/exp11_lifetime_wear.py): Experiment 11 - Chip lifetime with reshaping, and wear-anticipating routing.
- [`exp120_v_hard_elfar_r.py`](../experiments/exp120_v_hard_elfar_r.py): Experiment 120: track V-hard-elfar-r: V-hard-elfar (frontier model, 3-bit sensor) with only routable tasks (a task whose goal cannot be reached with reshaping
- [`exp121_dice_design.py`](../experiments/exp121_dice_design.py): Experiment 121: how many dice should a benchmark task get? From the stored 5-dice results, the paired difference
- [`exp123_routable_dice.py`](../experiments/exp123_routable_dice.py): Experiment 123: the candidate v1.1 single-droplet walled tracks (V-hard-r, V-hard-elfar-r) with 3 dice per task
- [`exp124_elfar_boards_dice.py`](../experiments/exp124_elfar_boards_dice.py): Experiment 124: the frozen Elfar-model boards V-soft-elfar and V-hard-elfar with 3 dice per task (`--die 0/1/2`),
- [`exp126_plan_time_size.py`](../experiments/exp126_plan_time_size.py): Experiment 126: planning time of the single-droplet routers as the chip grows (V-hard's construction with
- [`exp127_large_single.py`](../experiments/exp127_large_single.py): Experiment 127: the leaderboard on larger chips (60 x 60 and 90 x 90 against the frozen 30 x 30)
- [`exp128_life_s60.py`](../experiments/exp128_life_s60.py): Experiment 128: chip life on a 60 x 60 chip (L-simple-s60, L-elfar-s60: the L tracks' construction, 6 sites,
- [`exp129_route_length.py`](../experiments/exp129_route_length.py): Experiment 129: does our router's lead grow with route length? All tasks of V-soft and V-hard at 30 x 30 (frozen),
- [`exp12_multi_reshaping.py`](../experiments/exp12_multi_reshaping.py): Experiment 12 - Several shape-changing droplets at once.
- [`exp130_ablation_length.py`](../experiments/exp130_ablation_length.py): Experiment 130: which part of our router carries the gain on long routes? Exp 35's 2 x 2 x 2 ablation (health,
- [`exp131_late_or_lost.py`](../experiments/exp131_late_or_lost.py): Experiment 131: on long routes, do the other routers fail by arriving late or by not arriving? V-soft and V-hard
- [`exp132_deadline_size.py`](../experiments/exp132_deadline_size.py): Experiment 132: the lead by chip size under tighter and looser deadlines. V-soft and V-hard at 30 x 30, 60 x 60 and
- [`exp133_multi_deadline.py`](../experiments/exp133_multi_deadline.py): Experiment 133: does joint planning's lead depend on the deadline? Multi-droplet tracks M (2-3 droplets), M-k4,
- [`exp134_life_3k.py`](../experiments/exp134_life_3k.py): Experiment 134: chip life over 3,000 jobs (L-simple-3k, L-elfar-3k: the L tracks with 3,000 jobs per chip; the
- [`exp135_why_chips_die.py`](../experiments/exp135_why_chips_die.py): Experiment 135: why every L-elfar chip stops working after about 700 jobs whatever the router. Ours and health-aware
- [`exp136_spare_sites.py`](../experiments/exp136_spare_sites.py): Experiment 136: how much chip life would a spare position per site give? the L-elfar chips (10), 1,000 jobs (the
- [`exp137_optimum_large.py`](../experiments/exp137_optimum_large.py): Experiment 137: is our router still near the best possible on-time rate on large chips? Exp 56's exact values (no
- [`exp138_assay_large.py`](../experiments/exp138_assay_large.py): Experiment 138: the three published bioassays on a 48 x 48 chip (A-*-s48: the A tracks' assays, deadline, chips and
- [`exp139_holm_new.py`](../experiments/exp139_holm_new.py): Experiment 139: family-wise error control for the claims added on 29 December (Exps 127, 128, 134, 138). One-sided
- [`exp13_joint_multi.py`](../experiments/exp13_joint_multi.py): Experiment 13 - Joint planning of several shape-changing droplets.
- [`exp140_elfar_large.py`](../experiments/exp140_elfar_large.py): Experiment 140: the Elfar-model boards on a 60 x 60 chip against the frozen 30 x 30
- [`exp141_m_hard_s60.py`](../experiments/exp141_m_hard_s60.py): Experiment 141: several droplets on a 60 x 60 walled chip. Track M-hard-r-s60: M-hard-r (routable tasks only; a task where some droplet's goal
- [`exp142_crowding.py`](../experiments/exp142_crowding.py): Experiment 142: does joint planning's lead follow crowding? For every setting of the stored multi-droplet tracks
- [`exp143_scaling_table.py`](../experiments/exp143_scaling_table.py): Experiment 143: one table of how the leads scale with chip size, from stored results only.
- [`exp144_deadline_elfar.py`](../experiments/exp144_deadline_elfar.py): Experiment 144: does Exp 132's limit (on walled chips at 2 x or looser deadlines Shiro 2022 is level) hold under
- [`exp145_late_or_lost_elfar.py`](../experiments/exp145_late_or_lost_elfar.py): Experiment 145: Exp 131's late-or-lost breakdown under Elfar's move model (V-soft-elfar and V-hard-elfar at 30 x 30
- [`exp146_sensor_bias.py`](../experiments/exp146_sensor_bias.py): Experiment 146: a biased health sensor. V-soft-elfar and V-hard-elfar (Elfar's frontier move model, 3-bit sensor)
- [`exp147_self_calibrating.py`](../experiments/exp147_self_calibrating.py): Experiment 147: a router that corrects a biased sensor itself (hv-calibrated: online offset estimate from move
- [`exp148_calibrated_life.py`](../experiments/exp148_calibrated_life.py): Experiment 148: the sensor-offset estimate carried across a chip's life. L-elfar-bm25 (L-elfar's chips, sites and
- [`exp149_calibration_bias_sizes.py`](../experiments/exp149_calibration_bias_sizes.py): Experiment 149: the per-chip offset estimate (hv-calibrated-chip) under other sensor offsets over a chip's life.
- [`exp14_bioassays.py`](../experiments/exp14_bioassays.py): Experiment 14 - Published bioassays on a degrading MEDA chip.
- [`exp150_calibration_per_electrode.py`](../experiments/exp150_calibration_per_electrode.py): Experiment 150: self-calibration when the sensor error differs per electrode. L-elfar with a fixed per-electrode
- [`exp151_calibration_assays.py`](../experiments/exp151_calibration_assays.py): Experiment 151: self-calibration on the published bioassays. A-pcr, A-invitro and A-protein with 20 chips
- [`exp152_drifting_sensor.py`](../experiments/exp152_drifting_sensor.py): Experiment 152: self-calibration with a drifting sensor. L-elfar-drift: L-elfar with the health reading 0.0004 lower
- [`exp153_calibration_1bit.py`](../experiments/exp153_calibration_1bit.py): Experiment 153: with a 1-bit sensor, does self-calibration find the bin-midpoint correction by itself? L-elfar-b1
- [`exp154_holm_calibration.py`](../experiments/exp154_holm_calibration.py): Experiment 154: Holm correction for the self-calibration claims ("hv-calibrated-chip beats ours" on every biased,
- [`exp155_calibration_noise.py`](../experiments/exp155_calibration_noise.py): Experiment 155: self-calibration with a noisy sensor (L-elfar-n05/-n10/-n20: every reading gets fresh N(0, sigma)
- [`exp156_calibration_gain.py`](../experiments/exp156_calibration_gain.py): Experiment 156: self-calibration when the sensor has the wrong gain (L-elfar-x07, -x05: every reading is multiplied
- [`exp157_calibration_astar.py`](../experiments/exp157_calibration_astar.py): Experiment 157: is self-calibration a general add-on? health-astar-calibrated-chip (health-aware A* with the same
- [`exp158_calibration_settings.py`](../experiments/exp158_calibration_settings.py): Experiment 158: sensitivity of hv-calibrated-chip to its two settings: the window (how many of the most recent move
- [`exp159_hidden_defects.py`](../experiments/exp159_hidden_defects.py): Experiment 159: defects the sensor misses. V-soft-elfar-h03 and V-hard-elfar-h03: the Elfar-model boards with 3 % of
- [`exp15_imitation_agent.py`](../experiments/exp15_imitation_agent.py): Experiment 15 - A health-aware learned router by imitation (behaviour cloning + DAgger) and cautious PPO fine-tuning.
- [`exp160_defect_posterior.py`](../experiments/exp160_defect_posterior.py): Experiment 160: a per-electrode Bayesian belief in sensor-missed defects (hv-defect-posterior) on Exp 159's tracks,
- [`exp161_defects_life.py`](../experiments/exp161_defects_life.py): Experiment 161: sensor-missed defects over a chip's life, and a defect belief kept across the chip's jobs.
- [`exp163_learned_faulty_sensor.py`](../experiments/exp163_learned_faulty_sensor.py): Experiment 163: the learned Elfar 2023 router (rebuilt, Exp 34) with a faulty sensor over a chip's life. L-elfar with
- [`exp164_calibration_by_age.py`](../experiments/exp164_calibration_by_age.py): Experiment 164: when in a chip's life does self-calibration pay? Per-job success of hv-calibrated-chip minus ours
- [`exp165_calibration_large_chip.py`](../experiments/exp165_calibration_large_chip.py): Experiment 165: per-task self-calibration on a 60 x 60 chip, where a single task has more moves to learn from.
- [`exp166_reshape_count.py`](../experiments/exp166_reshape_count.py): Experiment 166: how many reshapes does ours make? On the tasks every one of the five planners delivers (so the task
- [`exp167_multi_life.py`](../experiments/exp167_multi_life.py): Experiment 167: several droplets over a chip's life. L-elfar's chips, six sites and Elfar wear (10 chips); every job
- [`exp169_holm_late.py`](../experiments/exp169_holm_late.py): Experiment 169: Holm correction for the "ours beats X" claims added after Exp 139: the Elfar-model boards on 60 x 60
- [`exp16_lifetime_benchmark.py`](../experiments/exp16_lifetime_benchmark.py): Experiment 16 - Chip-lifetime benchmark: can a router keep the chip usable for longer?
- [`exp172_calibration_wear.py`](../experiments/exp172_calibration_wear.py): Experiment 172: self-calibration under other wear rates and depths. L-elfar's wear variants (Exps 103-104: Elfar's c
- [`exp173_sudden_fault.py`](../experiments/exp173_sudden_fault.py): Experiment 173: a sensor that fails suddenly. L-elfar-step: the health sensor is correct for the first 150 jobs of
- [`exp174_window_500.py`](../experiments/exp174_window_500.py): Experiment 174: is a 500-attempt calibration window a safe default? Exp 173 found it recovers faster from a sudden
- [`exp175_model_mismatch.py`](../experiments/exp175_model_mismatch.py): Experiment 175: a wrong move model. On L-elfar-m07 / -m15 the true step success is p ** 0.7 (steps succeed more often
- [`exp176_model_mismatch_boards.py`](../experiments/exp176_model_mismatch_boards.py): Experiment 176: a wrong move model on the single-droplet Elfar boards. V-soft-elfar and V-hard-elfar with the true
- [`exp177_holm_dec29.py`](../experiments/exp177_holm_dec29.py): Experiment 177: Holm correction for the "ours beats X" claims added after Exp 169: self-calibration against ours under
- [`exp178_model_mismatch_mean.py`](../experiments/exp178_model_mismatch_mean.py): Experiment 178: a wrong move model under the mean-health model. V-soft and V-hard with the true step success
- [`exp179_calibration_two.py`](../experiments/exp179_calibration_two.py): Experiment 179: a two-parameter self-calibration. hv-calibrated2 estimates a sensor offset d and a move-model exponent
- [`exp17_figures.py`](../experiments/exp17_figures.py): Figures for Experiment 17 (sensing-aware routing). Writes results/sensing/*.png.
- [`exp17_sensing_lifetime.py`](../experiments/exp17_sensing_lifetime.py): Experiment 17 - Sensing-aware routing over a chip's life.
- [`exp17_summary.py`](../experiments/exp17_summary.py): Summary of Experiment 17 runs: per regime and method, mean over chips of
- [`exp180_model_mismatch_multi.py`](../experiments/exp180_model_mismatch_multi.py): Experiment 180: several droplets with a wrong move model. M-hard-r (mean-health model, routable tasks only, walls 2-8 %,
- [`exp181_deadline_headline.py`](../experiments/exp181_deadline_headline.py): Experiment 181: Exps 132 and 144 measured the lead by deadline over every task some router meets at that deadline.
- [`exp182_chip_30x60.py`](../experiments/exp182_chip_30x60.py): Experiment 182: the fabricated chip's shape. Every track so far is square; the fabricated MEDA biochip is 60 x 30
- [`exp183_life_30x60.py`](../experiments/exp183_life_30x60.py): Experiment 183: chip life on the fabricated chip's 30 x 60 shape (L-simple-30x60, L-elfar-30x60: the lifetime tracks
- [`exp184_multi_30x60.py`](../experiments/exp184_multi_30x60.py): Experiment 184: several droplets on the fabricated chip's 30 x 60 shape. M-hard-r-30x60: M-hard-r (mean-health model,
- [`exp185_calibration_30x60.py`](../experiments/exp185_calibration_30x60.py): Experiment 185: self-calibration on the fabricated chip's 30 x 60 shape. L-elfar-30x60 with a correct sensor and
- [`exp186_optimum_30x60.py`](../experiments/exp186_optimum_30x60.py): Experiment 186: is our router near the best possible on-time rate on the fabricated chip's 30 x 60 shape? Exp 137's
- [`exp187_assay_30x60.py`](../experiments/exp187_assay_30x60.py): Experiment 187: the three published bioassays on the fabricated chip's 30 x 60 shape (A-*-30x60: the A tracks'
- [`exp188_assay_calibration_30x60.py`](../experiments/exp188_assay_calibration_30x60.py): Experiment 188: self-calibration on the published bioassays at 30 x 60. A-*-30x60 with a correct sensor and
- [`exp189_multi_elfar_30x60.py`](../experiments/exp189_multi_elfar_30x60.py): Experiment 189: several droplets on the 30 x 60 chip under Elfar's frontier move model and a 3-bit sensor
- [`exp18_figure.py`](../experiments/exp18_figure.py): Bar chart of Experiment 18: on-time jobs per method and defect setting.
- [`exp18_hidden_defects.py`](../experiments/exp18_hidden_defects.py): Experiment 18 - Electrode defects that health sensing cannot see.
- [`exp18_summary.py`](../experiments/exp18_summary.py): Summarise Experiment 18 runs: mean over chips with a 95% bootstrap interval of
- [`exp190_diagonal_rule.py`](../experiments/exp190_diagonal_rule.py): Experiment 190: Shiro et al.'s diagonal rule. The benchmark charges a diagonal move max(h, w) steps; Shiro et al.
- [`exp191_reshape_one.py`](../experiments/exp191_reshape_one.py): Experiment 191: one-step reshapes. The benchmark charges a reshape the new shape's longer side; the text of Shiro et
- [`exp192_reshape_anchor.py`](../experiments/exp192_reshape_anchor.py): Experiment 192: anchored reshapes. In the benchmark's move model a reshape may move each edge of the droplet by one
- [`exp193_assay_30x60_ds.py`](../experiments/exp193_assay_30x60_ds.py): Experiment 193: the most realistic set-up here: the three published bioassays on the fabricated chip's 30 x 60 shape
- [`exp194_optimum_ds.py`](../experiments/exp194_optimum_ds.py): Experiment 194: is our router near the best possible on-time rate under Shiro et al.'s diagonal rule? Exp 137's exact
- [`exp196_ablation_30x60.py`](../experiments/exp196_ablation_30x60.py): Experiment 196: the health x speed x shape ablation (Exp 35) on the fabricated chip's 30 x 60 shape. The eight corners
- [`exp197_ablation_ds.py`](../experiments/exp197_ablation_ds.py): Experiment 197: the health x speed x shape ablation (Exp 35) under Shiro et al.'s diagonal rule. The eight corners
- [`exp198_calibration_ds.py`](../experiments/exp198_calibration_ds.py): Experiment 198: self-calibration under Shiro et al.'s diagonal rule. L-elfar-ds with a correct sensor and
- [`exp199_sudden_fault_30x60.py`](../experiments/exp199_sudden_fault_30x60.py): Experiment 199: a sensor that fails suddenly on the 30 x 60 chip. L-elfar-30x60-step: the health sensor is correct for the first 150 jobs of
- [`exp19_rl_headroom.py`](../experiments/exp19_rl_headroom.py): Experiment 19 - Where could a learned (deep RL) router beat our planners at all?
- [`exp1_visualize.py`](../experiments/exp1_visualize.py): Experiment 1 - Environment demonstration.
- [`exp200_deadline_30x60.py`](../experiments/exp200_deadline_30x60.py): Experiment 200: does the lead depend on the deadline on the fabricated chip's 30 x 60 shape and under Shiro et al.'s
- [`exp201_plan_time_30x60.py`](../experiments/exp201_plan_time_30x60.py): Experiment 201: planning time on the fabricated chip's 30 x 60 shape and under Shiro et al.'s diagonal rule. For
- [`exp202_hidden_30x60.py`](../experiments/exp202_hidden_30x60.py): Experiment 202: defects the sensor misses, on the 30 x 60 chip. V-soft-elfar-30x60-h03 and V-hard-elfar-30x60-h03: the Elfar-model 30 x 60 boards with 3 % of
- [`exp203_fresh_30x60.py`](../experiments/exp203_fresh_30x60.py): Experiment 203: is the 30 x 60 leaderboard a property of the routers or of its frozen task set? One fresh task set
- [`exp204_multi_30x60_fresh.py`](../experiments/exp204_multi_30x60_fresh.py): Experiment 204: several droplets on the 30 x 60 chip, fresh task set. M-hard-r-30x60-alt1: M-hard-r-30x60 (mean-health model,
- [`exp205_per_setting_30x60.py`](../experiments/exp205_per_setting_30x60.py): Experiment 205: is ours ever behind on a single setting, easy ones included? For every blockage level of the four
- [`exp206_per_setting_30x30.py`](../experiments/exp206_per_setting_30x30.py): Experiment 206: Exp 205's per-setting check on the frozen 30 x 30 benchmark boards (results/published_v1, all six
- [`exp207_per_setting_multi.py`](../experiments/exp207_per_setting_multi.py): Experiment 207: Exp 205's per-setting check for several droplets. Joint planning (ours) against the three
- [`exp208_per_setting_slack.py`](../experiments/exp208_per_setting_slack.py): Experiment 208: Exp 205's per-setting check at other deadlines. Ours against each other planner on every blockage
- [`exp209_multi_ds.py`](../experiments/exp209_multi_ds.py): Experiment 209: several droplets under Shiro et al.'s diagonal rule. M-hard-r-ds: M-hard-r (mean-health model,
- [`exp20_rl_multi.py`](../experiments/exp20_rl_multi.py): Experiment 20 - A learned controller (PPO) on top of the joint plan for several droplets.
- [`exp210_clusters.py`](../experiments/exp210_clusters.py): Experiment 210 (and 211 on 30 x 60): dead electrodes in aligned 2 x 2 clusters of the same density (Elfar et al., TCAD 2022 Sec. VII)
- [`exp212_cluster_size.py`](../experiments/exp212_cluster_size.py): Experiment 212: does the lead depend on how clustered the faults are? V-soft, V-hard and the two Elfar boards with
- [`exp213_ablation_c4.py`](../experiments/exp213_ablation_c4.py): Experiment 213: the health x speed x shape ablation (Exp 35) with 4 x 4 fault clusters (Exp 212). The eight corners
- [`exp214_multi_c2.py`](../experiments/exp214_multi_c2.py): Experiment 214: several droplets with walls in 2 x 2 clusters. M-hard-r-c2: M-hard-r (mean-health model,
- [`exp215_tight_deadline_dice.py`](../experiments/exp215_tight_deadline_dice.py): Experiment 215: is the narrow lead on V-hard-elfar at a tight deadline (1.25 T: +3.3 [-0.3, +7.3] over health-aware
- [`exp216_size_vs_length.py`](../experiments/exp216_size_vs_length.py): Experiment 216: is the small-chip limit only about route length? On V-soft and V-hard at chip sides 20, 30, 45, 60 and
- [`exp217_optimum_clusters.py`](../experiments/exp217_optimum_clusters.py): Experiment 217: is there room above ours when faults are clustered? The deadline-aware DP (the on-time optimum for a
- [`exp218_hidden_oracle.py`](../experiments/exp218_hidden_oracle.py): Experiment 218: how much do sensor-missed defects cost, against a router that could see them? V-soft-elfar-h03 and
- [`exp219_known_model_boards.py`](../experiments/exp219_known_model_boards.py): Experiment 219: on the boards with a wrong move model (true step success p ** 0.7 or p ** 1.5 while the routers plan
- [`exp21_liang_benchmark.py`](../experiments/exp21_liang_benchmark.py): Experiment 21 - our planner against Liang et al.'s multi-agent RL router, in THEIR simulator.
- [`exp220_realistic_board.py`](../experiments/exp220_realistic_board.py): Experiment 220: every realism option at once. V-soft-elfar-real and V-hard-elfar-real: the fabricated chip's 30 x 60
- [`exp222_multi_real.py`](../experiments/exp222_multi_real.py): Experiment 222: several droplets with every realism option. M-hard-r-real: M-hard-r-elfar-30x60 (frontier model,
- [`exp223_multi_real_parts.py`](../experiments/exp223_multi_real_parts.py): Experiment 223: which realistic option makes M-hard-r-real easier (Exp 222)? M-hard-r-elfar-30x60 with only the diagonal
- [`exp224_calibration_real.py`](../experiments/exp224_calibration_real.py): Experiment 224: self-calibration on the realistic chip-life track. L-elfar-real (30 x 60, Elfar wear and move model,
- [`exp225_known_offset.py`](../experiments/exp225_known_offset.py): Experiment 225: how close does self-calibration get to a router told the sensor's true error? On the chip-life tracks
- [`exp228_assay_calibration_real.py`](../experiments/exp228_assay_calibration_real.py): Experiment 228: self-calibration on the published bioassays in the realistic setting (30 x 60, Shiro et al.'s diagonal
- [`exp229_sudden_fault_real.py`](../experiments/exp229_sudden_fault_real.py): Experiment 229: a sensor that fails suddenly on the realistic chip-life track. L-elfar-real-step: the health sensor is correct for the first 150 jobs of
- [`exp22_reshape_headroom.py`](../experiments/exp22_reshape_headroom.py): Experiment 22 - how much could droplet reshaping help in Liang et al.'s simulator? (backlog A1)
- [`exp230_fresh_real.py`](../experiments/exp230_fresh_real.py): Experiment 230: is the realistic boards' lead a property of the routers or of their frozen task sets? One fresh task set
- [`exp231_ablation_real.py`](../experiments/exp231_ablation_real.py): Experiment 231: the health x speed x shape ablation (Exp 35) on the most realistic boards (Exp 220). The eight corners
- [`exp232_ablation_real_fresh.py`](../experiments/exp232_ablation_real_fresh.py): Experiment 232: the realistic-board ablation (Exp 231) repeated on fresh task sets (Exp 230). The eight corners
- [`exp233_per_setting_real_fresh.py`](../experiments/exp233_per_setting_real_fresh.py): Experiment 233: the per-setting check (Exp 205) on the fresh realistic task sets (Exp 230). Ours against each other
- [`exp234_optimum_real.py`](../experiments/exp234_optimum_real.py): Experiment 234: is there room above ours on the most realistic boards (Exp 220)? The deadline-aware DP (the on-time
- [`exp235_diagonal_mechanism.py`](../experiments/exp235_diagonal_mechanism.py): Experiment 235: why does health x speed turn positive under Shiro et al.'s diagonal rule (log 2026-12-30 (11))?
- [`exp236_ablation_life_real.py`](../experiments/exp236_ablation_life_real.py): Experiment 236: the health x speed x shape ablation over a chip's life on the realistic track L-elfar-real (Exp 221).
- [`exp237_deadline_real.py`](../experiments/exp237_deadline_real.py): Experiment 237: does the realistic boards' lead (Exp 220) hold at other deadlines? Headline on time within ceil(s T),
- [`exp238_decision_time_scale.py`](../experiments/exp238_decision_time_scale.py): Experiment 238: planning time against chip size (Exp 43 on larger and realistic boards). Wall-clock time of one
- [`exp23_tier_calibration.py`](../experiments/exp23_tier_calibration.py): Experiment 23 - Difficulty tiers for the MEDA routing benchmark, from stored reference results.
- [`exp240_wear_ablation.py`](../experiments/exp240_wear_ablation.py): Experiment 240: does each part keep the chip healthier over its life (log 2026-12-30 (20))? From the chip-life result
- [`exp241_fresh_chips_life.py`](../experiments/exp241_fresh_chips_life.py): Experiment 241: does the realistic chip-life lead (Exp 221) hold on ten fresh chips? L-elfar-real-alt1 is L-elfar-real
- [`exp242_multi_real_fresh.py`](../experiments/exp242_multi_real_fresh.py): Experiment 242: Exp 222 on a fresh task set. M-hard-r-real-alt1 is M-hard-r-real (several droplets with every
- [`exp243_coarse_sensor_real.py`](../experiments/exp243_coarse_sensor_real.py): Experiment 243: does the realistic boards' lead survive a 1-bit health sensor? V-soft-elfar-real-b1 and
- [`exp244_fast_wear_real.py`](../experiments/exp244_fast_wear_real.py): Experiment 244: the realistic chip-life lead (Exp 221) under faster wear. L-elfar-real-w05 and -w03 are L-elfar-real
- [`exp245_formal_synthesis_objective.py`](../experiments/exp245_formal_synthesis_objective.py): Experiment 245: ours against a stand-in for Elfar et al.'s formal-synthesis objective (DATE 2021, TCAD 2022), the
- [`exp246_prior_objective_assays.py`](../experiments/exp246_prior_objective_assays.py): Experiment 246: the closest prior objective (Exp 245's stand-in for Elfar et al.'s min-expected-cycles synthesis with
- [`exp247_prior_objective_ties.py`](../experiments/exp247_prior_objective_ties.py): Experiment 247: is Exp 245's stand-in for Elfar et al.'s objective handicapped by its ties? Under step cost 1 / p many
- [`exp248_expected_time_exact.py`](../experiments/exp248_expected_time_exact.py): Experiment 248: is our router's plan the exact minimum expected time? On the benchmark's executor a failed step costs
- [`exp249_first_everywhere.py`](../experiments/exp249_first_everywhere.py): Experiment 249: is ours first on every single-droplet track that has all five planners? A sweep over every frozen
- [`exp24_multi_deadline.py`](../experiments/exp24_multi_deadline.py): Experiment 24 - Which deadline for the multi-droplet track? (benchmark backlog item P1b)
- [`exp250_first_life.py`](../experiments/exp250_first_life.py): Experiment 250: is ours first over chip life on every chip-life track? A sweep over every frozen chip-life track
- [`exp251_first_assays.py`](../experiments/exp251_first_assays.py): Experiment 251: is ours first on every bioassay track? A sweep over every frozen bioassay track with results for ours
- [`exp252_first_multi.py`](../experiments/exp252_first_multi.py): Experiment 252: is joint planning first on every multi-droplet track? A sweep over every frozen multi-droplet track
- [`exp253_volume_real.py`](../experiments/exp253_volume_real.py): Experiment 253: does the realistic boards' lead (Exp 220) hold with a larger droplet? V-soft-elfar-real-v20 and
- [`exp254_prior_objective_multi.py`](../experiments/exp254_prior_objective_multi.py): Experiment 254: the closest prior objective with several droplets. Joint planning with the cycle-count step cost 1 / p
- [`exp255_pick_on_time.py`](../experiments/exp255_pick_on_time.py): Experiment 255: can a cheap deadline-aware choice close the last points between ours and the on-time optimum?
- [`exp256_adaptive.py`](../experiments/exp256_adaptive.py): Experiment 256: does re-choosing the route after each failure, for the time left, close the gap to the optimum?
- [`exp257_noise_real.py`](../experiments/exp257_noise_real.py): Experiment 257: does the realistic boards' lead (Exp 220) hold with a noisy health sensor? V-soft-elfar-real-n20 and
- [`exp258_meanhealth_real.py`](../experiments/exp258_meanhealth_real.py): Experiment 258: are the realistic boards' results (Exp 220) tied to Elfar et al.'s move model? V-soft-real and
- [`exp259_meanhealth_life_real.py`](../experiments/exp259_meanhealth_life_real.py): Experiment 259: realistic chip life under the mean-health model. L-simple-real is L-simple-30x60 (Exp 183) with
- [`exp25_hidden_defects_jobs.py`](../experiments/exp25_hidden_defects_jobs.py): Experiment 25 - Experiment 18 (hidden defects) re-run with per-job data saved (backlog P2c).
- [`exp260_multi_meanhealth_real.py`](../experiments/exp260_multi_meanhealth_real.py): Experiment 260: several droplets on the realistic board under the mean-health model. M-hard-r-real-mh is M-hard-r-30x60
- [`exp261_prior_objective_meanhealth.py`](../experiments/exp261_prior_objective_meanhealth.py): Experiment 261: the closest prior objective (Exps 245, 247) on the realistic options under the mean-health model:
- [`exp262_assays_meanhealth_real.py`](../experiments/exp262_assays_meanhealth_real.py): Experiment 262: are the realistic bioassay results tied to Elfar et al.'s move model? A-pcr-real-mh, A-invitro-real-mh
- [`exp263_prior_ties_assays.py`](../experiments/exp263_prior_ties_assays.py): Experiment 263: is the closest prior objective's bioassay loss (Exps 246, 262) only its ties? On a fresh chip every step
- [`exp264_cycles_vs_time.py`](../experiments/exp264_cycles_vs_time.py): Experiment 264: how much slower is a min-expected-cycles plan than a least-time plan on a fresh chip? Exp 263 found the
- [`exp265_ties_wear_off.py`](../experiments/exp265_ties_wear_off.py): Experiment 265: why breaking ties by time helps the closest prior objective on single transports (Exp 264, 1.18 x the
- [`exp26_aspect_ratio.py`](../experiments/exp26_aspect_ratio.py): Experiment 26 - Does the reshaping gain survive Elfar's 2:1 aspect-ratio limit? (backlog S1b)
- [`exp26_summary.py`](../experiments/exp26_summary.py): Summarise Experiment 26 (aspect ratio 2 vs 3).  python experiments/exp26_summary.py
- [`exp27_runner_check.py`](../experiments/exp27_runner_check.py): Experiment 27 - The benchmark runner reproduces the stored results (backlog Q2 / R3, first part).
- [`exp28_seq_runner.py`](../experiments/exp28_seq_runner.py): Experiment 28 - Sequence tracks D and S through the benchmark runner (backlog Q2b, R3 part 2).
- [`exp29_lg_l_runner.py`](../experiments/exp29_lg_l_runner.py): Experiment 29 - Tracks LG (Liang meda-env) and L (lifetime wear) through the benchmark runner
- [`exp2_degradation_levels.py`](../experiments/exp2_degradation_levels.py): Experiment 2 - Baselines across degradation levels.
- [`exp30_r_runner.py`](../experiments/exp30_r_runner.py): Experiment 30 - Track R (reshaping under blockage, Exp 9) through the benchmark runner.
- [`exp31_ml_runner.py`](../experiments/exp31_ml_runner.py): Experiment 31 - Track ML (4 droplets on 30x30, 3 droplets on 40x40; the Exp 20 test tasks)
- [`exp32_tier_rule.py`](../experiments/exp32_tier_rule.py): Experiment 32 - Which tier rule? (backlog Q2c). Analysis of stored runner results only.
- [`exp33_ppo_board.py`](../experiments/exp33_ppo_board.py): Experiment 33 - Learned routers on the benchmark (backlog R1): Exp 7's PPO agents on track B soft12.
- [`exp34_published_routers.py`](../experiments/exp34_published_routers.py): Experiment 34: the published MEDA routers on the v1.0 benchmark rules.
- [`exp35_ablation.py`](../experiments/exp35_ablation.py): Experiment 35: where does the reshaping router's gain come from? A 2 x 2 x 2 ablation.
- [`exp36_deadline_sensitivity.py`](../experiments/exp36_deadline_sensitivity.py): Experiment 36: does the ranking of the routers depend on the deadline?
- [`exp37_sensor_bits.py`](../experiments/exp37_sensor_bits.py): Experiment 37: how precise must the health sensor be?
- [`exp38_time_reward.py`](../experiments/exp38_time_reward.py): Experiment 38: does a time-aware reward close the gap between deep RL and the planners?
- [`exp3_lifetime.py`](../experiments/exp3_lifetime.py): Experiment 3 - Chip lifetime.
- [`exp3_wear_analysis.py`](../experiments/exp3_wear_analysis.py): Experiment 3b - Why mean chip health hides the lifetime gain.
- [`exp40_task_budget.py`](../experiments/exp40_task_budget.py): Experiment 40: how many tasks per setting does the benchmark need?
- [`exp41_fresh_task_sets.py`](../experiments/exp41_fresh_task_sets.py): Experiment 41: is the leaderboard a property of the routers or of the frozen task set?
- [`exp42_critic_ml.py`](../experiments/exp42_critic_ml.py): Experiment 42: the learned plan critic (Experiment 20) on track ML, with paired confidence intervals.
- [`exp43_decision_time.py`](../experiments/exp43_decision_time.py): Experiment 43: decision time of each router.
- [`exp44_reachable.py`](../experiments/exp44_reachable.py): Experiment 44: how many tasks can be routed at all?
- [`exp45_chip_size.py`](../experiments/exp45_chip_size.py): Experiment 45: does the leaderboard depend on chip size? (20 x 20 and 45 x 45 against the frozen 30 x 30)
- [`exp46_unit_speed.py`](../experiments/exp46_unit_speed.py): Experiment 46: does the reshaping gain depend on the shape-dependent speed model?
- [`exp47_assay_deadline.py`](../experiments/exp47_assay_deadline.py): Experiment 47: which run deadline makes the bioassay track discriminate between routers?
- [`exp48_gain_by_level.py`](../experiments/exp48_gain_by_level.py): Experiment 48: at which blockage levels does the reshaping router gain?
- [`exp49_sensor_aware.py`](../experiments/exp49_sensor_aware.py): Experiment 49: a sensor-aware health estimate for coarse sensors.
- [`exp4_ppo.py`](../experiments/exp4_ppo.py): Experiment 4 - PPO agent, with vs without the electrode-health map.
- [`exp50_dice.py`](../experiments/exp50_dice.py): Experiment 50: how much of the benchmark's uncertainty comes from the move-outcome dice?
- [`exp51_portable_fingerprints.py`](../experiments/exp51_portable_fingerprints.py): Experiment 51: chip fingerprints that hold on every machine.
- [`exp52_liang_reshape_planner.py`](../experiments/exp52_liang_reshape_planner.py): Experiment 52 - a health-aware reshaping planner in Liang et al.'s simulator (backlog S2 / A2).
- [`exp53_liang_blocked_reshape.py`](../experiments/exp53_liang_blocked_reshape.py): Experiment 53 - reshaping in Liang et al.'s simulator on chips with blocked patches (backlog S2, second part).
- [`exp54_droplet_volume.py`](../experiments/exp54_droplet_volume.py): Experiment 54: does the leaderboard depend on droplet size? (6, 20 and 24 electrodes against the frozen 12)
- [`exp55_sensor_noise.py`](../experiments/exp55_sensor_noise.py): Experiment 55: is the ranking robust to a noisy health sensor?
- [`exp56_deadline_optimum.py`](../experiments/exp56_deadline_optimum.py): Experiment 56: how far is each router from the best on-time rate any router can reach?
- [`exp57_sensing_gap.py`](../experiments/exp57_sensing_gap.py): Experiment 57: how much on-time rate does the imperfect sensor cost? (Elfar et al.'s move model)
- [`exp58_deadline_dp_board.py`](../experiments/exp58_deadline_dp_board.py): Experiment 58: the deadline-aware optimal policy on the dice-based board, including the lifetime tracks.
- [`exp59_optimum_by_deadline.py`](../experiments/exp59_optimum_by_deadline.py): Experiment 59: does the gap to the optimum grow with a tighter deadline? (which deadline keeps V discriminative)
- [`exp60_multi_headroom.py`](../experiments/exp60_multi_headroom.py): Experiment 60: where is the headroom on the multi-droplet track?
- [`exp61_joint_on_time.py`](../experiments/exp61_joint_on_time.py): Experiment 61: choosing the joint plan by its exact on-time probability (track M).
- [`exp62_speed_model_mismatch.py`](../experiments/exp62_speed_model_mismatch.py): Experiment 62: what a wrong speed model costs our router.
- [`exp63_four_droplets.py`](../experiments/exp63_four_droplets.py): Experiment 63: four droplets at once (track variant M-k4: 30, 40, 50 % blocked, 100 tasks each, deadline 2 x).
- [`exp64_five_dice_board.py`](../experiments/exp64_five_dice_board.py): Experiment 64: the single-droplet board with 5 dice per task.
- [`exp66_assay_life.py`](../experiments/exp66_assay_life.py): Experiment 66: the bioassay track scored as chip life, with 20 chips.
- [`exp67_usage_spreading.py`](../experiments/exp67_usage_spreading.py): Experiment 67: spreading actuations to keep a wearing chip alive (L-simple, L-elfar; 10 chips x 1,000 jobs).
- [`exp68_four_droplets_dice.py`](../experiments/exp68_four_droplets_dice.py): Experiment 68: four droplets with 5 dice per task (M-k4, 300 tasks): joint planning against joint planning with the
- [`exp69_planning_time_new.py`](../experiments/exp69_planning_time_new.py): Experiment 69: planning time of the routers added on 27 Dec (deadline-dp on V-soft; joint-on-time on M, M-k4).
- [`exp6_blockage_sweep.py`](../experiments/exp6_blockage_sweep.py): Experiment 6 - Routing performance vs. blockage percentage.
- [`exp70_m_five_dice.py`](../experiments/exp70_m_five_dice.py): Experiment 70: the multi-droplet board (M) with 5 dice per task, every router.
- [`exp72_exact_choice_ml.py`](../experiments/exp72_exact_choice_ml.py): Experiment 72: exact on-time plan choice against the learned plan critic, on track ML (Exp 20 / 42 set-up).
- [`exp73_liang_four_droplet_failures.py`](../experiments/exp73_liang_four_droplet_failures.py): Experiment 73: why the Experiment 21 planner fails with 4 droplets in Liang et al.'s simulator (backlog S4).
- [`exp74_liang_windowed.py`](../experiments/exp74_liang_windowed.py): Experiment 74: windowed space-time planning in Liang et al.'s simulator (fixing the deadlocks of Exp 73).
- [`exp75_lg_board.py`](../experiments/exp75_lg_board.py): Experiment 75: the windowed space-time planner (Exp 74) on the frozen LG board (v1.0 scoring of Exp 29).
- [`exp77_windowed_blind.py`](../experiments/exp77_windowed_blind.py): Experiment 77: how much of the windowed planner's gain in Liang et al.'s simulator is health-awareness?
- [`exp78_window_size.py`](../experiments/exp78_window_size.py): Experiment 78: sensitivity of the windowed planner to its window (Liang et al.'s simulator, degrade 0.5, 4 droplets,
- [`exp79_catchup.py`](../experiments/exp79_catchup.py): Experiment 79: a cheap catch-up rule against the deadline-aware DP (V-hard-elfar, V-soft; 5 dice per task).
- [`exp7_health_ppo.py`](../experiments/exp7_health_ppo.py): Experiment 7 - Making the health-aware PPO agent beat PPO without health.
- [`exp7b_optimal_bound.py`](../experiments/exp7b_optimal_bound.py): Experiment 7b - How much better than health-aware A* can ANY single-droplet router be?
- [`exp80_dp_midpoint.py`](../experiments/exp80_dp_midpoint.py): Experiment 80: the deadline-aware DP with a 1-bit health sensor, planning on the sensed value or on the bin-midpoint
- [`exp81_m_hard.py`](../experiments/exp81_m_hard.py): Experiment 81: several droplets on chips with walls (track variant M-hard: 2 or 3 droplets, 2-8 % walls, graded
- [`exp85_plan_choice_slack.py`](../experiments/exp85_plan_choice_slack.py): Experiment 85: does the deadline-aware plan choice help at other deadlines? (track M, exact values, no dice)
- [`exp86_m_hard_dice.py`](../experiments/exp86_m_hard_dice.py): Experiment 86: M-hard with 5 dice per task for the decomposition of Exps 81-84 (headline settings of M-hard:
- [`exp87_m_hard_routable.py`](../experiments/exp87_m_hard_routable.py): Experiment 87: how many M-hard tasks can be routed at all, and the 5-dice results of Experiment 86 on the routable
- [`exp88_m_hard_elfar.py`](../experiments/exp88_m_hard_elfar.py): Experiment 88: M-hard under Elfar et al.'s frontier move model with a 3-bit health sensor (track M-hard-elfar, same tasks), 3 dice per task, routable tasks only (headline settings of M-hard:
- [`exp89_v_hard_routable.py`](../experiments/exp89_v_hard_routable.py): Experiment 89: the single-droplet walled track V-hard scored on routable tasks only (goal reachable with reshaping,
- [`exp8_multi_droplet.py`](../experiments/exp8_multi_droplet.py): Experiment 8 - First step towards multi-droplet routing.
- [`exp90_m_hard_deadline.py`](../experiments/exp90_m_hard_deadline.py): Experiment 90: M-hard router ranking at other deadlines (1.5, 2, 3 and 4 x the least time), routable tasks of the
- [`exp91_seq_failures.py`](../experiments/exp91_seq_failures.py): Experiment 91: why sequential routing fails on routable M-hard tasks. For every routable headline task that a router
- [`exp93_serial_routable.py`](../experiments/exp93_serial_routable.py): Experiment 93: M-hard tasks that can be routed one droplet at a time (the others parked at their starts or goals,
- [`exp94_cbs_budget.py`](../experiments/exp94_cbs_budget.py): Experiment 94: joint planning under a planning-time budget. The CBS node limit (120 in joint-hv-reshaping) set to
- [`exp97_five_droplets.py`](../experiments/exp97_five_droplets.py): Experiment 97: five droplets (the most the 30 x 30 chip places; 30, 40, 50 % blocked, 100 tasks each, one die), as
- [`exp98_on_time_fast.py`](../experiments/exp98_on_time_fast.py): Experiment 98: joint-on-time with a CBS limit of 5 (joint-on-time-fast) against joint-on-time on M and M-k4
- [`exp99_five_droplets_dice.py`](../experiments/exp99_five_droplets_dice.py): Experiment 99: five droplets with 3 dice per task, fast routers only (as Exp 97: 30-50 % blocked, 100 tasks per
- [`exp9_reshaping.py`](../experiments/exp9_reshaping.py): Experiment 9 - Health-aware droplet reshaping (prototype).
- [`exp9_summary.py`](../experiments/exp9_summary.py): Experiment 9 summary: combines the three independent task sets of exp9_reshaping.py
- [`make_figures.py`](../experiments/make_figures.py): Figures for the main findings, rebuilt from stored results (backlog T3). Writes PNG (200 dpi) and PDF to figures/.
- [`run_exp20_big.py`](../experiments/run_exp20_big.py): Bigger run of Experiment 20 (learned plan critic) for the paper:
- [`run_sensing_all.py`](../experiments/run_sensing_all.py): Runs every configuration of Experiment 17 (sensing-aware routing) in parallel,
- [`score_sequence_tracks.py`](../experiments/score_sequence_tracks.py): Backlog P2b: score the stored sequence-track runs with medaroute.seq_scoring.
- [`score_track_d.py`](../experiments/score_track_d.py): Score benchmark track D (hidden defects) from the Experiment 25 per-job re-runs of Exp 18
- [`train_rl_baselines.py`](../experiments/train_rl_baselines.py): Retrain the two learned routers from the literature for the benchmark (medabench/learned.py).

## Tests: `tests/`

- [`test_benchmark.py`](../tests/test_benchmark.py) (27 tests): Benchmark suite checks: registry, interface, frozen tasks, executor.
- [`test_cli.py`](../tests/test_cli.py) (2 tests): medabench command line (backlog Q3).
- [`test_hidden_faults.py`](../tests/test_hidden_faults.py) (2 tests)
- [`test_liang_reshape.py`](../tests/test_liang_reshape.py) (9 tests): Droplet reshaping in Liang et al.'s simulator wrapper (Experiment 22, backlog A1).
- [`test_rl_multi.py`](../tests/test_rl_multi.py) (2 tests)
- [`test_runner.py`](../tests/test_runner.py) (11 tests): Benchmark runner (backlog Q2): it must reproduce the stored experiment results.
- [`test_scoring.py`](../tests/test_scoring.py) (7 tests): Tests for medaroute/scoring.py (benchmark metrics, backlog item P2).
- [`test_sensing.py`](../tests/test_sensing.py) (5 tests)
- [`test_seq_scoring.py`](../tests/test_seq_scoring.py) (6 tests): Tests for the sequence-track scorer (backlog P2b): definitions, pairing checks, and exact
- [`test_step1_chip.py`](../tests/test_step1_chip.py) (7 tests): Step 1 checks: chip creation, geometry, move probability.
- [`test_step2_dynamics.py`](../tests/test_step2_dynamics.py) (9 tests): Step 2 checks: reset, step, rewards, wear, Gymnasium compatibility.
- [`test_step3_routers.py`](../tests/test_step3_routers.py) (4 tests): Step 3 checks: A*, health-aware A*, executor.
- [`test_step4_rl.py`](../tests/test_step4_rl.py) (10 tests): Step 4 checks: cost-to-go map, deadline-optimal oracle, PPO observation wrapper.
- [`test_step5_lifetime.py`](../tests/test_step5_lifetime.py) (8 tests): Step 5 checks: actuation counts, wear-aware A*, the lifetime benchmark.
- [`test_tasksets.py`](../tests/test_tasksets.py) (10 tests): Frozen benchmark task sets v1.0 (backlog Q1).
