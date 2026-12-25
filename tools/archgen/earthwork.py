"""EARTHWORKS: ramparts, ravelins and moat banks as closed grass meshes on their real outline (2026-12-24, bourtange.py).

A piece of LAND is a polygon at the water's edge, walked with the land on its right (clockwise seen from above, z down), and a cross SECTION for each edge: (d, y) pairs,
d metres in from the edge. The section is carried round the outline by mitred offsets -- COLUMNS at every corner and
wherever the profile changes (a GAP: a gate's passage, a pit for casemates) -- and what is left inside the last ring is
triangulated (Delaunay) through whatever points it is given: the town's floor, the bastions' surveyed ground.

    L = Land(outline, sections=[S0, S1, ...])        # one list of (d, y) an edge, all of one length
    L.gap(edge, u0, u1, floor, side=.1)              # the profile between u0 and u1 along the edge: y = min(section, floor(d))
    L.build(points=[(x, y, z), ...])                 # the inner ground's own points
    L.part(), L.y(x, z)                              # the definition's mesh; the ground's height
"""
import math
import numpy as np
from geom import area2, inside


def sharpen(P, short=14.0):
    """an outline whose small chamfers are brought back to the corner they cut: an edge shorter than `short` gives way to
    the meeting of its neighbours (or to its own middle, where they do not meet near by)"""
    P = [tuple(p) for p in P]
    while len(P) > 4:
        n = len(P)
        L, i = min((math.dist(P[i], P[(i + 1) % n]), i) for i in range(n))
        if L >= short: break
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        q = meet(a, b, c, d)
        m = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
        P[i] = q if q and math.dist(q, m) < short else m
        P.pop((i + 1) % n)
    return P


def meet(a, b, c, d):
    """where the lines a-b and c-d cross (None: parallel)"""
    r, s = (b[0] - a[0], b[1] - a[1]), (d[0] - c[0], d[1] - c[1])
    k = r[0] * s[1] - r[1] * s[0]
    if abs(k) < 1e-6 * math.hypot(*r) * math.hypot(*s): return None
    t = ((c[0] - a[0]) * s[1] - (c[1] - a[1]) * s[0]) / k
    return a[0] + r[0] * t, a[1] + r[1] * t


def lerp(section, d):
    """the section's height at d"""
    if d <= section[0][0]: return section[0][1]
    for (a, ya), (b, yb) in zip(section, section[1:]):
        if d <= b: return ya + (yb - ya) * (d - a) / (b - a) if b > a else yb
    return section[-1][1]


