"""
Score benchmark track D (hidden defects) from the Experiment 25 per-job re-runs of Exp 18
(backlog P2c), and measure what the deadline rule (`t <= D` vs `t < D`) changes.

  python experiments/score_track_d.py
Outputs: results/benchmark_scoring/seq_D_* (tables, per-setting and pooled CSVs, chip-end file,
deadline-rule CSV). The long job file seq_D_jobs.csv is rebuilt from the .npz files.
"""
import contextlib
import csv
import glob
import io
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute import seq_scoring as sq  # noqa: E402
from medaroute.shapes import shape_library  # noqa: E402
from medaroute.sensing import graph  # noqa: E402

RES = os.path.join(HERE, "..", "results")
SRC = os.path.join(RES, "hidden_defects_jobs")
OUT = os.path.join(RES, "benchmark_scoring")
os.makedirs(OUT, exist_ok=True)


def make_ports(rng, size, hh, ww, n, sep):  # identical to Exp 18
    ports = []
    for _ in range(100_000):
        q = (int(rng.integers(0, size - hh + 1)), int(rng.integers(0, size - ww + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= sep for r in ports):
            ports.append(q)
            if len(ports) == n:
                return ports
    raise RuntimeError("ports")


def deadlines(cfg, c, G, shapes, base):
    """The per-job deadline ceil(slack * T) Exp 18 used on chip c (same seeds)."""
    rng = np.random.default_rng(10_000 + c)
    ports = make_ports(rng, cfg["size"], *shapes[base], cfg["ports"], max(8, cfg["size"] // 4))
    jobs = [tuple(rng.choice(len(ports), 2, replace=False)) for _ in range(cfg["tasks"])]
    ones, ideal, out = np.ones((cfg["size"], cfg["size"])), {}, []
    for i, j in jobs:
        if (i, j) not in ideal:
            s, g = (*ports[i], base), (*ports[j], base)
            ideal[(i, j)] = sum(d for _, d, _ in G.plan(ones, s, g, "time", True))
        out.append(math.ceil(cfg["slack"] * ideal[(i, j)]))
    return np.array(out, float)


def run(name, jobs, end, ref, settings=None):
    buf = io.StringIO()
    args = [jobs, "--ref", ref, "--end", end, "--out", os.path.join(OUT, name)]
    if settings:
        args += ["--settings", *settings]
    with contextlib.redirect_stdout(buf):
        sq.main(args)
    txt = buf.getvalue()
    with open(os.path.join(OUT, name + "_table.txt"), "w") as f:
        f.write(txt)
    print(f"== {name}\n{txt}", flush=True)


t0 = time.time()
J, E = os.path.join(OUT, "seq_D_jobs.csv"), os.path.join(OUT, "seq_D_end.csv")
n = sq.exp17_to_long(SRC, J, E, track="D")
print(f"track D: {n} chip runs converted ({time.time() - t0:.0f} s)", flush=True)
for ref in ("counts", "ours"):
    run(f"seq_D_ref_{ref}", J, E, ref)
run("seq_D_main", J, E, "counts", ["h0.05_c1_f5e-5"])

# ---- deadline rule: how many jobs finish exactly at the deadline?
shapes = shape_library(12)
base = shapes.index((3, 4))
G = graph(30, shapes)
rows, cache = [], {}
for d in sorted(glob.glob(os.path.join(SRC, "h*"))):
    tag = os.path.basename(d)
    cfg = json.load(open(os.path.join(RES, "hidden_defects", tag, "config.json")))
    for f in sorted(glob.glob(os.path.join(d, "chip*_*.npz"))):
        name = os.path.basename(f)[:-4]
        c, pol = int(name[4:6]), name[7:]
        key = (cfg["size"], cfg["ports"], cfg["tasks"], cfg["slack"], c)
        if key not in cache:
            cache[key] = deadlines(cfg, c, G, shapes, base)
        D = cache[key]
        z = np.load(f)
        le = z["got"] & (z["time"] <= D)
        lt = z["got"] & (z["time"] < D)
        assert np.array_equal(le, z["met"]), (tag, c, pol)   # the stored flags use <=
        rows.append({"setting": tag, "chip": c, "router": pol, "on_time_le": le.mean(),
                     "on_time_lt": lt.mean(), "ties": int((z["got"] & (z["time"] == D)).sum())})
with open(os.path.join(OUT, "seq_D_deadline_rule.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
print("\n== deadline rule (mean over chips): on-time with t <= D, with t < D, ties per chip")
pols = sorted({r["router"] for r in rows})
for tag in sorted({r["setting"] for r in rows}):
    for p in pols:
        rr = [r for r in rows if r["setting"] == tag and r["router"] == p]
        if rr:
            print(f"{tag:20s} {p:10s} {np.mean([r['on_time_le'] for r in rr]):6.1%} "
                  f"{np.mean([r['on_time_lt'] for r in rr]):6.1%} {np.mean([r['ties'] for r in rr]):6.1f}")
allr = rows
print(f"ALL: <= {np.mean([r['on_time_le'] for r in allr]):.2%}  < {np.mean([r['on_time_lt'] for r in allr]):.2%}"
      f"  ties/chip {np.mean([r['ties'] for r in allr]):.1f} of 400")
print(f"done in {time.time() - t0:.0f} s", flush=True)
