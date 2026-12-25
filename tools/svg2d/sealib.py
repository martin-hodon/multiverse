"""sealib.py -- shared anatomy for the 2D sea creatures (sea_a.py, sea_b.py ...). Fish and whales in SIDE VIEW FACING
RIGHT, swimming in the middle of the frame (no ground shadow); sessile things (coral, anemone, starfish, urchin, crabs
on the bottom) on a strip of seabed. Everything inside x 6..250.

  Body(nose, tail, cy, h, ...)       a fish / whale / reptile body by its depth profile: .d (outline), .top(t) .bot(t)
                                     .mid(t) .x(t) (t = 0 at the snout, 1 at the tail base), .at(t, k) a point between
                                     the mid line (k=0) and the back (k=-1) / belly (k=1)
  tail(p, b, kind, L, H, col)        forked, lunate, emarginate, truncate, round, heterocercal, hypocercal, pointed
  fin(p, b, t0, t1, h, side, kind)   a median fin on the back (side=-1) or belly (side=1): tri, round, long, spiny,
                                     sail, falcate, finlets
  side_fin(p, base, tip, w, col)     a paired fin (pectoral / pelvic) on the body's side, with rays
  flukes(p, b, L, col)               a whale's tail flukes, in slight perspective (near lobe down, far lobe up)
  flipper(p, base, tip, w, col)      a paddle (whale, reptile, turtle)
  fish_face(p, b, ...)               the eye, mouth line, gill cover
  under(p, b, col, k), back(...)     countershading clipped to the body; bars(), spots(), scales(), lateral()
  mantle / arms (cephalopods), seg_body / jleg / claw (crustaceans), spiral_shell / cone_shell (molluscs),
  seabed(p) a strip of sand at the bottom
"""
import math, random
from core import GROUND, asset, shade, outline, mix, smooth, f, poly
from producelib import stamp, circle_d, oval, sweep_d, clipd
from flowerlib import slim

G = GROUND


FIT = "translate(128 128) scale(.953) translate(-128 -128)"   # the 256 box drawn into x, y 6..250


def sea(id_, title, note=None, fit=True):
    """register animals/sea/<id_> (its 3-D key creatures/sea/<id_>), slimmed; fit: the drawing shrunk into 6..250"""
    meta = {"note": note} if note else {}
    reg = asset("animals/sea/" + id_, title, three_d="creatures/sea/" + id_, **meta)
    def wrap(fn):
        def draw(p):
            if not fit: return fn(p)
            with p.group(FIT): fn(p)
        draw.__name__ = fn.__name__
        return reg(slim(draw))
    return wrap


def lerp(a, b, t):
    return a + (b - a) * t


