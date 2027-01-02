"""MYCENAE, THE CITADEL AND THE LION GATE, about 1200 BC: the whole hill inside its Cyclopean wall, on mycenae.py.    python3 code/tools/archgen/lion_gate.py
Plan (c) OpenStreetMap contributors, ODbL 1.0; heights EU-DEM (Copernicus), in osm/mycenae-dem.json. x east, z south, in metres from the survey's middle (37.73018 N, 22.75695 E).
MEASURED (Wikipedia): the gate's opening 3.10 m wide at the threshold and 2.78 under the lintel, 2.95 high; the lintel 4.5 by 2.0 by 0.8 m; the bastion 14.80 by 7.23 m; its court 15 m deep.
WELL KNOWN: two lionesses, forepaws on a double altar, on either side of a column that tapers downward, their heads (made apart) lost; Grave Circle A 27.5 m across, a double ring of upright slabs, six shaft graves in it."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import r4, at
from dem import Dem
from meshkit import Mesh
from monument import box
from minoan import columns
from mycenae import CLAY, CONGLOMERATE, CYCLOPEAN, PI, POROS, RUBBLE, TIMBER, WHITE, Citadel, Hill, Local, Tomb, circuit, gap, house, notched, retaining, smooth, steps_up, things, tunnel, wall, within
from precinct import flow, rocks

S = Citadel("lion-gate", "Mycenae, the Citadel and the Lion Gate"); R = random.Random(1250); SEA = 205
GATE = 22.05; Lg = Local(-42, -72.5, -2.612)                                       # the gate's frame, and the height its own heights are counted from
GH = 2.95; W0, W1 = 1.55, 1.39; GD = 2.0; GY = 1.55; LC = 25.2                     # the opening; the threshold's height; the grave circle's level
UP = GATE + 9.05                                                                   # the walk over the gate


def A(nm, part, about=None):
    """a part made in the gate's frame, laid in the world"""
    S.D.add(nm, {**part, "at": [Lg.at(p[0], p[1] + GATE, p[2], p[3]) for p in part.get("at", [[0, 0, 0, 0]])]}, about=about)


def block(M, x0, x1, y0, y1, z0, z1, j=.05, c=.07):
    """a rough block: a box with its corners pushed about and its front edges worn back"""
    J = lambda: R.uniform(-j, j)
    P = lambda x, y, z: (x + J() * .6, y + J() * .4, z + J())
    ring = lambda y, k: [P(x0 + k, y, z0 + k), P(x1 - k, y, z0 + k), P(x1 - k, y, z1 - k), P(x0 + k, y, z1 - k)]
    M.rings([ring(y0, c), ring(y0 + c, 0), ring(y1 - c, 0), ring(y1, c)])


def courses(name, a, b, t, y0, tops, ch=(.75, 1.15), bw=(1.0, 2.3), about=None, skip=None):
    """a stretch of wall from a to b (x, z), t thick to its LEFT, in courses of rough blocks up to tops(u) (u along it); skip(u0, u1, y0, y1): left out"""
    M = Mesh(); L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); y = y0
    while y < max(tops(L * q / 20) for q in range(21)):
        h = R.uniform(*ch); u = -R.uniform(0, .8)
        while u < L:
            w = R.uniform(*bw); u0, u1 = max(0, u), min(L, u + w)
            if L - u1 < .45: u1 = L; w = L - u
            if u1 - u0 > .3 and y + h * .45 < tops((u0 + u1) / 2) and not (skip and skip(u0, u1, y, y + h)): block(M, u0 + .012, u1 - .012, y + .01, y + h - .01, -t, R.uniform(-.05, .05))
            u += w
        y += h
    M.V = [(a[0] + u * d[0] + z * -d[1], y, a[1] + u * d[1] + z * d[0]) for u, y, z in M.V]
    A(name, M.part(), about=about)


# ---- the land: the ravine and the summit, which the coarse survey rounds off; the tombs' mounds
def land(x, z, h):
    h += 7 * math.exp(-((x - 104) ** 2 + (z + 38) ** 2) / 420) - 5.0 * smooth((x - 128) / 38) * smooth((70 - z) / 30); d = gap(CHAVOS, x, z, False)[0]
    return max(h - 17 * smooth(1 - d / 42) * smooth((z + 10) / 50), *[t.mound(x, z) for t in TOMBS])


REGION = [(-262, -120), (-235, -185), (-170, -222), (0, -232), (190, -232), (300, -200), (342, -110), (345, 10), (315, 105), (240, 150), (60, 172), (-60, 150), (-170, 110), (-240, 50), (-262, -20)]; CHAVOS = [(330, 10), (262, 36), (205, 72), (150, 92), (105, 118), (60, 140), (20, 180)]
TOMBS = [Tomb("Clytemnestra's tomb", -167, -65.5, math.atan2(8.5, 33), 6.75, 12.96, 11, 14, 34, 6, (2.6, 5.4), 5.2, CONGLOMERATE, halves=True, about="THE TOMB OF CLYTEMNESTRA (so called, about 1220 BC), the last of the nine beehive tombs: a vault 13.5 m across and nearly 13 high"),
         Tomb("tomb of Aegisthus", -116, -67.5, math.atan2(-7.8, 40.7), 6.5, 12, 11.4, 13.9, 38, 4.6, (2.4, 4.4), 4.4, RUBBLE, about="THE TOMB OF AEGISTHUS (so called, about 1470 BC), one of the oldest, of small stones"),
         Tomb("lion tomb", -124.5, -156.5, math.atan2(-15, -30), 7, 12.5, 3.6, 2.5, 22, 5.4, (2.6, 4.6), 4.8, CYCLOPEAN, about="THE LION TOMB (about 1350 BC), 14 m across, outside the gate")]
H = Hill(Dem("mycenae"), SEA, REGION); H.shape = land; disc = lambda x, z, r, n=28: [(x + r * math.sin(2 * PI * k / n), z + r * math.cos(2 * PI * k / n)) for k in range(n)]
CIRCLE = (-44.5, -35.0); Pa = Local(62, -23.1, -.201); PY = 57.0; Hc = Local(153, -33.6, -.582); Cu = Local(14, 26, -.665)                        # the grave circle; the frames of the palace, the House of Columns, the cult centre
Gr = Local(-48.7, -67.4, -.842); Va = Local(-37, -17, -1.0); Ra = Local(-24, -17, -.785); So = Local(-34.4, 11.7, .61); Nw = Local(-36, -107, -1.08); Nn = Local(-23, -100, 0.0); Mm = Local(4, -94.5, .25); Ga = Local(168.2, -62.8, .2455); De = Local(185, -41.3, .979); Be = Local(211.5, -69.9, .305)
for L, r, y in ((Gr, (3, 0, 15, 6.5), LC), (Va, (0, 0, 17, 11), 26.6), (Ra, (0, 0, 12, 7.5), 30.6), (So, (0, 0, 22, 16), 31.2), (Nw, (0, 0, 17, 10), 22.6), (Nn, (0, 0, 13, 18), 26.2), (Mm, (0, 0, 15, 8), 32), (Ga, (0, 0, 25, 9.2), 52.4), (De, (0, 0, 15.5, 8.2), 52.5), (Be, (0, 0, 9.6, 7), 52.5),
                (Cu, (0, 0, 11, 6), 36.6), (Cu, (-4.6, 8.2, 18, 21.6), 33), (Cu, (18, 2.8, 31, 14), 34), (Cu, (36.5, 3, 47.5, 14), 33), (Hc, (-10.2, 0, 16, 27), 52), (Hc, (19, -8, 31, 6), 52.6), (Pa, (-12, -5.2, 37, 11.1), PY - .1), (Pa, (11, 12.3, 21, 18), 51.4)): H.flat(L.rect(*r), y)
