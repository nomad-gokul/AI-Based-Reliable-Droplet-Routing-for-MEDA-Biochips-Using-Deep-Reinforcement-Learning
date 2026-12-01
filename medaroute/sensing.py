"""
Sensing-aware droplet routing on degrading MEDA biochips (Experiments 15-17).

Why: health-aware MEDA routers (Elfar et al., DATE 2021; DATE 2022; IEEE TCAD 2023)
read the b-bit health of every microelectrode, per routing job or per step. But a
health read charges and discharges the electrode, and Liang et al. (IEEE TCAD 2020)
found that sensing makes up to 94% of all microelectrode charging on a MEDA chip.
Elfar et al. also note that the degradation parameters are "generally unknown".
This module models that cost and routes with a *belief* about every electrode's
wear rate, sensing only where a reading can change the route.

Model (Elfar et al.):
  * health of electrode i after n_i charge cycles: D_i = tau_i ** (n_i / c_i)
    = exp(-lam_i * n_i), lam_i = -ln(tau_i) / c_i, tau ~ U(0.5, 0.7), c ~ U(500, 800)
  * sudden faults (Elfar et al., DATE 2021): an electrode fails (D = 0) with a small
    hazard per charge cycle
  * a move succeeds with probability = mean health of its frontier set; a diagonal
    move needs both frontier sets; a reshape uses the electrodes it adds
  * a b-bit health read returns floor(2**b * D) (capped at 2**b - 1)
  * every attempt of a step actuates the target footprint for `dur` cycles; every
    health read of an electrode adds `omega` charge cycles to it (omega = 1: a read
    charges the electrode like one actuation cycle, as counted by Liang et al.)

The controller knows every n_i (it issues all actuations and reads) but not lam_i
or which electrodes have failed. Its belief per electrode is a distribution over K
equal-prior-mass bins of lam plus a 'failed' state, updated
  * by health reads (likelihood of the quantised reading), and
  * by move outcomes (assumed-density filtering: each frontier electrode's
    likelihood with the other electrodes of the set at their expected health), and
  * by the fault hazard as charge cycles accumulate (prediction step).

Sensing policies decide which electrodes to read before and during a job; the
router is the expected-time reshaping A* of medaroute.shapes on the belief mean.
"""
from __future__ import annotations

import math
import numpy as np

from .shapes import FrontierChip
from .fastplan import StateGraph

_GRAPHS = {}


def graph(size, shapes):
    key = (size, tuple(shapes))
    if key not in _GRAPHS:
        _GRAPHS[key] = StateGraph(size, size, shapes)
    return _GRAPHS[key]

TAU, C = (0.5, 0.7), (500.0, 800.0)


# ------------------------------------------------------------------ wear-rate prior
def lambda_bins(K=24, samples=400_000, seed=0, tau=TAU, c=C):
    """K equal-mass bins of lam = -ln(tau)/c under the published parameter ranges;
    returns the bin representatives (medians)."""
    rng = np.random.default_rng(seed)
    lam = -np.log(rng.uniform(*tau, samples)) / rng.uniform(*c, samples)
    q = np.quantile(lam, (np.arange(K) + 0.5) / K)
    return q


