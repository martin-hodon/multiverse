"""flowers.py -- 2D pictures of garden and wild flowers, as whole plants: plants/flowers/<id> (the tulip is samples.py's).
Waterside, desert and odd plants are in flowers_wild.py, houseplants (potted) in houseplants.py. Helpers in flowerlib.py."""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, rot_pts, poly
from flowerlib import (STEM, LEAF, DARK, GREY, WHITE, arc, stem, blade, petal_d, many, ring, disc, head, bell, cupflower, umbel,
                       rosette, compound, Pot, ground, dotsin, heart, toothed, spike, ellipse_short, oval, stamp, circle_d, clipd,
                       palmate, frond, ruffle, spiky, slim, scallop_d, leaflets)

G = GROUND


from flowerlib import title_of


def A(id_, title):
    reg = asset("plants/flowers/" + id_, title_of(id_), three_d="plants/flowers/" + id_)
    return lambda fn: reg(slim(fn))


# ---- meadow and wild flowers ----------------------------------------------------------------------------------------------
@A("daisy", "daisy")
def daisy(p):
    p.shadow(128, 170)
    lf = "#4f9a3a"
    for ang, L in [(-74, 60), (74, 62), (-44, 52), (44, 54), (-14, 44), (16, 46)]:
        a = math.radians(ang - 90)
        p.path(petal_d((128, G - 2), (128 + L * math.cos(a), G - 2 + L * .55 * math.sin(a) - 4), 24), shade(lf, -.1 if abs(ang) > 50 else 0))
    for (x, y, r, sq, bow) in [(78, 108, 34, .62, .05), (172, 74, 40, .85, -.05), (122, 140, 28, .5, .02)]:
        stem(p, arc(128 + (x - 128) * .2, G - 8, x, y + 4, bow), 5, 4, STEM)
        many(p, ring(x, y, 24, r * .3, r, 6.5, sq, only="back"), "#f3c2cf", line="#b0707e", width=1.6)
        many(p, ring(x, y, 24, r * .3, r, 6.5, sq, only="front"), "#fbf8f4", line="#8a8078", width=1.6)
        disc(p, x, y, r * .3, r * .3 * sq, "#f5c21b", shade("#f5c21b", -.25), 3.4, 1)


@A("sunflower", "sunflower")
def sunflower(p):
    p.shadow(128, 120)
    lf = "#4a8a32"
    stem(p, arc(124, G, 140, 70, .03, 9), 11, 7, "#5a9a3a")
    for (b, t, w, c) in [((126, 196), (72, 182), 44, shade(lf, -.12)), ((128, 168), (184, 150), 46, lf),
                         ((132, 132), (82, 116), 38, lf), ((136, 108), (178, 98), 30, shade(lf, .08))]:
        p.limb(b, ((b[0] + t[0]) / 2, (b[1] + t[1]) / 2 + 2), 5, 4, "#5a9a3a")
        heart(p, ((b[0] * .6 + t[0] * .4), (b[1] + t[1]) / 2 + 2), t, w, c, lobe=.25, vein=shade(lf, -.3))
    cx, cy = 140, 66
    many(p, ring(cx, cy, 24, 20, 56, 15, .92, 7, "point", .2, 1), "#e9a812")
    many(p, ring(cx, cy, 24, 20, 50, 14, .92, -1, "point", .2, 2), "#f7c81e")
    disc(p, cx, cy, 24, 22, "#5a3418", shade("#5a3418", -.4), 5, 1.6)
    oval(p, cx - 5, cy - 5, 13, 11, shade("#5a3418", .12), line=False)


@A("buttercup", "buttercup")
def buttercup(p):
    p.shadow(128, 160)
    lf = "#4f9a3a"
    for base, tip in [((110, G - 2), (50, 190)), ((140, G - 2), (206, 194)), ((122, G - 4), (96, 172)), ((134, G - 4), (164, 168))]:
        m = ((base[0] * .4 + tip[0] * .6), (base[1] * .4 + tip[1] * .6) + 6)
        p.limb(base, m, 3.5, 3, STEM)
        palmate(p, m, tip, 30, shade(lf, -.08), lobes=5, cut=.5, vein=True)
    stem(p, arc(124, G - 4, 126, 120, .04), 5, 4)
    p.stroke(smooth([(125, 160), (100, 120), (86, 76)], closed=False), outline(STEM), 5); p.stroke(smooth([(125, 160), (100, 120), (86, 76)], closed=False), STEM, 3)
    p.stroke(smooth([(126, 140), (156, 104), (176, 64)], closed=False), outline(STEM), 5); p.stroke(smooth([(126, 140), (156, 104), (176, 64)], closed=False), STEM, 3)
    p.stroke(smooth([(126, 150), (150, 140), (174, 132)], closed=False), outline(STEM), 5); p.stroke(smooth([(126, 150), (150, 140), (174, 132)], closed=False), STEM, 3)
    p.leaf((104, 140), (80, 128), 9, LEAF); p.leaf((140, 120), (162, 116), 9, LEAF)
    y = "#f7d21a"
    for x, yy, r, sq in [(86, 66, 24, .75), (176, 56, 26, .8), (126, 108, 20, .62)]:
        many(p, ring(x, yy, 5, 3, r, r * 1.05, sq, -90 + 36), y)
        for i in range(5):
            a = math.radians(-90 + 36 + 72 * i)
            oval(p, x + r * .55 * math.cos(a) - 2, yy + r * .55 * math.sin(a) * sq - 2, r * .12, r * .07, WHITE, rot=-30, line=False, opacity=.6)
        p.circle(x, yy, r * .26, "#a8b83a", line=outline(y), width=1.8)
        stamp(p, circle_d(1.4), [(x + r * .3 * math.cos(t), yy + r * .3 * sq * math.sin(t)) for t in (k * .7 for k in range(9))], "#d8a010")
    many(p, [petal_d((174, 134), (184, 120), 14, "round")], shade(y, -.1))
    p.leaf((174, 134), (181, 124), 7, "#5a9a3a")


