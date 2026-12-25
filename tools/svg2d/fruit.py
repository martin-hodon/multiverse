"""fruit.py -- 2D pictures of fruit (and nuts and olives, fruit in the culinary sense): food/fruit/<id>.
The apple is the sample in samples.py. Helpers in producelib.py."""
import math, random
from core import asset, shade, outline, mix, smooth, f, rot_pts, poly
from producelib import (lobed_widths, _ref, use, clip_ref, pathd, clipd, stamp, circle_d, oval, fit, ruffle, GY, LEAF, STALK, WHITE, ell, body, sweep, sweep_d, arc_spine, taper, lumpy, spiky, calyx,
                        dots, seed_dots, grid_in, inside, drupes, stalk, frond, palmate, stripes, meridians, citrus_half, shadow)


def _round(p, cx, cy, rx, ry, col, **kw):
    return body(p, ell(cx, cy, rx, ry), col, (cx, cy, rx, ry), **kw)


# ---- stone fruit, pomes ------------------------------------------------------------------------------------------------
@asset("food/fruit/cherries", "Cherries", three_d="items/food/cherries")
def cherries(p):
    red = "#b5142e"
    shadow(p, 128, 170)
    p.leaf((128, 44), (176, 22), 24, LEAF, bend=-.12, vein=shade(LEAF, -.35))
    stalk(p, (126, 44), (86, 152), 5, "#6f8a3a", 4)
    stalk(p, (128, 44), (170, 162), 5, "#6f8a3a", 4)
    for cx, cy, r in [(86, 184, 40), (168, 188, 37)]:
        d = smooth([(cx, cy - r * .78), (cx + r * .6, cy - r * .95), (cx + r, cy - r * .2), (cx + r * .72, cy + r * .7),
                    (cx, cy + r * .98), (cx - r * .72, cy + r * .7), (cx - r, cy - r * .2), (cx - r * .6, cy - r * .95)])
        body(p, d, red, (cx, cy, r, r), dark=-.3, gloss=.6)
    p.circle(126, 44, 4, "#6f8a3a")


@asset("food/fruit/peach", "Peach", three_d="items/food/peach")
def peach(p):
    base, blush = "#f8b86c", "#e8603e"
    shadow(p, 128, 180)
    cx, cy, rx, ry = 128, 156, 92, 74
    # wider than tall, a cleft at the stem where the deep suture starts
    d = smooth([(cx - 6, cy - ry * .78), (cx + rx * .5, cy - ry), (cx + rx, cy - ry * .2), (cx + rx * .85, cy + ry * .6), (cx + rx * .25, cy + ry),
                (cx - rx * .35, cy + ry * .96), (cx - rx * .88, cy + ry * .55), (cx - rx, cy - ry * .2), (cx - rx * .6, cy - ry * .98)])
    pid = _ref(p, d)
    use(p, pid, base, line=outline(blush))
    with clip_ref(p, pid):
        pathd(p, smooth([(cx - 22, cy - 90), (cx + 100, cy - 90), (cx + 100, cy + 30), (cx + 40, cy + 56), (cx - 10, cy + 24), (cx - 26, cy - 20)]), blush, line=False)
        use(p, pid, "none", line=shade(base, -.25), width=26, opacity=.35)
        oval(p, cx - 48, cy - 22, 26, 18, WHITE, rot=-30, line=False, opacity=.18)
        p.stroke(smooth([(cx - 6, cy - ry * .8), (cx - 26, cy - 30), (cx - 30, cy + 20), (cx - 18, cy + ry)], closed=False), shade(blush, -.15), 9, .5)
    use(p, pid, "none", line=outline(blush))
    p.stroke(smooth([(cx - 6, cy - ry * .78), (cx - 24, cy - 30), (cx - 28, cy + 20), (cx - 16, cy + ry * .95)], closed=False), shade(blush, -.35), 3.2)
    stalk(p, (cx - 6, cy - ry * .8), (cx, cy - ry * .8 - 16), 7)
    p.leaf((cx, cy - ry * .8 - 12), (cx + 72, cy - ry - 36), 28, LEAF, bend=-.1, vein=shade(LEAF, -.35))


@asset("food/fruit/apricot", "Apricot")
def apricot(p):
    base, blush, flesh = "#f4a23a", "#e2702a", "#f7b84a"
    shadow(p, 128, 200)
    # a whole apricot behind, a halved one in front showing its stone
    cx, cy, r = 92, 150, 62
    d = smooth([(cx, cy - r * .85), (cx + r * .7, cy - r * .95), (cx + r, cy - r * .1), (cx + r * .7, cy + r * .75), (cx, cy + r),
                (cx - r * .72, cy + r * .75), (cx - r, cy - r * .1), (cx - r * .7, cy - r * .95)])
    pathd(p, d, base)
    with clipd(p, d):
        oval(p, cx + 40, cy - 30, 50, 40, blush, line=False, opacity=.7)
        oval(p, cx + 30, cy + 60, 70, 26, shade(base, -.18), line=False)
    pathd(p, d, "none", line=outline(blush))
    p.stroke(smooth([(cx - 2, cy - r * .84), (cx - 16, cy - 10), (cx - 10, cy + r * .9)], closed=False), shade(blush, -.3), 3)
    stalk(p, (cx, cy - r * .84), (cx + 6, cy - r - 12), 6)
    hx, hy, hr = 172, 178, 52
    oval(p, hx, hy, hr, hr * .9, base)
    oval(p, hx, hy - 2, hr * .86, hr * .76, flesh, line=False)
    oval(p, hx + 6, hy + 8, hr * .7, hr * .5, shade(flesh, -.08), line=False, opacity=.6)
    stone = smooth([(hx - 26, hy, 0), (hx - 8, hy - 20), (hx + 18, hy - 16), (hx + 28, hy + 2), (hx + 14, hy + 18), (hx - 10, hy + 16)])
    pathd(p, stone, "#a8642e")
    p.stroke(smooth([(hx - 18, hy), (hx, hy - 4), (hx + 22, hy + 2)], closed=False), shade("#a8642e", -.3), 2)


@asset("food/fruit/plum", "Plum", three_d="items/food/plum")
def plum(p):
    skin = "#4a3474"
    bloom = "#8f86b8"
    shadow(p, 128, 210)
    for cx, cy, rx, ry, rot in [(86, 160, 54, 64, -12), (170, 166, 58, 60, 8)]:
        d = ell(cx, cy, rx, ry, rot)
        body(p, d, skin, (cx, cy, rx, ry), dark=-.3, gloss=0)
        oval(p, cx - rx * .35, cy - ry * .25, rx * .45, ry * .5, bloom, rot=rot, line=False, opacity=.45)
        p.stroke(smooth([(cx + rx * .1, cy - ry * .95), (cx + rx * .35, cy - ry * .2), (cx + rx * .25, cy + ry * .6)], closed=False), shade(skin, -.4), 2.6)
        stalk(p, (cx + rx * .05, cy - ry * .92), (cx + rx * .2, cy - ry - 18), 5)
    p.leaf((178, 92), (226, 64), 24, LEAF, bend=-.1, vein=shade(LEAF, -.35))


