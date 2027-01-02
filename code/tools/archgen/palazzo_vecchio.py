#!/usr/bin/env python3
"""PALAZZO VECCHIO WITH ITS TOWER: assets/architecture/palazzo-vecchio.json, its finish and its doors.

MEASURED (OpenStreetMap, osm/palazzo-vecchio.json): Arnolfo's block, 44.7 m along the Piazza della Signoria and 28.7 along the north, its first court (9.4 by 11.4 m), the tower's place, the wings behind it to the Via dei
Leoni with their court, the Neptune fountain's basin; the tower 94 m high. WELL KNOWN: 1299-1314 by Arnolfo di Cambio, rusticated pietraforte, two rows of two-light windows, the gallery on corbels with the republic's arms
between them, square merlons on the palace and swallow-tailed ones on the tower, whose belfry stands on four round pillars; Michelozzo's court of 1453; David (a copy), Hercules and Cacus, Judith and the Marzocco before the door.
ESTIMATED: the heights below the tower's top (gallery 35.5 m, merlons 43), the tower's width, the court's storeys. NOT BUILT: the rooms (the Hall of the Five Hundred among them), the bridge to the Uffizi.

THE FRAME: the survey's (x east, z south) moved to (18, -6); y 0 the piazza.   python3 code/tools/archgen/palazzo_vecchio.py"""
import math
from castlekit import PI
from kit import Doc, ROUND, r4
from massing import Mass, edges, row
from meshkit import Mesh

NAME = "palazzo-vecchio"; G = .95
D = Doc(); K = Mass(D, lambda x, z: (x + 18, z - 6)); S = K.spots
NW, SW, SE, NE = (-16.3, -18.4), (-25.4, 25.4), (1.8, 36.9), (11.8, -12.3); P = [NW, SW, SE, NE]          # the block, the outside on the right
I = [(-11, 8.9), (-13, 19.4), (-4.5, 21.5), (-1.7, 10.3)]; J = [(-14.6, 4.2), (-17.9, 23), (-1.4, 26.3), (2.9, 6.5)]   # the court, and the wall behind its arcade
sides = [(k, (k + 1) % 4) for k in range(4)]; quad = lambda O, N, k, l: [O[k], O[l], N[l], N[k]]
mid = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
def grown(Q, d):
    """the outline pushed out by d on every side"""
    L = []
    for a, b in edges(Q): w = math.dist(a, b); n = (-(b[1] - a[1]) / w, (b[0] - a[0]) / w); L.append(((a[0] + n[0] * d, a[1] + n[1] * d), ((b[0] - a[0]) / w, (b[1] - a[1]) / w)))
    out = []
    for (p, u), (q, v) in zip(L[-1:] + L[:-1], L): k = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / (u[0] * v[1] - u[1] * v[0]); out.append((p[0] + u[0] * k, p[1] + u[1] * k))
    return out

# ------------------------------------------------------------------------------------------------ the piazza and the steps before the front
K.mass("piazza", [(-46, -42), (22, -42), (108, -22), (108, 80), (40, 80), (-46, 46)], -.4, .04, "the corner of the Piazza della Signoria", "paving", walked=True)
f = lambda d: [NW, SW, tuple(c + e * d for c, e in zip(SW, (-.979, -.203))), tuple(c + e * d for c, e in zip(NW, (-.979, -.203)))]
for k, d in enumerate((6.2, 5.8, 5.4)): K.mass(f"arengario {k + 1}", f(d), .0, .3 * (k + 1) + .05 * (k == 2), "the ARENGARIO, the platform from which the Signoria spoke to the people" if k == 0 else None, "dressed", walked=True)
K.mass("ground floor", P, -.3, G + .03, role="floor", walked=True)