# ------------------------------------------------------------------ true chip
class TrueChip:
    """Ground truth: per-electrode wear rate, charge counts and fault times."""

    def __init__(self, size, rng, fault_rate=5e-5, omega=1.0, tau=TAU, c=C, defects=0.0, k=1.0, a_min=1.0):
        self.H = self.W = size
        self.k = k                           # k != 1: wear curve differs from the assumed model
        tau, c = rng.uniform(*tau, (size, size)), rng.uniform(*c, (size, size))
        self.lam = -np.log(tau) / c
        self.n = np.zeros((size, size))
        # fault after an exponential number of charge cycles (hazard fault_rate)
        self.fault_at = rng.exponential(1.0 / fault_rate, (size, size)) if fault_rate > 0 \
            else np.full((size, size), np.inf)
        # manufacturing defects (Elfar et al., DATE 2021: clustered faults): 2x2
        # clusters of dead electrodes covering a fraction `defects` of the array
        if defects > 0:
            k = int(round(defects * size * size / 4))
            for _ in range(k):
                y, x = rng.integers(0, size - 1, 2)
                self.fault_at[y:y + 2, x:x + 2] = 0.0
        # unknown initial health (process variation / pre-use), invisible to the counts
        self.a = rng.uniform(a_min, 1.0, (size, size)) if a_min < 1 else np.ones((size, size))
        self.omega = omega
        self.reads = 0                       # electrode health reads so far

    def D(self):
        return self.a * np.exp(-(self.lam * self.n) ** self.k) * (self.n < self.fault_at)

    def actuate(self, ys, xs, cycles):
        self.n[ys, xs] += cycles

    def read(self, mask, bits):
        """Health read of the electrodes in `mask`; it charges them."""
        self.n[mask] += self.omega
        self.reads += int(mask.sum())
        q = np.floor(self.D()[mask] * 2 ** bits)
        return np.minimum(q, 2 ** bits - 1)


# ------------------------------------------------------------------ belief
class Belief:
    """Per-electrode distribution over K wear-rate bins (x A initial-health levels
    when initial health is uncertain) + a 'failed' state."""

    def __init__(self, size, lam_bins, fault_rate, bits, eps=0.01, defects=0.0, a_min=1.0, A=4):
        lam = np.asarray(lam_bins)
        a = (a_min + (1 - a_min) * (np.arange(A) + 0.5) / A) if a_min < 1 else np.ones(1)
        self.a, self.lam = np.repeat(a, len(lam)), np.tile(lam, len(a))
        self.K = len(self.lam)
        self.P = np.zeros((size, size, self.K + 1))
        self.P[..., :self.K] = (1.0 - defects) / self.K
        self.P[..., self.K] = defects
        self.n = np.zeros((size, size))            # charge cycles (known to the controller)
        self.h = fault_rate
        self.bits = bits
        self.eps = eps                             # read noise floor (robustness)
        self.reads = 0

    # states' health given the known charge counts: (..., K+1)
    def _Dstates(self, n):
        d = self.a * np.exp(-np.multiply.outer(n, self.lam))
        return np.concatenate([d, np.zeros(d.shape[:-1] + (1,))], -1)

    def charge(self, ys, xs, cycles):
        """Prediction step: charge cycles happened; some healthy mass may fail."""
        self.n[ys, xs] += cycles
        if self.h > 0:
            f = 1.0 - math.exp(-self.h * cycles) if np.isscalar(cycles) else 1.0 - np.exp(-self.h * cycles)
            P = self.P[ys, xs]
            moved = P[..., :self.K] * (f if np.isscalar(f) else f[..., None])
            P[..., :self.K] -= moved
            P[..., self.K] += moved.sum(-1)
            self.P[ys, xs] = P

    def mean(self):
        return (self.P * self._Dstates(self.n)).sum(-1)

    def std(self):
        Ds = self._Dstates(self.n)
        m = (self.P * Ds).sum(-1)
        return np.sqrt(np.maximum((self.P * Ds ** 2).sum(-1) - m ** 2, 0))

    def observe_read(self, mask, q):
        """Update with quantised readings q of the electrodes in mask (after their charge)."""
        Ds = self._Dstates(self.n[mask])                       # (m, K+1)
        qs = np.minimum(np.floor(Ds * 2 ** self.bits), 2 ** self.bits - 1)
        L = np.where(qs == q[:, None], 1.0, self.eps)
        P = self.P[mask] * L
        self.P[mask] = P / P.sum(-1, keepdims=True)
        self.reads += int(mask.sum())

    def observe_move(self, sets, success):
        """Assumed-density update from a step's outcome. sets: list of (ys, xs)
        index arrays, one per frontier set (the step succeeds iff each factor does,
        probability = product of the sets' mean health)."""
        means = [self.mean_cells(ys, xs) for ys, xs in sets]
        pf = [m.mean() for m in means]
        for k, (ys, xs) in enumerate(sets):
            other = float(np.prod([pf[j] for j in range(len(sets)) if j != k]))
            m = len(ys)
            Ds = self._Dstates(self.n[ys, xs])                 # (m, K+1)
            rest = (means[k].sum() - means[k])[:, None]        # others in the set at their mean
            p = np.clip(other * (Ds + rest) / m, 1e-6, 1 - 1e-6)
            L = p if success else 1.0 - p
            P = self.P[ys, xs] * L
            self.P[ys, xs] = P / P.sum(-1, keepdims=True)

    def mean_cells(self, ys, xs):
        return (self.P[ys, xs] * self._Dstates(self.n[ys, xs])).sum(-1)


