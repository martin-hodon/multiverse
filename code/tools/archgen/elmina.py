#!/usr/bin/env python3
"""ELMINA CASTLE, São Jorge da Mina (Gold Coast, now Ghana; 1482, as the Dutch had enlarged it by about 1750): assets/architecture/elmina-castle.json.

MEASURED (OpenStreetMap outlines, osm/elmina.json, turned 41.6 degrees to lie along x; (c) OpenStreetMap contributors, ODbL 1.0): the curtain, the two bastions and the corner work, the half-round
tower, and the plan of every range: 137 m over all, the great court 52 by 22 m, its church 19 by 8. WELL KNOWN: the Portuguese church turned into a trade hall by the Dutch; stores and dungeons
at the ground, the merchants' and the governor's rooms over them; two dry moats cut in the rock on the landward side; whitewashed walls, guns toward the sea and the river.
ESTIMATED: all heights and storeys, every door, stair and partition, which room was whose, the gates' places (the lane between two ranges is the only way in the plan leaves), the moats' width.
NOT BUILT: the inside of the half-round tower, the seaward outworks, the town, Fort St Jago on its hill.

x toward the sea's end of the rock (true south-east), -z the river (true north-east), +z the sea.
    python3 code/tools/archgen/elmina.py
"""
import math
from castlekit import Keep, Q
from kit import Doc, FLAT, ROUND, op, r4

D = Doc(); K = Keep(D); T, H = 1.1, 4.4                                       # the walls' thickness, a storey
W, X1, XB, E = -28.6, -11.0, 48.5, 61.0                                       # the castle's west, the cross range, the east range and its outer face
X2, N, NI, SI, SO = -4.0, -17.9, -7.5, 14.5, 22.6                             # ... ; the river front, the court's two sides, the sea front
MOATS = {"inner": (-36.2, -17.2, -29.4, 29.2), "outer": (-84.0, -12.0, -77.2, 34.0)}; BED = -3.3
h = T / 2


def run(name, a, b, y1, doors=(), skip=(), y0=0.0, vents=(), role="white", about=None, t=T, storeys=None):
    """a wall a -> b along x or z, storeys of windows in it: `doors` (place, storey, width, height[, style]), none of anything near a place of `skip`
    (from, to[, storeys]); `vents`: the storeys with only slits under the ceiling"""
    i = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1; lo, hi = sorted((a[i], b[i])); m, s = (lo + hi) / 2, 1 if b[i] > a[i] else -1; n = max(1, round(y1 / H)); tier = [[] for _ in range(n)]
    w = max(1, round((hi - lo - 3) / 3.9)); cs = [lo + 1.5 + (hi - lo - 3) * (k + .5) / w for k in range(w)]
    for f in range(n if storeys is None else storeys):
        for c in cs:
            if any(d[1] == f and abs(d[0] - c) < d[2] / 2 + 1.0 for d in doors) or any(q[0] < c < q[1] and (len(q) < 3 or f in q[2]) for q in skip): continue
            tier[f].append(op((c - m) * s, .5, 2.9, 3.5, FLAT, glass=False) if f in vents else op((c - m) * s, 1.15, 1.0, 2.5, ROUND))
    for c, f, w, hh, *st in doors:
        tier[f].append(op((c - m) * s, w, 0, hh, ROUND, glass=False))
        if st: K.door(a, b, (c - m) * s, f * H, w, hh + w / 2, st[0], 2 if w > 1.7 else 1, spring=r4(hh), head=ROUND)
    K.wall(name, a, b, t, y0, y1, (), about, role, tiers=[{"openings": t_, **({"h": H} if k < n - 1 else {})} for k, t_ in enumerate(tier)] if y0 == 0 else [])


def parts_(name, rect, xs, y1, skip=(), t=.5, along=0):
    """cross walls of a range at places `xs`, a doorway in each on every storey"""
    x0, z0, x1, z1 = rect
    for k, x in enumerate(xs):
        a, b = ((x, z0), (x, z1)) if along == 0 else ((x0, x), (x1, x)); c = (z0 + z1) / 2 if along == 0 else (x0 + x1) / 2
        run(f"{name} cross wall {k + 1}", a, b, y1, [(c, f, 1.2, 2.1) for f in range(round(y1 / H)) if (k, f) not in skip], storeys=0, t=t)


