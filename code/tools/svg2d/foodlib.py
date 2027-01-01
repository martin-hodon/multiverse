"""foodlib.py -- shared helpers for the shop food pictures (mm_shop_food_*.py), in core.py's look. One section per builder;
add functions, never change another section's output."""


# ======================================================================================================================
# ---- section: shop-food-0 (bakery, meat-fish, dairy-eggs, sweets; mm_shop_food_0.py) ------------------------------------
# ======================================================================================================================
# Helpers in core.py's look, for packaged and fresh food standing on GY (producelib's ground line) with a soft shadow.
#   f0_extrude(p, d, steps, dx, dy, fill)    a flat shape pushed back by (dx, dy): its stamped copies, outlined as one
#   f0_clipped(p, d)                          Pic.clip with the path kept once in the defs (producelib.clipd)
#   f0_speckle(p, d, box, n, r, col, seed)    little dots / flecks clipped to a body (flour, salt, seeds, pores)
#   f0_sprinkles(p, d, box, n, cols, seed)    hundreds-and-thousands: short rotated capsules clipped to icing
#   f0_tub_d(cx, top, bot, rt, rb, tilt)      a tapered round tub's outline seen a little from above (rim ellipse front half)
#   f0_tub(p, cx, top, bot, rt, rb, col, inner) the tub drawn: wall, rim ellipse (inner: its contents' colour, or a lid)
#   f0_case(p, cx, top, bot, rt, rb, col)     a fluted paper baking case (muffin, cupcake, praline)
#   f0_cut_cylinder(p, cx, cy, rx, ry, h, a0, a1, wall, top, face, face_fn)
#                                             a round cake / cheese with a wedge cut out at the front (gap a0..a1 degrees)
#   f0_tray(p, cx, cy, rx, ry, depth, col)    a shop meat tray in 3/4 (rim + well); returns the well's path
#   f0_film(p, d)                             cling film over a tray: a pale sheen and two glints
#   f0_carton(p, x, y, w, h, dx, dy, ridge, front, side, roof)   a gable-top carton (milk, juice)
#   f0_egg_d(cx, cy, r, rot)                  an egg outline (narrow end up)
#   f0_fish(p, x0, x1, cy, h, back, belly, ...) a whole fish in side view facing right; returns the body path
#   f0_twist(p, cx, cy, w, h, col, rot)       a twist-wrapped sweet
#   f0_wave_d(x0, x1, y, amp, n)              an open wavy line (icing edges, bacon ripples)
import math as _m, random as _r
from core import smooth as _smooth, f as _f, poly as _poly, shade as _shade, outline as _outline, mix as _mix, oval_d as _oval_d
from producelib import _ref as _f0_ref, use as _f0_use, clip_ref as _f0_clip_ref, clipd as f0_clipped, stamp as _f0_stamp, circle_d as _f0_circle_d

F0_TILT = .32


def f0_extrude(p, d, steps, dx, dy, fill, line=True, side=None):
    """d pushed back by (dx, dy) in `steps` copies: first all outlines (thick), then the fills, so the hull is outlined once;
    the front copy (at offset 0) is drawn last in fill, the others in side (default a shade of fill)"""
    pid = _f0_ref(p, d)
    side = side or _shade(fill, -.18)
    offs = [(dx * (steps - i) / steps, dy * (steps - i) / steps) for i in range(steps + 1)]
    lc = _outline(fill) if line is True else line
    if lc:
        p.raw('<g fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round">' % (lc, lc, _f(2 * 3.0)))
        p.raw("".join('<use href="#%s" x="%s" y="%s"/>' % (pid, _f(x), _f(y)) for x, y in offs))
        p.raw("</g>")
    p.raw('<g fill="%s">' % side)
    p.raw("".join('<use href="#%s" x="%s" y="%s"/>' % (pid, _f(x), _f(y)) for x, y in offs[:-1]))
    p.raw("</g>")
    _f0_use(p, pid, fill, line=lc, width=1.5)
    return pid


