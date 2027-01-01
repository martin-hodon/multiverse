"""THE SPHERICAL SOLUTION (2026-12-22, the Sydney Opera House): shells cut from one sphere, as Utzon cut every roof shell of
the Opera House from a sphere of radius 75.2 m (1961) -- each half-shell a SPHERICAL TRIANGLE whose ribs are great circles
fanning from its pedestal (the "pole") to a cut: the vertical plane on the hall's axis for a main shell (its ridge), the
podium's level for a side shell. The engine draws one with the `sphereshell` part type (code/js/arch/sphereshell.js); this
module finds the sphere through three corners, writes the parts, and answers the questions a generator asks of the shells
it has made: is a point on one, where does a plumb line from a point first meet one, the points along an edge -- so a
glass wall can be hung from a shell's mouth down to the podium or to the back of the shell in front of it.

    from spherical import Shell, sheet
    s = Shell(pole=(x, y, z), a=tip, b=back, out=(-1, .5, 0))     # the sphere through the three, bulging toward `out`
    add("shell tiles", s.part("tiles")); add("shell ribs", s.part("ribs", depth=(1.0, 1.6)))
    s.edge("a", 12, inset=.8)          # 13 points from the pole to the tip, .8 m in under the outer surface
    drop((x, y, z), shells)            # the highest shell surface under the point, or None
    verts, faces = sheet(rows_of_points, t)   # a closed slab t thick from a grid of points (a `mesh` part)
"""
import math

R_SYDNEY = 75.2          # the radius of every shell of the Sydney Opera House (Utzon's spherical solution)
STEP_SYDNEY = 3.65       # degrees between the ribs of a shell (Arup; M. Lewis, J. Proc. Roy. Soc. NSW 106, 1973)

