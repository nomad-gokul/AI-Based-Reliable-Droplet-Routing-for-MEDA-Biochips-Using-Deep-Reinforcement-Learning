"""
Experiment 129: does our router's lead grow with route length? All tasks of V-soft and V-hard at 30 x 30 (frozen),
60 x 60 and 90 x 90 (Exp 127), binned by the least possible time T (the deadline-free ideal, a proxy for route
length). Tasks that no router delivers on time (unroutable ones carry the placeholder T = 1) are left out, as the
v1.0 tiers leave them out of the headline. Per bin: on-time rate (t <= ceil(1.5 T)) of ours and of the best other router of that base track, and the
paired bootstrap difference (95 % CI).

    python experiments/exp45_chip_size.py   # writes results/chip_size/V-*_long.csv (30 x 30)
    python experiments/exp127_large_single.py
    python experiments/exp129_route_length.py
"""
import csv, math, os
import numpy as np

OUT = "results/chip_size"
OURS = "Health- and velocity-aware reshaping (ours)"
EDGES = [0, 40, 80, 120, 160, 240, 10 ** 9]


def load(track):
    D = {}
    for r in csv.DictReader(open(os.path.join(OUT, f"{track}_long.csv"))):
        key = (r["setting"], int(r["task"]))
        ok = int(r["ok"]) and int(r["t"]) <= math.ceil(1.5 * int(r["T"]))
        D.setdefault(key, {"T": int(r["T"])})[r["router"]] = int(ok)
    return D


def boot(x, n=5000, seed=0):
    x = np.asarray(x, float)
    g = np.random.default_rng(seed)
    m = x[g.integers(0, len(x), (n, len(x)))].mean(1)
    return x.mean(), np.percentile(m, 2.5), np.percentile(m, 97.5)


def main():
    md = ["# Experiment 129: lead against route length (least time T)", ""]
    for base, other in (("V-soft", "Health-aware A*"), ("V-hard", "Shiro 2022")):
        tasks = []
        for tr in (base, f"{base}-s60", f"{base}-s90"):
            tasks += [t for t in load(tr).values() if any(v for k, v in t.items() if k != "T")]
        md += [f"## {base} (30, 60 and 90 pooled; ours against {other})", "",
               "| least time T | tasks | ours | " + other + " | difference [95 % CI] |", "|---|---|---|---|---|"]
        for lo, hi in zip(EDGES, EDGES[1:]):
            S = [t for t in tasks if lo <= t["T"] < hi]
            if len(S) < 20:
                continue
            d = boot([t[OURS] - t[other] for t in S])
            md.append(f"| {lo}-{hi if hi < 10 ** 9 else ''} | {len(S)} | {100 * np.mean([t[OURS] for t in S]):.1f} % | "
                      f"{100 * np.mean([t[other] for t in S]):.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
        md.append("")
    open(os.path.join(OUT, "SUMMARY_route_length.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
