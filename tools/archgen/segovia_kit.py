"""THE STONES AND THE GROUND OF SEGOVIA'S AQUEDUCT (segovia_aqueduct.py), 2026-12-25.

place    a frame on the site: OpenStreetMap metres east and south of 40.948 N, 4.1178 W (the Plaza del Azoguejo), moved so that the site's middle is the asset's
Stones   a piece of dry masonry: a core at the depth of the joints and on it every block's rounded face, in four tones, some with the lifting tongs' hole
ground   the IGN's height model, with places levelled (`flat`), falling to the world's ground beyond the strip; gy(x, z) what is drawn; drape() paving laid on it
"""
import math, random
from dem import Dem, Grid, nested
from kit import r4
from matsumoto_kit import M3, S2, Frame as Frame_, Yard as Yard_
import meshkit
from meshkit import Mesh, Solid

# (finish.js compares planes by their distance from the asset's origin: up to 750 m away here, so at 3 decimals two paint-thin faces a few cm
#  apart passed for one plane and one of them was cut away)
meshkit.r3 = lambda v: round(float(v), 5)

PI = math.pi
SHIFT = (-220.0, -90.0)
E0 = 980.0                          # metres above the sea at the asset's 0; the plaza lies at 2


class Frame(Frame_):
    def place(self, x=0, y=0, z=0, yaw=0): X, Z = self.pt(x, z); return [r4(X + SHIFT[0]), r4(y), r4(Z + SHIFT[1]), round(self.yaw + yaw, 7)]


SITE = Frame()


class Yard(Yard_):
    def put(self, role, name, m, places=None, about=None, **kw): return super().put(role, name, m, places or [SITE.place()], about, **kw)


along = lambda a, b: Frame(a[0], a[1], math.atan2(-(b[1] - a[1]), b[0] - a[0]))      # x from a to b, z to its right hand


def inside(p, P): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2 == 1


def seg_dist(p, a, b):
    ex, ez = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ez) / (ex * ex + ez * ez or 1))); return math.hypot(p[0] - a[0] - t * ex, p[1] - a[1] - t * ez)


def line_dist(p, L): return min(seg_dist(p, a, b) for a, b in zip(L, L[1:]))
def poly_dist(p, P): return 0 if inside(p, P) else line_dist(p, P + P[:1])
def smooth(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)


# ---- dry masonry ----------------------------------------------------------------------------------------------------
GAP = .05                           # how deep a joint lies behind the blocks' faces


