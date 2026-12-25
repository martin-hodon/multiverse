"""armslib.py -- shared parts for 2D pictures of arms and armour (core.py's look): museum / encyclopedia plates.

Blades, hilts and polearms are drawn in a LOCAL FRAME (kitchenlib.placed): the point at (0, 0), the weapon running down
+y to (0, L); placed(p, cx, cy, ang, L) centres it on (cx, cy) and turns it (ang + = the point leans right).

  blade_geo(Lb, w, keys, bend, tip, wave)   a blade's geometry from its point (s = 0) to the hilt (s = 1, y = Lb): keys
                                            [(s, edge half-width, back half-width[, 'e'/'b' corner])] in units of w;
                                            bend > 0 curves the point to +x (the edge on the convex, -x side); tip:
                                            the point's x offset (units of w); wave: (amplitude, half-waves) for a kris.
                                            Returns a Geo with .d (outline), .at(s, off) (a point off the centreline)
  blade(p, geo, kind, ...)                  draws it: kind "double" (two bevels, light and mid, a ridge or a fuller),
                                            "single" (dark back, light edge bevel), hamon=True a wavy temper line
  fuller(p, geo, s0, s1, fw)                a groove down the middle of the blade
  cross(p, y, half, h, fill, droop, ends)   a crossguard across the axis at y (ends: "ball", "flare", "quatrefoil", None)
  grip(p, y0, y1, w, fill, kind)            a grip: "leather", "wire" (spiral), "cord" (diamond wrap), "ridged" (finger
                                            ridges, gladius), "ito" (katana's diamond braid over pale same)
  pommel(p, y, r, kind, fill)               "disc", "wheel", "ball", "lobed" (viking), "pear", "cap", "ring"
  haft(p, y0, y1, w, fill, w1)              a straight wooden shaft with a dark side, a light line and grain
  socket(p, y0, y1, w0, w1, fill)           a tapering iron socket / ferrule on a shaft
  rivets(p, pts, r, fill)                   round rivet heads (one path)
  mail(p, d, box, r, col)                   mail rings as ONE path (rows of small offset arcs) clipped to d
  lames(p, d, ys, col)                      horizontal plate lames: a dark lap line and a light edge under each
  boss(p, cx, cy, r, fill)                  a domed shield boss with its flange and rivets
  rim(p, d, fill, w)                        a metal rim drawn along a shield's outline
  tassel(p, x, y, L, col)                   a hanging silk tassel (jian, guandao, kabuto cord)
  stand_base(p, cx, w)                      a low wooden display plinth on the ground

PALETTE: STEEL, STEEL_L, STEEL_M, STEEL_D, IRON, IRON_L, BRONZE, BRONZE_L, BRASS, GOLD, LEATHER, LEATHER_D, WOOD,
WOOD_L, WOOD_D, OAK, RED, LACQUER, SILK_BLUE, CLOTH
"""
import math, random
from core import GROUND, shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE
from kitchenlib import placed, capsule_d  # noqa: F401  (re-exported for the batch)
from toolslib import union, band  # noqa: F401
from contextlib import contextmanager
from vehiclelib import _defpath, _use, _ClipUse

STEEL, STEEL_L, STEEL_M, STEEL_D = "#c6cdd4", "#e9edf1", "#a3adb7", "#7c8690"
IRON, IRON_L = "#4f5359", "#7d838b"
BRONZE, BRONZE_L = "#c58b3c", "#e2b46a"
BRASS, GOLD = "#d4a845", "#e6bf4a"
LEATHER, LEATHER_D = "#7d4b2b", "#5a3420"
WOOD, WOOD_L, WOOD_D = "#a8703f", "#cf9a62", "#7a4c26"
OAK = "#b98a52"
RED = "#b8352c"
LACQUER = "#2c2a2e"
SILK_BLUE = "#2f4f8f"
CLOTH = "#e9e2cf"
WHITE = "#ffffff"


@contextmanager
def body(p, d, fill, width=STROKE, line=True):
    """a shape written ONCE (in <defs>) and used three times: its fill, a clip for what is drawn inside the with-block,
    and its outline on top (a third of the bytes of path + clip + outline)"""
    pid = _defpath(p, d)
    _use(p, pid, fill, line=False)
    with _ClipUse(p, pid):
        yield pid
    if line: _use(p, pid, "none", line=outline(fill) if line is True else line, width=width)


