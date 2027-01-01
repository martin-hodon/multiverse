# SCHLOSS SANSSOUCI, Potsdam (Georg Wenzeslaus von Knobelsdorff for Frederick II, 1745-47; the bacchants by Friedrich Christian Glume; the
# interiors by Johann August Nahl and the Hoppenhaupts; the side wings by Ludwig Persius and Ferdinand von Arnim, 1840-42).
#
# MEASURED: Knobelsdorff's plan and elevations of 1744 (scaled on the palace's length): the garden front 78 m between the round
#   cabinets, windows 4.80 m apart, the oval hall, every room of the enfilade, the colonnade's quarter circles.
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/sanssouci.json): the outline with the side wings, the six
#   curved terrace walls 24.8 m apart, the stairs and side ramps, the trellised pavilions and arbours, the Great Fountain, the parterre.
# ESTIMATED from photographs: heights (the cornice 7.75 m over the terrace, the dome's top 15.2), the partitions of the later wings, the rooms' dress.
# SIMPLIFIED: the bacchants are four turns of two carved models (Glume's 36 all differ); the fruit and birds of the Voltaire room are
#   painted, not carved; the fields of the paintings are the engine's own pictures; the terraces' 168 niches are glazed doors on the wall.
# FRAME: +z the garden (south), +x east; y 0 the parterre, the palace on the upper terrace at T.
#     python3 code/tools/archgen/sanssouci.py
import os, re, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import ROOT, Doc, r4, write_json, index_add, tiles, split, wall_at, FLAT, ROUND, plant
from geom import area2
from neoclassical import Balusters
from statuary import statue, FACE_PZ, FACE_NZ, FACE_PX, FACE_NX
import sanssouci_carve as carve, sanssouci_paint as paint

D = Doc()
A = D.add
Q, PI = math.pi / 2, math.pi
SX = (1, -1)
rad = math.radians
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": [[r4(c) for c in p] for p in at], **kw}
prism = lambda pts, y, h, **kw: {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(pts)]}, "height": r4(h), "at": [[0, r4(y), 0, 0]], **kw}
cw = lambda pts: pts if area2(pts) < 0 else pts[::-1]
sweep = lambda paths, prof, y=0, closed=False, **kw: {"type": "sweep", "paths": [[[r4(p[0]), r4(y), r4(p[1])] for p in path] for path in paths], "profile": [[r4(u), r4(v)] for u, v in prof],
                                                     "closed": closed, "sharp": True, "step": 99, **kw}
bars = lambda w, h, **kw: {"type": "bars", "w": w, "h": h, **{k: [[([r4(c) for c in p] if isinstance(p, (list, tuple)) else r4(p)) for p in l] for l in v] if k in ("lines", "paths") else v for k, v in kw.items()}}
mirrored = lambda path: [(-x, z) for x, z in path[::-1]]                   # (the west half: its outline still walked with the open air on the right)
oval = lambda a, b, t, cz=0: (a * math.sin(rad(t)), cz + b * math.cos(rad(t)))
seg = lambda rise: {"profile": "segmental", "rise": rise}

names = lambda *heads: [n for n in D.build if any(n == h or n.startswith(h) for h in heads)]

# ---------------------------------------------------------------- THE NUMBERS
T = 19.8                                               # the upper terrace: 132 steps of 15 cm over the parterre
FL = T + .45                                           # the rooms' floor, three steps up
E0, E1 = T + 6.5, T + 7.75                             # the entablature
CL, CY, COVE = T + 6.55, FL + 5.35, .75                # the ceilings, the coves' foot
ZG, ZC, XE = 22.2, 6.9, 39.0                           # the garden front, the court front, the front's end
WT = .85                                               # the outer walls
HA, HB, HZ = 8.5, 5.9, 20.2                            # the oval hall, its outer half axes, its middle
CX, CZ, CR = 42.4, 14.6, 4.2                           # the round cabinets
WX = [11.1 + 4.8 * k for k in range(6)]                # the garden windows
CWX = [9.9 + 5.15 * k for k in range(5)]               # the court windows
SASH = {"tracery": {"style": "bars", "pane": .42, "bar": .05}}


def o(x, z, w, sill, top, head=ROUND, **kw):
    """an opening in the wall nearest the point (x, z)"""
    return {"_p": (x, z), "width": r4(w), "sill": r4(sill), "springing": r4(top), "head": head, **(SASH if kw.get("glass", True) else {}), **kw}


def enclosure(name, pts, t, y, h, ops, about=None, storey=0, **kw):
    """walls round the outline pts (walked with the open air on the right), each opening put in the face nearest it; `storey`: the height a second row stands from"""
    faces = {}
    for q in ops:
        x, z = q["_p"]
        best = None
        for i, a in enumerate(pts):
            b = pts[(i + 1) % len(pts)]
            L = math.dist(a, b)
            ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            s = (x - a[0]) * ux + (z - a[1]) * uz
            d = math.hypot(x - a[0] - ux * min(L, max(0, s)), z - a[1] - uz * min(L, max(0, s)))
            if best is None or d < best[0]: best = (d, i, s - L / 2)
        faces.setdefault(str(best[1]), []).append({"at": r4(best[2]), **{k: v for k, v in q.items() if k != "_p"}})
    rows = lambda v: [{"openings": v}] if not storey else [{"h": r4(storey), "openings": [q for q in v if q["sill"] < storey]},
                                                           {"openings": [{**q, "sill": r4(q["sill"] - storey), "springing": r4(q["springing"] - storey)} for q in v if q["sill"] >= storey]}]
    A(name, {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in pts]}, "thickness": t, "height": r4(h), "openings": [], "faces": {k: rows(v) for k, v in faces.items()},
             "interior": True, "courses": False, "at": [[0, r4(y), 0, 0]], **kw}, about)


# ---------------------------------------------------------------- THE GROUND: the hill, the six terraces
def head(x):
    """how far the curved terrace walls have come forward at x: an arc from the stair out to 48.9, then straight"""
    x = min(abs(x), 48.9)
    return 0 if x < 1.9 else 91 - math.sqrt(max(0, 91 ** 2 - (x - 1.9) ** 2)) + (x - 1.9) / 47 * (14.2 - (91 - math.sqrt(91 ** 2 - 47 ** 2)))


WZ = [46.4, 71.0, 96.5, 121.3, 146.6, 170.0]           # the terrace walls on the axis
XW, RISE = 79.0, 3.3
CURVE = [-XW, -64, *[-48.9 + 48.9 * k / 12 for k in range(12)], 0, *[48.9 * k / 12 for k in range(1, 13)], 64, XW]
curve = lambda z, d=0, xs=CURVE: [(x, z + d + head(x)) for x in xs]
level = lambda k: T - RISE * k                          # the ground behind wall k (6: the parterre)
NB = -37.0


def terrace(name, z0, z1, y, about=None):
    """solid ground from the line z0(x) to the wall's face z1(x), its top at y: a mesh in strips, each as wide as the curve's step"""
    V, F, n = [], [], len(CURVE)
    for x in CURVE:
        for z in (z0(x), z1(x)):
            for h in (y, -.2): V += [r4(x), r4(h), r4(z)]                     # (0 back top, 1 back foot, 2 front top, 3 front foot)
    q = lambda a, b, c, d: F.extend((a, b, c, a, c, d))
    for i in range(0, 4 * (n - 1), 4):
        j = i + 4
        q(i, i + 2, j + 2, j); q(i + 1, j + 1, j + 3, i + 3); q(i + 2, i + 3, j + 3, j + 2); q(i, j, j + 1, i + 1)
    e = 4 * (n - 1)
    q(0, 1, 3, 2); q(e, e + 2, e + 3, e + 1)
    A(name, {"type": "mesh", "verts": V, "faces": F, "walked": True}, about)


D.slabs("palace ground", split([(-92, NB, 92, 30)], 24) + [(79, 30, 92, 36.3), (-92, 30, -79, 36.3)], -.2, h=T + .2, walked=True, about="the upper terrace, gravelled: the palace stands on it, set back from its edge")
terrace("palace terrace", lambda x: 30, lambda x: WZ[0] + head(x), T)
for k in range(1, 6):
    terrace(f"terrace {k}", lambda x: WZ[k - 1] + head(x), lambda x: WZ[k] + head(x), level(k), "the five vineyard terraces under it, each curved in toward the middle to hold the sun" if k == 1 else None)
CELL, X0, Z0, NX, NZ = 4.0, -140.0, -100.0, 71, 76


def ground(x, z):
    side = T if z < 36 else max(0, T - RISE - (z - 60.5) / 24.72 * RISE) if z > 60.5 else T - (z - 36) / 24.5 * RISE
    fall = lambda d: max(0, 1 - max(0, d) / 46) ** 1.3
    return min(side, T) * fall(abs(x) - 93) * fall(NB - 1 - z)


hole = lambda x, z: (abs(x) < 78 and z > NB + 1) or (abs(x) < 91 and NB + 1 < z < 29)
A("hill", {"type": "terrain", "origin": [X0, Z0], "cell": CELL, "scale": .1, "base": -.3, "bottom": False, "walked": True,
           "heights": [" ".join("-" if hole(X0 + i * CELL, Z0 + j * CELL) else str(round(10 * ground(X0 + i * CELL, Z0 + j * CELL)) - 1) for i in range(NX)) for j in range(NZ)]},
  "the hill falling away behind and beside, wooded")
RL = 148.0
A("side ramps", {"type": "prism", "plan": {"rect": [4.6, RL]}, "height": r4((T + 0) / 2 + .3), "slope": [0, r4(-T / RL)], "at": [[s * 81.2, -.3, 36 + RL / 2, 0] for s in SX], "walked": True}, "the ramps up either side of the terraces")

# the walls' dress: trellised vines between glazed niches where figs and vines stand, the coping, the clipped yews
NICHE = [7.6 + 4.6 * k for k in range(16)]
on_wall = lambda x, z0, d: (x, z0 + head(x) + d * math.cos(math.atan((head(abs(x) + .3) - head(abs(x) - .3)) / .6)), math.atan((head(abs(x) - .3) - head(abs(x) + .3)) / .6) * (1 if x > 0 else -1))
place = lambda xs, d, y, zs=range(6): [[x_, level(k + 1) + y, z_, a_] for k in zs for x in xs for s in SX for x_, z_, a_ in [on_wall(s * x, WZ[k], d)]]
A("niche glass", box(1.9, .1, 2.6, place(NICHE, .03, .05)), "the niches in the terrace walls, 168 in all: figs and vines behind glazed doors")
A("niche frames", {**bars(.09, .1, paths=[[(-1, .02, .1), (-1, 2.7, .1), (1, 2.7, .1), (1, .02, .1)]], lines=[(x, .05, .1, x, 2.68, .1) for x in (-.5, 0, .5)] + [(-1, y, .1, 1, y, .1) for y in (.75, 1.4, 2.05)]),
                   "at": [[r4(c) for c in p] for p in place(NICHE, 0, 0)]}, "their green iron frames")
A("vine trellis", box(2.35, .16, 2.75, place([x + 2.3 for x in NICHE[:-1]] + [4.9], .05, .1)), "vines on trellis between them")
COPE = [(-.35, -.02), (.12, -.02), (.12, .14), (-.35, .14)]
A("terrace copings", {"type": "sweep", "sharp": True, "step": 99, "kind": "moulding", "profile": COPE, "paths": [[[r4(x), r4(level(k)), r4(z)] for x, z in c] for k in range(6)
                      for c in (curve(WZ[k], 0, [x for x in CURVE if x < -2] + [-2.1]), curve(WZ[k], 0, [2.1] + [x for x in CURVE if x > 2]))]}, "the walls' copings")
YEW = [(x_, level(k) - .02, z_) for k in range(6) for x in [5.3 + 4.6 * i for i in range(16)] for s in SX for x_, z_, _ in [on_wall(s * x, WZ[k], -2.2)]]
A("yews", {"type": "loft", "axis": "y", "sides": 8, "at": [[r4(c) for c in p] + [0] for p in YEW], "sections": [{"s": 0, "a": .62, "b": .62}, {"s": .5, "a": .66, "b": .66}, {"s": 2.0, "a": .05, "b": .05}]}, "clipped yews along every terrace's edge")
bed = lambda k, s: curve(WZ[k], -1.3, [s * x for x in (4.2, 12, 20, 28, 36, 44, 48.9, 64, 77.5)]) + curve(WZ[k], -5.6 if k == 0 else -14.5, [s * x for x in (4.2, 12, 20, 28, 36, 44, 48.9, 64, 77.5)])[::-1]
for k in range(6):
    for s in SX: A(f"terrace lawn {k + 1}{'e' if s > 0 else 'w'}", prism(bed(k, s), level(k) - .1, .14))

