"""birdlib2.py -- additions on top of birdlib.py for the second birds batch (birds_b.py): the registering wrapper with
shift / scale and a leaner write-out, and a few parts birdlib has not got -- an owl's facial disc and ear tufts, a
pelican's pouch, a hornbill's casque, a peacock's train of eyes, a ratite's shaggy plumage, a hoopoe's fan crest."""
import math, re
from core import GROUND, asset, shade, outline, mix, f
from quadlib import rsmooth, strand_d, lerp, dot
from birdlib import LF, WING, ang_of, mark, shp, line, ell
from quadlib2 import inside

G = GROUND
_D = re.compile(r'd="([^"]*)"')
_NUM = re.compile(r"-?\d+\.\d+")
_STROKE = re.compile(r'<path d="([^"]*)" (fill="none" stroke=[^>]*)/>$')
_CLIP = re.compile(r'<clipPath id="(\w+)">(.*)</clipPath>$')


def _lean(s):
    """whole-pixel numbers in a big path's d; small paths (claws, glints) keep their tenths"""
    def one(m):
        d = m.group(1)
        v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", d)]
        if len(v) < 8: return m.group(0)
        xs, ys = v[0::2], v[1::2]
        if max(xs) - min(xs) < 24 and max(ys) - min(ys) < 24: return m.group(0)
        return 'd="%s"' % _NUM.sub(lambda n: str(round(float(n.group()))), d)
    return _D.sub(one, s)


def compact(p):
    """the picture written leaner, drawing the same: whole-pixel numbers in big paths, runs of line-only paths with the
    same stroke merged, repeated elements dropped, clip paths of the same shape shared"""
    out = []
    for e in (_lean(e) for e in p.out):
        if out and e == out[-1] and not e.startswith("<g") and not e.startswith("</"): continue
        m1, m2 = _STROKE.match(e), out and _STROKE.match(out[-1])
        if m1 and m2 and m1.group(2) == m2.group(2):
            out[-1] = '<path d="%s %s" %s/>' % (m2.group(1), m1.group(1), m1.group(2)); continue
        out.append(e)
    seen, alias, defs = {}, {}, []
    for e in (_lean(e) for e in p.defs):
        m = _CLIP.match(e)
        if m and m.group(2) in seen: alias[m.group(1)] = seen[m.group(2)]; continue
        if m: seen[m.group(2)] = m.group(1)
        defs.append(e)
    if alias:
        out = [re.sub(r'url\(#(\w+)\)', lambda u: "url(#%s)" % alias.get(u.group(1), u.group(1)), e) for e in out]
    p.out[:], p.defs[:] = out, defs


def bird(id_, title, note=None, dx=0, dy=0, s=1.0, group="animals/birds/", three="creatures/birds/"):
    """register animals/birds/<id_> (3-D key creatures/birds/<id_>); dx, dy shift the picture, s scales it about the
    middle of the ground line (a tall bird drawn smaller to fit)"""
    def wrap(fn):
        def draw(p):
            if not (dx or dy or s != 1): fn(p)
            else:
                tr = "translate(%d,%d)" % (dx, dy)
                if s != 1: tr += " translate(128,%d) scale(%s) translate(-128,-%d)" % (G, s, G)
                with p.group(tr): fn(p)
            compact(p)
        asset(group + id_, title, three_d=three + id_, **({"note": note} if note else {}))(draw)
        return fn
    return wrap


# ---- owls ---------------------------------------------------------------------------------------------------------------------
def facial_disc(p, cx, cy, rx, ry, col, rim=None, rim_w=3.0, tilt=0):
    """an owl's facial disc seen three-quarter: a flat oval of col, its rim (the ruff) a darker ring"""
    d = ell(cx, cy, rx, ry, tilt)
    if rim: p.path(ell(cx, cy, rx + rim_w, ry + rim_w, tilt), rim, line=False)
    p.path(d, col, line=False)
    return d


