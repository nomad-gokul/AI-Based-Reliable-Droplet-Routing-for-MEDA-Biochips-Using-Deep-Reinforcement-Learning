"""
Experiment 9 - Health-aware droplet reshaping (prototype).

A MEDA droplet can change its shape: the same liquid can sit on a 3x3, a 2x4
or a 4x2 block of microelectrodes. A thin droplet can slip between blocked
electrodes where a 3x3 droplet cannot. This experiment adds the droplet's
shape to the health-aware planner's state, so it can choose to reshape where
that makes the route faster, and change back to 3x3 before the goal.

Chip: each electrode blocked with probability b (10 ... 90 %), as in Experiment 6.
  soft : a move succeeds with probability = share of good electrodes under the droplet
  hard : the droplet may never cover a blocked electrode; the good electrodes are
         also partly worn (50 % degradable, pre-aged), so a move succeeds with
         probability = mean health under the droplet
Start and goal are 3x3 droplets. Reshaping takes one actuation cycle and
succeeds with probability = mean health of the new footprint.

Methods:
  A*                           3x3 only, shortest route
  Health-aware A*              3x3 only, fastest expected route (cost 1/p)
  Reshaping A*                 may reshape, shortest route (ignores health)
  Health-aware reshaping A*    may reshape, fastest expected route   <- new

Deadline: 1.5 x the shortest route of a droplet that may reshape (the same for
every method); "eventually" uses a 10x budget.

  python experiments/exp9_reshaping.py --mode soft
  python experiments/exp9_reshaping.py --mode hard
"""
import argparse, csv, heapq, itertools, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.env import ACTIONS

