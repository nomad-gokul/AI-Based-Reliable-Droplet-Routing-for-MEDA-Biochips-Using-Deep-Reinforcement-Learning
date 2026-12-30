# Experiment 52: A reshaping planner in Liang et al.'s simulator

[<- Experiment 51](exp51.md) · [All experiments](README.md) · [Experiment 53 ->](exp53.md)

| | |
|---|---|
| **In one line** | A reshaping planner in Liang et al.'s simulator |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp52_liang_reshape_planner.py`](../../experiments/exp52_liang_reshape_planner.py) |
| **Results** | [`results/liang_reshape_planner`](../../results/liang_reshape_planner) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (16): a reshaping planner in Liang et al.'s simulator (Experiments 52 and 53, backlog S2)

What was built
- `liang_env.ShapedCostToGo`: expected steps to the goal over (shape, centre) for the five equal-area shapes
  (7x7, 6x8, 8x6, 5x10, 10x5); a move keeps the shape and succeeds with the mean health of the current
  footprint (their rule), a reshape succeeds with the mean health of the new one. With the 7x7 shape alone it
  equals the Experiment 21 cost-to-go exactly (new test).
- `liang_env.ShapedPlannerAgent`: the Experiment 21 planner (urgency order, spacing penalty) with the reshapes as
  extra actions. Pilot bug found and fixed: two droplets meeting head-on used reshapes (which keep the centre) as a
  cheap way to wait and swapped shapes until the step limit; a reshape is now taken only when it lies on a best
  path from the current state (new test).

Experiment 52 (Liang's own wear model, 2 droplets, 5 chips x 2,000 games in a row, each method wears its own chip)
  | degrade | games | planner | reshaping planner | gain (95 % CI over chips) |
  |---|---|---|---|---|
  | 0.5 | 1-500 | 96.5 % | 96.1 % | -0.4 +- 0.5 |
  | 0.5 | 1501-2000 | 95.7 % | 96.3 % | +0.6 +- 0.6 |
  | 1.0 | 501-1000 | 57.5 % | 60.1 % | +2.6 +- 2.5 |
  | 1.0 | 1501-2000 | 5.8 % | 6.4 % | +0.5 +- 1.3 |
- The planner reshapes on about 0.2 % of droplet steps (first 600 games, degrade 0.5).

Experiment 53 (no wear; patches of nearly dead electrodes, health 0.05, covering a fraction b; 5 chips x 500 tasks)
  | blocked | planner | reshaping planner | gain |
  |---|---|---|---|
  | 0.05 | 95.5 % | 95.4 % | -0.1 +- 0.3 |
  | 0.10 | 95.2 % | 95.0 % | -0.2 +- 0.4 |
  | 0.20 | 90.8 % | 91.2 % | +0.4 +- 1.4 |
  | 0.30 | 87.1 % | 88.2 % | +1.1 +- 2.2 |

What this says
- A negative result, as the backlog predicted for gains under about 1 point: in Liang et al.'s simulator
  reshaping alone gains at most about 1 point, none significant.
- It agrees with the ablation on our benchmark (Exp 35): under the mean-health move model, shape without
  shape-dependent speed adds nothing; our router's gain there comes from health and speed, and from shape only
  with walls (V-hard). Liang's simulator has neither speed that depends on the shape nor walls a 7x7 droplet
  must squeeze past (its move probability averages 49 electrodes, so a patch only slows the droplet).
- For the paper: a sentence in the discussion, "the shape gain needs either hard obstacles or shape-dependent
  speed; on a mean-health chip without them (Liang 2021) it is within 1 point".

Files: `medaroute/liang_env.py` (ShapedCostToGo, ShapedPlannerAgent), `tests/test_liang_reshape.py` (2 tests),
`experiments/exp52_liang_reshape_planner.py`, `experiments/exp53_liang_blocked_reshape.py`,
`results/liang_reshape_planner/`.

## Protocol as documented in the script

`experiments/exp52_liang_reshape_planner.py`:

```text
Experiment 52 - a health-aware reshaping planner in Liang et al.'s simulator (backlog S2 / A2).

Experiment 22 found little local headroom for reshaping in Liang et al.'s simulator (+0.01 to +0.03
move-success probability at the same centre). This measures the path-level gain: ShapedPlannerAgent
plans over (shape, centre) with the four equal-area reshapes as extra actions, against the
Experiment 21 health-aware planner, on the same chips (same seed, so the same degradable electrodes)
and the same task list, 2,000 games in a row per chip so the chips wear as the router uses them.
Each method wears its own copy of the chip.

  python experiments/exp52_liang_reshape_planner.py --agents 2 --degrade 0.5 1.0
Outputs: results/liang_reshape_planner/games_<n>.csv (per game) and SUMMARY.md
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp52_liang_reshape_planner.py --agents 2 --degrade 0.5 1.0
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp52_liang_reshape_planner.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--agents` | `[2]` | int (nargs +) |  |
| `--degrade` | `[0.5, 1.0]` | float (nargs +) |  |
| `--chips` | `[0, 1, 2, 3, 4]` | int (nargs +) |  |
| `--games` | `2000` | int |  |
| `--procs` | `4` | int |  |

## Result files in the repository

- `results/liang_reshape_planner` (4 files): `SUMMARY_2.md`, `SUMMARY_blocked.md`, `blocked_games.csv`, `games_2.csv`