def f0_speckle(p, d, box, n, r, col, seed=1, opacity=1.0, rx=None, rot=None):
    """n dots (or rx x r ovals, rotated rot or at random) scattered over box (cx, cy, rx, ry), clipped to d"""
    cx, cy, bx, by = box
    g = _r.Random(seed)
    pts = []
    while len(pts) < n:
        x, y = g.uniform(-1, 1), g.uniform(-1, 1)
        if x * x + y * y <= 1: pts.append((cx + x * bx, cy + y * by))
    with f0_clipped(p, d):
        if rx is None:
            _f0_stamp(p, _f0_circle_d(r), pts, col, opacity=opacity)
        else:
            p.raw('<g fill="%s"%s>' % (col, ' opacity="%s"' % _f(opacity) if opacity < 1 else ""))
            p.raw("".join('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" transform="rotate(%s %s %s)"/>' % (
                _f(x), _f(y), _f(rx), _f(r), _f(rot if rot is not None else g.uniform(0, 180)), _f(x), _f(y)) for x, y in pts))
            p.raw("</g>")
    return pts


def f0_sprinkles(p, d, box, n, cols, seed=3, size=(5, 1.8)):
    """sprinkles: short capsules in the colours cols, at random angles, clipped to d"""
    cx, cy, bx, by = box
    g = _r.Random(seed)
    with f0_clipped(p, d):
        by_col = {}
        for i in range(n):
            x, y = g.uniform(-1, 1), g.uniform(-1, 1)
            if x * x + y * y > 1: continue
            by_col.setdefault(cols[i % len(cols)], []).append((cx + x * bx, cy + y * by, g.uniform(0, 180)))
        for c, pts in by_col.items():
            p.raw('<g stroke="%s" stroke-width="%s" stroke-linecap="round">' % (c, _f(size[1] * 2)))
            p.raw("".join('<path d="M%s,%s l%s,%s"/>' % (_f(x - size[0] * _m.cos(_m.radians(a)) / 2), _f(y - size[0] * _m.sin(_m.radians(a)) / 2),
                                                          _f(size[0] * _m.cos(_m.radians(a))), _f(size[0] * _m.sin(_m.radians(a)))) for x, y, a in pts))
            p.raw("</g>")


def f0_tub_d(cx, top, bot, rt, rb, tilt=F0_TILT):
    """a round tub (wider at the top by rt vs rb), seen from a little above: the wall's outline incl. the rim's front"""
    return ("M%s,%s L%s,%s A%s,%s 0 0 0 %s,%s L%s,%s A%s,%s 0 0 1 %s,%s Z" % (
        _f(cx - rt), _f(top), _f(cx - rb), _f(bot), _f(rb), _f(rb * tilt), _f(cx + rb), _f(bot), _f(cx + rt), _f(top),
        _f(rt), _f(rt * tilt), _f(cx - rt), _f(top)))


def f0_tub(p, cx, top, bot, rt, rb, col, inner=None, tilt=F0_TILT, rim=None, sheen=True):
    """a tub: wall in col (its right third in shade), the rim ellipse in rim (default a light col), the opening inside in
    inner (None: no opening, a flat lid in rim). Returns (wall path, opening path)"""
    wall = _f0_ref(p, f0_tub_d(cx, top, bot, rt, rb, tilt))
    _f0_use(p, wall, col, line=_outline(col))
    with _f0_clip_ref(p, wall):
        p.path(_poly([(cx + rt * .45, top - 40), (cx + rt + 10, top - 40), (cx + rb + 10, bot + 40), (cx + rb * .45, bot + 40)]), _shade(col, -.16), line=False)
        if sheen: p.path(_poly([(cx - rt * .62, top - 40), (cx - rt * .45, top - 40), (cx - rb * .45, bot + 40), (cx - rb * .62, bot + 40)]), "#ffffff", line=False, opacity=.35)
    _f0_use(p, wall, "none", line=_outline(col))
    rim = rim or _shade(col, .25)
    p.oval(cx, top, rt, rt * tilt, rim, line=_outline(col))
    op = None
    if inner:
        op = p.oval(cx, top + 1, rt - 6, rt * tilt - 3.5, inner, line=_outline(inner), width=2)
    return wall, op


