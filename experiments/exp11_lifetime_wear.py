"""
Experiment 11 - Chip lifetime with reshaping, and wear-anticipating routing.

One chip runs many back-to-back tasks between 6 fixed sites (as in Experiment 3)
and wears out with use: half of the electrodes are degradable, each with a decay
factor in [0.6, 1.0]; every 50 actuation time steps its health is multiplied by
that factor. Droplets are the 12-electrode, shape-changing droplets of
Experiment 10 (speed depends on shape; see medaroute/shapes.py). A droplet
actuates the electrodes under it for every time step it spends on a move.

Routers:
  Health-aware A* (fixed shape)          reacts to the current health
  Velocity-aware routing [Shiro 2022]    reshaping, ignores health
  Health- and velocity-aware reshaping   Experiment 10's router
  + wear anticipation (new)              also avoids electrodes that are likely to
                                         wear fast. The controller estimates each
                                         electrode's decay factor from its own
                                         actuation history and the sensed health
                                         (d = health ** (1 / decay events so far)),
                                         and multiplies a step's cost by
                                         1 + lambda * mean(1 - d) over the footprint.

A task succeeds if the droplet arrives within 1.5x the least possible time.

  python experiments/exp11_lifetime_wear.py --chips 0 1      # one window per few chips
  python experiments/exp11_lifetime_wear.py --summary
Outputs: results/lifetime_wear/
"""
import argparse, csv, glob, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import ShapeChip, FrontierChip, elfar_degradation, shape_library, plan, execute

p = argparse.ArgumentParser()
p.add_argument("--chips", type=int, nargs="+", default=[0])
p.add_argument("--tasks", type=int, default=1500)
p.add_argument("--size", type=int, default=30)
p.add_argument("--lam", type=float, default=5.0)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--summary", action="store_true")
p.add_argument("--model", choices=["simple", "elfar"], default="simple",
               help="simple: this repo's decay model; elfar: D = tau ** (n / c) with Elfar et al.'s measured "
                    "parameters, frontier-set move success and a 3-bit health sensor (results_wear_elfar/)")
p.add_argument("--out", default=None)
args = p.parse_args()
args.out = args.out or os.path.join(HERE, "..", "results", "lifetime_wear" + ("_elfar" if args.model == "elfar" else ""))
os.makedirs(args.out, exist_ok=True)
THRESH, PRIOR_D = 50, 0.9          # actuations per decay event; prior mean decay factor
METHODS = ["Health-aware A* (fixed shape)", "Velocity-aware routing [Shiro 2022]",
           "Health- and velocity-aware reshaping", "+ wear anticipation (new)"]
COLORS = ["tab:orange", "tab:purple", "tab:red", "tab:green"]


class WearingChip:
    def __init__(self, seed, size, shapes):
        rng = np.random.default_rng(seed)
        self.decay = np.where(rng.random((size, size)) < 0.5, rng.uniform(0.6, 1.0, (size, size)), 1.0)
        self.health = np.ones((size, size))
        self.usage = np.zeros((size, size), np.int64)       # since the last decay event
        self.events = np.zeros((size, size), np.int64)      # decay events so far (known to the controller)
        if args.model == "elfar":
            self.tau, self.c = elfar_degradation(rng, size, size)
            self.n = np.zeros((size, size))                  # actuations so far
            self.chip = FrontierChip(self.health, shapes, bits=3)
        else:
            self.chip = ShapeChip(self.health, shapes)

    def wear(self, cur, v, dur):
        if args.model == "elfar":                            # the electrodes pulling the droplet are actuated
            ys, xs = self.chip.footprint(v)
            self.n[ys, xs] += dur
            self.health[ys, xs] = self.tau[ys, xs] ** (self.n[ys, xs] / self.c[ys, xs])
            return
        ys, xs = self.chip.footprint(v if v[2] != cur[2] else cur)   # simple model: the droplet's footprint
        self.usage[ys, xs] += dur
        hit = self.usage >= THRESH
        if hit.any():
            k = self.usage[hit] // THRESH
            self.health[hit] *= self.decay[hit] ** k
            self.events[hit] += k
            self.usage[hit] -= k * THRESH

    def used(self):
        return self.n > 0 if args.model == "elfar" else self.events + self.usage > 0

    def refresh(self):
        self.chip.h = self.health
        self.chip.refresh()

    def fragility(self):
        """Estimated 1 - decay factor per electrode, from sensed health and the
        number of decay events the controller has caused (prior if none yet).
        Elfar model: the same quantity for 50 actuations, from the per-actuation
        decay rate the controller can infer from sensed health and its own count."""
        if args.model == "elfar":
            obs = np.clip(self.chip.obs, 1e-3, 1.0)
            rate = np.where(self.n > 0, -np.log(obs) / np.maximum(self.n, 1), -np.log(0.6) / 650)
            return 1.0 - np.exp(-50 * rate)
        d = np.full(self.health.shape, PRIOR_D)
        seen = self.events > 0
        d[seen] = np.clip(self.health[seen], 1e-6, 1) ** (1.0 / self.events[seen])
        return 1.0 - d


