"""mm_shop_food_0.py -- shop products: bread and cakes (food/bakery), meat and fish (food/meat-fish), dairy and eggs
(food/dairy-eggs), sweets (food/sweets). Small on the game's shelves (24-40 px): bold silhouettes, one clear colour each,
few details. Items stand or lie on producelib's GY with a soft shadow; packaged goods front / slight 3/4.
Helpers: foodlib.py (section shop-food-0, f0_*), producelib.py (body, sweep, ell ...)."""
import math, random
from core import asset, shade, outline, mix, smooth, f, poly, rect_d, oval_d, arc_d, rot_pts
from producelib import GY, LEAF, STALK, WHITE, body, ell, sweep_d, arc_spine, taper, lumpy, shadow, oval, _ref, use, clip_ref, clipd, stamp, circle_d
from foodlib import (F0_TILT, f0_extrude, f0_speckle, f0_sprinkles, f0_tub_d, f0_tub, f0_case, f0_cut_cylinder, f0_layers,
                     f0_tray, f0_film, f0_carton, f0_egg_d, f0_fish, f0_twist, f0_wave_d, f0_capsule_d, f0_cup)

CRUST, CRUST_D, CRUST_L, CRUMB = "#c97c34", "#9a5520", "#e6ad5f", "#f5deaa"
FLOUR = "#fbf6ec"


def A(id_, title, word="-", note=""):
    meta = {}
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(id_, title, **meta)


def _body(p, d, col, box, **kw):
    return body(p, d, col, box, **kw)


def _clip(p, d):
    return clipd(p, d)


# ---- bakery ---------------------------------------------------------------------------------------------------------------
B = "food/bakery/"


@A(B + "bread-loaf", "Bread loaf", "bread")
def bread_loaf(p):
    shadow(p, 128, 214)
    d = smooth([(20, 214), (26, 160), (60, 104), (128, 84), (196, 104), (230, 160), (236, 214), (180, 222), (76, 222)])
    _body(p, d, CRUST, (128, 150, 108, 70), dark=-.25, gloss=0, off=(-.08, -.16))
    # three curved scores, the pale crumb showing, a darker lip above each
    for x in (78, 128, 178):
        tip = (x + 6, 102 if x == 128 else 116)
        base = (x - 10, 196 if x == 128 else 184)
        p.leaf(base, tip, 15, CRUMB, bend=.1, line=CRUST_D, width=2.6)
    with _clip(p, d):
        p.path(smooth([(40, 120), (90, 92), (150, 88), (120, 110), (70, 138)]), FLOUR, line=False, opacity=.55)
    f0_speckle(p, d, (110, 112, 70, 26), 40, 1.8, FLOUR, seed=2, opacity=.9)


@A(B + "rye-bread", "Rye bread")
def rye_bread(p):
    col = "#6f4325"
    shadow(p, 128, 226)
    d = smooth([(16, 200), (34, 142), (90, 112), (166, 112), (222, 142), (240, 200), (196, 222), (60, 222)])
    _body(p, d, col, (128, 166, 112, 56), dark=-.3, gloss=0)
    # cracked crust: a network of pale cracks over the top
    crack = "#c69a68"
    r = random.Random(5)
    with _clip(p, d):
        for x0, y0, pts in [(40, 150, [(60, 140), (78, 150), (96, 132)]), (96, 132, [(110, 122), (128, 136), (150, 120)]),
                            (150, 120, [(168, 132), (186, 124), (210, 142)]), (78, 150, [(88, 172), (80, 190)]),
                            (128, 136, [(132, 160), (120, 178)]), (186, 124, [(196, 152), (214, 166)]), (132, 160, [(156, 168), (178, 156)])]:
            p.stroke(smooth([(x0, y0)] + pts, closed=False, t=.4), crack, 5)
            p.stroke(smooth([(x0, y0)] + pts, closed=False, t=.4), "#e8cfa2", 1.8)
    f0_speckle(p, d, (128, 128, 90, 18), 34, 1.7, "#efe4d2", seed=4, opacity=.8)


def _tin_d(x, y, w, h, dome=.32):
    """a tin loaf's slice: square sides, a domed top that overhangs a little"""
    return smooth([(x, y + h, 0), (x, y + h * .32), (x - w * .06, y + h * .2), (x + w * .1, y), (x + w * .5, y - h * dome * .5),
                   (x + w * .9, y), (x + w * 1.06, y + h * .2), (x + w, y + h * .32), (x + w, y + h, 0)])


@A(B + "sliced-bread", "Sliced bread")
def sliced_bread(p):
    shadow(p, 124, 222)
    p.raw('<g transform="translate(124 224) scale(.9) translate(-128 -224)">')
    # the loaf, its cut face to the front, the body behind going back up-left
    x, y, w, h = 64, 104, 92, 118
    f0_extrude(p, _tin_d(x, y, w, h), 22, -54, -30, CRUST, side=CRUST)
    face = _tin_d(x, y, w, h)
    p.path(face, CRUST_D)
    p.path(_tin_d(x + 6, y + 7, w - 12, h - 13), CRUMB, line=False)
    f0_speckle(p, _tin_d(x + 6, y + 7, w - 12, h - 13), (x + w / 2, y + h / 2, w / 2, h / 2), 26, 1.6, shade(CRUMB, -.15), seed=6)
    p.path(face, "none", line=outline(CRUST_D))
    # top crust sheen on the body
    p.stroke(smooth([(30, 86), (60, 72), (100, 74)], closed=False), CRUST_L, 7, .8)
    # two slices leaning against each other on the right
    for cx, rot in ((180, 8), (204, 16)):
        with p.group("rotate(%s %s %s)" % (rot, cx, 222)):
            sd = _tin_d(cx - 36, 112, 72, 110)
            p.path(sd, CRUST_D)
            p.path(_tin_d(cx - 31, 118, 62, 99), CRUMB, line=False)
            f0_speckle(p, _tin_d(cx - 31, 118, 62, 99), (cx, 166, 32, 50), 18, 1.6, shade(CRUMB, -.15), seed=cx)
            p.path(sd, "none", line=outline(CRUST_D))
    p.raw("</g>")


@A(B + "baguette", "Baguette", "baguette")
def baguette(p):
    shadow(p, 128, 220, y=222)
    spine = arc_spine(12, 206, 244, 158, bow=.03, n=11)
    w = taper(11, 2, 26, 2, at=.5, power=.4)
    d = sweep_d(spine, w)
    _body(p, d, CRUST_L, (128, 182, 114, 30), dark=-.22, off=(0, -.4), gloss=0)
    # diagonal slashes along the top with pale crumb
    for i in range(5):
        s = .17 + i * .165
        k = int(s * 10); u = s * 10 - k
        x = spine[k][0] + (spine[k + 1][0] - spine[k][0]) * u
        y = spine[k][1] + (spine[k + 1][1] - spine[k][1]) * u
        p.leaf((x - 20, y + 2), (x + 20, y - 12), 10, CRUMB, bend=.12, line=CRUST_D, width=2.4)
    with _clip(p, d):
        p.stroke(smooth([(30, 194), (128, 170), (230, 152)], closed=False), WHITE, 3, .35)


def _roll(p, cx, cy, rx, ry, col, seeds=None, cut="cross", rot=0):
    d = ell(cx, cy, rx, ry, rot)
    _body(p, smooth(lumpy(cx, cy, rx, ry, 12, .03, seed=int(cx))), col, (cx, cy, rx, ry), dark=-.25, gloss=0)
    dd = smooth(lumpy(cx, cy, rx, ry, 12, .03, seed=int(cx)))
    if cut == "split":
        p.leaf((cx - rx * .62, cy + ry * .1), (cx + rx * .62, cy - ry * .25), ry * .35, CRUMB, bend=.06, line=shade(col, -.4), width=2.4)
    elif cut == "star":
        for a in (-60, 0, 60):
            a = math.radians(a)
            p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy - ry * .1), f(cx + rx * .7 * math.sin(a)), f(cy - ry * .1 - ry * .6 * math.cos(a))), shade(col, -.35), 4)
            p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy - ry * .1), f(cx - rx * .7 * math.sin(a)), f(cy - ry * .1 + ry * .5 * math.cos(a))), shade(col, -.35), 4)
    if seeds:
        f0_speckle(p, dd, (cx - rx * .1, cy - ry * .25, rx * .75, ry * .6), 30, 1.6, seeds, seed=int(cy), rx=3.2)


@A(B + "bread-rolls", "Bread rolls", "roll")
def bread_rolls(p):
    shadow(p, 128, 226)
    _roll(p, 76, 150, 56, 42, CRUST, cut="split")
    _roll(p, 182, 146, 54, 42, "#d9963f", cut="star")
    _roll(p, 128, 184, 62, 42, CRUST_L, seeds="#fbf1d6", cut="split")


@A(B + "pretzel", "Pretzel", "pretzel")
def pretzel(p):
    col = "#99491a"
    shadow(p, 128, 210, y=224)
    belly = smooth([(214, 150), (180, 196), (128, 206), (76, 196), (42, 150)], closed=False)
    arms = smooth([(92, 194, 0), (112, 152), (150, 100), (186, 74), (220, 96), (214, 150), (180, 196), (128, 206), (76, 196), (42, 150),
                   (36, 96), (70, 74), (106, 100), (144, 152), (164, 194, 0)], closed=False)
    ol = outline(col)
    p.stroke(arms, ol, 30); p.stroke(belly, ol, 42)
    p.stroke(arms, col, 24); p.stroke(belly, col, 36)
    # the crossing: the arm going up-right passes over the other
    over = smooth([(112, 152), (128, 128), (150, 100)], closed=False)
    p.stroke(over, ol, 30); p.stroke(over, col, 24)
    # a lighter split along the belly, gloss along the arms
    p.stroke(smooth([(66, 186), (128, 200), (190, 186)], closed=False), "#d8955a", 8)
    p.stroke(smooth([(50, 110), (66, 86), (92, 92)], closed=False), WHITE, 4, .4)
    p.stroke(smooth([(166, 88), (194, 80), (210, 100)], closed=False), WHITE, 4, .4)
    r = random.Random(9)
    for x, y in [(60, 90), (196, 90), (44, 126), (212, 128), (98, 186), (150, 196), (126, 136), (180, 182), (72, 170), (84, 78), (172, 78), (118, 202)]:
        p.path(regular_d_(x + r.uniform(-2, 2), y + r.uniform(-2, 2), 4.2, r.uniform(0, 90)), WHITE, line="#c9c2b6", width=1.2)


