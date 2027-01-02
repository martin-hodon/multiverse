#!/usr/bin/env python3
"""SKARA BRAE (Orkney, about 3180-2500 BC), as the excavated village lies open today: assets/architecture/skara-brae.json.

MEASURED: the plan, read off the published survey of the excavations of 1972-73 (ten metres of its scale, its north): every house, cell and passage in
its place and shape, to some 20 cm. WELL KNOWN: each house's hearth in the middle, its stone beds on either side, the dresser opposite the door,
the tanks in the floor; house 8 standing by itself, without beds or dresser. ESTIMATED: the walls' heights (up to 2.1 m, lower in houses 9 and 10), the lie
of the grass, each slab's size. EASED: doorways 75 cm wide where the real ones are 50-60, and passage A mostly open, so that one can walk it.

+z south, x east, metres; the floors lie at the ground's level, and the midden mound they were dug into stands over it.
    python3 code/tools/archgen/skara_brae.py
"""
import math
from geom import inside_pt, seg_d
from kit import r4
from megalith import rough_stone
from monument import Site, box

PI = math.pi
S = Site("skara-brae", "Skara Brae"); A = S.D.add
K, N_ = 14.8, math.atan2(24, 138)                     # the survey's drawing: dots a metre, how far its north leans right
def at(px, py):
    x, z = (px - 345) / K, (py - 200) / K; c, s = math.cos(N_), math.sin(N_); return (x * c + z * s, -x * s + z * c)
T = lambda *p: [at(*q) for q in p]
P = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]

# ---- THE PLAN: rooms as outlines, cells as rounds, ways as lines with a width (the drawing's dots)
ROOMS = {
    1: T((290, 45), (297, 28), (318, 18), (345, 13), (368, 18), (380, 33), (385, 70), (386, 95), (376, 108), (350, 118), (322, 122), (300, 116), (288, 95), (286, 65)),
    2: T((213, 135), (228, 118), (250, 102), (268, 112), (276, 135), (280, 150), (262, 165), (235, 175), (214, 165), (206, 150)),
    3: T((420, 42), (450, 40), (462, 52), (462, 76), (434, 80), (418, 66)),
    4: T((487, 160), (505, 143), (545, 135), (575, 140), (592, 160), (590, 185), (565, 200), (530, 204), (500, 195), (484, 180)),
    5: T((392, 150), (405, 134), (435, 128), (465, 135), (474, 160), (474, 190), (460, 205), (430, 212), (402, 205), (390, 180)),
    6: T((330, 195), (362, 178), (378, 195), (372, 212), (345, 222), (332, 210)),
    7: T((290, 305), (305, 288), (330, 283), (358, 290), (369, 312), (366, 340), (350, 358), (322, 366), (300, 355), (287, 332)),
    "6b": T((365, 240), (385, 224), (402, 240), (394, 258), (372, 262))}
CELLS = [(296, 130, 11), (392, 42, 8), (240, 90, 10), (203, 120, 9), (458, 217, 10), (540, 217, 11), (470, 112, 9), (610, 128, 11), (374, 362, 10), (318, 148, 8)]
WAYS = [(13, [(352, 112), (366, 132)]), (12, [(296, 130), (304, 112)]), (11, [(392, 42), (380, 48)]), (11, [(240, 90), (244, 108)]), (11, [(203, 120), (215, 134)]), (11, [(458, 217), (450, 205)]), (11, [(540, 217), (540, 200)]),
        (11, [(470, 112), (462, 132)]), (11, [(610, 128), (604, 96)]), (11, [(374, 362), (356, 348)]), (11, [(318, 148), (318, 160)]),
        (15, [(215, 199), (262, 192), (300, 166), (345, 143), (390, 119), (440, 101), (490, 92), (560, 90), (612, 98)]),     # passage A
        (12, [(262, 160), (276, 182)]), (12, [(403, 140), (386, 120)]), (12, [(515, 145), (512, 92)]), (12, [(440, 78), (440, 100)]), (12, [(338, 205), (318, 205)]),
        (13, [(306, 166), (316, 210), (325, 235), (334, 262), (336, 290)]), (12, [(378, 245), (326, 240)]), (13, [(390, 250), (414, 268), (440, 292)])]
