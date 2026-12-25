"""mm_clothing_1.py -- clothing, second batch: regional garments (poncho, huipil, sarafan, kirtle, hood, a zip), footwear
in side view facing right (objects/footwear-headwear), hats in 3/4 view, and jewellery front view (objects/jewellery).
Built from clothinglib; every picture stands on the same soft ground shadow just under its lowest edge (BOTTOM)."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, oval_d, regular_d, f
from householdlib import dashed, seg, dots_d, eo, fringe, feather_d
from furniturelib import ribbon_d
from clothinglib import (M, full, sym_d, both, top, neckline, skirt_half, band, buttons, stitch, creases, stripes, checks,
                         knit, rib, dots, reoutline, Mx, fur_d, fur_tufts, scallop_d, ruffle, silk, lace_band, resample, clipbox,
                         star_d, arc_pts, leafq_d, gem, chain, beads, pair, lace_side, welt, brim_d,
                         CX, COTTON_W, LINEN, LEATHER, LEATHER_D, SUEDE, CAMEL, KHAKI, NAVY, BLACK, CHARCOAL, BURGUNDY,
                         FOREST, RED, YELLOW, GOLD, SILVER, WHITE, IVORY, CREAM, PINK, SKY)

CL, FH, JW = "objects/clothing/", "objects/footwear-headwear/", "objects/jewellery/"
GOLD_L, GOLD_D = "#ecc75a", "#b8892a"
PEARL = "#f4efe6"

# the lowest edge of each picture (its soft ground shadow sits just under it); 228 when not listed
BOTTOM = {}


def A(group, id_, title, three_d="-", word="-", note="", bottom=228, scale=1.0, dx=0, shadow=150):
    """register a picture; it is drawn over the shared ground shadow (centred under its lowest edge, `bottom`), scaled
    by `scale` about the middle of that edge and shifted by dx when it would otherwise crowd the box"""
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    reg = asset(group + id_, title, **meta)
    BOTTOM[id_] = bottom

    def wrap(fn):
        def draw(p):
            b = BOTTOM.get(id_, 228)
            p.shadow(128 + dx, shadow, y=min(b + 3, 240), h=9, opacity=.15)
            if scale != 1 or dx:
                with p.group("translate(%s %s) scale(%s) translate(-128 %s)" % (f(128 + dx), f(b), f(scale), f(-b))):
                    fn(p)
            else:
                fn(p)
        reg(draw)
        return fn
    return wrap


def dk(c, k=-.22): return shade(c, k)


def T(x, y): return "translate(%s %s)" % (f(x), f(y))


# ==== garments ==========================================================================================================
@A(CL, "poncho", "Poncho", note="Andean-style woven wool poncho: a slit neck with a bound edge, bold woven stripes, fringed sides",
   bottom=226)
def poncho(p):
    c = "#b8322e"
    half = [(0, 40), (16, 38, 0), (62, 62), (100, 98, 0), (104, 112), (98, 196, 0), (60, 206), (0, 214, 0)]
    body = p.path(sym_d(half, t=.6), c)
    # woven vertical warp stripes (the Andean poncho's stripes run lengthwise)
    with p.clip(body):
        for x, w, col in ((CX - 70, 10, "#2c3d6b"), (CX - 56, 4, GOLD), (CX - 48, 8, "#f1e6cc"), (CX - 34, 4, "#2c3d6b"),
                          (CX - 26, 6, GOLD), (CX + 26, 6, GOLD), (CX + 34, 4, "#2c3d6b"), (CX + 48, 8, "#f1e6cc"),
                          (CX + 56, 4, GOLD), (CX + 70, 10, "#2c3d6b")):
            p.rect(x - w / 2, 20, w, 220, col, line=False)
        # small woven diamonds in the light stripes
        ds = ""
        for x in (CX - 48, CX + 48):
            for y in range(70, 200, 14):
                ds += poly([(x, y - 5), (x + 3.5, y), (x, y + 5), (x - 3.5, y)])
        p.path(ds, "#b8322e", line=False)
    p.path(body, "none")
    creases(p, [[(70, 100), (62, 180)], [(186, 100), (194, 180)], [(108, 120), (104, 190)], [(150, 120), (154, 190)]], dk(c, -.25))
    # the neck slit with a bound edge
    p.path(smooth([(CX - 16, 38, 0), (CX, 46), (CX + 16, 38, 0), (CX + 3, 64, 0), (CX - 3, 64, 0)], t=.6), dk(c, -.5))
    p.stroke(smooth([(CX - 16, 38), (CX - 4, 62), (CX, 66), (CX + 4, 62), (CX + 16, 38)], closed=False), "#2c3d6b", 4)
    # fringe along both side hems
    fringe(p, (CX - 98, 196), (CX - 30, 210), 10, 14, "#f1e6cc", lean=-.1, w=2.4)
    fringe(p, (CX + 30, 210), (CX + 98, 196), 10, 14, "#f1e6cc", lean=.1, w=2.4)
    fringe(p, (CX - 28, 211), (CX + 28, 211), 7, 14, "#f1e6cc", w=2.4)


def _flower(p, x, y, r, col, centre=GOLD):
    """a stylised embroidered blossom (eight petal dots round a centre)"""
    pts = [(x + r * math.cos(math.pi * i / 4), y + r * math.sin(math.pi * i / 4)) for i in range(8)]
    p.stroke(dots_d(pts), col, r * .9)
    p.stroke(dots_d([(x, y)]), centre, r * .9)


@A(CL, "huipil", "Huipil", "clothes/huipil", note="Maya-style huipil: a loose square tunic of white backstrap-woven cotton, "
   "a square embroidered yoke round the neck opening with flowers and birds' zigzags, embroidered bands down the seams and at the hem",
   bottom=212)
def huipil(p):
    c = "#f5f1e6"
    half = [(0, 44), (22, 44, 0), (92, 50, 0), (96, 120, 0), (80, 122, 0), (78, 210, 0), (0, 212, 0)]
    body = p.path(sym_d(half, t=.2), c)
    creases(p, [[(66, 140), (64, 200)], [(190, 140), (192, 200)], [(40, 60), (44, 110)], [(216, 60), (212, 110)]], "#d8d0bc")
    # the square yoke of embroidery round the neck
    yk = rect_d(CX - 48, 46, 96, 82, 2)
    p.path(yk, "#d23c4e", width=2.4)
    p.path(rect_d(CX - 42, 52, 84, 70, 2), "#f5f1e6", line="#9a2a3a", width=1.6)
    # flowers and zigzags in the yoke
    for (x, y, col) in ((CX - 30, 66, "#2f6fb0"), (CX + 30, 66, "#2f6fb0"), (CX - 30, 106, "#e08a2e"), (CX + 30, 106, "#e08a2e"),
                        (CX, 112, "#7a3c8f")):
        _flower(p, x, y, 5, col)
    zz = smooth([(CX - 40, 88), (CX - 34, 82, 0), (CX - 28, 88, 0), (CX - 22, 82, 0), (CX - 16, 88, 0)], closed=False, t=0)
    p.stroke(zz, "#2e8a5a", 2.6)
    p.stroke(smooth(Mx([(CX - 40, 88), (CX - 34, 82, 0), (CX - 28, 88, 0), (CX - 22, 82, 0), (CX - 16, 88, 0)]), closed=False, t=0), "#2e8a5a", 2.6)
    # the neck opening (round, bound in red)
    p.path(smooth([(CX - 16, 46), (CX - 14, 66), (CX, 74), (CX + 14, 66), (CX + 16, 46)], t=.8), "#cfc6ae", line="#9a2a3a", width=2.4)
    # embroidered bands: shoulders/sleeve edges, the side seams and the hem
    for s in (-1, 1):
        p.rect(CX + s * 92 - (6 if s > 0 else 0), 52, 6, 66, "#d23c4e", width=1.6)
        p.stroke(dots_d([(CX + s * 92 - 3 * s + (0 if s > 0 else 0) - (3 if s > 0 else -3), y) for y in range(58, 116, 8)]), GOLD, 3)
    hb = p.rect(CX - 78, 192, 156, 14, "#2f6fb0", width=2)
    p.stroke(smooth([(CX - 74 + 8 * i, 199 + (4 if i % 2 else -4), 0) for i in range(19)], closed=False, t=0), "#f2c434", 2)
    p.path(sym_d(half, t=.2), "none", line=outline(c))


@A(CL, "sarafan", "Sarafan", "clothes/sarafan", note="Russian sarafan: a long red trapezoid pinafore on shoulder straps over a white "
   "rubakha blouse with full sleeves and embroidered shoulders, gold braid and buttons down the front, a braided hem",
   bottom=229)
def sarafan(p):
    w, c = "#f6f3ec", "#b8262e"
    g = top(p, w, neck=(16, 34, 4), shoulder=(46, 40), pit=(40, 92), hem=(42, 120), sleeve=(84, 64, 26), cuff_h=10,
            flare=1.5, bend=.06, cuff_fill="#e8e0d0")
    for s in g["sleeves"]:
        silk(p, s, [[(70, 70), (52, 130)], [(186, 70), (204, 130)]], "#d8d2c6", 5, .6)
    # shoulder embroidery on the blouse
    for s in (-1, 1):
        p.stroke(smooth([(CX + s * 30, 38), (CX + s * 52, 44), (CX + s * 62, 60)], closed=False), "#c8303a", 5)
        p.stroke(smooth([(CX + s * 30, 38), (CX + s * 52, 44), (CX + s * 62, 60)], closed=False), GOLD, 1.6)
    neckline(p, CX, 16, 34, 10, 4, "#d8d0c0", band="#c8303a", bw=4)
    # the sarafan: straps, then the long flaring body from under the arms to the floor
    for s in (-1, 1):
        p.path(ribbon_d([(CX + s * 30, 40), (CX + s * 33, 78)], 11), c)
    half = [(0, 74), (34, 72, 0), (40, 92), (60, 160), (80, 224, 0), (40, 228), (0, 229, 0)]
    body = p.path(sym_d(half, t=.6), c)
    creases(p, [[(100, 130), (86, 220)], [(156, 130), (170, 220)], [(118, 150), (112, 222)], [(138, 150), (144, 222)]], dk(c, -.18))
    # gold braid down the front and at the top and hem, with round buttons
    with p.clip(body):
        p.rect(CX - 7, 60, 14, 180, GOLD, width=1.6)
        p.stroke(seg(CX, 64, CX, 232), "#c8303a", 2, .8)
        p.rect(CX - 70, 74, 140, 8, GOLD, width=1.6)
        p.rect(CX - 90, 206, 180, 12, GOLD, width=1.6)
        p.stroke(smooth([(CX - 84 + 7 * i, 212 + (3 if i % 2 else -3), 0) for i in range(25)], closed=False, t=0), "#c8303a", 1.6)
    buttons(p, [(CX, 96 + 18 * i) for i in range(6)], 3.4, GOLD, holes=False)
    p.path(body, "none")


@A(CL, "kirtle", "Kirtle", "clothes/kirtle", note="medieval kirtle: a fitted wool gown laced up the front over a linen shift, "
   "long close sleeves, a round neck and a full skirt to the floor", bottom=231)
def kirtle(p):
    c = "#4f7a3c"
    g = top(p, c, neck=(18, 36, 4), shoulder=(44, 44), pit=(38, 92), hem=(36, 120), waist=(32, 110),
            sleeve=(112, 74, 18), cuff_h=0, t=.6)
    half = [(0, 112), (32, 110, 0), (48, 150), (78, 226, 0), (40, 230), (0, 231, 0)]
    sk = p.path(sym_d(half, t=.6), c)
    creases(p, [[(104, 140), (90, 224)], [(152, 140), (166, 224)], [(120, 150), (116, 226)], [(138, 150), (142, 226)]], dk(c, -.2))
    # the bodice over the skirt, with its front opening showing the shift and spiral lacing
    bod = p.path(sym_d([(0, 36), (18, 36, 0), (44, 44, 0), (38, 92, 0), (32, 116, 0), (0, 124, 0)], t=.5), c)
    p.path(poly([(CX - 6, 46), (CX + 6, 46), (CX + 4, 120), (CX - 4, 120)]), "#efe6d2", width=2)
    lace = "".join("M%s,%s L%s,%s" % (f(CX - 7), f(y), f(CX + 7), f(y + 9)) for y in range(52, 114, 9))
    p.stroke(lace, "#5a3a1e", 3.4); p.stroke(lace, "#c9a46a", 1.6)
    p.stroke(dots_d([(CX + s * 8, y) for s in (-1, 1) for y in range(52, 122, 9)]), "#3a2a14", 2.6)
    neckline(p, CX, 18, 36, 12, 4, "#efe6d2", band="#efe6d2", bw=4)
    # a cord belt with a hanging end
    p.stroke(smooth([(CX - 33, 118), (CX, 124), (CX + 33, 118)], closed=False), "#7a4a24", 4)
    p.tube(smooth([(CX + 12, 122), (CX + 14, 150), (CX + 10, 176)], closed=False), "#a8743c", 3.4)
    p.stroke(dots_d([(CX + 10, 178)]), "#7a4a24", 7)


@A(CL, "hood", "Hood", "clothes/hood", "hood", note="medieval chaperon hood with a shoulder cape: red wool, a long liripipe tail "
   "from the point, the face opening, a dagged hem round the cape", bottom=210)
def hood(p):
    c = "#a8352e"
    # the liripipe: a long tail from the hood's point, hanging down behind on the right
    p.path(smooth([(CX + 22, 30), (CX + 52, 24), (CX + 74, 46), (CX + 82, 100), (CX + 82, 140), (CX + 74, 142, 0), (CX + 72, 104),
                   (CX + 62, 56), (CX + 40, 44)], t=.8), dk(c, -.1))
    # the shoulder cape with a dagged (leaf-cut) hem
    hem = []
    for i in range(8):
        x = CX - 92 + 23 * i
        hem += [(x, 194 + 4 * math.sin(i * .9), 0), (x + 11.5, 210)]
    hem.append((CX + 92, 194, 0))
    cape = p.path(smooth([(CX - 30, 86), (CX - 70, 110), (CX - 92, 150, 0)] + hem +
                         [(CX + 70, 110), (CX + 30, 86)], t=.8), c)
    creases(p, [[(80, 140), (72, 190)], [(176, 140), (184, 190)], [(112, 150), (110, 196)], [(146, 150), (148, 196)]], dk(c, -.25))
    stitch(p, smooth([(CX - 86, 182), (CX, 194), (CX + 86, 182)], closed=False), dk(c, -.3))
    # the hood over the head
    hd = p.path(smooth([(CX - 44, 112), (CX - 52, 64), (CX - 30, 28), (CX + 8, 20), (CX + 32, 28, 0), (CX + 50, 62), (CX + 44, 112),
                        (CX, 124)], t=.85), c)
    # the face opening, lined in linen
    p.path(smooth([(CX - 30, 98), (CX - 32, 64), (CX, 42), (CX + 32, 64), (CX + 30, 98), (CX, 110)], t=.9), "#e8dcc0", width=2.6)
    p.path(smooth([(CX - 24, 96), (CX - 25, 66), (CX, 49), (CX + 25, 66), (CX + 24, 96), (CX, 104)], t=.9), "#5a2a24", line=False)
    p.stroke(smooth([(CX - 44, 30 + 70), (CX - 48, 70)], closed=False), dk(c, -.25), 1.6, .7)


@A(CL, "zip", "Zip", word="zip", note="a metal zip half open: two fabric tapes, the teeth meshed below the slider and parted above it, "
   "the slider with its pull tab", bottom=229)
def zip_(p):
    tape, teeth = "#3c6fa8", "#c9ced4"
    # the two tapes: joined straight below, parting into a V above
    for s in (-1, 1):
        pts = [(CX + s * 8, 228), (CX + s * 8, 132), (CX + s * 22, 80), (CX + s * 54, 20)]
        p.path(ribbon_d(pts, 30), shade(tape, -.06 if s < 0 else 0))
        stitch(p, smooth([(x + s * 11, y) for x, y in pts[:2]] + [(pts[2][0] + s * 12, pts[2][1]), (pts[3][0] + s * 12, pts[3][1] + 4)],
                         closed=False), dk(tape, -.3))
    # the meshed teeth below the slider
    tt = ""
    for i, y in enumerate(range(140, 226, 7)):
        tt += rect_d(CX - 7 if i % 2 else CX - 1, y, 8, 5.5, 1.2)
    p.path(tt, teeth, width=1.4)
    # parted teeth along each tape above
    for s in (-1, 1):
        for i in range(10):
            t = i / 10
            x = CX + s * (10 + 34 * t ** 1.3) ; y = 120 - 94 * t
            ang = math.degrees(math.atan2(-94, s * 34)) + 90
            p.raw('<path d="%s" transform="translate(%s %s) rotate(%s)" fill="%s" stroke="%s" stroke-width="1.4" stroke-linejoin="round"/>' % (
                rect_d(-4, -2.8, 8, 5.6, 1.2), f(x), f(y), f(ang if s > 0 else ang + 180), teeth, outline(teeth)))
    # the slider: a body over the meeting point, then the pull tab hanging from it
    p.path(smooth([(CX - 15, 112, 0), (CX + 15, 112, 0), (CX + 11, 146), (CX, 152), (CX - 11, 146)], t=.6), "#aeb5bd", width=2.4)
    p.sheen(smooth([(CX - 15, 112, 0), (CX + 15, 112, 0), (CX + 11, 146), (CX, 152), (CX - 11, 146)], t=.6), CX - 10, CX - 4, opacity=.6)
    p.rect(CX - 5, 120, 10, 10, "#8e959d", r=2, width=1.8)
    tab = p.path(smooth([(CX - 7, 128, 0), (CX + 7, 128, 0), (CX + 11, 176), (CX, 186), (CX - 11, 176)], t=.7), "#c2c8cf", width=2.4)
    p.path(rect_d(CX - 4, 150, 8, 22, 4), "#6b727a", width=1.6)
    p.sheen(tab, CX - 9, CX - 5, opacity=.6)


# ==== footwear (side view, toe to the right) ===============================================================================
def _derby(p, k, c="#7a4426", sole="#3a2618"):
    """a leather derby shoe, heel at x 0, toe at x 168, the sole on y 0 (local coordinates)"""
    c, sole = shade(c, k), shade(sole, k)
    p.path(rect_d(4, -16, 38, 16, (2, 2, 1, 4)), sole)
    p.path(smooth([(40, -9, 0), (150, -9), (172, -11), (176, -6), (168, -1), (150, 0), (40, 0, 0)], t=.6), sole)
    up = p.path(smooth([(4, -16, 0), (0, -52), (6, -62, 0), (34, -58), (62, -56), (80, -64, 0), (110, -50), (146, -34), (172, -22),
                        (176, -11, 0), (150, -9), (40, -9), (6, -14, 0)], t=.8), c)
    # tongue and laces
    p.path(smooth([(76, -62, 0), (84, -76), (96, -72), (104, -56, 0)], t=.8), shade(c, -.1), width=2.4)
    p.path(smooth([(70, -62, 0), (84, -66), (114, -50, 0), (118, -40), (100, -42), (78, -50)], t=.6), shade(c, .06), width=2.4)
    lace_side(p, [(84, -58), (94, -54), (104, -50)], "#c8a874", 2.4)
    # toe cap and heel counter seams, sheen, welt stitch
    p.stroke(smooth([(138, -10), (140, -28), (150, -34)], closed=False), outline(c), 2)
    p.stroke(smooth([(40, -10), (44, -36), (30, -56)], closed=False), outline(c), 1.8)
    with p.clip(up):
        p.stroke(smooth([(120, -40), (150, -28), (168, -18)], closed=False), shade(c, .4), 4, .5)
    welt(p, 44, 170, -12, shade(sole, .45))


@A(FH, "shoes", "Shoes", "clothes/shoes", "shoe", note="a pair of brown leather derby shoes: laced over a tongue, toe caps, a stitched welt and stacked heels",
   bottom=212)
def shoes(p):
    with p.group(T(36, 212)):
        pair(p, _derby, back=(-14, -18))


def _trainer(p, k):
    c, acc, mid = shade("#f2f4f6", k), shade("#2f8f9d", k), shade("#e86a3a", k)
    sole = shade("#3b4048", k)
    p.path(smooth([(2, -8, 0), (100, -6), (168, -8), (180, -12), (178, -2, 0), (160, 0), (6, 0, 0)], t=.6), sole)
    ms = p.path(smooth([(0, -24, 0), (40, -20), (100, -16), (150, -14), (176, -18), (180, -10, 0), (150, -6), (40, -6), (2, -8, 0)], t=.7), mid)
    with p.clip(ms):
        p.stroke(smooth([(10, -14), (60, -11), (120, -10), (176, -13)], closed=False), shade(mid, .35), 2, .8)
    up = p.path(smooth([(2, -24, 0), (-2, -62), (8, -78, 0), (40, -70), (66, -72, 0), (110, -56), (150, -40), (176, -28), (178, -18, 0),
                        (120, -16), (40, -20)], t=.8), c)
    with p.clip(up):
        # a padded heel counter, an eyestay panel, a mesh toe -- colour blocks only, no maker's mark
        p.path(smooth([(-10, -90), (30, -84), (40, -40), (30, -14), (-10, -14)], t=.7), acc, width=2)
        p.path(smooth([(60, -80), (120, -60), (100, -40), (64, -44)], t=.7), acc, width=2)
    # collar padding, tongue and laces
    p.path(smooth([(6, -76, 0), (28, -72), (44, -70), (40, -64), (14, -66)], t=.7), shade(acc, -.2), width=2)
    p.path(smooth([(62, -72, 0), (68, -82), (82, -82), (88, -70, 0)], t=.7), c, width=2.4)
    lace_side(p, [(72, -69), (82, -65), (92, -61), (102, -57), (112, -53)], "#ffffff", 2.4)
    p.path(up, "none")


@A(FH, "trainers", "Trainers", "clothes/sneakers", "trainer", note="a pair of running shoes: a cushioned two-tone sole, a mesh toe, "
   "padded collar and heel, laces -- plain colour blocks, no maker's marks", bottom=214)
def trainers(p):
    with p.group(T(36, 214)):
        pair(p, _trainer, back=(-14, -20))


@A(FH, "boots", "Boots", "clothes/boots", "boot", note="a pair of brown leather lace-up work boots over the ankle: hooks, a padded "
   "collar, a pull loop, a stitched welt, a chunky lugged sole and heel", bottom=216)
def boots(p):
    def b(p, k):
        c, sole = shade("#8a5228", k), shade("#30241b", k)
        p.path(smooth([(2, -14, 0), (60, -10), (150, -10), (168, -14), (172, -6), (164, 0, 0), (6, 0, 0)], t=.6), sole)
        p.stroke("".join("M%s,-1v-5" % f(x) for x in range(14, 160, 13)), shade(sole, .25), 3)
        up = p.path(smooth([(4, -14, 0), (2, -70), (8, -124, 0), (62, -124, 0), (68, -80), (100, -56), (148, -42), (170, -28), (170, -14, 0),
                            (150, -12), (40, -12)], t=.75), c)
        p.path(smooth([(2, -128, 0), (16, -132), (34, -128), (52, -128), (66, -132, 0), (66, -116), (36, -114), (4, -116)], t=.8), shade(c, -.18), width=2.4)
        p.path(smooth([(8, -130, 0), (8, -144), (16, -146), (18, -130, 0)], t=.6), shade(c, -.25), width=2)   # pull tab
        with p.clip(up):
            p.path(smooth([(120, -50), (150, -42), (180, -26), (180, 0), (124, 0), (116, -24)], t=.7), shade(c, -.1), width=2)
            p.stroke(smooth([(140, -30), (166, -22)], closed=False), shade(c, .4), 4, .5)
        stitch(p, smooth([(118, -48), (114, -26), (124, -12)], closed=False), shade(c, .35))
        p.stroke(seg(56, -112, 66, -78) + seg(20, -112, 22, -30), outline(c), 1.6, .8)
        lace_side(p, [(60, -106), (61, -96), (63, -86), (70, -76), (82, -68), (94, -61)], "#d6c39a", 2.6)
        p.stroke(dots_d([(56, -106), (57, -96)]), "#c9ced4", 4)
        welt(p, 8, 166, -12, "#c8a36a")
    with p.group(T(38, 216)):
        pair(p, b, back=(-16, -14))


@A(FH, "wellington-boots", "Wellington boots", word="boot", note="a pair of green rubber wellington boots: tall glossy shafts, a top "
   "notch at the back, a thick cleated sole and heel", bottom=216)
def wellies(p):
    def b(p, k):
        c, sole = shade("#2f7a3e", k), shade("#24302a", k)
        p.path(smooth([(0, -14, 0), (150, -12), (164, -16), (168, -6), (160, 0, 0), (4, 0, 0)], t=.6), sole)
        p.stroke("".join("M%s,-1v-6" % f(x) for x in range(10, 158, 11)), shade(sole, .25), 3.4)
        up = p.path(smooth([(2, -14, 0), (-2, -90), (2, -176, 0), (30, -176), (40, -170, 0), (62, -178, 0), (66, -120), (72, -70), (120, -52),
                            (160, -38), (166, -16, 0), (40, -14)], t=.75), c)
        p.path(smooth([(2, -176, 0), (30, -176), (40, -170, 0), (62, -178, 0), (62, -168, 0), (40, -160), (30, -166), (2, -166, 0)], t=.4),
               shade(c, -.15), width=2.4)
        p.sheen(up, 14, 22, opacity=.55, slant=6)
        with p.clip(up):
            p.stroke(smooth([(110, -48), (150, -36), (164, -26)], closed=False), shade(c, .5), 4, .6)
            p.rect(-10, -26, 190, 12, shade(c, -.12), width=2)
    with p.group(T(42, 216)):
        pair(p, b, back=(-18, -10))


@A(FH, "high-heels", "High heels", word="court shoes", note="a pair of red patent stiletto court shoes: a pointed toe, a low cut vamp, "
   "a slim stiletto heel", bottom=215)
def high_heels(p):
    def b(p, k):
        c, sole = shade("#c8243a", k), shade("#2a1a1c", k)
        # the stiletto, then the arched sole down to the pointed toe
        p.path(poly([(6, -70), (22, -66), (16, -2), (11, -2)]), c)
        p.rect(9, -4, 9, 4, sole, r=1, width=2)
        p.path(smooth([(4, -76, 0), (40, -62), (80, -26), (120, -6), (176, -2, 0), (176, 1, 0), (118, -1), (78, -20), (40, -56), (6, -70, 0)], t=.7), sole, width=2.4)
        up = p.path(smooth([(4, -76, 0), (0, -100), (8, -112, 0), (40, -94), (70, -60), (96, -34, 0), (130, -22), (176, -4, 0),
                            (118, -6), (80, -26), (40, -62)], t=.75), c)
        p.path(smooth([(8, -112, 0), (40, -94), (70, -60), (96, -34, 0), (90, -32), (66, -56), (36, -88), (14, -100)], t=.7), shade(c, -.35), width=2)
        with p.clip(up):
            p.stroke(smooth([(104, -28), (140, -16), (170, -6)], closed=False), "#ffffff", 3.4, .6)
            p.stroke(smooth([(6, -100), (8, -80)], closed=False), "#ffffff", 3, .5)
    with p.group(T(40, 214)):
        pair(p, b, back=(-16, -16))


@A(FH, "sandals", "Sandals", "clothes/sandals", "sandal", note="a pair of brown leather sandals: a contoured footbed, two crossing "
   "straps over the toes, an ankle strap with a buckle and a heel strap", bottom=210)
def sandals(p):
    def b(p, k):
        c, sole, bed = shade("#8a5530", k), shade("#3a2c20", k), shade("#d8b07a", k)
        p.path(smooth([(2, -12, 0), (160, -8), (176, -8), (178, -2), (166, 0, 0), (6, 0, 0)], t=.6), sole)
        p.path(smooth([(2, -18, 0), (60, -16), (120, -12), (176, -10), (176, -7, 0), (2, -10, 0)], t=.6), bed, width=2)
        # straps: toe straps, an instep strap, the ankle strap with a buckle, the heel strap down to the sole
        for pts in ([(112, -12), (128, -34), (150, -12)], [(84, -14), (100, -48), (126, -14)]):
            p.tube(smooth(pts, closed=False), c, 9)
        p.tube(smooth([(14, -14), (12, -40), (20, -64)], closed=False), c, 9)
        p.tube(smooth([(54, -16), (52, -46), (34, -66), (12, -66)], closed=False), c, 8)
        p.tube(smooth([(14, -66), (44, -70), (64, -60)], closed=False), c, 8)
        p.rect(36, -76, 12, 14, "none", r=2, line="#d4a845", width=2.6)
        p.stroke(seg(42, -74, 42, -64), "#d4a845", 2)
        welt(p, 10, 170, -5, shade(bed, .5))
    with p.group(T(40, 210)):
        pair(p, b, back=(-16, -16))


@A(FH, "roman-sandals", "Roman sandals", word="sandal", note="a Roman caliga (soldier's sandal-boot), side view: a heavy hobnailed "
   "sole and an open-work upper of broad leather straps with rows of large openings, laced up the front to the ankle", bottom=216)
def roman_sandals(p):
    c, sole = "#9a6234", "#4a3424"
    with p.group(T(34, 216)):
        p.path(smooth([(0, -18, 0), (160, -16), (184, -16), (188, -7), (178, 0, 0), (4, 0, 0)], t=.6), sole)
        p.stroke(dots_d([(x, -1) for x in range(10, 180, 10)]), "#9aa0a6", 4.4)
        up = smooth([(4, -18, 0), (0, -70), (8, -110, 0), (62, -110, 0), (68, -80), (104, -54), (158, -36), (184, -18, 0)], t=.75)
        holes = ""
        for y, xs, hw, hh in ((-34, range(22, 170, 30), 11, 7), (-60, range(18, 120, 28), 10, 8), (-88, range(16, 60, 26), 8, 8)):
            for x in xs:
                holes += smooth([(x - hw, y + 1), (x - hw * .3, y - hh), (x + hw * .6, y - hh * .8), (x + hw, y + 1), (x + hw * .2, y + hh),
                                 (x - hw * .6, y + hh * .8)], t=.9) + " "
        with p.clip(up):
            eo(p, "M-20,-130 H220 V0 H-20 Z " + holes, c)
        p.path(up, "none", line=outline(c))
        stitch(p, smooth([(6, -22), (90, -20), (180, -20)], closed=False), shade(c, .35))
        lace = "".join(seg(58 + i * 8, -104 + i * 9, 70 + i * 8, -96 + i * 9) for i in range(6))
        p.stroke(lace, "#3a2614", 4); p.stroke(lace, "#c9955a", 2)
        p.tube(smooth([(60, -106), (68, -114), (74, -108), (60, -106)], closed=False), "#c9955a", 2.4)
        p.tube(smooth([(60, -106), (54, -96), (50, -86)], closed=False), "#c9955a", 2.4)


@A(FH, "flip-flops", "Flip-flops", word="flip-flops", note="a pair of rubber thong sandals seen from above: flat foam soles shaped to "
   "the foot, a Y strap from the post between the first two toes (the side view hides it, so they are shown from above)", bottom=225)
def flip_flops(p):
    sole = [(0, 86), (20, 80), (27, 46), (28, 6), (34, -36), (34, -64), (22, -84), (2, -90), (-18, -84), (-30, -62), (-30, -22), (-24, 18),
            (-24, 56), (-18, 78)]
    for cx_, s, rot, c, strap in ((CX - 46, -1, -6, "#2f9fd0", "#f2c434"), (CX + 46, 1, 6, "#2f9fd0", "#f2c434")):
        P = [(cx_ + s * x, 132 + y) for x, y in sole]
        with p.group("rotate(%s %s 132)" % (f(rot), f(cx_))):
            p.path(smooth([(x, y + 7) for x, y in P], t=.9), shade(c, -.25))
            top = p.path(smooth(P, t=.9), c)
            with p.clip(top):
                p.path(smooth([(cx_ + s * x * .8, 132 + y * .88) for x, y in sole], t=.9), shade(c, .25), line=False)
                p.stroke(dots_d([(cx_ + s * (8 * (i % 3) - 8), 150 + 12 * (i // 3)) for i in range(12)]), shade(c, -.1), 3)
            post = (cx_ - s * 8, 132 - 62)
            for anchor in ((cx_ + s * 27, 132 + 10), (cx_ - s * 25, 132 + 14)):
                p.tube(smooth([post, ((post[0] + anchor[0]) / 2, (post[1] + anchor[1]) / 2 - 4), anchor], closed=False), strap, 9)
            p.circle(*post, 6, shade(strap, -.1), width=2)


@A(FH, "slippers", "Slippers", word="slipper", note="a pair of grey felt house slippers: a rounded closed toe, a turned-down "
   "tartan cuff, a soft sole", bottom=210)
def slippers(p):
    def b(p, k):
        c, sole, cuff = shade("#8c9098", k), shade("#5a4a3c", k), shade("#a82e36", k)
        p.path(smooth([(4, -10, 0), (150, -8), (172, -10), (176, -4), (166, 0, 0), (6, 0, 0)], t=.6), sole)
        up = p.path(smooth([(4, -10, 0), (2, -40), (12, -56, 0), (70, -56), (96, -54), (136, -44), (168, -30), (178, -14), (170, -8, 0),
                            (100, -8)], t=.8), c)
        fur_tufts(p, up, None, shade(c, -.25), n=30, L=6)
        cu = p.path(smooth([(8, -48, 0), (12, -64, 0), (96, -62, 0), (102, -50, 0), (60, -48)], t=.5), cuff)
        checks(p, cu, None, 4, "#1f2f4a", .4)
        p.stroke(seg(10, -55, 100, -55), GOLD, 1.4, .8)
        p.path(cu, "none")
        stitch(p, smooth([(8, -14), (100, -12), (170, -14)], closed=False), shade(c, .35))
    with p.group(T(40, 210)):
        pair(p, b, back=(-16, -16))


@A(FH, "clogs", "Clogs", word="clog", note="a pair of Dutch klompen: whole carved willow-wood clogs painted yellow with a red tulip, "
   "a high rounded body, a raised pointed toe and a flat heel", bottom=214)
def clogs(p):
    def b(p, k):
        c = shade("#e6b93a", k)
        d = p.path(smooth([(10, 0, 0), (2, -22), (0, -48), (8, -70, 0), (50, -68), (100, -64, 0), (132, -56), (162, -48), (184, -46),
                           (194, -42), (192, -30), (178, -16), (150, -4), (114, 0, 0), (98, -6), (66, -6), (52, 0, 0)], t=.8), c)
        # the foot opening (dark inside) and the hollow under the arch
        p.path(smooth([(12, -68, 0), (50, -66), (100, -63, 0), (74, -56), (34, -58)], t=.7), shade(c, -.6), width=2)
        with p.clip(d):
            p.stroke(smooth([(110, -56), (150, -46), (184, -42)], closed=False), shade(c, .45), 5, .6)
            p.stroke(smooth([(8, -40), (10, -12)], closed=False), shade(c, .35), 4, .5)
            p.path(smooth([(50, 2), (60, -8), (104, -8), (116, 2)], t=.6), shade(c, -.3), line=False)
        p.path(d, "none")
        # a painted tulip on the side
        p.tube(smooth([(130, -12), (128, -24), (126, -34)], closed=False), "#3e8a4a", 2.4)
        p.leaf((130, -12), (144, -26), 7, "#3e8a4a", width=1.4)
        p.leaf((129, -14), (116, -26), 6, "#3e8a4a", width=1.4)
        p.path(smooth([(118, -42), (120, -32), (126, -30), (133, -33), (134, -43), (130, -38), (126, -46), (122, -38)], t=.6), "#c8303a", width=1.6)
    with p.group(T(30, 214)):
        pair(p, b, back=(-12, -20))


@A(FH, "geta", "Geta", word="-", note="a pair of Japanese geta in 3/4 view from the front: flat unpainted wooden boards on two "
   "teeth, red hanao thongs in a V from the hole between the toes to two side holes a third of the way back", bottom=222)
def geta(p):
    w, strap = "#ddb880", "#c23040"
    for cx_ in (CX - 46, CX + 46):
        x0, x1 = cx_ - 34, cx_ + 34
        p.rect(x0 + 4, 196, 60, 26, shade(w, -.22), r=2)                       # the front tooth
        p.path(poly([(x0, 186), (x1, 186), (x1, 198), (x0, 198)]), shade(w, -.12))   # the board's front edge
        top = p.path(rect_d(x0, 56, 68, 134, 12), w)
        with p.clip(top):
            p.stroke("".join(smooth([(x, 52), (x + 3, 120), (x - 2, 196)], closed=False) for x in (x0 + 14, cx_ + 4, x1 - 14)),
                     shade(w, -.2), 1.3, .7)
        p.stroke(dots_d([(cx_ - 30, 112), (cx_ + 30, 112)]), "#3a2a1a", 5)
        post = (cx_ - 4, 168)
        for side in (-1, 1):
            q = (cx_ + side * 30, 112)
            p.tube(smooth([post, (cx_ + side * 22, 146), q], closed=False), strap, 9)
        p.circle(*post, 6, shade(strap, -.15), width=2)


@A(FH, "moccasins", "Moccasins", word="-", note="a pair of soft smoke-tanned moccasins: one-piece sole and sides gathered round a "
   "beaded U-shaped vamp (geometric beadwork), a turned-down ankle cuff with a short fringe", bottom=212)
def moccasins(p):
    def b(p, k):
        c = shade("#c8a072", k)
        up = p.path(smooth([(6, -2), (0, -30), (10, -52, 0), (64, -50), (104, -46), (148, -36), (172, -24), (176, -10), (164, -2),
                            (100, 0), (30, 0)], t=.8), c)
        # the puckered seam round the vamp
        vamp = smooth([(80, -46), (110, -48), (148, -40), (168, -24), (150, -18), (110, -26), (84, -34)], t=.8)
        p.path(vamp, shade(c, .08), width=2.4)
        pk = "".join(seg(x, y, x + 4, y + 5) for x, y in [(86, -32), (96, -29), (108, -26), (120, -24), (132, -22), (144, -20), (156, -20)])
        p.stroke(pk, outline(c), 1.6)
        # beadwork on the vamp: a band of small triangles and stepped diamonds
        with p.clip(vamp):
            p.stroke(dots_d([(x, -40 + (x - 90) * .25) for x in range(92, 166, 6)]), "#2f6fb0", 4)
            p.stroke(dots_d([(x, -34 + (x - 90) * .22) for x in range(96, 160, 6)]), "#ffffff", 4)
            for cx_ in (108, 134):
                p.path(poly([(cx_, -42), (cx_ + 7, -35), (cx_, -28), (cx_ - 7, -35)]), "#c8303a", width=1.2)
        # the ankle cuff turned down with a fringe
        cu = p.path(smooth([(6, -50, 0), (66, -50, 0), (70, -32, 0), (8, -30, 0)], t=.4), shade(c, -.1))
        fringe(p, (10, -30), (68, -31), 9, 9, shade(c, -.1), w=2)
        p.stroke(dots_d([(20, -42), (34, -42), (48, -42), (60, -42)]), "#2f6fb0", 4)
        stitch(p, smooth([(6, -4), (90, -2), (166, -6)], closed=False), outline(c))
    with p.group(T(40, 212)):
        pair(p, b, back=(-16, -18))


@A(FH, "poulaines", "Poulaines", word="shoe", note="a pair of 14th-15th century poulaines (crakows): soft black leather shoes with "
   "very long pointed toes stuffed with moss, a buckled strap over the instep", bottom=212, scale=.95)
def poulaines(p):
    def b(p, k):
        c = shade("#3a2c3a", k)
        up = p.path(smooth([(4, -2), (0, -30), (8, -54, 0), (44, -48), (70, -40), (110, -24), (160, -14), (196, -12), (204, -16, 0),
                            (190, -6), (130, -2), (60, 0)], t=.8), c)
        p.path(smooth([(4, -2), (130, -2), (190, -6), (196, -6), (130, 2), (6, 2, 0)], t=.6), shade(c, -.3), width=2)
        p.tube(smooth([(56, -44), (54, -20), (60, -2)], closed=False), shade(c, .2), 6)
        p.rect(50, -30, 10, 9, "none", r=1.5, line="#d4a845", width=2.2)
        with p.clip(up):
            p.stroke(smooth([(80, -34), (130, -20), (196, -13)], closed=False), shade(c, .5), 3.4, .55)
        p.stroke(smooth([(8, -50), (30, -46), (44, -44)], closed=False), shade(c, -.4), 2)
    with p.group(T(22, 210)):
        pair(p, b, back=(-10, -22))


@A(FH, "ice-skates", "Ice skates", word="skate", note="a white leather figure skate: a laced boot with hooks and a heel, screwed to a "
   "steel blade with a toothed toe pick", bottom=214)
def ice_skates(p):
    c, steel = "#f4f2ee", "#c3cad1"
    with p.group(T(34, 196)):
        # the blade: a long steel runner curving up at the toe, the pick's teeth, on two stanchions
        bl = p.path(smooth([(0, 18, 0), (150, 18), (176, 14), (184, 4), (178, -2, 0), (170, 8), (140, 12), (10, 12, 0)], t=.6), steel)
        p.path(smooth([(178, -2, 0), (186, 0, 0), (186, 6, 0), (182, 10, 0), (182, 14, 0)], t=0, closed=False) + "", "none", line=outline(steel), width=2)
        p.poly([(12, 12), (34, 12), (30, 0), (18, 0)], steel)
        p.poly([(128, 12), (158, 10), (156, -4), (136, -4)], steel)
        p.sheen(bl, 0, 200, opacity=.0)
        p.stroke(seg(12, 15, 160, 15), "#ffffff", 1.6, .8)
        # the boot
        p.rect(4, -16, 34, 16, "#6a4a32", r=2)
        p.path(smooth([(8, -6, 0), (160, -4), (164, -10), (40, -10, 0)], t=.6), "#3a3a40")
        up = p.path(smooth([(4, -16, 0), (2, -90), (10, -150, 0), (64, -150, 0), (70, -110), (84, -60), (120, -42), (160, -30), (168, -18),
                            (164, -6, 0), (40, -10)], t=.75), c)
        p.path(smooth([(8, -152, 0), (66, -152, 0), (66, -140, 0), (8, -140, 0)], t=0), "#e2dcd2", width=2.4)
        p.path(smooth([(54, -148, 0), (64, -148), (82, -64), (120, -46), (116, -38, 0), (78, -54), (52, -100)], t=.6), "#e8e3da", width=2)
        lace_side(p, [(58, -138), (60, -126), (63, -114), (66, -102), (70, -90), (76, -78), (86, -66), (98, -58), (110, -50)], "#ffffff", 2.4)
        p.stroke(dots_d([(56, -138), (57, -126), (59, -114)]), "#c9ced4", 4)
        creases(p, [[(14, -60), (40, -56)], [(20, -100), (40, -98)]], "#cfc8bc")
        stitch(p, smooth([(8, -24), (60, -18), (160, -20)], closed=False), "#b7aea0")


@A(FH, "shoehorn", "Shoehorn", word="shoehorn", note="a long brass shoehorn: a tapered handle with a hanging hole widening into a "
   "curved trough with a rounded, lipped end", bottom=230, dx=7, shadow=80)
def shoehorn(p):
    c = "#d4a845"
    with p.group("rotate(10 128 120)"):
        out = smooth([(CX, 16), (CX + 6, 22), (CX + 6, 80), (CX + 9, 120), (CX + 16, 160), (CX + 24, 200), (CX + 26, 216), (CX + 16, 228),
                      (CX, 230), (CX - 16, 228), (CX - 26, 216), (CX - 24, 200), (CX - 16, 160), (CX - 9, 120), (CX - 6, 80), (CX - 6, 22)], t=.8)
        d = p.path(out, c)
        # the trough: its shadowed inner wall along the right, the lit rim along the left
        p.path(smooth([(CX + 2, 110), (CX + 10, 140), (CX + 19, 190), (CX + 20, 214), (CX + 8, 222), (CX + 8, 196), (CX + 4, 150)], t=.8),
               shade(c, -.25), line=False)
        p.stroke(smooth([(CX - 5, 116), (CX - 13, 160), (CX - 21, 206)], closed=False), "#fff6d6", 3, .85)
        p.stroke(smooth([(CX - 22, 220), (CX, 226), (CX + 22, 220)], closed=False), shade(c, .35), 2.4, .9)
        p.stroke(smooth([(CX, 30), (CX, 100)], closed=False), shade(c, .35), 2, .7)
        p.circle(CX, 30, 3.6, "none", line=outline(c), width=2.4)
        p.circle(CX, 30, 2.6, "#f3ebe0", line=False)


# ==== hats (3/4 view) ===================================================================================================
def crown_d(cx, by, rx, ry, top, trx, tdy=0, bulge=0, dent=0):
    """a hat crown: base ellipse (cx, by, rx, ry) up to a top ellipse at y=top of half width trx; bulge rounds the
    sides out; dent pinches the top down at the middle; returns the outline"""
    pts = arc_pts(cx, by, rx, ry, 0, 180, 8)
    pts = [(x, y) for x, y in pts]
    L = [(cx - rx - bulge, (by + top) / 2), (cx - trx, top + 4)]
    if dent:
        L += [(cx - trx * .5, top - 2), (cx, top + dent), (cx + trx * .5, top - 2)]
    else:
        L += [(cx - trx * .6, top - tdy), (cx, top - tdy * 1.2), (cx + trx * .6, top - tdy)]
    L += [(cx + trx, top + 4), (cx + rx + bulge, (by + top) / 2)]
    return smooth(pts + L, t=.8)


def hatband(p, cx, by, rx, ry, h, fill, bow=None):
    """a band round the bottom of a crown, h tall"""
    up = arc_pts(cx, by - h, rx, ry, 0, 180, 8)
    lo = arc_pts(cx, by, rx, ry, 180, 0, 8)
    d = p.path(smooth([(*up[0], 0)] + up[1:-1] + [(*up[-1], 0), (*lo[0], 0)] + lo[1:-1] + [(*lo[-1], 0)], t=.8), fill, width=2.4)
    if bow:
        x = cx - rx * .7
        p.path(smooth([(x, by - h * .6), (x - 12, by - h - 4), (x - 16, by - h * .2), (x - 12, by + 4)], t=.8), shade(fill, .1), width=2)
    return d


@A(FH, "hat", "Felt hat", "clothes/felt-hat", "hat", note="a grey felt fedora: a teardrop-pinched crown with a centre dent, a "
   "grosgrain band and bow, the brim snapped down at the front and up at the back", bottom=210)
def fedora(p):
    c = "#6e6a66"
    p.path(brim_d(CX, 168, 106, 34, up=6, front=8, back=8), c)
    p.path(brim_d(CX, 164, 102, 30, up=6, front=4, back=8), shade(c, .12), line=False)
    cr = p.path(crown_d(CX, 160, 58, 18, 66, 46, dent=16, bulge=4), c)
    with p.clip(cr):
        # the pinches each side of the front, the centre dent shadow
        p.path(smooth([(CX - 30, 74), (CX - 4, 88), (CX - 10, 120), (CX - 34, 104)], t=.8), shade(c, -.12), line=False)
        p.path(smooth([(CX + 30, 74), (CX + 4, 88), (CX + 10, 120), (CX + 34, 104)], t=.8), shade(c, -.12), line=False)
        p.stroke(smooth([(CX - 40, 72), (CX, 82), (CX + 40, 72)], closed=False), shade(c, -.3), 2)
        p.sheen(cr, CX - 46, CX - 38, opacity=.25)
    p.path(cr, "none")
    hatband(p, CX, 160, 58, 18, 16, "#2e2a28", bow=True)


@A(FH, "top-hat", "Top hat", "clothes/top-hat", "hat", note="a black silk top hat: a tall straight crown flaring slightly to a flat top, "
   "a grosgrain band, a narrow brim curled up at the sides", bottom=210)
def top_hat(p):
    c = "#2c2d33"
    p.path(brim_d(CX, 186, 88, 22, up=12, front=2), c)
    p.path(brim_d(CX, 182, 82, 18, up=12), shade(c, .15), line=False)
    cr = p.path(smooth([(CX - 52, 182, 0)] + arc_pts(CX, 180, 52, 14, 180, 0, 8)[1:-1][::-1][::-1] + [(CX + 52, 182, 0), (CX + 58, 40, 0),
                       (CX - 58, 40, 0)], t=.8), c)
    with p.clip(cr):
        p.rect(CX - 40, 30, 10, 160, "#ffffff", line=False, opacity=.22)
        p.rect(CX + 18, 30, 5, 160, "#ffffff", line=False, opacity=.12)
    p.path(cr, "none")
    p.oval(CX, 40, 58, 14, shade(c, .2))
    hatband(p, CX, 178, 52.5, 14, 22, "#1c1c20")


@A(FH, "bowler-hat", "Bowler hat", word="hat", note="a black hard felt bowler (derby): a round dome crown, a narrow band and bow, "
   "a short brim rolled up at the sides", bottom=206)
def bowler(p):
    c = "#2f2d2b"
    p.path(brim_d(CX, 178, 90, 24, up=12, front=4), c)
    p.path(brim_d(CX, 174, 84, 20, up=12), shade(c, .15), line=False)
    cr = p.path(smooth(arc_pts(CX, 170, 60, 18, 0, 180, 8) + [(CX - 64, 120), (CX - 48, 72), (CX, 56), (CX + 48, 72), (CX + 64, 120)], t=.9), c)
    with p.clip(cr):
        p.path(oval_d(CX - 26, 92, 14, 26, -20), "#ffffff", line=False, opacity=.2)
    hatband(p, CX, 168, 60, 18, 12, "#1a1918", bow=True)


@A(FH, "straw-hat", "Straw hat", "clothes/straw-hat", "hat", note="a straw boater: a flat-topped cylinder crown and a flat stiff "
   "brim of plaited straw, a striped ribbon band", bottom=200, scale=.96)
def boater(p):
    c = "#e7c97a"
    br = p.path(brim_d(CX, 170, 108, 30), c)
    with p.clip(br):
        for r in (96, 84, 72):
            p.path(oval_d(CX, 170, r, r * .28), "none", line=shade(c, -.25), width=1.3)
    p.path(br, "none")
    cr = p.path(smooth([(CX - 58, 164, 0)] + arc_pts(CX, 164, 58, 16, 180, 0, 8)[1:-1][::-1] + [(CX + 58, 164, 0), (CX + 58, 94, 0),
                       (CX - 58, 94, 0)], t=.8), c)
    with p.clip(cr):
        p.stroke("".join(seg(CX - 70, y, CX + 70, y + 4) for y in range(100, 170, 7)), shade(c, -.22), 1.2, .7)
    p.oval(CX, 94, 58, 16, shade(c, .15))
    with p.clip(oval_d(CX, 94, 58, 16)):
        for r in (44, 30, 16):
            p.path(oval_d(CX, 94, r, r * .28), "none", line=shade(c, -.2), width=1.2)
    bd = hatband(p, CX, 162, 58, 16, 20, "#2d3b5a")
    with p.clip(bd):
        p.rect(CX - 70, 147, 140, 4, "#c8413a", line=False)
        p.rect(CX - 70, 156, 140, 4, "#c8413a", line=False)
    p.path(bd, "none")


@A(FH, "cowboy-hat", "Cowboy hat", word="hat", note="a tan felt western hat: a tall cattleman crown creased down the middle and "
   "pinched at the front, a wide brim curled up at the sides, a braided leather band", bottom=190, scale=.95)
def cowboy_hat(p):
    c = "#b0875a"
    p.path(smooth([(CX - 116, 122), (CX - 90, 166), (CX - 40, 186), (CX, 190), (CX + 40, 186), (CX + 90, 166), (CX + 116, 122),
                   (CX + 92, 150), (CX + 40, 160), (CX, 162), (CX - 40, 160), (CX - 92, 150)], t=.8), c)
    p.path(smooth([(CX - 108, 128), (CX - 70, 146), (CX, 154), (CX + 70, 146), (CX + 108, 128), (CX + 70, 136), (CX, 140), (CX - 70, 136)], t=.8),
           shade(c, -.3), line=False)
    cr = p.path(smooth([(CX - 54, 158)] + [(CX - 58, 110), (CX - 44, 56), (CX - 18, 50), (CX, 60), (CX + 18, 50), (CX + 44, 56), (CX + 58, 110),
                                          (CX + 54, 158), (CX, 166)], t=.8), c)
    with p.clip(cr):
        p.path(smooth([(CX - 6, 58), (CX + 6, 58), (CX + 10, 112), (CX, 120), (CX - 10, 112)], t=.8), shade(c, -.18), line=False)
        p.path(smooth([(CX - 30, 70), (CX - 14, 76), (CX - 18, 118), (CX - 34, 110)], t=.8), shade(c, -.1), line=False)
        p.path(smooth([(CX + 30, 70), (CX + 14, 76), (CX + 18, 118), (CX + 34, 110)], t=.8), shade(c, -.1), line=False)
    p.path(cr, "none")
    bd = p.path(smooth([(CX - 55, 138, 0), (CX, 148), (CX + 55, 138, 0), (CX + 55, 154, 0), (CX, 165), (CX - 55, 154, 0)], t=.8), "#5e3820", width=2.4)
    with p.clip(bd):
        p.stroke("".join(seg(x, 136, x + 6, 168) for x in range(CX - 60, CX + 60, 6)), "#8a5530", 2, .8)


@A(FH, "sombrero", "Sombrero", word="hat", note="a Mexican charro sombrero: a very wide brim rolled up at the edge, a tall conical "
   "crown, gold embroidered bands and a cord round the crown", bottom=196, scale=.9)
def sombrero(p):
    c, emb = "#3a2c24", GOLD
    br = p.path(brim_d(CX, 156, 122, 34, up=0), c)
    p.path(brim_d(CX, 152, 110, 28), shade(c, .1), line=False)
    with p.clip(br):
        p.path(oval_d(CX, 156, 104, 27), "none", line=emb, width=3)
        p.stroke("".join(seg(CX + 104 * math.cos(a), 156 + 27 * math.sin(a), CX + 114 * math.cos(a), 156 + 31 * math.sin(a))
                         for a in [i * math.pi / 12 for i in range(24)]), emb, 2, .9)
    # the rolled rim: a thick tube round the brim's edge
    p.tube(arc_d(CX, 158, 120, 33, 0, 180), shade(c, .15), 8)
    cr = p.path(smooth(arc_pts(CX, 150, 42, 13, 0, 180, 8) + [(CX - 44, 112), (CX - 30, 50), (CX - 16, 30), (CX, 26), (CX + 16, 30),
                                                             (CX + 30, 50), (CX + 44, 112)], t=.85), c)
    with p.clip(cr):
        p.stroke(smooth([(CX - 40, 120), (CX, 128), (CX + 40, 120)], closed=False) + smooth([(CX - 30, 70), (CX, 76), (CX + 30, 70)], closed=False),
                 emb, 3)
        for x, y in ((CX, 100), (CX - 24, 98), (CX + 24, 98)):
            _flower(p, x, y, 4, emb, "#c8303a")
    p.path(cr, "none")
    p.tube(smooth([(CX - 43, 142), (CX, 154), (CX + 43, 142)], closed=False), emb, 5)


@A(FH, "tricorne", "Tricorne", word="hat", note="an 18th-century black felt tricorne: the brim cocked up on three sides into a "
   "triangle, one point to the front, gold lace along the edge and a cockade", bottom=185)
def tricorne(p):
    c = "#2b2a2e"
    # the crown inside, then the three turned-up walls of the brim
    p.path(smooth([(CX - 52, 120), (CX - 40, 78), (CX, 66), (CX + 40, 78), (CX + 52, 120)], t=.9), shade(c, .1))
    back = smooth([(CX - 104, 118, 0), (CX - 50, 82), (CX, 76), (CX + 50, 82), (CX + 104, 118, 0), (CX + 60, 128), (CX - 60, 128)], t=.8)
    p.path(back, c)
    for s in (-1, 1):
        w = smooth([(CX + s * 104, 118, 0), (CX + s * 70, 116), (CX + s * 20, 150), (CX + s * 2, 184, 0), (CX + s * 30, 170), (CX + s * 80, 140)], t=.8)
        p.path(w, shade(c, -.05 if s < 0 else .05))
    # gold lace along the top edges, a cockade at the left
    for pts in ([(CX - 102, 118), (CX - 60, 88), (CX, 80), (CX + 60, 88), (CX + 102, 118)],
                [(CX - 102, 120), (CX - 70, 118), (CX - 22, 150), (CX - 2, 182)], [(CX + 102, 120), (CX + 70, 118), (CX + 22, 150), (CX + 2, 182)]):
        p.tube(smooth(pts, closed=False), GOLD, 4)
    p.circle(CX - 58, 122, 10, "#2d3b5a", width=2)
    p.circle(CX - 58, 122, 4, GOLD, width=1.6)


@A(FH, "cap", "Flat cap", "clothes/cap", "cap", note="a tweed flat cap: a flat crown sloping forward and sewn to a short stiff peak, "
   "herringbone weave, a button on top", bottom=178)
def flat_cap(p):
    c = "#8a7a5e"
    pk = p.path(smooth([(CX - 60, 150), (CX - 20, 176), (CX + 40, 176), (CX + 86, 158), (CX + 50, 150), (CX, 152)], t=.8), shade(c, -.1))
    cr = p.path(smooth([(CX - 92, 140), (CX - 96, 112), (CX - 70, 86), (CX - 10, 78), (CX + 50, 88), (CX + 96, 118), (CX + 92, 146),
                        (CX + 40, 160), (CX - 30, 158)], t=.85), c)
    for d in (cr, pk):
        with p.clip(d):
            p.stroke("".join("M%d,60" % x + "l" + " ".join(["%d,6 %d,6" % ((5, -5) if i % 2 else (-5, 5))] * 11) for i, x in enumerate(range(20, 240, 10))),
                     shade(c, -.28), 1.3, .55)
        p.path(d, "none")
    p.stroke(smooth([(CX - 86, 142), (CX - 30, 154), (CX + 40, 156), (CX + 90, 142)], closed=False), outline(c), 2)
    stitch(p, smooth([(CX - 40, 168), (CX + 20, 170), (CX + 72, 158)], closed=False), shade(c, .35))
    p.circle(CX + 6, 86, 6, c, width=2)


@A(FH, "baseball-cap", "Baseball cap", "clothes/baseball-cap", "cap", note="a plain six-panel baseball cap: a round crown with seams "
   "meeting at a button, air holes, a long curved peak with stitching -- no logo", bottom=182)
def baseball_cap(p):
    c = "#2f5f9f"
    pk = p.path(smooth([(CX - 20, 150), (CX + 30, 152), (CX + 92, 160), (CX + 116, 174), (CX + 90, 182), (CX + 30, 176), (CX - 20, 168)], t=.8),
                shade(c, -.12))
    stitch(p, smooth([(CX + 10, 166), (CX + 60, 168), (CX + 104, 174)], closed=False), shade(c, .35))
    cr = p.path(smooth([(CX - 84, 158), (CX - 88, 110), (CX - 50, 64), (CX + 4, 52), (CX + 54, 66), (CX + 84, 110), (CX + 80, 160),
                        (CX, 168)], t=.85), c)
    with p.clip(cr):
        for pts in ([(CX + 4, 52), (CX - 30, 100), (CX - 40, 168)], [(CX + 4, 52), (CX + 14, 110), (CX + 20, 168)],
                    [(CX + 4, 52), (CX + 50, 100), (CX + 74, 160)], [(CX + 4, 52), (CX - 60, 90), (CX - 80, 150)]):
            p.stroke(smooth(pts, closed=False), outline(c), 2)
            stitch(p, smooth([(x + 4, y) for x, y in pts], closed=False), shade(c, .3))
        p.path(oval_d(CX - 40, 86, 12, 22, 30), "#ffffff", line=False, opacity=.18)
    p.path(cr, "none")
    p.stroke(dots_d([(CX - 12, 78), (CX + 30, 80)]), outline(c), 4)
    p.oval(CX + 4, 52, 8, 4, c, width=2)


@A(FH, "beanie", "Beanie", "clothes/beanie", note="a knitted wool beanie: a turned-up ribbed cuff, stockinette crown and a fluffy "
   "pom-pom on top", bottom=200, scale=.94)
def beanie(p):
    c = "#d9583a"
    cr = p.path(smooth([(CX - 74, 168), (CX - 80, 116), (CX - 52, 70), (CX, 56), (CX + 52, 70), (CX + 80, 116), (CX + 74, 168)], t=.85), c)
    knit(p, cr, None, dk(c, -.3), row=9, wid=9)
    p.stroke(smooth([(CX - 40, 70), (CX - 30, 160)], closed=False) + smooth([(CX + 40, 70), (CX + 30, 160)], closed=False), dk(c, -.2), 1.4, .6)
    p.path(cr, "none")
    cu = p.path(smooth([(CX - 80, 150, 0), (CX, 160), (CX + 80, 150, 0), (CX + 78, 190, 0), (CX, 200), (CX - 78, 190, 0)], t=.8), "#f1e6cc")
    rib(p, cu, CX - 80, CX + 80, 140, 206, 6, dk("#f1e6cc", -.3))
    p.path(cu, "none")
    pom = p.path(smooth(
        [(CX + 30 * math.cos(a) + (4 if i % 2 else -2) * math.cos(a), 38 + 26 * math.sin(a) + (4 if i % 2 else -2) * math.sin(a))
         for i, a in enumerate(2 * math.pi * k / 18 for k in range(18))], t=.8), "#f1e6cc")
    fur_tufts(p, pom, None, dk("#f1e6cc", -.3), n=24, L=6)


@A(FH, "beret", "Beret", word="-", note="a navy wool beret: a soft flat round crown worn tilted, a little stalk on top, a leather-bound "
   "headband", bottom=178)
def beret(p):
    c = "#2d3b5a"
    p.path(smooth([(CX - 60, 150), (CX, 162), (CX + 60, 150), (CX + 58, 166), (CX, 178), (CX - 58, 166)], t=.8), "#3a2a20")
    cr = p.path(smooth([(CX - 108, 112), (CX - 80, 74), (CX - 10, 62), (CX + 70, 70), (CX + 112, 96), (CX + 92, 134), (CX + 40, 156),
                        (CX - 40, 158), (CX - 96, 140)], t=.9), c)
    with p.clip(cr):
        p.path(smooth([(CX - 100, 130), (CX - 20, 150), (CX + 80, 130), (CX + 110, 150), (CX, 180), (CX - 110, 160)], t=.8), shade(c, -.25), line=False)
        p.path(oval_d(CX - 30, 86, 50, 14, -6), "#ffffff", line=False, opacity=.12)
    p.path(cr, "none")
    p.path(smooth([(CX + 2, 66, 0), (CX + 4, 52), (CX + 10, 50), (CX + 10, 66, 0)], t=.8), c, width=2.4)


@A(FH, "fez", "Fez", "clothes/fez", note="a red felt fez: a short truncated cone with a flat top and a black silk tassel on a cord "
   "from its centre", bottom=200)
def fez(p):
    c = "#b8222c"
    cr = p.path(smooth([(CX - 62, 190, 0)] + arc_pts(CX, 186, 62, 14, 180, 0, 8)[1:-1][::-1] + [(CX + 62, 190, 0), (CX + 46, 62, 0),
                       (CX - 46, 62, 0)], t=.8), c)
    with p.clip(cr):
        p.path(poly([(CX - 34, 50), (CX - 18, 50), (CX - 26, 210), (CX - 46, 210)]), "#ffffff", line=False, opacity=.18)
        p.path(poly([(CX + 30, 50), (CX + 60, 50), (CX + 70, 210), (CX + 40, 210)]), "#000000", line=False, opacity=.12)
    p.path(cr, "none")
    p.oval(CX, 62, 46, 11, shade(c, .15))
    # the tassel: cord from the button, over the edge, a bunch of threads
    p.circle(CX, 62, 4, "#1d1d1f", width=1.6)
    p.stroke(smooth([(CX, 62), (CX + 30, 60), (CX + 50, 70)], closed=False), "#1d1d1f", 3)
    p.path(smooth([(CX + 46, 70, 0), (CX + 54, 70, 0), (CX + 60, 116), (CX + 54, 120), (CX + 44, 118), (CX + 40, 114)], t=.7), "#2a2a2e", width=2)
    p.stroke("".join(seg(CX + 48 + i * 2.5, 78, CX + 44 + i * 3, 116) for i in range(5)), "#55555c", 1.2, .8)


@A(FH, "turban", "Turban", "clothes/turban", note="a wrapped turban in 3/4 front view: a smooth rounded crown of navy cloth, broad "
   "bands wound up from both sides crossing in one V at the front just above the forehead", bottom=201)
def turban(p):
    c = "#2d3f73"
    out = smooth([(CX - 72, 192), (CX - 84, 150), (CX - 92, 100), (CX - 70, 60), (CX - 26, 44), (CX + 26, 44), (CX + 70, 60), (CX + 92, 100),
                  (CX + 84, 150), (CX + 72, 192), (CX + 36, 199), (CX, 201), (CX - 36, 199)], t=.85)
    d = p.path(out, c)
    apex = (CX, 160)
    with p.clip(d):
        # the top layer inside the V, a soft fold down to the apex
        p.stroke(smooth([(CX - 6, 60), (CX - 2, 110), apex], closed=False), shade(c, -.3), 1.6, .6)
        for s in (-1, 1):
            arm = (CX + s * 62, 40)
            region = poly([apex, arm, (CX + s * 160, 40), (CX + s * 160, 230), (CX, 230)])
            with p.clip(region):
                # three broad bands sweeping up from the side to the arm of the V, their edges long soft curves
                for k in (2, 1, 0):
                    y0 = 224 - k * 38
                    edge = smooth([(CX + s * 130, y0 - 40), (CX + s * 70, y0 - 58), (CX + s * 20, y0 - 88), (CX - s * 6, y0 - 104)], closed=False)
                    p.path(edge + " L%s,%s L%s,%s Z" % (f(CX - s * 6), f(260), f(CX + s * 130), f(260)), shade(c, .07 if k % 2 else 0),
                           line=outline(c), width=2)
                    p.stroke(smooth([(CX + s * 126, y0 - 24), (CX + s * 70, y0 - 40), (CX + s * 24, y0 - 70)], closed=False), shade(c, -.3), 1.4, .55)
            # the folded edge of the arm, lying over the layer inside the V
            p.stroke(seg(apex[0], apex[1], arm[0], arm[1]), outline(c), 3)
            p.stroke(seg(apex[0] + s * 3, apex[1] - 3, arm[0] + s * 3, arm[1]), shade(c, .25), 1.6, .7)
        # the lowest turn round the head, its top edge dipping to the apex
        p.path(smooth([(CX - 110, 168), (CX - 50, 166), apex + (0,), (CX + 50, 166), (CX + 110, 168)], closed=False) +
               " L%s,%s L%s,%s Z" % (f(CX + 110), f(230), f(CX - 110), f(230)), shade(c, .04), line=outline(c), width=2.2)
        p.stroke(smooth([(CX - 90, 186), (CX, 184), (CX + 90, 186)], closed=False), shade(c, -.3), 1.4, .55)
    p.path(out, "none")


@A(FH, "headscarf", "Headscarf", "clothes/headscarf", "headscarf", note="a printed cotton headscarf tied under the chin, 3/4 view: the "
   "folded front edge round the face, the knot and its two hanging ends; no face shown", bottom=228)
def headscarf(p):
    c = "#d8584a"
    sc = p.path(smooth([(CX - 30, 196), (CX - 74, 168), (CX - 86, 110), (CX - 66, 56), (CX - 10, 30), (CX + 46, 40), (CX + 80, 82), (CX + 82, 140),
                        (CX + 64, 180), (CX + 20, 198)], t=.85), c)
    dots(p, sc, None, 16, 3.4, "#f6e7c8")
    p.path(sc, "none")
    # the face opening lined by the folded front edge (inside shown dark, no face)
    p.path(smooth([(CX - 30, 176), (CX - 46, 120), (CX - 22, 70), (CX + 22, 62), (CX + 50, 96), (CX + 50, 150), (CX + 24, 180), (CX - 4, 186)], t=.85),
           "#7a2a26", width=2.6)
    p.tube(smooth([(CX - 32, 178), (CX - 46, 120), (CX - 22, 68), (CX + 22, 60), (CX + 52, 96), (CX + 52, 150), (CX + 24, 182)], closed=False), shade(c, .12), 8)
    # the knot under the chin with two ends
    p.leaf((CX - 4, 196), (CX - 34, 228), 20, shade(c, -.06), bend=.1)
    p.leaf((CX + 2, 196), (CX + 30, 226), 20, shade(c, -.1), bend=-.1)
    p.circle(CX - 2, 194, 10, c, width=2.6)


@A(FH, "bonnet", "Bonnet", "clothes/bonnet", note="a Victorian poke bonnet, 3/4 front: a deep straw brim framing the face (no face "
   "shown), a soft crown behind, a silk ribbon round it tied in a bow under the chin, silk flowers at the side", bottom=226)
def bonnet(p):
    c, rib_c = "#e9d6a4", "#7a9fc8"
    # ribbons hanging from the bow
    p.leaf((CX - 4, 190), (CX - 22, 226), 14, shade(rib_c, -.08), bend=.1)
    p.leaf((CX + 4, 190), (CX + 20, 224), 14, shade(rib_c, -.12), bend=-.1)
    p.path(smooth([(CX - 30, 120), (CX - 60, 70), (CX - 20, 40), (CX + 40, 44), (CX + 70, 80), (CX + 60, 130)], t=.85), shade(c, -.1))
    br = p.path(smooth([(CX - 88, 120), (CX - 84, 62), (CX - 40, 26), (CX + 20, 20), (CX + 76, 46), (CX + 94, 108), (CX + 76, 160), (CX + 30, 178),
                        (CX - 40, 172), (CX - 78, 152)], t=.85), c)
    with p.clip(br):
        for r in (78, 68):
            p.path(oval_d(CX + 4, 100, r, r * .92), "none", line=shade(c, -.25), width=1.3)
    p.path(br, "none")
    # the inside of the brim, lined in silk, dark at the back
    p.path(smooth([(CX - 60, 128), (CX - 58, 74), (CX - 20, 46), (CX + 30, 46), (CX + 62, 80), (CX + 64, 130), (CX + 34, 160), (CX - 30, 160)], t=.9),
           "#f4e8e8", width=2.4)
    p.path(smooth([(CX - 46, 124), (CX - 44, 80), (CX - 14, 58), (CX + 24, 58), (CX + 50, 84), (CX + 50, 128), (CX + 26, 150), (CX - 24, 150)], t=.9),
           "#6a5a5c", line=False)
    p.tube(smooth([(CX - 74, 150), (CX - 30, 172), (CX + 26, 174), (CX + 70, 152)], closed=False), rib_c, 8)
    for x, y, col in ((CX - 70, 58, "#e8708a"), (CX - 80, 82, "#f2c434"), (CX - 58, 40, "#ffffff")):
        _flower(p, x, y, 6, col, "#c8303a")
    p.leaf((CX - 82, 64), (CX - 98, 50), 10, "#5f8f4a", width=1.6)
    # the bow
    p.path(smooth([(CX, 188), (CX - 26, 174), (CX - 30, 196), (CX, 192)], t=.8), rib_c, width=2.4)
    p.path(smooth([(CX, 188), (CX + 26, 174), (CX + 30, 196), (CX, 192)], t=.8), rib_c, width=2.4)
    p.circle(CX, 190, 6, shade(rib_c, -.1), width=2)


@A(FH, "hennin", "Hennin", "clothes/hennin", note="a 15th-century Burgundian hennin, side view facing right: a tall brocade cone worn "
   "tilted back, a black velvet band and frontlet loop at the brow, a sheer veil falling from its point behind it", bottom=229, dx=16)
def hennin(p):
    c = "#b34a6a"
    ox, oy, ang = CX + 30, 190, -22
    a = math.radians(ang)
    tip = (ox + 196 * math.sin(a), oy - 196 * math.cos(a))
    # the sheer veil from the point, narrow at the top, widening as it falls behind the cone
    veil = smooth([tip, (tip[0] - 14, tip[1] + 30), (CX - 70, 110), (CX - 92, 170), (CX - 100, 222), (CX - 60, 230), (CX - 20, 224),
                   (CX - 8, 170), (tip[0] + 30, tip[1] + 70), (tip[0] + 8, tip[1] + 14)], t=.85)
    p.path(veil, "#eef3fa", line="#aab6c6", width=1.6, opacity=.38)
    p.stroke(smooth([(tip[0] - 4, tip[1] + 30), (CX - 62, 140), (CX - 74, 222)], closed=False) +
             smooth([(tip[0] + 8, tip[1] + 40), (CX - 38, 150), (CX - 40, 224)], closed=False), "#9fadbf", 1.2, .6)
    with p.group("rotate(%s %s %s)" % (f(ang), f(ox), f(oy))):
        base = arc_pts(ox, oy, 30, 9, 0, 180, 8)
        cone = p.path(smooth([(*base[0], 0)] + base[1:-1] + [(*base[-1], 0), (ox, oy - 196, 0)], t=.8), c)
        with p.clip(cone):
            p.stroke("".join(seg(ox, oy - 196, ox + 10 * i, oy + 10) for i in range(-3, 4)), shade(c, .22), 1.4, .6)
            p.stroke(dots_d([(ox - 30 + i * 10 + (j % 2) * 5, oy - 180 + j * 13) for j in range(15) for i in range(7)]), GOLD, 2.6, .9)
            p.path(poly([(ox + 8, oy - 200), (ox + 40, oy + 20), (ox + 10, oy + 20)]), "#000000", line=False, opacity=.12)
        p.path(cone, "none")
        p.path(ribbon_d(arc_pts(ox, oy - 3, 32, 10, 0, 180, 8), 13), "#1e1a22", width=2.4)
    # the black velvet frontlet loop at the forehead
    fx, fy = ox - 9 * math.sin(a), oy + 9 * math.cos(a)
    loop = smooth([(fx, fy, 0), (fx + 6, fy + 9), (fx + 5, fy + 17), (fx, fy + 20), (fx - 5, fy + 17), (fx - 6, fy + 9)], t=.9)
    p.path(loop, "none", line="#4a4450", width=6.4)
    p.path(loop, "none", line="#1e1a22", width=3.6)
    p.path(oval_d(tip[0], tip[1] + 4, 6, 5), "#eef3fa", line="#9aa8b8", width=1.6)


@A(FH, "kokoshnik", "Kokoshnik", "clothes/kokoshnik", note="a Russian kokoshnik, front view: a tall crescent (halo) of red velvet "
   "embroidered in gold thread and seed pearls, a pearl net (podzor) fringe over the brow, ribbons at the back", bottom=226)
def kokoshnik(p):
    c = "#a81e2e"
    for s in (-1, 1):
        p.leaf((CX + s * 70, 170), (CX + s * 84, 226), 12, "#c8303a", bend=s * .05)
    out = smooth([(CX - 88, 176, 0), (CX - 96, 110), (CX - 66, 50), (CX, 28), (CX + 66, 50), (CX + 96, 110), (CX + 88, 176, 0),
                  (CX + 50, 170), (CX, 168), (CX - 50, 170)], t=.85)
    d = p.path(out, c)
    with p.clip(d):
        p.path(smooth([(CX - 80, 170), (CX - 86, 112), (CX - 58, 58), (CX, 40), (CX + 58, 58), (CX + 86, 112), (CX + 80, 170)], closed=False, t=.85),
               "none", line=GOLD, width=4)
    # gold embroidery: a central medallion, scrolls, pearls along the edge
    gem(p, CX, 100, 14, 18, "#2f7a5a", setting=GOLD)
    for s in (-1, 1):
        p.stroke(smooth([(CX + s * 18, 100), (CX + s * 40, 84), (CX + s * 58, 100), (CX + s * 48, 120), (CX + s * 36, 108)], closed=False), GOLD, 3)
        p.stroke(smooth([(CX + s * 20, 128), (CX + s * 48, 144), (CX + s * 72, 132)], closed=False), GOLD, 3)
        gem(p, CX + s * 60, 76, 6, 8, "#2f5fa8", setting=GOLD)
        _flower(p, CX + s * 34, 150, 4, PEARL, GOLD)
    beads(p, arc_pts(CX, 112, 84, 72, 196, 344, 20), 3.2, PEARL, width=1.2)
    # the pearl net fringe
    band = p.rect(CX - 88, 166, 176, 12, GOLD, r=3, width=2)
    strands, bd = [], []
    for i in range(23):
        x = CX - 84 + i * 7.6
        L = 18 + 6 * math.cos((x - CX) / 90 * math.pi / 2)
        strands.append(seg(x, 178, x, 178 + L))
        bd += [(x, 182 + k * 7) for k in range(int(L / 7))] + [(x, 178 + L)]
    p.stroke(" ".join(strands), "#b9b2a6", 1.2)
    beads(p, bd, 2.4, PEARL, width=1, glint=False)


@A(FH, "fur-hat", "Fur hat (ushanka)", "clothes/fur-hat", "hat", note="a Russian ushanka, 3/4 view: a fur crown, the front flap "
   "turned up, the ear flaps down with their ties hanging", bottom=214)
def ushanka(p):
    c, fur = "#5a4636", "#8a6a4c"
    for s in (-1, 1):
        p.stroke(smooth([(CX + s * 70, 186), (CX + s * 66, 204), (CX + s * 72, 214)], closed=False), "#3a2a1e", 3)
        e = p.path(smooth([(CX + s * 84, 110), (CX + s * 92, 150), (CX + s * 82, 192), (CX + s * 64, 196), (CX + s * 58, 150)], t=.85), fur)
        fur_tufts(p, e, None, shade(fur, -.3), n=12, L=6, seed=3 + s)
        p.path(e, "none")
    cr = p.path(smooth([(CX - 84, 140), (CX - 80, 80), (CX - 40, 46), (CX + 20, 40), (CX + 70, 58), (CX + 88, 110), (CX + 84, 150), (CX, 160)], t=.85), c)
    with p.clip(cr):
        p.stroke(smooth([(CX + 2, 42), (CX - 6, 100), (CX + 2, 160)], closed=False), shade(c, -.3), 2)
        fur_tufts(p, cr, None, shade(c, -.3), n=20, L=6)
    p.path(cr, "none")
    fl = p.path(fur_d([(CX - 86, 126), (CX - 40, 110), (CX + 10, 104), (CX + 50, 108), (CX + 88, 124)], 34, 4, seed=4), fur)
    fur_tufts(p, fl, None, shade(fur, -.3), n=20, L=6, seed=6)
    p.path(fl, "none")


@A(FH, "conical-hat", "Conical hat", "clothes/jingasa", "hat", note="an Asian conical sun hat (non la / douli): a shallow wide cone of "
   "palm leaf over bamboo rings, the ribs radiating from the point, a cloth chin strap", bottom=223, scale=.92)
def conical_hat(p):
    c = "#e2c588"
    p.tube(smooth([(CX - 50, 166), (CX - 10, 214), (CX + 30, 214), (CX + 56, 166)], closed=False), "#c8303a", 4)
    cone = p.path(smooth([(CX, 50, 0), (CX + 120, 156), (CX + 80, 176), (CX, 184), (CX - 80, 176), (CX - 120, 156)], t=.7), c)
    with p.clip(cone):
        p.path(smooth([(CX, 40), (CX + 130, 160), (CX + 60, 200), (CX + 20, 160)], t=.6), shade(c, -.12), line=False)
        for k in range(1, 6):
            t = k / 6
            p.stroke(smooth([(CX - 120 * t, 50 + 106 * t), (CX - 60 * t, 50 + 118 * t), (CX, 50 + 128 * t), (CX + 60 * t, 50 + 118 * t),
                             (CX + 120 * t, 50 + 106 * t)], closed=False), shade(c, -.3), 1.6)
        p.stroke("".join(seg(CX, 50, CX + 130 * math.cos(a), 50 + 140 * math.sin(a)) for a in [math.radians(25 + 13 * i) for i in range(11)]),
                 shade(c, -.2), 1.1, .7)
    p.path(cone, "none")


def cone_hat(p, c, tip, brim_y, brim_rx, brim_ry, base_rx, bend=0):
    """a pointed cone hat on a wide brim; tip = (x, y); bend bows the cone sideways"""
    p.path(brim_d(CX, brim_y, brim_rx, brim_ry, up=4, front=4), c)
    p.path(brim_d(CX, brim_y - 3, brim_rx - 6, brim_ry - 5, up=4), shade(c, .12), line=False)
    base = arc_pts(CX, brim_y - 4, base_rx, brim_ry * .45, 0, 180, 8)
    tx, ty = tip
    L = [(CX - base_rx, brim_y - 6), (CX - base_rx * .55 + bend * .3, (brim_y + ty) * .55), (tx - 6, ty + 10), (tx, ty, 0),
         (tx + 8, ty + 18), (CX + base_rx * .5 + bend * .5, (brim_y + ty) * .5), (CX + base_rx, brim_y - 6)]
    d = p.path(smooth(base + L, t=.8), c)
    return d


@A(FH, "pointed-hat", "Wizard's hat", "clothes/pointed-hat", "wizard", note="a wizard's hat: a tall blue cone with a soft bent tip, "
   "a wide brim, scattered gold stars and a crescent moon", bottom=216)
def wizard_hat(p):
    c = "#3d4fa8"
    d = cone_hat(p, c, (CX + 46, 20), 186, 104, 26, 50, bend=20)
    with p.clip(d):
        for x, y, r in ((CX - 20, 150, 9), (CX + 14, 120, 7), (CX - 6, 92, 8), (CX + 26, 66, 6), (CX + 30, 160, 6), (CX - 28, 118, 5)):
            p.path(star_d(x, y, r, r * .45, 5, 10), GOLD, width=1.6)
        p.path(eo_moon(CX + 6, 170, 10), "#f4e7a0", width=1.6)
    p.path(d, "none")


def eo_moon(x, y, r):
    """a crescent: a circle minus an offset circle, as one outline"""
    return "M%s,%s A%s,%s 0 1 0 %s,%s A%s,%s 0 0 1 %s,%s Z" % (f(x), f(y - r), f(r), f(r), f(x), f(y + r), f(r * 1.25), f(r * 1.25), f(x), f(y - r))


@A(FH, "witch-hat", "Witch's hat", word="witch", note="a witch's hat: a black cone crumpled and bent near the tip, a wide floppy brim, "
   "a purple band with a square silver buckle", bottom=216, scale=.96)
def witch_hat(p):
    c = "#2a2630"
    d = cone_hat(p, c, (CX - 64, 34), 186, 112, 26, 46, bend=-30)
    with p.clip(d):
        p.stroke(smooth([(CX - 40, 90), (CX - 20, 96), (CX - 4, 88)], closed=False) + smooth([(CX - 54, 56), (CX - 38, 64)], closed=False),
                 shade(c, -.5), 2)
        p.path(oval_d(CX - 14, 140, 8, 30, 10), "#ffffff", line=False, opacity=.12)
    p.path(d, "none")
    hatband(p, CX, 182, 46, 11, 16, "#6a3a8c")
    p.rect(CX - 10, 164, 20, 20, "none", r=2, line="#c9ced4", width=3.4)


@A(FH, "chef-hat", "Chef's hat", word="chef", note="a chef's toque blanche: a tall pleated white band and a puffed, mushrooming top",
   bottom=218)
def chef_hat(p):
    c = "#fbfbf9"
    bd = p.path(smooth([(CX - 56, 212, 0), (CX, 218), (CX + 56, 212, 0), (CX + 58, 110, 0), (CX - 58, 110, 0)], t=.8), c, line="#8f9aa4")
    with p.clip(bd):
        p.stroke("".join(seg(x, 100, x - (x - CX) * .05, 222) for x in range(CX - 52, CX + 56, 10)), "#d6dde3", 2.4)
    p.path(bd, "none", line="#8f9aa4")
    pf = p.path(smooth([(CX - 60, 122), (CX - 86, 100), (CX - 80, 58), (CX - 44, 38), (CX - 10, 34), (CX + 20, 30), (CX + 56, 40), (CX + 84, 66),
                        (CX + 86, 104), (CX + 60, 124), (CX, 130)], t=.9), c, line="#8f9aa4")
    p.stroke(smooth([(CX - 46, 60), (CX - 40, 90), (CX - 30, 116)], closed=False) + smooth([(CX + 6, 50), (CX + 4, 84), (CX + 8, 118)], closed=False) +
             smooth([(CX + 54, 62), (CX + 50, 90), (CX + 40, 116)], closed=False), "#d6dde3", 2.4)
    p.path(smooth([(CX - 58, 112, 0), (CX, 122), (CX + 58, 112, 0), (CX + 58, 124, 0), (CX, 134), (CX - 58, 124, 0)], t=.8), "#eef1f3", line="#8f9aa4", width=2.4)


@A(FH, "mortarboard", "Mortarboard", word="graduate", note="a graduate's mortarboard: a stiff square board on a skullcap, a button at "
   "the centre and a tassel hanging over the edge", bottom=182, scale=.92)
def mortarboard(p):
    c = "#26272d"
    p.path(smooth([(CX - 60, 104), (CX - 62, 160), (CX - 30, 180), (CX + 30, 180), (CX + 62, 160), (CX + 60, 104)], t=.8), shade(c, .08))
    p.path(poly([(CX - 118, 96), (CX - 6, 58), (CX + 120, 82), (CX + 10, 126)]), shade(c, -.2))
    top = p.path(poly([(CX - 118, 90), (CX - 6, 52), (CX + 120, 76), (CX + 10, 120)]), c)
    p.sheen(top, CX - 70, CX - 50, opacity=.12, slant=-30)
    p.oval(CX, 86, 7, 4, "#c8a43a", width=1.6)
    p.stroke(smooth([(CX, 86), (CX + 60, 82), (CX + 110, 80)], closed=False), "#c8a43a", 2.6)
    p.stroke(smooth([(CX + 112, 80), (CX + 114, 100), (CX + 112, 118)], closed=False), "#c8a43a", 2.6)
    p.path(smooth([(CX + 106, 118, 0), (CX + 118, 118, 0), (CX + 122, 166), (CX + 112, 170), (CX + 102, 166)], t=.7), "#e2bd4a", width=2)
    p.stroke("".join(seg(CX + 107 + 2.5 * i, 124, CX + 105 + 3 * i, 164) for i in range(5)), "#b8892a", 1.2)
    p.rect(CX + 104, 116, 16, 7, "#c8a43a", r=2, width=1.6)


@A(FH, "hard-hat", "Hard hat", "clothes/hard-hat", "helmet", note="a yellow construction hard hat: a domed shell with a raised centre "
   "ridge, a short peak at the front and a moulded rim", bottom=180, scale=.92, dx=-8)
def hard_hat(p):
    c = "#f2c21c"
    p.path(smooth([(CX - 100, 160), (CX - 60, 176), (CX + 40, 180), (CX + 112, 168), (CX + 118, 156), (CX + 50, 158), (CX - 40, 154)], t=.8), shade(c, -.1))
    sh = p.path(smooth([(CX - 92, 160), (CX - 90, 110), (CX - 60, 66), (CX - 4, 50), (CX + 50, 58), (CX + 84, 90), (CX + 96, 140), (CX + 110, 160),
                        (CX + 20, 168), (CX - 50, 168)], t=.85), c)
    with p.clip(sh):
        p.path(smooth([(CX - 10, 44), (CX + 10, 44), (CX + 24, 120), (CX + 30, 170), (CX + 6, 170), (CX - 4, 120)], t=.7), shade(c, .15), width=2.2)
        p.sheen(sh, CX - 64, CX - 50, opacity=.4, slant=-10)
    p.path(sh, "none")
    p.stroke(smooth([(CX - 92, 150), (CX - 20, 160), (CX + 60, 156), (CX + 108, 152)], closed=False), outline(c), 2)


@A(FH, "pith-helmet", "Pith helmet", word="helmet", note="a khaki pith sun helmet: a tall domed crown, a brim sloping down all "
   "round (longer at the back), a cloth band and a vent button on top", bottom=196)
def pith_helmet(p):
    c = "#d9c79a"
    p.path(smooth([(CX - 112, 176), (CX - 70, 150), (CX, 144), (CX + 70, 148), (CX + 106, 170), (CX + 60, 192), (CX - 20, 196), (CX - 80, 190)], t=.85), c)
    p.path(smooth([(CX - 96, 172), (CX - 30, 180), (CX + 40, 182), (CX + 94, 168), (CX + 60, 184), (CX - 20, 188), (CX - 76, 184)], t=.85), shade(c, -.2), line=False)
    cr = p.path(smooth([(CX - 74, 164), (CX - 72, 110), (CX - 46, 66), (CX, 52), (CX + 46, 64), (CX + 72, 108), (CX + 72, 162), (CX, 172)], t=.85), c)
    with p.clip(cr):
        for x in (CX - 40, CX, CX + 40):
            p.stroke(smooth([(CX, 50), (x * .6 + CX * .4, 110), (x, 170)], closed=False), shade(c, -.22), 1.6)
        p.path(oval_d(CX - 30, 96, 12, 28, 20), "#ffffff", line=False, opacity=.2)
    p.path(cr, "none")
    bd = p.path(smooth([(CX - 73, 144, 0), (CX, 154), (CX + 73, 144, 0), (CX + 72, 164, 0), (CX, 174), (CX - 73, 164, 0)], t=.8), "#b09a6a", width=2.4)
    with p.clip(bd):
        p.stroke("".join(seg(CX - 80, y, CX + 80, y + 10) for y in (140, 150, 160)), shade("#b09a6a", -.2), 1.3, .8)
    p.path(bd, "none")
    p.path(smooth([(CX - 8, 54, 0), (CX - 6, 44), (CX + 6, 44), (CX + 8, 54, 0)], t=.8), shade(c, -.1), width=2.2)


@A(FH, "mitre", "Mitre", word="bishop", note="a bishop's mitre, front view: two stiff pointed shields of white damask joined at the "
   "sides, gold orphrey bands up the middle and round the base set with stones, two lappets hanging behind", bottom=231)
def mitre(p):
    c = "#f6f3ea"
    for s in (-1, 1):
        lp = p.path(rect_d(CX + s * 28 - 10, 160, 20, 64, (0, 0, 2, 2)), c, line="#9a8a60")
        p.rect(CX + s * 28 - 10, 212, 20, 12, GOLD, width=1.6)
        fringe(p, (CX + s * 28 - 9, 224), (CX + s * 28 + 9, 224), 5, 6, GOLD, w=1.6)
    back = p.path(smooth([(CX - 58, 180, 0), (CX - 62, 90), (CX, 34, 0), (CX + 62, 90), (CX + 58, 180, 0)], t=.6), "#ece6d6", line="#9a8a60")
    front = p.path(smooth([(CX - 60, 186, 0), (CX - 64, 100), (CX - 30, 50), (CX, 22, 0), (CX + 30, 50), (CX + 64, 100), (CX + 60, 186, 0)], t=.6),
                   c, line="#9a8a60")
    with p.clip(front):
        p.rect(CX - 10, 10, 20, 180, GOLD, width=2)
        p.rect(CX - 70, 160, 140, 26, GOLD, width=2)
        stripes(p, front, (CX - 70, 30, CX + 70, 160), 1.2, 7, "#e4dcc4", 35, .8)
        p.rect(CX - 10, 10, 20, 150, GOLD, width=2)
    p.path(front, "none", line="#9a8a60")
    for x, col in ((CX - 40, "#c8303a"), (CX, "#2f6fb0"), (CX + 40, "#c8303a")):
        gem(p, x, 173, 6, 6, col, facets=False, width=1.4)
    for y, col in ((60, "#c8303a"), (96, "#2f7a5a"), (130, "#2f6fb0")):
        gem(p, CX, y, 5, 6, col, facets=False, width=1.4)
    beads(p, [(CX - 7, y) for y in range(44, 160, 12)] + [(CX + 7, y) for y in range(44, 160, 12)], 1.8, PEARL, width=1, glint=False)


@A(FH, "nemes", "Nemes headdress", "clothes/pharaoh-crown", note="the ancient Egyptian royal nemes, front view: a striped gold and "
   "lapis-blue headcloth with a gold brow band, wide side wings behind the ears, two striped lappets on the chest and the rearing "
   "uraeus cobra at the brow; no face shown", bottom=226)
def nemes(p):
    g, b = "#e2b43c", "#2f4a9a"
    # the side wings flaring out behind, then the lappets down the front
    wings = p.path(smooth([(CX - 52, 60), (CX - 70, 96), (CX - 96, 168, 0), (CX - 48, 170, 0), (CX - 44, 120), (CX + 44, 120), (CX + 48, 170, 0),
                           (CX + 96, 168, 0), (CX + 70, 96), (CX + 52, 60), (CX, 30)], t=.7), g)
    stripes(p, wings, None, 5, 6, b, 0)
    p.path(wings, "none")
    for s in (-1, 1):
        lp = p.path(smooth([(CX + s * 48, 160, 0), (CX + s * 72, 160, 0), (CX + s * 64, 226, 0), (CX + s * 46, 226, 0)], t=0), g)
        stripes(p, lp, None, 4, 5, b, 0)
        p.path(lp, "none")
        p.rect(CX + s * 56 - 10, 218, 20, 8, g, r=2, width=1.6)
    # the cloth over the head
    hd = p.path(smooth([(CX - 54, 128), (CX - 58, 70), (CX - 30, 30), (CX, 24), (CX + 30, 30), (CX + 58, 70), (CX + 54, 128), (CX + 40, 120),
                        (CX + 42, 74), (CX, 62), (CX - 42, 74), (CX - 40, 120)], t=.8), g)
    with p.clip(hd):
        for r in range(0, 70, 11):
            p.path(oval_d(CX, 110, 40 + r, 50 + r), "none", line=b, width=5)
    p.path(hd, "none")
    # the empty face: the dark hollow inside the headcloth, deepest in the shadow under the brow band
    face = smooth([(CX - 40, 120), (CX - 42, 76), (CX, 64), (CX + 42, 76), (CX + 40, 120), (CX + 26, 160), (CX, 170), (CX - 26, 160)], t=.8)
    p.path(face, "#3a2c1e", line=shade(g, -.5), width=2)
    with p.clip(face):
        p.path(smooth([(CX - 50, 70), (CX + 50, 70), (CX + 50, 100), (CX, 112), (CX - 50, 100)], t=.6), "#1c140c", line=False)
        p.path(smooth([(CX - 44, 90), (CX - 30, 120), (CX - 34, 170), (CX - 50, 170)], t=.6), "#1c140c", line=False, opacity=.6)
        p.path(smooth([(CX + 44, 90), (CX + 30, 120), (CX + 34, 170), (CX + 50, 170)], t=.6), "#1c140c", line=False, opacity=.6)
    p.path(smooth([(CX - 44, 76, 0), (CX, 62), (CX + 44, 76, 0), (CX + 44, 86, 0), (CX, 72), (CX - 44, 86, 0)], t=.7), "#f2cc5a", width=2)
    # the uraeus: a rearing cobra, its coiled body on the brow, the flared hood upright, the small head raised above it
    p.path(smooth([(CX - 8, 74), (CX - 4, 66), (CX + 6, 66), (CX + 8, 74), (CX, 78)], t=.8), GOLD, width=1.8)
    hood = smooth([(CX, 68), (CX - 11, 56), (CX - 10, 42), (CX - 4, 34), (CX + 4, 34), (CX + 10, 42), (CX + 11, 56)], t=.8)
    p.path(hood, GOLD, width=2)
    p.path(smooth([(CX, 62), (CX - 5, 52), (CX - 4, 42), (CX + 4, 42), (CX + 5, 52)], t=.8), "#2f4a9a", width=1.2)
    p.stroke(seg(CX - 3, 47, CX + 3, 47) + seg(CX - 3, 53, CX + 3, 53), "#c8412a", 1.6)
    p.path(smooth([(CX - 4, 34), (CX - 4, 26), (CX, 22), (CX + 4, 26), (CX + 4, 34)], t=.8), GOLD, width=1.8)
    p.stroke(dots_d([(CX - 1.6, 27), (CX + 1.6, 27)]), "#1c140c", 1.6)


@A(FH, "feather-headdress", "War bonnet", word="-", note="a Plains war bonnet, front view: a halo of eagle feathers (white for two "
   "thirds, dark brown-black tips) set side by side along a beaded browband, each with a red wrapping and a small fluffy plume at its "
   "base; beaded rosettes at the temples with long white ermine strips hanging from them", bottom=232, scale=.8)
def war_bonnet(p):
    n, L, w = 15, 104, 22
    yc = lambda x: 166 + 8 * (1 - ((x - CX) / 50) ** 2)
    # one feather, pointing up from its base at (0, 0), defined once and placed by rotation
    side = [(w * .18, 0), (w * .42, -L * .12), (w * .5, -L * .3), (w * .5, -L * .67), (w * .36, -L * .86)]
    out = [(round(x), round(y)) for x, y in side] + [(0, -L)] + [(-round(x), round(y)) for x, y in reversed(side)]
    tip = [(11, -70), (8, -89), (0, -L), (-8, -89), (-11, -70)]
    p.defs.append('<g id="wbf"><path d="%s" fill="#f6f2ea" stroke="#5a5048" stroke-width="2" stroke-linejoin="round"/>'
                  '<path d="%s" fill="#2a2422" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/>'
                  '<path d="M0,-10V-94" stroke="#8a8078" stroke-width="1.2"/>'
                  '<path d="M-5,0H5V-14H-5Z" fill="#c8303a" stroke="%s" stroke-width="1.6"/></g>' % (poly(out), poly(tip), outline("#2a2422"), outline("#c8303a")))
    order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    fluff = []
    for i in order:
        t = i / (n - 1)
        x = CX - 44 + 88 * t
        bx, by = x, yc(x) - 9
        a = 196 + 148 * t
        p.raw('<use href="#wbf" transform="translate(%s %s) rotate(%s)"/>' % (f(bx), f(by), f(a + 90)))
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
        fluff += [(bx + ux * 17 + s * uy * 4, by + uy * 17 - s * ux * 4) for s in (-1, 1)]
    p.stroke(dots_d([(round(x), round(y)) for x, y in fluff]), "#8a8078", 9.6); p.stroke(dots_d([(round(x), round(y)) for x, y in fluff]), "#ffffff", 7)
    # the beaded browband
    bb = p.path("M%d,157 Q%d,173 %d,157 L%d,175 Q%d,191 %d,175 Z" % (CX - 50, CX, CX + 50, CX + 50, CX, CX - 50), "#f4f1e8", width=2.2)
    with p.clip(bb):
        for k, x in enumerate(range(CX - 50, CX + 50, 10)):
            y = round(yc(x + 5))
            p.path(poly([(x, y), (x + 5, y - 7), (x + 10, y)]) + poly([(x, y), (x + 5, y + 7), (x + 10, y)]),
                   "#c8303a" if k % 2 else "#2f6fb0", line=False)
    p.path(bb, "none", line="#8a8078", width=2.2)
    # rosettes at the temples, ermine strips hanging from them
    for s in (-1, 1):
        x = CX + s * 54
        p.path(smooth([(x - 7, 176), (x + 7, 176), (x + 5, 228), (x, 234), (x - 5, 228)], t=.5), "#fbfaf6", line="#8a8078", width=2)
        p.path(poly([(x - 5, 222), (x + 5, 222), (x, 234)]), "#2a2422", width=1.4)
        p.circle(x, 168, 14, "#2f6fb0", width=2)
        p.raw('<circle cx="%s" cy="168" r="9" fill="none" stroke="#fff" stroke-width="3.6" stroke-dasharray="0.1 4.6" stroke-linecap="round"/>' % f(x))
        p.circle(x, 168, 5, "#c8303a", width=1.4)


@A(FH, "veil", "Veil", word="veil", note="a bridal veil of sheer tulle gathered full under a pearl comb, falling in soft folds to a "
   "curved scalloped lace hem", bottom=237)
def veil(p):
    c = "#eef2f8"
    v = smooth([(CX - 16, 44, 0), (CX + 16, 44, 0), (CX + 44, 90), (CX + 64, 150), (CX + 86, 220, 0), (CX + 44, 230), (CX, 233), (CX - 44, 230),
                (CX - 86, 220, 0), (CX - 64, 150), (CX - 44, 90)], t=.8)
    p.path(v, c, line="#9fabbb", width=2, opacity=.5)
    p.stroke("".join(smooth([(CX + k * 3, 48), (CX + k * 12, 120), (CX + k * 25, 226)], closed=False) for k in (-3, -2, -1, 0, 1, 2, 3)),
             "#b9c3d1", 1.6, .8)
    lace_band(p, [(CX - 86, 220), (CX - 44, 230), (CX, 233), (CX + 44, 230), (CX + 86, 220)], "#ffffff", r=4)
    for s in (-1, 1):
        lace_band(p, [(CX + s * 86, 220), (CX + s * 64, 150), (CX + s * 44, 90), (CX + s * 18, 48)], "#ffffff", r=3.4)
    # the gathered fullness just under the comb
    ruffle(p, [(CX - 24, 44), (CX, 48), (CX + 24, 44)], 12, "#f6f8fb")
    p.path(smooth([(CX - 26, 44, 0), (CX - 20, 30), (CX, 24), (CX + 20, 30), (CX + 26, 44, 0)], t=.8), "#e8e0cc", width=2)
    beads(p, [(CX - 18, 34), (CX - 9, 29), (CX, 27), (CX + 9, 29), (CX + 18, 34)], 4, PEARL, width=1.4)


@A(FH, "wig", "Wig", word="wig", note="an 18th-century powdered tie-wig, front view on an invisible head: hair combed back from the "
   "forehead, two rows of rolled curls (buckles) over each ear, a black silk ribbon at the nape; the hollow inside shown dark",
   bottom=208)
def wig(p):
    c = "#efece4"
    # the black silk bow of the queue peeping out behind the left side
    p.path(smooth([(CX - 54, 176), (CX - 84, 160), (CX - 90, 186), (CX - 56, 182)], t=.8), "#1e1d22", width=2.4)
    p.path(smooth([(CX - 56, 180), (CX - 76, 196), (CX - 66, 208), (CX - 50, 186)], t=.8), "#1e1d22", width=2.4)
    hd = p.path(smooth([(CX - 58, 160), (CX - 66, 96), (CX - 44, 46), (CX, 34), (CX + 44, 46), (CX + 66, 96), (CX + 58, 160), (CX + 30, 186),
                        (CX - 30, 186)], t=.85), c)
    with p.clip(hd):
        p.stroke("".join(smooth([(CX + 6 * i, 96), (CX + 10 * i, 60), (CX + 16 * i, 34)], closed=False) for i in range(-5, 6)), shade(c, -.14), 1.6)
    p.path(hd, "none")
    # the hollow inside under the forehead line
    p.path(smooth([(CX - 40, 172), (CX - 44, 116), (CX - 30, 90), (CX, 84), (CX + 30, 90), (CX + 44, 116), (CX + 40, 172), (CX, 180)], t=.85),
           "#6a6458", line=shade(c, -.4), width=2.4)
    # two rolled buckles over each ear: cylinders seen from the front, the curl's spiral at the outer end
    for s in (-1, 1):
        for j, y in enumerate((118, 146)):
            x0, x1 = CX + s * 34, CX + s * 78
            r = p.path(rect_d(min(x0, x1), y - 13, 44, 26, 13), c)
            ex = x1 - s * 13
            p.path(oval_d(ex, y, 12, 13), shade(c, -.06), width=2)
            p.stroke(arc_d(ex, y, 7, 7, -90, 200) + " " + arc_d(ex, y + 1, 3, 3, -90, 180), shade(c, -.35), 1.6)
            p.stroke(smooth([(x0, y - 8), ((x0 + ex) / 2, y - 10)], closed=False), "#ffffff", 2.4, .8)


@A(FH, "headband", "Headband", "items/jewelry/head/headband", "headband", note="an Alice band seen from the front: a padded fabric "
   "arch, polka-dot cotton, tapering to its ends, with a knot on top", bottom=162)
def headband(p):
    c = "#3f8f7a"
    P, W = [], []
    for k in range(23):
        a = math.radians(160 + 220 * k / 22)
        P.append((CX + 84 * math.cos(a), 128 + 92 * math.sin(a)))
        W.append(5 + 19 * (1 - abs(k - 11) / 11) ** .6)
    d = p.path(ribbon_d(P, W, t=.9), c)
    dots(p, d, None, 11, 2.4, "#f1e6cc")
    p.path(d, "none")
    for s in (-1, 1):
        p.path(oval_d(P[0 if s < 0 else -1][0], P[0 if s < 0 else -1][1], 3.4, 3.4), c, width=2)
    # the knot on top
    p.path(smooth([(CX - 30, 40), (CX - 10, 30), (CX, 40, 0), (CX + 10, 30), (CX + 30, 40), (CX + 20, 58), (CX, 52), (CX - 20, 58)], t=.7), shade(c, .08))
    p.oval(CX, 42, 12, 11, c)
    p.stroke(smooth([(CX - 6, 36), (CX + 2, 46), (CX + 7, 40)], closed=False), outline(c), 1.6)


# ==== jewellery (front view) ============================================================================================
@A(JW, "ring", "Ring", word="ring", note="a plain polished gold wedding band standing on its edge, seen a little from above", bottom=214)
def ring(p):
    c = GOLD
    # the far half of the band (its inner face), then the near half over it
    p.path(smooth(arc_pts(CX, 130, 80, 80, 180, 360, 12) + arc_pts(CX, 130, 64, 64, 360, 180, 12), t=.9), shade(c, -.25))
    near = p.path(smooth(arc_pts(CX, 130, 80, 80, 0, 180, 12) + arc_pts(CX, 130, 64, 64, 180, 0, 12), t=.9), c)
    p.path(smooth(arc_pts(CX, 132, 80, 82, 0, 180, 12) + arc_pts(CX, 130, 80, 80, 180, 0, 12), t=.9), "none")
    with p.clip(near):
        p.stroke(arc_d(CX, 130, 72, 72, 120, 170), "#fff4c8", 5, .8)
        p.stroke(arc_d(CX, 130, 72, 72, 20, 60), "#fff4c8", 3, .5)
    p.stroke(arc_d(CX, 130, 72, 72, 200, 260), shade(c, .2), 3, .5)
    p.path(oval_d(CX, 212, 14, 2), shade(c, -.3), line=False)


@A(JW, "diamond-ring", "Diamond ring", word="diamond", note="a gold engagement ring: a round brilliant-cut solitaire diamond held "
   "high in a six-claw setting on a slim band", bottom=216)
def diamond_ring(p):
    c = GOLD
    p.path(smooth(arc_pts(CX, 150, 66, 66, 180, 360, 12) + arc_pts(CX, 150, 56, 56, 360, 180, 12), t=.9), shade(c, -.25))
    near = p.path(smooth(arc_pts(CX, 150, 66, 66, 0, 180, 12) + arc_pts(CX, 150, 56, 56, 180, 0, 12), t=.9), c)
    with p.clip(near):
        p.stroke(arc_d(CX, 150, 61, 61, 120, 170), "#fff4c8", 4, .8)
    # the setting: claws rising from the top of the band to the stone
    p.path(smooth([(CX - 14, 88, 0), (CX + 14, 88, 0), (CX + 22, 62), (CX - 22, 62)], t=.6), c, width=2.4)
    # the diamond: crown facets above the girdle, pavilion below
    dia, dd = "#dff1fb", "#7fa6c0"
    p.path(poly([(CX - 38, 54), (CX + 38, 54), (CX, 92)]), "#bcdcee", line=dd, width=2.2)
    p.path(poly([(CX - 38, 54), (CX - 24, 32), (CX + 24, 32), (CX + 38, 54)]), dia, line=dd, width=2.2)
    p.stroke(poly([(CX - 14, 32), (CX - 24, 54), (CX - 6, 32), (CX, 54), (CX + 6, 32), (CX + 24, 54), (CX + 14, 32)], closed=False) +
             seg(CX - 38, 54, CX + 38, 54) + poly([(CX - 24, 54), (CX, 92), (CX + 24, 54)], closed=False) + seg(CX, 54, CX, 92), dd, 1.3)
    p.path(poly([(CX - 18, 36), (CX - 10, 36), (CX - 18, 50)]), "#ffffff", line=False, opacity=.9)
    for x in (CX - 30, CX, CX + 30):
        p.tube(smooth([(x * .5 + CX * .5, 86), (x, 56), (x * 1.02 - CX * .02, 46)], closed=False), c, 4)
    for x, y in ((CX + 50, 30), (CX - 48, 76)):
        p.path(star_d(x, y, 8, 2, 4), "#ffffff", line="#9cc0d8", width=1.2)


@A(JW, "earrings", "Earrings", "items/jewelry/ears/hoops", "earring", note="a pair of polished gold hoop earrings, front view: each a "
   "round tube hoop with its fine wire catch at the top", bottom=196)
def hoops(p):
    for cx_, r in ((CX - 52, 46), (CX + 52, 46)):
        d = arc_d(cx_, 144, r, r, -80, 260, n=24)
        p.tube(d, GOLD, 9)
        p.stroke(arc_d(cx_, 144, r - 1, r - 1, 140, 200), "#fff4c8", 3, .9)
        p.stroke(seg(cx_ + 6, 98, cx_ + 2, 88), outline(GOLD), 2.4)
        p.stroke(arc_d(cx_, 144, r + 1, r + 1, 20, 60), shade(GOLD, -.2), 2, .7)


@A(JW, "drop-earrings", "Drop earrings", "items/jewelry/ears/pearl-drops", "earring", note="a pair of pearl drop earrings: a gold "
   "hook, a small cap and a full pear-shaped pearl hanging from each", bottom=210)
def pearl_drops(p):
    for cx_ in (CX - 44, CX + 44):
        hook = smooth([(cx_, 112), (cx_, 60), (cx_ + 18, 44), (cx_ + 30, 62), (cx_ + 28, 84)], closed=False)
        p.stroke(hook, outline(GOLD), 5); p.stroke(hook, GOLD, 2.6)
        p.circle(cx_, 112, 6, GOLD, width=2)
        pe = smooth([(cx_, 122), (cx_ + 16, 146), (cx_ + 26, 180), (cx_, 210), (cx_ - 26, 180), (cx_ - 16, 146)], t=.9)
        p.path(pe, "#f3ede2", line="#8a7f6c", width=2.4)
        with p.clip(pe):
            p.path(oval_d(cx_ + 14, 192, 24, 30), "#dcd0bf", line=False)
            p.path(oval_d(cx_ + 4, 176, 22, 30), "#efe4dc", line=False, opacity=.6)
        p.path(oval_d(cx_ - 10, 166, 4.5, 10, 20), "#ffffff", line=False, opacity=.95)
        p.path(pe, "none", line="#8a7f6c", width=2.4)
        p.path(smooth([(cx_ - 11, 128), (cx_, 116), (cx_ + 11, 128), (cx_, 132)], t=.8), GOLD, width=2)


@A(JW, "necklace", "Necklace", "items/jewelry/neck/chain-pendant", "necklace", note="a fine gold chain hanging in a U, a clasp at the "
   "top, a pendant: a faceted blue stone in a gold bezel with a pearl drop", bottom=221)
def necklace(p):
    d = smooth([(CX - 84, 30), (CX - 88, 90), (CX - 60, 140), (CX, 160), (CX + 60, 140), (CX + 88, 90), (CX + 84, 30)], closed=False)
    chain(p, d, GOLD, 4, 7)
    p.rect(CX - 92, 22, 16, 10, GOLD, r=4, width=1.6)
    p.circle(CX + 84, 28, 5, "none", line=GOLD_D, width=2.6)
    p.circle(CX, 164, 6, "none", line=GOLD_D, width=3)
    gem(p, CX, 188, 18, 20, "#2f5fb8", setting=GOLD)
    beads(p, [(CX, 216)], 5, PEARL)


@A(JW, "pearl-necklace", "Pearl necklace", "items/jewelry/neck/pearls", "pearl", note="a single strand of round white pearls hanging in a "
   "U, graduated towards the front, with a gold box clasp at the top", bottom=212)
def pearl_necklace(p):
    dense = []
    for i in range(400):
        t = 2 * math.pi * i / 399
        dense.append((CX + 86 * math.sin(t) * (.62 + .38 * (1 - math.cos(t)) / 2) ** .5, 120 - 84 * math.cos(t)))
    p.stroke(smooth(dense[::20], closed=False), "#b9b0a0", 1.4)
    # walk the curve, a pearl every diameter, larger towards the bottom
    pts, rs, acc, last = [], [], 0, dense[0]
    k = 1
    target = 18
    for x, y in dense[1:]:
        acc += math.hypot(x - last[0], y - last[1]); last = (x, y)
        r = 4.6 + 3.2 * max(0, (y - 40) / 164)
        if acc >= target:
            pts.append((x, y)); rs.append(r); acc = 0; target = 2 * r + .6
    sizes = {}
    for (x, y), r in zip(pts, rs):
        if abs(x - CX) < 18 and y < 60: continue
        sizes.setdefault(round(r * 2) / 2, []).append((x, y))
    for r in sorted(sizes):
        beads(p, sizes[r], r, PEARL, width=1.4)
    p.rect(CX - 16, 29, 32, 14, GOLD, r=3, width=2)
    p.stroke(seg(CX, 31, CX, 41), GOLD_D, 1.6)


@A(JW, "locket", "Locket", word="pendant", note="a gold heart-shaped locket on a fine chain, front view: engraved scrolls, a tiny hinge "
   "at the side, a bail ring at the top", bottom=222)
def locket(p):
    chain(p, smooth([(CX - 70, 20), (CX - 66, 70), (CX - 30, 106), (CX, 114), (CX + 30, 106), (CX + 66, 70), (CX + 70, 20)], closed=False), GOLD, 3.6, 6)
    p.circle(CX, 118, 7, "none", line=GOLD_D, width=3.4)
    h = p.path(smooth([(CX, 148), (CX - 22, 128), (CX - 52, 134), (CX - 60, 162), (CX - 38, 196), (CX, 222, 0), (CX + 38, 196), (CX + 60, 162),
                       (CX + 52, 134), (CX + 22, 128), (CX, 148, 0)], t=.85), GOLD)
    p.path(smooth([(CX, 156), (CX - 18, 142), (CX - 40, 146), (CX - 46, 164), (CX - 30, 190), (CX, 210, 0), (CX + 30, 190), (CX + 46, 164),
                   (CX + 40, 146), (CX + 18, 142), (CX, 156, 0)], t=.85), "none", line=GOLD_D, width=1.6)
    p.stroke(smooth([(CX - 24, 172), (CX - 14, 160), (CX - 4, 170), (CX - 12, 180), (CX + 2, 188), (CX + 14, 176), (CX + 24, 166)], closed=False),
             GOLD_D, 1.6)
    p.path(oval_d(CX - 34, 150, 6, 10, 40), "#fff4c8", line=False, opacity=.9)
    p.circle(CX, 132, 4, GOLD, width=1.6)
    p.rect(CX + 56, 152, 6, 12, GOLD, r=2, width=1.4)


@A(JW, "bracelet", "Bracelet", word="bracelet", note="a solid gold bangle seen a little from above, engraved with a band of leaves and "
   "set with small red stones", bottom=200)
def bangle(p):
    c = GOLD
    p.path(smooth(arc_pts(CX, 132, 96, 50, 180, 360, 14) + arc_pts(CX, 120, 82, 40, 360, 180, 14), t=.9), shade(c, -.28))
    near = p.path(smooth(arc_pts(CX, 150, 96, 50, 0, 180, 14) + arc_pts(CX, 122, 84, 40, 180, 0, 14), t=.9), c)
    with p.clip(near):
        p.stroke(smooth(arc_pts(CX, 146, 92, 46, 160, 20, 10), closed=False), shade(c, -.25), 1.4)
        p.stroke(smooth(arc_pts(CX, 126, 86, 40, 160, 20, 10), closed=False), shade(c, -.25), 1.4)
        for a in range(30, 160, 22):
            x, y = CX + 89 * math.cos(math.radians(a)), 136 + 43 * math.sin(math.radians(a))
            p.leaf((x - 8, y), (x + 8, y - 2), 6, shade(c, .2), width=1)
        p.stroke(arc_d(CX, 150, 90, 46, 150, 170), "#fff4c8", 4, .8)
    for a in (55, 90, 125):
        x, y = CX + 89 * math.cos(math.radians(a)), 138 + 44 * math.sin(math.radians(a))
        gem(p, x, y, 5, 4.5, "#c8243a", facets=False, width=1.4)
    p.path(near, "none")


@A(JW, "charm-bracelet", "Charm bracelet", word="charm", note="a silver chain bracelet laid in a loop with a toggle clasp and small "
   "charms hanging from it: a heart, a star, a key, a clover leaf, a bell and a horseshoe", bottom=214)
def charm_bracelet(p):
    c = SILVER
    d = smooth(arc_pts(CX, 112, 92, 62, 0, 360, 24)[:-1])
    chain(p, d, c, 4.4, 8)
    p.circle(CX + 92, 112, 9, "none", line="#9aa2ab", width=4)
    p.rect(CX + 74, 108, 14, 6, c, r=3, width=1.6)
    charms = [(150, "heart"), (125, "star"), (100, "key"), (75, "clover"), (50, "bell"), (30, "horse")]
    for a, k in charms:
        x, y = CX + 92 * math.cos(math.radians(a)), 112 + 62 * math.sin(math.radians(a))
        p.stroke(seg(x, y, x, y + 10), "#7f8790", 2)
        cy = y + 22
        if k == "heart":
            p.path(smooth([(x, cy - 6), (x - 8, cy - 12), (x - 14, cy - 4), (x, cy + 12, 0), (x + 14, cy - 4), (x + 8, cy - 12), (x, cy - 6, 0)], t=.8), "#e0506a", width=2)
        elif k == "star":
            p.path(star_d(x, cy, 13, 6, 5), GOLD, width=2)
        elif k == "key":
            p.circle(x, cy - 6, 6, "none", line="#7f8790", width=3.4)
            p.tube(seg(x, cy, x, cy + 16), c, 3.4)
            p.tube(seg(x, cy + 12, x + 5, cy + 12) + seg(x, cy + 16, x + 6, cy + 16), c, 2.4)
        elif k == "clover":
            for ang in (0, 120, 240):
                p.circle(x + 6 * math.sin(math.radians(ang)), cy - 6 * math.cos(math.radians(ang)), 6, "#3e9a5a", width=1.8)
        elif k == "bell":
            p.path(smooth([(x - 4, cy - 10), (x + 4, cy - 10), (x + 8, cy + 6), (x + 12, cy + 10, 0), (x - 12, cy + 10, 0), (x - 8, cy + 6)], t=.8), GOLD, width=2)
            p.circle(x, cy + 12, 3, GOLD, width=1.4)
        else:
            p.stroke(arc_d(x, cy, 10, 11, 150, 390), outline(c), 7); p.stroke(arc_d(x, cy, 10, 11, 150, 390), c, 4)
            p.stroke(dots_d([(x - 8, cy + 6), (x - 10, cy - 2), (x + 8, cy + 6), (x + 10, cy - 2)]), "#6a7078", 1.6)


@A(JW, "brooch", "Brooch", word="-", note="a Victorian cluster brooch, front view: an oval sapphire framed by pearls and small "
   "diamonds in gold filigree with a pin behind", bottom=196)
def brooch(p):
    p.stroke(seg(CX - 104, 120, CX + 104, 112), outline(SILVER), 5); p.stroke(seg(CX - 104, 120, CX + 104, 112), SILVER, 2.6)
    p.path(smooth([(CX - 94, 116), (CX - 60, 52), (CX, 36), (CX + 60, 52), (CX + 94, 116), (CX + 60, 180), (CX, 196), (CX - 60, 180)], t=.9), GOLD)
    for i in range(8):
        a = 2 * math.pi * (i + .5) / 8
        x, y = CX + 78 * math.cos(a), 116 + 70 * math.sin(a)
        p.leaf((CX + 48 * math.cos(a), 116 + 42 * math.sin(a)), (x, y), 16, GOLD_L, width=1.6)
    gem(p, CX, 116, 34, 42, "#2a4fa8", setting=GOLD)
    beads(p, arc_pts(CX, 116, 50, 58, 0, 360, 8)[:-1], 6, PEARL, width=1.4)
    for a in (0, 90, 180, 270):
        x, y = CX + 76 * math.cos(math.radians(a + 45)), 116 + 68 * math.sin(math.radians(a + 45))
        gem(p, x, y, 6, 6, "#e8f4fb", width=1.4)


@A(JW, "fibula", "Fibula", word="-", note="a late Roman gilt-bronze crossbow fibula (brooch) laid flat: a crossbar ending in three "
   "onion-shaped knobs, a faceted bow tapering from the crossbar and a long foot with ridges; the pin is behind", bottom=224)
def fibula(p):
    c = "#d2a23c"
    def onion(x, y, ang):
        pts = [(0, -12), (9, -8), (12, 1), (7, 9), (2, 14), (0, 24, 0), (-2, 14), (-7, 9), (-12, 1), (-9, -8)]
        a = math.radians(ang); cs, sn = math.cos(a), math.sin(a)
        p.path(smooth([(x + px * cs - py * sn, y + px * sn + py * cs, *r) for px, py, *r in pts], t=.8), c, width=2.4)
        p.stroke(seg(x - 7 * cs + 3 * sn, y - 7 * sn - 3 * cs, x + 7 * cs + 3 * sn, y + 7 * sn - 3 * cs), outline(c), 1.6)
    p.tube(seg(CX - 80, 62, CX + 80, 62), c, 14)
    p.stroke("".join(seg(x, 56, x, 68) for x in range(CX - 70, CX + 74, 10)), outline(c), 1.4, .7)
    onion(CX - 92, 62, 90); onion(CX + 92, 62, -90); onion(CX, 46, 180)
    # the bow: a faceted trapezoid, wide at the crossbar, its two facets lit and shaded
    p.path(poly([(CX - 18, 68), (CX, 68), (CX, 130), (CX - 9, 130)]), shade(c, .15), width=2.4)
    p.path(poly([(CX, 68), (CX + 18, 68), (CX + 9, 130), (CX, 130)]), shade(c, -.12), width=2.4)
    p.rect(CX - 14, 128, 28, 9, shade(c, -.1), r=3, width=2.2)
    # the long foot with ridges and incised circles
    p.path(rect_d(CX - 11, 136, 22, 88, (2, 2, 8, 8)), c)
    p.stroke(seg(CX - 11, 150, CX + 11, 150) + seg(CX - 11, 156, CX + 11, 156), outline(c), 1.8)
    p.stroke(dots_d([(CX, y) for y in range(170, 216, 12)]), outline(c), 4)
    p.stroke(dots_d([(CX, y) for y in range(170, 216, 12)]), shade(c, .3), 1.6)
    p.stroke(seg(CX - 7, 140, CX - 7, 218), shade(c, .4), 1.6, .7)


@A(JW, "torc", "Torc", "items/jewelry/neck/torc", note="a Celtic gold torc, front view: a heavy neck ring twisted from strands, open "
   "at the front with two buffer-shaped terminals", bottom=227)
def torc(p):
    pts = arc_pts(CX, 122, 92, 88, 104, 436, 30)
    d = smooth(pts, closed=False)
    p.tube(d, GOLD, 20)
    rope = ribbon_d(pts, 20)
    with p.clip(rope):
        p.stroke(d, GOLD_D, 20, .0)
    # the twist: short diagonal grooves along the ring
    gr = []
    for i in range(1, len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        x, y = pts[i]
        gr.append(seg(x - uy * 9 - ux * 5, y + ux * 9 - uy * 5, x + uy * 9 + ux * 5, y - ux * 9 + uy * 5))
    p.stroke(" ".join(gr), GOLD_D, 2.4)
    p.stroke(smooth(arc_pts(CX, 122, 86, 82, 130, 250, 10), closed=False), "#fff4c8", 3, .7)
    for ang in (104, 436 - 360):
        x, y = CX + 92 * math.cos(math.radians(ang)), 122 + 88 * math.sin(math.radians(ang))
        p.oval(x, y + 6, 17, 14, GOLD, width=2.4)
        p.oval(x, y + 6, 9, 7, GOLD_L, width=1.4)
        p.stroke(arc_d(x, y + 6, 13, 10, 200, 340), GOLD_D, 1.4)


@A(JW, "pectoral", "Egyptian broad collar", "items/jewelry/neck/wesekh", note="an ancient Egyptian wesekh broad collar, front view: a "
   "half ring of rows of tubular beads in gold, lapis, turquoise and carnelian, a fringe of drop beads, falcon-head terminals",
   bottom=180, scale=.92)
def wesekh(p):
    rows = [("#d8ad3f", 6), ("#2f4a9a", 10), ("#d8ad3f", 4), ("#3fb0a8", 10), ("#d8ad3f", 4), ("#c8412a", 10), ("#d8ad3f", 4), ("#2f4a9a", 10)]
    r = 44
    cy = 60
    for col, w in rows:
        R_ = r + w
        d = "M%s,%s A%s,%s 0 0 1 %s,%s L%s,%s A%s,%s 0 0 0 %s,%s Z" % (f(CX + R_), f(cy), f(R_), f(R_ * .95), f(CX - R_), f(cy), f(CX - r), f(cy),
                                                                  f(r), f(r * .95), f(CX + r), f(cy))
        p.path(d, col, width=1.6)
        if w >= 10:
            m = r + w / 2
            dashed(p, "M%s,%s A%s,%s 0 0 1 %s,%s" % (f(CX + m), f(cy), f(m), f(m * .95), f(CX - m), f(cy)), outline(col), w - 2, "1.4 %s" % f(7 + r * .04), .8, cap="butt")
        r += w
    # the fringe of drop beads round the outer edge
    for i in range(9):
        a = math.radians(8 + 164 * i / 8)
        x, y = CX + (r + 9) * math.cos(a), cy + (r + 9) * .95 * math.sin(a)
        p.leaf((CX + r * math.cos(a), cy + r * .95 * math.sin(a)), (CX + (r + 26) * math.cos(a), cy + (r + 26) * .95 * math.sin(a)), 15,
               "#3fb0a8" if i % 2 else "#c8412a", width=1.4)
    # falcon-head terminals at the shoulders
    for s in (-1, 1):
        x = CX + s * (44 + r) / 2
        p.path(smooth([(x - 24, 48, 0), (x + 24, 48, 0), (x + 20, 66), (x, 72), (x - 20, 66)], t=.7), GOLD, width=2)
        p.circle(x + 6 * s, 58, 3.4, "#1e2a5a", line=False)
        p.path(poly([(x + 18 * s, 58), (x + 28 * s, 62), (x + 18 * s, 66)]), GOLD_D, width=1.4)


@A(JW, "crown", "Crown", "clothes/crown", "crown", note="a jewelled gold crown in 3/4 view: a band set with rubies, sapphires and "
   "emeralds, points tipped with pearls round a red velvet cap, an ermine-free plain rim", bottom=196)
def crown(p):
    c = GOLD
    p.path(smooth([(CX - 72, 140), (CX - 60, 80), (CX, 66), (CX + 60, 80), (CX + 72, 140)], t=.85), "#a8182c")
    # the far points (behind), then the band and near points
    for i, x in enumerate((CX - 46, CX, CX + 46)):
        p.path(poly([(x - 18, 130), (x, 64), (x + 18, 130)]), shade(c, -.25), width=2.4)
        beads(p, [(x, 60)], 5, PEARL, width=1.4)
    near = smooth([(CX - 92, 120, 0), (CX - 72, 52, 0), (CX - 52, 112), (CX - 24, 40, 0), (CX, 104), (CX + 24, 40, 0), (CX + 52, 112),
                   (CX + 72, 52, 0), (CX + 92, 120, 0)] + arc_pts(CX, 120, 92, 26, 0, 180, 10)[1:-1][::-1][::-1], t=.6)
    p.path(smooth([(CX - 92, 120, 0), (CX - 72, 52, 0), (CX - 54, 116), (CX - 24, 40, 0), (CX, 108), (CX + 24, 40, 0), (CX + 54, 116), (CX + 72, 52, 0),
                   (CX + 92, 120, 0), (CX + 92, 170, 0), (CX + 50, 190), (CX, 196), (CX - 50, 190), (CX - 92, 170, 0)], t=.5), c)
    for x, y in ((CX - 72, 48), (CX - 24, 36), (CX + 24, 36), (CX + 72, 48)):
        beads(p, [(x, y)], 6, PEARL, width=1.4)
    bd = p.path(smooth([(CX - 92, 140, 0), (CX - 50, 160), (CX, 166), (CX + 50, 160), (CX + 92, 140, 0), (CX + 92, 170, 0), (CX + 50, 190), (CX, 196),
                        (CX - 50, 190), (CX - 92, 170, 0)], t=.6), GOLD_L, width=2.4)
    for x, col in ((CX - 70, "#2f5fb8"), (CX - 36, "#2f8a5a"), (CX, "#c8243a"), (CX + 36, "#2f8a5a"), (CX + 70, "#2f5fb8")):
        y = 168 + 12 * math.cos((x - CX) / 92 * math.pi / 2) - 8
        gem(p, x, y + 4, 9 if x == CX else 7, 10 if x == CX else 8, col, width=1.6)
    for x in (CX - 24, CX + 24):
        gem(p, x, 86, 6, 8, "#c8243a", facets=False, width=1.4)
    p.sheen(bd, CX - 80, CX - 70, opacity=.4)


@A(JW, "tiara", "Tiara", "items/jewelry/head/coronet", note="a diamond tiara, front view: a silver band rising to a peak in the middle, "
   "scrolled openwork set with diamonds, pearl drops and a central pear-shaped stone", bottom=211)
def tiara(p):
    c = SILVER
    p.tube(smooth(arc_pts(CX, 260, 120, 92, 216, 324, 10), closed=False), c, 8)
    # the openwork: scrolls and arches rising to a central peak
    peak = [(CX - 96, 186), (CX - 70, 150), (CX - 40, 110), (CX, 60), (CX + 40, 110), (CX + 70, 150), (CX + 96, 186)]
    p.tube(smooth(peak, closed=False), c, 5)
    for x in (CX - 44, CX, CX + 44):
        top = 132 if x != CX else 76
        p.tube(smooth([(x - 18, 190), (x - 15, (top + 190) / 2), (x, top), (x + 15, (top + 190) / 2), (x + 18, 190)], closed=False), c, 4.4)
        if x != CX:
            gem(p, x, top + 2, 8, 8, "#e8f4fb", width=1.4)
        beads(p, [(x, (top + 190) / 2 + 10)], 4.4, PEARL, width=1.2)
    for s in (-1, 1):
        p.tube(arc_d(CX + s * 82, 166, 10, 10, 90, 400), c, 3.4)
    p.path(smooth([(CX, 74), (CX + 12, 96), (CX, 120), (CX - 12, 96)], t=.8), "#cfe7f6", line="#7fa6c0", width=2)
    p.path(oval_d(CX - 4, 92, 3, 7, 20), "#ffffff", line=False)


@A(JW, "laurel-wreath", "Laurel wreath", "items/jewelry/head/laurel-wreath", "wreath", note="a gold laurel wreath, front view: two "
   "leafy branches curving round to meet at the front, tied with a ribbon, open at the top", bottom=232, scale=.93)
def laurel_wreath(p):
    c = GOLD
    for s in (-1, 1):
        stem = [(CX + s * 8, 206)] + [(CX + s * 96 * math.sin(math.radians(a)), 120 + 90 * math.cos(math.radians(a))) for a in range(20, 160, 17)]
        p.tube(smooth(stem, closed=False), shade(c, -.15), 4)
        for i in range(1, len(stem)):
            x, y = stem[i]
            px, py = stem[i - 1]
            dx, dy = x - px, y - py
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            for side in (1, -1):
                tip = (x + dx / L * 10 + nx * side * 22, y + dy / L * 10 + ny * side * 22)
                p.path(leafq_d((x, y), tip, 11), c if side > 0 else GOLD_L, width=1.6)
        p.path(leafq_d(stem[-1], (stem[-1][0] + s * 2, stem[-1][1] - 22), 10), GOLD_L, width=1.6)
    p.leaf((CX, 208), (CX - 22, 232), 12, "#b8263a", bend=.1)
    p.leaf((CX, 208), (CX + 22, 232), 12, "#a8202e", bend=-.1)
    p.oval(CX, 206, 10, 8, "#c8303a", width=2)


@A(JW, "circlet", "Circlet", "items/jewelry/head/circlet", note="a thin gold circlet in 3/4 view, a single oval garnet set at the brow",
   bottom=175)
def circlet(p):
    c = GOLD
    p.tube(arc_d(CX, 120, 96, 44, 180, 360), shade(c, -.28), 3.4)
    p.tube(arc_d(CX, 120, 96, 44, 0, 180), c, 4.6)
    p.stroke(arc_d(CX, 120, 96, 44, 120, 160), "#fff4c8", 1.6, .8)
    gem(p, CX, 164, 10, 9, "#9a1e2e", setting=c)



@A(JW, "cufflinks", "Cufflinks", word="cuff", note="a pair of silver cufflinks with oval onyx faces, each on a short post with a "
   "swivel toggle bar, the second turned a little", bottom=181)
def cufflinks(p):
    c = SILVER
    for cx_, rot in ((CX - 54, 0), (CX + 54, -14)):
        with p.group("rotate(%s %s 120)" % (f(rot), f(cx_))):
            p.rect(cx_ - 7, 100, 14, 64, shade(c, -.1), r=3, width=2.4)
            tb = p.rect(cx_ - 34, 160, 68, 16, c, r=8)
            p.sheen(tb, cx_ - 30, cx_ + 30, opacity=0)
            p.stroke(seg(cx_ - 26, 165, cx_ + 26, 165), "#ffffff", 2.4, .7)
            p.circle(cx_, 168, 3, shade(c, -.3), line=False)
            p.path(oval_d(cx_, 92, 44, 34), shade(c, -.22))
            p.path(oval_d(cx_, 86, 44, 34), c)
            p.path(oval_d(cx_, 86, 34, 25), "#22262c", width=2)
            p.path(oval_d(cx_ - 14, 76, 10, 5, -25), "#ffffff", line=False, opacity=.5)


@A(JW, "medal-order", "Order (decoration)", word="order", note="a generic order of chivalry: an eight-pointed silver breast star with "
   "a plain gold-and-enamel centre, worn with a broad moiré sash ending in a bow and badge; not any real country's order", bottom=230, scale=.9)
def order(p):
    sash = "#2f6fa8"
    p.path(ribbon_d([(CX - 100, 24), (CX - 30, 96), (CX + 40, 170), (CX + 70, 196)], 40), sash)
    stripes(p, ribbon_d([(CX - 100, 24), (CX - 30, 96), (CX + 40, 170), (CX + 70, 196)], 40), None, 3, 3, shade(sash, -.12), 45)
    for s in (-1, 1):
        p.leaf((CX + 70, 196), (CX + 70 + s * 34, 184), 24, shade(sash, -.05), width=2.4)
    p.circle(CX + 70, 196, 9, shade(sash, -.12), width=2)
    p.stroke(seg(CX + 70, 204, CX + 70, 212), GOLD_D, 2.4)
    p.path(regular_d(CX + 70, 222, 9, 4), GOLD, width=1.6)
    # the breast star: eight bundles of faceted silver rays
    S = (CX - 30, 116)
    for i in range(8):
        a = 22.5 * 0 + 45 * i
        p.path(poly([S, (S[0] + 20 * math.sin(math.radians(a - 14)), S[1] - 20 * math.cos(math.radians(a - 14))),
               (S[0] + 64 * math.sin(math.radians(a)), S[1] - 64 * math.cos(math.radians(a))),
               (S[0] + 20 * math.sin(math.radians(a + 14)), S[1] - 20 * math.cos(math.radians(a + 14)))]), "#d7dce2", line="#6a727c", width=2)
        p.stroke(seg(S[0], S[1], S[0] + 60 * math.sin(math.radians(a)), S[1] - 60 * math.cos(math.radians(a))), "#9aa3ad", 1.3)
    p.circle(S[0], S[1], 24, "#c8243a", width=2)
    p.circle(S[0], S[1], 15, GOLD, width=2)
    p.path(oval_d(S[0] - 5, S[1] - 6, 4, 3, -30), "#fff4c8", line=False)


@A(JW, "amulet", "Amulet", word="amulet", note="an evil-eye (nazar) charm: a blue glass disc with white, light blue and dark blue rings, "
   "hanging from a knotted cord", bottom=212)
def nazar(p):
    p.tube(smooth([(CX - 70, 20), (CX - 54, 80), (CX - 16, 98)], closed=False) + " " + smooth([(CX + 70, 20), (CX + 54, 80), (CX + 16, 98)], closed=False),
           "#8a5530", 4)
    p.circle(CX, 102, 8, "#8a5530", width=2)
    p.stroke(seg(CX - 4, 98, CX + 4, 106), outline("#8a5530"), 1.4)
    p.circle(CX, 160, 52, "#1f4fb0", width=2.6)
    p.circle(CX, 160, 34, "#ffffff", line="#8aa0c8", width=1.6)
    p.circle(CX, 160, 22, "#6fb8e8", line="#3a7ab0", width=1.6)
    p.circle(CX, 160, 11, "#16243e", line=False)
    p.path(oval_d(CX - 28, 130, 10, 6, -40), "#ffffff", line=False, opacity=.55)
    p.circle(CX, 110, 4, "#c9ced4", width=1.4)


@A(JW, "scarab", "Scarab", word="talisman", note="an ancient Egyptian scarab amulet of blue-green glazed faience in a gold setting, "
   "seen from above: a notched, ridged head shield, the wing cases, legs tucked at the sides, a stringing loop at the top", bottom=214)
def scarab(p):
    c = "#2f9fb0"
    for s in (-1, 1):
        for y in (116, 148, 180):
            p.tube(smooth([(CX + s * 52, y), (CX + s * 62, y + 4), (CX + s * 62, y + 14)], closed=False), shade(c, -.2), 6)
    p.circle(CX, 30, 7, "none", line=GOLD_D, width=4.4); p.circle(CX, 30, 7, "none", line=GOLD, width=2.4)
    p.path(oval_d(CX, 132, 62, 82), GOLD, width=2.4)
    body = p.path(oval_d(CX, 138, 54, 70), c)
    # the head shield (clypeus) with its notched front edge and ridges
    hd = []
    for k in range(9):
        a = math.radians(200 + 140 * k / 8)
        r = 40 if k % 2 == 0 else 34
        hd.append((CX + r * math.cos(a), 92 + r * .9 * math.sin(a), 0))
    p.path(smooth([(CX - 40, 96)] + hd + [(CX + 40, 96), (CX, 104)], t=.5), shade(c, .1), width=2.4)
    p.stroke(seg(CX - 12, 64, CX - 8, 92) + seg(CX + 12, 64, CX + 8, 92) + seg(CX, 60, CX, 94), outline(c), 1.6)
    # the line across the shoulders and the split between the wing cases, with a few striations
    p.stroke(smooth([(CX - 52, 120), (CX, 128), (CX + 52, 120)], closed=False) + seg(CX, 128, CX, 206), outline(c), 2.4)
    p.stroke("".join(seg(CX + s * k, 136, CX + s * (k + 2), 196) for s in (-1, 1) for k in (14, 28)), shade(c, -.25), 1.4, .8)
    with p.clip(body):
        p.stroke(smooth([(CX - 36, 140), (CX - 30, 180)], closed=False), "#ffffff", 5, .35)


@A(JW, "hairpin", "Hairpin", "items/jewelry/head/hairpins", "hairpin", note="an ornamental hair stick (Chinese buyao style): a long "
   "gold pin, its head three enamelled flowers, two strings of beads with a jade drop each hanging from behind it", bottom=228)
def hairpin(p):
    # the strands hang from the head, behind the pin
    for x0 in (CX - 66, CX - 40):
        y0 = 86
        p.stroke(seg(x0, y0, x0, y0 + 64), "#b8892a", 1.4)
        beads(p, [(x0, y0 + 12 + k * 13) for k in range(4)], 3.6, ["#c8243a", PEARL], width=1.2)
        p.path(leafq_d((x0, y0 + 62), (x0, y0 + 82), 6), "#3fb0a8", width=1.6)
    p.tube(seg(CX - 46, 86, CX + 80, 224), GOLD, 6)
    p.stroke(seg(CX - 42, 92, CX + 74, 218), "#fff4c8", 1.4, .8)
    for x, y in ((CX - 92, 60), (CX - 20, 46)):
        p.leaf((CX - 50, 70), (x, y), 14, "#4f9a5a", width=1.6, vein="#2f6a3a")
    for x, y, col, r in ((CX - 70, 60, "#2f6fd0", 15), (CX - 40, 50, "#e0506a", 19), (CX - 50, 80, "#f2c434", 13)):
        for k in range(5):
            a = 2 * math.pi * k / 5 - math.pi / 2
            p.leaf((x, y), (x + r * math.cos(a), y + r * math.sin(a)), r * .85, col, width=1.6)
        p.circle(x, y, r * .25, GOLD, width=1.4)