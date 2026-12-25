"""birdlib.py -- shared anatomy for the 2D birds (birds_a.py, birds_b.py, birds_c.py ...). Every builder draws into a
core.Pic in picture coordinates (256 box, the bird facing right, GROUND the ground line) and keeps THE LOOK (core.py):
flat fills, the outline in the fill's own dark, patterns clipped to the shape they lie on.

A bird is drawn in this order -- each step a call:
    branch(p, ...) / water(p, ...)             a perch, when it perches; the shadow when it stands on the ground
    tail(p, base, ang, L, W, col, kind)        behind everything: square notch fork deep fan round wedge point
                                               streamers lyre (feather lines along it)
    leg(p, top, knee, foot, col, w, toes=)     both legs (far one first, shade(col)): perch web lobed talon wader
                                               ratite feathered (perch on a branch: by=its top y)
    b = body(p, F, head, col, neck=, nw=, extra=)   body + neck + head (+ crest / casque / ruff shapes in the same
                                               colour, `extra`) as ONE outline: each part drawn with a 6 px outline,
                                               then every fill again on top -- a union with a clean edge and no seams
    with b.clip(): ...                         markings inside that union (cap, mask, bib, belly, breast band ...):
                                               mark(p, pts, col) a flat smooth patch; bars / spots / scales / streaks
    wing(p, sh, tip, depth, col, ...)          the folded wing over the body: coverts, wing bars, secondaries and
                                               primaries as a few clean shapes, feather edges as thin lines
    beak(p, base, ang, L, D, col, kind=)       cone thin dagger hook parrot decurved recurved duck spoon heavy
                                               chicken (or the shape knobs: curve, hook, conv, lo_len, flat)
    eye(p, x, y, r, ring=, iris=)              the eye, with a bare eye ring (ring colour, ring width)
    crest / plume / wattle / comb              head ornaments

  F = BF(cx, cy, L, H, tilt)   the body's frame: centre, half length, half depth, tilt in degrees (+ = breast up:
                               ~10 a wader or duck, ~30 a songbird, ~55 an upright raptor or cormorant, ~80 a penguin);
                               F(u, v) the point at u along the axis (-1 the rump .. +1 the breast) and v across it
                               (-1 the back .. +1 the belly)
  posture by kind: build() presets (SONG, RAPTOR, WADER, DUCK, GAME, SEA, PARROT, CORVID, PIGEON, UPRIGHT, RATITE)
  give tilt and the body's shape (profile); pass your own numbers whenever the species wants them.
"""
import math, random
from contextlib import contextmanager
from core import GROUND, shade, outline, mix, f, leaf_d
from quadlib import rsmooth, strand_d, _round, dot, share, lerp, oval

G = GROUND


# ---- frames --------------------------------------------------------------------------------------------------------------
class BF:
    """the body's frame: F(u, v) = centre + u * L along the axis (+ forward, tilted `tilt` degrees nose-up) + v * H
    across it (+ toward the belly)"""
    def __init__(self, cx, cy, L, H, tilt=20):
        self.cx, self.cy, self.L, self.H, self.tilt = cx, cy, L, H, tilt
        t = math.radians(tilt)
        self.a = (math.cos(t), -math.sin(t))
        self.n = (math.sin(t), math.cos(t))

    def __call__(self, u, v):
        return (self.cx + u * self.L * self.a[0] + v * self.H * self.n[0], self.cy + u * self.L * self.a[1] + v * self.H * self.n[1])

    def pts(self, uv):
        return [(*self(u, v), *rest) for u, v, *rest in uv]


class LF:
    """a local frame for a part (beak, tail, wing): origin o, x along the angle `ang` (degrees, screen: 0 right, + down),
    y across it (+ to the right of travel: for a part pointing right, + is down); sx / sy scale the two"""
    def __init__(self, o, ang, sx=1.0, sy=1.0):
        self.o, self.sx, self.sy = o, sx, sy
        a = math.radians(ang)
        self.c, self.s = math.cos(a), math.sin(a)

    def __call__(self, x, y):
        x, y = x * self.sx, y * self.sy
        return (self.o[0] + x * self.c - y * self.s, self.o[1] + x * self.s + y * self.c)

    def pts(self, xy):
        return [(*self(x, y), *rest) for x, y, *rest in xy]


def ang_of(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


# ---- shapes ----------------------------------------------------------------------------------------------------------------
def ell(cx, cy, rx, ry, rot=0, n=12):
    a = math.radians(rot)
    return rsmooth([(cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
                     cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a))
                    for t in (2 * math.pi * i / n for i in range(n))])


def leaf(p, base, tip, w, col, bend=0.0, round_=.5, line=True, width=3.0):
    """core's pointed leaf (a crest feather, a plume, a beard bristle) with whole-pixel numbers"""
    return p.path(_round(leaf_d(base, tip, w, bend, round_)), col, line=line, width=width)


def mark(p, pts, col, opacity=1.0):
    """a flat smooth patch, no outline (a marking inside a clip)"""
    return p.path(rsmooth(pts), col, line=False, opacity=opacity)


@contextmanager
def patch(p, pts, col):
    """a flat patch (mark) and, inside it, whatever is drawn in the with-block (bars on the cinnamon back only)"""
    d = mark(p, pts, col)
    with p.clip(d):
        yield d


