"""farmlib.py -- shared parts for 2D pictures of farm and craft equipment and of old horse-drawn / carried vehicles
(core.py's look): squared timbers with grain, see-through spoked cart wheels with iron tyres, solid plank wheels, rope,
straw and hay texture, and the beasts that pull them (an ox or a humped zebu, an elephant, a sled dog).

  beam_d(a, b, w) / beam(p, a, b, w, fill)  a squared timber from a to b, w thick, square ends, a lit top edge, grain
  planks(p, d, box, n, fill, vertical)      plank seams (and a little grain) across a shape d
  spoked(p, cx, cy, r, n, wood, tyre)       a wooden cart wheel: iron tyre, felloe, n spokes, hub -- open between spokes
  disc_wheel(p, cx, cy, r, wood)            a solid wheel of three planks held by a cross batten (Roman / ox cart)
  rope(p, d, w, col)                        a twisted rope along the open path d
  straw(p, d, box, col, n, ang, seed)       short straw / hay strokes clipped to d (bale, sheaf, thatch, skep)
  ox(p, x, s, col, hump, horns)             an ox walking right, hind hoof at x, scale s (s=1: ~150 px long, ~110 high)
  elephant(p, x, s, col)                    an Asian elephant walking right, hind foot at x (s=1: ~190 px long, ~140 high)
  dog(p, x, y, s, col)                      a sled dog running right, its hind paw at (x, y) (s=1: ~56 px long)
  bee(p, x, y, s)                           a small bee in flight
  water(p, d, col)                          flat water with a few light ripples, clipped to d

PALETTE: OAK, WOOD_L, WOOD_D, IRON, IRON_L, STRAW, HAY, LEATHER, ROPE, CLAY, STONE, CANVAS, WATER, GOLD
"""
import math, random
from core import GROUND, shade, outline, smooth, poly, f, rect_d, oval_d, mix, STROKE

OAK, WOOD_L, WOOD_D = "#b07a45", "#d2a06a", "#7a4f2a"
IRON, IRON_L = "#4f5258", "#7d8289"
STRAW, HAY = "#e2b856", "#cfae4c"
LEATHER, ROPE = "#8a5232", "#b59466"
CLAY, STONE, CANVAS = "#b8653a", "#a7a29a", "#efe6cf"
WATER, GOLD = "#4f9fd0", "#e0b53c"
G = GROUND


def _ux(a, b):
    L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
    return (b[0] - a[0]) / L, (b[1] - a[1]) / L, L


def beam_d(a, b, w):
    ux, uy, _ = _ux(a, b)
    nx, ny = -uy * w / 2, ux * w / 2
    return poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)])


def beam(p, a, b, w, fill=OAK, grain=True, light=True, width=STROKE):
    """a squared timber: the body, a light strip along its upper edge, a grain line or two along it"""
    d = beam_d(a, b, w)
    p.path(d, fill, width=width)
    ux, uy, L = _ux(a, b)
    nx, ny = -uy, ux
    if ny > 0: nx, ny = -nx, -ny          # the upper side
    with p.clip(d):
        if light:
            k = w * .32
            p.stroke("M%s,%s L%s,%s" % (f(a[0] + nx * k), f(a[1] + ny * k), f(b[0] + nx * k), f(b[1] + ny * k)), shade(fill, .35), max(1.5, w * .22), .8)
            p.stroke("M%s,%s L%s,%s" % (f(a[0] - nx * w * .5), f(a[1] - ny * w * .5), f(b[0] - nx * w * .5), f(b[1] - ny * w * .5)), shade(fill, -.22), w * .5, .9)
        if grain and L > 30 and w >= 8:
            pts = [(a[0] + ux * L * t - nx * (w * .05 + 1.5 * math.sin(t * 9)), a[1] + uy * L * t - ny * (w * .05 + 1.5 * math.sin(t * 9))) for t in (.08, .3, .55, .8, .95)]
            p.stroke(smooth(pts, closed=False), shade(fill, -.35), 1.2, .6)
    return d