# ---- the body ----------------------------------------------------------------------------------------------------------
class Body:
    """a body from the snout (t=0, at x=nose) to the tail base (t=1, at x=tail), its half-depth h at its deepest (t=tm).
    nose: the snout's roundness (0 a point, .3 blunt, .6 very blunt); ped: the tail stalk's half-depth / h;
    hump > 0 a higher back, belly > 0 a fuller belly; low: the snout's height (+ below the axis, - above);
    bend: the axis's sideways sway (a swimming S); n: points a side."""

    def __init__(self, nose, tail, cy, h, tm=.35, ped=.2, snout=.12, hump=0.0, belly=0.0, low=0.0, bend=0.0, n=12, power=1.0, upper=None, lower=None, tip=None):
        """upper / lower: a free depth profile instead of the fish one -- lists of (t, k), the back's / belly's distance
        from the axis in h; head, beak, neck and body in ONE outline (a dolphin's rostrum, a pliosaur's skull);
        tip: the snout tip's height offset from the axis (+ down)"""
        self.nose, self.tail, self.cy, self.h = nose, tail, cy, h
        self.upper, self.lower, self.tip = upper, lower, tip
        self.tm, self.ped, self.snout, self.hump, self.belly, self.low, self.bend, self.n, self.power = tm, ped, snout, hump, belly, low, bend, n, power

    def x(self, t):
        return lerp(self.nose, self.tail, t)

    def prof(self, t):
        if t <= self.tm:
            s = t / self.tm
            v = self.snout + (1 - self.snout) * math.sin(s * math.pi / 2) ** .8
        else:
            s = (t - self.tm) / (1 - self.tm)
            v = self.ped + (1 - self.ped) * ((1 + math.cos(s * math.pi)) / 2) ** self.power
        return v

    def axis(self, t):
        a = self.cy + self.bend * math.sin(t * math.pi * 1.4)
        return a + self.low * self.h * max(0, 1 - t / max(self.tm, .01)) ** 2

    @staticmethod
    def interp(prof, t):
        # a cubic Hermite through the knots (Catmull-Rom slopes): smooth, no flat steps at each knot
        n = len(prof)
        def slope(i):
            j0, j1 = max(0, i - 1), min(n - 1, i + 1)
            return (prof[j1][1] - prof[j0][1]) / ((prof[j1][0] - prof[j0][0]) or 1)
        for i in range(n - 1):
            (t0, k0), (t1, k1) = prof[i], prof[i + 1]
            if t <= t1:
                h = (t1 - t0) or 1
                u = (t - t0) / h
                m0, m1 = slope(i) * h, slope(i + 1) * h
                return (2 * u**3 - 3 * u**2 + 1) * k0 + (u**3 - 2 * u**2 + u) * m0 + (-2 * u**3 + 3 * u**2) * k1 + (u**3 - u**2) * m1
        return prof[-1][1]

    def top(self, t):
        if self.upper: return self.axis(t) - self.h * self.interp(self.upper, t)
        bump = math.sin(min(1, t / (self.tm * 1.6)) * math.pi) if t < self.tm * 1.6 else 0
        return self.axis(t) - self.h * self.prof(t) * (1 + self.hump * bump)

    def bot(self, t):
        if self.lower: return self.axis(t) + self.h * self.interp(self.lower, t)
        bump = math.sin(min(1, t / (self.tm * 2)) * math.pi) if t < self.tm * 2 else 0
        return self.axis(t) + self.h * self.prof(t) * (1 + self.belly * bump)

    def mid(self, t):
        return (self.top(t) + self.bot(t)) / 2

    def at(self, t, k=0.0):
        m = self.mid(t)
        return (self.x(t), m + k * ((self.bot(t) - m) if k > 0 else (m - self.top(t))))

    def pts(self):
        ts = [(i / self.n) ** 1.15 for i in range(self.n + 1)]
        top = [(self.x(t), self.top(t)) for t in ts]
        bot = [(self.x(t), self.bot(t)) for t in reversed(ts)]
        # the tail stalk ends in a soft rounded tip that tucks over the tail fin's root (no square seam)
        end = (self.x(1) - (self.bot(1) - self.top(1)) * .35, self.axis(1))
        nose = (self.x(0) + 1.5, self.axis(0) + (self.tip or 0))
        if self.upper: nose = (*nose, 0) if self.tip is not None else nose
        return [nose] + top[1:] + [end] + bot[1:-1]

    @property
    def d(self):
        return smooth(self.pts(), t=.9)

    def draw(self, p, col, width=3):
        p.path(self.d, col, width=width)

    def tail_base(self):
        return self.x(1), self.top(1), self.bot(1), self.axis(1)


