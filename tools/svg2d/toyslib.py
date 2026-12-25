"""toyslib.py -- shared parts for 2D pictures of toys, games and sports gear (core.py's look).

  face(p, cx, cy, r, skin, ...)             a toy's round face: dot or button eyes, a smile, rosy cheeks, optional hair
  gore_d(cx, cy, r, l0, l1)                 a ball's gore (the strip between two meridians at longitudes l0..l1,
                                            -90..90 degrees, poles at the top and bottom) -- beach balls, panels
  ball(p, cx, cy, r, kind, rot=0)           a sports ball by its real seams: football (pentagons + hexagon seams),
                                            basketball (ribs), volleyball (three panel groups), tennis (the S seam),
                                            baseball (red stitched curves), beach (coloured gores); returns its path
  rugby(p, cx, cy, L, h, rot)               a rugby ball (pointed oval, four seams, the lace)
  star_d(cx, cy, R, r, n=5, rot=0)          a star
  pip_pts(n, cx, cy, s)                     the pip centres of a die face showing n (1..6) on a square of half size s
  pips(p, pts, r, col)                      round pips (zero-length strokes)
  die(p, x, y, s, dx, dy, fill, nums)       a 3/4 die: rounded front, top, side, pips on all three (mapped faces)
  checker(p, Q, n, m, c0, c1)               an n x m board of cells in the quadrilateral Q (householdlib.quad_pt order)
  grid_q(p, Q, n, m, col, w)                grid lines in a quadrilateral (a go board)
  quad_oval(Q, u, v, ru, rv)                an ellipse path centred at (u, v) in Q, ru/rv in cell units (a counter)
  counter(p, Q, u, v, ru, fill, h)          a round piece lying on a board: its edge then its top
  string_bed(p, d, box, step, col, ang=0)   crossed strings clipped to d (rackets)
  wood_wheel(p, cx, cy, r, fill)            a toy's wooden wheel: disc, hub, axle peg
  cord(p, pts, col, w)                      a thin cord through points (no outline when thin)
  glint(p, cx, cy, rx, ry, rot)             a white highlight oval
"""
import math
from contextlib import contextmanager
from core import GROUND, shade, smooth, poly, f, rect_d, oval_d, outline, mix, STROKE
from householdlib import quad_pt, dots_d
from vehiclelib import _defpath, _use, _ClipUse

SKIN, SKIN_D = "#f4c9a2", "#e0a57c"
CHEEK = "#ec8f86"
WHITE, BLACK = "#ffffff", "#2b2a2e"
RED, BLUE, YELLOW, GREEN, ORANGE, PURPLE = "#d6392f", "#2f6fc0", "#f2c12e", "#3f9a4f", "#ee7f22", "#7c4fa8"
WOOD, WOOD_D, WOOD_L = "#c88f55", "#8f5a2d", "#e2b682"
GOLD, SILVER, BRONZE = "#e2b33a", "#c7ced6", "#c07a3e"
LEATHER = "#9a5a32"
FELT = "#2f7a4a"


def glint(p, cx, cy, rx, ry, rot=-35, op=.7):
    p.oval(cx, cy, rx, ry, WHITE, rot=rot, line=False, opacity=op)


