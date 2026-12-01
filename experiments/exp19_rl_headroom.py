"""
Experiment 19 - Where could a learned (deep RL) router beat our planners at all?

A learned router can only beat a planner if the best possible router is clearly
better than that planner. This experiment measures that room ("headroom") with
upper bounds, on the same tasks as the earlier experiments:

  single droplet   the exact deadline-optimal router vs health-aware A*
                   (Experiment 7b, read from results/health_ppo/)
  several droplets (Experiments 12/13 tasks, 30x30 chip, reshaping droplets)
     Joint plan (Exp 13)          Conflict-Based Search + action dependency graph
     + order switching            a droplet that is only waiting for the planned
                                  order (it is physically free to move) goes now
     best of the two, per run     knows the dice in advance and picks the better
                                  of the two for every run: an upper bound for ANY
                                  policy that only decides who goes first
     + re-plan after a failure    after every failed move, wait until no droplet is
                                  moving and re-plan all droplets jointly
     Independent droplets (bound) every droplet routed as if it were alone on the
                                  chip: no router that shares the chip can do better
                                  except by luck
  hidden defects   oracle vs our Bayesian router (Experiment 18, read from results/)

Execution runs use common random numbers, so every method sees the same dice.

  python experiments/exp19_rl_headroom.py --droplets 2 3 --levels 0.2 0.3 0.4 --n 100 --tag a
  python experiments/exp19_rl_headroom.py --summary
Outputs: results/rl_headroom/
"""
import argparse, csv, glob, json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import ShapeChip, shape_library, plan, execute as execute_alone  # noqa: E402
from medaroute import multi  # noqa: E402
from medaroute.multi import sample_task, cbs, _build, too_close  # noqa: E402

OUT = os.path.join(HERE, "..", "results", "rl_headroom")
SHAPES = shape_library(12)
BASE = SHAPES.index((3, 4))
METHODS = ("Joint plan (Exp 13)", "+ order switching", "Best of the two per run (bound)",
           "+ re-plan after a failure", "Independent droplets (bound)")

# the cost-to-go of a goal does not change on a fixed chip: cache it for re-planning
_ctg, _orig_ctg = {}, multi.cost_to_go


def _cached_ctg(chip, goal, cost, reshape):
    key = (id(chip), goal, cost, reshape)
    if key not in _ctg:
        _ctg[key] = _orig_ctg(chip, goal, cost, reshape)
    return _ctg[key]


multi.cost_to_go = _cached_ctg


def _dur(chip, u, v):
    if u[2] == v[2]:
        h, w = chip.shapes[u[2]]
        return w if u[0] == v[0] else h if u[1] == v[1] else max(h, w)
    return max(chip.shapes[v[2]])


def execute(chip, S, G, paths, budget, rng, switch=False, replan=False, max_replans=15):
    """Execute a joint plan with an action dependency graph (as medaroute.multi.execute_joint).
    switch: a droplet whose next move is physically free starts it even if the plan
            put another droplet first there.
    replan: after a failed move, start no new move until all droplets are idle, then
            re-plan all of them jointly from where they are."""
    k = len(S)
    pos = list(S)
    moves, deps = _build(chip, pos, paths)
    done, active = [0] * k, [None] * k
    dirty, replans, idle = False, 0, 0

    def over(i, sid):
        kind, a = sid
        if kind == "m":
            return done[i] > a
        return done[i] > a + 1 or (active[i] is not None and active[i][0] == a + 1)

    for t in range(budget):
        for i in range(k):
            if active[i] is not None and active[i][1] <= t:
                a, _, pp = active[i]
                active[i] = None
                if rng.random() < pp:
                    pos[i] = moves[i][a][1]
                    done[i] += 1
                else:
                    dirty = replan
        if all(pos[i] == G[i] for i in range(k)):
            return True, t
        pause = dirty and replans < max_replans
        if pause and all(a is None for a in active):
            new = cbs(chip, list(pos), G, "health_time", True)[0]
            replans += 1
            dirty = pause = False
            if new is not None:
                moves, deps = _build(chip, pos, new)
                done = [0] * k
        started = False
        for i in range(k):
            if pause or active[i] is not None or done[i] >= len(moves[i]):
                continue
            b = done[i]
            u, v = moves[i][b]
            others = [st for i2 in range(k) if i2 != i
                      for st in ([pos[i2]] + ([moves[i2][active[i2][0]][1]] if active[i2] else []))]
            if any(too_close(chip, v, o) for o in others):          # never touch another droplet
                continue
            if switch or idle >= 30 or all(over(i2, sid) for i2, sid in deps[i][b]):
                active[i] = (b, t + _dur(chip, u, v), chip.step_prob(u, v))
                started = True
        idle = 0 if (started or any(a is not None for a in active)) else idle + 1
    return False, budget


