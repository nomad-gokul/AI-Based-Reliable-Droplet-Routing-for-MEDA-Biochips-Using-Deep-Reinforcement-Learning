"""
Experiment 132: the lead by chip size under tighter and looser deadlines. V-soft and V-hard at 30 x 30, 60 x 60 and
90 x 90 (Exps 45, 127); on-time means t <= ceil(s T) for s = 1.25, 1.5 (v1.0), 2 and 3. Tasks: those some router
delivers on time at that s. Lead of ours over the best other router at that size and s, paired bootstrap 95 % CI.

    python experiments/exp132_deadline_size.py   (after exps 45 and 127)
"""
import csv, math, os
import numpy as np

OUT = "results/chip_size"
OURS = "Health- and velocity-aware reshaping (ours)"
S = (1.25, 1.5, 2.0, 3.0)


def load(track):
    D = {}
    for r in csv.DictReader(open(os.path.join(OUT, f"{track}_long.csv"))):
        d = D.setdefault((r["setting"], int(r["task"])), {"T": int(r["T"])})
        d[r["router"]] = int(r["t"]) if int(r["ok"]) else None
    return list(D.values())


def main():
    md = ["# Experiment 132: lead by chip size and deadline", "",
          "| track | " + " | ".join(f"s = {s}" for s in S) + " |", "|---|" + "---|" * len(S)]
    for base in ("V-soft", "V-hard"):
        for size, tr in (("30", base), ("60", f"{base}-s60"), ("90", f"{base}-s90")):
            X = load(tr)
            routers = [k for k in X[0] if k != "T"]
            cells = []
            for s in S:
                on = {r: [] for r in routers}
                for d in X:
                    lim = math.ceil(s * d["T"])
                    f = {r: int(d[r] is not None and d[r] <= lim) for r in routers}
                    if any(f.values()):
                        for r in routers:
                            on[r].append(f[r])
                other = max((r for r in routers if r != OURS), key=lambda r: np.mean(on[r]))
                x = np.array(on[OURS], float) - np.array(on[other], float)
                g = np.random.default_rng(0)
                b = x[g.integers(0, len(x), (5000, len(x)))].mean(1)
                cells.append(f"{100 * x.mean():+.1f} [{100 * np.percentile(b, 2.5):+.1f}, {100 * np.percentile(b, 97.5):+.1f}] vs {other.split(' (')[0]}")
            md.append(f"| {base} {size} x {size} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_deadline.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
