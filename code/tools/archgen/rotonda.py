# VILLA ALMERICO CAPRA, "LA ROTONDA", Vicenza (Andrea Palladio, from 1566-67; finished by Vincenzo Scamozzi, the dome by 1585,
# the farm wing about 1620; frescoes by the Maganza, Canera and -- the hall's lower zone, about 1700 -- Louis Dorigny).
#
# MEASURED: Ottavio Bertotti Scamozzi, "Le fabbriche e i disegni di Andrea Palladio", vol. II, plates I-IV and the table of
# "misure eseguite" (his survey of the villa AS BUILT, not Palladio's woodcut): plan, elevation, section, mouldings, in
# Vicentine feet (F = 0.357 m). Every number below in feet is written on his plates or scaled off them:
#   the hall 29 ft 10 across, 1.6 diameters high to the lantern; large rooms 15 1/2 x 24 1/3; small rooms 10 ft 3 1/2 x 15 ft 3;
#   the narrow passages 6 ft 11 1/2, the wide ones 12 ft 4; the loggias 30 ft 5 x 12, their columns 18 ft 1 1/2 (24 1/4 in. thick), the
#   entablature 3 ft 6 1/2, the attic 6 ft 10 under a cornice of 10 1/2 in.; walls 1 1/2 ft.
# SURVEYED: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/la-rotonda.json): the block turned 43-45
#   degrees off north, 17.5 m from the middle to a loggia's edge, 19-20 steps a flight, the forecourt's gravel, the drive between the farm wing
#   (the barchessa) and the garden's retaining wall, the garden walls.
# ESTIMATED: the ground floor's and the attic's partitions (over and under the walls of the main floor), the mezzanines' height, the
#   hill (5 m from the gate to the terrace), the barchessa's height and inside; that the wide passages lie on the drive's axis.
# SIMPLIFIED: the four stairs are all round newels in the piers' thickness (as built: one oval, three winding round a triangle); the
#   frescoes are painted patterns, not the pictures; the overdoors' stucco figures and busts are left out.
# NOT BUILT: the family chapel across the road, the farm buildings behind the barchessa.
# FRAME: +z the entrance front, to the drive (north-west); y 0 the road at the gate; the villa stands on its hill at G.
#     python3 code/tools/archgen/rotonda.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, tiles, split, wall_at, FLAT, ROUND, plant
from geom import area2
from neoclassical import Balusters
from statuary import statue, FACE_PZ
import rotonda_paint

D = Doc()
A = D.add
Q, PI = math.pi / 2, math.pi
F = 0.357
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
seg = lambda rise: {"profile": "segmental", "rise": rise}


def sides(u, y, v, yaw=0.0, ks=range(4)):
    """a place (u along a front, v out from the villa's middle) on each of the four fronts: +z, +x, -z, -x"""
    return [[r4(u * math.cos(k * Q) + v * math.sin(k * Q)), r4(y), r4(-u * math.sin(k * Q) + v * math.cos(k * Q)), r4(yaw + k * Q)] for k in ks]


ALL = sides(0, 0, 0)                                   # (a part drawn on the +z front, on all four)
mirror = lambda us: [s * u for u in us for s in (-1, 1)]
circle = lambda r, y, n=64: [[r4(r * math.sin(2 * PI * k / n)), r4(y), r4(r * math.cos(2 * PI * k / n))] for k in range(n)]
square = lambda e, y: [[-e, y, e], [e, y, e], [e, y, -e], [-e, y, -e]]
sweep = lambda path, prof, closed=False, **kw: {"type": "sweep", "path": [[r4(c) for c in p] for p in path], "profile": [[r4(u), r4(v)] for u, v in prof],
                                                "closed": closed, "sharp": True, "step": 99, **kw}

# ---------------------------------------------------------------- THE NUMBERS
G = 5.0                                                # the hill's top: the ground round the villa
FB = G + .06                                           # the ground floor
PN = G + 9.4 * F                                       # the piano nobile
MZ = PN + 4.6                                         # the mezzanines over the small rooms
AT = PN + 20.7 * F                                     # the attic floor and the hall's balcony
AC = AT + 2.7                                          # the attic's ceiling
EAVE = PN + 29.4 * F                                   # the walls' top
SPR = PN + 33.1 * F                                    # the dome's springing: its lantern 1.6 diameters over the floor
SL = .25                                               # a floor's thickness

B, TO, TI = 33.87 * F, 1.6 * F, 1.5 * F                # half the block, its outer walls, the inner ones
BI = B - TO
R, RO = 14.917 * F, 5.6                               # the hall, its wall's back
XA, XB = 3.479 * F, 4.979 * F                          # the narrow passage's side: its wall's two faces
XC, XD = 15.27 * F, 16.77 * F                          # the wall between a small room and a large one
ZA, ZB = 6.165 * F, 7.935 * F                          # the wide passage's side
ZD = 17.02 * F                                         # the small rooms' back wall
LW, LT = 17.3 * F, 1.5 * F                             # a loggia's half width, its side walls
VC, VE = 47.47 * F, 49.4 * F                           # its columns' line, its edge
COLH, COLR = 18.125 * F, 1.01 * F
ENT = 3.54 * F                                         # the entablature
WX, WL, WS = 24.4 * F, 13.1 * F, 6.8 * F               # the windows: the corner rooms', the loggias' outer and inner ones

# ---------------------------------------------------------------- THE HILL: the terrace, the drive cut up into it
CELL, X0, Z0, NX, NZ = 3.0, -56.0, -58.0, 46, 66
GX, GZ0, GZ1 = (-5.0, 22.0), 56.0, 122.0               # the cut: the drive and the barchessa beside it
smooth = lambda t: t * t * (3 - 2 * t)


def ground(x, z):
    west = 104 if x < 0 else 62                        # (the garden runs on beside the drive; behind the barchessa the slope falls)
    out = math.hypot(max(0, -33 - x, x - 33), max(0, -31 - z, z - west))
    return G * (1 - smooth(min(1, out / 21)))


cut = lambda x, z: GX[0] < x < GX[1] and GZ0 < z < GZ1
A("hill", {"type": "terrain", "origin": [X0, Z0], "cell": CELL, "scale": .1, "base": -.3, "bottom": False, "walked": True,
           "heights": [" ".join("-" if cut(X0 + i * CELL, Z0 + j * CELL) else str(round(10 * ground(X0 + i * CELL, Z0 + j * CELL))) for i in range(NX)) for j in range(NZ)]},
  "the round hill the villa stands on, its slopes in grass: the terrace round the house at its top")
drive_y = lambda z: G * (GZ1 - z) / (GZ1 - GZ0)
zm = (GZ0 + GZ1) / 2
A("drive", {"type": "prism", "plan": {"rect": [11.5, GZ1 - GZ0]}, "height": r4(G / 2 + .3), "slope": [0, r4(-G / (GZ1 - GZ0))], "at": [[.8, -.3, zm, 0]], "walked": True},
  "the straight drive up from the gate, between the barchessa and the garden's retaining wall: the villa's front at its head")
A("yard", box(GX[1] - 6.5, GZ1 - GZ0, 4.0, [[r4((GX[1] + 6.5) / 2), -.3, zm, 0]]), "the ground made up under the barchessa")
A("garden wall", {"type": "prism", "plan": {"rect": [.6, GZ1 - GZ0]}, "height": 6.7, "slope": [0, -.035], "at": [[-5.2, -.6, zm, 0]]},
  "the retaining wall along the drive")
A("garden wall piers", box(.9, .9, .5, [[-5.2, r4(6.1 - .035 * (z - zm)), z, 0] for z in (62, 76, 90, 104, 118)]), "the piers on it for its statues")

# the gate, the gravel of the forecourt and the walks, the hedges and lemon pots, the garden walls
A("gate piers", box(1.1, 1.1, 4.4, [[x, -.05, 122.4, 0] for x in (-3.0, 4.6)]), "the gate on the road")
A("gate caps", box(1.4, 1.4, .3, [[x, 4.35, 122.4, 0] for x in (-3.0, 4.6)]))
A("gate leaves", {"type": "bars", "w": .05, "h": .05, "caps": False,
                  "lines": [[r4(x0 + s * k * .16), .1, 122.4, r4(x0 + s * k * .16 - s * k * .0), 3.0, 122.4] for x0, s in ((-2.42, 1), (4.02, -1)) for k in range(0, 2)]
                  + [[x, .1, r4(122.3 - k * .2), x, 3.0, r4(122.3 - k * .2)] for x in (-2.42, 4.02) for k in range(14)]
                  + [[x, y, 122.4, x, y, 119.6] for x in (-2.42, 4.02) for y in (.2, 1.4, 2.9)]}, "its iron leaves, standing open")
