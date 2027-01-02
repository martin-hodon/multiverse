#!/usr/bin/env python3
"""A MEDIEVAL ABBEY, whole: church, cloister and the monks' buildings on the plan the Cistercians built all over Europe: assets/architecture/medieval-abbey.json.

GENERIC, no one house, but the order's own measures (Fontenay: cloister 36 by 38 m, church 66 m long, its vault 16.7 m high). WELL KNOWN: the plan. The church on
the north, square-ended, chapels on the transept's east side; from its south arm the EAST RANGE (sacristy, chapter house, parlour, day stair, day room) under
one DORMITORY, whose night stair comes down into the church; on the SOUTH the warming house, the refectory standing out at a right angle, the kitchen, the lavabo by its
door; on the WEST the lay brothers' range, a cellar under their own dormitory. ESTIMATED: every room's size, the heights, the furniture.
NOT BUILT: the infirmary, the guest house, the precinct's wall and gate, the mill.

The church on the `basilica` definition as maria_laach.py builds it; the ranges with castlekit.py. +z west (the front), +x south (the cloister).
    python3 code/tools/archgen/abbey.py
"""
import math
from castlekit import Keep, Q, seg
from church import FINISH, furnish
from close import cloister
from kit import Doc, FLAT, ROUND, comp, op, r4, tiles

D = Doc(); K = Keep(D); A = D.add
NW, PT, AW, AT, BAYS, BAY = 9.0, 1.4, 4.4, 1.2, 8, 5.0                       # the nave, its piers, the aisles, their walls
NL, HB = BAYS * BAY, NW / 2 + PT; BX, S = HB + AW + AT, 2 * HB               # its length; half the nave outside; half the body; the crossing square
SPRING, CROWN, EAVE, ARC_H, VAULT, TOP = 5.4, 7.0, 11.0, 13.0, 13.2, 18.3
EZ, TL, CHL = -NL / 2 - HB, 13.0, 13.8                                       # the crossing's middle, an arm's length, the presbytery's
AX = HB + TL                                                                 # the arms' ends
arch = lambda w, spr, at_=0, sill=0, **kw: op(at_, w, sill, spr, ROUND, **kw)
orders = lambda n: {"style": "romanesque", "orders": n}


def run(name, a, b, t, y0, y1, ops=(), about=None, role="stone", **kw):
    """a wall along x or z, its openings placed by where they stand on the plan: (place, width, sill, springing[, head, glass])"""
    i = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1; m, s = (a[i] + b[i]) / 2, 1 if b[i] > a[i] else -1
    K.wall(name, a, b, t, y0, y1, [op((p[0] - m) * s, *p[1:4], p[4] if len(p) > 4 else ROUND, glass=p[5] if len(p) > 5 else True) for p in ops], about, role, **kw)
    for p in ops:
        if len(p) > 5 and p[5] is False and len(p) > 6: K.door(a, b, (p[0] - m) * s, y0 + p[2], p[1], p[3] + p[1] / 2, "tower", 2 if p[1] > 1.7 else 1, spring=r4(p[3]), head=ROUND)


way = lambda c, w=1.4, h=2.1, hang=True: (c, w, 0, h, ROUND, False, *((1,) if hang else ()))

# ------------------------------------------------------------------------------------------------ the church
A("nave", comp("basilica", {"bays": BAYS, "bayLen": BAY, "naveW": NW, "aisleW": AW, "pierT": PT, "aisleT": AT, "openW": 3.2, "spring": SPRING, "crown": CROWN, "arcadeH": ARC_H, "clearH": VAULT, "naveTop": TOP,
                            "aisleSpring": CROWN, "aisleTop": EAVE - 1.2, "arch": "semicircular", "winW": 1.2, "winSill": 5.9, "clearWinW": 1.1, "clearSill": .6, "clearSpring": 1.9},
               [[0, 0, 0, 0]], build=["arcade", "clerestory", "aisle wall", "aisle vault"]), "THE CHURCH: the nave, eight plain round arches a side, whitewashed and without a picture, as the order wished it")
