"""writinglib.py -- shared parts for 2D pictures of books, writing media, seals and ceremonial things (core.py's look).

No letters, numerals or logos: writing is grey/brown lines (officelib.text_lines), cuneiform is wedge marks, glyphs
are generic little pictographs.

BOOKS
  book_up(p, x, y, w, h, dx, dy, cover, ...)  a closed hardback standing upright in 3/4: back board, the page block's
                                            top and fore-edge (page lines), the spine's rounded head, the front board
                                            with its hinge groove; returns the front board's path (to decorate)
  spine(p, x, y, w, h, col, bands, plate)   one book's spine seen straight on (a set of volumes)
  open_book(p, cx, y, w, h, cover, pages)   an open book seen from the front and a little above: the boards under, a
                                            few page layers at the outer edges, two pages dipping into the gutter;
                                            returns (P, left_d, right_d), P(side, t, s) the page point (side -1 left /
                                            +1 right, t gutter 0 -> outer 1, s top 0 -> bottom 1)
  page_rows(p, P, side, s0, s1, n, ...)     word rows following an open page's curve (t0..t1 across the page)
  corner(p, x, y, sx, sy, s, metal)         a metal corner fitting (codices)

ROLLS AND LEAVES
  roll_h(p, cx, cy, L, r, fill, knob)       a horizontal roll (a scroll's end): body with a sheen, its right end
                                            showing the rolled spiral, a rod's knobs out at both ends
  leaf_strip(p, x, y, w, h, fill)           a palm leaf: a long strip with round ends, two string holes, incised rows

MARKS
  wedges(p, x0, x1, y0, rows, gap, col)     cuneiform rows of wedge marks (a triangular head with a tail)
  glyphs(p, x, y0, y1, col, seed)           a column of generic pictograph marks (papyrus)
  seal_blob_d(cx, cy, r, seed)              a wax seal's irregular poured outline

BEADS / CORDS
  beads(p, pts, r, col)                     round beads along a polyline (rosaries, prayer beads)
  loop_pts(cx, cy, rx, ry, n, a0, a1)       points round an ellipse arc
"""
import math, random
from core import shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE, leaf_d

PAPER, PAPER_D, PARCH = "#fbf8ef", "#e4dccb", "#f0dfb4"
PAPYRUS = "#e6cf8f"
INK = "#9aa0a8"
BROWN_INK = "#8a6a44"
GOLD, GILT, BRASS, SILVER = "#e8b832", "#dbab3c", "#d4a845", "#c8ced6"
WOOD, WOOD_D, WOOD_L = "#bd8550", "#8c5a2e", "#e6c28e"
LEATHER, LEATHER_D = "#8a4b2a", "#5a3220"
WHITE, BLACK = "#ffffff", "#33363b"


# ---- books ------------------------------------------------------------------------------------------------------------
def book_up(p, x, y, w, h, dx, dy, cover, pages=PAPER, inset=5, edge=None, groove=True, back=None, lines=True, r=3):
    """a closed hardback standing upright, front cover facing us, top and fore-edge receding by (dx, -dy)"""
    back = back or shade(cover, -.3)
    edge = edge or pages
    p.rect(x + dx, y - dy, w, h, back, r=r)
    i = inset
    DX, DY = dx * .82, dy * .82
    blk = poly([(x + 3, y + i), (x + 3 + DX, y + i - DY), (x + w - i + DX, y + i - DY), (x + w - i + DX, y + h - i - DY),
                (x + w - i, y + h - i), (x + 3, y + h - i)])
    p.path(blk, edge)
    if lines:
        ln = shade(edge, -.16)
        parts = []
        for k in (.25, .5, .75):
            parts.append("M%s,%s L%s,%s" % (f(x + w - i + DX * k), f(y + i - DY * k + 1.5), f(x + w - i + DX * k), f(y + h - i - DY * k - 1.5)))
            parts.append("M%s,%s L%s,%s" % (f(x + 6 + DX * k), f(y + i - DY * k), f(x + w - i + DX * k - 1.5), f(y + i - DY * k)))
        p.stroke(" ".join(parts), ln, 1.2)
    # the spine's head: a rounded cap from the front board's top-left corner to the back board's
    cap = smooth([(x + 1, y, 0), (x - 4 + dx * .45, y - dy * .5 - 1), (x + dx + 1, y - dy, 0), (x + dx + 8, y - dy, 0), (x + 8, y, 0)], t=.8)
    p.path(cap, shade(cover, -.12))
    fd = rect_d(x, y, w, h, (r, r, r, r))
    p.path(fd, cover)
    if groove:
        p.stroke("M%s,%s v%s" % (f(x + 9), f(y + 3), f(h - 6)), shade(cover, -.25), 2)
        p.stroke("M%s,%s v%s" % (f(x + 11.5), f(y + 4), f(h - 8)), shade(cover, .18), 1.2, .8)
    return fd


