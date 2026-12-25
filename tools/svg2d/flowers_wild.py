"""flowers_wild.py -- 2D pictures of waterside, desert, carnivorous and other wild plants, as whole plants: plants/flowers/<id>
(umbellifers, grasses and reeds, succulents in the ground, water lilies on their water). Helpers in flowerlib.py."""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, rot_pts, poly, limb_d
from flowerlib import (curve, STEM, LEAF, DARK, GREY, WHITE, WOOD, arc, stem, blade, petal_d, many, ring, disc, head, bell, cupflower, umbel,
                       rosette, compound, Pot, ground, water, dotsin, heart, toothed, spike, ellipse_short, oval, stamp, circle_d, clipd,
                       palmate, frond, ruffle, spiky, slim, scallop_d, leaflets, heart_d)
from producelib import sweep_d as sweep_d_
from flowerlib import blade_d as blade_d_

G = GROUND


from flowerlib import title_of


def A(id_, title):
    reg = asset("plants/flowers/" + id_, title_of(id_), three_d="plants/flowers/" + id_)
    return lambda fn: reg(slim(fn))


def lines(p, d, col, w=3.2):
    """a stalk drawn as a line with its outline"""
    p.stroke(d, outline(col), w + 2.2); p.stroke(d, col, w)


# ---- umbellifers ----------------------------------------------------------------------------------------------------------
def threads(p, base, tip, n, w, col, seed=0, width=1.5, bow=.08):
    """thread-fine leaves (dill, fennel): a soft spray of thin curved lines off a gently bowed midrib, each forking once"""
    r = random.Random(seed)
    sp = arc(*base, *tip, bow, n + 2)
    mx_, my_ = sp[(n + 1) // 2]
    d = ["M%s,%s Q%s,%s %s,%s" % (f(base[0]), f(base[1]), f(2 * mx_ - (base[0] + tip[0]) / 2), f(2 * my_ - (base[1] + tip[1]) / 2), f(tip[0]), f(tip[1]))]
    for i in range(1, n + 1):
        x, y = sp[i]
        a, b = sp[i - 1], sp[i + 1]
        ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) or 1
        ux, uy = ux / L, uy / L; nx, ny = -uy, ux
        for side in (1, -1):
            ww = w * (1 - .5 * i / n) * r.uniform(.8, 1.15)
            ex, ey = x + (nx * side * .8 + ux * .6) * ww, y + (ny * side * .8 + uy * .6) * ww + ww * .25
            cx, cy = x + (nx * side * .7 + ux * .1) * ww * .6, y + (ny * side * .7 + uy * .1) * ww * .6 - ww * .15
            d.append("M%s,%s Q%s,%s %s,%s" % (f(x), f(y), f(cx), f(cy), f(ex), f(ey)))
            mx, my = (x + cx * 2 + ex) / 4, (y + cy * 2 + ey) / 4
            d.append("M%s,%s q%s,%s %s,%s" % (f(mx), f(my), f(ux * ww * .3), f(uy * ww * .3 - ww * .2), f(ux * ww * .45 + nx * side * ww * .1), f(uy * ww * .45 + ny * side * ww * .1)))
    p.stroke(" ".join(d), col, width)


@A("dill", "dill")
def dill(p):
    p.shadow(128, 110)
    g, y = "#7aa0a0", "#d8c020"
    # one slender glaucous blue-green stem, a few soft sprays of thread leaves, one great domed umbel
    lines(p, smooth([(126, G), (124, 160), (127, 92)], closed=False), g, 4)
    lines(p, smooth([(125, 176), (150, 140), (166, 120)], closed=False), g, 2.6)
    for b, t, s in [((125, 220), (70, 186), 0), ((125, 206), (186, 176), 1), ((125, 184), (76, 150), 2), ((124, 160), (90, 124), 3), ((126, 150), (170, 136), 4)]:
        threads(p, b, t, 6, 18, "#5a8a8a", s, 1.3, .12 if t[0] < 128 else -.12)
    umbel(p, (127, 100), 78, y, 15, g, 6, .5, 140)
    umbel(p, (166, 120), 22, y, 7, g, 4, .4)


@A("fennel", "fennel")
def fennel(p):
    p.shadow(128, 150)
    g, y = "#6ab040", "#e8c818"
    # several thick stalks out of the swollen bulb, airy bright-green thread foliage, flat yellow umbels
    stalks = [(104, 70), (150, 86), (128, 46), (84, 108), (172, 112)]
    for k, (x, top) in enumerate(stalks):
        lines(p, smooth([(124 + (x - 128) * .3, 200), (x + (x - 128) * .1, (200 + top) / 2), (x, top)], closed=False), "#6aa848", 5 if k < 3 else 3.6)
    for k, (x, top) in enumerate(stalks):
        for j, yy in enumerate((top + 64, top + 30)):
            xx = x + (124 + (x - 128) * .3 - x) * (yy - top) / (200 - top)
            for d in (-1, 1):
                if (j + k + (d > 0)) % 2: continue
                threads(p, (xx, yy), (xx + d * 44, yy - 30), 4, 17, "#4a9a30", k * 9 + j * 2 + d, 1.3, -.1 * d)
    for (x, top), r in zip(stalks, (34, 30, 40, 24, 24)):
        umbel(p, (x, top), r, y, 7, "#6aa848", 5.5, .3)
    # the swollen white bulb
    p.path(smooth([(98, G, 0), (90, 214), (100, 196), (116, 186), (128, 192), (140, 186), (156, 196), (166, 214), (158, G, 0)]), "#eaeed2")
    p.stroke("M112,228 Q106,210 116,190 M128,228 L128,194 M144,228 Q150,210 140,190", "#b8c898", 2)


@A("wildcarrot", "wildcarrot")
def wildcarrot(p):
    p.shadow(128, 140)
    g = "#6a9a4a"
    lines(p, smooth([(124, G), (128, 150), (118, 64)], closed=False), g, 4)
    lines(p, smooth([(127, 170), (160, 130), (184, 108)], closed=False), g, 3)
    for b, t in [((124, 214), (64, 186)), ((126, 204), (196, 186)), ((127, 160), (90, 138))]:
        leaflets(p, b, t, 6, 14, "#5a9a40", kind="point")
    # the lacy flat head: a dome of white umbellets, its one dark red floret in the middle
    umbel(p, (118, 76), 54, "#f6f4ec", 13, g, 6, .26, 170)
    p.circle(118, 76 - 54 * .41 - 4, 4.5, "#6a1a3a", width=1.6)
    p.stroke(" ".join("M118,84 l%s,%s" % (f(math.cos(a) * 18), f(math.sin(a) * 6 + 2)) for a in (0, .8, 2.4, 3.14)), g, 1.6)
    # a seed head curled into a bird's nest
    p.path(smooth([(170, 104), (172, 90), (184, 82), (198, 88), (200, 102), (186, 110)]), "#9a8a5a")
    p.stroke("M174,98 Q186,86 198,96 M176,104 Q188,92 196,104", "#5a4a2a", 1.6)


