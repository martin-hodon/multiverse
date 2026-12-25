"""climbers.py -- 2D pictures of climbing plants, each on its small support as the 3-D grows it (a lattice trellis, a
pergola, a hop pole, a wall, a vineyard's wire trellis): plants/climbers/<id>. Helpers in flowerlib.py."""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, poly
from flowerlib import (STEM, LEAF, WOOD, WHITE, arc, stem, blade, petal_d, many, ring, compound, ellipse_short, oval, stamp, circle_d,
                       clipd, palmate, slim, scallop_d, curve, spike, dotsin, drawn_sprite, place)
from flowers import rose_bloom

G = GROUND


from flowerlib import title_of


def A(id_, title):
    reg = asset("plants/climbers/" + id_, title_of(id_), three_d="plants/climbers/" + id_)
    return lambda fn: reg(slim(fn))


def lines(p, d, col, w=3.2):
    p.stroke(d, outline(col), w + 2.2); p.stroke(d, col, w)


# ---- supports -------------------------------------------------------------------------------------------------------------------
def post(p, x, top, w=10, col=WOOD, bottom=G):
    d = poly([(x - w / 2, bottom), (x - w / 2, top), (x + w / 2, top), (x + w / 2, bottom)])
    p.path(d, col)
    p.path(poly([(x + w * .1, bottom - 2), (x + w * .1, top + 2), (x + w / 2 - 1, top + 2), (x + w / 2 - 1, bottom - 2)]), shade(col, -.15), line=False)


def lattice(p, x0, x1, top, bottom=G, cell=22, col="#b08a5a"):
    """a wooden trellis: a frame round diagonal laths"""
    frame = poly([(x0, bottom), (x0, top), (x1, top), (x1, bottom)])
    with clipd(p, frame):
        span = (x1 - x0) + (bottom - top)
        d = []
        k = 0
        while k * cell < span:
            d.append("M%s,%s l%s,%s" % (f(x0 + k * cell), f(top), f(-(bottom - top)), f(bottom - top)))
            d.append("M%s,%s l%s,%s" % (f(x0 + k * cell - (bottom - top)), f(top), f(bottom - top), f(bottom - top)))
            k += 1
        p.stroke(" ".join(d), outline(col), 6.4); p.stroke(" ".join(d), col, 4)
    post(p, x0, top - 6, 9, shade(col, -.1)); post(p, x1, top - 6, 9, shade(col, -.1))
    p.path(poly([(x0 - 7, top - 4), (x1 + 7, top - 4), (x1 + 7, top + 5), (x0 - 7, top + 5)]), col)


def pergola(p, x0=48, x1=208, top=54, col=WOOD):
    """two posts and a beam with the rafters' ends over them"""
    p.shadow(128, 200)
    post(p, x0, top, 13, col); post(p, x1, top, 13, col)
    p.path(poly([(x0 - 30, top - 10), (x1 + 30, top - 10), (x1 + 30, top + 4), (x0 - 30, top + 4)]), shade(col, .05))
    for x in range(int(x0 - 20), int(x1 + 30), 34):
        p.path(poly([(x, top - 24), (x + 12, top - 24), (x + 12, top - 10), (x, top - 10)]), shade(col, -.12), width=2.4)


def bunch(p, x, y, L, col, rows=None, r=None):
    """a hanging grape bunch from its stalk point: rows of berries narrowing to the tip, the shoulders widest"""
    r = r or L / 9
    pts = []
    rows = rows or max(3, int(L / (r * 1.6)))
    for i in range(rows):
        s = i / max(1, rows - 1)
        wide = (1 - s) ** .8 * L * .32 + r * .4
        n = max(1, int(wide * 2 / (r * 1.7)) + 1)
        for j in range(n):
            pts.append((x + (-wide + 2 * wide * j / max(1, n - 1) if n > 1 else 0) + (r * .4 if i % 2 else 0), y + r + i * r * 1.5))
    p.stroke("M%s,%s L%s,%s" % (f(x), f(y - 6), f(x), f(y + r)), "#6a5a2a", 2.4)
    stamp(p, circle_d(r), pts, col, line=outline(col), width=1.6)
    stamp(p, circle_d(max(1, r * .28)), [(a - r * .35, b - r * .35) for a, b in pts], WHITE, opacity=.5)


