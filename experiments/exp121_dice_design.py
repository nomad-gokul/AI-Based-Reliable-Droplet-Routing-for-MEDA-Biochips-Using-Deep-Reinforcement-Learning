"""
Experiment 121: how many dice should a benchmark task get? From the stored 5-dice results, the paired difference
d = A - B (on time, per task and die) split into task variance and die variance within each headline setting:
    var(mean over n tasks x D dice) = (s_task^2 + s_die^2 / D) / n
and the 95 % CI half-width of the headline difference (settings weighted equally) for D = 1, 3, 5, 10 dice, against
spending the same runs on D times as many tasks with one die.

    python experiments/exp121_dice_design.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

OUT = os.path.join(ROOT, "results", "dice")
FIVE = ["astar", "keszocze2017", "health-astar", "shiro2022", "elfar2023", "hv-reshaping", "deadline-dp"]
M_NEW = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "liang2021", "liang2021-health"]
M_HARD = ["seq-health-astar", "seq-hv-reshaping", "joint-fixed-shape", "joint-hv-reshaping", "joint-on-time"]
CASES = [("V-soft: ours - health-aware A*", "five_dice_board/V-soft.npy", FIVE, "hv-reshaping", "health-astar"),
         ("V-hard: ours - health-aware A*", "five_dice_board/V-hard.npy", FIVE, "hv-reshaping", "health-astar"),
         ("M: sequential reshaping - sequential health-aware A*", "m_five_dice/new_routers.npy", M_NEW,
          "seq-hv-reshaping", "seq-health-astar"),
         ("M-hard: joint-on-time - joint planning", "m_hard/dice.npy", M_HARD, "joint-on-time", "joint-hv-reshaping")]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 121: task and die variance of paired differences (stored 5-dice results)", "",
          "| comparison | gain (pts) | share of variance from dice | 95 % CI half-width (pts), D = 1 / 3 / 5 / 10 dice | "
          "same runs as D x tasks, D = 3 / 5 |", "|---|---|---|---|---|"]
    for name, f, routers, a, b in CASES:
        P = np.load(os.path.join(ROOT, "results", f))
        A, B = P[routers.index(a)], P[routers.index(b)]          # settings x tasks x dice
        D0 = A.shape[-1]
        st, sd, n, gains = [], [], [], []
        for s in range(A.shape[0]):
            d = A[s].astype(float) - B[s].astype(float)
            w = d.var(1, ddof=1).mean()                           # die variance within a task
            t = max(d.mean(1).var(ddof=1) - w / D0, 0.0)          # task variance of the task mean
            st.append(t); sd.append(w); n.append(d.shape[0]); gains.append(d.mean())
        S = len(st)
        half = lambda D, scale=1: 1.96 * np.sqrt(sum((t + w / D) / (k * scale) for t, w, k in zip(st, sd, n))) / S
        share = np.mean(sd) / (np.mean(st) + np.mean(sd))
        md.append(f"| {name} | {100 * np.mean(gains):+.1f} | {100 * share:.0f} % | "
                  + " / ".join(f"{100 * half(D):.1f}" for D in (1, 3, 5, 10)) + " | "
                  + " / ".join(f"{100 * half(1, D):.1f}" for D in (3, 5)) + " |")
    open(os.path.join(OUT, "SUMMARY_design.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