@asset("food/fruit/pear", "Pear", three_d="items/food/pear")
def pear(p):
    skin, russet = "#c8cf4c", "#b88a3a"
    shadow(p, 128, 150)
    d = smooth([(128, 52), (146, 62), (152, 100), (184, 140), (196, 182), (176, 220), (128, 230), (80, 220), (60, 182), (72, 140), (104, 100), (110, 62)])
    pathd(p, d, skin)
    with clipd(p, d):
        pathd(p, d, shade(skin, -.2), line=False)
        with p.group("translate(-8 -8) scale(.95) translate(6 6)"):
            pathd(p, d, skin, line=False)
        oval(p, 166, 182, 18, 24, russet, line=False, opacity=.35)
        oval(p, 88, 150, 10, 26, shade(skin, .3), line=False)
    pathd(p, d, "none", line=outline(skin))
    for x, y in [(110, 180), (140, 200), (100, 130), (150, 120), (170, 180), (120, 210)]:
        p.circle(x, y, 1.6, shade(russet, -.1), line=False)
    p.limb((128, 56), (138, 22), 7, 5, STALK)
    p.leaf((134, 34), (184, 18), 24, LEAF, bend=-.12, vein=shade(LEAF, -.35))


@asset("food/fruit/quince", "Quince")
def quince(p):
    skin = "#e4c432"
    shadow(p, 128, 180)
    pts = [(128, 66), (150, 58), (176, 74), (192, 102), (210, 140), (206, 184), (180, 218), (140, 228), (100, 224), (66, 196),
           (52, 150), (66, 108), (88, 80), (108, 70)]
    d = body(p, smooth(pts), skin, (130, 146, 80, 80), dark=-.2, gloss=0)
    with clipd(p, d):                                               # the grey down, rubbed off in places
        p.stroke(smooth([(120, 70), (114, 120), (118, 190), (130, 226)], closed=False), shade(skin, -.12), 4)
        p.stroke(smooth([(160, 66), (176, 130), (164, 210)], closed=False), shade(skin, -.12), 4)
    p.limb((130, 68), (124, 44), 8, 6, STALK)
    p.leaf((126, 50), (66, 24), 34, "#4f7a34", bend=.1, round_=.45, vein=shade("#4f7a34", -.35))
    p.leaf((130, 50), (178, 30), 22, shade("#4f7a34", .15), bend=-.1)


@asset("food/fruit/fig", "Fig", three_d="items/food/fig")
def fig(p):
    skin, rim, pulp = "#5b2e52", "#e9dfb0", "#c83a4a"
    shadow(p, 128, 200)
    cx = 88
    d = smooth([(cx, 58, 0), (cx + 14, 84), (cx + 44, 130), (cx + 54, 180), (cx + 36, 218), (cx, 226), (cx - 36, 218), (cx - 54, 180), (cx - 44, 130), (cx - 14, 84)])
    body(p, d, skin, (cx, 168, 54, 60), dark=-.3, gloss=.35)
    with clipd(p, d):
        for k in (-30, -10, 12, 32):
            p.stroke(smooth([(cx + k * .2, 70), (cx + k * .9, 150), (cx + k, 220)], closed=False), mix(skin, "#8a6a8a", .4), 2)
    stalk(p, (cx, 62), (cx + 4, 42), 8, "#6a7a3a")
    hx = 176
    half = smooth([(hx, 78, 0), (hx + 14, 102), (hx + 46, 146), (hx + 52, 192), (hx + 32, 224), (hx, 230), (hx - 32, 224), (hx - 52, 192), (hx - 46, 146), (hx - 14, 102)])
    pathd(p, half, skin)
    inner = smooth([(hx, 92, 0), (hx + 12, 112), (hx + 40, 150), (hx + 44, 190), (hx + 26, 216), (hx, 220), (hx - 26, 216), (hx - 44, 190), (hx - 40, 150), (hx - 12, 112)])
    pathd(p, inner, rim, line=False)
    core = ell(hx, 182, 30, 30)
    pathd(p, core, pulp, line=False)
    with clipd(p, core):
        r = random.Random(3)
        for a in range(36):
            t = 2 * math.pi * a / 36
            rr = r.uniform(8, 28)
            x, y = hx + rr * math.cos(t), 182 + rr * math.sin(t)
            p.stroke("M%s,%s L%s,%s" % (f(hx + rr * .5 * math.cos(t)), f(182 + rr * .5 * math.sin(t)), f(x), f(y)), shade(pulp, .3), 1.6)
            p.circle(x, y, 1.8, "#f0d070", line=False)
    pathd(p, ell(hx, 182, 8, 10), mix(pulp, rim, .4), line=False)


@asset("food/fruit/pomegranate", "Pomegranate", three_d="items/food/pomegranate")
def pomegranate(p):
    skin, pith, aril = "#b6223a", "#f0d8a8", "#d81e3e"
    shadow(p, 128, 210)
    cx, cy, r = 98, 140, 72
    crown = [(cx - 16, cy - r + 8), (cx - 20, cy - r - 18, 0), (cx - 8, cy - r - 4), (cx, cy - r - 22, 0), (cx + 8, cy - r - 4),
             (cx + 20, cy - r - 18, 0), (cx + 16, cy - r + 8)]
    p.shape(crown, shade(skin, -.15), t=.6)
    _round(p, cx, cy, r, r * .95, skin, dark=-.25, gloss=.45)
    oval(p, cx, cy - r + 6, 13, 5, shade(skin, -.35))
    # a quarter broken open in front: pale membranes full of arils
    hx, hy = 182, 190
    seg = smooth([(hx - 48, hy - 10), (hx - 20, hy - 38), (hx + 28, hy - 40), (hx + 50, hy - 4), (hx + 30, hy + 30), (hx - 20, hy + 34)])
    pathd(p, seg, skin)
    face = smooth([(hx - 40, hy - 8), (hx - 18, hy - 30), (hx + 24, hy - 32), (hx + 40, hy - 4), (hx + 24, hy + 18), (hx - 18, hy + 22)])
    pathd(p, face, pith, line=False)
    with clipd(p, face):
        pts = grid_in((hx, hy - 6, 40, 26), 10, seed=4, jitter=.12)
        stamp(p, circle_d(5), pts, aril, line=shade(aril, -.45), width=1.4)
        stamp(p, circle_d(1.4), [(x - 1.6, y - 1.6) for x, y in pts], WHITE, opacity=.7)


# ---- berries ---------------------------------------------------------------------------------------------------------
@asset("food/fruit/strawberries", "Strawberries", three_d="items/food/strawberries")
def strawberries(p):
    red, seed = "#dc2a32", "#f2d24a"
    shadow(p, 128, 200)
    for cx, cy, s, rot in [(86, 150, 1.0, -14), (168, 162, .95, 16)]:
        pts = [(cx, cy - 46 * s), (cx + 38 * s, cy - 44 * s), (cx + 48 * s, cy - 10 * s), (cx + 30 * s, cy + 36 * s),
               (cx + 4 * s, cy + 62 * s, 0), (cx - 26 * s, cy + 40 * s), (cx - 48 * s, cy - 6 * s), (cx - 38 * s, cy - 42 * s)]
        pts = rot_pts(pts, cx, cy, rot)
        d = body(p, smooth(pts), red, (cx, cy, 44 * s, 50 * s), dark=-.25, gloss=.4)
        with clipd(p, d):
            stamp(p, "M0,-2.6 C1.2,-2.6 1.6,-1 1.6,0 C1.6,1 1.2,2.6 0,2.6 C-1.2,2.6 -1.6,1 -1.6,0 C-1.6,-1 -1.2,-2.6 0,-2.6Z",
                  grid_in((cx, cy + 6, 50 * s, 60 * s), 13 * s, seed=int(cx), jitter=.1), seed)
        top = rot_pts([(cx, cy - 44 * s)], cx, cy, rot)[0]
        calyx(p, top[0], top[1], 6, 30 * s, "#4f9a34", squash=.5, w=10 * s, rot=rot, droop=8 * s)
        stalk(p, top, (top[0] + 4, top[1] - 24 * s), 6, "#4f9a34", 5)


