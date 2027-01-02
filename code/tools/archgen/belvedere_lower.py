#!/usr/bin/env python3
"""THE BELVEDERE'S LOWER HALF (2026-12-31): from the cascade's court down to the Rennweg -- the middle garden, the lower
cascade, the garden of the four bosquets, and the LOWER BELVEDERE (Hildebrandt, 1712-16) with its cour d'honneur -- laid
onto the Upper Belvedere's definition, which belvedere.py wrote and later passes have worked on since: this adds and replaces
its own parts only (all named "lower ..."), so it can be run again at any time.

    python3 code/tools/archgen/belvedere_lower.py      (architecture/, finishes/, doors/belvedere.json; then monumentsizes.mjs belvedere)

THE GARDEN is Dominique Girard's (about 1700-25): three levels parted by two cascades, the parterre above, below it four
hedged bosquets with lawns in the middle, their two pairs parted by great basins; the twelve Months on the stairs between the
middle and the lower garden, the eight Muses on the lowest level (belvedere.at; en.wikipedia; Gothein, History of Garden Art).
THE PALACE: one tall storey under a red-tiled mansard, in the middle the pavilion of the MARBLE HALL through two storeys, its
attic with statues, at the ends two pavilions, two wings about the court to the north, the gate to the Rennweg. ESTIMATED: the
heights, the bays, the rooms. COMPRESSED as the upper garden is: 200 m from the upper cascade to the gate instead of 400; the
fall 4.8 m instead of 23, all of it below the forecourt's ground (site.dig), the garden's walls holding the land back.
"""
import json, math, os
import folded
from kit import ROOT, r4, write_json
from blocks import *
from statuary import statue

Q, PI = math.pi / 2, math.pi
CX, HALF, WALL = 22.0, 59.0, 1.0                    # (the cascade court's half width; the lower garden's; its retaining walls)
MID, LOW = -3.6, -4.8                               # the middle garden's level (the court's), the lowest
Z0, Z1, ZF, ZN, ZE = -140.0, -176.0, -252.0, -316.0, -331.0   # the court's end; the lower cascade; the garden front; the gate; the ramp's top
SOUTH, NORTH = -Q, Q                                # (a statue's face)
N = "lower "
put = lambda k, d, last=False: add(N + k, d, last)
box = lambda x0, x1, z0, z1, y, h, **kw: {"type": "box", "width": r3(x1 - x0), "length": r3(z1 - z0), "height": r3(h), "at": [[r3((x0 + x1) / 2), r3(y), r3((z0 + z1) / 2), 0]], **kw}
flow = lambda at, **data: {"type": "marker", "role": "flow", "at": at, "data": data}
both = lambda f: [f(sx) for sx in (1, -1)]
bars = lambda paths, w, h, y, closed=False: {"type": "bars", "w": w, "h": h, "caps": False, **({"closed": True} if closed else {}), "paths": [[[r3(x), r3(y), r3(z)] for x, z in p] for p in paths]}


