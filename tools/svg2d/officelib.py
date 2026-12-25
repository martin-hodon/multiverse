"""officelib.py -- shared parts for 2D pictures of office, school, lab and money things (core.py's look).

No text, numerals or logos anywhere: writing is suggested by grey lines (print: rows of word dashes; hand: wavy runs).

PAPER
  text_lines(p, x0, x1, y0, n, gap, col, w, seed, hand=False)   rows of 'words' (print) or a wavy hand, last row shorter
  sheet(p, x, y, w, h, fill, curl)          a paper sheet with its bottom-right corner curled up; returns its path
  perf_d(x, y, w, h, r, step)               a rectangle with semicircle bites all round (a postage stamp's perforation)
  notch_d(x, y, w, h, r)                    a ticket: a rectangle with half-round notches in the middle of both short ends
  zig_edge_d(x0, x1, y, h, n, up)           a torn zigzag edge as an open run of points (receipts)

DRAWING THINGS (local frame: the tip at (0, 0), running down +y to (0, L); place with kitchenlib.placed)
  pencil_l(p, L, w, body, lead, eraser)     a hexagonal pencil: sharpened wood cone with a scalloped paint edge, three
                                            facets, a crimped ferrule and a pink eraser (eraser=False: a cut end)
  ticks(p, x0, x1, y, step, lens, col)      ruler marks along a line (lens: long / mid / short every 10 / 5 / 1)

METAL / MONEY
  coin(p, cx, cy, r, metal, thick, beads)   a coin seen nearly face on, its edge showing thick px to the right; returns
                                            the face path
  chain(p, pts, col, link)                  a chain of oval links along a polyline
  screw(p, x, y, r, col)                    a slotted screw head
  card(p, x, y, w, h, fill, r)              a plastic card with an edge and a sheen; returns its path
  chip(p, x, y, w, h)                       a smart-card contact chip

PALETTE: PAPER, PAPER_D, INK (grey writing), INK_BLUE, BRASS, GOLD, SILVER, COPPER, BRONZE, GLASS, ...
"""
import math, random
from core import shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE

PAPER, PAPER_D = "#fbf8ef", "#e4dccb"
INK, INK_BLUE = "#9aa0a8", "#3f5fa8"
BRASS, GOLD, SILVER, COPPER, BRONZE = "#d4a845", "#e8b832", "#c8ced6", "#c9773f", "#a8783e"
WOOD, WOOD_D, WOOD_L = "#bd8550", "#8c5a2e", "#e6c28e"
GLASS = "#d3e8ee"
STEEL, CHROME, IRON, BLACK, WHITE = "#c3cad1", "#d3dae1", "#4a4d53", "#33363b", "#ffffff"
ERASER = "#f2a0a8"


def text_lines(p, x0, x1, y0, n, gap, col=INK, w=2.2, seed=1, hand=False, last=.55, opacity=1.0):
    """rows of writing: print = word dashes, hand = a wavy joined line; the last row ends at `last` of the width"""
    R = random.Random(seed)
    parts = []
    for i in range(n):
        y = y0 + i * gap
        xe = x1 if i < n - 1 else x0 + (x1 - x0) * last
        if hand:
            pts, x = [], x0
            while x < xe:
                pts.append((x, y + R.uniform(-1.6, 1.6) - (2.2 if len(pts) % 3 == 1 else 0)))
                x += R.uniform(4, 7)
            if len(pts) > 1: parts.append(smooth(pts, closed=False, t=.8))
        else:
            x = x0
            while x < xe - 4:
                L = R.uniform(8, 22)
                L = min(L, xe - x)
                parts.append("M%s,%sh%s" % (f(x), f(y), f(L)))
                x += L + R.uniform(4, 6)
    d = " ".join(parts)
    p.stroke(d, col, w, opacity)
    return d


def sheet(p, x, y, w, h, fill=PAPER, curl=16, line=True):
    """a paper sheet; its bottom-right corner curled up (curl px), the curl's back in a darker tone"""
    c = curl
    if c <= 0:
        return p.rect(x, y, w, h, fill, line=line)
    d = poly([(x, y), (x + w, y), (x + w, y + h - c), (x + w - c, y + h), (x, y + h)])
    p.path(d, fill, line=line)
    flap = smooth([(x + w, y + h - c, 0), (x + w - c * .95, y + h - c * .75), (x + w - c, y + h, 0)], t=.8)
    p.path(flap, shade(fill, -.12), line=outline(fill) if line else False, width=2)
    return d


