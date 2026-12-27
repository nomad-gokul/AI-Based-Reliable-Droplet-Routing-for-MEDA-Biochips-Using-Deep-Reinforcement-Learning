"""
Experiment 67: spreading actuations to keep a wearing chip alive (L-simple, L-elfar; 10 chips x 1,000 jobs).

`hv-wear-<lambda>` (medabench/routers.py) is our router with step cost x (1 + lambda x the router's own mean
actuation time under the footprint / 50), counted by the router itself on each chip. lambda 0.25, 1 and 4 against
our router (lambda 0) and health-aware A*; the relative variants (hv-wear-rel-) divide by the most-used
electrode's usage instead of 50, so the penalty stays at most lambda; per-chip bootstrap (seq_scoring).

    python experiments/exp67_usage_spreading.py
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import seq_scoring                                # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "usage_spreading")
ROUTERS = ["health-astar", "hv-reshaping", "hv-wear-0.25", "hv-wear-1", "hv-wear-4", "hv-wear-rel-0.25", "hv-wear-rel-1"]
for _l in ("0.25", "1", "4"):
    e34.NAMES[f"hv-wear-{_l}"] = f"ours + usage spreading, lambda {_l}"
    e34.NAMES[f"hv-wear-rel-{_l}"] = f"ours + relative usage spreading, lambda {_l}"


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 67: usage spreading on wearing chips", "",
          "| track | router | on time | jobs before the first late job | on-time lead over health-aware A* (pts, 95 % CI over chips) |",
          "|---|---|---|---|---|"]
    for track in ("L-simple", "L-elfar"):
        rows = e34.assay_long(track, routers=ROUTERS)
        p = os.path.join(OUT, f"{track}_jobs.csv")
        with open(p, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"])
            w.writerows(rows)
        _, _, pooled = seq_scoring.score(seq_scoring.load(p), "Health-aware A*", n_boot=2000)
        for r in pooled:
            v = r["on_time_vs_ref"]
            md.append(f"| {track} | {r['router']} | {100 * r['on_time']:.1f} % | {r['first_fail']:.0f} | "
                      f"{100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
