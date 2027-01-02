#!/usr/bin/env python3
"""DOVER CASTLE'S GREAT TOWER AND INNER BAILEY (Kent; Henry II, 1179-1189), the greatest of the square stone keeps: assets/architecture/dover-castle.json.

MEASURED (OpenStreetMap, osm/dover-castle.json): the tower's outline and its turn, the forebuilding's that wraps two of its sides, the line of the inner
bailey's wall. WELL KNOWN: some 98 ft square and 83 high, its corner turrets 12 ft more, walls to 21 ft thick; three storeys each of two rooms either
side of a spine wall, the uppermost twice as high with a gallery in the thickness of its walls; two newel stairs in opposite corners from the
ground to the roof; the great stair of the forebuilding up to a door on the SECOND floor, the chapel beside it; fourteen square towers on the bailey's wall, four
of them in pairs at its two gates, the King's Gate north and the Palace Gate south. ESTIMATED: the floors' exact heights, the windows, the chambers in the
walls (left out), the wall's height. NOT BUILT: the gates' barbicans, the later houses against the wall, the outer bailey.

SURVEY frame: metres, x east, z south. The asset's is that turned by 135 degrees, so that the tower stands square to it: +z the north-west, the King's Gate.
    python3 code/tools/archgen/dover.py
"""
import math
from castlekit import Keep, PI, Q, loop
from curtain import Curtain, Works
from kit import Doc, ROUND, op, r4, tiles
from meshkit import Mesh, tube

NAME = "dover-castle"
O, C0, H2 = (-24.0, -95.0), (-29.5, -88.5), math.sqrt(.5)
m = lambda e, s: ((-(e - O[0]) + (s - O[1])) * H2, (-(e - O[0]) - (s - O[1])) * H2)
CX, CZ = m(*C0)
D = Doc(); W = Works(D); K = Keep(D, m); T = Keep(D, lambda x, z: (x + CX, z + CZ)); T.doors, T.roles = K.doors, K.roles      # (T: the tower's own frame, its middle 0)
Y0 = .3

# ------------------------------------------------------------------------------------------------ the inner bailey's wall
LINE = [(-47.5, -141), (-5.4, -127.5), (17.7, -110.9), (28.5, -95), (33, -78), (20.5, -63.5), (4, -51.5), (-19.6, -45.4), (-42.1, -46.9), (-60.9, -54.3), (-70.6, -70), (-77.4, -90), (-77.5, -114)]
K.mass("ward", LINE, 0, Y0, "the inner bailey's court", "ward", walked=True)
C = Curtain(W, "curtain", [m(*p) for p in LINE], closed=True, ref="outer", T=2.6, H=9.2, ground=Y0, sink=1.3, simplify_tol=.01, about="the INNER BAILEY'S WALL, one of the first in Europe with towers all along it")
SQ = dict(kind="square", w=.9, newel=1.2, roof="deck", stair=True, over=3.9, storeyH=4.6)
ONE = [(-26.5, -134.3), (6.2, -119.2), (30.7, -86.5), (26.7, -70.7), (12.2, -57.5), (-31, -46.2), (-51.5, -50.6), (-65.7, -62.2), (-74, -80), (-77.45, -102)]
for k, c in enumerate(ONE): C.tower(f"tower {k + 1}", m(*c), size=(7.0, 4.4), **SQ, about="the square towers, ten and the four of the gates" if not k else None)
def gates(nm, a, b, c, about):
    L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    t = [C.tower(f"{nm} {s} tower", m(c[0] + e[0] * d, c[1] + e[1] * d), size=(6.0, 4.6), **{**SQ, "newel": 1.3}) for s, d in (("first", -5.0), ("second", 5.0))]
    C.gatehouse(nm, t[0], t[1], back=2.6, front=2.4, top=Y0 + 9.2 + 3.4, roof_pitch=0, width=3.2, height=4.4, about=about)
    return [f"{nm} {s} tower" for s in ("first", "second")]
