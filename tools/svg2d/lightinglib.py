"""lightinglib.py -- shared parts for 2D pictures of lights and street furniture (core.py's look).

LIGHT (flat translucent shapes only -- no gradients, no blur):
  glow(p, cx, cy, r, col, n=3, op=.14, ry=None)  a soft halo: n nested translucent ovals, the inner ones brighter
  light_cone(p, a, b, c, d, col, n=3, op=.13)    a beam: the quad a-b (the lamp's mouth) to c-d (far end) and n-1
                                                 narrower copies inside it, each a layer of the same translucent colour
  flame(p, cx, base, w, h, lean=0)               a candle flame: an orange-gold teardrop, a pale core, a blue foot
  fire(p, cx, base, w, h, seed=0)                a torch's blaze: several licking tongues in red, orange and yellow
  candle(p, cx, top, bot, r, wax=WAX, lit=True, drips=(), wick=6)   a wax candle: body, melted pool, drips, wick, flame
WOOD / METAL / STONE PARTS:
  cyl(p, cx, y0, y1, r, fill, top=None, tilt=.3)  an upright cylinder (lathe body + its top ellipse), returns body path
  turned(p, prof, fill, cx=128)                   a lathe-turned solid (kitchenlib.vessel closed): stems, bases, finials
  post(p, x, y0, y1, w, fill, w1=None)            a vertical rod with a light line (householdlib.rod)
  ceiling(p, cx, y=6, w=44, col=PLASTER)          the ceiling stub a hanging lamp hangs from (a rose on a ceiling strip)
  chain_v(p, x, y0, y1, col)                      a short vertical chain (officelib.chain)
  stripes(p, d, box, cols, w, ang=45)             diagonal stripes clipped to d (hazard bands, a striped boom)
  lattice(p, L, R, col, w)                        X-braced lattice between two polylines (a pylon's faces)
  wire(p, a, b, sag, col, w)                      a sagging cable between two points
  panes(p, x0, y0, x1, y1, nx, ny, col, bar, bw)  a window grid: glass cells and glazing bars
PALETTE: WAX, FLAME*, GLOW, LITGLASS, BRASS, IRON, STEEL, GLASS, CLAY, STONE, PLASTER, POST_RED, POST_GREEN, ...
"""
import math, random
from core import GROUND, shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE
from kitchenlib import lathe_d, vessel, band_d, capsule_d, _ell, TILT, flat_ellipse
from householdlib import rod, eo, seg, hatch, dashed
from officelib import chain

WAX = "#f2e8cf"
FLAME_OUT, FLAME_MID, FLAME_CORE, FLAME_FOOT = "#f08a24", "#f7c13e", "#fff3b8", "#5b86d6"
GLOW = "#ffd45c"
LITGLASS = "#fcebb0"
BRASS, BRASS_D = "#d4a845", "#a87c2a"
IRON = "#3d4147"
STEEL, STEEL_D = "#c3cad1", "#8d969f"
GLASS = "#d3e8ee"
CLAY = "#c46a3d"
STONE = "#aaa69c"
PLASTER = "#e8e1d3"
POST_RED = "#c8241f"
POST_GREEN = "#2f5a43"
WOOD, WOOD_D, WOOD_L = "#bd8550", "#8c5a2e", "#dcae7c"
WHITE = "#ffffff"
BLACK = "#33363b"


def glow(p, cx, cy, r, col=GLOW, n=3, op=.14, ry=None):
    ry = ry or r
    for i in range(n):
        k = 1 - .55 * i / max(1, n - 1) if n > 1 else 1
        p.oval(cx, cy, r * k, ry * k, col, line=False, opacity=op)


def light_cone(p, a, b, c, d, col="#fff2c2", n=3, op=.13):
    """the beam from the mouth a-b to the far edge c-d (c on a's side), n nested layers"""
    mx, my = (c[0] + d[0]) / 2, (c[1] + d[1]) / 2
    ax, ay = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    for i in range(n):
        k = 1 - .5 * i / max(1, n - 1) if n > 1 else 1
        cc = (mx + (c[0] - mx) * k, my + (c[1] - my) * k)
        dd = (mx + (d[0] - mx) * k, my + (d[1] - my) * k)
        aa = (ax + (a[0] - ax) * (.5 + .5 * k), ay + (a[1] - ay) * (.5 + .5 * k))
        bb = (ax + (b[0] - ax) * (.5 + .5 * k), ay + (b[1] - ay) * (.5 + .5 * k))
        p.poly([aa, bb, dd, cc], col, line=False, opacity=op)


def _drop(cx, base, w, h, lean):
    """a teardrop flame outline as two cubics: the tip (leaning by lean), round at the foot"""
    tx, ty = cx + lean, base - h
    return "M%s,%s C%s,%s %s,%s %s,%s C%s,%s %s,%s %s,%s Z" % tuple(f(v) for v in (
        tx, ty, tx + w * .12, ty + h * .32, cx + w * .66, base - h * .32, cx, base,
        cx - w * .66, base - h * .32, tx - w * .12, ty + h * .32, tx, ty))


