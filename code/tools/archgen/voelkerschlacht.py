#!/usr/bin/env python3
"""THE VOELKERSCHLACHTDENKMAL, Leipzig (Bruno Schmitz, 1898-1913).   python3 code/tools/archgen/voelkerschlacht.py

THE FRAME: the dome's axis at x = z = 0, +z the front (north-west) toward the pool, y 0 the forecourt.
PUBLISHED: 91 m high, the foundation 70 by 80 m, the earth mound 30 m; 500 steps, 364 of them from the crypt up; twelve watchmen of freedom about 12 m high round the crown, St Michael as high on the front; eight pillars in the crypt with sixteen
watchmen of the dead; four seated figures of 9.6 m in the Hall of Fame; 324 horsemen in the dome. MEASURED ((c) OpenStreetMap contributors, ODbL 1.0): the body 62 by 60 m, the terrace's arms 114 m across, the pool 155 by 58 m.
ESTIMATED: every level between, the windows, the room inside (its dome smaller here than the real one, whose height is given as 68 m), the stairs' way. The reliefs are of their kind, not copies."""
import math, random
from aachen_kit import PI, SITE, M3, r4, slab
from eastern_domes import climb as turret
from kit import ROUND, op
from lettering import raised
from monument import heightfield, lines
from relief import oval, rect, relief, scaled
from stage import Bars, Stage, climb
from statuary import FACE_PZ, statue

S = Stage("voelkerschlachtdenkmal", "Völkerschlachtdenkmal, Leipzig")
YT, YC, YG, YS, YA, YP = 6, 24, 32.6, 58, 76.4, 88.4       # the terrace, the crypt (and the upper terrace), the Hall of Fame, the shoulder, the room between the domes, the platform
HW, HI, RH, RW = 20, 16, 14.35, 6.5                          # the tower's half width, inside; the hall, the well in its floor
SX, SZ, RC = 13.4, 13.4, 1.95                                # the stair in the corner; its core
circle = lambda r, n=64, x=0, z=0: [(x + r * math.cos(2 * PI * i / n), z + r * math.sin(2 * PI * i / n)) for i in range(n)]
OCT = lambda x, z, yaw, r=RC * .97: [(x + r * math.sin(yaw + PI / 4 * (i + .5)), z + r * math.cos(yaw + PI / 4 * (i + .5))) for i in range(8)]
quarter = lambda P, k: [(x, z) for x, z in P] if k == 0 else quarter([(z, -x) for x, z in P], k - 1)
T4 = [SITE.place(0, 0, 0, PI / 2 * k) for k in range(4)]


def grounds():
    U = [(-57, 80), (-57, 20), (57, 20), (57, 80), (49, 80), (49, 45), (20, 45), (20, 35.2), (-20, 35.2), (-20, 45), (-49, 45), (-49, 80)]
    S.put("granite", "terrace", slab(U, -.5, YT), walked=True, about="the terrace, its two arms round the forecourt")
    edge = M3(); W = [(-20, 45.25), (-49.25, 45.25), (-49.25, 80.25), (-57, 80.25)]
    for s in (1, -1):
        for p, q in zip(W, W[1:]):
            x0, x1 = sorted((p[0] * s, q[0] * s)); z0, z1 = sorted((p[1], q[1])); edge.block(x0 - .25, x1 + .25, z0 - .5, z1 - .01 if z0 != z1 else z1 + .0, YT - .3, YT + .9)
        edge.block(*sorted((s * 57.3, s * 56.6)), 36, 80, YT - .3, YT + .9); edge.block(*sorted((s * 20.2, s * 19.6)), 35.4, 44.7, YT - .3, YT + .9)
    S.put("granite", "terrace's parapets", edge)
    climb(S, "steps", "front steps", (0, 35.2 + 33 * .36), (0, -1), 39.2, 0, YT, 33, .36, soffit=0, railing=False, about="the steps from the pool")
    S.put("paving", "forecourt", slab([(-49, 45), (49, 45), (49, 80), (57, 80), (57, 84), (-57, 84), (-57, 80), (-49, 80)], -.3, .02), walked=True)
    P = [(-29, 86), (29, 86), (29, 241), (-29, 241)]; rim = [(x * 1.03, 163.5 + (z - 163.5) * 1.011) for x, z in P]
    S.put("granite", "pool's rim", slab(rim, -.4, .4, [P[::-1]]), walked=True); S.put("water", "pool", slab(P, -.35, .12), about="THE LAKE OF TEARS for the fallen, 155 m long")
    S.put("paving", "pool's walks", slab([(-57, 84), (57, 84), (57, 246), (-57, 246)], -.3, .02, [[(x * 1.002, 163.5 + (z - 163.5) * 1.002) for x, z in rim][::-1]]), walked=True)
    top = lambda z: max(0, min(22.8, 5.2 + (34 - z) * .53))
    def mound(x, z):
        if z > 46: return 0
        return max(0, top(z) - .52 * math.hypot(max(0, abs(x) - 44), max(0, -28 - z)))
    X, Z = lines(-96, 96, 4, -57, 57, -44, 44, -42, 42), lines(-80, 48, 4, -28, -26, 20, 24)
    S.add("grass", "mound", heightfield(X, Z, lambda x, z: mound(x, z) - .04, holes=lambda x, z: abs(x) < 42 and z > -26 or abs(x) < 57 and z > 24), "THE MOUND, earth heaped against the masonry")


