# THE FIRST FARMERS' GREAT STONES, from Orkney to Andalusia (2027-01-01), on passage_tombs.py's and henges.py's pieces:
#   barnenez        Brittany, c. 4800-4200 BC: one cairn in steps, eleven doors          bougon      Poitou, c. 4700-3500 BC: five mounds, one capstone of 90 tonnes
#   knowth          the Boyne, c. 3200 BC: two passages back to back, seventeen small mounds round it
#   maes-howe       Orkney, c. 2800 BC: a square room of flagstone in a ringed mound     menga       Antequera, c. 3700 BC: a hall of slabs under a hill, three pillars in it
#   poulnabrone     the Burren, c. 3800 BC: a thin table on a stone floor                los-millares  Almeria, c. 3100-2200 BC: a wall with round towers, tombs like beehives
#   almendres-cromlech  Alentejo, from c. 6000 BC: egg-shaped stones in two ovals        thornborough-henge  Yorkshire, c. 3500-2500 BC: the middle one of three, white with gypsum
#     python3 code/tools/archgen/megalith_west.py [name...]
# MEASURED, WELL KNOWN and ESTIMATED: in each `about`. The passages are a hand wider and higher than they are, so that one can walk them. THE FRAME: +z the way in.
import math, os, random, sys
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setting
from kit import r4, at, rough_stone, lying_stone
from monument import Site, box, heightfield, lines, rails
from around import Around, EARTH
from meshkit import Mesh, Solid
from passage_tombs import corbel
from henges import Henge, stones, rules
from megalith import bearing_pt

Q = math.pi / 2; O = [at(0, 0, 0)]; TAU = 2 * math.pi
GNEISS = ["#8d8a80", "#77746b", "#a19e93", "#605d55"]; FLAG = ["#9a8d74", "#877a63", "#ada087", "#6b604d"]; LIMES = ["#b5b0a2", "#a19c8e", "#c7c3b6", "#837e72"]; OCHRE = ["#b79a72", "#a48861", "#c8ad86", "#85704f"]
GRASS = {"pattern": "materials/grass", "palette": "lawn", "scale": 2}; SCRUB = {"pattern": "materials/grass", "palette": "epidaurus-scrub", "scale": 1.6}; DRY = lambda pal, k=.8: {"pattern": "stone/field rubble", "palette": pal, "scale": k}; RAW = lambda pal: {"pattern": "stone/sarsen", "palette": pal}


CARVED = {"color": "#d9d5c8", "accent": "#c4bfb0", "pat": "plain", "moss": False}
def signs(ways, r=.012):
    """lines cut in a stone, as light strokes: ways [[(x, y), ...], ...] on the face z = 0"""
    return rails([[*a, 0, *b, 0] for P in ways for a, b in zip(P, P[1:])], r)
def bow(cx, cy, rx, ry, a0, a1, n=10): return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def done(S, about, rules_, pal, era, region, first=("ground",), W=None):
    S.D.first([n for n in first if n in S.D.parts]); S.write(about + " (code/tools/archgen/megalith_west.py)", (W.looks if W else []) + rules_ + [RAW(pal)], {"color": pal[0], "accent": pal[3], "pat": "rubble"}, era=era, region=region)


class Tomb:
    """a way into a mound: a place (x, z) and a turn `yaw` (+z of its own looks out of the door)"""
    def __init__(self, S, nm, x, z, yaw=0.0): self.A, self.nm, self.x, self.z, self.yaw, self.c, self.s = S.D.add, nm, x, z, yaw, math.cos(yaw), math.sin(yaw)
    def at(self, u, y, v, turn=0.0): return at(self.x + u * self.c + v * self.s, y, self.z - u * self.s + v * self.c, self.yaw + turn)
    def own(self, x, z): dx, dz = x - self.x, z - self.z; return dx * self.c - dz * self.s, dx * self.s + dz * self.c
    def passage(self, v0, v1, hw=.62, h=1.95, seed=1, about=None, w=.95, floor=.06, block=.7):
        """from v0 in to v1 (v1 < v0): uprights either side, slabs across, packing behind them; its floor"""
        A, nm, L = self.A, self.nm, v0 - v1; n = max(2, round(L / (w * .96))); R = random.Random(seed)
        for k in range(min(4, n)):
            P = [self.at(s * (hw + .17), 0, v0 - (i + .5) * L / n, Q + R.uniform(-.05, .05)) for i in range(n) for s in (-1, 1) if (i * 2 + (s > 0)) % 4 == k]
            if P: A(f"{nm} uprights {k + 1}", {**rough_stone(w, .34, h, seed=seed * 9 + k, sink=.1, taper=.93, rough=.06, sides=10, n=4.0), "at": P}, about=about if not k else None)
        A(f"{nm} packing", box(block, L, h + .1, [self.at(s * (hw + .28 + block / 2), 0, (v0 + v1) / 2) for s in (-1, 1)]))
        for k in range(2): A(f"{nm} roof {k + 1}", box(2 * hw + 1.3, L / n * .99, .36, [self.at(0, h - .03 + .05 * k, v0 - (i + .5) * L / n) for i in range(n) if i % 2 == k]))
        A(f"{nm} floor", {**box(2 * hw + .5, L + .3, floor, [self.at(0, 0, (v0 + v1) / 2)]), "walked": True}); A(f"{nm} way", {"type": "interior", "plan": {"rect": [2 * hw, r4(L)]}, "height": h, "at": [self.at(0, 0, (v0 + v1) / 2)]})
    def beehive(self, v, R, H, door=.7, dh=1.95, about=None, cells=()):
        """a round room under a corbelled vault, its middle at v; `cells` turns (from the door) of side cells"""
        A, nm = self.A, self.nm; n = 9; h0 = 1.95; rows = [(0, h0, R)] + [(h0 + (H - h0) * i / n, h0 + (H - h0) * (i + 1) / n, R * (1 - ((i + 1) / (n + 1)) ** 1.5) + .12) for i in range(n)]; a0 = math.asin(min(.9, door / R))
        cut = lambda a, y: y < dh and any(abs((a - t + math.pi) % TAU - math.pi) < a0 for t in (0, *cells)); A(f"{nm} chamber", corbel(rows, cut, 32).part(at=[self.at(0, 0, v)]), about=about or "a round room, its roof of slabs each standing in over the last")
        A(f"{nm} cap", box(1.1, 1.1, .3, [self.at(0, H - .04, v)])); A(f"{nm} chamber floor", {"type": "prism", "plan": {"sides": 24, "radius": R + .1}, "height": .07, "at": [self.at(0, 0, v)], "walked": True, "railing": False}); A(f"{nm} room", {"type": "interior", "plan": {"sides": 16, "radius": R}, "height": H, "at": [self.at(0, 0, v)]})


def steps(rows, cells, out=None):
    """A STEPPED CAIRN of dry stone as one block: rows [(top, half width(x))] over x-strips `cells`, each its own floor-to-top"""
    M = Solid()
    for x0, x1 in zip(cells, cells[1:]):
        y0 = 0
        for top, f in rows:
            a = f((x0 + x1) / 2)
            if a: M.add(x0, x1, a[0], a[1], 0, top)
    return M


# ------------------------------------------------ BARNENEZ
def barnenez():
    S = Site("barnenez", "Cairn of Barnenez"); A = S.D.add; A("ground", {**box(124, 92, .3, [at(0, -.3, 0)]), "walked": True}); L = 36.0; N = 40
    def deep(i):                                     # a long body, its ends rounded, the eastern half a little narrower; each step in and up
        def f(x):
            e = L - i * 1.9 - abs(x); w = (12.6 if x < 2 else 10.6) - i * 2.05
            if e <= 0 or w <= 0: return None
            k = math.sqrt(1 - max(0, 1 - e / 5.0) ** 2); return (-w * .92 * k, w * k) if k > .2 else None
        return f
    M = steps([(h, deep(i)) for i, h in enumerate((2.4, 3.9, 5.3, 6.6, 7.8))], [-L + 2 * L * k / N for k in range(N + 1)])
    xs = [-31.0, -26.2, -20.4, -14.9, -9.6, -4.3, 5.4, 11.0, 16.6, 22.1, 27.2]; Ls = [7.0, 8.2, 9.6, 10.6, 11.4, 10.2, 8.6, 9.4, 9.0, 8.0, 6.4]; lin = []
    for k, (x, l) in enumerate(zip(xs, Ls)):
        zf = deep(0)(x)[1]; zi = zf - l; r = 1.25 + .12 * (k % 3)
        M.cut(x - .62, x + .62, zi - .1, zf + .1, 0, 1.95); n = 6
        for i in range(n): q = r * math.cos(Q * (i / n) ** 1.4); M.cut(x - q, x + q, zi - r - q, zi - r + q, 0, 2.1 + .24 * i); M.cut(x - q * .72, x + q * .72, zi - r - q * 1.22, zi - r + q * 1.22, 0, 2.1 + .24 * i)
        lin.append((x, zf)); A(f"room {k + 1}", {"type": "interior", "plan": {"rect": [2.2, r4(l + 2.2)]}, "height": 2.4, "at": [at(x, 0, zi + l / 2 - 1.1)]})
    for i in range(12): u = 2.1 - 1.0 + 9.4 * i / 12; d = 11.6 * (1 - abs(i - 6.2) / 7.2) ** .7 - .6 * (i % 3); M.cut(u, u + 9.4 / 12 + .02, -14, -12.2 + d, 0, 9)
    A("cairn", {**M.part(at=O), "walked": False}, about="THE CAIRN, some thirteen thousand tonnes of dolerite and granite in dry walls, step over step, built in two pushes: the five eastern graves first, of dark stone, six more of pale granite against them")
    for k in range(3): A(f"lintels {k + 1}", {**lying_stone(2.5, .8, .5, seed=30 + k, sink=.0, rough=.06), "at": [at(x, 1.93, z + .12) for i, (x, z) in enumerate(lin) if i % 3 == k]}, about="a slab over each of the ELEVEN DOORS" if k == 0 else None)
    for k in range(4): A(f"door stones {k + 1}", {**rough_stone(.55, .5, 1.95, seed=40 + k, sink=.15, sides=10), "at": [at(x + s * .92, 0, z + .12) for i, (x, z) in enumerate(lin) for s in (-1, 1) if (2 * i + (s > 0)) % 4 == k]})
    R = random.Random(5); A("loose stones", {**rough_stone(.7, .55, .4, seed=50, sink=.05, sides=8, flat_top=False), "at": [at(x, 0, z, R.uniform(0, 3)) for x, z in ((R.uniform(-44, 44), R.choice((-1, 1)) * R.uniform(14.5, 22)) for _ in range(40))]})
    W = Around(S, seed=5); W.heap("quarry's leavings", 90, (-1.5, -21, 13, -10.5), (.9, .6, .4), .9, about="THE WOUND in the north side: a road builder's quarry cut into the cairn in 1954-55 and laid bare the chambers behind, and was stopped"); x, zf = lin[2]; zb = zf - Ls[2] - 2 * 1.49 + .3
    A("carved slab", {**rough_stone(1.25, .26, 1.6, seed=71, sink=.02, rough=.03, sides=12, n=5), "at": [at(x, 0, zb)]}, about="the carved stone of one chamber"); A("signs", {**signs([bow(-.28, 1.2, .16, .2, math.pi, TAU), bow(.25, 1.25, .2, .16, math.pi, TAU), [(-.3, .35), (-.3, .85)], [(-.42, .85), (-.18, .85), (-.14, .68), (-.3, .62)], *[[(.05 + .09 * i, .4 + .07 * (i % 2) + .15 * k) for i in range(6)] for k in range(3)]]), "at": [at(x, 0, zb + .15)]}, about="AXES, HORNS and waves, cut when the stone was new")
    out = lambda x, z: abs(x) > 41 or abs(z) > 24; W.path("path", [(44, 45.9), (44, 19), (-41, 19), (-41, -25), (41, -25), (44, 19)], 2.4, about="the path round it"); W.field_wall("field wall", [[(-61, 45), (-61, -45), (61, -45), (61, 45), (46.5, 45)], [(41.5, 45), (-61, 45)]], about="the heath's old wall")
    W.trees("pines", "pine", 9, W.strew(16, (-58, -42, 58, 42), lambda x, z: abs(x) > 48 or abs(z) > 32, 7), about="sea pines on the headland over the bay of Morlaix"); W.bushes("gorse", W.strew(44, (-58, -42, 58, 42), lambda x, z: (abs(x) > 46 or abs(z) > 28) and math.hypot(x - 44, z - 32) > 14, 2.5), 1.1, about="gorse and broom")
    done(S, "THE CAIRN OF BARNENEZ, Brittany (c. 4800-4200 BC), over the bay of Morlaix, among the oldest great buildings of the world; a road builder had begun to quarry it in 1955 when it was known for what it is. MEASURED (Wikipedia): 72 m long, up to 25 m wide, over 8 m high, ELEVEN chambers, each with its own passage. ESTIMATED: each passage's place and length (7 to 12 m), the steps. The quarry's wound is left in its north side.",
         [{"parts": ["ground"], **GRASS}, {"parts": ["cairn"], **DRY(["#8f887b", "#7a7468", "#a59e90", "#5f5a50"])}, {"parts": ["signs"], **CARVED}], GNEISS, "-4800-today", "France (Brittany)", W=W)


