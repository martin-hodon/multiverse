"""toolslib.py -- shared parts for 2D pictures of tools and medical things (core.py's look).

Hand tools are drawn in a LOCAL FRAME (kitchenlib.placed): the working end's tip at (0, 0), the tool running down +y to
(0, L); placed(p, cx, cy, ang, L) centres it on (cx, cy) and turns it by ang degrees (+ = the tip leans right). So
"shown diagonally, working end up" is placed(p, 128, 128, 40, L).

  union(p, ds, fill)                        several paths drawn as ONE outlined shape (outlines first, fills on top)
  metal(p, d, fill, x0, x1)                 a steel/chrome part with a light sheen band x0..x1 (local x, any length)
  band(p, d, x0, x1, col, op)               a vertical band clipped to d, long enough for any local frame
  forged(p, d, fill=IRON, box, seed)        forged iron: the dark part, a lighter worn edge band, hammer marks
  wood_handle(p, y0, y1, w0, w1, fill)      a wooden handle (local frame) from y0 (w0 wide) to y1 (w1), a swelled
                                            butt, grain lines along it and a sheen; returns its path
  rubber_grip(p, y0, y1, w, col, ribs)      a moulded rubber/plastic grip with ribs (a modern tool's handle)
  ferrule(p, y, w, h, fill)                 a metal collar across the local axis at y
  teeth_pts(a, b, n, depth, side)           the corner points of a toothed edge from a to b (saw, file, rake, gear)
  zig(a, b, n, depth)                       an open zigzag path (a chain on a bar, a serrated jaw)
  threads(p, d, y0, y1, w, step, col)       slanted thread lines over a shank (screw, bolt, vice screw)
  gear_d(cx, cy, R, n, depth, rot)          a toothed wheel's outline (trapezoid teeth)
  twist_bit(p, y0, y1, w, fill)             a twist drill bit with spiral flutes (local frame, tip at y0)
  hex_side(p, x, y, w, h, fill)             a hex nut / bolt head seen side-on: three faces, the middle lit
  tool_shadow(p, cx, w)                     the faint ground shadow under a tool shown lying at a slant

PALETTE: STEEL, STEEL_D, CHROME, IRON (forged), IRON_L, HICKORY, BEECH, ASH, WOOD_D, RUBBER, RED, ORANGE, YELLOW, ...
"""
import math, random
from core import GROUND, shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE
from kitchenlib import placed, capsule_d  # noqa: F401  (re-exported for the batch)

STEEL, STEEL_D, CHROME = "#c3cad1", "#8d969f", "#dde3e8"
IRON, IRON_L = "#4f5258", "#7d8289"
HICKORY, BEECH, ASH, WOOD_D = "#d8a56a", "#e2b47c", "#cfa36b", "#8c5a2e"
WALNUT = "#8a5532"
BRASS = "#d4a845"
RUBBER = "#34373c"
RED, ORANGE, YELLOW = "#d23f31", "#ee7a1e", "#f2b632"
GREEN, BLUE = "#3f8a4f", "#2f6fb5"
WHITE = "#ffffff"
LEATHER = "#8a5232"


def union(p, ds, fill, width=STROKE, line=True):
    """paths drawn as one outlined shape: each path's outline first (2*width), then every fill over them"""
    ln = outline(fill) if line is True else line
    if ln:
        for d in ds: p.path(d, fill, line=ln, width=width * 2)
    for d in ds: p.path(d, fill, line=False)
    return ds


def band(p, d, x0, x1, col=WHITE, op=.5, y0=-400, y1=700):
    with p.clip(d):
        p.path(poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), col, line=False, opacity=op)


def metal(p, d, fill=STEEL, x0=None, x1=None, op=.55, line=True, width=STROKE):
    p.path(d, fill, line=line, width=width)
    if x0 is not None: band(p, d, x0, x1, WHITE, op)
    return d


