"""
Experiment 47: which run deadline makes the bioassay track discriminate between routers?

At the v1.0 deadline (1.5 x the ideal time of a run) every router meets few runs once the chip has
worn (Exp 34: 3-9 % of PCR runs), so track A sits in the stress tier. As Experiment 24 did for the
multi-droplet track, the assays are run again with 2x and 3x deadlines (tracks A-*-2x, A-*-3x; each run
is cut at its own deadline, the chip keeps wearing) and scored per chip: share of runs on time, runs
before the first late run, paired bootstrap over the 5 chips against health-aware A*.

    python experiments/exp47_assay_deadline.py
"""
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import seq_scoring                                # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "assay_deadline")
e34.NAMES["hv-reshaping-mid"] = "ours + bin-midpoint estimate"
ROUTERS = ["astar", "health-astar", "shiro2022", "hv-reshaping", "hv-reshaping-mid", "elfar2023"]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 47: bioassay run deadline", "",
          "| assay | router | on time 1.5x | 2x | 3x | first failure 1.5x | 2x | 3x | lead over health-aware A* at 1.5x / 2x / 3x (pts) |",
          "|---|---|---|---|---|---|---|---|---|"]
    for assay in ("A-pcr", "A-invitro", "A-protein"):
        res = {}
        for track in (assay, f"{assay}-2x", f"{assay}-3x"):
            rows = e34.assay_long(track, routers=ROUTERS)
            p = os.path.join(OUT, f"{track}_jobs.csv")
            with open(p, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"])
                w.writerows(rows)
            _, _, pooled = seq_scoring.score(seq_scoring.load(p), "Health-aware A*", n_boot=5000)
            res[track] = {r["router"]: r for r in pooled}
        for r in ROUTERS:
            n = e34.NAMES[r]
            P = [res[t][n] for t in (assay, f"{assay}-2x", f"{assay}-3x")]
            lead = " / ".join(f"{100 * x['on_time_vs_ref'][0]:+.1f} [{100 * x['on_time_vs_ref'][1]:+.1f}, {100 * x['on_time_vs_ref'][2]:+.1f}]"
                              for x in P)
            md.append(f"| {assay} | {n} | " + " | ".join(f"{100 * x['on_time']:.1f} %" for x in P) + " | " +
                      " | ".join(f"{x['first_fail']:.1f}" for x in P) + f" | {lead} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
