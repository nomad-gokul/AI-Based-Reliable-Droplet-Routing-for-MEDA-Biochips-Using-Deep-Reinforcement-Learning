# Submitting a result to the MEDA routing benchmark (v1.0 draft)

1. **Install and check the data.** `pip install .` in a checkout, then `medabench verify --chips`.
   It must print `81 of 81 task sets OK`. A failure means your copy of the task sets or of the
   generators differs from v1.0; such results cannot be compared.
2. **Write your router** against the interface of the track (see `benchmark/README.md`):
   - B: `planner(env, start, goal) -> list of actions` (8 directions); the runner retries failed moves.
   - M, ML: `route(chip, S, G, budget, rng) -> (all droplets arrived, finishing time)`.
   - D, S, L, LG (sequence tracks): a policy object like the reference ones in `medaroute/sensing.py`,
     `medaroute/hidden_faults.py`, `medaroute/lifetime_wear.py` or `medaroute/liang_env.py`, run with
     `medaroute.runner.run_sequence`.
   Use only what the track lets a router see (true health on B, R, M, ML, L; only what it reads on S;
   sensed health without the hidden defects on D). Do not read the chip seeds or the frozen least
   times inside the router.
3. **Run every setting of the track** with the reference routers in the same file:
   `medabench run --track B --router my_module:my_planner --name "My router" --out B_mine.csv`.
   Sequence tracks: the v1.0 lengths are 400 (D), 600 (S) and 1,000 (L) jobs, LG 2,000 games, with
   `max_aspect=2.0` (Elfar's 2:1 shape library, deadline T_r2).
4. **Score** with the track's deadline and reference:
   `medabench score B_mine.csv --ref "Health-aware A*" --slack 1.5` (B, R at 1.5x; M, ML at 2x with
   `--ref "Joint planning"`; sequence tracks with `python -m medaroute.seq_scoring`).
5. **Report** the headline on-time with its 95 % CI against the reference, the eventual success on
   the stress tier, the paired time ratio, and (sequence tracks) usable life, reads per job and dead
   electrodes. Give the medabench version, the git commit of the task sets (`manifest.json` SHA-256s)
   and the decision time per step on your hardware.
6. **Send** the results CSV (long format, one row per task and router) and a short description of
   the router. A leaderboard entry is only added when the CSV re-scores to the reported numbers.

Rules that are fixed for v1.0: on time = delivered and `t <= ceil(s T)`; eventual = within 10 T; the
reference routers and their results are frozen; tiers are a property of the settings, not of your
router (see `docs/research/benchmark_metrics.md`).