def decks(name, rect, n, holes=()):
    """a range's floors: paving, then beams and boards with the stair's well in them, and the ceiling under the roof"""
    x0, z0, x1, z1 = rect; K.mass(f"{name} paving", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0, .03, role="paving", walked=True, railing=False)
    for f in range(1, n): K.floor(f"{name} floor {f}", rect, f * H, holes=[w for g, w in holes if g == f])
    K.floor(f"{name} ceiling", rect, n * H - .05, t=.15, role="ceiling")


DN, DW = 1.3, 1.6
# ------------------------------------------------------------------------------------------------ the river range and the east range, three storeys
Y3, Y2 = 3 * H, 2 * H
both = (X1 - .6, X2 + .6)
run("river front", (W, N + h), (E, N + h), Y3, skip=[(46.5, E)], vents=(0,), about="THE RIVER RANGE: stores and dungeons at the ground, the merchants and the soldiers over them")
run("court north side", (W + T, NI - h), (XB, NI - h), Y3, [(-22, 0, DN, 2.1, "tower"), (4, 0, DN, 2.1, "tower"), (24, 0, DN, 2.1, "tower"), (40, 0, DN, 2.1, "tower"), (-7.5, 1, DN, 2.1), (14, 1, DN, 2.1, "tower")], [both], vents=(0,))
run("river range west end", (W + h, N + T), (W + h, NI), Y3, vents=(0,))
run("court east side", (XB + h, N + T), (XB + h, SO - T), Y3, [(c, f, DN, 2.1) for c, n in ((-12.7, 3), (18.5, 2)) for f in range(n)] + [(-4.5, 0, DN, 2.1, "tower"), (11, 0, DN, 2.1, "tower")], [(-17, -7), (-2.6, 9, (0, 1)), (13, 22, (0, 1))], vents=(0,))
run("east front", (E - h, N + T), (E - h, SO - T), Y3, [(-13.5, 2, DN, 2.1, "tower"), (18.3, 2, DN, 2.1, "tower")], [(-17.9, -8.3, (0, 1)), (12.4, 22.6, (0, 1))], vents=(0,), about="THE EAST RANGE, toward the sea, the governor's rooms at the top")
RN, RE = (W + T, N + T, XB, NI - T), (XB + T, N + T, E - T, SO - T)
decks("river range", RN, 3, [(f, (x + 1.0, RN[1], x + 6.72, RN[1] + 1.5)) for f, x in ((1, 4.2), (2, -13.8))]); decks("east range", RE, 3)
parts_("river range", RN, (-17, -2, 20, 34), Y3); parts_("east range", RE, (-6, 6.5), Y3, along=1)
for f, x in ((1, 4.2), (2, -13.8)): K.flight(f"river range stair {f}", (x, RN[1] + .75), (x + 9, RN[1] + .75), 1.4, .03 if f == 1 else H, f * H, run=.28, rise=.19, role="timber")
K.flight("court stair", (14, NI + 1.4 + 24 * .28), (14, NI), 2.2, 0, H, landing=1.4, role="paving", about="the great stair from the court to the merchants' floor")

# ------------------------------------------------------------------------------------------------ the sea range and the cross range, two storeys
run("sea front", (W, SO - h), (E, SO - h), Y2, skip=[(-7.5, 1.5), (47.5, E)], vents=(0,), about="THE SEA RANGE")
run("sea front over the east range", (XB, SO - h), (E, SO - h), Y3, y0=Y2, storeys=0)
run("court south side", (W + T, SI + h), (XB, SI + h), Y2, [(c, 0, DN, 2.1, "tower") for c in (-23, 6, 20, 34, 44)] + [(-16, 0, DN, 2.1, "tower"), (-7.5, 1, DN, 2.1)], [both], vents=(0,))
run("sea range west end", (W + h, SI), (W + h, SO - T), Y2, vents=(0,))
RS = (W + T, SI + T, XB, SO - T); decks("sea range", RS, 2); parts_("sea range", RS, (-19.5, -2, 13, 27, 39), Y2)
LANE = -6.05
run("cross range west side", (X1 + h, NI), (X1 + h, SI), Y2, [(LANE, 0, DW, 2.3, "tower"), (9.5, 0, DN, 2.1, "tower"), (0, 1, DN, 2.1, "tower")], [(-7.5, -3, (0,)), (-4.6, 4.6, (0,))], vents=(0,), about="THE CROSS RANGE between the great court and the small one")
run("cross range east side", (X2 - h, NI), (X2 - h, SI), Y2, [(LANE, 0, DW, 2.3, "tower"), (5, 0, DN, 2.1, "tower")], vents=(0,))
RC = (X1 + T, NI, X2 - T, SI); decks("cross range", RC, 2); parts_("cross range", RC, (-3.6, 8), Y2, along=1)
K.mass("half-round tower", [(-3 + 3.6 * math.sin(a), SO + 4.4 * math.cos(a)) for a in (-Q + 2 * Q * k / 14 for k in range(15))], 0, Y2 + 1.4, "the half-round tower of the sea front", "white")
K.mass("half-round tower cap", [(-3 + 3.9 * math.sin(a), SO + 4.7 * math.cos(a)) for a in (-Q + 2 * Q * k / 14 for k in range(15))], Y2 + 1.4, Y2 + 1.6, role="trim")