# ================================================================ THE GROUND: its levels, the walls that hold the land back, the stairs
def ground():
    put("middle garden", box(-HALF, HALF, Z1, Z0, MID - .3, .3, walked=True, _about="the middle garden, on the level of the cascade's court"))
    put("garden", box(-HALF, HALF, ZN - 1, Z1, LOW - .3, .3, walked=True, _about="the lowest level: the bosquets, the palace, its court"))
    for sx, side in ((1, "east"), (-1, "west")):
        x = sx * (HALF + WALL / 2)
        put(f"garden wall {side}", box(x - WALL / 2, x + WALL / 2, ZN - 1, Z0 + WALL, LOW - .3, -LOW + .3, **({"_about": "the garden's walls, their tops the land's own level"} if sx > 0 else {})))
        a, b = sorted((sx * (CX + 1), sx * HALF)); put(f"garden south wall {side}", box(a, b, Z0, Z0 + WALL, MID - .3, -MID + .3))
    top = [[(-HALF - .5, Z0 + .5), (-HALF - .5, ZN)], [(HALF + .5, Z0 + .5), (HALF + .5, ZN)], [(-HALF, Z0 + .5), (-CX - 1, Z0 + .5)], [(CX + 1, Z0 + .5), (HALF, Z0 + .5)]]
    put("garden wall parapet", bars(top, .5, .95, .47))
    put("garden wall hedges", box(HALF - 1.6, HALF - .2, ZF + 6, Z0 - 2, LOW, 4.6)); parts[N + "garden wall hedges"]["at"].append([r3(-HALF + .9), LOW, r3((ZF + 6 + Z0 - 2) / 2), 0])
    # down to the lowest level: a wall with its parapet, the lower cascade in the middle, a stair either side of it
    rise = MID - LOW; steps, run = 8, .34; S = 9.0                                                # (S: from the middle to the stairs' near side)
    for sx, side in ((1, "east"), (-1, "west")):
        a, b = sorted((sx * (S + 7), sx * HALF)); put(f"terrace wall {side}", box(a, b, Z1 - .6, Z1 + .2, LOW - .3, rise + .32))
        put(f"garden stairs {side}", {"type": "flight", "run": run, "width": 7.0, "base": 0, "top": r3(MID - LOW), "steps": steps, "landing": 0, "at": [[r3(sx * (S + 3.5) - 3.5), LOW, r3(Z1 - steps * run), r4(-Q)]]}, last=True)
        for k, x in enumerate((S - .5, S + 7.5)): put(f"stair cheek {side} {k + 1}", box(sx * x - .5, sx * x + .5, Z1 - steps * run - .3, Z1 + .2, LOW, rise + .5))
    put("terrace parapet", bars([[(sx * (S + 8.2), Z1 - .2), (sx * (HALF - 1.6), Z1 - .2)] for sx in (1, -1)], .34, .9, MID + .45))
    # out to the Rennweg: the gate's wall, the broad stair up to the land's level
    put("ramp stairs", {"type": "flight", "run": .5, "width": 16.0, "base": 0, "top": -LOW, "steps": 28, "landing": 0, "at": [[8.0, LOW, ZN - 1, r4(Q)]], "_about": "the broad stair from the gate up to the street"}, last=True)
    for sx, side in ((1, "east"), (-1, "west")):
        a, b = sorted((sx * 8, sx * 9)); put(f"ramp wall {side}", box(a, b, ZE, ZN - 1, LOW - .3, -LOW + 1.2))
        a, b = sorted((sx * 3.4, sx * (HALF + .5))); put(f"gate wall {side}", box(a, b, ZN - 1, ZN, LOW - .3, 5.6))
    put("gate piers", {"type": "box", "width": 1.5, "length": 1.5, "height": 6.4, "kind": "moulding", "at": [[sx * 3.4, LOW, ZN - .5, 0] for sx in (1, -1)]})
    put("gate pier caps", {"type": "box", "width": 1.9, "length": 1.9, "height": .3, "kind": "moulding", "at": [[sx * 3.4, r3(LOW + 6.4), ZN - .5, 0] for sx in (1, -1)]})


