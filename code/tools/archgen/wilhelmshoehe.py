#!/usr/bin/env python3
"""THE HERCULES AND THE CASCADES OF WILHELMSHOEHE, Kassel (Giovanni Francesco Guerniero, 1701-17).   python3 code/tools/archgen/wilhelmshoehe.py

THE FRAME: the cascade's axis on x = 0, +z downhill (east), y 0 the land by Neptune's basin; the Octagon's middle at z -196. MEASURED ((c) OpenStreetMap contributors, ODbL 1.0): the Octagon's outline and its court, the grotto, the basins, the three lanes of
each cascade and the steps beside them; the hill from open terrain tiles of 10 m cells. PUBLISHED: 70.5 m from the Octagon's foot to the top of Hercules, the statue 8.25 m, beaten copper (Johann Jacob Anthoni, 1713-17); the cascades 250 m long.
ESTIMATED: the levels between, the Octagon's storeys and rooms, the pyramid's slope, the giant's face. The hill is let down to the level at the asset's edges. NOT BUILT: the Aqueduct, the Devil's Bridge and the Great Fountain further down the park, the water organ inside the grotto."""
import math, random
from aachen_kit import PI, SITE, M3, Buf, r4, slab
from dem import Dem
from eastern_domes import climb as turret
from kit import ROUND, op, plant
from monument import heightfield, lines
from stage import Bars, Stage, climb
from statuary import FACE_PZ, statue
from waters import flow

S = Stage("wilhelmshoehe", "Hercules and Cascades, Wilhelmshöhe")
YO, YV, YR, ZO = 90.0, 83.0, 61.5, -196.0                                    # the Octagon's court, the trick fountains' court, the giant's pool; the Octagon's middle
CASCADES = [(-81.0, 61.5, -35.5, 42.0), (-24.0, 42.0, 18.5, 25.5), (30.7, 25.5, 71.8, 11.5), (83.7, 11.5, 116.5, 4.2)]      # (from z, its height, to z, its height)
BASINS = [(-30.0, 42.0), (24.6, 25.5), (77.8, 11.5)]
D, C, N = Dem("wilhelmshoehe"), math.cos(math.radians(85.7)), math.sin(math.radians(85.7))
ease = lambda t: (t := max(0, min(1, t))) * t * (3 - 2 * t)
PROFILE = [(-420, YO), (-146, YO), (-145.9, YV), (-123, YV), (-86, YR), *[p for a, ya, b, yb in CASCADES[:3] for p in ((a, ya), (b, yb))], (83.7, 11.5), (116.5, 0), (420, 0)]


def line(z, P=PROFILE): i = max(k for k in range(len(P) - 1) if P[k][0] <= z); (a, ya), (b, yb) = P[i], P[i + 1]; return ya + (yb - ya) * max(0, min(1, (z - a) / (b - a)))


def hill(x, z):
    if abs(x) < 19.1 and -124.5 < z < -85: return YR - .6 if z > -102 else YR - .6 + (YV - YR - 1) * (-102 - z) / 22.5      # (the giant's pool and the rocks over it)
    if abs(x) < 19.35 and -156.5 < z < -144: return YV - 1                                                                       # (the grotto and the steps beside it)
    u = x + 16.5; y = max(0, D(u * C + z * N, -u * N + z * C) - 440); y *= ease((z + 400) / 130) * ease((178 - abs(x)) / 110) * ease((188 - z) / 50); way = (13.5 if any(abs(z - b) < 7 for b, _ in BASINS) else 11.5) if z > -85 else 25 if z > -147 else 40
    return line(z) - .4 + (y - line(z) + .4) * ease((abs(x) - way) / 24) if z > -260 else y + (YO - .4 - y) * ease((z + 290) / 30) * (1 - ease((abs(x) - 40) / 24))


