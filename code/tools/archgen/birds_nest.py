#!/usr/bin/env python3
"""THE NATIONAL STADIUM IN BEIJING, the BIRD'S NEST (Herzog & de Meuron and Ai Weiwei, with Li Xinggang and the engineers of Arup, 2003-08).   python3 code/tools/archgen/birds_nest.py

THE FRAME: +x EAST, +z SOUTH; y 0 the field and the ground outside; the main concourse lies 6.5 m up on a plinth one walks up to from every side.
MEASURED (Arup Journal 1/2009; the outline and the track: (c) OpenStreetMap contributors, ODbL): an ellipse of 332.3 x 296.4 m with an opening of 185.3 x 127.5 m; a saddle 68.5 m high over the long sides and 42.8 m over the ends; 24 truss
columns, each two leaning outer legs and an upright inner one that meet at the foot; roof trusses 12 m deep that run past the opening as its tangents; every member a welded box 1.2 m square; a third of the lines are secondary, laid between at
all angles; the bowl in three tiers, the middle one reaching far over the lower; the seats red below, turning white by chance upward.
ESTIMATED: the section of the bowl (it seats some 80,000 here), which secondary member runs where (a fixed throw of dice), the galleries' depth, the stairs' places (the real ones climb inside the facade's slanting members).
NOT BUILT: what lies under the concourse, the hotel, the torch of 2008 on the roof's rim (taken down after the games), the fence."""
import math, random
from aachen_kit import PI, SITE, M3, r4, slab
from monument import add_patterns
from stage import Bars, Sheet, Stage, panel, tread

S = Stage("birds-nest", "Bird's Nest, Beijing")
A, B, OA, OB = 148.2, 166.15, 63.75, 92.65                                # half axes: the nest, its opening
C, RISE = 6.5, 6.1; L = [C + RISE * i for i in range(6)]                 # the concourse, the galleries' levels
N, W = 60, 2 * PI / 60                                                   # the bowl's facets, a stepped gangway at each ray between
GAL, HALF = .88, [SITE.place(), SITE.place(0, 0, 0, PI)]                 # the galleries' edge; the two halves of the bowl
E = lambda d, a: ((57 + d) * math.cos(a), (99 + d) * math.sin(a))        # a point d behind the front row
R = lambda r, a: (r * A * math.cos(a), r * B * math.sin(a))
at3 = lambda p, y: (p[0], y, p[1])
ROOF = lambda x, z: C + 57 + 11.5 * (x / A) ** 2 - 14.2 * (z / B) ** 2
TIERS = [(1.4, 1.5, .25, 2), (10.2, 11.1, .4, 2), (21.4, 22.5, .52, 3)]  # the first row's distance, the front aisle's height, a row's rise, steps to a row
TR, TH = .8, .7
def count(t, j): return (19, 18)[t] if t < 2 else round(18 + 30 * math.cos((j + .5) * W) ** 2)
def under(d): return TIERS[2][1] + .52 * (d - 21.4) / TR - TH            # the upper tier's underside


def chord(j, d, g=0, h=None):
    """the facet j's line at d, shortened by g and h at its ends"""
    p, q = E(d, j * W), E(d, (j + 1) * W); k = math.dist(p, q); u = ((q[0] - p[0]) / k, (q[1] - p[1]) / k); h = g if h is None else h
    return (p[0] + u[0] * g, p[1] + u[1] * g), (q[0] - u[0] * h, q[1] - u[1] * h)


