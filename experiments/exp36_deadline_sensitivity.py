"""
Experiment 36: does the ranking of the routers depend on the deadline?

Rescores the stored per-task results of Experiment 34 (results/published_v1/*_long.csv) with
deadline slacks s = 1.25, 1.5, 2, 3 (on time = delivered and t <= ceil(s T)). For each slack the
tiers are recomputed from the results at that slack (best reference router), and the headline is the
mean on-time success over the medium and hard settings. Also reports the mean over ALL settings
(no tiers), which does not depend on the tier rule. Output: results/deadline_sensitivity/.

    python experiments/exp36_deadline_sensitivity.py
"""
import csv
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring  # noqa: E402

PUB = os.path.join(ROOT, "results", "published_v1")
OUT = os.path.join(ROOT, "results", "deadline_sensitivity")
SLACKS = (1.25, 1.5, 2.0, 3.0)
TRACKS = {"V-soft": "Health-aware A*", "V-hard": "Health-aware A*", "V-soft-elfar": "Health-aware A*",
          "V-hard-elfar": "Health-aware A*", "M": "Joint planning (ours)"}


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, md = [], ["# Experiment 36: deadline sensitivity", ""]
    for track, ref in TRACKS.items():
        p = os.path.join(PUB, f"{track}_long.csv")
        if not os.path.exists(p):
            continue
        data = scoring.load(p)
        names = list(next(iter(data.values())))
        md += [f"## {track} (reference {ref})", "",
               "| Router | " + " | ".join(f"headline {s:g}x | all {s:g}x" for s in SLACKS) + " |",
               "|---|" + "---|---|" * len(SLACKS)]
        table = {n: [] for n in names}
        orders = []
        for s in SLACKS:
            _, tiers, per, board = scoring.score(data, ref, s, n_boot=2000)
            B = {r["router"]: r for r in board}
            allm = {n: float(np.mean([scoring.on_time(data[st][n], s).mean() for st in data])) for n in names}
            for n in names:
                h = B[n]["headline_on_time"]
                v = B[n]["headline_on_time_vs_ref"]
                table[n] += [h, allm[n]]
                rows.append(dict(track=track, slack=s, router=n, headline=h, headline_vs_ref=v[0] if v else None,
                                 ci_lo=v[1] if v else None, ci_hi=v[2] if v else None, all_settings=allm[n],
                                 n_headline_settings=sum(t in ("medium", "hard") for t in tiers.values())))
            orders.append([n for n in sorted(names, key=lambda n: -allm[n])])
        for n in sorted(names, key=lambda n: -table[n][3]):
            md.append(f"| {n} | " + " | ".join("-" if x is None else f"{100 * x:.1f}" for x in table[n]) + " |")
        same = all(o == orders[0] for o in orders)
        md += ["", f"Order by all-settings on-time is the same at every slack: {same}. Orders: " +
               "; ".join(f"{s:g}x: " + " > ".join(o[:3]) for s, o in zip(SLACKS, orders)), ""]
    with open(os.path.join(OUT, "sensitivity.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
