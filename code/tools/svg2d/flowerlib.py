"""flowerlib.py -- shared builders for whole plants (flowers.py, houseplants.py, climbers.py), in core.py's look.

The plant stands on GROUND (the sample tulip's level), a soft shadow under it; potted plants stand in a pot on GROUND.
Short petal paths (petal_d: two cubics) keep a many-petalled picture under ~10 KB; same-coloured parts are written in
one <g> (many()).

  stem(p, spine, w0, w1, col)          a tapered stalk along a list of points (arc(...) makes a bowed spine)
  blade(p, base, tip, w, col, bow)     a strap / sword / grass leaf, widest at its foot, pointed, bowed sideways
  petal_d(base, tip, w, tip_kind)      a short petal path; many(p, ds, col) writes a list of them in one group
  ring(cx, cy, n, r0, r1, w, ...)      petal paths round a centre, squashed for a flower seen at an angle
  head(p, cx, cy, r, ray, disc, ...)   a composite flower head (daisy, sunflower, marigold): rays + a dotted disc
  bell(p, top, L, w, col, ang)         a hanging bell / tube flower from its stalk point (bluebell, foxglove)
  cupflower(p, cx, cy, w, h, col, n)   a cup / goblet of overlapping tepals seen from the side (poppy, crocus)
  umbel(p, top, r, col, n)             an umbel: rays from a point to little domed heads (dill, wild carrot)
  rosette(p, cx, y, leaves, col)       fleshy leaves fanning up from a centre (agave, aloe, echeveria)
  compound(p, base, tip, n, w, col)    a pinnate leaf: leaflets in pairs along a rachis (rose, wisteria, ZZ)
  Pot(cx, top, w, h, col)              a flowerpot: .soil(p) before the plant, .front(p) after it
  water(p, y)                          a band of still water to the picture's foot (lotus, water lily)
  ground(p, cx, w, col)                a low mound of earth / moss / gravel
"""
import math, random, re
from core import GROUND, STROKE, shade, outline, mix, smooth, f, rot_pts, leaf_d, limb_d, poly
from producelib import (oval, stamp, circle_d, clipd, sweep, sweep_d, arc_spine, taper, palmate, frond, ruffle, spiky,
                        lumpy, pathd, ell, _ref, use, clip_ref)

STEM = "#4c8a3a"
LEAF = "#4f8f38"
DARK = "#2f6a2c"
GREY = "#7f9a86"
TERRA = "#b4603a"
SOIL = "#4a3426"
WOOD = "#7a5636"
WHITE = "#ffffff"


def arc(x0, y0, x1, y1, bow=0.0, n=7):
    return arc_spine(x0, y0, x1, y1, bow, n)


def stem(p, spine, w0=6, w1=None, col=STEM, line=True):
    """a stalk along spine (base first), w0 wide at the base tapering to w1"""
    w1 = w0 * .6 if w1 is None else w1
    if len(spine) == 2:                 # a straight stalk: points along it, so the smooth outline cannot overshoot
        (x0, y0), (x1, y1) = spine
        spine = [(x0 + (x1 - x0) * t / 4, y0 + (y1 - y0) * t / 4) for t in range(5)]
    n = len(spine)
    ws = [(w0 + (w1 - w0) * i / (n - 1)) / 2 for i in range(n)]
    return p.path(sweep_d(spine, ws, ends=(False, False)), col, line=line)


def blade_d(base, tip, w, bow=0.0, n=5, at=.0):
    spine = arc_spine(*base, *tip, bow, n)
    ws = [w / 2 * (1 - (i / (n - 1))) ** .8 if i / (n - 1) >= at else w / 2 for i in range(n)]
    ws[-1] = 0
    return sweep_d(spine, ws, ends=(False, True))


def blade(p, base, tip, w, col=LEAF, bow=0.0, vein=None, line=True, at=.0):
    """a strap / grass / sword leaf from its foot to a point, bowed sideways by bow (a fraction of its length)"""
    d = p.path(blade_d(base, tip, w, bow, at=at), col, line=line)
    if vein:
        sp = arc_spine(*base, *tip, bow, 7)
        p.stroke(smooth(sp[:-1], closed=False), vein, 1.6)
    return d