# ------------------------------------------------ BOUGON
def terraces(P, tops, step=1.3, n=40):
    """a mound in steps on the plan P, as one block: each step `step` farther in"""
    from masonry import grow_in
    M = Solid()
    for i, top in enumerate(tops):
        Q_ = grow_in(P, step * i) if i else P; xs = [x for x, _ in Q_]; a, b = min(xs), max(xs)
        for k in range(n):
            x0, x1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n; m = (x0 + x1) / 2; Z = sorted(q[1] + (r[1] - q[1]) * (m - q[0]) / (r[0] - q[0]) for q, r in zip(Q_, Q_[1:] + Q_[:1]) if (q[0] > m) != (r[0] > m))
            if len(Z) > 1 and Z[-1] - Z[0] > .6: M.add(x0, x1, Z[0], Z[-1], 0, top)
    return M


def bougon():
    from osmplan import Site as Map
    S = Site("bougon", "Necropolis of Bougon"); A = S.D.add; ox, oz = 25.0, -52.0; A("ground", {**box(204, 124, .3, [at(0, -.3, 0)]), "walked": True}); mounds = {f.tags["name"][-1]: [(x - ox, z - oz) for x, z in f.outer] for f in Map("bougon", origin=(46.3728, -0.0666)).find() if f.tags.get("name", "")[:8] == "Tumulus " and len(f.tags["name"]) == 9}
    mid = lambda P: tuple((min(q[i] for q in P) + max(q[i] for q in P)) / 2 for i in (0, 1)); lintels = []; put = lambda nm, M, about: A(nm, M.part(at=O), about=about)
    def hall(M, nm, cx, cz, w, l, h, d, edge, slabs=True):
        """a squared room at (cx, cz), its passage out to `edge` on the side d (x: +x, z: +z), uprights along its walls"""
        M.cut(cx - w / 2, cx + w / 2, cz - l / 2, cz + l / 2, 0, h); M.cut(cx, edge + 1, cz - .65, cz + .65, 0, 1.95) if d == "x" else M.cut(cx - .65, cx + .65, cz, edge + 1, 0, 1.95); lintels.append(at(edge - 1.0, 1.93, cz, Q) if d == "x" else at(cx, 1.93, edge - 1.0)); A(f"{nm} room", {"type": "interior", "plan": {"rect": [w, l]}, "height": h, "at": [at(cx, 0, cz)]})
        nw, nl = max(2, round(w / 1.15)), max(2, round(l / 1.15)); P = [(s * (w / 2 - .18), -l / 2 + (k + .5) * l / nl, Q) for s in (-1, 1) for k in range(nl)] + [(-w / 2 + (k + .5) * w / nw, s * (l / 2 - .18), 0) for s in (-1, 1) for k in range(nw)]; P = [q for q in P if not (d == "x" and q[0] > w / 2 - .3 and abs(q[1]) < 1.1 or d == "z" and q[1] > l / 2 - .3 and abs(q[0]) < 1.1)] if slabs else []
        for k in range(3): P[k::3] and A(f"{nm} uprights {k + 1}", {**rough_stone(1.1, .34, h, seed=60 + k, sink=.02, rough=.05, sides=10, n=4), "at": [at(cx + u, 0, cz + v, t) for u, v, t in P[k::3]]})
    def cell(M, nm, cx, cz, edge):
        """a small beehive room and its passage out to +x"""
        M.cut(cx, edge + 1, cz - .62, cz + .62, 0, 1.95); [M.cut(cx - q, cx + q, cz - q, cz + q, 0, 2.0 + .22 * i) for i, q in enumerate((1.35, 1.2, 1.0, .7))]; lintels.append(at(edge - .5, 1.93, cz, Q)); A(f"{nm} room", {"type": "interior", "plan": {"rect": [2.4, 2.4]}, "height": 2.2, "at": [at(cx, 0, cz)]})
    P = mounds["A"]; cx, cz = mid(P); M = terraces(P, (2.35, 3.3, 4.2, 5.0), 1.8); hall(M, "tumulus A", cx, cz, 5.0, 7.8, 2.25, "z", max(z for x, z in P if abs(x - cx) < 9)); put("tumulus A", M, "TUMULUS A, some 40 m across: a hall of slabs, a crowd of two hundred dead once in it")
    A("capstone", {**lying_stone(8.6, 6.0, 1.6, seed=90, sink=.0, rough=.04, sides=16, n=4), "at": [at(cx, 2.2, cz, Q)]}, about="THE CAPSTONE, some ninety tonnes in one piece, on the hall's slabs; an experiment nearby in 1979 moved a stone of 32 tonnes with two hundred people"); A("hall pillar", {**rough_stone(1.6, .5, 2.25, seed=91, sink=.02, sides=10), "at": [at(cx + .3, 0, cz + .4, .1)]})
    P = mounds["F"]; e = lambda z: max(q[0] + (r[0] - q[0]) * (z - q[1]) / (r[1] - q[1]) for q, r in zip(P, P[1:] + P[:1]) if (q[1] > z) != (r[1] > z)); M = terraces(P, (2.3, 2.9, 3.5)); z0, z1 = min(z for _, z in P), max(z for _, z in P); cell(M, "F north", mid(P)[0], z0 + 11, e(z0 + 11)); cell(M, "F south", mid(P)[0] - 1.5, z1 - 10, e(z1 - 10)); put("tumulus F", M, "TUMULUS F, 72 m long, a grave at either end, the southern a beehive from about 4700 BC: older than any pyramid by two thousand years")
    P = mounds["E"]; M = terraces(P, (2.3, 2.8, 3.2)); cx, cz = mid(P); [cell(M, f"E {n}", cx - 1, cz + q, next(x for x in [cx + .25 * k for k in range(60)] if not _in(P, x, cz + q))) for n, q in (("north", -4.5), ("south", 1.5))]; put("tumulus E", M, "tumulus E with two passages side by side to the sunrise"); put("tumulus B", terraces(mounds["B"], (1.1, 1.9)), "tumulus B, long and low")
    cx, cz, r = -1.3 - ox, -44.5 - oz, 12.2; M = terraces([(cx + r * math.sin(TAU * k / 36), cz + r * math.cos(TAU * k / 36)) for k in range(36)], (2.35, 3.1, 3.9, 4.7), 1.7); hall(M, "tumulus C", cx, cz, 2.6, 2.6, 2.15, "z", cz + r); put("tumulus C", M, "TUMULUS C, a round mound with one small grave"); A("tumulus C roof", {**lying_stone(4.2, 4.0, .6, seed=93, sink=0, rough=.04, n=4), "at": [at(cx, 2.1, cz)]})
    K = Solid(); X0, X1, Z0, Z1 = 8.2 - ox, 26.2 - ox, -60 - oz, -23.5 - oz; K.add(X0, X1, Z0, Z1, 0, 1.9); K.add(X0 + 1, X1 - 1, Z0 + 1, Z1 - 1, 1.9, 2.1); [K.add(X0 + 7.5, X0 + 10.5, Z1 + .34 * i, Z1 + .36 + .34 * i, 0, 1.9 - .19 * (i + 1)) for i in range(9)]; A("platform", {**K.part(at=O), "walked": True}, about="THE PLATFORM built against its east side, 18 by 36 m, walled and filled with stone, for rites over the dead")
    A("lintels", {**lying_stone(2.5, .8, .5, seed=7, sink=0), "at": lintels}); W = Around(S, seed=8); W.path("path", [(x - ox, z - oz) for x, z in ((-34, 8), (-36, -20), (-23, -29), (-11, -24), (5, -18.5), (28, -16), (60, -15), (91, -13))], 2.4, about="the path from mound to mound"); W.path("path by F", [(x - ox, z - oz) for x, z in ((116, -14), (122, -33), (126, -50), (126, -68), (120, -84), (110, -98))], 2.0); W.path("path to E", [(x - ox, z - oz) for x, z in ((84, -16), (85, -60), (81, -80))], 1.8)
    def clear(x, z): return all(not _in(P, x, z) and min(math.dist((x, z), q) for q in P) > 7 for P in mounds.values()) and not (-58 < x < 100 and 24 < z < 44) and not (-68 < x < -46 and z > 14) and not (85 < x) and not (52 < x < 66 and z > -34) and min(math.hypot(x - a, z - b) for a, b in ((-69, -2), (-26, 8), (-8, 8))) > 14
    W.trees("oaks", "oak", 13, W.strew(46, (-98, -58, 98, 58), lambda x, z: clear(x, z) and (z > 46 or z < -40 or x < -96 or 20 < x < 60 or x < -92), 7.5), about="the oak wood in the bend of the brook that hid them until 1840"); W.trees("hazels", "hazel", 4, W.strew(20, (-98, -58, 98, 58), clear, 6)); W.rope("field fence", [[(-61, 61), (-101, 61), (-101, -61), (101, -61), (101, 61), (-57, 61)]], 1.05, 3.0, bars=(.45, .95), about="post and wire round the meadow")
    done(S, "THE NECROPOLIS OF BOUGON, Poitou (c. 4700-3500 BC): five mounds of dry stone in the bend of a brook, graves for twelve hundred years. MEASURED ((c) OpenStreetMap contributors, ODbL; osm/bougon.json): every mound's outline and place, C's platform of 18 by 36 m. WELL KNOWN: the hall of A 7.8 by 5 m under a CAPSTONE of some 90 tonnes, F's oldest grave from about 4700 BC. ESTIMATED: the steps and heights, the chambers' places. B's four small graves are closed. +x the east, +z the south.",
         [{"parts": ["ground"], **GRASS}, {"parts": ["tumulus A", "tumulus F", "tumulus B", "tumulus E", "tumulus C", "platform"], **DRY(LIMES)}], LIMES, "-4700-today", "France (Poitou)", W=W)