def land():
    X = lines(-180, 180, 6, -41, -25, -11.7, 11.7, 25, 41, -9, 9, -13.5, 13.5, -12.1, 12.1, -19, 19, -19.4, 19.4); Z = lines(-400, 190, 6, *[z for z, _ in PROFILE[1:-1]], *[z + d for z, _ in BASINS for d in (-6, 6)], -102, -124.4, -124.7, -85.1, -84.8, -143.9, -144.2, -156.3, -156.7)
    octagon = lambda x, z: max(abs(x), abs(z - ZO)) < 31 and abs(x) + abs(z - ZO) < 46; pool = lambda x, z: abs(x) < 14 and 121 < z < 146
    S.add("grass", "hill", heightfield(X, Z, lambda x, z: hill(x, z) - .05, holes=lambda x, z: octagon(x, z) or pool(x, z)), "THE KARLSBERG, the wooded hill the axis of the park climbs")
    R = random.Random(1717); oak, fir = [], []
    while len(oak) + len(fir) < 560:
        x, z = R.uniform(-170, 170), R.uniform(-380, 150)
        if abs(x) < (34 if z > -130 else 62) + 8 * math.sin(z / 17) ** 2 and z > -262 or any(math.hypot(x - a[0], z - a[2]) < 6 for a in oak + fir): continue
        (oak if R.random() < .55 else fir).append((x, hill(x, z) - .4, z))
    shim = type("D", (), {"add": staticmethod(lambda n, d, a=None: S.add("leaves" if "crown" in n else "wood", n, d, a))}); plant(shim, "broadleaf", oak, name="wood's trees", about="the beech wood on either side")
    S.put("fir", "wood's firs", M3().lathe([(.25, -.5), (.25, 2), (2.9, 1.8), (1.9, 5), (2.3, 4.9), (1.2, 8.4), (1.5, 8.3), (0.02, 13)], 7), [SITE.place(x, y, z, R.uniform(0, 6)) for x, y, z in fir])


def cascades():
    body, steps, rim, wet = M3(), M3(), M3(), ([], [])
    for a, ya, b, yb in CASCADES:
        low = yb if b < 100 else 0; n = round((ya - low) / .175); run = (b - a - 1.6) / n; half = n // 2; yh = ya - (ya - low) / n * (n - half)
        body.rings([[(x, y, z) for y, z in ((ya - .45, a), (-4 + min(ya, low), a), (-4 + min(ya, low), b), (low - .45, b))] for x in (9.1, -9.1)])
        for s in (1, -1):
            climb(S, "steps", "side steps", (s * 7.35, b), (0, -1), 1.9, low, yh, half, run, soffit=.5, railing=False, about="the steps beside the cascades" if a < -80 and s > 0 else None); S.put("steps", "side landings", M3().block(*sorted((s * 6.4, s * 8.3)), b - half * run - 1.6, b - half * run, yh - .5, yh), walked=True)
            climb(S, "steps", "side steps", (s * 7.35, b - half * run - 1.6), (0, -1), 1.9, yh, ya, n - half, run, soffit=.5, railing=False)
            for x, h in ((3.25, .45), (6.0, .75), (8.7, .75)):
                x0, x1 = sorted((s * (x - .25), s * (x + .38))); e = yb if x < 4 else low; rim.rings([[(x, y, z) for z, y in ((a, ya - 1.2), (b, e - 1.2), (b, e + h), (b - 1.2, e + h), (a + 1.2, ya + h), (a, ya + h))] for x in (x1, x0)])
        k = round((ya - yb) / .45); dz, dy = (b - a) / k, (ya - yb) / k
        for i in range(k):
            z, y = a + dz * i, ya - dy * i; steps.block(-5.8, 5.8, z - .02, z + dz + .02, y - 1.7, y - .12); wet[0].append((z + dz / 2, y - .1, dz)); wet[1].append((z + dz, y - .1, dy))
    S.put("tuff", "cascades' bed", body); S.put("tuff", "cascades' steps", steps, about="the cascades' three lanes, step under step"); S.put("tuff", "cascades' walls", rim)
    lanes = ((0, 2.95), (-4.7, 1.0), (4.7, 1.0))
    S.part("cascade water", flow([[x, y, z, 0] for z, y, d in wet[0] for x, _ in lanes], kind="sheet", r=[w for _ in wet[0] for _, w in lanes], h=[r4(d / 2) for _, _, d in wet[0] for _ in lanes], run=[0, 1.1]), "the water on the steps")
    S.part("cascade falls", flow([[x, y, z, 0] for z, y, d in wet[1] for x, _ in lanes], kind="fall", w=[2 * w for _ in wet[1] for _, w in lanes], h=[r4(d) for _, _, d in wet[1] for _ in lanes], out=.12), "and over their edges")
    for z, y in BASINS:
        half = 5.6 if z < 0 else 6.1; P = [(-13, z - half), (-13, z + half)]; Q = [(13, z + half), (13, z - half)]
        pool = [(r * math.cos(t) * 1.0, z + r * math.sin(t) * .62) for r, t in ((8.0 - .9 * abs(math.sin(3 * (2 * PI * i / 48))), 2 * PI * i / 48) for i in range(48))]; out = [(x * 1.08, z + (v - z) * 1.1) for x, v in pool]
        S.put("steps", "basins' landings", slab(P[::-1] + Q[::-1], y - 3, y, [[(x * 1.0, v) for x, v in out][::-1]]), walked=True, about="the landings round the three basins" if z < 0 else None)
        S.put("tuff", "basins' rims", slab(out, y - 1, y + .42, [pool[::-1]]), walked=True); S.put("tuff", "basins' beds", slab(pool, y - 1, y - .35)); S.part(f"basin water {round(z)}", flow([[0, y + .2, 0, 0]], kind="basin", pts=[r4(v) for q in pool for v in q])); S.part(f"basin spray {round(z)}", flow([[x, y + .2, z, 0] for x in (-5, 5)], kind="spray", h=3, r=.07, n=6, spread=.5))