def perf_d(x, y, w, h, r=3.2, step=10.0):
    """a rectangle with semicircle bites all round (perforated edge)"""
    def edge(x0, y0, x1, y1):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(L / step)))
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        s = L / n
        out = []
        for i in range(n):
            cx, cy = x0 + ux * s * (i + .5), y0 + uy * s * (i + .5)
            a = (cx - ux * r, cy - uy * r); b = (cx + ux * r, cy + uy * r)
            out.append("L%s,%s A%s,%s 0 0 0 %s,%s" % (f(a[0]), f(a[1]), f(r), f(r), f(b[0]), f(b[1])))
        return " ".join(out)
    return ("M%s,%s " % (f(x), f(y)) + edge(x, y, x + w, y) + " L%s,%s " % (f(x + w), f(y)) + edge(x + w, y, x + w, y + h)
            + " L%s,%s " % (f(x + w), f(y + h)) + edge(x + w, y + h, x, y + h) + " L%s,%s " % (f(x), f(y + h)) + edge(x, y + h, x, y) + " Z")


def notch_d(x, y, w, h, r=10, cr=4):
    """a ticket outline: rounded corners, a half-round notch in the middle of the left and right ends"""
    m = y + h / 2
    return ("M%s,%s L%s,%s Q%s,%s %s,%s L%s,%s A%s,%s 0 0 0 %s,%s L%s,%s Q%s,%s %s,%s L%s,%s Q%s,%s %s,%s L%s,%s A%s,%s 0 0 0 %s,%s L%s,%s Q%s,%s %s,%s Z"
            % (f(x + cr), f(y), f(x + w - cr), f(y), f(x + w), f(y), f(x + w), f(y + cr), f(x + w), f(m - r), f(r), f(r), f(x + w), f(m + r),
               f(x + w), f(y + h - cr), f(x + w), f(y + h), f(x + w - cr), f(y + h), f(x + cr), f(y + h), f(x), f(y + h), f(x), f(y + h - cr),
               f(x), f(m + r), f(r), f(r), f(x), f(m - r), f(x), f(y + cr), f(x), f(y), f(x + cr), f(y)))


def zig_edge(x0, x1, y, h=5, n=None, up=True):
    """points of a torn zigzag edge from x0 to x1 at y (teeth h high)"""
    n = n or max(2, int(abs(x1 - x0) / 9))
    return [(x0 + (x1 - x0) * i / n, y - (h if (i % 2) == (1 if up else 0) else 0), 0) for i in range(n + 1)]


def pencil_l(p, L, w, body="#f2c230", lead="#3b3b40", eraser=True, wood=WOOD_L, ferrule=SILVER, cone=.15, end_col=None):
    """a pencil in the local frame: graphite tip at (0, 0), the end at (0, L)"""
    c = L * cone
    e = L - (L * .16 if eraser else 0)
    h = w / 2
    p.path(poly([(-h, c + 2), (h, c + 2), (0, 0)]), wood)
    p.path(poly([(-h / 3 - .2, c / 3), (h / 3 + .2, c / 3), (0, 0)]), lead, line=outline(lead), width=2)
    pts = [(h, e, 0), (-h, e, 0), (-h, c + 2, 0)]
    k = 3
    for i in range(k):
        xa, xb = -h + 2 * h * i / k, -h + 2 * h * (i + 1) / k
        pts += [((xa + xb) / 2, c - w * .2), (xb, c + 2, 0)]
    bd = smooth(pts, t=.9)
    p.path(bd, body, line=False)
    with p.clip(bd):
        p.rect(-h, c - 6, w / 3, e - c + 8, shade(body, .25), line=False)
        p.rect(h / 3, c - 6, w / 3 + 1, e - c + 8, shade(body, -.16), line=False)
    p.path(bd, "none", line=outline(body))
    if eraser:
        fe = e + L * .075
        p.rect(-h * 1.04, e, w * 1.08, fe - e, ferrule, width=2.4)
        p.stroke(" ".join("M%s,%sh%s" % (f(-h + 1.5), f(e + (fe - e) * t), f(w - 3)) for t in (.33, .66)), shade(ferrule, -.3), 1.6)
        p.path(rect_d(-h, fe, w, L - fe, (0, 0, h * .55, h * .55)), ERASER)
        p.rect(-h + 2, fe + 2, w * .22, L - fe - 6, shade(ERASER, .35), line=False, r=1)
    else:
        p.path(rect_d(-h, e - 4, w, 4), end_col or shade(body, -.1), width=2)


