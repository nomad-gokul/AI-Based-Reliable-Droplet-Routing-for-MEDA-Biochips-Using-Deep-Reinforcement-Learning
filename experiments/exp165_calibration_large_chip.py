"""
Experiment 165: per-task self-calibration on a 60 x 60 chip, where a single task has more moves to learn from.
V-soft-elfar-s60 and V-hard-elfar-s60, sensor correct and reading 0.25 low (-bm25); v1.0 scoring on the unbiased
track's headline settings; hv-calibrated (offset estimate per task) against ours and health-aware A*.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-s60[-bm25]
    python experiments/exp165_calibration_large_chip.py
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
OURS, CAL = "Health- and velocity-aware reshaping (ours)", "Ours, self-calibrating sensor"


def main():
    md = ["# Experiment 165: per-task self-calibration on 60 x 60 chips", "",
          "| track | sensor | ours | self-calibrating | health-aware A* | calibrated minus ours | calibrated minus health-aware A* |",
          "|---|---|---|---|---|---|---|"]
    for base in ("V-soft-elfar-s60", "V-hard-elfar-s60"):
        tiers = scoring.tiers_from_results(scoring.load(os.path.join(ROOT, "results", "chip_size", f"{base}_long.csv")), 1.5)
        for sfx, lab in (("", "correct"), ("-bm25", "0.25 low")):
            tr = base + sfx
            rows, _ = e34.single_long(tr, routers=ROUTERS)
            p = os.path.join(OUT, f"{tr}_cal_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            cells = []
            for other in (OURS, "Health-aware A*"):
                d = scoring.bootstrap_diff([(scoring.on_time(data[s][CAL], 1.5), scoring.on_time(data[s][other], 1.5)) for s in S],
                                           n_boot=5000)
                cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
            md.append(f"| {base} | {lab} | " + " | ".join(f"{100 * H[n]:.1f} %" for n in (OURS, CAL, "Health-aware A*"))
                      + " | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_calibration_large.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