def neptune():
    L = [(9.7, 125.3), (-9.7, 125.3), (-12.6, 121), (-13.5, 118.7), (-16.3, 117.4), (-22, 116.9), (-26.8, 118.4), (-30.8, 121.7), (-32.7, 125.5), (-34.7, 130.9), (-34.8, 136.3), (-34, 139.2), (-31.6, 144.8), (-28.6, 148.5), (-23.1, 148), (-19.4, 148.2), (-15.9, 150), (-13.6, 153), (-7, 156.5)]
    P = L + [(0, 157.5)] + [(-x, z) for x, z in L[:1:-1]]; rim = [(x * 1.03, 137 + (z - 137) * 1.05) for x, z in P]
    S.put("tuff", "Neptune's rim", slab(rim, -2.2, .7, [P[::-1]]), walked=True, about="NEPTUNE'S BASIN"); S.put("tuff", "Neptune's bed", slab(P, -2.3, -.6)); S.part("Neptune's water", flow([[0, .45, 0, 0]], kind="basin", pts=[r4(v) for q in P for v in q]))
    g = M3(); z0, z1 = 116.4, 125.0
    for x0, x1 in ((-9.1, -3.0), (3.0, 9.1)): g.block(x0, x1, z0, z1 - .0, -.6, 4.05)
    g.block(-3.05, 3.05, z0, z0 + .8, -.6, 4.0); g.block(-9.1, 9.1, z0, z1 + .3, 3.55, 4.08); S.put("tuff", "Neptune's grotto", g, about="the grotto under the last cascade")
    S.put("rock", "Neptune's seat", M3().rings([[(r * math.cos(t) * (1 + .12 * math.sin(5 * t)), y, 122.6 + r * .8 * math.sin(t)) for t in (2 * PI * i / 12 for i in range(12))] for r, y in ((1.9, -.6), (1.6, .6), (1.1, 1.35))])); S.part("Neptune", statue((0, 1.35, 122.8), kind="man", style="greek", outfit="hero", pose="enthroned", stone="sandstone", scale=1.15, seed=12, face=FACE_PZ, hold={"R": "items/tools/trident"}), "Neptune before his grotto")
    S.part("grotto fall", flow([[x, 4.12, z1 + .3, 0] for x in (-5.9, 5.9)], kind="fall", w=5.6, h=3.6, out=.9)); S.part("grotto water", flow([[0, 4.12, (z0 + z1) / 2, 0]], kind="sheet", r=7.6, h=4.2, run=[0, 1]))


