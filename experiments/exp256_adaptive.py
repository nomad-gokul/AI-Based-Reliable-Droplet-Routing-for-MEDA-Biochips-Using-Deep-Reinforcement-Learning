"""
Experiment 256: does re-choosing the route after each failure, for the time left, close the gap to the optimum?
hv-adaptive starts like Exp 255's chooser (five step costs; ours' expected-time route unless another is at least 1
point more likely to arrive on time) and makes the same choice again from the droplet's position, for the time left,
after every failed step. Headline on time (tiers from the five planners), against ours and the deadline-aware DP
(the optimum for a fixed chip); share of ours' gap to the optimum that it closes.

    python -m medabench.score --router hv-adaptive --track T
    python experiments/exp256_adaptive.py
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
e34.NAMES.setdefault("hv-adaptive", "ours, route re-chosen after failures")
e34.NAMES.setdefault("deadline-dp", "Deadline-aware DP (optimum)")
OURS, PICK, OPT = e34.NAMES["hv-reshaping"], e34.NAMES["hv-adaptive"], e34.NAMES["deadline-dp"]
TRACKS = ["V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "V-soft-elfar-real", "V-hard-elfar-real"]


def main():
    md = ["# Experiment 256: ours re-choosing its route after each failure, against ours and the on-time optimum", "",
          "| board | ours | chosen for the deadline | optimum | choice minus ours (95 % CI) | share of the gap closed |",
          "|---|---|---|---|---|---|"]
    for tr in TRACKS:
        if not os.path.exists(os.path.join(RES, tr, "hv-adaptive.npz")):
            continue
        extra = ["hv-adaptive"] + (["deadline-dp"] if os.path.exists(os.path.join(RES, tr, "deadline-dp.npz")) else [])
        rows, _ = e34.single_long(tr, routers=FIVE + extra)
        p = os.path.join(OUT, f"{tr}_adaptive_long.csv")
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
    open(os.path.join(OUT, "SUMMARY_adaptive.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
