#!/usr/bin/env python3
"""CASA MILA, LA PEDRERA, Passeig de Gracia 92, Barcelona (Antoni Gaudi with Josep Maria Jujol's ironwork, 1906-12).   python3 code/tools/archgen/casa_mila.py

THE FRAME: +x EAST, +z SOUTH (the streets' corner), y 0 the pavement. Plan from the map: outline and both courts ((c) OpenStreetMap contributors, ODbL).
KNOWN: a block's corner of some 1,700 m2 built over; a front of stone that carries only itself, waving from end to end; two gates, two courts, the round one and the oval one; ground floor, mezzanine, noble floor, four upper floors, a loft on
catenary arches of brick, and the roof, which rises and falls as the arches under it do and is walked by steps; on it six stair heads with four-armed crosses, two ventilation towers and the chimneys in their helmets; balconies of scrap
iron bent into weed.
ESTIMATED: the storeys' heights (they stand in L), which window stands where in the wave, the roof's steps, the chimneys' places. SIMPLIFIED: the flats are rooms round a passage at each court; two common stairs stand in the rooms behind (the real
ones are three, with two lifts); an open stair climbs in each court to the mezzanine (the real one, in the round court, goes to the noble floor).
NOT BUILT: the basement (the first car park of the town), the flats' plaster ceilings, the neighbours."""
import math, random
from aachen_kit import PI, SITE, M3, Buf, Walls, circle, facing, r4, slab, tube
from kit import Doc
from osmplan import Site as Osm
from pena_kit import area, offset
from rooms import House
from stage import Bars, Sheet, Stage, panel, tread

S = Stage("casa-mila", "Casa Milà"); W = Walls(S)
RISE = .175; FL = [11, 9, 11, 9, 9, 9, 9]; L = [.15]                     # the steps of each storey's two flights
for n in FL: L.append(r4(L[-1] + 2 * n * RISE))                          # the floors: ground, mezzanine, noble, first to fourth, loft
NB, NU, NV, NR = 21, 8, 10, 20                                            # the front's bays, a panel's cells, the courts' sides
DEEP = .75                                                               # from the front's mean line to the rooms


def plan():
    """the outline as (front's points evenly spaced and smoothed, back's points), the two courts as rings"""
    a, *holes = [r[:-1] if r[0] == r[-1] else r for r in Osm("casa-mila", origin=(41.39540, 2.16192), yaw=0).find(building="public")[0].rings]
    near = lambda p: min(range(len(a)), key=lambda i: math.dist(a[i], p)); i, j = near((27.3, -4.1)), near((-35.8, 9.6)); F = a[i:j + 1] if i < j else a[i:] + a[:j + 1]; K = a[j:] + a[:i + 1] if i < j else a[j:i + 1]
    D = [0]; [D.append(D[-1] + math.dist(p, q)) for p, q in zip(F, F[1:])]; T = D[-1]
    def at(s):
        s = min(max(s, 0), T); k = max(0, min(len(D) - 2, next((i for i, d in enumerate(D) if d >= s), len(D) - 1) - 1)); t = (s - D[k]) / (D[k + 1] - D[k] or 1); return [F[k][c] + (F[k + 1][c] - F[k][c]) * t for c in (0, 1)]
    def soft(s, g=3.0): w = [(math.exp(-(e / 2) ** 2), at(s + e * g / 2)) for e in range(-4, 5)]; m = sum(x for x, _ in w); return tuple(sum(x * p[c] for x, p in w) / m for c in (0, 1))
    n = NB * NU * 2; P = [soft(T * i / n) for i in range(n + 1)]; E = [0]; [E.append(E[-1] + math.dist(p, q)) for p, q in zip(P, P[1:])]; Q = []      # (evenly again, after the smoothing)
    for i in range(NB * NU + 1): s = E[-1] * i / (NB * NU); k = max(1, next((j for j, e in enumerate(E) if e >= s - 1e-9), n)); t = (s - E[k - 1]) / (E[k] - E[k - 1]); Q.append(tuple(P[k - 1][c] + (P[k][c] - P[k - 1][c]) * t for c in (0, 1)))
    back = [Q[-1]] + [K[k] for k in range(1, len(K) - 1) if math.dist(K[k], K[k - 1]) > .5] + [Q[0]]; keep = [back[0]]
    for p, q in zip(back[1:], back[2:]):      # (only its real corners)
        o = keep[-1]; c = abs((p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])) / (math.dist(o, q) or 1)
        if c > .25 and math.dist(o, p) > 1.2 and math.dist(p, back[-1]) > 2 and math.dist(p, back[0]) > 2: keep.append(p)
    return Q, keep + [back[-1]], [court(h) for h in holes]


def court(h):
    """a court as a ring of NR corners about its middle, and wider rings round it"""
    c = tuple(sum(p[k] for p in h) / len(h) for k in (0, 1)); R = []
    for i in range(NR):
        a = 2 * PI * i / NR; d = (math.cos(a), math.sin(a)); best = 0
        for p, q in zip(h, h[1:] + h[:1]):
            e = (q[0] - p[0], q[1] - p[1]); k = d[0] * e[1] - d[1] * e[0]
            if abs(k) > 1e-9: w = (p[0] - c[0], p[1] - c[1]); t = (w[0] * e[1] - w[1] * e[0]) / k; u = (w[0] * d[1] - w[1] * d[0]) / k; best = max(best, t) if -1e-6 <= u <= 1 + 1e-6 else best
        R.append(best)
    R = [(R[i - 1] + 2 * R[i] + R[(i + 1) % NR]) / 4 for i in range(NR)]; P = [(c[0] + r * math.cos(2 * PI * i / NR), c[1] + r * math.sin(2 * PI * i / NR)) for i, r in enumerate(R)]
    return c, P


