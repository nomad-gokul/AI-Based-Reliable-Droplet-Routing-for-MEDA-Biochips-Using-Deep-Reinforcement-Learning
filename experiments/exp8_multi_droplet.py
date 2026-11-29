"""
Experiment 8 - First step towards multi-droplet routing.

Several 3x3 droplets move on the same chip at the same time. Two droplets must
never touch (they would merge), so their footprints must stay at least one
electrode apart: centre distance (Chebyshev) >= 4. The chip is the blockage
chip of Experiment 6 ("soft" mode): each electrode is blocked with probability
b, and a move succeeds with probability = share of good electrodes under the
droplet. A task succeeds when EVERY droplet has reached its goal.

Execution (the same for all methods): every time step each droplet that has
not arrived tries the next move of its route. A move that would bring it too
close to another droplet is not tried (the droplet waits); after 3 waits in a
row the droplet re-plans around the other droplets' current positions.

Methods:
  A*                         each droplet plans its own shortest route
  Health-aware A*            each droplet plans its own fastest route (cost 1/p)
  Health-aware A* + priority droplets plan one after another (longest task first);
                             later droplets pay extra for passing close to the
                             routes already planned, so they avoid meeting

Deadline: 1.5 x the longest droplet's shortest path; "eventually" uses 10x.

  python experiments/exp8_multi_droplet.py
Outputs go to results/multi_droplet/.
"""
import argparse, csv, heapq, itertools, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.env import ACTIONS
from medaroute.blockage import BlockageEnv