W1, W2 = 21.0, 27.0
D.slabs("gravel", split([(-9.4, VE, 9.4, GZ0 + 1), *tiles(-W2, -23.4, W2 - 4, 28.4, [(-W1, -VE - .1, W1 - 1.6, VE), (-9.4, VE - 1, 9.4, 30)])], 14), G - .2, h=.25, walked=True,
        about="the gravel: the forecourt before the entrance and the walk round the house")
A("under loggias", box(2 * LW - 1.7, VE - B, .25, sides(0, G - .2, (B + VE) / 2), walked=True))
A("hedges", {"type": "bars", "w": .5, "h": .55, "caps": True, "paths": [[[s * 10.2, G + .27, 24.4 + VE - 17.6], [s * 10.2, G + .27, 54]] for s in (-1, 1)]}, "low box hedges")
POTS = [(s * 8.6, z) for s in (-1, 1) for z in range(31, 55, 6)]
A("lemon pots", {"type": "column", "radius": .3, "height": .6, "sides": 10, "taper": 1.25, "at": [[x, G + .05, z, 0] for x, z in POTS]}, "lemon trees in their terracotta pots")
A("lemon trunks", {"type": "column", "radius": .035, "height": .7, "sides": 6, "at": [[x, G + .6, z, 0] for x, z in POTS]})
A("lemon crowns", {"type": "dome", "sides": 10, "radius": .45, "thickness": 0, "head": {"profile": "bell", "waist": .98, "lift": .5}, "at": [[x, G + 1.2, z, 0] for x, z in POTS]})
for nm, w, l, at in (("terrace wall back", 57.4, .5, [[0, G - 1.2, -28.2, 0]]), ("terrace walls side", .5, 47.6, [[s * 28.6, G - 1.2, -4.4, 0] for s in (-1, 1)])):
    A(nm, box(w, l, 2.1, at), "the low wall round the terrace: over it the open country")
plant(D, "cypress", [(x, ground(x, z) - .1, z) for x, z in ((-31, 34), (-31, 42), (-31, 50), (-14, 60), (-14, 74), (-14, 88))])
plant(D, "broadleaf", [(x, ground(x, z) - .1, z) for x, z in ((38, -20), (44, -6), (36, 10), (46, 22), (40, 40), (30, -42), (14, -48), (-40, -30), (-44, 8), (-38, 24), (-24, 70), (-28, 90), (-20, 104), (34, 56))])

# ---------------------------------------------------------------- THE BARCHESSA: the long farm wing beside the drive
BZ, BL, BX, BW, BY = 91.0, 58.0, 14.0, 14.0, 3.7
wins = [r4(-BL / 2 + 4 + 5.5 * k) for k in range(10)]
A("barchessa", {"type": "enclosure", "plan": {"rect": [BW, BL]}, "thickness": .6, "height": 5.6, "interior": True, "at": [[BX, BY, BZ, 0]],
                "faces": {"3": [{"openings": [{"at": w, "width": 1.1, "sill": 1.6, "springing": 3.6, "head": FLAT} for w in wins]}],
                          "2": [{"openings": [{"at": 0, "width": 2.4, "sill": 0, "springing": 2.6, "head": ROUND, "glass": False}]}]},
                "courses": {"cornice": True, "plinth": False}}, "the barchessa (Scamozzi, about 1620): stables and stores, its door toward the villa")
A("barchessa ties", box(BW - 1.2, .3, .35, [[BX, r4(BY + 5.0), r4(BZ - BL / 2 + 6 + 6.6 * k), 0] for k in range(8)]), "its tie beams")
A("barchessa roof", {"type": "roof", "form": "hip", "width": BW, "length": BL, "pitch": 22, "overhang": .5, "shell": .2, "at": [[BX, BY + 5.6, BZ, 0]]})
A("barchessa ramp", {"type": "prism", "plan": {"rect": [6.0, 5.0]}, "height": .75, "slope": [0, -.2], "at": [[BX, 3.65, 58.6, 0]], "walked": True}, "down from the terrace to its door")

# ---------------------------------------------------------------- THE BLOCK
SASH = {"tracery": {"style": "bars", "pane": .36, "bar": .055}}
o = lambda at, w, sill, top, head=FLAT, **kw: {**(SASH if kw.get("glass", True) else {}), "at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(top), "head": head, **kw}
PED = {"head": "pediment", "sill": True, "pediment": "triangular"}
CORNER = lambda: [o(u, 3.5 * F, 2.4 * F, 9.35 * F, surround=PED) for u in (-WX, WX)]
LOG = lambda us: [o(u, 1.1, 2.5 * F, 8.35 * F) for u in mirror(us)]
MAIN = lambda: o(0, 5.31 * F, 0, 11.9 * F, surround={"head": "pediment", "pediment": "triangular"}, glass=False)
base_t = {"h": r4(PN - G), "openings": [o(u, 3.6 * F, 4.6 * F, 7.5 * F) for u in (-WX, WX)] + [o(0, 1.5, 0, 2.3, glass=False)]}
attic_t = {"openings": [o(u, 3.6 * F, 1.5 * F, 5.05 * F) for u in mirror((WL, WX))]}
face = lambda us: [base_t, {"h": r4(22.4 * F), "openings": CORNER() + LOG(us) + [MAIN()]}, attic_t]
A("walls", {"type": "enclosure", "plan": {"rect": [r4(2 * B), r4(2 * B)]}, "thickness": r4(TO), "height": r4(EAVE - G), "interior": True, "courses": False,
            "faces": {"0": face((WL, WS)), "1": face((WL,)), "2": face((WL, WS)), "3": face((WL,))}, "at": [[0, G, 0, 0]]},
  "the square block: the ground storey, the piano nobile with a pedimented window at each corner room, the attic")
A("blind windows", box(1.1, .04, 5.85 * F, [p for u in (-WS, WS) for p in sides(u, PN + 2.5 * F, B + .015, 0, (1, 3))]),
  "beside the wide passages' doors the loggia's inner windows are blind: shuttered")

rooms = lambda y, name, about, **kw: D.slabs(name, tiles(-BI, -BI, BI, BI, [(-XD, -ZD, XD, ZD)]), y - SL, h=SL, about=about, **kw)
A("ground floor", box(2 * BI, 2 * BI, .16, [[0, FB - .16, 0, 0]], walked=True), "the ground floor's brick paving")

# THE FOUR PIERS round the hall, each hollow with its newel stair: laid in courses, a course between two heights at which a
# door or a light opens into the well or shuts again. Drawn for the (+x, +z) pier; f an angle round the well from the hall, counted the way
# the stair climbs: 0 the hall, 225 the small room beside it (+z), -80 the attic room over that
CW, WR, SR = 4.80, 1.12, 1.1                           # the well's middle (on both axes), the well, the stair
TH = lambda f: math.radians(225 - f)
pt = lambda r, f: (CW + r * math.sin(TH(f)), CW + r * math.cos(TH(f)))
a0, a1 = math.asin(XA / RO), math.acos(XA / RO)
EDGE = [(RO * math.sin(a0 + (a1 - a0) * k / 10), RO * math.cos(a0 + (a1 - a0) * k / 10)) for k in range(11)] + [(XD, XA), (XD, ZD), (XA, ZD)]


def hit(p, d):
    """where the line from p along d first meets the pier's edge: (which side, the point)"""
    best = None
    for i, a in enumerate(EDGE):
        b = EDGE[(i + 1) % len(EDGE)]
        ex, ez = b[0] - a[0], b[1] - a[1]
        den = d[0] * ez - d[1] * ex
        if abs(den) < 1e-9: continue
        t = ((a[0] - p[0]) * ez - (a[1] - p[1]) * ex) / den
        s = ((a[0] - p[0]) * d[1] - (a[1] - p[1]) * d[0]) / den
        if t > 1e-6 and -1e-9 <= s <= 1 + 1e-9 and (best is None or t < best[0]): best = (t, i, s, (p[0] + d[0] * t, p[1] + d[1] * t))
    return best[1:]


def course(ways):
    """the pier's masonry in plan at a height where `ways` (f, half width) lead out of its well: a polygon between each two"""
    ways = sorted(ways) if len(ways) > 1 else sorted([*ways, ((ways[0][0] + 180) if ways else 0, 0.0), *([] if ways else [(180, 0.0)])])
    out = []
    for (f, h), (f2, h2) in zip(ways, [*ways[1:], (ways[0][0] + 360, ways[0][1])]):
        s, e = f + math.degrees(math.asin(h / WR)), f2 - math.degrees(math.asin(h2 / WR))
        n = max(2, round((e - s) / 15))
        well = [pt(WR, s + (e - s) * k / n) for k in range(n + 1)]
        go = lambda p, a: hit(p, (math.sin(TH(a)), math.cos(TH(a))))
        (i, si, p), (j, sj, q) = go(well[-1], f2), go(well[0], f)
        # back along the edge from the far way out to the near one: it is numbered against the stair's climb
        run, k = [p], i
        while not (k == j and (len(run) > 1 or sj <= si)):
            run.append(EDGE[k])
            k = (k - 1) % len(EDGE)
        ring_ = well + run + [q]                       # (a way out through a corner of the edge gives that corner twice)
        out.append([a for a, b in zip(ring_, ring_[1:] + ring_[:1]) if math.dist(a, b) > 1e-3])
    return out


HALL, ROOM, LOFT = (0, .52), (225, .52), (-80, .52)
WAYS = [(ROOM, FB, FB + 2.1), (HALL, PN, PN + 2.42), ((0, .3), PN + 3.7, PN + 4.55), (ROOM, MZ, MZ + 2.0), (HALL, AT, AT + 2.05), (LOFT, AT, AT + 2.05)]
cuts = sorted({FB, AC + .2, *[y for _, a, b in WAYS for y in (a, b)]})
flip = lambda pts: [[r4(-x), r4(z)] for x, z in pts]
cw = lambda pts: pts if area2(pts) < 0 else pts[::-1]
PIERS = []
for n, (ya, yb) in enumerate(zip(cuts, cuts[1:])):
    polys = course([w for w, a, b in WAYS if a <= ya < b]) if yb < AC else [EDGE]
    for m, poly in enumerate(polys):
        for side, pts in (("", [[r4(x), r4(z)] for x, z in poly]), (" mirrored", flip(poly))):
            nm = f"stair pier {n}{'abc'[m]}{side}"
            PIERS.append(nm)
            A(nm, {"type": "prism", "plan": {"points": cw(pts)}, "height": r4(yb - ya), "at": [[0, r4(ya), 0, 0], [0, r4(ya), 0, r4(PI)]]},
              "the four piers between the hall and the rooms, each hollow with a stair: this course from its top to the next opening" if n == m == 0 and not side else None)


def pier_parts(name, th_deg, y, make, about=None):
    """a part in each of the four wells: `make(hand)` the part, turned to the angle f = th_deg"""
    for hand, sx in (("left", 1), ("right", -1)):
        yaw = TH(th_deg) * sx
        A(f"{name} {'a' if sx > 0 else 'b'}", {**make(hand), "at": [[r4(s * sx * CW), r4(y), r4(s * CW), r4(yaw + (0 if s > 0 else PI))] for s in (1, -1)]}, about if sx > 0 else None)


FLIGHTS = [("cellar", FB, PN, 320, 695, 17), ("mezzanine", PN, MZ, 70, 560, 23), ("attic", MZ, AT, 314, 612, 13)]
# (each flight begins far enough round for 2 m clear under the flight and the landing over it)
LANDS = [("piano nobile", PN, -26, 71), ("mezzanine", MZ, 199, 315), ("attic", AT, -109, 24)]


def landing(f0, f1, hand):
    n = max(3, round((f1 - f0) / 13)); s = -1 if hand == "left" else 1       # (drawn from f0, turning the way the stair climbs)
    arc = lambda r: [(r * math.sin(s * math.radians((f1 - f0) * k / n)), r * math.cos(s * math.radians((f1 - f0) * k / n))) for k in range(n + 1)]
    return {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(arc(WR) + arc(.05)[::-1])]}, "height": .1, "walked": True}