pairs = gates("palace gate", LINE[6], LINE[7], (-7.8, -48.45), "the PALACE GATE, south") + gates("king's gate", LINE[12], LINE[0], (-62.5, -127.5), "the KING'S GATE, north, a passage between two square towers")
W.flush(); K.roles.update({**W.roles, **K.roles, "stone": W.roles["stone"] + K.roles.get("stone", [])}); T.roles = K.roles
K.crenels([f"tower {k + 1}" for k in range(len(ONE))] + pairs)

# ------------------------------------------------------------------------------------------------ THE GREAT TOWER
ST = 5.77; F = [r4(Y0 + ST * k) for k in range(5)]                  # the four floors (the third the gallery's) and the roof: thirty steps each
B, I, SP = 14.0, 8.0, .9                                            # half the body, half the rooms, half the spine wall
WC, WR = 10.8, 1.62                                                 # the stairs' wells: their middle, their radius
both = lambda *R: [r for a in R for r in (a, (-a[2], -a[3], -a[0], -a[1]))]     # (a thing and the same turned half round)
ROOMS = both((SP, -I, I, I)); WELLS = both((WC - 1.6, WC - 1.6, WC + 1.6, WC + 1.6))
WAYS_ = both((WC - .5, 6.3, WC + .5, WC - 1.5), (I - .1, 6.3, WC + .5, 7.35))    # from a stair round the corner into the room
def lights(half, us, sides=(0, 1, 2, 3), skip=()):
    """embrasures through the walls at `us` along each side (0 +x, 1 +z, 2 -x, 3 -z)"""
    out = []
    for s in sides:
        for u in us:
            if (s, u) in skip: continue
            a, b = u - half, u + half; out.append({0: (I - .1, a, B, b), 1: (a, I - .1, b, B), 2: (-B, a, -I + .1, b), 3: (a, -B, b, -I + .1)}[s])
    return out
DOOR = (-B, -3.3, -I + .1, -1.7)                                    # the great door, from the forebuilding
S1 = (-4.6, 4.6); NO = [{(2, -4.6), (2, 4.6)}] * 2 + [{(2, -4.6)}]      # (none where the forebuilding stands against the wall)
GAL = both((WC - .4, -WC - .7, WC + .7, 8.9), (-7.6, -WC - .7, WC + .7, -WC + .4))      # the gallery round inside the walls
spine = lambda *us, w=.75: [(-SP - .1, u - w, SP + .1, u + w) for u in us]
L = []                                                              # the layers: (foot, head, what is left open)
for k in (0, 1, 2):
    L_ = lights(.55 if k == 0 else .8, S1, skip=NO[k])
    great = [DOOR] if k == 2 else []; f = F[k]
    L += [(f, f + 2.35, WAYS_ + L_ + great + spine(-4.5, 4.5)), (f + 2.35, f + 3.5, L_ + great), (f + 3.5, F[k + 1], [])]