def petal_d(base, tip, w, kind="round", lean=0.0):
    """a petal from base to tip, w wide: kind round / point / notch / fringe; lean bends the tip sideways"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    tx, ty = tx + nx * lean * L, ty + ny * lean * L
    a = .45 * w
    if kind == "point":
        c = lambda s: ((bx + ux * L * .35 + nx * s * a * 1.3, by + uy * L * .35 + ny * s * a * 1.3),
                       (bx + ux * L * .8 + nx * s * a * .9, by + uy * L * .8 + ny * s * a * .9))
    else:
        c = lambda s: ((bx + ux * L * .2 + nx * s * a * 1.2, by + uy * L * .2 + ny * s * a * 1.2),
                       (tx + nx * s * a * 1.25 - ux * L * .02, ty + ny * s * a * 1.25 - uy * L * .02))
    (c1, c2), (d1, d2) = c(1), c(-1)
    pt = lambda q: "%s,%s" % (f(q[0]), f(q[1]))
    if kind == "notch":
        m = (tx - ux * L * .12, ty - uy * L * .12)
        l1, r1 = (tx + nx * a * .5, ty + ny * a * .5), (tx - nx * a * .5, ty - ny * a * .5)
        return "M%s C%s %s %s L%s L%s C%s %s %sZ" % (pt(base), pt(c1), pt(c2), pt(l1), pt(m), pt(r1), pt(d2), pt(d1), pt(base))
    if kind == "fringe":
        tips = []
        for i in range(5):
            s = (i - 2) / 2
            tips.append((tx + nx * a * s * 1.05 - ux * L * .04 * abs(s), ty + ny * a * s * 1.05 - uy * L * .04 * abs(s)))
            if i < 4:
                s2 = (i - 1.5) / 2
                tips.append((tx + nx * a * s2 * 1.05 - ux * L * .14, ty + ny * a * s2 * 1.05 - uy * L * .14))
        tips.reverse()
        return "M%s C%s %s %s L%s C%s %s %sZ" % (pt(base), pt(c1), pt(c2), pt(tips[0]), " L".join(pt(q) for q in tips[1:]),
                                               pt(d2), pt(d1), pt(base))
    return "M%s C%s %s %s C%s %s %sZ" % (pt(base), pt(c1), pt(c2), pt((tx, ty)), pt(d2), pt(d1), pt(base))


def many(p, ds, col, line=True, width=2.2, opacity=1.0):
    """several paths in one colour, written as one group"""
    if not ds: return
    p.raw('<g %s>%s</g>' % (p._attrs(col, outline(col) if line is True else line, width, opacity),
                            "".join('<path d="%s"/>' % d for d in ds)))


def ring(cx, cy, n, r0, r1, w, squash=1.0, rot=0.0, kind="round", jitter=0.0, seed=0, only=None):
    """n petal paths round (cx, cy) from r0 out to r1, the ring squashed vertically (a flower seen at an angle);
    only: 'back' (the upper half) / 'front' / None"""
    rr = random.Random(seed)
    out = []
    for i in range(n):
        a = math.radians(rot + 360 * i / n + rr.uniform(-jitter, jitter) * 360 / n)
        s = math.sin(a)
        if only == "back" and s > 0: continue
        if only == "front" and s <= 0: continue
        k = 1 + rr.uniform(-jitter, jitter) * .3
        b = (cx + r0 * math.cos(a), cy + r0 * math.sin(a) * squash)
        t = (cx + r1 * k * math.cos(a), cy + r1 * k * math.sin(a) * squash)
        ww = w * (squash + (1 - squash) * abs(s)) if squash < 1 else w
        out.append(petal_d(b, t, ww, kind))
    return out


def disc(p, cx, cy, rx, ry, col, dot=None, step=5.0, r=1.4, line=True):
    """a composite flower's disc: an oval with a stipple of florets"""
    oval(p, cx, cy, rx, ry, col, line=outline(col) if line else False, width=2.2)
    if dot:
        pts = []
        y = cy - ry; row = 0
        while y <= cy + ry:
            x = cx - rx + (step / 2 if row % 2 else 0)
            while x <= cx + rx:
                if ((x - cx) / (rx * .82)) ** 2 + ((y - cy) / (ry * .82)) ** 2 <= 1: pts.append((x, y))
                x += step
            y += step * .8; row += 1
        stamp(p, circle_d(r), pts, dot)


