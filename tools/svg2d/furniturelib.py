"""furniturelib.py -- shared parts for 2D pictures of furniture (core.py's look), in a gentle 3/4 view.

THE VIEW: an oblique 3/4 -- the front face true to size, the top and the right side receding by (dx, -dy) (as Pic.box).
So a thing's BACK legs stand dy higher on the screen than its front legs (their feet at GROUND - dy) and dx to the right.

  ribbon_d(pts, ws)                         a smooth band along a centre line, ws wide (one number or one per point),
                                            square at both ends: curved legs, rockers, arms, rails, drapes
  leg(p, kind, x, y0, y1, w, fill, flip=1)  a leg centred on x from y0 (top) down to y1: kinds square, tapered, turned,
                                            cabriole, sabre, splayed (flip=-1 bends/splays it to the left), bobbin
  rail(p, x0, x1, y, h, fill)               a horizontal rail / stretcher / apron
  seat(p, x, y, w, t, dx, dy, fill, pad=False)   a seat board (or a padded cushion with pad=True) -- front face (x, y, w, t)
  cushion(p, x, y, w, h, dx, dy, fill, r)   a soft box: rounded top and front (sofa seats, mattresses, pouffes)
  chair(p, x, sy, w, dx, dy, ...)           a whole chair: back legs, back (kinds slat, ladder, splat, spindle, bars,
                                            upholstered, none), seat, front legs, stretchers, optional arms
  table(p, x, y, w, dx, dy, ...)            a table: top slab, apron, four legs
  cabinet(p, x, y, w, h, dx, dy, wood, rows, ...)   a case piece: box + a front laid out in ROWS of cells --
                                            ('drawer', frac, n), ('door', frac, n), ('glass', frac, n), ('open', frac),
                                            ('books', frac), ('blank', frac); returns the front's cells as rects
  feet(p, kind, x, w, y, dx, dy, h, fill)   bun / bracket / square / turned feet under a case (front two + the back right)
  knob(p, x, y, r, fill) / pull(p, x, y, w, fill) / keyhole(p, x, y, fill)
  books(p, x0, x1, y, hmax, seed)           a row of book spines standing on a shelf at y
  grain(p, d, x0, y0, x1, y1, col, n)       a few wavy wood-grain lines clipped to d
  folds(p, lines, col) / tufts(p, x0, y0, x1, y1, nx, ny, col)   upholstery folds; buttoned (tufted) upholstery
  pillow(p, cx, cy, w, h, fill) / blanket(...)                    bedding

PALETTE: OAK, WALNUT, MAHOGANY, PINE, EBONY, CHERRY, GILT, BRASS, IRON, STEEL, CHROME, PORCELAIN, LINEN, VELVET, ...
"""
import math
from core import GROUND, shade, smooth, poly, f, rect_d, oval_d, outline, mix

OAK, WALNUT, MAHOGANY, PINE, EBONY, CHERRY = "#c38a50", "#7b4b2c", "#8a3d27", "#e0b77e", "#3b2c26", "#a55634"
BEECH = "#d49a62"
GILT, BRASS = "#dbab3c", "#d4a845"
IRON, STEEL, CHROME = "#4a4d53", "#aeb6bf", "#d3dae1"
PORCELAIN, LINEN, WHITE = "#f3f5f7", "#ece2cc", "#ffffff"
VELVET, GREEN, BLUE, MUSTARD, ROSE, GREY = "#a52a3c", "#4f7d5a", "#4a6fa5", "#d9a233", "#d98d8a", "#8c939b"
GLASS = "#cfe4ec"
BLACK = "#33363b"
TILE = "#3f7f8f"

BOOK_COLS = ["#a63d32", "#3f6aa3", "#4f7d4a", "#d9a233", "#6b4a8c", "#2f5d62", "#c4693a", "#8c2f3f", "#e2d6b8", "#40546b"]


