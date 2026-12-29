"""
Figures for the main findings, rebuilt from stored results (backlog T3). Writes PNG (200 dpi) and PDF to figures/.

    python experiments/make_figures.py

1. fig_chip_size:       lead of ours over the next best router against chip side (Exp 143's table).
2. fig_route_length:    lead against the task's least time T (Exp 129's table).
3. fig_chip_life:       per-job success over a chip's life, L-simple and L-elfar (results/benchmark/*/*.npz).
4. fig_self_calibration: chip-life success under faulty health sensors, with and without self-calibration
                        (results/benchmark/L-elfar*/*.npz; Exps 148-156).
"""
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                                    # noqa: E402
import numpy as np                                                 # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
OUT = os.path.join(ROOT, "figures")
# Categorical slots 1-4 (fixed order): ours, health-aware A*, Shiro 2022, A*.
C = {"ours": "#257de0", "health-astar": "#f47230", "shiro2022": "#00b894", "astar": "#f2a600",
     "cal": "#6a4ce2"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "legend.frameon": False, "pdf.fonttype": 42})
CI = re.compile(r"([+-]?\d+\.\d+) \[([+-]?\d+\.\d+), ([+-]?\d+\.\d+)\]")


def table(path):
    rows = []
    for line in open(path):
        if line.startswith("|") and not line.startswith("|---"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def save(fig, name):
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=200)
    plt.close(fig)


def fig_chip_size():
    rows = table(os.path.join(RES, "chip_size", "SUMMARY_scaling.md"))
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    for key, lab, col, mk in (("V-soft", "V-soft vs health-aware A*", C["ours"], "o"),
                              ("V-hard", "V-hard vs Shiro 2022", C["shiro2022"], "s")):
        pts = [(int(r[1]), *map(float, CI.search(r[2]).groups())) for r in rows if r[0].startswith(key + ",")]
        x, m, lo, hi = map(np.array, zip(*pts))
        ax.errorbar(x, m, yerr=[m - lo, hi - m], color=col, marker=mk, ms=5, lw=2, capsize=3, label=lab)
        ax.annotate(f"{m[-1]:+.1f}", (x[-1], m[-1]), xytext=(5, 0), textcoords="offset points", va="center",
                    color=INK, fontsize=8)
    ax.set_xlabel("chip side (electrodes)")
    ax.set_ylabel("lead of ours (points on time)")
    ax.set_xticks([20, 30, 45, 60, 90])
    ax.set_xlim(15, 100)
    ax.set_ylim(0, None)
    ax.legend(loc="upper left", fontsize=8)
    save(fig, "fig_chip_size")


def fig_route_length():
    rows = table(os.path.join(RES, "chip_size", "SUMMARY_route_length.md"))
    text = open(os.path.join(RES, "chip_size", "SUMMARY_route_length.md")).read()
    parts = text.split("## ")[1:]
    fig, ax = plt.subplots(figsize=(3.5, 2.6))
    for part, lab, col, mk, dx in ((parts[0], "V-soft vs health-aware A*", C["ours"], "o", -0.08),
                                   (parts[1], "V-hard vs Shiro 2022", C["shiro2022"], "s", 0.08)):
        t = [r for r in (l.strip().strip("|").split("|") for l in part.splitlines() if l.startswith("|")
                         and not l.startswith("|---")) if r[0].strip()[0].isdigit()]
        bins = [r[0].strip() for r in t]
        m, lo, hi = map(np.array, zip(*[map(float, CI.search(r[-1]).groups()) for r in t]))
        x = np.arange(len(bins)) + dx
        ax.errorbar(x, m, yerr=[m - lo, hi - m], color=col, marker=mk, ms=5, lw=2, capsize=3, label=lab)
    ax.set_xticks(np.arange(len(bins)), [b.replace("-", "–\n") if not b.endswith("-") else "≥\n" + b[:-1]
                                         for b in bins], fontsize=8)
    ax.set_xlabel("least time T of the task (steps)")
    ax.set_ylabel("lead of ours (points on time)")
    ax.set_ylim(0, None)
    ax.legend(loc="upper left", fontsize=8)
    save(fig, "fig_route_length")


def fig_chip_life():
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True)
    names = (("hv-reshaping", "ours", "ours"), ("health-astar", "health-aware A*", "health-astar"),
             ("shiro2022", "Shiro 2022", "shiro2022"), ("astar", "A*", "astar"))
    w = 25
    for ax, track, title in zip(axes, ("L-simple", "L-elfar"), ("mean-health wear (L-simple)",
                                                               "Elfar wear and sensing (L-elfar)")):
        for r, lab, c in names:
            s = np.load(os.path.join(RES, "benchmark", track, f"{r}.npz"))["success"].mean(0)
            y = s[: len(s) // w * w].reshape(-1, w).mean(1) * 100
            x = (np.arange(len(y)) + 0.5) * w
            ax.plot(x, y, color=C[c], lw=2, label=f"{lab} ({100 * s.mean():.1f} %)")
        ax.set_title(title, fontsize=9, color=INK)
        ax.set_xlabel("job on the chip")
        ax.set_xlim(0, 1000)
        ax.legend(loc="upper right", fontsize=7)
    axes[0].set_ylabel("jobs on time (%), 25-job bins")
    axes[0].set_ylim(0, 102)
    save(fig, "fig_chip_life")


def fig_self_calibration():
    cases = (("L-elfar", "correct"), ("L-elfar-bm25", "0.25 low"), ("L-elfar-bm40", "0.4 low"),
             ("L-elfar-bm25-sd15", "0.25 low,\nper electrode"), ("L-elfar-drift", "drifting"),
             ("L-elfar-x05", "gain 0.5"))
    bars = (("hv-reshaping", "ours", C["ours"]), ("hv-calibrated-chip", "ours + self-calibration", C["cal"]),
            ("health-astar", "health-aware A*", C["health-astar"]))
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    bw = 0.26
    for j, (r, lab, col) in enumerate(bars):
        v = [100 * np.load(os.path.join(RES, "benchmark", t, f"{r}.npz"))["success"].mean() for t, _ in cases]
        x = np.arange(len(cases)) + (j - 1) * (bw + 0.02)
        ax.bar(x, v, bw, color=col, label=lab, zorder=2)
        if r == "hv-calibrated-chip":
            for xi, vi in zip(x, v):
                ax.annotate(f"{vi:.1f}", (xi, vi), xytext=(0, 2), textcoords="offset points", ha="center",
                            fontsize=7, color=INK)
    ax.set_xticks(np.arange(len(cases)), [c[1] for c in cases])
    ax.set_xlabel("health sensor")
    ax.set_ylabel("jobs on time over chip life (%)")
    ax.set_ylim(0, 33)
    ax.legend(loc="upper center", ncol=3, fontsize=8, bbox_to_anchor=(0.5, 1.15))
    save(fig, "fig_self_calibration")


def main():
    os.makedirs(OUT, exist_ok=True)
    fig_chip_size()
    fig_route_length()
    fig_chip_life()
    fig_self_calibration()
    print("wrote", ", ".join(sorted(f for f in os.listdir(OUT) if f.endswith(".png"))))


if __name__ == "__main__":
    main()
