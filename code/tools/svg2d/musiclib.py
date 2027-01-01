"""musiclib.py -- shared parts for 2D pictures of musical instruments (core.py's look).

Most stringed instruments are drawn UPRIGHT in a local frame -- the centre line x = cx, the head at the top -- and turned
with rot(p, cx, cy, ang) when the picture shows them at a slant.

STRINGED
  sym_d(cx, y0, L, W, prof)                 a mirror-symmetric body: prof = [(t, k), ...] right side top (t=0) to bottom
                                            (t=1), k the half width as a fraction of W; (t, k, 0) is a corner (violin
                                            corners, a balalaika's points). Returns the closed path
  wood_body(p, d, box, fill, grain_n, seed) a wooden body: fill, a shaded right edge band, grain lines, a light band
  strings(p, tops, bots, col, w)            one straight stroke per string from tops[i] to bots[i]
  fan(x0, x1, n) / spread(cx, w, n)         n x positions evenly from x0 to x1 / centred on cx over a width w
  frets(p, cx, y0, y1, w0, w1, n, col, k)   n fret lines across a neck tapering w0 -> w1, spaced like real frets (k<1)
  fingerboard(p, cx, y0, y1, w0, w1, fill)  a tapering board (returns its path)
  pegs_side(p, cx, ys, w, fill, L, sides)   friction pegs sticking out of a pegbox's sides (violin, oud, pipa, erhu)
  tuners(p, cx, ys, w, sides, fill)         geared machine heads: a small button out to each side, a post on the face
  scroll(p, cx, y, r, fill)                 a violin-family scroll seen from the front
  f_holes(p, cx, y, dx, h, col)             a pair of f-holes
  rosette(p, cx, cy, r, fill, rings, carved) a round sound hole with its rings (or a carved lattice rose: lute, oud)
  bridge(p, cx, y, w, h, fill, kind)        'violin' (arched with feet), 'guitar' (low bar with saddle), 'block'
  bow(p, a, b, stick, hair)                 a violin-family bow from a (frog) to b (tip): stick, hair ribbon, frog
BRASS / WIND
  brass_tube(p, d, w, fill)                 an open path drawn as brass tubing: outline, body, a light line along it
  bell_d(a, b, r0, r1, k)                   a flaring bell from throat a (radius r0) to rim b (radius r1), as a path
  bell(p, a, b, r0, r1, fill, k, mouth)     the bell drawn: flare body, the rim seen as a narrow ellipse (mouth: show
                                            the dark inside)
  valve(p, x, y, w, h, fill)                a piston valve casing with its finger button on top
  rotary(p, x, y, r, fill)                  a rotary valve's round cap with a lever
  wind_body(p, a, b, w0, w1, fill, sheen)   a straight conical woodwind / pipe from a to b (round ends optional)
  tone_holes(p, pts, r, col, ring)          finger holes (dark dots) or covered key cups (ring colour)
DRUMS
  drum_shell(p, cx, y, rx, ry, h, fill, head, hoop, rods)
                                            a cylinder drum seen a little from above: shell, top head ellipse, hoops top
                                            and bottom, tension lugs/rods round the shell; returns (shell_d, head_d)
  stick(p, a, b, w, fill)                   a drumstick / mallet shaft with a tip (kind 'tip' | 'ball' | 'felt')
KEYBOARDS
  keys_front(p, x, y, w, h, n, ...)         a straight-on keyboard: n naturals with sharps in groups of 2 and 3
  keys_top(p, P, x0, x1, z0, z1, y, ...)    the same seen from above through a projection P(X, Y, Z) -> (sx, sy)
"""
import math
from contextlib import contextmanager
from core import GROUND, shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE, arc_d
from householdlib import rod, seg, dots_d, eo

