"""electronicslib.py -- shared parts for 2D pictures of electrical and electronic things (core.py's look): telephones,
radios, sound, screens, computers, cameras, household machines.

No text, numerals or logos anywhere: a screen shows soft generic content (grey bars, a flat landscape, icon tiles),
a dial shows tick marks only.

SCREENS
  screen(p, d, box, kind, col)              content clipped to the path d: 'off' | 'grey' (bars of a page) |
                                            'landscape' (sky, sun, hills) | 'icons' (a tile grid) | 'widgets' (wallpaper, two
                                            widget blocks, one icon row) | 'green'
                                            (an old terminal's green rows) | 'amber' | 'photo'; then a glare band
  device_screen(p, x, y, w, h, kind, r, bezel, b)
                                            a bezel (rounded rect, b thick) with a screen inside; returns the screen path
  glare(p, d, box)                          the diagonal pale glare band on glass
SOUND
  grille(p, d, box, kind, col, step)        a speaker grille clipped to d, drawn as ONE path: 'dots' | 'slots' (horizontal)
                                            | 'vslots' | 'cloth' (woven fabric) | 'mesh' (crossed lines); inside(x, y):
                                            keep only those dots (a round grille: fewer dots written)
  cone(p, cx, cy, r, fill)                  a speaker cone: surround, cone, dust cap
  horn_d(...)                               (see the module: gramophone horns are drawn per picture)
CONTROLS
  knob(p, x, y, r, fill, ang, ridges)       a round knob with a pointer line (ang in degrees, 0 = up) and knurled edge
  dial_ticks(p, cx, cy, r0, r1, a0, a1, n)  tick marks round a dial (no numerals)
  keys(p, x0, y0, nx, ny, kw, kh, gx, gy, fill, r)  a grid of keys (one fill path + one outline path + light top lines);
                                            returns their centres
  led(p, x, y, r, col)                      a small lit lamp with its glint
  cable(p, pts, col, w)                     a smooth cable through the points (outlined tube)
  coil_cable(p, pts, col, w, loops)         a curly telephone cord along the points
PARTS
  lens(p, cx, cy, r, barrel)                a camera lens seen front-on: barrel rings, dark glass, glints
  reel(p, cx, cy, r, fill, tape)            a tape / film reel with three windows, tape wound on it (tape: outer radius)
  disc(p, cx, cy, r, kind)                  'vinyl' (grooves + label) | 'cd' (silver, rainbow tint bands, hole)
  antenna(p, x0, y0, x1, y1, w)             a telescopic rod (two or three segments, a ball tip)
  rbox(p, x, y, w, h, dx, dy, fill, r)      a 3/4 device box with rounded front corners (top + side + front)
PALETTE: BLACK_P (plastic), BAKELITE, BEIGE, GREY_P, SILVER, CHROME, WOOD_*, BRASS, SCREEN, GLASS, SKY, HILL...
"""
import math
from core import shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE, arc_d
from householdlib import rod, eo, dots_d, rpoly_d, seg

BLACK_P, BAKELITE = "#35373d", "#2e2926"
BEIGE, BEIGE_D = "#e4d9bf", "#c9bb98"
GREY_P, GREY_L = "#8a9098", "#cfd3d8"
SILVER, CHROME = "#c3c9d0", "#dde2e7"
WOOD, WOOD_D, WOOD_L = "#a86a3a", "#7a4520", "#cf9a63"
BRASS = "#d4a845"
SCREEN = "#2a3340"
GLASS = "#bcd5e1"
SKY, SUN, HILL, HILL2 = "#9fd0ee", "#ffe27a", "#79b956", "#4f9a63"
WHITE = "#ffffff"
RED, GREEN_LED, AMBER = "#e0463a", "#52d273", "#f2a93b"


# ---- screens ------------------------------------------------------------------------------------------------------------
def glare(p, d, box, op=.22):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    with p.clip(d):
        p.path(poly([(x0 + w * .55, y0 - 2), (x0 + w * .75, y0 - 2), (x0 + w * .35, y1 + 2), (x0 + w * .15, y1 + 2)]), WHITE, line=False, opacity=op)
        p.path(poly([(x0 + w * .8, y0 - 2), (x0 + w * .86, y0 - 2), (x0 + w * .46, y1 + 2), (x0 + w * .4, y1 + 2)]), WHITE, line=False, opacity=op * .8)


