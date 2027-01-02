#!/usr/bin/env python3
"""A MOTTE-AND-BAILEY CASTLE, as the Normans threw them up by the hundred after 1066: assets/architecture/motte-and-bailey.json.

GENERIC: no one place, but the usual measures -- a motte 9 m high, 40 across its foot and 15 over its top, its own ditch; a bailey of some 60 by 50 m behind
a ditch, a bank and a palisade; all of earth and timber. After the Bayeux Tapestry's castles (the flying bridge up to the motte, the tower on its
top) and what excavation has found inside such baileys: a hall, a chapel, a kitchen standing apart for fear of fire, a stable, a smithy's lean-to, a well.

+z the gate. The bailey lies level with the country; the ditches are dug out of it.
    python3 code/tools/archgen/motte_bailey.py
"""
import math
from castlekit import Keep, Q, loop
from kit import Doc, FLAT, op, r4, tiles
from meshkit import Mesh
from monument import heightfield, lines

NAME = "motte-and-bailey"
D = Doc(); K = Keep(D)
T = "timber"
MX, BX, BA, BB = -37.0, 23.0, 32.0, 27.0             # the motte's middle, the bailey's, its half axes
TOPR, MH, FOOT, DD = 7.8, 9.0, 20.0, -2.2            # the motte's top, height and foot; the ditches' depth
BRX = 27.0                                           # the gate, a little east of the middle
ZG = BB * math.sqrt(1 - ((BRX - BX) / BA) ** 2)


def ramp(d, *pts):
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if d <= b: return u + (v - u) * max(0.0, d - a) / (b - a)
    return pts[-1][1]


def db(x, z):
    """how far outside the bailey's line (its palisade's foot)"""
    r = math.hypot(x - BX, z); q = math.hypot((x - BX) / BA, z / BB); return r * (1 - 1 / q) if q > .05 else -BB


def land(x, z):
    r, d = math.hypot(x - MX, z), db(x, z)
    motte = ramp(r, (TOPR, MH), (FOOT, 0), (22.4, DD)) if r < 22.4 else DD
    bank = ramp(d, (-6.4, .03), (-3.2, 2.8), (-.9, 2.8), (2.2, 0), (4.0, DD)) if d < 4 else DD
    if z > 0 and d > -7: g = min(1, max(0, (abs(x - BRX) - 2.5) / 2.0)); bank = bank * g if bank > 0 else bank      # (the gate's gap)
    outer = min(ramp(r, (23.6, DD), (27.5, 0)), ramp(d, (5.0, DD), (8.6, 0)))
    return max(motte, bank, outer)


XS, ZS = lines(-66.5, 66.5, 1.05, BRX - 4.5, BRX - 2.5, BRX + 2.5, BRX + 4.5), lines(-37.8, 37.8, 1.05)
yard = lambda x, z: db(x, z) < -6.6 or (abs(x - BRX) < 2.5 and 0 < z < ZG + .3)
K.add("grass", heightfield(XS, ZS, land, yard), "THE MOTTE, its turfed mound 9 m high, and the bailey's bank, with the ditches their earth came out of", "grass")
K.add("yard", heightfield(XS, ZS, land, lambda x, z: not yard(x, z)), "the bailey's trodden yard", "earth")


# ------------------------------------------------------------------------------------------------ the palisades
def palisade(name, pts, h, about=None):
    """split trunks set close along a line, sharpened; gaps where the line is broken into several"""
    at = []
    for line in pts:
        for i, (x, z) in enumerate(line): y = land(x, z) - .6; at.append([r4(x), r4(y if abs(y) > .16 else -.17), r4(z), r4(i * 2.4 % 6.28)])
    post = Mesh().lathe([(.165, 0), (.155, h + .35), (0, h + .68)], 7)
    K.add(name, post.part(at=at), about, T)


def oval(d, a0, a1, step=.33, c=(BX, 0), ab=(BA, BB)):
    out, a = [], a0
    while a < a1: x, z = (ab[0] + d) * math.sin(a), (ab[1] + d) * math.cos(a); out.append((c[0] + x, c[1] + z)); a += step / math.hypot((ab[0] + d) * math.cos(a), (ab[1] + d) * math.sin(a))
    return out


