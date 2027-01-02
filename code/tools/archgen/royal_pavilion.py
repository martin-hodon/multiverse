#!/usr/bin/env python3
"""THE ROYAL PAVILION, Brighton (John Nash for the Prince Regent, 1815-22, round Henry Holland's house of 1787).   python3 code/tools/archgen/royal_pavilion.py

THE FRAME: the saloon's axis on x = 0, +z the long east front to the lawn (x + is north), y 0 the ground. MEASURED ((c) OpenStreetMap contributors, ODbL 1.0): the outline -- 108 m long, the bow, the two great rooms at the ends, the entrance hall with the octagon and the porch --
made straight and even on both sides of the saloon. KNOWN from the listing: the Banqueting Room and the Music Room square with recesses to north and south under saucer domes, the saloon a circle under the great dome, the long gallery between.
ESTIMATED: every height, the domes' and minarets' sizes, the small rooms, the stairs' places, all the decoration. NOT BUILT: the kitchen wing's further buildings to the south, the tunnel to the stables, the gates and the gardens; the rooms' Chinese paintings are only hinted at."""
import math
import blocks
from aachen_kit import PI, SITE, M3, r4, slab
from blocks import BLOCKS, FLAT, block, doorway, rect_pts, win
from kit import index_add, write_json
from mansion import decks, meet, take
from stage import Bars, Sheet, Stage
from stairs import dogleg

blocks.T = .7
S = Stage("royal-pavilion", "Royal Pavilion, Brighton")
FG, UP, LOW, TALL = .3, 6.3, 11.5, 13.0                         # the ground floor, the upper, the low blocks' head, the two great rooms'
POINT = {"profile": "pointed", "spread": .5}
circle = lambda r, n=48, x=0, z=0, a0=0.0: [(x + r * math.cos(2 * PI * i / n + a0), z + r * math.sin(2 * PI * i / n + a0)) for i in range(n)]
BZ, BR = 16.4, 8.6                                        # the saloon's circle
bow = [(BR * math.sin(t), BZ + BR * math.cos(t)) for t in (math.radians(a) for a in range(-60, 61, 24))]
FRENCH, TALLWIN, UPPER, SMALL = win(.05, 1.5, 4.3, POINT), win(.05, 1.7, 6.6, POINT), win(1.0, 1.35, 2.9, POINT), win(1.1, 1.3, 2.6, POINT)
HX = (17.0, 35.2)                                                 # the middle of each wing's dome, of each great room


def tube(prof, n, x=0, z=0):
    """a turned wall, open in the middle: `prof` (radius, y) goes round its section"""
    return M3().rings([[(x + r * math.cos(t), y, z + r * math.sin(t)) for r, y in prof] for t in (2 * PI * i / n for i in range(n))], loop=True)


