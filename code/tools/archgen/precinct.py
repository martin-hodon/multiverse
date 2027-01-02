"""WHAT LIES ROUND A MONUMENT (2027-01-01): its garden, water, walls and furniture, its door leaves, its carved crowds -- each
piece put down together with what it is painted in, so a script's rules at the end are only the building's own.

    from precinct import Grounds
    S = Grounds("cadiz-cortes", "Monument to ..."); S.lawn("lawns", [(x0, z0, x1, z1), ...]); S.grow("palms", "palm", pts, 11)
    S.pool("basin", 0, 20, 12, 6); S.leaf("bronze", x, y, z, 0, 2.0, 3.4); S.write(ABOUT, rules, stone, ...)
A lawn, a bed, gravel: 6 to 14 cm over the ground, their feet under it, so that none shares a face with what it lies on."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import at, index_add, r4, write_json
from meshkit import Mesh
from monument import Site, box, rails
from relief import band, oval, rect, relief
PI = math.pi
GREEN = ("materials/meadow", ["#3a5a2c", "#2f4b24", "#486a36", "#25391b"])
LAWN, GRAVEL, FLOWERS = ("materials/grass", "lawn"), ("stone/sand", "loire-gravel"), ("materials/flower coat", ["#4c6e35", "#c8446a", "#e9b93f", "#e8e4dc", "#7e4a9c", "#d5562f"])
IRON, GOLD = ("materials/metal", "iron"), ("roofs/gold leaf", "gold")
ring = lambda r, n, y=0, rz=None, a0=0: [(r * math.sin(a0 + 2 * PI * i / n), y, (rz or r) * math.cos(a0 + 2 * PI * i / n)) for i in range(n)]
flow = lambda places, **d: {"type": "marker", "role": "flow", "at": [[r4(v) for v in p] for p in places], "data": d}

block_of = lambda x0, x1, y0, y1, z0, z1: [((-1, 0, 0), -x0), ((1, 0, 0), x1), ((0, -1, 0), -y0), ((0, 1, 0), y1), ((0, 0, -1), -z0), ((0, 0, 1), z1)]
shaft_of = lambda r, y0, y1, x=0, z=0, n=16: [((0, -1, 0), -y0), ((0, 1, 0), y1)] + [((math.cos(a), 0, math.sin(a)), r + x * math.cos(a) + z * math.sin(a)) for a in [2 * PI * k / n for k in range(n)]]


def pierce(M, planes):
    """a hole in a mesh's skin: what lies within the convex body of `planes` (normal, distance) is cut out of every face"""
    F, M.F = M.F, []; side = lambda p, n, d: sum(a * b for a, b in zip(p, n)) - d
    def clip(P, n, d, s):
        out = []
        for p, q in zip(P, P[1:] + P[:1]):
            a, b = s * side(p, n, d), s * side(q, n, d)
            if a <= 0: out.append(p)
            if a * b < 0: out.append(tuple(u + (v - u) * a / (a - b) for u, v in zip(p, q)))
        return out
    for t in F:
        P = [M.V[i] for i in t]
        if any(all(side(p, n, d) >= -1e-9 for p in P) for n, d in planes): M.F.append(t); continue
        for n, d in planes:
            Q_ = clip(P, n, d, -1); P = clip(P, n, d, 1)
            if len(Q_) > 2 and any(side(p, n, d) > 1e-7 for p in Q_): o = len(M.V); M.V += Q_; M.F += [(o, o + i, o + i + 1) for i in range(1, len(Q_) - 1)]
            if len(P) < 3: break
    return M