def _in(P, x, z): return sum((q[1] > z) != (r[1] > z) and x < q[0] + (z - q[1]) * (r[0] - q[0]) / (r[1] - q[1]) for q, r in zip(P, P[1:] + P[:1])) % 2 == 1


# ------------------------------------------------ KNOWTH
def knowth():
    S = Site("knowth", "Knowth"); A = S.D.add; G = random.Random(127); RX, RZ, H = 42.5, 47.5, 10.6
    rim = lambda x, z: math.hypot(x / RX, z / RZ); E = Tomb(S, "eastern", 0, 0, 0); W = Tomb(S, "western", 0, 0, math.pi); vE, vW = RZ - 2.6, RZ - 2.6; dro = 6.2
    def f(x, z):
        r = rim(x, z)
        if r >= 1: return 0.0
        return 1.15 + (H - 1.15) * (1 - r ** 2.3) ** .8 - .5 * math.exp(-((r - .25) / .1) ** 2) + .1 * math.sin(x * .3) * math.cos(z * .27)
    hx = [-1.45, 1.45]; zc = RZ - dro - 2.2; xs = lines(-RX - .6, RX + .6, 2.6, *hx); zs = lines(-RZ - .6, RZ + .6, 2.6, zc, -zc); A("ground", {"type": "prism", "plan": {"sides": 72, "radius": 88}, "height": .05, "at": [at(0, 0, 0)], "walked": True, "railing": False}, about="the ridge over the Boyne")
    M, n, rs = Mesh(), 120, [1, .97, .92, .85, .76, .65, .5, .35, .2, .08]          # the mound on rings about its middle, a cleft left open before each passage
    V = []; cleft = lambda b: abs(math.sin(b)) * RX < 1.5
    from passage_tombs import Skin
    K = Skin(); P = lambda b, r: (lambda x, z: (x, f(x * .9999, z * .9999) if r < 1 else 1.1, z))(RX * r * math.sin(b), RZ * r * math.cos(b)); q0 = math.asin(1.5 / RX); base = [TAU * k / n for k in range(n)]; B = sorted([b for b in base if abs(math.sin(b)) * RX > 1.9] + [q0, TAU - q0, math.pi - q0, math.pi + q0])
    for b0, b1 in zip(B, B[1:] + [B[0] + TAU]):
        open_ = abs(math.sin((b0 + b1) / 2)) * RX < 1.45
        for r0, r1 in zip(rs, rs[1:]):
            if open_ and r1 > zc / RZ - .03: continue
            K.poly(P(b0, r0), P(b1, r0), P(b1, r1), P(b0, r1))
        K.poly(P(b0, rs[-1]), P(b1, rs[-1]), (0, f(0, 0), 0))
    A("mound", K.part(walked=True), about="THE GREAT MOUND, turf over layers of sods, clay, shale and river stones; a village of Irish kings stood on top of it three thousand years later")
    for T, nm, L, hall in ((E, "eastern", 34.0, True), (W, "western", 31.0, False)):
        v0 = vE; v1 = v0 - L; T.passage(v0 - 4.6, v1, seed=3 if hall else 8, about="THE EASTERN PASSAGE, 40 m with its room, the longest of its time" if hall else "THE WESTERN PASSAGE, back to back with the other: the sun sets into it at the equinoxes", w=1.3, block=1.0)
        if hall: T.beehive(v1 - 1.75, 1.9, 5.6, door=.62, about="THE EASTERN CHAMBER, a cross under a corbelled vault 6 m high", cells=(Q, math.pi, -Q))
        else: T.A("western end", box(3.0, .5, 2.3, [T.at(0, 0, v1 - .25)]))
        if hall:
            for t, nm_ in ((Q, "right"), (math.pi, "back"), (-Q, "left")):
                c, s = math.cos(t), math.sin(t); pt = lambda u, v, y, turn=0.0: T.at(u * c + v * s, y, v1 - 1.75 - u * s + v * c, t + turn); A(f"cell {nm_} sides", box(.4, 1.7, 2.0, [pt(q * 1.0, 2.55, 0) for q in (-1, 1)])); A(f"cell {nm_} back", box(2.4, .4, 2.0, [pt(0, 3.55, 0)])); A(f"cell {nm_} roof", box(2.7, 2.2, .35, [pt(0, 2.75, 1.98)])); A(f"cell {nm_} floor", {**box(1.7, 1.9, .06, [pt(0, 2.6, 0)]), "walked": True})
            A("basin", Mesh().lathe([(.9, .06), (.95, .5), (.8, .62), (.5, .42), (0, .36)], 20).part(at=[T.at(3.0, 0, v1 - 1.75)]), about="THE BASIN of the right-hand cell, carved all over, too large ever to have come in by the passage")
        # the cleft before it: dry walls up to the turf, the head wall over the first slab
        for s in (-1, 1):
            m = Mesh(); zz = [zc - .2 + (RZ + .2 - zc) * k / 6 for k in range(7)]; m.rings([[(s * a, y, z) for a, y in ((1.3, 0), (1.3, max(.3, f(1.5, min(z, RZ * .97)) + .02)), (1.75, max(.3, f(1.5, min(z, RZ * .97)) + .02)), (1.75, 0))] for z in zz]); A(f"{nm} cleft {'right' if s > 0 else 'left'}", m.part(at=[T.at(0, 0, 0)]))
        A(f"{nm} head wall", box(3.4, .6, r4(f(0, zc) - 2.2), [T.at(0, 2.25, zc - .25)])); A(f"{nm} cheeks", box(.9, .6, 2.3, [T.at(s * 1.15, 0, zc - .25) for s in (-1, 1)])); A(f"{nm} cleft floor", {**box(2.7, 9.0, .05, [T.at(0, 0, zc + 4.2)]), "walked": True})
        A(f"{nm} standing stone", {**rough_stone(.8, .5, 2.4, seed=44 + hall, flat_top=False), "at": [T.at(.0, 0, RZ + 7.5)]})
    per = 127; P = [TAU * (k + .5) / per for k in range(per)]
    for g in range(5): A(f"kerbstones {g + 1}", {**lying_stone(2.15, .75, (1.25, 1.45, 1.1, 1.6, 1.3)[g], seed=20 + g, sink=.1, rough=.08, sides=12), "at": [at((RX + .2) * math.sin(b), 0, (RZ + .2) * math.cos(b), math.atan2(math.sin(b) / RX, math.cos(b) / RZ)) for k, b in enumerate(P) if k % 5 == g and abs(math.sin(b)) * RX > 1.6]}, about="A HUNDRED AND TWENTY-SEVEN KERBSTONES, most of them carved: a quarter of all the megalithic art of Europe is here" if g == 0 else None)
    for i, s in enumerate((1, -1)): A(f"entrance stone {i + 1}", {**lying_stone(2.9, .8, 1.15, seed=33 + i, sink=.1, rough=.04, n=4), "at": [at(0, 0, s * (RZ + 2.7))]}, about="THE ENTRANCE STONE with its upright groove: two stones to step round" if i == 0 else None)
    # seventeen satellites
    sat = [(.28, 9, 62), (.62, 7.5, 61), (.95, 6.5, 58), (1.35, 8, 58), (1.75, 7, 57), (2.1, 9.5, 62), (2.5, 6.5, 60), (2.82, 7.5, 62), (3.55, 8, 63), (3.9, 6, 60), (4.22, 9, 62), (4.6, 7, 58), (4.95, 6.5, 57), (5.28, 8.5, 60), (5.62, 6.5, 60), (5.9, 7.0, 62), (.47, 5.5, 75)]
    dome = Mesh().lathe([(1.0, 0), (.99, .1), (.9, .17), (.72, .255), (.45, .33), (.2, .36), (0, .365)], 36)
    for k, rr in enumerate(sorted({r for _, r, _ in sat})): m = Mesh(); m.V = [(x * rr, y * rr, z * rr) for x, y, z in dome.V]; m.F = dome.F; A(f"small mounds {k + 1}", {**m.part(at=[at(d * math.sin(b), 0, d * math.cos(b)) for b, r, d in sat if r == rr]), "walked": True}, about="SEVENTEEN SMALL MOUNDS crowd about the great one, some older than it" if k == 0 else None)
    pts = [(d * math.sin(b) + (r + .1) * math.sin(t), d * math.cos(b) + (r + .1) * math.cos(t), t) for b, r, d in sat for t in [TAU * i / round(r * 4.2) for i in range(round(r * 4.2))]]
    for g in range(3): A(f"small kerbs {g + 1}", {**lying_stone(1.45, .5, (.6, .75, .5)[g], seed=70 + g, sink=.1, rough=.1, sides=10), "at": [at(x, 0, z, t) for i, (x, z, t) in enumerate(pts) if i % 3 == g]})
    A("timber circle", {"type": "column", "radius": .16, "height": 2.6, "sides": 8, "at": [at(8 + 4.2 * math.sin(TAU * k / 21), 0, 57.0 + 4.2 * math.cos(TAU * k / 21)) for k in range(21)]}, about="THE TIMBER CIRCLE before the eastern door, c. 2500 BC, set up again")
    done(S, "KNOWTH in the bend of the Boyne, Ireland (c. 3200 BC), Newgrange's neighbour and a little larger. MEASURED (Wikipedia and knowth.com): some 95 m across its longer way and 10 to 12 m high, 127 KERBSTONES, two passage tombs back to back, at least SEVENTEEN small mounds round it. ESTIMATED: the passages' courses (drawn straight; the western bends), the small mounds' places. +z the east. NOT BUILT: the carvings stone by stone, the medieval cellars in the mound.",
         [{"parts": ["mound", "ground", *[f"small mounds {k}" for k in range(1, 12) if f"small mounds {k}" in S.D.parts]], **GRASS}, {"parts": ["eastern chamber", "eastern cleft left", "eastern cleft right", "western cleft left", "western cleft right", "eastern head wall", "western head wall", "eastern cheeks", "western cheeks"], **DRY(GNEISS, .7)}, {"parts": ["timber circle"], "color": "#8b7a62", "accent": "#6f614d", "pat": "wood"}, {"parts": ["eastern cleft floor", "western cleft floor", "eastern floor", "western floor", "eastern chamber floor"], "pattern": "stone/pebbles", "palette": "gravel"}], GNEISS, "-3200-today", "Ireland")