# ---- fins ---------------------------------------------------------------------------------------------------------------
def rays(p, base, edge, col, width=1.2):
    p.stroke(" ".join("M%s,%s L%s,%s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])) for a, b in zip(base, edge)), col, width)


def tail(p, b, kind="forked", L=40, H=None, col="#888888", ray=True, up=0.0):
    """the caudal fin behind the body's tail base; drawn BEFORE the body. up: the tail's tilt (+ up)"""
    x, yt, yb, y = b.tail_base()
    H = H or L * .9
    hb = (yb - yt) / 2 * .8
    X = x + 10
    if kind == "forked":
        pts = [(X, y - hb), (x - L, y - H - up, 0), (x - L * .5, y, 0), (x - L, y + H - up, 0), (X, y + hb)]
    elif kind == "lunate":
        pts = [(X, y - hb), (x - L * .55, y - H * .5), (x - L, y - H - up, 0), (x - L * .55, y - H * .2), (x - L * .38, y, 0), (x - L * .55, y + H * .2), (x - L, y + H - up, 0), (x - L * .55, y + H * .5), (X, y + hb)]
    elif kind == "emarginate":
        pts = [(X, y - hb), (x - L, y - H - up, 0), (x - L * .82, y, 0), (x - L, y + H - up, 0), (X, y + hb)]
    elif kind == "truncate":
        pts = [(X, y - hb), (x - L * .6, y - H * .8 - up), (x - L, y - H - up, 0), (x - L * 1.02, y), (x - L, y + H - up, 0), (x - L * .6, y + H * .8 - up), (X, y + hb)]
    elif kind == "round":
        pts = [(X, y - hb), (x - L * .5, y - H * .85 - up), (x - L * .95, y - H * .45 - up), (x - L, y - up * .5), (x - L * .95, y + H * .45 - up), (x - L * .5, y + H * .85 - up), (X, y + hb)]
    elif kind == "heterocercal":       # the upper lobe long (shark, sturgeon)
        pts = [(X, y - hb), (x - L, y - H, 0), (x - L * .55, y - H * .2), (x - L * .45, y + H * .1, 0), (x - L * .5, y + H * .55, 0), (X, y + hb)]
    elif kind == "hypocercal":         # the lower lobe long (ichthyosaur's down-bent spine, mosasaur)
        pts = [(X, y - hb), (x - L * .5, y - H * .6, 0), (x - L * .45, y - H * .1, 0), (x - L * .55, y + H * .2), (x - L, y + H, 0), (X, y + hb)]
    elif kind == "flowing":            # a betta's veil
        pts = [(X, y - hb), (x - L * .6, y - H * .9), (x - L, y - H * .6), (x - L * 1.08, y + H * .1), (x - L, y + H * .8), (x - L * .55, y + H), (X, y + hb)]
    else:
        return None
    d = smooth(pts, t=.8)
    p.path(d, col)
    if ray:
        with clipd(p, d):
            n = 9
            edge = [(x - L * 1.1, y + (H + 6) * (-1 + 2 * i / (n - 1))) for i in range(n)]
            rays(p, [(x, y)] * n, edge, shade(col, -.22), 1.2)
        p.path(d, "none", line=outline(col))
    return d


def fin(p, b, t0, t1, h, side=-1, kind="tri", col="#888888", lean=.5, ray=True, n=None, inset=4, width=3):
    """a median fin along the back (side=-1) or the belly (side=1) between t0 and t1 (t0 nearer the snout).
    kinds: tri (tall in front, falling back), round, long (low, even), spiny (spines with scalloped membrane), sail
    (tall rounded flag), falcate (a shark's / dolphin's curved-back fin), adipose (a small fleshy lump)"""
    edge_y = b.top if side < 0 else b.bot
    k = n or {"spiny": 9, "long": 8}.get(kind, 7)
    base = [(b.x(lerp(t0, t1, i / k)), edge_y(lerp(t0, t1, i / k)) - side * inset) for i in range(k + 1)]
    L = abs(b.x(t1) - b.x(t0))
    edge = []
    for i in range(k + 1):
        u = i / k
        if kind == "tri":
            hh = h * (math.sin(min(1, u / .3) * math.pi / 2) if u < .3 else 1 - .75 * (u - .3) / .7)
        elif kind == "round":
            hh = h * math.sin(u * math.pi) ** .6
        elif kind == "long":
            hh = h * (.75 + .25 * math.sin(u * math.pi)) * (1 if 0 < u < 1 else .3)
        elif kind == "spiny":
            hh = h * (math.sin(min(1, u / .25) * math.pi / 2) if u < .25 else 1 - .45 * (u - .25) / .75) * (1 if i % 2 == 0 else .62)
        elif kind == "sail":
            hh = h * (math.sin(min(1, u / .2) * math.pi / 2) if u < .2 else 1 - .15 * (u - .2) / .8) * (1 if u < 1 else .2)
        elif kind == "falcate":
            hh = h * (u / .5 if u < .5 else (1 - u) / .5) ** .7
        elif kind == "adipose":
            hh = h * math.sin(u * math.pi) ** .5
        else:
            hh = h
        if i == 0 or i == k: hh = 0 if kind not in ("long",) else hh
        x, y = base[i]
        edge.append((x - lean * hh * (1 if kind != "falcate" else 0), y + side * (hh + inset)))
    if kind == "falcate":           # one curved blade: the leading edge convex, the tip swept back, the trailing edge concave
        x0, y0 = base[0]; x1, y1 = base[-1]
        tip = (x1 - L * .45 - h * lean, y0 + side * (h + inset))
        pts = [base[0], (x0 - L * .1, y0 + side * (h * .6 + inset)), (*tip, 0), (x1 - L * .05, y1 + side * (h * .3 + inset)), base[-1]]
        d = smooth(pts, t=.8)
        p.path(d, col, width=width)
        return d
    pts = [base[0]] + [((*e, 0) if kind == "spiny" and i % 2 == 0 and 0 < i < k else e) for i, e in enumerate(edge)][1:-1] + [base[-1]]
    pts = [(*base[0], 0)] + pts[1:-1] + [(*base[-1], 0)]
    d = smooth(pts, t=.55 if kind == "spiny" else .85)
    p.path(d, col, width=width)
    if ray:
        with clipd(p, d):
            rays(p, base[1:-1], [(e[0] - lean * 4, e[1] + side * 8) for e in edge[1:-1]], shade(col, -.22), 1.1)
        p.path(d, "none", line=outline(col), width=width)
    return d


def side_fin(p, base, tip, w, col, ray=True, round_=.55, bend=0.0, n=5):
    """a paired fin (pectoral, pelvic) on the side: a rounded fan from its base to its tip, rayed"""
    from core import leaf_d
    d = leaf_d(base, tip, w, bend, round_)
    p.path(d, col, width=2.4)
    if ray:
        bx, by = base; tx, ty = tip
        L = math.hypot(tx - bx, ty - by) or 1
        nx, ny = -(ty - by) / L, (tx - bx) / L
        with clipd(p, d):
            rays(p, [base] * n, [(tx + nx * w * .6 * (-1 + 2 * i / (n - 1)) + (tx - bx) * .2, ty + ny * w * .6 * (-1 + 2 * i / (n - 1)) + (ty - by) * .2) for i in range(n)], shade(col, -.22), 1.1)
        p.path(d, "none", line=outline(col), width=2.4)
    return d


def fish_face(p, b, eye_t=.1, eye_k=-.3, eye_r=5.0, iris="#1d1a18", ring="#e8d890", mouth=.6, mouth_k=.15, gill_t=.24, gill=True, mouth_col=None, ring_w=None):
    """the eye, the mouth line (mouth: its length as a fraction of the eye-to-snout distance) and the gill cover"""
    ex, ey = b.at(eye_t, eye_k)
    if gill:
        gx = b.x(gill_t)
        gt, gb = b.top(gill_t), b.bot(gill_t)
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(gx + 2), f(lerp(gt, gb, .12)), f(gx - b.h * .28), f(lerp(gt, gb, .55)), f(gx + 4), f(lerp(gt, gb, .9))), outline(mouth_col or "#555555"), 2)
    if mouth:
        nx, ny = b.at(0, mouth_k)
        L = (nx - ex) * mouth
        p.stroke("M%s,%s q%s,%s %s,%s" % (f(nx - 1), f(ny), f(-L * .5), f(1.5), f(-L), f(-1)), outline(mouth_col or "#555555"), 2)
    p.eye(ex, ey, eye_r, iris=iris, ring=ring)
    return ex, ey


