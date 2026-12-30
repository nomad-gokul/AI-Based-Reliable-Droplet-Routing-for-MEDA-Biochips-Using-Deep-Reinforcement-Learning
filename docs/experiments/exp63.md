# Experiment 63: Four droplets at once

[<- Experiment 62](exp62.md) · [All experiments](README.md) · [Experiment 64 ->](exp64.md)

| | |
|---|---|
| **In one line** | Four droplets at once |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp63_four_droplets.py`](../../experiments/exp63_four_droplets.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/four_droplets`](../../results/four_droplets), [`results/benchmark/M-k4`](../../results/benchmark/M-k4) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (26): four droplets at once (Experiment 63)

New track variant M-k4 (4 droplets, 30 / 40 / 50 % blocked, 100 tasks each, deadline 2 x, frozen). For 4 droplets
`joint-on-time` tries 5 droplet orders (longest first, its rotations, shortest first) instead of all 24.
  | setting | sequential health-aware A* | sequential reshaping | joint planning | joint, plan chosen for the deadline |
  |---|---|---|---|---|
  | 30 % | 44.0 % | 49.0 % | 91.0 % | 94.0 % |
  | 40 % | 23.0 % | 36.0 % | 74.0 % | 79.0 % |
  | 50 % | 14.0 % | 17.0 % | 35.0 % | 35.0 % |
  | mean | 27.0 % | 34.0 % | 66.7 % | 69.3 % |
Against joint planning: sequential reshaping -32.7 [-38.7, -26.7], sequential health-aware A* -39.7, deadline-aware
plan choice +2.7 [-0.3, +5.7] (100 tasks per setting, one die, so the interval is wide).

What this says
- With 4 droplets, planning them jointly is worth twice the on-time rate of planning them one after another (66.7 %
  against 34.0 %); the gap grows with the number of droplets (Exp 34 at 2-3 droplets: 11.4 points).
- No collapse at 4 droplets for joint planning (the collapse in the backlog, S4, was in Liang et al.'s simulator
  with a greedy planner).
- The deadline-aware plan choice keeps its sign (+2.7) but is not significant on 300 tasks with one die.
- With 5 dice per task (Experiment 68, `experiments/exp68_four_droplets_dice.py`): joint planning 65.3 %, plan chosen
  for the deadline 67.7 %, +2.4 [+0.6, +4.1] points: significant, and the same size as on M (Exp 61).

Files: `medabench/tracks.py` (M-k4), `medabench/tasks/M-k4.json`, `medabench/multi.py` (order list for k > 3),
`experiments/exp63_four_droplets.py`, `results/four_droplets/`, `results/benchmark/M-k4/`.

## Protocol as documented in the script

`experiments/exp63_four_droplets.py`:

```text
Experiment 63: four droplets at once (track variant M-k4: 30, 40, 50 % blocked, 100 tasks each, deadline 2 x).

Sequential health-aware A*, sequential reshaping, joint planning and joint planning with the deadline-aware plan
choice (Exp 61; with 4 droplets it tries 5 droplet orders instead of all 24). Tiers from this set's own results;
paired bootstrap against joint planning.

    python experiments/exp63_four_droplets.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp63_four_droplets.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp63_four_droplets.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/four_droplets` (3 files): `M-k4_long.csv`, `SUMMARY.md`, `dice.npy`
- `results/benchmark/M-k4` (12 files): `joint-hv-nodes-5.json`, `joint-hv-nodes-5.npz`, `joint-hv-reshaping.json`, `joint-hv-reshaping.npz`, `joint-on-time-fast.json`, `joint-on-time-fast.npz`, `joint-on-time.json`, `joint-on-time.npz`, `seq-health-astar.json`, `seq-health-astar.npz`, `seq-hv-reshaping.json`, `seq-hv-reshaping.npz`
