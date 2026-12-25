"""treelib.py -- shared builders for whole trees, palms, shrubs and tree-like cacti (trees_a.py, trees_b.py), in core.py's look.

The tree stands on GROUND with a soft shadow; light comes from the upper left, so every crown and trunk carries a shade
crescent on its lower right and a lit patch upper left. Shapes are built once and reused (<use>), so a whole tree stays
a few KB.

  curve(ctrl, n)                       points along a smooth open curve through ctrl points (a branch's spine)
  loop(ctrl, n, seed, jit)             n roughly even points round a smooth closed curve through ctrl (a crown's rim)
  cloud_d(pts, round_)                 a rim of outward arcs through the points (the leafy scalloped crown edge)
  teeth_d(pts, out)                    a rim of outward teeth (needles, spiky foliage)
  crown(p, ctrl, col, ...)             a foliage mass: rim (cloud / teeth / smooth), shade crescent, lit patch, clump lines
  wood(p, tubes, col)                  trunk and limbs as one outlined, shaded body: tubes = [tube(ctrl, w0, w1, flare)]
  tiers(p, cx, top, bot, w0, w1, n, col)   a conifer's skirts of branches, top to bottom (spruce, fir, hemlock)
  pinnate(p, base, tip, w, col, ...)   a feather frond: rachis and comb of leaflets (date, coconut, cycad, fern)
  fan(p, c, r, a0, a1, col, ...)       a palmate fan leaf of pleated fingers (fan palms)
  strands(p, ...)                      hanging curtains of thin leafy shoots (weeping willow)
  balls(p, pts, r, col)                fruit / berries / cones as outlined dots with a gloss
  flowers(p, pts, r, col, eye)         little five-petal blossoms (stamped)
  leaves(p, kind, places, col, s)      leaves of one shape (oval, oak, maple, heart, fan, lance, palmate) at many places
  cluster(p, top, L, w, col, up)       a raceme / panicle / candle: a tapering bumpy cone hanging or standing
  inside(rim, n, seed, gap)            points spread inside a rim (where fruit or flowers sit in the crown)
"""
import math, random, re
from contextlib import contextmanager
from core import GROUND, STROKE, shade, outline, mix, smooth, f, poly, rot_pts, leaf_d
from producelib import oval, circle_d, use, clip_ref
from producelib import _ref as _ref0

G = GROUND
WHITE = "#ffffff"


_NUM = re.compile(r"-?\d+\.\d+")


def rnd(d):
    """a big shape's path with its numbers rounded to whole pixels (a third shorter, no visible change)"""
    return _NUM.sub(lambda m: str(int(round(float(m.group(0))))), d)


def _ref(p, d):
    """a path put in the defs once per picture (the same leaf / ball / blossom shape is shared by every call)"""
    cache = p.__dict__.setdefault("_tl_refs", {})
    if d not in cache: cache[d] = _ref0(p, d)
    return cache[d]


# ---- curves --------------------------------------------------------------------------------------------------------------
def _cr(p0, p1, p2, p3, t):
    t2, t3 = t * t, t * t * t
    return tuple(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3)
                 for a, b, c, d in zip(p0, p1, p2, p3))


def _dense(ctrl, closed, k=16):
    P = [(c[0], c[1]) for c in ctrl]
    n = len(P)
    out = []
    segs = n if closed else n - 1
    for i in range(segs):
        p0 = P[(i - 1) % n] if closed or i > 0 else P[0]
        p3 = P[(i + 2) % n] if closed or i + 2 < n else P[-1]
        for j in range(k):
            out.append(_cr(p0, P[i], P[(i + 1) % n], p3, j / k))
    if not closed: out.append(P[-1])
    return out


def resample(pts, n, closed=False):
    """n points evenly spaced along a dense polyline"""
    Q = pts + [pts[0]] if closed else pts
    acc = [0.0]
    for a, b in zip(Q, Q[1:]): acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = acc[-1] or 1
    out, j = [], 0
    m = n if closed else n - 1
    for i in range(n):
        s = total * i / m
        while j < len(acc) - 2 and acc[j + 1] < s: j += 1
        seg = (acc[j + 1] - acc[j]) or 1
        u = (s - acc[j]) / seg
        out.append((Q[j][0] + (Q[j + 1][0] - Q[j][0]) * u, Q[j][1] + (Q[j + 1][1] - Q[j][1]) * u))
    return out


def curve(ctrl, n=9):
    return resample(_dense(ctrl, False), n)


def loop(ctrl, n=14, seed=0, jit=.0):
    """n points round a closed smooth curve through ctrl, clockwise on screen; jit: random spacing (0..0.5)"""
    D = _dense(ctrl, True)
    pts = resample(D, n * 8, closed=True)
    r = random.Random(seed)
    out = []
    for i in range(n):
        k = int(round((i + (r.uniform(-jit, jit) if jit else 0)) * 8)) % len(pts)
        out.append(pts[k])
    # clockwise on screen (y down): signed area > 0
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(out, out[1:] + out[:1]))
    return out if a > 0 else out[::-1]


def ell_pts(cx, cy, rx, ry, n=12, rot=0, a0=0):
    pts = [(cx + rx * math.cos(a0 + 2 * math.pi * i / n), cy + ry * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]
    return rot_pts(pts, cx, cy, rot) if rot else pts


def centroid(pts):
    return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)


def cloud_d(pts, round_=.8, closed=True):
    """outward arcs between consecutive rim points (clockwise): the scalloped edge of a leafy crown.
    round_ 1: half circles; smaller: flatter bumps"""
    n = len(pts)
    d = "M%s,%s" % (f(pts[0][0]), f(pts[0][1]))
    segs = n if closed else n - 1
    for i in range(segs):
        (x0, y0), (x1, y1) = pts[i][:2], pts[(i + 1) % n][:2]
        c = math.hypot(x1 - x0, y1 - y0) / 2
        r = c / max(.2, min(1, round_))
        d += " A%s,%s 0 0 1 %s,%s" % (f(r), f(r), f(x1), f(y1))
    return d + (" Z" if closed else "")