def regular_d_(cx, cy, r, rot):
    from core import regular_d
    return regular_d(cx, cy, r, 4, rot)


@A(B + "croissant", "Croissant", "croissant")
def croissant(p):
    col = "#d88c32"
    shadow(p, 128, 226, y=226)
    # seven rolled segments round a crescent (centre (128, 206)), horns down at the ends, the middle one drawn last
    cx, cy = 128, 206
    bounds = [-1, -.74, -.46, -.17, .17, .46, .74, 1]
    def seg(u0, u1):
        thick = lambda u: 1 - .62 * abs(u) ** 1.4
        pts = []
        for i in range(5):
            u = u0 + (u1 - u0) * i / 4
            a = math.radians(270 + u * 88)
            bulge = 1 + .05 * math.sin(math.pi * i / 4)
            r_o = 58 + 52 * thick(u) * bulge
            pts.append((cx + r_o * 1.0 * math.cos(a), cy + r_o * .98 * math.sin(a)))
        for i in range(4, -1, -1):
            u = u0 + (u1 - u0) * i / 4
            a = math.radians(270 + u * 88)
            r_i = 58 - 10 * thick(u) * (1 + .1 * math.sin(math.pi * i / 4))
            pts.append((cx + r_i * 1.12 * math.cos(a), cy + r_i * .78 * math.sin(a)))
        return smooth(pts, t=.8)
    order = [0, 6, 1, 5, 2, 4, 3]
    with p.group("translate(128 246) scale(1.28) translate(-128 -222)"):
        for k in order:
            d = seg(bounds[k], bounds[k + 1])
            c = col if k == 3 else shade(col, -.04 * abs(k - 3))
            mid = (bounds[k] + bounds[k + 1]) / 2
            a = math.radians(270 + mid * 88)
            r = 58 + 52 * (1 - .62 * abs(mid) ** 1.4)
            _body(p, d, c, (cx + (r * .8) * math.cos(a), cy + (r * .8) * math.sin(a), 30, 30), dark=-.25, off=(0, -.2), gloss=0)
            with _clip(p, d):
                oval(p, cx + r * .92 * math.cos(a), cy + r * .92 * math.sin(a) + 4, 14 - abs(k - 3) * 2, 5, shade(c, .35), rot=math.degrees(a) + 90, line=False)


@A(B + "doughnut", "Doughnut", "doughnut")
def doughnut(p):
    dough, icing = "#d99a52", "#f48fb1"
    shadow(p, 128, 220, y=212)
    cx, cy = 128, 150
    p.oval(cx, cy + 24, 106, 60, shade(dough, -.18))
    p.oval(cx, cy, 106, 60, dough)
    # icing with a wavy edge
    pts = []
    for i in range(30):
        a = 2 * math.pi * i / 30
        k = .9 + (.05 if i % 2 else -.02)
        pts.append((cx + 98 * k * math.cos(a), cy - 2 + 54 * k * math.sin(a) + (8 if math.sin(a) > .3 and i % 3 == 0 else 0)))
    ic = p.shape(pts, icing)
    f0_sprinkles(p, ic, (cx, cy, 98, 56), 46, ["#fff59d", "#81d4fa", "#ffffff", "#a5d6a7", "#ce93d8"], size=(9, 2.2))
    with _clip(p, ic):
        p.oval(cx - 46, cy - 26, 26, 8, WHITE, rot=-14, line=False, opacity=.45)
    # the hole: see the inner wall of dough
    hole = p.oval(cx, cy + 2, 30, 17, shade(dough, -.3))
    with _clip(p, hole):
        p.oval(cx, cy + 14, 30, 17, "#ffffff", line=False, opacity=0)
    p.path(arc_d(cx, cy + 2, 30, 17, 200, 340), "none", line=outline(icing), width=3)


@A(B + "muffin", "Muffin", "muffin")
def muffin(p):
    case, top = "#5c8fd6", "#b8743a"
    shadow(p, 128, 170)
    f0_case(p, 128, 138, 222, 62, 46, case)
    d = smooth([(54, 146), (40, 120), (62, 82), (128, 58), (194, 82), (216, 120), (202, 146), (150, 154), (106, 154)])
    _body(p, d, top, (128, 108, 86, 50), dark=-.25, gloss=0)
    with _clip(p, d):
        for x, y, r in [(70, 114, 18), (150, 90, 16), (110, 126, 14), (182, 126, 15)]:
            p.path(smooth(lumpy(x, y, r, r * .7, 9, .12, seed=x)), shade(top, .15), line=False)
    for x, y in [(88, 96), (132, 76), (172, 104), (120, 118), (66, 128), (198, 130), (148, 136), (100, 140)]:
        p.circle(x, y, 9, "#3f3f8f")
        p.circle(x - 3, y - 3, 2.4, "#9fa8e0", line=False)


@A(B + "layer-cake", "Layer cake", "cake")
def layer_cake(p):
    icing, sponge, cream, jam = "#f8d0dc", "#f2c46b", "#fffaf0", "#d0384c"
    shadow(p, 128, 230, y=214)
    p.oval(128, 206, 116, 28, "#e9ecef")   # cake board / plate
    def face(p, fd, CRH):
        C, R, h = CRH
        f0_layers(p, C, R, h, [(0, 10, icing), (10, 34, sponge), (34, 42, cream), (42, 46, jam), (46, 70, sponge), (70, 78, cream), (78, 82, jam), (82, 120, sponge)])
    f0_cut_cylinder(p, 128, 104, 104, 42, 96, 58, 112, icing, shade(icing, .3), sponge, face_fn=face, face2=sponge)
    # cream rosettes round the top, a cherry in the middle
    for a in range(0, 360, 36):
        if 58 <= a % 360 <= 112: continue
        x, y = 128 + 84 * math.cos(math.radians(a)), 104 + 32 * math.sin(math.radians(a))
        if 50 < a < 125: continue
        p.circle(x, y - 6, 9, cream)
        p.stroke("M%s,%s l4,4" % (f(x - 4), f(y - 9)), shade(cream, -.2), 1.8)
    p.stroke("M126,84 C124,70 132,60 142,56", "#4b7a2a", 3.5)
    p.circle(124, 90, 13, "#c4122c")
    p.circle(120, 86, 3.5, WHITE, line=False, opacity=.8)


@A(B + "fruit-tart", "Fruit tart", "tart")
def fruit_tart(p):
    pastry = "#dca55c"
    shadow(p, 128, 236, y=212)
    cx, cy, rx, ry = 128, 150, 112, 46
    # fluted wall: a scalloped band
    n = 26
    outer = [(cx + rx * math.cos(2 * math.pi * i / (2 * n)) * (1.04 if i % 2 else .98), cy + ry * math.sin(2 * math.pi * i / (2 * n)) * (1.04 if i % 2 else .98)) for i in range(2 * n)]
    wall = f0_tub_d(cx, cy, cy + 32, rx * 1.01, rx * .95, tilt=ry / rx)
    p.path(wall, shade(pastry, -.2))
    with clipd(p, wall):
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(x), f(cy), f(cx + (x - cx) * .95), f(cy + 80)) for x in (cx - rx + 2 * rx * i / n for i in range(n + 1))), shade(pastry, -.38), 2.2)
    p.path(wall, "none", line=outline(pastry))
    rim = p.shape(outer, pastry, t=.7)
    top = p.oval(cx, cy - 2, rx - 14, ry - 8, "#f6e0a8")
    # fruit: strawberry halves, kiwi slices, blueberries, glazed
    with _clip(p, top):
        for x, y in [(70, 140), (186, 140), (128, 124)]:
            p.circle(x, y, 22, "#7cb342", line="#4e7a24")
            p.circle(x, y, 13, "#c5e1a5", line=False)
            p.circle(x, y, 9, "none", line="#1b1b1b", width=2.4)
            p.raw('<circle cx="%s" cy="%s" r="9" fill="none" stroke="#c5e1a5" stroke-width="3" stroke-dasharray="2.5 4.5"/>' % (f(x), f(y)))
        for x, y, r in [(100, 160, -20), (156, 162, 20), (128, 150, 0), (64, 162, -40), (192, 164, 40), (98, 128, -10), (158, 126, 10)]:
            p.leaf((x, y + 14), (x + r * .3, y - 14), 26, "#e53935", line="#8e1b1b", width=2.4)
            p.leaf((x, y + 10), (x + r * .3, y - 8), 12, "#ffab91", line=False)
        for x, y in [(116, 176), (140, 178), (84, 178), (172, 180), (128, 104), (44, 150), (212, 150)]:
            p.circle(x, y, 7, "#3949ab", line="#1a237e", width=2)
        p.oval(92, 118, 30, 6, WHITE, rot=-8, line=False, opacity=.4)
    p.path(top, "none", line=outline(pastry), width=2.4)