def forged(p, d, box, fill=IRON, seed=1, marks=5, edge=None, line=True):
    """dark forged iron: the body, hammer marks (small lighter/darker flats) and a worn lighter band (edge = (x0, x1))"""
    x0, y0, x1, y1 = box
    p.path(d, fill, line=line)
    R = random.Random(seed)
    with p.clip(d):
        parts_l, parts_d = [], []
        for i in range(marks):
            x, y = R.uniform(x0, x1), R.uniform(y0, y1)
            r = R.uniform(3, 6)
            (parts_l if i % 2 else parts_d).append(oval_d(x, y, r, r * .6, R.uniform(0, 180)))
        if parts_l: p.path(" ".join(parts_l), shade(fill, .25), line=False, opacity=.7)
        if parts_d: p.path(" ".join(parts_d), shade(fill, -.25), line=False, opacity=.7)
        if edge: p.path(poly([(edge[0], -400), (edge[1], -400), (edge[1], 700), (edge[0], 700)]), IRON_L, line=False, opacity=.8)
    return d


def wood_handle(p, y0, y1, w0, w1, fill=HICKORY, butt=1.18, grain=True, n=2, swell=True):
    """a wooden handle in the local frame, y0 (top, w0 wide) to y1 (the butt, w1 wide), the butt swelled by `butt`"""
    a, b = w0 / 2, w1 / 2
    L = y1 - y0
    pts = [(-a, y0, 0), (a, y0, 0), (b * .96, y0 + L * .55), (b, y1 - L * .12)]
    if swell: pts += [(b * butt, y1 - L * .03), (b * .7, y1), (-b * .7, y1), (-b * butt, y1 - L * .03)]
    else: pts += [(b * .8, y1), (-b * .8, y1)]
    pts += [(-b, y1 - L * .12), (-b * .96, y0 + L * .55)]
    d = smooth(pts, t=.8)
    p.path(d, fill)
    with p.clip(d):
        p.path(poly([(a * .35, y0 - 5), (a * 2, y0 - 5), (b * 2, y1 + 5), (b * .35, y1 + 5)]), shade(fill, -.16), line=False)
        if grain:
            for i in range(n):
                x = (-.45 + .5 * i) * (a + b) / 2
                pts = [(x + 2.2 * math.sin(i * 2.1 + j * 1.3), y0 + L * (.08 + .84 * j / 5)) for j in range(6)]
                p.stroke(smooth(pts, closed=False), shade(fill, -.32), 1.3, .55)
        p.path(poly([(-a * .7, y0 - 5), (-a * .35, y0 - 5), (-b * .35, y1 + 5), (-b * .7, y1 + 5)]), shade(fill, .35), line=False, opacity=.8)
    return d


def rubber_grip(p, y0, y1, w, col=RUBBER, ribs=5, accent=None, w1=None):
    """a moulded grip (local frame) y0..y1, w wide (w1 at the butt), ribbed; accent: a coloured inlay band"""
    w1 = w1 or w
    d = smooth([(-w / 2, y0, 0), (w / 2, y0, 0), (w * .56, y0 + (y1 - y0) * .3), (w1 / 2, y1 - w1 * .3), (w1 * .3, y1),
                (-w1 * .3, y1), (-w1 / 2, y1 - w1 * .3), (-w * .56, y0 + (y1 - y0) * .3)], t=.8)
    p.path(d, col)
    with p.clip(d):
        if accent:
            p.path(rect_d(-w * .15, y0 + 6, w * .3, y1 - y0 - 14, w * .15), accent, line=outline(accent), width=1.5)
        p.path(poly([(w * .2, y0 - 5), (w, y0 - 5), (w, y1 + 5), (w * .2, y1 + 5)]), shade(col, -.25), line=False, opacity=.8)
        rib = "".join("M%s,%sh%s" % (f(-w), f(y0 + (y1 - y0) * (i + 1) / (ribs + 1)), f(2 * w)) for i in range(ribs))
        p.stroke(rib, outline(col), 1.6, .8)
        p.path(poly([(-w * .38, y0 - 5), (-w * .22, y0 - 5), (-w * .22, y1 + 5), (-w * .38, y1 + 5)]), shade(col, .4), line=False, opacity=.6)
    return d


