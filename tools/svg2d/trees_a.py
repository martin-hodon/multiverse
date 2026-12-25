"""trees_a.py -- 2D pictures of broadleaf trees (forest, park, orchard and flowering trees): plants/trees/<id>.
Conifers, palms, shrubs, vines, cacti and extinct plants are in trees_b.py; helpers in treelib.py.
Each tree stands whole on GROUND: its bark and branching, the crown's silhouette (the main mark at icon size), its leaf
form at the crown's rim, and the fruit or flowers it is known by."""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, poly
from producelib import stamp, oval, ell, pathd, clipd
from treelib import (TITLES, keys, fit, G, crown, clump, wood, tube, trunk, balls, flowers, leaves, edge, inside, cluster, bark_lines, loop,
                     ell_pts, cloud_d, strand_d, curve, rnd, masses, rim_leaves, rim_compound, pompoms, centroid, compounds, clusters, dots)


def A(id_, title=None, k=None):
    """register plants/trees/<id_>; k: drawn scaled by k about the foot (a tree too big for the frame)"""
    reg = asset("plants/trees/" + id_, title or TITLES[id_], three_d="plants/trees/" + id_)
    if not k: return reg
    def wrap(fn):
        def scaled(p):
            with fit(p, k): fn(p)
        scaled.__doc__ = fn.__doc__
        reg(scaled)
        return fn
    return wrap


def fissures(xs, y0, y1, col, w=1.8, wig=2):
    """bark furrows: wavy vertical strokes at xs from y0 up to y1"""
    def m(p):
        bark_lines(p, [[(x, y0 - 2), (x + wig, (y0 + y1) / 2 + 4), (x - wig * .5, y1)] for x in xs], col, w)
    return m


def hanging(p, pts, L, col="#5a4a30", w=1.6):
    """stalks from points down L (fruit hung under the crown)"""
    p.stroke(" ".join("M%s,%s l%s,%s" % (f(x), f(y - L), f(1), f(L)) for x, y in pts), col, w)


# ---- forest and park trees -----------------------------------------------------------------------------------------------
@A("oak", k=0.95)
def oak(p):
    """the pedunculate oak: a short massive bole forking low into crooked limbs, a broad irregular dome in lobes;
    lobed leaves at the rim, acorns in cups"""
    p.shadow(128, 210)
    bark, lf = "#6d6457", "#557d2c"
    wood(p, [tube([(124, G), (120, 200), (126, 172)], 36, 26, .7),
             tube([(122, 178), (100, 160), (72, 150), (50, 126)], 22, 9, flat=False),
             tube([(130, 176), (154, 156), (186, 148), (210, 124)], 22, 9, flat=False),
             tube([(126, 176), (136, 140), (126, 100)], 18, 8, flat=False)], bark,
         marks=fissures([114, 126, 136], 230, 186, shade(bark, -.45)))
    masses(p, [(78, 92, 50, 40, -.12), (176, 84, 52, 42, -.12), (128, 58, 58, 40, -.06), (52, 128, 32, 24), (206, 120, 32, 26),
               (100, 110, 46, 34), (160, 114, 48, 34)], lf, seed=3, fringe=("oak", None, 22, 3))
    for x, y in [(70, 140), (148, 136), (196, 140)]:
        oval(p, x, y + 3, 4, 5.5, "#a08a40", width=2); p.path("M%s,%s a5,4 0 0 1 10,0 z" % (f(x - 5), f(y)), "#6e5a30", width=2)


@A("beech", k=0.93)
def beech(p):
    """the beech: a smooth elephant-grey bole with a flared foot, low limbs sweeping out and down, and a great massive dome,
    wider than tall, its sides sweeping nearly to the ground"""
    p.shadow(128, 236)
    bark, lf = "#9a9a92", "#5a8c36"
    wood(p, [tube([(128, G), (126, 200), (128, 150)], 34, 24, .7),
             tube([(124, 176), (92, 164), (62, 164), (44, 156)], 14, 6, flat=False),
             tube([(132, 172), (164, 160), (194, 160), (212, 152)], 14, 6, flat=False)], bark, dark=-.18,
         marks=lambda p: bark_lines(p, [[(118, 214), (124, 210)], [(134, 200), (138, 198)], [(120, 186), (126, 184)]], shade(bark, -.3), 2))
    masses(p, [(128, 86, 106, 56, -.1), (40, 152, 32, 26), (216, 152, 32, 26), (76, 118, 52, 38), (180, 118, 52, 38), (128, 70, 70, 40),
               (128, 124, 44, 24)], lf, seed=5, fringe=("oval", None, 16, 3), round_=.75)


@A("birch")
def birch(p):
    """the silver birch: a slender white bole with black marks, thin ascending limbs, and a light, open, oval crown of
    fine weeping twigs hung with small leaves, the white bole showing through"""
    p.shadow(128, 130)
    bark, lf = "#ece9e0", "#8aac40"
    def marks(p):
        bark_lines(p, [[(118 + (i * 7) % 11, 226 - i * 12), (124 + (i * 5) % 9, 225 - i * 12)] for i in range(13)], "#2a2622", 3.4)
        bark_lines(p, [[(114, 228), (118, 214)], [(136, 228), (133, 210)], [(124, 230), (126, 220)]], "#2a2622", 4.4)
        bark_lines(p, [[(132, 110), (136, 106)], [(116, 92), (113, 95)], [(126, 64), (130, 62)]], "#2a2622", 2.4)
    wood(p, [tube([(126, G), (124, 170), (130, 110), (128, 56)], 17, 3, .5),
             tube([(127, 150), (100, 122), (80, 90)], 7, 2.5, flat=False),
             tube([(129, 132), (156, 104), (176, 72)], 7, 2.5, flat=False),
             tube([(128, 100), (110, 78), (102, 58)], 5, 2, flat=False), tube([(129, 88), (146, 70), (154, 54)], 5, 2, flat=False)],
         bark, marks=marks, dark=-.14)
    rng = random.Random(8)
    tw, br, lv = [], [], ([], [])
    for k in range(40):
        a = rng.uniform(0, 2 * math.pi)
        rr = math.sqrt(rng.uniform(.03, 1))
        x, y = 128 + 72 * rr * math.cos(a), 64 + 50 * rr * math.sin(a)
        br.append("M%d,%dL%d,%d" % (128 + (x - 128) * .45, y + 18 + rr * 6, x, y))
        L = rng.uniform(24, 46) * (1.15 - .45 * (y - 18) / 104)
        dx = (x - 128) * .1
        tw.append("M%d,%dq%d,%d %d,%d" % (x, y, dx * 1.6, L * .3, dx, L))
        for j, s in enumerate((.22, .4, .58, .76, .94)):
            px, py = x + dx * s * 1.1, y + L * s
            sd = 1 if (k + j) % 2 else -1
            ang = math.radians(90 + sd * 40)    # pointing down and out
            ux, uy = math.cos(ang), math.sin(ang)
            q = [(px, py), (px + ux * 4.5 - uy * 2.6, py + uy * 4.5 + ux * 2.6), (px + ux * 10, py + uy * 10), (px + ux * 4.5 + uy * 2.6, py + uy * 4.5 - ux * 2.6)]
            lv[(k + j) % 2].append("M" + "L".join("%d,%d" % v for v in q) + "Z")
    p.raw('<path d="%s" fill="none" stroke="#5a4636" stroke-width="1.3" stroke-linecap="round"/>' % "".join(br))
    p.raw('<path d="%s" fill="none" stroke="#4a3a2c" stroke-width="1" stroke-linecap="round"/>' % "".join(tw))
    for d, c in ((lv[0], shade(lf, -.14)), (lv[1], shade(lf, .06))):
        p.raw('<path d="%s" fill="%s" stroke="%s" stroke-width="1" stroke-linejoin="round"/>' % ("".join(d), c, outline(lf)))


