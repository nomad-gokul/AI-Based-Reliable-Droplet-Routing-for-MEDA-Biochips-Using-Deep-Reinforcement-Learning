# Daily research (from 8 December 2026)

The work up to Experiment 21 (end-sem report, IEEE paper draft, slides) is frozen for the end-sem
presentation. New research happens here, on the branch `research-daily`, about one hour a day on
Gokul's laptop. Each day finishes the step it started, then stops.

- [`backlog.md`](backlog.md): the ordered list of research steps still to do.
- [`log.md`](log.md): one entry per day: what was done, the numbers, negative results, and the next step.
- [`limits.md`](limits.md): every known limit of our router and of the evidence, with numbers and experiments.
- [`core_evidence.md`](core_evidence.md): the shortlist of experiments and figures a paper would rest on.

Goal (updated 8 Dec 2026): a **benchmark paper**: an open MEDA routing benchmark (frozen task sets,
fixed metrics, a pip-installable package, all existing routers as baselines, a leaderboard) that
other groups use to test their own routers. Target: IEEE TCAD / DATE / ICCAD or NeurIPS Datasets &
Benchmarks. Our health-aware reshaping continues as one method on that benchmark.

## Standing rules from Gokul (8 Dec 2026)

- **Aim for something genuinely novel, never done before in MEDA / DMFB research**, not incremental
  tuning. Before calling anything new, check it against [`novelty_check.md`](novelty_check.md) and
  search for newer papers. Health-aware reshaping is only *partly* new: Elfar et al. (DATE 2021,
  TCAD 2022) already have morphing actions with health-dependent success (never evaluated). Use the
  "safe to claim" wording there. When a direction turns out to be already published, log it and
  move the backlog towards something that is not.
- **Papers we cannot read.** When a paper's full text is behind a paywall or cannot be opened, add
  it to [`papers_needed.md`](papers_needed.md) (title, authors, year, DOI, why it matters) and name it
  in the day's log entry. Gokul downloads them on college Wi-Fi and puts the PDFs in
  `docs/research/papers/` on the laptop (not committed).
- **Do not edit** the paper, the report or the slides (`paper/`, `report/`); Gokul edits those.

## How a day runs

1. Read `log.md` (last entry) and `backlog.md` (first open item).
2. Do one step of about an hour. Heavy compute (training, sweeps) runs on the laptop CPU
   (Ryzen 7, 16 threads, no GPU) in a visible window, sized to finish within the hour.
3. Commit code and small result files (CSV, PNG, logs under ~5 MB) and add a log entry.
   Big files (models, raw game logs) stay on the laptop; the log says where.
4. Push to `research-daily`. Tick the backlog item or split it if it needs more days.

Experiment numbers continue from 22.
