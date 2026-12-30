"""
Figures for the main findings, rebuilt from stored results (backlog T3). Writes PNG (200 dpi) and PDF to figures/.

    python experiments/make_figures.py

1. fig_chip_size:       lead of ours over the next best router against chip side (Exp 143's table).
2. fig_route_length:    lead against the task's least time T (Exp 129's table).
3. fig_chip_life:       per-job success over a chip's life, L-simple and L-elfar (results/benchmark/*/*.npz).
4. fig_self_calibration: chip-life success under faulty health sensors, with and without self-calibration
                        (results/benchmark/L-elfar*/*.npz; Exps 148-156).
5. fig_droplets:        joint planning's lead over sequential reshaping by droplet count and by crowding
                        (Exp 142's table; settings where the better of the two is on time at least 20 % of the time).
6. fig_ablation:        main effects of the three parts of our router (health, speed, shape) in Exp 35's 2 x 2 x 2
                        ablation, V-soft and V-hard under both move models, with 95 % CIs.
7. fig_sudden_fault:    success per 25-job bin when the sensor fails at job 150 (L-elfar-step, Exp 173), ours, with
                        self-calibration (windows 2,000 and 500), and ours with a correct sensor.
8. fig_robustness:      our lead over the next best router, with 95 % CIs, across chip sizes (Exp 143), the 30 x 60
                        chip (Exp 182), deadlines
                        under both move models (Exp 181), a wrong move model under both (Exps 176, 178), Shiro et
                        al.'s diagonal rule (Exp 190) and faults in 2 x 2 and 4 x 4 clusters (Exp 212).
9. fig_bioassays:       bioassay chip life (runs before the first late run, mean over 20 chips with 95 % bootstrap
                        CI) on 24 x 24 and on the fabricated chip's 30 x 60, ours, health-aware A*, Shiro 2022, A*
                        (Exps 66, 187).
10. fig_blockage:       on time against blockage level on the four frozen 30 x 30 boards, ours, health-aware A*,
                        Shiro 2022 and A* (results/published_v1); the shaded levels are each board's headline
                        (medium + hard) settings.
11. fig_realistic:      headline on time on the frozen 30 x 30 Elfar boards against the most realistic boards (30 x 60,
                        Shiro et al.'s diagonal rule, 2 x 2 fault clusters; Exp 220) and chip life on L-elfar against
                        L-elfar-real (Exp 221), ours, health-aware A*, Shiro 2022, A*.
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


def fig_droplets():
    rows = [r for r in table(os.path.join(RES, "m_hard", "SUMMARY_crowding.md")) if r[1].isdigit()]
    k = np.array([int(r[1]) for r in rows])
    crowd = np.array([float(r[3].rstrip(" %")) for r in rows])
    lead = np.array([float(r[4]) for r in rows])
    better = np.array([float(r[5].rstrip(" %")) for r in rows])
    keep = better >= 20
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True)
    rng = np.random.default_rng(0)
    ax = axes[0]
    for kk in (2, 3, 4):
        m = keep & (k == kk)
        ax.scatter(kk + rng.uniform(-0.12, 0.12, m.sum()), lead[m], s=22, color=C["ours"], alpha=0.7,
                   edgecolor="white", linewidth=0.8, zorder=3)
        ax.hlines(lead[m].mean(), kk - 0.25, kk + 0.25, color=INK, lw=2, zorder=4)
        ax.annotate(f"{lead[m].mean():+.1f} ({m.sum()} settings)", (kk + 0.27, lead[m].mean()), va="center",
                    fontsize=7, color=INK)
    ax.set_xticks([2, 3, 4])
    ax.set_xlim(1.6, 4.9)
    ax.set_xlabel("droplets per job")
    ax.set_ylabel("joint minus sequential (points)")
    ax.set_title("by droplet count (bar: mean)", fontsize=9, color=INK)
    ax = axes[1]
    for kk, col, mk in ((2, C["ours"], "o"), (3, C["health-astar"], "s"), (4, C["shiro2022"], "^")):
        m = keep & (k == kk)
        ax.scatter(crowd[m], lead[m], s=24, color=col, marker=mk, edgecolor="white", linewidth=0.8, zorder=3,
                   label=f"{kk} droplets")
    ax.set_xlabel("crowding: droplet area / free electrodes (%)")
    ax.set_title("by crowding", fontsize=9, color=INK)
    ax.legend(loc="upper right", fontsize=7)
    axes[0].set_ylim(-2, 52)
    save(fig, "fig_droplets")


def fig_ablation():
    text = open(os.path.join(RES, "ablation", "SUMMARY.md")).read()
    eff = {}
    for part in text.split("## ")[1:]:
        name = part.split()[0]
        for line in part.splitlines():
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) == 3 and c[0] in ("health", "speed", "shape"):
                lo, hi = map(float, re.findall(r"[+-]?\d+\.\d+", c[2]))
                eff[name, c[0]] = (float(c[1]), lo, hi)
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.6), sharey=True)
    parts = ("health", "speed", "shape")
    for ax, (sfx, title) in zip(axes, (("", "mean-health move model"), ("-elfar", "Elfar frontier move model"))):
        for j, (trk, col) in enumerate((("V-soft", C["ours"]), ("V-hard", C["shiro2022"]))):
            m, lo, hi = map(np.array, zip(*[eff[trk + sfx, p] for p in parts]))
            x = np.arange(3) + (j - 0.5) * 0.36
            ax.bar(x, m, 0.34, color=col, label=trk + sfx, zorder=2)
            ax.errorbar(x, m, yerr=[m - lo, hi - m], fmt="none", ecolor=INK, lw=1, capsize=2, zorder=3)
        ax.set_xticks(np.arange(3), parts)
        ax.set_title(title, fontsize=9, color=INK)
        ax.legend(loc="upper right", fontsize=7)
    axes[0].set_ylabel("main effect (points on time)")
    save(fig, "fig_ablation")


def fig_sudden_fault():
    fig, ax = plt.subplots(figsize=(4.2, 2.6))
    w = 25
    for track, r, lab, col, ls in (("L-elfar", "hv-reshaping", "ours, correct sensor", C["astar"], "--"),
                                   ("L-elfar-step", "hv-reshaping", "ours", C["ours"], "-"),
                                   ("L-elfar-step", "hv-calibrated-chip", "+ calibration, window 2,000", C["cal"], "-"),
                                   ("L-elfar-step", "hv-calibrated-chip-w500-e8", "+ calibration, window 500",
                                    C["shiro2022"], "-")):
        s = np.load(os.path.join(RES, "benchmark", track, f"{r}.npz"))["success"].mean(0)[:500]
        y = s.reshape(-1, w).mean(1) * 100
        ax.plot((np.arange(len(y)) + 0.5) * w, y, color=col, lw=2, ls=ls, label=lab)
    ax.axvline(150, color=INK2, lw=1, ls=":")
    ax.annotate("sensor starts\nreading 0.25 low", (146, 4), fontsize=7, color=INK2, va="bottom", ha="right")
    ax.set_xlabel("job on the chip")
    ax.set_ylabel("jobs on time (%), 25-job bins")
    ax.set_xlim(0, 500)
    ax.set_ylim(0, 102)
    ax.legend(loc="center right", bbox_to_anchor=(1.0, 0.78), fontsize=6.5)
    save(fig, "fig_sudden_fault")


def _lead_lines(path):
    out = {}
    for part in open(path).read().split("## ")[1:]:
        name = part.split()[0]
        line = next((l for l in part.splitlines() if l.startswith("Lead of our router")), None)
        if line:
            out[name] = [tuple(map(float, m)) for m in CI.findall(line)]
    return out


def fig_robustness():
    scal = table(os.path.join(RES, "chip_size", "SUMMARY_scaling.md"))
    dh = {r[0]: [tuple(map(float, CI.search(c).groups())) if CI.search(c) else None for c in r[1:]]
          for r in table(os.path.join(RES, "chip_size", "SUMMARY_deadline_headline.md"))[1:]}
    mm = _lead_lines(os.path.join(RES, "stale_health", "SUMMARY_model_mismatch_mean.md"))
    me = _lead_lines(os.path.join(RES, "stale_health", "SUMMARY_model_mismatch_boards.md"))
    rc = _lead_lines(os.path.join(RES, "chip_size", "SUMMARY_30x60.md"))
    ds = _lead_lines(os.path.join(RES, "chip_size", "SUMMARY_diagonal_rule.md"))
    cl = {(r[0], r[1]): CI.search(r[5]).groups() for r in table(os.path.join(RES, "clusters", "SUMMARY_size.md"))[1:]}
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 6.0), sharey=True)
    for ax, base, col in zip(axes, ("V-soft", "V-hard"), (C["ours"], C["shiro2022"])):
        rows = []
        rows += [("chip size", f"{r[1]} x {r[1]}", CI.search(r[2]).groups()) for r in scal
                 if r[0].startswith(base + ",")]
        rows += [("30 x 60 chip", lab, rc[b][1]) for lab, b in
                 (("mean-health", base), ("Elfar model", base + "-elfar"))]
        rows += [("diagonal takes h + w (Shiro)", lab, ds[b][1]) for lab, b in
                 (("mean-health", base), ("Elfar model", base + "-elfar"))]
        rows += [("faults in clusters, mean-health", lab, cl[(base, lab)]) for lab in ("2 x 2", "4 x 4")]
        rows += [("faults in clusters, Elfar", lab, cl[(base + "-elfar", lab)]) for lab in ("2 x 2", "4 x 4")]
        rows += [("deadline, mean-health", f"{sl} T", v) for sl, v in zip(("1.25", "1.5", "2", "3"), dh[base])]
        rows += [("deadline, Elfar model", f"{sl} T", v) for sl, v in zip(("1.25", "1.5", "2", "3"), dh[base + "-elfar"])]
        rows += [("move model off, mean-health", lab, v) for lab, v in zip(("true p^0.7", "true p", "true p^1.5"), mm[base])]
        rows += [("move model off, Elfar", lab, v) for lab, v in zip(("true p^0.7", "true p", "true p^1.5"), me[base + "-elfar"])]
        y, labels, prev, k = [], [], None, 0
        for g, lab, v in rows:
            if g != prev:
                if prev is not None:
                    k += 0.8
                prev = g
                labels.append((k - 0.65, g))
            m, lo, hi = map(float, v)
            ax.errorbar(m, -k, xerr=[[m - lo], [hi - m]], fmt="o", color=col, ms=4.5, lw=1.6, capsize=2, zorder=3)
            y.append((-k, lab))
            k += 1
        ax.axvline(0, color=INK2, lw=0.8)
        ax.set_title(base + " (lead over the next best router)", fontsize=9, color=INK)
        ax.set_xlabel("points on time (95 % CI)")
        ax.grid(axis="y", visible=False)
        for yy, g in labels:
            ax.text(0.99, -yy, g, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=7,
                    color=INK2, style="italic")
    axes[0].set_yticks([a for a, _ in y], [b for _, b in y], fontsize=7.5)
    axes[0].set_ylim(-k + 0.3, 1.2)
    fig.text(0.01, 0.005, "All rows: v1.0 headline (medium + hard tiers, each set's own tiers); 30 x 30 unless a "
             "chip size is given.", fontsize=6.5, color=INK2)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"fig_robustness.{ext}"), dpi=200)
    plt.close(fig)


def _runs(track, r):
    ok = np.load(os.path.join(RES, "benchmark", track, f"{r}.npz"))["success"].astype(bool)
    return np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in ok], float)


def fig_bioassays():
    routers = (("hv-reshaping", "ours", C["ours"]), ("health-astar", "health-aware A*", C["health-astar"]),
               ("shiro2022", "Shiro 2022", C["shiro2022"]), ("astar", "A*", C["astar"]))
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.5))
    rng = np.random.default_rng(0)
    for ax, (a, title) in zip(axes, (("pcr", "PCR"), ("invitro", "in-vitro"), ("protein", "protein"))):
        for j, (r, lab, col) in enumerate(routers):
            m, lo, hi = [], [], []
            for t in (f"A-{a}-c20", f"A-{a}-30x60"):
                x = _runs(t, r)
                b = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(2000)]
                m.append(x.mean())
                lo.append(x.mean() - np.percentile(b, 2.5))
                hi.append(np.percentile(b, 97.5) - x.mean())
            xs = np.arange(2) + (j - 1.5) * 0.2
            ax.bar(xs, m, 0.18, color=col, label=lab, zorder=2)
            ax.errorbar(xs, m, yerr=[lo, hi], fmt="none", ecolor=INK, lw=0.8, capsize=1.5, zorder=3)
        ax.set_xticks([0, 1], ["24 x 24", "30 x 60"])
        ax.set_title(title, fontsize=9, color=INK)
    axes[0].set_ylabel("runs before the first late run")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=4, fontsize=7.5, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"fig_bioassays.{ext}"), dpi=200)
    plt.close(fig)


def fig_blockage():
    import sys
    sys.path.insert(0, ROOT)
    from medaroute import scoring
    names = (("Health- and velocity-aware reshaping (ours)", "ours", C["ours"], "o"),
             ("Health-aware A*", "health-aware A*", C["health-astar"], "s"),
             ("Shiro 2022", "Shiro 2022", C["shiro2022"], "^"), ("A*", "A*", C["astar"], "D"))
    fig, axes = plt.subplots(2, 2, figsize=(7.0, 4.6), sharey=True)
    for ax, (b, title) in zip(axes.flat, (("V-soft", "V-soft, mean-health model"), ("V-hard", "V-hard, mean-health model"),
                                          ("V-soft-elfar", "V-soft, Elfar move model"),
                                          ("V-hard-elfar", "V-hard, Elfar move model"))):
        data = scoring.load(os.path.join(RES, "published_v1", f"{b}_long.csv"))
        tiers = scoring.tiers_from_results(data, 1.5)
        S = sorted(data, key=lambda k: float(k[1:]))
        x = np.array([100 * float(k[1:]) for k in S])
        for xs, k in zip(x, S):
            if tiers[k] in scoring.HEADLINE_TIERS:
                w = (x[1] - x[0]) / 2 if len(x) > 1 else 1
                ax.axvspan(xs - w * 0.9, xs + w * 0.9, color=GRID, alpha=0.6, lw=0, zorder=0)
        for n, lab, col, mk in names:
            y = np.array([100 * scoring.on_time(data[k][n], 1.5).mean() for k in S])
            ax.plot(x, y, color=col, marker=mk, ms=4.5, lw=2, label=lab, zorder=3)
        ax.set_title(title, fontsize=9, color=INK)
        ax.set_xlabel("dead electrodes, crossable (%)" if "soft" in b else "dead electrodes, walls (%)", fontsize=8)
        ax.set_ylim(-3, 103)
    for ax in axes[:, 0]:
        ax.set_ylabel("on time (%)")
    axes[0, 0].legend(loc="upper right", fontsize=7.5)
    fig.text(0.01, 0.005, "Deadline ceil(1.5 T); shaded: each board's headline (medium + hard) levels; 300 tasks per "
             "level; Keszocze 2017 and the rebuilt Elfar 2023 are in the board tables.", fontsize=6.5, color=INK2)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"fig_blockage.{ext}"), dpi=200)
    plt.close(fig)


def fig_realistic():
    rows = {r[0]: r for r in table(os.path.join(RES, "realistic", "SUMMARY.md"))[1:] if len(r) > 6}
    hdr = table(os.path.join(RES, "realistic", "SUMMARY.md"))[0]
    names = (("Health- and velocity-aware reshaping (ours)", "ours", C["ours"]),
             ("Health-aware A*", "health-aware A*", C["health-astar"]),
             ("Shiro 2022", "Shiro 2022", C["shiro2022"]), ("A*", "A*", C["astar"]))
    col = {h: i for i, h in enumerate(hdr)}
    life = {r[0]: r for r in table(os.path.join(RES, "realistic", "SUMMARY.md")) if r[0].startswith("L-elfar")}
    lcol = {"Health- and velocity-aware reshaping (ours)": 1, "Health-aware A*": 2, "Shiro 2022": 3}
    panels = (("soft chip (V-soft-elfar)", "V-soft-elfar", "V-soft-elfar-real", rows),
              ("walled chip (V-hard-elfar)", "V-hard-elfar", "V-hard-elfar-real", rows),
              ("chip life (L-elfar)", "L-elfar", "L-elfar-real", life))
    fig, axes = plt.subplots(1, 3, figsize=(7.0, 2.9), sharey=True)
    w = 0.2
    for ax, (title, a, b, src) in zip(axes, panels):
        for j, (n, lab, c) in enumerate(names):
            if src is life and n not in lcol:
                continue
            idx = lcol[n] if src is life else col[n]
            v = [float(src[t][idx].rstrip(" %")) for t in (a, b)]
            ax.bar(np.arange(2) + (j - 1.5) * w, v, w * 0.9, color=c, label=lab, zorder=3)
        ax.set_xticks([0, 1], ["30 x 30 (frozen)", "realistic"], fontsize=8)
        ax.set_title(title, fontsize=9, color=INK)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("on time (%)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=4, fontsize=7.5, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.01, 0.005, "Realistic: 30 x 60 chip, Elfar's move model, Shiro et al.'s diagonal rule (h + w), 2 x 2 fault "
             "clusters (boards only). Boards: v1.0 headline; chip life: per-job success, A* not run.", fontsize=6.5, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.9))
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(OUT, f"fig_realistic.{ext}"), dpi=200)
    plt.close(fig)


def fig_interactions():
    """Two-way interactions on the Elfar-model boards (log 2026-12-30 (11), Exps 35, 196, 197, 213, 231)."""
    def effects(fname):
        eff = {}
        for part in open(os.path.join(RES, "ablation", fname)).read().split("## ")[1:]:
            name = part.split()[0]
            for line in part.splitlines():
                c = [x.strip() for x in line.strip().strip("|").split("|")]
                if len(c) == 3 and c[0] in ("health x speed", "speed x shape"):
                    lo, hi = map(float, re.findall(r"[+-]?\d+\.\d+", c[2]))
                    eff[name, c[0]] = (float(c[1]), lo, hi)
        return eff
    eff = {}
    for f in ("SUMMARY.md", "SUMMARY_30x60.md", "SUMMARY_c4.md", "SUMMARY_ds.md", "SUMMARY_real.md"):
        eff.update(effects(f))
    boards = (("", "30 x 30"), ("-30x60", "30 x 60"), ("-c4", "4 x 4\nclusters"), ("-ds", "diagonal\nrule"),
              ("-real", "all\n(realistic)"))
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), sharey=True)
    for ax, (chip, title) in zip(axes, (("V-soft-elfar", "soft chip"), ("V-hard-elfar", "walled chip"))):
        for j, (term, col) in enumerate((("health x speed", C["ours"]), ("speed x shape", C["shiro2022"]))):
            m, lo, hi = map(np.array, zip(*[eff[chip + sfx, term] for sfx, _ in boards]))
            x = np.arange(len(boards)) + (j - 0.5) * 0.36
            ax.bar(x, m, 0.34, color=col, label=term, zorder=2)
            ax.errorbar(x, m, yerr=[m - lo, hi - m], fmt="none", ecolor=INK, lw=1, capsize=2, zorder=3)
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_xticks(np.arange(len(boards)), [b for _, b in boards], fontsize=7)
        ax.set_title(title, fontsize=9, color=INK)
    axes[0].set_ylabel("interaction (points on time)")
    axes[0].legend(loc="upper left", fontsize=7)
    save(fig, "fig_interactions")


def fig_prior_objective():
    """Ours against a stand-in for Elfar et al.'s synthesis objective with morphing (Exp 245)."""
    rows = {}
    for line in open(os.path.join(RES, "ablation", "SUMMARY_formal_synthesis.md")):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) == 4 and c[0].startswith("V-") and c[1].endswith("%"):
            rows[c[0]] = (float(c[1].rstrip(" %")), float(c[2].rstrip(" %")))
    boards = (("", "30 x 30"), ("-30x60", "30 x 60"), ("-c4", "4 x 4\nclusters"), ("-ds", "diagonal\nrule"),
              ("-real", "all\n(realistic)"))
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.7), sharey=True)
    for ax, (chip, title) in zip(axes, (("V-soft-elfar", "soft chip"), ("V-hard-elfar", "walled chip"))):
        for j, (k, lab, col) in enumerate(((0, "Elfar et al.'s objective (stand-in)", C["health-astar"]),
                                           (1, "ours", C["ours"]))):
            m = np.array([rows[chip + sfx][k] for sfx, _ in boards])
            ax.bar(np.arange(len(boards)) + (j - 0.5) * 0.36, m, 0.34, color=col, label=lab, zorder=2)
        ax.set_xticks(np.arange(len(boards)), [b for _, b in boards], fontsize=7)
        ax.set_title(title, fontsize=9, color=INK)
    axes[0].set_ylabel("headline on time (%)")
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=2, fontsize=7, bbox_to_anchor=(0.5, 1.04))
    save(fig, "fig_prior_objective")


