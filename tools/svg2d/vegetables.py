"""vegetables.py -- 2D pictures of vegetables (culinary sense: tomato, cucumber, marrow, pumpkin, peppers, aubergine,
beans, peas and maize count here): food/vegetables/<id>. Helpers in producelib.py."""
import math, random
from core import asset, shade, outline, mix, smooth, f, rot_pts, poly
from producelib import (lobed_widths, sweep, _ref, use, clip_ref, pathd, clipd, stamp, circle_d, oval, GY, LEAF, STALK, WHITE, ell, body, sweep, sweep_d, arc_spine, taper, lumpy, spiky, calyx,
                        dots, seed_dots, grid_in, inside, drupes, stalk, frond, palmate, stripes, meridians, pod, shadow, fit, ruffle)


def _rings(p, d, spine, widths, col, n=8, seed=0, w=1.8):
    """short cross lines along a root (the growth rings of a carrot, a parsnip)"""
    r = random.Random(seed)
    with clipd(p, d):
        for i in range(n):
            k = r.uniform(.12, .9)
            j = min(len(spine) - 2, int(k * (len(spine) - 1)))
            (x0, y0), (x1, y1) = spine[j], spine[j + 1]
            L = math.hypot(x1 - x0, y1 - y0) or 1
            nx, ny = -(y1 - y0) / L, (x1 - x0) / L
            ww = widths[j] * r.uniform(.4, .8)
            side = r.choice((1, -1))
            p.stroke("M%s,%s L%s,%s" % (f(x0 + nx * side * widths[j] * 1.1), f(y0 + ny * side * widths[j] * 1.1),
                                        f(x0 + nx * side * (widths[j] - ww)), f(y0 + ny * side * (widths[j] - ww))), col, w)


def _root(p, spine, widths, col, rings=None, seed=0):
    d = sweep_d(spine, widths, ends=(False, True))
    pathd(p, d, col)
    with clipd(p, d):
        pathd(p, sweep_d([(x + w * .5, y + w * .3) for (x, y), w in zip(spine, widths)], widths, ends=(False, True)), shade(col, -.15), line=False)
        pathd(p, sweep_d([(x - w * .2, y - w * .05) for (x, y), w in zip(spine, widths)], [w * .85 for w in widths], ends=(False, True)), col, line=False)
    if rings: _rings(p, d, spine, widths, rings, n=9, seed=seed)
    pathd(p, d, "none", line=outline(col))
    return d


def _leafy_stems(p, base, tips, stem, leaf, w=30, stem_w=6):
    """long stalks from base each ending in a broad leaf (beetroot, turnip, radish, kohlrabi)"""
    for (tx, ty), (lx, ly) in tips:
        p.limb(base, (tx, ty), stem_w, stem_w * .7, stem)
        p.leaf((tx, ty), (lx, ly), w, leaf, bend=.06, vein=stem)


# ---- roots, tubers, bulbs -------------------------------------------------------------------------------------------------
@asset("food/vegetables/carrot", "Carrot", three_d="items/food/carrot")
def carrot(p):
    o, top = "#f07a1c", "#4f9a34"
    shadow(p, 128, 190)
    for k, (x0, y0, x1, y1, bow) in enumerate([(70, 112, 214, 206, .05), (60, 150, 196, 226, .03)]):
        frond(p, (x0 - 4, y0 + 2), (x0 - 40, y0 - 80 + k * 8), 6, 16, top)
        frond(p, (x0 - 2, y0), (x0 + 6, y0 - 94 + k * 12), 6, 16, shade(top, .1))
        frond(p, (x0 - 6, y0 + 4), (x0 - 66, y0 - 40), 5, 14, shade(top, -.1))
        spine = arc_spine(x0, y0, x1, y1, bow, n=10)
        w = taper(10, 18, 20, 0, at=.1)
        _root(p, spine, w, o, rings=shade(o, -.3), seed=k)


@asset("food/vegetables/parsnip", "Parsnip", three_d="items/food/parsnip")
def parsnip(p):
    c = "#ecdcae"
    shadow(p, 128, 160)
    for x, y, tx, ty in [(64, 74, 50, 30), (70, 70, 82, 24)]:
        p.limb((x, y), (tx, ty), 9, 6, "#7aa83a")
    spine = arc_spine(66, 72, 196, 226, .04, n=11)
    w = taper(11, 30, 32, 0, at=.08)
    _root(p, spine, w, c, rings=shade(c, -.35), seed=4)
    oval(p, 66, 72, 16, 8, mix(c, "#7aa83a", .3))
    p.stroke(smooth([(196, 226), (210, 230), (224, 228)], closed=False), shade(c, -.3), 2)


@asset("food/vegetables/radish", "Radish", three_d="items/food/radish")
def radish(p):
    with fit(p, 0.86):
        red, white, leaf = "#d8283e", "#f6eef0", "#5d9a3a"
        shadow(p, 128, 200)
        for cx, cy, r in [(86, 176, 40), (166, 184, 36)]:
            _leafy_stems(p, (cx, cy - r + 4), [((cx - 24, cy - r - 56), (cx - 56, cy - r - 110)), ((cx + 14, cy - r - 60), (cx + 40, cy - r - 116))],
                         "#9ac46a", leaf, w=34, stem_w=5)
            p.stroke(smooth([(cx, cy + r - 4), (cx + 6, cy + r + 16), (cx + 18, cy + r + 24)], closed=False), shade(white, -.4), 2.4)
            d = smooth([(cx, cy - r), (cx + r * .9, cy - r * .7), (cx + r, cy + r * .1), (cx + r * .6, cy + r * .75), (cx, cy + r + 6, 0),
                        (cx - r * .6, cy + r * .75), (cx - r, cy + r * .1), (cx - r * .9, cy - r * .7)])
            pathd(p, d, red)
            with clipd(p, d):
                pathd(p, smooth([(cx - r, cy + r * .5), (cx, cy + r * .3), (cx + r, cy + r * .5), (cx, cy + r + 10)]), white, line=False)
                oval(p, cx + r * .5, cy, r * .5, r * .8, shade(red, -.15), line=False, opacity=.6)
                oval(p, cx - r * .45, cy - r * .35, r * .14, r * .08, WHITE, rot=-40, line=False, opacity=.6)
            pathd(p, d, "none", line=outline(red))


@asset("food/vegetables/beetroot", "Beetroot", three_d="items/food/beetroot")
def beetroot(p):
    with fit(p, 0.8):
        root, stem, leaf = "#7a1838", "#b8284e", "#3e7a2e"
        shadow(p, 128, 170)
        cx, cy, r = 124, 166, 58
        _leafy_stems(p, (cx, cy - r + 6), [((cx - 40, cy - r - 50), (cx - 92, cy - r - 96)), ((cx + 4, cy - r - 70), (cx + 10, cy - r - 136)),
                                            ((cx + 40, cy - r - 46), (cx + 96, cy - r - 90))], stem, leaf, w=44, stem_w=7)
        p.stroke(smooth([(cx + 6, cy + r - 6), (cx + 14, cy + r + 8), (cx + 30, cy + r + 12)], closed=False), outline(root), 5)
        p.stroke(smooth([(cx + 6, cy + r - 6), (cx + 14, cy + r + 8), (cx + 30, cy + r + 12)], closed=False), root, 2.5)
        d = smooth([(cx, cy - r), (cx + r * .85, cy - r * .75), (cx + r, cy), (cx + r * .7, cy + r * .7), (cx + 8, cy + r + 4, 0),
                    (cx - r * .7, cy + r * .7), (cx - r, cy), (cx - r * .85, cy - r * .75)])
        body(p, d, root, (cx, cy, r, r), dark=-.3, gloss=.35)
        stripes(p, d, [[(cx - 30, cy + 10), (cx - 10, cy + 14)], [(cx + 18, cy - 20), (cx + 36, cy - 16)], [(cx - 14, cy - 34), (cx + 4, cy - 34)]],
                shade(root, -.35), 1.8)


