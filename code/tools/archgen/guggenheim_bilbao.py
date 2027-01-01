# THE GUGGENHEIM MUSEUM BILBAO (Frank O. Gehry & Associates, 1991-97) on the Nervion, under the La Salve bridge.
#
# DRAWN (Gehry Partners' plans, elevations and sections, as published by ArchDaily and ArchEyes): the levels -- water garden EL +4, level 1 +7,
#   level 2 and the city plaza +15, level 3 +22, the classic galleries' roof +29.5, their lanterns +34.5, the atrium's top +57 -- the rooms.
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/guggenheim-bilbao.json): outline, ponds, footbridge, bridge,
#   tower, artworks' places. LiDAR 2017 (c) Gobierno Vasco / GeoEuskadi, CC BY 4.0: the heights of every rim and roof. PNOA orthophoto (c) IGN,
#   scne.es, CC BY 4.0: the petals' outlines. All read by hand into the guide curves below.
# PUBLISHED: 24,290 m2, some 10,560 of galleries; Gallery 104 130 x 30 m; the atrium 50 m; 33,000 titanium sheets .38 mm thick.
# ESTIMATED: the rooms' heights inside the petals, door widths, the glass walls' bars, the furnishing.
# SIMPLIFIED: the river lies at the promenade's level; storage, workshops, offices and the education wing are solid; the road under the plaza
#   is left out; the wide stair from the plaza's south edge to the ground is ours (the city stands at the plaza's level there).
# Frame: metres, +x east, +z south, y = EL - 4 (0 the promenade), the origin the OSM site's middle.
#     python3 code/tools/archgen/guggenheim_bilbao.py
import os, sys, math, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, write_json, index_add, tiles, FLAT, plant, ROOT
from geom import area2, wall_line_at, along, inside
from meshkit import Mesh
from osmplan import Site, ATTRIBUTION

NAME = "guggenheim-bilbao"
D = Doc(); A = D.add
PI, Q, sin, cos = math.pi, math.pi / 2, math.sin, math.cos
r3 = lambda v: round(float(v) + 0.0, 3)
pt3 = lambda P: [[r3(c) for c in p] for p in P]
Y1, Y2, Y3, YR = 3.0, 11.0, 18.0, 25.5                 # level 1, level 2 and the plaza, level 3, the classic galleries' roof
TI, INNER, STONE, GLASS, STEEL, FLOORS, WOOD, CAPS = [], [], [], [], [], [], [], []   # part names by finish


HUES = {}                                              # colour -> the parts painted with it


def tint(c, name): HUES.setdefault(c, []).append(name); return name


def into(lst, name): lst.append(name); return name


# ---------------------------------------------------------------- CURVES AND SURFACES
def spline(P, closed=False, k=8):
    """a smooth line through the points; a point given (x, z, 1) is a corner"""
    n = len(P); out = []
    for i in range(n if closed else n - 1):
        q = [P[(i + j) % n] if closed else P[min(max(i + j, 0), n - 1)] for j in (-1, 0, 1, 2)]
        if len(q[1]) > 2: q[0] = q[1]
        if len(q[2]) > 2: q[3] = q[2]
        a, b, c, d = (p[:2] for p in q)
        for s in range(k):
            t = s / k
            out.append([.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)])
    return out if closed else out + [list(P[-1][:2])]


def even(P, n, closed=False):
    """n points spaced evenly along a line (a closed one's first not repeated)"""
    P = P + [P[0]] if closed else P
    S = [0.0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n):
        s = S[-1] * i / (n if closed else n - 1)
        while j < len(P) - 2 and S[j + 1] < s: j += 1
        f = (s - S[j]) / ((S[j + 1] - S[j]) or 1)
        out.append([a + (b - a) * f for a, b in zip(P[j], P[j + 1])])
    return out


def smooth(P, step=2.4, closed=False):
    c = spline(P, closed); L = sum(math.dist(a, b) for a, b in zip(c, c[1:] + ([c[0]] if closed else [])))
    return even(c, max(4, round(L / step)), closed)


def inset(P, d):
    """a closed outline moved in by d"""
    P = [p[:2] for p in P]; n, s, out = len(P), 1 if area2(P) > 0 else -1, []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        m = []
        for p, q in ((a, b), (b, c)):
            L = math.dist(p, q) or 1; m.append((-(q[1] - p[1]) / L * s, (q[0] - p[0]) / L * s))
        k = max(.35, 1 + m[0][0] * m[1][0] + m[0][1] * m[1][1])
        out.append([b[0] + d * (m[0][0] + m[1][0]) / k, b[1] + d * (m[0][1] + m[1][1]) / k])
    return out


