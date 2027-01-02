#!/usr/bin/env python3
"""BODIAM CASTLE (Sir Edward Dalyngrigge, licence of 1385; Sussex) WHOLE, AS IT WAS FIRST LIVED IN, on its surveyed plan:
assets/architecture/bodiam.json, its finish and its doors.

MEASURED (OpenStreetMap, osm/bodiam.json): the moat's shore; the castle's outline with its four round corner towers (8.6-9.8 m
across), the square towers in the middle of the east, south and west sides, the twin-towered gatehouse north, the chapel's bay;
the barbican, the octagon; the court's walls and cross walls. WELL KNOWN (the published plan): what each range was -- hall,
screens, pantry and buttery, kitchen along the south; great chamber, lord's rooms and chapel along the east; the retainers' hall
and kitchen west -- the towers' some 60 ft and the curtain's 41 ft over the water; the way in at a right angle, from the west
bank by the octagon and the barbican. ESTIMATED: the roofs, the floors' heights, the windows' places. EASED: the west curtain's
southern half stands two metres further out than its northern; here it runs slantwise between.

MAP frame: metres, x east, z south. The asset's is the map turned round: the gatehouse front faces +z.
    python3 code/tools/archgen/bodiam.py
"""
from kit import Doc, op, FLAT, r4
from curtain import Works, Curtain, simplify
from castlekit import Keep, win, way, loop, pool, ngon, ptd, seg, Q, PI
from osmplan import Site

NAME = "bodiam"
S = Site(NAME, origin=(51.00228, 0.54354))
RINGS = next(f for f in S.find() if f.id == 9290955).rings
m = lambda x, z: (-x, -z)
M = lambda P: [m(*p) for p in P]
D = Doc(); W = Works(D); K = Keep(D, m)
Y0, BED, H = .3, -4.2, 9.4
YW = Y0 + H                                  # the wall walk
ISLE = simplify([tuple(p) for p in RINGS[1]], .12, True)
K.mass("island", ISLE, BED, Y0, "the castle's footing in the water, the causeway before its gate and the OCTAGON, on their surveyed outline", role="ground", walked=True)

# ---------------------------------------------------------------------------------------------------- the curtain
LINE = [(-20.2, -21.7), (20.9, -21.3), (19.5, 24.6), (-21.7, 24.3)]
C = Curtain(W, "curtain", M(LINE), closed=True, ref="outer", T=2.05, H=H, ground=Y0, sink=4.5, simplify_tol=.01,
            about="the CURTAIN, straight out of the moat, 41 ft over the water")
T = dict(roof="deck", stair=True, over=5.0, storeyH=4.7)
for nm, c, R in (("north-west tower", (-21.1, -21.6), 4.5), ("north-east tower", (22.0, -19.9), 4.4), ("south-east tower", (19.0, 26.5), 4.5), ("south-west tower", (-22.5, 25.5), 4.9)):
    C.tower(nm, m(*c), R=R, kind="round", **T, about="the four ROUND TOWERS on the corners, three storeys, a newel stair in each; the well is in the south-west one" if "north-west" in nm else None)
SQ = dict(kind="square", w=1.0, newel=1.15, **T)
C.tower("west tower", m(-20.95, .9), size=(6.4, 5.5), **SQ, about="the square towers in the middle of the other three sides")
C.tower("east tower", m(20.15, 3.0), size=(6.6, 4.8), **SQ)
C.tower("postern tower", m(-1.9, 24.45), size=(8.6, 4.2), **SQ, about="the POSTERN TOWER: the back way out, from the hall's screens to a long bridge")
gt = [C.tower(f"gatehouse {s} tower", m(x, -21.5), size=(w, 3.7), back=3.2, **{**SQ, "stair": s == "east"}) for s, x, w in (("west", -4.1, 5.0), ("east", 5.25, 6.7))]
C.gatehouse("gatehouse", gt[0], gt[1], back=2.7, front=3.2, top=YW + 5.0 - .35, roof_pitch=0, width=2.8, height=4.0,
            about="the GATEHOUSE: a vaulted passage between two square towers, a chamber over it, gun loops to the field")