@A("linden", k=0.91)
def linden(p):
    """the lime: a tall straight bole, a high dense crown like a tall dome; heart-shaped leaves, pale yellow flower
    clusters hanging from their wing-like bracts"""
    p.shadow(128, 170)
    bark, lf = "#7c7666", "#4f8a34"
    wood(p, [tube([(128, G), (127, 180), (128, 130)], 24, 16, .6)], bark, marks=fissures([122, 130, 136], 230, 180, shade(bark, -.4)))
    _, rim = crown(p, [(128, 12), (176, 40), (206, 100), (194, 158), (154, 180), (128, 172), (100, 180), (62, 158), (50, 100), (80, 40)],
                   lf, n=24, seed=6, jit=.25, round_=.8, clumps=[(94, 128, 36), (160, 120, 40), (128, 76, 34)])
    leaves(p, "heart", [(x, y, a) for x, y, a in edge(rim, 3, out=.02, seed=1)], shade(lf, -.05), 15, width=1.5)
    for x, y in [(86, 96), (150, 70), (172, 138), (110, 150), (140, 112)]:
        p.leaf((x, y), (x + 10, y + 14), 6, "#cfd58a", width=1.4)
        balls(p, [(x + 2, y + 10), (x + 6, y + 13), (x - 2, y + 14)], 2.6, "#efe6a0", width=1.2, gloss=0)


@A("maple")
def maple(p):
    """the Norway maple in autumn: a straight bole forking into ascending limbs, a dense round even crown; big
    five-lobed leaves turned orange and red"""
    p.shadow(128, 200)
    bark, lf = "#5f5850", "#e0702a"
    wood(p, [tube([(128, G), (127, 190), (128, 150)], 24, 18, .6), tube([(126, 160), (108, 136), (96, 110)], 14, 6, flat=False),
             tube([(130, 158), (150, 132), (160, 108)], 14, 6, flat=False)], bark, marks=fissures([122, 132], 230, 180, shade(bark, -.4)))
    masses(p, [(80, 100, 50, 44, -.12), (176, 98, 50, 44, -.12), (128, 64, 62, 48, -.06), (128, 128, 70, 34), (104, 96, 40, 32, .06),
               (156, 92, 40, 32, .06)], lf, seed=8, fringe=("maple", "#c8401e", 22, 2), light=.3)
    leaves(p, "maple", [(88, 70, -20), (168, 60, 25), (128, 40, 0), (54, 112, -60), (204, 108, 60), (150, 140, 160)], "#d8501e", 22, width=1.6)
    leaves(p, "maple", [(110, 90, 10), (150, 118, -15), (96, 132, 20), (176, 84, 30)], "#f0c040", 20, width=1.6)


@A("ash", k=0.9)
def ash(p):
    """the common ash: a tall straight pale grey bole, an open airy dome of few stout limbs curving up at their ends;
    compound leaves of paired leaflets; bunches of hanging keys"""
    p.shadow(128, 190)
    bark, lf = "#8a8a80", "#5a8a3a"
    wood(p, [tube([(128, G), (127, 180), (128, 120)], 22, 16, .5),
             tube([(127, 140), (96, 120), (66, 104), (52, 78)], 14, 5, flat=False),
             tube([(129, 136), (162, 116), (192, 100), (204, 72)], 14, 5, flat=False),
             tube([(128, 124), (130, 90), (128, 50)], 12, 5, flat=False)], bark, dark=-.2,
         marks=lambda p: bark_lines(p, [[(122, 226), (126, 200), (122, 180)], [(132, 228), (130, 196)], [(124, 210), (132, 200)], [(124, 190), (131, 184)]], shade(bark, -.35), 1.6))
    blobs = [(58, 76, 36, 30), (200, 70, 36, 32), (128, 44, 44, 30), (90, 102, 34, 24), (168, 96, 34, 24)]
    for i, (x, y, rx, ry) in enumerate(blobs):
        rim = loop(ell_pts(x, y, rx, ry, 10), 9, i)
        rim_compound(p, rim, shade(lf, -.1), L=30, every=2, n=4, w=8, seed=i, skip_below=y + ry * .4, kind="point")
    masses(p, [b + (k,) for b, k in zip(blobs, (-.1, -.1, -.06, 0, 0))], lf, seed=2, clumps=False)
    keys(p, [(70, 106), (182, 104), (130, 64), (100, 116), (160, 112)], "#c8b870", L=20, w=4, n=7, seed=1)


@A("elm")
def elm(p):
    """the field elm: a tall vase -- a straight bole forking high into steep limbs that arch out, a billowing crown in
    lobes, broadest at the top"""
    p.shadow(128, 160)
    bark, lf = "#6c6254", "#4a7a30"
    wood(p, [tube([(128, G), (127, 200), (128, 182)], 24, 20, .5),
             tube([(124, 186), (100, 140), (70, 90), (46, 60)], 14, 5, flat=False),
             tube([(132, 186), (156, 140), (186, 90), (210, 60)], 14, 5, flat=False),
             tube([(126, 184), (112, 130), (100, 70)], 12, 4, flat=False),
             tube([(130, 184), (144, 130), (156, 70)], 12, 4, flat=False)], bark, marks=fissures([122, 128, 134], 230, 190, shade(bark, -.4)))
    masses(p, [(50, 60, 34, 26, -.1), (206, 58, 34, 26, -.1), (90, 46, 36, 26, -.06), (166, 46, 36, 26, -.06), (128, 40, 40, 24),
               (76, 84, 24, 18), (180, 82, 24, 18), (128, 66, 36, 22), (34, 82, 16, 14), (222, 80, 16, 14)], lf, seed=11,
           fringe=("oval", None, 13, 3))


@A("hornbeam")
def hornbeam(p):
    """the hornbeam: a smooth silver-grey fluted trunk, its ridges like muscles; a dense oval crown of pleated toothed
    leaves; hanging chains of three-lobed seed bracts"""
    p.shadow(128, 180)
    bark, lf = "#8e8e88", "#4e8434"
    wood(p, [tube([(128, G), (128, 186), (127, 150)], 26, 20, .5)], bark, dark=-.18,
         marks=lambda p: bark_lines(p, [[(x, 230), (x + 3, 200), (x - 1, 160)] for x in (120, 127, 135)], shade(bark, -.25), 3))
    masses(p, [(128, 92, 58, 78, -.06), (106, 118, 36, 40), (150, 110, 36, 42), (128, 64, 38, 34)], lf, seed=12,
           fringe=("oval", None, 14, 2), round_=.8)
    for x, y in [(86, 150), (164, 152), (128, 128), (176, 92), (92, 88)]:
        p.stroke("M%s,%s l0,24" % (f(x), f(y)), "#7a7a4a", 1.4)
        for k in range(4):
            leaves(p, "lance", [(x - 1, y + 6 + k * 5, -150), (x + 1, y + 6 + k * 5, 150)], "#c8d090", 9, vein=False, width=1.1)


@A("alder")
def alder(p):
    """the black alder of riverbanks: a straight dark trunk to a narrow, conical, dark crown; round blunt leaves;
    little woody cones and hanging catkins"""
    p.shadow(128, 140)
    bark, lf = "#4e4640", "#3c6a2e"
    wood(p, [tube([(128, G), (128, 160), (128, 40)], 18, 6, .5)], bark, marks=fissures([123, 132], 230, 170, shade(bark, -.4)))
    masses(p, [(128, 52, 30, 36, -.06), (128, 96, 46, 38, -.04), (128, 142, 60, 38), (96, 168, 30, 22), (162, 166, 32, 22)], lf,
           seed=13, fringe=("round", None, 13, 2))
    for x, y in [(98, 150), (150, 110), (170, 160), (112, 92)]:
        p.stroke("M%s,%s l3,10" % (f(x), f(y)), "#3a2a20", 1.5)
        oval(p, x + 4, y + 14, 3.6, 5, "#4a3624", width=1.6)
    for x, y in [(80, 130), (176, 132)]:
        p.limb((x, y), (x + 2, y + 24), 5, 3, "#8a5a3a", width=1.8)


@A("poplar", k=0.93)
def poplar(p):
    """the Lombardy poplar: a narrow green column, its branches steep up close to the trunk from near the ground"""
    p.shadow(128, 90)
    bark, lf = "#6a6458", "#4e8434"
    wood(p, [tube([(128, G), (128, 190)], 16, 12, .6)], bark)
    _, rim = crown(p, [(128, 8), (146, 40), (156, 110), (152, 170), (140, 206), (128, 212), (114, 206), (102, 170), (100, 110), (110, 40)],
                   lf, n=28, seed=14, jit=.25, round_=.75, off=(6, 6), clumps=[(122, 80, 20), (134, 130, 22), (120, 170, 20)],
                   lights=[(116, 60, 10, 30)])
    leaves(p, "heart", edge(rim, 3, seed=2), shade(lf, -.06), 11, width=1.3, vein=False)