F, BACK, COURTS = plan(); NF = len(F); CW, PW = .35, 2.05               # the courts' wall, its passage's far side
RINGS = [{e: offset(P, e) for e in (0, .2, CW, PW, PW + .1)} for _, P in COURTS]
NORM = []
for i in range(NF): a, b = F[max(0, i - 1)], F[min(NF - 1, i + 1)]; k = math.dist(a, b); n = ((b[1] - a[1]) / k, -(b[0] - a[0]) / k); NORM.append(n)
if sum((F[NF // 2][c] - COURTS[0][0][c]) * NORM[NF // 2][c] for c in (0, 1)) < 0: NORM = [(-x, -z) for x, z in NORM]
OUT = F + BACK[1:-1]; INN = offset(OUT, -.65)                            # the whole outline; the line the rooms are cut from
ROOF = {}


def cells():
    """the house cut into rooms: a wall from each of some points of the outline to the nearest corner of a court's passage"""
    P = [(i * NU, INN[i * NU]) for i in (3, 5, 8, 10, 13, 16, 18)]; n = len(OUT); K = INN[NF - 1:] + INN[:1]; D = [0]; [D.append(D[-1] + math.dist(a, b)) for a, b in zip(K, K[1:])]; cuts = []
    for f in (.03, .2, .36, .5, .66, .83, .97): s = D[-1] * f; k = max(i for i, d in enumerate(D[:-1]) if d <= s); t = (s - D[k]) / (D[k + 1] - D[k]); cuts.append((NF - 1 + k + t, tuple(K[k][c] + (K[k + 1][c] - K[k][c]) * t for c in (0, 1))))
    X = []
    for s, p in P + cuts: m, c, v = min((math.dist(p, q), c, v) for c, R in enumerate(RINGS) for v, q in enumerate(R[PW + .1])); X.append((s, p, c, v))
    for k in range(1, len(X) - 1):      # (a room two sides of the ring wide at least, for its door)
        s, p, c, v = X[k]
        if X[k - 1][2:] == (c, (v - 1) % NR) and X[k + 1][2:] != (c, (v + 1) % NR): X[k] = (s, p, c, (v + 1) % NR)
    return X


def polys(r, lines):
    """each room's outline, its edges told: F the front, B the back, S a side, R the ring; r: how far from the court"""
    A, n = [], len(lines); turn = 1 if area(COURTS[0][1]) * area(OUT) > 0 else -1; bridge = min((math.dist(p, q), i, j) for i, p in enumerate(RINGS[0][PW + .1]) for j, q in enumerate(RINGS[1][PW + .1]))[1:]
    for k, (s, p, c, v) in enumerate(lines):
        s1, p1, c1, v1 = lines[(k + 1) % n]; s1 += len(OUT) if s1 <= s else 0; mid = [i for i in range(math.ceil(s + 1e-6), math.ceil(s1 - 1e-6))]; P = [p] + [INN[i % len(OUT)] for i in mid] + [p1]
        tag = ["F" if a % len(OUT) < NF - 1 - 1e-6 and a % len(OUT) >= -1e-6 and b - a <= 1 + 1e-6 and (a % len(OUT)) + (b - a) <= NF - 1 + 1e-6 else "B" for a, b in zip([s] + mid, mid + [s1])] + ["S"]
        def arc(c, a, b, turn=turn):      # (back along the ring from corner a to corner b)
            o = [a]
            while o[-1] != b: o.append((o[-1] - turn) % NR)
            return [RINGS[c][r][i] for i in o], [("R", c, min(x, y) if abs(x - y) == 1 else NR - 1) for x, y in zip(o, o[1:])]
        if c == c1: a, t = arc(c, v1, v); P += a; tag += t
        else: a, t = arc(c1, v1, bridge[c1]); P += a; tag += t + ["S"]; a, t = arc(c, bridge[c], v); P += a; tag += t
        A.append((P, tag + ["S"]))
    return A


LINES = cells(); ROOMS = polys(PW + .1, LINES); TOP = polys(0, LINES); M = len(ROOMS)
cent = lambda P: (lambda a: tuple(sum((p[c] + q[c]) * (p[0] * q[1] - q[0] * p[1]) for p, q in zip(P, P[1:] + P[:1])) / (6 * a) for c in (0, 1)))(area(P))
LV = [L[7] + 2.975 + RISE * k for k in (0, 4, 8, 5, 1, 4, 7, 3, 0, 3, 6, 9, 6, 3)][:M]      # the roof's height over each room
def level_at(s): s %= len(OUT); return LV[max((k for k in range(M) if LINES[k][0] <= s + 1e-6), default=M - 1)]
def brim(i): w = [(math.exp(-(e / 7) ** 2), level_at(min(max(i + e, 0), NF - 1))) for e in range(-16, 17)]; return sum(a * b for a, b in w) / sum(a for a, _ in w) + 1.35
BRIM = [brim(i) for i in range(NF)]


def wave(i, y):
    """how far the front stands out of its mean line: the long wave, turning as it rises, the lip at each floor, the great feet"""
    s = i / NU; w = .3 + .52 * math.sin(2 * PI * s / 3.1 + .17 * y) + .16 * math.sin(2 * PI * s / 1.9 - .31 * y + 1); k = max(k for k in range(8) if y >= L[k] - .2)
    if y < L[7] - .1:
        for q in L[2:8]: w += .42 * math.exp(-((y - q + .12) / .3) ** 2)
        w += max(0, 1 - y / L[2]) * .55 * math.cos(PI * s) ** 2 - .1 * math.exp(-((y - L[k] - 1.6) / .9) ** 2)
    else: f = (y - L[7]) / 3.5; w = w * (1 - .4 * f) - .15 - .55 * f + .42 * math.exp(-((y - L[7] + .12) / .3) ** 2)
    return max(-.5 if y > L[7] else -.22, w)


def skin(i, y): t = i - int(min(i, NF - 2)); k = int(min(i, NF - 2)); w = wave(i, y); return tuple(F[k][c] + (F[k + 1][c] - F[k][c]) * t + (NORM[k][c] + (NORM[k + 1][c] - NORM[k][c]) * t) * w for c in (0, 1))
def deep(i, e=DEEP): t = i - int(min(i, NF - 2)); k = int(min(i, NF - 2)); return tuple(F[k][c] + (F[k + 1][c] - F[k][c]) * t - (NORM[k][c] + (NORM[k + 1][c] - NORM[k][c]) * t) * e for c in (0, 1))
GATES = {4: 1, 12: 0}                                                    # the bays of the two gates
BALC = [(k, b) for k in range(2, 7) for b in range(NB) if b not in (0, 11, NB - 1) and ((b + k) % 2 == 0 if k == 2 else (b * 2 + k) % 5 in (0, 2) if k < 6 else (b + 1) % 4 == 0)]
at3 = lambda p, y: (p[0], y, p[1])


HIGH = [.55 * (c / NV * 2 - 1) - .45 * math.cos(PI * c / NV) for c in range(NV + 1)]      # (a panel's heights, closer together by the lips)


def front():
    """the stone front: bay by bay and storey by storey a panel that waves, its window cut with round corners"""
    out, rev, lin, loft, sill, glass, frame, doors = Buf(), Buf(), Buf(), Buf(), Buf(), Sheet(), Bars(.07, .09), Bars(.09)
    for b in range(NB):
        for k in range(8):
            i0, mid = b * NU, (b + .5) * NU; y0 = 0 if k == 0 else L[k]; top = (lambda i: BRIM[i]) if k == 7 else (lambda i, k=k: L[k + 1]); wide = math.dist(F[i0], F[i0 + NU]) / NU      # (metres to a step of i)
            gate, balc = k == 0 and b in GATES, (k, b) in BALC; n = NORM[int(mid)]
            w, lo, hi = (3.0, L[0], 3.35) if gate else (2.8, .75, 3.25) if k == 0 else (2.2, L[1] + .7, L[1] + 2.4) if k == 1 else (.8, L[7] + .9, L[7] + 1.75) if k == 7 else (2.35, L[k] + (0 if balc else .55), L[k] + (2.95 if k == 2 else 2.45))
            rim = [(j, 0) for j in range(NU)] + [(NU, j) for j in range(NV)] + [(NU - j, NV) for j in range(NU)] + [(0, NV - j) for j in range(NV)]; hole, edge = [], []; flat = gate or balc
            for a, c in rim:
                u, v = a / NU * 2 - 1, HIGH[c]; p = 5; r = (abs(u) ** p + abs(v) ** p) ** (-1 / p); r = 1 if flat and v < .25 else r; hole.append((mid + u * r * w / 2 / wide, (lo + hi) / 2 + v * r * (hi - lo) / 2)); t = top(i0 + a); edge.append((i0 + a, y0 + (t - y0) * (v + 1) / 2))
            ring = lambda f: [(e[0] + (h[0] - e[0]) * f, e[1] + (h[1] - e[1]) * f) for e, h in zip(edge, hole)]; R = [[at3(skin(i, y), y) for i, y in ring(f)] for f in (0, .22, .5, 1)]; N = (n[0], 0, n[1]); I = (-n[0], 0, -n[1]); z = len(rim)
            inn = [[at3(deep(i), y if k < 7 else min(y, level_at(min(i, NF - 1.5)) - .1)) for i, y in ring(f)] for f in (0, 1)]; buf = loft if k == 7 else out
            for j in range(z):
                q = (j + 1) % z; [buf.poly([A[j], A[q], B[q], B[j]], N) for A, B in zip(R, R[1:])]; lin.poly([inn[0][j], inn[0][q], inn[1][q], inn[1][j]], I); u = ((hole[j][0] + hole[q][0]) / 2 - mid) * wide, (hole[j][1] + hole[q][1]) / 2 - (lo + hi) / 2; x = (n[1], -n[0]) if (F[i0 + NU][0] - F[i0][0]) * n[1] - (F[i0 + NU][1] - F[i0][1]) * n[0] > 0 else (-n[1], n[0])
                (sill if flat and j < NU else buf).poly([R[2][j], R[2][q], inn[1][q], inn[1][j]], (0, 1, 0) if flat and j < NU else (-x[0] * u[0], -u[1], -x[1] * u[0]))
            o = .38; P = [at3(deep(i, o), y) for i, y in hole]; frame.line(*P, P[0]); g = lambda u, y: at3(deep(mid + u / wide, o), y); dw, dh = (2.3, 2.75) if gate else (1.1, 2.1)
            if flat:
                S.door(*g(0, lo), facing(n), dw, dh); inside = [(u * wide - mid * wide, y) for u, y in hole]; up = [p for p in inside if p[1] > lo + .01] + []; h = dw / 2; X = [(-w / 2, lo)] + [p for p in reversed(inside) if p[0] < -h and p[1] > lo + .01] ; Z = [(w / 2, lo)] + [p for p in inside if p[0] > h and p[1] > lo + .01]; head = sorted(p for p in inside if p[1] > (lo + hi) / 2)
                roof = lambda u: next((a[1] + (c[1] - a[1]) * (u - a[0]) / (c[0] - a[0]) for a, c in zip(head, head[1:]) if a[0] <= u <= c[0] and c[0] > a[0]), hi)
                for s in (-1, 1): us = [h + (w / 2 - h) * t for t in (0, .5, .85, 1)]; [glass.poly([g(s * p, lo), g(s * q, lo), g(s * q, roof(s * q)), g(s * p, roof(s * p))]) for p, q in zip(us, us[1:])]; doors.line(g(s * h, lo), g(s * h, roof(s * h)))
                glass.poly([g(-h, lo + dh), g(h, lo + dh), g(h, roof(h)), g(0, roof(0)), g(-h, roof(-h))]); doors.line(g(-h, lo + dh), g(h, lo + dh))
            else: glass.poly(P); frame.line(g(0, lo), g(0, hi)); k in (1, 7) or frame.line(g(-w / 2, hi - .65), g(w / 2, hi - .65))
    for i in range(NF - 1):      # (the brim: over the top to the roof behind)
        a, b = at3(skin(i, BRIM[i]), BRIM[i]), at3(skin(i + 1, BRIM[i + 1]), BRIM[i + 1]); c, d = at3(deep(i, .95), BRIM[i] - .05), at3(deep(i + 1, .95), BRIM[i + 1] - .05); loft.poly([a, b, d, c], (0, 1, 0)); y = level_at(i + .5) - .05; loft.poly([c, d, (d[0], y, d[2]), (c[0], y, c[2])], (-NORM[i][0], 0, -NORM[i][1]))
    S.put("stone", "front", out, about="the front of Garraf and Vilafranca stone, a cliff worked by chisel on the spot"); S.put("loft white", "loft's front", loft, about="the loft's front, set back, faced in white"); S.put("room wall", "front's inside", lin); S.put("threshold", "front's thresholds", sill, walked=True); S.put("glass", "front's panes", glass); S.put("joinery", "front's sashes", frame); S.put("joinery", "front's door posts", doors)


def balconies():
    """slabs of stone and the iron weed: three pieces of scrap work, set round"""
    def shape(t, e=0): x = -1.75 + 3.5 * t; return (x * (1 + e * .3), (1.0 + e) * (1 - abs(2 * t - 1) ** 4) ** .5 * (1 + .12 * math.sin(5 * t)))
    P = [(-1.75, -.55)] + [shape(i / 12) for i in range(13)] + [(1.75, -.55)]; slabs, iron = Buf(), []; slabs = slab(P, -.3, -.02)
    for v in range(3):
        R = random.Random(v); m = Sheet(); edge = lambda t, y, out=0: (lambda p: (p[0], y, p[1] - .06 + out))(shape(t))
        for y, w in ((1.04, .09), (.06, .07)): [m.strip(edge(i / 16, y), edge((i + 1) / 16, y), w, (0, .4, 1)) for i in range(16)]
        for i in range(30):      # (ribbons that wander up, twist and hang over)
            t, y, d = R.random(), .02, R.uniform(-.5, .5); Q = []
            for s in range(7): Q.append(edge(min(.995, max(.005, t)), y, .05 * math.sin(3 * s + i) + (.0 if y < .9 else .1))); t += d * .09 + R.uniform(-.03, .03); y += R.uniform(.1, .24) if y < 1.05 else -.1; d = d * .7 + R.uniform(-.5, .5)
            [m.strip(a, b, R.uniform(.05, .13), (.5 * math.sin(s + i), .3, 1)) for s, (a, b) in enumerate(zip(Q, Q[1:]))]
        for i in range(26):      # (leaves and crumpled plates)
            t, y, r, f = R.uniform(.03, .97), R.uniform(.12, 1.05), R.uniform(.07, .17), R.uniform(0, 3); c = edge(t, y, .03); m.poly([(c[0] + r * math.cos(a + f) * (1 + .4 * (j % 2)), c[1] + r * math.sin(a + f), c[2] + .05 * math.sin(2 * a + i)) for j, a in enumerate(2 * PI * j / 6 for j in range(6))])
        iron.append(m)
    at = []
    for k, b in BALC: i = (b + .5) * NU; p = skin(i, L[k]); n = NORM[int(i)]; at.append(SITE.place(p[0], L[k], p[1], facing(n)))
    S.put("stone", "balconies", slabs, at, walked=True, cantilever=True); [S.put("iron", f"balconies' iron {v + 1}", m, at[v::3], about="Jujol's railings: scrap sheet, chain and bar bent cold into sea weed, no two alike (here three)" if v == 0 else None) for v, m in enumerate(iron)]


def houses():
    """floors, the courts' walls and passages, the rooms, the back"""
    for k in range(8):
        y, up = L[k], L[k + 1] - .3 if k < 7 else None; holes = [R[.2] for R in RINGS] + ([stair_hole(s) for s in STAIRS] if k else []); S.put("loft floor" if k == 7 else "hall floor" if k < 2 else "room floor", ["ground floor", "mezzanine", "noble floor", "first floor", "second floor", "third floor", "fourth floor", "loft's floor"][k], slab(offset(OUT, -.5), y - (.3 if k else .2), y, holes), walked=True)
        if k == 7: break
        for c, R in enumerate(RINGS): W.ring(R[CW], y, up, "room wall"); W.ring(R[PW], y, up, "room wall", out=False)
        for P, tag in ROOMS: W.ring(offset(P, -.1), y, up, "noble wall" if k == 2 else "room wall", out=False, skip=[i for i, t in enumerate(tag) if t == "F"])
        for P, tag in ROOMS:      # (a way from the passage into each room; to the gates' halls a wide one)
            r = [t for t in tag if t[0] == "R"]; c, i = max(r, key=lambda t: math.dist(RINGS[t[1]][PW][t[2]], RINGS[t[1]][PW][(t[2] + 1) % NR]) - .1 * abs(r.index(t) - len(r) // 2) - (t in (r[0], r[-1]) and len(r) > 2))[1:]; (p, q) = (RINGS[c][PW][i], RINGS[c][PW][(i + 1) % NR]); w = math.dist(p, q); d = (q[1] - p[1], p[0] - q[0]); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); W.op(m, outward(m, d, COURTS[c][0]), min(1.5, w - .4), y, y + 2.3, "semi", reach=(.6, .6), role="joinery", floor=y)
        for c, (o, P) in enumerate(COURTS):      # (the courts' windows, wider the lower they are; on the ground ways in)
            for i in range(NR):
                p, q = RINGS[c][.2][i], RINGS[c][.2][(i + 1) % NR]; w = math.dist(p, q); m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d = outward(m, (q[1] - p[1], p[0] - q[0]), o); d = (-d[0], -d[1]); way = (k == 0 and i % 5 == 0) or (k == 1 and i == LAND[c])
                if k == 1 and not way and under_stair(c, i): continue
                if k == 0 and not way and under_stair(c, i): continue
                W.op(m, d, min(1.25 if way else 1.15, w - .4), y + (0 if way else .7), y + (2.0 if way else 1.9 if k < 2 else 2.1), "semi" if way or k < 3 else "seg", reach=(.5, .5), role="joinery", floor=y if way else -9, dress=[] if way else [pane])
    for c, (o, P) in enumerate(COURTS): W.ring(P, 0, L[7], "court high", out=False, bands=[(L[1] + 1.4, "court low"), (L[3], "court mid")]); S.put("court floor", f"court {c + 1}'s floor", slab(P, -.15, .15 - .02), walked=True)
    for c in (0, 1):
        for i in range(NR): y = next(LV[k] for k, (P, tag) in enumerate(TOP) if ("R", c, i) in tag); R = RINGS[c]; a, b = i, (i + 1) % NR; f = lambda e, s: W.faces.append((R[e][a], R[e][b], (lambda m, d: (s * d[0], s * d[1]))(0, outward(R[0][a], (R[0][b][1] - R[0][a][1], R[0][a][0] - R[0][b][0]), COURTS[c][0])), L[7], y - .33, "court high" if s < 0 else "brick", (), [])); f(0, -1); f(CW, 1)
    K = [(a, b) for a, b in zip(BACK, BACK[1:])]; sg = 1 if area(OUT) > 0 else -1; w = M3()
    for a, b in K:
        d = math.dist(a, b); n = (sg * (b[1] - a[1]) / d, -sg * (b[0] - a[0]) / d); W.faces.append((a, b, n, 0, L[7] + .2, "party wall", (), []))
        if (a[0] + b[0]) / 2 > -12 and (a[0] + b[0]) / 2 < 4 and d > 3.4:      # (towards the block's garden: windows)
            m = max(1, int(d // 3.3))
            for k in range(7):
                for j in range(m): t = (j + .5) / m; p = (a[0] + (b[0] - a[0]) * t - n[0] * .3, a[1] + (b[1] - a[1]) * t - n[1] * .3); clearof(p, 1.1) and W.op(p, n, 1.1, L[k] + .8, L[k] + 2.2, "seg", reach=(.6, .6), role="joinery", floor=-9, dress=[pane])
    for k, (P, tag) in enumerate(TOP):
        for i, t in enumerate(tag):
            if t != "B": continue
            p, q = P[i], P[(i + 1) % len(P)]; d = math.dist(p, q)
            if d < .05: continue
            n = (sg * (q[1] - p[1]) / d, -sg * (q[0] - p[0]) / d); e = .3; panel(w, (p[0] + n[0] * e, p[1] + n[1] * e), (q[0] + n[0] * e, q[1] + n[1] * e), L[7] - .1, LV[k] + 1.0, .66)
    S.put("party wall", "back walls of the loft and the roof", w)


def outward(m, d, c): s = 1 if d[0] * (m[0] - c[0]) + d[1] * (m[1] - c[1]) > 0 else -1; k = math.hypot(*d); return (s * d[0] / k, s * d[1] / k)
def clearof(p, r): return all(math.dist(p, x[1]) > r for x in LINES)
def pane(Y, o):
    u, t = o.w / 2 - .02, o.t0 + .18 if o.t1 - o.t0 > .3 else (o.t0 + o.t1) / 2; g = Sheet(); P = lambda u, y: at3(o.pt(u, t), y); g.poly([P(x, y) for x, y in o.line]); PANES.append(g); f = SASH; f.line(*[P(x * .97, y) for x, y in o.line], P(o.line[0][0] * .97, o.line[0][1])); f.line(P(0, o.sill), P(0, o.top))
PANES, SASH = [], Bars(.06, .07)

# ---- the stairs: two in the rooms behind, one in each court ------------------------------------------------------------
def behind():
    """for each court the widest room behind: where its stair starts and the way it climbs, out from the court"""
    A = []
    for c in (0, 1):
        best = None
        for P, tag in ROOMS:
            if "F" in tag or not all(t[1] == c for t in tag if t[0] == "R"): continue
            r = [t for t in tag if t[0] == "R"]; i = r[len(r) // 2][2]; R = RINGS[c][PW + .1]; m = tuple((R[i][k] + R[(i + 1) % NR][k]) / 2 for k in (0, 1)); g = cent(P); d = math.dist(m, g); f = ((g[0] - m[0]) / d, (g[1] - m[1]) / d); e = 1.35; best = max(best or (0,), (abs(area(P)), (m[0] + f[0] * e, m[1] + f[1] * e), f))
        A.append(best[1:])
    return A
SW, GAP, RUN, LAND_ = 1.1, .15, .27, 1.2
def stair_hole(s, e=0.0): (x, z), f = s; r = (-f[1], f[0]); h = SW + GAP / 2 + e; d = 11 * RUN + LAND_ + e; return [(x + r[0] * a + f[0] * b, z + r[1] * a + f[1] * b) for a, b in ((-h, 0), (h, 0), (h, d), (-h, d))]


def stairs():
    for c, (p, f) in enumerate(STAIRS):
        r = (-f[1], f[0]); q = (p[0] - r[0] * (SW + GAP) / 2, p[1] - r[1] * (SW + GAP) / 2); D = Doc(); House(D).shaft(f"stair {c + 1}", q, math.atan2(-f[1], f[0]), L[0], [n for n in FL for _ in (0, 1)], RISE, RUN, SW, GAP, LAND_, soffit=.18); (n, d), = D.parts.items(); S.role["steps"].append(n); S.parts.append((n, d, "a common stair, from the ground to the loft")); m = M3(); H = stair_hole((p, f), .08)
        for k in range(7): [panel(m, H[a], H[b], L[k], L[k + 1] - .3, .14) for a, b in ((1, 2), (2, 3), (3, 0))]
        [panel(m, H[a], H[b], L[7], L[7] + 1.05, .14) for a, b in ((1, 2), (2, 3), (3, 0))]; S.put("room wall", f"stair {c + 1}'s walls", m)
    for c, (o, P) in enumerate(COURTS):      # (22 steps along the court's wall, up to a door of the mezzanine)
        m, n = Sheet(), 22; rail, post = Bars(.05), Bars(.025); A = lambda t, e: along(c, t, e); T = STEP[c]; a1 = LAND[c] + .5; q = []
        for i in range(n + 1):
            t0, t1 = a1 - .32 - (n - i) * T, a1 - .32 - (n - i - 1) * T; y = L[0] + RISE * (i + 1); y = min(y, L[1]); lo = y - RISE - .2
            if i == n: t1 = a1 + .36
            a, b, d, e = A(t0, .06), A(t1, .06), A(t1, 1.5), A(t0, 1.5); m.quad(at3(a, y), at3(b, y), at3(d, y), at3(e, y)); m.quad(at3(a, y - RISE), at3(e, y - RISE), at3(e, y), at3(a, y)); m.quad(at3(a, lo), at3(b, lo + RISE * (i < n)), at3(d, lo + RISE * (i < n)), at3(e, lo)); m.quad(at3(e, lo), at3(d, lo + RISE * (i < n)), at3(d, y), at3(e, y)); k = A(t0 + T / 2, 1.44); q.append(at3(k, y)); post.line(at3(k, y), at3(k, y + .98))
            if i == n: k = A(t1 - .02, 1.44); q.append(at3(k, y)); m.quad(at3(b, lo), at3(d, lo), at3(d, y), at3(b, y)); z = A(t1 - .02, .1); q.append(at3(z, y));
        for h in (1.0, .55): rail.line(*[(p[0], p[1] + h, p[2]) for p in q])
        S.put("steps", f"court {c + 1}'s stair", m, walked=True, about="the open stair in the court, up along its wall to the mezzanine"); S.put("iron", f"court {c + 1}'s stair rail", rail); S.put("iron", f"court {c + 1}'s stair bars", post)


def along(c, t, e):
    """a point of court c's wall at t corners round, set e into the court"""
    P = COURTS[c][1]; i = math.floor(t); f = t - i; a, b = P[i % NR], P[(i + 1) % NR]; p = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f); o = COURTS[c][0]; d = math.dist(p, o); return (p[0] + (o[0] - p[0]) * e / d, p[1] + (o[1] - p[1]) * e / d)
STEP = [.34 / (sum(math.dist(p, q) for p, q in zip(P, P[1:] + P[:1])) / NR) for _, P in COURTS]; LAND = [13, 13]
def under_stair(c, i): a1 = LAND[c] + .5; return a1 - .32 - 23 * STEP[c] < i + 1 and i < a1 + .4
STAIRS = behind()


# ---- the loft and the roof ----------------------------------------------------------------------------------------------
def inside(p, P): return sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2 == 1
def gap(p, P): return min((lambda t: math.dist(p, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)))(min(1, max(0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (math.dist(a, b) ** 2 or 1)))) for a, b in zip(P, P[1:] + P[:1]))


def steps_between():
    """a flight where two stretches of the roof meet: (foot, way up, steps, lower level)"""
    A = []
    for k in range(M):
        lo, hi = sorted((LV[k - 1], LV[k])); n = round((hi - lo) / RISE)
        if not n: continue
        s, p, c, v = LINES[k]; q = RINGS[c][0][v]; low = cent(TOP[k - 1 if LV[k - 1] < LV[k] else k][0]); d = math.dist(p, q); x = (-(q[1] - p[1]) / d, (q[0] - p[0]) / d); m = ((p[0] * .55 + q[0] * .45), (p[1] * .55 + q[1] * .45)); g = 1 if (low[0] - m[0]) * x[0] + (low[1] - m[1]) * x[1] > 0 else -1; x = (x[0] * g, x[1] * g); A.append(((m[0] + x[0] * n * .3, m[1] + x[1] * n * .3), (-x[0], -x[1]), n, lo))
    return A


def heads(FLT):
    """the places of the stair heads, the ventilation towers and the chimneys: where the roof has room"""
    R = random.Random(1912); got = []
    def find(k, r, keep, room=.3):
        P = TOP[k][0]; xs, zs = [p[0] for p in P], [p[1] for p in P]; best = None
        for _ in range(1500):
            p = (R.uniform(min(xs), max(xs)), R.uniform(min(zs), max(zs)))
            if not inside(p, P) or gap(p, P) < r + room: continue
            if any(math.dist(p, q) < r + e + keep for q, e, *_ in got) or any(math.dist(p, (f[0] + d[0] * t, f[1] + d[1] * t)) < r + .95 for f, d, n, _ in FLT for t in (-.7, 0, n * .15, n * .3, n * .3 + .6)): continue
            if r > 1.5 and any(gap(p, stair_hole(s)) < 1.9 or inside(p, stair_hole(s)) for s in STAIRS): continue
            v = min([gap(p, P) - r] + [math.dist(p, q) - r - e for q, e, *_ in got]); best = max(best or (-1,), (v, p))
        if best: got.append((best[1], r, k)); return True
    big = sorted(range(M), key=lambda k: -abs(area(TOP[k][0]))); H = []
    for k in big:
        if len(H) < 6 and find(k, 1.9, .7, .12): H.append(got[-1])
    V = []
    for k in big:
        if len(V) < 2 and find(k, 1.25, 1.0): V.append(got[-1])
    C = []
    for j in range(60):
        if len(C) < 28 and find(big[j % M], .42, .12 if j % 3 else .5): C.append(got[-1])
    return H, V, C


def roof():
    S.after("chimneys", "chimneys' eyes"); FLT = steps_between(); H, V, C = heads(FLT); w = M3(); rail, post = Bars(.045), Bars(.03)
    for k, (P, tag) in enumerate(TOP): S.put("roof", f"roof terrace {k + 1}", slab(P, LV[k] - .35, LV[k], [circle(*p, 1.5, 16) for p, _, c in H if c == k]), walked=True, about="the roof, each stretch as high as the loft's arches under it" if k == 0 else None)
    for k in range(M):
        if LV[k] != LV[k - 1]: s, p, c, v = LINES[k]; panel(w, p, RINGS[c][0][v], min(LV[k], LV[k - 1]) - .35, max(LV[k], LV[k - 1]) - .01, .12)
    S.put("plaster", "roof's risers", w)
    for i, (f, d, n, lo) in enumerate(FLT): S.add("steps", f"roof steps {i + 1}", tread(n, RISE, .3, 1.5, railing=False), "up and down over the roof" if i == 0 else None, [[r4(f[0] - d[1] * .75), r4(lo), r4(f[1] + d[0] * .75), r4(math.atan2(-d[1], d[0]))]])
    for k, (P, tag) in enumerate(TOP):      # (rails round the courts)
        for i, t in enumerate(tag):
            if t[0] == "R": a, b = (tuple(p[c] + (p[c] - COURTS[t[1]][0][c]) * .02 for c in (0, 1)) for p in (P[i], P[(i + 1) % len(P)])); [rail.line(at3(a, LV[k] + h), at3(b, LV[k] + h)) for h in (1.05, .7, .35)]; [post.line(at3(p, LV[k]), at3(p, LV[k] + 1.05)) for p in (a, b)]
    S.put("iron", "courts' railings", rail); S.put("iron", "courts' railings' posts", post); arches(H)
    for i, (p, _, k) in enumerate(H): stairhead(i, p, k)
    for i, (p, _, k) in enumerate(V): tower(i, p, LV[k])
    for kind in (0, 1, 2): S.put("trencadis" if kind == 2 else "plaster", f"chimneys {kind + 1}", chimney(kind), [SITE.place(p[0], LV[k], p[1], 1.3 * i) for i, (p, _, k) in enumerate(C) if i % 3 == kind], about="chimneys like helmeted guards, each twisted on its foot" if kind == 0 else "chimneys capped with the broken champagne bottles of the opening feast" if kind == 2 else None)
    for kind in (0, 1, 2): S.put("dark", f"chimneys' eyes {kind + 1}", eyes(kind), [SITE.place(p[0], LV[k], p[1], 1.3 * i) for i, (p, _, k) in enumerate(C) if i % 3 == kind])
    print("  roof:", len(H), "stair heads,", len(V), "towers,", len(C), "chimneys,", len(FLT), "flights")


def arches(H):
    """the loft: a rib of brick every metre or so, a catenary as wide as the house is deep there"""
    m = M3(); n = len(OUT); K = INN; L_ = []; D = 0
    for i in range(n):
        a, b = K[i], K[(i + 1) % n]; d = math.dist(a, b); q = 0
        while D <= d: L_.append((i + D / d, tuple(a[c] + (b[c] - a[c]) * D / d for c in (0, 1)))); D += 1.05
        D -= d
    used = {}; drawn = 0
    for s, p in L_:
        _, c, t = min((math.dist(p, along_out(c, t / 4)), c, t / 4) for c in (0, 1) for t in range(NR * 4)); q = along_out(c, t); k = math.dist(p, q); u = ((q[0] - p[0]) / k, (q[1] - p[1]) / k); g = min(level_at(s), next(LV[j] for j, (P, tag) in enumerate(TOP) if ("R", c, int(t) % NR) in tag)) - .34; h = g - L[7]
        if k < 3 or any(abs((x[0] - p[0]) * u[1] - (x[1] - p[1]) * u[0]) < 1.95 and -2 < (x[0] - p[0]) * u[0] + (x[1] - p[1]) * u[1] < k + 2 for x, *_ in H) or any(min(math.dist((p[0] + u[0] * k * f / 8, p[1] + u[1] * k * f / 8), y) for f in range(9)) < 1.0 for st in STAIRS for y in [*stair_hole(st), cent(stair_hole(st))]): continue
        z = 2.2; f = lambda t: h * (1 - (math.cosh(z * t) - 1) / (math.cosh(z) - 1)); R = []
        for j in range(13):
            t = -1 + j / 6; t = math.copysign(abs(t) ** .8, t); sl = -h * z * math.sinh(z * t) / (math.cosh(z) - 1) / (k / 2); l = math.hypot(1, sl); nx, ny = sl / l, -1 / l; x = k / 2 * (1 + t); y = f(t)
            R.append([(p[0] + u[0] * (x + nx * -e) - u[1] * s_, L[7] + max(-.05, y + ny * e), p[1] + u[1] * (x + nx * -e) + u[0] * s_) for e, s_ in ((0, -.07), (0, .07), (.3, .07), (.3, -.07))])
        m.rings(R); drawn += 1
    S.put("brick", "loft's arches", m, about=f"the loft's arches, catenaries of flat brick, {drawn} of them (the house has 270)")


def along_out(c, t): P = RINGS[c][CW]; i = int(t) % NR; f = t - int(t); a, b = P[i], P[(i + 1) % NR]; return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def stairhead(i, p, k):
    """a spiral stair up from the loft and the drum over it: waved walls that twist, a cap, a cross of four arms"""
    y = LV[k]; h = y - L[7]; n = round(h / .18); P = TOP[k][0]; best = max((gap((p[0] + 2.6 * math.cos(a), p[1] + 2.6 * math.sin(a)), P) if inside((p[0] + 2.6 * math.cos(a), p[1] + 2.6 * math.sin(a)), P) else 0, a) for a in (PI * j / 8 for j in range(16)))[1]; d = (math.cos(best), math.sin(best)); turn = 17.0; land = 50
    S.add("steps", f"stair head {i + 1}'s stair", {"type": "spiral-stair", "radius": 1.42, "newel": .16, "turn": turn, "top": r4(h), "steps": n, "soffit": .18, "post": True, "landing": r4(math.radians(land) * .79)}, "up from the loft to the roof" if i == 0 else None, [[r4(p[0]), L[7], r4(p[1]), r4(facing(d) - math.radians(n * turn + land / 2))]])
    white = i % 3 != 2; N, ys = 32, [0, .7, 1.4, 2.15, 2.7, 3.3, 3.9, 4.4, 4.8]; f0 = facing(d); m = Buf()
    def R(a, v, e=0): t = v / 4.8; return (1.78 - .12 * math.sin(PI * t) - 1.35 * max(0, t - .55) ** 1.3 / .45 ** 1.3 * .8) - e + .09 * (1 - t * .5) * math.cos(4 * (a + t * 1.3)) * (e == 0)
    pt = lambda j, v, e=0: (lambda a: (p[0] + R(a, v, e) * math.sin(a + f0), y + v, p[1] + R(a, v, e) * math.cos(a + f0)))(2 * PI * (j + .5) / N)
    for j in range(N):
        c = (pt(j, 1)[0] + pt(j + 1, 1)[0]) / 2 - p[0], (pt(j, 1)[2] + pt(j + 1, 1)[2]) / 2 - p[1]; door = j in (30, 31, 0)
        for a, b in zip(ys, ys[1:]):
            if door and b < 2.2: continue
            m.poly([pt(j, a), pt(j + 1, a), pt(j + 1, b), pt(j, b)], (c[0], .6, c[1]))
            if b <= 2.75: m.poly([pt(j, a, .2), pt(j + 1, a, .2), pt(j + 1, b, .2), pt(j, b, .2)], (-c[0], 0, -c[1]))
        m.poly([pt(j, 2.7, .2), pt(j + 1, 2.7, .2), (p[0], y + 2.75, p[1])], (0, -1, 0)); m.poly([pt(j, 4.8), pt(j + 1, 4.8), (p[0], y + 4.85, p[1])], (0, 1, 0))
        if door: m.poly([pt(j, 2.15), pt(j + 1, 2.15), pt(j + 1, 2.15, .2), pt(j, 2.15, .2)], (0, -1, 0))
    for j, s in ((30, 1), (33, -1)): t = (d[1] * s, 0, -d[0] * s); q = lambda v, e: pt(j, v, e); m.poly([q(0, 0), q(2.15, 0), q(2.15, .2), q(0, .2)], tuple(-x for x in t) if (q(0, 0)[0] - p[0]) * t[0] + (q(0, 0)[2] - p[1]) * t[2] > 0 else t)
    S.put("trencadis" if white else "plaster", f"stair head {i + 1}", m, about="a stair's head on the roof, faced in broken marble and tile, a cross of four arms over it" if i == 0 else None); x = M3().lathe([(.34, 4.7), (.26, 5.1), (.34, 5.35), (.2, 5.7), (.2, 6.0), (.1, 6.75), (.02, 6.85)], 10)
    for a in range(4): c, s = math.cos(a * PI / 2), math.sin(a * PI / 2); tube(x, [(0, 5.85, 0), (.3 * c, 5.85, .3 * s), (.62 * c, 5.95, .62 * s)], .15, 6)
    S.share("trencadis", "stair heads' crosses", "x", lambda: x, SITE.place(p[0], y, p[1], .5 + i)); S.air(f"stair head {i + 1}", circle(*p, 1.45, 12), y, y + 2.7)


def chimney(kind):
    """a shaft turned on itself and its helmet"""
    m = M3(); H = (2.5, 2.9, 2.3)[kind]; sq = lambda r, t, y: [(r * (1 + .1 * math.cos(4 * a)) * math.cos(a + t), y, r * (1 + .1 * math.cos(4 * a)) * math.sin(a + t)) for a in (2 * PI * j / 16 for j in range(16))]
    R = [sq(.42, 0, -.05), sq(.4, 0, .25)] + [sq(.3 - .03 * math.sin(PI * i / 7), (1.7, -1.5, 1.2)[kind] * i / 7, .35 + (H - .35) * i / 7) for i in range(8)]; top = [(.36, .05), (.46, .2), (.47, .45), (.4, .72), (.24, .95), (.05, 1.08)] if kind != 1 else [(.4, .02), (.5, .25), (.42, .5), (.44, .62), (.3, .95), (.16, 1.25), (.04, 1.35)]
    m.rings(R + [sq(r, (1.7, -1.5, 1.2)[kind], H + y) for r, y in top]); return m
def eyes(kind):
    y, m = (2.5, 2.9, 2.3)[kind] + (.34 if kind != 1 else .3), M3()
    for s in (1, -1): m.rings([[(r * math.sin(f), y + .13 * math.sin(a) * k, r * math.cos(f)) for a in (2 * PI * j / 10 for j in range(10)) for f in [s * .42 + .2 * math.cos(a) * k]] for r, k in ((.3, 1), (.505, 1))])
    return m


def tower(i, p, y):
    """a ventilation tower: a mask of plaster, hollow, pierced from side to side"""
    m = M3()
    if i == 0:
        for a in range(4): c, s = math.cos(a * PI / 2), math.sin(a * PI / 2); tube(m, [(1.0 * c, -.05, 1.0 * s), (1.1 * c, 1.3, 1.1 * s), (.75 * c - .3 * s, 2.7, .75 * s + .3 * c), (.95 * c - .6 * s, 3.9, .95 * s + .6 * c), (.3 * c - .3 * s, 5.1, .3 * s + .3 * c), (0, 5.35, 0)], .34, 10, up=(c, 0, s + .01))
        m.lathe([(.5, -.05), (.42, 2.6), (.5, 3.8), (.35, 5.0), (.1, 5.5)], 12)
    else:
        for r, y0, k in ((1.05, .0, 1.5), (.8, 2.35, 1.3)): [tube(m, [(r * math.cos(t) * math.cos(a), y0 + k + k * math.sin(t), r * math.cos(t) * math.sin(a)) for t in (-PI / 2 + 2 * PI * j / 20 for j in range(21))], .27, 8, up=(-math.sin(a), 0, math.cos(a))) for a in (0, PI / 2)]
        m.lathe([(.7, -.05), (.5, .3), (.3, 1.2), (.3, 4.6), (.45, 5.0), (.1, 5.5)], 12)
    S.put("plaster", f"ventilation tower {i + 1}", m, [SITE.place(p[0], y, p[1], .4)], about="a tower for the flats' air, modelled and pierced like a mask")


def furnish():
    T, C, B = [], [], []
    for P, tag in ROOMS:
        g = cent(P)
        if not inside(g, P) or any(gap(g, stair_hole(s)) < 1.6 or inside(g, stair_hole(s)) for s in STAIRS) or gap(g, P) < 1.4: continue
        for k in range(1, 7): T.append((g[0], L[k], g[1], k)); C += [(g[0] + .95 * math.sin(k + a), L[k], g[1] + .95 * math.cos(k + a), k + a + PI) for a in (0, PI)]
    S.item("rooms' tables", "furniture/gate-leg-table", T); S.item("rooms' chairs", "furniture/plain-chair", C)
    for k, (P, _) in enumerate(ROOMS): S.air(f"room {k + 1}", offset(P, -.1), L[0], L[7] - .3)
    for k, (P, _) in enumerate(polys(CW, LINES)): S.air(f"loft {k + 1}", offset(P, -.06), L[7], LV[k] - .35)
    for c, R in enumerate(RINGS): S.air(f"passage {c + 1}", R[PW], L[0], L[7] - .3, R[CW][::-1])
    S.put("paving", "pavement", slab(offset(OUT, 1.6), -.3, .0, [R[.2] for R in RINGS]), walked=True)


PAINT = {"stone": {"color": "#d8ceb6", "accent": "#c6bba1", "pat": "plaster"}, "loft white": {"pattern": "tiles/trencadis", "palette": ["#eeeae0", "#e3ded2", "#f4f1e9", "#d6d0c2"]}, "room wall": ("#e9e1cf", "#dcd3bf"), "noble wall": ("#d9c79f", "#cbb88e"), "court low": {"pattern": "painted/faux marble", "palette": ["#8fa77a", "#c9a25a", "#a8c0b0", "#7d8f9c"]}, "court mid": ("#dcc48a", "#cdb478"), "court high": ("#e6dcc2", "#d8cdb0"), "party wall": ("#cbbfa6", "#baae95"),
         "joinery": ("#7b5533", "#64442a"), "threshold": {"pattern": "floors/terracotta", "palette": "terracotta"}, "hall floor": {"pattern": "floors/octagon and dot"}, "room floor": {"pattern": "timber/herringbone", "palette": "oak"}, "loft floor": {"pattern": "floors/terracotta", "palette": "terracotta"}, "roof": {"pattern": "floors/terracotta", "palette": "terracotta"}, "court floor": {"pattern": "floors/sampietrini", "palette": ["#b5ada0", "#a59d90", "#c3bbae", "#958d80"]}, "paving": {"pattern": "floors/flagstones", "palette": ["#a9b0ac", "#9ca39f", "#b5bcb8", "#8a918d"]},
         "brick": {"pattern": "stone/brick"}, "steps": ("#c9bea8", "#b8ad96"), "iron": ("#35383a", "#2a2c2e"), "plaster": {"color": "#d6c3a0", "accent": "#c4b08c", "pat": "plaster"}, "trencadis": {"pattern": "tiles/trencadis", "palette": ["#ece7da", "#dcd5c4", "#f5f2ea", "#c9c1ad"]}, "dark": ("#2b2723", "#221f1c"), "glass": {"pattern": "materials/paint", "palette": ["#8ea4a8", "#7f969b", "#9db2b6", "#71888d"], "opacity": .4, "moss": False}}
ABOUT = ("CASA MILA, called LA PEDRERA, the quarry: the last house Antoni Gaudi built in Barcelona, 1906-12, for a rich couple and their tenants. A front of cut stone with no straight line in it, weed of scrap iron on its balconies, flats round a round court and an oval one; over them a loft on brick catenaries, "
         "whose different heights make a roof that one walks up and down by steps among stair heads, air towers and chimneys like helmeted guards. In by either gate, up the stairs to the loft and by the spirals on to the roof. Measures and what is estimated: code/tools/archgen/casa_mila.py")

if __name__ == "__main__":
    print("  cuts", [(round(s, 1), c, v) for s, _, c, v in LINES], "areas", [round(abs(area(P))) for P, _ in ROOMS], "length", round(sum(math.dist(a, b) for a, b in zip(F, F[1:])), 1)); furnish(); front(); balconies(); houses(); stairs(); roof(); W.finish(); g = Sheet(); [[g.poly([p.V[i] for i in t]) for t in p.F] for p in PANES]; S.put("glass", "courts' panes", g); S.put("joinery", "courts' sashes", SASH)
    S.write(ABOUT, PAINT, ("#d8ceb6", "#c6bba1"), look={"look": "panel", "color": "#5b4a3a", "accent": "#463a2e"}, era="1906-12", region="Spain, Catalonia", railing={"type": "iron"}, signature=["front", "balconies' iron 1", "stair head 1", "chimneys 1"])
