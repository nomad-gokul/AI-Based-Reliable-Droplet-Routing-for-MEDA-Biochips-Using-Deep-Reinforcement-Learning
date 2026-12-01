"""Summarise Experiment 18 runs: mean over chips with a 95% bootstrap interval of
each method's gap to 'counts' (paired by chip).  python experiments/exp18_summary.py"""
import collections, glob, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "results", "hidden_defects")
ORDER = ["oracle", "elfar", "counts", "blacklist", "ours"]
lines = ["# Experiment 18 summary (on-time = job delivered within 1.5x its shortest time)", ""]
for d in sorted(glob.glob(os.path.join(ROOT, "*", "runs.jsonl"))):
    tag = os.path.basename(os.path.dirname(d))
    if tag.startswith("pilot") or tag.startswith("f0_"):
        continue
    rs = [json.loads(l) for l in open(d)]
    by = collections.defaultdict(dict)
    for r in rs:
        by[r["policy"]][r["chip"]] = r
    lines += [f"## {tag}", "", "| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |",
              "|---|---|---|---|---|---|---|---|---|"]
    rng = np.random.default_rng(0)
    for p in ORDER:
        if p not in by:
            continue
        v = list(by[p].values())
        m = lambda k: np.mean([x[k] for x in v])
        gap = ""
        if "counts" in by and p != "counts":
            ch = sorted(set(by[p]) & set(by["counts"]))
            dlt = np.array([by[p][c]["met"] - by["counts"][c]["met"] for c in ch])
            bs = [rng.choice(dlt, len(dlt)).mean() for _ in range(2000)]
            gap = f"{dlt.mean()*100:+.1f} pts ({np.percentile(bs,2.5)*100:+.1f}, {np.percentile(bs,97.5)*100:+.1f})"
        lines.append(f"| {p} | {len(v)} | {m('met'):.1%} | {m('met_first'):.1%} | {m('met_last'):.1%} | {gap} | "
                     f"{m('flagged'):.1f} | {m('true_pos'):.1f} | {m('hidden_used'):.1f} |")
    lines.append("")
open(os.path.join(ROOT, "SUMMARY.md"), "w").write("\n".join(lines))
print("\n".join(lines))