def giant():
    """the giant's pool: Enceladus under the rocks, throwing his jet; the fall behind him; the way up on both sides"""
    for s in (1, -1):
        n = 61; run = (37 - 1.5) / 2 / n; h = (YV - YR) / 2 / n; z = -86.0
        climb(S, "steps", "giant's steps", (s * 21, z), (0, -1), 3, YR, YR + n * h, n, run, soffit=.6, railing=False); S.put("steps", "giant's landings", M3().block(*sorted((s * 19.5, s * 22.5)), z - n * run - 1.5, z - n * run, YR + n * h - .6, YR + n * h), walked=True); climb(S, "steps", "giant's steps", (s * 21, z - n * run - 1.5), (0, -1), 3, YR + n * h, YV, n, run, soffit=.6, railing=False)
        c = M3(); [c.rings([[(x, y, q) for q, y in ((-85.6, YR - 2), (-85.6, YR + 1), (-123.2, YV + 1), (-123.2, YR - 2))] for x in sorted((s * (v - .3), s * (v + .3)), reverse=True)]) for v in (19.2, 22.8)]; S.put("tuff", "giant's cheeks", c)
    pool = [(13 * math.cos(t) * (1 - .1 * math.cos(4 * t)), -95 + 7.6 * math.sin(t) * (1 - .1 * math.cos(4 * t))) for t in (2 * PI * i / 40 for i in range(40))]; out = [(x * 1.06, -95 + (z + 95) * 1.08) for x, z in pool]
    S.put("steps", "giant's terrace", slab([(-25, -102.5), (25, -102.5), (25, -81), (-25, -81)], YR - 3, YR, [out[::-1]]), walked=True); S.put("tuff", "giant's rim", slab(out, YR - 1, YR + .5, [pool[::-1]]), walked=True); S.put("tuff", "giant's bed", slab(pool, YR - 1, YR - .4)); S.part("giant's water", flow([[0, YR + .25, 0, 0]], kind="basin", pts=[r4(v) for q in pool for v in q]))
    R = random.Random(9); m = M3()
    for j in range(11):             # the rock wall, in lumps up to the court above
        t = j / 10; y = YR - 1 + (YV - YR - 1.2) * t; z = -101.5 - 20 * t
        for i in range(11):
            x = -17.5 + 3.5 * i + R.uniform(-.8, .8)
            if abs(x) < 4.2 and j < 3: continue                       # (the giant's head)
            g = 2.6 + R.uniform(-.5, .7)
            if abs(x) < 2.4 and j > 1: y_, g = y - 1.1, 2.1
            else: y_ = y + R.uniform(-.5, .5)
            m.rings([[(x + g * k * math.cos(w) * (1 + .22 * math.sin(3 * w + i)), y_ + v * g, z + g * k * math.sin(w) * (1 + .2 * math.cos(2 * w + j))) for w in (2 * PI * q / 9 for q in range(9))] for v, k in ((-1.2, .9), (-.1, 1.05), (.55, .8), (.8, .35))])
    m.rings([[(x, y, z) for z, y in ((-101.5, YR - 3), (-124, YR - 3), (-124, YV - .4), (-122.4, YV - .4), (-101.5, YR + .4))] for x in (19, -19)]); m.block(-2.3, 2.3, -102.5, -99.2, YR - 1, YR + .35); S.put("rock", "giant's rocks", m, about="the rocks heaped on the giant")
    f = M3(); G = 1.9     # the face: brow, cheeks, nose, the mouth that throws the jet
    f.rings([[(x * w * G, y * G, z * G) for x, z in ((-1, -.9), (1, -.9), (.95, d * .55), (.5, d), (-.5, d), (-.95, d * .55))] for y, w, d in ((-.2, .55, .35), (.3, .85, .72), (1.0, 1.15, .9), (1.75, 1.2, .86), (2.3, 1.1, .8), (2.9, .8, .45), (3.2, .4, .1))])
    f.rings([[(x * G, y * G, z * G) for x, z in ((-w, .6), (w, .6), (w * .5, d), (-w * .5, d))] for y, w, d in ((1.18, .3, .95), (1.28, .34, 1.28), (1.9, .17, 1.05), (2.05, .14, .9))])
    f.block(-.85 * G, .85 * G, .55 * G, 1.04 * G, 1.98 * G, 2.2 * G); [f.block(*sorted((s * .3 * G, s * .74 * G)), .5 * G, .93 * G, 1.62 * G, 1.8 * G) for s in (1, -1)]; f.rings([[(r * math.cos(t) * G, .78 * G + r * .6 * math.sin(t) * G, z * G) for t in (2 * PI * i / 12 for i in range(12))] for r, z in ((.5, .6), (.5, .98), (.32, 1.02), (.3, .7))], caps=False)
    S.put("rock", "giant's head", f, [SITE.place(0, YR + .2, -100.6)], about="THE GIANT'S HEAD, Enceladus, struck down by the gods under a heap of rock; out of his mouth a jet of 12 m")
    S.part("giant's jet", flow([[0, YR + 1.7, -98.6, 0]], kind="spray", h=12, r=.12, out=2.2, drop=1.6, n=9, spread=.9)); ys = [YV - .6 - 2.02 * i for i in range(10)]; S.part("rocks' falls", flow([[0, y, -120.8 + 2.0 * i, 0] for i, y in enumerate(ys[:8])], kind="fall", w=3.4, h=2.1, out=1.0))


