#!/usr/bin/env python3
"""A CONCRETE PILLBOX of 1940, the kind the British set along every stop line (drawing FW3/24 and its like, several thousand built): assets/architecture/pillbox.json.

WELL KNOWN: the plan, a hexagon drawn out to one long rear side of some 14 ft with the door, a loop for a light machine gun in each of the five others and a small one on either side of the door;
a wall standing free inside, shaped like a Y, that stops what comes through a loop from flying round the room; a shelf of concrete under each loop; loops stepped outward to small steps, lest they guide a bullet
in; marks of the boards it was cast in; a low wall before the door. ESTIMATED: the exact measures (sides 2.7 m, walls 0.6 m, 2 m of height inside, which vary from one to the next), the bank of earth.
NOT BUILT: the brick shuttering many kept, the false roofs that made some look like a barn.

+z the enemy, -z the door.
    python3 code/tools/archgen/pillbox.py
"""
import math
from castlekit import Keep, Q
from kit import Doc, FLAT, op, r4
from meshkit import Mesh

D = Doc(); K = Keep(D); T, F0, H, RF = .6, .1, 2.05, .5                         # the walls, the floor's top, the room's height, the roof
OUT = [(-2.15, -2.3), (2.15, -2.3), (3.1, .23), (1.35, 2.29), (-1.35, 2.29), (-3.1, .23)]


def inset(P, d):
    """a convex plan (given against the clock in x, z) drawn in by d"""
    L = []
    for (ax, az), (bx, bz) in zip(P, P[1:] + P[:1]): l = math.dist((ax, az), (bx, bz)); nx, nz = -(bz - az) / l, (bx - ax) / l; L.append((nx, nz, nx * ax + nz * az + d))
    out = []
    for (a, b, c), (d_, e, f) in zip(L[-1:] + L[:-1], L): k = a * e - b * d_; out.append((r4((c * e - b * f) / k), r4((a * f - c * d_) / k)))
    return out


MID, IN = inset(OUT, T / 2), inset(OUT, T); Y1 = F0 + H
K.mass("footing", inset(OUT, -.15), 0, F0, role="concrete"); K.mass("floor", IN, F0, F0 + .02, role="floor", walked=True, railing=False)
DOOR = -1.0                                                                    # the door, along the rear wall
def shell(nm, P, w, h, about=None):
    """one skin of the walls, its loops w wide and h high; the door in both alike"""
    for k, (a, b) in enumerate(zip(P, P[1:] + P[:1])):
        q = lambda at, w_, h_: op(at, w_, 1.3 - h_ / 2, 1.3 + h_ / 2, FLAT, glass=False)
        ops = [op(DOOR, .8, 0, 1.8, FLAT, glass=False), q(1.05, w * .6, h)] if k == 0 else [q(0, w, h)]
        i = inset(P, T / 4); K.wall(f"{nm} wall {k + 1}", i[k], i[(k + 1) % 6], T / 2, F0, Y1, ops, about if not k else None, "concrete")
shell("outer", OUT, .95, .5, "THE PILLBOX: walls of concrete two feet thick with a loop on every side, for six or eight men with rifles and a light machine gun")
shell("inner", MID, .42, .26)
K.mass("roof", OUT, Y1, Y1 + RF, "the roof, half a metre of concrete", "concrete", flatRoof=True)
B = []
for k, (a, b) in enumerate(zip(OUT, OUT[1:] + OUT[:1])):
    L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    for y in [F0 + .02 + .2 * j for j in range(1, 13)]:
        if y < F0 + 1.03 or y > F0 + 1.57: B.append([a, b, y]) if k or y > F0 + 1.85 else B.extend([[(a[0] + 1.6, a[1]), b, y]])
K.add("board marks", {"type": "bars", "w": .012, "h": .02, "lines": [[r4(a[0]), r4(y), r4(a[1]), r4(b[0]), r4(y), r4(b[1])] for a, b, y in B]}, "the marks of the boards it was cast between", "marks")

