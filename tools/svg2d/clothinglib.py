"""clothinglib.py -- shared parts for 2D pictures of clothing (core.py's look): garments laid flat, front view, like a
shop icon, or hanging on an invisible body. Everything is symmetric about a centre line cx (128 by default), so a
garment is given by its RIGHT half and mirrored.

  M(pts, cx)                                the points mirrored about x = cx (order reversed)
  sym_d(half, cx, t)                        a closed smooth outline from a right HALF: points (dx, y[, 0 corner]) from the
                                            top centre round the right side to the bottom centre (dx = offset from cx)
  both(p, pts, fill, cx, t)                 a shape (absolute right-side points) and its mirror image; returns (dR, dL)
  sleeve_pts(sh, pit, L, ang, cuff, flare, bend)   a sleeve from the armhole seam sh-pit (right side), L long, at ang
                                            degrees below the horizontal (0 out, 90 down), cuff wide at its end;
                                            returns (points, cuff_quad) -- cuff_quad is the band at its end
  sleeves(p, sh, pit, L, ang, cuff, fill, cx, cuff_fill, cuff_h, ...)   both sleeves (+ their cuffs); returns paths
  top_half(neck, shoulder, pit, hem, waist, hem_dip)   the right half of a top: neck=(half width, y, back dip)
  neckline(p, cx, nw, ny, depth, back, inside, band, kind)   the visible inside of the back neck between the back and
                                            front necklines, and a rib band along the front: kinds "round", "v", "boat"
  trousers_half(waist, hip, crotch, hem_out, hem_in, rise)   the right half of trousers / shorts
  skirt_half(waist, hem, mid)               the right half of a skirt from the waist band down
  band(p, pts, w, fill)                     a band (waistband, belt, obi) along a centre line as a filled ribbon
  buttons(p, pts, r, fill) / zipper(p, x, y0, y1, ...) / placket(p, cx, y0, y1, w, fill, n)
  pocket(p, kind, x, y, w, h, fill)         kinds patch, flap, welt, jean (a curved front pocket of the RIGHT side)
  collar(p, kind, cx, y, w, fill, ...)      point (shirt), notch (lapels), shawl, mandarin, peter, polo
  stitch(p, d, col)                         dashed top stitching
  creases(p, lines, col)                    soft fold lines (furniturelib.folds)
  stripes / checks / tartan / knit / rib / dots   patterns clipped to a garment path d over a box
  fur_d(pts, w, jag, seed)                  a fluffy, ragged band along an open centre line (fur trim, a stole)
  scallop_d(pts, r)                         an open scalloped edge along a polyline (lace, frills)
  ruffle(p, pts, w, fill)                   a gathered frill along a centre line
  silk(p, d, lines, col)                    soft light sheen strokes clipped to d (silk, satin)
"""
import math, random
from core import shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE
from householdlib import dashed, seg, dots_d, eo
from furniturelib import folds, ribbon_d

CX = 128
# palette
COTTON_W, LINEN, WOOL_G, DENIM, DENIM_L = "#f4f4f1", "#e9dfc6", "#8a8f96", "#3d5f8f", "#6d8fbd"
LEATHER, LEATHER_D, SUEDE, CAMEL, KHAKI = "#8a5530", "#5e3820", "#b07d50", "#c9a273", "#c2ae7d"
NAVY, BLACK, CHARCOAL, BURGUNDY, FOREST = "#2d3b5a", "#2e3035", "#4b4f57", "#8a2b3a", "#3e6b4a"
RED, YELLOW, GOLD, SILVER, SILK_R = "#c8413a", "#f2c434", "#d8ad3f", "#c9ced4", "#c23b4e"
WHITE, IVORY, CREAM, PINK, SKY = "#ffffff", "#f7f1e1", "#efe4c8", "#e8a2b0", "#8fbfe0"
BTN = "#e9e4d8"


# ---- symmetry ---------------------------------------------------------------------------------------------------------
def M(pts, cx=CX):
    return [(2 * cx - x, y, *c) for x, y, *c in reversed(pts)]


def Mx(pts, cx=CX):
    """mirrored about x = cx, the order kept (so index i is still the same part of the shape)"""
    return [(2 * cx - x, y, *c) for x, y, *c in pts]