def shaggy_pts(F, n=16, depth=.28, seed=3, lower=.15):
    """a body outline round frame F whose lower part hangs in pointed locks (emu, cassowary, the moa and elephant
    birds): n points round, those below `lower` (in v) alternate long pointed tips (depth, hanging straight down) and
    notches. Pass as body(..., body_pts=shaggy_pts(F))."""
    rng = random.Random(seed)
    pts, k = [], 0
    for i in range(n):
        t = math.pi * (1 - 2 * i / n)          # from the rump round over the back to the breast and under
        u, v = math.cos(t + math.pi), -math.sin(t + math.pi)
        x, y = F(u, v)
        if v > lower:
            k += 1
            if k % 2:
                pts.append((x + rng.uniform(-2, 2), y + depth * F.H * rng.uniform(.8, 1.2), 0))
            else:
                pts.append((x, y - depth * F.H * .15))
        else:
            pts.append((x, y))
    return pts


def shp(p, pts, col, width=3.0, t=1.0):
    """an outlined smooth shape (whole-pixel numbers)"""
    return p.path(rsmooth(pts, t=t), col, width=width)


def line(p, pts, col, w=2.0, opacity=1.0):
    return p.stroke(rsmooth(pts, closed=False), col, w, opacity)


def strand(p, pts, widths, col, line=True, **kw):
    return p.path(strand_d(pts, widths, **kw), col, line)


def tube(p, pts, w, col, width=2.4):
    """an even-width tube along pts, round ends, outlined (two strokes: the outline colour w + 2*width wide, then the
    fill): legs and toes, a tenth of a strand's size"""
    d = _line_d(pts)
    p.stroke(d, outline(col), w + width * 2)
    p.stroke(d, col, w)
    return d


@contextmanager
def uclip(p, ds):
    """draw inside the UNION of several paths (a clipPath of several children)"""
    p._id += 1; cid = "c%d" % p._id
    p.defs.append('<clipPath id="%s">%s</clipPath>' % (cid, "".join('<path d="%s"/>' % d for d in ds)))
    p.out.append('<g clip-path="url(#%s)">' % cid)
    yield
    p.out.append("</g>")


def compact(p, min_len=60):
    """store every long path drawn more than once (a fill, its clip, its outline again) once, the copies pointing at
    it (<use>): call when the picture is done"""
    import re
    ids = {}
    for x in p.defs:
        m = re.match(r'<path id="(\w+)" d="([^"]*)"', x)
        if m: ids[m.group(2)] = m.group(1)
    seen = {}
    for e in p.out + p.defs:
        for d in re.findall(r'<path d="([^"]*)"', e):
            if len(d) >= min_len: seen[d] = seen.get(d, 0) + 1
    for d, n in seen.items():
        if n > 1 or d in ids:
            sid = ids.get(d) or share(p, d)
            key, use = '<path d="%s"' % d, '<use href="#%s"' % sid
            p.out = [e.replace(key, use) for e in p.out]
            p.defs = [x if x.startswith('<path id="%s"' % sid) else x.replace(key, use) for x in p.defs]


def union(p, ds, col, width=3.0):
    """paths ds filled col as ONE shape: each drawn with a double-width outline, then every fill again on top (the inner
    half of each outline -- the seams -- covered). The long paths are stored once (<use>)."""
    lc = outline(col)
    for d in ds: p.path(d, col, line=lc, width=width * 2)
    for d in ds: p.path(d, col, line=False)
    for d in ds:
        if len(d) > 120: share(p, d)


# ---- the body ----------------------------------------------------------------------------------------------------------------
# body profiles (u, v): the outline round the body frame, rump at u = -1
PROFILE = {
    "egg":    [(-1, -.05), (-.7, -.62), (-.1, -1), (.5, -.9), (.9, -.42), (1, .15), (.72, .72), (.15, 1), (-.45, .8), (-.82, .4)],
    "plump":  [(-1, -.05), (-.66, -.72), (-.05, -1.02), (.55, -.92), (.95, -.38), (1.02, .22), (.72, .82), (.12, 1.04), (-.5, .82), (-.86, .42)],
    "slim":   [(-1, 0), (-.6, -.6), (0, -.92), (.55, -.82), (.92, -.36), (.98, .16), (.66, .68), (.08, .9), (-.5, .66), (-.85, .32)],
    "boat":   [(-1, -.2), (-.62, -.8), (0, -1), (.6, -.86), (.96, -.36), (1, .2), (.78, .72), (.2, .95), (-.5, .9), (-.9, .5)],
    "round":  [(-1, 0), (-.7, -.7), (0, -1), (.7, -.7), (1, 0), (.7, .72), (0, 1), (-.7, .7)],
}


class Body:
    def __init__(self, p, F, ds, col, head):
        self.p, self.F, self.ds, self.col, self.head = p, F, ds, col, head

    def clip(self):
        return uclip(self.p, self.ds)


def body(p, F, head, col, *, neck=None, nw=None, profile="egg", extra=(), body_pts=None):
    """body (profile round frame F) + neck + head (cx, cy, rx, ry[, rot]) + extra paths, drawn as one union in col.
    neck: the neck's centre line from the body to the head (default: F(.78, -.45) to the head); nw: its widths there
    (one per point, or two). Returns a Body (b.clip() for markings; b.F; b.ds; b.head)."""
    hx, hy, rx, ry, *rot = head
    pts = body_pts or F.pts(PROFILE[profile] if isinstance(profile, str) else profile)
    ds = [rsmooth(pts)]
    if neck is not False:
        npts = neck or [F(.7, -.38), (hx - rx * .3, hy + ry * .2)]
        widths = nw or (min(F.H * 1.4, ry * 2.4), ry * 1.85)
        ds.append(strand_d(npts, widths, t=.8))
    ds.append(ell(hx, hy, rx, ry, rot[0] if rot else 0))
    ds += [d for d in extra if d]
    union(p, ds, col)
    return Body(p, F, ds, col, (hx, hy, rx, ry))


