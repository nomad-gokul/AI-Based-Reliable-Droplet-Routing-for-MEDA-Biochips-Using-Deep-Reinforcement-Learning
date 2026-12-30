"""
Experiment 295: does the deadline change the weak-link result (Exp 291)? The stored five-planner runs on
V-*-elfar-real, -o2 and -o6 rescored at deadlines of 1.25, 1.5 (v1.0) and 2 x the least time. Tiers stay those set
at 1.5 x, so every column scores the same settings. Ours minus the next best at that deadline, 95 % CI.

    python experiments/exp295_speed_link_deadlines.py     (reads results/realistic/V-*-elfar-real*_long.csv)
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
OURS = e34.NAMES["hv-reshaping"]
DL = (1.25, 1.5, 2.0)


def main():
    md = ["# Experiment 295: the weak shape-speed link at three deadlines (headline settings set at 1.5 x)", "",
          "Ours, and ours minus the next best at that deadline (95 % CI).", "",
          "| board | extra steps | " + " | ".join(f"{f:g} x" for f in DL) + " |", "|---|---|" + "---|" * len(DL)]
    for b in ("soft", "hard"):
        for sfx, lab in (("", "0"), ("-o2", "2"), ("-o6", "6")):
            data = scoring.load(os.path.join(OUT, f"V-{b}-elfar-real{sfx}_long.csv"))
            tiers = scoring.tiers_from_results(data, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            cells = []
            for f in DL:
                H = {n: sum(scoring.on_time(data[s][n], f).mean() for s in S) / len(S) for n in data[S[0]]}
                nb = max((n for n in H if n != OURS), key=H.get)
                d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], f), scoring.on_time(data[s][nb], f))
                                            for s in S], n_boot=5000)
                cells.append(f"{100 * H[OURS]:.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] over {nb})")
            md.append(f"| V-{b}-elfar-real | {lab} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_speed_link_deadlines.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