for nm, ya, yb, f0, f1, n in FLIGHTS:
    pier_parts(f"{nm} stair", f0, ya, lambda hand: {"type": "spiral-stair", "radius": SR, "newel": .06, "turn": r4((f1 - f0) / n), "top": r4(yb - ya), "steps": n, "soffit": .1,
                                                    "landing": 0, "postAbove": .15, "hand": hand, "railing": False},
               {"cellar": "the four newel stairs in the piers: from the ground floor up to the hall ...", "mezzanine": "... on to the mezzanines over the small rooms ...",
                "attic": "... and to the attic and the hall's balcony"}[nm])
for nm, y, f0, f1 in LANDS:
    pier_parts(f"{nm} landing", f0, y - .1, lambda hand: landing(f0, f1, hand), "a stair's landing, before its door")

# THE HALL's round wall, storey over storey: arches to the four passages, a door to each stair between them
ring = lambda n, turn, y0, y1, at, op=None, **kw: {"type": "ring", "count": n, "turn": turn, "rOuter": RO, "rInner": r4(R), "y": r4(y0), "height": r4(y1 - y0), "at": at, "glass": False,
                                          **({"opening": op} if op else {"solid": True}), **kw}
AX, DG = (12, 0), (24, 0)                              # (an arch's bay is 30 degrees wide, a stair door's 15, the wall between them in facets of 7 1/2)
BAY = {AX: [0, 3, 6, 9], DG: [3, 9, 15, 21]}
O_ = lambda w, sill, spr, head=FLAT: {"width": r4(w * RO / R), "sill": sill, "springing": r4(spr), "head": head}
for nm, y0, y1, at, op in (("cellar arches", FB, PN, AX, O_(2.0, 0, 1.35, ROUND)), ("cellar piers", FB, PN, DG, None),
                           ("arches", PN, AT, AX, O_(2 * XA, 0, 13.1 * F, ROUND)), ("doors", PN, PN + 2.9, DG, O_(1.06, 0, 2.42)),
                           ("lights", PN + 2.9, PN + 5.0, DG, O_(.6, .8, 1.65)), ("wall", PN + 5.0, AT, DG, None),
                           ("balcony doors", AT, SPR, DG, O_(1.04, 0, 2.0)), ("upper wall", AT, SPR, AX, None)):
    A(f"hall {nm}", ring(*at, y0, y1, BAY[at], op), "the round hall's wall" if nm == "cellar arches" else None)
A("hall wall between", ring(48, .5, FB, SPR, [12 * q + k for q in range(4) for k in (2, 3, 4, 7, 8, 9)]))
A("passage heads", box(2 * XA, ZD - 5.5, AC + .2 - AT + SL, [[0, r4(AT - SL), s * (ZD + 5.5) / 2, 0] for s in (-1, 1)]), "the wall over the narrow passages' vaults, at the attic")
A("passage heads wide", box(XD - 5.5, 2 * XA, AC + .2 - PN - 17.6 * F, [[s * (XD + 5.5) / 2, r4(PN + 17.6 * F), 0, 0] for s in (-1, 1)]), "and over the wide passages' arches")
A("cellar heads", box(XD - 5.5, 2 * XA, PN - SL - G - 2.5, [[s * (XD + 5.5) / 2, G + 2.5, 0, 0] for s in (-1, 1)]))

# the ground floor's middle under the hall: a round core and the ring vault that carries the hall's floor
A("cellar core", {"type": "ring", "count": 4, "rOuter": 1.5, "rInner": .95, "y": FB, "height": r4(PN - .2 - FB), "opening": {"width": 1.1, "sill": 0, "springing": 1.6, "head": ROUND}, "glass": False},
  "the round core under the hall's middle: the rain that once fell through the open eye ran down to it by the mask in the floor")
A("cellar ring vault", {"type": "vault", "count": 24, "rInner": 1.5, "rOuter": r4(R), "springing": r4(FB + 1.7), "top": r4(PN - .2), "head": seg(1.05)}, "the ring vault round it, under the hall's floor")
A("hall floor", {"type": "prism", "plan": {"sides": 64, "radius": r4(R + .02)}, "height": .21, "at": [[0, r4(PN - .2), 0, 0]], "walked": True}, "the hall's floor of Venetian terrazzo")
A("hall mask", {"type": "prism", "plan": {"sides": 16, "radius": .33}, "height": .02, "at": [[0, r4(PN + .01), 0, 0]]}, "the stone mask in its middle, the drain of the open dome")


# ---- the walls between the rooms: `walls4` one wall on both sides of both axes
def walls4(name, along, pos, a, b, t, y, h, doors, about=None):
    """a wall's four copies: along "z" at x = +-pos from z = +-a to +-b (along "x" the other way); doors (where along, width, height)"""
    mid = (a + b) / 2
    at = []
    for s in (1, -1):
        for q in (1, -1):
            yaw = (-Q if s > 0 else Q) if along == "z" else (0 if s > 0 else PI)
            at.append(wall_at(q * pos if along == "z" else s * mid, y, s * mid if along == "z" else q * pos, yaw, t))
    A(name, {"type": "wall", "width": r4(b - a), "height": r4(h), "thickness": r4(t), "glass": False, "at": at,
             "tiers": [{"openings": [{"at": r4(c - mid), "width": w, "sill": 0, "springing": dh, "head": FLAT, **({"surround": {"head": False}} if y == PN else {})} for c, w, dh in doors]}]}, about)