def water(p, y, x0=0, x1=256, col="#6fa8c8", depth=None):
    """open water from y down (a swimming bird: draw it after the bird's lower body -- it hides what is under the
    surface), a lighter ripple line on it"""
    depth = depth or (256 - y)
    p.path("M%s,%s Q%s,%s %s,%s T%s,%s V%s H%s Z" % (f(x0), f(y), f(x0 + 32), f(y - 3), f(x0 + 64), f(y), f(x1), f(y), f(y + depth), f(x0)),
           col, line=outline(col), width=2.5)
    for xx, yy, w in ((40, y + 12, 34), (150, y + 18, 46), (96, y + 28, 30), (210, y + 9, 26)):
        line(p, [(xx, yy), (xx + w / 2, yy - 2), (xx + w, yy)], shade(col, .35), 2.2)


def branch(p, pts, w, col="#7a5a3e", leaves=None, leaf_col="#5d8f3e", twig=None):
    """a short perch: a tapered branch along pts (thick end first), an optional side twig [(x, y), (x, y)] and leaves
    [(base, tip, w)]. Its ends are kept inside the frame (x 6 .. 250)."""
    pts = [tuple(q) for q in pts]
    lo, hi = 6 + w / 2, 250 - w / 2
    if pts[0][0] < lo: pts[0] = (lo, pts[0][1])
    if pts[-1][0] > hi: pts[-1] = (hi, pts[-1][1])
    if twig: strand(p, twig, (w * .55, w * .25), col, k=1)
    strand(p, pts, (w, w * .6), col, k=2)
    line(p, [(pts[0][0] + 6, pts[0][1] + w * .1), (pts[-1][0] - 10, pts[-1][1] + w * .1)], shade(col, -.25), 1.6)
    for base, tip, lw in leaves or ():
        leaf(p, base, tip, lw, leaf_col, width=2.4)
        line(p, [base, lerp(base, tip, .8)], shade(leaf_col, -.3), 1.4)


# ---- wings ----------------------------------------------------------------------------------------------------------------------
WING = {   # folded wing outlines (u along shoulder -> tip, v down across it, in units of the depth)
    "pointed": [(-.04, .4), (0, .04), (.3, -.03), (.66, .02), (1, .14, 0), (.8, .4), (.56, .7), (.3, .96), (.1, .94), (-.03, .72)],
    "round":   [(-.04, .4), (0, .04), (.32, -.03), (.7, .04), (.96, .2), (1, .3, 0), (.84, .5), (.58, .78), (.3, 1), (.1, .96), (-.03, .72)],
    "long":    [(-.03, .42), (0, .06), (.3, -.02), (.7, .03), (1, .12, 0), (.84, .3), (.6, .62), (.32, .94), (.1, .92), (-.02, .7)],
}


class Wing:
    def __init__(self, p, d, W, pts=()):
        self.p, self.d, self.W = p, d, W
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        self.box = (min(xs) - 4, min(ys) - 4, max(xs) + 4, max(ys) + 4) if pts else (0, 0, 256, 256)

    def clip(self):
        return self.p.clip(self.d)


def wing(p, sh, tip, depth, col, *, shape="pointed", prim=None, sec=None, cov=None, cov_to=.5, bars=(), tert=None,
         edges=True, edge_col=None, prim_from=.56, lines=3, scallop=False, rows=None):
    """a folded wing laid on the body: from the shoulder sh to the wing tip, `depth` px deep at its widest. Colours:
    col the whole (the secondaries), cov the lesser + median coverts (the front, u < cov_to), prim the primaries (the
    rear, u > prim_from), tert the tertials (a patch over the secondaries' back end), bars a list of (u0, u1, v, w, col)
    wing bars (a band at v across the wing from u0 to u1, w deep); edges: feather lines (lines over the primaries,
    scallops along the secondaries' trailing edge); rows: [(v, col)] coverts rows as scalloped bands (scaly backs).
    Returns a Wing (w.d, w.W the wing's frame (u, v) -> screen, w.clip())."""
    L = math.hypot(tip[0] - sh[0], tip[1] - sh[1])
    W = LF(sh, ang_of(sh, tip), L, depth)
    Wf = lambda u, v: W(u, -v)   # (the wing points left: its 'down' is the frame's minus y)
    pts = [(*Wf(u, v), *r) for u, v, *r in WING[shape]]
    d = rsmooth(pts)
    p.path(d, col)
    ec = edge_col or outline(col)
    with p.clip(d):
        if cov:
            mark(p, [Wf(-.1, -.1), Wf(cov_to + .05, -.1), Wf(cov_to + .02, .3), Wf(cov_to - .04, .52), Wf(cov_to * .5, .62), Wf(-.1, .6)], cov)
            if scallop:
                for i in range(4):
                    u = cov_to * (.1 + i * .27)
                    line(p, [Wf(u - .06, .5), Wf(u, .6), Wf(u + .07, .54)], outline(cov), 1.4)
        for u0, u1, v, w, bc in bars:
            mark(p, [Wf(u0, v - w / 2), Wf((u0 + u1) / 2, v - w / 2 - .03), Wf(u1, v - w / 2 + .04), Wf(u1, v + w / 2),
                     Wf((u0 + u1) / 2, v + w / 2 + .03), Wf(u0, v + w / 2)], bc)
        for v, rc in rows or ():
            for i in range(6):
                u = .05 + i * .14
                mark(p, [Wf(u - .08, v - .1), Wf(u + .08, v - .1), Wf(u + .08, v + .05), Wf(u, v + .12), Wf(u - .08, v + .05)], rc)
        if sec:
            mark(p, [Wf(.12, .62), Wf(.6, .44), Wf(.7, .7), Wf(.4, 1.1), Wf(.05, 1.1)], sec)
        if tert:
            mark(p, [Wf(.36, .05), Wf(.62, .12), Wf(.78, .3), Wf(.66, .55), Wf(.48, .62), Wf(.38, .4)], tert)
            line(p, [Wf(.4, .32), Wf(.56, .34), Wf(.7, .4)], outline(tert), 1.4)
        if prim:
            mark(p, [Wf(prim_from, -.2), Wf(1.2, -.2), Wf(1.2, .6), Wf(prim_from + .1, 1.1), Wf(prim_from - .06, .6)], prim)
        if edges:
            pc = outline(prim) if prim else ec
            for i in range(lines):
                s = (i + 1) / (lines + 1)
                line(p, [Wf(prim_from + .02 + s * .1, .34 + s * .3), Wf(.78 + s * .05, .2 + s * .2), Wf(.97, .15 + s * .04)], pc, 1.5)
            if scallop:
                for i in range(3):
                    u = .16 + i * .15
                    line(p, [Wf(u, .96 - i * .1), Wf(u + .05, .8 - i * .1), Wf(u + .1, .78 - i * .12)], ec, 1.4)
    p.path(d, "none", line=outline(col))
    return Wing(p, d, Wf, pts)


