"""
Experiment 133: does joint planning's lead depend on the deadline? Multi-droplet tracks M (2-3 droplets), M-k4,
M-hard (walls) and M-hard-r2 (dense walls, routable only). A task is on time when every droplet is delivered, none
merged, and the makespan t <= ceil(s T) (T = least makespan, health ignored); s = 1.5, 2 (v1.0), 3 and 5.
Tasks: those some stored router finishes on time at that s. Lead of joint planning (ours) and of
joint-on-time-fast over the best sequential router; paired bootstrap 95 % CI.

    python experiments/exp133_multi_deadline.py   (uses the stored results in results/benchmark/<track>/)
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp34_published_routers as e34                             # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "m_hard")
TRACKS = ["multi-droplet", "M-k4", "M-hard", "M-hard-r2"]
S = (1.5, 2.0, 3.0, 5.0)
SEQ = ["seq-hv-reshaping", "seq-shiro2022", "seq-health-astar"]
JOINT = ["joint-hv-reshaping", "joint-on-time-fast"]


def boot(x):
    g = np.random.default_rng(0)
    b = x[g.integers(0, len(x), (5000, len(x)))].mean(1)
    return f"{100 * x.mean():+.1f} [{100 * np.percentile(b, 2.5):+.1f}, {100 * np.percentile(b, 97.5):+.1f}]"


def main():
    md = ["# Experiment 133: joint planning's lead against the deadline", "",
          "| track | router | " + " | ".join(f"s = {s}" for s in S) + " |", "|---|---|" + "---|" * len(S)]
    for tr in TRACKS:
        T = e34.least_times_multi(tr).astype(float)
        R = {}
        for r in SEQ + JOINT:
            f = os.path.join(RES, tr, f"{r}.npz")
            if os.path.exists(f):
                d = np.load(f)
                R[r] = (d["delivered"].astype(bool) & ~d["merged"].astype(bool), d["time"].astype(float))
        rows = {r: [] for r in JOINT}
        for s in S:
            lim = np.ceil(s * T)
            on = {r: (ok & (t <= lim)).ravel().astype(float) for r, (ok, t) in R.items()}
            keep = np.any(np.stack(list(on.values())), axis=0)
            seq = max((r for r in SEQ if r in on), key=lambda r: on[r][keep].mean())
            for r in JOINT:
                rows[r].append(boot(on[r][keep] - on[seq][keep]) + f" vs {seq}")
        for r in JOINT:
            md.append(f"| {tr} | {r} | " + " | ".join(rows[r]) + " |")
    open(os.path.join(OUT, "SUMMARY_multi_deadline.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