@asset("food/vegetables/turnip", "Turnip", three_d="items/food/turnip")
def turnip(p):
    with fit(p, 0.82):
        white, purple, leaf = "#f4f0e6", "#8a3a7a", "#5d9a3a"
        shadow(p, 128, 180)
        cx, cy, rx, ry = 128, 160, 70, 56
        _leafy_stems(p, (cx, cy - ry + 6), [((cx - 30, cy - ry - 40), (cx - 76, cy - ry - 96)), ((cx + 6, cy - ry - 50), (cx + 16, cy - ry - 120)),
                                             ((cx + 34, cy - ry - 36), (cx + 86, cy - ry - 86))], "#a8c878", leaf, w=36, stem_w=6)
        p.stroke(smooth([(cx, cy + ry - 4), (cx + 4, cy + ry + 12), (cx + 20, cy + ry + 16)], closed=False), shade(white, -.45), 2.4)
        d = smooth([(cx, cy - ry), (cx + rx * .85, cy - ry * .7), (cx + rx, cy + ry * .05), (cx + rx * .6, cy + ry * .78), (cx, cy + ry + 6, 0),
                    (cx - rx * .6, cy + ry * .78), (cx - rx, cy + ry * .05), (cx - rx * .85, cy - ry * .7)])
        body(p, d, white, (cx, cy, rx, ry), dark=-.14, gloss=0)
        with clipd(p, d):
            pathd(p, smooth([(cx - rx - 10, cy - 4), (cx - 20, cy - 12), (cx + 30, cy - 4), (cx + rx + 10, cy - 10), (cx + rx, cy - ry - 10), (cx - rx, cy - ry - 10)]), purple, line=False)
            oval(p, cx + rx * .8, cy - ry * .2, rx * .35, ry * .6, shade(purple, -.2), line=False)
            oval(p, cx - rx * .45, cy - ry * .4, 9, 5, WHITE, rot=-30, line=False, opacity=.6)
        pathd(p, d, "none", line=outline(purple))


@asset("food/vegetables/potatoes", "Potatoes", three_d="items/food/potatoes")
def potatoes(p):
    skin = "#c89a5a"
    shadow(p, 128, 220)
    for cx, cy, rx, ry, rot, seed in [(132, 128, 52, 38, -20, 3), (74, 182, 56, 40, 10, 1), (176, 186, 50, 36, -8, 2)]:
        pts = lumpy(cx, cy, rx, ry, 12, .08, seed=seed, rot=rot)
        d = body(p, smooth(pts), skin if seed != 2 else shade(skin, .06), (cx, cy, rx, ry), dark=-.22, gloss=0)
        r = random.Random(seed)
        for i in range(5):                                     # the eyes
            a = r.uniform(0, 2 * math.pi); k = r.uniform(.3, .75)
            x, y = cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)
            p.stroke("M%s,%s q3,-3 6,0" % (f(x - 3), f(y)), shade(skin, -.45), 2)
        with clipd(p, d):
            stamp(p, circle_d(1.1), grid_in((cx, cy, rx, ry), 11, seed, jitter=.4), shade(skin, -.28), opacity=.6)


@asset("food/vegetables/sweet-potato", "Sweet potato")
def sweet_potato(p):
    skin, flesh = "#b4503c", "#f4932e"
    shadow(p, 128, 210)
    spine = arc_spine(28, 150, 224, 176, .06, n=11)
    w = taper(11, 0, 38, 0, at=.45)
    d = _root(p, spine, w, skin, rings=shade(skin, -.3), seed=7)
    # a piece cut off in front, the orange face showing
    cx, cy = 150, 206
    pathd(p, smooth([(cx - 50, cy), (cx - 30, cy - 18), (cx + 20, cy - 18), (cx + 40, cy - 6), (cx + 50, cy + 6, 0), (cx + 30, cy + 18), (cx - 30, cy + 18)]), skin)
    oval(p, cx + 46, cy - 2, 10, 20, flesh, rot=10, line=outline(flesh), width=2)
    oval(p, cx + 46, cy - 2, 5, 12, shade(flesh, .2), rot=10, line=False)


@asset("food/vegetables/cassava", "Cassava")
def cassava(p):
    bark, flesh = "#7a4a2a", "#f6f0dc"
    shadow(p, 128, 220)
    for k, (x0, y0, x1, y1) in enumerate([(34, 110, 226, 156), (30, 168, 222, 204)]):
        spine = arc_spine(x0, y0, x1, y1, -.04, n=10)
        w = taper(10, 24, 27, 6, at=.25)
        d = _root(p, spine, w, bark if k else shade(bark, .1))
        r = random.Random(k)
        with clipd(p, d):
            for i in range(9):
                x = x0 + 20 + i * 20; y = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
                p.stroke("M%s,%s l%s,%s" % (f(x), f(y - 20), f(r.uniform(-6, 6)), f(40)), shade(bark, -.3), 1.8)
        # the cut end: white flesh, a pink ring, the woody core
        a = math.degrees(math.atan2(spine[1][1] - spine[0][1], spine[1][0] - spine[0][0]))
        oval(p, x0, y0, 9, 24, "#c87a7a", rot=a)
        oval(p, x0, y0, 7, 20, flesh, rot=a, line=False)
        p.circle(x0, y0, 3, "#d8c8a0", line=False)


@asset("food/vegetables/taro", "Taro")
def taro(p):
    skin, flesh, fleck = "#6a4a38", "#efe8e6", "#9a6a9a"
    shadow(p, 128, 210)
    cx, cy, rx, ry = 92, 150, 58, 72
    d = smooth(lumpy(cx, cy, rx, ry, 14, .05, seed=21, rot=-10))
    body(p, d, skin, (cx, cy, rx, ry), dark=-.25, gloss=0)
    with clipd(p, d):
        for k in range(-5, 6):
            y = cy + k * 13
            p.stroke(smooth([(cx - rx, y + 4), (cx, y - 4), (cx + rx, y + 4)], closed=False), shade(skin, -.35), 2.2)
            r = random.Random(k)
            for i in range(6):
                x = cx + r.uniform(-rx, rx)
                p.stroke("M%s,%s l%s,%s" % (f(x), f(y), f(r.uniform(-3, 3)), f(6)), shade(skin, .3), 1.2)
    p.limb((cx + 4, cy - ry + 6), (cx + 10, cy - ry - 16), 16, 10, "#a87a8a")
    hx, hy = 176, 186
    oval(p, hx, hy, 46, 38, skin)
    fd = ell(hx, hy, 40, 32)
    pathd(p, fd, flesh, line=False)
    with clipd(p, fd):
        stamp(p, circle_d(1.2), grid_in((hx, hy, 40, 32), 7, seed=22, jitter=.4), fleck)


@asset("food/vegetables/ginger", "Ginger")
def ginger(p):
    skin, rings = "#d8b47a", "#a8834a"
    shadow(p, 128, 210)
    parts = [((40, 180), (200, 196), 26), ((96, 186), (80, 110), 20), ((150, 190), (176, 120), 19), ((176, 130), (222, 100), 15), ((86, 120), (50, 92), 14)]
    ds = []
    for (x0, y0), (x1, y1), w in parts:
        spine = arc_spine(x0, y0, x1, y1, .05, n=6)
        ws = [w * .9, w, w * .95, w * .9, w * .85, w * .6]
        ds.append((spine, ws))
    for spine, ws in ds:
        pathd(p, sweep_d(spine, ws, ends=(False, False)), skin)
    for spine, ws in ds:                                       # fill again without outlines so the joints merge
        d = sweep_d(spine, [w - 2.5 for w in ws], ends=(False, False))
        pathd(p, d, skin, line=False)
        with clipd(p, d):
            for i in range(1, 5):
                (x0, y0), (x1, y1) = spine[i], spine[i + 1]
                L = math.hypot(x1 - x0, y1 - y0) or 1
                nx, ny = -(y1 - y0) / L, (x1 - x0) / L
                p.stroke(smooth([(x0 + nx * ws[i], y0 + ny * ws[i]), (x0 + (x1 - x0) * .2, y0 + (y1 - y0) * .2), (x0 - nx * ws[i], y0 - ny * ws[i])], closed=False), rings, 2)
            pathd(p, sweep_d([(x + w * .4, y + w * .5) for (x, y), w in zip(spine, ws)], ws, ends=(False, False)), shade(skin, -.12), line=False, opacity=.7)
    for (x0, y0), (x1, y1), w in parts[1:] + [((0, 0), (40, 180), 26)]:
        oval(p, x1, y1, w * .55, w * .5, mix(skin, "#e8d8a8", .6), line=outline(skin), width=2)


@asset("food/vegetables/onion", "Onion", three_d="items/food/onion")
def onion(p):
    skin = "#c8823a"
    shadow(p, 128, 170)
    cx, cy, r = 128, 158, 70
    d = smooth([(cx - 6, cy - r - 30), (cx - 10, cy - r + 4), (cx - r * .8, cy - r * .55), (cx - r, cy + r * .1), (cx - r * .66, cy + r * .74),
                (cx, cy + r * .95), (cx + r * .66, cy + r * .74), (cx + r, cy + r * .1), (cx + r * .8, cy - r * .55), (cx + 10, cy - r + 4),
                (cx + 4, cy - r - 30), (cx + 14, cy - r - 52, 0)])
    body(p, d, skin, (cx, cy, r, r), dark=-.25, gloss=.35)
    lines = [[(cx + k * .1, cy - r), (cx + k * .8, cy - r * .3), (cx + k, cy + r * .3), (cx + k * .5, cy + r)] for k in (-56, -32, -12, 10, 32, 56)]
    stripes(p, d, lines, shade(skin, -.3), 1.8)
    for a in (-30, -10, 10, 30):                                 # the root tuft
        p.stroke("M%s,%s l%s,%s" % (f(cx), f(cy + r * .92), f(10 * math.sin(math.radians(a))), f(12)), "#a8946a", 2.2)