# ------------------------------------------------------------------------------------------------ the small court: the way in, the women's prison
run("west front", (W + h, NI), (W + h, SI), 6.4, [(LANE, 0, DW, 2.3, "fortress")], storeys=0, about="THE GATE: over the inner moat into a lane three metres wide, and through the cross range into the great court")
for s, nm in ((-1, "north"), (1, "south")): run(f"women's prison {nm} wall", (W + T, s * 4.05), (X1, s * 4.05), H - .3, [(-20, 0, DN, 2.1, "tower")] if s > 0 else [], storeys=1, vents=(0,))
run("women's prison cross wall", (-19.0, -3.5), (-19.0, 3.5), H - .3, [(0, 0, 1.2, 2.1)], storeys=0, t=.5)
K.mass("women's prison paving", [(W + T, -3.5), (X1, -3.5), (X1, 3.5), (W + T, 3.5)], 0, .03, role="paving", walked=True, railing=False)
K.floor("women's prison roof", (W + T, -4.6, X1, 4.6), H, role="paving", about="THE WOMEN'S PRISON, a few vents for air, a terrace over it from which the small court is overlooked: hundreds were held here at a time, for weeks and months, until the ships came")
for s in (-1, 1): K.mass(f"terrace parapet {'north' if s < 0 else 'south'}", [(W + T, s * 4.6), (X1, s * 4.6), (X1, s * 4.25), (W + T, s * 4.25)], H, H + 1.0, role="white")

# ------------------------------------------------------------------------------------------------ the church in the great court
CX0, CZ0, CZ1, CH = 29.3, -.9, 7.2, 6.2; cm = (CZ0 + CZ1) / 2
for z, nm in ((CZ0 + .4, "north"), (CZ1 - .4, "south")):
    a, b = (CX0, z), (XB, z); K.wall(f"church {nm} wall", a, b, .8, 0, CH, [op(c, 1.2, 2.0, 4.0, ROUND) for c in (-6.6, -2.2, 2.2, 6.6)], "THE PORTUGUESE CHURCH, of the 1480s and after: the Dutch, who were Protestants, made it their trade hall, and auctions of people were held in it" if z < 0 else None, "white")
a, b = (CX0 + .4, CZ0 + .8), (CX0 + .4, CZ1 - .8); K.wall("church front", a, b, .8, 0, CH, [op(0, 2.0, 0, 2.6, ROUND, glass=False)], None, "white"); K.door(a, b, 0, 0, 2.0, 3.6, "tower", 2, spring=2.6, head=ROUND)
K.mass("church paving", [(CX0 + .8, CZ0 + .8), (XB, CZ0 + .8), (XB, CZ1 - .8), (CX0 + .8, CZ1 - .8)], 0, .03, role="paving", walked=True, railing=False)
K.gable("church roof", (CX0, cm), (XB, cm), CZ1 - CZ0, CH, 32, shell=.25)

