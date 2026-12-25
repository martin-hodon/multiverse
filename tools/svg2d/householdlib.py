"""householdlib.py -- shared parts for 2D pictures of household things (core.py's look): cleaning, laundry, bathroom,
sewing, keys and locks, bedding, smoking things.

  rod(p, a, b, w, fill, w1=None)            a round-ended rod (handle, pole, needle) with a light line along its top side
  eo(p, d, fill, line=True)                 a path filled even-odd (a ring, a key's bow with its hole punched through)
  dashed(p, d, col, w, dash)                a dashed line (stitching, a ribbed hose's ribs, perforations)
  hatch(p, d, segs, col, w, op)             straight segments clipped to d (straw, grain, wraps, bristles)
  weave(p, d, x0, y0, x1, y1, col, cw, ch)  wicker: rows of rounded weavers, every other row offset, over a dark ground
  speckle(p, d, box, n, r, col, seed)       scattered small ovals clipped to d (sponge pores, coir, ash)
  soft_box(p, x, y, w, h, dx, dy, fill)     a soft 3/4 box (folded cloth, a soap bar, a sponge): silhouette in the side
                                            tone, a rounded top and front; returns (front, top, whole)
  quad_pt(Q, u, v) / quad_cell(Q, u0, v0, u1, v1)  a point / a cell in a quadrilateral (a mat or quilt in perspective)
  fringe(p, a, b, n, length, col, lean)     a row of short strands hanging from the segment a-b
  bubble(p, x, y, r)                        a soap bubble with its glint
  smoke(p, x, y, h, w)                      a curl of grey smoke rising from (x, y)
  key_l(p, L, fill, kind)                   a key in a local frame: the bow's hole at (0, 0), the blade running down +y to
                                            L; kinds "modern" (flat, bitted edge), "old" (ring bow, round shank, bit)
"""
import math, random
from core import shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE
from kitchenlib import capsule_d

WOOD, WOOD_D, WOOD_L = "#bd8550", "#8c5a2e", "#dcae7c"
STRAW = "#e2b856"
STEEL, CHROME, IRON = "#c3cad1", "#d3dae1", "#4a4d53"
BRASS = "#d4a845"
WHITE = "#ffffff"
CORD = "#b83a32"
WICKER = "#d2a15f"


def rod(p, a, b, w, fill, w1=None, light=True, line=True, width=STROKE):
    w1 = w if w1 is None else w1
    d = capsule_d(a, b, w, w1)
    p.path(d, fill, line=line, width=width)
    if light and w >= 6:
        (x0, y0), (x1, y1) = a, b
        L = math.hypot(x1 - x0, y1 - y0) or 1
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy, ux
        if nx + ny > 0: nx, ny = -nx, -ny
        k0, k1 = w * .24, w1 * .24
        s = min(L * .3, max(w, w1) * .5)
        p.stroke("M%s,%s L%s,%s" % (f(x0 + nx * k0 + ux * s), f(y0 + ny * k0 + uy * s), f(x1 + nx * k1 - ux * s), f(y1 + ny * k1 - uy * s)),
                 shade(fill, .45), max(1.5, min(w, w1) * .22), .85)
    return d


def eo(p, d, fill, line=True, width=STROKE):
    ln = outline(fill) if line is True else line
    p.raw('<path d="%s" fill="%s" fill-rule="evenodd"%s/>' % (
        d, fill, ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (ln, f(width)) if ln else ""))
    return d


def dashed(p, d, col, w=1.6, dash="4 3", opacity=1.0, cap="round"):
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s" stroke-linecap="%s"%s/>' % (
        d, col, f(w), dash, cap, ' opacity="%s"' % f(opacity) if opacity < 1 else ""))
    return d


def seg(x0, y0, x1, y1):
    return "M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1))


def hatch(p, d, segs, col, w=1.4, op=.7):
    with p.clip(d):
        p.stroke(" ".join(seg(*s) for s in segs), col, w, op)


def weave(p, d, x0, y0, x1, y1, col, cw=16, ch=9, dark=None):
    """wicker over the body d: dark ground, rows of rounded weaver beads (offset every other row), a light top line"""
    dark = dark or shade(col, -.45)
    beads, lights = [], []
    j, y = 0, y0
    while y < y1:
        off = (cw / 2) if j % 2 else 0
        x = x0 - cw + off
        while x < x1 + cw:
            beads.append("M%s,%sh%s" % (f(x + ch / 2), f(y + ch / 2), f(cw - ch)))
            lights.append("M%s,%sh%s" % (f(x + 3), f(y + 2.4), f(cw - 8)))
            x += cw
        y += ch; j += 1
    with p.clip(d):
        p.rect(x0, y0, x1 - x0, y1 - y0, dark, line=False)
        p.stroke("".join(beads), col, ch - 2)
        p.stroke("".join(lights), shade(col, .35), 1.3, .8)