two = {"tracery": 2}
# (the windows the curtain had: each stretch of it a wall with the openings of the room behind; `at` runs right, seen from the field)
def stretch(nm, c, L, ops, about=None): C.gate(nm, m(*c), length=L, openings=ops, about=about)
stretch("hall wall", (9.6, 24.5), 8.0, [win(-1.2, 2.3, 3.0, 5.8, **two)], "the curtain at the great hall, its tall window over the moat")
stretch("kitchen wall", (-12.0, 24.4), 7.0, [win(-2.0, .6, 3.2, 4.6), win(2.0, .6, 3.2, 4.6)])
stretch("great chamber wall", (19.8, 13.4), 8.0, [win(-2.1, 1.3, 1.4, 2.9, **two), win(1.9, 1.3, 1.4, 2.9, **two), win(-2.1, 1.3, 5.8, 7.2, **two), win(1.9, 1.3, 5.8, 7.2, **two)])
stretch("chapel arch", (20.45, -6.9), 8.4, [op(0, 5.2, 0, 3.9, ptd(.5), glass=False)], "the curtain open to the chapel's chancel, which stands out into the moat")
stretch("retainers' wall", (-21.2, 11.5), 7.0, [win(-1.8, .5, 3.4, 4.6), win(1.8, .5, 3.4, 4.6)])
stretch("north-west wall", (-11.5, -21.6), 7.0, [win(-2, .7, 5.9, 7.0), win(2, .7, 5.9, 7.0)])
stretch("north-east wall", (13.4, -21.4), 5.0, [win(0, .7, 5.9, 7.0)])

# the chapel's bay
CB = [(20.2, -11.9), (22.9, -11.9), (22.7, -2.0), (20.2, -2.0)]
K.mass("chapel footing", CB, BED, Y0, role="ground")
K.wall("chapel east wall", (22.25, -2.0), (22.35, -11.9), 1.0, Y0, YW - .3, [win(0, 2.9, 2.6, 5.2, ptd(.6), tracery=3)],
       "the CHAPEL's east end, standing nine feet out into the moat under its great window")
K.wall("chapel bay walls", (20.6, -2.5), (21.8, -2.5), 1.0, Y0, YW - .3)
K.wall("chapel bay walls north", (20.6, -11.4), (21.8, -11.4), 1.0, Y0, YW - .3)
K.mass("chapel bay lead", CB, YW - .3, YW, role="lead")
K.battlement("chapel bay parapet", CB, YW, closed=True, skip=(3,))
W.flush(); K.roles = {**W.roles, **K.roles, "stone": W.roles["stone"] + K.roles["stone"]}
HT = D.parts["gatehouse west tower"]["at"][0][1] + D.parts["gatehouse west tower"]["height"]
K.mass("gate arch", [(-1.7, -25.2), (2.0, -25.2), (2.0, -24.3), (-1.7, -24.3)], HT - 1.5, HT, "the arch high between the towers, a slot behind it over the gate", walked=True)
K.mass("gate back", [(-1.7, -17.8), (2.0, -17.8), (2.0, -16.2), (-1.7, -16.2)], Y0 + 4.9, HT, walked=True)
K.crenels(["west tower", "east tower", "postern tower"]); K.crown(W, "gatehouse", gt, ((8.6, -25.2), (-6.6, -25.2)), HT)
K.battlement("gatehouse parapet", [(-6.6, -25.75), (8.6, -25.75), (8.6, -16.25), (-6.6, -16.25)], HT)

# --------------------------------------------------------------------------------------------- the ranges of the court
XW, XE, ZS = -11.0, 13.5, 14.2                # the court's west, east and south faces' lines
t = .8; EAVE, TOP = 6.8, YW - .55
FL = Y0 + .08
k2 = lambda at, sill=1.1, w=1.2, h=1.5: win(at, w, sill, sill + h, **two)
# south: kitchen | pantry and buttery | screens | great hall
SA, SB = (-18.9, ZS), (13.9, ZS); mid = (SA[0] + SB[0]) / 2; sx = lambda x: x - mid
K.wall("hall range front", SA, SB, t, Y0, 7.4, [way(sx(-13.4), 1.2), k2(sx(-8.4)), k2(sx(-4.9)), way(sx(-.2), 1.5, 2.3), win(sx(4.6), 1.8, 1.6, 5.0, **two), win(sx(10.0), 1.8, 1.6, 5.0, **two)],
       "the SOUTH RANGE: the great hall, the screens passage through to the postern, pantry and buttery, and the kitchen, as high as the curtain")