def body():
    """the mass the tower stands on, its front the great relief; a flight of steps climbs each flank"""
    S.put("porphyry", "body", slab([(-31, 32), (-31, 0), (-44, 0), (-44, -28), (44, -28), (44, 0), (31, 0), (31, 32)], -.5, YC), walked=True, about="THE SUBSTRUCTURE: concrete faced with granite porphyry")
    n = 52; run = .33; h = (YC - YT) / 2 / n
    for s in (1, -1):
        z = 2 * n * run + 1.6
        climb(S, "steps", "flank steps", (s * 36.5, z), (0, -1), 10.6, YT, YT + n * h, n, run, soffit=0, railing=False, about="the steps up the flank" if s > 0 else None); S.put("steps", "flank landings", M3().block(*sorted((s * 31.0, s * 41.8)), n * run, n * run + 1.6, YT - .2, YT + n * h), walked=True)
        climb(S, "steps", "flank steps", (s * 36.5, n * run), (0, -1), 10.6, YT + n * h, YC, n, run, soffit=0, railing=False)
        c = M3(); a, b = sorted((s * 41.8, s * 44)); c.rings([[(x, y, q) for y, q in ((YT - .3, z + .6), (YT + 1.3, z + .6), (YC + 1.1, .0), (YT - .3, .0))] for x in (a, b)]); S.put("porphyry", "flanks' cheeks", c)
    m = M3(); W = [(-31, .4), (-31, 32), (31, 32), (31, .4)]
    for s in (1, -1): m.block(*sorted((s * 31.2, s * 30.3)), .3, 31.3, YC - .4, YC + 1.1); m.block(*sorted((s * 44.2, s * 43.3)), -27.3, .0, YC - .4, YC + 1.1)
    m.block(-31.2, 31.2, 31.3, 32.2, YC - .4, YC + 1.1); m.block(-44.2, 44.2, -28.2, -27.3, YC - .4, YC + 1.1); S.put("porphyry", "upper terrace's parapets", m)
    b = M3()
    for y, d in ((YT, .9), (YT + 1.4, .55), (YC - 2.2, .35)): b.block(-30.4, 30.4, 31.9, 32 + d, y - .02, y + (1.4 if y < 10 else .9))
    for s in (1, -1): b.block(*sorted((s * 30.6, s * 26.4)), 31.9, 33.1, YT - .02, YC - .6)
    b.block(-8.6, 8.6, 31.9, 32.7, YC - 2.25, YC - .5); b.block(-5, 5, 31.9, 32.7, YT, YC - 2.2); S.put("porphyry", "relief's frame", b)


def sword(h):
    """a sword set on its point, h up to its guard"""
    m = M3().rings([[(x * w, y, z * w * .3) for x, z in ((-1, 0), (0, -1), (1, 0), (0, 1))] for y, w in ((0, .12), (.5, .42), (h, .5))]); return m.box(0, 0, 2.6, .34, h - .02, h + .36).box(0, 0, .34, .34, h + .35, h + 1.7).box(0, 0, .7, .5, h + 1.69, h + 2.2)