@A("willow")
def willow(p):
    """the weeping willow: a short leaning ridged bole, heavy limbs arching out, from them long thin shoots of narrow
    pale leaves falling in curtains to the ground"""
    p.shadow(128, 220)
    bark, lf = "#6e6455", "#93ae5a"
    wood(p, [tube([(120, G), (122, 190), (132, 140)], 30, 20, .6), tube([(130, 150), (100, 110), (70, 80)], 16, 6, flat=False),
             tube([(132, 148), (164, 112), (196, 86)], 16, 6, flat=False), tube([(132, 144), (134, 100), (128, 60)], 12, 5, flat=False)],
         bark, marks=fissures([114, 122, 130], 230, 160, shade(bark, -.4)))
    crown(p, [(28, 120), (50, 60), (100, 26), (156, 26), (208, 60), (230, 120), (200, 120), (128, 110), (56, 120)], lf, n=16, seed=3,
          round_=.6, lights=[(100, 50, 40, 14)], clumps=[])
    r = random.Random(4)
    dk, lt = shade(lf, -.2), shade(lf, .12)
    for layer, col in ((0, dk), (1, lf), (2, lt)):
        ds = []
        for i in range(14 if layer < 2 else 6):
            x = 26 + (204 / (13 if layer < 2 else 5)) * i + layer * 7 + r.uniform(-3, 3)
            edge_y = 40 + 80 * ((x - 128) / 102) ** 2
            y = min(118, edge_y) - 6 + layer * 12 + r.uniform(-4, 4)
            L = (200 if abs(x - 128) < 70 else 186) - y + r.uniform(-14, 4) - layer * 14
            ds.append(strand_d(x, y, L, 13 - layer * 2, r.uniform(-4, 8)))
        p.raw('<g fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round">' % (col, outline(lf)) +
              "".join('<path d="%s"/>' % d for d in ds) + "</g>")


@A("plane", k=0.93)
def plane(p):
    """the London plane: a tall straight bole peeling in jigsaw patches of olive, cream and grey; a high broad open
    crown; maple-like leaves; bristly seed balls hanging on long stalks"""
    p.shadow(128, 200)
    bark, lf = "#a4a080", "#5f8f36"
    def marks(p):
        r = random.Random(3)
        for c in ("#e4dcb8", "#6e7a52", "#c8c0a0"):
            p.path(" ".join(rnd(smooth(ell_pts(116 + r.uniform(0, 22), 120 + i * 9 + r.uniform(-3, 3), r.uniform(4, 7), r.uniform(3, 6), 5), t=.8))
                            for i in range(4)), c, line=False)
    wood(p, [tube([(128, G), (127, 170), (128, 110)], 26, 18, .5),
             tube([(127, 130), (98, 108), (60, 92), (40, 70)], 14, 5, flat=False),
             tube([(129, 126), (160, 104), (196, 92), (218, 68)], 14, 5, flat=False),
             tube([(128, 114), (132, 80), (128, 46)], 12, 5, flat=False)], bark, marks=marks, dark=-.18)
    masses(p, [(56, 62, 40, 32, -.1), (196, 60, 42, 34, -.1), (128, 38, 52, 30, -.06), (86, 92, 38, 24), (170, 90, 40, 24),
               (34, 92, 22, 18), (222, 88, 22, 18)], lf, seed=15, fringe=("plane", None, 20, 3))
    pts = [(74, 138), (176, 134), (118, 128), (204, 120)]
    hanging(p, pts, 24)
    balls(p, pts, 7, "#8a6a3a", gloss=0)
    balls(p, [(x + dx, y + dy) for x, y in pts for dx, dy in ((-3, -2), (2, -3), (3, 2), (-2, 3), (0, 0))], 1, "#4a3420", line=False, gloss=0)


@A("walnut", k=0.82)
def walnut(p):
    """the walnut: a broad round-headed tree on a stout short pale trunk, its few big limbs spreading wide; long
    compound leaves; green husked nuts"""
    p.shadow(128, 220)
    bark, lf = "#8c8a84", "#46702e"
    wood(p, [tube([(128, G), (126, 196), (128, 168)], 32, 24, .6), tube([(124, 176), (92, 150), (52, 136), (30, 118)], 18, 6, flat=False),
             tube([(132, 174), (166, 150), (206, 136), (226, 118)], 18, 6, flat=False), tube([(128, 172), (126, 130), (128, 96)], 14, 6, flat=False)],
         bark, dark=-.2, marks=fissures([120, 130, 138], 230, 184, shade(bark, -.3)))
    blobs = [(62, 92, 50, 38), (194, 90, 50, 38), (128, 62, 60, 42), (96, 122, 44, 28), (164, 120, 44, 28)]
    for i, (x, y, rx, ry) in enumerate(blobs[:3]):
        rim_compound(p, loop(ell_pts(x, y, rx, ry, 10), 9, i), shade(lf, -.1), L=34, every=2, n=3, w=11, seed=i, skip_below=y)
    masses(p, [b + (k,) for b, k in zip(blobs, (-.1, -.1, -.05, 0, 0))], lf, seed=16)
    balls(p, [(70, 140), (92, 146), (176, 140), (196, 132), (140, 96)], 6.5, "#7a9a44")


@A("chestnut", k=0.91)
def chestnut(p):
    """the horse chestnut in May: a stout bole, a great high dome of heavy limbs; leaves of seven leaflets like a hand;
    upright white candles of flowers"""
    p.shadow(128, 210)
    bark, lf = "#6a5e52", "#4a7c2c"
    wood(p, [tube([(128, G), (126, 196), (128, 160)], 32, 24, .6), tube([(124, 170), (96, 152), (70, 150)], 16, 7, flat=False),
             tube([(132, 168), (162, 152), (188, 150)], 16, 7, flat=False)], bark,
         marks=fissures([118, 128, 138], 230, 176, shade(bark, -.4), wig=4))
    masses(p, [(128, 76, 94, 64, -.08), (66, 128, 40, 28), (190, 128, 40, 28), (128, 112, 60, 36)], lf, seed=17, n=24,
           fringe=("palmate", None, 26, 2))
    clusters(p, [((x, y + 16), 28) for x, y in [(70, 70), (110, 46), (150, 40), (190, 68), (90, 108), (168, 104), (130, 86), (56, 116), (206, 112)]],
             "#f8f4ea", 16, dark=-.1, up=True, eye="#e8a040")


@A("robinia", k=0.93)
def robinia(p):
    """the black locust: a tall gaunt tree, its grey-brown bark in deep criss-cross ridges; an open irregular crown of
    feathery compound leaves; hanging white racemes of pea flowers"""
    p.shadow(128, 180)
    bark, lf = "#6c6050", "#5a8a3a"
    def marks(p):
        bark_lines(p, [[(116 + (i % 2) * 4, 230 - i * 12), (136 - (i % 2) * 4, 220 - i * 12)] for i in range(8)], shade(bark, -.4), 1.6)
        bark_lines(p, [[(136 - (i % 2) * 4, 230 - i * 12), (116 + (i % 2) * 4, 220 - i * 12)] for i in range(8)], shade(bark, -.4), 1.6)
    wood(p, [tube([(128, G), (130, 170), (124, 120)], 22, 14, .5), tube([(126, 140), (98, 112), (70, 94), (54, 70)], 12, 4, flat=False),
             tube([(128, 132), (156, 110), (176, 84), (200, 70)], 12, 4, flat=False), tube([(124, 122), (118, 80), (130, 44)], 10, 4, flat=False)],
         bark, marks=marks)
    blobs = [(64, 70, 34, 26, -.08), (190, 62, 38, 28, -.08), (126, 40, 40, 26), (90, 100, 30, 20), (162, 94, 30, 22)]
    for i, (x, y, rx, ry, *_) in enumerate(blobs):
        rim_compound(p, loop(ell_pts(x, y, rx, ry, 10), 8, i), shade(lf, -.1), L=28, every=2, n=4, w=7, seed=i, skip_below=y)
    masses(p, blobs, lf, seed=18, clumps=False)
    clusters(p, [((x, y), 30) for x, y in [(60, 86), (100, 112), (150, 108), (184, 82), (120, 58), (208, 70), (80, 66)]], "#f8f6ec", 14,
             dark=-.1, stalk="#6a7a40", eye="#e8d060")


