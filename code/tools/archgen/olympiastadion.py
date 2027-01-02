#!/usr/bin/env python3
"""THE OLYMPIASTADION, Munich (Guenter Behnisch and partners, Frei Otto; 1968-72), with its tent roof.   python3 code/tools/archgen/olympiastadion.py

THE FRAME: the pitch's middle at x = z = 0, its length along z, the roofed stand on -x (west), y 0 the pitch. MEASURED ((c) OpenStreetMap contributors, ODbL 1.0): the roof's outline with its scallops and the ring cable's line, the bowl's two edges.
PUBLISHED: a net of steel cables under panes of acrylic glass, nine saddles hung from masts behind the stand, the free edge one cable some 440 m long; the running track's 400 m.
ESTIMATED: every height (the real bowl is half dug into the ground: here the pitch lies level with the land and a grass bank stands round), the rows, the masts' places and lengths. NOT BUILT: the rooms under the stand, the floodlights, the scoreboards, the Olympic Hall and the Swimming Hall with their part of the roof."""
import math
from aachen_kit import PI, SITE, M3, r4, slab
from monument import heightfield, lines
from osmplan import Site
from stage import Bars, Sheet, Stage, climb

S = Stage("munich-olympiastadion", "Olympiastadion, Munich")
PLAN = Site("munich-olympiastadion", origin=(48.1731, 11.5466), yaw=11.2)
CX, CZ = next(f for f in PLAN.find() if f.tags.get("surface") == "grass" and f.tags.get("leisure") == "pitch" and abs(f.centre[0]) < 30).centre
here = lambda f: [(x - CX, z - CZ) for x, z in f.rings[0]]
N, ROWS, FOOT = 120, 72, 1.3                      # the bowl's stations, its rows, its front wall


def bowl_edges():
    """the stands' inner and outer edge as r(angle), smoothed (angle 0: +z, 90 degrees: +x)"""
    G = [here(f) for f in PLAN.find() if f.tags.get("building") == "grandstand"]; E = [(p, q) for g in G for p, q in zip(g, g[1:] + g[:1])]; A = []
    for k in range(N):
        t = 2 * PI * k / N; d = (math.sin(t), math.cos(t)); hit = []
        for p, q in E:
            e = (q[0] - p[0], q[1] - p[1]); D = d[0] * e[1] - d[1] * e[0]
            if abs(D) < 1e-9: continue
            r, u = (p[0] * e[1] - p[1] * e[0]) / D, (p[0] * d[1] - p[1] * d[0]) / D
            if r > 0 and -.02 <= u <= 1.02: hit.append(r)
        A.append((t, min(hit, default=None), max(hit, default=None)))
    def fit(c, m=4):
        P = [(a[0], a[c]) for a in A if a[1] and a[2] - a[1] > 15]; f = [[1] + [g(j * t) for j in range(1, m + 1) for g in (math.cos, math.sin)] for t, _ in P]; n = len(f[0]); M = [[sum(r[i] * r[j] for r in f) for j in range(n)] + [sum(r[i] * y for r, (_, y) in zip(f, P))] for i in range(n)]
        for i in range(n):
            M[i] = [v / M[i][i] for v in M[i]]
            for j in range(n):
                if j != i: M[j] = [a - M[j][i] * b for a, b in zip(M[j], M[i])]
        return lambda t: sum(M[i][n] * v for i, v in enumerate([1] + [g(j * t) for j in range(1, m + 1) for g in (math.cos, math.sin)]))
    return fit(1), fit(2)


_inner, RO = bowl_edges(); RI = lambda t: min(_inner(t), _inner(-t)) + .5          # (the west stand's front as the east one's: the boxes' gap is not its edge)
west = lambda t: .5 - .5 * math.sin(t)                                # 1 at the roofed stand, 0 opposite
RIM = lambda t: 17.5 + 6.5 * west(t) ** 1.5                           # the bowl's upper edge
pt = lambda t, r, y: (r * math.sin(t), y, r * math.cos(t))


def land(x, z):
    """the bank outside the bowl"""
    t, r = math.atan2(x, z), math.hypot(x, z); return max(0, RIM(t) - max(0, r - RO(t) - 4) * .4)


