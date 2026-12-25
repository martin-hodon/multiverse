"""core.py -- the 2D picture engine: flat, outlined vector pictures (a flag's or a 2-D game's look) of animals, plants,
fruit and vegetables, written as SVG. Separate from the 3-D catalogue: assets2d/<group>/<id>.svg plus assets2d/index.json,
shown by assets2d.html.

THE LOOK (every picture keeps it, so a sheet of them reads as one set):
  - a 256 x 256 view box, transparent ground; the subject fills ~85 % of it, standing on y ~= 232 (GROUND) when it stands
  - animals in SIDE VIEW FACING RIGHT (+x), unless the animal is best known otherwise (a ray from above, a butterfly
    spread, an owl's face): say so in the picture's note
  - flat fills in two or three tones -- the base, a SHADE (darker, the far legs, the underside, the shadowed half) and
    now and then a light (a highlight, a pale belly) -- no gradients, no blur, no photographic texture
  - one dark OUTLINE round each shape: the fill's own colour darkened (outline(c)), 3 px, round joins and caps, so
    colours stay clean and nothing is outlined in flat black
  - patterns (stripes, spots, scales) are shapes CLIPPED to the body they lie on (Pic.clip), never painted outside it
  - geometry is built from a few smooth primitives (smooth curves through points, tapered limbs, ellipses, leaves,
    petal rings), not traced: a picture is a short Python function, readable and adjustable

  pic = Pic("Red fox")                      a picture
  pic.path(d, fill, ...)                    any SVG path; smooth(pts) gives a closed smooth outline through points
  pic.blob(cx, cy, rx, ry, fill, rot=0)     an ellipse
  pic.limb(p0, p1, w0, w1, fill)            a tapered capsule from p0 (width w0) to p1 (width w1)
  pic.leaf(base, tip, w, fill, bend=0)      a pointed leaf / petal / ear
  pic.eye(x, y, r)                          an eye: dark iris, small light glint
  with pic.clip(d): ...                     shapes drawn inside a path (stripes on a body)
  with pic.group(transform): ...            a transformed group (rotate, mirror, scale)
  pic.svg() -> str

  OBJECTS (man-made things; helpers added for them, general enough for any group):
  rect_d(x, y, w, h, r=0)                   a rectangle path, corners rounded by r (r may be a 4-tuple tl,tr,br,bl)
  oval_d(cx, cy, rx, ry, rot=0)             an exact ellipse path made of two arcs (short; ellipse_d is 24 curve points)
  regular_d(cx, cy, r, n, rot=0)            a regular n-gon (rot in degrees; rot=0 puts a vertex at the top)
  arc_d(cx, cy, rx, ry, a0, a1)             an open elliptic arc, angles in degrees (0 = +x, 90 = down, SVG's y)
  pic.rect(x, y, w, h, fill, r=0)           a (rounded) rectangle
  pic.poly(pts, fill)                       a straight-edged polygon (poly(pts) gives its path)
  pic.oval(cx, cy, rx, ry, fill, rot=0)     an ellipse like blob, but with the short oval_d path (keeps object SVGs small)
  pic.tube(d, fill, w)                      any open path drawn as an outlined tube w wide (a handle, wire, rod, cord)
  pic.box(x, y, w, h, dx, dy, front, top=None, side=None)
                                            a 3/4-view box: the front face (x, y, w, h), the top face and the right side
                                            face receding by (dx, -dy); top/side default to shade(front, +.18 / -.2);
                                            returns (front_d, top_d, side_d) for clipping details onto a face
  pic.sheen(d, x0, x1, color="#fff", opacity=.5, slant=0)
                                            a vertical highlight band from x0 to x1 clipped to the path d (metal, glass,
                                            glaze); slant tilts it (dx per 100 px of height)
"""
import colorsys, math, re
from contextlib import contextmanager

SIZE, GROUND = 256, 232
STROKE = 3.0


# ---- colours ---------------------------------------------------------------------------------------------------------
def _rgb(c):
    c = c.lstrip("#")
    if len(c) == 3: c = "".join(ch * 2 for ch in c)
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _hex(r, g, b):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v * 255))) for v in (r, g, b))


def shade(c, k=-0.2, sat=0.0):
    """c lightened (k > 0) or darkened (k < 0) in HLS lightness, by k of the way to white / black; sat adds saturation"""
    if c in (None, "none"): return c
    h, l, s = colorsys.rgb_to_hls(*_rgb(c))
    l = l + (1 - l) * k if k > 0 else l * (1 + k)
    return _hex(*colorsys.hls_to_rgb(h, l, max(0, min(1, s + sat))))