@A("ailanthus", k=.9)
def ailanthus(p):
    """the tree of heaven: smooth pale grey bark streaked lighter, few thick branches, long drooping compound leaves
    crowded at their ends; great clusters of red-tinged keys"""
    p.shadow(128, 190)
    bark, lf = "#8c887a", "#4e7e34"
    wood(p, [tube([(124, G), (126, 170), (128, 110)], 20, 14, .5), tube([(127, 130), (100, 100), (72, 82)], 12, 5, flat=False),
             tube([(128, 124), (156, 98), (186, 84)], 12, 5, flat=False), tube([(128, 112), (130, 70), (126, 46)], 10, 4, flat=False)],
         bark, dark=-.2, marks=lambda p: bark_lines(p, [[(122, 220), (124, 180)], [(132, 214), (131, 170)]], shade(bark, .3), 2))
    compounds(p, [(72, 82, -132), (72, 82, -40), (186, 84, 132), (186, 84, 40), (126, 46, -30), (126, 46, 40), (100, 100, -140),
                  (156, 98, 140)], shade(lf, -.08), L=58, n=6, w=12, kind="point")
    masses(p, [(72, 78, 28, 22), (186, 80, 28, 22), (126, 44, 28, 20)], lf, seed=19, clumps=False)
    keys(p, [(96, 90), (160, 88), (140, 56), (82, 96), (174, 94), (112, 60)], "#d4a85a", L=20, w=5, n=8, col2="#c0603a", twist=.5, seed=2)


@A("eucalyptus")
def eucalyptus(p):
    """the blue gum: a tall straight trunk shedding its bark in long strips to a smooth cream and grey skin; a high,
    thin, uneven crown of hanging sickle-shaped blue-green leaves in clumps"""
    p.shadow(128, 160)
    bark, lf = "#e0d8c4", "#7e9a82"
    def marks(p):
        for x, y, h in [(116, 200, 30), (134, 170, 26), (120, 140, 20), (132, 228, 18)]:
            p.shape([(x, y), (x + 8, y + 4), (x + 6, y + h), (x - 2, y + h - 6)], "#b49a76", line=False, t=.6)
    wood(p, [tube([(128, G), (126, 160), (130, 100), (128, 60)], 22, 10, .5),
             tube([(128, 120), (98, 90), (72, 62)], 10, 4, flat=False), tube([(129, 104), (160, 78), (188, 52)], 10, 4, flat=False),
             tube([(127, 88), (114, 56), (112, 30)], 8, 3, flat=False), tube([(129, 140), (164, 128), (190, 116)], 8, 3, flat=False)],
         bark, marks=marks, dark=-.15)
    masses(p, [(70, 56, 32, 24, -.06), (188, 48, 34, 24, -.06), (114, 30, 30, 20), (190, 108, 24, 18), (96, 84, 24, 16)], lf, seed=20,
           clumps=False, round_=.7)
    hang = [(x + dx, y + 8) for x, y in [(70, 56), (188, 48), (190, 108), (96, 84), (114, 30)] for dx in (-14, 0, 14)]
    leaves(p, "lance", [(x, y + 10, 180 + (x % 3 - 1) * 12) for x, y in hang], shade(lf, -.05), 22, width=1.5)


@A("tuliptree", k=0.9)
def tuliptree(p):
    """the tulip tree: a very tall, straight, columnar bole; a high narrow oval crown; odd four-lobed leaves cut square
    at the end; green-yellow tulip flowers with an orange band"""
    p.shadow(128, 150)
    bark, lf = "#7e7a6a", "#5a9038"
    wood(p, [tube([(128, G), (128, 120)], 22, 15, .5)], bark, marks=fissures([121, 128, 135], 230, 130, shade(bark, -.35)))
    _, rim = crown(p, [(128, 10), (170, 30), (190, 80), (180, 140), (150, 168), (106, 168), (76, 140), (66, 80), (86, 30)], lf, n=20,
                   seed=21, clumps=[(104, 120, 36), (156, 104, 36), (128, 62, 30)])
    leaves(p, "tulip", edge(rim, 2, seed=3), shade(lf, -.04), 18, width=1.5)
    for x, y in [(98, 76), (156, 54), (168, 120), (118, 140), (134, 96)]:
        p.shape([(x - 7, y - 4), (x - 6, y + 6), (x, y + 9), (x + 6, y + 6), (x + 7, y - 4), (x + 3, y - 1, 0), (x, y - 6, 0), (x - 3, y - 1, 0)],
                "#e0e28a", width=1.8, t=.8)
        p.path("M%s,%s q7,5 14,0" % (f(x - 7), f(y + 3)), "none", line="#e07a20", width=3)


@A("ginkgo")
def ginkgo(p):
    """the ginkgo in autumn: a tall, open, irregular crown on a straight grey corky trunk, its few limbs climbing steeply;
    little fan leaves notched in the middle, all clear butter-yellow"""
    p.shadow(128, 160)
    bark, lf = "#7a7064", "#ecc23a"
    wood(p, [tube([(128, G), (127, 150), (130, 40)], 20, 6, .5), tube([(128, 160), (104, 130), (82, 96)], 10, 4, flat=False),
             tube([(129, 140), (154, 110), (170, 80)], 10, 4, flat=False), tube([(128, 110), (108, 80), (100, 56)], 8, 3, flat=False),
             tube([(129, 186), (160, 170), (188, 152)], 8, 3, flat=False)], bark, marks=fissures([123, 132], 230, 190, shade(bark, -.35)))
    masses(p, [(128, 38, 30, 26, -.06), (90, 70, 30, 26), (166, 66, 30, 30), (80, 112, 32, 24), (170, 116, 30, 22), (192, 150, 22, 16),
               (128, 94, 22, 20)], lf, seed=22, clumps=False, fringe=("fan", "#e0a828", 15, 2), dark=-.18)
    leaves(p, "fan", [(60, 150, 200), (100, 170, 170), (150, 196, 190), (176, 184, 160)], "#f0c840", 12, width=1.4)


# ---- orchard and fruit trees ---------------------------------------------------------------------------------------------
def orchard(p, bark, lf, blobs, seed=0, fringe=("oval", None, 14, 3), clumps=True):
    """a short crooked bole forking low into three twisting limbs, a crown of masses"""
    wood(p, [tube([(128, G), (124, 200), (128, 172)], 24, 18, .6),
             tube([(126, 178), (104, 156), (84, 140)], 13, 6, flat=False),
             tube([(130, 176), (152, 156), (172, 140)], 13, 6, flat=False),
             tube([(128, 176), (130, 150), (126, 128)], 11, 5, flat=False)], bark, marks=fissures([122, 132], 230, 188, shade(bark, -.4)))
    return masses(p, blobs, lf, seed=seed, fringe=fringe, clumps=clumps)


@A("apple")
def apple(p):
    """the apple: a short crooked bole and a low, wide, rounded crown, pruned open; red apples among oval leaves"""
    p.shadow(128, 210)
    orchard(p, "#5e5244", "#569a3a", [(76, 104, 50, 42, -.1), (182, 104, 50, 42, -.1), (128, 70, 62, 46, -.05), (128, 128, 66, 34)], 31)
    pts = [(62, 110), (92, 92), (156, 76), (190, 118), (118, 132), (160, 136), (84, 140), (206, 92), (128, 100), (110, 56)]
    balls(p, pts, 8, "#c8302a", dark=-.18)
    p.stroke(" ".join("M%s,%s l2,-6" % (f(x), f(y - 7)) for x, y in pts), "#5a3a1a", 1.8)


