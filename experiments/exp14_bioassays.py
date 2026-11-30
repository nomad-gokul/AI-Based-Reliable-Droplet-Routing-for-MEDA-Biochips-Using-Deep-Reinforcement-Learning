"""
Experiment 14 - Published bioassays on a degrading MEDA chip.

Bioassays: the benchmark sequencing graphs distributed with the UCR DMFB static
synthesis simulator (MFSimStatic, github.com/UCRMicrofluidics), the standard
benchmarks of DMFB/MEDA synthesis papers:
  in-vitro   Multiplexed in-vitro diagnostics, 4 samples x 4 reagents (B2/InVitro_Ex5_4s_4r)
  protein    Protein (Bradford) assay with serial dilution (B3/MixSplit/Protein)
  pcr        PCR mixing tree (B1/MixSplit/PCR)
The files are downloaded into data/assays/ on first use (academic non-commercial
licence; they are not redistributed in this repository).

Chip: Elfar et al.'s degradation model (D = tau ** (n / c), tau in [0.5, 0.7],
c in [500, 800]; frontier-set move success; 3-bit health sensor), 12-electrode
shape-changing droplets with shape-dependent speed (medaroute/shapes.py).

Synthesis (the same for every router): one reservoir per fluid on the chip edge,
4 mixer sites and 2 detector sites inside, one output port; operations run in the
order of the graph, one droplet transport at a time. A MIX merges its two input
droplets at a free mixer, a SPLIT leaves two droplets at its site, DETECT holds
the droplet at a detector, OUTPUT sends it to the output port. Mixing and
detecting take 5 time steps and actuate the module electrodes. All droplets are
routed as 12-electrode droplets (volume changes from mixing are not modelled).

The bioassay is run again and again on the same chip, as in Elfar et al.'s
probability-of-success experiments. A run succeeds if it finishes within
1.5x its ideal time (every transport at its least possible time on a fresh chip,
plus operation times); a transport that cannot finish within 10x its least time
aborts the run.

  python experiments/exp14_bioassays.py --assay invitro --chips 0
  python experiments/exp14_bioassays.py --summary
Outputs: results/bioassays/
"""
import argparse, csv, glob, math, os, re, sys, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute.shapes import FrontierChip, elfar_degradation, shape_library, plan, execute

ASSAYS = {
    "invitro": "B2/InVitro_Ex5_4s_4r.txt",
    "protein": "B3/MixSplit/Protein.txt",
    "pcr": "B1/MixSplit/PCR.txt",
}
URL = "https://raw.githubusercontent.com/UCRMicrofluidics/MFSimStatic/master/MFSimStatic/Assays/"
METHODS = {   # name: (cost, reshape)
    "A* (fixed shape)": ("unit", False),
    "Health-aware A* (fixed shape)": ("health", False),
    "Exact MEDA routing [Keszocze 2017]": ("unit", True),
    "Velocity-aware routing [Shiro 2022]": ("time", True),
    "Health- and velocity-aware reshaping (new)": ("health_time", True),
}
COLORS = ["tab:blue", "tab:orange", "tab:olive", "tab:purple", "tab:red"]

p = argparse.ArgumentParser()
p.add_argument("--assay", choices=list(ASSAYS), default="invitro")
p.add_argument("--chips", type=int, nargs="+", default=[0])
p.add_argument("--runs", type=int, default=60)
p.add_argument("--size", type=int, default=24)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--op_time", type=int, default=5)
p.add_argument("--summary", action="store_true")
p.add_argument("--out", default=os.path.join(ROOT, "results", "bioassays"))
args = p.parse_args()
os.makedirs(args.out, exist_ok=True)
SHAPES = shape_library(12)
BASE = SHAPES.index((3, 4))


def load_dag(name):
    """Parse an MFSimStatic DAG file: NODE (id, TYPE, ...) and EDGE (from, to)."""
    path = os.path.join(ROOT, "data", "assays", os.path.basename(ASSAYS[name]))
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(URL + ASSAYS[name], path)
    nodes, preds = {}, {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"\s*NODE\s*\((.*)\)", line)
        if m:
            f = [x.strip() for x in m.group(1).split(",")]
            nodes[int(f[0])] = (f[1].upper(), f[2])
            preds.setdefault(int(f[0]), [])
        m = re.match(r"\s*EDGE\s*\((\d+)\s*,\s*(\d+)\)", line)
        if m:
            preds.setdefault(int(m.group(2)), []).append(int(m.group(1)))
    order, seen = [], set()

    def visit(n):                                   # topological order, by node id
        if n in seen:
            return
        seen.add(n)
        for q in sorted(preds.get(n, [])):
            visit(q)
        order.append(n)
    for n in sorted(nodes):
        visit(n)
    return nodes, preds, order


