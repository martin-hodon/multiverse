"""houseplants.py -- 2D pictures of potted houseplants (the 3-D shows them in pots): plants/flowers/<id>. Each stands in a
flowerpot on GROUND (flowerlib.Pot), trailing ones spilling over its rim. Helpers in flowerlib.py."""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, rot_pts, poly
from flowerlib import (sweep_d, STEM, LEAF, DARK, GREY, WHITE, TERRA, SOIL, WOOD, arc, stem, blade, petal_d, many, ring, disc, head, bell, umbel,
                       compound, Pot, dotsin, heart, heart_d, toothed, spike, ellipse_short, oval, stamp, circle_d, clipd, palmate,
                       slim, scallop_d, leaflets, pinnae, curve, drawn_sprite, place)

G = GROUND
GLAZE = "#e8e2d6"


from flowerlib import title_of


def A(id_, title):
    reg = asset("plants/flowers/" + id_, title_of(id_), three_d="plants/flowers/" + id_)
    return lambda fn: reg(slim(fn))


def lines(p, d, col, w=3.2):
    p.stroke(d, outline(col), w + 2.2); p.stroke(d, col, w)


def potted(p, top=184, w=84, col=TERRA, cx=128):
    pot = Pot(cx, top, w, col=col)
    p.shadow(cx, w * 1.5)
    pot.soil(p)
    return pot


def hanging(p, top=96, w=80, col=TERRA, cx=128, h=48):
    """a hanging pot: cords to a hook above, the plant trailing below it (a faint shadow far below on the ground)"""
    pot = Pot(cx, top, w, col=col, bottom=top + h)
    p.shadow(cx, w * 1.2, opacity=.08)
    pot.hang(p, 6)
    pot.soil(p)
    return pot



# ---- flowering houseplants ------------------------------------------------------------------------------------------------
@A("amaryllis", "amaryllis")
def amaryllis(p):
    pot = potted(p, 192, 80)
    for t, b in [((54, 150), .12), ((200, 160), -.14), ((90, 120), .05)]:
        blade(p, (128, 178), t, 16, LEAF if t[0] > 100 else shade(LEAF, -.1), b)
    lines(p, "M128,176 L130,92", "#5a9a3a", 9)
    p.path(smooth([(104, 194), (106, 174), (122, 160), (128, 150, 0), (134, 160), (150, 174), (152, 194)]), "#c8a080")
    p.stroke("M118,190 Q118,172 126,160 M138,190 Q138,172 130,160", "#9a6a50", 1.6)
    red, throat = "#c41428", "#f2ece4"
    for fx, fy, rot, sq in [(84, 74, -30, .62), (176, 70, 30, .62), (130, 52, 0, .95)]:
        p.stroke("M130,94 L%s,%s" % (f(fx), f(fy + 10)), "#5a9a3a", 4)
        with p.group("rotate(%s %s %s)" % (f(rot), f(fx), f(fy))):
            many(p, ring(fx, fy, 3, 3, 46, 32, sq, -60, "point"), shade(red, -.15))
            many(p, ring(fx, fy, 3, 3, 46, 32, sq, -120, "point"), red)
            many(p, ring(fx, fy, 6, 3, 18, 6, sq, -90, "point"), throat, line=False)
            p.circle(fx, fy, 5, "#7ab050", line=False)
        p.stroke(" ".join("M%s,%s l%s,%s" % (f(fx), f(fy), f(math.sin(math.radians(rot)) * 24 + u), f(14 + u)) for u in (-6, 0, 6)), "#f2e8c8", 1.4)
    pot.front(p)


@A("cyclamen", "cyclamen")
def cyclamen(p):
    pot = potted(p, 186, 84)
    lf = "#2f5a34"
    for ang, L in [(-76, 68), (76, 70), (-40, 62), (40, 64), (0, 52)]:
        a = math.radians(ang - 90)
        tip = (128 + L * math.cos(a), 182 + L * .7 * math.sin(a))
        mid = (128 + L * .4 * math.cos(a), 182 + L * .4 * .7 * math.sin(a))
        d = heart_d(mid, tip, 40, .3)
        p.path(d, shade(lf, -.08 if abs(ang) > 40 else 0))
        with clipd(p, d):
            p.path(heart_d(((mid[0] * 2 + tip[0]) / 3, (mid[1] * 2 + tip[1]) / 3), ((mid[0] + tip[0] * 3) / 4, (mid[1] + tip[1] * 3) / 4), 22, .3), "#9ab0a0", line=False)
            p.path(heart_d(((mid[0] * 1.6 + tip[0]) / 2.6, (mid[1] * 1.6 + tip[1]) / 2.6), ((mid[0] + tip[0] * 1.6) / 2.6, (mid[1] + tip[1] * 1.6) / 2.6), 14, .3), shade(lf, -.05), line=False)
        p.path(d, "none", line=outline(lf))
    pink = "#e0407c"
    for x, y, s in [(84, 66, 1), (128, 48, 1.1), (172, 64, 1), (106, 96, .85), (152, 92, .85)]:
        lines(p, smooth([(128 + (x - 128) * .3, 176), (x - 2, y + 50), (x, y + 30), (x + 6, y + 22)], closed=False), "#8a4a5a", 2.6)
        # a nodding nose, its five petals swept back and up like flames
        nx, ny = x + 6, y + 26
        many(p, [petal_d((nx, ny), (nx + u * 24 * s, ny - 42 * s), 15 * s, "round", -u * .1) for u in (-1, 1)], shade(pink, -.15))
        many(p, [petal_d((nx, ny), (nx + u * 8 * s, ny - 50 * s), 16 * s, "round", u * .04) for u in (-1, 0, 1)], pink)
        oval(p, nx, ny + 2, 5 * s, 4 * s, "#7a1a40", width=2)
    pot.front(p)


