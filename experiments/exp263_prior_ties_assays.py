"""
Experiment 263: is the closest prior objective's bioassay loss (Exps 246, 262) only its ties? On a fresh chip every step
has the same success chance, so min expected cycles (abl-health-reshape) is indifferent to speed. Its ties-by-time
variant (abl-health-reshape-tb, Exp 247) breaks equal costs by least time. The three realistic bioassays under both
move models (A-*-30x60-ds, A-*-real-mh), 20 chips; runs before the first late run; ours minus each stand-in, 95 %
bootstrap over chips; mean finishing time of a run.

    python -m medabench.score --router abl-health-reshape-tb --track T   (T = the six tracks)
    python experiments/exp263_prior_ties_assays.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp193_assay_30x60_ds as e193                              # noqa: E402

OUT = os.path.join(ROOT, "results", "assay_life")
R = ("hv-reshaping", "abl-health-reshape", "abl-health-reshape-tb")


def ci(d, rng):
    lo, hi = np.percentile([d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)], [2.5, 97.5])
    return f"{d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}]"


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 263: the closest prior objective on the realistic bioassays, with ties broken by time", "",
          "Runs before the first late run (of 30 for PCR, 10 for the others), mean over 20 chips; mean finishing time of a run in brackets.", "",
          "| assay | move model | ours | stand-in | ties by time | ours minus stand-in | ours minus ties-by-time | chips ahead of ties-by-time | limit |",
          "|---|---|---|---|---|---|---|---|---|"]
    for a in ("pcr", "invitro", "protein"):
        for t, lab in ((f"A-{a}-real-mh", "mean health"), (f"A-{a}-30x60-ds", "Elfar frontier")):
            L, T = {}, {}
            for r in R:
                L[r] = e193.life(np.load(os.path.join(e193.RES, t, f"{r}.npz"))["success"].astype(bool))
                c = json.load(open(os.path.join(e193.RES, t, f"{r}.json")))["chips"]
                T[r] = np.mean([x["mean_time_finished"] for x in c if x["mean_time_finished"]])
                lim = c[0]["limit"]
            d = L[R[0]] - L[R[2]]
            md.append(f"| {a} | {lab} | " + " | ".join(f"{L[r].mean():.1f} ({T[r]:.0f})" for r in R) + " | "
                      f"{ci(L[R[0]] - L[R[1]], rng)} | {ci(d, rng)} | {(d > 0).sum()}/{len(d)} | {lim} |")
    open(os.path.join(OUT, "SUMMARY_prior_ties.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
