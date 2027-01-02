#!/usr/bin/env python3
"""MOHENJO-DARO (Sindh, about 2500 BC): the Great Bath and a quarter of the lower town: assets/architecture/mohenjo-daro.json.

MEASURED (the excavation reports): the tank 11.88 by 7.01 m and 2.43 deep, a stair at its north and its south end, its court with the brick piers round it, rooms on
three sides, one of them with the well, the building about 55 by 33 m; the street 9 to 10 m wide, lanes of 2 to 3, the drains in them some 30 cm wide
and half a metre deep under loose bricks and slabs, chutes from the houses, a cesspit where they join; the houses blind to the street, entered from the lane, round a
court, with a bathing floor and often a well. ESTIMATED: heights, upper storeys, roofs, the drawing together of the two (the Bath lies on the western
mound, some 200 m from the houses). EASED: doorways 1 m wide and more.

x east, z south, metres.
    python3 code/tools/archgen/mohenjo_daro.py
"""
import math
from ancient import Blockwork, PI, Place, Q, cells
from kit import Doc, r4
from meshkit import Mesh, Solid

K = Place(Doc())
K.paint("bitumen", "#3b322b", "#2e2721"); K.paint("gypsum", "#cdbfa4", "#b9a98b")
ST = .06                                               # the streets' level
# ------------------------------------------------------------------------------------------------ THE GREAT BATH, on its terrace
BX0, BX1, BZ0, BZ1 = -62.0, -29.0, -27.5, 27.5; P = 2.5; CX, CZ = -45.5, 0.0; TW, TL, TD = 7.01, 11.88, 2.43
F = Solid(); F.add(BX0 - 2, BX1 + 2, BZ0 - 2, BZ1 + 2, -.4, P); F.cut(CX - TW / 2, CX + TW / 2, CZ - TL / 2, CZ + TL / 2, P - TD, P + 1)
F.cut(CX - TW / 2 - .0, CX - TW / 2 + .3, CZ + TL / 2 - .05, CZ + TL / 2 + .4, P - TD, P - TD + .35)                                      # (the outlet in the corner)
K.add("bath terrace", F.part(walked=True), "the terrace of brick the bath is built into", "paving")
K.flight("terrace steps", (CX, BZ1 + 2 + 13 * .32), (CX, 0), 5, 0, P, run=.32, rise=.2, role="brick")
for s, nm in ((-1, "north"), (1, "south")):
    K.flight(f"tank steps {nm}", (CX, CZ + s * (TL / 2 - 11 * .25 - .02)), (CX, CZ + s * TL), 2.9, P - TD + .01, P, run=.25, rise=.222, role="gypsum", railing=False, about="THE GREAT BATH: a tank of brick set on edge in gypsum, made tight with bitumen, a stair at either end" if s < 0 else None)
    for q in (-1, 1): K.blocks(f"tank ledge {nm} {1 if q < 0 else 2}", (TW - 2.9) / 2 - .04, .8, .4, [(CX + q * ((TW + 2.9) / 4), P - TD, CZ + s * (TL / 2 - .42))], role="gypsum")