def full(half, cx=CX):
    """the closed point list of a right half mirrored (centre points with dx == 0 are not doubled)"""
    R = [(cx + dx, y, *c) for dx, y, *c in half]
    L = [(cx - dx, y, *c) for dx, y, *c in reversed(half) if abs(dx) > 1e-6]
    return R + L


def sym_d(half, cx=CX, t=1.0):
    return smooth(full(half, cx), t=t)


def both(p, pts, fill, cx=CX, t=1.0, line=True, width=STROKE, closed=True):
    if closed:
        a = p.path(smooth(pts, t=t), fill, line, width)
        b = p.path(smooth(M(pts, cx), t=t), fill, line, width)
    else:
        a = p.stroke(smooth(pts, closed=False, t=t), fill, width)
        b = p.stroke(smooth(M(pts, cx), closed=False, t=t), fill, width)
    return a, b


# ---- sleeves ----------------------------------------------------------------------------------------------------------
def sleeve_pts(sh, pit, L, ang, cuff, flare=1.0, bend=0.0, cuff_h=0):
    """sleeve outline (right side). flare widens the middle (1 straight taper; >1 a bell / bishop sleeve);
    bend sags the middle down by bend * L. Returns (points, cuff quad or None)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = math.sin(a), -math.cos(a)      # 'up' side normal (outer edge)
    mx, my = (sh[0] + pit[0]) / 2, (sh[1] + pit[1]) / 2
    root = math.hypot(sh[0] - pit[0], sh[1] - pit[1])
    cc = (mx + ux * L, my + uy * L)
    co = (cc[0] + nx * cuff / 2, cc[1] + ny * cuff / 2)
    ci = (cc[0] - nx * cuff / 2, cc[1] - ny * cuff / 2)
    hw = (root / 2 + cuff / 2) / 2 * flare
    mid = (mx + ux * L * .55, my + uy * L * .55 + bend * L)
    om = (mid[0] + nx * hw, mid[1] + ny * hw)
    im = (mid[0] - nx * hw, mid[1] - ny * hw)
    pts = [(*sh, 0), om, (*co, 0), (*ci, 0), im, (*pit, 0)]
    cq = None
    if cuff_h:
        bo = (co[0] - ux * cuff_h, co[1] - uy * cuff_h)
        bi = (ci[0] - ux * cuff_h, ci[1] - uy * cuff_h)
        cq = [bo, co, ci, bi]
    return pts, cq


def sleeves(p, sh, pit, L, ang, cuff, fill, cx=CX, cuff_fill=None, cuff_h=0, flare=1.0, bend=0.0, t=.7, cuff_rib=False):
    """both sleeves (drawn first, so the body's armhole outline lies over their roots); returns (dR, dL)"""
    pts, cq = sleeve_pts(sh, pit, L, ang, cuff, flare, bend, cuff_h)
    out = []
    for P, Q in ((pts, cq), (M(pts, cx), M(cq, cx) if cq else None)):
        d = p.path(smooth(P, t=t), fill)
        out.append(d)
        if Q:
            qd = poly(Q)
            with p.clip(d):
                p.path(qd, cuff_fill or shade(fill, -.08))
            if cuff_rib:
                rib_q(p, Q, shade(cuff_fill or fill, -.25))
    return tuple(out)


def rib_q(p, Q, col, n=7, w=1.2):
    """rib lines across a quad Q = [a, b, c, d] (lines from a-d to b-c)"""
    (ax, ay), (bx, by), (cx_, cy), (dx, dy) = Q
    segs = []
    for i in range(1, n):
        t = i / n
        segs.append(seg(ax + (dx - ax) * t, ay + (dy - ay) * t, bx + (cx_ - bx) * t, by + (cy - by) * t))
    p.stroke(" ".join(segs), col, w, .7)


# ---- bodies -----------------------------------------------------------------------------------------------------------
def top_half(neck, shoulder, pit, hem, waist=None, hem_dip=0, back_dip=None):
    """right half of a top: neck = (half width, y at the shoulder seam, back neck dip); shoulder, pit = (dx, y);
    hem = (dx, y); waist = (dx, y) to nip it in; hem_dip curves the hem's centre down"""
    nw, ny, bd = neck
    h = [(0, ny + bd), (nw, ny, 0), (shoulder[0], shoulder[1], 0), (pit[0], pit[1], 0)]
    if waist: h.append(waist)
    h += [(hem[0], hem[1], 0)]
    if hem_dip: h.append((hem[0] * .5, hem[1] + hem_dip * .8))
    h.append((0, hem[1] + hem_dip))
    return h


def neckline(p, cx, nw, ny, depth, back, inside, band=None, kind="round", bw=6, body=None):
    """the inside of the back between the back neckline (dip `back`) and the front one (`depth` deep), then a band"""
    if kind == "v":
        front = [(cx - nw, ny, 0), (cx, ny + depth, 0), (cx + nw, ny, 0)]
    elif kind == "boat":
        front = [(cx - nw, ny, 0), (cx - nw * .5, ny + depth * .9), (cx, ny + depth), (cx + nw * .5, ny + depth * .9), (cx + nw, ny, 0)]
    else:
        front = [(cx - nw, ny, 0), (cx - nw * .6, ny + depth * .8), (cx, ny + depth), (cx + nw * .6, ny + depth * .8), (cx + nw, ny, 0)]
    backc = [(cx + nw * .55, ny + back * .8), (cx, ny + back), (cx - nw * .55, ny + back * .8)]
    p.path(smooth(front + backc, t=.9), inside)
    if band:
        d = smooth(front, closed=False, t=.9)
        if body:
            with p.clip(body):
                p.tube(d, band, bw)
        else:
            p.tube(d, band, bw)
        p.stroke(d, shade(band, -.18), 1, .8)
    return smooth(front, closed=False, t=.9)


def trousers_half(waist, hip, crotch, hem_out, hem_in, rise=0):
    """right half: waist (dx, y), hip (dx, y), crotch (dx, y) = the inner point where the legs part, hem_out / hem_in
    (dx, y) the outer and inner corners of the hem"""
    return [(0, waist[1]), (waist[0], waist[1], 0), hip, (hem_out[0], hem_out[1], 0), (hem_in[0], hem_in[1], 0),
            (crotch[0], crotch[1] + 4), (0, crotch[1] - rise, 0)]


def skirt_half(waist, hem, mid=None, hem_curve=6):
    h = [(0, waist[1]), (waist[0], waist[1], 0)]
    if mid: h.append(mid)
    h += [(hem[0], hem[1], 0), (hem[0] * .5, hem[1] + hem_curve * .8), (0, hem[1] + hem_curve)]
    return h


def band(p, pts, w, fill, t=1.0, line=True):
    return p.path(ribbon_d(pts, w, t), fill, line)


# ---- fastenings and details -------------------------------------------------------------------------------------------
def buttons(p, pts, r=4.2, fill=BTN, holes=True):
    for x, y in pts:
        p.circle(x, y, r, fill, width=1.8)
    if holes and r >= 3.5:
        hs = []
        for x, y in pts:
            hs += [(x - r * .3, y), (x + r * .3, y)]
        p.stroke(dots_d(hs), outline(fill), 1.6)


def placket(p, cx, y0, y1, w, fill, n=0, r=3.8, btn=BTN, stitch_=True):
    d = p.path(rect_d(cx - w / 2, y0, w, y1 - y0), fill, width=2)
    if stitch_:
        stitch(p, seg(cx - w / 2 + 2.5, y0 + 3, cx - w / 2 + 2.5, y1 - 3) + seg(cx + w / 2 - 2.5, y0 + 3, cx + w / 2 - 2.5, y1 - 3), shade(fill, -.25), 1)
    if n:
        buttons(p, [(cx, y0 + 8 + (y1 - y0 - 16) * i / max(1, n - 1)) for i in range(n)], r, btn)
    return d


def zipper(p, x, y0, y1, tape="#55595f", teeth="#c9ced4", pull=True, open_=0):
    """a zip from y0 to y1 at x; open_ > 0 parts the top into a V that wide"""
    if open_:
        for s in (-1, 1):
            d = smooth([(x + s * open_ / 2, y0), (x + s * open_ * .2, y0 + (y1 - y0) * .35), (x, y0 + (y1 - y0) * .5)], closed=False)
            p.stroke(d, tape, 6); dashed(p, d, teeth, 4, "2 2", cap="butt")
        y0 = y0 + (y1 - y0) * .5
    d = seg(x, y0, x, y1)
    p.stroke(d, tape, 6)
    dashed(p, d, teeth, 4, "2 2", cap="butt")
    if pull:
        p.rect(x - 4, y0 - 2, 8, 9, teeth, r=2, width=1.6)
        p.rect(x - 3, y0 + 6, 6, 12, teeth, r=3, width=1.6)


def stitch(p, d, col, w=1.2, dash="3 2.5", opacity=.9):
    return dashed(p, d, col, w, dash, opacity)


def pocket(p, kind, x, y, w, h, fill, stitch_col=None, line=True):
    sc = stitch_col or shade(fill, -.3)
    if kind == "patch":
        d = p.path(rect_d(x, y, w, h, (1, 1, 6, 6)), fill, line, 2.2)
        stitch(p, rect_d(x + 3, y + 3, w - 6, h - 6, (1, 1, 4, 4)), sc)
    elif kind == "jeanpatch":
        d = p.path(poly([(x, y), (x + w, y), (x + w, y + h * .8), (x + w / 2, y + h), (x, y + h * .8)]), fill, line, 2.2)
        stitch(p, poly([(x + 3, y + 3), (x + w - 3, y + 3), (x + w - 3, y + h * .8 - 2), (x + w / 2, y + h - 4), (x + 3, y + h * .8 - 2)]), sc)
    elif kind == "flap":
        d = p.path(rect_d(x, y, w, h, (1, 1, 5, 5)), fill, line, 2.2)
        p.path(rect_d(x - 1, y - 2, w + 2, h * .32, (2, 2, 3, 3)), shade(fill, -.06), line, 2.2)
        p.circle(x + w / 2, y + h * .22, 2.4, shade(fill, -.35), line=False)
    elif kind == "welt":
        d = p.path(rect_d(x, y, w, h, 1.5), shade(fill, -.25), line, 2)
    elif kind == "jean":          # a curved front pocket on the right half: opening from (x, y) to (x + w, y + h)
        d = smooth([(x, y), (x + w * .35, y + h * .9), (x + w, y + h)], closed=False)
        p.stroke(d, outline(fill), 2.2)
        stitch(p, smooth([(x + 4, y), (x + w * .38, y + h * .9 - 5), (x + w, y + h - 4)], closed=False), sc)
    return d


def collar(p, kind, cx, y, w, fill, depth=26, line=True, gap=4):
    """kinds: point (shirt collar, its two points down to y + depth), notch (lapels with a notch, w = lapel width),
    shawl (one rolled lapel), mandarin (a stand-up band), peter (round flat), polo (a soft knit point collar)"""
    hw = w / 2
    if kind in ("point", "polo"):
        R = [(cx + gap * .3, y - 2), (cx + hw, y - 6, 0), (cx + hw * 1.08, y + depth * .35), (cx + hw * .62, y + depth, 0), (cx + gap, y + depth * .38, 0)]
        t = .45 if kind == "point" else .8
        both(p, R, fill, cx, t=t, line=line)
        if kind == "point":
            for P in (R, Mx(R, cx)):
                stitch(p, smooth([(P[1][0] * .9 + P[3][0] * .1, P[1][1] + 4), (P[2][0] * .9 + cx * .1, P[2][1]), (P[3][0], P[3][1] - 5)], closed=False), shade(fill, -.22))
    elif kind == "mandarin":
        R = [(cx + gap, y - 5, 0), (cx + hw * .3, y - 6), (cx + hw, y - 8, 0), (cx + hw, y + 2, 0), (cx + hw * .45, y + 7), (cx + gap, y + 6, 0)]
        both(p, R, fill, cx, t=.6, line=line)
    elif kind == "peter":
        R = [(cx + 2, y), (cx + hw, y - 4, 0), (cx + hw * 1.05, y + depth * .5), (cx + hw * .5, y + depth), (cx + 2, y + depth * .6, 0)]
        both(p, R, fill, cx, t=.9, line=line)
    return None


def lapels(p, cx, ny, nw, y_break, w, fill, notch=True, shawl=False, roll=None):
    """jacket lapels: from the neck (cx +- nw, ny) folding back down to the break point (cx, y_break); w their width"""
    if shawl:
        R = [(cx + nw - 2, ny - 4, 0), (cx + nw + w * .8, ny + 26), (cx + w * .8, y_break - 30), (cx + 3, y_break, 0), (cx + nw * .4, ny + 30)]
    else:
        R = [(cx + nw - 3, ny - 5, 0), (cx + nw + w * .55, ny + 6, 0), (cx + nw + w * .3, ny + 16, 0), (cx + nw + w * .95, ny + 22, 0),
             (cx + 4, y_break, 0), (cx + nw * .5, ny + 26)]
    both(p, R, fill, cx, t=.35 if not shawl else .8)
    if roll:
        for P in (R, Mx(R, cx)):
            p.stroke(smooth([P[0], ((P[0][0] + P[-2][0]) / 2, (P[0][1] + P[-2][1]) / 2 + 6), P[-2]], closed=False), roll, 1.2, .6)
    return R


def creases(p, lines, col, width=1.6, opacity=.7):
    folds(p, lines, col, width, opacity)


# ---- patterns (clipped to d) ------------------------------------------------------------------------------------------
def bbox(d, pad=2):
    """a rough bounding box of a path made of absolute M/L/C/Q commands (control points included)"""
    import re
    nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", d)]
    xs, ys = nums[0::2], nums[1::2]
    return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad


def clipbox(d, box):
    """box intersected with the path's own bounding box (patterns are never drawn far outside what they fill)"""
    b = bbox(d)
    if box is None: return b
    return max(box[0], b[0]), max(box[1], b[1]), min(box[2], b[2]), min(box[3], b[3])


def stripes(p, d, box, w, gap, col, angle=0, opacity=1.0):
    """parallel stripes w wide every w + gap, at angle degrees (0 horizontal, 90 vertical)"""
    x0, y0, x1, y1 = clipbox(d, box)
    cx_, cy = (x0 + x1) / 2, (y0 + y1) / 2
    R = math.hypot(x1 - x0, y1 - y0) / 2 + w
    a = math.radians(angle)
    ux, uy, nx, ny = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    segs = []
    k = -R
    while k <= R:
        mx, my = cx_ + nx * k, cy + ny * k
        segs.append(seg(mx - ux * R, my - uy * R, mx + ux * R, my + uy * R))
        k += w + gap
    with p.clip(d):
        p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (" ".join(segs), col, f(w), ' opacity="%s"' % f(opacity) if opacity < 1 else ""))


