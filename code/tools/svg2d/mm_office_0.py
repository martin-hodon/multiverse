"""mm_office_0.py -- office, school and lab things (objects/office-school/...) and money and trade (objects/money-trade/...).
Small hand things lie at a slant over a soft shadow; boxes and machines stand in a gentle 3/4 view; flat paper things
(letters, cards, notes) lie slightly turned. No text, numerals or logos: writing is grey lines (officelib.text_lines)."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f
from kitchenlib import placed, vessel, rim_ellipse, flame, capsule_d, lathe_d, band_d, r_at, _ell, flat_ellipse
from householdlib import rod, eo, dashed, seg, hatch, dots_d, soft_box, rpoly_d, speckle, quad_pt, quad_cell, fringe
from furniturelib import grain, leg
from officelib import (text_lines, sheet, perf_d, notch_d, zig_edge, pencil_l, ticks, coin, chain, screw, card, chip,
                       PAPER, PAPER_D, INK, INK_BLUE, BRASS, GOLD, SILVER, COPPER, BRONZE, WOOD, WOOD_D, WOOD_L, GLASS,
                       STEEL, CHROME, IRON, BLACK, WHITE, ERASER)

O = "objects/office-school/"
M = "objects/money-trade/"
GILT = "#dbab3c"
RED, BLUE, GREEN, YELLOW, ORANGE, PURPLE = "#d6413a", "#3f6fc0", "#3f9a52", "#f2c230", "#ef8a2c", "#7b4fa8"


def A(grp, id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(grp + id_, title, **meta)


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


# ---- writing and drawing -----------------------------------------------------------------------------------------------
@A(O, "pencil", "Pencil", word="pencil")
def pencil(p):
    p.shadow(128, 200, y=196, h=9)
    with placed(p, 128, 128, -118, 236):
        pencil_l(p, 236, 26)


@A(O, "coloured-pencils", "Coloured pencils", word="coloured pencil")
def coloured_pencils(p):
    p.shadow(128, 120, h=8)
    cols = ["#d63a33", ORANGE, YELLOW, "#4caf50", BLUE, PURPLE, "#8a5530"]
    angs = [-24, -16, -8, 0, 8, 16, 24]
    order = sorted(range(7), key=lambda i: -abs(angs[i]))
    for i in order:
        with p.group("translate(128,292) rotate(%s) translate(0,-250)" % angs[i]):
            pencil_l(p, 188, 22, cols[i], lead=cols[i], eraser=False, end_col=WOOD_L)


def crayon(p, x, y0, y1, w, col):
    """an upright wax crayon: blunt cone at y0, wrapper below"""
    h = w / 2
    tip = smooth([(x - h, y0 + 18, 0), (x - h * .55, y0 + 4), (x - h * .3, y0, 0), (x + h * .3, y0, 0), (x + h * .55, y0 + 4), (x + h, y0 + 18, 0)], t=.6)
    p.path(tip, col)
    p.sheen(tip, x - h * .5, x - h * .2, WHITE, .35)
    d = p.rect(x - h, y0 + 16, w, y1 - y0 - 16, shade(col, .12))
    with p.clip(d):
        p.rect(x - h, y0 + 22, w, 5, shade(col, -.3), line=False)
        p.rect(x + h * .3, y0 + 16, w, y1 - y0, shade(col, -.08), line=False)
        p.rect(x - h * .7, y0 + 16, w * .18, y1 - y0, WHITE, line=False, opacity=.35)
    p.path(d, "none", line=outline(col))


@A(O, "crayons", "Wax crayons", word="crayon")
def crayons(p):
    p.shadow(128, 210, h=10)
    box = "#2f8a4e"
    x, y, w, h, dx, dy = 52, 120, 136, 108, 30, 20
    p.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)], shade(box, -.22))
    p.poly([(x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y)], shade(box, -.5))
    cols = ["#d63a33", ORANGE, YELLOW, "#55b04a", "#2c9bd6", BLUE, PURPLE, "#8a5530"]
    tops = [52, 40, 58, 36, 48, 30, 54, 44]
    for i, c in enumerate(cols):
        cx = x + 12 + i * 15.5 + dx * .45
        crayon(p, cx, tops[i] + 6, y + 6, 15, c)
    fd = p.rect(x, y, w, h, box)
    with p.clip(fd):
        p.path(smooth([(x - 5, y + 70), (x + 40, y + 58), (x + 90, y + 76), (x + w + 5, y + 62), (x + w + 5, y + h + 5), (x - 5, y + h + 5)]), YELLOW, line=outline(YELLOW), width=2)
        p.rect(x - 5, y + 86, w + 10, 6, "#d63a33", line=False)
    p.rect(x + 22, y + 16, w - 44, 30, WHITE, r=6, width=2.2)
    text_lines(p, x + 32, x + w - 32, y + 26, 2, 10, INK, 2.4, seed=4, last=.6)
    with placed(p, 196, 214, -100, 92):
        p.path(smooth([(-6, 18, 0), (-3, 4), (0, 0, 0), (3, 4), (6, 18, 0)], t=.6), "#2c9bd6")
        d = p.rect(-7.5, 16, 15, 76, shade("#2c9bd6", .12))
        p.rect(-7.5, 24, 15, 4, shade("#2c9bd6", -.3), line=False)


def marker_l(p, L, w, body, cap, tip=None, capped=True, clip=True, end=None):
    """a felt-tip / marker in the local frame, its tip (or cap top) at (0, 0)"""
    h = w / 2
    if capped:
        c = L * .36
        p.path(rect_d(-h, c - 4, w, L - c + 4, (0, 0, h * .5, h * .5)), body)
        p.rect(-h, L - 16, w, 16, end or cap, r=(0, 0, h * .5, h * .5))
        p.sheen(rect_d(-h, c, w, L - c - 16), -h * .55, -h * .15, WHITE, .5)
        cd = p.path(rect_d(-h - 1.5, 0, w + 3, c + 6, (h, h, 2, 2)), cap)
        p.sheen(cd, -h * .55, -h * .15, WHITE, .4)
        p.rect(-h - 1.5, c - 4, w + 3, 6, shade(cap, -.15), r=2, width=2)
        if clip:
            p.path(smooth([(h - 2, 8, 0), (h + 7, 10), (h + 7, c * .82), (h + 3, c * .95), (h + 1, c * .8, 0)], t=.6), shade(cap, -.08), width=2.4)
    return h


@A(O, "felt-tip", "Felt-tip pen", word="felt-tip pen")
def felt_tip(p):
    p.shadow(128, 196, y=208, h=9)
    red, wt = "#e0383a", "#f4f5f7"
    with placed(p, 136, 118, -116, 214):
        p.path(rect_d(-3.5, 0, 7, 14, (3.5, 3.5, 0, 0)), red, width=2)
        cone = p.path(poly([(-5, 12), (5, 12), (13, 38), (-13, 38)]), wt)
        p.path(rect_d(-13, 36, 26, 118, 0), wt)
        p.sheen(rect_d(-13, 36, 26, 118, 0), -9, -4, "#ffffff", .9)
        p.path(rect_d(-13, 36, 26, 118, 0), "#000", line=False, opacity=0)
        with p.clip(rect_d(-13, 36, 26, 118, 0)):
            p.rect(5, 30, 10, 130, shade(wt, -.12), line=False)
        p.rect(-13, 118, 26, 8, red, width=2)
        # the cap posted on the back end, with its clip
        cap = p.path(rect_d(-15.5, 144, 31, 70, (2, 2, 15, 15)), red)
        p.sheen(cap, -11, -5, "#ffffff", .4)
        p.rect(-15.5, 144, 31, 6, shade(red, -.15), r=2, width=2)
        p.path(smooth([(13, 200, 0), (21, 198), (21, 160), (18, 154), (15, 160, 0)], t=.5), shade(red, -.08), width=2.4)
    p.stroke(smooth([(42, 170), (58, 186), (80, 200), (104, 190), (130, 206), (158, 194), (186, 208), (214, 198)], closed=False), red, 6)


@A(O, "highlighter", "Highlighter", word="marker")
def highlighter(p):
    p.shadow(130, 200, y=214, h=9)
    yel = "#f3ec3c"
    p.path(poly([(30, 196), (176, 190), (180, 214), (34, 220)]), yel, line=False, opacity=.75)
    with placed(p, 150, 118, -128, 196):
        L, w = 196, 44
        h = w / 2
        p.path(poly([(-9, 0), (9, 8), (11, 22), (-11, 22)]), yel, line=outline("#c9b820"))
        p.path(poly([(-9, 0), (9, 8), (2, 10), (-5, 4)]), shade(yel, -.15), line=False)
        p.path(rect_d(-14, 20, 28, 18, 3), "#5a5f66")
        body = p.path(smooth([(-14, 36, 0), (14, 36, 0), (h, 56), (h, L - 10), (h - 4, L, 0), (-h + 4, L, 0), (-h, L - 10), (-h, 56)], t=.5), "#f6f05a")
        with p.clip(body):
            p.rect(h * .35, 30, w, L, shade("#f6f05a", -.12), line=False)
            p.rect(-h * .75, 40, w * .14, L, WHITE, line=False, opacity=.5)
            p.rect(-h, 96, w, 50, "#3a3d44", line=False)
            p.rect(-h, 96, w, 4, shade("#3a3d44", .3), line=False)
        p.path(body, "none", line=outline("#c9b820"))


@A(O, "ballpoint", "Ballpoint pen", word="ballpoint pen")
def ballpoint(p):
    p.shadow(128, 190, y=206, h=8)
    with placed(p, 128, 116, -126, 236):
        L, w = 236, 20
        h = w / 2
        p.path(poly([(-1.5, 0), (1.5, 0), (h * .55, 26), (-h * .55, 26)]), CHROME)
        p.circle(0, 1, 2.2, IRON, line=False)
        p.path(poly([(-h * .55, 24), (h * .55, 24), (h, 46), (-h, 46)]), "#2b3240")
        grip = p.rect(-h, 44, w, 46, "#30353f", r=3)
        hatch(p, grip, [(-h, 48 + k * 5, h, 48 + k * 5) for k in range(9)], "#545c6a", 2, .9)
        bd = p.rect(-h, 88, w, L - 120, BLUE)
        with p.clip(bd):
            p.rect(-h * .6, 88, w * .22, L, WHITE, line=False, opacity=.45)
            p.rect(h * .4, 88, w, L, shade(BLUE, -.18), line=False)
        p.rect(-h - 1, L - 36, w + 2, 12, CHROME, r=2, width=2.4)
        p.path(rect_d(-h * .6, L - 24, w * .6 * 2, 24, (0, 0, 5, 5)), "#2b3240")
        p.path(smooth([(-h + 1, L - 40, 0), (-h - 7, L - 42), (-h - 8, L - 110), (-h - 4, L - 118), (-h - 1, L - 110, 0)], t=.5), CHROME, width=2.4)
        p.sheen(rect_d(-h - 9, L - 116, 8, 74), -h - 8, -h - 5, WHITE, .6)


@A(O, "fountain-pen", "Fountain pen", word="pen")
def fountain_pen(p):
    p.shadow(128, 196, y=210, h=8)
    blk, gold = "#24262c", GILT
    with placed(p, 128, 118, -130, 240):
        L = 240
        nib = smooth([(0, 0, 0), (6, 14), (10, 34), (11, 52, 0), (-11, 52, 0), (-10, 34), (-6, 14)], t=.8)
        p.path(nib, gold)
        p.stroke("M0,3 L0,30", shade(gold, -.5), 1.6)
        p.circle(0, 32, 2.6, shade(gold, -.5), line=False)
        p.stroke("M-6,44 Q0,40 6,44", shade(gold, -.3), 1.4)
        p.path(poly([(-12, 50), (12, 50), (13, 74), (-13, 74)]), blk)
        p.path(rect_d(-14, 72, 28, 8, 2), gold, width=2.2)
        bd = p.path(rect_d(-15, 78, 30, 86, 3), blk)
        p.path(rect_d(-16, 162, 32, 8, 2), gold, width=2.2)
        cap = p.path(rect_d(-17, 168, 34, L - 168, (3, 3, 14, 14)), blk)
        p.path(rect_d(-18, 170, 36, 9, 2), gold, width=2.2)
        for d in (bd, cap):
            p.sheen(d, -12, -6, WHITE, .4)
        p.path(smooth([(17, 176, 0), (25, 180), (25, 214), (21, 220), (18, 214, 0)], t=.5), gold, width=2.4)


@A(O, "eraser", "Eraser", word="rubber")
def eraser(p):
    p.shadow(128, 190, y=222, h=12)
    with rot(p, 128, 160, -10):
        x, y, w, h, dx, dy = 40, 128, 148, 64, 30, 26
        soft_box(p, x, y, w, h, dx, dy, ERASER, r=12)
        sx = x + 66
        p.box(sx, y - 4, w - 66 + 4, h + 8, dx, dy, "#3f74c4", side=shade("#3f74c4", -.22), top=shade("#3f74c4", .2))
        p.rect(sx + 14, y + 16, 50, 30, WHITE, r=4, width=2)
        text_lines(p, sx + 20, sx + 58, y + 26, 2, 10, INK, 2.2, seed=6, last=.6)
    R = random.Random(3)
    for i in range(7):
        x, y = 40 + R.uniform(0, 44), 214 + R.uniform(-2, 8)
        p.poly([(x + R.uniform(-4, -2), y + R.uniform(-2, 0)), (x + R.uniform(1, 4), y - R.uniform(1, 3)), (x + R.uniform(2, 4), y + R.uniform(1, 3)), (x - 1, y + 3)],
               shade(ERASER, -.12), line=shade(ERASER, -.4), width=1.2)


@A(O, "pencil-sharpener", "Pencil sharpener", word="pencil sharpener")
def pencil_sharpener(p):
    p.shadow(122, 200, h=12)
    al = "#b9c1ca"
    x, y, w, h, dx, dy = 50, 112, 120, 112, 34, 30
    fd, td, sd = p.box(x, y, w, h, dx, dy, al, top=shade(al, .3), side=shade(al, -.18))
    hatch(p, sd, [(x + w + k, y - dy, x + w + k, y + h) for k in range(4, dx, 5)], shade(al, -.4), 1.6, .8)
    with p.clip(fd):
        p.rect(x, y + h * .72, w, h, shade(al, -.08), line=False)
    cx, cy = x + w * .48, y + h * .48
    p.circle(cx, cy, 34, shade(al, -.35))
    p.circle(cx, cy, 25, "#5a5f66", line=False)
    p.circle(cx, cy, 15, "#33363b", line=False)
    p.circle(cx, cy, 6, "#1d1f23", line=False)
    p.sheen(fd, x + 8, x + 16, WHITE, .5)
    blade = poly([(x + 14, y - 4), (x + w - 6, y - 4), (x + w + dx * .7 - 6, y - dy * .7 - 4), (x + 14 + dx * .7, y - dy * .7 - 4)])
    p.path(blade, "#e6ebf0", width=2.4)
    screw(p, x + w * .6 + dx * .35, y - dy * .35 - 4, 5.5, STEEL)
    # a curl of shaving
    sc, scy = 206, 228
    outer = [(sc + (26 if i % 2 == 0 else 21) * math.cos(math.radians(a)), scy + (26 if i % 2 == 0 else 21) * math.sin(math.radians(a)) * .8)
             for i, a in enumerate(range(186, 356, 10))]
    p.path(smooth([(sc - 4, scy, 0)] + outer + [(sc + 4, scy, 0)], t=.6), WOOD_L, width=2.2)
    p.stroke(smooth(outer, closed=False, t=.6), "#f2c230", 3.2)
    p.stroke(smooth([(sc - 12, scy - 4), (sc, scy - 12), (sc + 12, scy - 4)], closed=False), shade(WOOD_L, -.3), 1.4)


@A(O, "ruler", "Ruler", word="ruler")
def ruler(p):
    p.shadow(128, 220, y=196, h=10)
    with rot(p, 128, 128, -24):
        d = p.rect(12, 104, 232, 48, "#e8c48a", r=4)
        grain(p, d, 12, 104, 244, 152, shade("#e8c48a", -.18), n=3)
        p.rect(12, 104, 232, 5, "#c3cad1", line=False)
        ticks(p, 20, 212, 109, 4.8, (16, 11, 6), "#3a2a1c", 1.5)
        p.circle(228, 136, 5, shade("#e8c48a", -.4))
        p.path(d, "none", line=outline("#e8c48a"))


@A(O, "protractor", "Protractor", word="-")
def protractor(p):
    p.shadow(128, 230, h=8)
    cx, cy, R, r = 128, 222, 112, 46
    col = "#bfe2f0"
    d = "M%s,%s A%s,%s 0 0 1 %s,%s Z" % (f(cx - R), f(cy), f(R), f(R), f(cx + R), f(cy))
    hole = "M%s,%s A%s,%s 0 0 1 %s,%s Z" % (f(cx - r), f(cy - 8), f(r), f(r), f(cx + r), f(cy - 8))
    eo(p, d + " " + hole, col, line=shade(col, -.5))
    ln = "#2c5f86"
    parts = []
    for i in range(0, 181, 5):
        a = math.radians(180 + i)
        L = 18 if i % 30 == 0 else 12 if i % 10 == 0 else 7
        parts.append("M%s,%s L%s,%s" % (f(cx + (R - 3) * math.cos(a)), f(cy + (R - 3) * math.sin(a)), f(cx + (R - 3 - L) * math.cos(a)), f(cy + (R - 3 - L) * math.sin(a))))
    p.stroke(" ".join(parts), ln, 1.6)
    p.stroke(arc_d(cx, cy, R - 30, R - 30, 180, 360, n=24), ln, 1.4, .8)
    for i in (30, 60, 90, 120, 150):
        a = math.radians(180 + i)
        p.stroke("M%s,%s L%s,%s" % (f(cx + (r + 6) * math.cos(a)), f(cy + (r + 6) * math.sin(a)), f(cx + (R - 34) * math.cos(a)), f(cy + (R - 34) * math.sin(a))), ln, 1.1, .6)
    p.stroke("M%s,%s H%s" % (f(cx - R + 6), f(cy - 4), f(cx + R - 6)), ln, 1.6)
    p.stroke("M%s,%s v-12" % (f(cx), f(cy - 4)), ln, 2)
    with p.clip(d):
        p.path(poly([(40, 120), (60, 120), (110, 240), (90, 240)]), WHITE, line=False, opacity=.5)


@A(O, "compasses", "Compasses", word="compasses")
def compasses(p):
    p.shadow(128, 200, h=8)
    p.stroke(arc_d(70, 226, 116, 22, -50, 12), "#6d737b", 2.2)
    hx, hy = 128, 46
    st = "#c8ced6"
    # left leg ends in the needle, right leg in the lead holder
    p.path(poly([(hx - 10, hy + 4), (hx - 1, hy + 8), (82, 196), (74, 194)]), st)
    p.path(poly([(78, 194), (82, 196), (71, 228), (70, 226)]), "#7d848c", width=2)
    p.path(poly([(hx + 1, hy + 8), (hx + 10, hy + 4), (176, 174), (167, 178)]), st)
    p.path(poly([(166, 170), (180, 166), (188, 198), (176, 202)]), "#5a6068", width=2.4)
    screw(p, 177, 182, 4.5, STEEL)
    p.path(poly([(178, 200), (186, 198), (186, 214), (183, 226), (180, 214)]), "#f2c230", width=2.2)
    p.path(poly([(181, 216), (185, 215), (183, 226)]), "#3b3b40", line=False)
    # the adjusting screw bar and wheel
    p.tube("M98,130 L158,130", "#9aa2ab", 5)
    p.oval(128, 130, 6, 12, "#7d848c", width=2)
    hatch(p, oval_d(128, 130, 6, 12), [(122, 120 + k * 3, 134, 120 + k * 3) for k in range(8)], "#4a4f56", 1.2, .8)
    p.circle(hx, hy + 4, 12, st)
    p.circle(hx, hy + 4, 4, "#7d848c", line=False)
    hd = p.rect(hx - 7, 12, 14, 34, "#9aa2ab", r=4)
    hatch(p, hd, [(hx - 7, 16 + k * 4, hx + 7, 16 + k * 4) for k in range(8)], "#5a6068", 1.3, .8)


@A(O, "glue-stick", "Glue stick", word="glue")
def glue_stick(p):
    p.shadow(132, 200, h=12)
    cx, top = 100, 84
    body = "#ffffff"
    v = vessel(p, [(top, 34), (222, 34)], body, cx=cx, open_=False, sheen=(-.75, -.5))
    with p.clip(v["d"]):
        p.rect(cx - 40, 112, 80, 86, "#7b4fa8", line=False)
        p.rect(cx - 40, 118, 80, 5, YELLOW, line=False)
        p.rect(cx - 40, 186, 80, 5, YELLOW, line=False)
        p.path(band_d([(top, 34), (222, 34)], cx, .5, 1.3), "#000", line=False, opacity=.08)
    p.path(v["d"], "none", line=outline("#c8c8d0"))
    p.rect(cx - 35, 204, 70, 18, "#e7e7ee", line=False)
    hatch(p, v["d"], [(cx - 34 + k * 5, 204, cx - 34 + k * 5, 230) for k in range(14)], "#9a9aa8", 1.3, .8)
    p.oval(cx, top, 34, 10, "#e3e3ea", line=outline("#c8c8d0"))
    clipd = poly([(cx - 60, 0), (cx + 60, 0), (cx + 60, top)] + _ell(cx, top, 30, 9, 0, 180) + [(cx - 60, top)])
    with p.clip(clipd):
        g = vessel(p, [(48, 27), (top + 4, 27)], "#fbf7e8", cx=cx, open_=False)
    p.oval(cx, 48, 27, 8, "#fffdf3", line=outline("#e0d6b0"))
    # the cap stands beside it
    c2 = 192
    vessel(p, [(158, 32), (224, 32)], "#7b4fa8", cx=c2, open_=False)
    p.oval(c2, 158, 32, 9.6, shade("#7b4fa8", .2))
    p.rect(c2 - 32, 214, 64, 4, YELLOW, line=False)


@A(O, "sticky-tape", "Sticky tape", word="tape")
def sticky_tape(p):
    p.shadow(128, 220, h=12)
    dk = "#3a3f47"
    cx, cy = 104, 148
    # the back wall, the roll, then the front wall hiding its lower half
    p.path(smooth([(30, 226, 0), (34, 170), (58, 150, 0), (200, 152, 0), (222, 170), (226, 226, 0)], t=.6), shade(dk, -.25))
    tape = "#e9c46a"
    p.circle(cx, cy, 60, tape, line=shade(tape, -.45))
    p.circle(cx, cy, 52, shade(tape, .2), line=False, opacity=.7)
    p.circle(cx, cy, 34, "#c99a5a", line=shade("#c99a5a", -.45))
    p.circle(cx, cy, 28, shade(dk, -.2), line=False)
    p.stroke(arc_d(cx, cy, 44, 44, 200, 280), WHITE, 3, .6)
    p.path(smooth([(cx + 30, cy - 50, 0), (cx + 60, cy - 2), (212, 152, 0), (214, 160, 0), (cx + 58, cy + 4), (cx + 26, cy - 48, 0)], t=.6), shade(tape, .25), line=shade(tape, -.35), width=1.8)
    p.path(poly([(210, 152), (222, 152), (222, 176), (213, 178)]), shade(tape, .3), line=shade(tape, -.35), width=1.8)
    front = smooth([(24, 228, 0), (24, 184), (36, 160), (60, 154, 0), (192, 158, 0), (222, 158, 0), (232, 186), (232, 228, 0)], t=.6)
    p.path(front, dk)
    p.sheen(front, 40, 56, WHITE, .2)
    with p.clip(front):
        p.rect(20, 218, 220, 14, shade(dk, -.3), line=False)
    teeth = [(196, 160)] + [(200 + i * 4, 150 + (i % 2) * 6) for i in range(8)] + [(230, 160)]
    p.poly(teeth, "#d7dde3", width=2)
    p.circle(cx, 192, 9, shade(dk, .25), line=False)


@A(O, "stapler", "Stapler", word="stapler")
def stapler(p):
    p.shadow(128, 220, h=10)
    dk, ch = "#30343b", "#cfd5dc"
    p.rect(20, 206, 214, 22, dk, r=10)
    p.rect(190, 200, 34, 8, ch, r=2, width=2)
    p.path(rect_d(28, 164, 44, 48, 12), ch)
    p.rect(52, 184, 166, 14, "#8d969f", r=3)
    arm = smooth([(24, 172), (34, 150), (70, 138), (200, 132), (228, 142), (234, 168, 0), (216, 184, 0), (70, 186, 0), (30, 186)], t=.8)
    p.path(arm, dk)
    top = smooth([(40, 152), (70, 140), (200, 134), (226, 144), (230, 162, 0), (210, 162, 0), (70, 160, 0), (42, 162)], t=.8)
    p.path(top, ch)
    p.sheen(top, 0, 256, WHITE, 0)
    with p.clip(top):
        p.path(poly([(0, 136), (256, 126), (256, 141), (0, 151)]), WHITE, line=False, opacity=.6)
    p.circle(50, 176, 6, ch)
    p.circle(50, 176, 2.5, "#5a5f66", line=False)


@A(O, "hole-punch", "Hole punch", word="hole punch")
def hole_punch(p):
    p.shadow(128, 226, h=12)
    base = "#3c5a7a"
    p.rect(8, 206, 40, 8, "#c3cad1", r=2, width=2)
    p.rect(8, 198, 6, 16, "#c3cad1", r=2, width=2)
    p.box(34, 196, 180, 32, 20, 16, base, side=shade(base, -.25), top=shade(base, .2))
    p.rect(40, 200, 168, 4, shade(base, -.55), line=False)
    for x in (82, 166):
        vessel(p, [(146, 15), (198, 15)], "#c3cad1", cx=x + 10, open_=False, tilt=.3)
    lev = shade(base, -.35)
    p.path(smooth([(40, 156, 0), (46, 128), (80, 114), (176, 114), (212, 128), (222, 150, 0), (200, 164, 0), (60, 164, 0)], t=.8), shade(lev, .25))
    lever = smooth([(36, 166, 0), (40, 140), (72, 126), (180, 126), (212, 140), (218, 166, 0)], t=.8)
    p.path(lever, lev)
    p.sheen(lever, 50, 64, WHITE, .25)
    p.rect(92, 134, 74, 12, shade(lev, .25), r=6, width=2)
    p.oval(24, 224, 5, 3, "#f4f1ea", width=1.6)
    p.oval(232, 224, 5, 3, "#f4f1ea", width=1.6)


def gem_d(s=1.0):
    pts = "M6,52 L6,122 A8,8 0 0 1 -10,122 L-10,22 A12,12 0 0 1 14,22 L14,138 A16,16 0 0 1 -18,138 L-18,58"
    return pts


@A(O, "paper-clip", "Paper clip", word="clip")
def paper_clip(p):
    p.shadow(128, 190, y=206, h=9)
    with p.group("translate(130,28) rotate(28) scale(1.3)"):
        p.tube(gem_d(), "#cfd5dc", 4.4, width=1.6)
        p.stroke("M-18,60 L-18,138", WHITE, 1.4, .7)
    with p.group("translate(184,86) rotate(-22) scale(.85)"):
        p.tube(gem_d(), "#e0463c", 5, width=1.6)


@A(O, "drawing-pin", "Drawing pin", word="-")
def drawing_pin(p):
    p.shadow(128, 150, h=9)
    with rot(p, 128, 130, 12):
        p.path(poly([(124.5, 136), (131.5, 136), (128, 222)]), "#a9b1ba", width=2.2)
        p.stroke("M126.5,142 L127.8,210", "#ffffff", 1.4, .7)
        p.path(lathe_d([(112, 22), (122, 16), (132, 10), (140, 7)], cx=128, tilt=.28), shade(BRASS, -.12))
        flat_ellipse(p, 128, 96, 72, 22, BRASS, thick=10)
        p.oval(128, 96, 40, 12, shade(BRASS, -.1), line=shade(BRASS, -.35), width=1.6)
        p.oval(104, 90, 18, 5, "#ffffff", line=False, opacity=.45, rot=-4)


@A(O, "rubber-stamp", "Rubber stamp", word="stamp")
def rubber_stamp(p):
    p.shadow(128, 226, h=12)
    # the ink pad tin, lid open behind
    tin = "#c94d3f"
    p.path(poly([(150, 192), (226, 192), (234, 150), (158, 150)]), shade(tin, -.15))
    p.box(128, 212, 96, 16, 22, 20, tin)
    p.path(poly([(134, 210), (218, 210), (236, 194), (152, 194)]), "#3b4c86", line=outline("#3b4c86"), width=1.6)
    # the stamp
    w = WOOD
    p.path(rect_d(40, 206, 96, 16, 2), "#c43a3a")
    p.box(38, 178, 100, 28, 14, 10, w)
    prof = [(110, 10), (126, 14), (150, 26), (172, 30), (176, 34)]
    p.path(lathe_d([(y, r) for y, r in prof], cx=95, tilt=.25), shade(w, .1))
    p.oval(95, 72, 26, 34, shade(w, .1))
    p.oval(95, 102, 12, 5, shade(w, -.1), width=2)
    p.oval(86, 58, 7, 11, WHITE, line=False, opacity=.4)


@A(O, "notebook", "Notebook", word="notebook")
def notebook(p):
    p.shadow(132, 200, h=10)
    cov = "#2f6db5"
    p.rect(60, 30, 158, 198, PAPER, r=(2, 10, 10, 2))
    p.stroke("M216,40 V222 M60,226 H212", PAPER_D, 2)
    d = p.rect(54, 24, 158, 198, cov, r=(2, 10, 10, 2))
    p.rect(194, 24, 9, 198, "#d84a3a", line=False)
    p.rect(194, 24, 9, 198, "none", line=shade("#d84a3a", -.5), width=1.6)
    p.rect(84, 60, 92, 50, WHITE, r=5, width=2.4)
    text_lines(p, 94, 166, 74, 3, 11, INK, 2.2, seed=2, last=.5)
    p.sheen(d, 60, 74, WHITE, .14)
    for i in range(14):
        y = 34 + i * 13.5
        p.oval(66, y, 3, 3, "#1f2a3a", line=False)
        p.stroke("M%s,%s C%s,%s %s,%s %s,%s" % (f(67), f(y), f(56), f(y - 10), f(42), f(y - 8), f(44), f(y + 2)), "#5b6068", 5)
        p.stroke("M%s,%s C%s,%s %s,%s %s,%s" % (f(67), f(y), f(56), f(y - 10), f(42), f(y - 8), f(44), f(y + 2)), "#d3d8de", 2.6)


@A(O, "folder", "Ring binder", word="folder")
def folder(p):
    p.shadow(140, 200, h=12)
    cov = "#2d5f9e"
    x, y, w, h, dx, dy = 70, 30, 72, 196, 84, 22
    fd, td, sd = p.box(x, y, w, h, dx, dy, cov, top=PAPER, side=shade(cov, .08))
    with p.clip(td):
        p.stroke(" ".join("M%s,%s l%s,%s" % (f(x + 6 + k * 5), f(y), f(dx), f(-dy)) for k in range(12)), PAPER_D, 1.4)
        p.path(poly([(x - 2, y + 2), (x + 4, y + 2), (x + 4 + dx, y - dy + 2), (x - 2 + dx, y - dy + 2)]), cov, line=False)
        p.path(poly([(x + w - 4, y + 2), (x + w + 2, y + 2), (x + w + 2 + dx, y - dy + 2), (x + w - 4 + dx, y - dy + 2)]), cov, line=False)
    p.path(td, "none", line=outline(PAPER))
    with p.clip(sd):
        speckle(p, sd, (x + w, y - dy, x + w + dx, y + h), 26, 4.5, shade(cov, -.12), seed=3)
        p.path(poly([(x + w, y + h - 8), (x + w + dx, y + h - dy - 8), (x + w + dx, y + h), (x + w, y + h + 8)]), "#c3cad1", line=False)
    p.path(sd, "none", line=outline(cov))
    with p.clip(fd):
        speckle(p, fd, (x, y, x + w, y + h), 20, 4.5, shade(cov, -.12), seed=5)
        p.rect(x, y + h - 8, w, 10, "#c3cad1", line=False)
    p.rect(x + 12, y + 22, w - 24, 76, WHITE, r=3, width=2.2)
    p.rect(x + 12, y + 22, w - 24, 76, "none", line="#a9b1ba", width=1.6)
    text_lines(p, x + 20, x + w - 20, y + 36, 5, 11, INK, 2.2, seed=7, last=.5)
    p.circle(x + w / 2, y + 150, 13, "#1f2a3a", line="#c3cad1", width=4)
    p.path(fd, "none", line=outline(cov))


@A(O, "clipboard", "Clipboard", word="-")
def clipboard(p):
    p.shadow(128, 190, h=10)
    with rot(p, 128, 130, -5):
        bd = "#b5753f"
        d = p.rect(48, 28, 162, 202, bd, r=12)
        speckle(p, d, (48, 28, 210, 230), 50, 2, shade(bd, -.12), seed=2)
        sheet(p, 60, 50, 138, 168, PAPER, curl=18)
        text_lines(p, 96, 186, 82, 1, 0, INK, 2.4, seed=4, last=1)
        for i in range(5):
            y = 108 + i * 20
            p.rect(72, y - 7, 12, 12, WHITE, width=1.8)
            text_lines(p, 94, 184, y, 1, 0, INK, 2.2, seed=10 + i, last=.6 + (i % 3) * .15)
            if i < 3: p.stroke("M74,%s l4,5 l8,-10" % f(y - 2), "#3a9a4a", 2.6)
        st = "#c9cfd6"
        p.path(smooth([(86, 40, 0), (90, 20), (104, 14), (152, 14), (166, 20), (170, 40, 0)], t=.6), st)
        p.path(rect_d(100, 22, 56, 10, 5), "#8d969f", width=2)
        p.path(rect_d(80, 38, 96, 16, 4), st)
        p.sheen(rect_d(80, 38, 96, 16, 4), 84, 96, WHITE, .5)
        p.circle(92, 46, 3, "#8d969f", width=1.4)
        p.circle(164, 46, 3, "#8d969f", width=1.4)


@A(O, "envelope", "Envelope", word="envelope")
def envelope(p):
    p.shadow(128, 210, y=212, h=12)
    with rot(p, 128, 128, -6):
        e = "#f6eedc"
        x, y, w, h = 28, 62, 200, 136
        p.rect(x, y, w, h, e, r=4)
        p.path(poly([(x + 2, y + h - 2), (x + w * .5, y + h * .48), (x + w - 2, y + h - 2)]), shade(e, -.06), line=shade(e, -.35), width=2)
        p.path(poly([(x + 2, y + 2), (x + w * .5, y + h * .62), (x + w - 2, y + 2)]), shade(e, .3), line=shade(e, -.35), width=2.2)
        p.path(poly([(x + 6, y + 6), (x + w * .5, y + h * .58), (x + w - 6, y + 6)]), "none", line=shade(e, -.1), width=1.4)
        cx, cy = x + w * .5, y + h * .6
        wax = "#b3262c"
        R = random.Random(2)
        p.shape([(cx + 20 * math.cos(a) * R.uniform(.9, 1.08), cy + 20 * math.sin(a) * R.uniform(.9, 1.08)) for a in (i * math.pi / 6 for i in range(12))], wax)
        p.circle(cx, cy, 12, shade(wax, -.12), line=shade(wax, -.4), width=1.6)
        p.path(regular_d(cx, cy, 7, 5), shade(wax, .15), line=False)
        p.oval(cx - 8, cy - 9, 5, 3, WHITE, line=False, opacity=.4, rot=-30)


@A(O, "letter", "Letter", word="letter")
def letter(p):
    p.shadow(128, 210, y=218, h=10)
    with rot(p, 128, 128, -7):
        x, y, w, h = 52, 22, 152, 204
        d = sheet(p, x, y, w, h, PAPER, curl=20)
        p.stroke("M%s,%sh%s M%s,%sh%s" % (x, y + h / 3, w, x, y + 2 * h / 3, w), PAPER_D, 1.8)
        p.stroke("M%s,%sh%s" % (x + 16, y + 22, 50), INK_BLUE, 2.4)
        text_lines(p, x + 16, x + w - 16, y + 44, 10, 13, INK_BLUE, 2.2, seed=5, hand=True, last=.5, opacity=.85)
        p.stroke(smooth([(x + 90, y + 186), (x + 100, y + 174), (x + 108, y + 188), (x + 118, y + 176), (x + 134, y + 184)], closed=False), INK_BLUE, 2.4)


@A(O, "postcard", "Postcard", word="postcard")
def postcard(p):
    p.shadow(128, 216, y=214, h=12)
    with rot(p, 136, 100, 9):
        d = p.rect(70, 28, 168, 112, WHITE, r=3)
        p.stroke("M150,44 V128", "#b6bcc4", 1.6)
        text_lines(p, 162, 226, 84, 3, 14, INK, 2, seed=3, last=1)
        text_lines(p, 82, 140, 56, 5, 12, INK_BLUE, 2, seed=4, hand=True, last=.5)
        p.path(perf_d(200, 36, 28, 32, 2, 6), "#f4d9a0", line=shade("#f4d9a0", -.45), width=1.4)
    with rot(p, 116, 156, -7):
        x, y, w, h = 16, 100, 184, 120
        p.rect(x, y, w, h, WHITE, r=3)
        pic = rect_d(x + 8, y + 8, w - 16, h - 16)
        with p.clip(pic):
            p.rect(x, y, w, h, "#8fd0ee", line=False)
            p.circle(x + 140, y + 34, 13, "#f7d046", line=outline("#f7d046"), width=2)
            p.path(poly([(x, y + 70), (x + 40, y + 36), (x + 70, y + 60), (x + 100, y + 30), (x + 150, y + 72)]), "#5f9a6a", line=outline("#5f9a6a"), width=2)
            p.path(poly([(x + 90, y + 42), (x + 100, y + 30), (x + 110, y + 41)]), WHITE, line=False)
            p.rect(x, y + 70, w, 20, "#2f7fc1", line=False)
            p.stroke("M%s,%sh18 M%s,%sh24 M%s,%sh14" % (f(x + 30), f(y + 78), f(x + 90), f(y + 84), f(x + 140), f(y + 76)), WHITE, 2, .7)
            p.path(smooth([(x - 4, y + 92), (x + 80, y + 86), (x + w + 4, y + 94), (x + w + 4, y + h), (x - 4, y + h)]), "#f0d79a", line=outline("#f0d79a"), width=2)
            p.stroke("M%s,%s q%s,%s %s,%s" % (f(x + 42), f(y + 104), f(6), f(-30), f(-2), f(-50)), "#8a5530", 4)
            for a in (-60, -20, 20, 160, 200):
                p.leaf((x + 40, y + 54), (x + 40 + 26 * math.cos(math.radians(a)), y + 54 + 16 * math.sin(math.radians(a)) + 8), 10, "#3f8a4a", width=1.6)
        p.rect(x + 8, y + 8, w - 16, h - 16, "none", line="#b6bcc4", width=1.4)


@A(O, "postage-stamp", "Postage stamp", word="stamp")
def postage_stamp(p):
    p.shadow(128, 160, y=222, h=8)
    with rot(p, 128, 128, -6):
        d = perf_d(56, 28, 144, 184, 4.2, 12)
        p.path(d, "#fffdf6", line="#b9b2a2", width=1.8)
        inner = rect_d(70, 42, 116, 156)
        with p.clip(inner):
            p.rect(70, 42, 116, 156, "#f3cf9a", line=False)
            p.circle(150, 82, 16, "#f6a43c", line=False)
            p.rect(70, 146, 116, 60, "#3a7bbf", line=False)
            p.stroke("M78,160 h24 M120,170 h30 M86,182 h20", WHITE, 2, .6)
            p.path(poly([(92, 146), (166, 146), (156, 160), (100, 160)]), "#8a4a2a", line=outline("#8a4a2a"), width=2)
            p.stroke("M128,146 V66", "#5a3a22", 3)
            p.path(poly([(130, 70), (130, 140), (162, 140)]), WHITE, line="#9aa0a8", width=1.6)
            p.path(poly([(126, 76), (126, 140), (100, 140)]), "#f4efe4", line="#9aa0a8", width=1.6)
            p.path(poly([(128, 64), (142, 68), (128, 72)]), "#d6413a", line=False)
        p.rect(70, 42, 116, 156, "none", line="#7d6a4a", width=2)
        # a postmark across the corner
        pm = "#3a3f4a"
        p.circle(186, 60, 24, "none", line=pm, width=2.4, opacity=.65)
        p.stroke(" ".join(smooth([(138 + k * 0, 104 + k * 9), (160, 98 + k * 9), (182, 106 + k * 9), (204, 98 + k * 9), (232, 106 + k * 9)], closed=False) for k in range(4)), pm, 2.2, .6)


@A(O, "calendar", "Calendar", word="-")
def calendar(p):
    p.circle(128, 10, 4, "#8d969f", width=1.6)
    p.stroke("M128,10 L96,30 M128,10 L160,30", "#5a5f66", 2)
    p.rect(44, 28, 172, 206, PAPER_D, r=2)
    p.rect(40, 24, 172, 206, WHITE, r=2)
    pic = rect_d(40, 24, 172, 94)
    with p.clip(pic):
        p.rect(40, 24, 172, 94, "#9fd6f0", line=False)
        p.path(poly([(30, 118), (84, 50), (118, 86), (150, 44), (230, 118)]), "#6e8fb0", line=outline("#6e8fb0"), width=2)
        p.path(poly([(72, 65), (84, 50), (96, 64), (88, 60)]), WHITE, line=False)
        p.path(poly([(140, 58), (150, 44), (162, 58), (152, 54)]), WHITE, line=False)
        p.path(smooth([(30, 104), (90, 96), (160, 104), (230, 98), (230, 130), (30, 130)]), "#6fb05a", line=outline("#6fb05a"), width=2)
    p.path(pic, "none", line="#7d848c", width=2)
    p.rect(52, 124, 148, 14, "#d6413a", r=2, width=2)
    gx, gy, cw, chh = 52, 144, 148 / 7, 16
    parts = []
    for r in range(6): parts.append("M%s,%sh148" % (f(gx), f(gy + r * chh)))
    for c in range(8): parts.append("M%s,%sv%s" % (f(gx + c * cw), f(gy), f(5 * chh)))
    p.stroke(" ".join(parts), "#b6bcc4", 1.4)
    dots = []
    for r in range(5):
        for c in range(7):
            if r * 7 + c < 2 or r * 7 + c > 32: continue
            dots.append((gx + c * cw + 5, gy + r * chh + 5))
    p.stroke(dots_d(dots), "#8d939b", 3)
    for k in range(2, 12):
        r, c = divmod(k, 7)
        x, y = gx + c * cw, gy + r * chh
        p.stroke("M%s,%s l%s,%s M%s,%s l%s,%s" % (f(x + 4), f(y + 3), f(cw - 8), f(chh - 6), f(x + cw - 4), f(y + 3), f(8 - cw), f(chh - 6)), "#9aa0a8", 1.6)
    r, c = divmod(19, 7)
    p.oval(gx + c * cw + cw / 2, gy + r * chh + chh / 2, cw * .62, chh * .62, "none", line="#d6413a", width=2.4)
    for i in range(9):
        x = 52 + i * 18.5
        p.stroke("M%s,%s v14" % (f(x), f(18)), "#5a5f66", 3)


@A(O, "desk-calculator", "Calculator", word="calculator")
def desk_calculator(p):
    p.shadow(128, 180, h=10)
    body = "#3b4048"
    p.rect(56, 26, 150, 206, shade(body, -.3), r=16)
    d = p.rect(50, 20, 150, 206, body, r=16)
    p.sheen(d, 56, 64, WHITE, .12)
    p.rect(64, 34, 122, 46, "#23272d", r=6, width=2)
    lcd = p.rect(72, 42, 106, 30, "#b8c9a4", r=3, width=1.8)
    p.path(poly([(80, 42), (96, 42), (84, 72), (72, 72)]), WHITE, line=False, opacity=.25)
    p.rect(140, 88, 46, 10, "#6a4a2a", r=2, width=1.6)
    p.stroke("M152,88 v10 M164,88 v10 M176,88 v10", "#3a2a1c", 1.2)
    kw, kh, gx, gy = 22, 18, 64, 108
    sh_, hl_, keys_ = [], [], []
    for r in range(5):
        for c in range(4):
            x, y = gx + c * (kw + 10), gy + r * (kh + 6)
            col = "#e8873a" if c == 3 else "#9aa2ab" if r == 0 else "#e6e9ee"
            if r == 4 and c == 3: col = "#d6413a"
            sh_.append(rect_d(x, y + 2, kw, kh, 4)); hl_.append("M%s,%sh8" % (f(x + 5), f(y + 5)))
            keys_.append((x, y, col))
    p.path(" ".join(sh_), "#1c1f24", line=False)
    for x, y, col in keys_:
        p.rect(x, y, kw, kh, col, r=4, width=1.8)
    p.stroke("".join(hl_), WHITE, 1.6, .6)


@A(O, "blackboard", "Blackboard", word="blackboard")
def blackboard(p):
    w = WOOD
    p.stroke("M128,16 L128,30", w, 1)
    rod(p, (128, 18), (166, 228), 9, shade(w, -.25))
    rod(p, (122, 12), (44, 230), 11, w)
    rod(p, (134, 12), (212, 230), 11, w)
    p.circle(128, 14, 7, shade(w, -.1))
    p.rect(22, 34, 212, 140, shade(w, -.05), r=4)
    bd = p.rect(30, 42, 196, 124, "#2f4a3e")
    with p.clip(bd):
        p.path(oval_d(150, 90, 70, 18, -12), "#3a5a4c", line=False, opacity=.6)
    ch = "#f2f2ec"
    p.stroke(poly([(50, 120), (80, 62), (110, 120)]), ch, 2.6, .9)
    p.circle(152, 94, 26, "none", line=ch, width=2.6, opacity=.9)
    p.stroke("M152,94 L176,86", ch, 2.2, .9)
    text_lines(p, 46, 210, 142, 2, 12, ch, 2.4, seed=9, hand=True, last=.55, opacity=.85)
    p.rect(22, 172, 212, 10, shade(w, -.15), r=2)
    with placed(p, 72, 168, 90, 24):
        p.rect(-4, 0, 8, 24, WHITE, r=3, width=1.8)
    p.rect(150, 160, 36, 12, "#3a3f47", r=2, width=2)
    p.rect(150, 156, 36, 6, "#d9a233", r=2, width=2)


def chalk_stick(p, cx, cy, ang, L, w, col):
    with rot(p, cx, cy, ang):
        d = p.path(smooth([(cx - L / 2, cy - w / 2, 0), (cx + L / 2, cy - w / 2, 0), (cx + L / 2, cy + w / 2, 0), (cx - L / 2, cy + w / 2, 0), (cx - L / 2 - w * .2, cy)], t=.5), col)
        with p.clip(d):
            p.rect(cx - L, cy + w * .15, 2 * L, w, shade(col, -.1), line=False)
            p.rect(cx - L, cy - w * .32, 2 * L, w * .16, WHITE, line=False, opacity=.55)
        p.path(d, "none", line=outline(col) if col != WHITE else "#a9a49a")
        p.oval(cx + L / 2, cy, w * .22, w / 2, shade(col, .35), line=outline(col) if col != WHITE else "#a9a49a", width=2)


@A(O, "chalk", "Chalk", word="chalk")
def chalk(p):
    p.shadow(128, 210, y=214, h=12)
    chalk_stick(p, 120, 196, -8, 150, 26, "#f7f5ee")
    chalk_stick(p, 116, 166, 12, 140, 26, "#f6d57a")
    chalk_stick(p, 136, 138, -18, 130, 26, "#f2a8b8")
    chalk_stick(p, 126, 104, 6, 120, 26, "#a6d4ef")
    speckle(p, rect_d(40, 206, 180, 24), (40, 210, 220, 228), 30, 2.2, "#e9e6dc", seed=4)


@A(O, "slate", "Writing slate", word="-")
def slate(p):
    p.shadow(128, 190, h=10)
    w = "#c9955a"
    p.stroke(smooth([(128, 32), (170, 14), (206, 30), (214, 64)], closed=False), "#d8c8a0", 2.6)
    p.rect(56, 22, 144, 206, w, r=6)
    p.circle(128, 30, 4, shade(w, -.5), line=False)
    sd = p.rect(70, 40, 116, 172, "#47525e", r=2, width=2.2)
    with p.clip(sd):
        p.stroke(" ".join("M70,%sh116" % f(64 + k * 18) for k in range(8)), "#6d7884", 1.2, .7)
        p.stroke(" ".join("M%s,40v172" % f(82 + k * 23) for k in range(5)), "#6d7884", 1.2, .5)
    text_lines(p, 80, 176, 60, 4, 18, "#d9dde2", 2.4, seed=12, hand=True, last=.6)
    grain(p, rect_d(56, 22, 144, 18), 56, 22, 200, 40, shade(w, -.2), n=1)
    # sponge on its string
    p.path(smooth([(198, 64), (226, 62), (236, 80), (228, 100), (200, 100), (192, 82)]), "#f2cf4a")
    speckle(p, smooth([(198, 64), (226, 62), (236, 80), (228, 100), (200, 100), (192, 82)]), (190, 60, 238, 102), 14, 2.2, shade("#f2cf4a", -.25), seed=3)
    # slate pencil
    with placed(p, 130, 218, 104, 150):
        p.path(poly([(-4, 0), (4, 0), (5, 150), (-5, 150)]), "#8d939b", width=2.2)
        p.path(poly([(-5, 40), (5, 40), (5, 150), (-5, 150)]), "#e9d8a8", width=2.2)
        p.stroke("M-5,52 l10,8 M-5,70 l10,8 M-5,88 l10,8 M-5,106 l10,8 M-5,124 l10,8", "#b39a62", 1.4)


@A(O, "whiteboard", "Whiteboard", word="-")
def whiteboard(p):
    al = "#b9c1ca"
    for x in (48, 208):
        p.rect(x - 4, 40, 8, 172, al, r=2)
        p.rect(x - 26, 208, 52, 8, al, r=3)
        for dx in (-20, 20):
            p.circle(x + dx, 224, 6, "#3a3f47")
    p.rect(24, 26, 208, 132, al, r=4)
    bd = p.rect(30, 32, 196, 120, "#fbfcfd", line="#a9b1ba", width=1.8)
    p.path(poly([(150, 32), (176, 32), (120, 152), (94, 152)]), "#e8eef4", line=False, opacity=.8)
    p.stroke("M48,138 V58 M48,138 H136", "#3a3f47", 2.2)
    for i, h in enumerate((30, 52, 40, 66)):
        p.rect(58 + i * 18, 136 - h, 12, h, "none", line="#2f6db5", width=2.6)
    p.stroke(smooth([(150, 120), (170, 96), (190, 104), (208, 62)], closed=False), "#d6413a", 2.6)
    p.stroke("M200,62 L208,62 L208,72", "#d6413a", 2.6)
    text_lines(p, 150, 214, 132, 2, 9, "#3a3f47", 2, seed=5, last=.6)
    p.rect(40, 156, 176, 8, al, r=2, width=2)
    for x, c in ((70, "#d6413a"), (98, "#2f6db5"), (126, "#2b2e33")):
        p.rect(x, 148, 24, 8, WHITE, r=3, width=1.6)
        p.rect(x + 20, 148, 10, 8, c, r=3, width=1.6)
    p.rect(176, 150, 26, 7, "#3a3f47", r=2, width=1.6)


@A(O, "school-bag", "Schoolbag", word="schoolbag")
def school_bag(p):
    p.shadow(128, 200, h=12)
    red, nav = "#d8433a", "#2c4a7a"
    p.rect(40, 70, 18, 120, shade(nav, -.2), r=8)
    p.rect(198, 70, 18, 120, shade(nav, -.2), r=8)
    p.path(smooth([(100, 46), (104, 22), (152, 22), (156, 46)], closed=False), "none", line=outline(nav), width=11)
    p.path(smooth([(100, 46), (104, 22), (152, 22), (156, 46)], closed=False), "none", line=nav, width=7)
    x, y, w, h, dx, dy = 50, 46, 150, 180, 18, 14
    soft_box(p, x, y, w, h, dx, dy, red, r=18)
    p.rect(x + 14, y + 140, w - 28, 30, shade(red, -.15), r=8, width=2.2)
    dashed(p, "M%s,%sh%s" % (f(x + 20), f(y + 146), f(w - 40)), shade(red, .5), 1.6, "4 3")
    flap = smooth([(x + 4, y + 4, 0), (x + w - 4, y + 4, 0), (x + w - 2, y + 112), (x + w - 22, y + 130), (x + 22, y + 130), (x + 2, y + 112)], t=.6)
    p.path(flap, nav)
    dashed(p, smooth([(x + 10, y + 10, 0), (x + w - 10, y + 10, 0), (x + w - 9, y + 108), (x + w - 26, y + 122), (x + 26, y + 122), (x + 9, y + 108)], t=.6), shade(nav, .5), 1.6, "4 3")
    p.rect(x + 18, y + 34, w - 36, 12, "#e6e6e0", r=3, width=2)
    p.rect(x + 18, y + 34, w - 36, 12, "#f2d23a", r=3, line=False, opacity=.6)
    for sx in (x + 40, x + w - 40):
        p.rect(sx - 8, y + 56, 16, 98, shade(nav, -.25), r=3, width=2)
        p.rect(sx - 12, y + 116, 24, 22, "#c3cad1", r=4, width=2.2)
        p.rect(sx - 6, y + 122, 12, 10, shade(nav, -.25), r=2, line=False)



# ---- science and navigation ---------------------------------------------------------------------------------------------
LAND = [  # rough continents on a 100-radius ball centred at (0, 0) (Africa, Europe, Arabia, a bit of the Americas)
    ("#7fbf5a", [(-20, -30), (0, -34), (30, -30), (36, -22), (50, -4), (40, -2), (34, 20), (26, 50), (18, 58), (12, 40), (6, 8), (-6, 4), (-24, 2), (-32, -12)]),
    ("#9cc87a", [(-26, -40), (-24, -50), (-12, -54), (-6, -66), (8, -76), (24, -72), (44, -66), (46, -52), (30, -44), (16, -46), (8, -38), (-2, -44), (-12, -38)]),
    ("#e5c86a", [(38, -30), (52, -32), (64, -16), (56, -6), (46, -12)]),
    ("#7fbf5a", [(40, 34), (45, 26), (47, 38), (42, 48)]),
    ("#7fbf5a", [(-96, -30), (-78, -40), (-62, -30), (-64, -8), (-58, 16), (-66, 44), (-78, 58), (-92, 40), (-100, 10)]),
]


def ball(p, cx, cy, R, sea="#4a8fd0", tilt=0):
    d = p.circle(cx, cy, R, sea) or oval_d(cx, cy, R, R)
    with p.clip(oval_d(cx, cy, R, R)):
        with p.group("translate(%s,%s) rotate(%s) scale(%s)" % (f(cx), f(cy), f(tilt), f(R / 100))):
            for col, pts in LAND:
                p.shape(pts, col, line=outline(col), width=2.4 * 100 / R, t=.8)
            p.stroke(" ".join(arc_d(0, 0, 100 * math.cos(math.radians(a)), 100 * math.cos(math.radians(a)) * 0 + 6, 0, 180) if False else
                              "M%s,%s H%s" % (f(-100 * math.cos(math.radians(a))), f(100 * math.sin(math.radians(a))), f(100 * math.cos(math.radians(a))))
                              for a in (-60, -30, 0, 30, 60)), WHITE, 1.3 * 100 / R, .35)
            p.stroke(" ".join(arc_d(0, 0, k, 100, -90, 90) + " " + arc_d(0, 0, k, 100, 90, 270) for k in (40, 80)), WHITE, 1.3 * 100 / R, .35)
        p.path(oval_d(cx + R * .55, cy + R * .2, R * .7, R * 1.1), "#000", line=False, opacity=.12)
        p.oval(cx - R * .45, cy - R * .5, R * .22, R * .12, WHITE, rot=-40, line=False, opacity=.5)
    p.circle(cx, cy, R, "none", line=outline(sea))


@A(O, "globe", "Globe", "items/tools/globe", "globe")
def globe(p):
    p.shadow(128, 150, h=10)
    w = "#7b4b2c"
    p.path(lathe_d([(208, 18), (214, 46), (222, 60), (228, 60)], cx=128, tilt=.25), w)
    p.oval(128, 208, 18, 4.5, shade(w, .2), width=2)
    rod(p, (128, 208), (128, 186), 14, w)
    cx, cy, R = 128, 102, 74
    t = math.radians(23.5)
    ux, uy = math.sin(t), -math.cos(t)
    ball(p, cx, cy, R, tilt=23.5)
    # the brass half meridian round the left side, pinned at the poles
    Rm = R + 8
    a0 = math.degrees(math.atan2(uy, ux))
    p.tube(arc_d(cx, cy, Rm, Rm, a0, a0 - 180, n=18), BRASS, 7, width=2.4)
    ny = (cx + ux * Rm, cy + uy * Rm); sy = (cx - ux * Rm, cy - uy * Rm)
    p.tube("M%s,%s L%s,%s" % (f(ny[0]), f(ny[1]), f(cx + ux * (R - 4)), f(cy + uy * (R - 4))), BRASS, 4, width=2)
    p.tube("M%s,%s L%s,%s" % (f(sy[0]), f(sy[1]), f(cx - ux * (R - 4)), f(cy - uy * (R - 4))), BRASS, 4, width=2)
    p.circle(*ny, 4.5, BRASS, width=2)
    p.tube("M%s,%s Q%s,%s 128,190" % (f(sy[0]), f(sy[1]), f(sy[0] + 2), f(186)), BRASS, 7, width=2.4)
    p.circle(*sy, 5, BRASS, width=2)


@A(O, "map-roll", "Wall map", word="map")
def map_roll(p):
    p.circle(128, 10, 4, "#8d969f", width=1.6)
    p.stroke("M128,10 L40,38 M128,10 L216,38", "#7a5a3a", 2.2)
    x, y, w, h = 36, 38, 184, 178
    p.rect(x, y, w, h, "#f3e8c8")
    m = rect_d(x + 8, y + 8, w - 16, h - 16)
    with p.clip(m):
        p.rect(x, y, w, h, "#a9d6ea", line=False)
        land = [("#9cc87a", [(52, 70), (90, 58), (104, 80), (92, 108), (100, 140), (84, 176), (66, 150), (60, 112)]),
                ("#e8cf8a", [(124, 64), (176, 56), (206, 76), (198, 110), (170, 116), (150, 100), (128, 96)]),
                ("#e3a76a", [(138, 120), (168, 122), (176, 160), (156, 192), (134, 168)]),
                ("#c8b6e0", [(186, 150), (206, 146), (214, 172), (196, 180)])]
        for col, pts in land:
            p.shape(pts, col, line=outline(col), width=2, t=.8)
        p.stroke(" ".join("M%s,%sv%s" % (f(x + 8 + k * 28), f(y), f(h)) for k in range(1, 7)) + " " +
                 " ".join("M%s,%sh%s" % (f(x), f(y + 8 + k * 28), f(w)) for k in range(1, 6)), "#5a7a9a", 1, .45)
    p.path(m, "none", line="#7a6a4a", width=1.6)
    for yy in (38, 216):
        rod(p, (28, yy), (228, yy), 12, WOOD)
        p.circle(24, yy, 8, WOOD_D)
        p.circle(232, yy, 8, WOOD_D)


@A(O, "microscope", "Microscope", word="microscope")
def microscope(p):
    p.shadow(130, 196, h=12)
    bk, ch = "#2e3238", "#c9cfd6"
    base = smooth([(52, 228, 0), (60, 204), (96, 196), (196, 196), (210, 204), (216, 228, 0)], t=.6)
    p.path(base, bk)
    p.sheen(base, 64, 74, "#ffffff", .2)
    # the C-shaped arm from the base up to the head
    arm = "M182,204 C204,178 206,120 190,92 C178,70 160,58 140,56"
    p.tube(arm, bk, 30)
    p.stroke("M196,170 C204,140 202,112 190,92", "#ffffff", 3, .18)
    # the light under the stage and the condenser
    p.oval(112, 196, 18, 5, "#f6e7a0", line=shade("#f6e7a0", -.5), width=2)
    p.stroke("M112,192 V160", "#fff6c0", 8, .5)
    p.rect(104, 150, 16, 14, ch, r=2, width=2)
    # the wide stage with its two clips and a slide
    p.path(poly([(42, 146), (186, 146), (198, 136), (54, 136)]), shade(bk, .25))
    p.rect(42, 146, 144, 9, bk, width=2.4)
    p.rect(88, 137, 50, 5, "#dfe9f0", width=1.4)
    p.tube("M60,141 L86,138 M164,141 L140,138", ch, 3.4, width=1.6)
    p.circle(60, 141, 3, ch, width=1.4)
    p.circle(164, 141, 3, ch, width=1.4)
    # the head, the tube on top, the eyepiece
    p.path(capsule_d((118, 44), (96, 22), 26, 22), bk)
    p.path(capsule_d((96, 22), (89, 12), 20, 20), ch)
    p.sheen(capsule_d((118, 44), (96, 22), 26, 22), 104, 110, "#ffffff", .25, slant=-40)
    head = p.path(rect_d(96, 40, 66, 34, (10, 14, 6, 6)), bk)
    p.sheen(head, 104, 112, "#ffffff", .2)
    # the round turret with three objectives
    p.path(lathe_d([(76, 30), (88, 24)], cx=124, tilt=.3), ch)
    for x, L, wd in ((104, 24, 12), (124, 36, 14), (144, 20, 12)):
        o = p.rect(x - wd / 2, 86, wd, L, ch, r=(0, 0, 3, 3), width=2.2)
        p.rect(x - wd / 2, 86 + L * .45, wd, 3, "#d6413a" if x == 124 else "#3f6fc0", line=False)
    # the focus knobs on the arm
    p.circle(196, 132, 17, ch)
    hatch(p, oval_d(196, 132, 17, 17), [(178 + k * 4, 112, 178 + k * 4, 152) for k in range(10)], "#8d969f", 1.4)
    p.circle(196, 132, 8, "#8d969f", width=2)


@A(O, "telescope", "Telescope", word="telescope")
def telescope(p):
    p.shadow(128, 200, h=10)
    lg = "#8c6a48"
    for a, b, k in (((124, 134), (166, 226), -.2), ((116, 132), (48, 228), 0), ((128, 132), (132, 232), .05)):
        rod(p, a, b, 9, shade(lg, k))
    p.rect(112, 120, 28, 16, "#3a3f47", r=3)
    p.rect(120, 106, 12, 18, "#3a3f47", r=2)
    with rot(p, 126, 100, -30):
        wt = "#f1f2f4"
        p.path(rect_d(24, 92, 30, 16, 3), "#5a5f66")
        p.path(rect_d(32, 74, 12, 22, 2), "#3a3f47")
        p.path(rect_d(28, 66, 20, 10, 3), "#2b2e33")
        body = p.path(rect_d(48, 86, 150, 28, 4), wt)
        p.sheen(body, 0, 256, WHITE, 0)
        with p.clip(body):
            p.rect(40, 104, 170, 12, shade(wt, -.12), line=False)
        p.rect(110, 82, 14, 36, "#3a3f47", r=3)
        p.path(rect_d(192, 80, 50, 40, 4), "#2b2e33")
        p.rect(192, 84, 6, 32, shade("#2b2e33", .25), line=False)
        p.path(rect_d(80, 70, 50, 10, 3), "#5a5f66")
        p.rect(92, 78, 6, 9, "#3a3f47", line=False)
        p.rect(116, 78, 6, 9, "#3a3f47", line=False)


@A(O, "test-tube", "Test tube", word="test tube")
def test_tube(p):
    p.shadow(128, 220, h=12)
    w = WOOD
    p.box(24, 206, 196, 20, 18, 14, w)
    p.rect(28, 112, 14, 96, shade(w, -.05))
    p.rect(206, 112, 14, 96, shade(w, -.05))
    cols = ["#d6413a", "#3f9a52", "#3f6fc0", "#f2c230", "#9a5fc0"]
    levels = [150, 132, 168, 120, 160]
    xs = [64, 96, 128, 160, 192]
    tubes = []
    for i, x in enumerate(xs):
        d = rect_d(x - 11, 34 + (i % 2) * 10, 22, 176 - (i % 2) * 10, (2, 2, 11, 11))
        tubes.append(d)
    def draw_tube(i, x, liquid=True):
        d = tubes[i]
        p.path(d, "#eaf4f8", line="#7f9fb0", width=2.4)
        if liquid:
            with p.clip(d):
                p.rect(x - 12, levels[i], 24, 200, cols[i], line=False)
                p.rect(x - 12, levels[i], 24, 4, shade(cols[i], .35), line=False)
            p.path(d, "none", line="#7f9fb0", width=2.4)
        p.rect(x - 7, 46, 4, 150, WHITE, line=False, opacity=.7)
        p.rect(x - 13, 32 + (i % 2) * 10, 26, 6, "#eaf4f8", r=3, line="#7f9fb0", width=2)
    for i, x in enumerate(xs): draw_tube(i, x)
    top = (24, 120, 196, 14, 18, 12)
    fd, td, sd = p.box(*top[:4], top[4], top[5], w)
    for x in xs:
        p.oval(x + 9, 114, 13, 4, shade(w, -.45), line=False)
    clip = rect_d(0, 0, 256, 114)
    with p.clip(clip):
        for i, x in enumerate(xs): draw_tube(i, x, False)


@A(O, "flask", "Laboratory flask", word="flask")
def flask(p):
    p.shadow(128, 200, h=12)
    prof = [(28, 20), (34, 16), (88, 16), (100, 22), (200, 84), (214, 88), (226, 84)]
    d = lathe_d(prof, 128, .22)
    p.path(d, "#e3f1f6", line="#6f93a6")
    liq = "#4fbf6a"
    with p.clip(d):
        p.rect(20, 160, 216, 80, liq, line=False)
        p.oval(128, 160, r_at(prof, 160), r_at(prof, 160) * .22, shade(liq, .3), line=shade(liq, -.3), width=1.8)
        p.path(band_d(prof, 128, .45, 1.3, .22), "#000", line=False, opacity=.07)
        p.path(band_d(prof, 128, -.72, -.55, .22), WHITE, line=False, opacity=.7)
        for x, y, r in ((110, 196, 5), (146, 186, 4), (128, 206, 3), (160, 204, 5), (96, 176, 3)):
            p.circle(x, y, r, shade(liq, .45), line=shade(liq, -.2), width=1.2)
    p.path(d, "none", line="#6f93a6")
    p.oval(128, 28, 20, 4.4, "#cfe3ec", line="#6f93a6", width=2.4)
    for k, y in enumerate((120, 140, 160, 180)):
        p.stroke("M%s,%sh%s" % (f(128 + r_at(prof, y) - 16 - k * 2), f(y), f(-(14 if k % 2 == 0 else 8))), "#6f93a6", 2)


@A(O, "funnel", "Funnel", word="funnel")
def funnel(p):
    p.shadow(128, 70, h=6)
    prof = [(44, 88), (130, 16), (140, 12), (200, 8)]
    st = "#c3cad1"
    p.tube(smooth([(196, 62), (226, 66), (226, 94), (200, 102)], closed=False), st, 6, width=2.4)
    v = vessel(p, prof, st, cx=128, tilt=.26, inside=shade(st, -.3))
    p.path(smooth([(122, 200, 0), (134, 200, 0), (136, 202)], closed=False), "none", line=False)
    p.path(smooth([(128, 206), (133, 216), (128, 222), (123, 216)]), "#8fc8e8", line="#3f7fae", width=1.8)
    p.oval(128, 44, 88, 23, "none", line=outline(st), width=3)
    p.oval(128, 44, 84, 20, "none", line=shade(st, .35), width=2)


@A(O, "prism", "Prism", word="prism")
def prism(p):
    p.shadow(122, 170, h=10)
    beam = "#fffbe8"
    cols = ["#e03c36", "#f08a24", "#f2d230", "#46b04a", "#3f7fd0", "#7a4fb8"]
    ft = [(118, 50), (58, 222), (178, 222)]
    dx, dy = 28, -18
    gl = "#d9eef6"
    # the white beam meets the left face and bends there
    p.path(poly([(8, 170), (10, 181), (86, 152), (84, 141)]), beam, line="#b9ae84", width=1.8)
    side = poly([ft[0], (ft[0][0] + dx, ft[0][1] + dy), (ft[2][0] + dx, ft[2][1] + dy), ft[2]])
    p.path(side, shade(gl, -.08), line="#7f9fb0")
    fd = p.poly(ft, gl, line="#7f9fb0")
    with p.clip(fd):
        p.path(poly([(84, 141), (86, 152), (156, 154), (154, 143)]), beam, line=False, opacity=.75)
        p.path(poly([(104, 86), (112, 74), (82, 168), (74, 178)]), "#ffffff", line=False, opacity=.6)
    with p.clip(side):
        p.path(poly([(154, 143), (156, 154), (170, 146), (168, 136)]), beam, line=False, opacity=.6)
    p.path(fd, "none", line="#7f9fb0")
    # the fan of colours spreading from the exit face
    o = (168, 141)
    for i, c in enumerate(cols):
        ya, yb = 132 + i * 15, 132 + (i + 1) * 15
        band = poly([(o[0], o[1] + i * 1.8), (246, ya), (246, yb), (o[0], o[1] + (i + 1) * 1.8)])
        p.path(band, c, line=False)
        p.path(poly([(226, ya + (yb - ya) * 0), (246, ya), (246, yb), (226, yb - 2)]), "#f4f1ea", line=False, opacity=.5)


@A(O, "magnet", "Horseshoe magnet", word="magnet")
def magnet(p):
    p.shadow(128, 190, h=10)
    with rot(p, 128, 128, -18):
        cx, cy, R, r = 128, 104, 74, 34
        d = ("M%s,206 L%s,%s A%s,%s 0 0 1 %s,%s L%s,206 L%s,206 L%s,%s A%s,%s 0 0 0 %s,%s L%s,206 Z" %
             (f(cx - R), f(cx - R), f(cy), f(R), f(R), f(cx + R), f(cy), f(cx + R), f(cx + r), f(cx + r), f(cy), f(r), f(r), f(cx - r), f(cy), f(cx - r)))
        p.path(d, "#d7dde3")
        with p.clip(d):
            p.rect(0, 0, 256, 170, "#d8342e", line=False)
            p.rect(0, 166, 256, 5, shade("#d8342e", -.35), line=False)
            p.path(oval_d(cx, cy, R - 10, R - 10) + " " + oval_d(cx, cy, R - 18, R - 18), WHITE, line=False, opacity=.3)
            p.rect(cx - R, 0, 12, 260, WHITE, line=False, opacity=.25)
            p.rect(cx + r, 0, 10, 260, "#000", line=False, opacity=.12)
        p.path(d, "none", line=outline("#d8342e"))
        for x in (cx - R, cx + r):
            p.stroke("M%s,170 h%s" % (f(x), f(R - r)), outline("#d8342e"), 2.4)
    with p.group("translate(200,170) rotate(-14) scale(.32)"):
        p.tube(gem_d(), "#cfd5dc", 12, width=4.5)


@A(O, "bunsen-burner", "Bunsen burner", word="-")
def bunsen_burner(p):
    p.shadow(128, 150, h=10)
    st, base = "#c9cfd6", "#4a5058"
    p.tube(smooth([(108, 200), (60, 196), (30, 214), (18, 232)], closed=False), "#e3823c", 9, width=2.4)
    p.path(lathe_d([(198, 30), (206, 54), (226, 60), (228, 60)], 128, .25), base)
    p.oval(128, 198, 30, 7.5, shade(base, .25))
    p.rect(98, 190, 24, 12, st, r=2)
    v = vessel(p, [(80, 13), (198, 13)], st, cx=128, open_=False)
    vessel(p, [(166, 17), (188, 17)], "#a9b1ba", cx=128, open_=False)
    p.rect(122, 172, 8, 10, "#3a3f47", r=2, line=False)
    p.oval(128, 80, 13, 4, "#5a5f66")
    # the flame: outer pale cone, inner blue cone
    p.path(smooth([(115, 80, 0), (110, 52), (118, 26), (128, 6, 0), (138, 26), (146, 52), (141, 80, 0)], t=.8), "#9fc8f4", line="#4a82c8", width=2)
    p.path(smooth([(119, 80, 0), (118, 60), (128, 34, 0), (138, 60), (137, 80, 0)], t=.8), "#3f6fd8", line=False)
    p.path(smooth([(123, 80, 0), (124, 68), (128, 56, 0), (132, 68), (133, 80, 0)], t=.8), "#7fe0f0", line=False)


@A(O, "astrolabe", "Astrolabe", word="-")
def astrolabe(p):
    br = "#d2a447"
    cx, cy, R = 128, 140, 88
    p.circle(128, 20, 10, "none", line=outline(br), width=7)
    p.circle(128, 20, 10, "none", line=br, width=4)
    p.path(smooth([(104, 64, 0), (108, 46), (120, 38), (128, 28), (136, 38), (148, 46), (152, 64, 0)], t=.8), br)
    p.circle(128, 46, 5, shade(br, -.45), line=False)
    p.circle(cx, cy, R, br)
    p.circle(cx, cy, R - 12, shade(br, .15), line=shade(br, -.35), width=1.6)
    parts = []
    for i in range(72):
        a = math.radians(i * 5)
        L = 8 if i % 6 == 0 else 4
        parts.append("M%s,%s L%s,%s" % (f(cx + (R - 2) * math.cos(a)), f(cy + (R - 2) * math.sin(a)), f(cx + (R - 2 - L) * math.cos(a)), f(cy + (R - 2 - L) * math.sin(a))))
    p.stroke(" ".join(parts), shade(br, -.45), 1.3)
    eng = shade(br, -.3)
    for k in range(5):
        rr = 18 + k * 11
        p.circle(cx, cy - 20 + k * 3, rr, "none", line=eng, width=1.1, opacity=.7)
    p.stroke("M%s,%s H%s M%s,%s V%s" % (f(cx - R + 12), f(cy), f(cx + R - 12), f(cx), f(cy - R + 12), f(cy + R - 12)), eng, 1.2, .7)
    # the rete: an off-centre ecliptic ring and star pointers, dark openwork
    rt = "#8a6420"
    p.circle(cx, cy - 22, 46, "none", line=outline(rt), width=7)
    p.circle(cx, cy - 22, 46, "none", line=rt, width=4.5)
    p.circle(cx, cy, 70, "none", line=outline(rt), width=6)
    p.circle(cx, cy, 70, "none", line=rt, width=3.5)
    for a, L in ((20, 18), (70, 22), (130, 16), (200, 20), (250, 16), (310, 20)):
        ar = math.radians(a)
        x0, y0 = cx + 66 * math.cos(ar), cy + 66 * math.sin(ar)
        x1, y1 = cx + (66 - L) * math.cos(ar + .22), cy + (66 - L) * math.sin(ar + .22)
        p.leaf((x0, y0), (x1, y1), 7, rt, width=1.6)
    # the rule
    with rot(p, cx, cy, -32):
        p.path(poly([(cx - R + 6, cy), (cx - R + 22, cy - 6), (cx + R - 22, cy - 6), (cx + R - 6, cy), (cx + R - 22, cy + 6), (cx - R + 22, cy + 6)]), shade(br, .1))
    p.circle(cx, cy, 7, shade(br, .2))
    p.circle(cx, cy, 2.5, shade(br, -.5), line=False)


@A(O, "sextant", "Sextant", word="-")
def sextant(p):
    p.shadow(128, 200, h=10)
    br, bk = "#c99a3e", "#2e3238"
    ax, ay, R = 128, 30, 190
    pt = lambda a, r=R: (ax + r * math.cos(math.radians(a)), ay + r * math.sin(math.radians(a)))
    # the arc (limb)
    limb = smooth([(*pt(58), 0)] + [pt(a) for a in range(66, 120, 10)] + [(*pt(122), 0), (*pt(122, R - 22), 0)] + [pt(a, R - 22) for a in range(114, 60, -10)] + [(*pt(58, R - 22), 0)], t=.9)
    p.path(limb, br)
    parts = []
    for a10 in range(600, 1200, 15):
        a = a10 / 10
        L = 7 if a10 % 75 == 0 else 4
        x0, y0 = pt(a, R - 4); x1, y1 = pt(a, R - 4 - L)
        parts.append("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1)))
    p.stroke(" ".join(parts), shade(br, -.5), 1.2)
    # the wooden handle behind the frame
    p.path(rect_d(150, 96, 52, 16, 7), "#8a5530")
    p.tube("M150,104 L138,104 M196,104 L208,104", "#8a5530", 5, width=2)
    # the frame bars
    for a in (60, 120):
        p.tube("M%s,%s L%s,%s" % (f(ax), f(ay), *map(f, pt(a, R - 18))), br, 10, width=2.4)
    p.tube("M%s,%s L%s,%s" % (*map(f, pt(64, 96)), *map(f, pt(116, 96))), br, 8, width=2.4)
    for a in (70, 90, 110):
        x, y = pt(a, 140)
        p.circle(x, y, 13, "none", line=outline(br), width=8)
        p.circle(x, y, 13, "none", line=br, width=5)
    # the index arm and its drum, the mirrors, the telescope
    ia = 98
    p.tube("M%s,%s L%s,%s" % (f(ax), f(ay), *map(f, pt(ia, R - 6))), shade(br, .15), 8, width=2.4)
    x, y = pt(ia, R + 4)
    p.circle(x, y, 9, bk, width=2)
    p.rect(ax - 14, ay - 18, 28, 26, "#c8e2ec", r=2, line=bk, width=3)
    hx, hy = pt(120, 96)
    p.rect(hx - 6, hy - 22, 18, 30, "#c8e2ec", r=2, line=bk, width=3)
    p.path(capsule_d((hx + 22, hy - 8), (ax + 74, hy - 8), 14, 18), bk)
    p.sheen(capsule_d((hx + 22, hy - 8), (ax + 74, hy - 8), 14, 18), 0, 256, WHITE, 0)
    p.stroke("M%s,%s H%s" % (f(hx + 24), f(hy - 12), f(ax + 70)), WHITE, 2, .4)
    p.rect(ax + 4, hy, 14, pt(64, 96)[1] - hy + 4, br, r=2, width=2)


@A(O, "compass", "Compass", word="compass")
def compass(p):
    p.shadow(128, 170, h=10)
    br = BRASS
    cx, cy = 128, 136
    p.circle(128, 30, 12, "none", line=outline(br), width=8)
    p.circle(128, 30, 12, "none", line=br, width=5)
    p.rect(118, 40, 20, 16, br, r=4)
    p.circle(cx, cy, 86, br)
    p.circle(cx, cy, 76, shade(br, -.2), line=False)
    face = p.circle(cx, cy, 72, "#f6f1e2", line=shade(br, -.45), width=2)
    parts = []
    for i in range(72):
        a = math.radians(i * 5)
        L = 12 if i % 18 == 0 else 7 if i % 2 == 0 else 4
        parts.append("M%s,%s L%s,%s" % (f(cx + 68 * math.cos(a)), f(cy + 68 * math.sin(a)), f(cx + (68 - L) * math.cos(a)), f(cy + (68 - L) * math.sin(a))))
    p.stroke(" ".join(parts), "#3a3f47", 1.4)
    rose = []
    for i in range(8):
        a = math.radians(i * 45 - 90)
        L = 50 if i % 2 == 0 else 30
        rose.append((cx + L * math.cos(a), cy + L * math.sin(a)))
        b = math.radians(i * 45 - 90 + 22.5)
        rose.append((cx + 9 * math.cos(b), cy + 9 * math.sin(b)))
    p.poly(rose, "#d9d2bf", line="#9a917a", width=1.4)
    with rot(p, cx, cy, 18):
        p.poly([(cx, cy - 58), (cx + 9, cy), (cx - 9, cy)], "#d6413a", width=2)
        p.poly([(cx, cy + 58), (cx + 9, cy), (cx - 9, cy)], "#eef0f2", line="#5a5f66", width=2)
    p.circle(cx, cy, 5, br, width=1.6)
    with p.clip(oval_d(cx, cy, 72, 72)):
        p.path(poly([(40, 120), (90, 50), (110, 50), (60, 130)]), WHITE, line=False, opacity=.35)


# ---- money and trade ------------------------------------------------------------------------------------------------------
def head_d(cx, cy, s=1.0):
    """a laurelled head in profile facing right, for coins and notes"""
    P = [(-30, 44), (-26, 22), (-34, 4), (-34, -20), (-22, -40), (0, -46), (18, -38), (26, -22), (28, -10), (36, 2, 0), (28, 6), (30, 12),
         (26, 16), (28, 22), (20, 28), (12, 30), (10, 44, 0)]
    return smooth([(cx + x * s, cy + y * s, *r) for x, y, *r in P], t=.8)


@A(M, "coin", "Coin", word="coin")
def coin_pic(p):
    p.shadow(132, 180, h=10)
    face = coin(p, 122, 128, 96, GOLD, thick=12)
    rel = shade(GOLD, -.08)
    p.path(head_d(120, 124, 1.3), rel, line=shade(GOLD, -.4), width=2.2)
    with p.clip(head_d(120, 124, 1.3)):
        p.stroke(" ".join(smooth([(70 + k * 9, 70), (60 + k * 9, 110), (78 + k * 9, 150)], closed=False) for k in range(5)), shade(GOLD, -.3), 1.4, .7)
    for i in range(7):
        a = math.radians(200 + i * 18)
        x, y = 120 + 46 * math.cos(a), 112 + 50 * math.sin(a)
        p.leaf((x, y), (x + 12 * math.cos(a + 1.2), y + 12 * math.sin(a + 1.2)), 7, shade(GOLD, .1), width=1.6)
    p.stroke(arc_d(122, 128, 72, 72, 30, 150), shade(GOLD, -.3), 2.2, .0)


@A(M, "ancient-coin", "Ancient coin", word="coin")
def ancient_coin(p):
    p.shadow(130, 180, h=10)
    ag = "#c5c8cc"
    R = random.Random(7)
    pts = [(128 + 92 * R.uniform(.92, 1.05) * math.cos(a), 126 + 88 * R.uniform(.92, 1.05) * math.sin(a)) for a in (i * math.pi / 8 for i in range(16))]
    edge = smooth([(x + 10, y + 3) for x, y in pts])
    p.path(edge, shade(ag, -.3))
    d = p.shape(pts, ag)
    with p.clip(d):
        p.path(oval_d(150, 150, 90, 80), shade(ag, -.08), line=False)
        speckle(p, d, (30, 30, 230, 230), 40, 2.4, shade(ag, -.18), seed=4)
    rel, ln = shade(ag, .12), shade(ag, -.5)
    # the owl, olive sprig, crescent
    body = smooth([(120, 92), (148, 96), (162, 130), (156, 176), (136, 196), (116, 194), (104, 170), (106, 128)])
    p.path(body, rel, line=ln, width=2.2)
    with p.clip(body):
        p.stroke(" ".join("M%s,%s l5,5 l5,-5" % (f(x), f(y)) for y in range(140, 190, 10) for x in range(110, 160, 12)), ln, 1.4, .6)
    head = smooth([(104, 74, 0), (114, 82), (140, 82), (150, 72, 0), (156, 92), (150, 112), (130, 118), (110, 112), (100, 94)])
    p.path(head, rel, line=ln, width=2.2)
    for x in (116, 138):
        p.circle(x, 96, 10, shade(ag, .3), line=ln, width=2)
        p.circle(x, 96, 4, ln, line=False)
    p.path(poly([(124, 104), (130, 104), (127, 112)]), ln, line=False)
    p.stroke("M118,196 v8 M132,196 v8", ln, 2.4)
    p.stroke(smooth([(160, 88), (176, 70), (184, 54)], closed=False), ln, 2)
    for t, s in ((0, 1), (.5, -1), (1, 1)):
        x, y = 160 + 24 * t, 88 - 34 * t
        p.leaf((x, y), (x + 16 * s, y - 6), 8, rel, width=1.6)
    p.path(arc_d(78, 150, 14, 14, 110, 330) , "none", line=ln, width=3)


@A(M, "cash-coin", "Chinese cash coin", word="coin")
def cash_coin(p):
    cord = "#c8302c"
    p.stroke("M128,6 L128,120", outline(cord), 8)
    p.stroke("M128,6 L128,120", cord, 5)
    p.circle(128, 14, 9, "none", line=outline(cord), width=7)
    p.circle(128, 14, 9, "none", line=cord, width=4)
    br = "#b08a48"
    cx, cy, R = 128, 112, 76
    p.circle(cx + 6, cy + 3, R, shade(br, -.3))
    hole = rect_d(cx - 16, cy - 16, 32, 32)
    eo(p, oval_d(cx, cy, R, R) + " " + hole, br)
    with p.clip(oval_d(cx, cy, R, R)):
        p.path(oval_d(cx + 30, cy + 30, 50, 40), "#6f9a7e", line=False, opacity=.35)
        speckle(p, oval_d(cx, cy, R, R), (50, 40, 210, 190), 26, 3, "#7fa08a", seed=5, op=.6)
    p.circle(cx, cy, R - 10, "none", line=shade(br, -.35), width=2.4)
    p.rect(cx - 24, cy - 24, 48, 48, "none", line=shade(br, -.35), width=2.4)
    p.stroke("M%s,%s V%s" % (f(cx), f(cy - 16), f(cy + 16)), cord, 5)
    # four raised marks (not characters): small rounded bosses
    for x, y in ((cx, cy - 46), (cx, cy + 46), (cx - 46, cy), (cx + 46, cy)):
        p.rect(x - 9, y - 9, 18, 18, shade(br, .12), r=5, line=shade(br, -.35), width=1.8)
    # the tassel
    p.circle(cx, cy + R + 8, 8, cord)
    p.rect(cx - 9, cy + R + 14, 18, 8, "#e2b33c", r=2, width=1.8)
    fringe(p, (cx - 8, cy + R + 22), (cx + 8, cy + R + 22), 6, 32, cord, w=2.4, seed=2)


@A(M, "banknote", "Banknote", word="banknote")
def banknote(p):
    p.shadow(128, 220, y=200, h=12)
    def note(col, x, y, w, h):
        d = p.rect(x, y, w, h, col, r=3)
        dk = shade(col, -.38)
        p.rect(x + 7, y + 7, w - 14, h - 14, "none", line=dk, width=1.4)
        with p.clip(rect_d(x + 7, y + 7, w - 14, h - 14)):
            p.stroke(" ".join("M%s,%s" % (f(x), f(y + 12 + k * 11)) + "".join(" q12,%s 24,0" % ("-7" if i % 2 else "7") for i in range(9)) for k in range(int(h / 11))), dk, .9, .35)
        p.circle(x + 50, y + h / 2, 30, shade(col, .4), line=dk, width=1.6)
        p.path(" ".join(oval_d(x + 50 + 13 * math.cos(math.radians(i * 30)), y + h / 2 + 13 * math.sin(math.radians(i * 30)), 13, 4.5, i * 30) for i in range(12)),
               shade(col, .15), line=dk, width=1.1)
        p.circle(x + 50, y + h / 2, 7, dk, line=False)
        p.oval(x + w - 56, y + h / 2, 30, 38, shade(col, .55), line=dk, width=1.8)
        p.path(head_d(x + w - 58, y + h / 2 + 2, .62), shade(col, -.15), line=dk, width=1.6)
        dashed(p, "M%s,%sv%s" % (f(x + w * .52), f(y), f(h)), "#c0c6cc", 4, "6 4")
        for cx_, cy_ in ((x + 20, y + 18), (x + w - 20, y + h - 18)):
            p.rect(cx_ - 9, cy_ - 7, 18, 14, shade(col, .3), r=3, line=dk, width=1.4)
        return d
    with rot(p, 128, 120, 8):
        note("#c8b2d8", 22, 66, 212, 112)
    with rot(p, 128, 140, -6):
        note("#a9d0a2", 22, 90, 212, 112)


@A(M, "money-bag", "Money bag", word="-")
def money_bag(p):
    p.shadow(128, 220, h=12)
    sk = "#c9a468"
    for x, y in ((196, 222), (214, 216), (176, 226)):
        flat_ellipse(p, x, y, 16, 6, GOLD, thick=3)
    body = smooth([(98, 78), (158, 78), (178, 110), (204, 160), (200, 206), (170, 228), (86, 228), (54, 206), (50, 160), (78, 110)])
    p.path(body, sk)
    with p.clip(body):
        p.path(smooth([(150, 70), (200, 140), (210, 230), (150, 236), (170, 150)]), shade(sk, -.15), line=False)
        hatch(p, body, [(40, 90 + k * 6, 220, 90 + k * 6) for k in range(24)], shade(sk, -.1), 1, .5)
    p.path(body, "none", line=outline(sk))
    top = smooth([(98, 82, 0), (84, 50), (70, 28), (96, 40), (110, 22), (128, 38), (146, 20), (160, 40), (186, 30), (172, 52), (158, 82, 0)], t=.8)
    p.path(top, shade(sk, .1))
    p.path(rect_d(90, 72, 76, 14, 6), "#8c5a2e")
    p.stroke(smooth([(160, 80), (176, 94), (172, 112)], closed=False), "#8c5a2e", 4)
    coin(p, 126, 160, 32, GOLD, thick=0, beads=False)
    p.circle(126, 160, 14, "none", line=shade(GOLD, -.35), width=2.4)


@A(M, "piggy-bank", "Piggy bank", word="-")
def piggy_bank(p):
    p.shadow(128, 200, h=12)
    pk = "#f2a3b5"
    dk = shade(pk, -.15)
    for x in (70, 160):
        p.rect(x + 12, 186, 22, 38, dk, r=(2, 2, 8, 8))
    p.stroke(smooth([(42, 136), (26, 126), (30, 110), (42, 116), (34, 128), (22, 132)], closed=False), outline(pk), 7)
    p.stroke(smooth([(42, 136), (26, 126), (30, 110), (42, 116), (34, 128), (22, 132)], closed=False), pk, 4)
    body = p.oval(124, 144, 86, 64, pk)
    with p.clip(body):
        p.path(oval_d(130, 190, 90, 34), dk, line=False)
        p.oval(92, 108, 30, 14, WHITE, rot=-20, line=False, opacity=.45)
    for x in (56, 146):
        p.rect(x, 186, 22, 42, pk, r=(2, 2, 8, 8))
    p.path(smooth([(168, 92, 0), (172, 64), (188, 56, 0), (194, 84), (186, 102)]), pk)
    p.path(smooth([(170, 92, 0), (176, 72), (186, 66, 0), (188, 86), (184, 96)]), shade(pk, -.12), line=False)
    p.oval(212, 142, 14, 22, shade(pk, -.05))
    p.oval(212, 142, 9, 15, shade(pk, .2), line=False)
    p.oval(210, 134, 2.5, 4, shade(pk, -.5), line=False)
    p.oval(210, 150, 2.5, 4, shade(pk, -.5), line=False)
    p.eye(184, 120, 5)
    p.path(rect_d(98, 80, 46, 8, 4), shade(pk, -.55), line=False)
    coin(p, 121, 66, 20, GOLD, thick=5, beads=False, ry=20)
    p.path(rect_d(92, 82, 58, 14, 0), pk, line=False)
    p.path(rect_d(98, 80, 46, 6, 3), "none", line=shade(pk, -.45), width=2)


@A(M, "credit-card", "Credit card", word="credit card")
def credit_card(p):
    p.shadow(128, 220, y=208, h=12)
    with rot(p, 128, 128, -8):
        d = card(p, 22, 62, 212, 134, "#2f5fa7", r=12)
        with p.clip(d):
            p.path(smooth([(10, 170), (90, 130), (170, 160), (250, 110), (250, 210), (10, 210)]), "#3d75c4", line=False)
            p.path(smooth([(10, 190), (100, 158), (180, 182), (250, 150), (250, 210), (10, 210)]), "#2a5596", line=False)
        chip(p, 44, 94, 36, 28)
        for g in range(4):
            p.stroke(dots_d([(44 + g * 44 + i * 8, 148) for i in range(4)]), "#e6edf6", 4.6)
        p.stroke("M44,172 h70 M150,172 h26", "#c9d6e8", 3.2)
        hol = p.rect(182, 82, 32, 22, "#d9e0ea", r=4, line="#8d9bb0", width=1.6)
        with p.clip(hol):
            p.path(poly([(182, 100), (196, 82), (204, 82), (190, 104)]), "#f3d9f0", line=False, opacity=.8)
            p.path(poly([(198, 104), (212, 82), (216, 82), (204, 104)]), "#d2f0e6", line=False, opacity=.8)


@A(M, "cheque", "Cheque", word="cheque")
def cheque(p):
    p.shadow(128, 230, y=196, h=10)
    with rot(p, 128, 128, -5):
        x, y, w, h = 16, 74, 224, 108
        d = p.rect(x, y, w, h, "#eef3e4", r=2, line="#8aa08a")
        with p.clip(d):
            p.stroke(" ".join("M%s,%s l%s,%s" % (f(x + k * 10), f(y), f(-40), f(h)) for k in range(30)), "#d4e2cc", 2.4, .7)
        dashed(p, "M%s,%sv%s" % (f(x + 46), f(y), f(h)), "#8aa08a", 1.6, "3 3")
        text_lines(p, x + 8, x + 38, y + 20, 5, 16, "#a9b4a6", 2, seed=8, last=.6)
        ln = "#7d8a7a"
        p.stroke("M%s,%sh%s" % (f(x + 186), f(y + 20), f(44)), ln, 1.4)
        p.stroke("M%s,%sh%s M%s,%sh%s M%s,%sh%s" % (f(x + 58), f(y + 44), f(170), f(x + 58), f(y + 64), f(112), f(x + 150), f(y + 88), f(78)), ln, 1.4)
        p.rect(x + 180, y + 50, 50, 20, WHITE, r=2, line=ln, width=1.4)
        text_lines(p, x + 72, x + 210, y + 39, 1, 0, INK_BLUE, 2.2, seed=3, hand=True, last=1)
        text_lines(p, x + 64, x + 160, y + 59, 1, 0, INK_BLUE, 2.2, seed=6, hand=True, last=1)
        p.stroke(smooth([(x + 156, y + 86), (x + 166, y + 72), (x + 172, y + 86), (x + 180, y + 74), (x + 196, y + 84), (x + 222, y + 76)], closed=False), INK_BLUE, 2.4)
        p.stroke(" ".join("M%s,%sv%s" % (f(x + 58 + k * 6 + (k // 6) * 6), f(y + 96), f(6)) for k in range(18)), "#5a6058", 2.4)


@A(M, "gold-bar", "Gold bar", word="gold")
def gold_bar(p):
    p.shadow(128, 240, h=12)
    au = "#e2ad2a"
    g = p.group("translate(126,222) scale(1.07) translate(-126,-222)")
    g.__enter__()
    fr = [(20, 222), (196, 222), (172, 152), (44, 152)]
    dv = (36, -26)
    top = [(44, 152), (172, 152), (172 + dv[0], 152 + dv[1]), (44 + dv[0], 152 + dv[1])]
    side = [(196, 222), (196 + dv[0], 222 + dv[1]), (172 + dv[0], 152 + dv[1]), (172, 152)]
    p.poly(side, shade(au, -.22))
    p.poly(top, "#f6d25a")
    fd = p.poly(fr, au)
    p.sheen(fd, 60, 80, WHITE, .35, slant=-14)
    p.sheen(poly(top), 90, 110, WHITE, .4)
    p.path(poly([quad_pt(top, .18, .2), quad_pt(top, .82, .2), quad_pt(top, .82, .8), quad_pt(top, .18, .8)]), shade("#f6d25a", -.1), line=shade(au, -.4), width=1.8)
    p.stroke("M%s,%sh%s M%s,%sh%s" % (f(96), f(184), f(64), f(104), f(198), f(48)), shade(au, -.25), 3, .7)
    g.__exit__(None, None, None)


@A(M, "balance-scales", "Balance scales", word="-")
def balance_scales(p):
    p.shadow(128, 200, h=10)
    br = BRASS
    p.path(lathe_d([(206, 24), (216, 50), (226, 60), (228, 60)], 128, .22), shade(br, -.1))
    p.oval(128, 206, 24, 5, shade(br, .15), width=2)
    rod(p, (128, 206), (128, 50), 12, br)
    with rot(p, 128, 50, -7):
        p.path(poly([(40, 50), (128, 44), (216, 50), (128, 58)]), br)
        p.circle(128, 50, 8, shade(br, .2))
        p.poly([(124, 60), (132, 60), (128, 100)], shade(br, -.2), width=2)
        ends = [(42, 50), (214, 50)]
    p.circle(128, 34, 8, br)
    import math as _m
    a = _m.radians(-7)
    E = [(128 + (x - 128) * _m.cos(a) - (y - 50) * _m.sin(a), 50 + (x - 128) * _m.sin(a) + (y - 50) * _m.cos(a)) for x, y in ends]
    for (ex, ey) in E:
        py = ey + 116
        p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s M%s,%s L%s,%s" % (f(ex), f(ey), f(ex - 30), f(py), f(ex), f(ey), f(ex + 30), f(py), f(ex), f(ey), f(ex + 4), f(py - 2)), shade(br, -.45), 1.8)
        flat_ellipse(p, ex, py, 34, 8, shade(br, .1), thick=4)
        p.path(smooth([(ex - 34, py, 0), (ex - 23, py + 15), (ex, py + 19), (ex + 23, py + 15), (ex + 34, py, 0)], t=.8), shade(br, -.12))
        p.circle(ex, ey, 4, br, width=1.6)
    lx, ly = E[0][0], E[0][1] + 116
    p.path(lathe_d([(ly - 26, 9), (ly - 18, 9), (ly - 16, 13), (ly - 2, 13)], lx, .3), "#8d969f")
    p.oval(lx, ly - 30, 4, 4, "#8d969f", width=1.6)


@A(M, "weighing-scale", "Weighing scale", word="-")
def weighing_scale(p):
    p.shadow(128, 220, h=12)
    en = "#3f7f6a"
    p.box(26, 196, 180, 30, 26, 18, en)
    p.path(poly([(40, 194), (196, 194), (214, 182), (58, 182)]), "#c3cad1", line=outline("#c3cad1"), width=2)
    # the column and the dial
    p.box(150, 98, 24, 92, 10, 7, en)
    cx, cy = 158, 74
    p.circle(cx, cy, 56, "#c3cad1")
    p.circle(cx, cy, 47, WHITE, line="#5a5f66", width=2)
    parts = []
    for i in range(0, 41):
        a = math.radians(150 + i * 6)
        L = 9 if i % 5 == 0 else 5
        parts.append("M%s,%s L%s,%s" % (f(cx + 42 * math.cos(a)), f(cy + 42 * math.sin(a)), f(cx + (42 - L) * math.cos(a)), f(cy + (42 - L) * math.sin(a))))
    p.stroke(" ".join(parts), "#3a3f47", 1.4)
    a = math.radians(250)
    p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy), f(cx + 38 * math.cos(a)), f(cy + 38 * math.sin(a))), "#d6413a", 3)
    p.circle(cx, cy, 5, "#3a3f47", line=False)
    with p.clip(oval_d(cx, cy, 47, 47)):
        p.path(poly([(100, 60), (150, 20), (160, 26), (110, 70)]), "#e3f0f6", line=False, opacity=.6)
    # a parcel on the platform
    pc = "#c99a5e"
    fd, td, sd = p.box(52, 140, 70, 48, 16, 12, pc)
    p.stroke("M87,140 V188 M%s,%s L%s,%s M%s,%s L%s,%s" % (f(52), f(164), f(122), f(164), f(122), f(164), f(138), f(152)), "#b83a32", 2.6)
    p.stroke("M87,140 L103,128", "#b83a32", 2.6)


@A(M, "abacus", "Abacus", word="-")
def abacus(p):
    p.shadow(128, 230, h=10)
    wd = "#7b3a22"
    p.rect(14, 26, 228, 196, wd, r=6)
    inner = rect_d(28, 40, 200, 168)
    p.path(inner, "#e9dcc2", line=shade(wd, -.4))
    xs = [44 + i * 21 for i in range(9)]
    p.stroke(" ".join("M%s,40 V208" % f(x) for x in xs), "#8d969f", 2.2)
    p.rect(28, 84, 200, 12, wd)
    R = random.Random(11)
    beads, lights = [], []
    def b(x, y):
        beads.append("M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" % (f(x - 10), f(y), f(x), f(y - 13), f(x + 10), f(y), f(x), f(y + 13), f(x - 10), f(y)))
        lights.append("M%s,%sh6" % (f(x - 4), f(y - 3.5)))
    for x in xs:
        up = R.randint(0, 2)
        for i in range(2):
            y = 48 + i * 16 if i < 2 - up else 76 - (1 - i) * 16
            y = (48 + i * 15) if i < 2 - up else (77 - (1 - i) * 15)
            b(x, y)
        dn = R.randint(0, 5)
        for i in range(5):
            if i < dn: y = 104 + i * 15
            else: y = 200 - (4 - i) * 15
            b(x, y)
    p.path(" ".join(beads), "#4a3028", line="#1f1612", width=2)
    p.stroke("".join(lights), "#8a6a5a", 1.6)
    for cx, cy in ((20, 32), (236, 32), (20, 216), (236, 216)):
        p.rect(cx - 7, cy - 7, 14, 14, BRASS, r=2, width=1.8)


@A(M, "till", "Till", word="till")
def till(p):
    p.shadow(128, 226, h=12)
    gy = "#d9dde2"
    # display on its post
    p.rect(176, 66, 10, 50, "#5a5f66", r=2)
    p.rect(156, 32, 64, 38, "#3a3f47", r=5)
    p.rect(162, 38, 52, 26, "#2f8a7a", r=2, width=2)
    p.path(poly([(166, 38), (180, 38), (170, 64), (162, 64)]), WHITE, line=False, opacity=.2)
    # cabinet
    x, y, w, h, dx, dy = 36, 132, 164, 60, 28, 20
    fd, td, sd = p.box(x, y, w, h, dx, dy, gy)
    # keyboard deck
    Q = [(x + 8, y - 2), (x + w - 8, y - 2), (x + w + dx - 14, y - dy - 30), (x + dx + 2, y - dy - 30)]
    p.path(poly(Q + []) , shade(gy, -.1))
    p.path(poly([Q[0], Q[1], (Q[1][0], Q[1][1] + 10), (Q[0][0], Q[0][1] + 10)]), shade(gy, -.25))
    p.path(poly([Q[1], Q[2], (Q[2][0], Q[2][1] + 30), (Q[1][0], Q[1][1] + 10)]), shade(gy, -.3))
    for i in range(6):
        for j in range(4):
            u0, v0 = .06 + i * .15, .12 + j * .21
            col = "#e8873a" if i == 5 else "#3a3f47" if j == 3 and i < 2 else "#f4f5f7"
            p.path(quad_cell(Q, u0, v0, u0 + .11, v0 + .15), col, line=outline("#9aa2ab"), width=1.4)
    # receipt from the printer slot
    p.rect(x + 20, y - 40, 30, 6, "#3a3f47", r=2, line=False)
    p.path(smooth([(x + 24, y - 38, 0), (x + 22, y - 62), (x + 30, y - 76, 0), (x + 48, y - 70, 0), (x + 46, y - 50), (x + 46, y - 38, 0)], t=.7), WHITE, line="#9aa2ab", width=2)
    # the drawer pulled out
    dw = shade(gy, -.08)
    tray = poly([(x - 6, y + 52), (x + w - 6, y + 52), (x + w + 6, y + 44), (x + 6, y + 44)])
    p.path(poly([(x - 6, y + 52), (x + w - 6, y + 52), (x + w + 10, y + 40), (x + 10, y + 40)]), "#3a3f47")
    cells = [(x + 14, "#7fb07a"), (x + 44, "#c8b2d8"), (x + 74, "#7fb07a")]
    for cxx, c in cells:
        p.path(poly([(cxx, y + 50), (cxx + 26, y + 50), (cxx + 30, y + 42), (cxx + 4, y + 42)]), c, line=outline(c), width=1.4)
    for k in range(3):
        cxx = x + 112 + k * 18
        p.oval(cxx, y + 46, 7, 3, [GOLD, SILVER, COPPER][k], width=1.4)
    p.box(x - 8, y + 52, w, 40, 0, 0, dw)
    p.rect(x + w / 2 - 28, y + 66, 40, 8, "#8d969f", r=4)
    p.rect(x + 18, y - 40, 0, 0, gy, line=False)


def bars(p, x0, x1, y0, y1, seed=1, col="#1f2226", guard=8):
    """a barcode's bars from x0 to x1, guard bars longer by `guard`"""
    R = random.Random(seed)
    parts, x, i = [], x0, 0
    mid = (x0 + x1) / 2
    while x < x1:
        w = R.choice((1.6, 1.6, 3.2, 4.8))
        g = i < 3 or abs(x - mid) < 4 or x > x1 - 8
        if i % 2 == 0:
            parts.append(rect_d(x, y0, w, (y1 - y0) + (guard if g else 0)))
        x += w if i % 2 == 0 else R.choice((1.6, 3.2, 1.6))
        i += 1
    p.path(" ".join(parts), col, line=False)


