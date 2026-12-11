# MEDA routing benchmark

A single place to compare droplet routers for MEDA (micro-electrode-dot-array)
biochips: the same chips, the same tasks, the same executor and the same
metrics for every router. Add your router, run one command, and compare it with
every router already in the table.

Results so far: [benchmark_results.md](benchmark_results.md).

## Quick start

```bash
pip install numpy                         # the benchmark needs only numpy
python -m medabench.score --list          # routers and tracks
python -m medabench.score --router hv-reshaping --track blockage-soft --quick   # smoke run, ~20 s
python -m medabench.score --router hv-reshaping --track blockage-soft           # full track
python -m medabench.score --table         # rebuild docs/benchmark_results.md
```

Full runs write `results/benchmark/<track>/<router>.json` (summary with 95%
confidence intervals) and `.npz` (one entry per task, so routers can be compared
task by task). Quick runs use the first tasks only, are saved as `*.quick.*`
and are never put in the table.

## Model

- **Droplet:** covers 12 electrodes and keeps its volume; shapes 3x4, 4x3, 2x6
  and 6x2 (aspect ratio at most 3). One step moves every edge of the droplet by
  at most one electrode (Keszocze et al., ASP-DAC 2017), so a step is a move in
  one of 8 directions or a reshape.
- **Speed:** depends on shape (Shiro et al., IEEE Access 2022): a horizontal
  move takes w time steps, a vertical one h, a diagonal one max(w, h), a reshape
  max(w', h') of the new shape.
- **Reliability:** a move attempt succeeds with a probability set by electrode
  health. Two models: the mean health under the droplet, or Elfar et al.'s
  frontier-set model (the electrodes that pull the droplet) with a 3-bit health
  sensor. A failed attempt costs its full duration and leaves the droplet where
  it was.
- **What a router sees:** the layout, the shapes, walls and the *sensed* health
  (exact under the mean model, 3-bit readings under Elfar's). Never the true
  degradation parameters.

## Tracks

| Track | Task | Levels | Tasks | Main metric |
|---|---|---|---|---|
| `blockage-soft` | one droplet, blocked electrodes have health 0 but can be covered | 10% to 90% blocked | 300 per level | arrivals within 1.5x the least possible time |
| `blockage-hard` | blocked electrodes are walls, good ones partly worn | 2% to 20% blocked | 300 per level | same |
| `blockage-soft-elfar`, `blockage-hard-elfar` | as above with Elfar et al.'s move model and 3-bit sensor | same | same | same |
| `lifetime` | one chip runs 1,000 tasks between 6 fixed sites and wears with use | 10 chips | 1,000 per chip | share of tasks on time, tasks before first failure |
| `lifetime-elfar` | as above with degradation D = tau^(n/c) and Elfar et al.'s parameters | 10 chips | 1,000 per chip | same |

The least possible time is computed on the chip with health ignored; the same
deadline applies to every router. Each blockage task is also run with a 10x
budget to count deliveries.

**Frozen tasks.** Every task is generated from a fixed seed and fingerprinted in
`medabench/tasks/<track>.json`. The scorer stops if a generator no longer
reproduces a fingerprint, so scores stay comparable across versions. The
generators reproduce Experiments 10 and 11 of this repository exactly.

**Fair execution.** All routers are executed by the same `Actuator`, which
checks every step is legal, charges its duration, applies wear and draws the
random outcome from the same random-number stream (common random numbers), so
differences between routers are not noise from the executor.

## Adding a router

An offline router returns a whole plan; the benchmark executes it and retries a
failed move until it succeeds or the deadline passes:

```python
from medabench import Router, register

@register
class MyRouter(Router):
    name = "my-router"
    citation = "Me et al., Venue 2027"
    uses_health, reshapes = True, True

    def plan(self, chip, start, goal, budget):
        # chip: ChipView (chip.health, chip.shapes, chip.transitions(state), chip.step_prob(u, v))
        # return [(next_state, duration, sensed_probability), ...] or None
        ...
```

An online router (for example a learned policy that reacts to each outcome)
overrides `route` and drives the droplet itself:

```python
    def route(self, chip, start, goal, act):
        while act.state != goal:
            nxt = my_policy(chip.health, act.state, goal, act.time_left)
            if act.attempt(nxt) is None:      # None: the budget is spent
                return
```

`reset(track, chip_id)` is called before each chip, so a router can keep state
across the tasks of a lifetime chip. Import your module (or add it to
`medabench/routers.py`) and score it with `--router my-router`.

## Routers included

| Name | Source | Health | Reshaping |
|---|---|:---:|:---:|
| `astar` | fewest steps, fixed 3x4 shape | no | no |
| `health-astar` | least expected steps (cost 1/p), as in Elfar et al.'s baselines | yes | no |
| `keszocze2017` | Keszocze et al., ASP-DAC 2017: fewest steps with reshaping | no | yes |
| `shiro2022` | Shiro et al., IEEE Access 2022: least time with shape-dependent speed | no | yes |
| `hv-reshaping` | this repository: least expected time, health- and velocity-aware reshaping | yes | yes |

**Not yet included.** Elfar et al. (TCAD 2023, deep RL) and Liang et al.
(ICML 2021, multi-agent RL) publish no code, so both need a reimplementation
and training. Hamachiyo et al. (Biosensors 2025) speed up the solving of
Shiro et al.'s model and report the same solution quality, so on these tracks
their routes match `shiro2022`'s optimum; it can be added for the planning-time
comparison. Multi-droplet and bioassay tracks (Experiments 13, 14 and 20) are
planned next.
