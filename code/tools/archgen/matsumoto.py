#!/usr/bin/env python3
"""MATSUMOTO CASTLE, Nagano (2026-12-25): the keep of about 1594 with its four attached buildings, as it stands today -> assets/architecture/matsumoto.json,
its finish and doors.   python3 code/tools/archgen/matsumoto.py   (matsumoto_kit.py the walls and roofs, matsumoto_site.py moat, gates and garden)

Plans, sections and heights: the measured drawings of "Kokuho Matsumoto-jo" (Matsumoto City, 1930s, National Diet Library, public domain), scaled to the
published bay of 1.97 m and the published 29.4 m; today's state after the castle's own pages and photographs; the site after OpenStreetMap
(c) OpenStreetMap contributors, ODbL 1.0. Frame: +x east, +z south, 0 the middle of the keep's top floor; y 0 the inner bailey (matsumoto_kit.Y0 over the moat).
"""
import math, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, ROOT, index_add, r4, write_json
from matsumoto_kit import Frame, M3, S2, SIDE, SITE, SOFFIT, Y0, Yard, PI
from meshkit import Solid
import matsumoto_site as site

R, Y = random.Random(1594), Yard()
WOOD = ["timber a", "timber b", "timber c"]
DOORS, WELLS = [], []


def flight(role, name, fr, cx, cz, to, w, y0, n, rise, run, landing=.3, soffit=.16, rail=False):
    """steps from the middle of their foot (cx, cz) going `to` E, S, W or N"""
    yaw = {"E": 0, "S": -PI / 2, "W": PI, "N": PI / 2}[to]; X, Z = cx + w / 2 * math.sin(yaw), cz + w / 2 * math.cos(yaw)
    Y.put(role, name, {"type": "flight", "width": w, "run": run, "rise": rise, "top": r4(n * rise), "base": 0, "landing": landing, "steep": True, "soffit": soffit, "railing": rail}, [fr.place(X, y0, Z, yaw)])


def slab(role, name, fr, x0, x1, z0, z1, top, t=.22, holes=()):
    """a floor with its wells cut out; walked"""
    S = Solid(); S.add(x0, x1, z0, z1, top - t, top)
    for h in holes: S.cut(*h, top - t - .1, top + .1); WELLS.append((fr, h, top))
    Y.put(role, name, S, [fr.place()], walked=True)


def post(fr, x, z, y0, y1, w=.26, role=None, name="posts"): Y.block(role or R.choice(WOOD), name, fr, x - w / 2, x + w / 2, z - w / 2, z + w / 2, y0, y1)


def beam(fr, x0, x1, z0, z1, y0, y1, role=None, name="beams"):
    """a beam, stopped at the stair wells of the floor it carries"""
    role = role or R.choice(WOOD) + (" x" if x1 - x0 > z1 - z0 else " z")
    for f, (a, b, c, d), y in WELLS:
        if f is fr and y - 1.1 < y1 < y and x0 < b and x1 > a and z0 < d and z1 > c:
            for p in ((x0, a - .06, z0, z1), (b + .1, x1, z0, z1)) if x1 - x0 > z1 - z0 else ((x0, x1, z0, c - .06), (x0, x1, d + .06, z1)):
                if p[1] - p[0] > .1 and p[3] - p[2] > .1: beam(fr, *p, y0, y1, role, name)
            return
    Y.block(role, name, fr, x0, x1, z0, z1, y0, y1)


def rail(fr, pts, y, h=.85, role="timber b"):
    """a plain balustrade along points: posts, two rails"""
    m = M3()
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b); n = max(1, round(L / .95))
        for i in range(n + 1): m.box(a + (c - a) * i / n, b + (d - b) * i / n, .09, .09, y, y + h)
        for q in (.45, h - .04): m.beam((a, y + q, b), (c, y + q, d), .06, .08)
    Y.put(role, "well rails", m, [fr.place()])


def well(fr, x0, x1, z0, z1, y, open_, role="timber b"):
    """rails round a stair well but on the side where the stair arrives"""
    c = {"N": [(x1, z0), (x1, z1), (x0, z1), (x0, z0)], "S": [(x0, z1), (x0, z0), (x1, z0), (x1, z1)], "E": [(x1, z0), (x0, z0), (x0, z1), (x1, z1)], "W": [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]}[open_]
    rail(fr, c, y, role=role)


def door(fr, x, z, y, side, w, h, **look): DOORS.append((fr.place(x, y, z, SIDE[side]), w, h, look))


def chutes(fr, rect, y0, y1, spots, out=.62):
    """ISHI-OTOSHI: flared boxes at the wall's foot, open below, to drop stones on whoever climbs"""
    x0, x1, z0, z1 = rect
    for s, c, w in spots:
        f = {"N": z0, "S": z1, "W": x0, "E": x1}[s]; sg = -1 if s in "NW" else 1; X, Z = (c, f + sg * .04) if s in "NS" else (f + sg * .04, c)
        def make(w=w, h=y1 - y0):
            m = M3(); P = lambda x, y, z: (x, y, z)
            m.rings([[(x, 0, out), (x, h, .05), (x, h, -.0), (x, 0, out - .06)] for x in (-w / 2, w / 2)])
            for x in (-w / 2 + .03, w / 2 - .03): m.rings([[(x + d, 0, 0), (x + d, 0, out - .03), (x + d, h, .02), (x + d, h, 0)] for d in (-.03, .03)])
            n = round(w / .47)
            for i in range(n + 1): x = -w / 2 + .03 + (w - .06) * i / n; m.rings([[(x - .025, 0, out), (x + .025, 0, out), (x + .025, 0, out + .05), (x - .025, 0, out + .05)], [(x - .025, h, .05), (x + .025, h, .05), (x + .025, h, .1), (x - .025, h, .1)]])
            m.block(-w / 2 - .03, w / 2 + .03, out - .08, out + .07, -.02, .1); return m
        Y.share("lacquer", "stone chutes", (w, r4(y1 - y0)), make, fr.place(X, y0, Z, SIDE[s]))


def storey(fr, name, rect, t, y0, yb, y1, floor, wins=(), doors=(), loops=None, sides="NESW", boards0=None, spans=None, avoid=(), step=1.98, trim=True):
    """a storey's outer walls: black boards y0..yb with battens (from boards0), white plaster to y1; `wins` (side, along, width, y0, y1, shutters), `loops` {side: (from, to)}"""
    holes = [tuple(w[:5]) for w in wins] + [tuple(d) for d in doors]
    Y.loops(fr, rect, t, floor, loops or {}, holes, avoid, step)
    Y.shell(fr, name, rect, t, [(y0, yb, "lacquer", .04), (yb, y1, "plaster", 0)], holes, sides)
    Y.battens(fr, rect, boards0 or y0, yb, holes, sides, spans=spans, out=.04, trim=trim)
    for w in wins: Y.lattice(fr, rect, t, *w[:5], shutter=len(w) > 5 and w[5], role="bars")
    for s, c, w, a, b in [h[:5] for h in holes if h[2] < .3]: pass
    return holes


# ==== THE GREAT KEEP ================================================================================================
K = SITE; R1, R3, R5, R6 = (-9.05, 8.15, -7.65, 7.95), (-7.05, 7.05, -6.05, 6.05), (-5.0, 5.0, -4.05, 4.05), (-4.2, 4.2, -4.2, 4.2)
A1, F1, F2, F3, F4, F5, F6 = 4.72, 5.18, 7.78, 10.92, 12.98, 17.02, 21.62
CX, CZ = [-6.93 + 1.98 * i for i in range(8)], [-6 + 2.0 * i for i in range(7)]
I = Frame(-3.1, -18.8, .077); T = Frame(10.96, 8.8, -.05)     # (the north-west small keep; the south-east tower with the moon-viewing room)
sof = lambda ye, over, t=.16: ye - t + SOFFIT * over + .06
XN = -6.05                                                    # (the door between keep and passage)