@A("pear")
def pear(p):
    """the pear: a tall orchard tree with a narrow upright pyramid-like crown on a straight trunk; yellow-green pears"""
    p.shadow(128, 160)
    bark, lf = "#4e4840", "#4a8a34"
    wood(p, [tube([(128, G), (128, 180), (128, 120)], 20, 12, .6)], bark,
         marks=lambda p: bark_lines(p, [[(122, 226 - 10 * i), (128, 222 - 10 * i)] for i in range(4)] + [[(130, 220 - 10 * i), (134, 216 - 10 * i)] for i in range(3)], shade(bark, -.4), 1.6))
    masses(p, [(128, 42, 32, 32, -.06), (106, 90, 40, 38, -.04), (152, 92, 40, 40, -.04), (128, 140, 66, 42), (128, 98, 38, 30)], lf, seed=32,
           fringe=("oval", None, 13, 3))
    d = smooth([(0, -9), (3, -6), (4, -1), (8, 5), (6, 10), (0, 12), (-6, 10), (-8, 5), (-4, -1), (-3, -6)])
    pts = [(100, 92), (154, 70), (164, 132), (106, 150), (136, 116), (92, 130), (180, 106), (128, 52)]
    stamp(p, d, pts, "#c8c048", line=outline("#c8c048"), width=2)
    balls(p, [(x - 3, y - 2) for x, y in pts], 1.8, "#fff", line=False, gloss=0)
    p.stroke(" ".join("M%s,%s l1,-6" % (f(x), f(y - 9)) for x, y in pts), "#5a3a1a", 1.8)


@A("plum")
def plum(p):
    """the plum: a small orchard tree with a rounded, rather open crown on a dark purplish-brown bole; oval dark
    purple-blue plums under a pale bloom"""
    p.shadow(128, 200)
    orchard(p, "#4e3a36", "#4a7a34", [(84, 96, 44, 38, -.1), (174, 96, 44, 38, -.1), (128, 64, 50, 38, -.05), (104, 130, 40, 26), (156, 128, 42, 26)], 33)
    pts = [(74, 110), (100, 84), (150, 70), (184, 110), (122, 136), (164, 140), (92, 140), (196, 82), (130, 104)]
    p.stroke(" ".join("M%s,%s l1,-7" % (f(x), f(y - 8)) for x, y in pts), "#3a3020", 1.8)
    for x, y in pts: oval(p, x, y, 6.5, 8, "#4a2c64", width=2)
    balls(p, [(x - 2, y - 3) for x, y in pts], 2.4, "#9a8ab8", line=False, gloss=0)
    p.stroke(" ".join("M%s,%s q2,6 0,13" % (f(x + 1), f(y - 7)) for x, y in pts), "#2c1a40", 1.2)


@A("cherry")
def cherry(p):
    """the cherry in blossom: a straight bole of shiny red-brown bark banded with lenticels, ascending limbs, a round
    crown white-pink with blossom, a little fresh green among it"""
    p.shadow(128, 200)
    bark, bl = "#6a3f33", "#f6dce4"
    wood(p, [tube([(128, G), (127, 190), (128, 160)], 22, 16, .6), tube([(126, 168), (100, 140), (78, 118)], 13, 5, flat=False),
             tube([(130, 166), (156, 140), (178, 118)], 13, 5, flat=False), tube([(128, 164), (128, 130), (128, 100)], 10, 4, flat=False)], bark,
         marks=lambda p: bark_lines(p, [[(118, y), (138, y - 1)] for y in range(222, 172, -9)], shade(bark, .25), 1.8))
    rims = masses(p, [(80, 98, 48, 40, -.06), (178, 96, 48, 40, -.06), (128, 62, 58, 42), (104, 128, 42, 28), (156, 128, 42, 28)], bl,
                  seed=34, clumps=False, dark=-.12, light=.4)
    for i, rim in enumerate(rims):
        flowers(p, inside(rim, 5, seed=i, gap=16, shrink=.75), 7, "#fbeef2", eye="#d84a7a", line="#c890a0", width=1.2)
    leaves(p, "oval", [(60, 80, -70), (196, 70, 60), (150, 40, 20), (90, 138, -120), (168, 140, 130)], "#7ab040", 12, vein=False, width=1.3)


@A("citrus")
def citrus(p):
    """the orange tree: a short smooth grey-green trunk under a dense, rounded crown of glossy dark leaves, hung with
    oranges"""
    p.shadow(128, 190)
    bark, lf = "#6e6e5c", "#336628"
    wood(p, [tube([(128, G), (127, 200), (128, 160)], 20, 14, .5)], bark, dark=-.2)
    _, rim = crown(p, ell_pts(128, 104, 96, 84, 12), lf, n=24, seed=35, round_=.75, light=.22, clumps=[(96, 130, 40), (160, 120, 44), (128, 80, 34)])
    pts = inside(rim, 14, seed=4, gap=26, shrink=.85)
    balls(p, pts, 9, "#f7961c", dark=-.15)
    leaves(p, "oval", [(x + 6, y - 9, 40) for x, y in pts[::2]], "#3a6a2a", 9, vein=False, width=1.3)


@A("fig", k=0.93)
def fig(p):
    """the common fig: a low spreading tree of several smooth grey stems, its crown of big rough leaves of three to five
    lobes; pear-shaped purple figs"""
    p.shadow(128, 220)
    bark, lf = "#8e8c84", "#55803a"
    wood(p, [tube([(120, G), (112, 190), (90, 150)], 18, 10, .5), tube([(136, G), (144, 186), (170, 150)], 18, 10, .5),
             tube([(128, G), (128, 180), (126, 140)], 16, 9, .5)], bark, dark=-.18)
    blobs = [(70, 110, 54, 40, -.08), (186, 108, 54, 40, -.08), (128, 80, 60, 44), (128, 130, 62, 30)]
    for i, (x, y, rx, ry, *_) in enumerate(blobs[:3]):
        rim_leaves(p, loop(ell_pts(x, y, rx, ry, 10), 10, i), "fig", shade(lf, -.1), 30, 2, seed=i, skip_below=y + ry * .3)
    masses(p, blobs, lf, seed=36, clumps=False)
    leaves(p, "fig", [(90, 100, -20), (160, 86, 18), (126, 134, 0)], shade(lf, .1), 30)
    d = smooth([(0, -9, 0), (5, -4), (8, 4), (5, 9), (0, 10), (-5, 9), (-8, 4), (-5, -4)])
    pts = [(70, 126), (110, 112), (180, 122), (150, 148), (200, 96), (60, 96)]
    stamp(p, d, pts, "#6a3a5a", line=outline("#6a3a5a"), width=2)


@A("olive")
def olive(p):
    """the olive: an old, short, contorted grey trunk, fluted and twisted, parting into a few stems; a low, rounded,
    open crown of narrow leaves silver-grey beneath; small black and green olives"""
    p.shadow(128, 210)
    bark, lf = "#7a766a", "#7d8e5e"
    wood(p, [tube([(126, G), (122, 210), (130, 190), (122, 172)], 40, 30, .25), tube([(116, 180), (100, 156), (84, 128)], 20, 9, flat=False),
             tube([(126, 178), (148, 156), (170, 128)], 20, 9, flat=False), tube([(86, 136), (66, 116)], 9, 5, flat=False), tube([(166, 134), (190, 114)], 9, 5, flat=False)],
         bark, dark=-.22, marks=lambda p: (oval(p, 130, 206, 5, 12, "#3a372f", line=False, rot=10),
                                          bark_lines(p, [[(108, 226), (114, 206), (106, 186)], [(144, 228), (136, 208), (142, 186)], [(122, 224), (126, 200)]], shade(bark, -.4), 2.2)))
    rims = masses(p, [(76, 100, 52, 38, -.06), (182, 98, 52, 38, -.06), (128, 70, 56, 40), (110, 124, 38, 22), (160, 124, 38, 22)], lf, seed=37,
                  fringe=("lance", "#b4bca0", 16, 2), light=.3)
    for i, rim in enumerate(rims[:3]):
        pts = inside(rim, 3, seed=i, gap=14)
        balls(p, pts, 4, "#3a2e3a" if i % 2 else "#7a8a3a", width=1.6)


@A("mulberry")
def mulberry(p):
    """the mulberry: a low spreading tree on a short gnarled bole, a dense round crown of broad heart-shaped toothed
    leaves; dark berries like long blackberries"""
    p.shadow(128, 210)
    bark, lf = "#7a6a56", "#5a8a3a"
    orchard(p, bark, lf, [(76, 100, 52, 44, -.08), (182, 100, 52, 44, -.08), (128, 68, 60, 46, -.04), (128, 128, 70, 34)], 38,
            fringe=("heart", None, 18, 2))
    pts = [(66, 112), (96, 88), (150, 74), (190, 116), (120, 136), (166, 138), (90, 140), (200, 88), (128, 104), (60, 136)]
    for x, y in pts:
        oval(p, x, y, 4.2, 6.5, "#3a1a2a", width=1.6)
    balls(p, [(x + (k - 1) * 2.6, y + (k % 2) * 3 - 2) for x, y in pts for k in range(3)], 1.6, "#6a3050", line=False, gloss=0)