sq = lambda w, l, places: {"type": "groin", "width": w, "length": l, "springing": VAULT, "top": TOP, "across": ROUND, "along": {"profile": "pointed", "spread": r4((20.25 - l * l / 4) / (l * l / 2))} if l < NW - .1 else ROUND, "at": places}
A("nave vault", sq(NW, BAY, [[0, 0, r4(-NL / 2 + BAY * (k + .5)), 0] for k in range(BAYS)]))
big = arch(NW - .6, VAULT)
A("crossing", {"type": "enclosure", "plan": {"rect": [S, S]}, "thickness": PT, "height": TOP, "openings": [big], "interior": True, "at": [[0, 0, EZ, 0]]}, "the crossing")
A("crossing vault", sq(NW, NW, [[0, 0, EZ, 0]]))
chapels = [-2.9, 2.5]                                                       # along an arm from its middle, outward from the church
for s, nm in ((1, "south"), (-1, "north")):
    f1, f3 = ("1", "3") if s > 0 else ("3", "1"); m = HB + TL / 2; hi = arch(1.1, 15.2, 0, 13.8)
    end = ([arch(1.2, 7.3, -s * 3.7, 5.2, glass=False), arch(1.2, 2.1, s * 2.6, glass=False)] if s > 0 else [arch(1.8, 2.8, 0, glass=False, surround=orders(2)), arch(1.1, 9.6, -2.6, 6.2), arch(1.1, 9.6, 2.6, 6.2)])
    A(f"{nm} transept", {"type": "enclosure", "plan": {"rect": [TL, S]}, "thickness": PT, "height": TOP, "openings": [], "interior": True, "at": [[s * m, 0, r4(EZ), 0]],
                         "faces": {f3: [big], "0": [{"openings": [arch(3.0, SPRING, s * (HB + AW / 2 - m)), {**hi, "at": s * 1.5}]}], "2": [{"h": 9.0, "openings": [arch(3.4, 3.6, -s * c, glass=False) for c in chapels]}, {"openings": [arch(1.1, 6.0, -s * c, 4.4) for c in chapels]}],
                                   f1: [{"h": 11.0, "openings": end}, {"openings": [{"at": 0, "width": 2.6, "sill": 4.2, "springing": 4.2, "head": ROUND, "foot": ROUND}]}]}}, None if s < 0 else "the transept: in its south arm the night stair, in its north the door to the monks' graves")
    A(f"{nm} transept vault", sq(NW, (TL - 1.4) / 2, [[r4(s * (HB + (TL - 1.4) * f)), 0, r4(EZ), Q] for f in (.25, .75)]))
    A(f"{nm} transept roof", {"type": "roof", "form": "gable", "width": S + .6, "length": TL, "pitch": 45, "at": [[s * m, TOP, r4(EZ), s * Q]]})
    z1 = EZ - HB; z0 = z1 - 5.0; xs = [s * (m + c) for c in (-5.6, -.2, 5.4)]
    for k, x in enumerate(xs): run(f"{nm} chapel wall {k + 1}", (x, z1), (x, z0), .9, 0, 5.9, about="THE CHAPELS on the transept's east side, two to an arm, where the monks who were priests said their masses" if s > 0 and not k else None)
    run(f"{nm} chapel end", (xs[0] - s * .45, z0 - .45), (xs[2] + s * .45, z0 - .45), .9, 0, 5.9, [(s * (m + c), 1.0, 2.2, 4.0) for c in chapels])
    K.shed(f"{nm} chapel roof", (xs[2 if s > 0 else 0] + .7, z1), (xs[0 if s > 0 else 2] - .7, z1), 6.3, 5.9, 8.9, shell=.3, role="roof")
    K.item(f"{nm} chapel altars", "items/furniture/altar-table", *[(s * (m + c), z0 + .55, 0, 0) for c in chapels])
CZ = EZ - HB - CHL / 2; L2 = (CHL - PT) / 2
row = lambda y0, y1: [arch(1.2, y1, c, y0) for c in (-2.6, 0, 2.6)]; side = [{"h": 11.0, "openings": [arch(1.2, 8.0, c, 4.6) for c in (-3.1, 3.1)]}, {"openings": [arch(1.1, 4.3, c, 2.8) for c in (-3.1, 3.1)]}]
A("presbytery", {"type": "enclosure", "plan": {"rect": [S, CHL]}, "thickness": PT, "height": TOP, "openings": [], "interior": True, "at": [[0, 0, r4(CZ), 0]],
                 "faces": {"0": [big], "1": side, "3": side, "2": [{"h": 10.5, "openings": row(4.0, 7.8)}, {"openings": [{"at": 0, "width": 3.4, "sill": 3.3, "springing": 3.3, "head": ROUND, "foot": ROUND}]}]}}, "the presbytery, square-ended, its light from three windows and a round one")