# ---- geometry ---------------------------------------------------------------------------------------------------------
def ribbon_d(pts, ws, t=1.0):
    """a band along the centre line pts, ws wide (one width or one per point); square ends"""
    n = len(pts)
    if not isinstance(ws, (list, tuple)): ws = [ws] * n
    L, R = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        ddx, ddy = b[0] - a[0], b[1] - a[1]; l = math.hypot(ddx, ddy) or 1
        nx, ny = -ddy / l, ddx / l; w = ws[i] / 2
        L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
    L[0] += (0,); L[-1] += (0,); R[0] += (0,); R[-1] += (0,)
    return smooth(L + R[::-1], t=t)


def profile_d(x, y0, y1, prof):
    """a lathe-turned shape standing upright on x from y0 to y1: prof = [(t, half width[, 0 corner]), ...], t 0..1"""
    L = y1 - y0
    left = [(x - r, y0 + t * L, *c) for t, r, *c in prof]
    right = [(x + r, y0 + t * L, *c) for t, r, *c in reversed(prof)]
    left[0] = (*left[0][:2], 0); left[-1] = (*left[-1][:2], 0)
    right[0] = (*right[0][:2], 0); right[-1] = (*right[-1][:2], 0)
    return smooth(left + right)


def leg_d(kind, x, y0, y1, w, flip=1):
    L = y1 - y0
    if kind == "square":
        return rect_d(x - w / 2, y0, w, L)
    if kind == "tapered":
        return poly([(x - w / 2, y0), (x + w / 2, y0), (x + w * .3, y1), (x - w * .3, y1)])
    if kind == "splayed":
        o = flip * L * .2
        return poly([(x - w / 2, y0), (x + w / 2, y0), (x + o + w * .32, y1), (x + o - w * .32, y1)])
    if kind in ("turned", "bobbin"):
        return profile_d(x, y0, y1, _turn_prof(kind, L, w / 2))
    if kind == "cabriole":
        return ribbon_d([(x, y0), (x + flip * w * .45, y0 + L * .16), (x + flip * w * .1, y0 + L * .48),
                         (x - flip * w * .18, y0 + L * .8), (x - flip * w * .02, y1 - 2)], [w * 1.05, w * 1.2, w * .72, w * .44, w * .52])
    if kind == "sabre":
        return ribbon_d([(x, y0), (x + flip * L * .1, y0 + L * .45), (x + flip * L * .38, y1)], [w, w * .78, w * .55])
    raise ValueError(kind)


def _turn_prof(kind, L, h):
    if kind == "turned":
        sq = min(.22, 16 / max(L, 1))
        return [(0, h), (sq, h, 0), (sq + .03, h * .62), (sq + .1, h * .9), (sq + .17, h * .58), (.55, h * .82), (.78, h * .5), (.86, h * .7),
                (.93, h * .5), (1, h * .55)]
    pr = [(0, h), (.06, h, 0)]
    for i in range(6):
        t0 = .08 + .9 * i / 6
        pr += [(t0 + .045, h * .95), (t0 + .13, h * .55)]
    return pr + [(1, h * .7)]


def leg(p, kind, x, y0, y1, w, fill, flip=1, line=True):
    d = p.path(leg_d(kind, x, y0, y1, w, flip), fill, line=line)
    sh = shade(fill, -.2)
    if kind == "cabriole":
        p.oval(x + flip * w * .12, y1 - 2, w * .62, w * .3, fill)
    elif kind == "square":
        p.rect(x + w * .1, y0 + 1.5, w * .4 - 1.5, y1 - y0 - 3, sh, line=False)
    elif kind == "tapered":
        p.poly([(x + w * .1, y0 + 1.5), (x + w / 2 - 1.5, y0 + 1.5), (x + w * .3 - 1.5, y1 - 1.5), (x + w * .06, y1 - 1.5)], sh, line=False)
    elif kind in ("turned", "bobbin"):
        # the shaded right half: the profile's right edge (inset) and back up the axis
        L = y1 - y0
        pr = _turn_prof(kind, L, w / 2)
        pts = [(x + w * .1, y0 + 1.5, 0)] + [(x + max(w * .1, r - 1.5), y0 + min(max(t * L, 1.5), L - 1.5), *c) for t, r, *c in pr] + [(x + w * .1, y1 - 1.5, 0)]
        pts[1] = (*pts[1][:2], 0); pts[-2] = (*pts[-2][:2], 0)
        p.path(smooth(pts), sh, line=False)
    return d