@A(B + "apple-pie", "Apple pie", "pie")
def apple_pie(p):
    dish, crust, filling = "#3f6fb5", "#e0a554", "#b45f1e"
    shadow(p, 128, 236, y=214)
    cx, cy = 128, 140
    f0_tub(p, cx, cy + 8, 200, 116, 96, dish, rim=shade(dish, .2), sheen=True)
    # the pie: crimped edge round a lattice
    n = 22
    edge = [(cx + 106 * math.cos(math.pi * i / n) * (1.0 if i % 2 else .95), cy + 40 * math.sin(math.pi * i / n) * (1.0 if i % 2 else .95)) for i in range(2 * n)]
    p.shape(edge, crust, t=.8)
    top = p.oval(cx, cy, 86, 30, filling)
    with _clip(p, top):
        for i in range(-3, 4):
            x = cx + i * 26
            p.path(poly([(x - 8, cy - 40), (x + 8, cy - 40), (x + 8, cy + 40), (x - 8, cy + 40)]), crust, line=outline(crust), width=2.2)
        for j in range(-1, 2):
            y = cy + j * 17
            # under/over: horizontal strips broken where they go under every second vertical
            for i in range(-4, 4):
                x0 = cx + i * 26 + 8
                if (i + j) % 2: p.path(rect_d(x0 - 16, y - 5.5, 42, 11), crust, line=outline(crust), width=2.2)
                else: p.path(rect_d(x0 + 1, y - 5.5, 16, 11), crust, line=outline(crust), width=2.2)
    p.path(top, "none", line=outline(crust), width=2.4)
    oval(p, 86, 130, 14, 4, WHITE, rot=-10, line=False, opacity=.35)


@A(B + "cinnamon-bun", "Cinnamon bun")
def cinnamon_bun(p):
    dough, cin = "#d79a52", "#8a4a1e"
    shadow(p, 128, 220, y=214)
    cx, cy = 128, 140
    p.path(smooth(lumpy(cx, cy + 26, 100, 56, 14, .03, seed=3)), shade(dough, -.2))
    top = p.path(smooth(lumpy(cx, cy, 100, 56, 14, .03, seed=3)), dough)
    # the spiral of cinnamon
    pts = []
    for i in range(80):
        t = i / 79 * 3.1 * 2 * math.pi
        r = 6 + t / (3.1 * 2 * math.pi) * 86
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t) * .56))
    with _clip(p, top):
        p.stroke(smooth(pts, closed=False), cin, 9)
        p.stroke(smooth(pts, closed=False), shade(cin, .3), 3)
    # white glaze drizzle across it
    glaze = smooth([(44, 120), (90, 98), (70, 136), (130, 104), (110, 160), (176, 112), (150, 172), (210, 136)], closed=False)
    p.stroke(glaze, "#cfc7bd", 12)
    p.stroke(glaze, WHITE, 8)


@A(B + "flatbread", "Flatbread")
def flatbread(p):
    col = "#ebc47e"
    shadow(p, 128, 236, y=208)
    cx, cy = 128, 158
    p.path(smooth(lumpy(cx, cy + 12, 112, 52, 16, .03, seed=8)), shade(col, -.25))
    top = p.path(smooth(lumpy(cx, cy, 112, 52, 16, .03, seed=8)), col)
    with _clip(p, top):
        r = random.Random(11)
        for i in range(18):
            x, y = cx + r.uniform(-95, 95), cy + r.uniform(-40, 40)
            if ((x - cx) / 100) ** 2 + ((y - cy) / 46) ** 2 > 1: continue
            s = r.uniform(.6, 1.2); a = r.uniform(-20, 20)
            p.oval(x, y, 12 * s, 6 * s, "#a8612a", rot=a, line=False, opacity=.9)
            p.oval(x - 1, y - 1, 6 * s, 3 * s, "#5c3214", rot=a, line=False)
        p.oval(cx - 30, cy - 26, 34, 7, WHITE, rot=-6, line=False, opacity=.3)
    p.path(top, "none", line=outline(col))


# ---- meat and fish -----------------------------------------------------------------------------------------------------------
M = "food/meat-fish/"
RAW, RAW_D, FAT = "#c8323c", "#8e1f2a", "#f7e9dc"


@A(M + "steak", "Steak", "steak")
def steak(p):
    shadow(p, 128, 230, y=210)
    out = [(22, 150), (40, 104), (100, 84), (170, 90), (226, 116), (236, 160), (200, 190), (130, 196), (60, 188)]
    p.shape([(x, y + 16) for x, y in out], RAW_D)
    # the fat rim along the top-left edge
    fat = p.shape(out, FAT)
    meat = p.shape([(46, 154), (60, 114), (106, 100), (168, 104), (214, 124), (218, 160), (190, 180), (128, 184), (70, 178)], RAW, line=outline(RAW))
    with _clip(p, meat):
        for pts in [[(70, 130), (110, 140), (140, 124)], [(120, 160), (160, 150), (196, 160)], [(90, 168), (110, 158)], [(160, 120), (190, 136)]]:
            p.stroke(smooth(pts, closed=False), "#f2c9c4", 3.2, .9)
        p.oval(100, 120, 26, 7, WHITE, rot=-10, line=False, opacity=.3)


@A(M + "minced-meat", "Minced meat", "mince")
def minced_meat(p):
    shadow(p, 128, 232, y=214)
    well = f0_tray(p, 128, 160, 110, 46, 14, "#2f3236")
    mince = "#d9566a"
    heap = p.shape([(36, 174), (40, 140), (80, 124), (128, 120), (176, 124), (216, 140), (220, 174), (176, 190), (80, 190)], mince)
    with _clip(p, heap):
        r = random.Random(4)
        for i in range(40):
            x, y = r.uniform(34, 222), r.uniform(118, 192)
            a = r.uniform(0, math.pi)
            p.stroke("M%s,%s q%s,%s %s,%s" % (f(x), f(y), f(4 * math.cos(a) + 3), f(4 * math.sin(a) - 3), f(8 * math.cos(a)), f(8 * math.sin(a))),
                     shade(mince, -.25) if i % 3 else "#f4b2bb", 2.6)
    f0_film(p, rect_d(18, 114, 220, 92, 18), (128, 160, 110, 46))
    p.path(rect_d(18, 114, 220, 92, 18), "none", line="#c4d3dc", width=2)


@A(M + "pork-chop", "Pork chop", "chop")
def pork_chop(p):
    pork, under, bone = "#f2aaa6", "#e3b49a", "#f6efe2"
    shadow(p, 128, 230, y=212)
    # an oval chop lying flat: a broad creamy fat band along the top edge, pale pink meat, a comma of rib bone at the
    # right end; the cut side below pale tan (not the steak's dark red)
    # a kidney-shaped chop: a broad fat band along the top edge, pale pink meat below, the rib bone a small comma at the
    # right end, inside the outline
    out = [(24, 170), (30, 128), (70, 100), (130, 92), (190, 100), (228, 124), (234, 156), (210, 174), (172, 170), (140, 182), (96, 196), (48, 194)]
    p.shape([(x, y + 12) for x, y in out], under)
    fat = p.shape(out, FAT)
    with _clip(p, fat):
        p.shape([(10, 146), (40, 134), (100, 124), (160, 122), (214, 134), (250, 150), (250, 230), (10, 230)], pork, line=outline(pork))
        p.oval(84, 150, 26, 7, WHITE, rot=-6, line=False, opacity=.35)
        p.stroke(smooth([(60, 176), (100, 164), (140, 172)], closed=False), shade(pork, .3), 3)
        p.stroke(smooth([(50, 118), (110, 104), (180, 110)], closed=False), WHITE, 4, .6)
    p.path(fat, "none", line=outline(pork))
    p.shape([(194, 132), (214, 130), (222, 146), (212, 160), (190, 168), (170, 168, 0), (186, 156), (192, 146)], bone, line=shade(bone, -.45))
    p.circle(208, 144, 5, shade(bone, -.12), line=False)


def _sausage(p, a, b, w, col):
    """one sausage: a capsule, its underside in shade, a long highlight on top"""
    d = f0_capsule_d(a, b, w)
    pid = _ref(p, d)
    use(p, pid, shade(col, -.22), line=outline(col))
    with clip_ref(p, pid):
        use(p, pid, col, transform="translate(0 -7)")
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
        nx, ny = dy / L * w * .22, -dx / L * w * .22
        p.stroke("M%s,%s L%s,%s" % (f(a[0] + nx + dx * .08), f(a[1] + ny + dy * .08 - 4), f(b[0] + nx - dx * .08), f(b[1] + ny - dy * .08 - 4)), WHITE, 5, .45)
    use(p, pid, "none", line=outline(col))


@A(M + "sausages", "Sausages", "sausage")
def sausages(p):
    col = "#c8673f"
    shadow(p, 128, 236, y=224)
    w = 44
    xs = [(30, 66), (110, 146), (190, 226)]
    y = lambda x: 204 + 7 * math.sin((x - 26) / 200 * 2 * math.pi)
    links = [((a, y(a)), (b, y(b))) for a, b in xs]
    # the pinched twist of casing between links: a narrow neck with two crossing creases
    for (a0, b0), (a1, b1) in zip(links, links[1:]):
        m = ((b0[0] + a1[0]) / 2, (b0[1] + a1[1]) / 2)
        p.path(f0_capsule_d((m[0] - 14, m[1]), (m[0] + 14, m[1]), 9), shade(col, -.15))
    for a, b in links:
        _sausage(p, a, b, w, col)
    for (a0, b0), (a1, b1) in zip(links, links[1:]):
        m = ((b0[0] + a1[0]) / 2, (b0[1] + a1[1]) / 2)
        p.path(smooth([(m[0] - 6, m[1] - 7), (m[0], m[1] - 2, 0), (m[0] + 6, m[1] - 7), (m[0] + 6, m[1] + 7), (m[0], m[1] + 2, 0), (m[0] - 6, m[1] + 7)], t=.6), shade(col, -.1), width=2.2)