def spread_wing(p, root, tip, chord, col, *, tip_col=None, slots=0, lead_bend=.0, trail=None, under=None, slot_len=.18,
                side=1, trail_col=None, tip_from=.66):
    """a spread wing seen flat (flight, display): from the root (on the body) to the tip; chord its depth at the root.
    The leading edge bulges by lead_bend (fraction of the length, + to the left of travel), the trailing edge runs
    back to the tip; slots > 0 splits the hand into that many fingered primaries (eagles, vultures, storks).
    tip_col colours the outer third (black wing tips); under: a pale band along the leading edge; trail_col: a band
    along the trailing edge; side=-1 puts the leading edge on the other side of root -> tip (it goes on its left)."""
    L = math.hypot(tip[0] - root[0], tip[1] - root[1])
    W = LF(root, ang_of(root, tip), L, chord * side)
    lead = [W(0, -.5), W(.3, -.62 - lead_bend), W(.62, -.55 - lead_bend * .6)]
    if slots:
        hand = []
        for i in range(slots):
            t = i / max(1, slots - 1)
            u0 = 1 - slot_len * (1 - t) * .9
            hand += [(*W(u0 + slot_len * .1, -.42 + t * .55), 0), (*W(u0 - .05, -.3 + t * .55),)] if i < slots - 1 else []
        fingers = []
        for i in range(slots):
            t = i / max(1, slots - 1)
            fx = 1 - slot_len * t * .8
            fingers.append((*W(fx, -.36 + t * .5), 0))
            if i < slots - 1: fingers.append((*W(fx - slot_len, -.24 + t * .5 + .06), 0))
        pts = lead + fingers + [W(.62, .3), W(.3, trail if trail is not None else .5), W(0, .5)]
    else:
        pts = lead + [(*W(1, 0), 0), W(.7, .22), W(.35, trail if trail is not None else .5), W(0, .5)]
    d = rsmooth(pts, t=.9)
    p.path(d, col)
    with p.clip(d):
        if under: mark(p, [W(-.1, -.8), W(.7, -.8), W(.7, -.38), W(.3, -.36), W(-.1, -.3)], under)
        if trail_col: mark(p, [W(-.1, .34), W(.4, .3), W(.75, .12), W(1.2, -.1), W(1.2, 1), W(-.1, 1)], trail_col)
        if tip_col: mark(p, [W(tip_from, -1.5), W(1.3, -1.5), W(1.3, 1), W(tip_from - .04, 1)], tip_col)
    p.path(d, "none", line=outline(col))
    return d, W


# ---- tails --------------------------------------------------------------------------------------------------------------------------
TAIL = {  # (x along the tail 0..1, y across it in units of its width) -- the end shape by kind
    "square":   [(0, -.36), (.55, -.44), (1, -.5, 0), (1, .5, 0), (.55, .44), (0, .36)],
    "notch":    [(0, -.36), (.55, -.44), (1, -.5, 0), (.92, 0, 0), (1, .5, 0), (.55, .44), (0, .36)],
    "fork":     [(0, -.34), (.5, -.42), (1, -.56, 0), (.68, -.02, 0), (1, .5, 0), (.5, .4), (0, .34)],
    "deep":     [(0, -.3), (.4, -.4), (1, -.6, 0), (.42, 0, 0), (1, .55, 0), (.4, .36), (0, .3)],
    "fan":      [(0, -.3), (.6, -.5), (.92, -.42), (1, 0), (.92, .42), (.6, .5), (0, .3)],
    "round":    [(0, -.36), (.7, -.5), (.98, -.3), (1, .1), (.88, .44), (.5, .46), (0, .36)],
    "wedge":    [(0, -.36), (.55, -.46), (.85, -.32), (1, 0, 0), (.85, .32), (.55, .46), (0, .36)],
    "point":    [(0, -.4), (.5, -.36), (1, 0, 0), (.5, .36), (0, .4)],
}


def tail(p, base, ang, L, W, col, kind="square", lines=2, tip=None, tip_w=.18, edge=None):
    """a tail from base (under the rump) along ang (degrees; 180 straight back, ~200 cocked up, ~160 drooping), L long,
    W wide (the spread seen edge-on). tip: a colour for the end band (tip_w of its length); edge: a pale outer edge
    colour (a thin band along its top). Returns (d, frame)."""
    T = LF(base, ang, L, W)
    d = rsmooth(T.pts(TAIL[kind]), t=.8)
    p.path(d, col)
    if tip or edge or lines:
        with p.clip(d):
            if tip: mark(p, [T(1 - tip_w, -1), T(1.2, -1), T(1.2, 1), T(1 - tip_w, 1)], tip)
            if edge: mark(p, [T(0, -.6), T(1.2, -.7), T(1.2, -.34), T(0, -.22)], edge)
            for i in range(lines):
                y = -.25 + i * .5 / max(1, lines - 1) if lines > 1 else 0
                line(p, [T(.25, y * .7), T(.92, y)], outline(col), 1.4)
        p.path(d, "none", line=outline(col))
    return d, T


