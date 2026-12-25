"""mm_shop_fixtures_0.py -- supermarket fixtures for the shop game (objects/shop/...), front view on FLOOR y = 240.
The EXACT GEOMETRY of the shop brief is kept (shoplib docstring): goods and people are drawn onto these by the game."""
import math, random
from core import shade, smooth, poly, f, rect_d, oval_d, outline, mix, arc_d, regular_d, GROUND
from shoplib import (A, FLOOR, BOARDS, TOP, TEAL, MINT, TEAL_D, STEEL, STEEL_D, CHROME, WHITE, OFFWHITE, PALE, GLASS,
                     GLASS_D, COOL, WOOD, WOOD_D, WOOD_L, CARD, CARD_D, BLACK, DARK, RED, YELLOW, BLUE, GREEN, ORANGE,
                     PINK, PURPLE, PEG, floor_shadow, board, post, header, grille, castor, mesh, carton, glints, counter,
                     guard, canopy)
from furniturelib import grain


def qleaf(p, base, tip, w, fill, width=2):
    """a short pointed leaf: two quadratic curves (much shorter than core's leaf_d)"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    nx, ny = -(ty - by) / L * w, (tx - bx) / L * w
    mx, my = (bx + tx) / 2, (by + ty) / 2
    return p.path("M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" % (f(bx), f(by), f(mx + nx), f(my + ny), f(tx), f(ty), f(mx - nx), f(my - ny), f(bx), f(by)), fill, width=width)


# ---- goods drawn inside counter windows --------------------------------------------------------------------------------
BREAD, BREAD_D, CRUST = "#d99a4e", "#b06f2c", "#e9bb72"


def loaf(p, cx, by, w, h, col=BREAD, cuts=3):
    d = p.path(smooth([(cx - w / 2, by, 0), (cx - w / 2 + 2, by - h * .6), (cx - w * .25, by - h), (cx + w * .25, by - h),
                       (cx + w / 2 - 2, by - h * .6), (cx + w / 2, by, 0)]), col)
    p.stroke(" ".join("M%s,%sl%s,%s" % (f(cx - w * .3 + i * w * .3 - 5), f(by - h * .55), 10, -h * .3) for i in range(cuts)), shade(col, .45), 2.4)
    return d


def baguette(p, x0, y0, x1, y1, w=13, col=CRUST):
    p.limb((x0, y0), (x1, y1), w, w, col)
    n = 4
    p.stroke(" ".join("M%s,%sl%s,%s" % (f(x0 + (x1 - x0) * (i + .6) / (n + .5) - 4), f(y0 + (y1 - y0) * (i + .6) / (n + .5) + 3), 8, -6)
                      for i in range(n)), shade(col, -.25), 2)


def roll(p, cx, by, r=9, col=BREAD):
    p.path(smooth([(cx - r, by, 0), (cx - r, by - r * .8), (cx, by - r * 1.5), (cx + r, by - r * .8), (cx + r, by, 0)]), col)
    p.stroke("M%s,%sv%s" % (f(cx), f(by - r * 1.2), f(r * .8)), shade(col, .4), 2)


def croissant(p, cx, by, s=1.0, col="#e2a24f"):
    for i, (dx, rr) in enumerate([(-15, 6), (15, 6), (-8, 8), (8, 8), (0, 10)]):
        p.circle(cx + dx * s, by - rr * s - (2 if i == 4 else 0) * s, rr * s, shade(col, -.05 * (i % 2)))


def cake(p, cx, by, w=36, h=22, base="#f2d8b0", icing="#f39ab8", cherry=RED):
    p.rect(cx - w / 2, by - h, w, h, base, r=3)
    d = smooth([(cx - w / 2 - 1, by - h + 7), (cx - w / 2 - 1, by - h - 2, 0), (cx + w / 2 + 1, by - h - 2, 0), (cx + w / 2 + 1, by - h + 7),
                (cx + w / 4, by - h + 4), (cx, by - h + 8), (cx - w / 4, by - h + 4)], t=.7)
    p.path(d, icing)
    p.circle(cx, by - h - 5, 4, cherry)


def tray(p, x0, x1, y, col=WHITE):
    p.path(poly([(x0, y - 5), (x1, y - 5), (x1 - 4, y), (x0 + 4, y)]), col, width=2)


def steak(p, cx, cy, w=30, h=18, col="#c8423b"):
    d = p.shape([(cx - w / 2, cy), (cx - w * .2, cy - h / 2), (cx + w * .3, cy - h / 2 + 1), (cx + w / 2, cy + 2), (cx + w * .1, cy + h / 2), (cx - w * .35, cy + h * .4)], col)
    with p.clip(d):
        p.stroke(smooth([(cx - w * .3, cy + h * .45), (cx + w * .1, cy + h * .35), (cx + w * .55, cy - 2)], closed=False), "#f3e3d6", 4)
        p.stroke("M%s,%sl10,-4" % (f(cx - 8), f(cy - 1)), "#f0b7ae", 2)


def salami(p, cx, cy, r=10, col="#a8323a"):
    p.circle(cx, cy, r, col)
    p.raw('<path d="%s" fill="#f1d3cf"/>' % " ".join("M%s,%sh0.1" % (f(cx + r * .55 * math.cos(a)), f(cy + r * .55 * math.sin(a))) for a in (0, 1.3, 2.6, 3.9, 5.2)))
    p.stroke(" ".join("M%s,%sh.1" % (f(cx + r * .55 * math.cos(a)), f(cy + r * .55 * math.sin(a))) for a in (0, 1.3, 2.6, 3.9, 5.2)), "#f1d3cf", 3)


def ham(p, cx, cy, w=34, h=22, col="#f0a3a0"):
    p.oval(cx, cy, w / 2, h / 2, "#e8c9a0")
    p.oval(cx - 2, cy, w / 2 - 4, h / 2 - 3, col, line=False)
    p.stroke(arc_d(cx - 4, cy, w * .22, h * .22, 200, 340), shade(col, .45), 2)


def sausage(p, pts, col="#b5523a", w=9):
    p.tube(smooth(pts, closed=False), col, w)
    p.stroke(smooth(pts, closed=False), shade(col, .35), 2, .7)


def fish(p, cx, cy, L=56, h=18, col="#9fb2c0", back="#5f7a8f", flip=1):
    s = flip
    body = smooth([(cx - s * L / 2, cy), (cx - s * L * .3, cy - h / 2), (cx + s * L * .15, cy - h / 2), (cx + s * L * .4, cy - 2),
                   (cx + s * L * .4, cy + 2), (cx + s * L * .15, cy + h / 2), (cx - s * L * .3, cy + h / 2 - 1)])
    tail = poly([(cx + s * L * .38, cy), (cx + s * L * .55, cy - h * .5), (cx + s * L * .5, cy), (cx + s * L * .55, cy + h * .5)])
    p.path(tail, back, width=2)
    p.path(body, col, width=2.4)
    with p.clip(body):
        p.path(smooth([(cx - s * L, cy - h), (cx + s * L, cy - h), (cx + s * L, cy - h * .15), (cx, cy - h * .05), (cx - s * L, cy - h * .2)]), back, line=False)
        p.stroke("M%s,%sh%s" % (f(cx - s * L * .3), f(cy + 2), f(s * L * .5)), WHITE, 1.6, .6)
    p.stroke("M%s,%sq%s,%s 0,%s" % (f(cx - s * L * .28), f(cy - h * .3), f(s * 4), f(h * .3), f(h * .6)), shade(back, -.3), 1.6)
    p.eye(cx - s * L * .38, cy - 2, 2.4)


def ice(p, x0, x1, y0, y1):
    p.rect(x0, y0, x1 - x0, y1 - y0, "#eef7fb", line=False)
    R = random.Random(4)
    parts = []
    for i in range(36):
        x, y = R.uniform(x0, x1), R.uniform(y0 + 3, y1)
        parts.append("M%d,%dl3,%d" % (x, y, R.choice((-1, 1))))
    p.stroke(" ".join(parts), "#bcdcea", 2.4)


def lemon(p, cx, cy, r=6):
    p.circle(cx, cy, r, "#f7d84a")
    p.circle(cx, cy, r * .65, "#fdf1a6", line=False)
    p.stroke(" ".join("M%s,%sL%s,%s" % (f(cx), f(cy), f(cx + r * .6 * math.cos(a)), f(cy + r * .6 * math.sin(a))) for a in (0, 1.05, 2.1, 3.15, 4.2, 5.25)), "#e8c33a", 1.2)


CHEESE, CHEESE_D, RIND = "#f5cf55", "#e0ae2e", "#d9a23a"


def wheel(p, cx, by, w=46, h=20, col=CHEESE, rind=RIND, cut=False):
    """a cheese wheel as a wide flat drum seen a little from above: rind band, top face (pale paste when cut=True: a
    wedge taken out of its front shows the two pale cut faces)"""
    ry = w * .16
    ty = by - h
    body = "M%s,%s V%s A%s,%s 0 0 0 %s,%s V%s Z" % (f(cx - w / 2), f(ty), f(by), f(w / 2), f(ry), f(cx + w / 2), f(by), f(ty))
    p.path(body, rind)
    p.stroke("M%s,%s A%s,%s 0 0 0 %s,%s" % (f(cx - w / 2 + 2), f(ty + h * .55), f(w / 2 - 2), f(ry), f(cx + w / 2 - 2), f(ty + h * .55)), shade(rind, .3), 1.6)
    p.oval(cx, ty, w / 2, ry, shade(rind, .22))
    if cut:
        a, b = cx - w * .2, cx + w * .2
        yb = ty + ry * .92
        p.path(poly([(cx, ty), (a, yb), (a, by + ry * .92), (b, by + ry * .92), (b, yb)]), col, line=outline(col), width=2)
        p.stroke("M%s,%sV%s" % (f(cx), f(ty), f(by + ry * .6)), CHEESE_D, 2)
        for hx, hy in ((-.1, .45), (.1, .7), (-.12, .85)):
            p.circle(cx + w * hx, ty + h * hy + 3, 2, CHEESE_D, line=False)


def wedge(p, x0, by, w=42, h=26, col=CHEESE, rind=RIND):
    d = p.poly([(x0, by), (x0 + w, by), (x0 + w, by - h)], col)
    p.stroke("M%s,%sL%s,%s" % (f(x0 + 3), f(by - 1), f(x0 + w - 1), f(by - h + 3)), rind, 3)
    with p.clip(d):
        for hx, hy, r in ((.62, .25, 3.5), (.82, .45, 2.5), (.78, .15, 2)):
            p.circle(x0 + w * hx, by - h * hy, r, CHEESE_D, line=False)


# ---- shelves, chillers, freezers, produce ------------------------------------------------------------------------------
@A("shop-shelf", "Shop shelf", note="EMPTY gondola, front view. Boards' top surfaces y 100/160/220 (x 22..234), header "
   "y 18..44 with a blank panel centred at (128,31), plinth y 226..240")
def shop_shelf(p):
    floor_shadow(p, 4, 252)
    back = p.rect(22, 44, 212, 182, PEG, line=False)
    with p.clip(back):
        p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="3.2" stroke-linecap="round"/>' % (
            " ".join("M%d,%dh0" % (x, y) for x in range(32, 234, 14) for y in range(54, 226, 14)), shade(PEG, -.22)))
        for y in BOARDS:   # the shadow under each board on the pegboard
            p.rect(22, y + 6, 212, 7, shade(PEG, -.12), line=False)
    p.path(rect_d(22, 44, 212, 182), "none", line=outline(PEG), width=2)
    p.rect(12, 226, 232, 14, DARK, width=2.4)
    p.rect(14, 228, 228, 3, shade(DARK, .3), line=False)
    post(p, 10, 22, 18, 240)
    post(p, 234, 246, 18, 240)
    for y in BOARDS: board(p, 22, 234, y)
    header(p, 8, 248, 18, 44, TEAL, panel=(52, 21))


@A("multideck-chiller", "Multideck chiller", note="open front, no doors. Boards' top surfaces y 100/160/220 (x 22..234), "
   "canopy y 6..40, grille y 226..240")
def multideck_chiller(p):
    floor_shadow(p, 4, 252)
    back = p.rect(22, 40, 212, 186, COOL, line=False)
    with p.clip(back):
        for y in BOARDS: p.rect(22, y + 6, 212, 7, shade(COOL, -.1), line=False)
        p.rect(22, 40, 212, 10, "#fbfdf0", line=False, opacity=.8)   # light from the canopy strip
        p.path(poly([(150, 40), (186, 40), (96, 226), (60, 226)]), WHITE, line=False, opacity=.35)   # one glint
    p.path(rect_d(22, 40, 212, 186), "none", line=outline(COOL), width=2)
    for x0 in (8, 234):
        d = p.rect(x0, 6, 14, 234, OFFWHITE)
        p.sheen(d, x0 + 3, x0 + 6, WHITE, .9)
    for y in BOARDS: board(p, 22, 234, y, STEEL)
    grille(p, 8, 248, 226, 240, DARK, n=2)
    cd = p.rect(6, 6, 244, 34, OFFWHITE, r=4)
    with p.clip(cd):
        p.rect(6, 12, 244, 6, TEAL, line=False)
        p.rect(6, 18, 244, 2, MINT, line=False)
        p.rect(6, 32, 244, 8, "#fff8d2", line=False)          # the light strip under the canopy
    p.path(cd, "none", line=outline(OFFWHITE))
    p.stroke("M10,32H246", outline("#fff8d2"), 1.4)


@A("chest-freezer", "Chest freezer", word="freezer", note="low island freezer; front panel top edge y 176 (x 10..246), "
   "glass-lid rim y 170..178; goods heaped with bottoms at y 178; y < 170 empty")
def chest_freezer(p):
    floor_shadow(p, 4, 252)
    bd = p.rect(10, 176, 236, 58, WHITE)
    with p.clip(bd):
        p.rect(10, 176, 236, 5, shade(WHITE, -.08), line=False)
        p.rect(10, 210, 236, 12, TEAL, line=False)
        p.rect(10, 222, 236, 3, MINT, line=False)
    p.path(bd, "none", line=outline(OFFWHITE))
    p.rect(14, 232, 228, 8, DARK, width=2)
    p.rect(24, 196, 208, 8, "#9aa4ae", r=4, width=2)           # the grey bump rail
    p.stroke("M28,198.5H228", "#d3dae1", 1.4)
    for x0 in (8, 230):                                         # rounded, slightly darker end panels
        p.rect(x0, 174, 18, 62, "#e3e8eb", r=7)
        p.rect(x0 + 3, 212, 12, 10, shade(TEAL, -.15), line=False)
    for cx in (48, 208):
        p.stroke(" ".join("M%s,%sL%s,%s" % (f(cx - 5 * math.cos(a)), f(216 - 5 * math.sin(a)), f(cx + 5 * math.cos(a)), f(216 + 5 * math.sin(a)))
                          for a in (math.pi / 2, math.pi / 6, -math.pi / 6)), WHITE, 2)
    # the sliding glass lids' rim: pale blue, a glint and the lid seams
    p.rect(12, 171.2, 232, 5.3, "#bfe0ee", r=2, line="#6f9fb4", width=1.6)
    p.stroke("M20,172.8H96 M142,172.8H200", WHITE, 1.6, .9)
    p.stroke("M70,171V176 M128,171V176 M186,171V176", "#6f9fb4", 1.6)
    p.rect(8, 176, 240, 3, STEEL, width=1.4)


@A("produce-stand", "Produce stand", note="empty angled crates; front lips y 150 (upper, x 38..218) and y 214 (lower, "
   "x 12..244); fruit bottoms go at y 148 / 212")
def produce_stand(p):
    floor_shadow(p, 6, 250)
    W, WD, WL = WOOD, WOOD_D, WOOD_L
    # the back frame: two posts and a blank chalkboard sign
    for x in (40, 208):
        p.rect(x, 36, 8, 190, WD, width=2.4)
    sg = p.rect(58, 30, 140, 32, "#2f4a3c", r=3)
    p.path(rect_d(58, 30, 140, 32, 3), "none", line=WL, width=4)
    p.path(rect_d(58, 30, 140, 32, 3), "none", line=outline(WD), width=1.6)
    p.path(smooth([(128, 41, 0), (135, 38), (138, 46), (133, 55), (128, 53, 0), (123, 55), (118, 46), (121, 38)], t=.8), "none", line="#e9efe8", width=2.2)
    p.stroke("M128,41q0,-5 3,-7", "#e9efe8", 2)
    p.leaf((131, 37), (139, 33), 5, "none", line="#e9efe8", width=1.8)

    def crates(x0, x1, lip, n, depth, front_h):
        # crate interiors (back wall + floor), seen above the front lip because the crates tilt toward us
        w = (x1 - x0) / n
        for i in range(n):
            a = x0 + i * w
            ins = p.poly([(a + 3, lip - depth), (a + w - 3, lip - depth), (a + w, lip), (a, lip)], shade(W, -.32), width=2.2)
            with p.clip(ins):
                p.stroke("M%s,%sH%s" % (f(a), f(lip - depth * .45), f(a + w)), shade(W, -.45), 1.6)
            # side boards of the crate, slanting back
            p.poly([(a, lip), (a + 3, lip - depth), (a + 7, lip - depth), (a + 5, lip)], shade(W, -.12), width=2)
            p.poly([(a + w, lip), (a + w - 3, lip - depth), (a + w - 7, lip - depth), (a + w - 5, lip)], shade(W, -.12), width=2)
        # the front boards: two slats with a gap, the top one's upper edge is the lip
        for i in range(n):
            a = x0 + i * w
            p.rect(a + 1, lip, w - 2, front_h * .5, W, width=2.4)
            p.rect(a + 1, lip + front_h * .5 + 3, w - 2, front_h * .5 - 3, shade(W, -.06), width=2.4)
            p.stroke("M%s,%sH%s" % (f(a + 6), f(lip + 4), f(a + w - 10)), WL, 1.6, .8)
            p.rect(a + 1, lip, 6, front_h, shade(W, -.18), width=2)
            p.rect(a + w - 7, lip, 6, front_h, shade(W, -.18), width=2)

    # the upper tier's legs (behind the lower crates)
    for x in (52, 196):
        p.rect(x, 176, 8, 40, WD, width=2.2)
    crates(38, 218, 150, 3, 22, 26)
    p.rect(14, 196, 228, 18, shade(W, -.4), line=False)    # shadow under the upper tier on the lower crates' backs
    crates(12, 244, 214, 4, 24, 22)
    for x in (16, 238):
        p.rect(x - 4, 236, 10, 4, WD, width=1.6)


# ---- service counters (person behind: x 70..186, y < 150 kept transparent) -------------------------------------------
@A("checkout-counter", "Checkout", word="checkout", note="conveyor belt from the left to the till; counter top y 150; "
   "x 70..186 above it empty for the cashier")
def checkout_counter(p):
    floor_shadow(p, 4, 252)
    p.rect(12, 226, 232, 14, DARK, width=2.4)
    bd = p.rect(8, 158, 240, 68, TEAL)
    with p.clip(bd):
        p.rect(8, 158, 240, 6, MINT, line=False)
        p.rect(176, 158, 72, 68, shade(TEAL, -.18), line=False)
        p.rect(20, 176, 140, 38, shade(TEAL, .12), r=4, width=2)
    p.path(bd, "none", line=outline(TEAL))
    # the belt (left) with its end roller, the scanner glass, the bagging well on the right
    p.rect(6, TOP, 140, 10, BLACK, r=5)
    p.stroke(" ".join("M%d,%sv6" % (x, TOP + 1) for x in range(18, 140, 12)), shade(BLACK, .3), 1.6)
    p.circle(140, TOP + 5.5, 4, STEEL, width=2)
    p.rect(146, TOP, 34, 9, STEEL, width=2.2)
    p.rect(152, TOP + 2, 22, 4, "#3a3f47", width=1.2)
    p.stroke("M154,%sh18" % f(TOP + 4), "#e84a4a", 1.6)
    p.rect(180, TOP + 2, 68, 7, shade(STEEL, -.12), width=2)
    p.rect(190, TOP - 16, 58, 18, shade(STEEL, -.05), width=2.2)   # the bagging well's back lip
    p.stroke("M194,%sH244" % f(TOP - 10), CHROME, 2)
    # a divider bar lying on the belt
    p.rect(20, TOP - 6, 36, 6, "#7b8590", r=3, width=2)
    # the till monitor on its post (right of the cashier) and the card reader on a stalk
    p.rect(224, 70, 6, TOP - 86, STEEL_D, width=2)
    p.path(poly([(204, 50), (246, 46), (248, 80), (206, 84)]), BLACK)
    p.path(poly([(209, 54), (242, 51), (243, 76), (210, 79)]), "#2f8f86", line=False)
    p.path(poly([(211, 56), (226, 55), (220, 76), (211, 77)]), "#5bb7ad", line=False, opacity=.6)
    p.stroke("M200,%sV120" % f(TOP - 16), STEEL_D, 3)
    p.path(poly([(191, 98), (209, 96), (211, 124), (193, 126)]), DARK, width=2.4)
    p.rect(196, 103, 11, 6, "#8fd3c0", width=1.2)
    p.stroke("M197,114h3 M202,114h3 M197,119h3 M202,119h3", "#c9ced4", 2)


def window_counter(p, body, top, goods, back=PALE, band=None, guard_y=108, plinth=None):
    wd = counter(p, body, top, goods, back, band=band, plinth=plinth)
    if guard_y: guard(p, 14, 242, guard_y)
    return wd


@A("bakery-counter", "Bakery counter", word="bakery", note="counter top y 150; breads and cakes in the glass front "
   "y 165..225; bread baskets on the side walls only (x < 60, x > 196)")
def bakery_counter(p):
    floor_shadow(p, 4, 252)
    # wall shelves of bread baskets at the sides behind the counter
    for x0 in (10, 198):
        p.rect(x0, 30, 48, 120, "#e8d6b8", line=False)
        for y in (70, 112):
            bk = p.path(poly([(x0 + 2, y), (x0 + 46, y), (x0 + 42, y + 22), (x0 + 6, y + 22)]), "#c9965a")
            with p.clip(bk):
                p.stroke(" ".join("M%s,%sv22" % (f(x0 + 6 + i * 7), f(y)) for i in range(6)), shade("#c9965a", -.25), 1.6)
                p.stroke("M%s,%sH%s" % (f(x0), f(y + 11), f(x0 + 48)), shade("#c9965a", -.25), 1.6)
            p.path(poly([(x0 + 2, y), (x0 + 46, y), (x0 + 42, y + 22), (x0 + 6, y + 22)]), "none", line=outline("#c9965a"))
            if y == 70:
                baguette(p, x0 + 10, y + 2, x0 + 22, y - 30, 10)
                baguette(p, x0 + 24, y + 2, x0 + 38, y - 28, 10)
            else:
                loaf(p, x0 + 15, y + 2, 20, 16); loaf(p, x0 + 33, y + 2, 20, 18, BREAD_D)
    canopy(p, 6, 250, 8, 26, "#b0502f", "#f6e7c8", n=10)

    def goods(p):
        tray(p, 22, 128, 194); tray(p, 128, 234, 194); tray(p, 22, 234, 222)
        loaf(p, 44, 189, 36, 22); loaf(p, 84, 189, 38, 20, BREAD_D, 2)
        roll(p, 110, 189, 8)
        croissant(p, 150, 189, .9)
        cake(p, 196, 189, 34, 16)
        roll(p, 222, 189, 8, CRUST)
        baguette(p, 26, 214, 110, 208, 12)
        for x in (128, 146, 164): roll(p, x, 218, 8, BREAD)
        cake(p, 206, 218, 40, 14, "#6b3d26", "#f6eedf", RED)
    window_counter(p, WOOD, "#e9e2d4", goods, PALE)


@A("deli-counter", "Meat counter", note="counter top y 150; meats on trays in the glass front y 165..225; sausages "
   "hang only at the sides")
def deli_counter(p):
    floor_shadow(p, 4, 252)
    p.stroke("M8,30H248", STEEL_D, 3)
    for x0 in (14, 200):
        for i in range(4):
            x = x0 + i * 12
            p.stroke("M%s,30v6" % f(x + 4), STEEL_D, 1.6)
            sausage(p, [(x + 4, 36), (x + 6, 60 + (i % 2) * 10), (x + 3, 84 + (i % 2) * 14)], "#a8452f" if i % 2 else "#c46a3a", 9)
    p.rect(8, 10, 240, 16, RED, r=3)
    p.rect(8, 10, 240, 16, "none", r=3)

    def goods(p):
        tray(p, 22, 128, 196); tray(p, 128, 234, 196); tray(p, 22, 128, 222); tray(p, 128, 234, 222)
        steak(p, 46, 184); steak(p, 84, 186, 32, 18, "#b83a36")
        ham(p, 158, 184); salami(p, 192, 186, 10); salami(p, 214, 184, 9)
        sausage(p, [(30, 212), (60, 206), (90, 214), (118, 207)], "#c46a3a", 10)
        for x in (146, 172, 198): p.oval(x, 212, 11, 6, "#d97f76")
        p.circle(222, 211, 7, "#7fb54a")   # a sprig of parsley
    window_counter(p, WHITE, STEEL, goods, "#f4f8fa", band=RED)


@A("fish-counter", "Fish counter", note="counter top y 150; fish on crushed ice in the glass front y 165..225")
def fish_counter(p):
    floor_shadow(p, 4, 252)
    canopy(p, 6, 250, 8, 26, "#2f6fa8", WHITE, n=10)
    # side boards with a hanging net and a float
    for x0 in (14, 204):
        p.stroke(" ".join("M%s,32L%s,100" % (f(x0 + i * 8), f(x0 + 8 + i * 6)) for i in range(5)) + " " +
                 " ".join("M%s,%sH%s" % (f(x0), f(40 + i * 14), f(x0 + 36)) for i in range(5)), "#b8a27a", 1.6)
        p.circle(x0 + 20, 104, 7, ORANGE)

    def goods(p):
        ice(p, 18, 238, 182, 224)
        fish(p, 60, 186, 62, 18, "#a7b9c6", "#56738a")
        fish(p, 128, 190, 56, 16, "#e7a98f", "#c96a5a", -1)
        fish(p, 192, 186, 60, 18, "#b9c7a4", "#6f8a5c")
        for x in (40, 104, 168, 222): lemon(p, x, 204)
        fish(p, 84, 212, 52, 15, "#c3ccd4", "#6a7c8c", -1)
        fish(p, 166, 214, 58, 16, "#a7b9c6", "#56738a")
        for x, y in ((210, 212), (222, 218), (34, 214)):   # prawns
            p.path("M%d,%d a7,6 0 1 1 13,-2" % (x - 7, y + 2), "none", line=outline("#e9775a"), width=7)
            p.path("M%d,%d a7,6 0 1 1 13,-2" % (x - 7, y + 2), "none", line="#e9775a", width=4)
    window_counter(p, "#e9f1f6", STEEL, goods, "#eef7fb", band="#2f6fa8")


@A("cheese-counter", "Cheese counter", note="counter top y 150; drum wheels (wax rinds, one cut) and wedges in the glass "
   "front y 165..225; wheels stacked on side shelves")
def cheese_counter(p):
    floor_shadow(p, 4, 252)
    WAX, DARKR, NAT = "#c8342e", "#4a3a2a", "#d9a23a"
    for x0 in (10, 198):
        for y in (96, 148):
            p.rect(x0, y, 48, 5, WOOD_D, width=2)
        wheel(p, x0 + 24, 88, 44, 16, rind=WAX if x0 < 100 else NAT); wheel(p, x0 + 24, 66, 40, 14, rind=DARKR)
        wheel(p, x0 + 24, 140, 44, 18, rind=NAT if x0 < 100 else WAX); wheel(p, x0 + 24, 117, 38, 14, rind=DARKR)
    canopy(p, 6, 250, 8, 26, "#7a2333", "#f2c230", n=10)

    def goods(p):
        tray(p, 22, 234, 198); tray(p, 22, 234, 222)
        wheel(p, 52, 186, 52, 16, rind=WAX, cut=True); wedge(p, 86, 192, 40, 22)
        wheel(p, 152, 186, 48, 15, rind=DARKR)
        wedge(p, 182, 192, 46, 26, "#f3e3a8", WAX)
        wedge(p, 26, 219, 40, 20, "#fbe9a0", DARKR)
        wheel(p, 104, 212, 56, 14, rind=NAT)
        for x in (148, 172):
            p.rect(x, 205, 18, 14, "#f7f0d8")   # small soft cheeses
        wedge(p, 196, 219, 36, 22)
    window_counter(p, "#6d4a30", "#d9c9a3", goods, PALE)


@A("pick-and-mix", "Pick and mix", note="counter top y 150; clear sweet bins in the front y 165..225; scoops and bags at "
   "the sides; x 70..186 above y 150 empty")
def pick_and_mix(p):
    floor_shadow(p, 4, 252)
    p.rect(12, 226, 232, 14, "#5a2f6b", width=2.4)
    bd = p.rect(8, 158, 240, 68, "#a05bb8")
    cols = [RED, YELLOW, GREEN, ORANGE, PINK, BLUE, "#7a4a2a", "#f6f0e6"]
    R = random.Random(7)
    bins, gl, lids = [], [], []

    def sweets(x0, y0, x1, y1, c, n):
        lvl = y0 + (y1 - y0) * .42
        p.rect(x0 + 2.5, lvl, x1 - x0 - 5, y1 - lvl - 2.5, shade(c, .55), line=False)
        pts = " ".join("M%d,%dh0" % (round(R.uniform(x0 + 6, x1 - 6)), round(R.uniform(lvl, y1 - 6))) for _ in range(n))
        p.stroke(pts, outline(c), 9.5)
        p.stroke(pts, c, 6.5)
    k = 0
    for y0, y1 in ((164, 192), (196, 224)):
        for i in range(6):
            x0 = 14 + i * 38
            bins.append(rect_d(x0, y0, 34, y1 - y0, 3)); lids.append(rect_d(x0 + 4, y0 - 3, 26, 5, 2))
            gl.append("M%d,%dl8,%d" % (x0 + 6, y1 - 4, -(y1 - y0) + 8))
    for x0 in (14, 210):
        for j in range(3):
            y = 72 + j * 26
            bins.append(rect_d(x0, y, 32, 24, 3)); gl.append("M%d,%dl6,-16" % (x0 + 5, y + 20))
    p.path(" ".join(bins), "#eef6f8", line=outline("#c9dde5"), width=2.4)
    for y0, y1 in ((164, 192), (196, 224)):
        for i in range(6):
            x0 = 14 + i * 38
            sweets(x0, y0, x0 + 34, y1, cols[k % len(cols)], 9); k += 1
    for x0 in (14, 210):
        for j in range(3):
            y = 72 + j * 26
            sweets(x0, y, x0 + 32, y + 24, cols[(j * 3 + x0 + 1) % len(cols)], 6)
        p.rect(x0 - 2, 68, 36, 6, "#a05bb8", width=2)
    p.stroke(" ".join(gl), WHITE, 3, .7)
    p.path(" ".join(lids), "#d9e8ee", width=2)
    p.rect(6, TOP, 244, 9, "#d9b8e3")
    p.path("M50,%s l10,-26 l6,2 l-8,24 Z" % f(TOP), CHROME, width=2)    # a scoop standing in its holder
    p.oval(60, TOP - 26, 7, 4, CHROME, rot=-20, width=2)
    p.rect(196, TOP - 34, 14, 34, "#f3ead6", width=2)              # paper bags
    p.stroke("M199,%sv28 M203,%sv28" % (f(TOP - 31), f(TOP - 31)), "#d8cbae", 1.4)
    canopy(p, 6, 250, 8, 28, "#e86aa0", "#fff2f8", n=10)


@A("news-kiosk", "News kiosk", note="indoor booth: roof y < 32, magazine racks on the side columns, newspapers and "
   "sweets in the counter front; x 70..186 above y 150 empty")
def news_kiosk(p):
    floor_shadow(p, 4, 252)
    KC = TEAL
    for x0 in (8, 196):
        p.rect(x0, 26, 52, 200, shade(KC, -.15))
        for j, y in enumerate((40, 76, 112)):     # magazines standing in the rack
            for i, c in enumerate(((RED, YELLOW, GREEN), (PINK, BLUE, ORANGE), (PURPLE, "#3fb0b0", RED))[j]):
                mx = x0 + 5 + i * 15
                p.rect(mx, y, 13, 30, c, width=2)
                p.rect(mx + 2, y + 4, 9, 3, WHITE, line=False, opacity=.8)
                p.rect(mx + 2, y + 12, 9, 10, shade(c, .45), line=False)
            p.rect(x0 + 2, y + 26, 48, 6, STEEL, width=2)
    p.rect(4, 8, 248, 22, KC, r=3)
    p.rect(4, 24, 248, 6, MINT, line=False)
    p.path(rect_d(4, 8, 248, 22, 3), "none", line=outline(KC))

    def goods(p):
        for i in range(5):     # folded newspapers in a rack
            x = 22 + i * 26
            p.rect(x, 172, 24, 48, "#f4f1e8", width=2)
            p.rect(x + 3, 176, 18, 4, BLACK, line=False)
            p.rect(x + 3, 184, 10, 10, "#9aa0a8", line=False)
            p.stroke(" ".join("M%s,%sh%s" % (f(x + 3), f(y), 18 if y > 196 else 6) for y in range(184, 216, 4)), "#9aa0a8", 1.3)
        for i, c in enumerate((RED, BLUE, YELLOW, GREEN, PURPLE, ORANGE)):     # sweets bars in a tray
            x = 158 + (i % 3) * 25
            y = 176 if i < 3 else 202
            p.rect(x, y, 22, 16, c, width=2)
            p.rect(x + 3, y + 6, 16, 4, shade(c, .5), line=False)
    counter(p, "#e9eef3", KC, goods, "#fafbfd", band=MINT)


@A("coffee-kiosk", "Coffee kiosk", note="coffee bar: big espresso machine (x > 186), grinder and cup stack at the left, "
   "solid wooden front with a cup emblem, small pastry window; x 70..186 above y 150 empty")
def coffee_kiosk(p):
    floor_shadow(p, 4, 252)
    CB = "#5a3a28"
    p.rect(8, 6, 240, 26, "#2b2b2f", r=3)
    for i, c in enumerate((WHITE, "#d9b88a", WHITE)):       # a menu board: cup pictograms + dash rows
        x = 30 + i * 80
        p.path("M%s,14 h12 l-2,10 h-8 Z" % f(x), c, line=False)
        p.stroke("M%s,17 h3 v4 h-3" % f(x + 12), c, 1.6)
        p.stroke("M%s,16h26 M%s,22h18" % (f(x + 22), f(x + 22)), "#9aa0a8", 2)
    # the espresso machine, right of the barista: big steel body, two group heads with portafilters, steam wand
    for i in range(3):                                       # cups warming on top, one stacked
        p.rect(194 + i * 17, 62, 14, 11, WHITE, r=(1, 1, 4, 4), width=2)
    p.rect(203, 52, 14, 11, WHITE, r=(1, 1, 4, 4), width=2)
    p.rect(190, 72, 58, 8, "#8f99a3", width=2.2)
    m = p.rect(192, 80, 54, 70, "#c3cad1", r=3)
    with p.clip(m):
        p.rect(192, 80, 54, 18, "#b0302a", line=False)
        p.rect(232, 80, 14, 70, shade("#c3cad1", -.15), line=False)
    p.sheen(m, 196, 201, WHITE, .6)
    p.path(m, "none", line=outline("#c3cad1"))
    p.circle(219, 89, 6, WHITE, width=2)                     # pressure gauge
    p.stroke("M219,89 l3,-3", BLACK, 1.4)
    for x in (204, 230):
        p.rect(x - 8, 104, 16, 8, "#6b737c", width=2)
        p.rect(x - 9, 112, 18, 6, BLACK, width=2)
        p.limb((x + 8, 115), (x + 20 if x < 220 else x + 14, 113), 5, 5, BLACK)
    p.stroke("M246,100 q8,10 2,30", STEEL_D, 3)               # steam wand
    p.rect(196, 136, 46, 8, "#4a4f57", width=2)              # drip tray
    p.rect(200, 126, 10, 10, WHITE, r=(0, 0, 3, 3), width=1.8)
    # a grinder (bean hopper on a dark body) and a stack of takeaway cups at the left
    p.path(poly([(18, 84), (48, 84), (40, 108), (26, 108)]), "#e6eef1", line=outline(STEEL), width=2)
    with p.clip(poly([(18, 84), (48, 84), (40, 108), (26, 108)])):
        p.stroke(" ".join("M%d,%dh0" % (x, y) for x in range(22, 46, 6) for y in range(92, 108, 5)), "#6b3d26", 5)
    p.rect(22, 106, 22, 36, "#2b2b2f", r=3)
    p.rect(26, 128, 14, 6, STEEL_D, width=1.6)
    p.rect(18, 140, 30, 10, "#2b2b2f", r=2, width=2.2)
    for j in range(5):
        p.path(poly([(52, 150 - j * 9), (66, 150 - j * 9), (67, 141 - j * 9), (51, 141 - j * 9)]), "#f4ede0", width=2)
        p.rect(52, 146 - j * 9, 14, 2.5, "#a35f37", line=False)
    p.rect(50, 101, 18, 5, CB, r=2, width=1.8)

    def pastries(p):
        croissant(p, 196, 190, .8)
        for x in (190, 216):
            p.rect(x - 9, 206, 18, 13, "#f3d7a0", r=3)    # muffins
            p.oval(x, 206, 11, 6, "#7a4a2a")
    counter(p, CB, "#d8c3a4", pastries, PALE, win=(172, 168, 240, 222))
    # the solid wooden front: plank lines and a large cup emblem
    with p.clip(rect_d(8, 160, 162, 66)):
        p.stroke(" ".join("M8,%dH170" % y for y in (178, 196, 214)), shade(CB, -.25), 1.6)
    p.circle(90, 192, 25, "#d8c3a4", line=outline("#d8c3a4"), width=2.4)
    p.path("M75,184 H101 L98,203 Q97,207 93,207 H83 Q79,207 78,203 Z", WHITE, width=2.2)
    p.path("M101,188 q8,1 6,8 q-2,5 -8,4", "none", line=outline(WHITE), width=2.6)
    p.oval(88, 209, 17, 3.5, WHITE, width=2)
    p.stroke("M84,172 q-4,4 0,8 M92,170 q-4,5 0,10", "#6b3d26", 2.2)


@A("flower-kiosk", "Flower kiosk", note="buckets of flowers at the sides and in the front shelf y 165..225; x 70..186 "
   "above y 150 empty")
def flower_kiosk(p):
    floor_shadow(p, 4, 252)
    FG = "#3f7f4f"
    canopy(p, 6, 250, 8, 28, FG, "#f4efd8", n=10)
    flowers = [RED, YELLOW, PINK, "#f5f5f5", PURPLE, ORANGE, "#d43f6f", BLUE]
    R = random.Random(3)

    def bunches(specs):
        """specs: (cx, by, w, h, colour, bucket); stems, leaves and buckets merged into one path each (small SVG)"""
        stems, leaves, buckets = [], [], {}
        for cx, by, w, h, c, bucket in specs:
            for i in range(5):
                stems.append("M%d,%dL%d,%d" % (cx + (i - 2) * 2, by - 8, round(cx - w * .4 + i * w * .2), by - h))
            for sx, tx, ty in ((-4, cx - w * .55, by - h * .55), (4, cx + w * .55, by - h * .5)):
                bx, bby = cx + sx, by - 10
                mx, my = (bx + tx) / 2, (bby + ty) / 2
                L = math.hypot(tx - bx, ty - bby); nx, ny = -(ty - bby) / L * 8, (tx - bx) / L * 8
                leaves.append("M%d,%d Q%d,%d %d,%d Q%d,%d %d,%dZ" % (bx, bby, mx + nx, my + ny, tx, ty, mx - nx, my - ny, bx, bby))
            buckets.setdefault(bucket, []).append(poly([(cx - w * .32, by - 12), (cx + w * .32, by - 12), (cx + w * .26, by), (cx - w * .26, by)]))
        p.stroke(" ".join(stems), "#3a8a3e", 2.6)
        p.path(" ".join(leaves), "#4fa04f", width=2)
        for cx, by, w, h, c, bucket in specs:
            heads = " ".join("M%d,%dh0" % (round(cx - w * .4 + i * w * .2), round(by - h + R.uniform(-3, 3))) for i in range(5))
            p.stroke(heads, outline(c), 17)
            p.stroke(heads, c, 13)
            p.stroke(heads, shade(c, -.35) if c != YELLOW else ORANGE, 4.5)
        for col, ds in buckets.items(): p.path(" ".join(ds), col, width=2.4)
    # tall buckets on side stands
    side = []
    for x0, cs in ((10, (RED, YELLOW)), (198, (PINK, PURPLE))):
        p.rect(x0, 112, 48, 6, WOOD_D, width=2)
        p.rect(x0 + 4, 118, 6, 32, WOOD_D, width=2); p.rect(x0 + 38, 118, 6, 32, WOOD_D, width=2)
        side += [(x0 + 13, 112, 24, 56, cs[0], "#7a9aa8"), (x0 + 36, 112, 24, 64, cs[1], STEEL)]
    bunches(side)

    def goods(p):
        p.rect(18, 216, 220, 8, WOOD_D, line=False)
        bunches([(36 + i * 31, 216, 26, 42 if i % 2 else 48, flowers[i % len(flowers)], "#7a9aa8" if i % 2 else STEEL) for i in range(7)])
    counter(p, "#6f9a5a", WOOD_L, goods, "#f1f6e8", glass=False)


@A("info-desk", "Information desk", word="information", note="curved desk, top y 150; the white 'i' on blue sign "
   "hangs at y 6..52; x 70..186 above y 150 empty")
def info_desk(p):
    floor_shadow(p, 4, 252, h=8)
    # the hanging sign
    p.stroke("M112,0V8 M144,0V8", STEEL_D, 1.6)
    p.rect(104, 6, 48, 46, "#2f62b8", r=8)
    p.circle(128, 17, 4.5, WHITE, line=False)
    p.rect(123.5, 25, 9, 20, WHITE, r=3, line=False)
    # the curved desk: its front bulges toward us (the lower edge curves down in the middle)
    body = "M8,158 Q128,178 248,158 L248,226 Q128,246 8,226 Z"
    p.path("M14,226 Q128,246 242,226 L242,236 Q128,252 14,236 Z", DARK, width=2.4)
    bd = p.path(body, TEAL)
    with p.clip(bd):
        p.path("M8,176 Q128,196 248,176 L248,182 Q128,202 8,182 Z", MINT, line=False)
        for x in (60, 196):
            p.stroke("M%s,150V250" % f(x), shade(TEAL, -.2), 2)
        p.path(rect_d(196, 150, 60, 100), shade(TEAL, -.15), line=False)
    p.path(body, "none", line=outline(TEAL))
    top = p.path("M4,%s L252,%s L252,156 Q128,176 4,156 Z" % (f(TOP), f(TOP)), "#e9eef1")
    p.stroke("M8,152.5 H248", WHITE, 1.6)
    # a small leaflet stand and a bell on the top, outside the person's area
    p.rect(24, 126, 26, 24, "#f4f1e8", width=2)
    p.rect(28, 130, 18, 6, "#2f62b8", line=False)
    p.stroke("M28,140h18 M28,144h12", "#9aa0a8", 1.4)
    p.path("M206,150 a10,10 0 0 1 20,0 Z", "#d4a845", width=2)
    p.circle(216, 138, 2.5, "#d4a845", width=1.4)


@A("office-desk", "Office desk", word="office", note="desk top y 150; monitor at the right, papers left, knee space "
   "open (the person sits behind); x 70..186 above y 150 empty")
def office_desk(p):
    floor_shadow(p, 4, 252)
    p.rect(68, 160, 120, 34, shade(WOOD, -.35), width=2.4)    # modesty panel
    for x0 in (10, 188):
        pd = p.rect(x0, 158, 58, 80, WOOD)
        grain(p, pd, x0, 158, x0 + 58, 238, shade(WOOD, -.18), 2)
        for j in range(3):
            y = 166 + j * 24
            p.rect(x0 + 5, y, 48, 20, shade(WOOD, .08), width=2)
            p.rect(x0 + 21, y + 8, 16, 4, STEEL, width=1.6)
    p.rect(4, TOP, 248, 9, WOOD_L)
    p.stroke("M8,152H248", shade(WOOD_L, .45), 1.6)
    p.path(poly([(16, 148), (52, 146), (56, 141), (20, 143)]), WHITE, width=2)
    p.path(poly([(18, 143), (54, 141), (56, 136), (22, 138)]), "#f4f1e8", width=2)
    p.rect(52, 124, 12, 25, "#3f6fc0", width=2)
    p.stroke("M55,124l-3,-14 M59,124l3,-12", "#d6413a", 2.6)
    p.rect(214, 134, 12, 16, STEEL_D, width=2)
    p.rect(202, 146, 36, 4, STEEL_D, width=2)
    p.rect(192, 72, 56, 64, BLACK, r=4)
    p.rect(197, 77, 46, 50, "#3c7fa8", line=False)
    p.path(poly([(199, 79), (216, 79), (206, 125), (199, 125)]), "#6aa8cc", line=False, opacity=.6)
    p.circle(220, 131.5, 1.6, "#8fd3c0", line=False)


# ---- back of house and small fixtures (1 tile: x 40..216) -------------------------------------------------------------
@A("egg-stand", "Egg stand", note="1 tile (x 40..216): a wooden stand of stacked pulp egg trays")
def egg_stand(p):
    floor_shadow(p, 36, 220)
    W = WOOD
    p.rect(40, 20, 176, 22, shade(W, -.2), r=3)        # little roof board
    p.path(poly([(34, 26), (128, 6), (222, 26)]), "#b0502f")
    for x in (44, 202): p.rect(x, 40, 10, 196, WOOD_D)
    TR = "#d8cbb2"
    for k, y in enumerate((112, 172, 228)):
        p.rect(48, y, 160, 8, W, width=2.4)
        # a stack of trays: edges of the lower trays, the top one shows its eggs
        n = 3 if k < 2 else 2
        for j in range(n):
            ty = y - 8 - j * 8
            p.path(smooth([(60, ty + 8, 0), (58, ty, 0)] + [(64 + i * 22 + 11, ty + 3) for i in range(6)] + [(198, ty, 0), (196, ty + 8, 0)], t=.6), TR, width=2)
        ey = y - 8 - n * 8
        for i in range(6):
            p.oval(75 + i * 22, ey + 1, 10, 13, ("#f2e4cf", "#d9a877", "#f5efe4")[(i + k) % 3], width=2.2)
        p.path(smooth([(58, ey + 6, 0)] + [(64 + i * 22 + (11 if i % 2 else 0), ey + 2 + (2 if i % 2 else -2)) for i in range(7)] + [(198, ey + 6, 0), (196, ey + 10, 0), (60, ey + 10, 0)], t=.5), TR, width=2)


@A("self-checkout", "Self-checkout", note="1 tile (x 40..216): kiosk with a screen of abstract tiles, scanner glass, "
   "card reader and a bagging shelf")
def self_checkout(p):
    floor_shadow(p, 36, 220)
    # bagging shelf on the right with its bag holder frame
    p.rect(150, 132, 64, 8, STEEL, width=2.4)
    p.stroke("M156,132V92 H208 V132", STEEL_D, 3)
    p.path("M160,96 L204,96 L200,132 L164,132 Z", "#f2f4f5", width=2, opacity=.9)
    p.rect(176, 140, 8, 96, STEEL_D, width=2)
    p.rect(160, 230, 40, 8, DARK, width=2)
    # the kiosk body
    bd = p.rect(42, 118, 110, 120, TEAL, r=(4, 4, 2, 2))
    with p.clip(bd):
        p.rect(42, 150, 110, 4, MINT, line=False)
        p.rect(130, 118, 22, 120, shade(TEAL, -.2), line=False)
    p.path(bd, "none", line=outline(TEAL))
    p.rect(46, 112, 102, 14, STEEL, r=3)                      # the scanner plate
    p.rect(66, 114, 50, 8, "#3a3f47", width=1.6)
    p.stroke("M70,118h42", "#e84a4a", 1.6)
    # the screen on its neck, tilted toward the shopper
    p.rect(88, 84, 14, 30, STEEL_D, width=2)
    p.path(poly([(52, 30), (140, 26), (142, 88), (50, 92)]), BLACK)
    p.path(poly([(57, 35), (135, 32), (137, 82), (55, 86)]), "#e9f3f2", line=False)
    for i, c in enumerate((TEAL, ORANGE, "#5bb7ad", YELLOW)):
        x = 62 + (i % 2) * 36; y = 40 + (i // 2) * 21
        p.rect(x, y, 30, 16, c, r=3, line=False)
    p.rect(98, 77, 34, 6, GREEN, r=3, line=False)
    # card reader and coin slot on the body
    p.rect(60, 164, 26, 34, DARK, r=3, width=2)
    p.rect(64, 168, 18, 8, "#8fd3c0", width=1.2)
    p.stroke("M65,184h4 M72,184h4 M79,184h3 M65,190h4 M72,190h4 M79,190h3", "#c9ced4", 2)
    p.rect(100, 170, 22, 6, BLACK, width=1.6)
    p.rect(96, 206, 30, 10, BLACK, width=1.6)


@A("staff-lockers", "Staff lockers", word="locker", note="1 tile (x 40..216): a row of three metal lockers on a plinth")
def staff_lockers(p):
    floor_shadow(p, 36, 220)
    LC = "#6f8fa8"
    p.rect(42, 226, 172, 14, DARK, width=2.4)
    p.rect(40, 24, 176, 6, shade(LC, -.25), width=2)
    for i in range(3):
        x = 40 + i * 58.67
        d = p.rect(x, 30, 58.67, 196, LC)
        with p.clip(d):
            p.rect(x + 46, 30, 13, 196, shade(LC, -.15), line=False)
        p.path(d, "none", line=outline(LC))
        p.stroke(" ".join("M%s,%sh%s" % (f(x + 14), f(y), 30) for y in range(42, 72, 7)), shade(LC, -.45), 2.4)
        p.stroke(" ".join("M%s,%sh%s" % (f(x + 14), f(y), 30) for y in range(190, 216, 7)), shade(LC, -.45), 2.4)
        p.rect(x + 40, 116, 8, 28, CHROME, r=3, width=2)
        p.rect(x + 12, 90, 26, 14, WHITE, width=1.8)      # blank name card
        p.sheen(d, x + 5, x + 9, WHITE, .3)
    p.rect(40, 30, 176, 196, "none")


@A("stock-pallet", "Stock pallet", word="pallet", note="1 tile (x 40..216): cartons stretch-wrapped on a wooden pallet")
def stock_pallet(p):
    floor_shadow(p, 36, 220)
    PW = "#d6b07a"
    # the pallet: top deck, blocks, bottom boards
    p.rect(40, 214, 176, 8, PW, width=2.4)
    for x in (42, 118, 194): p.rect(x, 222, 20, 12, shade(PW, -.15), width=2.2)
    p.rect(40, 234, 176, 6, PW, width=2)
    for x in (80, 156): p.rect(x, 216, 2, 4, shade(PW, -.35), line=False)
    # the cartons in three layers
    tapes = "#e3c690"
    cs = [(44, 158, 56, 56), (100, 158, 56, 56), (156, 158, 56, 56),
          (44, 102, 84, 56), (128, 102, 84, 56),
          (50, 52, 56, 50), (106, 52, 52, 50), (158, 64, 48, 38)]
    for i, (x, y, w, h) in enumerate(cs):
        carton(p, x, y, w, h, (CARD, shade(CARD, .08), shade(CARD, -.06))[i % 3], tapes)
        if i in (1, 3, 6):  # a printed arrow pictogram (this way up)
            p.stroke("M%s,%sv-12 m-5,5 l5,-5 l5,5" % (f(x + w * .25), f(y + h - 10)), "#6b4a2a", 2)
    # the stretch wrap: a pale sheet over it all with glints
    wrap = rect_d(42, 58, 172, 160, 4)
    p.path(wrap, "#e8f3f7", line="#a9c3cc", width=2, opacity=.28)
    with p.clip(wrap):
        p.stroke("M42,90 L214,80 M42,150 L214,136 M42,196 L214,186", WHITE, 4, .55)
        p.stroke("M60,58 L48,218 M190,58 L204,218", WHITE, 3, .5)


@A("roll-cage", "Roll cage", note="1 tile (x 40..216): a wheeled wire cage with cartons, front view")
def roll_cage(p):
    floor_shadow(p, 36, 220)
    # cartons inside (behind the mesh)
    for x, y, w, h, c in ((50, 176, 70, 46, CARD), (122, 168, 82, 54, shade(CARD, .08)), (56, 120, 64, 52, shade(CARD, -.05)),
                          (128, 132, 56, 36, CARD), (62, 84, 50, 36, shade(CARD, .1))):
        carton(p, x, y, w, h, c)
    p.rect(44, 222, 168, 8, STEEL_D, width=2.4)                # base deck
    for x in (56, 200): castor(p, x, 240, 6)
    for x in (44, 206): p.rect(x, 28, 6, 196, STEEL)
    p.rect(44, 28, 168, 6, STEEL)
    cage = rect_d(50, 34, 156, 188)
    mesh(p, cage, 50, 34, 206, 222, 13, STEEL_D, 1.8)
    p.rect(44, 124, 168, 5, STEEL, width=2)                    # a cross bar


@A("pallet-jack", "Pallet jack", note="hand pallet truck, side view, forks to the right, tiller handle at the left")
def pallet_jack(p):
    floor_shadow(p, 36, 222)
    PJ = "#e4572e"
    # forks with the load rollers at their tips
    p.rect(92, 214, 124, 12, PJ, r=(0, 4, 4, 0))
    p.rect(96, 216, 116, 3, shade(PJ, .35), line=False)
    for x in (196, 182): p.circle(x, 232, 7, BLACK)
    p.rect(176, 226, 26, 4, DARK, width=1.6)
    # the hydraulic body and the steer wheel
    bd = p.path("M64,226 L64,170 Q64,158 76,158 L98,158 L104,226 Z", PJ)
    p.rect(74, 120, 16, 42, STEEL, r=3)                        # pump cylinder
    p.sheen(rect_d(74, 120, 16, 42, 3), 77, 80, WHITE, .6)
    p.circle(82, 226, 13, BLACK)
    p.circle(82, 226, 5, STEEL, line=False)
    # the tiller: a long bar leaning back to a loop grip
    p.limb((82, 124), (48, 40), 8, 8, PJ)
    p.path("M36,44 Q30,22 48,16 Q66,12 66,32 Q64,42 54,44 Z", "none", line=outline(BLACK), width=10)
    p.path("M36,44 Q30,22 48,16 Q66,12 66,32 Q64,42 54,44 Z", "none", line=BLACK, width=6)
    p.stroke("M54,30 l8,-8", STEEL, 3)                         # the lift lever


@A("trolley-bay", "Trolley bay", note="a row of six nested shopping trolleys (side view, facing right) under a teal "
   "shelter with a sign plate")
def trolley_bay(p):
    floor_shadow(p, 4, 252)
    for x in (12, 238): p.rect(x, 30, 6, 210, STEEL_D, width=2)
    p.path("M4,34 L252,34 L246,18 L10,18 Z", TEAL)
    p.rect(4, 34, 248, 5, MINT, width=2)
    p.rect(60, 42, 136, 20, TEAL, r=3, width=2.2)              # the sign plate under the roof: a trolley pictogram
    p.stroke("M112,46 l4,4 h22 l-3,8 h-17 Z M120,60h.1 M134,60h.1", WHITE, 2.2)
    p.stroke("M18,226 H238", STEEL_D, 3)                        # the floor rail
    ch = "#aeb7c0"
    n, step = 6, 22
    wheels = set()
    for i in range(n):
        x = 40 + i * step
        bk = poly([(x, 100), (x + 84, 100), (x + 72, 156), (x + 12, 156)])
        p.path(bk, WHITE, line=False, opacity=.35)
        with p.clip(bk):
            p.stroke(" ".join("M%d,96V160" % xx for xx in range(x + 4, x + 84, 9)) + " " +
                     " ".join("M%d,%dH%d" % (x - 2, y, x + 86) for y in range(110, 156, 11)), ch, 1.8)
        p.path(bk, "none", line=outline(ch), width=5.5)
        p.path(bk, "none", line=ch, width=2.8)
        p.tube("M%d,156 L%d,218 M%d,156 L%d,218 M%d,218 H%d" % (x + 12, x + 6, x + 72, x + 72, x + 6, x + 72), ch, 3.5, width=1.6)
        p.tube("M%d,188 H%d" % (x + 9, x + 72), ch, 3, width=1.4)      # the lower tray rail
        p.tube("M%d,100 L%d,86" % (x, x - 12), ch, 4, width=1.6)       # grey handle bar
        p.rect(x - 22, 79, 14, 9, RED, r=4, width=2)                   # red grip
        wheels.update((x + 6, x + 72))
    for wx in sorted(wheels):
        p.circle(wx, 231, 7, BLACK, width=2)
        p.circle(wx, 231, 2.4, ch, line=False)


@A("basket-stack", "Basket stack", note="1 tile: a stack of nested plastic shopping baskets on a little base")
def basket_stack(p):
    floor_shadow(p, 36, 220)
    BC = RED
    p.rect(50, 226, 156, 14, DARK, r=3, width=2.4)
    rims = [62 + j * 16 for j in range(7)]
    # top to bottom: each basket shows a strip of its wall below its rim; the next (lower) rim covers the strip's foot
    for j, y in enumerate(rims):
        last = j == len(rims) - 1
        y1 = 226 if last else y + 20
        wd = p.path(poly([(52, y + 4), (204, y + 4), (204 - (12 if last else 1), y1), (52 + (12 if last else 1), y1)]), shade(BC, -.06))
        with p.clip(wd):
            p.raw('<path d="%s" fill="%s"/>' % (" ".join("M%d,%dh8v%dh-8Z" % (x, y + 9, (y1 - y - 14) if last else 6) for x in range(60, 196, 14)), shade(BC, -.38)))
            if last: p.raw('<path d="%s" fill="%s"/>' % (" ".join("M%d,%dh8v6h-8Z" % (x, yy) for x in range(66, 190, 14) for yy in range(y + 30, 220, 14)), shade(BC, -.38)))
        p.path(wd, "none", line=outline(BC), width=2.4)
        p.rect(46, y - 4, 164, 9, shade(BC, .1) if j == 0 else BC, r=3, width=2.4)
    # the top basket's two handles
    y = rims[0] - 2
    for x0, x1 in ((64, 118), (138, 192)):
        d = "M%s,%s C%s,%s %s,%s %s,%s" % (f(x0), f(y), f(x0), f(y - 60), f(x1), f(y - 60), f(x1), f(y))
        p.path(d, "none", line=outline(BLACK), width=9)
        p.path(d, "none", line=BLACK, width=5)
    p.rect(110, 186, 36, 12, WHITE, r=3, width=2)             # a blank label plate on the bottom basket


@A("sliding-doors", "Automatic doors", note="wall piece 2 tiles wide: frame x 8..248, y 20..240, two glass panels "
   "slightly open, sensor box on top")
def sliding_doors(p):
    AL = "#9aa4ae"
    p.rect(118, 6, 20, 14, DARK, r=3, width=2.4)                # the motion sensor
    p.circle(128, 13, 3, "#e84a4a", line=False)
    p.rect(8, 20, 240, 28, AL)                                  # header with the motor housing
    p.rect(12, 26, 232, 4, shade(AL, .4), line=False)
    for x in (8, 236): p.rect(x, 48, 12, 192, AL)               # jambs
    p.rect(20, 236, 216, 4, STEEL_D, width=1.6)                 # floor track
    for x0, x1 in ((24, 118), (138, 232)):                      # the two leaves, a gap between them
        lf = p.rect(x0, 50, x1 - x0, 186, AL, width=2.6)
        gl = p.rect(x0 + 7, 57, x1 - x0 - 14, 172, GLASS, line=outline(AL), width=1.8, opacity=.75)
        glints(p, gl, x0 + 7, 57, x1 - 7, 229, n=2, op=.75, w=6)
        hx = x1 - 4 if x0 < 128 else x0 + 4
        p.rect(hx - 2, 120, 4, 40, shade(AL, -.25), width=1.2)
    p.stroke("M24,140H118 M138,140H232", WHITE, 3, .5)          # the safety band on the glass
    p.rect(118, 236, 20, 4, "#f2c230", line=False)


@A("wet-floor-sign", "Wet floor sign", note="1 tile: yellow A-frame with a slipping-figure pictogram")
def wet_floor_sign(p):
    floor_shadow(p, 40, 216)
    Y = "#f5c518"
    p.path(poly([(108, 26), (148, 26), (204, 236), (52, 236)]), shade(Y, -.25))      # the back leg peeking out
    fr = p.path(poly([(102, 30), (154, 30), (196, 238), (60, 238)]), Y)
    p.rect(114, 38, 28, 10, shade(Y, -.4), r=5, width=2)                              # the carry hole
    tri = poly([(128, 76), (176, 170), (80, 170)])
    p.path(tri, Y, line=BLACK, width=6)
    # the slipping figure: head, body thrown back, legs kicking up, a puddle
    k = BLACK
    p.circle(118, 112, 6, k, line=False)
    p.limb((120, 120), (130, 140), 7, 7, k, line=False)
    p.limb((130, 140), (148, 128), 6, 5, k, line=False)
    p.limb((130, 140), (120, 158), 6, 5, k, line=False)
    p.limb((122, 124), (106, 132), 5, 4, k, line=False)
    p.limb((124, 124), (140, 112), 5, 4, k, line=False)
    p.path(smooth([(100, 164), (120, 160), (150, 162), (158, 166), (130, 168), (104, 168)]), k, line=False)
    p.rect(84, 190, 88, 8, shade(Y, -.25), r=3, line=False)
    p.rect(92, 206, 72, 8, shade(Y, -.25), r=3, line=False)


@A("cleaning-trolley", "Cleaning trolley", note="1 tile: janitor cart with a bucket and wringer, mop, bottles, bin bag")
def cleaning_trolley(p):
    floor_shadow(p, 36, 220)
    FR = "#4a6f8a"
    # the mop leaning in the bucket
    p.limb((96, 196), (70, 36), 6, 6, "#c3cad1")
    # frame: two shelves and uprights
    for x in (120, 204): p.rect(x, 100, 7, 126, FR, width=2.2)
    p.rect(118, 96, 92, 8, FR, width=2.2)
    p.rect(118, 158, 92, 8, FR, width=2.2)
    p.rect(44, 218, 166, 8, FR, width=2.2)
    for x in (52, 116, 200): castor(p, x, 240, 6)
    # bottles on the top shelf
    for x, c, h in ((134, "#3fa9d6", 40), (156, "#7bd15a", 46), (180, "#e86aa0", 36)):
        p.rect(x - 8, 96 - h, 16, h, c, r=4, width=2.2)
        p.rect(x - 4, 96 - h - 8, 8, 9, WHITE, width=1.8)
        p.rect(x - 6, 96 - h * .6, 12, h * .35, WHITE, line=False, opacity=.75)
    # a bin bag hanging in the lower bay
    p.path(smooth([(130, 166, 0), (196, 166, 0), (200, 196), (190, 214), (136, 214), (126, 196)]), "#f2c230")
    p.stroke("M146,180 l6,20 M176,178 l-4,22", shade("#f2c230", -.3), 2)
    # the yellow bucket with its press wringer
    bk = p.path(poly([(48, 150), (112, 150), (106, 216), (54, 216)]), "#f5c518")
    p.rect(44, 144, 72, 10, shade("#f5c518", -.1), r=3)
    p.rect(60, 118, 40, 28, "#3a3f47", r=4, width=2.4)
    p.limb((96, 124), (118, 96), 6, 6, "#3a3f47")
    p.oval(86, 120, 12, 5, "#d8dee3", width=2)                 # mop head in the wringer
    p.stroke("M80,124 q-4,10 2,20 M88,124 q2,10 -2,20", "#d8dee3", 4)


@A("floor-scrubber", "Floor scrubber", note="walk-behind scrubber dryer, side view facing right, handle at the left")
def floor_scrubber(p):
    floor_shadow(p, 36, 222)
    BC, YC = "#2f62b8", "#f2c230"
    # the brush deck under the front, the squeegee at the back
    p.rect(118, 214, 92, 16, YC, r=4)
    p.rect(122, 230, 84, 6, "#4a3a2a", line=False)
    p.stroke(" ".join("M%d,230v8" % x for x in range(126, 206, 6)), "#4a3a2a", 2)
    p.path("M44,228 L80,228 L78,238 L46,238 Z", BLACK, width=2)
    p.stroke("M62,214 V228", STEEL_D, 3)
    # the tank body
    bd = p.path(smooth([(56, 214, 0), (56, 132), (70, 112), (150, 104), (198, 118), (212, 150), (212, 214, 0)], t=.7), BC)
    with p.clip(bd):
        p.rect(40, 150, 200, 6, shade(BC, .35), line=False)
        p.rect(40, 192, 200, 30, shade(BC, -.2), line=False)
    p.path(bd, "none", line=outline(BC))
    p.oval(140, 108, 24, 6, shade(BC, .3), width=2)             # the tank lid
    p.circle(96, 214, 14, BLACK)
    p.circle(96, 214, 5, STEEL, line=False)
    # the handle bar with controls
    p.limb((62, 130), (36, 70), 8, 8, STEEL_D)
    p.rect(22, 58, 34, 16, BLACK, r=6)
    p.rect(30, 62, 10, 5, "#7bd15a", line=False)


@A("construction-fence", "Construction fence", note="2 tiles: two mesh fence panels on concrete feet with a red-white "
   "board across")
def construction_fence(p):
    floor_shadow(p, 4, 252)
    for x0 in (10, 128):
        fr = rect_d(x0, 40, 118, 186, 3)
        mesh(p, fr, x0, 40, x0 + 118, 226, 11, "#8f99a3", 1.6)
        p.path(fr, "none", line=outline(STEEL), width=7)
        p.path(fr, "none", line=STEEL, width=4)
    for x in (10, 128, 246):         # concrete feet with the clamped posts
        p.rect(x - 16, 222, 32, 18, "#a8a49c")
        p.rect(x - 4, 214, 8, 14, STEEL_D, width=2)
    p.rect(124, 76, 10, 14, STEEL_D, width=2); p.rect(124, 176, 10, 14, STEEL_D, width=2)
    # the red-white board tied across
    bd = p.rect(18, 112, 220, 24, WHITE)
    with p.clip(bd):
        for i in range(-2, 14):
            p.path(poly([(18 + i * 26, 136), (32 + i * 26, 112), (45 + i * 26, 112), (31 + i * 26, 136)]), RED, line=False)
    p.path(bd, "none", line=outline(RED))


@A("scaffold-tower", "Scaffold tower", word="scaffold", note="1 tile: mobile aluminium scaffold tower with planks, "
   "guard rails and castors")
def scaffold_tower(p):
    floor_shadow(p, 36, 220)
    AL, PL = "#b8c0c8", "#d6a24e"
    for x in (50, 206): p.rect(x - 4, 14, 8, 212, AL)
    p.stroke(" ".join("M54,%sH202" % y for y in (60, 100, 140, 180)), outline(AL), 7)
    p.stroke(" ".join("M54,%sH202" % y for y in (60, 100, 140, 180)), AL, 4)
    # rungs on the left frame, diagonal braces
    p.stroke("M54,180 L202,100 M54,140 L202,60", outline(AL), 6)
    p.stroke("M54,180 L202,100 M54,140 L202,60", AL, 3.5)
    # the platform plank with its toe boards at the top, guard rails above
    p.rect(54, 100, 148, 10, PL)
    p.rect(54, 92, 148, 8, "#e86a2a")
    p.stroke("M54,30H202 M54,48H202", outline(AL), 6)
    p.stroke("M54,30H202 M54,48H202", AL, 3.5)
    p.rect(54, 182, 148, 8, PL, width=2.4)
    p.rect(46, 222, 164, 6, AL, width=2)
    for x in (50, 206): castor(p, x, 240, 6)


@A("cement-bags", "Cement bags", word="cement", note="1 tile: flat paper sacks in brick bond (3 + 2 + 1) on a low pallet, "
   "the top one torn open with grey powder spilling")
def cement_bags(p):
    floor_shadow(p, 32, 224)
    SC, BND, PW = "#dccb9f", "#2f62b8", "#d6b07a"
    W, H = 60, 30

    def sack(x, y, c=SC, torn=False):
        if torn:
            d = ("M%s,%s Q%s,%s %s,%s L%s,%s L%s,%s L%s,%s L%s,%s L%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" %
                 (f(x + 8), f(y), f(x + W / 2), f(y - 3), f(x + W - 6), f(y + 1), f(x + W - 2), f(y + 7), f(x + W - 7), f(y + 12),
                  f(x + W - 1), f(y + 17), f(x + W - 6), f(y + 23), f(x + W - 6), f(y + H), f(x + W / 2), f(y + H + 3), f(x + 8), f(y + H),
                  f(x - 3), f(y + H / 2), f(x + 8), f(y)))
        else:
            d = ("M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" %
                 (f(x + 8), f(y), f(x + W / 2), f(y - 3), f(x + W - 8), f(y), f(x + W + 3), f(y + H / 2), f(x + W - 8), f(y + H),
                  f(x + W / 2), f(y + H + 3), f(x + 8), f(y + H), f(x - 3), f(y + H / 2), f(x + 8), f(y)))
        p.path(d, c)
        with p.clip(d):
            p.rect(x + W * .32, y - 4, W * .3, H + 8, BND, line=False)
            p.rect(x + W * .4, y + 8, W * .14, 6, WHITE, line=False, opacity=.85)
            p.rect(x - 4, y + H - 6, W + 8, 8, shade(c, -.12), line=False)
        p.path(d, "none", line=outline(c), width=2.6)
        # folded ends with a stitched seam
        p.stroke("M%s,%sv%s" % (f(x + 5), f(y + 4), H - 8), shade(c, -.3), 1.6)
        if not torn: p.stroke("M%s,%sv%s" % (f(x + W - 5), f(y + 4), H - 8), shade(c, -.3), 1.6)
        p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="1.3" stroke-dasharray="2 2.5"/>' % (
            "M%s,%sv%s" % (f(x + 9), f(y + 4), H - 8) + ("" if torn else " M%s,%sv%s" % (f(x + W - 9), f(y + 4), H - 8)), shade(c, -.4)))
        return d
    # the low pallet
    p.rect(34, 222, 188, 7, PW, width=2.2)
    for x in (36, 120, 202): p.rect(x, 229, 18, 8, shade(PW, -.15), width=1.8)
    p.rect(34, 236, 188, 4, PW, width=1.6)
    for i in range(3): sack(38 + i * 60, 193, shade(SC, (-.04, .03, -.02)[i]))
    for i in range(2): sack(68 + i * 60, 162, shade(SC, (.04, -.03)[i]))
    sack(98, 131, shade(SC, .02), torn=True)
    # grey powder: the torn mouth, a drift spilling onto the sack below, a small heap on the floor
    G, GD = "#b9bab5", "#8e8f8a"
    p.path("M152,138 Q158,142 158,150 Q156,158 152,160 Z", "#4a4a46", width=1.6)
    p.path(smooth([(152, 146, 0), (160, 147), (168, 156), (178, 160), (184, 163, 0), (150, 163, 0)], t=.7), G, line=GD, width=2)
    p.stroke("M162,152h.1 M172,159h.1 M186,166h.1 M190,172h.1", GD, 2.4)
    p.path(smooth([(194, 241, 0), (202, 233), (213, 229), (224, 233), (232, 241, 0)], t=.8), G, line=GD, width=2)
    p.stroke("M198,238h.1 M228,239h.1 M236,240h.1", GD, 2.4)


@A("bottle-return", "Bottle return machine", note="1 tile: reverse vending machine with a round bottle hole and a "
   "crate hatch")
def bottle_return(p):
    floor_shadow(p, 36, 220)
    BC = "#3f8f5f"
    bd = p.rect(44, 18, 168, 220, "#e9eef1", r=6)
    with p.clip(bd):
        p.rect(44, 18, 168, 44, BC, line=False)
        p.rect(44, 62, 168, 4, MINT, line=False)
        p.rect(186, 18, 26, 220, shade("#e9eef1", -.12), line=False)
    p.path(bd, "none", line=outline("#e9eef1"))
    # a recycling-arrows pictogram on the header (three bent arrows in a triangle)
    # a bottle pictogram with a return arrow on the header
    p.path("M102,54 V36 Q102,32 106,30 V24 H112 V30 Q116,32 116,36 V54 Z", WHITE, line=False)
    p.stroke("M124,32 A12,12 0 1 1 124,52", WHITE, 4)
    p.path("M118,48 L126,56 L128,46 Z", WHITE, line=False)
    p.rect(146, 76, 30, 22, "#21323a", width=2)           # small screen
    p.rect(150, 80, 14, 6, "#5bd1a0", line=False)
    # the round bottle hole with its light ring
    p.circle(100, 112, 30, "#c3cad1")
    p.circle(100, 112, 21, "#1d2428", line="#7fd3e8", width=4)
    p.path("M84,118 L116,104 L120,112 L88,124 Z", "#58ab6a", line=False, opacity=.85)   # a bottle half inserted (seen in)
    p.rect(146, 108, 30, 10, "#3a3f47", width=2)          # receipt slot
    p.circle(161, 136, 10, BC, width=2.4)                       # the button
    p.circle(161, 136, 4, MINT, line=False)
    # crate hatch below
    p.rect(60, 164, 112, 56, "#c3cad1", r=4)
    p.rect(68, 172, 96, 40, "#3a3f47", width=2)
    p.rect(68, 172, 96, 6, "#5a6068", line=False)


# ---- small props (normal icons on GROUND) -----------------------------------------------------------------------------
@A("shop-scale", "Shop scale", note="countertop digital scale: steel pan on a flat body, a raised display")
def shop_scale(p):
    p.shadow(128, 210, h=10)
    fd, td, sd = p.box(36, 186, 168, 40, 18, 14, "#e9eef1")
    p.rect(100, 196, 56, 20, "#21323a", r=3, width=2)
    p.stroke("M106,206h10 M120,206h10 M134,206h10", "#5bd1a0", 4)
    p.rect(46, 202, 14, 6, TEAL, line=False); p.rect(176, 202, 14, 6, ORANGE, line=False)
    pan = p.path(poly([(44, 178), (204, 178), (216, 166), (60, 166)]), STEEL)
    p.sheen(pan, 90, 120, WHITE, .5, slant=-40)
    p.path(poly([(48, 178), (200, 178), (200, 184), (48, 184)]), STEEL_D, width=2)
    # the raised customer display on its post
    p.rect(180, 96, 10, 72, STEEL_D, width=2)
    p.box(146, 66, 72, 34, 8, 6, "#e9eef1")
    p.rect(152, 72, 60, 22, "#21323a", width=2)
    p.stroke("M158,83h12 M174,83h12 M190,83h14", "#5bd1a0", 5)


@A("shopping-list", "Shopping list", note="a paper slip with tick boxes and scribbles (no text), a little pencil")
def shopping_list(p):
    p.shadow(128, 160, h=9)
    with p.group("rotate(-6 128 128)"):
        pd = p.path("M66,28 H190 V214 L182,222 L174,214 L166,222 L158,214 L150,222 L142,214 L134,222 L126,214 L118,222 "
                    "L110,214 L102,222 L94,214 L86,222 L78,214 L70,222 L66,214 Z", "#fbf8ef")
        p.rect(66, 28, 124, 10, "#f39ab8", line=False)
        p.path(pd, "none", line=outline("#fbf8ef"))
        for i in range(6):
            y = 58 + i * 26
            p.rect(80, y - 8, 14, 14, WHITE, line="#5a6a80", width=2)
            if i in (0, 2, 3):
                p.stroke("M82,%s l4,5 l9,-12" % f(y - 1), "#3f9a52", 3.2)
            R = random.Random(i)
            pts = [(104, y)]
            x = 104
            end = 176 - R.uniform(0, 40)
            while x < end:
                x += R.uniform(5, 8); pts.append((x, y + R.uniform(-2.5, 2.5)))
            p.stroke(smooth(pts, closed=False, t=.8), "#3f5fa8", 2.4)
            if i in (0, 2, 3): p.stroke("M102,%sH%s" % (f(y), f(end + 2)), "#3f5fa8", 1.6, .8)
    p.limb((178, 196), (218, 120), 9, 9, YELLOW)
    p.path(poly([(176, 192), (182, 198), (172, 210)]), "#e6c28e", width=2)


@A("loyalty-card", "Loyalty card", note="the shop's own plastic loyalty card: teal with a mint star, no text")
def loyalty_card(p):
    p.shadow(128, 200, y=208, h=10)
    with p.group("rotate(-10 128 128)"):
        d = rect_d(30, 66, 196, 124, 14)
        p.path(rect_d(32, 70, 196, 124, 14), TEAL_D)
        p.path(d, TEAL)
        with p.clip(d):
            p.path(smooth([(20, 150), (90, 128), (160, 150), (240, 120), (240, 200), (20, 200)]), shade(TEAL, .18), line=False)
            p.rect(30, 162, 196, 6, MINT, line=False)
            p.sheen(d, 60, 90, WHITE, .2, slant=-30)
        p.path(d, "none", line=outline(TEAL))
        p.path(regular_d(86, 112, 26, 5), "none")
        star = poly([(86 + (26 if i % 2 == 0 else 11) * math.sin(math.radians(36 * i)),
                      112 - (26 if i % 2 == 0 else 11) * math.cos(math.radians(36 * i))) for i in range(10)])
        p.path(star, MINT, line=WHITE, width=2.4)
        p.rect(130, 98, 72, 8, shade(TEAL, .5), r=4, line=False)
        p.rect(130, 114, 48, 8, shade(TEAL, .5), r=4, line=False)
        p.rect(44, 176, 120, 6, WHITE, r=3, line=False, opacity=.55)


@A("queue-barrier", "Queue barrier", note="1 tile: two chrome posts on round bases with a teal retractable belt")
def queue_barrier(p):
    floor_shadow(p, 36, 220)
    for x in (60, 196):
        p.oval(x, 232, 22, 7, DARK)
        d = p.rect(x - 6, 56, 12, 176, CHROME)
        p.sheen(d, x - 4, x - 1, WHITE, .8)
        p.rect(x - 10, 48, 20, 22, STEEL_D, r=4)
        p.oval(x, 48, 10, 3, CHROME, width=2)
    p.rect(66, 56, 124, 12, TEAL, width=2.4)
    p.rect(66, 60, 124, 3, MINT, line=False)
    p.rect(186, 54, 8, 16, DARK, width=2)