def rail(p, x0, x1, y, h, fill, line=True):
    return p.rect(x0, y, x1 - x0, h, fill, line=line)


def seat(p, x, y, w, t, dx, dy, fill, top=None, side=None):
    return p.box(x, y, w, t, dx, dy, fill, top or shade(fill, .15), side or shade(fill, -.2))


def cushion(p, x, y, w, h, dx, dy, fill, r=6, top=None):
    """a soft box: the top a rounded parallelogram, the front a rounded rect (x, y, w, h), right side shaded"""
    top = top or shade(fill, .16)
    p.poly([(x + w - 3, y + 1), (x + w + dx, y - dy + r * .6), (x + w + dx, y + h - dy - r * .6), (x + w - 3, y + h)], shade(fill, -.2))
    td = poly([(x + r * .5, y + 1), (x + dx + r * .3, y - dy), (x + w + dx - r * .3, y - dy), (x + w - r * .5, y + 1)])
    p.path(td, top)
    fd = p.rect(x, y, w, h, fill, r=r)
    return fd, td


def knob(p, x, y, r, fill=BRASS):
    p.circle(x, y, r, fill, width=2)
    p.circle(x - r * .3, y - r * .3, r * .35, shade(fill, .5), line=False)


def pull(p, x, y, w, fill=BRASS):
    """a drop / bar handle centred on (x, y)"""
    p.tube("M%s,%s Q%s,%s %s,%s" % (f(x - w / 2), f(y - 2), f(x), f(y + w * .35), f(x + w / 2), f(y - 2)), fill, 3, width=1.6)
    p.circle(x - w / 2, y - 2, 2.4, fill, width=1.4); p.circle(x + w / 2, y - 2, 2.4, fill, width=1.4)


def keyhole(p, x, y, fill=BLACK, plate=None):
    if plate: p.path(oval_d(x, y + 1, 5, 7), plate, width=1.5)
    p.circle(x, y - 1, 1.8, fill, line=False)
    p.poly([(x - 1.1, y), (x + 1.1, y), (x + 1.8, y + 4), (x - 1.8, y + 4)], fill, line=False)


def grain(p, d, x0, y0, x1, y1, col, n=3, vertical=False, width=1.3, opacity=.55, seed=0):
    """a few wavy grain lines across the box (x0, y0)-(x1, y1), clipped to the shape d"""
    with p.clip(d):
        for i in range(n):
            k = (i + .5 + .25 * math.sin(seed + i * 2.3)) / n
            if vertical:
                x = x0 + (x1 - x0) * k
                pts = [(x + 3 * math.sin(seed + i + j * 1.7), y0 + (y1 - y0) * j / 4) for j in range(5)]
            else:
                y = y0 + (y1 - y0) * k
                pts = [(x0 + (x1 - x0) * j / 4, y + 2.5 * math.sin(seed + i + j * 1.9)) for j in range(5)]
            p.stroke(smooth(pts, closed=False), col, width, opacity)


def folds(p, lines, col, width=1.6, opacity=.8):
    for pts in lines:
        p.stroke(smooth(pts, closed=False), col, width, opacity)


def tufts(p, x0, y0, x1, y1, nx, ny, col, diamonds=True):
    """buttoned upholstery: a grid of buttons (every other row offset) joined by diamond creases"""
    pts = []
    for j in range(ny):
        off = .5 if j % 2 else 0
        for i in range(nx + (0 if j % 2 else 1)):
            if off and i >= nx: continue
            x = x0 + (x1 - x0) * (i + off) / nx
            y = y0 + (y1 - y0) * j / max(1, ny - 1)
            pts.append((x, y))
    if diamonds:
        for (xa, ya) in pts:
            for (xb, yb) in pts:
                if yb > ya and abs(abs(xb - xa) - (x1 - x0) / nx / 2) < 1 and abs(yb - ya - (y1 - y0) / max(1, ny - 1)) < 1:
                    p.stroke("M%s,%s L%s,%s" % (f(xa), f(ya), f(xb), f(yb)), col, 1.2, .6)
    for x, y in pts:
        p.circle(x, y, 2.2, col, line=False)