# ------------------------------------------------------------------------------------------------ the bastions, their guns
def bastion(name, P, edge, y, sides, about=None):
    """solid, its plan `P`; a parapet along `edge`, guns in its gaps along the edge's `sides`"""
    K.mass(name, P, 0, y, about, "white", walked=True, railing=False); K.battlement(f"{name} parapet", edge, y, t=.8, breast=.4, h=1.2, step=3.0, wide=1.9, closed=False); at = []
    for i in sides:
        (ax, az), (bx, bz) = edge[i], edge[i + 1]; L = math.dist(edge[i], edge[i + 1]); ex, ez = (bx - ax) / L, (bz - az) / L; k = max(1, int(L / 3.0 + .35))
        at += [[r4(ax + ex * L * n / k - ez * 1.6), y, r4(az + ez * L * n / k + ex * 1.6), r4(math.atan2(ex, ez))] for n in range(1, k)]
    D.add(f"{name} guns", {"type": "item", "item": "items/components/fortress-gun", "params": {"l": 2.9, "bore": .15}, "at": at})
bastion("river bastion", [(45.2, N), (45.2, -22.8), (64.7, -24.4), (61.0, -9.3), (E, N)], [(45.2, N), (45.2, -22.8), (64.7, -24.4), (E, -9.3)], Y2, (1,), "THE BASTIONS at the seaward corners, solid, their guns on the top")
bastion("sea bastion", [(48.1, SO), (48.1, 26.5), (64.9, 27.8), (61.0, 13.4), (E, SO)], [(E, 13.4), (64.9, 27.8), (48.1, 26.5), (48.1, SO)], Y2, (1,))

# ------------------------------------------------------------------------------------------------ the outer yard: its work of guns, the west range with the outer gate, the kitchens
YP = 4.6
bastion("corner work", [(-51.7, N), (-59.9, -23.2), (-71.6, -21.5), (-76.4, -8), (-54, -8)], [(-76.4, -8), (-71.6, -21.5), (-59.9, -23.2), (-51.7, N)], YP, (0, 1, 2), "the corner work toward the town and the river")
for k, (a, b) in enumerate((((-54, -8.35), (-59.3, -8.35)), ((-61.1, -8.35), (-66, -8.35)))): K.mass(f"corner work breastwork {k + 1}", [a, b, (b[0], b[1] - .4), (a[0], a[1] - .4)], YP, YP + 1, role="white")
K.mass("corner work side breastwork", [(-54, -8.75), (-51.7, N), (-52.1, N), (-54.4, -8.75)], YP, YP + 1, role="white")
K.flight("corner work stair", (-60.2, -8 + .28 * 25), (-60.2, -8), 1.8, 0, YP, role="paving")
run("yard river curtain", (-51.7, N + .7), (W, N + .7), 5.6, y0=BED, storeys=0, t=1.4, about="the curtain round the outer yard")
for k, (a, b) in enumerate((((-53.5, 33.0), (-39.7, 32.2)), ((-39.7, 32.2), (-21.6, 29.8)), ((-21.6, 29.8), (-21.6, SO)))): K.wall(f"yard sea curtain {k + 1}", a, b, 1.2, BED, 5.0, [], None, "white")
WX0, WX1, WZ0, WZ1 = -75.8, -66.0, -8.0, 33.5; WR = (WX0 + T, WZ0 + T, WX1 - T, WZ1 - T); G0, G1, G = 3.4, 7.4, 5.4
run("west range outer front", (WX0 + h, WZ0), (WX0 + h, WZ1), Y2, [(G, 0, 2.6, 2.4, "fortress")], [(3, 8, (0,))], vents=(0,), about="THE WEST RANGE, toward the town, with the outer gate")
run("west range yard side", (WX1 - h, WZ0), (WX1 - h, WZ1), Y2, [(G, 0, 2.6, 2.4), (-2.5, 0, DN, 2.1, "tower"), (15, 0, DN, 2.1, "tower"), *[(28.7, f, DN, 2.1) for f in (0, 1)]], [(23, 34), (3, 8, (0,))], vents=(0,))
for z, nm in ((WZ0 + h, "north"), (WZ1 - h, "south")): run(f"west range {nm} end", (WX0 + T, z), (WX1 - T, z), Y2, storeys=0)
ww = (WX0 + T, 11.0, WX0 + T + 1.5, 16.72); decks("west range", WR, 2, [(1, ww)]); parts_("west range", WR, (G0 - .25, G1 + .25, 23.0), Y2, along=1)
K.flight("west range stair", (WX0 + T + .75, 10.0), (WX0 + T + .75, 30), 1.4, .03, H, role="timber")
SX = -53.5; run("south wing yard side", (WX1, 24.5), (SX, 24.5), Y2, [(-58, 0, DN, 2.1, "tower")], vents=(0,)); run("south wing sea side", (WX1, WZ1 - h), (SX, WZ1 - h), Y2, vents=(0,)); run("south wing end", (SX - h, 24.5 + h), (SX - h, WZ1 - T), Y2, vents=(0,))
decks("south wing", (WX1, 24.5 + h, SX - T, WZ1 - T), 2)
KX0, KX1, KZ0, KZ1, KH = -44.6, -37.6, -4.4, 12.6, 3.8
for x, nm in ((KX0 + .3, "yard side"), (KX1 - .3, "moat side")): K.wall(f"kitchens {nm}", (x, KZ0), (x, KZ1), .6, 0, KH, [op(c, 1.0, 1.1, 2.3, FLAT) for c in (-6, -2.5, 2.5, 6)] + ([op(0, 1.3, 0, 2.3, FLAT, glass=False)] if x < -42 else []), "the kitchens and workshops of the yard" if x < -42 else None, "white")
for z, nm in ((KZ0 + .3, "north"), (KZ1 - .3, "south")): K.wall(f"kitchens {nm} end", (KX0 + .6, z), (KX1 - .6, z), .6, 0, KH, [], None, "white")
K.door((KX0 + .3, KZ0), (KX0 + .3, KZ1), 0, 0, 1.3, 2.3, "tower"); K.mass("kitchens paving", [(KX0 + .6, KZ0 + .6), (KX1 - .6, KZ0 + .6), (KX1 - .6, KZ1 - .6), (KX0 + .6, KZ1 - .6)], 0, .03, role="paving", walked=True, railing=False)

