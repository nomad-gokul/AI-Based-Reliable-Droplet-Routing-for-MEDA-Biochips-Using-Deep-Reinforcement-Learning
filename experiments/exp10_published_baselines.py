"""
Experiment 10 - Health-aware reshaping vs published MEDA routers, with a
volume-preserving droplet whose speed depends on its shape.

Droplet: 12 electrodes; shapes 3x4, 4x3, 2x6, 6x2 (same volume, aspect ratio <= 3).
One step moves every edge by at most one electrode (Keszocze et al., ASP-DAC 2017).
Speed (Shiro et al., IEEE Access 2022): a horizontal move takes w time steps, a
vertical one h, a diagonal one max(w, h); a reshape max(w', h').
A move succeeds with probability = mean health under the droplet.
See medaroute/shapes.py for the details.

Routers (each is the exact optimum of its own cost model, found with A*/Dijkstra):
  A* (fixed shape)                     fewest steps, 3x4 only
  Health-aware A* (fixed shape)        least expected steps (1/p), 3x4 only
  Exact MEDA routing [Keszocze 2017]   fewest steps, with reshaping; health and speed ignored
  Velocity-aware routing [Shiro 2022]  least time with reshaping and shape-dependent speed; health ignored
  Health- and velocity-aware reshaping least expected time: duration / p   <- new

Chips as in Experiment 9 (30x30): soft (blocked electrodes have health 0 but may be
covered) or hard (blocked electrodes are walls; good ones partly worn).
Deadline: 1.5 x the least possible time on the chip (velocity model, health
ignored), the same for every router; "eventually" uses 10x.

  python experiments/exp10_published_baselines.py --mode soft --seed_offset 0
  python experiments/exp10_published_baselines.py --summary
Outputs: results/published_baselines/
"""
import argparse, csv, glob, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import ShapeChip, FrontierChip, shape_library, plan, execute

p = argparse.ArgumentParser()
p.add_argument("--mode", choices=["soft", "hard"], default="soft")
p.add_argument("--levels", type=float, nargs="+", default=None)
p.add_argument("--n", type=int, default=300)
p.add_argument("--size", type=int, default=30)
p.add_argument("--volume", type=int, default=12)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--seed_offset", type=int, default=0)
p.add_argument("--summary", action="store_true", help="combine finished runs into charts")
p.add_argument("--model", choices=["mean", "elfar"], default="mean",
               help="move success: mean health under the droplet, or Elfar et al.'s frontier-set model "
                    "with a 3-bit health sensor (results go to results/published_baselines_elfar/)")
p.add_argument("--out", default=None)
args = p.parse_args()
args.out = args.out or os.path.join(HERE, "..", "results",
                                    "published_baselines" + ("_elfar" if args.model == "elfar" else ""))
os.makedirs(args.out, exist_ok=True)
NO_DEADLINE = 10.0
METHODS = {   # name: (cost, reshape)
    "A* (fixed shape)": ("unit", False),
    "Health-aware A* (fixed shape)": ("health", False),
    "Exact MEDA routing [Keszocze 2017]": ("unit", True),
    "Velocity-aware routing [Shiro 2022]": ("time", True),
    "Health- and velocity-aware reshaping (new)": ("health_time", True),
}
COLORS = ["tab:blue", "tab:orange", "tab:olive", "tab:purple", "tab:red"]
DEFAULT_LEVELS = {"soft": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
                  "hard": [0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.15, 0.2]}


def make_task(b, seed, mode, size, shapes, base):
    rng = np.random.default_rng(seed)
    blocked = rng.random((size, size)) < b
    if mode == "hard":
        degr = rng.random((size, size)) < 0.5
        decay = np.where(degr, rng.uniform(0.6, 1.0, (size, size)), 1.0)
        health = np.where(blocked, 0.0, decay ** rng.integers(0, 16, (size, size)))
    else:
        health = np.where(blocked, 0.0, 1.0)
    hh, ww = shapes[base]
    while True:
        s = tuple(int(v) for v in rng.integers(0, size - max(hh, ww), 2))
        g = tuple(int(v) for v in rng.integers(0, size - max(hh, ww), 2))
        if max(abs(s[0] - g[0]), abs(s[1] - g[1])) >= 6:
            break
    if mode == "hard":                      # start and goal electrodes are usable
        for (y, x) in (s, g):
            blocked[y:y + hh, x:x + ww] = False
            health[y:y + hh, x:x + ww] = np.maximum(health[y:y + hh, x:x + ww], 0.5)
    Chip = FrontierChip if args.model == "elfar" else ShapeChip
    chip = Chip(health, shapes, walls=blocked if mode == "hard" else None)
    return chip, (*s, base), (*g, base)