# THE GREAT STAIR: six flights of 22 steps, each 3.8 m wide at its head and spreading to 13 at its foot
NS, TREAD, RISER = 22, .37, .15
half = lambda d: 1.9 + 4.6 * (d / (NS * TREAD)) ** 2.2
V, F = [], []
for i in range(NS):
    d0, d1, y = i * TREAD, (i + 1) * TREAD, RISE - RISER * i - .0
    n = len(V) // 3
    w0, w1 = half(d0), half(d1)
    for h in (y, -.1):
        for x, z in ((-w0, d0 if i else -.3), (w0, d0 if i else -.3), (w1, d1), (-w1, d1)): V += [r4(x), r4(h), r4(z)]
    F += [n + c for c in (0, 2, 1, 0, 3, 2, 3, 7, 6, 3, 6, 2, 0, 4, 7, 0, 7, 3, 1, 2, 6, 1, 6, 5, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4)]
A("great stair", {"type": "mesh", "verts": V, "faces": F, "walked": True, "at": [[0, r4(level(k + 1)), WZ[k], 0] for k in range(6)]}, "the middle stairway: 132 steps in six flights, spreading as they come down")
A("stair cheeks", {**bars(.42, .5, paths=[[(s * (half(d) + .2), RISE - d / TREAD * RISER + .12, d) for d in [NS * TREAD * k / 8 for k in range(9)]] for s in SX]), "kind": "moulding",
                   "at": [[0, r4(level(k + 1)), WZ[k], 0] for k in range(6)]}, "its low stone cheeks")

# ---------------------------------------------------------------- THE PALACE'S OUTLINE: two halves either side of the oval hall
cab = lambda phi, r=CR: (CX + r * math.sin(rad(phi)), CZ + r * math.cos(rad(phi)))
CABV = [-25.4, -5, 25, 41.5, 58, 75, 105, 122, 139, 155, 185, 211]
EAST = [(7.65, ZG), (XE, ZG), *[cab(f) for f in CABV], (40.2, 7.9), (40.2, -2.2), (32.9, -2.2), (32.9, ZC), (7.65, ZC)]
HT = [8.5, 22.3, 40.5, 55.5, 70.2, 79, 101, 120, 140, 158, 172]
HALL = [oval(HA, HB, t, HZ) for t in [-t for t in HT[::-1]] + HT]
WIN, SPR = 1.95, FL - T + 4.25                         # a garden window, its springing over the terrace
KEY = {"band": .24, "depth": .1, "keystone": True, "head": False, "sill": False}
body = [*[o(x, ZG, WIN, .45, SPR, surround=KEY) for x in WX], *[o(x, ZC, 1.8, .85, SPR - .1, surround=KEY) for x in CWX], *[o(*cab(f), 1.6, .45, SPR, surround=KEY) for f in (10, 90, 172)],
        *[o(32.9, z, 1.7, .85, SPR - .1, surround=KEY) for z in (.3, 4.4)], o(36.55, -2.2, 2.2, .45, 4.0, glass=False, surround=KEY),
        o(40.2, 1.6, 1.2, .45, 2.75, FLAT, glass=False), o(7.65, HZ, 1.3, .45, 3.2, FLAT, glass=False), o(7.65, 9.2, 1.2, .45, 3.05, FLAT, glass=False)]
flip = lambda ops: [{**q, "_p": (-q["_p"][0], q["_p"][1])} for q in ops]
for nm, pts, ops, about in (("east", EAST, body, "the king's half: audience room, concert room, study and bedroom, the library in the round cabinet, the little gallery along the court"),
                            ("west", mirrored(EAST), flip(body), "the guests' half: five rooms, the Voltaire room the fourth, the servants' corridor along the court")):
    enclosure(f"{nm} walls", pts, WT, T, E1 - T, ops, about)
enclosure("hall walls", HALL, 1.0, T, 9.3, [*[o(*oval(HA, HB, t, HZ), WIN, .45, SPR, surround=KEY) for t in (0, -31.4, 31.4)],
                                            *[o(s * HA, HZ, 1.3, .45, 3.2, FLAT, glass=False) for s in SX], o(0, HZ - HB, 1.7, .45, 3.75, ROUND, glass=False)], "the oval hall, half of it standing out of the garden front")
NF = 4.4
A("vestibule front", {"type": "wall", "width": 15.0, "height": r4(E1 - T), "thickness": .85, "glass": False, "at": [[0, T, NF, r4(PI)]],
                      "tiers": [{"openings": [{"at": x, "width": 1.9, "sill": .45, "springing": r4(SPR - .5), "head": ROUND, "surround": KEY, **({**SASH, "glass": True} if x else {})} for x in (-4.1, 0, 4.1)]}]}, "the court front's middle: three arched doors")
A("vestibule sides", box(.9, ZC - NF - .85 + .4, E1 - T, [[s * 7.05, T, (ZC + NF + .85 + .4) / 2, 0] for s in SX]))
A("vestibule air", {"type": "interior", "plan": {"rect": [15.2, 10.4]}, "height": 7, "at": [[0, T, 9.9, 0]]})
A("vestibule back", {"type": "wall", "width": 15.6, "height": r4(CL - T), "thickness": .6, "glass": False, "at": [wall_at(0, T, 14.35, PI, .6)],
                     "tiers": [{"openings": [{"at": 0, "width": 1.7, "sill": .45, "springing": 3.75, "head": ROUND, "surround": KEY}]}]}, "the wall to the Marble Hall, its one door on the axis")

# floors, the ceilings' slabs, the roof's flat edge
IN = [(8.0, ZG - .4), (XE - .25, ZG - .4), *[cab(f, CR - .4) for f in CABV], (39.8, 7.9), (39.8, -1.8), (33.3, -1.8), (33.3, ZC + .4), (8.0, ZC + .4)]
for nm, p in (("east", IN), ("west", mirrored(IN))):
    A(f"{nm} floor", prism(p, T - .3, FL - T + .3, walked=True), "the rooms' floors of patterned parquet" if nm == "east" else None)
    A(f"{nm} ceiling", prism(p, CL, .25, flatRoof=True))
    A(f"{nm} roof deck", prism(p, E1 - .3, .32, flatRoof=True))
A("hall floor", prism([oval(HA - .4, HB - .4, t, HZ) for t in range(0, 360, 10)], T - .3, FL - T + .3, walked=True), "the Marble Hall's floor: an oval of inlaid marbles, vines and flowers in its fields")
A("vestibule floor", box(15.2, 9.8, FL - T + .3, [[0, T - .3, 9.35, 0]], walked=True))
A("thresholds", box(1.7, .8, .3, [[0, FL - .3, 14.6, 0]], walked=True))
A("side thresholds", box(1.2, 1.3, .3, [[s * 8.0, FL - .3, z, Q] for s in SX for z in (HZ, 9.2)], walked=True))
A("vestibule ceiling", box(15.3, 9.7, E1 - CL + .02, [[0, CL, 9.4, 0]], flatRoof=True), "the vestibule's ceiling, gilt genii on it")
A("wing doors' sills", box(1.2, 1.3, .3, [[s * 40.2, FL - .3, 1.6, Q] for s in SX], walked=True))

# ---------------------------------------------------------------- INSIDE: the partitions
Y1 = CL - T - .45 + .02


def pwall(name, line, a, b, t, doors, about=None, both_sides=True, arch=False):
    """a partition along the line x = c or z = c ("x", c) from a to b, its doors (where along, width, height), and its mirror image in the other half"""
    ax, c = line
    at = []
    for s in (SX if both_sides is True else (both_sides,)):
        at.append((s, wall_at(s * c, FL - .02, (a + b) / 2, -Q, t) if ax == "x" else wall_at(s * (a + b) / 2, FL - .02, c, 0 if s > 0 else PI, t)))
    for s, p in at:
        A(f"{name}{'' if s == at[0][0] else ' west'}", {"type": "wall", "width": r4(b - a), "height": r4(Y1), "thickness": t, "glass": False, "at": [p],
          "tiers": [{"openings": [{"at": r4(u - (a + b) / 2), "width": w, "sill": 0, "springing": h, "head": ROUND if arch else FLAT, "surround": {"head": False, "band": .16, "depth": .05}} for u, w, h in doors]}]}, about if s == at[0][0] else None)


ED = (20.3, 1.25, 2.7)                                 # a door of the enfilade, by the windows
SP, ZN, ZS = 10.85, ZC + WT, ZG - WT                   # the spine wall; the court wall's and the garden wall's inner faces
XI = 7.65 + WT                                         # the first rooms' inner wall
pwall("spine wall", ("z", SP), XI - .1, 39.5, .3, [(11.0, 1.0, 2.4), (30.5, 1.0, 2.4), (36.9, 1.0, 2.4)], "the wall between the rooms and the gallery along the court", 1)
A("spine wall west", {"type": "wall", "width": r4(39.5 - XI + .1), "height": r4(Y1), "thickness": .3, "glass": False, "at": [wall_at(-(39.5 + XI - .1) / 2, FL - .02, SP, PI, .3)],
                      "tiers": [{"openings": [{"at": r4(u - (39.5 + XI - .1) / 2), "width": w, "sill": 0, "springing": h, "head": FLAT, "surround": {"head": False, "band": .12, "depth": .04}} for u, w, h in ((9.3, .8, 2.1), (16.0, .8, 2.1), (23.9, .8, 2.1), (36.9, 1.0, 2.4))]}]})
EASTX, WESTX = [13.15, 23.65], [14.75, 22.55, 32.15]
for s, xs in ((1, EASTX), (-1, WESTX)):
    for k, x in enumerate(xs): pwall(f"{'king' if s > 0 else 'guest'} wall {k + 1}", ("x", x), SP + .1, ZS + .1, .3, [ED], "the enfilade: the doors stand in line by the windows" if s > 0 and k == 0 else None, s)
pwall("gallery end", ("x", 33.45), ZN - .1, SP - .1, .3, [(9.2, 1.2, 2.6)], "the end of the little gallery")
pwall("lobby wall", ("z", 5.0), 33.7, 39.4, .3, [(36.55, 1.4, 2.6)], "the lobbies at the colonnades' feet")
pwall("passage wall", ("z", 13.45), 33.3, 39.6, .3, [(34.35, .95, 2.4)], "the narrow passage to the round cabinet")
pwall("passage end", ("x", 33.45), SP + .1, 13.4, .3, [])
# the round cabinets' inner wall: five faces of the circle, the door from the passage in one
CI = CR - WT + .28
for k, f in enumerate((229, 253, 277, 301, 325)):
    w = 2 * CI * math.sin(rad(12.2))
    A(f"cabinet wall {k + 1}", {"type": "wall", "width": r4(w), "height": r4(Y1), "thickness": .3, "glass": False,
                                "at": [wall_at(s * cab(f, CI)[0], FL - .02, cab(f, CI)[1], s * rad(f), .3) for s in SX],
                                "tiers": [{"openings": [{"at": 0, "width": .95, "sill": 0, "springing": 2.4, "head": FLAT}] if k == 0 else []}]}, "the round library: cedar and gilt bronze" if k == 0 else None)
FILL = lambda name, rects, about=None: [A(f"{name} {i + 1}", box(abs(c - a), e - b, Y1, [[(a + c) / 2, FL - .02, (b + e) / 2, 0]]), about if i == 0 else None) for i, (a, b, c, e) in enumerate(rects)]
FILL("cupboards", [r for s in SX for r in ((s * 38.3, 13.55, s * 39.6, 21.5),)], "the thickness of the walls beside the round cabinets")
# the guests' bed alcoves: a wall with a wide opening, a closet each side with its door to the servants' corridor
for k, (a, b) in enumerate(((XI, 14.6), (14.9, 22.4), (22.7, 32.0))):
    m = (a + b) / 2
    pwall(f"alcove wall {k + 1}", ("z", 14.0), a - .1, b + .1, .2, [(m, 2.6, 3.4)], "the guest rooms' bed alcoves, a closet beside each" if k == 0 else None, -1, arch=True)
    for e, sd in ((m - 1.55, "a"), (m + 1.55, "b")): pwall(f"alcove side {k + 1}{sd}", ("x", e), SP + .1, 13.95, .2, [(12.2, .8, 2.1)], None, -1)
