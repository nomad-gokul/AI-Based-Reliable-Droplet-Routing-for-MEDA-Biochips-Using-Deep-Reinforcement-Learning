"""
Experiment 74: windowed space-time planning in Liang et al.'s simulator (fixing the deadlocks of Exp 73).

`liang_env.WindowedPlanner` against the Experiment 21 health-aware PlannerAgent, under their unchanged rules (no
wait action; too-close steps are contamination events), 2 / 3 / 4 droplets, degrade 0.5, chips 0-4, 2,000 games in a
row per chip (each method wears its own copy of the chip). Reported: all droplets arrived, clean (arrived with no
too-close step), steps; mean over chips with a t interval (4 df).

    python experiments/exp74_liang_windowed.py              # degrade 0.5
    DEGRADE=1.0 python experiments/exp74_liang_windowed.py  # every electrode degradable
"""
import csv
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import liang_env as le                            # noqa: E402

OUT = os.path.join(ROOT, "results", "liang_windowed")
GAMES = 2000
DEGRADE = float(os.environ.get("DEGRADE", "0.5"))


def job(arg):
    n, chip, method = arg
    t0 = time.time()
    env = le.make_env(30, 60, n, DEGRADE, seed=chip)
    tasks = le.task_list(env, GAMES, chip)
    pol = (le.WindowedPlanner() if method == "windowed" else le.WindowedPlanner(health_aware=False)
           if method == "windowed-blind" else le.PlannerAgent(health_aware=True))
    rows = [le.run_episode(env, t, pol) for t in tasks]
    out = dict(droplets=n, chip=chip, method=method, success=np.mean([r["success"] for r in rows]),
               clean=np.mean([r["clean"] for r in rows]), steps=np.mean([r["steps"] for r in rows]))
    print(f"{method} n={n} chip {chip}: {100 * out['success']:.1f} % arrived, {100 * out['clean']:.1f} % clean "
          f"({time.time() - t0:.0f} s)", flush=True)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(n, c, m) for n in (4, 3, 2) for c in range(5) for m in ("windowed", "planner")]
    with Pool(4) as pool:
        rows = pool.map(job, jobs)
    sfx = "" if DEGRADE == 0.5 else f"_degrade{DEGRADE:g}"
    with open(os.path.join(OUT, f"per_chip{sfx}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    md = [f"# Experiment 74: windowed space-time planning in Liang et al.'s simulator (degrade {DEGRADE:g}, 5 chips x 2,000 games)", "",
          "| droplets | planner arrived | windowed arrived | gain | planner clean | windowed clean | gain | steps planner / windowed |",
          "|---|---|---|---|---|---|---|---|"]
    for n in (2, 3, 4):
        P = {m: [r for r in rows if r["droplets"] == n and r["method"] == m] for m in ("planner", "windowed")}
        line = f"| {n} |"
        for key in ("success", "clean"):
            a = np.array([r[key] for r in sorted(P["planner"], key=lambda r: r["chip"])])
            b = np.array([r[key] for r in sorted(P["windowed"], key=lambda r: r["chip"])])
            d = b - a
            ci = 2.776 * d.std(ddof=1) / np.sqrt(len(d))
            line += f" {100 * a.mean():.1f} % | {100 * b.mean():.1f} % | {100 * d.mean():+.1f} +- {100 * ci:.1f} |"
        line += f" {np.mean([r['steps'] for r in P['planner']]):.1f} / {np.mean([r['steps'] for r in P['windowed']]):.1f} |"
        md.append(line)
    open(os.path.join(OUT, f"SUMMARY{sfx}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
