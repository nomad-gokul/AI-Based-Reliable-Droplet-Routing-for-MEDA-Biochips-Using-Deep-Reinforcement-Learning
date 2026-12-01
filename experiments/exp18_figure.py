"""Bar chart of Experiment 18: on-time jobs per method and defect setting."""
import collections, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "results", "hidden_defects")
SETS = [("h0.05_c1", "5% single\ndefects"), ("h0.05_c2", "5% in 2x2\nclusters"),
        ("h0.10_c1", "10% single"), ("h0.10_c2", "10% in 2x2\nclusters"),
        ("h0.05_c1_f5e-5", "5% single\n+ sudden faults"), ("h0.05_c2_f5e-5", "5% clusters\n+ sudden faults")]
METH = [("counts", "No defect knowledge", "#9aa5b1"), ("blacklist", "Failure-count blacklist", "#e0a040"),
        ("ours", "Ours: learn defects from move outcomes", "#2f6db5"), ("oracle", "Knows every defect (bound)", "#3a3a3a")]
fig, ax = plt.subplots(figsize=(10, 4.2))
w = 0.2
for k, (m, lab, col) in enumerate(METH):
    mu, ci = [], []
    for tag, _ in SETS:
        v = [r["met"] for r in map(json.loads, open(os.path.join(ROOT, tag, "runs.jsonl"))) if r["policy"] == m]
        mu.append(np.mean(v) * 100); ci.append(1.96 * np.std(v, ddof=1) / np.sqrt(len(v)) * 100)
    ax.bar(np.arange(len(SETS)) + (k - 1.5) * w, mu, w, yerr=ci, color=col, label=lab, capsize=2)
ax.set_xticks(range(len(SETS))); ax.set_xticklabels([s for _, s in SETS], fontsize=9)
ax.set_ylabel("Jobs on time over chip life (%)"); ax.set_ylim(25, 60)
ax.set_title("Defects that health sensing cannot see: 30x30 chip, 400 jobs, 8-16 chips per bar")
ax.legend(fontsize=8, ncol=2, loc="upper right", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(ROOT, "hidden_defects.png"), dpi=150)
