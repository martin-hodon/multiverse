#!/usr/bin/env python3
"""THE MOTHERLAND CALLS, on Mamayev Kurgan at Volgograd (Yevgeny Vuchetich, the engineer Nikolai Nikitin; 1959-67).   python3 code/tools/archgen/motherland.py

THE FRAME: the statue's middle at x = z = 0, +z the way she strides and one comes (towards the Volga), y 0 the foot of the mound. PUBLISHED: 85 m to the sword's point, 52 m to the crown of her head, the sword 33 m, the plinth 2 m.
MEASURED ((c) OpenStreetMap contributors, ODbL 1.0): the plinth, the terrace, the winding path and the thirty-five tombs along it; the hill from open terrain tiles of 10 m cells, its head made up to the terrace.
ESTIMATED: the figure's folds, the path's grades; the hill behind is let down to the level at the asset's edge. NOT BUILT: the other parts of the memorial (the Hall of Military Glory, the Lake of Tears, the walls in ruins) and the rooms inside the figure."""
import math
from aachen_kit import PI, SITE, M3, r4, slab
from dem import Dem
from monument import heightfield, lines
from stage import Sheet, Stage
from statuary import FACE_PZ, statue

S = Stage("motherland-calls", "The Motherland Calls, Volgograd")
YT, YP, K = 26.0, 28.0, 29.2                   # the terrace, the plinth's top, the figure's scale
PATH = [(-13, 131), (-13, 126), (89, 75), (91, 72), (88, 70), (-82, 47), (-84, 44), (-79, 42), (-12, 15.5), (-12, 11)]
TOMBS = [(-6.4, 117), (84.1, 69.7), (68.9, 80.8), (74.5, 77.9), (11.7, 108.3), (53.9, 88), (31.5, 98.9), (-29.2, 50.2), (-21.8, 51.5), (53.1, 64.5), (-58.3, 45.1), (-52.1, 46.2), (45.2, 63), (-13.6, 52.9), (-45.3, 47.4), (-37.4, 48.7), (-61.7, 30.1),
         (-.4, 114.1), (38.9, 95.2), (18.1, 105.2), (-74.9, 36.3), (24.4, 102.2), (61.2, 84.4), (-5.5, 54.3), (60.9, 65.7), (68.5, 67), (-68.2, 33), (20.6, 58.7), (-17.2, 119.2), (5.5, 111.3), (46.1, 91.7), (28.6, 60.2), (2.7, 55.7), (76.5, 68.5), (36.9, 61.6), (11.4, 57.2)]
D, C64, S64 = Dem("motherland-calls"), math.cos(math.radians(64)), math.sin(math.radians(64))
RUN = [0.0]
for a, b in zip(PATH, PATH[1:]): RUN.append(RUN[-1] + math.dist(a, b))
ease = lambda t: (t := max(0, min(1, t))) * t * (3 - 2 * t)


def way(x, z):
    """(how far from the path, the path's height there)"""
    best = (1e9, 0)
    for i, (a, b) in enumerate(zip(PATH, PATH[1:])):
        d = (b[0] - a[0], b[1] - a[1]); q = d[0] ** 2 + d[1] ** 2; t = max(0, min(1, ((x - a[0]) * d[0] + (z - a[1]) * d[1]) / q)); r = math.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1])
        if r < best[0]: best = (r, YT * min(1, (RUN[i] + t * math.sqrt(q)) / (RUN[-1] - 5)))
    return best


def hill(x, z):
    X, Z = x + 6.55, z - 1.15; e = ease(min(148 - abs(x), z + 138, 148 - z) / 45); y = max(0, D(X * C64 + Z * S64, -X * S64 + Z * C64) - 90) * e      # (the plan is turned 64 degrees against the map)
    y = max(y, YT - .48 * max(0, math.hypot(x, z) - 17)); r, h = way(x, z)
    if max(abs(x), abs(z)) < 13.5: return YT - .3
    return h + (y - h) * ease((r - 5.5) / 9)


def ground():
    f = lambda x, z: hill(x, z) - .05
    S.add("grass", "mound", heightfield(lines(-150, 150, 3), lines(-140, 150, 3), f), "MAMAYEV KURGAN, the hill fought over in 1942-43, its head heaped up 14 m for the statue")
    m = M3(); W = 2.6; P = []
    for a, b in zip(PATH, PATH[1:]): n = max(1, round(math.dist(a, b) / 3)); P += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    P.append(PATH[-1]); R = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = math.dist(a, b); n = ((b[1] - a[1]) / d, -(b[0] - a[0]) / d); y = way(*p)[1] + .07; R.append([(p[0] + n[0] * s, y + v, p[1] + n[1] * s) for s, v in ((-W, -.7), (W, -.7), (W, 0), (-W, 0))])
    S.put("paving", "path", m.rings(R), walked=True, about="the winding path up from the square, past the granite tombs of thirty-five defenders")
    S.put("paving", "forecourt", slab([(-24, 130), (-2, 130), (-2, 149), (-24, 149)], -.5, .08), walked=True)
    T = []
    for x, z in TOMBS:
        r, h = way(x, z); a = min(((way(x + math.sin(t) * 2, z + math.cos(t) * 2)[0], t) for t in (PI / 8 * k for k in range(16))))[1]; T.append(SITE.place(x, min(hill(x + u, z + v) for u in (-1.2, 1.2) for v in (-1.2, 1.2)), z, a))
    S.put("granite", "tombs", M3().box(0, 0, 2.2, 1.5, -.6, .5).box(0, -.2, 1.7, .9, .48, .72), T)
    a = 10.35; S.put("paving", "terrace", slab([(-a, -a), (a, -a), (a, a), (-a, a)], YT - 2.5, YT + .08), walked=True)
    w = M3(); b = 13.2; [w.block(*q, YT - 2.5, YT + .1) for q in ((-b, b, 10.3, b), (-b, b, -b, -10.3), (-b, -10.3, -10.31, 10.31), (10.3, b, -10.31, 10.31))]; S.put("paving", "ring path", w, walked=True)