# ------------------------------------------------------------------------------------------------ Arnolfo's block: four wings round the court, the ground floor set back behind the arcade
T0 = (10.2 + 18.4) / 43.8; LEN = math.dist(NW, SW); dr = 1.75 / LEN; pn, ps = mid(NW, SW, T0 - dr), mid(NW, SW, T0 + dr); tj = .36; w_ = math.dist(J[0], J[1]); qn, qs = mid(J[0], J[1], tj - 1.75 / w_), mid(J[0], J[1], tj + 1.75 / w_)
iron = {"tracery": {"style": "bars", "cols": 3, "rows": 3, "bar": .05}}; small = row(1.0, 5.2, 1.5, every=5.1, end=2.6, surround={"head": False}, **iron)
LOW = 9.0; kw = dict(foot=0, t=1.1, courses=False, over=.05)
def lower(n, q, **k): K.house(f"ground storey {n}", q, G, [LOW - G], [None], faces={0: [small]}, roof=("none",), **kw, **k)
lower("north-west", [NW, pn, qn, J[0]], about="ARNOLFO'S PALACE, its ground storey nearly shut, of rough-faced pietraforte"); lower("south-west", [ps, SW, J[1], qs]); lower("south", quad(P, J, 1, 2)); lower("east", quad(P, J, 2, 3)); lower("north", quad(P, J, 3, 0))
K.mass("passage vault", [pn, ps, qs, qn], 6.4, LOW, role="plaster"); a, b = (mid(pn, qn, .12), mid(ps, qs, .12)); K.wall("portal arch", mid(a, b, -.02), mid(a, b, 1.02), 1.0, G, 6.6, [dict(at=0, width=2.9, sill=.05, springing=3.2, head=ROUND, glass=False, surround={"head": False})], "the great door", "dressed")
K.door(a, b, 0, G + .05, 2.9, 4.65, "tower", 2)
for k, l in sides: K.mass(f"arcade vault {k + 1}", quad(J, I, k, l), LOW - .35, LOW - .02, role="plaster")
big = [None, row(2.3, 1.3, 5.6, ROUND, 5.05, 2.4, tracery=2), row(2.3, 1.2, 5.6, ROUND, 5.05, 2.4, tracery=2)]; court = [None, row(1.5, 1.4, 3.6, ROUND, 3.5, 1.4, tracery=2), row(1.4, 1.6, 2.6, every=3.5, end=1.4)]
for n, (k, l) in zip(("west", "south", "east", "north"), sides): K.house(f"palace {n}", quad(P, I, k, l), LOW, [4.6, 9.2, 10.7], big, faces={2: court}, roof=("none",), about="the two great storeys, a row of two-light windows each, under marble trefoils" if n == "west" else None, **kw)
for y in (13.6, 22.8): K.add(f"string course {int(y)}", Mesh().rings([[(K.m(*p)[0], yy, K.m(*p)[1]) for p, yy in ((u, y - .2), (v, y - .2), (v, y + .15), (u, y + .15))] for u, v in zip(grown(P, .28), grown(P, -.2))], caps=False, loop=True).part(), "the string courses on which the windows stand" if y < 20 else None, "dressed")

# ------------------------------------------------------------------------------------------------ the gallery on its corbels
OUT, Y1, Y2 = 1.5, 32.6, 35.4
def machicolation(name, Q, y0, y1, out, step, about=None, shields=True):
    """corbels in three steps round an outline, little arches between them, arms under the arches"""
    h = y1 - y0; M, A, at, sh = Mesh(), Mesh(), [], []; half = step / 2
    for i in range(3): M.box(0, out * (i + 1) / 6 - .05, .52, out * (i + 1) / 3 + .1, y0 + h * .22 * i, y0 + h * .22 * (i + 1))
    M.box(0, out / 2 - .05, .52, out + .1, y0 + h * .66, y1)
    arc = [(half * math.cos(t) * .76, h * .42 * math.sin(t)) for t in (0, PI / 5, 2 * PI / 5, 3 * PI / 5, 4 * PI / 5, PI)]
    for (u0, v0), (u1, v1) in zip(arc, arc[1:]): A.rings([[(u0, y1 - h * .46 + v0, z), (u0, y1, z), (u1, y1, z), (u1, y1 - h * .46 + v1, z)] for z in (out - .42, out - .02)])
    for a, b in edges(Q):
        L = math.dist(a, b); n = max(1, round(L / step)); u = [(i - n / 2) * L / n for i in range(n + 1)]; at += S(a, b, u, 0, 0); sh += S(a, b, [(i + .5 - n / 2) * L / n for i in range(n)], 0, 0)
    K.add(name, M.part(at=at), about, "dressed"); K.add(f"{name} arches", A.part(at=sh), None, "dressed")
    if shields:
        crest = Mesh().plate([(-.42, .55), (-.42, -.1), (0, -.62), (.42, -.1), (.42, .55)], .0, .16, y=y0 + h * .34); cross = Mesh().box(0, .1, .16, .2, y0 + h * .34 - .42, y0 + h * .34 + .5).box(0, .1, .72, .2, y0 + h * .34 + .06, y0 + h * .34 + .22)
        for j, c in enumerate(("white", "red", "blue")): K.add(f"{name} arms {c}", crest.part(at=sh[j::3]), "the arms of the republic and its quarters" if j == 0 else None, f"arms {c}")
        K.add(f"{name} arms cross", cross.part(at=sh[0::3]), None, "arms red")
