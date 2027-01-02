#!/usr/bin/env python3
"""CASTEL SANT'ANGELO (Rome): the emperor Hadrian's tomb (finished AD 139), since the Middle Ages the popes' fortress: assets/architecture/castel-sant-angelo.json.

MEASURED (OpenStreetMap, osm/castel-sant-angelo.json): the square wall, its four bastions' outlines, the drum's middle and radius. WELL KNOWN: the base some 89 m
square; the drum 64 m across and the angel's head 48 m over the ground; the way in from the river; behind it the vestibule with the niche for Hadrian's
statue, and the RAMP that climbs to the right once round inside the drum, some 120 m long, rising 12 m, to come out over the vestibule; from there a
passage to the HALL OF THE URNS in the very middle, and on up to the courts on top; the popes' rooms over them, the terrace, the bronze angel.
ESTIMATED: every floor's exact height, the popes' block (its rooms made two a floor, its courts one), the windows. EASED: the stair that crosses the hall of the
urns begins behind it. NOT BUILT: the outer, five-pointed ramparts, the covered way to the Vatican; the bridge (bridges/ponte-sant-angelo) stands by itself.

+z the river and the bridge (south), x east, metres; the drum's middle is 0.
    python3 code/tools/archgen/sant_angelo.py
"""
import math
from castlekit import Keep, PI, Q, ngon, win
from kit import Doc, FLAT, ROUND, op, r4
from meshkit import Mesh, tube
from osmplan import Site
from curtain import simplify
from statuary import FACE_PZ, statue

NAME = "castel-sant-angelo"
S = Site(NAME, origin=(41.90306, 12.46633)); C0 = (2.0, 1.2)
ring = lambda i: [(x - C0[0], z - C0[1]) for x, z in next(f for f in S.find() if f.id == i).rings[0]]
D = Doc(); K = Keep(D)
Y0, WALL = .3, 9.0                                   # the court, the square wall's walk
OUT = simplify(ring(8035487), .5, True)
K.mass("court", OUT, 0, Y0, "the court round the drum", "ward", walked=True)

# ------------------------------------------------------------------------------------------------ the square wall and its bastions
for nm, i in (("St Matthew", 629814073), ("St Mark", 629813934), ("St John", 629813896)):
    K.mass(f"bastion {nm}", simplify(ring(i), .5, True), Y0, WALL, "the four BASTIONS on the corners, named for the evangelists" if nm == "St Matthew" else None, "brick", walked=True)
q = lambda *P: [(x - C0[0], z - C0[1]) for x, z in P]
se = [p for p in OUT if p[0] > 33 and p[1] > 31]; i0 = max(range(len(se)), key=lambda i: math.dist(se[i], se[i - 1])); se = se[i0:] + se[:i0]
K.mass("bastion St Luke", se + q((40, 33), (36, 38)), Y0, WALL, role="brick", walked=True)
K.mass("west wall", q((-44, -24.5), (-42, 11), (-40, 36), (-37, 36), (-39, 11), (-41, -24.5)), Y0, WALL, "the SQUARE WALL on the base of Hadrian's tomb", "brick", walked=True)
K.mass("east wall", q((47, 33.5), (44, -29.5), (41, -29.5), (44, 33.5)), Y0, WALL, role="brick", walked=True); K.mass("north wall", q((29.5, -43), (-1, -41), (-30.5, -40), (-30.5, -37), (-1, -38), (29.5, -40)), Y0, WALL, role="brick", walked=True)
a, b = q((-29, 46.5), (37, 44.6)); gate = 2.0 - (a[0] + b[0]) / 2 - 2.0
K.wall("south wall", a, b, 3.0, Y0, WALL, [op(r4(gate), 3.8, 0, 3.6, ROUND, glass=False)], "the front toward the bridge, its gate", "brick", walked=True)
K.door(a, b, r4(gate), Y0, 3.8, 5.5, "castle", 2)
K.battlement("wall parapet", OUT, WALL, t=.6, breast=1.05, h=.85, step=2.6, wide=1.5)
xs = -39.7; n = 46; zt = 18 - n * .28
K.flight("wall stair", (xs, 18), (xs, 0), 1.6, Y0, WALL, role="brick", about="the stair up to the wall's walk")
K.mass("wall stair head", [(xs - 2.1, zt - 1.8), (xs + .8, zt - 1.8), (xs + .8, zt), (xs - 2.1, zt)], WALL - .3, WALL, role="brick", walked=True)

