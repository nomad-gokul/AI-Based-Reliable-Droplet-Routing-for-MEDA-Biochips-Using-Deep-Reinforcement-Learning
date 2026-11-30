"""
Experiment 12 - Several shape-changing droplets at once.

2 or 3 droplets of Experiment 10 (12 electrodes, shapes 3x4/4x3/2x6/6x2, speed
depends on shape) move on the same 30x30 blockage chip. Two droplets must keep at
least one free electrode between them (the fluidic constraint of Keszocze et al.
2017), so they never merge.

Execution runs on a common clock. A droplet that is not busy tries the next step
of its route if the new footprint keeps the spacing to every other droplet
(their current footprint and the one they are moving into); otherwise it waits
one time step. After 6 time steps of waiting it re-plans with the other droplets
as obstacles. Routes are planned one droplet after another (longest first); later
droplets pay extra for passing close to the routes already planned. Every router
uses the same execution and planning order; only its step cost differs.

Routers: Health-aware A* (fixed shape), Velocity-aware routing [Shiro 2022]
(reshaping, health ignored), Health- and velocity-aware reshaping (new).
Deadline: 1.5 x the least possible time of the slowest droplet alone; "eventually" 10x.

  python experiments/exp12_multi_reshaping.py                    (or split: --droplets 2 --levels ... --tag a)
  python experiments/exp12_multi_reshaping.py --summary
Outputs: results/multi_reshaping/
"""
import argparse, csv, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import ShapeChip, shape_library, plan

