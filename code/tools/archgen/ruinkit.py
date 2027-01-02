"""ruinkit.py -- WHAT A RUINED PLACE IS MADE OF (2027-01-01), on masonry.Hall: ground that rises and falls, broken walls along a plan, rooms by their corners with doors, terraces, steps, columns' stumps.
    T = Ruin("masada", "Masada", f=lambda x, z: 0.0)          # f: the ground's height
    T.land((-60, -40, 60, 40), 4.0, about="...")              # it as a skin, stations about 4 m apart; `levels` [(x, z)...]: lines to break it on
    T.rooms("store rooms", [(0, 0, 8, 12, "s"), ...], 2.4)    # walls round each rectangle, shared ones once, a door in the sides named (n -z, s +z, w -x, e +x)
Used by roman_villas.py, citadels.py, old_cities.py."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from masonry import *
from monument import heightfield, lines
from greek_ruins import column, rubble
SCRUB = {"pattern": "materials/grass", "palette": "epidaurus-scrub", "scale": 1.3, "moss": False}; SAND_ = {"pattern": "stone/sand", "palette": ["#c8ad7c", "#bb9f6e", "#d4bb8d", "#a88d5f"], "moss": False}; LAWN_ = {"pattern": "materials/grass", "palette": "lawn", "moss": False}
STONE_ = lambda *c, s=1.0, p="stone/rubble": {"pattern": p, "palette": list(c), "scale": s, "moss": False}

LEAF = {"olive": ("#7d8a66", "#68754f"), "pine": ("#4f6b38", "#3f572c"), "palm": ("#5f7a3a", "#4c632d"), "cypress": ("#34502c", "#284022"), "broadleaf": ("#54743a", "#435e2d"), "orange": ("#3e5f2a", "#2f4d20")}
def TREES_(parts):
    """the finish of kit.plant()'s trees: each kind named for itself"""
    out = []
    for k, (c, a) in LEAF.items():
        g = [n for n in parts if n.startswith(k) and n.endswith((" crowns", " fronds", " foliage", " spires"))]
        if g: out.append({"parts": g, "color": c, "accent": a})
    b = [n for n in parts if n.endswith(" trunks")]; return out + ([{"parts": b, "pattern": "timber/bark", "palette": "oak"}] if b else [])