# ---- the climbers -----------------------------------------------------------------------------------------------------------
@A("clematis", "clematis")
def clematis(p):
    p.shadow(128, 180)
    lattice(p, 60, 196, 28, cell=24)
    g, lf = "#6a7a3a", "#4a8a3a"
    rr = random.Random(3)
    leaves = []
    for pts in ([(118, G), (104, 180), (86, 130), (92, 80), (76, 40)], [(124, G), (134, 170), (150, 120), (138, 70), (160, 36)], [(120, G), (118, 150), (120, 100), (118, 50)],
                [(122, 200), (170, 160), (186, 110)], [(118, 190), (74, 170), (70, 120)]):
        sp = curve(pts, 10)
        lines(p, smooth(pts, closed=False), g, 2.4)
        for k in range(2, 10, 2):
            x, y = sp[k]
            for d in (-1, 1):
                leaves.append((x, y, (0 if d > 0 else 180) + rr.uniform(-25, 10), rr.uniform(.9, 1.1)))
    drawn_sprite(p, lambda q: many(q, [petal_d((0, 0), (14 * math.cos(math.radians(a)), 14 * math.sin(math.radians(a)) - 2), 8, "point") for a in (-40, 0, 40)], lf, width=1.8), leaves)
    pur = "#5a3a9a"
    for x, y, s in [(78, 46, 1), (160, 40, 1), (118, 64, 1.05), (86, 116, 1), (150, 116, 1), (184, 96, .9), (70, 170, .9), (120, 150, .95), (174, 164, .9)]:
        many(p, ring(x, y, 6, 3, 22 * s, 15 * s, .92, rr.uniform(0, 60), "point"), pur, width=2.2)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(x), f(y), f(x + 16 * s * math.cos(t)), f(y + 15 * s * math.sin(t))) for t in (k * math.pi / 3 + .5 for k in range(6))), shade(pur, .25), 1.6)
        p.circle(x, y, 5 * s, "#f0e8b0", line="#8a8a50", width=1.6)


@A("climbing-rose", "climbing-rose")
def climbing_rose(p):
    p.shadow(128, 200)
    lattice(p, 40, 216, 30, cell=26)
    cane, lf = "#5a6a2a", "#2f6a2c"
    leaves = []
    canes = [[(124, G), (100, 170), (66, 110), (56, 50)], [(128, G), (124, 150), (110, 80), (118, 36)], [(130, G), (152, 160), (176, 100), (200, 52)],
             [(126, G), (80, 200), (50, 160)], [(130, G), (176, 196), (206, 150)], [(128, 200), (140, 120), (160, 50)]]
    for pts in canes:
        sp = curve(pts, 10)
        lines(p, smooth(pts, closed=False), cane, 4)
        for k in range(2, 10, 2):
            x, y = sp[k]
            d = 1 if k % 4 else -1
            leaves.append(place((x, y), (x + d * 26, y - 14), 30))
        stamp(p, "M-2,0 L2,-5 L3,1Z", [sp[k] for k in (1, 3, 5, 7)], "#a8603a")
    drawn_sprite(p, lambda q: compound(q, (0, 0), (30, 0), 2, 12, lf, kind="point", width=1.8), leaves)
    for x, y, r in [(58, 56, 17), (118, 40, 18), (182, 54, 17), (88, 104, 16), (160, 108, 17), (64, 156, 15), (128, 156, 16), (196, 150, 15)]:
        rose_bloom(p, x, y, r, "#c8182e")


@A("grapevine", "grapevine")
def grapevine(p):
    pergola(p, 56, 200, 50)
    bark, lf = "#6a4a30", "#4a8a34"
    # the old gnarled trunk wound up the post, its arms run out along the beam
    trunk = curve([(66, G), (80, 200), (62, 160), (76, 120), (60, 86), (74, 56)], 12)
    stem(p, trunk, 16, 11, bark)
    p.stroke(smooth(trunk, closed=False), shade(bark, -.3), 2)
    for arm in ([(74, 52), (110, 40), (150, 48), (200, 38), (230, 44)], [(74, 52), (40, 40), (20, 48)]):
        sp = curve(arm, 8)
        stem(p, sp, 9, 6, bark)
    rr = random.Random(1)
    leaves = [(26, 66), (60, 30), (96, 70), (130, 28), (160, 70), (196, 30), (226, 70), (112, 96), (180, 100), (44, 96)]
    pl = ([], [])
    for i, (x, y) in enumerate(leaves):
        pl[i % 2].append(place((x, y - 14), (x + rr.uniform(-6, 6), y + 22), 36))
    for c, q in zip((lf, shade(lf, -.1)), pl):
        drawn_sprite(p, lambda t, c=c: palmate(t, (0, 0), (36, 0), 34, c, lobes=5, cut=.55), q)
    for x, y, L in [(84, 72, 54), (140, 74, 60), (206, 76, 50), (112, 108, 44), (170, 112, 46)]:
        bunch(p, x, y, L, "#4a2a5a")
        palmate(p, (x - 2, y - 6), (x + 14, y - 22), 12, lf, lobes=3, cut=.5, vein=False)
    p.stroke("M150,52 q10,-12 4,-20 q-6,-6 2,-12", "#7aa040", 1.8)


