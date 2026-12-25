"""vehiclelib.py -- parts for vehicles drawn in SIDE VIEW FACING RIGHT (core.py's look): wheels of every era (tyre +
hubcap / alloy / steel disc / wooden artillery / wire / bicycle), tracks, bodies from a side profile with wheel arches,
glass with a glint, window rows, door lines, lamps, bumpers, mudguards, tubes, a draught horse. Road batch first;
rail / water / air batches may ADD functions here (never change existing ones' output).

  body(p, pts, col)                   a closed profile (corners as (x, y, 0)); returns its path d for clipping
  arch(cx, cy, R)                     points for a wheel arch cut into a profile's bottom (front -> back order)
  wheel(p, cx, cy, r, kind=...)       'hub' | 'alloy' | 'steel' | 'wood' | 'wire' | 'tractor' | 'spade' | 'roller'
  bike_wheel(p, cx, cy, r, ...)       thin tyre, rim, spokes
  track(p, x0, x1, ytop, ybot, ...)   a crawler track with road wheels, sprocket and idler
  glass(p, pts) / window_row(...)     glazing with a light glint
  door(p, pts, col) / handle(...)     panel lines in the body's own dark
  lamp(p, ...), bumper(p, ...), mudguard(p, ...), tube(p, ...), rect(p, ...), horse(p, ...)
"""
import math
from core import GROUND, shade, outline, mix, smooth, poly, f, limb_d

TYRE, RIM, CHROME = "#2f2e33", "#c9ced4", "#dfe3e8"
GLASS, LAMP, TAIL, AMBER = "#b8d3e0", "#fff2bf", "#d6382c", "#f0a531"
RUBBER, STEEL, IRON = "#3a3a3f", "#8d949c", "#4a4d52"
WOOD, BRASS = "#a8743e", "#d6a73c"


# ---- path helpers --------------------------------------------------------------------------------------------------
def vsmooth(pts, t=1.0, closed=True):
    """core.smooth(), but a segment between two corner points is written as a straight L (the same shape, a shorter
    file)"""
    P = [(q[0], q[1]) for q in pts]
    sharp = [len(q) > 2 and q[2] == 0 for q in pts]
    n = len(P)
    if n < 2: return ""
    out = ["M%s,%s" % (f(P[0][0]), f(P[0][1]))]
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        if sharp[i] and sharp[j] or t == 0:
            out.append("L%s,%s" % (f(P[j][0]), f(P[j][1]))); continue
        p0, p1, p2, p3 = (P[(i - 1) % n] if closed or i > 0 else P[i], P[i], P[j], P[(i + 2) % n] if closed or i + 2 < n else P[j])
        k1 = 0 if sharp[i] else t / 6
        k2 = 0 if sharp[j] else t / 6
        c1 = (p1[0] + (p2[0] - p0[0]) * k1, p1[1] + (p2[1] - p0[1]) * k1)
        c2 = (p2[0] - (p3[0] - p1[0]) * k2, p2[1] - (p3[1] - p1[1]) * k2)
        out.append("C%s,%s %s,%s %s,%s" % tuple(f(v) for v in (*c1, *c2, *p2)))
    if closed: out.append("Z")
    return " ".join(out)


def circles_d(centres, r):
    """many circles of one radius as one path (holes, nuts, rivets)"""
    return "".join("M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0 " % (f(x - r), f(y), f(r), f(r), f(2 * r), f(r), f(r), f(-2 * r))
                   for x, y in centres)


# ---- plain shapes ---------------------------------------------------------------------------------------------------
def rrect_d(x, y, w, h, r=0):
    r = max(0, min(r, w / 2, h / 2))
    if r == 0: return "M%s,%s h%s v%s h%s Z" % (f(x), f(y), f(w), f(h), f(-w))
    return ("M%s,%s H%s A%s,%s 0 0 1 %s,%s V%s A%s,%s 0 0 1 %s,%s H%s A%s,%s 0 0 1 %s,%s V%s A%s,%s 0 0 1 %s,%s Z"
            % (f(x + r), f(y), f(x + w - r), f(r), f(r), f(x + w), f(y + r), f(y + h - r), f(r), f(r), f(x + w - r), f(y + h),
               f(x + r), f(r), f(r), f(x), f(y + h - r), f(y + r), f(r), f(r), f(x + r), f(y)))


def ellipse(p, cx, cy, rx, ry, col, line=True, width=3.0, opacity=1.0):
    """an axis-aligned ellipse as one small element"""
    p.raw('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s/>' % (f(cx), f(cy), f(rx), f(ry), p._attrs(col, line, width, opacity)))


def ellipses_d(centres, rx, ry):
    return "".join("M%s,%s a%s,%s 0 1 0 %s,0 a%s,%s 0 1 0 %s,0 " % (f(x - rx), f(y), f(rx), f(ry), f(2 * rx), f(rx), f(ry), f(-2 * rx))
                   for x, y in centres)


def rect(p, x, y, w, h, col, r=0, line=True, width=3.0, opacity=1.0):
    return p.path(rrect_d(x, y, w, h, r), col, line, width, opacity)


def polygon(p, pts, col, line=True, width=3.0):
    return p.path(poly(pts), col, line, width)


def body(p, pts, col, t=.6, line=True, width=3.0):
    """a body panel from its side profile: smooth through points, (x, y, 0) a crisp corner"""
    return p.path(vsmooth(pts, t=t), col, line, width)


def arch(cx, cy, R, n=7):
    """the points of a wheel arch (centre cx, cy, radius R) for a profile whose bottom runs front -> back (right to
    left): starts at the front foot (cx + R, cy) as a corner, goes over the top, ends at the rear foot as a corner"""
    pts = [(cx + R, cy, 0)]
    for i in range(1, n):
        a = math.pi * i / n
        pts.append((cx + R * math.cos(a), cy - R * math.sin(a)))
    pts.append((cx - R, cy, 0))
    return pts


def tube(p, a, b, w, col, line=True, width=2.0):
    """a frame tube / rod / pole from a to b"""
    return p.limb(a, b, w, w, col, line=line, width=width)


def line(p, pts, col, w=2.0, opacity=1.0):
    return p.stroke(poly(pts, closed=False), col, w, opacity)


