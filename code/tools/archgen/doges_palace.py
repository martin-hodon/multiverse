# THE DOGE'S PALACE, Venice (Palazzo Ducale: the Molo wing 1340-1419, the Piazzetta wing to 1424, the Porta della Carta
# 1438-42, the courtyard's Renaissance east wing after the fire of 1483, the Scala dei Giganti 1485, the Bridge of Sighs
# about 1600): the Venetian Gothic turned upside down -- an open ARCADE of stout columns at the foot, over it a LOGGIA of
# twice as many ogee arches under pierced QUATREFOIL roundels, and over that, on the lightest of supports, the great flat
# WALL in a lozenge lattice of white Istrian stone and pink Verona marble, a few tall pointed windows in it, the two
# BALCONY-WINDOWS (1404 on the Molo, 1536 on the Piazzetta), the white merlons along the top, pinnacles on the corners and
# the sculpted corners (Noah, Adam and Eve, the Judgment of Solomon; Raphael, Michael, Gabriel over them).
#
# PLAN: OpenStreetMap's outline of the palace (way 138803915, code/tools/archgen/osm/doges-palace.json, (c) OpenStreetMap
# contributors, ODbL 1.0), turned 15.68 degrees so the Molo front runs along x, kept to its main lines: the Molo front
# 73.7 m (x -39.6 .. 34.1), the Piazzetta front 76.8 m (z -5.9 .. 70.9), the rio front slanting from x 34.1 to 38.0;
# the COURT 35 x 50 m (x -21.7 .. 13.4, z -5.9 .. 44.6) and the Cortile dei Senatori north of it to z -23.3; the
# FOSCARI block between the court and the basilica (x -34.1 .. -1.4, z -13.4 .. -5.9) with the Porta della Carta at its
# west end in the recess OSM shows, the Arco Foscari at its east end; the SCALA DEI GIGANTI where OSM maps it (x 1.4 ..
# 10.7, 4.4 m wide); the east wing running on north behind the basilica; the BRIDGE OF SIGHS (x 35.9 .. 45.4, z 27.2 ..
# 31.5), the Ponte della Paglia and the Prigioni Nuove across the Rio di Palazzo, all from the same extract.
# WELL KNOWN: 17 arches on the Molo, 18 on the Piazzetta, twice as many in the loggia; the Sala del Maggior Consiglio
# 53 x 25 m behind the Molo front on the floor over the loggia, Tintoretto's Paradiso on its east wall; the two
# bronze well-heads; Sansovino's Mars and Neptune on the Scala dei Giganti; OSM's height 24 m to the cornice.
# ESTIMATED: the storeys (portico to 7.8 m, loggia to 14.0, wall to 25.6), the columns (1.0 m and 0.4 m across), the
# porticoes' depths (5 m outside, 4 m in the court), the windows' places, the Porta della Carta's and the Arco Foscari's
# heights, the bridges' levels, the prison block's height.
# WALKED: the porticoes, the court, the androne from the Porta della Carta to the Arco Foscari, the Scala dei Giganti to
# the court loggias and the outer loggias (through the first-floor rooms), the Bridge of Sighs from the east wing; the
# Scala d'Oro (a dog-leg in the east wing) to the piano nobile: the Sala del Maggior Consiglio, the Scrutinio, the east
# wing's hall.
# Frame: x east (the Rio di Palazzo at +x), z south (the Molo and the lagoon at +z), y up from the pavement.
#     python3 code/tools/archgen/doges_palace.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, op, index_add, ROUND, FLAT
from venetian import GOTH, OGEE, yaw_of, arcade, band, row, merlons, rope_corner, balcony, covered_bridge, frame, pt
from statuary import statue, FACE_PZ, FACE_NZ, FACE_PX, FACE_NX
from osmplan import ATTRIBUTION

D = Doc()
A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
Q = math.pi / 2
GOTH5 = {"profile": "pointed", "spread": .5}

# ---- the plan (OSM, rounded) ----------------------------------------------------------------------------------------
XW, ZS, XSE, ZSE = -39.6, 70.9, 34.1, 50.5            # the Piazzetta front, the Molo front, the SE block's rio face, its step
RIO = [(35.8, 50.5), (36.0, 25.0), (36.7, 7.3), (38.0, -23.3)]   # the rio front of the east wing, south -> north
ZN = -5.9                                             # the Piazzetta wing's north end, the court's north side
CX0, CX1, CZ1, CZN = -21.7, 13.4, 44.6, -23.3         # the court; the Cortile dei Senatori's north end (the basilica)
NX0, NX1, NZ0 = -34.1, -1.4, -13.4                    # the Foscari block (the Porta della Carta at NX0, the Arco at NX1)
T = 0.8                                               # the fronts' walls
Y1, Y2, Y3 = 7.8, 14.0, 25.6                          # the loggia's floor, the piano nobile's, the cornice
YS = Y3 + .4                                          # the ceiling slab's top: the roofs and the crest stand on it
PD, CD = 5.0, 4.0                                     # the porticoes' depths: outside, in the court
SOI = ZS - T - PD - T / 2                             # 64.7: the Molo portico's back wall (its middle)
WOI = XW + T + PD + T / 2                             # -33.4: the Piazzetta portico's back wall
SCI = CZ1 + T + CD + T / 2                            # 49.8: the court porticoes' back walls
WCI = CX0 - T - CD - T / 2                            # -26.9
ECI = CX1 + T + CD + T / 2                            # 18.6
SALA = (XW + T, CZ1 + T, 14.4, ZS - T)                # the Sala del Maggior Consiglio: 53.2 x 24.7 m
XB0, XB1, ZB0, ZB1 = 35.9, 45.4, 27.2, 31.5           # the Bridge of Sighs (OSM)
QZ = 86.0                                             # the Molo's edge on the lagoon
WATER = -0.6


def rio_x(z):
    """the rio front's x at z (its face)"""
    if z >= RIO[0][1]: return XSE
    for (x0, z0), (x1, z1) in zip(RIO, RIO[1:]):
        if z1 <= z <= z0: return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return RIO[-1][0]


# ================================================================ THE SITE: the pavement, the rio and the lagoon
LAND_W = [(-70, -78), (40.0, -78), (39.9, -65.2), (39.1, -47.6), (38.3, -30.4), (38.0, -23.3), (36.7, 7.3), (36.0, 25.0), (35.8, 50.5), (XSE, ZSE), (XSE, ZS), (36.5, ZS), (36.5, QZ), (-70, QZ)]
LAND_E = [(47.2, -78), (70, -78), (70, QZ), (45.4, QZ), (45.4, 13.5)]
for nm, P in (("pavement", LAND_W), ("pavement east", LAND_E)):
    A(nm, {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P]}, "height": .3, "walked": True, "at": [[0, -.3, 0, 0]]},
      about="the trachyte paving of the Piazzetta, the Molo and the court" if nm == "pavement" else "the Riva degli Schiavoni past the rio")