TAILS = [(20, [(120, 210), (165, 203), (215, 199)]), (15, [(612, 98), (668, 88), (740, 82)]), (13, [(196, 205), (215, 262), (240, 318), (238, 440)]), (13, [(440, 292), (470, 345), (500, 430)])]
R9 = T((422, 290), (450, 280), (480, 296), (475, 322), (450, 340), (420, 335), (428, 312)); R10 = [at(548 + 37 * math.sin(k * PI / 8), 299 + 38 * math.cos(k * PI / 8)) for k in range(16)]
R8 = T((75, 92), (95, 76), (115, 73), (135, 86), (143, 110), (136, 140), (115, 152), (90, 155), (68, 148), (61, 125), (76, 110)); R8S = T((72, 180), (100, 180), (103, 205), (92, 219), (74, 212))

def d_poly(p, q):
    d = min(seg_d(p, a, b) for a, b in zip(q, q[1:] + q[:1])); return -d if inside_pt(p, q) else d
def d_way(p, w, line): return min(seg_d(p, a, b) for a, b in zip(line, line[1:])) - w / K / 2
def field(rooms, cells=(), ways=()):
    """how far a place lies outside the nearest room (less than 0: inside)"""
    C = [(at(x, y), r / K) for x, y, r in cells]; W = [(w, T(*l)) for w, l in ways]
    return lambda p: min([d_poly(p, r) for r in rooms] + [math.dist(p, c) - r for c, r in C] + [d_way(p, w, l) for w, l in W])


class Skin:
    def __init__(self): self.V, self.F, self.ix = [], [], {}
    def v(self, p):
        k = tuple(round(c, 3) for c in p)
        if k not in self.ix: self.ix[k] = len(self.V) // 3; self.V += k
        return self.ix[k]
    def poly(self, pts):
        i = [self.v(p) for p in pts]
        for a, b in zip(i[1:], i[2:]):
            if len({i[0], a, b}) == 3: self.F += [i[0], a, b]
    def part(self, **kw): return {"type": "mesh", "verts": self.V, "faces": self.F, **kw}


def dug(name, core, every, prof, box_, cell=.42, rim=.42, about=(None, None)):
    """ROOMS DUG INTO A MOUND: the floors, the walls' faces, the walls' heads `rim` broad, and the grass over the rest, all cut from one grid along
    the rooms' outlines. `core`: the rooms the mound lies round, `every`: these and the ways in through its edge; `prof` [(distance from the core, height) ...]"""
    def h(p):
        d = core(p)
        for (d0, h0), (d1, h1) in zip(prof, prof[1:]):
            if d <= d1: return h0 + (h1 - h0) * max(0, d - d0) / (d1 - d0)
        return 0.0
    fl, face, head, turf = Skin(), Skin(), Skin(), Skin(); x0, z0, x1, z1 = box_; nx, nz = round((x1 - x0) / cell), round((z1 - z0) / cell)
    G = {(i, j): (lambda p: (p, every(p)))((x0 + cell * i, z0 + cell * j)) for i in range(nx + 1) for j in range(nz + 1)}
    def cut(tri, lo, hi):
        """the part of a triangle [(p, d)] whose d lies between lo and hi"""
        for lim, s in ((lo, 1), (hi, -1)):
            if lim is None: continue
            out = []
            for a, b in zip(tri, tri[1:] + tri[:1]):
                fa, fb = s * (a[1] - lim), s * (b[1] - lim)
                if fa >= 0: out.append(a)
                if fa * fb < 0: t = fa / (fa - fb); out.append((tuple(u + (v - u) * t for u, v in zip(a[0], b[0])), lim))
            tri = out
            if len(tri) < 3: return []
        return tri
    up = lambda poly, y: [(p[0], y(p), p[1]) for p, _ in poly]
    bump = lambda p: .05 * math.sin(p[0] * 5.1 + 2 * math.sin(p[1] * 3.7)) + .04 * math.sin(p[1] * 6.3)
    top = lambda p: max(.02, h(p) + (.1 + bump(p)) * min(1, h(p)))
    for i in range(nx):
        for j in range(nz):
            a, b, c, d = G[i, j], G[i, j + 1], G[i + 1, j + 1], G[i + 1, j]
            for tri in ((a, b, c), (a, c, d)):
                tri = list(tri)
                near = lambda q, d: cut([(p, core(p)) for p, _ in q], None, d)                     # (nothing past the mound's foot)
                if (q := cut(tri, None, 0.0)) and (q := near(q, prof[-1][0])): fl.poly(up(q, lambda p: .03))
                if h(tri[0][0]) <= 0 and h(tri[1][0]) <= 0 and h(tri[2][0]) <= 0: continue
                if (q := cut(tri, 0.0, rim)):
                    head.poly(up(q, top))
                    e = [p for p, v in q if abs(v) < 1e-9]
                    if len(e) == 2:
                        # (the face looks into the room: toward the lower distance)
                        (ax, az), (bx, bz) = e; far = next(p for p, v in q if v > 1e-9); s = (bx - ax) * (far[1] - az) - (bz - az) * (far[0] - ax)
                        if s > 0: (ax, az), (bx, bz) = (bx, bz), (ax, az)
                        face.poly([(ax, 0, az), (bx, 0, bz), (bx, top((bx, bz)), bz), (ax, top((ax, az)), az)])
                if (q := cut(tri, rim, None)):
                    edge = {p for p, v in q if abs(v - rim) < 1e-9}                                   # (the grass meets the stones' heads)
                    if (q := near(q, prof[-1][0])): turf.poly(up(q, lambda p: top(p) if p in edge else h(p) + .02))
    A(f"{name} floor", fl.part(walked=True)); A(f"{name} walls", face.part(), about=about[0]); A(f"{name} wall heads", head.part(walked=True)); A(f"{name} grass", turf.part(walked=True), about=about[1])