FILL("voltaire alcove", [(-33.85, 13.55, -34.7, 15.4), (-37.1, 13.55, -38.35, 15.4)], "the Voltaire room's alcove")
A("voltaire alcove head", box(2.5, 1.85, Y1 - 3.5, [[-35.9, FL + 3.48, 14.475, 0]]))
A("voltaire lobby head", box(1.6, 1.85, Y1 - 2.7, [[-33.05, FL + 2.68, 14.475, 0]]))

# coved ceilings, cornices
ROOMS = {"audience": (XI, 11.0, 13.0, ZS), "concert": (13.3, 11.0, 23.5, ZS), "study": (23.8, 11.0, 33.3, ZS), "alcove": (33.6, 13.6, 38.3, ZS), "gallery": (XI, ZN, 33.3, 10.7),
         "guest 1": (-14.6, 14.1, -XI, ZS), "guest 2": (-22.4, 14.1, -14.9, ZS), "guest 3": (-32.0, 14.1, -22.7, ZS), "voltaire": (-38.3, 15.4, -32.3, ZS), "corridor": (-33.3, ZN, -XI, 10.7)}
rect = lambda r: [(r[0], r[3]), (r[2], r[3]), (r[2], r[1]), (r[0], r[1])]
quarter = [(-COVE * (1 - math.cos(k * Q / 6)), CY + (CL - CY) * math.sin(k * Q / 6)) for k in range(7)]
CORN = [(0, -.3), (-.05, -.3), (-.07, -.16), (-.2, -.07), (-.22, .02), (0, .02)]
grand = [rect(r) for r in ROOMS.values()] + [[(-7.65, 14.05), (7.65, 14.05), (7.65, NF + .85), (-7.65, NF + .85)]]
round_ = [[cab(f, CR - WT + .02) if s > 0 else (-cab(-f, CR - WT + .02)[0], cab(-f, CR - WT + .02)[1]) for f in range(0, 360, 12)] for s in SX]
A("room coves", sweep(grand, quarter + [(0, CL)], closed=True, inside=True), "coves from the cornice up to the ceiling")
A("cabinet coves", sweep(round_, quarter + [(0, CL)], closed=True, inside=True))
A("room cornices", sweep(grand + round_, CORN, CY, True, kind="moulding", inside=True), "the rooms' gilt cornices")

# ---------------------------------------------------------------- THE MARBLE HALL
ring = lambda a, b, n=72: [oval(a, b, 360 * k / n, HZ) for k in range(n)]
PT = [t + d for t in (16.5, 53, 127, 163) for t in (t, -t) for d in (-3.6, 3.6)]
CB = FL + .5
A("hall plinths", box(2.0, 1.0, .5, [[*[oval(6.75, 4.2, t, HZ)[0]], FL, oval(6.75, 4.2, t, HZ)[1], math.atan2(math.sin(rad(t)) / 7, math.cos(rad(t)) / 4.4)] for t in (16.5, 53, 127, 163) for t in (t, -t)]), "eight pairs of Corinthian columns of white Carrara marble round the oval")
CH = E0 + .15 - CB
A("hall columns", {"type": "colonnade", "order": "corinthian", "count": 1, "spacing": 1, "columnR": .31, "height": r4(CH), "sides": 24, "at": [[r4(oval(6.72, 4.17, t, HZ)[0]), r4(CB), r4(oval(6.72, 4.17, t, HZ)[1]), 0] for t in PT]}, "their capitals gilt")
SPD = T + 8.05
A("hall entablature", sweep([ring(7.62, 5.02)], [(0, E0 + .15 - 0), (-1.3, E0 + .15), (-1.3, E0 + .5), (-1.24, E0 + .52), (-1.24, E0 + .95), (-1.36, E0 + 1.02), (-1.6, E0 + 1.2), (-1.66, SPD), (0, SPD)], closed=True, kind="moulding", inside=True), "the entablature they carry, the dome springing from it")
A("hall modillions", box(.12, .2, .12, [[*[oval(6.12, 3.52, t, HZ)[0]], E0 + 1.02, oval(6.12, 3.52, t, HZ)[1], math.atan2(math.sin(rad(t)) / 6.1, math.cos(rad(t)) / 3.5)] for t in range(0, 360, 6)], kind="moulding"))


def oval_dome(name, a, b, y, rise, eye, t, about, n=48, m=12, **kw):
    """an oval dome as a mesh (its placement its own middle, so that its pattern turns round it): half axes a, b; the eye a share of them"""
    V, F = [], []
    top = math.acos(eye)
    for da, sg in ((0, 1), (t, -1)):
        for j in range(m + 1):
            q = top * j / m
            for k in range(n):
                g = 2 * PI * k / n
                V += [r4((a - da) * math.cos(q) * math.sin(g)), r4((rise - da) * math.sin(q)), r4((b - da) * math.cos(q) * math.cos(g))]
    N = n * (m + 1)
    for base, turn in ((0, 1), (N, -1)):
        for j in range(m):
            for k in range(n):
                p, q, r, s = base + j * n + k, base + j * n + (k + 1) % n, base + (j + 1) * n + (k + 1) % n, base + (j + 1) * n + k
                F += [p, q, r, p, r, s] if turn > 0 else [p, r, q, p, s, r]
    for j, turn in ((0, -1), (m, 1)):
        for k in range(n):
            p, q, r, s = j * n + k, j * n + (k + 1) % n, N + j * n + (k + 1) % n, N + j * n + k
            F += [p, q, r, p, r, s] if turn > 0 else [p, r, q, p, s, r]
    A(name, {"type": "mesh", "verts": V, "faces": F, "kind": "dome", "at": [[0, r4(y), HZ, 0]], **kw}, about)


DA, DB = 7.1, 5.0                                      # the green dome
oval_dome("hall dome", 6.25, 3.75, SPD - .02, 5.3, .22, .12, "the hall's inner dome, coffered in gilt stucco round its eye")
oval_dome("dome", DA, DB, T + 9.3, 4.75, .32, .14, "the dome over it, in copper gone green")
A("dome ribs", {**bars(.16, .12, caps=False, paths=[[(DA * math.cos(q) * math.sin(g), 4.75 * math.sin(q) + .02, DB * math.cos(q) * math.cos(g)) for q in [math.acos(.34) * j / 10 for j in range(11)]] for g in [2 * PI * (k + .5) / 16 for k in range(16)]]),
                "at": [[0, r4(T + 9.3), HZ, 0]]}, "its standing ribs")
A("hall attic top", sweep([ring((8.4 + 6.9) / 2, (5.8 + 4.8) / 2)], [(-.95, 9.1), (.75, 9.1), (.75, 9.34), (-.95, 9.34)], T, True), "the attic's flat top, the figures standing round it")
A("eye shaft", sweep([ring(1.32, .8, 32)], [(0, SPD + 5.0), (.16, SPD + 5.0), (.16, T + 14.7), (0, T + 14.7)], closed=True), "the eye's shaft from the hall's dome up through the green one")
CAGE = T + 9.3 + 4.75 * math.sqrt(1 - .32 ** 2)
A("dome crown", sweep([ring(DA * .32, DB * .32, 32)], [(-.5, CAGE - .15), (.16, CAGE - .15), (.16, CAGE + .12), (-.5, CAGE + .12)], closed=True, kind="moulding"), "the stone crown round the eye")
crown = Balusters(h=1.0, every=.28, post=.13, rail=(.32, .16), plinth=(.32, .14))
cr = [oval(DA * .31, DB * .31, 15 * k, HZ) for k in range(24)]
for a, b in zip(cr, cr[1:] + cr[:1]): crown.run(a, b, CAGE + .1)
for k, v in crown.parts("dome crown balustrade").items(): A(k, v)
A("eye glass", prism([oval(1.7, 1.2, t, HZ) for t in range(0, 360, 15)], CAGE + .1, .12), "the eye, glazed")
A("hall upper air", {"type": "interior", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(ring(7.6, 5.0, 36))]}, "height": 6.6, "at": [[0, r4(T + 7), 0, 0]]})

# ---------------------------------------------------------------- THE FRONTS: herms, orders, entablature, balustrade
GARDEN = [(7.9, ZG), (XE, ZG), *[cab(f) for f in CABV], (40.2, 7.9), (40.2, -2.2), (32.9, -2.2), (32.9, ZC), (7.5, ZC)]
BOW = [oval(HA, HB, t, HZ) for t in (-HT[4], -HT[3], -HT[2], -HT[1], -HT[0], *HT[:5])]
RIS = [(7.5, ZC), (7.5, NF), (-7.5, NF), (-7.5, ZC)]
G2, C2 = GARDEN[:12], GARDEN[11:]
FRONTS = [G2, BOW, mirrored(G2)]
BACKS = [C2, mirrored(C2), RIS]
STEP = [(-.05, -.02), (1.25, -.02), (1.25, .15), (.85, .15), (.85, .3), (.45, .3), (.45, .45), (-.05, .45)]
A("garden steps", sweep([G2, BOW, mirrored(G2)], STEP, T, walked=True), "three steps along the whole front: the rooms open straight on to the terrace")
A("court steps", sweep([RIS], STEP, T, walked=True))
ENT = [(-.02, 0), (.1, 0), (.1, .22), (.15, .24), (.15, .44), (.2, .5), (.12, .53), (.12, .86), (.2, .92), (.34, 1.0), (.34, 1.05), (.58, 1.07), (.62, 1.2), (.68, 1.25), (-.02, 1.27)]
OUT = .5
over = lambda prof: [(u + (OUT if u > 0 else 0), v) for u, v in prof]
A("entablature", sweep(FRONTS, over(ENT), E0, kind="moulding"), "the entablature round the palace: architrave, frieze, the spreading cornice")
A("court entablature", sweep(BACKS, ENT, E0, kind="moulding"))
CUT = [(-.02, 1.27), (.69, 1.25), (.69, 1.28), (-.02, 1.31)]
A("copper cornice tops", sweep(FRONTS, over(CUT), E0), "its top weathered in green copper")
A("copper cornice tops 2", sweep(BACKS, CUT, E0))
A("base moulding", sweep([[(40.2, -2.2), (37.9, -2.2)], [(35.2, -2.2), (32.9, -2.2), (32.9, ZC), (7.5, ZC)], [(-7.5, ZC), (-32.9, ZC), (-32.9, -2.2), (-35.2, -2.2)], [(-37.9, -2.2), (-40.2, -2.2)]], [(-.02, 0), (.12, 0), (.12, .7), (.05, .78), (-.02, .78)], T, kind="moulding"))

# THE BACCHANTS: eighteen pairs of herms between the windows
bow_yaw = lambda t: math.atan2(math.sin(rad(t)) / HA, math.cos(rad(t)) / HB)
PAIRS = [(s * (8.7 + 4.8 * k + (.35 if k == 0 else 0)), ZG, 0.0) for s in SX for k in range(7)] + [(*oval(HA, HB, t, HZ), bow_yaw(t)) for t in (-15.8, 15.8, -47.5, 47.5)]
off = lambda p, u, v, y, turn=0.0: [r4(p[0] + u * math.cos(p[2]) + v * math.sin(p[2])), r4(y), r4(p[1] - u * math.sin(p[2]) + v * math.cos(p[2])), r4(p[2] + turn)]
HW, HF = .56, T + 3.35                                 # half the space between a pair, the figures' loins
A("herm plinths", box(2.1, .62, .95, [off(p, 0, .3, T + .02) for p in PAIRS], kind="moulding"), "the herms' plinths")
A("herm shafts", {"type": "loft", "axis": "y", "sides": 8, "at": [off(p, s * HW, .3, T + .95) for p in PAIRS for s in SX],
                  "sections": [{"s": 0, "a": .23, "b": .2, "n": 9}, {"s": 2.0, "a": .32, "b": .26, "n": 9}, {"s": 2.1, "a": .36, "b": .3, "n": 9}, {"s": 2.62, "a": .3, "b": .26, "n": 5}]}, "tapering shafts from which the figures grow")
for nm, fem, s in (("bacchants", False, -1), ("bacchantes", True, 1)):
    A(nm, {**carve.part(*carve.bacchant(fem)), "kind": "moulding", "at": [off(p, s * HW * (1 if i % 2 else -1), .3, HF, s * .18 * (1 if i % 2 else -1)) for i, p in enumerate(PAIRS)]},
      "Glume's bacchants and bacchantes, laughing, hung with vine, an arm up under the entablature: 36 figures bearing the garden front" if not fem else None)

