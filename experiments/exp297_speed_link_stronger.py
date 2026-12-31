"""
Experiment 297: a stronger shape-speed link. V-*-elfar-real-s1 take 1 time step off every move and reshape (Exp 291's
move_overhead = -1), so a 3 x 4 droplet moves at 3:2 in place of 4:3 and a 2 x 6 droplet at 5:1 in place of 3:1.
Frozen; five planners. Every row scores the v1.0 board's headline settings (from V-*-elfar-real), at 1.5, 2 and
3 x the least time, so the three link strengths are compared on the same settings; the 0 and 6 rows (Exp 291) are
scored the same way. (Before the Exp 299 fix the executor ignored the changed rule.) Ours, and ours minus the next best, 95 % CI.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-real-s1   (R = the five planners)
    python experiments/exp297_speed_link_stronger.py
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
DL = (1.5, 2.0, 3.0)


def main():
    md = ["# Experiment 297: a stronger shape-speed link (v1.0 headline settings)", "",
          "Ours, and ours minus the next best at that deadline (95 % CI).", "",
          "| board | steps added per move | " + " | ".join(f"{f:g} x" for f in DL) + " |", "|---|---|" + "---|" * len(DL)]
    for b in ("soft", "hard"):
        base = scoring.load(os.path.join(OUT, f"V-{b}-elfar-real_long.csv"))
        tiers = scoring.tiers_from_results(base, 1.5)
        S = [s for s in sorted(base) if tiers[s] in scoring.HEADLINE_TIERS]
        for sfx, lab in (("-s1", "-1 (stronger)"), ("", "0 (v1.0)"), ("-o6", "+6 (weaker, Exp 291)")):
            p = os.path.join(OUT, f"V-{b}-elfar-real{sfx}_long.csv")
            if sfx == "-s1":
                rows, _ = e34.single_long(f"V-{b}-elfar-real-s1", routers=FIVE)
                e34.write_long(p, rows)
            data = scoring.load(p)
            cells = []
            for f in DL:
                H = {n: sum(scoring.on_time(data[s][n], f).mean() for s in S) / len(S) for n in data[S[0]]}
                nb = max((n for n in H if n != OURS), key=H.get)
                d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], f), scoring.on_time(data[s][nb], f))
                                            for s in S], n_boot=5000)
                cells.append(f"{100 * H[OURS]:.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] over {nb})")
            md.append(f"| V-{b}-elfar-real | {lab} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_speed_link_stronger.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
