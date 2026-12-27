"""
Experiment 44: how many tasks can be routed at all?

On chips where blocked electrodes are walls (V-hard, 2:1 shapes; blockage-hard, the legacy 3:1
library), the share of the 300 tasks per level whose goal can be reached by some sequence of moves
and reshapes (A* over position and shape, health ignored), and with a fixed 3x4 shape. A task that
no router can route is lost for every router, so this bounds what any router can achieve and shows
how much of the reshaping gain is reachability.

    python experiments/exp44_reachable.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.tracks import TRACKS, make_single     # noqa: E402
from medaroute.shapes import plan                     # noqa: E402

OUT = os.path.join(ROOT, "results", "reachable")


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 44: tasks that can be routed at all (walls)", "",
          "| blocked | fixed 3x4 | 2:1 shapes | 3:1 shapes |", "|---|---|---|---|"]
    t2, t3 = TRACKS["V-hard"], TRACKS["blockage-hard"]
    for li, b in enumerate(t2.levels):
        fixed = r2 = r3 = 0
        for i in range(t2.n):
            chip, s, g, *_ = make_single(t2, li, i)
            fixed += plan(chip, s, g, "unit", False) is not None
            r2 += plan(chip, s, g, "unit", True) is not None
            chip3, s3, g3, *_ = make_single(t3, li, i)
            r3 += plan(chip3, s3, g3, "unit", True) is not None
        md.append(f"| {100 * b:.0f} % | {100 * fixed / t2.n:.1f} % | {100 * r2 / t2.n:.1f} % | {100 * r3 / t2.n:.1f} % |")
        print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