# ---- palette ----------------------------------------------------------------------------------------------------------
SPRUCE, SPRUCE_D = "#e7b866", "#c8913f"
MAPLE, VARNISH, VARNISH_D = "#d98a3a", "#c46a28", "#8a3f17"
WALNUT, ROSEWOOD, EBONY = "#7b4b2c", "#5e3322", "#2c2624"
PEAR, BOXWOOD, CANE = "#c98e55", "#e3c27e", "#d8bd7a"
BRASS, BRASS_D, BRASS_L = "#e0b04a", "#b98a2a", "#f6dc8e"
COPPER = "#cf7f45"
SILVER, NICKEL = "#cdd3da", "#b8c0c8"
STRING, GUT = "#e9e4d8", "#efe2bf"
SKIN = "#f1e6cc"
BLACK = "#2f3035"
IVORY = "#f6f1e3"
RED, GREEN, BLUE, GOLD = "#c8372d", "#3f7d4f", "#3a64a8", "#dcae3e"
WHITE = "#ffffff"


# ---- size savers: a path written once and drawn again by reference ------------------------------------------------------
def ref(p, d):
    """the id of d stored once in the picture's defs (repeat strokes, fills and clips then cost a few bytes each)"""
    refs = p.__dict__.setdefault("_refs", {})
    if d not in refs:
        refs[d] = "m%d" % len(refs)
        p.defs.append('<path id="%s" d="%s"/>' % (refs[d], d))
    return refs[d]


def use(p, d, fill="none", line=None, width=STROKE, opacity=1.0, cap=False):
    a = 'fill="%s"' % (fill or "none")
    if line: a += ' stroke="%s" stroke-width="%s" stroke-linejoin="round"%s' % (line, f(width), ' stroke-linecap="round"' if cap else "")
    if opacity < 1: a += ' opacity="%s"' % f(opacity)
    p.raw('<use href="#%s" %s/>' % (ref(p, d), a))


@contextmanager
def clip_ref(p, d):
    """like Pic.clip, but the clip path is the stored d (one clipPath per shape, reused)"""
    clips = p.__dict__.setdefault("_rclips", {})
    if d not in clips:
        p._id += 1
        clips[d] = "c%d" % p._id
        p.defs.append('<clipPath id="%s"><use href="#%s"/></clipPath>' % (clips[d], ref(p, d)))
    p.raw('<g clip-path="url(#%s)">' % clips[d])
    yield
    p.raw("</g>")


def body(p, d, fill, width=STROKE, line=True):
    """a filled outlined shape kept by reference (draw details with clip_ref(p, d), then outline_again)"""
    use(p, d, fill, outline(fill) if line is True else line, width)
    return d


def outline_again(p, d, fill, width=STROKE):
    use(p, d, "none", outline(fill), width)