@A(M + "salami", "Salami", "salami")
def salami(p):
    skin, meat = "#8a3a2c", "#b8323a"
    shadow(p, 128, 232, y=222)
    # the log lying slightly diagonal, its cut end at the right showing the red with fat dots
    d = p.path(f0_capsule_d((30, 156), (186, 128), 64), skin)
    f0_speckle(p, d, (100, 142, 80, 34), 40, 3.2, "#efe5dc", seed=7, opacity=.75, rx=6)
    p.stroke("M24,148 C14,140 12,126 20,118", "#cfc1a8", 3)   # string loop
    cut = p.oval(186, 128, 14, 32, meat, rot=-10)
    f0_speckle(p, cut, (186, 128, 12, 30), 16, 2.4, FAT, seed=3)
    # slices fanned in front
    for x, y in [(130, 200), (172, 198), (214, 194)]:
        s = p.oval(x, y, 30, 18, meat, line=outline(skin))
        p.oval(x, y, 30, 18, "none", line=skin, width=3)
        f0_speckle(p, s, (x, y, 27, 16), 12, 2.6, FAT, seed=x)


@A(M + "ham", "Ham", "ham")
def ham(p):
    glaze, pink = "#c56b3c", "#f19aa4"
    shadow(p, 128, 236)
    # the leg: a pear shape lying, the shank (with bone) to the right
    out = [(30, 170), (40, 110), (90, 76), (148, 86), (190, 116), (226, 134), (236, 160), (222, 186), (180, 196), (96, 214), (46, 206)]
    d = p.shape(out, glaze)
    with _clip(p, d):
        p.shape([(100, 214), (180, 200), (230, 170), (250, 240), (60, 240)], shade(glaze, -.18), line=False)
        for i in range(-4, 6):
            p.stroke("M%s,60 l60,160" % (i * 30 + 40), shade(glaze, -.22), 2.2, .7)
            p.stroke("M%s,60 l-60,160" % (i * 30 + 120), shade(glaze, -.22), 2.2, .7)
        for x in range(50, 230, 30):
            p.circle(x + 10, 110 + (x % 40), 3, "#3a2010", line=False)
    p.path(d, "none", line=outline(glaze))
    # the cut face on the left: fat rim, pink meat, a round bone section
    p.oval(70, 152, 46, 62, FAT, rot=8)
    p.oval(72, 152, 38, 54, pink, line=False, rot=8)
    p.oval(78, 150, 9, 10, "#f3ead8", line="#c9b48f", width=2)
    p.oval(58, 128, 10, 18, WHITE, rot=8, line=False, opacity=.3)
    # bone knob at the shank
    p.circle(238, 156, 11, "#f3ead8")


@A(M + "bacon", "Bacon", "bacon")
def bacon(p):
    meat, fat = "#cf4a4f", "#f7dccf"
    shadow(p, 128, 236)
    for i, y in enumerate((128, 160, 192)):
        x0, x1 = 16 + i * 8, 228 + i * 6
        top = [(x0 + (x1 - x0) * k / 8, y - 18 + (6 if k % 2 else -6)) for k in range(9)]
        bot = [(x0 + (x1 - x0) * k / 8 + 4, y + 18 + (6 if k % 2 else -6)) for k in range(9)]
        d = smooth(top + list(reversed(bot)), t=.8)
        pid = _ref(p, d)
        use(p, pid, shade(meat, -.3), line=outline(meat), transform="translate(0 7)")
        use(p, pid, meat)
        with clip_ref(p, pid):
            for k, (o, w) in enumerate([(-10, 6), (2, 4), (12, 5)]):
                p.stroke(smooth([(x, yy + 18 + o) for x, yy in top], closed=False), fat, w)
            p.stroke(smooth([(x, yy + 6) for x, yy in top], closed=False), shade(meat, .25), 3, .6)
        use(p, pid, "none", line=outline(meat))


def _drumstick(p, base, tip, col, r=44, bone=True):
    """a drumstick: the meaty bulb at base, the bone end poking out at tip (bone=False: a raw leg, the skin to the end)"""
    bx, by = base; tx, ty = tip
    ux, uy = tx - bx, ty - by; L = math.hypot(ux, uy); ux /= L; uy /= L
    if bone:
        p.path(f0_capsule_d(base, tip, 6, 18), "#f3ead8")
        knob = (tx + ux * 4, ty + uy * 4)
        p.circle(knob[0] - uy * 7, knob[1] + ux * 7, 9, "#f3ead8")
        p.circle(knob[0] + uy * 7, knob[1] - ux * 7, 9, "#f3ead8")
        p.path(f0_capsule_d((tx - ux * 6, ty - uy * 6), (tx - ux * 2, ty - uy * 2), 18), "#f3ead8", line=False)
    else:
        p.path(f0_capsule_d(base, (tx - ux * 14, ty - uy * 14), 14, 16), shade(col, -.06))
    nk = (bx + ux * L * .62, by + uy * L * .62)
    nx, ny = -uy, ux
    pts = [(nk[0] + nx * 11, nk[1] + ny * 11), (bx + ux * r * .3 + nx * r * .95, by + uy * r * .3 + ny * r * .95), (bx - ux * r * .55 + nx * r * .7, by - uy * r * .55 + ny * r * .7),
           (bx - ux * r, by - uy * r), (bx - ux * r * .55 - nx * r * .7, by - uy * r * .55 - ny * r * .7), (bx + ux * r * .3 - nx * r * .95, by + uy * r * .3 - ny * r * .95),
           (nk[0] - nx * 11, nk[1] - ny * 11)]
    d = smooth(pts)
    _body(p, d, col, (bx, by, r, r), dark=-.28, gloss=.55, off=(-.1, -.15))
    return d


@A(M + "chicken-drumstick", "Chicken drumstick", "drumstick")
def chicken_drumstick(p):
    shadow(p, 128, 210)
    d = _drumstick(p, (96, 162), (214, 72), "#c9782f", r=72)
    f0_speckle(p, d, (96, 162, 60, 50), 24, 2, "#7a3b12", seed=5, opacity=.6)


def _chicken(p, skin, roast=True):
    cx, cy = 128, 152
    # legs behind, then the body, then the near leg
    body_pts = [(26, 156), (40, 112), (96, 88), (164, 92), (216, 124), (228, 160), (200, 196), (128, 210), (56, 198)]
    _drumstick(p, (174, 122), (214, 62), shade(skin, -.06), r=34, bone=roast)
    d = smooth(body_pts)
    _body(p, d, skin, (128, 150, 100, 60), dark=-.25, gloss=.5 if roast else .25, off=(-.05, -.2))
    # wing tucked at the left, breast line
    p.shape([(40, 150), (58, 124), (92, 132), (88, 166), (58, 176)], shade(skin, -.08))
    p.stroke(smooth([(112, 96), (128, 130), (124, 176)], closed=False), shade(skin, -.3), 2.6)
    _drumstick(p, (150, 160), (222, 92), skin, r=40, bone=roast)
    return d


@A(M + "roast-chicken", "Roast chicken")
def roast_chicken(p):
    shadow(p, 128, 236, y=226)
    p.oval(128, 208, 116, 22, "#e8e8e8")     # platter
    p.oval(128, 204, 104, 16, "#f6f6f6", line=False)
    d = _chicken(p, "#c87a2c")
    f0_speckle(p, d, (110, 130, 90, 50), 30, 1.8, "#6b3410", seed=12, opacity=.5)
    for x, y in [(34, 210), (222, 212), (60, 214)]:
        p.leaf((x, y), (x + 12, y - 14), 9, LEAF)


@A(M + "raw-chicken", "Whole chicken")
def raw_chicken(p):
    shadow(p, 128, 236, y=226)
    well = f0_tray(p, 128, 198, 116, 26, 12, "#f4f4f4")
    d = _chicken(p, "#f6d6bd", roast=False)
    f0_speckle(p, d, (128, 150, 100, 60), 50, 1.4, "#e2b597", seed=13)
    f0_film(p, rect_d(10, 90, 236, 132, 20), (128, 156, 118, 66))


@A(M + "fish-fillet", "Fish fillet", "fillet")
def fish_fillet(p):
    sal = "#f58a5c"
    shadow(p, 128, 230, y=214)
    out = [(18, 176, 0), (60, 140), (130, 120), (200, 118), (238, 140), (230, 176), (170, 196), (90, 198)]
    p.shape([(x, y + 12) for x, y, *_ in out], "#8e9aa6")          # silver skin beneath
    d = p.shape(out, sal)
    with _clip(p, d):
        p.shape([(10, 200), (90, 186), (170, 182), (240, 160), (250, 230), (10, 230)], shade(sal, -.14), line=False)
        for i in range(9):
            x = 44 + i * 22
            p.stroke(smooth([(x - 14, 132), (x + 4, 156), (x - 8, 192)], closed=False), "#ffe3d3", 3.2)
        p.oval(150, 136, 40, 7, WHITE, rot=-4, line=False, opacity=.35)
    p.path(d, "none", line=outline(sal))


@A(M + "whole-fish-ice", "Fish on ice")
def whole_fish_ice(p):
    ice = "#dff3fb"
    shadow(p, 128, 210, y=226)
    # a heap of crushed ice
    r = random.Random(3)
    p.shape([(30, 224), (40, 184), (80, 162), (128, 156), (180, 162), (218, 184), (226, 224)], ice, line="#86aebf")
    for i in range(26):
        x, y = r.uniform(46, 212), r.uniform(178, 218)
        p.path(regular_d_(x, y, r.uniform(5, 9), r.uniform(0, 90)), "#ffffff" if i % 2 else "#c3e5f3", line="#86aebf", width=1.6)
    # the fish
    f0_fish(p, 22, 232, 142, 60, "#5f7d93", "#dfe7ec")
    with p.group():
        p.stroke("M80,128 L190,124", WHITE, 3, .6)
    # a lemon slice at the front right
    p.circle(190, 198, 20, "#f5d33a")
    p.circle(190, 198, 15, "#fbeb8a", line=False)
    for k in range(8):
        a = 2 * math.pi * k / 8
        p.stroke("M190,198 l%s,%s" % (f(13 * math.cos(a)), f(13 * math.sin(a))), "#fff7d0", 2)