@asset("food/vegetables/garlic", "Garlic", three_d="items/food/garlic")
def garlic(p):
    w, streak = "#f2ece0", "#b890b0"
    shadow(p, 128, 190)
    cx, cy, r = 112, 158, 64
    d = smooth([(cx - 6, cy - r - 26), (cx - 8, cy - r + 6), (cx - r * .85, cy - r * .4), (cx - r, cy + r * .2), (cx - r * .6, cy + r * .78),
                (cx, cy + r * .9), (cx + r * .6, cy + r * .78), (cx + r, cy + r * .2), (cx + r * .85, cy - r * .4), (cx + 8, cy - r + 6),
                (cx + 6, cy - r - 26), (cx + 2, cy - r - 46, 0)])
    body(p, d, w, (cx, cy, r, r), dark=-.12, gloss=0)
    lines = [[(cx + k * .1, cy - r), (cx + k * .9, cy - r * .3), (cx + k, cy + r * .3), (cx + k * .5, cy + r)] for k in (-48, -22, 4, 30, 54)]
    stripes(p, d, lines, shade(w, -.3), 2.2)
    stripes(p, d, [[(cx + k * .9 + 6, cy - r * .2), (cx + k + 6, cy + r * .4)] for k in (-36, -8, 18, 44)], streak, 2.5, .7)
    pathd(p, d, "none", line=outline(w))
    for a in (-30, -15, 0, 15, 30):
        p.stroke("M%s,%s l%s,%s" % (f(cx), f(cy + r * .88), f(12 * math.sin(math.radians(a))), f(10)), "#b8a888", 2)
    # a single clove
    cd = smooth([(190, 230), (176, 210), (182, 180), (200, 160, 0), (214, 184), (214, 214), (206, 230)])
    body(p, cd, w, (198, 200, 18, 34), dark=-.15, gloss=0)
    p.stroke(smooth([(196, 172), (196, 200), (200, 226)], closed=False), shade(w, -.25), 1.8)


@asset("food/vegetables/leek", "Leek", three_d="items/food/leek")
def leek(p):
    with fit(p, .84):
        white, pale, green = "#f2efe2", "#c8de8a", "#3e7a3e"
        shadow(p, 128, 210)
        x0, y0, x1, y1 = 30, 208, 150, 92
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        for a, ln, w, col in [(-34, 110, 30, shade(green, -.15)), (22, 106, 28, shade(green, -.1)), (-8, 120, 32, green), (40, 80, 22, green)]:
            ang = math.atan2(uy, ux) + math.radians(a)
            p.leaf((x1 - ux * 10, y1 - uy * 10), (x1 + ln * math.cos(ang), y1 + ln * math.sin(ang)), w, col, bend=.05, round_=.3)
        spine = [(x0 + ux * L * s, y0 + uy * L * s) for s in (i / 6 for i in range(7))]
        d = sweep_d(spine, [20, 21, 21, 20, 20, 21, 22], ends=(False, False))
        pathd(p, d, white)
        with clipd(p, d):
            pathd(p, sweep_d(spine[3:], [22] * 4, ends=(False, False)), pale, line=False)
            pathd(p, sweep_d(spine[5:], [24] * 2, ends=(False, False)), shade(pale, -.15), line=False)
            pathd(p, sweep_d([(x + 8, y + 10) for x, y in spine], [20] * 7, ends=(False, False)), shade(white, -.12), line=False, opacity=.7)
        pathd(p, d, "none", line=outline(pale))
        for a in range(-60, 61, 20):                                 # roots
            ang = math.atan2(-uy, -ux) + math.radians(a)
            p.stroke("M%s,%s l%s,%s" % (f(x0 - ux * 2), f(y0 - uy * 2), f(18 * math.cos(ang)), f(18 * math.sin(ang))), "#c8b890", 2.2)


@asset("food/vegetables/kohlrabi", "Kohlrabi")
def kohlrabi(p):
    g, leaf = "#b8d87a", "#5d9a3a"
    shadow(p, 128, 150)
    cx, cy, r = 128, 174, 56
    p.stroke(smooth([(cx, cy + r * .9), (cx + 4, cy + r + 4)], closed=False), shade(g, -.4), 3)
    _round(p, cx, cy, r, r * .96, g)
    # leaf stalks springing from the bulb's surface, curving up, each ending in a leaf
    for a, (ex, ey), (lx, ly) in [(-150, (50, 70), (24, 24)), (-115, (92, 44), (76, 6)), (-65, (166, 40), (186, 4)), (-30, (210, 66), (238, 22)),
                                  (-90, (130, 60), (128, 18))]:
        t = math.radians(a)
        sx, sy = cx + r * .82 * math.cos(t), cy + r * .8 * math.sin(t)
        mx, my = sx + (ex - sx) * .15, sy - 30
        pts = [((1 - u) ** 2 * sx + 2 * (1 - u) * u * mx + u * u * ex, (1 - u) ** 2 * sy + 2 * (1 - u) * u * my + u * u * ey) for u in (i / 6 for i in range(7))]
        d = sweep_d(pts, [4, 3.6, 3.4, 3.2, 3, 2.8, 2.6], ends=(False, False))
        pathd(p, d, shade(g, .05), width=2.2)
        p.leaf((ex, ey), (lx, ly), 30, leaf if a % 60 else shade(leaf, -.1), bend=.08, vein=shade(g, .1))
        oval(p, sx, sy + 2, 7, 3.5, shade(g, -.25), line=False)


def _round(p, cx, cy, rx, ry, col, **kw):
    return body(p, ell(cx, cy, rx, ry), col, (cx, cy, rx, ry), **kw)


@asset("food/vegetables/fennel-bulb", "Fennel bulb")
def fennel_bulb(p):
    with fit(p, 0.86):
        w, stalkc, frondc = "#e8eecc", "#a8c86a", "#5d9a3a"
        shadow(p, 128, 170)
        for (bx, by), (tx, ty) in [((100, 120), (70, 40)), ((128, 112), (128, 30)), ((156, 120), (186, 40))]:
            p.limb((bx, by), (tx, ty), 16, 10, stalkc)
            frond(p, (tx, ty + 6), (tx + (tx - 128) * .3 - 10, ty - 30), 4, 12, frondc)
            frond(p, (tx, ty + 6), (tx + (tx - 128) * .3 + 14, ty - 26), 4, 12, shade(frondc, .1))
        cx, cy = 128, 176
        d = smooth([(cx - 30, cy - 66), (cx - 70, cy - 30), (cx - 80, cy + 16), (cx - 52, cy + 46), (cx, cy + 52), (cx + 52, cy + 46), (cx + 80, cy + 16),
                    (cx + 70, cy - 30), (cx + 30, cy - 66)])
        body(p, d, w, (cx, cy, 80, 56), dark=-.12, gloss=0)
        for k in (-1, 1):                                              # the layers wrapping it
            pathd(p, smooth([(cx + k * 22, cy - 64), (cx + k * 66, cy - 20), (cx + k * 70, cy + 20), (cx + k * 40, cy + 46), (cx + k * 10, cy + 50),
                           (cx + k * 34, cy + 10), (cx + k * 30, cy - 30)]), shade(w, -.06) if k > 0 else shade(w, .2))
        p.stroke(smooth([(cx - 6, cy - 64), (cx - 2, cy), (cx, cy + 48)], closed=False), shade(w, -.25), 2)