def outline(c):
    """the outline drawn round a fill: the fill darkened, a little more saturated (a near-black of its own hue)"""
    if c in (None, "none"): return "#2a2422"
    h, l, s = colorsys.rgb_to_hls(*_rgb(c))
    return _hex(*colorsys.hls_to_rgb(h, min(.22, l * .35), min(1, s * .9 + .1)))


def mix(a, b, t=.5):
    A, B = _rgb(a), _rgb(b)
    return _hex(*(x + (y - x) * t for x, y in zip(A, B)))


# ---- geometry ----------------------------------------------------------------------------------------------------------
def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".") if abs(v - round(v)) > 1e-6 else str(int(round(v)))


def smooth(pts, closed=True, t=1.0):
    """a smooth path through the points (Catmull-Rom as cubic Beziers; t: 1 the usual roundness, 0 straight lines).
    A point given as (x, y, 0) is a CORNER: the curve passes it with a kink (a beak's tip, a hoof, a leaf's point)."""
    P = [(p[0], p[1]) for p in pts]
    sharp = [len(p) > 2 and p[2] == 0 for p in pts]
    n = len(P)
    if n < 2: return ""
    out = ["M%s,%s" % (f(P[0][0]), f(P[0][1]))]
    segs = n if closed else n - 1
    for i in range(segs):
        p0, p1, p2, p3 = (P[(i - 1) % n] if closed or i > 0 else P[i], P[i], P[(i + 1) % n],
                          P[(i + 2) % n] if closed or i + 2 < n else P[(i + 1) % n])
        k1 = 0 if sharp[i] else t / 6
        k2 = 0 if sharp[(i + 1) % n] else t / 6
        c1 = (p1[0] + (p2[0] - p0[0]) * k1, p1[1] + (p2[1] - p0[1]) * k1)
        c2 = (p2[0] - (p3[0] - p1[0]) * k2, p2[1] - (p3[1] - p1[1]) * k2)
        out.append("C%s,%s %s,%s %s,%s" % tuple(f(v) for v in (*c1, *c2, *p2)))
    if closed: out.append("Z")
    return " ".join(out)


def poly(pts, closed=True):
    return "M" + " L".join("%s,%s" % (f(x), f(y)) for x, y, *_ in pts) + (" Z" if closed else "")


def ellipse_d(cx, cy, rx, ry, rot=0, n=24):
    a = math.radians(rot)
    pts = [(cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
            cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a)) for t in (2 * math.pi * i / n for i in range(n))]
    return smooth(pts)


def limb_d(p0, p1, w0, w1, end=True):
    """a tapered capsule: p0 (half width w0/2) to p1 (w1/2), rounded at both ends (end=False: flat at p1)"""
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    a, b = w0 / 2, w1 / 2
    d = "M%s,%s L%s,%s " % (f(x0 + nx * a), f(y0 + ny * a), f(x1 + nx * b), f(y1 + ny * b))
    d += ("A%s,%s 0 0 1 %s,%s " % (f(b), f(b), f(x1 - nx * b), f(y1 - ny * b))) if end and b > 0 else "L%s,%s " % (f(x1 - nx * b), f(y1 - ny * b))
    d += "L%s,%s A%s,%s 0 0 1 %s,%s Z" % (f(x0 - nx * a), f(y0 - ny * a), f(a), f(a), f(x0 + nx * a), f(y0 + ny * a))
    return d


def leaf_d(base, tip, w, bend=0.0, round_=0.5):
    """a pointed leaf from base to tip, w wide at its widest (round_: where along it, 0..1), bent sideways by `bend`
    (a fraction of its length; + to the left of base->tip)"""
    (bx, by), (tx, ty) = base, tip
    L = math.hypot(tx - bx, ty - by) or 1
    ux, uy = (tx - bx) / L, (ty - by) / L
    nx, ny = -uy, ux
    m = lambda s, o: (bx + ux * L * s + nx * (o + bend * L * math.sin(math.pi * s)), by + uy * L * s + ny * (o + bend * L * math.sin(math.pi * s)))
    r = round_
    pts = [(bx, by, 0), m(r * .5, w * .35), m(r, w / 2), m((1 + r) / 2, w * .32), (*m(1, 0), 0),
           m((1 + r) / 2, -w * .32), m(r, -w / 2), m(r * .5, -w * .35)]
    return smooth(pts)