def under(p, b, col, k=.25, t0=0.0):
    """countershading: the body below a line k of the way from the middle down (k<0: above the middle), clipped"""
    pts = [(b.x(t) + 4, b.mid(t) + k * (b.bot(t) - b.mid(t))) for t in (t0 + (1 - t0) * i / 8 for i in range(9))]
    d = smooth(pts + [(b.tail - 10, 256), (b.nose + 20, 256)], t=.6)
    p.path(d, col, line=False)


def back(p, b, col, k=-.4):
    """a darker back: the body above a line k (negative: above the middle), clipped"""
    pts = [(b.x(t) + 4, b.mid(t) + k * (b.mid(t) - b.top(t)) * -1) for t in (i / 8 for i in range(9))]
    d = smooth(pts + [(b.tail - 10, 0), (b.nose + 20, 0)], t=.6)
    p.path(d, col, line=False)


def bars(p, b, ts, col, w=8, k0=-1.2, k1=.5, slant=0.0, wave=0.0):
    """vertical bands across the body at the t's (k0..k1 their extent, -1 the back, 1 the belly), clipped by the caller"""
    ds = []
    for i, t in enumerate(ts):
        x = b.x(t)
        y0, y1 = b.at(t, k0)[1], b.at(t, k1)[1]
        ww = w if not isinstance(w, (list, tuple)) else w[i]
        ds.append(smooth([(x + ww / 2 + slant, y0 - 4), (x + ww / 2 + wave, (y0 + y1) / 2), (x + ww / 2 - slant, y1), (x - ww / 2 - slant, y1), (x - ww / 2 + wave, (y0 + y1) / 2), (x - ww / 2 + slant, y0 - 4)], t=.6))
    p.path(" ".join(ds), col, line=False)


def spots(p, b, n, r, col, k0=-1, k1=.4, t0=.05, t1=.95, seed=1, line=False, ry=None):
    rr = random.Random(seed)
    pts = []
    for _ in range(n):
        t = rr.uniform(t0, t1)
        pts.append(b.at(t, rr.uniform(k0, k1)))
    if ry:
        stamp(p, "M%s,0 A%s,%s 0 1 0 %s,0 A%s,%s 0 1 0 %s,0 Z" % (f(-r), f(r), f(ry), f(r), f(r), f(ry), f(-r)), pts, col, line=line, width=1.2)
    else:
        stamp(p, circle_d(r), pts, col, line=line, width=1.2)


def scales(p, b, col, step=9, t0=.22, t1=.95, width=1.2, k0=-1, k1=1):
    """rows of scale arcs (their open side to the head) over the body, clipped by the caller"""
    pts = []
    x = b.x(t0)
    row = 0
    while x > b.x(t1):
        t = (b.nose - x) / (b.nose - b.tail)
        y0, y1 = b.top(t), b.bot(t)
        y = y0 + (step / 2 if row % 2 else 0)
        while y < y1:
            pts.append((x, y))
            y += step
        x -= step * .8; row += 1
    r = step * .62
    stamp(p, "M0,%s A%s,%s 0 0 1 0,%s" % (f(-r), f(r), f(r), f(r)), pts, "none", line=col, width=width)