def make_ports(rng, size, hh, ww, n=6, sep=8):
    ports = []
    while len(ports) < n:
        q = (int(rng.integers(0, size - hh + 1)), int(rng.integers(0, size - ww + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= sep for r in ports):
            ports.append(q)
    return ports


def run_chip(c, method, shapes, base):
    rng = np.random.default_rng(10_000 + c)
    W = WearingChip(20_000 + c, args.size, shapes)
    ports = make_ports(rng, args.size, *shapes[base])
    order = [tuple(rng.choice(len(ports), 2, replace=False)) for _ in range(args.tasks)]
    exec_rng = np.random.default_rng(30_000 + c)
    succ, times = [], []
    for i, j in order:
        s, g = (*ports[i], base), (*ports[j], base)
        ref = plan(W.chip, s, g, "time", True)
        T = sum(d for _, d, _ in ref)
        if method == METHODS[0]:
            path = plan(W.chip, s, g, "health", False)
        elif method == METHODS[1]:
            path = plan(W.chip, s, g, "time", True)
        elif method == METHODS[2]:
            path = plan(W.chip, s, g, "health_time", True)
        else:
            fr = W.fragility()
            tabs = []
            c_ = np.pad(fr, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
            for hh, ww in shapes:
                tabs.append((c_[hh:, ww:] - c_[:-hh, ww:] - c_[hh:, :-ww] + c_[:-hh, :-ww]) / (hh * ww))
            path = plan(W.chip, s, g, "health_time", True, extra=lambda v: 1.0 + args.lam * tabs[v[2]][v[0], v[1]])
        ok, t, _ = execute(W.chip, s, path, math.ceil(args.slack * T), exec_rng, wear=W.wear)
        succ.append(ok); times.append(t)
        W.refresh()
    succ = np.array(succ)
    first_fail = int(np.argmin(succ)) if (~succ).any() else len(succ)
    return {"chip": c, "method": method, "tasks": len(succ), "success": succ.mean(),
            "tasks_before_first_failure": first_fail,
            "success_last_500": succ[-500:].mean(),
            "dead_electrodes": int((W.health < 0.1).sum()),
            "mean_health_used": float(W.health[W.used()].mean()),
            "electrodes_used": int(W.used().sum()),
            "total_time": int(np.sum(times))}, succ


def run():
    shapes = shape_library(12)
    base = shapes.index((3, 4))
    for c in args.chips:
        rows, curves = [], {}
        for m in METHODS:
            r, succ = run_chip(c, m, shapes, base)
            rows.append(r); curves[m] = succ
            print(f"chip {c}  {m:<40} success {r['success']:.3f}  first failure at task {r['tasks_before_first_failure']:>4}  "
                  f"last 500 {r['success_last_500']:.3f}  dead {r['dead_electrodes']:>3}  used {r['electrodes_used']}", flush=True)
        with open(os.path.join(args.out, f"chip{c}.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
        np.savez_compressed(os.path.join(args.out, f"chip{c}_curves.npz"),
                            **{f"m{k}": curves[m] for k, m in enumerate(METHODS)})


def summary():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    files = sorted(glob.glob(os.path.join(args.out, "chip*.csv")))
    rows = [r for f in files for r in csv.DictReader(open(f))]
    chips = sorted({int(r["chip"]) for r in rows})
    keys = ["success", "tasks_before_first_failure", "success_last_500", "dead_electrodes",
            "mean_health_used", "electrodes_used", "total_time"]
    summ = []
    for m in METHODS:
        R = [r for r in rows if r["method"] == m]
        d = {"method": m, "chips": len(R)}
        for k in keys:
            v = np.array([float(r[k]) for r in R]); d[f"{k}_mean"] = v.mean(); d[f"{k}_std"] = v.std()
        summ.append(d)
        print(f"{m:<40} success {d['success_mean']:.3f} ± {d['success_std']:.3f}  first failure "
              f"{d['tasks_before_first_failure_mean']:.0f}  last 500 {d['success_last_500_mean']:.3f}  "
              f"dead {d['dead_electrodes_mean']:.0f}")
    with open(os.path.join(args.out, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=summ[0].keys()); w.writeheader(); w.writerows(summ)
    # wins per chip of the new router over the reactive one
    better = sum(float(next(r["success"] for r in rows if int(r["chip"]) == c and r["method"] == METHODS[3])) >
                 float(next(r["success"] for r in rows if int(r["chip"]) == c and r["method"] == METHODS[2]))
                 for c in chips)
    print(f"wear anticipation beats the reactive reshaping router on {better}/{len(chips)} chips")

    fig, axes = plt.subplots(1, 2, figsize=(14, 4.6), gridspec_kw=dict(width_ratios=[1.6, 1]))
    ax = axes[0]
    for k, m in enumerate(METHODS):
        cs = [np.load(os.path.join(args.out, f"chip{c}_curves.npz"))[f"m{k}"].astype(float) for c in chips]
        mean = np.mean(cs, 0); w = 100
        ax.plot(np.arange(w, len(mean) + 1), np.convolve(mean, np.ones(w) / w, "valid"), color=COLORS[k], label=m)
    ax.set_xlabel("Task number on the same chip"); ax.set_ylabel("Success rate (rolling 100 tasks)")
    ax.set_ylim(0, 1.02); ax.grid(alpha=0.3); ax.legend(fontsize=8)
    ax.set_title(f"Chip lifetime: {len(chips)} chips, {args.size}x{args.size}, 50% degradable, mean over chips", fontsize=9)
    ax = axes[1]
    vals = [s["success_mean"] for s in summ]; errs = [s["success_std"] for s in summ]
    bars = ax.bar(range(len(METHODS)), vals, yerr=errs, color=COLORS, capsize=3)
    ax.bar_label(bars, fmt="%.2f", fontsize=8)
    ax.set_xticks(range(len(METHODS)), ["Health-aware A*\n(fixed shape)", "Velocity-aware routing\n[Shiro 2022]",
                                    "Health- and velocity-\naware reshaping", "+ wear\nanticipation"], fontsize=7)
    ax.set_ylabel("Share of all tasks that met the deadline"); ax.set_ylim(0, 1.05); ax.grid(axis="y", alpha=0.3)
    ax.set_title("Overall success (error bars: std over chips)", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "lifetime_wear.png"), dpi=200); plt.close(fig)
    print("saved to", args.out)


if __name__ == "__main__":
    summary() if args.summary else run()
