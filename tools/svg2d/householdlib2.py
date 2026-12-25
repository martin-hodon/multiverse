"""householdlib2.py -- more shared parts for 2D household things and containers (core.py's look), next to householdlib:
clocks, leather goods, staved wood, glass, tassels.

  clock_face(p, cx, cy, r, face, h, m, s, ticks, col)   a dial: hour ticks (minute ticks when ticks=60), an hour and a
                                            minute hand at h / m degrees (0 = twelve, clockwise), a thin red seconds hand
                                            at s (None: none), a centre cap; no numerals
  hands(p, cx, cy, r, h, m, col, kind)      just the hands ("plain" | "spade" (pierced old-style) | "breguet")
  offset_pts(pts, o)                        a polyline moved sideways by o (+ = left of its direction)
  strap(p, pts, w, fill, stitch_col)        a leather strap along a centre line with stitching near both edges
  buckle(p, x, y, w, h, metal, ang)         a rectangular frame buckle with its prong (centred on x, y)
  staves(p, body, prof, cx, n, col)         staves of a barrel / bucket: lines following the profile, clipped to body
  glint(p, x, y, h, w)                      a pair of slanted white glass glints
  tassel(p, x, y, L, w, fill)               a hanging tassel: knot ball, gathered neck, a strand skirt
  burlap(p, d, box, col)                    a coarse open weave (sacking) clipped to d
  grain_lines(p, d, x0, x1, ys, col)        horizontal wavy wood grain (planks seen side-on)
  label_lines(p, x0, x1, y, n, gap, col)    decorative rules on a blank label (no text)

PALETTE: LEATHER (tan), LEATHER_D (dark brown), LEATHER_R (oxblood), CANVAS, BURLAP, TERRACOTTA, GILT, GLASS_G ...
"""
import math, random
from core import shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE
from householdlib import seg, dashed

LEATHER, LEATHER_D, LEATHER_R = "#b8773d", "#6e4426", "#8e3428"
CANVAS, BURLAP = "#9aa06a", "#c9a46a"
TERRACOTTA = "#c8683c"
GILT = "#dbab3c"
GLASS_G = "#cfe6dc"
RED_H = "#c9362e"
FACE = "#fbf8ef"
INKC = "#2e2a27"


def _pt(cx, cy, r, a):
    return cx + r * math.sin(math.radians(a)), cy - r * math.cos(math.radians(a))


def hands(p, cx, cy, r, h=300, m=60, col=INKC, kind="plain"):
    if kind == "plain":
        for a, L, w in ((h, .55, r * .09), (m, .82, r * .06)):
            x, y = _pt(cx, cy, r * L, a); bx, by = _pt(cx, cy, r * .14, a + 180)
            p.stroke(seg(bx, by, x, y), col, max(2.4, w))
    else:
        for a, L, w in ((h, .55, r * .13), (m, .8, r * .1)):
            pts = [_pt(cx, cy, r * .12, a + 180), _pt(cx, cy, w * .45, a - 90), _pt(cx, cy, r * L * .55, a - 4),
                   _pt(cx, cy, r * L, a), _pt(cx, cy, r * L * .55, a + 4), _pt(cx, cy, w * .45, a + 90)]
            p.path(poly(pts), col, line=False)
            if kind == "breguet":
                x, y = _pt(cx, cy, r * L * .62, a)
                p.circle(x, y, w * .55, "none", line=col, width=max(1.4, w * .3))
            elif kind == "spade":
                x, y = _pt(cx, cy, r * L * .7, a)
                p.path(oval_d(x, y, w * .9, w * .9), col, line=False)
    p.circle(cx, cy, max(3, r * .07), col, line=False)


def clock_face(p, cx, cy, r, face=FACE, h=300, m=60, s=None, ticks=12, col=INKC, kind="plain", hand_col=None, tick_w=None):
    if face: p.circle(cx, cy, r, face, line=outline(face) if face != "none" else False, width=2)
    big, small = [], []
    for i in range(ticks if ticks else 0):
        a = 360 * i / ticks
        if ticks == 60 and i % 5:
            small.append(seg(*_pt(cx, cy, r * .9, a), *_pt(cx, cy, r * .82, a)))
        else:
            big.append(seg(*_pt(cx, cy, r * .9, a), *_pt(cx, cy, r * (.72 if i % 15 == 0 and ticks == 60 else .76), a)))
    if small: p.stroke(" ".join(small), col, max(1.2, r * .022))
    if big: p.stroke(" ".join(big), col, tick_w or max(2, r * .05))
    hands(p, cx, cy, r, h, m, hand_col or col, kind)
    if s is not None:
        x, y = _pt(cx, cy, r * .86, s); bx, by = _pt(cx, cy, r * .22, s + 180)
        p.stroke(seg(bx, by, x, y), RED_H, max(1.4, r * .025))
        p.circle(cx, cy, max(2.4, r * .045), RED_H, line=False)


