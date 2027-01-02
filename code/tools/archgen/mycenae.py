"""mycenae.py -- WHAT A MYCENAEAN CITADEL IS BUILT OF (2027-01-01; lion_gate.py): its hill, its walls of great rough blocks, flat-roofed
houses of stone, clay and timber, beehive tombs under their mounds, passages roofed with stones leaning together.

    H = Hill(dem, sea, region)      # the measured ground: H.flat(plan, y), H.road(points, width), H.bump(...); H.f(x, z)
    S = Citadel(key, name); S.ground(H, kinds, holes)          # S.G(x, z): the ground as it is drawn
    wall(S, nm, line, T, walk, gates)                          # a stretch of the circuit
    house(S, nm, L, y, h, xs, zs, rows, doors)                 # rooms as letters in a grid
    tomb(S, H, ...), tunnel(S, nm, path, w, h)
Plans are in the survey's frame (x east, z south). (a library; `python3 code/tools/archgen/mycenae.py patterns` writes its patterns)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import r4, at
from landform import Sheet
from meshkit import Mesh, Solid
from minoan import BLUE, CREAM, DARK, OCHRE, RED, SKIN, YEL, _sp, columns, pithoi
from paintkit import add_patterns
from precinct import Grounds, inset
from quinta import Land, Local, gap, smooth
from setting import within

PI = math.pi
CONGLOMERATE = ("stone/granite", ["#ab9a7e", "#a08f73", "#b8a78b", "#8f7e63"]); CYCLOPEAN = ("stone/cyclopean", "mycenae-limestone"); PLASTER = ("stone/plaster", ["#d9c9a6", "#cdbb95", "#e3d5b6", "#b9a67f"]); WHITE = ("stone/plaster", ["#e9e0cb", "#ddd2ba", "#f1eada", "#c9bda2"])
CLAY = ("stone/sand", ["#a98c66", "#9b7f5a", "#b69a74", "#876d4c"]); RUBBLE = ("stone/rubble", ["#a79c86", "#968b75", "#b6ab96", "#7b715d"]); TIMBER = ("timber/boards", ["#6d4a2e", "#5f4027", "#7c5737", "#4b321e"]); POT = "#b5774e"; POROS = ("stone/ashlar", ["#cbb88f", "#bda97f", "#d8c7a1", "#a08d66"])


def even(P, step, closed=False):
    """a line with points at most `step` apart, its corners kept"""
    P = P + P[:1] if closed else P
    return [tuple(a[k] + (b[k] - a[k]) * i / n for k in range(len(a))) for a, b in zip(P, P[1:]) for n in [max(1, math.ceil(math.dist(a[:2], b[:2]) / step))] for i in range(n)] + ([] if closed else [P[-1]])


class Hill(Land):
    """Quinta's ground (levels, ways benched in), on this elevation model; off the site it runs down to nothing"""
    def __init__(s, dem, sea, region): super().__init__(None, region, None); s.E, s.sea, s.shape = dem, sea, lambda x, z, h: h
    def raw(s, x, z):
        """the land as measured, `shape`d; near the site's edge no higher than a slope to it"""
        h = s.shape(x, z, s.E(x, z) - s.sea) + .5 * math.sin(x * .19 + z * .07) * math.sin(z * .23 - x * .05); d = gap(s.region, x, z)[0] if within(s.region, x, z) else 0
        m = .72 * d + 2 * math.sin(x * .07) * math.sin(z * .09) * min(1, d / 20); k = 5.0; t = max(0, min(1, .5 + (h - m) / (2 * k))); return h + (m - h) * t - k * t * (1 - t)
    def flat(s, P, y, soft=3.0, more=1.2): s.level(P, y, soft, more)
    def road(s, P, w):
        """a way through (x, z[, height]) points: a height left out is the ground's, evened"""
        Q = even([p[:2] for p in P], 2.0); S = [0]; [S.append(S[-1] + math.dist(a, b)) for a, b in zip(Q, Q[1:])]; y = [s.raw(*q) for q in Q]
        for _ in range(20): y = [y[0], *[(a + 2 * b + c) / 4 for a, b, c in zip(y, y[1:], y[2:])], y[-1]]
        k, known = 0, []
        for a, b in zip([None] + P, P):
            k += a and max(1, math.ceil(math.dist(a[:2], b[:2]) / 2.0)) or 0
            if len(b) > 2: known.append((S[k], b[2] - y[k]))
        y = [v + float(np.interp(t, *zip(*known))) if known else v for v, t in zip(y, S)]; w = w / 2; s.ways.append(([(*q, v) for q, v in zip(Q, y)], w, [f(p[i] for p in Q) + e for i in (0, 1) for f, e in ((min, -w - 6), (max, w + 6))]))