def books(p, x0, x1, y, hmax, seed=0, lean=True):
    """a row of book spines standing on a shelf at y, filling x0..x1"""
    x, i = x0 + 1, seed
    bands, by_col = [], {}
    while x < x1 - 4:
        w = 6 + (i * 7 + seed) % 6
        if x + w > x1 - 1: w = x1 - 1 - x
        if w < 4: break
        h = hmax * (.72 + ((i * 13 + seed * 5) % 7) / 24)
        c = BOOK_COLS[(i * 3 + seed) % len(BOOK_COLS)]
        if lean and i % 9 == 7 and x + w + 10 < x1:
            p.poly([(x, y), (x + w, y), (x + w + h * .35, y - h * .94), (x + h * .35, y - h * .94 + w * .2)], c, width=1.5)
            x += w + h * .35 + 2
        else:
            by_col.setdefault(c, []).append(rect_d(x, y - h, w, h))
            x += w + 1
        i += 1
    for c, ds in by_col.items(): p.path(" ".join(ds), c, width=1.5)
    if bands: p.path(" ".join(bands), WHITE, line=False, opacity=.45)


def pillow(p, cx, cy, w, h, fill, rot=0):
    """a plump pillow: a rounded slab with softly pinched corners, a dent across it"""
    from core import rot_pts
    pts = [(cx - w / 2, cy - h / 2, 0), (cx, cy - h / 2 - 3), (cx + w / 2, cy - h / 2, 0), (cx + w / 2 + 3, cy), (cx + w / 2, cy + h / 2, 0),
           (cx, cy + h / 2 + 3), (cx - w / 2, cy + h / 2, 0), (cx - w / 2 - 3, cy)]
    d = smooth(rot_pts(pts, cx, cy, rot), t=.9)
    p.path(d, fill)
    with p.clip(d):
        p.path(smooth(rot_pts([(cx - w, cy + h * .2), (cx, cy + h * .05), (cx + w, cy + h * .2), (cx + w, cy + h), (cx - w, cy + h)], cx, cy, rot)),
               shade(fill, -.1), line=False)
    p.path(d, "none", line=outline(fill))
    return d


# ---- whole pieces -------------------------------------------------------------------------------------------------------
def legs4(p, kind, x, w, y0f, y0b, dx, dy, lw, fill, inset=None, flip_out=True, h=None, ground=GROUND):
    """the four legs under a box whose front-bottom-left is (x, y0f): back pair first (shaded), returns nothing;
    call draw_front afterwards via the returned function (so the body can be drawn in between)"""
    inset = lw / 2 + 1 if inset is None else inset
    xs = [x + inset, x + w - inset]
    back = shade(fill, -.22)
    for i, xx in enumerate(xs):
        leg(p, kind, xx + dx, y0b, ground - dy, lw, back, flip=(-1 if i == 0 else 1) if flip_out else 1)

    def front():
        for i, xx in enumerate(xs):
            leg(p, kind, xx, y0f, ground, lw, fill, flip=(-1 if i == 0 else 1) if flip_out else 1)
    return front


def table(p, x, y, w, dx, dy, wood, top_t=9, leg_kind="square", lw=11, apron=12, over=6, top=None, legfill=None,
          stretcher=False):
    """a table: its top's front face at (x - over, y, w + 2 over, top_t), the apron below it, four legs to the ground"""
    legfill = legfill or wood
    ay = y + top_t
    xs = [x + lw / 2, x + w - lw / 2]
    for i, xx in enumerate(xs):
        leg(p, leg_kind, xx + dx, ay - dy, GROUND - dy, lw, shade(legfill, -.22), flip=-1 if i == 0 else 1)
    if stretcher:
        rail(p, xs[0] + dx, xs[1] + dx, GROUND - dy - 30, 6, shade(legfill, -.22))
    if apron:
        p.box(x, ay, w, apron, dx, dy, shade(wood, -.08), side=shade(wood, -.3))
    for i, xx in enumerate(xs):
        leg(p, leg_kind, xx, ay, GROUND, lw, legfill, flip=-1 if i == 0 else 1)
    if stretcher:
        rail(p, xs[0], xs[1], GROUND - 30, 6, legfill)
    fd, td, sd = p.box(x - over, y, w + 2 * over, top_t, dx, dy, wood, top or shade(wood, .14), shade(wood, -.22))
    grain(p, td, x - over, y - dy, x + w + over + dx, y, shade(wood, -.15), n=3)
    return fd, td, sd


