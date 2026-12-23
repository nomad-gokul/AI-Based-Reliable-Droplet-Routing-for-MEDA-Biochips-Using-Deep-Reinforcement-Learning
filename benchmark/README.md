# MEDA droplet-routing benchmark (work in progress, v1.0 draft)

Frozen task sets, one runner, one scorer, for routers on MEDA (micro-electrode-dot-array)
biochips: blocked and worn electrodes, chip wear over long job sequences, hidden defects, the cost
of health sensing, and several droplets at once. Design: `docs/research/benchmark_spec.md`; metrics:
`docs/research/benchmark_metrics.md`; where each simulator parameter comes from:
`docs/research/realism.md`.

## Install and first run

    pip install .                      # from a checkout; installs the package and the 81 task sets
    medabench list                     # tracks, settings, task counts
    medabench verify --chips           # checksums of every file + regenerated chip fingerprints
    medabench run --track B --settings hard_worn_b0.30 --router my_module:my_planner --name mine --out res.csv
    medabench score res.csv --ref "Health-aware A*" --slack 1.5

`--router module:function` is imported from the current directory. Tracks B, M and ML take user
routers on the command line; the sequence tracks (D, S, L, LG) run from Python through
`medaroute.runner.run_sequence`.

## Pieces

| What | Where |
|---|---|
| Frozen task sets (81 files, checksummed) | `benchmark/tasks/v1.0/`, format in `benchmark/tasks/README.md` |
| Loader with checksum and chip-fingerprint checks | `medaroute/tasksets.py` (`load(track, setting, chips=True)`) |
| Runner | `medaroute/runner.py` (`run_B`, `run_M`, `run_sequence` for D and S) |
| Scoring (per task / per chip, paired bootstrap CIs) | `medaroute/scoring.py`, `medaroute/seq_scoring.py` |
| Example router | `benchmark/examples/greedy_router.py` |

## Run your own router on track B

A track-B router is a function `planner(env, start, goal) -> list of actions` (8 directions,
`medaroute.env.ACTIONS`). The runner executes the plan on a copy of each frozen task's chip (a
failed move is retried) with an eventual budget of 10 T, and records (ok, t, T):

    from medaroute import runner, scoring
    rows = runner.run_B("hard_worn_b0.30", {"mine": my_planner, **runner.b_routers()})

`benchmark/examples/greedy_router.py` is a complete 20-line example. Learning agents can get each
frozen task as a Gymnasium environment: `env = runner.b_env("hard_worn_b0.30", k)`.

Multi-droplet (track M) routers are `route(chip, S, G, budget, rng) -> (all arrived, time)`;
sequence-track routers (D, S) follow `medaroute.sensing.Router`. A single interface for all tracks
is backlog item Q2b / R1.

## The v1.0 rules

- On time: delivered and `t <= ceil(s T)`, s = 1.5 (single droplet, sequences) or 2 (multi-droplet).
- Eventual: delivered within 10 T.
- Sequence tracks: routers use the 2:1 shape library (Elfar et al., TCAD 2022) and T_r2.
- Scores are paired against a reference router, with 95 % bootstrap CIs over tasks (or chips).

## Reproduction

The runner reproduces the stored experiment results exactly: track B = Experiment 6 (54 of 54
rows), track M = Experiment 24 (12,800 of 12,800 task results), tracks D and S = Experiments 25 and
17 (283 of 283 chip runs, job by job); see `results/runner_check/` and `results/runner_seq/`.