def front():
    """the relief of the battle with the archangel before it"""
    p = M3().block(-3.4, 3.4, 32, 35.5, YT - .01, YT + 1.7); S.put("porphyry", "archangel's plinth", p)
    S.part("archangel", statue((0, YT + 1.7, 33.5), kind="man", style="roman", wear=["clothes/cuirass", "clothes/conical-helmet"], pose="mourning", stone="porphyry", scale=6.5, seed=13, face=FACE_PZ), "THE ARCHANGEL MICHAEL, patron of soldiers, 12 m high (Christian Behrens)")
    w = M3()                  # (his wings in relief on the wall behind him: three rows of feathers fanned out from the shoulder)
    for s in (1, -1):
        for row, (L, n, d) in enumerate(((6.6, 10, .1), (4.6, 8, .65), (2.7, 6, 1.1))):
            for i in range(n):
                a = math.radians(36 - 92 * i / (n - 1)); c, v = s * math.cos(a), math.sin(a); l = L * (1 - .25 * i / (n - 1)); h = .42; x0, y0 = s * .5, YT + 10.6
                w.rings([[(x0 + c * u - v * q * s, y0 + v * u + c * q * s, z) for u, q in ((.2, -.2), (l * .75, -h), (l * .95, -h * .55), (l, 0), (l * .95, h * .55), (l * .75, h), (.2, .2))] for z in (31.9, 32.8 + d + .05 * i)])
    S.put("figure", "archangel's wings", w, cantilever=True)
    S.put("porphyry", "archangel's sword", sword(5.6), [SITE.place(0, YT + 1.69, 35.0)])
    S.part("inscription", raised("GOTT MIT UNS", 1.25, YC - 2.0, 32.72, width=15, depth=.12)); S.role["dark"] += ["inscription"]
    fury = relief((rect(-.2, .0, .0, .5, .12), .1), (rect(.05, 0, .25, .45, -.1), .14), (rect(-.2, .42, .22, .95, .05), .2), (oval(.08, 1.08, .11, .13, 8), .22), (rect(.1, .7, .6, .84, .1), .18), (rect(-.55, .72, -.05, .86), .14), (rect(.52, .55, .6, 1.5, .1), .2))
    horse = relief((oval(0, .62, .55, .24, 10), .24), (rect(-.5, 0, -.38, .55, .06), .14), (rect(-.3, 0, -.18, .5, -.1), .2), (rect(.28, .1, .4, .55, .16), .14), (rect(.4, .0, .52, .5, .2), .2), (rect(.34, .6, .62, 1.15, .2), .22), (oval(.86, 1.14, .22, .11, 8), .2), (rect(-.12, .7, .2, 1.3), .28), (oval(.06, 1.42, .1, .12, 8), .28))
    fallen = relief((rect(-.7, .05, .2, .3, .05), .2), (oval(.38, .2, .13, .12, 8), .24), (rect(-.95, .02, -.6, .16), .16), (rect(.0, .2, .12, .6, .25), .16), (oval(-.4, .4, .3, .14, 8), .14))
    F, H, D = [], [], []; R = random.Random(1813)
    for s in (1, -1):
        for j, y in enumerate((YT + 1.45, YT + 6.1, YT + 10.5)):
            x = 6.6 if j % 2 else 7.2
            while x < 25: (H if R.random() < .5 and x < 24 else F).append(SITE.place(s * x, y + R.uniform(0, .4), 32, 0)); x += R.uniform(2.9, 3.6)
        D += [SITE.place(s * x, YT + 1.42, 32.05, 0) for x in (8.5, 13, 17.5, 22)]
    S.put("porphyry", "relief, furies", scaled(fury, 2.9), F, cantilever=True, about="the battle in relief on either side: horsemen, torchbearers, the fallen"); S.put("porphyry", "relief, horsemen", scaled(horse, 2.7), H, cantilever=True); S.put("porphyry", "relief, fallen", scaled(fallen, 2.6), D)


