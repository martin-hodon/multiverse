# PALAIS GARNIER, the Paris Opera (Charles Garnier, 1861-75).
#
# MEASURED on the plates of Garnier's Le nouvel Opera de Paris (ground floor, first loges, long and cross section): the plan, the storeys, the
#   orders, the hall, the stair, the house, the stage.  SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0
#   (code/tools/archgen/osm/palais-garnier.json): the outline, the pavilions, the perron.
# ESTIMATED from photographs: the roofs' slopes, the dress of the rooms.  INVENTED: the partitions of the administration and the dressing rooms, all six
#   public storeys made equal (2.99 m), the furniture, the painted ceilings (colour compositions of our own, no copies).
# SIMPLIFIED: the understage and the cellars are solid; the light courts are rooms; the sculpture is the engine's own figures.
# FRAME: +z the front (it looks 16 degrees off south), +x east; the origin under the great chandelier; y 0 the pavement.
#     python3 code/tools/archgen/garnier.py
import os, re, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, Doc, r4, write_json, index_add, tiles, split, FLAT, ROUND
from geom import area2, wall_line_at, along
from neoclassical import Balusters
from stairs import switchback
from statuary import statue, FACE_PZ, FACE_NZ, FACE_PX, FACE_NX
import sanssouci_carve as carve, garnier_paint as paint