@A(M, "receipt", "Receipt", word="receipt")
def receipt(p):
    p.shadow(128, 150, h=9)
    with rot(p, 128, 128, 6):
        x0, x1 = 72, 184
        pts = zig_edge(x0, x1, 22, 6) + [(x1, 206, 0), (x0, 206, 0)]
        d = p.path(smooth(pts, t=.6), WHITE, line=outline(PAPER_D))
        text_lines(p, x0 + 26, x1 - 26, 40, 2, 9, "#7d848c", 2.4, seed=2, last=.8)
        dashed(p, "M%s,62h%s" % (f(x0 + 10), f(x1 - x0 - 20)), "#9aa0a8", 1.4, "3 3")
        for k in range(6):
            y = 76 + k * 12
            text_lines(p, x0 + 10, x0 + 60 + (k * 7) % 20, y, 1, 0, "#9aa0a8", 2.2, seed=20 + k, last=1)
            p.stroke("M%s,%sh%s" % (f(x1 - 30), f(y), f(20)), "#9aa0a8", 2.2)
        dashed(p, "M%s,152h%s" % (f(x0 + 10), f(x1 - x0 - 20)), "#9aa0a8", 1.4, "3 3")
        p.stroke("M%s,164h40 M%s,164h26" % (f(x0 + 10), f(x1 - 36)), "#4a4f56", 3.4)
        bars(p, x0 + 22, x1 - 22, 174, 190, seed=4, guard=0)
        # the unrolled end curls up into a little roll of the same paper
        roll = p.rect(x0 - 3, 196, x1 - x0 + 6, 26, WHITE, r=13, line=outline(PAPER_D))
        with p.clip(roll):
            p.rect(x0 - 3, 212, x1 - x0 + 6, 12, shade(WHITE, -.1), line=False)
        p.oval(x0 + 10, 209, 6, 11, shade(WHITE, -.06), line=outline(PAPER_D), width=2)
        p.stroke(arc_d(x0 + 10, 209, 3, 6, -90, 180), "#b6bcc4", 1.4)


