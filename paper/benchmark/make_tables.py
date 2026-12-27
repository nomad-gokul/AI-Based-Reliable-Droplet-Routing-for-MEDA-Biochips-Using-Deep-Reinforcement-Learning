"""Build the tables, figures and number macros of the benchmark paper from the stored result files.

    python experiments/exp34_published_routers.py     # long-format files in results/published_v1/
    python paper/benchmark/make_tables.py
    cd paper/benchmark && pdflatex main && bibtex main && pdflatex main && pdflatex main
"""
import csv
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from medaroute import scoring, seq_scoring          # noqa: E402

PUB = os.path.join(ROOT, "results", "published_v1")
TAB = os.path.join(HERE, "tables")
FIG = os.path.join(HERE, "figures")
REF1 = "Health-aware A*"
SINGLE_ORDER = ["Health- and velocity-aware reshaping (ours)", "Health-aware A*", "Shiro 2022",
                "Keszocze 2017", "A*", "Elfar 2023 (deep RL, rebuilt)"]
SHORT = {"Health- and velocity-aware reshaping (ours)": "HV reshaping (ours)",
         "Health-aware A*": "Health-aware \\Astar{}", "Shiro 2022": "Shiro et al.\\ \\cite{shiro2022shape}",
         "Keszocze 2017": "Keszocze et al.\\ \\cite{keszocze2017exact}", "A*": "\\Astar{}",
         "Elfar 2023 (deep RL, rebuilt)": "Elfar et al.\\ \\cite{elfar2023drl}$^\\dagger$",
         "Joint planning (ours)": "Joint planning (ours)", "Sequential reshaping (ours)": "Seq.\\ reshaping (ours)",
         "Health-aware A* (sequential)": "Seq.\\ health-aware \\Astar{}",
         "Shiro 2022 (sequential)": "Seq.\\ Shiro et al.",
         "Liang 2021 (multi-agent RL, rebuilt)": "Liang et al.\\ \\cite{liang2021parallel}$^\\dagger$"}


def board(track, ref, slack, tier_rule="best"):
    data = scoring.load(os.path.join(PUB, f"{track}_long.csv"))
    tiers = None
    if tier_rule == "median":
        tiers = {}
        for s, routers in data.items():
            on = np.median([scoring.on_time(d, slack).mean() for d in routers.values()])
            ev = np.median([scoring.eventual(d).mean() for d in routers.values()])
            tiers[s] = ("easy" if on >= 0.85 else "medium" if on >= 0.40 else "hard" if on >= 0.10
                        else "stress" if ev >= 0.50 else "excluded")
    ref_name, tiers, per, b = scoring.score(data, ref, slack, tiers=tiers)
    return {r["router"]: r for r in b}, tiers, per, data


def pct(x):
    return "--" if x is None else f"{100 * x:.1f}"


def ci(v):
    return "--" if v is None else f"{100 * v[0]:+.1f}"