A("presbytery vault", sq(NW, L2, [[0, 0, r4(EZ - HB - L2 * f), 0] for f in (.5, 1.5)]))
A("presbytery step", {"type": "box", "width": NW, "length": 7.2, "height": .17, "walked": True, "at": [[0, 0, r4(CZ - CHL / 2 + PT + 3.6), 0]]}, None)
A("church roofs", {"type": "roof", "form": "gable", "width": S + .6, "length": NL + PT, "pitch": 45, "at": [[0, TOP, PT / 2, 0]]})
A("presbytery roof", {"type": "roof", "form": "gable", "width": S + .6, "length": CHL, "pitch": 45, "at": [[0, TOP, r4(CZ), 0]]})
A("aisle roofs", {"type": "roof", "form": "shed", "width": AW + AT, "length": NL + PT, "pitch": 18, "at": [[-(BX + HB) / 2, EAVE, PT / 2, 0], [(BX + HB) / 2, EAVE, PT / 2, r4(math.pi)]]})
RIDGE = TOP + (S + .6) / 2
A("crossing tower floor", {"type": "box", "width": S, "length": S, "height": .4, "flatRoof": True, "at": [[0, TOP, r4(EZ), 0]]})
A("crossing tower", {"type": "enclosure", "plan": {"rect": [S, S]}, "thickness": 1.2, "height": r4(RIDGE - TOP + 4.6), "glass": False, "interior": True, "tiers": [{"h": r4(RIDGE - TOP + .5), "openings": []}, {"openings": [arch(1.2, 2.4, c, .5, surround=orders(1)) for c in (-2.9, -.95, .95, 2.9)]}],
                     "at": [[0, TOP + .4, r4(EZ), 0]]}, "the crossing tower, kept low: the order's rule forbade a high one")
A("crossing tower roof", {"type": "roof", "form": "pyramid", "width": S + .9, "length": S + .9, "pitch": 40, "at": [[0, r4(RIDGE + 5.0), r4(EZ), 0]]})
F = NL / 2 + PT / 2                                                         # the west front
run("west front", (-BX, F), (BX, F), PT, 0, EAVE, [(0, 2.6, 0, 3.2, ROUND, False), *[(c, 1.1, 5.9, 8.3) for c in (-8.1, 8.1)], *[(c, 1.2, 6.2, 9.4) for c in (-2.9, 0, 2.9)], (8.1, 1.3, 0, 2.2, ROUND, False, 1)], "the west front, without towers or statues")
K.door((-BX, F), (BX, F), 0, 0, 2.6, 4.5, "tower", 2, spring=3.2, head=ROUND)
A("west front upper", {"type": "wall", "width": S, "height": TOP - EAVE, "thickness": PT, "at": [[0, EAVE, r4(F + PT / 2), 0]], "tiers": [{"openings": [{"at": 0, "width": 3.4, "sill": 3.1, "springing": 3.1, "head": ROUND, "foot": ROUND}]}]})
bz = [-NL / 2 + BAY * k for k in range(1, BAYS)]
A("aisle buttresses", {"type": "box", "width": 1.0, "length": 1.1, "height": 9.4, "at": [[-BX - .5, 0, z, 0] for z in bz]}, "flat buttresses against the aisle")
A("presbytery buttresses", {"type": "box", "width": 1.1, "length": 1.1, "height": 15.5, "at": [[s * (HB + .55), 0, r4(z), 0] for s in (-1, 1) for z in (CZ - .5, CZ - CHL / 2 + .55)] + [[s * 1.35 * 3.3, 0, r4(CZ - CHL / 2 - .55), 0] for s in (-1, 1)]})
A("front buttresses", {"type": "box", "width": 1.2, "length": 1.0, "height": 14.0, "at": [[s * (HB - .7), 0, r4(F + PT / 2 + .5), 0] for s in (-1, 1)]})
furnish(A, comp, naveW=NW, zAltar=r4(CZ - CHL / 2 + 3.2), stalls=(-18.5, -6.5, 4.1), lights=([-12.5, 2.5], 7.2, TOP - .6), cross=(-5.3, 6.4, NW))
rise, n = 5.2 / 28, 28
K.flight("night stair", (AX - PT - n * .27, EZ + 3.7), (AX, EZ + 3.7), 1.5, 0, 5.2, run=.27, rise=.19, about="THE NIGHT STAIR, from the dormitory straight down into the church, for the first office at two in the morning")