def arc_a(cx, cy, rx, ry, a0, a1):
    """an open elliptic arc written with SVG arc commands (a0 -> a1 in degrees, 0 = +x, 90 = down): short to store"""
    pt = lambda a: (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
    n = max(1, int(math.ceil(abs(a1 - a0) / 170)))
    out = "M%s,%s" % tuple(f(v) for v in pt(a0))
    for i in range(1, n + 1):
        a = a0 + (a1 - a0) * i / n
        out += " A%s,%s 0 0 %d %s,%s" % (f(rx), f(ry), 1 if a1 > a0 else 0, *(f(v) for v in pt(a)))
    return out


def rot(p, cx, cy, a):
    return p.group("rotate(%s %s %s)" % (f(a), f(cx), f(cy)))


def fan(x0, x1, n):
    return [x0 + (x1 - x0) * i / max(1, n - 1) for i in range(n)]


def spread(cx, w, n):
    return fan(cx - w / 2, cx + w / 2, n)


# ---- stringed ---------------------------------------------------------------------------------------------------------
def sym_pts(cx, y0, L, W, prof):
    right = [(cx + W * q[1], y0 + L * q[0], *q[2:]) for q in prof]
    left = [(2 * cx - x, y, *r) for x, y, *r in reversed(right)]
    # the centre points (k == 0) are shared: drop the mirrored duplicates
    if prof[0][1] == 0: left = left[:-1]
    if prof[-1][1] == 0: left = left[1:]
    return right + left


def sym_d(cx, y0, L, W, prof, t=1.0):
    return smooth(sym_pts(cx, y0, L, W, prof), t=t)


def wood_body(p, d, box, fill, grain_n=4, seed=0, edge=.55, light=True, line=True, grain_col=None, vertical=True):
    """fill, a shaded band down the right edge, a few long grain lines (vertical: along the instrument), a light band"""
    x0, y0, x1, y1 = box
    use(p, d, fill, outline(fill) if line else None)
    with clip_ref(p, d):
        w = x1 - x0
        p.path(smooth([(x0 + w * (edge + .25), y0 - 4), (x1 + 8, y0 - 4), (x1 + 8, y1 + 4), (x0 + w * (edge + .3), y1 + 4),
                       (x0 + w * (edge + .38), (y0 + y1) / 2)]), shade(fill, -.16), line=False)
        gc = grain_col or shade(fill, -.22)
        parts = []
        for i in range(grain_n):
            k = (i + .5 + .3 * math.sin(seed * 1.7 + i * 2.1)) / grain_n
            if vertical:
                x = x0 + w * k
                parts.append(smooth([(x + 2.5 * math.sin(seed + i + j * 1.3), y0 + (y1 - y0) * j / 4) for j in range(5)], closed=False))
            else:
                y = y0 + (y1 - y0) * k
                parts.append(smooth([(x0 + w * j / 4, y + 2.5 * math.sin(seed + i + j * 1.3)) for j in range(5)], closed=False))
        p.stroke(" ".join(parts), gc, 1.2, .5)
        if light:
            p.path(smooth([(x0 + w * .12, y0 + (y1 - y0) * .1), (x0 + w * .22, y0 + (y1 - y0) * .3), (x0 + w * .2, y0 + (y1 - y0) * .7),
                           (x0 + w * .1, y0 + (y1 - y0) * .85), (x0 + w * .02, y0 + (y1 - y0) * .5)]), shade(fill, .3), line=False, opacity=.55)
    if line: outline_again(p, d, fill)
    return d


def strings(p, tops, bots, col=STRING, w=1.3, op=1.0):
    for a, b in zip(tops, bots):
        p.stroke(seg(a[0], a[1], b[0], b[1]), col, w, op)


def fingerboard(p, cx, y0, y1, w0, w1, fill=EBONY, r=3, line=True):
    d = poly([(cx - w0 / 2, y0), (cx + w0 / 2, y0), (cx + w1 / 2, y1), (cx - w1 / 2, y1)])
    if r: d = smooth([(cx - w0 / 2, y0, 0), (cx + w0 / 2, y0, 0), (cx + w1 / 2, y1 - r, 0), (cx + w1 * .3, y1), (cx - w1 * .3, y1), (cx - w1 / 2, y1 - r, 0)], t=.6)
    p.path(d, fill, line=line, width=2.2)
    return d


def frets(p, cx, y0, y1, w0, w1, n, col=SILVER, k=.94, width=1.6, dots=None, dot_col="#f1ead8"):
    """n fret lines from the nut (y0) down; spacing shrinks by k each fret, scaled so the last sits at y1"""
    gaps = [k ** i for i in range(n)]
    s = (y1 - y0) / sum(gaps)
    y, parts, ys = y0, [], []
    for g in gaps:
        y += g * s
        t = (y - y0) / ((y1 - y0) or 1)
        hw = (w0 + (w1 - w0) * t) / 2
        parts.append(seg(cx - hw, y, cx + hw, y)); ys.append(y)
    p.stroke(" ".join(parts), col, width)
    if dots:
        pts = []
        for i in dots:
            if i - 1 < len(ys):
                yy = (ys[i - 1] + (ys[i - 2] if i >= 2 else y0)) / 2
                pts.append((cx, yy))
        p.stroke(dots_d(pts), dot_col, 3.2)
    return ys


def pegs_side(p, cx, ys, w, fill=EBONY, L=14, sides=None, head=6, line=True):
    """friction pegs out of a pegbox w wide at the heights ys, alternating sides (or sides: list of -1/+1)"""
    sides = sides or [(-1 if i % 2 == 0 else 1) for i in range(len(ys))]
    for y, s in zip(ys, sides):
        x0 = cx + s * w / 2
        p.path(smooth([(x0, y - 2.2, 0), (x0 + s * L * .6, y - 2.6), (x0 + s * L, y - head * .8), (x0 + s * (L + 4), y),
                       (x0 + s * L, y + head * .8), (x0 + s * L * .6, y + 2.6), (x0, y + 2.2, 0)], t=.8), fill, line=line, width=2)


def tuners(p, cx, ys, w, sides=None, fill=SILVER, button=IVORY, post=True):
    sides = sides or [(-1 if i % 2 == 0 else 1) for i in range(len(ys))]
    for y, s in zip(ys, sides):
        x0 = cx + s * w / 2
        p.rect(min(x0, x0 + s * 7), y - 1.6, 7, 3.2, fill, width=1.4)
        p.oval(x0 + s * 11, y, 4.5, 3.4, button, width=1.8)
        if post: p.circle(x0 - s * w * .22, y, 2.2, fill, width=1.3)


def scroll(p, cx, y, r, fill):
    """a scroll seen from the front: the two cheeks of the volute and its eye"""
    d = smooth([(cx, y - r * 1.15), (cx + r * .95, y - r * .7), (cx + r * 1.05, y + r * .2), (cx + r * .55, y + r * .95),
                (cx - r * .55, y + r * .95), (cx - r * 1.05, y + r * .2), (cx - r * .95, y - r * .7)])
    p.path(d, fill)
    p.stroke(smooth([(cx - r * .65, y + r * .4), (cx - r * .7, y - r * .3), (cx, y - r * .75), (cx + r * .7, y - r * .3),
                     (cx + r * .65, y + r * .4)], closed=False), outline(fill), 1.6, .8)
    p.oval(cx, y - r * .1, r * .32, r * .38, shade(fill, -.25), width=1.6)
    return d


def f_holes(p, cx, y, dx, h, col=EBONY):
    for s in (-1, 1):
        x = cx + s * dx
        d = smooth([(x - s * h * .12, y - h * .5), (x + s * h * .04, y - h * .2), (x - s * h * .04, y + h * .2), (x + s * h * .1, y + h * .5)], closed=False)
        p.stroke(d, col, max(1.6, h * .07))
        p.stroke(dots_d([(x - s * h * .12, y - h * .5), (x + s * h * .1, y + h * .5)]), col, max(3, h * .16))
        p.stroke(seg(x - h * .07, y + h * .02, x + h * .07, y - h * .02), col, 1.2)


def rosette(p, cx, cy, r, hole=EBONY, ring=None, rings=2, carved=False, fill=None):
    ring = ring or "#6b3f22"
    for i in range(rings):
        p.circle(cx, cy, r + 3 + i * 3.2, "none", line=ring if i % 2 == 0 else shade(ring, .45), width=1.6)
    if carved:
        p.circle(cx, cy, r, shade(hole, .05), line=outline(hole), width=1.6)
        # a lattice rose: a star of crossing lines and a ring, in the soundboard's colour
        fc = fill or SPRUCE_D
        parts = []
        for i in range(6):
            a = math.radians(i * 30)
            parts.append(seg(cx - r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a)))
        with p.clip(oval_d(cx, cy, r, r)):
            p.stroke(" ".join(parts), fc, 1.6)
            p.circle(cx, cy, r * .55, "none", line=fc, width=1.6)
    else:
        p.circle(cx, cy, r, hole, line=outline(hole), width=1.8)