def _cluster(p, berries, col, draw):
    for i, (x, y, r) in enumerate(sorted(berries, key=lambda b: b[1])):
        draw(p, x, y, r, col, i)


@asset("food/fruit/blueberries", "Blueberries")
def blueberries(p):
    blue, bloom = "#36477e", "#8a98c4"
    shadow(p, 128, 210)
    berries = [(70, 196, 26), (122, 202, 26), (174, 198, 26), (96, 160, 25), (150, 158, 25), (196, 168, 22), (122, 124, 23), (60, 156, 20)]

    def b(p, x, y, r, col, i):
        d = ell(x, y, r, r * .94)
        body(p, d, col, (x, y, r, r), dark=-.28, gloss=0)
        oval(p, x - r * .3, y - r * .28, r * .52, r * .44, bloom, line=False, opacity=.5)
        cx, cy = x + r * .12, y - r * .42                                     # the five-pointed crown
        star = []
        for k in range(10):
            a = math.radians(-90 + 36 * k); rr = 7 if k % 2 == 0 else 3
            star.append((cx + rr * math.cos(a), cy + rr * .55 * math.sin(a), 0))
        p.shape(star, shade(col, -.45), line=False)
    _cluster(p, berries, blue, b)


@asset("food/fruit/raspberries", "Raspberries")
def raspberries(p):
    red = "#d8284c"
    shadow(p, 128, 200)
    p.leaf((150, 170), (226, 112), 38, "#4f8a34", bend=-.08, vein=shade("#4f8a34", -.35))
    # one standing: a rounded thimble, taller than wide, its green calyx on top
    cx, cy = 90, 168
    d = smooth([(cx - 26, cy - 44), (cx, cy - 56), (cx + 26, cy - 44), (cx + 40, cy - 6), (cx + 34, cy + 34), (cx, cy + 58), (cx - 34, cy + 34), (cx - 40, cy - 6)])
    drupes(p, d, (cx, cy + 2, 38, 56), 10.5, red, seed=3)
    calyx(p, cx, cy - 52, 5, 26, "#5d8a3a", squash=.4, w=8, droop=3)
    stalk(p, (cx, cy - 54), (cx + 4, cy - 70), 4, "#5d8a3a")
    # one lying, its hollow end towards us: a ring of drupelets round the dark hollow
    hx, hy, r = 174, 192, 40
    drupes(p, ell(hx, hy, r, r * .95), (hx, hy, r, r), 10.5, shade(red, .04), seed=7)
    oval(p, hx, hy, 13, 12, "#f2c4bc")
    oval(p, hx + 1, hy + 1, 8, 7, shade(red, -.45), line=False)


@asset("food/fruit/blackberries", "Blackberries")
def blackberries(p):
    blk = "#2e1f3c"
    shadow(p, 128, 200)
    p.leaf((120, 96), (40, 62), 34, "#4f8a34", bend=.1, vein=shade("#4f8a34", -.35))
    for cx, cy, s in [(92, 166, 1.0), (176, 174, .9)]:
        d = smooth([(cx - 34 * s, cy - 44 * s), (cx, cy - 56 * s), (cx + 34 * s, cy - 44 * s), (cx + 42 * s, cy), (cx + 26 * s, cy + 46 * s),
                    (cx, cy + 56 * s), (cx - 26 * s, cy + 46 * s), (cx - 42 * s, cy)])
        drupes(p, d, (cx, cy, 40 * s, 56 * s), 8.5 * s, "#3c2a50", seed=int(cx) + 1)
        calyx(p, cx, cy - 54 * s, 5, 22 * s, "#5d8a3a", squash=.45, w=8 * s, droop=4)
        stalk(p, (cx, cy - 56 * s), (cx - 6, cy - 80 * s), 5, "#5d8a3a")


@asset("food/fruit/redcurrants", "Redcurrants")
def redcurrants(p):
    red = "#d81e2c"
    shadow(p, 128, 160)
    with p.group("translate(0 12)"):
        p.leaf((128, 36), (60, 60), 30, "#4f8a34", bend=.1, vein=shade("#4f8a34", -.35))
        for sx, sy, ex, ey, n in [(128, 34, 88, 214, 8), (132, 34, 176, 206, 7)]:
            spine = arc_spine(sx, sy, ex, ey, bow=.06 if ex < 128 else -.06, n=12)
            p.stroke(smooth(spine, closed=False), outline("#6f8a3a"), 4.5)
            p.stroke(smooth(spine, closed=False), "#6f8a3a", 2.4)
            for i in range(n):
                x, y = spine[int(2 + i * 9 / n)]
                side = 1 if i % 2 else -1
                bx, by = x + side * 13, y + 10
                p.stroke("M%s,%s L%s,%s" % (f(x), f(y), f(bx), f(by - 8)), "#6f8a3a", 2)
                r = 15 - i * .5
                p.circle(bx, by, r, red if i % 3 else shade(red, -.12))
                p.circle(bx - r * .35, by - r * .35, r * .22, WHITE, line=False, opacity=.75)
                p.circle(bx + r * .15, by + r * .2, 1.4, shade(red, -.5), line=False)
        p.circle(130, 34, 4, STALK)


@asset("food/fruit/gooseberries", "Gooseberries")
def gooseberries(p):
    g = "#9cc85a"
    shadow(p, 128, 200)
    for cx, cy, rx, ry, rot in [(80, 176, 44, 50, -20), (176, 180, 42, 48, 18), (128, 130, 42, 48, 4)]:
        d = ell(cx, cy, rx, ry, rot)
        body(p, d, g, (cx, cy, rx, ry), dark=-.18, gloss=.6)
        lines = [rot_pts(pts, cx, cy, rot) for pts in meridians(cx, cy, rx, ry, 7, k=(-.85, .85))]
        stripes(p, d, lines, shade(g, .35), 2.2)
        top = rot_pts([(cx, cy - ry)], cx, cy, rot)[0]
        bot = rot_pts([(cx, cy + ry + 8)], cx, cy, rot)[0]
        p.limb(top, rot_pts([(cx + 2, cy - ry - 14)], cx, cy, rot)[0], 4, 3, "#7a8a3a")
        p.stroke("M%s,%s L%s,%s" % (f(bot[0]), f(bot[1] - 8), f(bot[0]), f(bot[1])), "#6a5030", 3.5)


@asset("food/fruit/cranberries", "Cranberries")
def cranberries(p):
    red = "#a8162e"
    shadow(p, 128, 220)
    r = random.Random(7)
    berries = [(58, 204), (96, 208), (136, 210), (176, 206), (212, 202), (78, 174), (118, 178), (158, 176), (196, 174), (100, 146), (142, 146), (178, 146)]
    for x, y in sorted(berries, key=lambda b: b[1]):
        rx, ry = r.uniform(19, 22), r.uniform(16, 19)
        d = ell(x, y, rx, ry, r.uniform(-30, 30))
        body(p, d, red, (x, y, rx, ry), dark=-.3, gloss=.6)
        with clipd(p, d):
            oval(p, x - 4, y - 2, rx * .5, ry * .4, "#e04a4a", line=False, opacity=.45)
            p.circle(x + rx * .2, y + ry * .1, 4, shade(red, .3), line=False, opacity=.35)