def teeth_d(pts, out=6, seed=0, t=.4, jit=.3):
    """a rim with an outward tooth between each pair of points (needle foliage)"""
    r = random.Random(seed)
    n = len(pts)
    P = []
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i][:2], pts[(i + 1) % n][:2]
        L = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L          # outward for a clockwise rim
        o = out * (1 + r.uniform(-jit, jit))
        P.append((x0, y0))
        P.append(((x0 + x1) / 2 + nx * o, (y0 + y1) / 2 + ny * o, 0))
    return smooth(P, t=t)


# ---- the picture's parts ----------------------------------------------------------------------------------------------------
def shadow(p, cx=128, w=180, y=G):
    p.shadow(cx, w, y=y)


def crown(p, ctrl, col, n=14, edge="cloud", round_=.8, seed=1, jit=.25, dark=-.24, off=(7, 9), light=.16, lights=None,
          clumps=None, line=True, out=6, rim=None, width=STROKE, darkcol=None):
    """a foliage mass through ctrl (a rough outline, any order round). edge: cloud / teeth / smooth.
    The body is drawn in shade and the base colour over it shifted up-left by off, leaving a crescent of shade at the
    lower right; lights: [(cx, cy, rx, ry)] lit clouds (None: one at the upper left; [] none); clumps: [(cx, cy, w)]
    scalloped lines inside marking leaf masses. Returns (d, rim points)."""
    pts = rim or loop(ctrl, n, seed, jit)
    d = rnd(cloud_d(pts, round_) if edge == "cloud" else teeth_d(pts, out, seed) if edge == "teeth" else smooth(pts))
    pid = _ref(p, d)
    dk = darkcol or shade(col, dark)
    use(p, pid, dk, line=(outline(col) if line is True else line), width=width)
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    with clip_ref(p, pid):
        if off: use(p, pid, col, transform="translate(%s %s)" % (f(-off[0]), f(-off[1])))
        if lights is None:
            lights = [(x0 + (x1 - x0) * .32, y0 + (y1 - y0) * .26, (x1 - x0) * .2, (y1 - y0) * .14)]
        lc = shade(col, light)
        for (cx, cy, rx, ry) in lights:
            q = ell_pts(cx, cy, rx, ry, 7, a0=.3)
            a = sum(xa * yb - xb * ya for (xa, ya), (xb, yb) in zip(q, q[1:] + q[:1]))
            p.path(rnd(cloud_d(q if a > 0 else q[::-1], .9)), lc, line=False)
        for c in clumps or []:
            clump(p, *c, col=dk)
    return d, pts


def clump(p, cx, cy, w, col, n=3, width=2.4):
    """a scalloped line (the lower edge of a mass of leaves inside a crown): n bumps hanging down"""
    xs = [cx - w / 2 + w * i / n for i in range(n + 1)]
    d = "M%s,%s" % (f(xs[0]), f(cy - w * .08))
    for i in range(n):
        y = cy + (0 if 0 < i < n - 1 or n == 1 else -w * .04)
        d += " A%s,%s 0 0 0 %s,%s" % (f(w / n / 1.6), f(w / n / 1.6), f(xs[i + 1]), f(y if i < n - 1 else cy - w * .08))
    p.stroke(d, col, width)