def run():
    shapes = shape_library(args.volume)
    base = shapes.index(next(s for s in shapes if s[0] < s[1] and s[1] / s[0] < 2))   # 3x4
    levels = args.levels or DEFAULT_LEVELS[args.mode]
    rows = []
    for li, b in enumerate(levels):
        res = {m: [] for m in METHODS}
        reach = 0
        for i in range(args.n):
            seed = 3_000_000 + 1_000_000 * args.seed_offset + 10_000 * li + i
            chip, s, g = make_task(b, seed, args.mode, args.size, shapes, base)
            ref = plan(chip, s, g, "time", True)            # least possible time, health ignored
            reach += ref is not None
            T = sum(d for _, d, _ in ref) if ref else 1
            for m, (cost, reshape) in METHODS.items():
                path = plan(chip, s, g, cost, reshape)
                out = {}
                for tag, sl in (("dl", args.slack), ("nodl", NO_DEADLINE)):
                    out[tag] = execute(chip, s, path, math.ceil(sl * T), np.random.default_rng(seed + 1))
                res[m].append(out)
        solved = np.all([[x["nodl"][0] for x in res[m]] for m in METHODS], axis=0)
        for m in METHODS:
            dl = np.array([x["dl"][0] for x in res[m]]); nd = np.array([x["nodl"][0] for x in res[m]])
            tt = np.array([x["nodl"][1] for x in res[m]])
            rows.append({"mode": args.mode, "seed_offset": args.seed_offset, "blockage": b, "method": m,
                         "n": args.n, "success_deadline": int(dl.sum()), "success_no_deadline": int(nd.sum()),
                         "time_paired": tt[solved].mean() if solved.any() else float("nan"),
                         "n_paired": int(solved.sum()), "reachable": reach,
                         "reshapes_per_task": np.mean([x["nodl"][2] for x in res[m]])})
            r = rows[-1]
            print(f"{b:>4.0%} {m:<44} deadline {r['success_deadline']:>3}  eventually {r['success_no_deadline']:>3}  "
                  f"time on same tasks {r['time_paired']:6.1f} (n={r['n_paired']})  reshapes {r['reshapes_per_task']:.1f}",
                  flush=True)
    fn = os.path.join(args.out, f"results_{args.mode}_s{args.seed_offset}.csv")
    with open(fn, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("saved", fn)


def summary():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out_rows = []
    for mode in ("soft", "hard"):
        files = sorted(glob.glob(os.path.join(args.out, f"results_{mode}_s*.csv")))
        if not files:
            continue
        runs = [list(csv.DictReader(open(f))) for f in files]
        levels = sorted({float(r["blockage"]) for r in runs[0]})
        n = int(runs[0][0]["n"])
        get = lambda run, m, b, k: float(next(r[k] for r in run if r["method"] == m and float(r["blockage"]) == b))
        fig, axes = plt.subplots(1, 3, figsize=(20, 5), gridspec_kw=dict(width_ratios=[1, 1, 0.8]))
        width = 0.84 / len(METHODS)
        for ax, key, sub in zip(axes[:2], ["success_deadline", "success_no_deadline"],
                                [f"within the deadline ({args.slack}x least possible time)",
                                 f"eventually (budget {NO_DEADLINE:.0f}x)"]):
            for j, m in enumerate(METHODS):
                vals = np.array([[get(run, m, b, key) for b in levels] for run in runs])
                mean = vals.mean(0)
                pos = np.arange(len(levels)) + (j - (len(METHODS) - 1) / 2) * width
                bars = ax.bar(pos, mean, width, label=m, color=COLORS[j],
                              yerr=[mean - vals.min(0), vals.max(0) - mean] if len(runs) > 1 else None,
                              capsize=1.2, error_kw=dict(lw=0.6))
                ax.bar_label(bars, labels=[f"{v:.0f}" for v in mean], fontsize=4.8, padding=1)
            ax.set_xticks(np.arange(len(levels)), [f"{100 * b:.0f}" for b in levels])
            ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel(f"Successful tasks (out of {n})")
            ax.set_ylim(0, n * 1.3); ax.set_title(f"Successful tasks {sub}", fontsize=10)
            ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=6.5, ncol=2, loc="upper right")
        ax = axes[2]
        for j, m in enumerate(METHODS):
            ax.plot([100 * b for b in levels],
                    [np.mean([get(run, m, b, "time_paired") for run in runs]) for b in levels],
                    marker="osd^v"[j], color=COLORS[j], label=m)
        ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel("Mean routing time (time steps)")
        ax.set_title("Routing time on the tasks every router solved", fontsize=10)
        ax.grid(alpha=0.3); ax.legend(fontsize=6.5)
        desc = ("droplet may cover blocked electrodes" if mode == "soft"
                else "blocked electrodes are walls, good ones partly worn")
        fig.suptitle(f"{args.size}x{args.size} chip, {desc}; 12-electrode droplet (3x4/4x3/2x6/6x2), "
                     f"shape-dependent speed{', Elfar frontier-set model' if args.model == 'elfar' else ''}; {n} tasks/level, mean of {len(runs)} task sets (bars: min-max)", fontsize=9)
        fig.tight_layout(); fig.savefig(os.path.join(args.out, f"published_baselines_{mode}.png"), dpi=200)
        plt.close(fig)
        for b in levels:
            for m in METHODS:
                v = [get(run, m, b, "success_deadline") for run in runs]
                v2 = [get(run, m, b, "success_no_deadline") for run in runs]
                v3 = [get(run, m, b, "time_paired") for run in runs]
                out_rows.append({"mode": mode, "blockage": b, "method": m, "task_sets": len(runs), "n": n,
                                 "deadline_mean": np.mean(v), "deadline_min": min(v), "deadline_max": max(v),
                                 "eventually_mean": np.mean(v2), "eventually_min": min(v2), "eventually_max": max(v2),
                                 "time_paired_mean": np.mean(v3)})
    with open(os.path.join(args.out, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out_rows[0].keys()); w.writeheader(); w.writerows(out_rows)
    print("saved to", args.out)


if __name__ == "__main__":
    summary() if args.summary else run()