@asset("food/fruit/grapes", "Bunch of grapes", three_d="items/food/grapes")
def grapes(p):
    with fit(p, .9):
        purp = "#5a3470"
        shadow(p, 128, 120)
        palmate(p, (132, 46), (196, 6), 0, "#4f8a34", lobes=5)
        stalk(p, (128, 60), (122, 24), 7, STALK)
        rows = [(70, 5, 22), (96, 5, 22), (122, 4, 22), (146, 4, 21), (170, 3, 20), (192, 2, 20), (212, 1, 18)]
        for y, n, r in rows:
            w = (n - 1) * r * 1.5
            for i in range(n):
                x = 128 - w / 2 + i * r * 1.5 + (4 if (y // 24) % 2 else -2)
                d = ell(x, y, r, r * 1.05)
                body(p, d, purp if (i + y) % 3 else shade(purp, .1), (x, y, r, r), dark=-.28, gloss=0)
                oval(p, x - r * .3, y - r * .3, r * .45, r * .4, "#9a88b8", line=False, opacity=.45)
                p.circle(x - r * .35, y - r * .4, 2.4, WHITE, line=False, opacity=.6)


# ---- citrus ----------------------------------------------------------------------------------------------------------
def _pores(p, d, box, col, step=12, seed=0):
    with clipd(p, d):
        stamp(p, circle_d(1.3), [q for q in grid_in(box, step, seed, jitter=.3) if inside(q, box, .92)], col, opacity=.5)


@asset("food/fruit/orange", "Orange", three_d="items/food/orange")
def orange(p):
    o = "#f28a18"
    shadow(p, 128, 170)
    cx, cy, r = 128, 146, 84
    d = _round(p, cx, cy, r, r * .96, o, dark=-.18, gloss=.45)
    _pores(p, d, (cx, cy, r, r), shade(o, -.3), seed=1)
    p.circle(cx + 4, cy - r * .9, 6, "#6f7a2a")
    p.leaf((cx + 6, cy - r * .92), (cx + 80, cy - r - 30), 30, "#3e7a2e", bend=-.1, vein=shade("#3e7a2e", -.35))


@asset("food/fruit/lemon", "Lemon", three_d="items/food/lemon")
def lemon(p):
    y = "#f2d32a"
    shadow(p, 128, 190)
    cx, cy, rx, ry = 128, 160, 80, 58
    pts = [(cx - rx - 16, cy + 6, 0), (cx - rx + 4, cy - 12)] + \
          [(cx + rx * math.cos(a) * .98, cy + ry * math.sin(a)) for a in (math.radians(t) for t in (-130, -90, -50))] + \
          [(cx + rx - 2, cy - 14), (cx + rx + 18, cy - 8, 0), (cx + rx, cy + 10)] + \
          [(cx + rx * math.cos(a) * .98, cy + ry * math.sin(a)) for a in (math.radians(t) for t in (50, 90, 130))] + [(cx - rx + 2, cy + 20)]
    d = smooth(rot_pts(pts, cx, cy, -8))
    body(p, d, y, (cx, cy, rx, ry), dark=-.18, gloss=.5)
    _pores(p, d, (cx, cy, rx, ry), shade(y, -.35), seed=2)
    p.leaf((cx - 70, cy - 30), (cx - 30, cy - 120), 30, "#3e7a2e", bend=.1, vein=shade("#3e7a2e", -.35))
    p.leaf((cx - 70, cy - 30), (cx + 10, cy - 96), 24, shade("#3e7a2e", .12), bend=-.05)


@asset("food/fruit/lime", "Lime")
def lime(p):
    g = "#5ea232"
    shadow(p, 128, 200)
    cx, cy, r = 86, 156, 62
    pts = [(cx + r * math.cos(a), cy + r * .92 * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(12))]
    pts[0] = (cx + r + 4, cy)
    d = body(p, smooth(rot_pts(pts, cx, cy, -20)), g, (cx, cy, r, r), dark=-.2, gloss=.5)
    _pores(p, d, (cx, cy, r, r), shade(g, -.35), step=11, seed=3)
    citrus_half(p, 176, 178, 50, g, "#eef2c8", "#b8d86a", n=9)


@asset("food/fruit/grapefruit", "Grapefruit")
def grapefruit(p):
    rind = "#f6bf4a"
    shadow(p, 128, 220)
    cx, cy, r = 92, 136, 78
    d = _round(p, cx, cy, r, r * .95, rind, dark=-.16, gloss=.4)
    with clipd(p, d):
        oval(p, cx + 40, cy - 40, 50, 40, "#f08a5a", line=False, opacity=.35)
    _pores(p, d, (cx, cy, r, r), shade(rind, -.35), step=13, seed=4)
    citrus_half(p, 172, 172, 62, rind, "#fbeed0", "#ec5f58", n=11)


# ---- tropical --------------------------------------------------------------------------------------------------------
@asset("food/fruit/banana", "Banana")
def banana(p):
    y = "#f4d43a"
    shadow(p, 128, 200)
    with p.group("translate(0 26)"):
        crown = (44, 106)

        def qb(a, c, b, n=13):
            return [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1])
                    for t in (i / (n - 1) for i in range(n))]
        for k, (tip, sag, col) in enumerate([((210, 70), (120, 150), shade(y, -.1)), ((226, 110), (124, 186), y), ((214, 150), (120, 222), shade(y, .06))]):
            spine = qb((crown[0] + 8, crown[1] + k * 4), sag, tip)
            w = taper(13, 5, 21, 3, at=.5)
            d = sweep_d(spine, w, ends=(False, True))
            pathd(p, d, col)
            with clipd(p, d):
                pathd(p, sweep_d([(x, yy + ww * .65) for (x, yy), ww in zip(spine, w)], w, ends=(False, True)), shade(col, -.16), line=False)
                p.stroke(smooth(spine[2:-1], closed=False), shade(col, .32), 2.2)
                p.limb(spine[0], spine[2], 12, 9, "#9aa83a", line=False)
            p.circle(tip[0], tip[1], 4.5, "#4a3420")                     # the dark tip
        p.limb((crown[0] - 18, crown[1] - 30), (crown[0] + 10, crown[1] + 6), 14, 20, "#8a9a3a")   # the cut stalk of the hand
        oval(p, crown[0] - 18, crown[1] - 30, 7, 5, "#c8c08a", rot=-50)


@asset("food/fruit/coconut", "Coconut")
def coconut(p):
    husk, flesh = "#6e4628", "#f6f2e6"
    shadow(p, 128, 220)
    cx, cy, r = 94, 146, 72
    d = _round(p, cx, cy, r, r * .95, husk, dark=-.25, gloss=0)
    with clipd(p, d):                                                # the fibres
        rr = random.Random(5)
        for i in range(46):
            x, y = cx + rr.uniform(-r, r), cy + rr.uniform(-r, r)
            a = rr.uniform(-.5, .5) + math.pi / 2
            p.stroke("M%s,%s L%s,%s" % (f(x), f(y), f(x + 12 * math.cos(a)), f(y + 12 * math.sin(a))), shade(husk, rr.choice([.25, -.3])), 2)
    for x, y in [(cx - 12, cy - 50), (cx + 10, cy - 52), (cx - 1, cy - 34)]:
        oval(p, x, y, 6, 7, "#2e1c10", line=False)
    # half a coconut in front: brown shell, white flesh, hollow inside
    hx, hy = 178, 182
    oval(p, hx, hy, 58, 44, husk)
    oval(p, hx, hy - 4, 50, 34, flesh, line=False)
    oval(p, hx, hy - 2, 34, 22, "#e8e2d0", line=shade(flesh, -.25), width=2)
    oval(p, hx + 4, hy + 2, 26, 14, "#dcd4be", line=False)