@A("persimmon")
def persimmon(p):
    """the persimmon in late autumn: a short trunk of dark bark broken into small blocks, a rounded open crown, nearly
    bare, hung with bright orange fruit with green caps -- a picture of every Japanese village"""
    p.shadow(128, 200)
    bark = "#4a3e36"
    wood(p, [tube([(128, G), (126, 196), (128, 166)], 22, 16, .6),
             tube([(126, 172), (100, 146), (70, 126), (50, 98)], 12, 3, flat=False), tube([(130, 170), (158, 144), (190, 124), (208, 96)], 12, 3, flat=False),
             tube([(128, 168), (122, 120), (126, 60)], 10, 3, flat=False), tube([(100, 146), (90, 104), (88, 70)], 7, 2.5, flat=False),
             tube([(158, 144), (166, 100), (164, 66)], 7, 2.5, flat=False), tube([(124, 110), (100, 90), (80, 50)], 6, 2, flat=False),
             tube([(126, 96), (150, 76), (186, 52)], 6, 2, flat=False), tube([(70, 126), (46, 128), (30, 120)], 6, 2, flat=False),
             tube([(190, 124), (214, 126), (228, 114)], 6, 2, flat=False)], bark,
         marks=lambda p: bark_lines(p, [[(118, y), (138, y)] for y in range(222, 172, -10)] + [[(126, y), (126, y - 10)] for y in range(222, 172, -20)], shade(bark, -.5), 1.4))
    leaves(p, "oval", [(60, 100, -50), (96, 86, -20), (172, 62, 30), (212, 98, 50), (140, 70, 10), (36, 118, -70), (106, 60, -10)], "#c8a040", 14, width=1.4)
    pts = [(52, 108), (88, 80), (126, 64), (166, 70), (200, 104), (104, 118), (150, 112), (76, 136), (186, 138), (222, 124), (40, 132), (120, 92)]
    for x, y in pts:
        oval(p, x, y + 3, 9, 7.5, "#f0781a", width=2)
    balls(p, [(x - 3, y) for x, y in pts], 2, "#fff", line=False, gloss=0)
    stamp(p, smooth([(-5, -3), (0, -6, 0), (5, -3), (2, -2), (0, -4, 0), (-2, -2)], t=.6), [(x, y - 1) for x, y in pts], "#4a6a2a", line=False)


@A("pomegranate")
def pomegranate(p):
    """the pomegranate: a big shrub or small tree of several twisted grey stems; small narrow glossy leaves; scarlet
    flowers and red leathery fruit crowned by their calyx"""
    p.shadow(128, 200)
    bark, lf = "#6e665a", "#3e7a26"
    wood(p, [tube([(118, G), (110, 200), (96, 160)], 12, 7, .5), tube([(130, G), (132, 196), (128, 150)], 12, 7, .5),
             tube([(142, G), (152, 200), (166, 160)], 12, 7, .5)], bark)
    masses(p, [(84, 100, 46, 46, -.06), (172, 100, 46, 46, -.06), (128, 70, 52, 46), (128, 132, 70, 36)], lf, seed=39,
           fringe=("lance", None, 12, 2))
    pts = [(80, 96), (150, 74), (182, 120), (112, 136), (154, 148), (96, 60)]
    balls(p, pts, 10, "#b8282a", dark=-.2)
    stamp(p, smooth([(-5, -8), (-6, -14, 0), (-2, -10), (0, -15, 0), (2, -10), (6, -14, 0), (5, -8)], t=.4), pts, "#8a1c20", line=outline("#b8282a"), width=1.6)
    flowers(p, [(62, 126), (196, 80), (128, 100), (170, 48)], 8, "#e83a1a", eye="#f8c040", line="#9a1a10")


@A("avocado")
def avocado(p):
    """the avocado: a stout rough grey-brown trunk and a dense, broad, domed crown of long leathery dark leaves; pear-
    shaped dark green fruit hanging on long stalks"""
    p.shadow(128, 200)
    bark, lf = "#5e564a", "#386a2c"
    wood(p, [tube([(128, G), (126, 190), (128, 150)], 24, 16, .6)], bark, marks=fissures([122, 132], 230, 190, shade(bark, -.4)))
    masses(p, [(80, 92, 52, 50, -.06), (178, 92, 52, 50, -.06), (128, 60, 60, 46), (128, 130, 82, 40)], lf, seed=40, light=.24,
           fringe=("lance", None, 20, 2))
    pts = [(80, 152), (112, 160), (170, 150), (196, 126), (60, 128), (144, 162)]
    hanging(p, pts, 16)
    d = smooth([(0, -8), (4, -5), (7, 4), (6, 10), (0, 13), (-6, 10), (-7, 4), (-4, -5)])
    stamp(p, smooth([(0, -10), (5, -6), (9, 5), (8, 12), (0, 16), (-8, 12), (-9, 5), (-5, -6)]), [(x, y + 6) for x, y in pts], "#6a8a2e",
          line=outline("#6a8a2e"), width=2)
    balls(p, [(x - 3, y + 6) for x, y in pts], 2, "#fff", line=False, gloss=0)


@A("mango", k=0.93)
def mango(p):
    """the mango: a big evergreen with a dense, dark, domed crown nearly to the ground; long narrow leathery leaves;
    fruit hanging singly on long stalks, green flushing red and yellow"""
    p.shadow(128, 230)
    bark, lf = "#5a5046", "#2e5a26"
    wood(p, [tube([(128, G), (126, 196), (128, 170)], 26, 18, .6)], bark)
    masses(p, [(64, 116, 50, 52, -.04), (192, 114, 50, 52, -.04), (128, 80, 76, 64), (128, 150, 90, 38)], lf, seed=41, light=.28,
           fringe=("lance", "#4a3a22", 22, 2))
    pts = [(78, 170), (116, 182), (156, 178), (190, 162), (54, 150)]
    hanging(p, pts, 18)
    for x, y in pts:
        p.path(smooth([(x - 4, y), (x + 4, y - 1), (x + 9, y + 10), (x + 6, y + 20), (x - 2, y + 22), (x - 7, y + 14)]), "#e8a028", width=2)
        p.path(smooth([(x + 2, y + 1), (x + 4, y - 1), (x + 9, y + 10), (x + 6, y + 18)], t=.8), "#c8402a", line=False)


@A("jackfruit", k=0.92)
def jackfruit(p):
    """the jackfruit: a dense evergreen with a dark dome of glossy leaves, its huge knobbly green fruit -- the largest
    tree fruit -- hanging straight from the trunk and the thick limbs"""
    p.shadow(128, 210)
    bark, lf = "#5e5448", "#2e5a26"
    wood(p, [tube([(128, G), (126, 180), (128, 120)], 28, 18, .6), tube([(126, 140), (90, 120), (62, 110)], 14, 6, flat=False),
             tube([(130, 136), (166, 118), (194, 108)], 14, 6, flat=False)], bark)
    masses(p, [(80, 76, 52, 44, -.06), (178, 74, 52, 44, -.06), (128, 48, 58, 40), (128, 100, 76, 30)], lf, seed=42, light=.26,
           fringe=("oval", None, 16, 2))
    for x, y, rx, ry in [(108, 172, 15, 22), (150, 194, 14, 20), (88, 136, 12, 17), (176, 132, 12, 17)]:
        d = ell(x, y, rx, ry)
        pathd(p, d, "#a6ac4a", width=2.5)
        with clipd(p, d):
            oval(p, x + rx * .4, y + ry * .3, rx * .8, ry * .9, shade("#a6ac4a", -.2), line=False)
            p.raw('<path d="%s" stroke="#5e6420" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="0.1 5" fill="none"/>' %
                  " ".join("M%s,%s h%s" % (f(x - rx + (j % 2) * 2.5), f(y - ry + j * 4.5), f(2 * rx)) for j in range(int(ry / 2.25) + 1)))