# ------------------------------------------------------------------------------------------------ THE DRUM
R, RO, RI = 34.5, 20.9, 17.9                         # the drum; the ramp's outer and inner walls
VH, UP, TOP, CR = 4.6, 12.3, 20.3, 35.2              # the ways' height; the upper level; the courts on top; the crown's reach
SL, EW = 1.5, 1.7                                    # half the upper passage's width, half the entrance's
circ = lambda r, n=96, a0=0.0, a1=2 * PI: [(r * math.sin(a0 + (a1 - a0) * k / n), r * math.cos(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
e = lambda r, w: math.asin(w / r)
K.mass("drum foot", circ(R, 96, e(R, EW), 2 * PI - e(R, EW)) + circ(RO, 96, e(RO, EW), 2 * PI - e(RO, EW))[::-1], Y0, Y0 + 5, "THE DRUM of Hadrian's tomb, once faced with marble, with earth and cypresses on top; the way in, straight from the bridge", "tufa")
ringed = lambda nm, y0, y1, role, about=None: K.add(nm, tube([(y0, R), (y1, R)], ri=RO, n=96).part(), about, role)
ringed("drum middle", Y0 + 5, 13.4, "tufa"); ringed("drum upper", 13.4, TOP - .4, "brick", "its upper part, built up in brick by the popes")
K.mass("core foot", circ(RI, 96, e(RI, EW), 2 * PI - e(RI, EW)) + [(-EW, 14.6), (EW, 14.6)], Y0, Y0 + VH, "the core; in it, facing the door, the niche where the emperor's statue stood", "inner")
K.mass("core middle", circ(RI)[:-1], Y0 + VH, UP, role="inner", walked=True)
ZS, HU = -16.1, 4.25                                 # the stair's head, half the hall of the urns
K.mass("core upper", circ(RI, 96, e(RI, SL), 2 * PI - e(RI, SL)) + [(-SL, HU), (-HU, HU), (-HU, -HU), (-SL, -HU), (-SL, ZS), (SL, ZS), (SL, -HU), (HU, -HU), (HU, HU), (SL, HU)], UP, TOP - .4, role="inner")
K.mass("hall floor", [(-SL, 20.8), (-SL, HU), (-HU, HU), (-HU, -HU), (HU, -HU), (HU, HU), (SL, HU), (SL, 20.8)], UP, UP + .04, "THE HALL OF THE URNS, in the very middle of the drum, and the passage to it", "marble", walked=True)
K.mass("upper passage head", [(-SL, HU - .3), (SL, HU - .3), (SL, math.sqrt(RI * RI - SL * SL)), (-SL, math.sqrt(RI * RI - SL * SL))], UP + 4, TOP - .4, role="inner")
# the ramp, in the ring between core and drum: solid under it and over it
M, AV = Mesh(), math.radians(12); walk = Mesh()
ramp = lambda a: Y0 + (UP - Y0) * (a - AV) / (2 * PI - 2 * AV)
def cell(a, b, lo, hi, to=M):
    """a piece of the ring from angle a to b, its foot and head (at a, at b)"""
    p = lambda r, t, y: (r * math.sin(t), y, r * math.cos(t)); to.rings([[p(RI, t, lo[i]), p(RO, t, lo[i]), p(RO, t, hi[i]), p(RI, t, hi[i])] for i, t in enumerate((a, b))])
N = 84
for k in range(N):
    a, b = (AV + (2 * PI - 2 * AV) * (k + d) / N for d in (0, 1)); ra, rb = ramp(a), ramp(b)
    if k: cell(a, b, (Y0 - .1, Y0 - .1), (ra, rb), walk)
    else: cell(a, b, (Y0 - .1, Y0 - .1), (ra + .01, rb), walk)
    cell(a, b, (ra + VH, rb + VH), (TOP - .4,) * 2)
for k in range(6):
    a, b = (-AV + 2 * AV * (k + d) / 6 for d in (0, 1)); cell(a, b, (Y0 + VH,) * 2, (UP,) * 2, walk); cell(a, b, (UP + VH,) * 2, (TOP - .4,) * 2)
K.add("ramp", walk.part(walked=True), "THE RAMP: once round the drum in the thickness of its masonry, 12 m up, wide enough for the emperor's funeral -- and later for the popes on horseback", "ramp")
K.add("ramp vault", M.part(), None, "inner")
nu = math.ceil((TOP - UP) / .19); K.flight("court stair", (0, -HU - .05), (0, ZS), 2 * SL - .04, UP, TOP, run=.28, about="the stair on up through the core to the courts", role="inner")
BZ0, BZ1, BX = -11.5, 12.5, 13.0                     # the popes' block
K.add("platform", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ngon((0, 0), CR, 96)], "well": {"rect": [2 * SL, r4(BZ0 - ZS)], "at": [0, r4((ZS + BZ0) / 2)]}}, "height": .4, "walked": True, "at": [[0, r4(TOP - .4), 0, 0]]}, "the courts on top of the drum", "flags")
nc = 108; K.add("crown corbels", {"type": "box", "width": .5, "length": 1.5, "height": 1.1, "at": [[r4((R + .0) * math.sin(2 * PI * k / nc)), r4(TOP - 1.5), r4(R * math.cos(2 * PI * k / nc)), r4(2 * PI * k / nc)] for k in range(nc)]}, "the crown of travertine corbels", "dressed")
K.battlement("crown parapet", ngon((0, 0), CR, 48), TOP, t=.6, breast=1.1, h=.9, step=2.3, wide=1.4)