def grotto():
    """the court of the trick fountains and the grotto under the Octagon's terrace"""
    b = [(8.8 * math.cos(t) * (1 - .12 * math.cos(6 * t)), -132 + 4.2 * math.sin(t) * (1 - .12 * math.cos(6 * t))) for t in (2 * PI * i / 48 for i in range(48))]; o = [(x * 1.07, -132 + (z + 132) * 1.12) for x, z in b]
    S.put("steps", "trick fountains' court", slab([(-26, -145), (26, -145), (26, -123), (-26, -123)], YV - 1.5, YV, [o[::-1]]), walked=True, about="the court where hidden jets wet the visitor"); S.put("tuff", "Artichoke basin", slab(o, YV - 1.2, YV + .5, [b[::-1]]), walked=True, about="THE ARTICHOKE BASIN"); S.put("tuff", "Artichoke's bed", slab(b, YV - 1.2, YV - .4)); S.part("Artichoke water", flow([[0, YV + .25, 0, 0]], kind="basin", pts=[r4(v) for q in b for v in q]))
    a = M3()
    for j in range(4):
        for i in range(10): w = 2 * PI * (i + j / 2) / 10; d, e = (math.cos(w), math.sin(w)), (-math.sin(w), math.cos(w)); a.rings([[(d[0] * r + e[0] * u, YV + y, -132 + d[1] * r + e[1] * u) for u, r, y in ((-.28 + .05 * j, .5 - .09 * j, .1 + .33 * j), (.28 - .05 * j, .5 - .09 * j, .1 + .33 * j), (.0, .95 - .16 * j, .75 + .36 * j))] for _ in (0,)] + [[(d[0] * (r - .09) + e[0] * u, YV + y, -132 + d[1] * (r - .09) + e[1] * u) for u, r, y in ((-.28 + .05 * j, .5 - .09 * j, .1 + .33 * j), (.28 - .05 * j, .5 - .09 * j, .1 + .33 * j), (.0, .95 - .16 * j, .75 + .36 * j))]])
    a.lathe([(.6, -.5 + YV), (.6, YV + .2), (.4, YV + 1.3), (.1, YV + 1.9)], 12, 0, -132); S.put("rock", "artichoke", a, about="a stone artichoke, a jet from every leaf"); S.part("artichoke's jets", flow([[0, YV + 1.3, -132, 0]], kind="ring", count=12, r=.5, out=3.0, h=2.4, drop=1.1, wide=.05, n=3, spread=.2)); S.part("artichoke's jet", flow([[0, YV + 1.9, -132, 0]], kind="spray", h=5, r=.08, n=7, spread=.6))
    Z = -145.0
    S.add("tuff", "grotto's front", {"type": "wall", "width": 23, "height": r4(YO - YV), "thickness": 1.4, "tiers": [{"openings": [op(x, 2.9, 0, 3.4, ROUND, glass=False) for x in (-8.4, -4.2, 0, 4.2, 8.4)]}]}, "the grotto's five arches, Pan among them with his pipes", [[0, YV, Z - .7, 0]])
    S.put("rock", "grotto", M3().block(-11.5, 11.5, -156, -155, YV - 1, YO - .3).block(-11.5, -10.6, -155.1, -146.3, YV - 1, YO - .3).block(10.6, 11.5, -155.1, -146.3, YV - 1, YO - .3)); S.put("steps", "grotto's floor", slab([(-11, -155.5), (11, -155.5), (11, -144.9), (-11, -144.9)], YV - .9, YV - .005), walked=True)
    S.put("rock", "Pan's seat", M3().block(-.7, .7, -153.6, -152.4, YV, YV + .9)); S.part("Pan", statue((0, YV + .9, -152.6), kind="man", style="greek", outfit="hero", pose="seated", stone="sandstone", scale=1.1, seed=77, face=FACE_PZ), "Pan in his grotto")
    for s in (1, -1):
        climb(S, "steps", "grotto's steps", (s * 15.5, Z + 40 * .3 - 11.5), (0, -1), 7.6, YV, YO, 40, .3, soffit=0, railing=False, about="the steps up to the Octagon" if s > 0 else None); S.put("tuff", "grotto's flanks", M3().block(*sorted((s * 19.4, s * 40)), -157.2, Z + .1, YV - 1.4, YO - .02).block(*sorted((s * 11.45, s * 12.0)), -156.6, Z + 1.0, YV - 1, YO + .9).block(*sorted((s * 19.3, s * 19.9)), -156.6, Z + 1.0, YV - 1, YO + .9))
    S.put("steps", "upper terrace", slab([(-40, -157.01 - 9), (40, -157.01 - 9), (40, -156.99), (11.5, -156.99), (11.5, Z + .0), (-11.5, Z + .0), (-11.5, -156.99), (-40, -156.99)], YO - .35, YO), walked=True)
    b_ = Bars(.09); [b_.line((x, YO, Z - .25), (x, YO + 1.05, Z - .25)) for x in [-11.2 + .56 * i for i in range(41)]]; S.put("tuff", "terrace's balusters", b_); S.put("tuff", "terrace's rail", M3().block(-11.4, 11.4, Z - .45, Z - .05, YO + 1.0, YO + 1.18))