def field():
    S.put("track", "track", slab([(x, z) for x, z in oval(47.5)], -.4, .04), walked=True, about="the running track, eight lanes of 400 m"); S.put("lawn", "infield", slab(oval(36.5), -.3, .08), walked=True)
    S.put("lawn", "margin", slab([pt(2 * PI * k / N, RI(2 * PI * k / N) + .3, 0)[::2] for k in range(N)], -.5, .0), walked=True)
    w = M3(); [w.block(*b, .0, .1) for a, c in ((34, 52.5),) for b in ((-a, a, c - .06, c + .06), (-a, a, -c - .06, .06 - c), (-a - .06, .06 - a, -c, c), (a - .06, a + .06, -c, c), (-a, a, -.06, .06), *[b for s in (1, -1) for b in ((-20.16, 20.16, s * (c - 16.5) - .06, s * (c - 16.5) + .06), *[(u * 20.16 - .06, u * 20.16 + .06, *sorted((s * c, s * (c - 16.5)))) for u in (1, -1)])])]
    w.rings([[(r * math.cos(2 * PI * i / 48), y, r * math.sin(2 * PI * i / 48)) for r, y in ((9.09, 0), (9.21, 0), (9.21, .1), (9.09, .1))] for i in range(48)], loop=True); S.put("white", "pitch's lines", w)
    l = M3()
    for k in range(1, 8): o = oval(36.5 + 1.22 * k); i_ = oval(36.5 + 1.22 * k - .05); l.rings([[(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], .055, q[1]), (p[0], .055, p[1])] for p, q in zip(i_, o)], loop=True)
    S.put("white", "lanes' lines", l)
    g = Bars(.12); n = Bars(.02)
    for s in (1, -1):
        z, b = s * 52.5, s * 54.5; g.line((-3.72, .05, z), (-3.72, 2.5, z), (3.72, 2.5, z), (3.72, .05, z)); [n.line((x, 2.45, z), (x, 2.2, z + s * .8), (x, .05, b)) for x in [-3.66 + 7.32 * i / 24 for i in range(25)]]; [n.line((-3.66, 2.2 - 2.1 * j / 8, z + s * (.8 + 1.2 * j / 8)), (3.66, 2.2 - 2.1 * j / 8, z + s * (.8 + 1.2 * j / 8))) for j in range(9)]
    S.put("white", "goals", g); S.put("white", "goals' nets", n)


def oval(r, L=84.39, n=24):
    return [(r * math.cos(t), s * L / 2 + s * r * math.sin(t)) for s in (1, -1) for t in ((PI * i / n if s > 0 else PI - PI * i / n) for i in range(n + 1))]


def bowl():
    m = M3(); T = [2 * PI * k / N for k in range(N)]; R = [[pt(t, RI(t), -.3) for t in T], [pt(t, RI(t), FOOT) for t in T]]
    at = lambda t, j, dy=0: (RI(t) + 1.6 + (RO(t) - RI(t) - 1.6) * j / ROWS, FOOT + (RIM(t) - FOOT) * j / ROWS + dy)
    for j in range(ROWS): R += [[pt(t, *at(t, j, 0)) for t in T], [pt(t, at(t, j)[0], at(t, j + 1)[1]) for t in T]]
    R += [[pt(t, RO(t) + 4, RIM(t)) for t in T], [pt(t, RO(t) + 4.3, -.3) for t in T]]; m.rings(R[::-1], caps=False); S.put("concrete", "stands", m, walked=True, about="THE BOWL, its rows of steps")
    st = Sheet(); sec = 40
    for j in range(ROWS):
        if j in (23, 24, 47, 48): continue                            # (the two ways round)
        for k in range(sec):
            a0, a1 = 2 * PI * k / sec, 2 * PI * (k + 1) / sec; g = .75 / at(a0, j)[0]; ts = [a0 + g + (a1 - a0 - 2 * g) * i / 3 for i in range(4)]
            for t, u in zip(ts, ts[1:]):
                A, B = [(at(v, j)[0] + .36, at(v, j + 1)[1]) for v in (t, u)]; st.quad(pt(t, A[0], A[1] + .42), pt(u, B[0], B[1] + .42), pt(u, B[0] + .36, B[1] + .42), pt(t, A[0] + .36, A[1] + .42)); st.quad(pt(t, A[0] + .36, A[1] - .02), pt(u, B[0] + .36, B[1] - .02), pt(u, B[0] + .36, B[1] + .74), pt(t, A[0] + .36, A[1] + .74))
    S.put("seats", "seats", st, about="the seats, in the greens of the 1972 games' colours")
    for k in range(0, 40, 5):
        t = 2 * PI * k / 40; d = (math.sin(t), math.cos(t)); r = RI(t) - 8 * .3 + .02; climb(S, "concrete", "steps to the track", (d[0] * r, d[1] * r), d, 1.4, 0, FOOT, 8, .3, soffit=0, railing=False)
    S.add("grass", "bank", heightfield(lines(-196, 196, 4), lines(-204, 204, 4), lambda x, z: land(x, z) - .06, holes=lambda x, z: math.hypot(x, z) < RO(math.atan2(x, z)) - 4), "the grass bank round the bowl")