# ------------------------------------------------ MAES HOWE
RUNES = {"a": [[(.5, 0), (.5, 2)], [(0, 1.3), (1, .8)]], "b": [[(0, 0), (0, 2), (.8, 1.5), (0, 1), (.8, .5), (0, 0)]], "e": [[(.5, 0), (.5, 2)], [(.2, .9), (.8, 1.2)]], "f": [[(0, 0), (0, 2)], [(0, .8), (.9, 1.9)], [(0, .3), (.9, 1.3)]], "g": [[(0, 0), (0, 2)], [(0, 1), (.8, 1.9)], [(.4, .9), (.6, 1.1)]], "h": [[(.5, 0), (.5, 2)], [(.1, .6), (.9, 1.4)], [(.1, 1.4), (.9, .6)]], "i": [[(.5, 0), (.5, 2)]],
         "k": [[(0, 0), (0, 2)], [(0, 1), (.8, 1.9)]], "l": [[(0, 0), (0, 2), (.8, 1.4)]], "m": [[(.5, 0), (.5, 2)], [(0, 2), (.5, 1.3), (1, 2)]], "n": [[(.5, 0), (.5, 2)], [(0, .8), (1, 1.3)]], "o": [[(.3, 0), (.3, 2)], [(.3, 1.5), (.9, 1.1)], [(.3, 1), (.9, .6)]], "r": [[(0, 0), (0, 2), (.8, 1.5), (0, 1), (.8, 0)]], "s": [[(.2, 2), (.2, 1), (.8, 1), (.8, 0)]], "t": [[(.5, 0), (.5, 2)], [(0, 1.5), (.5, 2), (1, 1.5)]], "u": [[(0, 0), (0, 2), (.8, 1.3), (.8, 0)]], " ": []}


def maeshowe():
    S = Site("maes-howe", "Maes Howe"); A = S.D.add; R0, H = 17.5, 7.3; f = lambda x, z: (lambda r: 0 if r >= 1 else H * (1 - r ** 2.1) ** .78)(math.hypot(x, z) / R0); pad = 34.0
    T = Tomb(S, "passage", 0, 0); zo = 14.0; zi = 2.35; a = .62; hole = lambda x, z: abs(x) < 1.0 and z > zo - .05
    def land(x, z):
        r = math.hypot(x, z); k = .0 if abs(x) < 2.0 and z > 0 else 1
        return max(.02, f(x, z)) + (.9 * math.exp(-((r - 52.5) / 2.0) ** 2)) * k + .35
    X = lines(-60, 60, 2.0, -1.05, 1.05, -2.2, 2.2); g = lambda x, z: max(.02, land(x, z) - (.33 * max(0, 1 - (abs(math.hypot(x, z) - 43) / 7.5) ** 2)) * (1 if abs(x) > 2.1 or z < 0 else 0))
    A("ground", heightfield(X, lines(-60, 60, 2.0, zo, zo - .05), lambda x, z: 0 if max(abs(x), abs(z)) > 59.9 else max(.0, g(x, z)) if not (abs(x) < 1.06 and z > zo - .02) else .35, holes=lambda x, z: abs(x) < 1.05 and zo - .06 < z < zo), about="THE MOUND, 35 m across, on a level platform in a broad ring ditch, a bank outside it, among the fields of Orkney")
    b = .35; T.A = lambda n, d, about=None: S.D.add(n, {**d, "at": [[p[0], r4(p[1] + b), p[2], p[3]] for p in d["at"]]}, about)
    L = zo - zi; T.A("passage walls", box(.55, L + 1.5, 2.02, [at(s * (a + .275), 0, (zo + zi) / 2 + .75) for s in (-1, 1)]), about="THE PASSAGE: each side one slab of flagstone 5.6 m long and some 3 tonnes, the sun of midwinter setting straight down it"); T.A("passage roof", box(2.5, L + .4, .4, [at(0, 2.0, (zo + zi) / 2 + .2)])); T.A("passage floor", {**box(1.5, L + 3.5, .05, [at(0, 0, (zo + zi) / 2 + 1.5)]), "walked": True}); T.A("way", {"type": "interior", "plan": {"rect": [1.2, L]}, "height": 1.9, "at": [at(0, 0, (zo + zi) / 2)]})
    for s in (-1, 1): m = Mesh(); m.rings([[(s * p, y, z) for p, y in ((1.0, 0), (1.0, h), (1.5, h), (1.5, 0))] for z, h in ((zo - .4, 2.75), (zo + 1.6, 1.3), (zo + 3.4, .15))]); T.A(f"way in {'right' if s > 0 else 'left'}", m.part(at=O))
    T.A("over the door", box(3.0, .5, 1.1, [at(0, 2.2, zo - .2)]))
    M = Solid(); C = 2.35; o = 4.6; M.add(-o, o, -o, o - 1.0, 0, 5.2); M.cut(-C, C, -C, C, 0, 1.45); n = 15
    for i in range(n): q = C - 1.72 * ((i + .6) / n) ** 1.25; M.cut(-q, q, -q, q, 1.45 + 3.0 * i / n - .01, 1.45 + 3.0 * (i + 1) / n)
    M.cut(-a, a, C - .6, o + 1, 0, 2.02); [M.cut(s * (C - .1), s * (C + 1.75), -.7, .8, .78, 1.75) for s in (-1, 1)]; M.cut(-.75, .75, -C - 1.7, -C + .1, .78, 1.75)
    for sx in (-1, 1):
        for sz in (-1, 1): M.add(sx * C, sx * (C - .72), sz * C, sz * (C - .72), 0, 2.9)
    T.A("chamber", M.part(at=O), about="THE ROOM, 4.7 m square, flagstones laid so true that no knife goes between them, corbelled in from every side; four buttresses in its corners, each faced with a STANDING STONE; three cells in its walls, their blocking stones on the floor. Norsemen broke in through the roof in the 12th century and scratched thirty lines of runes")
    T.A("corner stones", box(.16, .75, 2.9, [at(sx * (C - .78), 0, sz * (C - .36)) for sx in (-1, 1) for sz in (-1, 1)])); T.A("capstones", box(3.0, 3.0, .35, [at(0, 4.42, 0)])); T.A("chamber floor", {**box(4.7, 4.7, .05, [at(0, 0, 0)]), "walked": True}); T.A("blocks", box(.95, .8, .6, [at(1.9, 0, .05, Q), at(-1.9, 0, .1, Q), at(.1, 0, -1.9, 0)]), about="the stones that closed the cells"); T.A("room", {"type": "interior", "plan": {"rect": [4.7, 4.7]}, "height": 4.4, "at": [at(0, 0, 0)]})
    U = lambda s: [[(x * .085 + i * .13 + a, y * .2 + b) for x, y in P] for i, c in enumerate(s) for P in RUNES[c] for a, b in ((0, 0),)]; mv = lambda ways, x, y: [[(a + x, b_ + y) for a, b_ in P] for P in ways]
    T.A("runes", {**signs([w for k, s in enumerate(("tholfr kolbeinsson", "ingibiorh", "iorsalafarar brutu", "ottarfila", "arnfithr matr")) for w in mv(U(s), -1.45 + .35 * (k % 3), 1.05 - .28 * k)], .007), "at": [at(C - .012, .75, -1.0, -Q)]}, about="THE RUNES: thirty lines of them, from a winter night of the 1150s: 'Jerusalem-farers broke this howe', 'Ingibjorg, the fair widow'")
    lion = [bow(0, 0, .2, .085, 0, TAU, 14), bow(.25, .09, .07, .07, 0, TAU, 10), [(.3, .07), (.38, .06), (.34, .02)], *[[(x, -.06), (x + .02, -.17), (x + .06, -.17)] for x in (-.14, -.07, .08, .15)], [(-.2, .03), (-.3, .1), (-.24, .19), (-.12, .15), (-.02, .2)], [(.19, .1), (.1, .02), (.16, .06)]]
    T.A("lion", {**signs(lion, .006), "at": [at(C - .78 - .09, 1.35, C - .36, -Q)]}, about="THE MAESHOWE LION, or dragon, looking back over its shoulder, a hand long"); W = Around(S, lambda x, z: 0 if max(abs(x), abs(z)) > 59.9 else max(.0, g(x, z)) if not (abs(x) < 1.06 and z > zo - .02) else .35, seed=3)
    W.path("path", [(0, 59.5), (0, 19.5)], 1.7, {"pattern": "stone/pebbles", "palette": "gravel", "moss": False}, about="the gravel path to the door"); W.rope("farm fence", [[(-1.6, 58), (-58, 58), (-58, -58), (58, -58), (58, 58), (1.6, 58)]], 1.1, 2.8, bars=(.3, .6, .95), about="the fence that keeps the sheep off")
    done(S, "MAES HOWE, Orkney (c. 2800 BC), the finest chambered tomb of north-west Europe. WELL KNOWN: the mound 35 m across and 7.3 m high in a ring ditch, the ditch 14 m wide and a hundred across ((c) OpenStreetMap contributors, ODbL; osm/maes-howe.json), a passage of some 11 m in line with the midwinter sunset, a room 4.7 m square of flagstone with four corner buttresses and three cells raised over the floor; Norse RUNES. ESTIMATED: the ditch's depth and the bank, the corbels' curve, the cells' sizes. The runes are some of the thirty lines, the white head of the vault is the repair of 1861 and later. +z the way in.",
         [{"parts": ["ground"], **GRASS}, {"parts": ["chamber"], "pattern": "stone/rubble long", "palette": FLAG, "scale": 1.3, "below": 3.45}, {"parts": ["chamber", "capstones"], "color": "#e4e0d4", "accent": "#d2cdbf", "pat": "plaster", "moss": False}, {"parts": ["runes", "lion"], **CARVED}, {"parts": ["way in left", "way in right", "over the door"], **DRY(FLAG, .7)}], FLAG, "-2800-today", "Scotland (Orkney)", W=W)