class Loft:
    """THE ONE CURVED SURFACE: ruled or lofted through guide curves, each (y, points): y a number, a list of heights spread evenly along the curve, or a
    function of (x, z). `rows` rings a span (1: ruled); `t` its thickness, laid inward (or down: `up`)."""
    def __init__(self, guides, step=1.5, rows=3, t=.3, closed=False, up=False, out=None):
        self.closed, self.t = closed, t
        C = [spline(P, closed) for _, P in guides]
        L = max(sum(math.dist(a, b) for a, b in zip(c, c[1:])) for c in C); self.n = n = max(6, round(L / step))
        K = []
        for (y, _), c in zip(guides, C):
            q = even(c, n, closed); m = n if closed else n - 1
            def hy(i, x, z):
                if callable(y): return y(x, z)
                if not isinstance(y, (list, tuple)): return y
                Y = list(y) + ([y[0]] if closed else []); f = i / m * (len(Y) - 1); j = min(int(f), len(Y) - 2); f -= j; a, b, c, d = (Y[(j + e) % (len(Y) - 1)] if closed else Y[min(max(j + e, 0), len(Y) - 1)] for e in (-1, 0, 1, 2)); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
            K.append([(x, hy(i, x, z), z) for i, (x, z) in enumerate(q)])
        self.G = []
        for g in range(len(K) - 1):
            for r in range(rows + (g == len(K) - 2)):
                f = r / rows; ring = []
                for i in range(n):
                    a, b, c, d = K[max(g - 1, 0)][i], K[g][i], K[g + 1][i], K[min(g + 2, len(K) - 1)][i]
                    ring.append(tuple(.5 * (2 * b[e] + (c[e] - a[e]) * f + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * f * f + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * f ** 3) for e in range(3)))
                self.G.append(ring)
        self.s = 1 if area2([p for p in even(C[0], n, closed)]) > 0 else -1; self.up = up
        if out: self.s = 1; m = self.off(1); self.s = 1 if sum((q[0] - p[0]) * out[0] + (q[2] - p[2]) * out[1] for g, h in zip(self.G, m) for p, q in zip(g, h)) > 0 else -1

    def off(self, d):
        """its grid moved by d along its normals (out of it, or up)"""
        G, R, n = self.G, len(self.G), self.n; out = []
        for r in range(R):
            row = []
            for i in range(n):
                i0, i1 = ((i - 1) % n, (i + 1) % n) if self.closed else (max(i - 1, 0), min(i + 1, n - 1))
                a = [p - q for p, q in zip(G[r][i1], G[r][i0])]; b = [p - q for p, q in zip(G[min(r + 1, R - 1)][i], G[max(r - 1, 0)][i])]
                m = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; L = math.hypot(*m) or 1
                w = (1 if m[1] > 0 else -1) if self.up else (1 if (m[0] * a[2] - m[2] * a[0]) * self.s > 0 else -1)
                row.append(tuple(p + d * w * q / L for p, q in zip(G[r][i], m)))
            out.append(row)
        return out

    def clear(self, ring_at, d=.6):
        """what would stand inside a closed line (ring_at(y)) is pressed out against it"""
        for r, row in enumerate(self.G):
            for i, (x, y, z) in enumerate(row):
                P = ring_at(y)
                if not inside(x, z, P): continue
                q = min((tuple(a + (b - a) * f for a, b in zip(u, v)) for u, v in zip(P, P[1:] + P[:1]) for f in (0, .25, .5, .75)), key=lambda q: math.dist(q, (x, z)))
                k = 1 + d / max(math.dist(q, (x, z)), .3); self.G[r][i] = (x + (q[0] - x) * k, y, z + (q[1] - z) * k)

    def shell(self, d=0, t=None, cut=None):
        """its double skin's points and faces, and how many of them (first) are its outer face"""
        t = t or self.t; O, I = self.off(d) if d else self.G, self.off(d - t); R, n = len(O), self.n
        V = [p for G in (O, I) for r in G for p in r]; N = R * n; F = []
        o = lambda r, i: r * n + i % n
        q = lambda a, b, c, e: F.extend(((a, b, c), (a, c, e)))
        m = n if self.closed else n - 1
        for r in range(R - 1):
            for i in range(m): q(o(r, i), o(r, i + 1), o(r + 1, i + 1), o(r + 1, i))
        for r in range(R - 1):
            for i in range(m): q(N + o(r, i), N + o(r + 1, i), N + o(r + 1, i + 1), N + o(r, i + 1))
        for i in range(m): q(o(0, i + 1), o(0, i), N + o(0, i), N + o(0, i + 1)); q(o(R - 1, i), o(R - 1, i + 1), N + o(R - 1, i + 1), N + o(R - 1, i))
        if not self.closed:
            for r in range(R - 1): q(o(r, 0), o(r + 1, 0), N + o(r + 1, 0), N + o(r, 0)); q(o(r + 1, n - 1), o(r, n - 1), N + o(r, n - 1), N + o(r + 1, n - 1))
        F = outward(V, F)
        out = 2 * m * (R - 1); keep = lambda f: not cut or not all(cut[k] < sum(V[i][k // 2] for i in f) / 3 < cut[k + 1] for k in (0, 2, 4))   # (x0, x1, y0, y1, z0, z1): left open for a door
        front = [f for f in F[:out] if keep(f)]; return V, front + [f for f in F[out:] if keep(f)], len(front)

    def part(self, d=0, t=None, cut=None, **kw):
        V, F, _ = self.shell(d, t, cut); return mesh(V, F, **kw)

    def ring(self, y, d=0):
        """its outline (x, z) at the height y, moved out by d"""
        G = self.off(d) if d else self.G; out = []
        for i in range(self.n):
            col = [r[i] for r in G]; k = next((j for j in range(len(col) - 1) if col[j + 1][1] >= y), len(col) - 2); a, b = col[k], col[k + 1]
            f = min(1, max(0, (y - a[1]) / ((b[1] - a[1]) or 1))); out.append([a[0] + (b[0] - a[0]) * f, a[2] + (b[2] - a[2]) * f])
        return out


def outward(V, F):
    """a closed skin's faces, all wound outward"""
    vol = sum(V[a][0] * (V[b][1] * V[c][2] - V[b][2] * V[c][1]) - V[a][1] * (V[b][0] * V[c][2] - V[b][2] * V[c][0]) + V[a][2] * (V[b][0] * V[c][1] - V[b][1] * V[c][0]) for a, b, c in F)
    return F if vol > 0 else [f[::-1] for f in F]


def mesh(V, F, **kw):
    P = [tuple(r3(c) for c in v) for v in V]; F = [f for f in F if len({P[i] for i in f}) == 3]
    ix = {i: k for k, i in enumerate(sorted({i for f in F for i in f}))}
    return {"type": "mesh", "verts": [c for i in ix for c in P[i]], "faces": [ix[i] for f in F for i in f], **kw}


TONES = [[] for _ in range(12)]                         # the titanium's parts by how much light they throw back


def sheen(V, f, j):
    """TITANIUM IS A MIRROR OF SKY AND GROUND and the engine's materials have no gloss: so each facet takes one of twelve tones by the way it looks --
    leaning back it holds the sky, leaning out the dark river, and round a curve the bright and the dark run in bands -- sheet by sheet a little off"""
    a, b, c = (V[i] for i in f); u, v = [q - p for p, q in zip(a, b)], [q - p for p, q in zip(a, c)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; L = math.hypot(*n) or 1; x, y, z = (q / L for q in n); t = math.atan2(x, z)
    e = .56 + .8 * y + .17 * cos(2 * t + .9) + .15 * cos(5 * t + 5 * y + 1.3) + .06 * (((j * 2654435761) % 1000) / 1000 - .5)
    return min(11, max(0, int(e * 12)))


def titanium(name, Lf, about=None, cut=None, **kw):
    """a surface's titanium: its outer facets in their tones, its back and rims one part"""
    V, F, m = Lf.shell(cut=cut); k = into(TONES[5], A(name, mesh(V, F[m:], **kw), about)); by = {}
    for j, f in enumerate(F[:m]): by.setdefault(sheen(V, F[j - j % 2], j // 2), []).append(f)
    for q, fs in sorted(by.items()): into(TONES[q], A(f"{name} sheen {q}", mesh(V, fs, **{"cantilever": True, **kw})))
    return k

# ---------------------------------------------------------------- PARTS
cw = lambda P: pt3([q[:2] for q in (P if area2([q[:2] for q in P]) < 0 else P[::-1])])
prism = lambda P, y0, y1, **kw: {"type": "prism", "plan": {"points": cw(P)}, "height": r3(y1 - y0), "at": [[0, r3(y0), 0, 0]], **kw}
box = lambda w, l, h, at, **kw: {"type": "box", "width": r3(w), "length": r3(l), "height": r3(h), "at": pt3(at), **kw}
item = lambda name, path, pts, about=None: A(name, {"type": "item", "item": "items/" + path, "at": pt3(pts)}, about)


def holed(P, H):
    """an outline with a hole in it, as one line: in through a slit at their nearest points"""
    P, H = [list(p) for p in (P if area2(P) > 0 else P[::-1])], [list(p) for p in (H if area2(H) < 0 else H[::-1])]
    i, j = min(((i, j) for i in range(len(P)) for j in range(len(H))), key=lambda ij: math.dist(P[ij[0]], H[ij[1]]))
    a, b = P[i], H[j]; L = math.dist(a, b); e = [(b[1] - a[1]) / L * .005, -(b[0] - a[0]) / L * .005]
    mv = lambda p: [p[0] + e[0], p[1] + e[1]]
    return P[:i] + [a, b] + H[j + 1:] + H[:j] + [mv(b), mv(a)] + P[i + 1:]


DOORS = []                                             # (x, z, the wall's direction, floor, width, height): cut in every wall it passes through


def door(p, d, y, w=2.0, h=3.0, name=None, reach=1.4): DOORS.append({"p": p, "d": math.atan2(-(d[1]), d[0]), "y": y, "w": w, "h": h, "reach": reach, "at": None})


def cuts(a, b, y0, y1, t):
    """the openings of the wall a -> b that the doors ask for"""
    out, L = [], math.dist(a, b); yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0])
    for q in DOORS:
        s = along(a, b, q["p"]); off = abs((q["p"][0] - a[0]) * (b[1] - a[1]) - (q["p"][1] - a[1]) * (b[0] - a[0])) / L
        if abs(sin(yaw - q["d"])) < .3 and off < q["reach"] and abs(s) < L / 2 - q["w"] / 2 - .05 and y0 - .1 <= q["y"] < y1 - 1:
            out.append({"at": r3(s), "width": q["w"], "sill": r3(q["y"] - y0), "springing": r3(q["y"] - y0 + q["h"]), "head": FLAT, "glass": False}); q["at"] = (q["p"], yaw)
    return out


def wall(name, a, b, y0, y1, t=.4, lst=INNER, about=None, more=()):
    """a straight wall a -> b, t thick, centred on its line, the doors cut in it"""
    L, at = wall_line_at(a, b, t, y0)
    return into(lst, A(name, {"type": "wall", "width": r3(L), "height": r3(y1 - y0), "thickness": t, "tiers": [{"h": r3(y1 - y0), "openings": [*cuts(a, b, y0, y1, t), *more]}], "at": [[r3(v) for v in at[:3]] + [round(at[3], 5)]]}, about))


def room(name, P, y0, y1, t=.4, lst=INNER, about=None, air=0):
    """walls round an outline, t thick inside it, the doors cut in them; the air within"""
    P = cw(P); F = {}
    for i, a in enumerate(P):
        b = P[(i + 1) % len(P)]; o = cuts(a, b, y0, y1, t)
        if o: F[str(i)] = o
    A(name, {"type": "enclosure", "plan": {"points": P}, "thickness": t, "height": r3(y1 - y0), "openings": [], "faces": F, "at": [[0, r3(y0), 0, 0]]}, about); lst.append(name)
    if air is not None: A(name + " air", {"type": "interior", "plan": {"points": cw(inset(P, t / 2))}, "height": r3(y1 - y0 + air), "at": [[0, r3(y0), 0, 0]]})
    return P


def steps(L, R, n, y0, y1, under=None, **kw):
    """n risers up from y0 to y1, their nosings laid across from the line L to the line R (foot first); solid, or `under` thick"""
    l, r = even(L, n + 1), even(R, n + 1); M = Mesh(); V, F = [], []
    prof = lambda P: [(p, y) for i in range(n) for p, y in ((P[i], y0 + (y1 - y0) * i / n), (P[i], y0 + (y1 - y0) * (i + 1) / n))] + [(P[n], y1)]
    a, b = prof(l), prof(r); foot = lambda P: [(p, 0.0 if under is None else y0 + (y1 - y0) * i / n - under) for i, p in enumerate(P)]
    for P in (a, b): V += [(p[0], y, p[1]) for p, y in P]
    m = len(a); fa, fb = foot(l), foot(r); k = 2 * m
    for P in (fa, fb): V += [(p[0], y, p[1]) for p, y in P]
    q = lambda *v: F.extend(((v[0], v[1], v[2]), (v[0], v[2], v[3])))
    for i in range(m - 1): q(i, i + 1, m + i + 1, m + i)
    for i in range(n):
        A0, A1, B0, B1 = k + i, k + i + 1, k + n + 1 + i, k + n + 2 + i; q(A1, A0, B0, B1)
        for top, f0, f1, s in ((2 * i, A0, A1, 1), (m + 2 * i, B0, B1, -1)):
            for t in ((f0, f1, top + 2), (f0, top + 2, top + 1), (f0, top + 1, top)): F.append(t[::s])
    q(m - 1, k + n, k + 2 * n + 1, 2 * m - 1); q(k, 0, m, k + n + 1)
    return mesh(V, outward(V, F), walked=True, **kw)


def rail(name, paths, y=0, about=None):
    """glass balustrades under a steel handrail along lines (x, z) at the floor y, or (x, y, z)"""
    P = [[p if len(p) == 3 else (p[0], y, p[1]) for p in q] for q in paths]
    into(GLASS, A(name, {"type": "sweep", "paths": [pt3(q) for q in P], "profile": [[-.012, .04], [.012, .04], [.012, 1.0], [-.012, 1.0]], "sharp": True, "step": 999}, about))
    into(STEEL, A(name + " bars", {"type": "bars", "w": .05, "h": .05, "paths": [pt3([(x, v + 1.02, z) for x, v, z in q]) for q in P]}))


def curtain(name, foot, head, y0, y1, bay=1.6, rows=3.2, about=None, posts=.09):
    """a leaning glass wall between two lines of as many corners: panes in steel bars"""
    V, F, B = [], [], []
    lerp = lambda a, b, f: tuple(p + (q - p) * f for p, q in zip(a, b))
    up = lambda p, y: (p[0], y, p[1])
    m = max(1, round((y1 - y0) / rows)); cols = []
    for (a, b), (c, d) in zip(zip(foot, foot[1:]), zip(head, head[1:])):
        n = max(1, round(math.dist(a, b) / bay)); cols += [(up(lerp(a, b, i / n), y0), up(lerp(c, d, i / n), y1)) for i in range(n)]
    cols.append((up(foot[-1], y0), up(head[-1], y1)))
    G = [[lerp(a, b, j / m) for j in range(m + 1)] for a, b in cols]
    for a, b in zip(G, G[1:]):
        for j in range(m):
            o = len(V); V += [a[j], b[j], b[j + 1], a[j + 1]]; F += [(o, o + 1, o + 2), (o, o + 2, o + 3), (o, o + 2, o + 1), (o, o + 3, o + 2)]
    GLASS.append(A(name, mesh(V, F, kind="glass"), about))
    B = [[c[0], c[-1]] for c in G] + [[c[j] for c in G] for j in range(m + 1)]
    into(STEEL, A(name + " bars", {"type": "bars", "w": posts, "h": posts, "paths": [pt3(p) for p in B]}))


def lift(name, x, z, yaw, ys, about):
    """a glass lift tower with its car; its door looks along +x turned by yaw"""
    HX, HZ, W, H = .85, 1.0, .12, ys[-1] + 3.6
    at = lambda u, v, y: (x + u * cos(yaw) + v * sin(yaw), y, z - u * sin(yaw) + v * cos(yaw), yaw)
    into(GLASS, A(f"{name} glass", box(W, 2 * HX + 2 * W, H - ys[0], [at(-HZ - W / 2, 0, ys[0])]), about))
    into(GLASS, A(f"{name} glass sides", box(2 * HZ, W, H - ys[0], [at(0, s * (HX + W / 2), ys[0]) for s in (-1, 1)])))
    J = HX + W - .5
    into(STEEL, A(f"{name} jambs", box(W, J, H - ys[0], [at(HZ + W / 2, s * (.5 + J / 2), ys[0]) for s in (-1, 1)])))
    for j, (y, up) in enumerate(zip(ys, ys[1:] + [H])): into(STEEL, A(f"{name} front {j + 1}", box(W, 1.0, up - y - 2.3, [at(HZ + W / 2, 0, y + 2.3)])))
    c4 = [at(u, v, 0) for u, v in ((-HZ - W, -HX - W), (-HZ - W, HX + W), (HZ + W, HX + W), (HZ + W, -HX - W))]
    into(STEEL, A(f"{name} frame", {"type": "bars", "w": .1, "h": .1, "paths": [pt3([(q[0], ys[0], q[2]), (q[0], H + .1, q[2])]) for q in c4] + [pt3([(q[0], y, q[2]) for q in (c4[2], c4[1], c4[0], c4[3])]) for y in [ys[0] + 2.2 * k for k in range(1, int((H - ys[0]) / 2.2) + 1)]]}, "its steel cage"))
    into(STEEL, A(f"{name} cap", box(2 * HZ + 2 * W, 2 * HX + 2 * W, .2, [at(0, 0, H)])))
    A(name, {"type": "marker", "role": "elevator", "at": [[r3(x), ys[0], r3(z), round(yaw, 5)]], "data": {"ys": ys, "door": HZ + W, "wall": W, "shaft": [-HZ, HZ, -HX, HX], "speed": 2.5}}, about)


S = Site(NAME, origin=(43.2685533, -2.9339515))
way = lambda i: next([list(p) for p in f.outer] for f in S.features if f.id == i)

# ---------------------------------------------------------------- THE TWO TURNED FRAMES
WL, WC, WE = 71.1, 19.6, 23.8                           # the classic wing: length, main rooms' width, with the corridor
w_ = lambda s, c: [-9.8 - .1253 * s + .9921 * c, -17.2 + .9921 * s + .1253 * c]
BL, BC = 46.7, 19.6
b_ = lambda u, v: [-73 + .9744 * u + .2249 * v, -24.3 - .2249 * u + .9744 * v]
quad = lambda f, a, b, c, d: [f(a, b), f(c, b), f(c, d), f(a, d)]
WU, BU = (-.1253, .9921), (.9744, -.2249); WV, BV = (.9921, .1253), (.2249, .9744)   # their long and cross directions

# ---------------------------------------------------------------- THE GUIDE CURVES
P24 = [(14.6, -19.4), (20, -17.5), (26, -13), (31, -8), (34.5, -3), (36, 1), (35.5, 6), (33.5, 8.4), (28, 9), (22, 9), (15, 8), (11.1, 7.4)]
T24 = [(14.8, -20.2), (20.6, -18.6), (27, -14), (32, -8.8), (35.6, -3.4), (37.2, 1), (36.7, 6.6), (34.2, 9.4), (28, 10), (22, 10), (15, 8.4), (11.1, 7.4)]
P25 = [(-12.6, 1.9), (-17, -1.5), (-21.3, -3.8, 1), (-24.5, 3), (-27, 8), (-30, 14), (-34, 20), (-37.3, 26), (-38.5, 31), (-38.2, 37), (-36, 43.2, 1), (-30, 43), (-24, 41), (-16.6, 37)]
T25 = [(-12.6, 1.9), (-17, -2), (-21.6, -5, 1), (-25.3, 2.4), (-28.2, 7.4), (-31.4, 13), (-35.4, 19.2), (-38.6, 25.4), (-39.6, 31), (-39.2, 38), (-36.6, 44.6, 1), (-30, 44.4), (-24, 42), (-16.6, 37)]
HAT = [(-30, 30), (-28, 22), (-27, 17), (-24, 15.5), (-21.5, 18), (-19, 13), (-17, 16), (-15.5, 22), (-15.5, 28), (-19, 27.5), (-22, 31)]
P18 = [(-53.5, -28.9), (-55, -35), (-57.2, -43), (-57.7, -50), (-56.6, -55.4), (-50, -57.3), (-44, -57.2), (-38, -55.5), (-33, -52), (-29, -48), (-26.4, -45)]
T18 = [(-54, -28.9), (-56.5, -36), (-59.6, -45), (-61, -53), (-59, -59.6), (-52, -61.4), (-46, -61), (-38, -58.5), (-32.5, -54), (-28.6, -49.5), (-26.2, -45.4)]
OVER = [(-47, -46), (-40, -51), (-34, -51), (-29, -47), (-26.6, -43), (-26.6, -37), (-32, -33), (-38, -34), (-44, -39)]
M7 = [(-29, -34), (-24, -36), (-19, -33), (-17, -27), (-18, -18.5), (-22, -15), (-27, -16.5), (-30, -20), (-29, -27)]
SEP = [(-3, -23), (3, -29), (9, -21), (12.6, -17), (8, -15.6), (1, -16.6)]
YEL = [(-15, -25), (-13, -18.3), (-6, -17.4), (1, -16.6), (2, -18), (-3, -23)]
FIN0 = [(-28, -57.5), (-25, -62.3), (-19, -64.5), (-13, -64.4), (-10.9, -58.5), (-10.9, -52.4, 1), (-17, -51.7), (-22.6, -51.4, 1)]
FIN1 = [(-25.6, -56), (-21.5, -59.5), (-16.5, -60.8), (-11.6, -59.8), (-10.2, -55), (-10.9, -52.2, 1), (-17, -51.6), (-22.6, -51.2, 1)]
FIN2 = [(-27, -54), (-22, -57.5), (-16.5, -58.8), (-11.8, -58), (-11.5, -54), (-13, -48.8, 1), (-18, -45), (-24, -46.8, 1)]
DRUM = [(-24, -34), (-17, -45.5), (-8, -48), (3.4, -47), (10, -43), (12.6, -36), (10, -28), (2, -22), (-8, -19.6), (-18, -20.5), (-24.5, -27)]
COL0 = [(-16.5, -46.5), (-12, -51), (-4, -52.5), (4, -51.5), (11, -47.5)]
CROWN = [(-19, -36), (-12.5, -41), (-10.5, -46.5), (-3, -51), (5, -49.4), (10.2, -45.5), (10.8, -37), (4.4, -29), (-3, -25.4), (-10, -25.6), (-17, -29)]
P304 = [(13.9, -42.6), (20, -43.2), (26.5, -43.6), (29.8, -40), (31, -35), (30.6, -30), (28.6, -26), (22, -26), (14.4, -27.6)]
T304 = [(13.9, -43.4), (20, -45), (27.6, -45.4), (31.6, -41), (33.2, -35), (33.4, -28), (32.5, -22.4), (24, -23.6), (14.4, -27.4)]
G104N = [(21, -48.5), (35, -46.5), (50, -43), (65, -38.5), (80, -33), (95, -28.5), (110, -23.5), (125, -19), (135, -15.5), (141, -11.5), (145, -5), (146.5, 0), (144.5, 8, 1)]
G104S = [(130, 4), (115, .5), (100, -3), (85, -6.5), (66, -10.5), (58, -13.5), (48, -15), (40, -17), (30, -20.5), (21, -24.6), (15, -27.9, 1)]
SN0 = [(29.5, -47.75), (35, -46.85), (50, -43.35), (65, -38.85), (73, -35.8), (80, -32.4), (88, -27.9)]   # flush with the wall under it, then drawing back
SN1 = [(29.5, -46.8), (35, -46.2), (48, -43.6), (60, -39.4), (70, -33.6), (80, -25.6), (90, -15.6)]
SS0 = [(30, -24.6), (36, -26.8), (43, -28), (50, -26.6), (56, -22.6), (61, -17), (66.5, -12.2), (73, -10.4), (79, -9.6)]
SS1 = [(30.5, -25.4), (36, -28), (43, -29.5), (50, -28.3), (56, -24.3), (60.4, -18.6), (64.5, -12), (69.6, -6.8), (75.5, -3)]

# ---------------------------------------------------------------- THE GROUND AND THE WATER
X0, X1, Z0, Z1 = -135, 212, -135, 142                  # the site: a clean rectangle
RIVER = [(X0, -101), (-71, -97), (-45, -92.6), (-5.5, -96.6), (33, -89.2), (58, -78), (84, -63), (116, -51), (156, -38), (171.7, -28.2), (190.9, -15.3), (X1, -1)]
A("quay", prism([*RIVER, (X1, Z1), (X0, Z1)], 0, .06), "the riverside promenade and the ground about the museum")
A("river", prism([(X0, Z0), (X1, Z0), *RIVER[::-1]], 0, .03), "the Nervion, laid at the promenade's level")
A("river wall", {"type": "sweep", "path": pt3([(x, z + .3) for x, z in RIVER]), "profile": [[-.12, 0], [.12, 0], [.12, .55], [-.12, .55]], "sharp": True, "step": 999}, "the quay's kerb")
PONDS = [way(171881385), way(118499484)]
for nm, P, about in zip(("water garden", "water garden east"), PONDS, ("the pool the museum stands in, its water almost level with the river's", "the pool south of the boat gallery")):
    A(nm, prism(P, 0, .2), about)
    A(nm + " kerb", {"type": "sweep", "path": pt3(P), "closed": True, "profile": [[-.15, 0], [.2, 0], [.2, .32], [-.15, .32]], "sharp": True, "step": 999})
FB = smooth(way(171880893), 4)
A("footbridge", {"type": "sweep", "path": pt3(FB), "profile": [[-1.9, .1], [1.9, .1], [1.9, .45], [-1.9, .45]], "sharp": True, "step": 999, "walked": True}, "the curved footbridge between the water garden and the river")
rail("footbridge rail", [[(p[0] + s * 1.8 * n[0], .45, p[1] + s * 1.8 * n[1]) for p, n in zip(FB[1:-1], [((c[1] - a[1]) / math.dist(a, c), -(c[0] - a[0]) / math.dist(a, c)) for a, c in zip(FB, FB[2:])])] for s in (-1, 1)])
for k, P in enumerate(([(112, 62), (208, 64), (208, 138), (82, 138), (82, 118), (92, 96)], [(30, 92), (52, 88), (52, 104), (46, 122), (40, 138), (-20, 138), (-18, 124)], [(-131, 66), (-98, 66), (-98, 138), (-131, 138)], [(128, 40), (168, 40), (196, 18), (208, 22), (208, 52), (128, 52)])): A(f"lawn {k + 2}", prism(P, 0, .14), "grass and trees where the city's blocks stand" if not k else None)
A("lawn", prism([(-128, -60), (-90, -60), (-88, -30), (-90, 50), (-104, 50), (-114, 10), (-118, -18), (-113, -40)], 0, .14), "the grass by the west stair")

# ---------------------------------------------------------------- LEVEL 1: THE PLINTH, WHAT IS SOLID, THE ROOMS
TERR = [(-9, -57.5), (-7.4, -66), (17.5, -63.5), (16.6, -47.2)]
R104 = smooth(G104N, 2.6) + smooth(G104S, 2.6) + [[15, -42.6], [17.2, -47]]
FORE = [(-42, 10.6), (-28.6, 9.2)]
P105 = [b_(18.9, -.3), (-55, -36), (-56, -43), (-56.3, -50), (-54.7, -54), (-50, -56.3), (-44, -56.2), (-38.6, -54.6), (-36.6, -53.6), b_(37.45, -.3)]
AUD = [b_(6, 19.9), b_(27, 19.9), (-42.3, 10.9), b_(8, 41.5)]
LOB = [(-38, 3.5), (-25.4, 3.5)]
FL1 = [*P105[1:9], (-29.5, -52.8), (-28, -57.5), *FIN0[1:5], *TERR, *R104[:-2], (13.8, -14.2), w_(0, 0), w_(18.6, 0), (-21.5, -3.8), LOB[1], FORE[1], FORE[0], LOB[0], b_(35, 19.6), b_(14, 19.6), b_(14, 0), b_(17.2, 0)]
A("level 1 floor", prism(FL1, 0, Y1), "level 1: one floor from the entrance through the atrium to the boat gallery's far end, on its stone plinth"); FLOORS.append("level 1 floor")
STONE.append(A("classic base", prism(quad(w_, 0, 0, WL, WE), 0, Y2), "under the classic galleries: stores and workshops, solid here"))
STONE.append(A("east base", prism([*smooth(P24, 2), w_(22, WE + .02), w_(0, WE + .02)], 0, Y2), "the stone block the east petal stands on"))
B25 = [*smooth(P25, 2), w_(54.2, -.02), w_(18.7, -.02)]
STONE.append(A("south-west base", prism(B25, 0, Y2)))
STONE.append(A("west base", prism(quad(b_, 0, .02, 14, BC), 0, Y2 - .5)))
STONE.append(A("lobby mass", prism([AUD[1], b_(35, 19.7), LOB[0], FORE[0], AUD[2]], 0, Y2), "between the lobby and the auditorium: solid"))
STONE.append(A("north-west block", prism([(-75, -38), (-61, -41), (-58.4, -29), (-72.6, -25.4)], 0, 17), "the low stone block at the west stair's foot"))

door((-36.8, -42), (0, 1), Y1, 3.2, 3.6); door(b_(35, 5), BV, Y1, 2.4, 3.0); door(b_(35, 16.3), BV, Y1, 2.4, 3.0); door(b_(24, 13.15), BU, Y1, 1.6, 2.6); door(b_(20, 19.75), BU, Y1, 2.4, 3.0)
door((-14, -51.95), (1, -.1), Y1, 2.4, 3.2); door((14.75, -35.5), (0, 1), Y1, 6.4, 6.0); door((-31.5, 3.5), (1, 0), Y1, 3.0, 2.8); door((8, -51.25), (8, 2.5), Y1, 2.0, 2.6)
door((-27, -40), (-1, 10.2), Y2, 2.6, 3.4); door(b_(BL, 9.8), BV, Y2, 2.6, 3.4); door(b_(27.5, 5), BV, Y2, 2.0, 3.0)
door((14.2, -16.7), (-.8, 5.2), Y2, 2.2, 3.4); door((-27, -40), (-1, 10.2), Y3, 2.6, 3.4); door(b_(BL, 9.8), BV, Y3, 2.6, 3.4); door(b_(27.5, 5), BV, Y3, 2.0, 3.0)
door((14.4, -35.5), (0, 1), Y3, 3.4, 4.0)
PART = [19.1, 38.5, 57.8]
for y in (Y2, Y3):
    door(w_(0, 6), WV, y, 2.6, 3.4); door(w_(0, 21.6), WV, y, 1.8, 3.0)
    for s in PART: door(w_(s, 9.8), WV, y, 2.4, 3.2)
    for s in (12, 31, 50): door(w_(s, WC), WU, y, 2.0, 3.0)
    door(w_(57.8, 21.7), WV, y, 1.8, 3.0)
door(w_(29, -.3), WU, Y2, 2.4, 3.4); door(b_(5.4, 19.65), BU, Y2, 2.0, 2.8); door((-58.6, 6), (0, 1), Y2, 2.0, 2.8)

room("gallery 105", P105, Y1, Y2 - .5, about="gallery 105, the west room on level 1, limestone outside", lst=STONE)
for nm, a, b, about in (("shop north wall", b_(14, 0), b_(38, 0), None), ("shop west wall", b_(14.2, 0), b_(14.2, BC), None), ("shop east wall", b_(35, 0), b_(35, BC), "the shop's and the cloakroom's doors to the foyer"),
                        ("shop back wall", b_(14, 13.15), b_(35, 13.15), "the shop before it, the cloakroom and the way to the auditorium behind"), ("cloak south wall", b_(14, BC), b_(35, BC), None), ("lobby west wall", b_(35, BC), LOB[0], None)):
    wall(nm, a, b, Y1, Y2 - .5, about=about)
A("foyer piers", {"type": "column", "radius": .45, "height": 7.5, "sides": 16, "at": pt3([(*b_(40, v), Y1) for v in (2, 17)] and [[b_(40, v)[0], Y1, b_(40, v)[1], 0] for v in (3, 16)])}); INNER.append("foyer piers")
room("north room", FIN0, Y1, Y2 - .5, t=.35, about="the room at the foot of the north tower"); CAPS.append(A("north room ceiling", prism(inset(FIN0, .3), Y2 - .5, Y2 - .2, flatRoof=True)))
curtain("west foyer glass", [(-36.5, -54.1), (-29.5, -52.6), (-22.7, -51.2)], [(-36.5, -54.1), (-29.5, -52.6), (-22.7, -51.2)], Y1, Y2 - .55, about="the foyer's glass wall to the water garden")
CAPS.append(A("foyer glass roof", prism([(-37, -55.6), (-33, -51.8), (-29, -47.8), (-26.3, -44.8), (-22.4, -51), (-29.5, -53)], Y2 - .58, Y2 - .04, flatRoof=True)))
# the entrance: glass 7.5 m high at the foot of the great stair, a steel frame with the doors
def lights(a, b, y0, y1, bay=2.2, skip=None):
    L = math.dist(a, b); n = max(1, round(L / bay)); w = L / n
    return [{"at": r3(-L / 2 + (i + .5) * w), "width": r3(w - .12), "sill": .08, "springing": r3(y1 - y0 - .1), "head": FLAT, "glass": True} for i in range(n) if not (skip and abs(-L / 2 + (i + .5) * w - skip[0]) < skip[1] / 2 + w / 2 - .1)]


wall("entrance front", *LOB, Y1, Y1 + 3.2, .16, STEEL, "the entrance: glass doors at the foot of the stair", more=lights(*LOB, Y1, Y1 + 3.2, skip=(along(*LOB, (-31.5, 3.5)), 3.0)))
curtain("entrance glass", LOB, LOB, Y1 + 3.2, Y2 - .5)
CAPS.append(A("lobby roof", prism([(-38.2, 4.2), (-25.2, 4.2), (-21.4, -3.6), (-24, -11), b_(BL, BC), b_(35.2, BC)], Y2 - .5, Y2, flatRoof=True), "the roof over the ticket hall"))
# the north glass over the terrace: a steel and glass band with the terrace door, the leaning panes above it
NF = [(-10.7, -52.2), (-2, -58.3), (1.5, -47.7), (4, -52.5), (12, -50), (9.4, -45.9), (14.6, -46.4), (14.6, -42.4)]
NH = [(-10.7, -51), (-1, -53.6), (2.4, -48.8), (4.6, -50.6), (12.2, -48.4), (9.4, -45.2), (14.4, -45.6), (14.4, -42.4)]
for i, (a, b) in enumerate(zip(NF, NF[1:])):
    wall(f"terrace front {i + 1}", a, b, Y1, Y1 + 3.2, .16, STEEL, "the river front's lowest band, with the door to the terrace" if not i else None, more=lights(a, b, Y1, Y1 + 3.2, 1.9, (along(a, b, (8, -51.25)), 2.0) if i == 3 else None))
curtain("north glass", NF, NH, Y1 + 3.2, 25.2, about="the atrium's glass wall to the river, folded and leaning in")
EF, EH = [(14.7, -27.8), (17.4, -22), (15.1, -19.8)], [(14.5, -27.6), (16.4, -22.4), (15, -20.2)]
curtain("east glass", EF, EH, Y1, 25.2, about="the glass between the boat gallery and the east petal")
SG = [b_(BL, BC), (-24, -11), (-21.5, -4.1)]
curtain("south glass", SG, SG, Y2, 25.2, about="the glass over the ticket hall, to the city")
# the atrium's plaster walls
AW = [("atrium west wall", (-26.5, -45.1), b_(BL, 0)), ("atrium north-west wall", (-22.7, -51.2), (-26.5, -45.1)), ("atrium south wall", SG[-1], w_(18.8, 0)), ("atrium south-east wall", (14.8, -19.8), w_(0, WE))]
for nm, a, b in AW:
    for k, (u, v) in enumerate(((Y2, Y3), (Y3, 25.2))): wall(f"{nm} {k + 1}", a, b, u, v)
wall("atrium north wall 1", (-22.7, -51.2), (-10.7, -52.2), Y1, Y3, about="the north tower's flank in the atrium"); wall("atrium north wall 2", (-22.7, -51.2), (-10.7, -52.2), Y3, 25.2)
wall("atrium east wall 1", (14.6, -42.4), (14.6, -27.8), Y1, Y3, about="the great opening into the boat gallery; over it, petal 304's"); wall("atrium east wall 2", (14.6, -42.4), (14.6, -27.8), Y3, 25.2)
wall("atrium east glass foot", (14.8, -19.8), w_(0, WE), Y1, Y2)

# ---------------------------------------------------------------- LEVELS 2 AND 3
cor = lambda x, z: (x, z, 1)
VOID = spline([cor(-17.4, -47), cor(-14, -47), cor(-11, -46), (-4, -45.4), (1, -44), (6, -40.4), (9.6, -36), (10.4, -31), (9.4, -26.5), cor(7.6, -21), cor(5, -21), cor(5, -21.4), cor(2.6, -21.4), cor(2.6, -21), cor(-3.4, -21), cor(-3.4, -21.9),
               cor(-6.6, -21.9), cor(-6.6, -21), cor(-12.5, -21), (-15.4, -23.5), (-17.4, -27), cor(-18.6, -30.2), cor(-18.6, -32.8), (-20.4, -36), (-21.2, -39.6), (-20.2, -43.4), cor(-17.8, -47)], True, 5)
VOID = [p for i, p in enumerate(VOID) if math.dist(p, VOID[i - 1]) > .12]
RING = [(-26.5, -44.9), (-22.8, -50.9), (-11, -51.6), (-9, -50.2), (-3.4, -50.2), (.6, -47.2), (4, -47), (9, -44.6), (13.6, -43.6), (14.4, -42), (14.4, -28), (14.4, -26), (14.7, -19.9), w_(0, WE), w_(0, 0), (-20.4, -13.6), b_(BL, BC), b_(BL, 0)]
for k, y in ((2, Y2), (3, Y3)):
    FLOORS.append(A(f"level {k} walkway", prism(holed(RING, VOID), y - .5, y), "the curving walkways round the atrium, from the galleries' doors to the lifts and stairs"))
    r = lambda a, b: VOID[a:b]
ix = lambda x, z: min(range(len(VOID)), key=lambda i: math.dist(VOID[i], (x, z)))
gap = lambda p, q, y: [(*[c for c in (v[0], y, v[1])],) for v in VOID[ix(*p):ix(*q) + 1]]
for k, y in ((2, Y2), (3, Y3)):
    R_ = [gap((-14, -47), (5, -21.4), y), gap((2.6, -21.4), (-3.4, -21.9), y), gap((-6.6, -21.9), (-18.6, -30.2), y), gap((-18.6, -32.8), (-17.8, -47), y)] + ([[(-17.4, y, -47), (-15.8, y, -47)]] if k == 3 else [])
    rail(f"level {k} rail", R_, about="glass balustrades round the void")

# the classic galleries: two storeys of rooms in line, a corridor, lanterns on the roof
OUT = quad(w_, 0, 0, WL, WE)
A("wing level 3 floor", prism(OUT, Y3 - .5, Y3)); FLOORS.append("wing level 3 floor")
for k, y, top in ((2, Y2, Y3 - .5), (3, Y3, YR - .5)):
    room(f"wing walls {k}", OUT, y, top, .5, STONE, "the classic galleries: limestone outside, plaster within" if k == 2 else None, air=.5)
    for i, s in enumerate(PART): wall(f"wing partition {k}.{i + 1}", w_(s, .4), w_(s, WC if i < 2 else WE - .4), y, top)
    wall(f"wing corridor wall {k}", w_(.4, WC), w_(57.8, WC), y, top)
LH = [((a + b) / 2 - 4.5, 4.8, (a + b) / 2 + 4.5, 14.8) for a, b in zip([0, *PART], [*PART, WL])]
wyaw = math.atan2(-WV[1], WV[0])
slab = lambda name, rects, y, h, f, yaw, about=None, **kw: [CAPS.append(n) or n for n in D.slabs(name, rects, y, h, about, place=lambda s, yy, c: [r3(v) for v in (f(s, c)[0], yy, f(s, c)[1])] + [round(yaw, 5)], **kw)]
slab("wing roof", [r for r in tiles(0, 0, WL, WE, LH)], YR - .5, .5, w_, math.atan2(-WU[1], WU[0]), "the galleries' roof, open under the lanterns", flatRoof=True)
STONE.append(A("wing parapet", {"type": "sweep", "path": pt3(inset(OUT, .25)), "closed": True, "sharp": True, "step": 999, "profile": [[-.25, 0], [.25, 0], [.25, .7], [-.25, .7]], "at": [[0, YR, 0, 0]]}))


def lantern(name, f, a, b, c0, c1, holes, y1, about):
    """a white-walled roof light over the galleries: walls round each opening, a stone skin about them all, glazed roof lights on top"""
    P = quad(f, a, c0, b, c1); room(name, P, YR, y1, .4, STONE, about, air=None)
    CAPS.append(A(name + " roof", prism(P, y1, y1 + .4, flatRoof=True)))
    for i, (s0, d0, s1, d1) in enumerate(holes):
        room(f"{name} well {i + 1}", quad(f, s0 - .3, d0 - .3, s1 + .3, d1 + .3), YR, y1, .3)
        q = quad(f, s0 + 2, d0 + 2.5, s1 - 2, d1 - 2.5); into(GLASS, A(f"{name} light {i + 1}", prism(q, y1 + .4, y1 + 1.3)))
        into(LIGHTS, A(f"{name} laylight {i + 1}", prism(q, y1 - .12, y1 - .02)))


LIGHTS = []
lantern("wing lantern", w_, 2, WL - 2, 4, 15.6, LH, 30.1, "the lantern strip along the classic galleries' roof")
# the west block: the bistro's dining room and a gallery on level 2, two galleries on level 3
BO = quad(b_, 0, 0, BL, BC)
FLOORS += [A("block level 2 floor", prism(BO, Y2 - .5, Y2)), A("block level 3 floor", prism(BO, Y3 - .5, Y3))]
for k, y, top in ((2, Y2, Y3 - .5), (3, Y3, YR - .5)):
    room(f"block walls {k}", BO, y, top, .5, STONE, air=.5); wall(f"block partition {k}", b_(27.5, .4), b_(27.5, BC - .4), y, top)
BH = [(6, 4.8, 22, 14.8), (32, 5.8, 42, 13.8)]
slab("block roof", tiles(0, 0, BL, BC, BH), YR - .5, .5, b_, math.atan2(-BU[1], BU[0]), flatRoof=True)
lantern("block lantern", b_, 4, 24, 3, 16.6, BH[:1], 30.1, "the lantern over gallery 303")
into(LIGHTS, A("block laylight", prism(quad(b_, 31.8, 5.6, 42.2, 14), YR - .02, YR + .1)))
STONE.append(A("block parapet", {"type": "sweep", "path": pt3(inset(BO, .25)), "closed": True, "sharp": True, "step": 999, "profile": [[-.25, 0], [.02, 0], [.02, .7], [-.25, .7]], "at": [[0, YR, 0, 0]]}))

# ---------------------------------------------------------------- THE TITANIUM
mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(even(spline(DRUM, True), 22, True), even(spline(CROWN, True), 22, True))]
drum = Loft([(25.2, DRUM), (35, mid), (46.4, CROWN)], 1.5, 4, .3, True)
on_drum = lambda y: DRING[min(max(round(y), 26), 46)]
DRING = {y: drum.ring(y) for y in range(26, 47)}


def petal(name, guides, roof=None, rooms=(), about=None, closed=False, rows=5, step=1.25, cap=.5, t=.3, tail=(), out=None, clear=False, cut=None, **kw):
    """a titanium skin through its guides and the flat roof hidden behind its rim; `rooms` [(inset, y0, y1, tail points)] the plaster rooms in it"""
    Lf = Loft(guides, step, rows, t, closed, out=out)
    if clear: Lf.clear(on_drum)
    titanium(name, Lf, about, cut, **kw)
    if roof is not None: CAPS.append(A(name + " roof", prism([*Lf.ring(roof - cap / 2, -t / 2), *tail], roof - cap, roof, flatRoof=True)))
    return Lf


y_on = lambda inside_y, out_y, P=None: (lambda x, z: inside_y if inside(x, z, P or VAULT) else out_y)
VAULT = [(-26.6, -45.2), (-22.8, -51.3), *[tuple(p) for p in NH], (14.7, -27.7), *EH[1:], (14.8, -19.6), w_(0, WE), w_(0, 0), w_(18.8, 0), SG[2], SG[1], SG[0], b_(BL, 0)]
D24 = [w_(22, WE), w_(0, WE)]
petal("east petal", [(Y2 - .3, P24), (20, [((a[0] + 3 * b[0]) / 4, (a[1] + 3 * b[1]) / 4) for a, b in zip(T24, P24)]), ([27.5, 28.5, 30, 30.5, 29, 28], T24)], YR, tail=D24, about="the petal over gallery 208, stretching out to the bridge")
room("east petal room", [*inset([*smooth(P24, 2.4), *D24], .9)], Y2, YR - .5, .3, about="the high curved gallery in the east petal")
petal("south-west petal", [(Y2 - .3, P25), (19, [((a[0] * 2 + b[0]) / 3, (a[1] * 2 + b[1]) / 3) for a, b in zip(P25, T25)]), ([25.5, 24.8, 26, 27, 27.6, 27.2, 26, 26.5], T25)], 24.4, tail=[w_(54.2, -.05), w_(18.7, -.05)], about="the 'fish' over the entrance stair: a gallery one storey high and a half")
P25R = inset([*smooth(P25, 2.4), w_(54.2, -.02), w_(18.7, -.02)], 1.1)
room("south-west petal room", P25R, Y2, 23.9, .3, about="the curved gallery beside the great stair")


def bloom(name, loop, y0, roof, petals, about=None, clear=True):
    """a bud of petals round a closed line: each (from, to: parts of the way round), its rim's heights, how far it leans out along its length, its twist"""
    P = even(spline(loop, True), 80, True); c = [sum(p[k] for p in P) / 80 for k in (0, 1)]
    def at(f, k): i = f * 80; a, b = P[int(i) % 80], P[(int(i) + 1) % 80]; return tuple(c[e] + (a[e] + (b[e] - a[e]) * (i - int(i)) - c[e]) * (1 + k) for e in (0, 1))
    for j, (f0, f1, tops, lean, twist) in enumerate(petals):
        ln = lambda q: lean[min(int(q * (len(lean) - 1)), len(lean) - 2)] * (1 - q * (len(lean) - 1) % 1) + lean[min(int(q * (len(lean) - 1)) + 1, len(lean) - 1)] * (q * (len(lean) - 1) % 1) if q < 1 else lean[-1]
        G = lambda w, tw: [at((f0 + (f1 - f0) * i / 8 + tw) % 1, .015 + .035 * (j % 3) + w * ln(i / 8)) for i in range(9)]
        ym = y0 + .55 * (min(tops) - y0)
        petal(f"{name} petal {j + 1}", [(y0, G(0, 0)), (ym, G(.32, twist * .45)), (tops, G(1, twist))], clear=clear, rows=6, step=1.15, about=about if not j else None)
    if roof: petal(name + " core", [(y0, inset(P, .5)), (roof - .3, inset(P, .5))], closed=True, rows=1, clear=clear)
    if roof: CAPS.append(A(name + " roof", prism(inset(even(P, 32, True), .5), roof - .5, roof, flatRoof=True)))


bloom("south-west crest", HAT, 24.2, 30.4, [(.02, .5, [31, 34.4, 35.2, 32], [.06, .16, .2, .12], .03), (.44, .8, [33.4, 32.4, 30.8], [.16, .1, .04], -.02), (.74, 1.08, [29.8, 32.6, 33.6, 31.4], [.05, .18, .24, .14], .04)], "the crest over the fish", clear=False)
petal("north-west petal", [(Y2 - .3, P18), (19, [((a[0] * 3 + b[0]) / 4, (a[1] * 3 + b[1]) / 4) for a, b in zip(P18, T18)]), ([27, 28.5, 29.2, 28.5, 27.5], T18)], YR, tail=[b_(BL, -.02), b_(20.2, -.02)], about="the petal over the water garden: a gallery on level 2, another on level 3")
D18 = [*smooth(P18, 2.4), b_(BL - .2, -.02), b_(20.2, -.02)]
CAPS_18 = [A(f"north-west petal floor {k}", prism(D18, y - .5, y)) for k, y in ((2, Y2), (3, Y3))]; FLOORS += CAPS_18
for k, y, top in ((2, Y2, Y3 - .5), (3, Y3, YR - .5)): room(f"north-west petal room {k}", inset(D18, .55), y, top, .3)
petal("north tower", [(0, FIN0), (11, FIN0), (20, FIN1), ([31, 32.5, 33, 31.5, 32], FIN2)], 29.6, closed=True, rows=5, cut=(-16.7, -11.3, 1.5, 8, -53.6, -50), about="the north tower, twisting up out of the water")
bloom("west crest", OVER, 25.2, 36, [(.02, .46, [36.6, 40.6, 42, 38.4], [.04, .12, .2, .26], .04), (.4, .72, [39.4, 41.4, 40, 37], [.22, .14, .08, .04], -.03), (.66, 1.06, [36.8, 38, 40.4, 41.6], [.05, .1, .18, .12], .03)], "the flower's western petals, over gallery 302")
bloom("south-west flower", M7, 25.3, 39, [(.0, .4, [39.6, 42.4, 45, 44], [.02, .08, .2, .3], .05), (.34, .7, [45.4, 43.4, 41.4, 40], [.24, .16, .08, .02], -.04), (.63, 1.05, [40.2, 44.6, 46.2, 42], [.04, .14, .26, .16], .05)])
bloom("south-east flower", SEP, 25.3, 39.6, [(.12, .52, [40.4, 43.6, 46.4, 45], [.05, .16, .3, .36], .05), (.46, .92, [44.2, 42, 40.6, 41.8], [.28, .16, .1, .16], -.03)])
bloom("south flower", YEL, 25.3, 33, [(.2, .7, [33.6, 35.6, 37.6, 36.4], [.04, .14, .26, .2], .04)])
petal("flower collar west", [(25.3, COL0[:3] + [(1, -52)]), (32, [(-17.4, -46.6), (-12.6, -52), (-4.6, -53.4), (.6, -52.6)]), ([42.4, 41, 37, 33.4], [(-21.4, -46), (-16.4, -54.6), (-7.4, -57), (-1.4, -54.6)])], about="the hoods over the river glass, one drawn back over the other", step=1.15, clear=True)
petal("flower collar east", [(25.3, [(-3, -52.2), *COL0[3:], (12.4, -44)]), (33, [(-4.4, -52.6), (3.4, -53), (11.6, -48.4), (13.4, -44)]), ([33.8, 38, 43.4, 45.6], [(-8.4, -52.8), (2.4, -57.2), (14.6, -53.6), (18.4, -45.4)])], step=1.15, clear=True)
# the atrium's vault: a flat white ceiling round the drum, the drum rising into the crown, the glass lantern on it
CAPS.append(A("atrium ceiling", prism(holed(VAULT, smooth(DRUM, 2.4, True)), 25.2, 25.6, flatRoof=True), "the ceiling round the atrium's drum"))
titanium("atrium drum", drum, "the drum over the atrium"); into(INNER, A("atrium drum lining", drum.part(-.45, .1), "its white inside"))
bloom("crown", CROWN, 27, None, [(.03, .3, [43, 47.6, 51.4, 52.6], [.06, .1, .2, .34], .02), (.34, .56, [50.6, 53.4, 51, 46.4], [.12, .3, .42, .36], .045), (.52, .74, [44.6, 47.4, 50, 49.2], [.1, .2, .34, .3], .05), (.7, .9, [51.4, 52.4, 49.4, 45], [.34, .24, .14, .08], -.03), (.86, 1.07, [45.6, 49.8, 51.2, 47.4], [.08, .22, .36, .3], .04)],
      "the crown of the metallic flower: five petals round the lantern, each with its own height, lean and twist")
CLEFT = [drum.ring(44)[round(f * drum.n) % drum.n] for f in (.3, .325, .35)]
EYE = [(-3.6 + 6.4 * cos(a) + .5 * cos(3 * a), -38 + 6 * sin(a)) for a in [2 * PI * k / 16 for k in range(16)]]
CAPS.append(A("atrium roof", prism(holed(drum.ring(46.2, -.1), EYE), 45.9, 46.4, flatRoof=True)))
E2 = [(-3.6 + (x + 3.6) * .72 + .6, -38 + (z + 38) * .72) for x, z in EYE]
curtain("atrium lantern", EYE + EYE[:1], E2 + E2[:1], 46.4, 53, 2.6, 2.2, "the skylight over the atrium", .14)
into(GLASS, A("atrium lantern top", prism(E2, 53, 53.1, kind="glass")))

# the boat gallery: stone plinth, titanium walls, the low deck that passes under the bridge, the sails over its western half
room("gallery 104", R104, Y1, 12.4, .5, [], "gallery 104, 130 m long and 30 across, without a column")
L304 = petal("boat head", [(12.45, P304), (20, P304), ([33, 34.6, 34, 34.4, 33], T304)], 32, tail=[(14.6, -27.7), (14.6, -42.5)], about="the petal at the boat's head, gallery 304 in it")
D304 = [*smooth(P304, 2.2), (14.7, -27.9), (14.7, -42.4)]
FLOORS.append(A("gallery 304 floor", prism([*smooth(P304, 2.2), (14.4, -27.7), (14.4, -42.5)], Y3 - .6, Y3)))
room("gallery 304", inset(D304, .95), Y3, 31.5, .3, about="gallery 304, over the head of the boat")
SAIL = [[31.7, -46.3], *[[x, z + 1.1] for x, z in SN0[1:]], [83.5, -18], *[[x - .2, z - .9] for x, z in SS0[:0:-1]], [31.7, -26.1]]   # (from the head wall on)
CAPS.append(A("boat deck", prism(holed(R104, SAIL), 12.4, 13, flatRoof=True), "the boat's low roof, running on under the bridge"))
INNER.append(A("boat coving", prism([[x, z + 1.14] for x, z in SN0] + [[x, z + .3] for x, z in SN0[::-1]], 13, 13.06)))
INNER.append(A("boat coving south", prism([[x - .24, z - .94] for x, z in SS0] + [[x, z - .3] for x, z in SS0[::-1]], 13, 13.06)))
sn = petal("north sail", [(11.7, SN0), (18, [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(SN0, SN1)]), ([22, 22.6, 24, 26, 28], SN1)], out=(0, -1), about="the long sail over the river side")
ss = petal("south sail", [(12.95, SS0), (16, [((a[0] * 2 + b[0]) / 3, (a[1] * 2 + b[1]) / 3 + .3) for a, b in zip(SS0, SS1)]), ([22, 21.4, 20, 20.4, 22.5], SS1)], out=(0, 1), about="its sister on the city side, curling like a hull")
for f, nm in ((sn, "north sail"), (ss, "south sail")): into(INNER, A(nm + " lining", f.part(-.5, .1)))
RN = [(p[0], p[1] + .7) for p in sn.ring(21.4)]; RS = [(p[0], p[1] - .7) for p in ss.ring(19.6)]
RIDGE = [(30, -36), (42, -37), (55, -34), (62, -29.4), (70, -23), (78, -15.4)]
roof_ = Loft([([21.2, 21.6, 22.4, 24, 25.4], RN), ([24.4, 26, 27, 27.8, 27.4], RIDGE), ([19.6, 19.4, 19, 19.4, 20.6], RS)], 1.8, 3, .3, up=True)
titanium("boat roof", roof_, "the roof slung between the sails, its skylight along the ridge"); into(INNER, A("boat roof lining", roof_.part(-.4, .1, cantilever=True)))
into(GLASS, A("boat skylight", {"type": "sweep", "path": pt3([(x, y - .4, z) for x, y, z in [roof_.G[3][i] for i in range(4, roof_.n - 3, 3)]]), "profile": [[-1.2, 0], [1.2, 0], [.9, 1.1], [-.9, 1.1]], "sharp": True, "step": 999}))
wall("boat head wall", (31.9, -46.2), (31.9, -24.8), 12.4, 24, .4)
ends = [r[-1] for r in roof_.G]; e_ = [(x, z) for x, _, z in ends]
TI.append(A("boat roof end", Loft([(20.9, e_), ([y for _, y, _ in ends][::max(1, len(ends) // 5)], e_)], 1.5, 1, .25).part(-.05), "the roof's end over the prow"))
INNER.append(A("boat roof end lining", Loft([(20.9, e_), ([y - .1 for _, y, _ in ends][::max(1, len(ends) // 5)], e_)], 1.5, 1, .08).part(.1, cantilever=True)))
nose_f = [(88.6, -28.6), (85, -19.5), (82, -13), (78.4, -8.8)]; nose_h = [(89.4, -15.9), (85.5, -10.6), (81, -6.4), (75.7, -3.4)]
curtain("prow glass", nose_f, nose_h, 12.6, 21.4, 2, 2.4, "the glazed prow, looking up at the bridge")
petal("prow hood", [(21.2, nose_h), ([27.6, 26.4, 24.6, 22.4], [(SN1[-1][0], SN1[-1][1]), (87.6, -9.8), (82.4, -4.6), SS1[-1]])], rows=2, cantilever=True)
into(CAPS, A("prow roof", prism([*[(p[0], p[1]) for p in nose_h], *[(x - .6, z) for x, z in e_[::-1]]], 20.8, 21.2, flatRoof=True, cantilever=True)))

# ---------------------------------------------------------------- THE OTHER VOLUMES
BIS = smooth([(-59, -7.2, 1), (-59, 11, 1), (-66, 11.4), (-73, 9), (-76.2, 3), (-75.4, -3.4), (-70.2, -8.4, 1), (-68.6, -5, 1)], 1.8, True)
B6 = [(-58.6, -7.4), (-58.6, 11), (-66, 11.6), (-72, 9.6), (-75.6, 4), (-75, -3), (-70.6, -8), b_(1.2, BC + .1)]
room("bistro", B6, Y2, 19.4, .4, STONE, "the bistro, its curved wall over the west stair"); CAPS.append(A("bistro roof", prism(B6, 19.4, 20, flatRoof=True)))
ANN = [(-45 + 5.6 * cos(a), -6.4 + 4.4 * sin(a)) for a in [2 * PI * k / 18 for k in range(18)]]
STONE.append(A("round stair tower", prism(ANN, Y2, 25.5), "the round stone stair tower behind the west block, solid here"))
EDU = [(13.5, 19.5), (27.2, 22.3), (22, 41.8), (7.5, 37.5)]
PUNCH = [A("education wing", prism([w_(35.6, WE + .02), *EDU[:3], w_(53.6, WE + .02)], 0, 29.6), "the education and staff wing: solid here, its windows drawn on the stone")]
ADM = smooth([(-11, 60.3), (-17, 68), (-22.5, 76.8), (-25.5, 80), (-20, 83.5), (-13, 84.5), (-5, 83), (0, 79.5), (3.5, 75), (5.3, 71), (2, 67), (-4, 62.5)], 2, True)
BLUE = [A("office block", prism(ADM, Y2, 25.6), "the blue office block on the plaza: solid here"), A("office penthouse", prism([(-9, 65), (-18, 78), (-12, 81), (-4, 78), (0, 71)], 25.6, 29.4, flatRoof=True))]
STONE.append(A("round pavilion", prism(smooth([(-30, 69), (-34, 74), (-31, 81), (-27.5, 78.4), (-24.5, 77), (-22.7, 76.8), (-26, 70.5)], 2, True), Y2, 25), "the stone pavilion that leans on it"))
STONE.append(A("office link", prism([w_(71.12, 8), w_(71.12, 17), (-3.6, 62.7), (-11, 60.2)], Y2, 21)))

# ---------------------------------------------------------------- THE PLAZA AND ITS STAIRS
SL, SR = [(-42, 10.6), (-46, 24), (-50, 38), (-53, 50)], [(-28.6, 9.2), *[(x - .06, z) for x, z in P25[5:10]], (-37.4, 48)]
SLs, SRs = smooth(SL, 2), smooth(SR, 2)
WR, WLn = smooth([(-77, -12), (-77, 0), (-74.6, 13), (-66, 40), (-60, 58)], 4), smooth([(-86, -12), (-86, 0), (-83.4, 13), (-75, 40), (-69, 58)], 4)
A("great stair", steps(SLs, SRs, 48, Y1, Y2), "the funnel of steps from the plaza down to the entrance, 8 m below")
A("west stair", steps(WLn, WR, 66, 0, Y2), "the long flight from the riverside up to the plaza")
PLAZA = [*SLs, SRs[-1], P25[10][:2], *[p for p in smooth(P25, 2) if p[1] > 37.2 and p[0] > -35.6], w_(54.2, -.02), w_(WL + .02, -.02), w_(WL + .02, WE), w_(53.6, WE + .02), EDU[2], (24, 46), (24, 82), (17.6, 82), (-6.5, 91.8), (-27, 99), (-40, 104), (-74, 117), (-90, 118), (-88.8, 99.5), (-72.7, 95.5), (-66.6, 91.8), (-62, 78), (-62, 64), (-66, 58), *WR[::-1],
         (-77, -9), b_(1.2, BC), b_(6, 19.7), b_(8, 41.5), AUD[2]]
A("plaza", prism(PLAZA, 0, Y2, walked=True), "the entrance plaza at the city's level")
A("plaza over the auditorium", prism(AUD, Y2 - .6, Y2, walked=True))
SB, SA = [(-81.6, 138), (-74, 117)], [(-47.4, 125), (-40, 104)]
A("south steps", steps(SB, SA, 66, 0, Y2), "from the ground up to the plaza: ours, where the city's street runs at its level")
rail("plaza rail", [[(24, 46), (24, 72)], [(17.6, 82), (-6.5, 91.8), (-27, 99), (-40, 104)], [(-74, 117), (-90, 118), (-88.8, 99.5), (-72.7, 95.5), (-66.6, 91.8), (-62, 78), (-62, 64), (-66, 58)]], Y2, "round the plaza")
rail("stair rails", [[(x + .15, Y2, z) for x, z in WR[4:-1]], [(x - .15, Y2, z) for x, z in SLs[1:-1]]])
rail("terrace rail", [[(-9.4, -58.6), (-7.3, -65.8), (17.3, -63.3), (16.8, -48.6)]], Y1, "round the river terrace")

# ---------------------------------------------------------------- INSIDE THE ATRIUM: STAIR, SPIRAL, LIFTS
RUN = .28
FL = lambda name, x, z, yaw, n, y, h: STEEL.append(A(name, {"type": "flight", "width": 1.55, "run": RUN, "steps": n, "top": r3(h), "landing": 0, "soffit": .25, "railing": True, "at": [[x, y, z, round(yaw, 5)]]}))
FL("stair 1 up", -17.4, -47, -Q, 24, Y1, 4); FL("stair 1 on", -13.85, r3(-47 + 24 * RUN), Q, 24, Y1 + 4, 4)
FL("stair 2 up", -17.4, -47, -Q, 21, Y2, 3.5); FL("stair 2 on", -13.85, r3(-47 + 21 * RUN), Q, 21, Y2 + 3.5, 3.5)
for nm, n, y in (("stair landing 1", 24, Y1 + 4), ("stair landing 2", 21, Y2 + 3.5)):
    z = -47 + n * RUN; FLOORS.append(A(nm, box(3.6, -38.4 - z, .3, [(-15.62, y - .3, (z - 38.4) / 2, 0)])))
A("stair piers", box(.3, .5, Y2 + 3.2 - Y1, [(x, Y1, -38.7, 0) for x in (-17.27, -13.97)]), "the piers the landings hang on"); INNER.append("stair piers")
rail("stair landing rails", [[(-17.4, y, z), (-17.4, y, -38.45), (-13.85, y, -38.45), (-13.85, y, z)] for y, z in ((Y1 + 4, -47 + 24 * RUN), (Y2 + 3.5, -47 + 21 * RUN))])
SX, SZ = -5.0, -24.5
DRP = [(SX + 2.95 * cos(a), SZ + 2.95 * sin(a)) for a in [PI / 12 + 2 * PI * k / 12 for k in range(12)]]
lift("east lift", 3.8, -22.6, -Q, [Y1, Y2, Y3], "the glass lift by the classic galleries: levels 1, 2 and 3")
lift("west lift", -17.45, -31.5, PI, [Y1, Y2, Y3], "the glass lift by the west galleries: levels 1, 2 and 3")
for y, h in ((Y1, Y2 - Y1), (Y2, Y3 - Y2)):
    n = 48 if h == 8 else 42; k = 1 if y == Y1 else 2
    STEEL.append(A(f"spiral stair {k}", {"type": "spiral-stair", "radius": 2.5, "newel": .3, "turn": r3(720 / (n + 3)), "steps": n, "top": h, "landing": 1.2, "soffit": .25, "at": [[SX, y, SZ, 0]]}, "the round stair" if k == 1 else None))
for k, (x, z, r, w) in enumerate(((-10.6, -24.4, 1.15, .5), (9.0, -25.6, 1.0, -.4), (-22.8, -36.2, 1.1, .6))):   # swelling, twisting plaster towers
    ring_ = lambda y, f, q: [(x + (r + q) * (1 + .22 * cos(2 * t + w * f * 3)) * cos(t), y, z + (r + q) * (1 + .22 * cos(2 * t + w * f * 3)) * sin(t)) for t in [2 * PI * i / 20 for i in range(20)]]
    INNER.append(A(f"plaster tower {k + 1}", Mesh().rings([ring_(Y1 + 22.2 * f, f, q) for f, q in ((0, .25), (.12, .05), (.3, 0), (.5, .1), (.7, .3), (.86, .75), (1, 1.5))]).part(kind="roof"), "the white plaster towers that swell into the atrium's ceiling" if not k else None))
STONE.append(A("stone towers", box(3.0, .7, 22.2, [(3.8, Y1, -24.15, 0), (-15.9, Y1, -31.5, Q)]), "the limestone-clad shafts the lifts climb"))
EDGE = [p for y in (Y2, Y3) for p in ([[q[0], y - .25, q[1]] for q in VOID + VOID[:1]],)]
STEEL.append(A("walkway edges", {"type": "bars", "w": .1, "h": .42, "paths": [pt3(p) for p in EDGE]}, "the steel channels along the walkways' edges"))
PO = [v for i, v in enumerate(VOID) if i % 2 == 0 and not (2.4 < v[0] < 5.2 and -21.6 < v[1] < -20.8) and not (v[0] < -18.4 and -32.6 < v[1] < -30.4) and not (-6.4 < v[0] < -3.6 and v[1] < -21.5 and v[1] > -22.2) and not (v[1] < -46.8 and v[0] < -14.1)]
STEEL.append(A("walkway posts", box(.05, .05, 1.02, [(v[0], y, v[1], 0) for v in PO for y in (Y2, Y3)], cantilever=True)))
STEEL.append(A("walkway hangers", {"type": "bars", "w": .045, "h": .045, "paths": [pt3([(x, Y2 - .3, z), (x, 25.3, z)]) for x, z in ((-7.5, -45.6), (-4, -45.5), (-1.4, -44.9), (1.2, -43.9), (3.8, -42.1), (6.1, -40.3), (8.2, -38))]}, "the rods the river walkway hangs from"))

# ---------------------------------------------------------------- THE RIVER TERRACE'S CANOPY
CAN = [(-6.8, -58), (-3, -66), (0, -73.4)], [(6.6, -50), (13, -57), (20.6, -60)]
canopy = Loft([([25.6, 24, 21.6], CAN[0]), ([28.6, 28.4, 26.6], [(.4, -53.4), (5, -61.6), (11.4, -69.4)]), ([27.4, 26.2, 23.6], CAN[1])], 1.6, 4, .35, up=True)
titanium("terrace canopy", canopy, "the canopy over the river terrace, on one stone column", kind="roof")
A("canopy column", {"type": "column", "radius": 1.15, "height": 21.4, "sides": 20, "at": [[4.6, Y1, -57.6, 0]]}, "its single column, clad in limestone"); STONE.append("canopy column")
cg = canopy.off(-.36); R_ = len(cg) - 1; N_ = canopy.n - 1
STEEL.append(A("canopy struts", {"type": "bars", "w": .28, "h": .28, "paths": [pt3([(4.6, 24.3, -57.6), cg[int(R_ * f)][int(N_ * g)]]) for f in (.1, .5, .9) for g in (.12, .5, .88)]}, "the steel arms from the column's head"))
A("canopy anchors", {"type": "bars", "w": .25, "h": .25, "paths": [pt3([cg[int(R_ * f)][0], (x, 29, z)]) for f, x, z in ((.25, -3, -53.2), (.75, 4, -52))]}); STEEL.append("canopy anchors")

# ---------------------------------------------------------------- THE BRIDGE OF LA SALVE
MIDL = smooth([(57.6, 141), (64, 118), (69, 98), (78, 80), (86, 66), (92.6, 48), (98.4, 32), (104, 13), (110.8, -.6), (117.5, -11), (125.4, -23.4), (132.7, -34.4), (146, -54), (160, -75), (172, -93), (183.5, -110), (199, -133)], 4)
yb = lambda z: 14 + (60 - min(z, 60)) / 60 * 4 if z > 0 else 18 + (-z) / 60 * 4 if z > -76 else 23.05
line3 = lambda P, dy=0: [(x, yb(z) + dy, z) for x, z in P]
deck = lambda prof, **kw: {"type": "sweep", "path": pt3(line3(MIDL)), "profile": prof, "sharp": True, "step": 999, **kw}
A("bridge deck", deck([[-11.6, 0], [-11.6, -.5], [-7, -1.5], [7, -1.5], [11.6, -.5], [11.6, 0]], walked=True, cantilever=True), "the Puente de La Salve (Juan Batanero, 1972): steel box deck carried over the river on stays")
A("bridge approach", {"type": "sweep", "path": pt3([(x, 14, z) for x, z in MIDL if z > 62]), "profile": [[-11.4, -14.1], [11.4, -14.1], [11.4, -.6], [-11.4, -.6]], "sharp": True, "step": 999}, "the bank that carries Recalde zumarkalea to the bridge")
RAMP = smooth([(21.5, 78), (44, 67.5), (66, 43), (82, 21), (97, 4)], 4); LR = len(RAMP) - 1; ry = lambda i: Y2 + .02 + (yb(4) + .0 - Y2 - .02) * (f := i / LR) * f * (3 - 2 * f)
A("bridge ramp", {"type": "sweep", "path": pt3([(x, ry(i), z) for i, (x, z) in enumerate(RAMP)]), "profile": [[-4.5, 0], [-4.5, -.4], [-2.5, -1.1], [2.5, -1.1], [4.5, -.4], [4.5, 0]], "sharp": True, "step": 999, "walked": True, "cantilever": True}, "the ramp from the street by the plaza up to the bridge")
A("bridge ramp road", {"type": "sweep", "path": pt3([(x, ry(i), z) for i, (x, z) in enumerate(RAMP[:-1])]), "profile": [[-3.4, 0], [-3.4, .05], [3.4, .05], [3.4, 0]], "sharp": True, "step": 999})
A("bridge ramp parapets", {"type": "sweep", "paths": [pt3([(x + s * 4.42 * nx, ry(i + 1), z + s * 4.42 * nz) for i, ((x, z), (nx, nz)) in enumerate(zip(RAMP[1:-4], [((c[1] - a[1]) / math.dist(a, c), -(c[0] - a[0]) / math.dist(a, c)) for a, c in zip(RAMP, RAMP[2:])]))]) for s in (-1, 1)], "profile": [[-.07, 0], [.07, 0], [.07, .9], [-.07, .9]], "sharp": True, "step": 999})
for k in (4, 9, 14, 19): A(f"bridge pier ramp {k}", {"type": "column", "radius": .7, "height": r3(ry(k) - .6), "sides": 12, "at": [[r3(RAMP[k][0]), 0, r3(RAMP[k][1]), 0]]})
A("bridge road", deck([[-8, 0], [-8, .05], [8, .05], [8, 0]])); A("bridge parapets", deck([[-11.6, 0], [-11.6, .9], [-11.45, .9], [-11.45, 0]])); A("bridge parapets east", deck([[11.45, 0], [11.45, .9], [11.6, .9], [11.6, 0]]))
PIERS = [(139, -60.8), (159.5, -46.5), (121.6, -33.4), (137.5, -21.5), (100, 2.4), (115.5, 6.9), (89, 37.5), (102, 37.5)]
for i, (x, z) in enumerate(PIERS): A(f"bridge pier {i + 1}", {"type": "column", "radius": .9, "height": r3(yb(z) - .7), "sides": 14, "at": [[x, 0, z, 0]]})
CX, CZ = 147.3, -55.6; pyaw = -math.atan2(14.3, 20.5)
arcp = lambda cx, cy, r, a0, a1, n: [[r3(cx + r * cos(a0 + (a1 - a0) * k / n)), r3(cy + r * sin(a0 + (a1 - a0) * k / n))] for k in range(n + 1)]
RED = [A("red arch", {"type": "screen", "t": 3.2, "at": [[r3(CX + 1.6 * sin(pyaw)), 0, r3(CZ + 1.6 * cos(pyaw)), r3(pyaw)]],
                      "outline": [[-14.6, 0], [-11.8, 0], *arcp(0, 29, 11.8, PI, 0, 18), [11.8, 0], [14.6, 0], [14.6, 57], [11, 57], *arcp(0, 57, 11, 0, -PI, 18), [-14.6, 57]]}, "Arku Gorriak, the red arches Daniel Buren set on the bridge's portal in 2007")]
f_ = lambda s, d: (CX + s * cos(pyaw) + d * sin(pyaw), CZ - s * sin(pyaw) + d * cos(pyaw))
near = lambda d: min(MIDL, key=lambda p: math.dist(p, f_(0, d)))
st = []
for s in (-1, 1):
    for d in (-36, -26, -16, 18, 30, 42):
        i = min(range(1, len(MIDL) - 1), key=lambda k: abs(math.dist(MIDL[k], (CX, CZ)) * (1 if MIDL[k][1] > CZ else -1) - d)); a, b = MIDL[i - 1], MIDL[i + 1]; L = math.dist(a, b); m = MIDL[i]
        nx, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L; sg = 1 if nx * cos(pyaw) - nz * sin(pyaw) > 0 else -1
        st.append([(*f_(s * 13, 0)[:1], 50 - abs(d) * .12, f_(s * 13, 0)[1]), (m[0] + s * sg * 10.4 * nx, yb(m[1]) - .2, m[1] + s * sg * 10.4 * nz)])
A("bridge stays", {"type": "bars", "w": .16, "h": .16, "paths": [pt3(p) for p in st]})
# the stair from the riverside to the deck
A("bridge stair", steps(smooth([(75.6, -56), (87, -46.6), (100.6, -38.4)], 3), smooth([(71.6, -50.4), (84, -41.4), (97.2, -33.4)], 3), 57, 0, 9.5), "from the riverside up to the bridge")
A("bridge stair landing", prism([(97.2, -33.4), (100.6, -38.4), (107, -36.4), (103.6, -30.4)], 0, 9.5, walked=True))
A("bridge stair upper", steps([(104.4, -31.8), (114.4, -19.4)], [(106.4, -35.2), (117, -21.8)], 58, 9.5, yb(-20.5), .5, cantilever=True), "its upper flight, over the boat's roof")
rail("bridge stair rails", [[(75.4, 0, -55.8), (100.4, 9.5, -38.2), (106.8, 9.5, -36.3)]])
# the tower past the bridge: two stone blades on a steel frame, open between
TA = [(147.2, -5.6), (145, -12), (144.6, -18), (150.6, -24)], [(166, -3), (164.2, -9.6), (164.8, -15.6), (161.6, -23)]
for i, (P, top, lean) in enumerate(zip(TA, ([58, 55.6, 56, 57.4], [52, 53.6, 53, 51]), (1.8, -2.2))):
    T_ = Loft([(0, P), (30, [(x + lean * .35, z) for x, z in P]), (top, [(x + lean, z) for x, z in P])], 1.6, 9, .7); STONE.append(A(f"tower blade {i + 1}", T_.part(cantilever=True), "the tower past the bridge, empty stone sails that end the museum" if not i else None))
    TA[i][:] = [T_.off(-.6)[r][round(q * (T_.n - 1))] for r in range(1, 18, 2) for q in (.12, .88)]
STEEL.append(A("tower frame", {"type": "bars", "w": .22, "h": .22, "paths": [pt3(p) for i in range(0, 16, 2) for p in ([TA[0][i], TA[1][i]], [TA[0][i + 1], TA[1][i + 1]], [TA[0][i], TA[1][i + 1]], [TA[0][i], TA[1][i + 2]], [TA[1][i + 1], TA[0][i + 3]])]}, "the steel lattice between the blades"))

# ---------------------------------------------------------------- THE ARTWORKS (stand-ins: plain shapes of our own)
# Serra's eight: steel plates 4 m high on spirals, ellipses and a snake, leaning
def plate(name, foot, head, about=None):
    COR.append(A(name, Loft([(Y1, foot), (Y1 + 4.1, head)], .9, 3, .06).part(), about))


COR = []
def coil(cx, cz, a, b, turns, start, grow, lean, tw=.5, hand=1):
    """a spiral's foot and head lines: an ellipse a by b growing by `grow` a turn, its head turned by tw and wider by lean"""
    n = round(turns * 20); f = lambda t0, k: [(cx + (a + k + grow * i / 20) * cos(start + hand * 2 * PI * i / 20) * cos(t0) - (b + k + grow * i / 20) * sin(start + hand * 2 * PI * i / 20) * sin(t0),
                                                  cz + (a + k + grow * i / 20) * cos(start + hand * 2 * PI * i / 20) * sin(t0) + (b + k + grow * i / 20) * sin(start + hand * 2 * PI * i / 20) * cos(t0)) for i in range(n + 1)]
    return f(.5, 0), f(.5 + tw, lean)


SER = [("torqued spiral 1", 34, -34, 3.6, 3.0, 2.3, 0, 1.75, .5, .35, 1), ("torqued ellipse", 49, -30, 5.6, 4.4, .93, 1.0, 0, .2, .7, 1), ("double ellipse inner", 64, -25.5, 3.4, 2.8, .88, 3.6, 0, .2, .6, 1), ("double ellipse outer", 64, -25.5, 5.9, 5.0, .92, .6, 0, .2, .5, 1),
       ("torqued spiral 2", 101, -14.8, 3.2, 2.8, 2.2, 2, 1.7, -.3, .4, -1), ("torqued spiral 3", 116.5, -9.6, 3.2, 2.7, 1.9, 4.2, 1.6, .4, .4, 1)]
for nm, *c in SER: plate(nm, *coil(*c), about="The Matter of Time (Richard Serra, 1994-2005): its eight weathering-steel works, as plain stand-ins on the same principles, their forms our own" if nm == "torqued spiral 1" else None)
for j, d in enumerate((-2.4, 0, 2.4)):
    ln = lambda k: [(73 + 15.5 * i / 12 - .28 * (d + k + 2.0 * sin(2 * PI * i / 12)), -23.2 + 6.4 * i / 12 + .96 * (d + k * 1.0 + 2.0 * sin(2 * PI * i / 12))) for i in range(13)]
    plate(f"snake {j + 1}", ln(0), ln(.5 if j != 1 else -.5))
for j, (z, b) in enumerate(((-13.2, 1), (-11.7, 1), (-4.6, -1), (-3.1, -1))):
    ln = lambda k: [(125 + 9.5 * i / 10, z + .28 * 9.5 * i / 10 + b * (1.3 + k) * sin(PI * i / 10)) for i in range(11)]
    plate(f"torus and sphere {j + 1}", ln(0), ln(.45 * (-1) ** j))
for j, (h, w) in enumerate(((5.6, 3.1), (4.5, 1.9), (3.3, .75))):
    for b in (-1, 1):
        ln = lambda k: [(140.2 + b * (.45 + (w + k) * sin(PI * i / 10)) - .3 * h * (i / 5 - 1), -1.6 + h * (i / 5 - 1)) for i in range(11)]
        plate(f"blind spot {j + 1} {'west' if b < 0 else 'east'}", ln(0), ln(.3 * (-1) ** j))
# THE HANG: twelve abstract canvases of our own design, each a stretched canvas with its shapes laid on in flat colours; a label beside it
rect_ = lambda x, y, w, h, t=0: [(x + a * cos(t) - b * sin(t), y + a * sin(t) + b * cos(t)) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
disc_ = lambda x, y, r, n=16: [(x + r * cos(2 * PI * k / n), y + r * sin(2 * PI * k / n)) for k in range(n)]
rnd = lambda i, k=0: ((i * 7919 + k * 104729 + 13) * 48271 % 2147483647) / 2147483647
DESIGN = [   # (width, height, ground, [(colour, outline), ...])
    (2.0, 2.6, "#7c2a22", [("#c4552e", rect_(0, .62, 1.7, .95)), ("#e09a3a", rect_(0, -.35, 1.7, .62)), ("#2f1a1c", rect_(0, -.98, 1.7, .4))]),
    (2.6, 1.8, "#efe9dc", [("#1d1d20", rect_(.35 * k - .9, .1 * (-1) ** k, .13, 1.5 - .16 * k, .12 * k - .3)) for k in range(6)] + [("#b8322a", disc_(.85, -.4, .26))]),
    (1.8, 1.8, "#e8dfc8", [("#274b7d", disc_(0, 0, .8, 28)), ("#e8dfc8", disc_(.06, .05, .62, 26)), ("#cf6a2d", disc_(.12, .1, .46, 22)), ("#1f2a38", disc_(.18, .15, .27, 18))]),
    (3.2, 1.9, "#d9d4c8", [(c, rect_(-1.45 + .29 * k, 0, .29 * (.35 + .6 * rnd(k, 3)), 1.9)) for k, c in enumerate(["#31577a", "#c9a23f", "#22262c", "#7a9a86", "#b5452f", "#31577a", "#e2c777", "#4d6b57", "#b5452f", "#22262c", "#7a9a86"])]),
    (1.5, 2.1, "#23303d", [("#c8d3d6", rect_(-.32, .4, .5, .9, .1)), ("#d9a441", rect_(.28, -.1, .42, 1.3, -.12)), ("#8c3b35", rect_(-.2, -.62, .8, .3, .05))]),
    (2.4, 2.4, "#f1ede3", [(["#1f3f6d", "#d2442f", "#e6b93a", "#22252a"][int(4 * rnd(a, b))], rect_(-.9 + .6 * a, -.9 + .6 * b, .52, .52)) for a in range(4) for b in range(4) if rnd(a, b + 9) > .3]),
    (2.8, 2.0, "#e4dccb", [("#3a6b62", [(-1.3, -.9), (.1, -.9), (-.6, .8)]), ("#dd8a52", [(-.2, -.9), (1.3, -.9), (.75, .9)]), ("#25344a", [(-.45, -.35), (.55, -.6), (.2, .55)])]),
    (2.2, 1.6, "#1c1d21", [("#e9e4d8", disc_(-.9 + 1.8 * rnd(k), -.65 + 1.3 * rnd(k, 1), .03 + .1 * rnd(k, 2), 8)) for k in range(26)] + [("#d23f2e", disc_(.5, .3, .2))]),
    (1.4, 1.9, "#c9c4b6", [("#6b7d86", rect_(0, .8 - .2 * k, 1.2 - .1 * (k % 3), .08)) for k in range(9)]),
    (3.0, 2.2, "#f0ece2", [("#2458a6", rect_(-.6, .1, 1.5, .34, .5)), ("#2458a6", rect_(.3, -.3, 1.7, .3, -.35)), ("#e3b32f", disc_(.95, .55, .32)), ("#17181b", rect_(-.95, -.7, .7, .12, .1))]),
    (1.6, 1.6, "#a9b7a4", [("#f3efe4", rect_(0, 0, 1.1, 1.1, .785)), ("#5b3b57", rect_(0, 0, .62, .62, .3))]),
    (2.2, 2.8, "#d8b98a", [("#8a3d28", rect_(-.55, .2, .55, 2.1)), ("#e9ddc2", rect_(.35, .55, .85, 1.0)), ("#2c3b36", rect_(.35, -.7, .85, .9)), ("#c98a3c", disc_(.35, .55, .28))])]
HUNG = [[] for _ in DESIGN]; LABEL = []; n_ = 0
def hang(p, n, y, k=None):
    """a canvas on the wall's face at p, the room on the side n; its label at its right"""
    global n_
    L = math.hypot(*n); n = (n[0] / L, n[1] / L); yaw = math.atan2(n[0], n[1]); k = n_ * 5 % 12 if k is None else k; n_ += 1; w = DESIGN[k][0]
    HUNG[k].append((p[0], y + 1.62, p[1], yaw)); LABEL.append((p[0] + (w / 2 + .3) * cos(yaw), y + 1.3, p[1] - (w / 2 + .3) * sin(yaw), yaw))


def display(nm, x, z, yaw, L, y, ks=(None, None)):
    """a wall standing free in a room, a canvas on either face"""
    INNER.append(A(nm, box(L, .4, 3.8, [(x, y, z, yaw)])))
    for s, k in zip((1, -1), ks): hang((x + s * .2 * sin(yaw), z + s * .2 * cos(yaw)), (s * sin(yaw), s * cos(yaw)), y, k)


neg = lambda v: (-v[0], -v[1])
for y in (Y2, Y3):
    ends = [.2, *PART, WL - .5]
    for q, (s0, s1) in enumerate(zip(ends, ends[1:])):
        m, L = (s0 + s1) / 2, s1 - s0; side = (-.36, -.12, .12, .36) if L > 15 else (-.3, 0, .3)
        for f in side:
            if not (y == Y2 and q == 1 and abs(m + f * L - 29) < 3.2): hang(w_(m + f * L, .5), WV, y)
            if q == 3: hang(w_(m + f * L, WE - .5), neg(WV), y)
            elif abs(m + f * L - (12, 31, 50)[q]) > 2.7: hang(w_(m + f * L, WC - .2), neg(WV), y)
        for c in (4.4, 15.4):
            if q or c > 9: hang(w_(s0 + (.3 if not q else .2), c + (.4 if not q else 0)), WU, y)
            hang(w_(s1 - (.2 if q < 3 else 0), c), neg(WU), y)
    for u in ((33, 41) if y == Y2 else (5, 13, 21, 33, 41)): hang(b_(u, .5), BV, y); hang(b_(u, BC - .5), neg(BV), y)
    hang(b_(27.7, 13), BU, y); hang(b_(BL - .5, 15.6), neg(BU), y); hang(b_(BL - .5, 4), neg(BU), y)
    display(f"display wall 18 {y:.0f}", -46, -47.5, .25, 7, y); display(f"display wall 18b {y:.0f}", -36.5, -43, 1.2, 5, y)
display("display wall 105", -46.5, -47.5, .1, 8, Y1); display("display wall 105b", -48, -37, .1, 7, Y1)
display("display wall 25", -29.5, 32, .5, 6, Y2); display("display wall 25b", -24.5, 13, 1.0, 5, Y2); display("display wall 24", 19, 2, .3, 5, Y2)
display("display wall 304", 23.4, -36.5, 1.45, 7, Y3, (0, 9)); display("display wall 304b", 21, -29.6, .1, 6, Y3, (3, 6))
for k, (w, h, g, shapes) in enumerate(DESIGN):
    if not HUNG[k]: continue
    WOOD.append(A(f"canvas {k + 1} frame", Mesh().box(-w / 2 - .02, .035, .04, .07, -h / 2 - .04, h / 2 + .04).box(w / 2 + .02, .035, .04, .07, -h / 2 - .04, h / 2 + .04).box(0, .035, w, .07, h / 2, h / 2 + .04).box(0, .035, w, .07, -h / 2 - .04, -h / 2).part(at=pt3(HUNG[k]))))
    tint(g, A(f"canvas {k + 1}", Mesh().box(0, .03, w, .06, -h / 2, h / 2).part(at=pt3(HUNG[k])), "the hang: abstract canvases of our own design, stand-ins for the changing exhibitions" if not k else None)); by, up = {}, 0
    for q, (c, P) in enumerate(shapes): up += q > 0 and c != shapes[q - 1][0]; by.setdefault(c, Mesh()).plate(P, .05, .064 + .003 * min(up, 5))
    for q, (c, M) in enumerate(by.items()): tint(c, A(f"canvas {k + 1} colour {q + 1}", M.part(at=pt3(HUNG[k]))))
tint("#fbfaf6", A("canvas labels", box(.2, .02, .14, [(x + .01 * sin(a), y, z + .01 * cos(a), a) for x, y, z, a in LABEL]), "their labels"))
bench = [(*w_((a + b) / 2, c)[:1], y, w_((a + b) / 2, c)[1], math.atan2(-WU[1], WU[0])) for y in (Y2, Y3) for a, b in zip([0, *PART], [*PART, WL]) for c in (7.6, 12)] + [(b_(37, 9.8)[0], y, b_(37, 9.8)[1], 0) for y in (Y2, Y3)] + [(-46, Y1, -43, 0), (24, Y2, 5.6, .3), (18.4, Y3, -36, 1.45), (27.6, Y3, -36.8, 1.45), (-44.5, Y2, -43.5, .25), (-44.5, Y3, -43.5, .25), (-31, Y2, 26, .5), (-33.5, Y1, -11.5, 1.35), (-32.5, Y1, -8, 1.35), (-30, Y1, -44, .2), (-6, Y1, -39, .1), (0, Y1, -39, .1)]
for y in (Y1, Y2, Y3): WOOD.append(A(f"gallery benches {y:.0f}", Mesh().box(0, 0, 2.4, .6, .36, .44).box(-.95, 0, .1, .5, 0, .36).box(.95, 0, .1, .5, 0, .36).part(at=pt3([b for b in bench if b[1] == y])), "plain benches in the galleries"))
# track lights under the ceilings, the coffers of beams in the roof lights
spot = Mesh().box(0, 0, .03, .03, -.16, 0).rings([[(.055 * cos(a), -.16 - .05 * sin(a), z) for a in [2 * PI * i / 6 for i in range(6)]] for z in (-.12, .14)])
TRK, SPOT = [], []
def track(f, a, b, u0, u1, y, way):
    """a rail of spotlights from a to b (two points of the frame f), a spot every 1.6 m turned to `way` (+1, -1: across it)"""
    p, q = f(*a), f(*b); L = math.dist(p, q); n = int(L / 1.6); yaw = math.atan2(-(q[1] - p[1]), q[0] - p[0]); TRK.append([(p[0], y - .03, p[1]), (q[0], y - .03, q[1])])
    SPOT.extend((p[0] + (q[0] - p[0]) * (i + .5) / n, y - .05, p[1] + (q[1] - p[1]) * (i + .5) / n, yaw + (0 if way > 0 else PI)) for i in range(n))


for y in (Y3 - .5, YR - .5):
    ends = [.4, *PART, WL - .6]
    for s0, s1 in zip(ends, ends[1:]):
        for c, sg in ((3.0, -1), (16.6, 1)): track(w_, (s0 + .8, c), (s1 - .8, c), 0, 0, y, -sg)
    for u0, u1 in (((28.4, 45.6),) if y < 20 else ((1.2, 26.6), (28.4, 45.6))):
        for c, sg in ((3.0, -1), (16.6, 1)): track(b_, (u0, c), (u1, c), 0, 0, y, sg)
tint("#2c2e31", A("light tracks", {"type": "bars", "w": .05, "h": .06, "paths": [pt3(p) for p in TRK]}, "track lights under the galleries' ceilings")); tint("#2c2e31", A("light spots", spot.part(at=pt3(SPOT))))
COF = [[(*f(s, c)[:1], YR - .15, f(s, c)[1]) for s, c in q] for f, H_ in ((w_, LH), (b_, BH)) for a, c0, b, c1 in H_ for q in [[(a - .05, c0 + (c1 - c0) * i / 4), (b + .05, c0 + (c1 - c0) * i / 4)] for i in (1, 2, 3)] + [[(a + (b - a) * i / 5, c0 - .05), (a + (b - a) * i / 5, c1 + .05)] for i in (1, 2, 3, 4)]]
INNER.append(A("skylight coffers", {"type": "bars", "w": .14, "h": .6, "paths": [pt3(p) for p in COF]}, "the coffer of deep white beams under each roof light"))
into(COR, A("east petal sculpture", {"type": "bars", "w": .35, "h": .35, "paths": [pt3(p) for p in ([(22, Y2, 2), (24, Y2 + 5, -1), (28, Y2, 0)], [(24, Y2 + 5, -1), (23, Y2, -5)], [(24, Y2 + 5, -1), (27, Y2 + 8, -3)])]}, "a steel piece in the east petal: a stand-in"))
pod = [(27.6, Y3, -40.4), (17.2, Y3, -31.4), (28.2, Y3, -30), (31.5, Y2, 1), (-34, Y2, 38.5), (-52, Y2, -50), (-50, Y3, -39)]
INNER.append(A("plinths", box(.9, .9, .55, [(*p, .4) for p in pod]), "plinths with small bronzes, our own"))
tint("#6d6a4c", A("bronzes", Mesh().lathe([(.05, .5), (.3, .6), (.18, 1.1), (.42, 1.5), (.34, 1.9), (.1, 2.25), (.02, 2.4)], 12).part(at=pt3([(*p, .4) for p in pod[::2]])))); tint("#3b3f45", A("bronzes standing", Mesh().box(0, 0, .5, .22, .5, 1.5, .6).box(.1, 0, .3, .5, 1.5, 2.1, 1.3).box(-.1, 0, .7, .16, 2.1, 2.3).part(at=pt3([(*p, 1.1) for p in pod[1::2]]))))
# the ticket hall, the shop, the bistro, the auditorium
STROKE = {"A": "00,24,40 11,31", "B": "00,04,34,43,32,02 32,41,30,00", "C": "44,04,00,40", "D": "00,04,24,42,20,00", "E": "44,04,00,40 02,32", "G": "44,04,00,40,42,22", "H": "00,04 40,44 02,42", "I": "20,24", "K": "00,04 44,02,40", "L": "04,00,40", "M": "00,04,22,44,40", "N": "00,04,40,44", "O": "00,04,44,40,00", "P": "00,04,44,42,02", "R": "00,04,44,42,02,40", "S": "44,04,02,42,40,00", "T": "04,44 24,20", "U": "04,00,40,44", "V": "04,20,44",
          "1": "13,24,20", "0": "00,04,44,40,00", "4": "30,34,01,41", "2": "04,44,42,02,00,40", "3": "04,44,40,00 02,42"}
BOARDS, LET = [], []
def sign(text, p, n, y, h=.42):
    """a board on the wall at p facing n with the word in strokes"""
    L = math.hypot(*n); n = (n[0] / L, n[1] / L); yaw = math.atan2(*n); c, s_ = cos(yaw), sin(yaw); k = h / 4; W_ = len(text) * 6 * k
    BOARDS.append((p[0] + .04 * n[0], y - h * .45, p[1] + .04 * n[1], yaw, W_ + h, h * 1.9))
    for i, ch in enumerate(text):
        for st_ in STROKE.get(ch, "").split():
            LET.append([(p[0] + .1 * n[0] + (x := -W_ / 2 + i * 6 * k + int(q[0]) * k + k) * c, y + int(q[1]) * k, p[1] + .1 * n[1] - x * s_) for q in st_.split(",")])


lw = (LOB[0][0] - b_(35, BC)[0], LOB[0][1] - b_(35, BC)[1]); LWN = (lw[1], -lw[0]); on_l = lambda f, d=.2: (b_(35, BC)[0] + lw[0] * f + d * LWN[0] / math.hypot(*lw), b_(35, BC)[1] + lw[1] * f + d * LWN[1] / math.hypot(*lw))
sign("TICKETS", on_l(.5), LWN, 6.6, .6); sign("SHOP", b_(35.2, 5), BU, 6.7, .5); sign("CLOAKROOM", b_(35.2, 16.3), BU, 6.7, .4); sign("AUDITORIUM", b_(20, BC - .2), neg(BV), 6.7, .4)
sign("GALLERY 104", (14.4, -35.5), (-1, 0), 9.5, .55); sign("GALLERY 105", (-36.5, -42), (1, 0), 7.3, .4)
for lv, yy in ((2, Y2), (3, Y3)): sign(f"GALLERIES {lv}0{1}", w_(-.05, 6), neg(WU), yy + 4.1, .4)
for k, (x, y, z, a, w, h) in enumerate(BOARDS): tint("#f7f5ef", A(f"sign {k + 1}", box(w, .08, h, [(x, y, z, a)]), "signs in the hall" if not k else None))
tint("#1e2023", A("sign letters", {"type": "bars", "w": .05, "h": .05, "paths": [pt3(p) for p in LET]}))
byaw = math.atan2(-BU[1], BU[0])
item("ticket desks", "modern/furniture/shop-counter", [(*on_l(f, 1.9)[:1], Y1, on_l(f, 1.9)[1], math.atan2(*LWN)) for f in (.3, .42, .54, .66)], "the ticket desks in the hall")
item("shop counter", "modern/furniture/shop-counter", [(*b_(31, 9)[:1], Y1, b_(31, 9)[1], byaw)])
item("shop shelves", "modern/furniture/shop-shelves", [(b_(u, .62)[0], Y1, b_(u, .62)[1], byaw) for u in (16, 17.1, 18.2, 20, 21.1, 22.2, 24, 25.1, 26.2, 28, 29.1, 30.2)], "the museum shop")
at_b = lambda u, v, y, a=0: (b_(u, v)[0], y, b_(u, v)[1], byaw + a)
ST = [at_b(u, v, Y1) for u in (17.5, 21.5, 25.5) for v in (4.2, 7.0, 9.8)]
WOOD.append(A("shop tables", Mesh().box(0, 0, 2.2, 1.1, .7, .78).box(-.95, 0, .08, .9, 0, .7).box(.95, 0, .08, .9, 0, .7).box(0, 0, 1.8, .8, .22, .27).part(at=pt3(ST)), "display tables down the middle of the shop"))
for q, c in enumerate(("#b8412f", "#2d5f8f", "#e0b23c", "#f0ece0", "#3c4a42")):
    M = Mesh()
    for i in range(12):
        if i % 5 == q: M.box(-.9 + .36 * (i % 6), -.25 + .5 * (i // 6), .27, .34, .78, .82 + .14 * rnd(i, 5))
    for i in range(5):
        if (i + 2) % 5 == q: M.box(-.7 + .35 * i, 0, .28, .5, .27, .33 + .1 * rnd(i, 6))
    tint(c, A(f"shop books {q + 1}", M.part(at=pt3(ST))))
    if q < 4: tint(c, A(f"shop posters {q + 1}", box(.9, .03, 1.3, [at_b(16.4 + 2.1 * i, 12.91, Y1 + 1.3) for i in range(9) if i % 4 == q and i != 3 and i != 4])))
STEEL.append(A("shop card stands", Mesh().lathe([(.3, 0), (.3, .04), (.03, .06), (.03, .5), (.24, .55), (.24, 1.7), (.03, 1.75)], 8).part(at=pt3([at_b(u, 11.6, Y1) for u in (17, 19.4, 28.5, 31)]))))
# the cloakroom: a counter, coats behind it, lockers
item("cloakroom counters", "modern/furniture/shop-counter", [at_b(29.2, 15.2 + 1.85 * k, Y1, Q) for k in range(1, 2)], "the cloakroom"); item("cloakroom coats", "modern/household/coat-stand", [at_b(15 + .95 * k, v, Y1) for k in range(3) for v in (14.4, 18.6)])
for q, c in enumerate(("#d9dcdd", "#c2473a")): tint(c, A(f"cloakroom lockers {q + 1}", box(.42, .5, 1.95, [at_b(26.6 + .44 * i, 13.66, Y1) for i in range(17) if (i % 4 == 1) == bool(q)])))
# the restaurant: laid tables close together, a lamp over each, the bar; the bistro beside it
tb = [b_(u, v) for u in (3.2, 6.6, 10, 13.4, 16.8, 20.2, 23.6) for v in (5.4, 8.7, 12, 15.3)] + [(-72.4, .4), (-69.2, 2.6), (-69.4, -1.4), (-66, .4), (-62.4, -2.6), (-62.4, 1.2), (-66, 4.2), (-70.4, 6.4), (-66.2, 8.2), (-62.4, 5)]
T_at = [(x, Y2, z, byaw) for x, z in tb]
tint("#fbfaf5", A("table cloths", Mesh().box(0, 0, 1.0, 1.0, .48, .76, 1.0).part(at=pt3(T_at)), "laid tables in the restaurant and the bistro")); STEEL.append(A("table feet", Mesh().lathe([(.28, 0), (.28, .03), (.04, .05), (.04, .5)], 8).part(at=pt3(T_at))))
PL = Mesh(); GL = Mesh(); CU = Mesh(); NA = Mesh()
for a in range(4):
    x, z = .3 * round(cos(a * Q)), .3 * round(sin(a * Q)); PL.lathe([(.07, .76), (.125, .775), (.11, .778), (.06, .77)], 10, x, z); GL.lathe([(.03, .76), (.006, .77), (.006, .83), (.036, .86), (.03, .94)], 6, x * .55 + .13 * round(sin(a * Q)), z * .55 - .13 * round(cos(a * Q)))
    CU.box(x + .16 * abs(round(sin(a * Q))), z + .16 * abs(round(cos(a * Q))), .015 if z else .17, .17 if z else .015, .76, .766); NA.box(x, z, .05, .05, .776, .84, .2)
tint("#dfe7ea", A("table plates", PL.part(at=pt3(T_at)))); GLASS.append(A("table glasses", GL.part(at=pt3(T_at)))); STEEL.append(A("table knives", CU.part(at=pt3(T_at)))); tint("#a83a30", A("table napkins", NA.part(at=pt3(T_at))))
item("restaurant chairs", "modern/furniture/dining-chair", [(x + .78 * cos(a), Y2, z + .78 * sin(a), -a - Q) for x, z in tb for a in (-byaw, -byaw + PI)], "their chairs")
hang_y = lambda x, z: 17.5 if inside(x, z, BO) else 19.4
tint("#d8a24a", A("table lamps", Mesh().lathe([(.05, 2.34), (.26, 2.02), (.25, 2.0), (.04, 2.3)], 10).part(at=pt3(T_at)), "a brass lamp over each table")); STEEL.append(A("table lamp rods", {"type": "bars", "w": .02, "h": .02, "paths": [pt3([(x, Y2 + 2.3, z), (x, hang_y(x, z), z)]) for x, z in tb]}))
item("bistro bar", "modern/furniture/cafe-counter", [at_b(u, 2.3, Y2) for u in (5, 6.85, 8.7, 10.55, 12.4, 14.25)], "the bar"); item("bar stools", "modern/furniture/bar-stool", [at_b(4.4 + 1.1 * k, 3.35, Y2) for k in range(10)])
WOOD.append(A("bar back", Mesh().box(0, 0, 11, .35, 0, .9).box(0, -.12, 11, .1, .9, 2.8).box(0, 0, 11, .3, 1.45, 1.5).box(0, 0, 11, .3, 2.05, 2.1).part(at=pt3([at_b(9.6, .7, Y2)]))))
for q, c in enumerate(("#3d6b46", "#8a5a24", "#7d2a2e", "#c9d3d0")): M = Mesh(); [M.lathe([(.04, 0), (.04, .2), (.015, .26), (.015, .32)], 6, -5.2 + .16 * i, 0) for i in range(66) if i % 4 == q]; tint(c, A(f"bar bottles {q + 1}", M.part(at=pt3([at_b(9.6, .72, Y2 + 1.5), at_b(9.6, .72, Y2 + 2.1)]))))
item("terrace tables", "modern/furniture/cafe-table", [(x, Y2, z, 0) for x, z in ((-55, 3), (-55, 8), (-52, 13), (-56, 14))])
room("auditorium", inset(AUD, .05), Y1 - 2.7, Y2 - .6, .3, WOOD, "the auditorium, raked down to its stage")
NR = 14; dv = 1.0; rake = lambda k: Y1 - .19 * k
for k in range(NR + 1):
    v0 = 19.6 if k == 0 else 21.4 + dv * (k - 1); v1 = 21.4 + dv * k if k < NR else 41.4
    xl = lambda v: 6 + 2 * (v - 19.9) / 21.6; xr = lambda v: 27 - 4.9 * (v - 19.9) / 21.6
    WOOD.append(A(f"auditorium row {k + 1}", prism([b_(xl(v0) + .1, v0), b_(xr(v0) - .1, v0), b_(xr(v1) - .1, v1), b_(xl(v1) + .1, v1)], 0, rake(k))))
seats = []
for k in range(1, NR):
    v = 21.4 + dv * (k - .5) + .15; a, b = xl(v) + 1.6, xr(v) - 1.6; n = int((b - a - 1.4) / .56)
    seats += [(*b_(a + .28 + .56 * i + (1.4 if i >= n // 2 else 0), v)[:1], rake(k), b_(a + .28 + .56 * i + (1.4 if i >= n // 2 else 0), v)[1], byaw) for i in range(n)]
M_ = Mesh().box(0, 0, .48, .46, .0, .44).box(0, -.27, .48, .1, .3, .95); A("auditorium seats", M_.part(at=pt3(seats)), f"{len(seats)} seats")
A("auditorium screen", box(8, .1, 4.8, [(b_(14.6, 40.9)[0], .34, b_(14.6, 40.9)[1], byaw)]))
# Puppy, Maman, the Tall Tree, the Tulips, the Fire Fountain
PX, PZ = -45.6, 97.4; egg = lambda s0, s1, u, v, a, b: {"type": "loft", "axis": "y", "sides": 14, "smooth": 2, "sections": [{"s": r3(s0 + (s1 - s0) * f), "u": u, "v": v, "a": r3(max(.05, a * math.sqrt(max(0, 1 - (2 * f - 1) ** 2)))), "b": r3(max(.05, b * math.sqrt(max(0, 1 - (2 * f - 1) ** 2))))} for f in (0, .06, .2, .4, .6, .8, .94, 1)]}
STEEL.append(A("puppy planter", {"type": "column", "radius": 4.6, "height": .5, "sides": 24, "at": [[PX, Y2, PZ, 0]]}))
def tube(path, radii, n=7, M=None):
    """a limb: rings of n round a line, as thick as `radii` say"""
    M = M or Mesh(); R_ = []
    for i, (p, r) in enumerate(zip(path, radii)):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]; d = [q - w for w, q in zip(a, b)]; L = math.hypot(*d) or 1; d = [q / L for q in d]; u = [1, 0, 0] if abs(d[0]) < .8 else [0, 0, 1]
        e = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]; L = math.hypot(*e); e = [q / L for q in e]; g = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]
        R_.append([tuple(p[k] + r * (cos(t) * e[k] + sin(t) * g[k]) for k in range(3)) for t in [2 * PI * j / n for j in range(n)]])
    return M.rings(R_)


# (a sitting West Highland terrier looking along +z; the city's street is to the south)
dog = Mesh(); tube([(0, .4, -2.9), (0, 1.5, -2.7), (0, 3.4, -1.9), (0, 5.4, -.7), (0, 7.0, .3), (0, 8.3, .9)], [2.0, 2.95, 2.85, 2.4, 1.95, 1.6], 18, dog)                      # back and chest
for q in (-1, 1):
    tube([(1.25 * q, .4, 2.2), (1.25 * q, .75, 2.1), (1.3 * q, 2.6, 1.5), (1.35 * q, 4.6, .9), (1.2 * q, 6.2, .5)], [.8, .78, .72, .95, 1.1], 10, dog); tube([(1.25 * q, .75, 1.7), (1.25 * q, .8, 2.6), (1.25 * q, .75, 3.1)], [.7, .75, .45], 9, dog)      # forelegs, paws
    tube([(2.2 * q, .6, -2.4), (2.45 * q, 1.7, -1.8), (2.3 * q, 2.6, -1.0), (2.2 * q, 1.7, -.2)], [1.0, 1.6, 1.45, .7], 11, dog); tube([(2.3 * q, .9, -1.2), (2.35 * q, .85, .2), (2.35 * q, .8, .9)], [.6, .65, .4], 9, dog)                             # haunches, hind feet
    tube([(1.05 * q, 10.5, .8), (1.32 * q, 11.5, .75), (1.5 * q, 12.4, .8)], [.72, .42, .04], 6, dog)                                                                                                                                                                   # pricked ears
tube([(0, 8.0, .6), (0, 8.6, .8), (0, 9.5, 1.0), (0, 10.4, 1.0), (0, 11.1, .9)], [1.5, 1.95, 2.1, 1.75, .8], 16, dog); tube([(0, 9.0, 2.2), (0, 8.95, 3.3), (0, 8.95, 4.2)], [1.25, 1.0, .72], 12, dog); tube([(0, 7.9, 2.0), (0, 8.1, 3.0), (0, 8.3, 3.7)], [.7, .6, .35], 9, dog)      # head, muzzle, beard
tube([(0, 1.6, -4.8), (0, 3.2, -5.7), (0, 4.9, -5.9), (0, 5.9, -5.6)], [.75, .62, .45, .1], 9, dog)                                                                                                                                                                       # tail
PUP = [A("puppy", dog.part(at=[[PX, Y2, PZ, .12]]), "Puppy (Jeff Koons, 1992), a West Highland terrier 12.4 m high in bedding plants on a steel frame, sitting with its back to the museum: a stand-in")]
face = Mesh().box(0, 4.2, .7, .5, 9.0, 9.5); [face.box(.72 * q, 2.5, .36, .6, 9.75, 10.1) for q in (-1, 1)]; tint("#1c1a1c", A("puppy eyes and nose", face.part(at=[[PX, Y2, PZ, .12]])))
MX, MZ = 84, -57
spider = Mesh()
for k in range(8):
    a = 2 * PI * (k + .5) / 8; far = 1.0 + .12 * (k % 3); q = lambda r, y, da=0: (MX + far * r * cos(a + da), y, MZ + far * r * sin(a + da))
    tube([q(.35, 6.7), q(1.0, 7.6), q(1.8, 8.6, .02), q(2.45, 9.1, .02), q(3.0, 8.2, .05), q(3.45, 6.6, .05), q(3.8, 4.8, .09), q(4.05, 2.8, .08), q(4.25, 1.2, .1), q(4.4, .0, .1)], [.2, .17, .15, .19, .12, .14, .09, .1, .05, .015], 7, spider)
MAM = [A("maman legs", spider.part(), "Maman (Louise Bourgeois, 1999), a bronze spider 9 m high on eight knotted legs that thin to points, her sac of marble eggs under her: a stand-in"),
       A("maman body", {**egg(6.0, 7.7, 0, -.5, .75, .8), "at": [[MX, 0, MZ, 0]]}), A("maman abdomen", tube([(MX, 6.6, MZ - .2), (MX, 7.4, MZ + .7), (MX, 8.1, MZ + 1.5), (MX, 8.5, MZ + 2.2), (MX, 8.6, MZ + 2.7)], [.5, .95, 1.1, .75, .1], 12).part())]
SC = (MX, 5.35, MZ - .1); cage = [[(SC[0] + .62 * cos(t) * sin(u), SC[1] + .78 * cos(u), SC[2] + .62 * sin(t) * sin(u)) for u in [PI * i / 8 for i in range(9)]] for t in [2 * PI * k / 10 for k in range(10)]] + [[(SC[0] + .62 * sin(u) * cos(t), SC[1] + .78 * cos(u), SC[2] + .62 * sin(u) * sin(t)) for t in [2 * PI * k / 10 for k in range(11)]] for u in (.7, 1.25, 1.9, 2.5)]
MAM.append(A("maman sac", {"type": "bars", "w": .04, "h": .04, "paths": [pt3(p) for p in cage]}, "the wire sac"))
tint("#eeeae2", A("maman eggs", Mesh().lathe([(.02, -.21), (.16, -.13), (.2, 0), (.16, .13), (.02, .21)], 8).part(at=pt3([(SC[0] + .3 * cos(2.4 * i) * (1.25 + .45 * (i % 3) / 2), SC[1] - .53 + .09 * i, SC[2] + .3 * sin(2.4 * i) * (1.25 + .45 * (i % 3) / 2), 0) for i in range(11)]), cantilever=True), "a few of its marble eggs"))
ball = Mesh().lathe([(.5 * sin(PI * k / 8), .5 - .5 * cos(PI * k / 8)) for k in range(9)], 12); TX, TZ = -47.5, -69.3
BALLS = [(TX + .95 * cos(a) * (1 - .35 * j / 15), .2 + .885 * j, TZ + .95 * sin(a) * (1 - .35 * j / 15), 0) for j in range(15) for a in [2.2 * j + 2 * PI * i / 5 for i in range(5)][: 5 if j < 13 else 3]]
CHR = [A("tall tree", ball.part(at=pt3(BALLS), cantilever=True), "Tall Tree & The Eye (Anish Kapoor, 2009): mirror balls stacked 13.8 m high: a stand-in"), A("tall tree mast", {"type": "column", "radius": .16, "height": 13.2, "sides": 8, "at": [[TX, 0, TZ, 0]]})]
TUL = {"pink": "#d2447e", "gold": "#dfb13a", "blue": "#3563b8", "green": "#3e9a58"}; tul = Mesh().lathe([(.05, 0), (.42, .15), (.62, .6), (.55, 1.1), (.3, 1.45), (.02, 1.5)], 12)
for k, c in enumerate(TUL):
    P = [(2.1 * cos(t), .35 + 1.0 * ((k + i) % 3), 1.5 * sin(t)) for i in range(2) for t in [2 * PI * (k + 4 * i) / 8 + .2]]
    A(f"tulips {c}", tul.part(at=pt3([(13.7 + x, Y1 + y, -60.6 + z, 0) for x, y, z in P])), "Tulips (Jeff Koons, 1995-2004): a bunch of mirror-steel flowers on the terrace: a stand-in" if not k else None)
    A(f"tulip stems {c}", {"type": "bars", "w": .2, "h": .2, "paths": [pt3([(13.7 + x, Y1 + y + .15, -60.6 + z), (13.7 - .7 * x, Y1 + .1, -60.6 - .7 * z)]) for x, y, z in P]})
STEEL.append(A("fire fountain", {"type": "column", "radius": .12, "height": 1.1, "sides": 8, "at": [[40.9 - 6 + 3 * k, 0, r3(-60.5 + .9 * k), 0] for k in range(5)]}, "the five burners of Yves Klein's Fire Fountain in the pool"))
ground_ = lambda P: [(x, .1, z) for x, z in P]
plant(D, "broadleaf", [(-94, .12, -20 + 11 * k) for k in range(6)] + [(-106, .12, -8 + 13 * k) for k in range(4)] + ground_([(-128 + 9 * k, -86 - (k % 2) * 3) for k in range(6)] + [(-124 + 9 * (k % 3), 76 + 15 * (k // 3)) for k in range(12)] + [(104 + 13 * k, 76 + 9 * (k % 3)) for k in range(8)] + [(98 + 14 * k, 118 + 8 * (k % 2)) for k in range(8)]), about="the city's trees: planes and limes")
plant(D, "palm", ground_([(-100 + 7 * k, -72 - 1.6 * k) for k in range(5)] + [(-92, -44), (-91, -56)]), about="the palms at the riverside")
plant(D, "cypress", ground_([(136 + 9 * k, 46 - (k > 3) * 6) for k in range(7)]), name="poplar", about="slim poplars behind the tower")
plant(D, "orange", ground_([(96 + 8 * k, -47.5 + 2.55 * k) for k in range(5) if k not in (0, 1)] + [(165 + 8 * k, -17 + 4.6 * k) for k in range(5)]) + [(-84 + 4 * k, Y2, 108 + (k % 2) * 3) for k in range(3)] + [(-68 + 0, Y2, 101)], name="round tree", about="small clipped trees along the promenade and on the plaza")
plant(D, "pine", ground_([(36, 100), (33, 114), (24, 128), (4, 131), (90, 132), (150, 130), (196, 124), (186, 34), (200, 46)]), about="pines")

# ---------------------------------------------------------------- THE DOORS' MARKS
for i, q in enumerate(DOORS):
    if not q["at"]: print("door", i, "cut in no wall:", q["p"], q["y"]); continue
    (x, z), yaw = q["at"]; A(f"door {i + 1}", {"type": "marker", "role": "door", "at": [[r3(x), q["y"], r3(z), round(yaw, 5)]], "data": {"w": q["w"], "h": q["h"]}})
A("atrium air", {"type": "interior", "plan": {"points": cw(inset(VAULT, .1))}, "height": 22.6, "at": [[0, Y1, 0, 0]]}); A("drum air", {"type": "interior", "plan": {"points": cw(inset(drum.ring(46), 1))}, "height": 20, "at": [[0, 25.6, 0, 0]]})
A("foyer air", {"type": "interior", "plan": {"points": cw([*[(-36.5, -53.9), (-29.5, -52.4), (-22.7, -51), (-22, -40)], b_(BL, BC), (-24, -11), (-22, -4), LOB[1], LOB[0], b_(35, BC), b_(14.2, BC), b_(14.2, .1), b_(38, .1)])}, "height": 7.5, "at": [[0, Y1, 0, 0]]})
A("shop air", {"type": "interior", "plan": {"points": cw(quad(b_, 14.2, .1, 35, BC))}, "height": 7.5, "at": [[0, Y1, 0, 0]]})
A("boat air", {"type": "interior", "plan": {"points": cw(inset(SAIL, -.3))}, "height": 9.5, "at": [[0, 12.4, 0, 0]]})


# ---------------------------------------------------------------- BUILT FROM THE GROUND UP
def low(n):
    d = D.parts[n]; ys = [a[1] for a in d["at"]] if "at" in d else [0]
    if "verts" in d: return min(ys) + min(d["verts"][1::3])
    P = d.get("paths") or ([d["path"]] if "path" in d else []); h = [p[1] for q in P for p in q if len(p) > 2]
    return min(ys) + (min(h) if h else 0)


order = {n: i for i, n in enumerate(D.build)}
LATE = {**{n: 24 for n in D.build if n.startswith(("canvas", "plinths"))}, **{n: 24.5 for n in D.build if n.startswith("bronzes")}, "table lamps": 7, "table lamp rods": 6.2, "light spots": 1, "boat roof end lining": 3, "terrace canopy": 6, "canopy anchors": 9, "maman body": 4, "maman eggs": 9, "maman sac": 5, "bar bottles 1": 0, "maman abdomen": 2, "prow hood": 2, **{n: 1.2 for n in D.build if "laylight" in n}, **{n: .6 for n in D.build if n.startswith("tulips")}, "north sail lining": 1, "south sail lining": 1}   # (what hangs on something higher)
D.build.sort(key=lambda n: (n != "quay", round(low(n) + LATE.get(n, 0), 1), order[n]))
D.write(f"assets/architecture/{NAME}.json", "Guggenheim Museum Bilbao",
        f"The Guggenheim Museum Bilbao (Frank O. Gehry, 1991-97) as it stands since 2007, with Buren's red arches on the La Salve bridge. Plans and levels after Gehry Partners' drawings; outlines {ATTRIBUTION}; heights from the LiDAR survey of 2017 (Gobierno Vasco / GeoEuskadi, CC BY 4.0) "
        "and outlines of the petals from the PNOA orthophoto (IGN / scne.es, CC BY 4.0). Walked: entrance hall, shop, auditorium, gallery 105, the atrium, the boat gallery (104) on level 1; the classic galleries, the petals, the restaurant on level 2; the classic galleries, 302, 303, 304 on level 3; lifts, a stair and a round stair join them. "
        "The artworks (Serra, Koons, Bourgeois, Kapoor, Klein, the paintings) are stand-ins in plain shapes of our own. Simplified: offices, stores and the education wing are solid, the river lies at the promenade's level.",
        era="modern", region="europe", railing={"type": "none"})

# ---------------------------------------------------------------- FINISHES
def sheet_tones(g):
    """a tone's palette: the sheet, its gold, its cool neighbour, the joint, the light on a lap's edge"""
    h = lambda *c: "#" + "".join(f"{min(255, max(0, round(255 * q))):02x}" for q in c); return [h(g * 1.01, g, g * .985), h(g * 1.08, g * .99, g * .81), h(g * .94, g * .975, g * 1.03), h(g * .5, g * .5, g * .5), h(g * 1.2, g * 1.2, g * 1.18)]


TIPAL = [sheet_tones(g) for g in [.6 + .034 * i for i in range(12)]]
SHEETS = [[[r3(-3.2 + .8 * (i + .5) + .4 * (j % 2)), r3(-3.0 + .6 * (j + .5))] for j in range(10) for i in range(8) if (i * 37 + j * 61 + i * j * 13) % 11 == k] for k in (0, 4, 7)]   # which of a tile's sheets are gold, straw, cool
LIME = ["#e6d09a", "#dcc286", "#eedcae", "#a98d58"]
PATTERNS = {"materials": {
    "titanium shingles": {"size": [6.4, 6.0], "palette": TIPAL[5], "res": 1024, "ground": 0, "_about": "thin titanium sheets .8 x .6 m, lapped, their joints hairlines: silver grey, some sheets warm with a straw-gold bloom, some cooler (Gehry's Bilbao); one palette for each of the tones it throws back", "layers": [
        {"shape": "rect", "w": .8, "h": .6, "fill": 0, "grid": {"n": [8, 10], "offset": .5}, "vary": .035}, {"shape": "rect", "w": .8, "h": .6, "fill": 1, "alpha": .55, "at": SHEETS[0]}, {"shape": "rect", "w": .8, "h": .6, "fill": 1, "alpha": .28, "at": SHEETS[1]}, {"shape": "rect", "w": .8, "h": .6, "fill": 2, "alpha": .5, "at": SHEETS[2]},
        {"shape": "rect", "w": .8, "h": .09, "fill": 4, "alpha": .16, "grid": {"n": [8, 10], "offset": .5}}, {"shape": "rect", "w": .8, "h": .012, "fill": 3, "alpha": .7, "grid": {"n": [8, 10], "offset": .5}}, {"shape": "rect", "w": .008, "h": .6, "fill": 3, "alpha": .55, "grid": {"n": [8, 10], "offset": .5}}]},
    "limestone panels": {"size": [7.2, 3.6], "palette": LIME, "res": 1024, "ground": 0, "_about": "honey limestone from Huescar in sawn slabs 1.8 x .9 m laid in courses, thin joints", "layers": [
        {"shape": "rect", "w": 1.79, "h": .89, "fill": 0, "grid": {"n": [4, 4], "offset": .5}, "vary": .04}, {"field": "cloud", "colors": [1, 2], "freq": 5, "amount": .4, "alpha": .2},
        {"shape": "rect", "w": 1.8, "h": .018, "fill": 3, "grid": {"n": [4, 4], "offset": .5}, "alpha": .85}, {"shape": "rect", "w": .018, "h": .9, "fill": 3, "grid": {"n": [4, 4], "offset": .5}, "alpha": .85}]},
    "black and white bands": {"size": [2.088, 2.088], "palette": ["#f2f0ea", "#1d1c1e"], "ground": 0, "_about": "upright white and black bands after Daniel Buren's 'visual tool' (his are 8.7 cm wide; three times that here, or they blur to grey across the river)", "layers": [{"shape": "rect", "w": .261, "h": 2.1, "fill": 1, "at": [[-.783, 0], [-.261, 0], [.261, 0], [.783, 0]]}]},
    "flower coat": {"size": [2.4, 2.4], "palette": ["#4c7a35", "#c8447a", "#e9b93f", "#e8e4dc", "#7e4a9c", "#d5662f"], "res": 768, "ground": 0, "_about": "bedding plants in flower: patches of pink, yellow, white, violet and orange over green", "layers": [
        {"kind": "shards", "n": [14, 14], "jitter": .9, "gap": .008, "round": .02, "fills": [0, 0, 1, 2, 3, 0, 4, 5, 1], "vary": .15, "seed": 7}, {"field": "speckle", "colors": [0, 2, 3], "grain": .02, "amount": .3, "alpha": .5}]}}}


def put_patterns():
    """each pattern on a line of its own at the end of its family's file (petronas.py's way)"""
    for fam, pats in PATTERNS.items():
        path = os.path.join(ROOT, f"assets/patterns/{fam}.json"); text = open(path).read()
        for k in pats: text = re.sub(r',\n    "%s": \{"size".*' % re.escape(k), lambda m: "," if m.group().endswith(",") else "", text)
        text = re.sub(r",(?=\n\s*\}\s*\}\s*$)", "", text); end = re.search(r"\s*\}\s*\}\s*$", text)
        text = text[:end.start()] + "".join(f",\n    {json.dumps(k)}: {json.dumps(d)}" for k, d in pats.items()) + text[end.start():]
        json.loads(text); open(path, "w").write(text)


put_patterns()
names = lambda *heads: [n for n in D.build if any(n.startswith(h) for h in heads)]
plain = lambda c, a=None: {"color": c, "accent": a or c, "pat": "plaster", "moss": False}
lime = {"pattern": "materials/limestone panels", "moss": False, "offset": [0, 0]}; ti = {"pattern": "materials/titanium shingles", "moss": False, "offset": [0, 0]}; WHITE = plain("#efece5", "#e6e2d9")
steel = {"pattern": "materials/petronas steel", "moss": False}; PAVE = {"pattern": "floors/flagstones", "palette": ["#c9bfa8", "#bcb199", "#d4cbb6", "#a39a86"], "scale": 1.6}
plain_ = [{"parts": n, "color": c, "accent": c, "pat": "plaster", "moss": False} for c, n in HUES.items()]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Guggenheim Museum Bilbao", "building": f"architecture/{NAME}", "_about": "Titanium shingles between grey and straw gold, honey limestone, glass in steel; white plaster and pale stone floors inside; the office block in ultramarine.",
    "stone": {"color": "#e6d09a", "accent": "#dcc286", "pat": "plaster"},
    "rules": [
        {"parts": ["river"], **plain("#5d7466", "#526a5e")}, {"parts": ["water garden", "water garden east"], **plain("#6f908f", "#648685")}, {"parts": names("lawn"), "pattern": "materials/grass", "palette": "lawn"},
        {"parts": ["broadleaf crowns"], "pattern": "materials/grass", "palette": ["#3f6a2c", "#335624", "#4f7d38", "#28431b"]}, {"parts": ["round tree crowns", "palm fronds"], "pattern": "materials/grass", "palette": ["#55803a", "#48702f", "#668f45", "#3a5a26"]}, {"parts": ["pine crowns", "poplar foliage", "poplar spires"], "pattern": "materials/grass", "palette": ["#35563a", "#2b4830", "#446848", "#223824"]}, {"parts": ["broadleaf trunks", "palm trunks", "pine trunks", "poplar trunks", "round tree trunks"], "pattern": "timber/bark", "palette": "oak-grey"},
        {"parts": PUP, "pattern": "materials/flower coat", "moss": False}, {"parts": MAM, **plain("#3a3430", "#4a423b")}, {"parts": CHR, **plain("#c9d2d8", "#e6ecef")}, *[{"parts": [f"tulips {k}", f"tulip stems {k}"], **plain(c)} for k, c in TUL.items()],
        {"parts": COR, **plain("#8a4f30", "#74402a")}, *plain_, {"parts": LIGHTS + ["auditorium screen"], **plain("#e6edef")},
        {"parts": RED, "surface": "wall", "facing": ["e", "w"], "pattern": "materials/black and white bands", "offset": [0, 0], "moss": False, "_about": "the bands on its edges"}, {"parts": RED, **plain("#c4231f", "#b41f1c")}, {"parts": names("bridge road", "bridge ramp road"), **plain("#4b4d50", "#45474a")}, {"parts": names("bridge stair"), "pattern": "stone/granite", "palette": ["#b8b3a8", "#a8a398", "#c8c3b8", "#8f8a80"]}, {"parts": names("bridge deck", "bridge parapets", "bridge pier", "bridge stays", "bridge ramp"), **plain("#5f7d6c", "#567262")},
        {"parts": ["auditorium seats"], **plain("#2b3d63", "#24345a")}, {"parts": WOOD, "surface": "wall", "side": "in", "pattern": "timber/panelling", "palette": "walnut", "scale": 1.6}, {"parts": WOOD, "pattern": "timber/planks", "palette": "walnut", "scale": 1.5},
        {"parts": ["plaza over the auditorium"], "surface": "ceiling", **WHITE}, {"parts": names("great stair", "west stair", "south steps", "plaza", "quay"), "surface": "floor", **PAVE}, {"parts": names("great stair", "west stair", "south steps", "plaza", "bridge approach"), **lime},
        {"parts": names("classic base", "south-west base", "wing level", "block level"), "surface": "floor", "pattern": "timber/planks", "palette": ["#cdb187", "#c5a77b", "#d3b88f", "#b3966c"], "scale": .6}, {"parts": ["east base"], "surface": "floor", **PAVE},
        {"parts": ["level 1 floor"], "surface": "wall", **lime}, {"parts": names("wing level", "block level", "wing roof", "block roof"), "surface": "wall", "side": "out", **lime}, {"parts": CAPS + BLUE + PUNCH + ["boat head roof"], "surface": "floor", **steel},
        {"parts": names("atrium west", "atrium north", "atrium east", "atrium south", "boat head wall", "gallery 304", "north-west petal room", "east petal room", "south-west petal room", "north room", "north-west petal floor", "boat deck"), "surface": "wall", "side": "out", **ti}, {"parts": FLOORS, "surface": "floor", "pattern": "floors/flagstones", "palette": ["#cfc7b6", "#c6bdab", "#d8d1c2", "#b8b09f"], "scale": 1.4},
        {"parts": BLUE, "surface": "wall", "pattern": "materials/punched windows", "palette": ["#2f5fa8", "#26323c", "#3a6cb6", "#284f8e"], "moss": False}, {"parts": PUNCH, "surface": "wall", "pattern": "materials/punched windows", "palette": ["#e6d09a", "#34404a", "#dcc286", "#a98d58"], "moss": False},
        {"parts": GLASS, "pattern": "materials/paint", "palette": ["#cfe0e2", "#c0d5d8", "#dbe8e9", "#c0d5d8"], "moss": False, "opacity": .2}, {"parts": STEEL, **steel},
        {"parts": sorted({n for t in TONES for n in t if n.startswith(("boat roof", "north sail", "south sail"))}), "side": "in", **WHITE}, *[{"parts": t, **ti, "palette": q} for t, q in zip(TONES, TIPAL) if t], {"parts": TI, **ti}, {"parts": ["gallery 104"], "surface": "wall", "side": "out", "above": 4.6, **ti}, {"parts": ["gallery 104"], "side": "out", **lime},
        {"parts": ["stone towers"], **lime}, {"parts": STONE, "side": "out", **lime}, {"parts": CAPS, "surface": "wall", "side": "out", **steel}, {**WHITE}]})
write_json(f"assets/doors/{NAME}.json", {"name": "Guggenheim Museum Bilbao: doors", "building": NAME, "_about": "glass doors in steel frames, two leaves", "doors": [{"markers": True, "style": "shopfront", "leaves": 2}]})
index_add(("Architecture", f"architecture/{NAME}"), ("Doors", f"doors/{NAME}"), ("Finishes", f"finishes/{NAME}"))
print(NAME, "parts", len(D.parts), "seats", len(seats), "json", os.path.getsize(os.path.join(ROOT, f"assets/architecture/{NAME}.json")) // 1000, "kB")
