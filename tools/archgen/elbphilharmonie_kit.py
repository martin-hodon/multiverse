"""THE ELBPHILHARMONIE'S GEOMETRY: plane regions as convex cells (cut, clipped, made into slabs with holes), skins built face by face, and the
TERRACE of a vineyard hall -- a line on the plan, so many rows behind it, its smooth soffit, its parapet and its seats.

Region  a list of convex outlines: Region(P).minus(K).within(K); slab(name, R, y0, y1) draws it with its sides only where it ends
Skin    faces wound to look the way they are told; part() a `mesh`
offset  a line moved sideways, its corners mitred
"""
import math
from geom import area2
from meshkit import r3

ccw = lambda P: [tuple(p[:2]) for p in (P if area2([p[:2] for p in P]) > 0 else P[::-1])]


def halves(P, a, b):
    """a convex outline cut by the line a -> b: what lies on its left (as area2 counts), what lies on its right"""
    f = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
    L, R = [], []
    for p, q in zip(P, P[1:] + P[:1]):
        u, v = f(p), f(q)
        if u >= -1e-9: L.append(p)
        if u <= 1e-9: R.append(p)
        if u * v < -1e-15 and abs(u) > 1e-9 and abs(v) > 1e-9:
            t = u / (u - v); m = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t); L.append(m); R.append(m)
    ok = lambda Q: Q if len(Q) > 2 and abs(area2(Q)) > 2e-4 else None
    return ok(L), ok(R)


def clip(P, K):
    """a convex outline within a convex one"""
    P, K = ccw(P), ccw(K)
    for a, b in zip(K, K[1:] + K[:1]):
        P = halves(P, a, b)[0]
        if not P: return None
    return P


def clip_line(a, b, K):
    """the piece of a segment within a convex outline"""
    t0, t1, K = 0.0, 1.0, ccw(K)
    for p, q in zip(K, K[1:] + K[:1]):
        f = lambda s: (q[0] - p[0]) * (s[1] - p[1]) - (q[1] - p[1]) * (s[0] - p[0]); u, v = f(a), f(b)
        if u < 0 and v < 0: return None
        if u < 0: t0 = max(t0, u / (u - v))
        elif v < 0: t1 = min(t1, u / (u - v))
    if t1 - t0 < 1e-4: return None
    g = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    return g(t0), g(t1)


class Region:
    def __init__(self, *cells): self.C = [ccw(c) for c in cells]

    def within(self, K): return Region(*[q for q in (clip(c, K) for c in self.C) if q])

    def minus(self, *Ks):
        C = self.C
        for K in Ks:
            K, out = ccw(K), []
            for c in C:
                if not clip(c, K): out.append(c); continue
                for a, b in zip(K, K[1:] + K[:1]):
                    c, o = halves(c, a, b)
                    if o: out.append(o)
                    if not c: break
            C = out
        return Region(*C)

    def has(self, x, z): return any(all((b[0] - a[0]) * (z - a[1]) - (b[1] - a[1]) * (x - a[0]) >= -1e-7 for a, b in zip(c, c[1:] + c[:1])) for c in self.C)

    def rim(self):
        """the edges it ends at, each with the way out"""
        V = [p for c in self.C for p in c]
        for c in self.C:
            for a, b in zip(c, c[1:] + c[:1]):
                L = math.dist(a, b)
                if L < 1e-4: continue
                e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (e[1], -e[0])
                S = sorted({0.0, L, *[round(s, 5) for p in V for s in [(p[0] - a[0]) * e[0] + (p[1] - a[1]) * e[1]] if 1e-3 < s < L - 1e-3 and abs((p[0] - a[0]) * n[0] + (p[1] - a[1]) * n[1]) < 2e-3]})
                for s, t in zip(S, S[1:]):
                    m = (s + t) / 2
                    if not self.has(a[0] + e[0] * m + n[0] * .004, a[1] + e[1] * m + n[1] * .004): yield (a[0] + e[0] * s, a[1] + e[1] * s), (a[0] + e[0] * t, a[1] + e[1] * t), n


