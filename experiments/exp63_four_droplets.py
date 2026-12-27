"""
Experiment 63: four droplets at once (track variant M-k4: 30, 40, 50 % blocked, 100 tasks each, deadline 2 x).

Sequential health-aware A*, sequential reshaping, joint planning and joint planning with the deadline-aware plan
choice (Exp 61; with 4 droplets it tries 5 droplet orders instead of all 24). Tiers from this set's own results;
paired bootstrap against joint planning.

    python experiments/exp63_four_droplets.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "four_droplets")
ROUTERS = ["seq-health-astar", "seq-hv-reshaping", "joint-hv-reshaping", "joint-on-time"]
e34.NAMES["joint-on-time"] = "Joint planning, plan chosen for the deadline"


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = e34.multi_long("M-k4", routers=ROUTERS)
    p = os.path.join(OUT, "M-k4_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    ref = e34.NAMES["joint-hv-reshaping"]
    md = ["# Experiment 63: four droplets (M-k4)", "",
          "| setting | " + " | ".join(e34.NAMES[r] for r in ROUTERS) + " |", "|---|" + "---|" * len(ROUTERS)]
    for s in sorted(data):
        md.append(f"| {s} | " + " | ".join(f"{100 * scoring.on_time(data[s][e34.NAMES[r]], 2.0).mean():.1f} %"
                                          for r in ROUTERS) + " |")
    md += ["", "Mean over the three settings, and difference from joint planning (pts, 95 % paired CI):", ""]
    S = sorted(data)
    for r in ROUTERS:
        n = e34.NAMES[r]
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 2.0), scoring.on_time(data[s][ref], 2.0)) for s in S], n_boot=5000)
        h = np.mean([scoring.on_time(data[s][n], 2.0).mean() for s in S])
        md.append(f"- {n}: {100 * h:.1f} %, {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
