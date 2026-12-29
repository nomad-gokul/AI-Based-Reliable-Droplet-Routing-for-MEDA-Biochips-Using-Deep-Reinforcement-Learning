"""
Experiment 194: is our router near the best possible on-time rate under Shiro et al.'s diagonal rule? Exp 137's exact
values (no dice) on V-soft-ds and V-hard-ds; headline settings from each board's own results
(results/chip_size/<track>_ds_long.csv, Exp 190).

    python experiments/exp190_diagonal_rule.py     # first
    python experiments/exp194_optimum_ds.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
from medabench.tracks import TRACKS                               # noqa: E402
import exp34_published_routers as e34                             # noqa: E402
import exp56_deadline_optimum as e56                              # noqa: E402

OUT = os.path.join(ROOT, "results", "chip_size")
SETS = ["V-soft-ds", "V-hard-ds"]


def main():
    names = [e34.NAMES[r] for r in e56.PLANNERS] + ["optimum (deadline-aware DP)"]
    md = ["# Experiment 194: distance to the optimal on-time rate under Shiro et al.'s diagonal rule (exact, no dice)", ""]
    for track in SETS:
        tr = TRACKS[track]
        ref = scoring.load(os.path.join(OUT, f"{track}_ds_long.csv"))
        tiers = scoring.tiers_from_results(ref, 1.5)
        L = [li for li, b in enumerate(tr.levels) if tiers[f"b{b:.2f}"] in scoring.HEADLINE_TIERS]
        with Pool(4) as pool:
            res = pool.map(e56.job, [(track, li) for li in range(len(tr.levels))])
        P = np.stack(res)
        np.save(os.path.join(OUT, f"{track}_exact.npy"), P)
        head = P[L].mean(axis=(0, 2))
        md += [f"## {track} (headline settings: " + ", ".join(f"{tr.levels[li]:.0%}" for li in L) + ")", "",
               "| router | expected headline on time | gap to the optimum (pts) | share of the optimum |",
               "|---|---|---|---|"]
        for n, v in sorted(zip(names, head), key=lambda t: -t[1]):
            md.append(f"| {n} | {100 * v:.1f} % | {100 * (head[-1] - v):.1f} | {100 * v / head[-1]:.0f} % |")
        md.append("")
        print("\n".join(md[-10:]), flush=True)
        open(os.path.join(OUT, "SUMMARY_optimum_ds.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