def house():
    two = [UP - FG, LOW - UP]; w2 = lambda n, k: (FRENCH if n[1] > .3 else SMALL, UPPER)[k]; w3 = lambda n, k: (SMALL, UPPER)[k]
    B = lambda nm, p, st=two, w=w2, about=None: block(nm, p, st, w, y=FG, floor=0, about=about, bay=3.5)
    B("saloon", [(-7.6, 20.7), *bow[1:-1], (7.6, 20.7), (7.6, 5.6), (-7.6, 5.6)], [LOW - FG], lambda n, k: TALLWIN if n[1] > .3 else None, "THE SALOON, round under the great dome, its bow to the lawn")
    for s, nm, a, b in ((-1, "banqueting room", -43.0, -25.5), (1, "music room", 27.5, 45.0)): B(nm, rect_pts(a, b, -1, 20.7), [TALL - FG], lambda n, k: TALLWIN if n[1] > .5 else None, "THE BANQUETING ROOM" if s < 0 else "THE MUSIC ROOM")
    B("south drawing room", rect_pts(-25.5, -7.6, 5.6, 20.7), about="the Banqueting Room Gallery, the drawing room between saloon and banquet"); B("north drawing room", rect_pts(7.6, 27.5, 5.6, 20.7), about="the Music Room Gallery")
    B("long gallery", rect_pts(-25.5, 27.5, -1, 5.6), about="THE LONG GALLERY, 50 m from one great room to the other, a stair at either end")
    B("entrance hall", rect_pts(-6, 6, -8, -1), w=w3); B("south-west rooms", rect_pts(-17.4, -6, -7, -1), w=w3); B("north-west rooms", rect_pts(6, 15.6, -7, -1), w=w3)
    B("great kitchen", rect_pts(-29.5, -17.4, -15.6, -1), w=lambda n, k: SMALL if k else win(1.3, 1.6, 3.2, POINT), about="THE GREAT KITCHEN, its roof on four iron palm trees"); B("king's apartments", rect_pts(15.6, 45, -14, -1), w=w3, about="the king's rooms on the ground floor")
    B("service rooms", rect_pts(-46, -29.5, -3.6, -1), w=w3); B("south end", rect_pts(-48.5, -43, -1, 18.7), w=w3); B("north end", rect_pts(45, 55, -14, 20.7), w=w3)
    B("octagon hall", [(-1.9, -7.99), (1.9, -7.99), (3.6, -9.7), (3.6, -13.6), (1.9, -15.3), (-1.9, -15.3), (-3.6, -13.6), (-3.6, -9.7)], [UP - FG], lambda n, k: win(1.2, .9, 2.6, POINT) if abs(n[0]) > .2 else None, "the octagon hall")
    u = (0, 1)
    meet([(0, 5.6, (0,), 3.2, 4.2), (-7.6, 13.5, (0,), 2.2, 4.0), (7.6, 13.5, (0,), 2.2, 4.0), (-25.5, 13.0, (0,), 2.2, 4.0), (27.5, 13.0, (0,), 2.2, 4.0), (-25.5, 2.3, (0,), 1.8, 3.2), (27.5, 2.3, (0,), 1.8, 3.2), (-16.5, 5.6, u), (17.5, 5.6, u),
          (0, -1, u, 2.4, 3.4), (-9, -1, u), (9, -1, u), (-6, -4.5), (6, -4.5), (-17.4, -4.5, u), (15.6, -4.5, u), (-22, -1, (1,)), (21, -1, u), (-29.5, -2.3, u, 1.1, 2.4), (-43, 9), (45, 8.5), (45, -7, u), (0, -8, (0,), 2.2, 3.4), (-45, -1, u, 1.1, 2.4), (-36, -1)])
    doorway("octagon hall", 0, -15.3, w=2.2, h=3.6, head=POINT, sill=0); doorway("great kitchen", -23.5, -15.6, w=1.5, h=2.8, head=FLAT, sill=0); doorway("north end", 50, -14, w=1.5, h=2.8, head=FLAT, sill=0); doorway("south end", -48.5, 9, w=1.4, h=2.8, head=FLAT, sill=0)
    blocks.write_blocks()
    S.put("paving", "platform", slab([(-48.5, 18.7), (-43, 18.7), (-43, 20.7), (-7.6, 20.7), *bow[1:-1], (7.6, 20.7), (55, 20.7), (55, -14), (15.6, -14), (15.6, -7), (6, -7), (6, -8), (1.9, -8), (3.6, -9.7), (3.6, -13.6), (1.9, -15.3), (-1.9, -15.3), (-3.6, -13.6), (-3.6, -9.7), (-1.9, -8), (-6, -8), (-6, -7), (-17.4, -7), (-17.4, -15.6), (-29.5, -15.6), (-29.5, -3.6), (-46, -3.6), (-46, -1), (-48.5, -1)], -.3, FG), walked=True)
    W, G = 1.5, .3
    for x, a, z in ((-12.5, PI, 2.3 - (W + G) / 2), (14.5, 0, 2.3 + (W + G) / 2)):
        blocks.add(f"{'south' if x < 0 else 'north'} stair", dogleg(r4((UP - FG) / 36), .3, 18, W, G, 1.5, -(W + G) / 2, [x, FG, z, a], .15), last=True)
    wells = {"long gallery": [(0, (18 * .3 + 1.7, 2 * W + G + .1, s * x, 2.3)) for s, x in ((-1, 16.05), (1, 18.05))]}
    decks(wells, skip=[("saloon", 0), ("banqueting room", 0), ("music room", 0)])
    for nm, x, z, R, y, w, l in (("saloon", 0, BZ - 2.3, 5.25, LOW, 0, 0), ("banqueting room", -34.25, 9.85, 6.9, 10.6, 16.1, 20.3), ("music room", 36.25, 9.85, 6.9, 10.6, 16.1, 20.3)):
        P = blocks.inset(BLOCKS[nm]["pts"], blocks.T - .02); S.put("ceiling", f"{nm} ceiling", slab(P, y - .3, y, [circle(R, 48, x, z)[::-1]])); h = 2.6 if w else 2.9
        pr = [(max(.1, R * math.cos(t)), y - .05 + h * math.sin(t)) for t in (PI / 2 * i / 10 for i in range(11))]; d = tube([*pr, *[(r + .2, v + .2) for r, v in pr[::-1]]], 48, x, z); S.put("dome in", f"{nm} saucer dome", d, about="the saucer dome over the room, gold and painted foliage in the real one")
        c = tube([(R - .35, y - .55), (R + .5, y - .55), (R + .5, y - .29), (R - .35, y - .29)], 48, x, z); S.put("gilt", "domes' gilt rings", c, cantilever=True)
    take(S, lambda n: "stair" if "stair" in n else "stone")
    S.put("iron white", "kitchen palms", M3().lathe([(.14, 0), (.11, 3.6), (.2, 3.7), (.12, 3.8), (.12, UP - FG - .3)], 10), [SITE.place(x, FG, z) for x in (-26.2, -20.7) for z in (-11.5, -5.5)]); k = Sheet()
    for i in range(10): t = 2 * PI * i / 10; c, s_ = math.cos(t), math.sin(t); k.quad((c * .1, 3.7, s_ * .1), (c * .6 - s_ * .18, 4.25, s_ * .6 + c * .18), (c * 1.1, 4.0, s_ * 1.1), (c * .6 + s_ * .18, 4.25, s_ * .6 - c * .18))
    S.put("leaf", "kitchen palm leaves", k, [SITE.place(x, FG, z) for x in (-26.2, -20.7) for z in (-11.5, -5.5)], cantilever=True)


