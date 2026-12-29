"""
Experiment 131: on long routes, do the other routers fail by arriving late or by not arriving? V-soft and V-hard
at 30 x 30, 60 x 60 and 90 x 90 pooled (Exps 45, 127), tasks some router delivers on time, binned by least time T.
Per router and bin: share on time, share delivered late (after ceil(1.5 T)), share not delivered; and for late
deliveries the median ratio t / T.

    python experiments/exp131_late_or_lost.py   (after exps 45 and 127)
"""
import csv, math, os
import numpy as np

OUT = "results/chip_size"
BINS = [("T < 80", 0, 80), ("80-160", 80, 160), ("T >= 160", 160, 10 ** 9)]


def load(track):
    D = {}
    for r in csv.DictReader(open(os.path.join(OUT, f"{track}_long.csv"))):
        d = D.setdefault((r["setting"], int(r["task"])), {"T": int(r["T"])})
        d[r["router"]] = (int(r["ok"]), int(r["t"]) if r["t"] else None)
    keep = []
    for d in D.values():
        lim = math.ceil(1.5 * d["T"])
        if any(v[0] and v[1] <= lim for k, v in d.items() if k != "T"):
            keep.append(d)
    return keep


def main():
    md = ["# Experiment 131: late or not delivered (30, 60 and 90 pooled)", ""]
    for base in ("V-soft", "V-hard"):
        X = []
        for tr in (base, f"{base}-s60", f"{base}-s90"):
            X += load(tr)
        routers = [k for k in X[0] if k != "T"]
        md += [f"## {base}", "", "| router | route length | on time | late | not delivered | median t/T when late |",
               "|---|---|---|---|---|---|"]
        for r in routers:
            for lab, lo, hi in BINS:
                S = [d for d in X if lo <= d["T"] < hi]
                lim = [math.ceil(1.5 * d["T"]) for d in S]
                on = [d[r][0] and d[r][1] <= l for d, l in zip(S, lim)]
                late = [d[r][0] and d[r][1] > l for d, l in zip(S, lim)]
                lost = [not d[r][0] for d in S]
                ratio = [d[r][1] / d["T"] for d, l in zip(S, lim) if d[r][0] and d[r][1] > l]
                md.append(f"| {r} | {lab} | {100 * np.mean(on):.1f} % | {100 * np.mean(late):.1f} % | "
                          f"{100 * np.mean(lost):.1f} % | {np.median(ratio) if ratio else float('nan'):.2f} |")
        md.append("")
    open(os.path.join(OUT, "SUMMARY_late_or_lost.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