def tower():
    lo = {str(k): [op(0, 2.6, 0, 3.2, ROUND, glass=False)] if k == 0 else [] for k in range(4)}
    S.add("porphyry", "tower's foot", {"type": "enclosure", "plan": {"rect": [2 * HW, 2 * HW]}, "thickness": HW - HI, "height": r4(YG - .6 - YC), "openings": [], "interior": True, "faces": lo}, "THE TOWER", [[0, YC, 0, 0]])
    S.add("porphyry", "tower", {"type": "enclosure", "plan": {"rect": [2 * HW, 2 * HW]}, "thickness": HW - HI, "height": r4(54.5 - YG + .6), "openings": [op(0, 9.6, 3.2, 13.0, ROUND, glass=True, tracery={"style": "bars", "cols": 5, "rows": 6})], "interior": True}, "its four great arched windows", [[0, YG - .6, 0, 0]])
    S.door(0, YC, HW - 1, 0, 2.6, 4.5)
    m = M3(); sq = lambda a, y, c: [(c[0] * 1. + x * a, y, c[1] + z * a) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):      # the corner pylons: an L of masonry outside the walls, leaning in
        P = lambda o, y, e=9.2: [(sx * x, y, sz * z) for x, z in ((e, HW - .1), (HW - .1, HW - .1), (HW - .1, e), (HW + o, e), (HW + o, HW + o), (e, HW + o))]
        R = [P(3.4, YC - .1), P(3.4, YC + 2.2), P(2.9, YC + 2.8), P(1.7, 47), P(2.2, 47.4), P(2.2, 49), P(1.5, 49.6), P(1.3, 54.4)]
        n = len(m.V); m.V += [p for r in R for p in r]; w = sx * sz
        for i in range(len(R) - 1):
            for j in range(6): a, b, c, d = n + 6 * i + j, n + 6 * i + (j + 1) % 6, n + 6 * i + 6 + (j + 1) % 6, n + 6 * i + 6 + j; m.F += [(a, b, c), (a, c, d)] if w > 0 else [(a, c, b), (a, d, c)]
        for i, q in ((0, 1), (len(R) - 1, -1)):
            for t in ((0, 1, 5), (1, 4, 5), (1, 2, 4), (2, 3, 4)): f = tuple(n + 6 * i + k for k in t); m.F.append(f if (q * w > 0) else f[::-1])
    S.put("porphyry", "pylons", m, about="the corner pylons")
    arch = M3(); N = 18; prof = [(4.8, 0), (6.1, 0), (6.1, 1.1), (4.8, .7)]; yc = YG - .6 + 13.0
    arch.rings([[(r * math.cos(t), yc + r * math.sin(t), HW - .05 + d) for r, d in prof] for t in (PI * i / N for i in range(N + 1))]); [arch.block(*sorted((s * 4.8, s * 6.1)), HW - .05, HW + .9, YG + 2.6, yc + .01) for s in (1, -1)]; arch.block(-6.6, 6.6, HW - .05, HW + 1.2, YG + 1.7, YG + 2.62)
    for s in (1, -1): arch.block(*sorted((s * 9.2, s * 7.3)), HW - .05, HW + .5, YC, 52)
    S.put("porphyry", "windows' frames", arch, T4)
    d = M3().box(0, 0, 4.4, .9, YC + 4.7, YC + 5.4); [d.box(s * 1.75, 0, .7, .7, YC, YC + 4.72) for s in (1, -1)]; S.put("porphyry", "door's frame", d, [SITE.place(0, 0, HW + .3)])
    sh = lambda a, y0, y1, h: slab([(-a, -a), (a, -a), (a, a), (-a, a)], y0, y1, h)
    hole = lambda: [circle(10.1)[::-1], OCT(SX, SZ, -PI / 2)[::-1]]
    for a, y0, y1 in ((HW + 1.9, 54.4, 55.3), (HW + 1.4, 55.25, 56.4), (HW + .9, 56.35, YS)): S.put("porphyry", "shoulder", sh(a, y0, y1, hole()), walked=True, about="the shoulder the watchmen stand on" if y0 < 55 else None)
    w = M3(); a = HW + .8; [w.block(*b, YS - .05, YS + 1.1) for b in ((-a, a, a - .6, a), (-a, a, -a, .6 - a), (-a, .6 - a, .59 - a, a - .59), (a - .6, a, .59 - a, a - .59))]; S.put("porphyry", "shoulder's parapet", w)