def streamer(p, base, pts, w, col, tip_col=None):
    """a long tail streamer / plume along pts from base, w wide, tapering to a point"""
    d = strand_d([base] + list(pts), (w, w * .5, 0) if len(pts) > 1 else (w, 0), tip=True)
    p.path(d, col)
    if tip_col:
        with p.clip(d): dot(p, *pts[-1], w * 2.2, w * 2.2, tip_col)
        p.path(d, "none", line=outline(col))
    return d


# ---- legs and feet -----------------------------------------------------------------------------------------------------------------
CLAW = "#2a2420"


def leg(p, top, knee, foot, col, w=8, *, toes="perch", toe=None, gy=G, by=None, claw=None, thigh=None, thigh_w=None,
        tibia=None, hind=True, fwd=1.0):
    """a bird's leg: from the top (inside the body) to the 'knee' (the ankle joint, below and usually behind) then the
    tarsus down to the foot at foot (x, y); the toes there. thigh: a colour for the feathered upper leg (trousers),
    drawn from top to knee, thigh_w wide; tibia: the bare upper leg's colour (waders; col by default).
    toes: perch (3 forward, 1 back), web (a webbed paddle), lobed (coot), talon (thick, big black claws), wader
    (long thin), ratite (3 heavy toes), feathered (grouse: the tarsus feathered in `thigh`), zygo (parrots: 2 forward,
    2 back); by: the branch top's y when perching (the toes curl over it). toe: toe length; fwd: -1 turns the foot back.
    All the leg's tubes are drawn outline-first then fill, so they join without seams."""
    tw = max(2.6, w * .62)
    toe = toe or w * 2.4
    cc = claw or CLAW
    fx, fy = foot
    gy = by if by is not None else gy
    perch = by is not None
    if thigh:
        strand(p, [top, lerp(top, knee, .55), knee], (thigh_w or w * 2.4, (thigh_w or w * 2.4) * .7), thigh)
    segs = []   # (pts, width, colour)
    if not thigh: segs.append(([top, knee], w * 1.25, tibia or col))
    if toes == "feathered":
        segs.append(([knee, (fx, fy - tw * .6)], w * 1.25, thigh or col))
    else:
        segs.append(([knee, (fx, fy - tw * .4)], w, col))
    claws = []
    fw = tw * (1.25 if toes == "talon" else .8 if toes in ("wader", "lobed") else .95 if toes == "ratite" else 1)
    ln = toe
    if toes == "web":
        pass
    elif perch:
        fronts = ((1.0, 1), (.72, .9)) if toes != "zygo" else ((.85, 1),)
        backs = (.45,) if toes != "zygo" else (.5, .32)
        for k, s in fronts:
            q = [(fx, fy - 1), (fx + ln * k * .55 * fwd, gy - 1), (fx + ln * k * .8 * fwd, gy + ln * .32 * k)]
            segs.append((q, fw, col if s == 1 else shade(col, -.12)))
            claws.append((q[-1], fw * (.9 if toes == "talon" else .6), fwd, True))
        if hind:
            for k in backs:
                q = [(fx, fy - 1), (fx - ln * k * .6 * fwd, gy), (fx - ln * k * .85 * fwd, gy + ln * .28 * k)]
                segs.insert(0, (q, fw, col))
                claws.append((q[-1], fw * (.9 if toes == "talon" else .5), -fwd, True))
    else:
        fronts = ((1.0, 1), (.7, .9)) if toes not in ("zygo",) else ((.8, 1),)
        backs = (.42,) if toes not in ("zygo",) else (.5, .3)
        if toes == "ratite": fronts, backs = ((1.0, 1), (.72, .9)), ()
        for k, s in fronts:
            end = (fx + ln * k * fwd, gy - fw * .5)
            segs.append(([(fx, gy - fw * .5), end], fw, col if s == 1 else shade(col, -.12)))
            if toes != "lobed": claws.append((end, fw * (.9 if toes in ("talon", "ratite") else .5), fwd, False))
        if hind:
            for k in backs:
                end = (fx - ln * k * fwd, gy - fw * .5)
                segs.insert(0, ([(fx, gy - fw * .5), end], fw, col))
                if toes == "talon": claws.append((end, fw * .9, -fwd, False))
    for pts, ww, c in segs:
        p.stroke(_line_d(pts), outline(c), ww + 4.8)
    for pts, ww, c in segs:
        p.stroke(_line_d(pts), c, ww)
    if toes == "web":
        shp(p, [(fx - toe * .25 * fwd, gy - 4), (fx + toe * .3 * fwd, gy - 4), (fx + toe * 1.05 * fwd, gy - 1, 0), (fx + toe * .95 * fwd, gy + 1.5, 0),
                (fx - toe * .35 * fwd, gy + 1.5, 0)], col, 2.4, t=.5)
        for k in (.5, .85): line(p, [(fx + toe * .1 * fwd, gy - 2), (fx + toe * k * fwd, gy)], outline(col), 1.2)
    if toes == "lobed":
        for j in range(3):
            x0 = fx + ln * (.2 + j * .28) * fwd
            oval(p, x0, gy - fw * .5, ln * .12, fw * 1.1, col, width=1.6)
    for (x, y), sz, dn, down in claws:
        p.path(_round(_claw_d(x, y, sz, dn, down)), cc, line=False)