@asset("food/fruit/mango", "Mango")
def mango(p):
    yel, red, green = "#f4bc34", "#e04a30", "#7aa83e"
    shadow(p, 128, 200)
    # lying on its side: an oblong kidney, the back evenly curved, the belly flatter, a small beak near the stem end
    d = smooth([(44, 160), (58, 122), (96, 100), (150, 96), (198, 110), (226, 146), (218, 190), (180, 218), (124, 226), (84, 218), (62, 210),
                (46, 202, 0), (44, 182)])
    pid = _ref(p, d)
    use(p, pid, yel, line=outline(red))
    with clip_ref(p, pid):
        oval(p, 52, 160, 50, 80, green, rot=12, line=False)
        oval(p, 178, 120, 64, 40, red, rot=15, line=False)
        oval(p, 150, 240, 110, 30, shade(yel, -.18), line=False, opacity=.8)
        oval(p, 120, 118, 22, 7, WHITE, rot=-8, line=False, opacity=.25)
    use(p, pid, "none", line=outline(red))
    stalk(p, (54, 142), (36, 128), 7)


@asset("food/fruit/papaya", "Papaya")
def papaya(p):
    skin, flesh, seed = "#e8b43a", "#f37a3a", "#2a2220"
    shadow(p, 128, 220)
    whole = smooth([(40, 120), (60, 90), (110, 76), (170, 82), (210, 108), (220, 140), (196, 166), (140, 172), (80, 164), (46, 148)])
    body(p, whole, skin, (130, 124, 90, 46), dark=-.2, gloss=.4)
    with clipd(p, whole):
        oval(p, 70, 110, 50, 40, "#7aa840", line=False, opacity=.7)
    stalk(p, (40, 122), (26, 118), 8, "#7a8a3a")
    # a half, the cut face to us: orange flesh, the hollow full of black seeds
    half = smooth([(30, 196), (60, 168), (130, 160), (200, 166), (234, 192), (210, 222), (130, 230), (56, 224)])
    pathd(p, half, "#6aa040")
    face = smooth([(40, 196), (66, 174), (130, 168), (196, 172), (224, 192), (204, 214), (130, 222), (62, 216)])
    pathd(p, face, flesh, line=False)
    cav = smooth([(70, 196), (110, 184), (170, 184), (200, 194), (170, 206), (110, 208)])
    pathd(p, cav, "#f6a85a", line=False)
    with clipd(p, cav):
        pts = grid_in((135, 196, 66, 12), 9, seed=6, jitter=.15)
        stamp(p, circle_d(4.2), pts, seed)
        stamp(p, circle_d(1.1), [(x - 1.2, y - 1.2) for x, y in pts], "#8a8a8a")


@asset("food/fruit/kiwi", "Kiwi")
def kiwi(p):
    skin, flesh, core = "#8a6638", "#8cc43e", "#f2f0cc"
    shadow(p, 128, 210)
    cx, cy, rx, ry = 92, 150, 70, 56
    d = _round(p, cx, cy, rx, ry, skin, dark=-.2, gloss=0)
    with clipd(p, d):
        rr = random.Random(8)
        p.stroke(" ".join("M%s,%sl%s,4" % (f(cx + rr.uniform(-rx, rx)), f(cy + rr.uniform(-ry, ry)), f(rr.uniform(-3, 3))) for i in range(70)), shade(skin, .25), 1.4)
    oval(p, cx + rx - 2, cy - 4, 4, 5, shade(skin, -.4), line=False)
    hx, hy, r = 174, 178, 52
    oval(p, hx, hy, r, r * .95, skin)
    oval(p, hx, hy, r * .9, r * .86, flesh, line=False)
    oval(p, hx, hy, r * .3, r * .26, core, line=False)
    for i in range(22):
        a = 2 * math.pi * i / 22
        for k in (.38, .5):
            oval(p, hx + r * k * math.cos(a + k), hy + r * .95 * k * math.sin(a + k), 2.4, 1.3, "#1e1a14", rot=math.degrees(a + k), line=False)
    for i in range(22):
        a = 2 * math.pi * (i + .5) / 22
        p.stroke("M%s,%s L%s,%s" % (f(hx + r * .32 * math.cos(a)), f(hy + r * .3 * math.sin(a)), f(hx + r * .8 * math.cos(a)), f(hy + r * .76 * math.sin(a))), shade(flesh, .3), 1.2)


@asset("food/fruit/avocado", "Avocado")
def avocado(p):
    skin, flesh, rim, stone = "#3c5428", "#e2e48a", "#9cc04a", "#8a5430"
    shadow(p, 128, 210)
    pts = lambda cx, cy, s: [(cx, cy - 66 * s), (cx + 22 * s, cy - 58 * s), (cx + 36 * s, cy - 20 * s), (cx + 52 * s, cy + 22 * s),
                             (cx + 44 * s, cy + 56 * s), (cx, cy + 70 * s), (cx - 44 * s, cy + 56 * s), (cx - 52 * s, cy + 22 * s),
                             (cx - 36 * s, cy - 20 * s), (cx - 22 * s, cy - 58 * s)]
    d = smooth(rot_pts(pts(84, 154, 1.0), 84, 154, -14))
    body(p, d, skin, (84, 160, 50, 66), dark=-.3, gloss=.25)
    with clipd(p, d):
        stamp(p, circle_d(1.6), grid_in((84, 160, 50, 70), 9, seed=9, jitter=.3), shade(skin, .25), opacity=.6)
    stalk(p, rot_pts([(84, 88)], 84, 154, -14)[0], rot_pts([(84, 76)], 84, 154, -14)[0], 7)
    hd = smooth(rot_pts(pts(176, 162, .95), 176, 162, 10))
    pathd(p, hd, skin)
    with p.group("translate(176 166) scale(.88) translate(-176 -162)"):
        pathd(p, hd, rim, line=False)
    with p.group("translate(176 168) scale(.78) translate(-176 -162)"):
        pathd(p, hd, flesh, line=False)
    oval(p, 180, 184, 26, 28, stone)
    oval(p, 172, 176, 8, 6, shade(stone, .3), line=False, rot=-30)


@asset("food/fruit/watermelon", "Watermelon")
def watermelon(p):
    light, dark, flesh, white = "#6aa84a", "#2e6a2a", "#e83a48", "#eef2d0"
    shadow(p, 128, 230)
    cx, cy, rx, ry = 120, 132, 100, 68
    d = body(p, ell(cx, cy, rx, ry, -6), light, (cx, cy, rx, ry), dark=-.18, gloss=.3)
    lines = []
    for i in range(7):
        u = -.9 + 1.8 * i / 6
        lines.append([(cx + rx * u * math.sin(math.pi * s) + (4 if j % 2 else -4), cy - ry + 2 * ry * s) for j, s in enumerate(k / 12 for k in range(13))])
    stripes(p, d, [rot_pts(l, cx, cy, 84) for l in lines], dark, 11)
    pathd(p, d, "none", line=outline(dark))
    # a wedge in front
    wx, wy = 150, 226
    wedge_out = smooth([(wx - 76, wy - 22, 0), (wx, wy - 150, 0), (wx + 76, wy - 22, 0), (wx + 40, wy - 4), (wx - 40, wy - 4)], t=.8)
    pathd(p, wedge_out, dark)
    pathd(p, smooth([(wx - 68, wy - 26, 0), (wx, wy - 144, 0), (wx + 68, wy - 26, 0), (wx + 36, wy - 12), (wx - 36, wy - 12)], t=.8), white, line=False)
    fl = smooth([(wx - 60, wy - 32, 0), (wx, wy - 138, 0), (wx + 60, wy - 32, 0), (wx + 30, wy - 20), (wx - 30, wy - 20)], t=.8)
    pathd(p, fl, flesh, line=False)
    for x, y in [(wx - 20, wy - 60), (wx + 16, wy - 58), (wx, wy - 86), (wx - 34, wy - 40), (wx + 32, wy - 38), (wx - 8, wy - 112), (wx + 2, wy - 44)]:
        oval(p, x, y, 3, 5, "#1e1a1a", rot=(x - wx) * .6, line=False)