# ---- blades ------------------------------------------------------------------------------------------------------------
class Geo:
    def __init__(self, Lb, w, keys, bend, tip, wave):
        self.Lb, self.w, self.keys, self.bend, self.tip, self.wave = Lb, w, keys, bend, tip, wave
        t0 = keys[1][0]                                     # (more stations over the point, so its curve is smooth)
        self.S = sorted(set([k[0] for k in keys] + [i / 10 for i in range(11)] + [t0 * i / 5 for i in range(1, 5)]))
        if wave: self.S = sorted(set(self.S + [i / (wave[1] * 3) for i in range(wave[1] * 3)]))   # (enough stations for even waves)

    def widths(self, s):
        K = self.keys
        for a, b in zip(K, K[1:]):
            if a[0] <= s <= b[0]:
                t = (s - a[0]) / ((b[0] - a[0]) or 1)
                if a[0] == 0: t = t * (2 - t)     # the point's curve is convex (an ogival point)
                return (a[1] + (b[1] - a[1]) * t) * self.w, (a[2] + (b[2] - a[2]) * t) * self.w
        return K[-1][1] * self.w, K[-1][2] * self.w

    def centre(self, s):
        c = self.bend * self.Lb * (1 - s) ** 2
        dc = -2 * self.bend * (1 - s)                       # dc/dy
        if self.wave:
            amp, n = self.wave
            k = min(1, s / .12)                             # the waves fade out into the point
            c += amp * self.w * math.sin(n * math.pi * (1 - s) / .92) * k * (s < .92)
        return c, dc

    def at(self, s, off):
        """the point `off` px across the blade (+ towards the back) at station s"""
        c, dc = self.centre(s)
        n = math.hypot(1, dc)
        return (c + off / n, s * self.Lb - off * dc / n)

    def edge_pts(self, side):
        out = []
        for s in self.S:
            if s <= 0: continue
            wl, wr = self.widths(s)
            corner = any(k[0] == s and len(k) > 3 and k[3] == ("e" if side < 0 else "b") for k in self.keys)
            q = self.at(s, -wl if side < 0 else wr)
            out.append((*q, 0) if corner or s == 1 else q)
        return out

    @property
    def tip_pt(self):
        return (*self.at(0, self.tip * self.w), 0)

    @property
    def d(self):
        L, R = self.edge_pts(-1), self.edge_pts(1)
        return smooth([self.tip_pt] + L + R[::-1])

    def half_d(self, side, frac=1.0):
        """the region between the centreline (or a line frac of the way from the back) and one edge"""
        L = self.edge_pts(side)
        mid = []
        for s in self.S:
            if s <= 0: continue
            wl, wr = self.widths(s)
            mid.append(self.at(s, (wr - (wl + wr) * frac) if side < 0 else 0))
        return smooth([self.tip_pt] + L + mid[::-1], t=.6)


def blade_geo(Lb, w, keys, bend=0.0, tip=0.0, wave=None):
    return Geo(Lb, w, keys, bend, tip, wave)


def blade(p, g, kind="double", fill=STEEL, ridge=True, hamon=False, bevel=.38, edge_line=True):
    d = g.d
    with body(p, d, fill, width=2.6):
        if kind == "double":
            p.path(g.half_d(-1), shade(fill, .45), line=False)
            p.path(g.half_d(1), shade(fill, -.1), line=False)
            if ridge:
                pts = [g.at(s, 0) for s in g.S]
                p.stroke(smooth(pts, closed=False), shade(fill, -.3), 1.3, .8)
        else:
            # single edge: a lit bevel along the edge (a katana's pale tempered zone with its wavy border), the back darker
            L = [g.at(s, -g.widths(s)[0]) for s in g.S if s > 0]
            if hamon:
                M = []
                for i, s in enumerate([x for x in g.S if x > 0]):
                    wl, wr = g.widths(s)
                    M.append(g.at(s, -wl + (wl + wr) * (bevel + (.1 if i % 2 else -.04))))
                hz = smooth([g.tip_pt] + L + M[::-1], t=.8)
                p.path(hz, "#f6f8fa", line=False)
                p.stroke(smooth(M, closed=False, t=.8), shade(fill, -.12), 1.4, .9)
            else:
                M = [g.at(s, -g.widths(s)[0] + (g.widths(s)[0] + g.widths(s)[1]) * bevel) for s in g.S if s > 0]
                p.path(smooth([g.tip_pt] + L + M[::-1], t=.6), shade(fill, .5), line=False)
            B = [g.at(s, g.widths(s)[1]) for s in g.S if s > 0]
            B2 = [g.at(s, g.widths(s)[1] - (g.widths(s)[0] + g.widths(s)[1]) * .18) for s in g.S if s > 0]
            p.path(smooth([g.tip_pt] + B + B2[::-1], t=.6), shade(fill, -.18), line=False)
        if edge_line:
            E = [g.at(s, -g.widths(s)[0] + 1.6) for s in g.S if s > .02]
            p.stroke(smooth(E, closed=False), WHITE, 1.4, .8)
    return d