def bridge(p, cx, y, w, h, fill=MAPLE, kind="violin"):
    if kind == "violin":
        d = smooth([(cx - w / 2, y + h / 2, 0), (cx - w * .42, y - h * .2), (cx, y - h / 2), (cx + w * .42, y - h * .2), (cx + w / 2, y + h / 2, 0)], t=.8)
        p.path(d, shade(fill, .25), width=1.8)
    elif kind == "guitar":
        p.rect(cx - w / 2, y - h / 2, w, h, fill, r=h * .35, width=2)
        p.rect(cx - w * .32, y - h * .45, w * .64, 2.4, IVORY, line=False)
    else:
        p.rect(cx - w / 2, y - h / 2, w, h, fill, r=1.5, width=1.8)


def bow(p, a, b, stick="#6e3a1c", hair="#f2ece0", frog=EBONY):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    if ny > 0: nx, ny = -nx, -ny   # the stick above the hair
    off = 7
    # hair ribbon (straight), stick slightly cambered toward the hair in the middle
    ha = (x0 + ux * 10, y0 + uy * 10); hb = (x1 - ux * 3, y1 - uy * 3)
    p.stroke(seg(*ha, *hb), outline(hair), 4.2)
    p.stroke(seg(*ha, *hb), hair, 2.4)
    m = (x0 + ux * L * .5 + nx * off * .55, y0 + uy * L * .5 + ny * off * .55)
    sa = (x0 - ux * 4 + nx * off, y0 - uy * 4 + ny * off); sb = (x1 + nx * off * 1.1, y1 + ny * off * 1.1)
    p.tube(smooth([sa, m, sb], closed=False), stick, 3)
    # tip (head) and frog
    p.path(poly([sb, (x1 - ux * 1, y1 - uy * 1), (x1 - ux * 8 + nx * off * .9, y1 - uy * 8 + ny * off * .9)]), stick, width=2)
    fx, fy = x0 + ux * 6, y0 + uy * 6
    p.path(poly([(fx + nx * off, fy + ny * off), (fx + ux * 16 + nx * off, fy + uy * 16 + ny * off), (fx + ux * 9, fy + uy * 9),
                 (fx, fy)]), frog, width=2)
    p.circle(fx + ux * 7 + nx * off * .55, fy + uy * 7 + ny * off * .55, 1.6, "#e8eef2", line=False)


