#!/usr/bin/env python3
"""THE LESHAN GIANT BUDDHA (Sichuan, 713-803, Tang): Maitreya seated, 71 m high, cut from the red sandstone of Lingyun hill where the Min, the Dadu and the Qingyi meet.   python3 code/tools/archgen/leshan.py

THE FRAME: +z out over the river (true west), +x to the right of one who looks at him (true south), y 0 the river bank; he sits on y F0.
KNOWN: 71 m high; the head 14.7 m high and 10 m wide with 1021 curls set in one by one; the ears 7 m, the nose 5.6, the eyes 3.3, the shoulders 24, a middle finger 8.3, a foot 8.5 m across; hands on knees, feet on
the ground; two guardian kings beside him; the Nine Turns Plank Road, a stair cut into the cliff by his right hand from his head to his feet.
ESTIMATED: the cliff's line and the niche's depth, the stair's lanes (ten flights of 43 steps; the true one's turns lie closer), the robe's folds, the lie of the hill behind.
NOT BUILT: the rivers, the Lingyun temple and pagoda on the hill, the newer plank road on his other side, the drains hidden in his hair and robe, the wooden pavilion that once covered him."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from aachen_kit import PI, SITE, M3, Buf, Yard, offset, r4, slab
from kit import Doc, index_add, plant, write_json
from pena_kit import tube
from revival import crag
from statuary import statue
from trevi_clay import Clay, nets

F0, TOP = 2.0, 74.05                                                     # the ledge he sits on, the cliff's top
R = random.Random(713)
S2 = (1, -1)


# ---- the figure (its own heights: 0 the ledge, 71 the crown) ---------------------------------------------------------------
def body():
    """seated as a king sits, his hands on his knees, the robe open on the breast and hanging in folds"""
    c = Clay(); c.ell((0, 27, -28.5), (12.2, 6, 8), k=2).ell((0, 34, -27.6), (9.6, 9, 7.2), k=2).ell((0, 43.5, -28.2), (11, 9, 7), k=2.5).cone((-8.6, 48.9, -29), 3.9, (8.6, 48.9, -29), 3.9, 2.5).cone((0, 50, -29), 4.3, (0, 55, -28.6), 3.7, 1.6).ell((0, 52, -29.2), (7, 2.6, 3.6), k=2).ell((0, 34, -37), (13, 22, 5), k=2)
    for s in S2:
        c.ell((s * 4.6, 45.6, -22.6), (4.4, 3.4, 1.7), k=2)
        c.cone((s * 11.2, 47.6, -29), 3.5, (s * 14, 35.2, -25), 3.1, 1.6).cone((s * 14, 35.2, -25), 3.1, (s * 10.4, 31.0, -15.2), 2.1, 1.4)      # (the arm in its sleeve, the cuff hanging)
        c.cone((s * 14.2, 34, -25), 2.9, (s * 13.4, 25, -21), 1.8, 2, flat=((1, 0, 0), 1.8))
        c.cone((s * 5.4, 24.6, -28), 5.2, (s * 9, 24.2, -11.4), 4.7, 2).cone((s * 9, 23.8, -11.6), 4.7, (s * 8.7, 5.5, -12.6), 4.2, 1.6)
        c.ell((s * 8.7, 4.2, -12.4), (5.0, 2.6, 4.6), k=.9)                                                                                     # (the robe's hem over the foot)
    c.ell((0, 15, -16.6), (7, 13, 3.4), k=2.2).ell((0, 16, -24), (13, 15, 9), k=2)
    for s in S2: c.chain([(s * 5.4, 53, -26.2), (s * 4.8, 50, -23.4), (s * 3.2, 45.5, -20.6), (s * .9, 40.2, -19.8)], [.8, .95, .95, .8], .8, n=9)      # (the collar's two edges)
    c.chain([(-7.4, 37.0, -21.8), (-3, 35.9, -20.1), (3, 35.9, -20.1), (7.4, 37.0, -21.8)], .8, .7, n=8).chain([(.3, 36, -19.8), (1.0, 31, -19.6), (1.2, 27, -18.2)], [.7, .65, .8], .6, n=6).chain([(-.3, 36, -19.8), (-1.2, 32, -19.7), (-1.5, 28.6, -18.6)], [.7, .65, .8], .6, n=6)      # (the girdle and its tied ends)
    wave = lambda t: 1 - 2 * np.abs(np.sin(t / 2)) ** .8      # (round backs, narrow furrows)
    def folds(P):
        x, y, z = P.T; ax = np.abs(x); d = np.zeros(len(P))
        leg = (y > 3) & (y < 22) & (z > -18) & (ax > 4.6); d += leg * .26 * wave((y + .10 * (ax - 8.8) ** 2) * 2 * PI / 2.5) * np.clip((22 - y) / 3, 0, 1)      # (bows between knee and foot)
        lap = (y >= 22) & (y < 30.5) & (z > -25) & (ax < 15); d += lap * .2 * wave((z * .9 - .12 * (ax - 9) ** 2) * 2 * PI / 2.6)
        arm = (y > 30) & (ax > 9.8) & (y < 49); d += arm * .22 * wave((y + .55 * (ax - 11)) * 2 * PI / 2.7)
        side = (y > 37) & (y < 50) & (ax > 4.6) & (ax <= 9.8) & (z > -26); d += side * .16 * wave((ax * 1.3 - y * .5) * 2 * PI / 2.6); return d
    return c.warp(folds)


def hand(s):
    """a hand laid on the knee, its fingers down over it"""
    c = Clay(); c.cone((s * 10.4, 31.0, -15.6), 1.75, (s * 9.5, 30.4, -11.6), 2.3, .8, flat=((0, 1, 0), 1.5)).ell((s * 9.2, 29.9, -9.6), (2.9, 1.1, 2.6), k=.6)
    for i, l in enumerate((.86, .97, 1.0, .88)): x = s * 9.2 + (i - 1.5) * 1.42 * s * -1; c.chain([(x, 30.0, -9.2), (x + .02, 29.3, -6.7), (x + .05 * s, 27.0 + .4 * (1 - l), -5.9), (x + .05 * s, 29.6 - 8.2 * l, -6.3)], [.72, .74, .68, .52], .18, n=9)
    return c.chain([(s * 7.0, 30.2, -12.2), (s * 5.3, 29.0, -9.2), (s * 4.7, 27.0, -7.8)], [.85, .8, .6], .35, n=7)


def foot(s):
    c = Clay(); x = s * 8.7; c.ell((x, 1.6, -9.2), (3.9, 2.9, 5.6), k=.8).ell((x, .9, -6.4), (4.15, 1.5, 3.6), k=.8).ell((x, -.9, -8), (6, .9, 9), k=.1, cut=True)
    for i, (r, dz) in enumerate(((1.02, 1.3), (.84, 1.35), (.8, 1.1), (.74, .75), (.68, .25))): u = x - s * (3.15 - 1.58 * i); c.cone((u, 1.1, -4.6), r, (u, .85, -3.2 + dz), r * .92, .22); c.ell((u, 1.35 + r * .25, -2.55 + dz), (r * .6, .3, r * .55), k=.06)
    return c


HEAD = [((0, 64.9, -29.0), (5.0, 5.0, 5.7)), ((0, 69.3, -29.6), (3.2, 1.75, 3.2))]                  # (the skull and the knot of wisdom on it)
def head():
    c = Clay()
    for p, r in HEAD: c.ell(p, r, k=.8)
    c.ell((0, 62.3, -27.3), (4.55, 5.7, 4.7), k=1).ell((0, 58.6, -26.2), (3.3, 2.5, 3.3), k=1.2).ell((0, 57.6, -24.2), (1.5, 1.1, 1.1), k=1).cone((0, 52, -28.9), 4.3, (0, 59, -28.4), 3.7, .8)
    for s in S2:
        c.ell((s * 2.5, 60.9, -24.1), (1.7, 1.6, 1.3), k=1.1)                                                                                   # (full cheeks)
        c.chain([(s * .7, 65.3, -22.95), (s * 1.6, 66.15, -23.05), (s * 3.0, 66.05, -24.0), (s * 4.1, 65.0, -25.5)], [.2, .24, .22, .12], .7, n=9).ell((s * 2.2, 64.7, -22.35), (1.5, .8, .6), k=.6, cut=True).ell((s * 2.2, 64.4, -24.0), (1.7, .85, 1.08), k=.4)      # (brow, socket, lidded eye)
        c.ell((s * .8, 61.25, -22.2), (.5, .48, .62), k=.35)
        c.chain([(s * 4.9, 65.4, -27.8), (s * 5.35, 65.2, -28.9), (s * 5.45, 63.2, -29.3), (s * 5.2, 60.6, -28.4), (s * 5.0, 58.7, -27.9)], [.4, .45, .5, .65, .6], .3, n=12, flat=((1, 0, 0), 1.35)).chain([(s * 5.0, 65.3, -27.7), (s * 5.15, 63.3, -27.2), (s * 5.1, 60.6, -27.5), (s * 5.05, 58.9, -27.8)], [.4, .4, .5, .6], .3, n=10, flat=((1, 0, 0), 1.35)).ell((s * 5.75, 63.2, -28.3), (.45, 1.5, .55), k=.2, cut=True)      # (the long ear)
    c.chain([(0, 65.7, -22.95), (0, 64, -22.4), (0, 62.0, -21.75), (0, 61.45, -21.65)], [.36, .46, .66, .74], .6, n=8)
    c.chain([(-1.6, 59.72, -23.1), (-.8, 59.95, -22.75), (0, 59.85, -22.6), (.8, 59.95, -22.75), (1.6, 59.72, -23.1)], [.14, .3, .28, .3, .14], .25, n=11).chain([(-1.35, 59.3, -23.1), (0, 59.05, -22.65), (1.35, 59.3, -23.1)], [.18, .4, .18], .25, n=9).ell((0, 60.7, -22.35), (.22, .5, .25), k=.2, cut=True)
    for y in (55.2, 53.9): c.chain([(4.05 * math.sin(a), y + .25 * math.cos(a) * -1, -28.6 + 4.05 * math.cos(a)) for a in (PI * (i / 12 - .5) for i in range(13))], .16, .15, cut=True)      # (the neck's folds)
    return c


def curls(n=1021):
    """where each curl of the hair sits, on the skull and the knot above the hairline"""
    def spread(k):
        out = []
        for j, (c, r) in enumerate(HEAD):
            m = k if j == 0 else k // 4
            for i in range(m):
                v = 1 - 2 * (i + .5) / m; a = i * 2.399963; q = math.sqrt(1 - v * v); d = (q * math.sin(a), v, q * math.cos(a)); p = [c[t] + r[t] * d[t] * 1.01 for t in range(3)]; o, e = HEAD[1 - j]
                if sum(((p[t] - o[t]) / e[t]) ** 2 for t in range(3)) < 1.0: continue
                line = 66.9 + .25 * math.cos(p[0]) if p[2] > -27.5 else 66.9 - 5.4 * min(1, (-27.5 - p[2]) / 2.2)
                if p[1] > line and not (abs(p[0]) > 4.5 and p[1] < 65.9 and p[2] > -29.9): out.append(p)
        return out
    k = n
    while len(spread(k)) < n: k += 12
    return spread(k)[:n]


def lines(h):
    """what is painted on the face h: the slits of the eyes, the brows, the line between the lips"""
    V = np.array(h.V); m = M3(); z = lambda x, y: float(V[(np.abs(V[:, 0] - x) < .3) & (np.abs(V[:, 1] - F0 - y) < .22) & (V[:, 2] > -27), 2].max())
    draw = lambda P, r: tube(m, [(x, y + F0, z(x, y)) for x, y in P], r, 6)
    for s in S2: draw([(s * (.75 + .29 * i), 64.1 + .22 * (i / 5 - 1) ** 2 * (1 if i > 5 else .6)) for i in range(11)], [.05 + .13 * math.sin(PI * (i + .5) / 11) for i in range(11)]); draw([(s * (.95 + .31 * i), 65.75 + .6 * math.sin(PI * min(1, .12 + i / 11))) for i in range(10)], [.05 + .07 * math.sin(PI * (i + .5) / 10) for i in range(10)])
    draw([(-1.5 + .25 * i, 59.5 + .05 * abs(i - 6) / 3) for i in range(13)], .07); return m


def mesh(c, cell, smooth=2):
    V, T = c.skin(cell, smooth); m = M3(); m.V = [(float(x), float(y) + F0, float(z)) for x, y, z in V]; m.F = [tuple(int(i) for i in t) for t in T]; return m


def figure(Y):
    about = "the seated Maitreya, cut from the living rock"
    Y.put("robe", "the Buddha", mesh(body(), .6), about=about); h = mesh(head(), .24); Y.put("skin", "his head", h); Y.put("ink", "the lines of his face", lines(h)); [Y.put("skin", "his hands", mesh(hand(s), .3), [SITE.place(0, -.35, 0)]) for s in S2]; [Y.put("skin", "his feet", mesh(foot(s), .32)) for s in S2]
    P = curls(); Y.put("curls", "his curls", M3().lathe([(.3, -.36), (.43, -.1), (.36, .2), (.14, .4)], 6), [SITE.place(x, y + F0, z, i) for i, (x, y, z) in enumerate(P)], about=f"{len(P)} curls of the hair, each a block of its own set in with lime")


# ---- the cliff ---------------------------------------------------------------------------------------------------------
N, STEPS, RUN, LANE, LAND = 10, 43, .3, 1.7, 1.85                        # the plank road: its flights, their steps, a lane's depth, a landing's length
RISE = (TOP - F0) / (N * STEPS); XL = -46.6; XR = XL + 2 * LAND + STEPS * RUN; ZB = .5 - LANE * (N - .5)
EDGE = [(-112, 2), (-92, 6), (-74, 3), (-58, 4), (-48, 1.4), (XL - .05, 1.4), (XL - .05, ZB), (XR + .05, ZB), (XR + .05, 1.4), (-25.4, 1), (-23, -30), (-19, -38), (19, -38), (23, -30), (25.4, 1), (31, 2), (46, 5), (62, 2), (84, 6), (112, 2)]      # the cliff's line, as one walks it to the right
STILL = (5, 8)                                                          # (its corners round the stair: cut smooth)


def hill(x, z):
    """the hill's height behind the cliff: level round his head, falling away to either side and behind"""
    f = lambda d, a, b: 1 - min(1, max(0, (d - a) / (b - a))); g = lambda t: t * t * (3 - 2 * t); return max(0, (TOP - .05) * g(f(abs(x), 58, 124)) * g(f(-z, 66, 150)) + (.8 * math.sin(x * .13) * math.cos(z * .11) if abs(x) > 64 or z < -74 else 0))


