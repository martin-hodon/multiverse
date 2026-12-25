"""shoplib.py -- shared parts for 2D pictures of SHOP FIXTURES (objects/shop/...) in core.py's look, for the supermarket
game. Fixtures are drawn FRONT view standing on FLOOR (y = 240) and keep an EXACT GEOMETRY the game draws goods and
people onto (see the shop brief): shelf / chiller boards' top surfaces at BOARDS = (100, 160, 220), x 22..234; the
chest freezer's rim at y 172..178 (goods bottoms at 178); produce lips at y 150 / 214; service counters' top at y 150
with x 70..186, y < 150 left transparent for the person behind.

  A(id_, title, three_d, word, note)        @asset for objects/shop/<id_>
  floor_shadow(p, x0, x1, h)                the soft shadow on the floor under a fixture
  board(p, x0, x1, y, col, strip)           a shelf board: its top surface at y, a 6 px front edge (y..y+6) with a pale
                                            price strip in its lower part; outline 2 px, so nothing reaches above y - 1
                                            or below y + 7
  post(p, x0, x1, y0, y1, col, slots)       an upright (with a row of slots when slots)
  header(p, x0, x1, y0, y1, col, panel)     a header strip with a blank lighter panel in the middle (panel = (w, h))
  grille(p, x0, x1, y0, y1, col)            a vent grille of horizontal slats (chiller kick plates, machines)
  castor(p, x, y, r, col)                   a small wheel on a fork, y = its ground contact
  mesh(p, d, x0, y0, x1, y1, step, col, w)  a wire grid clipped to d
  carton(p, x, y, w, h, col, tape)          a cardboard box front with a tape strip; returns its path
  counter(p, body, top, goods, back, x0, x1, win, glass)
                                            a SERVICE COUNTER front: worktop slab y 150..160 (TOP = 150), body panel
                                            y 160..226 with a glass window (win = (x0, y0, x1, y1), default 18..238 x
                                            165..224) showing goods (goods(p) draws them, clipped to the window), plinth
                                            y 226..240; returns the window path
  guard(p, x0, x1, y)                       a sneeze guard: only a thin steel line on two thin posts + a pale glint
  canopy(p, x0, x1, y0, y1, col, stripe)    a scalloped awning band (signs over counters stay at y < 60)
  glints(p, d, x0, y0, x1, y1, n)           diagonal pale glass glints clipped to d
"""
import math
from core import asset, shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE

FLOOR = 240
BOARDS = (100, 160, 220)
TOP = 150                 # service counters' top surface
TEAL, MINT, TEAL_D = "#1f6f6b", "#9fe3c9", "#16514e"
STEEL, STEEL_D, CHROME = "#c3cad1", "#8f99a3", "#dde3e8"
WHITE, OFFWHITE, PALE = "#ffffff", "#eef1f2", "#f6f3e4"
GLASS, GLASS_D = "#d6eaf1", "#a9cfdc"
COOL = "#cfe6f2"
WOOD, WOOD_D, WOOD_L = "#c48a52", "#8c5a2e", "#e2b98a"
CARD, CARD_D = "#c99a5e", "#a97a44"
BLACK, DARK = "#33363b", "#4a4f57"
RED, YELLOW, BLUE, GREEN, ORANGE, PINK, PURPLE = "#d6413a", "#f2c230", "#3f6fc0", "#3f9a52", "#ef8a2c", "#e86aa0", "#7b4fa8"
PEG = "#c9c0ad"

S = "objects/shop/"


def A(id_, title, three_d="-", word="-", note=""):
    meta = {}
    if three_d != "-": meta["three_d"] = three_d
    if word != "-": meta["word"] = word
    if note: meta["note"] = note
    return asset(S + id_, title, **meta)


def floor_shadow(p, x0, x1, h=6, op=.18):
    p.shadow((x0 + x1) / 2, x1 - x0, y=FLOOR, h=h, opacity=op)


def board(p, x0, x1, y, col=STEEL, strip=PALE):
    d = p.rect(x0, y, x1 - x0, 6, col, width=2)
    p.rect(x0 + 1, y + 2.6, x1 - x0 - 2, 2.6, strip, line=False)
    p.stroke("M%s,%sH%s" % (f(x0 + 1), f(y + 1.2), f(x1 - 1)), shade(col, .45), 1.2)
    return d


def post(p, x0, x1, y0, y1, col=STEEL, slots=True):
    d = p.rect(x0, y0, x1 - x0, y1 - y0, col)
    p.sheen(d, x0 + 2, x0 + 4, WHITE, .5)
    if slots:
        cx = (x0 + x1) / 2 + 1
        p.stroke(" ".join("M%s,%sv4" % (f(cx), f(y)) for y in range(int(y0) + 10, int(y1) - 6, 9)), outline(col), 1.6)
    return d


def header(p, x0, x1, y0, y1, col=TEAL, panel=(52, 20), pcol=None):
    d = p.rect(x0, y0, x1 - x0, y1 - y0, col, r=3)
    p.rect(x0 + 3, y0 + 3, x1 - x0 - 6, 2.4, shade(col, .35), line=False, opacity=.8)
    if panel:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        w, h = panel
        p.rect(cx - w / 2, cy - h / 2, w, h, pcol or shade(col, .82), r=4, width=2)
    return d


def grille(p, x0, x1, y0, y1, col=DARK, n=None):
    d = p.rect(x0, y0, x1 - x0, y1 - y0, col, width=2)
    n = n or max(1, int((y1 - y0) / 4.5))
    gap = (y1 - y0) / (n + 1)
    p.stroke(" ".join("M%s,%sH%s" % (f(x0 + 5), f(y0 + gap * (i + 1)), f(x1 - 5)) for i in range(n)), shade(col, -.45), 1.8)
    return d


