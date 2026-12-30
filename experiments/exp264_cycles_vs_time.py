"""
Experiment 264: how much slower is a min-expected-cycles plan than a least-time plan on a fresh chip? Exp 263 found the
closest prior objective plans fewer steps but longer time. Here, over the start and goal pairs of V-soft-elfar-real
(level 0, 300 tasks), on a fault-free 30 x 60 chip with Shiro et al.'s h + w diagonals, under both move models: the
planned duration of the min-expected-cycles plan (cost 1 / p, abl-health-reshape) and its ties-by-time variant, over the
least-time plan; share of pairs where it is slower; shapes used.

    python experiments/exp264_cycles_vs_time.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.tracks import TRACKS, make_single, shapes_and_base     # noqa: E402
from medaroute.shapes import FrontierChip, ShapeChip, plan             # noqa: E402

OUT = os.path.join(ROOT, "results", "ablation")


def main():
    tr = TRACKS["V-soft-elfar-real"]
    shapes, base = shapes_and_base(tr.aspect, tr.volume)
    H, W = tr.size, tr.width
    pairs = []
    for i in range(300):
        _, S, G, *_ = make_single(tr, 0, i)
        pairs.append((S, G))
    md = ["# Experiment 264: min expected cycles against least time on a fault-free 30 x 60 chip (h + w diagonals)", "",
          "300 start and goal pairs of V-soft-elfar-real. Planned duration over the least-time plan's.", "",
          "| move model | plan | mean duration ratio | median | 90th percentile | slower on | over 1.5 x (late even on a fault-free chip) | steps, mean | reshapes, mean |",
          "|---|---|---|---|---|---|---|---|---|"]
    for lab, chip in (("mean health", ShapeChip(np.ones((H, W)), shapes)),
                      ("Elfar frontier", FrontierChip(np.ones((H, W)), shapes, bits=3))):
        chip.diag_sum = True
        P = {c: [plan(chip, s, g, c, True) for s, g in pairs] for c in ("time", "health", "health_tb")}
        dur = {c: np.array([sum(d for _, d, _ in p) for p in P[c]], float) for c in P}
        for c, name in (("time", "least time"), ("health", "min expected cycles"), ("health_tb", "min expected cycles, ties by time")):
            r = dur[c] / dur["time"]
            steps = np.mean([len(p) for p in P[c]])
            resh = np.mean([sum(1 for a, b in zip([s] + [v for v, _, _ in p], [v for v, _, _ in p]) if a[2] != b[2])
                            for (s, _), p in zip(pairs, P[c])])
            md.append(f"| {lab} | {name} | {r.mean():.3f} | {np.median(r):.3f} | {np.percentile(r, 90):.3f} | "
                      f"{100 * (r > 1 + 1e-9).mean():.0f} % | {100 * (r > 1.5).mean():.0f} % | {steps:.1f} | {resh:.1f} |")
    open(os.path.join(OUT, "SUMMARY_cycles_vs_time.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