def robe():
    """the dress the wind presses to her, its folds swept back, and the scarf flying from her shoulders (in body heights: K of them make her size)"""
    rows = [(1.475, 0, -.02, .1, .075), (1.45, 0, -.015, .165, .11), (1.39, 0, -.01, .205, .145), (1.3, 0, .005, .212, .172), (1.2, 0, 0, .19, .16), (1.1, 0, 0, .178, .168), (1.0, 0, .005, .212, .212), (.9, .0, .01, .232, .238), (.7, .01, 0, .24, .255), (.5, .01, -.02, .25, .25), (.3, .01, -.035, .262, .262), (.12, .012, -.045, .272, .268), (.01, .015, -.05, .278, .27)]
    n = 84; R = []
    for (y0, *p), (y1, *q) in zip(rows, rows[1:]):
        for k in range(4 if y0 > 1.1 else 5):
            t = k / (4 if y0 > 1.1 else 5); y = y0 + (y1 - y0) * t; x, z, a, b = (u + (v - u) * t for u, v in zip(p, q)); g = max(0, 1.05 - y) / 1.05; top = max(0, min(1, (y - 1.1) / .1, (1.46 - y) / .06)); ring = []
            for i in range(n):
                w = 2 * PI * i / n; s, c = math.sin(w), math.cos(w); back = .5 - .5 * c          # (w 0: her front)
                f = 1 + g ** .8 * (.035 + .075 * back) * math.sin(13 * w + 2.6 * g * s + 5 * g) + .018 * g * math.sin(29 * w - 7 * g) + top * .018 * math.sin(17 * w + 9 * y)
                leg = .1 * math.exp(-((w - 2 * PI * (w > PI) + .5) / .45) ** 2) * ease((.95 - y) / .4)     # (the knee she strides with)
                bust = .042 * sum(math.exp(-((w - 2 * PI * (w > PI) - e * .48) / .34) ** 2 - ((y - 1.29) / .065) ** 2) for e in (1, -1))
                ring.append(((x + (a * f + leg + bust) * s) * K, YP + y * K, (z + (b * f + leg + bust) * c) * K))
            R.append(ring)
    m = M3().rings(R[::-1])
    for j, (x0, y0, x1, y1, L, w0) in enumerate(((.1, 1.43, .36, 1.16, .78, .1), (-.03, 1.42, .1, 1.04, .62, .085))):
        N = 26; G = []
        for i in range(N + 1):
            t = i / N; z = -.08 - L * t; y = y0 + (y1 - y0) * t ** 1.3 + .035 * math.sin(7 * t + j); x = x0 + (x1 - x0) * t + .03 * math.sin(9 * t + 2 * j); w = w0 * (1 + .9 * t); tw = .5 + 1.1 * math.sin(3.2 * t + j)
            G.append([((x + u * w * math.cos(tw) + v * math.sin(tw)) * K, YP + (y + u * w * math.sin(tw) - v * math.cos(tw)) * K, z * K) for u, v in ((-1, 0), (-.3, .016), (.35, -.008), (1, .004), (1, -.006), (.35, -.02), (-.3, .004), (-1, -.01))])
        m.rings(G)
    S.put("concrete", "dress and scarf", m)


def figure():
    a = 8.25; S.put("granite", "plinth", M3().rings([[(x * k, y, z * k) for x, z in ((-a, -a), (a, -a), (a, a), (-a, a))] for k, y in ((1, YT - .2), (1, YP - .4), (.97, YP - .3), (.97, YP))]), walked=True, about="the low plinth she stands on, held by her own weight only")
    S.part("Motherland", statue((0, YP, 0), kind="woman", outfit={"bare": True}, pose="calling", stone="concrete", scale=K, seed=3, face=FACE_PZ, hold={"R": "items/weapons/longsword"}), "THE MOTHERLAND, 52 m of prestressed concrete, her sword of stainless steel another 33 m")


if __name__ == "__main__":
    ground(); figure(); robe(); S.after("tombs")
    S.write("THE MOTHERLAND CALLS, the statue on Mamayev Kurgan in Volgograd for the battle of Stalingrad (Yevgeny Vuchetich, engineer Nikolai Nikitin, 1959-67): a woman striding forward, her sword held up, calling behind her. 85 m to the sword's point, then the tallest statue in the world. She stands on a low plinth on the head of the hill; a path winds up to her past the tombs of thirty-five defenders. "
            "Measures as published, plinth, path and tombs (c) OpenStreetMap contributors, ODbL 1.0, the hill from open terrain tiles; estimated: the folds and the face, the path's grades, the hill's back let down to the level. Not built: the memorial's halls and squares below, the rooms inside the figure.",
            {"grass": {"pattern": "materials/grass", "palette": "lawn"}, "paving": {"pattern": "floors/flagstones", "palette": "granite"}, "granite": {"pattern": "stone/granite", "palette": "granite"}, "concrete": ("#a29c94", "#918b83")}, era="1967", region="Volgograd, Russia", signature=["Motherland", "mound", "path"])
