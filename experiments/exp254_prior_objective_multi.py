"""
Experiment 254: the closest prior objective with several droplets. Joint planning with the cycle-count step cost 1 / p
(joint-health-only, Exp 84's ablation; the multi-droplet form of Exp 245's stand-in for Elfar et al.'s objective)
against joint planning with ours (cost duration / p), on M-hard-r-real and its fresh set M-hard-r-real-alt1; mean on
time within 2 x the least time over all settings, 95 % paired CI over tasks; the best sequential router beside them.

    python -m medabench.score --router joint-health-only --track M-hard-r-real|M-hard-r-real-alt1
    python experiments/exp254_prior_objective_multi.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
R = ["joint-hv-reshaping", "joint-health-only", "seq-hv-reshaping", "seq-shiro2022", "seq-health-astar"]
e34.NAMES.setdefault("joint-health-only", "joint planning, cycle cost (stand-in)")


def main():
    md = ["# Experiment 254: joint planning with the cycle-count objective (stand-in for Elfar et al.) on the realistic "
          "multi-droplet board (2 x deadline)", "", "| track | joint, ours | joint, cycle cost | best sequential | ours minus cycle cost (95 % CI) |",
          "|---|---|---|---|---|"]
    J, C = e34.NAMES["joint-hv-reshaping"], e34.NAMES["joint-health-only"]
    for tr in ("M-hard-r-real", "M-hard-r-real-alt1"):
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_cycle_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = sorted(data)
        H = {n: sum(scoring.on_time(data[s][n], 2.0).mean() for s in S) / len(S) for n in data[S[0]]}
        seq = max((n for n in H if n not in (J, C)), key=H.get)
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][J], 2.0), scoring.on_time(data[s][C], 2.0)) for s in S], n_boot=5000)
        md.append(f"| {tr} | {100 * H[J]:.1f} % | {100 * H[C]:.1f} % | {seq} {100 * H[seq]:.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_cycle_objective.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
