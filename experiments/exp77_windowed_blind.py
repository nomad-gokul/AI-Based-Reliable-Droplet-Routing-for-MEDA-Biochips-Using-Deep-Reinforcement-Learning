"""
Experiment 77: how much of the windowed planner's gain in Liang et al.'s simulator is health-awareness?

The windowed space-time planner with health ignored (every move cost 1, move probability taken as 1 when planning)
against the health-aware windowed planner and the Exp 21 health-aware planner, 2 and 4 droplets, degrade 0.5 and
1.0, chips 0-4, 2,000 games in a row each (Exp 74 protocol; its windowed / planner results are re-run here).

    python experiments/exp77_windowed_blind.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp74_liang_windowed as e74                               # noqa: E402

OUT = os.path.join(ROOT, "results", "liang_windowed")


def main():
    rows = []
    md = ["# Experiment 77: health-blind windowed planner (5 chips x 2,000 games)", "",
          "| degrade | droplets | Exp 21 planner | windowed, health-blind | windowed, health-aware | health's share of the gain |",
          "|---|---|---|---|---|---|"]
    for deg in (0.5, 1.0):
        e74.DEGRADE = deg
        jobs = [(n, c, m) for n in (4, 2) for c in range(5) for m in ("windowed-blind", "windowed", "planner")]
        with Pool(4) as pool:
            res = pool.map(e74.job, jobs)
        for n in (2, 4):
            v = {m: np.mean([r["success"] for r in res if r["droplets"] == n and r["method"] == m])
                 for m in ("planner", "windowed-blind", "windowed")}
            gain = v["windowed"] - v["planner"]
            share = (v["windowed"] - v["windowed-blind"]) / gain if gain else float("nan")
            md.append(f"| {deg:g} | {n} | {100 * v['planner']:.1f} % | {100 * v['windowed-blind']:.1f} % | "
                      f"{100 * v['windowed']:.1f} % | {100 * share:.0f} % |")
            print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_blind.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
