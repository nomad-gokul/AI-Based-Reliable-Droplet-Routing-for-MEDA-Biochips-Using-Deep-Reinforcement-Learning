"""
Experiment 126: planning time of the single-droplet routers as the chip grows (V-hard's construction with
size 30, 60, 90 and 120; 20 tasks per size at 6 % walls): median and maximum time of `plan` (ms, one core) for
ours (hv-reshaping), health-aware A* and the deadline-aware DP (its tables and backward pass, as Exp 69).

    python experiments/exp126_plan_time_size.py
"""
import math
import os
import sys
import time
from dataclasses import replace

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.tracks import TRACKS, make_single                  # noqa: E402
import exp69_planning_time_new as e69                             # noqa: E402

OUT = os.path.join(ROOT, "results", "planning_time_new")
SIZES = (30, 60, 90, 120)
N = 20


def main():
    md = ["# Experiment 126: planning time against chip size (6 % walls, 20 tasks per size, ms, one core)", "",
          "| chip | ours median | ours max | health-aware A* median | deadline-dp median | deadline-dp max |",
          "|---|---|---|---|---|---|"]
    for size in SIZES:
        tr = replace(TRACKS["V-hard"], name=f"V-hard-{size}", size=size, levels=(0.06,), n=N)
        t = {"ours": [], "ha": [], "dp": []}
        for i in range(N):
            chip, s, g, (b_dl, _), _, _ = make_single(tr, 0, i)
            view = ChipView(chip)
            for key, r in (("ours", "hv-reshaping"), ("ha", "health-astar")):
                R = get_router(r)
                t0 = time.perf_counter(); R.plan(view, s, g, b_dl); t[key].append(1000 * (time.perf_counter() - t0))
            R = get_router("deadline-dp")
            t0 = time.perf_counter(); e69.dp_plan(R, view, s, g, b_dl); t["dp"].append(1000 * (time.perf_counter() - t0))
        md.append(f"| {size} x {size} | {np.median(t['ours']):.0f} | {max(t['ours']):.0f} | {np.median(t['ha']):.0f} | "
                  f"{np.median(t['dp']):.0f} | {max(t['dp']):.0f} |")
        print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_size.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