def _prawn(p, cx, cy, s, rot, col="#f07a5a"):
    """a cooked prawn curled into a C: the head at the upper right, the body round the bottom, the tail fan at the left;
    the short feelers sweep back up over the head (they stay inside the frame)"""
    with p.group("translate(%s %s) rotate(%s) scale(%s)" % (f(cx), f(cy), f(rot), f(s))):
        R = 28
        ang = [-50 + i * 30 for i in range(9)]                       # -50 (head) .. 190 (tail)
        spine = [(R * math.cos(math.radians(a)), R * .9 * math.sin(math.radians(a))) for a in ang]
        w = [21, 23, 23, 22, 20, 17, 14, 11, 7]
        ol = outline(col)
        hx, hy = spine[0]
        p.stroke("M%s,%s C%s,%s %s,%s %s,%s" % (f(hx + 8), f(hy - 8), f(hx + 22), f(hy - 30), f(hx + 4), f(hy - 46), f(hx - 18), f(hy - 50)), ol, 2.6)
        p.stroke("M%s,%s C%s,%s %s,%s %s,%s" % (f(hx + 4), f(hy - 10), f(hx + 10), f(hy - 30), f(hx - 8), f(hy - 40), f(hx - 30), f(hy - 38)), ol, 2.6)
        tx, ty = spine[-1]
        p.shape([(tx + 2, ty + 2), (tx - 22, ty - 18, 0), (tx - 12, ty - 2), (tx - 24, ty + 12, 0)], shade(col, -.05), t=.5)
        d = sweep_d(spine, w)
        pid = _ref(p, d)
        use(p, pid, col, line=ol)
        with clip_ref(p, pid):
            use(p, pid, shade(col, .25), transform="translate(-2 -2) scale(.86)")
            p.stroke(" ".join("M%s,%s L%s,%s" % (f(x * .5), f(y * .5), f(x * 1.7), f(y * 1.7)) for x, y in spine[2:8]), shade(col, -.25), 2.6)
        use(p, pid, "none", line=ol)
        p.circle(hx + 9, hy - 1, 3.4, "#1d1a18", line=False)
        p.stroke(" ".join("M%s,%s l%s,%s" % (f(x * .66), f(y * .66), f(-x * .3), f(-y * .3)) for x, y in spine[2:5]), ol, 2.2)


@A(M + "prawns", "Prawns", "prawn")
def prawns(p):
    shadow(p, 128, 226)
    _prawn(p, 74, 182, 1.28, -4)
    _prawn(p, 172, 182, 1.28, 4, "#ef6c4a")
    _prawn(p, 122, 124, 1.22, 0, "#f4896c")


MUSSEL, MUSSEL_SHEEN = "#24263a", "#7a6aa8"


def _shell_d(L=46, W=19):
    """a mussel valve: pointed hinge at the origin, the broad round end at +x (L long, W half-wide)"""
    return smooth([(0, 0, 0), (L * .3, -W * .8), (L * .72, -W), (L, -W * .45), (L * 1.02, W * .2), (L * .78, W * .75), (L * .4, W * .55)])


def _mussel(p, x, y, rot, s=1.0):
    """a closed mussel, hinge at (x, y), pointing along rot degrees"""
    with p.group("translate(%s %s) rotate(%s) scale(%s)" % (f(x), f(y), f(rot), f(s))):
        if not hasattr(p, "_shell"): p._shell = _ref(p, _shell_d())
        use(p, p._shell, MUSSEL, line="#0e0f1a")
        with clip_ref(p, p._shell):
            p.stroke(smooth([(6, -6), (24, -14), (44, -10)], closed=False), MUSSEL_SHEEN, 5, .8)
            p.stroke(smooth([(8, 4), (28, 6), (46, 2)], closed=False), "#3a3d5a", 2.4)
            p.oval(26, -10, 7, 2.5, WHITE, rot=-12, line=False, opacity=.55)


def _mussel_open(p, x, y, rot, s=1.0):
    """an open mussel butterflied flat: two valves joined at the hinge (x, y), the orange flesh in each"""
    with p.group("translate(%s %s) rotate(%s) scale(%s)" % (f(x), f(y), f(rot), f(s))):
        for a in (-24, 24):
            with p.group("rotate(%s)" % a):
                if not hasattr(p, "_shell"): p._shell = _ref(p, _shell_d())
                use(p, p._shell, "#9aa6c6", line="#0e0f1a")                         # the dark rim round the pearly inside
                p.path(smooth([(5, 0, 0), (16, -12), (34, -14), (42, -5), (40, 8), (24, 9)]), "#dfe4f0", line=False)
                p.path(smooth([(8, 0, 0), (18, -9), (32, -10), (38, -3), (34, 6), (20, 6)]), "#f2994a", line="#b5561a", width=2)


@A(M + "mussels", "Mussels", "mussel")
def mussels(p):
    shadow(p, 128, 210, y=224)
    closed = [(40, 200, -15), (92, 214, 8), (150, 212, -170), (214, 198, 200), (60, 166, -40), (120, 176, 20), (176, 170, -150),
              (100, 140, -10), (164, 132, 190), (130, 112, 70)]
    p.raw('<g transform="translate(128 226) scale(1.4) translate(-128 -226)">')
    for x, y, r in closed:
        _mussel(p, x, y, r, 1.25)
    _mussel_open(p, 64, 186, -8, 1.05)
    _mussel_open(p, 150, 156, 12, 1.05)
    p.raw("</g>")


@A(M + "smoked-fish", "Smoked fish")
def smoked_fish(p):
    shadow(p, 128, 228, y=226)
    cy = 190
    with p.group("translate(0 %s) scale(1 .8) translate(0 %s)" % (cy, -cy)):
        d = f0_fish(p, 16, 240, cy, 72, "#8a5a1e", "#e0a642", fin="#9a6524")
        with _clip(p, d):
            p.stroke(" ".join("M%s,%s q8,14 0,28" % (80 + i * 18, cy - 30) for i in range(8)), "#4a2c0c", 3, .8)
            p.stroke("M60,%s L200,%s" % (cy + 10, cy + 6), "#f7d488", 4, .7)
            p.stroke(smooth([(52, cy - 14), (120, cy - 28), (200, cy - 22)], closed=False), WHITE, 6, .45)
            p.oval(176, cy - 18, 14, 4, WHITE, rot=-6, line=False, opacity=.7)
            p.oval(96, cy + 14, 18, 3, WHITE, line=False, opacity=.35)


# ---- dairy and eggs --------------------------------------------------------------------------------------------------------
D = "food/dairy-eggs/"
EGG_B, EGG_W = "#d9a06a", "#f6f0e4"
YOLK = "#f7b51e"


@A(D + "eggs", "Eggs", "egg")
def eggs(p):
    shadow(p, 128, 226)
    for cx, col in ((66, EGG_B), (190, EGG_W)):
        d = f0_egg_d(cx, 168, 40)
        _body(p, d, col, (cx, 168, 40, 50), dark=-.18, gloss=.6)
    # the middle egg cracked open at the top: a jagged rim, the yolk inside
    cx, cy, r = 128, 178, 44
    zig = [(cx + r * .96 - i * r * 1.92 / 8, cy - 26 + (8 if i % 2 else 0)) for i in range(9)]
    shell = smooth([(cx - r * .96, cy - 26, 0), (cx - r, cy + 6), (cx - r * .74, cy + 34), (cx, cy + 46), (cx + r * .74, cy + 34), (cx + r, cy + 6), (cx + r * .96, cy - 26, 0)], closed=False)
    d = shell + " " + " ".join("L%s,%s" % (f(x), f(y)) for x, y in zig) + " Z"
    p.oval(cx, cy - 22, r * .94, 12, "#fff7e8", line=outline(EGG_B))        # the white inside
    p.circle(cx, cy - 26, 18, YOLK)
    p.circle(cx - 5, cy - 31, 5, WHITE, line=False, opacity=.7)
    _body(p, d, EGG_B, (cx, cy, r, 40), dark=-.18, gloss=0)


@A(D + "egg-box", "Egg box")
def egg_box(p):
    pulp = "#a9a59c"
    shadow(p, 128, 240, y=226)
    # the lid open behind, standing up: domed bumps along its top
    p.path(rect_d(26, 70, 204, 80, 12), shade(pulp, .08))
    with _clip(p, rect_d(26, 70, 204, 80, 12)):
        for x in (60, 128, 196):
            p.stroke(arc_d(x, 110, 28, 26, 180, 360), shade(pulp, -.15), 3)
    # the tray: a box in 3/4 with six eggs in two rows
    p.poly([(14, 150), (242, 150), (232, 222), (24, 222)], pulp)
    with _clip(p, poly([(14, 150), (242, 150), (232, 222), (24, 222)])):
        for x in (54, 128, 202):
            p.stroke(arc_d(x, 222, 30, 36, 180, 360), shade(pulp, -.2), 3)
    for row, (y, r) in enumerate(((140, 26), (160, 30))):
        for i, x in enumerate((56, 128, 200) if row == 0 else (52, 128, 204)):
            col = EGG_B if (i + row) % 2 else EGG_W
            d = f0_egg_d(x + (6 if row == 0 else 0), y - r * .5, r)
            _body(p, d, col, (x, y - r * .5, r, r * 1.2), dark=-.18, gloss=.55)
        p.poly([(14, y + 12 + row * 6), (242, y + 12 + row * 6), (240, y + 26 + row * 6), (16, y + 26 + row * 6)], shade(pulp, -.06 * row), width=2.4)


