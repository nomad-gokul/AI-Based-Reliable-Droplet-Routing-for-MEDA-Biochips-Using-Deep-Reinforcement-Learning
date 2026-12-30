"""
Experiment 245: ours against a stand-in for Elfar et al.'s formal-synthesis objective (DATE 2021, TCAD 2022), the
closest prior work (novelty_check.md row 1). Their synthesis query is Rmin=? [(not h) U g]: minimise the expected
number of cycles to reach the goal, with health-dependent move success and two morphing actions. On the benchmark's
executor a failed step leaves the droplet in place, so that minimum is a shortest path with step cost 1 / p over
states that include the shape, which is exactly the ablation corner abl-health-reshape ("health + shape, no speed",
Exp 35). It differs from the authors' tool in being solved by Dijkstra rather than PRISM-games, with no hazard bounds;
it is not their code. Ours adds shape-dependent step durations (cost duration / p).

Headline on time (tiers from each board's five planners) and the lead of ours with a 95 % paired bootstrap CI over
tasks, on every board where the corner was run; chip life from the per-job success over 10 chips.

    python experiments/exp245_formal_synthesis_objective.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring                                     # noqa: E402
from medaroute import seq_scoring as ss                           # noqa: E402

A = os.path.join(ROOT, "results", "ablation")
OURS, SYN = "Health- and velocity-aware reshaping (ours)", "health + shape (no speed)"
ABL = {"time, fixed shape", "health + time, fixed shape", SYN}
SINGLE = [(b, f"{b}_long.csv") for b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar")] + \
         [(f"{b}-{s}", f"{b}-{s}_abl_long.csv") for s in ("30x60", "ds", "c4") for b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar")] + \
         [(t, f"{t}_abl_long.csv") for t in ("V-soft-elfar-real", "V-hard-elfar-real", "V-soft-elfar-real-alt1", "V-hard-elfar-real-alt1")]
LIFE = ["L-elfar", "L-elfar-ds", "L-elfar-30x60", "L-elfar-real"]


def main():
    md = ["# Experiment 245: ours against Elfar et al.'s synthesis objective with morphing (min expected cycles)", "",
          "| board | stand-in for Elfar et al. | ours | ours minus it (95 % CI) |", "|---|---|---|---|"]
    for tr, f in SINGLE:
        p = os.path.join(A, f)
        if not os.path.exists(p):
            continue
        data = scoring.load(p)
        if SYN not in data[next(iter(data))]:
            continue
        five = {s: {n: v for n, v in data[s].items() if n not in ABL} for s in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        h = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in (OURS, SYN)}
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][SYN], 1.5)) for s in S],
                                   n_boot=5000)
        md.append(f"| {tr} | {100 * h[SYN]:.1f} % | {100 * h[OURS]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    md += ["", "Chip life (share of jobs on time; bootstrap over 10 chips; chips where ours is ahead):", "",
           "| track | stand-in | ours | ours minus it | chips ahead |", "|---|---|---|---|---|"]
    for t in LIFE:
        L = {r: np.load(os.path.join(ROOT, "results", "benchmark", t, f"{r}.npz"))["success"].mean(1)
             for r in ("hv-reshaping", "abl-health-reshape")}
        d = ss.bootstrap_chips([(L["hv-reshaping"], L["abl-health-reshape"])])
        md.append(f"| {t} | {100 * L['abl-health-reshape'].mean():.1f} % | {100 * L['hv-reshaping'].mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                  f"{(L['hv-reshaping'] > L['abl-health-reshape']).sum()}/{len(L['hv-reshaping'])} |")
    md += ["", "At looser deadlines (tiers from the five planners at that deadline):", "",
           "| board | deadline | stand-in | ours | ours minus it (95 % CI) |", "|---|---|---|---|---|"]
    for tr, f in SINGLE:
        if not tr.endswith(("elfar", "elfar-real")):
            continue
        data = scoring.load(os.path.join(A, f))
        five = {s: {n: v for n, v in data[s].items() if n not in ABL} for s in data}
        for sl in (2.0, 3.0):
            tiers = scoring.tiers_from_results(five, sl)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            h = {n: sum(scoring.on_time(data[s][n], sl).mean() for s in S) / len(S) for n in (OURS, SYN)}
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], sl), scoring.on_time(data[s][SYN], sl)) for s in S],
                                       n_boot=5000)
            md.append(f"| {tr} | {sl:g} T | {100 * h[SYN]:.1f} % | {100 * h[OURS]:.1f} % | "
                      f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(A, "SUMMARY_formal_synthesis.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