@A("hogweed", "hogweed")
def hogweed(p):
    p.shadow(128, 200)
    g = "#5a8a3a"
    for b, t, w in [((122, G - 2), (24, 196), 60), ((134, G - 2), (232, 198), 60), ((126, 200), (70, 150), 46)]:
        toothed(p, b, t, w, shade(g, -.08), n=4, depth=.42, lobed=True, vein="#a8c080")
    st = "#7a9a50"
    stem(p, arc(128, G, 126, 74, .02), 15, 10, st)
    stamp(p, circle_d(2.4), dotsin(127, 150, 5, 70, 22, 3), "#7a2a4a")
    lines(p, smooth([(127, 150), (160, 120), (190, 96)], closed=False), st, 5)
    umbel(p, (126, 74), 84, "#f4f2e6", 15, st, 8, .22, 172)
    umbel(p, (190, 98), 34, "#f4f2e6", 8, st, 5, .3, 160)
    p.leaf((126, 92), (100, 70), 14, "#8aa860")


# ---- grasses, rushes, horsetail ----------------------------------------------------------------------------------------------
@A("bulrush", "bulrush")
def bulrush(p):
    water(p, 196, "#6a9ab0")
    g = "#5a8a48"
    for t, b in [((54, 70), .06), ((84, 40), .02), ((196, 60), -.06), ((174, 34), -.02), ((112, 64), .03), ((226, 110), -.1), ((30, 120), .1)]:
        blade(p, (128 + (t[0] - 128) * .2, 214), t, 10, shade(g, -.1 if t[0] < 128 else 0), b)
    br = "#6a3a20"
    for x, top, s in [(104, 56, 1), (140, 40, 1.05), (160, 80, .9)]:
        lines(p, "M%s,214 L%s,%s" % (f(x), f(x + 2), f(top)), "#7a9a50", 4)
        p.path(smooth([(x - 9 * s, top + 22), (x - 8 * s, top + 70 * s, 0), (x + 12 * s, top + 70 * s, 0), (x + 13 * s, top + 22), (x + 2, top + 12)]), br)
        p.stroke("M%s,%s L%s,%s" % (f(x - 2), f(top + 24), f(x - 2), f(top + 64 * s)), shade(br, .2), 3)
        lines(p, "M%s,%s L%s,%s" % (f(x + 2), f(top + 12), f(x + 2), f(top - 24 * s)), "#a08a50", 2.4)


@A("reed", "reed")
def reed(p):
    water(p, 204, "#6a9ab0")
    g = "#6a9a58"
    tops = []
    for x, top, lean in [(70, 82, -6), (108, 60, 0), (146, 68, 6), (184, 90, 12)]:
        sp = curve([(x, 216), (x + lean * .3, 150), (x + lean, top)], 7)
        lines(p, smooth([sp[0], sp[3], sp[-1]], closed=False), "#a8a870", 3.4)
        # long tapering leaves leaving the stem at ~45 degrees, alternately, all flagging over one way (the wind)
        for k in (1, 2, 3, 4):
            xx, yy = sp[k]
            d = 1 if (k + x // 38) % 2 else -1
            pts = curve([(xx, yy), (xx + d * 22, yy - 24), (xx + d * 42, yy - 34), (xx + d * 58 + 8, yy - 24)], 7)
            p.path(sweep_d_(pts, [3.4, 4.4, 4.2, 3.6, 2.6, 1.4, 0], ends=(False, True)), shade(g, -.1 if d < 0 else 0), width=2.2)
        tops.append(sp[-1])
    # the plumes: loose, soft, many-branched panicles nodding over to one side; a scalloped feathery outline,
    # silvery-mauve at the edge, purplish-brown inside, fine branchlets radiating from the axis
    rr = random.Random(5)
    for px, py in tops:
        spine = curve([(px, py + 4), (px + 4, py - 16), (px + 16, py - 32), (px + 32, py - 30), (px + 42, py - 14)], 9)
        ws = [w * rr.uniform(.9, 1.1) for w in (2, 7, 11, 14, 15, 14, 11, 7, 2)]
        left, right = [], []
        for i in range(9):
            x, y = spine[i]
            a, b = spine[max(0, i - 1)], spine[min(8, i + 1)]
            ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) or 1
            nx, ny = -uy / L, ux / L
            left.append((x + nx * ws[i], y + ny * ws[i])); right.append((x - nx * ws[i], y - ny * ws[i]))
        ring_ = left + right[::-1]
        cx = sum(q[0] for q in ring_) / len(ring_); cy = sum(q[1] for q in ring_) / len(ring_)
        pts = []
        for i in range(len(ring_)):       # two small lobes on each edge
            a, b = ring_[i], ring_[(i + 1) % len(ring_)]
            pts += [a, ((a[0] * 2 + b[0]) / 3, (a[1] * 2 + b[1]) / 3), ((a[0] + b[0] * 2) / 3, (a[1] + b[1] * 2) / 3)]
        dd = "M%s,%s" % (f(pts[0][0]), f(pts[0][1]))
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            ox, oy = mx - cx, my - cy; ol = math.hypot(ox, oy) or 1
            dd += " Q%s,%s %s,%s" % (f(mx + ox / ol * 2.6), f(my + oy / ol * 2.6), f(b[0]), f(b[1]))
        p.path(dd + " Z", "#c4b0bc", line="#5a4450", width=2)
        p.path(sweep_d_(spine, [w * .55 for w in ws], ends=(False, True)), "#94707e", line=False)
        br = []
        for i in range(1, 8):
            x, y = spine[i]
            a, b = spine[i - 1], spine[i + 1]
            ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) or 1
            ux, uy = ux / L, uy / L; nx, ny = -uy, ux
            for side in (1, -1):
                for k in (.6, 1):
                    br.append("M%s,%s l%s,%s" % (f(x), f(y), f(nx * side * ws[i] * .85 * k + ux * ws[i] * .5 * k), f(ny * side * ws[i] * .85 * k + uy * ws[i] * .5 * k)))
        p.stroke(" ".join(br), "#6a4a58", 1)
        p.stroke(smooth(spine, closed=False), "#5a4448", 1.6)


@A("sugarcane", "sugarcane")
def sugarcane(p):
    p.shadow(128, 150)
    cane, lf = "#c8b048", "#5a9a3a"
    for x, top, tilt in [(92, 74, -8), (124, 52, 0), (158, 66, 8), (140, 96, 4), (108, 92, -4)]:
        segs = 6
        for k in range(segs):
            y0 = G - (G - top) * k / segs
            y1 = G - (G - top) * (k + 1) / segs
            x0, x1 = x + tilt * k / segs, x + tilt * (k + 1) / segs
            c = cane if (x + k) % 3 else shade(cane, -.1)
            p.path("M%s,%s L%s,%s L%s,%s L%s,%s Z" % (f(x0 - 6), f(y0), f(x1 - 6), f(y1 + 2), f(x1 + 6), f(y1 + 2), f(x0 + 6), f(y0)), c, width=2.4)
            p.path("M%s,%s L%s,%s L%s,%s L%s,%s Z" % (f(x1 - 7), f(y1 + 2), f(x1 - 7), f(y1 - 2), f(x1 + 7), f(y1 - 2), f(x1 + 7), f(y1 + 2)), "#8a6a3a", width=2)
        for d, L in ((-1, 86), (1, 80), (-1, 60), (1, 50)):
            tx = x + tilt + d * L * .8
            blade(p, (x + tilt, top), (tx, top - 40 + (86 - L) * .5 + 40), 10, shade(lf, -.1 if d < 0 else 0), -d * .22)
        blade(p, (x + tilt, top), (x + tilt + 4, top - 50), 9, lf, .02)


