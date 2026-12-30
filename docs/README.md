# Documentation

Complete documentation of the B.Tech project "AI-Based Reliable Droplet Routing for MEDA Biochips":
every experiment (1-265), every finding including the negative ones, the simulator, the routers, the
benchmark, and how to reproduce each result.

Authors: Gokul Kumar (2023UCA1919), Mohammed Eshaan (2023UCA1960), Kashika Puri (2023UCA1885).
Supervisor: Dr. Ankur Gupta, Department of Computer Science and Engineering, NSUT.

## Where to start

| If you want to... | Read |
|---|---|
| know what the project is, its phases, branches and pull requests | [overview.md](overview.md) |
| know what was found, positive and negative, with the numbers | [findings.md](findings.md) |
| look up one experiment (question, setup, parameters, results, files, how to re-run) | [experiments/README.md](experiments/README.md) |
| understand the chip model (health, wear, droplet sizes, move model, fault models) | [simulator.md](simulator.md) |
| understand every router we built or re-implemented | [routers.md](routers.md) |
| understand the benchmark (task sets, tracks, tiers, metrics, scoring, leaderboard) | [benchmark_overview.md](benchmark_overview.md) |
| use the `medabench` package | [benchmark.md](benchmark.md), [tracks_and_routers.md](tracks_and_routers.md) |
| see benchmark result tables | [benchmark_results.md](benchmark_results.md), [`benchmark/LEADERBOARD.md`](../benchmark/LEADERBOARD.md) |
| re-run something | [reproduce.md](reproduce.md), [script_parameters.md](script_parameters.md) |
| find a result file | [results_index.md](results_index.md) |
| find a function or module | [code_reference.md](code_reference.md) |

## All pages

| Page | Content |
|---|---|
| [overview.md](overview.md) | authors, timeline and phases, branches, pull requests, supervisor feedback |
| [findings.md](findings.md) | every finding with an ID (H, S, M, L, W, R, D, B series), its numbers, its experiment, and its limits |
| [experiments/README.md](experiments/README.md) | index of all experiments; one page per experiment in `experiments/expNN.md` |
| [simulator.md](simulator.md) | the simulator: chip, electrode health, wear models, droplets and reshaping, move model, sensing, defects |
| [routers.md](routers.md) | all routers: planners, re-implemented published routers, learned agents, the `medabench` registry |
| [benchmark_overview.md](benchmark_overview.md) | the benchmark in two layers (v1.0 frozen task sets and runner; the `medabench` package) and how it was built |
| [benchmark.md](benchmark.md) | user guide of the `medabench` package |
| [tracks_and_routers.md](tracks_and_routers.md) | every benchmark track (224) and every registered router (61), generated from the code |
| [benchmark_results.md](benchmark_results.md) | benchmark result tables |
| [sensing_findings.md](sensing_findings.md) | the sensing-cost study in detail |
| [reproduce.md](reproduce.md) | environment, tests, the command for every experiment, files that are not in the repository |
| [script_parameters.md](script_parameters.md) | every command-line option of every experiment script, generated from the code |
| [results_index.md](results_index.md) | every folder under `results/` and what is in it |
| [code_reference.md](code_reference.md) | every module, class and function of `medaroute/` and `medabench/`, plus scripts and tests |
| [research/](research/README.md) | working notes of the research phase: the full day-by-day [log](research/log.md), [core evidence](research/core_evidence.md), [limits](research/limits.md), [benchmark spec](research/benchmark_spec.md), [metrics](research/benchmark_metrics.md), [realism](research/realism.md), [novelty checks](research/novelty_check.md), [backlog](research/backlog.md) |

## Conventions

- "Exp N" is the experiment number used everywhere (scripts `experiments/expN_*.py`, results under `results/`).
  There is no Experiment 5 (the number was used for an animated demo that was never committed).
- Percentages are task success rates unless a page says otherwise. Differences are given in percentage points
  (pts). Confidence intervals are 95 % paired bootstrap intervals over the same tasks.
- "Deadline" is 1.5x the shortest-path length in actuations (2x for multi-droplet tasks from Exp 24 on);
  "eventually" is 10x.
- Negative results are kept and marked as such; they are part of the findings.
- Pages marked "generated" are produced from the code and the research log; numbers in them are copied from the
  log entries and result files, not re-run.
