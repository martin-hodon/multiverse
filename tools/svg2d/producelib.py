"""producelib.py -- shared builders for fruit and vegetables (fruit.py, vegetables.py), in core.py's look.

The item lies or stands on GY (a little above GROUND, like the sample apple), with a soft shadow under it.
  body(p, d, col, box)            a body: the path filled, its lower-right edge in shade (a crescent: the shape
                                  drawn again smaller, shifted up-left, in the base colour), a white gloss spot
  sweep(spine, widths)            outline points round a spine with half-widths (pods, bananas, roots, stalks)
  lumpy(cx, cy, rx, ry, n, amp)   an ellipse's points jittered (potatoes, ginger, quince)
  spiky(cx, cy, rx, ry, n, out)   an ellipse with pointed teeth (durian, burrs, calyx crowns)
  calyx(p, cx, cy, n, r, col)     a star of sepals seen from above and a little in front (tomato, strawberry)
  drupes(p, d, box, r, col)       little balls packed in a body (raspberry, blackberry, broccoli, cauliflower)
  dots(p, pts, r, col)            seeds, pores, eyes
  frond(p, base, tip, n, w, col)  a feathery leaf: a midrib with little leaflets (carrot, fennel)
  palmate(p, base, tip, w, col)   a lobed leaf (vine, currant, rhubarb)
  stripes(p, d, lines, col, w)    lines clipped to a body (marrow, watermelon, pumpkin ribs)
  citrus_half(p, cx, cy, r, ...)  a citrus fruit cut across: rind, pith, segments
"""
import math, random
from contextlib import contextmanager
from core import GROUND, STROKE, shade, outline, mix, smooth, ellipse_d, limb_d, leaf_d, rot_pts, f, poly

GY = 226
LEAF = "#5d9a3a"
STALK = "#6b4a2b"
WHITE = "#ffffff"


class Ell(str):
    """an ellipse's path that remembers it is an ellipse, so it can be written as a short <ellipse>"""


def ell(cx, cy, rx, ry, rot=0):
    e = Ell(ellipse_d(cx, cy, rx, ry, rot))
    e.geom = (cx, cy, rx, ry, rot)
    return e


def _el(d, extra=""):
    if isinstance(d, Ell):
        cx, cy, rx, ry, rot = d.geom
        tr = ' transform="rotate(%s %s %s)"' % (f(rot), f(cx), f(cy)) if rot else ""
        return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s"%s%s/>' % (f(cx), f(cy), f(rx), f(ry), tr, extra)
    return '<path d="%s"%s/>' % (d, extra)


def pathd(p, d, fill, line=True, width=STROKE, opacity=1.0):
    """Pic.path, but an ell() is written as an <ellipse>"""
    if isinstance(d, Ell):
        p.raw(_el(d, " " + p._attrs(fill, line, width, opacity)))
        return d
    return p.path(d, fill, line, width, opacity)


def clipd(p, d):
    """Pic.clip, the path kept once in the defs"""
    return clip_ref(p, _ref(p, d))


def stamp(p, d, pts, fill, line=False, width=1.6, opacity=1.0, transform=None):
    """the same small shape (d drawn round the origin) at many points: one def, a <use> each"""
    pid = _ref(p, d)
    tr = ' transform="%s"' % transform if transform else ""
    p.raw('<g %s%s>' % (p._attrs(fill, line, width, opacity), tr))
    p.raw("".join('<use href="#%s" x="%s" y="%s"/>' % (pid, f(x), f(y)) for x, y, *_ in pts))
    p.raw("</g>")


def circle_d(r):
    return "M%s,0 A%s,%s 0 1 0 %s,0 A%s,%s 0 1 0 %s,0 Z" % (f(-r), f(r), f(r), f(r), f(r), f(r), f(-r))


def oval(p, cx, cy, rx, ry, fill, rot=0, line=True, width=STROKE, opacity=1.0):
    """an ellipse as an SVG <ellipse> (Pic.blob's look, a tenth of its bytes)"""
    tr = ' transform="rotate(%s %s %s)"' % (f(rot), f(cx), f(cy)) if rot else ""
    p.raw('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s/>' % (f(cx), f(cy), f(rx), f(ry), p._attrs(fill, line, width, opacity, tr)))


def _ref(p, d):
    """put a path in the defs once; return its id (a body's outline is used three or four times)"""
    p._id += 1; pid = "p%d" % p._id
    p.defs.append(_el(d, ' id="%s"' % pid))
    return pid


def use(p, pid, fill, line=False, width=STROKE, opacity=1.0, transform=None):
    tr = ' transform="%s"' % transform if transform else ""
    p.raw('<use href="#%s" %s/>' % (pid, p._attrs(fill, line, width, opacity, tr)))


