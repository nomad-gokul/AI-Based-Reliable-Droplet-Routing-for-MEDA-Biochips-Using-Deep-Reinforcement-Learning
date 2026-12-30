# Experiment 56: How far from the best possible on-time rate?

[<- Experiment 55](exp55.md) · [All experiments](README.md) · [Experiment 57 ->](exp57.md)

| | |
|---|---|
| **In one line** | How far from the best possible on-time rate? |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp56_deadline_optimum.py`](../../experiments/exp56_deadline_optimum.py) |
| **Library code** | [`medabench/api.py`](../../medabench/api.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/deadline_optimum`](../../results/deadline_optimum), [`results/deadline_optimum/gap_distribution.md`](../../results/deadline_optimum/gap_distribution.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (18): how far from the best possible on-time rate? (Experiment 56)

New router `deadline-dp` (`medabench/routers.py`): it computes the v1.0 deadline itself (ceil(1.5 x least time,
health ignored), a public rule) and follows the policy that maximises the probability of arriving by it, by
dynamic programming over (state, time left) on the sensed move model; after the deadline, or once no on-time
route is left, it follows our expected-time route to deliver eventually. On the mean-health tracks the sensor is
exact, so its value at the start is the highest on-time probability any router can reach on that task.

Exact values, no dice (for each task: the DP value, and each planner's fixed route evaluated by convolving
duration x geometric tries per step up to the deadline); expected headline = mean over the Exp 34 headline settings:
  | router | V-soft | share of the optimum | V-hard | share of the optimum |
  |---|---|---|---|---|
  | optimum (deadline-aware DP) | 47.8 % | 100 % | 52.4 % | 100 % |
  | ours (hv-reshaping) | 46.7 % | 98 % | 51.9 % | 99 % |
  | health-aware A* | 38.4 % | 80 % | 37.1 % | 71 % |
  | Shiro 2022 | 33.9 % | 71 % | 46.7 % | 89 % |
  | Keszocze 2017 | 21.0 % | 44 % | 36.7 % | 70 % |
  | A* | 21.0 % | 44 % | 29.7 % | 57 % |
- With the benchmark's dice (v1.0 scoring, frozen tiers): optimum 48.7 % against ours 47.1 % on V-soft
  (+1.6 [+0.2, +2.9]), 52.7 % against 52.1 % on V-hard (+0.6 [-0.0, +1.3]).
- Check: on every task tested no planner's exact value exceeds the DP value (new test).

What this says
- Our router, which minimises expected time and ignores the deadline, is within 1.1 points (soft) and 0.5 points
  (walls) of the best any router can do on time. Knowing the deadline adds almost nothing on these tracks.
- For the paper: the strongest single statement about the method ("98-99 % of the provable optimum"), and an
  upper bound row for the leaderboard on every track with an exact sensor.
- For the benchmark: V-soft and V-hard are close to saturated by a planner; the open headroom is where the
  optimum is not computable or not reached: several droplets (M), wear over a sequence (L), imperfect sensing
  (Elfar model, Exps 37, 49, 55) and learned policies. The paper should say this plainly.

Files: `medabench/routers.py` (DeadlineDP), `experiments/exp56_deadline_optimum.py` (exact; `--dice` for the
board), `results/deadline_optimum/`, `results/benchmark/V-soft|V-hard/deadline-dp.*`, test in `tests/test_benchmark.py`.

### Research log, 2026-12-27 (29): how the gap to the optimum is spread over tasks (Exp 56 values)

Per task of the headline settings, optimum minus our router's exact on-time probability:
- V-soft (900 tasks): mean 1.09 points; over 1 point on 36.1 % of tasks, over 5 on 2.2 %, over 10 on 0.2 %
  (largest 12.5). Health-aware A* is more than 5 points below the optimum on 54.4 % of tasks, more than 10 on 34.4 %.
- V-hard (1,800 tasks): mean 0.49; over 1 point on 17.3 %, over 5 on 0.4 %, over 10 on 0.1 % (largest 10.4).
  Health-aware A*: over 5 points on 47.3 %, over 10 on 36.8 %.
- So the near-optimality of our router is task by task, not an average of wins and losses: on 98-99.6 % of tasks
  it is within 5 points of the best possible. Minimising expected time is a close stand-in for maximising the
  on-time chance here, because retry delays are geometric and the deadline is 1.5 x the least time.

Files: `results/deadline_optimum/gap_distribution.md`.

## Protocol as documented in the script

`experiments/exp56_deadline_optimum.py`:

```text
Experiment 56: how far is each router from the best on-time rate any router can reach?

`deadline-dp` (medabench/routers.py) maximises the probability of arriving by the v1.0 deadline
ceil(1.5 T) by dynamic programming over (state, time left). On the mean-health tracks the sensor is
exact, so its value at the start state is the highest on-time probability any router can have on that
task. For every task of V-soft and V-hard we compute, without dice:
  * the optimum (the DP value at the start, deadline left),
  * the exact on-time probability of each planner's fixed route (time to the goal is a sum of
    duration x geometric number of tries per step; its distribution is convolved up to the deadline),
and report the expected headline (mean over the medium + hard settings of Exp 34) and the gap to the
optimum. Separately, `python -m medabench.score --router deadline-dp --track V-soft` puts the policy on
the dice-based leaderboard.

    python experiments/exp56_deadline_optimum.py           # exact values
    python experiments/exp56_deadline_optimum.py --dice    # after scoring deadline-dp on V-soft and V-hard
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp56_deadline_optimum.py           # exact values
python experiments/exp56_deadline_optimum.py --dice    # after scoring deadline-dp on V-soft and V-hard
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp56_deadline_optimum.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/deadline_optimum` (22 files): `SUMMARY.md`, `SUMMARY_adaptive.md`, `SUMMARY_expected_time_exact.md`, `SUMMARY_pick_on_time.md`, `V-hard-elfar-real-alt1_pick_long.csv`, `V-hard-elfar-real_adaptive_long.csv`, `V-hard-elfar-real_pick_long.csv`, `V-hard-elfar_adaptive_long.csv`, `V-hard-elfar_pick_long.csv`, `V-hard_adaptive_long.csv`, `V-hard_dice_long.csv`, `V-hard_exact.npy`, `V-hard_pick_long.csv`, `V-soft-elfar-real-alt1_pick_long.csv`, `V-soft-elfar-real_pick_long.csv`, `V-soft-elfar_adaptive_long.csv`, `V-soft-elfar_pick_long.csv`, `V-soft_adaptive_long.csv`, `V-soft_dice_long.csv`, `V-soft_exact.npy`, `V-soft_pick_long.csv`, `gap_distribution.md`