def onion(R, H, n=40, flat=8.0):
    """a bulb R at its foot, H to the tip: out to 1.16 R, in to a point with a hollow curve"""
    P = [(1.0, 0), (1.09, .08), (1.15, .18), (1.16, .28), (1.11, .4), (.98, .52), (.78, .64), (.55, .75), (.34, .84), (.19, .91), (.09, .97), (.045, 1.0)]; m = M3(); ang = lambda r, t: r * (1 + .018 * math.cos(flat * 2 * t))
    Q = []
    for (a, b), (c, d) in zip(P, P[1:]): Q += [(a + (c - a) * k / 3, b + (d - b) * k / 3) for k in range(3)]
    Q.append(P[-1]); m.rings([[(ang(r, t) * R * math.cos(t), y * H, ang(r, t) * R * math.sin(t)) for t in (2 * PI * i / n for i in range(n))] for r, y in Q][::-1]); return m


def finial(R, H): return M3().lathe([(.05 * R, H - .03 * H), (.12 * R, H + .02 * R), (.04 * R, H + .1 * R), (.14 * R, H + .2 * R), (.04 * R, H + .3 * R), (.09 * R, H + .38 * R), (.02 * R, H + .5 * R), (.008 * R, H + .85 * R)], 12)


def domes():
    for nm, R, H, y0, h, n, P in (("great dome", 6.9, 15.2, LOW - .05, 3.1, 16, [(0, BZ - 2.3)]), ("wing domes", 3.5, 8.0, LOW - .05, 2.3, 12, [(-HX[0], 13.2), (HX[0], 13.2)]), ("hall dome", 2.9, 6.4, LOW - .05, 1.9, 12, [(0, -4.5)]), ("porch dome", 2.9, 6.2, 7.6, 1.5, 12, [(0, -19.5)]), ("small domes", 1.9, 4.6, LOW - .05, 1.5, 8, [(-24.0, -12.5), (24.0, -10.5), (50, 15.5), (50, -8)])):
        d = tube([(R * .8, y0), (R * 1.02, y0), (R * 1.02, y0 + h * .15), (R * .95, y0 + h * .2), (R * .95, y0 + h * .82), (R * 1.1, y0 + h * .9), (R * 1.1, y0 + h), (R * .8, y0 + h)], n * 3); w = M3(); f = M3(); r = R * .95
        for i in range(n):
            t = 2 * PI * (i + .5) / n; c, s = math.cos(t), math.sin(t); ww = min(.42, R * .1); q = lambda u, v, o: (c * (r + o) - s * u, v, s * (r + o) + c * u); a, b = y0 + h * .28, y0 + h * .58; O = [(-ww, a), (ww, a), (ww, b), (ww * .6, b + h * .1), (0, b + h * .2), (-ww * .6, b + h * .1), (-ww, b)]
            w.rings([[q(u, v, o) for u, v in O] for o in (-.12, .05)]); f.rings([[q(u * 1.35, v + (.1 if v > a else -.08), o) for u, v in O] for o in (-.12, .025)])
        pl = [SITE.place(x, 0, z) for x, z in P]; S.put("stone", f"{nm} drum", d, pl); S.put("trim", f"{nm} drum's arches", f, pl); S.put("dark", f"{nm} drum's windows", w, pl)
        up = [SITE.place(x, y0 + h - .02, z) for x, z in P]; S.put("stone", nm, onion(R, H), up, about="THE GREAT DOME over the saloon, Nash's bulb on an iron cage" if nm == "great dome" else None); S.put("gilt", f"{nm} finial", finial(R, H), up)
        o, g = M3(), M3(); k = n if R > 3 else 8          # the cusped lights round the bulb, and a band of petals under them
        for i in range(k):
            t = 2 * PI * i / k; c, s = math.cos(t), math.sin(t)
            for yy, rr, e in ((.3, 1.16, 1.0),) + (((.47, 1.04, .8),) if R > 6 else ()):
                lean = -.5 if yy > .4 else 0; W_ = R * .085 * e; q = lambda u, v, d_: (c * (R * rr * 1.015 + d_ + lean * v) - s * u, H * yy + v, s * (R * rr * 1.015 + d_ + lean * v) + c * u); O = [(W_ * 1.25 * math.sin(a) * (1 + .22 * math.cos(4 * a)), W_ * 1.7 * math.cos(a) * (1 + .22 * math.cos(4 * a))) for a in (2 * PI * j / 24 for j in range(24))]
                o.rings([[q(u * e_, v * e_, d_) for u, v in O] for e_, d_ in ((.02, -.25), (1, -.25), (1, .14), (.02, .14))]); g.rings([[q(u * 1.3 * e_, v * 1.25 * e_, d_) for u, v in O] for e_, d_ in ((.02, -.25), (1, -.25), (1, .09), (.02, .09))])
        S.put("dark", f"{nm} lights", o, up); S.put("trim", f"{nm} lights' frames", g, up)