MX, MZ, MHW, MHD = 0.0, 16.0, 70.0, 94.0              # the water's rectangle: the rio and the lagoon in it, by their shore
SHORE = [(40.0, -78), (47.2, -78), (45.4, 13.5), (45.4, QZ), (70, QZ), (70, 110), (-70, 110), (-70, QZ), (36.5, QZ), (36.5, ZS), (XSE, ZS), (XSE, ZSE),
         (35.8, 50.5), (36.0, 25.0), (36.7, 7.3), (38.0, -23.3), (38.3, -30.4), (39.1, -47.6), (39.9, -65.2)]
MOAT = {"pool": True, "hw": MHW, "hd": MHD, "w": 0, "depth": 3.0, "surface": WATER, "x": MX, "z": MZ, "shore": [[r4(x - MX), r4(z - MZ)] for x, z in SHORE]}
A("rio wall foot", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in [(XSE - .3, ZS), (XSE - .3, ZSE - .3), (35.5, 50.2), (35.7, 25.0), (36.4, 7.3), (37.7, -23.3), (38.0, -30.4), (38.8, -47.6), (39.6, -65.2), (39.7, -78), (40.0, -78), (39.9, -65.2), (39.1, -47.6), (38.3, -30.4), (38.0, -23.3), (36.7, 7.3), (36.0, 25.0), (35.8, 50.5), (XSE, ZSE), (XSE, ZS)]]},
                     "height": 2.7, "at": [[0, -3.0, 0, 0]]}, about="the palace's foot in the rio: Istrian stone to below the water")

# ================================================================ THE TWO FRONTS: arcade, loggia, wall
COL = dict(r=.5, shaft=3.0, cap=1.2, sides=12)                     # the portico's stout columns, no bases
LOG = dict(r=.2, shaft=2.4, cap=.45, sides=8)                      # the loggia's, half the span
Q4 = {"ring": True}                                               # the pierced tracery: arches, interlocking rings, quatrefoils (venetian.lace)                                         # the quatrefoil roundels over the loggia's columns
PAR = {"h": .95, "t": .28}
BAL_ = {"open": True, "h": .95, "posts": 5}                       # the outer loggias' open balustrades
MOLO = ((XW, ZS), (XSE, ZS))
PIAZ = ((XW, ZN), (XW, ZS - T))                                   # (the Molo's band runs past the corner)
arcade(A, "molo arcade", *MOLO, 17, 0, Y1, **COL, about="the PORTICO on the Molo: 17 pointed arches on short stout columns, without bases (the paving has risen round them)")
arcade(A, "piazzetta arcade", *PIAZ, 18, 0, Y1, **COL, ends=(True, True), about="the PORTICO on the Piazzetta: 18 arches")
arcade(A, "molo loggia", *MOLO, 34, Y1, Y2, **LOG, head=OGEE, quatre=Q4, parapet=BAL_,
       about="the LOGGIA: 34 ogee arches, twice the portico's, under a row of pierced QUATREFOIL roundels")
arcade(A, "piazzetta loggia", *PIAZ, 36, Y1, Y2, **LOG, head=OGEE, quatre=Q4, parapet=BAL_)
# the two red columns of the Piazzetta loggia (the ninth and tenth from the south: sentences were read between them)
_pl = frame(*PIAZ); _bay = _pl[0] / 36
A("red columns", {"type": "column", "radius": .21, "height": LOG["shaft"], "sides": 8,
                  "at": [[r4(XW + T / 2), Y1, r4(ZS - T - _bay * k), 0] for k in (9, 10)]}, about="the two RED columns of Verona marble in the Piazzetta loggia")
# the NORTH end of the Piazzetta wing over the Porta della Carta's recess: one bay of the portico, two of the loggia
NEND = ((NX0, ZN), (XW + T, ZN))
arcade(A, "north arcade", *NEND, 1, 0, Y1, **COL, ends=(True, False))
arcade(A, "north loggia", *NEND, 2, Y1, Y2, **LOG, head=OGEE, quatre=Q4, parapet=BAL_, ends=(True, False))
# the SE end on the rio: one bay of the portico and two of the loggia open to the Ponte della Paglia, then wall
SEND = ((XSE, ZS - T), (XSE, SOI + T / 2))
arcade(A, "rio arcade", *SEND, 1, 0, Y1, **COL, ends=(False, True))
arcade(A, "rio loggia", *SEND, 2, Y1, Y2, **LOG, head=OGEE, quatre=Q4, parapet=BAL_, ends=(False, True))

# THE GREAT WALL: the windows -- on the Molo two, the balcony-window of 1404 in the middle, two, and at the east end the
# two set lower (the rooms behind them are lower); two oculi; on the Piazzetta three, the balcony of 1536, three
BIG = dict(w=2.4, sill=2.6, spr=7.4)
LOW = dict(w=2.2, sill=1.2, spr=5.2)
BAL = dict(w=3.0, sill=.3, spr=7.0)
SEGW = {"profile": "segmental", "rise": .35}
SURR = {"head": False, "keystone": False, "band": .3, "depth": .12}
def win(at, w, sill, spr, **kw):
    return op(r4(at), w, sill, spr, GOTH, surround=SURR, **kw)
LM = frame(*MOLO)[0]
xm = lambda x: x - (XW + XSE) / 2                                  # (an opening's `at` from the front's middle)
molo_w = [win(xm(x), **BIG) for x in (-31.5, -21.5, 8.5, 17.0)] + [win(xm(x), **LOW) for x in (24.0, 29.5)]
molo_w += [win(xm(-2.75), **BAL, tracery={"lights": 3, "style": "perpendicular"}, glass=True)]
molo_w += [op(r4(xm(x)), 1.3, 9.6, 9.6, ROUND, foot=ROUND) for x in (-11.5, 13.0)]
band(A, "molo wall", *MOLO, T, Y2, Y3 - Y2, [{"openings": molo_w}],
     about="the GREAT WALL in its lozenge lattice of Istrian stone and Verona marble: the tall windows, the balcony-window of 1404, two oculi")
zp = lambda z: z - (ZN + ZS - T) / 2
piaz_w = [win(zp(z), **BIG) for z in (5.5, 14.5, 23.5, 41.5, 50.5, 59.5)] + [win(zp(32.0), **BAL, tracery={"lights": 3, "style": "perpendicular"}, glass=True)]
band(A, "piazzetta wall", *PIAZ, T, Y2, Y3 - Y2, [{"openings": piaz_w}], about="the Piazzetta's great wall, the balcony of 1536 in the middle")
band(A, "north wall", (NX0, ZN), (XW + T, ZN), T, Y2, Y3 - Y2, [{"openings": [win(0, 2.0, 2.6, 7.0)]}])
band(A, "north wall inner", (CX0 - T, ZN), (NX0, ZN), T, 0, Y2, [{"h": Y1, "openings": []}, {"openings": [op(r4(frame((CX0 - T, ZN), (NX0, ZN))[0] / 2 - 6.0), 2.0, 0, 2.4, ROUND, glass=False)]}],
     about="the Piazzetta wing's north wall against the Foscari block, a door through it on the first floor")
