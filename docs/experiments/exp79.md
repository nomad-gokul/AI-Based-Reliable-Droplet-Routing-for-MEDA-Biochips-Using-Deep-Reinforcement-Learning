# Experiment 79: A cheap catch-up rule instead of the deadline-aware DP

[<- Experiment 78](exp78.md) · [All experiments](README.md) · [Experiment 80 ->](exp80.md)

| | |
|---|---|
| **In one line** | A cheap catch-up rule instead of the deadline-aware DP |
| **Type** | Negative result |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp79_catchup.py`](../../experiments/exp79_catchup.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/catchup`](../../results/catchup) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (44): a cheap catch-up rule instead of the deadline-aware DP (Experiment 79, negative)

`hv-catchup` (`medabench/routers.py`): follow our route; once the expected time of the rest exceeds the time left to
the deadline, re-plan the rest with the time-only cost (the fastest route, ignoring retries). 5 dice per task,
headline settings: V-hard-elfar ours 30.1 %, catch-up 20.6 %, DP 32.2 %; V-soft 47.8 %, 38.7 %, 49.1 %; catch-up
minus ours -9.5 [-10.5, -8.5] and -9.1 [-10.2, -8.0]. A strong negative result: gambling on the fastest route when
behind loses badly, because on hard tasks the expected time already exceeds the deadline at the start and the
health-blind route fails more. The DP's small gain comes from weighing each step's risk against the time left,
which a switch rule cannot imitate; the DP itself (tens of ms) is the practical deadline-aware router.

Files: `medabench/routers.py` (HVCatchUp), `experiments/exp79_catchup.py`, `results/catchup/`.

## Protocol as documented in the script

`experiments/exp79_catchup.py`:

```text
Experiment 79: a cheap catch-up rule against the deadline-aware DP (V-hard-elfar, V-soft; 5 dice per task).

`hv-catchup` (medabench/routers.py) follows our route and, once the expected time of the rest exceeds the time left
to the deadline, re-plans the rest with the time-only cost. Compared with our router and the deadline-aware DP on the
headline settings (frozen Exp 34 tiers), paired over tasks.

    python experiments/exp79_catchup.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp79_catchup.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp79_catchup.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/catchup` (1 files): `SUMMARY.md`