def head(p, cx, cy, r, ray, disc_col, n=16, squash=1.0, rot=0, disc_r=.35, kind="round", w=None, dot=None, rows=1, step=None):
    """a composite head: rays (rows of them, the back ones shaded) round a dotted disc"""
    w = w or 2 * math.pi * r / n * .7
    for k in range(rows, 0, -1):
        col = shade(ray, -.12 * (k - 1))
        many(p, ring(cx, cy, n, r * disc_r * .8, r * (1 - .1 * (k - 1)), w, squash, rot + 180 / n * (k - 1), kind), col)
    disc(p, cx, cy, r * disc_r, r * disc_r * squash, disc_col, dot, step or max(3.5, r * disc_r * .3), max(1.0, r * disc_r * .09))


def bell(p, top, L, w, col, ang=90, lobes=3, flare=.25, line=True, mouth=None):
    """a bell hanging from top (its stalk point) along ang degrees (90 = straight down), L long, w wide at the mouth"""
    x, y = top
    W = w * (1 + flare)
    pts = [(-w * .14, 0), (-w * .3, L * .3), (-w * .38, L * .72)]
    for j in range(lobes + 1):
        x0 = -W / 2 + W * j / lobes
        pts.append((x0, L * (1.02 if 0 < j < lobes else 1.0), 0))
        if j < lobes: pts.append((x0 + W / lobes / 2, L * .9))
    pts += [(w * .38, L * .72), (w * .3, L * .3), (w * .14, 0)]
    a = math.radians(ang - 90)
    c, s = math.cos(a), math.sin(a)
    P = [(x + px * c - py * s, y + px * s + py * c, *rest) for px, py, *rest in pts]
    d = p.shape(P, col, t=.9, line=line, width=2.2)
    if mouth:
        mx, my = x - L * .95 * s, y + L * .95 * c
        oval(p, mx, my, w * .38, w * .1, mouth, rot=ang - 90, line=False)
    return d


def cupflower(p, cx, cy, w, h, col, n=3, back=None, kind="round", spread=.35, line=True):
    """a cup / goblet seen from the side, its foot at (cx, cy): n front tepals over n back ones (shaded)"""
    back = back or shade(col, -.2)
    ds = []
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, (n - 1) / 2)
        ds.append(petal_d((cx + u * w * .12, cy), (cx + u * w * spread + u * w * .05, cy - h), w * .55, kind))
    many(p, ds, back, line=outline(col))
    fr = []
    for i in range(n - 1):
        u = (i - (n - 2) / 2) / max(1, (n - 2) / 2) if n > 2 else 0
        fr.append(petal_d((cx + u * w * .1, cy + 2), (cx + u * w * .22, cy - h * .95), w * .6, kind))
    many(p, fr, col, line=outline(col))