band(A, "north wall upper", (CX0 - T, ZN), (NX0, ZN), T, Y2, Y3 - Y2, [{"openings": []}])
band(A, "rio end wall", (XSE, ZS - T), (XSE, ZSE - T), T, Y2, Y3 - Y2, [{"openings": row(frame((XSE, ZS - T), (XSE, ZSE - T))[0], 4.5, 1.8, 2.4, 6.4, GOTH)}])
band(A, "rio end lower", (XSE, SOI + T / 2), (XSE, ZSE - T), T, 0, Y2, [{"h": Y1, "openings": row(SOI + T / 2 - ZSE + T, 4.5, 1.4, 2.0, 4.6, GOTH)},
                                                                       {"openings": row(SOI + T / 2 - ZSE + T, 4.5, 1.4, 1.2, 4.0, GOTH)}])

# THE CORNERS: the corner groups over the portico's corner capitals, the archangels over them at the loggia, the rope
# moulding up the wall's corners, a pinnacle on each corner of the crest
CORN = {"se": (XSE, ZS, (-1, -1)), "sw": (XW, ZS, (1, -1)), "nw": (XW, ZN, (1, 1))}
for k, (x, z, (sx, sz)) in CORN.items():
    A(f"{k} corbels", box(1.5, 1.5, .45, [[r4(x), r4(COL["shaft"] + COL["cap"] - .45), r4(z), 0],
                                         [r4(x), r4(Y1 + LOG["shaft"] + LOG["cap"] - .45), r4(z), 0]], cantilever=True),
      about="the corbels the corner sculptures stand on")
GROUPS = {"se": ("noah", "man", "raphael"), "sw": ("adam", "eve", "michael"), "nw": ("solomon", "woman", "gabriel")}
for k, (x, z, (sx, sz)) in CORN.items():
    g1, g2, ang = GROUPS[k]
    face = math.atan2(-sz, -sx) * 0 + {"se": -0.785, "sw": -2.356, "nw": 2.356}[k]   # (their rotY: looking out across the corner)
    yA = COL["shaft"] + COL["cap"]
    A(f"{k} group 1", statue((x - sx * .4, yA, z - sz * .4), kind="man", pose="stand", style="gothic", stone="marble", scale=1.05, face=face, seed=3),
      about={"se": "the DRUNKENNESS OF NOAH on the corner by the Ponte della Paglia", "sw": "ADAM AND EVE, the Fall, on the Piazzetta corner",
             "nw": "the JUDGMENT OF SOLOMON by the Porta della Carta"}[k])
    A(f"{k} group 2", statue((x - sx * .45 + sx * .05, yA, z - sz * .05), kind="woman" if g2 in ("eve", "woman") else "man", pose="stand", style="gothic",
                             stone="marble", scale=1.0, face=face, seed=5))
    A(f"{k} archangel", statue((x - sx * .4, Y1 + LOG["shaft"] + LOG["cap"], z - sz * .4), kind="man", pose="stand", style="gothic", stone="marble", scale=1.15,
                               wings="raised", face=face, seed=9), about=f"the archangel {ang.title()} over the corner")
rope_corner(A, "corner ropes", [(XSE - .12, ZS - .12), (XW + .12, ZS - .12), (XW + .12, ZN + .12)], Y2, Y3 - Y2, r=.22,
            about="the twisted rope moulding up the corners")

# THE BALCONY-WINDOWS' dress
JUST = statue((0, 0, 0), kind="woman", pose="stand", style="gothic", stone="marble", scale=1.2, hold={"R": "items/weapons/sword"}, seed=21)
balcony(A, "molo balcony", *MOLO, -2.75 - XW, Y2 + .35, w=5.2, pier_h=11.6, gable_h=3.4, gable_y=Y2 + 9.4,
        statue={**JUST, "data": {**JUST["data"], "face": FACE_PZ}}, about="the BALCONY of 1404 on the Molo, its aedicule and Justice on top")
balcony(A, "piazzetta balcony", *PIAZ, 32.0 - ZN, Y2 + .35, w=5.2, pier_h=11.6, gable_h=3.4, gable_y=Y2 + 9.4,
        statue={**JUST, "data": {**JUST["data"], "face": FACE_NX, "seed": 22}}, about="the BALCONY of 1536 on the Piazzetta")

# ================================================================ THE COURT
CCOL = dict(r=.42, shaft=3.0, cap=1.0, sides=10)
CLOG = dict(r=.18, shaft=2.5, cap=.4, sides=8)
CS = ((CX1, CZ1), (CX0, CZ1))                                      # the court's south side (the Molo wing's back), facing north
CW = ((CX0, CZ1 + T), (CX0, ZN))                                   # its west side, facing east
CE = ((CX1, CZN), (CX1, CZ1 + T))                                  # its east side (the Renaissance front), facing west
CN = ((CX0, ZN), (NX1 - T, ZN))                                        # its north side: the Foscari block's back, facing south
arcade(A, "court south arcade", *CS, 8, 0, Y1, **CCOL, head=ROUND, ends=(False, True), about="the court's Gothic portico on the Molo wing's side")
arcade(A, "court west arcade", *CW, 12, 0, Y1, **CCOL, head=ROUND)
arcade(A, "court south loggia", *CS, 16, Y1, Y2, **CLOG, head=GOTH5, quatre={"ring": True, "foil": False}, parapet=PAR, ends=(False, True), about="the court's loggia over it")
arcade(A, "court west loggia", *CW, 24, Y1, Y2, **CLOG, head=GOTH5, quatre={"ring": True, "foil": False}, parapet=PAR)
# the Renaissance east front (Rizzo, Lombardo): round arches on piers below, pointed ones above, two storeys of rich windows
LE = frame(*CE)[0]
_sb = int((-9.8 - CZN) / (LE / 32))
arcade(A, "court east arcade", *CE, 16, 0, Y1, r=.4, shaft=4.6, cap=.4, piers=1.0, head=ROUND, about="the RENAISSANCE east front: round arches on piers")
arcade(A, "court east loggia", *CE, 32, Y1, Y2, **CLOG, head=GOTH5, quatre={"ring": True, "foil": False}, parapet=PAR, open_bays=(_sb - 1, _sb, _sb + 1),
       about="its loggia, open where the Scala dei Giganti arrives")
ROUND4 = {**ROUND, "seg": 4}
REN = {"head": "pediment", "pediment": "alternate", "keystone": False}
band(A, "court east wall", *CE, T, Y2, Y3 - Y2, [{"h": 5.8, "openings": row(LE, 4.3, 1.5, 1.4, 4.2, ROUND4, end=2.0, surround=REN)},
                                                {"openings": row(LE, 4.3, 1.4, 1.2, 3.8, ROUND4, end=2.0, surround={"head": "cornice"})}],
     about="the east front's upper storeys, the windows under alternate pediments")
