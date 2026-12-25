"""mm_writing_0.py -- books and historical writing media (objects/writing-books/...) and religious and ceremonial
things (objects/religious-ceremonial/...). Books stand upright in a gentle 3/4 (front cover + fore-edge + top), open
books are seen from the front a little above; writing is grey/brown lines, cuneiform wedge marks, glyphs generic
pictographs -- never real letters, numerals or logos. Sacred things are kept generic (a plain cross at most)."""
import math, random
from core import GROUND, asset, shade, smooth, poly, rect_d, outline, mix, arc_d, regular_d, oval_d, f, rot_pts, leaf_d
from kitchenlib import placed, vessel, rim_ellipse, flame, capsule_d, lathe_d, band_d, r_at, _ell, flat_ellipse, lid, ring_d
from householdlib import rod, eo, dashed, seg, hatch, dots_d, speckle, quad_pt, quad_cell, fringe, smoke, feather_d, rpoly_d
from furniturelib import grain, ribbon_d, profile_d
from officelib import text_lines, sheet, chain, coin
from writinglib import (book_up, spine, open_book, page_rows, corner, roll_h, leaf_strip, wedges, glyphs, seal_blob_d,
                        beads, loop_pts, PAPER, PAPER_D, PARCH, PAPYRUS, INK, BROWN_INK, GOLD, GILT, BRASS, SILVER,
                        WOOD, WOOD_D, WOOD_L, LEATHER, LEATHER_D, WHITE, BLACK)

B = "objects/writing-books/"
R_ = "objects/religious-ceremonial/"
RED, BLUE, GREEN, YELLOW, ORANGE, PURPLE = "#c8413a", "#3f6fc0", "#3f8a52", "#f2c230", "#ef8a2c", "#7b4fa8"
NAVY, TEAL, MAROON = "#2c4f8a", "#2f8a8a", "#8c2f3f"
STEEL, IRON = "#c3cad1", "#4a4d53"
STONE = "#a9a9a4"
CANDLE = "#f6f1e2"


