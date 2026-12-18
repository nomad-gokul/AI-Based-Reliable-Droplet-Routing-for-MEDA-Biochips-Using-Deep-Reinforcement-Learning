"""
Experiment 24 - Which deadline for the multi-droplet track? (benchmark backlog item P1b)

Same tasks as Experiments 12 and 13 (30x30 chip, 12-electrode shape-changing droplets, 2 and 3
droplets, 10-80 % blocked, 200 tasks per setting, identical seeds). Every reference router is run
once per task with the 10x ("eventually") budget and its finishing time is stored. The routers use
the budget only as the loop limit (nothing in them depends on it), so a task is solved on time at
deadline s*T exactly when it is solved by the 10x run at a time t < ceil(s*T). This gives the
on-time success for several deadlines from one run.

Routers (all from medaroute/multi.py):
  Health-aware A* (fixed shape), sequential    cost "health", no reshaping
  Velocity-aware routing [Shiro 2022], seq.    cost "time", reshaping
  Sequential reshaping (Experiment 12)          cost "health_time", reshaping
  Joint planning + joint re-planning (Exp 13)   CBS + action dependency graph, sequential fallback

Sanity check: the 1.5x counts are compared with the stored Experiment 13 table.

  python experiments/exp24_multi_deadline.py --procs 14
  python experiments/exp24_multi_deadline.py --summary
Outputs: results/multi_deadline/
"""
import argparse, csv, math, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute.shapes import ShapeChip, shape_library, plan
from medaroute.multi import sample_task, route_sequential, cbs, execute_joint

OUT = os.path.join(ROOT, "results", "multi_deadline")
SIZE, N, NO_DEADLINE = 30, 200, 10.0
SLACKS = [1.5, 1.75, 2.0, 2.5, 3.0]
SHAPES = shape_library(12)
BASE = SHAPES.index((3, 4))
HA, SH = "Health-aware A* (fixed shape) (sequential)", "Velocity-aware routing [Shiro 2022] (sequential)"
SEQ, JOINT = "Sequential reshaping (Experiment 12)", "Joint planning + joint re-planning (new)"
METHODS = [HA, SH, SEQ, JOINT]


def one(job):
    k, b, i = job
    seed = 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + i
    rng = np.random.default_rng(seed)
    health = np.where(rng.random((SIZE, SIZE)) < b, 0.0, 1.0)
    chip = ShapeChip(health, SHAPES)
    S, G = sample_task(rng, k, SIZE, chip, BASE)
    T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
    budget = math.ceil(NO_DEADLINE * T)
    row = {"droplets": k, "blockage": b, "task": i, "T": T}
    t0 = time.time()
    for m, (cost, rs) in ((HA, ("health", False)), (SH, ("time", True)), (SEQ, ("health_time", True))):
        ok, t = route_sequential(chip, S, G, cost, rs, budget, np.random.default_rng(seed + 1))
        row[m + "|ok"], row[m + "|t"] = int(ok), t
    paths, _, _ = cbs(chip, S, G, "health_time", True)
    r = np.random.default_rng(seed + 1)
    if not paths:
        ok, t = route_sequential(chip, S, G, "health_time", True, budget, r)
    else:
        ok, t, _ = execute_joint(chip, S, G, paths, budget, r,
                                 replan=lambda st: cbs(chip, st, G, "health_time", True)[0])
    row[JOINT + "|ok"], row[JOINT + "|t"] = int(ok), t
    row["seconds"] = round(time.time() - t0, 2)
    return row


def run(procs, levels, ks):
    os.makedirs(OUT, exist_ok=True)
    jobs = [(k, b, i) for k in ks for b in levels for i in range(N)]
    jobs.sort(key=lambda j: -(j[0] * 10 + j[1]))          # slow settings first
    rows, t0 = [], time.time()
    fn = os.path.join(OUT, "per_task.csv")
    with Pool(procs) as pool:
        for n_done, row in enumerate(pool.imap_unordered(one, jobs, chunksize=1), 1):
            rows.append(row)
            if n_done % 50 == 0 or n_done == len(jobs):
                print(f"{n_done}/{len(jobs)} tasks, {time.time() - t0:.0f} s", flush=True)
                with open(fn, "w", newline="") as f:       # restartable checkpoint of what is done
                    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader()
                    w.writerows(sorted(rows, key=lambda r: (r["droplets"], r["blockage"], r["task"])))
    print("saved", fn)


def tier(s_on, s_ev):
    if s_on >= 0.85:
        return "easy"
    if s_on >= 0.40:
        return "medium"
    if s_on >= 0.10:
        return "hard"
    return "stress" if s_ev >= 0.50 else "excluded"


