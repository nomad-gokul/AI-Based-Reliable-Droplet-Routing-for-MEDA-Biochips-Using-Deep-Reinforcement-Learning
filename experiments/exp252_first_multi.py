"""
Experiment 252: is joint planning first on every multi-droplet track? A sweep over every frozen multi-droplet track
with results for joint planning (joint-hv-reshaping) and sequential reshaping: mean on time within 2 x the least
time over all settings (the rule of Exps 180-222), the best sequential router run there (sequential reshaping, Shiro
2022 or health-aware A*, sequential), and joint minus it with a 95 % paired bootstrap CI over tasks.

    python experiments/exp252_first_multi.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
from medabench.tracks import TRACKS                               # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "benchmark_scoring")
SEQ = ["seq-hv-reshaping", "seq-shiro2022", "seq-health-astar"]
JOINT = "joint-hv-reshaping"


def main():
    md = ["# Experiment 252: joint planning against the best sequential router on every multi-droplet track (2 x deadline)", "",
          "| track | joint | best sequential | lead (95 % CI) |", "|---|---|---|---|"]
    n = first = clear = 0
    for name, tr in sorted(TRACKS.items()):
        f = lambda r: os.path.join(RES, name, f"{r}.npz")
        if tr.kind != "multi" or not (os.path.exists(f(JOINT)) and os.path.exists(f("seq-hv-reshaping"))):
            continue
        rows = e34.multi_long(name, routers=[JOINT] + [r for r in SEQ if os.path.exists(f(r))])
        p = os.path.join("/tmp", f"{name}_multi_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = sorted(data)
        J = e34.NAMES[JOINT]
        H = {k: sum(scoring.on_time(data[s][k], 2.0).mean() for s in S) / len(S) for k in data[S[0]]}
        nb = max((k for k in H if k != J), key=H.get)
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][J], 2.0), scoring.on_time(data[s][nb], 2.0)) for s in S], n_boot=2000)
        n += 1
        first += H[J] >= H[nb]
        clear += d[1] > 0
        md.append(f"| {name} | {100 * H[J]:.1f} % | {nb} {100 * H[nb]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
        print(name, flush=True)
    md += ["", f"Tracks: {n}; joint planning first on {first}; lead clear of zero on {clear}."]
    open(os.path.join(OUT, "SUMMARY_first_multi.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