@A(D + "milk-carton", "Milk carton", "milk")
def milk_carton(p):
    blue, white = "#2f6fc9", "#ffffff"
    shadow(p, 140, 160)
    fd, sd, rd = f0_carton(p, 68, 82, 112, 144, 30, 18, 46, white, shade(blue, -.1), roof="#e9f0fa")
    with _clip(p, fd):
        # a blue wave across the lower front, a glass of milk + a drop above it
        p.path(f0_wave_d(60, 190, 160, 8, 4) + " L190,240 L60,240 Z", blue, line=False)
        p.path("M124,108 C134,122 140,130 140,138 C140,148 132,154 124,154 C116,154 108,148 108,138 C108,130 114,122 124,108 Z", "#7fb0ec", line="#2f6fc9", width=2.4)
        p.stroke(f0_wave_d(60, 190, 178, 6, 4, 2), "#7fb0ec", 4)
    p.path(fd, "none", line=outline(blue))
    with _clip(p, rd):
        p.path(poly([(60, 82), (200, 82), (200, 64), (60, 64)]), blue, line=False)
    p.path(rd, "none", line=outline(blue))
    p.path(sd, "none", line=outline(blue))


@A(D + "milk-bottle", "Milk bottle")
def milk_bottle(p):
    glass, milk = "#d7e6ee", "#fbfbf6"
    shadow(p, 128, 120)
    out = [(100, 40, 0), (156, 40, 0), (156, 56), (152, 78), (176, 122), (182, 150), (182, 214), (176, 226, 0), (80, 226, 0), (74, 214), (74, 150), (80, 122), (104, 78), (100, 56)]
    d = p.shape(out, glass, line="#7a95a6", t=.5)
    with _clip(p, d):
        p.shape([(60, 96), (196, 96), (196, 240), (60, 240)], milk, line=False, t=0)
        p.path(f0_wave_d(60, 196, 96, 2, 3), "none", line="#cfd8dc", width=2)
        p.path(poly([(150, 96), (200, 96), (200, 240), (166, 240)]), "#e4e6e2", line=False)
        p.path(poly([(88, 80), (100, 80), (96, 220), (86, 220)]), WHITE, line=False, opacity=.8)
    p.path(d, "none", line="#7a95a6")
    # the foil cap, crimped over the lip
    p.path(rect_d(96, 26, 64, 24, (10, 10, 4, 4)), "#b8bec4")
    p.path(poly([(102, 38), (154, 38), (154, 30), (102, 30)]), "#e6eaee", line=False)
    for x in range(104, 156, 8):
        p.stroke("M%s,42 l0,8" % x, "#7d858c", 1.6)


@A(D + "cheese-wedge", "Cheese wedge", "cheese")
def cheese_wedge(p):
    yel = "#f4c430"
    shadow(p, 128, 226)
    # a wedge seen 3/4: the triangular top, the cut side front-left, the rind (arc) at the back right
    A_, B_, C_ = (18, 176), (214, 124), (238, 168)     # top: point, rind left, rind right
    h = 52
    front = p.poly([A_, C_, (C_[0], C_[1] + h), (A_[0], A_[1] + h)], yel)
    rind = p.poly([C_, B_, (B_[0], B_[1] + h)], shade(yel, -.25))
    p.poly([C_, (B_[0], B_[1] + h), (C_[0], C_[1] + h)], "#e0a82a")
    top = p.poly([A_, B_, C_], shade(yel, .25))
    for d, holes in ((front, [(70, 200, 10, 7), (130, 212, 13, 9), (196, 196, 9, 12), (106, 224, 6, 4), (170, 230, 7, 5)]),
                     (top, [(140, 146, 10, 4), (190, 140, 7, 3), (90, 164, 6, 2.6)])):
        with _clip(p, d):
            for x, y, rx, ry in holes:
                p.oval(x, y, rx, ry, shade(yel, -.18), line=shade(yel, -.35), width=2)
                p.oval(x - rx * .2, y + ry * .25, rx * .7, ry * .55, shade(yel, -.3), line=False)
    p.stroke("M%s,%s L%s,%s" % (C_[0] - 2, C_[1] + 2, C_[0] - 2, C_[1] + h), "#fff2b0", 3, .6)


@A(D + "cheese-wheel", "Cheese wheel")
def cheese_wheel(p):
    wax, paste = "#c62f2f", "#f6cf4a"
    shadow(p, 128, 240, y=214)
    def face(p, fd, CRH):
        C, R, h = CRH
        f0_layers(p, C, R, h, [(0, 6, paste)])
        for t, dy, r in ((.3, 20, 6), (.6, 34, 4.5), (.75, 16, 5), (.45, 48, 4)):
            x, y = C[0] + (R[0] - C[0]) * t, C[1] + (R[1] - C[1]) * t + dy
            p.oval(x, y, r * 1.3, r, shade(paste, -.25), line=False)
    P = f0_cut_cylinder(p, 128, 128, 112, 46, 66, 70, 116, wax, shade(wax, .12), paste, face_fn=face, face2=shade(paste, -.08))
    # the slice cut off, lying flat in front at the right: a thin wedge, its point to the left, the red rind at the right
    T = [(150, 206), (234, 186), (238, 204)]                   # the top face: point, rind back, rind front
    h = 12
    p.poly([T[0], T[2], (T[2][0], T[2][1] + h), (T[0][0], T[0][1] + h)], shade(paste, -.12))
    p.poly([T[1], T[2], (T[2][0], T[2][1] + h), (T[1][0], T[1][1] + h)], wax)
    p.poly(T, paste)
    p.oval(200, 200, 5, 2.5, shade(paste, -.25), line=False)
    p.oval(178, 203, 4, 2, shade(paste, -.25), line=False)
    p.oval(70, 112, 30, 7, WHITE, rot=-6, line=False, opacity=.3)


@A(D + "butter", "Butter", "butter")
def butter(p):
    but, foil = "#f7dc6f", "#c9ced3"
    shadow(p, 128, 236, y=214)
    # the foil sheet unfolded under the block
    p.poly([(8, 200), (60, 150), (240, 150), (210, 212)], "#dde1e5", width=2.6)
    p.poly([(30, 196), (66, 162), (120, 166), (100, 206)], foil, line=False, opacity=.7)
    # the block in 3/4, its right half still wrapped (gold foil)
    fd, td, sd = p.box(40, 120, 150, 70, 36, 24, but, top=shade(but, .35), side=shade(but, -.12))
    wrap = "#d4a52b"
    p.poly([(124, 120), (190, 120), (226, 96), (160, 96)], shade(wrap, .2))
    p.poly([(190, 120), (226, 96), (226, 166), (190, 190)], shade(wrap, -.15))
    p.path(rect_d(124, 120, 66, 70), wrap)
    with _clip(p, rect_d(124, 120, 66, 70)):
        p.path(poly([(132, 110), (150, 110), (140, 200), (122, 200)]), WHITE, line=False, opacity=.4)
        p.circle(158, 156, 16, "#f3e3a0", line=False)       # a plain sun / cow-less emblem
    # the torn-back edge of the wrapper
    p.path(smooth([(124, 120), (116, 140), (126, 160), (116, 190), (124, 190)], closed=False), "none", line=outline(wrap), width=3)
    # a knife scrape on the top
    p.stroke("M64,112 C80,104 100,104 112,108", shade(but, -.12), 4)


@A(D + "yoghurt", "Yoghurt", "yoghurt")
def yoghurt(p):
    pot, berry = "#ffffff", "#e5395a"
    shadow(p, 128, 160)
    # the foil lid peeled back: hinged along the back of the rim, a sheet leaning back up to the right, its corner curled
    p.path(smooth([(80, 82, 0), (128, 66), (176, 82, 0), (236, 30), (214, 10), (186, 8, 0), (100, 30)], t=.6), "#d6dbe0", line="#7d858c")
    p.path(smooth([(112, 62), (150, 62), (206, 24), (186, 18)], t=.6), "#eef1f3", line=False)
    p.circle(164, 40, 9, berry, line=False, opacity=.8)
    p.oval(226, 18, 12, 7, "#b8bec4", rot=-35, line="#7d858c", width=2)
    wall, op = f0_tub(p, 128, 90, 222, 68, 52, pot, inner="#f8b8c6", rim="#f2f2f2")
    with _clip(p, f0_tub_d(128, 90, 222, 68, 52)):
        p.path(poly([(40, 140), (220, 140), (220, 186), (40, 186)]), berry, line=False)
        p.path(poly([(40, 140), (220, 140), (220, 146), (40, 146)]), "#ffd1db", line=False)
    p.path(f0_tub_d(128, 90, 222, 68, 52), "none", line=outline("#b9c1c6"))
    # a strawberry on the band
    p.path(smooth([(118, 150), (138, 150), (140, 162), (128, 180, 0), (116, 162)]), "#ff6f86", line="#8e1b30", width=2)
    p.leaf((128, 152), (118, 146), 7, LEAF, line=False); p.leaf((128, 152), (138, 146), 7, LEAF, line=False)


@A(D + "cream-pot", "Cream", "cream")
def cream_pot(p):
    tub, lid = "#ffffff", "#5aa0d8"
    shadow(p, 128, 200)
    f0_tub(p, 128, 124, 222, 90, 78, tub, rim="#f4f4f4")
    with _clip(p, f0_tub_d(128, 124, 222, 90, 78)):
        p.path(poly([(30, 168), (226, 168), (226, 200), (30, 200)]), lid, line=False)
        p.path(smooth([(96, 156), (110, 140), (128, 132, 0), (146, 140), (160, 156), (128, 162)]), "#fffdf5", line="#9ab9d0", width=2)
    p.path(f0_tub_d(128, 124, 222, 90, 78), "none", line=outline("#b9c1c6"))
    # the lid on top: a flat disc with a raised rim
    p.oval(128, 124, 96, 30, shade(lid, -.15))
    p.oval(128, 118, 96, 30, lid)
    p.oval(128, 118, 82, 24, shade(lid, .15), line=outline(lid), width=2)
    p.oval(104, 110, 22, 5, WHITE, rot=-6, line=False, opacity=.45)


# ---- sweets ------------------------------------------------------------------------------------------------------------------
S = "food/sweets/"
CHOC, CHOC_D = "#6b3a1f", "#4a2612"