def lateral(p, b, col, k=-.15, t0=.24, t1=1.0, width=1.6, dash=None):
    pts = [b.at(lerp(t0, t1, i / 6), k) for i in range(7)]
    p.stroke(smooth(pts, closed=False), col, width)


def barbel(p, base, tip, col, w=2.6, bow=.2):
    (x0, y0), (x1, y1) = base, tip
    mx, my = (x0 + x1) / 2 + (y1 - y0) * bow, (y0 + y1) / 2 - (x1 - x0) * bow
    d = "M%s,%s Q%s,%s %s,%s" % (f(x0), f(y0), f(mx), f(my), f(x1), f(y1))
    p.stroke(d, outline(col), w + 2); p.stroke(d, col, w)


def teeth(p, pts, size=4, up=True, col="#f4f0e4"):
    """little triangle teeth along a jaw (up: pointing up from the lower jaw)"""
    s = -1 if up else 1
    d = " ".join("M%s,%s l%s,%s l%s,%s Z" % (f(x - size * .45), f(y), f(size * .45), f(s * size), f(size * .45), f(-s * size)) for x, y in pts)
    p.path(d, col, line=outline("#8a8070"), width=1.2)


# ---- whales and marine reptiles ----------------------------------------------------------------------------------------
def flukes(p, b, L=40, col="#606a78", H=None, up=0.0):
    """a whale's flukes, horizontal, seen a little from above: two broad lobes swept back and spread sideways, the
    near lobe below (bigger, in front), the far lobe above (in shade), a notch between them"""
    x, yt, yb, y = b.tail_base()
    H = H or L * .45
    hb = (yb - yt) / 2 + 1
    far = smooth([(x + 6, y - hb), (x - L * .45, y - H * .5 - up), (x - L, y - H * .8 - up, 0), (x - L * .8, y - H * .2 - up), (x - L * .55, y - up * .5, 0), (x + 6, y)], t=.8)
    p.path(far, shade(col, -.2))
    near = smooth([(x + 6, y - 3), (x - L * .55, y - up * .5, 0), (x - L * .82, y + H * .35 - up), (x - L * 1.02, y + H * 1.05 - up, 0), (x - L * .45, y + H * .6 - up), (x + 6, y + hb)], t=.8)
    p.path(near, col)


def flipper(p, base, tip, w, col, bend=-.1, round_=.5, width=3):
    from core import leaf_d
    d = leaf_d(base, tip, w, bend, round_)
    p.path(d, col, width=width)
    return d


# ---- cephalopods --------------------------------------------------------------------------------------------------------
def arm(p, base, pts, w0, w1, col, suckers=None, sucker_side=1, n=None):
    """a tapering arm from base through pts (a sweep), optional sucker dots along one side"""
    sp = [base] + list(pts)
    from producelib import arc_spine
    ws = [lerp(w0, w1, i / (len(sp) - 1)) for i in range(len(sp))]
    d = sweep_d(sp, ws, ends=(False, True))
    p.path(d, col, width=2.4)
    if suckers:
        dots = []
        for i in range(1, len(sp) - 1):
            (ax, ay), (bx, by) = sp[i - 1], sp[i + 1]
            L = math.hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / L, (bx - ax) / L
            ww = ws[i] * .62
            dots.append((sp[i][0] + nx * ww * sucker_side, sp[i][1] + ny * ww * sucker_side))
        stamp(p, circle_d(1.8), dots, suckers, line=outline(suckers), width=.8)
    return d


def curl(x, y, ang, L, k, n=8):
    """points of a curling arm: from (x, y) heading ang (deg), length L, curvature k (deg per step growing)"""
    pts = []
    a = math.radians(ang)
    step = L / n
    for i in range(n):
        a += math.radians(k * (i / n) ** 1.5 * 2)
        x += step * math.cos(a); y += step * math.sin(a)
        pts.append((x, y))
    return pts


# ---- crustaceans --------------------------------------------------------------------------------------------------------
def jleg(p, pts, w, col, width=2.4):
    """a jointed leg through pts (hip, knee, ..., tip), its segments tapered capsules"""
    for i in range(len(pts) - 1):
        ww = w * (1 - .18 * i)
        p.limb(pts[i], pts[i + 1], ww, ww * .8 if i < len(pts) - 2 else ww * .35, col, width=width)