def bowl():
    con, gang, edge, rail = Sheet(), Sheet(), M3(), Bars(.05); seats = [Sheet() for _ in range(5)]; R_ = random.Random(2008)
    for t, (d0, y0, rise, m) in enumerate(TIERS):
        for j in range(N // 2):
            n, before = count(t, j), min(count(t, j), count(t, j - 1)); vom = lambda i, k: t == 2 and i % 4 == 0 and k < 5
            front = d0 - 1.4 if t != 1 else d0 - 1.2; a, b = chord(j, front); c, d = chord(j, d0); con.quad(at3(a, y0), at3(b, y0), at3(d, y0), at3(c, y0))      # the front aisle
            if t: con.quad(at3(a, y0 - TH), at3(b, y0 - TH), at3(d, y0 - TH), at3(c, y0 - TH))
            gate = t == 0 and j % 5 == 2; lo = y0 - TH if t else -.1; cuts = [(a, b)] if not gate else [(a, mix(a, b, -1)), (mix(a, b, 1), b)]
            for p, q in cuts: panel(edge, p, q, lo, y0 + .95, .2)
            if gate: panel(edge, mix(a, b, -1), mix(a, b, 1), lo, y0 - .01, .2)
            for k in range(n):
                d, y = d0 + TR * k, y0 + rise * (k + 1); g, h = 1.2 if vom(j, k) else .6, 1.2 if vom(j + 1, k) else .6
                p, q = chord(j, d, g, h); p1, q1 = chord(j, d + TR, g, h); con.quad(at3(p, y - rise), at3(q, y - rise), at3(q, y), at3(p, y)); con.quad(at3(p, y), at3(q, y), at3(q1, y), at3(p1, y))
                if t:
                    con.quad(at3(p, y - rise - TH), at3(q, y - rise - TH), at3(q1, y - TH), at3(p1, y - TH))
                    for e, e1, i, o in ((p, p1, j, count(t, j - 1)), (q, q1, j + 1, count(t, j + 1))):
                        if vom(i, k) or k >= o: con.quad(at3(e, y - rise - TH), at3(e1, y - TH), at3(e1, y), at3(e, y))
                i = min(4, max(0, int((t * 1.3 + k / n * 1.5 - .1) + R_.uniform(-.25, .25)))); s0, s1 = chord(j, d + .36, g + .06, h + .06), chord(j, d + .76, g + .06, h + .06)
                seats[i].quad(at3(s0[0], y + .44), at3(s0[1], y + .44), at3(s1[1], y + .4), at3(s1[0], y + .4)); seats[i].quad(at3(s1[0], y + .2), at3(s1[1], y + .2), at3(s1[1], y + .84), at3(s1[0], y + .84))
            for k in range(before):      # the gangway on this facet's first ray
                if vom(j, k): continue
                d, y = d0 + TR * k, y0 + rise * k
                for s in range(m):
                    e0, e1, v = d + TR * s / m, d + TR * (s + 1) / m, y + rise * (s + 1) / m; p, q, p1, q1 = chord(j - 1, e0, 0, .6)[1], chord(j, e0, .6)[0], chord(j - 1, e1, 0, .6)[1], chord(j, e1, .6)[0]
                    gang.quad(at3(p, v - rise / m), at3(q, v - rise / m), at3(q, v), at3(p, v)); gang.quad(at3(p, v), at3(q, v), at3(q1, v), at3(p1, v)); [gang.quad(at3(e, y - .1), at3(f, y - .1), at3(f, v), at3(e, v)) for e, f in ((p, p1), (q, q1))]
                if t: p, q, p1, q1 = chord(j - 1, d, 0, .6)[1], chord(j, d, .6)[0], chord(j - 1, d + TR, 0, .6)[1], chord(j, d + TR, .6)[0]; con.quad(at3(p, y - TH), at3(q, y - TH), at3(q1, y + rise - TH), at3(p1, y + rise - TH))
            if t == 2:
                top = d0 + TR * n; v = y0 + rise * n; panel(edge, *chord(j, top + .1), v - TH - .1, v + 1.1, .2)
                for e, i, o in ((0, j, count(t, j - 1)), (1, j + 1, count(t, j + 1))):
                    if o < n: rail.line(*[at3(chord(j, d0 + TR * k, .62)[e], y0 + rise * k + h) for k, h in ((o, 0), (o, 1.05), (n, 1.05), (n, 0))]); panel(edge, E(d0 + TR * o + .1, i * W), chord(j, d0 + TR * o + .1, .6)[e], y0 + rise * o - TH, y0 + rise * o + 1.1, .2)
    S.put("concrete", "bowl", con, HALF, walked=True, about="the bowl: three tiers of precast rows, the middle one reaching over the lower"); S.put("steps", "gangways", gang, HALF, walked=True); S.put("concrete", "parapets", edge, HALF); S.put("steel dark", "stepped ends' rails", rail, HALF)
    for i, m in enumerate(seats): m.F and S.put(f"seats {i + 1}", f"seats {i + 1}", m, HALF, about="the seats: red below, more and more white ones thrown in upward, so that the stands never look empty" if i == 2 else None)
    at = [[*map(r4, (E(28, a)[0] + .95 * math.sin(a), L[2], E(28, a)[1] - .95 * math.cos(a))), r4(PI - a)] for a in (4 * i * W for i in range(15))]
    S.add("steps", "vomitories' stairs", tread(22, 3.8 / 22, .3, 1.9, railing=False), "from the third concourse up into the upper tier", at); ck = M3()
    P = [(28.2, L[2]), (28.2, L[2] + 1.1), (25.5, 26.1), (21.4, 23.5), (21.4, 22.0), (22.5, 21.2)]
    for s in (1, -1): ck.rings([[(d, y, s * 1.08 + e) for d, y in P] for e in (-.11, .11)])
    ck.block(25.42, 25.6, -1.19, 1.19, 24.3, 26.1); S.put("red", "vomitories' cheeks", ck, [SITE.place((57 * math.cos(a)), 0, 99 * math.sin(a), -a) for a in (4 * i * W for i in range(15))], cantilever=True)
    S.add("steps", "steps to the field", tread(9, 1.5 / 9, .3, 1.9), "down to the track", [down(j) for j in range(2, N, 5)])


def mix(a, b, s, m=0): k = math.dist(a, b); return tuple((a[i] + b[i]) / 2 + (b[i] - a[i]) / k * s for i in (0, 1))
def down(j):
    a, b = chord(j, 0); m = mix(a, b, 0); k = math.dist(a, b); u = ((b[0] - a[0]) / k, (b[1] - a[1]) / k); n = (u[1], -u[0]); d = (-n[0], -n[1]); f = (m[0] + d[0] * 2.8, m[1] + d[1] * 2.8); d = n      # (up is outward)
    return [r4(f[0] - d[1] * .95), 0, r4(f[1] + d[0] * .95), r4(math.atan2(-d[1], d[0]))]


def galleries():
    """the concourses behind the stands: floors, the red wall, its portals, the columns"""
    ring = lambda f: [f(j * W) for j in range(N)]; outer = ring(lambda a: R(GAL, a))
    for i, d in ((1, 19.5), (2, 24.6), (3, 29.9), (4, 39.5)): S.put("floor", f"concourse {i + 1}", slab(outer, L[i] - .35, L[i], [ring(lambda a: E(d, a))[::-1]]), walked=True)
    arc = range(-5, 6); S.put("floor", "concourse 6", slab([R(GAL, j * W) for j in arc] + [E(49, j * W) for j in reversed(arc)], L[5] - .35, L[5]), HALF, walked=True)
    w = M3(); inner = M3()
    for j in range(N // 2):
        def wall(m, d, y0, y1, gap=0, h=0):
            a, b = chord(j, d)
            if gap: panel(m, a, mix(a, b, -gap / 2), y0, y1); panel(m, mix(a, b, gap / 2), b, y0, y1); panel(m, mix(a, b, -gap / 2), mix(a, b, gap / 2), y0 + h, y1)
            else: panel(m, a, b, y0, y1)
        wall(w, 30, L[0], L[1] - .35, 4.5, 3.6); door = j % 5 == 2; wall(w, 30, L[1], L[2] - .35, 1.8 * door, 2.45); wall(w, 30, L[2], L[3] - .35, 4.5 * (j % 2), 3.6); wall(w, 30, L[3], under(30) + .1)
        wall(w, 39.5, L[4], min(L[4] + 2.7, under(39.5) + .1) if count(2, j) > 24 else L[4] + 1.1); wall(inner, 19.5, L[1] - .35, 15.4)
        if -5 <= j < 5 or j >= N // 2 + 5: wall(w, 49, L[5], L[5] + 2.6)
        if j >= N // 2 - 5: a, b = chord(j, 49); panel(w, a, b, L[5], L[5] + 2.6)
        if door:
            for s in (0, 1): a, b = chord(j + s * N // 2, 30); p = mix(a, b, 0); S.door(p[0], L[1], p[1], math.atan2(p[0] / 87 ** 2, p[1] / 129 ** 2), 1.8, 2.4)
    S.put("red", "red wall", w, HALF, about="the bowl's outer wall, painted red, seen through the steel"); S.put("red", "boxes' inner wall", inner, HALF); S.air("boxes", ring(lambda a: E(30, a)), L[1], L[2] - .35, ring(lambda a: E(19.5, a))[::-1])
    col = {}; beam = M3()
    for j in range(N):
        a, n = j * W, min(count(2, j), count(2, j - 1)); top = 21.4 + TR * n; x = lambda p, h: col.setdefault(r4(h), []).append(SITE.place(p[0], C, p[1]))
        x(E(31, a), under(31) - .5 - C); x(E(top - 1, a), under(top - 1) - .5 - C); n > 29 and x(E(42, a), under(42) - .5 - C); x(E(18.3, a), 7.0); x(E(23.8, a), 10.9); x(R(.868, a), L[5 if abs((j + 30) % 30 - 15) >= 10 else 4] - .2 - C)
        if j < N // 2: c, s = math.cos(a), math.sin(a); [beam.beam(at3(E(p, a), v(p)), at3(E(q, a), v(q)), .5, .8) for p, q, v in ((25.5 if j % 4 == 0 else 20.6, top, lambda d: under(d) - .35), (9.6, 24.5, lambda d: 11.1 + .4 * (d - 10.2) / TR - TH - .35))]
    for i, (h, P) in enumerate(sorted(col.items())): S.put("concrete", f"concourses' columns {i + 1}", M3().lathe([(.38, 0), (.38, h)], 10), P)
    S.put("concrete", "raking beams", beam, HALF)
    T = [(mix(*chord(j, 25), 0), j) for j in range(N)]; S.item("boxes' tables", "furniture/trestle-table", [(p[0], L[1], p[1], -(j + .5) * W + PI / 2) for p, j in T if j % 5 != 2])


def stairs():
    """twelve open stairs between the galleries' edge and the steel, from concourse to concourse"""
    n, run = 34, .28; h = n * run / 2; e = h + 1.8; flights, land, post, rail, thin = {}, M3(), Bars(.22), Bars(.05), Bars(.03); places = {}
    def fence(*P):
        [rail.line(*[(p[0], p[1] + k, p[2]) for p in P]) for k in (1.05, .7, .38, .1)]
        for a, b in zip(P, P[1:]): c = max(1, round(math.dist(a, b) / 2)); [thin.line(*[tuple(a[i] + (b[i] - a[i]) * q / c + (k if i == 1 else 0) for i in range(3)) for k in (0, 1.05)]) for q in range(c + 1)]
    for j in range(N):
        p, q = R(GAL, j * W), R(GAL, (j + 1) * W); k = math.dist(p, q); u = ((q[0] - p[0]) / k, (q[1] - p[1]) / k); o = (u[1], -u[0]); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); side = (j + 5) % 30 < 10
        P = lambda a, b, y: (m[0] + u[0] * a + o[0] * b, y, m[1] + u[1] * a + o[1] * b); stair = j % 5 == 2; last = 5 if side else 4
        for i in range(1, last + 1):
            s = 1 if i % 2 else -1
            if not stair: fence(P(-k / 2, -.08, L[i]), P(k / 2, -.08, L[i])); continue
            fence(*sorted([P(-s * k / 2, -.08, L[i]), P(s * h, -.08, L[i])])); x0, x1 = s * h, s * e; land.rings([[P(a, b, y) for a, b in ((x0, .005), (x1, .005), (x1, 4.1), (x0, 4.1))] for y in (L[i] - .3, L[i])]); fence(P(x1, .05, L[i]), P(x1, 4.04, L[i]), P(x0, 4.04, L[i]))
            if i == last: c = 2.05 if i % 2 else 0; fence(P(x0 + s * .05, c + .05, L[i]), P(x0 + s * .05, c + 2.0, L[i]))
            b = 1.02 if i % 2 else 3.07; d = (u[0] * s, u[1] * s); f = P(-s * h, b, L[i - 1]); places.setdefault(i, []).append([r4(f[0] - d[1] * .95), r4(f[1]), r4(f[2] + d[0] * .95), r4(math.atan2(-d[1], d[0]))])
        if stair: [post.line(P(s * (e - .15), 3.9, C), P(s * (e - .15), 3.9, L[max(i for i in range(1, last + 1) if (i % 2) == (s > 0))] - .1)) for s in (1, -1)]; [post.line(P(s * (h + .15), 3.9, C), P(s * (h + .15), 3.9, L[max(i for i in range(1, last + 1) if (i % 2) == (s > 0))] - .1)) for s in (1, -1)]
    for i, a in places.items(): S.add("steps", f"stairs to concourse {i + 1}", tread(n, RISE / n, run, 1.9), "the open stairs in the nest's wall" if i == 1 else None, a)
    for z in (1, -1): fence(*[at3(p, L[5]) for p in (E(49, z * 5 * W), R(GAL - .0005, z * 5 * W))]); fence(*[at3((-p[0], p[1]), L[5]) for p in (E(49, z * 5 * W), R(GAL - .0005, z * 5 * W))])
    S.put("floor", "stairs' landings", land, walked=True); S.put("steel", "stairs' posts", post); S.put("steel dark", "railings", rail); S.put("steel dark", "railings' posts", thin)


def edge(a, t):
    """a point of the nest's wall over the ray a: t 0 the foot, 1 where the roof begins; with the way it looks"""
    x, z = R(.95, a); top = ROOF(x, z); n = (math.cos(a) / A, math.sin(a) / B); k = math.hypot(*n); n = (n[0] / k, n[1] / k)
    if t < .8: f = t / .8; return at3(R(.932 + .068 * f, a), C + (top - 7 - C) * f), (n[0], -.17, n[1])
    f = (t - .8) / .2 * PI / 2; return at3(R(.95 + .05 * math.cos(f), a), top - 7 + 7 * math.sin(f)), (n[0] * math.cos(f), math.sin(f), n[1] * math.cos(f))


def line(foot, a, b=None, foot2=None):
    """a member: up the wall from `foot`, over the shoulder at a, straight across the roof to b and down again"""
    T = [-.03, .2, .4, .6, .8, .85, .9, .95, 1]; P = [edge(foot + (a - foot) * t, t) for t in T]
    if b is None: return P
    p, q = R(.95, a), R(.95, b); M = [(p[0] + (q[0] - p[0]) * i / 10, p[1] + (q[1] - p[1]) * i / 10) for i in range(1, 10)]
    return P + [(at3(m, ROOF(*m)), (0, 1, 0)) for m in M] + [edge(foot2 + (b - foot2) * t, t) for t in reversed(T)]


def box(m, P, w=1.2, sink=0):
    """a welded box along the points, a face always flush with the nest's skin"""
    K = []
    for i, (p, n) in enumerate(P):
        a, b = P[max(0, i - 1)][0], P[min(len(P) - 1, i + 1)][0]; d = [b[c] - a[c] for c in range(3)]; s = (d[1] * n[2] - d[2] * n[1], d[2] * n[0] - d[0] * n[2], d[0] * n[1] - d[1] * n[0]); k = math.hypot(*s); s = [c / k for c in s]; l = math.hypot(*n)
        K.append([tuple(p[c] + s[c] * x * w / 2 + n[c] / l * y for c in range(3)) for x, y in ((-1, -w - sink), (1, -w - sink), (1, -sink), (-1, -sink))])
    m.rings(K)


def clear(a, b):
    p, q = R(.95, a), R(.95, b); return all(math.hypot((p[0] + (q[0] - p[0]) * i / 24) / (OA + 1), (p[1] + (q[1] - p[1]) * i / 24) / (OB + 1)) >= 1 for i in range(25))


def nest():
    U = PI / 12; th = [U * (i + .5) for i in range(24)]; top = lambda i, s: U * (i + .5 + s * .36); foot = lambda i, s: U * (i + .5 + s * .03); lines = set()
    for i in range(24):
        for s in (1, -1): k = max(k for k in range(3, 12) if clear(top(i, s), top(i + s * k, -s))); lines.add((i, (i + k) % 24) if s > 0 else ((i - k) % 24, i))
    main, sec, low, web, done = M3(), M3(), Bars(.8), Bars(.4), set()
    for i, j in sorted(lines):
        k = j if j > i else j + 24; P = line(foot(i, 1), top(i, 1), top(k, -1), foot(k, -1)); a = 8 * ((i, 1) in done); b = len(P) - 8 * ((j, -1) in done); done |= {(i, 1), (j, -1)}; box(main, P[a:b])
        p, q = R(.94, top(i, 1)), R(.94, top(k, -1)); n = 14; M = [(p[0] + (q[0] - p[0]) * v / n, p[1] + (q[1] - p[1]) * v / n) for v in range(n + 1)]; low.line(*[at3(m, ROOF(*m) - 11.6) for m in M])
        for v, m in enumerate(M): web.line(at3(m, ROOF(*m) - 11.6), at3(m, ROOF(*m) - 1)); v < n and web.line(*[at3(c, ROOF(*c) - y) for c, y in ((m, 11.6 if v % 2 else 1), (M[v + 1], 1 if v % 2 else 11.6))])
    up, strut = Bars(1.1, caps=True), Bars(.7)
    for i, a in enumerate(th):
        p = R(.924, a); t = ROOF(*p) - 1; up.line(at3(p, C - .2), at3(p, t))
        for s in (1, -1):
            for f in (.3, .5, .7): e = edge(foot(i, s) + (top(i, s) - foot(i, s)) * f, f)[0]; strut.line(at3(p, e[1] - 3), e)
    S.put("steel", "truss columns and main girders", main, about="24 columns, whose legs run on over the shoulder as the roof's girders, tangents to the opening: each member a box 1.2 m square"); S.put("steel", "columns' inner legs", up); S.put("steel", "columns' struts", strut)
    Z = random.Random(11); n = 0
    while n < 46:
        a = (n + Z.uniform(-.4, .4)) * 2 * PI / 46; s = Z.choice((1, -1)); span = Z.uniform(.5, 2.7); b = a + s * span
        if not clear(a, b): continue
        k = .12 + .16 * (1 - abs(span - 1.2) / 1.6); box(sec, line(a - s * k * Z.uniform(.6, 1.3), a, b, b + s * k * Z.uniform(.6, 1.3)), 1.1, .06); n += 1
    for i in range(44):      # (those that cross the wall flat and run out on the roof)
        a = (i + Z.uniform(-.3, .3)) * 2 * PI / 44; s = (1, -1)[i % 2]; P = line(a - s * Z.uniform(.2, .42), a); (x, _, z), b = P[-1][0], R(.95, a + s * 1.0); k = Z.uniform(16, 34) / math.dist((x, z), b); box(sec, P + [(at3(m, ROOF(*m)), (0, 1, 0)) for f in (.5, 1) for m in [(x + (b[0] - x) * k * f, z + (b[1] - z) * k * f)]], 1.0, .12)
    S.put("steel", "secondary members", sec, about="the lines between, at all angles, that make the nest"); ring = M3(); box(ring, [(at3((OA * math.cos(a), OB * math.sin(a)), ROOF(OA * math.cos(a), OB * math.sin(a))), (0, 1, 0)) for a in (PI * i / 36 for i in range(73))]); S.put("steel", "opening's ring", ring)
    O = lambda a, f, y: (lambda x, z: (x, ROOF(x, z) - y, z))(*[(1 - f) * o * g + f * h for o, g, h in zip((OA, OB), (math.cos(a), math.sin(a)), R(.945, a))]); M = [PI * i / 36 for i in range(73)]
    for a in M[:-1:3]: web.line(O(a, 0, 1), O(a, 0, 11.6))
    low.line(*[O(a, 0, 11.6) for a in M]); S.put("steel", "roof trusses' lower chords", low); S.put("steel", "roof trusses' webs", web); film, lining = Sheet(), Sheet()
    for a, b in zip(M, M[1:]):
        for i in range(7): f, g = i / 7, (i + 1) / 7; film.quad(O(a, f, .8), O(b, f, .8), O(b, g, .8), O(a, g, .8)); lining.quad(O(a, f, 12.05), O(b, f, 12.05), O(b, g, 12.05), O(a, g, 12.05))
    S.put("film", "roof's film", film, about="the transparent ETFE film stretched between the girders"); S.put("lining", "acoustic lining", lining, about="the white membrane under the trusses")
    lamp = M3().block(-.5, .5, -.25, .25, -.75, -.3); S.put("lamp", "floodlights", lamp, [SITE.place(p[0], p[1], p[2], -a) for a in (PI * i / 36 for i in range(72)) for p in [O(a, .02, 11.7)]])
    sc, pic, rod = M3(), M3(), Bars(.25)
    for s in (1, -1): y = ROOF(0, 106) - 12; sc.block(-13, 13, *sorted((s * 105.6, s * 106.6)), y - 10.5, y - 1); pic.block(-12.6, 12.6, *sorted((s * 105.5, s * 105.6)), y - 10.1, y - 1.4); [rod.line((x, y - 1.1, s * 106.1), (x, ROOF(x, 106.1) - 11.6, s * 106.1)) for x in (-10, 0, 10)]
    S.put("steel dark", "screens", sc); S.put("screen", "screens' pictures", pic); S.put("steel dark", "screens' hangers", rod); pad = M3().lathe([(2.3, -.1), (2.3, .25), (2.0, .4)], 8); S.put("concrete", "columns' footings", pad, [SITE.place(R(.93, a)[0], C, R(.93, a)[1]) for a in th])


def ground():
    """the field, the track, the pitch; the plinth round it all"""
    S.put("apron", "field's ground", slab([E(.1, j * W) for j in range(N)], -.3, 0), walked=True); oval = lambda r, n=24: [(r * math.cos(PI * i / n), 42.195 + r * math.sin(PI * i / n)) for i in range(n + 1)] + [(-r * math.cos(PI * i / n), -42.195 - r * math.sin(PI * i / n)) for i in range(n + 1)]
    S.put("track", "running track", slab(oval(47.48), -.05, .03, [oval(36.5)[::-1]]), walked=True, about="the running track of 400 m, nine lanes"); S.put("grass", "pitch", slab(oval(36.48), -.05, .04), walked=True); w = Sheet()
    def trace(P, t=.06, y=.05, close=False):
        P = P + P[:1] if close else P
        for a, b in zip(P, P[1:]): k = math.dist(a, b); n = (-(b[1] - a[1]) / k * t / 2, (b[0] - a[0]) / k * t / 2); w.poly([(a[0] - n[0], y, a[1] - n[1]), (b[0] - n[0], y, b[1] - n[1]), (b[0] + n[0], y, b[1] + n[1]), (a[0] + n[0], y, a[1] + n[1])], (0, 1, 0))
    for i in range(10): trace(oval(36.58 + 1.2 * i), close=True)
    X, Z = 34, 52.5; trace([(-X, -Z), (X, -Z), (X, Z), (-X, Z)], .12, .06, True); trace([(-X, 0), (X, 0)], .12, .062); circ = lambda cx, cz, r, a, b, n=32: [(cx + r * math.cos(a + (b - a) * i / n), cz + r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]; trace(circ(0, 0, 9.15, 0, 2 * PI), .12, .064); goal, net = Bars(.12), Bars(.03)
    for s in (1, -1):
        trace([(-20.16, s * Z), (-20.16, s * 36), (20.16, s * 36), (20.16, s * Z)], .12, .066); trace([(-9.16, s * Z), (-9.16, s * 47), (9.16, s * 47), (9.16, s * Z)], .12, .068); a = math.acos(5.5 / 9.15); trace(circ(0, s * 41.5, 9.15, -s * PI / 2 - a, -s * PI / 2 + a, 12), .12, .07); trace(circ(0, s * 41.5, .15, 0, 2 * PI, 8), .12, .07)
        g = lambda x, y, d: (x, y, s * (Z + d)); goal.line(g(-3.66, .04, 0), g(-3.66, 2.5, 0), g(3.66, 2.5, 0), g(3.66, .04, 0)); [net.line(g(x, 2.5, 0), g(x, 2.5, .9), g(x, .04, 2)) for x in [-3.66 + 7.32 * i / 24 for i in range(25)]]; [net.line(g(-3.66, y, d), g(3.66, y, d)) for y, d in [(2.5 - 2.4 * i / 8, .9 + 1.1 * i / 8) for i in range(9)]]
    S.put("line", "lines", w); S.put("line", "goals", goal); S.put("net", "goals' nets", net)
    conc, slope = M3(), {"lawn": Sheet(), "paving": Sheet()}; P = [[E(16.6, j * W) for j in range(N)], [R(1.005, j * W) for j in range(N)]]; S.put("paving", "main concourse", slab(P[1], C - .5, C, [P[0][::-1]]), walked=True, about="the concourse on its plinth, open on every side: in between the columns and down to the lower tier")
    for j in range(N):
        a, b, c, d = R(1.005, j * W), R(1.005, (j + 1) * W), R(1.25, (j + 1) * W), R(1.25, j * W); m = slope["paving" if j % 5 in (2, 3) else "lawn"]; m.poly([at3(a, C), at3(b, C), at3(c, 0), at3(d, 0)], (0, 1, 0)); m.poly([at3(a, C), at3(b, C), at3(b, C - .5), at3(a, C - .5)], (-a[0], 0, -a[1]))
    for r, m in slope.items(): S.put(r, f"plinth's {r}", m, walked=True)
    S.put("paving", "forecourt", slab([R(1.29, j * W) for j in range(N)], -.3, .02, [[R(1.235, j * W) for j in range(N)][::-1]]), walked=True)


dice = random.Random(8); SEAT = [{"shape": "rect", "w": .44, "h": .86, "fill": 1 + min(4, int(5 * dice.random())), "at": [r4(-3.75 + .5 * i), r4(-1.35 + .9 * k)]} for i in range(16) for k in range(4)]
SEATS = lambda n: {"pattern": "materials/stadium seats", "palette": ["#3a2a2a"] + ["#eceae4" if i < n else ("#b3202a", "#a81c26")[i % 2] for i in range(5)]}
PLAIN = {"steel": ("#c3c6c6", "#b2b6b6"), "steel dark": ("#565b5e", "#484d50"), "concrete": ("#bdbab3", "#aeaba4"), "steps": ("#a9a7a1", "#98968f"), "red": ("#b0222a", "#9a1c24"), "line": ("#f4f4f0", "#e6e6e2"), "net": ("#e8e8e6", "#d8d8d6"), "lamp": ("#fbf8ea", "#f0ecd8"), "screen": ("#1b2733", "#223448"), "apron": ("#a5473a", "#984035"), "track": ("#b24a38", "#a54232")}
CLEAR = lambda o, *c: {"pattern": "materials/paint", "palette": list(c), "opacity": o, "moss": False}
PAINT = {**PLAIN, **{f"seats {i + 1}": SEATS(i) for i in range(5)}, "floor": {"pattern": "floors/flagstones", "palette": ["#8b8d8d", "#818383", "#959797", "#6f7171"]}, "paving": {"pattern": "floors/flagstones", "palette": ["#a3a29e", "#97968f", "#aeada8", "#85847e"]}, "grass": {"pattern": "materials/grass", "palette": "lawn"}, "lawn": {"pattern": "materials/grass", "palette": "lawn"},
         "film": CLEAR(.3, "#c9d3d6", "#bcc8cc", "#d6dee0", "#aebbc0"), "lining": CLEAR(.82, "#eceeec", "#e2e5e3", "#f4f5f4", "#d9dddb")}
ABOUT = ("THE BIRD'S NEST, the National Stadium in Beijing, built 2003-08 for the Olympic games: a red bowl of stands standing free inside a saddle of crossing steel boxes, where the girders that carry the roof and the lines laid between them cannot be told apart. 24 columns, 42,000 tonnes of steel, "
         "332 m long. In at any side up the plinth and between the columns, down the lower tier to the track and the pitch, up the open stairs to the concourses and the upper tier. Measures and what is estimated: code/tools/archgen/birds_nest.py")

if __name__ == "__main__":
    add_patterns("materials", {"stadium seats": {"size": [8.0, 3.6], "res": 1024, "palette": ["#3a2a2a", "#b3202a", "#a81c26", "#b3202a", "#eceae4", "#eceae4"], "ground": 0, "_about": "rows of tip-up seats half a metre wide, each thrown by chance into one of five slots: a palette says how many of the five are red and how many white (slots: the gap, five lots of seats; code/tools/archgen/birds_nest.py)", "layers": SEAT}})
    S.first("plinth's", "main concourse", "columns' footings", "columns' inner legs", "truss columns and main girders", "columns' struts", "secondary members", "roof's film", "opening's ring", "roof trusses'", "acoustic lining"); S.after("screens' hangers", "screens", "screens' pictures")
    ground(); bowl(); galleries(); stairs(); nest()
    S.write(ABOUT, PAINT, PLAIN["concrete"], look={"style": "modern"}, era="2003-08", region="China", railing={"type": "iron"}, signature=["truss columns and main girders", "secondary members", "bowl"])
