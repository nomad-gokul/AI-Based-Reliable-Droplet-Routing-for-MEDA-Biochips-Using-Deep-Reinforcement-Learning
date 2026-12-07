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

# ---------------------------------------------------------------- Figure: learned routers (Exp. 7, README table)
lv = [10, 20, 30, 40, 50, 60, 70, 80, 90]
ppo = {"A*": [288, 274, 199, 156, 92, 44, 19, 10, 5],
       "Health-aware A*": [294, 283, 229, 194, 121, 63, 33, 14, 5],
       "PPO (no health)": [285, 266, 194, 148, 94, 37, 17, 9, 3],
       "PPO (health map)": [282, 262, 192, 151, 87, 38, 17, 6, 1],
       "Health-aware PPO": [292, 283, 220, 187, 114, 57, 29, 13, 4]}
fig, ax = plt.subplots(figsize=(3.5, 2.1))
ref = ppo["Health-aware A*"]
for j, lab in enumerate(["A*", "PPO (no health)", "PPO (health map)", "Health-aware PPO"]):
    ax.plot(lv, [a - b for a, b in zip(ppo[lab], ref)], color=[C[0], C[2], C[3], C[4]][j],
            marker=[MK[0], MK[2], MK[3], MK[4]][j], label=lab)
ax.axhline(0, color="#666666", lw=0.8)
ax.text(90, 1.5, "Health-aware A*", ha="right", va="bottom", fontsize=6.5, color="#666666")
ax.set_xlabel("Blocked electrodes (%)")
ax.set_ylabel("Tasks vs HA-A*")
ax.legend(fontsize=6.5, loc="lower right")
fig.tight_layout(pad=0.3)
fig.savefig(os.path.join(HERE, "fig_ppo.pdf"))

# ---------------------------------------------------------------- Figure: several droplets (Exp. 12, 13)
multi = {2: {"HA-A*": [152, 115, 58, 24], "Shiro 2022": [163, 141, 67, 27],
             "Ours, sequential": [171, 156, 102, 48], "Ours, joint": [197, 176, 122, 52]},
         3: {"HA-A*": [109, 69, 48, 15], "Shiro 2022": [130, 83, 52, 8],
             "Ours, sequential": [134, 98, 66, 27], "Ours, joint": [189, 162, 103, 35]}}
fig, axs = plt.subplots(1, 2, figsize=(3.5, 2.2), sharey=True)
for k, nd in enumerate((2, 3)):
    for j, (lab, v) in enumerate(multi[nd].items()):
        axs[k].bar([i + (j - 1.5) * 0.2 for i in range(4)], v, 0.18, color=[C[1], C[3], C[2], C[0]][j], label=lab)
    axs[k].set_xticks(range(4))
    axs[k].set_xticklabels(["10", "20", "30", "40"])
    axs[k].set_xlabel("Blocked electrodes (%)")
    axs[k].set_title(f"{nd} droplets", fontsize=8)
    axs[k].grid(axis="x", visible=False)
axs[0].set_ylabel("Deadline met (of 200)")
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, fontsize=6, loc="upper center", ncol=4, frameon=False)
fig.tight_layout(pad=0.3, rect=(0, 0, 1, 0.9))
fig.savefig(os.path.join(HERE, "fig_multi.pdf"))
print("extra figures written")