# ---- brass and wind --------------------------------------------------------------------------------------------------------
def brass_tube(p, d, w, fill=BRASS, light=True, width=2.4):
    use(p, d, "none", outline(fill), w + 2 * width, cap=True)
    use(p, d, "none", fill, w, cap=True)
    if light and w >= 4:
        with p.group("translate(-%s,-%s)" % (f(w * .18), f(w * .18))):
            use(p, d, "none", shade(fill, .55), max(1.2, w * .25), .8, cap=True)
    return d


def bell_d(a, b, r0, r1, k=3.0, n=8):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    nx, ny = -uy, ux
    side = []
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t ** k
        side.append((x0 + ux * L * t, y0 + uy * L * t, r))
    up = [(x + nx * r, y + ny * r) for x, y, r in side]
    dn = [(x - nx * r, y - ny * r) for x, y, r in reversed(side)]
    return smooth([(*up[0], 0)] + up[1:-1] + [(*up[-1], 0), (*dn[0], 0)] + dn[1:-1] + [(*dn[-1], 0)])


def bell(p, a, b, r0, r1, fill=BRASS, k=3.0, mouth=False, depth=.22, sheen=True):
    d = bell_d(a, b, r0, r1, k)
    body(p, d, fill, width=2.4)
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    if sheen:
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        nx, ny = -uy, ux
        if ny > 0 or (ny == 0 and nx > 0): nx, ny = -nx, -ny
        pts = [(x0 + ux * L * t + nx * (r0 + (r1 - r0) * t ** k) * .5, y0 + uy * L * t + ny * (r0 + (r1 - r0) * t ** k) * .5) for t in (.05, .5, .85)]
        with clip_ref(p, d):
            p.stroke(smooth(pts, closed=False), shade(fill, .55), max(1.5, r0 * .5), .8)
    rim = oval_d(x1, y1, r1 * depth, r1, rot=ang)
    p.path(rim, shade(fill, -.3) if mouth else shade(fill, .2), width=2.2)
    if mouth:
        p.oval(x1 + math.cos(math.radians(ang)) * r1 * depth * .2, y1 + math.sin(math.radians(ang)) * r1 * depth * .2,
               r1 * depth * .55, r1 * .72, shade(fill, -.55), rot=ang, line=False)
    return d


