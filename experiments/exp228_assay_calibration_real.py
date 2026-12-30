"""
Experiment 228: self-calibration on the published bioassays in the realistic setting (30 x 60, Shiro et al.'s diagonal
rule). A-*-30x60-ds with a correct sensor and A-*-real-bm25 (sensor 0.25 low); ours and ours + self-calibration (window 500), 20 chips; chip life in runs before
the first late run, paired over chips.

    python -m medabench.score --router R --track A-<assay>-30x60-ds | A-<assay>-real-bm25   (R = hv-reshaping, hv-calibrated-chip-w500-e8)
    python experiments/exp228_assay_calibration_real.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")


def runs(t, r):
    ok = np.load(os.path.join(RES, t, f"{r}.npz"))["success"].astype(bool)
    return np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in ok], float)


def ci(d, rng):
    b = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
    lo, hi = np.percentile(b, [2.5, 97.5])
    return f"{d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}], {(d > 0).sum()}/{len(d)}"


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 228: self-calibration on bioassays at 30 x 60 with the diagonal rule (runs before the first late run, 20 chips)", "",
          "| assay | ours, correct sensor | + calibration, correct | ours, 0.25 low | + calibration, 0.25 low | "
          "calibration gain, 0.25 low (runs, 95 % CI, chips ahead) | calibration gain, correct |",
          "|---|---|---|---|---|---|---|"]
    for a in ("pcr", "invitro", "protein"):
        t, tb = f"A-{a}-30x60-ds", f"A-{a}-real-bm25"
        u, uc, b, bc = runs(t, "hv-reshaping"), runs(t, "hv-calibrated-chip-w500-e8"), runs(tb, "hv-reshaping"), \
            runs(tb, "hv-calibrated-chip-w500-e8")
        md.append(f"| {a} | {u.mean():.1f} | {uc.mean():.1f} | {b.mean():.1f} | {bc.mean():.1f} | {ci(bc - b, rng)} | "
                  f"{ci(uc - u, rng)} |")
    open(os.path.join(OUT, "SUMMARY_assay_calibration_real.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