def ferrule(p, y, w, h, fill=STEEL):
    d = rect_d(-w / 2, y, w, h, 2)
    p.path(d, fill)
    band(p, d, -w * .35, -w * .1, WHITE, .6)
    return d


def teeth_pts(a, b, n, depth, side=1, lean=0.0):
    """corner points of n teeth from a to b sticking out by depth on the `side` (+1 left of a->b in screen terms)"""
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy * side, ux * side
    s = L / n
    pts = []
    for i in range(n):
        bx, by = x0 + ux * s * i, y0 + uy * s * i
        pts.append((bx, by, 0))
        k = .5 + lean
        pts.append((bx + ux * s * k + nx * depth, by + uy * s * k + ny * depth, 0))
    pts.append((x1, y1, 0))
    return pts


def zig(a, b, n, depth):
    pts = teeth_pts(a, b, n, depth)
    return poly(pts, closed=False)


def threads(p, d, y0, y1, w, step=7, col=STEEL_D, slant=4, op=.9):
    """slanted thread lines across a shank (local frame, axis x = 0) clipped to d"""
    s = ""
    y = y0
    while y <= y1:
        s += "M%s,%s L%s,%s" % (f(-w), f(y + slant), f(w), f(y - slant))
        y += step
    with p.clip(d):
        p.stroke(s, col, 1.8, op)


def gear_d(cx, cy, R, n, depth, rot=0.0, top=.35, root=.55):
    """a gear outline: n trapezoid teeth of height depth on a root circle R - depth"""
    pts = []
    r0 = R - depth
    for i in range(n):
        a = math.radians(rot + 360 * i / n)
        st = 2 * math.pi / n
        for k, r in ((-root / 2, r0), (-top / 2, R), (top / 2, R), (root / 2, r0)):
            pts.append((cx + r * math.cos(a + k * st), cy + r * math.sin(a + k * st)))
    return poly(pts)


def twist_bit(p, y0, y1, w, fill=STEEL, shank=.35):
    """a twist drill bit (local frame): cone tip at y0, flutes to y0 + (1 - shank) of the length, plain shank to y1"""
    L = y1 - y0
    yf = y0 + L * (1 - shank)
    d = smooth([(0, y0, 0), (w / 2, y0 + w * .5, 0), (w / 2, y1, 0), (-w / 2, y1, 0), (-w / 2, y0 + w * .5, 0)])
    p.path(d, fill, width=2.2)
    with p.clip(d):
        s = ""
        y = y0 + w * .3
        while y < yf:
            s += "M%s,%s Q0,%s %s,%s" % (f(-w / 2), f(y + w * .2), f(y + w * .55), f(w / 2), f(y + w * 1.1))
            y += w * 1.05
        p.stroke(s, shade(fill, -.4), 2.2)
        band(p, d, -w * .3, -w * .08, WHITE, .5)
    return d


def hex_side(p, x, y, w, h, fill=STEEL, r=1.5):
    """a hex nut / head seen side-on (x, y top-left, w wide, h tall): three faces, the middle one widest and lit"""
    q = w * .25
    for x0, ww, k in ((x, q, -.12), (x + q, w - 2 * q, .12), (x + w - q, q, -.3)):
        p.rect(x0, y, ww, h, shade(fill, k), r=r, width=2.2)


def tool_shadow(p, cx=128, w=170, y=GROUND - 6, op=.12):
    p.shadow(cx, w, y=y, opacity=op)


def pts_rot(pts, ang, cx=0.0, cy=0.0):
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c, *r) for x, y, *r in pts]