def rot_pts(pts, cx, cy, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c, *rest) for x, y, *rest in pts]


def rect_d(x, y, w, h, r=0):
    """a rectangle path; r rounds the corners (one number, or (tl, tr, br, bl))"""
    tl, tr, br, bl = (r, r, r, r) if not isinstance(r, (tuple, list)) else r
    m = min(w, h) / 2
    tl, tr, br, bl = (min(v, m) for v in (tl, tr, br, bl))
    def a(rr, ex, ey): return " A%s,%s 0 0 1 %s,%s" % (f(rr), f(rr), f(ex), f(ey)) if rr > 0 else ""
    return ("M%s,%s L%s,%s%s L%s,%s%s L%s,%s%s L%s,%s%s Z" %
            (f(x + tl), f(y), f(x + w - tr), f(y), a(tr, x + w, y + tr), f(x + w), f(y + h - br), a(br, x + w - br, y + h),
             f(x + bl), f(y + h), a(bl, x, y + h - bl), f(x), f(y + tl), a(tl, x + tl, y)))


def oval_d(cx, cy, rx, ry, rot=0):
    """an exact ellipse as two SVG arcs -- a much shorter path than ellipse_d's 24 curve points (rot in degrees)"""
    a = math.radians(rot); dx, dy = rx * math.cos(a), rx * math.sin(a)
    return "M%s,%s A%s,%s %s 1 0 %s,%s A%s,%s %s 1 0 %s,%s Z" % (
        f(cx - dx), f(cy - dy), f(rx), f(ry), f(rot), f(cx + dx), f(cy + dy), f(rx), f(ry), f(rot), f(cx - dx), f(cy - dy))


def regular_d(cx, cy, r, n, rot=0):
    """a regular n-gon of circumradius r; rot=0 puts a vertex straight up"""
    return poly([(cx + r * math.sin(math.radians(rot + 360 * i / n)), cy - r * math.cos(math.radians(rot + 360 * i / n))) for i in range(n)])