# ---- wheels -------------------------------------------------------------------------------------------------------------
def _ring(n, r, cx, cy, a0=0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * i / n), cy + r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def wheel(p, cx, cy, r, kind="hub", tyre=TYRE, rim=RIM, rim_r=None, spokes=None, white=False, tread=0, a0=0.0):
    """a road wheel seen side-on. kind:
      hub     tyre + pressed hubcap (1950s-modern ordinary car)       alloy  tyre + five-slot alloy (modern car)
      steel   tyre + steel disc with holes and nuts (lorry, bus)      wood   wooden artillery spokes, thin tyre (1900s-30s)
      wire    thin wire spokes, thin tyre (vintage sports, carts)     tractor  lugged tractor tyre on a disc rim
      spade   iron wheel with spade lugs (old tractor)                roller   a plain steel drum end (steamroller)
    white: a whitewall band (1950s). tread: tread notches round the tyre (off-road)."""
    if kind == "tractor":
        n = spokes or 18
        d = ""
        for i in range(n):   # chevron lugs standing proud of the carcass
            a = a0 + 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            d += poly([(cx + (r - 6) * c - 5 * s, cy + (r - 6) * s + 5 * c), (cx + (r + 4) * c - 4 * s, cy + (r + 4) * s + 4 * c),
                       (cx + (r + 4) * c + 4 * s, cy + (r + 4) * s - 4 * c), (cx + (r - 6) * c + 5 * s, cy + (r - 6) * s - 5 * c)]) + " "
        p.path(d, tyre, width=2)
        p.circle(cx, cy, r, tyre)
        p.circle(cx, cy, r * .62, shade(tyre, .12), line=False)
        p.circle(cx, cy, r * .55, rim)
        p.circle(cx, cy, r * .2, shade(rim, -.2), width=2)
        p.path(circles_d(_ring(8, r * .38, cx, cy, a0), r * .05 + 1), shade(rim, -.45), line=False)
        return
    if kind == "spade":
        n = spokes or 14
        d = ""
        for i in range(n):
            a = a0 + 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            d += poly([(cx + (r - 2) * c - 4 * s, cy + (r - 2) * s + 4 * c), (cx + (r + 8) * c - 1 * s, cy + (r + 8) * s + 1 * c),
                       (cx + (r + 8) * c + 1 * s, cy + (r + 8) * s - 1 * c), (cx + (r - 2) * c + 4 * s, cy + (r - 2) * s - 4 * c)]) + " "
        p.path(d, IRON, width=2)
        p.circle(cx, cy, r, rim)
        p.circle(cx, cy, r - 6, shade(rim, .25), line=False)
        p.path("".join(limb_d((cx, cy), (cx + (r - 6) * math.cos(a0 + math.pi * i / 4), cy + (r - 6) * math.sin(a0 + math.pi * i / 4)), 7, 5) + " "
                       for i in range(8)), rim, width=2)
        p.circle(cx, cy, r * .2, shade(rim, -.15), width=2)
        return
    if kind == "roller":
        p.circle(cx, cy, r, IRON)
        p.circle(cx, cy, r * .86, rim, width=2)
        p.circle(cx, cy, r * .3, shade(rim, -.2), width=2)
        p.circle(cx, cy, r * .1, IRON, line=False)
        p.path(circles_d(_ring(6, r * .6, cx, cy, a0), 2.2), shade(rim, -.45), line=False)
        return
    thin = kind in ("wood", "wire")
    p.circle(cx, cy, r, tyre)
    if tread:
        p.path(circles_d(_ring(tread, r - 3, cx, cy, a0), 2.2), shade(tyre, .25), line=False)
    rr = r * (rim_r or (.82 if thin else .62))
    if white:
        p.circle(cx, cy, rr + (r - rr) * .55, "#f4f2ec", line=False)
    if kind == "wood":
        p.circle(cx, cy, rr, shade(rim, -.2), width=2)
        p.circle(cx, cy, rr - 3, "none", line=shade(rim, .15), width=1.5)
        n = spokes or 12
        p.path("".join(limb_d((cx, cy), (cx + (rr - 2) * math.cos(a0 + 2 * math.pi * i / n), cy + (rr - 2) * math.sin(a0 + 2 * math.pi * i / n)),
                              max(3, r * .13), max(2, r * .08)) + " " for i in range(n)), rim, width=1.5)
        p.circle(cx, cy, r * .2, shade(rim, -.15), width=2)
        p.circle(cx, cy, r * .08, BRASS, line=False)
    elif kind == "wire":
        p.circle(cx, cy, rr, "none", line=rim, width=3)
        n = spokes or 24
        d = ""
        for i in range(n):
            a = a0 + 2 * math.pi * i / n
            hx, hy = cx + r * .14 * math.cos(a + 1.1), cy + r * .14 * math.sin(a + 1.1)
            d += "M%s,%s L%s,%s " % (f(hx), f(hy), f(cx + rr * math.cos(a)), f(cy + rr * math.sin(a)))
        p.stroke(d, shade(rim, -.15), 1.2)
        p.circle(cx, cy, r * .17, rim, width=2)
        p.circle(cx, cy, r * .07, shade(rim, -.4), line=False)
    elif kind == "alloy":
        p.circle(cx, cy, rr, rim)
        n = spokes or 5
        from core import leaf_d
        d = ""
        hw = math.pi / n * .55                                # the slots between the spokes: wedges, wide at the rim
        for i in range(n):
            a = a0 + 2 * math.pi * (i + .5) / n
            pol = lambda rad, da: (cx + rad * math.cos(a + da), cy + rad * math.sin(a + da))
            d += poly([pol(rr * .36, -hw * .35), pol(rr * .84, -hw), pol(rr * .88, 0), pol(rr * .84, hw), pol(rr * .36, hw * .35)]) + " "
        p.path(d, shade(rim, -.55), line=False)
        p.circle(cx, cy, rr * .24, shade(rim, .2), line=shade(rim, -.3), width=1.5)
    elif kind == "steel":
        p.circle(cx, cy, rr, rim)
        p.circle(cx, cy, rr * .82, "none", line=shade(rim, -.25), width=1.5)
        p.path(circles_d(_ring(spokes or 8, rr * .64, cx, cy, a0), rr * .09), shade(rim, -.5), line=False)
        p.circle(cx, cy, rr * .38, shade(rim, -.12), width=2)
        p.path(circles_d(_ring(6, rr * .24, cx, cy, a0), 1.3), shade(rim, -.5), line=False)
    else:   # hub
        p.circle(cx, cy, rr, rim)
        p.circle(cx, cy, rr * .55, shade(rim, .25), line=shade(rim, -.3), width=1.5)
        p.circle(cx, cy, rr * .16, shade(rim, -.25), line=False)
    # a highlight on the upper left of the rim
    p.stroke("M%s,%s A%s,%s 0 0 1 %s,%s" % (f(cx - rr * .75), f(cy - rr * .25), f(rr * .78), f(rr * .78), f(cx - rr * .2), f(cy - rr * .76)),
             "#ffffff", 1.6, .55)


def bike_wheel(p, cx, cy, r, tw=5.0, spokes=16, tyre=TYRE, rim=RIM, knobs=False, hub=None):
    """a bicycle / cycle wheel: tyre as a ring, rim, wire spokes, hub (open between the spokes)"""
    if knobs:
        for x, y in _ring(28, r + tw * .35, cx, cy):
            p.circle(x, y, tw * .32, tyre, line=False)
    p.circle(cx, cy, r, "none", line=outline(tyre), width=tw + 2.4)
    p.circle(cx, cy, r, "none", line=tyre, width=tw)
    p.circle(cx, cy, r - tw / 2 - 1.2, "none", line=rim, width=2.2)
    d = ""
    rr = r - tw / 2 - 2
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        d += "M%s,%s L%s,%s " % (f(cx + 3 * math.cos(a + 1.3)), f(cy + 3 * math.sin(a + 1.3)), f(cx + rr * math.cos(a)), f(cy + rr * math.sin(a)))
    p.stroke(d, shade(rim, -.25), 1.0)
    p.circle(cx, cy, max(3.5, r * .08), hub or shade(rim, -.1), width=1.5)


def track(p, x0, x1, ytop, ybot, wheels=5, col="#3b3a3e", wheel_col="#6b6e73", sprocket="right", guards=None):
    """a crawler track seen side-on: a stadium belt with grousers, road wheels along the bottom run, a toothed
    sprocket at one end and an idler at the other"""
    h = ybot - ytop
    r = h / 2
    d = rrect_d(x0, ytop, x1 - x0, h, r)
    p.path(d, col)
    with p.clip(d):     # grousers: short lighter bars along the outside of the belt
        dd = ""
        x = x0 + 2
        while x < x1:
            dd += "M%s,%s v5 M%s,%s v-5 " % (f(x), f(ytop), f(x), f(ybot))
            x += 7
        p.stroke(dd, shade(col, .35), 2.4)
    inner = rrect_d(x0 + 6, ytop + 6, x1 - x0 - 12, h - 12, r - 6)
    p.path(inner, shade(col, .18), line=False)
    # end wheels and road wheels
    er = r - 7
    for ex in (x0 + r, x1 - r):
        p.circle(ex, ytop + r, er, wheel_col, width=2)
        p.circle(ex, ytop + r, er * .35, shade(wheel_col, -.25), width=1.5)
    sx = x1 - r if sprocket == "right" else x0 + r
    p.path(circles_d(_ring(10, er, sx, ytop + r), 2), shade(wheel_col, -.35), line=False)
    n = wheels
    if n > 0:
        wr = min(r * .55, (x1 - x0 - 2 * r) / (2 * n) + 2)
        for i in range(n):
            x = x0 + r + (x1 - x0 - 2 * r) * (i + .5) / n
            p.circle(x, ybot - wr - 5, wr, wheel_col, width=2)
            p.circle(x, ybot - wr - 5, wr * .35, shade(wheel_col, -.25), line=False)
    return d