def spine(p, x, y, w, h, col, bands=(.12, .2, .8, .88), plate=(.32, .5), band_col=GILT, r=3):
    """a book's spine straight on: a slightly rounded strip, gilt bands, a blank label plate"""
    d = rect_d(x, y, w, h, r)
    p.path(d, col)
    with p.clip(d):
        p.rect(x + w * .62, y, w, h, shade(col, -.16), line=False)
        p.rect(x + w * .14, y, w * .12, h, shade(col, .25), line=False, opacity=.6)
        for b in bands:
            p.rect(x - 2, y + h * b, w + 4, max(2.5, h * .018), band_col, line=False)
        if plate:
            p.rect(x + w * .18, y + h * plate[0], w * .64, h * (plate[1] - plate[0]), shade(col, -.35), r=1.5, line=shade(band_col, -.1), width=1.2)
    p.path(d, "none", line=outline(col))
    return d


def open_book(p, cx, y, w, h, cover, pages=PAPER, dip=12, layers=3, gap=2.2, board=5):
    """an open book: pages w wide each side of the gutter at cx, h tall, their tops at y (outer corners)"""
    def P(side, t, s, grow=0.0):
        yo = dip * (1 - math.sin(t * math.pi / 2))
        return (cx + side * (w * t + grow * t), y + s * h + yo + grow * (s - .5) * 0)

    def page_d(side, grow=0.0, drop=0.0):
        top = [P(side, t / 6, 0, grow) for t in range(7)]
        bot = [P(side, t / 6, 1, grow) for t in range(6, -1, -1)]
        top = [(a, b - drop * .3) for a, b in top]
        bot = [(a, b + drop) for a, b in bot]
        return smooth([(*top[0], 0)] + top[1:-1] + [(*top[-1], 0), (*bot[0], 0)] + bot[1:-1] + [(*bot[-1], 0)], t=.9)

    # the boards: one shape under both pages
    n = layers
    ex = n * gap + board
    bd = smooth([(cx, y + dip + h + ex + 3, 0), (cx - w * .5, y + h + ex + dip * .2), (cx - w - ex, y + h + ex, 0), (cx - w - ex, y - 2, 0),
                 (cx - w * .8, y - 1), (cx - w * .4, y + dip * .45), (cx, y + dip - 2, 0),
                 (cx + w * .4, y + dip * .45), (cx + w * .8, y - 1), (cx + w + ex, y - 2, 0), (cx + w + ex, y + h + ex, 0),
                 (cx + w * .5, y + h + ex + dip * .2)], t=.9)
    p.path(bd, cover)
    pl = shade(pages, -.08)
    for k in range(n, 0, -1):
        for side in (-1, 1):
            p.path(page_d(side, k * gap, k * gap * .9), mix(pl, PAPER_D, .4 * k / n), width=1.6)
    L = page_d(-1)
    R = page_d(1)
    p.path(L, pages)
    p.path(R, pages)
    with p.clip(L):   # the gutter's shadow
        p.path(rect_d(cx - w * .12, y - 20, w * .12 + 2, h + 60), shade(pages, -.1), line=False)
    with p.clip(R):
        p.path(rect_d(cx - 2, y - 20, w * .07, h + 60), shade(pages, -.06), line=False)
    p.stroke("M%s,%s L%s,%s" % (f(cx), f(y + dip + 1), f(cx), f(y + dip + h - 1)), shade(pages, -.35), 1.8)
    return P, L, R


def page_rows(p, P, side, s0, s1, n, col=INK, w=2.0, t0=.1, t1=.9, seed=1, last=.6, opacity=1.0):
    """rows of word dashes on an open page, following its curve"""
    R = random.Random(seed)
    parts = []
    for i in range(n):
        s = s0 + (s1 - s0) * i / max(1, n - 1)
        te = t1 if i < n - 1 else t0 + (t1 - t0) * last
        t = t0
        while t < te - .03:
            L = min(R.uniform(.09, .22), te - t)
            pts = [P(side, t + L * k / 3, s) for k in range(4)]
            parts.append(poly(pts, closed=False))
            t += L + R.uniform(.04, .06)
    if parts: p.stroke(" ".join(parts), col, w, opacity)