# walls. The keep's north side west of x -1.8 is the passage's; its south-east corner the tower's
storey(K, "keep 1", R1, .29, 4.3, 6.06, sof(7.03, 1.7), A1, wins=[(s, c, 1.5, 6.3, 7.0) for s, c in (("S", -4.3), ("S", 2.6), ("W", -3.2), ("W", 3.4), ("E", -2.5), ("N", 3.6))],
       doors=[("N", XN, 1.3, A1, 6.75), ("E", 6.85, 1.15, A1, 6.72)], loops={"S": (-7.6, 7.6), "W": (-6.6, 6.8), "E": (-6.6, 5.2), "N": (-1.2, 7.4)}, spans={"N": (-1.55, 8.15), "E": (-7.65, 5.75)}, avoid=[("S", -.45, 2.0, 4, 5)])
storey(K, "keep 2", R1, .29, sof(7.03, 1.7), 9.78, sof(10.66, 1.7), F2, wins=[("S", 0, 5.2, 8.72, 9.62, True), ("W", .3, 3.9, 8.72, 9.62, True), ("E", -.8, 2.0, 8.72, 9.62, True), ("N", 3.4, 2.0, 8.72, 9.62, True)],
       doors=[("E", 6.85, 1.15, F2, 9.72)], loops={"S": (-8.6, 7.6), "W": (-7, 7.4), "E": (-7, 5.4), "N": (-.6, 7.6)}, boards0=8.45, spans={"N": (-1.55, 8.15), "E": (-7.65, 5.75)})
Y.shell(K, "keep 3", R3, .25, [(10.7, 13.05, "inner boards", 0)], [("S", 0, 3.1, 10.92, 12.72)])
Y.shell(K, "keep 5 foot", R5, .2, [(15.36, 16.76, "inner boards", 0)], [("N", 3.95, 1.3, 15.3, 16.8)]); Y.shell(K, "keep 6 foot", (-4.0, 4.0, -4.03, 4.03), .08, [(19.7, 21.45, "inner boards", 0)])
storey(K, "keep 4", R3, .25, 13.05, 14.6, sof(15.3, 1.7), 12.98, wins=[(s, c, w, 13.62, 14.44, True) for s, c, w in (("W", 0, 1.9), ("E", 0, 1.9), ("S", -3.9, 1.0), ("S", 3.9, 1.0), ("N", 0, 1.9))],
       loops={"S": (-6.4, 6.4), "W": (-5.6, 5.6), "E": (-5.6, 5.6), "N": (-6.4, 6.4)}, boards0=13.2)
storey(K, "keep 5", R5, .2, 16.75, 18.85, sof(19.55, 2.0), F5, doors=[("E", 0, 1.9, F5, 18.9), ("W", 0, 1.9, F5, 18.9), ("S", 0, 4.6, F5, 19.1), ("N", 0, 4.6, F5, 19.1)],
       loops={"S": (-4.8, 4.8), "N": (-4.8, 4.8), "E": (-3.8, 3.8), "W": (-3.8, 3.8)}, boards0=17.62, step=1.6)
storey(K, "keep 6", R6, .2, 21.4, 23.33, sof(24.2, 1.13), F6, wins=[(s, 0, 2.2, 22.42, 23.22, True) for s in "NESW"], loops={s: (-3.9, 3.9) for s in "NESW"}, boards0=21.78, step=1.55)
chutes(K, R1, 4.24, 6.0, [("S", -8.0, 1.9), ("S", -.45, 1.9), ("S", 6.4, 1.9), ("W", -6.6, 1.9), ("W", .15, 1.9), ("W", 6.9, 1.9), ("E", -6.6, 1.9), ("E", -.6, 1.9), ("N", 7.1, 1.9), ("N", 1.4, 1.9)])

# roofs
Y.skirt(K, R1, 1.7, R1, 7.03, 8.48, cut={"N": (None, 7.7), "W": (6.0, None) if False else (None, None), "S": (None, 1.85), "E": (4.0, None)}, hips="NE NW SW", c=.12)
S2_ = Y.skirt(K, R1, 1.7, R3, 10.66, 13.24, bays={"S": (1.6, 1.45)})
S3_ = Y.skirt(K, R3, 1.7, R5, 15.3, 17.66, bays={"N": (2.45, 2.2), "S": (2.45, 2.2), "E": (1.15, 1.2), "W": (1.15, 1.2)})
Y.skirt(K, R5, 2.17, R6, 19.55, 21.78)
Y.hipgable(K, R6, 1.13, 24.2, 29.0, 2.15, "z", name="keep top", rh=.5)
Y.dormer(K, S2_["S"], .45, 5.1, 15.75, 1.0, "south gable", lattice=(1.5, 11.75, 13.2), name="south gable")
GAB = {}
for s in "EW": GAB[s] = Y.dormer(K, S3_[s], 0, 3.9, 19.25, .75, "side gables", lattice=(.7, 17.1, 18.1), name=f"{'east' if s == 'E' else 'west'} gable")
for s in "NS": GAB[s] = Y.dormer(K, S3_[s], 0, 3.45, 20.15, 1.05, "undulating gables", kara=True, foot=18.3, field="plaster", lattice=(1.5, 17.9, 18.72), name=f"{'south' if s == 'S' else 'north'} karahafu", rh=.36, wall=.75, back=3.75)
for sg, s in ((1, "S"), (-1, "N")):     # (the projecting window bays of the fifth floor under them)
    B = Solid(); z = lambda a: sg * a
    B.add(-2.52, 2.52, z(3.95), z(5.65), 16.0, 18.0); B.cut(-2.36, 2.36, z(3.8), z(5.49), F5, 19); B.cut(-1.5, 1.5, z(5.3), z(5.8), 17.55, 19)
    Y.put("lacquer", "window bay", B, [K.place()]); Y.battens(K, (-2.52, 2.52, -5.65, 5.65), 16.45, 17.95, [(s, 0, 3.0, 17.55, 18.2)], s, out=0)
    B = Solid(); B.add(-2.52, 2.52, z(3.95), z(5.65), 18.0, 18.5); B.cut(-2.36, 2.36, z(3.8), z(5.49), 17.5, 19); B.cut(-1.5, 1.5, z(5.3), z(5.8), 17.4, 18.72); Y.put("plaster", "window bay head", B, [K.place()])
    Y.lattice(K, (-2.52, 2.52, -5.65, 5.65), .16, s, 0, 3.0, 17.55, 18.72)
for s, (h, _) in GAB.items():      # (the doorways into the gables end under the gables' roofs: no sky over them)
    w, top = (2.34, 19.12) if s in "NS" else (.98, 18.92); us = [w * (i / 8 - 1) for i in range(17)]; pc = K.place(*{"N": (0, 0, R5[2] + .1), "S": (0, 0, R5[3] - .1), "W": (R5[0] + .1, 0, 0), "E": (R5[1] - .1, 0, 0)}[s], SIDE[s])
    for role, a, b in (("inner boards", -.09, -.01), ("plaster", -.01, .09)): Y.put(role, f"gable doorway heads, {role}", M3().strip([(u, top) for u in us], [(u, min(top - .005, h(u) - .1)) for u in us], a, b), [pc])

# SHACHI: the tiger-headed fish on the ridge's ends, the south one the male


def shachi(k=1.0, mouth=.12):
    """head down on the ridge, the body arching up to a spread tail; looks along -z (into the ridge's middle)"""
    m = M3(); P = [(0, .12, .3, .18), (.16, .34, .28, .24), (.42, .46, .25, .24), (.72, .44, .2, .2), (1.0, .32, .14, .15), (1.22, .2, .08, .09)]
    m.rings([[(math.cos(a * PI / 4) * w * k, (y + math.sin(a * PI / 4) * d * .55) * k, (-z + .3 - math.sin(a * PI / 4) * d) * k) for a in range(8)] for y, z, w, d in P])
    m.box(0, .02 * k, .42 * k, .34 * k, 0, mouth * k); m.box(0, -.14 * k, .34 * k, .4 * k, (.14 + mouth) * k, (.34 + mouth) * k, .8)
    for s in (-1, 1):
        m.rings([[(s * (.18 + .3 * u) * k, (y + v) * k, (z + w) * k) for v, w in ((-.02, -.08), (.04, .1), (-.06, .16))] for u, y, z in ((-.2, .3, -.05), (.75, .6, .0))])
        m.rings([[(s * x * k + d, y * k, z * k) for x, y, z in ((0, 1.12, .08), (.34, 1.62, .22), (.12, 1.5, .1), (0, 1.75, .04))] for d in (-.03, .03)])
        m.box(s * .13 * k, -.3 * k, .07 * k, .07 * k, (.3 + mouth) * k, (.4 + mouth) * k)
    for (y, z, w, d), (y1, z1, w1, d1) in zip(P[1:], P[2:]):      # (the spines down its back)
        for q in (.1, .6): b, c = y + (y1 - y) * q, -(z + (z1 - z) * q) + .3 - (d + (d1 - d) * q) * .85; m.rings([[(t, (b + u) * k, (c + v) * k) for u, v in ((0, .06), (.16, -.13), (.17, .06))] for t in (-.02, .02)])
    return m