@A("poppy", "poppy")
def poppy(p):
    p.shadow(128, 150)
    lf, hair = "#5a9440", "#6aa048"
    for base, tip, w in [((118, G - 2), (60, 200), 24), ((134, G - 2), (194, 204), 22), ((126, G - 2), (104, 176), 18)]:
        toothed(p, base, tip, w * 1.5, shade(lf, -.06), n=5, depth=.45, lobed=True, vein=shade(lf, -.3))
    stem(p, [(124, G - 4), (122, 180), (118, 130), (112, 96)], 5, 4, hair)
    p.stroke(smooth([(122, 190), (150, 150), (172, 112), (178, 96)], closed=False), outline(hair), 5.5)
    p.stroke(smooth([(122, 190), (150, 150), (172, 112), (178, 96)], closed=False), hair, 3.4)
    p.stroke(smooth([(120, 160), (88, 130), (76, 112), (82, 102)], closed=False), outline(hair), 5.5)
    p.stroke(smooth([(120, 160), (88, 130), (76, 112), (82, 102)], closed=False), hair, 3.4)
    oval(p, 86, 108, 9, 12, hair, rot=-30)                                                 # the nodding bud
    p.stroke("M80,100 L84,116 M88,100 L92,114", shade(hair, -.25), 1.4)
    oval(p, 178, 88, 10, 12, "#8aa47a")                                                     # a seed capsule
    oval(p, 178, 77, 9, 3, "#6a7a5a", line=outline("#8aa47a"), width=1.8)
    red = "#e0281c"
    cx, cy = 112, 82
    many(p, ring(cx, cy, 4, 4, 46, 62, .72, -45), shade(red, -.18))
    many(p, ring(cx, cy, 4, 4, 40, 58, .72, 0, "round", .1, 3), red)
    for i in range(4):
        a = math.radians(90 * i)
        oval(p, cx + 13 * math.cos(a), cy + 13 * .72 * math.sin(a), 8, 6, "#1e1416", rot=90 * i, line=False)
    oval(p, cx, cy, 11, 8, "#4a5a38", line="#1e1416", width=2)
    stamp(p, circle_d(1.6), [(cx + 14 * math.cos(t), cy + 10 * math.sin(t)) for t in (k * .5 for k in range(13))], "#1e1416")
    oval(p, cx - 22, cy - 18, 8, 4, WHITE, rot=-30, line=False, opacity=.35)


@A("crocus", "crocus")
def crocus(p):
    ground(p, 128, 170, "#7a5c3e", 10)
    lf = "#4a8a34"
    for x0, x1, top, bow in [(100, 72, 120, .06), (106, 96, 106, .02), (152, 180, 118, -.06), (148, 156, 110, -.02), (128, 120, 120, 0), (132, 142, 128, 0)]:
        blade(p, (x0, G - 6), (x1, top), 7, lf, bow)
        p.stroke(smooth(arc(x0, G - 8, x1, top + 12, bow, 5), closed=False), "#e8f0d8", 1.6)
    pur = "#8a52c8"
    for cx, cy, s in [(96, 162, 1), (160, 156, 1.05), (128, 176, .85)]:
        stem(p, [(cx, G - 6), (cx, cy)], 7, 7, "#e8e2d0")
        cupflower(p, cx, cy, 44 * s, 58 * s, pur, 3, back=shade(pur, -.22), spread=.3)
        p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(cx), f(cy - 6), f(cx), f(cy - 40 * s), f(cx - 8 * s), f(cy - 4), f(cx - 10 * s), f(cy - 30 * s)), shade(pur, .5), 1.6)
        p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(cx), f(cy - 30 * s), f(cx - 3), f(cy - 62 * s), f(cx), f(cy - 30 * s), f(cx + 4), f(cy - 60 * s)), "#f08a10", 2.6)


@A("snowdrop", "snowdrop")
def snowdrop(p):
    p.shadow(128, 140)
    lf = "#6a9a88"
    wh, ln, grey = "#fbfbf6", "#7e7e76", "#d8d8d0"
    for x, h, s in [(80, 96, 1.2), (124, 62, 1.3), (170, 90, 1.2)]:
        blade(p, (x - 4, G), (x - 26 * s, h + 40), 9, lf, .1)
        blade(p, (x + 4, G), (x + 24 * s, h + 50), 9, shade(lf, -.1), -.1)
        sp = [(x, G), (x + 1, h + 30), (x + 4, h), (x + 14 * s, h - 8), (x + 22 * s, h + 2)]
        p.stroke(smooth(sp, closed=False), outline(STEM), 5.5); p.stroke(smooth(sp, closed=False), "#5a9a4a", 3.4)
        p.leaf((x + 8 * s, h - 8), (x + 2, h + 10), 6, "#6aa858")                       # the spathe
        fx, fy = x + 22 * s, h + 4
        # the two side outer tepals spread, white with a grey shaded half; the inner cup between them, its green V
        for u in (-1, 1):
            d = petal_d((fx, fy + 2), (fx + u * 15 * s, fy + 34 * s), 17 * s)
            p.path(d, wh, line=ln, width=2)
            with clipd(p, d):
                p.path(petal_d((fx + u * 4 * s, fy + 6), (fx + u * 19 * s, fy + 34 * s), 10 * s), grey, line=False)
        cup = smooth([(fx - 6 * s, fy + 6), (fx - 8 * s, fy + 18 * s), (fx - 7 * s, fy + 25 * s, 0), (fx - 3 * s, fy + 23 * s), (fx, fy + 26 * s, 0), (fx + 3 * s, fy + 23 * s), (fx + 7 * s, fy + 25 * s, 0),
                      (fx + 8 * s, fy + 18 * s), (fx + 6 * s, fy + 6)])
        p.path(cup, wh, line=ln, width=2)
        p.stroke("M%s,%s L%s,%s L%s,%s" % (f(fx - 5 * s), f(fy + 17 * s), f(fx), f(fy + 22 * s), f(fx + 5 * s), f(fy + 17 * s)), "#4a9a3a", 2.6)
        p.circle(fx, fy + 1, 3.6 * s, "#6aa848", width=2)


@A("bluebell", "bluebell")
def bluebell(p):
    p.shadow(128, 140)
    lf = "#3f8a3a"
    for t, b in [((60, 150), .12), ((86, 120), .05), ((184, 140), -.1), ((166, 112), -.04), ((120, 120), .02)]:
        blade(p, (128, G), t, 13, shade(lf, -.08 if t[0] < 128 else 0), b)
    sp = [(126, G), (124, 150), (130, 96), (148, 58), (172, 44), (190, 48)]
    p.stroke(smooth(sp, closed=False), outline(STEM), 6.5); p.stroke(smooth(sp, closed=False), "#4f9a3a", 4.2)
    vb = "#5a58c8"
    for (x, y, ang, L) in [(127, 140, 90, 30), (128, 116, 80, 30), (134, 96, 70, 28), (144, 76, 60, 26), (158, 60, 50, 24), (174, 50, 40, 20), (188, 50, 20, 15)]:
        tip = (x + 8, y + 2)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x), f(y), f(x + 8), f(y - 2), f(tip[0] + 2), f(tip[1] + 4)), "#4f9a3a", 2.2)
        bell(p, (tip[0] + 2, tip[1] + 4), L, L * .5, vb, ang=ang + 15, lobes=3, flare=.35)