def checks(p, d, box, size, col, opacity=.45, angle=0):
    stripes(p, d, box, size, size, col, angle, opacity)
    stripes(p, d, box, size, size, col, angle + 90, opacity)


def tartan(p, d, box, bands, period=None, opacity=.6, angle=0):
    """bands = [(offset, width, colour), ...] repeating every `period`, laid both ways over each other"""
    x0, y0, x1, y1 = clipbox(d, box)
    period = period or (max(o + w for o, w, _ in bands) + 4)
    with p.clip(d):
        for o, w, c in bands:
            segs_v, segs_h = [], []
            x = x0 + o
            while x < x1 + w:
                segs_v.append(seg(x + w / 2, y0, x + w / 2, y1)); x += period
            y = y0 + o
            while y < y1 + w:
                segs_h.append(seg(x0, y + w / 2, x1, y + w / 2)); y += period
            for segs in (segs_v, segs_h):
                p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" opacity="%s"%s/>' % (
                    " ".join(segs), c, f(w), f(opacity), ' transform="rotate(%s %s %s)"' % (f(angle), f((x0 + x1) / 2), f((y0 + y1) / 2)) if angle else ""))


def knit(p, d, box, col, row=8, wid=8, w=1.3, opacity=.55):
    """stockinette: rows of small V's (a zigzag a row) as one path, clipped to d (box: None = d's own bounds)"""
    x0, y0, x1, y1 = clipbox(d, box)
    parts = []
    y = y0 + row * .3
    hw = wid / 2
    while y < y1:
        n = int((x1 - x0) / wid) + 1
        a = round(row * .6)
        parts.append("M%s,%s" % (f(round(x0)), f(round(y))) + "l" + " ".join(["%s,%s %s,%s" % (f(round(hw)), a, f(round(hw)), -a)] * n))
        y += row
    with p.clip(d):
        p.stroke("".join(parts), col, w, opacity)