machicolation("gallery corbels", P, Y1, Y2, OUT, 1.75, "the corbels of the gallery, the republic's arms between them")
GO, GI = grown(P, OUT), grown(P, -2.2); TOPG = 40.9
for n, (k, l) in zip(("west", "south", "east", "north"), sides): K.house(f"gallery {n}", quad(GO, GI, k, l), Y2, [TOPG - Y2], [row(1.25, 1.7, 2.1, ROUND, 3.3, 1.5, surround={"head": False})], roof=("none",), blind={1, 3}, about="THE GALLERY, a covered fighting walk right round the palace" if n == "west" else None, foot=0, t=.7, courses=False); K.mass(f"gallery roof {n}", quad(GO, GI, k, l), TOPG - .05, TOPG + .12, role="dressed")
for n, (k, l) in zip(("west", "south", "east", "north"), sides): K.house(f"court roof {n}", quad(GI, I, k, l), LOW + 24.4, [.5], roof=("hip", 14), foot=0, t=.4, courses=False, over=.3)
K.battlement("palace merlons", GO, TOPG + .1, t=.7, breast=.7, h=1.5, step=2.75, wide=1.6, about="square merlons, the Guelphs' sign")

# ------------------------------------------------------------------------------------------------ the tower
u = (-.203, .979); n = (-.979, -.203); c = (-21.8, 8.5); at = lambda a, o: (c[0] + u[0] * a + n[0] * o, c[1] + u[1] * a + n[1] * o)
rect = lambda a, o0, o1: [at(-a, o1), at(a, o1), at(a, -o0), at(-a, -o0)]                                 # (half its width, in over the palace, out to the gallery's face; the outside on the right)
T = rect(4.5, 5.9, 1.45); K.house("tower", T, 35.3, [11.7, 11, 8.4], [None, row(.8, 4, 1.8, ROUND, us=[0], surround={"head": False}), row(.8, 3, 1.8, ROUND, us=[0], surround={"head": False})], foot=0, t=1.2, roof=("none",), courses=False, about="ARNOLFO'S TOWER, 94 m, over the older tower of the Foraboschi, set out on the gallery's corbels")
K.add("clock", Mesh().put(*(lambda M: (M.V, M.F))(Mesh().lathe([(1.75, 0), (1.75, .25), (1.45, .3)], 24)), f=lambda p: (p[0], -p[2], p[1])).part(at=S(T[0], T[1], [0], 47.8, 0)), "the clock", "arms white"); K.add("clock hand", Mesh().box(0, .36, .12, .1, -.2, 1.35).box(0, .3, .34, .1, -.3, .1).part(at=S(T[0], T[1], [0], 47.8, 0)), None, "arms blue")
machicolation("tower corbels", T, 64.0, 66.6, 1.4, 1.5, "the tower's gallery on its corbels", False); TG = grown(T, 1.4)
K.house("tower gallery", TG, 66.4, [5.0], [row(1.0, 1.6, 1.9, ROUND, 2.5, 1.2, surround={"head": False})], foot=0, t=.7, roof=("none",), courses=False); K.mass("tower platform", TG, 71.3, 71.6, role="dressed")
K.raise_houses()
tail = Mesh()
for s in (-1, 1): tail.rings([[(0, 0, z), (s * .62, 0, z), (s * .62, 2.1, z), (0, 1.25, z)] for z in (-.3, .3)])
def swallow(name, Q, y, step, about=None, k=1.0):
    W_ = []
    for a, b in edges(grown(Q, -.32)): L = math.dist(a, b); m = max(1, round(L / step)); W_ += S(a, b, [(i + .5 - m / 2) * (L - .5) / m for i in range(m)], y + .7 * k, 0)
    K.battlement(f"{name} breast", Q, y, t=.6, breast=.7 * k, h=.02, step=50, wide=.3); M = Mesh().put([(a * k, b * k, c_ * k) for a, b, c_ in tail.V], tail.F); K.add(name, M.part(at=W_), about, "stone")