def ticks(p, x0, x1, y, step=4.0, lens=(12, 8, 5), col=BLACK, w=1.4, up=False):
    if step <= 0: return
    s = -1 if up else 1
    parts, i, x = [], 0, x0
    while x <= x1 + .01:
        L = lens[0] if i % 10 == 0 else lens[1] if i % 5 == 0 else lens[2]
        parts.append("M%s,%sv%s" % (f(x), f(y), f(s * L)))
        x += step; i += 1
    p.stroke(" ".join(parts), col, w)


def coin(p, cx, cy, r, metal=GOLD, thick=6, beads=True, ry=None, rim=True):
    """a coin, its face an ellipse (r, ry) and its edge showing thick px to the right"""
    ry = ry or r
    if thick:
        edge = oval_d(cx + thick, cy, r, ry)
        p.path(edge, shade(metal, -.25))
        with p.clip(edge):
            p.stroke(" ".join("M%s,%sh%s" % (f(cx + r - 2), f(cy - ry + k), f(thick + 6)) for k in range(4, int(2 * ry), 5)),
                     shade(metal, -.42), 1.2, .8)
    face = oval_d(cx, cy, r, ry)
    p.path(face, metal)
    if rim:
        p.oval(cx, cy, r * .86, ry * .86, "none", line=shade(metal, -.22), width=2.2)
    if beads:
        n = max(16, int(r * .9))
        pts = "".join("M%s,%sh0" % (f(cx + r * .93 * math.cos(2 * math.pi * i / n)), f(cy + ry * .93 * math.sin(2 * math.pi * i / n))) for i in range(n))
        p.stroke(pts, shade(metal, -.25), max(1.6, r * .045))
    with p.clip(face):
        p.path(oval_d(cx - r * .32, cy - ry * .38, r * .38, ry * .12, -40), shade(metal, .5), line=False, opacity=.55)
    return face


def chain(p, pts, col=IRON, link=7.0, w=2.2):
    """oval links along a polyline, alternately face-on and edge-on"""
    parts_a, parts_b = [], []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(L / link))
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        for i in range(n):
            t = (i + .5) / n
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            if i % 2 == 0: parts_a.append(oval_d(x, y, L / n * .62, link * .32, ang))
            else: parts_b.append("M%s,%s L%s,%s" % (f(x - (x1 - x0) / n * .55), f(y - (y1 - y0) / n * .55), f(x + (x1 - x0) / n * .55), f(y + (y1 - y0) / n * .55)))
    if parts_b:
        p.stroke(" ".join(parts_b), outline(col), w + 2.4)
        p.stroke(" ".join(parts_b), col, w)
    p.path(" ".join(parts_a), "none", line=outline(col), width=w + 2.4)
    p.path(" ".join(parts_a), "none", line=col, width=w)


def screw(p, x, y, r=3.5, col=STEEL, ang=30):
    p.circle(x, y, r, col, width=1.6)
    a = math.radians(ang)
    p.stroke("M%s,%s L%s,%s" % (f(x - r * .7 * math.cos(a)), f(y - r * .7 * math.sin(a)), f(x + r * .7 * math.cos(a)), f(y + r * .7 * math.sin(a))),
             shade(col, -.5), 1.4)


def card(p, x, y, w, h, fill, r=10, edge=4):
    """a plastic card: its thickness showing below/right, a light sheen band"""
    if edge:
        p.path(rect_d(x + edge * .6, y + edge, w, h, r), shade(fill, -.35))
    d = p.rect(x, y, w, h, fill, r=r)
    p.sheen(d, x + w * .55, x + w * .72, WHITE, .14, slant=-30)
    return d


def chip(p, x, y, w=30, h=24):
    g = "#e3be5c"
    d = p.rect(x, y, w, h, g, r=4, width=2)
    ln = shade(g, -.38)
    p.stroke("M%s,%sh%s M%s,%sh%s M%s,%sv%s M%s,%sv%s M%s,%sv%s" % (
        f(x), f(y + h / 3), f(w), f(x), f(y + 2 * h / 3), f(w), f(x + w / 3), f(y), f(h / 3), f(x + w / 3), f(y + 2 * h / 3), f(h / 3),
        f(x + 2 * w / 3), f(y + h / 3), f(h / 3)), ln, 1.5)
    return d
