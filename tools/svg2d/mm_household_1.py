"""mm_household_1.py -- more household things (objects/household/...: soft furnishings, clocks and watches, optics,
small things) and containers (objects/containers/...: buckets, barrels, baskets, boxes, jars, bottles, cans, cases and
bags). Same house style as mm_household_0: tall things stand upright on the ground in a gentle 3/4 view (vessels by
profile, kitchenlib.vessel), small hand things lie at a slant, hanging things hang from a visible nail or hook."""
import math, random, re
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import lathe_d, band_d, ring, ring_d, vessel, rim_ellipse, lid, handle_d, flat_ellipse, capsule_d, r_at, _ell, placed
from householdlib import (rod, eo, dashed, seg, hatch, weave, speckle, soft_box, quad_pt, quad_cell, fringe, dots_d,
                          WOOD, WOOD_D, WOOD_L, STRAW, STEEL, CHROME, IRON, BRASS, WHITE, CORD, WICKER)
from householdlib2 import (clock_face, hands, offset_pts, strap, buckle, staves, glint, tassel, burlap, grain_lines, label_lines,
                           LEATHER, LEATHER_D, LEATHER_R, CANVAS, BURLAP, TERRACOTTA, GILT, GLASS_G, RED_H, FACE, INKC)
from furniturelib import ribbon_d, folds
from toolslib import tool_shadow
from officelib import coin, chain
from vehiclelib import compact

HH, CO = "objects/household/", "objects/containers/"
GLASS = "#d3e8ee"