ag = lambda x: math.asin((x - BX) / BA)
WG = 1.55                                            # the flying bridge's gap in the bailey's palisade, half
PD = -1.5
palisade("palisade", [oval(PD, ag(BRX + 2.95), 1.5 * math.pi - WG / BB), oval(PD, 1.5 * math.pi + WG / BB, 2 * math.pi + ag(BRX - 2.95))], 1.75, "THE PALISADE on the bank, oak trunks set in the earth, breast high to the walk behind them and five metres over the ditch")
palisade("motte palisade", [oval(0, .5 * math.pi + 1.35 / 7.2, 2.5 * math.pi - 1.35 / 7.2, c=(MX, 0), ab=(7.2, 7.2))], 1.75, "the palisade round the motte's top")

# ------------------------------------------------------------------------------------------------ the gate
GX, GZ, GW, GD, UP = BRX, ZG - 2.3, 5.2, 4.6, 3.0
post = lambda name, pts, w, y0, y1, about=None: K.add(name, {"type": "box", "width": w, "length": w, "height": r4(y1 - y0), "at": [[r4(x), r4(y0), r4(z), 0] for x, z in pts]}, about, T)
cor = [(GX + s * (GW / 2 - .2), GZ + q * (GD / 2 - .2)) for s in (-1, 1) for q in (-1, 1)]
post("gate posts", cor, .4, -.5, 5.35, "THE GATE TOWER, a fighting platform over the way in")
za, zb = GZ - GD / 2 + .4, GZ + GD / 2 - .4
K.wall("gate front", (GX - GW / 2 + .4, zb + .2), (GX + GW / 2 - .4, zb + .2), .22, 0, UP - .3, [op(0, 2.9, 0, 2.6, FLAT, glass=False)], role=T)
K.door((GX - GW / 2 + .4, zb + .2), (GX + GW / 2 - .4, zb + .2), 0, 0, 2.9, 2.6, "tower", 2)
for s in (-1, 1): K.wall(f"gate side {s}", (GX + s * (GW / 2 - .2), za), (GX + s * (GW / 2 - .2), zb), .22, -.4, UP - .3, role=T)
K.mass("gate deck", [(GX - GW / 2 - 2.6, GZ - GD / 2 + .1), (GX + GW / 2 + 2.6, GZ - GD / 2 + .1), (GX + GW / 2 + 2.6, GZ + .55), (GX + GW / 2, GZ + .55), (GX + GW / 2, GZ + GD / 2 + .15), (GX - GW / 2, GZ + GD / 2 + .15), (GX - GW / 2, GZ + .55), (GX - GW / 2 - 2.6, GZ + .55)], UP - .3, UP, "its floor, planked across to the walks on the bank either side", T, walked=True)
K.battlement("gate breastwork", [(GX - GW / 2, GZ + GD / 2), (GX + GW / 2, GZ + GD / 2)], UP, t=.14, breast=1.0, h=.75, step=1.3, wide=.75, closed=False)
for s in (-1, 1): K.add(f"gate breastwork side {s}", {"type": "box", "width": .14, "length": 1.5, "height": 1.0, "at": [[r4(GX + s * (GW / 2 - .07)), UP, r4(GZ + GD / 2 - .95), 0]]}, None, T)
K.add("gate roof", {"type": "roof", "form": "hip", "width": GW, "length": GD, "pitch": 42, "overhang": .35, "at": [[GX, 5.35, r4(GZ), 0]]}, "its shingled roof", "shingle")
K.bridge("gate bridge", (GX, ZG + 9.6), (GX, ZG - .2), 2.8, .1, DD, 2, "the bridge over the ditch, easily thrown down", t=.3)
for s in (-1, 1):
    x = GX + s * 7.5; zc = BB * math.sqrt(1 - ((x - BX) / BA) ** 2) - 3.0
    K.flight(f"bank steps {'east' if s > 0 else 'west'}", (x, zc - 3.9), (x, zc + 2), 1.3, .02, 2.82, run=.26, landing=.9, role=T, about="logs laid as steps up to the walk" if s < 0 else None)