def fuller(p, g, s0, s1, fw, fill=STEEL, off=0.0):
    a = [g.at(s0 + (s1 - s0) * i / 10, off - fw / 2) for i in range(11)]
    b = [g.at(s0 + (s1 - s0) * i / 10, off + fw / 2) for i in range(11)]
    tip = g.at(s0 - fw / g.Lb * .6, off)
    end = [(*a[-1], 0), (*b[-1], 0)]
    d = smooth([tip] + a[1:-1] + end + b[-2:0:-1], t=.8)
    p.path(d, shade(fill, -.22), line=shade(fill, -.4), width=1.2)
    p.stroke(smooth(b[1:-1], closed=False), shade(fill, .45), 1.2, .8)
    return d


# ---- hilts -------------------------------------------------------------------------------------------------------------
def cross(p, y, half, h, fill=STEEL, droop=0.0, ends=None, waist=.7, width=2.6):
    """a crossguard: a bar 2*half wide, h thick at the ends (waist*h at the middle), its arms drooping by `droop`
    towards the point (+) or the grip (-)"""
    pts = [(-half, y - h / 2 - droop), (-half * .5, y - h * waist / 2 - droop * .25), (0, y - h * waist / 2 - h * .15),
           (half * .5, y - h * waist / 2 - droop * .25), (half, y - h / 2 - droop, 0), (half, y + h / 2 - droop, 0),
           (half * .5, y + h * waist / 2 - droop * .25), (0, y + h * waist / 2 + h * .2),
           (-half * .5, y + h * waist / 2 - droop * .25), (-half, y + h / 2 - droop, 0)]
    pts[0] = (*pts[0], 0)
    d = smooth(pts, t=.6)
    p.path(d, fill, width=width)
    with p.clip(d):
        p.path(rect_d(-half - 4, y - h, 2 * half + 8, h * .45), shade(fill, .4), line=False, opacity=.8)
    if ends == "ball":
        for s in (-1, 1): p.circle(s * half, y - droop, h * .62, fill, width=width)
    elif ends == "flare":
        for s in (-1, 1):
            p.path(smooth([(s * half * .9, y - h * .55 - droop), (s * (half + h * .7), y - h * 1.05 - droop, 0),
                           (s * (half + h * .7), y + h * 1.05 - droop, 0), (s * half * .9, y + h * .55 - droop)]), fill, width=width)
    elif ends == "quatrefoil":
        for s in (-1, 1):
            cx, cy = s * (half + h * .9), y - droop
            r = h * .52
            d2 = " ".join(oval_d(cx + dx * r * .95, cy + dy * r * .95, r, r) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            union(p, [d2], fill, width=width / 2)
            p.circle(cx, cy, r * .55, shade(fill, -.35), line=False)
    return d


def grip(p, y0, y1, w, fill=LEATHER, kind="leather", w1=None, n=None):
    w1 = w1 or w
    mid = (w + w1) / 2 * 1.06
    d = smooth([(-w / 2, y0, 0), (w / 2, y0, 0), (mid / 2, (y0 + y1) / 2), (w1 / 2, y1, 0), (-w1 / 2, y1, 0), (-mid / 2, (y0 + y1) / 2)], t=.7)
    p.path(d, fill, width=2.4)
    L = y1 - y0
    with p.clip(d):
        p.path(rect_d(w * .12, y0 - 2, w, L + 4), shade(fill, -.2), line=False)
        if kind == "wire":
            n = n or int(L / 4)
            s = "".join("M%s,%s L%s,%s" % (f(-w), f(y0 + i * L / n + 3), f(w), f(y0 + i * L / n - 3)) for i in range(n + 1))
            p.stroke(s, shade(fill, -.38), 1.4, .9)
        elif kind == "leather":
            n = n or max(2, int(L / 14))
            s = "".join("M%s,%s L%s,%s" % (f(-w), f(y0 + (i + .5) * L / n + 4), f(w), f(y0 + (i + .5) * L / n - 4)) for i in range(n))
            p.stroke(s, shade(fill, -.35), 1.4, .7)
        elif kind == "cord":
            n = n or max(3, int(L / 9))
            s = ""
            for i in range(n + 1):
                yy = y0 + i * L / n
                s += "M%s,%s L%s,%s M%s,%s L%s,%s" % (f(-w), f(yy - w * .5), f(w), f(yy + w * .5), f(w), f(yy - w * .5), f(-w), f(yy + w * .5))
            p.stroke(s, shade(fill, -.38), 1.5, .85)
        elif kind == "ridged":
            n = n or 3
            for i in range(n):
                yy = y0 + (i + 1) * L / (n + 1)
                p.path(rect_d(-w, yy - 2, 2 * w, 4), shade(fill, -.28), line=False)
        elif kind == "ito":
            n = n or max(3, int(L / 11))
            p.path(rect_d(-w, y0 - 2, 2 * w, L + 4), "#efe9dc", line=False)
            s = ""
            for i in range(n):
                yy = y0 + (i + .5) * L / n
                h = L / n * .5
                s += poly([(-w / 2 - 1, yy - h), (0, yy - h * .25), (w / 2 + 1, yy - h), (w / 2 + 1, yy - h * .2), (0, yy + h * .85), (-w / 2 - 1, yy - h * .2)]) + " "
                s += poly([(-w / 2 - 1, yy + h * .55), (0, yy + h * 1.6), (w / 2 + 1, yy + h * .55), (w / 2 + 1, yy + h * 1.3), (0, yy + h * 2.2), (-w / 2 - 1, yy + h * 1.3)]) + " "
            p.path(s, fill, line=outline(fill), width=1.1)
        p.path(rect_d(-w * .38, y0 - 2, w * .16, L + 4), shade(fill, .4), line=False, opacity=.55)
    p.path(d, "none", line=outline(fill), width=2.4)
    return d


def pommel(p, y, r, kind="disc", fill=STEEL):
    """a pommel whose top touches the grip's end at y"""
    if kind == "disc":
        d = oval_d(0, y + r * .8, r, r * .8); p.path(d, fill)
        p.oval(0, y + r * .8, r * .45, r * .36, shade(fill, -.15), line=shade(fill, -.35), width=1.3)
    elif kind == "wheel":
        d = oval_d(0, y + r, r * .9, r); p.path(d, fill)
        p.oval(0, y + r, r * .5, r * .55, shade(fill, .25), line=shade(fill, -.35), width=1.3)
        p.circle(0, y + r, r * .18, shade(fill, -.3), line=False)
    elif kind == "ball":
        d = oval_d(0, y + r, r, r); p.path(d, fill)
    elif kind == "pear":
        d = smooth([(-r * .35, y, 0), (r * .35, y, 0), (r, y + r * 1.2), (r * .6, y + r * 2), (0, y + r * 2.15), (-r * .6, y + r * 2), (-r, y + r * 1.2)])
        p.path(d, fill)
    elif kind == "lobed":   # the viking 'tea-cosy' / five-lobed pommel over a lower guard bar
        p.path(rect_d(-r * 1.3, y, r * 2.6, r * .55, r * .2), fill)
        lob = " ".join(oval_d(x * r * .55, y + r * .55 + r * .5 + abs(x) * -r * .12 * 0, r * .36, r * .55) for x in (-1.6, -.8, 0, .8, 1.6))
        d = smooth([(-r * 1.2, y + r * .55, 0), (r * 1.2, y + r * .55, 0), (r * 1.1, y + r * 1.1), (r * .5, y + r * 1.55), (0, y + r * 1.65), (-r * .5, y + r * 1.55), (-r * 1.1, y + r * 1.1)])
        p.path(d, fill)
        with p.clip(d):
            p.stroke("".join("M%s,%s L%s,%s" % (f(x * r), f(y + r * .6), f(x * r * 1.25), f(y + r * 1.8)) for x in (-.55, -.2, .2, .55)), shade(fill, -.35), 1.6)
    elif kind == "cap":
        d = rect_d(-r, y, 2 * r, r * 1.1, (1, 1, r * .7, r * .7)); p.path(d, fill)
    elif kind == "ring":
        d = oval_d(0, y + r, r * .9, r); p.path(d, fill)
        p.oval(0, y + r, r * .5, r * .58, "#f4f1ea", line=outline(fill), width=2)
        return d
    with p.clip(d):
        p.path(oval_d(-r * .4, y + r * .6, r * .32, r * .5), WHITE, line=False, opacity=.5)
    return d


# ---- hafts -------------------------------------------------------------------------------------------------------------
def haft(p, y0, y1, w, fill=WOOD, w1=None, grain=True, line=True):
    w1 = w1 or w
    d = smooth([(-w / 2, y0, 0), (w / 2, y0, 0), (w1 / 2, y1, 0), (-w1 / 2, y1, 0)])
    p.path(d, fill, line=line, width=2.4)
    with p.clip(d):
        p.path(poly([(w * .15, y0 - 2), (w, y0 - 2), (w1, y1 + 2), (w1 * .15, y1 + 2)]), shade(fill, -.18), line=False)
        if grain and y1 - y0 > 40:
            L = y1 - y0
            s = ""
            for i, x in enumerate((-.12, .3)):
                a = y0 + L * (.08 + .3 * i)
                s += "M%s,%s L%s,%s " % (f(x * w), f(a), f(x * w * 1.1), f(a + L * .45))
            p.stroke(s, shade(fill, -.35), 1.1, .6)
        p.path(poly([(-w * .32, y0 - 2), (-w * .12, y0 - 2), (-w1 * .12, y1 + 2), (-w1 * .32, y1 + 2)]), shade(fill, .38), line=False, opacity=.75)
    if line: p.path(d, "none", line=outline(fill), width=2.4)
    return d


def socket(p, y0, y1, w0, w1, fill=IRON, rings=True):
    d = smooth([(-w0 / 2, y0, 0), (w0 / 2, y0, 0), (w1 / 2, y1, 0), (-w1 / 2, y1, 0)])
    p.path(d, fill, width=2.2)
    band(p, d, -w1 * .3, -w1 * .05, WHITE, .4)
    if rings:
        p.stroke("M%s,%s L%s,%s" % (f(-w1 / 2), f(y1 - 4), f(w1 / 2), f(y1 - 4)), outline(fill), 1.5)
    return d


def rivets(p, pts, r=2.2, fill=STEEL, line=True):
    """round rivet heads: zero-length round-capped strokes (an outline ring, the head, a glint), three short paths"""
    d = "".join("M%s,%sh0" % (f(x), f(y)) for x, y in pts)
    if line: p.stroke(d, outline(fill), 2 * r + 2.2)
    p.stroke(d, fill, 2 * r)
    p.stroke("".join("M%s,%sh0" % (f(x - r * .3), f(y - r * .3)) for x, y in pts), WHITE, r * .7, .7)


# ---- armour ------------------------------------------------------------------------------------------------------------
def mail(p, d, box, r=3.2, col=STEEL_D, op=.85, w=1.3, ring=None):
    """mail: interlinked open rings in staggered rows (every other row offset half a ring) clipped to d. One row is
    written once in <defs> and <use>d per row, twice (a dark outline, then the ring in `ring`, default a light steel)."""
    x0, y0, x1, y1 = box
    ring = ring or shade(col, .55)
    dx, dy = r * 1.75, r * 1.25
    n = int((x1 - x0) / dx) + 3
    cr = "a%s,%s 0 1 0 %s,0a%s,%s 0 1 0 -%s,0m%s,0" % (f(r), f(r), f(2 * r), f(r), f(r), f(2 * r), f(dx))
    p._id += 1; rid = "r%d" % p._id
    p.defs.append('<path id="%s" fill="none" d="M%s,0%s"/>' % (rid, f(-r), cr * n))
    rows = []
    y, k = y0, 0
    while y < y1 + r:
        rows.append((x0 - dx + (dx / 2 if k % 2 else 0), y)); y += dy; k += 1
    uses = "".join('<use href="#%s" x="%s" y="%s"/>' % (rid, f(x), f(y)) for x, y in rows)
    with p.clip(d):
        p.raw('<g stroke="%s" stroke-width="%s"%s>%s</g>' % (outline(col), f(w + 1.6), ' opacity="%s"' % f(op) if op < 1 else "", uses))
        p.raw('<g stroke="%s" stroke-width="%s">%s</g>' % (ring, f(w), uses))


def lames(p, d, ys, col, x0=0, x1=256, light=True):
    with p.clip(d):
        p.stroke("".join("M%s,%sH%s" % (f(x0), f(y), f(x1)) for y in ys), outline(col), 2.0)
        if light:
            p.stroke("".join("M%s,%sH%s" % (f(x0), f(y + 2.4), f(x1)) for y in ys), shade(col, .45), 1.4, .8)


def boss(p, cx, cy, r, fill=IRON, rivets_n=0):
    p.circle(cx, cy, r * 1.35, shade(fill, -.12))
    if rivets_n:
        rivets(p, [(cx + r * 1.15 * math.cos(2 * math.pi * i / rivets_n), cy + r * 1.15 * math.sin(2 * math.pi * i / rivets_n)) for i in range(rivets_n)], 1.6, shade(fill, .2))
    p.circle(cx, cy, r, fill)
    p.path(oval_d(cx - r * .35, cy - r * .35, r * .35, r * .25, -35), WHITE, line=False, opacity=.6)


def rim(p, d, fill=IRON, w=7):
    p.stroke(d, outline(fill), w + 4)
    p.stroke(d, fill, w)
    p.stroke(d, shade(fill, .4), 1.4, .7)


def tassel(p, x, y, L, col=RED, cord=None, w=10):
    cord = cord or col
    p.tube("M%s,%s q3,%s 0,%s" % (f(x), f(y), f(L * .2), f(L * .35)), cord, 2.4, width=1.2)
    k = y + L * .35
    p.path(smooth([(x - 3, k, 0), (x + 3, k, 0), (x + w / 2, k + L * .65, 0), (x - w / 2, k + L * .65, 0)], t=.5), col, width=2)
    with p.clip(smooth([(x - 3, k, 0), (x + 3, k, 0), (x + w / 2, k + L * .65, 0), (x - w / 2, k + L * .65, 0)], t=.5)):
        p.stroke("".join("M%s,%s L%s,%s" % (f(x + i * .8), f(k + 4), f(x + i * w * .16), f(k + L)) for i in range(-3, 4)), shade(col, -.35), 1.1)
    p.rect(x - 4, k - 1, 8, 5, shade(col, .2), r=2, width=1.6)


def stand_base(p, cx, w, h=10, fill=WOOD_D):
    p.shadow(cx, w * 1.15, opacity=.16)
    p.rect(cx - w / 2, GROUND - h, w, h, fill, r=2)
    p.rect(cx - w / 2 + 4, GROUND - h - 5, w - 8, 6, shade(fill, .2), r=2, width=2.2)


# ---- ribbons, mirrors ----------------------------------------------------------------------------------------------------
def ribbon_d(pts, widths, ends=(True, True), t=1.0, n=6):
    """a band of varying width along a smooth centreline through pts (a bow's limb, a horn, a cord, an arm): widths
    per point; ends: (pointed?) at the first / last point -- True gives a corner there, False a square end"""
    from core import smooth as _sm
    # sample the centreline densely (Catmull-Rom), widths linearly
    P = list(pts)
    C, W = [], []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            u = k / n
            u2, u3 = u * u, u * u * u
            C.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u2 +
                                 (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u3) for j in (0, 1)))
            W.append(widths[i] + (widths[i + 1] - widths[i]) * u)
    C.append(P[-1]); W.append(widths[-1])
    L, R = [], []
    for i, (x, y) in enumerate(C):
        a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        h = math.hypot(dx, dy) or 1
        nx, ny = -dy / h, dx / h
        L.append((x + nx * W[i] / 2, y + ny * W[i] / 2)); R.append((x - nx * W[i] / 2, y - ny * W[i] / 2))
    L = L[::2] + ([L[-1]] if len(L) % 2 == 0 else [])
    R = R[::2] + ([R[-1]] if len(R) % 2 == 0 else [])
    out = [(*q, 0) if (i == 0 or i == len(L) - 1) else q for i, q in enumerate(L)]
    back = [(*q, 0) if (i == 0 or i == len(R) - 1) else q for i, q in enumerate(R)][::-1]
    return _sm(out + back, t=t)