def summary():
    rows = list(csv.DictReader(open(os.path.join(OUT, "per_task.csv"))))
    ref = {(int(r["droplets"]), round(float(r["blockage"]), 2), r["method"]): r for r in
           csv.DictReader(open(os.path.join(ROOT, "results", "joint_multi", "joint_multi_results.csv")))}
    settings = sorted({(int(r["droplets"]), round(float(r["blockage"]), 2)) for r in rows})
    out, tiers, check = [], [], []
    for k, b in settings:
        rs = [r for r in rows if int(r["droplets"]) == k and round(float(r["blockage"]), 2) == b]
        n = len(rs)
        per = {}
        for m in METHODS:
            ok = np.array([int(r[m + "|ok"]) for r in rs]); t = np.array([int(r[m + "|t"]) for r in rs])
            T = np.array([int(float(r["T"])) for r in rs])
            on = {s: int((ok & (t < np.ceil(s * T))).sum()) for s in SLACKS}
            per[m] = (on, int(ok.sum()))
            out.append({"droplets": k, "blockage": b, "method": m, "n": n, "eventual": int(ok.sum()),
                        **{f"on_time_{s}x": on[s] for s in SLACKS}})
            rr = ref.get((k, b, m))
            if rr:
                check.append({"droplets": k, "blockage": b, "method": m,
                              "exp13_deadline": int(rr["success_deadline"]), "exp24_1.5x": on[1.5],
                              "exp13_eventual": int(rr["success_no_deadline"]), "exp24_eventual": int(ok.sum())})
        ev = max(v[1] for v in per.values()) / n
        trow = {"droplets": k, "blockage": b}
        for s in SLACKS:
            bm = max(METHODS, key=lambda m: (per[m][0][s], per[m][1]))
            s_on = per[bm][0][s] / n
            trow[f"best_{s}x"] = round(s_on, 3); trow[f"tier_{s}x"] = tier(s_on, ev)
            trow[f"router_{s}x"] = "joint" if bm == JOINT else bm.split(" (")[0].split(" [")[0]
        trow["best_eventual"] = round(ev, 3)
        tiers.append(trow)
    for name, data in (("on_time_by_deadline.csv", out), ("tiers_by_deadline.csv", tiers), ("sanity_vs_exp13.csv", check)):
        with open(os.path.join(OUT, name), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    print("tiers (best on-time success / tier) per deadline")
    print("k  block  " + "  ".join(f"{s:>5}x            " for s in SLACKS) + " eventual")
    for t in tiers:
        print(f"{t['droplets']}  {t['blockage']:.0%}   " + "  ".join(
            f"{t[f'best_{s}x']:.3f} {t[f'tier_{s}x']:<9}" for s in SLACKS) + f"  {t['best_eventual']:.3f}")
    for s in SLACKS:
        c = {x: sum(t[f"tier_{s}x"] == x for t in tiers) for x in ("easy", "medium", "hard", "stress", "excluded")}
        print(f"{s}x: " + ", ".join(f"{x} {v}" for x, v in c.items()))
    mism = [c for c in check if c["exp13_deadline"] != c["exp24_1.5x"] or c["exp13_eventual"] != c["exp24_eventual"]]
    print(f"sanity vs Exp 13: {len(check) - len(mism)}/{len(check)} rows identical")
    for c in mism:
        print("  differs:", c)
    plot(out, settings)


def plot(out, settings):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = sorted({k for k, _ in settings})
    fig, axes = plt.subplots(1, len(ks), figsize=(6.5 * len(ks), 4.2), squeeze=False)
    colors = {1.5: "#9ecae1", 1.75: "#6baed6", 2.0: "#3182bd", 2.5: "#08519c", 3.0: "#08306b"}
    for ax, k in zip(axes[0], ks):
        lv = sorted(b for kk, b in settings if kk == k)
        for s in SLACKS:
            y = [max(r[f"on_time_{s}x"] for r in out if r["droplets"] == k and r["blockage"] == b) / N for b in lv]
            ax.plot([100 * b for b in lv], y, "o-", color=colors[s], label=f"deadline {s}x")
        ev = [max(r["eventual"] for r in out if r["droplets"] == k and r["blockage"] == b) / N for b in lv]
        ax.plot([100 * b for b in lv], ev, "k--", label="eventually (10x)")
        for y0, lab in ((0.85, "easy"), (0.40, "medium"), (0.10, "hard")):
            ax.axhline(y0, color="grey", lw=0.6, ls=":"); ax.text(11, y0 + 0.01, f"{lab} >=", fontsize=7, color="grey")
        ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel("Best router's success rate")
        ax.set_title(f"{k} droplets: best reference router, by deadline", fontsize=10)
        ax.set_ylim(0, 1.05); ax.grid(alpha=0.3); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "multi_deadline.png"), dpi=170); plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--procs", type=int, default=14)
    p.add_argument("--levels", type=float, nargs="+", default=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    p.add_argument("--droplets", type=int, nargs="+", default=[2, 3])
    p.add_argument("--summary", action="store_true")
    a = p.parse_args()
    summary() if a.summary else run(a.procs, a.levels, a.droplets)
