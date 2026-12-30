# Experiment 43: Decision time

[<- Experiment 42](exp42.md) · [All experiments](README.md) · [Experiment 44 ->](exp44.md)

| | |
|---|---|
| **In one line** | Decision time |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp43_decision_time.py`](../../experiments/exp43_decision_time.py) |
| **Library code** | [`medabench/api.py`](../../medabench/api.py), [`medabench/tracks.py`](../../medabench/tracks.py) |
| **Results** | [`results/decision_time`](../../results/decision_time), [`results/reachable`](../../results/reachable) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (6): decision time (Experiment 43); how many wall tasks can be routed at all (Experiment 44)

Experiment 43 (median ms per task over 50 tasks of V-soft at 20 / 50 / 80 % blocked, one core, other jobs running)
- A* 0.5 / 0.6 / 0.8; health-aware A* 0.6 / 1.6 / 2.8; Keszocze 2017 1.1 / 1.2 / 1.4; Shiro 2022 1.7 / 2.0 / 2.6;
  ours 2.6 / 5.4 / 8.9; Elfar 2023 (rebuilt, inference at every step) 12.6 / 25.5 / 86.9.
- Our router costs about 3-5x health-aware A* and stays under 10 ms per task; the planners are not slower than the
  learned router, so speed is no argument for DRL here.

Experiment 44 (chips with walls, 300 tasks per level; a path exists with A* over position and shape, health ignored)

  | blocked | fixed 3x4 | 2:1 shapes | 3:1 shapes |
  |---|---|---|---|
  | 6 % | 74.3 % | 89.3 % | 99.7 % |
  | 8 % | 44.0 % | 63.7 % | 90.7 % |
  | 10 % | 26.3 % | 39.7 % | 78.0 % |
  | 12 % | 14.3 % | 25.0 % | 50.7 % |
  | 15 % | 8.7 % | 13.0 % | 28.7 % |

- At 10 % walls the long 2x6 / 6x2 shapes make twice as many tasks routable as the 2:1 library (78.0 % against
  39.7 %). Most of the legacy reshaping gain on wall chips (+26.2 pts) was this reachability, which Elfar's limit
  against splitting removes; under 2:1 the gain (+13.9) is still real and comes from reachability (39.7 % against
  26.3 % for a fixed shape) plus better timing.
- Benchmark consequence: on wall tracks the eventual-success ceiling is set by reachability, not by the router;
  the per-level reachable share should be reported next to the scores (the excluded tier does this only roughly).

Files: `experiments/exp43_decision_time.py`, `experiments/exp44_reachable.py`, `results/decision_time/`,
`results/reachable/`.

## Protocol as documented in the script

`experiments/exp43_decision_time.py`:

```text
Experiment 43: decision time of each router.

Wall-clock time a router spends deciding (planning, or policy inference for the learned routers)
per task, on 50 tasks each of V-soft at 20 %, 50 % and 80 % blocked, one CPU core, everything else
as in the benchmark (the actuator's own time is not counted for planners, which plan once; for the
step-by-step learned routers the whole route() call is timed, which includes their inference at
every step). Measured while other jobs ran on the machine, so read the numbers as relative.

    python experiments/exp43_decision_time.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp43_decision_time.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp43_decision_time.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/decision_time` (2 files): `SUMMARY.md`, `SUMMARY_scale.md`
- `results/reachable` (7 files): `SUMMARY.md`, `SUMMARY_V-hard-elfar-r.md`, `SUMMARY_V-hard-r.md`, `SUMMARY_routable_dice.md`, `SUMMARY_v_hard_routable.md`, `V-hard-elfar-r_long.csv`, `V-hard-r_long.csv`