def umbel(p, top, r, col, n=9, stem_col=STEM, head_r=5.0, dome=.45, spread=180, sub=True, wrap=False):
    """a compound umbel: n rays from top to a dome (r wide), each ending in a little umbellet of dots"""
    x, y = top
    ends = []
    for i in range(n):
        u = -1 + 2 * i / (n - 1)
        a = math.radians(-90 + u * spread / 2)
        ex, ey = x + r * math.cos(a), y + r * dome * math.sin(a) - r * .15 * (1 - u * u)
        ends.append((ex, ey))
    rays = " ".join("M%s,%s L%s,%s" % (f(x), f(y), f(ex), f(ey)) for ex, ey in ends)
    p.stroke(rays, outline(stem_col), 3.2); p.stroke(rays, stem_col, 1.6)
    if sub:
        dots = []
        for ex, ey in ends:
            dots += [(ex + head_r * .85 * math.cos(t), ey - head_r * .3 + head_r * .5 * math.sin(t)) for t in
                     (math.pi * (1 + j / 3) for j in range(4))] + [(ex, ey - head_r * .65)]
        many(p, [ellipse_short(ex, ey - head_r * .3, head_r * 1.15, head_r * .65) for ex, ey in sorted(ends, key=lambda q: q[1])], shade(col, -.1), width=1.6)
        stamp(p, circle_d(head_r * .38), dots, col, line=outline(col), width=1.0)
    else:
        stamp(p, circle_d(head_r), ends, col, line=outline(col), width=1.6)
    return ends


def rosette(p, cx, y, leaves, col, w=22, kind="point", teeth=None, line=True, back=None):
    """fleshy leaves from (cx, y): leaves = [(angle deg from up, length, width factor)], drawn back-to-front
    (the outer, more spread leaves first); back: the colour of the outermost ones"""
    back = back or shade(col, -.15)
    order = sorted(leaves, key=lambda q: -abs(q[0]))
    for ang, L, wk in order:
        a = math.radians(ang - 90)
        tip = (cx + L * math.cos(a), y + L * math.sin(a))
        c = back if abs(ang) > 55 else col
        d = petal_d((cx, y), tip, w * wk, kind)
        p.path(d, c, line=outline(col) if line else False, width=2.4)
        if teeth:
            pts = []
            for j in range(1, 6):
                s = j / 6.5
                for side in (1, -1):
                    nx, ny = -math.sin(a) * side, math.cos(a) * side
                    hw = w * wk * .45 * (1 - s) ** .6 * 1.05
                    pts.append((cx + L * s * math.cos(a) + nx * hw, y + L * s * math.sin(a) + ny * hw))
            stamp(p, circle_d(1.3), pts, teeth)


