"""
Experiment 216: is the small-chip limit only about route length? On V-soft and V-hard at chip sides 20, 30, 45, 60 and
90 (Exp 143's tracks), the headline settings of each size (its own tiers), ours minus the reference router (health-
aware A* on V-soft, Shiro 2022 on V-hard) on time at the v1.0 deadline, grouped by the task's least time T. If the
lead within one T band is about the same at every size, the smaller lead on small chips comes from their shorter
routes. 95 % bootstrap CI over tasks within each band.

    python experiments/exp216_size_vs_length.py
"""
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
OURS = e34.NAMES["hv-reshaping"]
BANDS = [(0, 30), (30, 60), (60, 100), (100, 10_000)]
REF = {"V-soft": "Health-aware A*", "V-hard": "Shiro 2022"}


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 216: lead by chip size within bands of least time T (headline settings)", "",
          "| board | side | " + " | ".join(f"T {a + 1}-{b}" if b < 10_000 else f"T > {a}" for a, b in BANDS) + " | all |",
          "|---|---|" + "---|" * (len(BANDS) + 1)]
    for base in ("V-soft", "V-hard"):
        for side in (20, 30, 45, 60, 90):
            tr = base if side == 30 else f"{base}-s{side}"
            rows, _ = e34.single_long(tr, routers=ROUTERS)
            p = os.path.join(OUT, f"{tr}_size_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            tiers = scoring.tiers_from_results(data, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            d = []
            for s in S:
                a = scoring.on_time(data[s][OURS], 1.5).astype(float)
                b = scoring.on_time(data[s][REF[base]], 1.5).astype(float)
                d.append(a - b)
            cells = []
            Tall = np.concatenate([np.asarray(data[s][OURS]["T"], float) for s in S])
            dall = np.concatenate(d)
            for lo, hi in BANDS + [(0, 10_000)]:
                m = (Tall > lo) & (Tall <= hi)
                if m.sum() < 30:
                    cells.append(f"({m.sum()} tasks)")
                    continue
                x = dall[m]
                bs = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(2000)]
                cells.append(f"{100 * x.mean():+.1f} [{100 * np.percentile(bs, 2.5):+.1f}, {100 * np.percentile(bs, 97.5):+.1f}] "
                             f"(n={m.sum()})")
            md.append(f"| {base} | {side} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_size_vs_length.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