@A("daffodil", "daffodil")
def daffodil(p):
    p.shadow(128, 150)
    lf = "#5a9a6a"
    for t, b in [((70, 120), .1), ((92, 96), .04), ((188, 128), -.1), ((150, 110), -.04)]:
        blade(p, (128, G), t, 12, shade(lf, -.08 if t[0] < 128 else 0), b)
    pale, trum = "#f6e04a", "#f2b418"
    for sx, top, fx, fy, s in [(120, 92, 92, 74, 1.0), (134, 70, 170, 56, 1.05)]:
        dr = 1 if fx > sx else -1
        sp = [(sx + (128 - sx) * .5, G), (sx, top + 40), (sx, top), (sx + dr * 8, top - 6)]
        p.stroke(smooth(sp, closed=False), outline(STEM), 7); p.stroke(smooth(sp, closed=False), "#5a9a4a", 5)
        p.leaf((sx + dr * 2, top - 2), (sx - dr * 6, top + 20), 8, "#c8b890")                # the papery spathe
        # the six tepals, a star seen at an angle (the flower faces sideways), the trumpet out of it
        with p.group("rotate(%s %s %s)" % (f(-dr * 72), f(fx), f(fy))):
            many(p, ring(fx, fy, 6, 3, 40 * s, 24 * s, .6, 0, "point"), pale)
        ang = math.radians(-18 if dr > 0 else 198)
        ux, uy = math.cos(ang), math.sin(ang)
        nx, ny = -uy, ux
        L, w0, w1 = 34 * s, 9 * s, 16 * s
        q = lambda a, b: (fx + ux * a + nx * b, fy + uy * a + ny * b)
        tube = [q(-2, -w0), q(L * .8, -w1 * .9), (*q(L, -w1 * 1.1), 0), q(L * 1.04, -w1 * .5), q(L, 0), q(L * 1.04, w1 * .5), (*q(L, w1 * 1.1), 0), q(L * .8, w1 * .9), q(-2, w0)]
        p.shape(tube, trum, t=.8)
        oval(p, *q(L, 0), 4.5 * s, w1 * 1.05, shade(trum, -.15), rot=math.degrees(ang), line=outline(trum), width=2)
        p.stroke("M%s,%s L%s,%s" % (*map(f, q(4, -2)), *map(f, q(L * .8, -4))), shade(trum, .3), 2)


@A("dandelion", "dandelion")
def dandelion(p):
    p.shadow(128, 190)
    lf = "#4c9038"
    for ang, L in [(-80, 84), (80, 86), (-50, 70), (50, 72), (-20, 56), (22, 58)]:
        a = math.radians(ang - 90)
        toothed(p, (128, G - 4), (128 + L * math.cos(a), G - 4 + L * .45 * math.sin(a)), 26, shade(lf, -.1 if abs(ang) > 60 else 0), n=4, depth=.5, lobed=True, vein="#9ab868")
    sx = "#8aaa60"
    stem(p, arc(124, G - 6, 90, 74, .08), 6, 5, sx)
    stem(p, arc(132, G - 6, 170, 60, -.06), 6, 5, sx)
    # the yellow head: rows of thin strap florets
    cx, cy = 90, 66
    many(p, ring(cx, cy, 20, 4, 30, 7, .7, 0, "notch"), "#eaa810")
    many(p, ring(cx, cy, 18, 4, 24, 7, .7, 10, "notch"), "#f6c81a")
    many(p, ring(cx, cy, 12, 2, 15, 6, .7, 5, "notch"), "#fad84a")
    p.leaf((cx - 6, cy + 18), (cx - 12, cy + 34), 6, "#6a9a40"); p.leaf((cx + 4, cy + 18), (cx + 10, cy + 34), 6, "#6a9a40")
    # the clock: pappus stars on thin rays round a ball
    cx, cy = 170, 56
    pts = []
    for i in range(26):
        a = 2 * math.pi * i / 26
        pts.append((cx + 34 * math.cos(a), cy + 34 * math.sin(a)))
    p.stroke(" ".join("M%s,%s L%s,%s" % (f(cx), f(cy), f(x), f(y)) for x, y in pts), "#b8b4a8", 1.2)
    stamp(p, smooth([(-5, 0), (0, -5), (5, 0), (0, 5)], t=0) + " M-5,0 L5,0 M0,-5 L0,5", pts, "#ffffff", line="#9a968a", width=1.2)
    p.circle(cx, cy, 6, "#b8a070", width=2)


@A("cornflower", "cornflower")
def cornflower(p):
    p.shadow(128, 130)
    g = "#6e9a6a"
    for b, t, w in [((116, G), (78, 150), 8), ((140, G), (180, 156), 8), ((124, 170), (96, 118), 6), ((134, 150), (166, 120), 6)]:
        p.leaf(b, t, w, g)
    for sp in [[(126, G), (124, 160), (110, 110), (84, 62)], [(126, 190), (150, 140), (168, 104), (176, 84)], [(124, 150), (140, 70), (138, 40)]]:
        p.stroke(smooth(sp, closed=False), outline(g), 5.5); p.stroke(smooth(sp, closed=False), g, 3.6)
    blue = "#2f6fe0"
    for cx, cy, s in [(84, 60, 1.05), (176, 82, .9), (138, 38, .8)]:
        inv = smooth([(cx - 9 * s, cy + 4), (cx - 7 * s, cy + 16 * s), (cx, cy + 22 * s), (cx + 7 * s, cy + 16 * s), (cx + 9 * s, cy + 4)])
        many(p, ring(cx, cy + 2, 9, 6 * s, 30 * s, 13 * s, .8, -180, "fringe", only="back"), shade(blue, -.15))
        many(p, ring(cx, cy + 2, 7, 4 * s, 24 * s, 11 * s, .8, -170, "fringe", only="back"), blue)
        p.path(inv, "#7a9a5a", width=2.2)
        p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(cx - 7 * s), f(cy + 10 * s), f(cx + 7 * s), f(cy + 10 * s), f(cx - 5 * s), f(cy + 15 * s), f(cx + 5 * s), f(cy + 15 * s)), "#3e4a2a", 1.6)
        p.circle(cx, cy + 1, 5 * s, "#4a2a7a", line=False)


@A("lavender", "lavender")
def lavender(p):
    p.shadow(128, 190)
    g = "#8aa88a"
    for i in range(14):
        a = -84 + 168 * i / 13
        r = math.radians(a - 90)
        L = 58 - abs(a) * .2
        blade(p, (128, G - 2), (128 + L * 1.3 * math.cos(r), G - 6 + L * .9 * math.sin(r)), 5, shade(g, -.12 if i % 2 else 0), a / 600)
    pur = "#7a5ab8"
    for i in range(7):
        u = -1 + 2 * i / 6
        top = (128 + u * 86, 44 + abs(u) ** 1.6 * 70)
        sp = arc(128 + u * 20, G - 30, top[0], top[1] + 44, -u * .05, 5)
        p.stroke(smooth(sp, closed=False), outline("#8aa060"), 3.6); p.stroke(smooth(sp, closed=False), "#9ab070", 2)
        spine = arc(top[0], top[1] + 46, top[0] + u * 4, top[1], 0, 6)
        spike(p, spine, 12, pur, seed=i)