def rib(p, d, x0, x1, y0, y1, step, col, w=1.2, opacity=.6):
    """vertical rib lines (knitted cuffs, hems, collars) clipped to d"""
    segs = []
    x = x0
    while x <= x1:
        segs.append(seg(x, y0, x, y1)); x += step
    with p.clip(d):
        p.stroke(" ".join(segs), col, w, opacity)


def dots(p, d, box, step, r, col, seed=0, opacity=1.0):
    """polka dots in a staggered grid clipped to d"""
    x0, y0, x1, y1 = clipbox(d, box)
    pts = []
    j, y = 0, y0
    while y < y1:
        x = x0 + (step / 2 if j % 2 else 0)
        while x < x1:
            pts.append((x, y)); x += step
        y += step * .87; j += 1
    with p.clip(d):
        p.stroke(dots_d(pts), col, 2 * r, opacity)


# ---- trims ------------------------------------------------------------------------------------------------------------
def _frame(pts, i):
    n = len(pts)
    a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1
    return -dy / L, dx / L


def resample(pts, step):
    out = [pts[0]]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
    return out


def fur_d(pts, w, jag=4.0, step=7, seed=0):
    """a fluffy ragged band along the open polyline pts (fur trim)"""
    R = random.Random(seed)
    P = resample([q[:2] for q in pts], step)
    L, Rr = [], []
    for i, (x, y) in enumerate(P):
        nx, ny = _frame(P, i)
        j = (jag if i % 2 else -jag * .3) + R.uniform(-1, 1)
        L.append((x + nx * (w / 2 + j), y + ny * (w / 2 + j)))
        j2 = (jag if (i + 1) % 2 else -jag * .3) + R.uniform(-1, 1)
        Rr.append((x - nx * (w / 2 + j2), y - ny * (w / 2 + j2)))
    return smooth(L + Rr[::-1], t=.8)