def delaunay(pts):
    """Bowyer-Watson over (x, z) points: triangles as index triples (n of a few thousand: a second)"""
    rng = np.random.default_rng(7)
    P = np.array(pts, float) + rng.uniform(-1e-5, 1e-5, (len(pts), 2))
    c, r = P.mean(0), np.ptp(P, 0).max() * 20
    P = np.vstack([P, c + [-r, -r], c + [r, -r], c + [0, r]])
    n = len(pts)

    def circ(T):
        a, b, d = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
        k = 2 * (a[:, 0] * (b[:, 1] - d[:, 1]) + b[:, 0] * (d[:, 1] - a[:, 1]) + d[:, 0] * (a[:, 1] - b[:, 1]))
        A, B, C = (a ** 2).sum(1), (b ** 2).sum(1), (d ** 2).sum(1)
        x = (A * (b[:, 1] - d[:, 1]) + B * (d[:, 1] - a[:, 1]) + C * (a[:, 1] - b[:, 1])) / k
        z = (A * (d[:, 0] - b[:, 0]) + B * (a[:, 0] - d[:, 0]) + C * (b[:, 0] - a[:, 0])) / k
        return np.stack([x, z, (a[:, 0] - x) ** 2 + (a[:, 1] - z) ** 2], 1)

    T = np.array([[n, n + 1, n + 2]]); O = circ(T)
    for i in np.lexsort((P[:n, 1], P[:n, 0] // 12)):
        bad = (O[:, 0] - P[i, 0]) ** 2 + (O[:, 1] - P[i, 1]) ** 2 < O[:, 2]
        E = {}
        for t in T[bad].tolist():
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if (e[1], e[0]) in E: del E[(e[1], e[0])]
                else: E[e] = 1
        N = np.array([[a, b, i] for a, b in E])
        T = np.vstack([T[~bad], N]); O = np.vstack([O[~bad], circ(N)])
    return T[(T < n).all(1)]


class Land:
    def __init__(self, outline, sections, out=False):
        """`out`: the land lies outside the outline (the far bank of a moat); build() then takes the border"""
        self.P = [tuple(p) for p in outline]
        assert (area2(self.P) > 0) != out, "the outline runs the wrong way round"
        n = len(self.P)
        self.S = sections if isinstance(sections[0], list) else [list(sections)] * n
        self.K = len(self.S[0])
        assert all(len(s) == self.K for s in self.S) and len(self.S) == n
        self.gaps, self.V, self.F = [], [], []
        self.dir = []
        for i in range(n):
            a, b = self.P[i], self.P[(i + 1) % n]
            L = math.dist(a, b)
            self.dir.append(((b[0] - a[0]) / L, (b[1] - a[1]) / L, L))

    def at(self, i, u, d):
        """the point u along edge i and d in from it"""
        (ux, uz, _), (x, z) = self.dir[i], self.P[i]
        return x + ux * u - uz * d, z + uz * u + ux * d

    def locate(self, i, x, z):
        (ux, uz, _), (a, b) = self.dir[i], self.P[i]
        return (x - a) * ux + (z - b) * uz, -(x - a) * uz + (z - b) * ux

    def corner(self, i, k):
        """corner i (before edge i) on ring k: the meeting of both edges' offsets"""
        j = i - 1
        da, db = self.S[j][k][0], self.S[i][k][0]
        return meet(self.at(j, 0, da), self.at(j, 1, da), self.at(i, 0, db), self.at(i, 1, db)) or self.at(i, 0, db)

    def span(self, i, k):
        """where edge i's ring k begins and ends, along the edge"""
        d = self.S[i][k][0]
        return self.locate(i, *self.corner(i, k))[0], self.locate(i, *self.corner((i + 1) % len(self.P), k))[0]

    def gap(self, i, u0, u1, floor, side=.1):
        self.gaps.append((i, u0, u1, floor, side))

    def height(self, i, u, d):
        """the section with its gaps"""
        y = lerp(self.S[i], d)
        for g, u0, u1, floor, side in self.gaps:
            if g == i and u0 - side < u < u1 + side:
                f = floor(d)
                if f is None or f >= y: continue
                w = max(0, u0 - u, u - u1) / side
                y = f + (y - f) * w
        return y

    def build(self, points=(), step=6.0, border=None, ends=9.0):
        """`ends`: how far in a section grows out of a lower neighbour's at a corner; `step`: the last ring's points apart"""
        n, K = len(self.P), self.K
        cols = []                                          # (edge, u or None for the corner)
        low = lambda i: max(y for _, y in self.S[i])
        for i in range(n):
            L, us = self.dir[i][2], set()
            for g, u0, u1, _, side in self.gaps:
                if g == i: us |= {u0 - side, u0, u1, u1 + side}
            if low(i - 1) < low(i) - .5: us.add(ends)
            if low((i + 1) % n) < low(i) - .5: us.add(L - ends)
            cols.append([(i, None)] + [(i, u) for u in sorted(us)])
        V, ring = [], [[] for _ in range(K)]
        for i in range(n):
            m = len(cols[i])
            for c, (e, u) in enumerate(cols[i]):
                for k in range(K):
                    if u is None:
                        x, z = self.corner(i, k)
                        lo = i if low(i) <= low(i - 1) else i - 1
                        y = self.S[lo][k][1]
                    else:
                        d, y = self.S[e][k]
                        a, b = self.span(e, k)
                        q = min(max(u, a + .03 * c), b - .03 * (m - c))
                        x, z = self.at(e, q, d); y = self.height(e, u, d)
                    ring[k].append(len(V)); V.append((x, y, z))
        F, N = [], len(ring[0])
        for k in range(K - 2):
            for c in range(N):
                a, b, p, q = ring[k][c], ring[k][(c + 1) % N], ring[k + 1][c], ring[k + 1][(c + 1) % N]
                F += [(a, b, q), (a, q, p)]
        base, nf = len(V), len(F)
        splits = [max(1, round(math.dist(V[ring[-1][c]][::2], V[ring[-1][(c + 1) % N]][::2]) / step)) for c in range(N)]
        for attempt in range(6):
            V, F, loop, at = V[:base], F[:nf], [], []
            for c in range(N):
                a, b = V[ring[-1][c]], V[ring[-1][(c + 1) % N]]
                at.append(len(loop)); loop.append(ring[-1][c])
                for s in range(1, splits[c]):
                    t = s / splits[c]
                    loop.append(len(V)); V.append(tuple(p + (q - p) * t for p, q in zip(a, b)))
            for c in range(N):
                a, b = ring[-2][c], ring[-2][(c + 1) % N]
                run = [loop[(at[c] + s) % len(loop)] for s in range(splits[c] + 1)]
                h = len(run) // 2
                F += [(a, run[s + 1], run[s]) for s in range(h)] + [(a, b, run[h])] + [(b, run[s + 1], run[s]) for s in range(h, len(run) - 1)]
            loops = [loop]
            if border:
                loops.append(list(range(len(V), len(V) + len(border)))); V += [tuple(p) for p in border]
            inner = [p for l in loops for p in l]
            cloud = [(V[p][0], V[p][2]) for p in inner]
            grid = np.array(cloud)
            for x, y, z in points:
                if np.min((grid[:, 0] - x) ** 2 + (grid[:, 1] - z) ** 2) > .004: V.append((x, y, z)); inner.append(len(V) - 1); cloud.append((x, z))
            T = delaunay(cloud)
            E = {frozenset(e) for t in T.tolist() for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
            bad = [s for s in range(len(loop)) if frozenset((s, (s + 1) % len(loop))) not in E]
            if not bad: break
            for c in {max(q for q in range(N) if at[q] <= s) for s in bad}: splits[c] *= 2
        else:
            raise SystemExit(f"earthwork: {len(bad)} edges of the last ring are not in the triangulation: {[cloud[s] for s in bad[:4]]}")
        poly = [cloud[s] for s in range(len(loop))]
        lim = [(p[0], p[2]) for p in border] if border else None
        for a, b, c in T.tolist():
            x, z = (sum(cloud[q][w] for q in (a, b, c)) / 3 for w in (0, 1))
            if border: keep = not inside(x, z, poly) and inside(x, z, lim)
            else: keep = inside(x, z, poly)
            if keep: F.append((inner[a], inner[b], inner[c]))
        self.V, self.F = V, []
        A = np.array(V)
        for a, b, c in F:                                  # (a heightfield: every face looks up)
            ny = (A[b, 2] - A[a, 2]) * (A[c, 0] - A[a, 0]) - (A[b, 0] - A[a, 0]) * (A[c, 2] - A[a, 2])
            if abs(ny) < 1e-7: continue
            self.F.append((a, b, c) if ny > 0 else (a, c, b))
        self._tri = A[np.array(self.F)]
        return self

    def y(self, x, z, default=None):
        """the ground's height at (x, z): the highest where faces lie over one another"""
        a, b, c = self._tri[:, 0], self._tri[:, 1], self._tri[:, 2]
        k = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2])
        with np.errstate(all="ignore"):
            u = ((b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])) / k
            v = ((c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])) / k
        m = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6)
        if not m.any(): return default
        return float((u * a[:, 1] + v * b[:, 1] + (1 - u - v) * c[:, 1])[m].max())

    def part(self, **kw):
        used = sorted({p for f in self.F for p in f}); at = {p: i for i, p in enumerate(used)}
        return {"type": "mesh", "verts": [round(c, 3) for p in used for c in self.V[p]], "faces": [at[p] for f in self.F for p in f], "walked": True, **kw}
