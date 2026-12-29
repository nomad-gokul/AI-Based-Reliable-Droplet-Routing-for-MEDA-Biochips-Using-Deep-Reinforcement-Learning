"""
Experiment 154: Holm correction for the self-calibration claims ("hv-calibrated-chip beats ours" on every biased,
drifting or coarse-sensor track; Exps 148-153), Exp 100's one-sided shifted bootstrap over chips (20,000 resamples).
Chip-life tracks: per-job success per chip; bioassay tracks: runs before the first late run per chip.

    python experiments/exp154_holm_calibration.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp100_holm as e100                                         # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "holm")
LIFE = ["L-elfar-bm40", "L-elfar-bm25", "L-elfar-bm10", "L-elfar-bm25-sd15", "L-elfar-sd20", "L-elfar-drift", "L-elfar-b1"]
ASSAY = ["A-pcr-c20-bm25", "A-invitro-c20-bm25", "A-protein-c20-bm25"]


def life(ok):
    return np.array([int(np.argmin(r)) if (~r).any() else len(r) for r in ok.astype(bool)], float)


def main():
    rng = np.random.default_rng(0)
    claims = []
    for t in LIFE + ASSAY:
        a, b = (np.load(os.path.join(RES, t, r + ".npz"))["success"] for r in ("hv-calibrated-chip", "hv-reshaping"))
        a, b = (a.mean(1), b.mean(1)) if t.startswith("L-") else (life(a), life(b))
        claims.append((t, *e100.pvalue([(a, b)], rng)))
    m = len(claims)
    order = np.argsort([c[2] for c in claims])
    adj, run = np.zeros(m), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * claims[i][2]))
        adj[i] = run
    md = [f"# Experiment 154: Holm over the {m} self-calibration claims", "",
          "| track | calibrated minus ours | p | Holm p | holds at 0.05 |", "|---|---|---|---|---|"]
    for (t, pt, p), q in zip(claims, adj):
        val = f"{100 * pt:+.1f} pts" if t.startswith("L-") else f"{pt:+.2f} runs"
        md.append(f"| {t} | {val} | {p:.5f} | {q:.5f} | {'yes' if q < 0.05 else 'no'} |")
    md += ["", f"{int((adj < 0.05).sum())} of {m} hold after Holm at 0.05."]
    open(os.path.join(OUT, "SUMMARY_calibration.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