@asset("food/fruit/melon", "Melon", three_d="items/food/melon")
def melon(p):
    skin, net, flesh, rind = "#a7b552", "#e8e4b4", "#f4a256", "#c8d68a"
    shadow(p, 128, 220)
    cx, cy, rx, ry = 118, 128, 92, 82
    d = body(p, ell(cx, cy, rx, ry), skin, (cx, cy, rx, ry), dark=-.2, gloss=0)
    with clipd(p, d):
        rr = random.Random(11)
        for i in range(60):
            x, y = cx + rr.uniform(-rx, rx), cy + rr.uniform(-ry, ry)
            a = rr.uniform(0, math.pi)
            p.stroke("M%s,%s q%s,%s %s,%s" % (f(x), f(y), f(6 * math.cos(a) + 4), f(6 * math.sin(a) - 4), f(14 * math.cos(a)), f(14 * math.sin(a))), net, 2, .8)
    stripes(p, d, meridians(cx, cy, rx, ry, 6, k=(-.8, .8)), shade(skin, .25), 3)
    stalk(p, (cx, cy - ry + 4), (cx + 6, cy - ry - 14), 8, "#7a6a3a")
    # a slice in front, lying on its rind
    sx, sy = 150, 222
    slice_ = smooth([(sx - 84, sy - 30, 0), (sx - 40, sy - 8), (sx, sy), (sx + 40, sy - 8), (sx + 84, sy - 30, 0)], t=.9)
    pathd(p, slice_, "#7a9a3a")
    pathd(p, smooth([(sx - 78, sy - 30, 0), (sx - 40, sy - 13), (sx, sy - 6), (sx + 40, sy - 13), (sx + 78, sy - 30, 0)], t=.9), rind, line=False)
    pathd(p, smooth([(sx - 74, sy - 31, 0), (sx - 40, sy - 18), (sx, sy - 12), (sx + 40, sy - 18), (sx + 74, sy - 31, 0)], t=.9), flesh, line=False)
    for i in range(9):
        x = sx - 56 + i * 14
        oval(p, x, sy - 30 + abs(x - sx) * .04, 4, 2, "#f6e6b8", line=False)


@asset("food/fruit/dates", "Dates")
def dates(p):
    col = "#7a3418"
    shadow(p, 128, 200)
    for cx, cy, rot in [(78, 196, -8), (168, 200, 6), (124, 160, -20), (172, 140, 30), (80, 146, 14)][::-1]:
        rx, ry = 44, 20
        d = ell(cx, cy, rx, ry, rot)
        body(p, d, col if cx % 3 else shade(col, .1), (cx, cy, rx, ry), dark=-.3, gloss=.5, gloss_at=rot_pts([(cx - 18, cy - 9)], cx, cy, rot)[0])
        lines = [rot_pts([(cx - 30, cy + k), (cx - 10, cy + k + 3), (cx + 10, cy + k - 2), (cx + 30, cy + k + 2)], cx, cy, rot) for k in (-6, 4)]
        stripes(p, d, lines, shade(col, -.35), 1.6)
        p.circle(*rot_pts([(cx - rx + 4, cy)], cx, cy, rot)[0], 3.5, "#c8a06a", line=False)


@asset("food/fruit/olives", "Olives")
def olives(p):
    leaf, green, black = "#7a9a6a", "#7d8c2a", "#2e2630"
    shadow(p, 128, 170)
    twig = smooth([(30, 60), (90, 80), (150, 92), (220, 120)], closed=False)
    p.stroke(twig, outline("#7a6448"), 7); p.stroke(twig, "#7a6448", 4)
    for bx, by, tx, ty in [(60, 70, 40, 24), (80, 77, 116, 30), (120, 86, 150, 44), (150, 92, 206, 66), (190, 106, 238, 92),
                           (100, 82, 96, 130), (170, 100, 190, 146)]:
        p.leaf((bx, by), (tx, ty), 13, leaf if ty < by else shade(leaf, -.15), bend=.04, vein=shade(leaf, .3))
    for x, y, c, rot in [(64, 150, green, -10), (128, 160, black, 6), (184, 190, green, 20), (100, 200, black, -14), (150, 206, green, 0)]:
        d = ell(x, y, 22, 28, rot)
        body(p, d, c, (x, y, 22, 28), dark=-.3 if c == green else -.4, gloss=.6)
    p.stroke(smooth([(64, 124), (70, 80)], closed=False), "#7a6448", 3)
    p.stroke(smooth([(128, 132), (132, 90)], closed=False), "#7a6448", 3)
    p.stroke(smooth([(184, 162), (176, 112)], closed=False), "#7a6448", 3)


# ---- nuts ------------------------------------------------------------------------------------------------------------
def _almond_d(cx, cy, s, rot):
    pts = [(cx - 40 * s, cy, 0), (cx - 20 * s, cy - 20 * s), (cx + 16 * s, cy - 24 * s), (cx + 40 * s, cy - 8 * s), (cx + 40 * s, cy + 8 * s),
           (cx + 16 * s, cy + 24 * s), (cx - 20 * s, cy + 20 * s)]
    return smooth(rot_pts(pts, cx, cy, rot))


@asset("food/fruit/almonds", "Almonds")
def almonds(p):
    col = "#b77a48"
    shadow(p, 128, 210)
    for cx, cy, s, rot in [(70, 196, 1, -10), (150, 204, 1, 8), (204, 190, .9, -40), (104, 154, 1, -30), (172, 150, .95, 20), (124, 112, .9, -70)]:
        d = _almond_d(cx, cy, s, rot)
        body(p, d, col, (cx, cy, 40 * s, 24 * s), dark=-.22, gloss=0)
        lines = [rot_pts([(cx - 30 * s, cy + k * s), (cx, cy + k * 1.1 * s), (cx + 34 * s, cy + k * .6 * s)], cx, cy, rot) for k in (-12, -4, 4, 12)]
        stripes(p, d, lines, shade(col, -.25), 1.5, .8)


@asset("food/fruit/walnuts", "Walnuts")
def walnuts(p):
    shell, kernel, inner = "#c49a64", "#b97f3e", "#8a6038"
    shadow(p, 128, 210)
    # a whole nut: nearly round, a little pointed at the top, a raised seam all round, shallow wrinkles
    cx, cy, r = 90, 170, 56
    pts = lumpy(cx, cy, r, r * 1.04, 16, .02, seed=3)
    pts[12] = (cx, cy - r * 1.12, 0)
    d = smooth(pts)
    body(p, d, shell, (cx, cy, r, r), dark=-.22, gloss=0)
    rr = random.Random(5)
    with clipd(p, d):
        for i in range(9):
            x, y = cx + rr.uniform(-r * .8, r * .8), cy + rr.uniform(-r * .8, r * .8)
            p.stroke(smooth([(x, y), (x + rr.uniform(-10, 10), y + 10), (x + rr.uniform(-8, 8), y + 20)], closed=False), shade(shell, -.2), 2.2, .7)
    seam = [(cx + 2, cy - r * 1.1), (cx + 6, cy - r * .4), (cx + 4, cy + r * .4), (cx + 2, cy + r * 1.02)]
    p.stroke(smooth(seam, closed=False), shade(shell, -.4), 9)
    p.stroke(smooth(seam, closed=False), shade(shell, .15), 5)
    # half a shell in front, a big two-lobed brain-like kernel filling it
    hx, hy = 176, 206
    oval(p, hx, hy, 50, 24, shell)
    oval(p, hx, hy - 3, 43, 17, inner, line=False)
    for sx in (-1, 1):
        lobe = smooth(lumpy(hx + sx * 20, hy - 10, 22, 20, 14, .12, seed=40 + sx))
        body(p, lobe, kernel, (hx + sx * 20, hy - 10, 22, 20), dark=-.18, gloss=0, line=True)
        p.stroke(smooth([(hx + sx * 8, hy - 22), (hx + sx * 22, hy - 14), (hx + sx * 12, hy - 4), (hx + sx * 28, hy + 2)], closed=False), shade(kernel, -.35), 2)
        p.stroke(smooth([(hx + sx * 30, hy - 24), (hx + sx * 34, hy - 10)], closed=False), shade(kernel, -.35), 2)
    p.stroke("M%s,%s L%s,%s" % (f(hx), f(hy - 28), f(hx), f(hy + 4)), shade(kernel, -.45), 3)