def tents():
    """the two concave roofs over the great rooms, like a canvas pulled up to a pole"""
    m = M3(); P = [(1.0, 0), (.96, .035), (.8, .09), (.62, .19), (.45, .33), (.3, .5), (.18, .7), (.1, .86), (.055, 1.0)]; a, H = 8.5, 15.0; n = 12
    def ring(w, y):
        out = []
        for i in range(4):
            c, s = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i], ((1, 0), (0, 1), (-1, 0), (0, -1))[i]; out += [((c[0] + s[0] * 2 * j / n) * w * a, TALL - .05 + y * H - .25 * w * (.5 - .5 * math.cos(2 * PI * j / (n / 4))) * (1 if 0 < y < .9 else 0), (c[1] + s[1] * 2 * j / n) * w * a * 1.18) for j in range(n)]
        return out
    R = []
    for (w, y), (v, z) in zip(P, P[1:]): R += [ring(w + (v - w) * k / 3, y + (z - y) * k / 3) for k in range(3)]
    R.append(ring(*P[-1])); R.insert(0, ring(1.0, -.01)); pl = [SITE.place(x, 0, 9.85) for x in (-34.25, 36.25)]
    S.put("tent", "tent roofs", m.rings(R), pl, about="the concave tent roofs over the Banqueting Room and the Music Room"); S.put("gilt", "tent roofs' finials", finial(3.0, TALL + H), pl)


def minaret(h, r=.62):
    """a slender tower of stone: an eight-sided shaft banded and fluted, a gallery, an open lantern, a little bulb"""
    o = lambda R, y, n=8: [(R * math.cos(2 * PI * (i + .5) / n), y, R * math.sin(2 * PI * (i + .5) / n)) for i in range(n)]; m = M3()
    m.rings([o(R, y) for R, y in ((r * 1.35, -.05), (r * 1.35, .9), (r * 1.1, 1.1), (r, 1.2), (r * .96, h * .45), (r * 1.18, h * .45 + .12), (r * 1.18, h * .45 + .4), (r * .95, h * .45 + .5), (r * .88, h - .9), (r * 1.7, h - .25), (r * 1.7, h))]); top = h + 1.9
    m.rings([o(R, y) for R, y in ((r * .35, h - .02), (r * .35, top + .05))]); [m.box(r * .95 * math.cos(2 * PI * (i + .5) / 8), r * .95 * math.sin(2 * PI * (i + .5) / 8), .13, .13, h - .02, top) for i in range(8)]; m.rings([o(R, y) for R, y in ((r * .7, top - .02), (r * 1.3, top), (r * 1.35, top + .18), (r * .7, top + .2))]); g = onion(r * .95, r * 3.4, 16); g.V = [(x, y + top + .15, z) for x, y, z in g.V]; k = len(m.V); m.V += g.V; m.F += [tuple(i + k for i in t) for t in g.F]; return m