def planks(p, d, box, n, fill, vertical=False, grain=True, seed=0):
    """n planks across the box (x0, y0, x1, y1), seams in the wood's dark, a faint grain line in each, clipped to d"""
    x0, y0, x1, y1 = box
    R = random.Random(seed)
    seams, gr = [], []
    for i in range(n):
        if vertical:
            xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            if i: seams.append("M%s,%s V%s" % (f(xa), f(y0), f(y1)))
            if grain:
                xm = (xa + xb) / 2 + R.uniform(-2, 2)
                gr.append(smooth([(xm + 1.5 * math.sin(j + i), y0 + (y1 - y0) * j / 4) for j in range(5)], closed=False))
        else:
            ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n
            if i: seams.append("M%s,%s H%s" % (f(x0), f(ya), f(x1)))
            if grain:
                ym = (ya + yb) / 2 + R.uniform(-1.5, 1.5)
                gr.append(smooth([(x0 + (x1 - x0) * j / 4, ym + 1.5 * math.sin(j * 1.7 + i)) for j in range(5)], closed=False))
    with p.clip(d):
        if gr: p.stroke(" ".join(gr), shade(fill, -.25), 1.1, .55)
        if seams: p.stroke(" ".join(seams), outline(fill), 1.8, .85)


def ring_d(cx, cy, r0, r1):
    """an annulus (fill it even-odd)"""
    return oval_d(cx, cy, r0, r0) + " " + oval_d(cx, cy, r1, r1)


def eo_path(p, d, fill, line=True, width=STROKE):
    ln = outline(fill) if line is True else line
    p.raw('<path d="%s" fill="%s" fill-rule="evenodd"%s/>' % (
        d, fill, ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (ln, f(width)) if ln else ""))


def spoked(p, cx, cy, r, n=12, wood=OAK, tyre=IRON, felloe=None, hub=None, a0=0.0, width=2.0, bolts=True, paint=None):
    """a wooden cart wheel seen side-on, open between the spokes: iron tyre, wooden felloe ring, n spokes, a turned hub
    with an iron cap. paint: a colour for felloe, spokes and hub (a painted coach wheel) instead of the bare wood"""
    w = paint or wood
    fw = felloe or max(4, r * .13)
    tw = max(2.5, r * .06)
    sw = max(3, r * .085)
    hr = hub or max(5, r * .2)
    rin = r - tw - fw
    d = ""
    for i in range(n):
        a = a0 + 2 * math.pi * i / n
        d += "M%s,%s L%s,%s " % (f(cx + hr * .7 * math.cos(a)), f(cy + hr * .7 * math.sin(a)), f(cx + (rin + 1) * math.cos(a)), f(cy + (rin + 1) * math.sin(a)))
    p.stroke(d, outline(w), sw + 2 * width)
    p.stroke(d, w, sw)
    p.stroke(d, shade(w, .3), max(1, sw * .25), .7)
    eo_path(p, ring_d(cx, cy, r - tw, rin), w, width=width)
    eo_path(p, ring_d(cx, cy, r, r - tw), tyre, width=width)
    if bolts and r > 30:
        p.path("".join("M%s,%s a1.4,1.4 0 1 0 2.8,0 a1.4,1.4 0 1 0 -2.8,0 " % (f(cx + (r - tw / 2) * math.cos(a0 + 2 * math.pi * (i + .5) / n) - 1.4), f(cy + (r - tw / 2) * math.sin(a0 + 2 * math.pi * (i + .5) / n)))
                       for i in range(n)), shade(tyre, .4), line=False)
    p.circle(cx, cy, hr, shade(w, -.08), width=width)
    p.circle(cx, cy, hr * .55, IRON, width=1.5)
    p.circle(cx - hr * .18, cy - hr * .18, hr * .16, IRON_L, line=False)
    p.stroke("M%s,%s A%s,%s 0 0 1 %s,%s" % (f(cx - r * .8), f(cy - r * .3), f(r * .85), f(r * .85), f(cx - r * .3), f(cy - r * .8)), "#ffffff", 1.4, .45)