def compound(p, base, tip, n, w, col, line=True, term=True, kind="round", width=2.0, rachis=None):
    """a pinnate leaf: n pairs of leaflets along base->tip, w long each, and a terminal leaflet"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(tx), f(ty)), outline(rachis or col), 3.2)
    p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(tx), f(ty)), rachis or col, 1.6)
    ds = []
    for i in range(n):
        s = .25 + .7 * i / max(1, n - 1) if n > 1 else .6
        x, y = bx + ux * L * s, by + uy * L * s
        for side in (1, -1):
            e = (x + (nx * side * .85 + ux * .5) * w, y + (ny * side * .85 + uy * .5) * w)
            ds.append(petal_d((x, y), e, w * .5, kind))
    if term: ds.append(petal_d((tx - ux * 2, ty - uy * 2), (tx + ux * w * .95, ty + uy * w * .95), w * .5, kind))
    many(p, ds, col, line=outline(col) if line else False, width=width)


class Pot:
    """a flowerpot standing on GROUND: top (the rim's top edge), w wide at the rim, h tall"""

    def __init__(self, cx=128, top=184, w=80, h=None, col=TERRA, rim=True, bottom=None):
        self.bottom = bottom or GROUND
        self.cx, self.top, self.w, self.h, self.col, self.rim = cx, top, w, h or self.bottom - top, col, rim

    def hang(self, p, hook=12, col="#8a7a62"):
        """three cords from the rim up to a hook: a hanging pot"""
        cx, t, w = self.cx, self.top, self.w
        d = "M%s,%s L%s,%s L%s,%s M%s,%s L%s,%s" % (f(cx - w * .5), f(t + 2), f(cx), f(hook + 8), f(cx + w * .5), f(t + 2), f(cx + w * .12), f(t + 4), f(cx), f(hook + 8))
        p.stroke(d, outline(col), 3.6); p.stroke(d, col, 1.8)
        p.circle(cx, hook + 3, 5, "none", line="#5a5048", width=2.4)

    def soil(self, p, col=SOIL):
        oval(p, self.cx, self.top + 2, self.w * .46, 6, col, line=outline(col), width=2)

    def front(self, p):
        cx, t, w, h, c = self.cx, self.top, self.w, self.h, self.col
        rh = h * .22 if self.rim else 0
        b = self.bottom
        body = poly([(cx - w * .44, t + rh), (cx + w * .44, t + rh), (cx + w * .34, b), (cx - w * .34, b)])
        p.path(body, c)
        with clipd(p, body):
            p.path(poly([(cx + w * .14, t), (cx + w * .6, t), (cx + w * .6, b + 4), (cx + w * .1, b + 4)]), shade(c, -.16), line=False)
        p.path(body, "none", line=outline(c))
        if self.rim:
            rd = smooth([(cx - w * .5, t, 0), (cx + w * .5, t, 0), (cx + w * .48, t + rh, 0), (cx - w * .48, t + rh, 0)], t=0)
            p.path(rd, shade(c, .06))
            with clipd(p, rd):
                p.path(poly([(cx + w * .2, t - 2), (cx + w * .6, t - 2), (cx + w * .6, t + rh + 2), (cx + w * .18, t + rh + 2)]), shade(c, -.1), line=False)
            p.path(rd, "none", line=outline(c))
        oval(p, cx - w * .28, t + rh + h * .25, 2.5, h * .18, WHITE, line=False, opacity=.25)


def water(p, y=200, col="#5a9ac0", cx=128, w=240):
    """still water from y down to the foot: an oval pool with two light ripples"""
    oval(p, cx, (y + GROUND + 6) / 2, w / 2, (GROUND + 6 - y) / 2, col, line=outline(col), width=2.4)
    oval(p, cx + w * .18, y + 10, w * .12, 2.2, shade(col, .35), line=False, opacity=.7)
    oval(p, cx - w * .25, y + 18, w * .09, 2, shade(col, .35), line=False, opacity=.7)


def ground(p, cx=128, w=150, col="#7a6a4a", h=14, y=GROUND):
    """a low mound of earth, moss or gravel the plant grows from"""
    p.shadow(cx, w * 1.05, y=y + 2)
    p.path(smooth([(cx - w / 2, y + 2, 0), (cx - w * .3, y - h * .8), (cx, y - h), (cx + w * .3, y - h * .8), (cx + w / 2, y + 2, 0)], t=.8), col)


def dotsin(cx, cy, rx, ry, n, seed=0):
    r = random.Random(seed)
    out = []
    while len(out) < n:
        x, y = r.uniform(-1, 1), r.uniform(-1, 1)
        if x * x + y * y <= 1: out.append((cx + x * rx, cy + y * ry))
    return out


def heart_d(base, tip, w, lobe=.3):
    """a heart-shaped leaf: base (the stalk's end, in the notch) to tip, w wide"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    m = lambda s, o: (bx + ux * L * s + nx * o, by + uy * L * s + ny * o)
    pts = [(bx, by, 0), m(-lobe * .8, w * .32), m(-lobe * .3, w * .5), m(.3, w * .5), m(.68, w * .3), (*m(1, 0), 0),
           m(.68, -w * .3), m(.3, -w * .5), m(-lobe * .3, -w * .5), m(-lobe * .8, -w * .32)]
    return smooth(pts, t=.95)


def heart(p, base, tip, w, col, lobe=.3, vein=None, line=True, width=STROKE):
    d = p.path(heart_d(base, tip, w, lobe), col, line=line, width=width)
    if vein:
        (bx, by), (tx, ty) = base, tip
        p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(bx + (tx - bx) * .8), f(by + (ty - by) * .8)), vein, 1.6)
    return d


def toothed_d(base, tip, w, n=6, depth=.18, round_=.45, lobed=False):
    """a toothed (or lobed) leaf outline: n teeth a side, each a quadratic from the notch before it (short to write)"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    def half(s):
        return w / 2 * math.sin(math.pi / 2 * min(1, s / round_)) if s < round_ else w / 2 * math.cos(math.pi / 2 * (s - round_) / (1 - round_))
    vk = 1 - (min(.8, depth * 1.8) if lobed else depth)
    P = lambda s, o: "%s,%s" % (f(bx + ux * L * s + nx * o), f(by + uy * L * s + ny * o))
    out = {}
    for side in (1, -1):
        segs = []
        for i in range(n):
            s0, s1 = (i + .35) / (n + .3), (i + 1) / (n + .3)
            v = P(s0, side * half(s0) * vk)
            t = P(min(s1 + .03, .98), side * half(s1))
            segs.append((v, t))
        out[side] = segs
    d = "M%s,%s " % (f(bx), f(by)) + " ".join("Q%s %s" % (v, t) for v, t in out[1])
    d += " Q%s %s,%s" % (P(.99, w * .04), f(tx), f(ty))
    rv = out[-1][::-1]
    pts = [t for v, t in rv]
    vs = [v for v, t in rv]
    d += " Q%s %s" % (P(.99, -w * .04), pts[0])
    for k in range(len(rv)):
        nxt = pts[k + 1] if k + 1 < len(rv) else "%s,%s" % (f(bx), f(by))
        d += " Q%s %s" % (vs[k], nxt)
    return d + "Z"


def toothed(p, base, tip, w, col, n=6, depth=.18, round_=.45, lobed=False, vein=None, line=True, width=STROKE):
    d = p.path(toothed_d(base, tip, w, n, depth, round_, lobed), col, line=line, width=width)
    if vein:
        (bx, by), (tx, ty) = base, tip
        p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(bx + (tx - bx) * .85), f(by + (ty - by) * .85)), vein, 1.6)
    return d