Y.put("ridges", "shachi, the male", shachi(1.0, .16), [K.place(0, 29.36, 3.05, 0)]); Y.put("ridges", "shachi, the female", shachi(.93, .07), [K.place(0, 29.36, -3.05, PI)])

# floors
WA, WB = (-4.75, -2.3, -3.6, -2.4), (4.0, 6.4, 2.35, 3.55)       # wells in the 2nd floor
WC, WD, WE, WF = (-4.35, -1.3, 4.35, 5.55), (-5.15, -3.0, 2.35, 3.55), (3.3, 4.6, -4.0, -1.2), (.3, 2.55, -3.1, -1.9)
slab("floor", "keep floor 1, the warriors' passage", K, -8.8, 7.9, -7.4, 7.7, A1, .5)
slab("floor", "keep floor 1", K, -7.08, 7.08, -6.15, 6.15, F1, .46)
slab("floor", "keep floor 2", K, -8.8, 7.9, -7.4, 7.7, F2, holes=[WA, WB])
slab("floor", "keep floor 3", K, -6.85, 6.85, -5.85, 5.85, F3, holes=[WC]); slab("floor", "keep floor 4", K, -6.85, 6.85, -5.85, 5.85, F4, .2, holes=[WD, (.0, 2.0, -5.0, -3.4)])
slab("floor", "keep floor 5", K, -4.85, 4.85, -3.9, 3.9, F5, .2, holes=[WE]); slab("floor", "keep floor 6", K, -4.05, 4.05, -4.05, 4.05, F6, .2, holes=[WF])
for s in (-1.62, 1.55): Y.block("inner boards", "gable room cheeks", K, s, s + .07, 6.0, 8.2, 10.8, 13.75)      # (the rooms in the gables: boarded sides)
for s in (-1.2, 1.13):
    for x in (-7.45, 4.95): Y.block("inner boards", "gable room cheeks", K, x, x + 2.5, s, s + .07, 16.7, 17.95)
slab("floor", "lattice room floor", K, -1.6, 1.6, 5.8, 7.9, F3, .2)
for sg in (-1, 1): slab("floor", "bay floors", K, -2.4, 2.4, *sorted((sg * 3.85, sg * 5.55)), F5, .2); slab("floor", "gable floors", K, *sorted((sg * 4.8, sg * 7.4)), -1.15, 1.15, F5, .2)
Y.block("timber b", "hoist hatch rails", K, 0, 2, -5.05, -4.99, F4 + .5, F4 + .58); Y.block("timber b", "hoist hatch rails", K, 0, 2, -3.41, -3.35, F4 + .5, F4 + .58)
for x in (-.03, 2.03): Y.block("timber b", "hoist hatch rails", K, x - .03, x + .03, -5.05, -3.35, F4 + .5, F4 + .58)
for x in (-.03, 2.03):
    for z in (-5.02, -3.38): post(K, x, z, F4, F4 + .62, .09, "timber b")
for (a, b, c, d), (e, f, g, h), y in ((R1, R3, 10.63), (R3, R5, 15.36), (R5, (-4.0, 4.0, -4.0, 4.0), 19.72)):    # the ceilings of the outer passages under the pent roofs
    S = Solid(); S.add(a + .1, b - .1, c + .1, d - .1, y, y + .07); S.cut(e + .15, f - .15, g + .15, h - .15, y - 1, y + 1); y == 15.36 and S.cut(3.3, 4.6, -4.8, -3.8, y - 1, y + 1); Y.put("ceiling", "passage ceiling", S, [K.place()])

flight("stairs", "stair 1 west", K, -4.95 + .1, -3.0, "E", 1.0, F1, 9, .2889, .25); flight("stairs", "stair 1 east", K, 6.55, 2.95, "W", 1.0, F1, 9, .2889, .25)
flight("stairs", "stair 2", K, -4.35, 4.95, "E", 1.0, F2, 11, .28545, .25); flight("stairs", "stair 3", K, -5.05, 2.95, "E", 1.0, F3, 7, .2943, .25)
flight("stairs", "stair 4", K, 3.95, -5.0, "S", 1.1, F4, 14, .28857, .25)
flight("stairs", "stair 5 lower", K, -2.6, -2.5, "E", 1.05, F5, 8, .2875, .25, landing=.85)
flight("stairs", "stair 5 upper", K, .25, -2.5, "E", 1.05, F5 + 2.3, 8, .2875, .25)
for x in (-.5, .15):
    for z in (-2.94, -2.06): post(K, x, z, F5, F5 + 2.18, .12, "timber b")
for w, y, o in ((WA, F2, "E"), (WB, F2, "W"), (WC, F3, "E"), (WD, F4, "E"), (WE, F5, "S"), (WF, F6, "E")): well(K, w[0] - .05, w[1] + .05, w[2] - .05, w[3] + .05, y, o)
Y.put("timber b", "stair rails", (lambda m: [m.beam(a, b, .06, .08) for a, b in ()] and m or m)(M3().beam((-2.45, F5 + 1.1, -1.94), (-.6, F5 + 3.2, -1.94), .06, .08).beam((-.6, F5 + 3.2, -1.94), (.25, F5 + 3.2, -1.94), .06, .08).beam((.25, F5 + 3.2, -1.94), (1.5, F5 + 4.7, -1.94), .06, .08)
      .box(-.55, -1.94, .07, .07, F5 + 2.2, F5 + 3.2).box(.2, -1.94, .07, .07, F5 + 2.2, F5 + 3.2).box(-2.4, -1.94, .07, .07, F5, F5 + 1.15)), [K.place()])

# the forest of posts, the beams under each floor
for x in CX:
    for z in CZ:
        post(K, x, z, F1, F2 - .22, R.choice((.27, .29, .31)))
        if not (WA[0] < x < WA[1] and WA[2] < z < WA[3]): post(K, x, z, F2, F3 - .22, R.choice((.25, .27)))
        if abs(x) < 6 and abs(z) < 5: post(K, x, z, F3, F4 - .2, .25)
for x in CX: beam(K, x - .13, x + .13, -7.4, 7.7, F2 - .5, F2 - .2); beam(K, x - .13, x + .13, -5.9, 5.9, F3 - .52, F3 - .2); beam(K, x - .1, x + .1, -5.85, 5.85, F4 - .3, F4 - .18)
for z in CZ[::2]: beam(K, -8.8, 7.9, z - .12, z + .12, F2 - .72, F2 - .48); beam(K, -6.9, 6.9, z - .12, z + .12, F3 - .74, F3 - .5)
for y0, y1 in ((A1, 7.3), (F2, 10.5)):      # (half posts along the outer walls of the passage, a rail between them)
    for x in CX:
        for z in (R1[2] + .36, R1[3] - .36):
            if not (y0 == A1 and z < 0 and abs(x - XN) < .9): post(K, x, z, y0, y1, .16)
    for z in CZ:
        for x in (R1[0] + .36, R1[1] - .36):
            if not (x > 0 and 6.0 < z < 7.6): post(K, x, z, y0, y1, .16)
for x in CX:
    for z in (-5.72, 5.72): post(K, x, z, F3, F4 - .2, .16); post(K, x, z, F4, 15.36, .16)
for z in CZ[1:-1]:
    for x in (-6.72, 6.72): post(K, x, z, F3, F4 - .2, .16); post(K, x, z, F4, 15.36, .16)

