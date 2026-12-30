"""
Experiment 291: how strong must the link between shape and speed be? Shiro et al.'s speed model (a move takes the
droplet's width or height in time steps) is not measured on a chip (docs/research/realism.md, 4); with no link at all
(unit speed) reshaping gains nothing (V-soft-unit). V-*-elfar-real-o2 and -o6 add 2 and 6 time steps to every move and
reshape, so a 3 x 4 droplet's horizontal and vertical speeds differ by 6:5 and 10:9 in place of 4:3. Frozen; five
planners; tiers from each board's own results; headline on time and the lead of ours over the next best, 95 % CI.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-real-o<2|6>   (R = the five planners)
    python experiments/exp291_speed_link_real.py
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
    md = ["# Experiment 291: the realistic boards with a weaker shape-speed link (headline on time)", "",
          "| board | extra steps per move | ours | next best | lead (95 % CI) |", "|---|---|---|---|---|"]
    for b in ("soft", "hard"):
        for tr, lab, p in ((f"V-{b}-elfar-real", "0 (v1.0, Exp 220)", os.path.join(OUT, f"V-{b}-elfar-real_long.csv")),
                           (f"V-{b}-elfar-real-o2", "2", os.path.join(OUT, f"V-{b}-elfar-real-o2_long.csv")),
                           (f"V-{b}-elfar-real-o6", "6", os.path.join(OUT, f"V-{b}-elfar-real-o6_long.csv"))):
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
            md.append(f"| V-{b}-elfar-real | {lab} | {100 * H[OURS]:.1f} % | {nb} {100 * H[nb]:.1f} % | "
                      f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_speed_link.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