# the inscription over the middle window, in gilt bronze
LET = {"S": "24-04 04-02 02-22 22-20 20-00", "A": "00-14 14-20 .51-1.51", "N": "00-04 04-20 20-24", "O": "00-04 04-24 24-20 20-00", "U": "04-00 00-20 20-24", "C": "24-04 04-00 00-20", "I": "10-14", ",": "10-.5-1", ".": "10-1.2"}
pen = {"A": [((0, 0), (1, 4)), ((1, 4), (2, 0)), ((.4, 1.5), (1.6, 1.5))], ",": [((1, .4), (.7, -.8))], ".": [((.8, .1), (1.2, .1))]}
stroke = lambda s: [tuple((float(q[0]), float(q[1])) for q in st.split("-")) for st in s.split()]
TXT, lh, adv = "SANS, SOUCI.", .36, .47
lines = []
for i, ch in enumerate(TXT):
    x0 = (i - len(TXT) / 2 + .25) * adv
    for (a, b), (c, d) in pen.get(ch) or stroke(LET.get(ch, "")):
        e = []
        for u, v in ((a, b), (c, d)):
            x = x0 + u * .12
            e += [x, E0 + .53 + v * lh / 4, HZ + (HB + .12 + OUT) * math.sqrt(1 - (x / (HA + .12 + OUT)) ** 2)]
        lines.append(e)
A("inscription", bars(.055, .09, caps=True, lines=lines), "SANS, SOUCI. -- without care, with the comma and the stop the king would have")

# the court front: Corinthian pilasters in pairs, columns at the doors
PL = E0 - T - .8
pil = [(s * (12.475 + 5.15 * k + d), ZC, PI) for s in SX for k in range(4) for d in (-.5, .5)] + [(s * (31.9 + d), ZC, PI) for s in SX for d in (-.3, .55)] + [(s * 32.9, z, -s * Q) for s in SX for z in (-1.6, 2.35, 6.3)] + [(s * (36.55 + d), -2.2, PI) for s in SX for d in (-3.2, -1.75, 1.75, 3.2)]
A("court pilasters", box(.62, .2, PL - .75, [off(p, 0, .08, T + .8) for p in pil], kind="moulding"), "the court front's pilasters, in pairs between its windows")
A("court pilaster capitals", {"type": "loft", "axis": "y", "sides": 12, "kind": "moulding", "at": [off(p, 0, .08, E0 - .77) for p in pil], "sections": [{"s": 0, "a": .31, "b": .1, "n": 6}, {"s": .1, "a": .36, "b": .15, "n": 6}, {"s": .3, "a": .33, "b": .13, "n": 5}, {"s": .62, "a": .44, "b": .24, "n": 6}, {"s": .77, "a": .44, "b": .24, "n": 9}]})
COLS = [(s * x, NF - .55) for s in SX for x in (1.62, 2.48, 5.75, 6.6)]
column = lambda pts, y, h, r=.34, **kw: {"type": "colonnade", "order": "corinthian", "count": 1, "spacing": 1, "columnR": r, "height": r4(h), "sides": 20, "at": [[r4(x), r4(y), r4(z), 0] for x, z in pts], **kw}
A("court column plinths", box(1.7, .95, .85, [[s * x, T + .0, NF - .5, 0] for s in SX for x in (2.05, 6.18)], kind="moulding"))
A("court columns", column(COLS, T + .85, E0 - T - .85, .31), "pairs of Corinthian columns either side of the three doors")
A("court column entablature", box(1.95, .95, E1 - E0, [[s * x, E0, NF - .5, 0] for s in SX for x in (2.05, 6.18)], kind="moulding"))

# carved shells and leaves over the arched windows, the rocaille on the cabinets' piers
crest = {"type": "loft", "axis": "y", "sides": 12, "smooth": 3, "kind": "moulding", "sections": [{"s": 0, "a": .12, "b": .08}, {"s": .14, "a": .3, "b": .17}, {"s": .3, "a": .2, "b": .14}, {"s": .46, "a": .4, "b": .2}, {"s": .64, "a": .3, "b": .2}, {"s": .8, "a": .06, "b": .08}]}
WALLS = [(s * x, ZG, 0.0) for s in SX for x in WX] + [(*oval(HA, HB, t, HZ), bow_yaw(t)) for t in (-31.4, 31.4)] + [(s * cab(f)[0], cab(f)[1], s * rad(f)) for s in SX for f in (10, 90, 170)] + [(s * x, ZC, PI) for s in SX for x in CWX] + [(x, NF, PI) for x in (-4.1, 0, 4.1)]
A("window crests", {**crest, "at": [off(p, 0, .1, T + 5.62) for p in WALLS]}, "shells and masks carved over the windows' keystones")
PIERS = [(s * cab(f, CR)[0], cab(f, CR)[1], s * rad(f)) for s in SX for f in (50, 130)]
A("cabinet panels", {**bars(.09, .08, closed=True, paths=[[(a * .52, b, .05) for a, b in ((-1, 1.4), (-1, 5.0), (-.6, 5.5), (0, 5.7), (.6, 5.5), (1, 5.0), (1, 1.4), (.5, 1.1), (-.5, 1.1))]]), "kind": "moulding", "at": [off(p, 0, -.06, T) for p in PIERS]}, "rocaille panels on the round cabinets")
A("cabinet trophies", {**crest, "at": [off(p, 0, .06, T + y) for p in PIERS for y in (2.2, 3.4, 4.5)]})

# the balustrade, its piers and vases, the attic round the hall
bal = Balusters(h=1.15, every=.36, post=.17, rail=(.36, .17), plinth=(.38, .2))
TOP = [(8.2, ZG - .1), (XE - .05, ZG - .1), *[cab(f, CR - .1) for f in CABV], (40.1, 7.9), (40.1, -2.1), (33.0, -2.1), (33.0, ZC + .1), (7.4, ZC + .1)]
for path in (TOP, mirrored(TOP)):
    for a, b in zip(path, path[1:]): bal.run(a, b, E1)
PIER = [(p[0], p[1] - .1 if p[2] == 0 else p[1], p[2]) for p in PAIRS[:14]] + [(s * x, z, 0) for s in SX for x, z in [cab(f, CR - .1) for f in (0, 50, 90, 130, 180)] + [(40.1, -2.1), (33.0, -2.1), (33.0, 2.4), (33.0, ZC + .1)] + [(12.475 + 5.15 * k, ZC + .1) for k in range(4)]]
A("balustrade piers", box(.7, .6, 1.25, [[p[0], E1, p[1], p[2]] for p in PIER], kind="moulding"), "the balustrade's piers")
VASE = {"type": "loft", "axis": "y", "sides": 12, "smooth": 2, "kind": "moulding", "sections": [{"s": 0, "a": .24, "b": .24, "n": 6}, {"s": .12, "a": .1, "b": .1}, {"s": .3, "a": .26, "b": .26}, {"s": .62, "a": .36, "b": .36}, {"s": .72, "a": .24, "b": .24}, {"s": .86, "a": .3, "b": .3}, {"s": 1.02, "a": .2, "b": .2}, {"s": 1.3, "a": .02, "b": .02}]}
VASES = [[p[0], E1 + 1.25, p[1], 0] for i, p in enumerate(PIER)]
A("hall attic cornice", sweep([BOW], [(-.02, 0), (.06, 0), (.1, .12), (.26, .2), (.26, .3), (-.02, .32)], T + 9.02, kind="moulding"), "the attic over the hall's bow")
A("risalit attic", box(15.2, .8, 1.3, [[0, E1 - .02, NF + .45, 0]]), "the attic over the court doors")
A("risalit attic sides", box(.8, ZC - NF + .6, 1.3, [[s * 7.2, E1 - .02, (ZC + NF) / 2 + .8, 0] for s in SX]))
A("risalit attic cornice", sweep([[(7.6, ZC + 1), (7.6, NF + .05), (-7.6, NF + .05), (-7.6, ZC + 1)]], [(-.6, 0), (.08, 0), (.2, .12), (.2, .22), (-.6, .24)], E1 + 1.27, kind="moulding"))
PV, PF = carve.putti()
AT_TOP = T + 9.33
GROUPS = [off((*oval(HA - .45, HB - .45, t, HZ), bow_yaw(t)), 0, 0, AT_TOP) for t in (-62, -31.4, -5, 31.4, 62)] + [[x, r4(E1 + 1.5), r4(NF + .4), r4(PI)] for x in (-5.6, 0, 5.6)] + [[s * cab(-25, CR - .1)[0], r4(E1 + 1.1), cab(-25, CR - .1)[1], 0] for s in SX]
A("putti plinths", box(1.5, .6, 1.12, [[p[0], E1, p[2], p[3]] for p in GROUPS[-2:]], kind="moulding"))
A("putti", {**carve.part(PV, PF), "kind": "moulding", "at": [[r4(c) for c in p] for p in GROUPS]}, "putti at play along the roof")
A("dome vases", {**VASE, "at": [off((*oval(HA - .45, HB - .45, t, HZ), bow_yaw(t)), 0, 0, AT_TOP) for t in (-46, -17, 17, 46, 100, 140, 180, 220, 260)]})
A("eye windows", {"type": "loft", "axis": "z", "sides": 16, "at": [off((oval(DA * .86, DB * .86, t, HZ)[0], oval(DA * .86, DB * .86, t, HZ)[1], bow_yaw(t)), 0, 0, T + 11.0) for t in (-40, 0, 40, 180, 140, 220)],
                  "sections": [{"s": -.9, "a": .5, "b": .62}, {"s": .25, "a": .5, "b": .62}, {"s": .32, "a": .42, "b": .54}]}, "the dome's round windows in carved frames")
A("eye window crests", {**crest, "at": [off((oval(DA * .86, DB * .86, t, HZ)[0], oval(DA * .86, DB * .86, t, HZ)[1], bow_yaw(t)), u, .22, T + 11.0 + y) for t in (-40, 0, 40, 180, 140, 220) for u, y in ((0, .5), (-.55, -.65), (.55, -.65))]})
A("eye window panes", {"type": "loft", "axis": "z", "sides": 16, "at": [off((oval(DA * .86, DB * .86, t, HZ)[0], oval(DA * .86, DB * .86, t, HZ)[1], bow_yaw(t)), 0, .32, T + 11.0) for t in (-40, 0, 40, 180, 140, 220)],
                       "sections": [{"s": 0, "a": .34, "b": .45}, {"s": .02, "a": .34, "b": .45}]})
# the roofs: slate hips behind the balustrade
A("roofs", {"type": "roof", "form": "hip", "width": 12.9, "length": 30.4, "pitch": 34, "overhang": 0, "at": [[s * 23.4, E1 + .02, (ZG + ZC) / 2, Q] for s in SX]}, "slate roofs, low behind the balustrade")
A("vestibule roof", {"type": "roof", "form": "hip", "width": 13.6, "length": 8.6, "pitch": 24, "overhang": 0, "at": [[0, E1 + .0, 9.6, 0]]})
A("chimneys", box(.9, .7, 2.6, [[s * x, E1 + 3.0, 14.4, 0] for s in SX for x in (13.2, 23.6)]))

# ---------------------------------------------------------------- THE COLONNADES round the court of honour
QX, QZ, R1, R2 = 6.0, -2.2, 28.6, 32.4
arcpt = lambda s, r, a: (s * (QX + r * math.cos(rad(a))), QZ - r * math.sin(rad(a)))
arcs = lambda r, a0=0, a1=90: [[arcpt(s, r, a) for a in ([a0 + (a1 - a0) * k / 22 for k in range(23)][::s])] for s in SX]
PH = [4.2 + 8.16 * k for k in range(11)]
CF = T + .3
A("colonnade floor", sweep(arcs(30.5), [(-3.3, -.02), (3.3, -.02), (3.3, .15), (2.95, .15), (2.95, .3), (-2.95, .3), (-2.95, .15), (-3.3, .15)], T, walked=True), "the colonnade's pavement, two steps up")
A("colonnade columns", column([arcpt(s, r, a + d * 57.3 * .47 / r) for s in SX for r in (R1, R2) for a in PH for d in (-1, 1)], CF, E0 - CF, .34), "88 Corinthian columns in pairs: two quarter circles round the court")
A("colonnade architrave", sweep(arcs(30.5), [(-2.35, 0), (2.35, 0), (2.35, .5), (2.28, .52), (2.28, .86), (2.45, .95), (2.75, 1.05), (2.82, 1.25), (-2.82, 1.25), (-2.75, 1.05), (-2.45, .95), (-2.28, .86), (-2.28, .52), (-2.35, .5)], E0, flatRoof=True, kind="moulding"), "their entablature and flat ceiling")
for r in (28.3, 32.7):
    for path in arcs(r):
        for a, b in zip(path, path[1:]): bal.run(a, b, E1)