def face(p, cx, cy, r, skin=SKIN, eyes="dot", cheeks=True, mouth="smile", eye_col=BLACK, mouth_col=None, s=1.0):
    """features only (the head is the caller's); s scales the features"""
    ex, ey = r * .36 * s, r * .08
    if eyes == "dot":
        p.circle(cx - ex, cy - ey, r * .1 * s, eye_col, line=False)
        p.circle(cx + ex, cy - ey, r * .1 * s, eye_col, line=False)
        p.circle(cx - ex + r * .035, cy - ey - r * .04, max(1, r * .03), WHITE, line=False)
        p.circle(cx + ex + r * .035, cy - ey - r * .04, max(1, r * .03), WHITE, line=False)
    elif eyes == "button":
        for sx in (-1, 1):
            p.circle(cx + sx * ex, cy - ey, r * .13 * s, eye_col, line=outline(eye_col), width=1.5)
            p.stroke("M%s,%sh0M%s,%sh0" % (f(cx + sx * ex - r * .04), f(cy - ey), f(cx + sx * ex + r * .04), f(cy - ey)), shade(eye_col, .4), 2)
    elif eyes == "cross":
        for sx in (-1, 1):
            x, y, k = cx + sx * ex, cy - ey, r * .09 * s
            p.stroke("M%s,%s L%s,%s M%s,%s L%s,%s" % (f(x - k), f(y - k), f(x + k), f(y + k), f(x - k), f(y + k), f(x + k), f(y - k)), eye_col, 2.2)
    elif eyes == "lash":
        for sx in (-1, 1):
            x, y = cx + sx * ex, cy - ey
            p.oval(x, y, r * .1 * s, r * .13 * s, eye_col, line=False)
            p.circle(x + r * .03, y - r * .05, max(1, r * .035), WHITE, line=False)
            p.stroke("M%s,%s l%s,%s" % (f(x + sx * r * .08), f(y - r * .1), f(sx * r * .07), f(-r * .06)), eye_col, 1.6)
    if cheeks:
        for sx in (-1, 1):
            p.oval(cx + sx * r * .55, cy + r * .2, r * .14, r * .09, CHEEK, line=False, opacity=.75)
    mc = mouth_col or shade(skin, -.55)
    if mouth == "smile":
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - r * .2 * s), f(cy + r * .3), f(cx), f(cy + r * .48), f(cx + r * .2 * s), f(cy + r * .3)), mc, max(1.6, r * .06))
    elif mouth == "o":
        p.oval(cx, cy + r * .36, r * .08, r * .1, "#b8404a", line=False)
    elif mouth == "stitch":
        p.stroke("M%s,%s Q%s,%s %s,%s" % (f(cx - r * .22), f(cy + r * .3), f(cx), f(cy + r * .46), f(cx + r * .22), f(cy + r * .3)), mc, 1.6)
        for t in (-.15, 0, .15):
            p.stroke("M%s,%s v%s" % (f(cx + r * t), f(cy + r * (.33 + .1 * (1 - abs(t) * 4))), f(r * .1)), mc, 1.4)


# ---- balls ------------------------------------------------------------------------------------------------------------
def gore_d(cx, cy, r, l0, l1):
    """the strip between meridians at longitudes l0 < l1 (degrees, -90 left limb .. 90 right limb)"""
    def x(l): return r * math.sin(math.radians(l))
    def arc(l, down):
        rx = abs(x(l))
        if down: sweep = 1 if x(l) >= 0 else 0
        else: sweep = 0 if x(l) >= 0 else 1
        return "A%s,%s 0 0 %d %s,%s" % (f(max(rx, .01)), f(r), sweep, f(cx), f(cy + r if down else cy - r))
    return "M%s,%s %s %s Z" % (f(cx), f(cy - r), arc(l0, True), arc(l1, False))


def _sph(cx, cy, r, lat, lon, rot=0.0):
    """screen point of (lat, lon) on a sphere (visible half: lon in -90..90), the whole turned by rot degrees"""
    la, lo = math.radians(lat), math.radians(lon)
    x, y = r * math.cos(la) * math.sin(lo), -r * math.sin(la)
    a = math.radians(rot)
    return cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)


def _proj(cx, cy, r, v):
    """screen point of the unit vector v = (x right, y up, z toward the viewer)"""
    return cx + r * v[0], cy - r * v[1]


def _rotv(v, ax, ay):
    x, y, z = v
    c, s = math.cos(ax), math.sin(ax)
    y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(ay), math.sin(ay)
    x, z = x * c + z * s, -x * s + z * c
    return x, y, z


def _norm(v):
    L = math.sqrt(sum(c * c for c in v)) or 1
    return tuple(c / L for c in v)


_ICO = None


