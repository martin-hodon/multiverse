"""ancient.py -- WHAT AN EXCAVATED PLACE IS SET OUT WITH (2027-01-01; tenochtitlan, mohenjo_daro, catalhoyuk, moche, cahokia,
egypt_tombs, fire_temple, roman_fort, roman_frontier): castlekit's Keep with the small pieces these sites share.

    K = Place(Doc())                       # x east, z south
    T = K.turned(X, Z, yaw)                # the same building book, its plan frame turned (+z of the frame to the yaw)
    K.paint("red", "#a8321f", "#8a2718")   # a role drawn in a plain colour; K.rules(...) puts those first
"""
import math
from castlekit import Keep, PI, Q, R2, ngon  # noqa: F401
from kit import FLAT, r4, op
from meshkit import Mesh, Solid


# a figure's shapes on a pattern's tile (docs/patterns.md): a bar, a disc, an outline, a stroke
def R(w, h, x, y, f, rot=0): return {"shape": "rect", "w": w, "h": h, "at": [r4(x), r4(y)], "fill": f, **({"rot": rot} if rot else {})}
def C(r, x, y, f): return {"shape": "circle", "r": r, "at": [r4(x), r4(y)], "fill": f}
def P(f, *pts): return {"shape": "points", "points": [[r4(a), r4(b)] for a, b in pts], "fill": f}
def L(f, w, *pts): return {"shape": "spline", "points": [[r4(a), r4(b)] for a, b in pts], "closed": False, "stroke": f, "line": w}