# THE FOURTH FLOOR: the lord's room, three bays by three, planed cypress posts, raised mats, bamboo blinds rolled half up
LX, LZ = (-.99, 4.95), (-2.0, 4.0)
for x in CX[1:-1]:
    for z in CZ[1:-1]:
        lord = LX[0] - .1 <= x <= LX[1] + .1 and LZ[0] - .1 <= z <= LZ[1] + .1; edge = lord and (abs(x - LX[0]) < .1 or abs(x - LX[1]) < .1 or abs(z - LZ[0]) < .1 or abs(z - LZ[1]) < .1)
        if edge or (not lord and not (WE[0] - .3 < x < WE[1] + .3 and z < -1) and not (WD[0] < x < WD[1] + .1 and WD[2] < z < WD[3])): post(K, x, z, F4, F5 - .2, .2 if lord else .24, "cypress" if lord else None)
for x in CX[1:-1]: beam(K, x - .12, x + .12, -4.1, 4.1, F5 - .5, F5 - .2)
slab("floor", "lord's dais", K, LX[0], LX[1], LZ[0], LZ[1], F4 + .16, .16)


def mats(fr, x0, x1, z0, z1, y, name="tatami"):
    """TATAMI two to a square, turned by turns, with their dark cloth borders"""
    nx, nz = round((x1 - x0) / 1.9), round((z1 - z0) / 1.9); a, b = (x1 - x0) / nx, (z1 - z0) / nz
    for i in range(nx):
        for j in range(nz):
            for k in (0, 1):
                along = (i + j) % 2; X, Z = x0 + a * (i + .5), z0 + b * (j + .5)
                if along: Z += b * (k - .5) / 2; w, l = a, b / 2
                else: X += a * (k - .5) / 2; w, l = a / 2, b
                Y.block("tatami" if along else "tatami turned", name, fr, X - w / 2 + .01, X + w / 2 - .01, Z - l / 2 + .01, Z + l / 2 - .01, y, y + .055)
                for s in (-1, 1):
                    if along: Y.block("tatami edge", "mat borders", fr, X - w / 2 + .01, X + w / 2 - .01, Z + s * (l / 2 - .035) - .022, Z + s * (l / 2 - .035) + .022, y + .003, y + .06)
                    else: Y.block("tatami edge", "mat borders", fr, X + s * (w / 2 - .035) - .022, X + s * (w / 2 - .035) + .022, Z - l / 2 + .01, Z + l / 2 - .01, y + .003, y + .06)


mats(K, LX[0] + .14, LX[1] - .14, LZ[0] + .14, LZ[1] - .14, F4 + .16)
for z in LZ:                                # (nageshi: the planed ties round the room, the lintel wall over them; the blinds under it)
    Y.block("cypress x", "nageshi", K, LX[0], LX[1], z - .13, z + .13, F4 + 2.1, F4 + 2.24); Y.block("plaster in", "lintel walls", K, LX[0], LX[1], z - .04, z + .04, F4 + 2.24, F5 - .88)
for x in LX:
    Y.block("cypress z", "nageshi", K, x - .13, x + .13, LZ[0], LZ[1], F4 + 2.1, F4 + 2.24); Y.block("plaster in", "lintel walls", K, x - .04, x + .04, LZ[0], LZ[1], F4 + 2.24, F5 - .88)


def blind(w, h=.42):
    m = M3(); m.block(-w / 2, w / 2, -.012, .012, -h, 0); m.rings([[(x, -h + .06 * math.cos(a * PI / 3), .06 * math.sin(a * PI / 3)) for a in range(6)] for x in (-w / 2, w / 2)]); return m


for i in range(3):
    c = LX[0] + 1.98 * (i + .5); e = LZ[0] + 2 * (i + .5)
    for z in LZ[1:]: Y.share("blinds", "bamboo blinds", 1, lambda: blind(1.72), K.place(c, F4 + 2.1, z)); Y.share("silk", "blind borders", 1, lambda: M3().block(-.86, .86, -.02, .02, -.1, 0).block(-.86, -.79, -.02, .02, -.42, 0).block(.79, .86, -.02, .02, -.42, 0).block(-.04, .04, -.02, .02, -.42, 0), K.place(c, F4 + 2.1, z))
    for x in LX: Y.share("blinds", "bamboo blinds", 1, lambda: blind(1.72), K.place(x, F4 + 2.1, e, PI / 2)); Y.share("silk", "blind borders", 1, None, K.place(x, F4 + 2.1, e, PI / 2))
Y.block("ceiling pale", "lord's room ceiling", K, LX[0] + .05, LX[1] - .05, LZ[0] + .05, LZ[1] - .05, F5 - .94, F5 - .88)

# THE FIFTH FLOOR, the council of war: posts round three bays by three, great curved beams, braces
for x, z in [(x, z) for x in (-4.65, -2.97, -.99, .99, 2.97, 4.65) for z in (-3.7, 3.7)] + [(x, z) for x in (-4.65, 4.65) for z in (-1.9, 1.9)]:
    if abs(z) > 3 and abs(x) < 2: continue
    if x > 2.9 and x < 3.1 and z < 0: x = 2.75
    post(K, x, z, F5, 19.72, .2)
for x in (-2.97, 2.72):
    for z in (-3.5, 0, 3.5): post(K, x, z, F5, F6 - .2, .27)
for x in (-2.97, 2.72):
    for z0, z1 in ((-3.5, 0), (0, 3.5)):      # (a naturally bent log from post to post, and slanting braces)
        Y.put(R.choice(WOOD) + " z", "bent beams", M3().bar([(x, 20.35 + .38 * math.sin(PI * k / 6), z0 + (z1 - z0) * k / 6) for k in range(7)], [(.17 * math.cos(a * PI / 4 + .4), .17 * math.sin(a * PI / 4 + .4)) for a in range(8)]), [K.place()])
        Y.put("timber b", "braces", M3().beam((x, F5 + 1.75, z0 + .1), (x, 20.3, z0 + 1.35), .12, .16), [K.place()])
for x in (-4.0, -1.0, 1.0, 4.0): beam(K, x - .12, x + .12, -4.0, 4.0, F6 - .48, F6 - .2)
for z in (-3.5, 0, 3.5): beam(K, -4.0, 4.0, z - .14, z + .14, F6 - .74, F6 - .46)

# (the roof boards over the open top floor, laid on the rafters: seen from below)
top = lambda e, d=.2: 24.2 + 4.8 * (.7 * e / 5.33 + .3 * (e / 5.33) ** 2) - d
for sg in (-1, 1):
    Y.put("ceiling", "roof boards", M3().sheet([[(sg * (5.33 - e), top(e), z) for z in (-max(2.95, 5.33 - e), max(2.95, 5.33 - e))] for e in (1.42, 2.4, 3.4, 4.4, 5.2)], .04), [K.place()])
    Y.put("ceiling", "roof boards", M3().sheet([[(x * (5.33 - e), top(e), sg * (5.33 - e)) for x in (-1, 1)] for e in (1.42, 1.9, 2.5)], .04), [K.place()])
    Y.put("ceiling", "roof end boards", M3().strip([(u, top(5.33 - abs(u))) for u in (-2.9, -1.5, 0, 1.5, 2.9)], [(u, 25.0) for u in (-2.9, -1.5, 0, 1.5, 2.9)], sg * 2.72 - .02, sg * 2.72 + .02), [K.place()])
m = M3()      # (and the strip from the walls up to them)
for sg in (-1, 1): m.sheet([[(sg * 4.02, 24.3, z) for z in (-4.02, 4.02)], [(sg * 3.86, 25.03, z) for z in (-3.86, 3.86)]], .03); m.sheet([[(x, 24.3, sg * 4.02) for x in (-4.02, 4.02)], [(x, 25.03, sg * 3.86) for x in (-3.86, 3.86)]], .03)
Y.put("ceiling", "roof foot boards", m, [K.place()])
for i in range(8):
    u = -2.8 + .8 * i
    for sg in (-1, 1): Y.put("timber b x", "roof rafters", M3().bar([(sg * (5.33 - e), top(e, .33), u) for e in (1.5, 3.3, 5.1)], [(-.05, -.07), (.05, -.07), (.05, .07), (-.05, .07)]), [K.place()])

# THE SIXTH FLOOR: the goddess of the twenty-sixth night in the open roof frame, the great crossing beams, the levers that hold the eaves
for x, z in [(x, z) for x in (-2.95, -1, 1, 2.95) for z in (-3, 3)] + [(x, z) for x in (-2.95, 2.95) for z in (-1, 1)]: post(K, x, z, F6, 24.55, .22)
for x, z in [(x, z) for x in (-3.85, -2, 0, 2, 3.85) for z in (-3.85, 3.85)] + [(x, z) for x in (-3.85, 3.85) for z in (-2, 0, 2)]:
    if abs(x) + abs(z) > 4: post(K, x, z, F6, 22.35 if min(abs(x), abs(z)) < .1 else 24.4, .16)