# ------------------------------------------------------------------------------------------------ THE POPES' ROOMS
F2, F3 = 27.4, 36.0; t = 1.5; ix, za, zb = BX - t, BZ0 + t, BZ1 - t; cx = 8.6
side = {"south": ((-BX, BZ1 - t / 2), (BX, BZ1 - t / 2)), "north": ((BX, BZ0 + t / 2), (-BX, BZ0 + t / 2)), "east": ((BX - t / 2, zb), (BX - t / 2, za)), "west": ((-BX + t / 2, za), (-BX + t / 2, zb))}
for nm, (p, r) in side.items():
    us = (-9.9, -5.2, 0, 5.2, 9.9) if nm in ("south", "north") else (-6.5, 0, 6.5)
    for k, (y0, y1, sill) in enumerate(((TOP, F2, 1.5), (F2, F3, 1.3))):
        ops = [win(u, 1.5, sill, sill + 2.2, FLAT) for u in us if k or u or nm not in ("south", "north")] + ([op(0, 2.0, 0, 2.6, ROUND, glass=False)] if not k and nm in ("south", "north") else [])
        K.wall(f"popes' rooms {nm} {k + 1}", p, r, t, y0, y1, ops, "THE POPES' ROOMS over the tomb, a refuge with a library, a treasury and painted halls" if nm == "south" and not k else None, "brick")
    if nm in ("south", "north"): K.door(p, r, 0, TOP, 2.0, 3.6, "castle", 2)
