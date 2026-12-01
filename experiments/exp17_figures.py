"""Figures for Experiment 17 (sensing-aware routing). Writes results/sensing/*.png."""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "results", "sensing")
COL = {"blind": "#257de0", "counts": "#f47230", "none": "#00b894", "full_job": "#f2a600",
       "periodic": "#ee7fac", "ours": "#008a17", "full_step": "#6a4ce2", "route_all": "#ec4647",
       "oracle": "#8c8c8c"}
NAME = {"oracle": "Perfect knowledge (bound)", "blind": "Health-unaware", "counts": "Counts only, 0 reads",
        "none": "Counts + move outcomes, 0 reads", "full_job": "Full read every job",
        "full_step": "Full read every step", "periodic": "Full read every 25 jobs",
        "ours": "Selective reads (ours)", "route_all": "Read whole planned route"}
REGIMES = [("base", "Published\nwear (PCB)"), ("sim_params", "Published\nwear (sim.)"),
           ("defects5", "5% dead\nat start"), ("faults_high", "6x sudden\nfaults"),
           ("mismatch_k2", "Wrong wear\ncurve (k=2)"), ("mismatch_k05", "Wrong wear\ncurve (k=0.5)"),
           ("init_health", "Unknown\ninitial health"), ("init_health_defects", "Unknown init.\n+ 5% dead")]
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666",
                     "ytick.color": "#666666", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})


def load(tag):
    out = {}
    for f in glob.glob(os.path.join(ROOT, tag, "chip*_*.npz")):
        n = os.path.basename(f)[:-4]
        out.setdefault(n[7:], {})[int(n[4:6])] = np.load(f)
    return out


def met(R, pol):
    return np.array([z["met"].mean() for z in R.get(pol, {}).values()])


def fig_regimes():
    pols = ["blind", "counts", "none", "full_job", "periodic", "ours"]
    fig, ax = plt.subplots(figsize=(10, 3.6))
    w = 0.13
    for k, pol in enumerate(pols):
        xs, ys, es = [], [], []
        for i, (tag, _) in enumerate(REGIMES):
            R = load(tag)
            if pol not in R or "oracle" not in R:
                continue
            chips = sorted(set(R[pol]) & set(R["oracle"]))
            rel = np.array([R[pol][c]["met"].mean() / max(R["oracle"][c]["met"].mean(), 1e-9) for c in chips])
            xs.append(i + (k - 2.5) * w); ys.append(100 * rel.mean())
            es.append(100 * rel.std(ddof=1) / np.sqrt(len(rel)) if len(rel) > 1 else 0)
        ax.bar(xs, ys, w * 0.9, yerr=es, color=COL[pol], label=NAME[pol], error_kw={"lw": 0.8})
    ax.axhline(100, color="#666666", lw=1, ls="--")
    ax.text(len(REGIMES) - 0.45, 101, "perfect knowledge", ha="right", va="bottom", fontsize=8, color="#666666")
    ax.set_xticks(range(len(REGIMES)), [r[1] for r in REGIMES], fontsize=8)
    ax.set_ylabel("Jobs meeting deadline\n(% of perfect knowledge)")
    ax.set_ylim(0, 115)
    ax.legend(ncol=3, fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "regimes.png"), dpi=200); plt.close(fig)


def fig_pareto():
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    pts = []
    for tag, pol, label in [("base", "full_job", None), ("base", "full_step", None), ("base", "route_all", None),
                            ("base", "counts", None), ("base", "none", None)]:
        R = load(tag)
        if pol in R:
            pts.append((pol, np.mean([z["reads"][-1] / len(z["met"]) for z in R[pol].values()]), met(R, pol).mean()))
    for pol, x, y in pts:
        ax.scatter(max(x, 0.1), y, s=50, color=COL[pol], label=NAME[pol], zorder=3, edgecolor="white", lw=1.5)
    for fam, tags, pol in [("periodic", [f"base_period{k}" for k in (5, 10)] + ["base"] +
                            [f"base_period{k}" for k in (50, 100)], "periodic"),
                           ("ours", [f"base_eta{e}" for e in ("0.1", "0.25")] + ["base"] +
                            [f"base_eta{e}" for e in ("1", "2")], "ours")]:
        xy = []
        for t in tags:
            R = load(t)
            if pol in R:
                xy.append((np.mean([z["reads"][-1] / len(z["met"]) for z in R[pol].values()]), met(R, pol).mean()))
        if xy:
            xy = np.array(xy)
            ax.plot(xy[:, 0], xy[:, 1], "-o", color=COL[pol], ms=5, lw=2,
                    label=("Full read every 5-100 jobs" if fam == "periodic" else "Selective reads (ours), 5 thresholds"))
    R = load("base")
    if "oracle" in R:
        ax.axhline(met(R, "oracle").mean(), color="#666666", ls="--", lw=1)
        ax.text(0.12, met(R, "oracle").mean() + 0.005, "perfect knowledge", fontsize=8, color="#666666")
    ax.set_xscale("log")
    ax.set_xlabel("Electrode health reads per job (log; 0 reads drawn at 0.1)")
    ax.set_ylabel("Jobs meeting deadline")
    ax.legend(fontsize=7, frameon=False, loc="lower left")
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "reads_vs_success.png"), dpi=200); plt.close(fig)


def fig_omega():
    fig, ax = plt.subplots(figsize=(5, 3.4))
    om = [("omega0", 0.0), ("omega0.1", 0.1), ("omega0.3", 0.3), ("base", 1.0)]
    for pol in ["full_job", "route_all", "periodic", "ours"]:
        xs, ys = [], []
        for t, w in om:
            R = load(t)
            if pol in R:
                xs.append(w); ys.append(met(R, pol).mean())
        if xs:
            ax.plot(xs, ys, "-o", color=COL[pol], label=NAME[pol], lw=2, ms=5)
    R = load("base")
    for pol, ls in [("none", ":"), ("oracle", "--")]:
        if pol in R:
            ax.axhline(met(R, pol).mean(), color=COL[pol], ls=ls, lw=1.2, label=NAME[pol])
    ax.set_xlabel("Wear caused by one health read (in actuation cycles)")
    ax.set_ylabel("Jobs meeting deadline")
    ax.legend(fontsize=7, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "read_cost.png"), dpi=200); plt.close(fig)


def fig_life():
    R = load("base")
    fig, ax = plt.subplots(figsize=(6, 3.4))
    for pol in ["oracle", "blind", "none", "full_step", "full_job", "periodic", "ours"]:
        if pol not in R:
            continue
        m = np.mean([z["met"].astype(float) for z in R[pol].values()], 0)
        r = np.convolve(m, np.ones(50) / 50, "valid")
        ax.plot(np.arange(len(r)) + 50, r, color=COL[pol], lw=1.2 if pol == "oracle" else 2,
                ls="--" if pol == "oracle" else "-", label=NAME[pol])
    ax.set_xlabel("Jobs since the chip was new")
    ax.set_ylabel("Share meeting deadline\n(last 50 jobs)")
    ax.legend(fontsize=7, frameon=False)
    fig.tight_layout(); fig.savefig(os.path.join(ROOT, "over_life.png"), dpi=200); plt.close(fig)


if __name__ == "__main__":
    for f in (fig_regimes, fig_pareto, fig_omega, fig_life):
        try:
            f()
        except Exception as e:                     # a figure whose runs are missing
            print(f"{f.__name__}: skipped ({e})")
    print("figures written to", ROOT)
