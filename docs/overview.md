# Project overview

**AI-Based Reliable Droplet Routing for MEDA Biochips Using Deep Reinforcement Learning**

B.Tech Project, Department of Computer Science and Engineering, Netaji Subhas University of
Technology (NSUT), 2026.

| Author | Roll number |
|---|---|
| Gokul Kumar | 2023UCA1919 |
| Mohammed Eshaan | 2023UCA1960 |
| Kashika Puri | 2023UCA1885 |

Supervisor: Dr. Ankur Gupta.

## 1. Problem

A MEDA (micro-electrode-dot-array) biochip moves droplets across a grid of thousands of
microelectrodes to run lab procedures (mixing, dilution, detection) on a coin-sized device.
Microelectrodes **degrade with use** (charge trapping), so a worn electrode may fail to move the
droplet and the move must be retried. That wastes time, bioassays have deadlines, and a router
that always takes the shortest path wears out whole corridors of the chip.

**Goal:** route droplets so that tasks finish on time *and* the chip stays usable as long as
possible, and find out where deep reinforcement learning helps.

## 2. How the work developed

| Phase | When | Experiments | Main outcome |
|---|---|---|---|
| Foundations | Sep 2026 | 1-4 | simulator, A\* and health-aware A\*, first PPO agents; health awareness pays, PPO does not beat the planner |
| Supervisor feedback | 30 Sep 2026 | 3b, 6 | blockage percentage (10-90 %) becomes the main axis; lifetime reported with dead electrodes, not mean health |
| Learning, round 1 | Oct-Nov 2026 | 7, 7b | droplet-centred PPO beats both PPO baselines; the exact optimum shows a single-droplet router cannot beat health-aware A\* by much |
| Reshaping | 29-30 Nov 2026 | 8-14 | health-aware droplet reshaping; comparison with Keszocze 2017 and Shiro 2022; lifetime; multi-droplet and joint planning; published degradation model and bioassays |
| Learning, round 2 | 1 Dec 2026 | 15, 16, 19, 20 | imitation makes the health map pay off; lifetime benchmark; headroom audit; learned plan critic beats the joint planner |
| Sensing and defects | 1 Dec 2026 | 17, 18 | health reads cost chip life; counting actuations is almost as good; hidden defects from move outcomes |
| External validation | 7 Dec 2026 | 21 | inside Liang et al.'s published simulator |
| End-semester freeze | 8 Dec 2026 | - | Exps 1-21 frozen for the end-semester report, paper and presentation (10 Dec) |
| Benchmark | 8-23 Dec 2026 | 22-33 | an open MEDA routing benchmark: spec, metrics, frozen task sets, runner, package, leaderboard |
| Benchmark, full evaluation | 27-30 Dec 2026 | 34-265 | every published router on the frozen tracks with the 2:1 droplet; ablations, exact optimum, chip sizes up to 90x90 and the fabricated chip's 30x60, sensor faults and self-calibration, fault clusters, the "most realistic" board, Holm-corrected claims, the closest prior objective, figures and a benchmark paper draft |
| Research frozen | 30 Dec 2026 | - | this documentation |

There is no Experiment 5 (the number was used for an animated demo that was never committed).
Experiments 15 and 16 were first numbered 7 and 8 on a separate branch and renumbered when the
branches were merged.

## 3. Where everything lives

### Branches

