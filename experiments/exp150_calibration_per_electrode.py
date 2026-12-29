"""
Experiment 150: self-calibration when the sensor error differs per electrode. L-elfar with a fixed per-electrode
reading offset drawn from N(-0.25, 0.15) (L-elfar-bm25-sd15) and from N(0, 0.2) (L-elfar-sd20), against Exp 149's
constant offsets. hv-calibrated-chip estimates one offset for the whole chip, so it can remove the mean error but
not the spread.

    python -m medabench.score --router R --track L-elfar-<bm25-sd15|sd20>   (R = hv-calibrated-chip, hv-reshaping, health-astar)
    python experiments/exp150_calibration_per_electrode.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp149_calibration_bias_sizes as e149                      # noqa: E402

e149.TR = [("L-elfar", "none"), ("L-elfar-bm25", "-0.25 on every electrode"),
           ("L-elfar-bm25-sd15", "N(-0.25, 0.15) per electrode"), ("L-elfar-sd20", "N(0, 0.2) per electrode")]


def main():
    import numpy as np
    from medaroute import seq_scoring as ss
    md = ["# Experiment 150: self-calibration with per-electrode sensor errors (L-elfar, 10 chips x 1,000 jobs)", "",
          "| reading error | ours | self-calibrating (per chip) | health-aware A* | calibrated minus ours | chips ahead |",
          "|---|---|---|---|---|---|"]
    for t, lab in e149.TR:
        S = {r: np.load(os.path.join(e149.RES, t, r + ".npz"))["success"].mean(1)
             for r in ("hv-reshaping", "hv-calibrated-chip", "health-astar")}
        d = ss.bootstrap_chips([(S["hv-calibrated-chip"], S["hv-reshaping"])])
        md.append(f"| {lab} | {100 * S['hv-reshaping'].mean():.1f} % | {100 * S['hv-calibrated-chip'].mean():.1f} % | "
                  f"{100 * S['health-astar'].mean():.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                  f"{(S['hv-calibrated-chip'] > S['hv-reshaping']).sum()}/10 |")
    open(os.path.join(e149.OUT, "SUMMARY_calibration_per_electrode.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
