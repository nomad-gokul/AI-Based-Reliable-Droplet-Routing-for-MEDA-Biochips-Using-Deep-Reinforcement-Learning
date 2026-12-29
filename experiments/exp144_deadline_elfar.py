"""
Experiment 144: does Exp 132's limit (on walled chips at 2 x or looser deadlines Shiro 2022 is level) hold under
Elfar's move model? Exp 132's analysis on V-soft-elfar and V-hard-elfar at 30 x 30 and 60 x 60 (Exps 34, 140):
every task some router delivers on time at deadline s x T; lead of ours over the best other router, paired
bootstrap 95 % CI.

    python experiments/exp140_elfar_large.py   # first (writes the long CSVs)
    python experiments/exp144_deadline_elfar.py
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp132_deadline_size as e132                               # noqa: E402

OUT = os.path.join(ROOT, "results", "chip_size")


def main():
    md = ["# Experiment 144: lead by deadline under Elfar's move model", "",
          "| track | " + " | ".join(f"s = {s}" for s in e132.S) + " |", "|---|" + "---|" * len(e132.S)]
    for tr in ("V-soft-elfar", "V-soft-elfar-s60", "V-hard-elfar", "V-hard-elfar-s60"):
        X = e132.load(tr)
        routers = [k for k in X[0] if k != "T"]
        cells = []
        for s in e132.S:
            on = {r: [] for r in routers}
            for d in X:
                lim = math.ceil(s * d["T"])
                f = {r: int(d[r] is not None and d[r] <= lim) for r in routers}
                if any(f.values()):
                    for r in routers:
                        on[r].append(f[r])
            other = max((r for r in routers if r != e132.OURS), key=lambda r: np.mean(on[r]))
            x = np.array(on[e132.OURS], float) - np.array(on[other], float)
            g = np.random.default_rng(0)
            b = x[g.integers(0, len(x), (5000, len(x)))].mean(1)
            cells.append(f"{100 * x.mean():+.1f} [{100 * np.percentile(b, 2.5):+.1f}, {100 * np.percentile(b, 97.5):+.1f}] "
                         f"vs {other.split(' (')[0]}")
        md.append(f"| {tr} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_deadline_elfar.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