def claw(p, base, tip, w, col, gape=18, width=3):
    """a crab's / lobster's claw (chela): the palm from base toward tip, a fixed finger and a moving finger with a gape"""
    bx, by = base; tx, ty = tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L; nx, ny = -uy, ux
    q = lambda s, o: (bx + ux * L * s + nx * o, by + uy * L * s + ny * o)
    a = math.radians(gape)
    palm = smooth([q(0, -w * .35), q(.25, -w * .55), q(.55, -w * .5), (*q(.62, -w * .1), 0), q(.6, w * .55), q(.3, w * .6), q(0, w * .35)], t=.8)
    # the moving finger (dactyl) above, the fixed finger below, curved toward each other
    dac = smooth([q(.5, -w * .45), (*q(1, -w * .05 - L * math.sin(a) * .45), 0), q(.78, -w * .15), q(.58, -w * .05)], t=.8)
    fix = smooth([q(.55, w * .5), (*q(1, w * .05), 0), q(.8, w * .05), q(.6, -w * .02)], t=.8)
    p.path(dac, col, width=width)
    p.path(palm, col, width=width)
    p.path(fix, col, width=width)
    return palm


def seg_body(p, spine, widths, col, rings=True, ring_col=None, width=3):
    """a segmented body (lobster tail, trilobite): a sweep along spine, lines across at each point"""
    d = sweep_d(spine, widths, ends=(True, True))
    p.path(d, col, width=width)
    if rings:
        out = []
        for i in range(1, len(spine) - 1):
            (ax, ay), (bx, by) = spine[i - 1], spine[i + 1]
            L = math.hypot(bx - ax, by - ay) or 1
            nx, ny = -(by - ay) / L, (bx - ax) / L
            x, y = spine[i]; w = widths[i] * .5 * .92
            out.append("M%s,%s Q%s,%s %s,%s" % (f(x + nx * w), f(y + ny * w), f(x - (bx - ax) / L * 3), f(y - (by - ay) / L * 3), f(x - nx * w), f(y - ny * w)))
        p.stroke(" ".join(out), ring_col or outline(col), 1.8)
    return d


# ---- shells -------------------------------------------------------------------------------------------------------------
def spiral_shell(p, cx, cy, R, col, turns=2.6, rib_col=None, ribs=24, stripes=None, k=.27, open_=True, line_w=3, rot=0.0, aperture_right=True):
    """a coiled (planispiral) shell seen from the side: the outer whorl R wide at its mouth, shrinking by e^(-k*2pi)
    a turn; ribs across the whorls (ammonite), or broad stripes (nautilus). Returns the outline d."""
    g = math.exp(-k * 2 * math.pi)            # the radius ratio a turn
    def r(th):                                  # th = 0 at the aperture, growing inward
        return R * math.exp(-k * th)
    sgn = 1 if aperture_right else -1
    def pt(th, rr):
        a = math.radians(rot) - th * sgn
        return cx + rr * math.cos(a), cy + rr * math.sin(a)
    N = int(turns * 24)
    outer = [pt(i * 2 * math.pi / 24, r(i * 2 * math.pi / 24)) for i in range(25)]
    d = smooth(outer[:24], t=1)
    p.path(d, col, width=line_w)
    with clipd(p, d):
        # each inner whorl's edge: the spiral at radius r(th + 2pi)
        sp = [pt(i * 2 * math.pi / 24, r(i * 2 * math.pi / 24 + 2 * math.pi) * 1.0) for i in range(N)]
        if stripes:                     # flame stripes from the outer edge part-way in, on the older half
            st = []
            for j in range(16):
                th = 1.0 + j * .4
                a0, a1 = pt(th, r(th) * 1.05), pt(th + .22, lerp(r(th), r(th + 2 * math.pi), .7))
                a2, a3 = pt(th + .36, lerp(r(th), r(th + 2 * math.pi), .7)), pt(th + .2, r(th) * 1.05)
                st.append(smooth([a0, a1, a2, a3], t=.5))
            p.path(" ".join(st), stripes, line=False)
        if rib_col:
            rb = []
            for j in range(int(turns * ribs)):
                th = j * 2 * math.pi / ribs
                rr0, rr1 = r(th), r(th + 2 * math.pi)
                if rr0 < R * .06: break
                a0, a1 = pt(th, rr0), pt(th + .08, rr1)
                rb.append("M%s,%s L%s,%s" % (f(a0[0]), f(a0[1]), f(a1[0]), f(a1[1])))
            p.stroke(" ".join(rb), rib_col, 1.6)
        p.stroke(smooth(sp, closed=False), outline(col), 2.4)
    return d


