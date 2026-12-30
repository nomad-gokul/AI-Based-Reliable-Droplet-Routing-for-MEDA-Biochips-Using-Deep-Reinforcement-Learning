"""
Experiment 246: the closest prior objective (Exp 245's stand-in for Elfar et al.'s min-expected-cycles synthesis with
morphing, abl-health-reshape) on the three published bioassays at 30 x 60, 20 chips, under v1.0's max(h, w)
diagonal rule (A-*-30x60, Exp 187) and Shiro et al.'s h + w (A-*-30x60-ds, Exp 193). Chip life in runs before the first late run, and successful runs; ours minus the
stand-in with a 95 % bootstrap over chips.

    python -m medabench.score --router abl-health-reshape --track A-<assay>-30x60[-ds]
    python experiments/exp246_prior_objective_assays.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp193_assay_30x60_ds as e193                              # noqa: E402

OUT = os.path.join(ROOT, "results", "assay_life")


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 246: bioassays (30 x 60), ours against Elfar et al.'s objective (stand-in)", "",
          "| assay | diagonal rule | ours: runs before first late run | stand-in | Shiro 2022 | ours minus stand-in (95 % CI) | chips ahead | successful runs, ours / stand-in |",
          "|---|---|---|---|---|---|---|---|"]
    for a, t in [(a, a + sfx) for sfx in ("-30x60", "-30x60-ds") for a in ("A-pcr", "A-invitro", "A-protein")]:
        S = {r: np.load(os.path.join(e193.RES, t, f"{r}.npz"))["success"].astype(bool)
             for r in ("hv-reshaping", "abl-health-reshape", "shiro2022")}
        L = {r: e193.life(v) for r, v in S.items()}
        d = L["hv-reshaping"] - L["abl-health-reshape"]
        lo, hi = np.percentile([d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)], [2.5, 97.5])
        md.append(f"| {a} | {'h + w' if t.endswith('-ds') else 'max(h, w)'} | {L['hv-reshaping'].mean():.1f} | {L['abl-health-reshape'].mean():.1f} | {L['shiro2022'].mean():.1f} | "
                  f"{d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}] | {(d > 0).sum()}/{len(d)} | "
                  f"{S['hv-reshaping'].sum(1).mean():.1f} / {S['abl-health-reshape'].sum(1).mean():.1f} |")
    open(os.path.join(OUT, "SUMMARY_prior_objective.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
