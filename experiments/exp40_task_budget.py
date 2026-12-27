"""
Experiment 40: how many tasks per setting does the benchmark need?

For the headline difference between the two best routers on each track (stored Exp 34 results),
subsample n tasks per setting (n = 25, 50, 100, 200, all) many times and report the median width of
the 95 % paired bootstrap interval and how often the interval excludes zero (power). This tells a user
how small a task budget still separates routers, e.g. for a quick check before a full run.

    python experiments/exp40_task_budget.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring  # noqa: E402

PUB = os.path.join(ROOT, "results", "published_v1")
OUT = os.path.join(ROOT, "results", "task_budget")
PAIRS = {"V-soft": ("Health- and velocity-aware reshaping (ours)", "Health-aware A*", 1.5),
         "V-hard": ("Health- and velocity-aware reshaping (ours)", "Shiro 2022", 1.5),
         "V-hard-elfar": ("Health- and velocity-aware reshaping (ours)", "Health-aware A*", 1.5),
         "M": ("Joint planning (ours)", "Sequential reshaping (ours)", 2.0)}
NS = (25, 50, 100, 200, None)


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(0)
    md = ["# Experiment 40: tasks per setting needed to separate the two best routers", "",
          "| track | pair | n per setting | difference (pts) | median CI width (pts) | CI excludes 0 |", "|---|---|---|---|---|---|"]
    for track, (a, b, slack) in PAIRS.items():
        data = scoring.load(os.path.join(PUB, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(data, slack)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        A = [scoring.on_time(data[s][a], slack) for s in S]
        B = [scoring.on_time(data[s][b], slack) for s in S]
        N = min(len(x) for x in A)
        for n in NS:
            m = N if n is None else n
            widths, excl, diffs = [], 0, []
            reps = 1 if n is None else 200
            for _ in range(reps):
                idx = [rng.choice(len(x), m, replace=False) for x in A]
                groups = [(x[i], y[i]) for x, y, i in zip(A, B, idx)]
                d, lo, hi = scoring.bootstrap_diff(groups, n_boot=1000, seed=int(rng.integers(1 << 30)))
                widths.append(hi - lo); excl += lo > 0 or hi < 0; diffs.append(d)
            md.append(f"| {track} | {a.split(' (')[0]} vs {b.split(' (')[0]} | {m if n else f'{m} (all)'} | "
                      f"{100 * np.mean(diffs):+.1f} | {100 * np.median(widths):.1f} | {100 * excl / reps:.0f} % |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