# ---- leaves, heads, stalks ---------------------------------------------------------------------------------------------
@asset("food/vegetables/cabbage", "Cabbage", three_d="items/food/cabbage")
def cabbage(p):
    head, leaf = "#c4dc8a", "#5d8a3e"
    shadow(p, 128, 210)
    cx, cy = 128, 140
    for a, ln, w in [(200, 104, 80), (-20, 104, 80), (230, 86, 64), (-50, 86, 64)]:     # the outer leaves, spread and cupping
        ang = math.radians(a)
        p.leaf((cx, cy + 50), (cx + ln * math.cos(ang), cy + 50 + ln * math.sin(ang) * .7), w, leaf if a > 100 else shade(leaf, -.12), bend=.0, round_=.6,
               vein=shade(leaf, .3))
    _round(p, cx, cy, 72, 68, head, dark=-.14, gloss=0)
    hd = ell(cx, cy, 72, 68)
    stripes(p, hd, [[(cx - 60, cy - 30), (cx - 10, cy - 64), (cx + 40, cy - 50)], [(cx + 20, cy - 66), (cx + 60, cy - 20), (cx + 60, cy + 30)],
                    [(cx - 70, cy + 10), (cx - 40, cy - 30), (cx, cy - 20)]], shade(head, -.2), 2.5)
    stripes(p, hd, [[(cx - 30, cy - 50), (cx, cy - 10), (cx - 10, cy + 40)], [(cx + 30, cy - 40), (cx + 20, cy + 10), (cx + 40, cy + 50)]], shade(head, .35), 3)
    for a, w in [(150, 70), (30, 70)]:                          # the cupping wrapper leaves in front
        ang = math.radians(a)
        d = smooth([(cx, cy + 66), (cx + 80 * math.cos(ang), cy + 66 - 40), (cx + 80 * math.cos(ang) * .9, cy - 4), (cx + 30 * math.cos(ang), cy + 40)])
        pathd(p, d, leaf if a > 90 else shade(leaf, -.1))
        p.stroke(smooth([(cx + 6 * math.cos(ang), cy + 62), (cx + 50 * math.cos(ang), cy + 30), (cx + 74 * math.cos(ang), cy + 6)], closed=False), shade(leaf, .35), 2.4)


@asset("food/vegetables/lettuce", "Lettuce")
def lettuce(p):
    g, heart = "#7fbe46", "#d4e888"
    shadow(p, 128, 210)
    base = (128, 226)
    # a butterhead: a few broad soft outer leaves splayed round a round pale heart
    for a, L, w, k in [(-160, 100, 74, -.16), (-20, 100, 74, -.16), (-128, 112, 84, -.06), (-52, 112, 84, -.06)]:
        t = math.radians(a)
        c = (base[0] + L * .55 * math.cos(t), base[1] + L * .55 * math.sin(t) * .9)
        pts = ruffle(c[0], c[1], L * .55, w * .5, 30, .025, rot=a)
        pathd(p, smooth(pts, t=.9), shade(g, k))
        p.stroke(smooth([base, (base[0] + L * .5 * math.cos(t), base[1] + L * .5 * math.sin(t) * .9), (base[0] + L * .9 * math.cos(t), base[1] + L * .9 * math.sin(t) * .9)], closed=False), shade(g, .3), 2.4)
    hx, hy = 128, 160
    body(p, ell(hx, hy, 58, 54), heart, (hx, hy, 58, 54), dark=-.12, gloss=0)
    for k, col in ((-1, shade(g, .18)), (1, shade(g, .08))):                 # two leaves wrapping the heart
        pathd(p, smooth([(hx, hy + 56), (hx + k * 62, hy + 30), (hx + k * 64, hy - 14), (hx + k * 40, hy - 46), (hx + k * 14, hy - 20), (hx + k * 10, hy + 20)]), col)
        p.stroke(smooth([(hx + k * 4, hy + 52), (hx + k * 36, hy + 20), (hx + k * 46, hy - 24)], closed=False), shade(col, .3), 2.2)
    p.stroke(smooth([(hx - 12, hy - 40), (hx, hy - 50), (hx + 12, hy - 40)], closed=False), shade(heart, -.25), 2)


@asset("food/vegetables/spinach", "Spinach")
def spinach(p):
    with fit(p, 0.86):
        g, stem = "#2f6e2e", "#8ab85a"
        shadow(p, 128, 160)
        base = (128, 222)
        for a, ln, w in [(-150, 150, 56), (-30, 150, 56), (-125, 170, 60), (-55, 170, 60), (-90, 180, 64), (-105, 120, 52), (-72, 126, 52)]:
            ang = math.radians(a)
            mid = (base[0] + 60 * math.cos(ang), base[1] + 60 * math.sin(ang))
            tip = (base[0] + ln * math.cos(ang), base[1] + ln * math.sin(ang))
            p.limb(base, mid, 6, 5, stem)
            col = g if abs(a + 90) < 40 else shade(g, -.12)
            # a spade-shaped leaf: wide near the stalk, rounded tip
            L = math.hypot(tip[0] - mid[0], tip[1] - mid[1]); ux, uy = (tip[0] - mid[0]) / L, (tip[1] - mid[1]) / L; nx, ny = -uy, ux
            pts = [mid, (mid[0] + nx * w * .5 - ux * 4, mid[1] + ny * w * .5 - uy * 4), (mid[0] + ux * L * .4 + nx * w * .5, mid[1] + uy * L * .4 + ny * w * .5),
                   (mid[0] + ux * L * .85 + nx * w * .25, mid[1] + uy * L * .85 + ny * w * .25), (tip[0], tip[1]),
                   (mid[0] + ux * L * .85 - nx * w * .25, mid[1] + uy * L * .85 - ny * w * .25), (mid[0] + ux * L * .4 - nx * w * .5, mid[1] + uy * L * .4 - ny * w * .5),
                   (mid[0] - nx * w * .5 - ux * 4, mid[1] - ny * w * .5 - uy * 4)]
            p.shape(pts, col)
            p.stroke("M%s,%s L%s,%s" % (f(mid[0]), f(mid[1]), f(tip[0] - ux * 10), f(tip[1] - uy * 10)), shade(col, .35), 2)
            for s in (.3, .55, .75):
                x, y = mid[0] + ux * L * s, mid[1] + uy * L * s
                for side in (1, -1):
                    p.stroke("M%s,%s L%s,%s" % (f(x), f(y), f(x + nx * side * w * .3 + ux * 10), f(y + ny * side * w * .3 + uy * 10)), shade(col, .25), 1.4)
        p.limb((114, 210), (142, 210), 10, 10, "#c8a46a")              # the tie


@asset("food/vegetables/kale", "Kale")
def kale(p):
    g, stem = "#3e5e46", "#a8c0a0"
    shadow(p, 128, 160)
    base = (128, 224)
    for a, ln in [(-140, 150), (-40, 150), (-118, 176), (-62, 176), (-90, 188)]:
        ang = math.radians(a)
        tip = (base[0] + ln * math.cos(ang), base[1] + ln * math.sin(ang))
        L = ln; ux, uy = math.cos(ang), math.sin(ang); nx, ny = -uy, ux
        col = g if abs(a + 90) < 30 else shade(g, -.12)
        pts = [(base[0] + ux * 40, base[1] + uy * 40)]
        n = 16
        for k in range(1, n + 1):                                   # frilly curled edge both sides
            s = .25 + .75 * k / n
            w = 34 * math.sin(math.pi * min(1, (s - .2) * 1.2)) + (7 if k % 2 else 0)
            pts.append((base[0] + ux * L * s + nx * w, base[1] + uy * L * s + ny * w))
        pts.append((tip[0], tip[1]))
        for k in range(n, 0, -1):
            s = .25 + .75 * k / n
            w = 34 * math.sin(math.pi * min(1, (s - .2) * 1.2)) + (7 if k % 2 == 0 else 0)
            pts.append((base[0] + ux * L * s - nx * w, base[1] + uy * L * s - ny * w))
        p.shape(pts, col, t=.7)
        p.limb(base, (base[0] + ux * L * .9, base[1] + uy * L * .9), 9, 3, stem, width=2)
        for s in (.4, .55, .7, .85):
            x, y = base[0] + ux * L * s, base[1] + uy * L * s
            for side in (1, -1):
                p.stroke("M%s,%s L%s,%s" % (f(x), f(y), f(x + nx * side * 24 + ux * 10), f(y + ny * side * 24 + uy * 10)), shade(stem, -.1), 1.6)


@asset("food/vegetables/celery", "Celery")
def celery(p):
    with fit(p, 0.92):
        g, leaf = "#a8cc6a", "#5d9a3a"
        shadow(p, 128, 150)
        stalks = [(96, 108, -14), (160, 108, 14), (110, 96, -6), (146, 96, 6), (128, 90, 0)]
        for bx, top, lean in stalks:                                  # leaves on top first
            tx = bx + lean * 1.4
            for a in (-40, 0, 40):
                ang = math.radians(-90 + a + lean)
                p.leaf((tx, top - 52), (tx + 40 * math.cos(ang), top - 52 + 40 * math.sin(ang)), 20, leaf if a else shade(leaf, .1), bend=.1)
        for bx, top, lean in stalks:
            x0, x1 = bx - lean * .3, bx + lean * 1.4
            spine = [(x0, 228), ((x0 + x1) / 2, (228 + top - 50) / 2), (x1, top - 50)]
            d = sweep_d(spine, [17, 14, 9], ends=(False, False))
            pathd(p, d, g)
            with clipd(p, d):
                for k in (-8, 0, 8):
                    p.stroke(smooth([(x0 + k, 230), (x1 + k * .6, top - 50)], closed=False), shade(g, .3 if k else -.15), 2.2)
        pathd(p, sweep_d([(110, 228), (146, 228)], [7, 7], ends=(False, False)), "#e8eed0")