class Ruin(Hall):
    def __init__(self, key, name, f=None): super().__init__(key, name); self.f = f or (lambda x, z: 0.0); self.R = random.Random(len(key)); self.flat = f is None
    def land(self, area, step=4.0, more=((), ()), about=None, holes=None, skirt=6.0, nm="ground"):
        """the ground over the rectangle, its edge drawn down"""
        x0, z0, x1, z1 = area; xs, zs = lines(x0, x1, step, *more[0]), lines(z0, z1, step, *more[1]); self.area = area
        if self.flat: self.lid(nm, rect(x0, z0, x1, z1), -.6, 0, walked=True, about=about); return
        self.A(nm, heightfield(xs, zs, self.f, holes=holes), about=about); M = Mesh(); q = [(x, z0) for x in xs] + [(x1, z) for z in zs[1:]] + [(x, z1) for x in xs[::-1][1:]] + [(x0, z) for z in zs[::-1][1:-1]]; lo = min(self.f(x, z) for x in xs for z in zs) - skirt
        M.rings([[(x, lo, z), (x, self.f(x, z) + .002, z), (x + (.6 if x == x0 else -.6 if x == x1 else 0), self.f(x, z) - .3, z + (.6 if z == z0 else -.6 if z == z1 else 0)), (x + (.6 if x == x0 else -.6 if x == x1 else 0), lo, z + (.6 if z == z0 else -.6 if z == z1 else 0))] for x, z in q], loop=True); self.A(nm + " edge", M.part(at=O))
    def segs(self, nm, S, h, t=.7, y=None, low=.55, step=1.7, batter=0.0, about=None, deep=.35, top=None, **kw):
        """walls along S [(x0, z0, x1, z1[, height])...], broken off between `low` and all of h; y their foot (the ground's unless given); `top`: all end level there"""
        M = Mesh()
        for s in S:
            x0, z0, x1, z1 = s[:4]; H_ = s[4] if len(s) > 4 else h; l = math.hypot(x1 - x0, z1 - z0)
            if l < .25: continue
            n = max(1, round(l / step)); u = ((x1 - x0) / l, (z1 - z0) / l); v = (-u[1], u[0]); k = self.R.uniform(low, 1); rg = []
            for i in range(n + 1):
                p = (x0 + u[0] * l * i / n, z0 + u[1] * l * i / n); g = y if y is not None else self.f(*p); k = min(1, max(low, k + self.R.uniform(-.22, .22))) if low < 1 else 1; hi = top if top is not None else g + H_ * k; a, b = t / 2 + batter * (hi - g), t / 2
                rg.append([(p[0] - v[0] * a, g - deep, p[1] - v[1] * a), (p[0] + v[0] * a, g - deep, p[1] + v[1] * a), (p[0] + v[0] * b, hi, p[1] + v[1] * b), (p[0] - v[0] * b, hi, p[1] - v[1] * b)])
            M.rings(rg)
        self.A(nm, M.part(at=O, **kw), about=about)
    def plan(self, rooms, t, door=1.3):
        """the walls of rectangles (x0, z0, x1, z1, "nsew" its doors[, width of them]) as segments, shared ones once"""
        L, G_ = {}, {}
        for r in rooms:
            x0, z0, x1, z1 = r[:4]; d = r[4] if len(r) > 4 else ""; dw = r[5] if len(r) > 5 else door
            for c, k, a, b in (("n", (0, z0), x0, x1), ("s", (0, z1), x0, x1), ("w", (1, x0), z0, z1), ("e", (1, x1), z0, z1)):
                if c.upper() in d: continue                                                         # (a capital: that side is open)
                L.setdefault(k, []).append([a, b])
                if c in d: m = (a + b) / 2; G_.setdefault(k, []).append((m - dw / 2, m + dw / 2))
        S = []
        for (ax, c), I in L.items():
            I.sort(); J = [I[0][:]]
            for a, b in I[1:]:
                if a <= J[-1][1] + .01: J[-1][1] = max(J[-1][1], b)
                else: J.append([a, b])
            for a, b in J:
                if ax == 0: a, b = a - t / 2 + .03, b + t / 2 - .03
                p = a
                for g0, g1 in sorted(G_.get((ax, c), [])):
                    if g0 > p - .01 and g1 < b + .01: S.append((p, c, g0, c) if ax == 0 else (c, p, c, g0)); p = g1
                S.append((p, c, b, c) if ax == 0 else (c, p, c, b))
        return S
    def rooms(self, nm, rooms, h, t=.7, door=1.3, **k): self.segs(nm, self.plan(rooms, t, door), h, t, **k)
    def mound(self, nm, P, y0, y1, lean=.3, about=None, walked=True):
        """a terrace on the plan P from y0 up to y1, its sides leaning"""
        q = mitre(cw(P)); self.A(nm, Mesh().rings([[(x, y0, z) for x, z in q((y1 - y0) * lean)], [(x, y1, z) for x, z in q(0)]]).part(at=O, **({"walked": True} if walked else {})), about=about)
    def steps(self, nm, x, y, z, d, w, h, run=.32, rise=.18, about=None): n = max(1, round(h / rise)); self.A(nm, stairs(x, y, z, d, w, n, r4(h / n), run), about=about); return n * run
    def stones(self, n, avoid=lambda x, z: False, size=(.6, 1.2), nm="fallen blocks"):
        """blocks lying about on the ground"""
        x0, z0, x1, z1 = self.area; pl = [[], []]; k = 0
        while k < n:
            x, z = self.R.uniform(x0 + 2, x1 - 2), self.R.uniform(z0 + 2, z1 - 2)
            if not avoid(x, z): pl[k % 2].append(at(x, self.f(x, z) - .2, z, self.R.uniform(0, 3)))
            k += 1
        for i, p in enumerate(pl):
            if p: s = size[i]; self.A(f"{nm} {i + 1}", box(s * 1.5, s * .9, s * .7, p))
    def trees(self, kind, pts, name=None, about=None): plant(self.D, kind, [(x, self.f(x, z) - .1, z) for x, z in pts], name or kind, about)
    def done(self, about, rules, stone, year, region, tool, last=(), first=(), **facts): rules = [*rules[:-1], *TREES_(self.D.parts), rules[-1]]; self.finish(about, rules, stone, year, region, first=tuple(first) + tuple(n for n in ("ground", "ground edge") if n in self.D.parts), last=last, tool=tool, **facts)
