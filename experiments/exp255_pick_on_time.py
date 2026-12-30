"""
Experiment 255: can a cheap deadline-aware choice close the last points between ours and the on-time optimum?
hv-pick-on-time plans under five step costs (ours' expected time, two risk-averse versions d / p^1.5 and d / p^2,
least time, expected attempts with ties by time) and keeps the route with the highest on-time probability for the
deadline on its own model. Headline on time (tiers from the five planners), against ours and, where it was run, the
deadline-aware DP (the optimum for a fixed chip); share of ours' gap to the optimum that the choice closes.

    python -m medabench.score --router hv-pick-on-time --track T
    python experiments/exp255_pick_on_time.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "deadline_optimum")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
e34.NAMES.setdefault("hv-pick-on-time", "ours, route chosen for the deadline")
e34.NAMES.setdefault("deadline-dp", "Deadline-aware DP (optimum)")
OURS, PICK, OPT = e34.NAMES["hv-reshaping"], e34.NAMES["hv-pick-on-time"], e34.NAMES["deadline-dp"]
TRACKS = ["V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "V-soft-elfar-real", "V-hard-elfar-real",
          "V-soft-elfar-real-alt1", "V-hard-elfar-real-alt1"]


def main():
    md = ["# Experiment 255: ours with the route chosen for the deadline, against ours and the on-time optimum", "",
          "| board | ours | chosen for the deadline | optimum | choice minus ours (95 % CI) | share of the gap closed |",
          "|---|---|---|---|---|---|"]
    for tr in TRACKS:
        if not os.path.exists(os.path.join(RES, tr, "hv-pick-on-time.npz")):
            continue
        extra = ["hv-pick-on-time"] + (["deadline-dp"] if os.path.exists(os.path.join(RES, tr, "deadline-dp.npz")) else [])
        rows, _ = e34.single_long(tr, routers=FIVE + extra)
        p = os.path.join(OUT, f"{tr}_pick_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        five = {s: {n: v for n, v in data[s].items() if n not in (PICK, OPT)} for s in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][PICK], 1.5), scoring.on_time(data[s][OURS], 1.5)) for s in S],
                                   n_boot=5000)
        opt = f"{100 * H[OPT]:.1f} %" if OPT in H else "-"
        share = f"{100 * (H[PICK] - H[OURS]) / (H[OPT] - H[OURS]):.0f} %" if OPT in H and H[OPT] > H[OURS] else "-"
        md.append(f"| {tr} | {100 * H[OURS]:.1f} % | {100 * H[PICK]:.1f} % | {opt} | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {share} |")
    open(os.path.join(OUT, "SUMMARY_pick_on_time.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