def disc_wheel(p, cx, cy, r, wood=OAK, tyre=None, width=2.5):
    """a solid wheel of three planks, a batten across, a big hub (the old ox-cart wheel)"""
    d = oval_d(cx, cy, r, r)
    p.path(d, wood, width=width)
    planks(p, d, (cx - r, cy - r, cx + r, cy + r), 3, wood, vertical=True, seed=int(cx))
    with p.clip(d):
        p.path(oval_d(cx + r * .25, cy + r * .2, r * .9, r * .9), shade(wood, -.15), line=False, opacity=.5)
    if tyre: p.circle(cx, cy, r, "none", line=tyre, width=4)
    p.path(rect_d(cx - r * .82, cy - r * .32, r * 1.64, r * .16, 2), shade(wood, -.12), width=1.8)
    p.path(rect_d(cx - r * .82, cy + r * .16, r * 1.64, r * .16, 2), shade(wood, -.12), width=1.8)
    p.circle(cx, cy, r * .26, shade(wood, .1), width=2)
    p.circle(cx, cy, r * .1, IRON, line=False)


def rope(p, d, w=4.0, col=ROPE, width=1.6, twist=True):
    p.tube(d, col, w, width=width)
    if twist and w >= 3:
        p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="1.6 %s" opacity=".7"/>' % (d, shade(col, -.35), f(w), f(w * .9)))
    return d


def straw(p, d, box, col=STRAW, n=60, ang=90, spread=18, L=14, seed=1, w=1.3, light=True):
    """short straw strokes (mostly at angle ang, +-spread degrees) scattered over the box, clipped to d"""
    x0, y0, x1, y1 = box
    R = random.Random(seed)
    dk, lt = [], []
    for i in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        a = math.radians(ang + R.uniform(-spread, spread))
        l = L * R.uniform(.6, 1.2)
        s = "M%s,%s l%s,%s" % (f(x), f(y), f(l * math.cos(a)), f(l * math.sin(a)))
        (lt if light and i % 3 == 0 else dk).append(s)
    with p.clip(d):
        p.stroke(" ".join(dk), shade(col, -.32), w, .75)
        if lt: p.stroke(" ".join(lt), shade(col, .4), w, .9)


def water(p, d, col=WATER, box=None):
    p.path(d, col, line=False)
    if box:
        x0, y0, x1, y1 = box
        s = ""
        for i, (u, v, l) in enumerate(((.15, .3, .2), (.55, .5, .25), (.3, .75, .18), (.75, .2, .15))):
            x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * v
            s += "M%s,%s h%s " % (f(x), f(y), f((x1 - x0) * l))
        with p.clip(d):
            p.stroke(s, shade(col, .45), 2, .8)


