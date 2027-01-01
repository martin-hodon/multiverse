"""buglib.py -- shared anatomy for the 2D "others": insects, spiders and other small creeping things, reptiles and
amphibians (others_a.py, others_b.py, others_c.py ...). Everything inside x 6..250.

VIEWS (keep them, so the set reads as one):
  - insects, spiders, worms, reptiles, amphibians: SIDE VIEW FACING RIGHT, standing on GROUND with a shadow, drawn LARGE
    (an insect fills the frame like a mammal does -- icons, not to scale)
  - butterflies and moths: TOP VIEW, wings spread, body upright in the middle (lep()); a dragonfly the same; flat things
    best known from above (bedbug, centipede) may use top view too -- say so in the note

  bug(id, title, note)                    register animals/others/<id> (3-D key creatures/others/<id>), slimmed
  cr_pts(pts, k)                          points sampled along a smooth open curve through pts
  Tube(spine, widths)                     a body along a spine (snake, lizard, worm, abdomen, caterpillar): .d outline,
                                          .at(s, k) a point (s 0..1 along, k -1..1 across: +1 the side facing down at
                                          the middle), .ang(s) direction in degrees; bands/rings/blotches/stripe/scales on it
  mirrored(p)                             what is drawn inside is drawn again mirrored about x=128 (one copy, a <use>)

  insects:  jleg / Legs (six jointed legs, far set shaded), antenna(kind: thread, club, elbow, beads, feather, fan,
            bristle), wing (membrane with veins), ceye (compound eye), elytra_d / beetle() (a whole side-view beetle),
            seg_abdomen (banded, ringed), lep() (butterfly / moth top view: fore- and hindwing shapes, patterns clipped,
            body, antennae), lep_body()
  spiders:  spider_leg, eight_legs
  reptiles: lizard() (side view lizard / salamander / croc on Tube + sprawl legs), sprawl (a leg with toes),
            snake() (an undulating side-view snake: belly scales, head), dome_shell (tortoise)
  amphibia: frog() (a sitting frog, side view), gills (axolotl)
"""
import math
from contextlib import contextmanager
from core import GROUND, asset, shade, outline, mix, smooth, f, poly, leaf_d, limb_d, rot_pts, ellipse_d
from producelib import stamp, circle_d, oval, sweep_d, sweep, clipd, _ref, use, clip_ref
from flowerlib import slim

G = GROUND
WHITE = "#ffffff"
GLASS = "#e8f0f4"          # a clear wing's membrane


FIT = "translate(128 128) scale(.953) translate(-128 -128)"   # the 256 box drawn into x, y 6..250


def bug(id_, title, note=None, fit=True):
    """register animals/others/<id_> (3-D key creatures/others/<id_>), slimmed; fit: the drawing shrunk into 6..250"""
    meta = {"note": note} if note else {}
    reg = asset("animals/others/" + id_, title, three_d="creatures/others/" + id_, **meta)
    def wrap(fn):
        def draw(p):
            if not fit: return fn(p)
            with p.group(FIT): fn(p)
        draw.__name__ = fn.__name__
        return reg(slim(draw))
    return wrap


def lerp(a, b, t):
    return a + (b - a) * t


def lp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