def castor(p, x, y, r=7, col=BLACK, fork=STEEL):
    p.rect(x - r * .55, y - 2 * r - 5, r * 1.1, r + 4, fork, width=2)
    p.circle(x, y - r, r, col)
    p.circle(x, y - r, r * .38, fork, line=False)


def mesh(p, d, x0, y0, x1, y1, step=10, col=STEEL_D, w=1.6, diag=False):
    parts = []
    if diag:
        k = y1 - y0
        x = x0 - k
        while x < x1:
            parts.append("M%s,%sL%s,%s M%s,%sL%s,%s" % (f(x), f(y0), f(x + k), f(y1), f(x + k), f(y0), f(x), f(y1)))
            x += step
    else:
        x = x0 + step
        while x < x1: parts.append("M%s,%sV%s" % (f(x), f(y0), f(y1))); x += step
        y = y0 + step
        while y < y1: parts.append("M%s,%sH%s" % (f(x0), f(y), f(x1))); y += step
    with p.clip(d):
        p.stroke(" ".join(parts), col, w)


def carton(p, x, y, w, h, col=CARD, tape="#e3c690", flap=True):
    d = p.rect(x, y, w, h, col, width=2.4)
    with p.clip(d):
        p.rect(x + w - w * .16, y, w * .16, h, shade(col, -.12), line=False)
        if flap: p.stroke("M%s,%sH%s" % (f(x), f(y + h * .18), f(x + w)), shade(col, -.25), 1.6)
        if tape: p.rect(x + w * .38, y - 2, w * .16, h * .4, tape, line=False, opacity=.9)
    p.path(d, "none", line=outline(col), width=2.4)
    return d


def glints(p, d, x0, y0, x1, y1, n=3, col=WHITE, op=.55, w=5):
    with p.clip(d):
        h = y1 - y0
        parts = []
        for i in range(n):
            x = x0 + (x1 - x0) * (i + .5) / n
            parts.append("M%s,%sL%s,%s" % (f(x), f(y1), f(x + h * .45), f(y0)))
        p.stroke(" ".join(parts), col, w, op)
        p.stroke(" ".join("M%s,%sL%s,%s" % (f(x0 + (x1 - x0) * (i + .5) / n + 10), f(y1), f(x0 + (x1 - x0) * (i + .5) / n + 10 + h * .3), f(y1 - h * .65)) for i in range(n)), col, w * .4, op)


def counter(p, body=STEEL, top=None, goods=None, back=PALE, x0=8, x1=248, win=(18, 165, 238, 224), glass=True,
            plinth=None, band=None):
    """a service counter front (see the module docstring); returns the window path (or None)"""
    top = top or shade(body, .3)
    p.rect(x0 + 4, 226, x1 - x0 - 8, 14, plinth or shade(body, -.45), width=2.4)
    bd = p.rect(x0, 158, x1 - x0, 68, body)
    if band:
        with p.clip(bd): p.rect(x0, 158, x1 - x0, 7, band, line=False)
        p.path(bd, "none", line=outline(body))
    wd = None
    if win:
        wx0, wy0, wx1, wy1 = win
        wd = p.rect(wx0, wy0, wx1 - wx0, wy1 - wy0, back, r=3)
        if goods:
            with p.clip(wd): goods(p)
        if glass: glints(p, wd, wx0, wy0, wx1, wy1, n=4, op=.45)
        p.path(wd, "none", line=outline(body), width=3)
    p.rect(x0 - 2, TOP, x1 - x0 + 4, 9, top, r=2)
    p.stroke("M%s,%sH%s" % (f(x0 + 2), f(TOP + 2.4), f(x1 - 2)), shade(top, .5), 1.6)
    return wd


def guard(p, x0=14, x1=242, y=108, col=STEEL_D):
    """a sneeze guard: thin posts at the ends (outside the person's area) and one thin top rail + a glint"""
    p.stroke("M%s,%sV%s M%s,%sV%s" % (f(x0), f(y), f(TOP), f(x1), f(y), f(TOP)), col, 2.4)
    p.stroke("M%s,%sH%s" % (f(x0), f(y), f(x1)), col, 2.4)
    p.stroke("M%s,%sL%s,%s M%s,%sL%s,%s" % (f(x0 + 10), f(TOP - 6), f(x0 + 26), f(y + 8), f(x1 - 30), f(TOP - 6), f(x1 - 16), f(y + 8)),
             WHITE, 2.2, .8)


def canopy(p, x0, x1, y0, y1, col=TEAL, stripe=WHITE, n=8, scallop=True):
    """an awning band y0..y1 with alternate stripes and a scalloped lower edge"""
    w = (x1 - x0) / n
    r = w / 2
    pts = [(x0, y0, 0), (x1, y0, 0)]
    d = "M%s,%s H%s V%s" % (f(x0), f(y0), f(x1), f(y1))
    for i in range(n):
        xa = x1 - i * w
        d += " A%s,%s 0 0 1 %s,%s" % (f(r), f(r * .6), f(xa - w), f(y1)) if scallop else " H%s" % f(xa - w)
    d += " Z"
    p.path(d, col)
    with p.clip(d):
        for i in range(1, n, 2):
            p.rect(x0 + i * w, y0, w, y1 - y0 + r, stripe, line=False)
    p.path(d, "none", line=outline(col))
    return d