def towers():
    e = .2; G = [(-43 + e, 20.7 - e), (-25.5 - e, 20.7 - e), (-43 + e, -1 + e), (-25.5 - e, -1 + e), (27.5 + e, 20.7 - e), (45 - e, 20.7 - e), (27.5 + e, -1 + e), (45 - e, -1 + e)]; c = [(s * 8.4, z) for s in (1, -1) for z in (19.6, 7.0)]
    S.put("stone", "minarets", minaret(9.2), [SITE.place(x, TALL - .1, z) for x, z in G], about="the minarets at the corners of the great rooms"); S.put("stone", "saloon minarets", minaret(13.4, .7), [SITE.place(x, LOW - .1, z) for x, z in c], about="four higher ones round the great dome: some of them are chimneys"); S.put("stone", "small minarets", minaret(4.2, .4), [SITE.place(x, LOW - .1, z) for x, z in ((-5.6, -7.6), (5.6, -7.6), (-29.1, -15.2), (-17.8, -15.2), (16, -13.6), (54.6, 20.3), (54.6, -13.6), (-48.1, 18.3))])


def merlon():
    """a leaf of the pierced cresting along the roofs"""
    m = M3(); m.rings([[(u, v, d) for u, v in ((-.4, 0), (.4, 0), (.4, .35), (.28, .62), (.1, .8), (0, 1.1), (-.1, .8), (-.28, .62), (-.4, .35))] for d in (-.09, .09)]); return m


def parapets():
    P, C = [], M3(); roofs = ((rect_pts(-43, -25.5, -1, 20.7), TALL, None), (rect_pts(27.5, 45, -1, 20.7), TALL, None))
    line = lambda a, b, y, n=None: P.extend(SITE.place(a[0] + (b[0] - a[0]) * (i + .5) / k, y + .28, a[1] + (b[1] - a[1]) * (i + .5) / k, math.atan2(-(b[1] - a[1]), b[0] - a[0])) for k in (max(1, round(math.dist(a, b) / .9)),) for i in range(k)) or C.rings([[(q[0] + s * w[0], v, q[1] + s * w[1]) for s, v in ((-1, y - .25), (1, y - .25), (1, y + .3), (-1, y + .3))] for w in (((b[1] - a[1]) / math.dist(a, b) * .22, -(b[0] - a[0]) / math.dist(a, b) * .22),) for q in (a, b)])
    for R, y, _ in roofs: [line(a, b, y) for a, b in zip([(x + (.1 if x < (R[0][0] + R[1][0]) / 2 else -.1), z + (.1 if z < 5 else -.1)) for x, z in R], [(x + (.1 if x < (R[0][0] + R[1][0]) / 2 else -.1), z + (.1 if z < 5 else -.1)) for x, z in R[1:] + R[:1]])]
    low = [[(-25.4, 20.6), (-7.7, 20.6), *[(x * .99, z - .1) for x, z in bow[1:-1]], (7.7, 20.6), (27.4, 20.6)], [(45.1, 20.6), (54.9, 20.6), (54.9, -13.9), (15.7, -13.9), (15.7, -6.9), (6.1, -6.9), (6.1, -7.9), (-6.1, -7.9), (-6.1, -6.9), (-17.3, -6.9), (-17.3, -15.5), (-29.4, -15.5), (-29.4, -3.5), (-45.9, -3.5), (-45.9, -.9), (-48.4, -.9), (-48.4, 18.6), (-43.1, 18.6)]]
    for Q in low: [line(a, b, LOW) for a, b in zip(Q, Q[1:])]
    S.put("trim", "cresting", merlon(), P, about="the pierced cresting round every roof"); S.put("trim", "parapets", C)