# ================================================================ THE MIDDLE GARDEN AND THE LOWER CASCADE
def middle():
    za, zb = Z1 + 6, Z0 - 6
    put("lawns", {**box(16, 51, za, zb, MID, .14), "at": [[sx * 33.5, MID, (za + zb) / 2, 0] for sx in (1, -1)]})
    ring = lambda sx, m: [(sx * (16 + m), za + m), (sx * (51 - m), za + m), (sx * (51 - m), zb - m), (sx * (16 + m), zb - m)]
    put("lawn hedges", bars([ring(sx, m) for sx in (1, -1) for m in (.4, 4.2)], .5, .55, MID + .4, closed=True))
    put("lawn yews", {"type": "column", "radius": .75, "height": 3.2, "sides": 10, "taper": .06, "at": [[sx * x, MID + .14, z, 0] for sx in (1, -1) for x in (18, 33.5, 49) for z in (za + 2, zb - 2)]})
    # the lower cascade: the water led to the edge in a long basin, over it in one broad fall, into its own pool below
    put("cascade head", {"type": "enclosure", "plan": {"rect": [15.0, 5.0]}, "thickness": .45, "height": .6, "glass": False, "interior": False, "openings": [], "at": [[0, MID, Z1 + 2.9, 0]], "_about": "THE LOWER CASCADE, one broad fall between the stairs"})
    put("cascade wall", box(-8.5, 8.5, Z1 - .4, Z1 + .5, LOW - .3, MID - LOW + .72))
    put("cascade pool", {"type": "enclosure", "plan": {"rect": [17.0, 7.0]}, "thickness": .5, "height": .62, "glass": False, "interior": False, "openings": [], "at": [[0, LOW, Z1 - 3.9, 0]]})
    lip = MID + .44
    put("cascade fall", flow([[0, r3(lip), Z1 - .42, r4(PI)]], kind="fall", w=13.0, h=r3(lip - LOW - .45), out=.8))
    put("cascade waters", flow([[0, r3(lip), Z1 + 2.9, 0], [0, r3(LOW + .45), Z1 - 3.9, 0]], kind="sheet", r=[7.0, 8.0], h=[2.1, 3.0], run=[0, 0]))
    put("cascade jets", flow([[x, r3(lip), Z1 + 2.9, 0] for x in (-4.5, 0, 4.5)], kind="spray", h=[2.2, 3.4, 2.2], r=.07, n=6, spread=.5))


# ================================================================ THE LOWER GARDEN: four bosquets, the basins between their pairs, the figures
def bosquets():
    X, ZS = (12.0, 50.0), ((-206.0, -186.0), (-242.0, -222.0))
    hedges, inner, trees = [], [], []
    for sx in (1, -1):
        for z0, z1 in ZS:
            a, b, xm, zm = X[0], X[1], (X[0] + X[1]) / 2, (z0 + z1) / 2; P = lambda x, z: (sx * x, z)
            # (a wall of hornbeam, a way in through the middle of each side)
            for (p, q, m) in (((a, z0), (b, z0), (xm, z0)), ((a, z1), (b, z1), (xm, z1)), ((a, z0), (a, z1), (a, zm)), ((b, z0), (b, z1), (b, zm))):
                L = math.dist(p, q); ex, ez = (q[0] - p[0]) / L, (q[1] - p[1]) / L
                hedges += [[P(*p), P(m[0] - ex * 1.8, m[1] - ez * 1.8)], [P(m[0] + ex * 1.8, m[1] + ez * 1.8), P(*q)]]
            inner.append([sx * xm, LOW, zm, 0]); trees += [[sx * (xm + dx), LOW + .1, zm + dz, 0] for dx in (-15.5, 15.5) for dz in (-6.6, 6.6)]
    put("bosquet hedges", {**bars(hedges, 1.1, 2.6, LOW + 1.3), "_about": "THE FOUR BOSQUETS: rooms of clipped hornbeam, a way in on each side, a lawn in the middle"})
    put("bosquet lawns", {"type": "box", "width": 24.0, "length": 10.0, "height": .14, "at": inner})
    put("bosquet trees", {"type": "marker", "role": "plant", "at": [[r3(v) for v in q] for q in trees], "data": {"kind": "tree", "species": "linden", "height": 7}})
    basins = [(0, 7.5), (31, 5.5), (-31, 5.5)]
    put("great basins", {"type": "enclosure", "plan": {"sides": 32, "radius": basins[1][1]}, "thickness": .5, "height": .6, "glass": False, "interior": False, "openings": [], "at": [[x, LOW, -214, 0] for x, _ in basins[1:]]})
    put("middle basin", {"type": "enclosure", "plan": {"sides": 40, "radius": basins[0][1]}, "thickness": .55, "height": .6, "glass": False, "interior": False, "openings": [], "at": [[0, LOW, -214, 0]], "_about": "the great basin between the bosquets, a ring of jets round the tall one"})
    put("garden waters", flow([[x, r3(LOW + .44), -214, 0] for x, _ in basins], kind="pool", r=[r3(r - .55) for _, r in basins], seg=36))
    put("garden jets", flow([[x, r3(LOW + .44), -214, 0] for x, _ in basins], kind="spray", h=[7.0, 4.0, 4.0], r=[.13, .09, .09], n=8, spread=[1.1, .7, .7]))
    put("garden ring", flow([[0, r3(LOW + .44), -214, 0]], kind="ring", count=16, r=6.3, out=3.2, h=1.6, wide=.05, n=3, spread=.2))
    # THE TWELVE MONTHS on the terrace's edge, THE EIGHT MUSES along the middle walk
    months = [(sx * x, MID, Z1 + .9, SOUTH) for sx in (1, -1) for x in (18.5, 25, 31.5, 38, 44.5, 51)]
    muses = [(sx * 9.6, LOW, z, 0 if sx < 0 else PI) for sx in (1, -1) for z in (-188, -204, -224, -240)]
    put("figure pedestals", {"type": "box", "width": 1.0, "length": 1.0, "height": 1.25, "at": [[x, y, z, 0] for x, y, z, _ in months + muses]})
    put("figure pedestal caps", {"type": "box", "width": 1.2, "length": 1.2, "height": .14, "kind": "moulding", "at": [[x, r3(y + 1.25), z, 0] for x, y, z, _ in months + muses]})
    for k, (x, y, z, face) in enumerate(months + muses):
        month = k < 12
        put(f"{'month' if month else 'muse'} {k + 1 if month else k - 11}", statue((r3(x), r3(y + 1.39), z), kind="man" if month and k % 3 == 1 else "woman", pose=("contrapposto", "aloft", "frontal")[k % 3], style="greek", stone="limestone", scale=1.05, seed=140 + k, face=r4(face)))