def turret(S, nm, r, y, top, yaw, door=None, x=0, z=0, turn=20, newel=.35, out=None, look=None, about=None, h=2.0, w=1.3):
    """a winding stair in a round shaft `r` wide from y to `top`, its first step at `yaw`; `door` (from, to): a passage w by h through the wall toward +z between those depths"""
    n = round((top - y) / .19); R = out or r + .25; tube = Mesh().rings([[(x + q * math.cos(2 * PI * k / 24), v, z + q * math.sin(2 * PI * k / 24)) for k in range(24)] for q, v in ((r, y - .02), (R, y - .02), (R, top - .02), (r, top - .02))], loop=True)
    if door: pierce(tube, block_of(x - w / 2, x + w / 2, y - 1, y + h, z, z + door[1])); P = Mesh(); a, b = door; P.box(x - w / 2 - .15, z + (a + b) / 2, .3, b - a, y - .01, y + h + .3).box(x + w / 2 + .15, z + (a + b) / 2, .3, b - a, y - .01, y + h + .3).box(x, z + (a + b) / 2, w, b - a, y + h, y + h + .29); S.put(nm + " passage", P.part(), look)
    S.put(nm + " shaft", tube.part(), look); S.put(nm, {"type": "spiral-stair", "radius": r - .1, "newel": newel, "turn": turn, "top": r4(top - y), "steps": n, "soffit": .2, "landing": 0, "railing": False, "at": [at(x, y, z, yaw)]}, look, about)
    e = yaw + math.radians(turn * n); arc = [(x + (r + .12) * math.sin(a), z + (r + .12) * math.cos(a)) for a in [e + .12 + (2 * PI - .55) * k / 20 for k in range(21)]]; arc = [(x + newel * math.sin(e + .05), z + newel * math.cos(e + .05))] + arc   # (a rail round the well, open where the last steps come up)
    S.put(nm + " rail", rails([[a, top + v, b, c, top + v, d] for v in (.5, .95) for (a, b), (c, d) in zip(arc, arc[1:])] + [[a, top - .05, b, a, top + 1.0, b] for a, b in arc[1::4]], .03), IRON)


def inset(P, d):
    """an outline drawn in by `d` (corners mitred)"""
    s = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else -1; out = []
    for a, b, c in zip(P[-1:] + P[:-1], P, P[1:] + P[:1]):
        u, v = [(-(q[1] - p[1]) / math.dist(p, q) * s, (q[0] - p[0]) / math.dist(p, q) * s) for p, q in ((a, b), (b, c))]; k = d / max(.3, 1 + u[0] * v[0] + u[1] * v[1]); out.append((b[0] + (u[0] + v[0]) * k, b[1] + (u[1] + v[1]) * k))
    return out


arc = lambda cx, cz, r, a0, a1, n=12: [(cx + r * math.sin(a), cz + r * math.cos(a)) for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]


