# MALBORK CASTLE (Marienburg), Poland -- the Teutonic Order's capital on the Nogat, the largest brick castle in the world,
# REBUILT ON ITS SURVEY (2026-12-22): every building, wall, tower and moat where OpenStreetMap maps it
# (code/tools/archgen/osm/malbork.json, (c) OpenStreetMap contributors, ODbL 1.0), in a frame turned 38 degrees so the castle's
# own axes are the asset's: x "east" (the town), -x the Nogat, -z "north" (the Lower Castle), +z "south" (the High Castle).
#
# THE HIGH CASTLE (from about 1280): the convent's quadrangle on its surveyed outline (about 52 by 61 m), four wings round
# a court (27 by 32 m) with two storeys of pointed CLOISTER ARCADES, the CHAPTER HOUSE on three pillars on the upper
# floor of the north wing, the court's well; the MAIN TOWER in the court's north-east corner (OSM's tower part); ST MARY'S
# chancel run out east past the quadrangle, closed in three faces, the 8 m MADONNA in her gold niche on its east face, St
# Anne's chapel under it with its door; the KLESZA (priests') tower; corner turrets; the GDANISKO, the latrine tower,
# on its great arches at the end of its gallery (OSM: its outline, the gallery's line), striding over the moat on
# pointed arches from the stair turret at the quadrangle's south-west corner; the MILL across the west moat.
# THE MIDDLE CASTLE (14th century): three wings round its great court on their surveyed U, the GREAT REFECTORY in the west
# wing (30 by 15 m inside, three granite pillars carrying its PALM VAULT, raised over its cellars, its porch and stair from
# the court), the guest wings, the gate through the north wing; the GRAND MASTER'S PALACE at the west wing's south end over
# the river (its outline from OSM): the tall block with the SUMMER and WINTER REFECTORIES, each vaulted from one pillar,
# the crenellated top, its turrets; its lower eastern part with the stairs.
# THE WALLS: the outer ring along the Nogat with the BRIDGE GATE (Brama Mostowa, its two towers) and round the High and
# Middle Castles (the Dietrich tower, the north gate), the inner river wall, the moats round the High Castle and between
# the castles, the covered bridge to the Lower Castle; THE LOWER CASTLE (the Vorburg): its ring of walls and towers
# (the MAIN GATE, the Powder, Three-sided and Maslanka towers), ST LAWRENCE's chapel, the KARWAN (the arsenal), the
# foundry, the smithy and the ranges on their outlines.
# WELL KNOWN, NOT RE-CHECKED: the Great Refectory 30.3 by 15.3 m on three pillars, the summer refectory 14 m square and
# 9.7 m high on one pillar, the Madonna 8 m, the Gdanisko's gallery about 60 m (OSM's line is 38 m from the quadrangle).
# ESTIMATED: the heights (the High Castle 19 m to the eaves, the main tower 45 m to its parapet, the palace 27 m, the Middle
# Castle 15.5 m, the walls 7-8 m), the moats' depths and widths, the floors' levels, the roofs' pitches.
# Walls on code/tools/archgen/curtain.py (walked through their towers, flights up from the wards); the quadrangle a `court`.
#     python3 code/tools/archgen/malbork.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, yaw_along
from osmplan import Site, ATTRIBUTION
from curtain import Works, Curtain, simplify, inside_poly, inset_world
from brickgothic import ccw, faces, place_openings, rows, stepped_gable, clip, dogleg_stair, POINTED, area2
from historicism import parapets
from neogothic import turret
from statuary import madonna, FACE_PX

S = Site("malbork", origin=(54.0397, 19.0280), yaw=-38)
D = Doc(); W = Works(D); A = D.add
GOTH = POINTED
Q = math.pi / 2
PANELS, GABLES = [], []          # (for the finishes: the gables' plastered panels, the gables)


def osm(fid):
    f = [f for f in S.features if f.id == fid]
    return f[0]


def op(w, sill, spr, head=GOTH, **kw):
    return {"width": w, "sill": sill, "springing": spr, "head": head, **kw}


def door(w=2.0, h=3.6, sill=0.0):
    return {"width": w, "sill": sill, "springing": r4(sill + h - .775 * w), "head": GOTH, "glass": False}


REF_Z = -91.5                                        # (the Great Refectory: the west wing south of here)
P_F1, P_F2 = 6.0, 16.0                               # (the palace's floors)
# THE VAULTED HALLS' GRIDS, set out first: the windows of the walls round them keep off their springings (a vault's
# foot needs the wall's full depth behind it, not a window -- archcheck's thrust rule), so the walls read them
RX0, RX1 = -50.6, -33.9                              # (the Great Refectory: two aisles of four bays)
RZ0, RZ1 = REF_Z + .5, -58.2
rx, rz = (RX1 - RX0) / 2, (RZ1 - RZ0) / 4
RXm = (RX0 + RX1) / 2
SX0, SX1, Z0_, Z1_ = -79.8, -66.2, -52.4, -35.2      # (the summer refectory)
WX0, WX1 = -65.2, -57.8                              # (the winter refectory)
SPRINGS = []                                         # [(x, z, y)]: the springings along the halls' walls
def spring_ring(xs, zs, y):
    SPRINGS.extend((x, z, y) for x in xs for z in zs if x in (xs[0], xs[-1]) or z in (zs[0], zs[-1]))
spring_ring([RX0, RXm, RX1], [RZ0 + rz * k for k in range(5)], 9.4)
for x0_, x1_ in ((SX0, SX1), (WX0, WX1)): spring_ring([x0_, (x0_ + x1_) / 2, x1_], [Z0_, (Z0_ + Z1_) / 2, Z1_], P_F1 + 5.0)


def clear_springs(P, faces_, y0, splits):
    """move the windows off the springings (each tier's base from y0 and splits): a window whose head reaches the
    springing's height and whose side is within .4 m of it slides clear, or goes if it then meets another opening"""
    F = faces(P)
    for i, tiers in faces_.items():
        m, e, n, L = F[int(i)]
        base = y0
        for k, tier in enumerate(tiers):
            ops = tier["openings"]
            for o in list(ops):
                if o.get("glass") is False: continue                                     # (doors stay)
                lo, hi = base + o.get("sill", 0), base + o.get("springing", 0) + o["width"] / 2 + .2
                for x, z, y in SPRINGS:
                    if not (lo < y + 1.6 and hi > y - .2): continue
                    dx, dz = x - m[0], z - m[1]
                    if abs(dx * n[0] + dz * n[1]) > 3.0: continue
                    along = dx * e[0] + dz * e[1]
                    if abs(along - o["at"]) >= o["width"] / 2 + .4: continue
                    sgn = 1 if o["at"] >= along else -1
                    o["at"] = r4(along + sgn * (o["width"] / 2 + .45))
                ok = abs(o["at"]) + o["width"] / 2 < L / 2 - .3 and not any(
                    q is not o and abs(q["at"] - o["at"]) < (q["width"] + o["width"]) / 2 + .3 for q in ops)
                if not ok or any(lo < y + 1.6 and hi > y - .2 and abs((x - m[0]) * n[0] + (z - m[1]) * n[1]) <= 3.0 and
                                 abs((x - m[0]) * e[0] + (z - m[1]) * e[1] - o["at"]) < o["width"] / 2 + .4 for x, z, y in SPRINGS):
                    ops.remove(o)
            base += tier.get("h", 0)
    return faces_


def tiers_for(P, H, per_face, splits=None):
    """an enclosure's faces: per_face(i, mid, e, n, L) -> list of openings (one tier the whole height), or a list of
    tiers when `splits` (heights) are given: per_face returns [ops_tier0, ops_tier1, ...]"""
    F = faces(P); out = {}
    for i, (m, e, n, L) in enumerate(F):
        o = per_face(i, m, e, n, L)
        if splits is None: out[str(i)] = [{"openings": o}]
        else: out[str(i)] = [{"h": h, "openings": o[k]} for k, h in enumerate(splits)] + [{"openings": o[len(splits)]}]
    return out


def enclosure(name, P, y0, H, per_face, t=1.5, splits=None, interior=True, about=None, **kw):
    P = ccw(P)
    A(name, {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "thickness": t, "height": r4(H), "glass": True,
             "interior": interior, "tiers": [{"openings": []}], "faces": clear_springs(P, tiers_for(P, H, per_face, splits), y0, splits), "at": [[0, r4(y0), 0, 0]], **kw}, about=about)
    return P