# ================================================================ THE LOWER BELVEDERE
FY = LOW                                             # (the blocks' foot; the floor .45 over it)
UP, WINGH, MID_H, END_H = .45, 7.0, (7.4, 5.0), 8.4
TALL = win(1.1, 1.7, 4.0, FLAT, {"head": "pediment", "pediment": "segmental", "sill": True})
HALL = win(.45, 2.1, 5.6, SEMI, {"head": False, "keystone": True})
ATTIC = win(1.1, 1.7, 2.2, FLAT, {"head": "cornice"})
COURT = win(1.3, 1.5, 3.2, FLAT, {"head": "cornice", "sill": True})


def palace():
    Zg, Zc = ZF, ZF - 13.0                           # the garden front; the court's side of the long range
    mk = lambda name, pts, st, wins, **kw: block(N + name, pts, st, wins, y=FY, floor=UP, **kw)
    mk("marble hall", rect_pts(-12.6, 12.6, Zc - 2.5, Zg + 2.0), list(MID_H), lambda n, k: ATTIC if k else HALL,
       bay=3.6, about="THE LOWER BELVEDERE's middle: the Marble Hall through two storeys, seven windows to the garden")
    for sx, side in ((1, "east"), (-1, "west")):
        X = lambda a, b: tuple(sorted((sx * a, sx * b)))
        mk(f"{side} range", rect_pts(*X(12.6, 42.0), Zc, Zg), [WINGH], lambda n, k: TALL if n[1] > .5 else COURT)
        mk(f"{side} pavilion", rect_pts(*X(42.0, 56.0), Zc - 2.0, Zg + 1.6), [END_H], lambda n, k: TALL if n[1] > .5 else COURT, bay=4.4)
        mk(f"{side} court wing", rect_pts(*X(44.0, 54.0), ZN + 6, Zc - 2.0), [WINGH - .8], lambda n, k: COURT)
        w = lambda x, z0, z1: ((sx * x, z0), (sx * x, z1))
        mid = (Zg + Zc) / 2
        party(f"{N}marble hall", f"{N}{side} range", *w(12.6, Zc, Zg), doors=[(sx * 12.6, mid + 2.6)], storeys=(0,), h=3.6)
        party(f"{N}{side} range", f"{N}{side} pavilion", *w(42.0, Zc, Zg), doors=[(sx * 42.0, mid + 2.6)], storeys=(0,), h=3.6)
        party(f"{N}{side} pavilion", f"{N}{side} court wing", (sx * 44.0, Zc - 2.0), (sx * 54.0, Zc - 2.0), doors=[(sx * 49.0, Zc - 2.0)], storeys=(0,), h=3.4)
        doorway(f"{N}{side} court wing", sx * 44.0, (ZN + 6 + Zc - 2) / 2, w=1.8, h=3.4)
        doorway(f"{N}{side} range", sx * 27.3, Zg, w=1.8, h=3.8)
    for x in (-3.6, 0, 3.6): doorway(N + "marble hall", x, Zg + 2.0, w=2.1, h=5.4)
    doorway(N + "marble hall", 0, Zc - 2.5, w=2.6, h=5.0)
    write_blocks(N)
    # the floors, the ceilings, the rooms
    deck = lambda x0, x1, z0, z1, y, h=UP + .02: {"type": "prism", "plan": {"points": rect_pts(x0, x1, z0, z1)}, "height": r3(h), "railing": False, "at": [[0, r3(y), 0, 0]]}
    rooms = {"marble hall": (-12.4, 12.4, Zc - 2.3, Zg + 1.8, sum(MID_H))}
    for sx, side in ((1, "east"), (-1, "west")):
        X = lambda a, b: tuple(sorted((sx * a, sx * b)))
        rooms |= {f"{side} range": (*X(12.8, 41.8), Zc + .2, Zg - .2, WINGH), f"{side} pavilion": (*X(42.2, 55.8), Zc - 1.8, Zg + 1.4, END_H), f"{side} court wing": (*X(44.2, 53.8), ZN + 6.2, Zc - 2.2, WINGH - .8)}
    for k, (x0, x1, z0, z1, h) in rooms.items():
        put(f"{k} floor", deck(x0, x1, z0, z1, FY)); put(f"{k} ceiling", deck(x0 + .8, x1 - .8, z0 + .8, z1 - .8, FY + h - .35, .3))
    for sx, side in ((1, "east"), (-1, "west")):
        for k, x in enumerate((22.4, 32.2)):
            put(f"{side} cross wall {k + 1}", {"type": "wall", "width": 11.2, "height": r3(WINGH - UP - .35), "thickness": .35, "tiers": [{"openings": [{"at": 2.6, "width": 1.8, "sill": 0, "springing": 3.2, "head": SEMI, "glass": False}]}],
                                               "at": [[sx * x, r3(FY + UP), r3((Zg + Zc) / 2), r4(-Q)]], **({"_about": "the state rooms, their doors in one line along the garden windows"} if sx > 0 and not k else {})})
    # the roofs: red-tiled mansards, each block its own; the Marble Hall's behind its attic
    roof = lambda x0, x1, z0, z1, y, br=2.6: {"type": "roof", "form": "mansard", "width": r3(x1 - x0), "length": r3(z1 - z0), "pitch": 24, "lowerPitch": 66, "breakH": br, "overhang": .25, "at": [[r3((x0 + x1) / 2), r3(y), r3((z0 + z1) / 2), 0]]}
    put("marble hall roof", roof(-12.2, 12.2, Zc - 2.1, Zg + 1.6, FY + sum(MID_H), 2.8))
    for sx, side in ((1, "east"), (-1, "west")):
        X = lambda a, b: tuple(sorted((sx * a, sx * b)))
        put(f"{side} range roof", roof(*X(12.4, 42.4), Zc + .3, Zg - .3, FY + WINGH)); put(f"{side} pavilion roof", roof(*X(42.3, 55.7), Zc - 1.7, Zg + 1.3, FY + END_H, 3.2))
        put(f"{side} court wing roof", roof(*X(44.3, 53.7), ZN + 6.3, Zc - 1.8, FY + WINGH - .8, 2.2))
    put("chimneys", {"type": "box", "width": .9, "length": 1.6, "height": 4.6, "at": [[sx * x, r3(FY + WINGH + 1), r3(Zc + 5), 0] for sx in (1, -1) for x in (20, 30, 37)]})
    put("dormers", {"type": "component", "use": "components/oculus-dormer", "params": {"W": 1.6, "H": 1.6, "GH": .7, "D": 2.4, "t": .25, "r": .4}, "at": [[sx * x, r3(FY + WINGH), r3(Zg - .3), 0] for sx in (1, -1) for x in (17.5, 22.4, 27.3, 32.2, 37.1)]})
    # its attic's figures, the parapet between them, the hall's Providence, the lights
    y = FY + sum(MID_H); xs = [-12.0, -7.2, -2.4, 2.4, 7.2, 12.0]
    put("attic piers", {"type": "box", "width": .8, "length": .8, "height": 1.15, "kind": "moulding", "at": [[x, r3(y), r3(Zg + 1.5), 0] for x in xs]})
    put("attic parapet", bars([[(a + .4, Zg + 1.5), (b - .4, Zg + 1.5)] for a, b in zip(xs, xs[1:])], .3, .95, y + .48))
    for k, x in enumerate(xs): put(f"attic figure {k + 1}", statue((x, r3(y + 1.15), r3(Zg + 1.5)), kind="woman" if k % 2 else "man", pose=("aloft", "contrapposto", "contrapposto")[k % 3], style="greek", stone="limestone", scale=1.1, seed=170 + k, face=r4(SOUTH)))
    zc = (Zg + Zc) / 2
    put("hall fountain", {"type": "column", "radius": 1.5, "height": .8, "sides": 12, "at": [[0, r3(FY + UP), r3(zc - .2), 0]], "_about": "Donner's PROVIDENCE, from the fountain on the Neuer Markt: her figure in the middle of the hall"})
    put("hall providence", statue((0, r3(FY + UP + .8), r3(zc - .2)), kind="woman", pose="contrapposto", style="greek", stone="bronze", scale=1.15, seed=181, face=r4(SOUTH)))
    put("chandeliers", {"type": "item", "item": "items/furniture/chandelier", "solid": False, "at": [[x, r3(FY + h), r3(zc), 0] for x, h in [(-6.5, 9.2), (6.5, 9.2)] + [(sx * x, 5.4) for sx in (1, -1) for x in (17.4, 27.3, 37, 49)]]})
    # THE COUR D'HONNEUR: its lawns either side of the drive
    put("court lawns", {"type": "box", "width": 24.0, "length": 26.0, "height": .14, "at": [[sx * 24.0, LOW, r3((ZN + Zc - 2.5) / 2 + 1), 0] for sx in (1, -1)]})
    put("door steps", {"type": "box", "width": 12.0, "length": 1.4, "height": .22, "walked": True, "at": [[0, LOW, r3(Zg + 2.7), 0], [0, LOW, r3(Zc - 3.2), 0]]})