@A(M, "price-tag", "Price tag", word="label")
def price_tag(p):
    p.shadow(140, 160, y=214, h=9)
    tw = "#c8302c"
    with rot(p, 128, 140, 30):
        m = "#e9c98b"
        tag = poly([(70, 110), (96, 84), (226, 84), (226, 196), (96, 196), (70, 170)])
        p.path(tag, m)
        p.sheen(tag, 200, 226, shade(m, -.1), .6)
        p.circle(94, 140, 13, WHITE, line=shade(m, -.45), width=2)
        p.circle(94, 140, 5.5, "#f4f1ea", line=shade(m, -.45), width=1.6)
        p.stroke("M122,122 h70 M122,140 h46", shade(m, -.45), 3.2)
        p.stroke("M122,166 h84", shade(m, -.45), 6)
    st = smooth([(96, 124), (84, 92), (58, 44), (40, 22), (64, 14), (82, 36), (98, 76), (101, 118)], closed=False, t=.8)
    p.stroke(st, shade(tw, -.4), 5.4)
    p.stroke(st, "#f2efe6", 3.4)
    dashed(p, st, tw, 3.4, "5 5", cap="butt")


@A(M, "barcode", "Barcode", word="barcode")
def barcode(p):
    p.shadow(128, 210, y=204, h=10)
    with rot(p, 128, 128, -5):
        p.rect(32, 62, 196, 136, "#e0e0dc", r=14, line=False)
        p.rect(28, 58, 196, 136, WHITE, r=14, line="#a9b1ba")
        bars(p, 50, 202, 76, 158, seed=9, guard=10)
        p.stroke(" ".join("M%s,180h%s" % (f(64 + k * 13 + (k // 6) * 8), f(8)) for k in range(10)), "#9aa0a8", 3)


@A(M, "shopping-trolley", "Shopping trolley", word="trolley")
def shopping_trolley(p):
    p.shadow(132, 210, h=12)
    ch = "#aeb7c0"
    # chassis and the lower tray
    p.tube("M70,150 L60,212 M204,150 L210,212 M60,212 H210", ch, 6, width=2)
    p.tube("M66,186 H206", ch, 4, width=1.8)
    for x in (60, 210):
        p.rect(x - 4, 212, 8, 6, "#5a5f66", width=1.6)
        p.circle(x, 222, 9, "#3a3f47")
        p.circle(x, 222, 3, "#aeb7c0", line=False)
    basket = poly([(48, 62), (226, 62), (204, 150), (70, 150)])
    with p.clip(basket):
        p.stroke(" ".join("M%s,40 V160" % f(x) for x in range(48, 230, 11)), ch, 2.2)
        p.stroke(" ".join("M30,%s H240" % f(y) for y in range(72, 152, 13)), ch, 2.2)
    p.stroke(" ".join("M%s,40 V160" % f(x) for x in range(48, 230, 11)), "none", 0)
    p.path(basket, "none", line=outline(ch), width=6.5)
    p.path(basket, "none", line=ch, width=3.5)
    p.path(rect_d(46, 60, 50, 22, 2), "#d6413a", width=2.2)
    # handle
    p.tube("M48,62 L28,40", ch, 6, width=2)
    p.path(capsule_d((22, 32), (34, 46), 14, 14), "#d6413a")


@A(M, "shopping-basket", "Shopping basket", word="basket")
def shopping_basket(p):
    p.shadow(132, 210, h=12)
    rd = "#d8342e"
    dx, dy = 36, 22
    fr = [(34, 120), (190, 120), (176, 224), (48, 224)]
    sd = [(190, 120), (190 + dx, 120 - dy), (176 + dx * .7, 224 - dy * .7), (176, 224)]
    top = [(34, 120), (190, 120), (190 + dx, 120 - dy), (34 + dx, 120 - dy)]
    # back handle
    hd = "#2f3238"
    def handle(ox, oy, col):
        p.tube(smooth([(56 + ox, 120 + oy), (66 + ox, 52 + oy), (112 + ox, 40 + oy), (158 + ox, 52 + oy), (168 + ox, 120 + oy)], closed=False), col, 9, width=2.4)
    handle(dx, -dy, shade(hd, .1))
    p.poly(top, shade(rd, -.45))
    p.poly(sd, shade(rd, -.2))
    fd = p.poly(fr, rd)
    for i in range(5):
        for j in range(3):
            x = 54 + i * 25 - j * 1.5
            y = 138 + j * 26
            p.rect(x + j * 2, y, 16, 16, shade(rd, -.5), r=4, line=False)
    for i in range(2):
        for j in range(3):
            q = quad_cell(sd, .2 + i * .4, .16 + j * .27, .45 + i * .4, .3 + j * .27)
            p.path(q, shade(rd, -.55), line=False)
    p.path(poly(top), "none", line=outline(rd), width=3)
    p.rect(30, 116, 164, 10, shade(rd, .15), r=3)
    handle(0, 0, hd)
    p.rect(92, 34, 40, 14, "#4a4f56", r=6, width=2)


@A(M, "market-stall", "Market stall", "items/furniture/market-stall", "stall")
def market_stall(p):
    p.shadow(128, 236, h=12)
    w = WOOD
    dx, dy = 26, 18
    for x in (30 + dx, 198 + dx):
        p.rect(x - 4, 50 - dy, 8, GROUND - 50, shade(w, -.25))
    # awning: pitched down toward the front
    aw = [(16, 66), (214, 66), (214 + dx, 66 - dy - 34), (16 + dx, 66 - dy - 34)]
    awd = poly(aw)
    p.path(awd, "#f4efe4")
    with p.clip(awd):
        for k in range(0, 10, 2):
            p.path(quad_cell(aw, k / 10, 0, (k + 1) / 10, 1), "#c8302c", line=False)
    p.path(awd, "none", line=outline("#c8302c"))
    # valance scallops
    n = 10
    sc = []
    for k in range(n):
        x0 = 16 + (214 - 16) * k / n; x1 = 16 + (214 - 16) * (k + 1) / n
        sc.append(("M%s,66 L%s,66 L%s,74 A%s,%s 0 0 1 %s,74 Z" % (f(x0), f(x1), f(x1), f((x1 - x0) / 2), f(9), f(x0)), "#c8302c" if k % 2 == 0 else "#f4efe4"))
    for d, c in sc:
        p.path(d, c, width=2)
    # front posts and counter
    for x in (30, 198):
        p.rect(x - 5, 76, 10, GROUND - 76, w)
    fd, td, sd = p.box(22, 150, 184, 80, dx, dy, w)
    with p.clip(fd):
        p.stroke(" ".join("M22,%sh184" % f(150 + k * 20) for k in range(1, 4)), shade(w, -.3), 1.6)
    # crates of produce on the counter
    def crate(x, wdt, col, r, n, seed):
        R = random.Random(seed)
        for j in range(n):
            cx = x + 8 + (wdt - 16) * (j + .5) / n + R.uniform(-2, 2)
            p.circle(cx + 8, 134 - R.uniform(0, 8), r, col, width=2)
        for j in range(n):
            cx = x + 6 + (wdt - 12) * (j + .5) / n
            p.circle(cx, 138, r, shade(col, .08), width=2)
            p.circle(cx - r * .35, 138 - r * .35, r * .22, WHITE, line=False, opacity=.4)
        p.box(x, 140, wdt, 14, 8, 6, shade(WOOD_L, -.05))
    crate(32, 52, "#e0463c", 9, 4, 1)
    crate(90, 52, "#f08a24", 9, 4, 2)
    crate(148, 54, "#6fb04a", 11, 3, 3)


@A(M, "trade-sign", "Shop sign", "items/components/trade-sign", "sign")
def trade_sign(p):
    g = p.group("translate(0,30)")
    g.__enter__()
    ir = "#33363b"
    p.rect(18, 22, 14, 110, "#8d6e5a", r=2)
    p.tube("M30,40 H224", ir, 6, width=2)
    p.tube("M30,112 L160,42", ir, 5, width=2)
    p.tube(smooth([(30, 80), (56, 74), (66, 60), (56, 50), (46, 56), (52, 64)], closed=False), ir, 3.5, width=1.8)
    p.tube(smooth([(224, 40), (232, 34), (230, 26), (222, 28)], closed=False), ir, 3.5, width=1.8)
    chain(p, [(96, 42), (96, 92)], ir, 7, 2)
    chain(p, [(200, 42), (200, 92)], ir, 7, 2)
    gl = GILT
    anvil = poly([(64, 96), (232, 96), (232, 110), (212, 114), (192, 122), (180, 134), (178, 158), (196, 164), (204, 180), (88, 180), (96, 164),
                  (116, 158), (114, 134), (98, 122), (80, 112), (60, 104)])
    p.path(anvil, gl)
    p.sheen(anvil, 110, 124, WHITE, .4)
    with p.clip(anvil):
        p.rect(40, 96, 220, 6, shade(gl, .35), line=False)
        p.rect(150, 96, 120, 100, shade(gl, -.12), line=False)
    p.path(anvil, "none", line=outline(gl))
    g.__exit__(None, None, None)


def cowrie(p, x, y, ang, L=34):
    with rot(p, x, y, ang):
        c = "#f3e6c4"
        d = p.oval(x, y, L / 2, L * .34, c, line=shade(c, -.5), width=2)
        with p.clip(d):
            p.oval(x, y + L * .1, L / 2, L * .24, shade(c, -.06), line=False)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x - L * .4), f(y + 1), f(x), f(y - 2), f(x + L * .4), f(y + 1)), "#7a5a3a", 2.4)
        p.stroke(" ".join("M%s,%sv%s" % (f(x - L * .3 + k * L * .1), f(y - 4), f(8)) for k in range(7)), "#7a5a3a", 1.2)
        p.oval(x - L * .15, y - L * .2, L * .12, L * .05, WHITE, line=False, opacity=.6)


@A(M, "cowrie-money", "Cowrie shells", word="-")
def cowrie_money(p):
    p.shadow(128, 150, h=8)
    cd = "#8c5a2e"
    loop = smooth([(116, 16), (60, 60), (44, 130), (70, 196), (128, 214), (186, 196), (212, 130), (196, 60), (140, 16)], closed=False)
    p.stroke(loop, outline(cd), 5)
    p.stroke(loop, cd, 3)
    p.stroke("M116,16 L128,8 L140,16", cd, 3)
    p.circle(128, 10, 4, cd, width=1.6)
    pts = [(66, 58), (48, 98), (46, 140), (60, 178), (92, 206), (128, 214), (164, 206), (196, 178), (210, 140), (208, 98), (190, 58)]
    for i, (x, y) in enumerate(pts):
        if i + 1 < len(pts):
            nx_, ny_ = pts[i + 1]
            a = math.degrees(math.atan2(ny_ - y, nx_ - x))
        cowrie(p, x, y, a, 32)


@A(M, "ticket", "Ticket", word="ticket")
def ticket(p):
    p.shadow(128, 220, y=200, h=12)
    with rot(p, 128, 128, -9):
        c = "#e8663a"
        d = p.path(notch_d(18, 76, 220, 104, 12, 6), c)
        lt = shade(c, .55)
        p.rect(34, 90, 132, 76, "none", line=lt, width=2)
        dashed(p, "M182,82 V174", lt, 2.4, "3 5")
        p.path(regular_d(209, 128, 18, 10, 0).replace("Z", "Z"), "none", line=False)
        star = [(209 + (18 if i % 2 == 0 else 8) * math.sin(math.radians(i * 36)), 128 - (18 if i % 2 == 0 else 8) * math.cos(math.radians(i * 36))) for i in range(10)]
        p.poly(star, "#f7d046", width=2)
        p.stroke("M54,112 h92", lt, 5)
        p.stroke("M54,132 h64 M54,148 h40 M110,148 h36", lt, 3)


@A(M, "passport", "Passport", word="passport")
def passport(p):
    p.shadow(128, 190, h=10)
    cov = "#7d1f2a"
    p.rect(56, 30, 158, 200, PAPER, r=8)
    p.stroke("M212,40 V222 M64,228 H204", PAPER_D, 1.6)
    d = p.rect(48, 24, 160, 202, cov, r=8)
    p.sheen(d, 54, 62, WHITE, .1)
    g = GILT
    p.stroke("M92,52 h72 M104,64 h48", g, 3.4)
    cx, cy = 128, 122
    for s in (-1, 1):
        for k in range(6):
            a = math.radians(110 + k * 26) if s < 0 else math.radians(70 - k * 26)
            x, y = cx + 40 * math.cos(a), cy + 40 * math.sin(a)
            p.leaf((x, y), (x + 14 * math.cos(a - s * 1.4), y + 14 * math.sin(a - s * 1.4)), 7, g, line=shade(g, -.45), width=1.2)
    p.path(smooth([(108, 96, 0), (148, 96, 0), (148, 124), (140, 142), (128, 150, 0), (116, 142), (108, 124)], t=.7), "none", line=g, width=3)
    star = [(cx + (12 if i % 2 == 0 else 5) * math.sin(math.radians(i * 36)), cy - 2 - (12 if i % 2 == 0 else 5) * math.cos(math.radians(i * 36))) for i in range(10)]
    p.poly(star, g, line=False)
    p.stroke("M96,184 h64", g, 3.4)
    p.rect(114, 196, 28, 18, "none", line=g, width=2.4)
    p.circle(128, 205, 5, "none", line=g, width=2)


@A(M, "id-card", "Identity card", word="ID card")
def id_card(p):
    p.shadow(128, 220, y=204, h=12)
    with rot(p, 128, 128, -6):
        d = card(p, 22, 62, 212, 134, "#e4edf4", r=12)
        with p.clip(d):
            p.rect(22, 62, 212, 26, "#3f6fb2", line=False)
            p.path(smooth([(120, 200), (170, 150), (240, 170), (240, 200)]), "#d5e3ee", line=False)
        p.path(d, "none", line=outline("#e4edf4"))
        p.stroke("M40,75 h60 M112,75 h30", "#dfe8f4", 3)
        ph = p.rect(36, 98, 62, 80, "#b8cde0", r=4, line="#7d8a99", width=2)
        with p.clip(ph):
            p.path(smooth([(40, 182), (46, 158), (67, 150), (88, 158), (94, 182)]), "#3f5a7a", line=False)
            p.oval(67, 128, 15, 18, "#e0b48e", line=shade("#e0b48e", -.45), width=1.6)
            p.path(smooth([(52, 126), (54, 108), (67, 104), (80, 108), (82, 126), (76, 116), (58, 116)]), "#5a3a26", line=False)
        text_lines(p, 112, 214, 108, 4, 15, "#8d939b", 2.6, seed=13, last=.5)
        p.stroke(smooth([(150, 176), (158, 166), (164, 178), (172, 168), (190, 174)], closed=False), INK_BLUE, 2.2)
        chip(p, 186, 150, 28, 22)