def arc_d(cx, cy, rx, ry, a0, a1, n=None):
    """an open elliptic arc from angle a0 to a1 (degrees, 0 = +x, 90 = down), as a smooth open path"""
    n = n or max(3, int(abs(a1 - a0) / 15) + 1)
    pts = [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return smooth(pts, closed=False)


# ---- the picture ---------------------------------------------------------------------------------------------------------
class Pic:
    def __init__(self, title="", note=""):
        self.title, self.note = title, note
        self.out, self.defs, self._id = [], [], 0

    def _attrs(self, fill, line, width, opacity, extra=""):
        line = outline(fill) if line is True else line
        a = 'fill="%s"' % (fill or "none")
        if line: a += ' stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"' % (line, f(width))
        if opacity < 1: a += ' opacity="%s"' % f(opacity)
        return a + extra

    def path(self, d, fill, line=True, width=STROKE, opacity=1.0):
        self.out.append('<path d="%s" %s/>' % (d, self._attrs(fill, line, width, opacity))); return d

    def stroke(self, d, color, width=STROKE, opacity=1.0):
        """a line only (a whisker, a vein, a stem drawn as a line)"""
        self.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"%s/>'
                        % (d, color, f(width), ' opacity="%s"' % f(opacity) if opacity < 1 else "")); return d

    def shape(self, pts, fill, line=True, width=STROKE, t=1.0, opacity=1.0):
        return self.path(smooth(pts, t=t), fill, line, width, opacity)

    def blob(self, cx, cy, rx, ry, fill, rot=0, line=True, width=STROKE, opacity=1.0):
        return self.path(ellipse_d(cx, cy, rx, ry, rot), fill, line, width, opacity)

    def circle(self, cx, cy, r, fill, line=True, width=STROKE, opacity=1.0):
        self.out.append('<circle cx="%s" cy="%s" r="%s" %s/>' % (f(cx), f(cy), f(r), self._attrs(fill, line, width, opacity)))

    def limb(self, p0, p1, w0, w1, fill, line=True, width=STROKE, end=True):
        return self.path(limb_d(p0, p1, w0, w1, end), fill, line, width)

    def leaf(self, base, tip, w, fill, bend=0.0, round_=0.5, line=True, width=STROKE, vein=None):
        d = self.path(leaf_d(base, tip, w, bend, round_), fill, line, width)
        if vein: self.stroke("M%s,%s L%s,%s" % (f(base[0]), f(base[1]), f(base[0] + (tip[0] - base[0]) * .85), f(base[1] + (tip[1] - base[1]) * .85)), vein, width * .6)
        return d

    def eye(self, x, y, r=4.5, iris="#1d1a18", glint="#ffffff", ring=None):
        if ring: self.circle(x, y, r * 1.45, ring, line=outline(ring), width=1.5)
        self.circle(x, y, r, iris, line=False)
        self.circle(x + r * .35, y - r * .35, max(1.0, r * .32), glint, line=False)

    def shadow(self, cx, w, y=GROUND, h=None, opacity=.18):
        """the ground shadow under a standing thing"""
        self.out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#000" opacity="%s"/>' % (f(cx), f(y), f(w / 2), f(h or w * .07), f(opacity)))

    @contextmanager
    def clip(self, d):
        self._id += 1; cid = "c%d" % self._id
        self.defs.append('<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, d))
        self.out.append('<g clip-path="url(#%s)">' % cid)
        yield
        self.out.append("</g>")

    @contextmanager
    def group(self, transform="", opacity=1.0):
        self.out.append('<g%s%s>' % (' transform="%s"' % transform if transform else "", ' opacity="%s"' % f(opacity) if opacity < 1 else ""))
        yield
        self.out.append("</g>")

    def raw(self, s):
        self.out.append(s)

    # -- objects (see OBJECTS in the docstring) --
    def rect(self, x, y, w, h, fill, r=0, line=True, width=STROKE, opacity=1.0):
        return self.path(rect_d(x, y, w, h, r), fill, line, width, opacity)

    def oval(self, cx, cy, rx, ry, fill, rot=0, line=True, width=STROKE, opacity=1.0):
        """like blob, drawn with the short exact oval_d path"""
        return self.path(oval_d(cx, cy, rx, ry, rot), fill, line, width, opacity)

    def poly(self, pts, fill, line=True, width=STROKE, opacity=1.0):
        return self.path(poly(pts), fill, line, width, opacity)

    def tube(self, d, fill, w, line=True, width=STROKE):
        """an open path drawn as a tube w wide, outlined in outline(fill) (or `line`), round ends"""
        if line:
            self.stroke(d, outline(fill) if line is True else line, w + 2 * width)
        self.stroke(d, fill, w)
        return d

    def box(self, x, y, w, h, dx, dy, front, top=None, side=None, line=True, width=STROKE):
        """a 3/4-view box: front face (x, y, w, h), top and right side receding by (dx, -dy)"""
        top = top or shade(front, .18); side = side or shade(front, -.2)
        td = poly([(x, y), (x + w, y), (x + w + dx, y - dy), (x + dx, y - dy)])
        sd = poly([(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)])
        fd = rect_d(x, y, w, h)
        if dy > 0: self.path(td, top, line, width)
        if dx > 0: self.path(sd, side, line, width)
        self.path(fd, front, line, width)
        return fd, td, sd

    def sheen(self, d, x0, x1, color="#ffffff", opacity=.5, slant=0):
        """a vertical highlight band x0..x1 clipped to the path d"""
        k = slant / 100 * SIZE
        with self.clip(d):
            self.path(poly([(x0, -10), (x1, -10), (x1 + k, SIZE + 10), (x0 + k, SIZE + 10)]), color, line=False, opacity=opacity)

    def svg(self):
        head = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (SIZE, SIZE, SIZE, SIZE)
        title = "<title>%s</title>" % _esc(self.title) if self.title else ""
        defs = "<defs>%s</defs>" % "".join(self.defs) if self.defs else ""
        return head + title + defs + "".join(self.out) + "</svg>\n"


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ---- the registry ----------------------------------------------------------------------------------------------------------
REGISTRY = {}   # id ("animals/red-fox") -> (title, fn, meta)


def asset(id_, title, three_d=None, **meta):
    """register a picture: @asset("animals/mammals/red-fox", "Red fox", three_d="creatures/mammals/fox")
    three_d: the 3-D asset it stands for (the catalogue key), when there is one -- the viewer links them"""
    def wrap(fn):
        if id_ in REGISTRY: raise ValueError("duplicate 2D asset " + id_)
        REGISTRY[id_] = (title, fn, {**meta, **({"three_d": three_d} if three_d else {})})
        return fn
    return wrap