# ------------------------------------------------------------------------------------------------ the flying bridge, up to the motte
n, run, w = 25, .56, 1.9; rise = (MH + .12) / (2 * n); x0 = MX + TOPR + 1.0 + 2 * n * run + 1.6; ym = rise * n; xl = x0 - n * run
K.flight("flying bridge lower", (x0, 0), (x0 - 9, 0), w, .0, ym, run=run, role=T, soffit=.3, landing=1.6, about="THE FLYING BRIDGE from the bailey over both ditches to the motte's top, as the Bayeux Tapestry draws it")
K.flight("flying bridge upper", (xl - 1.6, 0), (xl - 9, 0), w, ym, MH + .12, run=run, role=T, soffit=.3, landing=1.6)
legs, caps = [], []
for k in range(1, 9):
    x = x0 - k * (x0 - MX - TOPR - 1.5) / 9; y = (x0 - x) / run * rise if x > xl else ym if x > xl - 1.6 else ym + (xl - 1.6 - x) / run * rise
    y -= .52
    for s in (-1, 1): g = min(land(x, s * .75), y) - .5; K.add(f"bridge leg {k} {s}", {"type": "box", "width": .28, "length": .28, "height": r4(y - g), "at": [[r4(x), r4(g), s * .75, 0]]}, None, T)
    caps.append([r4(x), r4(y - .02), 0, 0])
K.add("bridge bearers", {"type": "box", "width": .28, "length": w, "height": .24, "at": caps}, None, T)

# ------------------------------------------------------------------------------------------------ the tower on the motte
S0, W, TW = MH, 6.6, .24; F1, F2 = S0 + 3.3, S0 + 6.4; h = W / 2
K.mass("tower sill", [(MX - h - .15, -h - .15), (MX + h + .15, -h - .15), (MX + h + .15, h + .15), (MX - h - .15, h + .15)], S0 - .5, S0 + .12, "THE TOWER on the motte, the lord's last refuge: a store below, his chamber over it, the look-out on top", T, walked=True)
post("tower posts", [(MX + s * (h - .2), q * (h - .2)) for s in (-1, 1) for q in (-1, 1)], .42, S0 + .12, F2 - .02)
c = h - .41
for nm, y0, y1, ops in (("lower", S0 + .12, F1 - .25, None), ("upper", F1, F2 - .25, 1)):
    for side, (a, b) in {"south": ((-c, h - .2), (c, h - .2)), "east": ((h - .2, c), (h - .2, -c)), "north": ((c, -h + .2), (-c, -h + .2)), "west": ((-h + .2, -c), (-h + .2, c))}.items():
        o = ([op(-.1 if side == "east" else 0, 1.1, 0, 2.1, FLAT, glass=False)] if side == "east" else [loop(0, 1.3, .8)] if side != "west" else []) if not ops else [op(s * 1.3, .55, 1.0, 1.9, FLAT, glass=False) for s in (-1, 1)]
        K.wall(f"tower {nm} {side}", (MX + a[0], a[1]), (MX + b[0], b[1]), TW, y0, y1, o, role=T)
K.door((MX + h - .2, c), (MX + h - .2, -c), -.1, S0 + .12, 1.1, 2.1)
inr = h - .33
A_ = (MX - inr, -2.05, MX - inr + 1.2, 2.05); B_ = (MX + inr - 1.2, -2.05, MX + inr, 2.05)
K.floor("tower floor", (MX - h + .02, -h + .02, MX + h - .02, h - .02), F1, .25, [A_], T); K.floor("tower deck", (MX - h - .25, -h - .25, MX + h + .25, h + .25), F2, .25, [B_], T)
ra, rb = F1 - S0 - .12, F2 - F1
K.flight("tower stair", (MX - inr + .6, 2.05), (MX - inr + .6, -3), 1.17, S0 + .12, F1, run=.255, rise=.2, role=T, soffit=.16); K.flight("tower stair upper", (MX + inr - .6, -2.05), (MX + inr - .6, 3), 1.17, F1, F2, run=.255, rise=.2, role=T, soffit=.16)
K.battlement("tower breastwork", [(MX - h - .25, -h - .25), (MX + h + .25, -h - .25), (MX + h + .25, h + .25), (MX - h - .25, h + .25)], F2, t=.16, breast=1.05, h=.8, step=1.5, wide=.85)