def screen(p, d, box, kind="landscape", col=SCREEN, glare_=True, op=.22):
    """screen content clipped to d (its bounding box `box` = x0, y0, x1, y1)"""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    base = {"landscape": SKY, "photo": SKY, "icons": "#3b5f8a", "grey": "#eef1f4", "green": "#1d2a22", "amber": "#2a2218",
            "off": col, "blue": "#2f5f9e", "widgets": "#e9edf2"}[kind]
    p.path(d, base, line=False)
    with p.clip(d):
        if kind in ("landscape", "photo"):
            p.circle(x0 + w * .74, y0 + h * .3, max(3, min(w, h) * .12), SUN, line=False)
            p.path(smooth([(x0 - 4, y1 - h * .32), (x0 + w * .3, y1 - h * .55), (x0 + w * .62, y1 - h * .4), (x1 + 4, y1 - h * .5),
                           (x1 + 4, y1 + 4, 0), (x0 - 4, y1 + 4, 0)]), HILL2, line=False)
            p.path(smooth([(x0 - 4, y1 - h * .18), (x0 + w * .42, y1 - h * .3), (x1 + 4, y1 - h * .14), (x1 + 4, y1 + 4, 0),
                           (x0 - 4, y1 + 4, 0)]), HILL, line=False)
            p.path(oval_d(x0 + w * .3, y0 + h * .22, w * .12, h * .06), WHITE, line=False, opacity=.85)
        elif kind == "grey":
            bar = max(2.0, h * .07)
            p.rect(x0, y0, w, h * .14, "#9aa6b4", line=False)
            parts = []
            yy = y0 + h * .26
            i = 0
            while yy < y1 - bar:
                L = w * (.78 if i % 3 != 2 else .5)
                parts.append("M%s,%sh%s" % (f(x0 + w * .1), f(yy), f(L)))
                yy += bar * 2; i += 1
            p.stroke("".join(parts), "#b9c0c9", bar)
            p.rect(x0 + w * .58, y0 + h * .3, w * .3, h * .3, "#a9c6dc", line=False)
        elif kind == "icons":
            cols = ["#f2b134", "#e2574c", "#5fbf6a", "#4aa3df", "#a77bd6", "#f28a3d", "#47c1b5", "#ef6f9a"]
            nx, ny = 4, 5
            cw = w / (nx + .5 * (nx + 1) / nx * 1.6)
            g = (w - nx * cw) / (nx + 1)
            k = 0
            for j in range(ny):
                for i in range(nx):
                    yy = y0 + h * .1 + j * (cw + g * 1.4)
                    if yy + cw > y1 - h * .14: continue
                    p.rect(x0 + g + i * (cw + g), yy, cw, cw, cols[k % len(cols)], r=cw * .25, line=False)
                    k += 1
            p.rect(x0 + g, y1 - h * .12, w - 2 * g, h * .09, "#ffffff", r=h * .04, line=False, opacity=.3)
        elif kind in ("green", "amber"):
            c = "#6fe08a" if kind == "green" else "#f3b44a"
            bar = max(2.0, h * .06)
            parts = []
            yy = y0 + h * .16
            i = 0
            while yy < y1 - bar * 1.5:
                L = w * (.75, .5, .62, .3, .7)[i % 5]
                parts.append("M%s,%sh%s" % (f(x0 + w * .1), f(yy), f(L)))
                yy += bar * 2.1; i += 1
            p.stroke("".join(parts), c, bar, .85)
        elif kind == "widgets":
            # a phone's home screen: a wallpaper band, two big widget blocks, one row of round app icons
            g = w * .07
            p.rect(x0, y0, w, h * .42, "#8fc1e6", line=False)
            p.path(smooth([(x0 - 2, y0 + h * .36), (x0 + w * .4, y0 + h * .26), (x1 + 2, y0 + h * .34), (x1 + 2, y0 + h * .44, 0),
                           (x0 - 2, y0 + h * .44, 0)]), "#6fae7a", line=False)
            p.rect(x0 + g, y0 + h * .12, w - 2 * g, h * .2, "#ffffff", r=w * .08, line=False, opacity=.75)
            p.circle(x0 + g + w * .14, y0 + h * .22, w * .08, "#f2b134", line=False)
            p.rect(x0 + g + w * .3, y0 + h * .18, w * .42, h * .03, "#9aa6b4", r=h * .015, line=False)
            p.rect(x0 + g + w * .3, y0 + h * .24, w * .28, h * .025, "#c3cbd4", r=h * .012, line=False)
            bw = (w - 3 * g) / 2
            p.rect(x0 + g, y0 + h * .48, bw, bw, "#4aa3df", r=w * .08, line=False)
            p.rect(x0 + 2 * g + bw, y0 + h * .48, bw, bw, "#f28a3d", r=w * .08, line=False)
            p.rect(x0 + g * 1.8, y0 + h * .48 + bw * .6, bw * .6, bw * .1, WHITE, r=2, line=False, opacity=.8)
            p.circle(x0 + 2 * g + bw * 1.5, y0 + h * .48 + bw * .5, bw * .25, "#ffe2a0", line=False)
            ys = y0 + h * .5 + bw + g * 1.6
            ir = (w - 5 * g) / 8
            for i, c in enumerate(("#5fbf6a", "#e2574c", "#a77bd6", "#47c1b5")):
                p.circle(x0 + g + ir + i * (2 * ir + g), ys + ir, ir, c, line=False)
        elif kind == "blue":
            p.rect(x0 + w * .12, y0 + h * .2, w * .76, h * .16, "#8fb5e0", line=False)
            p.rect(x0 + w * .12, y0 + h * .46, w * .5, h * .1, "#c2d6ee", line=False)
            p.rect(x0 + w * .12, y0 + h * .64, w * .6, h * .1, "#c2d6ee", line=False)
    if glare_: glare(p, d, box, op)
    return d


