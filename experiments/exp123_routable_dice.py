"""
Experiment 123: the candidate v1.1 single-droplet walled tracks (V-hard-r, V-hard-elfar-r) with 3 dice per task
(`--die 0/1/2`), all 8 levels as the headline (every level is medium or hard on both, Exps 119-120); on time by the
v1.0 rule (t <= ceil(1.5 T)), paired task bootstrap against health-aware A*.

    python -m medabench.score --router R --track T --die d   (d = 1, 2; die 0 is the stored run)
    python experiments/exp123_routable_dice.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

ROUTERS = ["deadline-dp", "hv-reshaping", "shiro2022", "keszocze2017", "health-astar", "astar", "elfar2023"]
OUT = os.path.join(ROOT, "results", "reachable")


def on_time(track, r, T):
    arrs = []
    for d in range(3):
        z = np.load(os.path.join(ROOT, "results", "benchmark", track, r + (f".die{d}" if d else "") + ".npz"))
        arrs.append(z["delivered"] & (z["time"] <= np.ceil(1.5 * T)))
    return np.stack(arrs, -1).astype(float)                       # levels x tasks x dice


def main():
    md = ["# Experiment 123: candidate walled tracks with 3 dice per task (all 8 levels)", "",
          "| track | router | on time | vs health-aware A* |", "|---|---|---|---|"]
    for track in ("V-hard-r", "V-hard-elfar-r"):
        T = e34.least_times_single(track)
        X = {r: on_time(track, r, T) for r in ROUTERS}
        for r in ROUTERS:
            g = [(X[r][li].mean(1), X["health-astar"][li].mean(1)) for li in range(X[r].shape[0])]
            d = scoring.bootstrap_diff(g, n_boot=5000)
            md.append(f"| {track} | {r} | {100 * X[r].mean():.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, "
                      f"{100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_routable_dice.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