def run(args):
    os.makedirs(OUT, exist_ok=True)
    f = os.path.join(OUT, f"runs_{args.tag}.jsonl")
    done = set()
    if os.path.exists(f):
        done = {(r["droplets"], r["blockage"], r["task"]) for r in map(json.loads, open(f))}
    for k in args.droplets:
        for b in args.levels:
            for i in range(args.n):
                if (k, b, i) in done:
                    continue
                seed = 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + i     # Experiment 12/13 tasks
                rng = np.random.default_rng(seed)
                chip = ShapeChip(np.where(rng.random((args.size, args.size)) < b, 0.0, 1.0), SHAPES)
                S, G = sample_task(rng, k, args.size, chip, BASE)
                T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
                budget = math.ceil(args.slack * T)
                t0 = time.time()
                paths, _, by_cbs = cbs(chip, S, G, "health_time", True)
                secs = time.time() - t0
                alone_paths = [plan(chip, S[j], G[j], "health_time", True) for j in range(k)]
                res = {m: [] for m in METHODS}
                for rep in range(args.reps):
                    rs = seed + 1 + 1000 * rep
                    if paths is None:
                        a = s = r_ = False
                    else:
                        a = execute(chip, S, G, paths, budget, np.random.default_rng(rs))[0]
                        s = execute(chip, S, G, paths, budget, np.random.default_rng(rs), switch=True)[0]
                        r_ = execute(chip, S, G, paths, budget, np.random.default_rng(rs), replan=True)[0]
                    r = np.random.default_rng(rs)
                    ind = all(execute_alone(chip, S[j], alone_paths[j], budget, r)[0] for j in range(k))
                    for m, v in zip(METHODS, (a, s, a or s, r_, ind)):
                        res[m].append(bool(v))
                row = {"droplets": k, "blockage": b, "task": i, "by_cbs": bool(by_cbs),
                       "plan_seconds": round(secs, 3), **res}
                with open(f, "a") as fh:
                    fh.write(json.dumps(row) + "\n")
                print(f"{k} droplets {b:.0%} task {i:3d}: " +
                      "  ".join(f"{np.mean(res[m]):.2f}" for m in METHODS), flush=True)


def boot_ci(x, rng, B=5000):
    x = np.asarray(x, float)
    idx = rng.integers(0, len(x), (B, len(x)))
    m = x[idx].mean(1)
    return np.percentile(m, 2.5), np.percentile(m, 97.5)