def device_screen(p, x, y, w, h, kind="landscape", r=4, bezel=BLACK_P, b=6, sr=None, line=True):
    """a bezel rectangle (x, y, w, h, corner r) with a screen b inside it; returns the screen path"""
    if bezel: p.rect(x, y, w, h, bezel, r=r, line=line)
    sr = max(0, r - b * .6) if sr is None else sr
    d = rect_d(x + b, y + b, w - 2 * b, h - 2 * b, sr)
    screen(p, d, (x + b, y + b, x + w - b, y + h - b), kind)
    p.path(d, "none", line=outline(bezel or SCREEN), width=2)
    return d


# ---- sound ----------------------------------------------------------------------------------------------------------------
def grille(p, d, box, kind="dots", col=None, step=7.0, w=None, base=None, op=1.0, inside=None):
    """a speaker grille inside d: base fill (optional) then one path of holes / slots / weave"""
    x0, y0, x1, y1 = box
    if base: p.path(d, base, line=False)
    col = col or "#1e1f23"
    with p.clip(d):
        if kind == "dots":
            # one path of zero-length round-capped strokes, each row written relative to its first dot (short files)
            rows = []
            j = 0
            y = y0 + step / 2
            while y < y1:
                x = x0 + step / 2 + (step / 2 if j % 2 else 0)
                row = []
                while x < x1:
                    if inside is None or inside(x, y): row.append(x)
                    x += step
                if row:
                    s = "M%s,%sh0" % (f(row[0]), f(y))
                    s += "".join("m%s,0h0" % f(b - a) for a, b in zip(row, row[1:]))
                    rows.append(s)
                y += step * .87; j += 1
            p.stroke("".join(rows), col, w or step * .55, op)
        elif kind in ("slots", "vslots"):
            parts = []
            if kind == "slots":
                y = y0 + step / 2
                while y < y1: parts.append(seg(x0 - 2, y, x1 + 2, y)); y += step
            else:
                x = x0 + step / 2
                while x < x1: parts.append(seg(x, y0 - 2, x, y1 + 2)); x += step
            p.stroke(" ".join(parts), col, w or step * .45, op)
        elif kind == "mesh":
            parts = []
            k = x0 - (y1 - y0)
            while k < x1:
                parts.append(seg(k, y1, k + (y1 - y0), y0)); parts.append(seg(k, y0, k + (y1 - y0), y1)); k += step
            p.stroke(" ".join(parts), col, w or 1.2, op)
        elif kind == "cloth":
            parts = []
            y = y0 + step / 2
            while y < y1: parts.append(seg(x0 - 2, y, x1 + 2, y)); y += step
            x = x0 + step / 2
            while x < x1: parts.append(seg(x, y0 - 2, x, y1 + 2)); x += step
            p.stroke(" ".join(parts), col, w or 1.1, op if op < 1 else .35)


def cone(p, cx, cy, r, fill=BLACK_P, cap=None):
    p.circle(cx, cy, r, shade(fill, .1))
    p.circle(cx, cy, r * .84, shade(fill, -.15), width=2)
    p.circle(cx, cy, r * .3, cap or shade(fill, .2), width=2)
    p.path(arc_d(cx, cy, r * .6, r * .6, 200, 250), "none", line=shade(fill, .35), width=2)
    p.circle(cx - r * .1, cy - r * .1, r * .08, WHITE, line=False, opacity=.5)


