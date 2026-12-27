"""
Experiment 62: what a wrong speed model costs our router.

(1) Chips with unit speed (every step one time step; V-soft-unit, V-hard-unit, Exp 46): our router knowing it
    (hv-reshaping) against our router assuming Shiro et al.'s shape-dependent speed (hv-reshaping-shiro-model).
(2) Chips with shape-dependent speed (V-soft, V-hard, v1.0): our router against the same health-aware
    reshaping planner assuming unit speed (abl-health-reshape, Exp 35).
Tiers from each set's own results (Exp 46 for the unit tracks), paired bootstrap against health-aware A*.

    python experiments/exp62_speed_model_mismatch.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "speed_model_mismatch")
e34.NAMES.update({"hv-reshaping-shiro-model": "ours, assuming shape-dependent speed",
                  "abl-health-reshape": "ours, assuming unit speed"})
SETS = [("V-soft-unit", "unit speed", ["health-astar", "hv-reshaping", "hv-reshaping-shiro-model"]),
        ("V-hard-unit", "unit speed", ["health-astar", "hv-reshaping", "hv-reshaping-shiro-model"]),
        ("V-soft", "shape-dependent", ["health-astar", "hv-reshaping", "abl-health-reshape"]),
        ("V-hard", "shape-dependent", ["health-astar", "hv-reshaping", "abl-health-reshape"])]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 62: wrong speed model", "",
          "| track | true speed | router | headline on time | vs health-aware A* (pts, 95 % CI) |", "|---|---|---|---|---|"]
    for track, speed, routers in SETS:
        full = os.path.join(e34.OUT, f"{track}_long.csv")
        if os.path.exists(full):
            tiers = scoring.tiers_from_results(scoring.load(full), 1.5)
        rows, _ = e34.single_long(track, routers=routers)
        p = os.path.join(OUT, f"{track}_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        if not os.path.exists(full):
            tiers = scoring.tiers_from_results(data, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        ref = e34.NAMES["health-astar"]
        for r in routers:
            n = e34.NAMES[r]
            h = np.mean([scoring.on_time(data[s][n], 1.5).mean() for s in S])
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 1.5), scoring.on_time(data[s][ref], 1.5)) for s in S], n_boot=5000)
            md.append(f"| {track} | {speed} | {n} | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