ZDOOR, XDOOR = 26.5 * F, WX
for lv, y, h, dh in (("cellar", FB, PN - SL - FB, 2.1), ("", PN, AT - SL - PN, 6.8 * F), ("attic", AT, AC - AT, 2.0)):
    w = 1.0 if lv else 3.42 * F
    nm = f"{lv} " if lv else ""
    walls4(f"{nm}room walls", "z", (XC + XD) / 2, ZD, BI, TI, y, h, [(ZDOOR, w, dh)], "between each large room and the small one beside it: doors in line from room to room" if not lv else None)
    if lv != "attic": walls4(f"{nm}passage walls", "z", (XA + XB) / 2, ZD, BI, TI, y, h, [(ZDOOR, w, dh)], "the narrow passages' walls" if not lv else None)
    walls4(f"{nm}wide passage walls", "x", (ZA + ZB) / 2, XD, BI, ZB - ZA, y, h, [(XDOOR, w, dh)], "the wide passages' walls" if not lv else None)

# ---- vaults and floors
VAULTS = []


def vault(name, u0, u1, z0, z1, along, spr, rise, top, about=None, head=None):
    """a barrel over the room (u0..u1, z0..z1) and its three mirror images, running `along` x or z"""
    w, L = (u1 - u0, z1 - z0) if along == "z" else (z1 - z0, u1 - u0)
    at = []
    for sx in ((1, -1) if u0 > 0 else (1,)):
        for sz in ((1, -1) if z0 > 0 else (1,)):
            cx, cz = sx * (u0 + u1) / 2, sz * (z0 + z1) / 2
            at.append([r4(cx), 0, r4(cz + L / 2), 0] if along == "z" else [r4(cx + L / 2), 0, r4(cz), r4(Q)])
    VAULTS.append(A(name, {"type": "barrel", "width": r4(w), "length": r4(L), "springing": r4(spr), "top": r4(top), "head": head or seg(rise), "at": at}, about))


CT = PN - SL
vault("cellar vaults large", XD, BI, ZB, BI, "z", FB + 1.75, .95, CT, "the ground floor's low vaults: kitchens, larders, the household's hall")
vault("cellar vaults small", XB, XC, ZD, BI, "z", FB + 1.8, .85, CT)
vault("cellar vaults narrow", -XA, XA, 5.5, BI, "z", FB + 2.15, .55, CT)
vault("cellar vaults wide", XD, BI, -ZA, ZA, "x", FB + 1.8, .9, CT)
rooms(PN, "piano nobile floor", "the piano nobile's floors", walked=True)
A("thresholds", box(2 * XA, ZD - 5.0, SL, [[0, r4(PN - SL), s * (ZD + 5.0) / 2, 0] for s in (-1, 1)], walked=True))
A("thresholds wide", box(XD - 5.0, 2 * XA, SL, [[s * (XD + 5.0) / 2, r4(PN - SL), 0, 0] for s in (-1, 1)], walked=True))
RT = AT - SL
vault("small room vaults", XB, XC, ZD, BI, "z", PN + 3.05, 1.2, MZ - SL, "the small rooms' barrel vaults, under the mezzanines")
A("mezzanine floors", box(XC - XB, BI - ZD, SL, [[sx * (XB + XC) / 2, r4(MZ - SL), sz * (ZD + BI) / 2, 0] for sx in (-1, 1) for sz in (-1, 1)], walked=True), "the mezzanines over the small rooms, reached from the stairs alone")
vault("hall arch soffits", 5.4, XD, -XA, XA, "x", PN + 13.1 * F, 0, PN + 17.6 * F, "the hall's arches run on through the piers", head=ROUND)
vault("narrow passage vaults", -XA, XA, 5.5, BI, "z", PN + 5.55, 0, RT, "the passages' vaults", head=ROUND)
vault("wide passage vaults", XD, BI, -ZA, ZA, "x", PN + 5.3, 1.55, RT)
COVE, CY = 1.8, PN + 5.1
quarter = [(-COVE * (1 - math.cos(k * Q / 8)), CY + COVE * .98 * math.sin(k * Q / 8)) for k in range(9)]
large = [[[sx * a, 0, sz * b] for a, b in ((XD, BI), (BI, BI), (BI, ZB), (XD, ZB))][::1 if sx * sz > 0 else -1] for sx in (1, -1) for sz in (1, -1)]
paths = [[[r4(c) for c in p] for p in q] for q in large]
A("large room coves", {"type": "sweep", "paths": paths, "closed": True, "sharp": True, "step": 99, "profile": [[r4(u), r4(v)] for u, v in quarter + [(-COVE, RT), (0, RT)]]},
  "the large rooms' vaults 'a conca': coves rising a third of the room's width from the cornice to a flat middle")
A("large room panels", box(BI - XD - 2 * COVE + .02, BI - ZB - 2 * COVE + .02, RT - CY - COVE * .98, [[sx * (XD + BI) / 2, r4(CY + COVE * .98), sz * (ZB + BI) / 2, 0] for sx in (-1, 1) for sz in (-1, 1)]),
  "the framed picture in the middle of each")
A("large room cornices", {"type": "sweep", "paths": paths, "closed": True, "sharp": True, "step": 99, "kind": "moulding", "inside": True,
                          "profile": [[0, r4(CY - .3)], [-.05, r4(CY - .3)], [-.07, r4(CY - .15)], [-.22, r4(CY - .06)], [-.24, r4(CY + .02)], [0, r4(CY + .02)]]}, "the cornice they spring from")
A("large room frames", {"type": "sweep", "closed": True, "sharp": True, "step": 99, "kind": "moulding", "inside": True,
                        "paths": [[[r4(sx * a), 0, r4(sz * b)] for a, b in ((XD + COVE, BI - COVE), (BI - COVE, BI - COVE), (BI - COVE, ZB + COVE), (XD + COVE, ZB + COVE))][::1 if sx * sz > 0 else -1] for sx in (1, -1) for sz in (1, -1)],
                        "profile": [[-.1, r4(CY + COVE * .98 - .09)], [.1, r4(CY + COVE * .98 - .09)], [.12, r4(CY + COVE * .98 + .02)], [-.12, r4(CY + COVE * .98 + .02)]]})
rooms(AT, "attic floor", "the attic: rooms round the hall, once one open walk", walked=True)
rooms(AC + .2, "attic ceiling", "the attic's boarded ceiling, under the roof", flatRoof=False)
rail = lambda s, sx, r, y: [r4(s * sx * (CW + r * math.sin(TH(21)))), r4(AT + y), r4(s * (CW + r * math.cos(TH(21))))]
A("stair head rails", {"type": "bars", "w": .05, "h": .05, "lines": [rail(s, sx, *p) + rail(s, sx, *q) for s in (1, -1) for sx in (1, -1)
                                                                 for p, q in (((.06, .5), (SR, .5)), ((.06, .95), (SR, .95)), ((.35, 0), (.35, .95)), ((SR - .1, 0), (SR - .1, .95)))]}, "a rail at each stair's head, over the well")

# ---------------------------------------------------------------- THE HALL'S INSIDE: balcony, cornice, dome
deck = [(.2, AT - .3), (-.35, AT - .3), (-.45, AT - .2), (-.9, AT - .16), (-.9, AT + .01), (.2, AT + .01)]
A("balcony", sweep(circle(R + .01, 0), deck, True, walked=True), "the balcony round the hall at the attic's floor: 'of great use at balls and academies'")
turned = lambda n, r, y, off=.0: [[r4(r * math.sin(2 * PI * (k + off) / n)), r4(y), r4(r * math.cos(2 * PI * (k + off) / n)), r4(2 * PI * (k + off) / n)] for k in range(n)]
A("balcony brackets", box(.3, .5, .34, turned(24, R - .24, AT - .64, .5), kind="moulding"), "the fluted brackets it stands on")
bal = Balusters(h=.95, every=.24, post=.09, rail=(.2, .1), plinth=(.2, .12))
bal.ring(0, 0, R - .78, AT, n=48)
for k, v in bal.parts("balcony balustrade").items(): A(k, v)
A("hall cornice", sweep(circle(R + .01, 0), [(0, SPR - .62), (-.06, SPR - .6), (-.1, SPR - .4), (-.2, SPR - .36), (-.22, SPR - .22), (-.36, SPR - .2), (-.4, SPR), (0, SPR)], True, kind="moulding", inside=True), "the cornice the dome springs from")
A("hall cornice blocks", box(.12, .12, .1, turned(48, R - .27, SPR - .3), kind="moulding"))
OC, DR = 3.2 * F, 16.7 * F
step = lambda r, y: (r * F, EAVE + y * F)
outer = [step(16.7, 0), step(16.7, 9.7), step(17.0, 9.75), step(17.0, 10.25), step(17.35, 10.45), step(17.35, 10.65), step(13.05, 13.1), step(13.05, 13.75), step(13.5, 13.85), step(13.5, 14.05), step(10.5, 15.6), step(10.5, 16.15),
         step(11.1, 16.25), step(11.1, 16.45), step(7.75, 17.7), step(7.75, 18.0), step(8.1, 18.1), step(8.1, 18.25), step(4.35, 19.5), step(4.35, 19.85), step(4.7, 19.95), step(4.7, 20.1), step(3.7, 20.45), step(3.1, 21.2)]