K.D.add("bath water", {"type": "marker", "role": "flow", "at": [[CX, r4(P - 1.25), CZ, 0]], "data": {"kind": "sheet", "r": r4(TW / 2), "h": r4(TL / 2)}})
H = P + 3.6; S = Blockwork(); t = 1.2
ox0, ox1, oz0, oz1 = BX0 + .8, BX1 - .8, BZ0 + .8, BZ1 - .8; ix0, ix1, iz0, iz1 = -55.6, -35.4, -14.2, 13.2   # the walls' middle lines: outside, and round the court
for a, b in (((ox0, oz0), (ox1, oz0)), ((ox1, oz0), (ox1, oz1)), ((ox0, oz1), (ox1, oz1)), ((ox0, oz0), (ox0, oz1))): S.line(a, b, 1.6, P, H + .6)
for a, b in (((ix0, iz0), (ix1, iz0)), ((ix0, iz1), (ix1, iz1)), ((ix0, oz0 + .8), (ix0, oz1 - .8)), ((ix1, oz0 + .8), (ix1, oz1 - .8)), ((ix0 + .6, 20.0), (ix1 - .6, 20.0))): S.line(a, b, t if a[1] != 20 else .9, P, H)
for z in (-9.4, -4.4, .6, 5.6): S.line((ix1 + .6, z), (ox1 - .8, z), .7, P, H)                                       # the eastern rooms
S.line((CX, iz0 - .6), (CX, oz0 + .8), .9, P, H)
for x, z, al in ((CX - 4, oz1, "x"), (CX + 4, oz1, "x"), (CX - 4, 20.0, "x"), (CX + 4, 20.0, "x"), (CX - 5.5, iz1, "x"), (CX, iz1, "x"), (CX + 5.5, iz1, "x"), (CX - 5, iz0, "x"), (CX + 5, iz0, "x"), (ix0, -6, "z"), (ix0, 6, "z"), (ix0, 23.0, "z"), (ix1, 23.0, "z"), (ix1, 17, "z"), (ox1, -19, "z"), (ix1, -20, "z"), (ix0, -20, "z")): S.way(x, z, 1.5, P, P + 2.3, al, 1.2)
for z in (-12, -7, -2, 3, 9): S.way(ix1, z, 1.3, P, P + 2.2, "z")
pr = [(CX + sx * 6.1, z) for sx in (-1, 1) for z in [-9.3 + 3.1 * i for i in range(7)]] + [(CX + x, s * 9.3) for s in (-1, 1) for x in (-3.05, 0, 3.05)]
for x, z in pr: S.add(x - .55, x + .55, z - .45, z + .45, P, H - .5)
for s in (-1, 1): S.add(CX + s * 6.1 - .5, CX + s * 6.1 + .5, -9.7, 9.7, H - .5, H)
for s in (-1, 1): S.add(CX - 5.6, CX + 5.6, s * 9.3 - .4, s * 9.3 + .4, H - .5, H)
K.add("bath walls", S.part(), "its walls and the piers round the court, of fired brick", "brick")
R = Solid(); R.add(ox0 + .8, ox1 - .8, oz0 + .8, oz1 - .8, H, H + .35); R.cut(CX - 5.6, CX + 5.6, -8.9, 8.9, H - 1, H + 1)
K.add("bath roofs", R.part(), "flat roofs of beams, reeds and mud over the walks and the rooms", "mud")
K.rounds("bath well", 1.15, .75, [(-33.0, P, -1.9)], "the well that filled it, in the room beside it", "brick", sides=18); K.rounds("bath well water", .8, .02, [(-33.0, P + .75, -1.9)], role="water", sides=18)
for nm, r in (("bath walk", (ix0 + .6, iz0 + .6, CX - 5.6, iz1 - .6)), ("bath walk 2", (CX + 5.6, iz0 + .6, ix1 - .6, iz1 - .6)), ("bath walk 3", (CX - 5.6, iz0 + .6, CX + 5.6, -8.9)), ("bath walk 4", (CX - 5.6, 8.9, CX + 5.6, iz1 - .6)), ("bath east rooms", (ix1 + .6, iz0, ox1 - .8, iz1)),
              ("bath south hall", (ix0 + .6, iz1 + .6, ix1 - .6, oz1 - .8)), ("bath north hall", (ix0 + .6, oz0 + .8, ix1 - .6, iz0 - .6)), ("bath west gallery", (ox0 + .8, oz0 + .8, ix0 - .6, oz1 - .8))): K.room(nm, r, P, H - P)
K.spots("bathers", (CX - 2.6, P - TD, CZ, Q), (CX + 4.6, P, CZ + 3, -Q), pose="stand")