@asset("food/vegetables/asparagus", "Asparagus")
def asparagus(p):
    g, tip = "#6e9e3a", "#7a5a8a"
    shadow(p, 128, 130)
    spears = [(96, 40, -10), (114, 30, -4), (132, 26, 2), (150, 32, 8), (166, 44, 12), (106, 50, -6), (142, 48, 6), (124, 40, 0)]
    for bx, ty, lean in spears:
        x0, x1 = bx - lean * .4 + (128 - bx) * .25, bx + lean
        spine = [(x0, 226), ((x0 + x1) / 2, (226 + ty) / 2), (x1, ty + 10)]
        d = sweep_d(spine, [9, 8.5, 7], ends=(False, False))
        pathd(p, d, g)
        with clipd(p, d):
            pathd(p, sweep_d([(x + 4, y) for x, y in spine], [9, 8.5, 7], ends=(False, False)), shade(g, -.15), line=False)
        head = smooth([(x1 - 8, ty + 18), (x1 - 6, ty + 2), (x1, ty - 10, 0), (x1 + 6, ty + 2), (x1 + 8, ty + 18)])
        pathd(p, head, mix(g, tip, .5))
        for k in (0, 1, 2):                                       # scale leaves up the spear
            y = ty + 40 + k * 46
            x = x1 + (x0 - x1) * (y - ty) / (226 - ty)
            p.shape([(x - 6, y + 8), (x - 1, y - 6, 0), (x + 5, y + 8)], mix(g, tip, .35), width=1.6)
    pathd(p, sweep_d([(88, 176), (170, 176)], [8, 8], ends=(False, False)), "#c84a3a")      # the band


@asset("food/vegetables/rhubarb", "Rhubarb")
def rhubarb(p):
    red, leaf = "#d03a4c", "#4f8a34"
    shadow(p, 128, 170)
    stalks = [(70, 226, 96, 70), (110, 228, 124, 60), (150, 228, 154, 66), (190, 226, 176, 76)]
    for x0, y0, x1, y1 in stalks:                                  # the big crinkled leaves at the tops
        pathd(p, smooth(lumpy(x1, y1 - 18, 46, 30, 16, .12, seed=x0)), leaf if x0 % 20 else shade(leaf, -.1))
        for a in (-150, -90, -30):
            ang = math.radians(a)
            p.stroke("M%s,%s L%s,%s" % (f(x1), f(y1 - 4), f(x1 + 36 * math.cos(ang)), f(y1 - 4 + 24 * math.sin(ang))), shade(leaf, .3), 1.8)
    for x0, y0, x1, y1 in stalks:
        spine = [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)]
        d = sweep_d(spine, [12, 11, 9], ends=(False, False))
        pathd(p, d, red)
        with clipd(p, d):
            pathd(p, sweep_d([(x + 5, y) for x, y in spine], [12, 11, 9], ends=(False, False)), shade(red, -.18), line=False)
            p.stroke(smooth([(x1 - 3, y1), ((x0 + x1) / 2 - 3, (y0 + y1) / 2 + 30)], closed=False), "#8ab04a", 3, .9)
            p.stroke(smooth([(x0 - 4, y0), ((x0 + x1) / 2 - 4, (y0 + y1) / 2)], closed=False), shade(red, .3), 2)


@asset("food/vegetables/broccoli", "Broccoli")
def broccoli(p):
    g, stem = "#3e7a34", "#9cc46a"
    shadow(p, 128, 120)
    for (x0, y0), (x1, y1), w in [((128, 228), (128, 130), 30), ((122, 170), (80, 120), 14), ((134, 170), (178, 122), 14), ((128, 150), (128, 100), 16)]:
        p.limb((x0, y0), (x1, y1), w, w * .8, stem)
    p.leaf((116, 196), (60, 176), 18, "#5d9a3a", bend=-.1)
    p.leaf((140, 190), (196, 172), 18, "#5d9a3a", bend=.1)
    for cx, cy, r in [(78, 104, 40), (178, 104, 40), (110, 78, 42), (150, 76, 42), (128, 112, 38)]:
        d = smooth(lumpy(cx, cy, r, r * .9, 10, .1, seed=cx))
        drupes(p, d, (cx, cy, r, r * .9), 7.5, g, seed=cx, gloss=False, dark=-.3)


@asset("food/vegetables/cauliflower", "Cauliflower")
def cauliflower(p):
    curd, leaf = "#f2ead0", "#5d9a3a"
    shadow(p, 128, 220)
    cx, cy = 128, 140
    for a in (200, 230, 260, 280, 310, 340):
        ang = math.radians(a)
        p.leaf((cx, cy + 60), (cx + 120 * math.cos(ang), cy + 60 + 110 * math.sin(ang)), 52, leaf if a < 270 else shade(leaf, -.1), bend=.05,
               vein=shade(leaf, .35))
    d = smooth([(cx - 80, cy + 20), (cx - 74, cy - 30), (cx - 40, cy - 62), (cx, cy - 70), (cx + 40, cy - 62), (cx + 74, cy - 30), (cx + 80, cy + 20), (cx, cy + 40)])
    drupes(p, d, (cx, cy - 16, 80, 56), 10, curd, seed=41, gloss=False, dark=-.15, step=15)
    for a, k in [(150, 1), (30, -1)]:                                 # the leaves wrapping in front
        pathd(p, smooth([(cx, cy + 82), (cx - k * 96, cy + 40), (cx - k * 100, cy - 6, 0), (cx - k * 50, cy + 40)]), leaf if k > 0 else shade(leaf, -.1))
        p.stroke(smooth([(cx - k * 10, cy + 76), (cx - k * 66, cy + 36), (cx - k * 94, cy + 4)], closed=False), shade(leaf, .35), 2.4)
    pathd(p, smooth([(cx - 30, cy + 90), (cx, cy + 50), (cx + 30, cy + 90), (cx, cy + 96)]), shade(leaf, .1))


@asset("food/vegetables/artichoke", "Artichoke")
def artichoke(p):
    g, purple = "#6e9450", "#7e4a78"
    shadow(p, 128, 110)
    cx, cy, rx, ry = 128, 126, 80, 70
    p.limb((128, 232), (128, 196), 28, 30, shade(g, .1))                      # the thick stem, cut flat on the ground
    oval(p, 128, 230, 15, 4, mix(g, "#e8e2b8", .6), line=outline(g), width=2)
    oval(p, cx, cy, rx * .92, ry * .92, shade(g, -.3))

    def bract(x, base, w, h, k):
        ang = (cx - x) * .28                                              # leaning in towards the middle
        pts = [(x - w / 2, base + 6), (x - w * .55, base - h * .45), (x - w * .3, base - h * .88), (x - 5, base - h, 0), (x, base - h + 5, 0),
               (x + 5, base - h, 0), (x + w * .3, base - h * .88), (x + w * .55, base - h * .45), (x + w / 2, base + 6)]
        col = shade(g, k)
        d = smooth(rot_pts(pts, x, base, ang), t=.8)
        pid = _ref(p, d)
        use(p, pid, col, line=outline(g), width=2.6)
        with clip_ref(p, pid):
            tx, ty = rot_pts([(x, base - h)], x, base, ang)[0]
            oval(p, tx, ty + 4, w * .4, h * .2, purple, line=False, opacity=.8)
            use(p, pid, shade(col, -.14), transform="translate(%s 0)" % f(w * .55))
        p.stroke(smooth(rot_pts([(x, base), (x, base - h * .6)], x, base, ang), closed=False), shade(col, .25), 1.6)
    # the closed tip, a row, the widest row at the middle, then smaller rows narrowing into the stem
    for x in (112, 144): bract(x, 70, 34, 34, .02)
    bract(128, 66, 36, 40, .08)
    for x in (80, 128, 176): bract(x, 110, 54, 56, .0)
    for x in (58, 103, 153, 198): bract(x, 150, 52, 58, .06)
    for x in (92, 128, 164): bract(x, 186, 46, 50, .1)
    for x in (112, 144): bract(x, 204, 34, 34, .14)