def fig_cost_form():
    """Min expected cycles plus lambda x time against ours on the four realistic boards (Exp 266)."""
    from matplotlib.lines import Line2D
    rows = {}
    for line in open(os.path.join(RES, "ablation", "SUMMARY_cycles_plus_time.md")):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if c and c[0].startswith("V-"):
            rows[c[0]] = [float(x.rstrip(" %")) for x in c[1:9]]
    lam = np.array([0.1, 0.3, 1, 3, 10, 30])
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.4), sharey=True)
    for ax, (model, title) in zip(axes, (("", "mean-health model"), ("-elfar", "Elfar et al.'s model"))):
        for board, ls, mfc in (("soft", "-", None), ("hard", "--", "white")):
            v = rows[f"V-{board}{model}-real"]
            ax.plot(lam, v[1:7], ls, color=C["health-astar"], marker="o", ms=4, lw=2, zorder=3)
            ax.axhline(v[0], ls=ls, color=C["ours"], lw=2, zorder=2)
            ax.plot([60], [v[7]], marker="s", ms=6, color=C["shiro2022"], mfc=mfc or C["shiro2022"], mew=1.5,
                    ls="none", zorder=3)
        ax.set_xscale("log")
        ax.set_xticks(list(lam) + [60], ["0.1", "0.3", "1", "3", "10", "30", "time\nonly"], fontsize=7)
        ax.set_xlabel("weight of time, lambda")
        ax.set_title(title, fontsize=9, color=INK)
    axes[0].set_ylabel("headline on time (%)")
    h = [Line2D([], [], color=C["ours"], lw=2), Line2D([], [], color=C["health-astar"], lw=2, marker="o", ms=4),
         Line2D([], [], color=C["shiro2022"], marker="s", ls="none", ms=6),
         Line2D([], [], color=INK2, lw=1.5, ls="-"), Line2D([], [], color=INK2, lw=1.5, ls="--")]
    lab = ["ours (time / p)", "cycles + lambda x time", "time only (Shiro 2022)", "soft chip (filled)", "walled chip (open)"]
    fig.legend(h, lab, loc="lower center", ncol=5, fontsize=7, bbox_to_anchor=(0.5, -0.02), frameon=False)
    fig.subplots_adjust(bottom=0.34)
    save(fig, "fig_cost_form")