# ------------------------------------------------------------------------------------------------ the cloister
CX0, CX1, CZ0, CZ1 = BX, 49.5, -20.0, 20.0; cx = (CX0 + CX1) / 2
parts = {}
cloister(parts.__setitem__, cx, 0, CX1 - CX0, 40.0, walk=4.0, wall=.0, h=3.9, bay=3.5, head=ROUND, about="")
for n_, p in parts.items():
    if n_ in ("cloister wall", "cloister ceiling", "cloister well"): continue
    if n_ == "cloister roof": p = {**p, "width": 38.0, "length": 40.0, "at": [[cx, 5.55, 0, 0]], "pitch": 21, "top": [29.4, 31.4]}
    if n_ == "cloister garth": p = {**p, "height": .06}
    A(n_, p, {"cloister arcade": "THE CLOISTER: four covered walks round a garden, the whole house's way from one thing to the next; in its north walk, in the sun, they read and wrote"}.get(n_))
A("cloister paving", {"type": "enclosure", "plan": {"rect": [38.0, 40.0]}, "thickness": 4.0, "height": .04, "openings": [], "walked": True, "at": [[cx, 0, 0, 0]]})
K.item("reading desks", "items/furniture/lectern", *[(CX0 + 1.0, z, .04, Q) for z in (-9, -4, 4, 9)])
K.item("cloister benches", "items/furniture/bench", *[(CX0 + 1.9, z, .04, Q) for z in (-9, -4, 4, 9)])

# ------------------------------------------------------------------------------------------------ the east range, the dormitory over it
FL, E0, E1, EA = 5.2, EZ + HB, EZ - HB, 8.8                                  # the upper floor; the range's two faces; its eaves
X1 = 62.0; zi0, zi1 = E1 + 1.2, E0 - 1.2
cross = [22.3, 34.6, 39.1, 42.3]
run("east range cloister wall", (AX, E0 - .6), (X1, E0 - .6), 1.2, 0, FL, [way(20.5, 1.1), (25.2, 1.9, .7, 2.3, ROUND, False), (28.45, 2.0, 0, 2.3, ROUND, False), (31.7, 1.9, .7, 2.3, ROUND, False), way(36.85, 1.8), way(40.7, 1.5, hang=False), way(46.0), (57.5, .7, 1.5, 2.8)], "THE EAST RANGE: sacristy, chapter house, parlour, day stair and day room, the dormitory over them all")
K.add("chapter openings", {"type": "column", "radius": .13, "height": 1.75, "sides": 10, "at": [[x, .7, r4(E0 - .6 + d), 0] for x in (25.2, 31.7) for d in (-.3, .3)]}, None)
run("east range outer wall", (X1, E1 + .6), (AX, E1 + .6), 1.2, 0, FL, [(20.6, .6, 1.6, 2.9), *[(c, 1.1, 1.2, 2.8) for c in (24.6, 28.45, 32.3)], way(36.85, 1.8), *[(c, .8, 1.3, 2.7) for c in (44.3, 48.0, 51.6, 55.2, 58.8)]])
run("day room end", (X1 - .6, E1 + 1.2), (X1 - .6, E0 - 1.2), 1.2, 0, FL, [(EZ - 2.4, .9, 1.3, 2.7), (EZ + 2.4, .9, 1.3, 2.7)])
for k, x in enumerate(cross): run(f"east range cross wall {k + 1}", (x, zi0), (x, zi1), .7, 0, FL - .3)
up = [c + .6 for c in range(21, 61, 3)]
run("dormitory west wall", (AX, E0 - .6), (X1, E0 - .6), 1.2, FL, EA, [(c, .6, 1.5, 2.5) for c in up], "THE DORMITORY: one long room, bed beside bed, no fire; they slept in their habits")
run("dormitory east wall", (X1, E1 + .6), (AX, E1 + .6), 1.2, FL, EA, [(c, .6, 1.5, 2.5) for c in up])
run("dormitory end", (X1 - .6, E1 + 1.2), (X1 - .6, E0 - 1.2), 1.2, FL, EA, [(EZ + c, .9, 1.1, 2.4) for c in (-2.4, 2.4)])
stair = (39.9, zi1 - .25 - 28 * .28, 41.5, zi1 - .25)
K.floor("dormitory floor", (AX, zi0, X1 - 1.2, zi1), FL, .3, [stair])
K.flight("day stair", (40.7, zi1 - .25), (40.7, zi0), 1.56, 0, FL, run=.28, rise=.19, about="the day stair, up from the cloister")
K.gable("dormitory roof", (AX + .01, EZ), (X1, EZ), S, EA, 45, shell=.3)
tie = lambda nm, xs, z0, z1, y: K.add(nm, {"type": "box", "width": .3, "length": r4(abs(z1 - z0) + .5), "height": .32, "at": [[r4(x), r4(y), r4((z0 + z1) / 2), 0] for x in xs]}, None, "timber")
tie("dormitory ties", [22.1 + 3 * k for k in range(14)], zi0, zi1, EA - .32)
def pallets(name, at_):
    """straw beds on low frames, a blanket and a bolster each"""
    for nm, w, l, h, y, d, role in (("frames", .9, 2.0, .3, 0, 0, "timber"), ("", .82, 1.92, .12, .3, 0, "cloth"), ("bolsters", .7, .3, .09, .42, -.78, "cloth")):
        K.add(f"{name} {nm}".strip(), {"type": "box", "width": w, "length": l, "height": h, "at": [[r4(x), r4(Y + y), r4(z + d * math.cos(a)), r4(a)] for x, z, Y, a in at_]}, None, role)