H.flat(disc(*CIRCLE, 15), LC, 2.0, .6); H.flat(disc(-189.5, -67, 13.5), 16.6, 4, .5); H.flat(Lg.rect(-3.6, .3, 3.4, 17), GATE + .8, 2, 0); H.flat([(190, -76), (207, -87), (199, -104), (180, -94)], 51.8, 9); H.flat([(217, -51), (226, -45), (229, -38), (217, -42)], 51.5, 6); H.flat([(206, -84), (217, -84), (217, -95), (206, -95)], 51.4, 6); H.flat([(203, -76), (209, -74), (207, -66), (200, -68)], 52.5)
[t.level(H) for t in TOMBS]
up = [Lg(0, 20) + (22.0,), Lg(0, 15) + (22.3,), Lg(0, .3) + (GATE + GY,), Lg(0, -4.5) + (23.9,), (-35.5, -60, 25), (-29, -49, 27), (-23, -36, 30), (-20, -26, 32), (-6, -12, 36), (10, -6, 41.6), (22, -14, 46), (27, -33, 50.5), (40, -41, 54.5), (47, -33, 56.4), (52.8, -28.2, PY - .05)]
for P, w in ((up, 4.4), ([(-256, -70, .6), (-207, -79, 10), (-162, -101), (-100, -113), (-80, -112, 19.5), Lg(0, 26) + (21.6,), Lg(0, 20) + (22.0,)], 5), ([(10, -6, 41.6), (24, 7, 44), (40, 21, 46.6), (58, 27, 48.8), (71, 15, 51), (74, -3, 51.4)], 3.4),
             ([(-6, -12, 36), (2, 2, 37), Cu(-6, -4) + (37.4,), Cu(8, -3) + (37.2,), Cu(22, -1.6) + (36.4,), Cu(33.6, -1) + (35,), Cu(33.6, 11) + (33,), Cu(28, 16.6) + (32.7,), Cu(18, 16) + (32.9,)], 2.8), ([Pa(-10, -3.2) + (PY - .05,), (67, -30.5, 57.4), (84, -28, 57.6), (103, -20.5, 56.6), (122, -20.5, 54.6), (131, -37, 52.8), (149, -44.5, 52.2), (168, -46.5, 52.3), (181, -52, 52.4), (196, -58, 52.5), (207, -62, 52.5), (208, -70, 52.5)], 2.8),
             ([(70, -226, .8), (110, -205), (160, -172), (190, -132), (183, -106, 47.5), (162, -82, 50.2), (150, -73, 51.2), (142, -70.6, 51.4), (131, -66.8, 51.8), (137, -60, 52), (149, -44.5, 52.2)], 3), ([(131, -66.8, 51.8), (110, -65.6, 52.4), (92, -67.5, 51.4), (70, -70.5, 49), (45, -73, 45.8), (32, -67, 44.6), (20, -56, 44.6), (20, -40, 46.4), (22, -14, 46)], 2.6),
             ([(-32.5, -55, 26), (-24, -66, 27.4), (-10, -74, 29), (4, -78, 31.4), (18, -73, 37), (20, -56, 44.6)], 2.6), ([(2, 2, 37), (-6, -3, 35), (-14.5, -4.3, 32.4), (-22, .4, 29.4), (-27.4, 2.2, 26.8), (-32, 4, 26.6)], 2.2), ([(2, 2, 37), (-4, 4, 34.2), (-9.6, 5.6, 31.3)], 2.2), ([(-213, -77), (-212, -45), (-158, -15), (-126, -9), (-92, -22), (-80, -60), (-80, -112)], 3), ([TOMBS[2].L(0, 40), (-166, -172), (-178, -135), (-166, -101)], 2.6)): H.road(list(P), w)
# ---- the circuit's line, the town on its left: from the bastion round by the west, the south and the new east end to the north gate; then the north wall, back to the gate
WEST = [(-52.5, -66.5), (-58, -63), (-66, -50), (-69, -43), (-70, -31), (-71, -22), (-65, -12), (-46, 14), (-43, 22), (-32, 36), (-11, 45), (12, 61), (29, 71), (36, 75), (48, 83), (59, 89), (66, 89), (78, 79), (86, 68), (96, 57), (107, 58), (147, 50), (160, 54), (184, 38), (196, -3), (196, -27), (209, -45), (219, -52), (228, -44), (234, -45), (246, -57), (229, -81), (224, -87), (214, -86), (209, -85), (193, -76), (178, -74), (165, -69.5), (155, -67), (145, -68.6), (139.6, -67.4)]
NORTH = [(144.5, -75.6), (138, -74), (118, -73), (92, -77), (76, -81), (56, -84), (45, -89), (28, -100), (6, -106), (-3, -113), (-12, -117), (-26, -114), (-33, -118.5), (-58, -115), (-59, -112), Lg(-4.8, 17), Lg(-4.8, 1.6)]
DOORS = []                                                                         # the cistern's entrance and the two sally ports
for p, w in (((201, -80.5), 2.6), ((211.5, -85.5), 2.2), ((223.5, -48), 2.2)): WEST, hole = notched(WEST, p, w); DOORS.append(hole)


def through(hole):
    """a doorway's own way: f(metres in from the wall's outer face, metres aside)"""
    (a, b), (c, d) = hole; L = math.dist(*hole); u = ((c - a) / L, (d - b) / L); return lambda s, t=0: ((a + c) / 2 + u[1] * s + u[0] * t, (b + d) / 2 - u[0] * s + u[1] * t)


WELL, NORTHERN, SOUTHERN = map(through, DOORS); slot = lambda f, a, b, w: [f(a, -w), f(b, -w), f(b, w), f(a, w)]; TOWN = WEST + NORTH
S.ground(H, [-262, -232, 345, 172], 2.4, lambda T: [("path", S.ways(T, H)), ("rock", (T.up(T.steep()) - 1.0) * 5), ("yard", T.inside(TOWN)), ("rock 2", T.inside(disc(104, -38, 15)) * .3), ("scrub", 2.2 * np.sin(T.X * .06 + 1.4 * np.sin(T.Z * .035)) * np.sin(T.Z * .05 + np.sin(T.X * .03)) - .9)], "turf",
         [t.hole() for t in TOMBS] + [slot(WELL, .5, 7.3, .9), slot(NORTHERN, .1, 6.2, .7), slot(SOUTHERN, .1, 6.2, .7)], {"path": "the roads and the great ramp, earth and small stones", "rock": "bare limestone", "yard": "the trodden ground inside the walls", "turf": "THE HILL of Mycenae between two higher ones, the ravine of the Chavos on its south-east: measured to 25 m, the summit, the ravine and the mounds added"})
# ---- the gate, in its own frame: one comes from +z, its outer face at z 0
def slab(name, pts, z0, z1, about=None, j=.0):
    M = Mesh(); M.rings([[(x, y, z0) for x, y in pts], [(x, y, z1) for x, y in pts]]); A(name, M.part(), about=about)
jw = 1.0
for s, nm in ((-1, "left"), (1, "right")): slab(f"jamb {nm}", [(s * W0, GY - .3), (s * (W0 + jw), GY - .3), (s * (W0 + jw), GY + GH), (s * W1, GY + GH)], -GD + .1, -.02, about="THE GATE: two upright monoliths, a threshold and a lintel of some twenty tonnes" if s < 0 else None)
slab("lintel", [(-2.62, GY + GH - .01), (2.62, GY + GH - .01), (2.62, GY + GH + .72), (1.2, GY + GH + .96), (0, GY + GH + 1.04), (-1.2, GY + GH + .96), (-2.62, GY + GH + .72)], -GD - .05, .06)
slab("threshold", [(-W0 - .5, GY - .4), (W0 + .5, GY - .4), (W0 + .5, GY + .06), (-W0 - .5, GY + .06)], -GD - .1, .25, about="the threshold, worn by carts")
LY = GY + GH + .96; TH = 3.35                                                        # the relief's foot, its height
# ---- the walls either side, their courses stepping in over the lintel to leave the triangle
def flank(nm, s):
    M = Mesh(); y = 0.6; top = lambda x: 9.0
    while y < 9.2:
        h = R.uniform(.72, .95); inner = 2.6 if y < GY + GH + .55 else max(.0, 1.96 * (1 - (y + h * .5 - LY) / (TH + .25)))
        if y >= LY + TH - .1: inner = 0
        u = inner
        while u < 9.0:
            w = R.uniform(1.1, 2.0); e = min(9.0, u + w)
            if 9.0 - e < .5: e = 9.0
            if y + h * .5 < top(e): block(M, *(sorted((s * (u + .012), s * (e - .012)))), y + .01, y + h - .01, -2.6, R.uniform(-.04, .04), .035)
            u = e
        y += h
    A(nm, M.part(), about="the walls of conglomerate, sawn and hammered into courses, stepping in over the lintel to take the weight off it" if s < 0 else None)
flank("gate wall left", -1); flank("gate wall right", 1)
courses("east wall", (-3.68, 17.5), (-3.68, 0.0), 1.2, .0, lambda u: 9.0, about="THE COURT before the gate: the citadel's wall on the left")
courses("bastion", (3.55, 0.0), (3.55, 14.8), 7.23, .0, lambda u: 9.0, about="THE BASTION on the right, 14.80 m long: from it one struck the attacker's unshielded side")
courses("inner wall left", (-1.95, -2.62), (-1.95, -6.5), 1.6, 1.0, lambda u: 5.4); courses("inner wall right", (2.3, -4.6), (2.3, -2.62), 1.4, 1.0, lambda u: 5.0); 