@A("cacao", k=0.96)
def cacao(p):
    """the cacao: a small understorey tree, a slender trunk forking low into a few limbs under a loose crown of big
    drooping leaves; the ribbed pods growing straight from the trunk and old branches, yellow, orange and red"""
    p.shadow(128, 190)
    bark, lf = "#6a5e50", "#2e5622"
    wood(p, [tube([(128, G), (126, 180), (128, 140)], 20, 14, .5), tube([(126, 150), (96, 120), (70, 96)], 11, 4, flat=False),
             tube([(130, 148), (162, 118), (188, 96)], 11, 4, flat=False)], bark)
    masses(p, [(72, 76, 44, 30, -.06), (186, 74, 44, 30, -.06), (128, 52, 52, 34), (96, 98, 32, 18), (164, 96, 32, 18)], lf, seed=43,
           clumps=False, fringe=("lance", None, 24, 2))
    leaves(p, "lance", [(x, y, 180 + a) for x, y, a in [(60, 96, 20), (82, 104, -10), (180, 100, 10), (204, 94, -20), (130, 84, 0)]], shade(lf, .1), 28)
    for x, y, a, c in [(116, 196, -20, "#d0901e"), (140, 176, 25, "#c0501e"), (112, 150, -30, "#e0b830"), (92, 124, -40, "#c0501e"), (170, 128, 30, "#d0901e")]:
        with p.group("rotate(%s %s %s)" % (a, x, y)):
            p.shape([(x, y - 14, 0), (x + 7, y - 6), (x + 7, y + 6), (x, y + 14, 0), (x - 7, y + 6), (x - 7, y - 6)], c, width=2)
            p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(x - 3), f(y - 11), f(x - 3), f(y + 11), f(x + 3), f(y - 11), f(x + 3), f(y + 11)), shade(c, -.3), 1.4)


# ---- flowering trees -----------------------------------------------------------------------------------------------------
@A("magnolia", k=0.91)
def magnolia(p):
    """the southern magnolia: a smooth grey trunk running up a dense broad pyramid of big leathery glossy leaves, dark
    green above, rusty beneath; great creamy-white cup flowers"""
    p.shadow(128, 190)
    bark, lf = "#7a7a72", "#33602a"
    wood(p, [tube([(128, G), (128, 160)], 20, 14, .5)], bark, dark=-.2)
    _, rim = crown(p, [(128, 12), (166, 60), (206, 130), (214, 186), (170, 200), (128, 194), (86, 200), (42, 186), (50, 130), (90, 60)], lf, n=22,
                   seed=44, round_=.7, light=.24, clumps=[(96, 160, 40), (164, 150, 40), (128, 100, 32)])
    leaves(p, "oval", edge(rim, 2, seed=4), "#7a5a3a", 18, width=1.5)
    for x, y, k in [(98, 120, 1), (154, 96, 1), (176, 164, .9), (84, 176, .9), (128, 52, .8), (128, 150, 1)]:
        for dx, ang, c in [(-1, -48, "#ece6d4"), (1, 48, "#ece6d4"), (0, 0, "#fbf8ee")]:
            a_ = math.radians(ang)
            p.leaf((x + dx * 3 * k, y + 8 * k), (x + dx * 3 * k + 20 * k * math.sin(a_), y + 8 * k - 20 * k * math.cos(a_)), 13 * k, c, width=2)
        oval(p, x, y + 6 * k, 3 * k, 4 * k, "#c8b060", line=False)


@A("laburnum")
def laburnum(p):
    """laburnum, the golden chain tree, in late May: a small tree of smooth olive-green bark, light leaves in threes,
    and long hanging chains of bright yellow pea flowers"""
    p.shadow(128, 190)
    bark, lf = "#6a7052", "#6a9a40"
    wood(p, [tube([(128, G), (126, 190), (128, 150)], 18, 12, .5), tube([(126, 160), (96, 130), (70, 104)], 10, 4, flat=False),
             tube([(130, 156), (160, 128), (186, 104)], 10, 4, flat=False)], bark, dark=-.2)
    masses(p, [(74, 82, 44, 32, -.06), (184, 80, 44, 32, -.06), (128, 56, 50, 36), (128, 100, 60, 26)], lf, seed=45, clumps=False)
    r = random.Random(5)
    for row, col in ((0, "#e8b818"), (1, "#f6d21e")):
        specs = []
        for i in range(8 if row == 0 else 7):
            x = 44 + i * (168 / (7 if row == 0 else 6)) + row * 10 + r.uniform(-3, 3)
            y = 92 + 30 * (1 - ((x - 128) / 90) ** 2) * .6 + row * 6 + r.uniform(-4, 4)
            specs.append(((x, y), 44 + r.uniform(-6, 8), r.uniform(-4, 4)))
        clusters(p, specs, col, 13, dark=-.12, stalk="#6a7a3a")


@A("jacaranda")
def jacaranda(p):
    """the jacaranda in bloom: a slender, leaning trunk forking low into a few long limbs; a broad, open, airy umbrella
    of lilac-blue bell flowers, the fern-like leaves barely showing"""
    p.shadow(128, 220)
    bark, bl = "#5e5448", "#9a86dc"
    wood(p, [tube([(118, G), (122, 190), (130, 160)], 18, 12, .5), tube([(128, 166), (100, 130), (66, 100), (40, 90)], 11, 4, flat=False),
             tube([(131, 164), (160, 126), (196, 96), (220, 88)], 11, 4, flat=False), tube([(130, 160), (132, 120), (126, 80)], 9, 4, flat=False)], bark)
    crown(p, [(20, 96), (40, 66), (90, 44), (140, 38), (200, 50), (236, 82), (226, 106), (180, 100), (128, 104), (76, 102), (30, 112)],
          "#5c8c3a", n=20, seed=3, lights=[], clumps=[], off=(0, 0))
    rims = masses(p, [(60, 76, 38, 24), (190, 72, 40, 26), (126, 56, 48, 26), (96, 88, 30, 16), (160, 86, 32, 16)], bl, seed=46,
                  clumps=False, light=.22)
    for i, rim in enumerate(rims):
        flowers(p, inside(rim, 4, seed=i, gap=14), 5, "#b0a4f0", line="#5a48a8", width=1.1)


@A("delonix")
def delonix(p):
    """the flame tree (royal poinciana): a short trunk spreading low into great limbs under a wide, flat-topped umbrella
    far broader than it is tall, blazing with scarlet flowers over fine feathery green"""
    p.shadow(128, 236)
    bark, bl = "#80786a", "#e8301c"
    wood(p, [tube([(128, G), (126, 200), (128, 176)], 24, 18, .6), tube([(124, 180), (94, 150), (54, 126), (24, 116)], 14, 5, flat=False),
             tube([(132, 178), (164, 150), (204, 126), (234, 116)], 14, 5, flat=False), tube([(128, 176), (124, 140), (128, 110)], 10, 4, flat=False)], bark)
    crown(p, [(10, 112), (30, 80), (90, 62), (166, 60), (228, 78), (248, 110), (200, 124), (128, 128), (56, 124)], "#5a9038", n=22, seed=4,
          lights=[], clumps=[], off=(0, 6))
    rims = masses(p, [(52, 92, 42, 22), (204, 92, 42, 22), (128, 76, 62, 26), (96, 104, 32, 14), (164, 104, 32, 14)], bl, seed=47,
                  clumps=False, light=.25)
    for i, rim in enumerate(rims):
        flowers(p, inside(rim, 4, seed=i, gap=14), 5, "#ff6a30", eye="#f8d040", line="#a01a10", width=1.1)


@A("albizia", k=0.93)
def albizia(p):
    """the Persian silk tree: a low, often several-stemmed trunk opening into a broad, flat, vase-shaped umbrella of
    feathery leaves; fluffy pink powder-puff flowers all over its top"""
    p.shadow(128, 210)
    bark, lf = "#6e6a5a", "#5c8c36"
    wood(p, [tube([(120, G), (112, 190), (84, 140), (60, 112)], 16, 6, .5), tube([(136, G), (146, 190), (172, 140), (196, 110)], 16, 6, .5),
             tube([(128, G), (128, 180), (126, 120)], 12, 6, .5)], bark)
    rims = masses(p, [(60, 92, 46, 26, -.06), (196, 90, 46, 26, -.06), (128, 72, 62, 30), (100, 112, 34, 16), (156, 110, 34, 16)], lf, seed=48,
                  clumps=False, round_=.65, n=16)
    pts = [(x, y) for rim in rims[:3] for x, y, *_ in rim if y < centroid(rim)[1]][::2]
    pompoms(p, pts, 10, "#f070a8", tip="#fbd0e0")