def inside():
    arc = lambda r, a, b, n=10: [(r * math.sin(a + (b - a) * i / n), r * math.cos(a + (b - a) * i / n)) for i in range(n + 1)]
    u = math.asin(6.5 / RH); C = [(HI + .05, HI + .05), (HI + .05, 6.5), *arc(RH, PI / 2 - u, u), (6.5, HI + .05)]; stair = OCT(SX, SZ, -PI / 2)
    o = lambda x, z: (SX - z, SZ + x)        # (the stair's own frame, its door to -x)
    e = RC * .97 * math.cos(PI / 8); s2 = .62
    notch = [(HI + .05, HI + .05), (HI + .05, 6.5), *arc(RH, PI / 2 - u, u), (6.5, SZ - s2), (SX - e + .02, SZ - s2), *[p for p in sorted(stair, key=lambda p: (math.atan2(p[1] - SZ, p[0] - SX) + PI) % (2 * PI))], (SX - e + .02, SZ + s2), (6.5, SZ + s2), (6.5, HI + .05)]
    for y0, y1, P, H in ((YC, YC + 2.7, notch, []), (YC + 2.65, YG - .5, C, [stair[::-1]]), (YG - .55, YG + 2.7, notch, []), (YG + 2.65, 54.45, C, [stair[::-1]])): S.put("granite", "hall's corner with the stair", slab(P, y0, y1, H))
    S.put("granite", "hall's corners", slab(C, YC, 54.45), T4[1:], about="the four corner masses that carry the dome")
    S.put("floor", "hall's floor", slab([(-HI - .02, -HI - .02), (HI + .02, -HI - .02), (HI + .02, HI + .02), (-HI - .02, HI + .02)], YG - .6, YG, [circle(RW)[::-1], stair[::-1]]), walked=True, about="THE HALL OF FAME, open in the middle to the crypt")
    b = M3(); b.rings([[(x, y, z) for x, z in circle(r)] for r, y in ((RW + .05, YG - .1), (RW + .75, YG - .1), (RW + .75, YG + 1.05), (RW + .05, YG + 1.05))], loop=True); S.put("granite", "well's parapet", b)
    p = M3().rings([[(x * k, y, z * k) for x, z in ((-1.5, -1.1), (1.5, -1.1), (1.5, 1.1), (-1.5, 1.1))] for k, y in ((1.15, YC), (1.15, YC + .7), (1, YC + .9), (.94, YG - 1.5), (1.1, YG - 1.1), (1.1, YG - .55))]); A = [PI / 4 * (k + .5) for k in range(8)]
    S.put("granite", "crypt's pillars", p, [SITE.place(8.0 * math.sin(a), 0, 8.0 * math.cos(a), a) for a in A], about="THE CRYPT: eight pillars, each with the mask of a dying warrior and two watchmen of the dead (Franz Metzner)")
    k = M3()      # a mask: brow, nose, closed eyes, mouth
    k.rings([[(x * w, y, -z) for x, z in ((-1, .0), (1, .0), (.7, d), (-.7, d))] for y, w, d in ((0, .35, .35), (.5, .75, .6), (1.3, 1.1, .7), (2.1, 1.15, .62), (2.9, .9, .5), (3.2, .4, .2))]); k.rings([[(x * .2, y, -z) for x, z in ((-1, .5), (1, .5), (.5, d), (-.5, d))] for y, d in ((1.15, .7), (1.25, 1.0), (2.0, .8), (2.15, .66))])
    k.block(-.85, .85, -.84, -.5, 2.0, 2.25); k.block(-.38, .38, -.76, -.5, .74, .84); [k.block(*sorted((s * .28, s * .74)), -.76, -.5, 1.62, 1.78) for s in (1, -1)]
    S.put("granite", "pillars' masks", k, [SITE.place((8.0 - 1.04) * math.sin(a), YC + 3.6, (8.0 - 1.04) * math.cos(a), a) for a in A], cantilever=True)
    for i, a in enumerate(A):
        for s in (1, -1): r, t = 6.1, a + s * .17; S.part(f"watchman of the dead {2 * i + (s > 0) + 1}", statue((r * math.sin(t), YC, r * math.cos(t)), kind="man", style="gothic", outfit="saint", pose="mourning", stone="porphyry", scale=1.85, seed=100 + 2 * i, face=FACE_PZ + a + PI))
    for i, nm in enumerate(("bravery", "strength of faith", "the people's strength", "willingness to sacrifice")):
        a = PI / 4 + PI / 2 * i; r = 11.4; x, z = r * math.sin(a), r * math.cos(a)
        S.put("granite", "giants' seats", M3().block(-2.4, 2.4, -3.1, .9, YG - .01, YG + 1.1).block(-2.0, 2.0, -3.1, .1, YG + 1.05, YG + 3.3), [SITE.place(x, 0, z, a + PI)])
        S.part(f"giant {i + 1}", statue((x, YG + 3.3, z), kind="woman" if i == 2 else "man", style="roman", pose=("enthroned", "pensive", "seated", "pensive")[i], stone="porphyry", scale=5.0, seed=40 + i, face=FACE_PZ + a + PI), f"the seated giants of the hall, 9.6 m high: {nm}")
    d = M3(); pr = [(10.1, 54.3), (10.1, 64)] + [(10.1 * math.cos(t), 64 + 11.6 * math.sin(t)) for t in (PI / 2 * i / 12 for i in range(1, 12))] + [(.2, 75.6), (.2, 76.2)] + [(10.7 * math.cos(t), 64 + 12.2 * math.sin(t)) for t in (PI / 2 * i / 12 for i in range(11, 0, -1))] + [(10.7, 64), (10.7, 54.3)]
    d.rings([[(r * math.cos(2 * PI * i / 48), y, r * math.sin(2 * PI * i / 48)) for i in range(48)] for r, y in pr], loop=True); S.put("granite", "inner dome", d, about="THE DOME, in it 324 horsemen riding in rings (eleven in the real one, six here)", cantilever=True)
    ride = scaled(relief((oval(0, .62, .5, .2, 8), .14), (rect(-.45, 0, -.34, .55), .08), (rect(.25, 0, .36, .55, .05), .08), (rect(.32, .6, .55, 1.05, .15), .12), (rect(-.1, .68, .16, 1.2), .17), (oval(.03, 1.32, .09, .11), .17), sink=.12), .92)
    S.put("granite", "dome's horsemen", ride, [SITE.place(10.1 * math.sin(a), 55.4 + 1.55 * j, 10.1 * math.cos(a), a + PI) for j in range(6) for a in (2 * PI * (i + j / 2) / 54 for i in range(54))])


