# Experiment 22: Reshaping headroom in Liang et al.'s simulator

[<- Experiment 21](exp21.md) · [All experiments](README.md) · [Experiment 23 ->](exp23.md)

| | |
|---|---|
| **Question** | Before building a planner: how much could droplet reshaping help locally in meda-env (7x7 vs 6x8/8x6/5x10/10x5 at the same centre)? |
| **Result** | Local headroom is small: +0.01 to +0.03 move-success probability, about 5 % fewer expected tries per move on the half-degradable chip. Fully degradable chips die after ~1,000 games whatever the shape. Path-level gain not measured yet (backlog S2). |
| **Type** | Negative result |
| **When** | 8 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp22_reshape_headroom.py`](../../experiments/exp22_reshape_headroom.py) |
| **Library code** | [`medaroute/liang_env.py`](../../medaroute/liang_env.py) |
| **Results** | [`results/liang_reshape/`](../../results/liang_reshape/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-08: A1, droplet reshaping in Liang et al.'s simulator (Experiment 22)

Backlog item: A1 (done).

What was done
- `medaroute/liang_env.py`: a droplet may now change shape in Liang et al.'s simulator, without
  editing their `meda.py`. `SHAPES` = 7x7, 6x8, 8x6, 5x10, 10x5 (area within one electrode of 49,
  since an exact 49 is only 7x7 or 1x49; aspect ratio at most 2). Actions 0-7 are their moves,
  action 8 + k reshapes to `SHAPES[k]` around the same centre (shifted onto the chip at the edges).
  A `ShapedDroplet` subclass of their `Droplet` allows rectangles and keeps radius 3, so their
  arrival and too-close rules are unchanged. A reshape succeeds with the mean health of the NEW
  footprint (their `getMoveProb` is wrapped on the env instance). New: `enable_reshaping`,
  `step_shaped`, `footprint`, `shape_prob_maps`, and `run_episode(..., reshape=True)`.
  On arrival a droplet becomes their 7x7 goal droplet (their own rule).
- `tests/test_liang_reshape.py`, 6 tests: area and aspect kept, footprint on the chip and centred,
  3,000 random moves/reshapes keep the shape and stay on the chip, reshape success uses the new
  footprint (never succeeds onto dead electrodes, always onto healthy ones), probability maps equal
  their own `getMoveProb`, and with reshaping enabled but unused 40 games give exactly the same
  results, usage and health as their unchanged simulator. Full suite: 53 passed.
- Experiment 22 (`experiments/exp22_reshape_headroom.py`, 87 s on 10 processes): how much reshaping
  could help before building the planner. Experiment 21 protocol (30x60 chip, 2 droplets, 2,000 games
  in a row per chip, 5 chips per setting), health-aware planner WITHOUT reshaping; at every step of
  every unfinished droplet: move-success probability of its 7x7 footprint vs the best of the 5 shapes
  at the same centre. Mean over 5 chips, +- = 95% CI (t, 4 df).

| degrade | games | all arrived | p (7x7) | p (best shape) | gain | steps with gain > 0.05 | expected tries per move 7x7 -> best |
|---|---|---|---|---|---|---|---|
| 0.5 | 1-500 | 96.5% | 0.833 | 0.849 | +0.016 +- 0.002 | 5.7% | 1.22 -> 1.20 |
| 0.5 | 501-1000 | 95.9% | 0.655 | 0.682 | +0.027 +- 0.002 | 18.3% | 1.55 -> 1.49 |
| 0.5 | 1001-1500 | 95.5% | 0.601 | 0.631 | +0.030 +- 0.003 | 21.4% | 1.69 -> 1.61 |
| 0.5 | 1501-2000 | 95.7% | 0.582 | 0.613 | +0.030 +- 0.002 | 22.8% | 1.75 -> 1.66 |
| 1.0 | 1-500 | 94.3% | 0.525 | 0.544 | +0.019 +- 0.001 | 6.8% | 2.53 -> 2.37 |
| 1.0 | 501-1000 | 57.5% | 0.141 | 0.156 | +0.015 +- 0.001 | 4.0% | 11.55 -> 9.72 |
| 1.0 | 1001-1500 | 16.8% | 0.067 | 0.079 | +0.012 +- 0.001 | 1.9% | 29.83 -> 20.49 |
| 1.0 | 1501-2000 | 5.8% | 0.042 | 0.052 | +0.009 +- 0.001 | 0.8% | 57.49 -> 33.25 |

What this says (honestly)
- The LOCAL headroom (same centre, best shape) is small: +0.01 to +0.03 in move-success probability,
  about 5% fewer expected tries per move on the half-degradable chip. Most of the chip wears evenly
  under a 7x7 droplet, and every shape covers ~49 of the same random electrodes.
- With every electrode degradable (degrade 1.0) the chip is dead after ~1,000 games (p ~ 0.04 under
  any shape); reshaping cannot rescue it. The larger drop in expected tries there (57 -> 33) comes
  from a few nearly dead positions (1/p is convex, p clipped at 1e-3), not from a broad gain: do not
  quote it as a headline.
- Not measured yet: the path-level gain. A reshaped droplet can take routes the 7x7 cannot use well
  (thin shapes along a worn corridor's healthy edge), which a planner over (position, shape) can
  exploit. Experiment 9 found its gain mostly that way. This is what A2 measures.

Files: `medaroute/liang_env.py`, `tests/test_liang_reshape.py`, `experiments/exp22_reshape_headroom.py`,
`results/liang_reshape/` (headroom_steps.csv per chip and quarter, headroom_summary.csv, run_log.txt).
Liang's `meda.py` stays in `data/liang_meda_env/` (gitignored, downloaded on first use).

Next step: A2. Cost-to-go over (centre, shape) in this simulator (states 30x60x5, moves keep the
shape, reshape actions with 1 / p(new footprint)), plug into PlannerAgent; pilot on 2 droplets,
degrade 0.5, 5 chips x 2,000 games against the Experiment 21 health-aware planner on the same games.
If the gain stays under ~1 point of arrival rate, note it as a negative result for random
degradation and test a structured-wear chip (worn corridors) before A3.

## Protocol as documented in the script

`experiments/exp22_reshape_headroom.py`:

```text
Experiment 22 - how much could droplet reshaping help in Liang et al.'s simulator? (backlog A1)