inner = [step(2.6, 21.2), step(2.6, 20.7), (OC + .02, EAVE + 20.4 * F)] + [((R + .24) * math.cos(t), SPR + (R + .24) * math.sin(t)) for t in [math.acos(OC / R) * (1 - k / 9) for k in range(10)]] + [(R + .24, AC + .2), (DR, AC + .2)]
A("dome roof", sweep(circle(1, 0), [(r - 1, y) for r, y in outer + inner], True), "the drum and the low stepped dome over it, ring on ring of tiled slopes (as the Pantheon's steps)")
A("dome", {"type": "dome", "radius": r4(R + .22), "thickness": .22, "sides": 48, "head": {"profile": "semicircular"}, "oculus": r4(OC), "at": [[0, r4(SPR), 0, 0]]},
  "the dome over the hall, Scamozzi's: its eye once open to the sky, now under the lantern")
el = lambda r: math.sqrt(R * R - r * r)
arc = [(r4((R - .12) * math.cos(t)), r4((R - .12) * math.sin(t))) for t in [k * math.acos(OC / R) / 16 for k in range(17)]]
A("dome ribs", {"type": "bars", "w": .26, "h": .2, "caps": False, "kind": "moulding", "paths": [[[r4(r * math.sin(a)), r4(SPR + y), r4(r * math.cos(a))] for r, y in arc] for a in [k * PI / 4 for k in range(8)]]},
  "the stucco bands that part the dome's frescoes into eight fields ...")
A("dome band", sweep(circle(1, 0, 48), [(4.36, SPR + 2.88), (4.52, SPR + 2.88), (4.40, SPR + 3.06), (4.26, SPR + 3.06)], True, kind="moulding", inside=True), "... in two rows")
for nm, r in (("dome eye frame", OC),):
    A(nm, sweep(circle(1, 0, 32), [(r - .16, SPR + el(r) - .06), (r + .3, SPR + el(r) - .12), (r + .3, SPR + el(r) + .02), (r - .02, SPR + el(r) + .3), (r - .16, SPR + el(r) + .3)], True, kind="moulding", inside=True))
# the four stair doors' frames in the hall: jambs, cornice, pediment; the arches' imposts
A("hall door frames", {"type": "bars", "w": .16, "h": .14, "kind": "moulding", "inside": True,
                       "paths": [[[-.62, r4(PN + .02), r4(R - .1)], [-.62, r4(PN + 2.52), r4(R - .1)], [.62, r4(PN + 2.52), r4(R - .1)], [.62, r4(PN + .02), r4(R - .1)]]], "at": [[0, 0, 0, (k + .5) * Q] for k in range(4)]},
  "the stair doors' frames in the hall ...")
A("hall door cornices", box(1.6, .34, .13, [[r4((R - .1) * math.sin((k + .5) * Q)), r4(PN + 2.78), r4((R - .1) * math.cos((k + .5) * Q)), (k + .5) * Q] for k in range(4)], kind="moulding", inside=True))
A("hall door pediments", {"type": "roof", "form": "gable", "width": 1.56, "length": .3, "pitch": 24, "overhang": 0, "inside": True,
                          "at": [[r4((R - .1) * math.sin((k + .5) * Q)), r4(PN + 2.91), r4((R - .1) * math.cos((k + .5) * Q)), (k + .5) * Q] for k in range(4)]}, "... and their pediments")
A("hall light frames", {"type": "bars", "w": .1, "h": .1, "closed": True, "kind": "moulding", "inside": True, "at": [[0, 0, 0, (k + .5) * Q] for k in range(4)],
                        "paths": [[[-.36, r4(PN + 3.66), r4(R - .06)], [-.36, r4(PN + 4.6), r4(R - .06)], [.36, r4(PN + 4.6), r4(R - .06)], [.36, r4(PN + 3.66), r4(R - .06)]]]})

# ---------------------------------------------------------------- THE LOGGIAS, one on each front
lw = LW - LT / 2                                       # a side wall's middle
A("loggia substructure", {"type": "wall", "width": r4(VE - B), "height": r4(PN - SL - G), "thickness": .85, "glass": False,
                          "tiers": [{"openings": [{"at": r4((B + VE) / 2 - 39.5 * F), "width": 2.1, "sill": 0, "springing": 1.7, "head": seg(.9)}]}],
                          "at": [p for s in (1, -1) for p in sides(s * (LW - .425) + .425 * 1, G, (B + VE) / 2, Q)]}, "under each loggia a vaulted way through, by which carts came to the ground floor's doors")
A("loggia front base", box(2 * LW - 1.7, .7, PN - SL - G, sides(0, G, VE - .35)))
vv = VE - .7 - B
A("loggia vaults below", {"type": "barrel", "width": r4(vv), "length": r4(2 * LW - 1.7), "springing": 1.75, "top": r4(PN - SL - G), "head": seg(1.0), "at": sides(LW - .85, G, B + vv / 2, Q)})
A("loggia floors", box(2 * LW + .12, VE - B + .06, SL, sides(0, PN - SL, (VE + B + .06) / 2), walked=True), "the loggias' floors, level with the rooms")
A("loggia side walls", {"type": "wall", "width": r4(45.3 * F - B), "height": r4(COLH), "thickness": r4(LT), "glass": False,
                        "tiers": [{"openings": [{"at": r4((B + 45.3 * F) / 2 - 39.5 * F), "width": 2.1, "sill": 0, "springing": r4(11.6 * F), "head": ROUND}]}],
                        "at": [p for s in (1, -1) for p in sides(s * lw + LT / 2, PN, (B + 45.3 * F) / 2, Q)]}, "their side walls, an arch in each")
A("loggia parapets", box(.3, 2.1, 2.5 * F, [p for s in (-1, 1) for p in sides(s * lw, PN, 39.5 * F)]), "the parapet in the arch")
A("loggia imposts", box(LT + .12, 1.0, .24, [p for s in (-1, 1) for v in (39.5 * F - 1.6, 39.5 * F + 1.53) for p in sides(s * lw, PN + 11.2 * F, v)], kind="moulding"))
A("loggia keystones", box(LT + .14, .42, 1.15, [p for s in (-1, 1) for p in sides(s * lw, PN + COLH - 1.2, 39.5 * F)], kind="moulding"))
XS = [3.635 * F, (3.635 + 6.335) * F, (3.635 + 12.67) * F]
A("columns", {"type": "colonnade", "order": "ionic", "count": 1, "spacing": 1, "columnR": r4(COLR), "height": r4(COLH), "taper": .887, "sides": 24, "at": [p for u in mirror(XS) for p in sides(u, PN, VC)]},
  "six Ionic columns to a loggia, the middle gap the widest")
E0 = PN + COLH
A("architrave beams", box(2 * LW, 2 * COLR - .04, ENT, sides(0, E0, VC)), "the entablature over the columns ...")
A("architrave side beams", box(LT, VC - COLR - B, ENT, [p for s in (-1, 1) for p in sides(s * lw, E0, (B + VC - COLR) / 2)]), "... and back along the side walls")
big = lambda c1, c2: [(-.02, 0), (.05, 0), (.05, .24), (.08, .25), (.08, .46), (.13, .5), (.13, .54), (.04, .56), (.11, .66), (.11, .74), (.04, .84), (.08, .88), (.16, .95), (.16, 1.0), (c1, 1.0), (c1, 1.1), (c2, ENT), (-.02, ENT)]
corner = [[LW, E0, B], [B, E0, B], [B, E0, LW]]
VF = VC + COLR - .02
A("loggia entablature", {**sweep([[-LW, E0, B], [-LW, E0, VF], [LW, E0, VF], [LW, E0, B]], big(.42, .5), kind="moulding"), "at": ALL}, "its mouldings: three fasciae, the swelling frieze, the cornice")
nb = 31
A("modillions", box(.12, .24, .1, [p for k in range(nb) for p in sides(-LW + .06 + (2 * LW - .12) * k / (nb - 1), E0 + .9, VF + .28)]
                    + [p for s in (-1, 1) for k in range(12) for p in sides(s * (LW + .28), E0 + .9, B + .35 + .4 * k, Q)], kind="moulding"), "the blocks under it")
A("block entablature", {**sweep(corner, big(.2, .27), kind="moulding"), "at": ALL}, "carried flatter round the block's corners")
A("loggia ceilings", {"type": "barrel", "width": r4(VC - COLR - B), "length": r4(2 * (LW - LT)), "springing": r4(COLH + .15), "top": r4(COLH + ENT), "head": seg(.75), "at": sides(LW - LT, PN, (B + VC - COLR) / 2, Q)},
  "the loggias' shallow vaults")