@asset("food/vegetables/brussels-sprouts", "Brussels sprouts")
def brussels_sprouts(p):
    g = "#76a442"
    shadow(p, 128, 220)
    for cx, cy, r in [(98, 132, 30), (152, 128, 30), (64, 188, 34), (126, 190, 36), (188, 186, 34)]:
        d = _round(p, cx, cy, r, r * .95, g, dark=-.25, gloss=0)
        with clipd(p, d):                                             # the wrapped leaves
            pathd(p, smooth([(cx - r, cy + r), (cx - r * .9, cy - r * .2), (cx - r * .2, cy - r * .9), (cx + r * .2, cy - r * .2), (cx, cy + r)]), shade(g, .18))
            pathd(p, smooth([(cx + r, cy + r), (cx + r * .95, cy), (cx + r * .4, cy - r * .5), (cx, cy + r * .1), (cx - r * .2, cy + r)]), shade(g, -.08))
        pathd(p, d, "none", line=outline(g))
        oval(p, cx + 2, cy + r * .82, 7, 4, "#e8e4b0", line=outline("#c8c890"), width=1.6)


@asset("food/vegetables/corn", "Ear of maize", three_d="items/food/corn")
def corn(p):
    kern, husk = "#f4c63a", "#8ab64a"
    shadow(p, 128, 190)
    rot = -55
    cx, cy = 128, 136
    tf = lambda pts: rot_pts(pts, cx, cy, rot)
    # the husk leaves peeled back behind the ear
    for side, col in [(1, shade(husk, -.12)), (-1, husk)]:
        p.shape(tf([(cx - 70, cy), (cx - 30, cy + side * 30), (cx + 30, cy + side * 54), (cx + 90, cy + side * 62, 0), (cx + 40, cy + side * 34), (cx - 20, cy + side * 12)]), col)
    ear = smooth(tf([(cx - 92, cy - 22), (cx + 40, cy - 26), (cx + 86, cy - 14), (cx + 100, cy, 0), (cx + 86, cy + 14), (cx + 40, cy + 26), (cx - 92, cy + 22)]))
    pathd(p, ear, kern)
    with clipd(p, ear):
        kd = smooth([(-4.6, -3), (4.6, -3), (4.6, 3), (-4.6, 3)], t=.6)
        for row in range(-4, 5):                                   # kernels: one stamp, rows in the ear's own (rotated) frame
            sh = kern if row < 2 else shade(kern, -.12 - .03 * row)
            stamp(p, kd, [(cx + col * 10.5 + (5 if row % 2 else 0), cy + row * 7) for col in range(-9, 10)], sh, line=shade(kern, -.4), width=1.2,
                  transform="rotate(%s %s %s)" % (rot, cx, cy))
    pathd(p, ear, "none", line=outline(kern))
    p.shape(tf([(cx - 100, cy - 8), (cx - 60, cy - 20), (cx - 30, cy + 26), (cx - 100, cy + 10)]), shade(husk, .12))   # front husk wrap
    p.limb(tf([(cx - 98, cy)])[0], tf([(cx - 124, cy + 2)])[0], 18, 14, "#a8a050")
    for k in (-3, 0, 3):                                          # silk
        p.stroke(smooth(tf([(cx + 96, cy + k), (cx + 112, cy + k * 3 - 6), (cx + 124, cy + k * 4 + 4)]), closed=False), "#c89a5a", 1.8)