swallow("tower merlons", TG, 71.6, 2.2, "swallow-tailed merlons, the Ghibellines'")
B = rect(3.5, 5.0, .5); col = grown(B, -1.0)
K.add("belfry pillars", Mesh().lathe([(1.25, 0), (1.25, .5), (1.0, .7), (.95, 7.4), (1.25, 8.0), (1.3, 8.6)], 16).part(at=[[r4(K.m(*p)[0]), 71.6, r4(K.m(*p)[1]), 0] for p in col]), "the four pillars of the belfry", "stone")
for k, (a, b) in enumerate(edges(B)): L = math.dist(a, b); q = [grown(B, -.9)[k], grown(B, -.9)[(k + 1) % 4]]; K.wall(f"belfry arch {k + 1}", q[0], q[1], 1.0, 79.6, 84.4, [dict(at=0, width=L - 4.1, sill=0, springing=.5, head=ROUND, glass=False, surround={"head": False})])
K.mass("belfry ceiling", grown(B, -.4), 83.6, 84.5); machicolation("belfry corbels", B, 82.4, 84.4, .8, 1.15, None, False); BG = grown(B, .8); K.mass("belfry platform", BG, 84.35, 84.9, role="dressed"); swallow("belfry merlons", BG, 84.9, 1.55, k=.75)
m = K.m(*at(0, -2.25)); K.add("bells", Mesh().lathe([(1.05, 0), (.75, .6), (.6, 1.4), (.45, 2.2), (.05, 2.3)], 14).box(0, 0, .3, 7.5, 2.3, 2.65).part(at=[[r4(m[0]), 76.6, r4(m[1]), r4(.204)]], cantilever=True), "the Martinella and the noon bell", "bronze")
K.add("tower spire", Mesh().box(0, 0, 5.4, 5.4, 84.8, 85.5).box(0, 0, 4.6, 4.6, 85.5, 90.6, .06).part(at=[[r4(m[0]), 0, r4(m[1]), r4(-.204)]]), None, "lead")
K.add("marzocco vane", Mesh().lathe([(.07, 90.2), (.07, 91.3), (.4, 91.7), (.4, 92.0), (.05, 92.4), (.04, 94)], 10).box(.45, 0, 1.3, .12, 92.9, 93.6).box(1.0, 0, .45, .16, 93.3, 93.9).box(-.3, 0, .12, .12, 92.5, 93).part(at=[[r4(m[0]), 0, r4(m[1]), .5]]), "the lion on its gilt ball turns with the wind", "gilt")

# ------------------------------------------------------------------------------------------------ the first court (Michelozzo, 1453), its fountain
cn = []
for k, (a, b) in enumerate(edges(I)):
    nb = 3 if k % 2 == 0 else 2; L = math.dist(a, b); K.wall(f"court arcade {k + 1}", b, a, .62, G + 4.35, LOW - .01, [dict(at=(i + .5 - nb / 2) * L / nb, width=L / nb - .75, sill=0, springing=.25, head=ROUND, glass=False) for i in range(nb)], "the arcades of the first court" if k == 0 else None, "plaster"); cn += [mid(a, b, i / nb) for i in range(nb)]