def A(g, id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    reg = asset(g + id_, title, **meta)
    def wrap(fn):
        def draw(p):
            fn(p); compact(p); intify(p)
        draw.__name__ = fn.__name__
        reg(draw)
        return fn
    return wrap


_D = re.compile(r'( d="[^"]*")')
_NUM = re.compile(r'-?\d+\.\d+')


def intify(p):
    """round the decimals in every path's d to whole pixels (a third smaller file, at most half a pixel off)"""
    fix = lambda m: _NUM.sub(lambda n: str(int(round(float(n.group())))), m.group(1))
    p.out = [_D.sub(fix, e) for e in p.out]
    p.defs = [_D.sub(fix, e) for e in p.defs]


def twin(p, draw, cx=128):
    """draw() once as the left half, then a mirrored <use> of it about x = cx (glasses, binoculars, curtains)"""
    p._id += 1; tid = "t%d" % p._id
    p.raw('<g id="%s">' % tid)
    draw()
    p.raw('</g><use href="#%s" transform="matrix(-1 0 0 1 %s 0)"/>' % (tid, f(2 * cx)))


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


def mirror(p, cx=128):
    return p.group("matrix(-1 0 0 1 %s 0)" % f(2 * cx))


def nail(p, x, y, r=4):
    p.circle(x, y, r, "#8d969f", width=2)
    p.circle(x - r * .3, y - r * .3, r * .35, WHITE, line=False, opacity=.8)


# ---- soft furnishings ---------------------------------------------------------------------------------------------------
@A(HH, "cushion", "Cushion", word="cushion")
def cushion(p):
    p.shadow(128, 210, h=10)
    c, gold = "#2f7f86", "#d9a83c"
    body = smooth([(36, 44, 0), (128, 58), (220, 44, 0), (206, 128), (222, 206, 0), (128, 222), (34, 206, 0), (50, 128)], t=.9)
    p.path(body, c, line=outline(gold), width=8)
    with p.clip(body):
        p.path(smooth([(240, 60), (180, 140), (110, 214), (240, 240)]), shade(c, -.16), line=False)
        p.path(body, "none", line=shade(c, -.22), width=26, opacity=.55)
        p.path(smooth([(60, 70), (110, 64), (96, 100), (64, 116)]), shade(c, .2), line=False, opacity=.7)
        d = poly([(128, 76), (184, 132), (128, 188), (72, 132)])
        p.path(d, "none", line=shade(c, .28), width=3)
        p.path(poly([(128, 96), (164, 132), (128, 168), (92, 132)]), shade(c, -.08), line=shade(c, .28), width=2)
        folds(p, [[(46, 52), (86, 92), (118, 126)], [(210, 52), (172, 92), (138, 126)], [(42, 200), (84, 168), (118, 140)],
                  [(214, 200), (172, 168), (138, 140)]], shade(c, -.35), 2, .7)
    p.path(body, "none", line=gold, width=4)
    p.circle(128, 132, 8, shade(c, .1), line=outline(c), width=2)
    p.circle(126, 130, 2.5, shade(c, .5), line=False)
    for x, y in ((36, 44), (220, 44), (34, 206), (222, 206)):
        tassel(p, x, y - 6, 30, 16, gold)


@A(HH, "rug", "Rug", "items/furniture/rug", "rug")
def rug(p):
    p.shadow(128, 232, y=224, h=8, opacity=.14)
    red, navy, cream = "#a8322e", "#26385e", "#efe2c2"
    Q = [(16, 210), (240, 210), (206, 112), (50, 112)]
    fringe(p, (54, 112), (202, 112), 22, -9, cream, w=2.2)
    p.path(poly([(16, 210), (240, 210), (240, 216), (16, 216)]), shade(navy, -.25))
    whole = p.path(poly(Q), navy)
    with p.clip(whole):
        p.path(quad_cell(Q, .07, .1, .93, .9), cream, line=False)
        p.path(quad_cell(Q, .09, .13, .91, .87), red, line=False)
        P = lambda u, v: quad_pt(Q, u, v)
        p.path(poly([P(.5, .2), P(.72, .5), P(.5, .8), P(.28, .5)]), navy, line=False)
        p.path(poly([P(.5, .3), P(.63, .5), P(.5, .7), P(.37, .5)]), cream, line=False)
        p.path(poly([P(.5, .38), P(.56, .5), P(.5, .62), P(.44, .5)]), red, line=False)
        for u, v in ((.09, .13), (.91, .13), (.91, .87), (.09, .87)):
            du, dv = (.1 if u < .5 else -.1), (.16 if v < .5 else -.16)
            p.path(poly([P(u, v), P(u + du, v), P(u, v + dv)]), navy, line=False)
        dots = [P(u / 20, .05) for u in range(1, 20)] + [P(u / 20, .95) for u in range(1, 20)] + \
               [P(.035, v / 8) for v in range(1, 8)] + [P(.965, v / 8) for v in range(1, 8)]
        p.stroke(dots_d(dots), cream, 4)
        p.stroke(dots_d([P(.2 + .6 * i / 6, .5) for i in range(7) if i != 3]), shade(cream, -.1), 3.5)
    p.path(poly(Q), "none", line=outline(navy))
    fringe(p, (20, 215), (236, 215), 30, 12, cream, w=2.4)


@A(HH, "curtain", "Curtain", word="curtain")
def curtain(p):
    p.shadow(128, 236, h=8)
    c = "#3f7a5a"
    for x in (40, 216):
        p.rect(x - 5, 14, 10, 18, "#8a6a3a", r=2, width=2)
    rod(p, (20, 28), (236, 28), 9, "#a57c44")
    p.circle(18, 28, 7, "#a57c44", width=2.4); p.circle(238, 28, 7, "#a57c44", width=2.4)

    def panel(x0, x1, xw, xb0, xb1):
        # top x0..x1, pinched at the tie-back (y 146) to xw.., hem from xb0 to xb1 on the ground
        inner = x1 if xw > x0 else x0
        top = [(x0, 36, 0), (x1, 36, 0)]
        pts = top + [(x1 - (x1 - xw) * .3, 96), (xw, 146), (xb1 - (xb1 - xw) * .25, 196), (xb1, 228, 0)]
        n = 6
        for i in range(1, n):
            t = i / n
            pts.append((xb1 + (xb0 - xb1) * t, 228 - (4 if i % 2 else 0)))
        pts += [(xb0, 228, 0), (x0 - 2, 146), (x0, 36, 0)]
        return smooth(pts, t=.7)

    def half():
        if True:
            d = panel(22, 116, 70, 18, 112)
            p.path(d, c)
            with p.clip(d):
                for k in range(5):
                    a, b = k / 5, (k + .5) / 5
                    xa = lambda t: (22 + 94 * t, 20 + 50 * t, 18 + 94 * t)
                    A_, B_ = xa(a), xa(b)
                    p.path(smooth([(A_[0], 30, 0), (B_[0], 30, 0), (B_[1], 146), (B_[2], 236, 0), (A_[2], 236, 0), (A_[1], 146)], t=.8),
                           shade(c, -.18), line=False)
                p.stroke(smooth([(30, 40), (34, 120), (30, 226)], closed=False), shade(c, .3), 3, .7)
            p.path(d, "none", line=outline(c))
            p.path(rect_d(14, 140, 64, 12, 6), "#d9a83c", width=2.4)
            tassel(p, 18, 148, 30, 14, "#d9a83c")
            for i in range(6):
                p.circle(26 + i * 18, 33, 5, "none", line="#7c5a2e", width=2.5)
    twin(p, half)


@A(HH, "picture-frame", "Picture frame", note="a gilt frame hanging from a nail")
def picture_frame(p):
    p.shadow(128, 200, y=238, h=6, opacity=.1)
    p.path(poly([(70, 52), (128, 18), (186, 52)]), "none", line="#6b5a44", width=2.5)
    nail(p, 128, 18)
    g = GILT
    fr = p.rect(22, 48, 212, 172, g, r=3)
    with p.clip(fr):
        p.path(poly([(22, 220), (46, 196), (210, 196), (210, 72), (234, 48), (240, 240), (20, 240)]), shade(g, -.18), line=False)
    p.rect(34, 60, 188, 148, "none", line=shade(g, -.3), width=2.5)
    p.rect(44, 70, 168, 128, shade(g, .2), r=1, line=shade(g, -.35), width=2)
    for x, y in ((28, 54), (228, 54), (228, 214), (28, 214)):
        p.oval(x, y, 9, 9, shade(g, .25), line=shade(g, -.3), width=2)
        p.circle(x, y, 3, shade(g, -.25), line=False)
    p.oval(128, 52, 18, 7, shade(g, .25), line=shade(g, -.3), width=2)
    p.oval(128, 216, 18, 6, shade(g, .1), line=shade(g, -.3), width=2)
    pic = rect_d(52, 78, 152, 112)
    p.path(pic, "#a9d3ea")
    with p.clip(pic):
        p.circle(170, 100, 11, "#f6d66b", line=False)
        p.path(smooth([(40, 160), (90, 120), (140, 146), (180, 118), (220, 140), (220, 200), (40, 200)]), "#8fb46a", line=False)
        p.path(smooth([(40, 176), (100, 152), (160, 170), (220, 160), (220, 200), (40, 200)]), "#5f9248", line=False)
        p.path(smooth([(100, 196), (126, 178), (176, 182), (200, 196)]), "#6fa9c9", line=False)
        p.rect(80, 146, 5, 26, "#6b4a2e", line=False)
        p.oval(82, 140, 15, 17, "#3f7a3a", line=False)
        p.oval(78, 136, 6, 6, "#5d9a4a", line=False)
        p.path(smooth([(60, 96), (72, 90), (90, 96)], closed=False), "none", line=WHITE, width=5)
    p.path(pic, "none", line="#7a5a22", width=2)


# ---- vases and pots -----------------------------------------------------------------------------------------------------
def tulip(p, x, y, col, ang=0):
    with p.group("rotate(%s %s %s)" % (f(ang), f(x), f(y))):
        p.shape([(x - 13, y - 22, 0), (x - 6, y - 14), (x, y - 24, 0), (x + 6, y - 14), (x + 13, y - 22, 0), (x + 13, y - 6), (x + 7, y + 3),
                 (x, y + 4), (x - 7, y + 3), (x - 13, y - 6)], col, t=.8)
        p.shape([(x - 5, y - 16), (x, y - 26, 0), (x + 5, y - 16), (x + 6, y - 2), (x, y + 2), (x - 6, y - 2)], shade(col, -.15), t=.8, width=2)


def daisy(p, x, y, r, col=WHITE, eye="#f2c230"):
    pet = " ".join(seg(x + r * .3 * math.cos(math.radians(a)), y + r * .3 * math.sin(math.radians(a)),
                       x + r * .78 * math.cos(math.radians(a)), y + r * .78 * math.sin(math.radians(a))) for a in range(0, 360, 30))
    p.stroke(pet, shade(col, -.35), r * .42 + 3)
    p.stroke(pet, col, r * .42)
    p.circle(x, y, r * .3, eye, width=1.6)


@A(HH, "vase", "Vase", word="vase", note="a tall glazed vase with tulips and daisies")
def vase(p):
    p.shadow(128, 130, h=8)
    G = "#3f6fb2"
    stems = [((128, 104), (96, 46)), ((128, 104), (128, 34)), ((128, 104), (162, 50)), ((126, 104), (74, 74)), ((130, 104), (184, 78))]
    for (a, b) in stems:
        p.tube(smooth([a, ((a[0] + b[0]) / 2 + (b[0] - a[0]) * .1, (a[1] + b[1]) / 2), b], closed=False), "#4f8f3f", 4.5, width=2)
    p.leaf((122, 104), (70, 100), 18, "#5c9e46", bend=-.12, width=2.2)
    p.leaf((134, 104), (190, 96), 18, "#5c9e46", bend=.12, width=2.2)
    p.leaf((126, 104), (106, 56), 14, "#4f8f3f", bend=.1, width=2.2)
    tulip(p, 96, 48, "#e0473c", -14); tulip(p, 128, 36, "#f08a24"); tulip(p, 162, 52, "#e0473c", 14)
    daisy(p, 74, 74, 17); daisy(p, 184, 78, 17)
    prof = [(104, 24), (112, 18), (128, 20), (162, 40), (196, 40), (216, 30), (222, 28)]
    v = vessel(p, prof, G, open_=False)
    rim_ellipse(p, 128, 104, 24, 7, G)
    p.tube(smooth([(108, 104), (116, 110), (128, 108), (140, 110), (148, 104)], closed=False), "#4f8f3f", 4.5, width=2)
    p.path(arc_d(128, 104, 24, 7, 10, 170), "none", line=outline(G))
    with p.clip(v["d"]):
        p.path(ring_d(prof, 128, 138, 146) + " " + ring_d(prof, 128, 200, 206), shade(G, .5), line=False)
        p.stroke(" ".join("M%d,172 l10,-10 l10,10 l-10,10 Z" % (x - 10) for x in (100, 128, 156)), shade(G, .55), 2.5, .9)


@A(HH, "flowerpot", "Flowerpot", "items/tools/flowerpot", "flowerpot", note="a terracotta pot with a flowering geranium")
def flowerpot(p):
    p.shadow(128, 170, h=10)
    flat_ellipse(p, 128, 222, 66, 13, shade(TERRACOTTA, -.05), thick=7)
    prof = [(160, 52), (222, 38)]
    v = vessel(p, prof, TERRACOTTA, open_=False)
    rprof = [(140, 62), (162, 60)]
    rv = vessel(p, rprof, shade(TERRACOTTA, .08), open_=False)
    rim_ellipse(p, 128, 140, 62, 15, shade(TERRACOTTA, .08), contents="#6b4a30", depth=.25)
    lv = "#4f8f3f"
    for (x, y) in ((96, 40), (152, 32), (124, 22)):
        p.tube(smooth([(128, 120), ((x + 128) / 2, (y + 120) / 2 + 8), (x, y + 10)], closed=False), "#4f8f3f", 4, width=2)
    for (x, y, r, k) in ((78, 112, 26, -.1), (176, 114, 26, -.1), (128, 96, 30, 0), (100, 128, 22, .08), (158, 130, 22, .08)):
        c = shade(lv, k)
        pts = [(x + r * (1 + .12 * (i % 2)) * math.cos(math.radians(i * 36)), y + r * .8 * (1 + .12 * (i % 2)) * math.sin(math.radians(i * 36)))
               for i in range(10)]
        d = p.shape(pts, c, t=.9, width=2.4)
        with p.clip(d):
            p.oval(x, y, r * .55, r * .45, "none", line="#7a5a2a", width=3, opacity=.5)
        p.stroke(" ".join(seg(x, y, x + r * .7 * math.cos(math.radians(a)), y + r * .55 * math.sin(math.radians(a))) for a in (0, 72, 144, 216, 288)),
                 shade(c, -.3), 1.4, .7)
    R = random.Random(4)
    flo = []
    for (x, y, r) in ((96, 40, 22), (152, 32, 22), (124, 22, 18)):
        for i in range(7):
            a = i * 2 * math.pi / 7 + R.uniform(-.2, .2)
            fx, fy = x + r * .62 * math.cos(a), y + r * .5 * math.sin(a)
            flo.append((fx, fy))
    d = dots_d(flo)
    p.stroke(d, outline("#e2373f"), 15)
    p.stroke(d, "#e2373f", 12)
    p.stroke(dots_d([(x - 2, y - 2) for x, y in flo]), "#f26a6e", 4)
    p.stroke(d, "#7a1a22", 2.4)


@A(HH, "watering-can", "Watering can", "items/tools/watering-can", "watering can", note="a galvanised can with a long spout and rose")
def watering_can(p):
    p.shadow(122, 210, h=10)
    S = "#b9c2c9"
    with p.group("translate(-10,0)"):
        p.tube(smooth([(56, 96), (52, 150), (62, 196)], closed=False), shade(S, -.1), 11)
        p.path(poly([(160, 214), (172, 188), (226, 84), (216, 80), (162, 176), (150, 196)]), shade(S, -.08), width=2.6)
        with rot(p, 226, 76, 24):
            p.path(poly([(214, 84), (238, 84), (246, 62), (206, 62)]), shade(S, -.15), width=2.4)
            p.oval(226, 62, 21, 7, shade(S, .1), width=2.4)
            p.stroke(dots_d([(226 + dx, 62 + dy) for dx, dy in ((-12, 0), (-6, -2), (0, -3), (6, -2), (12, 0), (-6, 2), (0, 3), (6, 2), (0, 0))]), "#4b545c", 2.6)
        body = rect_d(58, 96, 116, 128, (0, 0, 8, 8))
        p.path(body, S)
        with p.clip(body):
            p.path(rect_d(140, 90, 40, 140), shade(S, -.15), line=False)
            p.path(rect_d(70, 90, 14, 140), shade(S, .45), line=False, opacity=.8)
            p.path(rect_d(50, 156, 140, 10), shade(S, -.1), line=shade(S, -.3), width=1.6)
        p.oval(116, 96, 58, 14, shade(S, .18))
        p.oval(92, 94, 20, 6, "#59626b", width=2.2)
        p.stroke(dots_d([(64 + i * 14, 222) for i in range(8)] + [(64 + i * 14, 108) for i in range(8)]), shade(S, -.35), 2.6)
        p.tube("M74,92 C82,30 150,30 158,96", S, 10)
        p.stroke("M86,70 C98,44 134,42 146,68", WHITE, 2, .7)


@A(HH, "birdcage", "Birdcage", note="a domed brass cage with a canary on its perch")
def birdcage(p):
    p.shadow(128, 170, h=10)
    br = "#c99a3a"
    cx, R, yb, yd, k = 128, 70, 212, 104, 15.7
    def bars(front, col, w):
        parts = []
        for i in range(12):
            a = (i + .5) / 12 * math.pi
            s = math.cos(a)
            yo = math.sin(a) * k * (1 if front else -1)
            x = cx + R * s
            parts.append("M%s,%s L%s,%s C%s,%s %s,%s %s,%s" % (f(x), f(yb + yo), f(x), f(yd + yo * .7), f(x), f(58 + yo * .3),
                                                             f(cx + R * s * .35), f(34), f(cx + 4 * s), f(32)))
        p.stroke(" ".join(parts), col, w)
    bars(False, shade(br, -.25), 2)
    p.path(arc_d(cx, yd, R, 11, 180, 360), "none", line=shade(br, -.25), width=2)
    p.path(arc_d(cx, 156, R, 13, 180, 360), "none", line=shade(br, -.25), width=2)
    rod(p, (70, 164), (186, 164), 7, WOOD)
    by = "#f2cf33"
    p.shape([(112, 162), (100, 136), (108, 120), (124, 118), (134, 130), (132, 152), (124, 164)], by, width=2.4)
    p.circle(124, 118, 11, by, width=2.4)
    p.shape([(98, 138), (82, 172, 0), (92, 172, 0), (106, 152)], shade(by, -.15), width=2.2)
    p.leaf((126, 136), (102, 146), 14, shade(by, -.12), width=2)
    p.poly([(134, 115), (144, 119), (134, 123)], "#e88f2c", width=1.8)
    p.eye(127, 115, 2.4)
    p.stroke("M118,164 v6 M126,164 v6", "#c77d4a", 2.4)
    flat_ellipse(p, cx, yb, R + 10, 18, shade(br, -.08), thick=12)
    bars(True, br, 3)
    p.path(arc_d(cx, yd, R, 11, 0, 180), "none", line=br, width=4)
    p.path(arc_d(cx, 156, R, 13, 0, 180), "none", line=br, width=3)
    p.circle(cx, 32, 7, br, width=2.4)
    p.circle(cx, 19, 7, "none", line=outline(br), width=6); p.circle(cx, 19, 7, "none", line=br, width=3)


@A(HH, "hourglass", "Hourglass", note="sand running through two glass bulbs in a turned wooden frame")
def hourglass(p):
    p.shadow(128, 170, h=10)
    w = "#a8693a"; sand = "#e3bd6a"
    def post(x, col):
        p.path(rect_d(x - 5, 40, 10, 170), col, width=2.4)
        for y in (60, 125, 190):
            p.oval(x, y, 8, 5, shade(col, .1), width=2.2)
    post(128, shade(w, -.25))
    gl = smooth([(84, 44, 0), (172, 44, 0), (170, 70), (154, 102), (134, 120), (132, 126), (134, 132), (154, 150), (170, 182), (172, 206, 0),
                 (84, 206, 0), (86, 182), (102, 150), (122, 132), (124, 126), (122, 120), (102, 102), (86, 70)], t=.9)
    p.path(gl, GLASS, line="#7f9aa6", width=2.4, opacity=.9)
    with p.clip(gl):
        p.path(smooth([(96, 92), (128, 96), (160, 92), (150, 110), (128, 124), (106, 110)]), sand, line=shade(sand, -.4), width=1.8)
        p.path(smooth([(84, 206, 0), (110, 180), (128, 166), (146, 180), (172, 206, 0)], t=.9), sand, line=shade(sand, -.4), width=1.8)
        p.stroke(seg(128, 124, 128, 170), sand, 2.6)
        p.stroke(" ".join(smooth(pts, closed=False) for pts in ([(96, 58), (94, 74), (102, 92)], [(96, 168), (92, 182), (94, 196)])), WHITE, 4, .8)
    flat_ellipse(p, 128, 32, 72, 14, w, thick=10)
    post(66, w); post(190, w)
    flat_ellipse(p, 128, 210, 72, 14, w, thick=12)
    p.oval(128, 32, 50, 8, "none", line=shade(w, -.3), width=1.6)


@A(HH, "sundial", "Sundial", "items/furniture/sundial", note="a bronze dial plate with a triangular gnomon on a stone baluster")
def sundial(p):
    p.shadow(128, 160, h=10)
    st = "#c9c3b6"
    p.box(76, 208, 96, 18, 16, 10, st)
    prof = [(110, 20), (118, 26), (138, 18), (164, 16), (188, 26), (204, 32)]
    v = vessel(p, prof, st, open_=False, cx=132)
    with p.clip(v["d"]):
        p.path(ring_d(prof, 132, 114, 122) + " " + ring_d(prof, 132, 190, 198), shade(st, -.14), line=outline(st), width=1.5)
    p.box(104, 96, 48, 16, 12, 8, st)
    p.box(80, 90, 96, 8, 14, 8, shade(st, .05))
    pl = "#b98a3e"
    flat_ellipse(p, 134, 72, 74, 20, pl, thick=10)
    face = oval_d(134, 72, 74, 20)
    with p.clip(face):
        p.oval(134, 72, 62, 16, "none", line=shade(pl, -.35), width=1.8)
        p.stroke(" ".join(seg(132, 88, 134 + 62 * math.cos(math.radians(a)), 72 + 16 * math.sin(math.radians(a))) for a in range(-180, 1, 20)),
                 shade(pl, -.3), 1.4, .8)
        p.path(smooth([(66, 68), (92, 60), (86, 80)]), "#5f9e86", line=False, opacity=.6)
        p.path(smooth([(170, 82), (198, 76), (194, 88), (176, 90)]), "#5f9e86", line=False, opacity=.6)
        p.path(poly([(112, 84), (156, 60), (184, 70)]), "#000", line=False, opacity=.22)
    p.path(poly([(156, 60), (156, 26), (161, 24), (161, 58)]), shade(pl, -.3), width=2)
    gn = poly([(112, 84), (156, 60), (156, 26)])
    p.path(gn, shade(pl, -.05), width=2.4)
    p.circle(144, 56, 5, shade(pl, -.35), line=False)


# ---- clocks and watches -------------------------------------------------------------------------------------------------
@A(HH, "alarm-clock", "Alarm clock", word="alarm clock", note="a twin-bell wind-up alarm clock")
def alarm_clock(p):
    p.shadow(128, 160, h=10)
    red, bell = "#d8453b", "#d9b24a"
    for x in (84, 172):
        p.tube(seg(x, 194, x + (x - 128) * .35, 228), shade(red, -.1), 8)
    p.tube("M98,74 L88,58 M158,74 L168,58", STEEL, 5)
    p.tube("M128,62 L128,40", STEEL, 4)
    for x, a in ((80, -28), (176, 28)):
        with rot(p, x, 52, a):
            d = p.path(smooth([(x - 32, 60, 0), (x - 30, 44), (x - 18, 28), (x, 22), (x + 18, 28), (x + 30, 44), (x + 32, 60, 0)]) , bell)
            p.sheen(d, x - 20, x - 10, WHITE, .6)
            p.path(rect_d(x - 34, 56, 68, 6, 3), shade(bell, -.15), width=2.2)
            p.circle(x, 20, 4, shade(bell, -.1), width=2)
    p.rect(122, 30, 12, 8, STEEL, r=2, width=2)
    p.circle(128, 140, 74, red)
    p.sheen(oval_d(128, 140, 74, 74), 76, 90, WHITE, .35)
    p.circle(128, 140, 60, shade(red, -.3), line=False)
    clock_face(p, 128, 140, 56, FACE, h=310, m=72, s=200, ticks=60)
    p.stroke(seg(128, 140, 128 + 34 * math.sin(math.radians(130)), 140 - 34 * math.cos(math.radians(130))), "#e6a92a", 3)
    p.stroke(arc_d(128, 140, 50, 50, 205, 250), WHITE, 5, .55)


@A(HH, "wall-clock", "Wall clock", word="clock", note="a round wall clock hanging from a nail")
def wall_clock(p):
    p.shadow(128, 150, y=240, h=6, opacity=.1)
    p.path(poly([(98, 50), (128, 20), (158, 50)]), "none", line="#6b5a44", width=2.5)
    nail(p, 128, 20, 5)
    p.circle(128, 136, 96, "#30343a")
    p.stroke(arc_d(128, 136, 90, 90, 200, 260), "#6b7179", 4, .9)
    clock_face(p, 128, 136, 82, WHITE, h=58, m=318, s=150, ticks=60, col="#25282c")
    p.stroke(arc_d(128, 136, 70, 70, 200, 245), "#d8e4ec", 6, .55)


@A(HH, "cuckoo-clock", "Cuckoo clock", word="clock", note="a carved Black Forest chalet with its bird, a leaf pendulum and pine-cone weights")
def cuckoo_clock(p):
    p.shadow(128, 120, y=240, h=6, opacity=.1)
    w, wd, ch = "#8a5a32", "#5e3b20", "#c9a24a"
    nail(p, 128, 15, 4)
    def cone_w(x, y):   # y = the weight's bottom
        p.rect(x - 3, y - 34, 6, 6, ch, r=1, width=1.6)
        cone = smooth([(x, y - 30), (x + 8, y - 23), (x + 9, y - 9), (x + 5, y + 1), (x, y + 4), (x - 5, y + 1), (x - 9, y - 9), (x - 8, y - 23)])
        p.path(cone, "#9a6a2c")
        hatch(p, cone, [(x - 12, y - 38 + i * 8, x + 12, y - 26 + i * 8) for i in range(6)] + [(x + 12, y - 38 + i * 8, x - 12, y - 26 + i * 8) for i in range(6)],
              shade("#9a6a2c", -.45), 1.4, .9)
    for x, yb in ((98, 226), (158, 200)):
        p.stroke(seg(x, 148, x, yb - 34), ch, 2.4)
        dashed(p, seg(x, 148, x, yb - 34), shade(ch, -.4), 2.4, "2 3")
        cone_w(x, yb)
    p.stroke(seg(128, 148, 128, 196), ch, 3)
    bob = smooth([(128, 192, 0), (141, 202), (142, 216), (128, 230, 0), (114, 216), (115, 202)])
    p.path(bob, "#a8743f", width=2.4)
    p.stroke(seg(128, 196, 128, 226) + seg(128, 208, 136, 202) + seg(128, 208, 120, 202) + seg(128, 218, 135, 212) + seg(128, 218, 121, 212),
             shade("#a8743f", -.4), 1.6)
    body = rect_d(62, 76, 132, 64)
    p.path(body, w)
    grain_lines(p, body, 62, 194, (88, 104, 120, 132), shade(w, -.3))
    p.path(poly([(52, 136), (204, 136), (198, 148), (58, 148)]), wd)
    p.stroke(dots_d([(x, 152) for x in range(64, 196, 12)]), outline(wd), 11)
    p.stroke(dots_d([(x, 152) for x in range(64, 196, 12)]), wd, 8)
    p.path(poly([(128, 50), (200, 86), (56, 86)]), shade(w, -.1))
    p.circle(128, 110, 26, "#f1e6cf", line=outline(w))
    clock_face(p, 128, 110, 24, None, h=305, m=62, ticks=12, col="#3a2a1a", kind="spade")
    p.rect(118, 60, 20, 20, "#2f2016", r=(6, 6, 0, 0), width=2)
    p.path(poly([(118, 60), (110, 54), (111, 80), (118, 80)]), shade(w, .1), width=2)
    p.shape([(126, 72), (131, 63), (142, 63), (149, 68, 0), (142, 72), (137, 77)], "#6b4a30", width=2)
    p.poly([(149, 66), (156, 69), (149, 71)], "#e0a030", width=1.6)
    p.eye(141, 67, 1.5)
    roof = poly([(30, 88), (128, 34), (226, 88), (214, 96), (128, 50), (42, 96)])
    p.path(roof, wd)
    hatch(p, roof, [(30 + i * 8, 30, 30 + i * 8 - 20, 100) for i in range(28)], shade(wd, -.4), 1.2, .6)
    lc = "#4f6b2a"
    for a, L in ((-82, 46), (82, 46), (-58, 40), (58, 40), (-32, 30), (32, 30), (0, 16)):
        xx, yy = 128 + L * math.sin(math.radians(a)), 38 - L * math.cos(math.radians(a))
        p.leaf((128, 38), (xx, yy), 15, shade(lc, .12 if abs(a) in (58, 0) else 0), bend=-.1 * (a > 0) + .1 * (a < 0), width=2.2, vein=shade(lc, -.3))
    p.circle(128, 38, 6, wd, width=2)


@A(HH, "pocket-watch", "Pocket watch", word="watch", note="a gold hunter-case watch, lid open, on its chain")
def pocket_watch(p):
    p.shadow(140, 200, h=8)
    G = "#d8ae46"
    chain(p, [(112, 84), (154, 60), (196, 76), (222, 120), (226, 176), (210, 214), (176, 228), (150, 226)], shade(G, -.05), 8, 2.6)
    p.rect(132, 222, 30, 7, G, r=3, width=2)
    p.oval(40, 162, 24, 64, G)
    p.oval(42, 162, 16, 54, shade(G, .25), line=shade(G, -.3), width=1.8)
    p.oval(42, 162, 9, 32, "none", line=shade(G, -.25), width=1.6)
    p.rect(50, 150, 14, 24, shade(G, -.15), r=3, width=2)
    p.circle(112, 84, 13, "none", line=outline(G), width=8); p.circle(112, 84, 13, "none", line=G, width=4.5)
    p.rect(104, 96, 16, 14, G, r=3, width=2)
    hatch(p, rect_d(104, 96, 16, 14, 3), [(106 + i * 3, 94, 106 + i * 3, 112) for i in range(5)], shade(G, -.4), 1.2, .8)
    p.rect(108, 106, 8, 6, shade(G, -.1), width=1.8)
    p.circle(112, 166, 62, G)
    p.sheen(oval_d(112, 166, 62, 62), 64, 76, WHITE, .4)
    p.circle(112, 166, 52, shade(G, -.2), line=False)
    clock_face(p, 112, 166, 49, FACE, h=330, m=48, ticks=60, col="#2a2a33", kind="breguet", hand_col="#2f4f9a")
    p.circle(112, 190, 11, "none", line="#8b8478", width=1.4)
    p.stroke(seg(112, 190, 118, 184), "#2a2a33", 1.6)
    p.stroke(arc_d(112, 166, 44, 44, 205, 245), "#e9ecef", 5, .6)


@A(HH, "wristwatch", "Wristwatch", word="watch", note="a round steel watch on a tapering leather strap with a buckle")
def wristwatch(p):
    p.shadow(128, 80, h=6)
    L = "#7a4a2a"
    top = poly([(108, 80), (148, 80), (145, 34), (111, 34)])
    p.path(top, L)
    dashed(p, seg(112, 78, 114, 38) + seg(144, 78, 142, 38), shade(L, .45), 1.3, "3 2.5")
    buckle(p, 128, 32, 44, 22, STEEL)
    p.rect(110, 46, 36, 8, shade(L, -.12), r=2, width=2)
    tail = smooth([(108, 150, 0), (148, 150, 0), (145, 212, 0), (128, 232, 0), (111, 212, 0)], t=0)
    p.path(tail, L)
    dashed(p, seg(112, 152, 114, 210) + seg(144, 152, 142, 210), shade(L, .45), 1.3, "3 2.5")
    p.stroke(dots_d([(128, y) for y in (170, 182, 194, 206, 218)]), shade(L, -.55), 5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0 = 128 + sx * 26
            p.tube("M%s,%s Q%s,%s %s,%s" % (f(x0 + sx * 2), f(116 + sy * 32), f(x0 + sx * 2), f(116 + sy * 44), f(x0 - sx * 3), f(116 + sy * 50)),
                   STEEL, 8)
    p.rect(172, 108, 12, 16, STEEL, r=3, width=2.2)
    p.circle(128, 116, 46, STEEL)
    p.sheen(oval_d(128, 116, 46, 46), 88, 98, WHITE, .5)
    clock_face(p, 128, 116, 38, "#f4f1e8", h=300, m=50, s=170, ticks=60, col="#2a2c30")
    p.stroke(arc_d(128, 116, 32, 32, 205, 245), WHITE, 4, .6)


# ---- optics -------------------------------------------------------------------------------------------------------------
@A(HH, "magnifying-glass", "Magnifying glass", word="magnifying glass")
def magnifying_glass(p):
    tool_shadow(p, 140, 200, y=226)
    rod(p, (148, 150), (228, 222), 26, "#2f2b2a", w1=22)
    p.path(capsule_d((140, 142), (158, 160), 30, 30), BRASS)
    p.circle(100, 102, 72, BRASS)
    lens = oval_d(100, 102, 60, 60)
    p.path(lens, "#dcecf2", line=shade(BRASS, -.35), width=2.4)
    with p.clip(lens):
        p.path(oval_d(116, 120, 56, 56), "#c3dbe5", line=False)
        p.stroke(smooth([(62, 106), (66, 80), (84, 62)], closed=False), WHITE, 8, .9)
        p.stroke(smooth([(130, 148), (146, 132)], closed=False), WHITE, 4, .8)
    p.stroke(arc_d(100, 102, 66, 66, 190, 250), WHITE, 4, .55)


def specs(p, lens_d, rim, lens_col, rim_w, temple_w, bridge, glare=WHITE):
    for x in (28, 228):
        k = 1 if x < 128 else -1
        p.tube(smooth([(x, 168), (x + k * 10, 132), (x + k * 26, 110), (x + k * 22, 98)], closed=False), rim, temple_w)
    def half():
        if True:
            d = lens_d()
            p.path(d, lens_col, line=False, opacity=.92)
            with p.clip(d):
                p.path(poly([(40, 120), (64, 120), (110, 230), (86, 230)]), glare, line=False, opacity=.35)
                p.path(poly([(72, 120), (80, 120), (126, 230), (118, 230)]), glare, line=False, opacity=.3)
            p.path(d, "none", line=outline(rim), width=rim_w + 3)
            p.path(d, "none", line=rim, width=rim_w)
            p.rect(18, 160, 18, 12, rim, r=3, width=2)
    twin(p, half)
    bridge()


@A(HH, "glasses", "Glasses", word="glasses", note="round wire spectacles, front view")
def glasses(p):
    p.shadow(128, 220, h=8)
    G = "#c79a3c"
    specs(p, lambda: oval_d(78, 180, 46, 44), G, "#e6f1f5", 4, 4,
          lambda: (p.tube("M120,168 C124,150 132,150 136,168", G, 4), p.circle(114, 196, 4, "#eef2f2", width=1.6), p.circle(142, 196, 4, "#eef2f2", width=1.6)))


@A(HH, "sunglasses", "Sunglasses", word="sunglasses", note="sunglasses with soft square brown lenses in a thin frame, front view")
def sunglasses(p):
    p.shadow(128, 220, h=8)
    K = "#4a3226"
    lens = lambda: rect_d(32, 146, 84, 74, (22, 22, 30, 30))
    specs(p, lens, K, "#7a5034", 5, 5, lambda: p.tube("M116,164 C120,150 136,150 140,164", K, 5), glare="#d9b48c")


@A(HH, "binoculars", "Binoculars", word="binoculars", note="porro-prism binoculars seen from the front, a centre focus wheel")
def binoculars(p):
    p.shadow(128, 224, h=10)
    K, M = "#383b40", "#9aa2aa"
    def half():
        if True:
            p.path(capsule_d((104, 88), (110, 40), 30, 28), K)
            p.oval(110, 34, 14, 6, "#1d1f22", width=2.4)
            body = capsule_d((74, 168), (98, 100), 104, 76)
            p.path(body, K)
            speckle(p, body, (20, 60, 140, 226), 40, 1.6, "#2a2c30", seed=3)
            with p.clip(body):
                p.path(capsule_d((90, 170), (112, 100), 40, 30), "#2c2f33", line=False)
            p.stroke(smooth([(50, 130), (64, 104), (86, 78)], closed=False), "#6a6f76", 3, .8)
            p.circle(74, 168, 50, M)
            p.circle(74, 168, 42, K, width=2)
            p.circle(74, 168, 34, "#22324f", line="#14161a", width=2)
            p.oval(74, 168, 22, 22, "none", line="#4a6a9a", width=2.4, opacity=.7)
            p.stroke(seg(52, 160, 64, 144) + seg(58, 176, 80, 148), "#cfe0f2", 5, .75)
            p.stroke(arc_d(74, 168, 46, 46, 190, 250), WHITE, 3, .6)
    twin(p, half)
    p.rect(108, 92, 40, 16, M, r=4, width=2.2)
    wheel = rect_d(112, 54, 32, 30, 6)
    p.path(wheel, "#55595f")
    hatch(p, wheel, [(115 + i * 4, 52, 115 + i * 4, 86) for i in range(7)], "#2a2c30", 1.6, .9)
    p.stroke(seg(116, 60, 140, 60), "#8a9098", 2, .7)


# ---- small things -------------------------------------------------------------------------------------------------------
@A(HH, "tea-towel", "Tea towel", word="tea towel", note="a striped linen tea towel hanging from a wall hook")
def tea_towel(p):
    p.shadow(128, 150, y=240, h=6, opacity=.1)
    lin, red = "#f1ead8", "#c23b33"
    p.tube("M128,22 L128,40 C128,48 140,48 140,36", BRASS, 6)
    p.circle(128, 20, 9, BRASS, width=2.4)
    p.circle(126, 18, 3, shade(BRASS, .5), line=False)
    p.tube("M120,58 C118,48 122,42 128,42 C134,42 138,48 136,58", red, 4, width=2)
    towel = smooth([(64, 54, 0), (106, 52), (128, 58), (150, 52), (192, 54, 0), (190, 140), (196, 226, 0), (160, 222), (128, 228), (96, 222),
                    (60, 226, 0), (66, 140)], t=.9)
    p.path(towel, lin)
    with p.clip(towel):
        p.path(smooth([(150, 40), (200, 40), (204, 240), (160, 240), (168, 150)]), shade(lin, -.1), line=False)
        for y in (72, 86, 190, 204):
            p.path(rect_d(40, y, 180, 7 if y in (86, 190) else 4), red, line=False)
        folds(p, [[(100, 100), (96, 160), (100, 220)], [(150, 100), (156, 160), (152, 220)], [(80, 120), (78, 170)]], shade(lin, -.28), 2, .7)
    p.path(towel, "none", line=outline(lin))


@A(HH, "window-blind", "Window blind", word="blind", note="a roller blind half drawn in a window")
def window_blind(p):
    p.shadow(128, 236, h=8)
    fr = "#f2f0ea"
    p.rect(26, 18, 204, 196, fr)
    glass = rect_d(40, 32, 176, 168)
    p.path(glass, "#a9d3ea")
    with p.clip(glass):
        p.path(smooth([(150, 168), (164, 154), (184, 158), (196, 148), (214, 156), (222, 176), (150, 180)]), WHITE, line=False, opacity=.9)
        p.path(smooth([(40, 190), (90, 176), (140, 186), (216, 172), (216, 200), (40, 200)]), "#8fb46a", line=False)
        p.path(poly([(40, 200), (80, 120), (100, 120), (60, 200)]), WHITE, line=False, opacity=.25)
    p.path(glass, "none", line=shade(fr, -.35), width=2)
    p.rect(122, 32, 12, 168, fr, width=2)
    p.rect(40, 112, 176, 10, fr, width=2)
    bl = "#e9d9b4"
    fab = rect_d(36, 36, 184, 98)
    p.path(fab, bl)
    with p.clip(fab):
        p.stroke(" ".join(seg(36, y, 220, y) for y in range(46, 134, 10)), shade(bl, -.1), 1.4, .8)
        p.path(rect_d(190, 30, 40, 110), shade(bl, -.1), line=False)
    rod(p, (32, 34), (224, 34), 14, shade(bl, -.05))
    rod(p, (34, 134), (222, 134), 9, WOOD)
    p.stroke(seg(128, 138, 128, 162), "#8a7a60", 2)
    p.path(smooth([(128, 158), (134, 166), (132, 176), (128, 178), (124, 176), (122, 166)]), WOOD, width=2)
    p.rect(14, 208, 228, 14, shade(fr, -.04), r=3)
    p.rect(16, 208, 224, 4, shade(fr, -.15), line=False)


@A(HH, "make-up", "Make-up set", word="make-up", note="lipstick, an open powder compact and a powder brush")
def make_up(p):
    p.shadow(124, 230, h=10)
    G = "#d8ae46"
    p.oval(88, 128, 58, 56, G)
    p.oval(88, 128, 50, 48, "#d7e7ee", line=shade(G, -.3), width=2)
    with p.clip(oval_d(88, 128, 50, 48)):
        p.stroke(seg(50, 140, 90, 86) + seg(66, 156, 104, 104), WHITE, 7, .7)
    p.rect(70, 178, 36, 8, shade(G, -.15), r=2, width=2)
    flat_ellipse(p, 88, 196, 62, 18, G, thick=8)
    p.oval(88, 196, 48, 13, "#eac0a2", line=shade("#eac0a2", -.35), width=2)
    speckle(p, oval_d(88, 196, 48, 13), (40, 182, 136, 210), 14, 1.4, shade("#eac0a2", .3), seed=2)
    lx = 196
    prof = [(152, 19), (224, 19)]
    v = vessel(p, prof, G, cx=lx, open_=False)
    p.path(rect_d(lx - 19, 176, 38, 4), shade(G, -.3), line=False)
    vessel(p, [(122, 15), (152, 15)], "#c9ced4", cx=lx, open_=False)
    lip = "#c2203a"
    bul = smooth([(lx - 12, 124, 0), (lx - 12, 92), (lx - 6, 78), (lx + 12, 64, 0), (lx + 12, 124, 0)], t=.6)
    p.path(bul, lip)
    p.sheen(bul, lx - 8, lx - 3, WHITE, .5)
    p.oval(lx, 152, 19, 5, shade(G, .15), width=2)
    rod(p, (14, 230), (112, 214), 12, "#2f2b2a", w1=10)
    p.path(capsule_d((108, 216), (128, 212), 14, 14), "#c9ced4")
    br = smooth([(126, 206), (150, 196), (172, 200), (180, 212), (170, 224), (148, 226), (126, 220)])
    p.path(br, "#c9a07a")
    with p.clip(br):
        p.stroke(" ".join(seg(126, 212 + i * 2, 180, 208 + i * 3) for i in range(-4, 6)), shade("#c9a07a", -.25), 1.2, .7)
        p.path(smooth([(160, 190), (190, 200), (180, 228), (164, 214)]), "#3a2a24", line=False, opacity=.0)


@A(HH, "tweezers", "Tweezers", word="tweezers", note="slanted steel tweezers")
def tweezers(p):
    tool_shadow(p, 128, 190, y=228)
    with placed(p, 128, 126, 38, 224):
        for k in (-1, 1):
            tip = (-6, 212) if k < 0 else (8, 220)
            inner_tip = (-1, 214) if k < 0 else (1, 217)
            pts = [(0, 14), (k * 15, 14), (k * 15, 120), (k * 12, 170), tip, inner_tip, (k * 2, 168), (k * 2, 120)]
            p.path(poly(pts), "#c8cfd6" if k < 0 else "#aeb6be", width=2.4)
            hatch(p, poly(pts), [(-16, y, 16, y) for y in range(70, 120, 6)], "#7b848c", 1.6, .9)
        p.path(rect_d(-15, 0, 30, 20, (13, 13, 0, 0)), "#bcc3ca", width=2.4)
        p.stroke(seg(-10, 22, -10, 64) + seg(-10, 124, -8, 166), WHITE, 2, .8)

# ---- containers: wood and wicker ----------------------------------------------------------------------------------------
def wood_bucket(p, cx, prof, fill=WOOD, water=True, hoops=None, bail=True, hoop=IRON):
    """a staved wooden bucket on profile prof (top rim first), iron hoops at the given (y0, y1) bands, water inside"""
    v = vessel(p, prof, fill, cx=cx, open_=False)
    staves(p, v["d"], prof, cx, 9, shade(fill, -.35), 1.6)
    for y0, y1 in hoops or ():
        ring(p, prof, y0, y1, hoop, v["d"], cx=cx, line=outline(hoop))
    yt, rt = prof[0]
    rim_ellipse(p, cx, yt, rt, rt * .3, fill, inside=shade(fill, -.3), contents="#6fb3d6" if water else None, depth=.3)
    return v


@A(CO, "bucket", "Bucket", "items/tools/bucket", "bucket", note="a staved wooden bucket with an iron bail handle")
def bucket(p):
    p.shadow(128, 150, h=10)
    prof = [(110, 66), (160, 60), (214, 52)]
    p.tube("M62,116 C58,22 198,22 194,116", IRON, 6)
    for x in (58, 198):
        p.rect(x - 6, 100, 12, 26, IRON, r=3, width=2)
    wood_bucket(p, 128, prof, hoops=[(128, 138), (196, 206)])
    for x in (58, 198):
        p.circle(x, 108, 3.5, shade(IRON, .5), line=False)
    p.stroke(smooth([(100, 112), (118, 118), (150, 116)], closed=False), WHITE, 3, .6)


@A(CO, "barrel", "Barrel", "items/furniture/barrel", "barrel", note="a staved oak barrel with iron hoops")
def barrel(p):
    p.shadow(128, 160, h=10)
    w = "#b07a46"
    prof = [(44, 58), (80, 70), (128, 76), (176, 70), (214, 58)]
    v = vessel(p, prof, w, open_=False)
    staves(p, v["d"], prof, 128, 11, shade(w, -.38), 1.6)
    for y0, y1 in ((52, 62), (88, 98), (160, 170), (196, 206)):
        ring(p, prof, y0, y1, "#53565c", v["d"], line=outline("#53565c"))
    head = oval_d(128, 44, 58, 17)
    p.path(head, shade(w, .12), line=outline(w))
    with p.clip(oval_d(128, 46, 52, 14)):
        p.path(oval_d(128, 46, 52, 14), shade(w, .25), line=False)
        p.stroke(seg(70, 40, 190, 40) + seg(70, 50, 190, 50), shade(w, -.2), 1.6)
    p.oval(128, 46, 52, 14, "none", line=shade(w, -.3), width=2)
    p.circle(142, 128, 6, shade(w, -.45), width=2)


@A(CO, "cask", "Cask", "items/furniture/cask", "barrel", note="a cask lying on its wooden cradle, a brass tap in its head")
def cask(p):
    p.shadow(128, 224, h=10)
    w = "#b07a46"
    for x in (82, 178):
        p.box(x - 22, 196, 44, 32, 10, 8, WOOD_D)
    with rot(p, 128, 128, -90):
        prof = [(44, 58), (80, 70), (128, 76), (176, 70), (220, 58)]
        with p.group("translate(-6,10)"):
            v = vessel(p, prof, w, open_=False, sheen=None, side=0)
            with p.clip(v["d"]):
                p.path(band_d(prof, 128, -1.3, -.55), shade(w, -.2), line=False)
                p.path(band_d(prof, 128, .45, .72), shade(w, .4), line=False, opacity=.8)
            staves(p, v["d"], prof, 128, 11, shade(w, -.38), 1.6)
            for y0, y1 in ((52, 62), (88, 98), (160, 170), (202, 212)):
                ring(p, prof, y0, y1, "#53565c", v["d"], line=outline("#53565c"))
            p.path(oval_d(128, 44, 58, 17), shade(w, .12), line=outline(w))
            p.oval(128, 46, 52, 14, shade(w, .25), line=shade(w, -.3), width=2)
    for x in (82, 178):
        p.path(poly([(x - 30, 206), (x - 22, 186), (x + 22, 186), (x + 30, 206)]), WOOD_D)
    T = BRASS
    p.rect(30, 130, 16, 14, T, r=3, width=2.2)
    p.path(poly([(14, 138), (32, 132), (32, 144), (24, 146), (24, 166), (16, 166), (16, 146)]), T, width=2.2)
    p.rect(12, 124, 18, 8, shade(T, -.1), r=3, width=2)
    p.stroke(seg(18, 136, 28, 134), WHITE, 2, .7)


@A(CO, "basket", "Basket", "items/tools/basket", "basket", note="a round wicker market basket with a tall arched handle")
def basket(p):
    p.shadow(128, 190, h=10)
    prof = [(120, 84), (150, 80), (208, 62)]
    d = lathe_d(prof)
    yt, rt = prof[0]
    p.tube("M50,124 C46,10 210,10 206,124", WICKER, 14)
    p.stroke(" ".join(seg(50 + i * 13, 40 - 30 * math.sin(math.pi * i / 12) + 30, 56 + i * 13, 48 - 30 * math.sin(math.pi * i / 12) + 30)
                      for i in range(1, 12)), shade(WICKER, -.4), 2, .7)
    p.path(d, WICKER)
    weave(p, d, 40, 116, 216, 232, WICKER, cw=14, ch=9)
    p.path(d, "none", line=outline(WICKER))
    p.oval(128, yt, rt, rt * .3, shade(WICKER, -.4))
    with p.clip(oval_d(128, yt, rt, rt * .3)):
        for x, y, c in ((100, 116, "#d9412f"), (132, 112, "#e4b62a"), (158, 118, "#d9412f"), (118, 126, "#8bbd3b"), (148, 128, "#d9412f")):
            p.circle(x, y, 16, c, width=2.4)
            p.circle(x - 5, y - 6, 4, shade(c, .5), line=False)
    p.path(arc_d(128, yt, rt, rt * .3, 0, 180), "none", line=shade(WICKER, -.15), width=10)
    p.path(arc_d(128, yt, rt, rt * .3, 0, 180), "none", line=outline(WICKER), width=2)
    p.tube("M50,124 C49,104 49,90 50,80", WICKER, 14)
    p.tube("M206,124 C207,104 207,90 206,80", WICKER, 14)


@A(CO, "hamper", "Picnic hamper", "items/tools/hamper", "picnic", note="a lidded wicker hamper with leather straps")
def hamper(p):
    p.shadow(132, 220, h=10)
    x, y, w, h, dx, dy = 30, 122, 160, 100, 42, 32
    fd, td, sd = p.box(x, y, w, h, dx, dy, WICKER)
    weave(p, fd, x, y, x + w, y + h, WICKER, cw=16, ch=10)
    weave(p, sd, x + w, y - dy, x + w + dx, y + h, shade(WICKER, -.15), cw=14, ch=10)
    p.path(fd, "none", line=outline(WICKER)); p.path(sd, "none", line=outline(WICKER))
    ly = y - 18
    lf, lt, ls = p.box(x - 4, ly, w + 8, 22, dx, dy, shade(WICKER, .05))
    weave(p, lt, x - 4, ly - dy, x + w + dx + 4, ly, shade(WICKER, .15), cw=18, ch=10)
    p.path(lt, "none", line=outline(WICKER))
    p.path(lf, "none", line=outline(WICKER), width=3)
    for sx in (66, 154):
        p.path(poly([(sx - 8, ly), (sx + 8, ly), (sx + 8 + dx, ly - dy), (sx - 8 + dx, ly - dy)]), shade(LEATHER, .08), width=2.4)
        strap(p, [(sx, ly), (sx, y + 50)], 16, LEATHER)
        buckle(p, sx, y + 24, 22, 16, BRASS)
    hx, hy = x + w / 2 + dx / 2, ly - dy / 2
    p.tube("M%s,%s C%s,%s %s,%s %s,%s" % (f(hx - 30), f(hy), f(hx - 26), f(hy - 38), f(hx + 26), f(hy - 38), f(hx + 30), f(hy)), LEATHER, 9)
    for k in (-1, 1):
        p.rect(hx + k * 30 - 8, hy - 5, 16, 10, BRASS, r=3, width=2)


@A(CO, "sack", "Sack", "items/tools/sack-standing", "sack", note="a full burlap sack tied at the neck")
def sack(p):
    p.shadow(128, 190, h=10)
    B = BURLAP
    body = smooth([(108, 82), (84, 104), (52, 150), (40, 200), (52, 226, 0), (128, 230), (204, 226, 0), (216, 200), (204, 150), (172, 104), (148, 82)])
    p.path(body, B)
    burlap(p, body, (36, 76, 222, 232), shade(B, -.2))
    with p.clip(body):
        p.path(smooth([(170, 90), (230, 160), (220, 240), (160, 240), (190, 170)]), shade(B, -.18), line=False, opacity=.8)
        p.path(smooth([(70, 150), (86, 120), (96, 140), (84, 190)]), shade(B, .25), line=False, opacity=.6)
        folds(p, [[(112, 88), (100, 124), (96, 160)], [(146, 88), (156, 120), (166, 150)], [(128, 90), (130, 130)]], shade(B, -.38), 2, .7)
    p.path(body, "none", line=outline(B))
    top = smooth([(110, 80, 0), (92, 56), (80, 34), (98, 40), (108, 26), (122, 38), (134, 24), (148, 38), (162, 30), (168, 48), (148, 80, 0)], t=.8)
    p.path(top, shade(B, .05))
    burlap(p, top, (76, 20, 180, 84), shade(B, -.2))
    p.path(top, "none", line=outline(B))
    p.path(rect_d(102, 74, 52, 12, 6), "#8a6a3e", width=2.4)
    p.tube(smooth([(150, 82), (166, 98), (160, 116)], closed=False), "#8a6a3e", 5)
    p.tube(smooth([(144, 84), (150, 104), (140, 118)], closed=False), "#8a6a3e", 5)


@A(CO, "crate", "Crate", "items/tools/crate", "crate", note="an open slatted wooden crate")
def crate(p):
    p.shadow(132, 220, h=10)
    w = "#d3a467"
    x, y, W, H, dx, dy = 32, 112, 156, 112, 42, 34
    p.path(poly([(x, y), (x + dx, y - dy), (x + W + dx, y - dy), (x + W + dx, y + H - dy), (x + W, y + H), (x, y + H)]), "#5a3e22")
    p.path(poly([(x + dx + 8, y - dy + 6), (x + W + dx - 6, y - dy + 6), (x + W - 4, y - 6), (x + 6, y - 6)]), "#3e2a16", line=False)
    sl = [(y + 4, y + 30), (y + 42, y + 68), (y + 80, y + 108)]
    for a, b in sl:
        p.rect(x, a, W, b - a, w, r=1)
        grain_lines(p, rect_d(x, a, W, b - a), x, x + W, (a + 8, a + 17), shade(w, -.3), seed=a)
        p.path(poly([(x + W, a), (x + W + dx, a - dy), (x + W + dx, b - dy), (x + W, b)]), shade(w, -.2))
    p.path(poly([(x, y), (x + dx, y - dy), (x + W + dx, y - dy), (x + W, y)]), "none", line=outline(w), width=2)
    p.path(poly([(x + 2, y - 4), (x + W + 2, y - 4), (x + W + dx - 2, y - dy), (x + dx, y - dy)]), "none", line=shade(w, .1), width=6)
    p.path(poly([(x + 2, y - 4), (x + W + 2, y - 4), (x + W + dx - 2, y - dy), (x + dx, y - dy)]), "none", line=outline(w), width=1.6, opacity=.6)
    for px in (x, x + W - 14):
        p.rect(px, y, 14, H, shade(w, -.08))
        p.stroke(dots_d([(px + 7, yy) for yy in (y + 17, y + 55, y + 94)]), "#4a4d53", 3.5)
    p.path(poly([(x + W, y), (x + W + 12, y - 10), (x + W + 12, y + H - 10), (x + W, y + H)]), shade(w, -.28))
    p.path(poly([(x + W + dx - 12, y - dy + 10), (x + W + dx, y - dy), (x + W + dx, y + H - dy), (x + W + dx - 12, y + H - dy + 10)]), shade(w, -.28))


@A(CO, "cardboard-box", "Cardboard box", word="box", note="a closed cardboard box sealed with tape")
def cardboard_box(p):
    p.shadow(132, 224, h=10)
    c = "#c8975a"
    x, y, W, H, dx, dy = 28, 104, 156, 120, 52, 42
    fd, td, sd = p.box(x, y, W, H, dx, dy, c, top=shade(c, .14), side=shade(c, -.16))
    p.stroke(seg(x + dx / 2, y - dy / 2, x + W + dx / 2, y - dy / 2), shade(c, -.3), 2)
    tape = "#a8743a"
    a0, a1 = .36, .64
    p.path(poly([(x + dx * a0, y - dy * a0), (x + dx * a1, y - dy * a1), (x + W + dx * a1, y - dy * a1), (x + W + dx * a0, y - dy * a0)]), tape,
           line=shade(tape, -.3), width=1.6, opacity=.92)
    p.path(poly([(x + W + dx * a0, y - dy * a0), (x + W + dx * a1, y - dy * a1), (x + W + dx * a1, y - dy * a1 + 46), (x + W + dx * a0, y - dy * a0 + 46)]),
           tape, line=shade(tape, -.3), width=1.6, opacity=.92)
    p.stroke(seg(x + 12, y + 18, x + 34, y + 18) + seg(x + 12, y + 26, x + 28, y + 26), shade(c, -.25), 2, .8)
    p.path(poly([(x + 112, y + 70), (x + 136, y + 70), (x + 136, y + 104), (x + 112, y + 104)]), "none", line=shade(c, -.3), width=2)
    p.path(poly([(x + 117, y + 86), (x + 124, y + 76), (x + 131, y + 86)]) + " " + seg(x + 124, y + 78, x + 124, y + 98), "none", line=shade(c, -.3), width=2)


@A(CO, "parcel", "Parcel", word="small parcel", note="a brown-paper parcel tied with string, stamps and a blank label")
def parcel(p):
    p.shadow(130, 210, h=10)
    c = "#c9a26b"
    x, y, W, H, dx, dy = 42, 132, 136, 86, 50, 40
    fd, td, sd = p.box(x, y, W, H, dx, dy, c, top=shade(c, .15), side=shade(c, -.18))
    with p.clip(fd):
        p.stroke(seg(x, y + 30, x + 50, y + 50) + seg(x + 100, y + 10, x + W, y + 40), shade(c, -.2), 1.6, .7)
    p.path(poly([(x + W, y + H - 20), (x + W + 20, y + H - 34), (x + W, y + H - 6)]), shade(c, -.28), width=1.6)
    S = "#efe6d0"
    tw = 3.5
    cxf, cyt = x + W * .45, y - dy / 2
    for d in (seg(cxf, y, cxf, y + H), seg(x + W, y + H * .5, x + W + dx, y + H * .5 - dy),
              seg(cxf, y, cxf + dx, y - dy), seg(x + dx * .5, y - dy * .5, x + W + dx * .5, y - dy * .5)):
        p.stroke(d, shade(S, -.5), tw + 2); p.stroke(d, S, tw)
    bx, by = cxf + dx * .5, y - dy * .5
    for a in (-1, 1):
        p.tube(smooth([(bx, by), (bx + a * 16, by - 18), (bx + a * 26, by - 8), (bx + a * 6, by - 2)], closed=False), S, 3.5, width=1.6)
    p.tube(smooth([(bx, by), (bx - 10, by + 10), (bx - 14, by + 22)], closed=False), S, 3.5, width=1.6)
    p.tube(smooth([(bx, by), (bx + 12, by + 8), (bx + 20, by + 18)], closed=False), S, 3.5, width=1.6)
    p.circle(bx, by, 4, S, width=1.6)
    p.rect(x + 76, y + 50, 50, 28, WHITE, r=2, width=2)
    label_lines(p, x + 82, x + 118, y + 58, 3, 6, "#9aa0a8", 2)
    from officelib import perf_d
    for i, col in enumerate(("#3f6fb2", "#c23b33")):
        sx = x + 12 + i * 26
        p.path(perf_d(sx, y + 52, 22, 26, 2, 6), WHITE, line="#8c939b", width=1.2)
        p.rect(sx + 3, y + 55, 16, 20, col, line=False)
        p.circle(sx + 11, y + 63, 4, shade(col, .5), line=False)
    p.circle(x + 40, y + 24, 9, "#a8322e", width=2)
    p.circle(x + 40, y + 24, 4, shade("#a8322e", .25), line=False)


@A(CO, "gift-box", "Gift box", word="gift", note="a dotted box tied with a ribbon and a big bow")
def gift_box(p):
    p.shadow(128, 200, h=10)
    c, rb = "#d8453b", "#f2c230"
    x, y, W, H, dx, dy = 44, 132, 128, 92, 40, 30
    fd, td, sd = p.box(x, y, W, H, dx, dy, c)
    for d, k in ((fd, 0), (sd, 1)):
        with p.clip(d):
            pts = [(xx + (yy // 22 % 2) * 11, yy) for xx in range(x + 6, x + W + dx, 22) for yy in range(y - dy + 14, y + H, 22)]
            p.stroke(dots_d(pts), WHITE if not k else shade(WHITE, -.15), 7, .85)
    lf, lt, ls = p.box(x - 6, y - 24, W + 12, 26, dx, dy, shade(c, .06))
    def band(face_pts):
        p.path(poly(face_pts), rb, line=shade(rb, -.45), width=2)
    cx = x + W / 2
    band([(cx - 10, y + 2), (cx + 10, y + 2), (cx + 10, y + H), (cx - 10, y + H)])
    band([(cx - 12, y - 24), (cx + 12, y - 24), (cx + 12, y + 2), (cx - 12, y + 2)])
    band([(cx - 12, y - 24), (cx + 12, y - 24), (cx + 12 + dx, y - 24 - dy), (cx - 12 + dx, y - 24 - dy)])
    band([(x - 6 + dx * .38, y - 24 - dy * .38), (x - 6 + W + 12 + dx * .38, y - 24 - dy * .38), (x - 6 + W + 12 + dx * .62, y - 24 - dy * .62),
          (x - 6 + dx * .62, y - 24 - dy * .62)])
    band([(x + W + 6, y - 24 + 0), (x + W + 6 + dx * .38, y - 24 - dy * .38), (x + W + 6 + dx * .38, y - 24 - dy * .38 + 26), (x + W + 6, y + 2)])
    sy = (x + W + 6 + dx * .5, y - 24 - dy * .5 + 13)
    bx, by = cx + dx * .5, y - 24 - dy * .5
    for a in (-1, 1):
        lp = smooth([(bx, by, 0), (bx + a * 20, by - 34), (bx + a * 44, by - 40), (bx + a * 48, by - 22), (bx + a * 30, by - 8)], t=.9)
        p.path(lp, rb, line=shade(rb, -.45), width=2.4)
        p.path(smooth([(bx + a * 8, by - 6), (bx + a * 24, by - 26), (bx + a * 38, by - 28), (bx + a * 30, by - 14)]), shade(rb, -.2), line=False)
    for a in (-1, 1):
        p.path(poly([(bx, by), (bx + a * 12, by + 24), (bx + a * 6, by + 20), (bx + a * 2, by + 28)]), shade(rb, -.1), line=shade(rb, -.45), width=2)
    p.oval(bx, by - 2, 10, 8, shade(rb, .1), line=shade(rb, -.45), width=2.4)


# ---- containers: jars, bottles, cans ------------------------------------------------------------------------------------
@A(CO, "amphora", "Amphora", "items/tableware/amphora", note="a two-handled transport amphora, its pointed toe set in sand")
def amphora(p):
    p.shadow(128, 170, h=9)
    c = "#c9794a"
    for k in (-1, 1):
        p.tube(smooth([(128 + k * 14, 50), (128 + k * 34, 46), (128 + k * 44, 64), (128 + k * 44, 96)], closed=False), c, 10)
    prof = [(30, 20), (38, 16), (78, 15), (96, 34), (118, 50), (150, 50), (176, 38), (198, 20), (212, 9), (220, 7)]
    v = vessel(p, prof, c, open_=False)
    rim_ellipse(p, 128, 30, 20, 6, c)
    ring(p, prof, 30, 38, shade(c, -.18), v["d"])
    p.path(capsule_d((128, 214), (128, 226), 14, 10), shade(c, -.1))
    p.path(smooth([(40, 232, 0), (70, 218), (110, 212), (150, 212), (190, 218), (216, 232, 0)], t=.8), "#e2c48a")
    p.stroke(dots_d([(80, 224), (100, 218), (160, 220), (178, 226), (128, 222)]), shade("#e2c48a", -.25), 3)


@A(CO, "pithos", "Pithos", "items/tools/pithos", note="a huge Minoan storage jar with raised rope bands and lug handles")
def pithos(p):
    p.shadow(128, 200, h=12)
    c = "#d4a27a"
    prof = [(22, 46), (30, 44), (42, 54), (76, 86), (116, 96), (160, 86), (196, 66), (216, 52)]
    v = vessel(p, prof, c, open_=False)
    yt, rt = prof[0]
    with p.clip(v["d"]):
        for y0, y1 in ((60, 70), (110, 120), (156, 166), (194, 202)):
            rd = ring_d(prof, 128, y0, y1)
            p.path(rd, shade(c, -.1), line=outline(c), width=1.5)
            with p.clip(rd):
                r0 = r_at(prof, y0)
                p.stroke(" ".join("M%d,%dl6,-%d" % (x, y1 + r0 * .3 + 6, y1 - y0 + 12) for x in range(int(128 - r0 * 1.1), int(128 + r0 * 1.1), 8)),
                         shade(c, -.32), 1.6, .8)
    for x in (68, 128, 188):
        k = (x - 128) / 60
        y = 88 + abs(k) * -6
        p.path(rect_d(x - 10, y, 20, 14, 7), shade(c, .08), width=2.4)
        p.oval(x, y + 7, 4, 3, shade(c, -.45), line=False)
    p.oval(128, 22, 46, 13, shade(c, .1))
    p.oval(128, 23, 34, 9, shade(c, -.45), width=2)


@A(CO, "storage-jar", "Storage jar", "items/tools/storage-jar", "jar", note="a glazed earthenware crock with a lid")
def storage_jar(p):
    p.shadow(128, 170, h=10)
    c, cr = "#8a4a24", "#e6d2a4"
    prof = [(76, 48), (90, 60), (132, 72), (186, 66), (214, 54)]
    v = vessel(p, prof, c, open_=False)
    with p.clip(v["d"]):
        p.path(smooth([(40, 60), (216, 60), (216, 120), (196, 124), (184, 140, 0), (172, 122), (150, 126), (138, 148, 0), (126, 124), (100, 128),
                       (88, 144, 0), (76, 122), (40, 120)], t=.7), cr, line=shade(cr, -.4), width=2)
        p.path(band_d(prof, 128, .5, 1.3), "#000", line=False, opacity=.14)
        p.path(band_d(prof, 128, -.75, -.55), WHITE, line=False, opacity=.35)
    for k in (-1, 1):
        p.path(rect_d(128 + k * 66 - 8, 96, 16, 16, 6), cr, width=2.4)
    rim_ellipse(p, 128, 76, 48, 14, cr)
    lid(p, 128, 74, 52, 24, cr, knob=shade(cr, -.1))


@A(CO, "canopic-jar", "Canopic jar", word="jar", note="an Egyptian calcite jar whose lid is the human head of Imsety")
def canopic_jar(p):
    p.shadow(128, 130, h=8)
    al = "#efe6d0"
    prof = [(98, 44), (106, 52), (126, 52), (170, 44), (208, 36), (222, 35)]
    v = vessel(p, prof, al, open_=False, light=.5, side=-.12)
    p.oval(128, 98, 44, 12, shade(al, -.06))
    nb, ng = "#3a6ea8", "#e0b43c"
    hood = smooth([(86, 102, 0), (86, 72), (94, 42), (128, 28), (162, 42), (170, 72), (170, 102, 0), (150, 100), (148, 66), (108, 66), (106, 100)], t=.8)
    p.path(hood, nb)
    with p.clip(hood):
        p.stroke(" ".join(seg(70, yy, 190, yy) for yy in range(38, 104, 10)), ng, 4)
    p.path(hood, "none", line=outline(nb))
    sk = "#d29a62"
    face = smooth([(108, 56), (128, 48), (148, 56), (146, 80), (138, 94), (128, 98), (118, 94), (110, 80)])
    p.path(face, sk)
    p.path(smooth([(102, 52), (128, 38), (154, 52), (146, 58), (128, 50), (110, 58)]), nb, line=outline(nb), width=2.4)
    p.stroke(seg(111, 63, 123, 63) + seg(133, 63, 145, 63), "#2a2420", 2.4)
    for xx in (117, 139):
        p.path(smooth([(xx - 6, 70, 0), (xx, 66), (xx + 6, 70, 0), (xx, 73)], t=.7), WHITE, line="#2a2420", width=1.6)
        p.circle(xx, 70, 2, "#2a2420", line=False)
    p.stroke(seg(124, 70, 128, 82) + seg(128, 82, 125, 84), shade(sk, -.35), 1.6)
    p.stroke(smooth([(122, 89), (128, 91), (134, 89)], closed=False), "#9a4a3a", 2.2)


@A(CO, "ming-vase", "Porcelain vase", word="porcelain", note="a Chinese blue-and-white porcelain vase, front view")
def ming_vase(p):
    p.shadow(128, 140, h=8)
    W, B = "#f3f5f8", "#2b4a9a"
    prof = [(30, 22), (40, 18), (50, 24), (70, 56), (100, 70), (150, 60), (196, 40), (214, 34), (222, 38)]
    v = vessel(p, prof, W, open_=False, light=.0, sheen=None, side=-.08)
    with p.clip(v["d"]):
        p.path(band_d(prof, 128, -1.3, -.2), W, line=False, opacity=0)
        for y0, y1 in ((44, 50), (90, 96), (190, 196)):
            p.path(rect_d(40, y0, 176, y1 - y0), B, line=False)
        p.path(" ".join(smooth([(x - 14, 50, 0), (x - 10, 66), (x, 82, 0), (x + 10, 66), (x + 14, 50, 0)], t=.8) for x in range(30, 240, 28)),
               "none", line=B, width=3)
        scroll = smooth([(50, 130), (70, 110), (92, 128), (112, 150), (134, 130), (156, 108), (178, 128), (200, 150), (214, 136)], closed=False)
        p.stroke(scroll, B, 3)
        for x, y in ((70, 140), (128, 112), (178, 150)):
            pet = " ".join(oval_d(x + 8 * math.cos(math.radians(a)), y + 8 * math.sin(math.radians(a)), 7, 4.5, a) for a in range(0, 360, 60))
            p.path(pet, B, line=False)
            p.circle(x, y, 3.5, W, line=False)
        for x, y, a in ((92, 116, -30), (150, 136, 30), (110, 158, 40), (196, 124, -40), (60, 118, 20), (166, 108, -20)):
            p.path(oval_d(x, y, 9, 4, a), B, line=False)
        p.path(" ".join(rect_d(x, 198, 14, 24, (7, 7, 0, 0)) for x in range(38, 220, 18)), "none", line=B, width=2.4)
    p.oval(128, 30, 22, 6, shade(W, -.1))
    p.oval(128, 31, 14, 3.5, "#9aa6b8", line=False)


@A(CO, "bottle", "Bottle", "items/tableware/bottle", "bottle", note="a stoppered glass bottle, half full")
def bottle(p):
    p.shadow(128, 110, h=8)
    prof = [(34, 14), (40, 13), (80, 13), (102, 28), (122, 42), (140, 46), (218, 46)]
    d = lathe_d(prof)
    p.path(d, GLASS_G, line="#6f9a8a", width=3, opacity=.95)
    with p.clip(d):
        p.path(rect_d(60, 150, 140, 90), "#9ed0cf", line=False, opacity=.8)
        p.oval(128, 150, 46, 10, "#bfe3e0", line="#6f9a8a", width=1.6)
        p.path(band_d(prof, 128, .55, .8), "#6f9a8a", line=False, opacity=.25)
        p.path(band_d(prof, 128, -.72, -.5), WHITE, line=False, opacity=.75)
    p.oval(128, 34, 14, 4, GLASS_G, line="#6f9a8a", width=2)
    cork = "#c99a62"
    cd_ = rect_d(117, 12, 22, 26, (4, 4, 2, 2))
    p.path(cd_, cork)
    speckle(p, cd_, (117, 12, 139, 38), 6, 1.4, shade(cork, -.3), seed=2)
    p.oval(128, 13, 11, 3.5, shade(cork, .15), width=2)


@A(CO, "wine-bottle", "Wine bottle", word="bottle", note="a dark green wine bottle with a foil capsule and a blank label")
def wine_bottle(p):
    p.shadow(128, 100, h=8)
    g = "#2f4f36"
    prof = [(16, 11), (20, 11), (68, 12), (92, 32), (108, 38), (222, 38)]
    v = vessel(p, prof, g, open_=False, light=.35)
    with p.clip(v["d"]):
        p.path(band_d(prof, 128, -.7, -.52), WHITE, line=False, opacity=.35)
    foil = "#9e2233"
    p.path(rect_d(116, 14, 24, 46, (3, 3, 0, 0)), foil)
    p.rect(114, 54, 28, 8, shade(foil, -.12), r=2, width=2)
    p.stroke(seg(121, 20, 121, 52), WHITE, 2.5, .4)
    lab = "#f1e8d2"
    L = rect_d(92, 132, 72, 66, 3)
    p.path(L, lab)
    p.rect(98, 138, 60, 54, "none", line="#b48a3a", width=1.8)
    p.path(smooth([(128, 146), (136, 154), (128, 168), (120, 154)]), "#7a2a3a", line=False)
    p.stroke(dots_d([(124, 152), (132, 152), (128, 158), (122, 160), (134, 160)]), "#9a3a4a", 6)
    p.stroke(seg(128, 144, 130, 140), "#5a8a3a", 2)
    label_lines(p, 108, 148, 176, 2, 6, "#8a7a5a", 2)


@A(CO, "canteen", "Water canteen", note="a soldier's round tin canteen in a canvas cover, cork on a chain, leather sling")
def canteen(p):
    p.shadow(128, 150, h=9)
    lea, cv = "#7a4a2a", "#c9b07a"
    p.tube("M60,120 C52,40 72,20 128,18 C184,20 204,40 196,120", lea, 9)
    dashed(p, "M60,120 C52,40 72,20 128,18 C184,20 204,40 196,120", shade(lea, .4), 1.2, "3 3")
    p.oval(136, 150, 76, 76, shade(cv, -.25))
    p.oval(128, 150, 76, 76, cv)
    face = oval_d(128, 150, 76, 76)
    with p.clip(face):
        p.path(oval_d(150, 168, 72, 72), shade(cv, -.1), line=False)
        p.path(oval_d(100, 122, 22, 30, -30), shade(cv, .3), line=False, opacity=.6)
    for r in (58, 40, 22):
        p.oval(128, 150, r, r, "none", line=shade(cv, -.3), width=2)
        p.stroke(arc_d(128, 150, r - 3, r - 3, 190, 260), shade(cv, .35), 2, .8)
    dashed(p, oval_d(128, 150, 70, 70), shade(cv, -.4), 1.6, "4 3")
    for x in (64, 192):
        p.rect(x - 9, 96, 18, 26, lea, r=3, width=2)
        p.rect(x - 6, 104, 12, 8, BRASS, r=2, width=1.6)
    pw = "#a8adb2"
    p.rect(116, 62, 24, 16, pw, r=3, width=2.2)
    p.oval(128, 62, 12, 4, shade(pw, .2), width=2)
    cork = "#c99a62"
    p.path(rect_d(119, 42, 18, 20, (4, 4, 2, 2)), cork)
    p.oval(128, 42, 9, 3, shade(cork, .2), width=1.8)
    chain(p, [(137, 50), (152, 56), (160, 72), (162, 88)], STEEL, 6, 2)


@A(CO, "wineskin", "Wineskin", note="a leather wine skin (bota) with a horn spout and a cord")
def wineskin(p):
    p.shadow(128, 170, h=10)
    L = "#6e3f24"
    p.tube(smooth([(128, 42), (60, 40), (36, 120), (66, 214)], closed=False), "#c23b33", 5)
    dashed(p, smooth([(128, 42), (60, 40), (36, 120), (66, 214)], closed=False), WHITE, 3, "5 5", cap="butt")
    body = smooth([(116, 70, 0), (140, 70, 0), (162, 100), (196, 150), (204, 192), (184, 222), (128, 230), (72, 222), (52, 192), (60, 150), (94, 100)], t=.9)
    p.path(body, L)
    with p.clip(body):
        p.path(smooth([(150, 100), (220, 160), (214, 240), (140, 240), (176, 180)]), shade(L, -.2), line=False)
        p.path(smooth([(80, 150), (100, 118), (110, 130), (92, 180)]), shade(L, .3), line=False, opacity=.6)
    p.path(body, "none", line=outline(L))
    dashed(p, smooth([(118, 76), (98, 104), (66, 150), (58, 190), (76, 216), (128, 224), (180, 216), (198, 190), (190, 150), (158, 104), (138, 76)],
                     closed=False), shade(L, .45), 1.6, "4 3")
    p.rect(110, 62, 36, 12, "#2a2420", r=4, width=2)
    p.path(poly([(116, 62), (140, 62), (134, 34), (122, 34)]), "#e6d6b0", width=2.4)
    p.rect(118, 22, 20, 14, "#2a2420", r=3, width=2)
    p.circle(66, 214, 6, BRASS, width=2)


@A(CO, "jerrycan", "Jerrycan", word="canister", note="a pressed-steel fuel can with three handles and a clamp cap")
def jerrycan(p):
    p.shadow(128, 200, h=10)
    g = "#5c6b3a"
    x, y, W, H, dx, dy = 44, 56, 140, 170, 30, 22
    fd, td, sd = p.box(x, y, W, H, dx, dy, g)
    p.path(fd, "none", line=False)
    with p.clip(fd):
        for d_ in (seg(x + 18, y + 22, x + W - 18, y + H - 22), seg(x + W - 18, y + 22, x + 18, y + H - 22)):
            p.stroke(d_, shade(g, -.25), 16)
            p.stroke(d_, shade(g, .14), 10)
        p.path(rect_d(x + 6, y + 6, W - 12, H - 12, 8), "none", line=shade(g, .14), width=3)
        p.path(rect_d(x + 9, y + 9, W - 18, H - 18, 6), "none", line=shade(g, -.22), width=2)
    p.stroke(seg(x - 2, y + H / 2, x + W + 2, y + H / 2), shade(g, -.3), 3)
    for i in range(3):
        hx = x + 46 + i * 26 + dx * .5
        p.path(rect_d(hx - 5, y - dy * .5 - 22, 10, 22, 3), shade(g, -.05), width=2.2)
    p.path(rect_d(x + 40 + dx * .5, y - dy * .5 - 28, 68, 10, 4), shade(g, .1), width=2.4)
    sx, sy = x + 18 + dx * .3, y - dy * .3
    p.path(rect_d(sx - 12, sy - 22, 24, 20, 4), shade(g, -.1), width=2.2)
    p.oval(sx, sy - 22, 12, 4, shade(g, .15), width=2)
    p.stroke(seg(sx + 6, sy - 26, sx + 22, sy - 6), STEEL, 4)


@A(CO, "milk-churn", "Milk churn", note="a tall steel churn with a narrow neck, mushroom lid and two bar handles")
def milk_churn(p):
    p.shadow(128, 150, h=9)
    S = "#c3cad1"
    for k in (-1, 1):
        p.tube(smooth([(128 + k * 44, 90, 0), (128 + k * 74, 90, 0), (128 + k * 74, 124, 0), (128 + k * 58, 124, 0)], closed=False, t=.4), STEEL, 7)
    prof = [(52, 22), (66, 22), (78, 32), (100, 56), (114, 62), (214, 62)]
    v = vessel(p, prof, S, open_=False, light=.55)
    with p.clip(v["d"]):
        p.path(ring_d(prof, 128, 140, 148) + " " + ring_d(prof, 128, 198, 206), shade(S, -.12), line=outline(S), width=1.5)
    for k in (-1, 1):
        p.rect(128 + k * 50 - 7, 84, 14, 12, shade(S, -.15), r=3, width=2)
        p.rect(128 + k * 56 - 6, 118, 12, 12, shade(S, -.15), r=3, width=2)
    lid(p, 128, 50, 36, 22, S, knob=None)
    p.oval(128, 50, 36, 7, shade(S, -.15), width=2.2)
    p.path(rect_d(116, 20, 24, 10, 4), shade(S, -.1), width=2.2)


# ---- containers: boxes, chests, cases -----------------------------------------------------------------------------------
@A(CO, "jewellery-box", "Jewellery box", word="jewellery", note="an open wooden box lined with red velvet, a mirror in its lid, pearls spilling out")
def jewellery_box(p):
    p.shadow(132, 210, h=10)
    w, vel = "#7b3f26", "#a52a3c"
    x, y, W, H, dx, dy = 40, 150, 140, 64, 40, 30
    bx0, by0 = x + dx, y - dy
    lid_ = poly([(bx0, by0), (bx0 + W, by0), (bx0 + W + 8, by0 - 104), (bx0 + 8, by0 - 104)])
    p.path(lid_, w)
    p.path(poly([(bx0 + 8, by0 - 4), (bx0 + W - 8, by0 - 4), (bx0 + W, by0 - 96), (bx0 + 16, by0 - 96)]), vel, width=2)
    m = poly([(bx0 + 24, by0 - 18), (bx0 + W - 22, by0 - 18), (bx0 + W - 16, by0 - 82), (bx0 + 30, by0 - 82)])
    p.path(m, "#d7e7ee", line="#c9a23a", width=3)
    with p.clip(m):
        p.stroke(seg(bx0 + 40, by0 - 24, bx0 + 70, by0 - 80) + seg(bx0 + 60, by0 - 24, bx0 + 84, by0 - 70), WHITE, 7, .7)
    fd, td, sd = p.box(x, y, W, H, dx, dy, w, top=vel)
    inner = poly([(x + 8, y - 4), (x + W - 6, y - 4), (x + W + dx - 8, y - dy + 4), (x + dx + 6, y - dy + 4)])
    p.path(inner, shade(vel, -.3), width=2)
    for i in range(4):
        cx_, cy_ = x + 34 + i * 26 + dx * .45, y - dy * .45
        p.path(oval_d(cx_, cy_, 9, 4), shade(vel, -.5), line=False)
    gem_ring = (x + 60 + dx * .45, y - dy * .45 - 10)
    p.oval(gem_ring[0], gem_ring[1] + 6, 9, 9, "none", line=outline(GILT), width=6); p.oval(gem_ring[0], gem_ring[1] + 6, 9, 9, "none", line=GILT, width=3)
    p.oval(gem_ring[0], gem_ring[1] - 4, 5, 5, "#3fa0d0", width=1.8)
    pearls = [(x + 96 + dx * .4, y - dy * .4)] + [(x + 100 + dx * .4 + 10 * i * .9, y - dy * .4 + 4 + i * 9) for i in range(1, 6)] + \
             [(x + W + 2 - i * 9, y + H + 10 - abs(i - 3) * 2) for i in range(0, 7)]
    p.stroke(dots_d(pearls), "#9a948a", 10)
    p.stroke(dots_d(pearls), "#f4f0e6", 7.5)
    p.stroke(dots_d([(a - 1.5, b - 1.5) for a, b in pearls]), WHITE, 2.5)
    grain_lines(p, fd, x, x + W, (y + 18, y + 38, y + 54), shade(w, -.3))
    p.rect(x + W / 2 - 9, y + 16, 18, 22, GILT, r=3, width=2)
    p.circle(x + W / 2, y + 24, 3, "#2a2420", line=False)
    p.stroke(seg(x + W / 2, y + 24, x + W / 2, y + 32), "#2a2420", 2.4)


@A(CO, "treasure-chest", "Treasure chest", word="treasure", note="an iron-bound chest, lid open, heaped with gold coins and gems")
def treasure_chest(p):
    p.shadow(128, 236, h=10)
    w, ir, G = "#8a5530", "#4a4d53", "#e7b934"
    x, y, W, H, dx, dy = 36, 140, 150, 80, 36, 28
    bx0, by0 = x + dx, y - dy
    lid_ = smooth([(bx0 - 2, by0, 0), (bx0 + W + 2, by0, 0), (bx0 + W + 12, by0 - 46), (bx0 + W - 8, by0 - 74), (bx0 + W / 2 + 8, by0 - 84),
                   (bx0 + 18, by0 - 76), (bx0 + 2, by0 - 46)], t=.8)
    p.path(lid_, shade(w, -.3))
    with p.clip(lid_):
        p.path(smooth([(bx0 + 12, by0 - 4), (bx0 + W - 12, by0 - 4), (bx0 + W, by0 - 46), (bx0 + W - 18, by0 - 68), (bx0 + 26, by0 - 68), (bx0 + 12, by0 - 46)]),
               shade(w, -.5), line=False)
        for t in (.18, .82):
            p.stroke(seg(bx0 + W * t, by0, bx0 + W * t + 4, by0 - 120), ir, 12)
    p.path(lid_, "none", line=outline(w))
    fd, td, sd = p.box(x, y, W, H, dx, dy, w)
    heap = smooth([(x + 2, y, 0), (x + 20, y - 26), (x + 60, y - 40), (x + 110, y - 46), (x + W + dx - 10, y - dy - 12), (x + W + dx - 2, y - dy + 2, 0),
                   (x + W, y, 0)], t=.8)
    p.path(heap, G)
    with p.clip(heap):
        p.stroke(" ".join("M%s,%s q9,7 18,0" % (f(cx_ - 9), f(cy_)) for cx_, cy_ in
                          ((60, 120), (84, 108), (112, 104), (140, 100), (164, 96), (96, 124), (128, 118), (156, 112), (186, 108), (70, 132), (176, 124))),
                 shade(G, -.4), 1.8)
        p.stroke(dots_d([(76, 116), (120, 106), (150, 104), (104, 128), (170, 118)]), shade(G, .5), 4, .9)
    p.path(heap, "none", line=outline(G))
    from clothinglib import gem
    gem(p, 96, 108, 10, 8, "#d8344a"); gem(p, 150, 100, 9, 7, "#2f9a5a")
    for t in (.16, .84):
        bxx = x + W * t
        p.rect(bxx - 7, y, 14, H, ir, width=2)
        p.path(poly([(x + W, y + 10), (x + W + dx, y + 10 - dy), (x + W + dx, y + 24 - dy), (x + W, y + 24)]), ir, width=2)
    p.stroke(dots_d([(x + W * t, y + yy) for t in (.16, .84) for yy in (12, 40, 68)]), shade(ir, .45), 3.5)
    p.rect(x + W / 2 - 14, y + 4, 28, 30, GILT, r=3, width=2.2)
    p.circle(x + W / 2, y + 16, 4, "#2a2420", line=False)
    p.stroke(seg(x + W / 2, y + 16, x + W / 2, y + 26), "#2a2420", 3)
    for cx_, cy_, r in ((32, 226, 12), (60, 232, 11), (204, 228, 12), (226, 216, 10)):
        coin(p, cx_, cy_, r, G, thick=3, beads=False, ry=r * .45)
    coin(p, 216, 192, 12, G, thick=4, beads=False)


def case_box(p, x, y, W, H, dx, dy, fill, r=10):
    """a rounded 3/4 case (suitcase, trunk body): side and top drawn as one rounded silhouette, then the front"""
    return soft_box(p, x, y, W, H, dx, dy, fill, r=r)


@A(CO, "suitcase", "Suitcase", "items/tools/suitcase", "suitcase", note="a vintage leather suitcase with two straps and corner caps")
def suitcase(p):
    p.shadow(132, 220, h=10)
    L = "#b8773d"
    x, y, W, H, dx, dy = 32, 92, 172, 128, 22, 16
    fd, td, whole = case_box(p, x, y, W, H, dx, dy, L, r=12)
    with p.clip(fd):
        p.path(rect_d(x - 2, y + 64, W + 4, 6), shade(L, -.25), line=False)
    dashed(p, rect_d(x + 6, y + 6, W - 12, H - 12, 8), shade(L, .4), 1.4, "4 3")
    for cx_, cy_, k in ((x, y, 0), (x + W, y, 1), (x + W, y + H, 2), (x, y + H, 3)):
        sx, sy = (1 if k in (0, 3) else -1), (1 if k in (0, 1) else -1)
        p.path(smooth([(cx_ + sx * 2, cy_ + sy * 26, 0), (cx_ + sx * 2, cy_ + sy * 8), (cx_ + sx * 8, cy_ + sy * 2), (cx_ + sx * 26, cy_ + sy * 2, 0),
                       (cx_ + sx * 16, cy_ + sy * 14)], t=.8), LEATHER_D, width=2)
    for sx in (x + 46, x + W - 46):
        with p.clip(whole):
            p.path(poly([(sx - 8, y + 4), (sx + 8, y + 4), (sx + 8 + dx, y - dy), (sx - 8 + dx, y - dy)]), shade(LEATHER_D, .1), width=2.2)
        strap(p, [(sx, y + 1), (sx, y + H)], 16, LEATHER_D)
        buckle(p, sx, y + 30, 22, 16, BRASS)
    hx = x + W / 2 + 8
    p.tube("M%s,%s C%s,%s %s,%s %s,%s" % (f(hx - 28), f(y - 6), f(hx - 26), f(y - 40), f(hx + 26), f(y - 40), f(hx + 28), f(y - 6)), LEATHER_D, 9)
    for k in (-1, 1):
        p.rect(hx + k * 28 - 7, y - 12, 14, 10, BRASS, r=2, width=2)
    for k in (-1, 1):
        p.rect(x + W / 2 + k * 22 - 8, y + 8, 16, 12, BRASS, r=2, width=2)


@A(CO, "trunk", "Steamer trunk", note="a barrel-top travel trunk with wooden slats, brass corners and a blank paper label")
def trunk(p):
    p.shadow(128, 230, h=10)
    cvs, wd, br = "#3f6e72", "#a8743f", BRASS
    x, y, W, H, dx, dy = 26, 108, 170, 114, 34, 22
    dpts = [(x + W * t, y - 46 * math.sin(math.pi * t) ** .6) for t in [i / 10 for i in range(11)]]
    back = [(a_ + dx, b_ - dy) for a_, b_ in dpts]
    curve = lambda pts: smooth([(*pts[0], 0)] + pts[1:-1] + [(*pts[-1], 0)], closed=False, t=.8).split(" ", 1)[1]
    top = "M%s,%s %s L%s,%s %s Z" % (f(x), f(y), curve(dpts), f(back[-1][0]), f(back[-1][1]), curve(back[::-1]))
    p.path(top, shade(cvs, .1))
    with p.clip(top):
        for xx in (x + 40, x + W - 50):
            p.path(poly([(xx, y - 60), (xx + 10, y - 60), (xx + 10 + dx, y - 60 - dy), (xx + dx, y - 60 - dy)]), "none", line=False)
    sd = poly([(x + W, y), (x + W + dx, y - dy), (x + W + dx, y + H - dy), (x + W, y + H)])
    p.path(sd, shade(cvs, -.22))
    fd = "M%s,%s L%s,%s %s L%s,%s Z" % (f(x), f(y + H), f(x), f(y), curve(dpts), f(x + W), f(y + H))
    p.path(fd, cvs)
    with p.clip(fd):
        p.path(smooth([(x + 14, y - 10), (x + W / 2, y - 34), (x + W - 14, y - 10)], closed=False), "none", line=outline(wd), width=11)
        p.path(smooth([(x + 14, y - 10), (x + W / 2, y - 34), (x + W - 14, y - 10)], closed=False), "none", line=wd, width=8)
        for yy in (y + 10, y + 58, y + 98):
            p.rect(x - 4, yy, W + 8, 10, wd, width=2)
        for xx in (x + 40, x + W - 50):
            p.rect(xx, y - 60, 10, H + 70, wd, width=2)
        p.path(rect_d(x - 4, y - 4, W + 8, 8), br, width=2)
        for cx_, cy_, sx, sy in ((x, y + H, 1, -1), (x + W, y + H, -1, -1), (x, y, 1, 1), (x + W, y, -1, 1), (x, y, 1, -1), (x + W, y, -1, -1)):
            p.path(poly([(cx_, cy_), (cx_ + sx * 20, cy_), (cx_, cy_ + sy * 20)]), br, width=2)
    p.path(fd, "none", line=outline(cvs))
    with p.clip(sd):
        p.path(poly([(x + W, y + H), (x + W, y + H - 20), (x + W + 14, y + H - 29), (x + W + 14, y + H - 9)]), br, width=2)
        p.path(rect_d(x + W - 4, y - 30, dx + 8, 8), br, line=False)
    p.path(sd, "none", line=outline(cvs))
    p.rect(x + W / 2 - 12, y + 6, 24, 26, br, r=3, width=2.2)
    p.circle(x + W / 2, y + 16, 3.5, "#2a2420", line=False)
    p.stroke(seg(x + W / 2, y + 16, x + W / 2, y + 24), "#2a2420", 2.4)
    with rot(p, x + 104, y + 78, -6):
        p.rect(x + 82, y + 66, 46, 26, "#eadfc4", r=2, width=2)
        p.rect(x + 86, y + 70, 38, 18, "none", line="#b9a47a", width=1.4)
    p.path(rect_d(x + W + 9, y + 26, 16, 30, 4), LEATHER_D, width=2)


@A(CO, "briefcase", "Briefcase", word="briefcase", note="a rigid leather attache case, front view")
def briefcase(p):
    p.shadow(128, 220, h=9)
    L = "#4a2a1c"
    p.tube("M98,92 C98,52 158,52 158,92", L, 12)
    p.stroke("M104,86 C106,62 150,62 152,86", shade(L, .4), 2, .7)
    for x in (98, 158):
        p.rect(x - 9, 84, 18, 14, GILT, r=3, width=2)
    body = rect_d(20, 92, 216, 136, 10)
    p.path(body, L)
    with p.clip(body):
        p.path(rect_d(20, 92, 216, 24), shade(L, .15), line=False)
        p.path(rect_d(20, 196, 216, 40), shade(L, -.2), line=False)
    p.stroke(seg(20, 116, 236, 116), outline(L), 2.4)
    dashed(p, rect_d(28, 100, 200, 120, 6), shade(L, .45), 1.4, "4 3")
    for x in (62, 194):
        p.rect(x - 14, 108, 28, 18, GILT, r=3, width=2.2)
        p.rect(x - 8, 112, 16, 6, shade(GILT, -.25), r=2, line=False)
    p.rect(116, 108, 24, 18, GILT, r=3, width=2.2)
    p.stroke(dots_d([(122, 117), (128, 117), (134, 117)]), shade(GILT, -.45), 3)


# ---- containers: bags ---------------------------------------------------------------------------------------------------
@A(CO, "backpack", "Backpack", word="backpack", note="a hiking rucksack with a lid, front pocket and side straps")
def backpack(p):
    p.shadow(128, 190, h=10)
    o, n = "#e07a2e", "#2f3f55"
    for k in (-1, 1):
        p.tube(smooth([(128 + k * 40, 56), (128 + k * 84, 80), (128 + k * 86, 150), (128 + k * 72, 196)], closed=False), n, 16)
    p.tube("M114,38 C114,18 142,18 142,38", n, 7)
    body = smooth([(56, 222, 0), (54, 110), (66, 62), (128, 48), (190, 62), (202, 110), (200, 222, 0), (128, 228)], t=.9)
    p.path(body, o)
    with p.clip(body):
        p.path(rect_d(160, 40, 60, 200), shade(o, -.14), line=False)
        p.path(rect_d(40, 200, 180, 40), n, line=False)
    p.path(body, "none", line=outline(o))
    lid_ = smooth([(56, 104, 0), (62, 64), (128, 40), (194, 64), (200, 104, 0), (128, 112)], t=.9)
    p.path(lid_, shade(o, -.06))
    dashed(p, smooth([(64, 98), (70, 68), (128, 48), (186, 68), (192, 98)], closed=False), shade(o, .4), 1.4, "4 3")
    pk = rect_d(80, 132, 96, 70, (14, 14, 6, 6))
    p.path(pk, shade(o, .08))
    p.path(smooth([(86, 142), (128, 136), (170, 142)], closed=False), "none", line="#3a3d42", width=4)
    p.rect(160, 138, 8, 14, "#3a3d42", r=2, width=1.6)
    for sx in (100, 156):
        p.path(rect_d(sx - 7, 96, 14, 40), n, width=2)
        p.rect(sx - 10, 120, 20, 12, "#2a2c30", r=3, width=2)
    p.path(rect_d(42, 132, 18, 64, 6), n, width=2.4)
    p.path(rect_d(196, 132, 18, 64, 6), n, width=2.4)
    for y_ in (150, 176):
        p.stroke(seg(40, y_, 60, y_) + seg(196, y_, 216, y_), "#1f2a3a", 3)


@A(CO, "handbag", "Handbag", word="handbag", note="a structured leather handbag with a top handle and a clasp flap")
def handbag(p):
    p.shadow(128, 200, h=9)
    r = "#b8323a"
    p.tube("M84,112 C80,44 176,44 172,112", shade(r, -.1), 11)
    for x in (84, 172):
        p.rect(x - 8, 104, 16, 12, GILT, r=3, width=2)
    body = smooth([(48, 224, 0), (40, 214), (58, 112, 0), (198, 112, 0), (216, 214), (208, 224, 0)], t=.5)
    p.path(body, r)
    with p.clip(body):
        p.path(poly([(170, 100), (230, 100), (230, 240), (184, 240)]), shade(r, -.15), line=False)
        p.path(poly([(62, 116), (74, 116), (60, 220), (50, 220)]), shade(r, .35), line=False, opacity=.6)
    dashed(p, smooth([(52, 216), (64, 118), (192, 118), (204, 216)], closed=False, t=0), shade(r, .4), 1.4, "4 3")
    flap = smooth([(56, 112, 0), (200, 112, 0), (194, 150), (128, 168), (62, 150)], t=.7)
    p.path(flap, shade(r, .06))
    dashed(p, smooth([(66, 118), (68, 146), (128, 160), (188, 146), (190, 118)], closed=False), shade(r, .45), 1.4, "4 3")
    p.rect(114, 152, 28, 22, GILT, r=6, width=2.2)
    p.oval(128, 163, 6, 6, shade(GILT, -.2), width=1.8)


@A(CO, "shopping-bag", "Shopping bag", word="bag", note="a kraft-paper carrier bag with twisted handles, bread and greens in it")
def shopping_bag(p):
    p.shadow(128, 200, h=10)
    c = "#c99a62"
    x, y, W, H, dx, dy = 58, 98, 112, 128, 30, 22
    p.tube("M%s,%s C%s,%s %s,%s %s,%s" % (f(x + 30 + dx), f(y - dy + 4), f(x + 34 + dx), f(y - dy - 50), f(x + 82 + dx), f(y - dy - 50),
                                         f(x + 86 + dx), f(y - dy + 4)), shade(c, -.15), 5)
    p.path(poly([(x, y), (x + dx, y - dy), (x + W + dx, y - dy), (x + W, y)]), shade(c, -.45))
    p.path(capsule_d((x + 30, y + 10), (x + 70, y - 70), 22, 20), "#d99a4a")
    p.stroke(seg(x + 40, y - 30, x + 52, y - 38) + seg(x + 50, y - 50, x + 62, y - 58) + seg(x + 32, y - 10, x + 44, y - 18), shade("#d99a4a", -.3), 2.4)
    for i, (tx, ty) in enumerate(((x + 96, y - 64), (x + 110, y - 52), (x + 82, y - 58), (x + 120, y - 34))):
        p.leaf((x + 92, y + 6), (tx, ty), 22, "#4f9a3f" if i % 2 else "#6fb54a", bend=.1 * (1 if i % 2 else -1), width=2.2, vein=shade("#4f9a3f", -.25))
    p.path(poly([(x + W, y), (x + W + dx, y - dy), (x + W + dx, y + H - dy), (x + W, y + H)]), shade(c, -.18))
    p.stroke(seg(x + W + dx / 2, y - dy / 2 + 14, x + W + dx / 2, y + H - dy / 2) + seg(x + W, y, x + W + dx / 2, y - dy / 2 + 14) +
             seg(x + W + dx, y - dy, x + W + dx / 2, y - dy / 2 + 14), shade(c, -.38), 1.6, .8)
    fd = rect_d(x, y, W, H)
    p.path(fd, c)
    with p.clip(fd):
        p.path(rect_d(x, y, W, 14), shade(c, .12), line=False)
        p.stroke(seg(x, y + 14, x + W, y + 14), shade(c, -.25), 1.6)
        p.stroke(seg(x + 20, y + 40, x + 26, y + 120) + seg(x + 80, y + 30, x + 76, y + 110), shade(c, -.12), 1.6, .7)
    p.tube("M%s,%s C%s,%s %s,%s %s,%s" % (f(x + 30), f(y + 8), f(x + 34), f(y - 46), f(x + 82), f(y - 46), f(x + 86), f(y + 8)), shade(c, -.05), 5)
    p.stroke(dots_d([(x + 30, y + 8), (x + 86, y + 8)]), shade(c, -.5), 5)


@A(CO, "purse", "Purse", note="a kiss-lock coin purse with a brass frame")
def purse(p):
    p.shadow(128, 190, h=9)
    c = "#5a3a6e"
    body = smooth([(46, 108, 0), (210, 108, 0), (222, 170), (200, 214), (128, 226), (56, 214), (34, 170)], t=.9)
    p.path(body, c)
    with p.clip(body):
        p.path(smooth([(150, 120), (240, 150), (230, 240), (130, 240), (176, 190)]), shade(c, -.2), line=False)
        pts = [(xx + (yy // 18 % 2) * 12, yy) for xx in range(40, 230, 24) for yy in range(124, 228, 18)]
        p.stroke(dots_d(pts), "#d9a83c", 5, .8)
        p.stroke(dots_d(pts), "#e8607a", 2.4)
        folds(p, [[(80, 120), (74, 160), (84, 200)], [(176, 120), (182, 160), (172, 200)]], shade(c, -.4), 2, .6)
    p.path(body, "none", line=outline(c))
    G = GILT
    p.path(smooth([(40, 112, 0), (60, 92), (128, 82), (196, 92), (216, 112, 0), (210, 118), (128, 106), (46, 118)], t=.8), G)
    p.stroke(smooth([(56, 98), (128, 88), (200, 98)], closed=False), shade(G, .45), 2, .8)
    for x in (118, 138):
        p.tube(seg(x, 88, x + (-1 if x < 128 else 1) * -6, 66), G, 4, width=2)
        p.circle(x + (-1 if x < 128 else 1) * -6, 62, 8, G, width=2.2)
        p.circle(x + (-1 if x < 128 else 1) * -6 - 2, 59, 2.5, WHITE, line=False, opacity=.8)


@A(CO, "wallet", "Wallet", word="wallet", note="a folded leather wallet, cards and a note peeping out")
def wallet(p):
    p.shadow(128, 220, h=9)
    L = "#5e3a24"
    p.rect(52, 70, 120, 70, "#7fb08a", r=2, line="#4e7a5a", width=2)
    p.oval(112, 100, 16, 16, "none", line="#4e7a5a", width=2)
    p.rect(146, 82, 80, 52, "#3f6fb2", r=6)
    p.rect(150, 96, 72, 8, "#2a3a5a", line=False)
    p.rect(110, 92, 80, 52, "#d9a83c", r=6)
    p.rect(122, 102, 16, 12, "#e9d7a0", r=2, line=shade("#d9a83c", -.4), width=1.4)
    fd, td, whole = soft_box(p, 26, 118, 200, 104, 10, 8, L, r=14)
    with p.clip(fd):
        p.path(rect_d(20, 118, 26, 110), shade(L, .12), line=False)
    p.stroke(seg(46, 120, 46, 220), outline(L), 2)
    dashed(p, rect_d(34, 126, 184, 88, 10), shade(L, .45), 1.4, "4 3")
    p.stroke(smooth([(70, 132), (130, 128), (200, 134)], closed=False), shade(L, .35), 3, .5)


@A(CO, "pouch", "Drawstring pouch", word="small bag", note="a leather pouch gathered by a drawstring cord")
def pouch(p):
    p.shadow(128, 170, h=10)
    L = "#8a5a32"
    body = smooth([(102, 100), (70, 130), (46, 176), (52, 214), (128, 230), (204, 214), (210, 176), (186, 130), (154, 100)], t=.9)
    p.path(body, L)
    with p.clip(body):
        p.path(smooth([(160, 110), (230, 170), (220, 240), (150, 240), (186, 180)]), shade(L, -.2), line=False)
        p.path(smooth([(70, 160), (88, 132), (100, 150), (84, 194)]), shade(L, .3), line=False, opacity=.6)
        folds(p, [[(110, 104), (98, 136), (96, 170)], [(146, 104), (158, 136), (164, 160)], [(128, 108), (128, 140)]], shade(L, -.4), 2, .7)
    p.path(body, "none", line=outline(L))
    top = smooth([(104, 102, 0), (86, 74), (98, 58), (112, 70), (126, 54), (140, 70), (156, 56), (170, 74), (152, 102, 0)], t=.8)
    p.path(top, shade(L, .1))
    p.stroke(seg(112, 72, 114, 96) + seg(128, 60, 128, 96) + seg(144, 72, 142, 96), shade(L, -.3), 1.6, .8)
    cord = "#d9c08e"
    p.path(rect_d(98, 92, 60, 12, 6), cord, width=2.2)
    for k in (-1, 1):
        d_ = smooth([(128 + k * 6, 102), (128 + k * 20, 130), (128 + k * 30, 160)], closed=False)
        p.tube(d_, cord, 4.5, width=2)
        p.circle(128 + k * 30, 164, 6, cord, width=2)
    p.circle(128, 100, 6, cord, width=2)


@A(CO, "satchel", "Satchel", word="schoolbag", note="a leather school satchel with a flap, two buckled straps and a handle")
def satchel(p):
    p.shadow(128, 220, h=9)
    L = "#a8642e"
    p.tube("M30,150 C24,40 232,40 226,150", shade(L, -.2), 12)
    p.tube("M110,84 C110,64 146,64 146,84", shade(L, -.15), 9)
    body = rect_d(30, 84, 196, 142, (12, 12, 8, 8))
    p.path(body, L)
    with p.clip(body):
        p.path(rect_d(196, 80, 40, 150), shade(L, -.15), line=False)
    dashed(p, rect_d(38, 92, 180, 126, 6), shade(L, .4), 1.4, "4 3")
    flap = smooth([(26, 84, 0), (230, 84, 0), (230, 176), (224, 188), (32, 188), (26, 176)], t=.6)
    p.path(flap, shade(L, .06))
    p.path(smooth([(26, 84, 0), (230, 84, 0), (230, 96, 0), (26, 96, 0)], t=0), shade(L, .2), line=False)
    dashed(p, smooth([(36, 96), (36, 178), (220, 178), (220, 96)], closed=False, t=0), shade(L, .45), 1.4, "4 3")
    for sx in (78, 178):
        strap(p, [(sx, 120), (sx, 214)], 18, shade(L, -.22))
        buckle(p, sx, 196, 26, 20, BRASS)
        p.rect(sx - 12, 208, 24, 6, shade(L, -.3), r=2, width=1.6)


@A(CO, "saddlebag", "Saddlebag", word="saddlebag", note="a pair of leather saddlebags joined by a yoke, laid out flat")
def saddlebag(p):
    p.shadow(128, 236, h=10)
    L, D = "#9a5a2e", "#6e3f22"
    p.path(rect_d(88, 40, 80, 64, 6), D)
    dashed(p, rect_d(94, 46, 68, 52, 4), shade(D, .45), 1.4, "4 3")

    def bag():
        body = rect_d(22, 74, 96, 150, (8, 8, 22, 22))
        p.path(body, L)
        with p.clip(body):
            p.path(rect_d(90, 70, 40, 160), shade(L, -.15), line=False)
        dashed(p, rect_d(28, 80, 84, 138, 18), shade(L, .45), 1.4, "4 3")
        flap = smooth([(18, 70, 0), (122, 70, 0), (122, 140), (70, 164), (18, 140)], t=.6)
        p.path(flap, shade(L, .08))
        dashed(p, smooth([(26, 78), (26, 136), (70, 156), (114, 136), (114, 78)], closed=False), shade(L, .45), 1.4, "4 3")
        strap(p, [(70, 140), (70, 196)], 14, D)
        buckle(p, 70, 180, 20, 16, BRASS)
        p.path(rect_d(18, 64, 104, 14, 3), D)
        fringe(p, (34, 224), (106, 224), 8, 10, shade(L, .1), w=2.4)
    twin(p, bag)
    p.stroke(dots_d([(96, 84), (160, 84)]), BRASS, 7)


@A(CO, "sleeping-bag", "Sleeping bag", word="sleeping bag", note="a rolled sleeping bag with two compression straps")
def sleeping_bag(p):
    p.shadow(132, 220, h=10)
    o, lin = "#2f6fb0", "#e9c46a"
    body = poly([(70, 82), (200, 76), (200, 216), (70, 220)])
    p.path(capsule_d((200, 146), (200, 146), 140, 140), shade(o, -.15))
    p.path(body, o)
    with p.clip(body):
        p.stroke(" ".join(seg(x, 60, x, 240) for x in (110, 150, 190)), shade(o, -.25), 2, .8)
        p.path(rect_d(60, 186, 160, 40), shade(o, -.12), line=False)
        p.path(rect_d(60, 90, 160, 12), shade(o, .3), line=False, opacity=.6)
    p.path(body, "none", line=outline(o))
    p.oval(70, 151, 54, 70, o)
    sp = [(74 + (46 - 40 * t / 900) * .78 * math.cos(math.radians(t)), 151 + (46 - 40 * t / 900) * math.sin(math.radians(t))) for t in range(0, 901, 30)]
    sd = smooth(sp, closed=False)
    p.path(oval_d(72, 151, 38, 50), shade(o, -.2), line=False)
    p.stroke(sd, outline(lin), 12)
    p.stroke(sd, lin, 8)
    for sx in (120, 172):
        p.path(poly([(sx - 8, 76), (sx + 8, 76), (sx + 8, 222), (sx - 8, 222)]), "#2a2c30", width=2)
        p.rect(sx - 11, 130, 22, 16, "#55595f", r=3, width=2)


@A(CO, "carrying-pole", "Carrying pole", "items/tools/carrying-pole", note="a bamboo shoulder pole with two wooden water buckets on ropes")
def carrying_pole(p):
    for cx in (58, 198):
        p.shadow(cx, 96, h=8)
    rope = "#b89a62"
    for cx in (58, 198):
        p.stroke(seg(cx, 70, cx - 32, 148) + seg(cx, 70, cx + 32, 148), outline(rope), 4.4)
        p.stroke(seg(cx, 70, cx - 32, 148) + seg(cx, 70, cx + 32, 148), rope, 2.4)
    bam = "#c9b056"
    pole = smooth([(22, 72), (128, 58), (234, 72)], closed=False)
    p.tube(pole, bam, 12)
    p.stroke(smooth([(26, 68), (128, 54), (230, 68)], closed=False), shade(bam, .4), 2.4, .8)
    p.stroke(" ".join(seg(x, 59 + abs(x - 128) * .12 - 4, x, 59 + abs(x - 128) * .12 + 10) for x in (40, 96, 160, 216)), shade(bam, -.4), 2.4)
    for cx in (58, 198):
        p.circle(cx, 72, 5, rope, width=2)
        wood_bucket(p, cx, [(152, 36), (186, 33), (220, 30)], hoops=[(160, 166), (204, 210)])
