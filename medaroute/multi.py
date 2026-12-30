"""
Routing several shape-changing droplets at once (Experiments 12 and 13).

Two droplets must keep at least one free electrode between them (the fluidic
constraint of Keszocze et al., ASP-DAC 2017), so they never merge.

* route_sequential: plan one droplet after another (longest first); later
  droplets pay extra for passing close to earlier routes. While executing, a
  droplet waits if its next step would come too close and re-plans around the
  others after WAIT_REPLAN time steps of waiting.        (Experiment 12)
* route_joint: plan all droplets together with Conflict-Based Search (Sharon et
  al., AIJ 2015) in space and time, then execute the plan with an action
  dependency graph (Hoenig et al., ICAPS 2019 / RA-L 2019): a droplet starts a
  step only when every step of another droplet that the plan put earlier at a
  conflicting place has finished. This keeps the plan's order even when moves
  fail and take longer than planned.                     (Experiment 13)

Time in the joint plan is the expected time of a step, ceil(duration / p).
"""
from __future__ import annotations

import heapq
import itertools
import math
import numpy as np

from .shapes import COSTS, plan

WAIT_REPLAN, NEAR = 6, 3.0
INF = float("inf")


# ------------------------------------------------------------------ geometry
def rect(chip, st):
    y, x, s = st
    h, w = chip.shapes[s]
    return (y, x, y + h, x + w)                     # [y0, y1) x [x0, x1)


def bbox(a, b):
    return (min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]))


def rects_close(a, b, gap=1):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def too_close(chip, a, b, gap=1):
    return rects_close(rect(chip, a), rect(chip, b), gap)


def zone_mask(chip, states):
    m = np.zeros((chip.H, chip.W), bool)
    for st in states:
        y0, x0, y1, x1 = rect(chip, st)
        m[max(0, y0 - 1):y1 + 1, max(0, x0 - 1):x1 + 1] = True
    return m


