# Experiment 90: M-hard at other deadlines

[<- Experiment 89](exp89.md) · [All experiments](README.md) · [Experiment 91 ->](exp91.md)

| | |
|---|---|
| **In one line** | M-hard at other deadlines |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp90_m_hard_deadline.py`](../../experiments/exp90_m_hard_deadline.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/shapes.py`](../../medaroute/shapes.py), [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/benchmark/M-hard`](../../results/benchmark/M-hard), [`results/m_hard/SUMMARY_deadline.md`](../../results/m_hard/SUMMARY_deadline.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (55): M-hard at other deadlines (Experiment 90)

Routable headline tasks of M-hard, one die (stored delivery times), on time at s x the least time:
  | router | 1.5 x | 2 x | 3 x | 4 x |
  |---|---|---|---|---|
  | sequential health-aware A* | 11.0 % | 23.6 % | 32.8 % | 36.2 % |
  | sequential Shiro 2022 | 25.6 % | 51.4 % | 66.9 % | 71.8 % |
  | sequential reshaping (ours) | 30.7 % | 49.3 % | 69.2 % | 74.4 % |
  | joint, fixed shape | 28.9 % | 62.7 % | 80.4 % | 84.9 % |
  | joint, health ignored | 39.3 % | 84.8 % | 94.2 % | 95.8 % |
  | joint, speed ignored | 37.7 % | 86.6 % | 95.8 % | 96.6 % |
  | joint planning (ours) | 44.2 % | 87.0 % | 95.8 % | 96.6 % |
  | joint-on-time | 46.2 % | 92.0 % | 96.6 % | 96.6 % |
Differences against joint planning with 95 % CIs are in `results/m_hard/SUMMARY_deadline.md`.

What this says
- The ranking of the main routers is the same at every deadline; sequential routing never catches up (it still
  misses a quarter of routable tasks at 4 x, where joint planning delivers 97 %), so the gap is coordination, not
  speed.
- On walled chips health and speed matter only at the tightest deadline (1.5 x: -4.8 and -6.5, borderline); at
  2 x and above they are within noise, as Exp 84 found at 2 x. Reshaping matters at every deadline.
- The deadline-aware plan choice gains most at 2 x (+5.0 [+1.9, +8.8] on routable tasks), matching Exp 85.

Files: `experiments/exp90_m_hard_deadline.py`, `results/m_hard/SUMMARY_deadline.md`.

## Protocol as documented in the script

`experiments/exp90_m_hard_deadline.py`:

```text
Experiment 90: M-hard router ranking at other deadlines (1.5, 2, 3 and 4 x the least time), routable tasks of the
headline settings, from the stored per-task delivery times (one die, results/benchmark/M-hard/).

    python experiments/exp90_m_hard_deadline.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp90_m_hard_deadline.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp90_m_hard_deadline.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/benchmark/M-hard` (20 files): `joint-fixed-shape.json`, `joint-fixed-shape.npz`, `joint-health-only.json`, `joint-health-only.npz`, `joint-hv-reshaping.json`, `joint-hv-reshaping.npz`, `joint-on-time-fast.json`, `joint-on-time-fast.npz`, `joint-on-time-replan.json`, `joint-on-time-replan.npz`, `joint-on-time.json`, `joint-on-time.npz`, `joint-time-only.json`, `joint-time-only.npz`, `seq-health-astar.json`, `seq-health-astar.npz`, `seq-hv-reshaping.json`, `seq-hv-reshaping.npz`, `seq-shiro2022.json`, `seq-shiro2022.npz`