def crown():
    AX = math.radians(9.0); RA = 12.0; x, z = RA * math.sin(AX), RA * math.cos(AX); yaw = AX + PI / 2; A = OCT(x, z, yaw)
    ring = lambda r: circle(r, 72); e = RC * .97 * math.cos(PI / 8); t = (math.sin(yaw), math.cos(yaw)); n = (math.cos(yaw), -math.sin(yaw)); far = lambda s: math.sqrt(14.9 ** 2 - (RA + s) ** 2)
    def slot(s, l): return (x + t[0] * l + n[0] * s, z + t[1] * l + n[1] * s)
    out = lambda r, s: next(slot(s, l / 50) for l in range(80, 800) if math.hypot(*slot(s, l / 50)) >= r)
    p, q = out(14.9, .62), out(14.9, -.62); a0, a1 = (math.atan2(v[0], v[1]) for v in (p, q)); a0, a1 = (a0, a1) if a1 > a0 else (a1, a0); first, last = (p, q) if math.atan2(p[0], p[1]) > math.atan2(q[0], q[1]) else (q, p)
    sd = .62 if first == p else -.62; N = 70; big = [(14.9 * math.sin(b), 14.9 * math.cos(b)) for b in (math.atan2(*first) + (2 * PI - (a1 - a0)) * i / N for i in range(N + 1))]
    core = sorted(OCT(x, z, yaw), key=lambda v: (math.atan2((v[0] - x) * n[0] + (v[1] - z) * n[1], (v[0] - x) * t[0] + (v[1] - z) * t[1])) % (2 * PI))
    way = [slot(-sd, e - .02), *(core if sd < 0 else core[::-1]), slot(sd, e - .02)]
    notch = [*big, *way]; inner = circle(10.68, 72)[::-1]
    S.put("porphyry", "crown", slab(notch, YS - .02, YS + 2.6, [inner]), about="THE CROWN, in it the stair on to the platform"); S.put("porphyry", "crown", slab(ring(14.9), YS + 2.55, 73.4, [inner, A[::-1]]))
    S.put("porphyry", "crown's cornice", slab(ring(16.1), 72.6, 73.9, [circle(14.6, 72)[::-1]]))
    o = [(15.0, 73.3), (15.0, 75.4), (14.4, 75.6), (14.4, 78.6), (13.8, 78.8), (13.3, 80.6), (12.6, 80.8), (11.9, 82.6), (11.0, 82.8), (10.1, 84.5), (9.2, 84.7), (8.4, 86.2), (7.5, 86.4), (7.3, YP - .5), (7.3, YP)]; i_ = [(RC * .97, YP), (RC * .97, YP - .6), (6.4, YP - .6), (6.6, 86), (9.2, 83.9), (11.9, 80.5), (13.2, 78), (13.7, 76.4), (13.7, 73.3)]
    d = M3(); d.rings([[(r * math.cos(2 * PI * k / 72), y, r * math.sin(2 * PI * k / 72)) for k in range(72)] for r, y in o + i_], loop=True); S.put("porphyry", "outer dome", d, walked=True, about="the stepped dome with the platform on its head, 91 m over the street")
    S.put("floor", "upper room's floor", slab(circle(13.75, 72), YA - .35, YA, [OCT(x, z, yaw)[::-1]]), walked=True, about="the room between the two domes")
    w = M3(); w.rings([[(r * math.cos(2 * PI * k / 64), y, r * math.sin(2 * PI * k / 64)) for k in range(64)] for r, y in ((6.9, YP - .05), (7.35, YP - .05), (7.35, YP + 1.15), (6.9, YP + 1.15))], loop=True); S.put("porphyry", "platform's parapet", w)
    add = lambda n, d, about=None: S.add("steps" if "stair" in n else "granite", n, d, "a winding stair in its own shaft" if about else None)
    turret(add, [YC, YG, YS], [RC] * 3, places=((SX, SZ, -PI / 2),), name="corner "); turret(add, [YS, YA], [RC] * 2, places=((x, z, yaw),), name="crown "); turret(add, [YA, YP], [RC] * 2, places=((0, 0, 0),), name="head ")
    for k in range(12):
        a = PI / 6 * k; r = 16.9; X, Z = r * math.sin(a), r * math.cos(a); S.put("porphyry", "watchmen's piers", M3().box(0, .3, 4.2, 4.0, YS - .01, YS + 1.5).box(0, -1.9, 4.6, 1.6, YS + 1.45, 72.7), [SITE.place(X, 0, Z, a)])
        S.put("porphyry", "watchmen's swords", sword(5.6), [SITE.place(X + 1.75 * math.sin(a), YS + 1.49, Z + 1.75 * math.cos(a), a)])
        S.part(f"watchman {k + 1}", statue((X, YS + 1.5, Z), kind="man", style="roman", outfit="citizen", pose="mourning", stone="porphyry", scale=6.6, seed=700 + k % 3, face=FACE_PZ + a), "THE TWELVE WATCHMEN OF FREEDOM round the crown, 12 m high, each of 47 blocks, leaning on their swords (Franz Metzner)" if k == 0 else None)