| Branch | Content | State (30 Dec 2026) |
|---|---|---|
| `main` | simulator, Experiments 1-20 (incl. 17, 18), results, tests | default branch |
| `published-routers` | **everything**: `main` + Exp 21 + Exps 22-33 (`research-daily`) + the `medabench` package (`benchmark-suite`) + Exps 34-265, figures, `paper/benchmark/` | not merged; last commit 30 Dec 2026 (Exp 265) |
| `docs-all-experiments` | `published-routers` + this documentation (`docs/` pages listed in [`README.md`](README.md)) | this branch |
| `research-daily` | `main` + Exp 21 + Exps 22-33, the v1.0 task sets and runner, `docs/research/` | contained in `published-routers` |
| `liang-benchmark` | Experiment 21 (Liang et al.'s simulator) | draft PR #19; contained in `published-routers` |
| `benchmark-suite` | first version of the `medabench` package (rebuilt Elfar 2023 and Liang 2021 RL routers) | draft PR #20; contained in `published-routers` |
| `ieee-paper` | IEEE-format paper (`paper/main.tex`, `refs.bib`, figures) | draft PR #15 |
| `health-aware-ppo`, `sensing-next`, `rl-headroom`, `sensing-aware-routing`, `exp20-big-run-results`, `readme-refs-cleanup`, `blockage-bar-charts` | merged work | merged |
| `sensing-results` | Exp 17 result files | contained in `main` |

### Pull requests

| PR | Title | State |
|---|---|---|
| #1-#4 | simulator, baselines, experiments, report, licence, contributors, README | merged 29 Sep 2026 |
| #5 | Blockage sweep and wear analysis after supervisor feedback | merged 1 Oct |
| #6, #8 | Routing-time plots, same-task comparison, success-count bar charts | merged 1 Oct |
| #7 | Fix empty routing-time plots | closed unmerged |
| #9 | Bar charts of successful tasks per blockage level | merged 2 Oct |
| #10 | Experiment 7: improving the health-aware PPO agent | merged 4 Oct |
| #11 | Chip-lifetime benchmark and wear-aware A\* (now Exp 16) | merged 30 Nov |
| #12 | Health-aware reshaping vs published routers, health-aware PPO, multi-droplet, lifetime | merged 30 Nov |
| #13 | Fix broken merge, renumber Experiments 15-16, check paper references | merged 1 Dec |
| #14 | Electrode defects that sensing cannot see (Exp 18) | merged 1 Dec |
| #15 | IEEE-format paper covering all project work | open, draft |
| #16 | Learned plan critic beats the joint planner (Exps 19, 20) | merged 1 Dec |
| #17 | Sensing-aware routing (Exp 17) | merged 1 Dec |
| #18 | Result files of the bigger Exp 20 run | merged 1 Dec |
| #19 | Experiment 21: Liang et al.'s published simulator | open, draft |
| #20 | MEDA routing benchmark suite (`medabench`) | open, draft |

### Reports, paper and slides

- Mid-semester report: [`report/BTP_report_Final.pdf`](../report/BTP_report_Final.pdf).
- Short paper draft of Experiments 7-14: [`paper/draft.md`](../paper/draft.md).
- IEEE-format paper (two-column, title page, 14 content pages, references) of Experiments 1-21:
  branch `ieee-paper` (`paper/main.tex`). Its title: *Reliable Droplet Routing on Degrading MEDA
  Biochips: Droplet Reshaping, Sensing Cost, and Hidden-Defect Inference*.
- Benchmark paper draft (Experiments 22-265): `paper/benchmark/main.tex` and `main.pdf`, tables
  from `paper/benchmark/make_tables.py`, numbers in `numbers.tex`; figures in `figures/`.
- End-semester report (Experiments 1-21; 48-page and 25-page versions) and the end-semester
  presentation were prepared outside the repository.
- The reshaping novelty wording in the paper, reports and slides predates the correction in
  [findings S12](findings.md#2-droplet-reshaping); use the wording in
  [`research/novelty_check.md`](research/novelty_check.md).

## 4. Supervisor feedback (30 Sep 2026)

1. *How is health defined?* In Experiments 1-4, health is continuous per electrode in [0, 1];
   move success = mean health of the 3x3 under the droplet; Exp 2's levels are the share of
   degradable electrodes. Since Exp 6 the supervisor's definition is also used: good (1) or
   blocked (0), chip health = 1 - blockage.
2. *Focus on blockage percentage* (10-90 %): Experiment 6 and every later single-droplet comparison.
3. *Why is mean chip health similar for A\* and HA\* in the lifetime experiment?* The metric hides
   the gain (Exp 3b); lifetime is now reported as dead electrodes, used-electrode health and
   success over time.

Routing time is compared **only on tasks every compared router solved** (a decision of the
project team), with two budgets: the deadline (1.5x the shortest path) and "eventually" (10x).