for q in (-2.95, 2.95): beam(K, q - .15, q + .15, -4.0, 4.0, 24.85, 25.15); beam(K, -4.0, 4.0, q - .15, q + .15, 24.55, 24.85)
for q in (-1, 1): beam(K, q - .15, q + .15, -4.0, 4.0, 24.85, 25.15); beam(K, -4.0, 4.0, q - .14, q + .14, 24.55, 24.85)
for z in (-1.0, 1.0): post(K, 0, z, 24.85, 28.6, .2, name="king posts")
beam(K, -.13, .13, -2.9, 2.9, 28.45, 28.7); m = M3()
for sg in (-1, 1): beam(K, sg * 2.2 - .1, sg * 2.2 + .1, -2.9, 2.9, 26.2, 26.4)
for z in (-1.0, 1.0): beam(K, -2.4, 2.4, z - .1, z + .1, 26.0, 26.2); post(K, -2.2, z, 25.15, 26.2, .16, name="king posts"); post(K, 2.2, z, 25.15, 26.2, .16, name="king posts")
for i in range(9):      # (hanegi: the great levers, lying from the eaves up over the beams)
    u = -3.2 + .8 * i
    for sg in (-1, 1): m.beam((sg * 3.95, 24.45, u), (sg * 1.1, 25.75, u * .82), .13, .16)
Y.put("timber a x", "eave levers", m, [K.place()])
S = M3()      # the shrine on its shelf on the beams, its straw rope
S.block(-.5, .5, -.32, .32, .0, .08); S.block(-.38, .38, -.24, .2, .08, .62); S.rings([[(x, .62, z), (x, .92, 0), (x, .56, -z * 1.3)] for x in (-.55, .55) for z in (.42,)]); S.block(-.2, .2, .2, .23, .12, .55); S.block(-.03, .03, .22, .26, .12, .55)
Y.put("cypress", "shrine of the twenty-sixth night", S, [K.place(0, 25.15, 0)], "THE SHRINE of Nijuroku-yashin, goddess of the 26th night, on the beams of the top floor: she promised a page of the guard in 1618 that the castle would be safe if rice were offered every month")
for z in (-.35, .35): beam(K, -1.0, 1.0, z - .06, z + .06, 25.09, 25.15)
Y.put("straw", "shrine rope", M3().bar([(-.62 + .124 * i, 25.77 - .16 * math.sin(PI * i / 10), .4) for i in range(11)], [(.045 * math.cos(a * PI / 3), .045 * math.sin(a * PI / 3)) for a in range(6)]), [K.place()])
Y.put("paper", "shrine papers", (lambda m: [m.block(x - .05, x + .05, .37, .4, 25.27, 25.63) for x in (-.36, -.12, .12, .36)] and m)(M3()), [K.place()])

# ==== THE NORTH-WEST SMALL KEEP AND THE PASSAGE ======================================================================
RI, RJ = (-4.65, 4.65, -4.1, 4.1), (-2.85, 2.85, -2.45, 2.45); G1, G2, G3, G4 = 3.2, 5.9, 8.7, 11.0; XE = .65
zk = lambda x: (11.15 + x * .0769) / .997      # (the keep's north wall in this frame)
storey(I, "inui 1", RI, .25, 3.05, 4.35, sof(5.2, 1.15), G1, wins=[("W", 0, 1.3, 4.5, 5.1), ("N", 1.4, 1.3, 4.5, 5.1), ("E", 0, 1.3, 4.5, 5.1)], doors=[("S", -3.7, 1.3, G1, 5.2)], loops={"N": (-4.4, 4.4), "W": (-3.9, 3.9), "E": (-3.9, 3.9)}, spans={"S": (XE, 4.65)}, step=1.82)
storey(I, "inui 2", RI, .25, sof(5.2, 1.15), 7.7, sof(8.6, 1.15), G2, wins=[("W", -1.0, 2.2, 6.75, 7.55, True), ("N", 0, 2.2, 6.75, 7.55, True), ("E", -1.0, 1.4, 6.75, 7.55, True)], doors=[("S", -2.6, 1.5, G2, 7.9)], loops={"N": (-4.4, 4.4), "W": (-3.9, 3.9), "E": (-3.9, 3.9)}, boards0=6.3, spans={"S": (XE, 4.65)}, step=1.82)
Y.shell(I, "inui 3", RJ, .2, [(8.5, 11.15, "inner boards", 0)])
storey(I, "inui 4", RJ, .2, 11.15, 12.55, sof(13.4, 1.2), G4, wins=[("E", 0, 1.3, 11.72, 12.45, True)], doors=[("N", 0, .95, 11.7, 12.62), ("W", 0, .95, 11.7, 12.62)], loops={"N": (-2.7, 2.7), "S": (-2.7, 2.7), "W": (-2.3, 2.3), "E": (-2.3, 2.3)}, boards0=11.25, step=1.45)


def flame(w, h):
    """KATOMADO, the flame-headed window of the Zen halls: its black frame filling the square opening, upright bars"""
    O = lambda k, n=9: [(-w / 2 * k * 1.08, 0), (-w / 2 * k, h * .3), (-w / 2 * k * .97, h * .52)] + [(-w / 2 * k * (1 - i / 5) ** .75, h * (.62 + .32 * k * (i / 5) ** .8)) for i in range(1, 5)] + [(0, h * (.58 + .4 * k))]
    a = O(.86); b = [(-w / 2 - .03, y) for _, y in a[:3]] + [(-w / 2 - .03, h * .75), (-w / 2 - .03, h + .04), (-w * .36, h + .04), (-w * .15, h + .04), (0, h + .04)]
    m = M3()
    for s in (-1, 1): m.rings([[(s * x, y, z) for x, y in q] for z, q in ((0, 0),) for q in ()]) if False else m.tris(*_ribbon([(s * x, y) for x, y in a], [(s * x, y) for x, y in b], -.06, .09))
    for i in range(1, 4): m.box((i - 2) * w * .21, 0, .05, .06, 0, h * (.84 if i != 2 else .95))
    m.box(0, 0, w, .06, h * .4, h * .44); return m


def _ribbon(a, b, z0, z1):
    from matsumoto_kit import _strip
    return _strip(a, b, z0, z1)


for s, X, Z in (("N", 0, -2.45), ("W", -2.85, 0)): Y.share("lacquer rib", "flame-headed windows", 1, lambda: flame(.95, .92), I.place(X, 11.7, Z, SIDE[s]))
chutes(I, RI, 3.0, 4.3, [("N", -3.7, 1.8), ("N", 3.7, 1.8), ("W", -3.2, 1.7), ("E", -3.2, 1.7), ("E", 3.2, 1.7)])
W1, W2 = (-4.65, XE, 4.0, 11.0), (-4.65, XE, 4.0, 11.35)
for r, s in ((W1, "W"), (W2, "E")):
    lo = 3.05 if s == "W" else .9
    storey(I, f"passage {s} 1", r, .22, lo, 4.35, sof(5.2, 1.15), G1, wins=[(s, 5.4 if s == "W" else 10.0, 1.2, 4.5, 5.1)], doors=[("E", 7.35, 2.0, 1.0, 3.7)] if s == "E" else [], loops={"W": (4.3, 10.8)} if s == "W" else {}, sides=s, spans={s: (4.1, r[3])}, boards0=lo)
    storey(I, f"passage {s} 2", r, .22, sof(5.2, 1.15), 7.7, sof(8.6, 1.15), G2, wins=[(s, 6.2, 2.4, 6.75, 7.55, True)], loops={s: (4.4, 10.6)}, sides=s, boards0=6.3, spans={s: (4.1, r[3])})
