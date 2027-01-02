"""mapped.py -- A HOUSE'S GROUNDS AS THEY ARE MAPPED (2027-01-01): OpenStreetMap's beds, lawns, hedges, walks, pools, trees and walls in a house's own frame, laid with garden.py's pieces.

    G = Ground("villandry-ground", "45880", 1, (0, 2)); K.grounds(G, clip=box((-40, 190, -260, 60)), y=lambda p: 2.2 if ... else .05)

The frame: the smallest rectangle round the feature whose id ends in `tail`, turned by `turn` quarters, then moved by `off`. What lies on something else is laid a little higher than it."""
import math
from castlekit import PI, Q
from curtain import offset
from garden import cut_out, flat, ribbon
from geom import area2, inside_pt, min_rect
from kit import r4
from osmplan import Site

BOTH = lambda P: [[round(x, 2), round(z, 2)] for x, z in P]
def thin(P, t=.12):
    """an outline without its needless points"""
    if len(P) < 4: return P
    a, b = P[0], P[-1]; dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz); d = [abs((p[0] - a[0]) * dz - (p[1] - a[1]) * dx) / L if L > 1e-6 else math.dist(p, a) for p in P[1:-1]]; m = max(d); i = d.index(m) + 1
    return thin(P[:i + 1], t)[:-1] + thin(P[i:], t) if m > t else [a, b]

def crossed(P):
    """whether an outline runs across itself"""
    X = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); E = list(zip(P, P[1:] + P[:1])); n = len(E)
    return any(X(a, b, c) * X(a, b, d) < 0 and X(c, d, a) * X(c, d, b) < 0 for i, (a, b) in enumerate(E) for j, (c, d) in enumerate(E) if j > i + 1 and (i or j < n - 1))


class Ground:
    def __init__(self, site, tail, turn=0, off=(0, 0), spin=0):
        S = Site(site); f = max((f for f in S.features if str(f.id).endswith(tail)), key=lambda f: f.area); x, z, w, l, yaw = min_rect(f.outer); c, s = math.cos(yaw + turn * Q + spin), math.sin(yaw + turn * Q + spin)
        m = lambda p: (round((p[0] - x) * c - (p[1] - z) * s + off[0], 2), round((p[0] - x) * s + (p[1] - z) * c + off[1], 2)); self.all = []
        for e, g in zip(S.data["elements"], S.features):
            g.rel = e["type"] == "relation"; self.all += [g] if g.rings and g.rings[0] else []
        for g in self.all: g.rings = [[m(p) for p in r] for r in g.rings]; g.outer = g.rings[0]
    def get(self, tail): return next(g for g in self.all if str(g.id).endswith(str(tail)))
    def h(self, g, d=None):
        try: return float(g.tags.get("height", "").replace("m", ""))
        except ValueError: return d
    def those(self, **t): return sorted((g for g in self.all if all(g.tags.get(k) == v if v else k in g.tags for k, v in t.items())), key=lambda g: -g.area)


def kind(t):
    if t.get("natural") == "water" or t.get("amenity") == "fountain" or t.get("leisure") == "swimming_pool": return "water"
    if t.get("barrier") == "hedge" and t.get("landuse") != "flowerbed" and t.get("leisure") != "garden": return "hedge"
    if t.get("landuse") == "flowerbed": return "flowers"
    if t.get("leisure") == "garden": return "garden"
    if t.get("landuse") in ("grass", "meadow") or t.get("leisure") == "park": return "grass"
    if t.get("natural") in ("wood", "scrub"): return "wood"
    if t.get("natural") == "tree_row": return "row"
    if t.get("highway") == "steps": return "steps"
    if "highway" in t: return "walk"
    if t.get("barrier") in ("wall", "retaining_wall"): return "wall"
    if t.get("barrier") in ("fence", "chain"): return "fence"