def cliff(Y):
    """the face of the rock as a skin of its beds, standing back a little as it rises; the level ground over it"""
    M = offset(EDGE, 1, closed=False); s0 = -1 if M[0][1] > EDGE[0][1] else 1; P = []
    for i, (a, b, ma, mb) in enumerate(zip(EDGE, EDGE[1:], M, M[1:])):
        L = math.dist(a, b); k = max(1, round(L / 1.9)); smooth = STILL[0] <= i < STILL[1]
        for j in range(k): t = j / k; P.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, ((ma[0] - a[0]) * (1 - t) + (mb[0] - b[0]) * t) * s0, ((ma[1] - a[1]) * (1 - t) + (mb[1] - b[1]) * t) * s0, 0 if smooth or (i == STILL[1] and j == 0) else min(1, .25 + min(j, k - j) / 3) if i in (STILL[0] - 1, STILL[1]) else 1))
    P.append((*EDGE[-1], (M[-1][0] - EDGE[-1][0]) * s0, (M[-1][1] - EDGE[-1][1]) * s0, 1)); H = 44; G = random.Random(5); bed = [G.random() for _ in range(H + 1)]; S = [0]; [S.append(S[-1] + math.dist(p[:2], q[:2])) for p, q in zip(P, P[1:])]
    def at(i, r):
        x, z, mx, mz, w = P[i]; q = S[i]; t = r / H; d = w * (1.1 * t + .75 * bed[r] + .45 * (1 + math.sin(q * .31 + r * .7) * math.sin(q * .11 - r * .23)) + .3 * G.random()); X, Z = x + mx * d, z + mz * d; return (X, -1 + (hill(X, Z - 1) + .05 + 1) * t, Z)
    V = [[at(i, r) for r in range(H + 1)] for i in range(len(P))]; b = Buf()
    for i, (A, B) in enumerate(zip(V, V[1:])):
        n = (-(P[i][2] + P[i + 1][2]), 0, -(P[i][3] + P[i + 1][3]))
        for r in range(H): b.poly([A[r], B[r], B[r + 1]], n); b.poly([A[r], B[r + 1], A[r + 1]], n)
    Y.put("rock", "the cliff", b, about="the red sandstone of Lingyun hill, in its beds"); top = [(v[H][0], v[H][2]) for v in V]; i0, i1 = (next(i for i, p in enumerate(top) if p[0] > x) for x in (-56, 56)); rim = top[i0:i1]
    flat = rim + [(56, rim[-1][1] - 1), (56, -62), (-56, -62), (-56, rim[0][1] - 1)]; Y.put("turf", "the level ground over the cliff", slab(flat, TOP - .6, TOP), walked=True); c = Buf()
    for k in (range(1, i0 + 1), range(i1 - 1, len(V))):
        k = list(k); q = lambda p, e: (p[0], hill(p[0], p[2] - e - 1) + .06 - e * .02, p[2] - e); [c.poly([q(V[a][H], 0), q(V[b_][H], 0), q(V[b_][H], 7), q(V[a][H], 7)], (0, 1, 0)) for a, b_ in zip(k, k[1:])]
    Y.put("turf", "the cliff's brow", c); return flat, rim