def grid(R, step):
    """a region cut on the lines of a square grid"""
    out = []
    for c in R.C:
        cs = [c]
        for ax in (0, 1):
            nx = []
            for q in cs:
                lo, hi = min(p[ax] for p in q), max(p[ax] for p in q); k = math.floor(lo / step + 1e-6) + 1
                while q and k * step < hi - 1e-6:
                    v = k * step; a, b = ((v, 0), (v, 1)) if ax == 0 else ((1, v), (0, v)); l, r = halves(q, a, b)
                    if l: nx.append(l)
                    q = r; k += 1
                if q: nx.append(q)
            cs = nx
        out += cs
    return Region(*out)


class Skin:
    def __init__(self): self.V, self.F, self.ix = [], [], {}

    def v(self, p):
        p = tuple(r3(c) for c in p)
        if p not in self.ix: self.ix[p] = len(self.V); self.V.append(p)
        return self.ix[p]

    def face(self, P, n):
        """a flat (or nearly flat) convex face looking the way n"""
        I = [self.v(p) for p in P]; I = [i for k, i in enumerate(I) if i != I[k - 1]]
        if len(I) < 3: return self
        s = [0, 0, 0]
        for a, b in zip(I, I[1:] + I[:1]):
            a, b = self.V[a], self.V[b]
            s[0] += (a[1] - b[1]) * (a[2] + b[2]); s[1] += (a[2] - b[2]) * (a[0] + b[0]); s[2] += (a[0] - b[0]) * (a[1] + b[1])
        if s[0] * n[0] + s[1] * n[1] + s[2] * n[2] < 0: I = I[::-1]
        for k in range(1, len(I) - 1):
            if len({I[0], I[k], I[k + 1]}) == 3: self.F.append((I[0], I[k], I[k + 1]))
        return self

    def flat(self, R, y, up=1):
        for c in R.C: self.face([(x, y(x, z) if callable(y) else y, z) for x, z in c], (0, up, 0))
        return self

    def sides(self, R, y0, y1):
        h = lambda y, p: y(*p) if callable(y) else y
        for a, b, n in R.rim(): self.face([(a[0], h(y0, a), a[1]), (b[0], h(y0, b), b[1]), (b[0], h(y1, b), b[1]), (a[0], h(y1, a), a[1])], (n[0], 0, n[1]))
        return self

    def rings(self, R, out=None, loop=False):
        """rows of points skinned one to the next, looking away from the middle of their ring (or the way `out(p)` says)"""
        for a, b in zip(R, R[1:]):
            for i in range(len(a) if loop else len(a) - 1):
                j = (i + 1) % len(a); q = [a[i], a[j], b[j], b[i]]; m = [sum(p[c] for p in q) / 4 for c in range(3)]
                self.face([q[0], q[1], q[2]], out(m)); self.face([q[0], q[2], q[3]], out(m))
        return self

    def part(self, **kw): return {"type": "mesh", "verts": [c for v in self.V for c in v], "faces": [i for f in self.F for i in f], **kw}


def offset(L, d):
    """a line (x, z) moved d to its right (as it runs, seen from above with z down the page: its left hand is -)"""
    N = []
    for a, b in zip(L, L[1:]): l = math.dist(a, b); N.append((-(b[1] - a[1]) / l, (b[0] - a[0]) / l))
    out = []
    for i, p in enumerate(L):
        m, n = N[max(i - 1, 0)], N[min(i, len(N) - 1)]; k = max(.4, 1 + m[0] * n[0] + m[1] * n[1])
        out.append((p[0] + d * (m[0] + n[0]) / k, p[1] + d * (m[1] + n[1]) / k))
    return out


def lengths(L):
    S = [0.0]
    for a, b in zip(L, L[1:]): S.append(S[-1] + math.dist(a, b))
    return S


def at_s(L, s):
    """the point s along a line, and its direction there"""
    S = lengths(L); i = next((k for k in range(len(L) - 1) if S[k + 1] >= s), len(L) - 2); a, b = L[i], L[i + 1]; l = S[i + 1] - S[i] or 1; f = (s - S[i]) / l
    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), ((b[0] - a[0]) / l, (b[1] - a[1]) / l)


