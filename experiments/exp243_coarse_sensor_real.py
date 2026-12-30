"""
Experiment 243: does the realistic boards' lead survive a 1-bit health sensor? V-soft-elfar-real-b1 and
V-hard-elfar-real-b1 are the realistic boards (Exp 220) with a 1-bit sensor (frozen). The five planners and ours with
the bin-midpoint fix (hv-reshaping-mid, Exp 49); tiers from each board's five planners; headline on time and the lead
of ours (plain and with the fix) over the best of the other four, 95 % paired bootstrap CI over tasks; the 3-bit
boards (Exp 220) for comparison.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-real-b1
           (R = astar, health-astar, keszocze2017, shiro2022, hv-reshaping, hv-reshaping-mid)
    python experiments/exp243_coarse_sensor_real.py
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
e34.NAMES.setdefault("hv-reshaping-mid", "ours, bin midpoint")
OURS, MID = e34.NAMES["hv-reshaping"], e34.NAMES["hv-reshaping-mid"]


def main():
    md = ["# Experiment 243: the realistic boards with a 1-bit health sensor (headline on time)", "",
          "| board | sensor | ours | ours, bin midpoint | best other | ours minus best other | midpoint minus best other |",
          "|---|---|---|---|---|---|---|"]
    for b in ("V-soft-elfar-real", "V-hard-elfar-real"):
        for tr, lab in ((b, "3 bits"), (f"{b}-b1", "1 bit")):
            routers = FIVE + (["hv-reshaping-mid"] if tr.endswith("-b1") else [])
            rows, _ = e34.single_long(tr, routers=routers)
            p = os.path.join(OUT, f"{tr}_b1_long.csv" if tr.endswith("-b1") else f"{tr}_long.csv")
            if tr.endswith("-b1"):
                e34.write_long(p, rows)
            data = scoring.load(p)
            five = {s: {n: v for n, v in data[s].items() if n != MID} for s in data}
            tiers = scoring.tiers_from_results(five, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            oth = max((n for n in H if n not in (OURS, MID)), key=H.get)
            cells = []
            for n in (OURS, MID):
                if n not in H:
                    cells.append("-")
                    continue
                d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 1.5), scoring.on_time(data[s][oth], 1.5)) for s in S],
                                           n_boot=5000)
                cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
            md.append(f"| {b} | {lab} | {100 * H[OURS]:.1f} % | " + (f"{100 * H[MID]:.1f} %" if MID in H else "-") +
                      f" | {oth} {100 * H[oth]:.1f} % | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_b1.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