def cone_shell(p, base, tip, w0, w1, col, rings=10, ring_col=None, bands=None):
    """a straight conical shell (orthoceras) from its open base (w0 wide) to its tip (w1)"""
    (bx, by), (tx, ty) = base, tip
    sp = [(lerp(bx, tx, i / 6), lerp(by, ty, i / 6)) for i in range(7)]
    ws = [lerp(w0, w1, i / 6) for i in range(7)]
    d = sweep_d(sp, ws, ends=(False, True))
    p.path(d, col)
    with clipd(p, d):
        if bands:
            p.stroke(" ".join("M%s,%s L%s,%s" % (f(lerp(bx, tx, u)), f(lerp(by, ty, u) - 40), f(lerp(bx, tx, u) + 10), f(lerp(by, ty, u) + 40)) for u in (i / 9 + .05 for i in range(9))), bands, 5)
        rs = []
        for i in range(1, rings):
            u = i / rings
            x, y = lerp(bx, tx, u), lerp(by, ty, u)
            w = lerp(w0, w1, u) / 2 + 2
            L = math.hypot(tx - bx, ty - by)
            nx, ny = -(ty - by) / L, (tx - bx) / L
            ux, uy = (tx - bx) / L, (ty - by) / L
            rs.append("M%s,%s Q%s,%s %s,%s" % (f(x + nx * w), f(y + ny * w), f(x + ux * 4), f(y + uy * 4), f(x - nx * w), f(y - ny * w)))
        p.stroke(" ".join(rs), ring_col or outline(col), 1.6)
    p.path(d, "none", line=outline(col))
    return d


# ---- the bottom ---------------------------------------------------------------------------------------------------------
SAND = "#e0cc98"


def seabed(p, y=G - 10, col=SAND, x0=10, x1=246, pebbles=True, seed=2):
    d = smooth([(x0, G + 6, 0), (x0 + 6, y + 4), (64, y - 2), (128, y + 2), (196, y - 3), (x1 - 6, y + 3), (x1, G + 6, 0)], t=.8)
    p.path(d, col, width=2.4)
    if pebbles:
        rr = random.Random(seed)
        stamp(p, "M-4,0 A4,2.6 0 1 0 4,0 A4,2.6 0 1 0 -4,0 Z", [(rr.uniform(x0 + 20, x1 - 20), rr.uniform(y + 8, G + 2)) for _ in range(6)], shade(col, -.15), line=False)
    return d


# ---- assembled bodies (sea_a, sea_b) ----------------------------------------------------------------------------------
def sfin(p, b, base, tip, w, col, **kw):
    """a paired fin, its base pulled inside the body if it was placed outside (the tip moved with it)"""
    x, y = base
    t = min(1, max(0, (b.nose - x) / (b.nose - b.tail)))
    lo, hi = b.top(t) + 6, b.bot(t) - 5
    dy = (lo - y) if y < lo else (hi - y) if y > hi else 0
    return side_fin(p, (x, y + dy), (tip[0], tip[1] + dy), w, col, **kw)


def paint(p, b, col, belly=None, k=.25, dark=None, dk=-.35, then=None):
    """the body, its back darkened and belly lightened (clipped), then whatever else is clipped to it, re-outlined"""
    p.path(b.d, col)
    with clipd(p, b.d):
        if dark: back(p, b, dark, dk)
        if belly: under(p, b, belly, k)
        if then: then()
    p.path(b.d, "none", line=outline(col))


def whale(p, b, col, belly=None, k=.3, then=None, fl=44, flH=None, fl_up=0.0, dors=None, flip=None, flip_col=None, eye=None, eye_r=3.4):
    """a cetacean: flukes and the far flipper behind, the body (countershaded), the dorsal fin, the near flipper, eye.
    dors=(t0, t1, h, kind); flip=(base, tip, w)"""
    flukes(p, b, fl, col, flH, fl_up)
    if dors:
        fin(p, b, dors[0], dors[1], dors[2], -1, dors[3] if len(dors) > 3 else "falcate", col, lean=dors[4] if len(dors) > 4 else .5, ray=False)
    paint(p, b, col, belly, k, then=then)
    if flip:
        flipper(p, flip[0], flip[1], flip[2], flip_col or col, bend=flip[3] if len(flip) > 3 else -.1)
    if eye:
        p.eye(*eye, eye_r)


