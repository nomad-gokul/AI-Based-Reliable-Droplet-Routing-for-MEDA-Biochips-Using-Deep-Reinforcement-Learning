"""
Experiment 58: the deadline-aware optimal policy on the dice-based board, including the lifetime tracks.

`deadline-dp` (Experiment 56) against our expected-time router on V-hard-elfar and V-soft-elfar (frozen
Exp 34 tiers, paired bootstrap) and on the lifetime tracks L-simple and L-elfar (1,000 jobs per chip, 10
chips; per-chip bootstrap), where maximising each job's on-time chance might wear the chip faster.

    python experiments/exp58_deadline_dp_board.py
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

OUT = os.path.join(ROOT, "results", "deadline_dp_board")
e34.NAMES.update({"deadline-dp": "deadline-aware DP (optimal on the sensed model)",
                  "hv-reshaping-mid": "ours + bin-midpoint estimate"})


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 58: deadline-aware DP on the dice-based board", "",
          "## Single droplet (headline on time, frozen tiers)", "",
          "| track | DP | ours | ours + midpoint | health-aware A* | DP minus ours (pts, 95 % CI) |", "|---|---|---|---|---|---|"]
    routers = ["health-astar", "hv-reshaping", "hv-reshaping-mid", "deadline-dp"]
    for track in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"):
        ref = scoring.load(os.path.join(e34.OUT, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(ref, 1.5)
        rows, _ = e34.single_long(track, routers=routers)
        p = os.path.join(OUT, f"{track}_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        h = {}
        for r in routers:
            n = e34.NAMES[r]
            h[r] = float(np.mean([scoring.on_time(data[s][n], 1.5).mean() for s in S])) if n in data[S[0]] else float("nan")
        a, b = e34.NAMES["deadline-dp"], e34.NAMES["hv-reshaping"]
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], 1.5), scoring.on_time(data[s][b], 1.5)) for s in S], n_boot=5000)
        md.append(f"| {track} | {100 * h['deadline-dp']:.1f} % | {100 * h['hv-reshaping']:.1f} % | {100 * h['hv-reshaping-mid']:.1f} % | "
                  f"{100 * h['health-astar']:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    md += ["", "## Lifetime (10 chips x 1,000 jobs): on-time jobs, jobs before the first late job, on-time lead over health-aware A*", "",
           "| track | router | on time | first late job | lead over health-aware A* (pts, 95 % CI over chips) |", "|---|---|---|---|---|"]
    for track in ("L-simple", "L-elfar"):
        rows = e34.assay_long(track, routers=routers)
        p = os.path.join(OUT, f"{track}_jobs.csv")
        with open(p, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"])
            w.writerows(rows)
        data = seq_scoring.load(p)
        _, _, pooled = seq_scoring.score(data, "Health-aware A*", n_boot=2000)
        for r in pooled:
            v = r["on_time_vs_ref"]
            md.append(f"| {track} | {r['router']} | {100 * r['on_time']:.1f} % | {r['first_fail']:.0f} | "
                      f"{100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
