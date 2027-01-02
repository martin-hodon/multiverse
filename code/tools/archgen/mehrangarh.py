#!/usr/bin/env python3
"""MEHRANGARH, the fort of Jodhpur on its rock (begun 1459; the palaces about 1600-1850): assets/architecture/mehrangarh.json.

MEASURED: the inner fort's wall with its bastions, the palace round its two courts, the long range on the cliff, the walled court before them, the gates' places and the walls along the road from OpenStreetMap
((c) OpenStreetMap contributors, ODbL 1.0); the walls up to 36 m high (published).
WELL KNOWN: sheer walls of the rock's own red sandstone, blank for most of their height; above them storey on storey of bay windows with pierced screens under curved Bengal roofs; a walled road that climbs
and turns through gate after gate; guns on the ramparts; the temple of Chamunda at the southern end.
ESTIMATED: the storeys' number and height, where each bay window hangs, the road's slope, the gates' measures. CHANGED: the rock is 30 m high here, its cliff; the hill below it, which lifts the fort some 120 m
over the town, is left away. NOT BUILT: the rooms (the courts are open, the palaces closed), the lower wards on the west with their tanks, four of the seven gates.

Frame: x east, z south, 0 the foot of the rock.     python3 code/tools/archgen/mehrangarh.py
"""
import math, random
import rajput
from castlekit import Keep, ngon
from chinese_towers import sides
from curtain import inside_poly, simplify
from kit import Doc, pointed_h, r4
from meshkit import Mesh, band, mitre, rect_contour
from monument import heightfield, lines
from osmplan import Site

Q = math.pi / 2; K = Keep(Doc()); A = K.add; F = {f.id: f for f in Site("mehrangarh").find()}
ring = lambda i: [tuple(p) for p in F[i].rings[0]]
FY, ST = 30.0, 4.2                                                                  # the fort's ground over the foot of the rock; a storey
PT = {"profile": "pointed", "spread": .35}

# ------------------------------------------------------------------------------------------------ the plan: the rock's top, the palace's wings, the road
west, out = ring(802697431), ring(31725311); i0 = min(range(len(out)), key=lambda i: math.dist(out[i], (-212, 94))); i1 = min(range(len(out)), key=lambda i: math.dist(out[i], (-29, 18)))
west = west[min(range(len(west)), key=lambda i: math.dist(west[i], (-34, -158))):]
EASTEDGE = [(-22, 17), (-16, 8), (1, 11), (25, -21), (23, -25), (37, -39), (31, -48), (38, -76), (49, -72), (57, -113), (56, -151), (64, -199), (65, -251)]
NORTHEDGE = [(53, -252), (39, -252), (38, -250), (32, -250), (29, -254), (15, -244), (13, -245), (11, -245), (10, -243), (9, -242), (9, -240), (11, -238), (3, -232), (6, -227), (-1, -219), (-7, -204)]
TOP = simplify(west + out[i0:i1 + 1] + EASTEDGE + NORTHEDGE, .35, True)
WING = {  # (plan, storeys): the palace as its wings round the northern and the southern court, the bridges over the two passages, the range on the cliff
    "north palace": ([(-4, -211.5), (-1, -219), (6, -227), (3, -232), (11, -238), (9, -240), (9, -242), (10, -243), (11, -245), (13, -245), (15, -244), (29, -254), (32, -250), (38, -250), (39, -252), (53, -252), (65, -251), (65, -241), (48, -241), (43, -218), (42.7, -205), (21, -208.4), (10.2, -211)], 5),
    "west palace": ([(-4, -211.5), (10.2, -211), (5.9, -194.4), (5.6, -182), (-20, -181.8), (-7, -204)], 6), "east palace": ([(21, -208.4), (42.7, -205), (42.2, -178), (16.1, -180.6), (16.6, -191.7)], 4),
    "middle wing west": ([(5.9, -194.4), (9, -193.6), (9, -181.55), (5.6, -182)], 3), "middle wing east": ([(13, -192.6), (16.6, -191.7), (16.1, -180.6), (13, -181.0)], 3),
    "south-west palace": ([(-20, -181.8), (5.6, -182), (3, -164), (6, -163.57), (6, -152.2), (-9, -153), (-12, -159), (-34, -158)], 5), "south-east palace": ([(10, -163), (13.4, -162.5), (16.1, -180.6), (42.2, -178), (42, -161), (39, -122), (17, -126), (21, -156), (11, -158), (10, -155)], 3),
    "cliff range": ([(58, -241), (65, -241), (64, -199), (56, -151), (57, -113), (49, -72), (38, -76), (34, -94), (43, -123), (51, -120)], 3),
    "southern range": ([(34, -94), (38, -76), (31, -48), (37, -39), (23, -25), (25, -21), (1, 11), (-16, 8), (-22, 17), (-29, 18), (-42, 31), (-52, 31), (-56, 30), (-57, 22), (-56, 15), (-53, 14), (-23, 7), (19, -40)], 2)}