LS = frame(*CS)[0]
band(A, "court south wall", *CS, T, Y2, Y3 - Y2, [{"openings": row(LS, 8.0, 2.4, 2.6, 7.4, GOTH) + [op(r4(x), 1.2, 9.7, 9.7, ROUND, foot=ROUND) for x in (-12.0, 4.0)]}],
     about="the court side of the Sala del Maggior Consiglio")
LW = frame(*CW)[0]
band(A, "court west wall", *CW, T, Y2, Y3 - Y2, [{"openings": row(LW, 6.5, 2.2, 2.6, 7.0, GOTH)}])
LN = frame(*CN)[0]
band(A, "court north wall", *CN, T, 0, Y3, [{"h": Y1, "openings": row(LN, 4.2, 2.6, 0, 3.4, ROUND, glass=False)},
                                            {"h": Y2 - Y1, "openings": row(LN, 4.2, 1.4, 1.2, 4.0, ROUND)},
                                            {"openings": row(LN, 4.2, 1.6, 2.2, 7.0, ROUND)}],
     about="the Foscari block's court face (the clock front): blind arches below, windows over them")
# the two bronze WELL-HEADS (1554, 1559) in the court's middle
WELLS = [(-4.15, 9.0), (-4.15, 30.0)]
A("well steps", {"type": "column", "radius": 1.6, "height": .2, "sides": 8, "at": [[x, 0, z, 0] for x, z in WELLS]}, about="the wells' stepped octagonal base")
A("well steps 2", {"type": "column", "radius": 1.25, "height": .2, "sides": 8, "at": [[x, .2, z, 0] for x, z in WELLS]})
A("well-head foot", {"type": "column", "radius": .95, "height": .14, "sides": 16, "at": [[x, .4, z, 0] for x, z in WELLS]}, about="the moulded foot")
A("well-heads", {"type": "column", "radius": .82, "height": .82, "sides": 16, "taper": 1.12, "at": [[x, .54, z, 0] for x, z in WELLS]},
  about="the two bronze WELL-HEADS by Alfonso Alberghetti and Niccolo dei Conti")
A("well-head mouldings", {"type": "column", "radius": .97, "height": .1, "sides": 16, "at": [[x, 1.36, z, 0] for x, z in WELLS]})
A("well-head rims", {"type": "column", "radius": 1.04, "height": .14, "sides": 16, "at": [[x, 1.46, z, 0] for x, z in WELLS]})

# THE SCALA DEI GIGANTI: straight up from the court to the east wing's loggia, on the Arco Foscari's axis
SGZ, SGW, SG1 = -9.8, 4.4, 10.7
n_sg = 36; run_sg = .26
A("scala dei giganti", {"type": "flight", "width": SGW, "run": run_sg, "rise": r4(Y1 / n_sg), "base": 0, "top": Y1, "landing": 0,
                        "at": [[r4(SG1 - n_sg * run_sg), 0, r4(SGZ + SGW / 2), 0]], "railing": {"type": "balusters"}},
  about="the SCALA DEI GIGANTI (Antonio Rizzo, 1485): one straight flight from the court to the loggia, where the doges were crowned")
A("scala dei giganti landing", box(CX1 - SG1, SGW, Y1, [[r4((CX1 + SG1) / 2), 0, SGZ, 0]], walked=True), about="its landing before the loggia")
A("mars", statue((SG1 + .5, Y1, SGZ - SGW / 2 + .45), kind="man", pose="spear bearer", style="roman", stone="marble", scale=2.2, face=FACE_NX,
                 hold={"R": "items/weapons/spear"}, seed=31), about="Sansovino's MARS (1567)")
A("neptune", statue((SG1 + .5, Y1, SGZ + SGW / 2 - .45), kind="man", pose="contrapposto", style="roman", stone="marble", scale=2.2, face=FACE_NX,
                    hold={"R": "items/weapons/winged-spear"}, seed=32), about="Sansovino's NEPTUNE")

# ================================================================ THE FOSCARI BLOCK: the Porta della Carta, the androne, the Arco Foscari
band(A, "foscari north wall", (NX1 - T, NZ0), (NX0 + 1.2, NZ0), T, 0, Y3, [{"openings": []}], about="the Foscari block against the basilica")
LG = NZ0 - ZN
band(A, "porta della carta", (NX0, NZ0), (NX0, ZN), 1.2, 0, Y3,
     [{"h": 9.9, "openings": [op(0, 3.6, 0, 4.2, GOTH, glass=False)]}, {"h": 7.6, "openings": [op(0, 3.2, .5, 3.7, GOTH, glass=False, tracery={"lights": 4})]}, {"openings": []}],
     about="the PORTA DELLA CARTA (Giovanni and Bartolomeo Bon, 1438-42): the gate, the great traceried window over it")
GP = [(NX0 - .5, NZ0 + .55), (NX0 - .5, ZN - .55)]
A("porta della carta piers", box(1.0, 1.1, 18.0, [[r4(x), 0, r4(z), 0] for x, z in GP], cantilever=True), about="its pinnacled side piers, the Virtues in their niches")
A("porta della carta pinnacles", {"type": "pinnacle", "w": 1.0, "h": 2.4, "s": 4.2, "sides": 8, "crockets": 3, "at": [[r4(x), 18.0, r4(z), 0] for x, z in GP]})
GW = abs(LG) - 2.4
CROWN = [[-GW / 2, 0], [GW / 2, 0], [GW / 2 * .85, 1.8], [GW / 2 * .45, 3.6], [GW / 2 * .2, 5.2], [0, 6.4], [-GW / 2 * .2, 5.2], [-GW / 2 * .45, 3.6], [-GW / 2 * .85, 1.8]]
A("porta della carta crown", {"type": "screen", "outline": [[r4(u), r4(v)] for u, v in CROWN], "t": .4, "at": [[r4(NX0 - .4), 17.5, r4((NZ0 + ZN) / 2), -Q]]},
  about="its crowning ogee gable with St Mark's roundel, Justice on the point")
A("porta della carta ledge", box(.8, 3.4, .3, [[r4(NX0 - .4), 9.4, r4((NZ0 + ZN) / 2), 0]], cantilever=True))
A("justice", statue((NX0 - .2, 23.9, (NZ0 + ZN) / 2), kind="woman", pose="stand", style="gothic", stone="marble", scale=1.3, face=FACE_NX,
                    hold={"R": "items/weapons/sword"}, seed=41), about="JUSTICE with sword and scales on the Porta della Carta")
A("foscari", statue((NX0 - .45, 9.7, (NZ0 + ZN) / 2 + .5), kind="man", pose="kneeling", style="gothic", stone="marble", scale=1.1, face=FACE_NX, seed=42),
  about="Doge Francesco Foscari kneeling before the lion of St Mark")
for i, (x, z) in enumerate(GP):
    for j, y in enumerate((5.0, 11.0)):
        A(f"virtue {i}{j}", statue((x - .8, y, z), kind="woman", pose="stand", style="gothic", stone="marble", scale=.9, face=FACE_NX, seed=50 + i * 2 + j),
          about="the Cardinal Virtues in the gate's niches" if i + j == 0 else None)