def roof_along(name, a, b, width, y, pitch, form="gable", overhang=.35, about=None):
    """a roof whose ridge runs from a to b (its middle line), `width` across"""
    L = math.dist(a, b)
    A(name, {"type": "roof", "form": form, "width": r4(width), "length": r4(L), "pitch": pitch, "overhang": overhang,
             "at": [[r4((a[0] + b[0]) / 2), r4(y), r4((a[1] + b[1]) / 2), r4(math.atan2(b[0] - a[0], b[1] - a[1]))]]}, about=about)


def gable(name, mid, out, w, h, y, steps=5, about=None):
    names = stepped_gable(A, name, mid, math.atan2(out[0], out[1]), w, h, y, steps=steps, about=about)
    GABLES.append(names[0]); PANELS.extend(names[1:])


def prism(name, P, y0, h, about=None, **kw):
    P = ccw(P)
    A(name, {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": r4(h), "at": [[0, r4(y0), 0, 0]], **kw}, about=about)



def shafts(name, xs, zs, y0, h, about="its wall shafts: the vault's ribs come down the walls on slender shafts"):
    """the wall shafts under a vault's springing round its edge (the grid's outer points xs x zs)"""
    pts = [(x, z) for x in xs for z in zs if x in (xs[0], xs[-1]) or z in (zs[0], zs[-1])]
    A(name, {"type": "column", "radius": .22, "height": r4(h), "sides": 6, "at": [[r4(x), r4(y0), r4(z), 0] for x, z in pts]}, about=about)

def obb(pts):
    """the smallest rectangle round an outline: (centre, unit along its long side, long, short)"""
    best = None
    for i in range(len(pts)):
        a, b = pts[i - 1], pts[i]; L = math.dist(a, b)
        if L < .5: continue
        ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        us = [p[0] * ux + p[1] * uz for p in pts]; vs = [-p[0] * uz + p[1] * ux for p in pts]
        Ar = (max(us) - min(us)) * (max(vs) - min(vs))
        if best is None or Ar < best[0]:
            cu, cv = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
            best = (Ar, (cu * ux - cv * uz, cu * uz + cv * ux), (ux, uz), max(us) - min(us), max(vs) - min(vs))
    _, c, u, l1, l2 = best
    if l2 > l1: u, l1, l2 = (-u[1], u[0]), l2, l1
    return c, u, l1, l2


def rect_pts(c, u, l1, l2):
    v = (-u[1], u[0])
    return [(c[0] + s * u[0] * l1 / 2 + t * v[0] * l2 / 2, c[1] + s * u[1] * l1 / 2 + t * v[1] * l2 / 2) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def side_of(P, q):
    """which side of the open line P the point q lies on, as Curtain's `inside` reads it"""
    best = None
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz
        t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2))
        d = math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dz)
        if best is None or d < best[0]: best = (d, a, (dx, dz))
    _, a, (dx, dz) = best
    return "right" if (q[0] - a[0]) * (-dz) + (q[1] - a[1]) * dx > 0 else "left"


# ================================================================================================ THE GROUND
def poly_dist(q, P):
    d = 1e9
    for i in range(len(P)):
        a, b = P[i - 1], P[i]; dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1e-9
        t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dz) / L2))
        d = min(d, math.hypot(q[0] - a[0] - t * dx, q[1] - a[1] - t * dz))
    return d


MOAT_Y = -4.5
MOATS = {   # (dry moats, as the survey's walls bound them)
    "north moat of the High Castle": [(-49.0, -32.8), (33.0, -32.8), (33.0, -18.5), (-49.0, -18.5)],   # (the palace's foot its north side)
    "west moat of the High Castle": [(-56.0, -18.5), (-43.5, -18.5), (-43.5, 74.0), (-56.0, 74.0)],
    "south moat": [(-44.0, 92.0), (-23.0, 89.0), (43.0, 78.5), (60.0, 74.0), (60.0, 97.0), (-2.0, 105.0), (-44.0, 111.0)],
    "east moat": [(57.0, 74.0), (77.0, 74.0), (77.0, -162.0), (57.0, -162.0)],
    "north moat of the Middle Castle": [(-50.0, -162.0), (57.0, -162.0), (57.0, -143.5), (-50.0, -143.5)],
}
LOWER_WEST = [(-77.0, -432.9), (-79.3, -415.7), (-84.7, -401.0), (-89.7, -387.6), (-86.4, -372.0), (-118.4, -158.1), (-116.7, -140.6)]


def bank_x(z):
    """the Nogat's bank: 12 m out from the river wall along the castles, 6 m off the Lower Castle's wall"""
    if z > -150: return -123.0
    P = LOWER_WEST[::-1]
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        if z1 <= z <= z0: return x0 + (x1 - x0) * (z - z0) / (z1 - z0) - 6.0
    return P[-1][0] - 6.0


def ground(x, z):
    h = 0.0
    for P in MOATS.values():
        if inside_poly((x, z), P): h = min(h, MOAT_Y * min(1.0, poly_dist((x, z), P) / 3.0))
    xb = bank_x(z)
    if x < xb: h = min(h, -min(4.5, (xb - x) * .45))
    return h


def terrain(name, x0, z0, x1, z1, cell, hole=None, about=None):
    nx, nz = int(round((x1 - x0) / cell)), int(round((z1 - z0) / cell))
    def v(i, j):
        x, z = x0 + i * cell, z0 + j * cell
        if hole and hole[0] < x < hole[2] and hole[1] < z < hole[3]: return "-"
        return f"{ground(x, z):.2f}".rstrip("0").rstrip(".")
    rows_ = [" ".join(v(i, j) for i in range(nx + 1)) for j in range(nz + 1)]
    W.add("ground", name, {"type": "terrain", "cell": cell, "origin": [r4(x0), r4(z0)], "heights": rows_, "base": -12, "bottom": False}, about=about)


FINE = (-140.0, -170.0, 80.0, 140.0)
terrain("castle ground", *FINE, 2.5, about="the castle's ground on the Nogat's east bank: the baileys and courts level, the dry MOATS round the High Castle, "
        "between the High and the Middle Castle, east and north of the Middle Castle, the bank falling to the river")
terrain("site ground", -260.0, -500.0, 170.0, 150.0, 10.0, hole=FINE, about="the Lower Castle's ground and the land round about, the Nogat's bank")
# the river as the viewer shows it (the game fills its pool: site.moat)
NOGAT = [(-260.0, 150.0), (-133.0, 150.0)] + [(bank_x(z) - 10.0, z) for z in range(140, -500, -20)] + [(-260.0, -500.0)]
prism("Nogat", NOGAT, -3.0, .1, about="the NOGAT, the Vistula's arm the castle stands over")

# ================================================================================================ THE HIGH CASTLE
HN = 6.4; HS = 3                                     # (its storeys: the cellar-level ground, the convent's floor, the top)
HC = [(-28.4, -4.3), (-3.0, -5.6), (22.5, -7.3), (24.9, 53.8), (-26.9, 54.6)]       # (OSM 975353: the quadrangle's corners)
HC = ccw(HC)
FH = faces(HC)
dep = []
for m, e, n, L in FH:
    dep.append(15.0 if n[1] < -.7 else 12.5 if n[0] > .7 else 13.5 if n[1] > .7 else 13.8)
gate_face = min(range(len(FH)), key=lambda i: math.dist(FH[i][0], (-15.7, -5.0)))
stair_face = max(range(len(FH)), key=lambda i: -FH[i][2][0])
ARC = {"every": 4.4, "width": 3.0, "springing": 2.6, "sill": 0, "end": 1.0, "head": GOTH}
A("high castle", {"type": "court", "plan": {"points": [[r4(x), r4(z)] for x, z in HC]}, "depths": [r4(d) for d in dep], "storeys": HS,
                  "storeyH": HN, "thickness": 1.6, "axis": 4.2, "winW": 1.4, "sill": 1.8, "winH": 2.8, "head": GOTH, "glass": True,
                  "doorW": 1.8, "doorH": 3.2, "stairFace": stair_face, "roof": False, "surroundCourt": False,
                  "gate": {"face": gate_face, "width": 3.2, "height": 4.6, "head": GOTH},
                  "arcade": [ARC, {**ARC, "sill": 1.0, "springing": 3.4}, None],
                  "at": [[0, 0, 0, 0]]},
  about="the HIGH CASTLE, the convent's quadrangle (from about 1280) on its surveyed outline: four brick wings of three storeys round "
        "the court, two storeys of pointed CLOISTER ARCADES round it, the gate in the north wing, the stair in the west")