def chair(p, x, sy, w, dx, dy, wood, leg_kind="square", lw=9, seat_t=8, seat_fill=None, pad=False, back="slat", bh=90,
          n=3, back_fill=None, post_w=None, stretch=True, arms=None, arm_h=32, tilt=0, finials=False, crest=False, ground=GROUND):
    """a chair seen 3/4 from the front: seat front face (x, sy, w, seat_t), back legs dy higher and dx to the right,
    the back standing on the back edge of the seat bh high (kinds slat, ladder, splat, spindle, bars, upholstered, none);
    arms: a colour for upholstered arm pads or True for plain wooden arms"""
    pw = post_w or lw
    seat_fill = seat_fill or wood
    back_fill = back_fill or seat_fill if back == "upholstered" else back_fill or wood
    bk = shade(wood, -.22)
    sb = sy + seat_t                         # seat bottom (front)
    xl, xr = x + lw / 2 + 1, x + w - lw / 2 - 1
    byb = sy - dy                            # back edge top
    top = byb - bh
    tx = tilt
    # back legs + posts (one piece each)
    for i, xx in enumerate((xl + dx, xr + dx)):
        fl = -1 if i == 0 else 1
        if leg_kind in ("square", "tapered", "splayed", "sabre"):
            k = leg_kind if leg_kind != "sabre" else "sabre"
            leg(p, k, xx, sb - dy, ground - dy, lw, bk, flip=fl)
        else:
            leg(p, leg_kind, xx, sb - dy, ground - dy, lw, bk, flip=fl)
    if back != "none":
        pl, pr = xl + dx, xr + dx
        # back posts, leaning back by tilt (their tops tx to the right)
        for xx in (pl, pr):
            p.path(ribbon_d([(xx, byb + 4), (xx + tx * .5, byb - bh * .5), (xx + tx, top)], [pw, pw, pw * .9]), shade(wood, -.08))
            if finials:
                p.oval(xx + tx, top - 4, pw * .55, pw * .55, shade(wood, -.08))
        ix0, ix1 = pl + pw / 2, pr - pw / 2
        def at(yy):       # the x shift of the leaning back at height yy
            return tx * (byb - yy) / bh
        if back == "upholstered":
            d = smooth([(ix0 + at(byb), byb + 2, 0), (ix0 + at(top + 10) - 2, top + 10), (ix0 + at(top) + 8, top - 2),
                        ((ix0 + ix1) / 2 + at(top), top - 6), (ix1 + at(top) - 8, top - 2), (ix1 + at(top + 10) + 2, top + 10),
                        (ix1 + at(byb), byb + 2, 0)], t=.8)
            p.path(d, back_fill)
            with p.clip(d):
                p.rect(ix1 - 12 + at(top), top - 10, 30, bh + 20, shade(back_fill, -.15), line=False)
        elif back in ("slat", "ladder"):
            k = n
            span = bh * (.62 if back == "slat" else .8)
            sh = (span / k) * (.55 if back == "slat" else .5)
            for j in range(k):
                yy = top + 4 + j * span / k
                arch = 5 if back == "ladder" else 0
                xa, xb = ix0 + at(yy) - 2, ix1 + at(yy) + 2
                d = smooth([(xa, yy + arch, 0), ((xa + xb) / 2, yy - arch * .3), (xb, yy + arch, 0), (xb, yy + arch + sh, 0),
                            ((xa + xb) / 2, yy - arch * .3 + sh), (xa, yy + arch + sh, 0)], t=1 if arch else 0)
                p.path(d, wood)
            if crest:
                p.path(ribbon_d([(ix0 + at(top) - 8, top + 4), ((ix0 + ix1) / 2 + at(top), top - 6), (ix1 + at(top) + 8, top + 4)], 12), wood)
        elif back == "splat":
            p.rect(ix0 + at(top) - 3, top, ix1 - ix0 + 6, 12, wood, r=3)
            cx = (ix0 + ix1) / 2
            sw = (ix1 - ix0) * .2
            d = smooth([(cx - sw * .7 + at(byb), byb, 0), (cx - sw * 1.3 + at(byb - bh * .3), byb - bh * .3), (cx - sw * .5 + at(byb - bh * .65), byb - bh * .65),
                        (cx - sw * 1.1 + at(top + 12), top + 12, 0), (cx + sw * 1.1 + at(top + 12), top + 12, 0),
                        (cx + sw * .5 + at(byb - bh * .65), byb - bh * .65), (cx + sw * 1.3 + at(byb - bh * .3), byb - bh * .3),
                        (cx + sw * .7 + at(byb), byb, 0)])
            p.path(d, wood)
        elif back in ("spindle", "bars"):
            rt = 12 if back == "spindle" else 10
            for j in range(n):
                xx = ix0 + (ix1 - ix0) * (j + 1) / (n + 1)
                p.tube("M%s,%s L%s,%s" % (f(xx + at(byb)), f(byb), f(xx + at(top + rt)), f(top + rt)), shade(wood, -.05), 4.5, width=2)
            p.rect(ix0 + at(top) - 4, top, ix1 - ix0 + 8, rt, wood, r=3)
    # seat
    if pad:
        fd, td = cushion(p, x - 2, sy - 2, w + 4, seat_t + 4, dx, dy, seat_fill, r=5)
    else:
        fd, td, sd = seat(p, x, sy, w, seat_t, dx, dy, seat_fill)
    # front legs
    for i, xx in enumerate((xl, xr)):
        leg(p, leg_kind, xx, sb, ground, lw, wood, flip=-1 if i == 0 else 1)
    if stretch:
        sy2 = ground - (ground - sb) * .35
        if leg_kind != "splayed":
            rail(p, xl + lw / 2, xr - lw / 2, sy2, 5, shade(wood, -.05))
    if arms:
        afill = arms if isinstance(arms, str) else wood
        for i, xx in enumerate((xl, xr)):
            ay = sy - arm_h
            p.tube("M%s,%s L%s,%s" % (f(xx), f(sb - 2), f(xx), f(ay + 4)), shade(wood, -.04), lw * .7, width=2.5)
            p.path(ribbon_d([(xx + dx + tx * (arm_h + dy) / max(bh, 1), ay - dy), (xx - 2, ay)], 9), afill)
            p.oval(xx - 2, ay, 7, 5, shade(afill, .1))
    return fd