A("virtue ledges", box(.6, .9, .25, [[r4(x - .8), y - .25, r4(z), 0] for x, z in GP for y in (5.0, 11.0)], cantilever=True))
# the androne's floor over it, the first floor's room reached from the Piazzetta wing
A("foscari floor", box(NX1 - NX0 - 1.2 - T, ZN - NZ0 - T, .4, [[r4((NX0 + 1.2 + NX1 - T) / 2), Y1 - .4, r4((NZ0 + T + ZN) / 2), 0]]),
  about="the vault of the ANDRONE FOSCARI, the passage from the gate to the court; the first floor over it")
band(A, "arco foscari wall", (NX1, ZN), (NX1, NZ0), T, 0, Y3, [{"h": Y1, "openings": [op(0, 4.0, 0, 5.2, ROUND, glass=False)]},
                                                         {"h": Y2 - Y1, "openings": [op(0, 1.4, 1.4, 4.2, ROUND)]}, {"openings": []}],
     about="the ARCO FOSCARI: the arch from the androne into the court, on the Scala dei Giganti's axis")
AF = [[-3.4, 0], [-2.0, 0], [-2.0, 5.2]] + [[r4(2.0 * math.cos(a)), r4(5.2 + 2.0 * math.sin(a))] for a in [math.pi * k / 8 for k in range(8, -1, -1)][1:-1]] + \
     [[2.0, 5.2], [2.0, 0], [3.4, 0], [3.4, 16.0], [-3.4, 16.0]]
A("arco foscari frame", {"type": "screen", "outline": AF, "t": .45, "at": [[r4(NX1 + .45), 0, r4((ZN + NZ0) / 2), Q]]},
  about="the Arco Foscari's frontispiece in bands of white Istrian stone and red Verona marble, its niches and pinnacles")
A("arco foscari pinnacles", {"type": "pinnacle", "w": .5, "h": 1.4, "s": 2.8, "sides": 4, "crockets": 2,
                             "at": [[r4(NX1 + .22), 16.0, r4((ZN + NZ0) / 2 + k), 0] for k in (-3.0, -1.5, 0, 1.5, 3.0)]})
A("adam and eve", statue((NX1 + .7, 8.6, (ZN + NZ0) / 2 - 2.6), kind="man", pose="contrapposto", style="roman", stone="bronze", scale=1.0, face=FACE_PX, seed=61),
  about="Rizzo's Adam and Eve (bronze copies) on the Arco Foscari")
A("eve", statue((NX1 + .7, 8.6, (ZN + NZ0) / 2 + 2.6), kind="woman", pose="contrapposto", style="roman", stone="bronze", scale=1.0, face=FACE_PX, seed=62))
A("arco foscari ledges", box(.8, 1.0, .3, [[r4(NX1 + .65), 8.3, r4((ZN + NZ0) / 2 + k), 0] for k in (-2.6, 2.6)], cantilever=True))