def f0_case(p, cx, top, bot, rt, rb, col, n=9, tilt=.22):
    """a fluted paper case: a tapered wall with pleat lines and a zigzag-free top edge (the cake sits over it)"""
    wall = _f0_ref(p, f0_tub_d(cx, top, bot, rt, rb, tilt))
    _f0_use(p, wall, col, line=_outline(col))
    with _f0_clip_ref(p, wall):
        dk = _shade(col, -.2)
        for i in range(n + 1):
            u = -1 + 2 * i / n
            x0, x1 = cx + rt * u, cx + rb * u
            p.path(_poly([(x0 - rt / n * .45, top - 2), (x0 + rt / n * .45, top - 2), (x1 + rb / n * .45, bot + 12), (x1 - rb / n * .45, bot + 12)]), dk, line=False)
        p.path(_poly([(cx + rt * .5, top - 20), (cx + rt + 9, top - 20), (cx + rb + 9, bot + 30), (cx + rb * .5, bot + 30)]), "#000", line=False, opacity=.1)
    _f0_use(p, wall, "none", line=_outline(col))
    return wall


def f0_cut_cylinder(p, cx, cy, rx, ry, h, a0, a1, wall, top, face, face_fn=None, top_fn=None, face2=None):
    """a round thing (cake, cheese) with a wedge cut out at the front, angles a0 < a1 in degrees (90 = towards the viewer):
    the outer wall (for the angles outside the gap), the top with the gap, the two cut faces (face; face2 for the left
    one); face_fn(p, face_path, (C, P, H)) draws layers/holes on each face, top_fn(p, top_path) on the top"""
    P = lambda a: (cx + rx * _m.cos(_m.radians(a)), cy + ry * _m.sin(_m.radians(a)))
    arc = lambda b0, b1, dy=0, n=10: [(P(b0 + (b1 - b0) * i / n)[0], P(b0 + (b1 - b0) * i / n)[1] + dy) for i in range(n + 1)]
    C = (cx, cy)
    # wall pieces: right (0..a0) and left (a1..180)
    for b0, b1, c in ((0, a0, _shade(wall, -.15)), (a1, 180, wall)):
        if b1 - b0 < 1: continue
        pts = arc(b0, b1) + list(reversed(arc(b0, b1, h)))
        p.path(_poly(pts), c)
    # the top: the ellipse minus the wedge -- a polygon round the rest of the rim through the centre
    tpts = [C] + arc(a1, a0 + 360, n=36)
    td = p.path(_poly(tpts), top)
    if top_fn: top_fn(p, td)
    # the cut faces: centre to rim, straight down by h; the one on the right (a0) faces left-front, the left one (a1) right-front
    for a, c in ((a1, face2 or _shade(face, -.1)), (a0, face)):
        R = P(a)
        fd = _poly([C, R, (R[0], R[1] + h), (C[0], C[1] + h)])
        p.path(fd, c)
        if face_fn:
            with f0_clipped(p, fd): face_fn(p, fd, (C, R, h))
            p.path(fd, "none", line=_outline(c))
    return P


def f0_layers(p, C, R, h, bands, offset=0):
    """horizontal bands on a cut face from C (centre top) to R (rim top), h deep: bands = [(depth0, depth1, colour)]"""
    for d0, d1, c in bands:
        p.path(_poly([(C[0], C[1] + d0), (R[0], R[1] + d0), (R[0], R[1] + d1), (C[0], C[1] + d1)]), c, line=False)


def f0_tray(p, cx, cy, rx, ry, depth, col, r=18):
    """a shop meat tray seen from a little above: a rounded-rectangle rim (2 rx x 2 ry) on a slightly smaller base `depth`
    lower; returns the well's path (the floor + inner walls, where the goods lie)"""
    from core import rect_d
    p.path(rect_d(cx - rx * .94, cy - ry + depth, rx * 1.88, ry * 2, r), _shade(col, -.25))
    p.path(rect_d(cx - rx, cy - ry, rx * 2, ry * 2, r), col)
    well = p.path(rect_d(cx - rx + 12, cy - ry + 9, rx * 2 - 24, ry * 2 - 18, r * .7), _shade(col, -.12), line=_outline(col), width=2)
    return well


