"""
Experiment 236: the health x speed x shape ablation over a chip's life on the realistic track L-elfar-real (Exp 221).
The eight corners of Exp 35 (astar, health-astar, abl-time, abl-health-time, keszocze2017, abl-health-reshape,
shiro2022, hv-reshaping) each run over the track's chips; the measure is the share of jobs on time over each chip's
life. 2^3 factorial contrasts / 4 with a paired bootstrap over chips (the same chips for every corner).

    python -m medabench.score --router R --track L-elfar-real   (R = each corner not yet run)
    python experiments/exp236_ablation_life_real.py
    TRACK=L-elfar|L-elfar-ds|L-elfar-30x60 python experiments/exp236_ablation_life_real.py   # Exp 239
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp231_ablation_real as e231                               # noqa: E402

TRACK = os.environ.get("TRACK", "L-elfar-real")      # Exp 239: L-elfar, L-elfar-ds, L-elfar-30x60
OUT = os.path.join(ROOT, "results", "ablation")


def main():
    S = {k: np.load(os.path.join(ROOT, "results", "benchmark", TRACK, f"{r}.npz"))["success"].mean(1)
         for k, r in e231.GRID.items()}                               # chips
    n = len(S[(1, 1, 1)])
    md = [f"# Experiment 236: health x speed x shape ablation over chip life on {TRACK} ({n} chips)", "",
          "| health | speed | shape | router | jobs on time over chip life |", "|---|---|---|---|---|"]
    for k in sorted(S, key=lambda k: -S[k].mean()):
        md.append(f"| {'x' if k[0] else ''} | {'x' if k[1] else ''} | {'x' if k[2] else ''} | {e231.LABEL[k]} | "
                  f"{100 * S[k].mean():.1f} % |")
    md += ["", "| effect (points, 2^3 contrast / 4) | estimate | 95 % CI | chips > 0 |", "|---|---|---|---|"]
    rng = np.random.default_rng(0)
    idx = rng.integers(0, n, (10_000, n))
    for name, code in e231.EFFECTS.items():
        per_chip = sum(e231.contrast(code, k) * S[k] for k in S) / 4
        lo, hi = np.percentile(per_chip[idx].mean(1), [2.5, 97.5])
        md.append(f"| {name} | {100 * per_chip.mean():+.1f} | [{100 * lo:+.1f}, {100 * hi:+.1f}] | "
                  f"{(per_chip > 0).sum()}/{n} |")
    open(os.path.join(OUT, "SUMMARY_life_real.md" if TRACK == "L-elfar-real" else f"SUMMARY_life_{TRACK}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