def _icosa():
    global _ICO
    if _ICO: return _ICO
    t = (1 + 5 ** .5) / 2
    V = [_norm(v) for v in [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
                            (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]]
    E = [(i, j) for i in range(12) for j in range(i + 1, 12)
         if abs(sum(a * b for a, b in zip(V[i], V[j])) - 1 / 5 ** .5) < 1e-6]
    _ICO = V, E
    return _ICO


def football(p, cx, cy, r, white=WHITE, black="#2b2b30", ax=.35, ay=.3):
    """a truncated icosahedron: 12 black pentagons on the icosahedron's vertices, the seams (its edges) projected"""
    V, E = _icosa()
    R = [_rotv(v, ax, ay) for v in V]
    body = oval_d(cx, cy, r, r)
    p.path(body, white, line=outline("#9aa3ad"))
    with p.clip(body):
        # the pentagons: around each vertex, the 5 points 1/3 of the way to its neighbours
        nb = {i: [j for a, b in E for i2, j in ((a, b), (b, a)) if i2 == i] for i in range(12)}
        seams = []
        for i in range(12):
            if R[i][2] < -.35: continue
            pts3 = [_norm(tuple(R[i][k] * 2 / 3 + R[j][k] / 3 for k in range(3))) for j in nb[i]]
            # order them round the vertex
            c = R[i]
            ref = pts3[0]
            def ang(q):
                u = tuple(ref[k] - c[k] * sum(ref[m] * c[m] for m in range(3)) for k in range(3))
                w = (c[1] * u[2] - c[2] * u[1], c[2] * u[0] - c[0] * u[2], c[0] * u[1] - c[1] * u[0])
                qq = tuple(q[k] - c[k] * sum(q[m] * c[m] for m in range(3)) for k in range(3))
                return math.atan2(sum(qq[k] * w[k] for k in range(3)), sum(qq[k] * u[k] for k in range(3)))
            pts3.sort(key=ang)
            pts = [_proj(cx, cy, r, q) for q in pts3]
            p.path(poly(pts), black if R[i][2] > -.1 else black, line=False)
            # seams from each pentagon corner outward (hexagon edges) toward the neighbour pentagons
            for q in pts3:
                for j in nb[i]:
                    pass
        # hexagon seams: each icosahedron edge i-j gives a seam between the points 1/3 and 2/3 along it, and each face's
        # corner points join -- draw the truncated edges (between neighbouring 1/3 points round each vertex) + edge thirds
        lines = []
        for a, b in E:
            A, B = R[a], R[b]
            p1 = _norm(tuple(A[k] * 2 / 3 + B[k] / 3 for k in range(3)))
            p2 = _norm(tuple(A[k] / 3 + B[k] * 2 / 3 for k in range(3)))
            if p1[2] > -.05 and p2[2] > -.05:
                (x1, y1), (x2, y2) = _proj(cx, cy, r, p1), _proj(cx, cy, r, p2)
                lines.append("M%s,%s L%s,%s" % (f(x1), f(y1), f(x2), f(y2)))
        p.stroke(" ".join(lines), "#4a4e55", 1.8)
        p.path(smooth([(cx + r * .2, cy + r * 1.2), (cx + r * 1.1, cy + r * .2), (cx + r * 1.2, cy + r * 1.2)]), "#9aa3ad", line=False, opacity=.28)
        glint(p, cx - r * .45, cy - r * .5, r * .16, r * .09, op=.55)
    p.path(body, "none", line=outline("#9aa3ad"))
    return body


def volleyball(p, cx, cy, r, cols=None, ax=.55, ay=.62, rot=0):
    """18 panels: each face of an inscribed cube split into three strips, the strips of neighbouring faces at right
    angles (the real ball's layout); the hidden half is cut at the rim"""
    cols = cols or [WHITE, "#f2c62e", "#2f63b8"]
    seam = "#5a6575"
    body = oval_d(cx, cy, r, r)
    p.path(body, WHITE, line=outline("#7f8a99"))
    a2 = math.radians(rot)
    panels = []
    for axis in range(3):
        for sign in (1, -1):
            for k in range(3):
                a, b = -1 + 2 * k / 3, -1 + 2 * (k + 1) / 3
                def P(u, w):
                    v = [0.0, 0.0, 0.0]; v[axis] = sign; v[(axis + 1) % 3] = u; v[(axis + 2) % 3] = w
                    return _rotv(_norm(v), ax, ay)
                n = 8
                pts = ([P(a + (b - a) * i / n, -1) for i in range(n)] + [P(b, -1 + 2 * i / n) for i in range(n)] +
                       [P(b - (b - a) * i / n, 1) for i in range(n)] + [P(a, 1 - 2 * i / n) for i in range(n)])
                cz = sum(q[2] for q in pts) / len(pts)
                if max(q[2] for q in pts) <= 0: continue
                scr = []
                for x, y, z in pts:
                    if z < 0:
                        L = math.hypot(x, y) or 1; x, y = x / L, y / L
                    X, Y = x * r, -y * r
                    scr.append((cx + X * math.cos(a2) - Y * math.sin(a2), cy + X * math.sin(a2) + Y * math.cos(a2)))
                panels.append((cz, poly(scr), cols[(k + axis + (sign < 0)) % 3]))
    with p.clip(body):
        for cz, d, c in sorted(panels):
            p.path(d, c, line=seam, width=1.6)
        p.path(smooth([(cx + r * .1, cy + r * 1.3), (cx + r * 1.2, cy + r * .1), (cx + r * 1.3, cy + r * 1.3)]), "#5a6575", line=False, opacity=.16)
        glint(p, cx - r * .45, cy - r * .5, r * .15, r * .08, op=.6)
    p.path(body, "none", line=outline("#7f8a99"))
    return body


def ball(p, cx, cy, r, kind="beach", rot=0, cols=None):
    if kind == "football":
        return football(p, cx, cy, r)
    if kind == "basketball":
        c = "#e0782c"
        body = oval_d(cx, cy, r, r)
        p.path(body, c)
        with p.clip(body):
            p.path(smooth([(cx + r * .1, cy + r * 1.3), (cx + r * 1.2, cy + r * .1), (cx + r * 1.3, cy + r * 1.3)]), shade(c, -.15), line=False)
            rib = outline(c)
            with p.group("rotate(%s %s %s)" % (f(rot), f(cx), f(cy))):
                d = ("M%s,%s Q%s,%s %s,%s " % (f(cx - r), f(cy), f(cx), f(cy + r * .08), f(cx + r), f(cy)) +
                     "M%s,%s Q%s,%s %s,%s " % (f(cx), f(cy - r), f(cx - r * .08), f(cy), f(cx), f(cy + r)) +
                     "M%s,%s Q%s,%s %s,%s " % (f(cx - r * .62), f(cy - r * .78), f(cx - r * .2), f(cy), f(cx - r * .62), f(cy + r * .78)) +
                     "M%s,%s Q%s,%s %s,%s" % (f(cx + r * .62), f(cy - r * .78), f(cx + r * .2), f(cy), f(cx + r * .62), f(cy + r * .78)))
                p.stroke(d, rib, max(2.4, r * .05))
            glint(p, cx - r * .45, cy - r * .5, r * .14, r * .08, op=.4)
        p.path(body, "none", line=outline(c))
        return body
    if kind == "volleyball":
        return volleyball(p, cx, cy, r, cols=cols, rot=rot)
    if kind == "tennis":
        c = "#d6e03a"
        body = oval_d(cx, cy, r, r)
        p.path(body, c, line=outline("#8a9a20"))
        with p.clip(body):
            p.path(smooth([(cx + r * .1, cy + r * 1.3), (cx + r * 1.2, cy + r * .1), (cx + r * 1.3, cy + r * 1.3)]), shade(c, -.14), line=False)
            with p.group("rotate(%s %s %s)" % (f(rot), f(cx), f(cy))):
                d = smooth([(cx - r * 1.1, cy - r * .55), (cx - r * .55, cy - r * .25), (cx - r * .2, cy - r * .6), (cx + r * .2, cy - r * .95)], closed=False)
                d2 = smooth([(cx + r * 1.1, cy + r * .55), (cx + r * .55, cy + r * .25), (cx + r * .2, cy + r * .6), (cx - r * .2, cy + r * .95)], closed=False)
                for dd in (d, d2):
                    p.stroke(dd, "#f6f6ee", max(2.6, r * .12))
            glint(p, cx - r * .4, cy - r * .1, r * .14, r * .08, op=.45)
        p.path(body, "none", line=outline("#8a9a20"))
        return body
    if kind == "baseball":
        c = "#f6f2e8"
        body = oval_d(cx, cy, r, r)
        p.path(body, c, line=outline("#a49a86"))
        red = "#cf3a32"
        with p.clip(body):
            p.path(smooth([(cx + r * .1, cy + r * 1.3), (cx + r * 1.2, cy + r * .1), (cx + r * 1.3, cy + r * 1.3)]), shade(c, -.1), line=False)
            with p.group("rotate(%s %s %s)" % (f(rot), f(cx), f(cy))):
                for sx in (-1, 1):
                    pts = [(cx + sx * r * .95, cy - r * .62), (cx + sx * r * .55, cy - r * .3), (cx + sx * r * .48, cy),
                           (cx + sx * r * .55, cy + r * .3), (cx + sx * r * .95, cy + r * .62)]
                    p.stroke(smooth(pts, closed=False), shade(red, .2), 1.4)
                    # the stitches: short ticks across the seam, angled like a chevron
                    st = []
                    for i in range(9):
                        t = -.85 + i * .21
                        y = cy + r * t * .72
                        x = cx + sx * r * (.48 + .5 * (t * .72) ** 2 * 1.5)
                        st.append("M%s,%s l%s,%s M%s,%s l%s,%s" % (f(x), f(y), f(-sx * r * .12), f(-r * .06), f(x), f(y), f(sx * r * .12), f(-r * .06)))
                    p.stroke(" ".join(st), red, 1.8)
        p.path(body, "none", line=outline("#a49a86"))
        return body
    # beach ball: six gores of colour round the pole, white caps
    cols = cols or [RED, WHITE, BLUE, WHITE, YELLOW, WHITE]
    body = oval_d(cx, cy, r, r)
    with p.group("rotate(%s %s %s)" % (f(rot), f(cx), f(cy))):
        p.path(body, WHITE, line=outline("#7f8a99"))
        with p.clip(body):
            n = len(cols)
            ls = [-90 + 180 * i / 3 for i in range(4)]
            # three visible gores front, coloured; the edges show white
            edges = [-90, -50, -15, 20, 55, 90]
            for i in range(len(edges) - 1):
                c = cols[i % len(cols)]
                p.path(gore_d(cx, cy, r, edges[i], edges[i + 1]), c, line=False)
            p.stroke(" ".join(gore_d(cx, cy, r, edges[i], edges[i + 1]) for i in range(len(edges) - 1)), "#00000033", 1.2)
            p.oval(cx, cy - r * .98, r * .2, r * .07, WHITE, line=outline("#7f8a99"), width=1.6)
            p.path(smooth([(cx + r * .1, cy + r * 1.3), (cx + r * 1.2, cy + r * .1), (cx + r * 1.3, cy + r * 1.3)]), "#000", line=False, opacity=.1)
            glint(p, cx - r * .45, cy - r * .45, r * .17, r * .09, op=.65)
        p.path(body, "none", line=outline("#7f8a99"))
    return body


def rugby(p, cx, cy, L, h, rot=-20, col="#f4f1ea", band="#c8302c", band2="#2f5fae"):
    """a rugby ball: a long ellipsoid with blunt ends, four panels (two seams show), printed bands near the ends"""
    with p.group("rotate(%s %s %s)" % (f(rot), f(cx), f(cy))):
        e = L * .5
        d = smooth([(cx - e, cy), (cx - e * .72, cy - h * .36), (cx - e * .3, cy - h * .5), (cx + e * .3, cy - h * .5), (cx + e * .72, cy - h * .36),
                    (cx + e, cy), (cx + e * .72, cy + h * .36), (cx + e * .3, cy + h * .5), (cx - e * .3, cy + h * .5), (cx - e * .72, cy + h * .36)], t=.85)
        ln = outline("#8f8a80")
        p.path(d, col, line=ln)
        with p.clip(d):
            for sx in (-1, 1):
                for k, c in ((.62, band), (.7, band2)):
                    x = cx + sx * e * k
                    p.path(smooth([(x - 6, cy - h), (x + 6, cy - h), (x + 6 - sx * 8, cy), (x + 6, cy + h), (x - 6, cy + h), (x - 6 - sx * 8, cy)], t=.9), c, line=False)
            for k in (-.18, .18):
                p.stroke(smooth([(cx - e, cy), (cx - e * .5, cy + h * k * 1.2), (cx, cy + h * k * 1.45), (cx + e * .5, cy + h * k * 1.2), (cx + e, cy)],
                                closed=False), "#8f8a80", 1.8)
            p.path(smooth([(cx - L, cy + h * .18), (cx, cy + h * .26), (cx + L, cy + h * .18), (cx + L, cy + h), (cx - L, cy + h)]), "#5a5040", line=False,
                   opacity=.14)
            glint(p, cx - e * .3, cy - h * .3, L * .12, h * .06, rot=-4, op=.7)
        p.path(d, "none", line=ln)
    return d


# ---- stars, pips, dice, boards ----------------------------------------------------------------------------------------
def star_d(cx, cy, R, r, n=5, rot=0):
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + 180 * i / n)
        rr = R if i % 2 == 0 else r
        pts.append((cx + rr * math.sin(a), cy - rr * math.cos(a)))
    return poly(pts)


_PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
         5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)]}


def pip_uv(n):
    """pip positions of a face showing n in face units -1..1"""
    return [(u * .55, v * .55) for u, v in _PIPS[n]] if n else []


def pip_pts(n, cx, cy, s):
    return [(cx + u * s, cy + v * s) for u, v in pip_uv(n)]


def pips(p, pts, r, col=BLACK):
    if pts: p.stroke(dots_d(pts), col, 2 * r)


def die(p, x, y, s, dx, dy, fill=WHITE, nums=(5, 1, 3), pip=BLACK, r=9, one=None):
    """a die in 3/4: front (x, y, s, s), top and right side receding by (dx, -dy); nums: (front, top, side)"""
    side, top = shade(fill, -.18), shade(fill, .06) if fill != WHITE else "#f2f3f5"
    if fill == WHITE: side = "#d5d9df"
    k = r * .55
    whole = poly([(x, y), (x + dx, y - dy), (x + s + dx, y - dy), (x + s + dx, y + s - dy), (x + s, y + s), (x, y + s)])
    from householdlib import rpoly_d
    whole = rpoly_d([(x, y + k), (x + dx, y - dy), (x + s + dx, y - dy), (x + s + dx, y + s - dy), (x + s, y + s), (x, y + s)], r * .8)
    ln = outline(side)
    p.path(whole, side, line=ln)
    td = poly([(x, y), (x + dx, y - dy), (x + s + dx, y - dy), (x + s, y)])
    with p.clip(whole):
        p.path(rpoly_d([(x, y), (x + dx, y - dy), (x + s + dx, y - dy), (x + s, y)], [r * .8, r * .8, r * .8, 0]), top, line=ln)
    p.path(whole, "none", line=ln)
    fd = rect_d(x, y, s, s, r)
    p.path(fd, fill, line=ln)
    fr, tp, sd = nums
    pr = s * .085
    pips(p, pip_pts(fr, x + s / 2, y + s / 2, s / 2), pr, (one or pip) if fr == 1 else pip)
    if fr == 1 and one:
        pass
    # top face: u along x, v going back
    Q = [(x, y), (x + s, y), (x + s + dx, y - dy), (x + dx, y - dy)]
    tops = [quad_pt(Q, .5 + u / 2, .5 - v / 2) for u, v in pip_uv(tp)]
    for (px, py) in tops:
        p.oval(px, py, pr * .95, pr * .95 * max(.35, dy / s), shade(pip, .1), rot=-math.degrees(math.atan2(dy, dx)) * 0, line=False)
    Q2 = [(x + s, y + s), (x + s + dx, y + s - dy), (x + s + dx, y - dy), (x + s, y)]
    for u, v in pip_uv(sd):
        px, py = quad_pt(Q2, .5 + u / 2, .5 - v / 2)
        p.oval(px, py, pr * .95 * max(.35, dx / s), pr * .95, shade(pip, .1), line=False)
    return fd


