"""
Experiment 136: how much chip life would a spare position per site give? the L-elfar chips (10), 1,000 jobs (the
track's jobs, executor numbers and wear). Each of the six sites gets a second footprint right next to it (the first of right, left, below,
above, by one footprint, that stays on the chip and overlaps no other site's footprints).
Before each job the controller picks, for the start and for the goal, the footprint with the higher sensed mean
health (the track's 3-bit reading). Deadline 1.5 x the least time of the chosen pair, as the scorer. Compared with
the fixed sites (which must reproduce the stored L-elfar result), for ours and health-aware A*.

    python experiments/exp136_spare_sites.py [track]   (default L-elfar)
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.api import run_task                                # noqa: E402
from medabench.registry import get_router                         # noqa: E402
from medabench.tracks import SLACK, get_track, make_lifetime      # noqa: E402
from medaroute.shapes import plan                                 # noqa: E402

OUT = os.path.join(ROOT, "results", "chip_death")
TRACK = sys.argv[1] if len(sys.argv) > 1 else "L-elfar"
CHIPS = get_track(TRACK).chips           # the track's 10 chip ids


def chip_run(rname, c, spare):
    track = get_track(TRACK)
    router = get_router(rname)
    W, ports, order, base, rng, _ = make_lifetime(track, c)
    router.reset(track.name, c)
    N = W.health.shape[0]
    hh, ww = W.chip.shapes[base]
    cand = [[p] for p in ports]
    if spare:
        taken = list(ports)
        clash = lambda a, b: abs(a[0] - b[0]) < hh and abs(a[1] - b[1]) < ww
        for k, (y, x) in enumerate(ports):
            for alt in ((y, x + ww), (y, x - ww), (y + hh, x), (y - hh, x)):
                if 0 <= alt[0] <= N - hh and 0 <= alt[1] <= N - ww and not any(clash(alt, t) for t in taken):
                    cand[k].append(alt)
                    taken.append(alt)
                    break
    q = 2 ** track.bits

    def sensed(p):
        y, x = p
        return float((np.floor(W.health[y:y + hh, x:x + ww] * q) / q).mean())

    succ = []
    for i, j in order:
        s = (*max(cand[i], key=sensed), base)
        g = (*max(cand[j], key=sensed), base)
        ref = plan(W.chip, s, g, "time", True)
        T = sum(d for _, d, _ in ref) if ref else 1
        r = run_task(router, W.chip, s, g, math.ceil(SLACK * T), rng, wear=W.wear)
        W.refresh()
        succ.append(r.success)
    return np.array(succ, float)


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(r, c, sp) for r in ("hv-reshaping", "health-astar") for sp in (False, True) for c in CHIPS]
    with Pool(4) as pool:
        res = pool.starmap(chip_run, jobs)
    R = {(r, sp): np.array([x for (r2, c, sp2), x in zip(jobs, res) if r2 == r and sp2 == sp])
         for r in ("hv-reshaping", "health-astar") for sp in (False, True)}
    stored = {r: np.load(os.path.join(ROOT, "results", "benchmark", TRACK, r + ".npz"))["success"]
              for r in ("hv-reshaping", "health-astar")}
    md = [f"# Experiment 136: a spare position per site ({TRACK}, 10 chips x 1,000 jobs)", "",
          "| router | sites | success | successful jobs per chip | last success (mean) | equals stored result |",
          "|---|---|---|---|---|---|"]
    for (r, sp), X in R.items():
        last = np.mean([np.nonzero(x)[0].max() + 1 if x.any() else 0 for x in X])
        eq = "" if sp else str(np.array_equal(X.astype(bool), stored[r].astype(bool)))
        md.append(f"| {r} | {'two per site' if sp else 'fixed'} | {100 * X.mean():.1f} % | {X.sum(1).mean():.0f} | "
                  f"{last:.0f} | {eq} |")
    g = np.random.default_rng(0)
    for r in ("hv-reshaping", "health-astar"):
        d = R[(r, True)].sum(1) / R[(r, False)].sum(1)
        b = [d[g.integers(0, len(d), len(d))].mean() for _ in range(5000)]
        md.append(f"\n{r}: successful jobs with spare sites / fixed sites = x {d.mean():.2f} "
                  f"[{np.percentile(b, 2.5):.2f}, {np.percentile(b, 97.5):.2f}], higher on {int((d > 1).sum())}/10 chips")
    d = R[("hv-reshaping", True)].sum(1) - R[("health-astar", True)].sum(1)
    md.append(f"ours minus health-aware A*, both with spare sites: {d.mean():+.0f} successful jobs per chip, "
              f"ahead on {int((d > 0).sum())}/10 chips")
    open(os.path.join(OUT, f"SUMMARY_spare_{TRACK}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