K.add("court columns", Mesh().box(0, 0, 1.0, 1.0, 0, .2).lathe([(.46, .2), (.38, .38), (.4, .4), (.36, 3.5), (.3, 3.6), (.52, 4.15)], 14).box(0, 0, 1.05, 1.05, 4.15, 4.36).part(at=[[r4(K.m(*p)[0]), G + .02, r4(K.m(*p)[1]), r4(.2)] for p in cn]), "its columns, gilt stucco over the stone since the wedding of 1565", "stucco")
m = K.m(*[sum(p[i] for p in I) / 4 for i in (0, 1)]); K.add("court fountain", Mesh().lathe([(1.7, 0), (1.7, .25), (1.35, .3), (1.35, .75), (1.5, .8), (1.5, .95), (1.25, .95), (1.25, .6), (.2, .6), (.2, 1.5), (.75, 1.75), (.8, 1.85), (.1, 1.85), (.1, 2.1)], 16).part(at=[[r4(m[0]), G + .02, r4(m[1]), 0]]), "the fountain, a boy with a dolphin on it after Verrocchio", "marble")
def figure(h, arm=1):
    """a naked figure standing, one arm bent"""
    k = h / 1.8; M = Mesh().lathe([(.11, 0), (.07, .1), (.1, .35), (.08, .48), (.12, .85)], 8, x=-.1).lathe([(.1, 0), (.07, .1), (.1, .35), (.08, .48), (.12, .85)], 8, x=.12, z=.05).lathe([(.19, .8), (.16, 1.02), (.22, 1.3), (.2, 1.44), (.07, 1.5), (.1, 1.6), (.11, 1.7), (.03, 1.8)], 8).box(-.27, 0, .1, .12, .82, 1.44, .9).box(.27, .05 * arm, .1, .14, 1.0, 1.44, .9).box(.24, .14, .09, .12, 1.0, 1.42)
    M.V = [(x * k, y * k, z * k) for x, y, z in M.V]; return M
K.add("putto", figure(.75).part(at=[[r4(m[0]), G + 2.1, r4(m[1]), -1.8]]), None, "bronze")

# ------------------------------------------------------------------------------------------------ the wings behind: the Hall of the Five Hundred (1495), Buontalenti's block (1588)
wn = [row(1.3, 3.5, 2.4, every=5.5, end=2.6, **iron), row(1.5, 1.8, 3.2, every=5.5, end=2.6), row(1.4, 1.5, 2.6, every=5.5, end=2.6)]; wk = dict(foot=.4, t=1.0, role="wing", over=.5)
K.house("hall of the five hundred", [NE, SE, (30, 49.3), (40, -11.8)], .4, [9, 9, 7.5], wn, roof=("hip", 17), about="the wing of the Hall of the Five Hundred, built for Savonarola's great council", **wk)
O, Q = [(40, -11.8), (30, 49.3), (58.2, 69.8), (75.6, 47.6), (100, -4.7)], [(49.4, 10.8), (46.4, 26.1), (60.2, 36.7), (65, 27), (71, 14.5)]
for k in range(1, 5): K.house(f"buontalenti's wing {k}", [O[k], O[(k + 1) % 5], Q[(k + 1) % 5], Q[k]], .4, [7.5, 7, 6], wn, roof=("hip", 17), about="Buontalenti's wings round the third court, to the Via dei Leoni" if k == 1 else None, **wk)
K.house("buontalenti's wing 5", [O[0], O[1], Q[1], Q[0]], .4, [7.5, 7, 6], wn, roof=("hip", 17), **wk); K.raise_houses()

# ------------------------------------------------------------------------------------------------ what stands before the door: statues, lions, Ammannati's fountain
def stand(name, t, out, h, M, plinth, role, about):
    q = S(NW, SW, [t], G, out); K.add(f"{name} plinth", Mesh().box(0, 0, plinth[0] + .4, plinth[1] + .4, -.05, .3).box(0, 0, plinth[0], plinth[1], .3, plinth[2] - .2).box(0, 0, plinth[0] + .3, plinth[1] + .3, plinth[2] - .2, plinth[2]).part(at=q), None, "marble"); K.add(name, M.part(at=[[q[0][0], r4(G + plinth[2]), q[0][2], q[0][3]]]), about, role)
