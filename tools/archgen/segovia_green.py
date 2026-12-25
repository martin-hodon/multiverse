"""SEGOVIA'S AQUEDUCT (segovia_aqueduct.py): WHAT GROWS THERE. The slopes of the Castilian upland -- straw-coloured patches, tufts of dry grass, granite boulders, broom, the paths
people have worn beside the arches --, trees with crowns of several lobes, and the planted oval of the Plaza de la Artilleria."""
import math, random
from segovia_kit import M3, SITE, along, line_dist, poly_dist, seg_dist
from segovia_town import pool

PI = math.pi
BED = (42, -8)                      # the oval's middle


def lobe(m, x, y, z, r, h, n=6, k=0, foot=.45):
    """one uneven lump of leaves"""
    w = lambda j, i: 1 + .15 * math.sin(2.3 * j + 1.7 * i + k)
    return m.rings([[(x + r * f * w(j, i) * math.cos(2 * PI * j / n + .5 * i + k), y + h * v, z + r * f * w(j, i + 1) * math.sin(2 * PI * j / n + .5 * i + k)) for j in range(n)] for i, (f, v) in enumerate(((foot, -.8), (1, -.15), (.76, .55), (1e-6, 1)))], caps=False)      # (open below, where no one sees)


def trees_(Y, g, trees):
    at = lambda k, v, n: [SITE.place(x, g(x, z) - .1, z, i * 2.4) for i, (t, x, z) in enumerate([t for t in trees if t[0] == k]) if i % n == v]
    CR = [[(0, 5.0, 0, 1.55, 1.35), (1.25, 3.95, .3, 1.35, 1.15), (-1.0, 3.8, .95, 1.4, 1.1), (-.45, 3.6, -1.25, 1.35, 1.1), (.75, 3.35, -.85, 1.1, .85)], [(.25, 5.1, .1, 1.3, 1.3), (-1.28, 4.5, .4, 1.3, 1.2), (.95, 4.1, -.95, 1.45, 1.1), (.6, 3.7, 1.15, 1.4, 1.05), (-.75, 3.4, -1.05, 1.15, .85)]]
    for v in (0, 1):
        m = M3().lathe([(.25, 0), (.15, .7), (.13, 2.4), (.06, 4.4)], 6)
        for a, b in (((0, 2.0, 0), (1.0, 3.5, .2)), ((0, 2.2, 0), (-.8, 3.6, .7)), ((0, 2.4, 0), (-.2, 3.6, -1.0))): m.beam(a, b, .09, .09)
        c = M3(); [lobe(c, *q, 6, k) for k, q in enumerate(CR[v])]; Y.put("bark", "tree trunks", m, at("round tree", v, 2)); Y.put(("foliage", "foliage light")[v], f"tree crowns {'ab'[v]}", c, at("round tree", v, 2))
    m = M3().lathe([(.26, 0), (.18, 2.6), (.1, 5.0)], 6); [m.beam((0, 3.4, 0), p, .1, .1) for p in ((1.5, 4.8, .3), (-1.2, 4.9, 1.0), (-.4, 4.8, -1.4))]
    c = M3(); [lobe(c, *q, 6, k, .6) for k, q in enumerate(((1.35, 5.3, .35, 1.7, .75), (-1.2, 5.4, 1.0, 1.65, .8), (-.45, 5.25, -1.4, 1.7, .7), (.1, 6.0, .1, 1.7, .8)))]; Y.put("bark", "pine trunks", m, at("pine", 0, 1)); Y.put("foliage pine", "pine crowns", c, at("pine", 0, 1))
    c = M3().rings([[(r * (1 + .16 * math.sin(3 * i + 2 * j)) * math.cos(2 * PI * i / 9 + .3 * j), y, r * (1 + .16 * math.sin(3 * i + 2 * j)) * math.sin(2 * PI * i / 9 + .3 * j)) for i in range(9)] for j, (r, y) in enumerate(((.12, 0), (.5, .4), (.85, 1.8), (.8, 3.8), (.45, 6), (.03, 7.8)))]); Y.put("foliage cypress", "cypresses", c, at("cypress", 0, 1))


def spikes(L):
    """a tuft: blades [(turn, lean, length, x, z)], each a thin three-sided spike"""
    m = M3()
    for a, l, h, x, z in L:
        c, s = math.cos(a), math.sin(a); o = len(m.V); w = .022 + .035 * h; m.V += [(x + w * math.cos(a + t), -.04, z + w * math.sin(a + t)) for t in (0, 2.1, 4.2)] + [(x + c * l * h, h * math.sqrt(1 - l * l * .8), z + s * l * h)]; m.F += [(o + 1, o, o + 3), (o + 2, o + 1, o + 3), (o, o + 2, o + 3)]
    return m


