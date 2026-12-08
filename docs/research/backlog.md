# Research backlog (ordered)

Work top to bottom. Mark an item `[x]` when done, with the date and the log entry.
Add new items where they belong; write down dead ends as negative results, do not delete them.

## A. Reshaping in the published simulator (not yet shown there; only partly new, see novelty_check.md)

Experiment 21 compared our planners with Liang et al. (ICML 2021) MARL inside their own
`meda-env`, but without droplet reshaping (Experiment 9). Note: Elfar et al. DATE 2021 / TCAD 2022 already
model morphing together with health (never evaluated), so reshaping + health alone is not a
never-done claim.

- [x] A1. (2026-12-08, log entry "A1, droplet reshaping", Experiment 22) Add shape-change moves to the Liang simulator wrapper (`medaroute/liang_env.py`):
      7x7 droplet (49 electrodes) to equal-area shapes (for example 5x10, 10x5, 6x8, 8x6),
      move success = mean health under the new footprint, same arrival and too-close rules.
      Unit tests: area is kept, footprint stays on the chip, no change when reshaping is off.
- [ ] A2. Health-aware reshaping planner in that simulator (reuse `medaroute/shapes.py` and the
      Experiment 9 planner). Pilot: 2 droplets, worn chips, 500 games.
- [ ] A3. Full run, 2/3/4 droplets, fresh and worn chips, 5 chips x 2000 games: reshaping vs
      Experiment 21 planner (no reshaping) vs blind planner vs static router. Same games for all.
      Bootstrap 95% confidence intervals.
- [ ] A4. Ablation: which shapes matter, and how the gain depends on the share of degradable electrodes.

## B. Joint multi-droplet planning with reshaping (success collapses at 4 droplets)

- [ ] B1. Diagnose the 4-droplet collapse (Exps 13, 20, 21): log why games fail (deadlock,
      too-close events, timeout, worn cells). One table of failure causes.
- [ ] B2. Shape-aware conflict-based search: shape changes as a way to let droplets pass each other.
- [ ] B3. Scale test: 4, 6, 8 droplets on 60x30 and larger chips; runtime per plan.

## C. Published benchmarks and bioassays

- [ ] C1. List the MEDA bioassay benchmarks used in published MEDA routing papers (Elfar DATE 2021/2022,
      TCAD 2023; Liang TCAD 2020; Zhong et al.) with chip size, droplet sizes, operations. Note which have
      public files. Experiment 14 already used in-vitro, protein and PCR; check they match the published ones.
- [ ] C2. Run the best methods from A and B on those bioassays end to end (whole assay completion
      time and success under wear), against the published routers we reimplemented (Keszocze 2017, Shiro 2022).

## D. A real deep-RL contribution

- [ ] D1. Experiment 20's learned plan critic inside the Liang simulator (choose among candidate
      joint plans with and without reshaping).
- [ ] D2. Learned shape-choice policy (small network picks the shape; planner does the path).
      Compare with the planner's own shape choice. Report honestly if it does not win.

## E. Paper readiness

- [ ] E1. One script that rebuilds every new table and figure from the result files.
- [ ] E2. Statistics pass: seeds, confidence intervals, paired tests on the same games.
- [ ] E3. Related-work refresh (2025-2026 MEDA routing papers) to check novelty is still true.
- [ ] E4. Journal paper draft of the new results (target IEEE TCAD or TBioCAS).