Y.skirt(I, RI, 1.15, RI, 5.2, 6.42, sides="NES", cut={"S": (1.15 + 5.3, None)}, hips="NW NE SE", c=.12)
S4_ = Y.skirt(I, RI, 1.15, RJ, 8.6, 11.2, sides="NE", hips="NE SE NW"); Y.skirt(I, RI, 1.15, RJ, 8.6, 11.2, sides="S", cut={"S": (3.2, None)}, hips="")
prof1 = lambda e: 5.2 + 1.22 * (.88 * e / 1.25 + .12 * (e / 1.25) ** 2)
Lw = 5.25 + 10.9 - .15; Y.slope(I, -5.8, (-5.25 + 10.75) / 2, "W", 16.0, 1.25, prof1, ("hip", 1.0), ("cut", 0), lift=.35, over=1.15)
Y.slope(I, XE + 1.15, 7.7, "E", 7.4, 1.25, prof1, ("cut", .35), ("cut", 2.4), over=1.15)
# the long west slope of the small keep runs on over the passage; the passage's own ridge
pw = lambda e: 8.6 + 2.6 * (.78 * e / 2.95 + .22 * (e / 2.95) ** 2)
Y.slope(I, -5.8, (-5.25 + 2.45) / 2, "W", 7.7, 2.95, pw, ("hip", 1.0), ("cut", 0), lift=.35, over=1.15)
hw = (XE + 1.15 + 5.8) / 2; pr = lambda e: 8.6 + 2.75 * (.8 * e / hw + .2 * (e / hw) ** 2)
Y.slope(I, -5.8, (2.45 + 10.8) / 2, "W", 8.35, hw, pr, ("cut", 0), ("cut", 0), over=1.15); Y.slope(I, XE + 1.15, (2.45 + 11.3) / 2, "E", 8.85, hw, pr, ("cut", 0), ("cut", 0), over=1.15)
Y.ridge("passage ridge", I, [(-5.8 + hw, 11.3, 2.5), (-5.8 + hw, 11.3, 11.0)], .4, .5, ())
Y.hipgable(I, RJ, 1.2, 13.4, 16.3, 1.45, "x", name="inui top", rh=.45, v=.32)
for s, a in ((-1, -PI / 2), (1, PI / 2)): Y.share("ridges", "small shachi", 1, lambda: shachi(.72), I.place(s * 2.45, 16.62, 0, a))
WI, WJ, WL = (.2, 3.1, 1.65, 2.85), (-2.0, .85, -2.05, -.95), (-1.45, .95, .8, 1.95)
slab("floor", "inui floor 1", I, -4.45, 4.45, -3.9, 3.9, G1, .3); slab("floor", "inui floor 2", I, -4.45, 4.45, -3.9, 3.9, G2, holes=[WI])
slab("floor", "inui floor 3", I, -2.7, 2.7, -2.3, 2.3, G3, holes=[WJ]); slab("floor", "inui floor 4", I, -2.7, 2.7, -2.3, 2.3, G4, .2, holes=[WL])
S = Solid(); S.add(-4.5, 4.5, -4, 4, 8.42, 8.5); S.cut(-2.8, 2.8, -2.4, 2.4, 8, 9); Y.put("ceiling", "inui passage ceiling", S, [I.place()])
Y.block("ceiling", "inui top ceiling", I, -2.7, 2.7, -2.3, 2.3, 13.5, 13.56)
flight("stairs", "inui stair 1", I, .3, 2.25, "E", 1.0, G1, 10, .27, .25); flight("stairs", "inui stair 2", I, -1.95, -1.5, "E", .95, G2, 10, .28, .25); flight("stairs", "inui stair 3", I, .85, 1.38, "W", .95, G3, 8, .2875, .25)
well(I, *WI, G2, "E"); well(I, *WJ, G3, "E"); well(I, *WL, G4, "W")
ROUND = lambda r, h: M3().lathe([(r, 0), (r * 1.02, h * .4), (r * .95, h)], 10)
for x in (-3.64, -1.82, 0, 1.82, 3.64):       # (posts of hemlock left round)
    for z in (-3.1, 0, 3.1):
        for y0, y1 in ((G1, G2 - .22), (G2, G3 - .22)):
            r = .2 if x == 0 == z else .13
            if abs(x) > 2.9 or abs(z) > 2.5 or (x == 0 == z): Y.share(R.choice(WOOD), "round posts", (r, r4(y1 - y0)), lambda: ROUND(r, y1 - y0), I.place(x, y0, z))
for x, z in [(x, z) for x in (-2.5, -.85, .85, 2.5) for z in (-2.1, 2.1)] + [(x, 0) for x in (-2.5, 2.5)]:
    for y0, y1 in ((G3, G4 - .2), (G4, 13.5)): Y.share(R.choice(WOOD), "round posts", (.1, r4(y1 - y0)), lambda: ROUND(.1, y1 - y0), I.place(x, y0, z))
for y in (G2 - .5, G3 - .52):
    for x in (-3.64, -1.82, 0, 1.82, 3.64): beam(I, x - .12, x + .12, -3.95, 3.95, y, y + .3)
beam(I, -2.7, 2.7, -.1, .1, G4 - .3, G4 - .19)

# the passage: the entrance from the bailey, broad stone steps up inside, a wooden stair to the keep
flight("steps", "entrance steps", I, XE + .9 + 1.4, 7.35, "W", 2.6, 0, 4, .25, .35, soffit=0, landing=0); slab("steps", "entrance landing", I, XE - .3, XE + .92, 6.05, 8.65, 1.0, 1.4)
Y.put("steps", "entrance floor", (lambda S: (S.add(-.9, XE - .2, 6.1, 8.75, -.3, 1.0), S)[1])(Solid()), [I.place()], walked=True)
flight("steps", "stone stairs inside", I, -.85, 7.35, "W", 2.35, 1.0, 8, .275, .29, soffit=0, landing=0)
slab("floor", "passage floor 1", I, -4.45, XE - .2, 3.85, 6.12, G1, .3); slab("floor", "passage floor west", I, -4.45, -3.16, 6.0, 9.15, G1, .3)
Y.block("inner boards", "passage side boards", I, -3.2, XE - .2, 6.02, 6.12, .5, G1 - .02); Y.block("inner boards", "passage side boards", I, -3.24, -3.16, 6.1, 9.15, .9, G1 - .25) if False else None
Y.put("base stone", "passage foundation", (lambda S: (S.add(-4.6, -3.2, 3.9, 9.3, -.5, G1 - .3), S)[1])(Solid()), [I.place()])
flight("stairs", "passage stair", I, -3.8, 8.95, "S", 1.1, G1, 6, .2533, .25); slab("floor", "keep threshold", I, -4.45, -3.1, 10.75, 11.5, A1, .25)
for z in (10.4, 11.0): post(I, -3.2, z, 2.4, A1 - .2, .14)
rail(I, [(-3.12, 6.12), (XE - .3, 6.12)], G1); rail(I, [(-3.12, 8.72), (-3.12, 9.1), ], G1); rail(I, [(-3.12, 10.35), (-3.12, 10.85)], A1)
WW = (-4.43, -3.0, 7.9, 11.4); slab("floor", "passage floor 2", I, -4.45, XE - .2, 3.85, 11.15, G2, holes=[WW]); rail(I, [(-4.4, 7.85), (-2.95, 7.85), (-2.95, 10.9)], G2)
Y.block("ceiling", "passage ceiling 2", I, -4.5, XE - .1, 4.0, 11.2, 8.5, 8.56)
for z in (4.4, 6.2, 8.8, 10.7):
    for x in (-4.3, .3):
        if x < 0 or z != 10.7: post(I, x, z, G1 if x < 0 and z < 9 else .2 if x > 0 else 4.72, G2 - .2, .18); post(I, x, z, G2, 8.5, .18)
Y.put("timber a z", "bent beam of the passage", M3().bar([(-2.0 + .22 * math.sin(k * .9), 7.86 + .3 * math.sin(PI * k / 8), 4.2 + 6.7 * k / 8) for k in range(9)], [(.2 * math.cos(a * PI / 4 + .4), .2 * math.sin(a * PI / 4 + .4)) for a in range(8)]), [I.place()])
for z in (4.4, 7.5, 10.6): beam(I, -4.4, .4, z - .1, z + .1, 8.2, 8.5)
door(I, XE - .11, 7.35, 1.0, "E", 2.0, 2.7, style="gate")
door(K, XN, -7.5, A1, "N", 1.3, 2.0); door(I, -3.7, 3.98, G1, "S", 1.3, 2.0)