RISE = .376
PW, PL, PY = 2 * (LW + .5), VF + .5 - B + .3, E0 + ENT
A("pediments", {"type": "roof", "form": "gable", "width": r4(PW), "length": r4(PL), "pitch": r4(math.degrees(math.atan(RISE))), "overhang": 0, "rake": {"h": .3, "out": .16}, "at": sides(0, PY, B - .3 + PL / 2)},
  "the pediments, their roofs running back to the attic")
TF = VF + .5
shield = lambda r, t: {"type": "loft", "axis": "z", "sides": 20, "sections": [{"s": 0, "a": r * .82, "b": r, "n": 2.6}, {"s": t * .6, "a": r * .74, "b": r * .9, "n": 2.4}, {"s": t, "a": r * .3, "b": r * .4, "n": 2}]}
A("arms", {**shield(.62, .18), "at": sides(0, PY + 1.08, TF)}, "the Capra arms in stucco: the shield ...")
A("arms scrolls", {"type": "bars", "w": .13, "h": .12, "kind": "moulding", "closed": True, "at": ALL,
                   "paths": [[[r4(.68 * math.sin(a) * (1 + .1 * math.cos(6 * a))), r4(PY + 1.08 + .78 * math.cos(a) * (1 + .1 * math.cos(6 * a))), r4(TF + .04)] for a in [k * PI / 12 for k in range(24)]]]}, "... in its scrolled frame")
oval = lambda a, b, t: {"type": "loft", "axis": "z", "sides": 20, "sections": [{"s": 0, "a": a, "b": b}, {"s": t, "a": a, "b": b}]}
A("oculus frames", {**oval(.46, .33, .06), "at": [p for s in (-1, 1) for p in sides(s * 2.55, PY + .62, TF - .01)]}, "two oval lights to each pediment")
A("oculi", {**oval(.36, .24, .07), "at": [p for s in (-1, 1) for p in sides(s * 2.55, PY + .62, TF)]})

# THE INSCRIPTION: one sentence round the four fronts, on a tablet over the middle columns, its letters strokes of bar
LET = {"A": "00-14 14-20 .53-1.53", "B": "00-04 04-1.44 1.44-1.42 1.42-02 1.42-20 20-00", "C": "24-04 04-00 00-20", "D": "00-04 04-1.44 1.44-22 22-1.40 1.40-00", "E": "24-04 04-00 00-20 02-1.52", "F": "24-04 04-00 02-1.52",
       "G": "24-04 04-00 00-20 20-22 22-12", "H": "00-04 24-20 02-22", "I": "10-14", "L": "04-00 00-20", "M": "00-04 04-11 11-24 24-20", "N": "00-04 04-20 20-24", "O": "00-04 04-24 24-20 20-00", "P": "00-04 04-24 24-22 22-02",
       "Q": "00-04 04-24 24-20 20-00 11-2.50", "R": "00-04 04-24 24-22 22-02 12-20", "S": "24-04 04-02 02-22 22-20 20-00", "T": "04-24 14-10", "V": "04-10 10-24", "X": "00-24 04-20"}
TEXT = [["MARIVS CAPRA", "GABRIELIS F"], ["QVI AEDES HAS", "PRIMOGENITVRAE"], ["VNA CVM OMNIBVS", "CENSIBVS AGRIS"], ["MEMORIAE PERPETVAE", "MANDANS HAEC"]]


def xy(s):
    """a stroke's end: x then y, each a digit or a .5 step ('1.52': 1.5, 2; '.53': .5, 3; '2.50': 2.5, 0)"""
    return (float(s[0]), float(s[1])) if len(s) == 2 else (float(s[:-1]), float(s[-1]))


def letters(lines, W, y, h, gap):
    out = []
    for i, line in enumerate(lines):
        u = h / 4; adv = min(u * 3, W / len(line)); sx = adv / 3
        x = -len(line) * adv / 2 + sx * .5
        for ch in line:
            for st in LET.get(ch, "").split():
                (a, b), (c, d) = map(xy, st.split("-"))
                yy = y - i * (h + gap)
                out.append([r4(x + a * sx), r4(yy + b * u), r4(VF + .245), r4(x + c * sx), r4(yy + d * u), r4(VF + .245)])
            x += adv
    return out


A("tablets", box(2.7, .24, .78, sides(0, E0 + .1, VF + .12)), "the tablet with Marius Capra's entail of the villa, a clause to each front")
for k, lines in enumerate(TEXT):
    A(f"inscription {k + 1}", {"type": "bars", "w": .03, "h": .03, "caps": False, "kind": "moulding", "lines": letters(lines, 2.5, E0 + .54, .22, .1), "at": sides(0, 0, 0, 0, (k,))})

# ---- the flights: twenty steps between level cheek walls with a statue at each end
FW, CK, NS, RUN = 29.9 * F, 3.2 * F, 20, .35
FL = NS * RUN
A("flights", {"type": "flight", "width": r4(FW), "run": RUN, "steps": NS, "base": G, "top": r4(PN), "landing": 0, "railing": False, "at": sides(FW / 2, 0, VE + FL, Q)}, "twenty stone steps up to each loggia")
CX, CL = FW / 2 + CK / 2, FL + .15
A("cheek walls", box(CK, CL, PN - .2 - G, [p for s in (-1, 1) for p in sides(s * CX, G, VE + CL / 2)]), "the walls the steps run between, level with the loggia's floor")
A("cheek copings", box(CK + .16, CL + .08, .2, [p for s in (-1, 1) for p in sides(s * CX, PN - .2, VE + .02 + CL / 2)], kind="moulding", flatRoof=True))
A("cheek plinths", box(CK + .2, CL + .1, .85, [p for s in (-1, 1) for p in sides(s * CX, G, VE + CL / 2)], kind="moulding"))
A("statue plinths", box(.7, .7, .35, [p for s in (-1, 1) for p in sides(s * CX, PN, VE + CL - .55)] + [p for s in (-1, 1) for p in sides(s * (LW - .1), PY + .25, VF - .1)], kind="moulding"))
A("acroteria", box(.75, .75, .6, sides(0, PY + PW / 2 * RISE - .15, VF - .1), kind="moulding"), "the plinths of the pediments' statues")
ks = 0
for k in range(4):
    face_ = FACE_PZ + k * Q
    for nm, u, y, v, sc in (("cheek l", -CX, PN + .35, VE + CL - .55, 1.08), ("cheek r", CX, PN + .35, VE + CL - .55, 1.08), ("pediment l", -(LW - .1), PY + .6, VF - .1, 1.12),
                            ("pediment r", LW - .1, PY + .6, VF - .1, 1.12), ("apex", 0, PY + PW / 2 * RISE + .45, VF - .1, 1.15)):
        ks += 1
        x, _, z, _ = sides(u, 0, v, 0, (k,))[0]
        A(f"statue {k + 1} {nm}", statue((x, y, z), kind="woman" if ks % 2 else "man", style="greek" if ks % 3 == 0 else "roman", stone="limestone", scale=sc, seed=ks * 7, face=r4(face_),
                                                  **({"pose": ["contrapposto", "offering", "hand on hip", "orator"][ks % 4]})))
for i, z in enumerate((62, 76, 90, 104, 118)):
    A(f"statue drive {i + 1}", statue((-5.2, 6.6 - .035 * (z - zm), z), kind="man" if i % 2 else "woman", style="roman", stone="limestone", scale=1.0, seed=200 + i, face=0.0))

# ---- the block's own mouldings
A("base mouldings", {**sweep(corner, [(-.02, PN - .28 - E0), (.06, PN - .28 - E0), (.1, PN - .2 - E0), (.1, PN - .02 - E0), (.06, PN - E0), (.06, PN + .32 - E0), (-.02, PN + .36 - E0)], kind="moulding"), "at": ALL}, "the band at the piano nobile's floor")
A("plinth mouldings", {**sweep(corner, [(-.02, G - E0), (.12, G - E0), (.12, G + .82 - E0), (.05, G + .9 - E0), (-.02, G + .9 - E0)], kind="moulding"), "at": ALL}, "the plinth")
A("eaves cornice", sweep(square(r4(B), 0), [(-.02, EAVE - .32), (.05, EAVE - .32), (.08, EAVE - .22), (.2, EAVE - .18), (.22, EAVE - .1), (.36, EAVE - .08), (.42, EAVE), (-.02, EAVE)], True, kind="moulding"), "the attic's cornice, under the eaves")