def valve(p, x, y, w, h, fill=BRASS, button=IVORY):
    """a piston valve casing centred on x, from y (top) down h, with its stem and finger button above"""
    p.rect(x - 1.6, y - 10, 3.2, 10, NICKEL, line=outline(NICKEL), width=1.2)
    p.oval(x, y - 11, w * .55, 3.2, button, width=1.8)
    p.rect(x - w / 2, y - 2, w, 5, shade(fill, .15), width=1.8)
    p.rect(x - w * .42, y + 3, w * .84, h - 6, fill, width=2)
    p.rect(x - w / 2, y + h - 4, w, 5, shade(fill, .15), width=1.8)
    p.stroke(seg(x - w * .2, y + 4, x - w * .2, y + h - 5), WHITE, w * .18, .55)


def rotary(p, x, y, r, fill=BRASS, lever=True, ang=-30):
    p.circle(x, y, r, shade(fill, -.08), line=outline(fill), width=2)
    p.circle(x, y, r * .62, shade(fill, .25), line=outline(fill), width=1.4)
    p.circle(x - r * .25, y - r * .25, r * .2, shade(fill, .6), line=False)
    if lever:
        a = math.radians(ang)
        p.tube(seg(x, y, x + math.cos(a) * r * 2.2, y + math.sin(a) * r * 2.2), NICKEL, 2.4, width=1.4)


def wind_body(p, a, b, w0, w1, fill, sheen=True, round_=False, line=True, width=STROKE):
    (x0, y0), (x1, y1) = a, b
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    if round_:
        from kitchenlib import capsule_d
        d = capsule_d(a, b, w0, w1)
    else:
        d = poly([(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2), (x1 - nx * w1 / 2, y1 - ny * w1 / 2),
                  (x0 - nx * w0 / 2, y0 - ny * w0 / 2)])
    p.path(d, fill, line=line, width=width)
    if sheen:
        if nx + ny > 0: nx, ny = -nx, -ny
        k0, k1 = w0 * .22, w1 * .22
        with p.clip(d):
            p.stroke(seg(x0 + nx * k0, y0 + ny * k0, x1 + nx * k1, y1 + ny * k1), shade(fill, .5), max(1.4, min(w0, w1) * .22), .8)
    return d


def tone_holes(p, pts, r, col="#1f1a17", ring=None, ring_w=1.6):
    if ring:
        for x, y in pts:
            p.circle(x, y, r, ring, line=outline(ring), width=ring_w)
            p.circle(x - r * .3, y - r * .3, r * .3, shade(ring, .6), line=False)
    else:
        p.stroke(dots_d(pts), col, 2 * r)


# ---- drums ------------------------------------------------------------------------------------------------------------------
def drum_shell(p, cx, y, rx, ry, h, fill, head=SKIN, hoop=NICKEL, rods=8, rod_col=NICKEL, hoop_h=5, lug=True, wrap=None):
    """a drum's shell (a cylinder seen from a little above): top at y (head ellipse rx, ry), h tall"""
    shell = "M%s,%s L%s,%s A%s,%s 0 0 0 %s,%s L%s,%s A%s,%s 0 0 0 %s,%s Z" % tuple(f(v) for v in (
        cx - rx, y, cx - rx, y + h, rx, ry, cx + rx, y + h, cx + rx, y, rx, ry, cx - rx, y))
    body(p, shell, fill)
    with clip_ref(p, shell):
        p.rect(cx + rx * .45, y - ry - 5, rx, h + 2 * ry + 10, shade(fill, -.18), line=False)
        p.rect(cx - rx * .7, y - ry - 5, rx * .18, h + 2 * ry + 10, shade(fill, .35), line=False, opacity=.6)
        if wrap: wrap(shell)
    outline_again(p, shell, fill)
    if rods:
        rs, lugs = [], []
        for i in range(rods):
            a = math.radians(180 - (i + .5) * 180 / rods)
            x = cx + rx * math.cos(a)
            if abs(math.cos(a)) > .97: continue
            yo = ry * math.sin(a)
            rs.append(seg(x, y + yo + hoop_h, x, y + h + yo - hoop_h))
            lugs.append(seg(x, y + h / 2 + yo - 2, x, y + h / 2 + yo + 2))
        p.stroke(" ".join(rs), rod_col, 2.4)
        if lug:
            lg = " ".join(lugs)
            use(p, lg, "none", outline(rod_col), 8.6, cap=True)
            use(p, lg, "none", rod_col, 5.8, cap=True)
    # hoops
    hb = arc_a(cx, y + h, rx, ry, 180, 0)
    use(p, hb, "none", outline(hoop), hoop_h + 4, cap=True)
    use(p, hb, "none", hoop, hoop_h, cap=True)
    hd = oval_d(cx, y, rx, ry)
    p.path(oval_d(cx, y + hoop_h * .5, rx + 1, ry + 1), hoop, line=outline(hoop), width=2)
    p.path(hd, head, line=outline(hoop), width=2)
    p.oval(cx - rx * .3, y - ry * .2, rx * .32, ry * .32, shade(head, .5), line=False, opacity=.7)
    return shell, hd