def f0_film(p, d, box):
    """cling film on top: a faint light sheen and two diagonal glints, clipped to d"""
    cx, cy, rx, ry = box
    with f0_clipped(p, d):
        p.path(_poly([(cx - rx * .7, cy - ry * 1.2), (cx - rx * .45, cy - ry * 1.2), (cx - rx * .9, cy + ry * 1.2), (cx - rx * 1.15, cy + ry * 1.2)]), "#ffffff", line=False, opacity=.45)
        p.path(_poly([(cx + rx * .3, cy - ry * 1.2), (cx + rx * .38, cy - ry * 1.2), (cx - rx * .02, cy + ry * 1.2), (cx - rx * .1, cy + ry * 1.2)]), "#ffffff", line=False, opacity=.5)


def f0_carton(p, x, y, w, h, dx, dy, ridge, front, side, roof=None, fin=10):
    """a gable-top carton: the front face (x, y, w, h), the right side receding by (dx, -dy), a roof rising `ridge` above
    the shoulder to a ridge half way back, the sealed fin on the ridge. Returns (front path, side path, roof path)"""
    roof = roof or _shade(front, .1)
    rl, rr = (x + dx / 2, y - dy / 2 - ridge), (x + w + dx / 2, y - dy / 2 - ridge)
    sd = p.poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)], side)
    gd = p.poly([(x + w, y), (x + w + dx, y - dy), rr], _shade(side, -.1))
    p.poly([(rl[0] - 2, rl[1]), (rr[0] + 2, rr[1]), (rr[0] + 2, rr[1] - fin), (rl[0] - 2, rl[1] - fin)], _shade(roof, .08))
    rd = p.poly([(x, y), (x + w, y), rr, rl], roof)
    from core import rect_d
    fd = p.path(rect_d(x, y, w, h), front)
    return fd, sd, rd


def f0_egg_d(cx, cy, r, rot=0, k=1.28):
    """an egg (r: half its width; k: height / width), the narrow end up, centred on (cx, cy)"""
    h = r * k
    pts = [(cx, cy - h), (cx + r * .72, cy - h * .62), (cx + r, cy + h * .08), (cx + r * .74, cy + h * .7), (cx, cy + h * .92),
           (cx - r * .74, cy + h * .7), (cx - r, cy + h * .08), (cx - r * .72, cy - h * .62)]
    from core import rot_pts
    return _smooth(rot_pts(pts, cx, cy, rot) if rot else pts)


def f0_fish(p, x0, x1, cy, h, back, belly, fin=None, eye=True, tail=True, dark=None):
    """a whole fish lying on its side, head at x1 (right): spindle body h tall, forked tail, dorsal/belly fins; back colour
    over the top half fading to belly below. Returns the body path"""
    L = x1 - x0
    fin = fin or _shade(back, -.1)
    tx = x0 + L * .14   # tail root
    if tail:
        p.shape([(tx + 6, cy - 4), (x0 - 2, cy - h * .62, 0), (x0 + L * .06, cy), (x0 - 2, cy + h * .62, 0), (tx + 6, cy + 4)], fin, t=.6)
    # fins
    p.shape([(x0 + L * .5, cy - h * .42), (x0 + L * .56, cy - h * .78, 0), (x0 + L * .66, cy - h * .46)], fin, t=.5)
    p.shape([(x0 + L * .36, cy - h * .3), (x0 + L * .38, cy - h * .55, 0), (x0 + L * .46, cy - h * .38)], fin, t=.5)
    p.shape([(x0 + L * .44, cy + h * .38), (x0 + L * .48, cy + h * .66, 0), (x0 + L * .58, cy + h * .42)], fin, t=.5)
    pts = [(x1, cy + h * .04, 0), (x1 - L * .12, cy - h * .36), (x1 - L * .38, cy - h * .52), (x1 - L * .66, cy - h * .38),
           (tx, cy - h * .1), (tx - 2, cy, 0), (tx, cy + h * .1), (x1 - L * .66, cy + h * .36), (x1 - L * .38, cy + h * .5),
           (x1 - L * .12, cy + h * .32)]
    d = _smooth(pts)
    pid = _f0_ref(p, d)
    _f0_use(p, pid, belly, line=_outline(dark or back))
    with _f0_clip_ref(p, pid):
        p.path(_smooth([(x0 - 10, cy - h), (x1 + 10, cy - h), (x1 + 10, cy - h * .1), (x1 - L * .3, cy + h * .02), (x1 - L * .7, cy - h * .02), (x0 - 10, cy + h * .02)], t=.7), back, line=False)
        # gill cover
        p.stroke(_smooth([(x1 - L * .2, cy - h * .3), (x1 - L * .25, cy), (x1 - L * .2, cy + h * .3)], closed=False), _outline(back), 2.6)
    _f0_use(p, pid, "none", line=_outline(dark or back))
    if eye:
        p.circle(x1 - L * .1, cy - h * .1, h * .1, "#ffffff", line=_outline(back), width=2)
        p.circle(x1 - L * .1, cy - h * .1, h * .055, "#1d1a18", line=False)
    return d


