"""
Experiment 258: are the realistic boards' results (Exp 220) tied to Elfar et al.'s move model? V-soft-real and
V-hard-real are the mean-health 30 x 60 boards (Exp 182) with Shiro et al.'s diagonal rule and 2 x 2 fault clusters,
the same options as V-*-elfar-real, frozen. Five planners; tiers from each board's own results; headline on time and
the lead of ours over the next best, 95 % paired CI; the Elfar-model realistic boards beside them.

    python -m medabench.score --router R --track V-<soft|hard>-real   (R = the five planners)
    python experiments/exp258_meanhealth_real.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
OURS = e34.NAMES["hv-reshaping"]


def main():
    md = ["# Experiment 258: the realistic options under the mean-health and the Elfar move model (headline on time)", "",
          "| board | move model | ours | next best | lead (95 % CI) |", "|---|---|---|---|---|"]
    for b in ("soft", "hard"):
        for tr, lab, p in ((f"V-{b}-real", "mean health", os.path.join(OUT, f"V-{b}-real_long.csv")),
                           (f"V-{b}-elfar-real", "Elfar frontier", os.path.join(OUT, f"V-{b}-elfar-real_long.csv"))):
            if not tr.endswith("elfar-real"):
                rows, _ = e34.single_long(tr, routers=FIVE)
                e34.write_long(p, rows)
            data = scoring.load(p)
            tiers = scoring.tiers_from_results(data, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            nb = max((n for n in H if n != OURS), key=H.get)
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][nb], 1.5)) for s in S],
                                       n_boot=5000)
            md.append(f"| V-{b}-real | {lab} | {100 * H[OURS]:.1f} % | {nb} {100 * H[nb]:.1f} % | "
                      f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_meanhealth.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