def fig_droplet_count():
    """On time against the number of droplets on the realistic board (Exps 271, 273, 274)."""
    from medaroute import scoring
    pts = {}
    for f in ("M-hard-r-real_n5_long.csv", "M-hard-r-real-k4_long.csv", "M-hard-r-real-k56_long.csv"):
        d = scoring.load(os.path.join(RES, "m_hard", f))
        for k in sorted({x.split("_")[0] for x in d}):
            S = [x for x in d if x.startswith(k + "_")]
            for n in d[S[0]]:
                pts.setdefault(n, {})[int(k[1:])] = 100 * sum(scoring.on_time(d[x][n], 2.0).mean() for x in S) / len(S)
    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    for n, lab, col, mk in (("Joint planning, CBS limit 5", "joint planning (ours)", C["ours"], "o"),
                            ("Sequential reshaping (ours)", "sequential reshaping (ours)", C["ours"], "s"),
                            ("Shiro 2022 (sequential)", "Shiro 2022 (sequential)", C["shiro2022"], "^"),
                            ("Health-aware A* (sequential)", "health-aware A* (sequential)", C["health-astar"], "v")):
        k = sorted(pts[n])
        ax.plot(k, [pts[n][i] for i in k], color=col, marker=mk, ms=5, lw=2,
                ls="--" if n.startswith("Sequential") else "-", label=lab, zorder=3)
    ax.set_xticks([2, 3, 4, 5, 6])
    ax.set_xlabel("droplets on the chip")
    ax.set_ylabel("on time at 2 x deadline (%)")
    ax.set_ylim(0, 102)
    ax.legend(fontsize=7, loc="lower left", frameon=False)
    save(fig, "fig_droplet_count")