# ---- glazing, panels, lamps --------------------------------------------------------------------------------------------
def glass(p, pts, col=GLASS, t=.25, glint=True, line=True, width=2.5):
    """a window from its outline points; glint: a pale diagonal band clipped to it"""
    d = p.path(vsmooth(pts, t=t), col, line, width)
    if glint:
        xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w = x1 - x0
        with p.clip(d):
            p.path(poly([(x0 + w * .3, y0 - 2), (x0 + w * .3 + 9, y0 - 2), (x0 + w * .3 + 9 - (y1 - y0) * .5, y1 + 2),
                         (x0 + w * .3 - (y1 - y0) * .5, y1 + 2)]), "#ffffff", line=False, opacity=.45)
    return d


def window_row(p, x0, x1, y0, y1, n, gap=5, r=3, col=GLASS, glint=True, width=2.0):
    """n equal panes between x0 and x1 (a bus, a carriage)"""
    w = (x1 - x0 - gap * (n - 1)) / n
    out = []
    for i in range(n):
        x = x0 + i * (w + gap)
        rect(p, x, y0, w, y1 - y0, col, r=r, width=width)
        if glint:   # a slanted light band kept inside the pane
            h = y1 - y0 - 6
            sl = min(h * .45, w * .5)
            gx = x + w * .62
            p.path(poly([(gx, y0 + 3), (gx + 5, y0 + 3), (gx + 5 - sl, y0 + 3 + h), (gx - sl, y0 + 3 + h)]), "#ffffff", line=False, opacity=.4)
        out.append((x, x + w))
    return out


def door(p, pts, col, w=1.6):
    """a panel line (door shut line) through the points, in the body's own dark"""
    return p.stroke(smooth(pts, closed=False, t=.3) if len(pts) > 2 else poly(pts, closed=False), outline(col), w, .85)


def handle(p, x, y, col, w=9):
    rect(p, x, y - 1.5, w, 3, shade(col, -.35), r=1.5, line=False)


def lamp(p, x, y, rx, ry=None, col=LAMP, rot=0):
    p.blob(x, y, rx, ry or rx, col, rot=rot, width=2)
    p.blob(x - rx * .2, y - (ry or rx) * .25, rx * .35, (ry or rx) * .3, "#ffffff", line=False, opacity=.8)


def bumper(p, x, y, w, h=7, col=CHROME, r=3):
    d = rect(p, x, y, w, h, col, r=r, width=2)
    p.stroke("M%s,%s H%s" % (f(x + 3), f(y + 2), f(x + w - 3)), "#ffffff", 1.4, .7)
    return d


def mudguard(p, cx, cy, r, a_from=200, a_to=340, w=7, col="#333", width=2.0):
    """a curved wing / mudguard over a wheel, from angle a_from to a_to (degrees, 270 = straight up)"""
    pts_o, pts_i = [], []
    n = 10
    for i in range(n + 1):
        a = math.radians(a_from + (a_to - a_from) * i / n)
        pts_o.append((cx + (r + w) * math.cos(a), cy + (r + w) * math.sin(a)))
        pts_i.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts = [(*pts_o[0], 0)] + pts_o[1:-1] + [(*pts_o[-1], 0), (*pts_i[-1], 0)] + pts_i[-2:0:-1] + [(*pts_i[0], 0)]
    return p.path(vsmooth(pts, t=.8), col, width=width)


