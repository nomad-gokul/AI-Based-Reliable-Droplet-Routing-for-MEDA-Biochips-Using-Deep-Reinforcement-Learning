"""
Experiment 111: where the wear goes over a chip's life. From the stored L-elfar and L-simple results (10 chips x
1,000 jobs): electrodes used, electrodes dead at the end (health < 0.1) and success, per router, with 95 % CIs over
chips for ours against each router.

    python experiments/exp111_where_wear_goes.py
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

OUT = os.path.join(ROOT, "results", "wear_rate")
ROUTERS = ["hv-reshaping", "health-astar", "shiro2022", "astar", "elfar2023"]


def main():
    md = ["# Experiment 111: where the wear goes (10 chips x 1,000 jobs)", "",
          "| track | router | success | electrodes used | dead at the end | dead, ours minus router (95 % CI) |",
          "|---|---|---|---|---|---|"]
    for t in ("L-elfar", "L-simple"):
        C = {r: json.load(open(os.path.join(ROOT, "results", "benchmark", t, r + ".json")))["chips"] for r in ROUTERS}
        dead = {r: np.array([c["dead_electrodes"] for c in C[r]], float) for r in ROUTERS}
        for r in ROUTERS:
            d = "" if r == "hv-reshaping" else "{:+.1f} [{:+.1f}, {:+.1f}]".format(*ss.bootstrap_chips([(dead["hv-reshaping"], dead[r])]))
            md.append(f"| {t} | {r} | {100 * np.mean([c['success'] for c in C[r]]):.1f} % | "
                      f"{np.mean([c['electrodes_used'] for c in C[r]]):.0f} | {dead[r].mean():.1f} | {d} |")
    open(os.path.join(OUT, "SUMMARY_where_wear_goes.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
