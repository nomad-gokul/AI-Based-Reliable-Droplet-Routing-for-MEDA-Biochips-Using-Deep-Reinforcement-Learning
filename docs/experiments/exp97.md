# Experiment 97: Five droplets

[<- Experiment 96](exp96.md) · [All experiments](README.md) · [Experiment 98 ->](exp98.md)

| | |
|---|---|
| **In one line** | Five droplets |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp97_five_droplets.py`](../../experiments/exp97_five_droplets.py) |
| **Library code** | [`medabench/api.py`](../../medabench/api.py), [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/five_droplets`](../../results/five_droplets) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (62): five droplets (Experiment 97)

M-k4's tasks with k = 5 (the most the 30 x 30 chip places), 30-50 % blocked, 100 tasks per level, one die, on time
at 2 x the least time; planning time of the joint plan (ms, four workers on four cores):
  | router | on time | vs joint planning | planning ms, median | 90th pct |
  |---|---|---|---|---|
  | sequential health-aware A* | 13.0 % | -41.3 [-46.7, -36.0] | - | - |
  | sequential reshaping (ours) | 17.0 % | -37.3 [-43.0, -31.7] | - | - |
  | joint planning, CBS limit 5 | 54.7 % | +0.3 [-1.3, +2.0] | 1061 | 4174 |
  | joint planning (ours) | 54.3 % | +0.0 | 3511 | 11264 |
  | joint-on-time | 60.7 % | +6.3 [+3.0, +9.7] | 8445 | 25615 |

What this says
- The joint planning lead over sequential routing grows with the number of droplets: +11.4 with 2-3 droplets (M),
  +32.7 with 4 (M-k4), +37.3 with 5; sequential routing with reshaping falls to 17 %.
- The deadline-aware plan choice gains more as droplets are added: +1.6 (M), +2.7 (M-k4), +6.3 here, the first
  interval clearly above zero on one die.
- The 5-node limit still loses nothing (+0.3) at a third of the planning time.

Files: `experiments/exp97_five_droplets.py`, `results/five_droplets/`.

## Protocol as documented in the script

`experiments/exp97_five_droplets.py`:

```text
Experiment 97: five droplets (the most the 30 x 30 chip places; 30, 40, 50 % blocked, 100 tasks each, one die), as
M-k4 (Exp 63) with k = 5; on time at 2 x the least time, and the planning time of joint routers (`_cbs`, ms).

    python experiments/exp97_five_droplets.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp97_five_droplets.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp97_five_droplets.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/five_droplets` (3 files): `SUMMARY.md`, `dice.npy`, `on_time.npy`