r4 = lambda v: round(v, 4)
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def add3(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    l = norm(a) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def sphere_through(P, A, B, R, out):
    """the centre of the sphere of radius R through P, A and B that bulges toward `out` (its centre on the other side of
    their plane); ValueError if R is less than their circle's radius"""
    a, b = sub(A, P), sub(B, P)
    n = cross(a, b); nn = dot(n, n)
    if nn < 1e-12: raise ValueError("the three corners are in a line")
    cc = add3(P, mul(cross(sub(mul(b, dot(a, a)), mul(a, dot(b, b))), n), 1 / (2 * nn)))
    rc = norm(sub(cc, P))
    if rc > R: raise ValueError(f"corners {rc:.2f} m round: more than the sphere's {R} m")
    h = math.sqrt(R * R - rc * rc); u = unit(n)
    if dot(u, out) > 0: u = mul(u, -1)
    return add3(cc, mul(u, h))


class Shell:
    """one spherical triangle: ribs from `pole` (great circles) between the rib through `a` and the rib through `b`, each
    ending on `cut` ((normal, point); default the vertical plane through a and b); the sphere through the three of
    radius R, bulging toward `out`"""

    def __init__(self, pole, a, b, R=R_SYDNEY, out=(0, 1, 0), cut=None, centre=None, step=STEP_SYDNEY, rows=10):
        self.R, self.step, self.rows = R, step, rows
        self.C = tuple(centre) if centre else sphere_through(pole, a, b, R, out)
        on = lambda X: add3(self.C, mul(unit(sub(X, self.C)), R))
        self.pole, self.a, self.b = on(pole), on(a), on(b)
        if cut is None:
            h = sub(self.b, self.a); n = unit((-h[2], 0, h[0])); cut = (n, self.a)
        n, q = unit(cut[0]), cut[1]
        c0 = dot(n, q)
        if dot(n, self.pole) - c0 > 0: n, c0 = mul(n, -1), -c0
        self.cut = (n, c0)
        self.u0 = unit(sub(self.pole, self.C))
        tan = lambda X: unit(sub(sub(X, self.C), mul(self.u0, dot(sub(X, self.C), self.u0))))
        self.dA, self.dB = tan(self.a), tan(self.b)
        self.w = cross(self.u0, self.dA)
        self.phi = math.atan2(dot(self.w, self.dB), dot(self.dA, self.dB))

    # ---- what the engine is given
    def part(self, skin="tiles", **kw):
        d = {"type": "sphereshell", "skin": skin, "centre": [r4(v) for v in self.C], "radius": self.R, "pole": [r4(v) for v in self.pole],
             "from": [r4(v) for v in self.a], "to": [r4(v) for v in self.b], "step": self.step, "rows": self.rows}
        n, c0 = self.cut
        d["cut"] = {"normal": [r4(v) for v in n], "point": [r4(v) for v in mul(n, c0)]}
        d.update(kw)
        return d

    # ---- questions
    def rib_end(self, f):
        """the angle from the pole at which the rib a fraction f of the way from a to b meets the cut"""
        d = self.dir(f); n, c0 = self.cut
        al, be, ga = dot(n, self.C) - c0, self.R * dot(n, self.u0), self.R * dot(n, d)
        rho, de = math.hypot(be, ga), math.atan2(ga, be)
        if rho <= abs(al): return math.pi / 2
        q = math.acos(-al / rho)
        c = [t for t in (de - q, de + q, de - q + 2 * math.pi, de + q + 2 * math.pi, de - q - 2 * math.pi, de + q - 2 * math.pi) if 1e-6 < t <= math.pi]
        return min(c) if c else math.pi / 2

    def dir(self, f):
        g = self.phi * f
        return add3(mul(self.dA, math.cos(g)), mul(self.w, math.sin(g)))

    def point(self, f, s, r=None):
        """the point on the rib a fraction f of the way from a to b, s of the way from the pole to the cut, at radius r"""
        t = self.rib_end(f) * s
        u = add3(mul(self.u0, math.cos(t)), mul(self.dir(f), math.sin(t)))
        return add3(self.C, mul(u, self.R if r is None else r))

    def edge(self, which, n, inset=0.0):
        """n + 1 points along the edge rib through `a` (which "a") or `b`, pole first, `inset` m in under the outer surface"""
        f = 0.0 if which == "a" else 1.0
        return [self.point(f, i / n, self.R - inset) for i in range(n + 1)]

    def edge_in(self, which, n, back=2.0, inset=0.0):
        """the points of `edge` moved `back` metres in from the edge over the shell (a glass wall hung under the shell, its
        ribbed underside showing in the mouth), `inset` m in under the outer surface"""
        f0, df = (0.0, .1) if which == "a" else (1.0, -.1)
        out = []
        for i in range(n + 1):
            p0, p1 = self.point(f0, i / n), self.point(f0 + df, i / n)
            d = sub(p1, p0); L = norm(d)
            q = add3(p0, mul(d, min(1.0, back / L))) if L > 1e-9 else p0
            out.append(add3(self.C, mul(unit(sub(q, self.C)), self.R - inset)))
        return out

    def ridge(self, n, inset=0.0):
        return [self.point(i / n, 1.0, self.R - inset) for i in range(n + 1)]

    def holds(self, X, tol=1e-6):
        """is X (on the sphere, or near it) within the triangle (`tol`: radians of the fan, metres off the cut, of grace)"""
        u = unit(sub(X, self.C))
        d = sub(u, mul(self.u0, dot(u, self.u0)))
        if norm(d) < 1e-9: return True
        d = unit(d)
        g = math.atan2(dot(self.w, d), dot(self.dA, d))
        if self.phi < 0: g, ph = -g, -self.phi
        else: ph = self.phi
        if g < -tol or g > ph + tol: return False
        n, c0 = self.cut
        return dot(n, X) - c0 <= tol and dot(u, self.u0) > -.2

    def hit_down(self, X, tol=1e-6):
        """the height where a plumb line down from X meets the outer surface inside the triangle (the upper meeting), or None"""
        dx, dz = X[0] - self.C[0], X[2] - self.C[2]
        q = self.R * self.R - dx * dx - dz * dz
        if q < 0: return None
        for y in (self.C[1] + math.sqrt(q), self.C[1] - math.sqrt(q)):
            if y < X[1] + 1e-6 and self.holds((X[0], y, X[2]), tol): return y
        return None

    def height_at(self, x, z):
        """the top of the shell over (x, z): the outer surface, or None where it does not cover the point"""
        return self.hit_down((x, 1e6, z))


def drop(X, shells, floor=None, tol=1e-6):
    """the first surface a plumb line from X meets going down: the highest shell under it, else `floor`"""
    best = floor
    for s in shells:
        y = s.hit_down(X, tol)
        if y is not None and (best is None or y > best): best = y
    return best


def sheet(rows, t, normal=None):
    """a CLOSED SLAB from a grid of points (rows of equal length): its face the grid, its back t behind along each
    point's normal (the grid's own, or `normal` for every point); verts flat, faces flat (a `mesh` part), wound out"""
    R, Cn = len(rows), len(rows[0])
    def nrm(i, j):
        if normal: return unit(normal)
        a = sub(rows[min(i + 1, R - 1)][j], rows[max(i - 1, 0)][j]); b = sub(rows[i][min(j + 1, Cn - 1)], rows[i][max(j - 1, 0)])
        return unit(cross(a, b))
    front = [[rows[i][j] for j in range(Cn)] for i in range(R)]
    back = [[sub(rows[i][j], mul(nrm(i, j), t)) for j in range(Cn)] for i in range(R)]
    verts, faces = [], []
    def V(p):
        verts.extend(r4(v) for v in p); return len(verts) // 3 - 1
    F = [[V(p) for p in r] for r in front]; B = [[V(p) for p in r] for r in back]
    P = lambda k: verts[3 * k:3 * k + 3]
    mid = [sum(P(k)[c] for r in F + B for k in r) / (2 * R * Cn) for c in range(3)]
    def tri(a, b, c):
        n = cross(sub(P(b), P(a)), sub(P(c), P(a)))
        cen = [(P(a)[k] + P(b)[k] + P(c)[k]) / 3 for k in range(3)]
        faces.extend((a, b, c) if dot(n, sub(cen, mid)) >= 0 else (a, c, b))
    def tri_w(a, b, c, want):
        n = cross(sub(P(b), P(a)), sub(P(c), P(a)))
        faces.extend((a, b, c) if dot(n, want) >= 0 else (a, c, b))
    for i in range(R - 1):
        for j in range(Cn - 1):
            n = nrm(i, j)
            for (a, b, c) in ((F[i][j], F[i + 1][j], F[i + 1][j + 1]), (F[i][j], F[i + 1][j + 1], F[i][j + 1])): tri_w(a, b, c, n)
            for (a, b, c) in ((B[i][j], B[i + 1][j], B[i + 1][j + 1]), (B[i][j], B[i + 1][j + 1], B[i][j + 1])): tri_w(a, b, c, mul(n, -1))
    def rim(path_f, path_b, inward):
        for k in range(len(path_f) - 1):
            a, b, c, d = path_f[k], path_f[k + 1], path_b[k + 1], path_b[k]
            ctr = [(P(a)[q] + P(b)[q]) / 2 for q in range(3)]
            want = sub(ctr, inward(k))
            tri_w(a, b, c, want); tri_w(a, c, d, want)
    G = lambda i, j: front[i][j]
    rim(F[0], B[0], lambda k: G(1, k)); rim(F[-1], B[-1], lambda k: G(R - 2, k))
    rim([r[0] for r in F], [r[0] for r in B], lambda k: G(k, 1)); rim([r[-1] for r in F], [r[-1] for r in B], lambda k: G(k, Cn - 2))
    return verts, faces


def rake(profile, w0, w1, place):
    """a CLOSED SOLID from a section drawn as a stepped profile [(u, v), ...] -- its points from the bottom front corner up
    over every step to the top back corner, rising (v never falling as u goes on) -- with the bottom straight back to the
    first point; carried across from w0 to w1, `place(u, v, w)` the point's place: raked seating, a terrace of steps.
    The section is fanned from its bottom back corner (under a rising staircase every corner is seen from there).
    verts, faces flat (a `mesh` part)."""
    pts = list(profile) + [(profile[-1][0], profile[0][1])]
    n = len(pts)
    verts, faces = [], []
    def V(p):
        verts.extend(r4(c) for c in p); return len(verts) // 3 - 1
    A = [V(place(u, v, w0)) for u, v in pts]; B = [V(place(u, v, w1)) for u, v in pts]
    P = lambda k: verts[3 * k:3 * k + 3]
    cen = [sum(P(k)[c] for k in A + B) / (2 * n) for c in range(3)]
    def tri(a, b, c, want):
        nr = cross(sub(P(b), P(a)), sub(P(c), P(a)))
        faces.extend((a, b, c) if dot(nr, want) >= 0 else (a, c, b))
    sideA, sideB = sub(P(A[0]), P(B[0])), sub(P(B[0]), P(A[0]))
    for i in range(n - 2):
        tri(A[n - 1], A[i], A[i + 1], sideA); tri(B[n - 1], B[i], B[i + 1], sideB)
    ccw = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) > 0
    wm = (w0 + w1) / 2
    for i in range(n):
        j = (i + 1) % n
        du, dv = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
        nu, nv = (dv, -du) if ccw else (-dv, du)          # (the edge's outward normal in the section)
        mu, mv = (pts[i][0] + pts[j][0]) / 2, (pts[i][1] + pts[j][1]) / 2
        want = sub(place(mu + nu * .01, mv + nv * .01, wm), place(mu, mv, wm))
        tri(A[i], A[j], B[j], want); tri(A[i], B[j], B[i], want)
    return verts, faces
