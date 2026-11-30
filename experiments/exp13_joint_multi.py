"""
Experiment 13 - Joint planning of several shape-changing droplets.

Same tasks as Experiment 12 (identical chips, droplets and random streams).
Compares, with the health- and velocity-aware step cost:
  Sequential (Experiment 12)   one droplet after another, wait and re-plan locally
  Joint (new)                  Conflict-Based Search over space and time for all
                               droplets together, executed with an action
                               dependency graph so the planned order survives
                               failed moves (see medaroute/multi.py)
The summary also shows Experiment 12's health-aware A* and Shiro et al. rows.

  python experiments/exp13_joint_multi.py --droplets 2 --levels 0.1 0.2 0.3 0.4 --tag k2a
  python experiments/exp13_joint_multi.py --summary
Outputs: results/joint_multi/
"""
import argparse, csv, glob, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import ShapeChip, shape_library, plan
from medaroute.multi import sample_task, route_sequential, cbs, execute_joint

p = argparse.ArgumentParser()
p.add_argument("--levels", type=float, nargs="+", default=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
p.add_argument("--droplets", type=int, nargs="+", default=[2, 3])
p.add_argument("--n", type=int, default=200)
p.add_argument("--size", type=int, default=30)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--tag", default="all")
p.add_argument("--summary", action="store_true")
p.add_argument("--out", default=os.path.join(HERE, "..", "results", "joint_multi"))
args = p.parse_args()
os.makedirs(args.out, exist_ok=True)
NO_DEADLINE = 10.0
SHAPES = shape_library(12)
BASE = SHAPES.index((3, 4))
SEQ, JOINT = "Sequential reshaping (Experiment 12)", "Joint planning (new)"


def run():
    rows = []
    for k in args.droplets:
        for b in args.levels:
            res = {SEQ: [], JOINT: []}
            by_cbs, plan_s = 0, []
            for i in range(args.n):
                seed = 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + i      # Experiment 12's tasks
                rng = np.random.default_rng(seed)
                health = np.where(rng.random((args.size, args.size)) < b, 0.0, 1.0)
                chip = ShapeChip(health, SHAPES)
                S, G = sample_task(rng, k, args.size, chip, BASE)
                T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
                t0 = time.time()
                paths, _, ok_cbs = cbs(chip, S, G, "health_time", True)
                plan_s.append(time.time() - t0); by_cbs += ok_cbs
                for name in (SEQ, JOINT):
                    out = {}
                    for tag, sl in (("dl", args.slack), ("nodl", NO_DEADLINE)):
                        budget, r = math.ceil(sl * T), np.random.default_rng(seed + 1)
                        if name == SEQ:
                            out[tag] = route_sequential(chip, S, G, "health_time", True, budget, r)
                        else:
                            out[tag] = execute_joint(chip, S, G, paths, budget, r) if paths else (False, budget)
                    res[name].append(out)
            solved = np.all([[x["nodl"][0] for x in res[m]] for m in res], axis=0)
            for m in res:
                dl = np.array([x["dl"][0] for x in res[m]]); nd = np.array([x["nodl"][0] for x in res[m]])
                tt = np.array([x["nodl"][1] for x in res[m]])
                rows.append({"droplets": k, "blockage": b, "method": m, "n": args.n,
                             "success_deadline": int(dl.sum()), "success_no_deadline": int(nd.sum()),
                             "time_paired": tt[solved].mean() if solved.any() else float("nan"),
                             "n_paired": int(solved.sum()),
                             "solved_by_cbs": by_cbs if m == JOINT else "",
                             "mean_plan_seconds": np.mean(plan_s) if m == JOINT else ""})
                r_ = rows[-1]
                print(f"{k} droplets {b:>4.0%} {m:<38} deadline {r_['success_deadline']:>3}  eventually "
                      f"{r_['success_no_deadline']:>3}  time on same tasks {r_['time_paired']:6.1f} (n={r_['n_paired']})"
                      + (f"  CBS solved {by_cbs}/{args.n}, {np.mean(plan_s):.2f} s/plan" if m == JOINT else ""),
                      flush=True)
    with open(os.path.join(args.out, f"results_{args.tag}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)


def summary():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = []
    for fn in sorted(glob.glob(os.path.join(args.out, "results_*.csv"))):
        rows += list(csv.DictReader(open(fn)))
    exp12 = list(csv.DictReader(open(os.path.join(HERE, "..", "results", "multi_reshaping", "multi_reshaping_results.csv"))))
    keep = ["Health-aware A* (fixed shape)", "Velocity-aware routing [Shiro 2022]"]
    rows += [dict(r, method=r["method"] + " (sequential)") for r in exp12 if r["method"] in keep]
    for r in rows:
        r["droplets"], r["blockage"] = int(r["droplets"]), float(r["blockage"])
        for k_ in ("success_deadline", "success_no_deadline", "n"):
            r[k_] = int(r[k_])
    methods = [m + " (sequential)" for m in keep] + [SEQ, JOINT]
    colors = ["tab:orange", "tab:purple", "tab:red", "tab:green"]
    rows.sort(key=lambda r: (r["droplets"], r["blockage"], methods.index(r["method"])))
    with open(os.path.join(args.out, "joint_multi_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[-1].keys())); w.writeheader(); w.writerows(rows)
    ks = sorted({r["droplets"] for r in rows}); levels = sorted({r["blockage"] for r in rows if r["method"] == JOINT})
    n = rows[0]["n"]
    fig, axes = plt.subplots(len(ks), 2, figsize=(13, 4.3 * len(ks)), squeeze=False)
    for row, k in enumerate(ks):
        for ax, key, sub in zip(axes[row], ["success_deadline", "success_no_deadline"],
                                [f"within the deadline ({args.slack}x)", f"eventually ({NO_DEADLINE:.0f}x)"]):
            width = 0.8 / len(methods)
            for j, m in enumerate(methods):
                cnt = [next((r[key] for r in rows if r["droplets"] == k and r["blockage"] == b and r["method"] == m), 0)
                       for b in levels]
                pos = np.arange(len(levels)) + (j - (len(methods) - 1) / 2) * width
                bars = ax.bar(pos, cnt, width, label=m, color=colors[j]); ax.bar_label(bars, fontsize=5.5, padding=1)
            ax.set_xticks(np.arange(len(levels)), [f"{100 * v:.0f}" for v in levels])
            ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel(f"Tasks with every droplet delivered (of {n})")
            ax.set_ylim(0, n * 1.3); ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=6.5, ncol=2, loc="upper right")
            ax.set_title(f"{k} droplets at once: successful tasks {sub}", fontsize=10)
    fig.suptitle(f"{args.size}x{args.size} chip, 12-electrode shape-changing droplets, same tasks as Experiment 12", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "joint_multi.png"), dpi=200); plt.close(fig)
    print("saved to", args.out)


if __name__ == "__main__":
    summary() if args.summary else run()