@A("paulownia", k=0.93)
def paulownia(p):
    """the foxglove tree: a stout grey trunk under a broad open dome of very big soft heart-shaped leaves; upright
    panicles of violet foxglove-like flowers"""
    p.shadow(128, 210)
    bark, lf = "#7a766a", "#4e7e30"
    wood(p, [tube([(128, G), (126, 190), (128, 150)], 24, 16, .6), tube([(126, 160), (98, 130), (66, 112)], 14, 5, flat=False),
             tube([(130, 158), (160, 128), (192, 110)], 14, 5, flat=False)], bark,
         marks=lambda p: balls(p, [(120, 210), (134, 196), (124, 178), (132, 220)], 1.8, "#c8c4b4", line=False, gloss=0))
    blobs = [(70, 92, 46, 38, -.06), (186, 90, 46, 38, -.06), (128, 68, 56, 40), (128, 118, 66, 28)]
    for i, (x, y, rx, ry, *_) in enumerate(blobs[:3]):
        rim_leaves(p, loop(ell_pts(x, y, rx, ry, 10), 9, i), "heart", shade(lf, -.1), 32, 2, seed=i, skip_below=y + ry * .2)
    masses(p, blobs, lf, seed=49, clumps=False)
    clusters(p, [((x, y + 10), 30) for x, y in [(80, 66), (126, 42), (176, 62), (104, 92), (154, 90), (56, 96), (204, 92)]], "#9a7ad0", 16,
             dark=-.18, up=True, eye="#f0e0a0")


@A("ceiba")
def ceiba(p):
    """the silk floss tree: a bottle-swollen green bole studded with thick conical prickles, branching broadly into a few
    spreading limbs; a thin crown of hand-shaped leaves, covered in big pink flowers"""
    p.shadow(128, 200)
    bark, lf = "#6f8a55", "#5c8a32"
    def marks(p):
        stamp(p, "M-4,3 L0,-5 L4,3 Z", [(114, 214), (130, 200), (142, 220), (118, 180), (136, 170), (124, 150), (110, 196), (146, 190)], "#a8b088",
              line=outline("#6f8a55"), width=1.4)
    wood(p, [tube([(128, G), (126, 200), (130, 160), (128, 130)], 40, 16, .3, pow_=2), tube([(126, 140), (94, 112), (60, 96)], 12, 4, flat=False),
             tube([(130, 136), (162, 110), (198, 94)], 12, 4, flat=False), tube([(128, 132), (126, 96), (128, 66)], 10, 4, flat=False)], bark, marks=marks)
    rims = masses(p, [(64, 82, 38, 26, -.06), (194, 80, 40, 28, -.06), (128, 56, 46, 30), (100, 104, 28, 16), (160, 102, 28, 16)], lf, seed=50,
                  clumps=False)
    pts = [(x, y) for rim in rims for x, y in inside(rim, 3, seed=len(rim), gap=16, shrink=.9)]
    flowers(p, pts, 8, "#e86aa8", eye="#f8f0d0", line="#a03070")


@A("teak", k=0.92)
def teak(p):
    """teak: a tall straight tree with a fluted foot and fibrous grey-brown bark; enormous rough oval leaves; big upright
    sprays of tiny white flowers held above the crown"""
    p.shadow(128, 190)
    bark, lf = "#7a6c5a", "#4a7a2e"
    wood(p, [tube([(128, G), (128, 160), (128, 90)], 24, 14, .9), tube([(127, 110), (100, 90), (78, 76)], 10, 4, flat=False),
             tube([(129, 104), (156, 86), (178, 72)], 10, 4, flat=False)], bark, marks=fissures([120, 126, 132, 138], 230, 120, shade(bark, -.35)))
    blobs = [(80, 76, 44, 34, -.06), (178, 74, 44, 34, -.06), (128, 56, 50, 36), (128, 100, 58, 24)]
    for i, (x, y, rx, ry, *_) in enumerate(blobs[:3]):
        rim_leaves(p, loop(ell_pts(x, y, rx, ry, 10), 8, i), "oval", shade(lf, -.1), 34, 2, seed=i, skip_below=y + ry * .2)
    masses(p, blobs, lf, seed=51, clumps=False)
    leaves(p, "oval", [(96, 96, -30), (160, 92, 30)], shade(lf, .12), 32)
    clusters(p, [((x, y + 16), 28) for x, y in [(86, 46), (128, 24), (172, 44)]], "#f2eee0", 22, dark=-.12, up=True)


@A("laurel", k=0.93)
def laurel(p):
    """the bay laurel: a dense, dark evergreen of several upright stems, its crown a tall rounded cone; leathery
    pointed leaves (the victor's wreath); small black berries"""
    p.shadow(128, 160)
    bark, lf = "#5e6050", "#34562a"
    wood(p, [tube([(120, G), (118, 200)], 12, 10, .4), tube([(136, G), (140, 200)], 12, 10, .4)], bark)
    _, rim = crown(p, [(128, 14), (162, 50), (184, 120), (178, 180), (150, 206), (106, 206), (76, 180), (72, 120), (94, 50)], lf, n=24,
                   seed=52, round_=.75, light=.3, clumps=[(104, 150, 36), (156, 130, 36), (126, 90, 30)])
    leaves(p, "lance", edge(rim, 2, seed=5), shade(lf, .08), 16, width=1.4)
    balls(p, inside(rim, 7, seed=3, gap=22), 3.6, "#221c26", width=1.4)


@A("hawthorn")
def hawthorn(p):
    """the hawthorn in May: a small thorny tree of the hedgerow, a short fluted trunk dividing into a dense rounded crown,
    smothered in white blossom with pink anthers; lobed little leaves"""
    p.shadow(128, 200)
    bark, lf = "#6e645a", "#3c742c"
    wood(p, [tube([(124, G), (118, 196), (110, 170)], 22, 14, .6), tube([(112, 178), (90, 156), (66, 140)], 11, 4, flat=False),
             tube([(114, 176), (140, 156), (170, 138)], 11, 4, flat=False)], bark,
         marks=lambda p: bark_lines(p, [[(x, 230), (x - 3, 200), (x - 4, 176)] for x in (116, 124, 130)], shade(bark, -.35), 2))
    rims = masses(p, [(70, 104, 50, 40, -.06), (176, 96, 50, 40, -.06), (122, 72, 56, 40), (118, 128, 68, 28)], lf, seed=53,
                  fringe=("oak", None, 12, 2))
    for i, rim in enumerate(rims):
        flowers(p, inside(rim, 9, seed=i, gap=11, shrink=.85), 5.5, "#f8f6f0", eye="#c0506a", line="#9a9a88", width=1.1)


@A("rowan", k=0.97)
def rowan(p):
    """the rowan: a small slender tree with smooth shining grey bark, a light open rounded head; leaves of many paired
    toothed leaflets; heavy clusters of scarlet berries"""
    p.shadow(128, 170)
    bark, lf = "#8c8a86", "#4e8434"
    wood(p, [tube([(128, G), (127, 180), (128, 140)], 16, 11, .5), tube([(127, 150), (102, 124), (80, 100)], 9, 3, flat=False),
             tube([(129, 146), (156, 120), (176, 98)], 9, 3, flat=False)], bark, dark=-.18,
         marks=lambda p: bark_lines(p, [[(122, y), (132, y)] for y in range(222, 160, -12)], shade(bark, .25), 1.6))
    blobs = [(80, 86, 40, 32, -.06), (178, 84, 40, 32, -.06), (128, 58, 46, 34), (128, 108, 52, 24)]
    for i, (x, y, rx, ry, *_) in enumerate(blobs[:3]):
        rim_compound(p, loop(ell_pts(x, y, rx, ry, 10), 9, i), shade(lf, -.1), L=28, every=2, n=4, w=8, seed=i, skip_below=y, kind="point")
    masses(p, blobs, lf, seed=54, clumps=False)
    r = random.Random(3)
    for x, y in [(80, 106), (128, 84), (176, 104), (104, 124), (154, 124), (96, 70), (164, 62)]:
        balls(p, [(x + r.uniform(-9, 9), y + r.uniform(-6, 7)) for _ in range(9)], 3.6, "#d8381c", width=1.4, gloss=.5)