def fur_tufts(p, d, box, col, n=40, L=7, seed=1, w=1.4, opacity=.6):
    """short curved hair strokes clipped to d (a fur coat's pile)"""
    x0, y0, x1, y1 = clipbox(d, box)
    R = random.Random(seed)
    parts = []
    for _ in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        a = R.uniform(1.2, 1.9)
        parts.append("M%d,%dq%d,%d %d,%d" % (x, y, round(L * .3), round(L * .5), round(L * math.cos(a)), round(L * math.sin(a))))
    with p.clip(d):
        p.stroke("".join(parts), col, w, opacity)


def scallop_d(pts, r, out=1):
    """an open scalloped line along the polyline (a lace edge); out=1 bulges to the left of travel, -1 to the right"""
    P = resample([q[:2] for q in pts], 2 * r)
    s = "M%s,%s" % (f(P[0][0]), f(P[0][1]))
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        rr = math.hypot(x1 - x0, y1 - y0) / 2
        s += " A%s,%s 0 0 %d %s,%s" % (f(rr), f(rr), 0 if out > 0 else 1, f(x1), f(y1))
    return s


def ruffle(p, pts, w, fill, n=None, line=True):
    """a gathered frill w wide along the centre line pts: a ribbon with a wavy outer edge and gather lines"""
    P = resample([q[:2] for q in pts], 5)
    up, dn = [], []
    for i, (x, y) in enumerate(P):
        nx, ny = _frame(P, i)
        wob = 2.2 if i % 2 else -1.2
        up.append((x - nx * w * .35, y - ny * w * .35))
        dn.append((x + nx * (w * .65 + wob), y + ny * (w * .65 + wob)))
    d = p.path(smooth(up + dn[::-1], t=.8), fill, line, 2)
    gl = [seg(P[i][0], P[i][1], dn[i][0], dn[i][1]) for i in range(1, len(P) - 1, 2)]
    p.stroke(" ".join(gl), shade(fill, -.2), 1, .7)
    return d