# ------------------------------------------------------------------ geometry
def frontier_sets(shapes, u, v):
    """Index arrays (ys, xs) of the frontier set(s) of step u -> v (FrontierChip model)."""
    (y, x, s), (y2, x2, s2) = u, v
    h, w = shapes[s]
    out = []
    if s == s2:
        dy, dx = y2 - y, x2 - x
        if dx:
            col = x + w if dx > 0 else x - 1
            ys = np.arange(y2, y2 + h); out.append((ys, np.full(h, col)))
        if dy:
            row = y + h if dy > 0 else y - 1
            xs = np.arange(x2, x2 + w); out.append((np.full(w, row), xs))
        return out
    h2, w2 = shapes[s2]
    yy, xx = np.mgrid[y2:y2 + h2, x2:x2 + w2]
    keep = ~((yy >= y) & (yy < y + h) & (xx >= x) & (xx < x + w))
    if keep.any():
        out.append((yy[keep], xx[keep]))
    return out


def model_chip(D, shapes):
    return FrontierChip(np.clip(D, 0.0, 1.0), shapes, bits=0)


# ------------------------------------------------------------------ sensing policies
def sensitivity_scores(belief, shapes, start, path):
    """First-order change of the plan's expected time E = sum d/p per unit of
    health, times the posterior std: score_i = |dE/dD_i| * std_i (time steps)."""
    sd = belief.std()
    mean = belief.mean()
    grad = np.zeros_like(sd)
    u = start
    for v, dur, _ in path:
        sets = frontier_sets(shapes, u, v)
        pf = [max(mean[ys, xs].mean(), 1e-3) for ys, xs in sets]
        p = float(np.prod(pf))
        for k, (ys, xs) in enumerate(sets):
            # dE/dD_i = -dur / p**2 * dp/dD_i, dp/dD_i = p / pf_k / m
            np.add.at(grad, (ys, xs), dur / p / pf[k] / len(ys))
        u = v
    return grad * sd


POLICIES = ("oracle", "blind", "counts", "none", "full_step", "full_job", "periodic",
            "ours", "ours_noreshape", "ours_nooutcome", "route_all", "random")