beds = [(21.1 + 1.5 * k, z, a) for k in range(26) for z, a in ((zi0 + 1.2, 0), (zi1 - 1.2, 2 * Q)) if not (z > EZ and (21.1 + 1.5 * k < 21 or 38.9 < 21.1 + 1.5 * k < 42.5))]
pallets("monks' beds", [(x, z, FL, a) for x, z, a in beds])


def vaults(name, x0, x1, nx, z0, z1, nz, spring, about=None, r=.24, fl=0):
    """a room's groin vaults on columns: nx by nz bays, round over the wider way, pointed to the same height the other"""
    w, l = (x1 - x0) / nx, (z1 - z0) / nz; a, b = (w, l) if w >= l else (l, w); e = {"profile": "pointed", "spread": r4(((a / b) ** 2 - 1) / 2)}
    K.add(f"{name} vault", {"type": "groin", "width": r4(w), "length": r4(l), "springing": spring, "top": FL - .3, "across": ROUND if w >= l else e, "along": e if w >= l else ROUND, "at": [[r4(x0 + w * (i + .5)), 0, r4(z0 + l * (j + .5)), 0] for i in range(nx) for j in range(nz)]}, about)
    K.add(f"{name} ribs", {"type": "ribs", "on": f"{name} vault", "width": .3, "depth": .16})
    at_ = [(x0 + w * i, z0 + l * j) for i in range(1, nx) for j in range(1, nz)]
    K.add(f"{name} columns", {"type": "column", "radius": r, "height": r4(spring - .35), "sides": 12, "at": [[r4(x), 0, r4(z), 0] for x, z in at_]})
    K.add(f"{name} capitals", {"type": "box", "width": .62, "length": .62, "height": .36, "at": [[r4(x), r4(spring - .35), r4(z), 0] for x, z in at_]})
    K.add(f"{name} bases", {"type": "box", "width": .66, "length": .66, "height": .22, "at": [[r4(x), 0, r4(z), 0] for x, z in at_]})


vaults("chapter house", 22.65, 34.25, 3, zi0, zi1, 3, 2.45, "THE CHAPTER HOUSE, where every morning a chapter of the Rule was read, work given out and faults confessed")
for k, (w, l, x, z) in enumerate(((10.4, .5, 28.45, zi0 + .25), (.5, 8.2, 22.9, EZ), (.5, 8.2, 34.0, EZ))): K.add(f"chapter seats {k + 1}", {"type": "box", "width": w, "length": l, "height": .45, "at": [[x, 0, r4(z), 0]]})
K.item("abbot's seat", "items/furniture/gothic-chair", (28.45, zi0 + 1.0, 0, 0))
vaults("day room", 42.65, 60.8, 5, zi0, zi1, 2, 2.0, "the monks' day room")
K.item("day room tables", "items/furniture/trestle-table", *[(x, EZ - 2.4, 0, 0) for x in (48, 55)]); K.item("day room benches", "items/furniture/bench", *[(x, EZ - 2.4 + d, 0, 0) for x in (48, 55) for d in (-.85, .85)])
K.item("sacristy chests", "items/furniture/gothic-chest", (20.6, zi0 + .5, 0, 0))