BREAK = (69, 53, 42, 32, 21, 9, 0, 133, 120, 112)                     # the roof outline's points where two saddles meet
OUTLINE = here(next(f for f in PLAN.find() if f.tags.get("building") == "roof" and f.area > 30000))


def along(P, n):
    """n + 1 points at even steps along the line P"""
    L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + math.dist(a, b))
    out = []
    for k in range(n + 1):
        d = L[-1] * k / n; i = max(j for j in range(len(P) - 1) if L[j] <= d + 1e-9); f = (d - L[i]) / (L[i + 1] - L[i]); out.append(tuple(p + (q - p) * f for p, q in zip(P[i], P[i + 1])))
    return out


def roof():
    """nine saddles between the ring cable over the stand's front and the scallops behind it"""
    n, NS, NV = len(OUTLINE), 14, 20; rim = [along([OUTLINE[i % n] for i in range(a if a > b else a + n, b - 1, -1)], NS) for a, b in zip(BREAK, BREAK[1:])]; M = len(rim) * NS
    inner = along(OUTLINE[76:100], M); outer = [p for r in rim for p in r[:-1]] + [rim[-1][-1]]
    def y(i, v):
        s = i % NS / NS; near = min(s, 1 - s) * 2; e = min(i, M - i) / M * 2; x, z = (a + (b - a) * v for a, b in zip(inner[i], outer[i])); ox, oz = outer[i]
        h0 = 36 - 5 * (1 - e) ** 3 + 1.2 * (1 - near); h1 = land(ox, oz) + 5 + 6 * math.sin(PI * s); tent = (15 + 3 * e) * math.exp(-3.1 * near) * (1 - near * .25) * math.exp(-((v - .55) / .25) ** 2)
        return x, h0 - (h0 - h1) * v ** 3.4 + tent - 2.2 * math.sin(PI * v) * near, z
    G = [[y(i, v / NV) for v in range(NV + 1)] for i in range(M + 1)]; skin = Sheet(); net, edge = Bars(.07), Bars(.28)
    for i in range(M):
        for v in range(NV): a, b, c, d = G[i][v], G[i + 1][v], G[i + 1][v + 1], G[i][v + 1]; skin.poly([a, b, c]); skin.poly([a, c, d])
    for i in range(M + 1): (edge if i in (0, M) else net).line(*G[i])
    for v in range(NV + 1): (edge if v in (0, NV) else net).line(*[G[i][v] for i in range(M + 1)])
    S.put("acrylic", "roof", skin, cantilever=True, about="THE TENT ROOF: acrylic glass on a net of steel cables, nine saddles hung from the masts"); S.put("cable", "roof's net", net, cantilever=True); S.put("steel", "roof's edge cables", edge, cantilever=True)
    mast, stay, foot = M3(), Bars(.13), M3()
    for k in range(10):
        i = k * NS; a, b = inner[i], outer[i]; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); end = k in (0, 9); q = 1.0 if end else .86
        x, z = (a[0] + d[0] * (L * q + (3 if end else 0)), a[1] + d[1] * (L * q + (3 if end else 0))); g = land(x, z); H = 50 if end else 76 - 1.1 * abs(k - 4.5) ** 1.6; top = (x + d[0] * 5, H, z + d[1] * 5); e = (-d[1], d[0])
        R = [[(x + 5 * d[0] * t + r * (math.cos(w) * d[0] + math.sin(w) * e[0]), g - .3 + (H - g + .3) * t, z + 5 * d[1] * t + r * (math.cos(w) * d[1] + math.sin(w) * e[1])) for w in (2 * PI * c / 12 for c in range(12))] for t, r in ((0, .5), (.08, .95), (.45, 1.5), (.8, 1.0), (1, .45))]; mast.rings(R)
        foot.box(x, z, 4, 4, g - 2, g + .5)
        for v in ((.35, .55, .7) if not end else (.3, .6)): stay.line(top, G[i][round(v * NV)])
        stay.line(top, G[i][0])
        for s_ in (1, -1): ax, az = b[0] + d[0] * 16 + e[0] * s_ * 9, b[1] + d[1] * 16 + e[1] * s_ * 9; stay.line(top, (ax, land(ax, az) + .6, az)); foot.box(ax, az, 2.6, 2.6, land(ax, az) - 2, land(ax, az) + .8)
        ax, az = b[0] + d[0] * 5, b[1] + d[1] * 5; stay.line(G[i][NV], (ax, land(ax, az) + .6, az)); foot.box(ax, az, 2.4, 2.4, land(ax, az) - 2, land(ax, az) + .8)
    for i, j in ((0, 1), (M, M - 1)):       # the ring cable runs on down to the ground
        p, q = G[i][0], G[j][0]; L = math.hypot(p[0] - q[0], p[2] - q[2]); u = ((p[0] - q[0]) / L, (p[2] - q[2]) / L); ax, az = p[0] + u[0] * 60, p[2] + u[1] * 60; stay.line(p, (ax, land(ax, az) + .8, az)); foot.box(ax, az, 7, 7, land(ax, az) - 2, land(ax, az) + 1.4)
    S.put("steel", "masts", mast, about="the masts behind the stand, up to some 75 m"); S.put("cable", "stays", stay, cantilever=True); S.put("concrete", "anchors", foot, walked=True)