class Router:
    """One routing method = sensing policy + planner (shared code)."""

    def __init__(self, policy, size, shapes, lam_bins, fault_rate, bits,
                 eta=0.5, rounds=3, period=25, random_k=20, replan_after=2, rng=None, defects=0.0,
                 a_min=1.0):
        assert policy in POLICIES
        self.policy, self.shapes = policy, shapes
        self.B = Belief(size, lam_bins, fault_rate, bits, defects=defects, a_min=a_min)
        self.bits, self.eta, self.rounds, self.period = bits, eta, rounds, period
        self.random_k, self.replan_after = random_k, replan_after
        self.rng = rng or np.random.default_rng(0)
        self.jobs = 0
        self.reshape = policy not in ("blind", "ours_noreshape")
        self.learn = policy not in ("blind", "oracle", "ours_nooutcome", "counts")

    # --- knowledge
    def read(self, chip, mask):
        if not mask.any():
            return
        ys, xs = np.nonzero(mask)
        q = chip.read(mask, self.bits)
        self.B.charge(ys, xs, chip.omega)          # the read charged them (known count)
        self.B.observe_read(mask, q)

    def model(self, chip):
        """The health map the planner uses."""
        if self.policy == "oracle":
            return chip.D()
        if self.policy == "blind":
            return np.ones((chip.H, chip.W))
        return self.B.mean()

    def plan(self, chip, s, g):
        cost = "time" if self.policy == "blind" else "health_time"
        return graph(chip.H, self.shapes).plan(self.model(chip), s, g, cost, self.reshape)

    # --- per-job sensing
    def before_job(self, chip, s, g):
        self.jobs += 1
        full = np.ones((chip.H, chip.W), bool)
        if self.policy == "full_job" or (self.policy == "periodic" and (self.jobs - 1) % self.period == 0):
            self.read(chip, full)
        elif self.policy == "random":
            m = np.zeros(full.shape, bool)
            idx = self.rng.choice(full.size, self.random_k, replace=False)
            m.flat[idx] = True
            self.read(chip, m)
        path = self.plan(chip, s, g)
        if self.policy in ("ours", "ours_noreshape", "ours_nooutcome") and path:
            for _ in range(self.rounds):
                sc = sensitivity_scores(self.B, self.shapes, s, path)
                m = sc > self.eta
                if not m.any():
                    break
                self.read(chip, m)
                path = self.plan(chip, s, g)
                if not path:
                    break
        elif self.policy == "route_all" and path:
            m = np.zeros(full.shape, bool)
            u = s
            for v, _, _ in path:
                for ys, xs in frontier_sets(self.shapes, u, v):
                    m[ys, xs] = True
                u = v
            self.read(chip, m)
            path = self.plan(chip, s, g)
        return path

    def before_step(self, chip):
        if self.policy == "full_step":
            self.read(chip, np.ones((chip.H, chip.W), bool))

    def after_attempt(self, chip, u, v, dur, ok):
        ys, xs = model_chip_footprint(self.shapes, v)
        self.B.charge(ys, xs, dur)
        if self.learn:
            self.B.observe_move(frontier_sets(self.shapes, u, v), ok)

    def on_stuck(self, chip, u, v):
        """Repeated failures on one step: ours reads that step's frontier set."""
        if self.policy in ("ours", "ours_noreshape", "ours_nooutcome"):
            m = np.zeros((chip.H, chip.W), bool)
            for ys, xs in frontier_sets(self.shapes, u, v):
                m[ys, xs] = True
            self.read(chip, m)


def model_chip_footprint(shapes, st):
    y, x, s = st
    h, w = shapes[s]
    yy, xx = np.mgrid[y:y + h, x:x + w]
    return yy.ravel(), xx.ravel()


# ------------------------------------------------------------------ one job
def run_job(router, chip, s, g, deadline, budget, rng):
    """Route one droplet from s to g. Returns (met deadline, delivered, time)."""
    path = router.before_job(chip, s, g)
    t, cur, i, fails, replans = 0, s, 0, 0, 0
    while cur != g:
        if not path or i >= len(path):
            path, i = router.plan(chip, cur, g), 0
            replans += 1
            if not path or replans > 200:
                return False, False, t
        v, dur, _ = path[i]
        router.before_step(chip)
        D = chip.D()
        p = float(np.prod([D[ys_, xs_].mean() for ys_, xs_ in frontier_sets(router.shapes, cur, v)]))
        if t + dur > budget:
            return False, False, budget
        t += dur
        ok = rng.random() < p
        ys, xs = model_chip_footprint(router.shapes, v)
        chip.actuate(ys, xs, dur)
        router.after_attempt(chip, cur, v, dur, ok)
        if ok:
            cur, i, fails = v, i + 1, 0
        else:
            fails += 1
            if fails >= router.replan_after:
                router.on_stuck(chip, cur, v)
                path, i, fails = router.plan(chip, cur, g), 0, 0
                replans += 1
                if not path:
                    return False, False, t
    return t <= deadline, True, t