# ------------------------------------------------------------------------------------------------ the two moats, their bridges
for nm, (x0, z0, x1, z1) in MOATS.items():
    K.mass(f"{nm} moat bed", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], BED - .3, BED, f"THE {nm.upper()} MOAT, dry, cut in the rock", "rock", walked=True, railing=False)
    for k, (a, b) in enumerate((((x0 + .2, z0), (x0 + .2, z1)), ((x1 - .2, z0), (x1 - .2, z1)), ((x0 + .4, z0 + .2), (x1 - .4, z0 + .2)), ((x0 + .4, z1 - .2), (x1 - .4, z1 - .2)))): K.wall(f"{nm} moat side {k + 1}", a, b, .4, BED, 0, [], None, "rock")
K.bridge("inner bridge", (MOATS["inner"][0] - .4, LANE), (W, LANE), 2.4, .06, BED, 2, "the bridge to the castle's gate"); K.bridge("outer bridge", (MOATS["outer"][0] - .4, G), (WX0, G), 2.8, .06, BED, 2, "the bridge to the outer gate")
for nm, z, x, gate in (("inner", 21.0, MOATS["inner"][0], LANE), ("outer", 27.0, MOATS["outer"][0], G)):
    K.flight(f"{nm} moat steps", (x + .4 + 18 * .28, z), (x + .4, z), 1.4, BED, 0, role="paving"); z0, z1 = MOATS[nm][1], MOATS[nm][3]; w = 1.25 if nm == "inner" else 1.45
    for k, (a, b) in enumerate(((z0, gate - w), (gate + w, z - .75), (z + .75, z1))): K.mass(f"{nm} moat breastwork {k + 1}", [(x - .4, a), (x, a), (x, b), (x - .4, b)], 0, .95, role="white")