def f0_twist(p, cx, cy, w, h, col, rot=0, band=None):
    """a twist-wrapped sweet: an oval body (w x h) with a pleated fan of wrapper at each end, rotated rot degrees"""
    with p.group("rotate(%s %s %s)" % (_f(rot), _f(cx), _f(cy))):
        for s in (-1, 1):
            x = cx + s * w * .5
            p.shape([(x - s * 4, cy - h * .18), (x + s * w * .42, cy - h * .62, 0), (x + s * w * .36, cy), (x + s * w * .42, cy + h * .62, 0), (x - s * 4, cy + h * .18)], _shade(col, .12), t=.4)
            p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (_f(x + s * 2), _f(cy), _f(x + s * w * .34), _f(cy - h * .3), _f(x + s * 2), _f(cy), _f(x + s * w * .34), _f(cy + h * .3)), _outline(col), 2)
        d = p.oval(cx, cy, w * .55, h * .5, col)
        if band:
            with f0_clipped(p, d):
                p.path(_poly([(cx - w * .12, cy - h), (cx + w * .12, cy - h), (cx + w * .12, cy + h), (cx - w * .12, cy + h)]), band, line=False)
            p.path(d, "none", line=_outline(col))
        p.oval(cx - w * .2, cy - h * .22, w * .14, h * .1, "#ffffff", line=False, opacity=.7)


def f0_wave_d(x0, x1, y, amp, n, phase=0):
    """an open wavy line from x0 to x1 about y, n half-waves"""
    pts = [(x0 + (x1 - x0) * i / (2 * n), y + (amp if (i + phase) % 4 == 1 else -amp if (i + phase) % 4 == 3 else 0)) for i in range(2 * n + 1)]
    return _smooth(pts, closed=False)


def f0_capsule_d(a, b, w0, w1=None):
    """a capsule from a (width w0) to b (width w1): straight sides, round CONVEX ends at both (sausages, bones, rods)"""
    w1 = w0 if w1 is None else w1
    (x0, y0), (x1, y1) = a, b
    L = _m.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    r0, r1 = w0 / 2, w1 / 2
    return "M%s,%s L%s,%s A%s,%s 0 0 0 %s,%s L%s,%s A%s,%s 0 0 0 %s,%s Z" % (
        _f(x0 + nx * r0), _f(y0 + ny * r0), _f(x1 + nx * r1), _f(y1 + ny * r1), _f(r1), _f(r1), _f(x1 - nx * r1), _f(y1 - ny * r1),
        _f(x0 - nx * r0), _f(y0 - ny * r0), _f(r0), _f(r0), _f(x0 + nx * r0), _f(y0 + ny * r0))


def f0_cup(p, cx, top, bot, rt, rb, col, n=7, tilt=.22):
    """a small pleated paper cup (pralines, marzipan): like f0_case, the pleats as one stroked path (a lighter SVG)"""
    wall = f0_tub_d(cx, top, bot, rt, rb, tilt)
    p.path(wall, col)
    p.stroke(" ".join("M%s,%s L%s,%s" % (_f(cx + rt * (-1 + 2 * i / n)), _f(top + 2), _f(cx + rb * (-1 + 2 * i / n)), _f(bot + rb * tilt * .6))
                      for i in range(1, n)), _shade(col, -.25), 2.4)
    return wall
