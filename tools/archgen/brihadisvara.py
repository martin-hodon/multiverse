# THE BRIHADISVARA AT THANJAVUR (Rajarajesvaram; Rajaraja I Chola, consecrated 1010), a temple in daily worship.
#
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (tools/archgen/osm/brihadisvara.json): the court and its cloister, the two gopuras,
#   the temple's outline (tower, vestibule, halls, porch, steps), Nandi's pavilion, the shrines, the fort's east wall.
# PUBLISHED: the court 240.8 x 121.9 m; the vimana "slightly under 60 m" (the measured studies; the often repeated 61-66 m are not used), 13 storeys over a
#   wall of two, its base 30.2 m square, its plinth 1.4 + 3.6 m, the slab under the crown 7.8 m, the finial 3.8 m; the linga 3.95 m; the outer gopura 30 m;
#   81 of the 108 karanas carved; 36 shrines in the cloister; Nandi 6 m long.
# READ OFF PHOTOGRAPHS: the bays, niches and windows of the walls, the storeys' pavilions, the gopuras' storeys, the porch, the cloister's section.
# INVENTED: the thicknesses of the sanctum's two walls and the stair in the outer one, the plan of the pillars in the halls, the shrines' insides, the fall of the
#   hollow tower, the murals (bands of figures of our own), the signs of the inscriptions (no text), which god stands in which niche.
# LEFT OUT: the moat's west arm (100 m off), the fort but for its east front and a straightened south wall, the gopuras' upper rooms, later sheds, lamps and rails.
# FRAME: +x the entrance: the temple's east, which is 20 degrees north of east; +z its south; the origin the middle of the court, y 0 the ground.
#     python3 tools/archgen/brihadisvara.py
import os, sys, math, re
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, Doc, r4, write_json, index_add, tiles, split, plant
from meshkit import Solid, Mesh, band, rect_contour, thin
from osmplan import Site, ATTRIBUTION
import dravida as dv, chola_carve as carve, brihadisvara_paint as paint

D = Doc()
A = D.add
Q, PI = math.pi / 2, math.pi
S2 = (-1, 1)
rnd = lambda P: [[r4(c) for c in p] for p in P]
ROLE = {}                                              # what a finish rule may name: role -> parts


def part(name, d, about=None, role=None):
    A(name, d, about)
    ROLE.setdefault(role or "granite", []).append(name)
    return name