# ---------------------------------------------------------------- THE ROOFS: four slopes up to the drum, the stepped dome, the lantern
SLOPE, EV = .4, B + .5
hipc = DR / math.sqrt(2)
wedge = [(-EV, EV), (EV, EV)] + [(DR * .985 * math.sin(a), DR * .985 * math.cos(a)) for a in [PI / 4 - k * PI / 24 for k in range(13)]]
A("roof slopes", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(wedge)]}, "height": r4(.08 + SLOPE * EV), "slope": [0, -SLOPE], "at": sides(0, EAVE, 0)}, "the hipped roof, low, in tiles: up on every side to the drum")
A("roof hips", {"type": "bars", "w": .24, "h": .16, "caps": True, "at": ALL, "lines": [[r4(EV - .05), r4(EAVE + .14), r4(EV - .05), r4(hipc), r4(EAVE + .12 + SLOPE * (EV - hipc)), r4(hipc)]]}, "the ridge tiles along its hips")
A("lantern", {"type": "ring", "count": 8, "rOuter": r4(2.95 * F), "rInner": r4(2.95 * F - .14), "y": r4(EAVE + 21.2 * F), "height": r4(1.75 * F), "opening": {"width": .52, "sill": .1, "springing": .5, "head": FLAT}, "glass": True}, "the lantern over the eye")
A("lantern cap", {"type": "dome", "sides": 24, "radius": r4(3.57 * F), "thickness": 0, "head": {"profile": "trigonal", "rise": r4(1.75 * F)}, "at": [[0, r4(EAVE + 22.95 * F), 0, 0]]}, "its tiled cap")
A("pine cone", {"type": "loft", "axis": "y", "sides": 12, "smooth": 2, "sections": [{"s": 0, "a": .14, "b": .14}, {"s": .12, "a": .09, "b": .09}, {"s": .34, "a": .17, "b": .17}, {"s": .58, "a": .13, "b": .13}, {"s": .85, "a": .02, "b": .02}],
                "at": [[0, r4(EAVE + 24.4 * F), 0, 0]]}, "and the stone pine cone at the top")
CHM = [(-8.0, 4.3), (8.0, 4.3), (-8.0, -4.3), (8.0, -4.3)]
A("chimneys", box(.75, .75, 2.5, [[x * 1.2, r4(EAVE + .35), z * 1.65, 0] for x, z in CHM]), "a chimney to each large room's hearth")
A("chimney caps", box(1.0, 1.0, .16, [[x * 1.2, r4(EAVE + 2.85), z * 1.65, 0] for x, z in CHM]))
A("drum air", {"type": "interior", "plan": {"sides": 32, "radius": r4(R + .1)}, "height": r4(SPR - EAVE + 5.2), "at": [[0, r4(EAVE - .02), 0, 0]]}, "the hall's space on up into the dome")

# ---------------------------------------------------------------- FURNISHING
HZ = 19.55 * F                                         # the hearths, in the outer walls between the two windows
hearth = [(s, q) for s in (1, -1) for q in (1, -1)]
hy = lambda s: -s * Q                                  # (a piece on the wall x = s BI looks to the room)
A("hearth stones", box(1.9, .7, .05, [[s * (BI - .35), r4(PN), q * HZ, r4(hy(s))] for s, q in hearth]), "a hearth in each large room")
A("hearth jambs", box(.24, .5, 1.25, [[s * (BI - .25), r4(PN), q * HZ + e * .72, r4(hy(s))] for s, q in hearth for e in (-1, 1)]))
A("hearth backs", box(1.2, .06, 1.25, [[s * (BI - .03), r4(PN), q * HZ, r4(hy(s))] for s, q in hearth]))
A("hearth mantels", box(1.96, .62, .22, [[s * (BI - .31), r4(PN + 1.25), q * HZ, r4(hy(s))] for s, q in hearth]))
A("hearth hoods", {"type": "loft", "axis": "y", "sides": 4, "at": [[s * (BI - .26), r4(PN + 1.47), q * HZ, r4(hy(s))] for s, q in hearth],
                   "sections": [{"s": 0, "a": .9, "b": .26, "n": 20}, {"s": 1.3, "a": .62, "b": .22, "n": 20}, {"s": r4(CY - .3 - PN - 1.47), "a": .5, "b": .2, "n": 20}]}, "its hood")
XM, ZM = (XD + BI) / 2, (ZB + BI) / 2


def item(name, path, pts, about=None, **kw):
    A(name, {"type": "item", "item": "items/" + path, "at": [[r4(x), r4(y), r4(z), r4(a)] for x, y, z, a in pts], **kw}, about)


P0 = PN + .0
item("dining table", "furniture/refectory-table", [(-XM, P0, -ZM - .6, Q)], "the dining room, in the south corner")
item("dining chairs", "furniture/savonarola-chair", [(-XM + s * .85, P0, -ZM - .6 + d, -s * Q) for s in (-1, 1) for d in (-.7, 0, .7)])
item("sideboard", "furniture/cassone", [(-XD - .42, P0, -ZM - .6, -Q)])
item("sofas", "furniture/sofa", [(XD + .5, P0, ZM + .4, Q), (-XD - .5, P0, ZM + .4, -Q)], "the drawing rooms either side of the entrance")
item("armchairs", "furniture/fauteuil", [(sx * (XM + .2 + .5 * e), P0, ZM + .4 + e * 1.3, 0 if e < 0 else PI) for sx in (-1, 1) for e in (-1, 1)])
item("tea tables", "furniture/tripod-table", [(sx * (XD + 1.75), P0, ZM + .4, 0) for sx in (-1, 1)])
item("harpsichord", "furniture/harpsichord", [(XM - .3, P0, -ZM - 1.3, 0)], "the music room")
item("music chairs", "furniture/fauteuil", [(XD + .6, P0, -ZM + z, Q) for z in (.4, 1.3)])
item("consoles", "furniture/console-table", [(sx * 7.2, P0, sz * (ZA - .27), PI if sz > 0 else 0) for sx in (-1, 1) for sz in (-1, 1)], "consoles in the wide passages")
item("bookcases", "furniture/bookcase", [(XB + .25, P0, 7.4, Q), (-XB - .25, P0, 7.4, -Q)], "the small rooms: two studies ...")
item("study tables", "furniture/bureau", [(sx * (XC - .4), P0, 7.5, -sx * Q) for sx in (-1, 1)])
item("beds", "furniture/plain-bed", [(sx * (XB + XC) / 2, P0, -ZD - 1.2, PI) for sx in (-1, 1)], "... and two bedchambers")
item("cellar barrels", "furniture/barrel", [(XD + .6 + .8 * k, FB, BI - .55, 0) for k in range(5)] + [(XD + .5, FB, ZB + 1.0 + .8 * k, 0) for k in range(3)], "the cellar")
item("kitchen table", "furniture/kitchen-table", [(-XM, FB, ZM, 0)], "the kitchen")
item("kitchen chest", "furniture/dresser", [(-XM, FB, ZB + .4, 0)])
A("kitchen hearth", box(.3, .9, 1.5, [[-BI + .45, FB, HZ + e * 1.15, Q] for e in (-1, 1)]), "the kitchen's great hearth")
A("kitchen hearth back", box(2.0, .06, 1.5, [[-BI + .03, FB, HZ, Q]]))
A("kitchen hearth hood", box(2.6, .9, .35, [[-BI + .45, r4(FB + 1.5), HZ, Q]]))
item("servants table", "furniture/trestle-table", [(-XM, FB, -ZM, Q)], "the servants' hall")
item("servants benches", "furniture/bench", [(-XM + s * .75, FB, -ZM, Q) for s in (-1, 1)])
item("store jars", "tools/storage-jar", [(XM + .6 * k, FB, -BI + .5, 0) for k in range(-2, 3)])
item("attic beds", "furniture/plain-bed", [(sx * (BI - 1.3), AT, sz * (ZB + 1.4), 0) for sx in (-1, 1) for sz in (-1, 1)], "the attic's rooms")
item("mezzanine chests", "furniture/plank-chest", [(sx * (XB + XC) / 2, MZ, sz * (BI - .5), PI if sz > 0 else 0) for sx in (-1, 1) for sz in (-1, 1)])

# ---------------------------------------------------------------- the doors: the four great doors' leaves
A("doors", {"type": "marker", "role": "door", "at": sides(0, PN, B - .3), "data": {"w": r4(5.31 * F), "h": r4(11.9 * F)}})