# ---- the relief
M = Mesh(); z = -.42
pt = [(-1.92, LY - .02), (1.92, LY - .02), (.34, LY + TH), (-.34, LY + TH)]
slab("relief slab", pt, -1.05, z, about="THE RELIEVING TRIANGLE, closed with a slab of grey limestone")
def ell(cx, cy, cz, a, b, c, tilt=0.0, n=14, m=8):
    ct, st = math.cos(tilt), math.sin(tilt); out = []
    for j in range(m + 1):
        t = math.pi * j / m; q = []
        for i in range(n): p = 2 * math.pi * i / n; x, y, w = a * math.sin(t) * math.cos(p), b * math.cos(t), c * math.sin(t) * math.sin(p); q.append((cx + x * ct - y * st, cy + x * st + y * ct, cz + w))
        out.append(q)
    M.rings(out)
def limb(pts, r0, r1, n=8):                                                         # a tapering limb through points, lying in the relief's plane
    out = []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = math.atan2(b[1] - a[1], b[0] - a[0]); r = r0 + (r1 - r0) * i / (len(pts) - 1)
        out.append([(x - math.sin(d) * r * math.cos(2 * math.pi * k / n), y + math.cos(d) * r * math.cos(2 * math.pi * k / n), z + .02 + r * .9 * math.sin(2 * math.pi * k / n)) for k in range(n)])
    M.rings(out)
for s in (-1, 1):                                                                   # the lionesses, rearing, hind paws on the ledge, forepaws on the altar
    f = lambda pts: [(s * x, LY + y) for x, y in pts]
    ell(s * 1.02, LY + 1.22, z + .02, .30, .74, .2, s * .42); ell(s * .74, LY + 1.76, z + .04, .3, .42, .23, s * .3); ell(s * 1.33, LY + .68, z + .03, .3, .36, .2, s * .3)
    limb(f([(.68, 1.98), (.6, 2.25), (.55, 2.42)]), .22, .17)                          # the neck, its top cut for the head
    limb(f([(.72, 1.62), (.5, 1.3), (.42, .98), (.3, .94)]), .14, .08); limb(f([(.86, 1.55), (.66, 1.2), (.56, .96), (.44, .93)]), .13, .08)
    limb(f([(1.36, .72), (1.5, .42), (1.32, .2), (1.34, .08), (1.16, .06)]), .19, .08); limb(f([(1.26, .6), (1.3, .32), (1.12, .14), (1.0, .07)]), .15, .07)
    limb(f([(1.5, .6), (1.68, .36), (1.72, .16), (1.6, .06)]), .06, .045)
for x0, x1, y0, y1, d in ((-.62, -.06, .0, .16, .2), (.06, .62, .0, .16, .2), (-.68, .68, .72, .9, .26), (-.34, .34, 2.18, 2.3, .22), (-.42, .42, 2.52, 2.66, .24)): M.rings([[(x0, LY + y, z - .05), (x1, LY + y, z - .05), (x1, LY + y, z + d), (x0, LY + y, z + d)] for y in (y0, y1)])
for s in (-1, 1): M.rings([[(s * .34 - w, LY + y, z - .05), (s * .34 + w, LY + y, z - .05), (s * .34 + w, LY + y, z + .16), (s * .34 - w, LY + y, z + .16)] for y, w in ((.14, .24), (.42, .13), (.74, .25))])   # the two altars, waisted
lathe = lambda prof: M.rings([[(r * math.cos(2 * math.pi * k / 14), LY + y, z + .04 + r * .85 * math.sin(2 * math.pi * k / 14)) for k in range(14)] for y, r in prof])
lathe([(.88, .13), (1.9, .185), (1.92, .24), (2.0, .27), (2.08, .22), (2.12, .25), (2.2, .25)])   # the column, wider at its head
for k in range(4): x = -.3 + .2 * k; M.rings([[(x + .09 * math.cos(2 * math.pi * i / 10), LY + 2.41 + .09 * math.sin(2 * math.pi * i / 10), zz) for i in range(10)] for zz in (z - .05, z + .2)])
A("lionesses", M.part(), about="THE LIONESSES, or the goddess's sphinxes: forepaws on an altar, a column between them, their heads -- of another stone, turned to whoever came -- long gone")

# ---- Grave Circle A
cx, cz, RC = 21.1, -31.1, 13.75; gy = lambda x, z: LC - GATE
up, cap = [], []; n = 58; a_g = math.atan2(3 - cx, -9 - cz)
for r in (RC, RC - 1.2):
    for k in range(n):
        a = 2 * math.pi * k / n
        if abs((a - a_g + math.pi) % (2 * math.pi) - math.pi) < .11: continue
        x, zz = cx + r * math.sin(a), cz + r * math.cos(a); up.append((x, zz, a, k))