# ================================================================ THE INNER WALLS: the porticoes' backs, ground and first floor
DOOR = lambda at: op(r4(at), 2.4, 0, 2.6, ROUND, glass=False)
def inner(name, a, b, doors0, doors1, about=None):
    L = math.dist(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    s = lambda p: (p[0] - m[0]) * d[0] + (p[1] - m[1]) * d[1]
    # (a storey a wall: the floors bear on their heads, not through them -- a slab through a wall is a floor inside it)
    band(A, name, a, b, T, 0, Y1 - .4, [{"openings": [DOOR(s(p)) for p in doors0]}], about=about)
    band(A, name + " upper", a, b, T, Y1, Y2 - Y1 - .4, [{"openings": [DOOR(s(p)) for p in doors1]}])
inner("molo portico back", (33.3, SOI - T / 2), (WOI + T / 2, SOI - T / 2), [(x, 0) for x in (-24.0, -2.75, 20.0)], [(x, 0) for x in (-26.0, -8.0, 10.0, 27.0)],
      about="the porticoes' back walls, doors into the ground-floor rooms and the first floor's")
inner("piazzetta portico back", (WOI + T / 2, SOI + T / 2), (WOI + T / 2, ZN + T), [(0, z) for z in (8.0, 32.0, 52.0)], [(0, z) for z in (2.0, 22.0, 42.0)])
inner("court south back", (WCI - T / 2, SCI + T / 2), (ECI + T / 2, SCI + T / 2), [(x, 0) for x in (-20.0, -2.75, 9.0)], [(x, 0) for x in (-15.0, 6.0)])
inner("court west back", (WCI - T / 2, ZN + T), (WCI - T / 2, SCI - T / 2), [(0, z) for z in (8.0, 32.0)], [(0, z) for z in (2.0, 26.0, 40.0)])
inner("court east back", (ECI + T / 2, SCI - T / 2), (ECI + T / 2, CZN), [(0, z) for z in (-16.0, 6.0, 30.0)], [(0, z) for z in (-4.0, 20.0, 38.0)])

# ================================================================ THE RIO FRONT (the east wing's, Renaissance) and the block behind the basilica
RIO_T = [{"h": Y1, "openings": None}, {"h": Y2 - Y1, "openings": None}, {"h": 5.8, "openings": None}, {"openings": None}]
for i, (p0, p1) in enumerate(zip(RIO, RIO[1:])):
    a, b = (p0, p1)
    L, dd, nn = frame(a, b)
    s_b = ((ZB0 + ZB1) / 2 - (a[1] + b[1]) / 2) / dd[1] if a[1] >= (ZB0 + ZB1) / 2 >= b[1] else None
    t1 = row(L, 3.1, 1.3, 1.3, 4.0, SEGW, skip=[(s_b, 2.8)] if s_b is not None else ())
    if s_b is not None: t1 += [op(r4(s_b), 1.8, 0, 2.6, FLAT, glass=False)]
    tiers = [{"h": Y1, "openings": row(L, 3.1, 1.0, 3.2, 4.8, FLAT)}, {"h": Y2 - Y1, "openings": t1},
             {"h": 5.8, "openings": row(L, 3.1, 1.4, 1.2, 4.3, SEGW)}, {"openings": row(L, 3.1, 1.2, 1.4, 3.6, FLAT)}]
    band(A, f"rio front {i + 1}", a, b, T, 0, Y3, tiers, about="the RIO FRONT, Renaissance: Istrian stone straight out of the water, the door to the Bridge of Sighs" if i == 0 else None)
# the string courses along the rio front, at each floor
_sc = []
for p0, p1 in zip(RIO, RIO[1:]):
    L_, dd_, nn_ = frame(p0, p1)
    for yy in (Y1 - .3, Y2 - .3, Y2 + 5.5):
        c_ = pt(p0, dd_, nn_, L_ / 2, .1)
        _sc.append((r4(L_), [r4(c_[0]), r4(yy), r4(c_[1]), r4(yaw_of(dd_))]))
for Lk in sorted({g[0] for g in _sc}):
    A(f"rio string courses {Lk}", {"type": "box", "width": Lk, "length": .2, "height": .3, "at": [g[1] for g in _sc if g[0] == Lk]})
band(A, "rio step", (XSE, ZSE), (RIO[0][0] - T, ZSE), T, 0, Y3, [{"openings": []}])
# the east wing's north end and the block behind the basilica (to the Canonica): plain, a door through from the wing
NE = [(13.4, -23.3), (13.4, -38.6), (28.7, -38.6), (28.7, -47.1), (27.0, -47.1), (27.0, -56.1), (23.5, -56.1), (23.5, -65.0), (36.8, -65.0), (36.8, -70.9),
      (39.8, -70.9), (39.9, -65.2), (39.1, -47.6), (38.3, -30.4), (38.0, -23.3)]
A("canonica block", {"type": "enclosure", "plan": {"points": [[x, z] for x, z in NE]}, "thickness": T, "height": Y3, "interior": False,
                     "tiers": [{"h": Y1, "openings": {"every": 5.0, "width": 1.3, "sill": 2.0, "springing": 4.4, "head": ROUND}},
                               {"h": Y2 - Y1, "openings": {"every": 4.2, "width": 1.3, "sill": 1.2, "springing": 3.8, "head": ROUND}},
                               {"openings": {"every": 4.2, "width": 1.4, "sill": 2.0, "springing": 6.0, "head": ROUND}}],
                     "faces": {**{str(i): [] for i in range(10)}, "14": [{"h": Y1, "openings": [DOOR(0)]}, {"openings": []}]}, "at": [[0, 0, 0, 0]]},
  about="the palace's wing behind the basilica, along the rio to the Canonica")
A("canonica roof", {"type": "prism", "plan": {"points": [[x, z] for x, z in NE]}, "height": .4, "flatRoof": True, "at": [[0, Y3, 0, 0]]})

# ================================================================ FLOORS, THE CEILING SLAB, THE ROOMS
def U(o_out, o_court, xs=None):
    """the wings' plan between the fronts' inner faces (o_out in from the fronts, o_court in from the court's faces)"""
    return [(XW + o_out, ZN + o_out), (CX0 - o_court, ZN + o_out), (CX0 - o_court, CZ1 + o_court), (CX1 + o_court, CZ1 + o_court), (CX1 + o_court, CZN),
            (rio_x(CZN) - o_out, CZN), (RIO[2][0] - o_out, RIO[2][1]), (RIO[1][0] - o_out, RIO[1][1]), (RIO[0][0] - o_out, RIO[0][1] - o_out),
            (XSE - o_out, ZSE - o_out), (XSE - o_out, ZS - o_out), (XW + o_out, ZS - o_out)]
pts = lambda P: [[r4(x), r4(z)] for x, z in P]
# the porticoes' and loggias' CEILINGS: a dark soffit under each slab (their shade, so the arcades read open)
SOFF = [("molo", XW + T, XSE - T, SOI, ZS - T), ("piazzetta", XW + T, WOI, ZN + T, SOI), ("court south", WCI, ECI, CZ1, SCI),
        ("court west", WCI, CX0, ZN + T, CZ1), ("court east", CX1, ECI, CZN, CZ1)]
for nm_, x0_, x1_, z0_, z1_ in SOFF:
    A(f"{nm_} soffits", {"type": "box", "width": r4(x1_ - x0_), "length": r4(z1_ - z0_), "height": .03,
                         "at": [[r4((x0_ + x1_) / 2), r4(yy - .425), r4((z0_ + z1_) / 2), 0] for yy in (Y1, Y2)]})
A("first floor", {"type": "prism", "plan": {"points": pts(U(T, T))}, "height": .4, "at": [[0, Y1 - .4, 0, 0]]},
  about="the first floor: the loggias' floors, the porticoes' ceilings")
SDX, SDZ = 20.6, -2.6                                             # the Scala d'Oro's foot
A("piano nobile", {"type": "prism", "plan": {"points": pts(U(T, T)), "well": {"rect": [8.6, 5.2], "at": [r4(SDX + 3.3), r4(SDZ - 1.25)]}}, "height": .4,
                   "at": [[0, Y2 - .4, 0, 0]]}, about="the PIANO NOBILE's floor, the Scala d'Oro's well in it")
A("ceiling slab", {"type": "prism", "plan": {"points": pts(U(0, 0))}, "height": YS - Y3, "at": [[0, Y3, 0, 0]]}, about="the ceilings under the roofs")
A("foscari ceiling", box(NX1 - NX0, ZN - NZ0, YS - Y3, [[r4((NX0 + NX1) / 2), Y3, r4((NZ0 + ZN) / 2), 0]]))
# THE SCALA D'ORO (Sansovino, 1555-59): a dog-leg from the first floor to the piano nobile in the east wing
n_sd = 36
A("scala d'oro", {"type": "staircase", "rise": r4((Y2 - Y1) / n_sd), "run": .3, "soffit": .3, "flight": n_sd // 2, "width": 2.2,
                  "landing": {"depth": 1.8, "width": 4.7, "shift": -1.25, "then": [{"from": "back", "at": -1.25, "flight": n_sd // 2, "width": 2.2, "landing": {"depth": 1.0, "width": 2.2}}]},
                  "at": [[SDX, Y1, SDZ, 0]]}, about="the SCALA D'ORO: its gilded stucco vaults, up to the piano nobile")
# THE SALA DEL MAGGIOR CONSIGLIO
sx0, sz0, sx1, sz1 = SALA
band(A, "sala west wall", (CX0 - T, CZ1), (XW + T, CZ1), T, Y2, Y3 - Y2, [{"openings": [DOOR(-3.0)]}],
     about="between the Sala and the Sala dello Scrutinio, a door")
band(A, "sala east wall", (sx1, sz0), (sx1, sz1), T, Y2, Y3 - Y2, [{"openings": [DOOR(-9.5)]}], about="the Sala's east wall, the Paradiso on it")
A("sala ceiling", {"type": "coffered-ceiling", "width": r4(sx1 - sx0), "length": r4(sz1 - sz0), "thickness": .6, "nx": 9, "nz": 4, "depth": .25,
                   "at": [[r4((sx0 + sx1) / 2), Y3 - .6, r4((sz0 + sz1) / 2), 0]]},
  about="the gilded ceiling of the SALA DEL MAGGIOR CONSIGLIO, its painted compartments (Veronese, Tintoretto, Palma)")
A("paradiso", box(.08, 22.0, 7.0, [[r4(sx1 - .04), Y2 + 3.6, r4((sz0 + sz1) / 2 + 1.0), 0]]), about="Tintoretto's PARADISO, 22 x 9 m, over the tribune")
A("tribune", box(4.5, sz1 - sz0 - 3.0, .45, [[r4(sx1 - 2.25), Y2, r4((sz0 + sz1) / 2 + 1.0), 0]]), about="the doge's tribune")
BZ = [50.6, 54.6, 61.0, 65.0]
A("benches", box(34.0, 1.2, .45, [[r4((sx0 + sx1) / 2 - 4.0), Y2, z, 0] for z in BZ]), about="the councillors' benches in double rows down the hall")
A("sala air", {"type": "interior", "plan": {"rect": [r4(sx1 - sx0), r4(sz1 - sz0)]}, "height": r4(Y3 - .6 - Y2), "at": [[r4((sx0 + sx1) / 2), Y2, r4((sz0 + sz1) / 2), 0]]})
RIN = [(WOI + T / 2, ZN + T), (WCI - T / 2, ZN + T), (WCI - T / 2, SCI + T / 2), (ECI + T / 2, SCI + T / 2), (ECI + T / 2, CZN), (rio_x(CZN) - T, CZN),
       (RIO[2][0] - T, RIO[2][1]), (RIO[1][0] - T, RIO[1][1]), (RIO[0][0] - T, RIO[0][1] - T), (XSE - T, ZSE - T), (XSE - T, SOI - T / 2), (WOI + T / 2, SOI - T / 2)]
A("rooms air", {"type": "interior", "plan": {"points": pts(RIN)}, "height": Y1 - .4, "at": [[0, 0, 0, 0]]})
A("first floor air", {"type": "interior", "plan": {"points": pts(RIN)}, "height": Y2 - Y1 - .4, "at": [[0, Y1, 0, 0]]})
A("piano nobile air", {"type": "interior", "plan": {"points": pts(U(T, T))}, "height": Y3 - Y2, "at": [[0, Y2, 0, 0]]})

# ================================================================ THE CREST AND THE ROOFS
CREST = [MOLO, PIAZ, ((NX0, ZN), (XW, ZN)), ((XSE, ZS), (XSE, ZSE))]
for i, (a, b) in enumerate(CREST):
    L, dd, nn = frame(a, b); c = pt(a, dd, nn, L / 2, -.2)
    A(f"cornice {i + 1}", box(L, 1.0, .35, [[r4(c[0]), YS, r4(c[1]), r4(math.atan2(-dd[1], dd[0]))]]), about="the cornice under the crest" if i == 0 else None)
    merlons(A, f"merlons {i + 1}", pt(a, dd, nn, 0, -.05), pt(a, dd, nn, L, -.05), YS + .35, about="the white MERLONS along the top, leaf-shaped, spiked" if i == 0 else None)
A("corner pinnacles", {"type": "pinnacle", "w": 1.0, "h": 1.6, "s": 3.6, "sides": 8, "crockets": 3,
                       "at": [[r4(XSE - .5), YS + .35, r4(ZS - .5), 0], [r4(XW + .5), YS + .35, r4(ZS - .5), 0], [r4(XW + .5), YS + .35, r4(ZN + .5), 0]]},
  about="the aedicule pinnacles on the corners")
RI = .9                                                           # (the roofs stand behind the crest)
def hip(name, x0, x1, z0, z1, about=None, pitch=24):
    w, l = x1 - x0, z1 - z0
    along_x = w >= l
    A(name, {"type": "roof", "form": "hip", "width": r4(l if along_x else w), "length": r4(w if along_x else l), "pitch": pitch, "overhang": 0,
             "at": [[r4((x0 + x1) / 2), YS, r4((z0 + z1) / 2), r4(Q if along_x else 0)]]}, about=about)
hip("roof molo", XW + RI, XSE - RI, CZ1, ZS - RI, about="the lead ROOFS, the Sala's under the Molo's")
hip("roof piazzetta", XW + RI, CX0, ZN + RI, CZ1 + 6.0)
hip("roof east", CX1, 36.0, CZN, CZ1 + 6.0)
hip("roof foscari", NX0, NX1, NZ0, ZN)

# ================================================================ ACROSS THE RIO: the Bridge of Sighs, the prisons, the Ponte della Paglia
covered_bridge(A, "bridge of sighs", (rio_x((ZB0 + ZB1) / 2), (ZB0 + ZB1) / 2), (XB1, (ZB0 + ZB1) / 2), ZB1 - ZB0, Y1, H=2.6, drop=3.0, rise=1.6, dress={"arch": .55, "crown": .9},
               about="the BRIDGE OF SIGHS (Antonio Contin, about 1600): white Istrian stone, its two barred windows, the corridor to the prisons")
A("bridge of sighs crest", {"type": "screen", "outline": [[-2.2, 0], [2.2, 0], [1.6, .6], [.6, 1.1], [0, 1.3], [-.6, 1.1], [-1.6, .6]], "t": .25,
                            "at": [[r4((XB0 + XB1) / 2), Y1 + 3.3 + .85, r4(ZB1 - .1), 0], [r4((XB0 + XB1) / 2), Y1 + 3.3 + .85, r4(ZB0 + .1), math.pi]]},
  about="its scrolled crest")
PR = (XB1, 86.6, 13.5, 72.0)
A("prigioni", {"type": "enclosure", "plan": {"rect": [r4(PR[1] - PR[0]), r4(PR[3] - PR[2])]}, "thickness": T, "height": 16.0, "interior": False,
               "tiers": [{"h": 6.0, "openings": {"every": 8.0, "width": 1.0, "sill": 2.4, "springing": 3.6, "head": FLAT}},
                         {"openings": {"every": 8.0, "width": 1.2, "sill": 1.4, "springing": 3.4, "head": FLAT}}],
               "faces": {"0": [{"h": 6.0, "openings": {"every": 4.6, "width": 3.2, "sill": 0, "springing": 3.8, "head": ROUND, "glass": False}},
                               {"openings": {"every": 4.6, "width": 1.4, "sill": 1.4, "springing": 3.6, "head": FLAT}}]},
               "at": [[r4((PR[0] + PR[1]) / 2), 0, r4((PR[2] + PR[3]) / 2), 0]]},
  about="the PRIGIONI NUOVE (Antonio da Ponte, 1589-1614): rusticated, its arcade on the Riva")
A("prigioni roof", {"type": "roof", "form": "hip", "width": r4(PR[1] - PR[0]), "length": r4(PR[3] - PR[2]), "pitch": 22, "overhang": .3, "at": [[r4((PR[0] + PR[1]) / 2), 16.0, r4((PR[2] + PR[3]) / 2), 0]]})
PZ0, PZ1, PB0, PB1 = 72.4, 79.0, 34.5, 47.4
A("ponte della paglia", {"type": "wall", "width": r4(PB1 - PB0), "height": 3.8, "thickness": r4(PZ1 - PZ0),
                         "tiers": [{"openings": [{"at": r4((36.5 + 45.4) / 2 - (PB0 + PB1) / 2), "width": 8.6, "sill": 0, "springing": 1.4,
                                                  "head": {"profile": "segmental", "rise": 1.6}, "glass": False}]}],
                         "walked": True, "at": [[r4((PB0 + PB1) / 2), -2.6, PZ1, 0]]}, about="the PONTE DELLA PAGLIA over the rio's mouth")
A("paglia parapets", box(PB1 - PB0, .3, .9, [[r4((PB0 + PB1) / 2), 1.2, r4(PZ0 + .15), 0], [r4((PB0 + PB1) / 2), 1.2, r4(PZ1 - .15), 0]]))
A("paglia steps", {"type": "flight", "width": r4(PZ1 - PZ0 - .6), "run": .55, "rise": .2, "base": 0, "top": 1.2, "landing": 0,
                   "at": [[r4(PB0 - 6 * .55), 0, r4(PZ1 - .3), 0], [r4(PB1 + 6 * .55), 0, r4(PZ0 + .3), math.pi]]})

D.first(["pavement", "pavement east"])
D.build.remove("first floor"); D.build.insert(D.build.index("molo portico back upper"), "first floor")   # (built in order: the storey's walls, its floor, the walls on it)
ABOUT = ("THE DOGE'S PALACE, Venice (1340-1424, the east wing after 1483; x east, z south to the lagoon), on OpenStreetMap's plan "
         f"({ATTRIBUTION}): the Venetian Gothic upside down -- on the Molo (73.7 m) and the Piazzetta (76.8 m) an open PORTICO of 17 and "
         "18 pointed arches on stout baseless columns, over it the LOGGIA of twice as many ogee arches under pierced QUATREFOIL roundels, "
         "over that the great WALL in a lozenge lattice of white Istrian stone and pink Verona marble, its few tall windows and the two "
         "BALCONY-WINDOWS (1404, 1536), the white MERLONS and corner pinnacles, the sculpted corners; the PORTA DELLA CARTA and the androne "
         "to the ARCO FOSCARI; the COURT with its Renaissance east front, the two bronze well-heads and the SCALA DEI GIGANTI (Mars, Neptune); "
         "the SCALA D'ORO to the SALA DEL MAGGIOR CONSIGLIO (53 x 25 m, the gilded ceiling, the Paradiso); the BRIDGE OF SIGHS to the "
         "prisons over the Rio di Palazzo, the Ponte della Paglia, the lagoon. (code/tools/archgen/doges_palace.py, venetian.py)")
D.write("assets/architecture/doges-palace.json", name="Doge's Palace", about=ABOUT, params={"detail": 4}, era="1424-today", region="Italy",
        railing={"type": "stone"}, site={"moat": MOAT})

PINK = ["#e6c4b8", "#dcb7aa", "#edd2c7", "#f4efe6"]                # paler, desaturated Verona rose; the lattice Istrian white
SHADE = ["#5e5850", "#544f48", "#69635a", "#4c4741"]               # the shade inside the arcades (~40% of the stone's value)
BRONZE = ["#4a3b25", "#3a2e1c", "#5c4a30", "#2a2014"]              # dark weathered bronze
rules = [
    {"parts": "kind:glass", "pattern": "glass/quarries"},
    {"parts": ["molo wall", "piazzetta wall", "north wall", "rio end wall"], "surface": "wall", "side": "out", "pattern": "stone/venetian lozenge", "palette": PINK,
     "_about": "the lozenge lattice, white Istrian stone over pink Verona marble"},
    {"parts": ["court south wall", "court west wall", "court north wall", "foscari north wall", "north wall upper", "canonica block"], "surface": "wall", "side": "out",
     "pattern": "stone/brick", "palette": "brick", "_about": "the court's Gothic sides and the back walls: brick"},
    {"parts": ["arco foscari frame"], "pattern": "stone/banded ashlar", "palette": "verona", "_about": "the Arco Foscari's bands of white and red"},
    {"parts": ["red columns"], "pattern": "stone/marble", "palette": "verona"},
    {"parts": ["well-heads", "well-head rims", "well-head mouldings", "well-head foot"], "pattern": "materials/hammered", "palette": BRONZE, "_about": "the dark bronze well-heads"},
    {"parts": [f"{n} soffits" for n in ("molo", "piazzetta", "court south", "court west", "court east")], "pattern": "stone/plaster", "palette": SHADE,
     "_about": "the porticoes' and loggias' ceilings, in deep shade"},
    {"parts": ["bridge of sighs voussoirs"], "pattern": "stone/rusticated", "palette": "limestone", "_about": "the bridge's rusticated arch band"},
    {"parts": ["sala ceiling"], "pattern": "painted/caisson", "palette": "gold", "_about": "the gilded ceiling"},
    {"parts": ["paradiso"], "pattern": "painted/cloud scroll", "palette": "gold-mosaic", "_about": "the Paradiso (a crowd of saints in gold and blue)"},
    {"parts": ["benches", "tribune"], "pattern": "timber/wood", "palette": "walnut"},
    {"parts": ["prigioni"], "pattern": "stone/rusticated", "palette": "limestone"},
    {"surface": "roof", "pattern": "roofs/sheet metal", "palette": "lead", "_about": "the lead roofs"},
    {"parts": ["ceiling slab", "foscari ceiling", "canonica roof"], "side": "out", "pattern": "roofs/sheet metal", "palette": "lead", "_about": "the flats between the roofs, leaded"},
    {"parts": ["porta della carta crown", "arco foscari pinnacles", "porta della carta pinnacles"], "pattern": "stone/tracery frieze", "palette": "limestone",
     "_about": "the Bons' carved crown and pinnacles"},
    {"parts": [f"{n} back{u}" for n in ("molo portico", "piazzetta portico", "court south", "court west", "court east") for u in ("", " upper")], "side": "out",
     "pattern": "stone/plaster", "palette": SHADE, "_about": "the porticoes' and loggias' back walls, in their shade"},
    {"parts": ["porta della carta ledge", "virtue ledges", "arco foscari ledges", "se corbels", "sw corbels", "nw corbels", "molo balcony slab", "piazzetta balcony slab",
               "scala dei giganti", "scala dei giganti landing", "ponte della paglia", "paglia steps", "paglia parapets"], "pattern": "stone/ashlar fine", "palette": "limestone"},
    {"parts": ["pavement", "pavement east"], "pattern": "floors/flagstones", "palette": "trachyte", "_about": "the grey trachyte paving (masegni)"},
    {"surface": "floor", "pattern": "floors/checker diagonal", "palette": "marble-rose"},
    {"pattern": "stone/ashlar fine", "palette": "limestone", "_about": "white Istrian stone: the arcades, the loggias, the cornice and the merlons"}]
write_json("assets/finishes/doges-palace.json", {"name": "Doge's Palace", "building": "architecture/doges-palace",
           "_about": "Doge's Palace (written by code/tools/archgen/doges_palace.py): white Istrian stone below, the pink-and-white lozenge wall above, lead roofs, a gilded hall.",
           "stone": {"color": "#efe9dc", "accent": "#c9c0ae", "pat": "ashlar"}, "rules": rules})
print("doges-palace index", "added" if index_add(("Architecture", "architecture/doges-palace"), ("Finishes", "finishes/doges-palace")) else "unchanged")
