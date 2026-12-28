"""
Experiment 93: M-hard tasks that can be routed one droplet at a time (the others parked at their starts or goals,
one free electrode between droplets), and the residual failures of joint planning. A task with such an order is
certainly solvable; one without may still be solvable by parking a droplet elsewhere.

    python experiments/exp93_serial_routable.py
"""
import itertools
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench.multi import _parked                               # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp86_m_hard_dice as e86                                   # noqa: E402
import exp87_m_hard_routable as e87                               # noqa: E402


def serial_order(chip, S, G):
    for order in itertools.permutations(range(len(S))):
        good = True
        for n, j in enumerate(order):
            c2 = _parked(chip, [G[o] for o in order[:n]] + [S[o] for o in order[n + 1:]])
            if not (c2.valid(S[j]) and c2.valid(G[j]) and plan(c2, S[j], G[j], "time", True)):
                good = False
                break
        if good:
            return order
    return None


def main():
    tr = TRACKS["M-hard"]
    md = ["# Experiment 93: M-hard tasks routable one droplet at a time (headline settings)", "",
          "| setting | routable | serially routable | joint planning delivers (of serially routable) |", "|---|---|---|---|"]
    z = np.load(os.path.join(ROOT, "results", "benchmark", "M-hard", "joint-hv-reshaping.npz"))
    tot = np.zeros(4, int)
    for a, li in e86.SETS:
        k = tr.droplets[a]
        m = e87.routable(tr, k, li)
        ser = np.array([bool(m[i]) and serial_order(*make_multi(tr, k, li, i)[:3]) is not None for i in range(tr.n)])
        dl = z["delivered"][a, li] > 0
        row = (m.sum(), ser.sum(), (dl & ser).sum(), (dl & m & ~ser).sum())
        tot += row
        md.append(f"| {k} droplets, {100 * tr.levels[li]:.0f} % | {row[0]} | {row[1]} | {row[2]} |")
        print(md[-1], flush=True)
    md += ["", f"Total: {tot[0]} routable, {tot[1]} serially routable, joint planning delivers {tot[2]} of these and "
               f"{tot[3]} of the {tot[0] - tot[1]} routable tasks with no serial order."]
    open(os.path.join(e86.OUT, "SUMMARY_serial.md"), "w").write("\n".join(md) + "\n")
    print(md[-1])


if __name__ == "__main__":
    main()