OUT = [(17.2, 36), (36.3, 15.5), (36.3, -15.5), (17.2, -36), (-17.2, -36), (-36.3, -15.5), (-36.3, 15.5), (-17.2, 36)]              # the Octagon's outline and its court, about its middle
IN = [(5, 12.3), (12.3, 5), (12.3, -5), (5, -12.3), (-5, -12.3), (-12.3, -5), (-12.3, 5), (-5, 12.3)]
FL = [YO, YO + 10.4, YO + 20.8, YO + 31.2]                                                                                         # its floors and its roof


def octagon():
    O = lambda P, k=1.0: [(x * k, z * k + ZO) for x, z in P]; stairs = [(21.5, ZO + 17.5, PI * .75), (-21.5, ZO - 17.5, -PI * .25)]; RC = 1.95
    core = lambda x, z, a, r=RC * .97: [(x + r * math.sin(a + PI / 4 * (i + .5)), z + r * math.cos(a + PI / 4 * (i + .5))) for i in range(8)]
    for k, y in enumerate(FL):
        H = [O(IN, .985)[::-1]] + ([core(*s)[::-1] for s in stairs] if k else []); S.put("steps", "Octagon's floors", slab(O(OUT, .985 if k < 3 else 1.0)[::1], y - (.8 if k else 3), y, H), walked=True, about="the Octagon's floors and its roof, a terrace one walks on" if k == 0 else None)
    S.put("steps", "Octagon's court", slab(O(IN, 1.0), YO - 3, YO - .02), walked=True)
    for k in range(3):
        y, h = FL[k], FL[k + 1] - FL[k] - .8
        for nm, P, t, face in (("outer", OUT, 2.2, 1), ("court", IN, 1.3, -1)):
            for i in range(8):
                a, b = P[i], P[(i + 1) % 8]; L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); n = n if (n[0] * a[0] + n[1] * a[1]) * face > 0 else (-n[0], -n[1]); off = t / 2; w = L if nm == "outer" else L + 1.0
                m = [(a[j] + b[j]) / 2 - n[j] * off for j in (0, 1)]; c = (3 if nm == "outer" else 1); wd = (5.2, 5.6, 5.2)[k] if nm == "outer" else 5.0; gap = L / c * .92; spr = h - wd / 2 - 1.5
                S.add("tuff" if k < 2 else "ashlar", f"Octagon's {nm} wall {k + 1}", {"type": "wall", "width": r4(w - (.02 if nm == "outer" else 0)), "height": r4(h + .02), "thickness": t, "tiers": [{"openings": [op((q - (c - 1) / 2) * gap, wd if L > 24 or nm != "outer" else wd, 0 if k == 0 or nm == "court" else 1.1, spr, ROUND, glass=False) for q in range(c)]}]}, ("THE OCTAGON, built of rough tuff as if grown out of the rock; its upper storey an open gallery" if k == 0 and nm == "outer" and i == 0 else None), [[r4(m[0]), y, r4(m[1] + ZO), r4(math.atan2(n[0], n[1]))]])
        p = M3().box(0, 0, 2.4, 2.4, 0, h + .02); S.put("tuff", "Octagon's piers", p, [SITE.place(23.5 * math.sin(a), y, ZO + 23.5 * math.cos(a), a) for a in (PI / 8 * (i + .0) for i in range(16)) if all(math.hypot(23.5 * math.sin(a) - q[0], 23.5 * math.cos(a) + ZO - q[1]) > 4.5 for q in stairs)])
        co = M3(); [co.box(x * 1.0, z + ZO, 3.4, 3.4, y - (.0 if k else 2), y + h + .75) for x, z in OUT]; S.put("tuff" if k < 2 else "ashlar", "Octagon's corner piers", co)
        r = M3(); r.rings([[(x * q, yy, z * q + ZO) for x, z in OUT[::-1]] for q, yy in ((.97, y + h - .5), (1.02, y + h - .45), (1.035, y + h + .25), (1.035, y + h + .55), (.97, y + h + .6))], loop=True); S.put("ashlar", "Octagon's string courses", r, cantilever=True)
    turret(lambda n, d, about=None: S.add("steps" if "stair" in n else "ashlar", n, d, "one of two winding stairs" if about else None), FL, [RC] * 4, places=stairs, name="Octagon ")
    for P, s, nm in ((OUT, .985, "outer"), (IN, 1.06, "court")):
        m, b = M3(), Bars(.13); Q = O(P, s)
        for a, q in zip(Q, Q[1:] + Q[:1]):
            L = math.dist(a, q); n = max(1, round(L / .45)); [b.line((a[0] + (q[0] - a[0]) * i / n, FL[3], a[1] + (q[1] - a[1]) * i / n), (a[0] + (q[0] - a[0]) * i / n, FL[3] + 1.0, a[1] + (q[1] - a[1]) * i / n)) for i in range(n)]; e = ((q[1] - a[1]) / L * .2, -(q[0] - a[0]) / L * .2); m.rings([[(c[0] + g * e[0], yy, c[1] + g * e[1]) for g, yy in ((-1, FL[3] + .95), (1, FL[3] + .95), (1, FL[3] + 1.15), (-1, FL[3] + 1.15))] for c in (a, q)])
        S.put("ashlar", "roof's rails", m); S.put("ashlar", "roof's balusters", b)
    S.air("Octagon", O(OUT, .9), YO, FL[3] - .8, hole=O(IN, 1.1))