@A("equisetum", "equisetum")
def equisetum(p):
    p.shadow(128, 150)
    g = "#5a9a3a"
    for x, top, s in [(96, 52, .9), (138, 34, 1), (176, 72, .85)]:
        lines(p, "M%s,%s L%s,%s" % (f(x), f(G), f(x), f(top)), g, 6)
        n = 7
        for k in range(1, n):
            y = G - (G - top) * k / n
            w = 46 * s * (1 - k / n * .7)
            br = " ".join("M%s,%s q%s,%s %s,%s" % (f(x), f(y), f(d * w * .5), f(-2), f(d * w), f(-w * .55)) for d in (-1, -.55, .55, 1))
            p.stroke(br, outline(g), 3); p.stroke(br, shade(g, .1), 1.4)
            p.path("M%s,%s L%s,%s L%s,%s L%s,%s Z" % (f(x - 4), f(y + 3), f(x + 4), f(y + 3), f(x + 4), f(y - 2), f(x - 4), f(y - 2)), "#3a3a2a", line=False)
        p.path(petal_d((x, top + 4), (x, top - 10), 6, "point"), g, width=2)
    # a fertile brown shoot with its cone
    x = 62
    lines(p, "M%s,%s L%s,%s" % (f(x), f(G), f(x), f(150)), "#c8a888", 6)
    for y in (206, 180, 158):
        p.path("M%s,%s L%s,%s L%s,%s L%s,%s Z" % (f(x - 5), f(y + 4), f(x + 5), f(y + 4), f(x + 4), f(y - 3), f(x - 4), f(y - 3)), "#6a4a2a", line=False)
    oval(p, x, 136, 8, 18, "#8a6a40")
    p.stroke("M%s,124 l14,0 M%s,132 l16,0 M%s,140 l16,0 M%s,148 l14,0" % (f(x - 7), f(x - 8), f(x - 8), f(x - 7)), "#5a3a1a", 1.4)


# ---- succulents and cacti in the ground --------------------------------------------------------------------------------------
@A("agave", "agave")
def agave(p):
    p.shadow(128, 230)
    blue = "#86a8a4"
    leaves = [(-84, 110, 1.15), (84, 112, 1.15), (-64, 108, 1.2), (64, 108, 1.2), (-42, 116, 1.2), (44, 114, 1.2), (-20, 120, 1.15), (22, 122, 1.15), (0, 140, 1.1)]
    order = sorted(leaves, key=lambda q: -abs(q[0]))
    for ang, L, wk in order:
        a = math.radians(ang - 90)
        tip = (128 + L * math.cos(a), G - 6 + L * math.sin(a) * .95)
        c = shade(blue, -.16) if abs(ang) > 55 else (blue if abs(ang) > 15 else shade(blue, .1))
        d = petal_d((128, G - 6), tip, 34 * wk, "point")
        p.path(d, c, line=outline(blue))
        # teeth along both edges and the dark terminal spine
        nx, ny = -math.sin(a), math.cos(a)
        pts = []
        for j in range(2, 8):
            s = j / 8.6
            hw = 34 * wk * .48 * (1 - s) ** .7
            for side in (1, -1):
                pts.append((128 + L * s * math.cos(a) + nx * side * hw, G - 6 + L * s * math.sin(a) * .95 + ny * side * hw))
        stamp(p, "M-2,1 L0,-3 L2,1Z", pts, "#4a3424")
        p.limb(tip, (tip[0] + math.cos(a) * 9, tip[1] + math.sin(a) * 9), 3, 1, "#4a3424", line=False)
        p.stroke("M%s,%s L%s,%s" % (f(128 + L * .15 * math.cos(a)), f(G - 6 + L * .15 * math.sin(a)), f(128 + L * .8 * math.cos(a)), f(G - 6 + L * .8 * math.sin(a) * .95)), shade(c, .15), 2)


@A("aloe", "aloe")
def aloe(p):
    p.shadow(128, 190)
    g = "#7a9a68"
    # the flower spike of hanging yellow tubes
    lines(p, smooth([(130, 200), (134, 120), (138, 38)], closed=False), "#8a9a60", 4)
    for k in range(9):
        y = 46 + k * 9
        for d in (-1, 1):
            if k < 2 and d > 0: continue
            p.path(petal_d((137 + d * 2, y), (137 + d * 12, y + 22 - k * .8), 7, "round"), "#f0c030" if k > 2 else "#e89a28", width=2)
    leaves = [(-70, 96, 1), (70, 98, 1), (-50, 108, 1), (52, 108, 1), (-28, 118, 1.05), (30, 116, 1.05), (-8, 104, 1), (12, 110, 1)]
    for ang, L, wk in sorted(leaves, key=lambda q: -abs(q[0])):
        a = math.radians(ang - 90)
        tip = (128 + L * math.cos(a) * 1.1, G - 6 + L * math.sin(a))
        c = shade(g, -.14) if abs(ang) > 45 else g
        p.path(petal_d((128, G - 6), tip, 30 * wk, "point"), c, line=outline(g))
        pts = [(128 + L * s * math.cos(a) * 1.1 + r_ * math.sin(a), G - 6 + L * s * math.sin(a) - r_ * math.cos(a)) for s, r_ in ((.3, 4), (.42, -5), (.55, 3), (.68, -2), (.4, 1))]
        stamp(p, ellipse_short(0, 0, 2.2, 1.4), pts, "#dde8d0")
        nx, ny = -math.sin(a), math.cos(a)
        teeth = [(128 + L * s * math.cos(a) * 1.1 + nx * sd * 30 * wk * .48 * (1 - s) ** .7, G - 6 + L * s * math.sin(a) + ny * sd * 30 * wk * .48 * (1 - s) ** .7) for s in (.25, .4, .55, .7) for sd in (1, -1)]
        stamp(p, circle_d(1.3), teeth, "#e8e0b8")


@A("barrel", "barrel")
def barrel(p):
    ground(p, 128, 220, "#d8c090", 12)
    g = "#4a8a3a"
    body = smooth([(128, 62), (176, 72), (208, 118), (206, 176), (182, 214), (128, 224), (74, 214), (50, 176), (48, 118), (80, 72)])
    p.path(body, g)
    ribs = []
    with clipd(p, body):
        p.path(smooth([(140, 56), (218, 96), (218, 232), (150, 232), (176, 180), (182, 120)]), shade(g, -.15), line=False)
        for i in range(11):
            u = -1 + 2 * i / 10
            ribs.append([(128 + 84 * u * math.sin(math.pi * s) * .98, 62 + 162 * s) for s in (j / 8 for j in range(9))])
        p.stroke(" ".join(smooth(r_[::2], closed=False) for r_ in ribs), shade(g, -.35), 2.4)
    # golden spine clusters along the ribs' crests, staggered rib to rib
    pts = []
    for k in range(10):
        a, b = ribs[k], ribs[k + 1]
        for j in range(1, 8):
            s = (j + (.5 if k % 2 else 0)) / 8.5
            pts.append(((a[j][0] + b[j][0]) / 2, 62 + 162 * s))
    star = "M-8,-3 L0,0 L8,-3 M-6,5 L0,0 L6,5 M0,0 L0,-8"
    stamp(p, star, pts, "none", line="#8a6a10", width=3.4)
    stamp(p, star, pts, "none", line="#f6d040", width=1.8)
    p.path(scallop_d(128, 68, 30, 9, 14, 1.3), "#ece0a0", width=2)
    for x in (110, 128, 146):
        many(p, ring(x, 62, 8, 2, 12, 5, .5, -90, "point"), "#f6d02a", width=1.8)
        p.circle(x, 60, 2.5, "#c89818", line=False)