def eel_body(p, spine, w, col, fin_col, fin_w=7, belly=None, back_col=None, then=None, head_w=None, dorsal=.3, anal=.5, taper=.8, belly_k=.62):
    """a long round eel body along the spine (head at spine[0], the body running off to the left); a dorsal fin along
    the back from `dorsal` (0..1 of the length) and an anal fin under it from `anal`, both running round the pointed
    tail; belly: a pale strip along the underside only; back_col: a darker back"""
    n = len(spine)
    ws = [w * (.62 + .38 * min(1, i / 2)) * (1 - taper * (i / (n - 1)) ** 1.6) for i in range(n)]
    ws[0] = head_w or w * .7
    ws[-1] = 2
    norms = []
    for i in range(n):
        (ax, ay), (bx, by) = spine[max(0, i - 1)], spine[min(n - 1, i + 1)]
        L = math.hypot(bx - ax, by - ay) or 1
        nx, ny = -(by - ay) / L, (bx - ax) / L
        if ny > 0: nx, ny = -nx, -ny                       # the normal pointing up (the back)
        norms.append((nx, ny))
    tx, ty = spine[-1]; ux, uy = tx - spine[-2][0], ty - spine[-2][1]; ul = math.hypot(ux, uy) or 1
    tip = (tx + ux / ul * 14, ty + uy / ul * 14, 0)
    def finpts(u0, side):
        i0 = max(1, int(u0 * (n - 1)))
        inner = [(spine[i][0] + norms[i][0] * side * (ws[i] / 2 - 3), spine[i][1] + norms[i][1] * side * (ws[i] / 2 - 3)) for i in range(i0, n)]
        outer = []
        for i in range(i0, n):
            ramp = min(1, (i - i0 + .5) / 1.5)
            h = ws[i] / 2 + fin_w * ramp
            outer.append((spine[i][0] + norms[i][0] * side * h, spine[i][1] + norms[i][1] * side * h))
        return smooth([(*inner[0], 0)] + outer + [tip] + inner[::-1][:-1], t=.8)
    if anal is not None: p.path(finpts(anal, -1), shade(fin_col, -.08), width=2.2)
    if dorsal is not None: p.path(finpts(dorsal, 1), fin_col, width=2.2)
    d = sweep_d(spine, ws, ends=(True, True))
    p.path(d, col)
    with clipd(p, d):
        if back_col:
            p.path(sweep_d([(x + nx * ww * .3, y + ny * ww * .3) for (x, y), (nx, ny), ww in zip(spine, norms, ws)], [ww * .5 for ww in ws], ends=(True, True)), back_col, line=False)
        if belly:
            p.path(sweep_d([(x - nx * ww * belly_k, y - ny * ww * belly_k) for (x, y), (nx, ny), ww in zip(spine, norms, ws)], [ww * .6 for ww in ws], ends=(True, True)), belly, line=False)
        p.stroke(smooth([(x + nx * ww * .22, y + ny * ww * .22) for (x, y), (nx, ny), ww in list(zip(spine, norms, ws))[1:-2]], closed=False), shade(col, .18), 2.2)
        if then: then(d)
    p.path(d, "none", line=outline(col))
    return d


def tentacles(p, x, y, n, L, col, spread=50, ang=10, w=5, seed=1):
    rr = random.Random(seed)
    for i in range(n):
        a = ang - spread / 2 + spread * i / max(1, n - 1)
        pts = curl(x, y, a, L * rr.uniform(.8, 1.1), rr.uniform(-20, 30), 6)
        arm(p, (x, y), pts, w, 1.4, shade(col, -.12 if i % 2 else 0))


ROCK = "#8a8a84"


def rock(p, x0=24, x1=232, top=176, col=ROCK, y=G + 4):
    """a low shore rock (for seals, sea lions, walrus) with a darker underside and a crack or two"""
    d = smooth([(x0, y, 0), (x0 + 8, top + 22), (x0 + 40, top + 4), (128, top), (x1 - 40, top + 6), (x1 - 6, top + 24), (x1, y, 0)], t=.8)
    p.path(d, col)
    with clipd(p, d):
        p.path(smooth([(x0, top + 34), (128, top + 26), (x1, top + 34), (x1, 256), (x0, 256)], t=.6), shade(col, -.15), line=False)
        p.stroke("M%s,%s l10,14 l-4,10 M%s,%s l-8,12" % (f(x0 + 50), f(top + 10), f(x1 - 60), f(top + 12)), shade(col, -.3), 1.8)
    p.path(d, "none", line=outline(col))
    return d


def pinniped(p, b, col, belly=None, k=.35, then=None, hind=40, hind_col=None):
    """a seal's / sea lion's body: the hind flippers spread behind the tail (a far one in shade), then the body"""
    x, yt, yb, y = b.tail_base()
    hc = hind_col or shade(col, -.12)
    p.path(smooth([(x + 6, y - 4), (x - hind * .5, y - hind * .5), (x - hind, y - hind * .55, 0), (x - hind * .8, y - hind * .1), (x - hind * .3, y + 2)], t=.8), shade(hc, -.15), width=2.6)
    p.path(smooth([(x + 6, y + 4), (x - hind * .5, y + hind * .25), (x - hind, y + hind * .35, 0), (x - hind * .85, y - hind * .05), (x - hind * .3, y - 2)], t=.8), hc, width=2.6)
    paint(p, b, col, belly, k, then=then)


def whiskers(p, x, y, n=5, L=18, col="#f0ece0", up=-.4):
    p.stroke(" ".join("M%s,%s q%s,%s %s,%s" % (f(x), f(y + i * 2), f(L * .5), f(up * 6 + i * 1.5), f(L), f(up * 4 + i * 4)) for i in range(n)), col, 1.2)
