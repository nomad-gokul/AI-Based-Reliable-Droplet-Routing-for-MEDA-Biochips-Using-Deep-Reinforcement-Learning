"""
Experiment 182: the fabricated chip's shape. Every track so far is square; the fabricated MEDA biochip is 60 x 30
microelectrodes (Liang et al., TCAD 2020, Fig. 1; their simulations use 30 x 60). V-soft, V-hard and the two Elfar
boards on a 30 x 60 chip, the five planners, v1.0 scoring with each set's own tiers, against the frozen 30 x 30.

    python -m medabench.score --router R --track V-<soft|hard>[-elfar]-30x60
        (R = hv-reshaping, health-astar, shiro2022, astar, keszocze2017)
    python experiments/exp182_chip_30x60.py
"""
import itertools
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "chip_size")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]


def kendall(a, b):
    pos = {n: i for i, n in enumerate(b)}
    c = d = 0
    for x, y in itertools.combinations(a, 2):
        s = pos[x] < pos[y]
        c += s
        d += not s
    return (c - d) / (c + d)


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 182: the fabricated chip's shape, 30 x 60 against 30 x 30", ""]
    for base in ["V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"]:
        sets = [base, f"{base}-30x60"]
        heads, orders, leads = {}, [], []
        for track in sets:
            rows, _ = e34.single_long(track, routers=ROUTERS)
            p = os.path.join(OUT, f"{track}_rc_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            _, tiers, _, board = scoring.score(data, "Health-aware A*", 1.5, n_boot=5000)
            B = {r["router"]: r["headline_on_time"] for r in board}
            for n, v in B.items():
                heads.setdefault(n, []).append(v)
            order = sorted(B, key=lambda n: -B[n])
            orders.append(order)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            hv = e34.NAMES["hv-reshaping"]
            second = order[1] if order[0] == hv else order[0]
            leads.append((second, scoring.bootstrap_diff(
                [(scoring.on_time(data[s][hv], 1.5), scoring.on_time(data[s][second], 1.5)) for s in S], n_boot=5000)))
        md += [f"## {base}", "", "| router | 30 x 30 (frozen) | 30 x 60 |", "|---|---|---|"]
        for n in orders[0]:
            md.append(f"| {n} | " + " | ".join(f"{100 * v:.1f} %" for v in heads[n]) + " |")
        md += ["", "Kendall tau against the frozen board: " + f"{kendall(orders[0], orders[1]):.2f}",
               "Lead of our router over the next best: " + "; ".join(
                   f"{name}: {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] vs {sec}"
                   for name, (sec, v) in zip(["30 x 30", "30 x 60"], leads)), ""]
    open(os.path.join(OUT, "SUMMARY_30x60.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