@A("pelargonium", "pelargonium")
def pelargonium(p):
    pot = potted(p, 188, 84)
    lf = "#4a8a3a"
    for ang, L in [(-76, 70), (76, 72), (-46, 64), (48, 66), (-14, 58), (16, 60)]:
        a = math.radians(ang - 90)
        c = (128 + L * math.cos(a), 180 + L * .6 * math.sin(a))
        lines(p, "M128,182 L%s,%s" % (f(c[0]), f(c[1] + 8)), "#6a9a4a", 3)
        p.path(scallop_d(c[0], c[1], 22, 17, 12, 1.25), shade(lf, -.06 if abs(ang) > 40 else 0), width=2.6)
        oval(p, c[0], c[1], 13, 10, "none", line="#6a4a2a", width=4)
    red = "#d8202c"
    for x, y, s in [(86, 62, .9), (128, 40, 1), (170, 62, .9)]:
        lines(p, smooth([(128, 178), (x, y + 60), (x, y + 24)], closed=False), "#6a9a4a", 3.4)
        stamp(p, scallop_d(0, 0, 9 * s, 8 * s, 5, 1.6, -90), [(x + 20 * s * math.cos(t) * r_, y + 18 * s * math.sin(t) * r_) for r_, n in ((1, 9), (.5, 5), (0, 1)) for t in (2 * math.pi * j / n + r_ for j in range(n))],
              red, line=outline(red), width=1.6)
        stamp(p, circle_d(2), [(x + 20 * s * math.cos(t) * r_, y + 18 * s * math.sin(t) * r_) for r_, n in ((1, 9), (.5, 5), (0, 1)) for t in (2 * math.pi * j / n + r_ for j in range(n))], "#f2e0a0")
    pot.front(p)


@A("poinsettia", "poinsettia")
def poinsettia(p):
    pot = potted(p, 182, 84)
    g, red = "#2f6a34", "#d01e2a"
    p.raw('<g transform="translate(0 20)">')
    for k in range(9):
        a = math.radians(-180 + 22.5 * k)
        p.leaf((128 + 30 * math.cos(a), 150 + 14 * math.sin(a)), (128 + 104 * math.cos(a), 160 + 40 * math.sin(a)), 30, shade(g, -.06 * (k % 2)), vein=shade(g, -.3))
    for cx, cy, R in [(80, 124, 46), (176, 120, 48), (128, 94, 54)]:
        many(p, ring(cx, cy, 7, 4, R, R * .55, .6, 10, "point"), shade(red, -.18))
        many(p, ring(cx, cy - 2, 6, 3, R * .78, R * .5, .6, 40, "point"), red)
        many(p, ring(cx, cy - 4, 5, 2, R * .5, R * .4, .6, 20, "point"), shade(red, .1))
        stamp(p, circle_d(3), [(cx + 6 * math.cos(t), cy - 5 + 3 * math.sin(t)) for t in (0, 1.3, 2.6, 3.9, 5.2)] + [(cx, cy - 5)], "#d8c030", line="#6a6a18", width=1)
    p.raw("</g>")
    pot.front(p)


@A("saintpaulia", "saintpaulia")
def saintpaulia(p):
    pot = potted(p, 196, 76)
    lf = "#2f5a3a"
    for k in range(9):
        a = math.radians(-180 + 22.5 * k)
        tip = (128 + 98 * math.cos(a), 190 + 26 * math.sin(a) - 6 * (k in (0, 8)) + 10)
        mid = (128 + 34 * math.cos(a), 184 + 12 * math.sin(a))
        lines(p, "M128,188 L%s,%s" % (f(mid[0]), f(mid[1])), "#7a5a5a", 3)
        p.path(petal_d(mid, tip, 42, "round"), shade(lf, -.08 * (k % 2)))
        p.stroke("M%s,%s L%s,%s" % (f(mid[0]), f(mid[1]), f((mid[0] + tip[0] * 3) / 4), f((mid[1] + tip[1] * 3) / 4)), "#5a7a5a", 1.6)
    pur = "#7a3ac0"
    for x, y, s in [(98, 150, 1), (128, 138, 1.1), (158, 150, 1), (112, 166, .9), (146, 166, .9), (128, 160, .9)]:
        many(p, ring(x, y, 5, 2, 18 * s, 16 * s, .85, -90, "round"), pur)
        p.circle(x, y, 4 * s, "#f2c820", width=1.6)
    pot.front(p)