def screens():
    """the verandas of the garden front: slender columns, pierced stone between their heads, a swept canopy"""
    c = M3().lathe([(.3, 0), (.3, .5), (.17, .62), (.15, 2.9), (.2, 3.0), (.14, 3.1), (.28, 3.5), (.28, 3.6)], 12); P, L = [], Bars(.06, .05); runs = [[(-25.3 + 2.18 * i, 23.0) for i in range(8)], [(27.3 - 2.18 * i, 23.0) for i in range(8)], [(-42.6 + 2.8 * i, 23.0) for i in range(7)], [(28.0 + 2.8 * i, 23.0) for i in range(7)], [(11.0 * math.sin(t), BZ + 11.0 * math.cos(t)) for t in (math.radians(a) for a in range(-54, 55, 12))]]
    top, arch = M3(), M3()
    for Q in runs:
        P += Q; back = [(x, 20.55) for x, _ in Q] if Q is not runs[-1] else [(x * 8.3 / 11, BZ + (z - BZ) * 8.3 / 11) for x, z in Q]
        for a, b in zip(Q, Q[1:]):
            K = math.dist(a, b); d = ((b[0] - a[0]) / K, (b[1] - a[1]) / K); p = lambda u, v: (a[0] + d[0] * u, FG + v, a[1] + d[1] * u); cusp = lambda u: 3.35 + .85 * math.sin(PI * min(1, max(0, (u - .12) / (K - .24)))) ** .8 - .12 * abs(math.sin(4 * PI * u / K)); N = 16; U = [.02 + (K - .04) * i / N for i in range(N + 1)]
            L.line(*[p(u, cusp(u)) for u in U]); e = .24
            for k in range(-20, 24):          # the lattice between arch and canopy, both ways
                for g in (1, -1):
                    S_ = [(u, v) for u, v in ((u, k * e + g * u) for u in U) if cusp(u) <= v <= 4.75]
                    if len(S_) > 1: L.line(p(*S_[0]), p(*S_[-1]))
            arch.rings([[(q[0] + s * d[1] * .13, v, q[1] - s * d[0] * .13) for s, v in ((-1, FG + 4.7), (1, FG + 4.7), (1, FG + 4.95), (-1, FG + 4.95))] for q in (a, b)])
        R = []
        for (x, z), (bx, bz) in zip(Q, back):
            o = lambda f: (bx + (x - bx) * f, bz + (z - bz) * f); prof = [(0, 5.75), (.35, 5.6), (.7, 5.3), (1.0, 5.05), (1.22, 5.0), (1.22, 4.93), (1.0, 4.93), (0, 4.93)]; R.append([(o(f)[0], FG + v, o(f)[1]) for f, v in prof])
        top.rings(R)
    S.put("stone", "verandas' columns", c, [SITE.place(x, FG - .02, z) for x, z in P], about="THE VERANDAS, their screens of pierced stone after Indian jalis"); S.put("trim", "verandas' beams", arch); S.put("trim", "verandas' lattice", L); S.put("tent", "verandas' canopies", top, cantilever=True)
    w = [(-43, 20.6), (-7.5, 20.6), *[(x, z - .1) for x, z in bow[1:-1]], (7.5, 20.6), (45, 20.6), (45, 23.7), (11, 23.7), *[(11.9 * math.sin(t), BZ + 11.9 * math.cos(t)) for t in (math.radians(a) for a in range(48, -49, -8))], (-11, 23.7), (-43, 23.7)]
    S.put("paving", "verandas' floor", slab(w, -.3, FG - .002), walked=True)
    # the porch: an open square of arches under its own dome, and the steps
    S.add("stone", "porch", {"type": "enclosure", "plan": {"rect": [9.2, 7.8]}, "thickness": .7, "height": 7.4, "glass": False, "openings": [], "interior": False, "faces": {"0": [{"at": 0, "width": 3.6, "sill": 0, "springing": 3.3, "head": POINT}], "2": [{"at": 0, "width": 3.6, "sill": 0, "springing": 3.3, "head": POINT}], "1": [{"at": 0, "width": 3.6, "sill": 0, "springing": 3.3, "head": POINT}], "3": [{"at": 0, "width": 3.6, "sill": 0, "springing": 3.3, "head": POINT}]}}, "THE PORCH the carriages drove under", [[0, .25, -19.2, 0]])
    S.put("paving", "porch floor", slab([(-5.2, -24), (5.2, -24), (5.2, -15.25), (-5.2, -15.25)], -.3, .27), walked=True); S.put("stone", "porch roof", slab([(-4.55, -23.05), (4.55, -23.05), (4.55, -15.35), (-4.55, -15.35)], 7.3, 7.64)); S.put("trim", "porch cresting", merlon(), [SITE.place(x, 7.6, z, a) for a, L_ in ((0, [(x, z) for x in (-4, -3.1, -2.2, -1.3, -.4, .5, 1.4, 2.3, 3.2, 4.1) for z in (-22.9,)]), (PI / 2, [(s * 4.4, -22.5 + .9 * i) for s in (1, -1) for i in range(8)])) for x, z in L_])
    S.put("stone", "octagon hall roof", slab([(-1.85, -8.05), (1.85, -8.05), (3.55, -9.72), (3.55, -13.58), (1.85, -15.25), (-1.85, -15.25), (-3.55, -13.58), (-3.55, -9.72)], UP - .02, UP + .2))


