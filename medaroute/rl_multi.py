"""
A learned controller on top of the joint plan for several droplets (Experiment 20).

The joint planner (Conflict-Based Search + action dependency graph, Experiment 13)
optimises the *sum of expected* routing times. The real goal is different: every
droplet must arrive before the deadline, and moves fail at random. Solving that
exactly is intractable (joint state of all droplets x time x outcomes), so this is
where a learned policy has a structural chance to beat the planner.

The controller runs the joint plan as Experiment 13 does. Whenever a droplet
cannot simply continue (the plan says wait for another droplet, its next planned
move is physically blocked, or the move has just failed twice in a row) the policy
chooses one of five options:
  0 take the planned next move now (only if it is physically free)
  1 wait one time step
  2-4 one of the three best other moves/reshapes by the droplet's own health- and
      time-aware cost-to-go (the droplet then leaves the joint plan and follows its
      own cost-to-go; the others no longer wait for it)
Choosing 0 when the plan allows it and 1 otherwise reproduces Experiment 13 exactly,
so the policy is warm-started from that and PPO then optimises the real reward
(1 if every droplet arrives within the deadline).
"""
from __future__ import annotations

import math
import numpy as np

from .multi import _build, too_close, rect, rects_close, cbs, sample_task
from .shapes import ShapeChip, shape_library, plan, COSTS

N_ACT = 5
F_COST = COSTS["health_time"]


def _dur(chip, u, v):
    if u[2] == v[2]:
        h, w = chip.shapes[u[2]]
        return w if u[0] == v[0] else h if u[1] == v[1] else max(h, w)
    return max(chip.shapes[v[2]])


class Task:
    """A chip, droplets, deadline, the joint plan and every droplet's cost-to-go."""

    def __init__(self, seed, k, b, size=30, slack=1.5, shapes=None, ctg_fn=None):
        from . import multi
        shapes = shapes or shape_library(12)
        base = shapes.index((3, 4))
        rng = np.random.default_rng(seed)
        self.chip = ShapeChip(np.where(rng.random((size, size)) < b, 0.0, 1.0), shapes)
        self.S, self.G = sample_task(rng, k, size, self.chip, base)
        T = max(sum(d for _, d, _ in plan(self.chip, self.S[j], self.G[j], "time", True)) for j in range(k))
        self.budget = math.ceil(slack * T)
        self.ctg = [multi.cost_to_go(self.chip, g, "health_time", True) for g in self.G]
        cache = {g: c for g, c in zip(self.G, self.ctg)}
        orig = multi.cost_to_go
        multi.cost_to_go = lambda chip, goal, cost, reshape: cache[goal] if chip is self.chip else orig(chip, goal, cost, reshape)
        try:
            self.paths = cbs(self.chip, self.S, self.G, "health_time", True)[0]
        finally:
            multi.cost_to_go = orig
        self.seed, self.k, self.b = seed, k, b


