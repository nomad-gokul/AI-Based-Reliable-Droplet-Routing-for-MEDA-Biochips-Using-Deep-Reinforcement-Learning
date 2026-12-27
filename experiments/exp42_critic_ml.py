"""
Experiment 42: the learned plan critic (Experiment 20) on track ML, with paired confidence intervals.

Reads the stored Exp 20 test results (results/rl_multi/{k4_s30,k3_s40}/test_results.jsonl: for each of
the 600 frozen ML tasks, the share of 8 test dice on which every droplet is on time with a 1.5 T budget,
Exp 20's executor) and compares each critic seed, and the simulation picks, with the joint plan of
Experiment 13 on the same tasks and dice: per setting and pooled with equal weight per setting, with a
95 % paired bootstrap over tasks (stratified by setting). This puts the critic on the leaderboard in the
benchmark's statistics; it is scored at 1.5 T as in Exp 20, not at the v1.0 multi-droplet 2 T.

    python experiments/exp42_critic_ml.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring  # noqa: E402

OUT = os.path.join(ROOT, "results", "critic_ml")
REF = "Joint plan (Exp 13)"
NAMES = ["Learned plan critic, seed 0", "Learned plan critic, seed 1", "Learned plan critic, seed 2",
         "Simulation pick (10 runs per plan)", "Simulation pick (40 runs per plan)", "Best plan for these dice (bound)"]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for folder in ("k4_s30", "k3_s40"):
        with open(os.path.join(ROOT, "results", "rl_multi", folder, "test_results.jsonl")) as f:
            for line in f:
                r = json.loads(line)
                r["setting"] = f"{folder}_b{r['blockage']:.2f}"
                rows.append(r)
    settings = sorted({r["setting"] for r in rows})
    md = ["# Experiment 42: learned plan critic on track ML (600 tasks x 8 dice, deadline 1.5 T, Exp 20 executor)", "",
          "| router | " + " | ".join(settings) + " | pooled | vs joint plan (pts, 95 % CI) |",
          "|---|" + "---|" * (len(settings) + 2)]
    for n in [REF] + NAMES:
        groups, per = [], []
        for s in settings:
            a = np.array([r[n] for r in rows if r["setting"] == s])
            b = np.array([r[REF] for r in rows if r["setting"] == s])
            groups.append((a, b))
            per.append(a.mean())
        d = scoring.bootstrap_diff(groups, n_boot=10_000) if n != REF else (0.0, 0.0, 0.0)
        md.append(f"| {n} | " + " | ".join(f"{100 * x:.1f}" for x in per) +
                  f" | {100 * np.mean(per):.1f} | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    ms = {k: np.mean([r[k] for r in rows if k in r]) for k in ("sim10_ms", "sim40_ms", "critic_ms")}
    md += ["", "Decision time per task (Exp 20 log): " + ", ".join(f"{k} {v:.1f} ms" for k, v in ms.items())]
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