# ------------------------------------------------------------------------------------------------ THE QUARTER: the street, the lanes, the drains
X0, X1, Z0, Z1 = -24.0, 47.0, -33.5, 34.4; SX0, SX1 = -15.0, -5.6; L1, L2 = -11.0, 11.9                       # the street; the two lanes' middles (they run east)
DW = .36; DX = SX1 - 1.6
drains = [(DX - DW / 2, Z0 + .6, DX + DW / 2, Z1 - .6)] + [(DX + DW / 2, z - DW / 2, X1 - 1, z + DW / 2) for z in (L1, L2)]
pits = [(DX - .75, z - .75, DX + .75, z + .75) for z in (L1, L2)]
K.ground("streets", (X0, Z0, X1, Z1), "the street and the lanes, trodden earth and potsherds", "earth", top=ST, holes=[(a - .24, b - .24, c + .24, d + .24) for a, b, c, d in drains + pits], cut=30)
D_ = Solid()
for a, b, c, d in drains + pits: D_.add(a - .24, c + .24, b - .24, d + .24, -1.0, ST + .01)
for a, b, c, d in drains: D_.cut(a, c, b, d, -.55, 1)
for a, b, c, d in pits: D_.cut(a, c, b, d, -.9, 1)
K.add("drains", D_.part(walked=True), "THE DRAINS: channels of brick down every street and lane", "brick")
lid = [[], []]
def cover(x, z, along, k): lid[k % 2].append((x, ST + .005, z, (0 if along == "z" else Q) + .03 * math.sin(k * 5.1)))
k = 0
for z in [Z0 + .9 + .44 * i for i in range(int((Z1 - Z0 - 1.6) / .44))]:
    k += 1
    if min(abs(z - l) for l in (L1, L2)) > 1.0 and not 1.0 < z < 5.5 and not -24 < z < -21: cover(DX, z, "z", k)
for l in (L1, L2):
    for x in [DX + 1.25 + .44 * i for i in range(int((X1 - 1.4 - DX - 1.2) / .44))]:
        k += 1
        if not 12 < x < 15.5: cover(x, l, "x", k)
for i, at in enumerate(lid): K.blocks(f"drain covers {i + 1}", .74 + .06 * i, .41, .09 + .012 * i, at, "their covers, flat bricks and slabs, lifted to clean them out; a stretch lies open" if not i else None, "covers", walked=True)
K.blocks("pit covers", 2.1, .5, .11, [(DX, ST + .005, l + o) for l in (L1, L2) for o in (-.85, -.28)], "the cesspits where drains join, half covered", "timber", walked=True)