# ---- water plants -------------------------------------------------------------------------------------------------------------
def pad(p, cx, cy, r, col, notch=True, sq=.32, rot=0, vein=True):
    """a floating round leaf in perspective, slit to its middle"""
    a0 = math.radians(rot)
    pts = [(cx, cy, 0)]
    for i in range(1, 22):
        t = a0 + .25 + (2 * math.pi - .5) * i / 22
        pts.append((cx + r * math.cos(t), cy + r * sq * math.sin(t)))
    d = p.shape(pts if notch else pts[1:], col, width=2.6)
    if vein:
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(cx), f(cy), f(cx + r * .8 * math.cos(a0 + t)), f(cy + r * .8 * sq * math.sin(a0 + t))) for t in (1, 2, 3, 4, 5)), shade(col, -.2), 1.4)
    return d


@A("waterlily", "waterlily")
def waterlily(p):
    water(p, 150, "#4a8ab0")
    g = "#4a8a3a"
    pad(p, 70, 196, 46, shade(g, -.06), rot=10)
    pad(p, 186, 204, 50, g, rot=200)
    pad(p, 178, 166, 30, shade(g, .06), rot=90)
    cx, cy = 116, 178
    oval(p, cx, cy + 6, 44, 9, "#3a6a9a", line=False, opacity=.5)
    many(p, ring(cx, cy, 10, 6, 52, 16, .42, 0, "point"), "#e8e4d8")
    many(p, ring(cx, cy - 6, 9, 4, 40, 15, .42, 18, "point", only="back"), "#f4f2ea")
    many(p, [petal_d((cx + u * 4, cy - 2), (cx + u * 26, cy - 40 + abs(u) * 8), 16, "point") for u in (-1, -.4, .4, 1)], "#fbfaf4")
    oval(p, cx, cy - 10, 10, 6, "#f2c020", width=2)
    many(p, [petal_d((cx + u * 3, cy + 4), (cx + u * 16, cy - 28), 15, "point") for u in (-1, 1)] + [petal_d((cx, cy + 6), (cx, cy - 30), 16, "point")], "#ffffff")


@A("lotus", "lotus")
def lotus(p):
    water(p, 186, "#5a9ab0")
    g = "#6a9a8a"
    pad(p, 58, 210, 40, shade(g, -.1), notch=False, rot=0)
    # leaves held high on stalks: great round shallow bowls, seen a little from above, veined from the middle
    for x, y, r, h in [(194, 120, 46, 206), (68, 146, 40, 212)]:
        lines(p, "M%s,%s L%s,%s" % (f(x), f(h), f(x), f(y + 6)), "#7a9a60", 4)
        p.path(scallop_d(x, y, r, r * .36, 16, 1.6), shade(g, -.15))
        oval(p, x, y - 2, r * .9, r * .28, shade(g, .12), line=False)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(x), f(y), f(x + r * .86 * math.cos(t)), f(y - 2 + r * .26 * math.sin(t))) for t in (k * math.pi / 5 for k in range(10))), shade(g, -.1), 1.4)
        oval(p, x, y, 4, 2, shade(g, -.3), line=False)
    pink = "#f0a0c0"
    cx, cy = 128, 92
    lines(p, "M%s,%s L%s,%s" % (f(cx), f(206), f(cx), f(cy + 20)), "#7a9a60", 4.5)
    many(p, [petal_d((cx, cy + 22), (cx + u * 46, cy - 18 + abs(u) * 6), 30) for u in (-1, 1)], shade(pink, -.12))
    many(p, [petal_d((cx, cy + 24), (cx + u * 30, cy - 40), 30) for u in (-1, 1)], shade(pink, -.04))
    p.path(smooth([(cx - 16, cy - 12), (cx - 16, cy - 2), (cx, cy + 2), (cx + 16, cy - 2), (cx + 16, cy - 12)], t=.6), "#e8d050", width=2.2)
    oval(p, cx, cy - 12, 16, 4, "#c8c060", line=outline("#e8d050"), width=2)
    stamp(p, circle_d(1.6), [(cx - 9, cy - 12), (cx - 3, cy - 13), (cx + 3, cy - 13), (cx + 9, cy - 12), (cx, cy - 10)], "#6a7a30")
    many(p, [petal_d((cx + u * 4, cy + 26), (cx + u * 22, cy - 26), 30) for u in (-1, 1)] + [petal_d((cx, cy + 28), (cx, cy - 22), 30)], pink)
    p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy + 22), f(cx), f(cy - 14)), shade(pink, .35), 1.8)
    # a bud
    lines(p, "M%s,%s L%s,%s" % (f(160), f(206), f(166), f(150)), "#7a9a60", 3.5)
    p.path(petal_d((166, 156), (168, 118), 20), shade(pink, -.06), width=2.4)


@A("victoria", "victoria")
def victoria(p):
    water(p, 136, "#3a7a90", w=250)
    for cx, cy, r in [(78, 172, 66), (186, 206, 56)]:
        rim = 9 * r / 60
        ry = r * .3
        oval(p, cx, cy, r, ry, "#4a8a3a", line=outline("#4a8a3a"))
        p.path(smooth([(cx - r, cy, 0), (cx - r, cy - rim), (cx, cy - ry - rim * .3), (cx + r, cy - rim), (cx + r, cy, 0), (cx, cy + ry)], t=.9), "#b8403a")
        oval(p, cx, cy - rim * .6, r - 4, ry - 3, "#5a9a3a", line=outline("#4a8a3a"), width=2.2)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(cx), f(cy - rim * .6), f(cx + (r - 8) * math.cos(t)), f(cy - rim * .6 + (ry - 6) * math.sin(t))) for t in (k * math.pi / 6 for k in range(12))), "#3a7a30", 1.4)
    cx, cy = 176, 160
    many(p, ring(cx, cy, 16, 6, 42, 13, .42, 0, "round"), "#f4eee8")
    many(p, ring(cx, cy - 8, 12, 3, 28, 13, .45, 12, "round"), "#f2c8d0")
    many(p, [petal_d((cx + u * 4, cy - 2), (cx + u * 14, cy - 26), 13) for u in (-1, 0, 1)], "#e88aa0")
    oval(p, cx, cy + 6, 18, 5, "#6a3a2a", width=2)