D.write("assets/architecture/la-rotonda.json", "Villa La Rotonda",
        "VILLA ALMERICO CAPRA, LA ROTONDA, Vicenza (Andrea Palladio, from 1567; finished by Vincenzo Scamozzi): a square block with the same Ionic temple front on all four sides, "
        "turned 45 degrees to the compass, round a domed hall -- built from Bertotti Scamozzi's measured plates (Le fabbriche e i disegni di Andrea Palladio, II) in Vicentine feet: twenty steps between level cheek walls with "
        "statues up to each loggia, pedimented windows, the low attic, the hipped roof and the stepped dome with its lantern. Inside, on the piano nobile, a passage from every loggia to the round hall, four large rooms with "
        "coved vaults and four small ones with mezzanines over them; four newel stairs in the piers of the hall, from the vaulted ground floor to the hall, the mezzanines, the attic and the hall's balcony. On its hill, "
        "the drive coming up from the gate between the barchessa and the garden wall (site: OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0). Written by code/tools/archgen/rotonda.py.")

# ---------------------------------------------------------------- THE FINISH
STUCCO = ["#eee3cb", "#e4d7bb", "#f4ecd9", "#d6c8aa"]
COTTO = ["#cdb79c", "#b98b6c", "#a97a5e", "#c79d7c"]
STONE = ["#e6ddc8", "#d8cdb4", "#c5b99e", "#f0e9d8"]
names = lambda *heads: [n for n in D.build if any(n == h or n.startswith(h) for h in heads)]
XD0, ZB0 = r4(XD - .1), r4(ZB - .1)
fin = {"name": "Villa La Rotonda", "building": "architecture/la-rotonda",
       "_about": "La Rotonda: warm white lime stucco, the columns, steps and mouldings in pale Vicenza stone, terracotta roofs. Inside every wall is painted: feigned columns and gods round the hall, stuccoed and frescoed vaults, terrazzo floors.",
       "stone": {"color": "#eadfc6", "accent": "#d9ccae", "pat": "plaster"},
       "rules": [
           {"parts": ["hill"], "pattern": "materials/grass", "palette": "lawn", "_about": "the hill's grass"},
           {"parts": ["drive", "gravel", "gravel 2", "gravel 3", "gravel 4", "gravel 5", "gravel 6", "barchessa ramp", "yard", "under loggias"], "pattern": "stone/sand", "palette": "loire-gravel"},
           {"parts": ["hedges", "cypress foliage", "cypress spires", "broadleaf crowns", "lemon crowns"], "pattern": "materials/grass", "palette": ["#3f5a2c", "#334a24", "#4d6a36", "#28391b"]},
           {"parts": ["cypress trunks", "broadleaf trunks", "lemon trunks"], "pattern": "timber/bark", "palette": "oak"},
           {"parts": ["lemon pots"], "color": "#b0663f"},
           {"parts": ["gate leaves", "stair head rails"], "color": "#2c2b29"},
           {"parts": ["blind windows"], "pattern": "timber/boards", "palette": "oak"},
           {"parts": ["oculi", "hearth backs", "kitchen hearth back"], "color": "#33302b"},
           {"parts": [f"inscription {k}" for k in range(1, 5)], "color": "#4a4338"},
           {"parts": ["roof slopes", "roof hips", "lantern cap", "barchessa roof", "pediments"], "surface": "roof", "pattern": "roofs/coppi", "palette": "coppi-terracotta"},
           {"parts": ["roof slopes", "roof hips"], "pattern": "roofs/coppi", "palette": "coppi-terracotta", "_about": "the tiles"},
           {"parts": ["dome roof"], "surface": "floor", "map": "revolve", "pattern": "roofs/coppi", "palette": "coppi-terracotta"},
           {"parts": ["hall floor"], "surface": "floor", "pattern": "floors/rotonda terrazzo", "at": [0, 0]},
           {"parts": ["hall mask"], "pattern": "stone/ashlar fine", "palette": "granite"},
           {"parts": ["dome"], "side": "in", "pattern": "painted/rotonda dome", "map": "revolve", "count": 2, "offset": [0, -3.7], "_about": "Maganza's dome: figures on clouds in eight fields"},
           {"parts": names("hall arches", "hall doors", "hall lights", "hall wall"), "surface": "wall", "side": "in", "above": r4(PN), "below": r4(AT - .3), "pattern": "painted/rotonda gods", "map": "revolve", "count": 2, "align": "above",
            "_about": "Dorigny's feigned colonnade with the gods between its columns"},
           {"parts": names("hall upper wall", "hall balcony doors", "hall wall between"), "surface": "wall", "side": "in", "pattern": "painted/rotonda vault", "map": "revolve", "count": 18, "align": "above", "above": r4(AT)},
           {"parts": ["large room panels", "large room coves", "wide passage vaults", "narrow passage vaults", "small room vaults"], "surface": "ceiling", "side": "in", "pattern": "painted/rotonda vault"},
           {"parts": ["large room coves", "large room panels", "wide passage vaults", "narrow passage vaults", "small room vaults"], "side": "in", "pattern": "painted/rotonda vault"},
           {"parts": ["loggia ceilings"], "surface": "ceiling", "pattern": "painted/rotonda vault", "palette": ["#f1ead9", "#d9ceb6", "#cfc09c", "#e3dac4", "#d3c3a4", "#fbf7ec"], "_about": "the loggias' stucco"},
           {"parts": ["piano nobile floor", "thresholds", "thresholds wide"], "surface": "floor", "pattern": "floors/rotonda terrazzo field"},
           {"parts": ["attic floor", "mezzanine floors", "attic ceiling", "barchessa ties"], "pattern": "timber/boards", "palette": "oak"},
           {"parts": ["ground floor"], "surface": "floor", "pattern": "floors/terracotta", "palette": COTTO},
           {"parts": ["loggia floors"], "surface": "floor", "pattern": "floors/terracotta", "palette": COTTO, "scale": 1.5},
           {"parts": names("hearth", "columns", "flights", "cheek", "statue plinths", "acroteria", "tablets", "balcony") + ["pine cone"], "pattern": "stone/ashlar fine", "palette": STONE,
            "_about": "the pale stone of the Berici hills"},
           {"parts": names("cellar stair", "mezzanine stair", "attic stair"), "pattern": "stone/ashlar fine", "palette": STONE},
           {"parts": ["kind:moulding"], "pattern": "stone/plaster", "palette": STONE},
           {"parts": names("garden wall", "terrace wall", "gate"), "pattern": "stone/rubble", "palette": "sandstone-grey"},
           *[{"surface": "wall", "side": "in", "above": r4(PN), "below": r4(CY + .05), "within": [min(sx * XD0, sx * (BI + .1)), min(sz * ZB0, sz * (BI + .1)), max(sx * XD0, sx * (BI + .1)), max(sz * ZB0, sz * (BI + .1))],
              "pattern": "painted/rotonda room", "palette": pal, "align": "above", "_about": f"the {who} room's painted architecture"}
             for sx, sz, who, pal in ((-1, 1, "north", ["#d9c9a3", "#b48c62", "#a5764c", "#efe6d2", "#c7b189", "#b85c3a"]), (1, 1, "west", ["#c9d0bf", "#93a08c", "#7c8a78", "#f0eadb", "#b3bda6", "#8a5a4a"]),
                                      (-1, -1, "east", ["#dcc3ae", "#b07a68", "#97604f", "#f2e8da", "#cda792", "#5f7a92"]), (1, -1, "south", ["#cdd3d4", "#8fa0aa", "#74868f", "#f1ece0", "#b4c0c6", "#b9964a"]))],
           *[{"surface": "wall", "side": "in", "above": r4(PN), "below": r4(PN + top), "within": [r4(a) for a in w], "pattern": "painted/rotonda room", "align": "above", "palette": ["#ebe2cc", "#c9bda2", "#a89a7e", "#f5efe0", "#d9ceb4", "#b9946e"]}
             for top, w in [(5.5, (-XA - .1, R + .3, XA + .1, BI + .1)), (5.5, (-XA - .1, -BI - .1, XA + .1, -R - .3)), (5.3, (R + .3, -ZA - .1, BI + .1, ZA + .1)), (5.3, (-BI - .1, -ZA - .1, -R - .3, ZA + .1))]],
           *[{"surface": "wall", "side": "in", "above": r4(PN), "below": r4(PN + top), "within": [r4(a) for a in w], "pattern": "ornament/arabesque", "palette": ["#cdb491", "#efe7d4", "#a9b39a", "#c58d6c", "#dccdb0", "#b99f6e"], "scale": 1.6}
             for top, w in [(3.05, (-XC - .1 if sx < 0 else XB - .1, sz * BI - .1 if sz < 0 else ZD - .1, -XB + .1 if sx < 0 else XC + .1, -ZD + .1 if sz < 0 else BI + .1)) for sx in (-1, 1) for sz in (-1, 1)]],
           {"side": "in", "pattern": "stone/plaster", "palette": "plaster-white"},
           {"pattern": "stone/plaster", "palette": STUCCO, "_about": "the stucco"}]}
rotonda_paint.write(R)
write_json("assets/finishes/la-rotonda.json", fin)
index_add(("Architecture", "architecture/la-rotonda"), ("Finishes", "finishes/la-rotonda"))