def fig_multi_parts():
    """What the multi-droplet result rests on, on the realistic board (Exps 280, 282, 283)."""
    from medaroute import scoring
    vals = {}
    for tr in ("M-hard-r-real", "M-hard-r-real-k4", "M-hard-r-real-k56"):
        for f in (f"{tr}_orders_long.csv", f"{tr}_cost_long.csv"):
            d = scoring.load(os.path.join(RES, "m_hard", f))
            for k in sorted({x.split("_")[0] for x in d}):
                S = [x for x in d if x.startswith(k + "_")]
                for n in d[S[0]]:
                    vals.setdefault(n, {})[int(k[1:])] = 100 * sum(scoring.on_time(d[x][n], 2.0).mean() for x in S) / len(S)
    series = [("Sequential reshaping (ours)", "sequential, our cost", C["ours"], "//"),
              ("least time", "in time, all orders, least-time cost", C["shiro2022"], None),
              ("min expected cycles", "in time, all orders, min-cycles cost", C["health-astar"], None),
              ("one order", "in time, one order, our cost", "#9cc3f0", None),
              ("prioritised in space and time", "in time, all orders, our cost", C["ours"], None)]
    ks = [2, 3, 4, 5, 6]
    fig, ax = plt.subplots(figsize=(7.0, 3.5))
    w = 0.16
    for j, (n, lab, col, hatch) in enumerate(series):
        x = np.arange(len(ks)) + (j - 2) * w
        ax.bar(x, [vals[n][k] for k in ks], w * 0.92, color="white" if hatch else col, edgecolor=col,
               hatch=hatch, lw=1.2, label=lab, zorder=2)
    ax.set_xticks(np.arange(len(ks)), [f"{k} droplets" for k in ks], fontsize=8)
    ax.set_ylabel("on time at 2 x deadline (%)")
    ax.set_ylim(0, 105)
    ax.legend(loc="upper center", ncol=3, fontsize=7, frameon=False, bbox_to_anchor=(0.5, -0.1))
    save(fig, "fig_multi_parts")