CP = [arcpt(s, r, a) for s in SX for r in (28.3, 32.7) for a in [PH[0], *PH[2:-1:2], PH[-1]]]
A("colonnade piers", box(.62, .62, 1.25, [[x, E1, z, 0] for x, z in CP], kind="moulding"))
VASES += [[x, E1 + 1.25, z, 0] for x, z in CP]
A("lantern chains", bars(.04, .04, caps=True, lines=[(arcpt(s, 30.5, a)[0], E0 - .45, arcpt(s, 30.5, a)[1], arcpt(s, 30.5, a)[0], E0 + .05, arcpt(s, 30.5, a)[1]) for s in SX for a in PH[1::3]]))
A("colonnade lanterns", box(.4, .4, .7, [[*[arcpt(s, 30.5, a)[0]], E0 - 1.1, arcpt(s, 30.5, a)[1], 0] for s in SX for a in PH[1::3]]))
# the way in from the north
A("approach", {"type": "prism", "plan": {"rect": [11.0, 60.0]}, "height": r4(T / 2 + .35), "slope": [0, r4(T / 60)], "at": [[0, -.3, NB - 30, 0]], "walked": True}, "the drive up from the road into the court")
A("approach walls", {"type": "prism", "plan": {"rect": [.6, 60.0]}, "height": r4(T / 2 + 1.1), "slope": [0, r4(T / 60)], "at": [[s * 5.8, -.3, NB - 30, 0] for s in SX]}, "its retaining walls")
A("court gates", box(1.1, 1.1, 3.6, [[s * 5.6, T - .02, -34.2, 0] for s in SX], kind="moulding"), "the gate piers")
VASES += [[s * 5.6, T + 3.58, -34.2, 0] for s in SX]
A("court gate leaves", bars(.04, .04, caps=False, lines=[(s * 5.08, T - .02, -34.2 + .16 * k, s * 5.08, T + 2.6 + .3 * math.sin(k * .22), -34.2 + .16 * k) for s in SX for k in range(15)] + [(s * 5.08, T + y, -34.2, s * 5.08, T + y, -31.9) for s in SX for y in (.15, 1.2, 2.5)]), "the iron gates, open")
for s in SX: A(f"north lawn {'e' if s > 0 else 'w'}", prism([(s * 48, -34), (s * 90, -34), (s * 90, -9), (s * 48, -9)], T - .1, .14), "grass under the trees behind the wings" if s > 0 else None)

# ---------------------------------------------------------------- THE SIDE WINGS, 1840-42
WZ0, WZ1, WXA, WXB = -2.2, 7.9, 40.1, 76.5
MEZ, WH = T + 3.75, 6.7
bay = [42.9 + 3.72 * k for k in range(9)]
wing = [(WXA, WZ1), (WXB, WZ1), (WXB, WZ0), (WXA, WZ0)]
W1 = {"band": .16, "depth": .07, "keystone": True, "head": False, "sill": True}
low = lambda z: [o(x, z, 1.35, 1.05, 2.5, seg(.25), surround=W1) for x in bay if not (z == WZ0 and abs(x - 57.78) < .1)] + ([o(bay[4], z, 1.5, .45, 2.75, FLAT, glass=False, surround=W1)] if z == WZ0 else [])
high = lambda z: [o(x, z, 1.35, 4.75, 5.75, seg(.25), surround=W1) for x in bay]
for nm, pts, f in (("kitchen wing", wing, lambda q: q), ("ladies wing", mirrored(wing), flip)):
    enclosure(f"{nm} walls", pts, .6, T, WH, f([*low(WZ1), *low(WZ0), *high(WZ1), *high(WZ0), *[o(WXB, z, 2.0, .45, 2.4, glass=False, surround=KEY) for z in (-.25, 2.85, 5.95)], o(WXA, 1.6, 1.2, .45, 2.75, FLAT, glass=False)]),
              "the kitchen wing (east), 1840-42: low, two storeys behind one order" if nm[0] == "k" else "the ladies' wing (west)", storey=MEZ - T)
wpil = [(s * (42.9 + 3.72 * (k + .5)), z, 0.0 if z > 0 else PI) for s in SX for k in range(8) for z in (WZ1, WZ0)] + [(s * WXB, z, s * Q) for s in SX for z in (-1.75, 1.3, 4.4, 7.45)] + [(s * 76.0, z, 0.0 if z > 0 else PI) for s in SX for z in (WZ1, WZ0)]
A("wing pilasters", box(.55, .16, WH - .75, [off(p, 0, .07, T + .02) for p in wpil], kind="moulding"), "the wings' pilasters")
WP = [[(WXA + .1, WZ1), (WXB, WZ1), (WXB, WZ0), (WXA + .1, WZ0)]]; WP.append(mirrored(WP[0]))
A("wing entablature", sweep(WP, [(-.02, 0), (.2, 0), (.2, .3), (.25, .34), (.25, .55), (.42, .66), (.46, .8), (-.02, .82)], T + WH - .8, kind="moulding"), "their cornice")
WT_ = [[(40.4, WZ1 - .1), (WXB - .1, WZ1 - .1), (WXB - .1, WZ0 + .1), (40.4, WZ0 + .1)]]; WT_.append(mirrored(WT_[0]))
wbal = Balusters(h=.95, every=.4, post=.16, rail=(.34, .15), plinth=(.34, .16))
for path in WT_:
    for a, b in zip(path, path[1:]): wbal.run(a, b, T + WH)
WPR = [(s * x, z) for s in SX for x, z in [(76.4, WZ1 - .1), (76.4, WZ0 + .1), (76.4, 2.85)] + [(46.6 + 7.44 * k, z) for k in range(4) for z in (WZ1 - .1, WZ0 + .1)]]
A("wing piers", box(.6, .6, 1.05, [[x, T + WH, z, 0] for x, z in WPR], kind="moulding"))
VASES += [[x, T + WH + 1.05, z, 0] for x, z in WPR]
A("vases", {**VASE, "at": [[r4(c) for c in p] for p in VASES]}, "vases along every balustrade")
for nb, b in (("balustrade", bal), ("wing balustrade", wbal)):
    for k, v in b.parts(nb).items(): A(k, v)
A("wing roof", {"type": "roof", "form": "hip", "width": 9.0, "length": 35.2, "pitch": 20, "overhang": 0, "at": [[s * 58.35, T + WH - .02, (WZ0 + WZ1) / 2, Q] for s in SX]})
A("wing deck", box(WXB - WXA - .3, WZ1 - WZ0 - .3, .3, [[s * (WXA + WXB) / 2, T + WH - .3, (WZ0 + WZ1) / 2, 0] for s in SX], flatRoof=True))
A("wing floors", box(WXB - WXA - .5, WZ1 - WZ0 - .5, FL - T + .3, [[s * (WXA + WXB) / 2, T - .3, (WZ0 + WZ1) / 2, 0] for s in SX], walked=True))
# inside: the loggia at the outer end, the stair hall, a kitchen or a salon, two rooms; over them the low storey round the stair's well
IZ0, IZ1, XL = WZ0 + .6, WZ1 - .6, 72.4
SW = (54.6, IZ1 - 1.3, 60.6, IZ1)                       # the stair's well, along the south wall
WY = MEZ - .25 - FL
WALLX = [47.0, 53.4, 62.0]


def wwall(name, line, a, b, y, h, doors, about=None):
    ax, c = line
    p = lambda s: wall_at(s * c, y, (a + b) / 2, -Q, .25) if ax == "x" else wall_at(s * (a + b) / 2, y, c, 0 if s > 0 else PI, .25)
    A(name, {"type": "wall", "width": r4(b - a), "height": r4(h), "thickness": .25, "glass": False, "at": [p(s) for s in SX],
             "tiers": [{"openings": [{"at": r4(u - (a + b) / 2), "width": w, "sill": 0, "springing": hh, "head": FLAT} for u, w, hh in doors]}]}, about)


for k, x in enumerate(WALLX + [XL]):
    wwall(f"wing wall {k + 1}", ("x", x), IZ0 - .1, IZ1 + .1, FL - .02, WY + .02, [(1.6, 1.1, 2.3)], "the wings' rooms, their doors in line" if k == 0 else None)
    if k < 3: wwall(f"upper wing wall {k + 1}", ("x", x), IZ0 - .1, IZ1 + .1, MEZ - .02, T + WH - .28 - MEZ, [(1.6, 1.0, 2.05)])
D.slabs("upper wing floor", [(s * a if s > 0 else -c, b, s * c if s > 0 else -a, e) for s in SX for a, b, c, e in tiles(WXA + .4, WZ0 + .4, WXB - .4, WZ1 - .4, [SW])], MEZ - .25, h=.25, walked=True, about="the upper storey: servants' and ladies-in-waiting's rooms")
NST = 20
for x, sd in ((55.0, "kitchen"), (-60.2, "ladies")): A(f"{sd} wing stairs", {"type": "flight", "width": 1.2, "run": .28, "steps": NST, "base": r4(FL), "top": r4(MEZ), "landing": 0, "railing": True, "at": [[x, 0, r4(IZ1 - .02), 0]]}, "the stair up to it" if x > 0 else None)
A("stairwell rails", bars(.05, .05, lines=[(x0, MEZ + y, z0, x1, MEZ + y, z1) for y in (.5, .95) for x0, z0, x1, z1 in [(a, IZ1 - 1.35, a + 5.95, IZ1 - 1.35) for a in (54.6, -60.6)] + [(a, IZ1 - .05, a, IZ1 - 1.35) for a in (54.6, -60.6)]]
                          + [(x, MEZ, IZ1 - 1.35, x, MEZ + .95, IZ1 - 1.35) for s in SX for x in [s * (54.6 + .85 * k) for k in range(8)]]), "a rail round its well")

# ---------------------------------------------------------------- THE TERRACE'S FURNITURE: trellises, pavilions, the tomb
def lattice(P, U, Vv, n, m):
    """a lattice over a quadrilateral or curved strip: P(u, v) for u, v in 0..1"""
    return [[P(i / n, j / 6) for j in range(7)] for i in range(n + 1)] + [[P(i / 8, j / m) for i in range(9)] for j in range(m + 1)]


tunnel = []
for k in range(37):
    x = 53.6 + 23.4 * k / 36
    tunnel.append([(x, 0, 15.3), *[(x, 2.2 + 1.7 * math.sin(a), 13.6 + 1.7 * math.cos(a)) for a in [PI * j / 8 for j in range(9)]], (x, 0, 11.9)])
rails_ = [[(53.6, y, z), (77.0, y, z)] for y, z in [(y, z) for z in (15.3, 11.9) for y in (.3, .9, 1.5, 2.1)] + [(2.2 + 1.7 * math.sin(a), 13.6 + 1.7 * math.cos(a)) for a in [PI * j / 8 for j in range(1, 8)]]]
A("arbours", {**bars(.07, .07, caps=False, paths=tunnel + rails_), "at": [[0, T, 0, 0], [0, T, 27.2, r4(PI)]]}, "the trellised arbours either side of the palace")
PX, PZ, PR = 83.0, 13.6, 3.3
gaz = []
for k in range(8):
    a = PI / 4 * k + PI / 8
    p = lambda r, b, y: (r * math.sin(b), y, r * math.cos(b))
    a2 = a + PI / 4
    wide = k in (1, 3, 5, 7)
    P = lambda u, v, a=a, a2=a2: tuple(p(PR, a, 0)[i] + (p(PR, a2, 0)[i] - p(PR, a, 0)[i]) * u for i in (0,)) + (3.4 * v,) + tuple(p(PR, a, 0)[i] + (p(PR, a2, 0)[i] - p(PR, a, 0)[i]) * u for i in (2,))
    if k % 2 == 0: gaz += lattice(P, 0, 0, 6, 8)
    else: gaz += [[P(0, 0), P(0, 1)], [P(.14, 0), P(.14, .8), P(.5, 1), P(.86, .8), P(.86, 0)], [P(0, 1), P(1, 1)]]
    dm = lambda u, v, a=a: (lambda r, b: (r * math.sin(b), 3.4 + 2.5 * math.sin(v * Q * .97), r * math.cos(b)))(PR * math.cos(v * Q * .97) * (1 - .08 * math.sin(4 * PI * v / 2)), a + PI / 4 * u)
    gaz += lattice(dm, 0, 0, 4, 7)
