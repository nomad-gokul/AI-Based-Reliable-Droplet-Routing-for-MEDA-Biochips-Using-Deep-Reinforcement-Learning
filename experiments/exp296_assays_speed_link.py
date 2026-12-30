"""
Experiment 296: the realistic bioassays with a weaker shape-speed link. A-pcr-real-o6, A-invitro-real-o6
and A-protein-real-o6 are A-*-30x60-ds (Exp 193: 30 x 60 chips, Elfar's model, Shiro et al.'s h + w diagonal rule)
with 6 extra time steps on every move and reshape (Exp 291), frozen; deadlines from the same slower moves. 20 chips,
30 runs each. Chip life in runs before the first late run; ours minus the next best published router and minus the
stand-in for Elfar et al.'s objective (Exp 246), 95 % bootstrap over chips; the v1.0 rows beside them.

    python -m medabench.score --router R --track A-<assay>-real-o6
        (R = hv-reshaping, health-astar, shiro2022, astar, abl-health-reshape)
    python experiments/exp296_assays_speed_link.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp193_assay_30x60_ds as e193                              # noqa: E402

OUT = os.path.join(ROOT, "results", "assay_life")
PUB = ["astar", "health-astar", "keszocze2017", "shiro2022"]
NAME = {"astar": "A*", "health-astar": "health-aware A*", "keszocze2017": "Keszocze 2017", "shiro2022": "Shiro 2022"}


def ci(d, rng):
    lo, hi = np.percentile([d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)], [2.5, 97.5])
    return f"{d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}]"


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 296: the realistic bioassays (30 x 60, h + w diagonals) with a weaker shape-speed link", "",
          "Chip life in runs before the first late run (of 30), mean over 20 chips.", "",
          "| assay | extra steps per move | ours | next best published | ours minus it (95 % CI) | chips ahead | stand-in for Elfar et al.'s objective | ours minus stand-in |",
          "|---|---|---|---|---|---|---|---|"]
    for a in ("pcr", "invitro", "protein"):
        for t, lab in ((f"A-{a}-30x60-ds", "0 (v1.0, Exp 193)"), (f"A-{a}-real-o6", "6")):
            f = lambda r: os.path.join(e193.RES, t, f"{r}.npz")                     # noqa: E731
            L = {r: e193.life(np.load(f(r))["success"].astype(bool))
                 for r in ["hv-reshaping", "abl-health-reshape"] + PUB if os.path.exists(f(r))}
            nb = max((r for r in PUB if r in L), key=lambda r: L[r].mean())
            d = L["hv-reshaping"] - L[nb]
            ds = L["hv-reshaping"] - L["abl-health-reshape"]
            md.append(f"| {a} | {lab} | {L['hv-reshaping'].mean():.1f} | {NAME[nb]} {L[nb].mean():.1f} | {ci(d, rng)} | "
                      f"{(d > 0).sum()}/{len(d)} | {L['abl-health-reshape'].mean():.1f} | {ci(ds, rng)} |")
    open(os.path.join(OUT, "SUMMARY_real_speed_link.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
