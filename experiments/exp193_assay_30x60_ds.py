"""
Experiment 193: the most realistic set-up here: the three published bioassays on the fabricated chip's 30 x 60 shape
with Shiro et al.'s diagonal rule (a diagonal move takes h + w steps; A-*-30x60-ds), 20 chips, against Exp 187's
A-*-30x60. Chip life in runs before the first late run, ours against the next best, paired over chips.

    python -m medabench.score --router R --track A-<assay>-30x60-ds   (R = hv-reshaping, health-astar, shiro2022, astar)
    python experiments/exp193_assay_30x60_ds.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "assay_life")
ROUTERS = [("hv-reshaping", "ours"), ("health-astar", "health-aware A*"), ("shiro2022", "Shiro 2022"), ("astar", "A*")]


def life(ok):
    return np.array([int(np.argmin(r)) if (~r).any() else len(r) for r in ok.astype(bool)])


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 193: bioassays on a 30 x 60 chip with Shiro et al.'s diagonal rule (runs before the first late run)", "",
          "| assay | chip | " + " | ".join(n for _, n in ROUTERS) + " | ours minus the next best (runs, 95 % CI over chips) | successful runs, ours / next best |",
          "|---|---|" + "---|" * (len(ROUTERS) + 2)]
    for a in ("A-pcr", "A-invitro", "A-protein"):
        for t, lab in ((a + "-30x60", "30 x 60, diagonal max(h, w)"), (a + "-30x60-ds", "30 x 60, diagonal h + w")):
            S = {r: np.load(os.path.join(RES, t, f"{r}.npz"))["success"].astype(bool) for r, _ in ROUTERS}
            L = {r: life(S[r]) for r, _ in ROUTERS}
            nb = max((r for r, _ in ROUTERS[1:]), key=lambda r: L[r].mean())
            d = L["hv-reshaping"] - L[nb]
            boot = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
            lo, hi = np.percentile(boot, [2.5, 97.5])
            md.append(f"| {a} | {lab} | " + " | ".join(f"{L[r].mean():.1f}" for r, _ in ROUTERS) +
                      f" | {d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}] vs {dict(ROUTERS)[nb]}, ahead on {(d > 0).sum()}/{len(d)} |"
                      f" {S['hv-reshaping'].sum(1).mean():.1f} / {S[nb].sum(1).mean():.1f} |")
    open(os.path.join(OUT, "SUMMARY_30x60_ds.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