# ---- curves ---------------------------------------------------------------------------------------------------------------
def cr_pts(pts, k=6):
    """k points a segment along the Catmull-Rom curve through pts (open), the last point included"""
    P = [(q[0], q[1]) for q in pts]
    n = len(P)
    out = []
    for i in range(n - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(n - 1, i + 2)]
        for j in range(k):
            t = j / k
            t2, t3 = t * t, t * t * t
            out.append(tuple(.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2
                                   + (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    out.append(P[-1])
    return out


def open_d(pts, t=1.0):
    return smooth(pts, closed=False, t=t)


class Tube:
    """a body round a spine. spine: control points; widths: a half-width per control point (or a function of s).
    k points a segment are sampled; ends: pointed ends (a zero width there gives a corner)"""

    def __init__(self, spine, widths, k=4, ends=(True, True), t=1.0):
        S = cr_pts(spine, k)
        m = len(S)
        if callable(widths):
            W = [widths(i / (m - 1)) for i in range(m)]
        else:
            W = []
            for i in range(len(spine) - 1):
                for j in range(k): W.append(lerp(widths[i], widths[i + 1], j / k))
            W.append(widths[-1])
        self.S, self.W = S, W
        # cumulative length (s is by length)
        L = [0.0]
        for i in range(1, m): L.append(L[-1] + math.hypot(S[i][0] - S[i - 1][0], S[i][1] - S[i - 1][1]))
        self.L = L
        N = []
        for i in range(m):
            a, b = S[max(0, i - 1)], S[min(m - 1, i + 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
            N.append((-dy / l, dx / l))
        mid = N[m // 2]
        sg = 1 if mid[1] >= 0 else -1
        self.N = [(x * sg, y * sg) for x, y in N]
        self.d = smooth(sweep(S, W, ends), t=t)

    def _i(self, s):
        tot = self.L[-1] * max(0, min(1, s))
        for i in range(1, len(self.L)):
            if self.L[i] >= tot:
                u = (tot - self.L[i - 1]) / ((self.L[i] - self.L[i - 1]) or 1)
                return i - 1, u
        return len(self.L) - 2, 1.0

    def at(self, s, k=0.0):
        i, u = self._i(s)
        x, y = lp(self.S[i], self.S[i + 1], u)
        w = lerp(self.W[i], self.W[i + 1], u)
        nx, ny = lp(self.N[i], self.N[i + 1], u)
        return (x + nx * w * k, y + ny * w * k)

    def w(self, s):
        i, u = self._i(s)
        return lerp(self.W[i], self.W[i + 1], u)

    def ang(self, s):
        i, _ = self._i(s)
        a, b = self.S[i], self.S[i + 1]
        return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

    def band_d(self, s0, s1, k0=-1.3, k1=1.3, n=3):
        """a band across the tube from s0 to s1 (between k0 and k1): a closed shape following the body"""
        A = [self.at(lerp(s0, s1, i / n), k0) for i in range(n + 1)]
        B = [self.at(lerp(s1, s0, i / n), k1) for i in range(n + 1)]
        return poly(A + B)

    def strip_d(self, s0, s1, k0, k1, n=8):
        """a band along the tube between k0 and k1, s0..s1 (a stripe, a belly)"""
        A = [self.at(lerp(s0, s1, i / n), k0) for i in range(n + 1)]
        B = [self.at(lerp(s1, s0, i / n), k1) for i in range(n + 1)]
        return smooth(A + B, t=.5)

    def line_d(self, s0, s1, k, n=8):
        return open_d([self.at(lerp(s0, s1, i / n), k) for i in range(n + 1)])


def tube(p, tb, col, line=True, width=3.0):
    return p.path(tb.d, col, line=line, width=width)


def rings(p, tb, ss, col, w=1.6, k=1.0):
    """thin lines across the tube at each s (a worm's or caterpillar's segments, belly scutes) -- clip to it"""
    d = "".join(open_d([tb.at(s, -k), tb.at(s, 0), tb.at(s, k)], t=.6) for s in ss)
    p.stroke(d, col, w)


def bands(p, tb, spans, col):
    """bands across the tube: spans [(s0, s1), ...] -- clip to it"""
    p.path("".join(tb.band_d(a, b) for a, b in spans), col, line=False)


def blotches(p, tb, spec, col, line=False):
    """ellipses on the tube: spec [(s, k, rx, ry), ...], each turned to the body's direction -- clip to it"""
    for s, k, rx, ry in spec:
        x, y = tb.at(s, k)
        p.path(ellipse_d(x, y, rx, ry, tb.ang(s), n=8), col, line=line, width=1.5)


@contextmanager
def painted(p, d, col, line=True, width=3.0):
    """fill d with col, draw what the block draws clipped to it, then outline it (the path written once, in the defs)"""
    pid = _ref(p, d)
    use(p, pid, col)
    with clip_ref(p, pid):
        yield pid
    use(p, pid, "none", line=outline(col) if line is True else line, width=width)


@contextmanager
def mirrored(p, axis=128):
    """draw once; the drawing is kept in the defs and used twice: as it is and mirrored about x=axis"""
    i = len(p.out)
    yield
    body = "".join(p.out[i:]); del p.out[i:]
    p._id += 1; gid = "m%d" % p._id
    p.defs.append('<g id="%s">%s</g>' % (gid, body))
    p.raw('<use href="#%s"/><use href="#%s" transform="matrix(-1 0 0 1 %s 0)"/>' % (gid, gid, f(2 * axis)))


# ======================================================================================================================
# insects
# ======================================================================================================================
def jleg(p, hip, knee, foot, col, w=6.0, tar=12, spines=0, claw=True, width=2.4, tw=None):
    """a jointed leg: femur hip->knee, tibia knee->ankle, tarsus ankle->foot along the ground (tar long, pointing away
    from the hip); spines: little bristles on the tibia"""
    d = 1 if foot[0] >= hip[0] else -1
    ankle = (foot[0] - d * tar, foot[1] - 3) if tar else foot
    oc = outline(col)
    p.path(limb_d(hip, knee, w * 1.15, w * .85), col, line=oc, width=width)
    p.path(limb_d(knee, ankle, w * .75, w * .55), col, line=oc, width=width)
    if spines:
        L = math.hypot(ankle[0] - knee[0], ankle[1] - knee[1]) or 1
        ux, uy = (ankle[0] - knee[0]) / L, (ankle[1] - knee[1]) / L
        nx, ny = -uy * d, ux * d
        if ny > 0: nx, ny = -nx, -ny
        s = ""
        for i in range(spines):
            t = (i + 1) / (spines + 1)
            x, y = knee[0] + ux * L * t, knee[1] + uy * L * t
            s += "M%s,%s l%s,%s " % (f(x), f(y), f(nx * 6 + ux * 4), f(ny * 6 + uy * 4))
        p.stroke(s, oc, 1.6)
    if tar:
        p.path(limb_d(ankle, foot, tw or w * .45, (tw or w * .45) * .8), col, line=oc, width=width * .8)
        if claw:
            p.stroke("M%s,%s l%s,%s" % (f(foot[0]), f(foot[1]), f(d * 3), f(2)), oc, 1.6)


class Legs:
    """six (or any number of) jointed legs: hips, knees, feet lists; far(p) draws the far set (shaded, a little up and
    back), near(p) the near set. kw go to jleg"""

    def __init__(self, hips, knees, feet, col, w=6.0, off=(-7, -5), **kw):
        self.hips, self.knees, self.feet, self.col, self.w, self.off, self.kw = hips, knees, feet, col, w, off, kw

    def far(self, p, col=None):
        dx, dy = self.off
        c = col or shade(self.col, -.3)
        for h, k, ft in zip(self.hips, self.knees, self.feet):
            jleg(p, (h[0] + dx, h[1] + dy * .4), (k[0] + dx, k[1] + dy), (ft[0] + dx, ft[1] + dy), c, self.w * .9, **self.kw)

    def near(self, p):
        for h, k, ft in zip(self.hips, self.knees, self.feet):
            jleg(p, h, k, ft, self.col, self.w, **self.kw)


def antenna(p, pts, kind="thread", col="#2a2420", w=2.6, club=None, n=9, size=6.0):
    """an antenna along a smooth line through pts (base first). kind:
    thread (filiform), club (a club at the tip; club=(rx, ry)), elbow (pts[1] is the elbow: a thick scape, then the
    whip), beads (a string of beads), feather (comb-like: barbs both sides; size the barb length), fan (lamellate: a
    fan of leaves at the tip; n leaves), bristle (short and fine)"""
    oc = outline(col) if col not in ("#000", "#000000") else "#000"
    if kind == "elbow":
        p.stroke(poly([pts[0], pts[1]], closed=False), col, w * 1.6)
        p.stroke(open_d(pts[1:]), col, w)
    elif kind == "beads":
        P = cr_pts(pts, 4)
        L = len(P)
        stamp(p, circle_d(size * .5), P[1:], col)
    elif kind == "feather":
        P = cr_pts(pts, 5)
        s = ""
        for i in range(1, len(P) - 1):
            a, b = P[i - 1], P[i + 1]
            dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
            nx, ny = -dy / l, dx / l
            r = size * math.sin(math.pi * min(1, (i + 1) / len(P) * 1.15))
            x, y = P[i]
            s += "M%s,%s l%s,%s M%s,%s l%s,%s " % (f(x), f(y), f(nx * r + dx / l * r * .6), f(ny * r + dy / l * r * .6),
                                                   f(x), f(y), f(-nx * r + dx / l * r * .6), f(-ny * r + dy / l * r * .6))
        p.stroke(s, col, w * .55)
        p.stroke(open_d(pts), col, w)
    else:
        p.stroke(open_d(pts), col, w * (.6 if kind == "bristle" else 1))
    if kind == "club" or (kind == "elbow" and club):
        rx, ry = club or (size, size * .55)
        a, b = pts[-2], pts[-1]
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        oval(p, b[0], b[1], rx, ry, col, rot=ang, line=oc, width=1.6)
    if kind == "fan":
        a, b = pts[-2], pts[-1]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        for i in range(n):
            t = ang + math.radians((i - (n - 1) / 2) * 13)
            tip = (b[0] + math.cos(t) * size * 2.2, b[1] + math.sin(t) * size * 2.2)
            p.path(leaf_d(b, tip, size * .7, 0, .6), col, line=oc, width=1.4)


def ceye(p, cx, cy, rx, ry=None, col="#3a2a22", rot=0, glint=True, line=True):
    """a compound eye: an oval, a faint facet sheen, a glint"""
    ry = ry or rx
    oval(p, cx, cy, rx, ry, col, rot=rot, line=outline(col) if line else False, width=2)
    oval(p, cx + rx * .1, cy + ry * .15, rx * .7, ry * .7, shade(col, .18), rot=rot, line=False, opacity=.6)
    if glint: p.circle(cx + rx * .35, cy - ry * .4, max(1.2, min(rx, ry) * .25), WHITE, line=False)


def wing(p, base, tip, w, col=GLASS, op=.6, veins=3, bend=0.0, round_=.6, vein_col=None, line=None, cells=0):
    """a membrane wing (side view, lying over the back or raised): a long leaf, see-through, with veins fanning from
    the base along it; cells > 0 adds a row of cross veins"""
    d = leaf_d(base, tip, w, bend, round_)
    vc = vein_col or shade(col, -.45)
    p.path(d, col, line=False, opacity=op)
    if veins:
        (bx, by), (tx, ty) = base, tip
        L = math.hypot(tx - bx, ty - by) or 1
        ux, uy = (tx - bx) / L, (ty - by) / L
        nx, ny = -uy, ux
        s = ""
        for i in range(veins):
            o = (i - (veins - 1) / 2) / max(1, veins - 1) * w * .62 if veins > 1 else 0
            e = .92 - abs(o) / w * .5
            m = (bx + ux * L * .45 + nx * (o * .75 + bend * L * .9), by + uy * L * .45 + ny * (o * .75 + bend * L * .9))
            q = (bx + ux * L * e + nx * (o + bend * L * .5), by + uy * L * e + ny * (o + bend * L * .5))
            s += open_d([base, m, q]) + " "
        if cells:
            for j in range(cells):
                t = .3 + .55 * j / max(1, cells - 1)
                a = (bx + ux * L * t + nx * w * .4, by + uy * L * t + ny * w * .4)
                b = (bx + ux * L * t - nx * w * .4, by + uy * L * t - ny * w * .4)
                s += poly([a, b], closed=False) + " "
        with clipd(p, d):
            p.stroke(s, vc, 1.3)
    p.path(d, "none", line=line or vc, width=2)
    return d


def seg_abdomen(p, base, tip, h0, h1, col, rings_col=None, n=5, bands_col=None, band_k=(.0, .45), bulge=0.0, top=True,
                hair=None):
    """a segmented abdomen in side view, from the waist (base, half-height h0) swelling to h1 and tapering to the tip;
    rings: n segment lines; bands_col: each segment's back edge banded (bees, wasps). Returns its Tube"""
    (bx, by), (tx, ty) = base, tip
    mid = lp(base, tip, .45)
    mid = (mid[0], mid[1] + bulge)
    tb = Tube([base, lp(base, mid, .5), mid, lp(mid, tip, .6), tip], [h0, h1 * .85, h1, h1 * .7, .5], k=4, ends=(False, True))
    with painted(p, tb.d, col):
        if bands_col:
            for i in range(n):
                s0 = .08 + i / n * .9
                bands(p, tb, [(s0 + (1 / n) * .9 * band_k[0], s0 + (1 / n) * .9 * band_k[1])], bands_col)
        p.path(tb.strip_d(0, 1, .55, 1.4), shade(col, -.2), line=False, opacity=.5)
        if rings_col:
            rings(p, tb, [.1 + i / n * .88 for i in range(1, n)], rings_col, 1.6, 1.3)
        if hair:
            p.path(tb.strip_d(0, 1, -1.4, -.75), hair, line=False, opacity=.6)
    return tb


# ---- beetles -------------------------------------------------------------------------------------------------------------
def elytra_d(x0, x1, yb, h, peak=.55, rear=.45, front=.82, low=0.0):
    """a beetle's wing cases in side view: from the rear (x0) to the shoulder (x1), their lower edge at yb, h high;
    peak: where the top is highest (0 rear .. 1 front); rear: the height of the rear end (a steep declivity near 1);
    front: the shoulder's height; low: how far the rear tip dips below yb"""
    L = x1 - x0
    return smooth([(x1, yb - h * front), (x1 - L * .1, yb - h * (front + 1) / 2 - h * .06), (x0 + L * peak, yb - h),
                   (x0 + L * .2, yb - h * (.55 + rear * .4)), (x0 + L * .02, yb - h * rear * .5), (x0 + L * .05, yb + low - h * .1),
                   (x0 + L * .2, yb + low), (x0 + L * .5, yb + 2), (x1 - L * .02, yb - h * .04), (x1 + L * .015, yb - h * front * .5)], t=.9)


def beetle(p, x0=22, x1=238, yb=176, h=84, el="#2a2a2a", pro=None, head=None, leg=None, under=None, el_end=None,
           pro_len=.24, head_len=.12, pro_h=.72, head_h=.42, peak=.5, rear=.45, low=4, ant="thread", ant_pts=None,
           ant_col=None, ant_kw=None, pat=None, pro_pat=None, head_pat=None, gloss=.35, stria=0, eye_col=None, jaws=False,
           legs=None, legw=7, spines=0, el_front=.8, tar=13, suture=True, hips=None, knees=None, feet=None, show_abd=0.0, abd_col=None,
           shadow=True):
    """a whole beetle in side view facing right. x0..x1 its length, yb the lower edge of the wing cases, h their height.
    pro_len / head_len: the pronotum's and head's share of the length; pat(p, geo) draws on the wing cases (clipped),
    pro_pat on the pronotum, head_pat on the head. show_abd: the bare abdomen tip behind the wing cases (a share of
    the length). Returns geo: {el, pro, head (d's), ex0, ex1, px1, hx0, hx1, yb, h, eye}"""
    pro, head, leg = pro or el, head or pro or el, leg or shade(el, -.15)
    under = under or mix(shade(el, -.3), "#2a2420", .5)
    L = x1 - x0
    hx1 = x1; hx0 = x1 - L * head_len
    px1 = hx0 + L * .03; px0 = px1 - L * pro_len
    ex1 = px0 + L * .04; ex0 = x0 + L * show_abd
    geo = {"ex0": ex0, "ex1": ex1, "px0": px0, "px1": px1, "hx0": hx0, "hx1": hx1, "yb": yb, "h": h}
    # legs: hips under the body, knees out, feet on the ground
    hips = hips or [(px0 + (px1 - px0) * .55, yb + 4), (ex1 - (ex1 - ex0) * .12, yb + 6), (ex1 - (ex1 - ex0) * .32, yb + 6)]
    knees = knees or [(hips[0][0] + 22, yb + 16), (hips[1][0] + 4, yb + 26), (hips[2][0] - 26, yb + 20)]
    feet = feet or [(hips[0][0] + 40, G - 2), (hips[1][0] + 12, G - 1), (hips[2][0] - 50, G - 2)]
    lg = Legs(hips, knees, feet, leg, legw, spines=spines, tar=tar)
    if shadow: p.shadow((x0 + x1) / 2 + 4, (x1 - x0) * .95, h=9)
    lg.far(p)
    # the underside: the sternites, a dark keel between the legs
    ud = smooth([(lerp(ex0, px1, .12), yb - 6), (px1 - 6, yb - 10), (px1 - 8, yb + 5), (lerp(ex0, px1, .5), yb + 9), (lerp(ex0, px1, .16), yb + 4)])
    p.path(ud, under)
    if show_abd:
        ad = smooth([(ex0 + 14, yb - h * .5), (ex0 + 14, yb + 6), (x0 + 6, yb + 2), (x0, yb - h * .15), (x0 + 6, yb - h * .42)])
        p.path(ad, abd_col or under)
        with clipd(p, ad):
            p.stroke("".join("M%s,%s l2,%s " % (f(x0 + i * L * show_abd / 3), f(yb - h * .6), f(h * .8)) for i in (1, 2)), outline(abd_col or under), 1.6)
    # the wing cases
    ed = elytra_d(ex0, ex1, yb, h, peak, rear, el_front, low)
    with painted(p, ed, el):
        p.path(smooth([(ex0 - 4, yb - h * .3), (ex1 + 4, yb - h * .2), (ex1 + 4, yb + 10), (ex0 - 4, yb + 10)]), shade(el, -.18), line=False)
        if stria:
            for i in range(stria):
                k = (i + 1) / (stria + 1)
                yy = yb - h * k * .9
                p.stroke(open_d([(ex0 - 4, yy + h * .25 * k), (lerp(ex0, ex1, .5), yy), (ex1 + 4, yy + h * .08)]), shade(el, -.3), 1.4)
        if pat: pat(p, geo)
        if gloss: oval(p, lerp(ex0, ex1, .55), yb - h * .82, (ex1 - ex0) * .2, h * .06, WHITE, rot=-4, line=False, opacity=gloss)
    geo["el"] = ed
    # the head (behind the pronotum's front edge)
    hy = yb - h * .5 + h * (1 - pro_h) * .5
    hd = smooth([(hx0, hy - h * head_h * .55), (hx0 + (hx1 - hx0) * .6, hy - h * head_h * .5), (hx1, hy - h * head_h * .05),
                 (hx1 - (hx1 - hx0) * .1, hy + h * head_h * .35), (hx0 + (hx1 - hx0) * .3, hy + h * head_h * .5), (hx0, hy + h * head_h * .4)])
    p.path(hd, head)
    geo["head"] = hd
    if head_pat:
        with clipd(p, hd): head_pat(p, geo)
        p.path(hd, "none", line=outline(head))
    if jaws:
        jx, jy = hx1 - 2, hy + h * head_h * .2
        p.path(smooth([(jx - 8, jy - 4), (jx + 10, jy - 2), (jx + 16, jy + 6, 0), (jx + 6, jy + 4), (jx - 6, jy + 4)]), shade(head, -.2), width=2)
    eye = (hx0 + (hx1 - hx0) * .45, hy - h * head_h * .12)
    geo["eye"] = eye
    # the antenna from in front of the eye
    ab = (eye[0] + (hx1 - hx0) * .32, eye[1] + 2)
    if ant:
        pts = ant_pts or [ab, (ab[0] + 18, ab[1] - 24), (ab[0] + 30, ab[1] - 46)]
        antenna(p, pts, ant, ant_col or shade(head, -.1), **(ant_kw or {}))
    ceye(p, eye[0], eye[1], max(4, h * head_h * .2), None, eye_col or shade(head, -.45))
    # the pronotum
    ph = h * pro_h
    prd = smooth([(px0, yb - ph * 1.0), (px0 + (px1 - px0) * .55, yb - ph * 1.03), (px1, yb - ph * .72), (px1 + 2, yb - ph * .3),
                  (px1 - 3, yb + 2), (px0, yb + 2)], t=.9)
    with painted(p, prd, pro):
        p.path(smooth([(px0, yb - 4), (px1, yb - 10), (px1 + 6, yb + 8), (px0, yb + 8)]), shade(pro, -.18), line=False)
        if pro_pat: pro_pat(p, geo)
        if gloss: oval(p, px0 + (px1 - px0) * .5, yb - ph * .78, (px1 - px0) * .22, ph * .07, WHITE, rot=-6, line=False, opacity=gloss)
    geo["pro"] = prd
    lg.near(p)
    return geo


# ---- butterflies and moths (top view) ------------------------------------------------------------------------------------
def lep(p, fw, hw, fwc, hwc=None, fpat=None, hpat=None, body="#2a2420", abd=None, ant="club", ant_col=None, cx=128,
        top=74, thorax_r=(9, 15), abd_len=60, abd_w=8, head_r=8, fw_line=None, hw_line=None, ant_len=1.0, under_hw=False,
        ant_size=4.5, fur=None, mark=None):
    """a butterfly or moth seen from above, wings spread. fw, hw: the RIGHT fore- and hindwing outlines (points, x >=
    cx); fpat(p) / hpat(p) draw their patterns (right side, clipped); everything is mirrored to the left.
    The body: head at y=top, thorax below it, abdomen abd_len long. ant: club, feather, thread"""
    hwc = hwc or fwc
    hy = top
    ty = hy + head_r + thorax_r[1] - 2
    with mirrored(p, cx):
        fd, hd = smooth(fw), smooth(hw)
        with painted(p, hd, hwc, line=hw_line or True):
            if hpat: hpat(p)
        with painted(p, fd, fwc, line=fw_line or True):
            if fpat: fpat(p)
        # the antenna (right one)
        ac = ant_col or body
        a0 = (cx + 3, hy - head_r * .6)
        L = 46 * ant_len
        pts = [a0, (cx + 3 + L * .25, hy - L * .5), (cx + 4 + L * .5, hy - L * .9)]
        antenna(p, pts, ant, ac, w=2.2, size=ant_size)
    # the body over the wings
    ab = abd or body
    ad = smooth([(cx, ty + thorax_r[1] - 6), (cx + abd_w, ty + thorax_r[1] + abd_len * .2), (cx + abd_w * .85, ty + thorax_r[1] + abd_len * .6),
                 (cx, ty + thorax_r[1] + abd_len, 0), (cx - abd_w * .85, ty + thorax_r[1] + abd_len * .6), (cx - abd_w, ty + thorax_r[1] + abd_len * .2)])
    p.path(ad, ab)
    if mark:
        with clipd(p, ad): mark(p, ad, ty + thorax_r[1], abd_len)
        p.path(ad, "none", line=outline(ab))
    oval(p, cx, ty, thorax_r[0], thorax_r[1], fur or body)
    oval(p, cx, hy, head_r, head_r * .85, body)
    for sx in (-1, 1):
        p.circle(cx + sx * head_r * .62, hy + 1, head_r * .42, shade(body, -.4), line=False)
    return ty


# ---- spiders -------------------------------------------------------------------------------------------------------------
def spider_leg(p, hip, knee, foot, col, w=5.0, mid=None, width=2.2):
    """a spider's / harvestman's leg: hip -> knee (high) -> foot, the lower part in two joints"""
    mid = mid or lp(knee, foot, .45)
    oc = outline(col)
    p.path(limb_d(hip, knee, w * 1.1, w * .9), col, line=oc, width=width)
    p.path(limb_d(knee, mid, w * .85, w * .7), col, line=oc, width=width)
    p.path(limb_d(mid, foot, w * .7, w * .45), col, line=oc, width=width)


# ======================================================================================================================
# reptiles and amphibians
# ======================================================================================================================
def sprawl(p, hip, elbow, foot, col, w=10.0, toes=5, toe_len=10, toe_dir=1, toe_w=3.2, pads=False, claws=None, width=2.5,
           spread=22):
    """a lizard's / salamander's leg: hip -> elbow (out and up), elbow -> wrist on the ground, toes fanned along the
    ground (toe_dir +1 forward, -1 back); pads: round toe tips (geckos, tree frogs)"""
    oc = outline(col)
    for i in range(toes):
        a = math.radians((i - (toes - 1) / 2) * spread / max(1, (toes - 1) / 2) * .5) if toes > 1 else 0
        base = math.atan2(-.18, toe_dir)
        L = toe_len * (1 - abs(i - (toes - 1) / 2) * .12)
        tip = (foot[0] + math.cos(base + a * toe_dir) * L, foot[1] + 2 + math.sin(base + a * toe_dir) * L * .35)
        p.path(limb_d(foot, tip, toe_w, toe_w * .7), col, line=oc, width=width * .7)
        if pads: p.circle(tip[0], tip[1], toe_w * .9, shade(col, .1), line=oc, width=1.4)
        if claws: p.stroke("M%s,%s l%s,1" % (f(tip[0]), f(tip[1]), f(toe_dir * 3)), claws, 1.4)
    lt = Tube([hip, elbow, foot], [w * .5, w * .4, w * .3], k=3, ends=(False, False))
    p.path(lt.d, col, line=oc, width=width)


def lizard(p, snout=(244, 150), head_len=40, head_h=18, neck=(196, 156), trunk=((170, 156), (110, 160)), vent=(86, 166),
           tail=((50, 180), (22, 200), (12, 222)), body_w=20, neck_w=12, tail_w=12, col="#7a8a5a", belly=None, belly_k=.35,
           leg=None, legs=None, pat=None, head_pat=None, eye=None, eye_r=4.6, eye_col="#2a1a10", eye_ring=None, mouth=True,
           crest=None, crest_col=None, toes=5, pads=False, legw=11, snout_w=4.5, jowl=1.0, shadow=True, k=4, line=None,
           ears=None, smile=0.0, nostril=True, far_dx=(-8, -4), dy=0):
    """a side-view lizard (or salamander, crocodile ...) on a Tube from the snout (right) to the tail tip.
    trunk: two points on the back's line between neck and vent; tail: points to the tip. legs: [(hip, elbow, foot,
    toe_dir) * 4] front-far, hind-far, front-near, hind-near order is not needed: give near legs, far ones are copied
    back and shaded. pat(p, tb) draws on the body (clipped). crest: (s0, s1, height, n) spines along the back"""
    if dy:
        D = lambda q: (q[0], q[1] + dy)
        snout, neck, vent = D(snout), D(neck), D(vent)
        trunk = [D(q) for q in trunk]
        tail = [(x, min(G - 4, y + dy * (1 - i / len(tail)))) for i, (x, y) in enumerate(tail)]
        legs = [(D(h), (e[0], e[1] + dy * .6), ft, td) for h, e, ft, td in legs] if legs else legs
        eye = D(eye) if eye else eye
    spine = [snout, (snout[0] - head_len * .5, snout[1] - head_h * .1), (snout[0] - head_len, snout[1] + 2), neck, *trunk, vent, *tail]
    ws = [snout_w, head_h * .62, head_h * .72 * jowl, neck_w, body_w, body_w * .95, tail_w] + [tail_w * (1 - (i + 1) / len(tail)) ** 1.2 for i in range(len(tail))]
    ws[-1] = 0
    tb = Tube(spine, ws, k=k, ends=(False, True))
    leg = leg or shade(col, -.06)
    if shadow: p.shadow((min(x for x, y in tb.S) + 236) / 2, 200, h=8)
    if legs:
        for hip, elbow, foot, td in legs:
            sprawl(p, (hip[0] + far_dx[0], hip[1] + far_dx[1]), (elbow[0] + far_dx[0] * 1.4, elbow[1] + far_dx[1]),
                   (foot[0] + far_dx[0] * 1.6, foot[1] + far_dx[1] * 1.2), shade(leg, -.28), legw * .92, toes, toe_dir=td, pads=pads)
    if crest:
        s0, s1, ch, n = crest
        pts = []
        for i in range(n * 2 + 1):
            s = lerp(s0, s1, i / (n * 2))
            x, y = tb.at(s, -.85)
            if i % 2:
                nx, ny = tb.at(s, -1.8)
                dx, dy = nx - x, ny - y; l = math.hypot(dx, dy) or 1
                pts.append((x + dx / l * ch, y + dy / l * ch - 1, 0))
            else:
                pts.append((x, y, 0))
        a, b = tb.at(s1, 0), tb.at(s0, 0)
        p.shape(pts + [a, b], crest_col or col, t=.3)
    with painted(p, tb.d, col, line=line or True):
        if belly: p.path(tb.strip_d(.06, 1, belly_k, 1.5, 12), belly, line=False)
        p.path(tb.strip_d(.0, 1, .7, 1.5, 12), shade(belly or col, -.15), line=False, opacity=.5)
        if pat: pat(p, tb)
        if mouth:
            mx, my = tb.at(0.0, .25)
            ex, ey = tb.at(head_len / tb.L[-1] * .8, .3)
            p.stroke(open_d([(mx - 3, my), (lerp(mx, ex, .5), my + 1 + smile), (ex, ey - smile * .5)]), outline(col), 2)
    if head_pat: head_pat(p, tb)
    ex, ey = eye or tb.at(head_len / tb.L[-1] * .5, -.35)
    if eye_ring: p.circle(ex, ey, eye_r * 1.5, eye_ring, line=outline(eye_ring), width=1.6)
    p.eye(ex, ey, eye_r, iris=eye_col)
    if nostril:
        nx, ny = tb.at(0.012, -.2)
        p.circle(nx - 3, ny, 1.4, outline(col), line=False)
    if legs:
        for hip, elbow, foot, td in legs:
            sprawl(p, hip, elbow, foot, leg, legw, toes, toe_dir=td, pads=pads)
    return tb


def snake(p, spine, w=14, col="#7a8a4a", belly=None, pat=None, head=None, head_col=None, tail_w=0, k=4, scutes=True,
          eye_col="#1a1410", pupil=None, tongue="#c03030", widths=None, shadow=None, head_len=34, head_w=None, belly_k=.4,
          eye_k=-.3, eye_r=3.6, head_pat=None):
    """an undulating snake in side view: spine points from the head (first, facing right) to the tail tip. Its width w
    (or widths per point); belly: the pale belly band with its scutes; pat(p, tb) the pattern (clipped). The head is
    the tube's front: a little wider than the neck, rounded, with eye, mouth line, nostril and a flicked tongue"""
    n = len(spine)
    if widths is None:
        widths = [w * .62, w * .55] + [w * (1 - .1 * max(0, i - n * .4) / max(1, n * .6)) for i in range(2, n - 1)] + [tail_w]
    head_w = head_w or w * .8
    widths[0] = head_w * .7; widths[1] = min(widths[1], w * .62)
    if shadow: p.shadow(*shadow)
    tb = Tube(spine, widths, k=k, ends=(False, True))
    hc = head_col or col
    with painted(p, tb.d, col):
        if belly:
            bd = tb.strip_d(.04, 1, belly_k, 1.5, 18)
            p.path(bd, belly, line=False)
            if scutes:
                with clipd(p, bd):
                    m = int(tb.L[-1] / 11)
                    rings(p, tb, [.05 + i / m for i in range(m)], shade(belly, -.25), 1.2, 1.4)
        if pat: pat(p, tb)
        p.path(tb.strip_d(0, 1, .75, 1.5, 12), shade(belly or col, -.2), line=False, opacity=.4)
    # the head: a local frame at the snout tip, u forward, v down
    (x0, y0), (x1, y1) = tb.S[0], tb.S[1]
    l = math.hypot(x0 - x1, y0 - y1) or 1
    ux, uy = (x0 - x1) / l, (y0 - y1) / l
    vx, vy = -uy, ux
    if vy < 0: vx, vy = -vx, -vy
    tip = (x0 + ux * head_w * .5, y0 + uy * head_w * .5)
    H = lambda a, b: (tip[0] + ux * a + vx * b, tip[1] + uy * a + vy * b)
    hl, hw = head_len, head_w
    pts = [H(0, -hw * .1), H(-hl * .22, -hw * .7), H(-hl * .65, -hw * .95), H(-hl, -hw * .85), H(-hl * 1.3, -hw * .62),
           H(-hl * 1.3, hw * .66), H(-hl * .95, hw * .92), H(-hl * .4, hw * .8), H(-1, hw * .42)]
    hd = smooth(pts)
    p.path(hd, hc, line=False)
    if belly:
        with clipd(p, hd):
            p.path(smooth([H(-2, hw * .35), H(-hl * .9, hw * .5), H(-hl * 1.4, hw * .45), H(-hl * 1.4, hw * 1.2), H(0, hw * 1.2)]), shade(belly, .1), line=False)
    if head_pat: head_pat(p, H)
    p.stroke(smooth(pts[4:] + pts[:5], closed=False), outline(col), 3)
    p.stroke(open_d([H(-1, hw * .3), H(-hl * .5, hw * .42), H(-hl * .9, hw * .38)]), outline(hc), 1.8)
    ex, ey = H(-hl * .58, -hw * (.3 - eye_k - .3))
    p.eye(ex, ey, eye_r, iris=eye_col)
    if pupil:
        p.path(ellipse_d(ex, ey, .9, eye_r * .8, 0, n=8), "#000", line=False)
    p.circle(*H(-hl * .1, -hw * .25), 1.3, outline(hc), line=False)
    if tongue:
        tx, ty = H(1, hw * .25)
        ax, ay = H(11, hw * .25)
        p.stroke("M%s,%s L%s,%s l%s,%s M%s,%s l%s,%s" % (f(tx), f(ty), f(ax), f(ay), f(ux * 5 - vx * 4), f(uy * 5 - vy * 4),
                                                       f(ax), f(ay), f(ux * 5 + vx * 4), f(uy * 5 + vy * 4)), tongue, 2)
    return tb


def dome_shell(p, x0, x1, yb, h, col, scute=None, rim=None, n=4, rows=2, peak=.5):
    """a tortoise's high carapace in side view: a dome x0..x1 standing on yb, its scutes (n across, rows high) drawn as
    plates with growth rings; rim: the marginal scutes' band along the lower edge"""
    L = x1 - x0
    d = smooth([(x0, yb), (x0 + L * .04, yb - h * .45), (x0 + L * (peak - .25), yb - h * .92), (x0 + L * peak, yb - h),
                (x0 + L * (peak + .25), yb - h * .9), (x1 - L * .03, yb - h * .45), (x1, yb), (x1 - L * .05, yb + 6),
                (x0 + L * .05, yb + 6)], t=.95)
    p.path(d, col)
    sc = scute or shade(col, -.3)
    with clipd(p, d):
        p.path(smooth([(x0 - 4, yb - h * .2), (x1 + 4, yb - h * .3), (x1 + 4, yb + 10), (x0 - 4, yb + 10)]), shade(col, -.15), line=False)
        rh = h * .2
        if rim: p.path(poly([(x0 - 5, yb - rh), (x1 + 5, yb - rh), (x1 + 5, yb + 10), (x0 - 5, yb + 10)]), rim, line=False)
        s = ""
        for i in range(1, n):
            xx = x0 + L * i / n
            s += open_d([(xx, yb - rh), (lerp(xx, x0 + L * peak, .35), yb - h * .62), (lerp(xx, x0 + L * peak, .6), yb - h * 1.05)]) + " "
        s += open_d([(x0, yb - rh), (x0 + L * .5, yb - rh - 2), (x1, yb - rh)]) + " "
        s += open_d([(x0 + L * .08, yb - h * .55), (x0 + L * peak, yb - h * .68), (x1 - L * .08, yb - h * .55)]) + " "
        for i in range(n * 2 + 2):
            xx = x0 + L * i / (n * 2 + 1)
            s += "M%s,%s l0,%s " % (f(xx), f(yb - rh), f(rh + 6))
        p.stroke(s, sc, 2.4)
        # growth rings: a smaller copy inset in each plate's middle
        for i in range(n):
            cx = x0 + L * (i + .5) / n
            for j, (yy, ry) in enumerate(((yb - h * .38, h * .1), (yb - h * .8, h * .1))):
                cxx = lerp(cx, x0 + L * peak, .35 if j == 0 else .6)
                p.path(ellipse_d(cxx, yy, L / n * .26, ry * 1.2, 0, n=10), "none", line=shade(col, -.07), width=1.4)
    p.path(d, "none", line=outline(col))
    return d


def frog(p, col="#6a8a3a", belly="#e8e0b8", x=128, s=1.0, leg=None, pat=None, eye_col="#c89a3a", pupil="h", tymp=None,
         mask=None, ridge=None, pads=False, web=None, lip=None, legpat=None):
    """a sitting frog in side view facing right, ~200 px long at s=1 (x its middle): the trunk tilted up at the
    shoulders, a big folded hind leg, the arm straight down, a wide head with bulging eye. pat(p, d) on the body"""
    leg = leg or shade(col, -.05)
    T = lambda px, py: (x + (px - 128) * s, G - (G - py) * s)
    def P(pts): return [(*T(q[0], q[1]), *q[2:]) for q in pts]
    p.shadow(x, 190 * s, h=10)
    # far hind foot, far arm (shade)
    far = shade(leg, -.28)
    p.shape(P([(70, 228), (110, 222), (150, 226), (156, 231), (110, 233), (72, 233)]), far, width=2.5)
    p.path(limb_d(T(186, 168), T(196, 226), 14 * s, 11 * s), far, width=2.5)
    # body
    bd = smooth(P([(240, 140), (222, 118), (190, 104), (150, 108), (104, 126), (60, 162), (44, 196), (58, 220), (104, 224),
                   (160, 214), (200, 196), (232, 170)]))
    with painted(p, bd, col):
        p.path(smooth(P([(240, 168), (200, 184), (160, 200), (120, 210), (100, 240), (250, 240)])), belly, line=False)
        if pat: pat(p, bd, T)
        if ridge:
            p.stroke(open_d(P([(206, 116), (160, 116), (104, 136), (70, 164)])), ridge, 4)
        if mask:
            p.path(smooth(P([(238, 146), (214, 128), (186, 134), (172, 156), (196, 158), (230, 152)])), mask, line=False)
        if lip:
            p.stroke(open_d(P([(240, 156), (214, 160), (184, 160)])), lip, 4)
        p.stroke(open_d(P([(242, 150), (220, 156), (190, 156)])), outline(col), 2.4)
    if tymp:
        p.circle(*T(190, 140), 9 * s, tymp, line=outline(tymp), width=1.8)
    # hind leg folded: thigh along the flank, shank back under it, the long foot forward on the ground
    thigh = smooth(P([(58, 178), (90, 156), (134, 160), (150, 186), (130, 206), (84, 214), (58, 206)]))
    p.path(thigh, leg)
    if legpat:
        with clipd(p, thigh): legpat(p, T)
        p.path(thigh, "none", line=outline(leg))
    p.path(smooth(P([(140, 196), (146, 214), (120, 222), (76, 222), (62, 210), (90, 204)])), shade(leg, -.08), width=2.6)
    foot = P([(84, 222), (130, 220), (172, 224), (184, 230), (176, 234), (128, 233), (84, 232)])
    p.shape(foot, leg, width=2.5)
    p.stroke(" ".join("M%s,%s l%s,0" % (*map(f, T(150 + i * 10, 232 - i)), f(10 * s)) for i in range(3)), outline(leg), 1.5)
    # near arm
    p.path(limb_d(T(196, 170), T(206, 226), 15 * s, 11 * s), leg, width=2.5)
    p.shape(P([(196, 228), (210, 222), (230, 228), (226, 233), (200, 233)]), leg, width=2.2)
    if pads:
        for i in range(3): p.circle(*T(212 + i * 8, 230), 3.4 * s, shade(leg, .15), line=outline(leg), width=1.3)
    # the eye: a bulge on the head's top
    ex, ey = T(206, 118)
    p.circle(ex, ey, 14 * s, col, line=outline(col))
    p.circle(ex, ey + 1, 10.5 * s, eye_col, line=outline(eye_col), width=1.6)
    if pupil == "h": p.path(ellipse_d(ex + 1, ey + 1, 7 * s, 3.4 * s, 0, n=10), "#141010", line=False)
    elif pupil == "v": p.path(ellipse_d(ex + 1, ey + 1, 2.6 * s, 7.5 * s, 0, n=10), "#141010", line=False)
    else: p.circle(ex + 1, ey + 1, 7 * s, "#141010", line=False)
    p.circle(ex + 4 * s, ey - 3 * s, 2.2 * s, WHITE, line=False)
    p.circle(*T(236, 134), 1.6 * s, outline(col), line=False)
    return bd


def gills(p, base, col, n=3, L=26, spread=26, ang=-120, fr=None, w=6):
    """an axolotl's feathery gill stalks fanning back-up from base: n stalks, each with a fringe of filaments"""
    fr = fr or shade(col, -.15)
    for i in range(n):
        a = math.radians(ang + (i - (n - 1) / 2) * spread)
        tip = (base[0] + math.cos(a) * L * (1 - abs(i - (n - 1) / 2) * .12), base[1] + math.sin(a) * L * (1 - abs(i - (n - 1) / 2) * .12))
        mid = lp(base, tip, .5)
        ctrl = [base, (mid[0] - math.sin(a) * 3, mid[1] + math.cos(a) * 3), tip]
        P = cr_pts(ctrl, 4)
        s = ""
        for j in range(1, len(P)):
            x, y = P[j]
            for sg in (-1, 1):
                aa = a + sg * math.radians(70)
                r = 5 + j * .9
                s += "M%s,%s l%s,%s " % (f(x), f(y), f(math.cos(aa) * r), f(math.sin(aa) * r))
        p.stroke(s, fr, 2.2)
        p.stroke(open_d(ctrl), col, w)