def _line_d(pts):
    return rsmooth(pts, closed=False, t=.8) if len(pts) > 2 else "M%d,%d L%d,%d" % tuple(round(v) for v in (*pts[0][:2], *pts[1][:2]))


def _claw_d(x, y, s, dirn=1, down=False):
    """a small hooked claw at a toe tip (pointing in dirn: +1 forward, -1 back); down: hooking down (a perch)"""
    s = max(2.0, s)
    if down:
        return "M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" % (f(x - s * .5 * dirn), f(y - s * .3), f(x + s * .9 * dirn), f(y + s * .2),
                                                      f(x + s * .2 * dirn), f(y + s * 1.6), f(x + s * .2 * dirn), f(y + s * .4), f(x - s * .4 * dirn), f(y + s * .5))
    return "M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" % (f(x - s * .2 * dirn), f(y - s * .7), f(x + s * 1.3 * dirn), f(y - s * .7),
                                                  f(x + s * 1.5 * dirn), f(y + s * .5), f(x + s * .9 * dirn), f(y - s * .1), f(x - s * .2 * dirn), f(y + s * .45))


def legs(p, top, knee, foot, col, w=8, dx=10, far=None, **kw):
    """both legs: the far one dx behind (in shade), then the near one"""
    fc = far or shade(col, -.25)
    kw2 = dict(kw)
    if kw2.get("thigh"): kw2["thigh"] = shade(kw2["thigh"], -.2)
    leg(p, (top[0] - dx * .6, top[1]), (knee[0] - dx, knee[1]), (foot[0] - dx, foot[1]), fc, w, **kw2)
    leg(p, top, knee, foot, col, w, **kw)


# ---- beaks --------------------------------------------------------------------------------------------------------------------------
_DAG = ([(-.1, -.5), (.3, -.34), (.7, -.14), (1, .04, 0), (.7, .07), (.3, .09), (-.1, .09)],
        [(-.1, .07), (.5, .07), (.98, .06, 0), (.7, .18), (.3, .36), (-.1, .5)])
BEAK = {   # kind -> (upper mandible, lower mandible): points (x along 0..1 of L, y across in units of D; 0 a corner)
    "cone":     ([(-.1, -.5), (.35, -.4), (.75, -.17), (1, .08, 0), (.6, .12), (.2, .12), (-.1, .12)],
                 [(-.1, .1), (.5, .13), (.94, .1, 0), (.6, .32), (.2, .47), (-.1, .5)]),
    "dagger":   _DAG,
    "thin":     _DAG,
    "decurved": _DAG,
    "recurved": _DAG,
    "heavy":    ([(-.1, -.5), (.35, -.44), (.75, -.24), (1, .1, 0), (.8, .12), (.4, .11), (-.1, .1)],
                 [(-.1, .1), (.5, .12), (.92, .14, 0), (.6, .3), (.2, .45), (-.1, .5)]),
    "hook":     ([(-.1, -.5), (.3, -.54), (.65, -.4), (.92, -.12), (1, .25), (.9, .64, 0), (.84, .3), (.66, .17), (.3, .13), (-.1, .12)],
                 [(-.1, .1), (.4, .14), (.72, .2, 0), (.5, .36), (.2, .46), (-.1, .5)]),
    "parrot":   ([(-.1, -.5), (.25, -.62), (.65, -.55), (.95, -.2), (1, .25), (.84, .74, 0), (.74, .36), (.58, .2), (.3, .13), (-.1, .1)],
                 [(-.1, .08), (.35, .12), (.6, .2), (.68, .32, 0), (.56, .52), (.25, .62), (-.1, .54)]),
    "duck":     ([(-.1, -.5), (.15, -.42), (.5, -.3), (.85, -.28), (.98, -.18), (1, .05), (.92, .15), (.5, .15), (-.1, .15)],
                 [(-.1, .13), (.5, .15), (.9, .17), (.8, .3), (.3, .36), (-.1, .42)]),
    "spoon":    ([(-.1, -.5), (.3, -.26), (.66, -.22), (.88, -.38), (1, -.1), (.96, .14), (.7, .1), (-.1, .1)],
                 [(-.1, .08), (.7, .1), (.95, .16), (.8, .3), (.6, .22), (-.1, .4)]),
    "chicken":  ([(-.1, -.5), (.4, -.42), (.8, -.14), (1, .25, 0), (.8, .18), (.4, .13), (-.1, .11)],
                 [(-.1, .09), (.5, .13), (.85, .18, 0), (.5, .36), (-.1, .5)]),
    "seabird":  ([(-.1, -.5), (.4, -.34), (.8, -.28), (.95, -.15), (1, .16), (.93, .32, 0), (.85, .11), (.4, .09), (-.1, .09)],
                 [(-.1, .08), (.6, .08), (.88, .1, 0), (.72, .36), (.4, .38), (-.1, .5)]),
}
BEND = {"decurved": .2, "recurved": -.16, "thin": .02}