medaroute/liang_env.py now lets a 7 x 7 droplet change to an equal-area rectangle
(SHAPES: 7x7, 6x8, 8x6, 5x10, 10x5; a reshape succeeds with the mean health of the new
footprint). Before building the reshaping planner (A2), this measures the headroom on the
chips of Experiment 21's protocol: the health-aware planner (no reshaping) plays 2,000 games
in a row on one chip (30 x 60, 2 droplets), and at every step of every unfinished droplet we
record the move-success probability of its 7 x 7 footprint and that of the best of the five
shapes at the same centre. Nothing here changes how the games are played.

  python experiments/exp22_reshape_headroom.py            # 2 droplets, degrade 0.5 / 1.0, chips 0-4
Outputs: results/liang_reshape/headroom_steps.csv (per game quarter), headroom_summary.csv
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp22_reshape_headroom.py            # 2 droplets, degrade 0.5 / 1.0, chips 0-4
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp22_reshape_headroom.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--agents` | `2` | int |  |
| `--degrade` | `[0.5, 1.0]` | float (nargs +) |  |
| `--chips` | `[0, 1, 2, 3, 4]` | int (nargs +) |  |
| `--games` | `2000` | int |  |
| `--procs` | `10` | int |  |

## Result files in the repository

- `results/liang_reshape/` (3 files): `headroom_steps.csv`, `headroom_summary.csv`, `run_log.txt`
