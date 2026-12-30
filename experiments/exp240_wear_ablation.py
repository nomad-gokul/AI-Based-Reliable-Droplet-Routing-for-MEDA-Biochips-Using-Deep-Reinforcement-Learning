"""
Experiment 240: does each part keep the chip healthier over its life (log 2026-12-30 (20))? From the chip-life result
files of the eight ablation corners (Exps 236, 239), the electrodes dead at the end of each chip's life (health
< 0.1) and the total move time over all jobs; 2^3 contrasts / 4 with a paired bootstrap over chips. A negative
effect on dead electrodes means the part leaves fewer dead electrodes.

    python experiments/exp240_wear_ablation.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp231_ablation_real as e231                               # noqa: E402

OUT = os.path.join(ROOT, "results", "ablation")
TRACKS = ["L-elfar", "L-elfar-ds", "L-elfar-30x60", "L-elfar-real"]
TERMS = ["health", "speed", "shape", "health x speed", "speed x shape"]


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 240: dead electrodes at end of life and total move time, eight ablation corners", ""]
    for key, lab in (("dead_electrodes", "dead electrodes at end of life"), ("total_time", "total move time (steps)"),
                     ("electrodes_used", "electrodes ever actuated")):
        md += [f"## {lab}", "", "| track | ours | A* | " + " | ".join(TERMS) + " |", "|---|---|---|" + "---|" * len(TERMS)]
        for t in TRACKS:
            V = {k: np.array([c[key] for c in json.load(open(os.path.join(ROOT, "results", "benchmark", t, f"{r}.json")))["chips"]], float)
                 for k, r in e231.GRID.items()}
            n = len(V[(1, 1, 1)])
            idx = rng.integers(0, n, (10_000, n))
            cells = []
            for name in TERMS:
                pc = sum(e231.contrast(e231.EFFECTS[name], k) * V[k] for k in V) / 4
                lo, hi = np.percentile(pc[idx].mean(1), [2.5, 97.5])
                cells.append(f"{pc.mean():+.0f} [{lo:+.0f}, {hi:+.0f}]")
            md.append(f"| {t} | {V[(1, 1, 1)].mean():.0f} | {V[(0, 0, 0)].mean():.0f} | " + " | ".join(cells) + " |")
        md.append("")
    open(os.path.join(OUT, "SUMMARY_wear.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