@A("hyacinth", "hyacinth")
def hyacinth(p):
    p.shadow(128, 130)
    lf = "#4c9040"
    for t, b, w in [((72, 140), .1, 20), ((186, 136), -.1, 20), ((98, 116), .05, 18), ((158, 112), -.04, 18)]:
        blade(p, (128, G), t, w, shade(lf, -.1 if t[0] < 128 else 0), b)
    stem(p, [(128, G - 8), (128, 120)], 14, 12, "#6aa050")
    blue = "#4a62d8"
    spine = arc(128, 140, 128, 36, 0, 12)
    spike(p, spine, 20, blue, shape="flower", seed=3)
    for x, y in [(110, 120), (144, 110), (118, 90), (138, 70), (124, 52)]:
        p.circle(x, y, 2.6, "#c8d0f8", line=False)
    blade(p, (128, G), (110, 150), 18, lf, .04)
    blade(p, (128, G), (150, 156), 18, shade(lf, .06), -.04)


@A("iris", "iris")
def iris(p):
    p.shadow(128, 140)
    g = "#5a8a7a"
    for x0, t in [(116, (84, 110)), (122, (104, 96)), (136, (158, 104)), (142, (176, 126)), (128, (128, 120))]:
        blade(p, (x0, G), t, 18, shade(g, -.08 if x0 % 4 else 0), 0, at=.4)
    stem(p, [(128, G), (130, 120), (132, 86)], 7, 6, "#5a8a5a")
    p.leaf((131, 120), (140, 96), 8, "#6a9a6a")
    pur = "#5a3aa8"
    cx, cy = 132, 78
    # the three falls hanging out and down, bearded; the three standards arching up and in
    many(p, [petal_d((cx, cy), (cx - 44, cy + 44), 34, "round", -.08), petal_d((cx, cy), (cx + 44, cy + 44), 34, "round", .08)], shade(pur, -.1))
    many(p, [petal_d((cx, cy), (cx + 2, cy + 56), 32, "round")], pur)
    p.stroke("M%s,%s L%s,%s" % (f(cx + 1), f(cy + 6), f(cx + 2), f(cy + 32)), "#f2c020", 5)
    p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(cx - 8), f(cy + 18), f(cx - 4), f(cy + 40), f(cx + 10), f(cy + 18), f(cx + 7), f(cy + 40)), shade(pur, .4), 1.6)
    many(p, [petal_d((cx - 2, cy), (cx - 22, cy - 46), 30, "round", -.1), petal_d((cx + 2, cy), (cx + 24, cy - 46), 30, "round", .1)], shade(pur, .1))
    many(p, [petal_d((cx, cy + 2), (cx, cy - 52), 30, "round")], shade(pur, .2))


@A("foxglove", "foxglove")
def foxglove(p):
    p.shadow(128, 170)
    lf = "#5a8a48"
    for ang, L in [(-76, 74), (76, 76), (-46, 64), (48, 64)]:
        a = math.radians(ang - 90)
        toothed(p, (128, G - 4), (128 + L * math.cos(a), G - 4 + L * .5 * math.sin(a)), 30, shade(lf, -.08 if abs(ang) > 60 else 0), n=7, depth=.08, vein=shade(lf, -.3))
    stem(p, arc(124, G - 4, 116, 22, .02, 9), 8, 4, "#5a8a40")
    pink = "#c85aa8"
    rows = [(116, 150, -1), (117, 140, 1), (117, 126, -1), (117, 114, 1), (117, 100, -1), (117, 88, 1), (116, 76, -1), (116, 66, 1), (116, 56, -1), (116, 48, 1)]
    for i, (x, y, side) in enumerate(rows):
        s = 1 - i * .06
        if i >= 7:
            oval(p, x + side * 8, y + 4, 6 * s, 8 * s, shade(pink, .1), line=outline(pink), width=1.8)
            continue
        ang = 90 - side * 48
        tip = (x + side * 4, y - 6)
        bell(p, tip, 44 * s, 26 * s, pink if side > 0 else shade(pink, -.12), ang=ang, lobes=2, flare=.12)
        a = math.radians(ang)
        mx, my = tip[0] + 36 * s * math.cos(a), tip[1] + 36 * s * math.sin(a)
        stamp(p, circle_d(1.5), [(mx - 3, my - 2), (mx + 1, my + 1), (mx - 1, my + 4), (mx + 3, my - 3)], "#5a1a4a")
    for i in range(4):
        p.circle(116 + (i % 2 * 2 - 1) * 4, 40 - i * 7, 4 - i * .6, "#7aa050", width=1.8)


# ---- garden flowers -----------------------------------------------------------------------------------------------------
def rose_bloom(p, cx, cy, r, col, open_=1.0):
    """a rose seen from the side and a little above: outer petals cupped round a spiralled heart"""
    dk = shade(col, -.22)
    many(p, [petal_d((cx, cy + r * .3), (cx + u * r * 1.05, cy - r * .55), r * .95) for u in (-1, 1)], dk)
    p.path(smooth([(cx - r * .9, cy - r * .35), (cx - r * .5, cy + r * .55), (cx, cy + r * .75), (cx + r * .5, cy + r * .55), (cx + r * .9, cy - r * .35),
                   (cx + r * .5, cy - r * .62), (cx, cy - r * .5), (cx - r * .5, cy - r * .62)]), col)
    many(p, [petal_d((cx, cy + r * .78), (cx - r * .85, cy - r * .12), r * .9, "round"), petal_d((cx, cy + r * .78), (cx + r * .85, cy - r * .1), r * .9)],
         shade(col, .06))
    many(p, [petal_d((cx + r * .1, cy + r * .8), (cx + r * .05, cy - r * .02), r * .95)], shade(col, .12))
    p.stroke(smooth([(cx - r * .4, cy - r * .4), (cx - r * .1, cy - r * .62), (cx + r * .35, cy - r * .5), (cx + r * .2, cy - r * .25),
                     (cx - r * .1, cy - r * .35), (cx, cy - r * .48)], closed=False), outline(col), 2.2)