def feet(p, kind, x, w, y, dx, dy, h, fill, inset=6, back=True):
    """feet under a case whose front bottom edge is at y (x .. x + w): front pair + the back right one"""
    xs = [(x + inset, y), (x + w - inset, y)]
    if back: xs = [(x + w - inset + dx, y - dy)] + xs
    for i, (xx, yy) in enumerate(xs):
        c = shade(fill, -.25) if back and i == 0 else fill
        if kind == "bun":
            p.oval(xx, yy + h * .5, h * .75, h * .55, c)
        elif kind == "bracket":
            fl = 1 if xx > x + w / 2 else -1
            p.path(smooth([(xx - 8 * fl - 6 * fl, yy - 1, 0), (xx + 6 * fl, yy - 1, 0), (xx + 6 * fl, yy + h, 0), (xx - 1 * fl, yy + h, 0),
                           (xx - 4 * fl, yy + h * .45), (xx - 14 * fl, yy + 2, 0)], t=.7), c)
        elif kind == "square":
            p.rect(xx - 5, yy - 1, 10, h + 1, c)
        elif kind == "turned":
            leg(p, "turned", xx, yy - 1, yy + h, 12, c)
        elif kind == "claw":
            p.path(smooth([(xx - 6, yy - 2, 0), (xx + 6, yy - 2, 0), (xx + 4, yy + h * .55), (xx + 9, yy + h, 0), (xx - 9, yy + h, 0),
                           (xx - 4, yy + h * .55)]), c)