def rooms():
    item = lambda kind, A: S.item(f"furniture {kind}", f"furniture/{kind}", A, **({"solid": False} if kind == "chandelier" else {}))
    item("refectory-table", [(-34.25, FG, 9.85 + 2.6 * i, PI / 2) for i in (-1, 0, 1)]); item("fauteuil", [(-34.25 + s * 1.3, FG, 9.85 + 1.3 * i, s * PI / 2 * -1) for s in (1, -1) for i in range(-3, 4)]); item("sofa", [(0, FG, 8.4, 0), (-13, FG, 7.0, 0), (14, FG, 7.0, 0), (22.5, FG, 7.0, 0), (-21, FG, 7.0, 0)])
    item("harpsichord", [(36.25, FG, 4.0, 0)]); item("organ", [(36.25, FG, 1.2, 0)]); item("round-table", [(0, FG, 14.0, 0), (17, FG, 13.5, 0), (-17, FG, 13.5, 0)]); item("chandelier", [(x, 8.0, 9.85 + z, 0) for x in (36.25,) for z in (-4, 0, 4)] + [(x, 4.4, z, 0) for x in (-17, 17) for z in (13.5,)] + [(0, 8.6, 14.1, 0)]); item("four-poster", [(38, FG, -11.2, 0)]); item("console-table", [(-4, FG, 5.0, PI), (4.5, FG, 5.0, PI)]); item("kitchen-table", [(-23.5, FG, -8.5, 0)])
    # the dragon's chandelier of the Banqueting Room: a silvered dragon under plantain leaves, six lotus lamps
    x, z, y = -34.25, 9.85, 13.1; g = M3(); g.lathe([(.05, 5.2), (.05, y), (.25, y)], 8); g.lathe([(.1, 5.1), (.9, 5.5), (1.25, 5.9), (1.15, 5.95), (.5, 5.6), (.06, 5.5)], 24)
    for i in range(6): t = 2 * PI * i / 6; c, s = math.cos(t), math.sin(t); g.beam((0, 8.2, 0), (c * 2.0, 7.6, s * 2.0), .08, .08); g.beam((c * 2.0, 7.65, s * 2.0), (c * 1.1, 5.9, s * 1.1), .04, .04); k = len(g.V); g.lathe([(.05, 7.1), (.3, 7.25), (.42, 7.6), (.36, 7.6), (.1, 7.35)], 12, c * 2.0, s * 2.0)
    S.put("silver", "dragon chandelier", g, [SITE.place(x, 0, z)], cantilever=True, about="the great chandelier, hung from a dragon's claws under the dome")
    d = Sheet()
    for i in range(14): t = 2 * PI * i / 14; c, s = math.cos(t), math.sin(t); d.quad((c * .2, 12.6, s * .2), (c * 1.6 - s * .5, 12.45, s * 1.6 + c * .5), (c * 3.1, 11.7, s * 3.1), (c * 1.6 + s * .5, 12.45, s * 1.6 - c * .5))
    S.put("leaf", "plantain leaves", d, [SITE.place(x, 0, z)], cantilever=True)
    q = M3(); [q.box(sx * 7.6 + X, 9.85 + sz * 7.9, .34, .34, FG, 10.3) for X in (-34.25, 36.25) for sx in (1, -1) for sz in (1, -1)]; S.put("gilt", "great rooms' posts", q)
    S.put("lawn", "lawn", slab([(-58, 23.7), (-58, 46), (64, 46), (64, 23.7)], -.3, .06), walked=True); S.put("gravel", "drive", slab([(-58, -32), (64, -32), (64, 23.7), (-58, 23.7)], -.3, .03, [[(-43, 20.6), (-48, 18), (-48, -1), (-46, -3.5), (-29.4, -3.5), (-29.4, -15.5), (-17.5, -15.5), (-17.5, -7), (15.7, -7), (15.7, -13.9), (54.9, -13.9), (54.9, 20.6)]]), walked=True)