def offset_pts(pts, o):
    n = len(pts); out = []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        out.append((x - dy / L * o, y + dx / L * o))
    return out


def strap(p, pts, w, fill=LEATHER, stitch_col=None, t=1.0, line=True):
    from furniturelib import ribbon_d
    d = ribbon_d(pts, w, t)
    p.path(d, fill, line=line)
    if stitch_col is not False and w >= 10:
        sc = stitch_col or shade(fill, .45)
        k = w / 2 - 3.2
        dashed(p, smooth(offset_pts(pts, k), closed=False, t=t) + " " + smooth(offset_pts(pts, -k), closed=False, t=t), sc, 1.3, "3 2.5")
    return d


def buckle(p, x, y, w, h, metal="#d4a845", ang=0, prong=True):
    with p.group("rotate(%s %s %s)" % (f(ang), f(x), f(y)) if ang else ""):
        d = rect_d(x - w / 2, y - h / 2, w, h, 3) + " " + rect_d(x - w / 2 + 4, y - h / 2 + 4, w - 8, h - 8, 1.5)
        p.raw('<path d="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (d, metal, outline(metal)))
        if prong:
            p.stroke(seg(x - w / 2 + 2, y, x + w / 2 - 1, y), outline(metal), 4.2)
            p.stroke(seg(x - w / 2 + 2, y, x + w / 2 - 1, y), metal, 2)


def staves(p, body, prof, cx, n, col, w=1.6, op=.8, a0=-1, a1=1):
    from kitchenlib import r_at
    ys = [y for y, r in prof]
    parts = []
    for i in range(1, n):
        s = a0 + (a1 - a0) * i / n
        x = math.sin(s * math.pi / 2)
        parts.append(smooth([(cx + r * x, y) for y, r in prof], closed=False))
    with p.clip(body):
        p.stroke(" ".join(parts), col, w, op)


def glint(p, x, y, h=22, w=5, col="#ffffff", op=.85, gap=10):
    p.stroke(seg(x, y + h, x + h * .35, y) + " " + seg(x + gap, y + h * .7, x + gap + h * .22, y + h * .1), col, w, op)


def tassel(p, x, y, L, w, fill, cord=None):
    cord = cord or fill
    dk = shade(fill, -.25)
    skirt = smooth([(x - w * .2, y + L * .32, 0), (x + w * .2, y + L * .32, 0), (x + w * .5, y + L, 0), (x - w * .5, y + L, 0)], t=.4)
    p.path(skirt, fill)
    with p.clip(skirt):
        p.stroke(" ".join(seg(x + w * k * .2, y + L * .3, x + w * k * .5, y + L) for k in (-1.6, -.8, 0, .8, 1.6)), dk, 1.4, .8)
    p.rect(x - w * .24, y + L * .24, w * .48, L * .12, shade(fill, -.12), r=2, width=2)
    p.circle(x, y + L * .13, w * .24, fill, width=2)


def burlap(p, d, box, col, step=5, op=.55):
    x0, y0, x1, y1 = box
    v = " ".join("M%s,%sv%s" % (f(x), f(y0), f(y1 - y0)) for x in range(int(x0), int(x1), step))
    h = " ".join("M%s,%sh%s" % (f(x0), f(y), f(x1 - x0)) for y in range(int(y0), int(y1), step))
    with p.clip(d):
        p.stroke(v, col, 1.3, op)
        p.stroke(h, shade(col, .25), 1.3, op * .8)


def grain_lines(p, d, x0, x1, ys, col, amp=2.0, w=1.3, op=.6, seed=0):
    R = random.Random(seed)
    parts = []
    for y in ys:
        a = R.uniform(-amp, amp)
        parts.append(smooth([(x0, y), (x0 + (x1 - x0) * .3, y + a), (x0 + (x1 - x0) * .65, y - a), (x1, y + a * .5)], closed=False))
    with p.clip(d):
        p.stroke(" ".join(parts), col, w, op)


def label_lines(p, x0, x1, y, n, gap, col, w=2.0):
    p.stroke(" ".join(seg(x0 + (x1 - x0) * (.08 if i % 2 else 0), y + i * gap, x1 - (x1 - x0) * (.08 if i % 2 else 0), y + i * gap) for i in range(n)), col, w)