def run_episode(task, rng, policy, record=None, max_wait=2):
    """Execute the task. policy(features, mask) -> action. record: list collecting
    (features, mask, action) of every decision. Returns success (bool), time."""
    chip, S, G, k = task.chip, task.S, task.G, task.k
    if task.paths is None:
        return False, task.budget
    moves, deps = _build(chip, S, task.paths)
    pos, done, active = list(S), [0] * k, [None] * k
    free = [False] * k
    fails, waited, hold = [0] * k, [0] * k, [0] * k
    budget = task.budget
    dist = [c[0] for c in task.ctg]
    nxt = [c[1] for c in task.ctg]

    def over(i2, sid):
        if free[i2]:
            return True
        kind, a = sid
        if kind == "m":
            return done[i2] > a
        return done[i2] > a + 1 or (active[i2] is not None and active[i2][0] == ("p", a + 1))

    def occupied(i):
        return [st for j in range(k) if j != i
                for st in ([pos[j]] + ([active[j][1]] if active[j] else []))]

    def planned(i):
        if pos[i] == G[i]:
            return None
        if free[i]:
            n = nxt[i].get(pos[i])
            return n[0] if n else None
        return moves[i][done[i]][1] if done[i] < len(moves[i]) else None

    def future_rects(j, n=6):
        out, cur = [], pos[j]
        if free[j]:
            for _ in range(n):
                q = nxt[j].get(cur)
                if not q:
                    break
                cur = q[0]; out.append(rect(chip, cur))
        else:
            out = [rect(chip, v) for _, v in moves[j][done[j]:done[j] + n]]
        return out

    idle = 0
    for t in range(budget):
        for i in range(k):
            if active[i] is not None and active[i][2] <= t:
                kind, v, _, pp = active[i]
                active[i] = None
                if rng.random() < pp:
                    pos[i] = v; fails[i] = 0
                    if kind[0] == "p" and not free[i]:
                        done[i] += 1
                else:
                    fails[i] += 1
        if all(pos[i] == G[i] for i in range(k)):
            return True, t
        started = False
        for i in range(k):
            if active[i] is not None or pos[i] == G[i]:
                continue
            if hold[i] > 0:
                hold[i] -= 1
                continue
            u, v = pos[i], planned(i)
            occ = occupied(i)
            safe = v is not None and not any(too_close(chip, v, o) for o in occ)
            ready = safe and (free[i] or idle >= 30 or all(over(i2, sid) for i2, sid in deps[i][done[i]]))
            if ready and fails[i] < 2:
                a = 0
            else:
                # decision point
                cands = []
                for v2, d2, p2 in chip.transitions(u, True):
                    if v2 == v or v2 not in dist[i] or any(too_close(chip, v2, o) for o in occ):
                        continue
                    cands.append((F_COST(d2, p2) + dist[i][v2], v2, d2, p2))
                cands.sort(key=lambda c: c[0])
                alts = cands[:3]
                mask = np.zeros(N_ACT, bool)
                mask[0] = safe; mask[1] = True
                for j_, _ in enumerate(alts):
                    mask[2 + j_] = True
                f = features(task, i, t, pos, active, free, fails, waited, deps, done, moves, dist,
                             v, safe, ready, alts, future_rects)
                a = int(policy(f, mask, ready))
                if not mask[a]:
                    a = 1
                if record is not None:
                    record.append((f, mask, a, ready))
            if a == 0:
                kind = ("f",) if free[i] else ("p", done[i])
                active[i] = (kind, v, t + _dur(chip, u, v), chip.step_prob(u, v))
                started, waited[i] = True, 0
            elif a == 1:
                waited[i] += 1
                hold[i] = max_wait - 1
            else:
                _, v2, d2, _ = alts[a - 2]
                free[i] = True
                active[i] = (("f",), v2, t + _dur(chip, u, v2), chip.step_prob(u, v2))
                started, waited[i], fails[i] = True, 0, 0
        idle = 0 if (started or any(x is not None for x in active)) else idle + 1
    return False, budget


N_FEAT = 4 + 9 + 2 * 6 + N_ACT * 5