# ---- controls -------------------------------------------------------------------------------------------------------------
def knob(p, x, y, r, fill=BLACK_P, ang=-40, ridges=0, mark=None, cap=None):
    if ridges:
        pts = []
        for i in range(ridges * 2):
            a = 2 * math.pi * i / (ridges * 2)
            rr = r * (1.0 if i % 2 == 0 else .9)
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a), 0))
        p.poly(pts, fill)
    else:
        p.circle(x, y, r, fill)
    p.circle(x, y, r * .72, cap or shade(fill, .12), line=False)
    a = math.radians(ang)
    p.stroke(seg(x + r * .15 * math.sin(a), y - r * .15 * math.cos(a), x + r * .66 * math.sin(a), y - r * .66 * math.cos(a)),
             mark or shade(fill, .6), max(1.4, r * .16))
    p.circle(x - r * .3, y - r * .32, max(.8, r * .14), WHITE, line=False, opacity=.5)


def dial_ticks(p, cx, cy, r0, r1, a0, a1, n, col="#3a3a3a", w=1.4, every=0, r2=None):
    """ticks from angle a0 to a1 (degrees, 0 = up, clockwise); every k-th tick runs out to r2"""
    parts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        ro = r2 if (every and r2 and i % every == 0) else r1
        parts.append(seg(cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + ro * math.sin(a), cy - ro * math.cos(a)))
    p.stroke(" ".join(parts), col, w)


def keys(p, x0, y0, nx, ny, kw, kh, gx=3, gy=3, fill=SILVER, r=2, line=True, light=True, width=1.6, skip=()):
    centres, d = [], []
    for j in range(ny):
        for i in range(nx):
            if (i, j) in skip: continue
            x, y = x0 + i * (kw + gx), y0 + j * (kh + gy)
            # (small corners: a short relative path -- a keyboard has a hundred keys)
            d.append(rect_d(x, y, kw, kh, r) if r > 2.5 else "M%s,%sh%sv%sh%sz" % (f(x), f(y), f(kw), f(kh), f(-kw)))
            centres.append((x + kw / 2, y + kh / 2))
    D = " ".join(d)
    p.path(D, fill, line=outline(fill) if line else False, width=width)
    if light and kw > 5:
        p.stroke("".join("M%s,%sh%s" % (f(cx - kw * .3), f(cy - kh * .5 + max(1.6, kh * .2)), f(kw * .6)) for cx, cy in centres),
                 shade(fill, .45), max(1.0, kh * .12), .8)
    return centres


def led(p, x, y, r=3, col=GREEN_LED):
    p.circle(x, y, r, col, line=shade(col, -.45), width=1.4)
    p.circle(x - r * .3, y - r * .3, max(.7, r * .3), WHITE, line=False, opacity=.8)


def cable(p, pts, col=BLACK_P, w=5, t=1.0):
    d = smooth(pts, closed=False, t=t)
    p.tube(d, col, w)
    return d


