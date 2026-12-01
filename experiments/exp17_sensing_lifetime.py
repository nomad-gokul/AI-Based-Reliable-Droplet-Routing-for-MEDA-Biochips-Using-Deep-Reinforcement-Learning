"""
Experiment 17 - Sensing-aware routing over a chip's life.

Every method routes the same sequence of jobs between fixed sites (reservoirs /
mixers) on the same fresh chip, whose electrodes wear by actuation AND by health
reads (Liang et al., IEEE TCAD 2020). Methods differ only in which electrodes they
read and when (see medaroute/sensing.py):

  oracle      knows the true health, reads nothing (upper bound, not realisable)
  blind       ignores health, least-time fixed-shape routing (Shiro et al. 2022 style)
  none        belief from move outcomes only, reads nothing
  full_step   reads the whole array before every step (Elfar et al., TCAD 2023)
  full_job    reads the whole array before every job (Elfar et al., DATE 2021)
  periodic    reads the whole array every 25 jobs
  ours        reads only electrodes whose reading can change the route
  ablations   ours_noreshape, ours_nooutcome, route_all (reads every frontier
              electrode of the planned route), random (20 random reads per job)

  python experiments/exp17_sensing_lifetime.py --chips 0 1 2 --tasks 1500
  python experiments/exp17_sensing_lifetime.py --summary
Outputs: results/sensing/<tag>/
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import shape_library, plan, FrontierChip  # noqa: E402
from medaroute.sensing import (TrueChip, Router, lambda_bins, run_job, POLICIES, graph)  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--size", type=int, default=30)
p.add_argument("--ports", type=int, default=6)
p.add_argument("--tasks", type=int, default=1500)
p.add_argument("--chips", type=int, nargs="+", default=list(range(20)))
p.add_argument("--policies", nargs="+", default=list(POLICIES))
p.add_argument("--omega", type=float, default=1.0, help="charge cycles per health read")
p.add_argument("--bits", type=int, default=2, help="health sensor resolution (Elfar DATE 2021: 2)")
p.add_argument("--fault", type=float, default=5e-5, help="sudden-fault hazard per charge cycle")
p.add_argument("--params", choices=["pcb", "sim"], default="pcb",
               help="pcb: tau 0.5-0.7, c 500-800 (Elfar et al. TCAD 2023, measured); "
                    "sim: tau 0.5-0.9, c 200-500 (Elfar et al. DATE 2021 simulations)")
p.add_argument("--defects", type=float, default=0.0, help="fraction of dead electrodes at start, 2x2 clusters")
p.add_argument("--k", type=float, default=1.0,
               help="true wear D = exp(-(lam n)^k); the controller assumes k = 1 (k != 1: model mismatch)")
p.add_argument("--a_min", type=float, default=1.0,
               help="initial health of each electrode ~ U(a_min, 1), unknown to the controller")
p.add_argument("--period", type=int, default=25)
p.add_argument("--eta", type=float, default=0.5, help="read threshold (time steps)")
p.add_argument("--slack", type=float, default=1.5)
p.add_argument("--tag", default=None)
p.add_argument("--summary", action="store_true")
args = p.parse_args()
TAG = args.tag or f"s{args.size}_{args.params}_w{args.omega:g}_b{args.bits}_f{args.fault:g}_d{args.defects:g}" + (f"_k{args.k:g}" if args.k != 1 else "") \
    + (f"_a{args.a_min:g}" if args.a_min < 1 else "")
TAUC = {"pcb": ((0.5, 0.7), (500.0, 800.0)), "sim": ((0.5, 0.9), (200.0, 500.0))}[args.params]
OUT = os.path.join(HERE, "..", "results", "sensing", TAG)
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
    ideal = {}
    chip = TrueChip(args.size, np.random.default_rng(20_000 + c), args.fault, args.omega,
                    *TAUC, defects=args.defects, k=args.k, a_min=args.a_min)
    router = Router(policy, args.size, shapes, lambda_bins(tau=TAUC[0], c=TAUC[1]), args.fault, args.bits,
                    eta=args.eta, period=args.period, rng=np.random.default_rng(40_000 + c), defects=args.defects,
                    a_min=args.a_min)
    ex = np.random.default_rng(30_000 + c)            # same execution randomness for every method
    met = np.zeros(args.tasks, bool); got = np.zeros(args.tasks, bool)
    tt = np.zeros(args.tasks); reads = np.zeros(args.tasks, np.int64)
    t0 = time.time()
    for k, (i, j) in enumerate(jobs):
        s, g = (*ports[i], base), (*ports[j], base)
        if (i, j) not in ideal:
            ideal[(i, j)] = sum(d for _, d, _ in G.plan(ones, s, g, "time", True))
        T = ideal[(i, j)]
        met[k], got[k], tt[k] = run_job(router, chip, s, g, math.ceil(args.slack * T), 10 * T, ex)
        reads[k] = chip.reads
    D = chip.D()
    return {"chip": c, "policy": policy, "met": met, "got": got, "time": tt, "reads": reads,
            "final_D": D, "secs": time.time() - t0}


def save(r):
    f = os.path.join(OUT, f"chip{r['chip']:02d}_{r['policy']}.npz")
    np.savez_compressed(f, met=r["met"], got=r["got"], time=r["time"], reads=r["reads"], final_D=r["final_D"])
    with open(os.path.join(OUT, "runs.jsonl"), "a") as fh:
        fh.write(json.dumps({"chip": r["chip"], "policy": r["policy"], "met": float(r["met"].mean()),
                             "got": float(r["got"].mean()), "reads": int(r["reads"][-1]),
                             "secs": round(r["secs"], 1)}) + "\n")


if __name__ == "__main__" and not args.summary:
    with open(os.path.join(OUT, "config.json"), "w") as fh:
        json.dump(vars(args), fh, indent=1)
    for c in args.chips:
        for pol in args.policies:
            if os.path.exists(os.path.join(OUT, f"chip{c:02d}_{pol}.npz")):
                continue
            r = run_one(c, pol)
            save(r)
            print(f"chip {c:2d} {pol:15s} deadline met {r['met'].mean():6.1%}  delivered {r['got'].mean():6.1%}"
                  f"  reads/job {r['reads'][-1] / args.tasks:8.1f}  {r['secs']:6.0f} s", flush=True)