def silk(p, d, lines, col="#ffffff", width=5, opacity=.35):
    with p.clip(d):
        for pts in lines:
            p.stroke(smooth(pts, closed=False), col, width, opacity)


def lace_band(p, pts, col, r=4, w=1.6):
    """a lace edge: scallops with a row of small holes along them"""
    d = scallop_d(pts, r)
    p.stroke(d, outline(col), w + 2); p.stroke(d, col, w)
    return d


def top(p, fill, neck=(20, 40, 6), shoulder=(60, 50), pit=(52, 100), hem=(56, 214), waist=None, sleeve=(46, 30, 40),
        cuff_h=0, cuff_fill=None, flare=1.0, bend=0.0, cx=CX, hem_dip=0, sleeve_fill=None, cuff_rib=False, t=.8):
    """a whole top: both sleeves (sleeve = (length, angle, cuff width) or None) then the body. Returns a dict:
    body (path), sh / pit (the right armhole's ends, absolute), sleeves (paths)"""
    sh, pt = (cx + shoulder[0], shoulder[1]), (cx + pit[0], pit[1])
    sl = None
    if sleeve:
        L, ang, cw = sleeve
        sl = sleeves(p, sh, pt, L, ang, cw, sleeve_fill or fill, cx, cuff_fill, cuff_h, flare, bend, cuff_rib=cuff_rib)
    body = p.path(sym_d(top_half(neck, shoulder, pit, hem, waist, hem_dip), cx, t=t), fill)
    return {"body": body, "sh": sh, "pit": pt, "sleeves": sl}