BRIDGE = {"southern passage": ([(6, -163.57), (10, -163), (10, -155), (9, -152), (6, -152.2)], 4), "middle passage": ([(9, -193.6), (13, -192.6), (13, -181.0), (9, -181.55)], 3)}


def chaikin(P, n=2):
    for _ in range(n): P = [P[0]] + [tuple(a + (b - a) * t for a, b in zip(p, q)) for p, q in zip(P, P[1:]) for t in (.25, .75)] + [P[-1]]
    return P


ROAD = chaikin([(150, -288, 0), (112, -312, 2.6), (76, -318, 5.2), (46, -304, 7.4), (39.5, -285, 9.8), (41.5, -273, 9.8), (43, -264, 9.8), (30, -260.5, 10.8), (6, -252, 12.6), (-12, -246, 14.4), (-20, -242, 15.6), (-28.5, -233.5, 15.6), (-38, -224, 15.6), (-58, -213.5, 17.9),
                 (-80, -220, 19.4), (-102, -192, 21.6), (-120, -162, 23.8), (-104, -147, 25.2), (-66, -156.5, 27.8), (-50, -152.2, 29.2), (-44, -149.7, FY), (-38.3, -147.5, FY)])


def onroad(x, z):
    """(how far the road's middle is, its height there)"""
    best = (1e9, 0)
    for (a, b, c), (d, e, f) in zip(ROAD, ROAD[1:]):
        L = (d - a) ** 2 + (e - b) ** 2; t = max(0, min(1, ((x - a) * (d - a) + (z - b) * (e - b)) / L)) if L else 0; r = math.dist((x, z), (a + (d - a) * t, b + (e - b) * t)); best = min(best, (r, c + (f - c) * t))
    return best


# ------------------------------------------------------------------------------------------------ the rock
def edge(x, z, P=TOP):
    """how far outside the rock's top (0 inside)"""
    if inside_poly((x, z), P): return 0.0
    best = 1e9
    for (a, b), (d, e) in zip(P, P[1:] + P[:1]): L = (d - a) ** 2 + (e - b) ** 2; t = max(0, min(1, ((x - a) * (d - a) + (z - b) * (e - b)) / L)); best = min(best, math.dist((x, z), (a + (d - a) * t, b + (e - b) * t)))
    return best


rough = lambda x, z: .5 * math.sin(x * .11 + 1.3 * math.sin(z * .07)) + .3 * math.sin(z * .19 + .8 * math.sin(x * .13)) + .2 * math.sin(x * .41 + z * .37)
def rock(x, z):
    d = edge(x, z); n = rough(x, z); reach = 46 + 14 * n
    h = (17 + 5 * n) * max(0, 1 - d / reach) ** .8 + 1.5 * rough(x * 2.3, z * 2.1) * min(1, max(0, reach - d) / 12)
    r, y = onroad(x, z); k = max(0, min(1, (r - 8) / 16)); near = min(max(h, y - 4.5), y - .9); h = near + (h - near) * k
    if 62 < x < 94 and -256 < z < -196: h = min(h, 17.5)                            # (under the eastern battery's top)
    return max(-.4, h) if d < 75 else -.4