def A(grp, id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(grp + id_, title, **meta)


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


def star_d(cx, cy, r, n=5, k=.45, rot_=0):
    pts = []
    for i in range(2 * n):
        rr = r if i % 2 == 0 else r * k
        a = math.radians(rot_ + 180 * i / n)
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    return poly(pts)


def qleaf_d(base, tip, w):
    """a short pointed leaf as two quadratic curves (much shorter than leaf_d, for wreaths of many leaves)"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    nx, ny = -(ty - by) / L * w, (tx - bx) / L * w
    mx, my = (bx + tx) / 2, (by + ty) / 2
    return "M%d,%dQ%d,%d %d,%dQ%d,%d %d,%dZ" % (round(bx), round(by), round(mx + nx), round(my + ny), round(tx), round(ty), round(mx - nx), round(my - ny), round(bx), round(by))


def sparkle_d(cx, cy, r):
    """a four-pointed twinkle"""
    k = r * .22
    return smooth([(cx, cy - r, 0), (cx + k, cy - k), (cx + r, cy, 0), (cx + k, cy + k), (cx, cy + r, 0), (cx - k, cy + k), (cx - r, cy, 0), (cx - k, cy - k)], t=.6)


def candle(p, x, y_top, y_bot, w, col=CANDLE, lit=True):
    d = p.rect(x - w / 2, y_top, w, y_bot - y_top, col, r=2)
    p.sheen(d, x - w * .3, x - w * .1, WHITE, .6)
    p.rect(x + w * .15, y_top, w * .35, y_bot - y_top, shade(col, -.1), line=False)
    p.path(d, "none", line=outline(col))
    p.stroke(seg(x, y_top, x, y_top - 5), "#3a2c22", 1.6)
    if lit:
        p.shape([(x, y_top - 4, 0), (x - w * .3, y_top - 12), (x, y_top - 26, 0), (x + w * .3, y_top - 12)], "#f7a22c", width=1.6)
        p.shape([(x, y_top - 6, 0), (x - w * .15, y_top - 12), (x, y_top - 19, 0), (x + w * .15, y_top - 12)], "#fbe27a", line=False)
    return d


# =========================================================================================================================
# BOOKS
# =========================================================================================================================
@A(B, "book", "Book", three_d="items/tools/book", word="book", note="closed hardback in 3/4: cover, fore-edge, head")
def book(p):
    p.shadow(136, 170, y=228, h=9)
    c = "#b43c34"
    fd = book_up(p, 64, 70, 108, 156, 28, 20, c)
    with p.clip(fd):
        for y in (86, 206):
            p.rect(60, y, 120, 4, GILT, line=False)
    p.rect(88, 116, 66, 38, shade(c, -.2), r=3, line=GILT, width=2)
    p.stroke(seg(96, 130, 146, 130) + seg(102, 140, 140, 140), GILT, 2.2)
    # a ribbon marker out of the tail
    p.path(poly([(150, 222), (158, 222), (160, 240), (154, 235), (148, 240)]), "#e7c23d", width=1.6)


@A(B, "open-book", "Open book", word="book", note="pages spread, front view from a little above")
def open_book_(p):
    p.shadow(128, 220, y=214, h=10)
    P, L, R = open_book(p, 128, 68, 100, 118, "#3f5f9a", dip=14)
    page_rows(p, P, -1, .1, .9, 9, seed=3)
    page_rows(p, P, 1, .1, .9, 9, seed=4)


@A(B, "dictionary", "Dictionary", word="dictionary", note="thick book with thumb-index tabs on the fore-edge")
def dictionary(p):
    p.shadow(130, 200, y=228, h=10)
    c = "#2f6a4a"
    x, y, w, h, dx, dy = 52, 80, 100, 146, 52, 30
    fd = book_up(p, x, y, w, h, dx, dy, c)
    # thumb-index tabs cut into the fore-edge: dark half-moons stepping down and back
    i, DX, DY = 5, dx * .82, dy * .82
    for j in range(8):
        k = .12 + .1 * j
        yy = y + 14 + j * 15.5 - DY * k
        xx = x + w - i + DX * k
        p.path(smooth([(xx, yy - 5, 0), (xx + 6, yy - 4), (xx + 7, yy), (xx + 6, yy + 4), (xx, yy + 5, 0)], t=.8), "#26282c", width=1.4)
        p.rect(xx + .5, yy - 2, 3, 4, GILT, line=False)
    with p.clip(fd):
        p.rect(x, y + 14, w, 22, shade(c, -.22), line=False)
        p.rect(x, y + h - 36, w, 22, shade(c, -.22), line=False)
    p.rect(x + 22, y + 56, w - 38, 34, "#e9d9a8", r=3, width=2)
    p.stroke(seg(x + 30, y + 68, x + w - 24, y + 68) + seg(x + 36, y + 78, x + w - 30, y + 78), "#8c7a4a", 2.2)


@A(B, "encyclopedia", "Encyclopedia", word="encyclopedia", note="a row of matching volumes between bookends")
def encyclopedia(p):
    p.shadow(128, 222, y=228, h=8)
    p.rect(20, 222, 216, 8, WOOD, r=2)
    for x0, s in ((22, -1), (234, 1)):   # bookends
        x = x0 if s < 0 else x0 - 10
        p.poly([(x, 222), (x + 10, 222), (x + 10, 92), (x, 92)], IRON)
        p.stroke(seg(x + 3, 98, x + 3, 218), shade(IRON, .4), 1.6)
    col = "#7a2732"
    n, x, w = 7, 34, 26.5
    hs = [138, 138, 138, 138, 138, 138, 138]
    for i in range(n):
        xx = x + i * (w + 1.5)
        spine(p, xx, 222 - hs[i], w, hs[i], col if i != 4 else shade(col, -.06))
        # a small gilt ornament instead of a volume number
        p.path(regular_d(xx + w / 2, 222 - hs[i] * .58, 3.4, 4), GILT, line=False)


@A(B, "atlas", "Atlas", word="atlas", note="large book with a globe on its cover")
def atlas(p):
    p.shadow(128, 220, y=228, h=10)
    c = "#24457a"
    x, y, w, h = 30, 92, 168, 134
    fd = book_up(p, x, y, w, h, 24, 16, c)
    cx, cy, r = x + w / 2 + 4, y + h / 2, 48
    g = oval_d(cx, cy, r, r)
    p.path(g, "#6fa9d8", line=GILT, width=2.6)
    with p.clip(g):
        land = "#e2c26a"
        p.shape([(cx - 40, cy - 30), (cx - 12, cy - 42), (cx + 2, cy - 22), (cx - 12, cy - 4), (cx - 6, cy + 18), (cx - 22, cy + 40), (cx - 34, cy + 12), (cx - 48, cy - 6)], land, line=shade(land, -.35), width=1.6)
        p.shape([(cx + 12, cy - 34), (cx + 40, cy - 28), (cx + 46, cy - 6), (cx + 26, cy + 2), (cx + 34, cy + 22), (cx + 18, cy + 30), (cx + 10, cy + 6)], land, line=shade(land, -.35), width=1.6)
        for k in (-.5, 0, .5):
            p.stroke(oval_d(cx, cy, r * abs(math.cos(k * 1.6)) if k else 1, r), GILT, 1.3, .8)
            p.stroke(seg(cx - r, cy + k * r * .9, cx + r, cy + k * r * .9), GILT, 1.3, .8)
    p.rect(x + 14, y + 10, w - 28, 3, GILT, line=False)
    p.rect(x + 14, y + h - 13, w - 28, 3, GILT, line=False)


@A(B, "bible", "Bible", word="Bible", note="black leather book with a plain cross, gilt edges and a ribbon")
def bible(p):
    p.shadow(130, 160, y=228, h=9)
    c = "#2e2a2c"
    x, y, w, h = 72, 64, 104, 160
    fd = book_up(p, x, y, w, h, 20, 14, c, edge=GILT, r=7)
    with p.clip(fd):
        p.rect(x + 14, y, 3, h, shade(c, .2), line=False, opacity=.6)
    p.path(rect_d(x + 5, y + 5, w - 10, h - 10, 5), "none", line=GILT, width=1.4)
    cx = x + w / 2 + 4
    cr = rect_d(cx - 6, y + 40, 12, 72, 1) + " " + rect_d(cx - 26, y + 60, 52, 12, 1)
    p.path(cr, GILT, line=shade(GILT, -.4), width=1.6)
    p.path(poly([(x + 72, y + h - 4), (x + 81, y + h - 4), (x + 82, y + h + 14), (x + 77, y + h + 9), (x + 71, y + h + 14)]), "#b8342e", width=1.6)


@A(B, "codex", "Codex", word="manuscript", note="medieval book: leather over thick boards, brass corners and boss, two clasps")
def codex(p):
    p.shadow(130, 200, y=228, h=10)
    c = "#7a4428"
    x, y, w, h, dx, dy = 52, 70, 130, 154, 34, 22
    fd = book_up(p, x, y, w, h, dx, dy, c, pages=PARCH, inset=7)
    # tooled diamond lattice
    with p.clip(rect_d(x + 18, y + 18, w - 34, h - 36)):
        parts = []
        for k in range(-8, 9):
            parts.append(seg(x + 18 + k * 22, y + 18, x + 18 + k * 22 + h, y + 18 + h))
            parts.append(seg(x + 18 + k * 22, y + 18, x + 18 + k * 22 - h, y + 18 + h))
        p.stroke(" ".join(parts), shade(c, -.28), 1.6)
    p.rect(x + 18, y + 18, w - 34, h - 36, "none", line=shade(c, -.3), width=2)
    for (cx, cy, sx, sy) in ((x, y, 1, 1), (x + w, y, -1, 1), (x + w, y + h, -1, -1), (x, y + h, 1, -1)):
        corner(p, cx, cy, sx, sy, 24)
    bx, by = x + w / 2 + 6, y + h / 2
    p.path(regular_d(bx, by, 20, 8, 22.5), BRASS, width=2)
    p.circle(bx, by, 9, "#b02a3a", width=1.8)
    p.circle(bx - 3, by - 3, 2.6, "#f0a0a8", line=False)
    for yy in (y + 40, y + h - 40):   # clasps: straps from the back board over the fore-edge onto the front
        p.path(poly([(x + w + dx * .8, yy - 7 - dy * .8), (x + w + dx * .8, yy + 7 - dy * .8), (x + w - 4, yy + 7), (x + w - 4, yy - 7)]), LEATHER_D, width=2)
        p.rect(x + w - 26, yy - 9, 26, 18, BRASS, r=3, width=2)
        p.circle(x + w - 18, yy, 3, shade(BRASS, -.35), line=False)


@A(B, "scroll", "Scroll", three_d="items/tools/scroll", note="a parchment sheet between two rolls on ivory-knobbed rods")
def scroll(p):
    p.shadow(128, 200, y=226, h=9)
    with rot(p, 128, 128, -8):
        sh = smooth([(58, 64, 0), (198, 64, 0), (200, 120), (196, 186, 0), (60, 186, 0), (56, 120)], t=.6)
        p.path(sh, PARCH)
        with p.clip(sh):
            p.rect(60, 160, 140, 30, shade(PARCH, -.08), line=False)
        text_lines(p, 74, 182, 88, 7, 12.5, BROWN_INK, 2, seed=5, hand=True)
        roll_h(p, 128, 60, 150, 11, PARCH, knob="#e0cfa4", knob_r=9, knob_len=10)
        roll_h(p, 128, 190, 150, 15, PARCH, knob="#e0cfa4", knob_r=9, knob_len=10)


@A(B, "papyrus", "Papyrus sheet", note="a ragged-edged papyrus with its criss-cross fibres and columns of generic pictographs")
def papyrus(p):
    p.shadow(128, 200, y=228, h=8)
    R = random.Random(4)
    with rot(p, 128, 128, 4):
        L = [(44 + R.uniform(-3, 3), 40 + i * 20) for i in range(10)]
        Rr = [(212 + R.uniform(-3, 3), 220 - i * 20) for i in range(10)]
        top = [(44, 36, 0), (128, 38), (212, 36, 0)]
        d = poly(L + [(46, 222)] + [(128, 220)] + Rr + [(212, 36), (128, 34)])
        p.path(d, PAPYRUS, line="#8d7238")
        with p.clip(d):
            parts = ["M40,%dH216" % y for y in range(42, 222, 9)]
            p.stroke(" ".join(parts), shade(PAPYRUS, -.08), 1.4)
            parts = ["M%d,30V226" % x for x in range(46, 214, 12)]
            p.stroke(" ".join(parts), shade(PAPYRUS, .2), 1.4, .8)
            p.rect(118, 30, 22, 200, shade(PAPYRUS, -.05), line=False, opacity=.6)
        for i, x in enumerate(range(66, 210, 25)):
            glyphs(p, x, 52, 212, "#3a2c20" if i % 3 else "#a8402e", seed=i + 2, s=11)


@A(B, "clay-tablet", "Clay tablet", note="a sun-dried clay tablet, front view, cuneiform pressed in as wedge marks")
def clay_tablet(p):
    p.shadow(132, 170, y=228, h=9)
    c = "#c8996a"
    x, y, w, h = 66, 34, 120, 184
    face = smooth([(x + 8, y), (x + w * .5, y - 4), (x + w - 6, y + 2), (x + w + 2, y + h * .3), (x + w, y + h * .7), (x + w - 6, y + h),
                   (x + w * .5, y + h + 3), (x + 4, y + h - 2), (x - 3, y + h * .6), (x - 2, y + h * .2)], t=.9)
    with p.group("translate(8,6)"):
        p.path(face, shade(c, -.28))
    p.path(face, c)
    with p.clip(face):
        speckle(p, face, (x, y, x + w, y + h), 30, 1.6, shade(c, -.14), seed=3)
        p.oval(x + 20, y + 22, 18, 10, shade(c, .2), line=False, opacity=.6)
        p.path(smooth([(x + w - 30, y - 8), (x + w + 8, y - 8), (x + w + 8, y + 30), (x + w - 6, y + 18)]), shade(c, -.12), line=False)

    wedges(p, x + 12, x + w - 12, y + 24, 11, 15.5, "#6b4a2e", size=5, seed=7)


@A(B, "wax-tablet", "Wax tablet", note="two hinged wooden boards of dark wax, scratched writing, a stylus across")
def wax_tablet(p):
    p.shadow(128, 230, y=212, h=10)
    wood, wax = "#b07a46", "#3e3326"
    for x0 in (14, 132):
        p.rect(x0 + 4, 64, 110, 144, shade(wood, -.28), r=6)
        fr = p.rect(x0, 58, 110, 144, wood, r=6)
        grain(p, fr, x0, 58, x0 + 110, 202, shade(wood, -.25), n=4, vertical=True, seed=x0)
        wx = p.rect(x0 + 12, 70, 86, 120, wax, r=2, line=shade(wood, -.45), width=2.4)
        with p.clip(wx):
            p.rect(x0 + 12, 70, 86, 5, shade(wax, -.4), line=False)
            p.rect(x0 + 12, 70, 5, 120, shade(wax, -.4), line=False)
        text_lines(p, x0 + 22, x0 + 90, 88, 7, 14, "#b9a47c", 1.6, seed=x0, hand=True, last=.4 if x0 > 100 else .9)
    for yy in (90, 170):   # the binding cords at the hinge
        p.tube("M122,%s C128,%s 128,%s 134,%s" % (yy - 6, yy - 12, yy + 12, yy + 6), "#a8743a", 3, width=1.4)
    # the stylus: iron point at one end, a flat eraser spatula at the other
    rod(p, (40, 206), (220, 156), 7, "#8f8a7e")
    p.path(poly([(40, 202.6), (40, 209.4), (22, 210)]), "#8f8a7e", width=2)
    p.path(smooth([(216, 154), (232, 146, 0), (240, 152, 0), (222, 162)], t=.6), "#8f8a7e", width=2)


@A(B, "palm-leaf-manuscript", "Palm-leaf manuscript", word="manuscript", note="dried palm-leaf strips on a cord between wooden covers")
def palm_leaf_manuscript(p):
    p.shadow(128, 236, y=200, h=10)
    cover = "#8c3a26"
    p.rect(12, 172, 232, 20, shade(cover, -.25), r=8)
    p.rect(8, 166, 232, 20, cover, r=8)
    p.rect(20, 170, 208, 3.5, shade(cover, .3), line=False, r=2)
    angs = [1.6, -1.2, 1, -.6, .8, -.4]
    for i, a in enumerate(angs):
        with rot(p, 124, 158 - i * 8, a):
            leaf_strip(p, 14, 150 - i * 8, 220, 16, "#d8b86e" if i % 2 else "#e2c47e", rows=1, ink="#b4955a", seed=i + 10)
    # the top leaf, wider, written in three incised rows
    top = 76
    leaf_strip(p, 10, top + 10, 228, 28, "#e6cb88", rows=3, seed=3, ink="#5e4526", r=12)
    hx, hy = 10 + 228 * .3, top + 24
    # the cord: through the left hole, hanging down in front of the stack and out to the right
    p.tube(smooth([(hx, hy), (hx - 4, hy + 40), (hx + 6, hy + 74), (hx + 30, hy + 120), (hx + 60, hy + 124)], closed=False), "#c8483a", 3, width=1.4)
    p.oval(hx + 60, hy + 124, 7, 6, "#7a4a24", width=1.8)
    p.tube(smooth([(hx + 66, hy + 124), (hx + 90, hy + 118), (hx + 112, hy + 126)], closed=False), "#c8483a", 3, width=1.4)
    p.circle(hx, hy, 3.8, "#c8483a", width=1.4)


@A(B, "quill", "Quill pen", word="pen", note="a goose feather cut to a nib, laid diagonally")
def quill(p):
    p.shadow(128, 170, y=228, h=8)
    base = (66, 196)
    d, sh = feather_d(base, -56, 186, 52, bend=.06, jag=1.6, n=14, seed=2)
    fc = "#ebe6da"
    p.path(d, fc, line="#6e6758", width=2.4)
    with p.clip(d):
        R = random.Random(1)
        parts = []
        for i in range(30):
            s = .12 + i * .028
            x, y = base[0] + math.cos(math.radians(-56)) * 186 * s, base[1] + math.sin(math.radians(-56)) * 186 * s
            parts.append(seg(x, y, x - 30, y - 8 + R.uniform(-3, 3)))
            parts.append(seg(x, y, x + 10, y + 26 + R.uniform(-3, 3)))
        p.stroke(" ".join(parts), "#c4bcaa", 1.4)
    p.stroke(sh, "#b5ac96", 3.6)
    p.stroke(sh, WHITE, 1.4, .9)
    # the bare barrel and the cut nib
    p.path(capsule_d((66, 196), (82, 172), 9, 8), "#efe2bf", width=2)
    p.path(poly([(62.5, 193), (69.5, 198), (48, 222)]), "#2a2a33", width=1.6)
    p.stroke(seg(57, 207, 51, 216), "#8a8a94", 1, .9)
    p.circle(44, 226, 2.6, "#2a2a55", line=False)


@A(B, "inkwell", "Inkwell", word="ink", note="a squat glass ink pot, dark ink inside, a dip pen standing in it")
def inkwell(p):
    p.shadow(128, 170, y=228, h=10)
    # the dip pen, behind the neck: a wooden holder, a steel nib down in the ink
    with placed(p, 150, 84, 28, 124):
        hd = rect_d(-6, 0, 12, 86, 5)
        p.path(hd, "#8a3a2a")
        p.sheen(hd, -4, -1.5, WHITE, .4)
        p.rect(-6.5, 82, 13, 18, SILVER, r=2, width=2)
        p.path(poly([(-5, 100), (5, 100), (0, 124)]), "#9aa2aa", width=1.6)
    prof = [(110, 20), (114, 22), (128, 52), (150, 64), (196, 64), (222, 58)]
    d = lathe_d(prof, 128, .32)
    p.path(d, "#cfe2ea")
    with p.clip(d):
        p.rect(40, 176, 180, 60, "#253a6a", line=False, opacity=.9)
        p.path(band_d(prof, 128, .45, 1.3, .32), "#1d2e55", line=False, opacity=.5)
        p.path(band_d(prof, 128, -.75, -.55, .32), WHITE, line=False, opacity=.6)
        p.path(band_d(prof, 128, .2, .3, .32), WHITE, line=False, opacity=.35)
        p.oval(128, 176, 64, 18, "#3a5292", line=False)
        p.stroke(" ".join(seg(128 + k * 22, 120, 128 + k * 24, 220) for k in (-2, -1, 1, 2)), "#9fbccb", 1.4, .6)
    p.path(d, "none", line="#5d7f8e")
    p.rect(104, 98, 48, 16, BRASS, r=3)
    p.oval(128, 98, 24, 7, "#1f2a4a", line=shade(BRASS, -.4), width=2.4)
    with p.clip(oval_d(128, 98, 24, 7)):
        p.path(poly([(126, 80), (138, 80), (134, 110), (124, 110)]), "#8a3a2a", line=False)


@A(B, "writing-brush", "Calligraphy brush", word="calligraphy", note="a big Chinese brush hanging by its loop from a wooden brush stand")
def writing_brush(p):
    p.shadow(128, 200, y=230, h=9)
    wood = "#7a4a2a"
    p.box(30, 212, 190, 16, 12, 8, wood)
    p.rect(196, 22, 14, 192, wood, r=3)
    p.rect(56, 14, 158, 14, wood, r=4)
    p.circle(203, 21, 9, shade(wood, .1))
    for hx, L, s in ((104, 112, 1.08), (166, 96, .66)):
        p.stroke("M%s,28 v8" % hx, IRON, 2.4)
        with p.group("translate(%s,36) scale(%s)" % (hx, f(s))):
            p.tube("M0,10 C-10,-4 10,-4 0,10", "#b8342e", 2.4, width=1.2)
            bam = "#c9a35a"
            hd = rect_d(-9, 12, 18, L * .6, 4)
            p.path(hd, bam)
            p.sheen(hd, -6.5, -2.5, WHITE, .5)
            p.stroke(" ".join(seg(-9, y, 9, y) for y in (12 + L * .2, 12 + L * .42)), shade(bam, -.35), 2.2)
            y0 = 12 + L * .6
            p.rect(-10.5, y0, 21, 16, "#3a2a22", r=2)
            tip = smooth([(-11, y0 + 14, 0), (-15, y0 + 34), (-9, y0 + 58), (0, y0 + 76, 0), (9, y0 + 58), (15, y0 + 34), (11, y0 + 14, 0)], t=.9)
            p.path(tip, "#f1ead6", line="#8f8466")
            with p.clip(tip):
                p.path(smooth([(-18, y0 + 52), (0, y0 + 48), (18, y0 + 52), (18, y0 + 80), (-18, y0 + 80)]), "#1f1f24", line=False)
                p.stroke(seg(-4, y0 + 20, -5, y0 + 44), "#c9bd9c", 1.6)
            p.path(tip, "none", line="#4a4434")


@A(B, "ink-stone", "Ink stone", word="ink", note="a carved stone slab with its ink well, an ink stick resting on it")
def ink_stone(p):
    p.shadow(130, 220, y=206, h=10)
    st = "#4b4d55"
    x, y, w, h, dx, dy = 30, 170, 160, 34, 40, 76
    fd, td, sd = p.box(x, y, w, h, dx, dy, st, top="#5c5f69", side="#3a3c43")
    Q = [(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)]
    inner = [quad_pt(Q, .06, .12), quad_pt(Q, .94, .12), quad_pt(Q, .94, .88), quad_pt(Q, .06, .88)]
    p.poly(inner, "#3f4149", line="#2a2b31", width=2)
    well = [quad_pt(Q, u, v) for u, v in ((.12, .62), (.88, .62), (.88, .82), (.12, .82))]
    wd = rpoly_d(well, 10)
    p.path(wd, "#15161a", line="#2a2b31", width=2)
    with p.clip(wd):
        p.path(oval_d(*quad_pt(Q, .35, .72), 22, 3), "#5d6272", line=False, opacity=.8)
    pool = smooth([quad_pt(Q, .3, .2), quad_pt(Q, .6, .18), quad_pt(Q, .74, .34), quad_pt(Q, .5, .46), quad_pt(Q, .24, .38)])
    p.path(pool, "#1a1b20", line=False)
    p.path(oval_d(*quad_pt(Q, .42, .28), 12, 2.6), "#6c7183", line=False, opacity=.7)
    p.stroke(seg(x + 10, y + 12, x + w - 10, y + 12), shade(st, -.3), 1.6)
    # the ink stick: a black bar with a gilt cloud panel
    with placed(p, 150, 120, 62, 120):
        sd_ = rect_d(-13, 0, 26, 120, 3)
        p.path(sd_, "#26262b")
        p.rect(-8, 24, 16, 60, "none", line=GILT, width=1.6)
        p.stroke(smooth([(-4, 36), (3, 42), (-3, 50), (4, 58), (-2, 68)], closed=False), GILT, 1.6)
        p.sheen(sd_, -9, -5, WHITE, .25)
        p.rect(-13, 108, 26, 12, "#121215", r=3, line=False)


@A(B, "seal-stamp", "Seal", word="seal", note="a carved stone seal, its red paste pot and a square red print")
def seal_stamp(p):
    p.shadow(120, 220, y=228, h=10)
    # the print on a sheet
    p.poly([(20, 214), (128, 206), (134, 228), (24, 234)], PAPER, width=2)
    red = "#c4302a"
    p.path(rect_d(42, 208, 28, 22, 1), red, line=False)
    p.path(rect_d(46, 212, 20, 14, 1), "none", line=PAPER, width=1.6)
    p.stroke(dots_d([(52, 217), (60, 221)]), PAPER, 3)
    # the paste pot: round porcelain with red paste
    pc = "#eef1f4"
    flat_ellipse(p, 186, 196, 42, 14, pc, thick=20)
    p.oval(186, 196, 34, 10, red, line=shade(red, -.4), width=2)
    speckle(p, oval_d(186, 196, 34, 10), (152, 186, 220, 206), 14, 1.6, shade(red, .25), seed=2)
    with p.clip(poly([(140, 200), (232, 200), (232, 240), (140, 240)])):
        p.stroke(arc_d(186, 205, 40, 10, 20, 160), "#3f6fb2", 2.4)
    # the stone seal: a tall square column, a carved arch knob on top
    stc = "#8fb59a"
    x, y, w, h, dx, dy = 62, 92, 52, 112, 18, 12
    fd, td, sd = p.box(x, y, w, h, dx, dy, stc)
    p.rect(x, y + h - 8, w, 8, red, line=outline(red), width=2)
    p.poly([(x + w, y + h - 8), (x + w + dx, y + h - 8 - dy), (x + w + dx, y + h - dy), (x + w, y + h)], shade(red, -.2), width=2)
    with p.clip(fd):
        p.stroke(smooth([(x + 8, y + 30), (x + 30, y + 46), (x + 18, y + 70), (x + 40, y + 90)], closed=False), shade(stc, .3), 3, .7)
    knob = smooth([(x + 4, y + 1, 0), (x + 4, y - 26), (x + 18, y - 44), (x + 40, y - 46), (x + 56, y - 34), (x + 62, y - 16), (x + 64, y - 8, 0)], t=.9)
    p.path(knob, shade(stc, .08))
    p.oval(x + 34, y - 20, 9, 8, shade(stc, -.35))
    p.sheen(knob, x + 12, x + 18, WHITE, .4)


@A(B, "wax-seal", "Wax seal", word="seal", note="a poured red wax disc pressed with a signet, two ribbon tails")
def wax_seal(p):
    p.shadow(128, 150, y=232, h=7)
    rib = "#e2c25a"
    for sx in (-1, 1):
        x0, x1 = 128 + sx * 10, 128 + sx * 52
        pts = [(x0 - 15, 140), (x0 + 15, 140), (x1 + 15, 222), (x1 + 4, 214), (x1 - 15, 226)]
        p.poly(pts, rib if sx < 0 else shade(rib, -.1))
        p.stroke(seg(x0 + sx * 2, 150, x1 + sx * 2 - 2, 212), shade(rib, .35), 2, .8)
    wx = "#b6262a"
    d = seal_blob_d(128, 112, 74, seed=5)
    with p.group("translate(3,5)"):
        p.path(d, shade(wx, -.3))
    p.path(d, wx)
    p.oval(128, 112, 52, 52, shade(wx, -.12), line=shade(wx, -.45), width=2.6)
    p.oval(128, 112, 46, 46, "none", line=shade(wx, .2), width=1.4)
    # the signet's device: a six-petalled rosette
    for i in range(6):
        a = math.radians(60 * i)
        p.leaf((128, 112), (128 + 32 * math.cos(a), 112 + 32 * math.sin(a)), 16, shade(wx, .15), line=shade(wx, -.45), width=1.8)
    p.circle(128, 112, 7, shade(wx, .25), line=shade(wx, -.45), width=1.8)
    p.oval(94, 70, 14, 7, shade(wx, .5), rot=-35, line=False, opacity=.7)


@A(B, "diary", "Diary", word="diary", note="a padded little book shut with a strap and a tiny lock")
def diary(p):
    p.shadow(130, 160, y=228, h=9)
    c = "#7a4fa0"
    x, y, w, h = 66, 72, 108, 152
    fd = book_up(p, x, y, w, h, 22, 16, c, r=10)
    with p.clip(fd):
        R = random.Random(3)
        for _ in range(16):
            cx, cy = R.uniform(x, x + w), R.uniform(y, y + h)
            for k in range(5):
                a = math.radians(72 * k)
                p.circle(cx + 4 * math.cos(a), cy + 4 * math.sin(a), 2.6, shade(c, .22), line=False)
            p.circle(cx, cy, 1.8, "#f2c84a", line=False)
    # the strap round the fore-edge and the clasp lock
    sy = y + h * .5
    p.poly([(x + w + 22 * .8, sy - 9 - 13), (x + w + 22 * .8, sy + 9 - 13), (x + w - 2, sy + 9), (x + w - 2, sy - 9)], "#6a3c2a", width=2)
    p.rect(x + w - 34, sy - 9, 36, 18, "#7c4630", r=2)
    dashed(p, seg(x + w - 32, sy - 6, x + w, sy - 6) + seg(x + w - 32, sy + 6, x + w, sy + 6), "#d9b07a", 1.2, "3 2")
    p.rect(x + w - 50, sy - 14, 22, 28, GOLD, r=4)
    p.circle(x + w - 39, sy - 3, 3, "#3a2a10", line=False)
    p.poly([(x + w - 40.5, sy - 2), (x + w - 37.5, sy - 2), (x + w - 37, sy + 6), (x + w - 41, sy + 6)], "#3a2a10", line=False)


@A(B, "newspaper", "Newspaper", word="newspaper", note="a folded broadsheet: masthead bar, headline bars, columns, a photo")
def newspaper(p):
    p.shadow(128, 200, y=226, h=8)
    np_ = "#efeee6"
    with rot(p, 128, 128, -4):
        p.rect(48, 34, 166, 190, shade(np_, -.1))
        d = p.rect(42, 28, 166, 190, np_)
        p.rect(54, 38, 142, 18, "#2b2b2e", r=1, line=False)
        p.rect(54, 60, 142, 2, "#2b2b2e", line=False)
        p.rect(54, 64, 142, 1.2, "#2b2b2e", line=False)
        p.rect(54, 72, 120, 9, "#55565c", r=1, line=False)
        p.rect(54, 85, 80, 9, "#55565c", r=1, line=False)
        # the photo
        ph = p.rect(54, 102, 82, 60, "#b9bcc2", width=1.4, line="#6c6f76")
        with p.clip(ph):
            p.shape([(50, 162, 0), (72, 130), (90, 142), (112, 118), (140, 150), (140, 168, 0)], "#7d828a", line=False)
            p.circle(118, 116, 7, "#e4e5e8", line=False)
        for x0, y0, n in ((144, 104, 11), (54, 172, 4), (144, 172, 4)):
            text_lines(p, x0, x0 + 52, y0, n, 5.5, "#8f9197", 1.8, seed=x0 + y0)
        text_lines(p, 54, 196, 198, 3, 5.5, "#8f9197", 1.8, seed=9)
        p.stroke(seg(140, 100, 140, 214), "#c2c3c6", 1)
        # the fold: the lower half turned under
        p.rect(42, 208, 166, 10, shade(np_, -.06), line=outline(np_))


@A(B, "magazine", "Magazine", word="magazine", note="a glossy cover: a portrait photo, a bold masthead block, cover lines")
def magazine(p):
    p.shadow(130, 180, y=228, h=9)
    with rot(p, 128, 128, 3):
        p.rect(62, 22, 138, 196, "#e9e4dc", r=2)
        d = rect_d(56, 26, 138, 196, 2)
        p.path(d, "#f0a33a")
        with p.clip(d):
            p.rect(56, 26, 138, 196, "#5fb2c8", line=False)
            p.circle(132, 120, 34, "#e8b48c", line="#a6704c", width=2.2)
            p.path(smooth([(96, 112), (104, 80), (132, 70), (162, 80), (170, 112), (162, 100), (130, 92), (102, 104)]), "#4a2e22", line=False)
            p.path(smooth([(70, 230, 0), (84, 176), (108, 160), (132, 168), (156, 160), (180, 176), (196, 230, 0)]), "#e0453a", line="#8c2620", width=2.2)
            p.rect(56, 26, 138, 34, "#d8322e", line=False)
            for yy, ww in ((150, 34), (160, 26), (186, 30)):
                p.rect(64, yy, ww, 6, WHITE, r=2, line=False)
            p.path(star_d(170, 162, 18, 12, .72), YELLOW, line=False)
        p.path(d, "none", line="#3a2a24")
        p.rect(68, 34, 110, 18, WHITE, r=3, line=False)
        p.path(d, "none", line=False)
        p.sheen(d, 120, 134, WHITE, .3, slant=-40)


@A(B, "comic", "Comic", word="comic", note="a comic book: bold panels, an empty speech balloon, a caped hero flying, halftone dots")
def comic(p):
    p.shadow(130, 180, y=228, h=9)
    k = "#1e1e24"
    skin = "#e8b48c"
    with rot(p, 128, 128, -3):
        p.rect(62, 24, 138, 196, "#e7e1d4", r=2)
        p.rect(56, 28, 138, 196, "#fdf7e6", r=2)
        p.rect(62, 34, 126, 30, "#d8322e", line=k, width=2.6)
        p.rect(70, 40, 76, 18, YELLOW, r=3, line=k, width=2)
        cells = [(62, 70, 60, 64, "#7cc8e6"), (126, 70, 62, 64, "#f4b0c0"), (62, 138, 126, 80, "#9fd27a")]
        for x, y, w, h, c in cells:
            cd = p.rect(x, y, w, h, c, line=k, width=2.6)
            with p.clip(cd):
                p.stroke("".join("M%s,%sh0" % (f(xx), f(yy)) for xx in range(x, x + w, 8) for yy in range(y + (xx // 8 % 2) * 4, y + h, 8)), shade(c, -.2), 2.4)
                if c == "#9fd27a":
                    p.path(star_d(150, 178, 34, 12, .7, 8), "#fbe27a", line=False)
                    # the caped hero, flying to the right
                    p.path(smooth([(96, 170, 0), (70, 160), (64, 186), (78, 204, 0), (96, 190), (120, 184, 0)], t=.8), "#d8322e", line=k, width=2.2)
                    p.path(smooth([(100, 176), (138, 170), (142, 182), (104, 190)], t=.8), "#3a5ab0", line=k, width=2.2)
                    p.path(smooth([(104, 188), (80, 198), (74, 206), (82, 208), (108, 196)], t=.8), "#3a5ab0", line=k, width=2.2)
                    p.path(ribbon_d([(136, 174), (160, 166), (176, 160)], 8), "#3a5ab0", line=k, width=2.2)
                    p.circle(179, 159, 6, skin, line=k, width=2)
                    p.circle(146, 166, 9, skin, line=k, width=2.2)
                    p.path(smooth([(138, 162), (146, 155), (155, 160), (148, 162)]), "#3a2a22", line=False)
        # an empty speech balloon in the first panel
        p.path(smooth([(66, 88), (80, 76), (104, 78), (116, 90), (104, 104), (88, 104, 0), (78, 116, 0), (80, 102, 0), (68, 98)]), WHITE, line=k, width=2.2)
        p.stroke(seg(76, 88, 104, 88) + seg(80, 95, 98, 95), "#8a8a90", 2)
        # second panel: someone looking up in surprise, hands raised
        p.path(smooth([(136, 134, 0), (140, 112), (157, 104), (174, 112), (178, 134, 0)], t=.8), "#7b4fa8", line=k, width=2.2)
        for sx in (-1, 1):
            p.path(ribbon_d([(157 + sx * 15, 112), (157 + sx * 24, 98), (157 + sx * 25, 86)], 7), "#7b4fa8", line=k, width=2)
            p.circle(157 + sx * 25, 84, 4.6, skin, line=k, width=1.8)
        p.circle(157, 92, 11, skin, line=k, width=2.2)
        p.path(smooth([(146, 90), (148, 80), (158, 77), (168, 82), (168, 90), (158, 85)]), "#3a2a22", line=False)
        p.stroke(dots_d([(153, 93), (161, 93)]), k, 2.6)
        p.oval(157, 100, 2.6, 3, k, line=False)


@A(B, "poster", "Poster", word="poster", note="a printed poster half unrolled from its roll, its top corner curling")
def poster(p):
    p.shadow(128, 200, y=228, h=9)
    sh = poly([(50, 30), (206, 30), (206, 196), (50, 196)])
    p.path(sh, "#1e3a5e")
    with p.clip(sh):
        p.circle(128, 96, 44, "#f2b83a", line=False)
        for i in range(6):
            p.rect(50, 112 + i * 12, 156, 6, "#f2b83a" if i % 2 else "#e05a3a", line=False, opacity=.9)
        p.shape([(40, 200, 0), (82, 128), (110, 160), (146, 114), (214, 200, 0)], "#152a46", line=False)
        p.rect(64, 168, 128, 12, WHITE, r=3, line=False)
        p.rect(84, 184, 88, 5, WHITE, r=2, line=False, opacity=.8)
    p.path(sh, "none", line="#0f1e33")
    # the top right corner curling forward
    p.path(smooth([(170, 30, 0), (206, 30, 0), (206, 66, 0), (190, 56), (178, 44)], t=.8), "#f4f1ea", line=False)
    p.path(smooth([(170, 30, 0), (206, 66, 0), (196, 50), (184, 36)], t=.8), "#e6e1d6", line="#8a8577", width=2)
    roll_h(p, 128, 204, 168, 14, "#e9e6de", spiral=True)
    p.path(rect_d(52, 189, 152, 4), shade("#e9e6de", -.2), line=False)


@A(B, "bookmark", "Bookmark", word="bookmark", note="a woven ribbon bookmark with a pointed end and a tassel")
def bookmark(p):
    p.shadow(128, 90, y=232, h=6)
    c = "#2f5c8a"
    with rot(p, 128, 128, 12):
        d = poly([(106, 40), (150, 40), (150, 200), (128, 222), (106, 200)])
        p.path(d, c)
        with p.clip(d):
            p.rect(106, 40, 6, 190, GILT, line=False)
            p.rect(144, 40, 6, 190, GILT, line=False)
            for yy in range(60, 200, 26):
                p.path(regular_d(128, yy, 10, 4), "#e7c96b", line=shade(c, -.4), width=1.4)
                p.circle(128, yy, 3, "#b8342e", line=False)
        p.path(d, "none", line=outline(c))
        p.circle(128, 50, 4.5, "#1a2f48", line=GILT, width=2)
        p.tube("M128,50 C120,34 112,26 112,16", "#b8342e", 3, width=1.4)
        p.oval(112, 16, 6, 5, GILT, width=1.6)
        fringe(p, (106, 18), (118, 18), 6, 26, "#b8342e", lean=-.2, w=2)


@A(B, "paper-sheet", "Sheet of paper", word="paper", note="a wrapped ream of paper, one loose sheet on top")
def paper_sheet(p):
    p.shadow(132, 220, y=228, h=10)
    x, y, w, h, dx, dy = 34, 150, 150, 72, 44, 52
    fd, td, sd = p.box(x, y, w, h, dx, dy, "#f6f3ea", top=PAPER, side="#e3ddcf")
    with p.clip(fd):
        p.stroke(" ".join(seg(x, y + k, x + w, y + k) for k in range(4, h, 4)), "#ddd6c6", 1)
    with p.clip(sd):
        p.stroke(" ".join(seg(x + w, y + k, x + w + dx, y + k - dy) for k in range(4, h, 4)), "#cfc7b6", 1)
    band = "#3f6fb2"
    p.rect(x, y + 18, w, 36, band)
    p.poly([(x + w, y + 18), (x + w + dx, y + 18 - dy), (x + w + dx, y + 54 - dy), (x + w, y + 54)], shade(band, -.2))
    p.rect(x + 40, y + 26, 70, 20, WHITE, r=3, width=1.6)
    p.stroke(seg(x + 48, y + 33, x + 100, y + 33) + seg(x + 48, y + 40, x + 88, y + 40), "#9aa0a8", 2)
    # a loose sheet lying turned on the top
    Q = [(x + 14, y - 6), (x + w - 8, y + 4), (x + w + dx - 4, y - dy + 8), (x + dx + 20, y - dy - 6)]
    p.poly(Q, WHITE, line="#9a9384", width=2)
    p.path(poly([Q[2], (Q[2][0] - 26, Q[2][1] + 6), (Q[2][0] - 8, Q[2][1] + 20)]), "#e8e3d6", line="#9a9384", width=1.6)


@A(B, "telegram", "Telegram", word="telegram", note="a telegram form with printed strips of tape pasted on")
def telegram(p):
    p.shadow(128, 210, y=220, h=8)
    form = "#f1e2b2"
    with rot(p, 128, 128, -5):
        d = p.rect(28, 50, 200, 150, form)
        k = "#8a6a3a"
        p.rect(36, 58, 184, 28, "none", line=k, width=1.6)
        p.rect(44, 64, 60, 8, k, line=False, r=1)
        p.rect(44, 76, 40, 4, k, line=False, opacity=.6)
        for xx in (130, 160, 190):
            p.rect(xx, 62, 26, 20, "none", line=k, width=1.2)
        p.stroke(seg(36, 92, 220, 92) + seg(36, 190, 220, 190), k, 1.4)
        R = random.Random(3)
        for i, yy in enumerate((104, 124, 144, 164)):
            ww = 176 if i < 3 else 104
            p.rect(40, yy, ww, 14, WHITE, line="#b7ab88", width=1.2)
            x, parts = 46, []
            while x < 40 + ww - 10:
                L = R.choice((6, 9, 12, 15, 18))
                parts.append("M%s,%sh%s" % (f(x), f(yy + 7), f(L)))
                x += L + 6
            p.stroke(" ".join(parts), "#3a3a40", 3.2)
        p.rect(170, 172, 44, 12, "none", line=k, width=1.2)


@A(B, "cookbook", "Cookbook", word="cookbook", note="an open recipe book: a dish pictured, the steps, a stain on the page")
def cookbook(p):
    p.shadow(128, 220, y=214, h=10)
    P, L, R = open_book(p, 128, 66, 100, 118, "#d0642e", dip=14)
    # left page: a picture of a steaming bowl
    with p.clip(L):
        fr = poly([P(-1, .15, .12), P(-1, .88, .12), P(-1, .88, .6), P(-1, .15, .6)])
        p.path(fr, "#fbe8c8", line="#c7a27a", width=1.6)
        bx, by = P(-1, .52, .44)
        p.path(smooth([(bx - 30, by - 8, 0), (bx + 30, by - 8, 0), (bx + 22, by + 12), (bx, by + 16), (bx - 22, by + 12)], t=.8), "#e0453a", width=2)
        p.oval(bx, by - 8, 30, 6, "#f0c050", line=shade("#e0453a", -.4), width=2)
        for dx_ in (-12, 0, 12):
            p.stroke(smooth([(bx + dx_, by - 14), (bx + dx_ + 4, by - 22), (bx + dx_ - 3, by - 30), (bx + dx_ + 2, by - 38)], closed=False), "#b5bbc2", 2.2)
    page_rows(p, P, -1, .72, .9, 3, seed=8, t0=.15, t1=.88)
    # right page: ingredient bullets and steps
    for i in range(4):
        s = .1 + i * .08
        x, y = P(1, .14, s)
        p.circle(x, y, 2.6, "#d0642e", line=False)
    page_rows(p, P, 1, .1, .34, 4, seed=5, t0=.22, t1=.7)
    page_rows(p, P, 1, .46, .9, 6, seed=6)
    # the stain: a brown ring and a splash
    sx, sy = P(1, .62, .62)
    p.oval(sx, sy, 20, 16, "none", line="#b98a52", width=3, opacity=.55)
    p.oval(sx + 20, sy - 18, 5, 4, "#b98a52", line=False, opacity=.5)
    p.oval(sx + 26, sy - 10, 2.5, 2, "#b98a52", line=False, opacity=.5)


# =========================================================================================================================
# RELIGIOUS AND CEREMONIAL
# =========================================================================================================================
def beam(p, x, y, w, h, dx, dy, wood, seed=0, grain_on=True):
    fd, td, sd = p.box(x, y, w, h, dx, dy, wood)
    if grain_on: grain(p, fd, x, y, x + w, y + h, shade(wood, -.25), n=2 if w < h else 3, vertical=h > w, seed=seed)
    return fd


@A(R_, "cross", "Cross", word="cross", note="a plain wooden cross standing in a mound of earth")
def cross(p):
    p.shadow(128, 190, y=228, h=10)
    wood = "#a8743f"
    dx, dy = 10, 8
    beam(p, 114, 22, 30, 180, dx, dy, wood, seed=1)
    beam(p, 58, 70, 56, 28, dx, dy, wood, seed=2, grain_on=False)
    beam(p, 144, 70, 56, 28, dx, dy, wood, seed=3, grain_on=False)
    p.rect(114, 70, 30, 28, wood, line=False)
    p.stroke(seg(114, 70, 144, 70) + seg(114, 98, 144, 98), outline(wood), STROKE_ := 3)
    p.stroke(seg(116, 72, 142, 72), shade(wood, .18), 1.4)
    p.box(70, 214, 120, 16, 12, 9, STONE)
    p.box(94, 202, 70, 12, 12, 9, shade(STONE, .1))


@A(R_, "crucifix", "Crucifix", word="cross", note="a dark wooden standing cross on a stepped base, a small brass figure")
def crucifix(p):
    p.shadow(128, 150, y=228, h=9)
    wood = "#5e3a24"
    p.box(76, 206, 104, 20, 10, 8, wood)
    p.box(92, 190, 72, 16, 10, 8, shade(wood, .08))
    beam(p, 116, 22, 24, 168, 7, 6, wood, grain_on=False)
    beam(p, 70, 64, 46, 22, 7, 6, wood, grain_on=False)
    beam(p, 140, 64, 46, 22, 7, 6, wood, grain_on=False)
    p.rect(116, 64, 24, 22, wood, line=False)
    p.stroke(seg(116, 64, 140, 64) + seg(116, 86, 140, 86), outline(wood), 3)
    p.rect(119, 34, 18, 11, "#d8c79a", r=1, width=1.6)
    b = "#d9a640"
    ln = shade(b, -.5)
    # arms in a gentle V up to the hands on the crossbar
    p.path(ribbon_d([(92, 70), (108, 80), (122, 88)], 6.5), b, line=ln, width=1.6)
    p.path(ribbon_d([(164, 70), (148, 80), (134, 88)], 6.5), b, line=ln, width=1.6)
    p.circle(91, 70, 3.6, b, line=ln, width=1.4)
    p.circle(165, 70, 3.6, b, line=ln, width=1.4)
    # legs together, knees a little bent, feet
    p.path(smooth([(121, 130), (135, 130), (134, 146), (131, 158), (131, 170), (129, 178, 0), (125, 178, 0), (124, 168), (125, 156), (122, 144)], t=.9), b, line=ln, width=1.6)
    p.stroke(seg(128, 136, 128, 174), shade(b, -.3), 1.2)
    p.path(poly([(123, 176), (131, 176), (133, 182), (121, 182)]), b, line=ln, width=1.4)
    # the torso
    p.path(smooth([(120, 86), (136, 86), (137, 104), (134, 122), (122, 122), (119, 104)], t=.9), b, line=ln, width=1.6)
    p.stroke(seg(122, 98, 134, 98) + seg(123, 106, 133, 106), shade(b, -.3), 1)
    # the loincloth, knotted at the side
    p.path(smooth([(118, 120, 0), (138, 120, 0), (139, 132), (132, 138), (126, 136), (120, 138), (117, 130)], t=.8), "#f0e2bc", line=shade("#f0e2bc", -.5), width=1.5)
    p.path(poly([(137, 122), (143, 132), (139, 136)]), "#f0e2bc", line=shade("#f0e2bc", -.5), width=1.3)
    # the head, inclined to its right shoulder
    p.oval(132, 78, 7, 8.5, b, rot=18, line=ln, width=1.6)
    p.stroke(arc_d(132, 78, 6, 7, 60, 200), shade(b, -.35), 1.4)


@A(R_, "rosary", "Rosary", word="-", note="five decades of ten beads with a larger bead between, a centre medal, the pendant and a small cross")
def rosary(p):
    p.shadow(128, 110, y=238, h=6)
    cx, cy, rx, ry = 128, 84, 82, 62
    n = 55
    slots = [(cx + rx * math.cos(math.radians(90 + 360 * i / n)), cy + ry * math.sin(math.radians(90 + 360 * i / n))) for i in range(n)]
    cord = "#8a8f96"
    p.stroke(poly(slots + [slots[0]], closed=False), cord, 1.4)
    small = [q for i, q in enumerate(slots) if i and i % 11]
    large = [q for i, q in enumerate(slots) if i and i % 11 == 0]
    wb = "#a8703f"
    beads(p, small, 3.7, wb, width=1.2)
    beads(p, large, 5.8, SILVER, width=1.4)
    mx, my = slots[0]
    p.stroke(seg(mx, my, mx, 214), cord, 1.4)
    p.path(oval_d(mx, my + 2, 8, 10), SILVER, width=1.6)
    p.circle(mx, my + 2, 3.4, shade(SILVER, -.2), line=False)
    beads(p, [(mx, 160), (mx, 182), (mx, 190), (mx, 198)], 3.7, wb, width=1.2)
    beads(p, [(mx, 170), (mx, 208)], 5.4, SILVER, width=1.4)
    cr = rect_d(mx - 4, 214, 8, 26, 1) + " " + rect_d(mx - 11, 220, 22, 7, 1)
    p.path(cr, SILVER, line=shade(SILVER, -.5), width=1.6)


@A(R_, "chalice", "Chalice", word="cup", note="a gold chalice: a wide cup, a jewelled knop, a broad foot")
def chalice(p):
    p.shadow(128, 150, y=228, h=10)
    g = "#e0b13a"
    foot = [(196, 18), (206, 34), (216, 56), (224, 62)]
    fd = lathe_d([(184, 10)] + foot, 128, .28)
    p.path(fd, g)
    with p.clip(fd):
        p.path(band_d([(184, 10)] + foot, 128, .4, 1.3, .28), shade(g, -.22), line=False)
        p.path(band_d([(184, 10)] + foot, 128, -.6, -.4, .28), shade(g, .5), line=False, opacity=.8)
    stem = rect_d(119, 120, 18, 70, 4)
    p.path(stem, g)
    p.sheen(stem, 121, 125, WHITE, .5)
    p.rect(129, 120, 8, 70, shade(g, -.2), line=False)
    p.path(stem, "none", line=outline(g))
    p.oval(128, 150, 22, 15, g)
    with p.clip(oval_d(128, 150, 22, 15)):
        p.rect(132, 130, 30, 40, shade(g, -.2), line=False)
    for x, c in ((116, "#c0283a"), (128, "#2c5ab0"), (140, "#c0283a")):
        p.circle(x, 150, 4.4, c, width=1.4)
    p.oval(128, 124, 14, 5, g)
    prof = [(40, 56), (70, 52), (100, 36), (122, 10)]
    v = vessel(p, prof, g, tilt=.24, inside=shade(g, -.35), contents="#7a1a2a", depth=.4)
    with p.clip(v["d"]):
        p.rect(60, 56, 140, 7, shade(g, -.3), line=False)
    for x, c in ((98, "#2c5ab0"), (128, "#c0283a"), (158, "#2c5ab0")):
        p.circle(x, 72, 5, c, width=1.4)
        p.circle(x - 1.5, 70.5, 1.4, WHITE, line=False)


@A(R_, "icon", "Icon", word="icon", note="a gilded panel painting: a haloed figure on gold leaf, a raised frame")
def icon(p):
    p.shadow(130, 170, y=228, h=9)
    wood = "#7a3e22"
    x, y, w, h, dx, dy = 58, 30, 134, 192, 10, 8
    p.box(x, y, w, h, dx, dy, wood)
    gold = "#e1b54a"
    inner = p.rect(x + 14, y + 14, w - 28, h - 28, gold, line=shade(wood, -.4))
    cx = x + w / 2
    with p.clip(inner):
        p.circle(cx, y + 64, 44, shade(gold, .15), line=shade(gold, -.4), width=2)
        p.stroke(oval_d(cx, y + 64, 38, 38), shade(gold, -.25), 1.4)
        robe = "#8c2b2a"
        p.path(smooth([(cx - 58, y + h, 0), (cx - 52, y + 124), (cx - 34, y + 74), (cx - 16, y + 48), (cx + 16, y + 48), (cx + 34, y + 74), (cx + 52, y + 124), (cx + 58, y + h, 0)], t=.9), robe)
        p.path(smooth([(cx - 22, y + 100), (cx, y + 92), (cx + 22, y + 100), (cx + 26, y + h), (cx - 26, y + h)]), "#2a4a8a", line=False)
        p.stroke(smooth([(cx - 50, y + 130), (cx - 30, y + 106), (cx - 20, y + 96)], closed=False) + " " + smooth([(cx + 50, y + 130), (cx + 30, y + 106), (cx + 20, y + 96)], closed=False), gold, 2.4)
        face = oval_d(cx, y + 74, 17, 22)
        p.path(face, "#c99a6a", line="#6a4024", width=2)
        for sx in (-1, 1):
            ex = cx + sx * 7
            p.path(smooth([(ex - 5, y + 71, 0), (ex, y + 67.5), (ex + 5, y + 71, 0), (ex, y + 73)], t=.9), "#f2e6cc", line="#3a2418", width=1.2)
            p.circle(ex, y + 70.6, 2, "#2a1a10", line=False)
            p.stroke(arc_d(ex, y + 67, 6, 3.4, 200, 340), "#3a2418", 1.6)
        p.stroke(seg(cx, y + 72, cx - 1, y + 82) + seg(cx - 4, y + 88, cx + 4, y + 88), "#6a4024", 1.6)
        p.stroke(arc_d(cx, y + 62, 20, 22, 200, 340), "#3a2418", 1.6)
        for sx in (-1, 1):
            p.path(star_d(cx + sx * 36, y + 120, 5, 8, .45), gold, line=False)
    p.path(inner, "none", line=shade(wood, -.4))


@A(R_, "censer", "Censer", word="incense", note="a thurible swinging on three chains, smoke from its pierced lid")
def censer(p):
    p.shadow(140, 100, y=232, h=6)
    b = "#c99a3a"
    with rot(p, 128, 16, -10):
        p.circle(128, 14, 7, "none", line=outline(b), width=5)
        p.circle(128, 14, 7, "none", line=b, width=2.6)
        p.path(smooth([(108, 30, 0), (148, 30, 0), (140, 22), (116, 22)], t=.9), b, width=2)
        for x in (86, 170):
            chain(p, [(128 + (x - 128) * .25, 30), (x, 172)], shade(b, -.1), link=6.5, w=1.4)
        chain(p, [(128, 30), (128, 100)], shade(b, -.1), link=6.5, w=1.4)
        prof = [(172, 46), (188, 40), (206, 22)]
        bowl = lathe_d(prof, 128, .25)
        p.rect(108, 204, 40, 14, b, r=3)
        p.path(bowl, b)
        with p.clip(bowl):
            p.path(band_d(prof, 128, .4, 1.3, .25), shade(b, -.22), line=False)
            p.path(band_d(prof, 128, -.7, -.5, .25), shade(b, .45), line=False, opacity=.8)
        dome = smooth([(84, 172, 0), (86, 146), (100, 120), (128, 108), (156, 120), (170, 146), (172, 172, 0)], t=.9)
        p.path(dome, b)
        with p.clip(dome):
            p.path(smooth([(140, 100), (190, 120), (190, 180), (150, 180), (156, 140)]), shade(b, -.2), line=False)
            p.oval(106, 134, 6, 14, shade(b, .45), rot=30, line=False, opacity=.8)
        for (hx, hy) in ((112, 136), (128, 130), (144, 136), (100, 156), (118, 154), (138, 154), (156, 156)):
            p.path(rpoly_d([(hx - 5, hy + 4), (hx, hy - 5), (hx + 5, hy + 4)], 1.5), "#3a2a14", line=False)
        p.oval(128, 172, 46, 9, shade(b, -.08), width=2.4)
        for x in (86, 170):
            p.circle(x, 172, 4.5, b, width=1.6)
        p.circle(128, 104, 7, b, width=2)
    p.stroke(smooth([(110, 150), (96, 128), (104, 106), (84, 84), (90, 62)], closed=False), "#b5bbc2", 5, .7)
    p.stroke(smooth([(188, 138), (204, 118), (196, 98), (214, 78), (208, 58)], closed=False), "#b5bbc2", 5, .7)


@A(R_, "altar-candles", "Altar", three_d="items/furniture/altar-table", word="altar", note="an altar draped in white with a coloured frontal, two candles")
def altar_candles(p):
    p.shadow(128, 230, y=230, h=9)
    x, y, w, h, dx, dy = 22, 140, 190, 88, 24, 18
    stone = "#cfc5b2"
    p.box(x, y, w, h, dx, dy, stone)
    cloth = "#f7f4ec"
    p.poly([(x - 4, y - 2), (x + dx - 4, y - dy - 2), (x + w + dx + 4, y - dy - 2), (x + w + 4, y - 2)], cloth, width=2.4)
    p.poly([(x + w + 4, y - 2), (x + w + dx + 4, y - dy - 2), (x + w + dx + 4, y - dy + 30), (x + w + 4, y + 34)], shade(cloth, -.12), width=2.4)
    cd = p.path(smooth([(x - 4, y - 2, 0), (x + w + 4, y - 2, 0), (x + w + 4, y + 34, 0), (x + w * .75, y + 38), (x + w * .5, y + 34), (x + w * .25, y + 38), (x - 4, y + 34, 0)], t=.6), cloth)
    fr = "#3f7a4a"
    fd = p.rect(x + 54, y + 34, 82, h - 34, fr)
    with p.clip(fd):
        p.rect(x + 54, y + 34, 82, 8, GILT, line=False)
        p.rect(x + 58, y + 34, 5, h, GILT, line=False)
        p.rect(x + 127, y + 34, 5, h, GILT, line=False)
    fringe(p, (x + 56, y + h - 4), (x + 134, y + h - 4), 12, 6, GILT, w=2)
    p.path(regular_d(x + 95, y + 70, 12, 4), GILT, line=shade(GILT, -.4), width=1.6)
    for cx in (x + 40 + dx * .5, x + w - 30 + dx * .5):
        sy = y - dy * .5
        p.path(profile_d(cx, sy - 42, sy, [(0, 12), (.15, 5), (.5, 4), (.65, 7), (.8, 4), (1, 16)]), BRASS)
        p.oval(cx, sy - 42, 12, 3.6, BRASS, width=2)
        candle(p, cx, sy - 92, sy - 42, 14)
    # a small book on the cloth
    p.poly([(112, 130), (146, 130), (152, 122), (118, 122)], "#8c2b2a", width=2)
    p.poly([(114, 126), (132, 125), (132, 118), (116, 119)], PAPER, width=1.4)
    p.poly([(132, 125), (150, 126), (148, 119), (132, 118)], PAPER, width=1.4)


@A(R_, "reliquary", "Reliquary", word="reliquary", note="a gilded house-shaped shrine box with enamel panels, gems and a crest")
def reliquary(p):
    p.shadow(128, 210, y=228, h=10)
    g = "#dcac3e"
    x, y, w, h, dx, dy = 48, 140, 136, 72, 36, 22
    H = 58
    for fx in (x + 6, x + w - 18, x + w + dx - 16):
        p.rect(fx, y + h - (dy if fx > x + w else 0) - 2, 12, 16, shade(g, -.15), r=2)
    gab = poly([(x + w, y), (x + w + dx / 2, y - dy / 2 - H), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)])
    p.path(gab, shade(g, -.22))
    rf = poly([(x - 6, y + 2), (x + w + 4, y + 2), (x + w + dx / 2 + 2, y - dy / 2 - H), (x + dx / 2 - 4, y - dy / 2 - H)])
    p.path(rf, shade(g, .1))
    fd = p.rect(x, y, w, h, g)
    enamel = "#2a5aa0"
    for i in range(4):
        cx = x + 10 + i * 31
        a = p.path(smooth([(cx, y + h - 8, 0), (cx, y + 22), (cx + 12, y + 10), (cx + 24, y + 22), (cx + 24, y + h - 8, 0)], t=.9), enamel, line=shade(g, -.45), width=2)
        p.circle(cx + 12, y + 30, 5, "#e8e2d0", line=shade(g, -.45), width=1.4)
        p.path(smooth([(cx + 5, y + h - 8, 0), (cx + 6, y + 44), (cx + 12, y + 38), (cx + 18, y + 44), (cx + 19, y + h - 8, 0)]), "#c0283a", line=False)
    with p.clip(rf):
        for i in range(5):
            u = (i + .5) / 5
            qx = x - 6 + (w + 10) * u + (dx / 2) * .5
            p.circle(qx, y - dy / 4 - H / 2, 6, ["#c0283a", "#2a8a5a", "#2a5aa0"][i % 3], line=shade(g, -.45), width=1.4)
        p.stroke(seg(x - 6, y - 10, x + w + 10, y - 10), shade(g, -.35), 2)
    p.path(rf, "none", line=outline(g))
    with p.clip(gab):
        p.circle(x + w + dx / 2, y + 10, 10, enamel, line=shade(g, -.45), width=1.6)
    # the crest along the ridge
    x0, x1, yr = x + dx / 2 - 4, x + w + dx / 2 + 2, y - dy / 2 - H
    p.rect(x0, yr - 6, x1 - x0, 6, g, r=2, width=2)
    p.stroke(dots_d([(x0 + (x1 - x0) * i / 8, yr - 10) for i in range(9)]), outline(g), 9)
    p.stroke(dots_d([(x0 + (x1 - x0) * i / 8, yr - 10) for i in range(9)]), g, 6)
    for xx in (x0, x1):
        p.circle(xx, yr - 14, 7, g, width=2)


@A(R_, "menorah", "Menorah", word="-", note="a seven-branched lampstand, front view, its cups lit")
def menorah(p):
    p.shadow(128, 120, y=230, h=8)
    g = "#d9a43a"
    top = 84
    p.path(smooth([(86, 228, 0), (100, 214), (116, 206), (140, 206), (156, 214), (170, 228, 0)], t=.9), g)
    p.rect(92, 222, 72, 8, shade(g, -.15), r=2)
    for r in (78, 52, 26):
        p.tube(arc_d(128, top, r, r * .92, 0, 180), g, 8, width=2)
    p.tube(seg(128, top, 128, 208), g, 10, width=2)
    for r in (78, 52, 26):   # knops along each branch
        for a in (45, 135):
            p.circle(128 + r * math.cos(math.radians(a)), top + r * .92 * math.sin(math.radians(a)), 5.5, g, width=1.6)
    for yy in (120, 150, 180):
        p.oval(128, yy, 9, 5, g, width=1.6)
    for k in range(-3, 4):
        x = 128 + k * 26
        p.path(poly([(x - 10, top - 10), (x + 10, top - 10), (x + 5, top + 2), (x - 5, top + 2)]), g, width=2)
        p.oval(x, top - 10, 10, 3, shade(g, -.25), width=1.6)
        p.shape([(x, top - 12, 0), (x - 6, top - 22), (x, top - 40, 0), (x + 6, top - 22)], "#f7a22c", width=1.6)
        p.shape([(x, top - 14, 0), (x - 3, top - 22), (x, top - 32, 0), (x + 3, top - 22)], "#fbe27a", line=False)
    p.sheen(rect_d(123, top, 10, 124), 124, 127, WHITE, .5)


@A(R_, "torah-scroll", "Torah scroll", note="a scroll wound on two upright wooden rollers, open on a column of writing")
def torah_scroll(p):
    p.shadow(128, 200, y=230, h=9)
    wood = "#7a4a2a"
    parch = "#efdcae"
    for cx in (80, 176):
        rod(p, (cx, 20), (cx, 226), 11, wood)
        p.circle(cx, 22, 9, wood, width=2)
        p.oval(cx, 196, 34, 8, wood)
        p.rect(cx - 8, 214, 16, 14, shade(wood, .1), r=3)
    p.rect(104, 74, 48, 112, parch, line=shade(parch, -.45))
    text_lines(p, 110, 146, 84, 18, 5.6, "#3a2c20", 1.8, seed=4, last=.7)
    for cx, s in ((80, -1), (176, 1)):
        body = rect_d(cx - 28, 66, 56, 128, (10, 10, 10, 10))
        p.path(body, parch)
        with p.clip(body):
            p.rect(cx + (4 if s > 0 else -28), 60, 24, 140, shade(parch, -.1), line=False)
            p.rect(cx - 16, 60, 7, 140, shade(parch, .4), line=False, opacity=.7)
        p.path(body, "none", line=shade(parch, -.45))
        p.oval(cx, 64, 34, 8, wood)
        p.oval(cx, 62, 26, 5, shade(wood, .2), line=False)
        p.oval(cx, 196, 34, 8, wood)
        p.rect(cx - 6, 38, 12, 24, wood, r=2)
        p.oval(cx, 38, 9, 4, shade(wood, .15), width=2)


@A(R_, "prayer-rug", "Prayer rug", word="prayer", note="a knotted rug with a pointed-arch niche, borders and fringes")
def prayer_rug(p):
    p.shadow(128, 160, y=236, h=6)
    red, navy, cream = "#a8282e", "#23345e", "#efe2c2"
    x, y, w, h = 58, 28, 140, 196
    fringe(p, (x + 4, y + 2), (x + w - 4, y + 2), 18, -12, cream, w=2)
    fringe(p, (x + 4, y + h - 2), (x + w - 4, y + h - 2), 18, 12, cream, w=2)
    d = p.rect(x, y, w, h, navy)
    with p.clip(d):
        dashed(p, rect_d(x + 6, y + 6, w - 12, h - 12), cream, 3, "3 5")
        p.rect(x + 14, y + 14, w - 28, h - 28, red, line=shade(red, -.5), width=2)
        cx = x + w / 2
        nic = smooth([(x + 26, y + h - 26, 0), (x + 26, y + 84), (cx - 30, y + 58), (cx, y + 32, 0), (cx + 30, y + 58), (x + w - 26, y + 84), (x + w - 26, y + h - 26, 0)], t=.8)
        p.path(nic, "#c8443a", line=GILT, width=2.4)
        p.stroke(seg(cx, y + 40, cx, y + 70), GILT, 1.4)
        p.path(smooth([(cx - 8, y + 70), (cx + 8, y + 70), (cx + 5, y + 86), (cx - 5, y + 86)]), GILT, width=1.4)
        for row in range(5):
            for k in range(-1, 2):
                p.path(regular_d(cx + k * 30, y + 112 + row * 18 + (abs(k) * 9), 6, 4), cream if (row + k) % 2 else GILT, line=False)
        for yy in range(y + 20, y + h - 16, 14):
            p.path(regular_d(x + 10, yy, 3.4, 4), GILT, line=False)
            p.path(regular_d(x + w - 10, yy, 3.4, 4), GILT, line=False)
    p.path(d, "none", line=outline(navy))


@A(R_, "prayer-beads", "Prayer beads", word="prayer", note="a tasbih: a string of round beads with marker beads and a tassel")
def prayer_beads(p):
    p.shadow(128, 120, y=236, h=6)
    pts = loop_pts(128, 100, 74, 74, 40, 104, 436)
    col = "#2f8a6a"
    p.stroke(poly(pts, closed=False), "#c9a24a", 1.6)
    marks = {13, 26}
    beads(p, [q for i, q in enumerate(pts[1:-1]) if i not in marks], 7.2, col, width=1.6)
    beads(p, [q for i, q in enumerate(pts[1:-1]) if i in marks], 8, "#c9a24a", width=1.6)
    p.stroke(poly([pts[0], (128, 176), pts[-1]], closed=False), "#c9a24a", 1.6)
    p.path(capsule_d((128, 176), (128, 200), 13, 10), col, width=1.8)
    p.stroke(seg(124, 180, 124, 194), shade(col, .5), 2.4, .8)
    p.rect(122, 200, 12, 6, "#c9a24a", r=2, width=1.6)
    fringe(p, (120, 206), (136, 206), 9, 28, "#c9a24a", w=2.2)


@A(R_, "prayer-wheel", "Prayer wheel", word="prayer", note="a hand prayer wheel: an embossed drum spinning on a wooden handle, a weight on a chain")
def prayer_wheel(p):
    p.shadow(128, 110, y=232, h=7)
    wood = "#8a4e2a"
    rod(p, (128, 140), (128, 230), 14, wood, w1=16)
    p.rect(118, 140, 20, 10, BRASS, r=3)
    cu = "#c97a3e"
    prof = [(52, 40), (148, 40)]
    d = lathe_d(prof, 128, .28)
    p.path(d, cu)
    with p.clip(d):
        p.path(band_d(prof, 128, .45, 1.3, .28), shade(cu, -.22), line=False)
        p.path(band_d(prof, 128, -.7, -.5, .28), shade(cu, .45), line=False, opacity=.8)
        for yy in (62, 138):
            p.path(band_d([(yy - 6, 40), (yy + 6, 40)], 128, -1.2, 1.2, .28), BRASS, line=False)
            p.stroke(dots_d([(128 + 40 * math.cos(math.radians(a)), yy + 11 * math.sin(math.radians(a))) for a in range(15, 180, 22)]), shade(BRASS, -.4), 3)
        for k in range(-2, 3):
            ex = 128 + k * 17
            p.path(regular_d(ex, 100, 10, 4), BRASS, line=shade(cu, -.45), width=1.4)
            p.circle(ex, 100, 3, "#c0283a", line=False)
    p.path(d, "none", line=outline(cu))
    p.oval(128, 52, 40, 11, shade(cu, .1))
    p.oval(128, 52, 14, 4, BRASS, width=1.6)
    p.path(poly([(124, 48), (132, 48), (128, 22)]), BRASS, width=1.8)
    p.circle(128, 22, 4, BRASS, width=1.4)
    chain(p, [(168, 110), (196, 128)], IRON, link=6, w=1.4)
    p.circle(200, 132, 8, IRON)
    p.circle(197, 129, 2.4, shade(IRON, .5), line=False)


@A(R_, "buddha-statue", "Buddha statue", word="statue", note="a seated gilt figure in meditation on a lotus base, a halo behind")
def buddha_statue(p):
    p.shadow(128, 200, y=230, h=10)
    g = "#d9a640"
    gd = shade(g, -.2)
    p.circle(128, 70, 56, shade(g, .3), line=shade(g, -.35), width=2)
    p.circle(128, 70, 46, "none", line=shade(g, .05), width=2)
    # lotus base
    p.rect(54, 214, 148, 14, gd, r=4)
    # crossed legs
    p.path(smooth([(44, 206), (60, 180), (100, 170), (128, 176), (156, 170), (196, 180), (212, 206), (170, 214), (128, 210), (86, 214)], t=.9), g)
    p.stroke(smooth([(70, 200), (100, 188), (128, 192), (156, 188), (186, 200)], closed=False), gd, 2.4)
    for i in range(9):
        x = 58 + i * 17.5
        p.leaf((x + 2, 222), (x + 2, 200), 20, shade(g, .1) if i % 2 else shade(g, -.06), width=2)
    # torso and robe
    body = smooth([(88, 180, 0), (84, 136), (90, 112), (108, 100), (148, 100), (166, 112), (172, 136), (168, 180, 0)], t=.9)
    p.path(body, g)
    with p.clip(body):
        p.path(poly([(150, 96), (180, 96), (180, 190), (110, 190)]), gd, line=False)
        p.stroke(smooth([(104, 104), (124, 132), (150, 160), (166, 176)], closed=False), shade(g, -.35), 2)
    p.path(body, "none", line=outline(g))
    # hands in the lap
    p.path(smooth([(104, 176), (128, 166), (152, 176), (140, 186), (116, 186)], t=.9), shade(g, .12))
    # head: hair of little curls, a topknot, long ears, closed eyes
    p.path(rect_d(118, 90, 20, 14, 4), g)
    for sx in (-1, 1):
        p.path(smooth([(128 + sx * 22, 58), (128 + sx * 30, 64), (128 + sx * 30, 88), (128 + sx * 25, 96), (128 + sx * 21, 84)]), g)
    p.path(smooth([(128, 26), (142, 34), (152, 56), (150, 80), (140, 94), (128, 98), (116, 94), (106, 80), (104, 56), (114, 34)], t=.9), g)
    hair = smooth([(104, 58), (108, 38), (128, 28), (148, 38), (152, 58), (140, 50), (128, 48), (116, 50)], t=.9)
    p.path(hair, "#3a4a8a")
    p.stroke(dots_d([(108 + i * 6.5, 40 + abs(i - 3.5) * 2.2) for i in range(8)] + [(110 + i * 6, 49) for i in range(7)]), "#5a6ab0", 3)
    p.path(oval_d(128, 26, 8, 8), "#3a4a8a")
    p.stroke(arc_d(118, 66, 6, 4, 20, 160) + " " + arc_d(138, 66, 6, 4, 20, 160), shade(g, -.5), 2)
    p.stroke(seg(128, 68, 126, 80) + " " + arc_d(128, 82, 6, 3, 20, 160), shade(g, -.45), 1.8)
    p.circle(128, 58, 1.8, shade(g, -.45), line=False)
    p.sheen(body, 96, 104, WHITE, .35)


@A(R_, "idol", "Idol", word="idol", note="an ancient Cycladic-style marble figurine: lyre-shaped head, folded arms, on a museum mount")
def idol(p):
    p.shadow(128, 120, y=230, h=8)
    m = "#ece8de"
    ln = "#8a8578"
    md = shade(m, -.1)
    p.box(92, 216, 72, 12, 10, 7, "#3a3536")
    p.rect(124, 204, 8, 12, IRON, width=1.6)
    body = smooth([(120, 54, 0), (136, 54, 0), (137, 64), (168, 74), (166, 86), (150, 120), (152, 150), (146, 176), (140, 198), (134, 206, 0),
                   (128, 200, 0), (122, 206, 0), (116, 198), (110, 176), (104, 150), (106, 120), (90, 86), (88, 74), (119, 64)], t=.8)
    p.path(body, m, line=ln)
    with p.clip(body):
        p.rect(136, 40, 40, 180, md, line=False)
        p.stroke(seg(128, 142, 128, 200), ln, 1.8)
        p.stroke(seg(114, 172, 122, 170) + seg(134, 170, 142, 172), ln, 1.4)
        p.stroke(smooth([(112, 128), (128, 140), (144, 128)], closed=False), ln, 1.4)
        # folded arms: the right forearm under the left
        p.path(rect_d(100, 102, 58, 9, 4.5), md, line=ln, width=1.6)
        p.path(rect_d(98, 113, 60, 9, 4.5), m, line=ln, width=1.6)
        p.stroke(" ".join(seg(150 + k * 3, 103, 150 + k * 3, 110) for k in range(2)), ln, 1)
    p.path(body, "none", line=ln)
    # the head: lyre-shaped, tilted back, only the nose carved
    head = smooth([(110, 22), (128, 16), (148, 20), (150, 34), (140, 54), (128, 58), (116, 54), (108, 34)], t=.9)
    p.path(head, m, line=ln)
    with p.clip(head):
        p.rect(136, 10, 30, 60, md, line=False)
    p.path(head, "none", line=ln)
    p.path(poly([(126, 26), (131, 26), (133, 44), (124, 44)]), shade(m, .3), line=ln, width=1.6)


def ovoid_d(cx, cy, w, h):
    """the Northwest Coast formline ovoid: a rounded box, its top swelling, its bottom drawn in a little"""
    return smooth([(cx - w / 2, cy + h * .15), (cx - w * .38, cy - h * .45), (cx, cy - h / 2), (cx + w * .38, cy - h * .45), (cx + w / 2, cy + h * .15),
                   (cx + w * .3, cy + h / 2), (cx, cy + h * .38), (cx - w * .3, cy + h / 2)], t=.9)


def nwc_eye(p, cx, cy, w, h, blk, flip=1):
    p.path(ovoid_d(cx, cy, w, h), blk, line=False)
    p.path(smooth([(cx - w * .36, cy + h * .05, 0), (cx, cy - h * .3), (cx + w * .36, cy + h * .05, 0), (cx, cy + h * .25)], t=.9), WHITE, line=False)
    p.circle(cx + flip * w * .05, cy, h * .2, blk, line=False)


@A(R_, "totem-pole", "Totem pole", note="a carved cedar pole in Northwest Coast style: a thunderbird with spread wings over a bear and a human figure, formline ovoid eyes")
def totem_pole(p):
    p.shadow(128, 140, y=230, h=8)
    cedar, red, blk, teal = "#a8683a", "#b8342a", "#232226", "#2f8f8a"
    p.box(84, 214, 88, 14, 10, 7, shade(cedar, -.3))
    pole = rect_d(96, 40, 64, 176, (8, 8, 0, 0))
    p.path(pole, cedar)
    with p.clip(pole):
        p.rect(142, 40, 30, 180, shade(cedar, -.18), line=False)
        # the bear: ears, ovoid eyes, a broad snout with nostrils, a wide flat mouth with red lips
        p.stroke(seg(96, 98, 160, 98), blk, 3)
        for sx in (-1, 1):
            p.path(ovoid_d(128 + sx * 24, 104, 16, 10), red, line=blk, width=2)
            p.path(smooth([(128 + sx * 6, 114), (128 + sx * 30, 110), (128 + sx * 32, 118)], closed=False), "none", line=blk, width=3.4)
            nwc_eye(p, 128 + sx * 16, 124, 22, 12, blk, -sx)
        p.path(rect_d(116, 128, 24, 16, (6, 6, 8, 8)), shade(cedar, .1), line=blk, width=2)
        p.stroke(dots_d([(122, 140), (134, 140)]), blk, 4)
        p.path(smooth([(102, 152), (128, 148), (154, 152), (150, 162), (128, 166), (106, 162)], t=.9), red, line=blk, width=2)
        p.path(smooth([(110, 155), (128, 153), (146, 155), (128, 159)], t=.9), blk, line=False)
        # the human figure: ovoid eyes, a straight nose, a flat mouth, hands on the belly
        p.stroke(seg(96, 170, 160, 170), blk, 3)
        for sx in (-1, 1):
            p.path(smooth([(128 + sx * 4, 176), (128 + sx * 26, 174), (128 + sx * 27, 180), (128 + sx * 6, 181)], t=.8), teal, line=blk, width=1.8)
            nwc_eye(p, 128 + sx * 15, 187, 18, 10, blk, -sx)
            p.path(ovoid_d(128 + sx * 22, 206, 18, 12), cedar, line=blk, width=2)
            p.stroke(" ".join(seg(128 + sx * (16 + k * 4), 201, 128 + sx * (16 + k * 4), 211) for k in range(3)), blk, 1.4)
        p.path(poly([(125, 184), (131, 184), (133, 197), (123, 197)]), shade(cedar, .1), line=blk, width=1.6)
        p.path(rect_d(114, 200, 28, 7, 3.5), red, line=blk, width=1.8)
    p.path(pole, "none", line=outline(cedar))
    # top: the thunderbird
    for sx in (-1, 1):
        wing = smooth([(128 + sx * 26, 46, 0), (128 + sx * 50, 34), (128 + sx * 96, 22, 0), (128 + sx * 92, 38), (128 + sx * 100, 46, 0),
                       (128 + sx * 88, 56), (128 + sx * 92, 66, 0), (128 + sx * 60, 68), (128 + sx * 26, 72, 0)], t=.7)
        p.path(wing, teal)
        with p.clip(wing):
            p.path(ovoid_d(128 + sx * 48, 54, 30, 18), blk, line=False)
            p.path(ovoid_d(128 + sx * 48, 55, 18, 9), teal, line=False)
            p.stroke(" ".join(seg(128 + sx * k, 30, 128 + sx * (k - 6), 76) for k in (72, 82, 92)), blk, 2.4)
    hd = smooth([(106, 74, 0), (104, 36), (128, 16), (152, 36), (150, 74, 0)], t=.9)
    p.path(hd, cedar)
    for sx in (-1, 1):
        nwc_eye(p, 128 + sx * 12, 40, 18, 11, blk, -sx)
    p.path(smooth([(116, 50, 0), (140, 50, 0), (142, 62), (132, 74), (126, 96, 0), (124, 74), (114, 62)], t=.8), red, line=blk, width=2)
    p.stroke(smooth([(118, 62), (128, 66), (138, 62)], closed=False), blk, 2)
    p.path(smooth([(110, 26), (128, 14), (146, 26), (128, 24)]), blk, line=False)


@A(R_, "ankh", "Ankh", note="the looped cross of ancient Egypt in gold, front view")
def ankh(p):
    p.shadow(128, 90, y=232, h=7)
    g = "#e0b13a"
    loop = smooth([(116, 92, 0), (98, 70), (92, 46), (104, 22), (128, 14), (152, 22), (164, 46), (158, 70), (140, 92, 0)], t=.9)
    hole = smooth([(128, 78), (114, 62), (110, 44), (118, 30), (128, 27), (138, 30), (146, 44), (142, 62)], t=.9)
    d = (loop + " " + poly([(46, 92), (210, 92), (210, 120), (46, 120)]) + " " + hole)
    shape_ = smooth([(116, 90, 0), (98, 70), (92, 46), (104, 22), (128, 14), (152, 22), (164, 46), (158, 70), (140, 90, 0),
                     (204, 88, 0), (212, 106), (204, 124, 0), (140, 120, 0), (154, 224, 0), (102, 224, 0), (116, 120, 0), (52, 124, 0), (44, 106), (52, 88, 0)], t=.9)
    eo(p, shape_ + " " + hole, g)
    with p.clip(shape_):
        p.rect(132, 0, 100, 240, shade(g, -.18), line=False)
        p.rect(104, 120, 6, 104, shade(g, .4), line=False, opacity=.7)
    eo(p, shape_ + " " + hole, "none")
    p.path(hole, "none", line=outline(g))
    p.stroke(seg(56, 98, 196, 98), shade(g, .45), 2.4, .8)


@A(R_, "dreamcatcher", "Dreamcatcher", note="a wrapped willow hoop with a woven web, a bead, and feathers on hanging strings")
def dreamcatcher(p):
    p.shadow(128, 90, y=240, h=5)
    cx, cy, r = 128, 86, 58
    p.stroke(seg(cx, 10, cx, cy - r), "#8a5a34", 2)
    p.circle(cx, 10, 4, "none", line="#8a5a34", width=2)
    # the web: rings of a spiral net
    web = []
    n = 9
    for k, kr in enumerate((1, .74, .5, .3, .14)):
        pts = [(cx + r * kr * math.cos(math.radians(360 * i / n - 90 + k * 20)), cy + r * kr * math.sin(math.radians(360 * i / n - 90 + k * 20))) for i in range(n)]
        web.append(pts)
    parts = []
    for a, b in zip(web, web[1:]):
        for i in range(n):
            parts.append(seg(*a[i], *b[i])); parts.append(seg(*b[i], *a[(i + 1) % n]))
    p.stroke(" ".join(parts), "#b89a6a", 1.6)
    p.circle(cx, cy, 5, "#2f8a8a", width=1.6)
    p.circle(cx + 20, cy - 10, 3.5, "#c8443a", width=1.4)
    hoop = oval_d(cx, cy, r, r)
    p.path(hoop, "none", line=outline("#8a5a34"), width=11)
    p.path(hoop, "none", line="#a8703f", width=7)
    dashed(p, hoop, "#6a3e22", 2.2, "2 6")
    for i, (x0, len_, fc) in enumerate(((cx - 40, 66, "#f2efe6"), (cx, 92, "#d8a050"), (cx + 40, 66, "#f2efe6"))):
        y0 = cy + math.sqrt(max(0, r * r - (x0 - cx) ** 2))
        p.stroke(seg(x0, y0, x0, y0 + len_ - 46), "#8a5a34", 1.8)
        beads(p, [(x0, y0 + 12), (x0, y0 + 22)], 4, ["#2f8a8a", "#c8443a", "#2f8a8a"][i], width=1.4)
        dd, sh = feather_d((x0, y0 + len_ - 50), 92, 70, 26, bend=.05, n=9, seed=i)
        p.path(dd, fc, line=shade(fc, -.45), width=1.8)
        with p.clip(dd):
            p.rect(x0 - 16, y0 + len_ + 2, 32, 16, shade(fc, -.4), line=False)
        p.stroke(sh, shade(fc, -.25), 1.6)


@A(R_, "magic-wand", "Magic wand", word="magic wand", note="a slim wand topped with a star, ribbons and twinkles")
def magic_wand(p):
    p.shadow(110, 120, y=232, h=7)
    rod(p, (60, 222), (150, 96), 9, "#4a3a6a")
    rod(p, (60, 222), (72, 205), 9, "#e8e4f0", light=False)
    for c, s in (("#e86aa8", 1), ("#6ac0e8", -1)):
        p.tube(smooth([(146, 104), (146 + s * 10, 128), (146 - s * 4, 150), (146 + s * 14, 176)], closed=False), c, 4, width=1.4)
    st = star_d(160, 74, 44, 5, .48, 14)
    p.path(st, "#f6c83a", width=3)
    p.path(star_d(160, 74, 26, 5, .48, 14), "#fbe27a", line=False)
    p.circle(146, 100, 6, "#e86aa8", width=1.6)
    for x, y, r in ((214, 40, 12), (210, 118, 8), (100, 52, 9), (226, 84, 6), (120, 30, 6)):
        p.path(sparkle_d(x, y, r), "#fbe27a", line="#c99a2a", width=1.6)


@A(R_, "crystal-ball", "Crystal ball", word="oracle", note="a clear glass sphere with a misty glow, on a carved stand")
def crystal_ball(p):
    p.shadow(128, 170, y=230, h=10)
    wood = "#5a3420"
    p.path(smooth([(54, 228, 0), (62, 206), (86, 190), (170, 190), (194, 206), (202, 228, 0)], t=.9), wood)
    p.path(smooth([(54, 228, 0), (202, 228, 0), (194, 214), (62, 214)], t=.9), shade(wood, -.2))
    b = "#b9a7e0"
    d = oval_d(128, 112, 72, 72)
    p.path(d, b, line="#5c4a8a")
    with p.clip(d):
        p.circle(150, 132, 66, shade(b, -.12), line=False)
        p.path(smooth([(90, 128), (110, 104), (140, 112), (160, 92), (164, 122), (136, 146), (104, 150)]), "#e8e0fa", line=False, opacity=.6)
        p.path(smooth([(104, 120), (128, 116), (146, 126), (128, 136)]), WHITE, line=False, opacity=.5)
        p.oval(98, 76, 20, 12, WHITE, rot=-40, line=False, opacity=.85)
        p.oval(166, 160, 8, 4, WHITE, rot=-40, line=False, opacity=.5)
    p.path(d, "none", line="#5c4a8a")
    g = BRASS
    p.path(smooth([(80, 192, 0), (84, 172), (100, 166), (156, 166), (172, 172), (176, 192, 0)], t=.9), g)
    for x in (92, 128, 164):
        p.path(smooth([(x - 7, 190, 0), (x - 5, 166), (x, 160, 0), (x + 5, 166), (x + 7, 190, 0)], t=.8), shade(g, -.1), width=2)


@A(R_, "coffin", "Coffin", word="coffin", note="a six-sided wooden coffin standing upright, its lid panelled, brass handles")
def coffin(p):
    p.shadow(128, 150, y=230, h=9)
    wood = "#8a5530"
    F = [(102, 22), (154, 22), (182, 74), (156, 226), (100, 226), (74, 74)]
    dx, dy = 16, 10
    Bk = [(x + dx, y - dy) for x, y in F]
    for i in (0, 1, 2):
        a, b = F[i], F[i + 1]
        p.poly([a, b, Bk[i + 1], Bk[i]], shade(wood, -.2 if i else .1))
    for t in (.22, .62):   # bar handles on the long side
        (ax, ay), (bx, by) = F[2], F[3]
        x0, y0 = ax + (bx - ax) * t + dx * .5, ay + (by - ay) * t - dy * .5
        x1, y1 = ax + (bx - ax) * (t + .16) + dx * .5, ay + (by - ay) * (t + .16) - dy * .5
        p.tube(seg(x0, y0, x1, y1), BRASS, 4, width=1.4)
    fd = p.poly(F, wood)
    grain(p, fd, 74, 22, 182, 226, shade(wood, -.25), n=4, vertical=True, seed=4)
    inner = [(108, 34), (148, 34), (168, 76), (148, 212), (108, 212), (88, 76)]
    p.poly(inner, shade(wood, .1), line=shade(wood, -.4), width=2)
    p.poly([(x + 3, y + 3) for x, y in inner[:3]] + [(165, 78), (145, 82), (111, 82)], shade(wood, .2), line=False, opacity=.0)
    p.poly([(102, 22), (154, 22), (182, 74), (156, 226), (100, 226), (74, 74)], "none", line=outline(wood))


@A(R_, "sarcophagus", "Sarcophagus", three_d="items/furniture/sarcophagus", word="tomb", note="an Egyptian painted mummy case: gold face, striped headdress, collar and bands")
def sarcophagus(p):
    p.shadow(128, 130, y=230, h=9)
    gold, blue, red, turq, cream = "#c99a3a", "#2c4f8a", "#b8402e", "#2f9a8a", "#efe0b8"
    case = smooth([(128, 14), (162, 24), (176, 56), (180, 96), (172, 140), (164, 182), (160, 212, 0), (166, 226, 0), (90, 226, 0), (96, 212, 0),
                   (92, 182), (84, 140), (76, 96), (80, 56), (94, 24)], t=.9)
    p.path(case, gold)
    with p.clip(case):
        # headdress lappets, striped
        for sx in (-1, 1):
            lap = poly([(128 + sx * 30, 30), (128 + sx * 52, 50), (128 + sx * 52, 108), (128 + sx * 28, 108)])
            p.path(lap, blue, line=False)
            with p.clip(lap):
                p.stroke(" ".join(seg(100, y, 156 + sx * 0, y) if False else seg(60, y, 196, y) for y in range(36, 110, 8)), gold, 3.5)
        p.path(smooth([(88, 48), (100, 18), (128, 10), (156, 18), (168, 48), (128, 38)]), blue, line=False)
        p.stroke(" ".join(seg(x, 8, x, 44) for x in range(96, 164, 8)), gold, 3)
        # the collar: rings of colour
        for k, c in enumerate((red, turq, gold, blue, red)):
            p.path(arc_d(128, 96, 54 - k * 0, 26 + k * 7, 0, 180), "none", line=c, width=7)
        # crossed arms
        for sx in (-1, 1):
            p.path(ribbon_d([(128 + sx * 44, 120), (128, 136), (128 - sx * 34, 128)], 13), mix(gold, "#a8703a", .4), line=shade(gold, -.45), width=2)
        # the body: a winged band and columns of generic marks
        p.rect(60, 146, 140, 14, turq, line=False)
        p.rect(60, 148, 140, 3, gold, line=False)
        for sx in (-1, 1):
            for k in range(3):
                p.leaf((128, 152), (128 + sx * (40 + k * 12), 152 + k * 5), 9, [red, blue, turq][k], line=False)
        p.rect(112, 164, 32, 50, cream, line=shade(gold, -.45), width=1.6)
        glyphs(p, 121, 168, 212, "#3a2c20", seed=3, s=6.5, w=1.4)
        glyphs(p, 135, 168, 212, "#3a2c20", seed=8, s=6.5, w=1.4)
        for sx in (-1, 1):
            p.stroke(" ".join(seg(128 + sx * 20, y, 128 + sx * 44, y + 2) for y in range(170, 214, 9)), blue, 3)
    p.path(case, "none", line=outline(gold))
    # the face
    face = smooth([(110, 44), (128, 36), (146, 44), (148, 66), (140, 82), (128, 86), (116, 82), (108, 66)], t=.9)
    p.path(face, "#e8b84a")
    for sx in (-1, 1):
        p.oval(128 + sx * 10, 58, 6, 3, WHITE, line="#1e1e24", width=2)
        p.circle(128 + sx * 10, 58, 2, "#1e1e24", line=False)
        p.stroke(seg(128 + sx * 4, 52, 128 + sx * 18, 51) + " " + seg(128 + sx * 16, 59, 128 + sx * 22, 60), "#1e1e24", 2)
    p.stroke(seg(128, 60, 127, 70) + " " + seg(122, 76, 134, 76), "#8a5a1a", 1.8)
    p.path(rect_d(124, 86, 8, 16, 3), blue, width=1.6)


@A(R_, "urn", "Funerary urn", note="a bronze urn on a pedestal foot, its lid crowned with a finial")
def urn(p):
    p.shadow(128, 140, y=230, h=10)
    br = "#8a6a44"
    for sx in (-1, 1):
        p.tube("M%s,84 C%s,70 %s,104 %s,118" % (f(128 + sx * 40), f(128 + sx * 70), f(128 + sx * 68), f(128 + sx * 52)), br, 7, width=2)
    p.path(lathe_d([(204, 18), (214, 24), (226, 46)], 128, .25), shade(br, -.1))
    prof = [(82, 36), (100, 58), (132, 64), (164, 54), (188, 30), (204, 18)]
    v = vessel(p, prof, br, tilt=.25, open_=False, light=.4)
    with p.clip(v["d"]):
        for yy, w_ in ((108, 6), (140, 4)):
            r = r_at(prof, yy)
            p.stroke(arc_d(128, yy, r + 2, (r + 2) * .25, 0, 180), GILT, w_)
        r = r_at(prof, 124)
        for k in range(-5, 6):
            t = k / 6
            x = 128 + r * t
            yy = 124 + r * .25 * math.sqrt(max(0, 1 - t * t))
            p.leaf((x - 2, yy + 6), (x + 3, yy - 8), 6 * math.sqrt(max(.2, 1 - t * t)), shade(GILT, -.05), line=False)
    p.oval(128, 82, 36, 9, shade(br, .1))
    lid(p, 128, 82, 36, 24, br)
    p.path(profile_d(128, 40, 60, [(0, 2), (.25, 8), (.6, 5), (1, 9)]), br)
    p.circle(128, 40, 6, GILT, width=1.8)


@A(R_, "gravestone", "Gravestone", word="gravestone", note="a rounded granite headstone on its plinth, grass and flowers at its foot")
def gravestone(p):
    p.shadow(128, 210, y=230, h=10)
    st = "#9aa0a4"
    x, y, w, h, dx, dy = 66, 40, 112, 170, 14, 10
    top = smooth([(x, y + h, 0), (x, y + 54), (x + 12, y + 16), (x + w / 2, y), (x + w - 12, y + 16), (x + w, y + 54), (x + w, y + h, 0)], t=.9)
    with p.group("translate(%s,%s)" % (dx, -dy)):
        p.path(top, shade(st, -.25))
    p.poly([(x + w, y + 54), (x + w + dx, y + 54 - dy), (x + w + dx, y + h - dy), (x + w, y + h)], shade(st, -.25), line=False)
    fd = p.path(top, st)
    speckle(p, fd, (x, y, x + w, y + h), 18, 1.4, shade(st, -.18), seed=4)
    inn = smooth([(x + 14, y + h - 30, 0), (x + 14, y + 60), (x + 24, y + 30), (x + w / 2, y + 18), (x + w - 24, y + 30), (x + w - 14, y + 60), (x + w - 14, y + h - 30, 0)], t=.9)
    p.path(inn, "none", line=shade(st, -.35), width=2)
    for yy, ww in ((70, 52), (92, 70), (104, 60), (128, 40), (140, 56)):
        p.rect(x + w / 2 - ww / 2, y + yy, ww, 4, shade(st, -.38), r=2, line=False)
    p.box(x - 16, y + h, w + 32, 18, dx, dy, shade(st, -.06))
    for k in (0, 1):
        p.path(" ".join(leaf_d((gx, 230), (gx + (gx % 5) - 2, 214 - (gx * 7) % 9), 7) for gx in range(50 + k * 12, 214, 24)), shade(GREEN, k * .12), width=1.4)
    for fx, c in ((78, "#e05a7a"), (88, "#f2c230"), (96, "#e05a7a")):
        p.stroke(seg(fx, 228, fx + 2, 206), "#3a7a3a", 2)
        for k in range(5):
            a = math.radians(72 * k)
            p.circle(fx + 2 + 4 * math.cos(a), 204 + 4 * math.sin(a), 3, c, line=False)
        p.circle(fx + 2, 204, 2, YELLOW if c != YELLOW else ORANGE, line=False)


@A(R_, "wreath", "Wreath", word="wreath", note="a round wreath of laurel leaves with red berries and a ribbon bow")
def wreath(p):
    p.shadow(128, 110, y=236, h=6)
    cx, cy, r = 128, 112, 76
    p.stroke(oval_d(cx, cy, r, r), "#4a7a3a", 16)
    R = random.Random(2)
    leaves = [[], []]
    for side in (-1, 1):
        for i in range(13):
            a = math.radians(90 - side * (12 + i * 12.8))
            a2 = a - side * math.radians(16)
            bx, by = cx + r * math.cos(a), cy + r * math.sin(a)
            for off, k in ((-14, 0), (14, 1)):
                tx = cx + (r + off) * math.cos(a2)
                ty = cy + (r + off) * math.sin(a2)
                leaves[k].append(qleaf_d((bx, by), (tx, ty), 13))
    for k, ds in enumerate(leaves):
        p.path(" ".join(ds), shade("#3f8a46", k * .12), width=1.8)
    for i in range(10):
        a = math.radians(i * 36 + 18)
        p.circle(cx + r * math.cos(a), cy + r * math.sin(a), 4.5, "#c8283a", width=1.4)
    rb = "#c8283a"
    for sx in (-1, 1):
        p.path(ribbon_d([(cx, cy + r + 4), (cx + sx * 14, cy + r + 30), (cx + sx * 22, cy + r + 48)], 14), rb)
        p.path(smooth([(cx, cy + r, 0), (cx + sx * 30, cy + r - 16), (cx + sx * 34, cy + r + 2), (cx + sx * 26, cy + r + 14), (cx, cy + r + 4, 0)], t=.8), rb)
    p.oval(cx, cy + r + 2, 9, 8, shade(rb, -.1))


@A(R_, "christmas-tree", "Christmas tree", word="Christmas tree", note="a decorated fir: a star on top, baubles, tinsel, in a red pot")
def christmas_tree(p):
    p.shadow(128, 150, y=232, h=8)
    p.rect(118, 186, 20, 22, "#7a4a2a")
    p.path(poly([(96, 202), (160, 202), (154, 232), (102, 232)]), "#c8343a")
    p.rect(92, 198, 72, 9, shade("#c8343a", .1), r=3)
    fir = "#2f7a46"
    tiers = [(44, 98, 34), (74, 132, 58), (104, 168, 80), (136, 196, 100)]
    for i, (yt, yb, hw) in reversed(list(enumerate(tiers))):
        pts = [(128, yt - 10, 0)]
        n = 5
        for k in range(n + 1):
            x = 128 + hw - 2 * hw * k / n
            pts.append((x, yb, 0) if k in (0, n) else (x, yb - 4))
            if k < n: pts.append((x - hw / n, yb + 4))
        d = smooth([(128, yt - 10, 0), (128 + hw, yb, 0)] + [(128 + hw - 2 * hw * (k + .5) / 5, yb + 5 if k % 2 == 0 else yb + 2) for k in range(5)] + [(128 - hw, yb, 0)], t=.6)
        p.path(d, shade(fir, i * .03))
        with p.clip(d):
            p.path(poly([(128, yt - 20), (220, yb + 20), (128, yb + 20)]), shade(fir, -.15), line=False)
    for pts in ([(82, 116), (128, 128), (170, 110)], [(68, 152), (128, 164), (188, 146)], [(52, 184), (128, 196), (206, 180)]):
        p.stroke(smooth(pts, closed=False), "#f2c230", 3.4)
        p.stroke(smooth(pts, closed=False), "#fbe27a", 1.4)
    cols = ["#d8343a", "#3f6fc0", "#f2c230", "#d8343a", "#b05ac8", "#3f6fc0", "#f2c230", "#d8343a", "#3f6fc0"]
    for (x, y), c in zip([(112, 92), (146, 104), (96, 136), (152, 140), (126, 150), (78, 176), (112, 182), (166, 174), (190, 192)], cols):
        p.circle(x, y, 7, c, width=1.8)
        p.circle(x - 2.4, y - 2.4, 2, WHITE, line=False)
    p.path(star_d(128, 26, 22, 5, .45), "#f6c83a", width=2.4)


@A(R_, "advent-wreath", "Advent wreath", word="Advent", note="a fir wreath lying flat with four candles, red berries and ribbons")
def advent_wreath(p):
    p.shadow(128, 230, y=212, h=12)
    cx, cy, rx, ry = 128, 176, 96, 34
    fir = "#2f7a46"
    cands = [(cx - 52, cy - 24, "#7b4fa8", True), (cx + 52, cy - 24, "#7b4fa8", False),
             (cx - 66, cy + 16, "#7b4fa8", True), (cx + 66, cy + 16, "#e88aa8", True)]
    def ring_half(a0, a1):
        R = random.Random(a0)
        p.stroke(arc_d(cx, cy, rx, ry, a0, a1), outline(fir), 32)
        p.stroke(arc_d(cx, cy, rx, ry, a0, a1), shade(fir, -.15), 27)
        buckets = [[], [], []]
        for i in range(22):
            a = math.radians(a0 + (a1 - a0) * (i + .5) / 22)
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            for k in range(4):
                b = R.uniform(0, 2 * math.pi)
                L = R.uniform(10, 16)
                x0, y0 = round(x + R.uniform(-5, 5)), round(y + R.uniform(-4, 4))
                buckets[R.randrange(3)].append("M%d,%dl%d,%d" % (x0, y0, round(L * math.cos(b)), round(L * .55 * math.sin(b))))
        allp = " ".join(" ".join(b_) for b_ in buckets)
        p.stroke(allp, outline(fir), 5.6)
        for b_, k in zip(buckets, (-.05, .1, .25)):
            p.stroke(" ".join(b_), shade(fir, k), 3.2)
    ring_half(180, 360)
    for x, y, c, lit in cands[:2]:
        candle(p, x, y - 64, y, 20, c, lit)
    ring_half(0, 180)
    for x, y, c, lit in cands[2:]:
        candle(p, x, y - 70, y, 22, c, lit)
    for a in range(10, 360, 33):
        x, y = cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))
        if (a % 360) > 180: continue
        p.circle(x, y + 4, 4.5, "#c8283a", width=1.4)
    p.path(ribbon_d([(cx - 4, cy + ry), (cx - 10, cy + ry + 20)], 10), "#c8283a")
    p.path(ribbon_d([(cx + 4, cy + ry), (cx + 12, cy + ry + 18)], 10), "#c8283a")
    p.oval(cx, cy + ry - 2, 10, 7, "#c8283a")


@A(R_, "easter-egg", "Easter egg", word="Easter egg", note="a painted egg with zigzag, dotted and wavy bands")
def easter_egg(p):
    p.shadow(128, 130, y=228, h=10)
    egg = smooth([(128, 30), (170, 50), (196, 108), (194, 168), (168, 212), (128, 226), (88, 212), (62, 168), (60, 108), (86, 50)], t=.9)
    base = "#7cc4e6"
    p.path(egg, base)
    with p.clip(egg):
        p.rect(40, 70, 180, 26, "#f2c230", line=False)
        p.stroke(poly([(40 + i * 10, 83 + (6 if i % 2 else -6)) for i in range(19)], closed=False), "#d8343a", 3.4)
        p.rect(40, 118, 180, 30, "#e86aa8", line=False)
        p.stroke(dots_d([(48 + i * 14, 133) for i in range(14)]), WHITE, 7)
        p.rect(40, 170, 180, 20, "#5aaa5a", line=False)
        p.stroke(smooth([(40 + i * 12, 180 + (5 if i % 2 else -5)) for i in range(16)], closed=False), WHITE, 2.6)
        for x in range(92, 176, 18):
            p.path(regular_d(x, 54, 5, 4), WHITE, line=False)
        p.path(poly([(150, 0), (240, 0), (240, 260), (196, 260)]), "#000", line=False, opacity=.1)
        p.oval(104, 64, 10, 22, WHITE, rot=20, line=False, opacity=.5)
    p.path(egg, "none", line=outline(base))


@A(R_, "firework-rocket", "Firework rocket", word="fireworks", note="a paper rocket on its guide stick, fuse fizzing, stuck in the ground")
def firework_rocket(p):
    p.shadow(128, 90, y=230, h=7)
    rod(p, (144, 84), (144, 228), 6, "#c99a5a")
    p.shape([(108, 228, 0), (118, 216), (150, 212), (174, 218), (182, 228, 0)], "#7a5a3a", t=.9)
    tube = rect_d(104, 66, 36, 112, 2)
    p.path(tube, "#d8343a")
    with p.clip(tube):
        for y in range(70, 180, 22):
            p.path(poly([(100, y), (144, y - 14), (144, y - 4), (100, y + 10)]), WHITE, line=False)
        p.rect(128, 60, 14, 124, "#000", line=False, opacity=.14)
    p.path(tube, "none", line=outline("#d8343a"))
    p.path(poly([(100, 68), (144, 68), (122, 22)]), "#3f6fc0")
    p.path(poly([(122, 22), (144, 68), (128, 68)]), shade("#3f6fc0", -.2), line=False)
    p.rect(100, 64, 44, 8, GOLD, r=2, width=2)
    p.rect(102, 174, 40, 8, "#e9e2d0", r=2, width=2)
    for yy in (88, 150):
        p.rect(136, yy, 14, 6, "#e9e2d0", r=2, width=1.6)
    p.stroke(smooth([(122, 182), (116, 194), (124, 204)], closed=False), "#4a4040", 2)
    for a in range(0, 360, 45):
        r = 9 if a % 90 else 13
        p.stroke(seg(124, 206, 124 + r * math.cos(math.radians(a)), 206 + r * math.sin(math.radians(a))), "#f7a22c", 2.4)
    p.circle(124, 206, 4, "#fbe27a", line=False)


@A(R_, "firecracker", "Firecracker", word="firecracker", note="a red string of crackers on a braided fuse, a gold knot and tassel on top")
def firecracker(p):
    p.shadow(128, 110, y=236, h=6)
    red = "#d02a2a"
    p.stroke(seg(128, 36, 128, 214), "#7a4a2a", 3)
    for i in range(9):
        y = 66 + i * 17
        for s in (-1, 1):
            with rot(p, 128, y, s * 28):
                d = rect_d(128 + 2, y - 5.5, 40, 11, 2) if s > 0 else rect_d(128 - 42, y - 5.5, 40, 11, 2)
                p.path(d, red if (i + (s > 0)) % 2 else shade(red, -.1), width=2)
                xe = 128 + 42 if s > 0 else 128 - 42
                p.rect(xe - 5 if s > 0 else xe, y - 5.5, 5, 11, GOLD, line=False)
                p.rect(128 + 10 if s > 0 else 128 - 34, y - 3.6, 24, 2.2, shade(red, .35), line=False, opacity=.8)
    p.path(regular_d(128, 34, 12, 4), GOLD, width=2)
    p.stroke(seg(128, 14, 128, 24), "#d02a2a", 2.4)
    p.circle(128, 12, 4, "none", line="#d02a2a", width=2)
    p.path(poly([(124, 46), (132, 46), (136, 54), (120, 54)]), GOLD, width=1.6)
    p.stroke(seg(128, 214, 132, 226), "#4a4040", 2)
    for a in range(0, 360, 60):
        p.stroke(seg(132, 228, 132 + 8 * math.cos(math.radians(a)), 228 + 8 * math.sin(math.radians(a))), "#f7a22c", 2.2)


@A(R_, "carnival-mask", "Carnival mask", word="mask", note="a Venetian half-mask in gold and purple, feathers at one side, ribbons")
def carnival_mask(p):
    p.shadow(128, 140, y=226, h=6)
    pu, g = "#6a3a9a", "#e0b13a"
    for i, (a, L, c) in enumerate(((-96, 84, "#6a3a9a"), (-74, 90, "#e0b13a"), (-52, 76, "#2f8a8a"))):
        dd, sh = feather_d((176, 96), a, L, 28, bend=.08, n=10, seed=i)
        p.path(dd, c, line=shade(c, -.45), width=1.8)
        p.stroke(sh, shade(c, .4), 1.8)
    m = smooth([(40, 110), (62, 84), (98, 84), (128, 98, 0), (158, 84), (194, 84), (216, 110), (206, 150), (176, 168), (146, 160), (128, 140, 0), (110, 160), (80, 168), (50, 150)], t=.9)
    holes = [smooth([(76, 118), (90, 106), (110, 112), (114, 126), (96, 132), (80, 128)], t=.9), smooth([(180, 118), (166, 106), (146, 112), (142, 126), (160, 132), (176, 128)], t=.9)]
    eo(p, m + " " + " ".join(holes), WHITE)
    with p.clip(m):
        p.path(smooth([(128, 98, 0), (158, 84), (194, 84), (216, 110), (206, 150), (176, 168), (146, 160), (128, 140, 0)], t=.9), pu, line=False)
        for x, y in ((60, 140), (68, 100), (100, 150), (114, 96)):
            p.path(regular_d(x, y, 5, 4), g, line=False)
    p.path(smooth([(70, 118), (90, 100), (118, 110), (120, 130), (96, 140), (72, 134)], t=.9) + " " + smooth([(186, 118), (166, 100), (138, 110), (136, 130), (160, 140), (184, 134)], t=.9), "none", line=g, width=4)
    eo(p, m + " " + " ".join(holes), "none")
    for h_ in holes: p.path(h_, "none", line=outline(pu), width=2)
    p.stroke(smooth([(52, 92), (90, 80), (128, 96)], closed=False) + " " + smooth([(128, 96), (166, 80), (204, 92)], closed=False), g, 2.4)
    for sx in (-1, 1):
        x0 = 128 + sx * 86
        p.tube(smooth([(x0, 122), (x0 + sx * 14, 150), (x0 + sx * 4, 180), (x0 + sx * 16, 210)], closed=False), "#c8283a", 4, width=1.4)
    p.circle(176, 96, 7, g, width=2)


@A(R_, "noh-mask", "Noh mask", word="mask", note="a white young woman's Noh mask: high painted brows, narrow eyes, parted hair, small red lips")
def noh_mask(p):
    p.shadow(128, 110, y=234, h=6)
    face = smooth([(128, 20), (166, 32), (184, 80), (180, 140), (164, 186), (128, 214), (92, 186), (76, 140), (72, 80), (90, 32)], t=.9)
    w_ = "#f6f0e2"
    p.path(face, w_, line="#8a7a5a")
    with p.clip(face):
        p.path(poly([(150, 0), (220, 0), (220, 240), (170, 240)]), shade(w_, -.08), line=False)
        hair = smooth([(60, 70), (80, 20), (128, 10), (176, 20), (196, 70), (168, 46), (140, 34, 0), (128, 44, 0), (116, 34, 0), (88, 46)], t=.8)
        p.path(hair, "#1e1c22", line=False)
        p.stroke(" ".join(smooth([(128 + sx * k, 38 - k * .1), (128 + sx * (k + 22), 44 + k * .1), (128 + sx * (k + 40), 66)], closed=False)
                          for sx in (-1, 1) for k in (8, 16)), "#1e1c22", 1.4)
    p.path(face, "none", line="#8a7a5a")
    for sx in (-1, 1):
        p.oval(128 + sx * 26, 64, 11, 6, "#3a3440", line=False, opacity=.55, rot=sx * -8)
        p.path(smooth([(128 + sx * 12, 104), (128 + sx * 24, 98), (128 + sx * 38, 102), (128 + sx * 24, 108)], t=.8), "#1e1c22", line="#3a3440", width=1.4)
        p.stroke(arc_d(128 + sx * 25, 101, 15, 6, 200, 340), "#3a3440", 1.4)
    p.stroke(smooth([(126, 112), (124, 136), (130, 142)], closed=False), shade(w_, -.25), 2)
    p.path(smooth([(112, 166), (122, 160), (128, 162), (134, 160), (144, 166), (128, 174)], t=.8), "#c8283a", line="#7a1a1a", width=1.6)
    p.stroke(seg(118, 166, 138, 166), "#1e1c22", 1.4)
    for sx in (-1, 1):
        p.circle(128 + sx * 52, 84, 3, "#8a7a5a", line=False)
        p.tube(smooth([(128 + sx * 52, 84), (128 + sx * 66, 96), (128 + sx * 62, 130), (128 + sx * 72, 160)], closed=False), "#c8283a", 3, width=1.2)


@A(R_, "maypole", "Maypole", three_d="items/furniture/maypole", note="a tall pole with a flower crown and ribbons streaming out to the ground")
def maypole(p):
    p.shadow(128, 210, y=230, h=9)
    pole = "#e8e2d4"
    cols = ["#a82a24", "#2c5aa0", "#d8b030", "#3a7a3a", "#8a3a8a", "#a82a24", "#2c5aa0", "#d8b030"]
    ends = [24, 50, 78, 104, 152, 178, 206, 232]
    for i, (ex, c) in enumerate(zip(ends, cols)):
        if i in (3, 4): continue
        p.tube(smooth([(128, 48), ((128 + ex) / 2, 140 + abs(ex - 128) * .15), (ex, 226)], closed=False), c, 5, width=1.4)
        p.circle(ex, 226, 3.5, shade(c, -.2), line=False)
    pd = rect_d(121, 30, 14, 200, 4)
    p.path(pd, pole)
    with p.clip(pd):
        for y in range(40, 236, 22):
            p.path(poly([(116, y), (140, y - 12), (140, y - 4), (116, y + 8)]), "#2c5aa0", line=False)
    p.path(pd, "none", line=outline(pole))
    for i in (3, 4):
        ex = ends[i]
        p.tube(smooth([(128, 48), ((128 + ex) / 2, 150), (ex, 226)], closed=False), cols[i], 5, width=1.4)
    p.oval(128, 50, 36, 10, "#3e6a2e", width=2)
    for k in range(10):
        a = math.radians(k * 36)
        x, y = 128 + 32 * math.cos(a), 50 + 9 * math.sin(a)
        p.circle(x, y - 2, 4.5, ["#e6dfcc", "#d8b030", "#a82a24"][k % 3], width=1.4)
    p.path(poly([(122, 30), (134, 30), (128, 12)]), GOLD, width=2)


@A(R_, "banner", "Banner", word="banner", note="a processional banner hanging from a crossbar on a pole, a generic star emblem, tassels")
def banner(p):
    p.shadow(128, 90, y=232, h=7)
    rod(p, (128, 22), (128, 230), 8, WOOD_D)
    rod(p, (60, 44), (196, 44), 8, WOOD_D)
    for x in (60, 196):
        p.circle(x, 44, 6, GILT, width=1.8)
    p.path(poly([(124, 22), (132, 22), (128, 6)]), GILT, width=1.8)
    red = "#a8282e"
    cl = smooth([(70, 50, 0), (186, 50, 0), (186, 168, 0), (158, 186, 0), (128, 170, 0), (98, 186, 0), (70, 168, 0)], t=.0)
    p.path(cl, red)
    with p.clip(cl):
        p.path(cl, "none", line=GILT, width=10)
        p.stroke(seg(108, 50, 112, 168) + seg(150, 50, 146, 170), shade(red, -.2), 2, .6)
    p.path(cl, "none", line=outline(red))
    p.circle(128, 104, 30, GILT, width=2)
    p.path(star_d(128, 104, 22, 8, .5), red, line=shade(red, -.4), width=1.6)
    for x, y in ((70, 168), (98, 186), (158, 186), (186, 168)):
        p.stroke(seg(x, y, x, y + 10), GILT, 1.6)
        p.path(poly([(x - 4, y + 10), (x + 4, y + 10), (x + 3, y + 24), (x - 3, y + 24)]), GILT, width=1.4)


@A(R_, "orb", "Orb", note="a royal orb: a gold globe banded with jewels, a plain cross on top")
def orb(p):
    p.shadow(128, 140, y=228, h=10)
    g = "#e0b13a"
    d = oval_d(128, 150, 72, 72)
    p.path(d, g)
    with p.clip(d):
        p.circle(152, 166, 72, shade(g, -.18), line=False)
        p.rect(52, 140, 152, 18, shade(g, .1), line=shade(g, -.45), width=2)
        p.rect(119, 70, 18, 74, shade(g, .1), line=shade(g, -.45), width=2)
        p.oval(98, 112, 16, 10, WHITE, rot=-40, line=False, opacity=.5)
    p.path(d, "none", line=outline(g))
    for x, c in ((70, "#2c5ab0"), (98, "#c0283a"), (128, "#2a8a5a"), (158, "#c0283a"), (186, "#2c5ab0")):
        p.circle(x, 149, 5.5, c, width=1.4)
    for y, c in ((92, "#c0283a"), (118, "#2c5ab0")):
        p.circle(128, y, 5.5, c, width=1.4)
    p.oval(128, 78, 12, 7, g)
    p.path(rect_d(122, 18, 12, 56, 2) + " " + rect_d(106, 30, 44, 12, 2), g, width=2.4)
    p.circle(128, 36, 4, "#c0283a", width=1.2)


@A(R_, "sceptre", "Sceptre", word="sceptre", note="a jewelled gold staff with banded knops, a great gem in a crown of claws on top")
def sceptre(p):
    p.shadow(128, 150, y=232, h=7)
    g = "#e0b13a"
    rod(p, (54, 222), (176, 70), 11, g)
    for t in (.15, .45, .75):
        x, y = 54 + 122 * t, 222 - 152 * t
        p.oval(x, y, 10, 7, g, rot=-51)
        p.circle(x, y, 3, "#c0283a", line=False)
    p.circle(54, 222, 9, g)
    # the crown of claws and the gem
    p.path(oval_d(194, 48, 20, 24, 39), "#8a3ab0", width=2.4)
    with p.clip(oval_d(194, 48, 20, 24, 39)):
        p.path(poly([(194, 48), (230, 20), (230, 80)]), shade("#8a3ab0", -.2), line=False)
        p.oval(186, 40, 6, 9, WHITE, rot=39, line=False, opacity=.6)
    ca, sa = math.cos(math.radians(39)), math.sin(math.radians(39))
    G = lambda t, k=1.0: (194 + k * (20 * math.cos(math.radians(t)) * ca - 24 * math.sin(math.radians(t)) * sa),
                          48 + k * (20 * math.cos(math.radians(t)) * sa + 24 * math.sin(math.radians(t)) * ca))
    for t1 in (170, 10):
        p.tube(smooth([G(90 + (t1 - 90) * i / 6) for i in range(7)], closed=False), g, 4, width=1.6)
    p.tube(smooth([G(90), G(90, .55), G(90, .05), G(270, .35)], closed=False), g, 4, width=1.6)
    for t1 in (170, 10):
        p.circle(*G(t1), 3, g, width=1.4)
    p.circle(*G(270, .35), 3, g, width=1.4)
    p.oval(176, 70, 14, 8, g, rot=-51)
    p.path(poly([(206, 22), (212, 16), (218, 22), (212, 28)]), g, width=1.8)


@A(R_, "gavel", "Gavel", note="a judge's wooden gavel lying on the ground in front of its round sound block")
def gavel(p):
    p.shadow(132, 224, y=226, h=12)
    wood = "#8a4a26"
    flat_ellipse(p, 164, 168, 64, 20, shade(wood, .08), thick=16)
    p.oval(164, 168, 50, 15, "none", line=shade(wood, -.25), width=2)
    # the handle lies along the ground, its knob end touching it
    p.path(capsule_d((80, 196), (236, 216), 15, 12), wood)
    p.stroke(seg(96, 194, 222, 210), shade(wood, .35), 2.4, .8)
    p.oval(236, 216, 8, 9, shade(wood, -.12))
    # the head: a turned cylinder seen from the side, standing across the handle
    hd = rect_d(40, 170, 50, 56, 10)
    p.path(hd, wood)
    with p.clip(hd):
        p.rect(68, 160, 30, 70, shade(wood, -.18), line=False)
        p.rect(48, 160, 7, 70, shade(wood, .3), line=False, opacity=.7)
    p.path(hd, "none", line=outline(wood))
    for x in (52, 78):
        p.rect(x - 3, 168, 6, 60, BRASS, r=2, width=1.6)


@A(R_, "handcuffs", "Handcuffs", word="handcuffs", note="a pair of steel cuffs joined by a short chain, front view")
def handcuffs(p):
    p.shadow(128, 210, y=214, h=8)
    st = "#b8c0c8"
    chain(p, [(100, 74), (156, 74)], st, link=9, w=2.6)
    for cx, s in ((72, 1), (184, -1)):
        cy = 146
        # the fixed frame: a thick ring
        ring_ = oval_d(cx, cy, 50, 50) + " " + oval_d(cx, cy, 36, 36)
        eo(p, ring_, shade(st, -.2))
        p.stroke(arc_d(cx, cy, 43, 43, 120, 340), st, 11)
        eo(p, ring_, "none")
        # the swinging jaw: a narrower bar inside with its teeth
        jaw = arc_d(cx, cy, 43, 43, 100 if s > 0 else -100, 330 if s > 0 else 150)
        p.stroke(jaw, shade(st, -.35), 4)
        R_t = [(cx + 39 * math.cos(math.radians(a)), cy + 39 * math.sin(math.radians(a))) for a in range(110, 330, 14)] if s > 0 else \
              [(cx + 39 * math.cos(math.radians(a)), cy + 39 * math.sin(math.radians(a))) for a in range(-150, 70, 14)]
        p.stroke(dots_d(R_t), shade(st, -.45), 2.4)
        p.stroke(arc_d(cx, cy, 46, 46, 200, 250), WHITE, 2.6, .7)
        p.circle(cx + s * 0, cy + 50, 5, st, width=2)
        # the lock box
        box = rect_d(cx + s * 26 - 16, 84, 32, 40, 6)
        p.path(box, st)
        p.sheen(box, cx + s * 26 - 12, cx + s * 26 - 6, WHITE, .5)
        p.circle(cx + s * 26, 102, 4, "#3a3d42", line=False)
        p.rect(cx + s * 26 - 1.6, 102, 3.2, 9, "#3a3d42", line=False)
    for x in (98, 158):
        p.rect(x - 5, 72, 10, 14, st, r=3, width=2)
        p.circle(x, 74, 5, st, width=2)


@A(R_, "stocks", "Stocks", three_d="items/furniture/stocks", word="pillory", note="two oak posts holding a pair of boards with holes for the ankles, an iron hasp")
def stocks(p):
    p.shadow(128, 230, y=230, h=9)
    oak = "#9a8466"
    for x in (34, 206):
        beam(p, x - 10, 70, 20, 160, 8, 6, shade(oak, -.06), seed=x)
        p.oval(x + 4, 66, 14, 6, shade(oak, -.06))
    lo = beam(p, 30, 150, 196, 34, 8, 6, oak, seed=2)
    up = beam(p, 30, 114, 196, 36, 8, 6, shade(oak, .06), seed=3)
    hole = "#1c150e"
    for x in (82, 174):
        p.path(smooth([(x - 18, 150, 0), (x - 15, 140), (x, 134), (x + 15, 140), (x + 18, 150, 0)], t=.9), hole, line=False)
        p.path(smooth([(x - 18, 150, 0), (x + 18, 150, 0), (x + 15, 160), (x, 166), (x - 15, 160)], t=.9), hole, line=False)
    p.stroke(seg(30, 150, 226, 150), outline(oak), 3)
    p.rect(122, 132, 12, 30, IRON, r=2)
    p.circle(128, 156, 5, IRON, width=2)
    p.stroke(arc_d(128, 162, 8, 10, 0, 180), IRON, 3)
    for x in (44, 212):
        p.circle(x, 132, 3, IRON, line=False)
        p.circle(x, 166, 3, IRON, line=False)
    for y in (230,):
        p.rect(14, y - 6, 228, 6, shade(oak, -.3), r=2)


@A(R_, "ballot-box", "Ballot box", word="ballot paper", note="a sealed box with a slot on top, a folded ballot paper going in")
def ballot_box(p):
    p.shadow(128, 210, y=230, h=10)
    c = "#3f6aa8"
    x, y, w, h, dx, dy = 44, 108, 140, 118, 36, 26
    fd, td, sd = p.box(x, y, w, h, dx, dy, c)
    Q = [(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)]
    slot = poly([quad_pt(Q, .25, .45), quad_pt(Q, .75, .45), quad_pt(Q, .75, .6), quad_pt(Q, .25, .6)])
    p.path(slot, "#14202e", line=shade(c, -.5), width=2)
    # the paper going in: folded, a tick mark on it
    pa = [quad_pt(Q, .36, .52), quad_pt(Q, .64, .52), (quad_pt(Q, .64, .52)[0] + 6, quad_pt(Q, .64, .52)[1] - 62), (quad_pt(Q, .36, .52)[0] + 6, quad_pt(Q, .36, .52)[1] - 62)]
    p.poly(pa, WHITE, line="#9a9384", width=2)
    p.stroke(seg((pa[0][0] + pa[3][0]) / 2, (pa[0][1] + pa[3][1]) / 2 + 6, (pa[1][0] + pa[2][0]) / 2, (pa[1][1] + pa[2][1]) / 2 + 6), "#c9c3b4", 1.4)
    mx, my = (pa[0][0] + pa[1][0]) / 2 + 3, pa[0][1] - 40
    p.stroke("M%s,%s L%s,%s L%s,%s" % (f(mx - 10), f(my), f(mx - 3), f(my + 7), f(mx + 10), f(my - 8)), "#2a4a8a", 3)
    p.path(slot, "none", line=shade(c, -.5), width=2)
    p.rect(x + 30, y + 30, w - 60, 40, WHITE, r=4, width=2)
    p.path(star_d(x + w / 2, y + 50, 13, 5, .45), c, line=False)
    p.rect(x, y + 86, w, 10, "#d8343a", line=False)
    p.poly([(x + w, y + 86), (x + w + dx, y + 86 - dy), (x + w + dx, y + 96 - dy), (x + w, y + 96)], shade("#d8343a", -.2), line=False)
    p.path(fd, "none", line=outline(c))
    p.rect(x + w / 2 - 8, y + 80, 16, 22, IRON, r=3)