def stick(p, a, b, w=5, fill="#e3b77a", kind="tip", head=None):
    rod(p, a, b, w, fill, w * .8)
    if kind == "ball":
        p.circle(b[0], b[1], w * 1.3, head or fill, width=2)
    elif kind == "felt":
        p.circle(b[0], b[1], w * 1.6, head or "#f0ece2", width=2)
        p.circle(b[0] - w * .5, b[1] - w * .5, w * .45, WHITE, line=False, opacity=.6)


# ---- keyboards ----------------------------------------------------------------------------------------------------------------
SHARP_AFTER = (0, 1, 3, 4, 5)   # within an octave of 7 naturals starting at C: C#, D#, F#, G#, A#


def keys_front(p, x, y, w, h, n, nat=IVORY, sharp=BLACK, start=0, sh=.6, line="#4a4640", sw=.6):
    kw = w / n
    p.rect(x, y, w, h, nat, line=line, width=1.8)
    p.stroke(" ".join(seg(x + kw * i, y, x + kw * i, y + h) for i in range(1, n)), line, 1.1)
    parts = []
    for i in range(n - 1):
        if (i + start) % 7 in SHARP_AFTER:
            parts.append("M%s,%sv%s" % (f(x + kw * (i + 1)), f(y + 1.2), f(h * sh - 2.4)))
    if parts:
        # the black keys as short thick strokes (outline, then fill): far shorter than one rectangle each
        p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % ("".join(parts), outline(sharp), f(kw * sw + 2.4)))
        p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % ("".join(parts), sharp, f(kw * sw)))


def keys_top(p, P, x0, x1, z0, z1, y, n, nat=IVORY, sharp=BLACK, start=0, front_h=3, line="#4a4640", sl=.62, sw=.6):
    """naturals between X = x0..x1 at the front edge Z = z0 running back to z1, top surface at height y"""
    kw = (x1 - x0) / n
    top = poly([P(x0, y, z0), P(x1, y, z0), P(x1, y, z1), P(x0, y, z1)])
    p.path(poly([P(x0, y, z0), P(x1, y, z0), P(x1, y - front_h, z0), P(x0, y - front_h, z0)]), shade(nat, -.12), line=line, width=1.6)
    p.path(top, nat, line=line, width=1.6)
    p.stroke(" ".join(poly([P(x0 + kw * i, y, z0), P(x0 + kw * i, y, z1)], closed=False) for i in range(1, n)), line, 1)
    parts = []
    for i in range(n - 1):
        if (i + start) % 7 in SHARP_AFTER:
            a, b = x0 + kw * (i + 1 - sw / 2), x0 + kw * (i + 1 + sw / 2)
            zb = z1 - (z1 - z0) * sl
            parts.append(poly([P(a, y, zb), P(b, y, zb), P(b, y, z1), P(a, y, z1)]))
    if parts: p.path(" ".join(parts), sharp, line=outline(sharp), width=1)
    return top
