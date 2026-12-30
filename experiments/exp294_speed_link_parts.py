"""
Experiment 294: with a weak shape-speed link (6 extra time steps per move and reshape, Exps 291, 293), which part of
ours still pays: the shape changes or the durations in its cost? Ours (expected time duration / p, reshaping) against
abl-health-time (same cost, fixed 3 x 4 shape), abl-health-reshape (expected attempts 1 / p, reshaping, durations
ignored) and health-aware A* (1 / p, fixed shape), on the v1.0 boards and on the -o6 boards. Single droplet: headline
on time over the tiers set by the five planners on each board (as in Exp 291); chip life: share of jobs on time,
mean over 10 chips. Ours minus each, 95 % CI (bootstrap over tasks, or over chips).

    python -m medabench.score --router R --track T   (R = abl-health-time, abl-health-reshape;
                                                     T = V-*-elfar-real-o6, L-elfar-real-o6)
    python experiments/exp294_speed_link_parts.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring, seq_scoring as ss                  # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
PARTS = ["hv-reshaping", "abl-health-time", "abl-health-reshape", "health-astar"]
LAB = {"hv-reshaping": "ours", "abl-health-time": "ours, fixed shape", "abl-health-reshape": "ours, durations ignored",
       "health-astar": "health-aware A* (both off)"}


def main():
    for r in PARTS:
        e34.NAMES.setdefault(r, LAB[r])
    md = ["# Experiment 294: which part of ours pays with a weak shape-speed link", "",
          "Brackets: ours minus it, 95 % CI. Single droplet: headline on time; chip life: share of jobs on time.", "",
          "| track | " + " | ".join(LAB[r] for r in PARTS) + " |", "|---|" + "---|" * len(PARTS)]
    for b in ("soft", "hard"):
        for tr in (f"V-{b}-elfar-real", f"V-{b}-elfar-real-o6"):
            five = scoring.load(os.path.join(OUT, f"{tr}_long.csv"))
            tiers = scoring.tiers_from_results(five, 1.5)
            S = [s for s in sorted(five) if tiers[s] in scoring.HEADLINE_TIERS]
            p = os.path.join(OUT, f"{tr}_parts_long.csv")
            rows, _ = e34.single_long(tr, routers=PARTS)
            e34.write_long(p, rows)
            data = scoring.load(p)
            names = [e34.NAMES[r] for r in PARTS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in names}
            cells = [f"{100 * H[names[0]]:.1f} %"]
            for n in names[1:]:
                d = scoring.bootstrap_diff([(scoring.on_time(data[s][names[0]], 1.5), scoring.on_time(data[s][n], 1.5))
                                            for s in S], n_boot=5000)
                cells.append(f"{100 * H[n]:.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}])")
            md.append(f"| {tr} | " + " | ".join(cells) + " |")
    for tr in ("L-elfar-real", "L-elfar-real-o6"):
        L = {r: np.load(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))["success"].mean(1) for r in PARTS}
        cells = [f"{100 * L[PARTS[0]].mean():.1f} %"]
        for r in PARTS[1:]:
            d = ss.bootstrap_chips([(L[PARTS[0]], L[r])])
            cells.append(f"{100 * L[r].mean():.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}])")
        md.append(f"| {tr} (chip life) | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_speed_link_parts.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
