"""around.py -- WHAT LIES ROUND A RUIN OR AN OLD STONE TODAY (2027-01-01), on ruinkit.py's walls and rooms, for any Site or Hall: grown trees and bushes on ground that rises and falls, paths worn in the
grass, field walls, rope and wire fences, heaps of fallen blocks and drums, rows of columns' feet, basins with water.
    W = Around(S, f)                  f(x, z) the ground's height (0 if none); every piece remembers its finish in W.looks
    W.trees("pines", "pine", 9, W.strew(20, (-40, -40, 40, 40), keep=lambda x, z: ...))
Used by megalith_west.py, greek_hexastyle.py, nile_kush.py, roman_far.py."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ruinkit import Ruin, lines
from kit import r4, at
from meshkit import Mesh
from monument import box, rails
from setting import ribbon
T2 = 2 * math.pi
EARTH = {"pattern": "stone/sand", "palette": ["#b59a74", "#a78b65", "#c4aa85", "#8d7350"], "moss": False}; WOOD = {"color": "#8b7558", "accent": "#6d5a42", "pat": "wood", "moss": False}


class Around(Ruin):
    def __init__(s, S, f=None, seed=1): s.D, s.key, s.name, s.f, s.R, s.looks, s.flat = S.D, S.key, S.name, f or (lambda x, z: 0.0), random.Random(seed), [], f is None
    def A(s, nm, d, about=None): s.D.add(nm, d, about)
    def look(s, names, **rule): s.looks.append({"parts": list(names), **rule})
    def strew(s, n, area, keep=lambda x, z: True, gap=4.0):
        """n places at random in the rectangle (x0, z0, x1, z1) where `keep`, no two nearer than `gap`"""
        P = []
        for _ in range(n * 40):
            p = (s.R.uniform(area[0], area[2]), s.R.uniform(area[1], area[3]))
            if len(P) < n and keep(*p) and all(math.dist(p, q) > gap for q in P): P.append(p)
        return P
    # ---- what grows
    def trees(s, nm, species, h, pts, about=None):
        """grown trees of a species, three heights of them"""
        for k, q in enumerate((1.0, .8, 1.15)):
            P = pts[k::3]
            if P: s.A(nm if not k else f"{nm} {k + 1}", {"type": "marker", "role": "plant", "at": [at(x, s.f(x, z) - .05, z, (i * 2.4 + k) % T2) for i, (x, z) in enumerate(P)], "data": {"kind": "tree", "species": species, "height": r4(h * q), "seed": [1 + (i + k) % 7 for i in range(len(P))]}}, about=about if not k else None)
    def bushes(s, nm, pts, h=1.0, about=None):
        if pts: s.A(nm, {"type": "marker", "role": "plant", "at": [at(x, s.f(x, z) - .05, z, (k * 2.4) % T2) for k, (x, z) in enumerate(pts)], "data": {"kind": "bush", "height": h}}, about=about)
    # ---- ways
    def drape(s, P, step=1.5):
        """the way P in steps, for laying on uneven ground"""
        R = []
        for a, b in zip(P, P[1:]): n = max(1, round(math.dist(a, b) / step)); R += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        return R + [P[-1]]
    def path(s, nm, P, w=1.8, look=EARTH, about=None, lift=.08, step=1.5):
        """a way laid on the ground through the points P"""
        Q = s.drape(P, step) if not s.flat else P; M = Mesh(); from_ = lambda i: (Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]); rg = []
        for i, (x, z) in enumerate(Q): a, b = from_(i); l = math.dist(a, b) or 1; u = (-(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2); L, R = (x + u[0], z + u[1]), (x - u[0], z - u[1]); rg.append([(L[0], s.f(*L) - .4, L[1]), (L[0], s.f(*L) + lift, L[1]), (R[0], s.f(*R) + lift, R[1]), (R[0], s.f(*R) - .4, R[1])])
        M.rings(rg); s.A(nm, M.part(at=[at(0, 0, 0)], walked=True), about); s.look([nm], **look)
    def slabs(s, nm, areas, y, tones, size=(.85, .9, 1.7), turn=0.0, gap=.045, about=None, pattern="stone/granite"):
        """a street's great slabs laid one by one in rows at an angle, unequal, open joints between: `areas` [(x0, z0, x1, z1)], what lies between them
        staying open (wheel ruts); `size` a row's depth, the slabs' least and greatest length; `tones` the stone's colours, a part of each"""
        c, sn = math.cos(turn), math.sin(turn); M = [Mesh() for _ in tones]; X = [v for a in areas for v in (a[0], a[2])]; Z = [v for a in areas for v in (a[1], a[3])]; cx, cz = (min(X) + max(X)) / 2, (min(Z) + max(Z)) / 2; R = math.hypot(max(X) - cx, max(Z) - cz) + 2; d = size[0]
        def clip(P, ax, k, sg):
            o = []
            for a, b in zip(P, P[1:] + P[:1]):
                u, v = sg * (a[ax] - k), sg * (b[ax] - k)
                if u >= 0: o.append(a)
                if u * v < 0: t = u / (u - v); o.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            return o
        for i in range(-int(R / d), int(R / d) + 1):
            u = -R - s.R.random()
            while u < R:
                w = s.R.uniform(*size[1:]); q = [(cx + a * c - b * sn, cz + a * sn + b * c) for a, b in ((u, i * d), (u + w - gap, i * d), (u + w - gap, (i + 1) * d - gap), (u, (i + 1) * d - gap))]; u += w; h = y + s.R.uniform(-.012, .012); m = s.R.choice(M)
                for x0, z0, x1, z1 in areas:
                    P = q
                    for cut in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)): P = clip(P, *cut) if P else P
                    P = [p for p, n in zip(P, P[1:] + P[:1]) if math.dist(p, n) > .01]
                    if len(P) < 3 or abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) < .12: continue
                    gx, gz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); m.rings([[(x + (gx - x) * e, yy, z + (gz - z) * e) for x, z in P] for e, yy in ((0, y - .12), (0, h - .018), (.035, h))])
        for k, (m, col) in enumerate(zip(M, tones)): s.A(f"{nm} {k + 1}", m.part(at=[at(0, 0, 0)], walked=True), about if not k else None); s.look([f"{nm} {k + 1}"], pattern=pattern, palette=col, moss=False)
    # ---- what bounds it
    def rope(s, nm, ways, h=.8, every=2.2, about=None, color="#6f6250", bars=None, r=.014):
        """posts with a rope (or wires: `bars` their heights) from one to the next"""
        B, pts = [], []; bars = bars or (h - .08,)
        for P in ways:
            Q = s.drape(P, every); pts += Q[:-1] if Q[0] == Q[-1] else Q; B += [[a[0], s.f(*a) + y, a[1], b[0], s.f(*b) + y, b[1]] for a, b in zip(Q, Q[1:]) for y in bars]
        s.A(nm, {"type": "column", "radius": .045, "height": r4(h + .25), "sides": 8, "at": [at(x, s.f(x, z) - .25, z) for x, z in pts]}, about); s.A(f"{nm} ropes", rails(B, r)); s.look([nm], **WOOD); s.look([f"{nm} ropes"], color=color, accent="#55493a", pat="plain", moss=False)
    def field_wall(s, nm, ways, h=1.1, t=.6, look=None, about=None):
        """a wall of dry field stones, uneven along its head"""
        M = Mesh()
        for P in ways:
            Q = s.drape(P, 1.4); rg = []
            for i, (x, z) in enumerate(Q): a, b = Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)]; l = math.dist(a, b) or 1; u = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); H = h * s.R.uniform(.88, 1.06); y = s.f(x, z); rg.append([(x + u[0] * q, y + v, z + u[1] * q) for q, v in ((t / 2, -.2), (t * .34, H), (-t * .34, H), (-t / 2, -.2))])
            M.rings(rg)
        s.A(nm, M.part(at=[at(0, 0, 0)]), about); s.look([nm], **(look or {"pattern": "stone/field rubble", "palette": ["#9a978d", "#85827a", "#aeaba1", "#6b6962"], "scale": .7}))
    # ---- what has fallen
    def heap(s, nm, n, area, size=(1.6, 1.1, .9), high=2.5, drums=None, about=None, look=None):
        """a heap of tumbled blocks (and column drums (how many, radius, length)) over an oval, higher in its middle"""
        x0, z0, x1, z1 = area; cx, cz, a, b = (x0 + x1) / 2, (z0 + z1) / 2, (x1 - x0) / 2, (z1 - z0) / 2; M = Mesh(); names = [nm]
        def spot(): r, q = math.sqrt(s.R.random()), s.R.uniform(0, T2); x, z = cx + a * r * math.sin(q), cz + b * r * math.cos(q); return x, z, high * max(0, 1 - r) ** .8
        def lay(M, half, n_, round_=0):
            for _ in range(n_):
                x, z, top = spot(); tilt = s.R.uniform(-.5, .5); c, k = math.cos(tilt), math.sin(tilt); yaw = s.R.uniform(0, T2); u, v = math.cos(yaw), math.sin(yaw); q = s.R.uniform(.75, 1.2); X, Y, Z = (h_ * q for h_ in half); y = s.f(x, z) + s.R.uniform(0, 1) * top + Y * .55
                put = lambda p: (lambda e, g: (x + e * u + p[2] * v, max(s.f(x, z) - .1, y + g), z - e * v + p[2] * u))(p[0] * c - p[1] * k, p[0] * k + p[1] * c)
                M.rings([[put((e, Y * math.sin(T2 * i / round_), Y * math.cos(T2 * i / round_))) for i in range(round_)] for e in (-X, X)] if round_ else [[put((e, y_, z_)) for y_, z_ in ((-Y, -Z), (Y, -Z), (Y, Z), (-Y, Z))] for e in (-X, X)])
        lay(M, [e / 2 for e in size], n); s.A(nm, M.part(at=[at(0, 0, 0)]), about)
        if drums: D = Mesh(); lay(D, (drums[2] / 2, drums[1], drums[1]), drums[0], 16); s.A(f"{nm} drums", D.part(at=[at(0, 0, 0)])); names.append(f"{nm} drums")
        if look: s.look(names, **look)
    def feet(s, nm, pts, r=.35, h=(.5, 1.4), look=None, about=None, sides=16):
        """columns broken off at all heights"""
        for k in range(3):
            P = pts[k::3]
            if P: s.A(f"{nm} {k + 1}", {"type": "column", "radius": r4(r), "height": r4(h[0] + (h[1] - h[0]) * (0, .45, 1)[k]), "sides": sides, "at": [at(x, s.f(x, z) - .05, z) for x, z in P]}, about if not k else None); look and s.look([f"{nm} {k + 1}"], **look)
    def water(s, nm, P, y): s.A(nm, {"type": "marker", "role": "flow", "at": [at(0, y, 0)], "data": {"kind": "basin", "pts": [r4(c) for p in P for c in p]}})
