"""Bioassay tracks: published bioassays run again and again on one degrading chip.

The bioassays are the sequencing graphs distributed with the UCR DMFB static
synthesis simulator (MFSimStatic, github.com/UCRMicrofluidics), the standard
benchmarks of DMFB and MEDA synthesis papers. They are downloaded into
data/assays/ on first use (academic non-commercial licence; not redistributed).

Synthesis is fixed and the same for every router (Experiment 14): one reservoir
per fluid on the chip edge, 4 mixer and 2 detector sites inside, one output port;
operations run in graph order, one droplet transport at a time. Mixing and
detecting take 5 time steps and wear the module electrodes. Every transport is
one single-droplet routing task for the router under test, on Elfar et al.'s
degradation model with a 3-bit health sensor; the chip wears with every attempt.

A run succeeds if it finishes within 1.5x its ideal time (every transport at its
least possible time on a fresh chip, plus operation times); a transport that
cannot finish within 10x its least time aborts the run.
"""
from __future__ import annotations

import os
import re
import urllib.request

import numpy as np

from medaroute.shapes import FrontierChip, ShapeChip, elfar_degradation, plan

from .api import run_task

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSAYS = {
    "invitro": "B2/InVitro_Ex5_4s_4r.txt",
    "protein": "B3/MixSplit/Protein.txt",
    "pcr": "B1/MixSplit/PCR.txt",
}
URL = "https://raw.githubusercontent.com/UCRMicrofluidics/MFSimStatic/master/MFSimStatic/Assays/"
OP_TIME = 5
ASSAY_SIZE = 24


def assay_file(name):
    path = os.path.join(ROOT, "data", "assays", os.path.basename(ASSAYS[name]))
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(URL + ASSAYS[name], path)
    return path


def load_dag(name):
    """Parse an MFSimStatic DAG file: NODE (id, TYPE, ...) and EDGE (from, to)."""
    nodes, preds = {}, {}
    for line in open(assay_file(name), encoding="utf-8", errors="replace"):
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