if __name__ == "__main__":
    field(); bowl(); roof(); S.first("bank", "stands", "anchors", "masts"); S.after("stays", "roof's edge cables", "roof's net", "roof")
    S.write("THE OLYMPIASTADION in Munich (Günter Behnisch and partners with Frei Otto, 1968-72), made for the games of 1972: an open bowl round the pitch and the running track, and over its western side a tent of acrylic glass on a net of steel cables, nine saddles hung from leaning masts behind the stand, the free edge over the seats one long cable. One walks up the grass bank to the rim and down the rows to the track. "
            "The roof's outline and the bowl's edges (c) OpenStreetMap contributors, ODbL 1.0; estimated: every height, the masts, the rows. The real bowl is half dug into the ground; here the pitch lies level with the land and a bank stands round it. Not built: the rooms under the stand, the floodlights and the scoreboards, the other halls and their part of the roof.",
            {"track": ("#a8503c", "#964634"), "lawn": {"pattern": "materials/grass", "palette": "lawn"}, "grass": {"pattern": "materials/grass", "palette": "lawn"}, "concrete": ("#b5b2aa", "#a19e96"), "seats": ("#5f8f4e", "#4f7c42"), "white": ("#eeeeea", "#dcdcd8"), "steel": ("#d3d6d8", "#bcc0c3"), "cable": ("#8b9094", "#777c80"),
             "acrylic": {"pattern": "materials/paint", "palette": ["#b6c3c6", "#a9b7bb", "#c6d1d3", "#98a8ad"], "opacity": .5, "moss": False}}, era="1972", region="Munich, Germany", railing=False, signature=["roof", "masts", "stands", "track"])
