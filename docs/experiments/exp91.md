# Experiment 91: Why routers fail on routable M-hard tasks

[<- Experiment 90](exp90.md) · [All experiments](README.md) · [Experiment 92 ->](exp92.md)

| | |
|---|---|
| **In one line** | Why routers fail on routable M-hard tasks |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp91_seq_failures.py`](../../experiments/exp91_seq_failures.py) |
| **Library code** | [`medabench/api.py`](../../medabench/api.py), [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py) |
| **Results** | [`results/m_hard/SUMMARY_failures.md`](../../results/m_hard/SUMMARY_failures.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (56): why routers fail on routable M-hard tasks (Experiment 91)

Every routable headline task a router did not deliver (one die, stored seeds; every re-run reproduced the stored
result), classified at its end:
  | router | undelivered routable tasks | deadlock, waiting en route | still moving | stuck retrying a worn step |
  |---|---|---|---|---|
  | sequential reshaping (ours) | 37 of 171 | 35 | 2 | 0 |
  | joint planning, fixed shape | 23 of 171 | 22 | 1 | 0 |
  | joint planning (ours) | 5 of 171 | 5 | 0 | 0 |

What this says
- Failures on walled multi-droplet chips are deadlocks, not wear: droplets wait for each other in a corridor and
  re-planning with the others as obstacles finds no way round. No undelivered task ends with a droplet retrying a
  worn electrode, and none ends in a merge.
- It is the same failure as in Liang et al.'s simulator (Exp 73), where all planner failures with more droplets were
  deadlocks; the windowed space-time planner (Exp 74) and joint planning here are the two fixes, and joint planning
  leaves 3 % of routable tasks deadlocked.

Files: `experiments/exp91_seq_failures.py`, `results/m_hard/SUMMARY_failures.md`.

## Protocol as documented in the script

`experiments/exp91_seq_failures.py`:

```text
Experiment 91: why sequential routing fails on routable M-hard tasks. For every routable headline task that a router
does not deliver (one die, the stored seed), re-run it and classify the end: stuck retrying (no droplet moved in the last
100 steps but steps were attempted), deadlock (nothing moved or was attempted; split by whether a parked droplet
sits next to an unfinished droplet's goal), or still moving (oscillation).

    python experiments/exp91_seq_failures.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp91_seq_failures.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp91_seq_failures.py`**

_No command-line options (settings are fixed in the script)._