@A("rose", "rose")
def rose(p):
    p.shadow(128, 150)
    st, lf = "#4a7a32", "#3f7a30"
    sp = [(124, G), (126, 170), (120, 120), (124, 84)]
    p.stroke(smooth(sp, closed=False), outline(st), 8); p.stroke(smooth(sp, closed=False), st, 5.6)
    sp2 = [(125, 160), (150, 130), (166, 100), (172, 86)]
    p.stroke(smooth(sp2, closed=False), outline(st), 6); p.stroke(smooth(sp2, closed=False), st, 4)
    for x, y, d in [(124, 210, 1), (123, 182, -1), (121, 140, 1), (122, 108, -1), (144, 136, 1)]:
        p.shape([(x, y - 4), (x + d * 7, y - 8, 0), (x, y + 3)], "#a8603a", width=1.6)
    for b, t in [((122, 196), (66, 176)), ((126, 150), (186, 160)), ((121, 128), (70, 116))]:
        compound(p, b, t, 2, 17, lf, kind="point", width=2)
    rose_bloom(p, 124, 70, 40, "#c8182e")
    oval(p, 174, 74, 9, 14, "#c8182e", rot=20)                                              # a bud in its sepals
    p.leaf((172, 88), (160, 66), 7, lf); p.leaf((174, 88), (188, 68), 7, lf)
    calyx_y = 104
    for u in (-1, 0, 1):
        p.leaf((124, calyx_y), (124 + u * 22, calyx_y + 10 - abs(u) * 4), 8, lf)


@A("lily", "lily")
def lily(p):
    p.shadow(128, 110)
    st = "#4c8a3a"
    stem(p, arc(126, G, 128, 90, .02, 7), 8, 6, st)
    for i in range(10):
        y = 216 - i * 12
        d = 1 if i % 2 else -1
        p.leaf((127, y), (127 + d * (36 - i * 1.4), y - 16), 9, shade(st, -.05 * (i % 2)), bend=d * .1)
    orng = "#f08a2a"
    for (fx, fy, ang, r) in [(84, 74, 200, 46), (170, 66, -20, 48), (128, 40, -90, 0)]:
        sp = [(128, 104), ((128 + fx) / 2, fy + 24), (fx, fy + 4)]
        p.stroke(smooth(sp, closed=False), outline(st), 5.5); p.stroke(smooth(sp, closed=False), st, 3.6)
        if not r:
            oval(p, fx, fy, 8, 22, shade(orng, -.05), rot=6)
            p.stroke("M%s,%s L%s,%s" % (f(fx), f(fy - 18), f(fx + 1), f(fy + 16)), shade(orng, -.3), 1.6)
            continue
        # a freckled six-pointed star of recurved tepals round a throat, long stamens out of it
        a = math.radians(ang)
        with p.group("rotate(%s %s %s)" % (f(ang - 90 if ang < 90 else ang - 270), f(fx), f(fy))):
            many(p, ring(fx, fy, 3, 4, r, r * .5, .78, -90 + 60, "point"), shade(orng, -.15))
            many(p, ring(fx, fy, 3, 4, r * 1.02, r * .52, .78, -90, "point"), orng)
            for k in range(6):
                t = math.radians(-90 + 60 * k)
                p.stroke("M%s,%s L%s,%s" % (f(fx + 6 * math.cos(t)), f(fy + 5 * math.sin(t)), f(fx + r * .7 * math.cos(t)), f(fy + r * .55 * math.sin(t))), shade(orng, -.2), 1.6)
            stamp(p, circle_d(1.7), [(fx + rr * math.cos(math.radians(-60 + 60 * k + 25)), fy + rr * .78 * math.sin(math.radians(-60 + 60 * k + 25))) for k in range(6) for rr in (r * .3, r * .5)], "#6a2a12")
            p.circle(fx, fy, 6, "#d8a020", line=False)
        e = [(fx + math.cos(a + u) * r * .95, fy + math.sin(a + u) * r * .75) for u in (-.35, -.12, .12, .35)]
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(fx), f(fy), f(x), f(y)) for x, y in e), "#e0d080", 1.6)
        for x, y in e: oval(p, x, y, 4.5, 2, "#7a3a18", rot=math.degrees(a) + 90, line=False)


def _pompom(p, cx, cy, r, col, sq=.8, rows=4, n=16, kind="round", seed=0, heart=None):
    """a double flower: rows of petals, each smaller and lighter, round a little heart"""
    for k in range(rows):
        rr = r * (1 - k / (rows + .6))
        c = shade(col, -.18 + .1 * k) if k else shade(col, -.15)
        many(p, ring(cx, cy - k * r * .06, n - k * 2, rr * .2, rr, rr * .5, sq, 11 * k, kind, .2, seed + k), c)
    if heart: p.circle(cx, cy - rows * r * .06, r * .12, heart, line=outline(heart), width=1.6)


@A("marigold", "marigold")
def marigold(p):
    p.shadow(128, 200)
    lf = "#3a6a2a"
    for i in range(7):
        u = -1 + 2 * i / 6
        leaflets(p, (128 + u * 30, G - 4), (128 + u * 100, 180 - (1 - abs(u)) * 50), 5, 15, shade(lf, -.08 if i % 2 else .05))
    for x, y, r, c in [(82, 130, 32, "#f08a10"), (176, 124, 34, "#f6be1e"), (126, 90, 38, "#f08a10"), (130, 156, 28, "#f6be1e")]:
        stem(p, [(128 + (x - 128) * .3, G - 10), (x, y + 10)], 4, 3, "#4a7a32")
        for k, (rk, ck) in enumerate([(1, -.2), (.78, -.05), (.54, .08), (.3, .2)]):
            p.path(scallop_d(x, y - k * 3, r * rk, r * rk * .82, 18 - k * 3, 1.25, k * 9), shade(c, ck), width=2.2)
        p.stroke(" ".join("M%s,%s l%s,%s" % (f(x + r * .7 * math.cos(t)), f(y + r * .58 * math.sin(t)), f(-r * .2 * math.cos(t)), f(-r * .16 * math.sin(t)))
                          for t in (j * .7 for j in range(9))), shade(c, -.35), 1.4)


@A("dahlia", "dahlia")
def dahlia(p):
    p.shadow(128, 160)
    lf, st = "#3f7a34", "#4c7a30"
    stem(p, arc(126, G, 120, 120, .02), 9, 7, st)
    stem(p, arc(126, 200, 186, 134, -.05), 6, 5, st)
    for b, t in [((126, 206), (64, 186)), ((124, 170), (188, 184)), ((122, 148), (70, 130))]:
        compound(p, b, t, 2, 22, lf, kind="point")
    red = "#c81e34"
    for k in range(5):
        rr = 58 - k * 10
        many(p, ring(120, 82 - k * 2, 20 - k * 2, rr * .3, rr, rr * .32, .8, 9 * k, "point", .1, k), shade(red, -.2 + k * .07))
    p.circle(120, 74, 6, "#f0c030", width=2)
    _pompom(p, 186, 126, 18, "#e87aa8", .8, 3, 14, "point", 9)