@contextmanager
def clip_ref(p, pid):
    p._id += 1; cid = "c%d" % p._id
    p.defs.append('<clipPath id="%s"><use href="#%s"/></clipPath>' % (cid, pid))
    p.raw('<g clip-path="url(#%s)">' % cid)
    yield
    p.raw("</g>")


def body(p, d, col, box, k=.9, off=(-.1, -.12), dark=-.2, gloss=.5, gloss_at=None, line=True):
    """fill d; a shade crescent at the lower right (dark: shade amount, None = flat); a gloss spot (opacity, 0 = none)"""
    cx, cy, rx, ry = box
    if not dark:
        p.path(d, col, line=line)
    else:
        pid = _ref(p, d)
        use(p, pid, col, line=outline(col) if line is True else line)
        with clip_ref(p, pid):
            use(p, pid, shade(col, dark))
            tx, ty = cx + off[0] * rx, cy + off[1] * ry
            use(p, pid, col, transform="translate(%s %s) scale(%s) translate(%s %s)" % (f(tx), f(ty), f(k), f(-cx), f(-cy)))
    if gloss:
        gx, gy = gloss_at or (cx - rx * .45, cy - ry * .5)
        oval(p, gx, gy, max(3, rx * .14), max(2, ry * .08), WHITE, rot=-40, line=False, opacity=gloss)
    return d