def dots_d(pts):
    """round dots as zero-length strokes (draw with p.stroke(d, col, diameter)) -- much shorter than ovals"""
    return "".join("M%s,%sh0" % (f(x), f(y)) for x, y in pts)


def speckle(p, d, box, n, r, col, seed=1, op=1.0, rot=None):
    x0, y0, x1, y1 = box
    R = random.Random(seed)
    parts = []
    for _ in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        rr = r * R.uniform(.6, 1.3)
        parts.append(oval_d(x, y, rr, rr * R.uniform(.55, 1), R.uniform(0, 180) if rot is None else rot))
    with p.clip(d):
        p.path(" ".join(parts), col, line=False, opacity=op)


def rpoly_d(pts, r):
    """a polygon with its corners rounded (r: one radius or one per corner)"""
    n = len(pts)
    rs = r if isinstance(r, (list, tuple)) else [r] * n
    out = []
    for i in range(n):
        (px, py), (x, y), (nx_, ny_) = pts[i - 1][:2], pts[i][:2], pts[(i + 1) % n][:2]
        l1, l2 = math.hypot(x - px, y - py) or 1, math.hypot(nx_ - x, ny_ - y) or 1
        k = min(rs[i], l1 / 2, l2 / 2)
        a = (x + (px - x) * k / l1, y + (py - y) * k / l1)
        b = (x + (nx_ - x) * k / l2, y + (ny_ - y) * k / l2)
        out.append(("L" if out else "M") + "%s,%s Q%s,%s %s,%s" % (f(a[0]), f(a[1]), f(x), f(y), f(b[0]), f(b[1])))
    return " ".join(out) + " Z"


def soft_box(p, x, y, w, h, dx, dy, fill, r=10, top=None, side=None, t=.35, line=True):
    """t is unused (kept for callers). The silhouette (top + side) is one rounded outline, the top face is drawn
    clipped to it, so their shared back corner rounds as one."""
    top = top or shade(fill, .15); side = side or shade(fill, -.18)
    k = r * .3
    whole = rpoly_d([(x + k, y + k), (x + dx, y - dy), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w - k, y + h - k)], r * .7)
    p.path(whole, side, line=line)
    td = rpoly_d([(x + k, y + k), (x + dx, y - dy), (x + w + dx, y - dy), (x + w - k, y + k)], [r * .7, r * .7, 0, r * .7])
    with p.clip(whole):
        p.path(td, top, line=line)
    if line: p.path(whole, "none", line=outline(side) if line is True else line)
    fd = rect_d(x, y, w, h, r)
    p.path(fd, fill, line=line)
    return fd, td, whole


def quad_pt(Q, u, v):
    """Q = (front-left, front-right, back-right, back-left); u along the front (0..1), v from front (0) to back (1)"""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = Q
    fx, fy = ax + (bx - ax) * u, ay + (by - ay) * u
    kx, ky = dx + (cx - dx) * u, dy + (cy - dy) * u
    return fx + (kx - fx) * v, fy + (ky - fy) * v


def quad_cell(Q, u0, v0, u1, v1):
    return poly([quad_pt(Q, u0, v0), quad_pt(Q, u1, v0), quad_pt(Q, u1, v1), quad_pt(Q, u0, v1)])


def fringe(p, a, b, n, length, col, lean=0.0, w=2.6, seed=3):
    R = random.Random(seed)
    parts = []
    for i in range(n):
        t = (i + .5) / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        L = length * R.uniform(.85, 1.1)
        parts.append("M%s,%s Q%s,%s %s,%s" % (f(x), f(y), f(x + lean * L * .3 + R.uniform(-2, 2)), f(y + L * .5),
                                              f(x + lean * L + R.uniform(-2, 2)), f(y + L)))
    d = " ".join(parts)
    p.stroke(d, outline(col), w + 2)
    p.stroke(d, col, w)


def bubble(p, x, y, r, col="#dff1f8"):
    p.circle(x, y, r, col, line="#8fb6c6", width=1.8 if r > 6 else 1.4, opacity=.95)
    p.circle(x - r * .35, y - r * .35, max(1.2, r * .25), WHITE, line=False)


def smoke(p, x, y, h, w=6, col="#b5bbc2", sway=12, op=.75):
    pts = [(x, y), (x + sway * .6, y - h * .25), (x - sway * .3, y - h * .5), (x + sway, y - h * .75), (x + sway * .2, y - h)]
    d = smooth(pts, closed=False)
    p.stroke(d, col, w, op)
    return d


