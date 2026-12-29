"""
Experiment 130: which part of our router carries the gain on long routes? Exp 35's 2 x 2 x 2 ablation (health,
speed, shape switches; eight routers) run on V-soft and V-hard at 30 x 30, 60 x 60 and 90 x 90, tasks pooled and
binned by least time T (short < 80, medium 80-160, long >= 160). Tasks no router delivers on time are left out.
Main effect of a switch = mean on-time rate (t <= ceil(1.5 T)) of the four corners with it on minus the four with
it off; paired bootstrap 95 % CI over tasks.

    python -m medabench.score --router R --track T   (R = abl-time, abl-health-time, abl-health-reshape, plus Exp 127's
                                                      five, T = V-soft/V-hard-s60, -s90)
    python experiments/exp130_ablation_length.py
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp34_published_routers as e34                             # noqa: E402
import exp35_ablation as e35                                      # noqa: E402

OUT = os.path.join(ROOT, "results", "ablation")
BINS = [("short (T < 80)", 0, 80), ("medium (80-160)", 80, 160), ("long (T >= 160)", 160, 10 ** 9)]
FACTORS = {"health": 0, "speed": 1, "shape": 2}


def tasks(track):
    rows, _ = e34.single_long(track, routers=list(e35.GRID.values()))
    D = {}
    for tr, s, i, name, ok, t, T in rows:
        D.setdefault((s, i), {"T": T})[name] = int(ok and t <= math.ceil(1.5 * T))
    names = {k: e34.NAMES[v] for k, v in e35.GRID.items()}
    out = []
    for d in D.values():
        if all(n in d for n in names.values()) and any(d[n] for n in names.values()):
            out.append((d["T"], np.array([d[names[c]] for c in sorted(e35.GRID)], float)))
    return out


def main():
    corners = sorted(e35.GRID)
    md = ["# Experiment 130: ablation main effects by route length (30, 60 and 90 pooled)", ""]
    for base in ("V-soft", "V-hard"):
        X = []
        for tr in (base, f"{base}-s60", f"{base}-s90"):
            X += tasks(tr)
        md += [f"## {base}", "", "| route length | tasks | ours | health | speed | shape |", "|---|---|---|---|---|---|"]
        for lab, lo, hi in BINS:
            M = np.array([v for T, v in X if lo <= T < hi])
            g = np.random.default_rng(0)
            idx = g.integers(0, len(M), (5000, len(M)))
            cells = []
            for f, j in FACTORS.items():
                w = np.array([(1 if c[j] else -1) / 4 for c in corners])
                e = M @ w
                b = e[idx].mean(1)
                cells.append(f"{100 * e.mean():+.1f} [{100 * np.percentile(b, 2.5):+.1f}, {100 * np.percentile(b, 97.5):+.1f}]")
            ours = M[:, corners.index((1, 1, 1))].mean()
            md.append(f"| {lab} | {len(M)} | {100 * ours:.1f} % | " + " | ".join(cells) + " |")
        md.append("")
    open(os.path.join(OUT, "SUMMARY_length.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