main = [*ROOMS.values(), R9]
C8, W8 = [(140, 148, 7), (56, 110, 6)], [(13, [(90, 150), (87, 185)]), (11, [(140, 148), (130, 138)]), (11, [(56, 110), (70, 118)])]                # house 8: its niches
C10, W10 = [(543, 352, 9)], [(11, [(543, 352), (545, 330)])]
village, e8, e10 = field(main, CELLS, WAYS), field([R8, R8S], C8, W8 + [(14, [(113, 80), (112, 62)])]), field([R10], C10, W10)
# (houses 8 and 10 stand lower, out on the mound's edge: as if so much farther from its heart)
dug("village", lambda p: min(village(p), e8(p) + 2.8, e10(p) + 3.7), field([*main, R8, R8S, R10], CELLS + C8 + C10, WAYS + TAILS + W8 + W10 + [(14, [(113, 80), (112, 20)]), (14, [(580, 290), (650, 280)])]),
    [(0, 2.02), (1.5, 1.95), (2.6, 1.6), (4.2, .75), (5.6, 0)], (-26.5, -19.5, 27.5, 20.5),
    about=("THE WALLS, dry laid of flagstones, drawn in a little toward the top: houses, side cells and the passages between them; by itself in the west house 8, the workshop, without beds or dresser but strewn with chips of chert", "the midden mound the village was dug into for warmth, under today's grass"))

# ---- WHAT STANDS IN THE HOUSES, all of it flagstone: each house with its middle, where its door lies (the drawing), half across, half deep
slabs, posts, tops, water = {}, [], {}, []
def piece(store, w, l, h, x, y, z, yaw): store.setdefault((r4(w), r4(l), r4(h)), []).append(P(x, y, z, yaw))
def furnish(c, door, a, b, beds=True, dresser=True, tanks=1, hearth=.55):
    """a house seen from its door: +v to the dresser at its back, u to the right"""
    cx, cz = at(*c); dx, dz = at(*door); L = math.hypot(cx - dx, cz - dz); v = ((cx - dx) / L, (cz - dz) / L); u = (-v[1], v[0]); yaw = math.atan2(-u[1], u[0]); y = .02
    put = lambda store, w, l, h, pu, pv, py=0.0, turn=0.0: piece(store, w, l, h, cx + u[0] * pu + v[0] * pv, y + py, cz + u[1] * pu + v[1] * pv, yaw + turn)
    for s in (-1, 1): put(slabs, 2 * hearth + .1, .1, .2, 0, s * hearth); put(slabs, 2 * hearth - .1, .1, .2, s * hearth, 0, turn=PI / 2)
    if beds:
        for s in (-1, 1):
            put(slabs, 1.75, .07, .52, s * (a - 1.05), 0, turn=PI / 2)
            for q in (-1, 1): put(slabs, .98, .07, .7, s * (a - .52), q * .84); posts.append(P(cx + u[0] * s * (a - 1.05) + v[0] * q * .84, y, cz + u[1] * s * (a - 1.05) + v[1] * q * .84, yaw))
    if dresser:
        for q in (-.78, 0, .78): put(slabs, .16, .42, 1.15, q, b - .3)
        for q in (-.39, .39): put(slabs, .62, .42, .07, q, b - .3, .5)
        put(tops, 1.9, .46, .08, 0, b - .3, 1.15)
    for k in range(tanks):
        pu, pv = (1 if k % 2 else -1) * (.95 + .0 * k), b - 1.05 - (.0 if k < 2 else .8)
        for s in (-1, 1): put(slabs, .62, .06, .16, pu, pv + s * .28); put(slabs, .5, .06, .16, pu + s * .28, pv, turn=PI / 2)
        water.append(P(cx + u[0] * pu + v[0] * pv, y, cz + u[1] * pu + v[1] * pv, yaw))