def box(name, w, l, h, at, about=None, role=None, **kw):
    return part(name, {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": rnd(at), **kw}, about, role)


# ---------------------------------------------------------------- THE PLAN, FROM THE SURVEY
_S = Site("brihadisvara", origin=(10.78278, 79.13157), yaw=19.8)
OX, OZ = 6.75, 12.4


def osm(i, axis=OZ):
    P = [f for f in _S.features if f.id == i][0].outer
    xs, zs = [p[0] - OX for p in P], [p[1] - axis for p in P]
    return min(xs), max(xs), min(zs), max(zs)


CX, CZ = 120.4, 60.96                                  # the court's outer half sizes, as published (OSM 121.2 x 60.6)
BX, BZ = CX - 6.3, CZ - 6.3                            # the cloister's edge
G0 = .15                                               # the paved court
TX = -60.8                                             # the tower's axis
FL, UP = 5.0, 11.6                                     # the floor of the halls; of the upper ambulatory
VX = -44.6                                             # the side doors of the vestibule


class Face:
    """the four faces of a rectangle: at(side, u, y, out) a place on one, looking out; u to the right along the wall"""
    def __init__(self, x0, x1, z0, z1):
        self.c = ((x0 + x1) / 2, (z0 + z1) / 2); h = ((x1 - x0) / 2, (z1 - z0) / 2)
        self.half = {"s": h[0], "n": h[0], "e": h[1], "w": h[1]}; self.out = {"s": h[1], "n": h[1], "e": h[0], "w": h[0]}

    def at(self, side, u, y, out=0.0):
        yaw = {"s": 0, "e": Q, "n": PI, "w": -Q}[side]
        return dv.off([self.c[0], 0, self.c[1], yaw], u, y, self.out[side] + out)


# ---------------------------------------------------------------- THE CARVED PIECES, each a mesh placed many times
KIT = {}                                               # (kind, sizes) -> (mesh, places)
q5 = lambda v: round(v * 20) / 20 if v < 1 else round(v * 10) / 10
qh = lambda h: 1.15 ** math.floor(math.log(h + 1e-6, 1.15) + .3)              # figures' heights, in steps of a seventh


def piece(kind, make, dims, place):
    dims = tuple(q5(v) for v in dims)
    k = (kind, dims)
    if k not in KIT: KIT[k] = (make(*dims).part(), [])
    KIT[k][1].append([r4(c) for c in place])


def emit(role=None, about={}):
    """every piece asked for since the last time, a part a size"""
    n = {}
    for (kind, dims), (m, places) in KIT.items():
        n[kind] = n.get(kind, NUM.get(kind, 0)) + 1
        part(f"{kind} {n[kind]}", {**m, "at": places}, about.get(kind) if n[kind] == 1 else None, role or kind)
    NUM.update(n); KIT.clear()


NUM = {}


def horseshoe(w, h, crest=True):
    """the kudu: a horseshoe of flames, its foot's middle at the origin"""
    a, c = w / 2, h * .46
    P = [(-a * .62, 0), (a * .62, 0)]
    for k in range(11):
        t = math.radians(-38 + 256 * k / 10); f = 1.0 if k % 2 == 0 else .93
        P.append((a * f * math.cos(t), c + (h * (.54 if k == 5 and crest else .46)) * f * math.sin(t)))
    return P


def fan(M, w, h, t, x=0, y=0, z=0, plain=False):
    """a kudu standing out of a face: the crest of flames, its rim, the little shrine in its middle; `plain`: a small one, its crest and a boss"""
    if plain: return M.plate(horseshoe(w, h)[::2] + [(w * .1, 0)], z - .05, z + t, x, y, .8).box(x, z + t, w * .3, t * .5, y + h * .15, y + h * .5)
    M.plate(horseshoe(w, h), z - .06, z + t * .6, x, y, .95)
    M.plate(horseshoe(w * .62, h * .66, False), z + t * .55, z + t, x, y + h * .1, .85)
    M.box(x, z + t * 1.02, w * .2, t * .2, y + h * .18, y + h * .48)


def cornice(M, x, z, w, d, y, h, out):
    """the kapota: a roll drooping past the wall"""
    e = [(0, 0), (out * .9, .08 * h), (out, .3 * h), (out * .72, .68 * h), (out * .2, h)]
    M.rings([[(x + sx * (w / 2 + o), y + dy, z + sz * (d / 2 + o)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o, dy in e])


def pot(M, x, y, z, h, n=6):
    if n < 6: return M.lathe([(.12 * h, y - .05), (.3 * h, y + .34 * h), (.1 * h, y + .6 * h), (0, y + h)], n, x, z)
    M.lathe([(.1 * h, y - .05), (.14 * h, y + .1 * h), (.3 * h, y + .34 * h), (.12 * h, y + .58 * h), (.16 * h, y + .66 * h), (0, y + h)], n, x, z)


LITE = 3.3                                             # pavilions lower than this are drawn with less


def kuta(s, h):
    """a KUTA: the square pavilion of a corner -- its little wall with pilasters, the drooping cornice, neck, domed roof with a kudu on each face, a pot. Its middle at the origin"""
    M = Mesh().box(0, 0, s * .9, s * .9, 0, .5 * h)
    for sx in S2:
        for sz in S2 if h > LITE else (): M.box(sx * s * .42, sz * s * .42, s * .15, s * .15, 0, .5 * h)
    cornice(M, 0, 0, s, s, .46 * h, .14 * h, .1 * s)
    M.box(0, 0, s * .74, s * .74, .58 * h, .67 * h)
    r = s * .56
    M.lathe([(r * .92, .66 * h), (r * 1.06, .7 * h), (r, .8 * h), (r * .72, .89 * h), (r * .3, .95 * h)], 8, sq=.55)
    for yaw in range(4):
        if h <= LITE and yaw == 2: continue
        N = Mesh(); fan(N, s * .5, .24 * h, s * .09, 0, .66 * h, s * .54, plain=True)
        c, sn = math.cos(yaw * Q), math.sin(yaw * Q); M.put(N.V, N.F, lambda p: (p[0] * c + p[2] * sn, p[1], -p[0] * sn + p[2] * c))
    pot(M, 0, .94 * h, 0, .17 * h, 5)
    return M


def sala(L, h, d):
    """a SALA: the oblong pavilion under a barrel roof, its gables horseshoes, a kudu in its middle, three pots on the ridge. Its back at z -d, its face at 0"""
    M = Mesh().box(0, -d / 2, L * .94, d, 0, .5 * h)
    for u in (-.45, -.17, .17, .45): M.box(u * L, 0, L * .06, .12, 0, .5 * h)
    cornice(M, 0, -d / 2, L, d, .46 * h, .14 * h, .1 * h)
    M.box(0, -d / 2, L * .86, d * .9, .58 * h, .67 * h)
    r = d * .62
    arc = [(r * math.cos(t), .66 * h + .3 * h * math.sin(t)) for t in [PI * k / 5 for k in range(6)]]
    M.rings([[(sx * L * .47, y, z - d / 2) for z, y in arc] for sx in S2])
    for sx in S2: M.plate([(-z - d / 2, y) for z, y in [(p[0] * 1.16, .64 * h + (p[1] - .66 * h) * 1.18) for p in arc]], sx * L * .46, sx * L * .52, axis="x")
    fan(M, h * .4, .34 * h, .12, 0, .62 * h, d * .1, plain=h <= LITE)
    for u in (-.28, 0, .28): pot(M, u * L, .94 * h, -d / 2, .14 * h, 4)
    return M


def panjara(s, h, d):
    """a PANJARA: a narrow pavilion whose whole head is one great kudu"""
    M = Mesh().box(0, -d / 2, s * .8, d, 0, .5 * h)
    for u in S2: M.box(u * s * .36, 0, s * .13, .12, 0, .5 * h)
    cornice(M, 0, -d / 2, s * .86, d, .46 * h, .12 * h, .1 * s)
    M.box(0, -d / 2, s * .55, d * .9, .56 * h, .8 * h)
    fan(M, s * 1.12, .5 * h, .16, 0, .56 * h, 0, plain=h <= LITE)
    return M


def pilaster(H, w, d):
    """a wall pilaster: shaft, vase, cushion, the broad thin abacus, the bracket. On the wall's face at z 0"""
    M = Mesh().box(0, d * .4, w, d * 1.2, 0, .72 * H)
    M.box(0, d * .4, w * 1.18, d * 1.3, .66 * H, .69 * H)
    M.box(0, d * .4, w * .8, d, .72 * H, .77 * H); M.box(0, d * .45, w * 1.1, d * 1.5, .76 * H, .82 * H, 1.35)
    M.box(0, d * .55, w * 1.9, d * 2.3, .82 * H, .855 * H); M.box(0, d * .4, w * .8, d, .855 * H, .93 * H); M.box(0, d * .45, w * 1.8, d * 1.3, .93 * H, H)
    return M


def flat_pilaster(H, w, d):
    return Mesh().box(0, d * .4, w, d * 1.2, 0, .86 * H).box(0, d * .6, w * 1.7, d * 1.9, .86 * H, .92 * H).box(0, d * .4, w * 1.1, d * 1.2, .92 * H, H)


def niche(w, h):
    """a niche's frame (the wall is cut behind it): two slim pilasters, a drooping lintel, a kudu for its torana, a sill. Its sill's middle at the origin"""
    M = Mesh().box(0, .1, w + .6, .36, -.2, 0)
    for s in S2: M.box(s * (w / 2 + .13), .07, .2, .3, 0, h * .9); M.box(s * (w / 2 + .13), .1, .34, .4, h * .9, h * .95)
    cornice(M, 0, .06, w + .55, .3, h * .95, .22, .14)
    fan(M, w + .3, h * .36, .16, 0, h * .95 + .2, .05, plain=True)
    return M


def vase(H):
    """a KUMBHA-PANJARA: a slim pilaster rising from a full vase between the bays, a tiny pavilion on its head"""
    k = H / 5
    M = Mesh().box(0, .08, .9 * k, .4, 0, .16 * H)
    M.lathe([(.2 * k, .16 * H), (.4 * k, .22 * H), (.36 * k, .27 * H), (.18 * k, .31 * H), (.3 * k, .335 * H), (.12 * k, .35 * H)], 6, 0, .08)
    M.box(0, .06, .26 * k, .28, .34 * H, .7 * H); M.box(0, .08, .75 * k, .45, .7 * H, .73 * H)
    M.box(0, .06, .5 * k, .3, .73 * H, .82 * H); fan(M, .8 * k, .16 * H, .14, 0, .81 * H, .14, plain=True)
    return M


def vyala(s):
    """a crouching vyala of the frieze: its breast and forelegs, its broad head and open jaws"""
    M = Mesh().box(0, .1 * s, .8 * s, .7 * s, 0, .55 * s, .8).box(0, .32 * s, .62 * s, .62 * s, .42 * s, 1.0 * s, .72)
    return M.box(0, .66 * s, .4 * s, .24 * s, .5 * s, .74 * s)


def pillar(h, w, n=8):
    """a hall's pillar: square foot, eight-sided shaft between square blocks, cushion, abacus, brackets four ways curling down"""
    M = Mesh().box(0, 0, w * 1.3, w * 1.3, 0, .05 * h).box(0, 0, w, w, .05 * h, .24 * h)
    M.lathe([(w * .52, .235 * h), (w * .52, .46 * h)], n).box(0, 0, w, w, .455 * h, .56 * h).lathe([(w * .5, .555 * h), (w * .5, .7 * h), (w * .4, .72 * h), (w * .66, .76 * h), (w * .42, .8 * h)], n)
    M.box(0, 0, w * 1.4, w * 1.4, .8 * h, .83 * h).box(0, 0, w * .8, w * .8, .83 * h, .9 * h)
    for a, b in ((1, 0), (0, 1)):
        for s in S2: M.box(s * a * w * .62, s * b * w * .62, w * (.9 if a else .62), w * (.9 if b else .62), .87 * h, .955 * h)
        M.box(0, 0, w * (2.6 if a else .7), w * (2.6 if b else .7), .95 * h, h)
    return M


def post(h, w):
    """the cloister's pillar: a square shaft, a thin abacus, the bracket along the row"""
    return Mesh().box(0, 0, w, w, 0, .82 * h).box(0, 0, w * 1.15, w * 1.15, .8 * h, .85 * h, 1.3).box(0, 0, w * 2.2, w * .9, .92 * h, h).box(0, 0, w * 1.3, w * .9, .85 * h, .92 * h)


def linga(r, h, pr, ph, spout=0.0, N=8):
    """a LINGA in its round pedestal: the moulded pitha with its spout to the north (-z), the plain shaft rounded at its head"""
    M = Mesh().lathe([(pr * .94, 0), (pr * .94, ph * .16), (pr * .66, ph * .4), (pr * .66, ph * .56), *([(pr * .86, ph * .72)] if N > 8 else []), (pr, ph * .8), (pr, ph), (pr * .9, ph), (pr * .86, ph * .92), (r * .9, ph * .92)], N)
    M.lathe([(r, ph * .85), (r, h - r * .72), *([(r * .94, h - r * .45)] if N > 8 else []), (r * .76, h - r * .2), (r * .42, h - r * .04), (0, h)], N)
    return M.box(0, -pr - spout * .3, r * .7, spout, ph * .78, ph) if spout else M


def tail_wall(run, rise, t):
    """a stair's side: a smooth bank falling from a beast's mouth above to a curl at its foot; the run along +x from the foot"""
    P = [(-.55, 0), (run, 0), (run, rise + .75), (run - .3, rise + .95), (run * .6, rise * .62 + .62), (run * .25, rise * .25 + .5), (0, .55), (-.2, .72), (-.5, .7), (-.68, .45), (-.66, .15)]
    M = Mesh(); c = (run * .62, rise * .3)
    M.rings([[(u, v, z) for u, v in P] for z in (-t / 2, t / 2)], caps=False)
    for z, s in ((-t / 2, 1), (t / 2, -1)):
        o = len(M.V); M.V += [(c[0], c[1], z)] + [(u, v, z) for u, v in P]
        M.F += [(o, o + 1 + (j + 1) % len(P), o + 1 + j)[::s] for j in range(len(P))]
    return M


class Fig:
    """the figures, one mesh a kind and size: placed as asked, written out at the end"""
    MAKE = {"god": (lambda k: carve.god(k, .026), 190), "small god": (lambda k: carve.god(k, .03), 120), "guardian": (lambda k: carve.guardian(.02), 1800), "relief guardian": (lambda k: carve.guardian(.026), 800), "dancer": (lambda k: carve.dancer(k, .03), 210),
            "nandi": (lambda k: carve.nandi(.018), 5200), "roof nandi": (lambda k: carve.nandi(.024), 170)}
    base, got = {}, {}

    def __call__(self, kind, k, h, place, role=None):
        if (kind, k) not in self.base: self.base[kind, k] = thin(*(np.reshape(v, (-1, 3)) for v in self.MAKE[kind][0](k)), self.MAKE[kind][1])
        self.got.setdefault((kind, k, qh(h) if kind != "nandi" else h, role), []).append([r4(c) for c in place])

    def emit(self, about):
        n = {}
        for (kind, k, h, role), places in self.got.items():
            n[kind] = n.get(kind, 0) + 1
            V, T = self.base[kind, k]
            part(f"{kind} {n[kind]}", {"type": "mesh", "verts": [round(float(c) * h, 3) for v in V for c in v], "faces": [int(i) for i in T.flatten()], "at": places}, about.get(kind) if n[kind] == 1 else None, role or "figures")


fig = Fig()

# ---------------------------------------------------------------- MOULDINGS: profiles (out, up), up in parts of their height
BASE = [(-.3, 0), (1.3, 0), (1.3, .05), (1.05, .07), (1.05, .3), (1.2, .335), (.8, .35), (1.05, .4), (1.14, .46), (1.05, .53), (.8, .58), (.45, .59), (.45, .62), (.66, .635), (.66, .78), (.3, .81), (.3, .87), (.5, .885), (.5, .97), (0, 1), (-.3, 1)]
DADO = [(-.3, 0), (.89, 0), (.89, .16), (.7, .2), (.7, .8), (.89, .86), (.89, 1), (-.3, 1)]
ROLL = [(-.3, 0), (.3, .08), (.34, .2), (1.2, .24), (1.25, .32), (1.05, .5), (.65, .68), (.25, .76), (.25, .84), (.42, .86), (.42, .97), (0, 1), (-.3, 1)]
strip = lambda contour, P: Mesh().rings([[(contour(e)[i][0], y, contour(e)[i][1]) for e, y in P] for i in range(len(contour(0)))])   # (a moulding along an open line, its ends closed)
prof = lambda P, y, h, k=1.0: [(e * k if e > 0 else e, y + v * h) for e, v in P]


def mould(name, rect, P, y, h, k=1.0, about=None, role=None):
    return part(name, band(rect_contour(*rect), prof(P, y, h, k)).part(), about, role)


# ---------------------------------------------------------------- A TOWER of diminishing storeys, for the vimana and every shrine
def storeys(name, faces, y, tiers, wall, about=None, centre=1.5, small=.62, figures=0, great=False):
    """tiers of a tower: (half x, half z, h) of each storey's pavilions' outer line; its wall and cornice go to `wall` and a part, its
    pavilions -- kutas on the corners, a sala in the middle, panjaras, small kutas and salas between -- to the kit. Returns the top"""
    for i, (hx, hz, h) in enumerate(tiers):
        d = max(.35, min(.3 * h, .85)); big = great and i == 0; s = 3.1 if big else .7 * h
        wall(hx - d, hz - d, y, y + h)
        x, z = faces
        mould(f"{name} cornice {i + 1}", (x - hx + d, x + hx - d, z - hz + d, z + hz - d), ROLL, y + h * .72, h * .28, d * .62, about if i == 0 else None)
        R = Face(x - hx, x + hx, z - hz, z + hz)
        for sx in S2:
            for sz in S2: piece("corner pavilion", kuta, (s, 4.9 if big else 1.42 * h), [x + sx * (hx - s / 2), y, z + sz * (hz - s / 2), 0])
        if great and i == 0:                             # the first row, half as large again: kutas, fans over the second bays, a long sala, dwarfs and gods between
            for side in "snew":
                piece("middle pavilion", sala, (6.4, 4.9, d + .5), R.at(side, 0, y, .35));
                piece("great kudu", lambda w: (lambda M: (fan(M, w, w * 1.06, .3), M)[1])(Mesh()), (3.0,), R.at(side, 0, y + 3.0, .5))
                for su in S2:
                    piece("horseshoe pavilion", panjara, (2.7, 5.0, d + .3), R.at(side, su * 6.1, y, .2))
                    for u in (4.1, 8.15): fig("small god", int(u) % 5, 1.9, R.at(side, su * u, y, -.1))
            y += h; continue
        for side in "snew":
            half = R.half[side]; L0 = min(centre * h, half * .9)
            piece("middle pavilion", sala, (L0, 1.5 * h, d + .12), R.at(side, 0, y, .12))
            free = half - s - L0 / 2; n = max(0, int(free / (small * h * 1.06)))
            for k in range(n):
                u = L0 / 2 + free * (k + .5) / n
                kind = "panjara" if (n - k) % 2 or n == 1 else ("sala" if k % 4 == 0 and n > 3 else "kuta")
                for su in S2:
                    if kind == "panjara": piece("horseshoe pavilion", panjara, (small * h, 1.4 * h, d), R.at(side, su * u, y))
                    elif kind == "sala": piece("oblong pavilion", sala, (small * h * 1.15, 1.35 * h, d), R.at(side, su * u, y))
                    else: piece("small pavilion", kuta, (small * h * .8, 1.3 * h), R.at(side, su * u, y, -small * h * .4))
            if i < figures:
                for k in range(n + 1):
                    for su in S2: fig("small god", (i + k) % 5, .62 * h, R.at(side, su * (L0 / 2 + free * (k if k else .04) / max(1, n)), y, -.06))
        y += h
    return y


def crown(name, x, y, z, half, neck, R, rise, stupi, n=8, nandi=0, about=None):
    """the slab over the last storey with Nandis on its corners, the eight-sided neck, the swelling dome with its great kudus, the lotus and the gilded finial. Returns the tip"""
    M = Mesh(); cornice(M, 0, 0, 2 * half - .5, 2 * half - .5, 0, .16 * neck + .2, .25); y1 = .16 * neck + .2
    M.lathe([(R * .74, y1 - .02), (R * .74, y1 + neck)], n)
    for k in range(n): t = 2 * PI * k / n; M.box(R * .7 * math.sin(t), R * .7 * math.cos(t), R * .2, R * .2, y1, y1 + neck)
    yd = y1 + neck; m = 2 * n if R > 2.5 else 12
    M.lathe([(R * .7, yd - .05), (R * 1.0, yd + .02 * rise), (R * 1.04, yd + .1 * rise), (R * .99, yd + .16 * rise), (R * 1.06, yd + .3 * rise), (R * 1.02, yd + .48 * rise), (R * .9, yd + .66 * rise), (R * .68, yd + .83 * rise), (R * .36, yd + .95 * rise)], m)
    for k in range(8):
        N = Mesh(); big = k % 2 == 0; w, h = (R * .92, rise * .66) if big else (R * .5, rise * .42)
        fan(N, w, h, R * .12, 0, yd + (.03 if big else .08) * rise, R * .98, plain=not big or R < 1.4)
        c, s = math.cos(k * PI / 4), math.sin(k * PI / 4); M.put(N.V, N.F, lambda p: (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c))
    M.lathe([(R * .2, yd + .9 * rise), (R * .5, yd + .97 * rise), (R * .42, yd + 1.02 * rise), (R * .16, yd + 1.05 * rise)], m)
    part(f"{name} crown", M.part(at=[[r4(x), r4(y), r4(z), 0]]), about)
    if nandi:
        for sx in S2:
            for sz in S2:
                fig("roof nandi", 0, nandi, [x + sx * (half - nandi * .32), y + y1, z + sz * (half - nandi * .55), Q if sz < 0 else -Q]); fig("roof nandi", 0, nandi, [x + sx * (half - nandi * .55), y + y1, z + sz * (half - nandi * .32), 0 if sx > 0 else PI])
    yt = y + yd + 1.04 * rise; k = stupi
    part(f"{name} finial", Mesh().lathe([(.1 * k, -.1), (.13 * k, .06 * k), (.07 * k, .1 * k), (.2 * k, .24 * k), (.21 * k, .32 * k), (.08 * k, .46 * k), (.12 * k, .52 * k), (.05 * k, .6 * k), (.045 * k, .7 * k), (0, k)], 14).part(at=[[r4(x), r4(yt), r4(z), 0]]), role="gold")
    return yt + stupi


# ---------------------------------------------------------------- STAIRS
def stair(name, foot, d, w, y0, y1, about=None, run=.28, banks=.5, landing=0.0, role="steps", **kw):
    """a flight from `foot` (x, z) climbing toward d = (dx, dz), w wide; `banks`: the thickness of the curling walls beside it"""
    n = math.ceil((y1 - y0) / .215); yaw = math.atan2(-d[1], d[0]); s = (math.sin(yaw), math.cos(yaw))
    part(name, {"type": "flight", "width": r4(w), "run": run, "steps": n, "base": 0, "top": r4(y1 - y0), "landing": landing, "railing": False, "at": [[r4(foot[0] + s[0] * w / 2), r4(y0), r4(foot[1] + s[1] * w / 2), r4(yaw)]], **kw}, about, role)
    if banks:
        for q in S2: piece("stair bank", tail_wall, (n * run, y1 - y0, banks), [foot[0] + s[0] * q * (w + banks) / 2, y0, foot[1] + s[1] * q * (w + banks) / 2, yaw])
    return n * run


# ================================================================ THE GREAT TEMPLE
W = Solid()                                            # its walls, floors and ceilings, and the rooms cut out of them
HX0, HX1, HZ = -41.4, 6.45, 11.3                       # the halls outside: 47.8 x 22.6
R0, R1, R2 = 12.2, 12.8, 13.05                         # the tower's wall planes: the recesses, the bays, the middle bay
BAYS = ((9.5, 12.8, 1), (4.85, 7.85, 1), (0, 3.5, 2))  # |u| from, to: the corner, the next, the middle
for k, (y0, y1, dn) in enumerate(((0, 11.4, 0), (11.4, 17.2, .5))):
    W.add(TX - R0 + dn, TX + R0 - dn, -R0 + dn, R0 - dn, y0, y1)
    for u0, u1, r in BAYS:
        p = (R1 if r == 1 else R2) - dn; u1 = min(u1, p)
        for s in S2:
            W.add(TX + s * u0, TX + s * u1, -p, p, y0, y1)
            W.add(TX - p, TX + p, s * u0, s * u1, y0, y1)
            if not u0: W.add(TX - u1, TX + u1, -p, p, y0, y1); W.add(TX - p, TX + p, -u1, u1, y0, y1)
AX, AZ = -48.0, 7.85                                   # the vestibule's block, two storeys as the tower
W.add(TX, HX0 + .2, -AZ, AZ, 0, 17.2)
W.add(HX0, HX1, -HZ, HZ, 0, 11.4)
W.add(-7.6, HX1, -HZ - .6, HZ + .6, 0, 11.4)
W.add(HX1, 9.95, -8.4, 8.4, 0, FL); W.add(9.95, 13.0, -5.2, 5.2, 0, FL)   # the porch
# the rooms: the cella and the tower's hollow, the two ambulatories, the vestibule and the chamber over it, the halls
CE, I0, I1 = 3.95, 7.15, 9.15
for y0, y1 in ((FL, 10.4), (UP, 15.8)):
    W.cut(TX - I1, TX + I1, -I1, I1, y0, y1); W.add(TX - I0, TX + I0, -I0, I0, y0, y1)
W.cut(TX - CE, TX + CE, -CE, CE, FL, 17.2)
W.cut(TX + CE, -47.9, -1.35, 1.35, FL, 9.0)             # the way in to the linga: through both walls, across the ambulatory
W.cut(TX + CE, TX + I0, -1.0, 1.0, UP + .9, 15.6)       # the opening over it, breast high, from the upper ambulatory
W.cut(-47.9, -42.6, -6.4, 6.4, FL, 10.4); W.cut(-47.4, -42.9, -5.0, 5.0, UP, 15.8)
W.cut(VX - 1.05, VX + 1.05, -AZ - 1, AZ + 1, FL, 8.6)
W.cut(-42.6, HX0, -1.6, 1.6, FL, 9.4)
W.cut(-42.9, -40, -.8, .8, UP + .8, 14.2)
W.cut(HX0, -8.0, -9.9, 9.9, FL, 10.6); W.cut(-6.6, 5.05, -10.5, 10.5, FL, 10.6)
W.cut(-8.0, -6.6, -1.7, 1.7, FL, 9.6); W.cut(5.05, HX1, -2.6, 2.6, FL, 9.6)
for s in S2:                                            # raised floors either side of the great hall's middle way
    W.add(HX0, -8.0, s * 3.2, s * 9.9, FL, FL + .4)
    for x in (4.0,): W.cut(5.05, HX1, s * 4.3, s * 6.1, FL, 8.2)
# the stair in the tower's east wall: from the ambulatory's corner up to the one above
SX0, SX1, NS, SR, ST = -50.95, -49.75, 31, .27, (UP - FL) / 31
W.cut(TX + I1, SX1, 7.5, 8.7, FL, 7.4)
Z1 = 7.5 - NS * SR
for k in range(0, NS, 4):
    e = min(NS, k + 4)
    W.cut(SX0, SX1, 7.5 - k * SR, 7.5 - e * SR, max(FL, FL + k * ST - .3), FL + e * ST + 2.3)
W.cut(SX0, SX1, Z1, Z1 - 1.2, UP, UP + 2.3); W.cut(TX + I1, SX0, Z1, Z1 - 1.2, UP, UP + 2.2)
W.cut(TX + I1, -47.4, -3.9, -2.7, UP, UP + 2.2)         # the door to the chamber over the vestibule
# windows and niches
TW = Face(TX - R1, TX + R1, -R1, R1)


def bore(F, side, u, w, y0, y1, a, b):
    """cut an opening w wide at u in a face, from a out of it to b behind it"""
    p, q = F.at(side, u - w / 2, 0, a), F.at(side, u + w / 2, 0, -b)
    W.cut(p[0], q[0], p[2], q[2], y0, y1)


for side in "snw":
    bore(TW, side, 0, 1.9, FL, 9.6, 1, 4); bore(TW, side, 0, 1.4, 12.3, 15.3, 1, 4)
HF = Face(HX0, HX1, -HZ, HZ)
hu = lambda x, side: (x - HF.c[0]) * (1 if side == "s" else -1)
HWIN = ((-35.6, 1.3, 7.9), (-29.6, 1.3, 7.9), (-23.4, 1.6, 8.6), (-17.4, 1.1, 7.6), (-11.6, 1.1, 7.6))
for side in "sn":
    for x, w, y in HWIN: bore(HF, side, hu(x, side), w, 6.1, y, 1, 3)
NICHE = []                                              # (face, side, u, sill, w, h, out, god)
for side in "snew":
    for lv, (sill, nw, nh, dn) in enumerate(((5.75, 1.2, 2.7, 0), (12.45, 1.05, 2.2, .5))):
        for k, u in enumerate((-11.1, -6.35, 6.35, 11.1)):
            if side == "e" and abs(u) < 11: continue
            NICHE.append((TW, side, u, sill, nw, nh, -dn, (k + lv + "snew".index(side)) % 5))
FB = Face(-7.6, HX1, -HZ - .6, HZ + .6)
for side, us in (("s", (-3.4, 3.2)), ("n", (-3.4, 3.2)), ("e", (-10.2, 10.2))):
    for k, u in enumerate(us): NICHE.append((FB, side, u, 5.8, 1.25, 2.6, 0, k + 1))
AF = Face(AX, HX0, -AZ, AZ)
for F, side, u, sill, w, h, out, g in NICHE:
    bore(F, side, u, w, sill, sill + h * .93, .2 + out, .5 - out)
    piece("niche frame", niche, (w, h), F.at(side, u, sill, out))
    fig("god", g, h * .84, F.at(side, u, sill, out - .3))
part("temple walls", W.part(), "THE GREAT TEMPLE of dry-laid granite: the tower's double wall round the linga, the ambulatories between, the vestibule, the halls, the porch")


# ---- the plinth: the plain dado, then the inscribed mouldings, stepping in and out with the bays
def bays_contour(e, dn=0.0):
    """the tower's outline with its bays, moved out by e (its re-entrant angles closing a little as it goes), from the vestibule's one side round to its other"""
    l = min(.3, max(0, e) * .3); r, m, g = R0 - dn + e, R1 - dn + e, R2 - dn + e
    H = [(m, -m), (m, -9.5 + l), (r, -9.5 + l), (r, -7.85 - l), (m, -7.85 - l), (m, -4.85 + l), (r, -4.85 + l), (r, -3.5 - l), (g, -3.5 - l)]
    H = H + [(a, -b) for a, b in H[:0:-1]]
    out = []
    for k in range(4):
        c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        out.append([(TX + a * c - b * s, a * s + b * c) for a, b in H])
    first, last = out[0][-3:], out[0][:3]
    z = AZ - .3; return [(TX + r, z), *first, *out[1], *out[2], *out[3], *last, (TX + r, -z)]


part("tower plinth", band(rect_contour(TX - 14.2, TX + 14.2, -14.2, 14.2), prof(DADO, 0, 1.4)).part(), "the tower's plinth, 30.2 m square, and over it the mouldings cut with Rajaraja's gifts and laws", "inscribed")
part("tower base", strip(bays_contour, prof(BASE, 1.4, 3.6)).part(), role="inscribed")
part("tower cornice", strip(bays_contour, prof(ROLL, 10.0, 2.0)).part(), "the great drooping cornices over the two storeys of the wall")
part("tower upper cornice", strip(lambda e: bays_contour(e, .5), prof(ROLL, 15.9, 1.7)).part())
W2 = Solid()                                            # the ledge the first pavilions stand on
W2.add(TX - 12.35, TX + 12.35, -12.35, 12.35, 17.2, 17.6)
for s in S2:                                            # (its two outer faces only: the passage to the upper chamber goes through the others)
    for nm, P in (("plinth", prof(DADO, 0, 1.4, 1.1)), ("base", prof(BASE, 1.4, 3.6, .8)), ("cornice", prof(ROLL, 10.0, 2.0, .8))):
        part(f"vestibule {nm} {'s' if s > 0 else 'n'}", strip(lambda e: [(AX, s * (AZ + e)), (HX0, s * (AZ + e))], P).part(), role="granite" if nm == "cornice" else "inscribed")
mould("vestibule upper cornice", (AX, HX0, -AZ, AZ), ROLL, 15.9, 1.7, .8)
for nm, r in (("hall", (HX0, HX1 - 3, -HZ, HZ)), ("hall front", (-7.6, HX1, -HZ - .6, HZ + .6))):
    mould(f"{nm} plinth", r, DADO, 0, 1.4, 1.35, role="inscribed"); mould(f"{nm} base", r, BASE, 1.4, 3.6, .8, role="inscribed"); mould(f"{nm} cornice", r, ROLL, 10.0, 2.0, .85)
mould("porch base", (HX1, 9.95, -8.4, 8.4), BASE, 0, FL, .5); mould("porch front base", (9.0, 13.0, -5.2, 5.2), BASE, 0, FL, .5)
box("hall attics", 12.6, 7.6, 3.1, [[-.7, 11.95, s * 7.9, 0] for s in S2], "the masonry heaped over the front hall's two sides, the start of something never finished", flatRoof=True)
box("hall attic copings", 13.0, 8.0, .35, [[-.7, 15.05, s * 7.9, 0] for s in S2], flatRoof=True)

# ---- the walls' order: pilasters, vases between the bays, the frieze of vyalas, kudus on the cornices
for side in "snew":
    for y, H, dn in ((FL, 5.0, 0), (12.0, 3.9, .5)):
        for s in S2:
            for u in (12.4, 9.9, 7.45, 5.25, 3.1, 1.35):
                if side == "e" and u < 9: continue
                piece("wall pilaster", pilaster, (H, .5 if u > 2 else .4, .22), TW.at(side, s * u, y, (R2 - R1 if u < 3.5 else 0) - dn))
            for u in (8.67, 4.17):
                if side == "e" and u < 9: continue
                piece("vase pilaster", vase, (H * .96,), TW.at(side, s * u, y, R0 - R1 - dn))
            if side != "e": fig("relief guardian" if y == FL else "god", 0, 3.5 if y == FL else 2.3, TW.at(side, s * 2.25, y + .15, R2 - R1 - dn + .02))
    for y, dn, k in ((FL - 1.33, .66, 13.4), (11.42, .42, 13.1)):
        for i in range(int(2 * k / .82) + 1):
            u = -k + 2 * k * i / int(2 * k / .82)
            if side == "e" and abs(u) < 8.2: continue
            r = R0 if 7.6 < abs(u) < 9.7 or 3.7 < abs(u) < 4.7 else R2 if abs(u) < 3.6 else R1
            piece("frieze beast", vyala, (.5 if y < 9 else .4,), TW.at(side, u, y, r - R1 + dn - .12))
    for y, dn, out, sz in ((10.5, 0, 1.0, 1.0), (16.3, .5, 1.0, .9)):
        for u in (11.1, 6.35, 2.4):
            for s in S2:
                if side == "e" and u < 9: continue
                piece("cornice kudu", lambda w, h: (lambda M: (fan(M, w, h, .2), M)[1])(Mesh()), (1.1 * sz, .95 * sz), TW.at(side, s * u, y, (R2 - R1 if u < 3 else 0) - dn + out))
for side in "sn":
    for y, H in ((FL, 5.0), (12.0, 3.9)):
        for u in (-2.9, 2.9): piece("wall pilaster", pilaster, (H, .45, .22), AF.at(side, u, y))
    for x in (-39.6, -37.4, -33.8, -31.4, -27.6, -25.3, -21.4, -19.2, -15.6, -13.3, -9.6): piece("wall pilaster", pilaster, (5.0, .5, .2), HF.at(side, hu(x, side), FL))
    for x in (-38.5, -32.6, -26.4, -20.3, -14.4): piece("vase pilaster", vase, (4.8,), HF.at(side, hu(x, side), FL))
    for x in (-6.9, -.5, 5.75): piece("wall pilaster", pilaster, (5.0, .5, .22), FB.at(side, (x - FB.c[0]) * (1 if side == "s" else -1), FL))
    for i in range(38): piece("frieze beast", vyala, (.5,), HF.at(side, -22.6 + i * 1.0, FL - 1.33, .42)) if abs(hu(0, side)) else None
    for x in (-38.5, -32.6, -26.4, -20.3, -14.4): piece("cornice kudu", lambda w, h: (lambda M: (fan(M, w, h, .2), M)[1])(Mesh()), (1.0, .85), HF.at(side, hu(x, side), 10.5, .85))
for s in S2:
    for u in (11.5, 8.9): piece("wall pilaster", pilaster, (5.0, .5, .22), FB.at("e", s * u, FL))
    fig("relief guardian", 0, 3.6, [HX1 + .1, FL + .05, s * 7.0, Q])
bars_ = lambda w, h, y0: {"type": "bars", "w": .06, "lines": [[r4(u), 0, 0, r4(u), r4(h), 0] for u in [-w / 2 + w * k / 4 for k in range(5)]] + [[r4(-w / 2), r4(v), 0, r4(w / 2), r4(v), 0] for v in [h * k / max(4, round(h / .5)) + .01 for k in range(max(4, round(h / .5)) + 1)]]}
gl = {}
for side in "snw": gl.setdefault((1.9, 4.6), []).append(TW.at(side, 0, FL, -.5)); gl.setdefault((1.4, 3.0), []).append(TW.at(side, 0, 12.3, -1.0))
for side in "sn":
    for x, w, y in HWIN: gl.setdefault((w, r4(y - 6.1)), []).append(HF.at(side, hu(x, side), 6.1, -.5))
gl.setdefault((1.6, 2.6), []).append([-41.7, UP + .8, 0, Q])
for i, ((w, h), at) in enumerate(gl.items()): part(f"window grille {i + 1}", {**bars_(w, h, 0), "at": rnd(at)}, "the wooden grilles in the windows" if not i else None, "wood")

# ---- the vimana: thirteen storeys, hollow
TH = [2.95 - 1.1 * k / 12 for k in range(13)]           # 31.2 m in all
y, tiers = 17.6, []
kf = (48.4 - 17.6) / sum(TH)
for h in TH: a = 12.0 - 7.7 * (y - 17.6) / (48.4 - 17.6); tiers.append((a, a, h * kf)); y += h * kf
V = Solid()
V.add(TX - 12.35, TX + 12.35, -12.35, 12.35, 17.2, 17.6)
yt = storeys("vimana", (TX, 0), 17.6, tiers, lambda a, b, y0, y1: V.add(TX - a, TX + a, -b, b, y0, y1), "THE VIMANA: thirteen storeys drawing in, each a wall, a cornice and a row of little pavilions before the next", figures=3, great=True)
V.add(TX - 3.9, TX + 3.9, -3.9, 3.9, 48.4, 48.6)
for k in range(24): n = 3.95 - 3.2 * k / 23; V.cut(TX - n, TX + n, -n, n, 17.2 + 30.4 * k / 24, 17.2 + 30.4 * (k + 1) / 24)   # corbelled in to a flue
for side in "sw n".replace(" ", ""):                     # the first storey's openings, a shaft of light into the hollow
    p, q = Face(TX - 12, TX + 12, -12, 12).at(side, -.5, 0, .3), Face(TX - 12, TX + 12, -12, 12).at(side, .5, 0, -8.5)
    V.cut(p[0], q[0], p[2], q[2], 18.0, 19.0)
part("vimana walls", V.part(), "the tower's shell, corbelled in over the linga")
tip = crown("vimana", TX, 48.4, 0, 3.88, 1.75, 3.55, 4.75, 3.81, nandi=1.98, about="the crown: the slab with its Nandis, the eight-sided neck, the dome of several stones with its four great kudus")
# the great gable over the vestibule, before the tower's east face
U = Solid(); U.add(-52.0, -41.8, -6.6, 6.6, 17.2, 20.2); U.add(-53.5, -43.2, -5.4, 5.4, 20.2, 22.4); U.cut(-43.4, -41, -.8, .8, 17.9, 19.8)
U.add(-41.4, -34.5, -6.6, 6.6, 11.4, 15.6); U.add(-41.4, -31.0, -5.4, 5.4, 11.4, 13.4)
for z in (-3.6, 0, 3.6): U.cut(-35.0, -34, z - .7, z + .7, 11.9, 14.4)
part("vestibule upper works", U.part(), "the raised front of the tower over the vestibule", "granite")
mould("vestibule top cornice", (-52, -41.8, -6.6, 6.6), ROLL, 19.6, .9, .5); mould("vestibule crest cornice", (-53.5, -43.2, -5.4, 5.4), ROLL, 21.9, .8, .4)
M = Mesh(); arc = [(5.2 * math.cos(t), 4.6 * math.sin(t)) for t in [PI * k / 14 for k in range(15)]]
M.rings([[(x, yy, z) for z, yy in arc] for x in (0, -9.4)]); M.plate([(z * 1.08, yy * 1.08) for z, yy in arc], -.2, .35, axis="x")
N = Mesh(); fan(N, 4.6, 5.6, .5, 0, .3, .3)
for q in S2: fan(N, 2.0, 2.2, .3, q * 3.4, .2, .3)
M.put(N.V, N.F, lambda p: (p[2], p[1], -p[0]))
part("vestibule gable", M.part(at=[[-43.6, 22.6, 0, 0]]), "its great horseshoe gable")
UF = Face(-52.0, -41.8, -6.6, 6.6)
for u in (-5.2, -3.0, 3.0, 5.2): piece("wall pilaster", pilaster, (2.4, .4, .18), UF.at("e", u, 17.6)); fig("god", int(abs(u)) % 5, 1.5, UF.at("e", u * .78, 17.65, .05))

# ---- the porch: pillars, its broad drooping eaves
PF = [(12.3, z, 5.1) for z in (-4.5, -1.9, 1.9, 4.5)] + [(9.2, z, 5.1 if abs(z) < 5 else 4.2) for z in (-7.6, -4.5, -1.9, 1.9, 4.5, 7.6)]
for x, z, h in PF: piece("porch pillar", pillar, (h, .75 if abs(z) == 4.5 else .55), [x, FL, z, 0])
box("porch side roofs", 4.0, 3.4, .7, [[8.2, 9.2, s * 6.9, 0] for s in S2], flatRoof=True); box("porch roof", 7.0, 10.6, .7, [[9.6, 10.1, 0, 0]], flatRoof=True)
EAVE = [(-.4, .55), (.2, .3), (1.5, -.15), (1.75, -.5), (1.85, -.5), (1.7, .05), (1.1, .55), (.3, .95), (-.4, 1.05)]
RIB = lambda k: Mesh().rings([[(u, v + o, z) for u, z in ((-.06, e), (.06, e))] + [(u, v + o - .12, z) for u, z in ((.06, e), (-.06, e))] for e, v, o in ((1.78 * k, -.42 * k, .03), (1.7 * k, .08 * k, .05), (1.1 * k, .57 * k, .05), (.3 * k, .97 * k, .04))])
for nm, r, y0, k in (("porch eaves", (HX1 + .3, 13.0, -5.2, 5.2), 10.2, 1.0), ("porch side eaves n", (HX1 + .3, 10.0, -8.5, -5.4), 9.3, .72), ("porch side eaves s", (HX1 + .3, 10.0, 5.4, 8.5), 9.3, .72)):
    M, F, L = band(rect_contour(*r), [(e * k, y0 + v * k) for e, v in EAVE]), Face(*r), RIB(k)
    for side in "sne":
        if k < 1 and side == ("s" if nm[-1] == "n" else "n"): continue
        n = round(2 * F.half[side] / .48)
        for i in range(n + 1): q = F.at(side, -F.half[side] + 2 * F.half[side] * i / n, y0); M.put(L.V, L.F, lambda v: dv.off(q, *v)[:3])
    part(nm, M.part(), "the porch's eaves, a roll of stone ribbed like thatch" if k == 1 else None)
box("porch parapet", 3.6, 9.6, .45, [[10.6, 10.8, 0, 0]], flatRoof=True)
L_ = 24 * .28
stair("main stair", (13.0 + L_, 0), (-1, 0), 4.6, G0, FL, "the stair to the porch")
for s in S2:
    stair(f"porch side stair {'s' if s > 0 else 'n'}", (8.25, s * (8.4 + L_)), (0, -s), 2.4, G0, FL)
    stair(f"vestibule stair {'s' if s > 0 else 'n'}", (VX + .35, s * (AZ + 1.2 + L_)), (0, -s), 1.9, G0, FL, "the stairs to the vestibule's two side doors" if s > 0 else None, banks=.35, landing=1.3)

# ---- inside: the halls' pillars and beams, the guardians, the linga, the paintings and the dancers
for i in range(6):
    x = -38.6 + 5.55 * i
    for z in (2.6, 6.4):
        for s in S2: piece("hall pillar", pillar, ((5.25 if z < 3 else 4.85), .72), [x, FL + (0 if z < 3 else .4), s * z, 0])
for x in (-3.9, 2.0):
    for z in (2.6, 6.6):
        for s in S2: piece("hall pillar", pillar, (5.25, .75), [x, FL, s * z, 0])
box("hall beams", 33.4, .62, .37, [[-24.7, 10.24, s * z, 0] for s in S2 for z in (2.6, 6.4)], "the granite beams over the rows"); box("front hall beams", 11.65, .62, .37, [[-.78, 10.24, s * z, 0] for s in S2 for z in (2.6, 6.6)])
for s in S2:
    fig("guardian", 0, 3.3, [HX0 + .28, FL + .4, s * 4.4, Q], "dark"); fig("guardian", 0, 3.3, [-6.3, FL, s * 4.4, Q], "dark"); fig("guardian", 0, 2.7, [-47.55, FL, s * 3.0, Q], "dark")
box("sanctum ceiling", 2 * CE + .3, 2 * CE + .3, .2, [[TX, 10.6, 0, 0]], "the sanctum's flat ceiling at the head of the lower storey; the hollow tower goes on over it, seen from the dancers' ambulatory (no published section found: its level and its timber are ours)", "wood", flatRoof=True)
box("sanctum ceiling beams", .3, 2 * CE + .3, .3, [[TX + x, 10.32, 0, 0] for x in (-2.6, 0, 2.6)], role="wood")
part("great linga", linga(.85, 3.95, 2.45, 1.25, 1.0, 32).part(at=[[TX, FL, 0, 0]]), "THE LINGA of Rajarajesvara in its round pedestal, 3.95 m", "polished")
part("linga cloth", Mesh().lathe([(.86, 0), (.89, .05), (.88, .45), (.86, .5)], 32).part(at=[[TX, FL + 1.9, 0, 0]]), "the cloth wound round it", "cloth")
A("sanctum lamps", {"type": "column", "radius": .13, "height": 1.5, "sides": 8, "taper": .5, "at": rnd([[TX + 3.2, FL, s * 1.75, 0] for s in S2])}); ROLE.setdefault("brass", []).append("sanctum lamps")
IW = Face(TX - I0, TX + I0, -I0, I0)
kar, blank, n = [], [], 0
for side in "eswn":                                      # the 108 karanas round the upper ambulatory, from the door sunwise: 81 carved, 27 left blank
    for k in range(27):
        u = -6.76 + 13.52 * k / 26
        if side == "e" and abs(u) < 1.0: u += math.copysign(.0, u)
        p = IW.at(side, u, UP + (.95 if not (side == "e" and abs(u) < 1.15) else 0), 0)
        n += 1
        if side == "e" and abs(u) < 1.15: p = IW.at(side, u, UP + .06, 0)
        (blank if n > 81 else kar).append(p)
        if n <= 81: fig("dancer", n % 9, .62, dv.off(p, 0, .1, .09), "dancers")
box("karana panels", .5, .1, .82, [dv.off(p, 0, 0, .04) for p in kar + blank], "the panels of the 108 karanas, Shiva's dance: 81 carved, the last 27 left blank as the masons left them")
AW = Face(TX - 5, TX + 5, -5, 5)
for side in "snw": fig("god", 1 if side == "w" else 2, 3.4, [(TX if side != "w" else TX - I0 - .15), FL + .3, {"s": I0 + .15, "n": -I0 - .15, "w": 0}[side], {"s": 0, "n": PI, "w": -Q}[side]], "dark")
box("ambulatory pedestals", 1.7, .8, .32, [[TX, FL, s * (I0 + .3), 0] for s in S2] + [[TX - I0 - .3, FL, 0, Q]], role="dark")
part("tower stair", {"type": "flight", "width": 1.18, "run": SR, "steps": NS, "base": 0, "top": r4(UP - FL), "landing": 0, "soffit": .28, "railing": False, "at": [[r4(SX1 - .01), FL, 7.5, r4(Q)]]}, "the stair in the thickness of the wall, up to the dancers", "steps")
AIR = []


def air(name, x0, x1, z0, z1, y0, y1, hole=None):
    A(name, {"type": "interior", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "height": r4(y1 - y0), **({"hole": {"rect": hole}} if hole else {}), "at": [[r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0]]}); AIR.append(name)


air("cella air", TX - CE, TX + CE, -CE, CE, FL, 48)
for k, (y0, y1) in enumerate(((FL, 10.4), (UP, 15.8))): air(f"ambulatory air {k + 1}", TX - I1, TX + I1, -I1, I1, y0, y1, [2 * I0, 2 * I0])
air("vestibule air", -51.7, HX0, -6.4, 6.4, FL, 10.4); air("chamber air", -51.7, -42.8, -5, 5, UP, 15.8); air("hall air", HX0, -7.3, -9.9, 9.9, FL, 10.6); air("front hall air", -7.3, 5.4, -10.5, 10.5, FL, 10.6)

# ================================================================ THE CLOISTER
C, CF, CR = Solid(), .75, 4.25                          # its floor; its ceiling
for s in S2:
    for a, b, long in ((CX, BX, True), (CZ, BZ, False)):
        r = lambda q0, q1, y0, y1, f=C.add: f(s * q0, s * q1, -CZ, CZ, y0, y1) if long else f(-CX, CX, s * q0, s * q1, y0, y1)
        r(b - .45, a, 0, .45); r(b, a, 0, CF); r(b - .1, a, CR, CR + .55); r(b + .7, a, CR + .5, 6.8); r(a - 1.2, a, 0, 8.0)
for s in S2:
    for a, b, long in ((CX, BX, True), (CZ, BZ, False)):
        if long: C.cut(s * b, s * (a - 1.2), -CZ + 1.2, CZ - 1.2, CF, CR)
        else: C.cut(-CX + 1.2, CX - 1.2, s * b, s * (a - 1.2), CF, CR)
GH = 11.6                                               # the gopura's gap
C.cut(BX - 1, CX + 1, -GH, GH, 0, 9)
CELL, LING = [], []                                     # 36 shrines of the lords of the directions and the rest, the lingas between them
wx, wz = CX - 1.2, CZ - 1.2
for side, half, mids in (("n", 100, 13), ("s", 100, 13), ("w", 42, 6), ("e", 0, 4)):
    for k in range(mids): CELL.append((side, -half + 2 * half * k / (mids - 1) if side != "e" else (-46, -28, 28, 46)[k]))
IN = Face(-wx, wx, -wz, wz)
for side, u in CELL:
    def c(u0, u1, d0, d1, y0, y1, f):
        p, q = IN.at(side, u + u0, 0, -d0), IN.at(side, u + u1, 0, -d1); f(p[0], q[0], p[2], q[2], y0, y1)
    c(-2.1, 2.1, 0, 2.55, CF, CR, C.add); c(-1.75, 1.75, 0, 2.2, CF, CR - .3, C.cut); c(-.65, .65, 2.1, 2.7, CF, CF + 2.3, C.cut)
    LING.append(dv.off(IN.at(side, u, CF, -.95), 0, 0, 0)); air(f"cell air {len(LING)}", *(lambda p: (p[0] - 1.6, p[0] + 1.6, p[2] - 1.0, p[2] + 1.0))(IN.at(side, u, 0, -1.1)), CF, CR)
for side, u, w in (("n", 33.0, 1.9), ("s", -33.0, 1.9)):   # the small gates of the long sides
    p, q = IN.at(side, u - w / 2, 0, -.2), IN.at(side, u + w / 2, 0, 2); C.cut(p[0], q[0], p[2], q[2], CF, CF + 2.7)
    p = IN.at(side, u, 0, 1.2); box(f"side gate step {side}", 3.0, 1.2, .4, [dv.off(p, 0, 0, .6)], role="steps")
free = lambda side, u: all(s != side or abs(v - u) > 2.9 for s, v in CELL) and abs(u - {"n": 33, "s": -33}.get(side, 999)) > 2
for side, half in (("n", 113), ("w", 54)):
    k = 0
    for i in range(int(2 * half / 2.45)):
        u = -half + 2.45 * i + 1
        if free(side, u) and len(LING) < 108: LING.append(IN.at(side, u, CF, -1.0))
part("cloister", C.part(), "THE CLOISTER round the court, 240.8 x 121.9 m: a wall two storeys high outside, a pillared gallery within, its 36 small shrines")
part("cloister lingas", linga(.17, 1.0, .5, .55, .35).part(at=rnd(LING)), "108 lingas: one in each shrine, the rest in rows along the north and west galleries", "polished")
box("linga plinths", 1.15, 1.15, .22, [[p[0], p[1] - .02, p[2], p[3]] for p in LING])
IE = Face(-BX, BX, -BZ, BZ)
npost = 0
for side in "snew":
    half = IE.half[side]; m = round(2 * half / 3.02)
    for i in range(m + 1):
        u = -half + .55 + (2 * half - 1.1) * i / m
        if side == "e" and abs(u) < 14.9: continue
        if (side in "ew" and i in (0, m)) is False: piece("cloister pillar", post, (CR - CF, .5), dv.off(IE.at(side, u, CF, .5), 0, 0, 0)); npost += 1
    for i in range(m + 2):
        u = -half - 1.6 + (2 * half + 3.2) * i / (m + 1)
        if side == "e" and abs(u) < 12.4 or side in "ew" and i in (0, m + 1) or any(s == side and abs(abs(v - u) - 0) < 2.35 for s, v in CELL): continue
        piece("cloister pillar", post, (CR - CF, .5), IE.at(side, u, CF, 2.5)); npost += 1
for k, (p, q) in enumerate((((-1, -1), (1, -1)), ((1, -1), (1, None)), ((1, None), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))):   # its eaves toward the court, a side at a time, broken at the gopura
    end = lambda s, o: [(s[0] * (BX - e * .75), CR + .35 + v * .75, s[1] * (BZ - e * .75) if s[1] else o * GH) for e, v in EAVE]
    part(f"cloister eaves {k + 1}", Mesh().rings([end(p, 1), end(q, -1)]).part(), "its eaves toward the court" if not k else None)
OUT = Face(-CX, CX, -CZ, CZ)
for side in "snew":
    half = OUT.half[side]; m = round(2 * half / 3.7)
    for i in range(m + 1):
        u = -half + .5 + (2 * half - 1) * i / m
        if side == "e" and abs(u) < 14.9 or side in "sn" and abs(u - (33 if side == "n" else -33)) < 1.6: continue
        for y0, H in ((1.1, 2.9), (4.6, 2.7)): piece("cloister pilaster", flat_pilaster, (H, .42, .16), OUT.at(side, u, y0))
for nm, y0, h in (("cloister plinth", 0, 1.1), ("cloister string", 4.0, .6), ("cloister coping", 7.3, .7)):   # broken at the gopura
    P = prof(DADO if y0 < 4 else ROLL, y0, h, .4)
    for s in S2:
        pts = [(CX, s * GH), (CX, s * CZ), (-CX, s * CZ), (-CX, 0)][::s]
        R = []
        for i, (x, z) in enumerate(pts):
            nx = 1 if x > 0 else -1; nz = s if abs(z) == CZ else 0
            R.append([(x + nx * e, yy, z + nz * e) for e, yy in P])
        M = Mesh().rings([list(r) for r in R])
        if y0 < 4: pass
        part(f"{nm} {'s' if s > 0 else 'n'}", M.part())
for side in "snew":                                      # Nandis lying along the wall's top, looking in
    half = OUT.half[side] - 2.5; m = round(2 * half / 8.3)
    for i in range(m + 1):
        u = -half + 2 * half * i / m
        if side == "e" and abs(u) < 14: continue
        p = OUT.at(side, u, 8.0, -.55); fig("roof nandi", 0, 1.35, [p[0], p[1], p[2], 0 if side in "sn" else Q])
# small domed shrines on the roof: the corners and the middles of the long sides
K = Solid()
for i, (x, z) in enumerate([(sx * (CX - 3.4), sz * (CZ - 3.4)) for sx in S2 for sz in S2] + [(x, sz * (CZ - 3.4)) for x in (-50, 50) for sz in S2] + [(-CX + 3.4, 0)]):
    K.add(x - 1.7, x + 1.7, z - 1.7, z + 1.7, 6.7, 8.6)
    M = Mesh(); cornice(M, 0, 0, 3.4, 3.4, 0, .5, .35); piece("roof shrine", lambda s: (cornice(M, 0, 0, s, s, 0, .5, .35), M)[1], (3.4,), [x, 8.5, z, 0])
    crown(f"roof shrine {i + 1}", x, 8.95, z, 1.5, .7, 1.35, 1.7, .8)
part("roof shrine walls", K.part())

# ================================================================ THE GOPURAS
def gopura(name, x, HD, HW, pl, body, tiers, top, pw, ph, about, guards=False):
    """a gate tower at x, its halves HD (along the way) and HW: a plinth `pl` (out, height), the wall to `body`, storeys, and the barrel crown `top` (half along,
    half across, neck, rise); the way through pw wide, ph high, benches and guards' rooms beside it"""
    G = Solid(); G.add(x - HD, x + HD, -HW, HW, 0, body)
    G.add(x - HD - pl[0], x + HD + pl[0], -HW - pl[0], HW + pl[0], 0, pl[1] * .55)
    for s in S2:
        G.cut(x - HD * .45, x + HD * .45, s * pw / 2, s * (HW - 2.6), .6, .6 + min(5.2, ph - 1.2))   # rooms beside the way, a step up
        if guards: G.cut(x + HD - .75, x + HD + 1, s * (HW * .5 - 1.75), s * (HW * .5 + 1.75), pl[1] + .7, body - 1.6)
        G.cut(x + HD - 2.2, x + HD + 5, s * (HW * .78 - .45), s * (HW * .78 + .45), pl[1] + 1.4, pl[1] + 3.4) if not guards else None
    G.cut(x - HD - 9, x + HD + 9, -pw / 2, pw / 2, G0, ph)
    y = body
    walls = lambda a, b, y0, y1: G.add(x - a, x + a, -b, b, y0, y1)
    F = Face(x - HD, x + HD, -HW, HW)
    y = storeys(name, (x, 0), y, tiers, walls, centre=2.0, small=.75, figures=len(tiers))
    a, b, neck, rise = top; G.add(x - a, x + a, -b, b, y, y + neck)
    for s in S2:                                         # a dark window in the middle of each storey, front and back
        yy = body
        for hx, hz, h in tiers: p = Mesh(); piece("gopura window", lambda w, h: Mesh().box(0, 0, w, .1, 0, h), (.9, .42 * h), [x + s * (hx + .19), yy + .05, 0, s * Q]); yy += h
    part(f"{name} walls", G.part(), about)
    # the mouldings, broken by the way: each half its own
    for s in S2:
        def half(e, w=HW, d=HD): z0, z1 = pw / 2 + .55, w + e; return [(x - d - e, s * z0), (x - d - e, s * z1), (x + d + e, s * z1), (x + d + e, s * z0)]
        o = pl[0]; q = "s" if s > 0 else "n"
        part(f"{name} plinth {q}", strip(lambda e: half(e, HW + o - .9, HD + o - .9), prof(DADO, 0, pl[1] * .55)).part()); part(f"{name} base {q}", strip(half, prof(BASE, pl[1] * .55, pl[1] * .45 + .7, .6)).part(), role="inscribed")
        for e in S2: box(f"{name} jamb {q}{'e' if e > 0 else 'w'}", 1.0, .8, ph, [[x + e * (HD + .1), G0, s * (pw / 2 + .38), 0]])
        for side in "ew":
            for u in [pw / 2 + 1.4] + ([HW * .5 - 2.25, HW * .5 + 2.25] if guards and side == "e" else [HW * .42, HW * .6]) + [HW * .86, HW - .35]:
                piece("gopura pilaster", pilaster, (body - pl[1] - .7, .5, .22), F.at(side, s * u, pl[1] + .7))
        for u in (-.8, -.3, .3, .8): piece("gopura pilaster", pilaster, (body - pl[1] - .7, .5, .22), F.at("s" if s > 0 else "n", u * HD, pl[1] + .7))
        for side in "ew":                                  # panels of figures between the pilasters, kudus on the cornice
            for u in ([HW * .51, HW * .73] if not (guards and side == "e") else []): 
                if guards: p = F.at(side, s * u, pl[1] + 1.5); piece("niche frame", niche, (1.1, 2.6), p); fig("god", int(u * 3) % 5, 2.1, dv.off(p, 0, 0, .1))
                elif u < HW * .6: piece("gopura window", lambda w, h: Mesh().box(0, 0, w, .1, 0, h), (.8, 2.1), F.at(side, s * u, pl[1] + 2.0))
            for u in (.22, .5, .78): piece("cornice kudu", lambda w, h: (lambda M: (fan(M, w, h, .2), M)[1])(Mesh()), (1.4, 1.2), F.at(side, s * u * HW, body - .6, .85))
        for u in (-.55, .55) if guards else ():
            p = F.at("s" if s > 0 else "n", u * HD, pl[1] + 1.5); piece("niche frame", niche, (1.1, 2.6), p); fig("god", 1, 2.1, dv.off(p, 0, 0, .1))
        if guards: fig("guardian", 0, body - pl[1] - 2.4, F.at("e", s * HW * .5, pl[1] + .7, -.42)); fig("god", 2, 2.4, F.at("e", s * HW * .93 - s * .2, pl[1] + 1.5, .02))
    mould(f"{name} cornice", (x - HD, x + HD, -HW, HW), ROLL, body - 1.0, 1.5, .9)
    box(f"{name} door leaves", .16, pw * .47, ph * .72, [[x + HD * .45 + q * 0 - pw * .235 + .1, G0, s * (pw / 2 - .12), Q] for s in S2 for q in (0,)], role="wood")
    # the crown: a barrel along the front, great horseshoes at its ends, a row of pots
    M = Mesh(); arc = [(1.12 * a * math.cos(t) * (1 + .1 * math.sin(2 * t) ** 2), rise * math.sin(t)) for t in [PI * k / 12 for k in range(13)]]
    M.rings([[(dx, dy, s * b) for dx, dy in arc] for s in S2])
    for s in S2:
        N = Mesh(); fan(N, 2.9 * a, rise * 1.5, .7, 0, -.35 * rise, 0); M.put(N.V, N.F, lambda p: (s * p[0], p[1], s * (b - .1) + s * p[2]))
    for s in S2:
        N = Mesh(); fan(N, rise * .95, rise * 1.02, .4, 0, 0, 1.1 * a)
        for u in S2: fan(N, rise * .4, rise * .5, .25, u * b * .55, .05 * rise, 1.12 * a)
        M.put(N.V, N.F, lambda p: (s * p[2], p[1], -s * p[0]))
    part(f"{name} crown", M.part(at=[[r4(x), r4(y + neck - .05), 0, 0]]), "its barrel crown with flaming gables")
    P = Mesh(); m = 5 if guards else 7
    for k in range(m): pot(P, 0, 0, -b * .78 + 1.56 * b * k / (m - 1), 1.35, 10)
    part(f"{name} pots", P.part(at=[[r4(x), r4(y + neck + rise - .1), 0, 0]]), role="copper")
    return y + neck + rise + 1.25


RX = 117.0
ga = gopura("Rajarajan gopura", RX, 7.0, 11.8, (2.4, 2.7), 11.4, [(6.7, 12.2, 3.9), (5.3, 9.4, 3.2)], (2.9, 7.0, 1.6, 2.5), 4.6, 8.4,
            "THE RAJARAJAN GOPURA, the inner gate: two storeys and a barrel crown over a wall where two guardians nearly six metres tall stand", True)
kx0, kx1, kz0, kz1 = osm(120390895)
gb = gopura("Keralantakan gopura", (kx0 + kx1) / 2, 8.0, 13.6, (1.2, 5.2), 11.6, [(7.7, 13.7, 4.4), (6.6, 11.6, 3.4), (5.4, 9.6, 3.0), (4.4, 7.8, 2.6)], (3.0, 6.4, 1.3, 2.5), 5.0, 8.9,
            "THE KERALANTAKAN GOPURA, the outer gate, four storeys and a barrel crown, 30 m")

# ================================================================ NANDI
nx0, nx1, nz0, nz1 = osm(55904677, 12.9)
NX = (nx0 + nx1) / 2
NP = Solid()
NP.add(NX - 13.5, NX + 13.5, -12.5, 12.5, 0, 1.05)
for k, y in ((1, .81), (2, .56)):
    for s in S2: NP.add(NX - 13.5 - .55 * k, NX + 13.5 + .55 * k, -4, 4, 0, y); NP.add(NX - 4, NX + 4, -12.5 - .55 * k, 12.5 + .55 * k, 0, y)
NP.add(NX - 6.1, NX + 6.1, -6.1, 6.1, 1.05, 1.95)
for k in (1, 2): NP.add(NX - 6.1 - .55 * (3 - k), NX + 6.1 + .55 * (3 - k), -1.6, 1.6, 1.05, 1.21 + .25 * k)
NP.add(NX - 3.3, NX + 3.3, -1.9, 1.9, 1.95, 2.5)
part("nandi platform", NP.part(walked=True), "NANDI'S PLATFORM and the floor of his pavilion")
mould("nandi platform moulding", (NX - 13.5, NX - 4.9, -12.5, 12.5), DADO, .15, .9, .12); mould("nandi platform moulding 2", (NX + 4.9, NX + 13.5, -12.5, 12.5), DADO, .15, .9, .12)
fig("nandi", 0, 6.0, [NX - .1, 2.5, 0, PI], "polished")
for x in (-5.4, -2.0, 2.0, 5.4):
    for z in (-5.4, -3.1, 3.1, 5.4):
        big = abs(x) < 3 and abs(z) < 4 or abs(x) > 5 and abs(z) < 4
        piece("nandi pillar", pillar, (6.6 if big else 5.4, .85 if big else .5), [NX + x, 1.95, z, 0])
NR = Solid(); NR.add(NX - 6.6, NX + 6.6, -6.6, 6.6, 7.35, 7.9); NR.cut(NX - 5.9, NX + 5.9, -2.5, 2.5, 7.3, 8); NR.add(NX - 6.2, NX + 6.2, -3.7, 3.7, 8.55, 9.1); NR.add(NX - 6.2, NX + 6.2, -3.7, -2.5, 7.9, 8.6); NR.add(NX - 6.2, NX + 6.2, 2.5, 3.7, 7.9, 8.6)
part("nandi roof", NR.part(), "the pavilion's flat roof, raised over Nandi, its ceiling painted: the Nayaks' work, 16th century", "nandi roof")
part("nandi eaves", band(rect_contour(NX - 6.4, NX + 6.4, -6.4, 6.4), [(e * .55, 7.4 + v * .55) for e, v in EAVE]).part())
FX = NX - 16.2
part("flagstaff", Mesh().box(0, 0, 2.6, 2.6, 0, .5).box(0, 0, 1.9, 1.9, .5, 1.5).lathe([(1.0, 1.5), (1.1, 1.9), (.35, 2.3), (.3, 2.5)], 12).part(at=[[r4(FX), G0, 0, 0]]), "the flagstaff before Nandi, sheathed in copper")
part("flagstaff mast", Mesh().lathe([(.24, 2.3), (.2, 11.6), (.32, 11.7), (.2, 11.9), (.08, 12.6)], 10).box(-.8, 0, 1.6, .14, 10.8, 10.95).box(-.8, 0, 1.4, .14, 11.4, 11.55).box(-1.4, 0, .1, .1, 10.8, 11.55).part(at=[[r4(FX), G0, 0, 0]]), role="copper")
part("offering stone", Mesh().box(0, 0, 1.8, 1.8, 0, .5).lathe([(.7, .5), (.45, .8), (.75, 1.2), (.8, 1.35), (.2, 1.5)], 12).part(at=[[r4(FX - 5.5), G0, 0, 0]]))

# ================================================================ THE SHRINES
def shrine(name, X, Z, yaw, B, H, t, blocks, tiers, dome, about, order=2.0, doors=1.3, image="god", porch=None, gods=2, stairs=True, fine=False, open_hall=False, side=False):
    """a shrine whose rooms follow one another toward its own +x: blocks [(x0, x1, half width)], the first the sanctum; base B, walls H thick t; the tower over
    the sanctum: tiers of (half, h), dome (R, neck, rise, finial). Everything is made in its own frame and turned by yaw at (X, Z)"""
    P = lambda p: dv.off([X, 0, Z, yaw], p[0], p[1], p[2], p[3])
    here = [[r4(X), 0, r4(Z), r4(yaw)]]
    G = Solid(); top = B + H
    for x0, x1, w in blocks: G.add(x0, x1, -w, w, 0, top + .3)
    G.cut(blocks[0][0] + t, blocks[0][1] - t, -blocks[0][2] + t, blocks[0][2] - t, B, top - .3)
    for i, (x0, x1, w) in enumerate(blocks[1:]):
        last = i == len(blocks) - 2
        G.cut(x0, x1 - t if not (last and open_hall) else x1 + 1, -w + t, w - t, B, top - .3)
        if last and open_hall: G.cut(x0 + 2, x1 + 1, -w - 1, w + 1, B, top - .3)
    for x0, x1, w in blocks: G.cut(x1 - t - .05, x1 + .05, -doors / 2, doors / 2, B, B + min(H - .7, 2.5))
    if side:
        x0, x1, w = blocks[1]
        G.cut(x1 - t - 1.7, x1 - t - .3, -w - .1, w + .1, B, B + 2.4)
    k = 0
    for bi, (x0, x1, w) in enumerate(blocks):
        F = Face(x0, x1, -w, w); r = (x0, x1, -w, w); nm = f"{name} {('sanctum', 'fore hall', 'hall', 'porch')[bi]}"
        m = band(rect_contour(*r), prof(BASE, 0, B, B / 3.6 * .75)).part(at=here); part(nm + " base", m, None, "inscribed")
        part(nm + " cornice", band(rect_contour(*r), prof(ROLL, top - .55, 1.0, .62)).part(at=here))
        last = bi == len(blocks) - 1
        for sd in "snew":
            if sd == "w" and bi or last and open_hall and sd != "w": continue
            half = F.half[sd]; m = max(1, round(2 * half / order)); us = [-half + .22 + (2 * half - .44) * i / m for i in range(m + 1)]
            if sd == "e": us = [u for u in us if abs(u) > (doors / 2 + .3 if last else blocks[bi + 1][2] + .2)]
            sx = blocks[1][1] - t - 1.0
            if side and bi == 1 and sd in "sn": us = [u for u in us if abs((F.c[0] + u * (1 if sd == "s" else -1)) - sx) > .95]
            for u in us: piece("shrine pilaster", pilaster, (H - .4, .34 if not fine else .28, .2 if not fine else .26), P(F.at(sd, u, B)))
            for u0, u1 in zip(us, us[1:]):
                if u1 - u0 > order * 1.4 or u1 - u0 < 1.2: continue
                u = (u0 + u1) / 2; k += 1; nw = min(.8, (u1 - u0) * .45)
                if bi == 0 or k % 2 == 0:
                    p, q = F.at(sd, u - nw / 2, 0, .1), F.at(sd, u + nw / 2, 0, -min(.3, t * .5)); G.cut(p[0], q[0], p[2], q[2], B + .5, B + .5 + H * .5)
                    piece("niche frame", niche, (nw, H * .54), P(F.at(sd, u, B + .5)))
                    if gods: fig("god", k % 5, H * .44, P(F.at(sd, u, B + .5, -.16)))
                else: piece("vase pilaster", vase, (H - .5,), P(F.at(sd, u, B)))
    if fine:                                             # a row of pavilions along the fore hall's eaves too
        x0, x1, w = blocks[1]; F = Face(x0, x1, -w, w)
        for sd in "sn":
            for i in range(7):
                u = -F.half[sd] + 1.1 + (2 * F.half[sd] - 2) * i / 6; piece(*(("small pavilion", kuta, (1.3, 2.2)) if i % 2 else ("oblong pavilion", sala, (1.9, 2.2, .8))), P(F.at(sd, u, top + .28, -.65 if i % 2 else 0)))
    if tiers:
        x0, x1, w = blocks[0]; cx = (x0 + x1) / 2; y = top + .3
        # (the tower's parts are made about the sanctum's own middle, square: a turn by quarters does not matter)
        c = P([cx, 0, 0, 0]); T = Solid()
        y = storeys(name, (c[0], c[2]), y, [(a, a, h) for a, h in tiers], lambda a, b, y0, y1: T.add(c[0] - a, c[0] + a, c[2] - b, c[2] + b, y0, y1), centre=1.4, small=.7, figures=1 if fine else 0)
        part(f"{name} tower walls", T.part()); crown(name, c[0], y, c[2], tiers[-1][0] - .25, dome[1], dome[0], dome[2], dome[3], nandi=dome[0] * .55)
    part(f"{name} walls", G.part(at=here), about)
    x0, x1, w = blocks[-1]
    n = math.ceil((B - G0) / .215)
    if stairs: d = dv.off([0, 0, 0, yaw], 1, 0, 0); p = P([x1 + .55 + n * .28, 0, 0, 0]); stair(f"{name} stair", (p[0], p[2]), (-d[0], -d[2]), max(doors + .5, 1.8), G0, B, banks=.3, landing=.7)
    if side:
        w1 = blocks[1][2]; xs = blocks[1][1] - t - 1.0
        for s in S2:
            d = dv.off([0, 0, 0, yaw], 0, 0, -s); p = P([xs, 0, s * (w1 + .8 + n * .28), 0]); stair(f"{name} side stair {'s' if s > 0 else 'n'}", (p[0], p[2]), (d[0], d[2]), 1.4, G0, B, banks=.3, landing=.95)
    for bi, (x0, x1, w) in enumerate(blocks):            # pillars where a room is wide
        if bi and w - t > 2.4:
            nx, zz = max(1, round((x1 - x0 - 1.6) / 3.4)), ([1.7] if w < 5 else [1.7, w - t - 1.3])
            for i in range(nx + 1):
                for z in zz:
                    for s in S2: piece("shrine pillar", lambda h, w: pillar(h, w, 6), (H - .3, .46), P([x0 + 1.1 + (x1 - x0 - 2.2 - (0 if open_hall else t * .6)) * i / nx, B, s * z, 0]))
        a, b = P([(x0 + (t if bi == 0 else 0)), 0, -w + t, 0]), P([x1 - .1, 0, w - t, 0])
        air(f"{name} air {bi + 1}", min(a[0], b[0]), max(a[0], b[0]), min(a[2], b[2]), max(a[2], b[2]), B, top - .3)
    x0, x1, w = blocks[0]; p = P([x0 + t + .75, B, 0, Q])
    if image == "linga": piece("shrine linga", lambda r: linga(r, 1.1, .55, .55, .3), (.2,), P([(x0 + x1) / 2, B, 0, 0]))
    else: p2 = P([x0 + t + .6, B, 0, Q]); box(f"{name} pedestal", 1.1, .8, .6, [p2], role="dark"); fig("god", image, min(1.9, H * .5), dv.off(p2, 0, .58, 0), "dark")
    box(f"{name} door leaves", .07, doors / 2, min(H - .8, 2.35), [P([blocks[0][1] + .1, B, s * (doors / 2 + doors / 4 + .05), 0]) for s in S2], role="wood")


sx0, sx1, sz0, sz1 = osm(55904676, 13.7)
SZ = (sz0 + sz1) / 2 + .2
shrine("Subrahmanya shrine", sx0 + 5.0, SZ, 0, 1.9, 4.3, 1.0, [(-4.4, 4.4, 4.4), (4.4, 18.6, 3.7), (18.6, sx1 - sx0 - 5.4, 6.6)], [(4.5, 2.2), (3.7, 1.9), (2.9, 1.6)], (2.1, 1.1, 2.7, 1.5),
       "THE SHRINE OF SUBRAHMANYA, the Nayaks' (16th-17th century), the finest carving in the court", order=1.5, image=0, fine=True, side=True)
ax0, ax1, az0, az1 = osm(55904669, 13.0)
shrine("Amman shrine", 42.8, az0 + 3.6, -Q, 1.3, 3.9, .8, [(-3.4, 3.4, 3.4), (3.4, 16.6, 5.6), (16.6, az1 - az0 - 6.5, 8.2)], [(3.4, 1.9), (2.6, 1.6)], (1.7, .9, 2.0, 1.2),
       "THE SHRINE OF THE GODDESS, Brihannayaki, added in the 13th century; it looks south to Nandi", image=3, open_hall=True)
cx0, cx1, cz0, cz1 = osm(55904675, 13.7)
shrine("Chandikesvara shrine", (cx0 + cx1) / 2, cz0 + 3.0, -Q, 2.1, 3.7, .75, [(-3.0, 3.0, 3.0), (3.0, 7.2, 2.7)], [(3.0, 1.9), (2.2, 1.6)], (1.6, .8, 2.1, 1.1),
       "THE SHRINE OF CHANDIKESVARA, steward of the temple's goods, as old as the great tower", image=4, order=1.9)
gx0, gx1, gz0, gz1 = osm(55904672, 13.7)
shrine("Ganesha shrine", gx0 + 3.0, (gz0 + gz1) / 2, 0, 1.1, 3.0, .6, [(-2.6, 2.6, 2.6), (2.6, gx1 - gx0 - 3.0, 4.1)], [(2.5, 1.5), (1.9, 1.2)], (1.3, .7, 1.6, .9), "THE SHRINE OF GANESHA (early 19th century)", image=1, open_hall=True)
ux0, ux1, uz0, uz1 = osm(55904674, 13.7)
shrine("Karuvur Devar shrine", (ux0 + ux1) / 2 - .7, (uz0 + uz1) / 2, 0, .9, 2.7, .55, [(-2.6, 1.4, 2.4), (1.4, 4.2, 3.0)], [(2.0, 1.3)], (1.1, .6, 1.4, .8), "the shrine of Karuvur Devar, Rajaraja's teacher, behind the tower", image=4)
vx, vz = 30.0, 42.5
shrine("Varahi shrine", vx, vz, PI, .9, 2.9, .5, [(-1.9, 1.9, 1.9), (1.9, 3.9, 1.9)], [(1.6, 1.1)], (.9, .5, 1.1, .6), "the small shrine of Varahi", image=3, gods=0)
tx0, tx1, tz0, tz1 = osm(55904679, 12.4)
NM = Solid(); NM.add(tx0, tx1, tz0, tz1, 0, 1.0)
NM.add((tx0 + tx1) / 2 - 1.6, (tx0 + tx1) / 2 + 1.6, tz1, tz1 + .7, 0, .8); NM.add((tx0 + tx1) / 2 - 1.6, (tx0 + tx1) / 2 + 1.6, tz1 + .7, tz1 + 1.4, 0, .5)
NM.add(tx0 + .8, tx1 - .8, tz0 + .8, tz0 + 5.6, 1.0, 5.4); NM.cut(tx0 + 1.4, tx1 - 1.4, tz0 + 1.4, tz0 + 5.0, 1.0, 4.4); NM.cut(tx0 + 4.1, tx1 - 4.1, tz0 + 4.8, tz0 + 6, 1.0, 3.8)
part("Nataraja hall", NM.part(), "THE HALL OF NATARAJA: a pillared porch, the bronze dancer's room at its north end")
mould("Nataraja hall base", (tx0, tx1, tz0, tz1), DADO, .0, .98, .15); box("Nataraja hall roof", tx1 - tx0, tz1 - tz0, .6, [[(tx0 + tx1) / 2, 5.4, (tz0 + tz1) / 2, 0]], flatRoof=True)
part("Nataraja hall eaves", band(rect_contour(tx0, tx1, tz0, tz1), [(e * .6, 5.5 + v * .6) for e, v in EAVE]).part())
for i in range(4):
    for x in (tx0 + .7, tx0 + 3.6, tx1 - 3.6, tx1 - .7):
        z = tz1 - .7 - i * 3.0
        piece("shrine pillar", lambda h, w: pillar(h, w, 6), (4.4, .5), [x, 1.0, z, 0])
fig("dancer", 2, 1.7, [(tx0 + tx1) / 2, 1.9, tz0 + 2.6, 0], "bronze"); part("Nataraja's flames", {"type": "sweep", "closed": True, "step": .3, "path": [[r4((tx0 + tx1) / 2 + .95 * math.sin(t)), r4(2.85 + .95 * math.cos(t)), r4(tz0 + 2.6)] for t in [2 * PI * k / 20 for k in range(20)]], "profile": [[-.05, -.05], [.05, -.05], [.05, .05], [-.05, .05]]}, role="bronze")
box("Nataraja pedestal", 1.6, 1.0, .92, [[(tx0 + tx1) / 2, 1.0, tz0 + 2.6, 0]], role="dark"); air("Nataraja air", tx0 + 1.4, tx1 - 1.4, tz0 + 1.4, tz0 + 5.0, 1.0, 4.4)

# ================================================================ THE GROUND, THE FORT'S EAST FRONT, THE TREES
holes = [(TX - 13.9, -13.9, TX + 13.9, 13.9), (-48, -7.6, -41, 7.6), (HX0 - .5, -11.4, HX1, 11.4), (HX1 - .5, -8.0, 9.6, 8.0), (9, -5.0, 12.8, 5.0), (NX - 13, -12, NX + 13, 12), (tx0 + .2, tz0 + .2, tx1 - .2, tz1 - .2),
         (109.0, -13.9, 121, 13.9), (sx0 + .8, SZ - 4.2, sx0 + 9.4, SZ + 4.2), (sx0 + 9, SZ - 3.5, sx0 + 23.6, SZ + 3.5), (sx0 + 23.6, SZ - 6.4, sx1 - .6, SZ + 6.4), (39.6, az0 + .4, 46.0, az0 + 7), (37.4, az0 + 7, 48.2, az0 + 20.2), (34.8, az0 + 20.2, 50.8, az1 - 3.1),
         (cx0 + .3, cz0 + .2, cx1 - .3, cz0 + 10.0), (gx0 + .6, gz0 + 1.8, gx0 + 5.6, gz1 - 1.8), (gx0 + 5.6, gz0 + .3, gx1 - .2, gz1 - .3), ((ux0 + ux1) / 2 - 3.1, uz0 + 2, (ux0 + ux1) / 2 + 3.3, uz1 - 2), (vx - 3.7, vz - 1.7, vx + 1.7, vz + 1.7)]
ROLE["brick"] = D.slabs("court", split(tiles(-BX + .4, -BZ + .4, BX - .4, BZ - .4, holes), 26), 0, h=G0, about="THE COURT, paved with brick on edge", walked=True)
LAWN = [(-88, 30.5, 26, 50.0), (34, 30.5, 104, 50.0), (-34, -50, 24, -27), (-30, 16, 4, 25)]
lawn = [q for r in LAWN for q in tiles(*r, [(vx - 7, vz - 4, vx + 4, vz + 4), (gx0 - 3, gz0 - 3, gx1 + 5, gz1 + 4)])]
ROLE["lawn"] = D.slabs("lawn", split(lawn, 20), G0, h=.05, walked=True)
walk = [(20.5, -2.6, NX - 14.4, 2.6), (NX + 14.4, -3.4, 109, 3.4), (-88, 26.2, 104, 29.2), (98, -44, 101.5, 26.2), (-88, -36.6, -80, 26.2)]
walk = [(20.5, -2.6, NX - 14.4, 2.6), (NX + 14.4, -3.4, 106.9, 3.4), (-108, 26.4, 104, 29.4), (28.5, 3.0, 31.5, 26.4), (28.5, -20, 31.5, -3.0), (-106, -30, -103, 26.4)]
ROLE["flags"] = D.slabs("stone walk", split(walk, 14), G0, h=.03, walked=True)
GX0, GX1, GZ0, GZ1 = -146, 244, -84, 119.5               # the ground outside: to the south moat's bank (OSM: z 120), past the palms, before the fort's gate
grass = tiles(GX0, GZ0, GX1, GZ1, [(-CX + .2, -CZ + .2, CX - .2, CZ - .2), (CX - 1, -14, 126.3, 14), (CX + .9, -58, kx0 - 2, 58), (kx1 + 1, -3.2, GX1, 3.2)])
ROLE["grass"] = D.slabs("outer ground", split(grass, 60), 0, h=.05, about="THE GROUND outside the wall, inside the fort and before its gate", walked=True)
ROLE["earth"] = D.slabs("earth path", split([(-127, 63, 131, 66), (-127, -66, 131, -63), (-127, -63, -124, 63), (128, 3.2, 131, 63), (128, -63, 131, -3.2), (223, 3.2, 231, 40), (223, -40, 231, -3.2)], 70), .05, h=.03, about="the trodden path round the wall, the earth before the gate", walked=True)
moat = lambda y, a, b: [(GX0, y, 120 + a), (38, y, 120 + a), (GX1, y, 120 + a), (GX1, y, 152 + b), (149, y, 152 + b), (39, y, 146 + b), (GX0, y, 145 + b)]
part("moat", Mesh().rings([moat(0, 0, 0), moat(.03, 0, 0)]).part(kind="water"), "THE MOAT's south arm, its edges OpenStreetMap's, the near one straightened; drawn level with the ground behind a kerb (the real water lies some metres down)", "water")
for nm, a, b in (("moat bank n", 0, -1), ("moat bank s", 25, 26)):
    line_ = [(GX0, 120), (38, 120), (GX1, 120)] if a == 0 else [(GX0, 146), (39, 147), (149, 153), (GX1, 153)]
    part(nm, Mesh().rings([[(x, 0, z - 1), (x, .5, z - .8), (x, .5, z), (x, 0, z)] for x, z in line_]).part(), role="fort")
FXW = 197.4                                             # the fort's wall; its gate stands out before the outer gopura (OSM)
ROLE["flags"] += D.slabs("gate walk", split([(126.6, -3.2, kx0 - 1.3, 3.2), (kx1 + 1.3, -3.2, GX1, 3.2)], 14), 0, h=G0, walked=True)
ROLE["lawn"] += D.slabs("outer lawn", split([q for z0, z1 in ((3.2, 58), (-58, -3.2)) for q in tiles(CX + .9, z0, kx0 - 2, z1, [(CX, -14, 126.3, 14)])], 20), 0, h=.06, walked=True)
T = Solid()
for z0, z1 in ((-70, -21.8), (20.2, 96)): T.add(FXW - 3.0, FXW, z0, z1, 0, 5.6); T.add(FXW - .9, FXW, z0, z1, 0, 6.5)
for z0, z1, x0 in ((-21.8, -18.8, FXW - 3), (17.2, 20.2, FXW - 3)): T.add(x0, 221, z0, z1, 0, 5.6)
for s in S2: T.add(218, 221, s * 4.6, 20.2 if s > 0 else -21.8, 0, 5.6)
T.add(GX0, FXW, 96, 99, 0, 5.6); T.add(GX0, FXW, 98.1, 99, 0, 6.5)
part("fort wall", T.part(), "the fort's wall of the Nayak and Maratha time: its east front, and its south side straightened", "fort")
mer = [[FXW - .45, 6.5, z, 0] for z0, z1 in ((-70, -21.8), (20.2, 96)) for z in [z0 + 1.6 + 3.1 * i for i in range(int((z1 - z0 - 1.5) / 3.1))]] + [[GX0 + 1.6 + 4.2 * i, 6.5, 98.55, Q] for i in range(81)] + [[220.5, 5.6, s * (6.2 + 3.1 * i), 0] for s in S2 for i in range(5)] + [[200 + 3.1 * i, 5.6, z, Q] for i in range(7) for z in (-21.3, 19.7)]
part("fort merlons", Mesh().box(0, 0, .9, 2.3, 0, .9).box(0, 0, .9, 2.3, .9, 1.35, .5, .75).part(at=rnd(mer)), role="fort")
A("fort gate", {"type": "wall", "width": 9.4, "height": 8.6, "thickness": 3.4, "glass": False, "openings": [{"at": 4.7, "width": 4.4, "sill": 0, "springing": 4.6, "head": {"profile": "semicircular"}, "glass": False}], "at": [[221.2, 0, 0, r4(Q)]]}, "the Maratha gate, outermost: an arch under a stuccoed gable"); ROLE["fort plaster"] = ["fort gate"]
M = Mesh(); M.plate([(-4.9, 0), (4.9, 0), (4.7, .7), (3.2, 1.1), (2.4, 2.2), (1.2, 2.6), (0, 3.5), (-1.2, 2.6), (-2.4, 2.2), (-3.2, 1.1), (-4.7, .7)], -1.2, 0, axis="z"); fan(M, 2.0, 2.0, .25, 0, .5, 0)
for u in (-4.2, 4.2): pot(M, u, .7, -.6, 1.2, 8)
part("fort gate gable", M.part(at=[[221.2, 8.6, 0, r4(Q)]]), role="fort plaster")
plant(D, "broadleaf", [(x, G0, z) for x, z in ((-20, 38), (12, 41), (44, 39), (72, 44), (-8, -41), (-60, 40), (96, 41))], "court tree", "the trees along the court's south side"); plant(D, "broadleaf", [(x, 0, z) for x, z in ((140, 26), (162, -30), (150, 40), (172, 44), (138, -46))], "outer tree")
plant(D, "palm", [(-110 + 13.3 * i, 0, 67 + 2.2 * (i * 7 % 5)) for i in range(18)] + [(-128 - 2 * (i % 3), 0, -50 + 14 * i) for i in range(8)], "palm", "coconut palms outside the wall")
A("vestibule doors", {"type": "marker", "role": "door", "at": rnd([[VX, FL, s * (AZ - .3), 0 if s > 0 else PI] for s in S2]), "data": {"w": 2.1, "h": 3.6}})
A("temple doors", {"type": "marker", "role": "door", "at": rnd([[-7.0, FL, 0, Q]]), "data": {"w": 3.2, "h": 4.4}})

emit(about={"corner pavilion": "KUTAS, the square domed pavilions on every storey's corners", "middle pavilion": "SALAS, the barrel-roofed pavilions in every face's middle", "horseshoe pavilion": "PANJARAS, a kudu for a head", "wall pilaster": "the pilasters of the walls",
            "vase pilaster": "the vases with a pilaster rising from them, between the bays", "frieze beast": "the frieze of vyalas", "hall pillar": "the pillars of the halls", "cloister pillar": "the pillars of the cloister, two rows"})
fig.emit({"guardian": "DVARAPALAS, the door guardians, a club under one foot", "god": "Shiva in his forms, and the other gods, in the niches", "dancer": "the karanas", "nandi": "NANDI, 6 m long, of one stone, oiled black, looking to the linga", "roof nandi": "Nandis along the walls and at the crown's corners"})
def foot(p):
    """how low a part begins: what stands lower is built first"""
    y = min(p["verts"][1::3]) if p["type"] == "mesh" else min(q[1] for q in p["path"]) if "path" in p else 0
    return y + min((a[1] for a in p.get("at", []) if not isinstance(a[1], str)), default=0)


HUNG = re.compile(r"god|kudu|window|eave|roof nandi")           # what hangs on the rest comes last
D.build.sort(key=lambda n: (bool(HUNG.search(n)), round(foot(D.parts[n]), 1)))
D.first(ROLE["grass"] + ROLE["earth"] + ROLE["brick"] + ROLE["lawn"] + ROLE["flags"])

print("vimana tip", round(tip, 2), "gopuras", round(ga, 1), round(gb, 1), "lingas", len(LING), "cells", len(CELL), "posts", npost, "karanas", len(kar), len(blank))
SIGN = ["temple walls", "vimana walls", "vimana crown", "corner pavilion 1", "great linga", "Rajarajan gopura walls", "Keralantakan gopura walls", "cloister", "cloister lingas", "nandi 1", "karana panels", "Subrahmanya shrine walls"]
assert all(n in D.parts for n in SIGN), [n for n in SIGN if n not in D.parts]
D.write("assets/architecture/brihadisvara.json", "Brihadisvara Temple, Thanjavur",
        f"THE BRIHADISVARA (Rajarajesvaram) at Thanjavur, built by Rajaraja I Chola and consecrated in 1010, on OpenStreetMap's plan {ATTRIBUTION}: the vimana, {tip:.0f} m, thirteen hollow storeys over a two-storeyed wall, "
        "with the linga, the painted ambulatory and the karanas above it; the vestibule, the halls and the porch; Nandi in his pavilion; the cloister with 36 shrines and 108 lingas; the Rajarajan and Keralantakan gopuras; the shrines of "
        "Subrahmanya, the Goddess, Chandikesvara, Ganesha, Karuvur Devar, Varahi and Nataraja. A place of worship. (tools/archgen/brihadisvara.py)",
        era="1003-1010", region="India, Tamil Nadu", signature=SIGN,
        facts={"vimana": {"parts": ["vimana finial"], "top": 60.0, "src": "SOAS / Pichard's survey: slightly under 60 m (other figures 61-66 m)"}, "court": {"parts": ["cloister"], "length": 240.8, "width": 121.9, "src": "published 240.79 x 121.92 m; OSM 242 x 121"},
               "tower plinth": {"parts": ["tower plinth"], "length": 30.2, "width": 30.2, "src": "published 30.18 m"}, "outer gopura": {"parts": ["Keralantakan gopura pots"], "top": 30.0, "src": "published 30 m"}, "lingas": {"parts": ["cloister lingas"], "count": 108, "src": "36 shrines published; the number of lingas ours"},
               "karanas": {"parts": ["karana panels"], "count": 108, "src": "81 carved, 27 blank"}})
path = os.path.join(ROOT, "assets/architecture/brihadisvara.json")   # (meshes: their numbers on one line)
text = re.sub(r"\[\s+(-?[\d.][^\[\]{}\"]*?)\s+\]", lambda m: "[" + re.sub(r",\s+", ",", m[1]) + "]", open(path).read())
open(path, "w").write(re.sub(r"(\d)\.0(?=[,\]])", r"\1", text))
paint.write()
write_json("assets/finishes/brihadisvara.json", paint.finish(ROLE, dict(parts=list(D.parts), TX=TX, I0=I0, I1=I1, CE=CE, FL=FL, UP=UP, NX=NX, CF=CF, BX=BX, BZ=BZ)))
index_add(("Architecture", "architecture/brihadisvara"), ("Finishes", "finishes/brihadisvara"))