D = Doc()
A = D.add
Q, PI = math.pi / 2, math.pi
SX = (1, -1)
rad, sin, cos = math.radians, math.sin, math.cos
cw = lambda pts: pts if area2(pts) < 0 else pts[::-1]
rnd = lambda P: [[r4(c) for c in p] for p in P]
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": rnd(at), **kw}
prism = lambda pts, y, h, **kw: {"type": "prism", "plan": {"points": rnd(cw(pts))}, "height": r4(h), "at": [[0, r4(y), 0, 0]], **kw}
sweep = lambda paths, prof, y=0, closed=False, **kw: {"type": "sweep", "paths": [[[r4(p[0]), r4(y), r4(p[1])] for p in path] for path in paths], "profile": rnd(prof), "closed": closed, "sharp": True, "step": 99, **kw}
bars = lambda w, h, **kw: {"type": "bars", "w": w, "h": h, **{k: [[([r4(c) for c in p] if isinstance(p, (list, tuple)) else r4(p)) for p in l] for l in v] if k in ("lines", "paths") else v for k, v in kw.items()}}
flip = lambda pts: [(-x, z) for x, z in pts[::-1]]
both = lambda pts: [(s * p[0], *p[1:]) for s in SX for p in pts]
rect = lambda x0, z0, x1, z1: [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
polar = lambda r, t, cx=0, cz=0: (cx + r * sin(rad(t)), cz + r * cos(rad(t)))
ring = lambda r, n, cx=0, cz=0, o=0: [polar(r, 360 * k / n + o, cx, cz) for k in range(n)]
seg = lambda rise: {"profile": "segmental", "rise": rise}
cap = lambda rise, n=10: {**seg(rise), "seg": n}      # (a saucer dome: an even count of facets, so that its crown closes)
names = lambda *heads: [n for n in D.build if any(n == h or n.startswith(h) for h in heads)]
SASH = {"tracery": {"style": "bars", "pane": .62, "bar": .07}}
KEY = {"band": .3, "depth": .12, "keystone": True, "head": False, "sill": False}


def op(c, y, w, h, head=FLAT, glass=False, **kw):
    """an opening: where along its wall (x or z), its sill's height, its width, its height to the springing"""
    return {"_c": c, "_y": y, "width": r4(w), "_h": h, "head": head, "glass": glass, **(SASH if glass and h > 1 else {}), **kw}


oculus = lambda c, y, r, **kw: op(c, y, 2 * r, 0, ROUND, True, foot=ROUND, surround={"head": False, "band": .22, "depth": .12}, **kw)
at_levels = lambda c, w, h, ys, head=FLAT, **kw: [op(c, y, w, h, head, **kw) for y in ys]


REC = []                                               # every wall that is to be dressed: outside (`ext`), or inside (`trim`: (floor, side, from, to, height, style)...)


def wall(name, a, b, t, y0, y1, ops=(), about=None, sym=True, onface=False, ext=False, trim=(), **kw):
    """a wall t thick from y0 to y1 on the middle line a -> b (`onface`: on its outer face), the open air (its dressed face) on the right; its openings in
    tiers where they stand over one another; `sym`: and its mirror image in the other half ("... w"). `ops` may be a function of the side"""
    if onface:
        L = math.dist(a, b); nx, nz = (b[1] - a[1]) / L * t / 2, -(b[0] - a[0]) / L * t / 2
        a, b = (a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz)
    for s in (SX if sym else (1,)):
        p, q = (a, b) if s > 0 else ((-b[0], b[1]), (-a[0], a[1]))
        L, place = wall_line_at(p, q, t, y0)
        lx = abs(b[0] - a[0]) > abs(b[1] - a[1])
        rows, got = [], []
        for o in sorted(ops(s) if callable(ops) else ops, key=lambda o: o["_y"]):
            half = o["width"] / 2
            lo = o["_y"] - (half if "foot" in o else 0)
            hi = o["_y"] + o["_h"] + (half if o["head"] == ROUND else o["head"].get("rise", 0))
            c = o["_c"]
            f = (c - (a[0] if lx else a[1])) / ((b[0] - a[0]) if lx else (b[1] - a[1]))
            u = (f - .5) * L * s
            got.append((u, o))
            if rows and lo < rows[-1][1] - 1e-6: rows[-1][1] = max(rows[-1][1], hi); rows[-1][0] = min(rows[-1][0], lo); rows[-1][2].append((u, o))
            else: rows.append([lo, hi, [(u, o)]])
        if ext or trim:
            u_of = lambda c, A=a, B=b, L=L, s=s, lx=lx: ((c - (A[0] if lx else A[1])) / ((B[0] - A[0]) if lx else (B[1] - A[1])) - .5) * L * s
            REC.append({"p": p, "q": q, "t": t, "L": L, "ops": got, "ext": ext, "trim": trim, "u": u_of})
        cuts = [y0] + [max(r[1] + .02, r2[0] - .02) if r2[0] - .02 > r[1] else r2[0] for r, r2 in zip(rows, rows[1:])] + [y1]
        tiers = [{"h": r4(cuts[k + 1] - cuts[k]), "openings": [{"at": r4(u), "sill": r4(o["_y"] - cuts[k]), "springing": r4(o["_y"] + o["_h"] - cuts[k]), **{i: v for i, v in o.items() if i[0] != "_"}} for u, o in r[2]]}
                 for k, r in enumerate(rows)] or [{"openings": []}]
        if rows: tiers[-1]["h"] = r4(r4(y1 - y0) - sum(q["h"] for q in tiers[:-1]))
        A(name + ("" if s > 0 else " w"), {"type": "wall", "width": r4(L), "height": r4(y1 - y0), "thickness": t, "glass": False, "courses": False, "tiers": tiers, "at": [place], **kw}, about if s > 0 else None)


class Bal(Balusters):
    """balusters that also climb: a run through points (x, y, z), rail and plinth on the slope"""
    def rake(self, pts):
        for a, b in zip(pts, pts[1:]):
            for lst, d in ((self.plinths, self.plinth[1] / 2), (self.rails, self.h - self.rail[1] / 2)): lst.append([r4(c) for c in (a[0], a[1] + d, a[2], b[0], b[1] + d, b[2])])
            n = max(1, round(math.hypot(b[0] - a[0], b[2] - a[2]) / self.every))
            for i in range(n):
                x, y, z = (p + (q - p) * (i + .5) / n for p, q in zip(a, b))
                self.posts.append([r4(c) for c in (x, y + self.plinth[1], z, x, y + self.h - self.rail[1], z)])

    def line(self, pts, y, closed=False):
        for a, b in zip(pts, pts[1:] + (pts[:1] if closed else [])): self.run(a, b, y)


def stair(name, L, R, y0, rise, soffit, about=None):
    """a flight as one mesh between two curves (n + 1 points each, foot to head): treads, risers, open strings, a smooth soffit under it"""
    n = len(L) - 1
    V, F = [], []
    v = lambda p, y: V.extend((r4(p[0]), r4(y), r4(p[1]))) or len(V) // 3 - 1
    if area2([L[0], R[0], R[1], L[1]]) > 0: L, R = R, L
    poly = lambda *i: F.extend(c for k in range(1, len(i) - 1) for c in (i[0], i[k], i[k + 1]))
    lo = [(v(L[i], y0 + rise * i - soffit), v(R[i], y0 + rise * i - soffit)) for i in range(n + 1)]
    a = [(v(L[i], y0 + rise * i), v(R[i], y0 + rise * i)) for i in range(n + 1)]                      # the nosing line's feet
    b = [(v(L[i], y0 + rise * (i + 1)), v(R[i], y0 + rise * (i + 1))) for i in range(n)]
    for i in range(n):
        poly(a[i][0], a[i][1], b[i][1], b[i][0]); poly(b[i][0], b[i][1], a[i + 1][1], a[i + 1][0]); poly(lo[i][0], lo[i + 1][0], lo[i + 1][1], lo[i][1])
        poly(lo[i][0], a[i][0], b[i][0], a[i + 1][0], lo[i + 1][0]); poly(lo[i][1], lo[i + 1][1], a[i + 1][1], b[i][1], a[i][1])
    poly(lo[0][0], lo[0][1], a[0][1], a[0][0]); poly(lo[n][0], a[n][0], a[n][1], lo[n][1])
    A(name, {"type": "mesh", "verts": V, "faces": F, "walked": True}, about)


def order(name, pts, y0, y1, r, sides=16, about=None, kind="corinthian"):
    A(name, {"type": "colonnade", "order": kind, "carved": kind != "corinthian", "count": 1, "spacing": 1, "columnR": r, "height": r4(y1 - y0), "sides": sides, "at": [[r4(x), r4(y0), r4(z), 0] for x, z in pts]}, about)


LEAVES = {}


def leaves(name, pts, top, r, n=6):
    """two rows of acanthus leaves curling out round the bells of an order's capitals (one leaf, instanced); the capital's top at `top`"""
    h = r * 1.15
    d = {"type": "loft", "axis": "y", "sides": 4, "sections": [{"s": 0, "v": 0, "a": r4(r * .3), "b": r4(r * .07)}, {"s": r4(h * .5), "v": r4(r * .05), "a": r4(r * .34), "b": r4(r * .08)}, {"s": r4(h * .88), "v": r4(r * .24), "a": r4(r * .26), "b": r4(r * .09)}, {"s": r4(h), "v": r4(r * .42), "a": r4(r * .12), "b": r4(r * .06)}]}
    A(name, {**d, "kind": "capital", "at": rnd([[x + r * f * sin(t), top - r * dy, z + r * f * cos(t), t] for x, z in pts for f, dy, o in ((.92, 2.25, 0), (.98, 1.5, PI / n)) for t in [2 * PI * k / n + o for k in range(n)]])})


def item(name, path, pts, about=None, **kw):
    A(name, {"type": "item", "item": "items/" + path, "at": rnd(pts), **kw}, about)


# ---------------------------------------------------------------- THE NUMBERS
G, V0, L0 = .3, 1.9, 3.55                              # the subscribers' level, the vestibule, the hall at the stair's foot
ST = (21.5 - L0) / 6
L1, L2, L3, L4, L5, L6 = (L0 + ST * k for k in range(1, 7))   # the landing and the stalls' corridor; the first loges and the foyers; ... the amphitheatre
AL = [.3 + 4.15 * k for k in range(5)]                 # the administration's five floors: the third, 8.6, the stage's
S0, S1 = 7.4, 8.6                                      # the stage, front and back
E0, E1 = 19.7, 22.4                                    # the great entablature
TOP = 28.6                                             # the attic, the inner block's roof
XC, XB = 27.6, 33.5                                    # the inner block, the body
ZF, ZN = 61.5, -14.1                                   # the inner block's front and back
CX, CR, XA = 42.2, 8.1, 46.1                           # the round pavilions, the outer face of the blocks they stand in
BAYS = [0, 7.2, 14.4]
FB = [s * x for x in BAYS for s in SX if x or s > 0]
SZ = [19.2, 25.6, 32.0, 38.4, 44.8, 54.4]              # the side windows

# ---------------------------------------------------------------- THE GROUND
OUT = [(16.8, 66.1), (16.8, 67.7), (28.2, 67.7), (28.2, 58.9), (XB, 58.9), (XB, -49.6), (33.9, -49.6), (33.9, -60.7), (27.6, -60.7), (27.6, -68.7), (20.4, -79.6), (9.3, -79.6), (9.3, -70)]
WHOLE = OUT + flip(OUT)
A_ground = D.slabs("place", split(tiles(-82, -122, 82, 108, [(-33, -60, 33, 58.4), (-27, -69.4, 27, -60), (-27, 58.4, 27, 61.5)]), 28), -.35, h=.2, walked=True, about="the Place de l'Opera and the streets round it: the roadway, a kerb lower than the pavement")
A("perron", prism([(-28.2, 61.4), (-28.2, 68.0), (-17, 68.0), (-17, 74.0), (17, 74.0), (17, 68.0), (28.2, 68.0), (28.2, 61.4)], 0, V0, walked=True), "the perron before the arcade and the porch behind it")
NP = 11
for i in range(1, NP):
    o = .36 * i
    A(f"perron step {i}", prism([(-17 - o, 68.0), (-17 - o, 74 + o), (17 + o, 74 + o), (17 + o, 68.0)], 0, V0 - V0 / NP * i, walked=True), "ten steps on three sides" if i == 1 else None)

# ---------------------------------------------------------------- THE FRONT
ARCH = [op(x, V0, 3.9, 4.1, ROUND, surround=KEY) for x in FB]
wall("front arcade", (-16.8, 66.1), (16.8, 66.1), 1.6, 0, 9.4, ARCH, "the seven arches of the ground floor: five and, a step forward, one in each corner pavilion", sym=False, onface=True)
wall("corner arcade", (16.8, 67.7), (28.2, 67.7), 1.6, 0, 9.4, [op(22.4, V0, 3.9, 4.1, ROUND, surround=KEY)], onface=True)
wall("porch end", (28.2, 67.7), (28.2, 61.4), 1.4, 0, E0, [op(64.0, V0, 2.6, 4.1, ROUND), op(64.0, L2, 2.4, 6.0, ROUND)], onface=True)
LOG = lambda xs: [q for x in xs for q in (op(x, L2, 3.9, 6.4), oculus(x, 18.0, .85))]
for q in (UP := LOG(FB) + LOG([22.4])): q.pop("tracery", None); q["glass"] = False
wall("loggia front", (-16.8, 65.2), (16.8, 65.2), .8, 9.4, E0, [q for q in UP if q["_c"] != 22.4], "the loggia over it: a tall bay between paired giant columns, a round window with a composer's bust over each", sym=False, onface=True)
wall("loggia corners", (16.8, 66.8), (28.2, 66.8), .8, 9.4, E0, [q for q in UP if q["_c"] == 22.4], onface=True)
A("loggia returns", box(.8, 1.62, E0 - 9.4, [[s * 17.2, 9.4, 65.2, 0] for s in SX]))
BIG = both([(x + d, 65.62) for x in (3.6, 10.8) for d in (-.74, .74)]) + both([(x, 67.22) for x in (18.0, 19.5, 25.3, 26.8)])
A("giant pedestals", box(1.24, 1.0, 1.25, [[x, 9.4, z, 0] for x, z in BIG]))
order("giant columns", BIG, 10.65, E0 + .02, .48, 24, "sixteen monoliths of Bavay stone in pairs, their capitals gilt bronze")
leaves("giant leaves", BIG, E0 - .02, .48)
SMALL = [(x + d, 64.8 + (1.6 if abs(x) > 20 else 0)) for x in FB + [22.4, -22.4] for d in (-1.35, 1.35)]
A("small pedestals", box(.72, .72, 1.08, [[x, L2 - .02, z, 0] for x, z in SMALL]))
order("small columns", SMALL, L2 + 1.05, L2 + 6.42, .27, 14, "the small order within the bays, of red and green marble")
leaves("small leaves", SMALL, L2 + 6.4, .27, 6)
loggia_rail = Bal(h=1.02, every=.32, post=.15)
for x in FB: loggia_rail.run((x - 1.0, 64.8), (x + 1.0, 64.8), L2); [loggia_rail.run((x + s * 1.7, 64.8), (x + s * 1.95, 64.8), L2) for s in SX]
for s in SX: loggia_rail.run((s * 22.4 - 1.0, 66.4), (s * 22.4 + 1.0, 66.4), L2)
for s in SX: loggia_rail.run((s * 27.5, 62.8), (s * 27.5, 65.2), L2)
STRING = [(-.3, 0), (.12, 0), (.18, .2), (.34, .3), (.34, .46), (.1, .6), (-.3, .6)]
A("string course", sweep([WHOLE], STRING, 8.9, True, kind="moulding"), "the cornice of the ground storey, right round the building")
MAIN = [(-1.5, 0), (.12, 0), (.12, .62), (.2, .66), (.2, .78), (.06, .82), (.06, 1.62), (.3, 1.72), (.42, 1.98), (.92, 2.06), (.98, 2.42), (1.06, 2.7), (-1.5, 2.7)]
A("great cornice", sweep([WHOLE], MAIN, E0, True, kind="moulding", flatRoof=True), "the great entablature, on one level all round")
A("front frieze", box(33.4, .06, .62, [[0, E0 + .9, 66.17, 0]]), "the frieze's marble inscription band")
# the inscription: every letter's strokes on a grid three wide and five high
GLY = dict(A="0024 2404 1131", C="4404 0400 0040", D="0004 0433 3331 3100", E="4404 0400 0040 0232", I="2024", L="0400 0040", M="0004 0421 2144 4440", N="0004 0440 4044", O="0004 0444 4440 4000", Q="0004 0444 4440 4000 2250", S="4404 0402 0242 4240 4000", T="0444 2420", U="0400 0040 4044")
GLY["A"] = "0024 2440 1131"
TXT = "ACADEMIE NATIONALE DE MUSIQUE"
A("front inscription", bars(.07, .07, caps=True, lines=[[c for u, v in (q[:2], q[2:]) for c in ((i - len(TXT) / 2 + .2) * 1.08 + int(u) * .155, E0 + .98 + int(v) * .115, 66.21)] for i, ch in enumerate(TXT) for q in GLY.get(ch, "").split()]), "ACADEMIE NATIONALE DE MUSIQUE")
dent = [(x, 66.1 + .22, 0) for x in [-16.4 + .82 * k for k in range(41)]]
A("front dentils", box(.3, .3, .24, [[x, E0 + 1.7, z, a] for x, z, a in dent] + [[s * (17.4 + .8 * k), E0 + 1.7, 67.92, 0] for s in SX for k in range(13)]))

ZA = 65.4                                              # the attic's face
wall("attic front", (-28.0, ZA), (28.0, ZA), 1.2, E1 - .02, TOP, [], "the attic, dressed with gilded masks and garlands", sym=False, onface=True)
wall("attic ends", (28.0, ZA), (28.0, ZF - 1), 1.2, E1 - .02, TOP, [], onface=True)
ATT = [(-1.2, 0), (.1, 0), (.18, .3), (.5, .42), (.55, .8), (.3, 1.0), (-1.2, 1.0)]
A("attic cornice", sweep([[(28.0, 59.5), (28.0, ZA), (-28.0, ZA), (-28.0, 59.5)][::-1]], ATT, TOP - .3, kind="moulding"))
A("attic ledges", box(3.4, .9, .3, [[x, E1 + .72, ZA + .3, 0] for x in FB], kind="moulding"))
A("attic panels", box(4.6, .16, 2.9, [[x, E1 + 1.2, ZA + .06, 0] for x in FB]), "carved panels, medallions between them")
A("attic piers", box(1.6, .34, 5.0, [[x, E1 + .6, ZA + .1, 0] for x in (3.6, -3.6, 10.8, -10.8, 17.2, -17.2)]))
def coarse(V, F, g):
    """a mesh with its points drawn together on a grid of g: far-off carving needs no more"""
    at, ix, W = {}, [], []
    for v in V:
        k = tuple(round(c / g) for c in v); at.setdefault(k, len(at)); ix.append(at[k])
        if at[k] == len(W): W.append(list(v) + [1])
        else: W[at[k]] = [a + b for a, b in zip(W[at[k]], list(v) + [1])]
    T = [tuple(ix[i] for i in F[j:j + 3]) for j in range(0, len(F), 3)]
    return np.array([[c / w[3] for c in w[:3]] for w in W]), np.array([i for t in dict.fromkeys(T) if len(set(t)) == 3 for i in t])


PV, PF = coarse(*carve.putti(), .1)
A("attic putti", carve.part(PV * 1.35, PF, at=rnd([[x, E1 + 1.0, ZA + .32, 0] for x in FB])), "carved children bearing the medallions")
g = lambda r, x, y: [(x + r * cos(t), y - abs(sin(t)) * r * .55, .1) for t in [PI * k / 8 for k in range(9)]]
A("attic garlands", {**bars(.2, .2, paths=[g(1.9, 0, 3.9), g(.62, -1.2, 3.4), g(.62, 1.2, 3.4)]), "at": [[r4(x), r4(E1), r4(ZA + .14), 0] for x in FB + [22.4, -22.4]]}, "gilt garlands")


def mask():
    """an antique theatre mask, 1 m high: the open mouth, the hair in curls"""
    b = carve.ball
    L = [((0, -.1, 0), .32, (0, .16, 0), .34, .1), b((0, .02, .36), .07), ((0, .1, .33), .05, (0, .2, .3), .05, .04), b((0, -.36, .1), .16, .1)]
    L += [(((s * .06, .24, .3)), .06, (s * .24, .2, .24), .05, .05) for s in SX] + [b((.4 * cos(t), .24 + .3 * sin(t), .08), .15, .04) for t in [PI * k / 8 for k in range(9)]] + [b((s * .4, -.1 - .16 * k, .04), .12, .04) for s in SX for k in range(3)]
    L += [((.13 * cos(t), -.2 + .09 * sin(t), .3), .035, (.13 * cos(t + .7), -.2 + .09 * sin(t + .7), .3), .035, .02) for t in [PI * k / 4 for k in range(8)]]
    return carve.skin(L, .17)


def bust():
    b = carve.ball
    return carve.skin([((0, .72, .02), .19, (0, .86, .02), .2, .06), ((0, .45, 0), .11, (0, .62, .02), .1, .06), ((-.3, .28, 0), .17, (.3, .28, 0), .17, .14), ((0, .02, 0), .2, (0, .25, .03), .24, .12), b((0, .76, .21), .045), *[b((.17 * cos(t), .92 + .05 * sin(3 * t), .17 * sin(t)), .09, .04) for t in [.8 * k for k in range(8)]]], .12)


MSK, BST = mask(), bust()
A("masks", carve.part(*MSK, at=rnd([[x, TOP + .1, ZA + .55, 0] for x in [-15.9 + 2.65 * k for k in range(13)]] + [[s * x, E1 + 5.0, ZA + .3, 0] for s in SX for x in (3.6, 10.8, 17.2)])), "the gilded masks of comedy and tragedy along the attic's edge")
A("busts", carve.part(*BST, at=rnd([[x, 17.3, 64.85 + (1.6 if abs(x) > 20 else 0), 0] for x in FB + [22.4, -22.4]])), "gilt busts of composers in the round windows: Mozart in the middle, Beethoven, Rossini, Auber, Spontini, Meyerbeer, Halevy")
A("bust stands", box(.6, .5, .2, [[x, 17.13, 64.8 + (1.6 if abs(x) > 20 else 0), 0] for x in FB + [22.4, -22.4]]))
# the corner pavilions' curved pediments, the plinths of the gilded groups
PW, PH = 5.7, 2.9
arcp = [(PW * cos(t), PH * sin(t)) for t in [PI * k / 14 for k in range(15)]]
curve = lambda f, d: [(x * f, y * f + d) for x, y in arcp]
A("corner pediments", {"type": "mesh", **(lambda pts: {"verts": [r4(c) for z in (0, 1.4) for x, y in pts for c in (x, y, z)],
   "faces": [i for k in range(1, len(pts) - 1) for i in (len(pts), len(pts) + k, len(pts) + k + 1, 0, k + 1, k)] + [i for k in range(len(pts)) for a, b in [(k, (k + 1) % len(pts))] for i in (a, b, b + len(pts), a, b + len(pts), a + len(pts))]})(arcp),
   "at": rnd([[s * 22.4, E1 - .02, ZA + .3, 0] for s in SX])}, "the corner pavilions' segmental pediments, carved with Architecture and Industry, Painting and Sculpture")
A("corner archivolts", {**bars(.5, .42, paths=[[(x, y, 1.45) for x, y in curve(.97, 0)]]), "kind": "moulding", "at": rnd([[s * 22.4, E1, ZA + .3, 0] for s in SX])})
A("corner shields", {**bars(.14, .2, paths=[[(1.1 * cos(t), 1.25 + .8 * sin(t), 1.45) for t in [PI * k / 8 for k in range(17)]]]), "at": rnd([[s * 22.4, E1, ZA + .3, 0] for s in SX])})
A("group plinths", box(6.4, 3.6, 2.9, [[s * 22.4, TOP + .68, 63.4, 0] for s in SX]))
A("group plinth caps", box(6.9, 4.1, .35, [[s * 22.4, TOP + 3.5, 63.4, 0] for s in SX], kind="moulding"))
YG = TOP + 3.85
for s, nm in ((-1, "harmony"), (1, "poetry")):
    A(f"{nm}", statue((s * 22.4, YG + .3, 63.4), kind="woman", pose="aloft", style="greek", stone="gold", scale=2.75, seed=3 + s, face=FACE_PZ, wings="raised"), "Gumery's gilded groups: Harmony on the left, Poetry on the right" if s < 0 else None)
    for k, d in enumerate((-1.9, 1.9)): A(f"{nm} genius {k + 1}", statue((s * 22.4 + d, YG, 63.9), kind="woman", pose="seated", style="greek", stone="gold", scale=2.5, seed=11 + k + 2 * s, face=FACE_PZ))
A("genius seats", box(1.3, 1.2, 1.1, [[s * 22.4 + d, YG - .02, 63.6, 0] for s in SX for d in (-1.9, 1.9)]))
# the groups before the arcade: from the left Poetry, Instrumental Music; the Dance, Lyric Drama; four single figures between
GP = {"poetry group": -26.3, "music group": -18.6, "dance": 18.6, "drama group": 26.3}
A("group pedestals", box(2.7, 1.5, 3.0, [[x, 0, 68.42, 0] for x in GP.values()]), "the pedestals of the four groups")
A("group pedestal caps", box(2.95, 1.7, .22, [[x, 3.0, 68.42, 0] for x in GP.values()], kind="moulding"))
YP = 3.2
for k, (nm, x) in enumerate(GP.items()):
    if nm == "dance":
        A(nm, statue((x, YP + .45, 68.3), kind="man", pose="aloft", style="greek", stone="limestone", scale=1.32, seed=5, face=FACE_PZ, wings="raised", hold={"R": "items/tools/drum"}), "La Danse, after Carpeaux: the winged genius with his tambourine, a ring of dancers whirling round him")
        for j, t in enumerate((-62, -20, 24, 66)): A(f"dancer {j + 1}", statue((x + 1.0 * sin(rad(t)), YP, 68.3 + .62 * cos(rad(t))), kind="woman", pose=("striding", "victor", "orator", "striding")[j], style="greek", stone="limestone", scale=1.1, seed=20 + j, face=FACE_PZ + rad((50, -35, 40, -45)[j])))
    else:
        A(nm, statue((x, YP + .25, 68.2), kind="woman", pose=("offering", "aloft", "", "orator")[k], style="greek", stone="limestone", scale=1.4, seed=30 + k, face=FACE_PZ, wings="spread"))
        for d in SX: A(f"{nm} {'ab'[d > 0]}", statue((x + .85 * d, YP, 68.55), kind=("woman", "man")[d > 0], pose=("contrapposto", "hand on hip")[d > 0], style="greek", stone="limestone", scale=1.12, seed=40 + 2 * k + d, face=FACE_PZ + .3 * d))
A("group rocks", box(1.1, .7, .45, [[x, YP - .02, 68.1, 0] for x in GP.values()]))
A("single pedestals", box(1.0, .8, 2.7, [[s * x, V0 - .02, 66.45, 0] for s in SX for x in (3.6, 10.8)]))
for k, x in enumerate((-10.8, -3.6, 3.6, 10.8)): A(f"arcade figure {k + 1}", statue((x, V0 + 2.68, 66.5), kind="woman", pose=("contrapposto", "offering", "hand on hip", "contrapposto")[k], style="greek", stone="limestone", scale=1.2, seed=50 + k, face=FACE_PZ), "Idyll, Cantata, Song and Drama before the piers" if k == 0 else None)
A("arcade medallions", {**bars(.12, .16, closed=True, paths=[[(.6 * cos(rad(24 * j)), .6 * sin(rad(24 * j)), .06) for j in range(15)]]), "at": rnd([[s * x, 8.05, 66.1, 0] for s in SX for x in (3.6, 10.8)])}, "medallions over them")

# ---------------------------------------------------------------- THE BODY: outer walls, one level of cornice all round
GW = lambda c: [op(c, L0 + .9, 2.3, 2.1, ROUND, True, surround=KEY)]
BAND = {"band": .24, "depth": .12, "head": False, "sill": False}
MW = lambda c, d="tri": [op(c, 10.43, 2.1, 4.1, FLAT, True, surround=BAND, _d=d), op(c, 17.35, 1.15, 1.35, FLAT, True, surround=BAND)]
OFF = lambda c, w=1.7: [op(c, y, w, h, FLAT, True, surround={"band": .2, "depth": .08, "head": False}, _d="tri" if y > 9 and y < 11 else None) for y, h in ((1.6, 1.9), (5.7, 1.9), (AL[2] + 1.0, 2.4), (AL[3] + 1.2, 1.7), (AL[4] + 1.0, 1.3))]
WT = .8
wall("corner wall", (27.2, 58.9), (XB, 58.9), WT, 0, E1, GW(30.7) + MW(30.7, "seg"), onface=True, ext=True)
wall("side wall", (XB, 58.9), (XB, -13.3), WT, 0, E1, lambda s: [q for k, z in enumerate(SZ) for q in GW(z) + MW(z, "seg" if k % 2 else "tri")] + [op(0, L2, 1.7, 3.2, ROUND), op(0, G if s > 0 else L0, 1.8, 2.4, ROUND)], "the long sides: arches below, straight windows under pediments, a mezzanine between busts", onface=True, ext=True, trim=((L0, -1, 49.4, 14.8, 4.4, "public"), (L2, -1, 49.4, 14.8, 4.4, "public"), (L0, -1, 14.4, -13, 4.4, "public"), (L2, -1, 14.4, -13, 4.4, "public")))
STZ = [-18.8, -25.2, -31.6, -38.0, -44.4]
wall("stage side wall", (XB, -13.3), (XB, -49.6), WT, 0, E1, [q for z in STZ for q in OFF(z)], onface=True, ext=True, trim=[(y, -1, None, None, 3.1, "office") for y in AL])
wall("court corner a", (XB - .5, -49.6), (33.9, -49.6), .5, 0, E1, onface=True)
wall("court corner b", (33.9, -49.6), (33.9, -60.7), WT, 0, E1, OFF(-53.2) + OFF(-57.4), onface=True, ext="quoins", trim=[(y, -1, None, None, 3.1, "office") for y in AL])
wall("court corner c", (33.9, -60.7), (26.8, -60.7), WT, 0, E1, OFF(30.6), onface=True, ext="quoins", trim=[(y, -1, None, None, 3.1, "office") for y in AL])
wall("administration side", (27.6, -59.9), (27.6, -68.7), WT, 0, E1, OFF(-64.8), onface=True, ext="quoins", trim=[(y, -1, None, None, 3.1, "office") for y in AL])
wall("administration chamfer", (27.6, -68.7), (20.4, -79.6), WT, 0, E1, OFF(-71.6, 1.5) + OFF(-76.6, 1.5), onface=True, ext="quoins", trim=[(y, -1, None, None, 3.1, "office") for y in AL])
wall("administration end", (20.4, -79.6), (9.3, -79.6), WT, 0, E1, OFF(17.3) + OFF(12.4), "the administration's court front", onface=True, ext="quoins", trim=[(y, -1, None, None, 3.1, "office") for y in AL])
wall("administration return", (9.3, -79.6), (9.3, -69.2), WT, 0, E1, OFF(-75.0), onface=True, ext="quoins", trim=[(y, -1, None, None, 3.1, "office") for y in AL])
wall("administration front", (9.3, -70), (-9.3, -70), WT, 0, E1, [q for x in (-5.6, 5.6) for q in OFF(x)] + [op(0, G, 1.8, 2.6, FLAT), *OFF(0)[1:]], sym=False, onface=True, ext="quoins", trim=[(y, -1, None, None, 3.1, "office") for y in AL])
A("inner posts", box(1.2, 1.2, E1, [[s * 26.9, 0, -60.0, 0] for s in SX] + [[s * 10.0, 0, -69.3, 0] for s in SX]))
# pilasters in pairs between the windows
PIL = [(s * (XB + .06), z, s * Q) for s in SX for z in (50.9, 52.0, 56.8, 57.9, -41.8, -40.7, -48.2, -47.1)] + [(s * x, 58.96, 0) for s in SX for x in (28.9, 32.8)]
PIL += [(s * (XA + .06), e * z, s * Q) for s in SX for e in SX for z in (15.7, 14.6, 8.6)] + [(s * x, e * 16.46, 0 if e > 0 else PI) for s in SX for e in SX for x in (45.4, 44.3, 39.9, 34.3)]
A("pilasters", box(.95, .34, 8.4, [[x, 10.3, z, a] for x, z, a in PIL]), "giant fluted pilasters, in pairs")
A("pilaster feet", box(1.15, .5, .85, [[x, 9.46, z, a] for x, z, a in PIL]))
A("pilaster capitals", {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": 0, "a": .47, "b": .18, "n": 6}, {"s": .3, "a": .56, "b": .27, "n": 5}, {"s": .72, "a": .52, "b": .24, "n": 5}, {"s": .9, "a": .68, "b": .38, "n": 6}, {"s": 1.02, "a": .68, "b": .38, "n": 6}], "at": rnd([[x, 18.68, z, a] for x, z, a in PIL])})
roof_rail = Bal(h=1.15, every=.62, post=.2, rail=(.42, .18), plinth=(.42, .24))
EDGE = [(28.3, 58.7), (XB - .1, 58.7), (XB - .1, 16.2), (XA - .2, 16.2), (XA - .2, 6.6)], [(XA - .2, -6.6), (XA - .2, -16.2), (XB - .1, -16.2), (XB - .1, -49.8), (33.7, -49.8), (33.7, -60.5), (27.4, -60.5), (27.4, -68.6), (20.3, -79.4), (9.5, -79.4), (9.5, -69.8), (0, -69.8)]
A("blocking course", {**bars(.5, .45, paths=[[(s * x, E1 + .2, z) for x, z in e] for s in SX for e in EDGE]), "kind": "moulding"}, "the blocking course over the cornice")
for s, nm in ((1, "e"), (-1, "w")):
    A(f"side roof {nm}", prism([(s * x, z) for x, z in [(XC - .2, 58.3), (XB - .5, 58.3), (XB - .5, -51), (XC - .2, -51)]], 21.4, 1.0, flatRoof=True))
    A(f"wing roof {nm}", prism([(s * x, z) for x, z in [(0, -51.2), (33.3, -51.2), (33.3, -60.1), (27.0, -60.1), (27.0, -68.5), (20.0, -79.0), (9.9, -79.0), (9.9, -69.4), (0, -69.4)]], 21.6, .8, flatRoof=True))
A("administration roofs", {"type": "roof", "form": "hip", "width": 14.6, "length": 50, "pitch": 24, "overhang": 0, "at": [[0, E1 - .02, -60.2, r4(Q)]]}, "the administration's low zinc roofs")
A("administration wing roofs", {"type": "roof", "form": "hip", "width": 10.4, "length": 13, "pitch": 30, "overhang": 0, "at": [[s * 16.2, E1 - .02, -72.4, 0] for s in SX]})
A("chimneys", box(1.3, 2.6, 5.2, [[s * x, E1 - .05, z, 0] for s in SX for x, z in ((25.4, -56.5), (24.2, -65.5), (12.0, -76.6), (30.6, -30.0), (30.6, 46.8))]))
A("chimney caps", box(1.6, 2.9, .3, [[s * x, E1 + 5.1, z, 0] for s in SX for x, z in ((25.4, -56.5), (24.2, -65.5), (12.0, -76.6), (30.6, -30.0), (30.6, 46.8))]))

# the inner block, which carries the attic and the roofs over the foyers and the hall
GP3 = [op(z, G, 2.4, 2.3) for z in (0, 3.7, -3.7)]
wall("block front", (-XC, ZF), (XC, ZF), 1.2, 0, TOP, [q for x in FB + [22.4, -22.4] for q in (op(x, V0, 2.3, 3.6, FLAT, surround=KEY), op(x, L2, 2.2, 4.6, ROUND, surround=KEY))], "the wall behind the porch and the loggia: the doors of the vestibule, over them the foyer's", sym=False, onface=True)
CLER = [18.0 + 5.6 * k for k in range(8)]
wall("block side", (XC, ZF), (XC, ZN), 1.1, 0, TOP, GP3 + [op(z, y, 1.4, 2.5) for y in (L0, L2) for z in (19.2, 31.75, 8.6)] + [op(z, L2, 1.4, 2.5) for z in (54.8, -11.0)] + [op(44.8, L0, 1.4, 2.5)] + [op(z, 25.7, 1.6, .9, ROUND, True) for z in CLER + [10, 4]], onface=True, trim=[(y, 1, a, b, 4.4, "public") for y in (L0, L2) for a, b in ((49.4, 14.8), (14.4, -13))] + [(y, -1, 16.6, -12.9, 4.4, "public") for y in (L0, L2)])
PROS = op(0, 5.0, 16.4, 15.0, seg(1.3))
wall("block back", (XC, ZN), (-XC, ZN), 1.1, 0, TOP, [PROS] + [op(s * 19, S0, 1.3, 2.3) for s in SX], sym=False, onface=True)
SKY = (-5.4, 26.2, 5.4, 37.2)
D.slabs("block roof", split(tiles(-XC + .2, ZN + .2, XC - .2, 65.2, [SKY]), 19), TOP - .25, h=.3, flatRoof=True, about="the zinc flats over the block")
A("foyer roofs", {"type": "roof", "form": "hip", "width": 17, "length": 54, "pitch": 17, "overhang": 0, "at": [[0, TOP + .04, 51.6, r4(Q)]]}, "the low metal roof over the Grand Foyer")
A("hall flank roofs", {"type": "roof", "form": "hip", "width": 14, "length": 22.6, "pitch": 15, "overhang": 0, "at": [[s * 17.4, TOP + .04, 31.0, 0] for s in SX]})
wall("skylight", (SKY[2], SKY[3]), (SKY[2], SKY[1]), .5, TOP - .3, 33.4, [op(z, 30.0, 2.2, 2.0, ROUND, True) for z in (28.6, 31.7, 34.8)], "the lantern box that lights the Grand Escalier", onface=True)
for nm, a, b in (("south", (SKY[0], SKY[3]), (SKY[2], SKY[3])), ("north", (SKY[2], SKY[1]), (SKY[0], SKY[1]))): wall(f"skylight {nm}", a, b, .5, TOP - .3, 33.4, [op(x, 30.0, 2.2, 2.0, ROUND, True) for x in (-2.6, 2.6)], sym=False, onface=True)
A("skylight cornice", sweep([[(SKY[0], SKY[3]), (SKY[2], SKY[3]), (SKY[2], SKY[1]), (SKY[0], SKY[1])]], [(-.5, 0), (.05, 0), (.35, .3), (.35, .5), (-.5, .5)], 33.2, True, kind="moulding"))
A("skylight roof", {"type": "roof", "form": "hip", "width": 10.6, "length": 10.8, "pitch": 24, "overhang": 0, "at": [[0, 33.68, 31.7, 0]]})

# ---------------------------------------------------------------- THE DRUM AND THE FLAT COPPER DOME, ITS LANTERN
DR, DY = 17.0, 40.5
nD = 24
A("drum", {"type": "enclosure", "plan": {"points": rnd(ring(DR, nD, o=7.5))}, "thickness": 1.0, "height": r4(DY - 24.9), "courses": False, "at": [[0, 24.9, 0, 0]],
           "openings": [{"at": 0, "width": 2.0, "sill": 7.6, "springing": 11.4, "head": ROUND, "glass": True, "surround": KEY, **SASH}]}, "the drum over the auditorium")
A("drum piers", box(1.0, .5, 9.6, [[*[polar(DR + .1, 15 * k + 7.5)[0]], 29.2, polar(DR + .1, 15 * k + 7.5)[1], rad(15 * k + 7.5)] for k in range(nD)]))
A("drum base", sweep([ring(DR, nD, o=7.5)], [(-.4, 0), (.5, 0), (.5, .7), (.3, 1.0), (-.4, 1.0)], TOP, True, kind="moulding"))
A("drum cornice", sweep([ring(DR, nD, o=7.5)], [(-1.0, 0), (.4, 0), (.4, .5), (.6, .6), (.9, 1.1), (1.1, 1.2), (1.1, 1.6), (-1.0, 1.6)], DY - 1.5, True, kind="moulding"))
A("drum acroteria", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": 0, "a": .42, "b": .2}, {"s": .5, "a": .55, "b": .22}, {"s": 1.0, "a": .3, "b": .14}, {"s": 1.45, "a": .05, "b": .05}], "at": rnd([[*[polar(DR + .6, 15 * k)[0]], DY + .08, polar(DR + .6, 15 * k)[1], rad(15 * k)] for k in range(nD)])}, "antefixes round the dome's foot")
HD, RL = 8.0, 4.4
RS = ((DR + .3) ** 2 + HD ** 2) / (2 * HD)
dome_y = lambda r: DY + math.sqrt(RS * RS - r * r) - (RS - HD)
A("great dome", {"type": "dome", "radius": DR + .3, "sides": 48, "thickness": .4, "oculus": RL - .3, "head": cap(HD, 20), "at": [[0, DY, 0, 0]]}, "the flat dome, sheeted in copper gone green")
A("great dome ribs", {"type": "ribs", "on": "great dome", "count": 24, "width": .5, "depth": .22}, "its ribs, once touched with gold")
YL = dome_y(RL) - .3
A("lantern", {"type": "enclosure", "plan": {"points": rnd(ring(RL, 12, o=15))}, "thickness": .5, "height": r4(52.0 - YL), "courses": False, "at": [[0, r4(YL), 0, 0]], "openings": [{"at": 0, "width": 1.1, "sill": .9, "springing": 2.6, "head": ROUND, "glass": True}]}, "the lantern")
A("lantern cornice", sweep([ring(RL, 12, o=15)], [(-.5, 0), (.1, 0), (.45, .35), (.45, .6), (-.5, .6)], 51.7, True, kind="moulding"))
A("lantern cap", {"type": "dome", "radius": RL + .2, "sides": 24, "thickness": 0, "head": cap(2.2), "at": [[0, 52.28, 0, 0]]})
A("lantern crown", {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": 0, "a": .9, "b": .9}, {"s": .4, "a": .6, "b": .6}, {"s": 1.0, "a": .95, "b": .95}, {"s": 1.5, "a": .5, "b": .5}, {"s": 2.6, "a": .06, "b": .06}], "at": [[0, 54.35, 0, 0]]}, "its gilt finial")

# ---------------------------------------------------------------- THE STAGE HOUSE under its great gable, Apollo over it
XS, ZS1, EV = 28.6, -51.5, 44.5
SW = 1.7
wall("stage house south", (-XS, ZN), (XS, ZN), SW, 0, EV, [PROS] + [op(s * 19, S0, 1.3, 2.3) for s in SX], "the stage house, 57 m wide", sym=False, onface=True)
wall("stage house side", (XS, ZN), (XS, ZS1), SW, 0, EV, [op(z, AL[2], 1.4, 2.4) for z in (-20.0, -46.6)], onface=True, trim=[(y, 1, -14.0, -50.0, 3.1, "office") for y in AL])
wall("stage house north", (XS, ZS1), (-XS, ZS1), SW, 0, EV, [op(0, AL[2], 2.6, 3.4, ROUND)] + [op(s * x, AL[2], 1.4, 2.4) for s in SX for x in (9.5, 23.8)] + [op(x, 35.6, 1.7, 2.5, FLAT, True, surround=BAND) for x in (-2.5, 0, 2.5)] + [op(0, 39.2, 7.6, .4, {"profile": "segmental", "rise": 3.3}, True, surround={"band": .5, "depth": .22, "keystone": True, "head": False, "sill": False})], sym=False, onface=True)
A("stage cornice", sweep([rect(-XS, ZS1, XS, ZN)], [(-1.4, 0), (.1, 0), (.1, .8), (.5, 1.1), (.9, 1.2), (1.0, 1.7), (-1.4, 1.7)], EV - 1.7, True, kind="moulding", flatRoof=True))
A("stage pilasters", box(1.5, .5, EV - 1.7 - 23.0, [[s * x, 23.0, z, 0] for s in SX for x in (20.4,) for z in (ZN + .05,)] + [[s * (XS + .05), 23.0, z, Q] for s in SX for z in (-15.2, -50.4)] + [[s * 27.6, 23.0, z, 0] for s in SX for z in (ZN + .05, ZS1 - .05)]))
A("stage bands", sweep([rect(-XS, ZS1, XS, ZN)], [(-.3, 0), (.12, 0), (.2, .25), (.2, .4), (-.3, .4)], 34.4, True, kind="moulding"))
A("stage bands upper", sweep([rect(-XS, ZS1, XS, ZN)], [(-.3, 0), (.12, 0), (.2, .25), (.2, .4), (-.3, .4)], 39.6, True, kind="moulding"))
LYR = [(XS + .02, 37.2, -17.6 - 3.82 * k, Q) for k in range(9)]
LYR = [(s * x, y, z, s * a) for s in SX for x, y, z, a in LYR] + [(s * (8.4 + 3.75 * k), 37.2, ZS1 - .02, PI) for s in SX for k in range(5)]
disc = lambda r, n=16: {"type": "mesh", "verts": [0, 0, .05] + [r4(c) for k in range(n) for c in (r * cos(2 * PI * k / n), r * sin(2 * PI * k / n), .05)], "faces": [i for k in range(n) for i in (0, k + 1, (k + 1) % n + 1)]}
loop = lambda r, n, z=.1, f=1: [(r * cos(2 * PI * k / n), f * r * sin(2 * PI * k / n), z) for k in range(n)]
A("stage oculi", {**disc(1.0), "at": rnd(LYR)}, "round windows with gilt lyres in them, all round the tower")
A("stage oculus rings", {**bars(.26, .26, closed=True, paths=[loop(1.08, 12)]), "kind": "moulding", "at": rnd(LYR)})
A("stage lyres", {**bars(.09, .08, paths=[[(d * .1, -.62, .12), (d * .5, -.3, .12), (d * .34, .3, .12), (d * .52, .62, .12)] for d in SX] + [[(-.4, .34, .12), (.4, .34, .12)]] + [[(d, -.55, .12), (d, .34, .12)] for d in (-.12, .12)]), "at": rnd(LYR)})
SLIT = [(s * (XS + .02), 31.2, z, s * Q) for s in SX for z in (-23.3, -30.9, -38.5, -46.1)] + [(x, 31.2, ZS1 - .02, PI) for x in (-6.4, -2.5, 0, 2.5, 6.4)]
A("stage slits", box(.6, .1, 2.2, SLIT)); A("stage slit hoods", box(1.0, .3, .22, [[x, y + 2.2, z, a] for x, y, z, a in SLIT], kind="moulding"))
rake = lambda x, d: EV + 11.5 * (1 - abs(x) / XS) - d
GB = [(ZN + .06, 1), (ZS1 - .06, -1)]
sag = lambda p, q, d, n=6: [tuple(u + (v - u) * k / n - (d * 4 * k / n * (1 - k / n) if i == 1 else 0) for i, (u, v) in enumerate(zip(p, q))) for k in range(n + 1)]
XG = [2.2 + 2.6 * k for k in range(10)]
A("gable garlands", bars(.3, .3, paths=[sag((s * a, rake(a, 1.9), z), (s * b, rake(b, 1.9), z), .55) for z, _ in GB for s in SX for a, b in zip(XG, XG[1:]) if z < -20 or b > 9] + [sag((s * (XS + .06), 42.2, -16.4 - 2.75 * k), (s * (XS + .06), 42.2, -19.15 - 2.75 * k), .6) for s in SX for k in range(12)]), "garlands under the raking cornices and down the sides")
A("gable modillions", box(.42, .55, .4, [[s * (1.0 + 1.3 * k), rake(1.0 + 1.3 * k, 1.0), z + .2 * f, 0] for z, f in GB for s in SX for k in range(20)] + [[s * (XS + .3), 42.55, -15.0 - 1.3 * k, s * Q] for s in SX for k in range(28)], kind="moulding"))
PIN = [(s * 27.0, ZS1 + 1.7) for s in SX]
A("stage pinnacles", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": 0, "a": 1.4, "b": 1.4, "n": 8}, {"s": 2.6, "a": 1.4, "b": 1.4, "n": 8}, {"s": 2.62, "a": 1.7, "b": 1.7, "n": 8}, {"s": 3.0, "a": 1.7, "b": 1.7, "n": 8}, {"s": 3.02, "a": .95, "b": .95, "n": 8}, {"s": 8.6, "a": .42, "b": .42, "n": 8}, {"s": 9.4, "a": .04, "b": .04, "n": 8}], "at": rnd([[x, EV - .3, z, 0] for x, z in PIN])}, "stone obelisks at the back corners")
PITCH = math.degrees(math.atan2(11.5, XS))
A("stage roof", {"type": "roof", "form": "gable", "width": 2 * XS, "length": r4(ZN - ZS1), "pitch": r4(PITCH), "overhang": 0, "shell": .6, "rake": {"h": 1.0, "out": .7}, "at": [[0, EV, r4((ZN + ZS1) / 2), 0]]}, "the great gabled roof over the fly tower")
RY = EV + 11.5
A("stage ridge", bars(.5, .5, lines=[(0, RY + .1, ZN, 0, RY + .1, ZS1)]))
A("north acroterion", {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": 0, "a": 1.7, "b": .9, "n": 6}, {"s": 1.4, "a": 1.6, "b": .8, "n": 6}, {"s": 1.6, "a": 1.9, "b": 1.0, "n": 5}, {"s": 2.6, "a": 1.5, "b": .7}, {"s": 3.6, "a": .5, "b": .4}, {"s": 3.9, "a": .1, "b": .1}], "at": [[0, r4(RY - .1), r4(ZS1 + .9), 0]]})
A("apollo plinth", box(5.6, 3.4, 4.0, [[0, RY - 1.2, ZN - 1.4, 0]]), "the plinth on the gable's point")
A("apollo plinth cap", box(6.2, 4.0, .4, [[0, RY + 2.7, ZN - 1.4, 0]], kind="moulding"))
AY = RY + 3.08
A("apollo", statue((0, AY + .5, ZN - 1.5), kind="man", pose="aloft", style="greek", stone="bronze", scale=2.7, seed=8, face=FACE_PZ, hold={"R": "items/tools/lyre"}), "Aime Millet's Apollo, his golden lyre held high, Poetry and Music at his feet")
A("apollo step", box(1.6, 1.4, .52, [[0, AY - .01, ZN - 1.5, 0]]))
for k, s in enumerate(SX): A(f"apollo muse {k + 1}", statue((s * 1.75, AY, ZN - 1.1), kind="woman", pose="kneeling", style="greek", stone="bronze", scale=2.1, seed=14 + k, face=FACE_PZ + .4 * s))
A("pegasus plinths", box(2.6, 3.8, 3.0, [[s * 26.8, EV - .5, ZN - 2.6, 0] for s in SX]))
D.comp("pegasus", "components/equestrian", {"S": 1.35, "kind": "woman", "style": "greek", "stone": "bronze", "pose": "enthroned", "holdR": ""}, [[s * 26.8, EV + 2.48, ZN - 2.6, 0] for s in SX], "Lequesne's Pegasus held by Fame, at either end of the gable")
wing = lambda s, k: [(s * .1, -.1 * k, -.1 * k), (s * (.8 + .1 * k), 1.0 - .2 * k, -.3 - .22 * k), (s * (1.7 + .16 * k), 3.2 - .52 * k, -.9 - .4 * k)]      # (feather k of six, the longest first)
A("pegasus wings", {**bars(.1, .42, caps=True, paths=[wing(s, k) for s in SX for k in range(6)]), "at": rnd([[s * 26.8, EV + 2.48 + 1.75, ZN - 2.5, 0] for s in SX])})

# ---------------------------------------------------------------- THE ROUND PAVILIONS: the subscribers' (east), the Emperor's (west)
P16 = lambda r, s=1: ring(r, 16, s * CX, 0, 11.25)
for s, nm, f0 in ((1, "subscribers' pavilion", G), (-1, "emperor's pavilion", L0)):
    fc = {}
    pts = P16(CR, s)
    for i, a in enumerate(pts):
        b = pts[(i + 1) % 16]
        t = round(math.degrees(math.atan2((a[0] + b[0]) / 2 - s * CX, (a[1] + b[1]) / 2)) / 22.5) % 16
        inner, low = t == (12 if s > 0 else 4), t % 2 == 0
        lo = [] if not low else [{"at": 0, "width": 1.8, "sill": r4(f0), "springing": r4(f0 + 2.4), "head": ROUND}] if inner else [{"at": 0, "width": 2.3, "sill": r4(f0), "springing": 6.4, "head": ROUND, "surround": KEY}]
        arm, seen = t in (0, 8), sin(rad(22.5 * t)) * s > .45
        hi = {"at": 0, "width": 1.7, "sill": .13, "springing": 3.33, "head": ROUND} if inner else {"at": 0, "width": 1.6, "sill": .13 if arm else 1.0, "springing": 5.2, "head": ROUND if arm else FLAT, "glass": not arm, "surround": KEY if arm else BAND, **({} if arm else SASH)}
        if seen: REC.append({"p": a, "q": b, "t": 0, "L": math.dist(a, b), "ops": [(0, op(0, f0, 2.3, 6.4 - f0, ROUND))] if low else [], "ext": "pavilion", "trim": (), "u": None})
        fc[str(i)] = [{"h": 9.4, "openings": lo}, {"h": r4(17.0 - 9.4), "openings": [hi]}, {"openings": []}]
    A(f"{nm} walls", {"type": "enclosure", "plan": {"points": rnd(pts)}, "thickness": .9, "height": 23.4, "glass": False, "openings": [], "faces": fc, "interior": True, "courses": False, "at": [[0, 0, 0, 0]]},
      "the subscribers' pavilion: they drove in under it, out of the rain" if s > 0 else "the Emperor's pavilion: his carriage was to climb a curved ramp to the first floor's very door (he never came; it is the library)")
    A(f"{nm} floor", prism(P16(CR - .4, s), 0, f0, walked=True))
    A(f"{nm} upper floor", prism(P16(CR - .4, s), 9.1, L2 - 9.1, walked=True))
    A(f"{nm} ceiling", prism(P16(CR - .4, s), 18.6, .4, flatRoof=True))
    A(f"{nm} wing floors", box(12.4, 11.9, f0, [[s * 39.7, 0, e * 10.05, 0] for e in SX], walked=True))
    A(f"{nm} wing upper floors", box(12.4, 11.9, .43, [[s * 39.7, 9.1, e * 10.05, 0] for e in SX], walked=True), "the rooms in its wings")
    A(f"{nm} wing ceilings", box(12.4, 11.9, .4, [[s * 39.7, 18.6, e * 10.05, 0] for e in SX], flatRoof=True))
    A(f"{nm} wing roofs", box(12.4, 12.2, 1.0, [[s * 39.7, 21.4, e * 10.1, 0] for e in SX], flatRoof=True))
    A(f"{nm} wing air", {"type": "interior", "plan": {"rect": [12.3, 11.6]}, "height": 18.2, "at": [[s * 39.7, .4, e * 10.1, 0] for e in SX]})
    A(f"{nm} link", box(1.75, 3.4, 23.3, [[s * 34.05, 0, e * 2.6, 0] for e in SX]))
    A(f"{nm} link floors", box(2.5, 1.8, .4, [[s * 33.95, y - .4, 0, 0] for y in (f0, L2)], walked=True))
    A(f"{nm} link heads", box(1.5, 1.84, 5.0 if s > 0 else 1.9, [[s * 34.05, 4.13 if s > 0 else 7.2, 0, 0]]))
    A(f"{nm} link crowns", box(1.5, 1.84, 9.4, [[s * 34.05, 13.9, 0, 0]]))
for e, nm in ((1, "south"), (-1, "north")):            # the square wings the rotundas stand between, as high as the body
    wing = lambda s: [op(CX, G if s > 0 else L0, 4.2, 6.0 - (G if s > 0 else L0), ROUND, surround=KEY)] + MW(CX, "seg")
    a, b = ((XB - .1, 16.4), (XA, 16.4)) if e > 0 else ((XA, -16.4), (XB - .1, -16.4))
    wall(f"wing {nm}", a, b, .9, 0, E1, wing, "the pavilions' square wings" if e > 0 else None, onface=True, ext=True)
    a, b = ((XA, 16.4), (XA, 6.6)) if e > 0 else ((XA, -6.6), (XA, -16.4))
    wall(f"wing {nm} flank", a, b, .9, 0, E1, GW(e * 11.6) + MW(e * 11.6), onface=True, ext=True)
WINGS = [(XB, 16.4), (XA, 16.4), (XA, -16.4), (XB, -16.4)]
A("wing strings", sweep([WINGS, flip(WINGS)], STRING, 8.9, kind="moulding"))
A("wing cornices", sweep([WINGS, flip(WINGS)], MAIN, E0, kind="moulding", flatRoof=True))
PC = [(s * CX + CR * sin(rad(t)) * 1.02, CR * cos(rad(t)) * 1.02) for s in SX for t in [22.5 * k + 11.25 for k in range(16)] if sin(rad(t)) * s > .4]
order("pavilion columns", PC, 10.3, E0 + .02, .4, 16)
A("pavilion pedestals", box(1.0, 1.0, .85, [[x, 9.46, z, math.atan2(x - math.copysign(CX, x), z)] for x, z in PC]))
A("pavilion strings", sweep([P16(CR, s) for s in SX], STRING, 8.9, True, kind="moulding"))
A("pavilion cornices", sweep([P16(CR, s) for s in SX], [(u * .82, v) for u, v in MAIN[:]], E0, True, kind="moulding"))
A("pavilion attics", {"type": "prism", "plan": {"points": rnd([(x, z) for x, z in ring(CR - .7, 16, 0, 0, 11.25)])}, "height": 4.6, "flatRoof": True, "at": [[s * CX, 22.9, 0, 0] for s in SX]})
A("pavilion attic windows", {**bars(.18, .2, closed=True, paths=[[(.75 * cos(rad(24 * j)), .75 * sin(rad(24 * j)), .1) for j in range(15)]]), "at": rnd([[s * CX + (CR - .85) * sin(rad(t)), 25.0, (CR - .85) * cos(rad(t)), rad(t)] for s in SX for t in range(0, 360, 45)])})
A("pavilion attic cornices", sweep([ring(CR - .7, 16, s * CX, 0, 11.25) for s in SX], [(-.4, 0), (.05, 0), (.4, .35), (.4, .6), (-.4, .6)], 27.0, True, kind="moulding"))
A("pavilion domes", {"type": "dome", "radius": 7.2, "sides": 32, "thickness": 0, "head": {"profile": "pointed", "spread": .08}, "at": [[s * CX, 27.55, 0, 0] for s in SX]}, "their copper domes, ribbed")
A("pavilion dome ribs", {"type": "ribs", "on": "pavilion domes", "count": 16, "width": .42, "depth": .2})
A("pavilion crowns", {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": 0, "a": .8, "b": .8}, {"s": .5, "a": .45, "b": .45}, {"s": 1.0, "a": .75, "b": .75}, {"s": 1.3, "a": .3, "b": .3}, {"s": 2.4, "a": .04, "b": .04}], "at": [[s * CX, 34.9, 0, 0] for s in SX]})
# the Emperor's double ramp
NR = 20                                                # (its line: 14 parts of the turn, 6 of the straight)
for e, nm in ((1, "south"), (-1, "north")):
    c = [(-CX - 7.9 * (1 - cos(PI * k / 14)), e * (17.0 + 7.9 * sin(PI * k / 14))) for k in range(15)] + [(-CX - 15.8, e * (17.0 - 2.4 * k)) for k in range(1, 7)]
    nrm = []
    for k in range(NR + 1):
        p, q = c[max(0, k - 1)], c[min(NR, k + 1)]
        l = math.dist(p, q); nrm.append(((q[1] - p[1]) / l, -(q[0] - p[0]) / l))
    side = lambda w: [(x + nx * w, z + nz * w) for (x, z), (nx, nz) in zip(c, nrm)]
    run = [0.0]
    for a, b in zip(c, c[1:]): run.append(run[-1] + math.dist(a, b))
    h = [L0 * (1 - v / run[-1]) for v in run]
    Lf, Rt = side(-3.4), side(3.4)
    V, F = [], []
    for (x0, z0), (x1, z1), y in zip(Lf, Rt, h): V += [r4(v) for v in (x0, y, z0, x1, y, z1, x0, -.25, z0, x1, -.25, z1)]
    sg = 1 if area2([Lf[0], Rt[0], Rt[1], Lf[1]]) < 0 else -1
    quad = lambda a, b, c_, d: F.extend((a, b, c_, a, c_, d) if sg > 0 else (a, c_, b, a, d, c_))
    for k in range(NR):
        i, j = 4 * k, 4 * k + 4
        quad(i, i + 1, j + 1, j); quad(i + 2, j + 2, j + 3, i + 3); quad(i, j, j + 2, i + 2); quad(i + 1, i + 3, j + 3, j + 1)
    quad(0, 2, 3, 1); quad(4 * NR, 4 * NR + 1, 4 * NR + 3, 4 * NR + 2)
    A(f"imperial ramp {nm}", {"type": "mesh", "verts": V, "faces": F, "walked": True}, "the Emperor's double ramp, curving up from either side" if e > 0 else None)
    for w in (-3.2, 3.2): roof_rail.rake([(x, y, z) for (x, z), y in list(zip(side(w), h))[::2]])

# ---------------------------------------------------------------- INSIDE: THE LOWER LEVEL -- the subscribers' rotunda, its passages, the basin under the stair
arcpts = lambda r, a, b, n: [polar(r, a + (b - a) * k / n) for k in range(n + 1)]
lower = [arcpts(10.6, 45, 135, 6) + [(33.6, -7.4), (33.6, 7.4)], flip(arcpts(10.6, 45, 135, 6) + [(33.6, -7.4), (33.6, 7.4)]), arcpts(10.6, -28, 28, 4) + [(5.0, 23), (-5.0, 23)]]
A("rotunda floor", prism(ring(10.7, 24, o=7.5), -.1, G + .1, walked=True), "the subscribers' rotunda, right under the house")
for k, p in enumerate(lower): A(f"passage floor {k + 1}", prism(p, -.1, G + .098, walked=True)); A(f"passage ceiling {k + 1}", prism(p, 3.2, .33, flatRoof=True))
A("basin hall floor", box(17.4, 18.1, G + .1, [[0, -.1, 31.05, 0]], walked=True))
fc = {}
RP = ring(10.9, 24, o=7.5)
for i, a in enumerate(RP):
    b = RP[(i + 1) % 24]; t = round(math.degrees(math.atan2((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) / 15) % 24
    if t in (23, 0, 1, 5, 6, 7, 17, 18, 19): fc[str(i)] = [{"openings": [{"at": 0, "width": 2.0, "sill": G, "springing": 2.75, "head": FLAT}]}]
A("rotunda walls", {"type": "enclosure", "plan": {"points": rnd(RP)}, "thickness": .5, "height": 3.6, "glass": False, "openings": [], "faces": fc, "courses": False, "at": [[0, 0, 0, 0]]})
A("rotunda air", {"type": "interior", "plan": {"radius": 10.7, "sides": 24}, "height": 5.0, "at": [[0, 0, 0, 0]]})
A("rotunda vault", {"type": "dome", "radius": 10.75, "sides": 24, "thickness": .16, "head": cap(1.65), "at": [[0, 3.4, 0, 0]]}, "its shallow vault, Garnier's name hidden in the arabesques")
R8 = ring(7.7, 16, o=11.25)
order("rotunda columns", R8, G, 3.2, .26, 12, "sixteen fluted columns in a ring", "ionic")
A("rotunda ring", sweep([ring(7.7, 32)], [(-.32, 0), (.32, 0), (.32, .55), (-.32, .55)], 3.18, True))
A("passage piers", box(.9, .9, 3.2 - G + .02, [[s * x, G - .01, z, 0] for s in SX for x in (14.6, 18.6, 22.6) for z in (-3.6, 3.6)]))
for nm, a, b in (("passage wall n", (10.0, -7.4), (33.4, -7.4)), ("passage wall s", (33.4, 7.4), (10.0, 7.4)), ("south passage wall", (5.2, 9.0), (5.2, 22.0))): wall(nm, a, b, .5, 0, 3.5, [])
A("passage air", {"type": "interior", "plan": {"rect": [66.6, 14.8]}, "height": 3.4, "at": [[0, 0, 0, 0]]})
A("passage lower air", {"type": "interior", "plan": {"rect": [10.4, 14]}, "height": 3.4, "at": [[0, 0, 16.5, 0]]})

# ---------------------------------------------------------------- THE HALL OF THE GRAND STAIR
HX, HN, HS = 9.1, 22.6, 40.8                           # its walls' and arcades' middle lines: 18.2 m square
D.slabs("vestibule floor", split([(-XC + 1, 49.42, XC - 1, 61.0)], 14), 0, h=V0, walked=True, about="the vestibule's marble floor")
SOLID = [(-26.6, 21.4, -9.6, 47.8), (9.6, 21.4, 26.6, 47.8), (-9.62, 40.4, 9.62, 47.8), (5.4, 16.9, 26.6, 21.4), (-26.6, 16.9, -5.4, 21.4)]
D.slabs("hall floor", split(SOLID, 13), 0, h=L0, walked=True, about="the floor at the stair's foot and the galleries round it")
D.slabs("hall floor bridge", [(-5.4, 16.9, 5.4, 21.4)], L0 - .3, h=.3, walked=True)
LX0, LX1, LZ0, LZ1 = 4.5, 7.7, 31.8, 37.6              # the flights down to the basin
D.slabs("stair foot floor", tiles(-9.62, 34.6, 9.62, 40.42, [(LX0, LZ0, LX1, LZ1), (-LX1, LZ0, -LX0, LZ1)]), L0 - .3, h=.3, walked=True)
NL = 19
for s in SX: A(f"basin stair {'e' if s > 0 else 'w'}", {"type": "flight", "width": LX1 - LX0, "run": .3, "base": G, "top": L0, "steps": NL, "rise": .171, "landing": .1, "soffit": .3, "at": [[r4(s * (LX0 + LX1) / 2 - 1.6), 0, r4(LZ1 - NL * .3 - .1), r4(-Q)]]}, "stairs either side of the great flight down to the Pythia's basin" if s > 0 else None)
wall("hall side", (HX, HN - .75), (HX, HS + .75), 1.0, 0, 9.23, [op(37.9, L0, 2.0, 1.85, ROUND)] + [op(z, L1, 2.6, 1.3, seg(.5)) for z in (25.4, 31.7, 37.9)], "the lower walls of the Grand Escalier's hall")
wall("hall north", (-HX - .5, HN), (HX + .5, HN), 1.5, 0, 9.23, [op(x, G, 2.6, 2.6) for x in (0, 3.3, -3.3)] + [op(0, L1, 1.9, 2.3)], "the wall under the landing: the arches to the rotunda, over them the caryatid door", sym=False)
wall("hall south", (HX + .5, HS), (-HX - .5, HS), 1.5, L0 - .2, 9.23, [op(x, L0, 3.4, 2.8, ROUND) for x in (0, 5.9, -5.9)], "the three arches in from the ticket hall", sym=False)
# THE GRAND STAIR
NG, Z0, Z1 = 18, 35.7, 28.7
hw = lambda t: 2.45 + 1.35 * (1 - t) ** 1.7            # its half width: wide at the foot, drawn in as it climbs
zf = lambda t: Z0 + (Z1 - Z0) * t
fl = lambda d: [(hw(k / NG) + d, zf(k / NG)) for k in range(NG + 1)]
RG = ST / NG
stair("great flight", flip(fl(0))[::-1], fl(0), L0, RG, .5, "the Grand Escalier: the great flight of white Seravezza marble, 18 steps, narrowing as it climbs")
A("great landing", prism([(-2.45, 23.3), (-2.45, 28.72), (2.45, 28.72), (2.45, 23.3)], L1 - .5, .5, walked=True), "the landing before the caryatid door")
A("landing piers", box(.9, 1.1, L1 - .5 - G + .02, [[s * 1.9, G - .01, z, 0] for s in SX for z in (24.0, 27.9)]))
ZA0, ZA1 = 25.1, 28.7
XT = 2.45 + NG * .3
bow = lambda k: .45 * sin(PI * k / NG)                 # the outer strings swing out
for s, nm in ((1, "east"), (-1, "west")):
    stair(f"side flight {nm}", [(s * (2.45 + .3 * k), ZA0 - bow(k)) for k in range(NG + 1)], [(s * (2.45 + .3 * k), ZA1 - .1 * bow(k)) for k in range(NG + 1)], L1, RG, .45, "it parts right and left to the first floor" if s > 0 else None)
grand = Bal(h=1.0, every=.27, post=.13, rail=(.34, .16), plinth=(.34, .12))
iron = Bal(h=1.0, every=.24, post=.05, rail=(.12, .07), plinth=(.1, .06))      # (the upper galleries' and the lobbies': bronze)
for s in SX:
    grand.rake([(s * (hw(k / NG) + .02), L0 + RG * k + .1, zf(k / NG)) for k in range(0, NG + 1, 2)])
    grand.rake([(s * (2.45 + .3 * k), L1 + RG * k + .1, ZA1 - .1) for k in range(0, NG + 1, 3)])
    grand.rake([(s * (2.45 + .3 * k), L1 + RG * k + .1, ZA0 + .1 - bow(k)) for k in range(0, NG + 1, 2)])
    grand.run((s * 2.3, 23.5), (s * 2.3, ZA0 + .05), L1)
    grand.line([(s * 3.9, 34.8), (s * LX0, 34.8)], L0); grand.run((s * LX1, 34.8), (s * 8.55, 34.8), L0)
    grand.line([(s * (LX0 - .12), 34.8), (s * (LX0 - .12), LZ1)], L0); grand.line([(s * (LX1 + .1), 34.8), (s * (LX1 + .1), LZ1)], L0)
A("stair newels", box(.75, .75, 1.35, [[s * 3.95, L0 - .01, 35.95, 0] for s in SX] + [[s * 2.35, L1 - .3, 28.75, 0] for s in SX], kind="moulding"))
A("torchere drums", {"type": "column", "radius": .42, "height": .5, "sides": 16, "at": rnd([[s * 3.95, L0 + 1.33, 35.95, 0] for s in SX])})
for k, s in enumerate(SX): A(f"torchere {k + 1}", statue((s * 3.95, L0 + 1.82, 35.95), kind="woman", pose="aloft", style="greek", stone="bronze", scale=1.15, seed=60 + k, face=FACE_PZ, hold={"R": "items/tools/torch"}), "Carrier-Belleuse's bronze torch-bearers at the stair's foot" if k == 0 else None)
# the first floor's ring round the well, the storeys over it
WELL = {2: (-8.0, 23.5, 8.0, 39.9), 3: (-10.2, 21.5, 10.2, 42.4), 4: (-10.2, 21.5, 10.2, 42.4), 5: (-9.8, 21.5, 9.8, 42.4), 6: (-9.8, 21.5, 9.8, 42.4), 1: (-9.7, 21.5, 9.7, 42.4)}
SXF, SLEN = 19.7, 9 * .31
SHAFT = [(SXF - 1.55, a, SXF + SLEN + 1.62, a + 5.5) for a in (24.6, 33.3)]
SH = SHAFT + [(-c, b, -a, d) for a, b, c, d in SHAFT]
for k, y in ((1, L1), (2, L2), (3, L3), (4, L4), (5, L5), (6, L6)):
    zmax = 47.95 if k == 2 else 41.5
    D.slabs(f"gallery floor {k}", split(tiles(-26.6, 21.4, 26.6, zmax, SH + [WELL[k]]), 14), y - .3, h=.3, walked=True, about="the galleries round the Grand Escalier, storey over storey" if k == 1 else None)
A("public stairs", switchback([9] * 12, ST / 18, .31, 2.6, .3, 1.55, [0, 0, 0, 0], .26) | {"at": rnd([[SXF, L0, a + 1.3, 0] for _, a, _, _ in SHAFT] + [[-SXF, L0, a + 4.2, PI] for _, a, _, _ in SHAFT])}, "the four public stairs, from the hall to the amphitheatre: the steps of coloured marble")
wall("stair shaft back", (24.6, 24.4), (24.6, 39.1), .3, L0, 24.9, at_levels(31.75, 1.4, 2.3, [L0, L1, L2, L3, L4, L5, L6]), trim=[(y, -1, None, None, 2.6, "house") for y in (L0, L1, L2, L3, L4, L5, L6)])
for k, z in enumerate((24.4, 30.3, 33.1, 39.0)): wall(f"stair shaft side {k + 1}", (SXF - .1, z), (24.6, z), .3, L0, 24.9)
STC = [(x, z) for x in (17.2,) for z in (24.6, 27.35, 30.3, 33.1, 36.05, 38.9)]
order("gallery columns", both(STC), L2, L2 + 5.6, .27, 12, "the arcades between galleries and stairs")
A("gallery beams", box(.6, 15.0, .42, [[s * 17.2, L4 - .42 - .3, 31.75, 0] for s in SX]))
# the ring of paired columns, the arcades on them, the painted vault
QX = [6.07, 0, -6.07]
AR = [op(c, 15.9, 3.9, .35, ROUND) for c in QX]
for s, nm in ((1, "e"), (-1, "w")): wall(f"hall arcade {nm}", (s * HX, HN - .65), (s * HX, HS + .65), 1.3, 15.9, 24.9, [{**o, "_c": 31.7 + o["_c"]} for o in AR], "three arches on every side, on thirty pairs of marble columns" if s > 0 else None, sym=False)
for z, nm in ((HN, "n"), (HS, "s")): wall(f"hall arcade {nm}", (-HX - .6, z), (HX + .6, z), 1.3, 15.9, 24.9, AR, sym=False)
HC, HP = [], []
for u in (-3.03, 3.03):
    HP += [(s * HX, 31.7 + u, Q) for s in SX] + [(u, z, 0) for z in (HN, HS)]
    HC += [(s * HX + p * .4, 31.7 + u + q) for s in SX for p in SX for q in (-.52, .52)] + [(u + q, z + p * .4) for z in (HN, HS) for p in SX for q in (-.52, .52)]
for u in (-7.55, 7.55): HC += [(s * HX + p * .4, 31.7 + u) for s in SX for p in SX] + [(u, z + p * .4) for z in (HN, HS) for p in SX]
order("hall columns", HC, L2 + .95, 15.5, .33, 16, "monoliths of warm brown veined marble, white capitals")
leaves("hall leaves", HC, 15.47, .33, 4)
A("hall column plinths", box(1.95, 1.55, .97, [[x, L2 - .01, z, a] for x, z, a in HP] + [[s * HX, L2 - .01, 31.7 + u, Q] for s in SX for u in (-7.4, 7.4)] + [[u, L2 - .01, z, 0] for z in (HN, HS) for u in (-7.4, 7.4)], kind="moulding"))
A("hall imposts", box(1.95, 1.5, .42, [[x, 15.49, z, a] for x, z, a in HP] + [[s * HX, 15.49, 31.7 + u, Q] for s in SX for u in (-7.4, 7.4)] + [[u, 15.49, z, 0] for z in (HN, HS) for u in (-7.4, 7.4)], kind="moulding"))
A("hall corner piers", box(1.3, 1.3, 15.9 - L2 + .01, [[s * HX, L2 - .01, z, 0] for s in SX for z in (HN, HS)]))
for s in SX:
    for a, b in ((HN, 25.0), (ZA1 + .1, HS)): grand.run((s * 8.12, max(a, 23.6)), (s * 8.12, min(b, 39.8)), L2)
    for k, y in ((3, L3), (4, L4)): iron.run((s * 10.35, 21.6), (s * 10.35, 41.2), y)
    grand.run((s * 7.9, 24.0), (s * 7.9, ZA0), L2)
grand.run((-8.0, 23.62), (8.0, 23.62), L2); grand.run((-8.0, 39.78), (8.0, 39.78), L2)
for y in (L3, L4): iron.run((-10.2, 21.35), (10.2, 21.35), y)
A("side balconies", prism([(-8.0, 23.5), (-8.0, 23.4), (8.0, 23.4), (8.0, 23.5)], L2 - .3, .3, walked=True))
IN = lambda e: rect(-HX + e, HN + e, HX - e, HS - e)
A("hall entablature", sweep([IN(.65)], [(0, 0), (-.1, 0), (-.1, .5), (-.18, .6), (-.18, 1.1), (-.5, 1.35), (-.6, 1.7), (0, 1.7)], 19.9, True, kind="moulding", inside=True))
CV, CB, CT = 5.0, 21.6, 28.2
A("hall vault", sweep([IN(.65)], [(-CV * (1 - cos(k * Q / 8)), CB + (CT - CB) * sin(k * Q / 8)) for k in range(9)] + [(-CV, CT + .15), (0, CT + .15)], 0, True, inside=True), "the vault, painted with the triumph of Apollo (our own cloudscape), round the skylight")
A("hall vault ribs", bars(.36, .22, paths=[[(s * (HX - .65 - CV * (1 - cos(q))), CB + (CT - CB) * sin(q) - .06, z0 + e * (CV * (1 - cos(q)))) for q in [Q * k / 8 for k in range(9)]] for s in SX for z0, e in ((HN + .65, 1), (HS - .65, -1))]))
EY = (-HX + .65 + CV, HN + .65 + CV, HX - .65 - CV, HS - .65 - CV)
A("hall eye", sweep([rect(*EY)], [(0, 0), (-.25, 0), (-.25, .5), (0, .5)], CT - .2, True, kind="moulding", inside=True))
A("hall laylight", bars(.08, .1, lines=[(x, CT + .1, EY[1], x, CT + .1, EY[3]) for x in (-2, -1, 0, 1, 2)] + [(EY[0], CT + .1, z, EY[2], CT + .1, z) for z in (EY[1] + 1.4 * k for k in range(1, 6))]))
A("hall lunettes", {**bars(.22, .16, paths=[[(1.75 * cos(t), 1.7 * sin(t), .08) for t in [PI * k / 10 for k in range(11)]]]), "at": rnd([[s * (-HX + .65), 21.75, 31.7 + u, s * Q] for s in SX for u in QX] + [[u, 21.75, HN + .65, 0] for u in QX] + [[u, 21.75, HS - .65, PI] for u in QX])}, "gilt lunettes at its foot")
A("hall air", {"type": "interior", "plan": {"rect": [2 * XC - 1.1, 76]}, "height": 28.0, "at": [[0, 0, 23.9, 0]]})
# the caryatid door
A("caryatid blocks", box(.8, .7, .9, [[s * 1.35, L1 - .01, 23.72, 0] for s in SX]), "the door to the stalls: two caryatids, Comedy and Tragedy, bronze and coloured marble")
for k, s in enumerate(SX): A(f"caryatid {k + 1}", statue((s * 1.35, L1 + .88, 23.72), kind="woman", pose="contrapposto", style="greek", stone="bronze", scale=.85, seed=70 + k, face=FACE_PZ))
A("caryatid lintel", box(3.7, .8, .3, [[0, L2 - .58, 23.72, 0]], kind="moulding"))
# the basin of the Pythia
A("pythia basin", {"type": "sweep", "closed": True, "sharp": True, "step": 99, "profile": [[-.3, 0], [.25, 0], [.3, .55], [-.3, .55]], "paths": [[[r4(3.0 * sin(rad(t)) * (1 + .1 * cos(rad(4 * t)))), G - .02, r4(29.6 + 1.7 * cos(rad(t)) * (1 + .1 * cos(rad(4 * t))))] for t in range(0, 360, 15)][::-1]]}, "the Pythia's basin under the great flight")
A("basin water", prism([(2.8 * sin(rad(t)), 29.6 + 1.5 * cos(rad(t))) for t in range(0, 360, 24)], G - .01, .38, flatRoof=True))
A("pythia rock", {"type": "loft", "axis": "y", "sides": 10, "sections": [{"s": 0, "a": .9, "b": .8}, {"s": .6, "a": .7, "b": .6}, {"s": 1.05, "a": .45, "b": .42}], "at": [[0, G - .02, 29.3, 0]]})
A("pythia", statue((0, G + 1.0, 29.3), kind="woman", pose="seated", style="greek", stone="bronze", scale=1.05, seed=77, face=FACE_PZ), "Marcello's bronze Pythia")

# ---------------------------------------------------------------- THE FOYERS
FN = 48.7                                              # the wall between the foyers
D.slabs("foyer floor", split([(-26.6, 49.42, 26.6, 60.4)], 14), L2 - .32, h=.32, walked=True, about="the Grand Foyer's parquet")
wall("foyer wall", (26.7, FN), (-26.7, FN), 1.6, V0 - .1, TOP - .2, [op(x, V0, 3.0, 4.2, ROUND) for x in (0, 7.2, -7.2)] + [op(x, L2, 2.2, 4.0, ROUND) for x in (0, 13.6, -13.6)] + [op(s * 22.0, L2, 1.3, 2.7) for s in SX], "between the Grand Foyer and the avant-foyer", sym=False)
A("foyer sills", box(2.22, 1.62, .32, [[x, L2 - .32, FN, 0] for x in (0, 13.6, -13.6)], walked=True)); A("foyer sills narrow", box(1.32, 1.62, .32, [[s * 22, L2 - .32, FN, 0] for s in SX], walked=True))
A("vestibule sills", box(3.02, 1.72, V0, [[x, 0, 48.65, 0] for x in (0, 7.2, -7.2)], walked=True))
for k, x in enumerate((0, 7.2, -7.2)): A(f"vestibule steps {k + 1}", {"type": "flight", "width": 3.0, "run": .32, "base": V0, "top": L0, "steps": 10, "rise": .165, "landing": 0, "at": [[r4(x + 1.5), 0, 50.98, r4(Q)]]}, "ten steps up from the vestibule to the ticket hall" if k == 0 else None)
wall("foyer end wall", (23.1, 60.4), (23.1, 49.4), .8, L2, 26.7, [op(54.8, L2, 4.6, 5.4, ROUND)])
FE = (-22.7, 49.5, 22.7, 60.3)
FR = rect(*FE)
YC, YT, COVE = 20.6, 26.4, 3.0
A("foyer ceiling", box(46, 11.4, .3, [[0, YT, 54.9, 0]], flatRoof=True), "the ceiling: after Baudry's scheme of framed canvases, our own colours")
A("foyer cove", sweep([FR], [(-COVE * (1 - cos(k * Q / 8)), YC + (YT - YC) * sin(k * Q / 8)) for k in range(9)] + [(0, YT)], 0, True, inside=True))
A("foyer entablature", sweep([FR], [(0, 0), (-1.0, 0), (-1.0, .45), (-.94, .5), (-.94, 1.0), (-1.1, 1.1), (-1.35, 1.45), (-1.4, 1.75), (0, 1.75)], 18.85, True, kind="moulding", inside=True, flatRoof=True))
FC = [(x + d, z) for z in (50.12, 59.68) for x in (-18.0, -10.8, -3.6, 3.6, 10.8, 18.0) for d in (-.55, .55)]
A("foyer pedestals", box(.92, .92, 1.2, [[x, L2 - .01, z, 0] for x, z in FC], kind="moulding"))
order("foyer columns", FC, L2 + 1.18, 18.87, .34, 20, "twenty-four gilded fluted columns in pairs")
leaves("foyer leaves", FC, 18.83, .34)
A("foyer ceiling frames", bars(.3, .22, closed=True, paths=[[(x + a * w, YT - .05, 54.9 + b * 2.1) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, w in ((0, 5.2), (-12.2, 5.6), (12.2, 5.6))]))
A("foyer mirrors", {"type": "marker", "role": "mirror", "at": rnd([[x, L2 + 3.9, 49.56, 0] for x in (-7.2, 7.2)]), "data": {"w": 2.6, "h": 6.0}}, "tall mirrors between the doors")
A("foyer mirror glass", box(2.7, .06, 6.2, [[x, L2 + .8, 49.52, 0] for x in (-7.2, 7.2)]))
A("foyer mirror frames", {**bars(.2, .14, closed=True, paths=[[(-1.4, 0, .06), (-1.4, 6.3, .06), (0, 7.0, .06), (1.4, 6.3, .06), (1.4, 0, .06)]]), "at": rnd([[x, L2 + .75, 49.5, 0] for x in (-7.2, 7.2)])})
A("foyer hearths", box(2.8, .7, 1.7, [[s * 21.9, L2 - .01, z, s * Q] for s in SX for z in (51.2, 58.5)]), "chimneypieces at either end")
A("end salon ceilings", box(3.4, 11.4, .3, [[s * 25.0, 19.0, 54.9, 0] for s in SX], flatRoof=True))
CHX = [-16.5, -8.25, 0, 8.25, 16.5]
# the avant-foyer: a mosaic vault on a rose and gold base; the salons of the sun and of the moon at its ends
wall("avant-foyer wall", (9.75, 41.9), (26.7, 41.9), .7, L2, 24.9, [op(13.6, L2, 3.0, 3.4, ROUND)])
wall("avant-foyer head", (-9.9, 42.0), (9.9, 42.0), .8, 15.0, 24.9, sym=False)
wall("avant-foyer end", (17.4, 47.95), (17.4, 42.2), .5, L2, 24.9, [op(45.1, L2, 1.3, 2.7)])
A("avant-foyer vault", {"type": "barrel", "width": 5.62, "length": 34.8, "springing": 0, "top": 3.1, "head": ROUND, "at": [[17.4, 15.0, 45.1, r4(Q)]]}, "the avant-foyer's vault, the first mosaic of its kind in France, on a gold ground")
A("avant-foyer bands", bars(.4, .1, paths=[[(x, 15.0 + 2.76 * sin(t), 45.1 + 2.76 * cos(t)) for t in [PI * k / 14 for k in range(15)]] for x in (-16.8, -10.4, -5.2, 5.2, 10.4, 16.8)]))
A("avant-foyer cornice", sweep([[(-17.1, 47.88), (17.1, 47.88)], [(17.1, 42.32), (-17.1, 42.32)]], [(0, 0), (.0, .0), (-.35, .3), (-.35, .5), (0, .5)][1:], 14.6, kind="moulding", inside=True))
for s, nm in ((-1, "salon du soleil"), (1, "salon de la lune")):
    pts, fc = ring(2.75, 16, s * 21.6, 45.1, 11.25), {}
    for i, a in enumerate(pts):
        b = pts[(i + 1) % 16]; t = round(math.degrees(math.atan2((a[0] + b[0]) / 2 - s * 21.6, (a[1] + b[1]) / 2 - 45.1)) / 22.5) % 16
        if t in (0, 12 if s > 0 else 4): fc[str(i)] = [{"openings": [{"at": 0, "width": .98, "sill": 0, "springing": 2.5, "head": FLAT}]}]
    A(f"{nm}", {"type": "enclosure", "plan": {"points": rnd(pts)}, "thickness": .22, "height": 5.0, "glass": False, "openings": [], "faces": fc, "courses": False, "at": [[0, r4(L2 - .01), 0, 0]]}, "the Salon du Soleil: gold and salamanders" if s < 0 else "the Salon de la Lune: silver, bats and owls")
    A(f"{nm} ceiling", {"type": "dome", "radius": 2.72, "sides": 16, "thickness": .1, "head": cap(.9, 6), "at": [[s * 21.6, r4(L2 + 4.95), 45.1, 0]]})
for s in SX:
    for e, (za, zb) in ((1, (45.95, 47.9)), (-1, (42.25, 44.25))):
        z0 = za if e > 0 else zb
        ends = [polar(2.78, t, 21.6, 45.1) for t in ((-72, -13) if e > 0 else (-108, -180))]
        west = [(17.65, z0), (17.65, zb if e > 0 else za), (ends[1][0], zb if e > 0 else za), *[polar(2.78, t, 21.6, 45.1) for t in ((-13, -28, -43, -58, -72) if e > 0 else (-180, -162, -144, -126, -108))]]
        A(f"salon masonry {'e' if s > 0 else 'w'}{'s' if e > 0 else 'n'}a", prism([(s * x, z) for x, z in west], L2 - .01, 8.2, flatRoof=True))
        A(f"salon masonry {'e' if s > 0 else 'w'}{'s' if e > 0 else 'n'}b", prism([(s * x, z) for x, z in ([polar(2.78, t, 21.6, 45.1) for t in ((13, 30, 50, 70, 90) if e > 0 else (90, 110, 130, 150, 180))] + ([(26.45, 45.1), (26.45, zb), (polar(2.78, 13, 21.6)[0], zb)] if e > 0 else [(21.6, za), (26.45, za), (26.45, 45.1)]))], L2 - .01, 8.2, flatRoof=True))
A("foyer block void", box(53, 5.6, .2, [[0, 18.15, 45.1, 0]], flatRoof=True))
GPZ = [16.6, 22.4, 28.8, 35.2, 41.6, 48.4]
A("gallery pilasters", box(.24, .8, 9.6, [[s * x, L2 - .01, z, 0] for s in SX for x in (32.62, 27.7) for z in GPZ]), "pilasters down the long galleries")
A("gallery pilaster caps", box(.4, 1.0, .5, [[s * x, L2 + 9.5, z, 0] for s in SX for x in (32.6, 27.74) for z in GPZ], kind="moulding"))
A("gallery cornices", sweep([rect(s * 30.15 - 2.6, -12.9, s * 30.15 + 2.6, 58.0) for s in SX], [(0, 0), (-.15, 0), (-.2, .35), (-.5, .5), (-.5, .75), (0, .75)], 19.55, True, kind="moulding", inside=True))
# the loggia
D.slabs("loggia floor", split([(-28.0, 61.3, 28.0, 65.6), (17.0, 65.6, 27.6, 67.0), (-27.6, 65.6, -17.0, 67.0)], 15), 9.05, h=L2 - 9.05, walked=True, about="the loggia's mosaic floor over the porch")
A("loggia ceiling", prism([(-28, 60.4), (-28, 67.0), (-17, 67.0), (-17, 65.4), (17, 65.4), (17, 67.0), (28, 67.0), (28, 60.4)], 21.2, 1.0, flatRoof=True))
A("loggia air", {"type": "interior", "plan": {"rect": [56, 4]}, "height": 12, "at": [[0, r4(L2), 62.6, 0]]})
D.slabs("vestibule ceiling", split([(-26.6, 49.4, 26.6, 60.4)], 14), 8.7, h=.4, flatRoof=True)
VP = [(s * x, z) for s in SX for x in (3.6, 10.8, 18.0) for z in (52.6, 57.4)]
A("vestibule piers", box(1.1, 1.1, 8.72 - V0, [[x, V0 - .01, z, 0] for x, z in VP]), "the vestibule, its four seated composers")
for nm, w, y, h in (("bases", 1.3, V0 - .01, .5), ("necks", 1.24, 7.3, .14), ("caps", 1.42, 8.2, .5)): A(f"vestibule pier {nm}", box(w, w, h, [[x, y, z, 0] for x, z in VP], kind="moulding"))
BAY = [s * x for s in SX for x in (3.6, 10.8, 17.4)]
for nm, z, d, xs in (("loggia", ZF + .02, .3, BAY), ("avant-foyer", 47.86, .24, [s * x for s in SX for x in (3.6, 10.4, 16.8)])):
    A(f"{nm} pilasters", box(.7, d, 5.2, [[x, L2 - .01, z, 0] for x in xs]))
    A(f"{nm} pilaster caps", box(.95, d + .16, .55, [[x, L2 + 5.1, z, 0] for x in xs], kind="moulding"))
A("composer pedestals", box(1.5, 1.7, 1.3, [[x, V0 - .01, 50.6, 0] for x in (-14.4, -3.6, 3.6, 14.4)]))
for k, x in enumerate((-14.4, -3.6, 3.6, 14.4)): A(f"composer {k + 1}", statue((x, V0 + 1.9, 50.5), kind="man", pose="seated", style="roman", stone="limestone", scale=1.35, seed=80 + k, face=FACE_PZ), "Rameau, Lully, Gluck, Handel" if k == 0 else None)
A("composer seats", box(1.0, .8, .64, [[x, V0 + 1.27, 50.35, 0] for x in (-14.4, -3.6, 3.6, 14.4)]))

# ---------------------------------------------------------------- THE LONG GALLERIES down both sides; the salons at the pavilions with the imperial stairs
for y, nm in ((L0, "lower"), (L2, "upper")): D.slabs(f"long gallery floor {nm}", split([(27.5, -13.2, 32.8, 58.2), (-32.8, -13.2, -27.5, 58.2)], 13), y - .3, h=.3, walked=True, about="the long galleries down the sides: below them the subscribers' passages, above the Galerie du Glacier" if nm == "lower" else None)
D.slabs("long gallery ceiling", split([(27.5, -13.2, 32.8, 58.2), (-32.8, -13.2, -27.5, 58.2)], 13), 20.6, h=.3, flatRoof=True)
for k, z in enumerate((-13.2, 14.6, 49.6)): wall(f"gallery cross wall {k + 1}", (32.8, z), (27.5, z), .4, 0, 21.5, [] if k == 0 else [op(30.1, y, 2.0, 2.8, ROUND) for y in (L0, L2)], trim=[(y, d, None, None, 4.4, "public") for y in (L0, L2) for d in SX if k or d < 0])
A("gallery air", {"type": "interior", "plan": {"rect": [5.6, 71.6]}, "height": 20.4, "at": [[s * 30.2, .4, 22.6, 0] for s in SX]})
PL = [(21.5, -12.9), (21.5, 6.2), (19.6, 10.5), (17.3, 14.6), (17.3, 16.9)]
side_zone = [(21.4, -13.1), (26.6, -13.1), (26.6, 17.0), (17.2, 17.0), (17.2, 14.6), (19.5, 10.5), (21.4, 6.2)]
IS = (22.9, -9.1, 26.6, 3.5)
for s, nm in ((1, "e"), (-1, "w")):
    A(f"side lobby floor {nm}", prism([(s * x, z) for x, z in side_zone], L0 - .3, .3, walked=True))
    for k, p in enumerate(([(21.4, -13.1), (26.6, -13.1), (26.6, IS[1]), (21.4, IS[1])], [(21.4, IS[1] - .01), (IS[0], IS[1] - .01), (IS[0], IS[3] + .01), (21.4, IS[3] + .01)], [(21.4, IS[3]), (26.6, IS[3]), (26.6, 17.0), (17.2, 17.0), (17.2, 14.6), (19.5, 10.5), (21.4, 6.2)])):
        A(f"side lobby upper floor {nm}{k + 1}", prism([(s * x, z) for x, z in p], L2 - .3, .3, walked=True))
    A(f"side lobby ceiling {nm}", prism([(s * x, z) for x, z in side_zone], 18.0, .3, flatRoof=True))
A("imperial stairs", {"type": "staircase", "rise": r4(ST / 18), "run": .3, "soffit": .3, "flight": 18, "width": 3.4, "landing": {"depth": 1.6, "width": 3.4, "then": [{"from": "ahead", "at": 0, "flight": 18, "width": 3.4, "landing": {"depth": .15, "width": 3.4}}]},
                      "at": rnd([[s * 24.75, L0, 3.4, Q] for s in SX])}, "the stairs of the two pavilions: the Emperor's on the west")
grand.run((IS[0] - .08, -9.0), (IS[0] - .08, 3.4), L2); grand.run((-IS[0] + .08, -9.0), (-IS[0] + .08, 3.4), L2)
for s in SX: grand.run((s * IS[0], 3.6), (s * 26.4, 3.6), L2)

# ---------------------------------------------------------------- THE HOUSE
RB, RW, ZD = 16.3, 10.1, -8.6                          # the boxes' back wall, their fronts, where the straight sides end
U = lambda r, n=22, z=ZD: [(-r, z)] + [polar(r, -90 + 180 * k / n) for k in range(n + 1)] + [(r, z)]
FRONT = {1: 10.3, 2: 9.7, 3: 10.1, 4: 10.2, 5: 10.7, 6: 11.3}
YK = {1: L1, 2: L2, 3: L3, 4: L4, 5: L5, 6: L6}
RS1 = [(21.4, -13.0), (21.4, 6.2), (19.5, 10.5), (17.2, 14.6), (17.2, 16.8), (26.6, 16.8), (26.6, 21.45)]
AV = 9.3                                               # the stage boxes' fronts
for k, y in YK.items():
    f = U(FRONT[k])
    outer = RS1 + flip(RS1)
    inner = [(-AV, -13.0), (-AV, ZD), *f, (AV, ZD), (AV, -13.0)] if FRONT[k] > AV else [(-AV, -13), *f, (AV, -13)]
    if k > 1:
        outer = [(16.6, -13.0), (16.6, -10.7), (21.4, -10.7), *RS1[1:]]; outer += flip(outer)
        for s in SX: iron.run((s * 16.7, -10.8), (s * 21.2, -10.8), y)
    A(f"tier floor {k}", prism(outer + inner if math.dist(outer[-1], inner[0]) < math.dist(outer[-1], inner[-1]) else outer + inner[::-1], y - .33, .33, walked=True),
      {1: "the baignoires, level with the stalls' corridor", 2: "the first loges, the balcony before them", 6: "the amphitheatre under the roof"}.get(k))
for k, (a, b) in enumerate(zip(PL, PL[1:])): wall(f"corridor wall {k + 1}", a, b, .5, L0 - .3, 24.9, [op(4.9, L2, 1.4, 2.4)] if k == 0 else [], trim=[(y, 1, None, None, 2.6, "house") for y in YK.values()] + [(y, -1, None, None, 4.4, "public") for y in (L0, L2)], about= "the corridor round the house" if k == 0 else None)
wall("corridor wall 5", (17.1, 16.9), (26.7, 16.9), .4, L0 - .3, 24.9, [op(24.6, y, 1.4, 2.4) for y in (L0, L2)], trim=[(y, d, None, None, 4.4, "public") for y in (L0, L2) for d in SX])
HB = 2.68
mid = [polar(RB, -90 + 180 * (k + .5) / 22) + (rad(-90 + 180 * (k + .5) / 22),) for k in range(22)] + [(s * RB, ZD / 4 * (j + .5), s * Q) for s in SX for j in range(4)]
bw = 2 * RB * math.tan(PI / 44) + .02
bd = lambda w: {"type": "wall", "width": r4(w), "thickness": .24, "glass": False, "courses": False}
for nm, w, pts in (("box back walls", bw, mid[:22]), ("box back walls straight", -ZD / 4 + .01, mid[22:])):
    A(nm, {**bd(w), "height": HB, "tiers": [{"openings": [{"at": 0, "width": 1.06, "sill": 0, "springing": 2.1, "head": FLAT}]}], "at": rnd([[x + .12 * sin(a), YK[k] - .01, z + .12 * cos(a), a] for k in (1, 2, 3, 4, 5, 6) for x, z, a in pts])}, "the boxes' doors, thirty to a tier" if w == bw else None)
A("house wall top", sweep([U(RB)], [(-.14, 0), (.14, 0), (.14, .8), (-.14, .8)], L6 + HB - .03))
cut = [polar(1, -90 + 180 * k / 22) + (rad(-90 + 180 * k / 22),) for k in range(23)]
PT = [(x * 13.95, z * 13.95, a, k) for x, z, a in cut for k in (1, 2, 3, 4, 5) if not (k == 1 and abs(a) < .01)] + [(s * 13.95, ZD / 4 * j, s * Q, k) for s in SX for j in (1, 2, 3, 4) for k in (1, 2, 3, 4, 5)]
A("box partitions", box(.09, 4.5, HB, [[x, YK[k] - .01, z, a] for x, z, a, k in PT]), "the partitions between them, red")
par = lambda r, n=22: [p for p in U(r, n)]
FP = [(-.1, 0), (.1, 0), (.24, .2), (.3, .5), (.18, .84), (.22, .98), (-.16, .98), (-.1, .85)]
for k in (1, 2, 3, 4, 5, 6):
    r = FRONT[k] + .06
    paths = [U(r)] if k > 1 else [[p for p in U(r) if p[0] > 1.35 and p[1] > ZD - .01], [p for p in U(r) if p[0] < -1.35]]
    A(f"box fronts {k}", sweep(paths, [(-u, v * (.66 if k == 6 else 1)) for u, v in FP], YK[k] - .02, kind="moulding"), "the tiers' swelling fronts, ivory and gold" if k == 1 else None)
    if k > 1: A(f"box velvet {k}", sweep(paths, [(-.24, .96), (.2, .96), (.2, 1.06), (-.24, 1.06)], YK[k] - (.33 if k == 6 else .02)))
A("box masks", carve.part(*MSK, at=rnd([[(FRONT[k] - .2) * sin(a), YK[k] + .45, (FRONT[k] - .2) * cos(a), a + PI] for k in (2, 3) for a in [rad(-81 + 162 * j / 10) for j in range(11)]])), "gilt masks along them")
# the stage boxes either side of the curtain
for y, k in zip((L1, L2, L3, L4, L5), range(1, 6)): wall(f"stage box front {k}", (AV + .1, ZD - .1), (AV + .1, -12.9), .24, y - .02, y + .98, kind="moulding")
wall("stage box back", (RB, ZD + .1), (RB, -13.0), .3, L1, 24.9, at_levels(-9.7, 1.1, 2.1, [L1, L2, L3, L4, L5]))
wall("stage box side", (AV + .2, ZD - .1), (RB, ZD - .1), .3, L1, 24.9, at_levels(15.5, 1.0, 2.1, [L6]))
# eight columns in pairs carry the four arches and the ring
CO = both([(9.75, -7.7), (9.75, -4.9), (9.35, 5.6), (7.3, 8.05)])
A("house column feet", box(1.0, 1.0, L2 + 1.4 - L1, [[x, L1 - .4, z, 0] for x, z in CO], kind="moulding"))
order("house columns", CO, L2 + .98, 19.6, .42, 20, "eight columns, bronze and gold, in four pairs")
leaves("house leaves", CO, 19.55, .42)
A("house imposts", box(1.25, 1.25, 1.1, [[x, 19.58, z, math.atan2(x, z)] for x, z in CO], kind="moulding"))
A("house piers", box(.9, .7, 3.3, [[x * .99, 20.66, z * .99, math.atan2(x, z)] for x, z in CO]))
circ = ring(9.9, 40)
A("house ring", sweep([circ], [(-.35, 0), (1.0, 0), (1.0, 1.2), (-.55, 1.2), (-.7, .95), (-.45, .7), (-.35, .35)], 23.9, True, kind="moulding", flatRoof=True), "the great cornice under the ceiling, its ring of lamps")
A("house lamps", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": -.16, "a": .03, "b": .03}, {"s": -.05, "a": .15, "b": .15}, {"s": .06, "a": .13, "b": .13}, {"s": .14, "a": .03, "b": .03}], "at": rnd([[*[polar(9.75, 6 * k)[0]], 23.79, polar(9.75, 6 * k)[1], 0] for k in range(60)])})
A("house ceiling", {"type": "dome", "radius": 10.0, "sides": 48, "thickness": .1, "head": cap(1.7), "at": [[0, 25.05, 0, 0]]}, "the painted ceiling: a colour composition of our own in the place of Chagall's")
D.slabs("house upper ceiling", split(tiles(-26.6, -13.2, 26.6, 42.4, [(-9.9, -9.9, 9.9, 9.9), (-9.1, 22.6, 9.1, 42.4)]), 15), 24.88, h=.24, flatRoof=True)
A("house corner ceilings", sweep([circ], [(.6, 0), (4.9, 0), (4.9, .2), (.6, .2)], 24.98, True, flatRoof=True))
# the arches between the columns: the four great ones, under the ring
for k, (a, b) in enumerate((((-9.75, -7.7), (9.75, -7.7)), ((7.3, 8.05), (-7.3, 8.05)))): wall(f"house arch {k + 1}", a, b, .55, 21.6, 24.0, [op(0, 21.6, math.dist(a, b) - 1.3, .1, seg(1.7))], sym=False)
wall("house arch 3", (9.6, 5.6), (9.6, -4.9), .55, 21.6, 24.0, [op(.35, 21.6, 9.3, .1, seg(1.7))])
# the great chandelier
CHY = 20.4                                              # (hung high enough to leave the stage free from the amphitheatre)
rg = lambda r, y, n: [(r * cos(2 * PI * k / n), y, r * sin(2 * PI * k / n)) for k in range(n)]
A("great chandelier", bars(.14, .14, closed=True, paths=[rg(2.6, CHY, 24), rg(2.0, CHY + 1.0, 20), rg(1.3, CHY + 1.9, 16), rg(.7, CHY + 2.7, 12), rg(1.5, CHY - .9, 16)]), "the great chandelier: seven tons of bronze and crystal")
A("chandelier arms", bars(.07, .07, lines=[(a[0], a[1], a[2], b[0], b[1], b[2]) for r0, y0, r1, y1 in ((2.6, CHY, 2.0, CHY + 1), (2.0, CHY + 1, 1.3, CHY + 1.9), (1.3, CHY + 1.9, .7, CHY + 2.7), (.7, CHY + 2.7, .05, CHY + 3.7), (2.6, CHY, 1.5, CHY - .9), (1.5, CHY - .9, .05, CHY - 1.7)) for a, b in zip(rg(r0, y0, 8), rg(r1, y1, 8))]))
A("chandelier rod", bars(.09, .09, lines=[(0, CHY - 1.8, 0, 0, 26.72, 0)]))
A("chandelier lights", {"type": "loft", "axis": "y", "sides": 6, "sections": [{"s": 0, "a": .04, "b": .04}, {"s": .14, "a": .11, "b": .11}, {"s": .34, "a": .09, "b": .09}, {"s": .46, "a": .02, "b": .02}], "at": rnd([[x, y + .05, z, 0] for r, y, n in ((2.6, CHY, 32), (2.0, CHY + 1, 24), (1.3, CHY + 1.9, 16), (.7, CHY + 2.7, 10), (1.5, CHY - .9, 16)) for x, y, z in rg(r, y, n)])})
# the stalls: a raked floor, 15 rows; the pit
RAKE = (L1 - 5.6) / 17.6
A("stalls floor", {"type": "prism", "plan": {"points": rnd(cw([(-10.25, -7.2), *[polar(10.25, -90 + 180 * k / 22) for k in range(23)], (10.25, -7.2)]))}, "height": r4(5.6 + 7.2 * RAKE - 5.2), "slope": [0, r4(RAKE)], "at": [[0, 5.2, 0, 0]], "walked": True}, "the stalls, raked to the pit")
A("stalls underwalls", sweep([arcpts(10.4, -122, 122, 24)], [(-.3, 3.5), (.3, 3.5), (.3, 5.4), (-.3, 5.4)]), "the rotunda's ring wall carried up under the stalls")
SEAT = []
for i in range(15):
    zr = 8.6 - .98 * i
    n = int(9.0 / .56)
    for j in range(-n, n + 1):
        x = j * .56; z = zr - x * x / 52
        if abs(x) < .8 or (abs(abs(x) - 5.6) < .5): continue
        if math.hypot(x, max(0, z + .35)) > 9.1 or z < -6.3 or (i in (6,)): continue
        SEAT.append((x, 5.6 + (z + 7.2) * RAKE, z, x / 26))
A("stalls seats", box(.5, .46, .44, [[x, y, z, a] for x, y, z, a in SEAT]), f"{len(SEAT)} seats of red velvet")
A("stalls backs", box(.5, .1, .92, [[x + .25 * sin(a), y, z + .25 * cos(a), a] for x, y, z, a in SEAT]))
A("pit floor", box(18.0, 5.9, .5, [[0, 4.5, -10.1, 0]], walked=True), "the orchestra's pit")
A("pit steps", box(1.3, .4, .3, [[s * 8.2, 4.98, -7.55, 0] for s in SX], walked=True))
A("pit rail", sweep([[(x, -7.35 - .0 * x) for x in (-7.4, 7.4)]], [(-.08, 0), (.08, 0), (.1, 1.1), (-.1, 1.1)], 5.45, kind="moulding"))
A("pit wall", box(17.6, .5, S0 - 4.9, [[0, 4.6, -13.0 + .1, 0]]))
CHB = [(r * sin(a), YK[k], r * cos(a), a + (.0)) for k in (2, 3, 4, 5) for r in ((10.75, 11.5, 12.5) if k == 2 else (11.0, 12.0) if k == 3 else (11.3,)) for a in [rad(-90 + 180 * (j + .5 + d) / 22) for j in range(22) for d in (-.22, .22)]] + [(s * r, YK[k], ZD / 4 * (j + .5) + d, s * Q) for k in (2, 3, 4, 5) for r in ((10.75, 11.5, 12.5) if k == 2 else (11.0, 12.0) if k == 3 else (11.3,)) for s in SX for j in range(4) for d in (-.5, .5)]
A("box chairs", box(.48, .46, .46, CHB), "the boxes' chairs")
A("box chair backs", box(.46, .08, .95, [[x + .22 * sin(a), y, z + .22 * cos(a), a] for x, y, z, a in CHB]))
# three rows, each raised so that a seated eye clears the rail before it down to the stage's edge; steps in four gangways, before and behind
ROWS, AIS = ((11.55, 12.75, .25), (12.75, 13.65, .8), (13.65, 14.75, 1.35)), (-62, -21, 21, 62)
for j, (a, b, h) in enumerate(ROWS): A(f"amphitheatre step {j + 1}", sweep([U((a + b) / 2)], [((a - b) / 2, 0), ((b - a) / 2, 0), ((b - a) / 2, h), ((a - b) / 2, h)], L6 - .02, walked=True), "the amphitheatre's three rows, raked after the line of sight to the stage" if j == 0 else None)
def rows(r, gap):
    """the horseshoe at r, broken at the gangways"""
    g = math.degrees(gap / r)
    cuts_ = [-90, *[v for t in AIS for v in (t - g, t + g)], 90]
    arcs = [[polar(r, a + (b - a) * k / 6) for k in range(7)] for a, b in zip(cuts_[::2], cuts_[1::2])]
    return [[(-r, ZD), *arcs[0]], *arcs[1:-1], [*arcs[-1], (r, ZD)]]
for j, (r, h) in enumerate(((12.45, .25), (13.38, .8), (14.42, 1.35))): A(f"amphitheatre benches {j + 1}", sweep(rows(r, .72), [(-.19, 0), (.19, 0), (.19, .42), (-.19, .42)], L6 + h - .03))
A("amphitheatre back", sweep(rows(14.7, .72), [(-.05, 0), (.05, 0), (.05, .95), (-.05, .95)], L6 + 1.32))
A("amphitheatre gangways", box(1.4, .44, .28, [[*[polar(r, t)[0]], L6 + y, polar(r, t)[1], rad(t)] for t in AIS for r, y in ((12.55, .245), (13.45, .795))], walked=True))
for r, h in ((14.94, .9), (15.36, .45)): A(f"amphitheatre back steps {r}", box(1.4, .44, h, [[polar(r, t)[0], L6 - .01, polar(r, t)[1], rad(t)] for t in AIS], walked=True))
A("amphitheatre rail", bars(.06, .06, paths=[[(x, L6 + 1.0, z) for x, z in U(FRONT[6] + .06)]] ))
A("amphitheatre rail posts", bars(.04, .04, lines=[(x, L6 + .68, z, x, L6 + 1.0, z) for x, z in U(FRONT[6] + .06)]))

# ---------------------------------------------------------------- THE STAGE
zs0, zs1 = -13.1, -41.8
SL = (S1 - S0) / (zs1 - zs0)
A("stage floor", {"type": "prism", "plan": {"points": rnd(cw([(-8.2, -12.75), (8.2, -12.75), (8.2, -15.7), (26.95, -15.7), (26.95, zs1), (-26.95, zs1), (-26.95, -15.7), (-8.2, -15.7)]))}, "height": r4(S0 - zs0 * SL), "slope": [0, r4(SL)], "at": [[0, 0, 0, 0]], "walked": True}, "the stage, raked five in a hundred to the back; the six storeys of machinery under it are left solid")
A("stage door sills", box(1.3, 3.2, .3, [[s * 19, S0 - .3, -14.4, 0] for s in SX], walked=True))
A("stage door steps", {"type": "flight", "width": 1.6, "run": .3, "steps": 6, "base": r4(L1), "top": S0, "rise": .15, "landing": 0, "at": rnd([[s * 19 + .8, 0, -11.05, Q] for s in SX])}, "the pass door from the corridor to the stage")
A("stage side steps", box(.6, 1.4, .5, [[s * 26.6, 7.68, -20.0, 0] for s in SX], walked=True), "a step up to the dressing rooms' door")
A("back stage floor", box(53.6, 8.12, S1, [[0, 0, -45.76, 0]], walked=True))
A("back stage sills", box(1.42, 1.72, .3, [[s * x, S1 - .3, -50.65, 0] for s in SX for x in (9.5, 23.8)], walked=True)); A("dance sill", box(2.62, 1.72, .3, [[0, S1 - .3, -50.65, 0]], walked=True))
wall("stage back wall", (26.95, -42.2), (-26.95, -42.2), .8, S1 - .1, EV - .5, [op(0, S1, 7.6, 9.0, seg(1.2))] + [op(s * 19, S1, 1.8, 2.8) for s in SX], "the back wall: the opening to the corridor and the Foyer de la Danse", sym=False)
A("back stage ceiling", box(53.8, 8.4, .4, [[0, 20.6, -46.4, 0]], flatRoof=True))
A("proscenium frame", {**bars(.7, .5, paths=[[(-8.25, S0 - .05, 0), (-8.25, 20.0, 0), *[(-8.25 + 16.5 * k / 12, 20.0 + 1.3 * (1 - ((k - 6) / 6) ** 2), 0) for k in range(1, 12)], (8.25, 20.0, 0), (8.25, S0 - .05, 0)]]), "at": [[0, 0, -12.95, 0]]}, "the gilt frame of the stage")
A("proscenium cartouche", carve.part(*MSK, at=[[0, 21.6, -12.75, 0]]))
fold = lambda x: .16 * sin(x * 5.2)
def cloth(name, x0, x1, y0, y1, z, about=None, n=40, lift=None):
    V, F = [], []
    for zz in (0, -.06):
        for k in range(n + 1):
            x = x0 + (x1 - x0) * k / n
            for y in (y0 + (lift(x) if lift else 0), y1): V += [r4(x), r4(y), r4(z + fold(x) + zz)]
    m = 2 * (n + 1)
    for k in range(n):
        a, b, c, d = 2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1
        F += [a, b, c, a, c, d, a + m, c + m, b + m, a + m, d + m, c + m, a, a + m, b + m, a, b + m, b, d, c, c + m, d, c + m, d + m]
    for k, sg in ((0, 1), (2 * n, -1)): F += [k, k + 1, k + 1 + m, k, k + 1 + m, k + m] if sg > 0 else [k, k + 1 + m, k + 1, k, k + m, k + 1 + m]
    A(name, {"type": "mesh", "verts": V, "faces": F}, about)
cloth("curtain valance", -8.3, 8.3, 17.4, 21.4, -15.95, "the red and gold curtain, its valance down, its halves drawn", lift=lambda x: -1.1 * abs(sin(x * PI / 5.5)) + .4)
for s in SX: cloth(f"curtain {'e' if s > 0 else 'w'}", *sorted((s * 8.4, s * 5.2)), S0 + .12, 20.5, -16.35, n=14)
A("fly gallery", box(3.0, 24.6, .3, [[s * 25.4, y, -28.8, 0] for s in SX for y in (20.0, 27.0, 34.0)], flatRoof=True, cantilever=True), "the flymen's galleries and the gridiron in the tower")
A("gridiron", bars(.2, .3, lines=[(x, 40.0, -15.8, x, 40.0, -41.8) for x in range(-26, 27, 4)] + [(-26.95, 40.3, z, 26.95, 40.3, z) for z in range(-40, -16, 6)]))
A("battens", bars(.12, .12, lines=[(-10.5, 24, z, 10.5, 24, z) for z in (-20, -25, -30, -35)] + [(x, 24, z, x, 40.1, z) for x in (-10, 0, 10) for z in (-20, -25, -30, -35)]))
for k, z in enumerate((-20, -25, -30)): A(f"wing flats {k + 1}", box(3.4, .12, 12.0, [[s * (11.6 - .8 * k), S0 + (z - zs0) * SL, z, 0] for s in SX]), "a set of painted wings, a cloth behind" if k == 0 else None)
A("backcloth", box(21, .06, 14.2, [[0, S0 + (-35 - zs0) * SL - .02, -35, 0]]))

# ---------------------------------------------------------------- THE FOYER DE LA DANSE, THE ADMINISTRATION AND THE DRESSING ROOMS
half_ = [(0, -51.4), (28.5, -51.4), (28.5, -13.5), (33.0, -13.5), (33.0, -50.2), (33.4, -50.2), (33.4, -60.2), (27.1, -60.2), (27.1, -68.5), (20.1, -79.1), (9.8, -79.1), (9.8, -69.5), (0, -69.5)]
cutf = [(6.2, -51.4), *half_[1:], (0, -63.3), (6.2, -63.3)]
for k, y in enumerate(AL):
    for s, nm in ((1, "e"), (-1, "w")):
        p = [(s * x, z) for x, z in (cutf if k == 3 else half_)]
        d = prism(p, -.1 if k == 0 else y - .3, y + .1 if k == 0 else .3, walked=True)
        if k: d["plan"]["well"] = {"at": [s * 19.15, -58.56], "rect": [3.3, 6.5]}; d["railing"] = False
        A(f"office floor {k} {nm}", d, "the administration round the north court and the dressing rooms beside the stage: five floors" if k == 0 and s > 0 else None)
A("office stairs", switchback([12] * 8, 4.15 / 24, .29, 1.5, .2, 1.45, [0, 0, 0, 0], .26) | {"at": rnd([[s * 19.15 + .85, AL[0], -60.3, -Q] for s in SX])}, "its two stairs")
lv = lambda c, w=1.2, h=2.2, ks=range(5): at_levels(c, w, h, [AL[k] for k in ks])
YO = 21.6
wall("office corridor south", (27.0, -63.2), (0.0, -63.2), .3, 0, YO, lv(11.6) + lv(19.15, 1.6) + lv(24.4) + lv(2.6, 1.2, 2.2, (0, 1, 4)), trim=[(y, 1, None, None, 3.1, "office") for y in AL] + [(y, -1, 26.8, 6.5, 3.1, "office") for y in AL])
wall("office corridor north", (27.0, -66.4), (0.0, -66.4), .3, 0, YO, lv(4.6) + lv(14.0) + lv(22.4), trim=[(y, d, None, None, 3.1, "office") for y in AL for d in SX])
for nm, x, z0, z1, ops in (("dance wall", 6.2, -51.5, -63.2, lv(-54.0, 1.2, 2.2, (0, 1, 4))), ("stair wall a", 17.2, -51.5, -63.2, lv(-53.4)), ("stair wall b", 21.1, -51.5, -63.2, lv(-53.4)), ("office corner wall", 27.3, -51.5, -60.2, lv(-55.6)), ("wing wall", 9.9, -66.4, -69.6, [])):
    wall(nm, (x, z0), (x, z1), .3, 0, YO, ops, trim=[(y, d, None, None, 3.1, "office") for y in AL for d in SX if not (nm == "dance wall" and d < 0) and nm[:5] != "stair"])
wall("wing cross wall", (9.5, -73.2), (24.4, -73.2), .3, 0, YO, lv(16.0), trim=[(y, d, None, None, 3.1, "office") for y in AL for d in SX])
for k, z in enumerate((-22.0, -35.0, -48.2)): wall(f"dressing wall {k + 1}", (28.5, z), (33.0, z), .25, 0, YO, lv(30.7), trim=[(y, d, None, None, 3.1, "office") for y in AL for d in SX])
A("office air", {"type": "interior", "plan": {"points": rnd(cw([(28.6, -13.6), (33.1, -13.6), (33.1, -50.0), (33.5, -50.0), (33.5, -60.3), (27.2, -60.3), (27.2, -68.6), (20.2, -79.2), (9.7, -79.2), (9.7, -69.6)] + [(-x, z) for x, z in [(28.6, -13.6), (33.1, -13.6), (33.1, -50.0), (33.5, -50.0), (33.5, -60.3), (27.2, -60.3), (27.2, -68.6), (20.2, -79.2), (9.7, -79.2), (9.7, -69.6)]][::-1] + [(-28.6, -51.6), (28.6, -51.6)]))}, "height": 21.3, "at": [[0, .1, 0, 0]]})
A("stage air", {"type": "interior", "plan": {"rect": [55.6, 35.8]}, "height": 44, "at": [[0, .1, -32.8, 0]]})
D1 = (-6.05, -63.05, 6.05, -51.45)
A("dance ceiling", box(12.1, 11.7, .2, [[0, 16.4, -57.3, 0]], flatRoof=True), "the Foyer de la Danse behind the stage, on its axis")
A("dance cove", sweep([rect(*D1)], [(-1.4 * (1 - cos(k * Q / 5)), 14.6 + 1.8 * sin(k * Q / 5)) for k in range(6)] + [(0, 16.4)], 0, True, inside=True))
A("dance cornice", sweep([rect(*D1)], [(0, 0), (-.2, 0), (-.25, .4), (-.55, .6), (-.55, .85), (0, .85)], 13.85, True, kind="moulding", inside=True))
DC = both([(5.35, z) for z in (-52.4, -53.5, -56.8, -57.9, -61.2, -62.3)])
A("dance columns", {"type": "column", "radius": .26, "height": r4(13.9 - S1), "sides": 16, "taper": .9, "twist": {"lobes": 4, "depth": .12, "turns": 3, "rows": 7}, "at": rnd([[x, S1 - .01, z, 0] for x, z in DC])}, "gilt twisted columns")
A("dance mirror", {"type": "marker", "role": "mirror", "at": rnd([[0, S1 + 2.7, -62.98, 0]]), "data": {"w": 8.4, "h": 5.0}}, "the great mirror across its end")
A("dance mirror glass", box(8.6, .06, 5.2, [[0, S1 + .1, -63.02, 0]]), "the glass itself; the room as it would show in it is painted on, for where mirrors are not drawn")
A("dance mirror frame", {**bars(.34, .2, paths=[[(-4.4, 0, 0), (-4.4, 5.2, 0), *[(-4.4 + 8.8 * k / 10, 5.2 + .5 * (1 - ((k - 5) / 5) ** 2), 0) for k in range(1, 10)], (4.4, 5.2, 0), (4.4, 0, 0)]]), "at": [[0, r4(S1 + .02), -62.95, 0]]})
A("dance barre", bars(.06, .06, lines=[(s * 4.9, S1 + 1.05, -52.2, s * 4.9, S1 + 1.05, -62.6) for s in SX] + [(s * 4.9, S1, z, s * 4.9, S1 + 1.05, z) for s in SX for z in (-52.2, -55.7, -59.2, -62.6)]))
A("admin step", box(3.0, 1.0, .15, [[0, 0, -70.5, 0]], walked=True))

# ---------------------------------------------------------------- FURNISHING
item("foyer chandeliers", "furniture/chandelier", [(x, 18.6, 54.9, 0) for x in CHX], "the foyer's chandeliers", solid=False)
CHL = [(s * 14.2, y + 2.35, z) for s in SX for y in (L2,) for z in (27.4, 36.1)] + [(x, 15.2, 45.1) for x in (-13.6, -7.8, 0, 7.8, 13.6)] + [(s * 30.1, 16.6, z) for s in SX for z in (4, 22, 32, 42, 54)] + [(s * CX, 15.6, 0) for s in SX] + [(0, 13.6, -57.3)]
item("chandeliers", "furniture/chandelier", [(x, y, z, 0) for x, y, z in CHL], solid=False)
TOPC = lambda x, y, z: L3 - .3 if abs(x) == 14.2 else 17.76 if z == 45.1 else 20.6 if abs(abs(x) - 30.1) < .1 else 18.6 if abs(x) == CX else 16.4
A("chandelier chains", bars(.04, .04, lines=[(x, 18.7, 54.9, x, YT, 54.9) for x in CHX] + [(x, y + .1, z, x, TOPC(x, y, z), z) for x, y, z in CHL]))
item("foyer sofas", "furniture/sofa", [(x, L2, 50.0, 0) for x in (-14.4 - 2.6, 14.4 + 2.6)] + [(x, L2, 59.8, PI) for x in (-5.4, 5.4)])
item("gallery sofas", "furniture/sofa", [(s * 28.0, L2, z, s * Q) for s in SX for z in (25.6, 38.4, 46)] + [(s * 28.0, L0, z, s * Q) for s in SX for z in (25.6, 38.4)])
item("gallery consoles", "furniture/console-table", [(s * 32.3, L2, z, -s * Q) for s in SX for z in (22.4, 35.2)])
item("library cases", "furniture/bookcase", [(-CX - 6.75 * sin(rad(t)), L2, 6.75 * cos(rad(t)), math.atan2(sin(rad(t)), -cos(rad(t)))) for t in (22.5, 67.5, 112.5, 157.5)], "the Emperor's pavilion: the Opera's library and museum")
item("library tables", "furniture/bureau", [(-CX - 1.6, L2, 0, Q)])
item("library chairs", "furniture/fauteuil", [(-CX - 2.9, L2, .0, Q), (-CX + 1.6, L2, 2.4, -Q), (-CX + 1.6, L2, -2.4, -Q)])
item("restaurant tables", "furniture/tripod-table", [(CX + 4.2 * sin(rad(t)), L2, 4.2 * cos(rad(t)), 0) for t in range(0, 360, 60)], "the subscribers' pavilion upstairs: the Glacier")
item("restaurant chairs", "furniture/fauteuil", [(CX + r * sin(rad(t)), L2, r * cos(rad(t)), rad(t) + (PI if r > 4 else 0)) for t in range(0, 360, 60) for r in (3.2, 5.2)])
item("office desks", "furniture/bureau", [(s * x, AL[k], z, 0) for s in SX for k in (0, 1, 2, 3, 4) for x, z in ((11.8, -56.5), (14.5, -76.5), (24.4, -57.0))])
item("office chairs", "furniture/fauteuil", [(s * x, AL[k], z - 1.2, 0) for s in SX for k in (0, 1, 2, 3, 4) for x, z in ((11.8, -56.5), (14.5, -76.5), (24.4, -57.0))])
def furnish(name, path, pts, **kw): item(name, "furniture/" + path, [(s * x, AL[k], z, a if s > 0 else -a) for s in SX for k, x, z, a in pts], **kw)
furnish("office cases", "bookcase", [(2, 26.85, -53.2, -Q), (2, 26.85, -58.6, -Q), (2, 21.6, -56.4, Q), (0, 6.7, -57.0, Q), (0, 6.7, -58.6, Q), (3, 26.85, -58.6, -Q), (2, 24.3, -72.0, -Q)], about="the director's office, the secretaries', the library of scores")
furnish("office clocks", "longcase-clock", [(2, 22.6, -62.8, 0), (0, 13.4, -62.8, 0)]); furnish("office sofas", "sofa", [(2, 24.4, -52.1, 0)]); furnish("office rugs", "rug", [(2, 24.4, -55.2, 0)], params={"style": "woven", "l": 3.2, "w": 2.2})
furnish("rehearsal piano", "upright-piano", [(1, 6.75, -56.5, Q)]); furnish("rehearsal chairs", "plain-chair", [(1, 9.4 + 1.1 * i, -54.2 - 1.3 * j, -Q) for i in range(3) for j in range(3)])
DR = (-34.4, -22.6)
furnish("dressing stools", "stool", [(k, 29.75, z, 0) for k in (1, 2, 3) for z in (-18.0, -28.4, -41.4)])
furnish("dressing wardrobes", "armoire", [(2, 32.55, -28.7, -Q)], params={"w": 1.6}); furnish("dressing screens", "folding-screen", [(2, 32.2, -23.6, -Q)]); furnish("dress forms", "dress-form", [(2, 32.3, -30.8, -1.2), (2, 32.2, -31.9, -.9), (3, 32.2, -28.0, 0)]); furnish("dressing divans", "divan", [(2, 32.3, -26.2, -Q)])
item("dressing tables", "furniture/console-table", [(s * 28.95, AL[k], z, s * Q) for s in SX for k in (1, 2, 3) for z in (-18.0, -28.4, -41.4)])
item("dance benches", "furniture/bench", [(s * 3.6, S1, -52.4, 0) for s in SX])
item("vestibule benches", "furniture/bench", [(s * 21.5, V0, 59.3, PI) for s in SX])
A("ticket desks", box(2.6, .9, 1.15, [[s * 12.6, L0, 46.9, 0] for s in SX]), "the ticket desks")
A("music stands", box(.5, .06, .4, [[4.4 * u, 5.95, -9.0 - 1.4 * (j % 3), 0] for j in range(12) for u in [(-1 + 2 * j / 11) * 1.6]]))
A("music stand posts", box(.05, .05, .97, [[4.4 * u, 4.99, -9.0 - 1.4 * (j % 3), 0] for j in range(12) for u in [(-1 + 2 * j / 11) * 1.6]]))

# ---------------------------------------------------------------- THE ORDER OF THE OUTER FRONTS, laid on every wall that asked for it
ln = lambda F, u0, u1, y, out: [(*spot(F, u0, out)[:1], y, spot(F, u0, out)[1]), (*spot(F, u1, out)[:1], y, spot(F, u1, out)[1])]


def spot(F, u, out, side=1):
    """the point u along a recorded wall (from its middle), `out` before its outer (side -1: inner) face, and that face's yaw"""
    (ax, az), (bx, bz), L = F["p"], F["q"], F["L"]
    dx, dz = (bx - ax) / L, (bz - az) / L
    w = side * (F["t"] / 2 + out)
    return (ax + bx) / 2 + dx * u - dz * w, (az + bz) / 2 + dz * u + dx * w, math.atan2(-dz * side, dx * side)


top_of = lambda o: o["_y"] + o["_h"] + (o["width"] / 2 if o["head"] == ROUND else 0)
RUST, PLINTH, SILLS, HOODS, STRIPS, DENT, ANTE, QUO, KEYS, PEDS, CART = [], [], [], [], [], [], [], {1.15: [], .8: []}, [], {}, []
sill_rail = Bal(h=.9, every=.26, post=.11, rail=(.24, .12), plinth=(.24, .1))
for F in (f for f in REC if f["ext"]):
    H, pav = F["L"] / 2, F["ext"] == "pavilion"
    solid = lambda y, h, grow: [(-H, H)] if not (B := sorted((u - g, u + g) for u, o in F["ops"] if o["_y"] < y + h and top_of(o) + .3 > y
                                                              for g in [o["width"] / 2 + grow if y < o["_y"] + o["_h"] or o["head"] != ROUND else math.sqrt(max(0, (o["width"] / 2 + grow) ** 2 - (y - o["_y"] - o["_h"]) ** 2))])) else \
        [(a, b) for a, b in zip([-H] + [q for _, q in B], [q for q, _ in B] + [H]) if b - a > .1]
    for k in range(13): RUST += [ln(F, a, b, 1.1 + .6 * k, .0) for a, b in solid(.84 + .6 * k, .52, .36)]
    PLINTH += [ln(F, a, b, .4, .04) for a, b in solid(0, .8, .1)]
    n = max(3, round(2 * H / 1.0))
    for k in range(n):
        x, z, a = spot(F, -H + (k + .5) * 2 * H / n, .22); DENT.append((x, E0 + 1.7, z, a))
    for k in range(m_ := round(2 * H / 3.4)):
        x, z, a = spot(F, -H + (k + .5) * 2 * H / m_, .74); ANTE.append((x, E1 - .02, z, a))
    if not pav: STRIPS.append(ln(F, -H, H, 16.85, .03))
    if F["ext"] == "quoins":
        for k in range(16):
            w = (1.15, .8)[k % 2]
            for d in SX: x, z, a = spot(F, d * (H - w / 2), .04); QUO[w].append((x, 9.62 + .62 * k, z, a))
    for u, o in F["ops"] + ([(0, op(0, 10.38, 1.7, 4.02, FLAT, True, _d="seg"))] if pav else []):
        t = top_of(o); w = o["width"]
        if o["head"] == ROUND: KEYS.append((*spot(F, u, .12)[:1], t - .15, *spot(F, u, .12)[1:])); continue
        if not o["glass"]: continue
        SILLS.append(ln(F, u - w / 2 - .3, u + w / 2 + .3, o["_y"] - .1, .1)); HOODS.append(ln(F, u - w / 2 - .32, u + w / 2 + .32, t + .34, .1))
        if o.get("_d"):
            x, z, a = spot(F, u, 0); PEDS.setdefault((o["_d"], 2.9 if w > 2 else 2.5), []).append((x, t + .44, z, a))
            if F["ext"] != "quoins" and not (pav and False):
                (x0, z0, _), (x1, z1, _) = spot(F, u - w / 2, .2), spot(F, u + w / 2, .2); sill_rail.run((x0, z0), (x1, z1), 9.46)
        if pav: x, z, a = spot(F, 0, .02); CART.append((x, 17.2, z, a))


def ped(kind, w, h, d):
    """a pediment w wide, h high, standing d out: the raking or curved cornice round a field sunk in it"""
    P = [(-w / 2, 0), (0, h), (w / 2, 0)] if kind == "tri" else [(-w / 2 * cos(PI * k / 10), h * sin(PI * k / 10)) for k in range(11)]
    n = len(P); V = [r4(c) for z in (-.1, d * .45) for x, y in P for c in (x, y, z)]
    F_ = [i for k in range(1, n - 1) for i in (n, n + k + 1, n + k)] + [i for k in range(n) for a, b in [(k, (k + 1) % n)] for i in (a, b + n, b, a, a + n, b + n)]
    return {"type": "mesh", "verts": V, "faces": F_}, bars(d, .2, closed=True, paths=[[(x, y + .02, d / 2) for x, y in P]])


for (kind, w), at in PEDS.items():
    a, b = ped(kind, w, .95 if kind == "tri" else .8, .42)
    A(f"window pediments {kind} {w}", {**a, "at": rnd(at)}, "pediments over the windows of the main storey, pointed and curved by turns" if (kind, w) == ("tri", 2.9) else None); A(f"window pediment cornices {kind} {w}", {**b, "kind": "moulding", "at": rnd(at)})
a, b = ped("seg", 8.8, 2.0, 1.3)
BP = [(s * (XB - .35), E1 - .02, z, s * Q) for s in SX for z in (54.4, -44.4)]
A("bay pediments", {**a, "at": rnd(BP)}, "the curved pediments over the end bays"); A("bay pediment cornices", {**b, "kind": "moulding", "at": rnd(BP)})
line_part = lambda name, L_, w, h, about=None, **kw: A(name, bars(w, h, caps=True, lines=[[c for q in l for c in q] for l in L_], **kw), about)
line_part("rustication", RUST, .22, .52, "the ground storey's bands of rustication, cut round the arches"); line_part("plinth course", PLINTH, .3, .8)
line_part("window sills", SILLS, .36, .2, kind="moulding"); line_part("window hoods", HOODS, .42, .18, kind="moulding"); line_part("storey strips", STRIPS, .24, .22, kind="moulding")
A("cornice modillions", box(.3, .34, .26, DENT, kind="moulding")); A("keystone consoles", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": 0, "a": .2, "b": .14, "n": 6}, {"s": .7, "a": .3, "b": .3, "n": 6}, {"s": .95, "a": .34, "b": .34, "n": 6}], "at": rnd(KEYS)})
for w, at in QUO.items(): A(f"quoins {w}", box(w, .2, .54, at), "quoins at the administration's corners" if w > 1 else None)
A("antefixes", {"type": "loft", "axis": "y", "sides": 6, "sections": [{"s": 0, "a": .4, "b": .16}, {"s": .45, "a": .5, "b": .18}, {"s": 1.1, "a": .06, "b": .05}], "at": rnd(ANTE)}, "antefixes along the cornice")
b = carve.ball
CV_, CF_ = carve.skin([b((0, .1, 0), .5, .1), b((0, .75, .02), .22, .1), ((-1.0, -.2, 0), .14, (-.45, .2, .06), .22, .12), ((1.0, -.2, 0), .14, (.45, .2, .06), .22, .12), ((-.5, -.5, 0), .13, (.5, -.5, 0), .13, .14)], .2)
A("cartouches", carve.part(CV_, CF_, at=rnd(CART + [(x + .5 * math.copysign(1, x), y + .75, z, a) for x, y, z, a in BP])), "carved cartouches")
MED = [(s * (XB - .03), 17.95, z, s * Q) for s in SX for z in (22.4, 28.8, 35.2, 41.6, -22.0, -28.4, -34.8)]
A("medallion rings", {**bars(.2, .2, closed=True, paths=[loop(.78, 14)]), "kind": "moulding", "at": rnd(MED)}, "composers' busts in round frames between the small windows"); A("medallion grounds", {**disc(.8, 14), "at": rnd(MED)})
BV2, BF2 = carve.skin([((0, .72, .02), .19, (0, .86, .02), .2, .06), ((0, .4, 0), .11, (0, .62, .02), .1, .06), ((-.28, .28, 0), .16, (.28, .28, 0), .16, .14)], .17)
A("medallion busts", carve.part(BV2, BF2, at=rnd([[x, y - .72, z, a] for x, y, z, a in MED])))
# the domed pavilions' eyes: eight dormers at each dome's foot
EYE = [(s * CX + 7.28 * sin(rad(t)), 23.0, 7.28 * cos(rad(t)), rad(t)) for s in SX for t in range(0, 360, 45)]
A("dome dormers", box(2.1, .7, 3.2, EYE), "the ox-eye dormers round the pavilions' domes"); A("dome dormer eyes", {**disc(.56, 14), "at": rnd([[x + .32 * sin(a), y + 1.9, z + .32 * cos(a), a] for x, y, z, a in EYE])})
a, b = ped("seg", 2.6, .9, .5); A("dormer hoods", {**a, "at": rnd([[x + .2 * sin(t), y + 3.15, z + .2 * cos(t), t] for x, y, z, t in EYE])}); A("dormer hood cornices", {**b, "kind": "moulding", "at": rnd([[x + .2 * sin(t), y + 3.15, z + .2 * cos(t), t] for x, y, z, t in EYE])})

# ---------------------------------------------------------------- THE DRESS OF THE PLAINER ROOMS: skirting, dado, door cases, panels, lamps, along every wall that asked for it
TR = {k: {"skirting": [], "dado": [], "dado rail": []} for k in ("public", "house", "office")}
PANEL, CASE, CASEHEAD, SCON, LEAF = [], {}, [], [], []
for F in REC:
    for y, side, a, b, H, style in F["trim"]:
        u0, u1 = sorted((F["u"](a), F["u"](b))) if a is not None else (-F["L"] / 2 + .05, F["L"] / 2 - .05)
        P = lambda u, h, out=.0: (lambda q: (q[0], y + h, q[1]))(spot(F, u, out, side))
        D_ = sorted(((u, o) for u, o in F["ops"] if o["_y"] < y + .85 and top_of(o) > y + .5 and u0 < u < u1), key=lambda q: q[0])
        for u, o in D_:
            if o["_y"] > y + .1: continue
            w, h, arch = o["width"] + .16, o["_h"], o["head"] == ROUND
            x, z, yaw = spot(F, u, .02, side); CASE.setdefault((r4(w), r4(h), arch), []).append((x, y, z, yaw))
            if not arch: CASEHEAD.append((P(u - w / 2 - .2, h + .3, .06), P(u + w / 2 + .2, h + .3, .06)))
            if style == "office" and side == 1 and w < 1.5: x, z, yaw = max((spot(F, u + o["width"] / 2 - .05, .5, d) for d in SX), key=lambda q: abs(q[1] + 64.8)); LEAF.append((x, y, z, yaw + Q))
        for a_, b_ in zip([u0] + [u + o["width"] / 2 + .2 for u, o in D_], [u - o["width"] / 2 - .2 for u, o in D_] + [u1]):
            if b_ - a_ < .15: continue
            for part_, h in (("skirting", .1), ("dado", .56 if style != "office" else .46), ("dado rail", .95))[style == "office":2 if style == "office" else 3]: TR[style][part_].append((P(a_, h), P(b_, h)))
            n = round((b_ - a_) / 2.3)
            for k in range(n):
                c0, c1 = a_ + (b_ - a_) * k / n + .22, a_ + (b_ - a_) * (k + 1) / n - .22
                free = lambda p, q, lo, hi: not any(u - o["width"] / 2 - .15 < q and u + o["width"] / 2 + .15 > p and o["_y"] < y + hi and top_of(o) > y + lo for u, o in F["ops"])   # (no window there)
                if (style == "public" or style == "house" and y == L2) and free(c0, c1, 1.2, H - .3): PANEL.append([P(c0, 1.2, .01), P(c0, H - .3, .01), P(c1, H - .3, .01), P(c1, 1.2, .01)])
                if k % 3 == 1 and style != "office" and free(c0 - .44, c0, 1.8, 2.3): x, z, yaw = spot(F, a_ + (b_ - a_) * k / n, .0, side); SCON.append((x, y + 1.9, z, yaw))
# the curved wall of the boxes: the same between its doors
BOXW = [(polar(RB + .13, t)[0], YK[k], polar(RB + .13, t)[1], rad(t)) for k in YK for t in [-90 + 180 * (j + .5) / 22 for j in range(22)]] + [(s * (RB + .13), YK[k], ZD / 4 * (j + .5), s * Q) for k in YK for s in SX for j in range(4)]
half = 180 / 44
BETW = [(x + bw / 2 * cos(a), y, z - bw / 2 * sin(a), a + rad(half)) for x, y, z, a in BOXW[:22 * 6] if a < PI / 2 - .1]
for part_, y0, h, d in (("skirting", 0, .2, .07), ("dado", .2, .72, .05), ("dado rail", .92, .07, .1)): A(f"box wall {part_}", box(1.0, d, h, [[x, y + y0, z, a] for x, y, z, a in BETW]))
A("box door cases", {**bars(.17, .1, paths=[[(-.6, 0, 0), (-.6, 2.18, 0), (.6, 2.18, 0), (.6, 0, 0)]]), "kind": "moulding", "at": rnd(BOXW)}, "the boxes' door cases"); A("box door heads", box(1.6, .2, .12, [[x, y + 2.3, z, a] for x, y, z, a in BOXW], kind="moulding"))
A("box doors", box(.05, .92, 2.08, [[x - .72 * sin(a) + .49 * cos(a), y, z - .72 * cos(a) - .49 * sin(a), a] for x, y, z, a in BOXW if y < L6]), "the boxes' doors, standing open")
SCON += [(x, y + 1.8, z, a) for x, y, z, a in BETW[1::5]]
for st, d in TR.items():
    for part_, L_ in d.items():
        if L_: line_part(f"{st} {part_}", L_, *{"skirting": (.08, .2), "dado": (.05, .72 if st != "office" else .92), "dado rail": (.11, .07)}[part_])
A("wall panels", bars(.05, .06, closed=True, paths=PANEL), "moulded panels on the walls of the galleries and the first loges' corridor")
for k, ((w, h, arch), at) in enumerate(CASE.items()): A(f"door cases {k + 1}", {**bars(.2, .12, paths=[[(-w / 2, 0, 0), *([(-w / 2 * cos(PI * j / 8), h + w / 2 * sin(PI * j / 8), 0) for j in range(9)] if arch else [(-w / 2, h + .08, 0), (w / 2, h + .08, 0)]), (w / 2, 0, 0)]]), "kind": "moulding", "at": rnd(at)})
line_part("door case heads", CASEHEAD, .22, .14, kind="moulding"); A("office doors", box(.94, .05, 2.12, LEAF), "the offices' doors, standing open")
GLOBE = lambda r: [{"s": 0, "a": .05, "b": .05}, {"s": r, "a": r, "b": r}, {"s": r * 2.1, "a": .03, "b": .03}]
A("sconce globes", {"type": "loft", "axis": "y", "sides": 5, "sections": GLOBE(.13), "at": rnd([[x + .08 * sin(a), y, z + .08 * cos(a), a] for x, y, z, a in SCON])}, "wall lamps")
HANG = [(s * x, y + 2.75, -64.8) for s in SX for y in AL for x in (3, 9, 16, 24)]
A("office lamp rods", bars(.04, .04, lines=[(x, y + .4, z, x, min(y + 1.12, 21.65), z) for x, y, z in HANG])); A("office lamps", {"type": "loft", "axis": "y", "sides": 8, "sections": GLOBE(.2), "at": rnd([[x, y, z, 0] for x, y, z in HANG])})
SR = [(L0, 3.4), (L1, -2.0), (L1, -3.6), (L2, -9.0)]
GLASS = [(s * 28.62, AL[k] + 1.0, z, s * Q) for s in SX for k in (1, 2, 3) for z in (-18.0, -28.4, -41.4)]
A("dressing mirrors", box(1.0, .08, 1.5, GLASS), "mirrors over the dressing tables"); A("dressing mirror frames", {**bars(.1, .14, closed=True, paths=[[(-.5, 0, 0), (.5, 0, 0), (.5, 1.5, 0), (-.5, 1.5, 0)]]), "at": rnd(GLASS)})
A("imperial wall rails", bars(.09, .1, lines=[(s * 26.42, y0 + .98, z0, s * 26.42, y1 + .98, z1) for s in SX for (y0, z0), (y1, z1) in zip(SR, SR[1:])])); A("imperial wall dado", bars(.05, .74, lines=[(s * 26.47, y0 + .55, z0, s * 26.47, y1 + .55, z1) for s in SX for (y0, z0), (y1, z1) in zip(SR, SR[1:])]), "the dado climbs with the stairs")

# ---------------------------------------------------------------- THE SETTING: pavement and roadway, the ring of lamps ("la ceinture de lumiere") on its balustrade as surveyed, the north court
PAVE = [(33.2, 84), (40.5, 70), (47, 55), (57, 36), (68, 12), (68, -24), (54, -46), (34, -80), (22, -104)]
inner_x = lambda z: 28.1 if z > 61.4 else 26.9 if z > 58.3 or z < -59.9 else 32.9
outer_x = lambda z: next(x0 + (x1 - x0) * (z0 - z) / (z0 - z1) for (x0, z0), (x1, z1) in zip(PAVE, PAVE[1:]) if z1 <= z <= z0)
ZB = [73.9, 70, 61.5, 58.4, 55, 36, 12, -24, -46, -60, -69.5, -80]
for k, (z0, z1) in enumerate(zip(ZB, ZB[1:])):
    xi = 17.0 if z1 >= 68 else inner_x((z0 + z1) / 2)
    for s, nm in ((1, "e"), (-1, "w")): A(f"pavement {k + 1} {nm}", prism([(s * x, z) for x, z in ((xi, z0), (outer_x(z0), z0), (outer_x(z1), z1), (xi, z1))], -.36, .36, walked=True), "the pavement round the building" if k == 0 and s > 0 else None)
A("pavement north", prism([(-34, -80), (34, -80), (22, -104), (-22, -104)], -.36, .36, walked=True)); A("pavement court", prism([(-26.9, -69.5), (26.9, -69.5), (26.9, -80), (-26.9, -80)], -.36, .36, walked=True)); A("pavement south", prism([(-33.2, 84), (33.2, 84), (38.4, 73.9), (-38.4, 73.9)], -.36, .36, walked=True))
KERB = PAVE + flip(PAVE); KERB = [q for i, q in enumerate(KERB) if q != KERB[i - 1]]
A("kerbs", {**bars(.3, .2, closed=True, paths=[[(x, -.08, z) for x, z in KERB]]), "kind": "moulding"}, "granite kerbs")
A("crossings", box(.55, 5.0, .02, [[x, -.16, z, a] for x, z, a in [(-6 + 1.1 * k, 87.5, 0) for k in range(12)] + [(-6 + 1.1 * k, -107.6, 0) for k in range(12)]]), "zebra crossings, south and north")
site_rail = Bal(h=1.1, every=.42, post=.17, rail=(.4, .17), plinth=(.44, .26))
CARY = [(43.8, -45.8), (46.2, -42.0), (49.1, -37.5), (51.7, -33.9), (54.4, -29.4), (57.0, -25.5), (60, -14.5), (60, -9.7), (60, -3.8), (60, .9), (60, 5.9), (60, 10.8), (57.0, 21.3), (54.7, 25.3), (51.6, 30.2), (49.1, 34.1), (46.1, 39.0), (43.6, 42.9), (-44.1, -45.4), (-46.5, -41.6), (-46.9, 39.1), (-44.0, 44.0)]
ROST = [(40.9, -50.3), (60.3, -20.7), (60.4, 16.1), (40.3, 48.0), (-41.6, -50.6), (-49.9, -36.3), (-49.9, 34.5), (-41.2, 48.9)]
IMP = [(-65.6, -10.9), (-65.6, 9.0)]
# (OSM's wall with a bulge at every pedestal; the east carriage ways left open: between the 8th and 9th, the 10th and 11th lamp)
CHAIN = [[(28.4, -69.6), ROST[0], *CARY[:6], ROST[1], CARY[6], CARY[7]], [CARY[8], CARY[9]], [CARY[10], CARY[11], ROST[2], *CARY[12:18], ROST[3], (34.0, 48.0)], [(-34.3, -60.6), ROST[4], CARY[18], CARY[19], ROST[5]], [ROST[6], CARY[20], CARY[21], ROST[7], (-34.0, 48.1)], [(-65.6, -4.8), (-65.6, 4.0)]]
for ch in CHAIN:
    for (x0, z0), (x1, z1) in zip(ch, ch[1:]):
        L_ = math.dist((x0, z0), (x1, z1)); cut_ = lambda q: 1.0 if q in ROST else .45 if q in CARY else 0
        f0, f1 = cut_((x0, z0)) / L_, cut_((x1, z1)) / L_
        site_rail.run((x0 + (x1 - x0) * f0, z0 + (z1 - z0) * f0), (x1 - (x1 - x0) * f1, z1 - (z1 - z0) * f1), 0)
out_yaw = lambda x, z: math.atan2(x, z * .4)
cary_at = [(x, 0, z, out_yaw(x, z)) for x, z in CARY]
up = lambda pts, y: [(x, y, z, a) for x, _, z, a in pts]
A("lamp bearer pedestals", {"type": "loft", "axis": "y", "sides": 12, "sections": [{"s": 0, "a": .52, "b": .52, "n": 6}, {"s": .3, "a": .52, "b": .52, "n": 6}, {"s": .34, "a": .42, "b": .42}, {"s": 1.05, "a": .4, "b": .4}, {"s": 1.2, "a": .48, "b": .48}, {"s": 1.3, "a": .44, "b": .44}], "at": rnd(cary_at)}, "twenty-two lamp bearers on the balustrade, the Morning and the Evening Star (after Chabaud)")
V_, F_ = carve.skin([((0, .12, 0), .3, (0, 1.1, 0), .22, .08), ((-.1, 1.2, 0), .19, (.1, 1.2, 0), .19, .08), ((0, 1.25, 0), .17, (0, 1.72, .02), .18, .08), ((-.22, 1.8, 0), .09, (.22, 1.8, 0), .09, .07), ((0, 1.9, 0), .07, (0, 2.12, .03), .14, .04), *[((s * .28, 1.8, 0), .075, (s * .42, 2.1, .05), .065, .04) for s in SX], *[((s * .42, 2.1, .05), .06, (s * .1, 2.44, 0), .055, .04) for s in SX]], .18)
A("lamp bearers", carve.part(V_, F_, at=rnd(up(cary_at, 1.28))))
LANT = [{"s": 0, "a": .1, "b": .1}, {"s": .12, "a": .2, "b": .2}, {"s": .62, "a": .36, "b": .36}, {"s": .66, "a": .1, "b": .1}]
LCAP = [{"s": 0, "a": .44, "b": .44}, {"s": .1, "a": .4, "b": .4}, {"s": .3, "a": .12, "b": .12}, {"s": .46, "a": .02, "b": .02}]
arms8 = lambda pts, r, y: [(x + r * sin(rad(t)), y, z + r * cos(rad(t)), rad(t)) for x, z in pts for t in (45, 135, 225, 315)]
ROSTL, IMPL = arms8(ROST, 1.05, 4.5), arms8(IMP, 1.35, 5.4)
A("site lanterns", {"type": "loft", "axis": "y", "sides": 6, "sections": LANT, "at": rnd(up(cary_at, 3.52) + ROSTL + IMPL)}); A("site lantern caps", {"type": "loft", "axis": "y", "sides": 6, "sections": LCAP, "at": rnd(up(cary_at, 4.16) + [(x, y + .64, z, a) for x, y, z, a in ROSTL + IMPL])})
A("rostral arms", bars(.1, .1, lines=[(cx, y - .55, cz, x, y + .02, z) for pts, L_ in ((ROST, ROSTL), (IMP, IMPL)) for i, (x, y, z, a) in enumerate(L_) for cx, cz in [pts[i // 4]]]))
sq = lambda *S: [{"s": h, "a": a, "b": a, "n": 7} for h, a in S]
A("rostral pedestals", {"type": "loft", "axis": "y", "sides": 16, "sections": sq((0, 1.15), (.45, 1.15), (.5, .92), (2.2, .86), (2.3, 1.05), (2.6, 1.05), (2.7, .8), (3.2, .7)), "at": rnd([(x, 0, z, 0) for x, z in ROST])}, "the eight rostral columns: ships' prows and lanterns, a crown over them")
A("rostral shafts", {"type": "column", "radius": .5, "height": 4.6, "sides": 18, "taper": .86, "at": rnd([(x, 3.15, z, 0) for x, z in ROST])})
A("rostral heads", {"type": "loft", "axis": "y", "sides": 14, "sections": [{"s": 0, "a": .46, "b": .46}, {"s": .15, "a": .54, "b": .54}, {"s": .7, "a": .6, "b": .6}, {"s": 1.0, "a": .82, "b": .82}, {"s": 1.2, "a": .82, "b": .82}, {"s": 1.22, "a": .3, "b": .3}, {"s": 1.6, "a": .55, "b": .55}, {"s": 2.1, "a": .5, "b": .5}, {"s": 2.7, "a": .05, "b": .05}], "at": rnd([(x, 7.72, z, 0) for x, z in ROST])})
PV_, PF_ = carve.skin([((0, 0, .35), .3, (0, .12, 1.25), .09, .05), ((0, -.2, .4), .14, (0, -.2, 1.05), .07, .05), ((0, .1, 1.2), .08, (0, .5, 1.3), .07, .04)], .2)
A("ship prows", carve.part(PV_, PF_, at=rnd([(x, y, z, Q * k) for pts, y in ((ROST, 3.75), (IMP, 4.6)) for x, z in pts for k in range(4)])), "bronze prows")
A("imperial pedestals", {"type": "loft", "axis": "y", "sides": 16, "sections": sq((0, 1.6), (.7, 1.6), (.8, 1.3), (2.9, 1.2), (3.0, 1.45), (3.4, 1.45), (3.5, 1.0), (4.0, .85)), "at": rnd([(x, 0, z, 0) for x, z in IMP])}, "the two imperial columns at the foot of the Emperor's ramp")
A("imperial shafts", {"type": "column", "radius": .62, "height": 6.6, "sides": 20, "taper": .86, "at": rnd([(x, 3.95, z, 0) for x, z in IMP])})
A("imperial heads", {"type": "loft", "axis": "y", "sides": 14, "sections": [{"s": 0, "a": .55, "b": .55}, {"s": .2, "a": .64, "b": .64}, {"s": .9, "a": .72, "b": .72}, {"s": 1.25, "a": 1.0, "b": 1.0}, {"s": 1.45, "a": 1.0, "b": 1.0}, {"s": 1.47, "a": .42, "b": .42}, {"s": 1.7, "a": .4, "b": .4}, {"s": 1.95, "a": .62, "b": .62}, {"s": 2.35, "a": .7, "b": .7}, {"s": 2.75, "a": .55, "b": .55}, {"s": 3.0, "a": .1, "b": .1}], "at": rnd([(x, 10.52, z, 0) for x, z in IMP])})
EV_, EF_ = carve.skin([((0, .25, 0), .22, (0, .95, .05), .32, .1), ((0, 1.25, .1), .17, (0, 1.42, .2), .15, .06), ((0, 1.42, .3), .08, (0, 1.32, .48), .05, .03), ((-.14, -.02, .05), .1, (-.14, .4, .02), .16, .05), ((.14, -.02, .05), .1, (.14, .4, .02), .16, .05), ((0, .3, -.15), .16, (0, -.15, -.45), .1, .08)], .12)
EA = [(x, 13.44, z, -Q) for x, z in IMP]
A("imperial eagles", carve.part(EV_, EF_, at=rnd(EA)), "eagles on globes")
A("imperial eagle wings", {**bars(.08, .3, caps=True, paths=[[(s * .2, 1.0 - .07 * k, -.05), (s * (.75 + .06 * k), 1.45 - .16 * k, -.12), (s * (1.15 + .14 * k), 2.35 - .34 * k, -.2)] for s in SX for k in range(6)]), "at": rnd(EA)})
# the four pyramidal columns and the lamps on posts between
PYR = [(s * x, z) for s in SX for x, z in ((27.5, 76.0), (30.0, -84.0))]
A("pyramidal columns", {"type": "loft", "axis": "y", "sides": 12, "sections": sq((0, .9), (.5, .9), (.55, .7), (1.8, .66), (1.9, .8), (2.1, .8), (2.15, .5), (6.6, .2), (7.2, .02)), "at": rnd([(x, 0, z, 0) for x, z in PYR])}, "four pyramidal columns (their number is known, not where each stood)")
LP = [(s * x, z) for s in SX for x, z in ((21.5, 77.0), (10.5, 79.5), (35.5, 64.0), (38.0, 58.5), (38.5, 40.0), (38.5, 30.0), (38.5, 22.0), (37.6, -22.0), (37.6, -30.0), (37.6, -40.0), (32.5, -70.5))]
A("lamp plinths", box(.9, .9, 1.1, [[x, 0, z, 0] for x, z in LP]), "Garnier's twenty-two lamp posts")
A("lamp posts", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": 0, "a": .34, "b": .34}, {"s": .4, "a": .2, "b": .2}, {"s": .9, "a": .28, "b": .28}, {"s": 1.4, "a": .13, "b": .13}, {"s": 3.4, "a": .1, "b": .1}, {"s": 3.6, "a": .22, "b": .22}], "at": rnd([[x, 1.08, z, 0] for x, z in LP])})
A("lamp globes", {"type": "loft", "axis": "y", "sides": 8, "sections": [{"s": 0, "a": .08, "b": .08}, {"s": .15, "a": .26, "b": .26}, {"s": .4, "a": .32, "b": .32}, {"s": .65, "a": .22, "b": .22}, {"s": .8, "a": .03, "b": .03}], "at": rnd([[x, 4.65, z, 0] for x, z in LP])})
GY = -98.0
wall("court wall", (33.0, -84.0), (24.0, GY), .6, 0, 2.6)
wall("court end wall", (24.2, GY), (8.0, GY), .6, 0, 2.6)
A("court gate piers", box(1.0, 1.0, 3.6, [[s * x, 0, GY, 0] for s in SX for x in (5.5, 8.0)])); A("court gate pier caps", {"type": "loft", "axis": "y", "sides": 10, "sections": [{"s": 0, "a": .62, "b": .62, "n": 7}, {"s": .25, "a": .62, "b": .62, "n": 7}, {"s": .3, "a": .25, "b": .25}, {"s": .7, "a": .42, "b": .42}, {"s": 1.2, "a": .1, "b": .1}], "at": rnd([[s * x, 3.58, GY, 0] for s in SX for x in (5.5, 8.0)])})
A("court gates", bars(.06, .06, lines=[(s * x / 10, .1, GY, s * x / 10, 2.9, GY) for s in SX for x in range(61, 76, 2)] + [(s * 6.0, y, GY, s * 7.5, y, GY) for s in SX for y in (.3, 2.6)]))
wall("court portal", (4.6, GY + .7), (-4.6, GY + .7), 1.8, 0, 7.4, [op(0, 0, 3.8, 3.7, ROUND, surround=KEY)], "the north court's gateway: an arch under a curved pediment, two obelisks on it", sym=False)
A("court portal cornice", box(10.2, 2.7, .5, [[0, 7.38, GY + .7, 0]], kind="moulding"))
a, b = ped("seg", 5.2, 1.5, .9)
GP_ = [[0, 7.86, GY + .7 + d * .3, 0 if d > 0 else PI] for d in SX]
A("court portal pediment", {**a, "at": rnd(GP_)}); A("court portal pediment cornice", {**b, "kind": "moulding", "at": rnd(GP_)})
A("court portal obelisks", {"type": "loft", "axis": "y", "sides": 12, "sections": sq((0, .8), (.7, .8), (.75, .55), (3.0, .3), (3.4, .02)), "at": rnd([[s * 3.8, 7.86, GY + .7, 0] for s in SX])})
line_part("court portal bands", [((s * 1.0 * a, .9 + .8 * k, GY + .7 + d * .93), (s * 1.0 * b_, .9 + .8 * k, GY + .7 + d * .93)) for d in SX for s in SX for a, b_ in ((2.45, 4.62),) for k in range(8)], .14, .7)
A("doors", {"type": "marker", "role": "door", "at": rnd([[x, V0, 60.8, 0] for x in FB]), "data": {"w": 2.3, "h": 3.6}})
A("court door", {"type": "marker", "role": "door", "at": rnd([[0, G, -69.6, PI]]), "data": {"w": 1.8, "h": 2.6}})
for nm, b in (("roof balustrade", roof_rail), ("marble balustrade", grand), ("bronze balustrade", iron), ("site balustrade", site_rail), ("window balustrade", sill_rail), ("loggia balustrade", loggia_rail)):
    for k, v in b.parts(nm).items(): A(k, v)
for n, m in (("attic garlands", "corner pediments"), ("passage ceiling 3", "hall north"), ("hall arcade e", "hall corner piers"), ("hall arcade w", "hall arcade e"), ("hall arcade n", "hall arcade w"), ("hall arcade s", "hall arcade n"), ("house ring", "house arch 3 w"), ("house lamps", "house ring"), ("music stands", "music stand posts"),
             ("house ceiling", "house ring"), ("house corner ceilings", "house ring"), ("great chandelier", "house ceiling"), ("chandelier rod", "house ceiling"), ("chandelier arms", "chandelier rod"), ("great chandelier", "chandelier arms"), ("chandelier lights", "great chandelier")):
    D.build.remove(n); D.build.insert(D.build.index(m) + 1, n)
D.build.remove("stage oculus rings"); D.build.insert(D.build.index("stage oculi"), "stage oculus rings")
last = max(D.build.index(n) for n in names("wing strings", "wing south", "subscribers' pavilion wing", "emperor's pavilion wing"))
for group, at in ((["pilaster feet", "pilasters", "pilaster capitals"], D.build[last]), (["rostral arms", "site lanterns", "site lantern caps"], "imperial shafts")):
    for n in group: D.build.remove(n)
    i = D.build.index(at) + 1; D.build[i:i] = group
D.build.remove("gable modillions"); D.build.insert(D.build.index("apollo plinth") + 1, "gable modillions")
D.first([*names("place"), *names("pavement"), *names("perron")])

D.write("assets/architecture/palais-garnier.json", "Palais Garnier",
        "THE PALAIS GARNIER, the Paris Opera (Charles Garnier, 1861-75): seven arches with sculptured groups before them, La Danse on the right, a loggia of paired giant columns with busts in round windows, an attic of gilded masks and two gilded "
        "groups; behind it the flat copper dome of the auditorium and the great gabled stage house with Apollo and his lyre; at the sides the subscribers' and the Emperor's domed pavilions, his with a curved double ramp; the administration round its court "
        "at the north. Inside, the vestibule, the Grand Escalier of white marble under its painted vault, the caryatid door, galleries on red marble columns, the mosaic avant-foyer, the gilded Grand Foyer with its two little salons, the loggia, "
        "the subscribers' rotunda and the Pythia's basin below, the horseshoe house in red and gold with five tiers of boxes and an amphitheatre, the great chandelier, the raked stage and its fly tower, the Foyer de la Danse. "
        "Built from the plates of Garnier's own Le nouvel Opera de Paris and OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0). Written by code/tools/archgen/garnier.py.", site={"glazed": True})
JS = os.path.join(ROOT, "assets/architecture/palais-garnier.json")
text = open(JS).read()
open(JS, "w").write(re.sub(r'"(verts|faces)": \[[^\]{]*\]', lambda m: re.sub(r"\s+", " ", m.group()), text))

# ---------------------------------------------------------------- THE FINISH
STONE = ["#d8ccb0", "#c9bb9b", "#b5a684", "#e5dbc3"]
WHITE = ["#ece8de", "#d9d4c8", "#bdb7ab", "#f5f2ea"]
RED = ["#8f3a30", "#a9574a", "#73281f", "#c08274"]
FIELD = ["#cdbf9f", "#bfb08e", "#a39272", "#dacdb0"]          # (the walls' dressed stone, a shade deeper than what is carved)
PATINA, GRANITE = "#5b6a61", ["#94807a", "#7f6a62", "#5f4d47", "#ab9890"]
GREEN = ["#4f6b58", "#3a5344", "#7b9482", "#2b4034"]
ROSE = ["#c9a08e", "#b98a78", "#dabaa9", "#a87562"]
GILT = "#c89b3c"
VERD = ["#8db5a0", "#7da692", "#9fc3b0", "#668f7c"]
VELVET = "#8a1f26"
m = lambda parts, pal, **kw: {"parts": parts, "pattern": "stone/marble", "palette": pal, **kw}
c = lambda parts, col, **kw: {"parts": parts, "color": col, **kw}
ins = lambda r, pattern, palette=None, surface="wall", **kw: {"surface": surface, "side": "in", "within": [r4(v) for v in r], "pattern": pattern, **({"palette": palette} if palette else {}), **kw}
sides = lambda r: [r, (-r[2], r[1], -r[0], r[3])]
sub = lambda *cols: [f"{q} {w}" for q in cols for w in ("capitals", "abaci", "bases")]
FOY = (-23.6, 47.95, 23.6, 61.35)
fin = {"name": "Palais Garnier", "building": "architecture/palais-garnier",
       "_about": "The Palais Garnier: cream Lutetian limestone, red and green marble in the small columns, gilded masks and groups, copper gone green. Inside white marble and red Jura columns on the stair, mosaic on gold in the avant-foyer, gilding in the Grand Foyer, red and gold in the house.",
       "stone": {"color": "#d8ccb0", "accent": "#c9bb9b", "pat": "plaster"},
       "rules": [
           {"parts": names("place"), "pattern": "stone/granite", "palette": ["#5f6062", "#505154", "#6e6f70", "#434447"], "_about": "asphalt"},
           {"parts": names("pavement"), "surface": "floor", "pattern": "stone/ashlar fine", "scale": 1.6, "palette": ["#a9a59c", "#98948b", "#bab6ad", "#7d7a73"], "_about": "granite flags"},
           {"parts": ["kerbs", *names("pavement")], "pattern": "stone/granite", "palette": ["#b3aea4", "#9c978d", "#c6c1b7", "#7f7a71"]}, c(["crossings"], "#e6e4dc"),
           c(["stage oculi", "stage slits", "dome dormer eyes"], "#33383a", _about="dark glass"), c(["stage lyres", "dance mirror frame", "dressing mirror frames", "office lamp rods", "amphitheatre rail", "amphitheatre rail posts", "public dado rail", "box door heads"], GILT),
           c(["sconce globes", "office lamps", "site lanterns"], "#fff3cf", _about="lamps"),
           c([*names("lamp bearer", "rostral arms", "rostral pedestals", "rostral heads", "ship prows", "imperial pedestals", "imperial heads", "imperial eagle"), "site lantern caps"], PATINA, accent="#7f8f82", _about="bronze gone green"),
           {"parts": ["rostral shafts", "imperial shafts"], "pattern": "stone/granite", "palette": GRANITE, "_about": "polished granite"},
           {"parts": [*names("window pediment", "bay pediment", "quoins", "stage pinnacles", "medallion", "dome dormers", "dormer hood", "court portal pediment", "court portal obelisks", "pyramidal", "stage pilasters"), "cartouches", "antefixes", "keystone consoles", "gable garlands", "north acroterion", "pilaster capitals", "pilaster feet", *[n + " surrounds" for n in D.build if n.split(" ")[0] in ("side", "stage", "court", "corner", "administration", "wing", "emperor's", "subscribers'", "drum")]], "pattern": "stone/plaster", "palette": ["#e6dcc4", "#d9cdb0", "#c3b594", "#f0e8d4"], "_about": "carved stone, paler than the walls"},
           {"parts": ["pilasters"], "pattern": "stone/fluted", "palette": ["#e6dcc4", "#cfc2a4", "#a99b7c", "#f0e8d4"], "scale": 1.6}, {"parts": ["rustication", "plinth course", "court portal bands"], "pattern": "stone/plaster", "palette": STONE, "_about": "the ground storey's bands"},
           m(["public dado", "box wall dado", "house dado", "imperial wall dado"], ["#a86f5c", "#945c4a", "#c39683", "#7a4838"], _about="dados of Languedoc marble"), c(["box wall dado rail", "house dado rail", "imperial wall rails"], "#b98f45"),
           m(["public skirting", "house skirting", "box wall skirting"], GREEN), {"parts": names("office dado", "office skirting", "office doors", "box doors"), "pattern": "timber/boards", "palette": ["#7a5232", "#68442a", "#8c6240", "#4d311d"], "_about": "stained oak"},
           c(["wall panels"], "#d9c08a", accent="#b98f45"), c([*names("door cases", "door case heads"), "box door cases"], "#e9dfc8", accent="#c9a860"),
           c(["masks", "busts", "front inscription", "attic garlands", "corner shields", "lantern crown", "pavilion crowns", "arcade medallions", "box masks", "foyer mirror frames", "hall lunettes", "hall vault ribs", "avant-foyer bands",
              "proscenium frame", "proscenium cartouche", "great chandelier", "chandelier arms", "chandelier rod", "chandelier chains", "foyer ceiling frames", "hall laylight", "dance columns", "house imposts", "gallery pilaster caps", "loggia pilaster caps", "avant-foyer pilaster caps", "giant leaves", "small leaves", "house leaves", "foyer leaves", *sub("giant columns", "small columns", "house columns", "foyer columns")], GILT, _about="gilding"),
           c(["pegasus wings", *[f"pegasus/{q}" for q in ("body", "neck", "head", "mane", "tail", "saddle cloth", *[f"{w} {e}" for w in ("hindleg", "foreleg", "ear", "rider leg", "rider boot") for e in ("left", "right")])]], "#7a6240", _about="bronze"),
           c(["house lamps", "chandelier lights", "lamp globes"], "#fff3cf", _about="lamps"),
           c(["foyer mirror glass", "dressing mirrors"], "#a9b8bd"), {"parts": ["dance mirror glass"], "pattern": "painted/garnier dance mirror", "align": "part"},
           c([n + " tracery" for n in D.build if D.parts[n]["type"] in ("wall", "enclosure")], "#4a4438", _about="window bars"),
           {"parts": ["great dome", "pavilion domes", "lantern cap", "pavilion attics"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": VERD, "_about": "copper gone green"},
           {"parts": ["great dome ribs", "pavilion dome ribs"], "pattern": "roofs/sheet metal", "palette": ["#b9a45c", "#a8954f", "#c9b56a", "#7d9a78"], "_about": "the ribs, their gilding worn"},
           {"parts": ["great dome", "pavilion domes", "lantern cap"], "side": "out", "pattern": "roofs/sheet metal", "palette": VERD},
           {"parts": ["stage roof", "foyer roofs", "hall flank roofs", "administration roofs", "administration wing roofs", "stage ridge"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead", "_about": "zinc and lead"},
           c(["skylight roof"], "#8fa3a8", _about="glass"),
           {"parts": names("block roof", "side roof", "wing roof"), "surface": "floor", "pattern": "roofs/sheet metal", "palette": "lead"},
           # the house
           {"parts": ["house ceiling"], "side": "in", "pattern": "painted/garnier ceiling", "map": "plan", "at": [0, 0]},
           {"parts": ["house ceiling"], "pattern": "painted/garnier ceiling", "map": "plan", "at": [0, 0]},
           c(names("box velvet", "stalls seats", "stalls backs", "box chairs", "box chair backs", "amphitheatre benches", "amphitheatre back"), VELVET, accent="#74161d", _about="red velvet"),
           {"parts": names("curtain"), "pattern": "fabrics/damask", "palette": ["#8a1f26", "#a02a30", "#c99b3c", "#5c1116"], "_about": "the curtain"},
           {"parts": names("box fronts", "stage box front"), "pattern": "painted/garnier box front", "align": "part"},
           {"parts": names("box partitions", "box back walls", "stage box", "house wall top"), "pattern": "fabrics/damask", "palette": ["#7a1c22", "#8a262b", "#93302f", "#5a1015"], "_about": "red silk"},
           c(["house columns shafts", "house columns"], "#a8803a", accent="#c9a04e"),
           {"parts": names("house ring", "house arch", "house piers", "house column feet"), "pattern": "painted/garnier box front"},
           {"parts": ["block back", "stage house south"], "within": [-17, -13.3, 17, -10], "above": 5, "below": 25, "pattern": "painted/garnier gilt", "_about": "the proscenium's gilding"},
           {"parts": names("tier floor", "amphitheatre step", "amphitheatre gangways", "amphitheatre back steps"), "surface": "floor", "within": [-16.4, -13.1, 16.4, 16.4], "color": "#6d2226"},
           {"parts": ["stalls floor"], "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
           {"parts": ["stage floor", "stage side steps", "back stage floor", "pit floor", "stage door steps", "stage door sills", "pit steps", *names("fly gallery", "back stage sills", "dance sill"), "gridiron", "battens"], "pattern": "timber/boards", "palette": "oak-grey"},
           {"parts": names("wing flats"), "pattern": "materials/grass", "palette": ["#5a7348", "#48603a", "#728a5c", "#37492c"]},
           {"parts": ["backcloth"], "pattern": "painted/garnier backcloth", "align": "part"},
           # the Grand Escalier
           {"parts": ["hall vault"], "pattern": "painted/garnier vault", "map": "plan", "at": [0, 31.7]},
           m(["great flight", "side flight east", "side flight west", "great landing", *names("basin stair"), "stair newels", "landing piers", "stair foot floor"], WHITE),
           m(["marble balustrade rails"], ["#d9a84e", "#c08c38", "#e8c783", "#a87428"], _about="handrails of Algerian onyx"),
           m(["marble balustrade balusters"], RED, _about="balusters of rosso antico"), m(["marble balustrade plinths"], GREEN),
           {"parts": ["hall columns shafts"], "pattern": "painted/garnier breccia", "_about": "the thirty monoliths: warm brown veined marble, as the photographs show it"}, m(["hall columns", "hall column plinths", "hall imposts", "hall leaves", *sub("hall columns", "gallery columns")], WHITE),
           m(["gallery columns shafts"], ["#a8a08c", "#8d8674", "#c4bca8", "#6f6959"]), m(names("caryatid block", "caryatid lintel"), GREEN), m(["torchere drums", "pythia basin", "pythia rock"], GREEN),
           c(["basin water"], "#41605f", accent="#6d8c88"),
           {"parts": names("gallery floor", "foyer floor", "avant"), "surface": "floor", "within": [-17.3, 41.5, 17.3, 48], "pattern": "floors/cosmati"},
           {"parts": ["foyer floor", *names("foyer floor")], "surface": "floor", "within": [-26.6, 49, 26.6, 60.5], "pattern": "timber/basket parquet", "palette": ["#5a3c22", "#a9773f", "#8a5c30", "#c08d50"], "_about": "parquet"},
           {"parts": names("loggia floor", "gallery floor", "foyer sills", "emperor's pavilion wing upper", "subscribers' pavilion wing upper", "side lobby", "long gallery floor", "foyer floor", "emperor's pavilion upper", "subscribers' pavilion upper"), "surface": "floor", "pattern": "floors/octagon and dot", "palette": "marble-rose", "_about": "mosaic floors"},
           {"parts": names("vestibule floor", "vestibule sills", "hall floor", "rotunda floor", "passage floor", "basin hall floor", "emperor's pavilion", "subscribers' pavilion", "vestibule steps"), "surface": "floor", "pattern": "floors/checker diagonal", "palette": "marble-grey"},
           {"parts": names("tier floor"), "surface": "floor", "pattern": "floors/octagon and dot", "palette": "marble-rose"},
           {"parts": names("perron"), "pattern": "stone/ashlar fine", "palette": STONE},
           m(["gallery pilasters", "loggia pilasters"], ROSE), m(["avant-foyer pilasters"], RED),
           m(names("public stairs", "imperial stairs"), ["#d8d0c0", "#c4b9a6", "#a99e8b", "#e8e1d3"]),
           # the foyers
           {"parts": ["foyer ceiling"], "surface": "ceiling", "pattern": "painted/garnier foyer", "at": [0, 54.9]},
           {"parts": ["foyer cove", "end salon ceilings"], "pattern": "painted/garnier gilt"},
           c(["foyer entablature", "avant-foyer cornice"], "#c49a45", accent="#e0c069"), c(["foyer columns", "foyer columns shafts", "foyer pedestals"], "#bf9340", accent="#dcb75e"),
           m(["foyer hearths"], RED),
           {"parts": ["avant-foyer vault"], "pattern": "painted/garnier mosaic"},
           *[ins(r, "painted/garnier gilt", None, above=L2, below=27, scale=.7, _about="the Grand Foyer, all gold") for r in (FOY,)], *[ins(r, "painted/garnier gilt", ["#a9803a", "#8f6826", "#d9b862", "#5a3d12"], above=L2, below=20) for r in sides((23.6, 49.3, 26.6, 60.4))],
           ins((-17.4, 42, 17.4, 48.1), "stone/marble", ROSE, above=L2, below=15.2, _about="the avant-foyer: rose marble under the gold"),
           {"parts": names("salon du soleil"), "pattern": "painted/garnier gilt", "scale": .45, "palette": ["#c98f2e", "#d9a640", "#f0cf78", "#8a3a1e"]}, {"parts": names("salon de la lune"), "pattern": "painted/garnier gilt", "scale": .45, "palette": ["#8f979c", "#737c84", "#d4d9dc", "#2f3a48"]},
           {"parts": ["dance ceiling"], "surface": "ceiling", "pattern": "painted/garnier dance", "at": [0, -57.3]}, c(["dance cornice"], GILT), {"parts": ["dance cove"], "pattern": "painted/garnier gilt"},
           ins((-6.15, -63.2, 6.15, -51.4), "painted/garnier gilt", ["#c4a35a", "#b18e44", "#e8cf8c", "#7a5a22"], above=8.5, below=14.8), {"surface": "floor", "within": [-6.05, -63, 6.05, -51.4], "above": 8.5, "below": 8.8, "pattern": "timber/boards", "palette": "oak"},
           {"parts": names("office floor"), "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
           *[ins(r, "stone/plaster", ["#8d9a86", "#808d79", "#a3ae9b", "#6c7867"], above=.3, below=21.6, _about="the offices' green paper") for r in ((-33.6, -79.3, 33.6, -51.45),)],
           *[ins(r, "stone/plaster", ["#c39a8a", "#b58b7b", "#d2ae9f", "#a07565"], above=.3, below=21.6, _about="the dressing rooms' rose paper") for r in sides((28.4, -50.2, 33.2, -13.4))],
           # the galleries and stairs
           m(["hall side", "hall side w", "hall north", "hall south", *names("hall arcade", "hall corner piers", "gallery beams")], ["#e0d8c6", "#cfc5b0", "#b5aa94", "#efe9dc"], _about="Echaillon stone"),
           c(["hall entablature", "hall eye"], "#d9c48e", accent="#c89b3c"),
           m(["giant pedestals", "small pedestals"], STONE), m(["small columns", "small columns shafts"], RED, _about="red marble"), m(["pavilion columns", "pavilion columns shafts"], STONE),
           m(["rotunda columns", "rotunda columns shafts"], ROSE), {"parts": names("wing "), "side": "in", "surface": "wall", "pattern": "stone/marble", "palette": ["#ddd2bd", "#cbbda3", "#b3a488", "#ebe3d3"]},
           m(names("composer", "ticket desks"), GREEN), c(names("chimney"), "#c9bb9b"),
           c(["lamp posts", "court gates", "bronze balustrade rails", "bronze balustrade balusters", "bronze balustrade plinths", "dance barre", "music stands", "music stand posts", *names("public stairs railing", "public stairs landing", "office stairs railing", "office stairs landing", "imperial stairs railing", "imperial stairs landing")], "#3f3626", accent="#6b5428"),
           m(["attic panels"], ["#cfa593", "#bf9080", "#ddbdae", "#a87a69"], _about="rose Jura marble panels"),
           {"parts": ["kind:moulding"], "side": "out", "pattern": "stone/plaster", "palette": STONE},
           {"side": "in", "surface": "wall", "within": [-33, 14.5, 33, 58.5], "above": L0, "pattern": "stone/marble", "palette": ["#ddd2bd", "#cbbda3", "#b3a488", "#ebe3d3"]},
           {"parts": ["loggia ceiling"], "surface": "ceiling", "pattern": "painted/garnier mosaic", "_about": "the loggia's mosaics"},
           {"side": "in", "surface": "ceiling", "pattern": "painted/sanssouci stucco", "scale": .55},
           {"side": "in", "pattern": "stone/plaster", "palette": ["#e6dcc6", "#d9cdb3", "#efe8d8", "#c9bb9c"]},
           {"surface": "wall", "below": 8.9, "pattern": "stone/ashlar fine", "palette": FIELD, "_about": "the ground storey's courses"},
           {"pattern": "stone/ashlar fine", "scale": 1.5, "palette": FIELD, "_about": "Lutetian limestone, its joints fine"}]}
paint.write()
write_json("assets/finishes/palais-garnier.json", fin)
index_add(("Architecture", "architecture/palais-garnier"), ("Finishes", "finishes/palais-garnier"))