# ---- beasts ----------------------------------------------------------------------------------------------------------
def ox(p, x, s=1.0, col="#8a6a4c", hump=False, horns="#e8dcc0", horn_paint=None, far=False, yoke=None):
    """an ox walking right (a European ox, or a humped zebu bullock with a dewlap: hump=True), hind hoof near x.
    P(u, v) = (x + u s, G - v s); the body runs u 0..122, the head reaches u ~156; the withers at v ~104.
    yoke: a colour for a neck yoke drawn over the withers (returns the yoke's front point for a pole)"""
    c = shade(col, -.25) if far else col
    P = lambda u, v, *k: (x + u * s, G - v * s, *k)
    dk = shade(c, -.22)

    def leg(u, hu, cc):
        pts = [P(u - 12, 64), P(u + 12, 64), P(u + 8, 30), P(hu + 7, 10), P(hu + 7, 0, 0), P(hu - 7, 0, 0), P(hu - 6, 10), P(u - 8, 30)]
        p.path(smooth(pts, t=.6), cc, width=2)
        p.path(poly([P(hu - 7, 6), P(hu + 7, 6), P(hu + 7.5, 0), P(hu - 7.5, 0)]), "#3a2e26", width=1.4)

    leg(16, 10, dk); leg(98, 102, dk)
    p.tube(smooth([P(2, 90), P(-5, 70), P(-6, 36)], closed=False), c, 4 * s, width=1.5)        # tail and its tuft
    p.path(oval_d(*P(-6, 32), 4.5 * s, 9 * s), shade(c, -.4), width=1.5)
    top = [P(0, 88), P(10, 102), P(50, 100), P(84, 102)]
    if hump: top += [P(92, 116), P(104, 120), P(112, 106)]
    else: top += [P(104, 110)]
    bd = smooth(top + [P(120, 98), P(126, 70), P(114, 46), P(84, 40), P(44, 42), P(12, 48), P(0, 64)], t=.9)
    p.path(bd, c, width=2.5)
    with p.clip(bd):
        p.path(oval_d(*P(60, 36), 70 * s, 16 * s), shade(c, -.15), line=False)
    if hump:
        p.path(smooth([P(114, 76), P(128, 72), P(132, 46), P(122, 38), P(116, 56)], t=.8), c, width=2)   # the dewlap
    if not hump:
        p.path(smooth([P(114, 70), P(124, 66), P(126, 48), P(116, 44)], t=.8), c, width=2)              # a small dewlap
    leg(28, 24, c); leg(110, 114, c)
    # the far horn, the big head carried low (poll, broad forehead, square muzzle), the near horn, the ear
    hc = horn_paint or horns
    def horn(dx, cc):
        if hump: pts = [P(128 + dx, 98), P(134 + dx, 114), P(130 + dx, 128, 0), P(140 + dx, 114), P(136 + dx, 98)]
        else: pts = [P(126 + dx, 98), P(112 + dx, 110), P(108 + dx, 124), P(120 + dx, 134, 0), P(118 + dx, 120), P(124 + dx, 110), P(136 + dx, 100)]
        p.path(smooth(pts, t=.8), cc, width=1.6)
    horn(6, shade(hc, -.2))
    hd = smooth([P(110, 104), P(130, 104), P(142, 96), P(156, 70), P(160, 58), P(154, 50, 0), P(140, 52), P(128, 62), P(114, 78)], t=.85)
    p.path(hd, c, width=2.5)
    p.path(smooth([P(146, 68), P(162, 62), P(162, 48, 0), P(144, 48, 0)], t=.6), shade(c, .25, -.1), width=1.6)    # broad square muzzle
    p.circle(*P(156, 56), 1.6 * s, outline(c), line=False)
    horn(0, hc)
    p.leaf(P(128, 96), P(108, 92), 9 * s, shade(c, -.1), width=1.6)                                  # ear
    p.eye(*P(140, 84), r=2.6 * s)
    if yoke:
        yp = P(114, 108)
        p.path(rect_d(yp[0] - 5 * s, yp[1] - 6 * s, 10 * s, 12 * s, 3 * s), yoke, width=2)
        p.stroke("M%s,%s L%s,%s" % (f(yp[0]), f(yp[1] + 6 * s), f(P(118, 66)[0]), f(P(118, 66)[1])), outline(yoke), 2.2 * s)
        return yp
    return P(114, 100)


def elephant(p, x, s=1.0, col="#8e8a8a"):
    """an Asian elephant walking right, hind foot near x; P(u, v) = (x + u s, G - v s): body u 0..150, the back at
    v ~140, the forehead at u ~180. Returns the back's top point (for a howdah)"""
    P = lambda u, v, *k: (x + u * s, G - v * s, *k)
    dk = shade(col, -.2)

    def leg(u, cc, w=30):
        pts = [P(u - w / 2, 80), P(u + w / 2, 80), P(u + w / 2 - 2, 8), P(u + w / 2, 0, 0), P(u - w / 2, 0, 0), P(u - w / 2 + 2, 8)]
        p.path(smooth(pts, t=.4), cc, width=2.2)
        p.path(" ".join(oval_d(*P(u - w / 2 + 6 + 8 * i, 2), 3 * s, 2 * s) for i in range(3)), shade(cc, .3), line=False)

    leg(24, dk); leg(122, dk)
    p.tube(smooth([P(2, 112), P(-6, 90), P(-8, 60)], closed=False), col, 4 * s, width=1.5)
    bd = smooth([P(0, 104), P(10, 130), P(50, 142), P(100, 144), P(140, 136), P(160, 118), P(160, 80), P(140, 62), P(90, 58),
                 P(40, 60), P(6, 74)], t=.9)
    p.path(bd, col, width=2.5)
    with p.clip(bd):
        p.path(oval_d(*P(80, 52), 90 * s, 22 * s), dk, line=False, opacity=.7)
    leg(38, col); leg(136, col)
    # head with its twin domes, the trunk hanging and curling forward, the small ear, a short tusk
    hd = smooth([P(140, 140), P(160, 158), P(182, 156), P(196, 136), P(196, 108), P(202, 70), P(204, 30), P(214, 18), P(220, 24, 0),
                 P(210, 32), P(198, 72), P(184, 100), P(166, 96), P(150, 110)], t=.85)
    p.path(hd, col, width=2.5)
    p.path(smooth([P(152, 140), P(170, 142), P(176, 118), P(166, 98), P(152, 104)], t=.85), dk, width=2)
    p.path(smooth([P(186, 104), P(200, 98, 0), P(196, 104), P(188, 108)], t=.6), "#f1ead8", width=1.5)
    p.eye(*P(182, 130), r=2.4 * s)
    p.stroke(" ".join("M%s,%s l%s,0" % (f(P(197 + i * 1.5, 50 + 14 * i)[0]), f(P(197 + i * 1.5, 50 + 14 * i)[1]), f(6 * s)) for i in range(3)), outline(col), 1.2, .7)
    return P(84, 144)