@A("chrysanthemum", "chrysanthemum")
def chrysanthemum(p):
    p.shadow(128, 210)
    lf = "#4a6e44"
    for i in range(7):
        u = -1 + 2 * i / 6
        toothed(p, (128 + u * 30, G - 4), (128 + u * 104, 176 - (1 - abs(u)) * 50), 34, shade(lf, -.08 if i % 2 else .03), n=3, depth=.4, lobed=True,
                vein=shade(lf, -.3))
    yel = "#e8a818"
    heads = [(62, 128, 28), (194, 122, 28), (100, 86, 32), (160, 80, 32), (128, 132, 30)]
    for x, y, r in heads:
        stem(p, [(128 + (x - 128) * .2, G - 10), (x, y + 6)], 4, 3, "#4a6a30")
    for x, y, r in heads:
        many(p, ring(x, y, 16, r * .2, r, r * .24, .85, 0, "round", .1, x), shade(yel, -.15))
        many(p, ring(x, y - 1, 12, r * .15, r * .72, r * .24, .85, 15, "round", .1, y), yel)
        p.path(scallop_d(x, y - 2, r * .32, r * .27, 10, 1.3), "#c8c040", width=2)


@A("carnation", "carnation")
def carnation(p):
    p.shadow(128, 150)
    g = "#7a9e9a"
    # a tuft of grey grassy leaves at the foot, the stems knotted, one pair of narrow leaves at each knot
    for i in range(9):
        u = -1 + 2 * i / 8
        blade(p, (128 + u * 8, G), (128 + u * 70, 176 - (1 - abs(u)) * 20), 7, shade(g, -.08 if i % 2 else 0), -u * .12)
    stems = [(96, 70, -1), (128, 46, 1), (162, 80, 1)]
    for x, top, d in stems:
        sp = [(128 + (x - 128) * .2, G - 6), (x + d * 2, (G + top) / 2), (x, top + 30)]
        p.stroke(smooth(sp, closed=False), outline(g), 6); p.stroke(smooth(sp, closed=False), g, 4)
        y = (G + top) / 2 + 6
        xx = x + d * 2 - (x - 128) * .08
        p.circle(xx, y, 3.4, g, width=1.6)
        for e in (-1, 1):
            blade(p, (xx, y), (xx + e * 22, y - 26), 5, shade(g, -.06 if e < 0 else 0), e * .1)
    red = "#c8122c"
    for cx, cy, s in [(96, 66, .95), (128, 42, 1.05), (162, 76, .9)]:
        many(p, ring(cx, cy, 7, 4, 34 * s, 22 * s, .6, -180, "fringe", only="back"), shade(red, -.2))
        many(p, ring(cx, cy + 2, 5, 4, 28 * s, 22 * s, .6, -170, "fringe", only="back"), red)
        many(p, [petal_d((cx, cy + 4), (cx + u * 12 * s, cy - 14 * s), 18 * s, "fringe") for u in (-1, 1)], shade(red, .12))
        p.path(smooth([(cx - 7 * s, cy + 2), (cx - 5 * s, cy + 28 * s), (cx, cy + 32 * s), (cx + 5 * s, cy + 28 * s), (cx + 7 * s, cy + 2)]), g, width=2.2)
        p.stroke("M%s,%s L%s,%s" % (f(cx - 4 * s), f(cy + 6), f(cx - 4 * s), f(cy + 22 * s)), shade(g, -.25), 1.4)


@A("pansy", "pansy")
def pansy(p):
    p.shadow(128, 190)
    lf = "#4a8a3a"
    for i in range(9):
        u = -1 + 2 * i / 8
        p.leaf((128 + u * 20, G - 4), (128 + u * 92, 200 - (1 - abs(u)) * 46), 26, shade(lf, -.1 if i % 2 else 0), bend=u * .08, vein=shade(lf, -.3))
    pur, yel = "#5a2a98", "#f2c820"
    for cx, cy, s in [(80, 120, .9), (176, 112, .95), (128, 84, 1.1), (132, 156, .8)]:
        stem(p, arc(128, G - 8, cx, cy + 20 * s, 0), 4, 3, STEM)
        many(p, [petal_d((cx, cy), (cx - 26 * s, cy - 36 * s), 36 * s), petal_d((cx, cy), (cx + 26 * s, cy - 36 * s), 36 * s)], pur)
        many(p, [petal_d((cx, cy), (cx - 36 * s, cy + 2 * s), 30 * s), petal_d((cx, cy), (cx + 36 * s, cy + 2 * s), 30 * s)], yel)
        many(p, [petal_d((cx, cy - 2), (cx, cy + 40 * s), 44 * s)], yel)
        # the face: a dark blotch with rays, the little white eye
        p.path(smooth([(cx - 14 * s, cy - 2), (cx, cy - 6 * s), (cx + 14 * s, cy - 2), (cx + 12 * s, cy + 14 * s), (cx, cy + 24 * s), (cx - 12 * s, cy + 14 * s)]), "#3a1a58", line=False)
        many(p, [petal_d((cx - 6 * s, cy), (cx - 24 * s, cy + 4 * s), 9 * s, "point"), petal_d((cx + 6 * s, cy), (cx + 24 * s, cy + 4 * s), 9 * s, "point")], "#3a1a58", line=False)
        p.circle(cx, cy + 1, 3.4 * s, WHITE, line=False)
        p.circle(cx, cy + 2, 1.6 * s, "#f08a10", line=False)


@A("peony", "peony")
def peony(p):
    p.shadow(128, 210)
    lf = "#3a6e34"
    # green stems up to the blooms, then a mound of compound leaves, each cut into three three-lobed segments
    for x, y in [(76, 116), (178, 110), (128, 80)]:
        p.limb((128 + (x - 128) * .2, G - 4), (x, y), 4, 3, "#4a7a3a")
    rows = [(7, 104, 210, 202, 24), (7, 90, 190, 160, 50), (3, 24, 206, 150, 10)]
    for row, (n, spread, ybase, ytip, lift) in enumerate(rows):
        for i in range(n):
            u = -1 + 2 * i / (n - 1)
            m = (128 + u * spread * .4, ybase - (1 - abs(u)) * 6)
            t = (128 + u * spread, ytip - (1 - abs(u)) * lift)
            a0 = math.atan2(t[1] - m[1], t[0] - m[0])
            L = math.hypot(t[0] - m[0], t[1] - m[1])
            ds = []
            for da in (-.6, 0, .6):
                mm = (m[0] + L * .3 * math.cos(a0 + da), m[1] + L * .3 * math.sin(a0 + da))
                for db, k in ((-.4, .45), (0, .7), (.4, .45)):
                    aa = a0 + da + db
                    ds.append(petal_d(mm, (mm[0] + L * k * math.cos(aa), mm[1] + L * k * math.sin(aa)), 15, "point"))
            many(p, ds, shade(lf, (-.1 if i % 2 else -.02) + .06 * row), width=2)
    pink = "#e87aa0"
    for cx, cy, r in [(76, 116, 38), (178, 110, 40), (128, 80, 46)]:
        many(p, ring(cx, cy, 9, r * .2, r, r * .7, .78, 0, "round", .2, cx), shade(pink, -.15))
        many(p, ring(cx, cy - 3, 8, r * .15, r * .8, r * .6, .78, 20, "round", .2, cy), pink)
        many(p, ring(cx, cy - 6, 7, r * .1, r * .56, r * .5, .78, 5, "round", .3, r), shade(pink, .15))
        many(p, ring(cx, cy - 8, 5, r * .05, r * .3, r * .36, .78, 30, "round", .3, 1), shade(pink, .3))