@A("orchid", "orchid")
def orchid(p):
    pot = potted(p, 186, 70, GLAZE)
    lf = "#3f7a3a"
    for b, t, w in [((122, 182), (50, 172), 34), ((134, 182), (208, 176), 34), ((126, 180), (90, 152), 30)]:
        p.path(petal_d(b, t, w, "round"), shade(lf, -.08 if t[0] < 128 else 0))
    lines(p, "M112,186 Q96,200 92,214 M140,186 Q160,196 166,212", "#a8b0a0", 3)
    lines(p, "M136,182 L136,60", "#9a7a50", 2.4)                                               # the stick
    sp = curve([(132, 182), (136, 110), (146, 66), (176, 44), (204, 50)], 9)
    lines(p, smooth(sp, closed=False), "#5a7a3a", 3)
    pink = "#d0408c"
    for i, (x, y) in enumerate(sp[3:]):
        s = 1.08 - i * .09
        if i >= 4:
            oval(p, x + 2, y + 8, 5, 6, "#e8e4ec", width=2); continue
        fx, fy = x + 4, y + 18
        many(p, [petal_d((fx, fy), (fx, fy - 22 * s), 14 * s), petal_d((fx, fy), (fx - 16 * s, fy + 18 * s), 13 * s), petal_d((fx, fy), (fx + 16 * s, fy + 18 * s), 13 * s)], "#ece4ee")
        many(p, [petal_d((fx, fy), (fx - 24 * s, fy - 4 * s), 26 * s), petal_d((fx, fy), (fx + 24 * s, fy - 4 * s), 26 * s)], "#fbf8fb")
        p.path(smooth([(fx - 6 * s, fy + 2), (fx, fy - 4 * s), (fx + 6 * s, fy + 2), (fx + 5 * s, fy + 12 * s), (fx, fy + 16 * s), (fx - 5 * s, fy + 12 * s)]), pink, width=2)
        p.circle(fx, fy - 2, 2.4 * s, "#f2c020", line=False)
    pot.front(p)