def seg_d(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz))); return math.dist(p, (a[0] + dx * t, a[1] + dz * t))


class Terrace:
    """ROWS OF SEATS BEHIND A LINE: `L` the parapet's line, the rows behind it on its right (`side` -1: its left); row k's floor at y0 + k rise, `n` rows of
    `pitch`, then a gangway as far as `clip`, the hall's wall (or `gang` metres)"""
    def __init__(self, L, n, y0, rise, clip=None, pitch=.924, side=1, gang=14.0, t=.42, top=None):
        self.L, self.n, self.y0, self.rise, self.K, self.p, self.s, self.t = [tuple(q) for q in L], n, y0, rise, clip, pitch, side, t
        self.top = y0 + n * rise if top is None else top; self.gang = gang
        self.O = [offset(self.L, side * pitch * k) for k in range(n + 1)] + [offset(self.L, side * (pitch * n + gang))]
        self.y = [y0 + k * rise for k in range(n)] + [self.top]

    def under(self, x, z):
        d = min(seg_d((x, z), a, b) for a, b in zip(self.L, self.L[1:])); return self.y0 - self.t + self.rise * max(0, min(self.n, d / self.p) - 1)

    def cells(self, k): return [c for a, b, c_, d in zip(self.O[k], self.O[k][1:], self.O[k + 1][1:], self.O[k + 1]) for c in [clip([a, b, c_, d], self.K) if self.K else ccw([a, b, c_, d])] if c]

    def floor(self):
        S = Skin()
        for k in range(self.n + 1):
            for c in self.cells(k): S.face([(x, self.y[k], z) for x, z in c], (0, 1, 0))
            if k:
                for a, b in zip(self.O[k], self.O[k][1:]):
                    q = clip_line(a, b, self.K) if self.K else (a, b)
                    if q: a_, b_ = q; S.face([(a_[0], self.y[k - 1], a_[1]), (b_[0], self.y[k - 1], b_[1]), (b_[0], self.y[k], b_[1]), (a_[0], self.y[k], a_[1])], (self.s * (b[1] - a[1]), 0, -self.s * (b[0] - a[0])))
        return S

    def body(self, down=None, gap=None, ends=(1, 1), low=None):
        """its soffit, its ends, and (`down`) the wall under its front as far as the floor below, left open at each `gap` (from, to along the line, up to a height)"""
        S = Skin(); deep = lambda x, z: self.under(x, z) if low is None else low
        for k in range(self.n + 1):
            if low is None:
                for c in self.cells(k): S.face([(x, self.under(x, z), z) for x, z in c], (0, -1, 0))
            for e, i in ((0, 0), (1, -1)):
                q = clip_line(self.O[k][i], self.O[k + 1][i], self.K) if self.K else (self.O[k][i], self.O[k + 1][i])
                if ends[e] and q: a, b = q; d = self.L[1] if i == 0 else self.L[-2]; S.face([(a[0], deep(*a), a[1]), (b[0], deep(*b), b[1]), (b[0], self.y[k], b[1]), (a[0], self.y[k], a[1])], (self.L[i][0] - d[0], 0, self.L[i][1] - d[1]))
        if down is not None:
            s = 0
            for a, b in zip(self.L, self.L[1:]):
                l = math.dist(a, b); q = sorted({0, l, *[min(l, max(0, e - s)) for w in gap or () for e in w[:2]]}); g = [(u, v, next((w[2] for w in gap or () if w[0] <= s + (u + v) / 2 <= w[1]), down)) for u, v in zip(q, q[1:])]
                for u, v, y in g:
                    if v - u < 1e-3: continue
                    f = lambda w: (a[0] + (b[0] - a[0]) * w / l, a[1] + (b[1] - a[1]) * w / l); p, q = f(u), f(v)
                    S.face([(p[0], y, p[1]), (q[0], y, q[1]), (q[0], self.y0, q[1]), (p[0], self.y0, p[1])], (self.s * (b[1] - a[1]), 0, -self.s * (b[0] - a[0])))
                s += l
        return S

    def parapet(self, h=.8, drop=.25, lo=0.0, hi=None):
        """the white breast: leaning out, rounded at its head"""
        L = part_line(self.L, lo, hi) if lo or hi is not None else self.L
        prof = [(.02, -self.t - .02), (-.12, -self.t - drop), (-.3, -self.t + .05), (-.34, .3), (-.3, h - .12), (-.2, h), (-.06, h), (.02, h - .06), (.02, 0)]; R = [[(p[0], self.y0 + y, p[1]) for p in offset(L, self.s * d)] for d, y in prof + prof[:1]]
        S = Skin(); c = [offset(L, -self.s * .15)]
        for a, b in zip(R, R[1:]):
            for i in range(len(L) - 1):
                q = [a[i], a[i + 1], b[i + 1], b[i]]; m = ((c[0][i][0] + c[0][i + 1][0]) / 2, self.y0 + .2, (c[0][i][1] + c[0][i + 1][1]) / 2); S.face(q, [sum(p[e] for p in q) / 4 - m[e] for e in range(3)])
        for i, o in ((0, 1), (-1, -2)): S.face([r[i] for r in R[:-1]], (L[i][0] - L[o][0], 0, L[i][1] - L[o][1]))
        return S

    def aisle(self, f): return f * lengths(self.L)[-1]

    def seats(self, aisles=(), w=.56, wide=1.15, keep=.45, rows=None, skip=None, free=0.0):
        """the seats' places (x, y, z, yaw), aisles (fractions along the line) left open"""
        out = []
        for k in (range(self.n) if rows is None else rows):
            Lk = offset(self.L, self.s * (self.p * k + .60)); T = lengths(Lk)[-1]; cuts = sorted([0 - wide / 2 + keep, *[f * T for f in aisles], T + wide / 2 - keep])
            for a, b in zip(cuts, cuts[1:]):
                a, b = a + wide / 2, b - wide / 2; m = int((b - a) / w)
                for j in range(m):
                    s = a + (b - a - m * w) / 2 + (j + .5) * w; p, d = at_s(Lk, s); q = (-d[1] * self.s, d[0] * self.s)
                    if self.K and not all((b_[0] - a_[0]) * (p[1] + q[1] * .4 - a_[1]) - (b_[1] - a_[1]) * (p[0] + q[0] * .4 - a_[0]) > .12 * math.dist(a_, b_) for K in [ccw(self.K)] for a_, b_ in zip(K, K[1:] + K[:1])): continue
                    if skip and skip(*p): continue
                    out.append((p[0], self.y[k], p[1], math.atan2(-q[0], -q[1])))
        return out

    def treads(self, aisles, w=1.0):
        """the half steps in the aisles: a step's middle, its yaw, before every riser"""
        out = []
        for k in range(1, self.n + 1):
            Lk = offset(self.L, self.s * (self.p * k - .17)); T = lengths(Lk)[-1]
            for f in aisles: p, d = at_s(Lk, f * T); out.append((p[0], self.y[k - 1], p[1], math.atan2(-d[1], d[0])))
        return out


def part_line(L, s0, s1=None):
    S = lengths(L); s1 = S[-1] if s1 is None else s1
    return [at_s(L, s0)[0], *[p for p, s in zip(L, S) if s0 + 1e-3 < s < s1 - 1e-3], at_s(L, s1)[0]]


def rounded(L, r=2.0, k=4):
    """a line's inner corners rounded off by quadratic curves, r back from each"""
    out = [tuple(L[0])]
    for a, b, c in zip(L, L[1:], L[2:]):
        d0, d1 = min(r, math.dist(a, b) * .45), min(r, math.dist(b, c) * .45); go = lambda p, q, d: tuple(u + (v - u) * d / math.dist(p, q) for u, v in zip(p, q))
        p, q = go(b, a, d0), go(b, c, d1)
        out += [tuple((1 - t) ** 2 * p[e] + 2 * t * (1 - t) * b[e] + t * t * q[e] for e in (0, 1)) for t in [i / k for i in range(k + 1)]]
    return out + [tuple(L[-1])]