# ------------------------------------------------------------------------------------------------ inside: the Y wall, the shelves
c = (0, .1); t = .15; arms = [(0, -1.0), (.95, .75), (-.95, .75)]
angles = [math.atan2(z, x) for x, z in arms]; P = []
order = sorted(range(3), key=lambda i: angles[i])
for n, i in enumerate(order):
    L = math.hypot(*arms[i]); d = (arms[i][0] / L, arms[i][1] / L); m = (-d[1], d[0]); j = order[(n + 1) % 3]; g = (angles[j] - angles[i]) % (2 * math.pi)
    P += [(c[0] + d[0] * L - m[0] * t, c[1] + d[1] * L - m[1] * t), (c[0] + d[0] * L + m[0] * t, c[1] + d[1] * L + m[1] * t)]; h_ = angles[i] + g / 2; r = t / math.sin(g / 2); P.append((c[0] + r * math.cos(h_), c[1] + r * math.sin(h_)))
K.mass("ricochet wall", P, F0, Y1, "the free wall in the middle: what flew in at one loop should hit it, not the men at the others", "concrete")
SH = Mesh(); LG = Mesh()
for a, b in list(zip(IN, IN[1:] + IN[:1]))[1:]:
    L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1], e[0]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); g = lambda u, v: (m[0] + e[0] * u + n[0] * v, m[1] + e[1] * u + n[1] * v)
    for M_, u0, u1, v, y0, y1 in ((SH, -.55, .55, .32, 1.1, 1.2), (LG, -.42, -.3, .24, F0, 1.1), (LG, .3, .42, .24, F0, 1.1)): q = [g(u0, -.02), g(u1, -.02), g(u1, v), g(u0, v)]; M_.rings([[(x, y, z) for x, z in q[::-1]] for y in (y0, y1)])
K.add("shelf legs", LG.part(), None, "concrete"); K.add("shelves", SH.part(), "shelves to rest a gun on", "concrete")
K.item("ammunition crates", "items/tools/crate", (1.0, -1.32, F0 + .02, 0))

# ------------------------------------------------------------------------------------------------ before the door; the bank of earth
K.mass("blast wall", [(-2.1, -3.95), (.2, -3.95), (.2, -3.6), (-2.1, -3.6)], 0, 1.5, "a low wall before the door", "concrete"); K.mass("door step", [(-1.8, -3.2), (-.2, -3.2), (-.2, -2.45), (-1.8, -2.45)], 0, .06, role="floor", walked=True)
BK = Mesh(); R_ = []
for p, q in zip(OUT[2:], OUT[3:]): R_ += [(p[0] + (q[0] - p[0]) * k / 4, p[1] + (q[1] - p[1]) * k / 4) for k in range(4)]
R_ = [OUT[1]] + R_ + [OUT[5], OUT[0]]; out = []
for k, (x, z) in enumerate(R_): l = math.hypot(x, z); u, v = x / l, z / l; f = .25 if k in (0, len(R_) - 1) else 1; out.append([(x - u * .1, 0, z - v * .1), (x - u * .1, .85 * f, z - v * .1), (x + u * .5 * f, .78 * f, z + v * .5 * f), (x + u * 1.5 * f, .3 * f, z + v * 1.5 * f), (x + u * 2.7 * f, 0, z + v * 2.7 * f)])
K.add("bank", BK.rings(out).part(), "earth thrown up against the walls", "grass")

P_ = K.roles; C = ["#9c998f", "#8c897f", "#aaa79d", "#77746b"]
K.write("pillbox", "Concrete Pillbox", era="1940 - today", region="Britain (and wherever war was expected)", railing=False,
        about=("A PILLBOX of the Second World War, the commonest kind in Britain, where in the summer of 1940 thousands were cast in a few weeks along rivers, railways and beaches against an invasion that never came: a hexagon of concrete with a loop on every side, a door at the back behind a low wall, and a free wall in the middle to stop ricochets. "
               "Most still stand in their fields, too strong to be worth pulling down; sheep and bats use them. One can go in and look out through the loops. The measures are the usual ones, no single box's. (code/tools/archgen/pillbox.py)"),
        finish_about="Board-marked grey concrete, turf.", stone={"color": C[0], "accent": C[3], "pat": "plaster"},
        rules=[{"parts": P_["grass"], "pattern": "materials/grass", "palette": "lawn"}, {"parts": P_["marks"], "color": "#807d74", "accent": "#74716a", "pat": "plaster"}, {"pattern": "stone/plaster", "palette": C}])