def flowers(role):
    """a clump: a cushion of leaves and seven blooms on it"""
    leaf, bloom = M3(), M3(); lobe(leaf, 0, .09, 0, .2, .13, 5, 1); q = random.Random(3)
    for i in range(7): a, r = 2.4 * i, .05 + .022 * i; x, z, y = r * math.cos(a), r * math.sin(a), .25 + q.uniform(-.03, .05) - r * .25; bloom.rings([[(x + .05 * f * math.cos(1.2566 * j + i), y + h, z + .05 * f * math.sin(1.2566 * j + i)) for j in range(5)] for f, h in ((1, -.02), (1e-6, .025))], caps=False)
    return leaf, bloom


def lawn_beds(Y, g):
    """the oval: rings of flowers round a middle of roses, low shrubs at the points; a ring round the Wolf's pedestal"""
    sets = {k: [] for k in ("flower violet", "flower white", "flower red", "flower yellow")}; cx, cz = BED; q = random.Random(8); put = lambda k, x, z, y: sets[k].append(SITE.place(x, g(x, z) + y, z, q.uniform(0, 6)))
    for k, f, n in (("flower violet", .9, 26), ("flower white", .66, 18), ("flower yellow", .42, 11), ("flower red", .17, 6)):
        for i in range(n): a = 2 * PI * (i + .5 * (n % 4 == 2)) / n; put(k, cx + 5.4 * f * math.cos(a), cz + 2.25 * f * math.sin(a), .29)
    f = along((22.9, -28.1), (22.9 + math.cos(.6), -28.1 + math.sin(.6)))
    for i in range(14):
        u, v = [(-1.5 + .5 * i, 1.12), (-1.5 + .5 * (i - 7), -1.12)][i >= 7]; put(("flower red", "flower white")[i % 2], *f.pt(u, v), .24)
    for k, L in sets.items(): a, b = flowers(k); Y.put("leaves", "leaves of the flowers", a, L); Y.put(k, f"blooms {k[7:]}", b, L)
    s = [M3(), M3()]; [lobe(s[0], *p, 6, i) for i, p in enumerate(((0, .4, 0, .62, .5), (.5, .3, .2, .42, .38), (-.4, .28, .32, .45, .36)))]
    Y.put("hedge", "shrubs in the lawns", s[0], [SITE.place(x, g(x, z) + .22, z, i) for i, (x, z) in enumerate(((33.6, -8.6), (50.4, -7.4), (34.8, -5.4), (49.2, -10.8), (18.6, -28.8), (28.4, -27.8), (20.4, -34.4)))])