class Grounds(Site):
    def __init__(self, key, name): super().__init__(key, name); self.rules, self.doors = [], []

    def put(self, nm, part, look=None, about=None, **k):
        """a part and what it is painted in: (pattern, palette) or a colour"""
        self.D.add(nm, part, about=about)
        if look: self.rules.append({"parts": [nm], **({"color": look} if isinstance(look, str) else {"pattern": look[0], "palette": look[1]}), **k})

    def sheet(self, nm, where, look, h=.08, y=0, about=None, walked=True, **k):
        """rectangles (x0, z0, x1, z1), or one outline [(x, z) ...], lying on the ground"""
        M = Mesh(); R = where if len(where[0]) == 4 else [where]
        for q in R:
            P = [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])] if len(where[0]) == 4 else q
            M.rings([[(x, v, z) for x, z in P] for v in (y - .05, y + h)])
        self.put(nm, M.part(walked=walked), look, about, **k)

    def lawn(self, nm, where, y=0, about=None): self.sheet(nm, where, LAWN, .1, y, about)
    def gravel(self, nm, where, y=0, about=None): self.sheet(nm, where, GRAVEL, .06, y, about)
    def bed(self, nm, where, y=0, h=.34, about=None, look=FLOWERS): self.sheet(nm, where, look, h, y, about, walked=False)
    def hedge(self, nm, where, y=0, h=.9, about=None): self.sheet(nm, where, GREEN, h, y, about, walked=False)

    def parterre(self, nm, x0, z0, x1, z1, y=0, edge=.5, h=.5, bed=1.1):
        """a plot of the formal garden: a lawn in a low hedge, a band of flowers within it"""
        fr = lambda a, w: [(x0 + a, z0 + a, x1 - a, z0 + a + w), (x0 + a, z1 - a - w, x1 - a, z1 - a), (x0 + a, z0 + a + w, x0 + a + w, z1 - a - w), (x1 - a - w, z0 + a + w, x1 - a, z1 - a - w)]
        self.lawn(nm + " lawn", [(x0 + .1, z0 + .1, x1 - .1, z1 - .1)], y); self.hedge(nm + " hedge", fr(0, edge), y, h); self.bed(nm + " flowers", fr(edge + .5, bed), y, .3)

    def border(self, nm, P, a, w, look, y=0, h=.3, about=None):
        """a strip `w` wide along any outline, `a` inside it: a hedge, a bed"""
        L = P if isinstance(P[0][0], (list, tuple)) else [P]; M = Mesh(); q = lambda p, v: [(x, v, z) for x, z in p]
        for p in L: A, B = inset(p, a), inset(p, a + w); M.rings([q(A, y - .05), q(A, y + h), q(B, y + h), q(B, y - .05)], loop=True)
        self.put(nm, M.part(), look, about)

    def plot(self, nm, P, y=0, edge=.5, h=.5, bed=1.1, look=FLOWERS, about=None):
        """plots of the formal garden of any outline: lawn, low hedge, a band of flowers within"""
        L = P if isinstance(P[0][0], (list, tuple)) else [P]
        M = Mesh(); [M.rings([[(x, v, z) for x, z in inset(p, .1)] for v in (y - .05, y + .1)]) for p in L]; self.put(nm + " lawn", M.part(walked=True), LAWN, about)
        self.border(nm + " hedge", L, 0, edge, GREEN, y, h); self.border(nm + " flowers", L, edge + .5, bed, look, y, .3)

    def vases(self, nm, pts, y=0, s=1.0, look=("stone/marble", "carrara"), about=None):
        """garden vases on their pedestals"""
        V = Mesh().box(0, 0, 1.1, 1.1, 0, .22).box(0, 0, .86, .86, .2, 1.0).box(0, 0, 1.06, 1.06, .98, 1.14).lathe([(.34, 1.12), (.34, 1.2), (.14, 1.3), (.16, 1.42), (.42, 1.62), (.5, 1.9), (.4, 2.14), (.58, 2.34), (.52, 2.36), (.3, 2.1), (.02, 2.05)], 20); V.V = [tuple(c * s for c in p) for p in V.V]; self.put(nm, V.part(at=[at(x, y, z) for x, z in pts]), look, about)

    def grow(self, nm, species, pts, h, about=None, kind="tree"):
        """plants at (x, z) or (x, y, z), each turned its own way"""
        P = [(p[0], 0, p[1]) if len(p) == 2 else p for p in pts]
        self.D.add(nm, {"type": "marker", "role": "plant", "at": [at(*p, k * 2.4 % (2 * PI)) for k, p in enumerate(P)], "data": {"kind": kind, **({"species": species} if species else {}), "height": h, "seed": [1 + k % 5 for k in range(len(P))] if len(P) > 1 else 3}}, about=about)

    def things(self, nm, item, places, about=None, **k): self.D.add(nm, {"type": "item", "item": "items/" + item, "at": [at(*p) for p in places], **k}, about=about)

    def pool(self, nm, x, z, w, l, y=0, rim=.45, h=.5, deep=.35, look=("stone/ashlar fine", "limestone"), about=None):
        """a tank on the ground: its rim, its floor and the water in it"""
        M = Mesh(); q = lambda a, v: [(x + s * (w / 2 + a), v, z + t * (l / 2 + a)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        M.rings([q(rim, y - .05), q(rim, y + h), q(0, y + h), q(0, y + .05)], caps=True); self.put(nm, M.part(), look, about)
        self.D.add(nm + " water", flow([(x, y + h - .12, z)], kind="sheet", r=r4(w / 2 - .01), h=r4(l / 2 - .01)))

    def round_pool(self, nm, x, z, r, y=0, rim=.5, h=.5, look=("stone/ashlar fine", "limestone"), about=None, rz=None, n=40):
        M = Mesh(); q = lambda a, v: [(x + p, v, z + s) for p, _, s in ring(r + a, n, 0, (rz or r) + a)]
        M.rings([q(rim, y - .05), q(rim, y + h), q(0, y + h), q(0, y + .05)]); self.put(nm, M.part(), look, about)
        self.D.add(nm + " water", flow([(x, y + h - .12, z)], kind="basin", pts=[r4(v) for p, _, s in ring(r - .01, n, 0, (rz or r) - .01) for v in (p, s)]))

    def wall(self, nm, line, h, t=.6, y=0, look=("stone/ashlar", "limestone"), cap=None, caplook=None, pier=0, about=None):
        """a wall along (x, z) points, a coping on it, a pier every `pier` metres"""
        W, C, N = Mesh(), Mesh(), Mesh()
        for (a, b), (c, d) in zip(line, line[1:]):
            L = math.hypot(c - a, d - b); ux, uz = (c - a) / L, (d - b) / L
            slab = lambda M, e, w, y0, y1, u0=0, u1=L: M.rings([[(a + ux * u - uz * s * w / 2, v, b + uz * u + ux * s * w / 2) for u, s in ((u0 - e, -1), (u1 + e, -1), (u1 + e, 1), (u0 - e, 1))] for v in (y0, y1)])
            slab(W, t / 2 - .01, t, y - .1, y + h); slab(C, t / 2 + .08, t + .22, y + h - .02, y + h + .16)
            for i in range(1, int(L / pier) if pier else 0): u = L * i / int(L / pier); slab(N, 0, t + .36, y - .1, y + h - .03, u - .4, u + .4)
        self.put(nm, W.part(), look, about); self.put(nm + " coping", C.part(), caplook or cap or look)
        if N.V: self.put(nm + " piers", N.part(), look)

    def balustrade(self, nm, runs, y=0, h=1.0, look=("stone/ashlar fine", "limestone"), step=.34, about=None):
        """a rail on turned balusters between posts, along straight runs ((x, z), (x, z))"""
        P, B = Mesh(), Mesh().lathe([(.1, .16), (.06, .24), (.11, h * .42), (.05, h * .7), (.09, h - .18)], 8); pl = []
        for (a, b), (c, d) in runs:
            L = math.hypot(c - a, d - b); ux, uz = (c - a) / L, (d - b) / L; n = max(1, round(L / 3.2))
            bar = lambda u0, u1, w, y0, y1: P.rings([[(a + ux * u - uz * s * w, v, b + uz * u + ux * s * w) for u, s in ((u0, -1), (u1, -1), (u1, 1), (u0, 1))] for v in (y0, y1)])
            bar(.1, L - .1, .17, y - .03, y + .17); bar(.1, L - .1, .17, y + h - .19, y + h - .02)
            for i in range(n + 1): u = L * i / n; bar(u - .2, u + .2, .21, y - .04, y + h)
            m = max(1, round(L / n / step)); pl += [at(a + ux * u, y, b + uz * u) for i in range(n) for k in range(1, m) for u in (L * (i + k / m) / n,) if min(k, m - k) * L / n / m > .28]
        self.put(nm, P.part(), look, about); self.put(nm + " balusters", B.part(at=pl), look)

    def leaf(self, style, x, y, z, yaw, w, h, **k):
        """a door hung at a place, looking along `yaw` (radians, 0: +z); or leaf(style, part=..., near=...): in a part's own doorway"""
        self.doors.append({"at": [r4(x), r4(y), r4(z), r4(math.degrees(yaw))], "w": r4(w), "h": r4(h), "style": style, **k})

    def leaves(self, style, part, near=None, **k): self.doors.append({"part": part, **({"near": near} if near else {}), "style": style, **k})

    def tiered_leaves(self, style, nm):
        """doors in the doorways of a `tiered` part (south +z, north, east, west)"""
        p = self.D.parts[nm]; x, y, z = p["at"][0][:3]; s0, t = p["storeys"][0], p["wall"]["t"]
        for d in p["door"]: a = {"s": 0, "e": PI / 2, "n": PI, "w": -PI / 2}[d["side"]]; r = (s0["l"] if d["side"] in "sn" else s0["w"]) / 2 - t * .7; self.leaf(style, x + r * math.sin(a), y, z + r * math.cos(a), a, d["width"], d["height"])

    def raise_by(self, h):
        """all that stands so far lifted `h`: for a hill, a quay or a bank put under it afterwards"""
        for p in self.D.parts.values():
            if p["type"] == "ring" and "place" not in p: p["y"] = r4(p.get("y", 0) + h)
            else: k = "place" if "place" in p else "at"; p[k] = [[q[0], r4(q[1] + h), *q[2:]] for q in p.get(k, [[0, 0, 0, 0]])]
        for d in self.doors:
            if "at" in d: d["at"][1] = r4(d["at"][1] + h)

    @classmethod
    def around(cls, T):
        """the grounds of a building begun with another kit (masonry.Hall ...): the same parts; its script ends with its own rules after `.rules`, then `.hang()`"""
        S = cls(T.key, T.name); S.D = T.D; return S

    def block(self, nm, x0, z0, x1, z1, y0, y1, look, top=None, about=None):
        """a terrace: a solid piece of ground, its top another stuff than its sides"""
        if top: self.rules.append({"parts": [nm], "surface": "floor", "pattern": top[0], "palette": top[1]})
        self.put(nm, Mesh().box((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y0, y1).part(walked=True), look, about)

    def temple_hall(self, nm, x, z, nx, nz=2, y=0, yaw=0, about=None, **k):
        """a hall of a Chinese temple, red timber under grey tile"""
        if not any(r.get("parts") == ["brackets front", "brackets sides", "architrave"] for r in self.rules):
            self.rules += [{"parts": p, "pattern": q, "palette": c} for p, q, c in ((["roof", "ridge", "ridge beasts"], "roofs/tube tiles", "slate"), (["brackets front", "brackets sides", "architrave"], "painted/caihua", "caihua"), (["columns", "walls"], "materials/lacquer", ["#8f2a1e", "#7a2118", "#a33a2a", "#5f1912"]), (["platform", "front steps", "back steps"], "stone/ashlar fine", "granite"))]
        self.D.add(nm, {"type": "component", "use": "components/chinese-hall", "params": {"nx": nx, "bw": 3.6, "nz": nz, "bd": 4.4, "H": 4.4, "s": .7, "plat": .8, "over": 1.8, **k}, "at": [at(x, y, z, yaw)]}, about=about); self.leaves("chinese-hall", nm + "/walls", **{"from": [x, z]})

    def water(self, nm, x0, z0, x1, z1, y, bed=None, about=None, run=(0, 0)):
        """open water over a rectangle, its bed under it"""
        cx, cz, w, l = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0; self.put(nm + " bed", box(w, l, .3, [at(cx, y - .5, cz)]), ("stone/sand", ["#5f6a58", "#54604f", "#6b7563", "#485244"]))
        self.D.add(nm, flow([(cx, y, cz)], kind="sheet", r=r4(w / 2 - .01), h=r4(l / 2 - .01), run=list(run)), about=about)

    def write(self, about, rules, stone, finish_about="", **extra):
        super().write(about, self.rules + rules, stone, finish_about, **extra); self.hang()

    def hang(self):
        def front(d):                                                                              # (the first is the front, by which the world sets the building: the one that says `front`, or the foremost in the middle that looks along +z)
            p = d["at"][::2] if "at" in d else d.get("near") or d.get("from") or (0, 0); p = p[0] if isinstance(p[0], (list, tuple)) else p
            return "front" not in d, abs(d["at"][3]) > 1 if "at" in d else "near" in d and p[1] <= 0, round(abs(p[0]) / 6), -p[1]
        self.doors.sort(key=front)
        if self.doors: self.doors[0] = {**self.doors[0], "front": round(self.doors[0]["at"][3]) if "at" in self.doors[0] else 0}
        if self.doors: write_json(f"assets/doors/{self.key}.json", {"name": self.name + ": doors", "building": self.key, "_about": f"{self.name}: its doors (code/tools/archgen).", "doors": self.doors}); index_add(("Doors", f"doors/{self.key}"))


def person(h, seed, robe=False):
    """a figure for a relief, `h` tall at x 0: plates for the legs or the robe, the body, the arms, the head"""
    k = seed * 7 % 5; u = (k - 2) * .035; s = -1 if seed % 2 else 1
    low = [(rect(-.17, 0, .17, .55), .08)] if robe else [(rect(-.14, 0, -.03, .52, .05), .06), (rect(.03, 0, .14, .52, -.05), .08)]
    arm = band([(s * .13, .78), (s * (.2 + .03 * k), .6), (s * .1, .5 + .1 * k)], .07, .12)
    return [([(x * h, y * h) for x, y in p], t * h) for p, t in low + [(rect(-.14, .5, .14, .82, u), .1)] + list(arm) + [(oval(u * 1.3, .92, .065, .085), .11)]]


def horse(h, s=1):
    """a horse walking in relief, `h` to its ears, looking along s"""
    P = [(rect(-.42, 0, -.34, .45, .04), .05), (rect(-.24, 0, -.16, .45, -.04), .08), (rect(.16, 0, .24, .45, .04), .05), (rect(.34, .1, .42, .45, -.06), .08), (oval(0, .55, .45, .17, 8), .1), ([(.28, .55), (.45, .58), (.58, .92), (.46, 1.0), (.3, .7)], .1), ([(.48, .98), (.55, .99), (.74, .78), (.68, .72), (.5, .82)], .09), ([(-.42, .62), (-.5, .55), (-.56, .2), (-.5, .2), (-.38, .56)], .05)]
    return [([(s * x * h, y * h) for x, y in p], t * h) for p, t in P]


def crowd(w, h, n=None, seed=1, riders=(), robe=.4):
    """a carved scene `w` wide, its people `h` tall, two rows deep; `riders`: (x) a man on horseback there"""
    n = n or round(w / (h * .36)); out = []; move = lambda P, dx, dy, dt: [([(x + dx, y + dy) for x, y in p], t + dt) for p, t in P]
    for row in (1, 0):
        for i in range(n - row):
            x = -w / 2 + h * .2 + (w - h * .4) * (i + .5 * row) / max(1, n - 1)
            if any(abs(x - r) < h * .62 for r in riders): continue
            q = (i * 5 + seed * 3 + row) % 10; out += move(person(h * (.94 + .012 * (i * 7 % 5)), i + seed + row, q < robe * 10), x, .16 * h * row, .05 * h * (1 - row))
    for r in riders: out += move(horse(h * 1.05), r, 0, .02) + move([q for q in person(h * .8, seed)], r, .5 * h, .08 * h)
    return relief(*out)


def deity(h, arms=4, dance=False, company=2, seed=1):
    """a god carved on a wall, `h` high without his crown: `arms` fanned out behind him, dancing or standing, his company at his knees"""
    t = lambda P, d: ([(x * h, y * h) for x, y in P], d * h); k = arms // 2; out = []
    for s in (-1, 1):
        for i in range(k):
            a = math.radians(-50 + 125 * (i / max(1, k - 1) if k > 1 else .3)); e = (s * (.13 + .17 * math.cos(a)), .76 + .17 * math.sin(a)); g = (e[0] + s * .15 * math.cos(a + .45), e[1] + .15 * math.sin(a + .45)); out += [t(P, d) for P, d in band([(s * .1, .77), e, g], .055, .1 + .008 * i)] + [t(oval(*g, .035, .04), .15)]
    if dance: out += [t(P, d) for L in ([(-.06, .5), (-.24, .36), (-.1, .03), (-.2, .0)], [(.06, .5), (.26, .4), (.2, .14), (.3, .1)]) for P, d in band(L, .11, .15)]
    else: out += [t(rect(-.13, 0, -.02, .52), .13), t(rect(.02, 0, .13, .52), .15)]
    out += [t([(-.13, .48), (.13, .48), (.1, .6), (.16, .8), (.06, .84), (-.06, .84), (-.16, .8), (-.1, .6)], .2), t(rect(-.15, .46, .15, .52), .21), t(oval(0, .92, .075, .09, 8), .22), t([(-.09, .97), (.09, .97), (.075, 1.08), (.03, 1.2), (-.03, 1.2), (-.075, 1.08)], .2)]
    for i in range(company): x = (.42 + .2 * (i // 2)) * (-1) ** i * h; out += [([(x + u, v) for u, v in P], d) for P, d in person(h * .48, seed + i, i % 2)]
    return relief(*out)


def lotus(S, pts):
    """the lotus of a tank: round leaves on the water and above it, a pink flower to every second clump"""
    L, F = Mesh(), Mesh(); [L.lathe([(.01, h), (r, h + .05), (r * .6, h + .02), (.01, h + .03)], 10, u, v) for u, v, r, h in ((0, 0, .5, .0), (.8, .3, .42, .01), (-.5, .7, .46, .005), (.35, -.75, .36, .3), (-.75, -.35, .4, .22))]; [L.box(u, v, .04, .04, -.1, h + .02) for u, v, h in ((.35, -.75, .3), (-.75, -.35, .22), (.1, .55, .55))]; F.lathe([(.03, .52), (.15, .6), (.2, .74), (.13, .86), (.1, .74), (.05, .64), (.01, .64)], 9, .1, .55)
    S.put("lotus leaves", L.part(at=[at(*p, k * 2.4 % 6.28) for k, p in enumerate(pts)]), ("materials/grass", ["#4f7a46", "#447039", "#5f8a54", "#38602f"]), "the lotus of the lake"); S.put("lotus flowers", F.part(at=[at(*p, k * 2.4 % 6.28) for k, p in enumerate(pts)]), "#dd8fa8")


def rocks(pts, seed=1, flat=.75):
    """boulders, one mesh: (x, y, z, size) each a lump of its own shape, a third of it in the ground"""
    M = Mesh()
    for n, (x, y, z, s) in enumerate(pts):
        w = lambda j, q: q * (1 + .22 * math.sin(j * 2.3 + n * 1.7 + seed) + .1 * math.cos(j * 4.1 + n)); M.rings([[(x + s * w(j, q) * math.cos(j * PI / 4 + n), y + v * s * flat, z + s * w(j + 3, q) * math.sin(j * PI / 4 + n) * .85) for j in range(8)] for q, v in ((.75, -.6), (1.0, -.1), (.95, .35), (.6, .8), (.15, .98))])
    return M
