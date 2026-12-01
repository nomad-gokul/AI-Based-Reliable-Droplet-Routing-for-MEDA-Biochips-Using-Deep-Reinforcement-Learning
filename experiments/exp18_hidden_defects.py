"""
Experiment 18 - Electrode defects that health sensing cannot see.

Same lifetime set-up as Experiment 15 (fixed sites, a long sequence of routing
jobs, Elfar et al.'s measured wear model, reads charge electrodes), plus a share of
"hidden" defective electrodes: dead when actuated, healthy when read (Elfar et al.,
IEEE TCAD 2023: ~5% on their boards, not sensed, not given to the router).
Methods: see medaroute/hidden_faults.py.

  python experiments/exp18_hidden_defects.py --hidden 0.05 --chips 0 1 2 3 4
Outputs: results/hidden_defects/<tag>/runs.jsonl
"""
import argparse, json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import shape_library  # noqa: E402
from medaroute.sensing import lambda_bins, run_job, graph  # noqa: E402
from medaroute.hidden_faults import HiddenChip, DefectRouter, POLICIES  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--size", type=int, default=30)
p.add_argument("--ports", type=int, default=6)
p.add_argument("--tasks", type=int, default=1000)
p.add_argument("--chips", type=int, nargs="+", default=list(range(10)))
p.add_argument("--policies", nargs="+", default=list(POLICIES))
p.add_argument("--hidden", type=float, default=0.05, help="share of hidden defective electrodes")
p.add_argument("--cluster", type=int, default=1, help="defects come in cluster x cluster blocks")
p.add_argument("--prior", type=float, default=0.05, help="defect share the controller assumes")
p.add_argument("--fault", type=float, default=5e-5)
p.add_argument("--bits", type=int, default=2)
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--tag", default=None)
args = p.parse_args()
TAG = args.tag or f"h{args.hidden:g}_c{args.cluster}_p{args.prior:g}_s{args.size}_t{args.tasks}"
OUT = os.path.join(HERE, "..", "results", "hidden_defects", TAG)
os.makedirs(OUT, exist_ok=True)


def make_ports(rng, size, hh, ww, n, sep):
    ports = []
    for _ in range(100_000):
        q = (int(rng.integers(0, size - hh + 1)), int(rng.integers(0, size - ww + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= sep for r in ports):
            ports.append(q)
            if len(ports) == n:
                return ports
    raise RuntimeError("ports")


def run_one(c, policy):
    shapes = shape_library(12)
    base = shapes.index((3, 4))
    rng = np.random.default_rng(10_000 + c)
    ports = make_ports(rng, args.size, *shapes[base], args.ports, max(8, args.size // 4))
    jobs = [tuple(rng.choice(len(ports), 2, replace=False)) for _ in range(args.tasks)]
    G = graph(args.size, shapes)
    ones = np.ones((args.size, args.size))
    chip = HiddenChip(args.size, np.random.default_rng(20_000 + c), hidden=args.hidden,
                      cluster=args.cluster, fault_rate=args.fault)
    router = DefectRouter(policy, args.size, shapes, lambda_bins(), args.fault, args.bits,
                          prior=args.prior, rng=np.random.default_rng(40_000 + c))
    ex = np.random.default_rng(30_000 + c)
    met = np.zeros(args.tasks, bool); got = np.zeros(args.tasks, bool); tt = np.zeros(args.tasks)
    ideal = {}
    t0 = time.time()
    for k, (i, j) in enumerate(jobs):
        s, g = (*ports[i], base), (*ports[j], base)
        if (i, j) not in ideal:
            ideal[(i, j)] = sum(d for _, d, _ in G.plan(ones, s, g, "time", True))
        T = ideal[(i, j)]
        met[k], got[k], tt[k] = run_job(router, chip, s, g, math.ceil(args.slack * T), 10 * T, ex)
    fl, hid = router.flagged(), chip.hidden
    # defects that matter: on cells the controller actually actuated
    used = chip.n > 0
    q = len(jobs) // 4
    return {"chip": c, "policy": policy, "met": float(met.mean()), "got": float(got.mean()),
            "met_first": float(met[:q].mean()), "met_last": float(met[-q:].mean()),
            "time": float(tt.mean()), "reads_per_job": chip.reads / args.tasks,
            "flagged": int(fl.sum()), "true_pos": int((fl & hid).sum()),
            "hidden_used": int((hid & used).sum()), "hidden": int(hid.sum()),
            "secs": round(time.time() - t0, 1)}


if __name__ == "__main__":
    with open(os.path.join(OUT, "config.json"), "w") as fh:
        json.dump(vars(args), fh, indent=1)
    done = set()
    f = os.path.join(OUT, "runs.jsonl")
    if os.path.exists(f):
        done = {(r["chip"], r["policy"]) for r in map(json.loads, open(f))}
    for c in args.chips:
        for pol in args.policies:
            if (c, pol) in done:
                continue
            r = run_one(c, pol)
            with open(f, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            print(f"chip {c:2d} {pol:10s} on-time {r['met']:6.1%} (first {r['met_first']:5.1%} last {r['met_last']:5.1%})"
                  f" delivered {r['got']:6.1%} flagged {r['flagged']:3d} (true {r['true_pos']:3d} of {r['hidden_used']} used/{r['hidden']})"
                  f" reads/job {r['reads_per_job']:6.1f} {r['secs']:5.0f}s", flush=True)
