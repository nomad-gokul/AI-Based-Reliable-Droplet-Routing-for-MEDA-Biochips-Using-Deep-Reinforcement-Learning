"""
Experiment 9 summary: combines the three independent task sets of exp9_reshaping.py
(--seed_offset 0, 1, 2) into one bar chart per chip model. Bars show the mean
number of successful tasks, the error bars the lowest and highest of the three.

  python experiments/exp9_summary.py
"""
import csv, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "reshaping")
METHODS = ["A*", "Health-aware A*", "Reshaping A*", "Health-aware reshaping A*"]
COLORS = ["tab:blue", "tab:orange", "tab:purple", "tab:red"]
DESC = {"soft": "30x30 chip, droplet may cover blocked electrodes",
        "hard": "30x30 chip, blocked electrodes are walls, good ones partly worn"}

rows_out = []
for mode in ("soft", "hard"):
    runs = [list(csv.DictReader(open(os.path.join(OUT, f"reshaping_results_{t}.csv"))))
            for t in (mode, f"{mode}_s1", f"{mode}_s2")]
    levels = sorted({float(r["blockage"]) for r in runs[0]})
    n = int(runs[0][0]["n"])
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.8))
    width = 0.8 / len(METHODS)
    for ax, metric, sub in zip(axes, ["success_deadline", "success_no_deadline"],
                               ["within the deadline (1.5x shortest path)", "eventually (budget 10x)"]):
        for j, m in enumerate(METHODS):
            vals = np.array([[int(next(r[metric] for r in run if r["method"] == m and float(r["blockage"]) == b))
                              for b in levels] for run in runs])
            mean = vals.mean(0)
            if metric == "success_deadline":
                for b, v in zip(levels, vals.T):
                    rows_out.append({"mode": mode, "blockage": b, "method": m, "n": n,
                                     "deadline_mean": v.mean(), "deadline_min": v.min(), "deadline_max": v.max()})
            else:
                k = len(rows_out) - len(levels) * (len(METHODS) - j)
                for i, v in enumerate(vals.T):
                    rows_out[k + i].update(nodeadline_mean=v.mean(), nodeadline_min=v.min(), nodeadline_max=v.max())
            pos = np.arange(len(levels)) + (j - (len(METHODS) - 1) / 2) * width
            bars = ax.bar(pos, mean, width, label=m, color=COLORS[j],
                          yerr=[mean - vals.min(0), vals.max(0) - mean], capsize=1.5, error_kw=dict(lw=0.7))
            ax.bar_label(bars, labels=[f"{v:.0f}" for v in mean], fontsize=5.5, padding=1)
        ax.set_xticks(np.arange(len(levels)), [f"{100 * b:.0f}" for b in levels])
        ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel(f"Successful tasks (out of {n})")
        ax.set_ylim(0, n * 1.25); ax.set_title(f"Successful tasks {sub}", fontsize=10)
        ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=7, ncol=2, loc="upper right")
    fig.suptitle(f"{DESC[mode]}, {n} tasks/level; mean of 3 independent task sets (bars: min-max)", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, f"reshaping_summary_{mode}.png"), dpi=200); plt.close(fig)

with open(os.path.join(OUT, "reshaping_summary.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows_out[0].keys()); w.writeheader(); w.writerows(rows_out)
print("saved to", OUT)
