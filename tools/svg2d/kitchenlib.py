"""kitchenlib.py -- shared parts for 2D pictures of kitchen and table things (core.py's look).

VESSELS BY PROFILE (a lathe seen a little from above):
  prof = [(y, r), ...]                      the half-width r of the vessel at height y, top (rim) to bottom (base)
  lathe_d(prof, cx, tilt)                   its outline: the rim ellipse's far half, both sides, the base ellipse's near half
  vessel(p, prof, fill, open_=True, inside=None, contents=None, depth=.3)
                                            draws it: body, a shaded right side and a light sheen following the profile,
                                            and (open_) the rim ellipse showing the inside (and contents at `depth` of the
                                            rim's height down); returns a dict {d, rim: (cx, y, rx, ry)}
  ring(p, prof, y0, y1, fill, body_d)       a horizontal band (a glaze stripe, a hoop) bent round the body
  rim_ellipse(...) / lid(...) / handle_d(...)  rim, domed lid with knob, a side handle as an open path for pic.tube
  flat_ellipse(p, cx, cy, rx, ry, fill, thick)  a disc seen from above at an angle with its edge thickness (plate, tray)

CUTLERY / UTENSILS (drawn in a local frame: tip at (0, 0), the piece running down +y to (0, L), then placed):
  with placed(p, cx, cy, ang, L): ...       the local frame centred on (cx, cy), turned by ang degrees (0 = tip up)
  knife_l / fork_l / spoon_l / handle_l     table knife, four-tined fork, spoon (bowl w, length k), a handle with rivets

PALETTE: STEEL, IRON, COPPER, BRASS, WOOD, CLAY, CERAMIC, GLASS ... (a material in 2-3 tones: c, shade(c, -.2), light)
"""
import math
from contextlib import contextmanager
from core import GROUND, shade, smooth, poly, f, oval_d, rect_d, outline, mix

TILT = .3
STEEL, STEEL_D = "#c3cad1", "#8d969f"
IRON = "#4a4d53"
COPPER = "#c9773f"
BRASS = "#d4a845"
WOOD, WOOD_D, WOOD_L = "#bd8550", "#8c5a2e", "#dcae7c"
CLAY = "#c46a3d"
CERAMIC = "#f4f0e6"
BLUE = "#3f6fb2"
GLASS = "#d3e8ee"
BLACK = "#33363b"
WHITE = "#ffffff"


def _ell(cx, cy, rx, ry, a0, a1, step=30):
    n = max(2, int(abs(a1 - a0) / step))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def lathe_d(prof, cx=128, tilt=TILT):
    (yt, rt), (yb, rb) = prof[0], prof[-1]
    def side(pts):   # a smooth open run between two corners, without its leading M
        return smooth(pts, closed=False).split(" ", 1)[1] if len(pts) > 1 else ""
    d = "M%s,%s A%s,%s 0 0 0 %s,%s " % (f(cx + rt), f(yt), f(rt), f(rt * tilt), f(cx - rt), f(yt))
    d += side([(cx - r, y) for y, r in prof])
    if rb > .5:
        d += " A%s,%s 0 0 0 %s,%s " % (f(rb), f(rb * tilt), f(cx + rb), f(yb))
    else:
        d += " "
    d += side([(cx + r, y) for y, r in reversed(prof)])
    return d + " Z"


def r_at(prof, y):
    if y <= prof[0][0]: return prof[0][1]
    for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
        if y0 <= y <= y1: return r0 + (r1 - r0) * (y - y0) / ((y1 - y0) or 1)
    return prof[-1][1]


def band_d(prof, cx, a, b, tilt=TILT):
    """a band following the profile from a*r to b*r (fractions of the half width; -1 left edge, 1 right edge)"""
    (yt, rt), (yb, rb) = prof[0], prof[-1]
    ys = [yt - rt * tilt - 2] + [y for y, r in prof] + [yb + rb * tilt + 3]
    rs = [rt] + [r for y, r in prof] + [rb]
    A = [(cx + a * r, y) for y, r in zip(ys, rs)]
    B = [(cx + b * r, y) for y, r in zip(ys, rs)]
    return smooth([(*A[0], 0)] + A[1:-1] + [(*A[-1], 0), (*B[-1], 0)] + B[-2:0:-1] + [(*B[0], 0)])


