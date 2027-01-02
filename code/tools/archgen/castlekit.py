"""WHAT STANDS IN A CASTLE'S WARD (2027-01-01; bodiam, dover, motte_bailey, sant_angelo): the walls, floors, roofs, flights,
battlements and bridges a castle generator writes beside curtain.py's works, set out on a survey's own frame.

    K = Keep(Doc(), m=lambda x, z: (-x, -z))      # m: the survey's frame (x east, z south) into the asset's
    K.wall("hall north wall", (0, 0), (12, 0), 1.0, .3, 9.0, [win(3, 1.4, 1.2, 4)])
    K.write("bodiam", ...)                        # the asset, its finish, its doors, the index

Every place is (x, z) in the survey's frame; heights are the asset's.
"""
import math
from kit import r4, op, stacked, write_json, index_add, FLAT, ROUND
from geom import area2
from stairs import flight_foot

PI, Q = math.pi, math.pi / 2
ptd = lambda s=.5: {"profile": "pointed", "spread": s}
seg = lambda r=.3: {"profile": "segmental", "rise": r}
R2 = lambda P: [[r4(x), r4(z)] for x, z in P]


def ngon(c, r, n=16, turn=.5):
    """a regular plan of n sides round c"""
    return [(c[0] + r * math.sin(2 * PI * (k + turn) / n), c[1] + r * math.cos(2 * PI * (k + turn) / n)) for k in range(n)]


def win(at, w, sill, spr, head=None, **kw):
    """a glazed window along a wall, `at` metres from its middle"""
    return op(at, w, sill, spr, head or ptd(.5), glass=True, **kw)


def way(at, w=1.1, h=2.1, head=None, sill=0):
    """a doorway: w wide, its head springing at h"""
    return op(at, w, sill, h, head or ptd(.4), glass=False)


def loop(at, sill, h=1.3, w=.16):
    """an arrow loop"""
    return op(at, w, sill, sill + h, FLAT, glass=False)


