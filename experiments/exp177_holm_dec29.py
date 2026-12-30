"""
Experiment 177: Holm correction for the "ours beats X" claims added after Exp 169: self-calibration against ours under
four other wear settings with the sensor 0.25 low (Exp 172) and after a sudden fault (Exp 173, window 500); ours
against health-aware A* over chip life with a wrong move model (Exp 175); ours against the four other planners on the
four single-droplet boards with a wrong move model (Exp 176), and the same under the mean-health model (Exp 178:
four boards and chip life on L-simple) and with several droplets (Exp 180: joint planning against the three
sequential routers on M-hard-r-m07/-m15, all settings, 2 x deadline), and on the fabricated chip's 30 x 60 shape (Exp 182: ours against the four other planners on
four boards; Exp 183: ours against the three others over chip life on L-simple-30x60 and L-elfar-30x60;
Exp 184: joint planning against the three sequential routers on M-hard-r-30x60; Exp 187: ours against health-aware A* in bioassay chip
life, runs before the first late run, on A-*-30x60;
Exp 188: self-calibration against ours on A-*-30x60-bm25, runs; Exp 189: joint planning against the three sequential routers on M-hard-r-elfar-30x60; Exp 190: ours against the other planners under Shiro et al.'s diagonal rule, four
boards and chip life; Exp 193: ours against Shiro 2022 on the bioassays at 30 x 60 with that rule, runs; Exp 198: self-calibration against
ours on L-elfar-ds-bm25; Exp 199: self-calibration, window 500, against ours on L-elfar-30x60-step; Exp 202: ours against health-aware A* with
sensor-missed defects on the two Elfar-model 30 x 60 boards and over chip life; Exp 203: ours against the four other
planners on the fresh 30 x 60 task sets; Exp 204: joint planning against the three sequential routers on the fresh
M-hard-r-30x60 set; Exp 209: the same on M-hard-r-ds, Shiro et al.'s diagonal rule; Exp 210: ours against the four other planners with
2 x 2 fault clusters, on 30 x 30 and, Exp 211, on 30 x 60; Exp 212: 4 x 4 clusters; Exp 214: joint planning against the sequential routers on M-hard-r-c2; Exp 220: the two realistic boards; Exp 221: chip life on L-elfar-real; Exp 222: joint planning on M-hard-r-real; Exp 224: self-calibration on L-elfar-real-bm25; Exp 228: self-calibration on A-pcr-real-bm25; Exp 229: on L-elfar-real-step; Exp 230: the realistic boards' fresh task sets; Exp 237: the realistic boards, frozen and fresh, at 1.25, 2 and 3 T; Exp 241: chip life on ten fresh realistic chips; Exp 242: joint planning on the fresh M-hard-r-real-alt1; Exp 243: the realistic boards with a 1-bit sensor; Exp 244: realistic chip life with faster wear; Exp 245: ours against a stand-in for Elfar et al.'s synthesis objective with morphing; Exp 246: the same on the bioassays, runs; Exp 247: the stand-in with ties broken by time; Exp 253: the realistic boards with a 20-electrode droplet; Exp 254: joint planning against its cycle-cost stand-in; Exp 257: the realistic boards with a noisy sensor; Exp 258: the realistic options under the mean-health model; Exp 259: realistic chip life under that model; Exp 260: joint planning on M-hard-r-real-mh; Exp 261: the stand-in for Elfar et al.'s objective on the mean-health realistic tracks; Exp 262: the realistic bioassays under the mean-health model; Exp 263: the ties-by-time stand-in on them; Exp 266: min expected cycles plus lambda x time; Exp 269: the same over chip life; Exp 271: joint planning with a 5-node CBS limit on the realistic board; Exp 272: the realistic boards with shapes up to 3:1; Exp 273: four droplets on the realistic board; Exp 274: five and six; Exp 283: the step cost inside the multi-droplet planner; Exp 284: the multi-droplet lead at 1.5 and 3 T; Exp 285: four to six droplets under the mean-health model; Exp 286: on a fresh task set; Exp 287: with a 1-bit sensor; Exp 290: the realistic boards with cheaper and dearer reshapes; Exp 291: with a weaker shape-speed link; Exp 292: several droplets with it; Exp 293: chip life with it; Exp 296: the bioassays with it; Exp 297: chip life with a stronger link). Exp 100's one-sided shifted bootstrap.

    python experiments/exp177_holm_dec29.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp100_holm as e100                                         # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "holm")
OURS = "Health- and velocity-aware reshaping (ours)"


def life(t, r):
    return np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1)


def main():
    rng = np.random.default_rng(0)
    claims = []
    for t in ("L-elfar-w05-bm25", "L-elfar-w2-bm25", "L-elfar-t35-bm25", "L-elfar-t79-bm25"):
        claims.append((t, "ours (calibrated beats it)", *e100.pvalue([(life(t, "hv-calibrated-chip"), life(t, "hv-reshaping"))], rng)))
    claims.append(("L-elfar-30x60-bm25", "ours (calibrated, window 500; Exp 185)",
                   *e100.pvalue([(life("L-elfar-30x60-bm25", "hv-calibrated-chip-w500-e8"), life("L-elfar-30x60-bm25", "hv-reshaping"))], rng)))
    claims.append(("L-elfar-step", "ours (calibrated, window 500)",
                   *e100.pvalue([(life("L-elfar-step", "hv-calibrated-chip-w500-e8"), life("L-elfar-step", "hv-reshaping"))], rng)))
    for r, lab in (("health-astar", "health-aware A*"), ("shiro2022", "Shiro 2022")):              # Exp 221
        claims.append(("L-elfar-real", lab, *e100.pvalue([(life("L-elfar-real", "hv-reshaping"), life("L-elfar-real", r))], rng)))
    for t in ("L-elfar-real-alt1", "L-elfar-real-w05", "L-elfar-real-w03", "L-simple-real",
              "L-elfar-real-o6", "L-simple-real-o6", "L-elfar-real-s1"):                 # Exps 241, 244, 259, 293, 297
        for r, lab in (("health-astar", "health-aware A*"), ("shiro2022", "Shiro 2022"), ("astar", "A*")):
            claims.append((t, lab, *e100.pvalue([(life(t, "hv-reshaping"), life(t, r))], rng)))
    for t in ("L-elfar-ds-bm25", "L-elfar-30x60-step", "L-elfar-real-bm25", "L-elfar-real-step"):  # Exps 198, 199, 224, 229
        claims.append((t, "ours (calibrated, window 500)",
                       *e100.pvalue([(life(t, "hv-calibrated-chip-w500-e8"), life(t, "hv-reshaping"))], rng)))
    claims.append(("L-elfar-30x60-h03", "health-aware A*",                                   # Exp 202
                   *e100.pvalue([(life("L-elfar-30x60-h03", "hv-reshaping"), life("L-elfar-30x60-h03", "health-astar"))], rng)))
    for b in ("V-soft-elfar-30x60", "V-hard-elfar-30x60"):
        SH = os.path.join(ROOT, "results", "stale_health")
        tiers = scoring.tiers_from_results(scoring.load(os.path.join(SH, f"{b}_long.csv")), 1.5)
        data = scoring.load(os.path.join(SH, f"{b}-h03_hid_long.csv"))
        S = [x for x in sorted(data) if tiers[x] in scoring.HEADLINE_TIERS]
        claims.append((f"{b}-h03", "Health-aware A*", *e100.pvalue([(scoring.on_time(data[x][OURS], 1.5),
                                                                    scoring.on_time(data[x]["Health-aware A*"], 1.5)) for x in S], rng)))
    rb = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in                    # Exp 228 (PCR only:
                       np.load(os.path.join(RES, "A-pcr-real-bm25", f"{r}.npz"))["success"].astype(bool)], float)
          for r in ("hv-reshaping", "hv-calibrated-chip-w500-e8")}                              # the low sensor costs
    claims.append(("A-pcr-real-bm25", "ours (calibrated beats it; runs)",                       # nothing on the others)
                   *e100.pvalue([(rb["hv-calibrated-chip-w500-e8"], rb["hv-reshaping"])], rng)))
    for t in ("L-elfar-m07", "L-elfar-m15", "L-simple-m07", "L-simple-m15"):
        claims.append((t, "health-aware A*", *e100.pvalue([(life(t, "hv-reshaping"), life(t, "health-astar"))], rng)))
    for b in ("V-soft-elfar", "V-hard-elfar", "V-soft", "V-hard"):
        for sfx in ("m07", "m15", "30x60", "ds", "30x60-alt1", "c2", "30x60-c2", "c4", "real", "real-alt1"):
            if sfx.startswith("real") and "elfar" not in b:
                continue
            tr = f"{b}-{sfx}"
            f = {"30x60": os.path.join(ROOT, "results", "chip_size", f"{tr}_rc_long.csv"),
                 "c2": os.path.join(ROOT, "results", "clusters", f"{tr}_long.csv"),
                 "30x60-c2": os.path.join(ROOT, "results", "clusters", f"{tr}_long.csv"),
                 "c4": os.path.join(ROOT, "results", "clusters", f"{tr}_long.csv"),
                 "real": os.path.join(ROOT, "results", "realistic", f"{tr}_long.csv"),
                 "real-alt1": os.path.join(ROOT, "results", "fresh_task_sets", f"{tr}_long.csv"),
                 "30x60-alt1": os.path.join(ROOT, "results", "fresh_task_sets", f"{tr}_long.csv"),
                 "ds": os.path.join(ROOT, "results", "chip_size", f"{tr}_ds_long.csv")}.get(
                sfx, os.path.join(ROOT, "results", "stale_health", f"{tr}_mm_long.csv"))
            data = scoring.load(f)
            tiers = scoring.tiers_from_results(data, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            for o in sorted({r for s in S for r in data[s]} - {OURS}):
                claims.append((tr, o, *e100.pvalue([(scoring.on_time(data[s][OURS], 1.5),
                                                     scoring.on_time(data[s][o], 1.5)) for s in S], rng)))
    for t in ("L-simple-30x60", "L-elfar-30x60", "L-simple-ds", "L-elfar-ds"):
        for r, lab in (("health-astar", "health-aware A*"), ("shiro2022", "Shiro 2022"), ("astar", "A*")):
            if os.path.exists(os.path.join(RES, t, f"{r}.npz")):
                claims.append((t, lab, *e100.pvalue([(life(t, "hv-reshaping"), life(t, r))], rng)))
    for a in ("pcr", "invitro", "protein"):
        t = f"A-{a}-30x60"
        runs = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in
                             np.load(os.path.join(RES, t, f"{r}.npz"))["success"].astype(bool)], float)
                for r in ("hv-reshaping", "health-astar")}
        claims.append((t, "health-aware A* (runs)", *e100.pvalue([(runs["hv-reshaping"], runs["health-astar"])], rng)))
        td = f"A-{a}-30x60-ds"
        rd = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in
                           np.load(os.path.join(RES, td, f"{r}.npz"))["success"].astype(bool)], float)
              for r in ("hv-reshaping", "shiro2022")}
        claims.append((td, "Shiro 2022 (runs)", *e100.pvalue([(rd["hv-reshaping"], rd["shiro2022"])], rng)))
        tb = f"A-{a}-30x60-bm25"
        rb = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in
                           np.load(os.path.join(RES, tb, f"{r}.npz"))["success"].astype(bool)], float)
              for r in ("hv-reshaping", "hv-calibrated-chip-w500-e8")}
        claims.append((tb, "ours (calibrated beats it; runs)",
                       *e100.pvalue([(rb["hv-calibrated-chip-w500-e8"], rb["hv-reshaping"])], rng)))
    for tr in ("M-hard-r-m07", "M-hard-r-m15", "M-hard-r-30x60", "M-hard-r-elfar-30x60", "M-hard-r-30x60-alt1",
               "M-hard-r-ds", "M-hard-r-c2", "M-hard-r-real", "M-hard-r-real-alt1", "M-hard-r-real-mh"):  # ..., Exp 260
        sfx = "real" if "-real" in tr else "fresh" if "alt1" in tr else "ds" if tr.endswith("-ds") else "c2" if tr.endswith("-c2") else \
            "real" if tr.endswith("-real") else \
            "rc" if "30x60" in tr else "mm"
        data = scoring.load(os.path.join(ROOT, "results", "m_hard", f"{tr}_{sfx}_long.csv"))
        for o in ("Sequential reshaping (ours)", "Shiro 2022 (sequential)", "Health-aware A* (sequential)"):
            claims.append((tr, o, *e100.pvalue([(scoring.on_time(data[s]["Joint planning (ours)"], 2.0),
                                                 scoring.on_time(data[s][o], 2.0)) for s in sorted(data)], rng)))
    for tr, f in (("V-soft-elfar-real", "realistic"), ("V-hard-elfar-real", "realistic"),        # Exp 237: other deadlines
                  ("V-soft-elfar-real-alt1", "fresh_task_sets"), ("V-hard-elfar-real-alt1", "fresh_task_sets")):
        data = scoring.load(os.path.join(ROOT, "results", f, f"{tr}_long.csv"))
        for sl in (1.25, 2.0, 3.0):
            tiers = scoring.tiers_from_results(data, sl)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            for o in sorted({r for s in S for r in data[s]} - {OURS}):
                claims.append((f"{tr} @ {sl:g} T", o, *e100.pvalue([(scoring.on_time(data[s][OURS], sl),
                                                                    scoring.on_time(data[s][o], sl)) for s in S], rng)))
    for tr in ("V-soft-elfar-real-b1", "V-hard-elfar-real-b1"):                                   # Exp 243: 1-bit sensor
        data = scoring.load(os.path.join(ROOT, "results", "realistic", f"{tr}_b1_long.csv"))
        five = {k: {n: v for n, v in data[k].items() if n != "ours, bin midpoint"} for k in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
        for o in sorted(set(five[S[0]]) - {OURS}):
            claims.append((tr, o, *e100.pvalue([(scoring.on_time(data[k][OURS], 1.5), scoring.on_time(data[k][o], 1.5))
                                                for k in S], rng)))
    import exp245_formal_synthesis_objective as e245                                           # Exp 245
    for tr, f in e245.SINGLE:
        fp = os.path.join(e245.A, f)
        if not os.path.exists(fp):
            continue
        data = scoring.load(fp)
        if e245.SYN not in data[next(iter(data))]:
            continue
        five = {k: {n: v for n, v in data[k].items() if n not in e245.ABL} for k in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
        claims.append((tr, "Elfar et al.'s objective with morphing (stand-in)",
                       *e100.pvalue([(scoring.on_time(data[k][OURS], 1.5), scoring.on_time(data[k][e245.SYN], 1.5)) for k in S], rng)))
    for t in e245.LIFE:
        claims.append((t, "Elfar et al.'s objective with morphing (stand-in)",
                       *e100.pvalue([(life(t, "hv-reshaping"), life(t, "abl-health-reshape"))], rng)))
    for td in [f"A-{a}-30x60{x}" for x in ("", "-ds") for a in ("pcr", "invitro", "protein")]:   # Exp 246
        rd = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in
                           np.load(os.path.join(RES, td, f"{r}.npz"))["success"].astype(bool)], float)
              for r in ("hv-reshaping", "abl-health-reshape")}
        claims.append((td, "Elfar et al.'s objective, stand-in (runs)",
                       *e100.pvalue([(rd["hv-reshaping"], rd["abl-health-reshape"])], rng)))
    for tr in ("V-soft-elfar", "V-hard-elfar", "V-soft-elfar-real", "V-hard-elfar-real"):        # Exp 247
        data = scoring.load(os.path.join(ROOT, "results", "ablation", f"{tr}_ties_long.csv"))
        five = {k: {n: v for n, v in data[k].items() if not n.startswith("stand-in")} for k in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
        claims.append((tr, "Elfar et al.'s objective, ties by time (stand-in)",
                       *e100.pvalue([(scoring.on_time(data[k][OURS], 1.5), scoring.on_time(data[k]["stand-in, ties by time"], 1.5))
                                     for k in S], rng)))
    claims.append(("L-elfar-real", "Elfar et al.'s objective, ties by time (stand-in)",
                   *e100.pvalue([(life("L-elfar-real", "hv-reshaping"), life("L-elfar-real", "abl-health-reshape-tb"))], rng)))
    for td in [f"A-{a}-real-o6" for a in ("pcr", "invitro", "protein")]:                         # Exp 296
        rd = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in
                           np.load(os.path.join(RES, td, f"{r}.npz"))["success"].astype(bool)], float)
              for r in ("hv-reshaping", "astar", "health-astar", "shiro2022", "abl-health-reshape")}
        for r in ("astar", "health-astar", "shiro2022", "abl-health-reshape"):
            claims.append((td, f"{r} (runs)", *e100.pvalue([(rd["hv-reshaping"], rd[r])], rng)))
    for td in [f"A-{a}-real-mh" for a in ("pcr", "invitro", "protein")]:                         # Exp 262
        rd = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in
                           np.load(os.path.join(RES, td, f"{r}.npz"))["success"].astype(bool)], float)
              for r in ("hv-reshaping", "astar", "health-astar", "keszocze2017", "shiro2022", "abl-health-reshape")}
        for r in ("astar", "health-astar", "keszocze2017", "shiro2022", "abl-health-reshape"):
            claims.append((td, f"{r} (runs)", *e100.pvalue([(rd["hv-reshaping"], rd[r])], rng)))
    for td in [f"A-{a}-{m}" for a in ("pcr", "invitro", "protein") for m in ("real-mh", "30x60-ds")]:  # Exp 263
        rd = {r: np.array([int(np.argmin(x)) if (~x).any() else len(x) for x in
                           np.load(os.path.join(RES, td, f"{r}.npz"))["success"].astype(bool)], float)
              for r in ("hv-reshaping", "abl-health-reshape-tb")}
        claims.append((td, "Elfar et al.'s objective, ties by time (runs)",
                       *e100.pvalue([(rd["hv-reshaping"], rd["abl-health-reshape-tb"])], rng)))
    for tr in ("V-soft-real", "V-hard-real", "V-soft-elfar-real", "V-hard-elfar-real"):            # Exp 266
        data = scoring.load(os.path.join(ROOT, "results", "ablation", f"{tr}_lin_long.csv"))
        five = {k: {n: v for n, v in data[k].items() if not n.startswith("cycles + ")} for k in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
        for n in sorted(x for x in data[S[0]] if x.startswith("cycles + ")):
            claims.append((tr, n, *e100.pvalue([(scoring.on_time(data[k][OURS], 1.5), scoring.on_time(data[k][n], 1.5))
                                                for k in S], rng)))
    for tr in ("M-hard-r-real", "M-hard-r-real-mh"):                                               # Exp 271
        data = scoring.load(os.path.join(ROOT, "results", "m_hard", f"{tr}_n5_long.csv"))
        for o in ("Sequential reshaping (ours)", "Shiro 2022 (sequential)", "Health-aware A* (sequential)"):
            claims.append((tr, f"{o}, against the 5-node joint plan", *e100.pvalue(
                [(scoring.on_time(data[k]["Joint planning, CBS limit 5"], 2.0), scoring.on_time(data[k][o], 2.0))
                 for k in sorted(data)], rng)))
    data = scoring.load(os.path.join(ROOT, "results", "m_hard", "M-hard-r-real-k4_long.csv"))      # Exp 273
    for o in ("Sequential reshaping (ours)", "Shiro 2022 (sequential)", "Health-aware A* (sequential)"):
        claims.append(("M-hard-r-real-k4", f"{o}, against the 5-node joint plan", *e100.pvalue(
            [(scoring.on_time(data[k]["Joint planning, CBS limit 5"], 2.0), scoring.on_time(data[k][o], 2.0))
             for k in sorted(data)], rng)))
    data = scoring.load(os.path.join(ROOT, "results", "m_hard", "M-hard-r-real-k56_long.csv"))     # Exp 274
    for kk in ("k5", "k6"):
        S = sorted(x for x in data if x.startswith(kk + "_"))
        for o in ("Sequential reshaping (ours)", "Shiro 2022 (sequential)", "Health-aware A* (sequential)"):
            claims.append((f"M-hard-r-real-k56 ({kk[1:]} droplets)", f"{o}, against the 5-node joint plan", *e100.pvalue(
                [(scoring.on_time(data[k]["Joint planning, CBS limit 5"], 2.0), scoring.on_time(data[k][o], 2.0))
                 for k in S], rng)))
    for tr in ("M-hard-r-real", "M-hard-r-real-k4", "M-hard-r-real-k56"):                          # Exp 283
        data = scoring.load(os.path.join(ROOT, "results", "m_hard", f"{tr}_cost_long.csv"))
        for kk in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(kk + "_"))
            for o in ("least time", "min expected cycles"):
                claims.append((f"{tr} ({kk[1:]} droplets)", f"planning in time with the {o} cost", *e100.pvalue(
                    [(scoring.on_time(data[k]["prioritised in space and time"], 2.0), scoring.on_time(data[k][o], 2.0))
                     for k in S], rng)))
    for f in ("M-hard-r-real_n5_long.csv", "M-hard-r-real-k4_long.csv", "M-hard-r-real-k56_long.csv"):  # Exp 284
        data = scoring.load(os.path.join(ROOT, "results", "m_hard", f))
        for kk in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(kk + "_"))
            for sl in (1.5, 3.0):
                for o in ("Sequential reshaping (ours)", "Shiro 2022 (sequential)"):
                    claims.append((f"realistic board, {kk[1:]} droplets, {sl:g} T", f"{o}, against the 5-node joint plan",
                                   *e100.pvalue([(scoring.on_time(data[k]["Joint planning, CBS limit 5"], sl),
                                                  scoring.on_time(data[k][o], sl)) for k in S], rng)))
    for tn in ("M-hard-r-real-mh-k456", "M-hard-r-real-k456-alt1", "M-hard-r-real-b1", "M-hard-r-real-o6"):  # Exps 285-292
        data = scoring.load(os.path.join(ROOT, "results", "m_hard", f"{tn}_long.csv"))
        for kk in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(kk + "_"))
            for o in ("Sequential reshaping (ours)", "Shiro 2022 (sequential)", "Health-aware A* (sequential)"):
                claims.append((f"{tn} ({kk[1:]} droplets)", f"{o}, against planning in time", *e100.pvalue(
                    [(scoring.on_time(data[k]["Planning in time (ours)"], 2.0), scoring.on_time(data[k][o], 2.0)) for k in S], rng)))
    for t in ("L-elfar-real", "L-simple-real"):                                                     # Exp 269
        for k in ("1", "3", "10"):
            claims.append((t, f"cycles + {k} x time (chip life)",
                           *e100.pvalue([(life(t, "hv-reshaping"), life(t, f"abl-health-lin-{k}"))], rng)))
    for tr in ("V-soft-real", "V-hard-real"):                                                       # Exp 261
        data = scoring.load(os.path.join(ROOT, "results", "ablation", f"{tr}_prior_long.csv"))
        five = {k: {n: v for n, v in data[k].items() if not n.startswith("stand-in")} for k in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
        for n in ("stand-in", "stand-in, ties by time"):
            claims.append((tr, f"Elfar et al.'s objective ({n})",
                           *e100.pvalue([(scoring.on_time(data[k][OURS], 1.5), scoring.on_time(data[k][n], 1.5)) for k in S], rng)))
    for r in ("abl-health-reshape", "abl-health-reshape-tb"):
        claims.append(("L-simple-real", f"Elfar et al.'s objective ({r})",
                       *e100.pvalue([(life("L-simple-real", "hv-reshaping"), life("L-simple-real", r))], rng)))
    for tr in ("V-soft-elfar-real-v20", "V-hard-elfar-real-v20", "V-soft-elfar-real-n20", "V-hard-elfar-real-n20",
               "V-soft-real", "V-hard-real", "V-soft-elfar-real-a3", "V-hard-elfar-real-a3",
               "V-soft-elfar-real-r1", "V-hard-elfar-real-r1", "V-soft-elfar-real-r2x", "V-hard-elfar-real-r2x",
               "V-soft-elfar-real-o2", "V-hard-elfar-real-o2", "V-soft-elfar-real-o6", "V-hard-elfar-real-o6"):  # Exps 253-291
        data = scoring.load(os.path.join(ROOT, "results", "realistic", f"{tr}_long.csv"))
        tiers = scoring.tiers_from_results(data, 1.5)
        S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
        for o in sorted(set(data[S[0]]) - {OURS}):
            claims.append((tr, o, *e100.pvalue([(scoring.on_time(data[k][OURS], 1.5), scoring.on_time(data[k][o], 1.5))
                                                for k in S], rng)))
    for tr in ("M-hard-r-real", "M-hard-r-real-alt1"):                                           # Exp 254
        data = scoring.load(os.path.join(ROOT, "results", "m_hard", f"{tr}_cycle_long.csv"))
        claims.append((tr, "joint planning, cycle cost (stand-in)",
                       *e100.pvalue([(scoring.on_time(data[k]["Joint planning (ours)"], 2.0),
                                      scoring.on_time(data[k]["joint planning, cycle cost (stand-in)"], 2.0)) for k in sorted(data)], rng)))
    m = len(claims)
    order = np.argsort([c[3] for c in claims])
    adj, run = np.zeros(m), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * claims[i][3]))
        adj[i] = run
    md = [f"# Experiment 177: Holm over {m} claims added after Exp 169 (Exps 172-297)", "",
          "| setting | ours against | lead | p | Holm p | holds at 0.05 |", "|---|---|---|---|---|---|"]
    for (tr, o, pt, p), q in zip(claims, adj):
        lead = f"{pt:+.1f} runs" if "runs)" in o else f"{100 * pt:+.1f} pts"
        md.append(f"| {tr} | {o} | {lead} | {p:.5f} | {q:.5f} | {'yes' if q < 0.05 else 'no'} |")
    md += ["", f"{int((adj < 0.05).sum())} of {m} hold after Holm at 0.05."]
    open(os.path.join(OUT, "SUMMARY_dec29b.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