def owl_eye(p, x, y, r, iris, lid=None):
    """an owl's big round front-facing eye: the coloured iris, the big black pupil, a glint; lid: a heavy brow colour
    over the top of the eye (the stare)"""
    p.circle(x, y, r, iris, line="#151210", width=1.6)
    p.circle(x, y, r * .55, "#151210", line=False)
    p.circle(x + r * .3, y - r * .32, max(1, r * .22), "#ffffff", line=False)
    if lid:
        p.path("M%s,%s Q%s,%s %s,%s Q%s,%s %s,%s Z" % (f(x - r - 1), f(y - r * .2), f(x), f(y - r * 1.5), f(x + r + 1), f(y - r * .2),
                                                       f(x), f(y - r * .8), f(x - r - 1), f(y - r * .2)), lid, line=False)


def tufts(p, base, tips, w, col, line_col=None):
    """ear tufts: pointed feather bunches from base to each tip"""
    for b, t in zip(base, tips):
        p.leaf(b, t, w, col, round_=.3, width=2.4)


# ---- bills and heads -----------------------------------------------------------------------------------------------------------
def pouch(p, base, tip, depth, col):
    """a pelican's throat pouch slung under the bill from base to tip, depth deep at its belly"""
    (x0, y0), (x1, y1) = base, tip
    pts = [(x0, y0), (x1, y1, 0), (x1 - (x1 - x0) * .25, y1 + depth * .55), ((x0 + x1) / 2, y0 + depth),
           (x0 - 4, y0 + depth * .6)]
    return shp(p, pts, col, 2.6, t=.8)