class Citadel(Grounds):
    """the parts, each with what it is made of; jars, benches and posts gathered from every house and put down as one"""
    def __init__(s, key, name): super().__init__(key, name); s.kinds, s.all, s.R = {}, {}, random.Random(1250)
    def m(s, x, z): return x, z
    def add(s, nm, part, about=None, role=None): s.D.add(nm, part, about=about); s.kinds.setdefault(role, []).append(nm)
    def more(s, nm, *places): s.all.setdefault(nm, []).extend(places)
    def ground(s, H, box, cell, kinds, turf, holes, abouts):
        """the hill drawn, its kinds cut along their outlines; no ground within the plans `holes`"""
        T = Sheet(box, cell, 4); T.heights(H.f); away = np.maximum.reduce([T.inside(p) for p in holes] + [.15 - T.up(T.H)]); s.G = T.lay(s, "hill", kinds(T), turf, away, abouts)
    def ways(s, T, H, more=0): return np.maximum.reduce([w + more - T.far([[p[:2] for p in P]]) for P, w, _ in H.ways])


# ---- the circuit
def circuit(line, T, walk, ground, step=2.6):
    """a stretch's stations: (outer edge, inner edge, the walk's height, the ground outside, the ground inside, metres along); the town to its left. `walk(s, outside, inside)`"""
    P = even(line, step); E = [(b[0] - a[0], b[1] - a[1]) for a, b in zip(P, P[1:])]; N = [(e[1] / math.hypot(*e), -e[0] / math.hypot(*e)) for e in E]; out, s = [], 0
    for i, p in enumerate(P):
        a, b = N[max(0, i - 1)], N[min(i, len(N) - 1)]; k = max(.55, 1 + a[0] * b[0] + a[1] * b[1]); n = ((a[0] + b[0]) / k, (a[1] + b[1]) / k); t = T(s) if callable(T) else T; q = (p[0] + n[0] * t, p[1] + n[1] * t); s += math.dist(p, P[i - 1]) if i else 0
        go, gi = min(ground(p[0] - n[0] * u, p[1] - n[1] * u) for u in (.5, 3)), max(ground(q[0] + n[0] * u, q[1] + n[1] * u) for u in (.3, 2.5)); out.append([p, q, walk(s, go, gi), go, gi, s])
    Y = [max(c[2] - .28 * abs(c[5] - d[5]) for c in out) for d in out]                                      # (the walk never steeper than one can go)
    for _ in range(3): Y = [Y[0], *[max(b, (a + 2 * b + c) / 4) for a, b, c in zip(Y, Y[1:], Y[2:])], Y[-1]]
    return [(c[0], c[1], y, *c[3:]) for c, y in zip(out, Y)]


def wall(S, nm, C, gates=(), look=CYCLOPEAN, about=None):
    """the stations C as a wall: a face of rough blocks either side, its walk, a breastwork of boulders. `gates` [(from, to: places on its line, head: height over the ground inside)]"""
    M = Mesh(); cuts = sorted({0, len(C) - 1} | {k for g in gates for k in near(C, *g[:2])}); span = [next((g for g in gates if near(C, *g[:2])[0] == a), None) for a in cuts[:-1]]
    for a, b, g in zip(cuts, cuts[1:], span):
        cols = []
        for p, q, y, go, gi, s in C[a:b + 1]:
            dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz); f = lambda d, v: (p[0] + dx * d / L, v, p[1] + dz * d / L); lo, li = (gi + g[2],) * 2 if g else (go - 2, gi - 1.5); b_ = .0 if g else .07
            cols.append([f(-b_ * (y - v), v) for v in [lo + (y - lo) * k / 6 for k in range(6)]] + [f(0, y), f(.9, y), f(L - .5, y), f(L, y)] + [f(L, y + (li - y) * k / 3) for k in (1, 2, 3)])
        rough = [[tuple(c + (S.R.uniform(-.17, .17) if k in (1, 2, 3, 4, 5, 10, 11) and 0 < i < len(cols) - 1 else 0) for c in p) for k, p in enumerate(r)] for i, r in enumerate(cols)]; M.rings(rough, caps=not g)
    S.put(nm, M.part(walked=True), look, about, scale=1.0)
    L = even([(*c[0], c[2], *[(c[1][k] - c[0][k]) / math.dist(*c[:2]) for k in (0, 1)]) for c in C], 1.25); S.more("breastwork", *[at(x + u * .5, y - .12, z + v * .5, math.atan2(u, v) + S.R.uniform(-.12, .12)) for x, z, y, u, v in L])


def near(C, a, b): i, j = sorted(min(range(len(C)), key=lambda i: math.dist(C[i][0], p)) for p in (a, b)); return i, max(j, i + 1)