K.door(SA, SB, sx(-.2), Y0, 1.5, 3.0, "gothic"); K.door(SA, SB, sx(-13.4), Y0, 1.2, 2.7)
Z2 = 22.7; cz = (ZS + Z2) / 2
def cross(nm, x, ops, z0=ZS + .4, z1=Z2, top=7.2, about=None, th=.6): K.wall(nm, (x, z0), (x, z1), th, Y0, top, ops, about)
cross("kitchen wall inner", -10.3, [way(0, 1.1)])
cross("screens wall", -2.0, [way(-3.0, 1.0), way(0, 1.1), way(3.0, 1.0)], about="the THREE DOORS in the screens passage: pantry, kitchen passage, buttery")
K.wall("pantry wall", (-10.0, 17.3), (-2.3, 17.3), .4, Y0, 7.0); K.wall("buttery wall", (-10.0, 19.6), (-2.3, 19.6), .4, Y0, 7.0)
K.wall("hall screen", (1.5, ZS + .4), (1.5, Z2), .25, Y0, 3.1, [way(-2.2, 1.3, 2.2, FLAT), way(2.2, 1.3, 2.2, FLAT)], "the oak SCREEN of the great hall, two ways through it", role="timber")
cross("hall east wall", 13.4, [way(-2.4, 1.0)])
K.shed("south range roof", (18.3, 22.4), (-19.2, 22.4), 22.4 - ZS + .65, 7.35, TOP, "the ranges' lead and tile roofs, lean-tos against the curtain under its walk")
# east: great chamber and lord's chamber on two floors, the chapel
EA, EM, EB = (XE, 14.6), (XE, -3.0), (XE, -12.9); ez = lambda z: 5.8 - z; cz_ = lambda z: -7.95 - z
K.wall("east range front", EA, EM, t, Y0, EAVE, [way(ez(9.6), 1.1), k2(ez(6.4)), k2(ez(2.8)), way(ez(-1.4), 1.0), *[k2(ez(z), 4.5, 1.2, 1.1) for z in (11.4, 7.6, 3.8, .0)]],
       "the EAST RANGE: the great chamber, the lord's and lady's rooms on two floors, and the chapel")
K.wall("chapel front", EM, EB, t, Y0, EAVE, [win(cz_(-7.6), 1.5, 1.5, 4.2, **two), way(cz_(-10.9), 1.1, 2.2)])
K.door(EM, EB, cz_(-10.9), Y0, 1.1, 2.6)
for z, w in ((9.6, 1.1), (-1.4, 1.0)): K.door(EA, EM, ez(z), Y0, w, 2.6)
K.wall("great chamber wall inner", (XE + .3, 6.0), (18.9, 6.0), .5, Y0, EAVE - .1, [way(-1.6, 1.0), op(-1.2, 1.0, 4.5, 6.2, FLAT, glass=False)])
K.wall("chapel south wall", (XE + .3, -3.0), (19.3, -3.0), .6, Y0, EAVE - .1, [win(.6, .7, 5.2, 5.7)], "the chapel's side wall, a window in it from the lord's closet over")
K.wall("chapel west wall", (XE + .3, -12.6), (19.4, -12.6), .6, Y0, EAVE - .1, [way(-1.4, 1.2)])
UP = Y0 + 4.5
top = K.flight("lord's stair", (14.55, 5.2), (14.55, -3.0), 1.1, Y0, UP, about="the stair to the lord's rooms", run=.26)
K.floor("upper chambers", (XE + .3, -2.7, 18.9, 22.5), UP, holes=[(XE, r4(top[1]), 15.2, 5.75)], role="boards", about="the upper chambers' boarded floor")
K.shed("east range roof", (18.25, -13.0), (18.25, 14.2), 18.25 - XE + .65, EAVE - .05, TOP)
# north: lodgings and stables either side of the gate passage
for s, x0, x1, xt, zf in (("west", -18.6, -1.1, -6.6, -13.4), ("east", 3.7, 18.7, 8.6, -12.8)):
    a, b = (x0, zf), (x1, zf); c = (x0 + x1) / 2
    K.wall(f"north range front {s}", a, b, t, Y0, EAVE, [way(-c + (-15 if s == "west" else 11.0), 1.3)] + [k2(-c + x) for x in ((-8.6, -4.0) if s == "west" else (6.4,))]
           + [k2(-c + x, 4.5, 1.1, 1.0) for x in ((-8.6, -4.0) if s == "west" else (6.4, 11.0))], "the NORTH RANGE either side of the gate passage: stables and lodgings" if s == "west" else None)
    K.door(a, b, -c + (-15 if s == "west" else 11.0), Y0, 1.3, 2.7)
    xp = x1 - .3 if s == "west" else x0 + .3
    K.wall(f"gate passage wall {s}", (xp, zf - .4), (xp, -16.2), .6, Y0, EAVE)
    d = -19.5; sl = (TOP - EAVE) / (zf - d + .6)
    lo, hi = (x0 - .2, xt) if s == "west" else (xt, x1)
    K.shed(f"north range roof {s}", (lo, d), (hi, d), zf - d + .65, EAVE - .05, TOP)
    lo, hi = (xt, x1 + .2) if s == "west" else (x0 - .2, xt)
    K.shed(f"north range roof {s} at the gate", (lo, -16.2), (hi, -16.2), zf + 16.2 + .65, EAVE - .05, r4(EAVE - .05 + sl * (zf + 16.85)))