def features(task, i, t, pos, active, free, fails, waited, deps, done, moves, dist, v, safe, ready, alts,
             future_rects):
    chip, k, B = task.chip, task.k, task.budget
    left = max(B - t, 1)
    u = pos[i]
    my = dist[i].get(u, 999.0)
    f = [t / B, left / B, k / 4, 1.0]
    unmet = 0 if free[i] else len(deps[i][done[i]]) if done[i] < len(moves[i]) else 0
    f += [min(my / left, 3), float(free[i]), min(waited[i], 20) / 20, min(fails[i], 5) / 5, unmet / 3,
          float(safe), float(ready), min((my - left) / 50, 2), task.b]
    others = sorted([j for j in range(k) if j != i],
                    key=lambda j: max(abs(pos[j][0] - u[0]), abs(pos[j][1] - u[1])))
    mine = future_rects(i)
    for slot in range(2):
        if slot < len(others):
            j = others[slot]
            dj = dist[j].get(pos[j], 999.0)
            theirs = future_rects(j)
            ov = sum(rects_close(a_, b_) for a_ in mine for b_ in theirs) / 36
            f += [1.0, min(dj / left, 3), max(abs(pos[j][0] - u[0]), abs(pos[j][1] - u[1])) / 30,
                  float(active[j] is not None), float(pos[j] == task.G[j]), ov]
        else:
            f += [0.0] * 6
    opts = [None, None] + [a[1] for a in alts] + [None] * (3 - len(alts))
    for slot in range(N_ACT):
        if slot == 0:
            vv = v
        elif slot == 1:
            vv = u
        else:
            vv = opts[slot]
        if vv is None:
            f += [0.0] * 5
            continue
        q = dist[i].get(vv, 999.0)
        dq = 0.0 if slot == 1 else (F_COST(_dur(chip, u, vv), chip.step_prob(u, vv)) + q - my)
        rv = rect(chip, vv)
        dmin = min([max(0, max(R[0] - rv[2], rv[0] - R[2], R[1] - rv[3], rv[1] - R[3]))
                    for j in range(k) if j != i for R in [rect(chip, pos[j])]] or [30])
        ovl = sum(rects_close(rv, R) for j in range(k) if j != i for R in future_rects(j)) / 6
        f += [1.0, min(dq / 20, 3), (1.0 if slot == 1 else chip.step_prob(u, vv)), min(dmin, 10) / 10, min(ovl, 2)]
    return np.array(f, np.float32)


def planner_policy(f, mask, ready):
    """Experiment 13's behaviour: follow the plan when it allows it, else wait."""
    return 0 if (ready and mask[0]) else 1


# ------------------------------------------------------------------ candidate joint plans
def candidate_plans(task, max_orders=6):
    """The CBS plan plus prioritised space-time plans in up to `max_orders` droplet orders
    (all orders for 3 droplets; for more droplets longest-first, shortest-first and a
    fixed random sample of the others)."""
    import itertools
    from .multi import low_level, _segments
    out = {"cbs": task.paths} if task.paths is not None else {}
    k = task.k
    orders = list(itertools.permutations(range(k)))
    if len(orders) > max_orders:
        L = [task.ctg[i][0].get(task.S[i], 0.0) for i in range(k)]
        first = tuple(sorted(range(k), key=lambda i: -L[i]))
        rest = [o for o in orders if o not in (first, first[::-1])]
        pick = np.random.default_rng(task.seed).choice(len(rest), max_orders - 2, replace=False)
        orders = [first, first[::-1]] + [rest[j] for j in pick]
    for order in orders:
        paths, cons = [None] * k, []
        for i in order:
            st, c = low_level(task.chip, task.S[i], task.G[i], "health_time", True, cons, task.ctg[i], max_exp=100_000)
            if st is None:
                break
            paths[i] = st
            cons = cons + _segments(task.chip, task.S[i], st)
        else:
            out["pp" + "".join(map(str, order))] = paths
    return out


MAX_CAND, N_PFEAT = 7, 4 + 3 * 5


def plan_features(task, paths, is_cbs):
    """Features of one joint plan, for the learned plan selector."""
    chip, B, k = task.chip, task.budget, task.k
    per = []
    for i in range(k):
        st = paths[i]
        fin = st[-1][3] if st else 0
        waits = sum(1 for u, v, _, _ in st if u == v)
        ps = [chip.step_prob(u, v) for u, v, _, _ in st if u != v] or [1.0]
        alone = task.ctg[i][0].get(task.S[i], 0.0)
        per.append([fin / B, alone / B, min(waits, 30) / 30, min(ps), float(np.mean(ps))])
    per.sort(key=lambda r: -r[0])
    per += [[0.0] * 5] * (3 - len(per))
    fins = [r[0] for r in per[:k]]
    f = [max(fins), sum(fins) / k, float(is_cbs), task.b] + [x for r in per[:3] for x in r]
    return np.array(f, np.float32)
