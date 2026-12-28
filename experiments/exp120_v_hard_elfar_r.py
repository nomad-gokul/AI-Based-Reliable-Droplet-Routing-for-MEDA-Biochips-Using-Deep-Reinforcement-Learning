"""
Experiment 120: track V-hard-elfar-r: V-hard-elfar (frontier model, 3-bit sensor) with only routable tasks (a task whose goal cannot be reached with reshaping
is redrawn; routable V-hard tasks are kept unchanged). v1.0 single-droplet scoring (1.5 x deadline, tiers from the
best router, headline = medium + hard), against health-aware A* as on the v1.0 board.

    python -m medabench.score --router R --track V-hard-elfar-r   (R: hv-reshaping, deadline-dp, health-astar, astar,
                                                              shiro2022, keszocze2017, elfar2023)
    python experiments/exp120_v_hard_elfar_r.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

ROUTERS = ["hv-reshaping", "deadline-dp", "health-astar", "astar", "shiro2022", "keszocze2017", "elfar2023"]
e34.NAMES.setdefault("deadline-dp", "Deadline-aware DP (ours)")
OUT = os.path.join(ROOT, "results", "reachable")


def main():
    rows, bad = e34.single_long("V-hard-elfar-r", routers=ROUTERS)
    p = os.path.join(OUT, "V-hard-elfar-r_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    ref, tiers, per, board = scoring.score(data, "Health-aware A*", 1.5)
    md = [e34.fmt_board(ref, board, "Track V-hard-elfar-r", 1.5), "",
          "Tiers: " + ", ".join(f"{s} {t}" for s, t in sorted(tiers.items())) + f". Stored on-time flags that differ "
          f"from the v1.0 rule: {bad}."]
    open(os.path.join(OUT, "SUMMARY_V-hard-elfar-r.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