p = argparse.ArgumentParser()
p.add_argument("--levels", type=float, nargs="+", default=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
p.add_argument("--mode", choices=["soft", "hard"], default="soft")
p.add_argument("--n", type=int, default=300)
p.add_argument("--size", type=int, default=30)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--seed_offset", type=int, default=0, help="use a different set of chips and tasks")
p.add_argument("--tag", default=None, help="file-name tag (default: the mode)")
p.add_argument("--out", default=os.path.join(HERE, "..", "results", "reshaping"))
args = p.parse_args()
os.makedirs(args.out, exist_ok=True)
NO_DEADLINE = 10.0
SHAPES = [(3, 3), (2, 4), (4, 2)]          # (height, width); shape 0 is the normal droplet
METHODS = ["A*", "Health-aware A*", "Reshaping A*", "Health-aware reshaping A*"]


class Chip:
    def __init__(self, health, blocked, hard):
        self.h, self.blocked, self.hard = health, blocked, hard
        self.H, self.W = health.shape
        c = np.pad(health, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        cb = np.pad(blocked.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        self.p, self.ok = {}, {}
        for s, (hh, ww) in enumerate(SHAPES):    # mean health / any blocked, for every top-left anchor
            box = lambda a: a[hh:, ww:] - a[:-hh, ww:] - a[hh:, :-ww] + a[:-hh, :-ww]
            self.p[s] = box(c) / (hh * ww)
            self.ok[s] = box(cb) == 0 if hard else np.ones_like(self.p[s], bool)

    def valid(self, y, x, s):
        P = self.p[s]
        return 0 <= y < P.shape[0] and 0 <= x < P.shape[1] and self.ok[s][y, x]

    def prob(self, y, x, s):
        return float(self.p[s][y, x])

    def neighbours(self, st, reshape):
        """(action, next state). Actions 0-7 move; ('m', s) reshapes in place
        (new footprint overlaps the old one as much as possible)."""
        y, x, s = st
        for a, (dy, dx) in enumerate(ACTIONS):
            if self.valid(y + dy, x + dx, s):
                yield a, (y + dy, x + dx, s)
        if reshape:
            h0, w0 = SHAPES[s]
            for s2, (h2, w2) in enumerate(SHAPES):
                if s2 == s:
                    continue
                for oy in range(min(0, h0 - h2), max(0, h0 - h2) + 1):
                    for ox in range(min(0, w0 - w2), max(0, w0 - w2) + 1):
                        if self.valid(y + oy, x + ox, s2):
                            yield ("m", s2), (y + oy, x + ox, s2)


def plan(chip, start, goal, health_aware, reshape):
    h = lambda st: max(abs(st[0] - goal[0]), abs(st[1] - goal[1]))
    tie = itertools.count()
    open_, g, parent, closed = [(h(start), next(tie), start)], {start: 0.0}, {start: None}, set()
    while open_:
        _, _, u = heapq.heappop(open_)
        if u == goal:
            break
        if u in closed:
            continue
        closed.add(u)
        for a, v in chip.neighbours(u, reshape):
            if v in closed:
                continue
            # a move costs 1/p of the current footprint, a reshape 1/p of the new one
            pp = chip.prob(*v) if isinstance(a, tuple) else chip.prob(*u)
            c = 1.0 / max(pp, 1e-3) if health_aware else 1.0
            nv = g[u] + c
            if nv < g.get(v, np.inf):
                g[v], parent[v] = nv, (u, a)
                heapq.heappush(open_, (nv + h(v), next(tie), v))
    if goal not in parent:
        return None
    steps, s = [], goal
    while parent[s] is not None:
        u, a = parent[s]; steps.append((a, s)); s = u
    return steps[::-1]


def execute(chip, start, path, budget, rng):
    """Run the plan; a failed move or reshape leaves the droplet as it was and is retried."""
    if path is None:
        return False, 0, [start]
    st, t, trace = start, 0, [start]
    for a, nxt in path:
        pp = chip.prob(*nxt) if isinstance(a, tuple) else chip.prob(*st)
        while True:
            if t >= budget:
                return False, t, trace
            t += 1
            if rng.random() < pp:
                st = nxt; trace.append(st); break
    return True, t, trace


def make_chip(b, seed):
    rng = np.random.default_rng(seed)
    S = args.size
    blocked = rng.random((S, S)) < b
    health = np.where(blocked, 0.0, 1.0)
    if args.mode == "hard":                      # good electrodes partly worn (exp2 model)
        degr = rng.random((S, S)) < 0.5
        decay = np.where(degr, rng.uniform(0.6, 1.0, (S, S)), 1.0)
        health = np.where(blocked, 0.0, decay ** rng.integers(0, 16, (S, S)))
    while True:                                  # 3x3 start and goal, at least 6 apart
        s = tuple(int(v) for v in rng.integers(0, S - 2, 2)); g = tuple(int(v) for v in rng.integers(0, S - 2, 2))
        if max(abs(s[0] - g[0]), abs(s[1] - g[1])) >= 6:
            break
    if args.mode == "hard":                      # start and goal electrodes are usable
        for (y, x) in (s, g):
            blocked[y:y + 3, x:x + 3] = False
            health[y:y + 3, x:x + 3] = np.maximum(health[y:y + 3, x:x + 3], 0.5)
    return Chip(health, blocked, args.mode == "hard"), (*s, 0), (*g, 0)


CFG = {"A*": (False, False), "Health-aware A*": (True, False),
       "Reshaping A*": (False, True), "Health-aware reshaping A*": (True, True)}
rows, example = [], None
for li, b in enumerate(args.levels):
    res = {m: [] for m in METHODS}; reach = 0
    for i in range(args.n):
        seed = 900_000 + 10_000 * li + i + 1_000_000 * args.seed_offset
        chip, s, g = make_chip(b, seed)
        ref = plan(chip, s, g, False, True)                 # shortest route, reshaping allowed
        reach += ref is not None
        L = max(1, len(ref)) if ref else 1
        for m in METHODS:
            path = plan(chip, s, g, *CFG[m])
            out = {}
            for tag, sl in (("dl", args.slack), ("nodl", NO_DEADLINE)):
                ok, t, tr = execute(chip, s, path, math.ceil(sl * L), np.random.default_rng(seed + 1))
                out[tag] = (ok, t, sum(isinstance(a, tuple) for a, _ in path) if path else 0)
            res[m].append(out)
            if m == METHODS[-1] and path and abs(b - 0.6) < 1e-9:    # example: the biggest time saving
                base = plan(chip, s, g, True, False)
                cost = lambda pth: sum(1 / max(chip.prob(*(v if isinstance(a, tuple) else u)), 1e-3)
                                       for (u, (a, v)) in zip([s] + [v for _, v in pth], pth))
                gain = (cost(base) - cost(path)) if base else -1
                if example is None or gain > example[4]:
                    example = (chip, s, g, {"Health-aware A*": base, METHODS[-1]: path}, gain)
    both = np.all([[x["nodl"][0] for x in res[m]] for m in METHODS], axis=0)
    for m in METHODS:
        dl = np.array([x["dl"][0] for x in res[m]]); nd = np.array([x["nodl"][0] for x in res[m]])
        st = np.array([x["nodl"][1] for x in res[m]])
        rows.append({"mode": args.mode, "blockage": b, "method": m, "n": args.n,
                     "success_deadline": int(dl.sum()), "success_no_deadline": int(nd.sum()),
                     "steps_paired": st[both].mean() if both.any() else float("nan"),
                     "n_paired": int(both.sum()), "reachable": reach,
                     "mean_reshapes": np.mean([x["nodl"][2] for x in res[m]])})
        r = rows[-1]
        print(f"{b:>4.0%}  {m:<26} deadline {r['success_deadline']:>3}/{args.n}  eventually "
              f"{r['success_no_deadline']:>3}/{args.n}  time on same tasks {r['steps_paired']:.1f} "
              f"(n={r['n_paired']})  reshapes/task {r['mean_reshapes']:.2f}", flush=True)

tag = args.tag or args.mode
with open(os.path.join(args.out, f"reshaping_results_{tag}.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

x = np.array(args.levels) * 100
colors = {"A*": "tab:blue", "Health-aware A*": "tab:orange", "Reshaping A*": "tab:purple",
          "Health-aware reshaping A*": "tab:red"}
desc = ("droplet may cover blocked electrodes" if args.mode == "soft"
        else "blocked electrodes are walls, good ones partly worn")
title = f"{args.size}x{args.size} chip, {args.mode} blockage ({desc}), {args.n} tasks/level"
fig, axes = plt.subplots(1, 2, figsize=(14, 4.8))
width = 0.8 / len(METHODS)
for ax, metric, sub in zip(axes, ["success_deadline", "success_no_deadline"],
                           [f"within the deadline ({args.slack}x shortest path)", f"eventually (budget {NO_DEADLINE:.0f}x)"]):
    for j, m in enumerate(METHODS):
        cnt = [r[metric] for r in rows if r["method"] == m]
        pos = np.arange(len(x)) + (j - (len(METHODS) - 1) / 2) * width
        bars = ax.bar(pos, cnt, width, label=m, color=colors[m]); ax.bar_label(bars, fontsize=5.5, padding=1)
    ax.set_xticks(np.arange(len(x)), [f"{v:.0f}" for v in x])
    ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel(f"Successful tasks (out of {args.n})")
    ax.set_ylim(0, args.n * 1.2); ax.set_title(f"Successful tasks {sub}", fontsize=10)
    ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=7, ncol=2, loc="upper right")
fig.suptitle(title, fontsize=9)
fig.tight_layout(); fig.savefig(os.path.join(args.out, f"reshaping_count_{tag}.png"), dpi=200); plt.close(fig)

fig, ax = plt.subplots(figsize=(7.5, 4.2))
for m, mk in zip(METHODS, "osd^"):
    ax.plot(x, [r["steps_paired"] for r in rows if r["method"] == m], marker=mk, label=m, color=colors[m])
lo, hi = ax.get_ylim(); ax.set_ylim(lo - 0.12 * (hi - lo), hi)
for xv, r in zip(x, [r for r in rows if r["method"] == METHODS[0]]):
    ax.annotate(f"n={r['n_paired']}", (xv, 0), xycoords=("data", "axes fraction"), xytext=(0, 4),
                textcoords="offset points", ha="center", fontsize=7, color="gray")
ax.set_xticks(x); ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel("Mean routing time on the same tasks (cycles)")
ax.set_title(title + "\nonly tasks every method solved", fontsize=8); ax.grid(alpha=0.3); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(args.out, f"reshaping_steps_{tag}.png"), dpi=200); plt.close(fig)

if example is not None:
    chip, s, g, paths, _ = example
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    ax.imshow(chip.h, cmap="gray", vmin=0, vmax=1)
    centre = lambda st: (st[1] + SHAPES[st[2]][1] / 2 - 0.5, st[0] + SHAPES[st[2]][0] / 2 - 0.5)
    for m, ls in (("Health-aware A*", "--"), ("Health-aware reshaping A*", "-")):
        pts = [s] + [v for _, v in (paths[m] or [])]
        xs, ys = zip(*[centre(st) for st in pts])
        ax.plot(xs, ys, ls, color=colors[m], lw=2, label=m)
        if m.startswith("Health-aware res"):
            for y, xx, sh in pts:
                hh, ww = SHAPES[sh]
                ax.add_patch(plt.Rectangle((xx - 0.5, y - 0.5), ww, hh, fill=False, ec=colors[m], lw=0.5,
                                           alpha=0.9 if sh else 0.25))
    for st, mk in ((s, "o"), (g, "*")):
        ax.plot(*centre(st), mk, color="tab:green", ms=12, mec="k")
    ax.set_title("60% blocked (black). o start, * goal.\nRed boxes: droplet footprint, thin = reshaped", fontsize=9)
    ax.legend(loc="upper right", fontsize=7); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(os.path.join(args.out, f"reshaping_example_{tag}.png"), dpi=200); plt.close(fig)
print("saved to", args.out)