# ---- carnivorous plants ---------------------------------------------------------------------------------------------------------
@A("flytrap", "flytrap")
def flytrap(p):
    ground(p, 128, 210, "#6a7a3a", 12)
    g = "#6aa040"
    # the white flower on its tall stalk
    lines(p, smooth([(128, 214), (132, 120), (138, 48)], closed=False), "#7aa050", 3)
    for x, y in ((138, 46), (128, 60), (148, 62)):
        many(p, ring(x, y, 5, 2, 10, 9, .8, -90), "#fbfaf2", line="#8a8a7a", width=1.6)
        p.circle(x, y, 2.4, "#d8d060", line=False)

    def trap(base, ang, L, s):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        nx, ny = -uy, ux
        mid = (base[0] + ux * L, base[1] + uy * L)
        p.path(petal_d(base, mid, 16 * s, "round"), g, width=2.4)                         # the winged stalk
        # two jaws open like a book, red inside, a fringe of long teeth
        for side, c in ((-1, shade(g, -.08)), (1, g)):
            jaw = [(mid[0], mid[1]), (mid[0] + ux * 26 * s + nx * side * 4, mid[1] + uy * 26 * s + ny * side * 4)]
            tip = (mid[0] + ux * 30 * s + nx * side * 18 * s, mid[1] + uy * 30 * s + ny * side * 18 * s - 8 * s)
            d = smooth([(mid[0], mid[1], 0), (mid[0] + nx * side * 16 * s, mid[1] + ny * side * 16 * s - 10 * s), tip, (mid[0] + ux * 28 * s, mid[1] + uy * 28 * s, 0)], t=.8)
            p.path(d, c, width=2.2)
            with clipd(p, d):
                p.path(smooth([(mid[0] + ux * 4, mid[1] + uy * 4), (mid[0] + nx * side * 14 * s + ux * 6, mid[1] + ny * side * 14 * s - 7 * s), (tip[0] - ux * 4, tip[1] + 3), (mid[0] + ux * 26 * s, mid[1] + uy * 26 * s)]), "#c8283a", line=False)
            # cilia along the outer edge
            e0 = (mid[0] + nx * side * 16 * s, mid[1] + ny * side * 16 * s - 10 * s)
            cil = []
            for j in range(7):
                t = j / 6
                ex = e0[0] + (tip[0] - e0[0]) * t
                ey = e0[1] + (tip[1] - e0[1]) * t
                cil.append("M%s,%s l%s,%s" % (f(ex), f(ey), f(nx * side * 8 * s - ux * 2), f(ny * side * 8 * s - 6 * s)))
            p.stroke(" ".join(cil), "#4a7a2a", 1.6)
    for base, ang, L, s in [((128, 216), 200, 40, 1), ((128, 216), -20, 42, 1.05), ((126, 214), 240, 34, .95), ((130, 214), -60, 36, .95), ((128, 218), 160, 46, .9), ((128, 218), 20, 48, .9)]:
        trap(base, ang, L, s)


@A("sarracenia", "sarracenia")
def sarracenia(p):
    ground(p, 128, 180, "#6a7a3a", 10)
    yg, red = "#c8d050", "#b8302a"
    # the nodding flower on its own stalk
    lines(p, smooth([(150, 220), (178, 150), (186, 120), (194, 116)], closed=False), "#8a9a50", 3.2)
    p.path(scallop_d(198, 132, 16, 8, 5, 1.4), "#c8283a")
    many(p, [petal_d((198, 126), (198 + u * 12, 146), 9) for u in (-1, 0, 1)], "#a81a2a")
    for x, top, s, ht in [(86, 36, 1, 0), (116, 22, 1.05, 1), (146, 44, .95, 0), (66, 80, .8, 1), (170, 74, .8, 1)]:
        h = G - 10 - top
        tube = smooth([(x - 4 * s, G - 10, 0), (x - 7 * s, G - 10 - h * .5), (x - 14 * s, top + 18), (x - 16 * s, top + 10), (x + 14 * s, top + 4), (x + 12 * s, top + 22), (x + 5 * s, G - 10 - h * .5), (x + 3 * s, G - 10, 0)], t=.8)
        c = yg if ht else mix(yg, red, .3)
        p.path(tube, c)
        with clipd(p, tube):
            p.stroke(" ".join("M%s,%s Q%s,%s %s,%s" % (f(x), f(G - 10), f(x + u * 6 * s), f(top + h * .5), f(x + u * 14 * s), f(top + 6)) for u in (-1, -.5, 0, .5, 1)), red, 1.6)
            p.path(smooth([(x - 16, top + 20), (x, top + 34), (x + 16, top + 20), (x + 16, top - 4), (x - 16, top - 4)]), red, line=False, opacity=.55)
        p.path(tube, "none", line=outline(c))
        # the hood over the mouth
        hood = smooth([(x - 16 * s, top + 10), (x - 12 * s, top - 6), (x + 4 * s, top - 14), (x + 18 * s, top - 6), (x + 14 * s, top + 6)])
        p.path(hood, mix(yg, red, .45), width=2.6)
        p.stroke(" ".join("M%s,%s L%s,%s" % (f(x + u * 10 * s), f(top + 6), f(x + u * 4 * s + 2), f(top - 10)) for u in (-1, 0, 1)), red, 1.4)
        oval(p, x - 1, top + 12, 13 * s, 4 * s, "#5a2a1a", line=False)


# ---- odd plants ----------------------------------------------------------------------------------------------------------------
@A("ghostpipe", "ghostpipe")
def ghostpipe(p):
    ground(p, 128, 190, "#5a4632", 12)
    stamp(p, petal_d((-6, 0), (6, 0), 6), [(70, 226), (96, 222), (170, 224), (190, 228), (140, 226)], "#a8743a", line=outline("#a8743a"), width=1.2)
    wh, ln = "#f4f2ee", "#6e6a66"
    for x, top, s, d in [(84, 96, .95, -1), (108, 66, 1.05, -1), (134, 50, 1.1, 1), (158, 74, 1, 1), (180, 104, .9, 1)]:
        sp = curve([(x, G - 8), (x + d * 2, top + 50), (x + d * 6, top + 14), (x + d * 16 * s, top + 4)], 8)
        stem(p, sp, 12 * s, 8 * s, wh, line=ln)
        for k in range(3):
            y = G - 30 - k * (G - top - 60) / 3
            p.path(petal_d((x, y), (x + (k % 2 * 2 - 1) * 9 * s, y - 12), 7 * s, "point"), "#ebe7e0", line=ln, width=1.6)
        fx, fy = x + d * 16 * s, top + 4
        bell(p, (fx, fy), 38 * s, 26 * s, wh, ang=90 + d * 22, lobes=3, flare=.12, line=ln)
        a = math.radians(90 + d * 22)
        ex, ey = fx + 36 * s * math.cos(a), fy + 36 * s * math.sin(a)
        oval(p, ex, ey, 9 * s, 3 * s, "#d8d4cc", rot=d * 22, line=False)


@A("rafflesia", "rafflesia")
def rafflesia(p):
    ground(p, 128, 236, "#5a4a30", 12)
    lines(p, "M10,224 Q40,206 70,214 Q90,220 100,212", "#6a4a2a", 6)
    red = "#a8382a"
    cx, cy = 128, 160
    lobes = []
    for i in range(5):
        a = math.radians(-90 + 72 * i + 36)
        lobes.append(petal_d((cx + 10 * math.cos(a), cy + 6 * math.sin(a)), (cx + 100 * math.cos(a), cy + 54 * math.sin(a)), 90, "round"))
    back = [d for i, d in enumerate(lobes) if math.sin(math.radians(-90 + 72 * i + 36)) < 0]
    front = [d for i, d in enumerate(lobes) if math.sin(math.radians(-90 + 72 * i + 36)) >= 0]
    many(p, back, shade(red, -.12), width=3)
    many(p, front, red, width=3)
    warts = []
    rr = random.Random(5)
    for i in range(5):
        a = -90 + 72 * i + 36
        for k in range(9):
            t = math.radians(a + rr.uniform(-22, 22))
            r_ = rr.uniform(46, 90)
            warts.append((cx + r_ * math.cos(t), cy + r_ * .54 * math.sin(t)))
    stamp(p, ellipse_short(0, 0, 4, 2.6), warts, "#f0e2d0", line="#7a3a2a", width=1)
    # the central tub: its rim, the dark opening with the disc's spikes
    p.path(smooth([(cx - 44, cy - 6), (cx - 42, cy + 18), (cx, cy + 30), (cx + 42, cy + 18), (cx + 44, cy - 6)], t=.8), shade(red, -.06), width=3)
    oval(p, cx, cy - 6, 44, 18, "#c85a40", line=outline(red))
    oval(p, cx, cy - 6, 30, 11, "#3a1a14", line=False)
    stamp(p, ellipse_short(0, 0, 2, 2), [(cx + 22 * math.cos(t), cy - 6 + 8 * math.sin(t)) for t in (k * .6 for k in range(11))], "#e0c8b0")
    stamp(p, circle_d(2.4), dotsin(cx, cy - 12, 36, 4, 9, 2), "#e8d8c8")