def coil_cable(p, pts, col=BAKELITE, w=3.5, loops=14, amp=5):
    """a curly cord: loops drawn along the smooth path through pts"""
    # sample the guide path, then add a sideways sine
    P = [(q[0], q[1]) for q in pts]
    segs = []
    tot = 0
    for a, b in zip(P, P[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); segs.append((a, b, L)); tot += L
    n = loops * 6
    out = []
    for i in range(n + 1):
        s = tot * i / n
        for a, b, L in segs:
            if s <= L or (a, b, L) == segs[-1]:
                t = min(1, s / L if L else 0)
                x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                nx, ny = -(b[1] - a[1]) / (L or 1), (b[0] - a[0]) / (L or 1)
                break
            s -= L
        o = amp * math.sin(2 * math.pi * i / 6)
        out.append((x + nx * o + (amp * .6 * math.cos(2 * math.pi * i / 6)) * (b[0] - a[0]) / (L or 1),
                    y + ny * o + (amp * .6 * math.cos(2 * math.pi * i / 6)) * (b[1] - a[1]) / (L or 1)))
    d = smooth(out, closed=False)
    p.tube(d, col, w, width=1.6)
    return d


# ---- parts ------------------------------------------------------------------------------------------------------------------
def lens(p, cx, cy, r, barrel=BLACK_P, glass="#2c3550", rings=2):
    p.circle(cx, cy, r, barrel)
    for i in range(rings):
        p.circle(cx, cy, r * (.86 - i * .1), shade(barrel, .1 + .06 * i), width=1.6)
    p.circle(cx, cy, r * .6, shade(barrel, -.3), width=1.6)
    p.circle(cx, cy, r * .5, glass, line=outline(glass), width=1.6)
    p.circle(cx, cy, r * .3, shade(glass, .18), line=False)
    p.path(oval_d(cx - r * .2, cy - r * .2, r * .14, r * .09, -40), WHITE, line=False, opacity=.85)
    p.circle(cx + r * .22, cy + r * .2, r * .05, WHITE, line=False, opacity=.6)


def reel(p, cx, cy, r, fill=SILVER, tape=None, tape_col="#5a3a2a", holes=3, hub=None):
    """a reel: tape wound to radius `tape` (None: empty) seen through the flange's `holes` windows, hub"""
    if tape: p.circle(cx, cy, tape, tape_col, line=outline(tape_col), width=1.6)
    hole = []
    for i in range(holes):
        a = math.radians(-90 + 360 * i / holes)
        hole.append(oval_d(cx + r * .52 * math.cos(a), cy + r * .52 * math.sin(a), r * .25, r * .25))
    eo(p, oval_d(cx, cy, r, r) + " " + " ".join(hole), fill)
    p.path(arc_d(cx, cy, r * .88, r * .88, 200, 240), "none", line=shade(fill, .45), width=2)
    p.circle(cx, cy, r * .2, hub or shade(fill, -.15), width=2)
    p.circle(cx, cy, r * .07, "#222", line=False)


def disc(p, cx, cy, r, kind="vinyl", label="#d8442f"):
    if kind == "vinyl":
        p.circle(cx, cy, r, "#1f1f23")
        rs = [r * k for k in (.92, .84, .76, .68, .6, .52, .45)]
        p.stroke(" ".join(oval_d(cx, cy, q, q) for q in rs), "#3a3a40", 1.4)
        p.path(arc_d(cx, cy, r * .8, r * .8, 200, 250), "none", line="#8a8a95", width=3)
        p.path(arc_d(cx, cy, r * .8, r * .8, 20, 70), "none", line="#6a6a75", width=2.5)
        p.circle(cx, cy, r * .34, label, line=outline(label), width=1.6)
        p.circle(cx, cy, r * .22, shade(label, .2), line=False)
        p.circle(cx, cy, r * .04 + 1, "#f4f1ea", line=False)
    else:
        p.circle(cx, cy, r, "#d9dee4", line="#7c8794")
        with p.clip(oval_d(cx, cy, r, r)):
            for (a0, a1, c) in ((205, 228, "#f2b8dc"), (228, 250, "#b8dcf4"), (25, 48, "#f4e7a2"), (48, 70, "#bfeec6")):
                p.path(poly([(cx, cy), (cx + 2 * r * math.cos(math.radians(a0)), cy + 2 * r * math.sin(math.radians(a0))),
                             (cx + 2 * r * math.cos(math.radians(a1)), cy + 2 * r * math.sin(math.radians(a1)))]), c, line=False, opacity=.6)
        p.stroke(oval_d(cx, cy, r * .93, r * .93) + oval_d(cx, cy, r * .4, r * .4), "#b4bcc6", 1.2)
        p.circle(cx, cy, r * .3, "#e6eaee", line="#7c8794", width=1.6)
        p.circle(cx, cy, r * .2, "#c3cad2", line=False)
        p.circle(cx, cy, r * .1, "#f4f1ea", line="#7c8794", width=1.6)


def antenna(p, x0, y0, x1, y1, w=4, col=CHROME, segs=3):
    L = math.hypot(x1 - x0, y1 - y0)
    for i in range(segs):
        a, b = i / segs, (i + 1) / segs
        ww = w * (1 - i * .22)
        p.tube(seg(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b), col, ww, width=1.6)
    p.circle(x1, y1, w * .75, col, width=1.6)


def rbox(p, x, y, w, h, dx, dy, fill, r=8, top=None, side=None, line=True):
    """a device box in 3/4: top and right side as one rounded silhouette, then the front, corners rounded by r"""
    top = top or shade(fill, .15); side = side or shade(fill, -.2)
    k = r * .3
    whole = rpoly_d([(x + k, y + k), (x + dx, y - dy), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w - k, y + h - k)], r * .7)
    p.path(whole, side, line=line)
    td = rpoly_d([(x + k, y + k), (x + dx, y - dy), (x + w + dx, y - dy), (x + w - k, y + k)], [r * .7, r * .7, 0, r * .7])
    with p.clip(whole):
        p.path(td, top, line=line)
    if line: p.path(whole, "none", line=outline(side) if line is True else line)
    fd = rect_d(x, y, w, h, r)
    p.path(fd, fill, line=line)
    return fd, td, whole