# ---- pods ------------------------------------------------------------------------------------------------------------
def _pea_pod(p, x0, y0, x1, y1, bow, col, w, n_seeds=0, seed_col=None, seed_r=None, bumps=0):
    spine = arc_spine(x0, y0, x1, y1, bow, n=13)
    ws = taper(13, 0, w, 0, at=.5, power=.5)
    if bumps:
        ws = [ww * (1 + .12 * math.cos(i * math.pi * 2 * bumps / 12)) if 0 < i < 12 else ww for i, ww in enumerate(ws)]
    d = pod(p, spine, ws, col)
    if bumps:
        with clipd(p, d):
            for i in range(bumps):
                x, y = spine[2 + i * 8 // max(1, bumps - 1)]
                oval(p, x, y - 2, w * .7, w * .55, shade(col, .2), line=False, opacity=.55)
        p.stroke(smooth([(x, y - w * .8) for (x, y), w in zip(spine[1:-1], ws[1:-1])], closed=False), shade(col, -.3), 1.8)
    if n_seeds:
        with clipd(p, d):
            pathd(p, sweep_d(spine, [ww * .7 for ww in ws]), shade(col, .3), line=False)
        for i in range(n_seeds):
            x, y = spine[2 + i * 8 // max(1, n_seeds - 1) if n_seeds > 1 else 6]
            p.circle(x, y, seed_r or w * .55, seed_col, line=True)
            p.circle(x - 3, y - 3, 2, WHITE, line=False, opacity=.6)
    return spine


@asset("food/vegetables/pea-pods", "Pea pods", three_d="items/food/pea-pods")
def pea_pods(p):
    g = "#62b83a"
    shadow(p, 128, 210)
    # a closed pod behind, lying on the ground: slim, bright, curved, the peas showing as small bumps
    _pea_pod(p, 46, 176, 214, 160, .12, shade(g, -.06), 17, bumps=6)
    _tendril(p, 46, 176, "#5d9a3a")
    # an opened pod in front: a row of small round peas in the split
    spine = arc_spine(30, 198, 222, 192, .05, n=13)
    ws = taper(13, 0, 21, 0, at=.5, power=.5)
    pod(p, spine, ws, g)
    with clipd(p, sweep_d(spine, ws)):
        pathd(p, sweep_d([(x, y - 3) for x, y in spine], [w * .7 for w in ws]), shade(g, .4), line=False)
    for i in range(8):
        x, y = spine[2 + i * 9 // 8]
        x += (i % 2) * 3
        p.circle(x, y - 3, 8.5, "#74c63e")
        p.circle(x - 2.6, y - 5.6, 2, WHITE, line=False, opacity=.55)
    _tendril(p, 30, 198, "#5d9a3a")


def _tendril(p, x, y, col):
    """the curly tendril on a pea's stalk"""
    p.limb((x, y), (x - 12, y - 10), 5, 4, col)
    pts = [(x - 12 + 9 * math.cos(t) * (1 - t / 16), y - 10 - 4 - t * 1.6 + 6 * math.sin(t)) for t in (i * .5 for i in range(20))]
    p.stroke(smooth(pts, closed=False), outline(col), 4)
    p.stroke(smooth(pts, closed=False), col, 2)


def _kidney(cx, cy, rx, ry, rot=0):
    """a broad bean seen flat: a kidney with a dent on one long side"""
    pts = [(cx - rx, cy), (cx - rx * .7, cy - ry), (cx, cy - ry * .9), (cx + rx * .7, cy - ry), (cx + rx, cy), (cx + rx * .7, cy + ry),
           (cx + rx * .15, cy + ry * .9), (cx, cy + ry * .55), (cx - rx * .15, cy + ry * .9), (cx - rx * .7, cy + ry)]
    return smooth(rot_pts(pts, cx, cy, rot))


@asset("food/vegetables/bean-pods", "Bean pods", three_d="items/food/bean-pods")
def bean_pods(p):
    g, bean, wool = "#6e8a44", "#bcd27c", "#f4f2e4"
    shadow(p, 128, 220)
    # broad beans: a thick, dull, leathery pod lying behind (lumpy over its big beans) ...
    _pea_pod(p, 30, 170, 226, 160, .07, shade(g, -.06), 28, bumps=4)
    p.limb((30, 170), (14, 162), 12, 9, shade(g, -.25))
    # ... and one split open in front: the white woolly lining, four big flat kidney beans
    spine = arc_spine(24, 202, 232, 198, .04, n=13)
    ws = taper(13, 0, 30, 0, at=.5, power=.4)
    pod(p, spine, ws, g)
    with clipd(p, sweep_d(spine, ws)):
        pathd(p, sweep_d([(x, y - 2) for x, y in spine], [w * .8 for w in ws]), wool, line=False)
        for (x, y), w in zip(spine[2:-2], ws[2:-2]):
            p.circle(x, y - w * .62, 4, shade(wool, -.06), line=False)
    for i in range(4):
        x, y = spine[2 + i * 3]
        x += 4
        d = _kidney(x, y - 3, 19, 13, rot=-4)
        body(p, d, bean, (x, y - 3, 19, 13), dark=-.15, gloss=.4)
        oval(p, x, y - 13, 6, 2.4, shade(bean, -.4), line=False)          # the dark hilum
    p.limb((24, 202), (8, 196), 12, 9, shade(g, -.25))


@asset("food/vegetables/green-beans", "Green beans")
def green_beans(p):
    g = "#5aa03a"
    shadow(p, 128, 210)
    r = random.Random(51)
    # a loose heap: beans lying across each other, the lowest on the ground
    for i, (x0, y0, x1, y1, bow) in enumerate([(24, 168, 214, 196, .05), (40, 206, 226, 172, -.06), (30, 190, 220, 210, .04), (60, 150, 230, 186, .07),
                                              (20, 214, 200, 218, -.03), (50, 222, 232, 204, .02)]):
        spine = arc_spine(x0, y0, x1, y1, bow, n=12)
        ws = [2, 6, 7, 7.5, 7, 7.5, 7.5, 7, 7.5, 7, 5, 1]
        d = sweep_d(spine, ws)
        col = g if i % 2 else shade(g, .08)
        pathd(p, d, col)
        p.stroke(smooth([(x, y - 2.5) for x, y in spine[1:-1]], closed=False), shade(col, .3), 2)
        p.stroke("M%s,%s l%s,%s" % (f(x1), f(y1), f(9), f(-4 if y1 < y0 else 3)), shade(col, -.2), 2)


@asset("food/vegetables/soybeans", "Soybeans")
def soybeans(p):
    g, fuzz, bean = "#8fae46", "#c8a466", "#e8d28c"
    shadow(p, 128, 220)
    # short plump pods, one outline each, slightly flattened and pinched between their two or three beans; a fine tawny fringe
    for cx, cy, rot, n in [(160, 178, 10, 2), (96, 196, -6, 3)]:
        L = 36 * n
        m = 10 * n + 1
        spine = rot_pts([(cx - L / 2 + L * i / (m - 1), cy) for i in range(m)], cx, cy, rot)
        ws = [w * .86 for w in lobed_widths(m, n, 21, waist=.85)]
        pts = sweep(spine, ws, ends=(False, False))
        d = smooth(pts)
        pid = _ref(p, d)
        hairs = []
        for (x, y), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            mx, my = (x + x2) / 2, (y + y2) / 2
            ox, oy = mx - cx, my - cy
            l = math.hypot(ox, oy) or 1
            hairs.append("M%s,%sl%s,%s" % (f(mx), f(my), f(3.5 * ox / l), f(3.5 * oy / l)))
        p.stroke(" ".join(hairs), fuzz, 1.1)
        use(p, pid, g, line=outline(g))
        with clip_ref(p, pid):
            use(p, pid, shade(g, -.15), transform="translate(0 8)")
            use(p, pid, g, transform="translate(0 -2)")
            for i in range(n):                                    # each bean swelling, a soft highlight
                bx, by = spine[int((i + .5) * (m - 1) / n)]
                oval(p, bx - 3, by - 7, 9, 5, shade(g, .25), rot=rot, line=False)
            for i in range(1, n):                                  # the pinches
                bx, by = spine[int(i * (m - 1) / n)]
                p.stroke("M%s,%s l%s,%s" % (f(bx), f(by - 20), f(math.sin(math.radians(rot)) * -6), f(9)), shade(g, -.35), 2)
                p.stroke("M%s,%s l%s,%s" % (f(bx), f(by + 20), f(math.sin(math.radians(rot)) * 6), f(-9)), shade(g, -.35), 2)
        use(p, pid, "none", line=outline(g))
        x, y = spine[0]
        p.limb((x, y), (x - 10, y - 8), 5, 4, "#8a8a4a")
    for x, y in [(150, 222), (176, 226), (202, 222), (226, 216)]:
        body(p, ell(x, y, 11, 9), bean, (x, y, 11, 9), dark=-.15, gloss=.5)
        oval(p, x + 4, y - 1, 3, 1.6, shade(bean, -.4), line=False)


@asset("food/vegetables/okra", "Okra")
def okra(p):
    g = "#5a9a3a"
    shadow(p, 128, 210)
    # a pile: one pod on the ground, two resting on it; a cut slice (the five-chambered star) on the ground in front
    for x0, y0, x1, y1, bow in [(56, 150, 214, 170, .04), (34, 178, 196, 196, .04), (60, 206, 222, 214, .02)]:
        spine = arc_spine(x0, y0, x1, y1, bow, n=10)
        ws = taper(10, 13, 17, 0, at=.2)
        d = sweep_d(spine, ws, ends=(False, True))
        pid = _ref(p, d)
        use(p, pid, g, line=outline(g))
        with clip_ref(p, pid):
            use(p, pid, shade(g, -.18), transform="translate(0 7)")
            use(p, pid, g, transform="translate(0 -3)")
            for k in (-.6, -.15, .3, .75):                          # the ridges
                p.stroke(smooth([(x + (-(spine[min(i + 1, 9)][1] - spine[max(i - 1, 0)][1])) / 20 * w * k,
                                  y + (spine[min(i + 1, 9)][0] - spine[max(i - 1, 0)][0]) / 20 * w * k) for i, ((x, y), w) in enumerate(zip(spine, ws))], closed=False),
                         shade(g, .25 if k < 0 else -.2), 2)
        use(p, pid, "none", line=outline(g))
        p.limb((x0, y0), (x0 - 16, y0 - 4), 16, 8, shade(g, -.15))
    sx, sy, r = 54, 214, 18
    star = [(sx + (r if k % 2 else r * .8) * math.cos(math.pi * k / 5 - math.pi / 2), sy + (r if k % 2 else r * .8) * .8 * math.sin(math.pi * k / 5 - math.pi / 2)) for k in range(10)]
    p.limb((sx - r, sy), (sx - r, sy + 6), 2, 2, g, line=False)
    pathd(p, smooth([(x, y + 6) for x, y in star], t=.8), shade(g, -.2))
    p.shape(star, g, t=.8)
    p.shape([(sx + (x - sx) * .8, sy + (y - sy) * .8) for x, y in star], "#d8eaa8", line=False, t=.8)
    for i in range(5):
        a = 2 * math.pi * i / 5 - math.pi / 2
        p.circle(sx + 8 * math.cos(a), sy + 6.4 * math.sin(a), 3, "#f4f6e4", line=shade(g, -.1), width=1.2)


# ---- gourds, nightshades ------------------------------------------------------------------------------------------------
@asset("food/vegetables/tomato", "Tomato", three_d="items/food/tomato")
def tomato(p):
    red = "#e0302a"
    shadow(p, 128, 190)
    for cx, cy, rx, ry in [(176, 174, 46, 40), (104, 148, 80, 72)]:
        d = smooth([(cx, cy - ry * .82), (cx + rx * .5, cy - ry), (cx + rx * .95, cy - ry * .5), (cx + rx, cy + ry * .2), (cx + rx * .7, cy + ry * .8),
                    (cx, cy + ry), (cx - rx * .7, cy + ry * .8), (cx - rx, cy + ry * .2), (cx - rx * .95, cy - ry * .5), (cx - rx * .5, cy - ry)])
        body(p, d, red, (cx, cy, rx, ry), dark=-.22, gloss=.65)
        calyx(p, cx, cy - ry * .84, 6, rx * .42, "#3e8a2e", squash=.45, w=rx * .12, droop=rx * .06)
        stalk(p, (cx, cy - ry * .86), (cx + 4, cy - ry * .86 - rx * .2), rx * .1, "#3e8a2e")


@asset("food/vegetables/bell-pepper", "Bell pepper")
def bell_pepper(p):
    red, yellow, stem = "#d8241e", "#f4c21a", "#3e7a2e"
    shadow(p, 128, 210)
    for cx, cy, col, s in [(170, 140, yellow, .8), (104, 150, red, 1.0)]:
        top = cy - 68 * s
        lobes = [(-44, 0, 34, 62, shade(col, -.15)), (44, 0, 34, 62, shade(col, -.15)), (0, 4, 38, 70, col)]
        for dx, dy, rx, ry, c in lobes:
            d = smooth([(cx + dx * s - rx * s * .7, top + 10 * s), (cx + dx * s, top), (cx + dx * s + rx * s * .8, top + 12 * s), (cx + dx * s + rx * s, cy + dy * s),
                        (cx + dx * s + rx * s * .7, cy + (ry + 4) * s), (cx + dx * s, cy + (ry + 10) * s), (cx + dx * s - rx * s * .7, cy + (ry + 4) * s),
                        (cx + dx * s - rx * s, cy + dy * s)])
            body(p, d, c, (cx + dx * s, cy, rx * s, ry * s), dark=-.15, gloss=.55 if dx == 0 else 0)
        oval(p, cx, top + 4 * s, 22 * s, 8 * s, shade(stem, -.1))
        pathd(p, smooth([(cx - 6 * s, top + 4 * s), (cx - 5 * s, top - 20 * s), (cx + 6 * s, top - 32 * s, 0), (cx + 8 * s, top - 18 * s), (cx + 6 * s, top + 4 * s)], t=.7), stem)


@asset("food/vegetables/chili-pepper", "Chili pepper")
def chili_pepper(p):
    red, stem = "#d41c1c", "#3e7a2e"
    shadow(p, 128, 210)
    # two chillies lying on the ground side by side, the back one a little higher (further away), tips curling up
    for k, (x0, y0, x1, y1, bow, col) in enumerate([(52, 192, 226, 176, .1, shade(red, -.1)), (30, 206, 214, 196, .07, red)]):
        spine = arc_spine(x0, y0, x1, y1, bow, n=11)
        spine[-1] = (spine[-1][0], spine[-1][1] - 8)
        ws = taper(11, 13, 15, 0, at=.15)
        d = sweep_d(spine, ws, ends=(False, True))
        pid = _ref(p, d)
        use(p, pid, col, line=outline(col))
        with clip_ref(p, pid):
            pathd(p, sweep_d([(x + 2, y + w * .6) for (x, y), w in zip(spine, ws)], ws, ends=(False, True)), shade(col, -.2), line=False)
            p.stroke(smooth([(x, y - w * .45) for (x, y), w in zip(spine[1:8], ws[1:8])], closed=False), shade(col, .4), 3, .8)
        use(p, pid, "none", line=outline(col))
        oval(p, x0 - 2, y0 - 1, 10, 15, stem, rot=0)
        p.limb((x0 - 8, y0 - 2), (x0 - 24, y0 - 22), 6, 5, stem)


@asset("food/vegetables/aubergine", "Aubergine")
def aubergine(p):
    skin, cal = "#3c1f4c", "#4f7a34"
    shadow(p, 128, 200)
    spine = [(60, 76), (90, 100), (130, 140), (170, 180), (196, 200)]
    d = smooth([(54, 70), (80, 66), (110, 96), (160, 126), (208, 156), (222, 196), (200, 222), (150, 214), (104, 176), (66, 120), (48, 90)])
    body(p, d, skin, (138, 150, 80, 60), dark=-.3, gloss=.65, gloss_at=(150, 150))
    with clipd(p, d):
        oval(p, 124, 130, 40, 7, "#ffffff", rot=38, line=False, opacity=.3)
    for a in (-40, 20, 80, 140, 200):                                 # the spiky green cap
        ang = math.radians(a)
        p.leaf((60, 82), (60 + 40 * math.cos(ang) + 14, 82 + 30 * math.sin(ang) + 10), 16, cal if a % 120 else shade(cal, -.15), bend=.1)
    oval(p, 58, 80, 18, 14, cal)
    p.limb((52, 72), (36, 46), 11, 9, cal)


@asset("food/vegetables/cucumber", "Cucumber", three_d="items/food/cucumber")
def cucumber(p):
    g, flesh = "#3c7a2c", "#d4e8a6"
    shadow(p, 128, 210)
    spine = arc_spine(26, 120, 224, 160, .05, n=10)
    ws = taper(10, 16, 26, 14, at=.5)
    d = sweep_d(spine, ws, ends=(False, False))
    body(p, d, g, (125, 140, 100, 26), dark=-.25, gloss=.3)
    stripes(p, d, [[(x, y - w * .3 + k) for (x, y), w in zip(spine, ws)] for k in (-10, 4)], shade(g, .3), 3, .7)
    with clipd(p, d):
        stamp(p, circle_d(1.6), grid_in((125, 140, 100, 26), 13, seed=61, jitter=.3), "#e6eed0")
    p.limb((224, 160), (234, 164), 6, 4, "#8a7a3a")
    for x in (84, 140, 196):                                          # slices in front
        oval(p, x, 206, 26, 18, g)
        oval(p, x, 206, 22, 15, flesh, line=False)
        oval(p, x, 206, 12, 8, shade(flesh, .2), line=False)
        for k in range(6):
            a = 2 * math.pi * k / 6
            oval(p, x + 7 * math.cos(a), 206 + 4.6 * math.sin(a), 2.2, 1.4, "#f4f4e4", rot=math.degrees(a), line=False)


@asset("food/vegetables/courgette", "Courgette")
def courgette(p):
    g, flower = "#2e6a2a", "#f4b81e"
    shadow(p, 128, 210)
    spine = arc_spine(40, 180, 196, 168, -.02, n=10)
    ws = taper(10, 12, 22, 20, at=.6)
    d = sweep_d(spine, ws, ends=(False, False))
    body(p, d, g, (118, 174, 80, 22), dark=-.25, gloss=.3)
    with clipd(p, d):
        r = random.Random(71)
        stamp(p, "M-3,0 a3,1.2 0 1 0 6,0 a3,1.2 0 1 0 -6,0Z", [(r.uniform(40, 200), 174 + r.uniform(-24, 24)) for i in range(60)], "#8ab86a", opacity=.8)
    pathd(p, smooth([(36, 174), (22, 166), (20, 186, 0), (36, 186)], t=.5), "#6a8a3a")            # the stem
    # the yellow flower still on its end
    fx, fy = 200, 168
    for a in (-60, -20, 20, 60):
        ang = math.radians(a)
        p.leaf((fx, fy), (fx + 38 * math.cos(ang), fy + 38 * math.sin(ang) - 8), 22, flower if a % 40 else shade(flower, -.12), bend=.08)
    # and a second courgette, lying in front
    spine2 = arc_spine(60, 212, 220, 200, .02, n=10)
    d2 = sweep_d(spine2, ws, ends=(False, False))
    body(p, d2, shade(g, .1), (140, 206, 80, 22), dark=-.25, gloss=.3)
    with clipd(p, d2):
        stamp(p, "M-3,0 a3,1.2 0 1 0 6,0 a3,1.2 0 1 0 -6,0Z", [(r.uniform(60, 220), 206 + r.uniform(-24, 24)) for i in range(50)], "#9ac47a", opacity=.8)
    oval(p, 220, 200, 6, 18, "#c8b46a")


@asset("food/vegetables/marrow", "Marrow", three_d="items/food/marrow")
def marrow(p):
    g, light = "#4e7e34", "#c8dc8a"
    shadow(p, 128, 230)
    cx, cy, rx, ry = 124, 168, 106, 48
    d = smooth([(cx - rx, cy + 4), (cx - rx + 20, cy - ry + 8), (cx, cy - ry), (cx + rx - 20, cy - ry + 4), (cx + rx, cy), (cx + rx - 20, cy + ry - 4),
                (cx, cy + ry), (cx - rx + 20, cy + ry - 6)])
    body(p, d, g, (cx, cy, rx, ry), dark=-.22, gloss=.25)
    lines = [[(cx - rx + 10, cy + k * .4), (cx - 40, cy + k * .9), (cx + 40, cy + k * .9), (cx + rx - 10, cy + k * .4)] for k in (-40, -20, 0, 20, 40)]
    stripes(p, d, lines, light, 7, .8)
    with clipd(p, d):
        oval(p, cx + 30, cy + 40, rx, 24, shade(g, -.2), line=False, opacity=.6)
    pathd(p, d, "none", line=outline(g))
    pathd(p, smooth([(cx + rx - 4, cy - 10), (cx + rx + 18, cy - 14), (cx + rx + 20, cy + 4, 0), (cx + rx - 2, cy + 8)], t=.5), "#8a8a4a")


@asset("food/vegetables/pumpkin", "Pumpkin", three_d="items/food/pumpkin")
def pumpkin(p):
    o = "#ec7a1e"
    shadow(p, 128, 230)
    cx, cy = 128, 154
    for dx, rx, k in [(-66, 44, -.2), (66, 44, -.2), (-38, 48, -.08), (38, 48, -.08), (0, 46, .05)]:
        d = ell(cx + dx, cy, rx, 70)
        pathd(p, d, shade(o, k))
        with clipd(p, d):
            oval(p, cx + dx + rx * .3, cy + 50, rx * .9, 30, shade(o, k - .12), line=False, opacity=.7)
    oval(p, cx - 8, cy - 40, 8, 14, WHITE, rot=-10, line=False, opacity=.35)
    pathd(p, smooth([(cx - 9, cy - 60), (cx - 8, cy - 84), (cx + 2, cy - 96), (cx + 14, cy - 92, 0), (cx + 8, cy - 80), (cx + 9, cy - 60)], t=.6), "#6a6a3a")
    p.stroke(smooth([(cx + 10, cy - 88), (cx + 30, cy - 96), (cx + 34, cy - 84), (cx + 26, cy - 80)], closed=False), "#5d8a3a", 3)
    p.leaf((cx + 6, cy - 70), (cx + 70, cy - 110), 34, LEAF, bend=-.06, vein=shade(LEAF, -.35))