@A("petunia", "petunia")
def petunia(p):
    p.shadow(128, 210)
    lf = "#4f8a3a"
    for i in range(12):
        u = -1 + 2 * i / 11
        p.leaf((128 + u * 30, G - 4), (128 + u * 106, 196 - (1 - abs(u)) * 70), 30, shade(lf, -.1 if i % 2 else 0), bend=u * .06, round_=.55)
    pur = "#7a2a9a"
    vein = "#3a0c4a"
    # two trumpets seen from the side: a narrow tube flaring into the five-lobed mouth
    for x, y, d in [(46, 112, -1), (210, 104, 1)]:
        ang = math.radians(-35 if d > 0 else 215)
        ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
        q = lambda s, o: (x + ux * s + nx * o, y + uy * s + ny * o)
        p.shape([q(0, -4), q(20, -6), (*q(34, -20), 0), q(36, 0), (*q(34, 20), 0), q(20, 6), q(0, 4)], pur, t=.8)
        oval(p, *q(34, 0), 6, 19, shade(pur, -.2), rot=math.degrees(ang), line=outline(pur), width=2)
        p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (*map(f, q(4, 0)), *map(f, q(30, -8)), *map(f, q(4, 0)), *map(f, q(30, 8))), vein, 1.4)
        p.leaf(q(-2, 0), q(-14, 0), 8, "#5a9a40")
    for cx, cy, r in [(70, 150, 30), (186, 144, 30), (124, 104, 36), (98, 186, 26), (162, 186, 27), (160, 66, 24)]:
        ds = []
        for i in range(5):
            a = math.radians(-90 + 72 * i)
            ds.append(petal_d((cx, cy), (cx + r * math.cos(a), cy + r * .85 * math.sin(a)), r * 1.15, "round"))
        many(p, ds, pur)
        # dark veins running into the deep throat of the funnel
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(cx), f(cy), f(cx + r * .8 * math.cos(a)), f(cy + r * .7 * math.sin(a)))
                          for a in (math.radians(-90 + 36 * i + 18) for i in range(10))), vein, 1.4)
        p.circle(cx, cy, r * .26, shade(pur, -.45), line=False)
        p.circle(cx, cy, r * .08, "#e8e0a0", line=False)


@A("gladiolus", "gladiolus")
def gladiolus(p):
    p.shadow(128, 120)
    g = "#4a8a4a"
    for x0, t, b in [(118, (82, 70), .04), (124, (106, 46), .01), (134, (176, 84), -.04), (128, (146, 110), 0)]:
        blade(p, (x0, G), t, 18, shade(g, -.08 if x0 < 126 else 0), b, at=.5)
    stem(p, arc(126, G, 118, 22, .03, 9), 7, 4, "#5a9a4a")
    red, yel = "#d8302a", "#f6d04a"
    # a one-sided spike of open funnel flowers facing out, overlapping, opening from the bottom; buds at the top
    for i in range(3):
        y = 40 + i * 12
        x = 118 + i * .6
        p.leaf((x, y + 10), (x + 6 + i * 2, y - 12), 9, "#7ab050")
        if i: p.leaf((x + 1, y + 8), (x + 5 + i * 2, y - 6), 7, shade(red, -.1))
    for i in range(5, -1, -1):
        y = 186 - i * 24
        x = 124 - i * 1.2
        s = 1.05 - i * .07
        fx, fy = x + 18 * s, y - 8 * s
        p.leaf((x, y + 10), (x - 2, y - 14), 9, "#6a9a4a")
        # six ruffled tepals: three behind, three in front, the lowest the biggest lip; a pale throat
        many(p, ring(fx, fy, 3, 3, 30 * s, 26 * s, .85, -90, "round", .15, i), shade(red, -.15))
        many(p, ring(fx, fy + 2, 3, 3, 28 * s, 24 * s, .85, -30, "round", .15, i + 9), red)
        p.path(petal_d((fx, fy), (fx, fy - 18 * s), 14 * s, "round"), yel, line=False)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(fx), f(fy), f(fx + 22 * s * math.cos(t)), f(fy + 20 * s * math.sin(t))) for t in (k * math.pi / 3 + .5 for k in range(6))), shade(red, -.3), 1.2)
        p.circle(fx, fy, 3 * s, "#f8f0d8", line=False)


@A("convallaria", "convallaria")
def convallaria(p):
    p.shadow(128, 140)
    lf = "#3e8a3e"
    p.path(petal_d((118, G), (64, 92), 54, "point"), shade(lf, -.1))
    p.path(petal_d((132, G), (188, 100), 56, "point"), lf)
    p.stroke("M118,228 L70,98 M132,228 L184,104", shade(lf, -.3), 1.8)
    sp = [(124, G), (122, 150), (124, 96), (142, 58), (172, 44), (198, 52)]
    p.stroke(smooth(sp, closed=False), outline(STEM), 6); p.stroke(smooth(sp, closed=False), "#6aa858", 4)
    for x, y, s in [(122, 132, 1.25), (123, 106, 1.25), (128, 82, 1.2), (138, 62, 1.1), (154, 49, 1), (172, 44, .85), (190, 48, .7)]:
        bx, by = x + 14 * s, y + 9 * s
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x), f(y), f(x + 12 * s), f(y - 2), f(bx), f(by - 2)), "#6aa858", 2.2)
        p.path(smooth([(bx - 9 * s, by + 12 * s, 0), (bx - 10 * s, by + 4 * s), (bx, by - 3 * s), (bx + 10 * s, by + 4 * s), (bx + 9 * s, by + 12 * s, 0),
                       (bx + 4.5 * s, by + 9 * s), (bx, by + 13 * s, 0), (bx - 4.5 * s, by + 9 * s)]), "#fbfaf2", line="#6e7a62", width=2)