def beak(p, base, ang, L, D, col, kind="cone", *, lo=None, tip=None, tip_from=.72, cere=None, cere_to=.24, nail=None,
         width=2.6, curve=None, shape=None):
    """a bill from its base (the middle of its root, just inside the head's front) pointing along ang (degrees; 0
    straight right, + down), L long, D deep at the root. kind gives the shape (BEAK: cone thin dagger heavy hook parrot
    decurved recurved duck spoon chicken seabird); curve bends it (a fraction of L at the tip: + down); shape: your own
    (upper, lower) point lists. lo: the lower mandible's colour; tip: the tip's colour (from tip_from of the length);
    cere: the bare skin at the root of the upper mandible (raptors, parrots, pigeons); nail: a duck's nail colour.
    Returns the bill's frame (x, y in px along / across it)."""
    up, lw = shape or BEAK[kind]
    cv = BEND.get(kind, 0) if curve is None else curve
    T = LF(base, ang)
    P = lambda pts: [(*T(x * L, y * D + cv * L * x * x), *r) for x, y, *r in pts]
    ld = rsmooth(P(lw), t=.85)
    ud = rsmooth(P(up), t=.85)
    lc = lo or col
    p.path(ld, lc, width=width)
    if tip:
        with p.clip(ld): mark(p, P([(tip_from, -2), (1.4, -2), (1.4, 2), (tip_from, 2)]), tip)
        p.path(ld, "none", line=outline(lc), width=width)
    p.path(ud, col, width=width)
    if tip or cere or nail:
        with p.clip(ud):
            if tip: mark(p, P([(tip_from, -2), (1.4, -2), (1.4, 2), (tip_from, 2)]), tip)
            if cere: mark(p, P([(-.5, -2), (cere_to, -2), (cere_to, 2), (-.5, 2)]), cere)
            if nail: mark(p, P([(.86, -2), (1.2, -2), (1.2, .02), (.86, .02)]), nail)
        p.path(ud, "none", line=outline(col), width=width)
    T.P = P
    return T


def nostril(p, T, x, y, col, r=1.6):
    """a nostril on the bill whose frame beak() returned, at (x, y) in its 0..1 / D units"""
    dot(p, *T.P([(x, y)])[0], r * 1.5, r * .8, outline(col))


# ---- head parts --------------------------------------------------------------------------------------------------------------------------
def eye(p, x, y, r=4.0, *, iris="#1d1a18", ring=None, ring_w=None, pupil=None, glint=True):
    """the eye: a dark iris (or a coloured iris with a black pupil), a small glint, an optional bare / feathered eye ring
    (ring colour, ring_w its width in px)"""
    if ring:
        p.circle(x, y, r + (ring_w or max(1.6, r * .5)), ring, line=outline(ring), width=1.4)
    p.circle(x, y, r, iris, line="#151210" if pupil else False, width=1.2)
    if pupil: p.circle(x, y, r * .55, pupil, line=False)
    if glint: p.circle(x + r * .35, y - r * .38, max(.9, r * .3), "#ffffff", line=False)


def crest(p, base, tips, w, col, line=True):
    """a crest of pointed feathers from base to each tip (drawn as leaves, back ones first)"""
    for t in tips:
        leaf(p, base, t, w, col, round_=.35, line=line, width=2.4)


def comb(p, pts, col, n=5, h=10):
    """a chicken's serrated comb along pts (back -> front on the crown): n points h high"""
    xs = [lerp(pts[0], pts[-1], i / (n * 2)) for i in range(n * 2 + 1)]
    out = [pts[0]]
    for i, (x, y) in enumerate(xs[1:-1], 1):
        out.append((x, y - (h if i % 2 else h * .35), 0) if i % 2 else (x, y - h * .35))
    out.append(pts[-1])
    out += [(pts[-1][0] - 3, pts[-1][1] + 5), (pts[0][0] + 3, pts[0][1] + 5)]
    return shp(p, out, col, 2.4, t=.6)


def wattle(p, top, L, w, col):
    """a hanging wattle / lappet from top, L long"""
    return shp(p, [(top[0] - w * .5, top[1]), (top[0] + w * .5, top[1]), (top[0] + w * .55, top[1] + L * .7), (top[0], top[1] + L),
                   (top[0] - w * .55, top[1] + L * .65)], col, 2.2)


# ---- plumage patterns (call inside a clip) ----------------------------------------------------------------------------------------
def bars(p, box, col, gap=7.0, w=2.6, slant=0.0, curve=0.0):
    """thin bars across a region (barred bellies, tails): lines every gap px down the box, rising `slant` px over the
    width, bowed by curve px -- one path"""
    x0, y0, x1, y1 = box
    d, y = [], y0
    while y <= y1:
        d.append("M%d,%d Q%d,%d %d,%d" % tuple(round(v) for v in (x0, y, (x0 + x1) / 2, y + slant / 2 + curve * 2, x1, y + slant)))
        y += gap
    p.stroke(" ".join(d), col, w)


def vbars(p, box, col, gap=7.0, w=2.6, slant=0.0):
    x0, y0, x1, y1 = box
    d, x = [], x0
    while x <= x1:
        d.append("M%s,%s L%s,%s" % (f(x), f(y0), f(x + slant), f(y1)))
        x += gap
    p.stroke(" ".join(d), col, w)


def spots(p, box, col, r=2.2, gap=8.0, seed=1, jitter=.3, squash=1.0):
    """round spots in staggered rows over the box (one path: zero-length round-capped strokes)"""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    row, y, d = 0, y0, []
    while y <= y1:
        x = x0 + (gap / 2 if row % 2 else 0)
        while x <= x1:
            d.append("M%d,%dh0" % (round(x + rng.uniform(-1, 1) * gap * jitter), round(y + rng.uniform(-1, 1) * gap * jitter)))
            x += gap
        y += gap * .86; row += 1
    p.stroke("".join(d), col, 2 * r)


def scales(p, box, col, r=6.0, w=1.6, seed=1):
    """scaly feather edges: little downward arcs in rows (a pigeon's wing, a goose's back, a falcon's mantle)"""
    x0, y0, x1, y1 = box
    row, y, d = 0, y0, []
    while y <= y1:
        x = x0 + (r if row % 2 else 0)
        while x <= x1:
            d.append("M%d,%d q%d,%d %d,0" % (round(x - r), round(y), round(r), round(r * 1.1), round(2 * r)))
            x += r * 2
        y += r * 1.1; row += 1
    p.stroke("".join(d), col, w)