@A(S + "chocolate-bar", "Chocolate bar", "chocolate")
def chocolate_bar(p):
    wrap = "#2a8a5a"
    shadow(p, 128, 230)
    with p.group("translate(128 150) scale(.86) rotate(-22) translate(-133 -140)"):
        # the chocolate (left part, out of the wrapper): a slab with a grid of squares
        p.path(rect_d(20, 92, 120, 96, 6), CHOC_D)
        for i in range(4):
            for j in range(3):
                x, y = 26 + i * 28, 98 + j * 29
                p.path(rect_d(x, y, 24, 25, 3), CHOC, line=outline(CHOC), width=2)
                p.path(poly([(x + 3, y + 3), (x + 21, y + 3), (x + 17, y + 7), (x + 7, y + 7)]), shade(CHOC, .2), line=False)
        # torn silver foil, then the paper wrapper on the right
        p.path(poly([(124, 88), (140, 84), (134, 100), (144, 112), (132, 128), (142, 146), (130, 162), (142, 178), (128, 194), (124, 194)]), "#cdd3d8", line="#7d858c")
        w = p.path(rect_d(130, 84, 116, 112, 4), wrap)
        with _clip(p, w):
            p.path(poly([(130, 150), (246, 120), (246, 160), (130, 196)]), "#f2c14e", line=False)
            p.circle(196, 118, 20, "#ffffff", line=False, opacity=.9)
            p.circle(196, 118, 12, CHOC, line=False)
            p.path(poly([(150, 84), (162, 84), (150, 196), (138, 196)]), WHITE, line=False, opacity=.25)
        p.path(w, "none", line=outline(wrap))


@A(S + "lollipop", "Lollipop", "lollipop")
def lollipop(p):
    shadow(p, 128, 60)
    p.rect(122, 120, 12, 110, "#fafafa", r=4, line="#a9a9a9")
    cx, cy, R = 128, 92, 70
    d = p.circle(cx, cy, R, "#ffffff", line="#b0306a")
    cols = ["#e91e63", "#ffb300", "#1e88e5", "#43a047"]
    p.raw('<g clip-path="url(#lolly)">'); p.defs.append('<clipPath id="lolly"><circle cx="%s" cy="%s" r="%s"/></clipPath>' % (cx, cy, R))
    for k, c in enumerate(cols):
        pts = []
        for i in range(34):
            t = i / 33 * 3 * math.pi
            r = R * t / (3 * math.pi)
            a = t + k * math.pi / 2
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        p.stroke(smooth(pts, closed=False), c, 11)
    p.raw("</g>")
    p.circle(cx, cy, R, "none", line="#b0306a")
    oval(p, cx - 30, cy - 34, 16, 8, WHITE, rot=-40, line=False, opacity=.6)


@A(S + "wrapped-sweets", "Wrapped sweets", "sweet")
def wrapped_sweets(p):
    shadow(p, 128, 236)
    f0_twist(p, 84, 130, 74, 40, "#e53935", rot=-20, band="#ffcdd2")
    f0_twist(p, 176, 130, 74, 40, "#1e88e5", rot=22)
    f0_twist(p, 72, 196, 74, 40, "#fdd835", rot=8)
    f0_twist(p, 180, 198, 74, 40, "#43a047", rot=-8, band="#c8e6c9")
    f0_twist(p, 126, 166, 72, 40, "#8e24aa", rot=-4)


def _bear(p, cx, cy, s, col, rot=0):
    with p.group("translate(%s %s) rotate(%s) scale(%s)" % (f(cx), f(cy), f(rot), f(s))):
        ol = shade(col, -.4)
        parts = [(0, 10, 20, 24), (-16, 28, 9, 9), (16, 28, 9, 9), (-20, 4, 8, 7), (20, 4, 8, 7), (0, -20, 17, 15), (-13, -32, 6, 6), (13, -32, 6, 6)]
        p.raw('<g fill="%s" stroke="%s" stroke-width="3" opacity=".92">' % (col, ol) + "".join(
            '<ellipse cx="%s" cy="%s" rx="%s" ry="%s"/>' % (f(x), f(y), f(rx), f(ry)) for x, y, rx, ry in parts) + "</g>")
        p.raw('<g fill="%s">' % col + "".join('<ellipse cx="%s" cy="%s" rx="%s" ry="%s"/>' % (f(x), f(y), f(rx - 1.5), f(ry - 1.5)) for x, y, rx, ry in parts) + "</g>")
        oval(p, -6, -26, 5, 3, WHITE, line=False, opacity=.7)
        oval(p, -8, 2, 5, 8, WHITE, line=False, opacity=.4)
        p.circle(-6, -21, 1.8, ol, line=False); p.circle(6, -21, 1.8, ol, line=False)


@A(S + "gummy-bears", "Gummy bears")
def gummy_bears(p):
    shadow(p, 128, 236)
    for cx, cy, col, rot in [(64, 130, "#ff8f00", -12), (128, 118, "#43a047", 6), (192, 130, "#e53935", 14), (40, 186, "#fdd835", -20),
                             (98, 184, "#e53935", 8), (158, 186, "#fb8c00", -6), (214, 188, "#7cb342", 18), (128, 214, "#fdd835", 90)]:
        _bear(p, cx, cy, 1.25 if cy < 200 else 1.0, col, rot)


@A(S + "cookies", "Cookies", "biscuit")
def cookies(p):
    col = "#d8a05a"
    shadow(p, 128, 220)
    chip = smooth([(-7, 0), (-3, -6), (5, -5), (8, 1), (2, 5), (-5, 4)])
    for i, y in enumerate((196, 162, 128)):
        x = 128 + (-8, 8, -2)[i]
        rim = shade(col, -.22)
        p.path(smooth(lumpy(x, y + 14, 94, 30, 16, .03, seed=i)), rim)
        p.path(rect_d(x - 93, y, 186, 14), rim, line=False)
        top = p.path(smooth(lumpy(x, y, 94, 30, 16, .03, seed=i)), col)
        # chips: all over the top cookie, a few on the edge of the ones below
        spots = [(-56, -8), (-24, 8), (8, -12), (40, 6), (66, -6), (-74, 8), (-2, 18), (26, -20), (-40, -20), (60, 18)] if i == 2 else [(-62, 28), (-6, 34), (52, 30)]
        stamp(p, chip, [(x + a, y + b) for a, b in spots], CHOC, line=CHOC_D, width=2)
        if i == 2:
            with _clip(p, top):
                p.oval(x - 30, y - 14, 26, 5, WHITE, line=False, opacity=.3)


@A(S + "cupcake", "Cupcake", "cupcake")
def cupcake(p):
    case, icing = "#f06292", "#fbe3ec"
    shadow(p, 128, 160)
    f0_case(p, 128, 150, 222, 60, 44, case, n=10)
    p.oval(128, 150, 64, 16, "#c98a4b")
    # three stacked swirls narrowing to a point, a cherry on top
    for cy, rx, ry in ((136, 70, 24), (106, 54, 22), (80, 36, 18)):
        d = p.oval(128, cy, rx, ry, icing, line=outline("#f48fb1"))
        p.stroke(arc_d(128, cy - 2, rx * .7, ry * .5, 20, 160), shade(icing, -.12), 4)
    p.shape([(108, 70), (128, 40, 0), (148, 70)], icing, line=outline("#f48fb1"), t=.8)
    f0_sprinkles(p, smooth([(66, 140), (82, 108), (98, 82), (118, 60), (138, 60), (158, 82), (174, 108), (190, 140), (128, 156)]), (128, 104, 64, 52), 40,
                 ["#ff4081", "#40c4ff", "#ffd740", "#69f0ae"], size=(8, 2))
    p.circle(132, 38, 13, "#c4122c")
    p.circle(128, 34, 3.5, WHITE, line=False, opacity=.8)


def _scoop(p, cx, cy, r, col, seed=1):
    """a ball of ice cream with a rippled lip where it sits"""
    pts = [(cx + r * math.cos(a), cy + r * .92 * math.sin(a)) for a in (math.radians(180 + i * 18) for i in range(11))]
    lip = [(cx + r * 1.06 - i * r * 2.12 / 10, cy + r * .34 + (7 if i % 2 else 0)) for i in range(11)]
    d = smooth(pts + lip, t=.8)
    _body(p, d, col, (cx, cy, r, r), dark=-.2, gloss=.5)
    return d


@A(S + "ice-cream-cone", "Ice cream cone", "ice cream")
def ice_cream_cone(p):
    cone = "#e0a253"
    shadow(p, 128, 40)
    c = p.poly([(76, 120), (180, 120), (128, 232)], cone)
    with _clip(p, poly([(76, 120), (180, 120), (128, 232)])):
        for i in range(-6, 8):
            p.stroke("M%s,110 l90,140" % (i * 18), shade(cone, -.28), 3)
            p.stroke("M%s,110 l-90,140" % (i * 18 + 60), shade(cone, -.28), 3)
    _scoop(p, 128, 104, 52, "#8b5a3c")          # chocolate below
    _scoop(p, 132, 58, 44, "#f8bbd0")           # strawberry on top
    p.circle(134, 14, 9, "#c4122c")


@A(S + "ice-cream-tub", "Ice cream tub")
def ice_cream_tub(p):
    tub, cream = "#7b4a2a", "#f7ecd0"
    shadow(p, 128, 236, y=224)
    # the lid leaning behind
    p.oval(170, 92, 70, 58, shade(tub, .1), rot=-10)
    p.oval(170, 92, 60, 48, shade(tub, .35), rot=-10, line=False)
    p.circle(170, 92, 18, "#f8bbd0", line=False)
    wall, op = f0_tub(p, 118, 132, 224, 96, 82, tub, inner=cream, rim=shade(tub, .25))
    with _clip(p, f0_tub_d(118, 132, 224, 96, 82)):
        p.path(poly([(10, 172), (230, 172), (230, 200), (10, 200)]), "#f2d9a0", line=False)
        p.circle(118, 186, 12, "#f8bbd0", line=False)
    p.path(f0_tub_d(118, 132, 224, 96, 82), "none", line=outline(tub))
    # scoop marks in the vanilla: curved ridges, a dent
    with _clip(p, op):
        for y, x0 in ((124, 40), (134, 60), (144, 80)):
            p.stroke(smooth([(x0, y), (x0 + 50, y - 8), (x0 + 110, y - 2)], closed=False), shade(cream, -.15), 4)
        p.oval(150, 128, 26, 7, shade(cream, -.12), line=False)


