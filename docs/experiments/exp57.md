# Experiment 57: What the 3-bit sensor costs

[<- Experiment 56](exp56.md) · [All experiments](README.md) · [Experiment 58 ->](exp58.md)

| | |
|---|---|
| **In one line** | What the 3-bit sensor costs |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp57_sensing_gap.py`](../../experiments/exp57_sensing_gap.py) |
| **Library code** | [`medabench/api.py`](../../medabench/api.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (20): what the 3-bit sensor costs (Experiment 57)

On Elfar et al.'s frontier-set tracks the router sees health through the 3-bit sensor. Exact values under the
true move probabilities, headline settings of Exp 34 (`experiments/exp57_sensing_gap.py`):
  | router | V-hard-elfar | share of oracle | V-soft-elfar | share of oracle |
  |---|---|---|---|---|
  | oracle optimum (true health + deadline-aware DP) | 32.6 % | 100 % | 48.2 % | 100 % |
  | deadline-aware DP on sensed health | 32.5 % | 100 % | 48.2 % | 100 % |
  | ours + bin-midpoint estimate | 30.9 % | 95 % | 46.2 % | 96 % |
  | ours, planned on true health | 30.9 % | 95 % | 46.0 % | 95 % |
  | ours (v1.0, sensed) | 30.4 % | 93 % | 46.0 % | 95 % |
  | health-aware A* | 21.1 % | 65 % | 37.4 % | 77 % |
  | Shiro 2022 | 19.1 % | 59 % | 25.3 % | 52 % |

What this says
- The 3-bit sensor costs almost nothing once the policy is deadline-aware (32.5 against 32.6 %), and costs our
  expected-time router 0.5 points (walls), which the bin-midpoint estimate recovers.
- The remaining gap to the optimum on these tracks (about 2 points) is deadline-awareness, not sensing: larger
  than on the mean-health tracks (0.5-1.1, Exp 56), because the frontier model gives more varied step
  probabilities, so the time distribution has a longer tail that a deadline-aware policy can trade against.
- The DP policy is cheap (tens of ms per task), so `deadline-dp` is a usable router, not only a bound. Next:
  score it with dice on V-*-elfar and on the lifetime tracks, where maximising each job's on-time chance may
  wear the chip faster.

## Protocol as documented in the script

`experiments/exp57_sensing_gap.py`:

```text
Experiment 57: how much on-time rate does the imperfect sensor cost? (Elfar et al.'s move model)

On the frontier-set tracks the router sees health through a 3-bit sensor, so the deadline-aware DP of
Experiment 56 is optimal only for the sensed model. For every task of V-hard-elfar and V-soft-elfar we
compute exactly, under the TRUE move probabilities:
  * the oracle optimum: DP on the true probabilities (a perfect sensor and a deadline-aware policy),
  * the sensed optimum: the DP policy computed on the sensed probabilities, evaluated on the true ones
    (counted 0 from any state where it sees no on-time route left, a slight under-estimate),
  * each planner's fixed route planned on sensed health (as on the benchmark), and our router planned
    on true health (perfect sensor),
and report the expected headline (Exp 34 headline settings).

    python experiments/exp57_sensing_gap.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp57_sensing_gap.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp57_sensing_gap.py`**

_No command-line options (settings are fixed in the script)._
