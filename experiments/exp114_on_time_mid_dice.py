"""
Experiment 114: Exp 113's 1-bit result with 3 dice per task: joint-on-time-fast-mid on M-hard-elfar-b1 against
joint planning (limit 5) and its midpoint version, whose 3-dice results are stored by Exp 108 (same dice).

    python experiments/exp114_on_time_mid_dice.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench.tracks import TRACKS                               # noqa: E402
from medaroute import scoring                                      # noqa: E402
import exp86_m_hard_dice as e86                                   # noqa: E402
import exp87_m_hard_routable as e87                               # noqa: E402


def job(arg):
    a, li = arg
    import exp88_m_hard_elfar as e88
    e88.TRACK, e88.DICE = "M-hard-elfar-b1", 3
    return e88.job((a, li, "joint-on-time-fast-mid"))


def main():
    tr = TRACKS["M-hard"]
    masks = [e87.routable(tr, tr.droplets[a], li) for a, li in e86.SETS]
    with Pool(3) as pool:
        new = pool.map(job, e86.SETS)
    np.save(os.path.join(e86.OUT, "elfar_b1_on_time_mid_dice.npy"), np.stack(new))
    P = np.load(os.path.join(e86.OUT, "elfar_b1_mid.npy"))           # Exp 108: [nodes-5, nodes-5-mid], 3 dice
    md = ["# Experiment 114: 1-bit sensor, 3 dice per task (routable headline tasks of M-hard-elfar-b1)", "",
          "| router | on time | vs joint planning (limit 5) |", "|---|---|---|"]
    rows = [("joint planning, limit 5", [P[0, s] for s in range(3)]),
            ("joint planning, limit 5, midpoint", [P[1, s] for s in range(3)]),
            ("joint-on-time-fast-mid", new)]
    for name, X in rows:
        g = [(X[s][m].mean(1), P[0, s][m].mean(1)) for s, m in enumerate(masks)]
        d = scoring.bootstrap_diff(g, n_boot=5000)
        md.append(f"| {name} | {100 * np.mean([a.mean() for a, _ in g]):.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, "
                  f"{100 * d[2]:+.1f}] |")
    open(os.path.join(e86.OUT, "SUMMARY_on_time_mid_dice.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
