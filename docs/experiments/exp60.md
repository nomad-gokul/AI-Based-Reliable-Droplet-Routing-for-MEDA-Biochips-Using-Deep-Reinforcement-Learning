# Experiment 60: Where the headroom is on the multi-droplet track

[<- Experiment 59](exp59.md) · [All experiments](README.md) · [Experiment 61 ->](exp61.md)

| | |
|---|---|
| **In one line** | Where the headroom is on the multi-droplet track |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp60_multi_headroom.py`](../../experiments/exp60_multi_headroom.py) |
| **Library code** | [`medabench/api.py`](../../medabench/api.py), [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/multi_headroom`](../../results/multi_headroom) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (23): where the headroom is on the multi-droplet track (Experiment 60)

Exact bounds per task of the headline settings of M (deadline 2 x, `experiments/exp60_multi_headroom.py`): the
independence bound is the product over droplets of each droplet's deadline-aware optimum alone on the chip (other
droplets only remove options and each droplet has its own dice, so no router can expect more); "ours alone" is
the product of each droplet's own expected-time route as if the others were absent; "joint plan's routes" is the
product of the exact on-time probabilities of the move sequences joint planning (CBS) gives each droplet,
ignoring waiting at run time; joint planning is also measured with 5 dice per task (the frozen board uses one).
  | setting | bound | ours alone | joint plan's routes | joint, 5 dice | joint, board (1 die) | routing | detours | execution |
  |---|---|---|---|---|---|---|---|---|
  | 2 droplets, 40 % | 89.6 % | 88.7 % | 85.9 % | 84.7 % | 81.0 % | 0.8 | 2.9 | 1.2 |
  | 2 droplets, 50 % | 58.2 % | 57.1 % | 51.0 % | 47.8 % | 42.5 % | 1.1 | 6.0 | 3.2 |
  | 2 droplets, 60 % | 20.2 % | 19.3 % | 16.7 % | 16.2 % | 18.5 % | 0.9 | 2.6 | 0.5 |
  | 3 droplets, 40 % | 91.3 % | 90.4 % | 83.9 % | 77.8 % | 75.5 % | 0.9 | 6.5 | 6.1 |
  | 3 droplets, 50 % | 54.9 % | 53.6 % | 42.6 % | 38.0 % | 39.5 % | 1.3 | 11.0 | 4.6 |
  | 3 droplets, 60 % | 14.9 % | 14.1 % | 10.7 % | 9.6 % | 13.5 % | 0.8 | 3.4 | 1.1 |
  | headline | 54.9 % | 53.9 % | 48.5 % | 45.7 % | 45.1 % | 1.0 | 5.4 | 2.8 |

What this says
- Of the 9.2 points between the bound and joint planning (5 dice), 1.0 is each droplet's own route, 5.4 is the
  detours the joint plan takes to keep droplets apart, and 2.8 is lost while running the plan (waiting on the
  planned order after failed moves). Coordination, not routing, is where M has headroom.
- A probe on 2 droplets at 50 % found droplets wait on each other for only about 1 time step per task, so the
  execution loss is mostly the planned order itself (a droplet that fails early delays those planned after it),
  not idle waiting.
- First pass of this entry used the board's single die and put the interaction gap at 8.8 points; with 5 dice
  it is 8.2 (5.4 + 2.8). Single-die noise on M is as large as on V-soft (Exp 50).
- The bound is not reachable in general (droplets that must cross pay something). Exp 42's plan critic recovered
  3.5-3.8 points; the next step is to pick among joint plans by their exact on-time probability (the product of
  the per-droplet values used here, cheap to compute) instead of by expected time.

Files: `experiments/exp60_multi_headroom.py`, `results/multi_headroom/`.

## Protocol as documented in the script

`experiments/exp60_multi_headroom.py`:

```text
Experiment 60: where is the headroom on the multi-droplet track?

For every task of the headline settings of track M (2 and 3 droplets, 40-60 % blocked; deadline 2 x the
least time of the slowest droplet) we compute exactly, without dice:
  * the independence bound: the product over droplets of each droplet's deadline-aware optimum alone on the
    chip (Experiment 56's DP). Other droplets only remove options (spacing, no merging), and each droplet's
    moves have their own dice, so no router can expect more;
  * ours alone: the product of the on-time probabilities of each droplet's own expected-time route, as if
    the others were not there;
  * the joint plan's own routes: the product of the exact on-time probabilities of the move sequences that
    joint planning (CBS) gives each droplet, ignoring any waiting at run time;
and compare with the measured joint on-time rate of joint planning with 5 dice per task (the frozen board uses
one die; Exp 50). The gaps split the headroom into routing (bound - ours alone), detours the joint plan takes
to keep droplets apart (ours alone - joint plan's routes) and execution (joint plan's routes - measured).

    python experiments/exp60_multi_headroom.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp60_multi_headroom.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp60_multi_headroom.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/multi_headroom` (3 files): `M_long.csv`, `SUMMARY.md`, `exact.npy`