@asset("food/fruit/chestnuts", "Chestnuts")
def chestnuts(p):
    nut, base, burr = "#6a2c18", "#d6b88a", "#8aa83e"
    shadow(p, 128, 210)
    # the opened spiny burr behind
    bd = smooth(spiky(150, 110, 70, 56, 30, .2))
    pathd(p, bd, burr)
    oval(p, 150, 112, 50, 36, "#ece2c0", line=False)
    for cx, cy, s, rot in [(70, 186, 1, -10), (150, 192, 1, 6), (150, 110, .7, 0)][::-1]:
        pts = [(cx, cy - 46 * s, 0), (cx + 28 * s, cy - 26 * s), (cx + 46 * s, cy + 6 * s), (cx + 38 * s, cy + 30 * s), (cx, cy + 36 * s),
               (cx - 38 * s, cy + 30 * s), (cx - 46 * s, cy + 6 * s), (cx - 28 * s, cy - 26 * s)]
        d = smooth(rot_pts(pts, cx, cy, rot))
        body(p, d, nut, (cx, cy, 44 * s, 40 * s), dark=-.3, gloss=.6, gloss_at=(cx - 18 * s, cy - 12 * s))
        with clipd(p, d):
            pathd(p, smooth(rot_pts([(cx - 60 * s, cy + 18 * s), (cx, cy + 12 * s), (cx + 60 * s, cy + 18 * s), (cx + 60 * s, cy + 50 * s), (cx - 60 * s, cy + 50 * s)], cx, cy, rot)), base, line=False)
        pathd(p, d, "none", line=outline(nut))
        tip = rot_pts([(cx, cy - 46 * s)], cx, cy, rot)[0]
        p.stroke("M%s,%s l-3,-8 M%s,%s l3,-8 M%s,%s l0,-9" % ((f(tip[0]), f(tip[1])) * 3), "#d8c8a0", 2)


@asset("food/fruit/peanuts", "Peanuts", note="a nut in the kitchen (a legume in the field), so with the nuts")
def peanuts(p):
    shell, inside_, skin = "#dcc08a", "#f2e4c4", "#c27a5c"

    def shell_pts(cx, cy, rot, s, squash=1.0):
        """one outline: two lobes (the back one a little fuller) and a pinched waist"""
        m = 33
        spine = rot_pts([(cx - 56 * s + 112 * s * i / (m - 1), cy) for i in range(m)], cx, cy, rot)
        ws = [w * squash for w in lobed_widths(m, 2, 25 * s, waist=.74, grow=.08)]
        return spine, sweep(spine, ws, ends=(False, False))

    def kernel(x, y, rot, s=1):
        body(p, ell(x, y, 15 * s, 11 * s, rot), skin, (x, y, 15 * s, 11 * s), dark=-.2, gloss=.35)
        p.stroke(smooth(rot_pts([(x - 10 * s, y - 2 * s), (x, y - 4 * s), (x + 10 * s, y - 1 * s)], x, y, rot), closed=False), shade(skin, -.3), 1.2, .7)
    shadow(p, 128, 214)
    # a whole shell: a figure of eight pinched at the waist, its criss-cross net of ridges, a little hooked beak
    cx, cy, rot, s = 104, 168, -12, 1.4
    spine, pts = shell_pts(cx, cy, rot, s)
    bx, by = spine[-1]
    p.shape([(bx - 6, by - 9), (bx + 7, by - 5, 0), (bx + 1, by + 5), (bx - 7, by + 6)], shell, width=2.2)
    d = smooth(pts)
    pid = _ref(p, d)
    use(p, pid, shell, line=outline(shell))
    with clip_ref(p, pid):
        use(p, pid, shade(shell, -.15), transform="translate(4 10)")
        use(p, pid, shell, transform="translate(-1 -2)")
        net = []
        for k in range(-14, 15):
            net.append("M%s,%s l80,-80 M%s,%s l-80,-80" % (f(cx + k * 10 - 40), f(cy + 40), f(cx + k * 10 + 40), f(cy + 40)))
        p.stroke(" ".join(net), shade(shell, -.22), 1.5, .8)
    use(p, pid, "none", line=outline(shell))
    # a cracked-open half shell in front, two kernels lying in it
    hx, hy, hrot = 168, 212, 4
    hs, hpts = shell_pts(hx, hy, hrot, 1.1, squash=.8)
    hd = smooth(hpts)
    pathd(p, hd, shell)
    hid = _ref(p, hd)
    use(p, hid, inside_, transform="translate(%s %s) scale(.84 .7) translate(%s %s)" % (f(hx), f(hy - 1), f(-hx), f(-hy)))
    for i in (6, 18):
        x, y = hs[i]
        kernel(x, y - 3, hrot, 1.05)
    # loose kernels on the ground
    kernel(36, 222, -10)
    kernel(232, 222, 20, .9)


# ---- exotic ----------------------------------------------------------------------------------------------------------
@asset("food/fruit/jackfruit", "Jackfruit")
def jackfruit(p):
    skin, bulb = "#a8b43a", "#f2c23a"
    shadow(p, 128, 220)
    cx, cy, rx, ry = 116, 126, 96, 72
    d = smooth(rot_pts(lumpy(cx, cy, rx, ry, 18, .05, seed=12), cx, cy, -14))
    body(p, d, skin, (cx, cy, rx, ry), dark=-.22, gloss=0)
    with clipd(p, d):
        stamp(p, "M0,-3.4L3,2L-3,2Z", grid_in((cx, cy, rx + 8, ry + 8), 10.5, seed=12, jitter=.08), shade(skin, -.25))
    pathd(p, d, "none", line=outline(skin))
    stalk(p, rot_pts([(cx - rx + 4, cy)], cx, cy, -14)[0], rot_pts([(cx - rx - 6, cy - 4)], cx, cy, -14)[0], 12, "#6a5a32")
    for x, y, rot in [(160, 208, -10), (206, 204, 20)]:            # two yellow bulbs taken out
        bd = ell(x, y, 24, 16, rot)
        body(p, bd, bulb, (x, y, 24, 16), dark=-.15, gloss=.5)
        p.stroke(smooth(rot_pts([(x - 14, y + 2), (x, y - 4), (x + 14, y + 2)], x, y, rot), closed=False), shade(bulb, -.25), 2)


