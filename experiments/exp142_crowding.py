"""
Experiment 142: does joint planning's lead follow crowding? For every setting of the stored multi-droplet tracks
(M-2to1, M-k4, M-hard, M-hard-r, M-hard-r2 on 30 x 30 and M-hard-r-s60 on 60 x 60), the on-time rate at 2 x of joint
planning minus sequential reshaping, against crowding = droplet area / free electrodes (k x 12 / (N^2 x (1 - f)),
f = blocked or walled fraction). Spearman correlation and a least-squares slope with a bootstrap CI over settings.

    python experiments/exp142_crowding.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp34_published_routers as e34                             # noqa: E402
from medabench.tracks import TRACKS                               # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "m_hard")
SETS = ["M-2to1", "M-k4", "M-hard", "M-hard-r", "M-hard-r2", "M-hard-r-s60"]


def rank(x):
    return np.argsort(np.argsort(x)).astype(float)


def main():
    pts = []
    for tr in SETS:
        t = TRACKS[tr]
        T = e34.least_times_multi(tr).astype(float)
        on = {}
        for r in ("joint-hv-reshaping", "seq-hv-reshaping"):
            d = np.load(os.path.join(RES, tr, r + ".npz"))
            ok = d["delivered"].astype(bool) & ~d["merged"].astype(bool)
            on[r] = (ok & (d["time"] <= np.ceil(2.0 * T))).astype(float)
        for a, k in enumerate(t.droplets):
            for li, f in enumerate(t.levels):
                crowd = k * 12 / (t.size ** 2 * (1 - f))
                lead = on["joint-hv-reshaping"][a, li].mean() - on["seq-hv-reshaping"][a, li].mean()
                best = max(on["joint-hv-reshaping"][a, li].mean(), on["seq-hv-reshaping"][a, li].mean())
                pts.append((tr, k, f, crowd, lead, best))
    def stats(P):
        X, Y = np.array([p[3] for p in P]), np.array([p[4] for p in P])
        rho = np.corrcoef(rank(X), rank(Y))[0, 1]
        g = np.random.default_rng(0)
        bs = [np.corrcoef(rank(X[i]), rank(Y[i]))[0, 1] for i in (g.integers(0, len(X), len(X)) for _ in range(5000))
              if np.ptp(X[i]) > 0 and np.ptp(Y[i]) > 0]
        return rho, np.percentile(bs, 2.5), np.percentile(bs, 97.5)
    md = ["# Experiment 142: joint planning's lead against crowding", "",
          "| track | droplets | blocked / walled | crowding (droplet area / free electrodes) | joint minus sequential (pts) | better of the two on time |",
          "|---|---|---|---|---|---|"]
    for tr, k, f, c, l, b in sorted(pts, key=lambda p: p[3]):
        md.append(f"| {tr} | {k} | {100 * f:.0f} % | {100 * c:.2f} % | {100 * l:+.1f} | {100 * b:.0f} % |")
    live = [p for p in pts if p[5] >= 0.2]
    md += ["", "Spearman rho of lead against crowding (95 % bootstrap CI over settings): all {} settings {:.2f} [{:.2f}, {:.2f}]; "
           "the {} settings where the better router is on time at least 20 % of the time {:.2f} [{:.2f}, {:.2f}]".format(
               len(pts), *stats(pts), len(live), *stats(live)), "",
           "Mean lead by droplets (settings with the better router on time >= 20 %): " + "; ".join(
               f"{k} droplets {100 * np.mean([p[4] for p in live if p[1] == k]):+.1f} pts ({sum(p[1] == k for p in live)} settings)"
               for k in sorted({p[1] for p in live})),
           "Same, walled tracks only (M-hard, -r, -r2 on 30 x 30): " + "; ".join(
               f"{k} droplets {100 * np.mean([p[4] for p in live if p[1] == k and p[0].startswith('M-hard') and not p[0].endswith('s60')]):+.1f}"
               for k in (2, 3)) + "; on 60 x 60: " + "; ".join(
               f"{k} droplets {100 * np.mean([p[4] for p in live if p[1] == k and p[0].endswith('s60')]):+.1f}" for k in (2, 3))]
    open(os.path.join(OUT, "SUMMARY_crowding.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