# ==== THE SOUTH-EAST TOWER AND THE MOON-VIEWING ROOM =================================================================
RT = (-2.5, 2.5, -3.05, 3.05); H2, RM, VM, VY = 8.2, (2.5, 9.7, -2.6, 2.6), (2.5, 10.75, -3.65, 3.65), 4.66
storey(T, "tatsumi 1", RT, .2, 3.95, 6.0, sof(7.0, 1.1), A1, wins=[("S", 0, 1.5, 6.2, 6.85), ("N", .3, 1.5, 6.2, 6.85)], doors=[("W", -2.15, 1.3, A1, 6.75), ("E", 0, 1.9, A1, 6.75)], loops={"S": (-2.3, 2.3), "N": (-2.3, 2.3), "W": (.2, 2.9)}, spans={"W": (-.6, 3.05)}, sides="NSWE", step=1.6)
storey(T, "tatsumi 2", RT, .2, sof(7.0, 1.1), 9.7, sof(10.5, 1.1), H2, wins=[], doors=[("W", -2.15, 1.3, H2, 9.95), ("N", 0, .95, 8.75, 9.67), ("S", 0, .95, 8.75, 9.67)], loops={"S": (-2.4, 2.4), "N": (-2.4, 2.4), "E": (-2.9, 2.9), "W": (.2, 2.9)}, boards0=8.1, spans={"W": (-.6, 3.05)}, step=1.25)
for s, Z in (("N", -3.05), ("S", 3.05)): Y.share("lacquer rib", "flame-headed windows", 1, None, T.place(0, 8.75, Z, SIDE[s]))
chutes(T, RT, 3.9, 5.9, [("S", -1.4, 1.7), ("S", 1.4, 1.7)])
Y.skirt(T, RT, 1.1, RT, 7.0, 8.2, sides="NS", cut={"N": (1.1, 1.05), "S": (None, 1.1)}, hips="SW", c=.12); Y.skirt(T, RT, 1.1, RT, 7.0, 8.2, sides="W", cut={"W": (3.3, None)}, hips="", c=.12)
Y.hipgable(T, RT, 1.1, 10.6, 14.0, 1.4, "x", name="tatsumi top", ends=("gable", "gable"), rh=.45, v=.32)
Y.share("ridges", "small shachi", 1, None, T.place(2.15, 14.32, 0, PI / 2))
Y.hipgable(T, RM, 1.55, 7.0, 10.35, 0, "x", name="moon room", ends=(("cut", 1.55), "hip"), rh=.42, lift=.25)
slab("floor", "tatsumi floor 1", T, -2.4, 2.6, -2.9, 2.9, A1, .4); slab("floor", "tatsumi floor 2", T, -2.4, 2.35, -2.9, 2.9, H2, holes=[(-2.15, -1.05, -1.4, 1.9)])
for y, t in ((A1, .4), (H2, .22)): slab("floor", "tower thresholds", T, -3.0, -2.35, -2.8, -1.5, y, t)
flight("stairs", "tatsumi stair", T, -1.6, -1.4, "S", 1.0, A1, 12, .29, .25); well(T, -2.2, -1.0, -1.45, 1.9, H2, "S")
Y.block("ceiling", "tatsumi ceiling", T, -2.4, 2.4, -2.95, 2.95, 10.3, 10.36)
for x in (-2.2, 0, 2.2):
    for z in (-2.75, -.9, .95, 2.75):
        if x == 0 and abs(z) < 2 or (x < 0 and z == -2.75 and False): continue
        if not (x < 0 and z in (-2.75, .95)): post(T, x, z, A1, H2 - .2, .14)
        if abs(z) > 2 or x > 0: post(T, x, z, H2, 10.3, .14)
for z in (-2.0, 0, 2.0): beam(T, -2.4, 2.4, z - .08, z + .08, H2 - .42, H2 - .2)
door(K, 8.0, 6.85, A1, "E", 1.15, 2.0); door(T, -2.4, -2.15, H2, "W", 1.3, 1.75) if False else None

# TSUKIMI-YAGURA: no loop, no chute: three sides of thin sliding doors, a vermilion gallery, a ceiling like a boat's bottom
for s in "NS": pass
Y.shell(T, "moon room foot", (2.4, 9.7, -2.6, 2.6), .28, [(2.5, 4.45, "plaster", 0)], [("S", 6.2, 1.9, 3.05, 3.75), ("N", 4.4, 1.7, 3.05, 3.75), ("E", 0, 1.6, 3.05, 3.75), ("N", 7.7, 2.4, 2.4, 2.9)], "NSE")
for s, c, w in (("S", 6.2, 1.9), ("N", 4.4, 1.7), ("E", 0, 1.6)): Y.lattice(T, (2.4, 9.7, -2.6, 2.6), .28, s, c, w, 3.05, 3.75)
WT = (3.35, 7.4, -2.42, -1.45)
slab("floor", "moon room floor", T, 2.35, 9.7, -2.6, 2.6, A1, .28, holes=[WT]); S = Solid(); S.add(2.5, 10.75, -3.65, 3.65, VY - .14, VY); S.cut(2.0, 9.68, -2.58, 2.58, 4, 5); Y.put("vermilion floor", "moon-viewing gallery", S, [T.place()], walked=True)
mats(T, 3.0, 9.35, -1.25, 2.3, A1 + .0)
flight("stairs", "stair to the garden door", T, 7.4, -1.93, "W", .9, .3, 15, .29467, .25); rail(T, [(3.35, -1.4), (7.45, -1.4), (7.45, -2.4)], A1)
PM = [(x, z) for x in (2.75, 4.35, 6.1, 7.85, 9.58) for z in (-2.48, 2.48)] + [(9.58, z) for z in (-.85, .85)]
for x, z in PM: post(T, x, z, A1, 7.05, .15, "moon wood")
for z in (-2.48, 2.48): Y.block("moon wood x", "moon room lintels", T, 2.6, 9.66, z - .08, z + .08, 6.55, 6.68); Y.block("plaster", "moon room heads", T, 2.6, 9.62, z - .05, z + .05, 6.68, 7.3)
Y.block("moon wood x", "moon room lintels", T, 9.5, 9.66, -2.5, 2.5, 6.55, 6.68); Y.block("plaster", "moon room heads", T, 9.53, 9.63, -2.45, 2.45, 6.68, 7.3)
Y.put("boat ceiling", "boat-bottom ceiling", M3().sheet([[(x, 7.12 + .42 * (1 - min(1, abs(z) / 2.55) ** 2.2), z) for x in (2.55, 4.3, 6.1, 7.8, 9.6)] for z in (-2.5, -2.2, -1.7, -1.0, 0, 1.0, 1.7, 2.2, 2.5)], .05), [T.place()])
for x in (3.4, 5.2, 7.0, 8.8): Y.put("vermilion", "ceiling ribs", M3().rings([[(x + a, 7.05 + .42 * (1 - min(1, abs(z) / 2.55) ** 2.2) + b, z) for a, b in ((-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03))] for z in (-2.45, -2.0, -1.2, 0, 1.2, 2.0, 2.45)]), [T.place()])


def mairado(w=.82, h=1.8):
    """a thin sliding door of boards with close cross battens"""
    m = M3().block(-w / 2, w / 2, -.012, .012, 0, h)
    for x in (-w / 2 + .03, w / 2 - .03): m.block(x - .03, x + .03, -.025, .025, 0, h)
    for i in range(17): y = .02 + (h - .06) * i / 16; m.block(-w / 2, w / 2, -.028, .028, y, y + .03)
    return m


for z in (-2.48, 2.48):
    for a, b in ((2.75, 4.35), (4.35, 6.1), (6.1, 7.85), (7.85, 9.58)):
        for k, x in enumerate((a + .47,) if z > 0 or a > 4 else (a + .47, b - .47)): Y.share("mairado", "sliding doors", 1, mairado, T.place(x, A1 + .02, z + .035 * (1 - 2 * k)))
for a, b in ((-2.48, -.85), (.85, 2.48)): Y.share("mairado", "sliding doors", 1, mairado, T.place(9.58, A1 + .02, (a + b) / 2 + (.36 if a > 0 else -.36), PI / 2))