@A("acanthus", "acanthus")
def acanthus(p):
    p.shadow(128, 220)
    lf = "#2f6a34"
    for x, top in [(96, 28), (162, 50)]:
        lines(p, "M%s,%s L%s,%s" % (f(x), f(G - 20), f(x), f(top)), "#6a7a4a", 5)
        n = 8
        for k in range(n):
            y = G - 76 - k * (G - 76 - top) / n
            s = 1.5 - k * .1
            for d in (-1, 1):
                b = (x + d * 2, y)
                p.path(petal_d(b, (x + d * 14 * s, y + 10 * s), 9 * s, "round"), "#f2eee4", line="#8a8070", width=1.6)      # the white lip
                p.path(petal_d(b, (x + d * 14 * s, y - 10 * s), 12 * s, "point"), "#8a5a8a", width=2)                    # the purple hood
            p.leaf((x, y + 2), (x + (1 if k % 2 else -1) * 10 * s, y + 12), 6 * s, "#6a8a4a")
    for ang, L in [(-84, 106), (84, 108), (-60, 96), (60, 98), (-34, 80), (36, 84)]:
        a = math.radians(ang - 90)
        tip = (128 + L * math.cos(a), G - 4 + L * .7 * math.sin(a))
        toothed(p, (128, G - 4), tip, 46, shade(lf, -.1 if abs(ang) > 70 else 0), n=5, depth=.42, lobed=True, vein="#6a9a5a")


@A("calla", "calla")
def calla(p):
    p.shadow(128, 160)
    g = "#3f8a3a"
    for b, t, w in [((118, 160), (44, 110), 50), ((136, 150), (206, 104), 52), ((126, 170), (112, 130), 40)]:
        lines(p, "M%s,%s L%s,%s" % (f(128), f(G), f(b[0]), f(b[1])), "#5a9a4a", 4)
        # an arrow-shaped leaf
        (bx, by), (tx, ty) = b, t
        L = math.hypot(tx - bx, ty - by); ux, uy = (tx - bx) / L, (ty - by) / L; nx, ny = -uy, ux
        q = lambda s, o: (bx + ux * L * s + nx * o, by + uy * L * s + ny * o)
        p.shape([(bx, by, 0), q(-.18, w * .45), q(.05, w * .52), q(.45, w * .42), (tx, ty, 0), q(.45, -w * .42), q(.05, -w * .52), q(-.18, -w * .45)], shade(g, -.08 if tx < 128 else 0), t=.9)
        p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), *map(f, q(.85, 0))), shade(g, -.3), 1.8)
    wh = "#fbfaf4"
    for x, y, s, d in [(108, 62, 1, -1), (160, 74, .9, 1)]:
        lines(p, smooth([(128, G), (x - d * 4, y + 80), (x, y + 44)], closed=False), "#5a9a4a", 5)
        # the spathe: a funnel flaring into a pointed lip, the yellow spadix standing in it
        p.path(smooth([(x - 6 * s, y + 46), (x - 22 * s, y + 6), (x - 26 * s, y - 16), (x - 4 * s, y - 30), (x + 26 * s, y - 40 * s, 0), (x + 20 * s, y - 12), (x + 10 * s, y + 10), (x + 6 * s, y + 46)]), wh, line="#7a7a6a")
        p.path(smooth([(x - 18 * s, y - 6), (x - 16 * s, y - 20), (x - 2 * s, y - 24), (x + 16 * s, y - 28 * s), (x + 10 * s, y - 10), (x - 4 * s, y + 4)]), "#e8ecdc", line=False)
        p.limb((x, y + 10), (x - 2 * s, y - 20), 8 * s, 6 * s, "#f2c020")
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(x - 6 * s), f(y + 44), f(x - 10 * s), f(y + 20), f(x - 14 * s), f(y)), "#d8dcc8", 2)