def corner(p, x, y, sx, sy, s, metal=BRASS):
    """a triangular metal corner piece at the corner (x, y); sx, sy = +-1 point it into the board"""
    d = smooth([(x, y, 0), (x + sx * s, y, 0), (x + sx * s * .55, y + sy * s * .25), (x + sx * s * .25, y + sy * s * .55), (x, y + sy * s, 0)], t=.7)
    p.path(d, metal, width=2)
    p.circle(x + sx * s * .3, y + sy * s * .3, max(1.6, s * .09), shade(metal, -.3), line=False)
    return d


# ---- rolls and leaves ---------------------------------------------------------------------------------------------------
def roll_h(p, cx, cy, L, r, fill, knob=None, knob_r=None, spiral=True, knob_len=None, end_k=.32):
    """a horizontal roll centred on (cx, cy), L long, r thick (radius); knob: the rod's colour (None: no rod)"""
    x0, x1 = cx - L / 2, cx + L / 2
    ek = r * end_k
    if knob:
        kr = knob_r or r * .55
        kl = knob_len or kr * 1.6
        for xe, s in ((x0, -1), (x1, 1)):
            p.rect(min(xe, xe + s * kl), cy - kr * .45, kl, kr * .9, knob, r=kr * .3, width=2)
            p.oval(xe + s * kl, cy, kr * .55, kr, knob, width=2)
            p.oval(xe + s * kl - kr * .12 * s, cy - kr * .3, kr * .15, kr * .28, shade(knob, .45), line=False)
    body = smooth([(x0, cy - r, 0), (x1, cy - r, 0), (x1 + ek, cy - r * .6), (x1 + ek, cy + r * .6), (x1, cy + r, 0), (x0, cy + r, 0),
                   (x0 - ek, cy + r * .6), (x0 - ek, cy - r * .6)], t=.9)
    p.path(body, fill)
    with p.clip(body):
        p.rect(x0 - ek, cy + r * .25, L + 2 * ek, r, shade(fill, -.15), line=False)
        p.rect(x0 - ek, cy - r * .62, L + 2 * ek, r * .22, shade(fill, .4), line=False, opacity=.8)
    e = oval_d(x1, cy, ek, r)
    p.path(e, shade(fill, -.06))
    if spiral:
        pts = []
        for i in range(26):
            a = i * .62
            k = .88 - i * .033
            pts.append((x1 + ek * k * math.cos(a), cy + r * k * math.sin(a)))
        p.stroke(smooth(pts, closed=False), shade(fill, -.32), 1.4)
    if knob:
        p.oval(x1, cy, (knob_r or r * .55) * .35, (knob_r or r * .55) * .45, knob, width=1.5)
    return body


def leaf_strip(p, x, y, w, h, fill="#d9b86c", holes=(.3, .7), rows=3, ink="#6e5531", seed=1, lines=True, r=None):
    """a palm leaf: a long strip (x, y, w, h) with rounded ends (radius r, default h/2), two string holes, incised rows"""
    d = rect_d(x, y, w, h, h / 2 if r is None else r)
    p.path(d, fill, width=2.2)
    with p.clip(d):
        p.rect(x, y + h * .62, w, h, shade(fill, -.12), line=False)
        p.rect(x, y + h * .12, w, h * .12, shade(fill, .35), line=False, opacity=.7)
    if lines and rows:
        R = random.Random(seed)
        parts = []
        for j in range(rows):
            yy = y + h * (j + 1) / (rows + 1)
            xx = x + h * .6
            while xx < x + w - h * .6:
                L = R.uniform(6, 16)
                if any(abs(xx + L / 2 - (x + w * hk)) < h * .16 + 9 for hk in holes):
                    xx += L; continue
                parts.append("M%s,%sh%s" % (f(xx), f(yy), f(min(L, x + w - h * .6 - xx))))
                xx += L + R.uniform(2, 4)
        p.stroke(" ".join(parts), ink, 1.6, .85)
    for hk in holes:
        p.circle(x + w * hk, y + h / 2, h * .16, shade(fill, -.5), line=False)
    return d