class Mapped:
    """(a part of great.py's Great)"""
    def grounds(self, G, clip, y=.05, skip=(), widths={}, flowers=("red flowers", "yellow flowers", "blue flowers", "white flowers"), garden="turf", tree=("lime", .9), row=("lime", 7, .9), jets=3.0, hedge=(.5, .5), wall=None, walk="sand", fountains=None, rim=(.4, .35), wood="oak", bed=.28):
        """`clip` what of it is laid; `y` the ground (a number, or of a place); `garden` how a garden's ground is covered: "turf" with a box edge and a border, "sand" bare for the hedges mapped in it, or a function (polygon, y);
        `hedge` (height, width); `wall` its height, None for none; `fountains` {id tail: jets as pool() takes them}"""
        Y = y if callable(y) else lambda p: y; inside = lambda p: inside_pt(p, clip); E = []; trees, rows = [], []; skip = {str(s) for s in skip}; fountains = fountains or {}; n = 0
        points = [(g.outer[0], g.tags) for g in G.all if len(g.outer) == 1 and inside(g.outer[0])]
        for g in sorted(G.all, key=lambda g: -g.area):
            k = kind(g.tags)
            if not k or len(g.outer) < 2 or any(str(g.id).endswith(s) for s in skip): continue
            P = thin([*g.outer, g.outer[0]])[:-1] if g.closed else thin(g.outer)
            if sum(map(inside, P)) < len(P) * (.99 if g.closed else .5) or g.closed and len(P) < 3: continue
            if not g.closed: P = [p for p in P if inside(p)]
            if len(P) > 1: E.append((g, k, P))
        done = []                                                                  # (what lies under what: each a step higher)
        for g, k, P in E:
            c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); yy = Y(c); tail = str(g.id)[-5:]; area = g.closed and g.area > .5 and k not in ("row", "wall", "fence")
            if k == "walk" and g.closed and not g.rel and g.tags.get("area") != "yes" and g.tags.get("highway") not in ("pedestrian",): area = False
            if area:
                T = [c] + [((p[0] * 4 + c[0]) / 5, (p[1] * 4 + c[1]) / 5) for p in P]; lv = 1 + max((l for Q_, l in done if any(inside_pt(t, Q_) for t in T)), default=-1); h = yy + .022 * lv; done.append((P, lv)) if k not in ("water", "hedge") else None
            else: h = yy
            if area2(P) > 0 and g.closed: P = P[::-1]
            if k == "water":
                if g.closed: big = g.area > 900; js = [(p[0], p[1], jets * (1.6 if big else 1)) for p, t in points if t.get("amenity") == "fountain" and inside_pt(p, P)] or ([(*c, jets if g.area < 400 else jets * 2)] if jets and g.area < 900 and inside_pt(c, P) else []); self.pool(P, h, jets=fountains.get(tail, js), rim=min(rim[0], math.sqrt(g.area) * .12), h=rim[1], role="garden stone", low=.1)
            elif k == "grass": flat(self.stuff("lawn"), P, yy - .25, h + .03)
            elif k == "garden":
                if callable(garden): garden(g, P, h)
                elif garden == "sand": flat(self.stuff("sand"), P, yy - .25, h + .02)
                elif g.area < 12: self.shapes([P], [flowers[n % len(flowers)]], h)
                else: self.bed(P, h, border=flowers[n % 2] if g.area > 60 else None, corners="cone" if g.area > 150 else None)
                n += 1
            elif k == "flowers" or k == "hedge" and area:
                if g.area > 260: self.bed(P, h, border=flowers[n % 2], corners="ball")
                elif g.area > 1.2 and len(offset(P, -.3, True)) == len(P): self.shapes([P], [flowers[n % len(flowers)]], h)
                else: flat(self.stuff("box"), P, h - .1, h + hedge[0])
                n += 1
            elif k == "hedge": ribbon(self.stuff("box"), P, hedge[1], yy - .1, yy + (G.h(g) or hedge[0]), g.closed, .94)
            elif k == "walk":
                if area: flat(self.stuff(walk), P, yy - .25, h + .02)
                else: ribbon(self.stuff(walk), P, widths.get(tail, {"service": 4.0, "path": 1.6}.get(g.tags["highway"], 2.4)), yy - .1, yy + .1, g.closed)
            elif k == "wall" and wall: self.wall(P, wall, .5, yy, closed=g.closed)
            elif k == "fence" and wall: self.railing(P, yy, min(wall, 2.0), gilt=False)
            elif k == "row": L = sum(math.dist(a, b) for a, b in zip(P, P[1:])); rows += [(*q, Y(q)) for a, b in zip(P, P[1:]) for q in self.allee(a, b, row[1]) if math.dist(a, b) > 3]
            elif k == "wood" and g.area < 9000:
                x0, x1, z0, z1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); flat(self.stuff("lawn"), P, yy - .25, h + .03); trees += [((wood, .9), (u, v, yy)) for i in range(int((x1 - x0) / 9) + 1) for j in range(int((z1 - z0) / 9) + 1) for u, v in [(x0 + 4 + 9 * i + 2.6 * math.sin(i * 7 + j * 3), z0 + 4 + 9 * j + 2.6 * math.cos(i * 5 + j * 11))] if inside_pt((u, v), P)]
        if len(trees) > 120: trees = trees[::-(-len(trees) // 120)]                       # (a wood is there for its edge)
        trees += [(tree if isinstance(tree, tuple) else (tree, .9), (*p, Y(p))) for p, t in points if t.get("natural") == "tree"]
        for kd in {t[0] for t in trees}: self.grove([p for q, p in trees if q == kd], *kd)
        if rows: self.grove(rows, row[0], row[2])
        return E

    def sow(self, most=1500):
        """every crop's vegetables and the beds' flowers into the house, a plant each; of the flowers `most` clumps"""
        from garden import clump, plant
        for c, at in getattr(self, "plants", {}).items(): self.add(f"{c} plants", plant(c).part(at=at), None, c)
        C = getattr(self, "clumps", {}); n = sum(map(len, C.values())); self.plants = self.clumps = {}
        for c, at in C.items():
            at = [a for i, a in enumerate(at) if int(i * min(1, most / n)) != int((i - 1) * min(1, most / n)) or n <= most]
            for k in range(3):
                if at[k::3]: L, B = clump(k); self.add(f"{c} flowers' leaves {k + 1}", L.part(at=at[k::3]), None, "flower leaves"); self.add(f"{c} flowers {k + 1}", B.part(at=at[k::3]), None, f"{c} blooms")

    def passage(self, name, a, b, w=3.2, h=5.0, y=.15, t=1.0, role="plaster"):
        """a vaulted way through a hall-built house from one open gate to the other (the gates' middles on its walls, `t` thick): its walls and ceiling, so that one walks through a passage and not an empty house"""
        from meshkit import Mesh
        l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); o = (-d[1], d[0]); q = lambda u, v: (a[0] + d[0] * u + o[0] * v, a[1] + d[1] * u + o[1] * v); M = Mesh(); e = t - .06
        for v0, v1, y0, y1 in ((-w / 2 - .7, -w / 2 - .25, y, h), (w / 2 + .25, w / 2 + .7, y, h), (-w / 2 - .7, w / 2 + .7, h - .02, h + .4)): M.rings([[(x, yy, z) for x, z in (q(e, v0), q(l - e, v0), q(l - e, v1), q(e, v1))] for yy in (y0, y1)])
        for k in range(1, max(2, round(l / 4.5))):
            u = l * k / max(2, round(l / 4.5))
            for v0, v1, y0, y1 in ((-w / 2 - .3, -w / 2 - .05, y, h), (w / 2 + .05, w / 2 + .3, y, h), (-w / 2 - .3, w / 2 + .3, h - .35, h)): M.rings([[(x, yy, z) for x, z in (q(u - .3, v0), q(u + .3, v0), q(u + .3, v1), q(u - .3, v1))] for yy in (y0, y1)])
        return self.add(f"{name}'s walls", M.part(), None, role)

    def block(self, name, P, y0, st, W, doors=(), among=(), roof=((-.4, 0), (-.4, .25), (3.2, 2.9), (5.2, 4.0)), role="stone", roofrole="roof", tol=.6, **kw):
        """a house on a mapped outline of any shape: blind where another of `among` stands against it, its doors (x, z, w, h[, head, leaf]) put into the nearest wall, a roof drawn in from every eave"""
        from kit import ROUND
        P = thin([*P, P[0]], tol)[:-1]; P = P[::-1] if area2(P) > 0 else P; P = [tuple(p) for p in P]; P = [b for a, b, c in zip(P[-1:] + P[:-1], P, P[1:] + P[:1]) if abs(area2([a, b, c])) > .15 * math.dist(a, c)]; n = len(P); blind = set(); D = []
        for i, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
            l = math.dist(a, b); o = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); q = lambda t, e: (a[0] + (b[0] - a[0]) * t + o[0] * e, a[1] + (b[1] - a[1]) * t + o[1] * e); o = o if not inside_pt(q(.5, .3), P) else (-o[0], -o[1])
            if l < 2.6 or any(inside_pt(q(t, .9), R) for R in among if R is not P for t in (.5, .3, .7)): blind.add(i)
        for x, z, w, h, *k in doors:
            best = min((math.dist((x, z), c), c) for a, b in zip(P, P[1:] + P[:1]) for l in [math.dist(a, b)] if l > w + .9 for e in [(w / 2 + .4) / l]
                       for t in [max(e, min(1 - e, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / l ** 2))] for c in [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)])[1]; D.append((best, w, h, *(k or (ROUND, "baroque"))))
        self.house(name, P, y0, st, W, roof=("none",), blind=blind, doors=D, role=role, **{"foot": .5, "t": .8, **kw}); y = y0 + sum(st)
        if roof:
            from meshkit import Mesh
            good = lambda O: all((q[0] - p[0]) * (b[0] - a[0]) + (q[1] - p[1]) * (b[1] - a[1]) > 0 for p, q, a, b in zip(O, O[1:] + O[:1], P, P[1:] + P[:1])) and not crossed(O); deep = next((k / 20 for k in range(20, 0, -1) if good(offset(P, -max(d for d, v in roof) * k / 20, True))), 0)
            roof = [(d * deep, v * max(deep, .5)) if d > 0 else (d, v) for d, v in roof]; R = [offset(P, -d, True) if abs(d) > 1e-6 else P for d, v in roof]; M = Mesh()
            for r, (d, v) in zip(R, roof): M.V += [(float(a), r4(y + v), float(b)) for a, b in r]
            for i in range(len(R) - 1):
                for j in range(n): a, b, c, e = i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j; M.F += [(a, b, c), (a, c, e)]
            from garden import ears
            m = (len(R) - 1) * n; M.F += [(m + a, m + c, m + b) for a, b, c in ears(R[-1])] + [(a, b, c) for a, b, c in ears(R[0])]; self.add(f"{name} roof", M.part(), None, roofrole)
        return D

    def crops(self, P, hedges, y, colours, seed=0, step=1.8):
        """a kitchen garden's square filled between its box lines: blocks of vegetables, the pattern the same in all four quarters"""
        x, z, w, l, yaw = min_rect(P); c, s = math.cos(yaw), math.sin(yaw); at = lambda u, v: (x + u * c + v * s, z - u * s + v * c); n, m = int((w / 2 - 1.2) / step), int((l / 2 - 1.2) / step)
        from massing import line_dist
        near = [H for H in hedges if any(inside_pt(p, offset(P, .8, True) if area2(P) < 0 else offset(P[::-1], .8, True)) for p in H)]
        for i in range(n):
            for j in range(m):
                a, b = sorted((i // 2, j // 2)); k = (a * 3 + b * 5 + seed + (i // 2) * (j // 2)) % (len(colours) + 1)
                if k == len(colours): continue
                for su in (-1, 1):
                    for sv in (-1, 1):
                        u, v = su * (i + .5) * step, sv * (j + .5) * step; p = at(u, v)
                        if min((line_dist(p, H) for H in near), default=9) < .85: continue
                        self.plants = getattr(self, "plants", {}); self.plants.setdefault(colours[k], []).extend([r4(e[0]), r4(y), r4(e[1]), r4((i * 7 + j * 5 + a_ + 2 * b_) % 9 * .7)] for a_ in (-1, 1) for b_ in (-1, 1) for e in [at(u + a_ * step * .24, v + b_ * step * .24)])