for s, nm in ((-1, "west"), (1, "east")):
    for k, (y0, y1) in enumerate(((TOP, F2 - .4), (F2, F3 - .4))):
        K.wall(f"cross wall {nm} {k + 1}", (s * cx, za), (s * cx, zb), .7, y0, y1, [op(u, 1.5, 0, 2.3, ROUND, glass=False) for u in (-8.3, 9.2)], role="plaster")
fx = cx + .35 + 1.12
H1, H2 = (-ix + .02, zb - 1.3 - 38 * .28, -cx - .36, zb - 1.3), (cx + .36, zb - 1.3 - 46 * .28, ix - .02, zb - 1.3)
K.floor("upper floor", (-ix, za, ix, zb), F2, .4, [H1], "boards"); K.floor("terrace", (-ix, za, ix, zb), F3, .4, [H2], "flags", "THE TERRACE, the whole of Rome round it")
w = ix - cx - .4
K.flight("popes' stair lower", ((-ix - cx - .35) / 2, zb - 1.3), ((-ix - cx - .35) / 2, za), w, TOP, F2, role="dressed", soffit=.25); K.flight("popes' stair upper", ((ix + cx + .35) / 2, zb - 1.3), ((ix + cx + .35) / 2, za), w, F2, F3, role="dressed", soffit=.25)
K.battlement("terrace parapet", [(-BX, BZ0), (BX, BZ0), (BX, BZ1), (-BX, BZ1)], F3, t=.5, breast=1.05, h=.85, step=2.2, wide=1.25)
sq = lambda h, z=1.5: [(-h, z - h), (h, z - h), (h, z + h), (-h, z + h)]
K.mass("angel's tower", sq(4.0), F3, F3 + 3.9, "the block that carries the angel, the bell for executions once beside it", "brick"); K.mass("angel's tower cornice", sq(4.3), F3 + 3.9, F3 + 4.3, role="dressed"); K.mass("angel's base", sq(2.2), F3 + 4.3, F3 + 7.2, role="dressed")
K.D.add("angel", statue((0, F3 + 7.2, 1.5), kind="man", style="roman", stone="bronze", scale=2.45, seed=1753, pose="orator", wings="raised", face=FACE_PZ, hold={"R": "items/weapons/arming-sword"}), "THE ARCHANGEL MICHAEL sheathing his sword, as Pope Gregory saw him at the end of the plague of 590; in bronze since 1753")
# the loggia of Julius II over the gate
LZ, LY = 32.6, 4.4
K.wall("loggia front", (-5.2, LZ), (5.2, LZ), .6, TOP, TOP + LY, [op(u, 2.2, 0, 2.5, ROUND, glass=False) for u in (-3.2, 0, 3.2)], "the LOGGIA of Julius II, looking down the bridge", "dressed")
for s in (-1, 1): K.wall(f"loggia side {s}", (s * 4.9, LZ - 4), (s * 4.9, LZ - .3), .6, TOP, TOP + LY, [op(0, 1.5, 0, 2.5, ROUND, glass=False)], role="dressed")
K.wall("loggia back", (-4.6, LZ - 3.7), (4.6, LZ - 3.7), .6, TOP, TOP + LY, [op(0, 1.8, 0, 2.5, ROUND, glass=False)], role="brick")
K.mass("loggia roof", [(-5.5, LZ - 4.2), (5.5, LZ - 4.2), (5.5, LZ + .5), (-5.5, LZ + .5)], TOP + LY, TOP + LY + .4, role="dressed")