def fig_realistic_robustness():
    """The realistic boards' lead under every variation tested (Exps 220, 230, 237, 243, 253, 257)."""
    def rows(path):
        out = []
        for line in open(os.path.join(RES, path)):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if c and c[0].startswith("V-"):
                out.append(c)
        return out
    def ci(cell):
        m = CI.search(cell)
        return tuple(float(x) for x in m.groups())
    L = {}
    for c in rows("realistic/SUMMARY_deadlines.md"):
        if not c[0].endswith("alt1"):
            L[c[0], {"1.25 T": "deadline 1.25 T", "1.5 T": "as built, 1.5 T", "2 T": "deadline 2 T", "3 T": "deadline 3 T"}[c[1]]] = ci(c[4])
    for line in open(os.path.join(RES, "fresh_task_sets", "SUMMARY_real.md")):
        if line.startswith("## "):
            base = line[3:].strip()
        if line.startswith("Lead of our router"):
            L[base, "fresh task set"] = ci(line.split("fresh:")[1])
    for c in rows("realistic/SUMMARY_b1.md"):
        if c[1] == "1 bit":
            L[c[0], "1-bit sensor"] = ci(c[5])
    for f, lab, col in (("realistic/SUMMARY_n20.md", "sensor noise 0.2", 4), ("realistic/SUMMARY_v20.md", "20-electrode droplet", 4)):
        r = rows(f)
        L[r[0][0], lab], L[r[2][0], lab] = ci(r[1][col]), ci(r[3][col])
    labs = ["as built, 1.5 T", "fresh task set", "deadline 1.25 T", "deadline 2 T", "deadline 3 T", "1-bit sensor",
            "sensor noise 0.2", "20-electrode droplet"]
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.0), sharey=True)
    for ax, (b, title) in zip(axes, (("V-soft-elfar-real", "soft chip"), ("V-hard-elfar-real", "walled chip"))):
        m, lo, hi = map(np.array, zip(*[L[b, k] for k in labs]))
        y = np.arange(len(labs))[::-1]
        ax.barh(y, m, 0.6, color=C["ours"], zorder=2)
        ax.errorbar(m, y, xerr=[m - lo, hi - m], fmt="none", ecolor=INK, lw=1, capsize=2, zorder=3)
        ax.set_yticks(y, labs, fontsize=7)
        ax.set_title(title, fontsize=9, color=INK)
        ax.set_xlabel("lead over the next best router (points)")
        ax.axvline(0, color=INK2, lw=0.8)
    save(fig, "fig_realistic_robustness")


