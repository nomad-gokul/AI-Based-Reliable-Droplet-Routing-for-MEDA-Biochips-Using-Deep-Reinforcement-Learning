"""
Experiment 145: Exp 131's late-or-lost breakdown under Elfar's move model (V-soft-elfar and V-hard-elfar at 30 x 30
and 60 x 60 pooled, tasks some router delivers on time, binned by least time T): share on time, late, never
delivered, per router.

    python experiments/exp140_elfar_large.py   # first
    python experiments/exp145_late_or_lost_elfar.py
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp131_late_or_lost as e131                                # noqa: E402

OUT = os.path.join(ROOT, "results", "chip_size")


def main():
    md = ["# Experiment 145: late or not delivered, Elfar's move model (30 and 60 pooled)", ""]
    for base in ("V-soft-elfar", "V-hard-elfar"):
        X = e131.load(base) + e131.load(base + "-s60")
        routers = [k for k in X[0] if k != "T"]
        md += [f"## {base}", "", "| router | route length | on time | late | not delivered |", "|---|---|---|---|---|"]
        for r in routers:
            for lab, lo, hi in e131.BINS:
                S = [d for d in X if lo <= d["T"] < hi]
                lim = [math.ceil(1.5 * d["T"]) for d in S]
                on = np.mean([bool(d[r][0]) and d[r][1] <= l for d, l in zip(S, lim)])
                late = np.mean([bool(d[r][0]) and d[r][1] > l for d, l in zip(S, lim)])
                lost = np.mean([not d[r][0] for d in S])
                md.append(f"| {r} | {lab} ({len(S)} tasks) | {100 * on:.1f} % | {100 * late:.1f} % | {100 * lost:.1f} % |")
        md.append("")
    open(os.path.join(OUT, "SUMMARY_late_or_lost_elfar.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