class Stones:
    """meshes by tone (0..3), the core, the tongs' holes; put(Y, name, places) hands them to the yard"""
    def __init__(self, seed=1, holes=.42, out=GAP, soft=.075): self.q = random.Random(seed); self.t = [M3() for _ in range(4)]; self.core, self.hole = M3(), M3(); self.p, self.out, self.soft = holes, out, soft

    def boss(self, P, n, hole=True, tone=None, out=None, soft=None):
        """one block's face: the outline P (from outside, anticlockwise) at the joints' depth, its middle standing out along n"""
        out, soft = out or self.out, soft or self.soft; c = [sum(p[k] for p in P) / len(P) for k in range(3)]; q = self.q; out *= q.uniform(.75, 1.25)
        A = [(P[i][0] - P[0][0], P[i][1] - P[0][1], P[i][2] - P[0][2]) for i in (1, 2)]; w = (A[0][1] * A[1][2] - A[0][2] * A[1][1]) * n[0] + (A[0][2] * A[1][0] - A[0][0] * A[1][2]) * n[1] + (A[0][0] * A[1][1] - A[0][1] * A[1][0]) * n[2]
        if w < 0: P = P[::-1]
        I = []
        for i, p in enumerate(P):      # (moved in from both edges that meet at the corner)
            v = [0, 0, 0]
            for o in (P[i - 1], P[(i + 1) % len(P)]):
                d = [o[k] - p[k] for k in range(3)]; L = math.sqrt(sum(a * a for a in d)) or 1; s = min(soft * q.uniform(.7, 1.3), L * .32); v = [v[k] + d[k] / L * s for k in range(3)]
            I.append(tuple(p[k] + v[k] + n[k] * out for k in range(3)))
        k = tone if tone is not None else q.choices(range(4), (.36, .3, .22, .12))[0]; m = self.t[k]; o = len(m.V); N = len(P); m.V += [tuple(p) for p in P] + I
        for i in range(N): j = (i + 1) % N; m.F += [(o + i, o + j, o + N + j), (o + i, o + N + j, o + N + i)]
        m.F += [(o + N, o + N + i, o + N + i + 1) for i in range(1, N - 1)]
        size = max(math.dist(P[0], x) for x in P)
        if hole and size > .7 and abs(n[1]) < .3 and q.random() < self.p:      # (the tongs bit a little above the block's middle)
            u = (n[2], 0, -n[0]); L = math.hypot(u[0], u[2]) or 1; s = .03; du, dv = q.uniform(-.06, .06), q.uniform(.02, .09); h = [c[0] + u[0] / L * du + n[0] * (out + .004), c[1] + dv, c[2] + u[2] / L * du + n[2] * (out + .004)]
            o = len(self.hole.V); self.hole.V += [(h[0] + u[0] / L * a * s, h[1] + b * s, h[2] + u[2] / L * a * s) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; self.hole.F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]

    def cuts(self, L, size=.95):
        n = max(1, round(L / size)); e = [0] + [(i + self.q.uniform(-.22, .22)) / n for i in range(1, n)] + [1]; return [(a * L, b * L) for a, b in zip(e, e[1:])]

    def course(self, w, d, y0, y1, size=.95, core=True, sides="NESW", z=0, x=0, **kw):
        """a course of blocks round a pier, w along the line and d across it (over the blocks' faces)"""
        a, b = w / 2 - self.out, d / 2 - self.out
        if core: self.core.block(x - a, x + a, z - b, z + b, y0, y1)
        for s in sides:
            L, n = (2 * a, (0, 0, 1 if s == "S" else -1)) if s in "NS" else (2 * b, (1 if s == "E" else -1, 0, 0))
            for u, v in self.cuts(L, size):
                P = [(x - a + t, y, z + n[2] * b) if s in "NS" else (x + n[0] * a, y, z - b + t) for t, y in ((u, y0), (v, y0), (v, y1), (u, y1))]; self.boss(P, n, **kw)
        return self

    def cornice(self, w, d, h):
        """a projecting course: its foot drawn in under the blocks' round noses"""
        a, b = w / 2 - self.out, d / 2 - self.out; self.core.rings([[(sx * (a + e), y, sz * (b + e)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, e in ((0, 0), (h * .3, .12), (h - .02, .12), (h, .0))]); o = .17
        for s in "NESW":
            L, n = (2 * (a + o), (0, 0, 1 if s == "S" else -1)) if s in "NS" else (2 * (b + o), (1 if s == "E" else -1, 0, 0))
            for u, v in self.cuts(L, 1.8): self.boss([(u - a - o, y, n[2] * (b + .12)) if s in "NS" else (n[0] * (a + .12), y, u - b - o) for u, y in ((u, h * .24), (v, h * .24), (v, h), (u, h))], n, hole=False, soft=.09)
        return self

    def run(self, L, d, y0, y1, size=1.25, ends=False, **kw):
        """a course along the line from x = 0 to L, both its faces"""
        o = self.out; b = d / 2 - o; self.core.block(0, L, -b, b, y0, y1)
        for s in (1, -1):
            for u, v in self.cuts(L, size): self.boss([(t, y, s * b) for t, y in ((u, y0), (v, y0), (v, y1), (u, y1))], (0, 0, s), **kw)
        if ends:
            for s, x in ((-1, 0), (1, L)): self.boss([(x, y, t) for t, y in ((-b, y0), (b, y0), (b, y1), (-b, y1))], (s, 0, 0), **kw)
        return self

    def put(self, Y, name, places, tones=("granite 1", "granite 2", "granite 3", "granite 4"), core="granite joint", about=None, into=None):
        if into: [into(r, f"{name} {w}", m, f) for f in places for r, w, m in ((core, "cores", self.core), *[(tones[i], f"blocks {'abcd'[i]}", m) for i, m in enumerate(self.t)], ("tong hole", "tong holes", self.hole)) if m.F]; return
        if self.core.F: Y.put(core, f"{name} cores", self.core, places, about)
        for i, m in enumerate(self.t):
            if m.F: Y.put(tones[i], f"{name} blocks {'abcd'[i]}", m, places)
        if self.hole.F: Y.put("tong hole", f"{name} tong holes", self.hole, places)


def arch_curve(r, e=0.0):
    """the arch's inner line as a radius over the angle: round (e = 0), or pointed, its two centres e past the middle"""
    R = r + e; return lambda t: -e * abs(math.cos(t)) + math.sqrt(R * R - (e * math.sin(t)) ** 2)


def arch(st, p, r, depth, th, top, e=0.0, n=11, crooked=0.0):
    """an arch about x = 0 springing at y = 0: its wedge stones and, behind them, the wall over it p wide and up to `top`"""
    f = arch_curve(r, e); b = depth / 2 - st.out; hw = p / 2; c0 = math.atan2(top, hw); A = sorted({*[PI * i / n for i in range(n + 1)], c0, PI - c0}); I, O = [], []
    for t in A:
        c, s = math.cos(t), max(0, math.sin(t)); q = f(t) + st.out; I.append((q * c, q * s)); k = min(hw / abs(c) if abs(c) > 1e-6 else 1e9, top / s if s > 1e-6 else 1e9); O.append((k * c, k * s))
    m = st.core; o = len(m.V); N = len(A); m.V += [(x, y, z) for z in (b, -b) for q in (I, O) for x, y in q]
    for i in range(N - 1):
        a, d = i, N + i; u, v = 2 * N + i, 3 * N + i
        m.F += [tuple(o + j for j in t) for t in ((a, d, d + 1), (a, d + 1, a + 1), (u, v + 1, v), (u, u + 1, v + 1), (a, a + 1, u + 1), (a, u + 1, u), *(((d, v + 1, d + 1), (d, v, v + 1)) if min(O[i][1], O[i + 1][1]) > top - .01 else ()))]      # (behind: the next arch)
    m.F += [tuple(o + j for j in t) for t in ((0, 2 * N, 3 * N), (0, 3 * N, N), (N - 1, 2 * N - 1, 4 * N - 1), (N - 1, 4 * N - 1, 3 * N - 1))]
    q = st.q; C = [0] + [PI * (i + q.uniform(-crooked, crooked)) / n for i in range(1, n)] + [PI]; pt = lambda t, o_: ((f(t) + o_) * math.cos(t), (f(t) + o_) * math.sin(t))
    for a, d in zip(C, C[1:]):
        tn = q.choices(range(4), (.36, .3, .22, .12))[0]; h = th * (1 + q.uniform(-crooked, crooked)); i0, i1, o0, o1 = pt(a, st.out), pt(d, st.out), pt(a, h), pt(d, h)
        j0, j1 = pt(a, -.003), pt(d, -.003)      # (the faces reach down to the underside and close its ends)
        for s in (1, -1): st.boss([(*j0, s * b), (*o0, s * b), (*o1, s * b), (*j1, s * b)], (0, 0, s), tone=tn, hole=False)
        g = (a + d) / 2; nn = (-math.cos(g), -math.sin(g), 0)
        # (the underside: one face a stone from front to back, bevelled along its two joints only)
        w = st.out * q.uniform(.75, 1.25); e = .07 / max(r, 1); m2 = st.t[tn]; o = len(m2.V); u0, u1 = pt(a + e, st.out - w), pt(d - e, st.out - w); m2.V += [(*k, z) for k in (i0, u0, u1, i1) for z in (-b, b)]; m2.F += [tuple(o + k for k in t) for t in ((0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 7), (4, 7, 6))]
    return st


def spandrel(st, p, r, depth, th, top, e=0.0, rows=4):
    """the blocks between two arches, about the pier's middle, laid against the wedge stones' backs"""
    f = arch_curve(r, e); b = depth / 2 - st.out; pts = [((f(t) + th) * math.cos(t), (f(t) + th) * math.sin(t)) for t in (PI / 2 * i / 60 for i in range(61))]
    def w(y): x = max([a for a, h in pts if h >= y - 1e-9], default=0); return p / 2 - x
    y = [top * (i / rows) ** .9 for i in range(rows + 1)]
    for y0, y1 in zip(y, y[1:]):
        a, d = max(.04, w(y0)), max(.05, w(y1)); k = 3 if a + d > 2.7 else 2 if a + d > 1.1 else 1; sh = st.q.uniform(-.12, .12)
        C = [-1] + [-1 + 2 * (i + sh) / k for i in range(1, k)] + [1]
        for u, v in zip(C, C[1:]):
            for s in (1, -1): st.boss([(u * a, y0, s * b), (v * a, y0, s * b), (v * d, y1, s * b), (u * d, y1, s * b)], (0, 0, s))
    return st


# ---- the ground -----------------------------------------------------------------------------------------------------
class Ground:
    """heights over the asset's 0: the model, places levelled in turn [(polygon, height or f(x, z), blend), ...], the strip's edge falling to 0"""
    def __init__(self, line, zones, wide=24, fall=46, fine=((-102, -126, 78, 84),), cell=6, fcell=3, near=()):
        G = Dem("segovia-aqueduct"); self.Z, self.line, self.near = zones, line, near
        def f(x, z):
            h = G(x, z) - E0
            for P, y, bl in zones:
                d = poly_dist((x, z), P)
                if d < bl or d == 0: k = 1 - smooth(d / bl) if bl else 1; h += ((y(x, z) if callable(y) else y) - h) * k
            d = min([line_dist((x, z), line)] + [poly_dist((x, z), P) for P in near]); return round(max(0, h) * (1 - smooth((d - wide) / fall)), 1)
        self.f = f; self.coarse = Grid((-174, -174, 606, 342), cell, f); self.fine, self.y = nested(self.coarse, [(b, fcell) for b in fine], f)

    def grids(self): return [self.coarse, *self.fine]

    def cells(self, box):
        """the drawn triangles that meet a box, as [(x, y, z) * 3]"""
        for g in self.grids():
            i0, i1 = max(0, int((box[0] - g.x0) // g.c)), min(g.nx - 2, int((box[2] - g.x0) // g.c)); j0, j1 = max(0, int((box[1] - g.z0) // g.c)), min(g.nz - 2, int((box[3] - g.z0) // g.c))
            for j in range(j0, j1 + 1):
                for i in range(i0, i1 + 1):
                    x, z = g.x0 + i * g.c, g.z0 + j * g.c
                    if g is self.coarse and any(q.has(x + g.c / 2, z + g.c / 2) for q in self.fine): continue
                    P = lambda a, b: (x + a * g.c, g.H[j + b][i + a], z + b * g.c); a, b, c, d = P(0, 0), P(1, 0), P(1, 1), P(0, 1)
                    yield from ([(a, b, c), (a, c, d)] if abs(a[1] - c[1]) <= abs(b[1] - d[1]) else [(a, b, d), (b, c, d)])

    def drape(self, P, off=.05, thick=.25):
        """a paving with the outline P laid on the ground's own triangles"""
        m = M3(); ix = {}
        def vert(x, y, z):
            k = (round(x, 2), round(z, 2), round(y, 2))
            if k not in ix: ix[k] = len(m.V); m.V.append((x, y, z))
            return ix[k]
        box = (min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P)); edges = {}
        for T in self.cells(box):
            Q = [tuple(p) for p in P]; tr = [(t[0], t[2]) for t in T]; ar = (tr[1][0] - tr[0][0]) * (tr[2][1] - tr[0][1]) - (tr[1][1] - tr[0][1]) * (tr[2][0] - tr[0][0])
            for a, b in zip(tr, tr[1:] + tr[:1]):
                s = lambda q: ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) * (1 if ar > 0 else -1); R = []
                for p, q in zip(Q, Q[1:] + Q[:1]):
                    u, v = s(p), s(q)
                    if u >= -1e-9: R.append(p)
                    if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9): k = u / (u - v); R.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
                Q = R
                if len(Q) < 3: break
            if len(Q) < 3: continue
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = T; D = (z1 - z2) * (x0 - x2) + (x2 - x1) * (z0 - z2)
            def h(x, z): a = ((z1 - z2) * (x - x2) + (x2 - x1) * (z - z2)) / D; b = ((z2 - z0) * (x - x2) + (x0 - x2) * (z - z2)) / D; return a * y0 + b * y1 + (1 - a - b) * y2
            Q = [q for k, q in enumerate(Q) if math.dist(q, Q[k - 1]) > 1e-5]
            for t in ears(Q):
                i = [vert(Q[k][0], h(*Q[k]) + off, Q[k][1]) for k in t]
                if len(set(i)) < 3: continue
                m.F.append(tuple(i))
                for a, b in zip(i, i[1:] + i[:1]): edges[(a, b)] = 1
        for a, b in list(edges):      # (its rim, down into the ground)
            if (b, a) not in edges: p, q = m.V[a], m.V[b]; o = len(m.V); m.V += [(p[0], p[1] - thick, p[2]), (q[0], q[1] - thick, q[2])]; m.F += [(b, a, o), (b, o, o + 1)]
        return m


def ears(P):
    """a simple polygon (x, z) as triangles wound to face up"""
    ix = list(range(len(P))); A = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in ix)
    if A < 0: ix.reverse()
    out = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); guard = 0
    while len(ix) > 3 and guard < 500:
        guard += 1; done = False
        for k in range(len(ix)):
            a, b, c = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; v = cr(P[a], P[b], P[c])
            if abs(v) < 1e-7: ix.pop(k); done = True; break
            if v < 0 or any(i not in (a, b, c) and cr(P[a], P[b], P[i]) > 1e-9 and cr(P[b], P[c], P[i]) > 1e-9 and cr(P[c], P[a], P[i]) > 1e-9 for i in ix): continue
            out.append((c, b, a)); ix.pop(k); done = True; break
        if not done: break
    if len(ix) == 3 and abs(cr(*[P[i] for i in ix])) > 1e-7: out.append(tuple(ix[::-1]))
    return out


def prism(P, y0, y1): return {"type": "prism", "plan": {"points": [[r4(a), r4(b)] for a, b in P]}, "height": r4(y1 - y0)}


def flat(P, y0, y1):
    """a floor slab over any simple outline, closed"""
    m = M3(); n = len(P); T = ears(P); V = [(x, y1, z) for x, z in P] + [(x, y0, z) for x, z in P]; F = list(T) + [(c + n, b + n, a + n) for a, b, c in T]
    s = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    for i in range(n): j = (i + 1) % n; F += [(j, i, i + n), (j, i + n, j + n)][::1] if s < 0 else [(i, j, j + n), (i, j + n, i + n)]
    m.V, m.F = V, F; return m