def koran(path, y, posts=.95):
    """the gallery's rail: three vermilion bars, the top one round and sprung up at the ends"""
    m = M3()
    for i, ((a, b), (c, d)) in enumerate(zip(path, path[1:])):
        L = math.hypot(c - a, d - b); ux, uz = (c - a) / L, (d - b) / L; n = max(1, round(L / posts)); e0, e1 = (0 if i == 0 else .3), (0 if i == len(path) - 2 else .3)
        for k in range(n + 1): m.box(a + (c - a) * k / n, b + (d - b) * k / n, .1, .1, y, y + (.66 if k in (0, n) else .58))
        for h, t, x in ((.06, .1, .12), (.36, .07, .2)): m.beam((a - ux * x * (e0 > 0), y + h, b - uz * x * (e0 > 0)), (c + ux * x * (e1 > 0), y + h, d + uz * x * (e1 > 0)), t, t)
        P = [(a - ux * e0, y + .7 + (.1 if e0 else 0), b - uz * e0), (a, y + .66, b)] + [(a + (c - a) * k / 4, y + .64, b + (d - b) * k / 4) for k in (1, 2, 3)] + [(c, y + .66, d), (c + ux * e1, y + .7 + (.1 if e1 else 0), d + uz * e1)]
        m.bar([p for k, p in enumerate(P) if k == 0 or p != P[k - 1]], [(.045 * math.cos(q * PI / 3), .045 * math.sin(q * PI / 3)) for q in range(6)])
    return m


Y.put("vermilion", "vermilion railing", koran([(2.62, -3.57), (10.67, -3.57), (10.67, 3.57), (2.62, 3.57)], VY), [T.place()], "the VERMILION RAILING round the moon-viewing room")
for x in [2.8 + .97 * i for i in range(9)]:
    for sg in (-1, 1): Y.block("vermilion", "gallery brackets", T, x - .05, x + .05, sg * 3.05 - .55, sg * 3.05 + .55, VY - .28, VY - .12)
for z in [-2.4 + .96 * i for i in range(6)]: Y.block("vermilion", "gallery brackets", T, 9.65, 10.7, z - .05, z + .05, VY - .28, VY - .12)
door(T, 7.7, -2.46, .3, "N", 2.2, 2.2, style="gate")
Y.put("steps", "garden door floor", (lambda S: (S.add(2.7, 9.4, -2.9, 2.35, -.3, .3), S)[1])(Solid()), [T.place()], walked=True); Y.block("steps", "garden door step", T, 6.4, 9.0, -3.5, -2.9, 0, .16, walked=True)
Y.block("timber b", "garden door jambs", T, 6.45, 6.62, -2.62, -2.3, .3, 2.55); Y.block("timber b", "garden door jambs", T, 8.78, 8.95, -2.62, -2.3, .3, 2.55); Y.block("timber b", "garden door lintel", T, 6.3, 9.1, -2.64, -2.28, 2.5, 2.78)

# ==== the stone bases ===============================================================================================
site.bases(Y, K, I, T, R1, RI, RT, RM)
# ==== the gun collection on the second floor, armour, chests ========================================================


def case(fr, x, z, yaw, y, n=5, L=2.6):
    """a lit glass case of matchlock guns standing on their butts against a pale board"""
    f = Frame(*fr.pt(x, z), fr.yaw + yaw); P = f.place(0, y, 0)
    Y.share("case wood", "gun cases", L, lambda: M3().block(-L / 2, L / 2, -.3, .3, 0, .62).block(-L / 2, L / 2, -.3, .3, 2.0, 2.12).block(-L / 2, L / 2, -.3, -.26, .62, 2.0).block(-L / 2, -L / 2 + .06, .24, .3, .62, 2.0).block(L / 2 - .06, L / 2, .24, .3, .62, 2.0), P)
    Y.share("paper", "case boards", L, lambda: M3().block(-L / 2 + .1, L / 2 - .1, -.26, -.24, .75, 1.95), P); Y.share("red felt", "case felt", L, lambda: M3().block(-L / 2 + .02, L / 2 - .02, -.24, .27, .62, .65), P)
    def guns():
        s, b = M3(), M3()
        for i in range(n):
            u = -L / 2 + L * (i + .5) / n; b.beam((u, .68, .1), (u + .03, 1.86 - .1 * (i % 3), -.18), .028, .028); s.beam((u, .66, .115), (u + .02, 1.5 - .1 * (i % 3), -.09), .035, .05); s.beam((u - .005, .65, .16), (u, .86, .08), .045, .1); b.block(u + .02, u + .045, .06, .12, .84, .95)
        return s, b
    for k, role in enumerate(("cypress", "iron")): Y.share(role, "matchlock stocks" if k == 0 else "matchlock barrels", (L, n), lambda: guns()[k], P)


for x in (-.0, 2.97): case(K, x, -4.95, 0, F2)
for x in (-5.94, 0, 2.97): case(K, x + (0 if x else .2), 1.0 if x else -.95, 0 if x else 0, F2) if x != -5.94 else case(K, -6.6, -.0, PI / 2, F2, L=2.6)
case(K, 0.2, 5.2, PI, F2)


def armour():
    """a suit of armour on its chest: helmet with horns, mask, laced body and skirts"""
    a, b, c = M3(), M3(), M3()
    a.box(0, 0, .46, .4, 0, .42); a.box(0, 0, .12, .1, .42, 1.3)
    b.lathe([(.22, .78), (.24, .95), (.2, 1.2), (.1, 1.28)], 10); b.lathe([(.05, 1.34), (.12, 1.4), (.15, 1.5), (.14, 1.6), (.06, 1.68), (.0, 1.69)], 10)
    for s in (-1, 1): b.box(s * .3, 0, .06, .24, .88, 1.2, .9); c.rings([[(s * (.05 + .16 * k) + d, 1.6 + .26 * k * k + e, .13) for d, e in ((-.02, 0), (.02, 0), (0, .05))] + [] for k in (0, .5, 1)])
    for i in range(6): t = i * PI / 3; b.box(.2 * math.sin(t), .2 * math.cos(t), .17, .1, .5, .8, .9)
    for i in range(4): c.lathe([(.245, .8 + .1 * i), (.25, .82 + .1 * i), (.245, .84 + .1 * i)], 10)
    return a, b, c


for k, (role, nm) in enumerate((("case wood", "armour chests"), ("iron", "suits of armour"), ("red felt", "armour lacing"))): Y.put(role, nm, armour()[k], [K.place(-5.94, F1, 5.0, 0), K.place(5.9, F1, -5.0, 0), I.place(3.0, G1, -2.4, -.5)])
for i, (x, z) in enumerate(((-.99, 5.35), (1.6, 5.35), (-7.0 + 1.1, -1.0), (5.9, -1.0))): Y.block("case wood", "store chests", K, x - .55, x + .55, z - .28, z + .28, F1, F1 + .55)
Y.block("roof wood", "old roof timbers on show", K, -.8, 2.8, .8, 1.2, F1, F1 + .3); Y.block("roof wood", "old roof timbers on show", K, -.4, 2.4, 1.3, 1.65, F1, F1 + .26)

for fr, (a, b, c, d), y0, y1 in ((K, R1, 4.4, 7.5), (K, R1, 7.6, 10.55), (K, R3, 10.7, 15.4), (K, R5, 16.9, 19.78), (K, (-4.2, 4.2, -4.1, 4.1), 19.7, 24.3), (K, (-3.3, 3.3, -2.8, 2.8), 24.3, 25.6), (K, (-2.4, 2.4, -5.55, 5.55), 17.0, 18.5), (K, (-7.35, 7.35, -1.15, 1.15), 17.0, 18.6),
                                (K, (-1.55, 1.55, 5.9, 8.1), 10.85, 13.9), (I, RI, 3.1, 5.8), (I, RI, 5.8, 8.5), (I, RJ, 8.5, 13.56), (I, (-4.65, XE, 4.0, 11.2), .95, 8.55), (T, RT, 4.4, 7.2), (T, RT, 7.3, 10.35), (T, (2.4, 9.65, -2.55, 2.55), .2, 7.6)):
    t = .1; Y.put("none", "interiors", {"type": "interior", "plan": {"rect": [r4(b - a - 2 * t), r4(d - c - 2 * t)]}, "height": r4(y1 - y0)}, [fr.place((a + b) / 2, y0, (c + d) / 2)])

site.build(Y, DOORS, flight)
Y.flush(); Y.write = None
site.write(Y, DOORS)