# ------------------------------------------------------------------------------------------------ the south range
R0, R1, RX = -5.6, 5.6, 79.5
W0, W1 = CX1, 60.5
run("warming house north wall", (W0 + .6, E0), (W0 + .6, R0), 1.2, 0, 4.4, [way(-9.0)], "THE WARMING HOUSE, the one fire the monks might sit by")
run("warming house south wall", (W1 - .6, R0), (W1 - .6, E0), 1.2, 0, 4.4, [(c, .9, 1.3, 2.7) for c in (-16.4, -9.4)])
K.gable("warming house roof", ((W0 + W1) / 2, E0), ((W0 + W1) / 2, R0), W1 - W0, 4.4, 40, shell=.3)
rb = lambda nm, z0, z1: (run(f"{nm} side east", (W0, z0), (RX, z0), 1.2, 0, 9.0, [(c, 1.1, 3.2, 6.6) for c in range(63, 79, 3)]), run(f"{nm} side west", (RX, z1), (W0, z1), 1.2, 0, 9.0, [*[(c, 1.1, 3.2, 6.6) for c in range(63, 79, 3)], way(53.0, 1.2)]))
rb("refectory", R0 + .6, R1 - .6)
run("refectory north wall", (W0 + .6, R1 - 1.2), (W0 + .6, R0 + 1.2), 1.2, 0, 9.0, [(0, 1.8, 0, 2.4, ROUND, False, 1), *[(c, 1.0, 5.9, 7.6) for c in (-2.2, 2.2)]], "THE REFECTORY, the finest room after the church, standing out from the cloister so that it has light on both sides; they ate in silence while one read from the pulpit")
run("refectory south wall", (RX - .6, R0 + 1.2), (RX - .6, R1 - 1.2), 1.2, 0, 9.0, [(c, 1.1, 2.6, 6.4) for c in (-2.6, 0, 2.6)])
K.gable("refectory roof", (W0, 0), (RX, 0), R1 - R0, 9.0, 45, shell=.3); tie("refectory ties", [54.5 + 4 * k for k in range(6)], R0 + 1.2, R1 - 1.2, 8.68)
K.item("refectory tables", "items/furniture/refectory-table", *[(x, s * 3.0, 0, 0) for x in (58, 61.6, 65.2, 68.8, 72.4) for s in (-1, 1)], (75.9, 0, 0, Q))
K.item("refectory benches", "items/furniture/bench", *[(x, s * 3.85, 0, 0) for x in (58, 61.6, 65.2, 68.8, 72.4) for s in (-1, 1)], (77.0, 0, 0, Q))
K.mass("reader's pulpit", [(66.1, R1 - 2.3), (67.9, R1 - 2.3), (67.9, R1 - 1.2), (66.1, R1 - 1.2)], 0, 1.7, "the reader's pulpit, its steps along the wall"); K.flight("pulpit steps", (68.0 + 9 * .28, R1 - 1.75), (60, R1 - 1.75), 1.05, 0, 1.7, run=.28)
K.add("pulpit front", {"type": "box", "width": 1.8, "length": .12, "height": .95, "at": [[67.0, 1.7, R1 - 2.24, 0]]}); K.add("pulpit side", {"type": "box", "width": .12, "length": .98, "height": .95, "at": [[66.16, 1.7, R1 - 1.69, 0]]})
run("kitchen north wall", (W0 + .6, R1), (W0 + .6, 17.0), 1.2, 0, 4.4, [way(10.5)], "THE KITCHEN, a hatch and a door to the refectory")
run("kitchen south wall", (W1 - .6, 17.0), (W1 - .6, R1), 1.2, 0, 4.4, [way(8.2), (14.0, 1.0, 1.3, 2.8)])
run("kitchen west wall", (W1 - 1.2, 16.4), (W0 + 1.2, 16.4), 1.2, 0, 4.4, [(57.0, .9, 1.3, 2.8)])
K.gable("kitchen roof", ((W0 + W1) / 2, R1), ((W0 + W1) / 2, 17.0), W1 - W0, 4.4, 40, shell=.3)
for nm, x, z, top in (("warming", 55.0, E0 + .1, 13.0), ("kitchen", 53.0, 15.0, 12.0)):
    d = 1 if nm == "warming" else -1; zb = E0 + .01 if d > 0 else 15.8
    for s in (-1, 1): K.add(f"{nm} hearth jamb {'left' if s < 0 else 'right'}", {"type": "box", "width": .5, "length": 1.5, "height": 1.9, "at": [[r4(x + s * 1.45), 0, r4(zb + d * .75), 0]]})
    K.add(f"{nm} hood", {"type": "prism", "plan": {"rect": [3.4, 1.5]}, "height": 2.4, "batter": {"out": .0}, "at": [[x, 1.9, r4(zb + d * .75), 0]]}, "its hooded hearth"); K.add(f"{nm} chimney", {"type": "box", "width": 1.3, "length": 1.1, "height": r4(top - 4.3), "at": [[x, 4.3, r4(zb + d * .6), 0]]})
    K.item(f"{nm} fire", "items/tableware/cauldron", (x, zb + d * .8, 0, 0))