def checker(p, Q, n, m, c0, c1, line=None):
    from householdlib import quad_cell
    p.path(poly(Q), c0, line=False)
    p.path(" ".join(quad_cell(Q, i / n, j / m, (i + 1) / n, (j + 1) / m) for i in range(n) for j in range(m) if (i + j) % 2), c1, line=False)


def grid_q(p, Q, n, m, col, w=1.4, inset=0.0):
    parts = []
    for i in range(n + 1):
        u = inset + (1 - 2 * inset) * i / n
        (x0, y0), (x1, y1) = quad_pt(Q, u, inset), quad_pt(Q, u, 1 - inset)
        parts.append("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1)))
    for j in range(m + 1):
        v = inset + (1 - 2 * inset) * j / m
        (x0, y0), (x1, y1) = quad_pt(Q, inset, v), quad_pt(Q, 1 - inset, v)
        parts.append("M%s,%s L%s,%s" % (f(x0), f(y0), f(x1), f(y1)))
    p.stroke(" ".join(parts), col, w)


@contextmanager
def shaded(p, d, fill, line=True, width=STROKE):
    """the path d defined once: filled, the body inside drawn clipped to it, then outlined (one copy of d, not three)"""
    pid = _defpath(p, d)
    _use(p, pid, fill, line=False)
    with _ClipUse(p, pid):
        yield
    _use(p, pid, "none", line=outline(fill) if line is True else line, width=width)


def symbol(p, key, draw, x=0.0, y=0.0):
    """a part drawn once into <defs> (draw() draws it round the origin) and placed by <use> at (x, y) -- for the many
    equal pieces of a board"""
    cache = p.__dict__.setdefault("_syms", {})
    if key not in cache:
        save, p.out = p.out, []
        draw()
        p._id += 1; sid = "s%d" % p._id
        p.defs.append('<g id="%s">%s</g>' % (sid, "".join(p.out)))
        p.out = save
        cache[key] = sid
    p.out.append('<use href="#%s" x="%s" y="%s"/>' % (cache[key], f(x), f(y)))


def counter(p, Q, u, v, ru, fill, h=4, rv=None, line=True, ring=None):
    """a round flat piece lying on the board at (u, v); ru its radius in board-width units (drawn as a shared symbol);
    ring: the colour of an inner groove on its top"""
    cx, cy = quad_pt(Q, u, v)
    (ax, ay), (bx, by) = quad_pt(Q, u - ru, v), quad_pt(Q, u + ru, v)
    rx = round(math.hypot(bx - ax, by - ay))/ 2
    (qx, qy), (wx, wy) = quad_pt(Q, u, v - ru), quad_pt(Q, u, v + ru)
    ry = rv or round(math.hypot(wx - qx, wy - qy)) / 2
    h = round(h * 2) / 2
    def draw():
        if h:
            edge = smooth([(-rx, -h, 0), (-rx, 0, 0), (-rx * .7, ry * .7), (0, ry), (rx * .7, ry * .7), (rx, 0, 0), (rx, -h, 0)])
            p.path(edge, shade(fill, -.25), width=2)
        p.oval(0, -h, rx, ry, fill, width=2)
        if ring: p.oval(0, -h, rx * .6, ry * .6, "none", line=ring, width=1.4)
    symbol(p, ("counter", rx, ry, h, fill, ring), draw, cx, cy)
    return cx, cy - h, rx, ry


def string_bed(p, d, box, step, col="#f1efe6", w=1.4, ang=0, op=.95):
    x0, y0, x1, y1 = box
    parts = []
    x = x0
    while x <= x1:
        parts.append("M%s,%s V%s" % (f(x), f(y0), f(y1))); x += step
    y = y0
    while y <= y1:
        parts.append("M%s,%s H%s" % (f(x0), f(y), f(x1))); y += step
    with p.clip(d):
        p.stroke(" ".join(parts), col, w, op)


def wood_wheel(p, cx, cy, r, fill="#d23f31", hub=WOOD_L):
    p.circle(cx, cy, r, fill)
    p.circle(cx, cy, r * .62, shade(fill, -.12), line=False)
    p.circle(cx, cy, r * .3, hub, width=2)
    p.circle(cx - r * .08, cy - r * .08, r * .1, shade(hub, .4), line=False)


def cord(p, pts, col, w=2.0, t=1.0, line=False):
    d = smooth(pts, closed=False, t=t)
    if line: p.tube(d, col, w, width=1.2)
    else: p.stroke(d, col, w)
    return d
