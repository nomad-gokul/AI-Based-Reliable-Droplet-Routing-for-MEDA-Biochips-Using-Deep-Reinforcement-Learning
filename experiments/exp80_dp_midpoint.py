"""
Experiment 80: the deadline-aware DP with a 1-bit health sensor, planning on the sensed value or on the bin-midpoint
estimate (Exp 49), against our router with and without the midpoint (V-hard-elfar-b1: frozen Exp 34 tiers, paired
bootstrap; L-elfar-b1: per-chip bootstrap), each against health-aware A*.

    python experiments/exp80_dp_midpoint.py
"""
import csv
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring, seq_scoring                       # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "dp_midpoint")
ROUTERS = ["health-astar", "hv-reshaping", "hv-reshaping-mid", "deadline-dp", "deadline-dp-mid"]
e34.NAMES.update({"hv-reshaping-mid": "ours + bin-midpoint estimate", "deadline-dp": "deadline-aware DP",
                  "deadline-dp-mid": "deadline-aware DP + bin-midpoint estimate"})


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 80: deadline-aware DP with a 1-bit sensor", "", "## V-hard-elfar-b1 (headline on time)", "",
          "| router | on time | vs health-aware A* |", "|---|---|---|"]
    ref = scoring.load(os.path.join(e34.OUT, "V-hard-elfar_long.csv"))
    tiers = scoring.tiers_from_results(ref, 1.5)
    rows, _ = e34.single_long("V-hard-elfar-b1", routers=ROUTERS)
    p = os.path.join(OUT, "V-hard-elfar-b1_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
    ha = e34.NAMES["health-astar"]
    for r in ROUTERS:
        n = e34.NAMES[r]
        h = np.mean([scoring.on_time(data[s][n], 1.5).mean() for s in S])
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 1.5), scoring.on_time(data[s][ha], 1.5)) for s in S], n_boot=5000)
        md.append(f"| {n} | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    md += ["", "## L-elfar-b1 (10 chips x 1,000 jobs)", "", "| router | on time | jobs before the first late job | vs health-aware A* |", "|---|---|---|---|"]
    rows = e34.assay_long("L-elfar-b1", routers=ROUTERS)
    p = os.path.join(OUT, "L-elfar-b1_jobs.csv")
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"])
        w.writerows(rows)
    _, _, pooled = seq_scoring.score(seq_scoring.load(p), "Health-aware A*", n_boot=2000)
    for r in pooled:
        v = r["on_time_vs_ref"]
        md.append(f"| {r['router']} | {100 * r['on_time']:.1f} % | {r['first_fail']:.0f} | {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
