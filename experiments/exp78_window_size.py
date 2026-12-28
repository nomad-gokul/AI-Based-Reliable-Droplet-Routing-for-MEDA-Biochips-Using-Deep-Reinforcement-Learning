"""
Experiment 78: sensitivity of the windowed planner to its window (Liang et al.'s simulator, degrade 0.5, 4 droplets,
chips 0-4, first 500 games each): window 4, 8 (Exp 74's choice) and 16 time steps.

    python experiments/exp78_window_size.py
"""
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import liang_env as le                            # noqa: E402

OUT = os.path.join(ROOT, "results", "liang_windowed")


def job(arg):
    win, chip = arg
    env = le.make_env(30, 60, 4, 0.5, seed=chip)
    tasks = le.task_list(env, 500, chip)
    pol = le.WindowedPlanner(window=win)
    t0 = time.time()
    r = [le.run_episode(env, t, pol) for t in tasks]
    return win, chip, np.mean([x["success"] for x in r]), np.mean([x["clean"] for x in r]), (time.time() - t0) / len(tasks)


def main():
    with Pool(4) as pool:
        res = pool.map(job, [(w, c) for w in (4, 8, 16) for c in range(5)])
    md = ["# Experiment 78: window size (4 droplets, degrade 0.5, 5 chips x 500 games)", "",
          "| window | all arrived | clean | seconds per game |", "|---|---|---|---|"]
    for w in (4, 8, 16):
        r = [x for x in res if x[0] == w]
        md.append(f"| {w} | {100 * np.mean([x[2] for x in r]):.1f} % | {100 * np.mean([x[3] for x in r]):.1f} % | {np.mean([x[4] for x in r]):.2f} |")
    open(os.path.join(OUT, "SUMMARY_window.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