p = argparse.ArgumentParser()
p.add_argument("--levels", type=float, nargs="+", default=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
p.add_argument("--droplets", type=int, nargs="+", default=[2, 3])
p.add_argument("--n", type=int, default=200, help="tasks per level")
p.add_argument("--size", type=int, default=20)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--out", default=os.path.join(HERE, "..", "results", "multi_droplet"))
args = p.parse_args()
os.makedirs(args.out, exist_ok=True)
SEP, WAIT_REPLAN, NO_DEADLINE, NEAR_PENALTY = 4, 3, 10.0, 3.0
METHODS = ["A*", "Health-aware A*", "Health-aware A* + priority"]


def cheb(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


def plan(env, start, goal, leave, forbid=None):
    """A* over droplet centres; leaving centre u costs leave[u] (>= 1)."""
    h = lambda s: cheb(s, goal)
    tie = itertools.count()
    open_, g, parent, closed = [(h(start), next(tie), start)], {start: 0.0}, {start: None}, set()
    while open_:
        _, _, u = heapq.heappop(open_)
        if u == goal:
            break
        if u in closed:
            continue
        closed.add(u)
        for dy, dx in ACTIONS:
            v = (u[0] + dy, u[1] + dx)
            if not env.valid(v) or v in closed or (forbid is not None and forbid[v] and v != goal):
                continue
            nv = g[u] + leave[u]
            if nv < g.get(v, np.inf):
                g[v], parent[v] = nv, u
                heapq.heappush(open_, (nv + h(v), next(tie), v))
    if goal not in parent:
        return None
    path, s = [], goal
    while s != start:
        path.append(s); s = parent[s]
    return path[::-1]                       # list of next centres


def near_mask(env, centres):
    m = np.zeros((env.H, env.W), bool)
    for (y, x) in centres:
        m[max(0, y - SEP + 1):y + SEP, max(0, x - SEP + 1):x + SEP] = True
    return m


def sample_task(env, k, rng):
    lo, hi = env.r, env.H - env.r
    for _ in range(10_000):
        S = [tuple(int(v) for v in rng.integers(lo, hi, 2)) for _ in range(k)]
        G = [tuple(int(v) for v in rng.integers(lo, hi, 2)) for _ in range(k)]
        if all(cheb(S[i], S[j]) >= SEP and cheb(G[i], G[j]) >= SEP and cheb(S[i], G[j]) >= SEP
               for i in range(k) for j in range(k) if i != j) and \
           all(cheb(S[i], G[i]) >= 6 for i in range(k)):
            return S, G
    raise RuntimeError("could not place droplets")


def route(env, S, G, method, budget, rng):
    pmap = env.move_prob_map()
    unit = np.ones((env.H, env.W))
    leave = unit if method == "A*" else 1.0 / np.maximum(np.nan_to_num(pmap, nan=0.0), 1e-3)
    k = len(S)
    order = list(range(k))
    paths = [None] * k
    if method.endswith("priority"):
        order.sort(key=lambda i: -cheb(S[i], G[i]))
        reserved = np.zeros((env.H, env.W), bool)
        for i in order:
            cost = leave + NEAR_PENALTY * reserved * leave
            paths[i] = plan(env, S[i], G[i], cost) or []
            reserved |= near_mask(env, [S[i]] + paths[i])
    else:
        for i in order:
            paths[i] = plan(env, S[i], G[i], leave) or []
    pos, idx, wait = list(S), [0] * k, [0] * k
    traces = [[s] for s in S]
    for t in range(1, budget + 1):
        for i in order:
            if pos[i] == G[i]:
                continue
            others = [pos[j] for j in range(k) if j != i]
            if idx[i] >= len(paths[i]):                     # no route: try again
                paths[i], idx[i] = plan(env, pos[i], G[i], leave, near_mask(env, others)) or [], 0
                continue
            nxt = paths[i][idx[i]]
            if any(cheb(nxt, o) < SEP for o in others):
                wait[i] += 1
                if wait[i] >= WAIT_REPLAN:
                    new = plan(env, pos[i], G[i], leave, near_mask(env, others))
                    if new:
                        paths[i], idx[i] = new, 0
                    wait[i] = 0
                continue
            wait[i] = 0
            if rng.random() < pmap[pos[i]]:
                pos[i] = nxt; idx[i] += 1; traces[i].append(nxt)
        if all(pos[i] == G[i] for i in range(k)):
            return True, t, traces
    return False, budget, traces


rows, example = [], None
for k in args.droplets:
    for li, b in enumerate(args.levels):
        res = {m: [] for m in METHODS}
        for s in range(args.n):
            seed = 500_000 + 10_000 * k + 100 * li * args.n + s
            env = BlockageEnv(b, height=args.size, width=args.size, droplet_radius=1)
            env.reset(seed=seed, options={"new_chip": True})
            S, G = sample_task(env, k, np.random.default_rng(seed))
            L = max(cheb(S[i], G[i]) for i in range(k))          # shortest path of the longest task
            for m in METHODS:
                out = {}
                for tag, sl in (("dl", args.slack), ("nodl", NO_DEADLINE)):
                    ok, t, tr = route(env, S, G, m, math.ceil(sl * L), np.random.default_rng(seed + 1))
                    out[tag] = (ok, t)
                    if example is None and k == 3 and abs(b - 0.3) < 1e-9 and tag == "dl" and m == METHODS[-1] and ok:
                        example = (env.health.copy(), S, G, tr)
                res[m].append(out)
        both = np.all([[x["nodl"][0] for x in res[m]] for m in METHODS], axis=0)
        for m in METHODS:
            dl = np.array([x["dl"][0] for x in res[m]]); nd = np.array([x["nodl"][0] for x in res[m]])
            mk = np.array([x["nodl"][1] for x in res[m]])
            rows.append({"droplets": k, "blockage": b, "method": m, "n": args.n,
                         "success_deadline": int(dl.sum()), "success_no_deadline": int(nd.sum()),
                         "makespan_paired": mk[both].mean() if both.any() else float("nan"),
                         "n_paired": int(both.sum())})
            r = rows[-1]
            print(f"{k} droplets {b:>4.0%}  {m:<27} deadline {r['success_deadline']:>3}/{args.n}  "
                  f"eventually {r['success_no_deadline']:>3}/{args.n}  "
                  f"time on same tasks {r['makespan_paired']:.1f} (n={r['n_paired']})", flush=True)

with open(os.path.join(args.out, "multi_droplet_results.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)

x = np.array(args.levels) * 100
colors = {"A*": "tab:blue", "Health-aware A*": "tab:orange", "Health-aware A* + priority": "tab:red"}
for k in args.droplets:
    R = [r for r in rows if r["droplets"] == k]
    title = f"{k} droplets at once, {args.size}x{args.size} chip, soft blockage, 3x3 droplets, {args.n} tasks/level"
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
    width = 0.8 / len(METHODS)
    for ax, metric, sub in zip(axes, ["success_deadline", "success_no_deadline"],
                               [f"within the deadline ({args.slack}x longest shortest path)",
                                f"eventually (budget {NO_DEADLINE:.0f}x)"]):
        for j, m in enumerate(METHODS):
            cnt = [r[metric] for r in R if r["method"] == m]
            pos = np.arange(len(x)) + (j - (len(METHODS) - 1) / 2) * width
            bars = ax.bar(pos, cnt, width, label=m, color=colors[m])
            ax.bar_label(bars, fontsize=6, padding=1)
        ax.set_xticks(np.arange(len(x)), [f"{v:.0f}" for v in x])
        ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel(f"Tasks with every droplet delivered (out of {args.n})")
        ax.set_ylim(0, args.n * 1.2); ax.set_title(f"Successful tasks {sub}", fontsize=10)
        ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=8, ncol=3, loc="upper right")
    fig.suptitle(title, fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(args.out, f"multi_count_{k}.png"), dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    for m, mk_ in zip(METHODS, "osd"):
        ax.plot(x, [r["makespan_paired"] for r in R if r["method"] == m], marker=mk_, label=m, color=colors[m])
    lo, hi = ax.get_ylim(); ax.set_ylim(lo - 0.12 * (hi - lo), hi)
    for xv, r in zip(x, [r for r in R if r["method"] == METHODS[0]]):
        ax.annotate(f"n={r['n_paired']}", (xv, 0), xycoords=("data", "axes fraction"), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=7, color="gray")
    ax.set_xticks(x); ax.set_xlabel("Blocked electrodes (% of chip)")
    ax.set_ylabel("Time until every droplet arrives (steps)")
    ax.set_title(title + "\nonly tasks every method solved (n = tasks per level)", fontsize=8)
    ax.grid(alpha=0.3); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(os.path.join(args.out, f"multi_time_{k}.png"), dpi=200); plt.close(fig)

if example is not None:
    health, S, G, tr = example
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.imshow(health, cmap="gray", vmin=0, vmax=1)
    for i, col in enumerate(["tab:red", "tab:cyan", "tab:olive"]):
        ys, xs = zip(*tr[i]); ax.plot(xs, ys, color=col, lw=2, label=f"droplet {i + 1}")
        ax.plot(S[i][1], S[i][0], "o", color=col, ms=9); ax.plot(G[i][1], G[i][0], "*", color=col, ms=14)
    ax.set_title("3 droplets, 30% blocked (o = start, * = goal)", fontsize=9)
    ax.legend(loc="upper right", fontsize=7); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "multi_example.png"), dpi=200); plt.close(fig)
print("saved to", args.out)