def sweep(spine, widths, ends=(True, True), t=1.0):
    """points of an outline round a spine (list of (x, y)), half-widths at each spine point; ends: pointed (corner)"""
    n = len(spine)
    # rebuild in order: left side forward, right side backward, with zero-width ends as single points
    side_l, side_r = [], []
    for i, (x, y) in enumerate(spine):
        a = spine[max(0, i - 1)]; b = spine[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        w = widths[i]
        if w <= 0.01:
            corner = (i == 0 and ends[0]) or (i == n - 1 and ends[1])
            pt = (x, y, 0) if corner else (x, y)
            side_l.append(pt); side_r.append(None)
        else:
            side_l.append((x + nx * w, y + ny * w)); side_r.append((x - nx * w, y - ny * w))
    return list(side_l) + [q for q in reversed(side_r) if q is not None]


def sweep_d(spine, widths, ends=(True, True), t=1.0):
    return smooth(sweep(spine, widths, ends), t=t)


def arc_spine(x0, y0, x1, y1, bow=0.0, n=9):
    """n points from (x0,y0) to (x1,y1) bowed sideways by bow * length (+ to the left of the direction)"""
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    return [(x0 + (x1 - x0) * s + nx * bow * L * math.sin(math.pi * s), y0 + (y1 - y0) * s + ny * bow * L * math.sin(math.pi * s))
            for s in (i / (n - 1) for i in range(n))]


def taper(n, w0, wmax, w1, at=.4, power=1.0):
    """n half-widths rising from w0 to wmax at `at`, falling to w1"""
    out = []
    for i in range(n):
        s = i / (n - 1)
        if s <= at: u = s / at if at else 1; w = w0 + (wmax - w0) * math.sin(u * math.pi / 2) ** power
        else: u = (s - at) / (1 - at); w = w1 + (wmax - w1) * math.cos(u * math.pi / 2) ** power
        out.append(w)
    return out


def lumpy(cx, cy, rx, ry, n=14, amp=.06, seed=1, rot=0):
    r = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + r.uniform(-amp, amp)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return rot_pts(pts, cx, cy, rot) if rot else pts


def spiky(cx, cy, rx, ry, n=24, out=.12, rot=0, phase=0):
    """teeth all round: alternating points on the ellipse (rounded) and out beyond it (corners)"""
    pts = []
    for i in range(2 * n):
        a = math.pi * i / n + phase
        k = 1 + out if i % 2 else 1
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a), 0) if i % 2 else (cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return rot_pts(pts, cx, cy, rot) if rot else pts


def calyx(p, cx, cy, n=5, r=24, col=LEAF, squash=.42, w=9, rot=0, droop=6, line=True):
    """a star of sepals seen from above-front: n pointed leaves round (cx, cy), flattened by squash"""
    for i in range(n):
        a = math.radians(rot + 360 * i / n - 90)
        tip = (cx + r * math.cos(a), cy + r * math.sin(a) * squash + droop * (1 + math.sin(a)) * .5)
        p.leaf((cx, cy), tip, w, col, bend=.08 * (1 if i % 2 else -1), line=line)


def dots(p, pts, r, col, line=False, opacity=1.0):
    for x, y in pts:
        p.circle(x, y, r, col, line=line, width=1.5, opacity=opacity)


def seed_dots(p, pts, rx, ry, col, rot_to=None, opacity=1.0):
    """small ellipse seeds; rot_to: a centre they point to (strawberry achenes, kiwi seeds point outwards)"""
    for x, y in pts:
        a = math.degrees(math.atan2(y - rot_to[1], x - rot_to[0])) if rot_to else 0
        oval(p, x, y, rx, ry, col, rot=a, line=False, opacity=opacity)


def grid_in(box, step, seed=0, jitter=.0, stagger=True):
    """points on a staggered grid over a box (cx, cy, rx, ry)"""
    cx, cy, rx, ry = box
    r = random.Random(seed)
    out = []
    y = cy - ry; row = 0
    while y <= cy + ry:
        x = cx - rx + (step / 2 if stagger and row % 2 else 0)
        while x <= cx + rx:
            out.append((x + r.uniform(-jitter, jitter) * step, y + r.uniform(-jitter, jitter) * step))
            x += step
        y += step * .87; row += 1
    return out


def inside(pt, box, k=1.0):
    cx, cy, rx, ry = box
    return ((pt[0] - cx) / (rx * k)) ** 2 + ((pt[1] - cy) / (ry * k)) ** 2 <= 1


def drupes(p, d, box, r, col, seed=0, gloss=True, dark=-.25, step=None):
    """balls packed over a body (clipped): each a circle in col with an outline, the lower-right ones darker"""
    cx, cy, rx, ry = box
    pid = _ref(p, d)
    use(p, pid, shade(col, dark), line=outline(col))
    groups = {}
    for x, y in grid_in((cx, cy, rx + r, ry + r), step or r * 1.75, seed, jitter=.08):
        dd = ((x - cx) / rx * .6 + (y - cy) / ry * .8)
        groups.setdefault(shade(col, -.18) if dd > .55 else (shade(col, .12) if dd < -.6 else col), []).append((x, y))
    cd = circle_d(r)
    with clip_ref(p, pid):
        for c, pts in groups.items():
            stamp(p, cd, pts, c, line=outline(col), width=1.6)
        if gloss:
            stamp(p, circle_d(max(1, r * .25)), [(x - r * .35, y - r * .35) for pts in groups.values() for x, y in pts], WHITE, opacity=.55)
    use(p, pid, "none", line=outline(col))


def stalk(p, a, b, w=6, col=STALK, w1=None):
    p.limb(a, b, w, w1 if w1 is not None else w * .75, col)


def frond(p, base, tip, n=6, w=14, col=LEAF, line=True):
    """a feathery leaf (carrot top, fennel): a thin midrib with pairs of narrow leaflets"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(tx), f(ty)), outline(col), 3.5)
    p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(tx), f(ty)), col, 1.8)
    sides = {1: [], -1: []}
    for i in range(n):
        s = .3 + .7 * i / n
        x, y = bx + ux * L * s, by + uy * L * s
        ww = w * (1.15 - .6 * i / n)
        for side in (1, -1):
            e = (x + (nx * side * .9 + ux * .55) * ww, y + (ny * side * .9 + uy * .55) * ww)
            a = math.degrees(math.atan2(e[1] - y, e[0] - x))
            cx, cy = (x + e[0]) / 2, (y + e[1]) / 2
            sides[side].append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" transform="rotate(%s %s %s)"/>' % (f(cx), f(cy), f(ww * .55), f(ww * .2), f(a), f(cx), f(cy)))
    for side, c in ((1, col), (-1, shade(col, -.12))):
        p.raw('<g %s>%s</g>' % (p._attrs(c, outline(col) if line else False, 2, 1.0), "".join(sides[side])))
    oval(p, tx + ux * w * .2, ty + uy * w * .2, w * .5, w * .2, col, rot=math.degrees(math.atan2(uy, ux)), line=outline(col) if line else False, width=2)


def palmate(p, base, tip, w, col=LEAF, lobes=5, vein=True, cut=.45):
    """a lobed leaf from base to tip: lobes spread fanwise, the middle the longest"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by)
    a0 = math.atan2(ty - by, tx - bx)
    spread = math.radians(62 if lobes >= 5 else 48)
    pts = []
    for i in range(lobes):
        a = a0 + spread * (i - (lobes - 1) / 2) / ((lobes - 1) / 2)
        ln = L * (1 - .28 * abs(i - (lobes - 1) / 2) / ((lobes - 1) / 2))
        tipp = (bx + ln * math.cos(a), by + ln * math.sin(a), 0)
        if i: # the notch between this lobe and the last
            am = a - spread / (lobes - 1)
            pts.append((bx + ln * cut * math.cos(am), by + ln * cut * math.sin(am)))
        side = math.radians(14)
        pts += [(bx + ln * .7 * math.cos(a - side), by + ln * .7 * math.sin(a - side)), tipp,
                (bx + ln * .7 * math.cos(a + side), by + ln * .7 * math.sin(a + side))]
    pts = [(bx, by, 0)] + pts
    d = p.shape(pts, col, t=.8)
    if vein:
        vc = shade(col, -.3)
        for i in range(lobes):
            a = a0 + spread * (i - (lobes - 1) / 2) / ((lobes - 1) / 2)
            ln = L * .75 * (1 - .28 * abs(i - (lobes - 1) / 2) / ((lobes - 1) / 2))
            p.stroke("M%s,%s L%s,%s" % (f(bx), f(by), f(bx + ln * math.cos(a)), f(by + ln * math.sin(a))), vc, 1.8)
    return d


def stripes(p, d, lines, col, w=6, opacity=1.0):
    """open paths (each a list of points, drawn smooth) clipped to d"""
    with clipd(p, d):
        for pts in lines:
            p.stroke(smooth(pts, closed=False), col, w, opacity)


def meridians(cx, cy, rx, ry, n, inset=.0, k=(-.9, .9)):
    """curved lines like a globe's meridians from the top to the bottom of an ellipse (ribs, stripes)"""
    out = []
    for i in range(n):
        u = k[0] + (k[1] - k[0]) * i / max(1, n - 1)
        out.append([(cx + rx * u * math.sin(math.pi * s) * (1 - inset), cy - ry + 2 * ry * s) for s in (j / 8 for j in range(9))])
    return out


def citrus_half(p, cx, cy, r, rind, pith, flesh, n=10, squash=.92):
    """a citrus cut across, the cut face to the viewer: rind ring, white pith, segments with pale membranes"""
    ry = r * squash
    oval(p, cx, cy, r, ry, rind)
    oval(p, cx, cy, r * .88, ry * .88, pith, line=False)
    oval(p, cx, cy, r * .8, ry * .8, flesh, line=False)
    mem = mix(pith, flesh, .25)
    for i in range(n):
        a = 2 * math.pi * i / n
        p.stroke("M%s,%s L%s,%s" % (f(cx), f(cy), f(cx + r * .8 * math.cos(a)), f(cy + ry * .8 * math.sin(a))), mem, 2.6)
    for i in range(n):  # a lighter fleck in each segment, the juice cells
        a = 2 * math.pi * (i + .5) / n
        oval(p, cx + r * .5 * math.cos(a), cy + ry * .5 * math.sin(a), r * .1, r * .05, shade(flesh, .25), rot=math.degrees(a), line=False)
    p.circle(cx, cy, r * .07, pith, line=False)


def pod(p, spine, widths, col, bumps=0, line=True, dark=-.2):
    """a pod along a spine; bumps: the peas/beans pressing through, as bulges in the widths"""
    d = sweep_d(spine, widths)
    p.path(d, col, line=line)
    with clipd(p, d):
        # the far half of the pod in shade: offset the outline down
        p.path(sweep_d([(x + 0, y + w * .55) for (x, y), w in zip(spine, widths)], widths), shade(col, dark), line=False)
        p.path(sweep_d([(x, y - w * .25) for (x, y), w in zip(spine, widths)], [w * .8 for w in widths]), col, line=False)
    p.path(d, "none", line=outline(col))
    return d


def shadow(p, cx, w, y=GY, h=None):
    p.shadow(cx, w, y=y, h=h)


def fit(p, k, cx=128, y=GY, dy=0):
    """a group scaled by k about (cx, y) (and moved dy): to bring a tall picture (long leaves) inside the box"""
    return p.group("translate(%s %s) scale(%s) translate(%s %s)" % (f(cx), f(y + dy), f(k), f(-cx), f(-y)))


def ruffle(cx, cy, rx, ry, n=28, amp=.06, rot=0, a0=0, a1=360):
    """an ellipse with a frilled edge (alternating in and out): lettuce, kale; a0..a1 the arc (an open arc closes on the centre)"""
    pts = []
    full = a1 - a0 >= 360
    for i in range(n + (0 if full else 1)):
        a = math.radians(a0 + (a1 - a0) * i / n)
        k = 1 + (amp if i % 2 else -amp)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    if not full: pts.append((cx, cy))
    return rot_pts(pts, cx, cy, rot) if rot else pts


def lobed_widths(m, n, r, waist=.66, grow=0.0):
    """half-widths along a spine (m points) for n round lobes in a row joined by pinched waists: each lobe a circle's
    profile (round ends), never narrower than waist * r between them (peanut shells, soy pods); grow: the last lobe fuller"""
    out = []
    h = 1 / (2 * n)
    for i in range(m):
        u = i / (m - 1)
        w = 0
        for k in range(n):
            c = h * (2 * k + 1)
            rk = r * (1 + grow * k / max(1, n - 1))
            w = max(w, rk * math.sqrt(max(0, 1 - ((u - c) / h) ** 2)))
        if h <= u <= 1 - h: w = max(w, waist * r)
        out.append(w)
    out[0] = out[-1] = 0
    return out