def main():
    os.makedirs(TAB, exist_ok=True)
    os.makedirs(FIG, exist_ok=True)
    macros = {}

    # ---------------------------------------------------------- single-droplet board (2:1, v1.0)
    tracks = ["V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"]
    B = {t: board(t, REF1, 1.5)[0] for t in tracks}
    lines = [r"\begin{table*}[t]", r"\centering",
             r"\caption{Single-droplet tracks with the realistic droplet (12 electrodes, shape-dependent speed, 2:1 shapes). "
             r"Headline: mean on-time success (\%) over the medium and hard settings, deadline $1.5T$; in brackets the difference "
             r"to health-aware \Astar{} in points, all 95\% paired bootstrap intervals exclude 0 unless marked $^\circ$. "
             r"Time: geometric mean of the routing time relative to health-aware \Astar{} on tasks both solved. "
             r"$^\dagger$Rebuilt and retrained here, a lower bound for the published method.}",
             r"\label{tab:board}", r"\setlength{\tabcolsep}{4pt}",
             r"\begin{tabular}{l" + "rr" * len(tracks) + "}", r"\toprule",
             " & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{t}}}" for t in tracks) + r" \\",
             " ".join(rf"\cmidrule(lr){{{2 + 2 * i}-{3 + 2 * i}}}" for i in range(len(tracks))),
             "Router & " + " & ".join(["on time (pts)", "time"] * len(tracks)) + r" \\", r"\midrule"]
    for n in SINGLE_ORDER:
        cells = []
        for t in tracks:
            r = B[t][n]
            v = r["headline_on_time_vs_ref"]
            mark = "" if n == REF1 or (v[1] > 0 or v[2] < 0) else "$^\\circ$"
            cells.append(f"{pct(r['headline_on_time'])} ({ci(v) if n != REF1 else 'ref'}){mark}")
            cells.append(f"{r['time_ratio_vs_ref'][0]:.2f}")
        lines.append(SHORT[n] + " & " + " & ".join(cells) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}"]

    # multi-droplet board
    Bm, tiers_m, _, _ = board("M", "Joint planning (ours)", 2.0)
    order_m = ["Joint planning (ours)", "Sequential reshaping (ours)", "Health-aware A* (sequential)",
               "Shiro 2022 (sequential)", "Liang 2021 (multi-agent RL, rebuilt)"]
    lines += ["", r"\begin{table}[t]", r"\centering",
              r"\caption{Track M (2 and 3 droplets, 30$\times$30 chip, 16 settings, 200 tasks each), deadline $2T$. Headline over "
              r"the medium and hard settings; difference to joint planning in points (95\% bootstrap interval); stress: eventual "
              r"success where no router meets the deadline. $^\dagger$Rebuilt.}",
              r"\label{tab:multi}", r"\setlength{\tabcolsep}{2pt}\footnotesize",
              r"\begin{tabular}{lrrr}", r"\toprule", r"Router & headline & vs joint (95\% CI) & stress ev. \\", r"\midrule"]
    for n in order_m:
        r = Bm[n]
        v = r["headline_on_time_vs_ref"]
        lines.append(f"{SHORT[n]} & {pct(r['headline_on_time'])} & "
                     f"{'ref' if n == order_m[0] else f'{100*v[0]:+.1f} [{100*v[1]:+.1f}, {100*v[2]:+.1f}]'} & "
                     f"{pct(r['stress_eventual'])} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    open(os.path.join(TAB, "board.tex"), "w").write("\n".join(lines) + "\n")

    # ---------------------------------------------------------- aspect-ratio table (3:1 legacy vs 2:1)
    pairs = [("blockage-soft", "V-soft", "soft"), ("blockage-hard", "V-hard", "walls"),
             ("blockage-soft-elfar", "V-soft-elfar", "soft, frontier"), ("blockage-hard-elfar", "V-hard-elfar", "walls, frontier")]
    rows = [r"\begin{table}[t]", r"\centering",
            r"\caption{Lead of each shape-changing router over health-aware \Astar{} (headline points, 95\% bootstrap interval) "
            r"with the legacy 3:1 shape library and with Elfar et al.'s 2:1 limit, on the same tasks.}",
            r"\label{tab:aspect}", r"\setlength{\tabcolsep}{3pt}",
            r"\begin{tabular}{llrr}", r"\toprule", r"Chip & Router & 3:1 & 2:1 \\", r"\midrule"]
    for old, new, label in pairs:
        b3, b2 = board(old, REF1, 1.5)[0], board(new, REF1, 1.5)[0]
        for n, nm in [("Health- and velocity-aware reshaping (ours)", "HV reshaping"), ("Shiro 2022", "Shiro et al.")]:
            v3, v2 = b3[n]["headline_on_time_vs_ref"], b2[n]["headline_on_time_vs_ref"]
            rows.append(f"{label if nm == 'HV reshaping' else ''} & {nm} & {100*v3[0]:+.1f} [{100*v3[1]:+.1f}, {100*v3[2]:+.1f}] & "
                        f"{100*v2[0]:+.1f} [{100*v2[1]:+.1f}, {100*v2[2]:+.1f}] \\\\")
        if old == "blockage-soft":
            macros["GainRthree"] = f"{100 * v3[0]:.1f}" if False else None
    rows += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    open(os.path.join(TAB, "aspect.tex"), "w").write("\n".join(rows) + "\n")

    b3s, b2s = board("blockage-soft", REF1, 1.5)[0], board("V-soft", REF1, 1.5)[0]
    hv = "Health- and velocity-aware reshaping (ours)"
    macros["GainRthree"] = f"{100 * b3s[hv]['headline_on_time_vs_ref'][0]:.1f}"
    macros["GainRtwo"] = f"{100 * b2s[hv]['headline_on_time_vs_ref'][0]:.1f}"
    b3h, b2h = board("blockage-hard", REF1, 1.5)[0], board("V-hard", REF1, 1.5)[0]
    macros["GainHardThree"] = f"{100 * b3h[hv]['headline_on_time_vs_ref'][0]:.1f}"
    macros["GainHardTwo"] = f"{100 * b2h[hv]['headline_on_time_vs_ref'][0]:.1f}"
    macros["GainJoint"] = f"{-100 * Bm['Sequential reshaping (ours)']['headline_on_time_vs_ref'][0]:.1f}"
    macros["GainJointAstar"] = f"{-100 * Bm['Health-aware A* (sequential)']['headline_on_time_vs_ref'][0]:.1f}"
    macros["LiangHeadline"] = f"{100 * Bm['Liang 2021 (multi-agent RL, rebuilt)']['headline_on_time']:.1f}\\%"
    macros["LiangStress"] = f"{100 * Bm['Liang 2021 (multi-agent RL, rebuilt)']['stress_eventual']:.1f}\\%"
    macros["JointHeadline"] = f"{100 * Bm['Joint planning (ours)']['headline_on_time']:.1f}\\%"
    macros["NTracks"] = "ten"
    hvA = {"V-soft": "mean", "V-soft-elfar": "front"}
    for t, k in hvA.items():
        macros[f"ElfarStress{k.capitalize()}"] = f"{100 * B[t]['Elfar 2023 (deep RL, rebuilt)']['stress_eventual']:.1f}\\%"
        macros[f"AstarStress{k.capitalize()}"] = f"{100 * B[t]['A*']['stress_eventual']:.1f}\\%"
    macros["ShiroHard"] = f"{100 * B['V-hard']['Shiro 2022']['headline_on_time_vs_ref'][0]:+.1f}"
    macros["ShiroSoft"] = f"{100 * B['V-soft']['Shiro 2022']['headline_on_time_vs_ref'][0]:+.1f}"

    # tier-rule robustness: does the router order change with the median rule?
    same = []
    for t in tracks:
        order_b = [n for n, _ in sorted(board(t, REF1, 1.5)[0].items(), key=lambda kv: -(kv[1]["headline_on_time"] or 0))]
        order_m_ = [n for n, _ in sorted(board(t, REF1, 1.5, "median")[0].items(), key=lambda kv: -(kv[1]["headline_on_time"] or 0))]
        same.append(order_b == order_m_)
        print(t, "order same under median tiers:", order_b == order_m_, order_b, order_m_)
    macros["TierRobust"] = f"{sum(same)} of {len(same)}"

    # ---------------------------------------------------------- sequence tracks: bioassays and lifetime
    rows = [r"\begin{table}[t]", r"\centering",
            r"\caption{Sequence tracks with the published routers: each bioassay is run again and again on one chip that wears "
            r"(Elfar et al.'s model; 5 chips), each lifetime chip runs 1,000 jobs between 6 sites (10 chips). On time: share of runs "
            r"or jobs within $1.5T$; first failure: runs or jobs before the first late one; difference to health-aware \Astar{} with "
            r"95\% paired bootstrap intervals over chips.}",
            r"\label{tab:assay}", r"\setlength{\tabcolsep}{2.5pt}",
            r"\begin{tabular}{llrr}", r"\toprule", r"Track & Router & on time (pts) & first failure \\", r"\midrule"]
    for track, label in [("A-pcr", "A, PCR"), ("A-invitro", "A, in-vitro"), ("A-protein", "A, protein"),
                         ("L-simple", "L, simple wear"), ("L-elfar", "L, Elfar wear")]:
        p = os.path.join(PUB, f"{track}_jobs.csv")
        if not os.path.exists(p):
            continue
        data = seq_scoring.load(p)
        ref, per, pooled = seq_scoring.score(data, REF1)
        P = {r["router"]: r for r in pooled}
        first = True
        for n in SINGLE_ORDER:
            if n not in P or n == "Keszocze 2017" and track.startswith("A"):
                continue
            r = P[n]
            a, b = r["on_time_vs_ref"], r["first_fail_vs_ref"]
            rows.append(f"{label if first else ''} & {SHORT[n]} & {100 * r['on_time']:.1f} "
                        f"({'ref' if n == REF1 else f'{100 * a[0]:+.1f}'}) & {r['first_fail']:.1f} \\\\")
            first = False
        rows.append(r"\addlinespace")
    rows += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
    open(os.path.join(TAB, "assay.tex"), "w").write("\n".join(rows) + "\n")

    # ---------------------------------------------------------- figure: on time vs blockage, V-soft
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    data = scoring.load(os.path.join(PUB, "V-soft_long.csv"))
    levels = sorted(data)
    fig, ax = plt.subplots(figsize=(3.4, 2.3))
    styles = {"Health- and velocity-aware reshaping (ours)": ("#1b5e20", "o", "-"), "Health-aware A*": ("#1565c0", "s", "-"),
              "Shiro 2022": ("#ef6c00", "^", "--"), "A*": ("#616161", "v", ":"),
              "Elfar 2023 (deep RL, rebuilt)": ("#ad1457", "D", "-.")}
    labels = {"Health- and velocity-aware reshaping (ours)": "HV reshaping (ours)", "Health-aware A*": "Health-aware A*",
              "Shiro 2022": "Shiro 2022", "A*": "A* = Keszocze 2017", "Elfar 2023 (deep RL, rebuilt)": "Elfar 2023 (rebuilt)"}
    x = [100 * float(s[1:]) for s in levels]
    for n, (c, m, ls) in styles.items():
        y = [100 * scoring.on_time(data[s][n], 1.5).mean() for s in levels]
        ax.plot(x, y, color=c, marker=m, ls=ls, ms=3.5, lw=1.2, label=labels[n])
    ax.set_xlabel("Blocked electrodes (%)", fontsize=8)
    ax.set_ylabel("On time (%)", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.grid(alpha=0.3, lw=0.5)
    ax.legend(fontsize=6.5, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "blockage_v_soft.pdf"))

    with open(os.path.join(HERE, "numbers.tex"), "w") as f:
        f.write("% generated by make_tables.py from results/published_v1\n")
        for k, v in macros.items():
            if v is not None:
                f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
    print(macros)


if __name__ == "__main__":
    main()
