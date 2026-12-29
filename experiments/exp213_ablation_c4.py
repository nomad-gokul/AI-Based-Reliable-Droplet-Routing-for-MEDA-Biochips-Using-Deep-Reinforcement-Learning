"""
Experiment 213: the health x speed x shape ablation (Exp 35) with 4 x 4 fault clusters (Exp 212). The eight corners
on V-soft-c4, V-hard-c4, V-soft-elfar-c4 and V-hard-elfar-c4; tiers from each board's own five-planner
results (Exp 212); 2^3 factorial contrasts of the headline with paired bootstrap CIs over tasks.

    python -m medabench.score --router R --track V-<soft|hard>[-elfar]-c4   (R = abl-time, abl-health-time, abl-health-reshape)
    python experiments/exp213_ablation_c4.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "ablation")
GRID = {  # (health, speed, shape) -> router
    (0, 0, 0): "astar", (1, 0, 0): "health-astar", (0, 1, 0): "abl-time", (1, 1, 0): "abl-health-time",
    (0, 0, 1): "keszocze2017", (1, 0, 1): "abl-health-reshape", (0, 1, 1): "shiro2022", (1, 1, 1): "hv-reshaping"}
e34.NAMES.update({"abl-time": "time, fixed shape", "abl-health-time": "health + time, fixed shape",
                  "abl-health-reshape": "health + shape (no speed)"})
LABEL = {k: e34.NAMES[v] for k, v in GRID.items()}
EFFECTS = {"health": (1, 0, 0), "speed": (0, 1, 0), "shape": (0, 0, 1), "health x speed": (1, 1, 0),
           "health x shape": (1, 0, 1), "speed x shape": (0, 1, 1), "health x speed x shape": (1, 1, 1)}


def contrast(code, k):
    """Sign of corner k in the factorial contrast for effect `code` (main effect or interaction)."""
    s = 1
    for c, x in zip(code, k):
        if c:
            s *= 1 if x else -1
    return s


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 213: health x speed x shape ablation with 4 x 4 fault clusters (v1.0 rules)", ""]
    rng = np.random.default_rng(0)
    for track in ["V-soft-c4", "V-hard-c4", "V-soft-elfar-c4", "V-hard-elfar-c4"]:
        rows, _ = e34.single_long(track, routers=list(GRID.values()))
        p = os.path.join(OUT, f"{track}_abl_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        ref_data = scoring.load(os.path.join(ROOT, "results", "clusters", f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(ref_data, 1.5)            # labels from the five planners (Exp 212)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        ot = {k: np.stack([scoring.on_time(data[s][LABEL[k]], 1.5) for s in S]) for k in GRID}   # settings x tasks
        head = {k: float(ot[k].mean()) for k in GRID}
        md += [f"## {track} ({len(S)} medium + hard settings)", "", "| health | speed | shape | router | headline on-time |",
               "|---|---|---|---|---|"]
        for k in sorted(GRID, key=lambda k: -head[k]):
            md.append(f"| {'x' if k[0] else ''} | {'x' if k[1] else ''} | {'x' if k[2] else ''} | {LABEL[k]} | {100 * head[k]:.1f} % |")
        md += ["", "| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |", "|---|---|---|"]
        n = ot[(0, 0, 0)].shape[1]
        for name, code in EFFECTS.items():
            est = sum(contrast(code, k) * head[k] for k in GRID) / 4
            boots = []
            for _ in range(2000):
                idx = rng.integers(0, n, (len(S), n))                # resample tasks within each setting,
                boots.append(sum(contrast(code, k) * np.take_along_axis(ot[k], idx, 1).mean()  # same for all corners
                                 for k in GRID) / 4)
            lo, hi = np.percentile(boots, [2.5, 97.5])
            md.append(f"| {name} | {100 * est:+.1f} | [{100 * lo:+.1f}, {100 * hi:+.1f}] |")
        md.append("")
    open(os.path.join(OUT, "SUMMARY_c4.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