def summary():
    rows = []
    for fn in sorted(glob.glob(os.path.join(OUT, "runs_*.jsonl"))):
        rows += [json.loads(l) for l in open(fn)]
    rng = np.random.default_rng(0)
    out = []
    keys = sorted({(r["droplets"], r["blockage"]) for r in rows})
    for k, b in keys:
        R = [r for r in rows if r["droplets"] == k and r["blockage"] == b]
        base = np.array([np.mean(r[METHODS[0]]) for r in R])
        for m in METHODS:
            x = np.array([np.mean(r[m]) for r in R])
            lo, hi = boot_ci(x - base, rng)
            out.append({"droplets": k, "blockage": b, "method": m, "tasks": len(R),
                        "success": round(x.mean(), 4), "vs_joint_pts": round(100 * (x - base).mean(), 1),
                        "ci_lo": round(100 * lo, 1), "ci_hi": round(100 * hi, 1)})
    # single droplet (Experiment 7b) and learned routers (Experiment 7)
    single = []
    ob = os.path.join(HERE, "..", "results", "health_ppo", "optimal_bound.csv")
    sf = os.path.join(HERE, "..", "results", "health_ppo", "summary_final.csv")
    if os.path.exists(ob) and os.path.exists(sf):
        opt = {(r["blockage"], r["method"]): float(r["success_deadline"]) for r in csv.DictReader(open(ob))}
        ppo = {(r["blockage"], r["method"]): float(r["deadline_mean"]) for r in csv.DictReader(open(sf))}
        for bl in sorted({b_ for b_, _ in opt}):
            single.append({"blockage": float(bl), "Health-aware A*": opt[(bl, "Health-aware A*")],
                           "Exact optimum": opt[(bl, "Deadline-optimal (exact)")],
                           "Best PPO": ppo.get((bl, "Health-aware PPO (new, warm start)"), float("nan"))})
    with open(os.path.join(OUT, "headroom_multi.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=out[0].keys()); w.writeheader(); w.writerows(out)
    if single:
        with open(os.path.join(OUT, "headroom_single.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=single[0].keys()); w.writeheader(); w.writerows(single)
    for r in out:
        print(f"{r['droplets']} droplets {r['blockage']:.0%} {r['method']:<34} {r['success']:.3f} "
              f"({r['vs_joint_pts']:+.1f} pts, 95% CI {r['ci_lo']:+.1f} to {r['ci_hi']:+.1f})")
    for r in single:
        print(f"single {r['blockage']:.0%}: HA* {r['Health-aware A*']:.0f}  optimum {r['Exact optimum']:.0f}  "
              f"best PPO {r['Best PPO']:.1f}  (of 300)")
    plot(out, single)


def plot(out, single):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = sorted({r["droplets"] for r in out})
    fig, axes = plt.subplots(1, 1 + len(ks), figsize=(5.2 * (1 + len(ks)), 4.2))
    ax = axes[0]
    if single:
        lv = [100 * r["blockage"] for r in single]
        for key, c, mk in (("Health-aware A*", "#2a7ab9", "o"), ("Exact optimum", "#222222", "s"), ("Best PPO", "#d9822b", "^")):
            ax.plot(lv, [r[key] / 3 for r in single], marker=mk, color=c, label=key)
        ax.set_xlabel("Blocked electrodes (%)"); ax.set_ylabel("Tasks on time (%)")
        ax.set_title("One droplet (12x12, Exps 7/7b)", fontsize=10); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    colors = ["#2a7ab9", "#8bb8de", "#999999", "#c45a5a", "#222222"]
    for ax, k in zip(axes[1:], ks):
        R = [r for r in out if r["droplets"] == k]
        lv = sorted({r["blockage"] for r in R})
        wdt = 0.8 / len(METHODS)
        for j, m in enumerate(METHODS):
            v = [100 * next(r["success"] for r in R if r["blockage"] == b and r["method"] == m) for b in lv]
            pos = np.arange(len(lv)) + (j - (len(METHODS) - 1) / 2) * wdt
            ax.bar(pos, v, wdt, color=colors[j], label=m)
        ax.set_xticks(np.arange(len(lv)), [f"{100 * b:.0f}" for b in lv])
        ax.set_xlabel("Blocked electrodes (%)"); ax.set_ylabel("Tasks with every droplet on time (%)")
        ax.set_title(f"{k} droplets at once (30x30, Exp 13 tasks)", fontsize=10)
        ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=6.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "rl_headroom.png"), dpi=200)
    print("saved", os.path.join(OUT, "rl_headroom.png"))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--droplets", type=int, nargs="+", default=[2, 3])
    p.add_argument("--levels", type=float, nargs="+", default=[0.2, 0.3, 0.4])
    p.add_argument("--n", type=int, default=100)
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--size", type=int, default=30)
    p.add_argument("--slack", type=float, default=1.5)
    p.add_argument("--tag", default="all")
    p.add_argument("--summary", action="store_true")
    a = p.parse_args()
    summary() if a.summary else run(a)