# ------------------------------------------------ MENGA
def menga():
    S = Site("menga", "Dolmen of Menga"); A = S.D.add; R0, H = 25.0, 7.2; zo, zi = 24.6, -2.9; b = .2
    f = lambda x, z: (lambda r: 0 if r >= 1 else H * (1 - r ** 2.4) ** .7)(math.hypot(x, z - 2) / R0)
    w = lambda z: 1.55 + 1.5 * min(1, max(0, (19.5 - z) / 8)) - (.5 * max(0, (z * -1 + 1) / 4)); h = lambda z: 2.85 + .6 * min(1, max(0, (18 - z) / 18)); zc = 18.9
    vx, vz, vR, vz1 = -66.0, -6.0, 24.0, 12.6; f2 = lambda x, z: (lambda r: 0 if r >= 1 else 4.4 * (1 - r ** 2.4) ** .7)(math.hypot(x - vx, z - vz) / vR); X0, X1, Z0, Z1 = -100, 38, -36, 48
    def land(x, z):
        if x < X0 + .1 or x > X1 - .1 or z < Z0 + .1 or z > Z1 - .1: return 0
        return b - .02 if abs(x) < 3.05 and zc + .01 < z < 40 or abs(x - vx) < 1.35 and vz1 + .01 < z < 40 else max(b, f(x, z) + b, f2(x, z) + b)
    A("ground", heightfield(lines(X0, X1, 2.4, -3.1, 3.1, -1.7, 1.7, vx - 1.4, vx + 1.4), lines(Z0, Z1, 2.4, zc, zc + .05, vz1, vz1 + .05), land, holes=lambda x, z: abs(x) < 3.1 and zc < z < zc + .05 or abs(x - vx) < 1.4 and vz1 < z < vz1 + .05), about="THE MOUND, 50 m across, thrown up over the hall")
    R = random.Random(12); Z = [18.2, 15.9, 13.6, 11.2, 8.8, 6.4, 3.9, 1.4, -1.0]
    for s in (-1, 1):
        for i, z in enumerate(Z + [20.6, 22.8]): A(f"upright {'right' if s > 0 else 'left'} {i + 1}", {**rough_stone(2.5, .75, h(z), seed=100 + i * 2 + (s > 0), sink=.3, taper=.97, rough=.03, sides=14, n=5), "at": [at(s * (w(z) + .36), b, z, Q - s * math.atan((w(z - 1) - w(z + 1)) / 2))]}, about="THE WALLS, slabs of a soft sandstone up to 150 tonnes, leaning in a little" if s < 0 and i == 0 else None)
    A("back stone", {**rough_stone(5.0, .9, 3.5, seed=130, sink=.3, rough=.03, taper=.97, n=5), "at": [at(0, b, zi - .5)]}, about="one stone closes the end; behind it a shaft goes down 19 m")
    for k, (z, l) in enumerate(((17.3, 3.9), (12.9, 4.6), (8.1, 4.8), (3.3, 4.7), (-1.3, 4.6))): A(f"capstone {k + 1}", {**lying_stone(2 * w(z) + 2.6, l * 1.02, 1.5 + .25 * (k > 2), seed=140 + k, sink=.0, rough=.02, sides=14, n=6), "at": [at(0, b + h(z) - .12, z)]}, about="THE CAPSTONES, five; the last is reckoned at a hundred and fifty tonnes or more, the heaviest stone moved in Europe's Stone Age" if k == 0 else None)
    for k, z in enumerate((10.6, 5.8, 1.0)): A(f"pillar {k + 1}", {**rough_stone(.95, 1.1, h(z) - .0, seed=150 + k, sink=.2, taper=.95, rough=.03, sides=12, n=5), "at": [at(0, b, z)]}, about="THREE PILLARS down the middle, under the joints of the roof: nothing else like them is known" if k == 0 else None)
    top = lambda z: max(.5, min(h(z) + .2, f(3.4, z) + .12)) if z > zc else h(z) + .2
    for s in (-1, 1): m = Mesh(); m.rings([[(s * (w(z) + q), b + y, z) for q, y in ((.62, -.1), (.62, top(z)), (1.9, top(z)), (1.9, -.1))] for z in (24.4, 23, 21.5, 20, 19.0, 15, 11, 7, 3, -1, -4)]); A(f"packing {'right' if s > 0 else 'left'}", m.part(at=O))
    A("brow", {**lying_stone(6.2, 1.2, 1.6, seed=160, sink=.1, rough=.05), "at": [at(0, b + 4.0, zc - .2)]}); A("hall floor", {**box(7.0, 30.5, .06, [at(0, b - .02, 9.6)]), "walked": True}); A("hall", {"type": "interior", "plan": {"rect": [5.6, 22]}, "height": 3.4, "at": [at(0, b, 8.2)]})
    A("shaft", Mesh().rings([[(q * math.cos(u), v, q * math.sin(u)) for q, v in ((.78, 0), (1.02, 0), (1.02, .22), (.78, .22))] for u in [TAU * i / 24 for i in range(24)]], loop=True).part(at=[at(0, b + .03, -1.2)]), about="THE SHAFT at the back, a metre and a half across and 19 m deep, found in 2005 under the floor; a grating lies over it"); A("shaft's dark", {"type": "column", "radius": .8, "height": .03, "sides": 24, "at": [at(0, b + .04, -1.2)]}); A("shaft grating", {**rails([[q * .2, .2, -math.sqrt(.8 ** 2 - (q * .2) ** 2), q * .2, .2, math.sqrt(.8 ** 2 - (q * .2) ** 2)] for q in range(-3, 4)], .018), "at": [at(0, b + .03, -1.2)]})
    V = Tomb(S, "Viera", vx, vz); A_ = V.A; V.A = lambda n, d, about=None: A_(n, {**d, "at": [[p[0], r4(p[1] + b), *p[2:]] for p in d["at"]]}, about); V.passage(vz1 - vz + .6, .9, .68, 2.05, 21, "THE DOLMEN OF VIERA, seventy metres off: a passage of 21 m between slabs, sharp-edged and smooth, under a mound of its own", 1.5); V.A("Viera room", Mesh().box(-1.35, 0, .4, 1.9, 0, 2.1).box(1.35, 0, .4, 1.9, 0, 2.1).box(0, -1.1, 3.1, .4, 0, 2.1).part(at=[V.at(0, 0, 0)])); V.A("Viera capstone", {**lying_stone(3.6, 3.2, .55, seed=170, sink=0, rough=.03, n=6), "at": [V.at(0, 2.08, -.1)]}); V.A("Viera door stone", Mesh().box(-.98, .85, .6, .3, 0, 2.1).box(.98, .85, .6, .3, 0, 2.1).part(at=[V.at(0, 0, 0)]), about="the slab at the room's mouth, a square door cut through it"); V.A("Viera room floor", {**box(2.5, 2.4, .05, [V.at(0, 0, 0)]), "walked": True}); V.A("Viera brow", {**lying_stone(3.4, .9, .9, seed=171, sink=0, rough=.05), "at": [V.at(0, 2.35, vz1 - vz + .1)]})
    for s in (-1, 1): m = Mesh(); m.rings([[(s * p, y, z) for p, y in ((.95, -.1), (.95, h_), (1.75, h_), (1.75, -.1))] for z, h_ in ((vz1 - vz - .3, 3.0), (vz1 - vz + 2.6, 1.9), (vz1 - vz + 5.4, .4))]); V.A(f"Viera cleft {'right' if s > 0 else 'left'}", m.part(at=[V.at(0, 0, 0)]))
    W = Around(S, land, seed=6); W.path("path", [(0, 47.4), (0, 24.5)], 3.0, about="the path to the hall"); W.path("path to Viera", [(0, 40), (vx, 40), (vx, 18.5)], 2.2); far = lambda x, z: math.hypot(x, z - 2) > 27 and math.hypot(x - vx, z - vz) > 26 and not (abs(x) < 5 and z > 20) and not (z > 36.5 and z < 43.5) and not (abs(x - vx) < 4 and z > 0)
    W.trees("olives", "olive", 5, W.strew(26, (X0 + 3, Z0 + 3, X1 - 3, Z1 - 2), far, 6.5), about="olives of Antequera's plain"); W.trees("cypresses", "cypress", 9, [(s * 6.5, z) for s in (-1, 1) for z in (30, 34.5)]); W.bushes("rosemary", W.strew(30, (X0 + 3, Z0 + 3, X1 - 3, Z1 - 2), far, 3), .7)
    done(S, "THE DOLMEN OF MENGA, Antequera (c. 3700 BC), among the largest halls ever built of raw slabs, looking not at a sunrise but at the mountain of La Peña that lies in the plain like a sleeping face. WELL KNOWN: 27.5 m long, 6 m wide, up to 3.5 m high, five capstones on slab walls and three pillars, under a mound 50 m across. Beside it the DOLMEN OF VIERA under its own mound; the third, El Romeral, lies 1.7 km off. ESTIMATED: each slab's shape, Viera's place to the metre; the shaft is closed by its grating. +z the way in.",
         [{"parts": ["ground"], **SCRUB}, {"parts": ["hall floor"], "pattern": "stone/sand", "palette": OCHRE}, {"parts": ["shaft's dark"], "color": "#1d1a16", "accent": "#14120f", "pat": "plain", "moss": False}, {"parts": ["shaft grating"], "color": "#55504a", "accent": "#3d3934", "pat": "metal", "moss": False}, {"parts": ["packing right", "packing left", "Viera cleft left", "Viera cleft right", "Viera packing"], **DRY(OCHRE, .7)}], OCHRE, "-3700-today", "Spain (Andalusia)", W=W)