@A("clover", "clover")
def clover(p):
    p.shadow(128, 200)
    lf = "#4a8f3a"
    def trefoil(x, y, s, c):
        for a in (-90, 30, 150):
            r = math.radians(a)
            tip = (x + 20 * s * math.cos(r), y + 20 * s * math.sin(r) * .7)
            p.path(petal_d((x, y), tip, 20 * s, "round"), c, width=2.2)
            m = (x + 10 * s * math.cos(r), y + 10 * s * math.sin(r) * .7)
            p.stroke("M%s,%s l%s,%s M%s,%s l%s,%s" % (f(m[0]), f(m[1]), f(-4 * s * math.sin(r) - 3 * s * math.cos(r)), f(4 * s * math.cos(r) * .7 - 3 * s * math.sin(r) * .7),
                                                       f(m[0]), f(m[1]), f(4 * s * math.sin(r) - 3 * s * math.cos(r)), f(-4 * s * math.cos(r) * .7 - 3 * s * math.sin(r) * .7)), "#c8e0b0", 2)
    for x, y, s in [(54, 196, 1.1), (98, 190, 1.2), (160, 196, 1.15), (204, 190, 1.05), (76, 160, 1), (186, 156, 1), (128, 206, 1.1)]:
        stem(p, [(128 + (x - 128) * .4, G), (x, y)], 3, 3, "#6a9a4a")
        trefoil(x, y, s, shade(lf, -.08 if x % 3 else 0))
    pink = "#c8407a"
    for cx, cy, r in [(96, 90, 19), (160, 76, 20), (130, 128, 17)]:
        stem(p, arc(128, G, cx, cy + r * .7, .04 * (1 if cx < 128 else -1)), 4.5, 3.5, "#6a9a4a")
        p.leaf((cx, cy + r * .8), (cx - 22, cy + r * .8 + 12), 10, lf); p.leaf((cx, cy + r * .8), (cx + 22, cy + r * .8 + 10), 10, shade(lf, -.1))
        oval(p, cx, cy, r * .9, r, shade(pink, -.12))
        pts = [(cx + r * .62 * math.cos(t) * k, cy + r * .7 * math.sin(t) * k) for k in (.4, .8) for t in (2 * math.pi * j / (7 if k < .5 else 13) for j in range(7 if k < .5 else 13))]
        stamp(p, petal_d((0, 4), (0, -6), 8, "round"), pts, shade(pink, .12), line=outline(pink), width=1.2)
        p.circle(cx, cy - 2, 3, shade(pink, .3), line=False)


@A("thistle", "thistle")
def thistle(p):
    p.shadow(128, 160)
    g = "#5a8a5a"
    stem(p, arc(128, G, 126, 80, .02), 9, 7, g)
    for sp in ([(127, 150), (100, 110), (84, 76)], [(127, 140), (156, 106), (172, 70)]):
        p.stroke(smooth(sp, closed=False), outline(g), 7); p.stroke(smooth(sp, closed=False), g, 5)
    for b, t, w in [((126, 212), (54, 196), 34), ((128, 196), (204, 182), 34), ((127, 170), (76, 150), 28), ((128, 160), (180, 146), 26)]:
        toothed(p, b, t, w, shade(g, -.06), n=5, depth=.45, lobed=True, vein="#c0d8b8")
        L = math.hypot(t[0] - b[0], t[1] - b[1])
    pur = "#a03a9a"
    for cx, cy, s in [(84, 64, 1), (172, 58, 1), (126, 70, 1.15)]:
        bulb = smooth([(cx - 18 * s, cy), (cx - 16 * s, cy + 16 * s), (cx, cy + 26 * s), (cx + 16 * s, cy + 16 * s), (cx + 18 * s, cy)])
        rays = " ".join("M%s,%s L%s,%s" % (f(cx + 14 * s * u), f(cy + 2), f(cx + 34 * s * u), f(cy - 30 * s * (1 - abs(u) * .4))) for u in [k / 6 - 1 for k in range(13)])
        p.stroke(rays, outline(pur), 6.5); p.stroke(rays, pur, 4)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(cx + 12 * s * u), f(cy + 2), f(cx + 26 * s * u), f(cy - 24 * s * (1 - abs(u) * .3))) for u in [k / 4 - 1 for k in range(9)]), shade(pur, .25), 2.6)
        p.path(bulb, "#7a9a6a", width=2.4)
        with clipd(p, bulb):
            p.stroke(" ".join("M%s,%s l%s,%s" % (f(cx - 26 * s + 8 * k * s), f(cy + 30 * s), f(16 * s), f(-34 * s)) for k in range(7)), "#4a6a3a", 1.6)
            p.stroke(" ".join("M%s,%s l%s,%s" % (f(cx + 26 * s - 8 * k * s), f(cy + 30 * s), f(-16 * s), f(-34 * s)) for k in range(7)), "#4a6a3a", 1.6)
        p.stroke(" ".join("M%s,%s l%s,%s" % (f(cx + 16 * s * u), f(cy + 6 + 10 * s * (1 - abs(u))), f(10 * u * s), f(2)) for u in (-1, -.5, .5, 1)), "#e8e0b0", 1.6)


@A("nettle", "nettle")
def nettle(p):
    p.shadow(128, 150)
    g, lf = "#4a7a3a", "#3f7a34"
    for x0, top in [(108, 36), (150, 64)]:
        stem(p, [(x0, G), (x0 + 2, top)], 6, 4, g)
        n = 4
        for k in range(n):
            y = G - 34 - k * (G - top - 34) / n
            s = 1.05 - k * .14
            for d in (-1, 1):
                toothed(p, (x0 + d * 2, y), (x0 + d * 54 * s, y + 12 * s), 32 * s, shade(lf, -.1 if d < 0 else 0), n=6, depth=.25, round_=.3, vein=shade(lf, -.3))
        many(p, [petal_d((x0, top + 8), (x0 + 3, top - 16), 14, "point")], lf)
        # drooping green flower catkins out of the leaf axils, hanging below the leaves
        for k in (0, 1, 2):
            y = G - 34 - k * (G - top - 34) / n
            for d in (-1, 1):
                sp = [(x0 + d * 3, y), (x0 + d * 12, y + 10), (x0 + d * 15, y + 34)]
                p.stroke(smooth(sp, closed=False), "#3a5a2a", 4.4); p.stroke(smooth(sp, closed=False), "#9ab868", 2.4)
                stamp(p, circle_d(2.2), [(x0 + d * (8 + 2 * j), y + 6 + 6 * j) for j in range(5)], "#b0c878", line="#4a6a3a", width=1)
