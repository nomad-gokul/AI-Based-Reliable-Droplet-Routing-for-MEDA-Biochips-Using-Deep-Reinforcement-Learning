"""
Routing around electrode defects that health sensing cannot see (Experiment 18).

Why: Elfar et al. (IEEE TCAD 42(4), 2023, Sec. VI.C) report that on their boards
"around 5% of electrodes suffer from inherent defects" (coating and manufacturing
defects) that, unlike ageing, "cannot be easily sensed", so "the information about
these defects is not provided to the DRL routing agent". No mechanism for them is
described; the health map simply says those electrodes are fine. Liang et al.
(IEEE TCAD 2020) list "real-time feedback and probability models" as future work
for health sensing. Nobody, as far as we could find, localises such defects online
from what the controller already observes: whether each droplet move worked.

Model: a hidden defect is an electrode that gives no EWOD force (health 0 when
actuated) while its health read reports normal ageing. A move succeeds with
probability = mean health of its frontier set (same model as medaroute.sensing),
so one dead electrode in a 3-4 electrode frontier only lowers the success chance
to 2/3 or 3/4: a failure does not say which electrode is to blame.

Controller methods (all use the same reshaping planner):
  oracle       true health including the defects (upper bound)
  elfar        reads the whole health map before every job and routes on it
               (Elfar et al. DATE 2021 / TCAD 2023 style); defects stay invisible
  counts       routes on the health predicted from known actuation counts
  blacklist    counts + a common error-recovery rule: an electrode whose frontier
               failed T more times than it succeeded is marked dead
  ours         counts + a Bayesian probability of being defective per electrode,
               updated from every move outcome (assumed-density filtering); the
               planner uses expected health = predicted wear x P(not defective)
"""
from __future__ import annotations

import numpy as np

from .sensing import TrueChip, Router, frontier_sets, model_chip_footprint

POLICIES = ("oracle", "elfar", "counts", "blacklist", "ours")


class HiddenChip(TrueChip):
    """TrueChip plus electrodes that are dead when actuated but read as healthy."""

    def __init__(self, size, rng, hidden=0.05, cluster=1, **kw):
        super().__init__(size, rng, **kw)
        self.hidden = np.zeros((size, size), bool)
        k = int(round(hidden * size * size / cluster ** 2))
        while self.hidden.sum() < k * cluster ** 2 and k > 0:
            y, x = rng.integers(0, size - cluster + 1, 2)
            self.hidden[y:y + cluster, x:x + cluster] = True

    def D_wear(self):
        return super().D()

    def D(self):
        return self.D_wear() * ~self.hidden

    def read(self, mask, bits):
        self.n[mask] += self.omega
        self.reads += int(mask.sum())
        q = np.floor(self.D_wear()[mask] * 2 ** bits)
        return np.minimum(q, 2 ** bits - 1)


class DefectRouter(Router):
    def __init__(self, policy, size, shapes, lam_bins, fault_rate, bits, prior=0.05,
                 T=3, **kw):
        base = {"oracle": "oracle", "elfar": "full_job", "counts": "counts",
                "blacklist": "counts", "ours": "counts"}[policy]
        super().__init__(base, size, shapes, lam_bins, fault_rate, bits, **kw)
        self.name = policy
        self.learn = False                     # no wear-rate learning from outcomes
        self.pd = np.full((size, size), prior)  # P(hidden defect), ours
        self.fail = np.zeros((size, size))      # blacklist tallies
        self.succ = np.zeros((size, size))
        self.T = T

    def model(self, chip):
        m = super().model(chip)
        if self.name == "ours":
            return m * (1.0 - self.pd)
        if self.name == "blacklist":
            return m * ((self.fail - self.succ) < self.T)
        return m

    def after_attempt(self, chip, u, v, dur, ok):
        super().after_attempt(chip, u, v, dur, ok)
        sets = frontier_sets(self.shapes, u, v)
        if self.name == "blacklist":
            for ys, xs in sets:
                np.add.at(self.succ if ok else self.fail, (ys, xs), 1)
        elif self.name == "ours":
            self.update_defects(sets, ok)

    def update_defects(self, sets, ok):
        """ADF update of P(defect) for every electrode of the step's frontier sets."""
        w = self.B.mean()
        e = [w[ys, xs] * (1 - self.pd[ys, xs]) for ys, xs in sets]
        pf = [max(x.mean(), 1e-6) for x in e]
        for k, (ys, xs) in enumerate(sets):
            other = float(np.prod([pf[j] for j in range(len(sets)) if j != k]))
            m = len(ys)
            rest = e[k].sum() - e[k]
            p_dead = np.clip(other * rest / m, 1e-6, 1 - 1e-6)
            p_alive = np.clip(other * (rest + w[ys, xs]) / m, 1e-6, 1 - 1e-6)
            Ld, La = (p_dead, p_alive) if ok else (1 - p_dead, 1 - p_alive)
            pd = self.pd[ys, xs]
            self.pd[ys, xs] = np.clip(pd * Ld / (pd * Ld + (1 - pd) * La), 1e-4, 1 - 1e-4)

    def flagged(self):
        if self.name == "ours":
            return self.pd > 0.5
        if self.name == "blacklist":
            return (self.fail - self.succ) >= self.T
        return np.zeros_like(self.pd, bool)