def key_l(p, L, fill, kind="modern", cap=None, bow=1.0):
    """a key, the bow's hole at (0, 0), the blade down +y to (0, L); bow scales the bow (1: the usual)"""
    ln = outline(fill)
    if kind == "modern":
        R = L * .22 * bow
        bc = R * .48
        W = L * .14
        y0 = bc + R * .82
        teeth = [(W / 2, y0), (W / 2, y0 + L * .06)]
        n = 5
        span = L - y0 - L * .16
        for i in range(n):
            yy = y0 + L * .08 + span * i / n
            dep = W * (.25 + .2 * ((i * 3) % 4) / 3)
            teeth += [(W / 2 - dep, yy + span / n * .35, 0), (W / 2 - dep, yy + span / n * .55, 0), (W / 2, yy + span / n * .9, 0)]
        blade = poly([(-W / 2, y0 - 4)] + [(x, y) for x, y, *_ in teeth] + [(W / 2 - W * .2, L - L * .06), (-W * .05, L), (-W / 2, L - L * .1)])
        p.path(blade, fill)
        p.stroke(seg(-W * .12, y0 + L * .04, -W * .12, L - L * .1), shade(fill, -.22), 2.2)
        bow = oval_d(0, bc, R, R * .9) + " " + oval_d(0, 0, R * .25, R * .25)
        if cap:
            eo(p, bow, cap)
            p.path(smooth([(-R * .7, bc + R * .55), (0, bc + R * .9), (R * .7, bc + R * .55)], closed=False), "none", line=shade(cap, -.25), width=2)
        else:
            eo(p, bow, fill)
        p.stroke(seg(-R * .55, bc - R * .5, -R * .2, bc - R * .72), shade(cap or fill, .5), 2.4, .9)
        p.rect(-W * .7, y0 - L * .035, W * 1.4, L * .05, fill, r=2, width=2.2)
    else:
        R = L * .17 * bow
        ring = oval_d(0, R * .55, R, R * 1.05) + " " + oval_d(0, R * .55, R * .55, R * .6)
        W = L * .07
        p.path(capsule_d((0, R * 1.5), (0, L), W, W), fill)
        bit = poly([(W * .3, L * .72), (W * 3.2, L * .72), (W * 3.2, L * .79), (W * 2.2, L * .79), (W * 2.2, L * .83), (W * 3.2, L * .83),
                    (W * 3.2, L * .95), (W * 1.6, L * .95), (W * 1.6, L * .89), (W * .3, L * .89)])
        p.path(bit, fill)
        eo(p, ring, fill)
        p.rect(-W * .9, R * 1.55, W * 1.8, L * .04, fill, r=2, width=2.2)
        p.rect(-W * .8, R * 1.55 + L * .07, W * 1.6, L * .03, fill, r=2, width=2.2)
        p.stroke(seg(-W * .18, R * 1.9, -W * .18, L * .97), shade(fill, .45), 1.8, .8)
    return ln


def zigzag_d(pts, step=6.0, amp=2.5):
    """a zigzag stitch along the closed polygon pts (overlock hem)"""
    out = []
    n = len(pts)
    k = 0
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i][:2], pts[(i + 1) % n][:2]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L
        m = max(1, int(L / step))
        for j in range(m):
            t = j / m
            s = amp if k % 2 else -amp
            out.append((x0 + (x1 - x0) * t + nx * s, y0 + (y1 - y0) * t + ny * s))
            k += 1
    return poly(out)


def plume_d(base, tip, w, jag=3.0, n=9, seed=0):
    """a fluffy feather plume from base to tip, w wide, its edges ragged"""
    R = random.Random(seed)
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    left, right = [], []
    for i in range(1, n):
        s = i / n
        hw = w / 2 * math.sin(math.pi * min(1, s * 1.15)) ** .6
        for side, lst in ((1, left), (-1, right)):
            j = (jag if i % 2 else -jag * .4) + R.uniform(-1, 1)
            o = side * (hw + j)
            lst.append((bx + ux * L * s + nx * o, by + uy * L * s + ny * o))
    return smooth([(bx, by)] + left + [(tx, ty)] + right[::-1], t=.7)


def feather_d(base, ang, L, w, bend=.08, jag=1.4, n=12, seed=0):
    """a long soft feather from base at angle ang (degrees, screen), L long, w wide, its shaft bent sideways by bend*L;
    returns (outline path, shaft path)"""
    R = random.Random(seed)
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    C = lambda s, o=0.0: (base[0] + ux * L * s + nx * (o + bend * L * math.sin(math.pi * s * .9)),
                          base[1] + uy * L * s + ny * (o + bend * L * math.sin(math.pi * s * .9)))
    left, right = [], []
    for i in range(1, n):
        s = i / n
        hw = w / 2 * (math.sin(math.pi * (.15 + s * .8)) ** .5)
        for side, lst in ((1, left), (-1, right)):
            j = (jag if i % 2 else -jag * .5) + R.uniform(-.6, .6)
            lst.append(C(s, side * (hw + j)))
    outline_ = smooth([C(0)] + left + [C(1.02)] + right[::-1], t=.8)
    shaft = smooth([C(s) for s in (0, .25, .5, .75, .92)], closed=False)
    return outline_, shaft