def road(Y, rim):
    """the Nine Turns Plank Road: flights back and forth, each a lane further into the rock than the one below it; the walk round his head"""
    w = LANE / 2; solid, par = M3(), M3(); S = {1: [], -1: []}
    for i in range(N):
        y, z = F0 + i * STEPS * RISE, .5 - LANE * i; d = 1 if i % 2 == 0 else -1; a, b = (XL + LAND, XR - LAND) if d > 0 else (XR - LAND, XL + LAND); y1 = y + STEPS * RISE
        S[d].append([r4(a), r4(y), r4(z + (w if d > 0 else -w)), 0 if d > 0 else r4(PI)]); i and solid.block(XL + LAND, XR - LAND, z - w, z + w, F0 - .3, y)
        e = (XR - LAND, XR) if d > 0 else (XL, XL + LAND); solid.block(*e, z - w - (LANE if i < N - 1 else .5), z + w, F0 - .3, y1)
        par.beam((a, y + .55, z + w - .1), (b, y1 + .55, z + w - .1), .2, 1.3); par.block(*e, z + w - .2, z + w, y1 - .1, y1 + 1.1)
    Y.put("rock", "the plank road's rock", solid, about="the Nine Turns Plank Road, cut into the cliff with the statue"); Y.put("step", "the plank road's parapets", par)
    EXTRA.append(("the plank road's steps", {"type": "flight", "steps": STEPS, "rise": r4(RISE), "run": RUN, "width": LANE, "at": [p for d in S for p in S[d]]}, "its ten flights of forty-three steps"))
    walk = [(-51, XL + .1, ZB - 4.6, ZB - .45), (XL + .1, -28.4, ZB - 4.6, ZB - 2.0), (-34, -28.4, -44.5, ZB - 4.6), (-28.4, 28.4, -44.5, -41.4), (28.4, 34, -44.5, -3.5)]; [Y.put("paving", "the walk round his head", slab([(a, c), (b, c), (b, e), (a, e)], TOP - .1, TOP + .06), walked=True) for a, b, c, e in walk]
    line = offset(rim, 1, closed=False); s = 1 if line[len(rim) // 2][1] < rim[len(rim) // 2][1] else -1; line = offset(rim, .45 * s, closed=False); r = M3()
    for p, q in zip(line, line[1:]):
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        if m[0] < XL + LAND + .2 and m[0] > XL - .2 and m[1] < ZB + .6 and m[1] > ZB - 1.2: continue      # (where the stair comes out)
        g = lambda c, v: (c[0], TOP + v, c[1]); [r.beam(g(p, v), g(q, v), .14, .16) for v in (.5, 1.0)]; r.box(*p, .24, .24, TOP - .1, TOP + 1.2)
    Y.put("step", "the rail along the brink", r)


def ledge(Y):
    """the ledge at his feet over the river bank, its steps and rail; the two guardian kings"""
    P = [(-50, 1), (-50, 13), (31, 13), (31, 1), (25.9, .5), (23.5, -30.2), (19.3, -38.5), (-19.3, -38.5), (-23.5, -30.2), (-25.9, .5), (-29.4, .5), (-29.4, -1), (-47, -1), (-47, 1)]; Y.put("paving", "the ledge at his feet", slab(P, -.3, F0), walked=True); k = 12
    for x in (-34, 12): EXTRA.append((f"steps up from the bank {len(EXTRA)}", {"type": "flight", "steps": k, "rise": r4(F0 / k), "run": .34, "width": 6, "at": [[r4(x + 3), 0, r4(13 + k * .34), r4(PI / 2)]]}, None))
    r = M3(); g = lambda a, b: ([r.beam((*a[:1], F0 + v, a[1]), (b[0], F0 + v, b[1]), .14, .16) for v in (.5, 1.0)], [r.box(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, .24, .24, F0 - .1, F0 + 1.2) for n in (max(1, round(math.dist(a, b) / 2)),) for i in range(n + 1)])
    for a, b in (((-49.8, 2), (-49.8, 12.8)), ((-49.8, 12.8), (-37.1, 12.8)), ((-30.9, 12.8), (8.9, 12.8)), ((15.1, 12.8), (30.8, 12.8)), ((30.8, 12.8), (30.8, 2.5))): g(a, b)
    Y.put("step", "the ledge's rail", r); b = M3(); [b.box(s * 27.2, 3.2, 4.0, 3.4, F0 - .1, F0 + 1.1) for s in S2]; Y.put("step", "the guardian kings' seats in the rock", b)
    for s in S2: EXTRA.append((f"guardian king {'right' if s > 0 else 'left'}", statue((s * 27.2, F0 + 1.1, 3.2), kind="man", pose="spear bearer", style="chinese", stone="limestone", scale=5.6, seed=8, face=r4(-PI / 2)), "one of the two guardian kings cut in the cliff on either side" if s > 0 else None))


EXTRA = []
def ground(D, flat):
    front = lambda x: max(z for (a, za), (b, zb) in zip(EDGE, EDGE[1:]) if a != b and min(a, b) <= x <= max(a, b) for z in [za + (zb - za) * (x - a) / (b - a)]) if abs(x) < 112 else 2
    keep = lambda x, z: not (abs(x) < 54 and z > -60) and (z < front(x) - 5 if abs(x) < 112 else z < 0)
    crag(D.add, "the hill", lambda x, z: hill(x, z), (-140, -160, 140, 10), 4.0, steep=1.15, ledge=2.2, base=-1.0, seed=3, keep=keep, about="Lingyun hill, wooded", rock_about="its sandstone, bare where it is steep"); G = random.Random(4); T = []
    while len(T) < 110:
        x, z = G.uniform(-118, 118), G.uniform(-140, 0)
        if (abs(x) > 38 or z < -49) and z < (front(x) if abs(x) < 112 else 2) - 6 and not (-53 < x < -27 and z > -23) and hill(x, z) > 2 and all(math.dist((x, z), t[::2]) > 6.5 for t in T): T.append((x, hill(x, z) - (.3 if hill(x, z) > 73 else 1.3), z))
    plant(D, "broadleaf", T, name="camphor")


ABOUT = ("THE LESHAN GIANT BUDDHA, Sichuan: Maitreya, the Buddha to come, seated 71 m high in a niche of the red sandstone cliff where three rivers meet -- begun in 713 by the monk Haitong, who hoped he would calm the water that wrecked the boats, and finished under the governor Wei Gao in 803. "
         "His hands lie on his knees, his hair is 1021 curls set in one by one, his ears are 7 m long, and one foot has room for a crowd. By his right hand the Nine Turns Plank Road, cut with him, climbs the cliff from his feet to the walk round his head; two guardian kings stand at the niche's mouth. What is estimated or left out: code/tools/archgen/leshan.py")
def rules(role):
    R_ = []; RED = ["#9c7161", "#886052", "#ae8574", "#705045"]
    def add(r, pattern=None, palette=None, **k): R_.append({"parts": sorted(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k})
    add("rock", "stone/rock face", RED, scale=3); add("robe", "stone/sand", ["#b58e7b", "#a37c6a", "#c29f8d", "#8f6a59"], scale=3); add("skin", "stone/sand", ["#d2b9a2", "#c4a88f", "#dcc8b4", "#b3967e"], scale=3); add("curls", color="#4a423e", accent="#3a3431", pat="plain"); add("ink", color="#2c2624", accent="#221d1b", pat="plain")
    add("step", "stone/ashlar", ["#a06a56", "#8d5b4a", "#b17d68", "#7a4c3e"]); add("paving", "floors/flagstones", ["#a7806f", "#967060", "#b59080", "#856253"], scale=1.5); add("turf", "materials/grass", "lawn", scale=3)
    return R_ + [{"parts": [n for n, d, _ in EXTRA if d["type"] == "flight"], "pattern": "stone/ashlar", "palette": ["#a06a56", "#8d5b4a", "#b17d68", "#7a4c3e"]}, {"parts": ["the hill rock"], "pattern": "stone/rock face", "palette": RED, "scale": 3}, {"parts": ["the hill"], "pattern": "materials/grass", "palette": "lawn", "scale": 3},
                 {"parts": ["camphor crowns"], "pattern": "materials/grass", "palette": ["#4f7038", "#426030", "#5f8246", "#364f27"]}, {"parts": ["camphor trunks"], "color": "#5d5245"}]


def write(Y, flat):
    D = Doc(); ground(D, flat); foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else 0) + min(a[1] for a in d["at"]) + (.5 if d["type"] == "marker" else 0)
    for n, d, about in sorted([*Y.parts, *EXTRA], key=lambda p: foot(p[1])): D.add(n, d, about)
    D.write("assets/architecture/leshan-buddha.json", "Leshan Giant Buddha", ABOUT, params={"detail": 4}, railing=False, era="713-803", region="China, Sichuan", signature=["the Buddha", "his head"])
    write_json("assets/finishes/leshan-buddha.json", {"name": "Leshan Giant Buddha", "building": "architecture/leshan-buddha", "_about": "Leshan: weathered red sandstone, the face and hands still pale with their old plaster (code/tools/archgen/leshan.py).", "stone": {"color": "#9a5f4c", "accent": "#865041", "pat": "ashlar"}, "rules": rules(Y.role)})
    index_add(("Architecture", "architecture/leshan-buddha"), ("Finishes", "finishes/leshan-buddha")); print("parts", len(D.parts))


if __name__ == "__main__":
    Y = Yard(); figure(Y); flat, rim = cliff(Y); road(Y, rim); ledge(Y); Y.flush(); write(Y, flat)