def notched(line, p, w):
    """the line with two points more, `w` apart about the place on it nearest to p: (the line, those two)"""
    def foot(a, b): L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); s = max(w / 2 + .1, min(L - w / 2 - .1, (p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1])); return [(a[0] + d[0] * (s + g), a[1] + d[1] * (s + g)) for g in (-w / 2, 0, w / 2)]
    i = min(range(len(line) - 1), key=lambda i: math.dist(p, foot(*line[i:i + 2])[1])); a, _, b = foot(*line[i:i + 2]); return line[:i + 1] + [a, b] + line[i + 1:], (a, b)


def steps_up(S, nm, C, s, way, w=1.5, look=RUBBLE, about=None):
    """a stair against the inner face from the ground to the walk at `s` metres along, climbing along the wall (`way` 1) or against it"""
    i = min(range(len(C)), key=lambda i: abs(C[i][5] - s)); y = C[i][2]; pts = [(c[1], ((c[1][0] - c[0][0]) / math.dist(*c[:2]), (c[1][1] - c[0][1]) / math.dist(*c[:2])), c[5]) for c in C[::way]]; top = C[i][5] * way; M = Mesh(); T = sorted((p[2] * way, *p[0], *p[1]) for p in pts)
    def spot(t): k = max(1, next((k for k, q in enumerate(T) if q[0] >= t), len(T) - 1)); a, b = T[k - 1], T[k]; u = (t - a[0]) / (b[0] - a[0]); return [a[j] + (b[j] - a[j]) * u for j in range(1, 5)]
    def block(t0, t1, v): a, b = spot(t0), spot(t1); q = [(c[0] + c[2] * d, c[1] + c[3] * d) for c, d in ((a, -.35), (b, -.35), (b, w), (a, w))]; M.rings([[(x, h, z) for x, z in q] for h in (min(S.G(*p) for p in q) - .6, v)])
    block(top, top + 1.5, y); t = top
    while True:
        y -= .2; x, z, u, v = spot(t - .15)
        if y < S.G(x + u * w / 2, z + v * w / 2) + .04: break
        block(t - .32, t + .02, y); t -= .3
    S.put(nm, M.part(walked=True), look, about)


def retaining(S, nm, line, t=.9, over=.35, look=RUBBLE, about=None):
    """a wall that holds a terrace: along the line, its head `over` the higher ground beside it"""
    P = even(line, 2.2); M = Mesh(); R_ = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; L = math.dist(a, b); n = ((b[1] - a[1]) / L, (a[0] - b[0]) / L); g = [S.G(p[0] + n[0] * u, p[1] + n[1] * u) for u in (-1.6, -.5, .5, 1.6)]; q = [(p[0] + n[0] * u, p[1] + n[1] * u) for u in (-t / 2, t / 2)]; R_.append([(q[0][0], min(g) - .7, q[0][1]), (q[0][0], max(g) + over, q[0][1]), (q[1][0], max(g) + over, q[1][1]), (q[1][0], min(g) - .7, q[1][1])])
    S.put(nm, M.rings(R_).part(), look, about)


# ---- houses
def solid(ops, lo, hi, grow=0.0):
    """the boxes of `ops` (put or cut, x0, x1, z0, z1, y0, y1) between two heights, what is put `grow` fuller"""
    S = Solid()
    for on, a, b, c, d, y0, y1 in ops:
        g = grow if on else -grow
        if min(hi, y1) - max(lo, y0) > .001: (S.add if on else S.cut)(a - g, b + g, c - g, d + g, max(lo, y0), min(hi, y1))
    return S


