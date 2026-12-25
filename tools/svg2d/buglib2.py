"""buglib2.py -- additions on top of buglib.py for the second batch of "others" (others_b.py): tapered curves (horns,
jaws, tails, tentacles), a rattlesnake's rattle, a snail's coiled shell, banded antennae, a scorpion's pincer, hairs
and dots. Same views and look as buglib."""
import math
from core import GROUND, shade, outline, smooth, f, limb_d, ellipse_d
from producelib import stamp, circle_d, oval, clipd, sweep
from buglib import cr_pts, open_d, lerp

G = GROUND
WHITE = "#ffffff"


def taper_d(pts, w0, w1=0.0, k=5, t=1.0):
    """a curved tapering shape along a smooth line through pts: w0 half-width at the start, w1 at the end (a horn, a
    jaw, a tail, a tentacle)"""
    P = cr_pts(pts, k)
    n = len(P)
    W = [lerp(w0, w1, i / (n - 1)) for i in range(n)]
    return smooth(sweep(P, W, (False, w1 == 0)), t=t)


def taper(p, pts, w0, w1, col, line=True, width=2.6, k=5):
    d = taper_d(pts, w0, w1, k)
    p.path(d, col, line=outline(col) if line is True else line, width=width)
    return d


def rattle(p, tip, ang, n, col, size=7.0):
    """a rattlesnake's rattle: n stacked horny buttons from the tail tip outward along ang (degrees)"""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    for i in range(n):
        s = size * (1 - i * .07)
        cx, cy = tip[0] + ux * (i + .6) * size * .9, tip[1] + uy * (i + .6) * size * .9
        oval(p, cx, cy, s * .62, s, col, rot=ang, line=outline(col), width=1.6)


def coil(p, cx, cy, r, col, band=None, turns=3.0, lip=None, width=3.0, ry=None):
    """a snail's shell from the side: round, the groove spiralling in to the apex, dark spiral bands, a pale lip at
    the aperture (lower right)"""
    ry = ry or r * .92
    d = ellipse_d(cx, cy, r, ry, 0, n=24)
    p.path(d, col, line=outline(col), width=width)
    with clipd(p, d):
        p.path(ellipse_d(cx + r * .2, cy + r * .4, r * .95, r * .5, -10, n=16), shade(col, -.15), line=False, opacity=.7)
        m = int(turns * 20)
        pts = []
        for i in range(m):
            t = i / 20 * 2 * math.pi
            rr = r * (1 - i / m) * .96
            pts.append((cx - r * .06 + math.cos(t + 2.4) * rr, cy - r * .06 + math.sin(t + 2.4) * rr * ry / r))
        if band:
            for off, w in ((-.12, 4.4), (.1, 3)):
                bp = [(x + (x - cx) * off, y + (y - cy) * off) for x, y in pts[: m * 2 // 3]]
                p.stroke(open_d(bp, t=.9), band, w)
        p.stroke(open_d(pts, t=.9), outline(col), 2.2)
        p.path(ellipse_d(cx - r * .35, cy - r * .45, r * .3, r * .12, -30, n=10), WHITE, line=False, opacity=.35)
    p.path(d, "none", line=outline(col), width=width)
    if lip:
        p.stroke(open_d([(cx + r * .5, cy + ry * .8), (cx + r * .88, cy + ry * .42), (cx + r * .98, cy + ry * .05)]), lip, 4)
    return d


def banded(p, pts, cols, w=3.0, n=10, tuft=None):
    """an antenna banded in turn with cols along a smooth line through pts, n segments; tuft: a colour for a little
    brush at the joints (the Rosalia longhorn's)"""
    P = cr_pts(pts, 8)
    m = len(P) - 1
    for i in range(n):
        a, b = int(m * i / n), int(m * (i + 1) / n)
        seg = P[a:b + 1]
        if len(seg) < 2: continue
        p.stroke(open_d(seg, t=.8), cols[i % len(cols)], w * (1 - i / n * .35))
        if tuft and i % len(cols) == 1:
            p.circle(*seg[-1], w * 1.1, tuft, line=False)


def hairs(p, pts, col, L=4.0, w=1.2, ang=-90):
    """short straight hairs / bristles at pts, all leaning ang degrees (one path)"""
    a = math.radians(ang)
    dx, dy = math.cos(a) * L, math.sin(a) * L
    if pts: p.stroke("".join("M%s,%s l%s,%s" % (f(x), f(y), f(dx), f(dy)) for x, y in pts), col, w)


def dots(p, pts, r, col):
    """small round dots at pts as one path"""
    if pts:
        p.path("".join("M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0" % (f(x - r), f(y), f(r), f(r), f(2 * r), f(r), f(r), f(-2 * r))
                       for x, y in pts), col, line=False)


def chela(p, base, tip, w, col, gap=8.0):
    """a scorpion's pincer: the swollen hand from base toward tip and its two fingers, a little gap between them"""
    ang = math.atan2(tip[1] - base[1], tip[0] - base[0])
    L = math.hypot(tip[0] - base[0], tip[1] - base[1])
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    P = lambda u, v, *c: (base[0] + ux * L * u + nx * v, base[1] + uy * L * u + ny * v) + c
    oc = outline(col)
    p.path(smooth([P(.45, -w * .45), P(.75, -w * .55), P(1.0, -gap * .3, 0), P(.72, -gap * .4), P(.5, -gap * .3)], t=.8),
           shade(col, -.06), line=oc, width=2.2)
    p.path(smooth([P(.45, w * .3), P(.7, w * .5), P(.96, gap * .4, 0), P(.7, gap * .45), P(.5, gap * .3)], t=.8),
           col, line=oc, width=2.2)
    p.path(smooth([P(0, -w * .3), P(.2, -w * .62), P(.52, -w * .55), P(.56, w * .5), P(.25, w * .62), P(0, w * .35)]), col,
           line=oc, width=2.4)


def legs_top(p, legs, col, w=4.0, width=2.0):
    """jointed legs seen from above: [(hip, knee, foot)] (draw the right side inside buglib.mirrored)"""
    oc = outline(col)
    for h, k, ft in legs:
        p.path(limb_d(h, k, w * 1.1, w * .9), col, line=oc, width=width)
        p.path(limb_d(k, ft, w * .8, w * .5), col, line=oc, width=width)


def edge_pts(pts, n, inset, t0=0.0, t1=1.0, closed=True):
    """n points spread along a wing's outline (through pts, closed) between fractions t0..t1 of its length, each moved
    inset px toward the outline's middle (spots along a border)"""
    P = cr_pts(list(pts) + [pts[0]] if closed else pts, 8)
    L = [0.0]
    for i in range(1, len(P)): L.append(L[-1] + math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]))
    cx = sum(q[0] for q in pts) / len(pts); cy = sum(q[1] for q in pts) / len(pts)
    out = []
    for k in range(n):
        tot = L[-1] * lerp(t0, t1, (k + .5) / n)
        i = next(j for j in range(1, len(L)) if L[j] >= tot)
        x, y = P[i]
        dx, dy = cx - x, cy - y; l = math.hypot(dx, dy) or 1
        out.append((x + dx / l * inset, y + dy / l * inset))
    return out


def lerp_pt(a, b, t, bow=0.0):
    x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
    return (x - dy / l * bow, y + dx / l * bow)


def veins(p, base, tips, col, w=3.0, bow=4.0):
    """wing veins: gently bowed lines from base to each tip (one path), drawn inside the wing's clip"""
    p.stroke(" ".join(open_d([base, lerp_pt(base, t, .5, bow), t]) for t in tips), col, w)