# ------------------------------------------------------------------------------------------------ what stands in the bailey
def house(nm, c, L, W, yaw, eave, pitch, doors, windows, about, hearth=True):
    """a timber house of posts and boards under thatch, L long along its own x: `doors` [(side, at, w, h)], `windows` [(side, at)]; side 0 its front (+z), 1 its back, 2, 3 its ends"""
    cs, sn = math.cos(yaw), math.sin(yaw); g = lambda u, v: (c[0] + u * cs + v * sn, c[1] - u * sn + v * cs)
    a, b = L / 2, W / 2; lines_ = [((-a, b), (a, b)), ((a, -b), (-a, -b)), ((a, b - .1), (a, -b + .1)), ((-a, -b + .1), (-a, b - .1))]
    K.mass(f"{nm} floor", [g(-a + .1, -b + .1), g(a - .1, -b + .1), g(a - .1, b - .1), g(-a + .1, b - .1)], 0, .08, role="earth", walked=True)
    for i, (p, q) in enumerate(lines_):
        ops = [op(at, w, 0, h_, FLAT, glass=False) for s, at, w, h_ in doors if s == i] + [op(at, .6, 1.3, 2.0, FLAT, glass=False) for s, at in windows if s == i]
        K.wall(f"{nm} wall {i + 1}", g(*p), g(*q), .2, 0, eave, ops, about if not i else None, T)
        for s, at, w, h_ in doors:
            if s == i: K.door(g(*p), g(*q), at, 0, w, h_)
    k = max(2, round(L / 2.6)); free = lambda u, s: all(abs(s * u - at) > w / 2 + .2 for i, at, w, _ in [*doors, *((i, at, .6, 0) for i, at in windows)] if i == (s < 0))
    ps = [(-a + 2 * a * i / k, s * (b + .1)) for i in range(k + 1) for s in (-1, 1) if i in (0, k) or free(-a + 2 * a * i / k, s)]
    K.add(f"{nm} posts", {"type": "box", "width": .26, "length": .26, "height": r4(eave - .05), "at": [[r4(g(*p)[0]), -.3, r4(g(*p)[1]), r4(yaw)] for p in ps]}, None, T)
    K.gable(f"{nm} roof", g(-a - .1, 0), g(a + .1, 0), W + .2, eave, pitch, role="thatch", over=.45, shell=.32)
    if hearth:
        x, z = g(*hearth) if isinstance(hearth, tuple) else g(0, 0)
        K.add(f"{nm} hearth", {"type": "box", "width": 1.7, "length": 1.3, "height": .16, "at": [[r4(x), .08, r4(z), r4(yaw)]]}, None, "rubble")
    return g