HALL_AT, WING_Z = [0, ZF - 7], (ZN + 6 + ZF - 15) / 2
OAK = {"style": "baroque", "below": 6.0}
DOORS = [     # (`from`: the middle the doors look away from -- the site's own lies in the garden between the two palaces)
    {"_about": "the Lower Belvedere: the Marble Hall's doors to the garden and to the court", "part": N + "marble hall", "near": [[-3.6, ZF + 2], [0, ZF + 2], [3.6, ZF + 2], [0, ZF - 15.5]], "from": HALL_AT, "sill": UP, **OAK},
    {"_about": "the ranges' garden doors", "part": [N + "east range", N + "west range"], "near": [[27.3, ZF], [-27.3, ZF]], "from": HALL_AT, "sill": UP, **OAK},
    {"_about": "the court wings' doors", "part": N + "east court wing", "near": [[44.0, WING_Z]], "from": [49, WING_Z], "sill": UP, **OAK},
    {"part": N + "west court wing", "near": [[-44.0, WING_Z]], "from": [-49, WING_Z], "sill": UP, **OAK},
]
UPPER = [0, 1.5]                                   # (...and the Upper Belvedere's; its hall's inner door looks to the stairs)
named = lambda *ks: [N + k for k in ks]
ES = lambda k: named(f"east {k}", f"west {k}")
INSIDE = [-56, ZN + 6, 56, ZF + 2]


