"""
Experiment 139: family-wise error control for the claims added on 29 December (Exps 127, 128, 134, 138). One-sided
p-values for "our router beats router X" (Exp 100's shifted bootstrap, 20,000 resamples), Holm-corrected over all
of them together:
  * single-droplet boards V-soft/V-hard at 60 x 60 and 90 x 90: on-time at 1.5 x, tasks resampled within each
    headline setting (tiers from each track's own results), against every other router;
  * chip life L-simple/L-elfar at 60 x 60 and over 3,000 jobs: mean per-job success per chip, chips resampled;
  * bioassays on 48 x 48 with 20 chips: runs before the first late run per chip, chips resampled.

    python experiments/exp139_holm_new.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp100_holm as e100                                         # noqa: E402

OUT = os.path.join(ROOT, "results", "holm")
RES = os.path.join(ROOT, "results", "benchmark")
OURS = "Health- and velocity-aware reshaping (ours)"
ROUTERS = ["health-astar", "shiro2022", "astar"]


def life(ok):
    return np.array([int(np.argmin(r)) if (~r).any() else len(r) for r in ok.astype(bool)], float)


def main():
    rng = np.random.default_rng(0)
    claims = []
    for tr in ("V-soft-s60", "V-hard-s60", "V-soft-s90", "V-hard-s90"):
        data = scoring.load(os.path.join(ROOT, "results", "chip_size", f"{tr}_long.csv"))
        tiers = scoring.tiers_from_results(data, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        for other in sorted({r for s in S for r in data[s]} - {OURS}):
            groups = [(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][other], 1.5)) for s in S]
            claims.append((tr, other, *e100.pvalue(groups, rng)))
    for tr in ("L-simple-s60", "L-elfar-s60", "L-simple-3k", "L-elfar-3k"):
        a = np.load(os.path.join(RES, tr, "hv-reshaping.npz"))["success"].mean(1)
        for r in ROUTERS:
            b = np.load(os.path.join(RES, tr, r + ".npz"))["success"].mean(1)
            claims.append((tr, r, *e100.pvalue([(a, b)], rng)))
    for tr in ("A-pcr-s48-c20", "A-invitro-s48-c20", "A-protein-s48-c20"):
        a = life(np.load(os.path.join(RES, tr, "hv-reshaping.npz"))["success"])
        for r in ROUTERS:
            b = life(np.load(os.path.join(RES, tr, r + ".npz"))["success"])
            claims.append((tr, r, *e100.pvalue([(a, b)], rng)))
    m = len(claims)
    order = np.argsort([c[3] for c in claims])
    adj, run = np.zeros(m), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * claims[i][3]))
        adj[i] = run
    md = [f"# Experiment 139: Holm correction over the {m} claims added on 29 December", "",
          "| track | ours against | lead | p | Holm p | holds at 0.05 |", "|---|---|---|---|---|---|"]
    for (tr, other, pt, p), q in zip(claims, adj):
        unit = "pts" if tr.startswith(("V-", "L-")) else "runs"
        val = 100 * pt if unit == "pts" else pt
        md.append(f"| {tr} | {other} | {val:+.1f} {unit} | {p:.5f} | {q:.5f} | {'yes' if q < 0.05 else 'no'} |")
    md += ["", f"{int((adj < 0.05).sum())} of {m} claims hold after Holm at 0.05."]
    open(os.path.join(OUT, "SUMMARY_dec29.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