DOOR = (T0 - .5) * LEN
stand("david", DOOR - 4.2, 2.6, 5.2, figure(5.2), (1.7, 1.7, 2.0), "marble", "DAVID: the copy of 1910 where Michelangelo's stood from 1504 to 1873"); two = figure(5.0); two.lathe([(.9, 0), (.8, .9), (.55, 1.5), (.25, 1.9), (.35, 2.3), (.05, 2.6)], 8, x=-.9, z=.7); stand("hercules and cacus", DOOR + 4.2, 2.6, 5, two, (2.5, 2.0, 2.0), "marble", "HERCULES AND CACUS by Bandinelli, 1534")
lion = Mesh().box(0, 0, 1.0, 1.7, 0, .15).box(0, -.35, .8, .9, .15, .9, .8).lathe([(.42, .15), (.38, .9), (.45, 1.3), (.42, 1.7), (.2, 1.95)], 8, z=.3).box(0, .75, .3, .3, 1.25, 1.6); stand("marzocco", DOOR - 15, 2.6, 2, lion, (1.2, 1.9, 1.7), "marble", "the MARZOCCO, the lion of Florence, after Donatello")
j = figure(1.9); j.lathe([(.5, 0), (.42, .5), (.3, .9), (.2, 1.1)], 8, z=.35); stand("judith", DOOR - 9.6, 2.6, 2.4, j, (1.1, 1.1, 2.0), "bronze", "JUDITH AND HOLOFERNES, after Donatello")
K.add("portal frontispiece", Mesh().box(0, 0, 4.6, .5, 5.5, 5.9).box(0, -.05, 3.6, .4, 5.9, 8.0).box(0, 0, 4.0, .6, 8.0, 8.3).plate([(-1.9, 8.3), (1.9, 8.3), (0, 9.4)], -.2, .25, y=0).box(-1.9, 0, .6, .5, 0, 5.5).box(1.9, 0, .6, .5, 0, 5.5).part(at=S(NW, SW, [DOOR], G, .2)), "the marble frontispiece of 1528 over the door", "marble"); K.add("portal monogram", Mesh().box(0, 0, 2.9, .1, 6.2, 7.7).part(at=S(NW, SW, [DOOR], G, .36)), None, "arms blue"); K.add("portal rays", Mesh().lathe([(.02, 6.5), (.45, 6.95), (.02, 7.4)], 10).part(at=S(NW, SW, [DOOR], G, .4)), None, "gilt")
N8 = [(-20.9, -27.4), (-15.7, -26.4), (-14.6, -24.7), (-15.6, -19.5), (-17.5, -18.2), (-22.6, -19.2), (-23.8, -21), (-22.7, -26.3)]; N8 = N8[::-1]; N8 = [(x - 1.6, z - 2.2) for x, z in N8]; cx, cz = sum(p[0] for p in N8) / 8, sum(p[1] for p in N8) / 8; sc = lambda k: [(cx + (x - cx) * k, cz + (z - cz) * k) for x, z in N8]; ring = lambda k0, k1, y0, y1: [[(K.m(*p)[0], y, K.m(*p)[1]) for p, y in ((a, y0), (b, y0), (b, y1), (a, y1))] for a, b in zip(sc(k0), sc(k1))]
K.mass("neptune step", sc(1.12), .0, .22, "AMMANNATI'S FOUNTAIN OF NEPTUNE (1575), at the palace's corner", "marble"); K.add("neptune basin", Mesh().rings(ring(1, .9, .2, 1.35), caps=False, loop=True).rings(ring(1.03, .87, 1.35, 1.5), caps=False, loop=True).part(), None, "marble"); K.mass("neptune water", sc(.91), .2, 1.1, role="water"); q = K.m(cx, cz)
K.add("neptune chariot", Mesh().box(0, 0, 2.2, 2.8, .2, 1.9).box(0, 0, 1.5, 1.7, 1.9, 3.0, .85).part(at=[[r4(q[0]), 0, r4(q[1]), -1.77]]), None, "marble"); K.add("neptune", figure(5.6).part(at=[[r4(q[0]), 3.0, r4(q[1]), -1.77]]), "the 'Biancone', 5.6 m of white marble", "marble")
K.add("neptune's nymphs", Mesh().lathe([(.45, 0), (.5, .3), (.3, .6), (.34, .95), (.1, 1.15), (.15, 1.35), (.03, 1.5)], 8).part(at=[[r4(K.m(*p)[0]), 1.48, r4(K.m(*p)[1]), 0] for p in sc(.95)]), "the bronze sea gods on its rim", "bronze")