def flame(p, cx, base, w, h, lean=0.0, line=True):
    """a candle flame standing on (cx, base)"""
    p.path(_drop(cx, base, w, h, lean), FLAME_MID, line=outline(FLAME_OUT) if line else False, width=1.6)
    p.path(_drop(cx, base - h * .02, w * .52, h * .62, lean * .6), FLAME_CORE, line=False)
    if h > 26: p.oval(cx, base - h * .07, w * .14, h * .06, FLAME_FOOT, line=False, opacity=.55)


def fire(p, cx, base, w, h, seed=0, lean=0.0):
    """a blaze of licking tongues, base line at y=base, centred on cx"""
    R = random.Random(seed)
    for col, s, ln in (("#d8452b", 1.0, True), ("#f08a24", .76, False), ("#f7c846", .52, False), ("#fff1a8", .28, False)):
        ww, hh = w * s, h * s
        pts = [(cx - ww / 2, base, 0)]
        n = 5
        for i in range(n):
            t = (i + .5) / n
            x = cx - ww / 2 + ww * t
            tip = hh * (1 - abs(t - .5) * 1.1) * R.uniform(.75, 1.05)
            if i == n // 2: tip = hh
            pts.append((x - ww * .06, base - tip * .55))
            pts.append((x + lean * tip / h, base - tip, 0))
        pts.append((cx + ww / 2, base - hh * .1))
        pts.append((cx + ww * .3, base + hh * .06))
        pts.append((cx - ww * .3, base + hh * .06))
        p.shape(pts, col, line=outline(col) if ln else False, width=2)


def candle(p, cx, top, bot, r, wax=WAX, lit=True, drips=(), wick=6, flame_h=None, tilt=TILT, lite=None):
    """lite (default for thin candles, r < 9): a plain body with one light line -- a much shorter SVG"""
    ry = r * tilt
    if lite or (lite is None and r < 9):
        p.path(rect_d(cx - r, top, 2 * r, bot - top, (0, 0, r * .6, r * .6)), wax, width=2)
        if r >= 7: p.stroke(seg(cx - r * .45, top + 3, cx - r * .45, bot - 3), WHITE, max(1.2, r * .3), .8)
        p.oval(cx, top, r, ry, shade(wax, -.08), width=1.6)
        for dx, L in drips:
            p.stroke(seg(cx + dx * r, top + ry, cx + dx * r, top + ry + L), shade(wax, .08), max(2.4, r * .35))
        p.stroke(seg(cx, top, cx + 1, top - wick), "#2b2523", 2)
        if lit:
            h = flame_h or r * 2.4
            flame(p, cx + 1, top - wick * .5, max(8, h * .4), h)
        return
    prof = [(top, r), (bot, r)]
    vessel(p, prof, wax, cx=cx, tilt=tilt, open_=False, side=-.12, light=.5)
    pool = oval_d(cx, top, r, ry)
    p.path(pool, shade(wax, -.06))
    p.oval(cx, top + ry * .15, r * .72, ry * .6, shade(wax, -.14), line=False)
    for dx, L in drips:                                  # a drip runs over the rim and down the front
        x = cx + dx * r
        yy = top + ry * math.sqrt(max(0, 1 - dx * dx)) - 1
        w = max(3.5, r * .22)
        side = [(x - w, yy - 1, 0), (x - w * .9, yy + L * .6), (x - w * .5, yy + L), (x, yy + L + w * .6), (x + w * .5, yy + L),
                (x + w * .9, yy + L * .55), (x + w, yy - 1, 0)]
        p.path(smooth(side + [(x, yy - ry * .3, 0)], t=1), shade(wax, .08), line=False)
        p.stroke(smooth(side, closed=False), outline(wax), 2)
        p.stroke(seg(x - w * .3, yy + 2, x - w * .3, yy + L * .8), WHITE, 1.4, .7)
    p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx), f(top), f(cx + 1), f(top - wick * .6), f(cx + 2), f(top - wick)), "#2b2523", 2.4)
    if lit:
        h = flame_h or r * 2.4
        flame(p, cx + 1.5, top - wick * .5, max(9, h * .4), h)


def cyl(p, cx, y0, y1, r, fill, top=None, tilt=TILT, line=True, side=-.2, sheen=(-.7, -.5)):
    d = vessel(p, [(y0, r), (y1, r)], fill, cx=cx, tilt=tilt, open_=False, side=side, sheen=sheen, line=line)["d"]
    p.oval(cx, y0, r, r * tilt, top or shade(fill, .15), line=line)
    return d


