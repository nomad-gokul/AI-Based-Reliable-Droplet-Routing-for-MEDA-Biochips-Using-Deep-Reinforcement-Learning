"""
Experiment 253: does the realistic boards' lead (Exp 220) hold with a larger droplet? V-soft-elfar-real-v20 and
V-hard-elfar-real-v20 are the realistic boards with a 20-electrode droplet (4 x 5 and 5 x 4 under the 2:1 limit) in
place of 12 (3 x 4, 4 x 3), frozen. Five planners; tiers from each board's own results; headline on time and the lead
of ours over the next best, 95 % paired CI; the 12-electrode boards beside them.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-real-v20   (R = the five planners)
    python experiments/exp253_volume_real.py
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
    md = ["# Experiment 253: the realistic boards with a 20-electrode droplet (headline on time)", "",
          "| board | droplet | ours | next best | lead (95 % CI) |", "|---|---|---|---|---|"]
    for b in ("V-soft-elfar-real", "V-hard-elfar-real"):
        for tr, lab, p in ((b, "12 (3 x 4)", os.path.join(OUT, f"{b}_long.csv")),
                           (f"{b}-v20", "20 (4 x 5)", os.path.join(OUT, f"{b}-v20_long.csv"))):
            if tr.endswith("-v20"):
                rows, _ = e34.single_long(tr, routers=FIVE)
                e34.write_long(p, rows)
            data = scoring.load(p)
            tiers = scoring.tiers_from_results(data, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            nb = max((n for n in H if n != OURS), key=H.get)
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][nb], 1.5)) for s in S],
                                       n_boot=5000)
            md.append(f"| {b} | {lab} | {100 * H[OURS]:.1f} % | {nb} {100 * H[nb]:.1f} % | "
                      f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_v20.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
