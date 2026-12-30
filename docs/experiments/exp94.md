# Experiment 94: Joint planning with a much smaller search limit

[<- Experiment 93](exp93.md) · [All experiments](README.md) · [Experiment 95 ->](exp95.md)

| | |
|---|---|
| **In one line** | Joint planning with a much smaller search limit |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp94_cbs_budget.py`](../../experiments/exp94_cbs_budget.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py), [`medabench/api.py`](../../medabench/api.py) |
| **Results** | [`results/m_hard/SUMMARY_cbs_budget.md`](../../results/m_hard/SUMMARY_cbs_budget.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (59): joint planning with a much smaller search limit (Experiment 94)

CBS node limit of joint planning (120 in joint-hv-reshaping) set to 5 and 20 (`joint-hv-nodes-5`, `-20`); routable
headline tasks of M-hard, 2 x deadline, one die; planning time of the plan itself (ms, four workers on four cores):
  | node limit | on time | vs 120 | planning ms, median | 90th percentile |
  |---|---|---|---|---|
  | 5 | 88.5 % | +1.6 [-1.4, +4.8] | 135 | 2015 |
  | 20 | 88.5 % | +1.6 [+0.0, +3.9] | 269 | 4959 |
  | 120 | 87.0 % | +0.0 | 421 | 26315 |

What this says
- A small search limit costs nothing on walled chips (if anything it is slightly better: when CBS runs out of nodes
  it falls back to prioritised space-time planning, which is good here) and cuts the 90th-percentile planning time
  13x. Joint planning does not need a long search to win; for a real-time controller, a limit of 5 to 20 nodes is
  the practical setting.
- The difference between limits is within one die's noise; the reference router keeps 120.

Files: `medabench/multi.py` (`max_nodes`, joint-hv-nodes-5/20), `experiments/exp94_cbs_budget.py`,
`results/m_hard/SUMMARY_cbs_budget.md`.

## Protocol as documented in the script

`experiments/exp94_cbs_budget.py`:

```text
Experiment 94: joint planning under a planning-time budget. The CBS node limit (120 in joint-hv-reshaping) set to
5 and 20; on-time rate (2 x deadline, one die) on the routable headline tasks of M-hard and the planning time of
`begin` (ms, one core per worker).

    python experiments/exp94_cbs_budget.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp94_cbs_budget.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp94_cbs_budget.py`**

_No command-line options (settings are fixed in the script)._