def spike(p, spine, size, col, side=0, every=1.0, shape="blob", back=None, seed=0):
    """florets set along a spine (base first), smaller to the top: blob / star / bell; side: 0 all round, 1 one side"""
    r = random.Random(seed)
    n = len(spine)
    back = back or shade(col, -.18)
    fronts, backs = [], []
    for i, (x, y) in enumerate(spine):
        s = i / max(1, n - 1)
        sz = size * (1 - .55 * s)
        for k in ((-1, 1) if not side else (side,)):
            ox = k * sz * .7 + r.uniform(-1, 1)
            (backs if (k < 0 and not side) or (i % 2 and side) else fronts).append((x + ox, y + r.uniform(-1, 1), sz))
    for grp, c in ((backs, back), (fronts, col)):
        ds = []
        for i, (x, y, sz) in enumerate(grp):
            if shape == "flower":
                ds.append(smooth([(x + sz * math.cos(math.radians(a + 30 * (i % 2))) * (1 if j % 2 == 0 else .62),
                                   y + sz * math.sin(math.radians(a + 30 * (i % 2))) * (1 if j % 2 == 0 else .62))
                                  for j, a in enumerate(range(-90, 270, 30))], t=1))
            elif shape == "star":
                ds.append(smooth([(x + sz * math.cos(math.radians(a)) * (1 if j % 2 == 0 else .45),
                                   y + sz * math.sin(math.radians(a)) * (1 if j % 2 == 0 else .45), 0 if j % 2 == 0 else 1)
                                  for j, a in enumerate(range(-90, 270, 36))], t=.6))
            else:
                ds.append(ellipse_short(x, y, sz * .62, sz * .5))
        many(p, ds, c, line=outline(col), width=1.8)


def ellipse_short(cx, cy, rx, ry):
    """an ellipse as a short path (two arcs)"""
    return "M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0Z" % (f(cx - rx), f(cy), f(rx), f(ry), f(2 * rx), f(rx), f(ry), f(-2 * rx))