@A("vineyard", "vineyard")
def vineyard(p):
    p.shadow(128, 240)
    wood = "#8a6a44"
    post(p, 16, 56, 9, wood, bottom=226); post(p, 240, 56, 9, wood, bottom=226)
    p.path(smooth([(4, G + 2, 0), (10, 222), (128, 218), (246, 222), (252, G + 2, 0)]), "#7a9a48")
    wires = [158, 120, 88, 60]
    p.stroke(" ".join("M16,%s L240,%s" % (f(y), f(y)) for y in wires), "#5a5a5a", 1.4)
    bark, lf = "#6a4a30", "#5a9a3a"
    places = ([], [], [])
    rr = random.Random(6)
    for x0 in (72, 184):
        trunk = curve([(x0, G - 6), (x0 + 6, 200), (x0 - 4, 176), (x0, wires[0])], 8)
        stem(p, trunk, 12, 9, bark)
        for d in (-1, 1):
            stem(p, curve([(x0, wires[0]), (x0 + d * 20, wires[0] - 2), (x0 + d * 52, wires[0])], 6), 8, 5, bark)
        # the year's shoots tied up between the wires, leaves along them
        for k in range(5):
            sx = x0 - 44 + k * 22
            lines(p, "M%s,%s L%s,%s" % (f(sx), f(wires[0]), f(sx + 4), f(40)), "#7a9a4a", 2.4)
            for j, y in enumerate((140, 108, 76, 46)):
                d = 1 if (j + k) % 2 else -1
                b = (sx + 2 + rr.uniform(-3, 3), y + 8 + rr.uniform(-4, 4))
                x_, y_, a_, s_ = place(b, (b[0] + d * 18 + rr.uniform(-6, 6), b[1] - 18 + rr.uniform(-6, 6)), 24)
                places[rr.randrange(3)].append((x_, y_, a_, s_ * rr.uniform(.85, 1.2)))
    for c, pl in zip((lf, shade(lf, -.1), shade(lf, .1)), places):
        drawn_sprite(p, lambda q, c=c: palmate(q, (0, 0), (24, 0), 24, c, lobes=5, cut=.55, vein=False), pl)
    for x0 in (72, 184):
        for bx in (x0 - 36, x0 - 6, x0 + 26):
            bunch(p, bx, wires[0] + 8, 40, "#c8c050")


@A("hop", "hop")
def hop(p):
    p.shadow(128, 140)
    pole = "#9a7a50"
    post(p, 128, 12, 10, pole)
    bine, lf, cone = "#6a8a3a", "#3f7a34", "#c8d890"
    for phase in (0, math.pi):
        pts = [(128 + 16 * math.sin(phase + y / 18), y) for y in range(G, 16, -6)]
        lines(p, smooth(pts, closed=False), bine, 2.4)
    rr = random.Random(4)
    for k in range(7):
        y = 206 - k * 28
        d = 1 if k % 2 else -1
        x = 128 + d * 10
        p.stroke("M%s,%s L%s,%s" % (f(x), f(y), f(x + d * 16), f(y - 4)), bine, 2.2)
        palmate(p, (x + d * 14, y - 4), (x + d * 54, y - 4 + rr.uniform(-10, 10)), 40 - k * 2, shade(lf, -.06 if d < 0 else 0), lobes=3 if k % 3 else 5, cut=.5)
    # the papery cones hanging in clusters
    for x, y in [(96, 74), (106, 90), (160, 120), (170, 104), (88, 160), (100, 176), (164, 186), (150, 60), (162, 44)]:
        p.stroke("M128,%s L%s,%s" % (f(y - 12), f(x), f(y - 8)), bine, 1.6)
        d = smooth([(x, y - 10), (x + 7, y - 4), (x + 7, y + 6), (x, y + 14, 0), (x - 7, y + 6), (x - 7, y - 4)])
        p.path(d, cone, width=2)
        p.stroke("M%s,%s q%s,3 %s,0 M%s,%s q%s,3 %s,0 M%s,%s q%s,3 %s,0" % (f(x - 6), f(y - 2), f(6), f(12), f(x - 6), f(y + 4), f(6), f(12), f(x - 4), f(y + 9), f(4), f(8)), shade(cone, -.35), 1.4)