# west: the retainers' kitchen and hall
WA, WB = (XW, -13.8), (XW, 14.6); wz = lambda z: z - .4
K.wall("west range front", WA, WB, t, Y0, EAVE, [way(wz(-10.6), 1.1), k2(wz(-8.0)), way(wz(-3.9), 1.1), k2(wz(-1.7)), way(wz(2.2), 1.2), k2(wz(5.4)), k2(wz(8.8)), k2(wz(12.0)),
       *[k2(wz(z), 4.4, 1.1, 1.0) for z in (-9.8, -3, 4, 10)]], "the WEST RANGE: the retainers' hall, and their own kitchen")
for z, w in ((-10.6, 1.1), (-3.9, 1.1), (2.2, 1.2)): K.door(WA, WB, wz(z), Y0, w, 2.6)
K.wall("west range cross wall 1", (-18.9, -6.3), (XW - .3, -6.3), .6, Y0, EAVE - .1, [way(1.2, 1.0)])
K.wall("west range cross wall 2", (-18.9, -.9), (XW - .3, -.9), .6, Y0, EAVE - .1, [way(1.2, 1.0)])
K.shed("west range roof", (-18.55, 14.2), (-18.55, -13.8), 18.55 + XW + .65, EAVE - .05, TOP)
# the floors, flagged
for nm, r in (("kitchen floor", (-19.2, ZS + .3, -10.6, 22.6)), ("pantry floor", (-10.0, ZS + .4, -2.3, 22.6)), ("hall floor", (-1.7, ZS + .4, 13.1, 22.4)), ("east range floor", (XE + .4, -2.7, 18.6, 22.4)),
              ("chapel floor", (XE + .4, -12.3, 22.0, -3.3)), ("north range floor", (-18.4, -19.4, -6.7, -13.8)), ("north-east range floor", (8.7, -19.2, 18.5, -13.2)), ("west range floor", (-18.4, -13.0, XW - .4, 13.8))):
    K.floor(nm, r, FL, .12, role="flags")

# ------------------------------------------------------------------------------------------------------ what is in them
mb = lambda nm, x0, z0, x1, z1, y0, y1, role="stone", about=None, **kw: K.mass(nm, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, about, role, **kw)
mb("hall dais", 10.6, ZS + .5, 13.0, 22.3, FL, FL + .25, "timber", "the dais at the hall's upper end", walked=True)
mb("hall hearth", 5.6, 17.4, 7.4, 19.2, FL, FL + .14, about="the open hearth in the hall's middle")
K.item("high table", "items/furniture/refectory-table", (11.5, 18.3, FL + .25, Q)); K.item("hall chairs", "items/furniture/gothic-chair", *[(12.5, z, FL + .25, Q) for z in (17.3, 19.3)])
K.item("hall tables", "items/furniture/refectory-table", *[(5.6, z, FL, 0) for z in (16.0, 20.9)])
K.item("hall benches", "items/furniture/bench", *[(5.6, z, FL, 0) for z in (15.15, 21.8)])
mb("chapel altar step", 20.7, -9.2, 21.8, -4.8, FL, FL + .17, walked=True); mb("altar", 21.0, -8.2, 21.7, -5.8, FL + .17, FL + 1.15, about="the chapel's altar under the east window")
x0, x1 = -18.9, -17.6
mb("kitchen hearth", x0 + .3, 15.6, x1 + .2, 19.4, FL, FL + .25); mb("kitchen hood", x0 - .1, 15.6, x1 + .2, 19.4, FL + 2.1, 8.0, about="the kitchen's great fireplace, its hood")
mb("kitchen hood piers", -18.9, 15.3, -17.6, 15.7, FL, FL + 2.1); mb("kitchen hood pier", -18.9, 19.3, -17.6, 19.7, FL, FL + 2.1)
K.item("kitchen table", "items/furniture/kitchen-table", (-13.6, 18.6, FL, 0)); K.item("cauldron", "items/tableware/cauldron", (-18.0, 17.5, FL + .25, 0))
K.item("casks", "items/furniture/barrel-on-side", *[(x, 21.6, FL, Q) for x in (-9.2, -7.9, -6.6)]); K.item("lord's bed", "items/furniture/four-poster", (17.2, 2.6, UP, Q))
K.item("lord's chest", "items/furniture/gothic-chest", (17.2, 19.0, UP, Q)); K.item("retainers' tables", "items/furniture/trestle-table", *[(-15, z, FL, Q) for z in (4.0, 8.5)])