# ---- size: coordinates rounded --------------------------------------------------------------------------------------------
_NUM = re.compile(r"-?\d+\.\d+")
_SW = re.compile(r' stroke-width="3"(?=[ />])')
_D = re.compile(r'( d="|<path d=")([^"]*)"')


def _round_d(d):
    """in a path's data, numbers of 20 and more (absolute coordinates) to whole units; small ones (offsets, radii) kept"""
    return _NUM.sub(lambda m: str(round(float(m.group()))) if abs(float(m.group())) >= 10 else m.group(), d)


def slim(fn):
    """wrap a picture function: after drawing, round its paths' coordinates (a picture's bytes ~ -25 %)"""
    def run(p):
        fn(p)
        out = [_D.sub(lambda m: m.group(1) + _round_d(m.group(2)) + '"', s) for s in p.out]
        out = [_SW.sub("", s.replace(' stroke-linejoin="round" stroke-linecap="round"', "").replace(' stroke-linecap="round" stroke-linejoin="round"', "")) for s in out]
        # the round joins and caps and the usual 3 px, said once round the whole picture (inherited)
        p.out[:] = ['<g stroke-linejoin="round" stroke-linecap="round" stroke-width="3">'] + out + ["</g>"]
        p.defs[:] = [_D.sub(lambda m: m.group(1) + _round_d(m.group(2)) + '"', s) for s in p.defs]
    run.__name__ = fn.__name__
    return run


def scallop_d(cx, cy, rx, ry, n=18, bulge=1.15, rot=0):
    """an ellipse's edge as n outward arcs (a pompom's row, a carnation's frill): short to write"""
    pts = [(cx + rx * math.cos(math.radians(rot + 360 * i / n)), cy + ry * math.sin(math.radians(rot + 360 * i / n))) for i in range(n)]
    out = ["M%s,%s" % (f(pts[0][0]), f(pts[0][1]))]
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        r = math.hypot(b[0] - a[0], b[1] - a[1]) / 2 * bulge
        out.append("A%s,%s 0 0 1 %s,%s" % (f(r), f(r), f(b[0]), f(b[1])))
    return "".join(out) + "Z"


