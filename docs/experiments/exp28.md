# Experiment 28: Sequence tracks D and S through the runner

[<- Experiment 27](exp27.md) · [All experiments](README.md) · [Experiment 29 ->](exp29.md)

| | |
|---|---|
| **Question** | Do the sequence tracks reproduce Exps 17 and 25 job by job, and what are the v1.0 scores? |
| **Result** | 283/283 chip runs identical job by job. v1.0: track D ours +1.6 pts over counts (single defects); track S: reading health does not pay (ours level with none/counts). |
| **Type** | Benchmark method / reproduction step |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp28_seq_runner.py`](../../experiments/exp28_seq_runner.py) |
| **Library code** | [`medaroute/runner.py`](../../medaroute/runner.py), [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py), [`medaroute/sensing.py`](../../medaroute/sensing.py), [`medaroute/hidden_faults.py`](../../medaroute/hidden_faults.py) |
| **Results** | [`results/runner_seq/`](../../results/runner_seq/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (7): Q2b (part), sequence-track runner; Experiment 28 part 1 reproduces Exps 17 and 25

Backlog item: Q2b (in progress: D and S done in the runner; R, L, ML, LG still to add).

What was done
- `medaroute/runner.py`: `run_seq` / `run_sequence` run a sequence-track policy over a chip's
  whole frozen job list (tracks D and S) and write the job and chip-end files of `seq_scoring`.
  `max_aspect=2.0` (v1.0: routers use the 2:1 library, deadline T_r2) or `3.0` (legacy: Exp 17/18
  library, T_r3). Every chip run can be cached (`cache=`), so long runs survive a restart.
  Also `runner.b_env(setting, k)`: a frozen track-B task as a Gymnasium environment.
- `benchmark/examples/greedy_router.py` (20-line example router; hard_worn 30 %: on-time 18.0 %
  against 66.0 % for health-aware A* and 8.7 % for A*) and `benchmark/README.md`.
- `experiments/exp28_seq_runner.py` part 1: every stored D and S chip run (first 400 / 600 jobs)
  re-run through the runner with the legacy settings and compared job by job (ok, got, t,
  cumulative reads).
- Tests: `tests/test_runner.py` (6), D and S against stored jobs, v1.0 deadline check, b_env.

Numbers (`results/runner_seq/part1_log.txt`)
- **283 of 283 chip runs identical job by job**: D h0.05_c1 50/50 and h0.05_c2 50/50 (vs Exp 25),
  S pcb 113/113 (vs Exp 17 base, 11 policies on 10 chips + full_step on 3), S sim 70/70 (vs Exp 17
  sim_params). Run time 178 + 189 + 1,080 + 1,223 s on 14 processes.

What did not work
- The first launch of Exp 28 put everything in one pool with no saving in between; part 2 would
  have needed about 4 hours with nothing on disk until the end. It was stopped after 17 min (track D
  already 100/100) and restarted with the per-run cache, with full_step only on its 3 stored chips,
  and with v1.0 track S on 10 chips (0-9) instead of the spec's 20.
- S0 (Kundu et al. TIST 2025): the open-access host still answers HTTP 429.

Files: `medaroute/runner.py`, `experiments/exp28_seq_runner.py`, `tests/test_runner.py`,
`benchmark/README.md`, `benchmark/examples/greedy_router.py`, `results/runner_seq/part1_log.txt`.
Chip-run cache (laptop only): `C:\Users\Gokul\meda-research\results\runner_seq\cache\`.

Next step: Exp 28 part 2 (v1.0 D and S, running now), then the runner for R, L, ML and LG.

### Research log, 2026-12-23 (8): Experiment 28 part 2, tracks D and S scored under the v1.0 rules

Backlog item: Q2b / R2 (tracks D and S run and scored with the v1.0 settings).

What was done
- Exp 28 part 2 through the runner: routers on Elfar's 2:1 shape library (3x4, 4x3), deadline
  ceil(1.5 T_r2), eventual budget 10 T, `t <= D`. D: 2 settings x 10 chips x 5 controllers x 400
  jobs (142 s). S: pcb and sim x 10 chips (0-9) x 8 policies x 600 jobs (884 s). Scored with
  `seq_scoring` (bootstrap over chips).
- **v1.0 sequence lengths decided:** a first try with D's full 1,000-job lists was stopped. In the
  18 chip runs it finished, jobs 401-1,000 were on time 0.1 % of the time (jobs 1-400: 43.1 %)
  but took 86 % of all routing time: past its usable life (~200 jobs) the chip is worn out and
  every job runs to its 10 T budget. v1.0 scores the first 400 (D), 600 (S) and 1,000 (L) jobs,
  the lengths of Exps 18, 17 and 11 (`benchmark_spec.md` section 6). The frozen lists stay longer.

Numbers (`results/runner_seq/*_v1_*_table.txt`; router - reference, pts, 95 % CI over chips)

Track D (reference `counts`):

| Router | h0.05_c1 on-time | vs counts | h0.05_c2 on-time | vs counts | life, pooled (jobs) |
|---|---|---|---|---|---|
| oracle | 49.2 % | +5.0 [+3.7, +6.2] | 48.4 % | +5.9 [+3.7, +8.3] | 214 |
| ours (defect belief) | 45.9 % | **+1.6 [+0.6, +2.6]** | 45.5 % | +3.0 [+1.0, +5.0] | 200 |
| counts | 44.3 % | - | 42.5 % | - | 191 |
| blacklist | 43.2 % | -1.1 [-2.4, +0.0] | 43.1 % | +0.6 [-1.1, +2.7] | 193 |
| elfar (full read per job) | 26.9 % | -17.3 [-19.3, -15.4] | 26.5 % | -16.1 [-17.0, -15.1] | 131 |

Track S (reference `ours`; pooled over pcb and sim, 20 chips): oracle 35.9 % (+0.8 [+0.4, +1.3]),
ours 35.0 % (32 reads/job), none 34.9 % (-0.1 [-0.6, +0.3]), counts 34.9 % (-0.1 [-0.8, +0.4]),
periodic 34.6 % (-0.5 [-1.0, +0.1]), route_all 32.8 % (-2.3 [-2.8, -1.7]), full_job 21.3 %
(-13.8 [-14.4, -13.2]), blind 20.6 % (-14.4 [-15.6, -13.1]). Per setting: pcb ours 40.0 %, sim 30.0 %.

What this means
- **Track D:** under the v1.0 rules our defect-localising controller beats plain counting by +1.6 pts
  with single-electrode defects, where the legacy settings gave a non-significant +0.3
  [-0.6, +1.2] (P2c). The chips differ (v1.0 chips 0-9 against Exp 18's 0-15) as well as the shape
  library, so this is not a clean before/after; both numbers should be reported. Blacklisting gains
  nothing.
- **Track S (negative for our method, as in P2b):** reading health costs charge and does not pay:
  `ours` is level with `none` and `counts`, and only the oracle is (slightly) better. Wasteful
  sensing (route_all, full_job) and blind routing lose clearly. On the benchmark, sensing policies
  are separated mainly by what they lose, not by what they win.

Files: `experiments/exp28_seq_runner.py`; `results/runner_seq/` (D_v1_* and S_v1_* job, chip-end and
scored files, run_log_part2.txt). Chip-run cache (laptop only): `C:\Users\Gokul\meda-research\results\runner_seq\cache\`.

Next step: Exp 29 (running): LG reproduction of all Exp 21 planner games, then v1.0 LG (degrade 0.5)
and L (1,000 jobs).

## Protocol as documented in the script

`experiments/exp28_seq_runner.py`:

```text
Experiment 28 - Sequence tracks D and S through the benchmark runner (backlog Q2b, R3 part 2).

Part 1, reproduction (legacy library: max aspect ratio 3, deadline T_r3):
  D  h0.05_c1 / h0.05_c2, chips 0-9, 5 controllers, first 400 jobs  vs  Exp 25 per-job files
     (results/hidden_defects_jobs/h0.05_c{1,2}_f5e-5/)
  S  pcb, chips 0-9, every stored policy, first 600 jobs  vs  Exp 17 base (results/sensing/base/)
     sim, chips 0-9, every stored policy, 600 jobs        vs  Exp 17 sim_params
  compared job by job (ok, got, t, cumulative reads).
Part 2, benchmark v1.0 (Elfar's 2:1 library for routers and deadline, T_r2):
  D  2 settings x 10 chips x 5 controllers x the first 400 jobs (Exp 18's length)
  S  2 settings x 10 chips (0-9; the spec's 20 later) x 8 policies x the first 600 jobs (Exp 17's)
  (a first try with the full 1,000-job lists took ~25 min per chip run: after the chip's usable life
  of ~250 jobs every job runs up to its 10 T budget on a worn-out chip.)
Every chip run is cached in results/runner_seq/cache/ (laptop only), so the script can be restarted.
Part 1 checks only the (chip, policy) pairs that were stored (full_step: 3 chips).
  scored with medaroute.seq_scoring (bootstrap over chips).

  python experiments/exp28_seq_runner.py [--workers 14] [--part 1 2]
Outputs: results/runner_seq/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp28_seq_runner.py [--workers 14] [--part 1 2]
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp28_seq_runner.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--part` | `[1, 2]` | int (nargs +) |  |

## Result files in the repository

- `results/runner_seq/` (26 files): `D_v1_end.csv`, `D_v1_h0.05_c1_per_setting.csv`, `D_v1_h0.05_c1_pooled.csv`, `D_v1_h0.05_c1_table.txt`, `D_v1_h0.05_c2_per_setting.csv`, `D_v1_h0.05_c2_pooled.csv`, `D_v1_h0.05_c2_table.txt`, `D_v1_jobs.csv`, `D_v1_pooled_per_setting.csv`, `D_v1_pooled_pooled.csv`, `D_v1_pooled_table.txt`, `SUMMARY_part2.md`, `S_v1_end.csv`, `S_v1_jobs.csv`, `S_v1_pcb_per_setting.csv`, `S_v1_pcb_pooled.csv`, `S_v1_pcb_table.txt`, `S_v1_pooled_per_setting.csv`, `S_v1_pooled_pooled.csv`, `S_v1_pooled_table.txt`, `S_v1_sim_per_setting.csv`, `S_v1_sim_pooled.csv`, `S_v1_sim_table.txt`, `part1_log.txt`, `run_log.txt`, `run_log_part2.txt`