# ----------------------------------------------------------------------------------------------- the barbican and the bridges
BX0, BX1, BZ0, BZ1 = -2.7, 3.5, -47.7, -41.5
for z, nm in ((BZ0 + .6, "barbican outer arch"), (BZ1 - .6, "barbican inner arch")):
    K.wall(nm, (BX0, z), (BX1, z), 1.2, Y0, 7.2, [op(0, 2.6, 0, 2.5, ptd(.4), glass=False)], "the BARBICAN on the causeway, its west wall still standing today" if "outer" in nm else None)
K.wall("barbican west wall", (BX0 + .55, BZ0 + 1.2), (BX0 + .55, BZ1 - 1.2), 1.1, Y0, 7.2, [loop(0, 1.1)]); K.wall("barbican east wall", (BX1 - .55, BZ0 + 1.2), (BX1 - .55, BZ1 - 1.2), 1.1, Y0, 7.2, [loop(0, 1.1)])
mb("barbican roof", BX0, BZ0, BX1, BZ1, 7.2, 7.6, "lead"); K.battlement("barbican parapet", [(BX0, BZ0), (BX1, BZ0), (BX1, BZ1), (BX0, BZ1)], 7.6)
K.bridge("west bridge", (-52.4, -55.0), (-4.2, -55.0), 3.2, Y0 + .06, BED, 9, "the WAY IN as it was: from the west bank on timber to the octagon, then a right turn to the barbican, its flank to the walls")
K.bridge("postern bridge", (-.15, 31.7), (-.15, 63.0), 2.4, Y0 + .06, BED, 7, "the long timber bridge from the postern to the south bank")
K.portcullis("gate portcullis", (-1.6, -23.1), (1.9, -23.1), Y0 + 3.0, h=2.1)

site = {"moat": pool(M(simplify([tuple(p) for p in RINGS[0]], .8, True)), [M(simplify(ISLE, .5, True))], depth=3.2)}
D.first(["island", "chapel footing"])
R = K.roles; lead = R["lead"]
K.write(NAME, "Bodiam Castle", era="1385 - 1483", region="England", site=site, railing={"type": "wood", "height": .95},
        about=("BODIAM CASTLE (Sussex; Sir Edward Dalyngrigge, 1385), the picture-book castle in its moat, whole as it was first lived in, on its surveyed plan: no keep, but four ranges round a court behind one high curtain "
               "that rises straight from the water, a round tower on each corner, a square one in the middle of each side, and the twin-towered gatehouse north with its machicolated head; the great hall with its three service doors, "
               "the kitchen, the lord's rooms and the chapel whose east end stands out in the moat; the barbican and the octagon on the causeway, the timber bridge from the west bank and the long one to the postern. Every wall walk and tower top "
               "is reached by the towers' newel stairs. Roofs, floors and furnishing are estimated. Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/bodiam.py, on curtain.py and castlekit.py)"),
        finish_about="Wadhurst sandstone, buff weathered grey, in large squared blocks; lead on the flats, tiles on the ranges, oak bridges and a gravelled court.",
        stone={"color": "#b9ad94", "accent": "#9c917a", "pat": "ashlar"},
        rules=[{"parts": R["roof"], "surface": "roof", "pattern": "roofs/beaver tail", "palette": ["#775a49", "#654a3c", "#8a6b57", "#4d3a31"]}, {"parts": R["roof"], "pattern": "timber/boards", "palette": "oak"},
               {"parts": lead, "surface": "floor", "color": "#7d858b", "accent": "#6a7177", "pat": "plaster"}, {"parts": R["timber"] + R["boards"], "pattern": "timber/boards", "palette": "oak"},
               {"parts": R["iron"], "pattern": "materials/metal", "palette": "iron"}, {"parts": R["flags"], "surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey"},
               {"parts": ["island"], "surface": "floor", "pattern": "stone/sand", "palette": "gravel"},
               {"parts": [n for n in D.build if n.endswith(("front", "cross wall 1", "cross wall 2", "wall inner", "pantry wall", "buttery wall", "screens wall", "chapel south wall", "chapel west wall", "hall east wall"))], "side": "in", "surface": "wall", "pat": "plaster", "color": "#e6dfcd", "accent": "#d6cdb8", "_about": "limewashed inside"},
               {"pattern": "stone/ashlar", "palette": ["#b9ad94", "#a0957d", "#c9bea6", "#857b67"], "moss": True}])