def layout(fluids, size, shapes, base, width=None):
    """Reservoirs spread along the chip edge, modules on an inner grid (width: a rectangular chip, Exp 187)."""
    h, w = shapes[base]
    H, W = size, (width or size)
    edge = [int(round(t * (W - w))) for t in np.linspace(0, 1, len(fluids) + 2)[1:-1]]
    res = {f: ((0 if i % 2 == 0 else H - h), edge[i], base) for i, f in enumerate(fluids)}
    inner = [(int(H * a), int(W * b)) for a in (0.28, 0.6) for b in (0.12, 0.38, 0.62)]
    sites = [(min(y, H - h), min(x, W - w), base) for y, x in inner]
    return res, sites[:4], sites[4:6], (H // 2 - h // 2, W - w, base)


class ElfarChip:
    """A chip on Elfar et al.'s degradation model that wears with use."""

    def __init__(self, seed, size, shapes, bias=0.0, width=0):
        rng = np.random.default_rng(seed)
        H, W = size, (width or size)                 # rectangular chips (Experiment 187)
        self.tau, self.c = elfar_degradation(rng, H, W)
        self.n = np.zeros((H, W))
        self.health = np.ones((H, W))
        self.chip = FrontierChip(self.health, shapes, bits=3, bias=bias)   # bias: Experiment 151

    def wear(self, cur, v, dur):
        ys, xs = self.chip.footprint(v)
        self.n[ys, xs] += dur
        self.health[ys, xs] = self.tau[ys, xs] ** (self.n[ys, xs] / self.c[ys, xs])


class SimpleAssayChip:
    """A chip on the mean-health model that wears with use (Experiment 262): track L-simple's wear (half of the
    electrodes lose a factor U(0.6, 1.0) every 50 actuations, medaroute.lifetime_wear) on an H x W chip, with
    exact health and mean-health moves (ShapeChip)."""

    THRESH = 50

    def __init__(self, seed, size, shapes, width=0):
        rng = np.random.default_rng(seed)
        H, W = size, (width or size)
        self.decay = np.where(rng.random((H, W)) < 0.5, rng.uniform(0.6, 1.0, (H, W)), 1.0)
        self.health = np.ones((H, W))
        self.usage = np.zeros((H, W), np.int64)
        self.chip = ShapeChip(self.health, shapes)

    def wear(self, cur, v, dur):
        ys, xs = self.chip.footprint(v if v[2] != cur[2] else cur)
        self.usage[ys, xs] += dur
        hit = self.usage >= self.THRESH
        if hit.any():
            k = self.usage[hit] // self.THRESH
            self.health[hit] *= self.decay[hit] ** k
            self.usage[hit] -= k * self.THRESH


def run_assay(transport_fn, chip, wear, dag, shapes, base):
    """Execute the bioassay once. transport_fn(src, dst, T) routes one droplet
    with budget 10 T and returns (success, time). Returns (finished, total time,
    per-transport least times)."""
    nodes, preds, order = dag
    fluids = sorted({v[1] for v in nodes.values() if v[0] == "DISPENSE"})
    res, mixers, detectors, output = layout(fluids, chip.H, shapes, base, chip.W)
    where, parts = {}, []
    total, mix_i, det_i = 0, 0, 0

    def transport(src, dst):
        nonlocal total
        if src == dst:
            return True
        ref = plan(chip, src, dst, "time", True)
        if ref is None:
            return False
        T = sum(d for _, d, _ in ref)
        parts.append(T)
        ok, t = transport_fn(src, dst, T)
        total += t
        chip.refresh()
        return ok

    def hold(site):
        nonlocal total
        wear(site, site, OP_TIME)
        total += OP_TIME
        chip.refresh()

    for n in order:
        typ, arg = nodes[n]
        ins = [where[q].pop() for q in preds.get(n, []) if where.get(q)]
        if typ == "DISPENSE":
            where[n] = [res[arg]]
        elif typ in ("MIX", "DETECT"):
            if typ == "MIX":
                site = mixers[mix_i % len(mixers)]; mix_i += 1
            else:
                site = detectors[det_i % len(detectors)]; det_i += 1
            for d in ins:
                if not transport(d, site):
                    return False, total, parts
            hold(site)
            where[n] = [site]
        elif typ == "SPLIT":
            site = ins[0] if ins else mixers[0]
            where[n] = [site, site]
        elif typ == "OUTPUT":
            for d in ins:
                if not transport(d, output):
                    return False, total, parts
            where[n] = []
        else:
            where[n] = ins
    return True, total, parts


def ideal_time(dag, shapes, base, size=ASSAY_SIZE, width=0, diag_sum=False, model="elfar", move_overhead=0):
    """Least possible time of one run on a fresh chip: transports at their least
    time plus operation times."""
    fresh = ElfarChip(0, size, shapes, width=width) if model == "elfar" else SimpleAssayChip(0, size, shapes, width)
    if diag_sum:                                     # Shiro et al.'s diagonal rule (Experiment 193)
        fresh.chip.diag_sum = True
    if move_overhead:                                # a weaker shape-speed link (Experiment 296)
        fresh.chip.move_overhead = move_overhead

    def tr(src, dst, T):
        path = plan(fresh.chip, src, dst, "time", True)
        return path is not None, T

    _, _, parts = run_assay(tr, fresh.chip, lambda *a: None, dag, shapes, base)
    n_ops = sum(1 for v in dag[0].values() if v[0] in ("MIX", "DETECT"))
    return sum(parts) + n_ops * OP_TIME


def run_router_assay(router, E, rng, dag, shapes, base):
    """One run of the bioassay with `router` doing every transport."""
    def tr(src, dst, T):
        r = run_task(router, E.chip, src, dst, 10 * T, rng, wear=E.wear)
        return r.success, r.time
    fin, t, _ = run_assay(tr, E.chip, E.wear, dag, shapes, base)
    return fin, t