def ring_d(prof, cx, y0, y1, tilt=TILT):
    r0, r1 = r_at(prof, y0) * 1.15, r_at(prof, y1) * 1.15
    up = _ell(cx, y0, r0, r_at(prof, y0) * tilt, 0, 180)
    dn = _ell(cx, y1, r1, r_at(prof, y1) * tilt, 180, 0)
    return smooth([(*up[0], 0)] + up[1:-1] + [(*up[-1], 0), (*dn[0], 0)] + dn[1:-1] + [(*dn[-1], 0)])


def ring(p, prof, y0, y1, fill, body, cx=128, tilt=TILT, line=False):
    with p.clip(body):
        p.path(ring_d(prof, cx, y0, y1, tilt), fill, line=line, width=1.5)


def vessel(p, prof, fill, cx=128, tilt=TILT, open_=True, inside=None, contents=None, depth=.35, side=-.2, light=.45,
           sheen=(-.7, -.5), line=True):
    d = lathe_d(prof, cx, tilt)
    p.path(d, fill, line=line)
    with p.clip(d):
        if side: p.path(band_d(prof, cx, .5, 1.3, tilt), shade(fill, side), line=False)
        if sheen: p.path(band_d(prof, cx, *sheen, tilt), shade(fill, light), line=False, opacity=.8)
    yt, rt = prof[0]
    if open_:
        rim_ellipse(p, cx, yt, rt, rt * tilt, fill, inside, contents, depth)
    return {"d": d, "rim": (cx, yt, rt, rt * tilt)}


def rim_ellipse(p, cx, y, rx, ry, fill, inside=None, contents=None, depth=.35, line=True):
    inside = inside or shade(fill, -.32)
    e = oval_d(cx, y, rx, ry)
    p.path(e, inside, line=line)
    with p.clip(e):
        if contents:
            p.oval(cx, y + ry * depth * 2, rx * 1.05, ry * 1.05, contents, line=outline(contents), width=2)
            p.oval(cx - rx * .3, y + ry * depth * 2 - ry * .2, rx * .22, ry * .18, shade(contents, .35), line=False, opacity=.7)
        else:
            p.oval(cx, y + ry * .9, rx * .9, ry * .8, shade(inside, .22), line=False)
    p.path(e, "none", line=outline(fill) if line else False)
    return e


def lid(p, cx, y, r, h, fill, knob=None, tilt=TILT, knob_r=None):
    """a domed lid resting on a rim at y (half width r), rising h; knob: a colour for a round knob on top"""
    dome = [(cx + r, y, 0), (cx + r * .82, y - h * .55), (cx + r * .4, y - h * .95), (cx, y - h),
            (cx - r * .4, y - h * .95), (cx - r * .82, y - h * .55), (cx - r, y, 0)]
    bot = _ell(cx, y, r, r * tilt, 180, 0)
    d = smooth(dome + bot[1:-1])
    p.path(d, fill)
    with p.clip(d):
        p.path(smooth([(cx + r * .35, y - h * 1.2), (cx + r * 1.2, y - h), (cx + r * 1.2, y + 20), (cx + r * .55, y + 20)]),
               shade(fill, -.2), line=False)
        p.oval(cx - r * .45, y - h * .6, r * .16, h * .2, shade(fill, .45), rot=-35, line=False, opacity=.8)
    if knob:
        kr = knob_r or max(6, r * .16)
        p.oval(cx, y - h - kr * .55, kr, kr * .75, knob)
    return d


def handle_d(x0, y0, x1, y1, out, sq=.5):
    """a side handle as an open path from (x0, y0) bulging out by `out` (negative: to the left) back to (x1, y1)"""
    my = (y0 + y1) / 2
    return smooth([(x0, y0), (x0 + out * .75, y0 - abs(out) * .05 * 0), (x0 + out, y0 + (my - y0) * sq), (x0 + out * .95, my + (y1 - my) * (1 - sq)),
                   (x1 + out * .6, y1), (x1, y1)], closed=False)