# ------------------------------------------------------------------------------------------------ THE HOUSES
def home(nm, x0, z0, w, d, up, about=None, door="lane south", well=False, flip=False):
    """a house of nine: the court in the middle, its entrance from the lane on its north or south"""
    a, b = w * .33, w * .68; c, e = d * .31, d * .68
    fx = (lambda u: x0 + w - u) if flip else (lambda u: x0 + u); south = door == "lane south"; fz = (lambda v: z0 + v) if south else (lambda v: z0 + d - v)
    xs, zs = sorted(fx(u) for u in (0, a, b, w)), sorted(fz(v) for v in (0, c, e, d)); G, U = 3.3, 6.3
    T = [[[G, U] if (i, j) in up else [] if (i, j) == (1, 1) else [G] for i in range(3)] for j in range(3)]                       # (i, j) in the house's own frame: j 2 at its lane
    tops = [[T[j if south else 2 - j][i if not flip else 2 - i] for i in range(3)] for j in range(3)]
    m = lambda p, q: (p + q) / 2; W = 1.05; ways = []
    for u, v, al in ((m(0, a) - .6, d, "x"), (a, m(e, d), "z"), (m(a, b) + .5, e, "x"), (b, m(c, e), "z"), (a, m(c, e) + .5, "z"), (m(a, b), c, "x"), (b, m(e, d), "z"), (a, m(0, c), "z"), (b, m(0, c), "z")):
        ways.append((fx(u), fz(v), W if al == "z" else 1.15, 0, 2.15, al))
    U_, V_ = (0, a, b, w), (0, c, e, d); mid = lambda L, i: m(L[i], L[i + 1])                      # (upstairs: a doorway wherever a room meets a room or a roof)
    ways += [(fx(U_[i + 1]), fz(mid(V_, j)), 1.0, G, 2.0, "z") for i in range(2) for j in range(3) if {(i, j), (i + 1, j)} & up and (1, 1) not in ((i, j), (i + 1, j))]
    ways += [(fx(mid(U_, i) + (.5 if i < 1 else -.5)), fz(V_[j + 1]), 1.0, G, 2.0, "x") for i in range(3) for j in range(2) if {(i, j), (i, j + 1)} & up and (1, 1) not in ((i, j), (i, j + 1))]
    lc = next(i for i in (2, 0) if (i, 0) in up and (i, 1) not in up or (i, 1) in up and i == 2); lv = 1 if (lc, 1) not in up else 2                 # the ladder to the highest roof, up that room's wall
    lx, lz = (a - .9 if lc == 0 else w - .95), V_[lv]; ways.append((fx(lx), fz(lz), 1.3, U, 1.5, "x"))
    wn = [(fx(u), fz(v), .55, G + 1.1, .7, al) for (u, v, al), cell in (((m(0, a), 0, "x"), (0, 0)), ((m(b, w), 0, "x"), (2, 0)), ((w, m(0, c), "z"), (2, 0))) if cell in up] + [(fx(w), fz(m(c, e)), .5, 2.1, .5, "z")]
    # the stair up to the roofs, in the room west of the court
    lo, hi = sorted((fx(.27), fx(1.62))); n = 15; zl = fz(e - .62); way = -1 if south else 1; zt = zl + way * n * .25
    sl = sorted((fz(e - 1.2), zt)); wells = [(0, lo - .02, sl[0], hi + .02, sl[1])]
    cells(K, nm, xs, zs, tops, .5, ST, ways, wn, wells, about=about)
    K.flight(f"{nm} stair", (m(lo, hi), zl), (m(lo, hi), zt + way * 9), hi - lo - .02, ST, ST + G, run=.25, rise=.22, role="brick", about="the stair up to the flat roofs, where one slept in the heat" if about else None)
    rs = math.ceil((U - G) / .235 - 1e-6); K.ladder(f"{nm} ladder", (fx(lx), fz(lz + .05 + rs * .22)), (fx(lx), fz(lz)), ST + G, ST + U, run=.22, rise=.235, w=.85)
    cx, cz = fx(m(a, b)), fz(m(c, e)); K.blocks(f"{nm} court", abs(xs[2] - xs[1]) - .5, abs(zs[2] - zs[1]) - .5, .07, [(cx, ST, cz)], role="paving", walked=True)
    bx, bz = fx(m(b, w)), fz(m(e, d)); ex = xs[3] if not flip else xs[0]; s = 1 if not flip else -1
    K.blocks(f"{nm} bathing floor", 1.5, 1.3, .14, [(ex - s * 1.02, ST, bz)], "the bathing floor, sloped to its drain in the corner" if about else None, "gypsum")
    zo = fz(d); so = 1 if south else -1; lane = L1 if min(abs(zo - L1), 9) < 3 else L2
    K.blocks(f"{nm} chute", .5, abs(lane - zo) - .25 - DW / 2 - .1, .1, [(ex - s * 1.0, ST, (zo + so * .25 + lane - so * (DW / 2 + .1)) / 2)], "its waste runs out under a cover to the drain in the lane" if about else None, "covers", walked=True)
    K.add(f"{nm} beams", {"type": "box", "width": .16, "length": .5, "height": .16, "at": [K.at(x, ST + G - .5, fz(d) + so * .32) for x in [xs[0] + .7 + .9 * i for i in range(int((w - 1) / .9))]]}, None, "timber")
    if well: wx, wz = fx(m(a, b)), fz(m(0, c)); K.rounds(f"{nm} well", .85, .7, [(wx, ST, wz)], "its own well, lined with wedge-shaped bricks", "brick", sides=16); K.rounds(f"{nm} well water", .55, .02, [(wx, ST + .7, wz)], role="water", sides=16)
    K.thing(f"{nm} jars", "items/tools/storage-jar", *[(fx(u), ST, fz(v)) for u, v in ((.8, .8), (1.5, .75), (w - .8, .8))]); K.thing(f"{nm} quern", "items/tools/quern", (cx - 1.0, ST + .07, cz + .9))
    K.thing(f"{nm} pots", "items/tableware/cooking-pot", (cx + 1.1, ST + .07, cz - .9), (fx(b + .8), ST, fz(c + .8))); K.thing(f"{nm} bed", "items/furniture/charpai", (fx(a * .5), ST, fz(c * .55), Q))
    return cx, cz