def sheen(p, x0, y0, x1, y1, w=3, opacity=.5):
    """a thin light band along a panel (metal / paint sheen)"""
    p.stroke("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1)), "#ffffff", w, opacity)


def beacon(p, x, y, col="#3d7fe0", w=10, h=7):
    rect(p, x - w / 2, y - h, w, h, col, r=3, width=2)
    p.blob(x - w * .15, y - h * .65, w * .18, h * .18, "#ffffff", line=False, opacity=.8)


# ---- a draught horse (omnibus, steam fire engine, carts) ---------------------------------------------------------------
def horse(p, x, s=1.0, col="#7a4b2a", mane="#2e2019", far=False, collar="#5a3a22"):
    """a heavy draught horse walking right in harness (deep chest, thick crested neck, big head carried low), its hind
    hoof near x, scale s (s=1: ~185 px nose to tail, withers ~104 px high). far: the darker second horse of a pair."""
    c = shade(col, -.28) if far else col
    G = GROUND
    P = lambda u, v, *k: (x + u * s, G - v * s, *k)

    def leg(u, hu, col_):
        pts = [P(u - 12, 66), P(u + 12, 66), P(u + 8, 34), P(hu + 6, 14), P(hu + 8, 2, 0), P(hu - 8, 2, 0), P(hu - 6, 14), P(u - 7, 34)]
        p.path(smooth(pts, t=.6), col_, width=2)
        p.path(smooth([P(hu - 10, 0, 0), P(hu + 10, 0, 0), P(hu + 8, 10), P(hu - 8, 10)], t=.5), "#e8dcc4", width=1.5)   # feathering
        p.path(rrect_d(*P(hu - 8, 3), 16 * s, 3 * s, 1), "#2b2420", line=False)

    far_c = shade(c, -.2)
    leg(20, 12, far_c); leg(94, 100, far_c)
    leg(30, 24, c); leg(102, 106, c)
    p.path(smooth([P(6, 88), P(-6, 72), P(-12, 40), P(-5, 34), P(1, 58), P(10, 78)], t=.8), mane, width=2)   # tail
    bd = smooth([P(4, 80), P(14, 100), P(46, 102), P(80, 104), P(98, 108), P(114, 96), P(116, 64), P(100, 46), P(56, 44),
                 P(20, 48), P(5, 62)], t=.9)
    p.path(bd, c, width=2.5)
    # the thick arched neck rising forward out of the collar, the big head ahead of the chest, carried low
    p.path(smooth([P(86, 104), P(104, 124), P(124, 134), P(140, 132), P(148, 118), P(140, 98), P(126, 80), P(114, 64)], t=.8), c, width=2.5)
    p.path(smooth([P(90, 108), P(106, 128), P(126, 138), P(122, 128), P(104, 114)], t=.8), mane, width=1.5)
    p.path(smooth([P(134, 134), P(150, 136), P(174, 104, 0), P(170, 96), P(156, 98), P(140, 116)], t=.8), c, width=2.5)
    p.leaf(P(138, 134), P(140, 148), 8 * s, c, width=2)
    p.eye(*P(150, 124), r=2.4 * s)
    p.circle(*P(170, 100), 1.6 * s, outline(c), line=False)
    # collar at the base of the neck, hames and traces, the bridle
    p.blob(*P(114, 92), 9 * s, 21 * s, collar, rot=-28, width=2)
    p.stroke(poly([P(112, 82), P(64, 80), P(8, 80)], closed=False), "#3a2a1c", 3 * s)
    p.stroke(poly([P(64, 104), P(66, 50)], closed=False), "#3a2a1c", 3.5 * s)
    p.stroke(poly([P(146, 120), P(166, 104)], closed=False), "#3a2a1c", 2 * s)
    return bd


# ======================================================================================================================
# rail (added for the rail/air batch): track, flanged wheels, rods, bogies, buffers, pantographs
# ======================================================================================================================
RAIL_Y = GROUND - 8                       # the rail head: rail wheels stand on it
RAILC, SLEEPER, BALLAST = "#8a8f96", "#5c4a3c", "#a39d92"


def track_bed(p, x0=2, x1=254, y=RAIL_Y, ballast=BALLAST, sleeper=SLEEPER, step=20):
    """the track seen side-on, behind the wheels: a low ballast bank and the sleeper ends"""
    p.path(poly([(x0 - 6, y + 16), (x0 + 4, y + 4), (x1 - 4, y + 4), (x1 + 6, y + 16)]), ballast, width=2)
    p.stroke("M%s,%s H%s" % (f(x0 + 2), f(y + 12), f(x1 - 2)), shade(ballast, -.15), 2, .6)
    d = "".join("M%s,%s h10 v6 h-10 Z" % (f(x), f(y + 3)) for x in range(int(x0) + 6, int(x1) - 10, step))
    p.path(d, sleeper, width=1.5)


def rail(p, x0=2, x1=254, y=RAIL_Y, col=RAILC):
    """the near rail, drawn after the wheels (it hides the flanges' lower edge)"""
    p.path(rrect_d(x0, y, x1 - x0, 5, 1), col, width=1.8)
    p.stroke("M%s,%s H%s" % (f(x0 + 2), f(y + 1.3), f(x1 - 2)), "#ffffff", 1.2, .6)


def stamp(p, key, x, y, draw):
    """draw a part once (draw(p) at the origin) under an id, and every later part with the same key as a <use> of
    it at (x, y): repeated wheels and bogies cost a few bytes each"""
    st = p.__dict__.setdefault("_stamps", {})
    if key in st:
        p.raw('<use href="#%s" x="%s" y="%s"/>' % (st[key], f(x), f(y)))
        return
    sid = st[key] = "s%d" % (len(st) + 1)
    p.raw('<g transform="translate(%s %s)"><g id="%s">' % (f(x), f(y), sid))
    draw(p)
    p.raw("</g></g>")


def rail_wheel(p, cx, cy, r, kind="disc", col="#3b3d42", tyre="#7d8189", spokes=None, crank=None, counter=False, a0=0.0, flange=True):
    """a flanged rail wheel side-on: flange (darker, a little larger), steel tyre, the wheel centre in its paint.
    kind: 'disc' (wagon / modern), 'spoked' (steam drivers, old stock), 'mansell' (wooden-centred coach wheel).
    crank: angle (deg) of a crank pin at .5 r -- returns its position; counter: a crescent balance weight opposite.
    Drawn once per picture and reused (stamp)."""
    stamp(p, ("wheel", r, kind, col, tyre, spokes, crank, counter, a0, flange), cx, cy,
          lambda q: _rail_wheel(q, 0, 0, r, kind, col, tyre, spokes, crank, counter, a0, flange))
    if crank is not None:
        return cx + r * .5 * math.cos(math.radians(crank)), cy + r * .5 * math.sin(math.radians(crank))
    return cx, cy


def _rail_wheel(p, cx, cy, r, kind="disc", col="#3b3d42", tyre="#7d8189", spokes=None, crank=None, counter=False, a0=0.0, flange=True):
    """a flanged rail wheel side-on: flange (darker, a little larger), steel tyre, the wheel centre in its paint.
    kind: 'disc' (wagon / modern), 'spoked' (steam drivers, old stock), 'mansell' (wooden-centred coach wheel).
    crank: angle (deg) of a crank pin at .5 r -- returns its position; counter: a crescent balance weight opposite."""
    if flange: p.circle(cx, cy, r + 2.6, shade(tyre, -.45), width=1.5)
    p.circle(cx, cy, r, tyre, width=2)
    rc = r - max(2.5, r * .12)
    if kind == "spoked":
        p.circle(cx, cy, rc, shade(col, -.55), width=1.5)
        n = spokes or max(8, int(r * .55))
        sd = "".join("M%s,%sL%s,%s" % (f(cx), f(cy), f(cx + (rc - 1) * math.cos(a0 + 2 * math.pi * i / n)), f(cy + (rc - 1) * math.sin(a0 + 2 * math.pi * i / n)))
                     for i in range(n))
        p.stroke(sd, outline(col), max(2.4, r * .13) + 2)
        p.stroke(sd, col, max(2.4, r * .13))
        p.circle(cx, cy, rc, "none", line=col, width=max(2.5, r * .1))
        p.circle(cx, cy, rc, "none", line=outline(col), width=1.2)
    elif kind == "mansell":
        p.circle(cx, cy, rc, mix(col, WOOD, .6), width=1.5)
        p.stroke("".join("M%s,%s L%s,%s " % (f(cx), f(cy), f(cx + rc * math.cos(a0 + math.pi * i / 8)), f(cy + rc * math.sin(a0 + math.pi * i / 8))) for i in range(16)),
                 shade(WOOD, -.35), 1)
    else:
        p.circle(cx, cy, rc, col, width=1.5)
        if r > 11: p.circle(cx, cy, rc * .72, "none", line=shade(col, .18), width=1.4)
    if counter:
        ca = math.radians((crank if crank is not None else 0) + 180)
        da = .75
        pts = [(cx + (rc - 1) * math.cos(ca + da * (i / 6 * 2 - 1)), cy + (rc - 1) * math.sin(ca + da * (i / 6 * 2 - 1))) for i in range(7)]
        pts += [(cx + rc * .45 * math.cos(ca + da * .8), cy + rc * .45 * math.sin(ca + da * .8)),
                (cx + rc * .45 * math.cos(ca - da * .8), cy + rc * .45 * math.sin(ca - da * .8))]
        p.path(poly(pts), col, width=1.2)
    hub_r = max(3, r * .2)
    p.circle(cx, cy, hub_r, shade(col, .12), width=1.5)
    p.circle(cx, cy, hub_r * .4, shade(col, -.45), line=False)
    p.stroke("M%s,%s A%s,%s 0 0 1 %s,%s" % (f(cx - r * .82), f(cy - r * .3), f(r * .86), f(r * .86), f(cx - r * .3), f(cy - r * .82)),
             "#ffffff", 1.5, .45)
    if crank is not None:
        a = math.radians(crank)
        px, py = cx + r * .5 * math.cos(a), cy + r * .5 * math.sin(a)
        return px, py
    return cx, cy


def pin(p, x, y, r=3.2, col="#c9ced4"):
    p.circle(x, y, r, col, width=1.5)


def rods(p, pts, col="#b8bec5", w=5, pins=True):
    """a coupling / connecting rod through crank pins: a flat steel bar with bosses at the pins"""
    p.tube(poly(pts, closed=False), col, w, width=1.5)
    if pins:
        for x, y in pts: pin(p, x, y, w * .6 + 1, shade(col, .15))


def axle_guard(p, cx, cy, r, col="#3a3c40", spring=True):
    """a wagon's W-iron axle guard and leaf spring over one wheel (two-axle goods / old stock)"""
    top = cy - r - 8
    p.path(poly([(cx - r * .75, top), (cx + r * .75, top), (cx + 5, cy - 2), (cx - 5, cy - 2)]), "none", line=shade(col, .35), width=3)
    rect(p, cx - 4, cy - 4, 8, 8, shade(col, .2), r=1.5, width=1.5)          # axle box
    if spring:
        p.path(vsmooth([(cx - r * .95, top - 2, 0), (cx, top + 6), (cx + r * .95, top - 2, 0), (cx, top + 2)], t=.8), shade(col, .15), width=1.5)
        d = "".join("M%s,%s Q%s,%s %s,%s " % (f(cx - r * .8 * k), f(top + 1 - k * .5), f(cx), f(top + 8 + 3 * (1 - k)), f(cx + r * .8 * k), f(top + 1 - k * .5))
                    for k in (.7, .45))
        p.stroke(d, outline(col), 1)


def bogie(p, cx, cy, wb, r, col="#3a3c40", kind="modern", wheel_col="#3b3d42", tyre="#7d8189"):
    """a two-axle bogie side-on: wheels at cx +- wb/2 (centre height cy), a side frame over them.
    kind: 'modern' (welded frame, coil springs, round axle boxes) | 'diamond' (old freight / US truck) | 'skirt' (covered)"""
    stamp(p, ("bogie", wb, r, col, kind, wheel_col, tyre), cx, cy, lambda q: _bogie(q, 0, 0, wb, r, col, kind, wheel_col, tyre))


def _bogie(p, cx, cy, wb, r, col, kind, wheel_col, tyre):
    for x in (cx - wb / 2, cx + wb / 2): rail_wheel(p, x, cy, r, "disc", wheel_col, tyre)
    if kind == "diamond":
        p.path(poly([(cx - wb / 2 - r * .3, cy), (cx - wb * .2, cy - r - 4), (cx + wb * .2, cy - r - 4), (cx + wb / 2 + r * .3, cy),
                     (cx + wb * .2, cy + r * .45), (cx - wb * .2, cy + r * .45)]), col, width=2)
        p.path(poly([(cx - wb * .14, cy - r * .55), (cx + wb * .14, cy - r * .55), (cx + wb * .1, cy + r * .2), (cx - wb * .1, cy + r * .2)]),
               shade(col, -.4), width=1.2)
        p.stroke("".join("M%s,%s V%s " % (f(cx + dx), f(cy - r * .5), f(cy + r * .1)) for dx in (-wb * .07, 0, wb * .07)), shade(col, .35), 2)
        for x in (cx - wb / 2, cx + wb / 2): rect(p, x - 6, cy - 6, 12, 12, shade(col, .1), r=2, width=1.5)
        return
    if kind == "skirt":
        rect(p, cx - wb / 2 - r * 1.1, cy - r - 2, wb + r * 2.2, r * 1.45, col, r=4, width=2)
        return
    x0, x1, m = cx - wb / 2 - r * .75, cx + wb / 2 + r * .75, wb * .26
    p.path(poly([(x0, cy - r * .62), (x1, cy - r * .62), (x1, cy + r * .1), (cx + m, cy + r * .1), (cx + m, cy + r * .5), (cx - m, cy + r * .5),
                 (cx - m, cy + r * .1), (x0, cy + r * .1)]), col, width=2)
    p.path(rrect_d(x0 + 3, cy - r * .62 + 2.5, x1 - x0 - 6, 2.5, 1), shade(col, .3), line=False)
    for x in (cx - wb / 2, cx + wb / 2):
        p.circle(x, cy - r * .05, r * .36, shade(col, .12), width=1.5)
        p.circle(x, cy - r * .05, r * .13, shade(col, -.4), line=False)
    # the secondary coil springs over the middle
    for x in (cx - m * .55, cx + m * .55):
        p.path(rrect_d(x - 5, cy - r * .5, 10, r * .55, 2), shade(col, -.35), width=1.2)
        p.stroke("".join("M%s,%s h8 " % (f(x - 4), f(cy - r * .42 + k * 3)) for k in range(int(r * .15) + 1)), shade(col, .45), 1.4)


def buffer(p, x, y, side=1, col="#3a3c40", head="#c9ced4"):
    """a side buffer seen side-on at the end x of a vehicle (side=+1 the right end), centre height y"""
    rect(p, x if side > 0 else x - 9, y - 3.5, 9, 7, col, r=1, width=1.5)
    rect(p, x + 8 if side > 0 else x - 12, y - 7, 4, 14, head, r=1.5, width=1.5)


def coupler(p, x, y, side=1, col="#3a3c40"):
    """an automatic / knuckle coupler head at the end x"""
    s = side
    p.path(poly([(x, y - 3), (x + 9 * s, y - 3), (x + 9 * s, y - 6), (x + 15 * s, y - 6), (x + 15 * s, y + 5), (x + 9 * s, y + 5), (x + 9 * s, y + 3), (x, y + 3)]),
           col, width=1.5)


def pantograph(p, x, y, h, col="#3d3f45", head_w=34, wire=None, flip=False):
    """a single-arm pantograph on a roof at (x, y) reaching up h to the contact wire; wire: draw the catenary wire
    across (x0, x1). flip: the knee points the other way"""
    s = -1 if flip else 1
    # insulators on the roof
    for dx in (-14, 14):
        rect(p, x + dx - 4, y - 7, 8, 7, "#e9e4d6", r=2, width=1.5)
        p.stroke("M%s,%s h8" % (f(x + dx - 4), f(y - 4)), shade("#e9e4d6", -.3), 1)
    rect(p, x - 20, y - 11, 40, 5, col, r=2, width=1.5)
    knee = (x + 22 * s, y - h * .5)
    p.tube(poly([(x - 12 * s, y - 10), knee], closed=False), col, 4, width=1.2)
    p.tube(poly([knee, (x - 2 * s, y - h + 3)], closed=False), col, 3, width=1.2)
    p.tube(poly([(x - 6 * s, y - 12), (x + 16 * s, y - h * .5 + 3)], closed=False), shade(col, .2), 2, width=1)
    # the pan head with its horns
    p.tube("M%s,%s L%s,%s L%s,%s L%s,%s" % (f(x - head_w / 2 - 4), f(y - h + 6), f(x - head_w / 2), f(y - h + 1), f(x + head_w / 2), f(y - h + 1),
                                             f(x + head_w / 2 + 4), f(y - h + 6)), col, 3, width=1.2)
    if wire:
        p.stroke("M%s,%s H%s" % (f(wire[0]), f(y - h - 1), f(wire[1])), "#3a3b40", 2)
        p.stroke("M%s,%s H%s" % (f(wire[0]), f(y - h - 13), f(wire[1])), "#3a3b40", 1.4)
        for wx in range(int(wire[0]) + 20, int(wire[1]), 70): p.stroke("M%s,%s V%s" % (f(wx), f(y - h - 13), f(y - h - 1)), "#3a3b40", 1)


# ======================================================================================================================
# aircraft (added for the rail/air batch): spinning propellers, rotors, landing gear, porthole rows
# ======================================================================================================================
def prop_disc(p, cx, cy, ry, col="#3a3b40", spinner="#c9ced4", rx=None, blades=True):
    """a running propeller seen side-on: a pale blur disc (thin ellipse), two blurred blades, the spinner"""
    rx = rx or max(4, ry * .14)
    ellipse(p, cx + 2, cy, rx, ry, "#dfe6ec", line="#9aa3ab", width=1.2, opacity=.55)
    if blades:
        rect(p, cx - 1, cy - ry + 2, 5, ry * .8, col, r=2.5, width=1.2)
        rect(p, cx - 1, cy + ry * .2 - 2, 5, ry * .8, col, r=2.5, width=1.2)
    p.path(vsmooth([(cx - 6, cy - 7), (cx + 4, cy - 5), (cx + 12, cy, 0), (cx + 4, cy + 5), (cx - 6, cy + 7)], t=.7), spinner, width=1.6)


def rotor_blur(p, cx, cy, half, col="#3a3b40", thick=5):
    """a helicopter main rotor seen side-on, turning: a long flat pale blur with the blades in it, and the hub"""
    ellipse(p, cx, cy, half, thick * 1.3, "#dfe6ec", line="#9aa3ab", width=1.2, opacity=.5)
    rect(p, cx - half, cy - thick / 2, half * .9, thick, col, r=thick / 2, width=1.2)
    rect(p, cx + half * .25, cy - thick / 2 + .5, half * .75, thick - 1, shade(col, .15), r=thick / 2, width=1.2)
    rect(p, cx - 7, cy - 5, 14, 9, shade(col, .1), r=3, width=1.5)


def gear_leg(p, x0, y0, x1, y1, r, strut="#8a8f96", tyre=TYRE, hub="#c9ced4"):
    """a landing-gear leg from (x0, y0) on the aircraft to a wheel at (x1, y1)"""
    p.tube(poly([(x0, y0), (x1, y1)], closed=False), strut, 4, width=1.4)
    p.circle(x1, y1, r, tyre, width=2)
    p.circle(x1, y1, r * .5, hub, width=1.5)


def portholes(p, x0, x1, y, h, n, w=None, col=GLASS, line_col=None):
    """a row of n small rounded cabin windows from x0 to x1, centred on y"""
    w = w or h * .8
    step = (x1 - x0 - w) / max(1, n - 1)
    d = "".join(rrect_d(x0 + i * step, y - h / 2, w, h, w / 2) for i in range(n))
    p.path(d, col, line=line_col or outline(col), width=1.3)


def compact(p):
    """move the round line joins and caps every outlined shape repeats onto one parent group (the same picture, a
    third smaller file)"""
    rep = ' stroke-linejoin="round" stroke-linecap="round"'
    p.out = ['<g stroke-linejoin="round" stroke-linecap="round">'] + [e.replace(rep, "") for e in p.out] + ["</g>"]


# ======================================================================================================================
# boats and ships (added for the water batch): the water band, hulls with bands and strakes, sails of every rig
# (square, lateen, fore-and-aft, gaff, junk battened), masts / spars / rigging, oars, pennants, funnels, gun ports,
# and small figures (rowers, boatmen)
# ======================================================================================================================
WATER, FOAM = "#4f9fd0", "#eef6fb"
SAIL, ROPE, TAR = "#f4eedc", "#6b5a44", "#2e2a28"


def _defpath(p, d):
    """put a path in <defs> once (no paint) and return its id: drawn, clipped to and re-outlined by <use>"""
    p._id += 1; pid = "p%d" % p._id
    p.defs.append('<path id="%s" d="%s"/>' % (pid, d))
    p.__dict__["_lastpid"] = pid
    return pid


def _use(p, pid, fill, line=True, width=3.0, opacity=1.0):
    p.out.append('<use href="#%s" %s/>' % (pid, p._attrs(fill, line, width, opacity)))


class _ClipUse:
    def __init__(self, p, pid): self.p, self.pid = p, pid
    def __enter__(self):
        p = self.p; p._id += 1; cid = "c%d" % p._id
        p.defs.append('<clipPath id="%s"><use href="#%s"/></clipPath>' % (cid, self.pid))
        p.out.append('<g clip-path="url(#%s)">' % cid)
    def __exit__(self, *a): self.p.out.append("</g>")


def _lerp(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def water_back(p, y, col=WATER):
    """the water behind a boat: a band from the waterline y to the bottom edge (draw it before the hull)"""
    return p.path(rrect_d(-4, y, 264, 264 - y), col, line=False)


WAVES = ((10, 12, 30), (66, 22, 40), (146, 13, 34), (198, 26, 42), (26, 38, 32), (112, 40, 48), (206, 48, 30))


def water_front(p, y, col=WATER, opacity=.55, waves=WAVES, edge=True):
    """the water in front of a boat (draw it after the hull): a see-through band that tints the hull below the
    waterline, the surface line and a few calm wave lines ((x, dy, length) below y)"""
    p.path(rrect_d(-4, y, 264, 264 - y), col, line=False, opacity=opacity)
    if edge: p.stroke("M-4,%s H260" % f(y), shade(col, .5), 2.2, .9)
    d = ""
    for x, dy, L in waves or ():
        if y + dy > 252: continue
        d += "M%s,%s q%s,-3 %s,0 t%s,0 " % (f(x), f(y + dy), f(L / 4), f(L / 2), f(L / 2))
    if d: p.stroke(d, "#ffffff", 2, .55)


def ripple(p, x0, x1, y, col=WATER, h=6, opacity=.55):
    """a local patch of water over a thing that floats nearer the viewer than the band's top (an outrigger float)"""
    p.path(rrect_d(x0, y, x1 - x0, h, h / 2), col, line=False, opacity=opacity)
    p.stroke("M%s,%s H%s" % (f(x0 + 2), f(y), f(x1 - 2)), shade(col, .5), 1.8, .9)


def foam(p, pts, col=FOAM, t=.8, width=1.6):
    """white water: spray, a wake, a bow wave"""
    return p.path(vsmooth(pts, t=t), col, line=shade(WATER, -.1), width=width)


def sheer_pts(x0, x1, y, ra=0, rf=0, n=4):
    """points along a sheer line from the stern (x0, rising ra) to the bow (x1, rising rf), sagging to y between"""
    out = []
    for i in range(n + 1):
        u = i / n
        out.append((x0 + (x1 - x0) * u, y - ra * (1 - u) ** 2.2 - rf * u ** 2.2))
    return out


def sheer_d(x0, x1, y, ra=0, rf=0):
    return vsmooth(sheer_pts(x0, x1, y, ra, rf), closed=False)


def sheer_band_d(x0, x1, y, h, ra=0, rf=0):
    """a band h deep along a sheer (a wale, a painted strake, a gun deck)"""
    top = sheer_pts(x0, x1, y, ra, rf)
    bot = [(x, yy + h) for x, yy in reversed(top)]
    return vsmooth([(*top[0], 0)] + top[1:-1] + [(*top[-1], 0), (*bot[0], 0)] + bot[1:-1] + [(*bot[-1], 0)])


def hull(p, pts, col, t=.5, boot=None, boot_y=None, bands=(), lines=(), line_col=None, width=3.0, line_w=1.5):
    """a hull from its side profile (corners as (x, y, 0)). Clipped to it: bands -- (y, h, colour) or (path d, colour)
    stripes (wales, painted strakes, the boot topping); boot -- the bottom paint below boot_y; lines -- open paths
    (strakes, plank seams) in the hull's own dark. Returns the hull's path d"""
    d = vsmooth(pts, t=t)
    if not (boot or bands or lines): return p.path(d, col, width=width)
    pid = _defpath(p, d); _use(p, pid, col, width=width)
    if True:
        with _ClipUse(p, pid):
            for b in bands:
                if len(b) == 3: p.path(rrect_d(-4, b[0], 264, b[1]), b[2], line=False)
                else: p.path(b[0], b[1], line=False)
            if boot: p.path(rrect_d(-4, boot_y, 264, 264 - boot_y), boot, line=False)
            if lines: p.stroke(" ".join(lines), line_col or outline(col), line_w, .6)
        _use(p, pid, "none", line=outline(col), width=width)
    return d


def mast(p, x, top, bot, w=6, col=WOOD, tw=None, lean=0, width=2.0):
    """a mast (or any upright pole) from bot up to top, tapering to tw; lean shifts the top sideways"""
    tw = tw if tw is not None else w * .6
    return p.path(poly([(x - w / 2, bot), (x + lean - tw / 2, top), (x + lean + tw / 2, top), (x + w / 2, bot)]), col, width=width)


def spar(p, a, b, w=4, col=WOOD, width=1.4):
    """a yard, boom, gaff, bowsprit or pole from a to b"""
    return p.tube("M%s,%s L%s,%s" % (f(a[0]), f(a[1]), f(b[0]), f(b[1])), col, w, width=width)


def rig(p, segs, col=ROPE, w=1.1, opacity=.85):
    """rigging: open polylines (stays, shrouds, sheets) as thin lines, one path"""
    d = "".join("M" + " L".join("%s,%s" % (f(x), f(y)) for x, y in s) + " " for s in segs)
    return p.stroke(d, col, w, opacity)


def sail(p, corners, col=SAIL, belly=(), seams=0, seam_edges=((0, 1), (3, 2)), shadow=None, inside=None, width=2.2, seam_col=None):
    """a sail from its corners; belly[i] bulges edge i (corner i -> i+1) outward (negative: inward); seams: panel
    lines between two edges; shadow: a polygon shaded inside it; inside(p): more drawing clipped to it"""
    n = len(corners)
    cx = sum(c[0] for c in corners) / n; cy = sum(c[1] for c in corners) / n
    pts = []
    for i, (x, y) in enumerate(corners):
        pts.append((x, y, 0))
        b = belly[i] if i < len(belly) else 0
        if b:
            x2, y2 = corners[(i + 1) % n]
            mx, my = (x + x2) / 2, (y + y2) / 2
            L = math.hypot(x2 - x, y2 - y) or 1
            nx, ny = -(y2 - y) / L, (x2 - x) / L
            if (mx - cx) * nx + (my - cy) * ny < 0: nx, ny = -nx, -ny
            pts.append((mx + nx * b, my + ny * b))
    d = vsmooth(pts)
    if not (seams or shadow or inside): return p.path(d, col, width=width)
    pid = _defpath(p, d); _use(p, pid, col, width=width)
    if True:
        with _ClipUse(p, pid):
            if inside: inside(p)
            if shadow: p.path(poly(shadow), shade(col, -.2), line=False, opacity=.6)
            if seams:
                (a0, a1), (b0, b1) = seam_edges
                s = ""
                for k in range(1, seams + 1):
                    u = k / (seams + 1)
                    A, B = _lerp(corners[a0], corners[a1], u), _lerp(corners[b0], corners[b1], u)
                    L = math.hypot(B[0] - A[0], B[1] - A[1]) or 1
                    B = (B[0] + (B[0] - A[0]) / L * 20, B[1] + (B[1] - A[1]) / L * 20)
                    s += "M%s,%s L%s,%s " % (f(A[0]), f(A[1]), f(B[0]), f(B[1]))
                p.stroke(s, seam_col or outline(col), 1.1, .3)
    return d


def sq_sail(p, cx, top, bot, wt, wb=None, col=SAIL, belly=7, seams=2, yard=WOOD, stripes=None, foot_yard=False, shadow=True):
    """a square sail hung from a yard (seen broadside, as the eye knows it): sides and foot bellied out, the near
    side shaded; stripes: colours of vertical stripes across it (a longship's sail)"""
    wb = wb if wb is not None else wt * 1.08
    c = [(cx - wt / 2, top), (cx + wt / 2, top), (cx + wb / 2, bot), (cx - wb / 2, bot)]
    ins = None
    if stripes:
        k = len(stripes)
        def ins(p, k=k):
            x0, w = cx - wb / 2 - 12, (wb + 24) / k
            for i, sc in enumerate(stripes):
                if i % 2: p.path(poly([(x0 + i * w, top - 4), (x0 + (i + 1) * w, top - 4), (x0 + (i + 1) * w, bot + 14), (x0 + i * w, bot + 14)]), sc, line=False)
    sh = [(cx - wb / 2 - 14, top - 4), (cx - wt / 2 + wt * .2, top - 4), (cx - wb / 2 + wb * .16, bot + 14), (cx - wb / 2 - 14, bot + 14)] if shadow else None
    d = sail(p, c, col, belly=(0, belly * .35, belly, belly * .35), seams=seams, seam_edges=((0, 1), (3, 2)), shadow=sh, inside=ins)
    if yard: spar(p, (cx - wt / 2 - 5, top), (cx + wt / 2 + 5, top), 4.5, yard)
    if foot_yard: spar(p, (cx - wb / 2 - 4, bot), (cx + wb / 2 + 4, bot), 4, yard or WOOD)
    return d


def lateen(p, fore, peak, clew, col=SAIL, belly=12, seams=3, yard=WOOD, yard_w=4.5, over=(8, 6)):
    """a lateen sail: a triangle hung from a long slanting yard (low fore end -> high peak aft), leech and foot
    bellied; seams run parallel to the leech"""
    d = sail(p, [fore, peak, clew], col, belly=(0, belly, belly * .45), seams=seams, seam_edges=((0, 1), (0, 2)),
             shadow=[fore, peak, _lerp(peak, clew, .22), _lerp(fore, clew, .22)])
    if yard:
        L = math.hypot(peak[0] - fore[0], peak[1] - fore[1]) or 1
        ux, uy = (peak[0] - fore[0]) / L, (peak[1] - fore[1]) / L
        spar(p, (fore[0] - ux * over[0], fore[1] - uy * over[0]), (peak[0] + ux * over[1], peak[1] + uy * over[1]), yard_w, yard)
    return d


def fa_sail(p, head, tack, clew, col=SAIL, belly=9, seams=3, battens=0, batten_col=None):
    """a fore-and-aft triangle (a Bermuda mainsail aft of its mast, a jib on its stay): luff head -> tack straight, the
    leech (clew -> head) bellied, panel seams parallel to the foot; battens: short stiffeners in the leech"""
    def ins(p):
        if battens:
            s = ""
            for k in range(1, battens + 1):
                u = k / (battens + 1)
                A = _lerp(clew, head, u); B = _lerp(tack, head, u)
                C = _lerp(A, B, .28)
                s += "M%s,%s L%s,%s " % (f(A[0]), f(A[1]), f(C[0]), f(C[1]))
            p.stroke(s, batten_col or outline(col), 2.2, .7)
    return sail(p, [head, clew, tack], col, belly=(belly, belly * .25, 0), seams=seams, seam_edges=((0, 2), (0, 1)), inside=ins if battens else None)


def batten_sail(p, x, top, bot, fore, aft, col="#b5532f", n=6, rise=14, belly=14, batten="#4a2e1e", sheet_to=None):
    """a junk's battened lug sail on a mast at x (bow to the right): most of it aft of the mast, the top yard rising
    aft, the leech rounded, n full-width battens; sheet_to: the point the sheet lines fan to"""
    peak, throat, tack, clew = (x - aft, top), (x + fore, top + rise), (x + fore, bot), (x - aft * .88, bot)
    c = [peak, throat, tack, clew]
    ys = []
    def ins(p):
        s = ""
        for k in range(1, n + 1):
            u = k / (n + 1)
            L, R = _lerp(peak, clew, u), _lerp(throat, tack, u)
            ys.append(L)
            s += "M%s,%s L%s,%s " % (f(L[0] - belly - 6), f(L[1] + (L[1] - R[1]) * .12), f(R[0] + 4), f(R[1]))
        p.stroke(s, batten, 2.4, .9)
    d = sail(p, c, col, belly=(2, 0, 2, belly), inside=ins)
    _use(p, p._lastpid, "none", line=outline(col), width=2.2)
    spar(p, (peak[0] - 3, peak[1]), (throat[0] + 3, throat[1]), 4, batten)
    if sheet_to:
        rig(p, [[(L[0] - belly * .8, L[1]), sheet_to] for L in ys[1::2]] + [[(clew[0] - 2, clew[1]), sheet_to]], w=1, opacity=.7)
    return d


def oars(p, starts, dx, dy, col=WOOD, w=3.0, blade=(9, 3.5), blade_col=None):
    """a row of oars from their ports (starts) reaching (dx, dy) out and down into the water; blade (half length,
    half width)"""
    d = "".join("M%s,%s l%s,%s " % (f(x), f(y), f(dx), f(dy)) for x, y in starts)
    p.tube(d, col, w, width=1.1)
    if blade:
        a = math.degrees(math.atan2(dy, dx)); L = math.hypot(dx, dy) or 1
        bd = "".join(oval_d_(x + dx - dx / L * blade[0] * .6, y + dy - dy / L * blade[0] * .6, blade[0], blade[1], a) for x, y in starts)
        p.path(bd, blade_col or col, width=1.2)


def oval_d_(cx, cy, rx, ry, rot=0):
    a = math.radians(rot); dx, dy = rx * math.cos(a), rx * math.sin(a)
    return "M%s,%s A%s,%s %s 1 0 %s,%s A%s,%s %s 1 0 %s,%s Z" % (
        f(cx - dx), f(cy - dy), f(rx), f(ry), f(rot), f(cx + dx), f(cy + dy), f(rx), f(ry), f(rot), f(cx - dx), f(cy - dy))


def pennant(p, x, y, col="#d6382c", L=24, h=8, flip=False):
    """a long streaming pennant at a masthead (x, y), blowing aft (left; flip: forward)"""
    s = 1 if flip else -1
    return p.path(vsmooth([(x, y, 0), (x + s * L * .5, y + h * .15), (x + s * L, y + h * .6, 0), (x + s * L * .5, y + h * .75), (x, y + h, 0)], t=.8), col, width=1.4)


def flag(p, x, y, col, w=22, h=14, flip=False):
    """a small waving flag on a staff top at (x, y), flying aft; returns its path for clipping a device on it"""
    s = 1 if flip else -1
    return p.path(vsmooth([(x, y, 0), (x + s * w * .5, y + 2), (x + s * w, y - 1, 0), (x + s * w, y + h - 1, 0), (x + s * w * .5, y + h + 2), (x, y + h, 0)], t=.8), col, width=1.6)


def funnel(p, x, top, bot, w, col, cap=TAR, cap_h=None, rake=0, bands=(), width=2.4):
    """a ship's funnel from deck (bot) up to top, raked back by `rake`; cap: the black top band; bands: (dy, h, colour)
    rings below it. Returns its path d"""
    cap_h = cap_h if cap_h is not None else w * .35
    k = rake / max(1, bot - top)
    d = poly([(x - w / 2, bot), (x - w / 2 - rake, top), (x + w / 2 - rake, top), (x + w / 2, bot)])
    pid = _defpath(p, d); _use(p, pid, col, width=width)
    with _ClipUse(p, pid):
        if cap: p.path(rrect_d(x - w - rake - 4, top - 2, w * 2 + 8, cap_h + 2), cap, line=False)
        for dy, h, c in bands: p.path(rrect_d(x - w - rake - 4, top + dy, w * 2 + 8, h), c, line=False)
        p.path(poly([(x - w * .25, bot + 2), (x - w * .25 - rake - 2, top - 2), (x - w * .05 - rake - 2, top - 2), (x - w * .05, bot + 2)]), "#ffffff", line=False, opacity=.3)
    _use(p, pid, "none", line=outline(col), width=width)
    return d


def gunports(p, x0, x1, n, y, s=7, col=TAR, lid=None, sheer=None):
    """n square gun ports between x0 and x1 at height y (sheer(x) -> dy follows a curved deck), optional lid colour
    (the red insides of open lids, drawn as a thin bar above each port)"""
    step = (x1 - x0) / max(1, n - 1)
    d = l = ""
    for i in range(n):
        x = x0 + i * step; yy = y + (sheer(x) if sheer else 0)
        d += rrect_d(x - s / 2, yy - s / 2, s, s)
        if lid: l += rrect_d(x - s / 2 - 1, yy - s / 2 - 4, s + 2, 2.5)
    p.path(d, col, line=shade(col, -.3), width=1)
    if lid: p.path(l, lid, line=False)


def dots(p, x0, x1, y, r, n, col=GLASS, line_col=None, width=1.3):
    """a row of n round ports / rivets / lights from x0 to x1 on y, written as one dashed stroke (tiny file)"""
    step = (x1 - x0) / max(1, n - 1)
    seg = 'd="M%s,%s H%s" fill="none" stroke-linecap="round" stroke-dasharray="0 %s"' % (f(x0), f(y), f(x1 + .01), f(step))
    p.raw('<path %s stroke="%s" stroke-width="%s"/>' % (seg, line_col or outline(col), f(2 * r + 2 * width)))
    p.raw('<path %s stroke="%s" stroke-width="%s"/>' % (seg, col, f(2 * r)))


def figure(p, x, y, s=1.0, shirt="#3d6fb6", skin="#e8b48a", hat=None, hat_col="#e2c27a", legs=True, trousers="#3a3c48", hair="#4a3222"):
    """a small standing (legs) or seated figure with its head at (x, y); hat: 'straw' (a boater), 'cone' (a conical
    hat), 'cap', 'tricorn' or None (hair). Arms are the picture's own (arm())"""
    P = lambda u, v: (x + u * s, y + v * s)
    if legs:
        d = "M%s,%s L%s,%s M%s,%s L%s,%s" % (*map(f, P(-3.5, 24)), *map(f, P(-4.5, 50)), *map(f, P(3.5, 24)), *map(f, P(4.5, 50)))
        p.tube(d, trousers, 7 * s, width=1.4)
    p.path(rrect_d(*P(-8.5, 8), 17 * s, 22 * s, 6.5 * s), shirt, width=1.8)
    p.circle(*P(0, 0), 7.5 * s, skin, width=1.8)
    if hat == "straw":
        p.path(rrect_d(*P(-12, -4.5), 24 * s, 3.5 * s, 1.7 * s), hat_col, width=1.4)
        p.path(rrect_d(*P(-7, -11), 14 * s, 7.5 * s, 1.5 * s), hat_col, width=1.4)
        p.path(rrect_d(*P(-7, -6.5), 14 * s, 2.2 * s), "#c0392b", line=False)
    elif hat == "cone":
        p.path(poly([P(-15, -1), P(0, -14), P(15, -1)]), hat_col, width=1.4)
    elif hat == "cap":
        p.path(vsmooth([P(-8, -1), P(-7, -7), P(0, -10), P(7, -7), P(8, -1, ), P(0, -3)], t=.7), hat_col, width=1.5)
    elif hat == "tricorn":
        p.path(vsmooth([P(-13, -2, ), P(-8, -10), P(0, -7), P(8, -10), P(13, -2), P(0, -4)], t=.7), hat_col, width=1.5)
    else:
        p.path(vsmooth([P(-8, 1), P(-7, -6), P(0, -8.5), P(7, -6), P(8, 0), P(0, -4)], t=.7), hair, width=1.4)


def arm(p, pts, col, w=5.0, hand="#e8b48a"):
    """an arm through the points (shoulder, elbow, hand), the hand a small dot at the end"""
    p.tube(vsmooth(pts, closed=False, t=.6), col, w, width=1.3)
    p.circle(pts[-1][0], pts[-1][1], w * .55, hand, width=1.2)
