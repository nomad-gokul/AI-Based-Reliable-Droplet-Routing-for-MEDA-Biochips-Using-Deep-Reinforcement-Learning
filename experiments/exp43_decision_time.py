"""
Experiment 43: decision time of each router.

Wall-clock time a router spends deciding (planning, or policy inference for the learned routers)
per task, on 50 tasks each of V-soft at 20 %, 50 % and 80 % blocked, one CPU core, everything else
as in the benchmark (the actuator's own time is not counted for planners, which plan once; for the
step-by-step learned routers the whole route() call is timed, which includes their inference at
every step). Measured while other jobs ran on the machine, so read the numbers as relative.

    python experiments/exp43_decision_time.py
"""
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import torch                                                        # noqa: E402
from medabench import get_router                                    # noqa: E402
from medabench.api import Actuator, ChipView                        # noqa: E402
from medabench.tracks import TRACKS, make_single                    # noqa: E402

torch.set_num_threads(1)
OUT = os.path.join(ROOT, "results", "decision_time")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping", "elfar2023"]


def main():
    os.makedirs(OUT, exist_ok=True)
    tr = TRACKS["V-soft"]
    md = ["# Experiment 43: decision time per task (ms, median over 50 tasks; V-soft, 2:1 shapes)", "",
          "| router | 20 % | 50 % | 80 % |", "|---|---|---|---|"]
    for r in ROUTERS:
        R = get_router(r)
        cells = []
        for li in (1, 4, 7):
            ts = []
            for i in range(50):
                chip, s, g, (b_dl, b_nd), seed, _ = make_single(tr, li, i)
                R.reset("timing", i)
                act = Actuator(chip, s, b_nd, np.random.default_rng(seed + 1))
                view = ChipView(chip)
                t0 = time.perf_counter()
                if hasattr(R, "plan") and not getattr(R, "learned", False):
                    R.plan(view, s, g, b_nd)
                else:
                    R.route(view, s, g, act)
                ts.append(1000 * (time.perf_counter() - t0))
            cells.append(f"{np.median(ts):.1f}")
        md.append(f"| {r} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