def flat_ellipse(p, cx, cy, rx, ry, fill, thick=6, edge=None):
    """a disc seen from above at a slant, with its edge `thick` showing below"""
    edge = edge or shade(fill, -.25)
    lo = _ell(cx, cy + thick, rx, ry, 0, 180)
    d = smooth([(cx + rx, cy, 0)] + [(*q, 0) if i in (0, len(lo) - 1) else q for i, q in enumerate(lo)] + [(cx - rx, cy, 0)]
               + _ell(cx, cy, rx, ry, 180, 360)[1:-1])
    p.path(d, edge)
    e = oval_d(cx, cy, rx, ry)
    p.path(e, fill)
    return e


# ---- cutlery in a local frame ---------------------------------------------------------------------------------------
@contextmanager
def placed(p, cx, cy, ang, L):
    with p.group("translate(%s,%s) rotate(%s) translate(0,%s)" % (f(cx), f(cy), f(ang), f(-L / 2))):
        yield


def knife_l(p, L, steel=STEEL, handle=None, w=None):
    """a table knife: rounded blade over the top half, a steel (or `handle` coloured) grip"""
    w = w or L * .085
    blade = smooth([(-w * .45, L * .53, 0), (-w * .45, L * .08), (-w * .1, 0), (w * .3, L * .04), (w * .5, L * .2), (w * .5, L * .53, 0)])
    if handle:
        hd = rect_d(-w * .55, L * .52, w * 1.1, L * .48, w * .5)
        p.path(hd, handle)
        p.sheen(hd, -w * .35, -w * .1, shade(handle, .4), .7)
        p.path(blade, steel)
        p.sheen(blade, -w * .3, -w * .05, WHITE, .6)
        p.rect(-w * .6, L * .5, w * 1.2, L * .05, steel, r=2)
    else:
        hd = smooth([(-w * .3, L * .5, 0), (w * .3, L * .5, 0), (w * .45, L * .8), (w * .55, L * .97), (0, L), (-w * .55, L * .97), (-w * .45, L * .8)])
        p.path(hd, steel)
        p.path(blade, steel)
        p.sheen(blade, -w * .3, -w * .05, WHITE, .6)
        p.sheen(hd, -w * .32, -w * .1, WHITE, .5)
        p.path(smooth([(-w * .3, L * .5), (w * .3, L * .5)], closed=False), "none", line=outline(steel), width=2)


def fork_l(p, L, steel=STEEL, n=4, W=None):
    """a fork: n solid prongs tapering to rounded tips, joined to the head, the background showing in the gaps"""
    W = W or L * .17
    g = W * .12
    t = (W - (n - 1) * g) / n
    ys = L * .17
    pts = [(-W * .14, L * .4), (-W * .4, L * .31), (-W / 2, L * .2)]
    for i in range(n):
        xl = -W / 2 + i * (t + g); xr = xl + t
        if i: pts += [(xl, ys, 0)]
        pts += [(xl + t * .12, L * .03), (xl + t * .5, 0), (xr - t * .12, L * .03)]
        if i < n - 1: pts += [(xr, ys, 0)]
    pts += [(W / 2, L * .2), (W * .4, L * .31), (W * .14, L * .4),
            (W * .28, L * .72), (W * .36, L * .94), (0, L), (-W * .36, L * .94), (-W * .28, L * .72)]
    d = smooth(pts, t=.6)
    p.path(d, steel, width=2.4)
    p.sheen(d, -W * .3, -W * .16, WHITE, .55)
    return d


def spoon_l(p, L, steel=STEEL, w=None, k=.32, inner=True):
    """a spoon: an egg-shaped bowl k*L long and w wide at the top, a slim neck, a handle widening to its end"""
    w = w or L * .17
    B = L * k
    d = smooth([(0, 0), (w * .45, B * .12), (w * .5, B * .45), (w * .3, B * .85), (w * .1, B * 1.05), (L * .02, B * 1.25),
                (L * .04, L * .86), (0, L), (-L * .04, L * .86), (-L * .02, B * 1.25), (-w * .1, B * 1.05), (-w * .3, B * .85),
                (-w * .5, B * .45), (-w * .45, B * .12)])
    p.path(d, steel)
    if inner:
        p.path(smooth([(0, B * .1), (w * .36, B * .25), (w * .36, B * .55), (w * .18, B * .85), (0, B * .92), (-w * .18, B * .85),
                       (-w * .36, B * .55), (-w * .36, B * .25)]), shade(steel, -.12), line=False)
        p.oval(-w * .16, B * .38, w * .08, B * .17, WHITE, line=False, opacity=.7)
    p.sheen(smooth([(L * .02, B * 1.25), (L * .04, L * .86), (0, L), (-L * .04, L * .86), (-L * .02, B * 1.25)]), -L * .03, -L * .012, WHITE, .5)
    return d