def mirrored(p, cx=128):
    """a group mirrored about x = cx: draw a half-piece twice, once plain and once in this group"""
    return p.group("matrix(-1,0,0,1,%s,0)" % f(2 * cx))


from contextlib import contextmanager


@contextmanager
def twice(p, cx=128):
    """what is drawn inside goes into <defs> once and is shown twice: as drawn and mirrored about x = cx (the two
    halves of a symmetric piece of armour, at half the file size)"""
    n = len(p.out)
    yield
    rep = ' stroke-linejoin="round" stroke-linecap="round"'     # (the picture is compact()ed: joins come from its group)
    body = [e.replace(rep, "") for e in p.out[n:]]
    del p.out[n:]
    p._id += 1
    gid = "h%d" % p._id
    p.defs.append('<g id="%s">%s</g>' % (gid, "".join(body)))
    p.out.append('<use href="#%s"/>' % gid)
    p.out.append('<use href="#%s" transform="matrix(-1,0,0,1,%s,0)"/>' % (gid, f(2 * cx)))


# ---- guns ----------------------------------------------------------------------------------------------------------------
def flintlock(p, x, y, s=1.0, plate_col=STEEL_M):
    """a flintlock in a gun drawn muzzle to +x: the teardrop lockplate on the wrist, the S-necked cock behind holding
    its flint in the jaws, the L-shaped frizzen standing over the pan in front"""
    with p.group("translate(%s,%s) scale(%s)" % (f(x), f(y), f(s))):
        p.path(smooth([(-32, 3, 0), (-20, -4), (8, -5), (20, -3), (23, 1), (14, 6), (-16, 6)], t=.8), plate_col, width=2)
        p.circle(-9, 0, 4.5, shade(plate_col, .2), width=1.6)
        # the pan and the frizzen over it
        p.path(rect_d(8, -8, 12, 4, 1.5), STEEL_D, width=1.6)
        p.path(smooth([(8, -8, 0), (20, -8, 0), (19, -11, 0), (17, -27, 0), (12, -27, 0), (13, -11, 0)], t=0), STEEL, width=1.8)
        p.stroke("M15,-25 L16,-12", WHITE, 1.2, .7)
        # the cock: an S neck from the tumbler up to the jaws, the flint gripped pointing at the frizzen
        p.tube("M-9,0 C-20,-6 -20,-16 -10,-20", STEEL, 5, width=1.5)
        p.path(rect_d(-12, -29, 13, 4, 1.5), STEEL, width=1.5)
        p.path(rect_d(-12, -21, 13, 4, 1.5), STEEL, width=1.5)
        p.path(poly([(-1, -26), (8, -24), (8, -21), (-1, -21)]), "#6f6a62", width=1.4)
        p.path(rect_d(-14, -30, 3.5, 13, 1.5), STEEL_D, width=1.3)
        rivets(p, [(-22, 1), (10, 1)], 1.5, STEEL_L)


def trigger_guard(p, x0, x1, y, drop=12, col=BRASS):
    p.tube("M%s,%s C%s,%s %s,%s %s,%s" % (f(x0), f(y), f(x0), f(y + drop * 1.3), f(x1), f(y + drop * 1.3), f(x1), f(y)), col, 2.6, width=1.3)
    p.tube("M%s,%s q-1,%s -4,%s" % (f((x0 + x1) / 2), f(y), f(drop * .5), f(drop * .8)), IRON, 2, width=1)
