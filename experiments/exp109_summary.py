"""
Experiment 109 summary: sequential routers from results/large_chip/jobs.jsonl, joint planning from
jobs_joint_fixed.jsonl (re-run after the fallback fix of Experiment 110; in the first run two tasks never finished).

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
STOPPED = set()


def main():
    rows = [r for r in map(json.loads, open(os.path.join(OUT, "jobs.jsonl"))) if not r["router"].startswith("joint")]
    rows += [json.loads(l) for l in open(os.path.join(OUT, "jobs_joint_fixed.jsonl"))]
    R = {(r["router"], r["level"], r["task"]): r for r in rows}
    md = ["# Experiment 109: 60 x 60 chip, 8 droplets (30 and 50 % blocked, 15 tasks each, one die)", "",
          "| router | on time | vs joint planning (limit 5) | s per task, median | max |",
          "|---|---|---|---|---|"]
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
                  f"{np.median(sec):.1f} | {max(sec):.0f} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