r = K.roles; g = lambda k: r.get(k, []); PF = ["#a58a62", "#957a54", "#b39a72", "#7f6745"]
D.first(g("paving"))
K.write(NAME, "Palazzo Vecchio", era="1299-today", region="Italy, Tuscany, Florence",
        about=("PALAZZO VECCHIO, the town hall of Florence on the Piazza della Signoria, begun in 1299 after Arnolfo di Cambio's design for the priors of the republic: a block of rough-faced pietraforte, two rows of two-light windows, a fighting gallery on corbels with the arms of the republic between them, square merlons, and over the front, standing out on the corbels, the tower, 94 m, with swallow-tailed merlons and a belfry on four pillars. "
               "The door leads into Michelozzo's court with its gilt columns. Behind lie the wing of the Hall of the Five Hundred and Buontalenti's wings. Before the door stand David (a copy), Hercules and Cacus, Judith and the Marzocco, at the corner Ammannati's Neptune. The first court can be entered; the rooms and the bridge to the Uffizi are left out. Heights below the tower's top are estimated. "
               "Plan (c) OpenStreetMap contributors, ODbL 1.0. (code/tools/archgen/palazzo_vecchio.py, on massing.py)"),
        signature=["palace west", "tower", "gallery corbels", "belfry pillars", "court arcade 1", "neptune"], railing={"type": "iron", "height": .95}, finish_about="Palazzo Vecchio: brown pietraforte, rusticated, marble and bronze before it.", stone={"color": PF[0], "accent": PF[1], "pat": "ashlar"},
        rules=[{"parts": g("paving"), "pattern": "floors/flagstones", "palette": ["#8b8880", "#7d7a73", "#99968e", "#6c6a64"], "scale": 1.5, "moss": False}, {"parts": g("floor"), "pattern": "floors/flagstones", "palette": ["#a5907a", "#96816c", "#b39e88", "#84715e"]}, {"parts": g("roof"), "pattern": "roofs/coppi", "palette": "coppi-terracotta"}, {"parts": g("lead"), "pattern": "roofs/sheet metal", "palette": ["#6f8c80", "#5f7b70", "#7f9c90", "#4f695f"]},
               {"parts": g("dark"), "color": "#241f19", "accent": "#1c1813", "pat": "plain"}, {"parts": g("gilt"), "color": "#c19a45", "accent": "#9c7a33", "pat": "plain"}, {"parts": g("stucco"), "color": "#c8b384", "accent": "#ab9464", "pat": "plain"}, {"parts": g("bronze"), "color": "#4c5a48", "accent": "#3b4738", "pat": "plain"}, {"parts": g("marble"), "color": "#e4e0d6", "accent": "#cbc6ba", "pat": "plain"}, {"parts": g("water"), "color": "#4d7377", "accent": "#3e6064", "pat": "plain"},
               {"parts": g("arms white"), "color": "#e6e0d0", "accent": "#d0c9b6", "pat": "plain"}, {"parts": g("arms red"), "color": "#a5322a", "accent": "#872820", "pat": "plain"}, {"parts": g("arms blue"), "color": "#2f4f7f", "accent": "#263f66", "pat": "plain"}, {"parts": g("plaster"), "pattern": "stone/plaster", "palette": "plaster-white", "moss": False},
               {"parts": g("wing"), "pattern": "stone/rubble", "palette": PF, "moss": False}, {"parts": g("dressed"), "pattern": "stone/ashlar", "palette": PF, "moss": False}, {"parts": [n for n in D.parts if n.startswith(("ground storey", "palace "))], "pattern": "stone/rusticated", "palette": PF, "moss": False}, {"pattern": "stone/ashlar", "palette": PF, "moss": False}])