for i in range(4): A(f"circle slabs {i + 1}", box(1.36 - .05 * i, .16, 1.75 + .08 * i, [at(x, r4(gy(x, q) - .45 - .08 * i), q, a) for j, (x, q, a, k) in enumerate(up) if j % 4 == i]), about="GRAVE CIRCLE A: two rings of upright slabs round the royal shaft graves of the 16th century BC" if i == 0 else None)
A("circle cover slabs", box(1.4, 1.5, .13, [at(cx + (RC - .6) * math.sin(a), gy(cx + (RC - .6) * math.sin(a), cz + (RC - .6) * math.cos(a)) + 1.28, cz + (RC - .6) * math.cos(a), a) for i, (x, q, a, k) in enumerate(c for c in up[: len(up) // 2] if c[3] % 9 < 5)]), about="the slabs that covered the ring, where they are left")
GR = [(-5.5, 4, 3.0, 3.5, .3), (1.5, 6, 2.2, 3.0, .1), (5.8, 1.5, 2.9, 3.4, -.2), (-1.0, -2.0, 4.1, 6.4, 1.4), (4.6, -6.0, 2.9, 6.0, 1.2), (-6.4, -5.0, 2.2, 3.4, .2)]
kerb = [];
for x, q, w, l, a in GR:
    for u, v, L, yw in ((w / 2, 0, l, 0), (-w / 2, 0, l, 0), (0, l / 2, w, math.pi / 2), (0, -l / 2, w, math.pi / 2)): px, pz = cx + x + u * math.cos(a) + v * math.sin(a), cz + q - u * math.sin(a) + v * math.cos(a); kerb.append((L, at(px, gy(px, pz) - .2, pz, a + yw)))
for i, L in enumerate(sorted({k[0] for k in kerb})): A(f"grave kerbs {i + 1}", box(.4, r4(L + .4), .5, [p for l, p in kerb if l == L]), about="THE SHAFT GRAVES, six of them, marked by their kerbs: nineteen people and fifteen kilos of gold lay in them" if i == 0 else None)
st = [(cx + x, cz + q + .2, a) for x, q, w, l, a in GR]
A("stelae", {"type": "screen", "outline": [[-.5, 0], [.5, 0], [.47, 1.45], [.2, 1.6], [-.2, 1.6], [-.47, 1.45]], "t": .16, "at": [at(x, gy(x, q) - .15, q, a) for x, q, a in st]}, about="gravestones, carved with chariots and spirals on the real ones")

# ---- the walls
thick = lambda s: 3.8 + 2.7 * smooth((s - 14) / 20) - 1.5 * smooth((s - 150) / 20) + .8 * smooth((s - 420) / 20); high = lambda s, go, gi: max(gi + 2.5, min(go + 7.4, gi + 6.5))
at_well = sum(math.dist(a, b) for a, b in zip(WEST, WEST[1:WEST.index(DOORS[0][1]) + 1])); west = circuit(WEST, lambda s: thick(s) + 2.2 * smooth(1 - abs(s - at_well) / 16), lambda s, go, gi: UP if s < 4 else high(s, go, gi), H.f); north = circuit(NORTH, 6.0, lambda s, go, gi: high(s, go, gi), H.f)
north = [(*c[:2], UP if c[5] > north[-1][5] - 17 else max(c[2], UP - .28 * (north[-1][5] - 17 - c[5])), *c[3:]) for c in north]
wall(S, "west and south wall", west, [(*DOORS[0], 3.1), (*DOORS[1], 2.4), (*DOORS[2], 2.4)], about="THE CYCLOPEAN WALL, some 900 m round the hill, that later Greeks said giants had built: limestone boulders, 4 to 8 m thick. The west side was pushed out about 1250 BC to take in the kings' graves, the east end added about 1200 for the sake of the water")
wall(S, "north wall", north)
for k, (C, s, way) in enumerate(((west, 96, 1), (west, 222, -1), (west, 330, 1), (west, 470, 1), (west, west[-1][5] - 22, -1), (north, 30, 1), (north, 118, -1), (north, north[-1][5] - 42, 1))): steps_up(S, f"wall stair {k + 1}", C, s, way, about="stairs of rough stones up to the walk" if not k else None)
g = Mesh().box(.3, -1.35, 8.1, 2.5, GATE + 8.6, UP); g.box(7.16, 7.35, 6.3, 13.9, GATE + 8.6, UP - .004).box(7.0, -.6, 5.6, 2.2, GATE + 8.7, UP - .008); S.put("gate walk", Lg.put(g).part(walked=True), CLAY, "the walk over the gate and out on the bastion, joining the walls either side")
S.more("breastwork", *[Lg.at(x, UP - .12, z, a) for x, z, a in [(-3.6 + 1.2 * k, -.35, 0) for k in range(6)] + [(4.0, .9 + 1.2 * k, PI / 2) for k in range(12)] + [(4.3 + 1.2 * k, 14.3, 0) for k in range(6)] + [(10.3, .9 + 1.2 * k, PI / 2) for k in range(12)]])
S.leaf("plain", *[(x, GATE + GY + .07, z) for x, z in [Lg(0, -1.6)]][0], Lg.yaw, 2.74, GH - .1, color="#6a4a2f", accent="#8a6a3a", leaves=2, front=-150)
# ---- the north gate, between the two walls' ends; the sally ports; the way down to the water
M = Mesh(); ng = Local(142.3, -71.3, PI / 2 + .12); y = 51.35; [M.box(g * 1.62, 0, 1.64, 2.2, y - 1.5, y + 2.35) for g in (-1, 1)]; M.box(0, 0, 4.9, 2.4, y + 2.35, y + 3.05).box(0, 0, 4.4, 2.0, y + 3.04, y + 5.6).box(0, 0, 1.7, 2.2, y - .6, y + .06); S.put("north gate", ng.put(M).part(walked=True), CONGLOMERATE, "THE NORTH GATE, the back door: two uprights and a lintel, built like the great one without its carving; a double door of wood"); S.leaf("plain", ng(0, .2)[0], y + .07, ng(0, .2)[1], ng.yaw, 1.58, 2.25, color="#6a4a2f", accent="#523822", leaves=2)
for nm, f, o in (("north sally port", NORTHERN, 51.4), ("south sally port", SOUTHERN, 51.5)): tunnel(S, nm, [(*f(7.2), 52.4), (*f(4.6), 52.4), (*f(.9), o + .1), (*f(-.6), o + .1)], 1.2, 2.3, about="THE SALLY PORTS of the east end, narrow passages through the wall under stones leaning together" if f is NORTHERN else None)
a, b = WELL(7.6), WELL(-2.6); e = (WELL(0, -1)[0] - WELL(0)[0], WELL(0, -1)[1] - WELL(0)[1]); e = e if e[0] < 0 else (-e[0], -e[1]); c = (b[0] + e[0] * 7.2, b[1] + e[1] * 7.2); o = (WELL(0)[0] - WELL(1)[0], WELL(0)[1] - WELL(1)[1]); far = lambda s: (c[0] + o[0] * s, c[1] + o[1] * s)
tunnel(S, "cistern passage", [(*WELL(8.6), 52.45), (*a, 52.45), (*WELL(-1.2), 46.2), (*b, 46.2), (*[b[i] + e[i] * 1.2 for i in (0, 1)], 46.2), (*[c[i] - e[i] * 1.2 for i in (0, 1)], 42.3), (*c, 42.3), (*far(1.2), 42.3), (*far(15), 34.4), (*far(18.2), 34.4)], 1.5, 2.5, about="THE WAY TO THE WATER: some ninety steps under the wall and out below the hill, in three flights, 18 m down to a cistern fed by a pipe from a spring: about 1200 BC, so that the citadel could be besieged")
w = Local(*far(18.3), math.atan2(*o)); S.put("cistern end", w.put(Mesh().box(0, 1.35, 2.6, .5, 32.6, 37.6).box(-1.0, .2, .5, 2.4, 32.6, 37.6).box(1.0, .2, .5, 2.4, 32.6, 37.6).box(0, .2, 2.5, 2.6, 37.1, 37.7).box(0, .4, 1.6, 2.0, 32.6, 33.0)).part(), CYCLOPEAN); S.D.add("cistern water", flow([(0, 34.15, 0)], kind="basin", pts=[r4(v) for u, t in ((-.75, 0), (.75, 0), (.75, 1.1), (-.75, 1.1)) for v in w(u, t)]), about="the cistern, a shaft some metres deep, full to the brim of its steps")
plug = Local(*WELL(.2), math.atan2(*o)); S.put("cistern gate", plug.put(Mesh().box(0, -.35, 2.5, 1.3, 50.6, 56.0)).part(), CYCLOPEAN)
# ---- what holds the terraces
arc = lambda r, a, b, n=14: [(CIRCLE[0] + r * math.sin(a + (b - a) * k / n), CIRCLE[1] + r * math.cos(a + (b - a) * k / n)) for k in range(n + 1)]
retaining(S, "circle terrace wall", arc(16.9, .25, 2.3), about="the wall that carries the great ramp past the graves"); retaining(S, "palace terrace wall", [Pa(-13, -1), Pa(-13, 5), Pa(-13, 12.4), Pa(-4, 12.6)], about="the terraces of the palace, cut and filled in the summit"); retaining(S, "south terrace wall", [Pa(9, 19.6), Pa(23, 19.6)]); retaining(S, "cult centre wall", [Cu(-5.4, 7.6), Cu(6, 7.5), Cu(16.5, 7.4)]); retaining(S, "cult centre lower wall", [Cu(-6, 22.4), Cu(8, 22.4), Cu(20, 21.8)])
# ---- the houses by the gate and the ramp
jars = lambda L, y, *p: S.more("pithoi", *[L.at(u, y + .05, v, u) for u, v in p]); bench = lambda L, y, *p: S.more("clay benches", *[L.at(u, y + .05, v, a) for u, v, a in p])
set_ = lambda nm, L, y, *p: S.more(nm, *[L.at(u, y + .05, v, *a) for u, v, *a in p]); 
house(S, "Granary", Gr, LC, 3.2, (3, 9, 15), (0, 3.2, 6.5), ("AB", "DD"), (("D", "s", 1.3, 2.05, .8), ("A", "D", 1.0, 2.0, .3, False), ("B", "D", 1.0, 2.0, .7, False)), about="THE GRANARY, by the gate: jars of burnt wheat and barley lay in it; more likely a guardhouse"); jars(Gr, LC, (4, 1), (5.1, .95), (6.2, 1), (7.4, 1), (10, 1), (11.2, 1), (12.4, .95), (14, 1)); set_("stools", Gr, LC, (7, 5.4), (9.2, 5.5)); set_("tables", Gr, LC, (8.1, 5.5))
house(S, "House of the Warrior Vase", Va, 26.6, 3.1, (0, 5.8, 11.4, 17), (0, 3.4, 7.2, 11), ("AAB", "DEB", "FGH"), (("B", "e", 1.3, 2.05, .3), ("A", "B", 1.1), ("A", "D", 1.0, 2.0, .2, False), ("A", "E", 1.0, 2.0, .7, False), ("D", "F", 1.0, 2.0, .5, False), ("E", "G", 1.0, 2.0, .5, False), ("B", "H", 1.0, 2.0, .5, False)), about="THE HOUSE OF THE WARRIOR VASE, where the mixing bowl with its marching soldiers was found: cellars, the rooms over them lost"); jars(Va, 26.6, (.9, 8.2), (.9, 9.4), (2.2, 10.1), (3.5, 10.1), (7, 10.1), (8.3, 10.1), (12.4, 10.1), (13.7, 10.1)); set_("tables", Va, 26.6, (14.2, 2.4)); set_("stools", Va, 26.6, (13.2, 3.4), (15.2, 3.3)); set_("looms", Va, 26.6, (8.6, 6.5, 0)); set_("webs", Va, 26.6, (8.6, 6.5, 0)); set_("jars", Va, 26.6, (1, 5), (1.5, 4.5), (1.1, 6.2), (14.2, 6.2))
mix = Va.at(14.2, 26.6 + .81, 2.4); S.put("warrior vase", Mesh().lathe([(.1, 0), (.1, .03), (.2, .16), (.25, .3), (.25, .36), (.28, .4)], 16).part(at=[mix]), "#d9b98a", "the Warrior Vase itself, 40 cm high (now in Athens)")
house(S, "Ramp House", Ra, 30.6, 3.0, (0, 5.5, 12), (0, 4, 7.5), ("AB", "DB"), (("B", "s", 1.2), ("A", "B", 1.0), ("A", "D", 1.0, 2.0, .5, False)), about="THE RAMP HOUSE under the great ramp, where scraps of a fresco of bull-leapers lay"); set_("beds", Ra, 30.6, (1.1, 6.1, 0)); set_("blankets", Ra, 30.6, (1.1, 6.1, 0)); set_("hearths", Ra, 30.6, (8.8, 3.6)); set_("embers", Ra, 30.6, (8.8, 3.6)); set_("jars", Ra, 30.6, (11, 6.6), (10.5, 6.8), (6.5, 6.8)); set_("stools", Ra, 30.6, (7.4, 3.4, 1.5), (9.9, 4.6, .7))
house(S, "South House", So, 31.2, 3.2, (0, 5.5, 11, 16.5, 22), (0, 5, 11, 16), ("ABBD", "EFFG", "HIJK"), (("F", "B", 1.3, 2.05, .5, False), ("B", "A", 1.0), ("B", "D", 1.0), ("F", "E", 1.0, 2.0, .5, False), ("F", "G", 1.0, 2.0, .5, False), ("E", "H", 1.0), ("F", "I", 1.0, 2.0, .2), ("G", "K", 1.0), ("K", "J", 1.0, 2.0, .5, False), ("G", "e", 1.4)), about="THE SOUTH HOUSE, large and well built, its clay walls once framed in timber; stores on its lower side"); jars(So, 31.2, (1, 15), (2.3, 15), (3.6, 15), (6.6, 15), (7.9, 15), (9.2, 15), (12.2, 15), (13.5, 15), (17.6, 15), (19, 15)); set_("hearths", So, 31.2, (11, 8)); set_("embers", So, 31.2, (11, 8)); bench(So, 31.2, (7, 10.35, 0), (8, 10.35, 0), (9, 10.35, 0)); set_("looms", So, 31.2, (2.8, 10.3, PI)); set_("webs", So, 31.2, (2.8, 10.3, PI)); set_("beds", So, 31.2, (20.8, 1.7, 0), (1.1, 1.7, 0)); set_("blankets", So, 31.2, (20.8, 1.7, 0), (1.1, 1.7, 0)); set_("tables", So, 31.2, (13.8, 9.8)); set_("cups", So, 31.2, (20.9, 9.9), (20.5, 10.2))
# ---- the cult centre
house(S, "Tsountas' Shrine", Cu, 36.6, 3.4, (0, 7, 11), (0, 6), ("AB",), (("B", "e", 1.3), ("A", "B", 1.2, 2.05, .5, False)), look=WHITE, about="THE CULT CENTRE. Tsountas' Shrine: a plastered altar like a horseshoe with a runnel for what was poured, a block of stone before it")
S.put("horseshoe altar", Cu.put(Mesh().lathe([(1.0, 36.6), (1.0, 36.98), (.86, 37.0), (.84, 36.86)], 20, 2.6, 3.0).box(4.1, 3.0, .5, .5, 36.6, 37.1)).part(), WHITE)
house(S, "House of the Fresco", Local(*Cu(-4.6, 10.1), Cu.yaw), 33, 3.2, (0, 2.6, 8.4, 11), (0, 3.2, 7.6, 11), ("AAD", "EBD", "FBD"), (("A", "n", 1.2), ("A", "B", 1.2, 2.05, .6, False), ("B", "E", .9, 1.9, .3, False), ("B", "D", .9, 1.9, .3, False), ("E", "F", .9, 1.9, .5, False)), look=WHITE, about="THE HOUSE OF THE FRESCO: a vestibule, a room with an oval hearth and a bench-altar in the corner under the painting of two goddesses, a little shrine behind, where an ivory head lay")
Fr = Local(*Cu(-4.6, 10.1), Cu.yaw); S.put("fresco altar", Fr.put(Mesh().box(7.3, 10.15, 1.5, .9, 33.04, 34.0)).part(), WHITE); S.put("fresco of the goddesses", {"type": "box", "width": 2.8, "length": .03, "height": 2.0, "at": [Fr.at(6.55, 34.05, 10.63, PI)]}, None); S.rules.append({"parts": ["fresco of the goddesses"], "pattern": "painted/mycenae goddesses", "align": "part", "whole": True}); S.put("oval hearth", {**Mesh().lathe([(1.0, 0), (1.0, .18), (.8, .2), (.76, .1)], 20).part(at=[Fr.at(5.4, 33.04, 6.9)])}, WHITE); bench(Fr, 33, (.75, 6.2, PI / 2), (.75, 5.2, PI / 2)); set_("jars", Fr, 33, (10.3, 1), (10.3, 2), (9.8, 10.2), (.8, 10.2), (1.6, 10.3))
Te = Local(*Cu(9.4, 10.2), Cu.yaw); house(S, "Temple", Te, 33, 3.6, (0, 7), (0, 3, 8.2, 10), ("A", "B", "D"), (("A", "n", 1.3), ("A", "B", 1.2, 2.05, .5, False), ("B", "D", .9, 1.9, .9, False)), look=WHITE, about="THE TEMPLE, or Room with the Idols: a low dais in the middle, stepped benches at the back where clay figures with raised arms and coiled snakes stood, a closet behind for those no longer wanted")
S.put("temple benches", Te.put(Mesh().box(2.5, 7.6, 4.2, .5, 33.04, 34.1).box(2.0, 7.15, 3.0, .5, 33.04, 33.7).box(3.5, 5.2, 1.6, 1.3, 33.04, 33.2)).part(), WHITE)
idol = Mesh().lathe([(.13, 0), (.11, .1), (.085, .24), (.11, .34), (.05, .4), (.065, .5), (.075, .56), (.02, .6)], 10); [idol.rings([[(g * (x + d), y, e_) for d, e_ in ((-.018, -.018), (.018, -.018), (.018, .018), (-.018, .018))] for x, y in ((.08, .31), (.17, .3), (.19, .46))]) for g in (-1, 1)]
S.put("idols", idol.part(at=[Te.at(u, 34.1, 7.6, PI + .2 * math.sin(u * 5)) for u in (.9, 1.5, 2.2, 2.9, 3.6, 4.4)] + [Te.at(u, 33.7, 7.1, PI) for u in (1.0, 2.1, 3.1)] + [Te.at(1 + .8 * k, 33.05, 9.1, k) for k in range(6)]), "#a8563a"); S.put("clay snakes", Mesh().lathe([(.16, 0), (.17, .03), (.12, .06), (.12, .09), (.06, .1), (.05, .14), (.02, .15)], 12).part(at=[Te.at(u, 34.1, 7.45) for u in (1.2, 3.25)] + [Te.at(6, 33.05, 4)]), "#b98a5a")
house(S, "Tsountas' House", Cu, 34, 3.2, (18.6, 22.6, 27, 30.6), (3.2, 7.4, 11.4, 13.6), ("AAB", "DEF", "DGG"), (("A", "n", 1.3, 2.05, .6), ("A", "B", 1.0), ("A", "E", 1.2, 2.05, .9, False), ("E", "D", 1.0, 2.0, .5, False), ("E", "F", 1.0, 2.0, .5, False), ("E", "G", 1.0, 2.0, .5, False)), about="TSOUNTAS' HOUSE, the priests' perhaps, round its own hall"); set_("hearths", Cu, 34, (24.8, 9.2)); set_("embers", Cu, 34, (24.8, 9.2)); jars(Cu, 34, (23.6, 12.7), (28.8, 12.7), (29.7, 12.7), (19.6, 12.7)); set_("beds", Cu, 34, (29.5, 4.9, 0)); set_("blankets", Cu, 34, (29.5, 4.9, 0)); set_("tables", Cu, 34, (20.7, 4.4))
house(S, "House of the High Priest", Cu, 33, 3.1, (37, 41, 47), (3.5, 8, 13), ("AB", "DB"), (("A", "w", 1.2), ("A", "B", 1.0), ("A", "D", 1.0, 2.0, .5, False)), about="THE SOUTH-EAST HOUSE beside it, called the High Priest's"); set_("hearths", Cu, 33, (44, 8)); set_("embers", Cu, 33, (44, 8)); set_("jars", Cu, 33, (46, 12), (45.4, 12.2), (38, 12), (38.6, 12.3)); set_("stools", Cu, 33, (42.4, 7.4), (45.5, 9))
S.put("court altar", {"type": "column", "radius": .8, "height": .75, "sides": 20, "at": [at(*[(x, 33.0 - .15, z) for x, z in [Cu(17.2, 17.5)]][0])]}, WHITE, "the round altar of the court where the processional way ends")
# ---- the palace
W_ = ("stone/plaster", ["#dcb98c", "#cfa97a", "#e6c89e", "#b08c60"]); CR, LR = 30.05, 4.95
house(S, "Palace", Pa, PY, 5.0, (-11.6, -4, 0, 15, 19, 23.4, 36.7), (-5.0, -1.2, 5.4, 11.1), ("NNNNN.", "TTcPVM", "AAcPVM"), (("N", "w", 1.9, 2.5), ("N", "c", 1.8, 2.5, .75, False), ("P", "c", 9.6, 4.3, .5, False), ("P", "V", 1.9, 2.9, .5), ("V", "M", 1.9, 2.9, .5, False), ("A", "T", 1.5, 2.4, .5), ("A", "c", 1.8, 2.5, .5, False), ("A", "s", 1.8, 2.5, .99, False)), t=.8, high={"N": 3.5, "T": 3.7, "A": 3.5, "c": 3.3}, sky=[(CR - 2.1, LR - 2.1, CR + 2.1, LR + 2.1)], look=W_, about="THE PALACE on the top of the hill, rebuilt about 1350 BC: the north corridor with its porch, a guest's or throne room, the GREAT COURT open to the sky, and the megaron")
S.put("court floor", Pa.put(Mesh().box(7.5, 4.95, 14.1, 11.4, PY, PY + .07)).part(walked=True), ("painted/mycenae floor", "knossos-ochre"), "the court's floor, painted plaster in squares", scale=1); S.put("megaron floor", Pa.put(Mesh().box(CR, LR, 12.3, 11.3, PY, PY + .07).box(21.2, LR, 3.5, 11.3, PY, PY + .068)).part(walked=True), ("painted/mycenae floor", "knossos-ochre"), "the megaron's floor, 12.95 by 11.50 m: gypsum round the edge, painted squares within")
pc = lambda *p: [(x, PY + .06, z) for x, z in [Pa(*q) for q in p]]; cols = []
for nm, pts, h_, r in (("porch columns", pc((15, 2.6), (15, 7.3)), 4.25, .3), ("megaron columns", pc(*[(CR + a * 2.75, LR + b * 2.75) for a in (-1, 1) for b in (-1, 1)]), 4.9, .32), ("corridor column", pc((-9, -3.1)), 3.4, .24)): cols.append(columns(S.D, nm, pts, h_, r, {"porch columns": "two columns between the walls' ends, of wood, narrowing downward", "megaron columns": "THE MEGARON, the king's hall: a great round hearth between four columns sheathed in bronze"}.get(nm)))
S.put("royal hearth", Mesh().lathe([(1.85, 0), (1.85, .14), (1.72, .16), (1.72, .24), (1.4, .26), (1.36, .12)], 36).part(at=[Pa.at(CR, PY + .06, LR)]), ("painted/minoan spirals", "knossos-ochre"), "the hearth, 3.7 m across, its rim painted with flames and spirals ten times over"); S.put("royal embers", Mesh().lathe([(1.37, .1), (.8, .2), (.1, .26)], 24).part(at=[Pa.at(CR, PY + .06, LR)]), "#2c2622")
L_ = Mesh(); [L_.box(CR + a * 2.3, LR + b * 2.3, .3, .3, PY + 5.1, PY + 6.7) for a in (-1, 1) for b in (-1, 1)]; [L_.box(CR + a * 2.3, LR, .2, 4.4, PY + 5.1, PY + 5.5).box(CR, LR + a * 2.3, 4.4, .2, PY + 5.1, PY + 5.5) for a in (-1, 1)]; S.put("lantern", Pa.put(L_).part(), TIMBER, "the raised roof over the hearth, for light and smoke"); S.put("lantern roof", Pa.put(Mesh().box(CR, LR, 5.6, 5.6, PY + 6.68, PY + 6.95)).part(), CLAY)
T_ = Mesh().box(CR, 9.95, 1.7, 1.5, PY + .05, PY + .3).box(CR, 10.15, .7, .6, PY + .3, PY + .78).box(CR, 10.42, .7, .1, PY + .78, PY + 1.7); S.put("throne", Pa.put(T_).part(), WHITE, "the throne's place, in the middle of the wall on the right: its seat is lost down the ravine")
fr = [(CR - 3.75, 10.66, PI), (CR + 3.45, 10.66, PI), (CR - 3.2, -.76, 0), (CR + 3.2, -.76, 0), (36.26, LR, -PI / 2)]; S.put("megaron frieze", {"type": "box", "width": 5.4, "length": .03, "height": 1.8, "at": [Pa.at(u, PY + 1.5, v, a) for u, v, a in fr]}, ("painted/mycenae horses", "knossos-ochre"), "the walls' paintings after their fragments: horses and grooms, a battle before a palace")
S.put("spiral friezes", Pa.put(Mesh().box(CR, -.765, 12.3, .03, PY + 3.5, PY + 3.95).box(CR, 10.665, 12.3, .03, PY + 3.5, PY + 3.95).box(21.2, -.765, 3.5, .03, PY + 2.6, PY + 3.05).box(21.2, 10.665, 3.5, .03, PY + 2.6, PY + 3.05)).part(), ("painted/minoan spirals", "knossos-ochre"))
dado = Mesh(); [dado.box(CR, v, 12.3, .03, PY + .07, PY + 1.3) for v in (-.77, 10.67)]; S.put("dado", Pa.put(dado).part(), ("stone/marble", ["#8d6a58", "#7d5b4b", "#a58672", "#c9b8a0"]))
S.put("court courses", Pa.put(Mesh().box(7.5, 11.52, 15.9, .1, PY - 5.4, PY + 1.2)).part(), POROS, "dressed limestone below the court's south side")
M = Mesh(); [M.box(10.3 - .33 * k, 12.95, .36, 2.5, PY - 6.6, 51.4 + .2 * (k + 1)) for k in range(28)]; M.box(-1.2, 12.95, 5.4, 2.5, PY - 7, PY + .03); M.box(4.3, 14.45, 12.3, .5, PY - 7, PY - 2.3); S.put("grand staircase", Pa.put(M).part(walked=True), POROS, "THE GRAND STAIRCASE from the south terrace up to the court: 28 steps (22 of the lower flight are left)")
bench(Pa, PY, (-8.2, 10.4, 0), (-7.2, 10.4, 0), (-6.2, 10.4, 0)); set_("stools", Pa, PY, (-9.6, 1.6, 1), (-9.6, 3, 1.2)); set_("tables", Pa, PY, (-8, 2.3, PI / 2)); set_("cups", Pa, PY + .76, (-8, 2), (-7.9, 2.6), (-8.1, 2.9)); set_("stirrup jars", Pa, PY, (17, 10.3), (17.5, 10.4), (16.5, 10.3)); S.put("libation table", Pa.put(Mesh().box(16.1, 9.9, 1.0, .7, PY + .05, PY + .3)).part(), WHITE)
# ---- the east wing
house(S, "House of Columns", Hc, 52, 3.4, (0, 4, 12, 16), (0, 6.6, 9.6, 18.6, 23, 27), ("AMB", "APB", "ccc", "DEF", "GHI"), (("c", "e", 1.7, 2.4), ("P", "c", 5.2, 2.9, .5, False), ("P", "M", 1.5, 2.3), ("c", "A", 1.0, 2.05, .1), ("c", "B", 1.0, 2.05, .9), ("c", "D", 1.0, 2.05, .1, False), ("c", "E", 1.4, 2.05, .5, False), ("c", "F", 1.0, 2.05, .9, False), ("D", "G", 1.0, 2.0, .5, False), ("E", "H", 1.0, 2.0, .5, False), ("F", "I", 1.0, 2.0, .5, False)), high={"c": 3.1}, about="THE HOUSE OF COLUMNS, the largest of the palace's east wing: a hall with its porch on a court with columns on three sides, stores below; a clay tablet and jars with painted signs came from it")
g = Mesh(); [g.box(u, v, a, b, 54.72, 54.98) for u, v, a, b in ((1.5, 14.1, 2.3, 8.3), (14.5, 14.1, 2.3, 8.3), (8, 17.1, 10.7, 2.3))]; S.put("colonnade roof", Hc.put(g).part(), CLAY)
cols.append(columns(S.D, "court columns", [(x, 52.05, z) for x, z in [Hc(*p) for p in ((2.5, 10.6), (2.5, 13.3), (2.5, 16.1), (5.3, 16.1), (8, 16.1), (10.7, 16.1), (13.5, 16.1), (13.5, 13.3), (13.5, 10.6))]], 2.7, .19, "the columns of the court, nine of them, painted red")); cols.append(columns(S.D, "house porch columns", [(x, 52.05, z) for x, z in [Hc(6.9, 9.6), Hc(9.1, 9.6)]], 2.84, .2))
set_("hearths", Hc, 52, (8, 3.4)); set_("embers", Hc, 52, (8, 3.4)); jars(Hc, 52, *[(u, 26.1) for u in (1, 2.3, 5.2, 6.5, 7.8, 9.1, 10.4, 13.2, 14.5)], (.9, 24.4), (15.1, 24.4)); set_("stirrup jars", Hc, 52, *[(5 + .5 * k, 19.5) for k in range(7)]); set_("beds", Hc, 52, (1.1, 1.7, 0), (14.9, 1.7, 0)); set_("blankets", Hc, 52, (1.1, 1.7, 0), (14.9, 1.7, 0)); set_("looms", Hc, 52, (2, 8.7, PI)); set_("webs", Hc, 52, (2, 8.7, PI)); set_("tables", Hc, 52, (10.6, 3, PI / 2)); set_("stools", Hc, 52, (6, 2.2), (6, 4.6), (9.4, 5.6))
house(S, "Workshops", Hc, 52, 3.0, (-10.2, -6.6, -4.5, -.9), (6, 12, 18, 24), ("AgB", "DgE", "FgH"), (("g", "s", 1.3, 2.05, .5, False), ("g", "n", 1.3, 2.05, .5, False), *[(q, "g", 1.0, 2.0, .5, q in "AE") for q in "ABDEFH"]), about="THE ARTISANS' WORKSHOPS: rooms either side of a passage, where chips of ivory, gold leaf, blue stones and unfinished work were left")
set_("tables", Hc, 52, *[(u, v, PI / 2) for u in (-9.3, -1.8) for v in (8.6, 14.8, 20.8)]); set_("stools", Hc, 52, *[(u, v, .3) for u in (-8.2, -2.9) for v in (8.2, 15.2, 21.2)]); set_("jars", Hc, 52, (-9.5, 11), (-1.6, 17.2), (-9.5, 23.1)); S.put("work in hand", Mesh().box(0, 0, .16, .1, 0, .05).box(.3, .1, .05, .22, 0, .05).lathe([(.05, 0), (.06, .05), (.03, .09)], 8, -.3, .05).part(at=[Hc.at(u, 52 + .81, v, v) for u in (-9.3, -1.8) for v in (8.4, 14.6, 21)]), "#e9dfc6", "ivory, gold and stone under the craftsmen's hands")
house(S, "East house", Hc, 52.6, 3.0, (19, 25, 31), (-8, -2, 6), ("AB", "DD"), (("D", "w", 1.3), ("D", "A", 1.0), ("D", "B", 1.0)), about="a dwelling by the east wall"); set_("hearths", Hc, 52.6, (25, 2)); set_("embers", Hc, 52.6, (25, 2)); set_("beds", Hc, 52.6, (20, -6.3, 0), (29.9, -6.3, 0)); set_("blankets", Hc, 52.6, (20, -6.3, 0), (29.9, -6.3, 0)); set_("jars", Hc, 52.6, (30, 5), (29.4, 5.2), (20, 5.2)); set_("looms", Hc, 52.6, (28, .9 + 4, PI)); set_("webs", Hc, 52.6, (28, 4.9, PI))
house(S, "Building Gamma", Ga, 52.4, 3.0, (0, 3.7, 7.2, 10.7, 14.2, 17.7, 21.3, 25), (0, 5.4, 9.2), ("ABDEFGH", "JJJJJJJ"), (("J", "s", 1.3, 2.05, .4), *[(q, "J", 1.0, 2.0, .5, False) for q in "ABDEFGH"]), about="THE NORTH STORES (Building Gamma): seven magazines on a corridor inside the north wall"); jars(Ga, 52.4, *[(x + d, 1.1) for x in (0, 3.7, 7.2, 10.7, 14.2, 17.7, 21.3) for d in (1.05, 2.4)], *[(x + .95, 2.6) for x in (3.7, 10.7, 17.7)])
house(S, "Building Delta", De, 52.5, 3.0, (0, 5.2, 10.4, 15.5), (0, 4.1, 8.2), ("ABD", "EFG"), (("A", "n", 1.2), ("A", "B", 1.0, 2.0, .5, False), ("B", "D", 1.0, 2.0, .5, False), ("A", "E", 1.0, 2.0, .5, False), ("B", "F", 1.0, 2.0, .5, False), ("D", "G", 1.0, 2.0, .5, False)), about="BUILDING DELTA, stores at the joint of the old wall and the new"); jars(De, 52.5, (1, 7.2), (2.3, 7.2), (6.4, 7.2), (7.8, 7.2), (11.6, 7.2), (13, 7.2), (14.5, 7.2)); set_("jars", De, 52.5, (14.6, 1), (14.1, .9), (9.4, 1))
house(S, "Building Beta", Be, 52.5, 2.9, (0, 4.8, 9.6), (0, 3.4, 7), ("AB", "DD"), (("D", "s", 1.2), ("D", "A", 1.0, 2.0, .5, False), ("D", "B", 1.0, 2.0, .5, False)), about="a guardhouse by the way to the water"); set_("beds", Be, 52.5, (1, 1.6, 0), (2.4, 1.6, 0)); set_("blankets", Be, 52.5, (1, 1.6, 0), (2.4, 1.6, 0)); set_("tables", Be, 52.5, (6.5, 4.6)); set_("jars", Be, 52.5, (5.6, 1), (6.1, .9), (8.8, 1))
# ---- the north-west quarter
house(S, "North-west building", Nw, 22.6, 3.1, (0, 5.5, 11, 17), (0, 5, 10), ("ABD", "EFG"), (("D", "e", 1.2), ("D", "B", 1.0), ("B", "A", 1.0, 2.0, .5, False), ("A", "E", 1.0, 2.0, .5, False), ("B", "F", 1.0, 2.0, .5, False), ("D", "G", 1.0, 2.0, .5, False)), about="THE NORTH-WEST QUARTER: six cellars in the angle of the wall"); jars(Nw, 22.6, (1, 9), (2.3, 9), (3.6, 9), (6.6, 9), (8, 9), (9.5, 9)); set_("looms", Nw, 22.6, (14, 9.1, PI)); set_("webs", Nw, 22.6, (14, 9.1, PI)); set_("tables", Nw, 22.6, (14, 1.2))
house(S, "Building N", Nn, 26.2, 3.1, (0, 4.3, 8.6, 13), (0, 5, 18), ("AAA", "BDE"), (("E", "e", 1.2, 2.05, .8), ("A", "B", 1.0, 2.0, .5, False), ("A", "D", 1.0, 2.0, .5, False), ("A", "E", 1.0, 2.0, .5, False)), about="three long cellars of a storehouse"); jars(Nn, 26.2, *[(u, 7 + 1.35 * k) for u in (1, 5.3) for k in range(8)]); set_("tables", Nn, 26.2, (3, 1.3), (9, 1.3)); set_("stirrup jars", Nn, 26.2, *[(9.4, 8 + .6 * k) for k in range(10)])
house(S, "Building M", Mm, 32, 3.2, (0, 5, 10, 15), (0, 4.6, 8), ("ABD", "EEE"), (("E", "s", 1.4, 2.05, .4), ("E", "A", 1.0), ("E", "B", 1.2, 2.05, .5, False), ("E", "D", 1.0)), about="BUILDING M, a house of some standing under the palace, by the north wall"); set_("hearths", Mm, 32, (7.5, 2.3)); set_("embers", Mm, 32, (7.5, 2.3)); set_("beds", Mm, 32, (1.1, 1.7, 0), (13.9, 1.7, 0)); set_("blankets", Mm, 32, (1.1, 1.7, 0), (13.9, 1.7, 0)); set_("stools", Mm, 32, (6.3, 1.4), (8.8, 3.2)); set_("jars", Mm, 32, (14, 7), (13.4, 7.1), (1, 7.1))
# ---- outside: the other grave circle, the tombs
B0 = (-189.5, -67.0); ring = [2 * PI * k / 34 for k in range(34)]; gate_b = lambda a: abs((a - 2.0 + PI) % (2 * PI) - PI) < .2
M = Mesh(); [M.rings([[(B0[0] + r * math.sin(a + e_), y, B0[1] + r * math.cos(a + e_)) for r, e_ in ((11.9, -.088), (13.2, -.088), (13.2, .088), (11.9, .088))] for y in (15.6, 17.7 + .15 * math.sin(a * 7))]) for a in ring if not gate_b(a)]; S.put("grave circle B", M.part(), CYCLOPEAN, "GRAVE CIRCLE B, outside the walls, older than A: a ring wall, graves of the 17th and 16th centuries BC; forgotten by 1200, its edge cut by the tomb beside it")
M = Mesh(); [M.rings([[(B0[0] + x + u * math.cos(a) + v * math.sin(a), y, B0[1] + z - u * math.sin(a) + v * math.cos(a)) for u, v in ((-w / 2 - g, -l / 2 - g), (w / 2 + g, -l / 2 - g), (w / 2 + g, l / 2 + g), (-w / 2 - g, l / 2 + g))] for y, g in ((16.3, .25), (16.85, .1), (16.95, -.3))]) for x, z, w, l, a in ((-6, -4, 1.9, 2.9, .3), (-1, -7, 2, 3.2, 1.4), (4, -5, 1.7, 2.6, .2), (-5, 3, 2.3, 3.5, 1.1), (1, 0, 2.2, 3.4, .1), (3, 6, 2, 3, .9), (-2, 8, 1.3, 2.1, .4))]; S.put("circle B graves", M.part(), CLAY, "low mounds over the shaft graves"); S.put("circle B stelae", {"type": "screen", "outline": [[-.5, 0], [.5, 0], [.5, 1.5], [-.5, 1.5]], "t": .18, "at": [at(B0[0] + x, 16.4, B0[1] + z, a) for x, z, a in ((-6.4, -5.6, .3), (-5.9, 1.2, 1.1), (1.2, -2, .1), (4.2, -6.5, .2))]}, WHITE)
for t in TOMBS: t.build(S)
# ---- rock and trees
free = lambda x, z, d: all(gap([p[:2] for p in P], x, z, False)[0] > w + d for P, w, _ in H.ways) and all(math.hypot(x - t.x, z - t.z) > 17 + d / 2 and not within(t.L.rect(-5 - d, 0, 5 + d, t.zf + t.DL + 6), x, z) for t in TOMBS) and math.dist((x, z), B0) > 15 + d and within(REGION, x, z) and gap(REGION, x, z)[0] > 9
def scatter(n, d, far, where=lambda x, z: True, own=()):
    P = []
    for _ in range(n * 60):
        x, z = R.uniform(-250, 335), R.uniform(-225, 165)
        if len(P) < n and free(x, z, d) and not within(TOWN, x, z) and gap(TOWN, x, z)[0] > d + 2 and where(x, z) and all(math.dist((x, z), p) > far for p in [*P, *own]): P.append((x, z))
    return P
up_ = lambda P, e=.1: [(x, S.G(x, z) - e, z) for x, z in P]; slope = lambda x, z: max(abs(S.G(x + 1.5, z) - S.G(x - 1.5, z)), abs(S.G(x, z + 1.5) - S.G(x, z - 1.5))) / 3
olives = scatter(64, 3, 8, lambda x, z: slope(x, z) < .6 and (x < 60 or z < -120)); S.grow("olives", "olive", up_(olives), 5.5, "olives on the slopes, as now and then"); pines = scatter(16, 4, 9, lambda x, z: x > 60, olives); S.grow("pines", "pine", up_(pines), 9); cyp = scatter(9, 4, 12, lambda x, z: x < 0, olives); S.grow("cypresses", "cypress", up_(cyp), 11, "a few cypresses"); S.grow("oleanders", "oleander", up_(scatter(14, 2, 5, lambda x, z: gap(CHAVOS, x, z, False)[0] < 12, pines)), 2.4, "oleander along the ravine", kind="bush"); S.grow("scrub", None, up_(scatter(120, 1.5, 5, own=olives + pines)), 1.1, "the scrub of the Argolid: thyme, broom, lentisk", kind="bush")
B = [(x, z, R.uniform(.5, 1.7)) for x, z in scatter(90, 1.5, 4, lambda x, z: slope(x, z) > .55)] + [(104 + r * math.sin(a), -38 + .8 * r * math.cos(a), R.uniform(.7, 2.2)) for a, r in [(R.uniform(0, 6.3), 12 * math.sqrt(R.random())) for _ in range(34)]]; S.put("outcrops", rocks([(x, S.G(x, z), z, s) for x, z, s in B], 5).part(), ("stone/rock face", ["#b5aa94", "#a1967f", "#c6bda8", "#857b67"]), "the limestone that breaks through everywhere, the summit's crag among it", scale=2.4)
things(S)
n = lambda k: [p for c in cols for p in c[k]]; K = lambda *r: [p for q in r for p in S.kinds.get(f"ground {q}", [])]
S.write("MYCENAE, in the Argolid, Greece, about 1200 BC: the citadel of the kings who ruled this plain from about 1600, whom Homer made the lords of Agamemnon's war on Troy. One comes up the road from the west into a narrow court, a wall on one side and a bastion on the other, to THE LION GATE (about 1250 BC), the oldest great sculpture of Europe; behind it the kings' graves of Circle A, where Schliemann found the gold masks in 1876, and the great ramp to the palace on the top. "
        "Inside one Cyclopean wall some 900 m round stand houses, a cult centre with its painted shrines, the palace with its court and hearth, workshops and stores, and at the east end a stair of some ninety steps to a hidden cistern. Within a few years of this day it burned. "
        "MEASURED: the plan of the walls, of the graves and of the mapped houses (OpenStreetMap), the lie of the land to 25 m (EU-DEM), the gate's opening 3.10 m wide (2.78 at the head) by 2.95 high, its lintel 4.5 by 2.0 by 0.8 m, the bastion 14.80 by 7.23 m; the megaron 12.95 by 11.50 m, its hearth 3.7 m; the tombs' vaults 13.5, 13 and 14 m across. "
        "ESTIMATED: every height above the footings, so the walls' heads and walks, the houses' roofs, doors and furniture; the rooms' division where the map gives only an outline; the cult centre's houses each in its order but not to the metre; the cistern's turns; the summit, the ravine and the mounds, which the survey rounds off. "
        "CHANGED: the megaron's south-east corner, fallen into the ravine, and the walls' lost south side are made whole; Grave Circle B and the ways into the tombs, buried by then, stand open. "
        "NOT BUILT: the upper floors, the houses' cellars, the red bath and the shrine beside the palace, the houses west of the road (of the Oil Merchant, of Shields, of Sphinxes) and the Treasury of Atreus, which is a building of its own half a kilometre off.",
        [{"parts": K("path"), "pattern": "stone/sand", "palette": ["#b8a582", "#a99572", "#c7b593", "#8f7c5c"]}, {"parts": K("rock", "rock 2"), "pattern": "stone/rock face", "palette": ["#b5aa94", "#a1967f", "#c6bda8", "#857b67"], "scale": 2.4}, {"parts": K("yard"), "pattern": "stone/sand", "palette": ["#b09b74", "#a18c66", "#bfab85", "#8f8a5c"]}, {"parts": K("turf"), "pattern": "materials/meadow", "palette": "dry-meadow"}, {"parts": K("scrub"), "pattern": "materials/meadow", "palette": ["#7f8350", "#6e7445", "#96965e", "#a99c6c"]},
         {"parts": n("shafts"), "color": "#a03a28", "accent": "#7f2c1f", "pat": "plaster"}, {"parts": n("caps"), "color": "#2b2624", "accent": "#201c1a", "pat": "plaster"}, {"parts": n("bases"), "color": "#d8cfba", "accent": "#bfb59c", "pat": "plaster"},
         {"parts": ["lionesses", "relief slab"], "color": "#a9a397", "accent": "#8e887c", "pat": "plaster"}, {"parts": ["gate wall left", "gate wall right", "bastion", "east wall", "jamb left", "jamb right", "lintel", "threshold"], "pattern": CONGLOMERATE[0], "palette": CONGLOMERATE[1]},
         {"parts": ["circle slabs 1", "circle slabs 2", "circle slabs 3", "circle slabs 4", "circle cover slabs", "stelae"], "pattern": "stone/granite", "palette": ["#c4b799", "#b5a889", "#d1c6ab", "#9a8d6f"]}, {"pattern": "stone/granite", "palette": ["#a39a88", "#928976", "#b3ab9a", "#787060"]}],
        {"color": "#a8967a", "accent": "#857458", "pat": "ashlar"}, era="1200 BC", region="Greece", facts={"width": {"value": 3.1, "src": "Wikipedia"}, "height": {"value": 2.95, "src": "Wikipedia"}})