def layout(fluids, size):
    """Reservoirs spread along the chip edge, modules on an inner grid."""
    h, w = SHAPES[BASE]
    edge = []
    for t in np.linspace(0, 1, len(fluids) + 2)[1:-1]:          # top and bottom edges, alternating
        x = int(round(t * (size - w)))
        edge.append(x)
    res = {f: ((0 if i % 2 == 0 else size - h), edge[i], BASE) for i, f in enumerate(fluids)}
    inner = [(int(size * a), int(size * b)) for a in (0.28, 0.6) for b in (0.12, 0.38, 0.62)]
    sites = [(min(y, size - h), min(x, size - w), BASE) for y, x in inner]
    mixers, detectors = sites[:4], sites[4:6]
    output = (size // 2 - h // 2, size - w, BASE)                # right edge
    return res, mixers, detectors, output


def run_assay(chip, wear, nodes, preds, order, cost, reshape, rng, ideal=None):
    """Execute the bioassay once. Returns (finished, total time, per-transport least times)."""
    fluids = sorted({v[1] for v in nodes.values() if v[0] == "DISPENSE"})
    res, mixers, detectors, output = layout(fluids, chip.H)
    where = {}                         # node id -> list of droplet states it produced
    t_total, mix_i, det_i, ideal_parts = 0, 0, 0, []

    def transport(src, dst):
        nonlocal t_total
        if src == dst:
            return True
        ref = plan(chip, src, dst, "time", True)
        if ref is None:
            return False
        T = sum(d for _, d, _ in ref)
        ideal_parts.append(T)
        path = plan(chip, src, dst, cost, reshape)
        ok, t, _ = execute(chip, src, path, 10 * T, rng, wear=wear)
        t_total += t
        chip.refresh()
        return ok

    def hold(site):                    # mixing / detecting actuates the module electrodes
        nonlocal t_total
        wear(site, site, args.op_time)
        t_total += args.op_time
        chip.refresh()

    for n in order:
        typ, arg = nodes[n]
        ins = [where[q].pop() for q in preds.get(n, []) if where.get(q)]
        if typ == "DISPENSE":
            where[n] = [res[arg]]
        elif typ == "MIX":
            site = mixers[mix_i % len(mixers)]; mix_i += 1
            for d in ins:
                if not transport(d, site):
                    return False, t_total, ideal_parts
            hold(site); where[n] = [site]
        elif typ == "SPLIT":
            site = ins[0] if ins else mixers[0]
            where[n] = [site, site]
        elif typ == "DETECT":
            site = detectors[det_i % len(detectors)]; det_i += 1
            for d in ins:
                if not transport(d, site):
                    return False, t_total, ideal_parts
            hold(site); where[n] = [site]
        elif typ == "OUTPUT":
            for d in ins:
                if not transport(d, output):
                    return False, t_total, ideal_parts
            where[n] = []
        else:
            where[n] = ins
    return True, t_total, ideal_parts


class ElfarChip:
    def __init__(self, seed, size):
        rng = np.random.default_rng(seed)
        self.tau, self.c = elfar_degradation(rng, size, size)
        self.n = np.zeros((size, size))
        self.health = np.ones((size, size))
        self.chip = FrontierChip(self.health, SHAPES, bits=3)

    def wear(self, cur, v, dur):
        ys, xs = self.chip.footprint(v)
        self.n[ys, xs] += dur
        self.health[ys, xs] = self.tau[ys, xs] ** (self.n[ys, xs] / self.c[ys, xs])


def run():
    nodes, preds, order = load_dag(args.assay)
    # ideal time: least possible transport times on a fresh chip, plus operation times
    fresh = ElfarChip(0, args.size)
    _, _, parts = run_assay(fresh.chip, lambda *a: None, nodes, preds, order, "time", True,
                            np.random.default_rng(0))
    n_ops = sum(1 for v in nodes.values() if v[0] in ("MIX", "DETECT"))
    ideal = sum(parts) + n_ops * args.op_time
    kmax = math.ceil(args.slack * ideal)
    print(f"{args.assay}: {len(nodes)} operations, {len(parts)} transports, ideal time {ideal}, "
          f"limit {kmax}", flush=True)
    for c in args.chips:
        rows = []
        for m, (cost, reshape) in METHODS.items():
            E = ElfarChip(50_000 + c, args.size)
            rng = np.random.default_rng(60_000 + c)
            ok_runs, times = [], []
            for r in range(args.runs):
                fin, t, _ = run_assay(E.chip, E.wear, nodes, preds, order, cost, reshape, rng)
                ok_runs.append(fin and t <= kmax); times.append(t if fin else np.nan)
            ok = np.array(ok_runs)
            first = int(np.argmin(ok)) if (~ok).any() else len(ok)
            rows.append({"assay": args.assay, "chip": c, "method": m, "runs": args.runs, "ideal_time": ideal,
                         "limit": kmax, "successful_runs": int(ok.sum()), "runs_before_first_failure": first,
                         "mean_time_finished": float(np.nanmean(times)) if np.isfinite(times).any() else float("nan"),
                         "mean_time_first10": float(np.nanmean(times[:10])) if np.isfinite(times[:10]).any() else float("nan"),
                         "success_curve": "".join("1" if x else "0" for x in ok)})
            print(f"{args.assay} chip {c}  {m:<44} successful runs {ok.sum():>3}/{args.runs}  first failure at run "
                  f"{first:>3}  time of first 10 runs {rows[-1]['mean_time_first10']:.0f}", flush=True)
        with open(os.path.join(args.out, f"{args.assay}_chip{c}.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)


def summary():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = [r for f in sorted(glob.glob(os.path.join(args.out, "*_chip*.csv"))) for r in csv.DictReader(open(f))]
    assays = [a for a in ASSAYS if any(r["assay"] == a for r in rows)]
    summ = []
    fig, axes = plt.subplots(2, len(assays), figsize=(6 * len(assays), 8.5), squeeze=False)
    for col, a in enumerate(assays):
        R = [r for r in rows if r["assay"] == a]
        chips = sorted({r["chip"] for r in R})
        ax = axes[0][col]
        for j, m in enumerate(METHODS):
            curves = np.array([[int(ch) for ch in r["success_curve"]] for r in R if r["method"] == m], float)
            mean = curves.mean(0)
            ax.plot(np.arange(1, len(mean) + 1), np.cumsum(mean), color=COLORS[j], label=m)
            s = np.array([float(r["successful_runs"]) for r in R if r["method"] == m])
            f_ = np.array([float(r["runs_before_first_failure"]) for r in R if r["method"] == m])
            t10 = np.array([float(r["mean_time_first10"]) for r in R if r["method"] == m])
            summ.append({"assay": a, "method": m, "chips": len(s), "runs": R[0]["runs"],
                         "ideal_time": R[0]["ideal_time"], "limit": R[0]["limit"],
                         "successful_runs_mean": s.mean(), "successful_runs_min": s.min(), "successful_runs_max": s.max(),
                         "runs_before_first_failure_mean": f_.mean(), "time_first10_mean": np.nanmean(t10)})
        ax.set_xlabel("Bioassay run on the same chip"); ax.set_ylabel("Successful runs so far (mean over chips)")
        ax.set_title(f"{a}: {len(chips)} chips, limit {R[0]['limit']} time steps (1.5x ideal)", fontsize=9)
        ax.grid(alpha=0.3); ax.legend(fontsize=6.5)
        ax = axes[1][col]
        S = [s for s in summ if s["assay"] == a]
        vals = [s["successful_runs_mean"] for s in S]
        err = [[s["successful_runs_mean"] - s["successful_runs_min"] for s in S],
               [s["successful_runs_max"] - s["successful_runs_mean"] for s in S]]
        bars = ax.bar(range(len(S)), vals, yerr=err if len(chips) > 1 else None, color=COLORS, capsize=3)
        ax.bar_label(bars, fmt="%.1f", fontsize=8)
        ax.set_xticks(range(len(S)), ["A*\n(fixed)", "Health-aware\nA* (fixed)", "Keszocze\n2017", "Shiro\n2022", "New"],
                      fontsize=8)
        ax.set_ylabel(f"Successful runs (of {R[0]['runs']})"); ax.grid(axis="y", alpha=0.3)
        ax.set_title(f"{a}: successful bioassay runs per chip (bars: min-max over chips)", fontsize=9)
    fig.suptitle("Published bioassays (UCR MFSimStatic benchmarks) on a degrading 24x24 MEDA chip, "
                 "Elfar et al. degradation model", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(args.out, "bioassays.png"), dpi=200); plt.close(fig)
    with open(os.path.join(args.out, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=summ[0].keys()); w.writeheader(); w.writerows(summ)
    for s in summ:
        print(f"{s['assay']:<8} {s['method']:<44} successful runs {s['successful_runs_mean']:.1f} "
              f"(min {s['successful_runs_min']:.0f}, max {s['successful_runs_max']:.0f})  first failure "
              f"{s['runs_before_first_failure_mean']:.1f}  time {s['time_first10_mean']:.0f}")
    print("saved to", args.out)


if __name__ == "__main__":
    summary() if args.summary else run()