K.item("kitchen table", "items/furniture/kitchen-table", (55.5, 10.0, 0, 0)); K.item("kitchen barrels", "items/furniture/barrel", (58.5, 15.0, 0, 0), (58.5, 11.2, 0, 0)); K.item("warming benches", "items/furniture/bench", (53.5, -15.5, 0, Q), (56.5, -15.5, 0, Q))
# the lavabo in its own little house on the garth, across the walk from the refectory's door
K.add("lavabo basin", {"type": "prism", "plan": {"sides": 8, "radius": 1.15, "well": {"radius": .85, "sides": 8}}, "height": .85, "at": [[42.6, .06, 0, 0]], "railing": False}, "THE LAVABO, where they washed before they ate")
K.add("lavabo water", {"type": "prism", "plan": {"sides": 8, "radius": .86}, "height": .66, "at": [[42.6, .06, 0, 0]], "railing": False}, None, "water"); K.add("lavabo stem", {"type": "column", "radius": .16, "height": 1.35, "sides": 8, "at": [[42.6, .06, 0, 0]]}); K.add("lavabo bowl", {"type": "column", "radius": .5, "height": .22, "sides": 12, "at": [[42.6, 1.4, 0, 0]]})

# ------------------------------------------------------------------------------------------------ the west range
Z0, Z1, YX0, YX1 = CZ1, 30.5, BX + 2.4, 62.0
cel = [YX0 + 1.2 + (YX1 - YX0 - 2.4) * (k + .5) / 11 for k in range(11)]
run("west range cloister wall", (YX1, Z0 + .6), (YX0, Z0 + .6), 1.2, 0, FL, [way(21.6, 1.6), way(54.0, 1.6)], "THE WEST RANGE, the lay brothers' house: the abbey's cellar below, their dormitory above")
run("cloister west door", (YX0, Z0 + .6), (BX, Z0 + .6), 1.2, 0, 6.4, [way(BX + 1.25, 1.3)])
run("west range outer wall", (YX0, Z1 - .6), (YX1, Z1 - .6), 1.2, 0, FL, [way(cel[2], 2.2, 2.3), way(cel[8], 2.2, 2.3), *[(c, .7, 1.7, 2.9) for i, c in enumerate(cel) if i not in (2, 8)]])
run("west range north end", (YX0 + .6, Z0 + 1.2), (YX0 + .6, Z1 - 1.2), 1.2, 0, FL, [way((Z0 + Z1) / 2, 1.6)]); run("west range south end", (YX1 - .6, Z1 - 1.2), (YX1 - .6, Z0 + 1.2), 1.2, 0, FL)
ups = [YX0 + 2.6 + 3.2 * k for k in range(15)]
run("lay dormitory east wall", (YX1, Z0 + .6), (YX0, Z0 + .6), 1.2, FL, EA, [(c, .6, 1.5, 2.5) for c in ups]); run("lay dormitory west wall", (YX0, Z1 - .6), (YX1, Z1 - .6), 1.2, FL, EA, [(c, .6, 1.5, 2.5) for c in ups])
run("lay dormitory north end", (YX0 + .6, Z0 + 1.2), (YX0 + .6, Z1 - 1.2), 1.2, FL, EA, [((Z0 + Z1) / 2, 1.1, 1.0, 2.4)]); run("lay dormitory south end", (YX1 - .6, Z1 - 1.2), (YX1 - .6, Z0 + 1.2), 1.2, FL, EA, [way((Z0 + Z1) / 2, 1.3)])
vaults("cellar", YX0 + 1.2, YX1 - 1.2, 11, Z0 + 1.2, Z1 - 1.2, 2, 2.3, "the cellar, two vaulted aisles, grain and wine and wool")
K.floor("lay dormitory floor", (YX0 + 1.2, Z0 + 1.2, YX1 - 1.2, Z1 - 1.2), FL); K.gable("west range roof", (YX0, (Z0 + Z1) / 2), (YX1, (Z0 + Z1) / 2), Z1 - Z0, EA, 45, shell=.3); tie("lay dormitory ties", [YX0 + 4 + 3.2 * k for k in range(14)], Z0 + 1.2, Z1 - 1.2, EA - .32)
pallets("lay brothers' beds", [(YX0 + 2.6 + 1.6 * k, z, FL, a) for k in range(28) for z, a in ((Z0 + 2.4, 0), (Z1 - 2.4, 2 * Q))])
K.item("cellar casks", "items/furniture/cask", *[(cel[i], Z0 + 2.2, 0, 0) for i in (3, 4, 5, 6, 7)]); K.item("cellar barrels", "items/furniture/barrel", *[(cel[i] + d, Z1 - 1.9, 0, 0) for i in (4, 5, 6) for d in (-.5, .4)])
K.flight("lay brothers' stair", (YX1 + 1.3 + 28 * .28, (Z0 + Z1) / 2), (YX1, (Z0 + Z1) / 2), 1.6, 0, FL, run=.28, rise=.19, landing=1.3, about="the lay brothers' stair")