@A("ivy", "ivy")
def ivy(p):
    p.shadow(128, 240, h=10)
    stone, mortar = "#b8ab98", "#8a7e6e"
    wall = poly([(8, G), (8, 30), (248, 30), (248, G)])
    p.path(wall, stone)
    with clipd(p, wall):
        d = []
        for r in range(0, 9):
            y = 30 + r * 26
            d.append("M0,%s L256,%s" % (f(y), f(y)))
            off = 0 if r % 2 else 24
            for x in range(off, 260, 48):
                d.append("M%s,%s l0,26" % (f(x), f(y)))
        p.stroke(" ".join(d), mortar, 2.4)
        stamp(p, ellipse_short(0, 0, 14, 5), [(36, 70), (130, 96), (200, 150), (60, 200), (220, 60)], shade(stone, .12))
    p.path(poly([(2, 24), (254, 24), (254, 34), (2, 34)]), shade(stone, -.1))
    bark, lf = "#6a5a44", "#2f5a2c"
    stems = [[(128, G), (120, 190), (90, 150), (60, 100), (40, 60)], [(130, G), (150, 180), (176, 130), (206, 80), (224, 50)], [(128, 200), (128, 140), (118, 80), (126, 40)],
             [(120, 190), (70, 196), (30, 170)], [(150, 180), (200, 200), (236, 190)]]
    sps = [curve(s, 10) for s in stems]
    for k, sp in enumerate(sps):
        stem(p, sp, 9 if k < 3 else 6, 3, bark)
    rr = random.Random(7)
    groups = ([], [], [])
    for sp in sps:
        for k in range(1, 10):
            x, y = sp[k]
            for d in (-1, 1):
                if rr.random() < .2: continue
                tip = (x + d * rr.uniform(16, 24), y - rr.uniform(4, 16))
                groups[rr.randrange(3)].append(place((x, y), tip, 20))
    for g_, places in zip((shade(lf, -.08), lf, shade(lf, .12)), groups):
        def leaf(q, c=g_):
            palmate(q, (0, 0), (20, 0), 20, c, lobes=5, cut=.6, vein=False)
            q.stroke("M0,0 L11,0 M5,0 L10,-5 M5,0 L10,5", "#9ab090", 1.2)
        drawn_sprite(p, leaf, places)


@A("wisteria", "wisteria")
def wisteria(p):
    pergola(p, 56, 200, 46)
    bark, lf = "#7a7068", "#5a9a4a"
    for ph in (0, 2.2):
        pts = [(60 + 9 * math.sin(ph + y / 14), y) for y in range(G, 40, -14)]
        stem(p, pts, 11, 7, bark)
    stem(p, curve([(60, 44), (110, 32), (160, 42), (230, 34)], 8), 8, 5, bark)
    stem(p, curve([(60, 44), (30, 36), (14, 44)], 5), 7, 5, bark)
    # the long hanging racemes: cones of little pea-flowers, widest where they hang from the beam, tapering to a
    # point; pale and bluish at the top where they open first, deeper violet in the budded tip
    top, mid, tip = "#c4c0ee", "#a48ad8", "#6a4aa8"
    buckets = {0: [], 1: [], 2: [], 3: []}
    rr = random.Random(8)
    for x, L in [(24, 92), (58, 126), (92, 150), (126, 120), (160, 160), (194, 132), (228, 104)]:
        rows = int(L / 7)
        for i in range(rows):
            s = i / (rows - 1)
            w = 11 * (1 - s) ** .9 + 1.5
            n = max(1, int(w / 4.5) + 1)
            for j in range(n):
                fx = x + (-w + 2 * w * j / (n - 1) if n > 1 else 0) + (2 if i % 2 else -2) + math.sin(i * .7) * 2
                buckets[min(3, int(s * 3.6))].append((fx, 52 + i * L / rows))
    floret = "M-4,1 C-5,-4 -1,-5 0,-3 C1,-5 5,-4 4,1 C3,4 -3,4 -4,1 Z"
    for k, c in ((0, top), (1, mix(top, mid, .6)), (2, mid), (3, tip)):
        stamp(p, floret, sorted(buckets[k], key=lambda q: q[1]), c, line=outline(mid), width=1.2)
    # pinnate leaves on the beam, in front of the racemes' tops
    for x, y, d in [(36, 50, -1), (72, 46, 1), (134, 46, -1), (166, 48, 1), (222, 46, 1)]:
        compound(p, (x, y), (x + d * 32, y + 12), 4, 11, lf, kind="point", width=1.8)