class Keep:
    def __init__(self, D, m=lambda x, z: (x, z)):
        self.D, self.m, self.doors, self.roles = D, m, [], {}

    def add(self, name, d, about=None, role="stone"):
        self.roles.setdefault(role, []).append(name)
        return self.D.add(name, d, about)

    def line(self, a, b):
        """(middle, length, yaw, along) of a -> b in the asset's frame"""
        a, b = self.m(*a), self.m(*b); L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), L, math.atan2(-e[1], e[0]), e

    # ---- solids and floors
    def mass(self, name, P, y0, y1, about=None, role="stone", **kw):
        """a solid on a plan, y0 to y1"""
        P = [self.m(*p) for p in P]; P = P[::-1] if area2(P) > 0 else P
        return self.add(name, {"type": "prism", "plan": {"points": R2(P)}, "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]], **kw}, about, role)

    def floor(self, name, rect, y, t=.3, holes=(), role="floor", about=None, **kw):
        """a walked floor over a rectangle (x0, z0, x1, z1) of the survey, its top at y, left open over `holes`"""
        from kit import tiles
        out = []
        for a, b, c, e in tiles(*rect, list(holes)): out.append(self.m((a + c) / 2, (b + e) / 2) + ((c - a, e - b) if abs(self.m(1, 0)[0] - self.m(0, 0)[0]) > .5 else (e - b, c - a)))
        by = {}
        for x, z, w, l in out: by.setdefault((r4(w), r4(l)), []).append([r4(x), r4(y - t), r4(z), 0])
        for k, ((w, l), at) in enumerate(sorted(by.items())):
            self.add(name + (f" {k + 1}" if k else ""), {"type": "box", "width": w, "length": l, "height": t, "walked": True, "at": at, **kw}, about if not k else None, role)

    # ---- walls
    def wall(self, name, a, b, t, y0, y1, ops=(), about=None, role="stone", **kw):
        """a wall t thick about the line a -> b, `ops` its openings measured from its middle toward b"""
        c, L, yaw, _ = self.line(a, b)
        return self.add(name, {"type": "wall", "width": r4(L), "height": r4(y1 - y0), "thickness": t, "tiers": stacked(ops),
                               "at": [[r4(c[0] + t / 2 * math.sin(yaw)), r4(y0), r4(c[1] + t / 2 * math.cos(yaw)), r4(yaw)]], **kw}, about, role)

    def door(self, a, b, at, y, w, h, style="tower", leaves=1, **kw):
        """the leaf in a wall's doorway (`a`, `b`, `at` as the wall's)"""
        c, _, yaw, e = self.line(a, b)
        self.doors.append((r4(c[0] + e[0] * at), r4(y), r4(c[1] + e[1] * at), r4(yaw), w, h, style, leaves, kw))

    def battlement(self, name, P, y, t=.45, breast=1.0, h=.85, step=2.1, wide=1.25, closed=True, skip=(), about=None):
        """a breastwork along the INSIDE of a line, merlons on it; `skip` the sides (by number) left open"""
        P = [self.m(*p) for p in P]; sg = -1 if area2(P) > 0 else 1; n = len(P); lo, up = {}, []
        for i in range(n if closed else n - 1):
            a, b = P[i], P[(i + 1) % n]; L = math.dist(a, b)
            if L < .4 or i in skip: continue
            ex, ez = (b[0] - a[0]) / L, (b[1] - a[1]) / L; nx, nz = ez * sg, -ex * sg; yaw = math.atan2(-ez, ex)
            # (each side runs from its own corner to short of the next one's thickness: no two in one place)
            l = L - t if closed else L; at = lambda s, yy: [r4(a[0] + ex * s - nx * t / 2), r4(yy), r4(a[1] + ez * s - nz * t / 2), r4(yaw)]
            lo.setdefault(r4(l), []).append(at(l / 2, y)); k = max(1, int(l / step + .35))
            up += [at(l * (j + .5) / k, y + breast) for j in range(k)]
        for j, (L, at_) in enumerate(sorted(lo.items())):
            self.add(name + (f" {j + 1}" if j else ""), {"type": "box", "width": L, "length": t, "height": breast, "at": at_}, about if not j else None)
        if up and h: self.add(name + " merlons", {"type": "box", "width": wide, "length": t, "height": h, "at": up})

    def crenels(self, names, step=2.1):
        """the square towers' parapets (curtain.py gives each face one crenel: right for a drum's short ones) notched all along"""
        for n in names:
            p = self.D.parts[f"{n} parapet"]; p["openings"] = {**{k: v for k, v in p["openings"][0].items() if k != "at"}, "every": step, "end": .8}

    def crown(self, W, gate, towers, front, y, out=.5):
        """the HEAD OF A GREAT GATE: its block and its two square towers under one deck at y, the parapet carried out on
        corbels along the `front` (a -> b, the survey's, the field on its left) with holes to drop things through behind it. Their own roofs and
        parapets (curtain.py's) go"""
        for n in [f"{gate} roof"] + [f"{t['name']} parapet" for t in towers]: self.D.parts.pop(n); self.D.build.remove(n)
        p = self.D.parts[gate]; x0, _, z0, yaw = p["at"][0]; c, s = math.cos(yaw), math.sin(yaw)
        P = [[r4(x0 + x * c + z * s), r4(z0 - x * s + z * c)] for x, z in p["plan"]["points"]]
        self.add(f"{gate} deck", {"type": "prism", "plan": {"points": P}, "height": .35, "walked": True, "at": [[0, r4(y - .35), 0, 0]]})
        c, L, yaw, e = self.line(*front); a = self.m(*front[0]); t = self.m(front[0][0] + front[1][1] - front[0][1], front[0][1] - front[1][0] + front[0][0])
        k = math.hypot(t[0] - a[0], t[1] - a[1]); n = ((t[0] - a[0]) / k, (t[1] - a[1]) / k); m_ = int(L / .9)
        at = lambda u, o, yy: [r4(a[0] + e[0] * u + n[0] * o), r4(yy), r4(a[1] + e[1] * u + n[1] * o), r4(yaw)]
        for j, (o, h) in enumerate(((.3, .5), (.55, .35))):
            self.add(f"{gate} corbels" + (" upper" if j else ""), {"type": "box", "width": .36, "length": r4(2 * o), "height": h, "at": [at(L * (i + .5) / m_, 0, y - .85 + .5 * j) for i in range(m_)]},
                     None if j else "the corbels of the machicolation, holes between them over the gate")

    # ---- roofs and stairs
    def shed(self, name, a, b, depth, y0, y1, about=None, role="roof", shell=.18, out=.25):
        """a lean-to along a -> b (its HIGH side's line, at y1), falling `depth` to the right of that way in the survey to y0"""
        c, L, yaw, e = self.line(a, b); a_, b_ = self.m(*a), self.m(*b)
        t = self.m(a[0] - (b[1] - a[1]), a[1] + (b[0] - a[0])); nx, nz = t[0] - a_[0], t[1] - a_[1]; k = math.hypot(nx, nz); nx, nz = nx / k, nz / k
        # (a shed rises toward its +x: x' = x cos + z sin, so its +x is laid up the slope, against n)
        return self.add(name, {"type": "roof", "form": "shed", "width": r4(depth), "length": r4(L), "pitch": r4(math.degrees(math.atan2(y1 - y0, depth))), "overhang": 0, "shell": shell,
                               "at": [[r4(c[0] + nx * depth / 2), r4(y0), r4(c[1] + nz * depth / 2), r4(math.atan2(nz, -nx))]]}, about, role)

    def gable(self, name, a, b, w, y, pitch, about=None, role="roof", over=.3, form="gable", **kw):
        """a pitched roof w wide whose ridge runs over a -> b"""
        c, L, yaw, _ = self.line(a, b)
        return self.add(name, {"type": "roof", "form": form, "width": r4(w), "length": r4(L), "pitch": pitch, "overhang": over, "at": [[r4(c[0]), r4(y), r4(c[1]), r4(yaw + Q)]], **kw}, about, role)

    def flight(self, name, foot, toward, w, y0, y1, run=.28, rise=.19, landing=0, about=None, role="stone", **kw):
        """a straight flight from `foot` (its foot's middle) climbing toward a place; returns where its top edge's middle is"""
        f, t = self.m(*foot), self.m(*toward); L = math.dist(f, t); d = ((t[0] - f[0]) / L, (t[1] - f[1]) / L)
        n = max(2, math.ceil((y1 - y0) / rise - 1e-6)); x, z, yaw = flight_foot(f, d, w)
        self.add(name, {"type": "flight", "steps": n, "run": run, "top": r4(y1 - y0), "width": w, "landing": landing, "at": [[r4(x), r4(y0), r4(z), r4(yaw)]], **kw}, about, role)
        k = n * run / math.dist(foot, toward)
        return (foot[0] + (toward[0] - foot[0]) * k, foot[1] + (toward[1] - foot[1]) * k)

    def newel(self, name, c, r, y0, y1, toward, turn=27, newel=.14, **kw):
        """a newel stair round c from y0 to y1, its foot toward a place"""
        x, z = self.m(*c); q = self.m(*toward)
        return self.add(name, {"type": "spiral-stair", "radius": r, "newel": newel, "turn": turn, "steps": round((y1 - y0) / .19), "top": r4(y1 - y0), "soffit": .2, "landing": 0, "railing": False,
                               "at": [[r4(x), r4(y0), r4(z), r4(math.atan2(q[0] - x, q[1] - z))]], **kw})

    # ---- timber
    def bridge(self, name, a, b, w, y, bed, trestles=3, about=None, t=.35):
        """a timber bridge a -> b, its deck's top at y, rails on posts, trestles down to `bed`"""
        c, L, yaw, e = self.line(a, b); a = self.m(*a); n = (-e[1], e[0])
        p = lambda s, o, yy: [r4(a[0] + e[0] * s + n[0] * o), r4(yy), r4(a[1] + e[1] * s + n[1] * o), r4(yaw)]
        o = w / 2 - .1; k = max(2, round(L / 2.2)); T = lambda nm, d, ab=None: self.add(name + nm, {"type": "box", **d}, ab, "timber")
        T("", {"width": r4(L), "length": w, "height": t, "walked": True, "at": [p(L / 2, 0, y - t)]}, about)
        T(" posts", {"width": .15, "length": .15, "height": .95, "at": [p(.1 + (L - .2) * i / k, s * o, y) for i in range(k + 1) for s in (-1, 1)]})
        T(" rails", {"width": r4(L), "length": .14, "height": .14, "at": [p(L / 2, s * o, y + .95) for s in (-1, 1)]})
        if trestles:
            T(" trestles", {"width": .3, "length": .3, "height": r4(y - t - .3 - bed), "at": [p(L * (i + .5) / trestles, s * (o - .15), bed) for i in range(trestles) for s in (-1, 1)]})
            T(" sills", {"width": .3, "length": r4(w - .1), "height": .3, "at": [p(L * (i + .5) / trestles, 0, y - t - .3) for i in range(trestles)]})

    def portcullis(self, name, a, b, y, h=1.5, about="the portcullis, drawn up"):
        """a portcullis drawn up into the head of a passage, a -> b its width between the walls, its foot at y"""
        c, L, yaw, e = self.line(a, b); n = max(3, round(L / .31))
        self.add(name + " bars", {"type": "box", "width": r4(L + .3), "length": .08, "height": .08, "at": [[r4(c[0]), r4(y + d), r4(c[1]), r4(yaw)] for d in (.2, h / 2, h - .2)]}, about, "iron")
        self.add(name, {"type": "box", "width": .07, "length": .07, "height": h, "at": [[r4(c[0] + e[0] * L * ((i + .5) / n - .5)), r4(y), r4(c[1] + e[1] * L * ((i + .5) / n - .5)), r4(yaw)] for i in range(n)]}, None, "iron")

    def item(self, name, path, *places, **kw):
        """furniture: each place (x, z, y, yaw in the asset's frame)"""
        return self.D.add(name, {"type": "item", "item": path, "at": [[*map(r4, self.m(x, z)[:1]), r4(y), r4(self.m(x, z)[1]), r4(w)] for x, z, y, w in places], **kw})

    # ---- the files
    def write(self, name, title, about, era, region, rules, finish_about, stone, site=None, params=None, **extra):
        """the asset, its finish (`rules`), its doors (if any were hung) and its lines in the index"""
        if self.doors:
            by = {}
            for d in self.doors: by.setdefault((d[4], d[5]), []).append(list(d[:4]))
            for k, ((w, h), at) in enumerate(by.items()): self.D.add("doors" + (f" {k + 1}" if k else ""), {"type": "marker", "role": "door", "data": {"w": w, "h": h}, "at": at})
        self.D.write(f"assets/architecture/{name}.json", name=title, about=about, era=era, region=region, params=params or {"detail": 4}, **({"site": site} if site else {}), **extra)
        write_json(f"assets/finishes/{name}.json", {"name": title, "building": f"architecture/{name}", "_about": finish_about, "stone": stone, "rules": [r for r in rules if r.get("parts", True)]})
        new = [("Architecture", f"architecture/{name}"), ("Finishes", f"finishes/{name}")]
        if self.doors:
            by = {}
            for d in self.doors: by.setdefault((d[6], d[7], str(d[8])), ([], d[8]))[0].append([d[0], d[2]])
            write_json(f"assets/doors/{name}.json", {"name": f"{title}: doors", "building": name, "_about": f"{title}: its doors, oak under iron",
                       "doors": [{"markers": True, "near": n, "style": s, "leaves": l, **kw} for (s, l, _), (n, kw) in by.items()]})
            new.append(("Doors", f"doors/{name}"))
        print(name, len(self.D.parts), "parts, index", "added" if index_add(*new) else "unchanged")


def pool(shore, islands=(), depth=3.0, surface=-.9):
    """`site.moat`: a water of the given shore, the islands rings of land in it (asset frame)"""
    xs, zs = [p[0] for p in shore], [p[1] for p in shore]; cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    rel = lambda P: [[round(x - cx, 1), round(z - cz, 1)] for x, z in P]
    return {"pool": True, "hw": r4((max(xs) - min(xs)) / 2), "hd": r4((max(zs) - min(zs)) / 2), "w": 0, "depth": depth, "surface": surface, "x": r4(cx), "z": r4(cz),
            "shore": rel(shore), **({"islands": [rel(P) for P in islands]} if islands else {})}