furnish((336, 68), (352, 116), 3.0, 3.2, tanks=2); furnish((243, 139), (262, 160), 2.2, 2.0); furnish((540, 170), (515, 145), 2.6, 2.3, tanks=2); furnish((432, 170), (403, 138), 2.7, 2.6, tanks=2)
furnish((328, 325), (336, 287), 2.5, 2.5, tanks=2); furnish((452, 312), (440, 292), 1.5, 1.4, dresser=False, tanks=0, hearth=.42); furnish((103, 116), (113, 75), 2, 2, beds=False, dresser=False, tanks=0, hearth=.6); furnish((548, 299), (584, 290), 1.9, 2, dresser=False, tanks=0)
furnish((353, 199), (335, 205), 1, 1, beds=False, dresser=False, tanks=0, hearth=.35)
for k, ((w, l, h), p) in enumerate(sorted(slabs.items())): A(f"slabs {k + 1}", box(w, l, h, p), about="THE FURNITURE OF STONE: kerbed hearths, box beds on either side, dressers, tanks let into the floor to keep limpets for bait" if k == 0 else None)
A("bed posts", box(.12, .12, 1.15, posts), about="the beds' corner posts, which may have carried a canopy of skins")
for k, ((w, l, h), p) in enumerate(tops.items()): A("dresser tops" + (f" {k + 1}" if k else ""), box(w, l, h, p), about="THE DRESSERS, opposite the door, the first thing seen on coming in")
A("tank water", box(.5, .5, .1, water))
# the roofing slabs left over passage A, and the stones at the doors
ends = T((300, 166), (345, 143)); way = math.atan2(-(ends[1][1] - ends[0][1]), ends[1][0] - ends[0][0])
A("passage lids", box(.62, 1.75, .09, [P(*at(px, py)[:1], 2.17, at(px, py)[1], way) for px, py in ((330, 151), (340, 146), (350, 140))]), about="some of the slabs that roofed passage A, left in place")
A("sea stones", {**rough_stone(.7, .5, .55, seed=4, sides=8, flat_top=False), "at": [P(x, 0, z, k) for k, (x, z) in enumerate(T((130, 235), (40, 205), (560, 385), (690, 120), (670, 200)))]})

FLAG = ["#9c917e", "#857b6a", "#b0a590", "#5c5447"]
V = [n for n in S.D.parts if n.endswith(("walls", "wall heads"))]; GR = [n for n in S.D.parts if n.endswith("grass")]
S.write("SKARA BRAE (Bay of Skaill, Orkney; about 3180 to 2500 BC), the best kept village of the Stone Age in Europe, as it lies open today since the storm of 1850 uncovered it: eight houses and more, sunk in a mound of their own midden and joined by low passages, "
        "each with its hearth, its beds, its dresser and its water tanks built of flagstone, because Orkney had no trees. House 7 lies at the end of its own passage, house 8 stands alone in the west. One walks in by passage A from the paved place in the west or from the east, or over the grass to look down. "
        "The roofs are gone: whether whale rib, driftwood or turf is not known. (code/tools/archgen/skara_brae.py)",
        [{"parts": GR, "pattern": "materials/grass", "palette": "lawn"}, {"parts": ["tank water"], "color": "#4d5f5c", "accent": "#41524f", "pat": "plaster"},
         {"parts": V, "surface": "wall", "pattern": "stone/dry granite rough", "palette": FLAG, "scale": .6, "moss": False}, {"parts": [n for n in S.D.parts if n.endswith("floor")], "pattern": "floors/flagstones", "palette": "sandstone-grey"},
         {"parts": V, "pattern": "stone/field rubble", "palette": FLAG, "scale": .7}, {"pattern": "stone/plaster", "palette": FLAG, "moss": False}],
        {"color": "#9c917e", "accent": "#857b6a", "pat": "ashlar"}, era="-3180 - -2500", region="Scotland")