def cabinet(p, x, y, w, h, dx, dy, wood, rows, frame=7, gap=4, knobc=BRASS, panel=True, inner=None, seed=0, grain_on=True,
            top=None, side=None, cell_fill=None, handles="auto"):
    """a case: box (front x, y, w, h) + rows of cells top to bottom; returns (front_d, top_d, side_d, cells)"""
    fd, td, sd = p.box(x, y, w, h, dx, dy, wood, top or shade(wood, .15), side or shade(wood, -.22))
    if grain_on:
        grain(p, sd, x + w, y - dy, x + w + dx, y + h, shade(wood, -.38), n=2, vertical=True, opacity=.4, seed=seed)
    cf = cell_fill or shade(wood, .07)
    inner = inner or shade(wood, -.5)
    cy = y + frame
    total = h - 2 * frame - gap * (len(rows) - 1)
    cells = []
    for row in rows:
        kind, frac, nn = (tuple(row) + (1, 1))[:3]
        rh = total * frac
        cw = (w - 2 * frame - gap * (nn - 1)) / nn
        for i in range(nn):
            cx = x + frame + i * (cw + gap)
            cells.append((kind, cx, cy, cw, rh))
            if kind == "drawer":
                d = p.rect(cx, cy, cw, rh, cf, r=2, width=2.2)
                if cw > 70 and handles != "knob":
                    pull(p, cx + cw * .25, cy + rh / 2, 12, knobc); pull(p, cx + cw * .75, cy + rh / 2, 12, knobc)
                elif cw > 70:
                    knob(p, cx + cw * .25, cy + rh / 2, min(4.5, rh * .2), knobc); knob(p, cx + cw * .75, cy + rh / 2, min(4.5, rh * .2), knobc)
                else:
                    knob(p, cx + cw / 2, cy + rh / 2, min(4.5, rh * .2), knobc)
            elif kind == "door":
                p.rect(cx, cy, cw, rh, cf, r=2, width=2.2)
                if panel:
                    pd = p.rect(cx + 7, cy + 7, cw - 14, rh - 14, shade(wood, -.07), r=2, width=1.8)
                    grain(p, pd, cx + 7, cy + 7, cx + cw - 7, cy + rh - 7, shade(wood, -.28), n=2, vertical=True, opacity=.4, seed=seed + i)
                kx = cx + cw - 6 if (nn == 1 or i % 2 == 0) else cx + 6
                if nn == 1: kx = cx + cw - 7
                knob(p, kx, cy + rh / 2, 3.6, knobc)
            elif kind == "glass":
                p.rect(cx, cy, cw, rh, cf, r=2, width=2.2)
                gd = p.rect(cx + 6, cy + 6, cw - 12, rh - 12, inner, width=1.8)
                with p.clip(gd):
                    ns = max(1, int(rh / 45))
                    for k in range(1, ns + 1):
                        p.rect(cx, cy + 6 + (rh - 12) * k / (ns + 1) - 2, cw, 4, shade(wood, -.25), line=False)
                    p.path(gd, GLASS, line=False, opacity=.35)
                    p.poly([(cx + 10, cy + rh), (cx + 20, cy + rh), (cx + cw, cy + rh * .4), (cx + cw, cy + rh * .4 - 10)], WHITE, line=False, opacity=.45)
                kx = cx + cw - 5 if (nn == 1 or i % 2 == 0) else cx + 5
                knob(p, kx, cy + rh / 2, 3, knobc)
            elif kind in ("open", "books"):
                p.rect(cx, cy, cw, rh, inner, width=2.2)
                p.poly([(cx + cw - 7, cy), (cx + cw, cy), (cx + cw, cy + rh), (cx + cw - 7, cy + rh - 4)], shade(inner, .18), line=False)
                if kind == "books":
                    books(p, cx + 2, cx + cw - 2, cy + rh, rh - 6, seed=seed + len(cells))
            elif kind == "blank":
                pass
        cy += rh + gap
    return fd, td, sd, cells