A("trellis pavilions", {**bars(.075, .075, caps=False, paths=gaz), "at": [[s * PX, T, PZ, 0] for s in SX]}, "the two trellised pavilions, green and gilt")
A("pavilion bands", {**bars(.22, .22, closed=True, paths=[[(PR * 1.02 * math.sin(PI / 4 * k + PI / 8), y, PR * 1.02 * math.cos(PI / 4 * k + PI / 8)) for k in range(8)] for y in (3.4,)]), "at": [[s * PX, T, PZ, 0] for s in SX]}, "their gilt cornices")
SUNS = [[s * PX, T + 4.7, PZ + 2.75, 0] for s in SX] + [[s * (PX - 2.75), T + 4.7, PZ, -s * Q] for s in SX]
A("suns", {"type": "loft", "axis": "z", "sides": 20, "at": [[r4(c) for c in p] for p in SUNS], "sections": [{"s": 0, "a": .5, "b": .5}, {"s": .14, "a": .42, "b": .42}, {"s": .2, "a": .05, "b": .05}]}, "a gilded sun on each front ...")
A("sun rays", {**bars(.07, .05, caps=True, lines=[(.45 * math.sin(a), .45 * math.cos(a), .07, r * math.sin(a), r * math.cos(a), .07) for k in range(24) for a, r in [(PI * k / 12, 1.15 if k % 2 else .88)]]), "at": [[r4(c) for c in p] for p in SUNS]}, "... with its rays")
A("pavilion finials", {**VASE, "at": [[s * PX, T + 5.85, PZ, 0] for s in SX]})
A("tomb slab", box(1.3, 2.3, .16, [[88.0, T - .02, 33.0, 0]]), "the king's grave, a plain slab beside his greyhounds'")
A("dog slabs", box(.7, 1.1, .1, [[85.6 - 1.0 * (k % 6), T - .02, 32 + 1.5 * (k // 6), 0] for k in range(11)]))
PEDS = []


def figure(name, x, y, z, face, ped=1.2, w=.8, **kw):
    PEDS.append((x, y, z, ped, w))
    A(f"statue {name}", statue((r4(x), r4(y + ped), r4(z)), face=r4(face), **{"style": "greek", "stone": "marble", "scale": 1.05, **kw}))


for s, nm in ((1, "e"), (-1, "w")):
    figure(f"oblique {nm}", s * 41.2, T, 21.6, FACE_PZ, 1.5, 1.0, kind="woman", pose="offering", stone="limestone", scale=1.15, seed=11 + s)
    for k, x in enumerate((49.5, 52.3)): figure(f"trellis {nm}{k}", s * x, T, 16.6, FACE_PZ, 1.3, kind="man" if k else "woman", pose="contrapposto", seed=20 + k + 4 * s)
    figure(f"hall {nm}", s * 5.5, FL, HZ - 2.95, FACE_PZ - s * .7, .75, .7, kind="woman" if s < 0 else "man", pose="contrapposto" if s < 0 else "offering", seed=31 + s, scale=1.0)
figure("flora", 86.5, T, 34.9, FACE_NX, 1.2, kind="woman", pose="seated", seed=44)

# ---------------------------------------------------------------- THE PARTERRE: the Great Fountain and its ring of gods
FZ, FR = 232.0, 18.85
pol = lambda r, a: (r * math.sin(a), FZ + r * math.cos(a))
A("basin rim", sweep([[pol(FR, 2 * PI * k / 64) for k in range(64)]], [(-.35, -.05), (.35, -.05), (.35, .42), (.42, .46), (.42, .56), (-.42, .56), (-.42, .46), (-.35, .42)], closed=True, kind="moulding"), "the Great Fountain's basin, 38 m across")
A("basin water", prism([pol(FR - .3, 2 * PI * k / 64) for k in range(64)], -.05, .4))
A("basin rocks", {"type": "loft", "axis": "y", "sides": 9, "sections": [{"s": 0, "a": 1.5, "b": 1.3, "n": 1.6}, {"s": .5, "a": 1.1, "b": 1.2, "n": 1.6}, {"s": .9, "a": .3, "b": .3}], "at": [[0, .3, FZ, 0]]})
A("great jet", {"type": "marker", "role": "flow", "at": [[0, 1.1, FZ, 0]], "data": {"kind": "jet", "r": .28, "h": 16}}, "its jet, which the king never saw play")
rsq = lambda r, h: [(x, z) for x, z in [pol(r, 2 * PI * k / 48) for k in range(48)]]
terrace("parterre head", lambda x: WZ[5] + head(x), lambda x: 184.6, .04)
D.slabs("paths", split([(79, 184, 85, 184.5), (-85, 184, -79, 184.5), (-85, 184.5, -79.5, 290), (79.5, 184.5, 85, 290), (-79.5, 228.5, -25, 235.5), (25, 228.5, 79.5, 235.5), (-6, 184.5, 6, 208), (-6, 256, 6, 290), (-41.5, 184.5, -37, 228.5), (37, 184.5, 41.5, 228.5), (-41.5, 235.5, -37, 290), (37, 235.5, 41.5, 290)], 30), -.2, h=.24, walked=True, about="gravel walks between the lawns")
A("fountain round", prism(rsq(26, 0), -.2, .25, walked=True))
for s in SX:
    for q, nm in ((1, "s"), (-1, "n")):
        z0, z1 = FZ + q * 4.0, FZ + q * (56 if q > 0 else 46)
        inner = [(s * x, FZ + q * z) for x, z in [(27.2 * math.sin(a), 27.2 * math.cos(a)) for a in [rad(d) for d in (81, 70, 58, 46, 34, 24, 14.5)]]]
        A(f"parterre {nm}{'e' if s > 0 else 'w'}", prism(inner + [(s * 6.8, z1), (s * 36.5, z1), (s * 36.5, z0)], -.2, .3), "the parterre's four lawns, cut round the fountain" if s > 0 and q > 0 else None)
A("outer lawns", prism([(42, 185), (79, 185), (79, 228), (42, 228)], -.2, .3))
A("outer lawns 2", {**prism([(-79, 185), (-42, 185), (-42, 228), (-79, 228)], -.2, .3)})
A("outer lawns 3", {**prism([(42, 236), (79, 236), (79, 289), (42, 289)], -.2, .3)})
A("outer lawns 4", {**prism([(-79, 236), (-42, 236), (-42, 289), (-79, 289)], -.2, .3)})
hr = lambda a, b, c, d: [(a, b, c, b + .8), (a, d - .8, c, d), (a, b + .8, a + .8, d - .8), (c - .8, b + .8, c, d - .8)]
D.slabs("hedges", [(s * a if s > 0 else -c, b, s * c if s > 0 else -a, d) for s in SX for r in ((43.5, 187, 78, 226.5), (43.5, 237.5, 78, 287)) for a, b, c, d in hr(*r)], .05, h=2.2, about="clipped hedges round the outer quarters")
A("flower beds", {**prism([(0, 0), (1.5, 0), (1.5, 18), (0, 18)], 0, .22), "at": [[r4(s * x - .75), 0, z, 0] for s in SX for x in (9.0, 34.6) for z in (187, 262)]}, "borders of flowers")
A("small yews", {"type": "loft", "axis": "y", "sides": 8, "at": [[r4(s * x), .05, z, 0] for s in SX for x in (12.2, 31.5) for z in (188, 194, 200, 264, 270, 276)], "sections": [{"s": 0, "a": .5, "b": .5}, {"s": .4, "a": .55, "b": .55}, {"s": 1.7, "a": .05, "b": .05}]})
GODS = [("man", "spear bearer"), ("woman", "contrapposto"), ("man", "striding"), ("woman", "offering"), ("man", "orator"), ("woman", "hand on hip"), ("man", "contrapposto"), ("woman", "aloft"), ("man", "offering left"), ("woman", "orator left"), ("man", "hand on hip"), ("woman", "contrapposto left")]
for k, (kind, pose) in enumerate(GODS):
    a = 2 * PI * (k + .5) / 12
    x, z = pol(23.6, a)
    figure(f"god {k + 1}", x, .03, z, a + FACE_PZ + PI, 1.9, 1.15, kind=kind, pose=pose, seed=60 + 3 * k, scale=1.2)
A("fountain benches", {"type": "item", "item": "items/furniture/bench", "at": [[r4(pol(24.4, 2 * PI * k / 12)[0]), .05, r4(pol(24.4, 2 * PI * k / 12)[1]), r4(2 * PI * k / 12)] for k in range(12) if k % 3]}, "marble benches between them")
LC = [(s * 22, z) for s in SX for z in (195.0, 272.0)]
A("lawn column plinths", box(1.35, 1.35, 1.7, [[x, .06, z, 0] for x, z in LC], kind="moulding"))
A("lawn columns", column(LC, 1.75, 7.4, .4), "marble columns on the lawns, busts and Venuses on their gilt capitals")
for k, (x, z) in enumerate(LC): A(f"statue column {k + 1}", statue((x, 9.15, z), kind="woman", pose="contrapposto" if k % 2 else "aloft", style="greek", stone="marble", scale=.8, seed=110 + k, face=FACE_PZ))
for i, (w, h) in enumerate(sorted({(p[4], p[3]) for p in PEDS})):
    at = [[p[0], p[1], p[2], 0] for p in PEDS if (p[4], p[3]) == (w, h)]
    A(f"pedestals {i + 1}", box(w, w, h, at, kind="moulding"), "the statues' pedestals" if i == 0 else None)
    A(f"pedestal feet {i + 1}", box(w + .22, w + .22, .22, at, kind="moulding"))
wood = [(s * x, z) for s in SX for x, z in ((104, -12), (112, 6), (102, 22), (116, 30), (106, 46), (98, 62), (110, 74), (96, 88), (108, 102), (94, 116), (104, 132), (96, 150), (106, 168), (110, -30), (98, -44), (84, -52), (70, -46), (76, -66), (58, -54), (60, -72), (44, -50), (46, -68), (30, -56), (30, -78), (17, -60), (18, -76), (92, 196), (96, 214), (91, 232), (97, 250), (92, 268), (98, 284))]
plant(D, "broadleaf", [(x, ground(x, z) - .15 if z < 184 else 0, z) for x, z in wood] + [(s * x, T, z) for s in SX for x, z in ((56, -16), (68, -22), (82, -14), (60, -29), (76, -30))])

# ---------------------------------------------------------------- FURNISHING
def item(name, path, pts, about=None, **kw):
    A(name, {"type": "item", "item": "items/" + path, "at": [[r4(x), r4(y), r4(z), r4(a)] for x, y, z, a in pts], **kw}, about)


HEARTH = [(XI, 16.6, Q), (23.5, 15.8, -Q), (23.8, 16.4, Q), (-XI, 17.2, -Q), (-22.4, 17.4, Q), (-22.7, 17.4, -Q), (-32.3, 17.6, -Q)]   # (x, z, the way it looks)
h_at = lambda u, v, y: [off(p, u, v, y) for p in HEARTH]
A("hearth jambs", box(.26, .42, 1.05, h_at(-.72, .2, FL) + h_at(.72, .2, FL)), "a chimneypiece of coloured marble to each room ...")
A("hearth mantels", box(1.9, .52, .16, h_at(0, .24, FL + 1.05)))
A("hearth lintels", box(1.3, .36, .24, h_at(0, .18, FL + .83)))
A("hearth backs", box(1.2, .05, .9, h_at(0, .02, FL)))
A("mirrors", {"type": "marker", "role": "mirror", "at": h_at(0, .08, FL + 2.35), "data": {"w": 1.25, "h": 2.0}}, "... and a tall glass over it")
A("mirror frames", {**bars(.14, .1, closed=True, paths=[[(-.7, 1.3, .06), (-.7, 3.3, .06), (-.4, 3.62, .06), (0, 3.75, .06), (.4, 3.62, .06), (.7, 3.3, .06), (.7, 1.3, .06)]]), "at": h_at(0, 0, FL)}, "in gilt rocaille")
PIC = [((13.3, z), Q, 1.7, 2.3) for z in (13.0, 16.2)] + [((x, 11.0), 0, 1.7, 2.3) for x in (15.2, 21.6)] + [((XI, 13.2), Q, 1.5, 1.2), ((13.0, 14.0), -Q, 1.6, 1.3), ((13.0, 17.4), -Q, 1.3, 1.6)] + \
      [((x, 10.7), PI, 1.5, 1.15) for x in (14.0, 17.2, 20.4, 24.2, 27.4)] + [((26.4, 11.0), 0, 1.3, 1.6), ((23.8, 14.4), Q, .9, 1.1)] + \
      [((-14.6, z), Q, 1.4, 1.1) for z in (16.0, 18.4)] + [((-14.9, z), -Q, 1.4, 1.1) for z in (15.6, 18.2)] + [((-32.0, z), Q, 1.3, 1.0) for z in (15.6, 18.4)]
A("paintings", {"type": "marker", "role": "painting", "at": [[r4(x + .06 * math.sin(a)), r4(FL + 2.9), r4(z + .06 * math.cos(a)), r4(a)] for (x, z), a, w, h in PIC], "data": {"w": [p[2] for p in PIC], "h": [p[3] for p in PIC]}},
  "Pesne's Metamorphoses in the concert room, fetes galantes in the gallery, ruins and views in the guest rooms")
for i, (w, h) in enumerate(sorted({(p[2], p[3]) for p in PIC})):
    A(f"canvas {i + 1}", box(w, .05, h, [[x + .025 * math.sin(a), FL + 2.9 - h / 2, z + .025 * math.cos(a), a] for (x, z), a, pw, ph in PIC if (pw, ph) == (w, h)]))
    fr = {**bars(.12, .1, closed=True, paths=[[(u * (w / 2 + .03), v * (h / 2 + .03), .05) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))]]), "at": [[r4(x), r4(FL + 2.9), r4(z), r4(a)] for (x, z), a, pw, ph in PIC if (pw, ph) == (w, h)]}
    A(f"picture frames {i + 1}", fr)
A("mirror glass", box(1.3, .04, 2.3, h_at(0, .02, FL + 1.3)))
CHAND = [(10.75, 16.5), (18.4, 16.2), (28.6, 17.4), (36.2, 17.4), (-11.6, 17.6), (-18.6, 17.6), (-27.3, 17.6), (-35.3, 18.2), (CX, CZ), (-CX, CZ), (0, HZ), (0, 9.4), (14, 9.2), (27, 9.2)]
item("chandeliers", "furniture/chandelier", [(x, FL + (3.4 if x else 3.6), z, 0) for x, z in CHAND], "crystal chandeliers", solid=False)
A("chandelier chains", bars(.03, .03, caps=True, lines=[(x, FL + (3.3 if x else 3.5), z, x, (CL if (x, z) != (0, HZ) else SPD + 5.1), z) for x, z in CHAND]))
item("harpsichord", "furniture/harpsichord", [(20.6, FL, 14.0, .3)], "the concert room: the fortepiano, the king's music stand")
item("music stand", "furniture/lectern", [(17.6, FL, 15.2, 0)])
item("concert consoles", "furniture/console-table", [(18.4, FL, 11.28, 0), (18.3, FL, ZS - .27, PI)])
item("concert chairs", "furniture/fauteuil", [(14.0, FL, z, Q) for z in (17.8, 18.8)] + [(x, FL, 11.6, 0) for x in (16.4, 20.2, 22.7)] + [(22.9, FL, z, -Q) for z in (18.2, 13.4)])
item("audience chairs", "furniture/fauteuil", [(12.55, FL, z, -Q) for z in (12.6, 15.6, 18.8)] + [(9.0, FL, z, Q) for z in (12.4, 14.6)], "the audience room, once the dining room")
item("audience table", "furniture/tripod-table", [(10.7, FL, 14.0, 0)])
item("study desk", "furniture/bureau", [(28.2, FL, 11.5, 0)], "the study: the king's desk, his armchair, his clock")
item("study armchairs", "furniture/baroque-armchair", [(28.2, FL, 12.7, PI), (25.2, FL, 18.6, Q), (31.0, FL, 18.4, -Q)])
item("study sofa", "furniture/sofa", [(32.75, FL, 12.2, -Q)])
item("study clock", "furniture/longcase-clock", [(24.05, FL, 19.0, Q)])
item("king's bed", "furniture/plain-bed", [(37.0, FL, 15.0, 0)], "the alcove: the camp bed he slept in")
item("bedside table", "furniture/tripod-table", [(35.6, FL, 14.2, 0)])
A("alcove columns", {"type": "colonnade", "order": "ionic", "count": 1, "spacing": 1, "columnR": .22, "height": r4(CY - .3 - FL), "sides": 16, "at": [[33.45, r4(FL), z, 0] for z in (14.7, 18.8)]}, "the alcove's screen of columns, green silk between")
A("alcove beam", box(.3, ZS - 13.6 + .1, CL - CY + .34, [[33.45, CY - .32, (ZS + 13.6) / 2, 0]]))
A("alcove curtains", box(.18, .85, CY - .4 - FL, [[33.45, FL, z, 0] for z in (14.05, 19.45)]))
item("library cases", "furniture/bookcase", [(s * cab(f, 3.0)[0], FL, cab(f, 3.0)[1], s * rad(f) + PI) for s in (1,) for f in (50, 130, 262, 312)], "the library: 2,288 French books in four cases")
item("library table", "furniture/bureau", [(CX + 1.2, FL, CZ + .4, -Q)])
item("library chair", "furniture/fauteuil", [(CX + .3, FL, CZ + .4, Q)])
item("rothenburg sofa", "furniture/sofa", [(-cab(286, 2.75)[0], FL, cab(286, 2.75)[1], -rad(286) + PI)], "the round room of the Count of Rothenburg")
item("rothenburg chairs", "furniture/fauteuil", [(-cab(f, 2.6)[0], FL, cab(f, 2.6)[1], -rad(f) + PI) for f in (50, 130)])
item("rothenburg table", "furniture/tripod-table", [(-CX, FL, CZ, 0)])
item("guest beds", "furniture/plain-bed", [(-(a + b) / 2, FL, 12.25, 0) for a, b in ((XI, 14.6), (14.9, 22.4), (22.7, 32.0))] + [(-35.9, FL, 14.72, 0)], "a bed in each alcove")
item("guest chairs", "furniture/fauteuil", [(-x, FL, z, a) for x, z, a in ((13.9, 19.0, Q), (9.3, 19.0, -Q), (15.6, 20.0, -Q), (15.6, 16.8, -Q), (30.6, 20.0, Q), (31.3, 17.0, Q), (23.4, 19.3, -Q), (37.7, 17.2, Q), (37.7, 18.6, Q))])
item("guest tables", "furniture/tripod-table", [(-x, FL, z, 0) for x, z in ((12.4, 18.6), (17.4, 18.0), (28.4, 18.6), (35.6, 18.4))])
item("guest consoles", "furniture/console-table", [(-x, FL, ZS - .27, PI) for x in (13.6, 18.3, 27.9)] + [(-16.0, FL, 14.4, 0)])
item("voltaire desk", "furniture/bureau", [(-37.95, FL, 20.6, Q)], "the Voltaire room (Voltaire himself never slept in it)")
item("gallery consoles", "furniture/console-table", [(x, FL, 10.42, PI) for x in (12.6, 22.2, 28.9)], "the little gallery: antique busts, fetes galantes, mirrors between the windows")
item("gallery sofas", "furniture/sofa", [(x, FL, 10.25, PI) for x in (15.6, 25.8)])
item("gallery herms", "furniture/herm", [(12.475 + 5.15 * k, FL, ZN + .25, 0) for k in range(4)])
item("vestibule benches", "furniture/sofa", [(s * 3.0, FL, 13.6, PI) for s in SX])
# the vestibule's ten pairs of columns
VC = [(s * x, z) for s in SX for x, z in [(6.95, 6.2), (6.95, 6.95), (6.95, 11.4), (6.95, 12.15), (1.75, 5.75), (2.45, 5.75), (1.75, 13.45), (2.45, 13.45), (4.9, 13.45), (5.6, 13.45)]]
A("vestibule columns", column(VC, FL, CY - .28 - FL, .27), "the vestibule: ten pairs of Corinthian columns, their capitals and bases gilt")
A("vestibule beams", box(1.35, .62, .3, [[s * x, CY - .3, z, 0] for s in SX for x, z in ((2.1, 5.7), (2.1, 13.5), (5.25, 13.5))] + [[s * 7.0, CY - .3, z, Q] for s in SX for z in (6.575, 11.775)]))
A("overdoors", {**crest, "kind": "prism", "at": [[0, r4(FL + 4.25), 14.02, r4(PI)], [0, r4(FL + 4.2), HZ - HB + 1.02, 0]] + [[r4(s * (XI + .03)), r4(FL + 2.95), z, r4(s * Q)] for s in SX for z in (HZ, 9.2)]
                 + [[r4(s * (x + e * .18)), r4(FL + 2.95), 20.3, r4(e * s * Q)] for s, xs in ((1, EASTX), (-1, WESTX)) for x in xs for e in SX]}, "gilt reliefs over the doors")
# the wings: the kitchen, the salon
wi = lambda s, x, z, a=0: (s * x, FL, z, a)
item("kitchen tables", "furniture/kitchen-table", [wi(1, 66.0, z, 0) for z in (1.4, 6.0)] + [wi(1, 69.0, 1.4)], "the palace kitchen, its great range")
A("kitchen range", box(4.2, 1.1, .9, [[67.0, FL, IZ0 + .55, 0]]), "the cast-iron range")
A("kitchen hood", box(4.6, 1.3, .5, [[67.0, FL + 2.1, IZ0 + .65, 0]]))
A("kitchen hood posts", box(.16, .16, 2.12, [[x, FL, IZ0 + 1.2, 0] for x in (64.85, 69.15)]))
item("kitchen dressers", "furniture/dresser", [wi(1, 64.0, IZ1 - .3, PI), wi(1, 70.4, IZ1 - .3, PI), wi(1, 50.0, IZ0 + .3, 0)])
item("scullery barrels", "furniture/barrel", [wi(1, 41.4 + .8 * k, IZ1 - .5) for k in range(4)])
item("office table", "furniture/kitchen-table", [wi(1, 50.2, 5.2)])
item("salon seats", "furniture/sofa", [wi(-1, 67.0, IZ1 - .6, PI), wi(-1, 67.0, IZ0 + .6, 0)], "the ladies' wing: a salon, a bedroom, a dressing room")
item("salon chairs", "furniture/fauteuil", [wi(-1, 65.0, z, Q) for z in (1.0, 6.3)] + [wi(-1, 69.0, z, -Q) for z in (1.0, 6.3)])
item("salon tables", "furniture/tripod-table", [wi(-1, 67.0, 1.4), wi(-1, 67.0, 5.8)])
item("wing beds", "furniture/plain-bed", [wi(-1, 50.2, IZ0 + 1.2)] + [(s * x, MEZ, IZ0 + 1.2, 0) for s in SX for x in (43.5, 50.2, 65.0, 70.0)])
item("wing chests", "furniture/chest-of-drawers", [wi(-1, 44.0, IZ1 - .4, PI)] + [(s * x, MEZ, IZ1 - .4, PI) for s in SX for x in (43.5, 50.2, 65.0, 70.0)])

# ---------------------------------------------------------------- the doors
A("doors", {"type": "marker", "role": "door", "at": [[0, r4(FL), NF + .4, r4(PI)]], "data": {"w": 1.9, "h": 3.9}})
A("lobby doors", {"type": "marker", "role": "door", "at": [[s * 36.55, r4(FL), -1.8, r4(PI)] for s in SX], "data": {"w": 2.2, "h": 4.2}})
A("wing doors", {"type": "marker", "role": "door", "at": [[r4(s * bay[4]), r4(FL), WZ0 + .3, r4(PI)] for s in SX], "data": {"w": 1.5, "h": 2.3}})
A("wing steps", box(2.4, 1.0, .25, [[s * bay[4], T - .02, WZ0 - .45, 0] for s in SX], walked=True))
A("loggia steps", box(.9, 8.6, .25, [[s * (WXB + .4), T - .02, 2.85, 0] for s in SX], walked=True))
D.first(["palace terrace", *names("palace ground"), "hill"])

D.write("assets/architecture/sanssouci.json", "Schloss Sanssouci",
        "SCHLOSS SANSSOUCI, Potsdam (Georg Wenzeslaus von Knobelsdorff for Frederick the Great, 1745-47): one long yellow storey on the topmost of six curved vineyard terraces, 36 laughing bacchants bearing its garden front "
        "between tall arched windows, the oval Marble Hall standing out of its middle under a green copper dome with the words SANS, SOUCI. Behind, the court of honour in two quarter circles of paired Corinthian columns; inside, "
        "from the vestibule and the Marble Hall, the king's rooms to the east -- audience room, concert room, study and bedroom, the round cedar library, the little gallery along the court -- and the guests' to the west, the "
        "Voltaire room with its painted flowers, fruit and birds among them; the low kitchen and ladies' wings of 1840-42; in front 132 steps down past glazed niches, vines and clipped yews to the Great Fountain and its ring of gods. "
        "Built from Knobelsdorff's plan of 1744 and OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0). Written by code/tools/archgen/sanssouci.py.",
        site={"glazed": True})
# (a mesh's thousands of numbers on one line, not one each)
JS = os.path.join(ROOT, "assets/architecture/sanssouci.json")
text = open(JS).read()
open(JS, "w").write(re.sub(r'"(verts|faces)": \[[^\]{]*\]', lambda m: re.sub(r"\s+", " ", m.group()), text))

# ---------------------------------------------------------------- THE FINISH
SAND = ["#d3c6a8", "#c2b392", "#a99a7b", "#e0d5bb"]
YELLOW = ["#ecc25c", "#e6b94f", "#f2cd70", "#dcae45"]
MARB = ["#e8e4da", "#cfcac0", "#a8a39a", "#f4f1ea"]
WHITE = ["#efebe0", "#e6e1d3", "#f7f4ec", "#d8d2c2"]
GILT = "#c89b3c"
GREEN = "#2f6547"
HEDGE = ["#3a5a2c", "#2f4b24", "#486a36", "#25391b"]
V6 = ["#cfd6cc", "#e4e8de", "#d6dcd0", "#a9b2a6", GILT]
wall = lambda r, pattern, palette=None, about=None, **kw: {"surface": "wall", "side": "in", "above": r4(FL), "below": r4(CY + .02), "within": [r4(r[0] - .12), r4(r[1] - .12), r4(r[2] + .12), r4(r[3] + .12)], "pattern": pattern, "align": "above", **({"whole": True} if pattern.startswith("painted") else {}),
                                                           **({"palette": palette} if palette else {}), **({"_about": about} if about else {}), **kw}
ROC = "painted/sanssouci rocaille"
wc = (14.05 + NF) / 2
CON = ROOMS["concert"]
CW_, CD_ = CON[2] - CON[0] - 2 * COVE, CON[3] - CON[1] - 2 * COVE
fin = {"name": "Schloss Sanssouci", "building": "architecture/sanssouci",
       "_about": "Sanssouci: bright yellow walls, weathered sandstone figures and mouldings, slate and green copper. Inside grey-white marble and gilt in the vestibule and the oval hall, white and gold rocaille, yellow lacquer with flowers and birds, cedar.",
       "stone": {"color": "#d3c6a8", "accent": "#c2b392", "pat": "plaster"},
       "rules": [
           {"parts": ["hill"], "pattern": "materials/grass", "palette": "lawn"},
           {"parts": names("terrace lawn", "north lawn", "parterre", "outer lawns"), "surface": "floor", "pattern": "materials/grass", "palette": "lawn"},
           {"parts": ["flower beds"], "pattern": "materials/grass", "palette": ["#8d5a6a", "#4d6a36", "#c98a5a", "#b5486a"]},
           {"parts": names("palace terrace", "palace ground", "terrace ", "paths", "fountain round", "side ramps", "approach"), "surface": "floor", "pattern": "stone/sand", "palette": "loire-gravel"},
           {"parts": names("yews", "small yews", "hedges", "broadleaf crowns", "vine trellis"), "pattern": "materials/grass", "palette": HEDGE},
           {"parts": ["broadleaf trunks"], "pattern": "timber/bark", "palette": "oak"},
           {"parts": ["niche glass"], "color": "#5b6f6a", "_about": "glass, the vines dark behind"},
           {"parts": ["niche frames", "arbours", "trellis pavilions"], "color": GREEN},
           {"parts": ["suns", "sun rays", "pavilion bands", "pavilion finials", "mirror frames", *names("picture frames"), "overdoors"], "color": GILT, "_about": "gilt"},
           {"parts": ["inscription"], "color": "#4a3a22", "_about": "bronze letters"},
           {"parts": ["basin water"], "color": "#5d7c80", "accent": "#7d98a0"},
           {"parts": ["court gate leaves", "lantern chains", "colonnade lanterns", "stairwell rails", "kitchen range", "chandelier chains"], "color": "#2c2b29"},
           {"parts": ["eye window panes", "eye glass", "hearth backs"], "color": "#39444a"},
           {"parts": [f"{w} tracery" for w in ("east walls", "west walls", "hall walls", "vestibule front", "kitchen wing walls", "ladies wing walls")], "color": "#f3f1ea", "_about": "white window bars"},
           {"parts": ["mirror glass"], "color": "#a9b8bd"},
           {"parts": names("canvas"), "pattern": "painted/sanssouci landscape", "align": "part", "whole": True},
           {"parts": [f"{c} {q}" for c in ("hall columns", "vestibule columns", "lawn columns") for q in ("capitals", "bases")], "color": GILT, "_about": "capitals and bases in fire-gilt bronze"},
           {"parts": ["alcove columns shafts", "alcove columns capitals", "alcove columns bases", "alcove beam"], "pattern": "stone/marble", "palette": MARB},
           {"parts": ["dome", "dome ribs", "copper cornice tops"], "side": "out", "pattern": "roofs/sheet metal", "palette": "copper", "_about": "copper gone green"},
           {"parts": ["dome ribs", "copper cornice tops"], "pattern": "roofs/sheet metal", "palette": "copper"},
           {"parts": ["hall dome"], "side": "in", "pattern": "painted/sanssouci coffers", "map": "revolve", "count": 8, "offset": [0, -3.3], "_about": "the gilt coffers"},
           {"parts": ["hall dome", "eye shaft"], "pattern": "stone/plaster", "palette": WHITE},
           {"parts": ["roofs", "vestibule roof", "wing roof"], "surface": "roof", "pattern": "roofs/slate", "palette": "slate"},
           {"parts": names("east roof deck", "west roof deck", "wing deck"), "surface": "floor", "pattern": "roofs/sheet metal", "palette": "lead"},
           {"parts": ["hall floor"], "surface": "floor", "pattern": "floors/sanssouci marble", "at": [0, HZ]},
           {"parts": ["vestibule floor", "thresholds", "side thresholds"], "surface": "floor", "pattern": "floors/checker diagonal", "palette": "marble-grey"},
           {"parts": ["colonnade floor"], "surface": "floor", "pattern": "floors/checker", "palette": ["#c9bfa6", "#8f8a7e", "#b5ab93", "#d9d0b8"]},
           {"parts": ["east floor", "west floor"], "surface": "floor", "pattern": "timber/basket parquet", "palette": ["#5a3c22", "#a9773f", "#8a5c30", "#c08d50"], "_about": "parquet"},
           {"parts": names("wing floors", "upper wing floor", "wing doors' sills"), "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
           {"parts": names("hall columns", "hall plinths", "vestibule columns", "hall entablature", "hall modillions", "pedestals", "pedestal feet", "basin rim", "lawn column", "vestibule beams", "tomb slab", "dog slabs", "fountain benches"), "pattern": "stone/marble", "palette": MARB},
           {"parts": names("hearth"), "pattern": "stone/marble", "palette": ["#7c5148", "#a9776a", "#c9a598", "#5d3c36"]},
           {"parts": ["alcove columns", "alcove beam"], "pattern": "stone/marble", "palette": MARB},
           {"parts": ["alcove curtains"], "pattern": "fabrics/damask", "palette": "damask-green"},
           {"parts": ["room cornices"], "pattern": "stone/plaster", "palette": [GILT, "#e3c36a", "#a87c2a", "#efd88e"]},
           {"parts": ["room coves", "cabinet coves"], "within": [r4(CX - 4), r4(CZ - 4), r4(CX + 4), r4(CZ + 4)], "color": "#b9806c"},
           {"parts": ["room coves"], "within": [r4(q) for q in ROOMS["voltaire"]], "color": "#ecd48c"},
           {"parts": ["room coves", "cabinet coves"], "pattern": "stone/plaster", "palette": WHITE},
           {"parts": ["east ceiling"], "surface": "ceiling", "within": [r4(CON[0] + .4), r4(CON[1] + .4), r4(CON[2] - .4), r4(CON[3] - .4)], "pattern": "painted/sanssouci web", "at": [r4((CON[0] + CON[2]) / 2), r4((CON[1] + CON[3]) / 2)]},
           {"parts": ["east ceiling"], "surface": "ceiling", "within": [r4(CX - 3.2), r4(CZ - 3.2), r4(CX + 3.2), r4(CZ + 3.2)], "pattern": "painted/sanssouci sun", "at": [CX, CZ]},
           {"parts": ["east ceiling", "west ceiling", "vestibule ceiling"], "surface": "ceiling", "pattern": "painted/sanssouci stucco", "_about": "stuccoed ceilings, white and gold"},
           wall(CON, ROC, None, "the concert room: white and gold"),
           wall(ROOMS["audience"], "fabrics/damask", ["#a9808a", "#bc949c", "#cdaab0", "#7d5a62"], "the audience room: silk damask"),
           *[wall(ROOMS[r], "fabrics/damask", ["#8fa58a", "#a3b69c", "#b7c7ae", "#6f8569"], "the study: pale green silk") for r in ("study", "alcove")],
           wall(ROOMS["gallery"], ROC, ["#d9cfc6", "#e8e0d8", "#efeae2", "#b7a898", GILT], "the little gallery"),
           wall((-38.3, 13.6, -32.3, ZS), "painted/sanssouci voltaire", None, "the Voltaire room: yellow lacquer, flowers, fruit and birds"),
           wall((CX - 4.2, CZ - 4.2, CX + 4.2, CZ + 4.2), "painted/sanssouci cedar", None, "the library"),
           wall((-CX - 4.2, CZ - 4.2, -CX + 4.2, CZ + 4.2), "painted/sanssouci cedar", ["#b98d52", "#c79b60", "#9a7340"], "the Rothenburg room"),
           wall(ROOMS["guest 1"], ROC, ["#d8dfe2", "#e9eef0", "#f2f2ec", "#a8b4ba", "#b98a94"], "the first guest room: white with rose chinoiserie"),
           wall(ROOMS["guest 2"], "fabrics/stripes", ["#8fa6bd", "#dfe5ea", "#8fa6bd", "#dfe5ea"], "the second: blue and white"),
           wall(ROOMS["guest 3"], "fabrics/stripes", ["#b0566a", "#e6cdd0", "#b0566a", "#e6cdd0"], "the third: red and white stripe, hung with views"),
           {"parts": names("hall walls", "vestibule", "east walls", "west walls"), "surface": "wall", "side": "in", "within": [-8.55, r4(NF + .3), 8.55, 26], "pattern": "stone/marble", "palette": ["#d6d2c8", "#c4bfb4", "#a9a49a", "#e9e6dd"], "_about": "stucco marble, pale grey"},
           {"parts": names("hall walls"), "side": "out", "above": r4(E1), "pattern": "stone/ashlar fine", "palette": SAND, "_about": "the attic over the bow"},
           {"parts": names("east walls", "west walls", "hall walls", "kitchen wing walls", "ladies wing walls"), "surface": "floor", "pattern": "stone/ashlar fine", "palette": SAND, "_about": "the sills"},
           {"parts": ["dome", "eye windows", "eye window crests", "dome crown"], "pattern": "stone/plaster", "palette": SAND},
           {"parts": names("kitchen wing stairs", "ladies wing stairs", "great stair", "stair cheeks", "garden steps", "court steps", "wing steps", "loggia steps", "terrace copings", "herm", "bacchant", "putti"), "pattern": "stone/ashlar fine", "palette": SAND},
           {"parts": ["kind:moulding"], "pattern": "stone/plaster", "palette": SAND, "_about": "sandstone"},
           {"parts": names("court columns", "colonnade", "risalit attic", "hall attic top", "court gates"), "pattern": "stone/plaster", "palette": SAND},
           {"parts": names("palace terrace", "palace ground", "terrace ", "approach walls", "side ramps", "approach"), "pattern": "stone/ashlar fine", "palette": ["#c9b88f", "#b9a77d", "#a08f69", "#d8c9a2"]},
           {"parts": ["kitchen hood", "kitchen hood posts", "chimneys"], "pattern": "stone/plaster", "palette": WHITE},
           *[{"surface": "wall", "side": "in", "within": [min(s * XL, s * 76.6), WZ0 - .1, max(s * XL, s * 76.6), WZ1 + .1], "pattern": "stone/plaster", "palette": YELLOW, "_about": "the loggias at the wings' ends"} for s in SX],
           {"side": "in", "pattern": "stone/plaster", "palette": WHITE},
           {"parts": names("east walls", "west walls", "hall walls", "vestibule", "kitchen wing walls", "ladies wing walls"), "pattern": "stone/plaster", "palette": YELLOW, "_about": "the yellow stucco"}]}
paint.write({"web": (CW_, CD_), "sun": 5.4, "marble": (7.5, 4.9)})
write_json("assets/finishes/sanssouci.json", fin)
index_add(("Architecture", "architecture/sanssouci"), ("Finishes", "finishes/sanssouci"))