@A("erica", "erica")
def erica(p):
    p.shadow(128, 220)
    g, wood, pink = "#3e6a3a", "#6a4a32", "#c860a0"
    rr = random.Random(11)
    # a ragged cushion of upright woody twigs, each clothed in tiny needles, crowded with little bells near its tip
    twigs = []
    for i in range(22):
        u = -1 + 2 * i / 21 + rr.uniform(-.03, .03)
        x0 = 128 + u * 70
        h = (1 - abs(u) ** 1.8) * 100 + 40 + rr.uniform(-14, 14)
        top = (x0 + u * 40 + rr.uniform(-6, 6), 226 - h)
        twigs.append(((x0, 228), top))
    twigs.sort(key=lambda t: -t[1][1])
    needles, bells_a, bells_b = [], [], []
    for (x0, y0), (x1, y1) in twigs:
        p.stroke("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1)), wood, 2.4)
        n = int((y0 - y1) / 6.5)
        for j in range(1, n):
            t = j / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if t > .62:
                (bells_a if j % 2 else bells_b).append((x + (3 if j % 2 else -3), y + 2))
            else:
                needles.append("M%d,%d l4,3 l4,-3" % (round(x) - 4, round(y) - 3))
    p.stroke(" ".join(needles), "#22421f", 3.4)
    p.stroke(" ".join(needles), "#5a8a4a", 1.6)
    bell_d = "M-2,-2 C-3,1 -3,3 -2.5,3.5 L-1,3 L0,4 L1,3 L2.5,3.5 C3,3 3,1 2,-2 Z"
    stamp(p, bell_d, bells_b, shade(pink, -.15), line=outline(pink), width=1.2)
    stamp(p, bell_d, bells_a, pink, line=outline(pink), width=1.2)


@A("heliconia", "heliconia")
def heliconia(p):
    p.shadow(128, 180)
    g = "#3f8a3a"
    for b, t, w in [((110, 150), (24, 40), 44), ((146, 140), (232, 50), 46), ((122, 130), (96, 18), 38)]:
        lines(p, "M%s,%s L%s,%s" % (f(126), f(G), f(b[0]), f(b[1])), "#5a8a3a", 5)
        p.path(petal_d(b, t, w, "point"), shade(g, -.06 if t[0] < 128 else 0))
        p.stroke("M%s,%s L%s,%s" % (*map(f, b), *map(f, t)), "#8ab870", 1.8)
    # the upright inflorescence: boat-shaped bracts set alternately on a zig-zag rachis that bends at each bract,
    # red with yellow lips and green keels
    x0 = 150
    lines(p, smooth([(132, G), (144, 196), (x0, 184)], closed=False), "#5a8a3a", 6)
    nodes = [(x0 + (6 if k % 2 else -6), 184 - k * 26) for k in range(6)]
    nodes[-1] = (nodes[-2][0] + 2, nodes[-2][1] - 18)
    lines(p, poly(nodes, closed=False), "#e0b838", 4.4)
    for k in range(5):
        bx, y = nodes[k]
        d = 1 if k % 2 else -1
        s = 1 - k * .1
        br = smooth([(bx, y + 4), (bx + d * 50 * s, y - 16 * s, 0), (bx + d * 36 * s, y + 8), (bx + d * 10, y + 14)], t=.8)
        p.path(br, "#d8282a")
        with clipd(p, br):
            p.path(smooth([(bx + d * 8, y - 6), (bx + d * 56 * s, y - 24 * s), (bx + d * 56 * s, y - 10 * s), (bx + d * 12, y + 2)]), "#f2c020", line=False)
            p.path(smooth([(bx, y + 18), (bx + d * 40 * s, y + 10), (bx + d * 40 * s, y + 20)]), "#5a9a3a", line=False)
        p.path(br, "none", line=outline("#d8282a"))
    oval(p, *nodes[-1], 4, 7, "#e0b838", width=2)


@A("hosta", "hosta")
def hosta(p):
    p.shadow(128, 236)
    lf, cream = "#4a7a6a", "#ece6b8"
    # the lavender bell scape over the mound
    lines(p, smooth([(132, 190), (136, 100), (142, 36)], closed=False), "#6a8a5a", 4)
    for k in range(7):
        y = 42 + k * 10
        bell(p, (141 - k * .7, y), 20 - k * .5, 12, "#b8a0d8" if k % 2 else "#a890d0", ang=55 + (k % 2) * 70, lobes=3, flare=.2)
    # heart-shaped leaves on long arching petioles, back ones upright, front ones drooping out over the ground
    rr = random.Random(2)
    leaves = [(-36, 92, 0), (34, 94, 0), (-8, 98, 0), (-64, 96, 14), (62, 98, 14), (-86, 92, 34), (86, 94, 34), (-22, 70, 22), (22, 72, 22), (-52, 72, 38), (50, 74, 38), (0, 56, 36)]
    for ang, L, droop in leaves:
        a = math.radians(ang - 90)
        base = (128 + L * .5 * math.cos(a), 222 + L * .55 * math.sin(a) * (1.25 if not droop else .7))
        tip = (base[0] + L * .62 * math.cos(a), base[1] + L * .62 * math.sin(a) + droop * .9)
        mid = (128 + (base[0] - 128) * .4, 222 + (base[1] - 222) * .7)
        p.stroke(smooth([(128, 224), mid, base], closed=False), outline("#7a9a6a"), 6)
        p.stroke(smooth([(128, 224), mid, base], closed=False), "#8aaa78", 3.8)
        d = heart_d(base, tip, L * .62, .3)
        p.path(d, cream)
        cx_, cy_ = (base[0] + tip[0] * 1.2) / 2.2, (base[1] + tip[1] * 1.2) / 2.2
        with p.group("translate(%s %s) scale(.8) translate(%s %s)" % (f(cx_), f(cy_), f(-cx_), f(-cy_))):
            p.path(d, shade(lf, rr.uniform(-.1, .06)), line=False)
        (bx, by), (tx, ty) = base, tip
        Lx, Ly = tx - bx, ty - by
        p.stroke(" ".join("M%s,%s Q%s,%s %s,%s" % (f(bx), f(by), f(bx + Lx * .45 - Ly * u * .45), f(by + Ly * .45 + Lx * u * .45), f(bx + Lx * .9), f(by + Ly * .9))
                          for u in (-.5, -.25, 0, .25, .5)), shade(lf, -.32), 1.3)


@A("lithops", "lithops")
def lithops(p):
    ground(p, 128, 236, "#c8b090", 12)
    tan, win = "#b8a088", "#7a6a5a"
    # pairs of fused pebble bodies, mostly buried, seen a little from above: a flat top split by the fissure, windows
    pairs = [(70, 200, 1.0, tan), (178, 204, .95, mix(tan, "#c08a80", .4)), (124, 216, 1.2, mix(tan, "#a0a070", .45)), (30, 214, .6, tan), (222, 218, .6, mix(tan, "#c08a80", .3))]
    for cx, cy, s, c in pairs:
        W, D, H = 74 * s, 30 * s, 20 * s
        body = smooth([(cx - W * .5, cy - H), (cx - W * .4, cy + H * .5), (cx, cy + H * .9), (cx + W * .4, cy + H * .5), (cx + W * .5, cy - H)])
        p.path(body, shade(c, -.12))
        top = smooth([(cx - W * .5, cy - H), (cx - W * .35, cy - H - D * .45), (cx, cy - H - D * .55), (cx + W * .35, cy - H - D * .45), (cx + W * .5, cy - H),
                      (cx + W * .35, cy - H + D * .42), (cx, cy - H + D * .5), (cx - W * .35, cy - H + D * .42)])
        p.path(top, shade(c, .1))
        with clipd(p, top):
            for side in (-1, 1):
                oval(p, cx + side * W * .24, cy - H + side * D * .05, W * .18, D * .26, win, line=False)
            stamp(p, circle_d(1.8 * s), [(cx + side * W * (.14 + .07 * k), cy - H + (k % 2 * 2 - 1) * D * .12) for side in (-1, 1) for k in range(3)], shade(win, -.3))
        p.path(top, "none", line=outline(c))
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - W * .48), f(cy - H - 1), f(cx), f(cy - H + D * .12), f(cx + W * .48), f(cy - H - 1)), "#3a2a1e", 2.4)
        if s > 1.1:
            # a daisy-like flower out of the fissure
            p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy - H + 2), f(cx), f(cy - H - 22)), "#c8c0a0", 4)
            many(p, ring(cx, cy - H - 26, 20, 5, 30, 6, .45, 0, "round"), "#fbf6e4", line="#8a8070", width=1.4)
            disc(p, cx, cy - H - 26, 9, 4.5, "#f2c020")
    # gravel heaped round their feet
    stamp(p, ellipse_short(0, 0, 4, 3), dotsin(128, 228, 116, 6, 46, 2), "#a8906a", line="#7a6448", width=1)


@A("pineapple", "pineapple")
def pineapple(p):
    p.shadow(128, 220)
    g = "#5a8a5a"

    def spiny(base, tip, w, c, bow):
        d = p.path(blade_d_(base, tip, w, bow), c)
        sp = arc(*base, *tip, bow, 7)
        pts = []
        for i in range(1, 6):
            x, y = sp[i]
            a, b = sp[i - 1], sp[i + 1]
            ux, uy = b[0] - a[0], b[1] - a[1]; L = math.hypot(ux, uy) or 1
            hw = w / 2 * (1 - i / 6) ** .8 + 1
            for side in (1, -1):
                pts.append((x - uy / L * hw * side, y + ux / L * hw * side))
        stamp(p, circle_d(1.3), pts, "#3a5a2a")
    # the rosette: long stiff spiny leaves rising like a vase and arching over at their ends
    back = [(-1, 40, 70, .14), (1, 216, 74, -.14), (-1, 70, 44, .08), (1, 188, 46, -.08), (-1, 24, 128, .18), (1, 234, 132, -.18)]
    for d, tx, ty, bow in back:
        spiny((128 + d * 6, 222), (tx, ty), 16, shade(g, -.12), bow)
    # the fruit nestled in the middle on its short stalk, at the leaves' height
    lines(p, "M128,%s L128,%s" % (f(206), f(150)), "#7a8a4a", 8)
    fruit = smooth([(128, 78), (150, 86), (160, 114), (156, 142), (128, 158), (100, 142), (96, 114), (106, 86)])
    p.path(fruit, "#e0a830")
    with clipd(p, fruit):
        p.path(smooth([(140, 74), (170, 104), (166, 162), (128, 162), (150, 132)]), "#c88a20", line=False)
        p.stroke(" ".join("M%s,%s l60,60 M%s,%s l-60,60" % (f(70 + 12 * k), f(64), f(186 - 12 * k), f(64)) for k in range(9)), "#8a5a18", 1.8)
    p.path(fruit, "none", line=outline("#e0a830"))
    for u in (-1, -.5, 0, .5, 1):
        blade(p, (128, 84), (128 + u * 24, 38 - (1 - abs(u)) * 8), 9, "#5a9a5a" if abs(u) < .6 else "#4a8a4a", -u * .06)
    # the front leaves, in front of the fruit's foot
    for d, tx, ty, bow in [(-1, 58, 120, .16), (1, 198, 124, -.16), (-1, 92, 150, .1), (1, 166, 152, -.1), (-1, 8, 196, .1), (1, 248, 200, -.1)]:
        spiny((128 + d * 4, 224), (tx, ty), 16, g, bow)


