"""
Fast exact planner for the reshaping router (same model and costs as
medaroute.shapes.plan with a FrontierChip without walls), for long lifetime runs.

The state graph (position x shape) and every edge's frontier rectangles are fixed
for a chip size, so they are built once. For a new health map only the edge costs
change: each is one or two rectangle sums from a 2-D prefix sum, computed for all
edges at once. The least-cost path is then found by scipy's Dijkstra.
"""
from __future__ import annotations

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra


class StateGraph:
    def __init__(self, H, W, shapes):
        self.H, self.W, self.shapes = H, W, list(shapes)
        S = len(self.shapes)
        self.off = []                          # state index offset per shape
        n = 0
        for h, w in self.shapes:
            self.off.append(n)
            n += (H - h + 1) * (W - w + 1)
        self.N = n
        src, dst, dur = [], [], []
        # factor rectangles: A (added) minus B (subtracted), m = cell count; up to 2 factors
        fA = [[], []]; fB = [[], []]; fm = [[], []]
        empty = (0, 0, 0, 0)

        def add(u, v, d, factors):
            src.append(u); dst.append(v); dur.append(d)
            for k in range(2):
                if k < len(factors):
                    A, B, m = factors[k]
                else:
                    A, B, m = (0, 0, 1, 1), empty, -1          # m = -1: factor is 1
                fA[k].append(A); fB[k].append(B); fm[k].append(m)

        for s, (h, w) in enumerate(self.shapes):
            for y in range(H - h + 1):
                for x in range(W - w + 1):
                    u = self.idx(y, x, s)
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == dx == 0:
                                continue
                            y2, x2 = y + dy, x + dx
                            if not (0 <= y2 <= H - h and 0 <= x2 <= W - w):
                                continue
                            fac = []
                            if dx:
                                col = x + w if dx > 0 else x - 1
                                fac.append(((y2, col, y2 + h, col + 1), empty, h))
                            if dy:
                                row = y + h if dy > 0 else y - 1
                                fac.append(((row, x2, row + 1, x2 + w), empty, w))
                            d = w if dy == 0 else h if dx == 0 else max(h, w)
                            add(u, self.idx(y2, x2, s), d, fac)
                    for s2, (h2, w2) in enumerate(self.shapes):
                        if s2 == s:
                            continue
                        for y2 in (y - 1, y, y + 1):
                            if abs((y2 + h2) - (y + h)) > 1 or not (0 <= y2 <= H - h2):
                                continue
                            for x2 in (x - 1, x, x + 1):
                                if abs((x2 + w2) - (x + w)) > 1 or not (0 <= x2 <= W - w2):
                                    continue
                                iy0, ix0 = max(y, y2), max(x, x2)
                                iy1, ix1 = min(y + h, y2 + h2), min(x + w, x2 + w2)
                                inter = (iy0, ix0, iy1, ix1) if (iy1 > iy0 and ix1 > ix0) else empty
                                n_int = (iy1 - iy0) * (ix1 - ix0) if inter != empty else 0
                                n_new = h2 * w2 - n_int
                                fac = [((y2, x2, y2 + h2, x2 + w2), inter, n_new)] if n_new > 0 else []
                                add(u, self.idx(y2, x2, s2), max(h2, w2), fac)
        self.src = np.array(src); self.dst = np.array(dst); self.dur = np.array(dur, float)
        self.A = [np.array(a) for a in fA]; self.B = [np.array(b) for b in fB]
        self.m = [np.array(m, float) for m in fm]
        # state -> (y, x, s)
        self.states = np.zeros((self.N, 3), int)
        for s, (h, w) in enumerate(self.shapes):
            ys, xs = np.mgrid[0:H - h + 1, 0:W - w + 1]
            i = self.off[s] + ys.ravel() * (W - w + 1) + xs.ravel()
            self.states[i] = np.c_[ys.ravel(), xs.ravel(), np.full(i.size, s)]

    def idx(self, y, x, s):
        h, w = self.shapes[s]
        return self.off[s] + y * (self.W - w + 1) + x

    def edge_prob(self, D):
        C = np.pad(np.asarray(D, float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        box = lambda R: C[R[:, 2], R[:, 3]] - C[R[:, 0], R[:, 3]] - C[R[:, 2], R[:, 1]] + C[R[:, 0], R[:, 1]]
        p = np.ones(len(self.src))
        for k in range(2):
            used = self.m[k] > 0
            val = (box(self.A[k]) - box(self.B[k])) / np.where(used, self.m[k], 1.0)
            p = p * np.where(used, val, 1.0)
        return p

    def plan(self, D, start, goal, cost="health_time", reshape=True):
        """Same contract as medaroute.shapes.plan: list of (next_state, dur, p) or None."""
        p = self.edge_prob(D)
        if cost == "health_time":
            c = self.dur / np.maximum(p, 1e-3)
        elif cost == "time":
            c = self.dur.copy()
        elif cost == "health":
            c = 1.0 / np.maximum(p, 1e-3)
        else:
            c = np.ones_like(p)
        G, order = self._graph(reshape)
        G.data = c[order]
        s, g = self.idx(*start), self.idx(*goal)
        dist, pred = dijkstra(G, indices=s, return_predecessors=True)
        if not np.isfinite(dist[g]):
            return None
        seq = [g]
        while seq[-1] != s:
            seq.append(pred[seq[-1]])
        seq.reverse()
        # edge lookup for durations / probabilities
        out = []
        for a, b in zip(seq[:-1], seq[1:]):
            e = self._edge(a, b)
            out.append((tuple(int(t) for t in self.states[b]), int(self.dur[e]), float(p[e])))
        return out

    def _graph(self, reshape):
        """CSR structure built once; returns it and the edge order of its data."""
        if not hasattr(self, "_G"):
            self._G = {}
        if reshape not in self._G:
            keep = np.ones(len(self.src), bool) if reshape else \
                self.states[self.src, 2] == self.states[self.dst, 2]
            e = np.nonzero(keep)[0]
            G = csr_matrix((e + 1.0, (self.src[e], self.dst[e])), shape=(self.N, self.N))
            G.sort_indices()
            self._G[reshape] = (G, G.data.astype(int) - 1)
        return self._G[reshape]

    def _edge(self, a, b):
        if not hasattr(self, "_eidx"):
            self._eidx = {(int(u), int(v)): i for i, (u, v) in enumerate(zip(self.src, self.dst))}
        return self._eidx[(int(a), int(b))]
