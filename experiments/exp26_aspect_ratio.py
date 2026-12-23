"""
Experiment 26 - Does the reshaping gain survive Elfar's 2:1 aspect-ratio limit? (backlog S1b)

Elfar et al. (IEEE TCAD 2022, Sec. V.B) limit a MEDA droplet's aspect ratio to 2:1 "to avoid
unintentional splitting". Our volume-12 shape library allows 3:1 (3x4, 4x3, 2x6, 6x2); under 2:1
only 3x4 and 4x3 are left. This re-runs the Experiment 11 lifetime set-up (one chip, 1,000 jobs
between 6 fixed sites, the same chips 2-11, the same seeds, both wear models) with the shape
library limited to max aspect ratio 3 (as Exp 11) and 2, for all four Exp 11 routers.
experiments/exp11_lifetime_wear.py is imported unchanged (its argv is set before the import).

The deadline matters: Exp 11 sets each job's deadline to 1.5x the least time of a reshaping
droplet *with the router's own shape library*, so removing 2x6 / 6x2 also loosens every deadline
(even the fixed-shape router, which never reshapes, changes score). `run_chip` below is Exp 11's,
except that the least time is computed on a second chip (same health map) with a separate
deadline library. Settings, as "library / deadline library":
  r3_dl3  Exp 11 as published (max ratio 3, deadline from ratio 3)
  r2_dl3  max ratio 2, the SAME deadlines as r3_dl3   <- the fair comparison
  r2_dl2  max ratio 2, deadline from ratio 2 (what a benchmark with a 2:1 rule would use)

  python experiments/exp26_aspect_ratio.py [--workers 14] [--chips 2 3 ...] [--tasks 1000]
Outputs: results/aspect_ratio/runs.jsonl (one line per model, setting, chip, router), curves/*.npz
"""
import argparse
import importlib.util
import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "results", "aspect_ratio")
_MODS = {}