if __name__ == "__main__":
    house(); domes(); tents(); towers(); parapets(); screens(); rooms(); S.after("tent roofs", "tent roofs' finials", "domes' gilt rings", "dragon chandelier", "plantain leaves")
    STONE = ["#e9dcc0", "#ddcfb1", "#f0e6cf", "#cfc09f"]; white = {"pattern": "stone/plaster", "palette": "plaster-white"}
    rules = [{"parts": ["kind:glass"], "pattern": "glass/quarries", "palette": ["#64767d", "#596a71", "#72848b", "#697b82"], "turn": 90}, {"parts": ["furniture chandelier"], "pattern": "roofs/gold leaf", "palette": "gold"},
             {"parts": ["banqueting room", "music room"], "side": "in", "surface": "wall", "pattern": "fabrics/damask", "palette": "damask-red", "_about": "crimson and gold, for the lacquer paintings of the real rooms"},
             {"parts": ["long gallery"], "side": "in", "surface": "wall", "pattern": "fabrics/vine", "palette": ["#e5a3a0", "#7fa0b4", "#edb8b2", "#5f86a0"], "_about": "the gallery's pink paper with blue bamboo"}, {"parts": ["saloon"], "side": "in", "surface": "wall", "pattern": "fabrics/brocade", "palette": ["#c9a44c", "#e9dfc4", "#d9b75e", "#b28d3a"]},
             {"parts": ["platform", *[n for n in blocks.parts if " floor " in n or "ceiling" in n and "strip" not in n]], "side": "in", "surface": "floor", "pattern": "timber/herringbone", "palette": "oak"}, {"parts": [*BLOCKS, *[n for n in blocks.parts if " floor " in n or "ceiling" in n]], "side": "in", **white}]
    S.write("THE ROYAL PAVILION at Brighton, the Prince Regent's palace by the sea (John Nash, 1815-22, round a house by Henry Holland): an Indian dream outside, a Chinese one within. Along the lawn the round saloon under its great bulb, verandas with screens of pierced stone, two smaller domes, and at either end a great room under a roof like a tent, minarets at its corners: the Banqueting Room with its dragon's chandelier to the south, the Music Room to the north. Behind them the long gallery, the porch and the great kitchen with its iron palms. "
            "The outline (c) OpenStreetMap contributors, ODbL 1.0, made even; estimated: every height, the domes, the small rooms, the stairs, the decoration. Not built: the further kitchen buildings, the tunnel, the gates.",
            {"stone": {"pattern": "stone/plaster", "palette": STONE}, "trim": ("#efe5cf", "#dccfb2"), "tent": ("#dfd3b8", "#cabd9f"), "ceiling": white, "dome in": {"pattern": "roofs/gold leaf", "palette": "gold"}, "gilt": {"pattern": "roofs/gold leaf", "palette": "gold"}, "silver": ("#c8ccd0", "#aeb3b8"), "dark": ("#3d4a50", "#303b40"), "leaf": ("#4f8a4a", "#3f7039"), "iron white": ("#dcd6c2", "#c8c1ab"),
             "stair": ("#8a5a3a", "#744a2e"), "paving": {"pattern": "floors/flagstones", "palette": "limestone"}, "lawn": {"pattern": "materials/grass", "palette": "lawn"}, "gravel": {"pattern": "stone/sand", "palette": "gravel"}},
            rules=rules, era="1823", region="Brighton, England", railing={"type": "iron"}, site={"glazed": True}, signature=["great dome", "tent roofs", "minarets", "verandas' lattice"])
    D = {"style": "classical"}
    write_json("assets/doors/royal-pavilion.json", {"name": "Royal Pavilion, Brighton: doors", "building": "royal-pavilion", "_about": "the outer doors", "doors": [{"part": nm, "near": [[x, z]], "below": 4, "from": [fx, fz], **D} for nm, x, z, fx, fz in (("octagon hall", 0, -15.3, 0, -12), ("great kitchen", -23.5, -15.6, -23.5, -10), ("north end", 50, -14, 50, -8), ("south end", -48.5, 9, -46, 9))]}); index_add(("Doors", "doors/royal-pavilion"))