if __name__ == "__main__":
    grounds(); body(); front(); tower(); inside(); crown()
    S.air("crypt and hall", [(-HI, -HI), (HI, -HI), (HI, HI), (-HI, HI)], YC, 54.4); S.air("upper room", circle(11.5, 24), YA, 84)
    S.write("THE VÖLKERSCHLACHTDENKMAL, the MONUMENT TO THE BATTLE OF THE NATIONS at Leipzig (Bruno Schmitz, 1898-1913), where Napoleon was beaten in October 1813: a mountain of granite porphyry and concrete, 91 m high, on an earth mound behind a long pool. On its front the archangel Michael before a relief of the battle; round the crown twelve giant watchmen leaning on their swords; inside the crypt with its masks and watchmen of the dead, over it the Hall of Fame with four seated giants under a dome full of horsemen. "
            "One climbs the steps to the terrace, goes in, and up three winding stairs to the platform. Measures as published, the plan (c) OpenStreetMap contributors, ODbL 1.0; estimated: the levels between, the windows, the rooms and the stairs' way; the dome inside is smaller than the real one. The reliefs and statues are of their kind, not copies.",
            {"porphyry": {"pattern": "stone/ashlar fine", "palette": "trachyte"}, "granite": {"pattern": "stone/granite", "palette": "trachyte"}, "steps": ("#8b857b", "#79736a"), "floor": {"pattern": "floors/flagstones", "palette": "granite"}, "paving": {"pattern": "floors/flagstones", "palette": "granite"},
             "grass": {"pattern": "materials/grass", "palette": "lawn"}, "water": {"pattern": "materials/harbour water"}, "figure": ("#77736d", "#65625d"), "dark": ("#3c3a36", "#2f2d2a")},
            look={"style": "bronze"}, era="1913", region="Leipzig, Germany", railing={"type": "iron"}, signature=["watchman 1", "archangel", "pylons", "outer dome"])