EAVES = HN * HS
NW, NE, SE, SW = (-28.4, -4.3), (22.5, -7.3), (24.9, 53.8), (-26.9, 54.6)
def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def inward(a, b, d, c=(0.0, 25.0)):
    """the line a-b moved d toward c"""
    L = math.dist(a, b); n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
    if (c[0] - a[0]) * n[0] + (c[1] - a[1]) * n[1] < 0: n = (-n[0], -n[1])
    return (a[0] + n[0] * d, a[1] + n[1] * d), (b[0] + n[0] * d, b[1] + n[1] * d)
PH = 56
rise = lambda w: w / 2 * math.tan(math.radians(PH))
nA, nB = inward(NW, NE, 7.5); nB = lerp(nA, nB, 1.15)                     # (the north roof runs on into the chancel's)
roof_along("high castle north roof", nA, nB, 15.6, EAVES, PH, about="the steep tile roofs over the wings")
sA, sB = inward(SW, SE, 6.75)
roof_along("high castle south roof", sA, sB, 14.1, EAVES, PH)
eA, eB = inward(NE, SE, 6.25); eA, eB = lerp(eA, eB, 7.5 / 61), lerp(eA, eB, 1 - 6.75 / 61)
roof_along("high castle east roof", eA, eB, 13.1, EAVES, PH)
wA, wB = inward(NW, SW, 6.9); wA, wB = lerp(wA, wB, 7.5 / 59), lerp(wA, wB, 1 - 6.75 / 59)
roof_along("high castle west roof", wA, wB, 14.4, EAVES, PH)
# the stepped gables at the north and south wings' ends
for nm_, a, b, d, out in (("high castle north-west gable", NW, NE, 15.0, (-1, 0)), ("high castle south-west gable", SW, SE, 13.5, (-1, 0)),
                          ("high castle south-east gable", SE, SW, 13.5, (1, 0))):
    p, _ = inward(a, b, d / 2)
    gable(nm_, (p[0] + out[0] * .1, p[1]), out, d + 1.1, rise(d + .7) + .6, EAVES, about="the STEPPED GABLES, blind lancet panels in them" if "north" in nm_ else None)
# the court: its paving and well
GARTH = [(-14.6, 10.1), (11.1, 8.7), (12.5, 40.3), (-13.2, 41.5)]
prism("high castle court paving", GARTH, -.3, .32, about="the court's paving")
A("high castle well", {"type": "prism", "plan": {"sides": 8, "radius": 1.5}, "height": 1.0, "at": [[-3.3, .02, 22.9, 0]]}, about="the court's WELL")
A("high castle well posts", {"type": "column", "radius": .14, "height": 2.6, "sides": 6, "at": [[r4(-3.3 + x), 1.02, r4(22.9 + z), 0] for x in (-1.05, 1.05) for z in (-1.05, 1.05)]})
A("high castle well roof", {"type": "roof", "form": "pyramid", "width": 3.2, "length": 3.2, "pitch": 45, "overhang": .2, "at": [[-3.3, 3.62, 22.9, 0]]})
# the CHAPTER HOUSE: the north wing's upper floor, west of the church, vaulted from three pillars
CHX0, CHX1, CHZ0, CHZ1 = -26.8, -26.8 + 4 * 4.55, -3.6, 8.2   # (bays of 4.55: its springings between the windows, 4.2 apart)
bx, bz = (CHX1 - CHX0) / 4, (CHZ1 - CHZ0) / 2
A("chapter house east wall", {"type": "wall", "width": r4(CHZ1 - CHZ0 + 1.2), "height": r4(HN - .35), "thickness": 1.0,
                              "openings": [{"at": r4((CHZ1 - CHZ0 + 1.2) / 2), **door(1.6, 3.0)}], "at": [[r4(CHX1 + .5), HN, r4((CHZ0 + CHZ1) / 2), math.pi / 2]]},
  about="the chapter house's east wall, the vault's end")
A("chapter house pillars", {"type": "column", "radius": .42, "height": 3.25, "sides": 8, "at": [[r4(CHX0 + bx * k), HN, r4((CHZ0 + CHZ1) / 2), 0] for k in (1, 2, 3)]},
  about="the CHAPTER HOUSE on the north wing's upper floor: three slender granite pillars")
SEGV = lambda r: {"profile": "segmental", "rise": r}
A("chapter house vault", {"type": "groin", "width": r4(bx), "length": r4(bz), "springing": r4(HN + 3.25), "top": r4(2 * HN - .35),
                          "across": SEGV(2.4), "along": SEGV(2.4), "at": [[r4(CHX0 + bx * (k + .5)), 0, r4(CHZ0 + bz * (j + .5)), 0] for k in range(4) for j in range(2)]},
  about="its star vault springing from them (here the groins and their ribs)")
A("chapter house ribs", {"type": "ribs", "on": "chapter house vault", "width": .3, "depth": .22})
shafts("chapter house shafts", [CHX0 + bx * k for k in range(5)], [CHZ0, (CHZ0 + CHZ1) / 2, CHZ1], HN, 3.25)

# THE MAIN TOWER in the court's north-east corner (OSM 698944532)
TX0, TX1, TZ0, TZ1, TH = 12.7, 22.7, 6.5, 15.5, 45.0
TC = ((TX0 + TX1) / 2, (TZ0 + TZ1) / 2)
def tower_face(i, m, e, n, L):
    d = [{"at": 0, **door(1.4, 2.6)}] if n[0] < .7 else []          # (into the wing's rooms on both floors; not into the outer wall)
    return [d, d, d, []]
enclosure("main tower", [(TX0, TZ0), (TX1, TZ0), (TX1, TZ1), (TX0, TZ1)], 0, TH, tower_face, t=1.8, splits=[HN, HN, HN],
          about="the High Castle's MAIN TOWER, square, rising from the court's north-east corner over the roofs to 45 m; "
                "its lower storeys open into the wing's rooms")
tw_ops = []
for k in range(3):
    y = EAVES + 13.5 + 4.2 * k
    for out, half in (((1, 0), (TZ1 - TZ0) / 2), ((-1, 0), (TZ1 - TZ0) / 2), ((0, 1), (TX1 - TX0) / 2), ((0, -1), (TX1 - TX0) / 2)):
        hw = (TX1 - TX0) / 2 if out[0] else (TZ1 - TZ0) / 2
        for u in (-2.2, 2.2):
            tw_ops.append((out, u, y))
by_out = {}
for out, u, y in tw_ops: by_out.setdefault(out, []).append((u, y))
for nm_, sz in (("main tower windows", (1.1, 3.4)),):
    pl = []
    for out, lst in by_out.items():
        hw = (TX1 - TX0) / 2 if out[0] else (TZ1 - TZ0) / 2
        mid = (TC[0] + out[0] * hw, TC[1] + out[1] * ((TZ1 - TZ0) / 2))
        if out[0]: mid = (TC[0] + out[0] * (TX1 - TX0) / 2, TC[1])
        yaw = math.atan2(out[0], out[1]); c, s = math.cos(yaw), math.sin(yaw)
        for u, y in lst:
            pl.append([r4(mid[0] + u * c + .05 * s), r4(y), r4(mid[1] - u * s + .05 * c), r4(yaw)])
    from brickgothic import lancet
    A(nm_, {"type": "screen", "outline": lancet(*sz), "t": .1, "at": pl}, about="its lancet windows and loops, dark in the deep brick")
parapets(A, "main tower parapet", [(TX0, TZ0), (TX1, TZ0), (TX1, TZ1), (TX0, TZ1)], TH, h=1.6, step=1.8, t=.6)
A("main tower helm", {"type": "roof", "form": "pyramid", "width": r4(TX1 - TX0 - 1.4), "length": r4(TZ1 - TZ0 - 1.4), "pitch": 72, "overhang": 0,
                      "at": [[r4(TC[0]), TH, r4(TC[1]), 0]]}, about="its steep tiled helm inside the battlements")
# the corner turrets (OSM's tower parts at the north-west corner and the west face)
turret(A, "high castle turrets", [(-26.6, 0, -2.0), (-26.6, 0, 9.3)], W=4.0, H=26.0, sides=8, blind=EAVES + .5, every=3.4,
       spire={"kind": "pinnacle", "rise": 7.0, "sides": 8}, about="the slender corner TURRETS, their brick spires")

