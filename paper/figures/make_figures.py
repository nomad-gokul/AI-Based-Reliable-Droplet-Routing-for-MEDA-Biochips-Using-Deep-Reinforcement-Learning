"""Builds the paper's figures from the result files in this repository.

  python paper/figures/make_figures.py

Figure 1: Experiment 6 (results/blockage_sweep/blockage_results_soft_30.csv)
Figure 2: Experiment 10 (results/published_baselines*/summary.csv)
Figure 3: Experiment 18 (numbers from results/hidden_defects/SUMMARY.md on the
          hidden-defects branch, copied below because that branch is not merged yet)
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2"]   # fixed categorical order
MK = ["o", "s", "^", "D", "v"]
plt.rcParams.update({"font.size": 8, "font.family": "serif", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.5, "legend.frameon": False, "lines.linewidth": 1.5,
                     "lines.markersize": 4})


def rows(path):
    with open(os.path.join(ROOT, path)) as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------- Figure 1
r = rows("results/blockage_sweep/blockage_results_soft_30.csv")
fig, axs = plt.subplots(1, 2, figsize=(3.5, 1.7), sharey=True)
for k, (key, title) in enumerate([("success_deadline", "Within deadline"),
                                  ("success_no_deadline", "Eventually (10x budget)")]):
    for j, m in enumerate(["A*", "Health-aware A*"]):
        xs = [100 * float(x["blockage"]) for x in r if x["method"] == m]
        ys = [100 * float(x[key]) for x in r if x["method"] == m]
        axs[k].plot(xs, ys, color=C[j], marker=MK[j], label=m)
    axs[k].set_title(title, fontsize=8)
    axs[k].set_xlabel("Blocked electrodes (%)")
axs[0].set_ylabel("Tasks delivered (%)")
axs[1].legend(loc="lower left", fontsize=6.5)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(HERE, "fig_blockage.pdf"))

# ---------------------------------------------------------------- Figure 2
names = [("A* (fixed shape)", "A*"), ("Health-aware A* (fixed shape)", "Health-aware A*"),
         ("Exact MEDA routing [Keszocze 2017]", "Keszocze 2017"),
         ("Velocity-aware routing [Shiro 2022]", "Shiro 2022"),
         ("Health- and velocity-aware reshaping (new)", "Ours")]
fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.0), sharey=True)
for k, (path, title) in enumerate([("results/published_baselines/summary.csv", "Mean-health model"),
                                   ("results/published_baselines_elfar/summary.csv",
                                    "Frontier-set degradation model [Elfar et al.]")]):
    r = [x for x in rows(path) if x["mode"] == "soft"]
    for j, (m, lab) in enumerate(names):
        xs = [100 * float(x["blockage"]) for x in r if x["method"] == m]
        ys = [float(x["deadline_mean"]) for x in r if x["method"] == m]
        lo = [float(x["deadline_mean"]) - float(x["deadline_min"]) for x in r if x["method"] == m]
        hi = [float(x["deadline_max"]) - float(x["deadline_mean"]) for x in r if x["method"] == m]
        axs[k].errorbar(xs, ys, yerr=[lo, hi], color=C[j], marker=MK[j], capsize=1.5,
                        linestyle="--" if j == 2 else "-", elinewidth=0.6, label=lab)
    axs[k].set_title(title, fontsize=8)
    axs[k].set_xlabel("Blocked electrodes (%)")
    axs[k].set_xlim(5, 85)
axs[0].set_ylabel("Tasks meeting deadline (of 300)")
axs[1].legend(loc="upper right", fontsize=7)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(HERE, "fig_published.pdf"))

# ---------------------------------------------------------------- Figure 3
# gain in on-time jobs over the count-based router (points), 95% bootstrap CI
settings = ["5%\nclust.", "10%\nclust.", "5% clust.\n+faults", "5%\nsingle", "10%\nsingle",
            "5% single\n+faults"]
data = {"Oracle (knows defects)": [(7.4, 6.0, 8.9), (9.3, 7.7, 10.9), (7.1, 5.7, 8.3), (4.0, 2.8, 5.3),
                                   (8.7, 7.2, 9.9), (3.8, 2.8, 4.9)],
        "Failure-count blacklist": [(2.9, 2.2, 3.6), (3.6, 1.9, 5.3), (1.2, -0.1, 2.3), (0.1, -1.3, 1.6),
                                    (0.1, -2.7, 2.4), (-0.1, -1.4, 1.3)],
        "Ours (Bayesian defect belief)": [(6.5, 5.0, 7.8), (7.3, 5.7, 8.8), (5.1, 3.8, 6.3),
                                          (2.3, 1.2, 3.4), (3.7, 2.0, 5.2), (0.3, -0.6, 1.2)]}
fig, ax = plt.subplots(figsize=(3.5, 2.3))
w = 0.26
for j, (lab, v) in enumerate(data.items()):
    xs = [i + (j - 1) * w for i in range(len(settings))]
    ax.bar(xs, [a[0] for a in v], w * 0.9, color=[C[4], C[1], C[0]][j], label=lab,
           yerr=[[a[0] - a[1] for a in v], [a[2] - a[0] for a in v]], error_kw=dict(lw=0.6, capsize=1.2))
ax.axhline(0, color="#666666", lw=0.6)
ax.set_xticks(range(len(settings)))
ax.set_xticklabels(settings, fontsize=6.5)
ax.set_ylabel("On-time jobs vs counts (pts)")
ax.legend(fontsize=6, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
ax.grid(axis="x", visible=False)
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(HERE, "fig_hidden.pdf"))
print("figures written to", HERE)
