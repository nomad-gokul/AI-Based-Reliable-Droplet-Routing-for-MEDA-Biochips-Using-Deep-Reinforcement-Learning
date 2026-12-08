# Daily research (from 8 December 2026)

The work up to Experiment 21 (end-sem report, IEEE paper draft, slides) is frozen for the end-sem
presentation. New research happens here, on the branch `research-daily`, about one hour a day on
Gokul's laptop. Each day finishes the step it started, then stops.

- [`backlog.md`](backlog.md): the ordered list of research steps still to do.
- [`log.md`](log.md): one entry per day: what was done, the numbers, negative results, and the next step.

Goal: findings strong enough for a journal paper (IEEE TCAD, IEEE TBioCAS or similar), i.e. a new
method, a fair comparison with published MEDA routers on published benchmarks, and honest statistics.

## How a day runs

1. Read `log.md` (last entry) and `backlog.md` (first open item).
2. Do one step of about an hour. Heavy compute (training, sweeps) runs on the laptop CPU
   (Ryzen 7, 16 threads, no GPU) in a visible window, sized to finish within the hour.
3. Commit code and small result files (CSV, PNG, logs under ~5 MB) and add a log entry.
   Big files (models, raw game logs) stay on the laptop; the log says where.
4. Push to `research-daily`. Tick the backlog item or split it if it needs more days.

Experiment numbers continue from 22.