def pants(p, fill, waist=(40, 40), hip=(46, 80), crotch=(4, 112), hem_out=(44, 226), hem_in=(8, 226), cx=CX, band_h=12,
          band_fill=None, fly=True, loops=0, crease=True, t=.6):
    """trousers / shorts: the legs (trousers_half), a waistband band_h tall, a fly and belt loops; returns
    dict(body, band) paths"""
    body = p.path(sym_d(trousers_half(waist, hip, crotch, hem_out, hem_in), cx, t=t), fill)
    wy = waist[1]
    bd = None
    if band_h:
        bd = p.path(rect_d(cx - waist[0], wy, 2 * waist[0], band_h, 2), band_fill or fill, width=2.4)
    if fly:
        p.stroke(smooth([(cx + 1, wy + band_h), (cx + 1, crotch[1] - 14), (cx - 2, crotch[1] - 4)], closed=False), outline(fill), 2)
        stitch(p, smooth([(cx + 10, wy + band_h + 2), (cx + 10, crotch[1] - 16), (cx + 1, crotch[1] - 8)], closed=False), shade(fill, -.3))
    if crease:
        for s in (-1, 1):
            xm = cx + s * (hip[0] + crotch[0]) / 2
            xh = cx + s * (hem_out[0] + hem_in[0]) / 2
            p.stroke(seg(xm, crotch[1] - 10, xh, hem_out[1] - 4), shade(fill, -.18), 1.4, .7)
    for i in range(loops):
        for s in (-1, 1):
            x = cx + s * waist[0] * (.3 + .55 * i / max(1, loops - 1))
            p.rect(x - 2.5, wy - 2, 5, band_h + 5, band_fill or fill, r=1.5, width=1.6)
    return {"body": body, "band": bd}


def reoutline(p, ds, col=None):
    """draw the outlines of the paths ds again (after a pattern clipped inside covered their inner halves)"""
    for d, c in ds:
        p.path(d, "none", line=col or outline(c))


def sheer(p, d, col, edge=14, opacity=.5, light=None, lines=None):
    """a sheer knit (tights, stockings): darker where the fabric turns away at the edges of d, an optional lighter band
    down the middle (lines: centre lines for it)"""
    with p.clip(d):
        p.stroke(d, shade(col, -.3), edge, opacity)
        for pts in lines or []:
            p.stroke(smooth(pts, closed=False), light or shade(col, .25), edge * .7, .45)


# ---- added for clothing-1: footwear, hats, jewellery (new functions only) -----------------------------------------
def star_d(cx, cy, r0, r1, n=5, rot=0):
    """a star of n points: outer radius r0, inner r1 (rot degrees; 0 = a point straight up)"""
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + 180 * i / n)
        r = r0 if i % 2 == 0 else r1
        pts.append((cx + r * math.sin(a), cy - r * math.cos(a)))
    return poly(pts)


def arc_pts(cx, cy, rx, ry, a0, a1, n):
    """n + 1 points on an ellipse from angle a0 to a1 (degrees, 0 = +x, 90 = down)"""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def gem(p, cx, cy, rx, ry, fill, rot=0, facets=True, width=2.0, setting=None):
    """a cut stone seen from above: an oval with a table facet, star facet lines and a glint; setting = a metal rim"""
    if setting:
        p.oval(cx, cy, rx + 3, ry + 3, setting, rot=rot, width=width)
    d = p.oval(cx, cy, rx, ry, fill, rot=rot, width=width)
    if facets and rx > 5:
        p.oval(cx, cy, rx * .5, ry * .5, shade(fill, .25), rot=rot, line=shade(fill, -.35), width=1)
        ls = []
        for i in range(8):
            a = math.radians(rot + 45 * i + 22.5)
            ls.append(seg(cx + rx * .5 * math.cos(a), cy + ry * .5 * math.sin(a), cx + rx * .97 * math.cos(a), cy + ry * .97 * math.sin(a)))
        p.stroke(" ".join(ls), shade(fill, -.35), 1, .7)
    p.path(oval_d(cx - rx * .3, cy - ry * .35, max(1.2, rx * .22), max(1, ry * .14), -30), "#ffffff", line=False, opacity=.85)
    return d