xs, zs = lines(-300, 168, 6), lines(-362, 168, 6)
A("rock", heightfield(xs, zs, rock, lambda x, z: all(rock(x + a, z + b) < -.39 for a in (-3, 3) for b in (-3, 3)) or all(inside_poly((x + a, z + b), TOP) for a in (-7, 7) for b in (-7, 7)), walked=False), "THE ROCK, the Bird's Hill, of a red volcanic stone", "rock")
K.mass("fort", TOP, 0, FY, "THE WALLS, which grow out of the rock and are its own stone", "wall", walked=True, railing=False)
A("wall string course", band(mitre(TOP), [(-.1, FY - 1.0), (.28, FY - .9), (.28, FY - .6), (-.1, FY - .5)]).part(), None, "wall")
builtover = lambda c: any(inside_poly(c, P) for P, _ in WING.values())
SD = sides(TOP); gateside = min(range(len(SD)), key=lambda i: math.dist(SD[i][0], (-38, -148))); skip = [i for i, (c, L, w, e, n) in enumerate(SD) if builtover((c[0] - n[0] * .6, c[1] - n[1] * .6)) or i == gateside]
K.battlement("ramparts", TOP, FY, t=1.0, breast=1.1, h=1.0, step=2.3, wide=1.5, skip=skip, about="the ramparts")

# ------------------------------------------------------------------------------------------------ the road and its walls
def along_road(a, b, y0, y1, P=ROAD):
    """a skin along the road between a and b right of its middle, y0 to y1 over it"""
    R = []
    for i, p in enumerate(P):
        q, r = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; L = math.dist(q[:2], r[:2]); n = (-(r[1] - q[1]) / L, (r[0] - q[0]) / L); R.append([(p[0] + n[0] * o, p[2] + v, p[1] + n[1] * o) for o, v in ((a, y0), (b, y0), (b, y1), (a, y1))])
    return Mesh().rings(R)
A("road", along_road(-3.6, 3.6, -7, 0).part(walked=True), "THE ROAD, steep and never straight, so that no elephant could run at a gate", "paving")
GATES = [("Jai Pol", (26.5, -270), (56.5, -276), 9, 9.8, 15, (41.5, -273)), ("Dedh Kangra Pol", (-41, -246), (-16, -221), 8, 15.6, 11, (-28.5, -233.5)), ("Loha Pol", (-34.6, -156.5), (-41.8, -138.5), 5, FY, 10, None)]
free = lambda p: all(c is None or math.dist(p[:2], c) > 7.5 for *_, c in GATES) and math.dist(p[:2], (-38, -148)) > 5.5
run, cur = [], []
for p in chaikin(ROAD, 1) + [None]:
    if p and free(p): cur.append(p)
    elif cur: run.append(cur); cur = []
M = Mesh()
for R in run:
    for s in (-1, 1): m = along_road(s * 3.55, s * 4.15, -7.02, 1.05, R); M.put(m.V, m.F)