def finish():
    walls = named("marble hall", *[f"{s} {k}" for s in ("east", "west") for k in ("range", "pavilion", "court wing")])
    return [
        {"parts": named("marble hall roof") + ES("range roof") + ES("pavilion roof") + ES("court wing roof"), "surface": "roof", "pattern": "roofs/beaver tail", "palette": "tile-red", "_about": "THE LOWER BELVEDERE: red-tiled mansards"},
        {"parts": named("dormers"), "pattern": "stone/plaster", "palette": "plaster-white"}, {"parts": named("chimneys"), "pattern": "stone/plaster", "palette": "ivory"},
        {"parts": named("garden wall hedges", "lawn hedges", "lawn yews", "bosquet hedges"), "color": "#33502b", "accent": "#294322", "_about": "clipped box, yew and hornbeam"},
        {"parts": named("lawns", "bosquet lawns", "court lawns"), "pattern": "materials/grass", "palette": "lawn"},
        {"parts": named("middle garden", "garden"), "surface": "floor", "pattern": "stone/sand", "palette": "loire-gravel", "_about": "the lower gardens' gravel"},
        {"parts": named("cascade head", "cascade wall", "cascade pool", "great basins", "middle basin", "figure pedestals", "hall fountain", "ramp stairs", "terrace wall east", "terrace wall west", "garden stairs east", "garden stairs west")
            + [f"{N}stair cheek {s} {k}" for s in ("east", "west") for k in (1, 2)] + [f"{N}garden wall {s}" for s in ("east", "west")] + [f"{N}garden south wall {s}" for s in ("east", "west")] + [f"{N}ramp wall {s}" for s in ("east", "west")] + [f"court {s} wall" for s in ("south", "east", "west")] + [f"cascade cheek {s}" for s in ("east", "west")] + [f"cascade step {k}" for k in (1, 2, 3)] + ["lower basin", "lower basin rocks"],
         "pattern": "stone/ashlar", "palette": "limestone", "align": "part", "_about": "its walls, stairs and basins"},
        {"parts": named("figure pedestal caps", "terrace parapet", "garden wall parapet", "attic parapet", "attic piers", "gate piers", "gate pier caps"), "pattern": "stone/ashlar fine", "palette": "limestone", "align": "part"},
        {"parts": named("gate wall east", "gate wall west"), "pattern": "stone/plaster", "palette": "ivory", "align": "part"},
        {"within": [-12.6, ZF - 15.5, 12.6, ZF + 2], "side": "in", "surface": "wall", "pattern": "painted/faux marble", "palette": "marble-rose", "_about": "the Marble Hall: red-brown marble, Altomonte's painted ceiling"},
        {"within": [-12.6, ZF - 15.5, 12.6, ZF + 2], "side": "in", "surface": "ceiling", "pattern": "stone/plaster", "palette": "pilar-fresco"},
        {"within": INSIDE, "side": "in", "surface": "floor", "pattern": "floors/checker diagonal", "palette": "marble-rose"},
        {"within": INSIDE, "side": "in", "surface": "ceiling", "pattern": "stone/plaster", "palette": "plaster-white"},
        {"within": INSIDE, "side": "in", "surface": "wall", "pattern": "fabrics/damask", "palette": "damask-red", "_about": "its state rooms' damask"},
        {"parts": walls, "surface": "wall", "pattern": "stone/plaster", "palette": "ivory", "align": "part", "_about": "the palace's pale stucco"},
    ]