def tube(ctrl, w0, w1, flare=0.0, n=None, flat=True, pow_=5):
    """outline points of a tapered limb along a smooth spine (base first): w0 -> w1 wide, flare: the foot widened by
    flare * w0 (a trunk's root swell); flat: the foot cut square (a trunk on the ground)"""
    if n is None:
        Ls = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ctrl, ctrl[1:]))
        n = max(3, min(7, int(Ls / 26) + 2 + (1 if flare else 0)))
    sp = curve(ctrl, n)
    L, R = [], []
    for i, (x, y) in enumerate(sp):
        a, b = sp[max(0, i - 1)], sp[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        s = i / (n - 1)
        w = (w0 + (w1 - w0) * s) / 2 + flare * w0 / 2 * (1 - s) ** pow_
        L.append((x - nx * w, y - ny * w)); R.append((x + nx * w, y + ny * w))
    if flat:
        L[0] = (*L[0], 0); R[0] = (*R[0], 0)
    return {"pts": L + R[::-1], "spine": sp, "w": (w0, w1)}


def wood(p, tubes, col, dark=-.28, band=.42, marks=None, line=True, width=STROKE):
    """trunk and limbs as one body: all outlines first, then all fills, so the joints merge; a shade band down the
    right side of each (clipped to the wood). marks(p): drawn inside the clip (bark patterns). Returns the def ids."""
    ids = [_ref(p, rnd(smooth(t["pts"], t=t.get("t", 1.0)))) for t in tubes]
    oc = outline(col) if line is True else line
    if line:
        p.raw('<g fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round">' % (oc, oc, f(width * 2)))
        p.raw("".join('<use href="#%s"/>' % i for i in ids)); p.raw("</g>")
    p.raw('<g fill="%s">' % col + "".join('<use href="#%s"/>' % i for i in ids) + "</g>")
    p._id += 1; cid = "c%d" % p._id
    p.defs.append('<clipPath id="%s">%s</clipPath>' % (cid, "".join('<use href="#%s"/>' % i for i in ids)))
    p.raw('<g clip-path="url(#%s)">' % cid)
    if band:
        for t in tubes:
            sp = t["spine"]; n = len(sp); w0, w1 = t["w"]
            pts = []
            for side in (0, 1):
                rng = range(n) if side == 0 else range(n - 1, -1, -1)
                for i in rng:
                    a, b = sp[max(0, i - 1)], sp[min(n - 1, i + 1)]
                    dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
                    nx, ny = -dy / l, dx / l
                    if ny > .3: nx, ny = -nx, -ny
                    w = (w0 + (w1 - w0) * i / (n - 1)) / 2
                    k = 1.6 if side == 0 else (1 - 2 * band)
                    pts.append((sp[i][0] + nx * w * k, sp[i][1] + ny * w * k))
            p.path(rnd(smooth(pts)), shade(col, dark), line=False)
    if marks: marks(p)
    p.raw("</g>")
    return ids


def trunk(p, x, top, wb, wt, col, lean=0, flare=.6, mid=None, **kw):
    """a single trunk from the ground at x to (x + lean, top); mid: (dx) a bow at mid height"""
    ctrl = [(x, G), (x + lean * .4 + (mid or 0), (G + top) / 2), (x + lean, top)]
    return wood(p, [tube(ctrl, wb, wt, flare)], col, **kw)


def tiers(p, cx, top, bot, w0, w1, n, col, droop=8, teeth=5, seed=1, dark=-.26, tooth=5, overlap=.45, lean=0, up=0,
          sag=.12, light=.12, line=True, width=STROKE):
    """a conifer's skirts of branches: n tiers from top to bot, half-widths w0 at the top tier .. w1 at the bottom;
    droop: how far the tips hang below the tier's foot; teeth: notches along each foot; up: tips turned up (fir)"""
    r = random.Random(seed)
    H = (bot - top)
    tiers_ = []
    for i in range(n):
        yb = top + H * (i + 1) / n
        ya = top if i == 0 else top + H * (i - overlap) / n
        s = (i + 1) / n
        w = w0 + (w1 - w0) * s ** .9
        x = cx + lean * (1 - s)
        tiers_.append((x, ya, yb, w))
    dk, lc = shade(col, dark), shade(col, light)
    for i in range(n - 1, -1, -1):
        x, ya, yb, w = tiers_[i]
        h = yb - ya
        k = max(3, teeth)
        foot = []
        for j in range(k + 1):
            u = j / k
            xx = x + w - 2 * w * u
            yy = yb + droop * (abs(1 - 2 * u)) ** 2 - sag * h * (1 - abs(1 - 2 * u))
            if 0 < j < k:
                foot.append((xx + r.uniform(-2, 2), yy + tooth * .9 + r.uniform(-1, 1.5), 0))
                foot.append((xx - w / k, yy - tooth * .3 + r.uniform(-1, 1)))
            elif j == 0: foot.append((x + w, yb + droop - up, 0)); foot.append((x + w - w / k, yb + droop * .7 - tooth * .3))
        foot.append((x - w, yb + droop - up, 0))
        side_r = [(x + w * .45, ya + h * .45), (x + w * .8, ya + h * .82)]
        side_l = [(x - w * .8, ya + h * .82), (x - w * .45, ya + h * .45)]
        pts = [(x, ya, 0)] + side_r + foot + side_l
        d = rnd(smooth(pts, t=.7))
        pid = _ref(p, d)
        use(p, pid, col, line=outline(col) if line is True else line, width=width)
        with clip_ref(p, pid):
            p.path(smooth([(x + 2, ya - 4), (x + w + 20, ya + h * .3), (x + w + 20, yb + droop + 10), (x - w * .1, yb + droop + 10),
                           (x + w * .12, ya + h * .55)], t=.6), dk, line=False)
            p.path(smooth([(x - 3, ya + h * .25), (x - w * .55, ya + h * .7), (x - w * .3, yb - 2)], t=.8), lc, line=False)
    return tiers_


# ---- fronds and leaves ------------------------------------------------------------------------------------------------------
def _qbez(a, c, b, s):
    return ((1 - s) ** 2 * a[0] + 2 * (1 - s) * s * c[0] + s * s * b[0], (1 - s) ** 2 * a[1] + 2 * (1 - s) * s * c[1] + s * s * b[1])


def pinnate_pts(base, tip, w, bow=-.15, n=11, ang=45, hang=.35, start=.08, shape=.25, both=True, comb=True):
    """outline of a feather frond: rachis from base to tip, bowed (+ up / left of travel), leaflets angled `ang` toward the
    tip and pulled down by `hang`; w: the longest leaflet"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    nx, ny = -(ty - by) / L, (tx - bx) / L
    c = ((bx + tx) / 2 + nx * bow * L, (by + ty) / 2 + ny * bow * L)
    left, right = [], []
    for i in range(n + 1):
        s = start + (1 - start) * i / n
        x, y = _qbez(base, c, tip, s)
        x2, y2 = _qbez(base, c, tip, min(1, s + .01))
        dx, dy = x2 - x, y2 - y; l = math.hypot(dx, dy) or 1
        ux, uy = dx / l, dy / l
        Ls = w * min(1, (s - start) / .22) * (1 - (1 - shape) * max(0, s - .35) / .65)
        for sd, acc in ((1, left), (-1, right)):
            if not both and sd < 0: continue
            px, py = -uy * sd, ux * sd
            ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            vx, vy = ux * ca + px * sa, uy * ca + py * sa
            vy += hang
            m = math.hypot(vx, vy) or 1
            tipx, tipy = x + vx / m * Ls, y + vy / m * Ls
            if comb:
                acc.append((x + px * 1.5, y + py * 1.5))
                acc.append((tipx, tipy, 0))
            else:
                acc.append((tipx, tipy))
    pts = [(bx, by, 0)] + left + [(tx, ty, 0)] + right[::-1]
    return pts


def pinnate(p, base, tip, w, col, bow=-.15, n=11, ang=45, hang=.35, width=2.2, rib=True, both=True, comb=True, start=.08):
    pts = pinnate_pts(base, tip, w, bow, n, ang, hang, start, both=both, comb=comb)
    d = rnd(poly(pts) if comb else smooth(pts))
    p.path(d, col, line=outline(col), width=width)
    if rib:
        (bx, by), (tx, ty) = base, tip
        L = math.hypot(tx - bx, ty - by) or 1
        nx, ny = -(ty - by) / L, (tx - bx) / L
        c = ((bx + tx) / 2 + nx * bow * L, (by + ty) / 2 + ny * bow * L)
        p.stroke("M%d,%d Q%d,%d %d,%d" % (bx, by, c[0], c[1], tx, ty), shade(col, -.38), 2)
    return d


def fan(p, c, r, a0, a1, col, n=12, split=.3, droop=0.0, width=2.2, folds=True, stalk=None):
    """a fan leaf: pleated fingers from c between angles a0..a1 (degrees, screen: -90 up); droop: tips sag (fraction)"""
    cx, cy = c
    pts = [(cx, cy, 0)]
    tips = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        sag = droop * r * (.4 + .6 * abs(math.cos(a)))
        tx, ty = cx + r * math.cos(a), cy + r * math.sin(a) + sag
        tips.append((tx, ty))
        if i > 0:
            am = math.radians(a0 + (a1 - a0) * (i - .5) / n)
            k = 1 - split
            pts.append((cx + r * k * math.cos(am), cy + r * k * math.sin(am) + sag * k))
        pts.append((tx, ty, 0))
    pts.append((cx, cy, 0))
    d = p.path(rnd(smooth(pts, t=.35)), col, line=outline(col), width=width)
    if folds:
        dk = shade(col, -.3)
        p.stroke(" ".join("M%d,%d L%d,%d" % (cx, cy, cx + (x - cx) * .8, cy + (y - cy) * .8) for x, y in tips[1:-1]), dk, 1.4)
    return d


def strand_d(x, y, L, w, sway=6):
    """a hanging shoot of leaves from (x, y) down L, w wide: a long narrow tapering blade"""
    pts = [(x - w * .4, y), (x + w * .4, y), (x + w * .5 + sway * .4, y + L * .45), (x + sway, y + L, 0),
           (x - w * .5 + sway * .5, y + L * .5)]
    return smooth(pts, t=.8)


# ---- small parts, stamped ----------------------------------------------------------------------------------------------------
def _dotd(pts):
    """zero-length segments at points: drawn with a round-capped stroke, each is a dot (the shortest way to write many)"""
    out, last = [], None
    for x, y, *_ in pts:
        x, y = round(x), round(y)
        out.append(("m%s,%sh0" % (f(x - last[0]), f(y - last[1]))) if last else "M%s,%sh0" % (f(x), f(y)))
        last = (x, y)
    return "".join(out)


def dots(p, pts, r, col, line=None, width=2.0, opacity=1.0):
    """round dots of radius r at points (one path; line: an outline colour drawn as a wider dot below)"""
    if not pts: return
    d = _dotd(pts)
    op = ' opacity="%s"' % f(opacity) if opacity < 1 else ""
    if line:
        pid = _ref(p, d)
        p.raw('<use href="#%s" stroke="%s" stroke-width="%s" stroke-linecap="round"%s/>' % (pid, line, f(2 * r + 2 * width), op))
        p.raw('<use href="#%s" stroke="%s" stroke-width="%s" stroke-linecap="round"%s/>' % (pid, col, f(2 * r), op))
    else:
        p.raw('<path d="%s" stroke="%s" stroke-width="%s" stroke-linecap="round"%s/>' % (d, col, f(2 * r), op))


def balls(p, pts, r, col, line=True, gloss=.55, width=2.0, dark=None):
    """fruit / berries / cones: outlined round dots, a shade crescent (dark) and a white gloss"""
    oc = outline(col) if line is True else line
    dots(p, pts, r, col, line=oc or None, width=width / 2 + .4)
    if dark:
        gid = _ref(p, "M%s,%s A%s,%s 0 0 1 %s,%s A%s,%s 0 0 0 %s,%s Z" % (f(r * .95), f(-r * .2), f(r), f(r), f(-r * .2), f(r * .97),
                                                                       f(r * .85), f(r * .85), f(r * .95), f(-r * .2)))
        p.raw('<g fill="%s">' % shade(col, dark) + "".join('<use href="#%s" x="%s" y="%s"/>' % (gid, f(x), f(y)) for x, y, *_ in pts) + "</g>")
    if gloss and r >= 3:
        dots(p, [(x - r * .38, y - r * .38) for x, y, *_ in pts], max(.9, r * .24), "#ffffff", opacity=gloss)


def flower_d(r, n=5, k=.45):
    """a little n-petalled blossom round the origin (scalloped)"""
    pts = ell_pts(0, 0, r * k * 1.4, r * k * 1.4, n, a0=-math.pi / 2)
    return cloud_d(pts, 1.0)


def flowers(p, pts, r, col, eye=None, n=5, line=True, width=1.6, rot=True):
    """blossoms stamped at points (eye: the centre's colour)"""
    pid = _ref(p, flower_d(r, n))
    oc = shade(col, -.45) if line is True else line
    rr = random.Random(len(pts))
    p.raw('<g fill="%s"%s>' % (col, ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (oc, f(width)) if line else ""))
    p.raw("".join('<use href="#%s" transform="translate(%d %d) rotate(%d)"/>' % (pid, round(x), round(y), round(rr.uniform(0, 72) if rot else 0))
                  for x, y, *_ in pts)); p.raw("</g>")
    if eye:
        eid = _ref(p, circle_d(max(1, r * .28)))
        p.raw('<g fill="%s">' % eye + "".join('<use href="#%s" x="%s" y="%s"/>' % (eid, f(x), f(y)) for x, y, *_ in pts) + "</g>")


def _leaf_shape(kind, s):
    """a leaf of a kind round the origin, its stalk at (0, 0), its tip at (0, -s)"""
    if kind == "oval": return leaf_d((0, 0), (0, -s), s * .55)
    if kind == "lance": return leaf_d((0, 0), (0, -s), s * .28)
    if kind == "round": return leaf_d((0, 0), (0, -s), s * .8, round_=.55)
    if kind == "heart":
        return smooth([(0, -s * .05, 0), (s * .28, s * .02), (s * .45, -s * .35), (s * .2, -s * .78), (0, -s, 0), (-s * .2, -s * .78),
                       (-s * .45, -s * .35), (-s * .28, s * .02)], t=.9)
    if kind == "oak":
        pts = [(0, 0, 0)]
        for y, w in [(-.12, .14), (-.22, .1), (-.34, .26), (-.46, .17), (-.58, .34), (-.7, .2), (-.82, .3), (-.94, .12)]:
            pts.append((w * s, y * s))
        pts.append((0, -s))
        pts += [(-x, y) for x, y in pts[-2:0:-1]]
        return smooth(pts, t=.9)
    if kind in ("maple", "palmate", "fig", "plane", "vine", "grape"):
        lobes = {"maple": [(-90, 1, .5), (-35, .85, .5), (35, .85, .5), (-145, .5, .55), (145, .5, .55)],
                 "plane": [(-90, 1, .55), (-35, .85, .6), (35, .85, .6), (-145, .45, .6), (145, .45, .6)],
                 "fig": [(-90, 1, .62), (-40, .88, .45), (40, .88, .45), (-130, .55, .5), (130, .55, .5)],
                 "palmate": [(-90, 1, .62), (-50, .9, .62), (-130, .9, .62), (-10, .65, .6), (-170, .65, .6)],
                 "vine": [(-90, 1, .78), (-35, .88, .8), (35, .88, .8), (-145, .6, .85), (145, .6, .85)],
                 "grape": [(-90, 1, 1.05), (-30, .92, 1.05), (30, .92, 1.05), (-150, .74, 1.1), (150, .74, 1.1)]}[kind]
        lobes.sort(key=lambda q: q[0] if q[0] > -180 else q[0] + 360)
        cy = -s * .42
        pts = []
        Ls = sorted(lobes, key=lambda q: (q[0] + 360 + 90) % 360)
        for i, (a, L, nk) in enumerate(Ls):
            a1 = math.radians(a)
            b = Ls[(i + 1) % len(Ls)]
            pts.append((s * .58 * L * math.cos(a1), cy + s * .58 * L * math.sin(a1)) + ((0,) if kind != "grape" else ()))
            am = (a + ((b[0] - a) % 360) / 2)
            am = math.radians(am)
            if abs(((b[0] - a) % 360)) > 100:   # the gap at the stalk
                pts.append((0, 0, 0))
            else:
                pts.append((s * .58 * nk * .7 * math.cos(am), cy + s * .58 * nk * .7 * math.sin(am)))
        return smooth(pts, t=.5)
    if kind == "fan":   # ginkgo: a wedge, notched in the middle
        return smooth([(0, 0, 0), (s * .46, -s * .72), (s * .38, -s * .94), (s * .1, -s * .9), (0, -s * .7, 0), (-s * .1, -s * .9),
                       (-s * .38, -s * .94), (-s * .46, -s * .72)], t=.8)
    if kind == "tulip":   # tulip tree: four lobes, the end cut square
        return smooth([(0, 0, 0), (s * .42, -s * .2), (s * .5, -s * .55, 0), (s * .3, -s * .62), (s * .34, -s * .98, 0), (0, -s * .86),
                       (-s * .34, -s * .98, 0), (-s * .3, -s * .62), (-s * .5, -s * .55, 0), (-s * .42, -s * .2)], t=.7)
    raise ValueError(kind)


def leaves(p, kind, places, col, s, line=True, width=1.6, vein=True):
    """leaves of one shape stamped at places [(x, y, angle)] (angle: where the tip points, degrees, 0 = up)"""
    pid = _ref(p, _leaf_shape(kind, s))
    oc = outline(col) if line is True else line
    p.raw('<g fill="%s"%s>' % (col, ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (oc, f(width)) if line else ""))
    p.raw("".join('<use href="#%s" transform="translate(%d %d) rotate(%d)"/>' % (pid, round(x), round(y), round(a)) for x, y, a in places))
    p.raw("</g>")
    if vein and s >= 12:
        vid = _ref(p, "M0,0 L0,%s" % f(-s * .78))
        p.raw('<g fill="none" stroke="%s" stroke-width="1.3" stroke-linecap="round">' % shade(col, -.35) +
              "".join('<use href="#%s" transform="translate(%d %d) rotate(%d)"/>' % (vid, round(x), round(y), round(a)) for x, y, a in places) + "</g>")


def edge(rim, every=2, out=0.0, seed=0, skip_below=None, jit=14):
    """leaf places along a crown's rim: every n-th rim point, pointing outward (for leaves() )"""
    r = random.Random(seed)
    cx, cy = centroid(rim)
    out_ = []
    for i, (x, y, *_) in enumerate(rim):
        if i % every: continue
        if skip_below is not None and y > skip_below: continue
        a = math.degrees(math.atan2(x - cx, -(y - cy))) + r.uniform(-jit, jit)
        out_.append((x + (x - cx) * out, y + (y - cy) * out, a))
    return out_


def inside(rim, n, seed=0, gap=14, shrink=.8, box=None):
    """n points spread inside the rim (shrunk toward its centre), at least `gap` apart (best effort)"""
    r = random.Random(seed)
    cx, cy = centroid(rim)
    poly_ = [(cx + (x - cx) * shrink, cy + (y - cy) * shrink) for x, y, *_ in rim]
    xs, ys = [q[0] for q in poly_], [q[1] for q in poly_]
    if box: xs, ys = [box[0], box[2]], [box[1], box[3]]
    def ins(x, y):
        c = False
        for (x0, y0), (x1, y1) in zip(poly_, poly_[1:] + poly_[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0): c = not c
        return c
    out = []
    for _ in range(4000):
        if len(out) >= n: break
        x, y = r.uniform(min(xs), max(xs)), r.uniform(min(ys), max(ys))
        if ins(x, y) and all(math.hypot(x - a, y - b) >= gap for a, b in out): out.append((x, y))
    return out


def cluster_pts(top, L, w, up=False, seed=0, lean=0):
    """the florets of a raceme / candle: [(x, y, size 0..2, back?)] from `top` along L, biggest at the top end"""
    x0, y0 = top
    sg = -1 if up else 1
    rr = random.Random(seed)
    m = max(4, int(L / (w * .3)))
    out = []
    for i in range(m):
        s = i / (m - 1)
        x, y = x0 + lean * s * s, y0 + sg * L * s
        k = 1 - .6 * s
        for side in (-1, 1):
            if s > .9 and side > 0: continue
            out.append((x + side * w * .26 * k + rr.uniform(-1, 1), y + rr.uniform(-1, 1) + side * w * .08,
                        2 if k > .75 else 1 if k > .5 else 0, (i + (side > 0)) % 2))
    return out


def clusters(p, specs, col, w, dark=-.2, line=True, stalk=None, up=False, eye=None):
    """racemes / panicles / candles: specs [(top, L)] or [(top, L, lean)], florets w wide at most, in two tones; drawn
    as a few dot paths in all (eye: a dot in each front floret)"""
    pts, st = [], []
    for i, sp in enumerate(specs):
        top, L = sp[0], sp[1]
        lean = sp[2] if len(sp) > 2 else 0
        st.append("M%d,%d l%d,%d" % (round(top[0]), round(top[1]), round(lean), round((-1 if up else 1) * L * .9)))
        pts += cluster_pts(top, L, w, up, seed=i * 7 + int(top[0]), lean=lean)
    if stalk: p.stroke(" ".join(st), stalk, 1.6)
    oc = outline(col) if line is True else line
    for back, c in ((1, shade(col, dark)), (0, col)):
        for sz in range(3):
            q = [t for t in pts if t[2] == sz and t[3] == back]
            dots(p, q, w * (.2, .27, .34)[sz], c, line=oc, width=1.1)
    if eye: dots(p, [t for t in pts if t[3] == 0 and t[2] > 0], w * .08, eye)


def cluster(p, top, L, w, col, up=False, seed=0, dark=-.2, line=True, lean=0, stalk=None, eye=None, **_):
    clusters(p, [(top, L, lean)], col, w, dark=dark, line=line, stalk=stalk, up=up, eye=eye)


def bark_lines(p, pts_list, col, width=1.8, opacity=1.0):
    """short strokes (fissures, rings, lenticels) given as point lists"""
    p.stroke(rnd(" ".join(smooth(q, closed=False) if len(q) > 2 else "M%s,%s L%s,%s" % (f(q[0][0]), f(q[0][1]), f(q[1][0]), f(q[1][1]))
                      for q in pts_list)), col, width, opacity)


def rings(spine, w, every=8, tilt=2, jit=0, seed=0):
    """short across-strokes along a trunk spine (palm leaf scars, bamboo nodes)"""
    r = random.Random(seed)
    sp = resample(_dense(spine, False), 60)
    acc, out, last = 0, [], 0
    for i in range(1, len(sp)):
        acc += math.hypot(sp[i][0] - sp[i - 1][0], sp[i][1] - sp[i - 1][1])
        if acc - last >= every:
            last = acc
            x, y = sp[i]
            a, b = sp[i - 1], sp[min(len(sp) - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
            nx, ny = -dy / l, dx / l
            ww = (w(i / len(sp)) if callable(w) else w) / 2 * .9
            t = tilt + r.uniform(-jit, jit)
            out.append([(x - nx * ww, y - ny * ww + t), (x, y + t * 1.6), (x + nx * ww, y + ny * ww + t)])
    return out


def masses(p, blobs, col, back=-.14, n=None, round_=.85, seed=0, jit=.25, clumps=True, lights=True, light=.16, edge_="cloud",
           out=6, line=True, dark=-.24, off=(6, 8), fringe=None, fine=False, flat=False):
    """a crown of several leaf masses, drawn in order (the first behind): blobs [(cx, cy, rx, ry)] or
    [(cx, cy, rx, ry, k)] with k a tone shift (negative darker; default: the first ones `back` darker). Returns rims."""
    rims = []
    for i, b in enumerate(blobs):
        cx, cy, rx, ry = b[:4]
        k = b[4] if len(b) > 4 else 0
        c = shade(col, k) if k < 0 else shade(col, k) if k > 0 else col
        nn = n or max(6, int((rx + ry) / (5 if fine else 8.5)))
        cl = [(cx - rx * .3, cy + ry * .35, rx * .5)] if clumps and rx > 26 else []
        li = None if lights else []
        rim = loop(ell_pts(cx, cy, rx, ry, 10), nn, seed + i, jit)
        if fringe:   # (kind, colour or None, size, every)
            fk, fc, fs, fe = fringe
            rim_leaves(p, rim, fk, fc or shade(c, -.12), fs, fe, seed=seed + i, skip_below=cy + ry * .5)
        if flat:   # (small masses: one path, no shading -- a fraction of the bytes)
            p.path(rnd(cloud_d(rim, round_) if edge_ == "cloud" else teeth_d(rim, out, seed + i)), c, line=outline(col) if line is True else line)
            rims.append(rim); continue
        crown(p, None, c, rim=rim, seed=seed + i, round_=round_, clumps=cl, lights=li,
              edge=edge_, out=out, line=line, dark=dark, off=off, light=light)
        rims.append(rim)
    return rims


def rim_leaves(p, rim, kind, col, s, every=2, seed=0, skip_below=None, sink=.35, line=True):
    """leaves set round a rim pointing outward, sunk into it by `sink` of their length -- draw BEFORE the crown so only
    their outer parts show, a fringe of the leaf's shape"""
    cx, cy = centroid(rim)
    pl = []
    for x, y, a in edge(rim, every, seed=seed, skip_below=skip_below):
        r_ = math.radians(a)
        pl.append((x - math.sin(r_) * s * sink, y + math.cos(r_) * s * sink, a))
    leaves(p, kind, pl, col, s, line=line, vein=False)


def palm_crown(p, top, fronds, col, w=22, n=12, ang=40, hang=.5, arch=.18, back=-.2, width=2.0):
    """feather fronds from the crown point `top`: fronds [(angle, length, sag)] (angle on screen, -90 straight up;
    sag: how far the tip falls, a fraction of the length), drawn in order, the first half `back` darker"""
    k = len(fronds)
    for i, (a, L, sag) in enumerate(fronds):
        r = math.radians(a)
        tip = (top[0] + L * math.cos(r), top[1] + L * math.sin(r) + L * sag)
        bow = arch if math.cos(r) < 0 else -arch
        c = shade(col, back) if i < k // 2 else col
        pinnate(p, top, tip, w, c, bow=bow, n=n, ang=ang, hang=hang, width=width)


def fan_d(r, spread, n=10, split=.3, droop=.12):
    """a fan blade round the origin pointing up (its stalk end at the origin): the outline and the fold lines"""
    pts, tips = [(0, 0, 0)], []
    for i in range(n + 1):
        u = i / n
        a = math.radians(-90 - spread + 2 * spread * u)
        sag = droop * r * abs(2 * u - 1) ** 1.5
        tx, ty = r * math.cos(a), r * math.sin(a) + sag
        tips.append((tx, ty))
        if i > 0:
            am = math.radians(-90 - spread + 2 * spread * (i - .5) / n)
            k = 1 - split
            pts.append((r * k * math.cos(am), r * k * math.sin(am) + sag * k))
        pts.append((tx, ty, 0))
    pts.append((0, 0, 0))
    return rnd(smooth(pts, t=.35)), " ".join("M0,0L%d,%d" % (x * .8, y * .8) for x, y in tips[1:-1])


def fan_crown(p, top, leaves_, col, r=34, n=10, back=-.2, stalk="#7a7a52", split=.3, droop=.12, spread=55, core=True):
    """fan leaves on stalks from `top`: leaves_ [(angle, stalk length)], each blade centred on its stalk's direction
    (one blade shape, stamped); a dark core behind them so the crown reads as one mass"""
    k = len(leaves_)
    Lm = max(L for _, L in leaves_)
    if core: oval(p, top[0], top[1] - Lm * .2, Lm + r * .45, Lm * .8 + r * .4, shade(col, -.32), line=outline(col))
    st = " ".join("M%d,%dL%d,%d" % (top[0], top[1], top[0] + L * math.cos(math.radians(a)), top[1] + L * math.sin(math.radians(a))) for a, L in leaves_)
    p.stroke(st, outline(stalk), 6); p.stroke(st, stalk, 3)
    bd, fd = fan_d(r, spread, n, split, droop)
    bid, fid = _ref(p, bd), _ref(p, fd)
    for i, (a, L) in enumerate(leaves_):
        rr = math.radians(a)
        tr = "translate(%d %d) rotate(%d)" % (top[0] + L * math.cos(rr), top[1] + L * math.sin(rr), a + 90)
        c = shade(col, back) if i < k // 2 else col
        p.raw('<use href="#%s" fill="%s" stroke="%s" stroke-width="2.2" stroke-linejoin="round" transform="%s"/>' % (bid, c, outline(col), tr))
        p.raw('<use href="#%s" fill="none" stroke="%s" stroke-width="1.4" transform="%s"/>' % (fid, shade(c, -.3), tr))


def compound_d(L, n, w, kind="round"):
    """a pinnate leaf pointing up from the origin, L long: n pairs of leaflets w long and a terminal one, one path"""
    out = []
    for i in range(n):
        y = -L * (.22 + .66 * i / max(1, n - 1))
        for sd in (1, -1):
            e = (sd * w * .85, y - w * .5)
            out.append(leaf_d((0, y), e, w * (.42 if kind == "round" else .32)))
    out.append(leaf_d((0, -L * .9), (0, -L - w * .7), w * (.42 if kind == "round" else .32)))
    return " ".join(out)


def compounds(p, places, col, L=30, n=4, w=9, kind="round", width=1.5):
    """pinnate leaves stamped at places [(x, y, angle)] (one def: leaflets + rachis)"""
    cache = p.__dict__.setdefault("_tl_refs", {})
    key = ("compound", col, L, n, w, kind, width)
    oc = outline(col)
    if key in cache: gid = cache[key]
    else:
        p._id += 1; gid = cache[key] = "g%d" % p._id
        p.defs.append('<g id="%s"><path d="M0,0 L0,%s" stroke="%s" stroke-width="3" stroke-linecap="round"/><path d="%s" fill="%s" stroke="%s" '
                      'stroke-width="%s" stroke-linejoin="round"/></g>' % (gid, f(-L), oc, compound_d(L, n, w, kind), col, oc, f(width)))
    p.raw("".join('<use href="#%s" transform="translate(%d %d) rotate(%d)"/>' % (gid, round(x), round(y), round(a)) for x, y, a in places))


def rim_compound(p, rim, col, L=30, every=3, n=4, w=9, seed=0, skip_below=None, kind="round", sink=.3):
    """pinnate leaves (ash, walnut, rowan) poking out of a rim; draw before the crown"""
    pl = []
    for x, y, a in edge(rim, every, seed=seed, skip_below=skip_below):
        r_ = math.radians(a)
        pl.append((x - math.sin(r_) * L * sink, y + math.cos(r_) * L * sink, a))
    compounds(p, pl, col, L, n, w, kind)


def pompoms(p, pts, r, col, tip=None):
    """fluffy powder-puff flowers (albizia, acacia): a fan of fine filaments from a little base, light at their tips"""
    d, dt = [], []
    for x, y, *_ in pts:
        for k in range(11):
            a = math.radians(-180 - 10 + k * 20)
            ex, ey = x + r * math.cos(a), y + 2 + r * .9 * math.sin(a)
            d.append("M%d,%dL%d,%d" % (x, y + 3, ex, ey)); dt.append((ex, ey))
    d = "".join(d)
    p.stroke(d, shade(col, -.35), 3.2); p.stroke(d, col, 1.8)
    dots(p, dt, 1.4, tip or shade(col, .5))


@contextmanager
def fit(p, k=.92, cx=128, y=G):
    """draw scaled by k about the foot (cx, y): a tree that would poke out of the frame"""
    with p.group("translate(%s %s) scale(%s) translate(%s %s)" % (f(cx), f(y), "%.3g" % k, f(-cx), f(-y))):
        yield


def stroke2(p, d, col, w, line=None, k=2.0):
    """a line with an outline (stems, strands, needles): one def drawn twice, wide in the dark and narrow in colour"""
    pid = _ref(p, d)
    p.raw('<use href="#%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (pid, line or outline(col), f(w + k * 1.6)))
    p.raw('<use href="#%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>' % (pid, col, f(w)))


def stamps(p, d, places, fill, line=None, width=1.6, extra=""):
    """one shape def at many places [(x, y, angle[, scale])]"""
    pid = _ref(p, d)
    p.raw('<g fill="%s"%s%s>' % (fill, ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (line, f(width)) if line else "", extra))
    p.raw("".join('<use href="#%s" transform="translate(%d %d)%s%s"/>' % (pid, q[0], q[1], " rotate(%d)" % q[2] if len(q) > 2 and q[2] else "",
                                                                         " scale(%s)" % f(q[3]) if len(q) > 3 else "") for q in places))
    p.raw("</g>")


TITLES = dict(l.split(" ", 1) for l in """acacia Umbrella thorn acacia
ailanthus Tree of heaven
albizia Persian silk tree
alder Alder
alluaudia Alluaudia (octopus tree)
apple Apple tree
araucaria Monkey puzzle tree
archaeopteris Archaeopteris
ash Ash
avocado Avocado tree
baldcypress Bald cypress
bamboo Bamboo
banana Banana plant
baobab Baobab
beech Beech
birch Silver birch
bougainvillea Bougainvillea
box Box (topiary)
cacao Cacao tree
calamites Calamites
cardon Cardón cactus
cedar Cedar of Lebanon
ceiba Silk floss tree
chamaerops Dwarf fan palm
cherry Cherry tree
chestnut Horse chestnut
citrus Orange tree
coconut Coconut palm
cotton Cotton plant
cryptomeria Japanese cedar
cycad Sago cycad
cypress Italian cypress
delonix Flame tree
douglas Douglas fir
dragon Dragon's blood tree
elder Elder
elm Elm
eucalyptus Eucalyptus
fanpalm California fan palm
fig Fig tree
fir Silver fir
fishtail Fishtail palm
ginkgo Ginkgo
grape Grapevine
hawthorn Hawthorn
hazel Hazel
hemlock Eastern hemlock
hibiscus Hibiscus
hornbeam Hornbeam
hydrangea Hydrangea
jacaranda Jacaranda
jackfruit Jackfruit tree
joshua Joshua tree
juniper Greek juniper
kiwi Kiwi vine
laburnum Laburnum
larch Larch
laurel Bay laurel
lepidodendron Lepidodendron
lilac Lilac
linden Lime (linden)
magnolia Southern magnolia
mango Mango tree
maple Norway maple
metasequoia Dawn redwood
mulberry Mulberry
oak Oak
oldman Old man cactus
oleander Oleander
olive Olive tree
opuntia Prickly pear
palm Date palm
papaya Papaya
paulownia Foxglove tree
pear Pear tree
persimmon Persimmon
pine Scots pine
plane London plane
plum Plum tree
podocarpus Yellowwood
pomegranate Pomegranate
ponytail Ponytail palm
poplar Lombardy poplar
redwood Coast redwood
rhododendron Rhododendron
robinia Black locust
rowan Rowan
saguaro Saguaro
sequoia Giant sequoia
spruce Norway spruce
teak Teak
tea Tea bush
thuja Arborvitae
trachycarpus Windmill palm
treefern Tree fern
tuliptree Tulip tree
walnut Walnut
washingtonia Mexican fan palm
willow Weeping willow
wollemia Wollemi pine
yew Yew
yucca Giant yucca""".splitlines())


def fan2_d(r, spread=70, n=12, split=.25, droop=.25, sag=.15):
    """a palmate fan blade, its stalk end at the origin, pointing up: whole to (1 - split) r, then n fingers whose tips
    splay out and hang (droop); the sides sag (sag). Returns the outline, the alternate pleats (wedges) and the folds."""
    k = 1 - split
    def at(u, rr, out=0.0):
        a = math.radians(-90 + spread * (2 * u - 1) * (1 + out))
        s = sag * r * abs(2 * u - 1) ** 1.6
        return rr * math.cos(a), rr * math.sin(a) + s * rr / r
    pts, pl, fo = [(0, 0, 0)], [], []
    for i in range(n):
        u0, u1, um = i / n, (i + 1) / n, (i + .5) / n
        a, b = at(u0, r * k), at(u1, r * k)
        tip = at(um, r * (1 - droop * .25), droop * .12 * (2 * um - 1))
        tip = (tip[0], tip[1] + droop * r * .12)
        if i == 0: pts.append(a + (0,))
        pts += [tip + (0,), b + (0,)]
        if i % 2: pl.append("M0,0L%d,%dL%d,%dZ" % (a[0], a[1], b[0], b[1]))
        m = at(um, r * k * .95)
        fo.append("M%d,%dL%d,%d" % (m[0] * .2, m[1] * .2, m[0], m[1]))
    pts.append((0, 0, 0))
    return rnd(smooth(pts, t=.3)), "".join(pl), "".join(fo)


def fans(p, top, specs, col, r=36, n=12, split=.25, droop=.25, spread=70, sag=.15, stalk="#8a8a5a", back=-.14, light=.12, width=1.8, sw=2.4):
    """fan-palm leaves on long stalks from `top`: specs [(angle, stalk length, x scale)] back to front (x scale < 1: the
    blade seen edge-on); each stalk drawn with its blade so sky shows between them"""
    oc, key = outline(col), ("fan", r, spread, n, split, droop, sag, col, width)
    cache = p.__dict__.setdefault("_tl_refs", {})
    if key not in cache:
        bd, pd, fd = fan2_d(r, spread, n, split, droop, sag)
        p._id += 1; cache[key] = "g%d" % p._id
        p.defs.append('<g id="%s"><path d="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"/><path d="%s" fill="#fff" opacity="%s"/>'
                      '<path d="%s" fill="none" stroke="#000" stroke-width="1" opacity=".22"/></g>' % (cache[key], bd, oc, f(width), pd, f(light * 1.4), fd))
    gid = cache[key]
    oc, so = outline(col), outline(stalk)
    m = len(specs)
    ends = [(top[0] + L * math.cos(math.radians(a)), top[1] + L * math.sin(math.radians(a))) for a, L, _ in specs]
    d = "".join("M%d,%dQ%d,%d %d,%d" % (top[0], top[1], (top[0] + ex) / 2, (top[1] + ey) / 2 + L * .08, ex, ey) for (ex, ey), (_, L, _) in zip(ends, specs))
    p.stroke(d, so, sw + 2.6); p.stroke(d, stalk, sw)
    for i, ((a, L, sx), (ex, ey)) in enumerate(zip(specs, ends)):
        c = shade(col, back * (1 - i / max(1, m - 1)))
        tr = "translate(%d %d) rotate(%d)%s" % (ex, ey, a + 90, " scale(%s 1)" % f(sx) if sx != 1 else "")
        p.raw('<use href="#%s" fill="%s" transform="%s"/>' % (gid, c, tr))


def keys(p, bunches, col, L=14, w=3.4, n=6, col2=None, twist=0.0, stalk="#6a6a3a", seed=0):
    """hanging bunches of winged keys (ash, tree of heaven): bunches [(x, y)]; each key a narrow paddle L long, its seed at
    the stalk end; twist: the wing given an S (tree of heaven); col2: every other key in a second tone"""
    t = twist * w
    d = rnd(smooth([(0, 0, 0), (w * .5, L * .22), (w * .45 + t, L * .55), (w * .55 - t * .5, L * .85), (0, L), (-w * .55 + t * .5, L * .85),
                    (-w * .45 - t, L * .55), (-w * .5, L * .22)], t=.7))
    r = random.Random(seed)
    pl, st = ([], []), []
    for x, y in bunches:
        st.append("M%d,%dl0,6" % (x, y - 4))
        for k in range(n):
            a = -50 + 100 * (k + .5) / n + r.uniform(-8, 8)
            pl[k % 2].append((x + r.uniform(-2, 2), y + 2 + r.uniform(0, 4), a))
    p.stroke("".join(st), stalk, 1.6)
    for grp, c in ((pl[0], col), (pl[1], col2 or shade(col, -.1))):
        stamps(p, d, grp, c, line=outline(col), width=1.2)