def streaks(p, box, col, L=7.0, w=2.2, gap=9.0, seed=1, slant=1.0):
    """short drop-shaped streaks (a thrush's breast, a lark's back), one path"""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    row, y, d = 0, y0, []
    while y <= y1:
        x = x0 + (gap / 2 if row % 2 else 0)
        while x <= x1:
            xx, yy = round(x + rng.uniform(-2, 2)), round(y + rng.uniform(-2, 2))
            d.append("M%s,%s q%s,%s %s,%s q%s,%s %s,%s" % (f(xx), f(yy), f(w), f(L * .5), f(slant), f(L), f(-w - slant), f(-L * .5), f(-slant), f(-L)))
            x += gap
        y += gap * .9; row += 1
    p.path("".join(d), col, line=False)


def vermic(p, box, col, gap=5.0, w=1.0):
    """vermiculation: fine wavy lines (a drake's flanks, a capercaillie's neck)"""
    x0, y0, x1, y1 = box
    y = y0
    while y <= y1:
        p.stroke("M%s,%s q4,-2 8,0" % (f(x0), f(y)) + " t8,0" * int((x1 - x0) / 8), col, w)
        y += gap


def rock(p, x0, x1, top, col="#9a948a", gy=G):
    """a boulder / ledge from x0 to x1, its flat-ish top at `top`, sitting on the ground (a raptor's or seabird's stand)"""
    w = x1 - x0
    d = shp(p, [(x0, gy, 0), (x0 + w * .04, top + (gy - top) * .35), (x0 + w * .2, top + 2), (x0 + w * .55, top - 1),
                (x1 - w * .12, top + 3), (x1, top + (gy - top) * .45), (x1 + 2, gy, 0)], col, t=.7)
    with p.clip(d):
        mark(p, [(x0 + w * .5, gy + 4), (x1, top + (gy - top) * .3), (x1 + 10, gy + 4)], shade(col, -.15))
        line(p, [(x0 + w * .3, top + 10), (x0 + w * .4, top + 22), (x0 + w * .36, top + 34)], outline(col), 1.6)
    p.path(d, "none", line=outline(col))
    return d


def ground(p, cx, w):
    p.shadow(cx, w)


def post(p, x0, x1, top, col="#8a6a4a"):
    """a wooden post / pile from the ground up to `top` (a perch for raptors, cormorants, shrikes)"""
    shp(p, [(x0, top + 2), (x0 + 4, top - 2), (x1 - 4, top - 2), (x1, top + 2), (x1 + 1, G + 2, 0), (x0 - 1, G + 2, 0)], col, t=.3)
    line(p, [(x0 + 8, top + 12), (x0 + 10, G - 8)], outline(col), 1.6)
    p.shadow((x0 + x1) / 2, (x1 - x0) * 1.8)


def trunk(p, x0, x1, col="#7a6248", top=-4, bark=True):
    """an upright tree trunk from the top of the frame to the ground between x0 and x1 (woodpeckers, treecreepers,
    a potoo's stump: give top), bark lines down it"""
    d = shp(p, [(x0, top), (x1, top), (x1 + 3, G + 2, 0), (x0 - 3, G + 2, 0)], col, t=.2)
    if bark:
        with p.clip(d):
            w = x1 - x0
            for k in range(1, 4):
                x = x0 + w * k / 4
                line(p, [(x, top), (x + 3, (top + G) / 2), (x - 2, G)], outline(col), 1.6)
        p.path(d, "none", line=outline(col))
    return d


def reeds(p, xs, col="#8a9a4a", top=60, gy=G):
    """a few reed / grass stems with pointed leaves standing behind a marsh bird"""
    for i, x in enumerate(xs):
        line(p, [(x, gy), (x + 4, (gy + top) / 2), (x + 2 + (i % 2) * 6, top + (i % 3) * 14)], shade(col, -.25), 3)
        leaf(p, (x + 2, gy - 40 - i * 7), (x + 26 * (1 if i % 2 else -1), gy - 90 - i * 5), 8, col, width=2)


def dashes(p, box, col, L=7.0, w=2.2, gap=9.0, seed=1, slant=1.0):
    """streaks as short round-capped strokes in one path (cheaper than streaks(): ~12 chars a mark)"""
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    row, y, d = 0, y0, []
    while y <= y1:
        x = x0 + (gap / 2 if row % 2 else 0)
        while x <= x1:
            d.append("M%d,%dl%s,%s" % (round(x + rng.uniform(-2, 2)), round(y + rng.uniform(-2, 2)), f(slant), f(L)))
            x += gap
        y += gap * .9; row += 1
    p.stroke("".join(d), col, w)


def pool(p, y, x0=12, x1=244, col="#6fa8c8", bottom=246):
    """a rounded patch of water inside the frame, its top at y (a swimming bird: draw it after the bird's lower body
    -- it hides what is under the surface); the gentle wave on top, rounded ends, two light ripples"""
    w = x1 - x0
    top = [(x0 + 4, y + 4)] + [(x0 + w * k / 8, y + (-2 if k % 2 else 1)) for k in range(1, 8)] + [(x1 - 4, y + 4)]
    d = rsmooth(top + [(x1, y + 14), (x1 - 8, bottom - 6), (x1 - w * .2, bottom), (x0 + w * .2, bottom), (x0 + 8, bottom - 6), (x0, y + 14)], t=.8)
    p.path(d, col, line=outline(col), width=2.5)
    for xx, yy, ww in ((x0 + w * .1, y + 14, 34), (x0 + w * .55, y + 20, 44), (x0 + w * .3, y + 32, 30)):
        line(p, [(xx, yy), (xx + ww / 2, yy - 2), (xx + ww, yy)], shade(col, .35), 2.2)