def overlap_table(chip, mask):
    c = np.pad(mask.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return [(c[h:, w:] - c[:-h, w:] - c[h:, :-w] + c[:-h, :-w]) > 0 for h, w in chip.shapes]


def sample_task(rng, k, size, chip, base, width=None):
    w = width or size                                 # rectangular chips (Experiment 184)
    for _ in range(10_000):
        S = [(int(rng.integers(0, size - 4)), int(rng.integers(0, w - 4)), base) for _ in range(k)]
        G = [(int(rng.integers(0, size - 4)), int(rng.integers(0, w - 4)), base) for _ in range(k)]
        if all(not too_close(chip, S[i], S[j], 2) and not too_close(chip, G[i], G[j], 2)
               and not too_close(chip, S[i], G[j], 2)
               for i in range(k) for j in range(k) if i != j) and \
           all(max(abs(S[i][0] - G[i][0]), abs(S[i][1] - G[i][1])) >= 6 for i in range(k)):
            return S, G
    raise RuntimeError("could not place droplets")


# -------------------------------------------------------- sequential (exp12)
def route_sequential(chip, S, G, cost, reshape, budget, rng):
    k = len(S)
    order = sorted(range(k), key=lambda i: -max(abs(S[i][0] - G[i][0]), abs(S[i][1] - G[i][1])))
    paths, reserved = [None] * k, np.zeros((chip.H, chip.W), bool)
    for i in order:                                   # prioritised planning
        tab = overlap_table(chip, reserved)
        paths[i] = plan(chip, S[i], G[i], cost, reshape,
                        extra=lambda v: 1.0 + NEAR * tab[v[2]][v[0], v[1]]) or []
        reserved |= zone_mask(chip, [S[i]] + [v for v, _, _ in paths[i]])
    pos, nxt_state, busy, idx, waited = list(S), list(S), [0] * k, [0] * k, [0] * k
    pending = [None] * k
    for t in range(budget):
        for i in order:
            if busy[i] > t:
                continue
            if pending[i] is not None:                # an attempt just finished
                v, pp = pending[i]; pending[i] = None
                if rng.random() < pp:
                    pos[i] = v; idx[i] += 1
                nxt_state[i] = pos[i]
            if pos[i] == G[i]:
                continue
            if idx[i] >= len(paths[i]):
                tab = overlap_table(chip, zone_mask(chip, [pos[j] for j in range(k) if j != i] +
                                                    [nxt_state[j] for j in range(k) if j != i]))
                paths[i], idx[i] = plan(chip, pos[i], G[i], cost, reshape,
                                        extra=lambda v: 1e6 if tab[v[2]][v[0], v[1]] else 1.0) or [], 0
                continue
            v, dur, pp = paths[i][idx[i]]
            others = [s for j in range(k) if j != i for s in (pos[j], nxt_state[j])]
            if any(too_close(chip, v, o) for o in others):
                waited[i] += 1
                if waited[i] >= WAIT_REPLAN:
                    waited[i] = 0
                    tab = overlap_table(chip, zone_mask(chip, others))
                    new = plan(chip, pos[i], G[i], cost, reshape,
                               extra=lambda v_: 1e6 if tab[v_[2]][v_[0], v_[1]] else 1.0)
                    if new:
                        paths[i], idx[i] = new, 0
                continue
            waited[i] = 0
            pp = chip.step_prob(pos[i], v)
            pending[i], nxt_state[i], busy[i] = (v, pp), v, t + dur
        if all(pos[i] == G[i] for i in range(k)):
            return True, t
    return False, budget


# ------------------------------------------------------------- joint (exp13)
def _step_cost(chip, u, v, dur, p, f):
    return f(dur, p)


def _exp_time(dur, p):
    return int(math.ceil(dur / max(p, 1e-3)))


def cost_to_go(chip, goal, cost, reshape):
    """Exact single-droplet cost-to-go to `goal` for every state (reverse
    Dijkstra) and the best next state, for heuristics and path completion."""
    f = COSTS[cost]
    dist, nxt = {goal: 0.0}, {goal: None}
    heap = [(0.0, goal)]
    done = set()
    while heap:
        d, v = heapq.heappop(heap)
        if v in done:
            continue
        done.add(v)
        for u, dur_uv, _ in chip.transitions(v, reshape):      # transitions are symmetric
            # cost of the step u -> v (move: p of u, same duration; reshape: p of v, duration of v's shape)
            dur = dur_uv if u[2] == v[2] else (getattr(chip, "reshape_mult", 1) * max(chip.shapes[v[2]])
                                               + getattr(chip, "move_overhead", 0))   # Exp 292
            p = chip.step_prob(u, v, true=False)
            nd = d + f(dur, p)
            if nd < dist.get(u, INF):
                dist[u], nxt[u] = nd, (v, dur, p)
                heapq.heappush(heap, (nd, u))
    return dist, nxt


def _segments(chip, start, steps):
    """Occupancy of a timed path: list of (rect, t0, t1). steps = [(u, v, t0, t1)]
    including waits (u == v). The droplet rests at its goal forever after."""
    segs, t = [], 0
    cur = start
    for u, v, t0, t1 in steps:
        if t0 > t:                                     # implicit rest
            segs.append((rect(chip, cur), t, t0))
        segs.append((bbox(rect(chip, u), rect(chip, v)), t0, t1))
        cur, t = v, t1
    segs.append((rect(chip, cur), t, INF))
    return segs


def _violates(r, t0, t1, cons):
    for R, a, b in cons:
        if t0 < b and a < t1 and rects_close(r, R):
            return True
    return False


def low_level(chip, start, goal, cost, reshape, cons, ctg, max_exp=60_000, horizon=None, tcache=None):
    """Space-time A* for one droplet under constraints [(rect, a, b)]: the
    droplet may not come too close to rect during [a, b). Returns
    (steps, cost) or (None, inf). steps = [(u, v, t0, t1)]. tcache: an optional dict, shared by the calls of one
    search on an unchanged chip, that keeps each state's candidate steps (Experiment 276: same result, less time)."""
    f = COSTS[cost]
    dist, nxt = ctg
    if start not in dist:
        return None, INF
    finite_end = max([b for _, a, b in cons if b < INF] + [0])
    permanent = [(R, a, b) for R, a, b in cons if b == INF]
    goal_r = rect(chip, goal)
    near = {}                                        # rect -> time intervals of the constraints close to it (Exp 289)

    def viol(r, t0, t1):                             # same answer as _violates(r, t0, t1, cons)
        iv = near.get(r)
        if iv is None:
            iv = near[r] = [(a, b) for R, a, b in cons if rects_close(r, R)]
        for a, b in iv:
            if t0 < b and a < t1:
                return True
        return False
    horizon = horizon or 10 * (int(dist[start]) + 50)

    def shortcut(u, t):
        """Follow the optimal single-droplet path from u if it is free."""
        steps, cur = [], u
        while cur != goal:
            v, dur, p = nxt[cur]
            e = _exp_time(dur, p)
            if viol(bbox(rect(chip, cur), rect(chip, v)), t, t + e):
                return None
            steps.append((cur, v, t, t + e)); cur, t = v, t + e
        if viol(goal_r, t, INF):
            return None
        return steps

    tie = itertools.count()
    open_ = [(dist[start], next(tie), 0.0, start, 0)]
    parent = {(start, 0): None}
    best = {(start, 0): 0.0}
    exp = 0
    while open_ and exp < max_exp:
        fval, _, g, u, t = heapq.heappop(open_)
        if g > best.get((u, t), INF):
            continue
        exp += 1
        if t >= finite_end and not any(rects_close(rect(chip, u), R) for R, a, b in permanent if a <= t):
            sc = shortcut(u, t)
            if sc is not None:
                steps, node = [], (u, t)
                while parent[node] is not None:
                    prev, step = parent[node]; steps.append(step); node = prev
                steps.reverse()
                return steps + sc, g + dist[u]
        if u == goal and not viol(goal_r, t, INF):
            steps, node = [], (u, t)
            while parent[node] is not None:
                prev, step = parent[node]; steps.append(step); node = prev
            return steps[::-1], g
        if t > horizon:
            continue
        cand = tcache.get(u) if tcache is not None else None
        if cand is None:
            cand = [(u, 1, rect(chip, u), 1.0)]                       # wait one time step
            for v, dur, p in chip.transitions(u, reshape):
                if v in dist:
                    cand.append((v, _exp_time(dur, p), rect(chip, u), 1.0) if v == u else
                                (v, _exp_time(dur, p), bbox(rect(chip, u), rect(chip, v)), f(dur, p)))
            if tcache is not None:
                tcache[u] = cand
        for v, e, r, c in cand:
            if viol(r, t, t + e):
                continue
            ng = g + c
            key = (v, t + e)
            if ng < best.get(key, INF):
                best[key] = ng
                parent[key] = ((u, t), (u, v, t, t + e))
                heapq.heappush(open_, (ng + dist[v], next(tie), ng, v, t + e))
    return None, INF


def _first_conflict(segs):
    best = None
    k = len(segs)
    for i in range(k):
        for j in range(i + 1, k):
            for ri, a0, a1 in segs[i]:
                for rj, b0, b1 in segs[j]:
                    if a0 < b1 and b0 < a1 and rects_close(ri, rj):
                        t = max(a0, b0)
                        if best is None or t < best[0]:
                            best = (t, i, (ri, a0, a1), j, (rj, b0, b1))
    return best


def cbs(chip, S, G, cost, reshape, max_nodes=120, fallback_exp=100_000, max_orders=None, rotations=False):
    """Conflict-Based Search. Returns (timed steps per droplet, sum of costs,
    solved_by_cbs). Falls back to prioritised space-time planning."""
    k = len(S)
    ctgs = [cost_to_go(chip, G[i], cost, reshape) for i in range(k)]
    tcs = [{} for _ in range(k)]                       # candidate steps per droplet (Experiment 276)
    root_paths, root_costs = [], []
    for i in range(k):
        st, c = low_level(chip, S[i], G[i], cost, reshape, [], ctgs[i], tcache=tcs[i])
        if st is None:
            return None, INF, False
        root_paths.append(st); root_costs.append(c)
    tie = itertools.count()
    open_ = [(sum(root_costs), next(tie), [[] for _ in range(k)], root_paths, root_costs)]
    nodes = 0
    while open_ and nodes < max_nodes:
        total, _, cons, paths, costs = heapq.heappop(open_)
        nodes += 1
        segs = [_segments(chip, S[i], paths[i]) for i in range(k)]
        conf = _first_conflict(segs)
        if conf is None:
            return paths, total, True
        _, i, si, j, sj = conf
        for me, other_seg in ((i, sj), (j, si)):
            new_cons = [list(c) for c in cons]
            new_cons[me].append(other_seg)
            st, c = low_level(chip, S[me], G[me], cost, reshape, new_cons[me], ctgs[me], tcache=tcs[me])
            if st is None:
                continue
            new_paths = list(paths); new_paths[me] = st
            new_costs = list(costs); new_costs[me] = c
            heapq.heappush(open_, (sum(new_costs), next(tie), new_cons, new_paths, new_costs))
    # fallback: prioritised planning in space and time, longest task first,
    # then the other orders (a droplet resting at its goal can block a later one)
    first = sorted(range(k), key=lambda i: -ctgs[i][0].get(S[i], 0))
    if k <= 5 and not rotations:           # rotations: Experiment 288 (k + 1 orders at any k)
        orders = [first] + [list(o) for o in itertools.permutations(range(k)) if list(o) != first]
    else:                       # k! orders is too many (8! = 40,320): rotations and the reverse (Experiment 110)
        orders = [first[r:] + first[:r] for r in range(k)] + [first[::-1]]
    for order in orders[:max_orders]:              # max_orders: Experiment 282 (None: every order listed)
        paths, cons, total = [None] * k, [], 0.0
        for i in order:
            st, c = low_level(chip, S[i], G[i], cost, reshape, cons, ctgs[i], max_exp=fallback_exp, tcache=tcs[i])
            if st is None:
                break
            paths[i] = st; total += c
            cons = cons + _segments(chip, S[i], st)
        else:
            return paths, total, False
    return None, INF, False


def _build(chip, S, paths):
    """Moves, segments and dependencies of a joint plan (see execute_joint)."""
    k = len(S)
    moves = [[(u, v) for u, v, t0, t1 in paths[i] if u != v] for i in range(k)]
    mtime = [[t0 for u, v, t0, t1 in paths[i] if u != v] for i in range(k)]
    # occupancy segments per droplet: ("m", a) move a, ("r", a) rest after move a (a = -1: start)
    seg = []
    for i in range(k):
        L, cur, t = [], S[i], 0
        timed = [(u, v, t0, t1) for u, v, t0, t1 in paths[i] if u != v]
        for a, (u, v, t0, t1) in enumerate(timed):
            L.append((("r", a - 1), rect(chip, cur), t, t0))
            L.append((("m", a), bbox(rect(chip, u), rect(chip, v)), t0, t1))
            cur, t = v, t1
        L.append((("r", len(timed) - 1), rect(chip, cur), t, INF))
        seg.append(L)
    # before droplet j starts move b, these segments of other droplets must be over
    deps = [[[] for _ in moves[j]] for j in range(k)]
    for j in range(k):
        for b, (u, v) in enumerate(moves[j]):
            r, tb = bbox(rect(chip, u), rect(chip, v)), mtime[j][b]
            for i in range(k):
                if i != j:
                    for sid, R, a0, a1 in seg[i]:
                        if a1 <= tb and rects_close(r, R):      # i was there earlier in the plan
                            deps[j][b].append((i, sid))
    return moves, deps


def execute_joint(chip, S, G, paths, budget, rng, replan=None, stall=12, max_replans=8):
    """Execute a joint plan with an action dependency graph (Hoenig et al. 2019).
    Waits in the plan are dropped; the order between droplets is kept by the
    dependencies. With `replan` (a function of the current states returning new
    joint paths), the droplets are re-planned jointly from where they are when no
    droplet has been able to start a step for `stall` time steps. Returns
    (success, time, number of joint re-plans)."""
    k = len(S)
    moves, deps = _build(chip, S, paths)
    done, active, pos = [0] * k, [None] * k, list(S)
    replans = 0

    def over(i, sid):
        kind, a = sid
        if kind == "m":
            return done[i] > a
        # rest after move a ends when move a + 1 has started
        return done[i] > a + 1 or (active[i] is not None and active[i][0] == a + 1)

    idle = 0
    for t in range(budget):
        started = False
        for i in range(k):
            if active[i] is not None and active[i][1] <= t:
                a, _, pp = active[i]; active[i] = None
                if rng.random() < pp:
                    pos[i] = moves[i][a][1]; done[i] += 1
        if idle >= stall and replan is not None and replans < max_replans and all(a is None for a in active):
            new = replan(list(pos))                     # joint re-plan from the current states
            replans += 1
            if new is not None:
                moves, deps = _build(chip, pos, new)
                done, idle = [0] * k, 0
        for i in range(k):
            if active[i] is None and done[i] < len(moves[i]):
                b = done[i]
                u, v = moves[i][b]
                others = [st for i2 in range(k) if i2 != i
                          for st in ([pos[i2]] + ([moves[i2][active[i2][0]][1]] if active[i2] else []))]
                if any(too_close(chip, v, o) for o in others):          # safety: never touch
                    continue
                # dependencies; released only if the chip has been stuck for long
                if idle >= 30 + stall * (replan is not None) or all(over(i2, sid) for i2, sid in deps[i][b]):
                    if u[2] == v[2]:
                        dur = chip.shapes[u[2]][1] if u[0] == v[0] else chip.shapes[u[2]][0] if u[1] == v[1]                             else max(chip.shapes[u[2]])
                    else:
                        dur = max(chip.shapes[v[2]])
                    pp = chip.step_prob(u, v)
                    active[i] = (b, t + dur, pp); started = True
        idle = 0 if (started or any(a is not None for a in active)) else idle + 1
        if all(pos[i] == G[i] for i in range(k)):
            return True, t, replans
    return False, budget, replans