# ------------------------------------------------ POULNABRONE
def poulnabrone():
    S = Site("poulnabrone", "Poulnabrone Dolmen"); A = S.D.add; R = random.Random(9); K = Solid(); x = -21.0
    while x < 21:                                                 # the limestone pavement: blocks (clints) between cracks (grikes)
        w = R.uniform(1.0, 2.1); z = -17.0 + R.uniform(0, 1.5)
        while z < 17:
            l = R.uniform(1.4, 3.4); t = .28 + R.uniform(-.05, .05) - (.06 if math.hypot(x, z) < 4 else 0); (math.hypot(x / 21, z / 17) < 1.04 and R.random() > .05 or math.hypot(x, z) < 7) and K.add(x + .05, min(21, x + w - .05), z + .05, min(17.5, z + l - .05), 0, t); z += l
        x += w
    A("bed", {**box(60, 50, .16, [at(0, 0, 0)]), "walked": True}); A("pavement", {**K.part(at=O), "walked": True}, about="THE PAVEMENT of the Burren: limestone washed bare, in blocks with cracks between them where ferns grow")
    c = Mesh(); c.lathe([(4.6, .1), (4.3, .36), (3.4, .52), (2.0, .6), (.0, .62)], 28); A("cairn", {**c.part(at=O), "walked": True}, about="what is left of the cairn, never higher than this"); b = .55
    sl = lambda P, t: (lambda M: M.rings([[(x * q, y, z) for x, y in P] for z, q in ((-t / 2, .96), (-t / 4, 1), (t / 4, 1), (t / 2, .96))]))(Mesh())
    for nm, P, t, p, ab in (("portal left", [(-.62, -.5), (.6, -.5), (.58, 1.2), (.3, 1.86), (-.35, 1.9), (-.6, 1.3)], .24, at(-.72, b, 1.35, Q - .12), "TWO PORTAL STONES either side of the door"), ("portal right", [(-.6, -.5), (.62, -.5), (.6, 1.25), (.42, 1.86), (-.32, 1.9), (-.55, 1.2)], .26, at(.74, b, 1.35, Q + .1), None), ("side left", [(-1.1, -.5), (1.1, -.5), (1.0, 1.45), (.2, 1.62), (-1.0, 1.35)], .2, at(-.92, b, -.55, Q + .06), None), ("side right", [(-1.0, -.5), (1.05, -.5), (1.0, 1.42), (-.2, 1.6), (-.95, 1.3)], .22, at(.95, b, -.5, Q - .05), None), ("back", [(-.6, -.5), (.6, -.5), (.5, .8), (-.4, 1.0)], .18, at(0, b, -1.72), None)): A(nm, sl(P, t).part(at=[p]), about=ab)
    m = Mesh(); T = [(-1.45, 1.95), (-.3, 2.35), (1.0, 2.2), (1.55, 1.2), (1.5, -.9), (1.05, -2.05), (-.2, -2.2), (-1.3, -1.75), (-1.62, .1)]; tip = lambda z: b + 1.72 + .1 * z
    m.rings([[(x * q, tip(z * q) + y, z * q) for x, z in T] for y, q in ((-.04, .93), (.04, 1), (.2, 1), (.3, .94))]); A("capstone", m.part(at=O), about="THE CAPSTONE, 3.6 m long and not a foot thick, tilted like a wing: five tonnes")
    W = Around(S, lambda x, z: .16, seed=12); ring = [(6.6 * math.sin(TAU * i / 14), 6.6 * math.cos(TAU * i / 14)) for i in range(15)]; W.rope("rope", [ring], .55, 3.0, about="the low rope that keeps feet off it"); W.field_wall("field walls", [[(-29, 24), (-29, -24), (29, -24), (29, 24), (3, 24)], [(-1, 24), (-29, 24)]], 1.25, .55, {"pattern": "stone/field rubble", "palette": LIMES, "scale": .75}, about="the Burren's walls, single stones one on the other, light showing through")
    off = lambda x, z: math.hypot(x / 21, z / 17) > 1.12 and abs(x - 1) > 2.5; W.trees("hawthorns", "hawthorn", 3.2, W.strew(7, (-27, -22, 27, 22), off, 6), about="hawthorns bent by the wind off the sea"); W.trees("hazels", "hazel", 2.4, W.strew(12, (-27, -22, 27, 22), off, 3.5)); W.bushes("ferns and gentians", W.strew(46, (-20, -16, 20, 16), lambda x, z: math.hypot(x, z) > 7.4, 1.6), .28, about="ferns, gentians and cranesbill in the cracks"); B = W.strew(14, (-20, -16, 20, 16), lambda x, z: math.hypot(x, z) > 8, 3)
    for k in range(2): A(f"boulders {k + 1}", {**rough_stone(1.1 - .3 * k, .9 - .2 * k, .75 - .2 * k, seed=81 + k, sink=.05, sides=10, flat_top=False), "at": [at(x, .18, z, R.uniform(0, 3)) for x, z in B[k::2]]}, about="boulders the ice left lying" if not k else None)
    done(S, "POULNABRONE, 'the hole of the sorrows', County Clare (c. 3800-3200 BC): a portal tomb on the naked limestone of the Burren, over thirty people's bones in the cracks under it. WELL KNOWN: a slab about 3.7 by 2.2 m and 30 cm thick on uprights 1.8 m high, a low cairn. ESTIMATED: each stone's outline, the pavement's blocks. +z the door, the north.",
         [{"parts": ["bed"], **GRASS}, {"parts": ["cairn"], **DRY(LIMES, .6)}], ["#a3a39b", "#8f8f87", "#b6b6ae", "#72726b"], "-3800-today", "Ireland", first=("bed",), W=W)