@A("strelitzia", "strelitzia")
def strelitzia(p):
    p.shadow(128, 160)
    g = "#4a7a5a"
    for b, t, w in [((100, 110), (40, 24), 44), ((150, 96), (206, 18), 44), ((116, 140), (60, 120), 36)]:
        lines(p, "M%s,%s L%s,%s" % (f(126), f(G), f(b[0]), f(b[1])), "#6a8a5a", 5)
        p.path(petal_d(b, t, w, "round"), shade(g, -.06 if t[0] < 128 else 0))
        p.stroke("M%s,%s L%s,%s" % (*map(f, b), *map(f, t)), "#a8c0a0", 1.8)
    # the bird's head: a stalk bent over into a horizontal beak, orange crest, blue tongue
    lines(p, smooth([(130, G), (132, 160), (128, 120)], closed=False), "#6a8a5a", 6)
    beak = smooth([(124, 118), (132, 108), (176, 116), (224, 128, 0), (176, 132), (136, 134)])
    p.path(beak, "#4a7a5a")
    with clipd(p, beak):
        p.path(smooth([(124, 140), (150, 124), (226, 128), (180, 140)]), "#a8506a", line=False)
        p.stroke("M128,118 L220,128", "#8ab08a", 1.6)
    p.path(beak, "none", line=outline("#4a7a5a"))
    many(p, [petal_d((150, 114), (134, 52), 18, "point"), petal_d((154, 114), (160, 48), 18, "point"), petal_d((158, 114), (186, 58), 17, "point")], "#f08a18")
    p.path(petal_d((154, 114), (206, 82), 12, "point"), "#3a5ad0")
    p.path(petal_d((156, 116), (198, 100), 8, "point"), "#2a48b8")


@A("welwitschia", "welwitschia")
def welwitschia(p):
    ground(p, 128, 250, "#dcc092", 8)
    # (the frayed leaf ends reached past both frame edges and below the ground: the plant scaled .82 about its foot)
    with p.group("translate(23.04,30) scale(.82)"):
        _welw(p)


def _welw(p):
    """two strap leaves lying flat on the sand, split into ribbons, dry and frayed at their ends; a low woody saddle; cones"""
    g, olive, dry, frayc = "#5f8046", "#8a8a4a", "#a08458", "#8a7a68"
    rr = random.Random(3)
    for d in (-1, 1):
        # 2-3 wide flat wavy ribbons a side, back ones first; each splits lengthwise into strips toward its end
        for k, (y0, y1, w, reach, n) in enumerate([(188, 164, 34, 114, 3), (198, 200, 42, 124, 3), (210, 234, 34, 108, 3)]):
            ph = rr.uniform(0, 6)
            fray = []
            for j in range(n):
                o = (j - (n - 1) / 2) / n          # the strip's place across the ribbon, -.5 .. .5
                sp, ws = [], []
                for i in range(7):
                    t = i / 6
                    split = max(0, t - .45) / .55  # strips part company over the outer half
                    x = 128 + d * (34 + (reach - 34) * t)
                    y = y0 + (y1 - y0) * t + o * w * (1 + .9 * split) + math.sin(t * 6 + ph) * 5 * t + math.sin(t * 9 + j * 2) * 3 * split
                    sp.append((x, y))
                    ws.append(w / n / 2 * 1.12 * (1 - .6 * t * t) + .4)
                ws[-1] = .6
                full = sweep_d_(sp, ws, ends=(False, False))
                p.path(full, dry, width=1.8)
                p.path(sweep_d_(sp[:6], ws[:6], ends=(False, False)), olive, line=False)
                ex, ey = sp[-1]
                fray.append("M%s,%s q%s,%s %s,%s" % (f(ex), f(ey), f(d * 6), f(rr.uniform(-5, 5)), f(d * 14), f(rr.uniform(-6, 6))))
                fray.append("M%s,%s q%s,%s %s,%s" % (f(sp[-2][0]), f(sp[-2][1] + 2), f(d * 8), f(rr.uniform(0, 6)), f(d * 16), f(rr.uniform(2, 9))))
            p.stroke(" ".join(fray), frayc, 1.4)
            # the unsplit inner half: one wide flat wavy green band over the strips' roots
            bs, bw = [], []
            for i in range(5):
                t = i / 7.5
                bs.append((128 + d * (34 + (reach - 34) * t), y0 + (y1 - y0) * t + math.sin(t * 6 + ph) * 5 * t))
                bw.append(w / 2 * (1 - .6 * t * t) * (1 if i < 3 else (.75, .35)[i - 3]))
            p.path(sweep_d_(bs, bw, ends=(False, True)), shade(g, -.06 * (k % 2)), width=2)
            # parallel veins along the green part
            p.stroke(" ".join("M%s,%s q%s,%s %s,%s" % (f(128 + d * 40), f(y0 + o), f(d * 30), f((y1 - y0) * .25), f(d * 56), f((y1 - y0) * .45 + o * .6)) for o in (-w * .3, -w * .1, w * .1, w * .3)), shade(g, .18), 1)
    # the crown: a low, wide, cracked woody saddle barely above the sand
    p.path(smooth([(80, 200), (86, 184), (108, 178), (128, 186), (148, 178), (170, 184), (176, 200), (152, 210), (104, 210)]), "#6a4a30")
    p.stroke("M92,192 Q110,184 126,194 M132,194 Q148,184 166,192 M106,202 L118,198 M140,200 L152,204", "#3e2a1a", 1.8)
    # salmon cones on short branched stalks round the rim
    for x, y, d in [(96, 182, -1), (114, 178, 0), (142, 178, 0), (160, 182, 1)]:
        p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s M%s,%s L%s,%s" % (f(x), f(y + 4), f(x), f(y - 10), f(x), f(y - 6), f(x - 9), f(y - 16), f(x), f(y - 6), f(x + 9), f(y - 14)), "#7a6a40", 2.2)
        for cx, cy in ((x, y - 16), (x - 10, y - 22), (x + 10, y - 20)):
            oval(p, cx, cy, 4.5, 7, "#d8705a", width=1.8)
            p.stroke("M%s,%s L%s,%s" % (f(cx - 3), f(cy - 1), f(cx + 3), f(cy + 2)), "#8a3a2a", 1.2)
