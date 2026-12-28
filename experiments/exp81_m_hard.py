"""
Experiment 81: several droplets on chips with walls (track variant M-hard: 2 or 3 droplets, 2-8 % walls, graded
health as V-hard, 2:1 shapes, 100 tasks per setting, deadline 2 x). Tiers from this set's own results; paired
bootstrap against joint planning.

    python experiments/exp81_m_hard.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
ROUTERS = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-fixed-shape", "joint-time-only", "joint-health-only", "joint-hv-reshaping", "joint-on-time"]
e34.NAMES["joint-on-time"] = "Joint planning, plan chosen for the deadline"
e34.NAMES["joint-fixed-shape"] = "Joint planning, fixed shape (ablation)"
e34.NAMES["joint-time-only"] = "Joint planning, health ignored (ablation)"
e34.NAMES["joint-health-only"] = "Joint planning, speed ignored (ablation)"


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = e34.multi_long("M-hard", routers=ROUTERS)
    p = os.path.join(OUT, "M-hard_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    tiers = scoring.tiers_from_results(data, 2.0)
    S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
    ref = e34.NAMES["joint-hv-reshaping"]
    md = ["# Experiment 81: several droplets on walled chips (M-hard)", "", "Tiers: " + ", ".join(f"{s} {tiers[s]}" for s in sorted(data)), "",
          "| router | headline on time | vs joint planning (pts, 95 % CI) |", "|---|---|---|"]
    out = []
    for r in ROUTERS:
        n = e34.NAMES[r]
        if n not in data[S[0]]:
            continue
        h = np.mean([scoring.on_time(data[s][n], 2.0).mean() for s in S])
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 2.0), scoring.on_time(data[s][ref], 2.0)) for s in S], n_boot=5000)
        out.append((h, f"| {n} | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |"))
    md += [x for _, x in sorted(out, key=lambda t: -t[0])]
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