def turned(p, prof, fill, cx=128, tilt=TILT, side=-.2, line=True, top=None):
    """a lathe-turned solid along prof [(y, r), ...] (top to bottom); top: a colour for its top face ellipse"""
    d = vessel(p, prof, fill, cx=cx, tilt=tilt, open_=False, side=side, line=line)["d"]
    if top:
        y, r = prof[0]
        p.oval(cx, y, r, r * tilt, top, line=line)
    return d


def post(p, x, y0, y1, w, fill, w1=None, line=True):
    return rod(p, (x, y0), (x, y1), w, fill, w1=w1, line=line)


def ceiling(p, cx, y=11, w=46, col=PLASTER):
    """the ceiling a hanging lamp hangs from: a ceiling strip and a round rose on it"""
    p.rect(cx - w, y - 3, w * 2, 7, col, r=3)
    p.path(smooth([(cx - w * .4, y + 3, 0), (cx + w * .4, y + 3, 0), (cx + w * .3, y + 9), (cx, y + 11), (cx - w * .3, y + 9)]), shade(col, -.08))
    return y + 10


def cup(p, cx, y, r, fill=BRASS, h=10):
    """a small candle socket on a drip pan (a light version for many-armed lamps): pan oval, socket"""
    p.oval(cx, y + h * .6 + 2, r * 1.8, r * .55, shade(fill, -.2), width=2)
    p.oval(cx, y + h * .6, r * 1.8, r * .55, fill, width=2)
    p.path(rect_d(cx - r, y - h * .4, 2 * r, h, (0, 0, r * .5, r * .5)), fill, width=2)


def chain_v(p, x, y0, y1, col=BRASS_D, link=7.0, w=2.2):
    chain(p, [(x, y0), (x, y1)], col, link, w)


def stripes(p, d, box, cols, w=16, ang=45):
    """diagonal stripes of the colours in cols (cycled) across box (x0, y0, x1, y1), clipped to d"""
    x0, y0, x1, y1 = box
    H = y1 - y0
    k = math.tan(math.radians(ang)) and H / math.tan(math.radians(ang))
    with p.clip(d):
        i, x = 0, x0 - abs(k) - w
        while x < x1 + abs(k):
            col = cols[i % len(cols)]
            if col: p.poly([(x, y1), (x + w, y1), (x + w + k, y0), (x + k, y0)], col, line=False)
            x += w; i += 1


def wire(p, a, b, sag, col="#2e2f33", w=1.6, opacity=1.0):
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag * 2
    return p.stroke("M%s,%s Q%s,%s %s,%s" % (f(a[0]), f(a[1]), f(mx), f(my), f(b[0]), f(b[1])), col, w, opacity)


def lattice(p, L, R, col, w=2.4, bands=None):
    """X-braced lattice between the polylines L and R (equal length, top to bottom): rungs at each point, a cross in
    each bay"""
    parts = []
    for i in range(len(L)):
        parts.append(seg(*L[i], *R[i]))
        if i + 1 < len(L):
            parts.append(seg(*L[i], *R[i + 1])); parts.append(seg(*R[i], *L[i + 1]))
    d = " ".join(parts)
    p.stroke(d, outline(col), w + 2)
    p.stroke(d, col, w)


def panes(p, x0, y0, x1, y1, nx, ny, col=GLASS, bar=None, bw=3.0, glint=True, line=True):
    """a window grid: the glass (one rect), glazing bars between nx by ny cells, a glint on the top-left cell"""
    p.rect(x0, y0, x1 - x0, y1 - y0, col, line=line)
    bar = bar or shade(col, -.5)
    parts = []
    for i in range(1, nx): x = x0 + (x1 - x0) * i / nx; parts.append(seg(x, y0, x, y1))
    for j in range(1, ny): y = y0 + (y1 - y0) * j / ny; parts.append(seg(x0, y, x1, y))
    if parts: p.stroke(" ".join(parts), bar, bw)
    if glint:
        cw, ch = (x1 - x0) / nx, (y1 - y0) / ny
        p.stroke(seg(x0 + cw * .25, y0 + ch * .55, x0 + cw * .55, y0 + ch * .2), WHITE, 2, .75)


def pictogram_bus(p, cx, cy, s, col=WHITE):
    """a generic bus pictogram (side view) -- no letters"""
    w, h = 44 * s, 26 * s
    x, y = cx - w / 2, cy - h / 2
    p.rect(x, y, w, h, col, r=5 * s, line=False)
    for i in range(3):
        p.rect(x + 5 * s + i * 11 * s, y + 4 * s, 8 * s, 8 * s, shade(col, -.75), r=1.5 * s, line=False)
    p.rect(x + w - 8 * s, y + 4 * s, 5 * s, 13 * s, shade(col, -.75), r=1.5 * s, line=False)
    for wx in (x + 10 * s, x + w - 11 * s):
        p.circle(wx, y + h, 5 * s, col, line=shade(col, -.75), width=2.4 * s)