def casque(p, pts, col, ridge=None):
    """a hornbill's casque on the bill: an outlined smooth shape (pts round it), an optional ridge line colour"""
    d = shp(p, pts, col, 2.6, t=.8)
    if ridge: line(p, [pts[0], pts[len(pts) // 2 - 1]], ridge, 1.6)
    return d


def fan_crest(p, base, n, L, a0, a1, col, tip=None, w=7, tip_from=.7):
    """a fan of separate crest feathers (a hoopoe's, a cockatoo's) from base, n of them from angle a0 to a1 (degrees,
    screen), L long; tip: a colour for their ends"""
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / max(1, n - 1))
        L2 = L * (1 - .25 * abs(i - (n - 1) * .55) / n)
        t = (base[0] + math.cos(a) * L2, base[1] + math.sin(a) * L2)
        p.leaf(base, t, w, col, round_=.6, width=2)
        if tip:
            p.leaf(lerp(base, t, tip_from), t, w * .8, tip, round_=.6, width=1.6)


# ---- patterns ---------------------------------------------------------------------------------------------------------------------
def eyespots(p, centres, r, cols):
    """a peacock's ocelli: nested ovals at each centre (cols from the outside in), each r big"""
    k = len(cols)
    for i, c in enumerate(cols):
        rr = r * (1 - i / (k + .4))
        p.path("".join("M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0" % (f(x - rr), f(y), f(rr), f(rr * 1.25), f(2 * rr), f(rr), f(rr * 1.25), f(-2 * rr))
                       for x, y in centres), c, line=False)


def dots(p, centres, r, col, squash=1.0):
    """little round dots at the given centres, one path (pearl spots: a guineafowl, a starling)"""
    if not centres: return
    p.path("".join("M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0" % (f(x - r), f(y), f(r), f(r * squash), f(2 * r), f(r), f(r * squash), f(-2 * r))
                   for x, y in centres), col, line=False)


def grid_pts(box, gap, stagger=True):
    x0, y0, x1, y1 = box
    out, row, y = [], 0, y0
    while y <= y1:
        x = x0 + (gap / 2 if stagger and row % 2 else 0)
        while x <= x1:
            out.append((x, y)); x += gap
        y += gap * .86; row += 1
    return out


def hair(p, pts, col, n=8, L=10, w=1.6, ang=110, seed=1):
    """shaggy hair-like plumage (a kiwi's, a moa's, an emu's): short strokes along the outline pts, hanging at ang
    degrees, one path"""
    d = []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        for k in range(n):
            x, y = lerp(a, b, (k + .5) / n)
            r = math.radians(ang + ((k * 37 + i * 11 + seed * 7) % 21 - 10))
            d.append("M%s,%s q%s,%s %s,%s" % (f(x), f(y), f(math.cos(r) * L * .3 + 2), f(math.sin(r) * L * .5),
                                               f(math.cos(r) * L), f(math.sin(r) * L)))
    p.stroke("".join(d), col, w)


# ---- lean patterns: only the marks that show ----------------------------------------------------------------------------------------
def wing_d(sh, tip, depth, shape="pointed"):
    """the outline wing() will draw for these arguments (to keep a pattern off the part the wing will cover)"""
    L = math.hypot(tip[0] - sh[0], tip[1] - sh[1])
    W = LF(sh, ang_of(sh, tip), L, depth)
    return rsmooth([(*W(u, -v), *r) for u, v, *r in WING[shape]])


def test(ins=(), outs=(), margin=0.0):
    """(x, y) -> bool: inside one of the outlines `ins` (by their control polygons) and in none of `outs`"""
    a = [inside(d, margin) for d in ins]
    b = [inside(d) for d in outs]
    return lambda x, y: any(t(x, y) for t in a) and not any(t(x, y) for t in b)


def scales2(p, box, col, ok, r=6.0, w=1.6):
    """birdlib.scales, writing only the arcs whose middle passes ok"""
    x0, y0, x1, y1 = box
    row, y, d = 0, y0, []
    while y <= y1:
        x = x0 + (r if row % 2 else 0)
        while x <= x1:
            if ok(x, y + r * .5):
                d.append("M%s,%s q%s,%s %s,0" % (f(x - r), f(y), f(r), f(r * 1.1), f(2 * r)))
            x += r * 2
        y += r * 1.1; row += 1
    if d: p.stroke("".join(d), col, w)


def streaks2(p, box, col, ok, L=7.0, w=2.2, gap=9.0, slant=1.0, seed=1):
    """birdlib.streaks, writing only the streaks that start where ok"""
    import random
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    row, y, d = 0, y0, []
    while y <= y1:
        x = x0 + (gap / 2 if row % 2 else 0)
        while x <= x1:
            xx, yy = round(x + rng.uniform(-2, 2)), round(y + rng.uniform(-2, 2))
            if ok(xx, yy + L * .5):
                d.append("M%s,%s q%s,%s %s,%s q%s,%s %s,%s" % (f(xx), f(yy), f(w), f(L * .5), f(slant), f(L), f(-w - slant), f(-L * .5), f(-slant), f(-L)))
            x += gap
        y += gap * .9; row += 1
    if d: p.path("".join(d), col, line=False)


def dots2(p, box, gap, r, col, ok, stagger=True):
    """dots on a grid over box where ok (one path)"""
    dots(p, [q for q in grid_pts(box, gap, stagger) if ok(*q)], r, col)


def plume(p, pts, r0, r1, col, edge=None, n=9):
    """a soft fluffy plume (an ostrich's): a drooping chain of overlapping round puffs along a smooth line through pts,
    r0 at the root to r1 at the tip, wavy scalloped edges; a light edge line (no hard outline) drawn under all fills"""
    from buglib import cr_pts
    P = cr_pts(pts, 6)
    m = len(P) - 1
    cs = [(P[round(m * i / (n - 1))], r0 + (r1 - r0) * i / (n - 1)) for i in range(n)]
    ec = edge or shade(col, -.18)
    d = "".join("M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0" % (f(x - r), f(y), f(r), f(r), f(2 * r), f(r), f(r), f(-2 * r)) for (x, y), r in cs)
    p.path(d, col, line=ec, width=3.2)
    p.path(d, col, line=False)
    for (x, y), r in cs[1::2]:
        p.stroke("M%s,%s q%s,%s %s,0" % (f(x - r * .6), f(y + r * .2), f(r * .6), f(r * .5), f(r * 1.2)), ec, 1.2)