def open_rim(P):
    """the court's rim, its north wall gone: nothing left along that side, the side runs ending on their own walls; the
    runs beside the cascade back onto theirs (they stood a hand's breadth in front of it)"""
    end, gone, south = Z0 + .4, Z0 - .05, -118.25                # (the side walls' last stand; past it only air; the south wall's)
    on = lambda z: south if z == -118.8 else max(z, end)
    for k in ("court urns", "court urn piers"): P[k]["at"] = [[x, y, on(z), *yaw] for x, y, z, *yaw in P[k]["at"] if z > gone or abs(x) > 20]
    for k in ("balustrade plinths", "balustrade balusters", "balustrade rails"):
        runs = [r for r in P[k]["lines"] if max(r[2], r[5]) > gone]
        P[k]["lines"] = [[*r[:2], on(r[2]), *r[3:5], on(r[5])] for r in runs if r[2] != r[5] or r[2] >= end]


def lay():
    """this half onto the asset: its own parts new, the court opened to the middle garden, the cascade's water running"""
    ground(); middle(); bosquets(); palace()
    path = os.path.join(ROOT, "assets/architecture/belvedere.json"); d = folded.read(path); P = d["parts"]; before = len(P)
    for k in [k for k in P if k.startswith(N) and not k.startswith("lower basin")]: del P[k]
    for k in ("court north wall", "cascade falls"): P.pop(k, None)
    P["lower basin jets"] = flow([[x, -3.1, -128.5, 0] for x in (-7, 0, 7)], kind="jet", r=.1, h=3.8)
    P["cascade falls"] = flow([[0, y, z, r4(PI)] for y, z in ((.5, -118.52), (-.84, -120.32), (-1.74, -122.12), (-2.64, -123.92))], kind="fall", w=[15.0, 15.0, 15.0, 15.0], h=[1.34, .9, .9, .46], out=.6)
    P["cascade runs"] = flow([[0, y, z, 0] for y, z in ((.5, -115.5), (-.83, -119.45), (-1.73, -121.25), (-2.63, -123.05), (-3.08, -128.5))], kind="sheet", r=[9.5, 7.6, 7.6, 7.6, 12.5], h=[2.5, .85, .85, .85, 3.5], run=[0, -.5])
    for s in ("east", "west"): P[f"cascade cheek {s}"].update(length=6.2); P[f"cascade cheek {s}"]["at"][0][2] = -121.4
    open_rim(P)
    for s in ("east", "west"): P[f"court flight {s}"].update(base=0, top=3.6)         # (over its `at`: they lay a storey too deep)
    P.update(parts)
    gone = {"court north wall", "cascade falls"}; own = lambda k: k.startswith(N) and not k.startswith("lower basin")
    d["build"] = [k for k in d["build"] if not own(k) and k not in gone and k != "cascade runs"] + ["cascade falls", "cascade runs"] + build + late
    d["site"]["dig"] = [[-22.0, -140.0, 22.0, -118.5], [-HALF, ZN - 1, HALF, Z0], [-8.0, ZE, 8.0, ZN - 1]]
    write_json(path, d)
    path = os.path.join(ROOT, "assets/finishes/belvedere.json"); f = folded.read(path); mine = finish(); keys = {json.dumps(r, sort_keys=True) for r in mine}
    rest = [r for r in f["rules"] if json.dumps(r, sort_keys=True) not in keys and not (isinstance(r.get("parts"), list) and any(own(k) for k in r["parts"]))]
    for r in rest:
        if isinstance(r.get("parts"), list): r["parts"] = [k for k in r["parts"] if k != "court north wall"]
    at = next(i for i, r in enumerate(rest) if r.get("parts") == "kind:glass") + 1; f["rules"] = rest[:at] + mine + rest[at:]; write_json(path, f)
    path = os.path.join(ROOT, "assets/doors/belvedere.json"); o = json.load(open(path)); own2 = lambda q: any(own(k) for k in (q["part"] if isinstance(q["part"], list) else [q["part"]]))
    upper = [q for q in o["doors"] if not own2(q)]
    for q in upper: q["from"] = [0, -7] if "Prunkstiege" in q["_about"] else UPPER
    o["doors"] = upper + DOORS; open(path, "w").write(json.dumps(o, indent=2) + "\n")
    print(f"belvedere: {before} -> {len(P)} parts")


if __name__ == "__main__": lay()