# ST MARY'S CHANCEL out east (after 1309-44, OSM 975353's eastern arm), St Anne's chapel under it, the MADONNA
CH = [(21.6, -8.6), (38.5, -8.6), (43.2, -3.8), (43.2, 4.4), (38.5, 9.2), (21.6, 9.2)]
CHH = 20.0
def chancel_face(i, m, e, n, L):
    if n[0] < -.7: return [[], []]                                      # (inside the quadrangle's wall)
    if n[0] > .7: return [[], []]                                       # (the Madonna's face)
    low = rows(L, 4.2, op(1.2, 2.2, 4.6), end=2.0) if L > 6 else []
    if n[1] > .7: low = [o for o in low if abs(o["at"] - 2.1) > 2.0] + [{"at": 2.1, **door(2.2, 4.2)}]     # (St Anne's south door)
    high = rows(L, 4.2, op(2.2, 1.5, 7.6, tracery={"lights": 2}), end=2.0) if L > 6 else [{"at": 0, **op(1.8, 1.5, 7.2, tracery={"lights": 2})}]
    return [low, high]
enclosure("st mary's chancel", CH, 0, CHH, chancel_face, t=1.6, splits=[8.0],
          about="ST MARY'S CHURCH's CHANCEL run out east past the quadrangle, closed in three faces, its tall traceried windows; ST ANNE'S CHAPEL, the Grand Masters' burial chapel, under it with its door")
CR = EAVES + rise(15.6)                              # (its ridge level with the wings')
A("st mary's chancel roof", {"type": "roof", "form": "hip", "width": 18.6, "length": 25.4, "pitch": r4(math.degrees(math.atan((CR - CHH) / 9.3))),
                             "overhang": .35, "chamfer": 4.7, "at": [[30.7, CHH, .3, Q]]},
  about="its tile roof carried at the wings' ridge, hipped round the three faces of its east end")
AX = 43.2
A("madonna niche", {"type": "box", "width": .5, "length": 4.6, "height": 10.5, "at": [[r4(AX + .05), 6.8, .3, 0]]}, about="the niche: gold-ground mosaic behind the Virgin")
A("madonna ledge", {"type": "box", "width": 1.6, "length": 3.6, "height": .5, "at": [[r4(AX + .6), 6.8, .3, 0]]})
for k, v in madonna((r4(AX + .6), 7.3, .3), scale=4.4, face=FACE_PX, stone="painted", style="gothic", seed=3).items():
    A(k, v, about="the MADONNA, 8 m, her mosaic (restored 2016)" if k == "virgin" else None)
# the KLESZA (priests') tower at the chancel's north-east (OSM 698944531)
kl = ccw([tuple(p) for p in simplify(osm(698944531).outer, .5, True)])
prism("klesza tower", kl, 0, 24.0, about="the KLESZA TOWER, the priests' tower, against the chancel's north side")
kc = obb(kl)
A("klesza tower roof", {"type": "roof", "form": "pyramid", "width": r4(kc[3] + .4), "length": r4(kc[2] + .4), "pitch": 58, "overhang": .2,
                        "at": [[r4(kc[0][0]), 24.0, r4(kc[0][1]), r4(math.atan2(kc[1][0], kc[1][1]))]]})

# THE GDANISKO: the stair turret at the quadrangle's south-west corner, the gallery on its arches, the tower (OSM 1395191028)
GY = 12.8                                                                 # (the gallery's floor: the quadrangle's top storey)
TS = (-28.4, 56.9); TR = 2.9
gd = ccw([tuple(p) for p in simplify(osm(1395191028).outer, .5, True)])
GC = (sum(p[0] for p in gd) / 4, sum(p[1] for p in gd) / 4)
GE = (-52.75, GC[1])                                                      # (the gallery meets its east face)
gdir = ((GE[0] - TS[0]) / math.dist(TS, GE), (GE[1] - TS[1]) / math.dist(TS, GE))
deca = [(TS[0] + TR * math.sin((k + .5) * math.tau / 10), TS[1] + TR * math.cos((k + .5) * math.tau / 10)) for k in range(10)]
def turret_face(i, m, e, n, L):
    low = [{"at": 0, **door(1.2, 2.4)}] if n[1] > .8 else []
    high = [{"at": 0, **door(1.2, 2.4)}] if n[0] * gdir[0] + n[1] * gdir[1] > .9 else []
    return [low, high]
enclosure("gdanisko stair turret", deca, 0, 24.0, turret_face, t=.8, splits=[GY],
          about="the stair turret at the quadrangle's south-west corner, its newel stair up to the Gdanisko's gallery")
A("gdanisko stair turret ground", {"type": "prism", "plan": {"sides": 10, "radius": r4(TR - .4)}, "height": .15, "at": [[TS[0], 0, TS[1], 0]]})
A("gdanisko stair turret stair", {"type": "spiral-stair", "radius": 2.05, "newel": .15, "turn": 28, "top": r4(GY - .15), "steps": round((GY - .15) / .19), "soffit": .2,
                                  "landing": 0, "at": [[TS[0], .15, TS[1], r4(math.atan2(gdir[0], gdir[1]) - 1.082)]]})   # (its top tread at the gallery's door)
A("gdanisko stair turret roof", {"type": "pinnacle", "w": r4(2 * TR + .6), "h": .3, "s": 6.5, "sides": 10, "at": [[TS[0], 24.0, TS[1], 0]]})
g0 = (TS[0] + gdir[0] * (TR - .7), TS[1] + gdir[1] * (TR - .7)); g1 = (GE[0] + gdir[0] * .5, GE[1] + gdir[1] * .5)
GL = math.dist(g0, g1); gm = ((g0[0] + g1[0]) / 2, (g0[1] + g1[1]) / 2); gy = yaw_along(*gdir)
nar = 5
A("gdanisko bridge", {"type": "wall", "width": r4(GL), "height": r4(GY - .4 - MOAT_Y), "thickness": 4.6, "at": [[r4(gm[0]), MOAT_Y, r4(gm[1]), r4(gy)]],
                      "openings": [{"at": r4(GL * (k + .5) / nar), "width": 4.4, "sill": 0, "springing": 9.2, "head": GOTH, "glass": False} for k in range(nar)]},
  about="the GDANISKO's bridge: tall pointed arches striding over the moat and the parcham")
A("gdanisko gallery floor", {"type": "box", "width": r4(GL), "length": 4.0, "height": .4, "at": [[r4(gm[0]), r4(GY - .4), r4(gm[1]), r4(gy)]], "walked": True})
grect = [(gm[0] + s * gdir[0] * GL / 2 + t * -gdir[1] * 2.3, gm[1] + s * gdir[1] * GL / 2 + t * gdir[0] * 2.3) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
def gallery_face(i, m, e, n, L):
    if L < 6: return [{"at": 0, **door(1.3, 2.5)}]
    return rows(L, 3.0, op(.6, 1.2, 2.2), end=1.5)
enclosure("gdanisko gallery", grect, GY, 3.6, gallery_face, t=.6, about="the covered GALLERY to the Gdanisko, its small windows")
roof_along("gdanisko gallery roof", g0, g1, 5.4, GY + 3.6, 45)
GDH = 23.0
def gdanisko_face(i, m, e, n, L):
    arches = [{"at": r4(s * L / 4), "width": r4(L / 2 - 2.4), "sill": 0, "springing": 7.6, "head": GOTH, "glass": False} for s in (-1, 1)]
    up = rows(L, 2.6, op(.7, 1.6, 3.4), end=1.6)
    if n[0] > .8: up = [o for o in up if abs(o["at"] - 0) > 1.6] + [{"at": 0, **door(1.4, 2.6)}]
    return [arches, up]
enclosure("gdanisko", gd, 0, GDH, gdanisko_face, t=1.4, splits=[GY],
          about="the GDANISKO (dansker), the latrine and last refuge tower, standing on its great arches at the gallery's end")
A("gdanisko floor", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in inset_world(gd, 1.4)]}, "height": .4, "at": [[0, r4(GY - .4), 0, 0]]})
gdo = obb(gd)
A("gdanisko roof", {"type": "roof", "form": "hip", "width": r4(gdo[3] + .6), "length": r4(gdo[2] + .6), "pitch": 55, "overhang": .3,
                    "at": [[r4(gdo[0][0]), GDH, r4(gdo[0][1]), r4(math.atan2(gdo[1][0], gdo[1][1]))]]})
# the MILL across the west moat (OSM 62682254)
ml = ccw([tuple(p) for p in osm(62682254).outer[:4]])
prism("mill", ml, MOAT_Y, 9.0 - MOAT_Y, about="the castle MILL astride the mill race in the west moat")
mo = obb(ml)
A("mill roof", {"type": "roof", "form": "gable", "width": r4(mo[3] + .5), "length": r4(mo[2] + .5), "pitch": 50, "overhang": .25,
                "at": [[r4(mo[0][0]), 9.0, r4(mo[0][1]), r4(math.atan2(mo[1][0], mo[1][1]))]]})