class Place(Keep):
    paints = None

    def turned(self, X, Z, yaw):
        c, s = math.cos(yaw), math.sin(yaw); T = Place(self.D, lambda u, v: (X + u * c + v * s, Z - u * s + v * c))
        T.doors, T.roles, T.yaw, T.paints = self.doors, self.roles, yaw, self.paints; return T

    yaw = 0.0

    def at(self, x, y, z, yaw=0.0): a, b = self.m(x, z); return [r4(a), r4(y), r4(b), r4(yaw + self.yaw)]

    def blocks(self, name, w, l, h, places, about=None, role="stone", **kw):
        """blocks w (x) by l (z) by h, each place (x, y, z[, yaw]) its foot's middle"""
        return self.add(name, {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": [self.at(*p) for p in places], **kw}, about, role)

    def rounds(self, name, r, h, places, about=None, role="stone", sides=12, **kw):
        return self.add(name, {"type": "column", "radius": r4(r), "height": r4(h), "sides": sides, "at": [self.at(*p) for p in places], **kw}, about, role)

    def mesh(self, name, M, places=((0, 0, 0),), about=None, role="stone", **kw):
        return self.add(name, M.part(at=[self.at(*p) for p in places], **kw), about, role)

    def ground(self, name, rect, about=None, role="earth", top=.08, holes=(), cut=24.0, foot=-.3):
        """a trodden or paved ground, its top at `top`, in slabs no longer than `cut`"""
        from kit import split, tiles
        by = {}
        for a, b, c, d in split(tiles(*rect, list(holes)), cut): by.setdefault((r4(c - a), r4(d - b)), []).append(((a + c) / 2, foot, (b + d) / 2))
        for k, ((w, l), at) in enumerate(sorted(by.items())): self.blocks(name + (f" {k + 1}" if k else ""), w, l, top - foot, at, about if not k else None, role, walked=True)

    def house(self, name, rect, y, h, t, doors=(), wins=(), role="stone", about=None, roles=None):
        """four walls on the inside of a rectangle (x0, z0, x1, z1): doors [(side, at, w, h)], wins [(side, at, w, sill, top)]; side 0 south, 1 east, 2 north,
        3 west, `at` the place along x (z) itself; `roles` sides of another finish"""
        x0, z0, x1, z1 = rect; i = t / 2
        L = [((x0, z1 - i), (x1, z1 - i)), ((x1 - i, z1 - t), (x1 - i, z0 + t)), ((x1, z0 + i), (x0, z0 + i)), ((x0 + i, z0 + t), (x0 + i, z1 - t))]
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        u = lambda s, v: (v - mx, mz - v, mx - v, v - mz)[s]
        for s, (a, b) in enumerate(L):
            ops = [op(u(s, v), w, 0, hh, FLAT, glass=False) for q, v, w, hh in doors if q == s] + [op(u(s, v), w, lo, hi, FLAT, glass=False) for q, v, w, lo, hi in wins if q == s]
            self.wall(f"{name} wall {s + 1}", a, b, t, y, y + h, ops, about if not s else None, (roles or {}).get(s, role))

    def leaf(self, rect, t, side, v, y, w, h, style="tower", leaves=1):
        """the door's leaf in a `house` wall"""
        x0, z0, x1, z1 = rect; i = t / 2; mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        a, b = [((x0, z1 - i), (x1, z1 - i)), ((x1 - i, z1), (x1 - i, z0)), ((x1, z0 + i), (x0, z0 + i)), ((x0 + i, z0), (x0 + i, z1))][side]
        self.door(a, b, (v - mx, mz - v, mx - v, v - mz)[side], y, w, h, style, leaves)

    def fire(self, name, *places, r=.3, h=.5):
        self.D.add(name, {"type": "marker", "role": "fire", "at": [self.at(*p) for p in places], "data": {"r": r, "h": h}})

    def spots(self, name, *places, **data):
        """places for people: (x, y, z, yaw)"""
        self.D.add(name, {"type": "marker", "role": "spot", "at": [self.at(*p) for p in places], "data": data})

    def room(self, name, rect, y, h):
        """a space inside (finish.js: what is in and what is out)"""
        x0, z0, x1, z1 = rect; self.D.add(name, {"type": "interior", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "height": r4(h), "at": [self.at((x0 + x1) / 2, y, (z0 + z1) / 2)]})

    def thing(self, name, path, *places, **kw):
        """items: each place (x, y, z[, yaw]), turned with the frame"""
        return self.D.add(name, {"type": "item", "item": path, "at": [self.at(*p) for p in places], **kw})

    def ladder(self, name, foot, toward, y0, y1, w=.62, rise=.235, run=.22, role="timber"):
        """a steep ladder-stair from `foot` toward a place"""
        L = math.dist(foot, toward); d = ((toward[0] - foot[0]) / L, (toward[1] - foot[1]) / L)
        self.flight(name, foot, (foot[0] + d[0] * 9, foot[1] + d[1] * 9), w, y0, y1, run=run, rise=rise, role=role, steep=True, soffit=.1, railing=False)

    def paint(self, role, color, accent=None, pat="plaster"):
        if self.paints is None: self.paints = {}
        self.paints[role] = {"color": color, "accent": accent or color, "pat": pat}

    def rules(self, *rest):
        """the painted roles' rules, then [(role or parts, pattern, palette, extra)], then plain dicts as they are"""
        out = [{"parts": self.roles[r], **p} for r, p in (self.paints or {}).items() if self.roles.get(r)]
        for q in rest:
            if isinstance(q, dict): out.append(q); continue
            parts, pat, pal, *ex = q; parts = self.roles.get(parts, []) if isinstance(parts, str) else parts
            if parts: out.append({"parts": parts, "pattern": pat, "palette": pal, **(ex[0] if ex else {})})
        return out


def skull(M, x, y, z, s=1.0, face=True):
    """a skull, its chin at y, looking to +z (about .2 m tall)"""
    R = [(.0, .035, .05, .05), (.055, .05, .07, .045), (.07, .068, .085, 0), (.15, .08, .1, -.015), (.205, .05, .065, -.02)]
    M.rings([[(x + s * a * u, y + s * h, z + s * (c + b * v)) for u, v in ((-.7, -1), (.7, -1), (1, 0), (.6, 1), (-.6, 1), (-1, 0))] for h, a, b, c in R])
    return M


def sockets(M, x, y, z, s=1.0):
    """its eyes and nose, for a dark part"""
    for u, h, w in ((-.035, .115, .038), (.035, .115, .038), (0, .08, .022)):
        q = [(x + s * (u - w / 2), y + s * h), (x + s * (u + w / 2), y + s * h), (x + s * (u + w / 2), y + s * (h + w)), (x + s * (u - w / 2), y + s * (h + w))]
        M.rings([[(a, b, z + s * d) for a, b in q] for d in (.02, .094)])
    return M


class Blockwork(Solid):
    """walls square to one another as one closed mesh: a wall on its middle line, doors and windows cut through"""
    def line(self, a, b, t, y0, y1):
        h = t / 2; self.add(min(a[0], b[0]) - h, max(a[0], b[0]) + h, min(a[1], b[1]) - h, max(a[1], b[1]) + h, y0, y1)

    def way(self, x, z, w, y0, y1, along="x", t=1.0):
        """an opening w wide through a wall running `along` x or z"""
        a, b = (w / 2, t) if along == "x" else (t, w / 2); self.cut(x - a, x + a, z - b, z + b, y0, y1)


def cells(K, name, xs, zs, tops, t=.5, y0=0.0, doors=(), wins=(), wells=(), slab=.28, parapet=.55, role="brick", floor="roof", about=None, sink=.3):
    """A HOUSE OF SQUARE ROOMS round its court, one solid: the walls stand on the lines xs and zs (their middles); tops[j][i] the heights of room (i, j)'s floors over
    it, lowest first -- [3.3] a room with a flat roof, [3.3, 6.3] with another on it, [] a court open to the sky, None no part of the house. doors: (x, z, width, y, height, along);
    wins the same; wells: (level, x0, z0, x1, z1) left open in a floor (0 the lowest). A wall goes up to the higher of its two rooms, and a parapet over that where they differ"""
    S = Blockwork(); nx, nz = len(xs) - 1, len(zs) - 1
    top = lambda i, j: (tops[j][i][-1] if tops[j][i] else 0.0) if 0 <= i < nx and 0 <= j < nz and tops[j][i] is not None else -1.0
    def edge(a, b, p, q):
        if p < 0 and q < 0: return
        h = max(p, q); h = 2.2 if h <= 0 else h + (parapet if abs(p - q) > .05 else -slab)
        S.line(a, b, t, y0 - sink, y0 + h)
    lo = []
    for i in range(nx + 1):
        for j in range(nz): lo.append((max(top(i - 1, j), top(i, j)), (xs[i], zs[j]), (xs[i], zs[j + 1]), top(i - 1, j), top(i, j)))
    for j in range(nz + 1):
        for i in range(nx): lo.append((max(top(i, j - 1), top(i, j)), (xs[i], zs[j]), (xs[i + 1], zs[j]), top(i, j - 1), top(i, j)))
    for _, *e in sorted(lo, key=lambda e: e[0]): edge(*e)
    for x, z, w, y, h, along in [*doors, *wins]: S.way(x, z, w, y0 + y, y0 + y + h, along, t)
    K.add(name, S.part(), about, role)
    k = 0; by = {}
    for j in range(nz):
        for i in range(nx):
            e = [t / 2 if h == top(i, j) else .06 - t / 2 for h in (top(i - 1, j), top(i, j - 1), top(i + 1, j), top(i, j + 1))]   # (a roof runs on over the wall to a neighbour as high)
            for l, h in enumerate(tops[j][i] or ()):
                o = e if h == top(i, j) else [.06 - t / 2] * 4; by.setdefault((l, h), []).append((xs[i] - o[0], zs[j] - o[1], xs[i + 1] + o[2], zs[j + 1] + o[3]))
            if tops[j][i]: k += 1; K.room(f"{name} room {k}", (xs[i] + t / 2, zs[j] + t / 2, xs[i + 1] - t / 2, zs[j + 1] - t / 2), y0, tops[j][i][-1] - slab - .02)
    for n, ((l, h), rects) in enumerate(sorted(by.items())):
        F = Solid()
        for a, b, c, d in rects: F.add(a, c, b, d, y0 + h - slab, y0 + h)
        for q, a, b, c, d in wells:
            if q == l: F.cut(a, c, b, d, y0 + h - 1, y0 + h + 1)
        K.add(f"{name} floor {n + 1}", F.part(walked=True), None, floor)
