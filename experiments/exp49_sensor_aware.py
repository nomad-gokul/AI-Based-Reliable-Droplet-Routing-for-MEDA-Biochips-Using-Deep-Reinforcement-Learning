"""
Experiment 49: a sensor-aware health estimate for coarse sensors.

Our router plans on the sensor's reading, which a b-bit sensor rounds DOWN to a multiple of 1 / 2^b.
hv-reshaping-mid plans instead on the middle of each reading's bin (reading + 1 / 2^(b+1); a reading of 1
stays 1). Compared with the plain router and health-aware A* on V-hard-elfar and L-elfar with 1, 2 and 3-bit
sensors (the tracks of Experiment 37). Does it remove the 1-bit reversal on the wearing chip?

    python experiments/exp49_sensor_aware.py
"""
import csv
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring, seq_scoring                       # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "sensor_aware")
ROUTERS = ["health-astar", "health-astar-mid", "hv-reshaping", "hv-reshaping-mid"]
e34.NAMES["hv-reshaping-mid"] = "ours + bin-midpoint estimate"
e34.NAMES["health-astar-mid"] = "health-aware A* + bin-midpoint estimate"
BITS = [("-b1", "1 bit"), ("-b2", "2 bits"), ("", "3 bits")]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 49: planning on the middle of the sensor bin", "",
          "## V-hard-elfar: headline on-time (Exp 34 tiers) and lead over health-aware A* (pts, 95 % CI)", "",
          "| router | " + " | ".join(b[1] for b in BITS) + " |", "|---|" + "---|" * len(BITS)]
    ref = scoring.load(os.path.join(e34.OUT, "V-hard-elfar_long.csv"))
    tiers = scoring.tiers_from_results(ref, 1.5)
    S = [s for s in sorted(ref) if tiers[s] in scoring.HEADLINE_TIERS]
    cells = {r: [] for r in ROUTERS}
    for sfx, _ in BITS:
        rows, _ = e34.single_long("V-hard-elfar" + sfx, routers=ROUTERS)
        p = os.path.join(OUT, f"V-hard-elfar{sfx}_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        h = [scoring.on_time(data[s][e34.NAMES["health-astar"]], 1.5) for s in S]
        for r in ROUTERS:
            a = [scoring.on_time(data[s][e34.NAMES[r]], 1.5) for s in S]
            d = scoring.bootstrap_diff(list(zip(a, h)), n_boot=5000)
            cells[r].append(f"{100 * np.mean([x.mean() for x in a]):.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}])")
    for r in ROUTERS:
        md.append(f"| {e34.NAMES[r]} | " + " | ".join(cells[r]) + " |")
    md += ["", "## L-elfar: on-time jobs (lead over health-aware A*, 95 % CI over 10 chips), jobs before the first late job", "",
           "| router | " + " | ".join(b[1] for b in BITS) + " |", "|---|" + "---|" * len(BITS)]
    cells = {}
    for sfx, _ in BITS:
        rows = e34.assay_long("L-elfar" + sfx, routers=ROUTERS)
        p = os.path.join(OUT, f"L-elfar{sfx}_jobs.csv")
        with open(p, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"])
            w.writerows(rows)
        _, _, pooled = seq_scoring.score(seq_scoring.load(p), "Health-aware A*", n_boot=5000)
        for x in pooled:
            v = x["on_time_vs_ref"]
            cells.setdefault(x["router"], []).append(
                f"{100 * x['on_time']:.1f} % ({100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]), {x['first_fail']:.0f}")
    for n, c in cells.items():
        md.append(f"| {n} | " + " | ".join(c) + " |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
