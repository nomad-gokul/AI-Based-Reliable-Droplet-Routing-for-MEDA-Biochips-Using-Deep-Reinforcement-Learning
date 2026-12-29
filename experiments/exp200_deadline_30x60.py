"""
Experiment 200: does the lead depend on the deadline on the fabricated chip's 30 x 60 shape and under Shiro et al.'s
diagonal rule? Rescores the stored per-task results of Exps 182 and 190 (results/chip_size/<track>_{rc,ds}_long.csv)
with slacks 1.25, 1.5, 2 and 3 (on time = delivered and t <= ceil(s T)), tiers recomputed at each slack as in Exp 36
(reference health-aware A*). Reports ours and the best other planner on the headline (medium + hard) and over all
settings, and ours minus the best other with a 95 % paired bootstrap CI on the headline.

    python experiments/exp200_deadline_30x60.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring                                      # noqa: E402

CS = os.path.join(ROOT, "results", "chip_size")
OUT = os.path.join(ROOT, "results", "deadline_sensitivity")
SLACKS = (1.25, 1.5, 2.0, 3.0)
OURS, REF = "Health- and velocity-aware reshaping (ours)", "Health-aware A*"
TRACKS = [(f"V-{b}-30x60", "rc") for b in ("soft", "hard", "soft-elfar", "hard-elfar")] + \
         [(f"V-{b}-ds", "ds") for b in ("soft", "hard", "soft-elfar", "hard-elfar")]


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 200: deadline sensitivity on the 30 x 60 chip and under Shiro et al.'s diagonal rule", "",
          "Headline = mean on-time over the medium and hard settings at that slack; all = over all settings.", "",
          "| board | slack | ours, headline | best other, headline | ours minus best other (95 % CI) | ours, all | best other, all |",
          "|---|---|---|---|---|---|---|"]
    for track, sfx in TRACKS:
        data = scoring.load(os.path.join(CS, f"{track}_{sfx}_long.csv"))
        names = sorted(next(iter(data.values())))
        for s in SLACKS:
            tiers = scoring.tiers_from_results(data, s)
            S = [st for st in sorted(data) if tiers[st] in scoring.HEADLINE_TIERS]
            if not S:
                md.append(f"| {track} | {s:g}x | no medium or hard setting |  |  |  |  |")
                continue
            head = {n: float(np.mean([scoring.on_time(data[st][n], s).mean() for st in S])) for n in names}
            allm = {n: float(np.mean([scoring.on_time(data[st][n], s).mean() for st in data])) for n in names}
            best = max((n for n in names if n != OURS), key=lambda n: head[n])
            bestall = max((n for n in names if n != OURS), key=lambda n: allm[n])
            A = [scoring.on_time(data[st][OURS], s).astype(float) for st in S]
            B = [scoring.on_time(data[st][best], s).astype(float) for st in S]
            boots = []
            for _ in range(2000):
                d = []
                for a, b in zip(A, B):
                    i = rng.integers(0, len(a), len(a))
                    d.append(a[i].mean() - b[i].mean())
                boots.append(np.mean(d))
            lo, hi = np.percentile(boots, [2.5, 97.5])
            md.append(f"| {track} | {s:g}x | {100 * head[OURS]:.1f} % | {best}: {100 * head[best]:.1f} % | "
                      f"{100 * (head[OURS] - head[best]):+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] | "
                      f"{100 * allm[OURS]:.1f} % | {bestall}: {100 * allm[bestall]:.1f} % |")
    open(os.path.join(OUT, "SUMMARY_30x60_ds.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