A("road walls", M.part(), None, "wall")
def along_wall(nm, P, t, over, about=None):
    for k, (a, b) in enumerate(zip(P, P[1:])):
        y = max(onroad(*a)[1], onroad(*b)[1], onroad((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)[1]); L = math.dist(a, b); e = ((b[0] - a[0]) / L * t / 2, (b[1] - a[1]) / L * t / 2)
        K.wall(f"{nm} {k + 1}", (a[0] - e[0], a[1] - e[1]), (b[0] + e[0], b[1] + e[1]), t - .02 * (k % 2), 0, y + over + .01 * (k % 3), about=about if not k else None, role="wall")
        K.battlement(f"{nm} {k + 1} head", [(a[0] + e[0], a[1] + e[1]), (b[0] - e[0], b[1] - e[1])], y + over, t=.8, breast=.5, h=.9, closed=False)
along_wall("gate road wall", [(27, -271), (4, -263), (-12, -256), (-33, -250)], 2.4, 3.2, "the outer wall along the road"); along_wall("turning wall", [(-29, -224), (-56, -199), (-69, -205), (-79, -207), (-92, -183), (-104, -166)], 2.4, 3.6, "the wall the road turns about: whoever climbs is under fire from both sides")


def pol(name, a, b, t, y, H, w, h, about=None):
    """a gate: a thick wall a -> b (the outside on its left), a pointed way w wide and h high, a tower either side of it, merlons, three bay windows over the arch"""
    c, L, yaw, e = K.line(a, b); n = (e[1], -e[0]); at = lambda u, v: (c[0] + e[0] * u + n[0] * v, c[1] + e[1] * u + n[1] * v); rs = pointed_h(w / 2, .35)
    y -= .03; y0 = max(0, y - 14); K.wall(name, a, b, t, y0, y + H, [{"at": 0, "width": w, "sill": y - y0, "springing": y - y0 + h - rs, "head": PT, "glass": False}], about, "wall"); R = 3.4
    K.battlement(name + " parapet", [at(-L / 2, t / 2), at(L / 2, t / 2), at(L / 2, -t / 2), at(-L / 2, -t / 2)], y + H, t=.7, breast=.9, h=.9)
    for s in (-1, 1):
        P = ngon(at(s * (w / 2 + R + .6), t / 2 - .2), R, 12); K.mass(f"{name} tower {(s + 3) // 2}", P, y0, y + H + 1.6, None, "wall", flatRoof=True); K.battlement(f"{name} tower {(s + 3) // 2} parapet", P, y + H + 1.6, t=.5, breast=.7, h=.9, step=1.75, wide=1.0)
    M = Mesh(); o = t / 2
    for s in (-1, 1): p = at(s * (w / 2 + .3), o + .1); M.box(*p, *((.6, .5) if abs(e[0]) > .8 else (.5, .5)), y - .2, y + h + .6)
    A(name + " posts", M.part(), None, "stone")
    for u in (-w / 2 + .2, 0, w / 2 - .2): p = at(u * 1.15, o); JH.setdefault((1.9, "bangaldar"), []).append([r4(p[0]), r4(y + h + 1.6), r4(p[1]), r4(math.atan2(*n))])


JH = {}                                                                             # the bay windows: (width, cap): places
pol("Jai Pol", *GATES[0][1:3], 9, 9.8, 15, 4.6, 8.0, "JAI POL, the gate of victory, raised in 1806 after an army had been beaten back"); pol("Dedh Kangra Pol", *GATES[1][1:3], 8, 15.6, 11, 4.4, 7.2, "a gate across the road, pocked by cannon balls")
pol("Loha Pol", *GATES[2][1:3], 5, FY, 10, 4.2, 6.6, "LOHA POL, the iron gate, whose leaves bristled with spikes against elephants; beside it, in red, the hand prints of the queens who went to the fire")
K.mass("Jai Pol bastion", [(57.5, -281.5), (73, -278), (67, -266), (57, -264.5)], 0, 9.8 + 12, None, "wall", flatRoof=True); K.battlement("Jai Pol bastion parapet", [(57.5, -281.5), (73, -278), (67, -266), (57, -264.5)], 21.8, t=.7, breast=.9, h=.9)
K.mass("eastern battery", [(65, -254), (91, -250), (87, -200), (64.3, -200)], 0, 19.0, "a battery at the foot of the palace", "wall", flatRoof=True); K.battlement("eastern battery parapet", [(65.2, -254), (91, -250), (87, -200), (64.3, -200)], 19.0, t=.8, breast=1.0, h=.9, skip=(3,))

# ------------------------------------------------------------------------------------------------ the palace
ALL = {**{k: (P, 0, n) for k, (P, n) in WING.items()}, **{k: (P, 1, n) for k, (P, n) in BRIDGE.items()}}
PB = 6.0                                                                            # a passage's height
BAY, SCREEN, SLIT = [], [], []
def frame():
    """a bay: two slim posts, a cusped arch between them, a sill, for a pierced screen 1.5 by 2.4"""
    M = Mesh()
    for s in (-1, 1): M.box(s * .92, .08, .22, .22, 0, 3.0).box(s * .92, .1, .32, .3, 0, .25)
    M.box(0, .1, 2.2, .3, .3, .5).box(0, .09, 2.3, .28, 2.9, 3.1); n = 10
    M.rings([[(x * k, 2.05 + yy * k, z) for k, z in ((1, -.05), (1, .15), (1.25 if i % 2 else 1.18, .15), (1.25 if i % 2 else 1.18, -.05))] for i in range(n + 1) for a in [math.pi * i / n] for x, yy in [(.74 * math.cos(a), .68 * math.sin(a) ** .8)]])
    return M
rnd = random.Random(7)
for nm, (P, lo, n) in ALL.items():
    y0 = FY + (PB if lo else 0); y1 = FY + n * ST; K.mass(nm, P, y0, y1, {"north palace": "THE PALACES, wing on wing round two courts, built by king after king between about 1600 and 1850", "cliff range": "the long range on the edge of the cliff"}.get(nm), "palace", flatRoof=True); C = mitre(P)
    for k in range(2 if lo else 1, n + 1):
        y = FY + k * ST; A(f"{nm} eaves {k}", band(C, [(-.1, y - .42), (.5, y - .66), (.56, y - .6), (.56, y - .54), (.12, y - .3), (.12, y - .1), (-.1, y - .1)]).part(kind="roof"), None, "stone")
    A(f"{nm} parapet", band(C, [(-.35, y1 - .02), (.05, y1 - .02), (.05, y1 + .95), (.12, y1 + 1.0), (.12, y1 + 1.12), (-.35, y1 + 1.12)]).part(), None, "stone")
    for c, L, w, e, nn in sides(P):
        if L < 2.9: continue
        cliff = edge(c[0] + nn[0] * 2, c[1] + nn[1] * 2) > 0; m = max(1, round((L - .8) / 2.9))
        for k in range(n):
            y = FY + k * ST; hid = [max([FY + q * ST for o, (PO, l, q) in ALL.items() if o != nm and inside_poly((c[0] + e[0] * s + nn[0] * .8, c[1] + e[1] * s + nn[1] * .8), PO)] or [0]) for s in [(L - .8) * ((i + .5) / m - .5) for i in range(m)]]
            for i in range(m):
                s = (L - .8) * ((i + .5) / m - .5); p = [r4(c[0] + e[0] * s), r4(y), r4(c[1] + e[1] * s), r4(w)]
                if hid[i] > y + .1 or (lo and k < 2): continue
                if cliff and k == 0 and n > 2: (SLIT.append(p) if i % 2 else None); continue
                top = k == n - 1
                if (k > 0 and (i + k) % 2 == 0) or (cliff and top): JH.setdefault((1.9, "bangaldar") if (top or k % 2) else (1.5, "dome"), []).append([p[0], r4(y + .75), p[2], p[3]])
                else: BAY.append([p[0], r4(y + .35), p[2], p[3]])
A("window frames", frame().part(at=BAY), "windows and blind arches under cusped heads", "stone"); A("screens", {"type": "box", "width": 1.62, "length": .08, "height": 2.35, "at": [[p[0], r4(p[1] + .4), p[2], p[3]] for p in BAY]}, "PIERCED SCREENS of red sandstone, fine as lace: the women of the court saw out, nobody saw in", "jali")
A("slits", {"type": "box", "width": .5, "length": .1, "height": 1.2, "at": [[p[0], r4(p[1] + 1.6), p[2], p[3]] for p in SLIT]}, None, "jali")
for (w, cap), at in JH.items(): rajput.jharokha(lambda nm, d, about=None: A(nm, d, about, "jali" if "lights" in nm else "pale" if "frames" in nm else "dark" if "finial" in nm else "stone"), f"bay windows {cap}", at, w=w, d=.95, h=2.25, cap=cap, bracket=.55, about="JHAROKHAS: bay windows hung from the wall, screens on three sides, under the curved roof of a Bengal hut" if cap == "bangaldar" else None)
# pavilions and kiosks on the roofs
CH = []
for k, (x, z, w, l, yaw, n) in enumerate(((-6, -194, 9, 15, .48, 6), (30, -240, 18, 8, 0, 5), (30, -193, 12, 8, 0, 4), (-10, -170, 14, 8, .0, 5), (30, -150, 8, 16, 0, 3), (59.5, -181, 5, 18, -.12, 3))):
    y = FY + n * ST; c, s = math.cos(yaw), math.sin(yaw); g = lambda u, v: (x + u * c + v * s, z - u * s + v * c); P = [g(a * w / 2, b * l / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; C = mitre(P)
    K.mass(f"roof pavilion {k + 1}", P, y, y + 3.6, "pavilions on the roofs, for the evening wind" if not k else None, "palace", flatRoof=True); A(f"roof pavilion {k + 1} eaves", band(C, [(-.1, y + 3.1), (.75, y + 2.75), (.8, y + 2.85), (.1, y + 3.35), (-.1, y + 3.35)]).part(kind="roof"), None, "stone")
    A(f"roof pavilion {k + 1} vault", {**rajput.bangaldar(max(w, l) + .4, min(w, l) + .2, min(w, l) * .3), "kind": "roof", "at": [[x, y + 3.58, z, r4(yaw + (0 if w > l else Q))]]}, None, "stone")
    b = [[r4(px + nn[0] * 0 + e[0] * q), y + .25, r4(pz + e[1] * q), r4(ww)] for (px, pz), L, ww, e, nn in sides(P) for m in [int(L / 2.6)] for q in [(i + .5) * L / m - L / 2 for i in range(m)]]
    A(f"roof pavilion {k + 1} frames", frame().part(at=b), None, "stone"); A(f"roof pavilion {k + 1} screens", {"type": "box", "width": 1.62, "length": .08, "height": 2.35, "at": [[p[0], r4(p[1] + .4), p[2], p[3]] for p in b]}, None, "jali")
inner = lambda P, d, i: mitre(P)(-d)[i]
for nm, ids in (("north palace", (11, 16, 4, 8)), ("west palace", (1, 4)), ("south-west palace", (1, 7, 5)), ("south-east palace", (5, 6, 3)), ("cliff range", (4, 9, 2)), ("southern range", (9, 2, 11))):
    P, n = WING[nm]; CH += [[r4(inner(P, 1.9, i)[0]), r4(FY + n * ST), r4(inner(P, 1.9, i)[1]), 0] for i in ids if inside_poly(inner(P, 1.9, i), P)]
rajput.chhatri(lambda nm, d, about=None: A(nm, d, about, "stone"), "kiosks", CH, r=1.35, about="chhatris, domed kiosks at the corners")

# ------------------------------------------------------------------------------------------------ the courts, the yard before them, the southern ward
yard = [(-35.9, -138.6), (-38, -128), (-33, -127), (-35, -113), (15, -104), (17, -126)]
for k, (a, b) in enumerate(zip(yard, yard[1:])):
    L = math.dist(a, b); ops = [{"at": 0, "width": 4.0, "sill": 0, "springing": 4.4, "head": PT, "glass": False}] if k == 3 else []
    K.wall(f"yard wall {k + 1}", a, b, 1.4 - .02 * (k % 2), FY, FY + 8 + .01 * k, ops, "the walled yard before the palace" if not k else None, "wall"); K.battlement(f"yard wall {k + 1} head", [a, b], FY + 8 + .01 * k, t=.6, breast=.5, h=.8, closed=False)
A("throne", Mesh().box(8.3, -178.6, 2.6, 2.0, FY, FY + .5).box(8.3, -178.6, 2.2, 1.6, FY + .5, FY + .9).box(8.3, -179.35, 2.2, .16, FY + .88, FY + 1.7).part(), "the marble seat on which every ruler of Marwar was anointed, in the court of Shringar Chowk", "marble")
for nm, i in (("arsenal", 802697430), ("old stables", 802697429), ("store house", 1135519247)):
    P = simplify(ring(i), .6, True); C = mitre(P); K.mass(nm, P, FY, FY + 5.2, None, "palace", flatRoof=True); A(nm + " eaves", band(C, [(-.1, FY + 4.5), (.6, FY + 4.15), (.66, FY + 4.25), (.1, FY + 4.7), (-.1, FY + 4.7)]).part(kind="roof"), None, "stone")
    A(nm + " parapet", band(C, [(-.35, FY + 5.18), (.05, FY + 5.18), (.05, FY + 5.9), (-.35, FY + 5.9)]).part(), None, "stone"); b = [[r4(c[0] + e[0] * q), FY + .2, r4(c[1] + e[1] * q), r4(w)] for c, L, w, e, n in sides(P) if L > 4 for m in [int(L / 3.2)] for q in [(j + .5) * L / m - L / 2 for j in range(m)]]
    A(nm + " frames", frame().part(at=b), None, "stone"); A(nm + " screens", {"type": "box", "width": 1.62, "length": .08, "height": 2.35, "at": [[p[0], r4(p[1] + .4), p[2], p[3]] for p in b]}, None, "jali")
# the guns along the western rampart
GUN = [[r4(c[0] - n[0] * 3.4), FY, r4(c[1] - n[1] * 3.4), r4(w)] for i, (c, L, w, e, n) in enumerate(SD) if i not in skip and L > 9 and c[1] > -125][:14]
K.D.add("guns", {"type": "item", "item": "items/weapons/field-cannon", "at": GUN}, "guns on the ramparts, some of them won in war")
# the temple of Chamunda
TX, TZ = -183.0, 58.0; r_ = lambda a, b, c, d: [(TX + a, TZ + b), (TX + c, TZ + b), (TX + c, TZ + d), (TX + a, TZ + d)]
K.mass("Chamunda terrace", r_(-7, -5.5, 9, 5.5), FY, FY + 1.2, "THE TEMPLE OF CHAMUNDA, the goddess brought here from the old capital in 1460", "marble", walked=True); K.flight("Chamunda steps", (TX + 9 + 7 * .32, TZ), (TX, TZ), 3.0, FY, FY + 1.2, run=.32, rise=.1716, role="marble", railing=False)
K.mass("Chamunda shrine", r_(-6, -3.2, .4, 3.2), FY + 1.2, FY + 5.6, None, "marble", flatRoof=True); A("Chamunda door", {"type": "box", "width": 1.4, "length": .1, "height": 2.3, "at": [[TX + .4, FY + 1.2, TZ, Q]]}, None, "dark")
A("Chamunda pillars", Mesh().box(0, 0, .6, .6, 0, .4).lathe([(.24, .38), (.24, 2.6), (.2, 2.9), (.34, 3.2), (.34, 3.35)], 10).box(0, 0, .7, .7, 3.3, 3.6).part(at=[[TX + x, FY + 1.2, TZ + z, 0] for x in (2.2, 5.0, 7.8) for z in (-4.2, -1.5, 1.5, 4.2)]), None, "marble"); K.mass("Chamunda hall roof", r_(.4, -5.2, 8.8, 5.2), FY + 4.8, FY + 5.3, None, "marble", flatRoof=True)
A("Chamunda spire", {"type": "shikhara", "width": 6.0, "height": 8.0, "rathas": 5, "bhumis": 7, "at": [[TX - 2.8, FY + 5.6, TZ, 0]]}, None, "marble")
A("Chamunda hall vault", {**rajput.bangaldar(8.4, 9.4, 2.2), "kind": "roof", "at": [[TX + 4.6, FY + 5.28, TZ, Q]]}, None, "marble")

RED = ["#ab7a5b", "#95674b", "#bb8c6d", "#80553e"]; WALL = ["#a5765a", "#916349", "#b6886b", "#7c523b"]; R_ = K.roles
K.write("mehrangarh", "Mehrangarh Fort", era="1459 - today", region="India (Jodhpur, Rajasthan)", railing=False, signature=["fort", "rock", "north palace", "bay windows bangaldar", "Jai Pol"],
        about=("MEHRANGARH, the fort of the Rathore kings of Marwar, begun by Rao Jodha in 1459 on a bare rock above the town he founded beside it, Jodhpur, whose houses are blue. Nobody ever took it. Walls up to 36 m high go straight up from the cliff, and on them, where no ladder reached, the kings set palaces as light as the walls are heavy: "
               "storey over storey of bay windows with pierced screens, behind which the women of the court could look out and not be seen. A single road climbs to it through gate after gate, turning each time under the walls. Kipling wrote that giants and angels must have built it. "
               "The palaces are closed here and the courts open; the storeys and windows are estimated. Plan: OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/mehrangarh.py)"),
        finish_about="Red sandstone, the walls rougher and browner than the palaces; the temple white.", stone={"color": RED[0], "accent": RED[1], "pat": "ashlar"},
        rules=[{"parts": R_["rock"], "pattern": "stone/rock face", "palette": ["#8a5f4a", "#754e3c", "#9c7059", "#60402f"]}, {"parts": R_["jali"], "pattern": "panels/jali", "palette": ["#a66a48", "#5d3626", "#b87c58", "#3f241a"], "align": "part", "turn": 90, "scale": 0.5}, {"parts": R_["pale"], "color": "#d9bfa2", "accent": "#c5a88a", "pat": "plaster"},
               {"parts": R_["dark"], "color": "#5b4030", "accent": "#48311f", "pat": "metal"}, {"parts": R_["marble"] + ["Chamunda spire crown"], "pattern": "stone/plaster", "palette": "plaster-white"}, {"parts": ["fort"], "surface": "floor", "pattern": "stone/sand", "palette": ["#b08c6c", "#9f7c5d", "#bf9c7c", "#8f6d50"]}, {"parts": R_["paving"], "surface": "floor", "pattern": "floors/flagstones", "palette": WALL},
               {"parts": R_["wall"] + R_["paving"], "pattern": "stone/ashlar", "palette": WALL}, {"pattern": "stone/ashlar fine", "palette": RED}])
