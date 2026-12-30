# Experiment 73: Why the Exp 21 planner fails with more droplets in Liang et al.'s simulator

[<- Experiment 72](exp72.md) · [All experiments](README.md) · [Experiment 74 ->](exp74.md)

| | |
|---|---|
| **In one line** | Why the Exp 21 planner fails with more droplets in Liang et al.'s simulator |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp73_liang_four_droplet_failures.py`](../../experiments/exp73_liang_four_droplet_failures.py) |
| **Results** | [`results/liang_four_droplets`](../../results/liang_four_droplets) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (38): why the Exp 21 planner fails with more droplets in Liang et al.'s simulator (Experiment 73, backlog S4)

Liang et al.'s 30 x 60 chip, degrade 0.5, chips 0-4, first 400 games each, the health-aware PlannerAgent. Each
droplet that did not arrive is classed by its last 30 steps and its surroundings at the step limit:
  | droplets | games failed | unfinished droplets | facing another moving droplet | behind a droplet resting at its goal | on worn electrodes | other |
  |---|---|---|---|---|---|---|
  | 2 | 74 of 2,000 (3.7 %) | 110 | 65 % | 35 % | 0 % | 0 % |
  | 3 | 282 (14.1 %) | 435 | 66 % | 34 % | 0 % | 0 % |
  | 4 | 545 (27.2 %) | 881 | 67 % | 33 % | 0 % | 0 % |

What this says
- The "4-droplet collapse" is a coordination failure, not wear: every unfinished droplet is stuck (at most 3
  distinct centres in its last 30 steps), two thirds head-on with another moving droplet, one third behind a
  droplet that has arrived and rests on its way. None is stuck on worn electrodes.
- The per-step greedy planner with a spacing penalty has no way to resolve a head-on meeting or route around a
  resting droplet in time. The fix is the one that worked on our M track: joint planning in space and time
  (CBS, Exp 13), not better health handling. It agrees with Exp 60 (M headroom is coordination).

Files: `experiments/exp73_liang_four_droplet_failures.py`, `results/liang_four_droplets/`.

## Protocol as documented in the script

`experiments/exp73_liang_four_droplet_failures.py`:

```text
Experiment 73: why the Experiment 21 planner fails with 4 droplets in Liang et al.'s simulator (backlog S4).

Liang et al.'s 30 x 60 chip, degrade 0.5, chips 0-4, first 400 games each (fresh-ish chips), the health-aware
PlannerAgent. For every game where some droplet did not arrive, each unfinished droplet's failure is classed by
its trajectory:
  * goal blocked: at the end its goal centre is too close (their contamination distance) to another droplet that
    is resting at its own goal, so the planner's spacing penalty keeps it out;
  * stuck: in the last 30 steps it visited at most 3 distinct centres, split by why: its 7 x 7 footprint has move
    probability under 0.3 (worn electrodes), another unfinished droplet is within twice the contamination distance
    (facing another droplet), a droplet that has arrived rests within that distance on its way (behind a droplet
    at its goal), or none of these (alone);
  * slow: still moving (more than 3 centres in the last 30 steps) when the step limit came.

    python experiments/exp73_liang_four_droplet_failures.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp73_liang_four_droplet_failures.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp73_liang_four_droplet_failures.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/liang_four_droplets` (1 files): `SUMMARY.md`
