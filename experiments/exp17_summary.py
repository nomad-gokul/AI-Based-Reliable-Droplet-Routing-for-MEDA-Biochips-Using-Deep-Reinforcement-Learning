"""
Summary of Experiment 15 runs: per regime and method, mean over chips of
  * met     share of jobs that met their deadline
  * life    usable life: jobs until the rolling share of deadline-met jobs
            (window 50) first drops below 50%
  * reads   electrode health reads per job
with paired statistics against `--ref` (default: ours): mean difference with a
95% bootstrap CI over chips, and the Wilcoxon signed-rank p-value.

  python experiments/exp15_summary.py                 # every regime in results/sensing
  python experiments/exp15_summary.py --tags dev       # selected regimes
"""
import argparse
import glob
import os

import numpy as np
from scipy.stats import wilcoxon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "results", "sensing")
p = argparse.ArgumentParser()
p.add_argument("--tags", nargs="*")
p.add_argument("--ref", default="ours")
p.add_argument("--window", type=int, default=50)
p.add_argument("--out", default=os.path.join(ROOT, "SUMMARY.md"))
args = p.parse_args()

ORDER = ["oracle", "blind", "counts", "none", "full_step", "full_job", "periodic", "ours",
         "ours_noreshape", "ours_nooutcome", "route_all", "random"]


def life(met, w, level=0.5):
    c = np.concatenate([[0], np.cumsum(met.astype(int))])
    r = (c[w:] - c[:-w]) / w
    below = np.nonzero(r < level)[0]
    return int(below[0] + w) if len(below) else len(met)


def load(tag):
    out = {}
    for f in glob.glob(os.path.join(ROOT, tag, "chip*_*.npz")):
        name = os.path.basename(f)[:-4]
        chip, pol = int(name[4:6]), name[7:]
        z = np.load(f)
        out.setdefault(pol, {})[chip] = {"met": z["met"].mean(), "life": life(z["met"], args.window),
                                         "reads": z["reads"][-1] / len(z["met"]),
                                         "got": z["got"].mean()}
    return out


def boot_ci(d, B=10_000, seed=0):
    rng = np.random.default_rng(seed)
    m = rng.choice(d, (B, len(d))).mean(1)
    return np.quantile(m, [0.025, 0.975])


def fmt_cmp(a, b):
    """a, b: dicts chip -> value; returns 'diff [lo, hi], p' for chips in both."""
    chips = sorted(set(a) & set(b))
    if len(chips) < 3:
        return ""
    d = np.array([b[c] - a[c] for c in chips], float)
    lo, hi = boot_ci(d)
    pv = wilcoxon(d).pvalue if np.any(d != 0) else 1.0
    return f"{d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}], p={pv:.3g}"


tags = args.tags or sorted(os.path.basename(d) for d in glob.glob(os.path.join(ROOT, "*")) if os.path.isdir(d))
lines = ["# Experiment 15: sensing-aware routing, summary", ""]
for tag in tags:
    R = load(tag)
    if not R:
        continue
    lines += [f"## {tag}", "",
              f"| Method | chips | deadline met | usable life (jobs) | reads/job | met: {args.ref} minus method (95% CI, Wilcoxon) | life: {args.ref} minus method |",
              "|---|---:|---:|---:|---:|---|---|"]
    ref = R.get(args.ref, {})
    for pol in ORDER:
        if pol not in R:
            continue
        v = R[pol]
        met = np.mean([x["met"] for x in v.values()])
        lf = np.mean([x["life"] for x in v.values()])
        rd = np.mean([x["reads"] for x in v.values()])
        cm = cl = ""
        if pol != args.ref and ref:
            cm = fmt_cmp({c: x["met"] for c, x in v.items()}, {c: x["met"] for c, x in ref.items()})
            cl = fmt_cmp({c: x["life"] for c, x in v.items()}, {c: x["life"] for c, x in ref.items()})
        lines.append(f"| {pol} | {len(v)} | {met:.3f} | {lf:.0f} | {rd:.0f} | {cm} | {cl} |")
    lines.append("")
open(args.out, "w").write("\n".join(lines))
print("\n".join(lines))