# ------------------------------------------------ LOS MILLARES
def millares():
    S = Site("los-millares", "Los Millares"); A = S.D.add; R = random.Random(19); H = 3.6; T = 2.0; G0 = SimpleNamespace(A=lambda nm, d, about=None: A(nm, d, about=about), D=S.D, looks=[]); W_ = lambda P: [(r4(z + 50), r4(330 - x)) for x, z in P]   # (the map, x east and z south, turned: +z the west)
    A("ground", {**box(276, 290, .3, [at(0, -.3, -45)]), "walked": True})
    def run(M, P, t, h, seed=0):
        """dry stone along P, t thick, its top as broken as it is found"""
        L = [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for a, b in zip(P, P[1:]) for m in [max(1, round(math.dist(a, b) / 2.2))] for i in range(m)] + [P[-1]]; rows = []
        for i, (x, z) in enumerate(L): a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]; d = math.dist(a, b) or 1; nx, nz = (b[1] - a[1]) / d * t / 2, -(b[0] - a[0]) / d * t / 2; q = h * (.84 + .1 * math.sin(i * 1.7 + seed) + .06 * math.sin(i * 4.1)); rows.append([(x - nx, 0, z - nz), (x - nx * .8, q, z - nz * .8), (x + nx * .8, q * 1.03, z + nz * .8), (x + nx, 0, z + nz)])
        M.rings(rows); return M
    def bastion(M, x, z, r, h, yaw):
        """a hollow round tower, its doorway towards the town (yaw: the way it looks out)"""
        n = 20; g = .4; M.rings([[(x + q * math.sin(a + math.pi + yaw), y * (1 + .05 * math.sin(a * 5 + x)), z + q * math.cos(a + math.pi + yaw)) for q, y in ((r - 1.0, 0), (r - .95, h), (r - .2, h), (r, 0))] for a in [g + (TAU - 2 * g) * i / n for i in range(n + 1)]])
    wall = W_([(343, -179), (329, -156), (319, -140), (314, -132), (309, -122), (308, -116), (308, -106), (307, -87), (308, -78), (313, -64), (318, -58), (329, -42.4)]), W_([(333, -37.6), (340, -28), (348, -12), (353, 2), (360, 20), (371, 37), (389, 66), (396, 76)]); bas = W_([(326.5, -154.5), (314, -134), (351.5, 4.5), (305, -86.5), (314.5, -58.5), (306, -103), (319, -144), (345.5, -13.5), (305, -121), (369, 31), (384, 56)]); M = Mesh()
    def gaps(P):
        """the wall's line cut where a doorway leads through it into a bastion"""
        out, cur = [], [P[0]]
        for a, b in zip(P, P[1:]):
            d = math.dist(a, b); u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d)
            for s in sorted((x - a[0]) * u[0] + (z - a[1]) * u[1] for x, z in bas if abs((x - a[0]) * u[1] - (z - a[1]) * u[0]) < 4):
                if .9 < s < d - .9: out.append(cur + [(a[0] + u[0] * (s - .7), a[1] + u[1] * (s - .7))]); cur = [(a[0] + u[0] * (s + .7), a[1] + u[1] * (s + .7))]
            cur.append(b)
        return out + [cur]
    wall = [q for P in wall for q in gaps(P)]; [run(M, P, T, H, i) for i, P in enumerate(wall)]; A("outer wall", M.part(at=O), about="THE OUTER WALL on its surveyed line, 260 m of dry stone set in clay, straight across the spur between two rivers"); B = Mesh()
    for (x, z), yaw in zip(bas, (-.5, -.5, .5, 0, .35, 0, -.5, .5, -.2, .6, .6)): bastion(B, x, z, 3.1, 3.9, yaw)
    A("bastions", B.part(at=O), about="THE BASTIONS, hollow, entered from the town: nineteen stood on the whole wall, eleven to fifteen metres apart"); B = Mesh(); arms = W_([(330, -42.6), (325, -40.6), (320.6, -37), (318.6, -33.6), (320.4, -31.6)]), W_([(333.4, -37), (330, -32.4), (326, -28.6), (322.8, -28), (322, -30.4)]); [run(B, P, 1.5, 3.1, 3 + i) for i, P in enumerate(arms)]; A("barbican", B.part(at=O), about="THE BARBICAN, two walls reaching 12.5 m out before the gate, arrow slits in them")
    lo = []
    for P, s in zip(arms, (-1, 1)):
        for (a, b) in list(zip(P, P[1:]))[:3]: d = math.dist(a, b); u = ((b[0] - a[0]) / d, (b[1] - a[1]) / d); lo += [at((a[0] + b[0]) / 2 + q * u[1] * .66, 1.2, (a[1] + b[1]) / 2 - q * u[0] * .66, math.atan2(-u[1], u[0])) for q in (-1, 1)]
    A("loopholes", box(.3, .3, .55, lo))
    # the three walls inside, closer and closer to the spur's point, and the citadel's ring
    inner = [[(-96, -62), (-72, -48), (-44, -40), (-18, -40)], [(-12, -41), (16, -52), (44, -74), (66, -98)]], [[(-78, -96), (-52, -84), (-28, -80), (-8, -82)], [(-2, -84), (20, -94), (40, -112)]], [[(-52, -126), (-38, -116), (-18, -113)], [(-13, -113.5), (4, -119), (18, -132), (20, -148), (8, -162), (-16, -168), (-38, -162), (-50, -146), (-52, -126)]]
    for n, (Ps, t_, h_, nm) in enumerate(zip(inner, (1.7, 1.7, 2.8), (2.4, 2.2, 3.2), ("second wall", "third wall", "citadel wall"))):
        M = Mesh(); [run(M, P, t_, h_, 7 * n + q) for q, P in enumerate(Ps)]
        for P in Ps:
            for a, b in zip(P, P[1:]):
                if n < 2 or b[1] > -140: d = math.dist(a, b); bastion(M, (a[0] + b[0]) / 2 - (b[1] - a[1]) / d * 1.2, (a[1] + b[1]) / 2 + (b[0] - a[0]) / d * 1.2, 2.5, h_ + .2, math.atan2(-(b[1] - a[1]), b[0] - a[0]))
        A(nm, M.part(at=O), about=("the second wall, older, pulled down when the town grew", "the third wall", "THE CITADEL on the point of the spur, the oldest and thickest of the four walls")[n])
    # round houses: stone feet, a third of them whole again under thatch
    hs = []; lines_ = [P for P in wall] + [P for Ps in inner for P in Ps]; seg = lambda x, z, a, b: (lambda u: math.hypot(x - a[0] - u * (b[0] - a[0]), z - a[1] - u * (b[1] - a[1])))(max(0, min(1, ((x - a[0]) * (b[0] - a[0]) + (z - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2))); ways = [W_(P) for P in ([(262, -6), (300, -17), (319, -30), (331, -40), (352, -52), (370, -65), (388, -66), (412, -64), (436, -66), (452, -70)], [(370, -65), (364, -92), (345, -112), (338, -146), (350, -166)], [(388, -66), (404, -38), (398, -4), (384, 20)], [(262, -58), (281, -77), (300, -60), (300, -17)], [(300, -17), (300, 20), (280, 60)], [(281, -77), (292, -120), (290, -160)], [(412, -64), (424, -92), (418, -112)])]
    clear = lambda x, z, d, e: all(seg(x, z, a, b) > d for P in lines_ for a, b in zip(P, P[1:])) and all(seg(x, z, a, b) > e for P in ways for a, b in zip(P, P[1:]))
    inside = [(-118, -30), (-44, 14), (8, -12), (70, -42), (104, -70), (70, -100), (24, -130), (16, -158), (-40, -160), (-60, -120), (-100, -80)]
    for _ in range(4000):
        x, z = R.uniform(-116, 100), R.uniform(-162, 14)
        if len(hs) < 42 and setting.within(inside, x, z, 3) and clear(x, z, 7.4, 4.6) and all(math.hypot(x - a, z - b) > 9.5 for a, b, _ in hs + [(-30, -24, 0), (34, -70, 0)]): hs.append((x, z, R.uniform(-.7, .7)))
    ring = Mesh(); n = 20; ring.rings([[(q * math.sin(a), y * (1 + .08 * math.sin(a * 7)), q * math.cos(a)) for q, y in ((2.3, 0), (2.35, .8), (2.75, .8), (2.8, 0))] for a in [.25 + (TAU - .5) * i / n for i in range(n + 1)]]); whole = hs[::3]; A("hut feet", ring.part(at=[at(x, 0, z, a) for x, z, a in hs]), about="the round huts' stone feet, four to six metres across")
    A("hut walls", Mesh().rings([[(q * math.sin(a), y, q * math.cos(a)) for q, y in ((2.42, .7), (2.42, 1.95), (2.66, 1.95), (2.66, .7))] for a in [.25 + (TAU - .5) * i / n for i in range(n + 1)]]).part(at=[at(x, 0, z, a) for x, z, a in whole]), about="whole again: walls of wattle and clay"); A("hut roofs", Mesh().lathe([(3.3, 1.7), (3.35, 1.85), (.15, 4.5), (0, 4.5)], 24).part(kind="roof", at=[at(x, 0, z) for x, z, _ in whole])); hearth = Mesh().rings([[(q * math.sin(a), y, q * math.cos(a)) for q, y in ((.34, 0), (.36, .16), (.5, .16), (.56, 0))] for a in [TAU * i / 12 for i in range(13)]], caps=False); A("hearths", hearth.part(at=[at(x, 0, z) for x, z, _ in hs]), about="a ring of clay for the fire in the middle of every hut")
    M = Mesh(); [run(M, P, .7, .9, q) for q, P in enumerate(([(-34, -28), (-34, -20), (-26, -20), (-26, -28), (-29, -28)], [(-31, -28), (-34, -28)]))]; A("smelters' house", M.part(at=O), about="THE SMELTERS' HOUSE, oblong where all others are round: copper ore, slag and crucibles lay in it"); A("furnace", hearth.part(at=[at(-30, 0, -24)])); A("querns", {"type": "box", "width": .6, "length": .34, "height": .16, "at": [at(x + 1.3, -.01, z - .6) for x, z, _ in hs[::2]]});
    A("walks", setting.ribbon(ways, 2.2, -.02, .04).part(at=O, walked=True), about="the walks, as they run over the site today"); tombs = (-62, 62, -.5), (-22, 66, .25), (34, 50, -.2), (74, 24, .5)
    # low cairns of the other tombs, robbed: a ring of stones with its passage
    M = Mesh(); cs = []
    for _ in range(3000):
        x, z = R.uniform(-128, 128), R.uniform(-60, 92)
        if len(cs) < 18 and not setting.within(inside, x, z) and z > 36 - .0028 * (x + 45) ** 2 and clear(x, z, 12, 6) and all(math.hypot(x - a, z - b) > 13 for a, b in cs + [q[:2] for q in tombs]): cs.append((x, z))
    for x, z in cs:
        yaw = R.uniform(-.6, .6); n = 22; r = R.uniform(3.4, 5.2); g = lambda q: math.asin(.55 / q); M.rings([[(x + q * math.sin(a + yaw), y * (1 + .1 * math.sin(a * 4)), z + q * math.cos(a + yaw)) for q, y in ((1.5, 0), (1.6, 1.1), (r * .7, 1.0), (r, 0)) for a in [g(q) + (TAU - 2 * g(q)) * i / n]] for i in range(n + 1)])
    A("open tombs", M.part(at=O), about="eighteen more of the eighty, open to the sky as they were left")
    # four of the eighty tombs outside
    for i, (x, z, yaw) in enumerate(tombs):
        t = Tomb(S, f"tomb {i + 1}", x, z, yaw); t.beehive(0, 1.85, 3.0, door=.72, about="THE TOMBS, beehives with a passage, some eighty of them outside the wall: here four" if i == 0 else None); t.passage(5.2, 1.6, hw=.72, h=1.95, seed=30 + i, w=.9, block=.4)
        m = Mesh(); nn = 30; rr = 5.3; ang = lambda q, j: (lambda g: g + (TAU - 2 * g) * j / nn)(math.asin(1.15 / q)); m.rings([[(q * math.sin(ang(q, j)), y, q * math.cos(ang(q, j))) for q, y in ((2.1, 0), (2.1, 3.15), (3.0, 2.9), (4.6, 1.7), (rr - .1, 1.1), (rr, 0))] for j in range(nn + 1)]); A(f"tomb {i + 1} cairn", m.part(at=[t.at(0, 0, 0)])); A(f"tomb {i + 1} top", Mesh().lathe([(2.15, 2.96), (2.15, 3.16), (1.2, 3.55), (0, 3.7)], 24).part(at=[t.at(0, 0, 0)])); w_ = Mesh(); w_.rings([[(x_, y, z_) for x_, y in ((-1.45, 2.28), (-1.45, hh), (1.45, hh), (1.45, 2.28))] for z_, hh in ((5.15, 2.35), (4.0, 2.5), (2.1, 3.1))]); A(f"tomb {i + 1} spine", w_.part(at=[t.at(0, 0, 0)]))
    rb = [(R.uniform(-134, 134), R.uniform(-186, 96)) for _ in range(150)]; rb = [p for p in rb if clear(*p, 4.5, 2.4) and all(math.hypot(p[0] - a, p[1] - b) > 7.5 for a, b in cs + [q[:2] for q in tombs]) and all(math.hypot(p[0] - a, p[1] - b) > 4.4 for a, b, _ in hs)]; setting.bushes(G0, 'esparto and thyme', rb[::2], .7, y=0); setting.bushes(G0, 'broom', rb[1::3], 1.3, y=0)
    done(S, "LOS MILLARES, Almeria (c. 3100-2200 BC), the greatest town of Europe's Copper Age: smelters' huts behind a wall with round BASTIONS, and outside it a city of the dead. The outer wall with its bastions and gate stands on its surveyed line, turned so that +z is the west ((c) OpenStreetMap contributors, ODbL). MEASURED (Wikipedia; the site's leaflet): bastions 11 to 15 m apart, the gate's BARBICAN reaching out 12.5 m, some eighty tombs. ESTIMATED: heights (3 to 4 m), the lines of the three inner walls, which huts and tombs stood where. The spur is level here. NOT BUILT: the rest of the tombs, and the thirteen forts, which stand on other hills 300 m to 1 km away.",
         G0.looks + [{"parts": ["ground"], "pattern": "stone/sand", "palette": ["#bfa27c", "#ae916b", "#cdb28d", "#91774f"], "scale": 2}, {"parts": ["hut roofs"], "pattern": "roofs/thatch", "palette": "thatch-grey"}, {"parts": ["hut walls", "hearths", "furnace"], "color": "#b08f68", "accent": "#967650", "pat": "plaster"}, {"parts": ["walks"], "pattern": "stone/sand", "palette": ["#d2ba94", "#c4aa82", "#decaa8", "#a98f68"], "scale": 2}, {"parts": ["loopholes"], "color": "#2e2821", "accent": "#231e18", "pat": "plaster"}, {"parts": ["outer wall", "bastions", "barbican", "second wall", "third wall", "citadel wall", "smelters' house", "open tombs", "querns", "hut feet"] + [f"tomb {i} {q}" for i in (1, 2, 3, 4) for q in ("cairn", "top", "spine", "chamber")], **DRY(OCHRE, .75)}], OCHRE, "-3100--2200", "Spain (Andalusia)")


# ------------------------------------------------ ALMENDRES
def almendres():
    S = Site("almendres-cromlech", "Almendres Cromlech"); A = S.D.add; R = random.Random(95); hill = lambda x, z: 2.6 * (1 - min(1, max(0, (x + 36) / 72)) ** 1.1) * min(1, max(0, 54 - abs(x)) / 11, max(0, 42 - abs(z)) / 11) + .12 * math.sin(x * .2) * math.cos(z * .3) * min(1, max(0, 54 - abs(x)) / 11, max(0, 42 - abs(z)) / 11)
    A("ground", heightfield(lines(-54, 54, 3.0), lines(-42, 42, 3.0), lambda x, z: max(0, hill(x, z))), about="the slope looking east to the sunrise, cork oaks all about")
    egg = lambda w, h, lean, flat=1.0: (lambda m: m.rings([[(w / 2 * q * math.cos(a) + lean * y, y, w / 2 * q * flat * math.sin(a)) for a in [TAU * i / 14 for i in range(14)]] for y, q in ((-.4, .8), (h * .12, .95), (h * .35, 1), (h * .6, .93), (h * .8, .72), (h * .93, .42), (h, .1))]))(Mesh()).part()
    kinds = [egg(r4(R.uniform(.8, 1.35)), r4(h), R.uniform(-.06, .06), R.uniform(.65, .95)) for h in (.9, 1.1, 1.3, 1.5, 1.7, 1.9, 2.1, 2.4)]; from osmplan import Site as Map
    P = [tuple(sum(q[i] for q in f.outer) / len(f.outer) for i in (0, 1)) for f in Map("almendres-cromlech", origin=(38.5575, -8.0612)).find(natural="bare_rock")]; known = len(P)      # every stone the map has, and the others on the two rings between them
    for cx, cz, a, b, n, t0 in ((-18, .5, 11.0, 12.0, 20, 0), (7.5, .5, 20.5, 14.5, 40, .1), (-18, .5, 7.0, 7.6, 14, .2), (10, .5, 15.0, 10.0, 24, .15)):
        for k in range(n):
            t = t0 + TAU * k / n + R.uniform(-.05, .05); p = (cx + a * math.cos(t) + R.uniform(-.5, .5), cz + b * math.sin(t) + R.uniform(-.5, .5))
            if len(P) < 92 and min(math.dist(p, q) for q in P) > 2.3: P.append(p)
    by = {}
    for i, (x, z) in enumerate(P): by.setdefault(R.randrange(8) if x < 0 or R.random() < .7 else R.choice((0, 1, 2)), []).append(at(x, hill(x, z), z, R.uniform(0, 3)))
    for i, (k, p) in enumerate(sorted(by.items())): A(f"stones {i + 1}", {**kinds[k], "at": p}, about="NINETY-FIVE STONES like eggs on end, granite, in two rings that touch: the western circle the older, by some counts from 6000 BC" if i == 0 else None)
    A("menhir", {**egg(1.1, 3.5, .0, .9), "at": [at(-40.0, hill(-40, -22), -22)]}, about="the MENHIR that stands a good kilometre off in truth: seen from it the midsummer sun comes up over the rings")
    W = Around(S, lambda x, z: max(0, hill(x, z)), seed=7); el = lambda cx, cz, a, b: [(cx + a * math.cos(TAU * k / 40), cz + b * math.sin(TAU * k / 40)) for k in range(41)]; W.path("bare earth west", el(-18, .5, 9.2, 10.0), 5.6, {**EARTH, "palette": ["#b98a5e", "#a97b50", "#c89a6f", "#8f653f"]}, about="red earth trodden bare among the stones"); W.path("bare earth east", el(8.5, .5, 18.6, 12.6), 6.4, {**EARTH, "palette": ["#b98a5e", "#a97b50", "#c89a6f", "#8f653f"]})
    W.path("track", [(53, 30), (36, 24), (24, 19)], 3.0, {**EARTH, "palette": ["#b98a5e", "#a97b50", "#c89a6f", "#8f653f"]}, about="the track through the cork wood"); out = lambda x, z: math.hypot((x + 1) / 41, z / 24) > 1 and math.hypot(x - 36, z - 24) > 8 and math.hypot(x + 40, z + 22) > 6; W.trees("cork oaks", "oak", 8.5, W.strew(34, (-51, -39, 51, 39), out, 8), about="CORK OAKS all about, as on every slope of the Alentejo"); W.bushes("rockrose", W.strew(40, (-51, -39, 51, 39), out, 3), .9)
    F = [(-20.6, 1.4, .7, bow(0, 1.1, .18, .18, 0, 4.4)), (4.2, -8.0, 2.4, bow(-.1, 1.0, .1, .1, 0, TAU)), (20.0, 9.5, 3.6, bow(.05, 1.15, .2, .2, .6, 5.2))]; A("carved stones", {**rough_stone(.95, .5, 1.65, seed=61, sink=.3, rough=.03, n=5, sides=14), "at": [at(x, hill(x, z), z, a) for x, z, a, _ in F]}, about="a few stones dressed flat on one side, with CROOKS and discs on them")
    for k, (x, z, a, w_) in enumerate(F): A(f"signs {k + 1}", {**signs([w_, [(.12, .3), (.12, .95)]] if k != 1 else [w_, bow(.16, .7, .07, .07, 0, TAU)], .016), "at": [at(x + .255 * math.sin(a), hill(x, z), z + .255 * math.cos(a), a)]})
    done(S, "THE ALMENDRES CROMLECH near Évora, Portugal (from c. 6000 BC), the largest stone circle of Iberia, older than Stonehenge by two thousand years and more; found in 1964 when a map was being made. MEASURED (Wikipedia; the site's page): 95 stones in two rings. WELL KNOWN: some 60 by 30 m, rounded granite boulders up to 2.5 m high, a few with crooks and discs cut in them. MEASURED ((c) OpenStreetMap contributors, ODbL; osm/almendres-cromlech.json): the places of some fifty of them; ESTIMATED: the others' places, every size. The lone menhir stands nearer than it does. +x the east.",
         [{"parts": ["ground"], **SCRUB}, {"parts": ["signs 1", "signs 2", "signs 3"], **CARVED}], ["#a9a59a", "#949085", "#bcb8ad", "#767269"], "-6000-today", "Portugal", W=W)


# ------------------------------------------------ THORNBOROUGH
def thornborough():
    SEC = [(0, 0), (2.5, -1.3), (6.0, -2.1), (11.5, -2.1), (15.2, -1.0), (17.7, 0), (22, .2), (26, 2.6), (30, 4.3), (34, 4.3), (39, 2.0), (43, .2), (55, 0), (58, -.9), (61, -1.4), (64, -.9), (67, 0), (74, -.06)]
    H = Henge(lambda b: 46.0, SEC, [(330, 6.5), (150, 6.5)], step=3.0, edge=8.0); K = H.K; H.band("ditch", 0, 17.7, "chalk", "THE INNER DITCH, 18 m wide"); H.green("middle", "grass", about="the field within: nothing was built in it"); H.band("berm", 17.7, 22, "grass"); H.band("bank", 22, 43, "gypsum", "THE BANK, over 4 m high, once plastered WHITE WITH GYPSUM carried from the river Ure: it must have shone for miles"); H.band("outer field", 43, 55, "grass"); H.band("outer ditch", 55, 67, "chalk", "a second ditch outside, dug in pieces"); H.band("outer rim", 67, 74, "grass")
    for nm in ("ditch", "bank"):                                  # the two ways in stay green across ditch and bank
        d = H.D.parts[nm]; n = len(H.B); q = len(d["faces"]) // n; way = lambda i: any(abs((H.B[i] + ((H.B[(i + 1) % n] - H.B[i]) % 360) / 2 - c + 180) % 360 - 180) < math.degrees((hw + 3.5) / H.mid) for c, hw in H.gaps)
        F = d["faces"]; K.add(f"{nm} ways in", {**d, "faces": [f for i in range(n) if way(i) for f in F[i * q:i * q + q]]}, None, "grass"); d["faces"] = [f for i in range(n) if not way(i) for f in F[i * q:i * q + q]]
    M = Mesh(); c, s = math.cos(.95), math.sin(.95); u = lambda a, b: (a * c - b * s, a * s + b * c)
    for q in (-1, 1):                                                # the cursus: two ditches with their banks, older than all, running in under the middle one
        for a0, a1 in ((-172, -121), (121, 172)): M.rings([[(u(a, q * (22 + e))[0], y, u(a, q * (22 + e))[1]) for e, y in ((-3.5, -.05), (-1.2, .55), (1.2, .55), (3.5, -.05))] for a in [a0 + (a1 - a0) * i / 12 for i in range(13)]])
    K.add("cursus", M.part(at=[at(0, 0, 0)], walked=True), "THE CURSUS, a thousand years older: two banks 44 m apart that ran for over a kilometre, worn low already, and were built over by the middle henge", "grass")
    K.write("thornborough-henge", "Thornborough Henge", era="3500 BC - 2000 BC", region="England (Yorkshire)", railing=False, site={"dig": H.dig()}, signature=["bank", "ditch", "outer ditch"],
            about=("THORNBOROUGH, Yorkshire, the middle one of THREE great rings of earth, as it was about 3000 BC. Its two sisters, each as large and as like as can be, lay 754 m to the north-west and 719 m to the south-east, out of line by a hair, as the three stars of ORION'S BELT are; by the southern one ran a double row of posts 350 m long. MEASURED ((c) OpenStreetMap contributors, ODbL; osm/thornborough-henge.json): the places of the three; (English Heritage and surveys) about 240 to 250 m across, the bank up to 4 or 5 m high, the inner ditch 17.7 m wide and some 2 m deep, two ways in face to face, an outer ditch. "
                   "ESTIMATED: the slopes, the outer ditch's depth; its gaps are left out. The cursus ran on for over a kilometre: it is cut short at the edge of the site. NOT BUILT: the other two henges and the posts, half a mile off. (code/tools/archgen/megalith_west.py)"),
            finish_about="Turf, gravel, a bank white with gypsum.", stone={"color": "#dcd9cf", "accent": "#bdb9ac", "pat": "plaster"}, rules=rules(K, "sarsen", {"chalk": ["#b9a787", "#a89675", "#c9b898", "#8d7c5e"], "gypsum": ["#e6e3da", "#d8d4c8", "#f0eee6", "#c4c0b2"]}))


ALL = {"barnenez": barnenez, "bougon": bougon, "knowth": knowth, "maes-howe": maeshowe, "menga": menga, "poulnabrone": poulnabrone, "los-millares": millares, "almendres-cromlech": almendres, "thornborough-henge": thornborough}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
