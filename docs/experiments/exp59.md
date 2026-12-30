# Experiment 59: The gap to the optimum at other deadlines

[<- Experiment 58](exp58.md) · [All experiments](README.md) · [Experiment 60 ->](exp60.md)

| | |
|---|---|
| **In one line** | The gap to the optimum at other deadlines |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp59_optimum_by_deadline.py`](../../experiments/exp59_optimum_by_deadline.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py) |
| **Results** | [`results/optimum_by_deadline`](../../results/optimum_by_deadline) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (22): the gap to the optimum at other deadlines (Experiment 59)

Exact values as in Exp 56 at deadlines 1.25, 1.5 and 2 x the least time; headline levels = those whose optimum
lies between 10 % and 85 % at that deadline.
  | track | deadline | optimum | ours | gap | next best (its gap) |
  |---|---|---|---|---|---|
  | V-soft | 1.25 x | 41.2 % | 39.7 % | 1.5 | Shiro 2022 (12.0) |
  | V-soft | 1.5 x | 47.8 % | 46.7 % | 1.1 | health-aware A* (9.4) |
  | V-soft | 2 x | 47.6 % | 46.7 % | 0.9 | health-aware A* (7.1) |
  | V-hard | 1.25 x | 25.4 % | 24.6 % | 0.8 | Shiro 2022 (5.5) |
  | V-hard | 1.5 x | 52.4 % | 51.9 % | 0.5 | Shiro 2022 (5.6) |
  | V-hard | 2 x | 34.6 % | 34.6 % | 0.0 | Shiro 2022 (0.3) |

What this says
- Our router stays within 1.5 points of the optimum at every deadline; a tighter deadline does not open headroom on
  V. The other routers' gaps change a lot with the deadline (Shiro: 12.0 at 1.25 x on soft chips, 0.3 at 2 x on
  walled chips), so 1.5 x remains a good choice: it separates the published routers on both tracks.
- With a generous deadline on walled chips (2 x, 8-15 % walls) health hardly matters: Shiro's time-only router is
  0.3 points from the optimum. The 1.5 x deadline is what makes health count there.

Files: `experiments/exp59_optimum_by_deadline.py`, `experiments/exp56_deadline_optimum.py` (slack argument),
`results/optimum_by_deadline/`.

## Protocol as documented in the script

`experiments/exp59_optimum_by_deadline.py`:

```text
Experiment 59: does the gap to the optimum grow with a tighter deadline? (which deadline keeps V discriminative)

Experiment 56's exact computation (deadline-aware DP value against each planner's fixed route, no dice) at
deadlines of 1.25, 1.5 (v1.0) and 2 x the least time, on all levels of V-soft and V-hard; the headline is the
mean over the levels whose optimum lies between 10 % and 85 % at that deadline (medium + hard by the optimum).

    python experiments/exp59_optimum_by_deadline.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp59_optimum_by_deadline.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp59_optimum_by_deadline.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/optimum_by_deadline` (7 files): `SUMMARY.md`, `V-hard_s1.25.npy`, `V-hard_s1.5.npy`, `V-hard_s2.npy`, `V-soft_s1.25.npy`, `V-soft_s1.5.npy`, `V-soft_s2.npy`