def exp11(model, tasks):
    """Exp 11 as a module, configured for one wear model (cached per worker process)."""
    key = (model, tasks)
    if key not in _MODS:
        argv = sys.argv
        sys.argv = ["exp11", "--model", model, "--tasks", str(tasks),
                    "--out", os.path.join(OUT, "_exp11_unused")]
        spec = importlib.util.spec_from_file_location(f"exp11_{model}", os.path.join(HERE, "exp11_lifetime_wear.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        sys.argv = argv
        _MODS[key] = m
    return _MODS[key]


SETTINGS = {"r3_dl3": (3.0, 3.0), "r2_dl3": (2.0, 3.0), "r2_dl2": (2.0, 2.0)}


def run_chip(m, c, method, shapes, dl_shapes):
    """experiments/exp11_lifetime_wear.py run_chip, with the deadline taken from `dl_shapes`."""
    from medaroute.shapes import ShapeChip, FrontierChip, plan, execute
    base = shapes.index((3, 4))
    rng = np.random.default_rng(10_000 + c)
    W = m.WearingChip(20_000 + c, m.args.size, shapes)
    ports = m.make_ports(rng, m.args.size, *shapes[base])
    order = [tuple(rng.choice(len(ports), 2, replace=False)) for _ in range(m.args.tasks)]
    exec_rng = np.random.default_rng(30_000 + c)
    ref_chip = (FrontierChip(W.health, dl_shapes, bits=3) if m.args.model == "elfar"
                else ShapeChip(W.health, dl_shapes))
    dl_base = dl_shapes.index((3, 4))
    succ, times = [], []
    for i, j in order:
        s, g = (*ports[i], base), (*ports[j], base)
        ref = plan(ref_chip, (*ports[i], dl_base), (*ports[j], dl_base), "time", True)
        T = sum(d for _, d, _ in ref)
        if method == m.METHODS[0]:
            path = plan(W.chip, s, g, "health", False)
        elif method == m.METHODS[1]:
            path = plan(W.chip, s, g, "time", True)
        elif method == m.METHODS[2]:
            path = plan(W.chip, s, g, "health_time", True)
        else:
            fr = W.fragility()
            tabs = []
            c_ = np.pad(fr, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
            for hh, ww in shapes:
                tabs.append((c_[hh:, ww:] - c_[:-hh, ww:] - c_[hh:, :-ww] + c_[:-hh, :-ww]) / (hh * ww))
            path = plan(W.chip, s, g, "health_time", True,
                        extra=lambda v: 1.0 + m.args.lam * tabs[v[2]][v[0], v[1]])
        ok, t, _ = execute(W.chip, s, path, int(np.ceil(m.args.slack * T)), exec_rng, wear=W.wear)
        succ.append(ok); times.append(t)
        W.refresh()
        ref_chip.h = W.health
        ref_chip.refresh()
    succ = np.array(succ)
    first_fail = int(np.argmin(succ)) if (~succ).any() else len(succ)
    return {"chip": c, "method": method, "tasks": len(succ), "success": succ.mean(),
            "tasks_before_first_failure": first_fail,
            "success_last_500": succ[-500:].mean(),
            "dead_electrodes": int((W.health < 0.1).sum()),
            "electrodes_used": int(W.used().sum()),
            "total_time": int(np.sum(times))}, succ


def job(a):
    model, setting, c, k, tasks = a
    from medaroute.shapes import shape_library
    m = exp11(model, tasks)
    ratio, dl_ratio = SETTINGS[setting]
    shapes, dl_shapes = shape_library(12, max_aspect=ratio), shape_library(12, max_aspect=dl_ratio)
    t0 = time.time()
    r, succ = run_chip(m, c, m.METHODS[k], shapes, dl_shapes)
    r.update(model=model, setting=setting, ratio=ratio, deadline_ratio=dl_ratio,
             shapes=[list(s) for s in shapes], secs=round(time.time() - t0, 1))
    np.savez_compressed(os.path.join(OUT, "curves", f"{model}_{setting}_chip{c:02d}_m{k}.npz"), ok=succ)
    return {k_: (float(v) if isinstance(v, np.floating) else int(v) if isinstance(v, np.integer) else v)
            for k_, v in r.items()}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=14)
    p.add_argument("--chips", type=int, nargs="+", default=list(range(2, 12)))
    p.add_argument("--tasks", type=int, default=1000)
    p.add_argument("--settings", nargs="+", default=list(SETTINGS))
    p.add_argument("--models", nargs="+", default=["simple", "elfar"])
    a = p.parse_args()
    os.makedirs(os.path.join(OUT, "curves"), exist_ok=True)
    f = os.path.join(OUT, "runs.jsonl")
    done = set()
    if os.path.exists(f):
        done = {(r["model"], r["setting"], r["chip"], r["method"]) for r in map(json.loads, open(f))}
    names = exp11("simple", a.tasks).METHODS
    work = [(m, st, c, k, a.tasks) for m in a.models for st in a.settings for c in a.chips for k in range(4)
            if (m, st, c, names[k]) not in done]
    # longest first: Elfar-model reshaping runs are the slowest
    work.sort(key=lambda w: (w[0] != "elfar", w[1] == "r2_dl2", w[3] == 0))
    print(f"{len(work)} chip runs to do, {a.workers} workers", flush=True)
    t0 = time.time()
    with Pool(a.workers) as pool, open(f, "a") as fh:
        for n, r in enumerate(pool.imap_unordered(job, work), 1):
            fh.write(json.dumps(r) + "\n"); fh.flush()
            print(f"[{n:3d}/{len(work)}] {r['model']:6s} {r['setting']} chip {r['chip']:2d} "
                  f"{r['method']:<40s} on-time {r['success']:.3f} first fail {r['tasks_before_first_failure']:4d} "
                  f"dead {r['dead_electrodes']:3d} {r['secs']:6.0f}s  (total {time.time() - t0:5.0f}s)", flush=True)
    print(f"done: {len(work)} runs in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