def pyramid():
    z = ZO + 24.5; y0 = FL[3]; y1 = YO + 58.6; a = 7.6; m = M3()
    m.rings([[(x * w, y, z + v * w) for x, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((y0 - .02, a), (y0 + 2.2, a), (y0 + 2.4, a - .5), (y0 + 2.5, a - .9), (y1 - .6, 1.75), (y1 - .5, 2.3), (y1, 2.3))]); S.put("ashlar", "pyramid", m, about="THE PYRAMID on the valley side of the Octagon, put up in 1713-17 to carry the statue")
    r = M3(); L = lambda y: a - .9 + (1.75 - a + .9) * (y - y0 - 2.5) / (y1 - y0 - 3.1)
    for i in range(1, 9): y = y0 + 2.5 + (y1 - y0 - 3.1) * i / 9; w = L(y); r.rings([[(x * (w + d), yy, z + v * (w + d)) for x, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for d, yy in ((-.2, y - .2), (.16, y - .12), (.14, y + .2), (-.25, y + .25))], loop=True)
    S.put("tuff", "pyramid's courses", r); p = M3().rings([[(x * w, y, z + v * w) for x, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((y1 - .01, 1.75), (y1 + .5, 1.75), (y1 + .6, 1.5), (y1 + 3.0, 1.45), (y1 + 3.1, 1.8), (YO + 62.25, 1.8))]); S.put("ashlar", "statue's pedestal", p)
    S.part("Hercules", statue((0, YO + 62.25, z), kind="man", style="greek", outfit={"bare": True}, pose="hand on hip left", stone="copper", scale=4.63, seed=5, face=FACE_PZ, hold={"L": "items/weapons/club"}, grip={"L": "point down"}), "HERCULES resting on his club after his labours, after the Farnese statue: 8.25 m of beaten copper, green with age")


if __name__ == "__main__":
    land(); cascades(); neptune(); giant(); grotto(); octagon(); pyramid(); S.first("hill")
    S.write("THE HERCULES AND THE CASCADES at Wilhelmshöhe above Kassel (Giovanni Francesco Guerniero for Landgrave Karl of Hesse, 1701-17): on the crest of the hill the Octagon, a castle of rough tuff round a court, on it a pyramid and on that a copper Hercules, 70.5 m in all; before it the grotto of the trick fountains, the Artichoke basin, the giant Enceladus under his rocks throwing a jet, and down the slope 250 m of cascades in three lanes to Neptune's basin. Steps lead up beside the water. "
            "The outlines, basins and steps (c) OpenStreetMap contributors, ODbL 1.0, the hill from open terrain tiles; estimated: the levels, the Octagon's storeys and rooms, the pyramid, the figures; the hill is let down to the level at its edges. Not built: the Aqueduct, the Devil's Bridge, the Great Fountain and the palace further down the park.",
            {"grass": {"pattern": "materials/grass", "palette": "lawn"}, "tuff": {"pattern": "stone/rubble", "palette": "trachyte"}, "rock": ("#77736a", "#625e56"), "ashlar": {"pattern": "stone/ashlar", "palette": "trachyte"}, "steps": ("#99917f", "#877f6e"), "leaves": ("#4f6b35", "#425a2c"), "fir": ("#2f4a30", "#263d27"), "wood": ("#5b4c3a", "#4b3e2f")},
            era="1717", region="Kassel, Germany", railing={"type": "iron"}, signature=["Hercules", "pyramid", "Octagon's outer wall 1", "cascades' steps"])
