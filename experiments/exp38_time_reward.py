"""
Experiment 38: does a time-aware reward close the gap between deep RL and the planners?

Part 1 (benchmark): the Elfar 2023 policy retrained with one change to its reward, a cost per time step
of electrode moves (medabench/learned.py ElfarTimeEnv, model elfar2023-time.pt), scored on the four
2:1 V tracks by experiments/exp34_published_routers.py.

Part 2 (on the paper's own chips): 300 held-out chips of Elfar et al.'s training distribution
(seeds 2,000,000 + j, never used in training or model selection), routed by both policies and by
the planners, on the same executor and dice. This separates the two possible causes of the
benchmark gap: the objective (time vs moves) and the chip distribution (the benchmark's blockage
chips are unlike the paper's chips). Deadline 1.5 T with T the least time of the 3x4 droplet with
the 2:1 library, health ignored.

    python experiments/exp38_time_reward.py
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router, run_task                       # noqa: E402
from medabench.learned import ElfarEnv                           # noqa: E402
from medaroute.shapes import FrontierChip, shape_library, plan   # noqa: E402

OUT = os.path.join(ROOT, "results", "time_reward")
ROUTERS = ["elfar2023", "elfar2023-time", "health-astar", "abl-health-time", "hv-reshaping", "astar"]
N = 300


def main():
    os.makedirs(OUT, exist_ok=True)
    shapes = shape_library(12, max_aspect=2.0)
    base = shapes.index((3, 4))
    res = {r: {"on": [], "del": [], "ratio": []} for r in ROUTERS}
    for j in range(N):
        env = ElfarEnv()
        env.reset(seed=2_000_000 + j)
        chip = FrontierChip(env.chip.h.copy(), shapes, bits=3)
        s, g = (*env.st[:2], base), (*env.goal[:2], base)
        ref = plan(chip, s, g, "time", True)
        T = sum(d for _, d, _ in ref) if ref else 1
        dl, nd = math.ceil(1.5 * T), math.ceil(10 * T)
        for r in ROUTERS:
            R = get_router(r)
            R.reset("elfar-heldout", j)
            out = run_task(R, chip, s, g, nd, np.random.default_rng(5_000_000 + j))
            res[r]["del"].append(out.success)
            res[r]["on"].append(out.success and out.time <= dl)
            if out.success:
                res[r]["ratio"].append(out.time / T)
    md = ["# Experiment 38, part 2: on Elfar et al.'s own chip distribution (300 held-out chips)", "",
          "| router | on time (1.5 T) | delivered (10 T) | median time / T (delivered) |", "|---|---|---|---|"]
    for r in ROUTERS:
        d = res[r]
        md.append(f"| {r} | {100 * np.mean(d['on']):.1f} % | {100 * np.mean(d['del']):.1f} % | "
                  f"{np.median(d['ratio']):.2f} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
