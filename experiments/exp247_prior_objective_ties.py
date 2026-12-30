"""
Experiment 247: is Exp 245's stand-in for Elfar et al.'s objective handicapped by its ties? Under step cost 1 / p many
routes have the same expected cycle count, and Dijkstra keeps whichever it finds first. abl-health-reshape-tb breaks
those ties by least time (cost 1 / p + 1e-4 duration), the fairest reading of a cycle-count objective on a chip with
shape-dependent speed. Headline on time on V-soft-elfar, V-hard-elfar and the realistic boards (tiers from the five
planners), and chip life on L-elfar-real; ours minus each stand-in, 95 % CI.

    python -m medabench.score --router abl-health-reshape-tb --track T   (T = the four boards and L-elfar-real)
    python experiments/exp247_prior_objective_ties.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
from medaroute import seq_scoring as ss                           # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "ablation")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
e34.NAMES.update({"abl-health-reshape": "stand-in", "abl-health-reshape-tb": "stand-in, ties by time"})
OURS = e34.NAMES["hv-reshaping"]
SIN = ("stand-in", "stand-in, ties by time")


def main():
    md = ["# Experiment 247: the stand-in for Elfar et al.'s objective with ties broken by time", "",
          "| board | stand-in | ties by time | ours | ours minus stand-in | ours minus ties-by-time |", "|---|---|---|---|---|---|"]
    for tr in ("V-soft-elfar", "V-hard-elfar", "V-soft-elfar-real", "V-hard-elfar-real"):
        rows, _ = e34.single_long(tr, routers=FIVE + ["abl-health-reshape", "abl-health-reshape-tb"])
        p = os.path.join(OUT, f"{tr}_ties_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        five = {s: {n: v for n, v in data[s].items() if n not in SIN} for s in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in (OURS,) + SIN}
        cells = []
        for n in SIN:
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][n], 1.5)) for s in S],
                                       n_boot=5000)
            cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
        md.append(f"| {tr} | {100 * H[SIN[0]]:.1f} % | {100 * H[SIN[1]]:.1f} % | {100 * H[OURS]:.1f} % | " + " | ".join(cells) + " |")
    t = "L-elfar-real"
    L = {r: np.load(os.path.join(ROOT, "results", "benchmark", t, f"{r}.npz"))["success"].mean(1)
         for r in ("hv-reshaping", "abl-health-reshape", "abl-health-reshape-tb")}
    cells = []
    for r in ("abl-health-reshape", "abl-health-reshape-tb"):
        d = ss.bootstrap_chips([(L["hv-reshaping"], L[r])])
        cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
    md.append(f"| {t} (chip life) | {100 * L['abl-health-reshape'].mean():.1f} % | {100 * L['abl-health-reshape-tb'].mean():.1f} % | "
              f"{100 * L['hv-reshaping'].mean():.1f} % | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_formal_synthesis_ties.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
