"""
Experiment 147: a router that corrects a biased sensor itself (hv-calibrated: online offset estimate from move
outcomes, medabench/routers.py) against ours, on Exp 146's tracks.

Exp 146: a biased health sensor. V-soft-elfar and V-hard-elfar (Elfar's frontier move model, 3-bit sensor)
with every health reading shifted by +0.25 (over-reads: worn electrodes look healthier) or -0.25 (under-reads)
before clipping and rounding (tracks -bp25, -bm25; same tasks and executor). v1.0 scoring on the unbiased board's
headline settings (tiers of the unbiased track), lead of ours over each router.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-<bp25|bm25>
    python experiments/exp147_self_calibrating.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "stale_health")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping", "hv-calibrated"]
e34.NAMES["hv-calibrated"] = "Ours, self-calibrating sensor"
OURS = "Health- and velocity-aware reshaping (ours)"


def main():
    md = ["# Experiment 147: a self-calibrating sensor estimate (Elfar's move model, 3 bits)", "",
          "| track | sensor | ours | self-calibrating | health-aware A* | self-calibrating minus ours | self-calibrating minus health-aware A* |",
          "|---|---|---|---|---|---|---|"]
    for base in ("V-soft-elfar", "V-hard-elfar"):
        rows, _ = e34.single_long(base, routers=ROUTERS[:5])
        p = os.path.join(OUT, f"{base}_long.csv")
        e34.write_long(p, rows)
        tiers = scoring.tiers_from_results(scoring.load(p), 1.5)
        for sfx, lab in (("", "exact reading"), ("-bp25", "reads +0.25"), ("-bm25", "reads -0.25")):
            tr = base + sfx
            rows, _ = e34.single_long(tr, routers=ROUTERS)
            p = os.path.join(OUT, f"{tr}_cal_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            cells = []
            CAL = "Ours, self-calibrating sensor"
            for other in (OURS, "Health-aware A*"):
                d = scoring.bootstrap_diff([(scoring.on_time(data[s][CAL], 1.5), scoring.on_time(data[s][other], 1.5))
                                            for s in S], n_boot=5000)
                cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
            md.append(f"| {base} | {lab} | " + " | ".join(f"{100 * H[n]:.1f} %" for n in (OURS, CAL, "Health-aware A*"))
                      + " | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_calibrated.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