# ------------------------------------------------------------------------------------------------ the roofs, the flag, what stands in the rooms
zn, zs = (N + NI) / 2, (SI + SO) / 2; xe = (XB + E) / 2
K.gable("river range roof", (W, zn), (xe, zn), NI - N, Y3, 32, shell=.25); K.gable("east range roof", (xe, N), (xe, SO), E - XB, Y3, 32, shell=.25)
K.gable("sea range roof", (W, zs), (XB, zs), SO - SI, Y2, 32, shell=.25); K.gable("cross range roof", ((X1 + X2) / 2, NI), ((X1 + X2) / 2, zs), X2 - X1, Y2, 32, shell=.25)
K.gable("west range roof", ((WX0 + WX1) / 2, WZ0), ((WX0 + WX1) / 2, WZ1), WX1 - WX0, Y2, 32, shell=.25); K.gable("south wing roof", ((WX0 + WX1) / 2, (24.5 - h + WZ1) / 2), (SX, (24.5 - h + WZ1) / 2), WZ1 - 24.5 + h, Y2, 32, shell=.25)
K.gable("kitchens roof", ((KX0 + KX1) / 2, KZ0), ((KX0 + KX1) / 2, KZ1), KX1 - KX0, KH, 32, shell=.2)
for k, r in enumerate(((X2, NI, CX0, SI), (CX0, NI, XB, CZ0), (CX0, CZ1, XB, SI), (W + T, NI, X1, -4.6), (W + T, 4.6, X1, SI))): K.floor(f"court paving {k + 1}", r, .03, t=.03, role="paving")
K.mass("court cistern", [(3, 1.5), (7, 1.5), (7, 5.5), (3, 5.5)], 0, .8, "the cistern of the great court, filled by the rains", "white")
F = "items/furniture/"
K.item("stores casks", F + "cask", *[(x, zn - 2.6, .03, 0) for x in (24, 26, 28, 37, 39, 41)], *[(x, zs + 1.6, .03, 0) for x in (16, 18, 20, 30, 32)]); K.item("stores barrels", F + "barrel", *[(x, zn + 1.2, .03, 0) for x in (27, 28, 29, 43, 44)], *[(-73, z, .03, 0) for z in (-4.5, -3.5, -2.5, 25, 26)])
K.item("governor's bed", F + "four-poster", (57.6, 14.5, Y2, -Q)); K.item("governor's table", F + "gate-leg-table", (54.5, 0, Y2, 0)); K.item("governor's chairs", F + "ladder-back-chair", (54.5, -1.5, Y2, 0), (54.5, 1.5, Y2, 2 * Q))
K.item("merchants' tables", F + "trestle-table", *[(x, zn + .6, H, 0) for x in (27, 42)], (38, cm, .03, 0)); K.item("merchants' chests", F + "plank-chest", *[(x, N + T + .4, H, 0) for x in (23, 25, 38, 40)]); K.item("soldiers' beds", F + "pallet", *[(x, N + T + 1.2, H, 0) for x in (-26, -24.5, -23, -21.5, -20, -18.5)])

R = K.roles; WH = ["#e6e0d2", "#d9d1c0", "#f0ebdf", "#c4bba8"]; OAK = ["#6f5238", "#5d442e", "#7f6044", "#463222"]
K.write("elmina-castle", "Elmina Castle", era="1482 - 1872", region="West Africa (Gold Coast, now Ghana)", railing={"type": "wood", "height": .95}, site={"dig": [[r4(c) for c in m] for m in MOATS.values()]},
        about=("ELMINA CASTLE, São Jorge da Mina, on the Gold Coast of West Africa: the oldest European building south of the Sahara. The Portuguese landed it here in 1482, much of it as cut stone brought by ship, to trade for gold; the Dutch took it in 1637, and it became one of the great prisons of the Atlantic slave trade. "
               "For some two hundred years men and women were locked into the ground floor, in the dark, under the rooms where the merchants and the governor lived, until ships took them to the Americas; tens of thousands went this way, and many died here. It is kept today as a place of memory. "
               "It is shown as the Dutch left it: two dry moats, an outer yard, the great court with the old Portuguese church turned into a trade hall, white walls, guns toward the sea. The ground plan is surveyed; heights and the use of the single rooms are estimated. Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/elmina.py)"),
        finish_about="Whitewash weathered by the sea, brown-red tiles, dark timber.", stone={"color": WH[0], "accent": WH[3], "pat": "plaster"},
        rules=[{"parts": R["roof"], "surface": "roof", "pattern": "roofs/beaver tail", "palette": "tile-brown"}, {"parts": R["floor"] + R["ceiling"], "pattern": "timber/boards", "palette": OAK}, {"parts": R["timber"], "pattern": "timber/wood", "palette": OAK}, {"parts": R["paving"], "pattern": "floors/flagstones", "palette": "sandstone-grey"},
               {"parts": R["rock"], "pattern": "stone/rock face", "palette": "sandstone-grey"}, {"pattern": "stone/plaster", "palette": WH}])
