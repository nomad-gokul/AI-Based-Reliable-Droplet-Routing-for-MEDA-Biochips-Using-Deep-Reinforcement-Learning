"""
Experiment 109 summary from results/large_chip/jobs.jsonl. Two joint-planning tasks (50 % blocked, tasks 13 and 14)
had not finished after 40 minutes each and were stopped; they are counted as failures (a controller with a time
limit would fail them too), and the comparison is also given without them.

    python experiments/exp109_summary.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring                                      # noqa: E402

OUT = os.path.join(ROOT, "results", "large_chip")
ROUTERS = ["seq-health-astar", "seq-hv-reshaping", "joint-hv-nodes-5"]
STOPPED = {(1, 13), (1, 14)}


def main():
    rows = [json.loads(l) for l in open(os.path.join(OUT, "jobs.jsonl"))]
    R = {(r["router"], r["level"], r["task"]): r for r in rows}
    md = ["# Experiment 109: 60 x 60 chip, 8 droplets (30 and 50 % blocked, 15 tasks each, one die)", "",
          "| router | on time | vs joint planning (limit 5) | without the 2 stopped tasks | s per task, median | max |",
          "|---|---|---|---|---|---|"]
    for drop in (False, True):
        pass
    for r in ROUTERS:
        cells = []
        for drop in (False, True):
            g = []
            for li in (0, 1):
                ids = [i for i in range(15) if not (drop and (li, i) in STOPPED)]
                a = np.array([R[(r, li, i)]["on_time"] if (r, li, i) in R else 0.0 for i in ids])
                b = np.array([R[("joint-hv-nodes-5", li, i)]["on_time"] if ("joint-hv-nodes-5", li, i) in R else 0.0
                              for i in ids])
                g.append((a, b))
            d = scoring.bootstrap_diff(g, n_boot=5000)
            cells.append((np.mean([a.mean() for a, _ in g]), d))
        sec = [x["seconds"] for k, x in R.items() if k[0] == r]
        (h, d), (h2, d2) = cells
        md.append(f"| {r} | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                  f"{100 * h2:.1f} % ({100 * d2[0]:+.1f} [{100 * d2[1]:+.1f}, {100 * d2[2]:+.1f}]) | "
                  f"{np.median(sec):.1f} | {max(sec):.0f}{' (+2 stopped at 40 min)' if r.startswith('joint') else ''} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
