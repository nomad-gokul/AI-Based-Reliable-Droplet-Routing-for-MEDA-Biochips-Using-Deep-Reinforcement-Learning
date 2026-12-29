"""
Experiment 166: how many reshapes does ours make? On the tasks every one of the five planners delivers (so the task
sets match), mean reshapes per task and mean time per task, V-soft, V-hard, their Elfar-model boards and V-hard at
90 x 90.

    python experiments/exp166_reshape_count.py   (stored results)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "chip_size")
R = ["hv-reshaping", "shiro2022", "keszocze2017", "health-astar", "astar"]


def main():
    md = ["# Experiment 166: reshapes and time per task on the tasks every planner delivers", "",
          "| track | tasks | " + " | ".join(f"{r}: reshapes / time" for r in R) + " |", "|---|---|" + "---|" * len(R)]
    for t in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "V-hard-s90"):
        D = {r: np.load(os.path.join(RES, t, r + ".npz")) for r in R}
        ok = np.all([D[r]["delivered"].astype(bool) for r in R], axis=0)
        md.append(f"| {t} | {ok.sum()} | " + " | ".join(f"{D[r]['reshapes'][ok].mean():.2f} / {D[r]['time'][ok].mean():.0f}" for r in R) + " |")
    open(os.path.join(OUT, "SUMMARY_reshapes.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