def chain(p, d, col, w=4.5, link=7):
    """a chain along the open path d: round links seen flat (with a hole) alternating with links seen edge-on"""
    gap = link * .55
    dash = "%s %s" % (f(link), f(gap))
    dk_ = outline(col)
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s" stroke-linecap="round"/>' % (d, dk_, f(w + 2.4), dash))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s" stroke-linecap="round"/>' % (d, col, f(w), dash))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-dasharray="%s %s" stroke-dashoffset="%s" stroke-linecap="round"/>' % (
        d, dk_, f(w * .3), f(link * .45), f(link * 1.1), f(-link * .28)))
    p.raw('<path d="%s" fill="none" stroke="%s" stroke-width="1.6" stroke-dasharray="%s %s" stroke-dashoffset="%s" stroke-linecap="round"/>' % (
        d, shade(col, -.15), f(gap + 1.6), f(link - 1.6), f(-(link - .8))))


def beads(p, pts, r, cols, width=1.6, glint=True):
    """a string of round beads (pearls) at the points, drawn compactly as round dots (outline, fill, glint);
    cols cycles through the colours given"""
    if isinstance(cols, str): cols = [cols]
    groups = {}
    for i, q in enumerate(pts):
        groups.setdefault(cols[i % len(cols)], []).append(q)
    for c, P in groups.items():
        p.stroke(dots_d(P), outline(c), 2 * r + 2 * width)
    for c, P in groups.items():
        p.stroke(dots_d(P), c, 2 * r)
    if glint and r >= 3:
        p.stroke(dots_d([(x - r * .32, y - r * .35) for x, y in pts]), "#ffffff", max(1.2, r * .55), .85)


def pair(p, draw, back=(-22, -14), k=-.14):
    """a pair of shoes in side view: draw(p, k) is called twice -- the far one shifted by `back`, shaded by k -- then the
    near one (k = 0) in place"""
    with p.group("translate(%s %s)" % (f(back[0]), f(back[1]))):
        draw(p, k)
    draw(p, 0)


def lace_side(p, pts, col, w=3):
    """laces over a shoe's instep seen from the side: short slanted crossings at the eyelet points"""
    segs = []
    for x, y in pts:
        segs.append(seg(x - 5, y - 3, x + 5, y + 3))
    d = " ".join(segs)
    p.stroke(d, outline(col), w + 2); p.stroke(d, col, w)
    p.stroke(dots_d(pts), outline(col), 2.2)


def welt(p, x0, x1, y, col, dip=0):
    """the stitching along a sole's welt"""
    stitch(p, smooth([(x0, y), ((x0 + x1) / 2, y + dip), (x1, y)], closed=False), col, 1.1, "2.5 2")


def brim_d(cx, cy, rx, ry, up=0.0, front=0.0, back=0.0, n=24):
    """a hat brim in 3/4 view: an ellipse whose sides curl up by `up`, front edge dips by `front`, back lifts by `back`"""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        y = cy + ry * s - up * c * c - (back * -s if s < 0 else 0) + (front * s if s > 0 else 0)
        pts.append((cx + rx * c, y))
    return smooth(pts)


def leafq_d(base, tip, w):
    """a short pointed leaf / feather: two quadratic curves from base to tip, w wide (a compact leaf_d for many leaves)"""
    (bx, by), (tx, ty) = base, tip
    mx, my = (bx + tx) / 2, (by + ty) / 2
    L = math.hypot(tx - bx, ty - by) or 1
    nx, ny = -(ty - by) / L * w, (tx - bx) / L * w
    return "M%s,%sQ%s,%s %s,%sQ%s,%s %s,%sZ" % (f(bx), f(by), f(mx + nx), f(my + ny), f(tx), f(ty), f(mx - nx), f(my - ny), f(bx), f(by))