# ---- marks ------------------------------------------------------------------------------------------------------------------
def wedges(p, x0, x1, y0, rows, gap, col, size=5.0, seed=1, ruled=True):
    """cuneiform: rows of wedge marks between ruled lines -- each a small triangle (the stylus' head) with a tail"""
    R = random.Random(seed)
    heads, tails = [], []
    for j in range(rows):
        yc = y0 + j * gap
        x = x0 + R.uniform(0, 4)
        while x < x1 - size:
            k = R.random()
            s = size * R.uniform(.8, 1.15)
            if k < .55:      # horizontal wedge pointing right
                heads.append(poly([(x, yc - s * .55), (x + s * .9, yc), (x, yc + s * .55)]))
                tails.append("M%s,%sh%s" % (f(x + s * .6), f(yc), f(s * 1.2)))
                x += s * 2.4
            elif k < .85:    # vertical wedge pointing down
                heads.append(poly([(x - s * .5, yc - s * 1.0), (x + s * .5, yc - s * 1.0), (x, yc - s * .15)]))
                tails.append("M%s,%sv%s" % (f(x), f(yc - s * .4), f(s * 1.35)))
                x += s * 1.5
            else:            # a corner wedge (Winkelhaken)
                heads.append(poly([(x + s * .9, yc - s * .7), (x, yc), (x + s * .9, yc + s * .7), (x + s * .45, yc)]))
                x += s * 1.6
            x += R.uniform(1, 4)
        if ruled and j < rows - 1:
            tails.append("M%s,%sh%s" % (f(x0 - 2), f(yc + gap / 2 + size * .2), f(x1 - x0 + 4)))
    p.stroke(" ".join(tails), col, 1.3, .85)
    p.path(" ".join(heads), col, line=False)


def glyphs(p, x, y0, y1, col, seed=1, s=9.0, w=1.8):
    """a column of generic pictograph marks (bird, eye, water, reed, loop, disc...) -- hieroglyph-like, not real signs"""
    R = random.Random(seed)
    parts, fills = [], []
    y = y0
    while y < y1 - s:
        k = R.randrange(8)
        c = (x, y + s / 2)
        if k == 0:    # water zigzag
            parts.append(poly([(x - s * .6 + i * s * .3, y + s * (.35 if i % 2 else .6)) for i in range(5)], closed=False))
        elif k == 1:  # disc
            fills.append(oval_d(x, y + s * .5, s * .32, s * .32))
        elif k == 2:  # eye
            parts.append(smooth([(x - s * .6, y + s * .5, 0), (x, y + s * .2), (x + s * .6, y + s * .5, 0), (x, y + s * .72)], t=.8))
            fills.append(oval_d(x, y + s * .48, s * .14, s * .14))
        elif k == 3:  # reed: a stalk with one pointed leaf
            parts.append("M%s,%s v%s" % (f(x - s * .1), f(y + s), f(-s * .95)))
            fills.append(leaf_d((x - s * .1, y + s * .45), (x + s * .45, y + s * .05), s * .32, bend=-.1))
        elif k == 4:  # bird: body + beak + legs
            fills.append(smooth([(x - s * .5, y + s * .5), (x - s * .1, y + s * .2), (x + s * .3, y + s * .25), (x + s * .55, y + s * .15, 0),
                                 (x + s * .35, y + s * .45), (x, y + s * .7), (x - s * .6, y + s * .7, 0)], t=.8))
            parts.append("M%s,%s v%s M%s,%s v%s" % (f(x - s * .1), f(y + s * .68), f(s * .3), f(x + s * .1), f(y + s * .66), f(s * .3)))
        elif k == 5:  # a ring resting on a bar
            parts.append(oval_d(x, y + s * .38, s * .28, s * .28))
            parts.append("M%s,%s h%s" % (f(x - s * .45), f(y + s * .8), f(s * .9)))
        elif k == 6:  # bar
            fills.append(rect_d(x - s * .5, y + s * .4, s, s * .22, 1))
        else:         # hand / arm
            parts.append(smooth([(x - s * .6, y + s * .7), (x - s * .1, y + s * .55), (x + s * .4, y + s * .35), (x + s * .6, y + s * .2)], closed=False))
        y += s * 1.25
    if parts: p.stroke(" ".join(parts), col, w)
    if fills: p.path(" ".join(fills), col, line=False)


def seal_blob_d(cx, cy, r, seed=1, n=11, jag=.12):
    """a poured wax seal's outline: round with soft irregular bulges"""
    R = random.Random(seed)
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n + R.uniform(-.12, .12)
        k = 1 + R.uniform(-jag, jag) + (jag if i % 3 == 0 else 0)
        pts.append((cx + r * k * math.cos(a), cy + r * k * math.sin(a)))
    return smooth(pts)


# ---- beads ----------------------------------------------------------------------------------------------------------------
def loop_pts(cx, cy, rx, ry, n, a0=0, a1=360):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + (0 if (a1 - a0) % 360 == 0 else 1))]


def beads(p, pts, r, col, cord=None, glint=True, width=2.0):
    """round beads at the points, a cord drawn through them first (cord colour, or none)"""
    if cord:
        p.stroke(poly(pts, closed=False), cord, 1.8)
    d = " ".join(oval_d(x, y, r, r) for x, y in pts)
    p.path(d, col, width=width)
    if glint:
        p.stroke("".join("M%s,%sh0" % (f(x - r * .35), f(y - r * .35)) for x, y in pts), shade(col, .55), max(1.5, r * .55), .9)