# the floors, paved
for k, (x0, z0, x1, z1) in enumerate(((-BX + AT, -NL / 2, BX - AT, NL / 2), (-AX + PT, E1 + PT, AX - PT, E0), (-HB + PT, CZ - CHL / 2 + PT, HB - PT, E1 + PT), (AX, zi0, X1 - 1.2, zi1), (W0 + 1.2, E0 - .02, W1 - 1.2, R0), (W0 + 1.2, R0 + 1.2, RX - 1.2, R1 - 1.2), (W0 + 1.2, R1, W1 - 1.2, 15.8), (YX0 + 1.2, Z0 + 1.2, YX1 - 1.2, Z1 - 1.2))):
    K.mass(f"paving {k + 1}", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0, .03, role="paving", walked=True, railing=False)

R = K.roles; OAK = ["#7d6548", "#6a543b", "#8d7453", "#4a3a29"]
roofs = [n for n in D.parts if n.endswith(("roof", "roofs"))]; TS = ["#d8cfb8", "#c9bea4", "#e2dac6", "#b0a488"]
K.write("medieval-abbey", "Medieval Abbey", era="1130 - 1500", region="Europe", railing={"type": "wood", "height": .95},
        about=("A MEDIEVAL ABBEY of the Cistercian kind, as the white monks built them in hundreds of lonely valleys from Portugal to Poland after 1130: no one house, but the plan they all share. The church is long, plain and square-ended; south of it lies the cloister, and round the cloister everything a day needs: "
               "chapter house, parlour and day room with the dormitory over them, a night stair from the beds straight into the church; warming house, refectory and kitchen; and in the west the cellar with the lay brothers' dormitory. One can follow the monks' day from bed to choir to chapter to table. "
               "The infirmary, the guest house and the precinct's wall are left out. (code/tools/archgen/abbey.py)"),
        finish_about="Pale limestone, whitewashed vaults, red-brown tiles, oak.", stone={"color": TS[0], "accent": TS[3], "pat": "ashlar"},
        rules=[*[r for r in FINISH if "statue corbels" not in r["parts"]], {"parts": R["cloth"], "color": "#b9ac90", "accent": "#a19478", "pat": "plain"}, {"parts": ["cloister garth"], "pattern": "materials/grass", "palette": "lawn"}, {"parts": roofs, "surface": "roof", "pattern": "roofs/beaver tail", "palette": "tile-brown"}, {"parts": R["timber"], "pattern": "timber/wood", "palette": OAK},
               {"parts": R["water"], "color": "#4d6466", "accent": "#41565a", "pat": "plaster"}, {"parts": [n for n in D.parts if n.startswith(("dormitory floor", "lay dormitory floor"))], "surface": "floor", "pattern": "timber/boards", "palette": OAK},
               {"parts": ["cloister paving", "presbytery step", *R["paving"]], "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"}, {"parts": [n for n in D.parts if n.endswith("vault")], "pattern": "stone/plaster", "palette": "plaster-white"},
               {"surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"}, {"surface": "wall", "pattern": "stone/ashlar", "palette": TS}, {"surface": "floor", "pattern": "floors/flagstones", "palette": "limestone"}, {"pattern": "stone/ashlar", "palette": TS}])
