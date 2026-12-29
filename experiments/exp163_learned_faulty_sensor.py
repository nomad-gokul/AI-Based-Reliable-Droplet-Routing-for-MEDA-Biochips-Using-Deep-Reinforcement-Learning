"""
Experiment 163: the learned Elfar 2023 router (rebuilt, Exp 34) with a faulty sensor over a chip's life. L-elfar with
a correct sensor, reading 0.25 low, gain 0.5 and 1 bit; per-job success over 10 chips x 1,000 jobs, with ours, ours
with self-calibration and health-aware A*.

    python -m medabench.score --router elfar2023 --track L-elfar-<bm25|x05>
    python experiments/exp163_learned_faulty_sensor.py
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
R = ("elfar2023", "health-astar", "hv-reshaping", "hv-calibrated-chip")


def main():
    md = ["# Experiment 163: the learned Elfar 2023 router with a faulty sensor (L-elfar, 10 chips x 1,000 jobs)", "",
          "| sensor | Elfar 2023 (learned) | health-aware A* | ours | ours + self-calibration | Elfar 2023 change from correct sensor |",
          "|---|---|---|---|---|---|"]
    base = None
    for t, lab in (("L-elfar", "correct"), ("L-elfar-bm25", "0.25 low"), ("L-elfar-x05", "gain 0.5"), ("L-elfar-b1", "1 bit")):
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"].mean() for r in R}
        base = S["elfar2023"] if base is None else base
        md.append(f"| {lab} | " + " | ".join(f"{100 * S[r]:.1f} %" for r in R) + f" | {100 * (S['elfar2023'] - base):+.1f} |")
    open(os.path.join(OUT, "SUMMARY_learned_sensor.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