def fig_speed_link():
    """Lead of ours over the best other planner against the strength of the shape-speed link (Exps 291, 295, 297)."""
    from medaroute import scoring
    ours = "Health- and velocity-aware reshaping (ours)"
    steps = (-1, 0, 2, 6)
    sfx = {-1: "-s1", 0: "", 2: "-o2", 6: "-o6"}
    shades = {1.5: "#1b5fae", 2.0: "#5a9ee8", 3.0: "#a9cbf2"}
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.2), sharey=True)
    for ax, (b, title) in zip(axes, (("soft", "soft-fault board"), ("hard", "walled board"))):
        base = scoring.load(os.path.join(RES, "realistic", f"V-{b}-elfar-real_long.csv"))
        tiers = scoring.tiers_from_results(base, 1.5)
        S = [x for x in sorted(base) if tiers[x] in scoring.HEADLINE_TIERS]
        for f, col in shades.items():
            lead = []
            for k in steps:
                d = scoring.load(os.path.join(RES, "realistic", f"V-{b}-elfar-real{sfx[k]}_long.csv"))
                H = {n: sum(scoring.on_time(d[x][n], f).mean() for x in S) / len(S) for n in d[S[0]]}
                lead.append(100 * (H[ours] - max(v for n, v in H.items() if n != ours)))
            ax.plot(steps, lead, color=col, marker="o", ms=4, lw=2, label=f"deadline {f:g} x", zorder=3)
        ax.axhline(0, color=INK2, lw=0.8)
        ax.set_xticks(steps, ["-1\n(stronger)", "0\n(v1.0)", "+2", "+6\n(weaker)"], fontsize=7)
        ax.set_xlabel("time steps added to every move")
        ax.set_title(title, fontsize=9, color=INK)
    axes[0].set_ylabel("ours minus best other planner (points)")
    axes[1].legend(fontsize=7, frameon=False, loc="upper right")
    save(fig, "fig_speed_link")


def main():
    os.makedirs(OUT, exist_ok=True)
    fig_chip_size()
    fig_route_length()
    fig_chip_life()
    fig_self_calibration()
    fig_droplets()
    fig_ablation()
    fig_sudden_fault()
    fig_robustness()
    fig_bioassays()
    fig_blockage()
    fig_realistic()
    fig_interactions()
    fig_prior_objective()
    fig_realistic_robustness()
    fig_cost_form()
    fig_droplet_count()
    fig_multi_parts()
    fig_speed_link()
    print("wrote", ", ".join(sorted(f for f in os.listdir(OUT) if f.endswith(".png"))))


if __name__ == "__main__":
    main()