def dog(p, x, y, s=1.0, col="#6b6f78", belly="#ecebe6", harness="#d23f31", phase=0):
    """a husky-type sled dog running right, hind paw at (x, y): head up, ears pricked, the tail curled over its
    back; about 66 s long, 56 s high at the ears. Returns (collar point, harness back point)"""
    P = lambda u, v, *k: (x + u * s, y - v * s, *k)
    dk = shade(col, -.25)
    legs = [((10, 20), (-2, 4) if phase else (6, 0), dk), ((42, 20), (58, 6) if phase else (50, 0), dk),
            ((14, 20), (6, 0) if phase else (-4, 6), col), ((46, 20), (54, 0) if phase else (64, 8), col)]
    for i, (a, b, cc) in enumerate(legs):
        if i == 2:   # (the body goes between the far and the near legs)
            p.path(smooth([P(8, 36), P(-2, 46), P(6, 54), P(18, 52), P(16, 44), P(10, 46), P(10, 38)], t=.8), col, width=1.6)   # tail over the back
            bd = smooth([P(4, 26), P(12, 36), P(32, 36), P(46, 38), P(54, 30), P(50, 18), P(32, 16), P(12, 16)], t=.9)
            p.path(bd, col, width=1.8)
            with p.clip(bd):
                p.path(oval_d(*P(30, 14), 26 * s, 6 * s), belly, line=False)
            hd = smooth([P(44, 34), P(48, 46), P(56, 52), P(62, 52), P(72, 44, 0), P(68, 40), P(58, 38), P(52, 30)], t=.8)
            p.path(hd, col, width=1.8)
            p.path(poly([P(54, 50), P(55, 60), P(60, 51)]) + " " + poly([P(59, 51), P(62, 60), P(65, 50)]), col, width=1.4)
            p.path(smooth([P(60, 42), P(72, 44, 0), P(62, 39)], t=.8), belly, line=False)
            p.circle(*P(72, 44), 1.4 * s, "#1d1a18", line=False)
            p.circle(*P(60, 47), 1.2 * s, "#1d1a18", line=False)
        p.tube("M%s,%s L%s,%s" % (*map(f, P(*a)), *map(f, P(*b))), cc, 5 * s, width=1.4)
    p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (*map(f, P(48, 34)), *map(f, P(44, 18)), *map(f, P(22, 36)), *map(f, P(22, 16))), harness, 2.4 * s)
    return P(50, 28), P(4, 28)


def bee(p, x, y, s=1.0):
    p.path(oval_d(x - 2 * s, y - 4 * s, 4 * s, 3 * s, -20), "#ffffff", line="#6a7a88", width=1, opacity=.85)
    p.path(oval_d(x, y, 5 * s, 3.4 * s), "#f2b632", line="#3a2a12", width=1.2)
    p.stroke("M%s,%s v%s M%s,%s v%s" % (f(x - 1 * s), f(y - 3 * s), f(6 * s), f(x + 2 * s), f(y - 3 * s), f(6 * s)), "#3a2a12", 1.4 * s)