# ------------------------------------------------------------------------------------------------ what is in it
K.D.add("hadrian", statue((0, Y0 + .9, 15.7), kind="man", style="roman", stone="marble", scale=1.5, seed=138, pose="orator", face=FACE_PZ), "Hadrian in his niche"); K.mass("hadrian's base", [(-.8, 14.9), (.8, 14.9), (.8, 16.5), (-.8, 16.5)], Y0, Y0 + .9, role="dressed")
K.add("urn bases", {"type": "box", "width": .9, "length": .9, "height": 1.0, "at": [[r4(s * 3.3), UP, r4(u), 0] for s in (-1, 1) for u in (-2.2, 0, 2.2)]}, None, "dressed")
K.add("urns", Mesh().lathe([(0, 0), (.22, 0), (.12, .14), (.34, .5), (.36, .75), (.2, .95), (.24, 1.0), (0, 1.2)], 16).part(at=[[r4(s * 3.3), UP + 1.0, r4(u), 0] for s in (-1, 1) for u in (-2.2, 0, 2.2)]), "THE URNS of the emperors from Hadrian to Caracalla, in the hall at the heart of the tomb", "gold")
K.item("pope's chair", "items/furniture/gothic-chair", (0, -8.6, F2, 0)); K.item("audience chairs", "items/furniture/gothic-chair", *[(s * 6.8, z, F2, -s * Q) for s in (-1, 1) for z in (-3.5, 0, 3.5)])
K.item("dining table", "items/furniture/refectory-table", (0, .5, TOP, 0)); K.item("dining benches", "items/furniture/bench", (0, -.4, TOP, 0), (0, 1.4, TOP, 0)); K.item("chests", "items/furniture/gothic-chest", (-7.6, 4.0, TOP, Q), (7.6, -3.0, TOP, -Q))

R_ = K.roles; BR = ["#ab8a6b", "#977558", "#bb9c7d", "#7c634b"]; TU = ["#a3957c", "#8b7d66", "#b8ab91", "#6c604d"]; TR = ["#ddd0b4", "#cbbd9f", "#e8dec6", "#a3957a"]
K.write(NAME, "Castel Sant'Angelo", era="139 - 1753", region="Italy", railing={"type": "iron", "height": .95},
        about=("CASTEL SANT'ANGELO (Rome): the tomb the emperor Hadrian built for himself and his heirs by the Tiber, finished in 139, which the popes made into their fortress, their treasury, their prison and their refuge. One comes in from the bridge, and climbs the ancient ramp to the right, once round inside the drum, "
               "to the hall in the middle where the emperors' urns stood; from there a stair leads up through the core to the courts on top of the drum, the popes' rooms and the terrace under the bronze angel, 48 metres up. The square wall with its four bastions stands on the tomb's own base. "
               "Shown as the popes left it; the popes' rooms are simplified and the heights estimated. Left out: the outer ramparts and the covered way to the Vatican. Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/sant_angelo.py, on castlekit.py)"),
        finish_about="Dark tufa and concrete below where the marble was robbed, the popes' brick over it, travertine for corbels and windows.", stone={"color": "#ab8a6b", "accent": "#977558", "pat": "ashlar"},
        rules=[{"parts": R_["ward"] + R_["flags"], "surface": "floor", "pattern": "floors/sampietrini", "palette": ["#6d6a66", "#5f5c58", "#7b7874", "#45423f"]}, {"parts": R_["tufa"], "pattern": "stone/rubble", "palette": TU}, {"parts": R_["marble"], "pattern": "stone/marble", "palette": ["#d9cfbd", "#c7bba6", "#e6dece", "#a79b87"], "moss": False}, {"parts": R_["ramp"], "surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey"},
               {"parts": R_["inner"] + R_["ramp"], "pattern": "stone/brick", "palette": BR, "moss": False}, {"parts": R_["dressed"], "pattern": "stone/travertine", "palette": TR}, {"parts": R_["gold"], "pattern": "materials/metal", "palette": "brass"},
               {"parts": R_["boards"], "pattern": "timber/boards", "palette": "oak"}, {"parts": R_["plaster"] + [n for n in D.build if n.startswith("popes' rooms")], "side": "in", "surface": "wall", "pat": "plaster", "color": "#e6d9bd", "accent": "#d4c5a5"}, {"parts": R_["plaster"], "pat": "plaster", "color": "#e6d9bd", "accent": "#d4c5a5"},
               {"pattern": "stone/brick", "palette": BR}])