hx = SX1 + .25
home("house 1", hx, L1 + 1.5, 16.0, 20.0, {(0, 0), (1, 0), (2, 0), (2, 1)}, "A HOUSE of the lower town: blind walls to the street, its door on the lane, a bent way in, rooms round a court open to the sky", well=True)
home("house 2", hx + 16.5, L1 + 1.5, 14.0, 20.0, {(0, 0), (2, 0), (1, 0)}, flip=True)
home("house 3", hx + 31.0, L1 + 1.5, 14.5, 20.0, {(2, 0), (2, 1)}, well=True)
home("house 4", hx, Z0 + 1.0, 14.5, L1 - 1.5 - Z0 - 1.0, {(0, 0), (1, 0), (2, 0)})
home("house 5", hx + 15.0, Z0 + 1.0, 16.5, L1 - 1.5 - Z0 - 1.0, {(0, 0), (1, 0), (2, 0), (2, 1)}, flip=True, well=True)
home("house 6", hx + 32.0, Z0 + 1.0, 13.5, L1 - 1.5 - Z0 - 1.0, {(1, 0), (2, 0)})
home("house 7", hx, L2 + 1.5, 15.5, Z1 - 1.0 - L2 - 1.5, {(0, 0), (1, 0)}, door="lane north", well=True)
home("house 8", hx + 16.0, L2 + 1.5, 15.0, Z1 - 1.0 - L2 - 1.5, {(2, 0), (1, 0), (2, 1)}, door="lane north", flip=True)
home("house 9", hx + 31.5, L2 + 1.5, 14.0, Z1 - 1.0 - L2 - 1.5, {(1, 0), (2, 0)}, door="lane north")
K.rounds("street well", 1.1, .8, [(SX0 + 1.6, ST, -2)], "a well for all at the street's side", "brick", sides=20); K.rounds("street well water", .75, .02, [(SX0 + 1.6, ST + .8, -2)], role="water", sides=20)
K.spots("townspeople", (SX0 + 3.3, ST, -2, -Q), (-9.5, ST, 20, PI), (-11, ST, -20, 0), (20, ST, L1 + .7, Q), pose="stand")

BR = ["#c9ad8b", "#a8714e", "#96603f", "#b88260"]
K.write("mohenjo-daro", "Mohenjo-Daro: the Great Bath and a quarter", era="-2500 - -1900", region="Indus valley", railing={"type": "stone", "height": .5},
        about=("MOHENJO-DARO, one of the two great cities of the Indus civilisation, about 2500 BC: a town laid out square by square in fired brick, with no palace and no great temple that anyone has found, and with the first town drains. "
               "On its terrace stands the Great Bath, a tank of fine brickwork made tight with gypsum and bitumen, a stair at either end, in a court with piers round it, its own well beside it; below it a quarter of the lower town: the wide street, the lanes, nine houses round their courts, "
               "each with its bathing floor, several with a well, and the covered drains that carried the water off -- a stretch lies open. The writing of these people has never been read. Bath and houses are true to the excavated measures; they stand closer together than in truth, "
               "and roofs and upper storeys are estimated. (code/tools/archgen/mohenjo_daro.py)"),
        finish_about="Fired brick, four by two by one, roofs and inner walls of mud.", stone={"color": "#b0805c", "accent": "#9a6a49", "pat": "ashlar"},
        rules=K.rules({"side": "in", "surface": "wall", "pattern": "stone/plaster", "palette": "mud-plaster"}, ("water", "stone/plaster", ["#4c6a68", "#40605f", "#567573", "#38504f"]), ("timber", "timber/boards", "oak"), ("covers", "stone/brick", BR), ("paving", "stone/brick", BR),
                      ("earth", "stone/sand", ["#a68f6c", "#96805f", "#b59f7d", "#7e6a4d"]), ("roof", "stone/plaster", "mud-plaster"), ("mud", "stone/plaster", "mud-plaster"), {"surface": "floor", "pattern": "stone/plaster", "palette": "mud-plaster"}, {"pattern": "stone/brick", "palette": BR}))
