"""
Experiment 201: planning time on the fabricated chip's 30 x 60 shape and under Shiro et al.'s diagonal rule. For
each board, the first 10 tasks of every blockage level, counting only tasks that have a route (a task with no
route has the sentinel deadline of 2 steps and is rejected almost at once): median, 95th percentile and maximum time of one `plan` call
(ms, one core) for ours, Shiro 2022 and health-aware A*. Exp 126 measured square chips of 30 to 120 cells.

    python experiments/exp201_plan_time_30x60.py
"""
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.tracks import TRACKS, make_single                  # noqa: E402

OUT = os.path.join(ROOT, "results", "planning_time_new")
BOARDS = ["V-soft", "V-soft-30x60", "V-soft-ds", "V-hard", "V-hard-30x60", "V-hard-ds", "V-soft-elfar-30x60",
          "V-hard-elfar-30x60"]
R = [("hv-reshaping", "ours"), ("shiro2022", "Shiro 2022"), ("health-astar", "health-aware A*")]
N = 10


def main():
    md = ["# Experiment 201: planning time per task (ms, one core; 10 tasks per blockage level, tasks with a route)", "",
          "| board | " + " | ".join(f"{lab} median / p95 / max" for _, lab in R) + " |", "|---|" + "---|" * len(R)]
    for b in BOARDS:
        tr = TRACKS[b]
        t = {r: [] for r, _ in R}
        for lvl in range(len(tr.levels)):
          for i in range(N):
            chip, s, g, (b_dl, _), _, _ = make_single(tr, lvl, i)
            if b_dl <= 2:
                continue
            view = ChipView(chip)
            for r, _ in R:
                P = get_router(r)
                t0 = time.perf_counter(); P.plan(view, s, g, b_dl); t[r].append(1000 * (time.perf_counter() - t0))
        md.append(f"| {b} ({len(t[R[0][0]])} tasks) | " + " | ".join(
            f"{np.median(t[r]):.1f} / {np.percentile(t[r], 95):.1f} / {max(t[r]):.1f}" for r, _ in R) + " |")
        print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_30x60.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
