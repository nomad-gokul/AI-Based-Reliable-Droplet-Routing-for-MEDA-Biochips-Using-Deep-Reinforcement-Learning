"""
Experiment 238: planning time against chip size (Exp 43 on larger and realistic boards). Wall-clock time of one
plan() call per task for the five planners, and of the whole route() call for the deadline-aware DP (the on-time
optimum, which plans as it goes), 30 tasks at the middle
setting of V-soft-elfar (30 x 30), V-soft-elfar-s60 (60 x 60), V-soft-s90 (90 x 90, mean-health model; no Elfar
90 x 90 track), V-soft-elfar-real and V-hard-elfar-real (30 x 60 realistic), one process. Median and 90th
percentile in ms. Read the numbers as relative: the machine is shared.

    python experiments/exp238_decision_time_scale.py
"""
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                    # noqa: E402
from medabench.api import Actuator, ChipView                                  # noqa: E402
from medabench.tracks import TRACKS, make_single                    # noqa: E402

OUT = os.path.join(ROOT, "results", "decision_time")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping", "deadline-dp"]
BOARDS = ["V-soft-elfar", "V-soft-elfar-s60", "V-soft-s90", "V-soft-elfar-real", "V-hard-elfar-real"]
N = 30


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 238: planning time per task against chip size (ms, median / 90th percentile over "
          f"{N} tasks at each board's middle setting)", "",
          "| router | " + " | ".join(BOARDS) + " |", "|---|" + "---|" * len(BOARDS)]
    cols = {r: [] for r in ROUTERS}
    for b in BOARDS:
        tr = TRACKS[b]
        li = len(tr.levels) // 2
        tasks = [make_single(tr, li, i) for i in range(N)]
        for r in ROUTERS:
            R = get_router(r)
            ts = []
            for i, (chip, s, g, (b_dl, b_nd), seed, _) in enumerate(tasks):
                view = ChipView(chip)
                R.reset("timing", i)
                t0 = time.perf_counter()
                if r == "deadline-dp":                            # no separate plan(): the whole route() is timed
                    R.route(view, s, g, Actuator(chip, s, b_nd, np.random.default_rng(seed + 1)))
                else:
                    R.plan(view, s, g, b_dl)
                ts.append(1000 * (time.perf_counter() - t0))
            cols[r].append(f"{np.median(ts):.1f} / {np.percentile(ts, 90):.1f}")
        print(b, "done", flush=True)
    for r in ROUTERS:
        md.append(f"| {r} | " + " | ".join(cols[r]) + " |")
    md += ["", "Chip sizes: " + ", ".join(f"{b} {TRACKS[b].size} x {TRACKS[b].width or TRACKS[b].size}" for b in BOARDS)]
    open(os.path.join(OUT, "SUMMARY_scale.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