@A(S + "box-of-chocolates", "Box of chocolates", "praline")
def box_of_chocolates(p):
    box = "#c2185b"
    shadow(p, 128, 240, y=222)
    def heart(cx, cy, w, h):
        return smooth([(cx, cy + h * .5, 0), (cx - w * .5, cy - h * .05), (cx - w * .46, cy - h * .4), (cx - w * .24, cy - h * .52), (cx, cy - h * .34, 0),
                       (cx + w * .24, cy - h * .52), (cx + w * .46, cy - h * .4), (cx + w * .5, cy - h * .05)])
    p.raw('<g transform="translate(128 222) scale(.9) translate(-128 -222)">')
    p.path(heart(128, 150, 240, 150), shade(box, -.25))
    with p.group("translate(0 -12)"):
        p.path(heart(128, 150, 240, 150), box)
        inner = p.path(heart(128, 152, 206, 122), "#f8d7e3", line=outline(box), width=2.4)
    with _clip(p, heart(128, 140, 206, 122)):
        for x, y, kind in [(80, 104, 0), (128, 120, 1), (176, 104, 2), (104, 150, 2), (152, 150, 0), (128, 184, 1), (60, 140, 1), (196, 140, 1)]:
            p.path(regular_d_(x, y, 24, 22.5), "#8a6038", width=2)
            p.circle(x, y, 18, "#c8a070", line=False)
            if kind == 0: p.circle(x, y - 2, 15, CHOC)
            elif kind == 1: p.path(rect_d(x - 14, y - 15, 28, 26, 6), "#3d1f0e")
            else: p.circle(x, y - 2, 15, "#f3e7d3", line="#8a6038")
            p.stroke("M%s,%s l12,-4" % (f(x - 6), f(y - 2)), "#d9b38c" if kind != 2 else CHOC, 2.4)
    p.raw("</g>")


@A(S + "candy-cane", "Candy cane")
def candy_cane(p):
    shadow(p, 150, 64)
    d = "M150,228 L150,88 A32,32 0 0 0 86,88 L86,104"
    W = 28
    p.stroke(d, "#9e9e9e", W + 6)
    p.stroke(d, "#ffffff", W)
    # the centre line sampled: the shaft up, the hook over the top (centre (118, 88), r 32), down a little
    pts = [(150, 228 - t) for t in range(0, 141, 2)]
    pts += [(118 + 32 * math.cos(math.radians(-a)), 88 - 32 * math.sin(math.radians(a))) for a in range(0, 181, 4)]
    pts += [(86, 88 + t) for t in range(2, 17, 2)]
    stripes, run, nxt = [], 0, 6
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        run += math.hypot(x1 - x0, y1 - y0)
        if run >= nxt:
            nxt += 24
            tx, ty = x1 - x0, y1 - y0; L = math.hypot(tx, ty); tx, ty = tx / L, ty / L
            nx, ny = -ty, tx
            k, h = 9, 5           # the slant (along the tangent across the width) and half the stripe's thickness
            q = lambda u, v: (x1 + nx * u + tx * v, y1 + ny * u + ty * v)
            stripes.append(poly([q(-W, -k * 2 - h), q(W, k * 2 - h), q(W, k * 2 + h), q(-W, -k * 2 + h)]))
    p.defs.append('<mask id="cane"><path d="%s" fill="none" stroke="#fff" stroke-width="%s" stroke-linecap="round"/></mask>' % (d, W))
    p.raw('<g mask="url(#cane)" fill="#d32f2f"><path d="%s"/></g>' % " ".join(stripes))
    p.stroke("M144,220 L144,90 C144,58 104,54 96,80", WHITE, 5, .5)


@A(S + "liquorice", "Liquorice", "liquorice")
def liquorice(p):
    blk = "#1f1d1d"
    shadow(p, 128, 236)
    # two black wheels (coiled strips) with a pink sweet in the middle
    for cx, cy, R in ((80, 116, 56), (172, 140, 50)):
        p.circle(cx, cy, R, blk, line="#000000")
        for r in range(int(R) - 10, 8, -10):
            p.circle(cx, cy, r, "none", line="#4a4646", width=2.6)
        p.circle(cx, cy, 10, "#f06292", line="#8e1b4f", width=2)
        oval(p, cx - R * .4, cy - R * .5, R * .3, R * .1, WHITE, rot=-35, line=False, opacity=.3)
    # allsorts: layered cubes
    for x, y, cols in [(44, 186, ["#ffd54f", blk, "#ffd54f"]), (110, 196, [WHITE, blk, WHITE]), (170, 200, ["#f48fb1", blk, "#f48fb1"]), (222, 194, [blk, "#ff8a65", blk])]:
        h = 13
        for k, c in enumerate(cols):
            p.path(rect_d(x - 22, y - 20 + k * h, 44, h), c, line=outline(c) if c != blk else "#000000", width=2.4)
        p.path(rect_d(x - 22, y - 20, 44, 3 * h), "none", line="#000000", width=3)


@A(S + "marzipan", "Marzipan fruits", "marzipan")
def marzipan(p):
    shadow(p, 128, 236, y=226)
    # a small open gold-card box, six tiny marzipan fruits each in a brown pleated paper cup: matte pastel, blush dots,
    # no gloss
    card = "#d9b25c"
    p.poly([(26, 104), (230, 104), (246, 194), (10, 194)], shade(card, -.3))          # the inside floor/back
    p.poly([(26, 104), (230, 104), (226, 116), (30, 116)], shade(card, -.12), line=False)
    cup = "#8a5a34"
    def blush(x, y, r):
        p.circle(x, y, r, "#f48fb1", line=False, opacity=.55)
    def fruit(kind, x, y):
        # x, y: the cup's top centre; the fruit sits in it
        if kind == "pear":
            d = smooth([(x, y - 46), (x + 8, y - 36), (x + 16, y - 14), (x + 12, y + 2), (x - 12, y + 2), (x - 16, y - 14), (x - 8, y - 36)])
            _body(p, d, "#d4e8a0", (x, y - 20, 16, 26), dark=-.12, gloss=0); blush(x + 7, y - 12, 4.5)
            p.stroke("M%s,%s l2,-8" % (x, y - 46), STALK, 3.5)
        elif kind == "orange":
            _body(p, ell(x, y - 14, 20, 19), "#f9c28a", (x, y - 14, 20, 19), dark=-.12, gloss=0)
            f0_speckle(p, ell(x, y - 14, 20, 19), (x, y - 14, 17, 16), 12, 1.2, "#e09a5a", seed=x)
            p.leaf((x, y - 32), (x + 12, y - 40), 7, "#a5c97a", line=False)
        elif kind == "apple":
            _body(p, smooth([(x, y - 30), (x + 14, y - 34), (x + 21, y - 16), (x + 12, y + 2), (x - 12, y + 2), (x - 21, y - 16), (x - 14, y - 34)]),
                  "#f6a6a0", (x, y - 15, 21, 18), dark=-.12, gloss=0); blush(x - 8, y - 18, 5)
            p.stroke("M%s,%s l1,-8" % (x, y - 30), STALK, 3.5)
        elif kind == "strawberry":
            d = smooth([(x - 16, y - 28), (x, y - 32), (x + 16, y - 28), (x + 12, y - 8), (x, y + 4, 0), (x - 12, y - 8)])
            _body(p, d, "#f59aa6", (x, y - 14, 16, 18), dark=-.12, gloss=0)
            f0_speckle(p, d, (x, y - 14, 13, 14), 9, 1.3, "#fff2c0", seed=x)
            p.leaf((x, y - 30), (x - 10, y - 38), 7, "#a5c97a", line=False); p.leaf((x, y - 30), (x + 10, y - 38), 7, "#a5c97a", line=False)
        elif kind == "banana":
            from producelib import sweep_d as sw
            _body(p, sw(arc_spine(x - 24, y - 6, x + 24, y - 8, bow=-.3, n=7), taper(7, 2, 10, 2, at=.5, power=.6)), "#f8e8a0", (x, y - 12, 24, 10), dark=-.12, gloss=0)
            p.stroke("M%s,%s l4,-3" % (x + 24, y - 8), STALK, 3)
        elif kind == "peach":
            _body(p, ell(x, y - 14, 19, 18), "#fbd0a0", (x, y - 14, 19, 18), dark=-.12, gloss=0); blush(x + 6, y - 14, 7)
            p.stroke(arc_d(x - 4, y - 14, 6, 16, 270, 420), "#e8a878", 2.4)
    for row, (y, xs, kinds) in enumerate(((124, (66, 128, 190), ("pear", "orange", "apple")), (176, (60, 128, 196), ("strawberry", "banana", "peach")))):
        for x, kind in zip(xs, kinds):
            f0_cup(p, x, y, y + 24, 26, 19, cup, n=7, tilt=.22)
            p.oval(x, y, 26, 6, shade(cup, -.25), line=outline(cup), width=2)
            fruit(kind, x, y + 2)
    # the box front, low, hiding the cups' feet
    fr = p.poly([(10, 194), (246, 194), (240, 226), (16, 226)], card)
    with clipd(p, poly([(10, 194), (246, 194), (240, 226), (16, 226)])):
        p.path(poly([(10, 204), (246, 204), (246, 208), (10, 208)]), "#f3dfa8", line=False)