def house(S, nm, L, y, h, xs, zs, rows, doors=(), t=.7, base=.85, high={}, sky=(), look=PLASTER, roof=True, door=2.05, about=None, low=None):
    """rooms said as letters: rows of the grid xs by zs (the frame L's u, v), the same letter one room, `.` nothing, a small letter a court open to the sky. Walls `t` thick: a stone foot, a band of timber, clay and plaster over it; a flat
    roof of clay on beams. `doors` (room, room or a side n e s w, width[, height, where: 0..1, leaf]); `high` {room: height}; `sky` holes in the roof (u0, v0, u1, v1). Returns {room: (u0, v0, u1, v1)}"""
    nz, nx = len(rows), len(rows[0]); c = lambda i, j: rows[j][i] if 0 <= i < nx and 0 <= j < nz else "."; cells = [(i, j) for j in range(nz) for i in range(nx) if c(i, j) != "."]; k = t / 2; H = lambda q: high.get(q, 2.5 if q.islower() else h); foot = low or max(.8, y - min(S.G(*L(xs[i] + (xs[i + 1] - xs[i]) * a + b, zs[j] + (zs[j + 1] - zs[j]) * c_ + d)) for i, j in cells for a in (0, .5, 1) for c_ in (0, .5, 1) for b in (-1, 1) for d in (-1, 1)) + .6)
    ops = [(1, xs[i] - k, xs[i + 1] + k, zs[j] - k, zs[j + 1] + k, -foot, H(c(i, j))) for i, j in sorted(cells, key=lambda p: H(c(*p)))]; side = {"n": (0, -1), "s": (0, 1), "e": (1, 0), "w": (-1, 0)}; rooms = {}
    for i, j in cells:
        q = c(i, j); e = lambda s: k if c(i + side[s][0], j + side[s][1]) != q else -.1; b = (xs[i] + e("w"), zs[j] + e("n"), xs[i + 1] - e("e"), zs[j + 1] - e("s")); ops.append((0, b[0], b[2], b[1], b[3], -.3, 99)); o = rooms.get(q, b); rooms[q] = (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
    for a, b, w, *o in doors:
        w = max(w, 1.3); hi, where, leaf = (*o, *(door, .5, True)[len(o):]); E = [(i, j, s) for i, j in cells for s in side if c(i, j) == a and (b == s and c(i + side[s][0], j + side[s][1]) != a or b == c(i + side[s][0], j + side[s][1]) and b not in side)]
        i, j, s = E[0]; dx, dz = side[s]; n_ = [e[1 if dx else 0] for e in E if e[2] == s and e[0 if dx else 1] == (i if dx else j)]; lo_, hi_ = min(n_), max(n_) + 1; span = (zs[lo_], zs[hi_]) if dx else (xs[lo_], xs[hi_]); m = span[0] + k + w / 2 + max(0, span[1] - span[0] - 2 * k - w) * where; p = (xs[i + (dx > 0)], m) if dx else (m, zs[j + (dz > 0)]); hx, hz = (k + .1, w / 2) if dx else (w / 2, k + .1)
        ops.append((0, p[0] - hx, p[0] + hx, p[1] - hz, p[1] + hz, -.3, hi))
        if leaf: S.leaf("plain", *[(v[0], y + .05, v[1]) for v in [L(p[0] + dx * .1, p[1] + dz * .1)]][0], L.yaw + math.atan2(dx, dz), w, hi - .05, color="#6a4a2f", accent="#523822", leaves=2 if w > 1.3 else 1)
        else: S.more("door frames", *[L.at(p[0] + (f_ * (k + .05) if dx else g * (w / 2 + .05)), y + .05, p[1] + (g * (w / 2 + .05) if dx else f_ * (k + .05))) for g in (-1, 1) for f_ in (-1, 1)])
    put = lambda n, s, lk, ab=None: S.put(f"{nm} {n}", L.put(Shape(s, y)).part(walked=True), lk, ab); top = max(map(H, [c(*p) for p in cells]))
    put("foot", solid(ops, -foot, base, .05), RUBBLE, about); put("timber band", solid(ops, base - .03, base + .17, .02), TIMBER); put("walls", solid(ops, base + .14, top), look)
    put("floors", solid([(1, xs[i] - k + .04, xs[i + 1] + k - .04, zs[j] - k + .04, zs[j + 1] + k - .04, -.5, .05) for i, j in cells], -9, 9), ("stone/plaster", ["#c9bb9c", "#bcae8f", "#d4c8ac", "#a5977a"]))
    if roof:
        R = Solid(); up = [p for p in cells if c(*p).isupper()]; q = k + .32
        for i, j in up: v = H(c(i, j)); R.add(xs[i] - q, xs[i + 1] + q, zs[j] - q, zs[j + 1] + q, v - .04, v + .3)
        for i, j in up: v = H(c(i, j)); e = lambda s: q - .2 if not c(i + side[s][0], j + side[s][1]).isupper() or H(c(i + side[s][0], j + side[s][1])) != v else -q; R.cut(xs[i] - e("w"), xs[i + 1] + e("e"), zs[j] - e("n"), zs[j + 1] + e("s"), v + .2, v + .4)
        for a, b, d, e in sky: R.cut(a, d, b, e, 0, 99)
        put("roof", R, CLAY)
        for i, j in up:
            for s, (dx, dz) in side.items():
                if c(i + dx, j + dz).isupper(): continue
                a, b = (zs[j], zs[j + 1]) if dx else (xs[i], xs[i + 1]); n = max(1, round((b - a) / .62)); S.more("beam ends", *[L.at(*((xs[i + (dx > 0)] + dx * (k + .13), y + H(c(i, j)) - .2, u) if dx else (u, y + H(c(i, j)) - .2, zs[j + (dz > 0)] + dz * (k + .13))), math.atan2(dx, dz)) for u in [a + (b - a) * (g + .5) / n for g in range(n)]])
    return rooms


def Shape(s, y):
    """a Solid as a Mesh, lifted by y"""
    p = s.part(); M = Mesh(); V = p["verts"]; M.V = [(V[i], V[i + 1] + y, V[i + 2]) for i in range(0, len(V), 3)]; M.F = [tuple(p["faces"][i:i + 3]) for i in range(0, len(p["faces"]), 3)]; return M


def things(S):
    """what the houses gathered, put down"""
    R = random.Random(7); A = lambda nm: S.all.pop(nm, None); P = A("breastwork")
    for k in range(6):
        M = Mesh(); q = lambda y, e: [(sx * (.64 - e) + R.uniform(-.06, .06), y + R.uniform(-.05, .05), sz * (.45 - e) + R.uniform(-.05, .05)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; M.rings([q(0, .02), q(.3, 0), q(.95 + R.uniform(-.1, .12), .02), q(1.2 + R.uniform(-.12, .15), .12)])
        S.put(f"breastwork {k + 1}", M.part(at=P[k::6]), CYCLOPEAN, None if k else "the breastwork along the walks: boulders, about a metre (estimated: no wall's head is left)")
    for nm, part, look in (("beam ends", Mesh().box(0, 0, .15, .5, 0, .15), TIMBER), ("door frames", Mesh().box(0, 0, .1, .1, 0, 1.98), TIMBER), ("clay benches", Mesh().box(0, 0, 1.0, .42, 0, .42), WHITE), ("stools", Mesh().box(0, 0, .42, .36, .36, .42).box(-.16, 0, .05, .3, 0, .37).box(.16, 0, .05, .3, 0, .37), TIMBER),
                           ("tables", Mesh().box(0, 0, 1.3, .7, .68, .76).box(-.55, 0, .08, .55, 0, .69).box(.55, 0, .08, .55, 0, .69), TIMBER), ("beds", Mesh().box(0, 0, 1.0, 2.0, .24, .36).box(-.44, .92, .09, .09, 0, .5).box(.44, .92, .09, .09, 0, .5).box(-.44, -.92, .09, .09, 0, .4).box(.44, -.92, .09, .09, 0, .4), TIMBER),
                           ("blankets", Mesh().box(0, .1, .96, 1.6, .355, .43), "#8f3a2c"), ("jars", Mesh().lathe([(.07, 0), (.16, .16), (.2, .3), (.12, .42), (.07, .46), (.09, .52)], 10), POT), ("stirrup jars", Mesh().lathe([(.07, 0), (.17, .12), (.15, .24), (.05, .3), (.055, .36)], 10), "#c9a06a"), ("cups", Mesh().lathe([(.04, 0), (.015, .03), (.015, .1), (.07, .14), (.08, .22)], 8), "#a8432f"),
                           ("looms", Mesh().box(-.75, 0, .08, .08, 0, 1.9).box(.75, 0, .08, .08, 0, 1.9).box(0, 0, 1.6, .07, 1.82, 1.9), TIMBER), ("webs", Mesh().box(0, .05, 1.3, .03, .5, 1.84), "#b9a888"), ("hearths", Mesh().lathe([(.62, 0), (.62, .16), (.48, .18), (.46, .1)], 20), "#8a7a66"), ("embers", Mesh().lathe([(.45, .1), (.2, .16), (.02, .17)], 12), "#2c2622")):
        P = A(nm)
        if P: S.put(nm, part.part(at=P), look)
    P = A("pithoi")
    if P: S.rules.append({"parts": pithoi(S.D, "pithoi", P, 1.35, .46), "color": POT, "accent": "#94603d", "pat": "plaster"})
    assert not S.all, list(S.all)


# ---- under the ground
def tunnel(S, nm, path, w=1.4, h=2.6, look=CYCLOPEAN, about=None):
    """a passage roofed with stones leaning together: path (x, z, y of the floor), steps of some .2 wherever it falls; its walls a skin .4 thick"""
    P = [p[:2] for p in path]; N = [((b[1] - a[1]) / math.dist(a, b), -(b[0] - a[0]) / math.dist(a, b)) for a, b in zip(P, P[1:])]; R_, D = [], Mesh()
    for i, p in enumerate(path):
        a, b = N[max(0, i - 1)], N[min(i, len(N) - 1)]; k = 1 + a[0] * b[0] + a[1] * b[1]; n = ((a[0] + b[0]) / k, (a[1] + b[1]) / k); R_.append([(p[0] + n[0] * u, p[2] + v, p[1] + n[1] * u) for u, v in ((-w / 2, -.5), (-w / 2, h * .62), (0, h), (w / 2, h * .62), (w / 2, -.5), (w / 2 + .4, -.5), (w / 2 + .4, h * .62 + .2), (0, h + .5), (-w / 2 - .4, h * .62 + .2), (-w / 2 - .4, -.5))])
    S.put(nm, Mesh().rings(R_, caps=False).part(), look, about)
    for a, b, n in zip(path, path[1:], N):
        L = math.dist(a[:2], b[:2]); c = max(1, round(abs(b[2] - a[2]) / .2)); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); q = lambda s, u: (a[0] + d[0] * s + n[0] * u, a[1] + d[1] * s + n[1] * u)
        for k in range(c): v = a[2] + (b[2] - a[2]) * (k + 1) / c if b[2] < a[2] else a[2]; D.rings([[(*q(s, u)[:1], y, q(s, u)[1]) for s, u in ((L * k / c - (.7 if not k else .02), -w / 2 - .1), (L * (k + 1) / c, -w / 2 - .1), (L * (k + 1) / c, w / 2 + .1), (L * k / c - (.7 if not k else .02), w / 2 + .1))] for y in (v - .6, v - .004 * (k == 0))])
    S.put(nm + " steps", D.part(walked=True), RUBBLE)


class Tomb:
    """a beehive tomb: a round vault of stepping courses under a mound, a door with a relieving triangle, a way in cut in the slope (the dromos). `hill` shapes the land, `hole` is the dromos' plan, `build` the masonry"""
    def __init__(s, nm, x, z, yaw, R, H, y, mouth, DL, DW, door, deep, look, crown=None, halves=False, about=None): s.__dict__.update(locals()); s.L = Local(x, z, yaw); s.zf = R + deep; s.crown = crown or y + H + 1.2
    def mound(s, x, z): r = math.hypot(x - s.x, z - s.z); return s.crown - 11 * (r / 21) ** 2 if r < 34 else -99
    def hole(s): return s.L.rect(-s.DW / 2 - .5, s.zf - .25, s.DW / 2 + .5, s.zf + s.DL)
    def level(s, H): u = s.DW / 2 + 1; H.flat(s.L.rect(-u, s.zf + s.DL - .4, u, s.zf + s.DL + 3), s.mouth, 7, .5); H.road([s.L(0, s.zf + s.DL), s.L(0, s.zf + s.DL + 5)], s.DW)
    def build(s, S):
        from passage_tombs import corbel
        L, R, y, zf, (dw, dh) = s.L, s.R, s.y, s.zf, (s.door[0] / 2, s.door[1]); n = 30; cur = lambda v: R * (1 - (max(0, v) / (s.H + .35)) ** 2.05) ** .62; ys = sorted({r4(s.H * k / n) for k in range(n + 1) if abs(s.H * k / n - dh) > .15} | {dh}); ad = math.asin(dw / R); zd = R * math.cos(ad)
        V = corbel([(a, b, cur(a)) for a, b in zip(ys, ys[1:])], lambda a, v: v < dh and min(a, 2 * PI - a) < ad * 1.02, 2 * round(PI / ad)); S.put(s.nm + " vault", V.part(at=[L.at(0, y, 0)]), s.look, s.about); S.put(s.nm + " floor", Mesh().lathe([(R + .1, -.4), (R + .1, 0)], 40).part(at=[L.at(0, y, 0)], walked=True), CLAY)
        S.D.add(s.nm + " inside", {"type": "interior", "plan": {"sides": 24, "radius": r4(R)}, "height": r4(s.H * .8), "at": [L.at(0, y, 0)]})
        F = Mesh(); fw = s.DW / 2 + .6; top = dh + 1.0 + 2.6 + .9; b = lambda M, u0, u1, v0, v1, a, c: M.box((u0 + u1) / 2, (v0 + v1) / 2, u1 - u0, v1 - v0, y + a, y + c)
        for g in (-1, 1): b(F, *sorted((g * dw, g * fw)), zd - .05, zf, -.5, dh); F.plate([(g * fw, y + dh + 1.0), (g * (dw + .05), y + dh + 1.0), (0, y + dh + 3.5), (0, y + top), (g * fw, y + top)], zf - 1.2, zf - .02)
        S.put(s.nm + " front", F.part(at=[L.at(0, 0, 0)]), s.look); S.put(s.nm + " lintel", b(Mesh(), -fw + .05, fw - .05, zd - .05, zf + .04, dh, dh + 1.02).part(at=[L.at(0, 0, 0)]), CONGLOMERATE); S.put(s.nm + " triangle", b(Mesh(), -dw - .1, dw + .1, zf - 1.0, zf - .4, dh + 1.0, dh + 3.6).part(at=[L.at(0, 0, 0)]), ("stone/plaster", ["#a8665a", "#985a4e", "#b67568", "#7f463c"]))
        b2 = Mesh(); b2.rings([[(u, v, w) for u, w in ((-dw - .2, zd - .4), (dw + .2, zd - .4), (dw + .2, zf), (-dw - .2, zf))] for v in (y - .4, y - .003)]); m = s.mouth - y; E = even([(zf - .05, 0, 0), (zf + s.DL + .6, 0, m)], 3); b2.rings([[(-s.DW / 2 - .1, y + h - .5, v), (s.DW / 2 + .1, y + h - .5, v), (s.DW / 2 + .1, y + h, v), (-s.DW / 2 - .1, y + h, v)] for v, _, h in E]); S.put(s.nm + " way in", b2.part(at=[L.at(0, 0, 0)], walked=True), CLAY)
        D = Mesh()
        for g in (-1, 1):
            Q = []
            for v, _, h in even([(zf - .3, 0, 0), (zf + s.DL, 0, m)], 2.2): a, c = g * s.DW / 2, g * (s.DW / 2 + 1.3); t = max(y + h + .35, max(S.G(*L(w, v)) for w in (a, c, c + g)) + .3); Q.append([(a, y + h - .6, v), (a, t, v), (c, t, v), (c, y + h - .6, v)])
            D.rings(Q)
        S.put(s.nm + " dromos walls", D.part(at=[L.at(0, 0, 0)]), s.look)
        if s.halves: S.put(s.nm + " half columns", Mesh().lathe([(.3, .0), (.3, .14), (.2, .16)] + [(.2 + .05 * k / 4, .2 + (dh - .3) * k / 4) for k in range(5)] + [(.36, dh + .05), (.36, dh + .3), (.02, dh + .32)], 13).part(at=[L.at(g * (dw + .42), y, zf + .06) for g in (-1, 1)]), ("stone/marble", ["#8d9a84", "#7d8a75", "#a0ac97", "#66725f"]))


# ---- what is painted
def horse(x, y, k, coat):
    """a horse of a fresco, walking right, and the man who leads it"""
    o = dict(stroke=DARK, line=.01); leg = lambda a, b: _sp([(a, -.1), (b, -.34), (b + .02, -.52)], stroke=coat, line=.055, closed=False)
    L = [leg(-.34, -.42), leg(-.26, -.2), leg(.24, .34), leg(.3, .22), _sp([(-.42, .02), (-.2, .13), (.16, .1), (.34, .16), (.46, .42), (.6, .46), (.76, .3), (.72, .24), (.56, .3), (.46, .06), (.3, -.14), (-.1, -.12), (-.38, -.14)], fill=coat, **o), _sp([(.3, .2), (.4, .46), (.5, .5), (.4, .28)], fill=DARK), _sp([(-.42, .0), (-.56, -.1), (-.54, -.36), (-.48, -.1)], fill=DARK)]
    man = [_sp([(.96, -.1), (.92, -.52)], stroke=SKIN, line=.06, closed=False), _sp([(1.02, -.1), (1.12, -.52)], stroke=SKIN, line=.06, closed=False), {"shape": "points", "points": [[.88, .24], [1.1, .24], [1.16, -.16], [.84, -.16]], "fill": CREAM, "stroke": DARK, "line": .01}, {"shape": "circle", "r": .075, "fill": SKIN, "at": [1.0, .36]}, _sp([(.9, .36), (.96, .46), (1.06, .46), (1.02, .39), (.93, .28)], fill=DARK), _sp([(.96, .18), (.84, .12), (.7, .26)], stroke=SKIN, line=.045, closed=False)]
    return {"layers": L + man, "at": [x, y], "scale": [k, k]}


def lady(x, y, robe, sword=None):
    """a goddess of the shrine: a long robe, a cloak, black hair; a sword or a staff before her"""
    r = lambda *p: [[x + a, y + b] for a, b in p]
    L = [{"shape": "points", "points": r((-.14, -.1), (.14, -.1), (.24, -.8), (-.24, -.8)), "fill": robe, "stroke": DARK, "line": .01}, *[{"shape": "rect", "w": .4, "h": .03, "fill": c, "at": [x, y - .8 + .1 * k]} for k, c in enumerate((DARK, YEL, BLUE))], _sp([(x - .17, y - .1), (x - .15, y + .24), (x + .15, y + .24), (x + .17, y - .1)], fill=CREAM, stroke=DARK, line=.01), {"shape": "circle", "r": .09, "fill": CREAM, "stroke": DARK, "line": .008, "at": [x, y + .38]}, _sp([(x + .02, y + .5), (x - .12, y + .42), (x - .16, y + .1), (x - .08, y + .28), (x - .02, y + .42)], fill=DARK), _sp([(x + .1, y + .18), (x + .26, y + .04), (x + .4, y + .14)], stroke=CREAM, line=.05, closed=False)]
    return L + [{"shape": "rect", "w": .05, "h": 1.0 if sword else 1.35, "fill": "#8f9aa0" if sword else OCHRE, "at": [x + .42, y - .2 if sword else y - .1]}, *([{"shape": "rect", "w": .2, "h": .04, "fill": YEL, "at": [x + .42, y + .2]}] if sword else [])]


def patterns():
    """the walls' stone, the megaron's floor and friezes, the fresco of the cult room"""
    add_patterns("stone", {"cyclopean": {"size": [6.4, 4.8], "palette": "mycenae-limestone", "ground": 3, "res": 1024, "_about": "CYCLOPEAN MASONRY (Mycenae, Tiryns): great boulders of limestone hardly worked, laid in rough courses, small stones and clay in the gaps (slots: the stone, its shade, its light, the gaps)",
        "layers": [{"kind": "shards", "n": [9, 7], "jitter": .9, "gap": .05, "round": .06, "fills": [1, 2, 3, 1], "vary": .1, "seed": 9, "bed": {"w": .05, "fill": 3}}, {"kind": "shards", "n": [5, 5], "jitter": .55, "gap": .1, "round": .16, "fills": [0, 1, 2, 0], "vary": .1, "seed": 23}, {"field": "cloud", "colors": [1, 2], "freq": 5, "amount": .8, "alpha": .28}, {"field": "speckle", "colors": [1, 3], "grain": .014, "amount": .4, "alpha": .22}]}})
    z = lambda c, k: {"shape": "points", "points": [[-.3, -.12 * k], [-.15, .12 * k], [0, -.12 * k], [.15, .12 * k], [.3, -.12 * k], [.3, -.05 * k], [.15, .2 * k], [0, -.04 * k], [-.15, .2 * k], [-.3, -.05 * k]], "fill": c}
    fl = [{"shape": "rect", "w": 2.4, "h": 2.4, "fill": "#d8c9a8"}]
    for i, (x, y) in enumerate(((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))): fl += [{"shape": "rect", "w": 1.1, "h": 1.1, "fill": ("#c8a25c", "#5f7f95", "#b0503c", "#d2b878")[i], "at": [x, y]}] + [{"layers": [z((CREAM, DARK, "#8f3a2c")[(i + k) % 3], .8)], "at": [x, y - .36 + .34 * k], "scale": [1.5, 1]} for k in range(3)]
    fr = [{"shape": "rect", "w": 6.4, "h": 1.8, "fill": "#7f9db0"}, _sp([(-3.3, -.9, 1), (-3.3, -.34), (-2, -.5), (-.4, -.32), (1.2, -.52), (2.6, -.36), (3.3, -.34), (3.3, -.9, 1)], fill=OCHRE), *[horse(x, .08, .95, c) for x, c in ((-2.5, "#b0503c"), (-.4, "#e6dcc2"), (1.7, "#8a5a3a"))], *[{"shape": "rect", "w": 6.4, "h": h, "fill": c, "at": [0, y]} for h, c, y in ((.1, DARK, .85), (.08, RED, .76), (.1, DARK, -.85), (.08, CREAM, -.76))]]
    go = [{"shape": "rect", "w": 2.8, "h": 2.0, "fill": "#a9c0c8"}, {"shape": "rect", "w": 2.8, "h": .16, "fill": RED, "at": [0, -.92]}, *[{"shape": "circle", "r": .055, "fill": c, "at": [[-1.2 + .3 * k + d, -.92] for k in range(9)]} for c, d in ((CREAM, 0), (YEL, .15))], *[{"shape": "rect", "w": .16, "h": 1.7, "fill": c, "at": [x, .06]} for x in (-1.3, 1.3) for c in (OCHRE,)], *lady(-.62, .1, "#b0503c", True), *lady(.52, .1, "#d0a94e"), *[_sp([(x, -.3), (x + .05, .0), (x + .0, .12)], stroke=DARK, line=.035, closed=False) for x in (.06, .16)], {"shape": "rect", "w": 2.8, "h": .12, "fill": DARK, "at": [0, .94]}]
    add_patterns("painted", {"mycenae floor": {"size": [2.4, 2.4], "palette": "knossos-ochre", "res": 1024, "_about": "the painted plaster floor of the megaron at Mycenae: squares of blue, yellow and red filled with zigzags", "layers": fl}, "mycenae horses": {"size": [6.4, 1.8], "palette": "knossos-ochre", "res": 2048, "_about": "a frieze after the megaron's fragments: horses led by grooms before a battle", "layers": fr},
        "mycenae goddesses": {"size": [2.8, 2.0], "repeat": False, "palette": "knossos-ochre", "res": 1024, "_about": "the fresco of the cult centre: two goddesses face to face, one with a great sword, one with a staff, two small dark men between them", "layers": go}})


if __name__ == "__main__" and sys.argv[1:] == ["patterns"]: patterns()