def slopes(Y, G, offset, inside, taken, stair, trees):
    """the dry grass: never on paving, in houses, on the stairs or in a tree"""
    g, line = G.y, G.line; q = random.Random(12); path = [p for p, _ in stair]; boxes = [(min(p[0] for p in P) - 1, min(p[1] for p in P) - 1, max(p[0] for p in P) + 1, max(p[1] for p in P) + 1, P) for P in taken]
    def free(x, z, r=.5): return line_dist((x, z), line) > 3.6 + r and not any(a < x < c and b < z < d and poly_dist((x, z), P) < r for a, b, c, d, P in boxes) and min(seg_dist((x, z), a, b) for a, b in zip(path, path[1:])) > 3.2 + r and g(x, z) > .8
    def spot(s0, s1, d0, d1, r=.5):
        for _ in range(60):
            s = q.uniform(s0, s1); d = q.choice((-1, 1)) * (d0 + (d1 - d0) * q.random() ** 1.5)
            for P in offset(line, s, s + .5, d, d + 1):
                if free(*P[0], r): return P[0]
        return None
    # paths trodden through the grass
    A = lambda s: -6.6 - 1.5 * math.sin((s - 286) * .089) - .5 * math.sin((s - 286) * .233)
    at = lambda s, d: offset(line, s, s + .3, d, d + 1)[0][0]
    for L in ([(286 + 6 * i, A(286 + 6 * i)) for i in range(39)], [(376 + 5 * i, A(376) - 3.4 * i) for i in range(8)], [(540 + 8 * i, -7.4 + 1.4 * math.sin(i * .9)) for i in range(20)]):
        C = [at(s, d) for s, d in L]; N = [along(C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]) for i in range(len(C))]; E = []
        for i, (c, f) in enumerate(zip(C, N)): w = (.42 + .13 * math.sin(i * 1.9)) * min(1, .2 + .4 * (len(C) - 1 - i)); E.append([(c[0] + k * w * math.sin(f.yaw), c[1] + k * w * math.cos(f.yaw)) for k in (-1, 1)])
        for (a, b), (c, d) in zip(E, E[1:]):
            if free(*[(a[k] + d[k]) / 2 for k in (0, 1)], .4): pool(Y, "trodden earth", "trodden paths", G.drape([a, c, d, b], .035, .05), SITE, "paths people have worn beside the arches", walked=True)
    # straw-coloured patches where the soil is thin
    for i in range(78):
        r = q.uniform(1.0, 2.9); p = spot(272, 735, 4, 24, r + .3) if i < 66 else spot(2, 62, 6, 26, r + .3)
        if p: a0 = q.uniform(0, 6); pool(Y, "straw", "dry patches", G.drape([(p[0] + r * (1 + .28 * math.sin(3 * k + i)) * math.cos(a0 + 2 * PI * k / 8), p[1] + .7 * r * (1 + .28 * math.sin(2 * k + i)) * math.sin(a0 + 2 * PI * k / 8)) for k in range(8)], .02, .03), SITE, None, walked=True)
    T = [spikes([(q.uniform(0, 6.3), q.uniform(.1, .75), q.uniform(*h), q.uniform(-e, e), q.uniform(-e, e)) for _ in range(n)]) for n, h, e in ((8, (.25, .5), .1), (8, (.3, .68), .16), (7, (.15, .34), .22))]
    S = [[], [], []]
    for i in range(385):      # (one spot left out: a crease of the ground, where a tuft would hang in the air)
        p = spot(270, 735, 3, 17, .25) if i < 150 else spot(270, 735, 3.4, 4.6, .1) if i < 195 else spot(270, 735, 10.9, 12.2, .1) if i < 225 else spot(286, 520, 3.6, 9, .1) if i >= 330 else spot(2, 64, 3, 24, .25)
        if p and math.dist(p, (380.7, 213.4)) > .6: S[i % 3].append(SITE.place(p[0], min(g(p[0] + a, p[1] + b) for a, b in ((0, 0), (.2, 0), (-.2, 0), (0, .2), (0, -.2))), p[1], i))
    for k in range(3): Y.put(("straw", "tuft green", "straw")[k], f"grass tufts {'abc'[k]}", T[k], S[k])
    R = [M3().rings([[(r * (1 + .2 * math.sin(2.2 * j + v)) * math.cos(2 * PI * j / 5 + .3 * i), y, .75 * r * (1 + .2 * math.cos(1.7 * j + v)) * math.sin(2 * PI * j / 5 + .3 * i)) for j in range(5)] for i, (r, y) in enumerate(((.44, -.12), (.44, .12), (.26, .27 + .08 * v), (1e-6, .31 + .1 * v)))], caps=False) for v in (0, 1)]; S = [[], []]
    for i in range(92):
        p = spot(270, 735, 4, 30, .5) if i < 76 else spot(2, 64, 4, 30, .5)
        if p: S[i % 2].append(SITE.place(p[0], g(*p) - .03, p[1], i))
    for k in (0, 1): Y.put(f"granite {2 - k}", f"boulders {'ab'[k]}", R[k], S[k])
    B = []
    for v in (0, 1): m = M3(); [lobe(m, *p, 5, i + v) for i, p in enumerate((((0, .55, 0, .85, .65), (.7, .35, .3, .55, .45)), ((0, .7, 0, .6, .85), (-.55, .4, .35, .6, .5)))[v])]; B.append(m)
    S = [[], []]
    for i in range(62):
        p = spot(275, 735, 9, 38, 1.2) if i < 44 else spot(2, 62, 6, 34, 1.2)
        if p and all(math.dist(p, t[1:]) > 2.5 for t in trees): S[i % 2].append(SITE.place(p[0], min(g(p[0] + a, p[1] + b) for a, b in ((0, 0), (.7, 0), (-.7, 0), (0, .7), (0, -.7))) - .08, p[1], i))      # (its foot in the ground on the low side too)
    for k in (0, 1): Y.put(("foliage", "broom")[k], f"bushes {'ab'[k]}", B[k], S[k])