def leaflets(p, base, tip, n, w, col, kind="point", line=True, width=1.8, rachis=True, droop=.0):
    """a feathery / pinnate leaf of n leaflet pairs (short paths; for marigold, fern, umbellifers)"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    if rachis:
        p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(tx), f(ty)), outline(col), 3)
    ds = []
    for i in range(n):
        s = .15 + .85 * i / n
        x, y = bx + ux * L * s, by + uy * L * s
        ww = w * (1.1 - .7 * i / n)
        for side in (1, -1):
            e = (x + (nx * side * .9 + ux * .5) * ww, y + (ny * side * .9 + uy * .5) * ww + droop * ww)
            ds.append(petal_d((x, y), e, ww * .45, kind))
    ds.append(petal_d((tx - ux * 3, ty - uy * 3), (tx + ux * w * .6, ty + uy * w * .6), w * .4, kind))
    many(p, ds, col, line=outline(col) if line else False, width=width)


def pinnae(p, spine, w, col, kind="point", line=True, width=1.8, rachis=None, every=1, droop=0.0, lean=.45, strokes=False):
    """a frond along a curved spine (base first): pairs of leaflets set square to it, shortening to the tip"""
    n = len(spine)
    if rachis:
        p.stroke(smooth(spine, closed=False), outline(rachis), 3.4)
        p.stroke(smooth(spine, closed=False), rachis, 1.8)
    ds = []
    for i in range(1, n, every):
        x, y = spine[i]
        a, b = spine[i - 1], spine[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        ww = w * (1 - .75 * i / n)
        for side in (1, -1):
            e = (x + (nx * side + ux * lean) * ww, y + (ny * side + uy * lean) * ww + droop * ww)
            if strokes:
                ds.append("M%s,%s l%s,%s" % (f(x), f(y), f(e[0] - x), f(e[1] - y)))
            else:
                ds.append(petal_d((x, y), e, ww * .45, kind))
    if strokes:                         # leaflets as round-capped strokes: a fern's many leaflets in a few bytes
        d = " ".join(ds)
        p.stroke(d, outline(col), strokes + 2.6); p.stroke(d, col, strokes)
        return
    many(p, ds, col, line=outline(col) if line else False, width=width)


def curve(pts, n=12):
    """n points along a smooth open curve through pts (Catmull-Rom), for spines that bend more than once"""
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    segs = len(pts) - 1
    for k in range(n):
        u = k / (n - 1) * segs
        i = min(segs - 1, int(u)); t = u - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    return out


def sprite(p, parts, places, width=None):
    """one shape (parts: [(d, fill, line, width)] drawn round the origin, pointing along +x, 'unit' long) put down at
    many places [(x, y, angle deg, scale)] -- one def, a short <use> each (ivy, vine and pothos leaves)"""
    p._id += 1; sid = "s%d" % p._id
    inner = "".join('<path d="%s" %s/>' % (d, p._attrs(fill, outline(fill) if line is True else line, w or STROKE, 1.0)) for d, fill, line, w in parts)
    p.defs.append('<g id="%s" stroke-linejoin="round" stroke-linecap="round">%s</g>' % (sid, inner))
    p.raw("".join('<use href="#%s" transform="translate(%s %s) rotate(%s) scale(%s)"/>' % (sid, f(x), f(y), f(a), f(s)) for x, y, a, s in places))


def place(base, tip, unit):
    """the (x, y, angle, scale) that puts a sprite drawn from (0,0) to (unit,0) from base to tip"""
    (bx, by), (tx, ty) = base, tip
    return (bx, by, math.degrees(math.atan2(ty - by, tx - bx)), math.hypot(tx - bx, ty - by) / unit)


def drawn_sprite(p, draw, places):
    """a sprite drawn by draw(pic) round the origin (base at (0,0), pointing along +x), put down at places"""
    from core import Pic
    tmp = Pic()
    draw(tmp)
    p._id += 1; sid = "s%d" % p._id
    p.defs += tmp.defs
    p.defs.append('<g id="%s" stroke-linejoin="round" stroke-linecap="round">%s</g>' % (sid, "".join(tmp.out)))
    p.raw("".join('<use href="#%s" transform="translate(%s %s) rotate(%s) scale(%s)"/>' % (sid, f(x), f(y), f(a), f(s)) for x, y, a, s in places))


# readable titles for the plant pictures (capitalised common names); ids not listed get their id capitalised
TITLES = {
    "convallaria": "Lily of the valley", "strelitzia": "Bird of paradise flower", "chlorophytum": "Spider plant",
    "sansevieria": "Snake plant", "saintpaulia": "African violet", "spathiphyllum": "Peace lily",
    "rubberplant": "Rubber plant", "zamioculcas": "ZZ plant", "schlumbergera": "Christmas cactus",
    "victoria": "Victoria water lily", "flytrap": "Venus flytrap", "sarracenia": "Pitcher plant",
    "equisetum": "Horsetail", "wildcarrot": "Wild carrot", "hogweed": "Giant hogweed", "waterlily": "Water lily",
    "barrel": "Barrel cactus", "ghostpipe": "Ghost pipe", "rafflesia": "Rafflesia", "calla": "Calla lily",
    "erica": "Heather", "pelargonium": "Geranium", "pothos": "Pothos", "tradescantia": "Inch plant",
    "crassula": "Jade plant", "rhipsalis": "Mistletoe cactus", "staghorn": "Staghorn fern",
    "aloe": "Aloe vera", "bulrush": "Bulrush", "climbing-rose": "Climbing rose", "grapevine": "Grapevine",
    "acanthus": "Bear's breeches", "lithops": "Living stones", "chrysanthemum": "Chrysanthemum",
    "clover": "Red clover", "nettle": "Stinging nettle", "monstera": "Monstera", "orchid": "Moth orchid",
}


def title_of(id_):
    return TITLES.get(id_, id_.replace("-", " ").capitalize())