# the gardener's house in the south parcham (OSM 262053793)
dg = ccw([tuple(p) for p in osm(262053793).outer[:4]]); do_ = obb(dg)
prism("gardener's house", dg, 0, 5.5); A("gardener's house roof", {"type": "roof", "form": "gable", "width": r4(do_[3] + .5), "length": r4(do_[2] + .5), "pitch": 50, "overhang": .25,
                                                                   "at": [[r4(do_[0][0]), 5.5, r4(do_[0][1]), r4(math.atan2(do_[1][0], do_[1][1]))]]})

# ================================================================================================ THE MIDDLE CASTLE
MH, MF = 19.0, 7.5                                   # (eaves, level with the High Castle's, over the river wall in the Nogat view; the upper floor)
MT = 2.0
U = ccw([(-53.6, -56.2), (-49.0, -132.1), (35.9, -127.0), (42.1, -40.3), (22.3, -39.4), (21.9, -46.1), (27.5, -46.5), (21.4, -113.2),
         (-30.2, -116.1), (-32.6, -55.4)])                                # (OSM 122122611, its buttresses smoothed)
GATE_X = 1.2
def u_face(i, m, e, n, L):
    a = (m[0] - e[0] * L / 2, m[1] - e[1] * L / 2)
    pos = lambda u: (a[0] + e[0] * (u + L / 2), a[1] + e[1] * (u + L / 2))
    out = []
    west = abs(n[0]) > .9 and m[0] < -20
    if west:                                       # (the refectory's tall windows in its stretch; two storeys north of it)
        for k in range(int(L // 2.4)):
            u = -L / 2 + 2.4 * (k + .5); p = pos(u)
            if p[1] > REF_Z + 1.5 and p[1] < -58.0:
                if k % 2 == 0: out.append({"at": r4(u), **op(2.0, 4.6, 12.4, tracery={"lights": 2})})
            elif p[1] < REF_Z - 1.0 and p[1] > -130:
                if k % 4 == 1: out.append({"at": r4(u), **op(1.1, 2.0, 4.6)})
                if k % 4 == 3: out.append({"at": r4(u), **op(1.6, 9.6, 12.6)})
        if n[0] > 0:                               # (the court side: the refectory's door, up its porch's stair)
            u = ((-72.0 - a[1]) / e[1]) - L / 2 if abs(e[1]) > .5 else 0
            out = [o for o in out if abs(o["at"] - u) > 2.2] + [{"at": r4(u), **door(2.2, 3.8, sill=3.0)}]
        return out
    if L < 9: return [{"at": 0, **op(1.1, 2.0, 4.6)}] if L > 4 else []
    court = (n[1] > .7 and m[1] < -100) or (n[0] < -.7 and m[0] > 0) or (n[1] < -.7 and m[1] > -60)
    for k in range(int((L - 3) // 2.5)):
        u = -L / 2 + 1.5 + 2.5 * (k + .5)
        if k % 4 == 1: out.append({"at": r4(u), **op(1.1, 2.0, 4.6)})
        if k % 4 == 3: out.append({"at": r4(u), **op(1.6, 9.6, 12.6)})
    if abs(n[1]) > .7 and m[1] < -110:             # (the north wing: the gate passage through it)
        u = (GATE_X - a[0]) / e[0] - L / 2
        out = [o for o in out if abs(o["at"] - u) > 3.0] + [{"at": r4(u), **door(3.4, 4.8)}]
    if court:                                      # (doors from the court into the wings)
        for f in (.2, .45, .7):
            u = -L / 2 + L * f
            out = [o for o in out if abs(o["at"] - u) > 2.0] + [{"at": r4(u), **door(1.8, 3.2)}]
    return out
enclosure("middle castle", U, 0, MH, u_face, t=MT,
          about="the MIDDLE CASTLE (14th century) on its surveyed U: three brick wings round the great court -- the GREAT REFECTORY in the west wing, "
                "the guests' halls north and east, the gate through the north wing")
UI = inset_world(U, MT)
west_part = clip(UI, (-10.0, 0.0), (-10.0, 1.0))                 # (x <= -10)
northwest = clip(west_part, (1.0, REF_Z), (0.0, REF_Z))         # (z <= REF_Z)
refect = clip(west_part, (0.0, REF_Z), (1.0, REF_Z))
east_part = clip(UI, (-10.0, 1.0), (-10.0, 0.0))
# the stair to the upper floor: a dog-leg in the north wing, east of the gate
st, (wc, wl, ww) = dogleg_stair((10.0, -125.95), (1, 0), (0, 1), 0.0, MF)
for nm_, P in (("middle castle floor", east_part), ("middle castle floor 2", northwest)):
    P = ccw(P)
    pl = {"points": [[r4(x), r4(z)] for x, z in P]}
    if inside_poly(wc, P): pl["well"] = {"rect": [r4(wl), r4(ww)], "at": [r4(wc[0]), r4(wc[1])]}
    A(nm_, {"type": "prism", "plan": pl, "height": .35, "at": [[0, r4(MF - .35), 0, 0]]})
A("middle castle stair", st, about="the stair to the upper floor")
prism("great refectory floor", refect, 0, 3.0, about="the GREAT REFECTORY raised over its cellars")
A("great refectory partition", {"type": "wall", "width": 22.0, "height": MH, "thickness": 1.0, "at": [[-41.0, 0, REF_Z, 0]]})
# its palm vault: three granite pillars down the middle, two aisles of four bays
A("great refectory pillars", {"type": "column", "radius": .32, "height": 6.4, "sides": 8, "at": [[r4(RXm), 3.0, r4(RZ0 + rz * k), 0] for k in (1, 2, 3)]},
  about="the GREAT REFECTORY (about 1320-37, 30 by 15 m): three slender granite pillars")
A("great refectory vault", {"type": "groin", "width": r4(rx), "length": r4(rz), "springing": 9.4, "top": 14.6, "across": SEGV(3.8), "along": SEGV(3.8),
                            "at": [[r4(RX0 + rx * (j + .5)), 0, r4(RZ0 + rz * (k + .5)), 0] for j in range(2) for k in range(4)]},
  about="its PALM VAULT fanning from the pillars' heads")
A("great refectory ribs", {"type": "ribs", "on": "great refectory vault", "width": .35, "depth": .25})
shafts("great refectory shafts", [RX0, RXm, RX1], [RZ0 + rz * k for k in range(5)], 3.0, 6.4)
# its porch and stair from the court (OSM 261513978)
PZ = -72.0
# the buttresses between its tall windows on the court side, at the vault's springings
wface_x = lambda z: -32.6 - (2.4 / 60.7) * (z + 55.4)
A("great refectory buttresses", {"type": "box", "width": 1.3, "length": 1.1, "height": r4(MH - 2.5),
                                 "at": [[r4(wface_x(RZ0 + rz * k) + .6), 0, r4(RZ0 + rz * k), r4(math.atan2(-2.4, -60.7) - math.pi)] for k in (1, 3, 4)]},
  about="the buttresses between the refectory's windows")
pxw = -32.3                                          # (into the wall's face: no gap at the door)
A("great refectory porch", {"type": "box", "width": 4.0, "length": 5.0, "height": 3.0, "walked": True, "at": [[r4(pxw + 2.0), 0, PZ, 0]]},
  about="the refectory's porch, its stair up from the court")
from stairs import top_flight
A("great refectory porch stair", top_flight(pxw + 4.0, PZ, "-x", 0.0, 3.0, 1.6)[0])
# the roofs: the west wing's (the widest, the highest), the north wing's into it, the east wing's into the north's
MP = 52
wwA, wwB = (-40.0, -132.6), (-43.4, -56.2)
roof_along("middle castle west roof", wwA, wwB, 21.0, MH, MP, about="the Middle Castle's steep tile roofs")
roof_along("middle castle north roof", (-40.0, -122.0), (36.4, -119.8), 16.0, MH, MP)
roof_along("middle castle east roof", (28.6, -120.6), (34.8, -40.0), 14.8, MH, MP)
gable("middle castle north-east gable", (36.4, -119.6), (1, 0), 15.6, 16.0 / 2 * math.tan(math.radians(MP)) + .9, MH)
gable("middle castle east wing gable", (32.2, -39.75), (0, 1), 15.6, 14.8 / 2 * math.tan(math.radians(MP)) + .9, MH)
gable("middle castle west wing gable", (-39.6, -132.3), (0, -1), 19.8, 21.0 / 2 * math.tan(math.radians(MP)) + .9, MH, steps=6)

# THE GRAND MASTER'S PALACE (1383-99, OSM 261512837): the tall block over the river, its lower part toward the court
PB = [(-81.6, -54.2), (-56.0, -54.6), (-56.0, -33.4), (-81.8, -33.6)]
PE = [(-57.5, -57.2), (-27.3, -56.6), (-30.3, -33.2), (-57.5, -33.4)]
PBH, PEH = 27.0, 19.5
DZ = -44.0                                            # (the doors between the two parts)
def pal_face(i, m, e, n, L):
    a = (m[0] - e[0] * L / 2, m[1] - e[1] * L / 2)
    if n[0] > .7:                                     # (the east face, against the lower part: the doors through)
        u = (DZ - a[1]) / e[1] - L / 2
        return [[{"at": r4(u), **door(1.8, 3.4)}], [{"at": r4(u), **door(1.8, 3.4)}], [{"at": r4(u), **door(1.8, 3.4)}], []]
    return [rows(L, 3.4, op(1.0, 2.4, 4.4), end=2.0),
            rows(L, 3.0, op(2.0, 1.0, 7.4, tracery={"lights": 2, "rows": 2}), end=1.8),
            rows(L, 3.0, op(1.3, 1.6, 4.2), end=1.8),
            rows(L, 1.5, op(.45, .9, 2.4, head={"profile": "flat"}), end=1.2)]
enclosure("grand master's palace", PB, 0, PBH, pal_face, t=1.8, splits=[P_F1, P_F2 - P_F1, 7.0],
          about="the GRAND MASTER'S PALACE (1383-99) over the Nogat: its SUMMER and WINTER REFECTORIES behind the tall traceried windows of the "
                "main floor, the Grand Master's rooms over them, the loopholed defensive gallery under the battlements")
def pale_face(i, m, e, n, L):
    a = (m[0] - e[0] * L / 2, m[1] - e[1] * L / 2)
    if n[0] < -.7:
        u = (DZ - a[1]) / e[1] - L / 2
        return [[{"at": r4(u), **door(1.8, 3.4)}], [{"at": r4(u), **door(1.8, 3.4)}], [{"at": r4(u), **door(1.8, 3.4)}]]
    if n[1] < -.7 and m[0] < -40: return [[], [], []]                       # (against the west wing)
    g = rows(L, 3.6, op(1.0, 2.2, 4.4), end=2.0)
    if n[0] > .7: g = [o for o in g if abs(o["at"]) > 2.2] + [{"at": 0, **door(2.2, 3.8)}]
    return [g, rows(L, 3.6, op(1.6, 1.4, 7.0), end=2.0), rows(L, 3.6, op(1.1, 1.0, 2.6), end=2.0)]
enclosure("palace east part", PE, 0, PEH, pale_face, t=1.5, splits=[P_F1, P_F2 - P_F1],
          about="the palace's eastern part toward the court: the entrance, the stairs, the Grand Master's chapel and chambers")
PBI = inset_world(ccw(PB), 1.8); PEI = inset_world(ccw(PE), 1.5)
s1, (w1c, w1l, w1w) = dogleg_stair((-54.5, -55.0), (1, 0), (0, 1), 0.0, P_F1)
s2, (w2c, w2l, w2w) = dogleg_stair((-54.5, -35.6), (1, 0), (0, -1), P_F1, P_F2 - P_F1)
for nm_, P, y, wl_ in (("palace floor", PBI, P_F1, None), ("palace floor 2", PBI, P_F2, None),
                       ("palace east floor", PEI, P_F1, (w1c, w1l, w1w)), ("palace east floor 2", PEI, P_F2, (w2c, w2l, w2w))):
    pl = {"points": [[r4(x), r4(z)] for x, z in ccw(P)]}
    if wl_: pl["well"] = {"rect": [r4(wl_[1]), r4(wl_[2])], "at": [r4(wl_[0][0]), r4(wl_[0][1])]}
    A(nm_, {"type": "prism", "plan": pl, "height": .35, "at": [[0, r4(y - .35), 0, 0]]})
A("palace stair", s1, about="the palace's stairs"); A("palace stair 2", s2)
# the summer refectory (west, lit on three sides) and the winter refectory, each vaulted from one pillar
A("palace partition", {"type": "wall", "width": r4(Z1_ - Z0_ + .4), "height": r4(P_F2 - P_F1 - .35), "thickness": 1.0,
                       "openings": [{"at": r4((Z1_ - Z0_ + .4) / 2), **door(1.8, 3.4)}], "at": [[-65.7, P_F1, r4((Z0_ + Z1_) / 2), Q]]})
for nm_, x0, x1, ab in (("summer refectory", SX0, SX1, "the SUMMER REFECTORY, 14 m square, its star vault from ONE granite pillar"),
                        ("winter refectory", WX0, WX1, "the WINTER REFECTORY, warmed from below, its vault from one pillar")):
    cx, cz = (x0 + x1) / 2, (Z0_ + Z1_) / 2
    A(f"{nm_} pillar", {"type": "column", "radius": .45, "height": 5.0, "sides": 8, "at": [[r4(cx), P_F1, r4(cz), 0]]}, about=ab)
    A(f"{nm_} vault", {"type": "groin", "width": r4((x1 - x0) / 2), "length": r4((Z1_ - Z0_) / 2), "springing": r4(P_F1 + 5.0), "top": r4(P_F2 - .35),
                       "across": SEGV(min(3.2, (x1 - x0) / 4 - .05)), "along": SEGV(min(3.2, (x1 - x0) / 4 - .05)),
                       "at": [[r4(cx + sx * (x1 - x0) / 4), 0, r4(cz + sz * (Z1_ - Z0_) / 4), 0] for sx in (-1, 1) for sz in (-1, 1)]})
    shafts(f"{nm_} shafts", [x0, cx, x1], [Z0_, cz, Z1_], P_F1, 5.0)
    A(f"{nm_} ribs", {"type": "ribs", "on": f"{nm_} vault", "width": .3, "depth": .22})
pbo = ((-81.7 + -56.0) / 2, (-54.4 + -33.5) / 2)
parapets(A, "palace battlements", [(-81.6, -54.2), (-56.0, -54.6), (-56.0, -33.4), (-81.8, -33.6)], PBH, h=1.6, step=1.6, t=.6)
A("palace roof", {"type": "roof", "form": "hip", "width": 22.2, "length": 17.4, "pitch": 40, "overhang": 0.0, "at": [[r4(pbo[0]), PBH, r4(pbo[1]), Q]]})
turret(A, "palace turrets", [(-81.0, 20.5, -53.6), (-81.2, 20.5, -34.2)], W=2.6, H=12.0, sides=8, blind=6.5, every=4.0,
       spire={"kind": "pinnacle", "rise": 4.5, "sides": 8}, about="the palace's slender corner turrets over the river")
roof_along("palace east roof", (-58.0, -45.0), (-27.8, -44.9), 23.6, PEH, 48, form="gable")
gable("palace east gable", (-28.6, -44.9), (1, 0), 24.2, 23.6 / 2 * math.tan(math.radians(48)) + .8, PEH, steps=6)

# ================================================================================================ THE WALLS
def curtain(name, P, ward, **kw):
    return Curtain(W, name, P, closed=False, ref="centre", inside=side_of(P, ward), ground=0.0, **kw)
R1P = [(-49.8, -126.5), (-69.8, -126.5), (-81.5, -123.7), (-91.7, -122.6), (-98.0, -117.6), (-100.7, -114.2), (-106.0, -92.8), (-110.9, 2.3),
       (-111.4, 16.5), (-111.2, 30.6), (-106.7, 90.7), (-98.2, 118.2), (-92.5, 124.2), (-74.5, 130.3), (-55.3, 129.6), (-50.8, 125.4), (-48.5, 107.7), (-52.0, 90.4)]
R1 = curtain("river wall", R1P, (-80.0, 0.0), T=2.2, H=7.0, sink=6.0,
             about="the OUTER WALL along the Nogat (OSM 'Zamek w Malborku'), walked, its towers, the BRIDGE GATE")
bn = R1.tower("Bridge Gate north tower", (-114.5, 25.8), R=4.6, kind="round", e=2.8, stair=True, over=7.5, upper=1, roof="cone",
              about="the BRIDGE GATE (Brama Mostowa, 1335-41): two massive towers flanking its pointed arches, once at the bridge over the Nogat")
bs = R1.tower("Bridge Gate south tower", (-114.0, 7.2), R=4.6, kind="round", e=2.8, stair=True, over=7.5, upper=1, roof="cone")
R1.gatehouse("Bridge Gate", bn, bs, back=7.0, front=3.0, top=7.0 + 6.0, roof_pitch=50, width=3.6, height=5.2)
rn = R1.tower("river tower north", (-98.5, -118.0), R=4.2, kind="round", stair=True, over=7.5, upper=1, roof="cone", about="the river wall's towers")
R1.tower("river tower 2", (-108.4, -45.0), R=3.4, kind="D", roof="low")
R1.tower("river tower 3", (-109.3, 60.0), R=3.4, kind="D", roof="low")
R1.tower("river tower south", (-97.0, 119.5), R=4.0, kind="round", roof="cone")
R1.tower("Sperlinek tower", (-49.7, 116.0), R=3.4, kind="D", roof="low")
R1.flights_auto(3)
R2P = [(-52.5, 85.5), (-23.0, 82.3), (43.2, 71.7), (47.2, 66.6), (45.7, 15.5), (52.3, 15.1), (50.4, -43.9), (45.8, -134.0), (44.1, -136.2),
       (5.6, -135.9), (-3.2, -136.6), (-43.5, -139.9), (-48.4, -139.0), (-49.0, -133.0)]
R2 = curtain("outer wall", R2P, (0.0, 0.0), T=2.2, H=8.0, sink=6.0,
             about="the OUTER WALL round the High and the Middle Castle, over the moats, walked, its towers and the north gate")
R2.tower("Dietrich tower", (45.3, 69.3), kind="square", size=(5.0, 1.6), roof="pyramid", about="the DIETRICH TOWER at the south-east corner")
R2.tower("east tower", (51.6, -41.0), kind="square", size=(6.0, 2.0), roof="pyramid")
R2.tower("north-east tower", (45.9, -135.6), kind="square", size=(4.4, 1.4), roof="pyramid")
R2.tower("north-west tower", (-46.0, -140.0), R=2.8, kind="round", roof="low")
R2.gate("north gate", (GATE_X, -136.2), width=3.6, height=4.8, about="the NORTH GATE from the Lower Castle into the Middle Castle")
R2.flights_auto(4)
R3P = [(-73.3, -33.0), (-73.0, -2.8), (-72.8, 31.7), (-72.2, 74.2), (-71.5, 108.0), (-50.4, 115.1)]
R3 = curtain("inner river wall", R3P, (-60.0, 40.0), T=1.8, H=6.0, sink=5.0, about="the INNER WALL behind the river wall: the parcham between them")
R3.gate("inner bridge gate", (-72.9, 16.5), width=3.4, height=4.4)
R3.flights_auto(2)
# THE LOWER CASTLE's ring (the town wall's line on the east, the bank on the west)
R5s = curtain("lower castle wall south", [(105.5, 23.4), (103.8, -4.3), (103.4, -12.9), (101.4, -59.7), (101.8, -72.6), (100.1, -105.2), (99.6, -152.6)],
              (60.0, -60.0), T=2.0, H=7.0, sink=4.0, about="the LOWER CASTLE's walls and towers, the town's wall on the east")
R5s.tower("round tower", (104.0, -8.6), R=3.9, kind="round", roof="low")
R5s.tower("tower over the bakery", (101.7, -76.8), R=3.6, kind="round", roof="low")
R5s.flights_auto(2)
R5n = curtain("lower castle wall", [(97.6, -175.7), (97.9, -209.0), (97.6, -256.0), (95.0, -276.7), (94.2, -283.6), (92.2, -353.2), (91.9, -360.5),
                                    (91.9, -415.2), (90.6, -432.6), (86.3, -436.5), (-67.0, -436.0)] + LOWER_WEST + [(-101.0, -121.0)],
              (0.0, -300.0), T=2.0, H=7.0, sink=4.0, end=rn)
R5n.tower("Powder tower", (94.2, -280.2), kind="square", size=(7.3, 2.2), roof="pyramid", about="the POWDER TOWER")
R5n.tower("Three-sided tower", (92.5, -356.8), R=3.6, kind="round", roof="low", stair=True)
R5n.tower("Maslanka tower", (-72.6, -436.5), R=5.6, kind="round", roof="cone", stair=True, about="the MASLANKA TOWER, the Lower Castle's round north-west bastion")
R5n.flights_auto(3)
# the low wall across the parcham south of the bridge gate's passage
Curtain(W, "parcham cross wall", [(-108.2, 30.6), (-74.2, 31.6)], closed=False, ref="centre", inside="right", T=1.4, H=4.0, ground=0.0, sink=3.0, walk=False)
# the High Castle's east parcham wall
Curtain(W, "east parcham wall", [(36.7, 10.2), (40.9, 64.3)], closed=False, ref="centre", inside="left", T=1.4, H=5.0, ground=0.0, sink=4.0, walk=False)
W.flush()

# the moats' brick sides (scarps), where a wall does not stand on the edge
def scarp(name, pts, about=None):
    A(name, {"type": "sweep", "path": [[r4(x), MOAT_Y, r4(z)] for x, z in pts], "step": 3.0, "profile": [[-.5, -.4], [.5, -.4], [.5, 5.4], [-.5, 5.4]]}, about=about)
scarp("north moat scarp", [(-46.0, -17.8), (32.0, -17.8)], about="the dry moats' brick sides, low parapets on their edges")
scarp("north moat counterscarp", [(-26.0, -33.3), (32.0, -33.3)])          # (west of it the palace's own wall is the moat's side)
scarp("west moat scarp", [(-42.8, -17.0), (-42.8, 26.6)]); scarp("west moat scarp 2", [(-42.8, 39.2), (-42.8, 73.0)])
scarp("west moat counterscarp", [(-56.7, -17.0), (-56.7, 26.6)]); scarp("west moat counterscarp 2", [(-56.7, 39.2), (-56.7, 73.0)])
# the bridges: to the High Castle's forecourt over its north moat, to the Lower Castle over the Middle Castle's north moat
def bridge(name, a, b, w, about=None, roofed=False):
    L = math.dist(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); yw = yaw_along(*u)
    A(name, {"type": "box", "width": r4(L), "length": w, "height": .6, "walked": True, "at": [[r4(m[0]), -.6, r4(m[1]), r4(yw)]]}, about=about)
    n = max(1, int(L // 6.5))
    A(name + " piers", {"type": "box", "width": 1.4, "length": r4(w - .2), "height": r4(-.6 - MOAT_Y + .3), "at": [[r4(m[0] + u[0] * (k - (n - 1) / 2) * L / (n + 1)), r4(MOAT_Y - .3), r4(m[1] + u[1] * (k - (n - 1) / 2) * L / (n + 1)), r4(yw)] for k in range(n)]})
    if roofed:
        A(name + " posts", {"type": "column", "radius": .14, "height": 3.0, "sides": 6, "at": [[r4(m[0] + u[0] * t * L / 2 + s * -u[1] * (w / 2 - .2)), 0, r4(m[1] + u[1] * t * L / 2 + s * u[0] * (w / 2 - .2)), 0] for t in (-.9, -.45, 0, .45, .9) for s in (-1, 1)]})
        roof_along(name + " roof", (a[0], a[1]), (b[0], b[1]), w + .6, 3.0, 40)
bridge("high castle bridge", (-28.2, -38.0), (-28.2, -15.0), 3.6, about="the bridge over the north moat to the High Castle's gate (its drawbridge once at the far end)")
bridge("lower castle bridge", (1.5, -139.0), (1.5, -164.0), 4.4, roofed=True, about="the COVERED BRIDGE over the moat to the Lower Castle")

# ================================================================================================ THE LOWER CASTLE
# THE MAIN GATE (Brama Glowna, OSM 62144157): the tall gate tower, the passage through it
BG = [(90.4, -176.0), (101.6, -176.3), (101.9, -164.6), (90.5, -164.4)]
def bg_face(i, m, e, n, L):
    if abs(n[0]) > .7: return [[{"at": 0, **door(3.6, 5.0)}], rows(L, 3.4, op(.9, 2.0, 4.0), end=2.0)]
    return [[], rows(L, 3.4, op(.9, 2.0, 4.0), end=2.0)]
enclosure("main gate", BG, 0, 24.0, bg_face, t=1.6, splits=[8.0], about="the MAIN GATE of the Lower Castle (Brama Glowna): its tall tower, the passage through it")
A("main gate roof", {"type": "roof", "form": "pyramid", "width": 12.0, "length": 12.0, "pitch": 55, "overhang": .3, "at": [[96.1, 24.0, -170.3, 0]]})
bgf = [(90.2, -164.6), (102.0, -164.8), (102.0, -153.3), (90.5, -153.2)]
prism("main gate forebuilding", bgf, 0, 9.0)
roof_along("main gate forebuilding roof", (96.1, -164.5), (96.2, -152.9), 12.2, 9.0, 50)
# ST LAWRENCE (about 1358, OSM 261513898)
sl = ccw([tuple(p) for p in simplify(osm(261513898).outer, .5, True)]); slo = obb(sl)
def sl_face(i, m, e, n, L):
    if L > 18: return rows(L, 3.6, op(1.6, 2.4, 6.4), end=2.2)
    if n[1] < -.7: return [{"at": 0, **door(2.2, 4.0)}]
    return [{"at": 0, **op(2.4, 3.2, 7.0, tracery={"lights": 3})}]
enclosure("st lawrence", sl, 0, 9.5, sl_face, t=1.2, about="ST LAWRENCE's chapel (about 1358), the Lower Castle's church for the castle's servants")
roof_along("st lawrence roof", (slo[0][0], slo[0][1] - slo[2] / 2), (slo[0][0], slo[0][1] + slo[2] / 2), slo[3] + .5, 9.5, 55)
gable("st lawrence gable", (slo[0][0] - .2, slo[0][1] - slo[2] / 2), (0, -1), slo[3] + 1.1, slo[3] / 2 * math.tan(math.radians(55)) + .8, 9.5)
A("st lawrence ridge turret", {"type": "pinnacle", "w": 1.6, "h": 2.4, "s": 4.0, "sides": 6, "at": [[r4(slo[0][0]), r4(9.5 + slo[3] / 2 * math.tan(math.radians(55)) - 1.0), r4(slo[0][1] - slo[2] / 2 + 4.0), 0]]})
# THE KARWAN (about 1330-40, OSM 62144160): the arsenal and stables, its gates to the bailey
kw = ccw([tuple(p) for p in simplify(osm(62144160).outer, .5, True)]); kwo = obb(kw)
def kw_face(i, m, e, n, L):
    if L > 30 and n[0] < 0: return rows(L, 4.0, op(.9, 2.4, 4.0), end=2.0, clear=[(-12.5, -9.5), (9.5, 12.5)]) + [{"at": s * 11.0, **door(3.6, 4.6)} for s in (-1, 1)]
    if L > 30: return []
    return rows(L, 3.0, op(.8, 2.4, 4.0), end=2.0)
enclosure("karwan", kw, 0, 10.0, kw_face, t=1.4, about="the KARWAN (about 1330-40): the Order's arsenal and wagon house, its great gates to the bailey")
roof_along("karwan roof", (kwo[0][0], kwo[0][1] - kwo[2] / 2), (kwo[0][0], kwo[0][1] + kwo[2] / 2), kwo[3] + .5, 10.0, 55)
for s, nm_ in ((-1, "karwan north gable"), (1, "karwan south gable")):
    gable(nm_, (kwo[0][0], kwo[0][1] + s * (kwo[2] / 2 + .1)), (0, s), kwo[3] + 1.1, kwo[3] / 2 * math.tan(math.radians(55)) + .8, 10.0, steps=6)
# the other buildings of the bailey on their outlines: the ranges, the foundry, the smithy, stores
for k, (fid, h) in enumerate(((101914542, 8.0), (261513528, 8.0), (62682246, 7.0), (62682251, 6.5), (122122612, 7.0), (122122604, 6.0), (101915237, 8.0),
                              (985854910, 6.5), (261513127, 6.0), (261513654, 6.0), (261512960, 6.5), (261513946, 6.0), (261512865, 6.0), (101915918, 8.0))):
    f = osm(fid); c, u, l1, l2 = obb(f.outer)
    if fid == 101915918: c = (c[0] - 1.6, c[1])                                       # (the bailiff's house off the wall's line)
    if fid == 261512865: c = (c[0] + 2.2, c[1])                                       # (off the wall's stair, which climbs where it stood)
    P = rect_pts(c, u, l1, l2)
    nm_ = f"bailey building {k + 1}"
    prism(nm_, P, 0, h, about="the Lower Castle's ranges, foundry, smithy and stores on their surveyed outlines" if k == 0 else None)
    roof_along(nm_ + " roof", (c[0] - u[0] * l1 / 2, c[1] - u[1] * l1 / 2), (c[0] + u[0] * l1 / 2, c[1] + u[1] * l1 / 2), l2 + .5, h, 50)

D.first(["castle ground", "site ground"])
ABOUT = ("MALBORK CASTLE, the Teutonic Order's Marienburg on the Nogat (from about 1280), on its SURVEYED PLAN (x along the castle's axis toward the "
         "town, -x the river, -z toward the Lower Castle): the HIGH CASTLE's quadrangle with its two-storey cloister arcades round the court, the "
         "chapter house on three pillars, the MAIN TOWER, ST MARY'S chancel with the 8 m MADONNA in her gold niche, the Klesza tower, the "
         "GDANISKO on its arches at the end of its gallery; the MIDDLE CASTLE's three wings round the great court with the GREAT REFECTORY under its "
         "palm vault and the GRAND MASTER'S PALACE with its summer and winter refectories over the river; the dry moats and their bridges; the "
         "walls along the Nogat with the BRIDGE GATE, round the castles and round the LOWER CASTLE with the MAIN GATE, ST LAWRENCE and the KARWAN, "
         "walked through their towers. Red brick in monk bond, glazed dark headers, stepped gables with blind panels, steep red tile roofs. "
         "Plan " + ATTRIBUTION + ". (code/tools/archgen/malbork.py, walls on code/tools/archgen/curtain.py)")
shore = [[r4(x + 196.0), r4(z - (-175.0))] for x, z in NOGAT]
D.write("assets/architecture/malbork.json", name="Malbork Castle", about=ABOUT, params={"detail": 4}, era="1400-today", region="Poland",
        site={"moat": {"pool": True, "hw": 64.0, "hd": 325.0, "x": -196.0, "z": -175.0, "shore": shore, "w": 0, "depth": 3.5, "surface": -2.5}})

R_ = W.roles
GLAZED = ["high castle", "st mary's chancel", "grand master's palace", "main tower"]
rules = [
    {"parts": "kind:glass", "pattern": "glass/quarries", "palette": "grisaille", "map": "opening"},
    {"parts": ["madonna niche"], "pattern": "mosaic/gold ground", "_about": "the niche's gold ground"},
    {"parts": ["Nogat"], "color": "#3d5a63", "accent": "#36505a", "pat": "plaster", "_about": "the river"},
    {"parts": ["castle ground", "site ground"], "pattern": "materials/grass", "palette": "lawn", "_about": "the baileys' and the moats' grass"},
    {"parts": ["high castle court paving"], "pattern": "floors/flagstones", "palette": "granite", "_about": "the court's stone paving"},
    {"parts": PANELS, "pattern": "stone/plaster", "palette": "plaster-white", "_about": "the gables' blind panels, plastered white; the tower's windows"},
    {"parts": ["main tower windows"], "color": "#2a2522", "accent": "#201c1a", "pat": "plaster"},
    {"parts": ["great refectory pillars", "summer refectory pillar", "winter refectory pillar", "chapter house pillars"], "pattern": "stone/granite", "palette": "granite",
     "_about": "the granite pillars"},
    {"parts": ["lower castle bridge", "lower castle bridge posts", "high castle bridge"], "pattern": "timber/boards", "palette": "oak-grey", "_about": "the bridges' timber"},
    {"surface": "roof", "pattern": "roofs/beaver tail", "palette": "tile-saxon", "_about": "the steep red tile roofs"},
    {"parts": R_["tile"] + R_["slate"], "pattern": "roofs/beaver tail", "palette": "tile-saxon"},
    {"surface": "floor", "pattern": "floors/flagstones", "palette": "granite"},
    {"parts": GLAZED, "pattern": "stone/brick monk bond glazed", "palette": "malbork-brick", "_about": "the Order's red brick in monk bond, lozenges of dark glazed headers"},
    {"pattern": "stone/brick monk bond", "palette": "malbork-brick", "_about": "the Order's red brick in monk bond"}]
write_json("assets/finishes/malbork.json", {"name": "Malbork Castle", "building": "architecture/malbork",
           "_about": "Malbork (written by code/tools/archgen/malbork.py): red brick in monk bond with lozenges of dark glazed headers on the High Castle and the palace, "
                     "red tile roofs, white plastered panels in the gables, granite pillars, the Madonna's gold mosaic niche.",
           "stone": {"color": "#9a4a32", "accent": "#7a3826", "pat": "brick"}, "rules": rules})
print("malbork parts", len(D.parts), "index", "added" if index_add(("Architecture", "architecture/malbork"), ("Finishes", "finishes/malbork")) else "unchanged")