@asset("food/fruit/lychee", "Lychee")
def lychee(p):
    red, flesh = "#c8304a", "#f4f0e4"
    shadow(p, 128, 210)
    fork = (118, 100)
    fruits = [(76, 190, 40), (148, 194, 36)]
    for cx, cy, r in fruits:                                       # stalks from one fork down to each fruit
        p.stroke(smooth([fork, ((fork[0] + cx) / 2, fork[1] + 20), (cx + 4, cy - r + 2)], closed=False), outline("#7a6a3a"), 5)
        p.stroke(smooth([fork, ((fork[0] + cx) / 2, fork[1] + 20), (cx + 4, cy - r + 2)], closed=False), "#7a6a3a", 2.6)
    p.stroke(smooth([fork, (fork[0] + 6, fork[1] - 30), (fork[0] + 2, fork[1] - 62)], closed=False), outline("#7a6a3a"), 6)
    p.stroke(smooth([fork, (fork[0] + 6, fork[1] - 30), (fork[0] + 2, fork[1] - 62)], closed=False), "#7a6a3a", 3.4)
    p.leaf((fork[0] + 4, fork[1] - 40), (fork[0] + 60, fork[1] - 64), 20, "#4f7a34", bend=-.1, vein=shade("#4f7a34", -.35))
    for cx, cy, r in fruits:
        d = smooth(spiky(cx, cy, r, r * 1.04, 22, .05))
        body(p, d, red, (cx, cy, r, r), dark=-.25, gloss=0)
        with clipd(p, d):
            stamp(p, "M0,-3.5L3.5,2.5L-3.5,2.5Z", grid_in((cx, cy, r, r), 10, seed=cx, jitter=.1), shade(red, -.3))
        p.circle(cx + 4, cy - r + 2, 4, "#7a6a3a")
    # one peeled: the white flesh glossy, sitting in the rest of its shell
    hx, hy = 206, 206
    oval(p, hx, hy, 26, 23, flesh, line="#b8b0a0")
    oval(p, hx - 8, hy - 9, 7, 4, WHITE, rot=-30, line=False, opacity=.9)
    pathd(p, smooth([(hx - 28, hy + 4), (hx - 18, hy + 24), (hx + 18, hy + 24), (hx + 28, hy + 4), (hx + 18, hy + 15), (hx - 18, hy + 15)]), red)


@asset("food/fruit/persimmon", "Persimmon")
def persimmon(p):
    o, cal = "#f2741a", "#6a7a3a"
    shadow(p, 128, 200)
    cx, cy = 128, 150
    d = smooth([(cx, cy - 58), (cx + 56, cy - 62), (cx + 92, cy - 30), (cx + 92, cy + 26), (cx + 56, cy + 68), (cx, cy + 74),
                (cx - 56, cy + 68), (cx - 92, cy + 26), (cx - 92, cy - 30), (cx - 56, cy - 62)])
    body(p, d, o, (cx, cy, 92, 70), dark=-.2, gloss=.55)
    for i in range(4):                                         # the big square calyx
        a = math.radians(45 + 90 * i)
        tip = (cx + 46 * math.cos(a), cy - 58 + 12 * math.sin(a) + 4)
        p.leaf((cx, cy - 60), tip, 30, cal if i < 2 else shade(cal, -.15), bend=.06)
    p.circle(cx, cy - 62, 8, "#5a5030")
    stalk(p, (cx, cy - 64), (cx + 4, cy - 82), 7, "#5a4a2a")


@asset("food/fruit/passion-fruit", "Passion fruit")
def passion_fruit(p):
    skin, pith, pulp, seed = "#4a2648", "#f4ead2", "#f2c21e", "#1e1a14"
    shadow(p, 128, 210)
    cx, cy, r = 86, 148, 62
    d = _round(p, cx, cy, r, r * .96, skin, dark=-.3, gloss=.35)
    with clipd(p, d):
        stamp(p, circle_d(1.6), grid_in((cx, cy, r, r), 12, seed=13, jitter=.4), "#c8a8c8", opacity=.7)
        p.stroke(smooth([(cx - 50, cy - 10), (cx - 20, cy - 2), (cx + 10, cy - 14), (cx + 50, cy - 4)], closed=False), shade(skin, -.35), 2)
    stalk(p, (cx, cy - r), (cx - 6, cy - r - 18), 6, "#7a8a3a")
    hx, hy, hr = 172, 182, 50
    oval(p, hx, hy, hr, hr * .9, skin)
    oval(p, hx, hy, hr * .86, hr * .76, pith, line=False)
    pd = ell(hx, hy, hr * .74, hr * .64)
    pathd(p, pd, pulp, line=False)
    with clipd(p, pd):
        pts = grid_in((hx, hy, hr * .74, hr * .64), 11, seed=14, jitter=.25)
        stamp(p, circle_d(4.6), pts, shade(pulp, .2), line=shade(pulp, -.25), width=1.2)
        stamp(p, "M0,-3.2 C1.6,-3.2 2.4,-1.6 2.4,0 C2.4,1.6 1.6,3.2 0,3.2 C-1.6,3.2 -2.4,1.6 -2.4,0 C-2.4,-1.6 -1.6,-3.2 0,-3.2Z", pts, seed)


@asset("food/fruit/dragon-fruit", "Dragon fruit")
def dragon_fruit(p):
    pink, bract, flesh = "#e23a8a", "#8ab83a", "#f6f4ee"
    shadow(p, 128, 210)
    cx, cy, rx, ry = 86, 140, 56, 74
    d = ell(cx, cy, rx, ry, -14)
    body(p, d, pink, (cx, cy, rx, ry), dark=-.2, gloss=.4)
    for i, (ax, ay, ang) in enumerate([(-30, 40, 200), (10, 50, 290), (40, 10, 320), (-40, -10, 190), (-10, 0, 250), (20, -40, 300),
                                       (-30, -50, 220), (30, 60, 330), (0, -76, 270)]):
        bx, by = rot_pts([(cx + ax, cy + ay)], cx, cy, -14)[0]
        a = math.radians(ang)
        tip = (bx + 30 * math.cos(a), by + 30 * math.sin(a) - 8)
        p.leaf((bx, by), tip, 14, pink, bend=-.1)
        p.leaf(((bx + tip[0] * 2) / 3, (by + tip[1] * 2) / 3), tip, 6, bract, line=False)
    hx, hy = 176, 182
    oval(p, hx, hy, 46, 44, pink)
    fd = ell(hx, hy, 40, 38)
    pathd(p, fd, flesh, line=False)
    with clipd(p, fd):
        stamp(p, circle_d(1.3), grid_in((hx, hy, 40, 38), 7, seed=15, jitter=.35), "#1e1a1a")


@asset("food/fruit/durian", "Durian")
def durian(p):
    skin = "#8e9a3a"
    shadow(p, 128, 210)
    cx, cy, rx, ry = 128, 140, 88, 80
    d = smooth(spiky(cx, cy, rx, ry, 30, .12, rot=0), t=.9)
    body(p, d, skin, (cx, cy, rx, ry), dark=-.22, gloss=0)
    with clipd(p, d):
        pts = grid_in((cx, cy, rx, ry), 17, seed=16, jitter=.05)
        sp = smooth([(-8, 6), (0, -9, 0), (8, 6)], t=.4)
        for c, sel in ((shade(skin, -.12), lambda q: (q[0] - cx) / rx + (q[1] - cy) / ry > .5), (shade(skin, .12), lambda q: (q[0] - cx) / rx + (q[1] - cy) / ry <= .5)):
            stamp(p, sp, [q for q in pts if sel(q)], c, line=outline(c), width=1.8)
    pathd(p, d, "none", line=outline(skin))
    stalk(p, (cx, cy - ry + 4), (cx - 4, cy - ry - 26), 12, "#6a5a32", 10)