p = argparse.ArgumentParser()
p.add_argument("--levels", type=float, nargs="+", default=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
p.add_argument("--droplets", type=int, nargs="+", default=[2, 3])
p.add_argument("--n", type=int, default=200)
p.add_argument("--size", type=int, default=30)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--tag", default="all", help="name of this run's result file")
p.add_argument("--summary", action="store_true", help="combine all result files into the chart")
p.add_argument("--out", default=os.path.join(HERE, "..", "results", "multi_reshaping"))
args = p.parse_args()
os.makedirs(args.out, exist_ok=True)
NO_DEADLINE, WAIT_REPLAN, NEAR = 10.0, 6, 3.0
METHODS = {"Health-aware A* (fixed shape)": ("health", False),
           "Velocity-aware routing [Shiro 2022]": ("time", True),
           "Health- and velocity-aware reshaping (new)": ("health_time", True)}
COLORS = ["tab:orange", "tab:purple", "tab:red"]
SHAPES = shape_library(12)
BASE = SHAPES.index((3, 4))


def rect(st):
    y, x, s = st
    h, w = SHAPES[s]
    return y, x, y + h, x + w                        # [y0, y1) x [x0, x1)


def too_close(a, b, gap=1):
    ay0, ax0, ay1, ax1 = rect(a); by0, bx0, by1, bx1 = rect(b)
    return not (ay1 + gap <= by0 or by1 + gap <= ay0 or ax1 + gap <= bx0 or bx1 + gap <= ax0)


def zone_mask(states, H, W):
    """Electrodes within one cell of the given footprints."""
    m = np.zeros((H, W), bool)
    for st in states:
        y0, x0, y1, x1 = rect(st)
        m[max(0, y0 - 1):y1 + 1, max(0, x0 - 1):x1 + 1] = True
    return m


def overlap_table(mask):
    """For every shape, does a footprint anchored at (y, x) touch the mask?"""
    c = np.pad(mask.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return [(c[h:, w:] - c[:-h, w:] - c[h:, :-w] + c[:-h, :-w]) > 0 for h, w in SHAPES]


def sample_task(rng, k, size):
    for _ in range(10_000):
        S = [(int(rng.integers(0, size - 4)), int(rng.integers(0, size - 4)), BASE) for _ in range(k)]
        G = [(int(rng.integers(0, size - 4)), int(rng.integers(0, size - 4)), BASE) for _ in range(k)]
        if all(not too_close(S[i], S[j], 2) and not too_close(G[i], G[j], 2) and not too_close(S[i], G[j], 2)
               for i in range(k) for j in range(k) if i != j) and \
           all(max(abs(S[i][0] - G[i][0]), abs(S[i][1] - G[i][1])) >= 6 for i in range(k)):
            return S, G
    raise RuntimeError


def route(chip, S, G, cost, reshape, budget, rng):
    k = len(S)
    order = sorted(range(k), key=lambda i: -max(abs(S[i][0] - G[i][0]), abs(S[i][1] - G[i][1])))
    paths, reserved = [None] * k, np.zeros((chip.H, chip.W), bool)
    for i in order:                                   # prioritised planning
        tab = overlap_table(reserved)
        paths[i] = plan(chip, S[i], G[i], cost, reshape,
                        extra=lambda v: 1.0 + NEAR * tab[v[2]][v[0], v[1]]) or []
        reserved |= zone_mask([S[i]] + [v for v, _, _ in paths[i]], chip.H, chip.W)
    pos, nxt_state, busy, idx, waited = list(S), list(S), [0] * k, [0] * k, [0] * k
    pending = [None] * k                              # (target state, success prob)
    for t in range(budget):
        for i in order:
            if busy[i] > t:
                continue
            if pending[i] is not None:                # an attempt just finished
                v, pp = pending[i]; pending[i] = None
                if rng.random() < pp:
                    pos[i] = v; idx[i] += 1
                nxt_state[i] = pos[i]
            if pos[i] == G[i]:
                continue
            if idx[i] >= len(paths[i]):
                tab = overlap_table(zone_mask([pos[j] for j in range(k) if j != i] +
                                              [nxt_state[j] for j in range(k) if j != i], chip.H, chip.W))
                paths[i], idx[i] = plan(chip, pos[i], G[i], cost, reshape,
                                        extra=lambda v: 1e6 if tab[v[2]][v[0], v[1]] else 1.0) or [], 0
                continue
            v, dur, pp = paths[i][idx[i]]
            others = [s for j in range(k) if j != i for s in (pos[j], nxt_state[j])]
            if any(too_close(v, o) for o in others):
                waited[i] += 1
                if waited[i] >= WAIT_REPLAN:
                    waited[i] = 0
                    tab = overlap_table(zone_mask(others, chip.H, chip.W))
                    new = plan(chip, pos[i], G[i], cost, reshape,
                               extra=lambda v_: 1e6 if tab[v_[2]][v_[0], v_[1]] else 1.0)
                    if new:
                        paths[i], idx[i] = new, 0
                continue
            waited[i] = 0
            pp = chip.prob(pos[i]) if v[2] == pos[i][2] else chip.prob(v)
            pending[i], nxt_state[i], busy[i] = (v, pp), v, t + dur
        if all(pos[i] == G[i] for i in range(k)):
            return True, t
    return False, budget


def run():
    rows = []
    for k in args.droplets:
        for li, b in enumerate(args.levels):
            res = {m: [] for m in METHODS}
            for i in range(args.n):
                seed = 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + i
                rng = np.random.default_rng(seed)
                health = np.where(rng.random((args.size, args.size)) < b, 0.0, 1.0)
                chip = ShapeChip(health, SHAPES)
                S, G = sample_task(rng, k, args.size)
                T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
                for m, (cost, reshape) in METHODS.items():
                    out = {}
                    for tag, sl in (("dl", args.slack), ("nodl", NO_DEADLINE)):
                        out[tag] = route(chip, S, G, cost, reshape, math.ceil(sl * T), np.random.default_rng(seed + 1))
                    res[m].append(out)
            solved = np.all([[x["nodl"][0] for x in res[m]] for m in METHODS], axis=0)
            for m in METHODS:
                dl = np.array([x["dl"][0] for x in res[m]]); nd = np.array([x["nodl"][0] for x in res[m]])
                tt = np.array([x["nodl"][1] for x in res[m]])
                rows.append({"droplets": k, "blockage": b, "method": m, "n": args.n,
                             "success_deadline": int(dl.sum()), "success_no_deadline": int(nd.sum()),
                             "time_paired": tt[solved].mean() if solved.any() else float("nan"),
                             "n_paired": int(solved.sum())})
                r = rows[-1]
                print(f"{k} droplets {b:>4.0%} {m:<44} deadline {r['success_deadline']:>3}  eventually "
                      f"{r['success_no_deadline']:>3}  time on same tasks {r['time_paired']:6.1f} (n={r['n_paired']})", flush=True)

    with open(os.path.join(args.out, f"results_{args.tag}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)



def summary():
    import glob
    rows = []
    for fn in sorted(glob.glob(os.path.join(args.out, "results_*.csv"))):
        for r in csv.DictReader(open(fn)):
            r["droplets"], r["blockage"] = int(r["droplets"]), float(r["blockage"])
            for k_ in ("success_deadline", "success_no_deadline", "n"):
                r[k_] = int(r[k_])
            rows.append(r)
    rows.sort(key=lambda r: (r["droplets"], r["blockage"]))
    with open(os.path.join(args.out, "multi_reshaping_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    args.droplets = sorted({r["droplets"] for r in rows})
    args.levels = sorted({r["blockage"] for r in rows})
    args.n = rows[0]["n"]
    x = np.array(args.levels) * 100
    fig, axes = plt.subplots(len(args.droplets), 2, figsize=(13, 4.3 * len(args.droplets)), squeeze=False)
    for row, k in enumerate(args.droplets):
        R = [r for r in rows if r["droplets"] == k]
        for ax, key, sub in zip(axes[row], ["success_deadline", "success_no_deadline"],
                                [f"within the deadline ({args.slack}x)", f"eventually ({NO_DEADLINE:.0f}x)"]):
            width = 0.8 / len(METHODS)
            for j, m in enumerate(METHODS):
                cnt = [r[key] for r in R if r["method"] == m]
                pos = np.arange(len(x)) + (j - (len(METHODS) - 1) / 2) * width
                bars = ax.bar(pos, cnt, width, label=m, color=COLORS[j]); ax.bar_label(bars, fontsize=6, padding=1)
            ax.set_xticks(np.arange(len(x)), [f"{v:.0f}" for v in x])
            ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel(f"Tasks with every droplet delivered (of {args.n})")
            ax.set_ylim(0, args.n * 1.25); ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=7, loc="upper right")
            ax.set_title(f"{k} droplets at once: successful tasks {sub}", fontsize=10)
    fig.suptitle(f"{args.size}x{args.size} chip, 12-electrode shape-changing droplets with shape-dependent speed, "
                 f"{args.n} tasks/level", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "multi_reshaping.png"), dpi=200); plt.close(fig)
    print("saved to", args.out)


if __name__ == "__main__":
    summary() if args.summary else run()