g = F[3]
inner = [{0: (I - .1, u - .75, WC, u + .75), 1: (u - .75, I - .1, u + .75, WC), 2: (-WC, u - .75, -I + .1, u + .75), 3: (u - .75, -WC, u + .75, -I + .1)}[s] for s in range(4) for u in (-4.4, 4.4)]
slit = lambda w: [{0: (WC, u - w, B, u + w), 1: (u - w, WC, u + w, B), 2: (-B, u - w, -WC, u + w), 3: (u - w, -B, u + w, -WC)}[s] for s in range(4) for u in (-2.2, 2.2)]
WELLWAY = both((WC - .5, 6.3, WC + .5, WC - 1.5))
L += [(g, g + .95, GAL + WELLWAY), (g + .95, g + 2.3, GAL + WELLWAY + inner + slit(.3)), (g + 2.3, F[4] - .8, [])]
M = Mesh(); M.box(0, 0, 2 * B, 2 * B, 0, Y0)
for a, b, holes in L:
    for x0, z0, x1, z1 in tiles(-B, -B, B, B, ROOMS + WELLS + holes): M.box((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, a, b)
for x0, z0, x1, z1 in tiles(-B, -B, B, B, WELLS): M.box((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, F[4] - .8, F[4])      # (the roof over all, a flat one)
E_ = B + 1.0; e = 9.9                                               # the corner turrets and the buttress in the middle of each side, out of the body
TT = F[4] + 5.6
for sx in (-1, 1):
    for sz in (-1, 1):
        M.box(sx * (B + .5), sz * (e + E_) / 2, 1.0, E_ - e, 0, F[4]); M.box(sx * (e + B) / 2, sz * (B + .5), B - e, 1.0, 0, F[4])
for s in (-1, 1):
    M.box(0, s * (B + .5), 4.4, 1.0, 0, F[4])
M.box(B + .5, 0, 1.0, 4.4, 0, F[4])
T.add("great tower", M.part(walked=True, at=[[r4(CX), 0, r4(CZ), 0]]), "THE GREAT TOWER: 98 ft square, its walls up to 21 ft thick, Kentish ragstone with Caen stone at the corners")
for s in (-1, 1):
    c = (s * WC, s * WC); a = PI if s > 0 else 0.0; n = 72; i0 = round(a / (2 * PI) * n) - 6
    T.add(f"stair well {'west' if s > 0 else 'east'}", tube([(Y0, WR + .68), (TT - .3, WR + .68)], [(i0, 13, f, f + 2.3) for f in F], ri=WR, n=n).part(at=[[r4(CX + c[0]), 0, r4(CZ + c[1]), 0]]), "the round wells of the two newel stairs, in opposite corners" if s > 0 else None)
    t = a + math.radians(12)
    T.add(f"newel stair {'west' if s > 0 else 'east'}", {"type": "spiral-stair", "radius": WR - .02, "newel": .2, "turn": 24, "steps": 120, "top": r4(F[4] - Y0), "soffit": .2, "landing": .85, "at": [[r4(CX + c[0]), Y0, r4(CZ + c[1]), r4(t)]]}, "a newel stair, 120 steps from the ground to the roof" if s > 0 else None)
# the turrets' heads: two over the stairs, two closed
for sx in (-1, 1):
    for sz in (-1, 1):
        x0, x1, z0, z1 = sorted((sx * (WC - 2.35), sx * E_))[0], sorted((sx * (WC - 2.35), sx * E_))[1], sorted((sz * (WC - 2.35), sz * E_))[0], sorted((sz * (WC - 2.35), sz * E_))[1]
        M = Mesh(); stair = sx == sz; well = [(sx * WC - 1.6, sz * WC - 1.6, sx * WC + 1.6, sz * WC + 1.6)] if stair else []
        wy = [(sx * WC - .5, min(sz * (WC - 2.4), sz * (WC - 1.5)), sx * WC + .5, max(sz * (WC - 2.4), sz * (WC - 1.5)))] if stair else []
        for a, b, h in ((F[4], F[4] + 2.2, well + wy), (F[4] + 2.2, TT - .3, well), (TT - .3, TT, [])):
            for a0, b0, a1, b1 in tiles(x0, z0, x1, z1, h): M.box((a0 + a1) / 2, (b0 + b1) / 2, a1 - a0, b1 - b0, a, b)
        nm = f"turret {'s' if sx > 0 else 'n'}{'w' if sz > 0 else 'e'}"
        T.add(nm, M.part(at=[[r4(CX), 0, r4(CZ), 0]])); T.battlement(f"{nm} parapet", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], TT, t=.4, breast=.5, h=.7, step=1.9, wide=1.0)
for k, (a, b) in enumerate((((-WC + 2.35, -B), (WC - 2.35, -B)), ((B, -WC + 2.35), (B, WC - 2.35)), ((WC - 2.35, B), (-WC + 2.35, B)), ((-B, WC - 2.35), (-B, -WC + 2.35)))):
    yaw = [0, Q, 0, Q][k]; cx, cz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; n = 7; L0 = math.dist(a, b); ix, iz = -cx / B * .35, -cz / B * .35
    T.add(f"roof parapet {k + 1}", {"type": "box", "width": r4(L0), "length": .7, "height": 1.05, "at": [[r4(CX + cx + ix), F[4], r4(CZ + cz + iz), yaw]]}); ux, uz = (b[0] - a[0]) / L0, (b[1] - a[1]) / L0
    T.add(f"roof merlons {k + 1}", {"type": "box", "width": 1.45, "length": .7, "height": .9, "at": [[r4(CX + a[0] + ux * L0 * (i + .5) / n + ix), F[4] + 1.05, r4(CZ + a[1] + uz * L0 * (i + .5) / n + iz), yaw] for i in range(n)]})
T.add("plinth", {"type": "sweep", "sharp": True, "path": [[r4(CX + x), 0, r4(CZ + z)] for x, z in ((-E_, E_), (E_, E_), (E_, -E_), (-5.0, -E_))], "profile": [[-.95, 0], [.7, 0], [.5, .6], [.05, 1.3], [-.95, 1.75]]}, "its sloping foot")
# the windows at the embrasures' outer ends, the doors of the stairs
def light(nm, k, half, y, h, ops, us, skip=()):
    for s in range(4):
        for u in us:
            if (s, u) in skip: continue
            d = B - .45; a, b = {0: ((d, u + half), (d, u - half)), 1: ((u - half, d), (u + half, d)), 2: ((-d, u - half), (-d, u + half)), 3: ((u + half, -d), (u - half, -d))}[s]
            T.wall(f"{nm} {k}{s}{'ab'[u > 0]}", a, b, .7, y, y + h, ops, role="dressed")
light("storey light", 0, .55, F[0], 3.5, [loop(0, 1.6, 1.3, .2)], S1, NO[0])
for k in (1, 2): light("window", k, .8, F[k], 3.5, [op(0, .95, 1.0, 2.55, ROUND, glass=True)], S1, NO[k])
# the floors
for k in (1, 2):
    for nm, r in (("north", (-I, -I, -SP, I)), ("south", (SP, -I, I, I))): T.floor(f"{'first' if k == 1 else 'second'} floor {nm}", r, F[k], .4, role="boards", about="the floors, oak on great beams" if (k, nm) == (1, "north") else None)
T.add("floor beams", {"type": "box", "width": r4(I - SP + .3), "length": .4, "height": .42, "at": [[r4(CX + s * (I + SP) / 2), r4(F[k] - .8), r4(CZ + z), 0] for k in (1, 2) for s in (-1, 1) for z in (-6, -3, 0, 3, 6)]}, None, "timber")

# ------------------------------------------------------------------------------------------------ THE FOREBUILDING: in at its foot, round the corner, up to the second floor
X0, Z0, Z1, X1, t = -20.4, -22.4, 13.0, -5.0, 1.4
rs = (F[2] - Y0) / 60; n1 = 24; YL = r4(Y0 + rs * n1); ZT = Z0 + t; XL = X0 + t
fw1 = -E_ - ZT - .05; fw2 = -E_ - XL - .05
zc, xc = (ZT - E_) / 2, (XL - E_) / 2
T.wall("forebuilding entrance", (X1 - .5, Z0), (X1 - .5, -E_), 1.0, 0, 6.6, [op(.2, 2.0, Y0, 2.6, ROUND, glass=False)], "THE FOREBUILDING's entrance, at the foot of the great stair")
T.door((X1 - .5, Z0), (X1 - .5, -E_), .2, Y0, 2.0, 3.6, "romanesque", 2)
T.mass("forebuilding foot", [(X0, Z0), (X1 - 1.0, Z0), (X1 - 1.0, -E_), (X0, -E_)], 0, Y0, role="stone", walked=True)
T.mass("forebuilding south wall", [(X0, Z0), (X1 - 1.0, Z0), (X1 - 1.0, ZT), (X0, ZT)], Y0, 9.4)
T.mass("forebuilding outer wall", [(X0, ZT), (XL, ZT), (XL, Z1), (X0, Z1)], 0, F[2] + 3.6, "its outer wall")
x1 = X1 - 1.9
top1 = T.flight("great stair lower", (x1, zc), (x1 - 9, zc), r4(fw1), Y0, YL, run=.29, about="THE GREAT STAIR, sixty steps under fire from the walls over it")
T.mass("stair corner", [(XL, ZT), (top1[0], ZT), (top1[0], -E_), (XL, -E_)], Y0, YL, "the landing at the corner, a chapel under it", walked=True)
zs = -E_ + .3
T.mass("stair corner edge", [(XL, -E_), (-E_, -E_), (-E_, zs), (XL, zs)], 0, YL, walked=True)
top2 = T.flight("great stair upper", (xc, zs), (xc, zs + 9), r4(fw2), YL, F[2], run=.29, ground=-YL)
ZC = 3.2
T.mass("great landing", [(XL, top2[1]), (-E_, top2[1]), (-E_, Z1 - t), (XL, Z1 - t)], 0, F[2], "the landing before the great door, once a drawbridge over a pit", walked=True)
T.mass("great landing sill", [(-E_, -4.6), (-B, -4.6), (-B, 9.9), (-E_, 9.9)], 0, F[2], walked=True)
T.mass("forebuilding inner wall", [(-E_, -9.9), (-B, -9.9), (-B, -4.6), (-E_, -4.6)], 0, F[2] + 1.0)
T.wall("chapel front", (XL, ZC), (-B, ZC), .7, F[2], F[2] + 3.6, [op(0, 1.2, 0, 1.9, ROUND, glass=False)], "THE CHAPEL of Saint Thomas at the stair's head")
T.door((XL, ZC), (-B, ZC), 0, F[2], 1.2, 2.5, "romanesque")
T.mass("chapel end", [(X0, Z1 - t), (-E_, Z1 - t), (-E_, Z1), (X0, Z1)], 0, F[2] + 3.6)
T.mass("chapel altar", [(XL + 1, Z1 - t - 1.2), (-E_ - .9, Z1 - t - 1.2), (-E_ - .9, Z1 - t - .4), (XL + 1, Z1 - t - .4)], F[2], F[2] + 1.0, role="dressed")
T.mass("chapel roof", [(X0, ZC - .35), (-E_, ZC - .35), (-E_, Z1), (X0, Z1)], F[2] + 3.6, F[2] + 4.0, role="lead"); T.mass("chapel roof edge", [(-E_, ZC - .35), (-B, ZC - .35), (-B, 9.9), (-E_, 9.9)], F[2] + 3.6, F[2] + 4.0, role="lead")
T.battlement("chapel parapet", [(-E_, Z1), (X0, Z1), (X0, ZC - .35)], F[2] + 4.0, closed=False); T.battlement("outer wall parapet", [(X0, ZC - .4), (X0, Z0)], F[2] + 3.6, closed=False, breast=.6)
T.battlement("south wall parapet", [(XL, Z0), (X1 - 1.0, Z0)], 9.4, closed=False, breast=.6)
T.wall("great door", (-B + .5, -3.3), (-B + .5, -1.7), 1.0, F[2], F[2] + 3.5, [op(0, 1.4, 0, 2.3, ROUND, glass=False)], "the GREAT DOOR, on the second floor", "dressed")
T.door((-B + .5, -3.3), (-B + .5, -1.7), 0, F[2], 1.4, 3.0, "romanesque")

# ------------------------------------------------------------------------------------------------ what is in the rooms: the king's, as he kept them here for the great who came to Canterbury
K2 = F[2]; it = lambda nm, p, *at: T.D.add(nm, {"type": "item", "item": p, "at": [[r4(CX + x), r4(y), r4(CZ + z), r4(w)] for x, z, y, w in at]})
T.mass("dais", [(-6.3, 5.0), (-2.6, 5.0), (-2.6, 7.8), (-6.3, 7.8)], K2, K2 + .25, "the king's dais in the great hall", "timber", walked=True)
it("throne", "items/furniture/gothic-chair", (-4.45, 7.0, K2 + .25, PI)); it("hall tables", "items/furniture/trestle-table", (-6.4, 1.4, K2, Q), (-2.4, 1.4, K2, Q)); it("hall benches", "items/furniture/bench", (-7.2, 1.4, K2, Q), (-1.6, 1.4, K2, Q))
it("king's bed", "items/furniture/four-poster", (5.6, -1.0, K2, -Q)); it("king's chests", "items/furniture/gothic-chest", (7.3, 2.6, K2, -Q), (2.0, -7.3, K2, 0))
it("guests' tables", "items/furniture/trestle-table", (-4.4, 0, F[1], Q)); it("guests' benches", "items/furniture/bench", (-5.3, 0, F[1], Q), (-3.5, 0, F[1], Q)); it("guests' bed", "items/furniture/four-poster", (5.6, -1.0, F[1], -Q))
it("store barrels", "items/furniture/barrel", *[(-7.3, -2.5 + .8 * k, Y0, 0) for k in range(6)]); it("kitchen table", "items/furniture/kitchen-table", (4.4, 0, Y0, Q)); it("cauldron", "items/tableware/cauldron", (7.0, 0, Y0, 0))

R = K.roles; RAG = ["#a39c8a", "#8c8574", "#b6af9c", "#6f6959"]; CAEN = ["#d8cba8", "#c8ba95", "#e4d9bb", "#a59872"]
D.first(["ward"])
K.write(NAME, "Dover Castle: the Great Tower", era="1180 - 1189", region="England", railing={"type": "iron", "height": .95},
        about=("DOVER CASTLE'S GREAT TOWER IN ITS INNER BAILEY (Kent; built for Henry II by Maurice the engineer in the 1180s), the greatest and last of England's square stone keeps, over the shortest way across the Channel. The tower is 98 feet square and 83 high, its walls up to 21 feet thick; "
               "three storeys each of two rooms, the king's on the second with a gallery in the thickness of the wall over them. The great stair climbs round two of its sides inside the forebuilding to a door on the second floor, past the chapel of Saint Thomas; two newel stairs in opposite corners run from the ground to the roof. "
               "Round it the bailey's wall with fourteen square towers and two twin-towered gates, its walk reached by the towers' stairs. Left out: the barbicans, the later houses in the court, the outer bailey. Floors' heights, windows and furnishing are estimated. Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/dover.py, on curtain.py and castlekit.py)"),
        finish_about="Kentish ragstone, grey, with yellow Caen stone at the windows; oak floors, lead roofs.", stone={"color": "#a39c8a", "accent": "#8c8574", "pat": "rubble"},
        rules=[{"parts": ["ward"], "surface": "floor", "pattern": "stone/sand", "palette": "gravel"}, {"parts": R.get("lead", []), "surface": "floor", "color": "#7d858b", "accent": "#6a7177", "pat": "plaster"},
               {"parts": R.get("timber", []) + R.get("boards", []), "pattern": "timber/boards", "palette": "oak"}, {"parts": R["dressed"], "pattern": "stone/ashlar fine", "palette": CAEN, "moss": False},
               {"parts": ["great tower"], "surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey"}, {"parts": ["great tower", "stair well west", "stair well east"], "side": "in", "surface": "wall", "pattern": "stone/plaster", "palette": "plaster-white", "moss": False}, {"pattern": "stone/rubble", "palette": RAG, "moss": True}])
