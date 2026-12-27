"""
Experiment 48: at which blockage levels does the reshaping router gain?

Per blockage level, the on-time difference between our router and health-aware A* (and Shiro 2022), with
a 95 % paired bootstrap over the 300 tasks, on the four 2:1 V tracks (stored Exp 34 results), plus the
eventual-success difference. No new runs.

    python experiments/exp48_gain_by_level.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring  # noqa: E402

PUB = os.path.join(ROOT, "results", "published_v1")
OUT = os.path.join(ROOT, "results", "gain_by_level")
OURS, HA, SH = "Health- and velocity-aware reshaping (ours)", "Health-aware A*", "Shiro 2022"


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 48: our router's on-time lead per blockage level (pts, 95 % CI)", ""]
    for track in ["V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"]:
        data = scoring.load(os.path.join(PUB, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(data, 1.5)
        md += [f"## {track}", "", "| level | tier | ours on time | vs health-aware A* | vs Shiro 2022 | eventual vs health-aware A* |",
               "|---|---|---|---|---|---|"]
        for s in sorted(data, key=lambda x: float(x[1:])):
            o, h, sh = (scoring.on_time(data[s][n], 1.5) for n in (OURS, HA, SH))
            d1 = scoring.bootstrap_diff([(o, h)], n_boot=4000)
            d2 = scoring.bootstrap_diff([(o, sh)], n_boot=4000)
            e = scoring.bootstrap_diff([(scoring.eventual(data[s][OURS]), scoring.eventual(data[s][HA]))], n_boot=4000)
            f = lambda d: f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]"
            md.append(f"| {100 * float(s[1:]):.0f} % | {tiers[s]} | {100 * o.mean():.1f} % | {f(d1)} | {f(d2)} | {f(e)} |")
        md.append("")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