hx, hz = 30.5, -12.5
g = house("hall", (hx, hz), 17.0, 7.4, 0.0, 3.0, 48, [(0, -5.6, 1.4, 2.2), (2, 0, 1.0, 2.0)], [(0, -2.5), (0, 1.0), (0, 4.5), (1, -4), (1, 0), (1, 4)], "THE HALL, where the household ate and most of it slept", (.5, 0))
K.item("hall tables", "items/furniture/trestle-table", *[(*g(u, v), .08, 0) for u, v in ((-2.6, -2.1), (3.4, -2.1), (3.4, 2.0))]); K.item("hall benches", "items/furniture/bench", *[(*g(u, v), .08, 0) for u, v in ((-2.6, -2.95), (3.4, -2.95), (3.4, 2.85))])
K.item("lord's chair", "items/furniture/gothic-chair", (*g(6.9, 0), .08, Q)); K.item("hall chest", "items/furniture/gothic-chest", (*g(7.6, 2.6), .08, Q))
g = house("chapel", (8.0, 11.5), 9.0, 5.0, -.12, 2.8, 52, [(3, 0, 1.0, 2.0)], [(0, -1), (0, 2), (1, -2), (1, 1)], "THE CHAPEL, its altar to the east", False)
K.mass("altar", [g(3.3, -.7), g(3.9, -.7), g(3.9, .7), g(3.3, .7)], .08, 1.05, role="rubble")
g = house("kitchen", (13.5, -14.5), 6.0, 5.2, .1, 2.7, 50, [(0, 0, 1.2, 2.0)], [(2, 0), (3, 0)], "THE KITCHEN, apart from the hall for fear of fire")
K.item("kitchen cauldron", "items/tableware/cauldron", (*g(0, 0), .24, 0)); K.item("kitchen table", "items/furniture/kitchen-table", (*g(1.7, -1.5), .08, 0)); K.item("kitchen barrels", "items/furniture/barrel", *[(*g(-2.2, v), .08, 0) for v in (-1.7, -.9)])
g = house("stable", (42.0, 5.5), 11.0, 5.0, Q - .1, 2.7, 46, [(1, -2.4, 1.7, 2.2), (1, 2.4, 1.7, 2.2)], [(0, -3), (0, 0), (0, 3)], "THE STABLE, for the horses that made the castle's garrison feared", False)
for k, u in enumerate((-3.6, 0.0, 3.6)): a, b = g(u, 2.1), g(u, .2); K.wall(f"stall {k + 1}", a, b, .1, .08, 1.45, role=T)
K.mass("manger", [g(-5.0, 1.75), g(5.0, 1.75), g(5.0, 2.25), g(-5.0, 2.25)], .08, .8, role=T)
K.item("woodpile", "items/furniture/woodpile", (17.6, -17.6, 0, 0))
# the well
WX, WZ = 21.0, 1.5
K.add("well kerb", {"type": "column", "radius": .95, "height": .85, "sides": 16, "at": [[WX, 0, WZ, 0]]}, "the well, without which no castle held", "rubble"); K.add("well water", {"type": "column", "radius": .68, "height": .02, "sides": 16, "at": [[WX, .85, WZ, 0]]}, None, "water")
post("well posts", [(WX - 1.15, WZ), (WX + 1.15, WZ)], .18, -.3, 2.2); K.add("well roller", {"type": "box", "width": 2.5, "length": .2, "height": .2, "at": [[WX, 1.55, WZ, 0]]}, None, T)
K.gable("well roof", (WX - 1.4, WZ), (WX + 1.4, WZ), 1.7, 2.2, 42, role="shingle", over=.1)

R = K.roles; OAK = ["#7d6548", "#6a543b", "#8d7453", "#4a3a29"]
logs = [n for n in R[T] if "palisade" in n]
K.write(NAME, "Motte-and-Bailey Castle", era="1066 - 1150", region="England", railing={"type": "wood", "height": .95}, site={"dig": [[r4(c) for c in t] for t in tiles(XS[0], ZS[0], XS[-1], ZS[-1], [(BX - 20, -15, BX + 20, 15)])]},
        about=("A MOTTE-AND-BAILEY CASTLE, the kind the Normans raised all over England in the years after 1066, in weeks and with forced labour: a mound of earth nine metres high with a timber tower on it, and at its foot the bailey, a yard behind ditch, bank and palisade "
               "with the hall, the chapel, the kitchen, the stable and the well. The gate is a fighting platform over a bridge; a flying bridge climbs over both ditches to the motte. If the bailey fell, the tower could still hold. One can climb to the look-out on top, and walk the bank behind the palisade. "
               "No one castle, but the usual one. (code/tools/archgen/motte_bailey.py, on castlekit.py)"),
        finish_about="Oak gone brown and grey, thatch, turf and trodden earth.", stone={"color": "#8d8676", "accent": "#77705f", "pat": "ashlar"},
        rules=[{"parts": R["grass"], "pattern": "materials/grass", "palette": "lawn"}, {"parts": R["earth"], "pattern": "stone/sand", "palette": ["#7d6a4f", "#6c5b43", "#8c785b", "#57482f"]}, {"parts": logs, "pattern": "timber/bark", "palette": "oak"},
               {"parts": R["thatch"], "surface": "roof", "pattern": "roofs/thatch", "palette": "thatch"}, {"parts": R["shingle"], "surface": "roof", "pattern": "roofs/beaver tail", "palette": OAK}, {"parts": R[T], "surface": "floor", "pattern": "timber/boards", "palette": OAK},
               {"parts": R["water"], "color": "#3f5558", "accent": "#35484b", "pat": "plaster"}, {"parts": R["rubble"], "pattern": "stone/field rubble", "palette": "sandstone-grey"}, {"pattern": "timber/weatherboard", "palette": OAK}])
