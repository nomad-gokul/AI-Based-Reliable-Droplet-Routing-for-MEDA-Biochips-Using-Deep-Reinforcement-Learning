"""
Experiment 288: a cheaper order search. joint-prioritised-st tries every droplet order for up to five droplets (120
for five) and k + 1 orders (rotations of the longest-first order and its reverse) above five; that search is where
the slowest plans come from (Exp 277). joint-prioritised-st-rot uses the k + 1 orders at every droplet count. Against
joint-prioritised-st on the realistic tracks with 2 to 6 droplets; mean on time at the 2 x deadline per droplet count,
rotations minus every order, 95 % paired CI.

    python -m medabench.score --router joint-prioritised-st-rot --track T
    python experiments/exp288_order_rotations.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
TRACKS = ["M-hard-r-real", "M-hard-r-real-k4", "M-hard-r-real-k56"]
R = ["joint-prioritised-st", "joint-prioritised-st-rot", "seq-hv-reshaping"]
e34.NAMES.update({"joint-prioritised-st": "prioritised in space and time", "joint-prioritised-st-rot": "rotations"})


def main():
    md = ["# Experiment 288: k + 1 droplet orders against every order (2 x deadline, mean over settings per droplet count)", "",
          "| track | droplets | every order | k + 1 orders | difference (95 % CI) | sequential reshaping |",
          "|---|---|---|---|---|---|"]
    for tr in TRACKS:
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_rot_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        a, b = e34.NAMES["joint-prioritised-st"], e34.NAMES["joint-prioritised-st-rot"]
        for k in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(k + "_"))
            H = {n: 100 * sum(scoring.on_time(data[x][n], 2.0).mean() for x in S) / len(S) for n in data[S[0]]}
            d = scoring.bootstrap_diff([(scoring.on_time(data[x][b], 2.0), scoring.on_time(data[x][a], 2.0)) for x in S], n_boot=5000)
            md.append(f"| {tr} | {k[1:]} | {H[a]:.1f} % | {H[b]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                      f"{H['Sequential reshaping (ours)']:.1f} % |")
            print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_order_rotations.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