def handle_l(p, y0, y1, w, fill, rivets=2, end=None):
    """a riveted handle along the local axis from y0 to y1, w wide"""
    d = rect_d(-w / 2, y0, w, y1 - y0, (2, 2, w * .45, w * .45))
    p.path(d, fill)
    p.sheen(d, -w * .32, -w * .12, shade(fill, .45), .6)
    for i in range(rivets):
        y = y0 + (y1 - y0) * (.25 + .5 * i / max(1, rivets - 1))
        p.circle(0, y, w * .13, STEEL, line=STEEL_D, width=1.5)
    return d


def holes(p, d, pts, r, fill, line=False):
    """little round holes (or dots) clipped to a path"""
    with p.clip(d):
        for x, y in pts:
            p.circle(x, y, r, fill, line=line, width=1.2)


def flame(p, cx, base, w, h, k=1.0):
    """a fire of three tongues (red, orange, yellow) on a base line"""
    for col, s in (("#d8452b", 1.0), ("#f08a24", .72), ("#f7d046", .42)):
        ww, hh = w * s, h * s
        p.shape([(cx - ww / 2, base, 0), (cx - ww * .42, base - hh * .5), (cx - ww * .22, base - hh * .75, 0), (cx - ww * .12, base - hh * .55),
                 (cx, base - hh, 0), (cx + ww * .14, base - hh * .5), (cx + ww * .28, base - hh * .72, 0), (cx + ww * .44, base - hh * .42),
                 (cx + ww / 2, base, 0)], col, line=outline(col) if s == 1 else False, width=2)


def capsule_d(p0, p1, w0, w1):
    """a tapered rod from p0 (width w0) to p1 (w1) with round (convex) ends -- a pestle, a mano, a rolling rod.
    (core.limb_d's end arcs bulge inward; this one's bulge outward)"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    a, b = w0 / 2, w1 / 2
    return ("M%s,%s L%s,%s A%s,%s 0 0 0 %s,%s L%s,%s A%s,%s 0 0 0 %s,%s Z" %
            (f(x0 + nx * a), f(y0 + ny * a), f(x1 + nx * b), f(y1 + ny * b), f(b), f(b), f(x1 - nx * b), f(y1 - ny * b),
             f(x0 - nx * a), f(y0 - ny * a), f(a), f(a), f(x0 + nx * a), f(y0 + ny * a)))


def spout(p, cx, y, rx, ry, fill, inside=None, reach=24, lift=12, a_front=145, a_back=212, body_r=None, dy=26, line=True):
    """a pinched V pouring lip pulled out of the rim ellipse (cx, y, rx, ry) at its left: the body's outline flows
    from (cx - body_r, y + dy) out to the tip; the lip's inside (inside colour) opens into the rim. Draw it after the
    body and its rim_ellipse."""
    inside = inside or shade(fill, -.32)
    body_r = body_r or rx
    R = lambda a, k=1.0: (cx + rx * k * math.cos(math.radians(a)), y + ry * k * math.sin(math.radians(a)))
    T = (cx - rx - reach, y - lift)
    ln = outline(fill) if line is True else line
    outer = smooth([(cx - body_r + 2, y + dy, 0), (cx - rx - reach * .35, y + ry * .5), (*T, 0), (*R(a_back), 0)]
                   + [R(a) for a in range(a_back - 20, a_front, -20)] + [(*R(a_front), 0)], t=.8)
    p.path(outer, fill, line=ln)
    inner = smooth([(T[0] + 6, T[1] + 1, 0), (*R(a_back - 8, .9), 0), R(180, .8), (*R(a_front + 10, .9), 0)], t=.8)
    p.path(inner, inside, line=False)
    p.stroke(smooth([R(a_front + 6), (cx - rx - reach * .45, y + ry * .1), T], closed=False), ln, 2.2)
    return outer