# ---- foliage houseplants ----------------------------------------------------------------------------------------------------
def monstera_leaf(p, base, tip, w, col, slits=4, holes=True):
    """a split-leaf: a heart outline cut by slits from the edge towards the midrib (one outline), a row of holes"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    cx, cy = bx + ux * L * .45, by + uy * L * .45
    R, Rw = L * .55, w / 2
    def edge(t):                                     # t: 0 the tip, pi the base, + left
        k = 1 - .25 * max(0, math.cos(t - math.pi)) ** 8
        return (cx + ux * R * math.cos(t) * k + nx * Rw * math.sin(t), cy + uy * R * math.cos(t) * k + ny * Rw * math.sin(t))
    pts = [(bx + ux * L * .06, by + uy * L * .06, 0)]
    # go round: from the base up the right side to the tip, down the left; a slit at each of `slits` angles a side
    seq = [-math.pi + .25 + (2 * math.pi - .5) * j / 40 for j in range(41)]
    cuts = set()
    for k in range(slits):
        a = .45 + 2.2 * k / max(1, slits - 1)
        cuts.add(round(a / (2 * math.pi - .5) * 40 + (math.pi - .25) / (2 * math.pi - .5) * 40))
        cuts.add(round(-a / (2 * math.pi - .5) * 40 + (math.pi - .25) / (2 * math.pi - .5) * 40))
    for j, t in enumerate(seq):
        e = edge(t)
        if j in cuts:
            inner = (cx + (e[0] - cx) * .3, cy + (e[1] - cy) * .3)
            e1, e2 = edge(t - .06), edge(t + .06)
            pts += [(*e1, 0), (*inner, 0), (*e2, 0)]
        else:
            pts.append(e)
    d = smooth(pts, t=.8)
    p.path(d, col)
    p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(bx + ux * L * .9), f(by + uy * L * .9)), shade(col, .2), 2)
    if holes:
        hs = [(cx + ux * L * s + nx * side * Rw * .42, cy + uy * L * s + ny * side * Rw * .42) for s in (-.2, .05, .28) for side in (1, -1)]
        for x, y in hs:
            oval(p, x, y, 4.5, 2.6, "#f4f1ea", rot=math.degrees(math.atan2(uy, ux)), line=outline(col), width=2)


@A("monstera", "monstera")
def monstera(p):
    pot = potted(p, 182, 92, "#d8d2c4")
    g = "#2f7a3a"
    for b, t, w, c in [((86, 120), (24, 66), 104, shade(g, -.1)), ((168, 112), (236, 70), 108, shade(g, -.06)), ((122, 84), (118, 14), 110, g), ((104, 150), (46, 160), 70, shade(g, .06)), ((152, 146), (214, 164), 74, shade(g, .04))]:
        lines(p, smooth([(128, 186), ((128 + b[0]) / 2, (186 + b[1]) / 2 + 4), b], closed=False), "#5a8a3a", 4)
        monstera_leaf(p, b, t, w, c, 4 if w > 90 else 3)
    lines(p, "M112,186 Q100,206 104,224 M146,186 Q156,204 150,222", "#8a6a4a", 3)              # aerial roots
    pot.front(p)


@A("pothos", "pothos")
def pothos(p):
    pot = hanging(p, 98, 84)
    g, y = "#3f8a3a", "#e0d070"
    up, down = [], []
    def vine(pts, n, s0):
        sp = curve(pts, n * 2 + 1)
        lines(p, smooth(pts, closed=False), "#6a9a4a", 2.6)
        for k in range(1, n + 1):
            x0, y0 = sp[2 * k - 1]
            x1, y1 = sp[2 * k]
            d = 1 if k % 2 else -1
            s = s0 * (1 - k * .04)
            down.append(place((x0, y0), (x0 + d * 24 * s + (x1 - x0) * .5, y0 + 16 * s), 30))
    for x, y0, tip in [(112, 100, (86, 62)), (144, 100, (172, 64)), (128, 98, (124, 54)), (100, 102, (66, 88)), (156, 102, (192, 90))]:
        up.append(place((x, y0), tip, 30 * 34 / 26 / 1.0))
    drawn_sprite(p, _pothos_leaf(shade(g, .05), y), up)
    pot.front(p)
    vine([(96, 104), (70, 130), (58, 176), (54, 222)], 6, 1.05)
    vine([(160, 104), (186, 126), (198, 170), (204, 214)], 6, 1.05)
    vine([(116, 140), (110, 170), (112, 200)], 3, .95)
    vine([(142, 140), (150, 166), (148, 190)], 3, .95)
    drawn_sprite(p, _pothos_leaf(g, y), down)


@A("rubberplant", "rubberplant")
def rubberplant(p):
    pot = potted(p, 188, 82, "#5a6a7a")
    g = "#2a4a34"
    stem(p, [(128, 190), (126, 120), (130, 40)], 9, 6, "#5a6a3a")
    for k in range(6):
        y = 172 - k * 24
        d = 1 if k % 2 else -1
        s = 1.1 - k * .08
        tip = (128 + d * 80 * s, y - 20 * s)
        p.path(petal_d((128 + d * 4, y), tip, 46 * s, "round"), shade(g, -.06 * (k % 2)))
        p.stroke("M%s,%s L%s,%s" % (f(128 + d * 4), f(y), f(128 + d * 72 * s), f(y - 18 * s)), "#c8c8a0", 1.8)
        oval(p, 128 + d * 42 * s, y - 16 * s, 9 * s, 3 * s, WHITE, rot=-d * 14, line=False, opacity=.25)
    p.path(petal_d((130, 48), (132, 14), 12, "point"), "#b8303a", width=2.4)                   # the red sheath of a new leaf
    pot.front(p)


@A("sansevieria", "sansevieria")
def sansevieria(p):
    pot = potted(p, 190, 86, "#e0d8c8")
    g, rim = "#2f5a34", "#d8c840"
    for x0, top, lean, w in [(104, 70, -20, 24), (152, 64, 18, 24), (116, 36, -6, 26), (140, 30, 8, 26), (128, 56, 0, 22), (90, 110, -26, 20), (166, 104, 26, 20)]:
        d = smooth([(x0 - w / 2, 192), (x0 - w / 2 + lean * .3, (192 + top) / 2), (x0 + lean - 2, top + 16), (x0 + lean, top, 0), (x0 + lean + w * .4, top + 20), (x0 + w / 2 + lean * .3, (192 + top) / 2), (x0 + w / 2, 192)], t=.8)
        p.path(d, rim)
        inner = smooth([(x0 - w / 2 + 4, 194), (x0 - w / 2 + 4 + lean * .3, (192 + top) / 2), (x0 + lean - 1, top + 22), (x0 + lean + w * .3 - 2, top + 26), (x0 + w / 2 - 4 + lean * .3, (192 + top) / 2), (x0 + w / 2 - 4, 194)], t=.8)
        p.path(inner, g, line=False)
        with clipd(p, inner):
            p.stroke(" ".join("M%s,%s q%s,-6 %s,0 t%s,0" % (f(x0 - 20 + lean * (192 - yy) / (192 - top)), f(yy), f(8), f(14), f(14)) for yy in range(int(top) + 30, 196, 13)), "#7a9a6a", 2.6)
        p.path(d, "none", line=outline(g))
    pot.front(p)


@A("spathiphyllum", "spathiphyllum")
def spathiphyllum(p):
    pot = potted(p, 188, 86, GLAZE)
    g = "#2a5a2e"
    for ang, L in [(-76, 108), (76, 110), (-50, 112), (52, 112), (-24, 104), (26, 106), (-4, 90)]:
        a = math.radians(ang - 90)
        mid = (128 + L * .45 * math.cos(a), 186 + L * .55 * math.sin(a))
        tip = (128 + L * math.cos(a), 186 + L * .9 * math.sin(a))
        lines(p, "M128,186 L%s,%s" % (f(mid[0]), f(mid[1])), "#4a7a3a", 3)
        p.path(petal_d(mid, tip, 30, "point"), shade(g, -.06 if abs(ang) > 40 else .04))
        p.stroke("M%s,%s L%s,%s" % (*map(f, mid), f((mid[0] + tip[0] * 4) / 5), f((mid[1] + tip[1] * 4) / 5)), "#6a8a5a", 1.6)
    for x, y, s in [(98, 44, 1), (152, 32, 1.1), (126, 64, .9)]:
        lines(p, smooth([(128, 186), (x + 2, y + 70), (x, y + 30)], closed=False), "#4a7a3a", 3.4)
        p.path(petal_d((x, y + 34 * s), (x + 4, y - 22 * s), 34 * s, "point"), "#fbfaf4", line="#7a7a6a")
        p.stroke("M%s,%s L%s,%s" % (f(x), f(y + 30 * s), f(x + 3), f(y - 14 * s)), "#d8dccc", 1.6)
        p.limb((x - 1, y + 24 * s), (x - 1, y + 2), 8 * s, 7 * s, "#ece4b0")
    pot.front(p)


@A("zamioculcas", "zamioculcas")
def zamioculcas(p):
    pot = potted(p, 188, 84, "#4a4a4a")
    g = "#2a5a2a"
    for ang, L in [(-50, 140), (50, 136), (-28, 160), (28, 156), (-8, 168), (10, 150), (-64, 110), (66, 112)]:
        a = math.radians(ang - 90)
        tip = (128 + L * math.cos(a), 188 + L * math.sin(a) * .95)
        sp = arc(128 + ang * .2, 188, tip[0], tip[1], ang / 1000, 8)
        stem(p, sp[:3], 9, 6, "#5a7a3a")
        pinnae(p, sp[2:], 28, shade(g, -.06 if abs(ang) > 30 else 0), "round", rachis="#5a7a3a", lean=.6)
        oval(p, tip[0], tip[1], 6, 11, g, rot=ang, line=outline(g), width=1.8)
    pot.front(p)


@A("chlorophytum", "chlorophytum")
def chlorophytum(p):
    pot = hanging(p, 100, 80, GLAZE)
    g = "#4a9a3a"
    def tuft(x, y, s):
        for u in (-1, -.4, .4, 1):
            blade(p, (x, y), (x + u * 20 * s, y - 16 * s + abs(u) * 6), 6 * s, g, -u * .12)
    leaves = [(-66, 76, .16), (66, 78, -.16), (-44, 82, .14), (46, 84, -.14), (-22, 78, .1), (24, 80, -.1), (0, 70, .02)]
    for ang, L, bow in sorted(leaves, key=lambda q: -abs(q[0])):
        a = math.radians(ang * 1.25 - 90)
        tip = (128 + L * math.cos(a), 98 + L * math.sin(a) * .85 + abs(ang) * .5)
        blade(p, (128 + ang * .1, 100), tip, 12, g, bow)
        sp = arc(128 + ang * .1, 100, tip[0], tip[1], bow, 5)
        p.stroke(smooth(sp[:-1], closed=False), "#f2f0dc", 3)
    pot.front(p)
    # the arching leaves spilling over the rim, and runners hanging with baby plantlets
    for d in (-1, 1):
        for k, (L, drop, bow) in enumerate([(70, 70, .22), (58, 96, .2)]):
            tip = (128 + d * L, 100 + drop)
            blade(p, (128 + d * 30, 100), tip, 11, shade(g, -.06 * k), -d * bow)
            sp = arc(128 + d * 30, 100, tip[0], tip[1], -d * bow, 5)
            p.stroke(smooth(sp[:-1], closed=False), "#f2f0dc", 2.6)
    for pts in ([(110, 104), (84, 130), (70, 176), (66, 206)], [(146, 104), (176, 134), (186, 184), (190, 214)], [(128, 148), (124, 180), (126, 196)]):
        lines(p, smooth(pts, closed=False), "#c8c890", 2)
        tuft(*pts[-1], 1)


@A("tradescantia", "tradescantia")
def tradescantia(p):
    pot = hanging(p, 98, 84)
    g, pur, sil = "#3a5a4a", "#6a2a6a", "#c8d0d8"
    places = []
    def leaf(b, t, w):
        places.append(place(b, t, 30 * w / 20))
    def draw(q):
        q.path(petal_d((0, 0), (30, 0), 20, "point"), g, line=outline(pur))
        q.stroke("M4,-4.5 L26,-1.5 M4,4.5 L26,1.5", sil, 3.4)
        q.stroke("M1,0 L28,0", "#7a3a7a", 2.4)
    def trail(pts, n):
        sp = curve(pts, n * 2 + 1)
        lines(p, smooth(pts, closed=False), "#8a4a6a", 2.6)
        for k in range(1, n + 1):
            x0, y0 = sp[2 * k]
            d = 1 if k % 2 else -1
            leaf((x0, y0), (x0 + d * 28, y0 + 8), 17)
    for b, t in [((122, 98), (100, 56)), ((134, 98), (160, 58)), ((128, 96), (128, 50)), ((116, 100), (78, 76)), ((140, 100), (180, 80))]:
        leaf(b, t, 24)
    drawn_sprite(p, draw, places)
    for x, y in ((128, 58), (90, 72)):
        many(p, ring(x, y, 3, 1, 8, 8, .9, -90), "#e070b0", width=1.4)
    pot.front(p)
    places.clear()
    trail([(98, 104), (72, 128), (60, 172), (56, 224)], 6)
    trail([(158, 104), (186, 126), (198, 168), (204, 218)], 6)
    trail([(124, 140), (118, 170), (122, 198)], 3)
    drawn_sprite(p, draw, places)


# ---- succulents and cacti in pots -----------------------------------------------------------------------------------------
@A("cactus", "cactus")
def cactus(p):
    pot = potted(p, 186, 78)
    g = "#4a8a4a"
    def column(x, y0, y1, w, arm=None):
        d = smooth([(x - w, y0, 0), (x - w, y1 + w), (x - w * .7, y1 + 2), (x, y1 - 2), (x + w * .7, y1 + 2), (x + w, y1 + w), (x + w, y0, 0)])
        p.path(d, g)
        with clipd(p, d):
            p.path(poly([(x + w * .3, y1 - 4), (x + w + 4, y1 - 4), (x + w + 4, y0 + 4), (x + w * .3, y0 + 4)]), shade(g, -.15), line=False)
            for u in (-.66, -.22, .22, .66):
                p.stroke("M%s,%s L%s,%s" % (f(x + u * w), f(y0), f(x + u * w), f(y1 + 6)), shade(g, -.35), 1.8)
        stamp(p, "M-3,0 L3,0 M0,-3 L0,3", [(x + u * w, yy) for u in (-.44, 0, .44) for yy in range(int(y1) + 10, int(y0) - 4, 12)], "none", line="#f4f0e0", width=1.6)
    # an arm
    p.path(smooth([(150, 152), (166, 150), (176, 140), (178, 104), (190, 104), (192, 144), (184, 160), (160, 166)]), g)
    with clipd(p, smooth([(150, 152), (166, 150), (176, 140), (178, 104), (190, 104), (192, 144), (184, 160), (160, 166)])):
        p.stroke("M184,106 L184,150", shade(g, -.35), 1.8)
    stamp(p, "M-3,0 L3,0 M0,-3 L0,3", [(180, 114), (188, 126), (180, 138), (172, 154)], "none", line="#f4f0e0", width=1.6)
    column(128, 188, 60, 26)
    many(p, ring(128, 52, 8, 3, 26, 12, .55, -90, "point"), "#e04890")
    many(p, ring(128, 50, 6, 2, 16, 10, .5, -60, "point"), "#f070b0")
    p.circle(128, 50, 4, "#f0e060", width=1.6)
    pot.front(p)


@A("echeveria", "echeveria")
def echeveria(p):
    pot = potted(p, 182, 104)
    c = "#9ab0b0"
    for k, (R, y, n, w) in enumerate([(84, 162, 12, 40), (68, 150, 10, 38), (52, 138, 9, 34), (36, 128, 8, 26), (20, 120, 6, 18), (9, 115, 5, 10)]):
        col = shade(c, -.1 + .05 * k)
        for half in ("back", "front"):
            ds = ring(128, y, n, 4, R, w, .45, k * 17, "point", only=half)
            many(p, ds, col if half == "front" else shade(col, -.1), width=2.4)
        tips = [(128 + R * math.cos(math.radians(k * 17 + 360 * i / n)), y + R * .45 * math.sin(math.radians(k * 17 + 360 * i / n))) for i in range(n)]
        stamp(p, circle_d(2.2), [t for t in tips if t[1] > y - R * .3], "#d07080")
    pot.front(p)


@A("crassula", "crassula")
def crassula(p):
    pot = potted(p, 190, 84)
    trunk = "#7a7a4a"
    for sp, w in [([(128, 192), (126, 150), (110, 120), (84, 96)], 12), ([(126, 150), (146, 120), (172, 96)], 9), ([(118, 130), (124, 96), (130, 70)], 8), ([(140, 128), (160, 128), (196, 124)], 6)]:
        stem(p, sp, w, w * .7, trunk)
    g = "#4a8a3a"
    for cx, cy, n in [(84, 92, 7), (172, 92, 7), (130, 64, 7), (196, 120, 5), (106, 118, 5), (152, 118, 5)]:
        for i in range(n):
            a = math.radians(-90 + 360 * i / n + 10)
            tip = (cx + 26 * math.cos(a), cy + 18 * math.sin(a))
            d = petal_d((cx, cy), tip, 20, "round")
            p.path(d, shade(g, -.08 if math.sin(a) > 0 else .04), line="#6a2a2a", width=2.4)
        oval(p, cx, cy, 5, 4, g, line=False)
    pot.front(p)


@A("rhipsalis", "rhipsalis")
def rhipsalis(p):
    pot = hanging(p, 92, 84)
    g = "#6aa04a"
    rr = random.Random(2)
    for i in range(10):
        u = -1 + 2 * i / 9
        p.stroke("M%s,94 q%s,-20 %s,-30" % (f(128 + u * 26), f(u * 8), f(u * 22)), outline(g), 6)
        p.stroke("M%s,94 q%s,-20 %s,-30" % (f(128 + u * 26), f(u * 8), f(u * 22)), shade(g, .1), 3.6)
    pot.front(p)
    strands = []
    for i in range(17):
        u = -1 + 2 * i / 16
        x0 = 128 + u * 38
        pts = [(x0, 94), (x0 + u * 14, 100), (x0 + u * 22 + rr.uniform(-4, 4), 150 + rr.uniform(-10, 10)), (x0 + u * 26 + rr.uniform(-8, 8), 200 + rr.uniform(-20, 24))]
        strands.append(curve(pts, 7))
    for sp in strands:
        p.stroke(smooth(sp, closed=False), outline(g), 6)
    for sp in strands:
        p.stroke(smooth(sp, closed=False), g, 3.6)
        x, y = sp[4]
        p.stroke("M%s,%s q%s,10 %s,24" % (f(x), f(y), f(4 if x > 128 else -4), f(8 if x > 128 else -8)), g, 3)
    stamp(p, circle_d(3.2), [(s[-1][0], s[-1][1] + 1) for s in strands[::3]] + [(90, 150), (168, 160)], "#f4f2ea", line="#8a8a7a", width=1.2)


@A("schlumbergera", "schlumbergera")
def schlumbergera(p):
    pot = potted(p, 172, 74)
    g = "#3f8a3a"
    pink = "#e0307a"
    def chain(x, y, ang, n, s=1.0, bend=12):
        for k in range(n):
            a = math.radians(ang + bend * k)
            L = 22 * s
            nx_, ny_ = x + L * math.cos(a), y + L * math.sin(a)
            # a flat segment with two teeth a side
            ux, uy = math.cos(a), math.sin(a); vx, vy = -uy, ux
            q = lambda t, o: (x + ux * L * t + vx * o * s, y + uy * L * t + vy * o * s)
            p.shape([q(0, 0), q(.3, 6), (*q(.55, 9), 0), q(.7, 7), (*q(1, 8), 0), q(1.02, 0), (*q(1, -8), 0), q(.7, -7), (*q(.55, -9), 0), q(.3, -6)], shade(g, -.06 * (k % 2)), width=2.2, t=.7)
            x, y = nx_, ny_
        # a flower at the tip: a tube, petals swept back, stamens out
        ux, uy = math.cos(a), math.sin(a)
        tip = (x + ux * 34 * s, y + uy * 34 * s)
        p.path(petal_d((x, y), tip, 12 * s, "round"), shade(pink, -.1), width=2.2)
        many(p, [petal_d((x + ux * 16 * s, y + uy * 16 * s), (x + ux * 30 * s - uy * u * 18 * s, y + uy * 30 * s + ux * u * 18 * s), 10 * s, "point") for u in (-1, 1)], pink, width=2)
        p.stroke("M%s,%s L%s,%s" % (f(x + ux * 20 * s), f(y + uy * 20 * s), f(tip[0] + ux * 10), f(tip[1] + uy * 10)), "#f6d0e0", 1.6)
    for x, ang, n, bend in [(108, 210, 3, -20), (148, -30, 3, 20), (114, 248, 4, -14), (142, -72, 4, 14), (126, 266, 4, 8)]:
        chain(x, 172, ang, n, 1, bend)
    pot.front(p)


@A("fern", "fern")
def fern(p):
    pot = potted(p, 180, 76)
    g = "#4a9a3a"
    # a fountain of long arching fronds, each a dense comb of small close leaflets tapering to the tip; the outer ones
    # lowest (drawn first, behind); a fiddlehead uncurling in the middle
    arcs = [((176, 136), (224, 222)), ((164, 100), (218, 164)), ((150, 72), (204, 98))]
    for i, (apex, tip) in enumerate(arcs):
        for d in (-1, 1):
            a = (128 + d * (apex[0] - 128), apex[1]); t = (128 + d * (tip[0] - 128), tip[1])
            sp = curve([(128 + d * 4, 182), (128 + d * (apex[0] - 128) * .45, (182 + apex[1]) / 2 - 12), a, t], 26)
            c = shade(g, (-.14, -.05, .04)[i])
            p.stroke(smooth(sp[::5] + [sp[-1]], closed=False), outline(c), 3.6)
            pinnae(p, sp[2:], 15, c, lean=.22, strokes=4.2)
    sp = curve([(128, 182), (124, 110), (130, 54), (146, 34)], 20)
    p.stroke(smooth(sp[::4] + [sp[-1]], closed=False), outline(g), 3.6)
    pinnae(p, sp[2:], 15, shade(g, .1), lean=.22, strokes=4.2)
    # the fiddlehead
    fh = "M118,182 Q112,150 110,136 Q108,124 116,122 Q124,122 122,130 Q120,135 115,132"
    p.stroke(fh, outline("#7aa848"), 6); p.stroke(fh, "#8ab858", 3.6)
    pot.front(p)


@A("staghorn", "staghorn")
def staghorn(p):
    """mounted on a wooden plaque (as the fern houses hung it): no pot"""
    wood = "#9a6a42"
    # the plaque on its wire and nail
    p.stroke("M128,10 L92,46 M128,10 L164,46", "#6a6058", 2)
    p.circle(128, 10, 3.5, "#8a8078", width=2)
    board = smooth([(128, 32), (178, 44), (196, 110), (186, 182), (128, 204), (70, 182), (60, 110), (78, 44)])
    p.path(board, wood)
    with clipd(p, board):
        p.stroke("M96,40 Q90,120 100,204 M118,34 Q112,120 122,204 M146,34 Q152,120 140,204 M168,44 Q176,120 162,200", shade(wood, -.25), 1.6)
        p.path(smooth([(170, 40), (200, 110), (190, 190), (160, 206), (178, 120)]), shade(wood, -.15), line=False)
    p.path(board, "none", line=outline(wood))
    # the sterile shield fronds: rounded papery fans pressed to the board, overlapping, tan behind, green in front, veined
    for cx, cy, r, c in [(110, 92, 44, "#b8965e"), (150, 96, 42, "#a88a58"), (128, 116, 46, "#9aa060"), (128, 132, 34, "#7a9a58")]:
        fan = smooth([(cx - r, cy + r * .5), (cx - r * .95, cy - r * .2), (cx - r * .55, cy - r * .75), (cx, cy - r * .9), (cx + r * .55, cy - r * .75), (cx + r * .95, cy - r * .2),
                      (cx + r, cy + r * .5), (cx, cy + r * .75)])
        p.path(fan, c, width=2.4)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(cx), f(cy + r * .6), f(cx + r * .9 * math.cos(t)), f(cy + r * .6 - r * 1.25 * math.sin(t))) for t in (k * math.pi / 8 for k in range(1, 8))), shade(c, -.25), 1.2)
    g = "#8aa088"

    # the fertile fronds: narrow at the base, widening into broad flat grey-green blades that fork in wide Y's into
    # broad tapering antler lobes, arching out and drooping; brown spore patches on the undersides of the lobe tips
    shapes, spores = [], []
    def blade(x, y, ang, L, w0, w1, depth):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a); nx, ny = -uy, ux
        ex, ey = x + L * ux, y + L * uy
        if depth == 0:                    # a lobe: broad, tapering to a blunt point, its tip curling down
            tx, ty = ex + 4 * (1 if ux > 0 else -1), ey + 6
            shapes.append(smooth([(x + nx * w0 / 2, y + ny * w0 / 2), (x + ux * L * .55 + nx * w0 * .42, y + uy * L * .55 + ny * w0 * .42),
                                  (tx, ty, 0), (x + ux * L * .55 - nx * w0 * .42, y + uy * L * .55 - ny * w0 * .42), (x - nx * w0 / 2, y - ny * w0 / 2)], t=.8))
            spores.append((x + ux * L * .68 + nx * w0 * .08, y + uy * L * .68 + ny * w0 * .08 + 2, ang, w0))
            return
        shapes.append(smooth([(x + nx * w0 / 2, y + ny * w0 / 2), (x + ux * L * .5 + nx * (w0 + w1) / 4, y + uy * L * .5 + ny * (w0 + w1) / 4),
                              (ex + nx * w1 / 2, ey + ny * w1 / 2, 0), (ex - nx * w1 / 2, ey - ny * w1 / 2, 0),
                              (x + ux * L * .5 - nx * (w0 + w1) / 4, y + uy * L * .5 - ny * (w0 + w1) / 4), (x - nx * w0 / 2, y - ny * w0 / 2)], t=.8))
        droop = 16 if ux > 0 else -16
        for da, s in ((-30, -1), (30, 1)):
            bx, by = ex + nx * s * w1 * .24, ey + ny * s * w1 * .24
            blade(bx, by, ang + da + droop, L * .78, w1 * .55, w1 * .62, depth - 1)
    for ang, L in [(166, 34), (14, 34), (118, 30)]:
        blade(128 + math.cos(math.radians(ang)) * 6, 146, ang, L, 10, 30, 2)
    p.path(" ".join(shapes), g, line=outline(g), width=4.4)
    p.path(" ".join(shapes), g, line=False)
    for x, y, a, w in spores:
        oval(p, x, y, w * .34, w * .2, "#7a5030", rot=a, line=False)
    p.stroke(" ".join("M%s,%s L%s,%s" % (f(128 + math.cos(math.radians(a_)) * 6), f(146), f(128 + math.cos(math.radians(a_)) * 30), f(146 + math.sin(math.radians(a_)) * 24)) for a_ in (166, 14, 118)), shade(g, -.2), 1.2)


def _pothos_leaf(c, streak):
    def draw(q):
        q.path(heart_d((0, 0), (30, 0), 26, .28), c)
        q.stroke("M5,2 q6,-1 10,-6 M14,4 q5,1 8,-2 M8,-3 l6,-3", streak, 2.6)
        q.stroke("M2,0 L24,0", shade(c, -.25), 1.4)
    return draw
