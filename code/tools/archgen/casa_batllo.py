#!/usr/bin/env python3
"""CASA BATLLO, Passeig de Gracia 43, Barcelona (a house of 1877, made over by Antoni Gaudi for Josep Batllo, 1904-06).   python3 code/tools/archgen/casa_batllo.py

THE FRAME: +z THE STREET, y 0 the pavement. Masonry with pena_kit's Walls, tracery-like tubes and lathes from aachen_kit.
KNOWN: one plot of the Eixample between party walls, some 14.5 m wide and 32 m high to the cross; ground floor, noble floor, four floors, loft and roof; the stair round a
well tiled from white to deep blue, its windows larger downward; the family's own stair to the noble floor; the loft on parabolic arches; four groups of chimneys; the terrace of
the noble floor behind.   ESTIMATED: the storeys' heights, the 21 m of depth, the rooms' partitions, where each window and mask stands.
NOT BUILT: the mezzanine, the lift in the well, the bedrooms' doors and furniture, the neighbours (Casa Amatller)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aachen_kit import PI, SITE, M3, Buf, Walls, Yard, circle, ellipsoid, facing, r4, slab, tube
from kit import Doc, index_add, write_json
from pena_kit import Frame, earclip
from rooms import House, Q

RISE = .174; FL = [16, 14, 10, 10, 10, 9, 9]                             # the steps of each storey's two flights
L = [.15]
for n in FL: L.append(L[-1] + 2 * n * RISE)                              # the floors: ground, noble, second to fifth, loft, roof
X, ZS, ZR, XI = 7.25, 11.0, -11.0, 6.9                                   # the plot's half width, the street's and the garden's wall; the party walls' inner face
ZE = -18.0                                                               # the end of the ground floor, under the noble floor's terrace
SX, SZ0, SZ1 = 2.7, -4.6, 2.4                                            # the stair and its well
rect = lambda a, c, b, d: [(a, c), (b, c), (b, d), (a, d)]
ROOMS = {"hall": (-XI, 2.7, XI, 4.4), "street west": (-XI, 4.7, -3.55, 10.4), "street middle": (-3.35, 4.7, 3.35, 10.4), "street east": (3.55, 4.7, XI, 10.4), "side west": (-XI, SZ0, -3.0, SZ1), "side east": (3.0, SZ0, XI, SZ1),
         "garden west": (-XI, -10.55, -.12, -4.9), "garden east": (.12, -10.55, XI, -4.9)}
wave = lambda x, y: .16 * math.sin(.9 * x + .25 * y + 1) + .11 * math.sin(.75 * y - .55 * x)      # (how the front ripples)
WIN = [(k, x) for k in (2, 3, 4) for x in (-5.2, -1.75, 1.75, 5.2)] + [(5, x) for x in (-1.75, 1.75)]
WW, WH = 1.35, 2.35                                                      # a window of the front
SPIRAL = (4.95, -1.1)                                                    # the family's stair


def masonry(W):
    out = rect(-X, ZR, X, ZS); W.ring(out, 0, L[7], "party wall", skip=(0, 2)); W.ring(out, 0, L[6], "backing", skip=(0, 1, 3)); W.ring(out, L[1], L[7], "garden wall", skip=(1, 2, 3))
    W.ring(rect(-X, ZE, X, ZR), 0, L[1], "party wall", skip=(2,)); W.ring(rect(-XI, ZE + .4, XI, ZR - .2), L[0], L[1] - .3, "room wall", out=False)
    core = rect(-SX, SZ0, SX, SZ1); W.ring(core, L[0], L[7] + 2.4, "well 7", out=False, bands=[(L[i + 1] - .2, f"well {i}") for i in range(7)]); W.ring(rect(-SX - .25, SZ0 - .25, SX + .25, SZ1 + .25), L[7] - .1, L[7] + 2.4, "garden wall")
    for k in range(7):
        y, top = L[k], L[k + 1] - .3
        for n, (x0, z0, x1, z1) in ROOMS.items():
            if k == 6 and n == "street west": z1 = 6.9                    # (the lumber room behind the tower)
            if k < 6 or n not in ("street middle", "street east"): W.ring(rect(x0, z0, x1, z1), y, top, "noble wall" if k == 1 else "loft wall" if k == 6 else "room wall", out=False)
        D = lambda x, z, d, w=1.1, h=2.3, prof="seg", reach=.5, **kw: W.op((x, z), d, w, y, y + h, prof, reach=(reach, reach), role="door frame", floor=y, **kw)
        D(-1.3, SZ1 + .15, (0, 1), 1.3)
        for s in (1, -1): D(s * 5, (SZ1 + 2.7) / 2, (0, 1)); D(s * 5, SZ0 - .15, (0, 1))
        D(0, -7.7, (1, 0), 1.6); D(-5.2, 4.55, (0, 1))
        if k < 6:
            for x in (0, 5.2): D(x, 4.55, (0, 1), 2.6 if k == 1 and x == 0 else 1.1)
            for s in (1, -1): D(s * 3.45, 7.5, (1, 0), 2.4 if k == 1 else 1.0, 2.6 if k == 1 else 2.3)
        for s in (1, -1):                                                 # (the well's windows, smaller the higher they are, and the garden front's doors)
            h = 2.5 - .25 * k
            if s > 0: W.op((SX + .15, -1.1), (1, 0), 1.9 - .15 * k, y + .9, y + .9 + h * .6, "seg", reach=(.5, .5), role="door frame", dress=[sash])
            if k < 6 and k != 1: W.op((s * 3.4, ZR + .2), (0, -1), 1.9, y, y + 2.35, "seg", reach=(.5, .5), role="door frame", floor=y, **({} if k == 0 else {"dress": [lambda Y, o: lights(Y, o, True)]}))
    for x in (-5.2, -1.9, 1.9, 5.2): W.op((x, ZR + .2), (0, -1), 1.8, L[1], L[1] + 2.9, "seg", reach=(.5, .5), role="door frame", floor=L[1])
    W.op((-1.3, SZ1 + .12), (0, 1), 1.1, L[7], L[7] + 2.0, "flat", reach=(.5, .5), role="door frame", floor=L[7], door="oak")
    W.faces.append(((-X, 7.15), (-3.2, 7.15), (0, 1), L[6], L[7] + .9, "garden wall", (), [])); W.op((-6.3, 7.02), (0, 1), .9, L[6], L[6] + 2.0, "flat", reach=(.4, .4), role="door frame", floor=L[6])
    # the street front: the five openings between the feet, the gallery, the windows over it
    for x, w, door in STREET: W.op((x, ZS - .3), (0, 1), w, L[0] if door else .7, 3.3, "seg", reach=(.6, .6), role="stone", floor=L[0], dress=[] if door else [sash])
    for x, w, h in GALLERY: W.op((x, ZS - .3), (0, 1), w * .96, L[1] + .55, L[1] + .55 + h * .78, "seg", reach=(.6, .6), role="stone", dress=[gallery_sash])
    for k, x in WIN: W.op((x, ZS - .3), (0, 1), WW, L[k] + (.0 if (k, x) in MASKS else .5), L[k] + WH, "seg", reach=(.6, .6), role="stone", floor=L[k] if (k, x) in MASKS else -9, dress=[lambda Y, o: lights(Y, o, False) if o.sill < L[5] + 1 and o.kw["floor"] > 0 else sash(Y, o)])
    for x in (-5.2, 5.2): W.op((x, ZS - .3), (0, 1), 1.0, L[5] + 1.0, L[5] + 1.9, "semi", reach=(.6, .6), role="stone", dress=[sash])


STREET = [(-5.35, 2.0, True), (-2.3, 1.6, False), (0, 1.9, True), (2.3, 1.6, False), (5.35, 2.0, True)]
GALLERY = [(-5.45, 2.4, 2.7), (0, 6.0, 3.3), (5.45, 2.4, 2.7)]           # (the noble floor's openings: middle, width, height)
MASKS = [(k, x) for k in (2, 3) for x in (-5.2, 5.2)] + [(k, x) for k in (3, 4, 5) for x in (-1.75, 1.75)]


def sash(Y, o, cols=2, glass="pane"):
    """a window's wooden frame, its panes, a row of coloured discs along the top"""
    w, h, p = o.w, o.top - o.sill, o.place((o.t0 + o.t1) / 2, o.sill); L_ = [(u, y - o.sill) for u, y in o.line]
    def make():
        m = M3(); [m.beam((*a, 0), (*b, 0), .11, .09) for a, b in zip(L_, L_[1:] + L_[:1]) if math.dist(a, b) > .01]
        for i in range(1, cols): u = -w / 2 + w * i / cols; m.block(u - .035, u + .035, -.04, .04, 0, h * .97)
        m.block(-w / 2, w / 2, -.04, .04, h * .72, h * .76); return m
    k = (r4(w), r4(h), cols); Y.share("joinery", "window frames", k, make, p)
    def pane(): P2, T = earclip(L_); b = Buf(); [b.poly([(*P2[i], 0) for i in t], (0, 0, 1)) for t in T]; return b
    Y.share(glass, "window glass", k, pane, p)


def gallery_sash(Y, o):
    n = 6 if o.w > 4 else 2; sash(Y, o, n); e = o.w / n; h = (o.top - o.sill) * .86; f = o.place((o.t0 + o.t1) / 2, 0)
    for i in range(n):
        for c, r, u, v in (("glass blue", .2, 0, 0), ("glass green", .09, -.26, .05), ("glass amber", .09, .26, .05)):
            m = M3().lathe([(r, -.03), (r, .03)], 12); m.V = [(x - o.w / 2 + e * (i + .5) + u, o.sill + h - v + z, y) for x, y, z in m.V]; Y.put(c, "stained discs", m, [f])


def lights(Y, o, two):
    """a french window: its leaves stand open, the light over them glazed"""
    w = o.w; m = M3(); h = o.spring - o.sill
    for s in (-1, 1): m.block(*sorted((s * w / 2, s * (w / 2 - .07))), -.05, .05, 0, h); m.block(*sorted((s * (w / 2 - .01), s * (w / 2 - .06))), -.72, -.05, .05, h - .1)
    m.block(-w / 2, w / 2, -.05, .05, h - .07, h); Y.put("joinery", "french windows", m, [o.place((o.t0 + o.t1) / 2, o.sill)])


def skin(Y):
    """THE FRONT'S SKIN: lime and broken glass in ripples, its holes lined with stone lips"""
    ops = [(x, L[k] + (.0 if (k, x) in MASKS else .5), L[k] + WH + WW * .22, WW / 2) for k, x in WIN] + [(x, L[5] + 1.0, L[5] + 2.4, .5) for x in (-5.2, 5.2)]; y0, y1, e = L[2] - .35, L[6] + .35, .24
    nx, ny = round(2 * X / e), round((y1 - y0) / e); b = Buf(); P = lambda i, j: (lambda x, y: (x, y, ZS + .32 + wave(x, y)))(-X + 2 * X * i / nx, y0 + (y1 - y0) * j / ny)
    hole = lambda x, y: any(abs(x - c) < w and a < y < t for c, a, t, w in ops)
    for i in range(nx):
        for j in range(ny):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            if not hole((q[0][0] + q[2][0]) / 2, (q[0][1] + q[2][1]) / 2): b.poly([q[0], q[1], q[2]], (0, 0, 1)); b.poly([q[0], q[2], q[3]], (0, 0, 1))
    for i in range(nx): b.poly([P(i, ny), P(i + 1, ny), (P(i + 1, ny)[0], y1, ZS - .05), (P(i, ny)[0], y1, ZS - .05)], (0, 1, 0)); b.poly([P(i, 0), P(i + 1, 0), (P(i + 1, 0)[0], y0, ZS - .05), (P(i, 0)[0], y0, ZS - .05)], (0, -1, 0))
    for i in (0, nx): [b.poly([P(i, j), P(i, j + 1), (P(i, j)[0], P(i, j + 1)[1], ZS - .05), (P(i, j)[0], P(i, j)[1], ZS - .05)], (1 if i else -1, 0, 0)) for j in range(ny)]
    Y.put("trencadis front", "the front's skin", b, about="the front's skin of lime mortar strewn with broken glass and three hundred glazed discs, blue and green and ochre, rippling like a lake")
    for c, a, t, w in ops:
        z = ZS + .32 + wave(c, (a + t) / 2); h = t - a; m = M3(); ring = [(c - w, a), *[(c - w * math.cos(PI * i / 8), t - .32 * w - .1 + (.32 * w + .1) * math.sin(PI * i / 8)) for i in range(9)], (c + w, a)]
        m.rings([[(x + (x - c) / w * u, y + (v if 0 < i < len(ring) - 1 else 0), q) for u, v, q in ((-.06, -.06, ZS - .3), (-.06, -.06, z + .05), (.06, .02, z + .16), (.24, .2, z + .1), (.26, .22, z - .32))] for i, (x, y) in enumerate(ring)]); m.block(c - w - .2, c + w + .2, ZS - .3, z + .2, a - .18, a + .002); Y.put("stone", "windows' stone lips", m)
    import random; R = random.Random(43); g = {k: M3() for k in ("disc blue", "disc green", "disc ochre")}
    for _ in range(300):
        x, y, r = R.uniform(-X + .3, X - .3), R.uniform(y0 + .3, y1 - .3), R.choice((.07, .1, .13))
        if not any(abs(x - c) < w + .35 and a - .3 < y < t + .35 for c, a, t, w in ops): z = ZS + .32 + wave(x, y); g[R.choice(list(g))].rings([[(x + r * s * math.cos(2 * PI * i / 8), y + r * s * math.sin(2 * PI * i / 8), z + d) for i in range(8)] for s, d in ((1, -.05), (1, .015), (.5, .035))])
    for k, m in g.items(): Y.put(k, "glazed discs", m)


def plate(P, holes, z0, z1):
    """a stone plate standing up, holes through it"""
    V, T = earclip(P, holes); b = Buf()
    for z, n in ((z1, 1), (z0, -1)): [b.poly([(*V[i], z) for i in t], (0, 0, n)) for t in T]
    for R, k in [(P, 1)] + [(h, -1) for h in holes]:
        s = k * (1 if sum(a[0] * c[1] - c[0] * a[1] for a, c in zip(R, R[1:] + R[:1])) > 0 else -1)
        for p, q in zip(R, R[1:] + R[:1]): b.poly([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], ((q[1] - p[1]) * s, -(q[0] - p[0]) * s, 0))
    return b


def drop(cx, cy, w, h, n=20, e=2.6):
    """a soft opening: a rounded figure between an ellipse and a square"""
    f = lambda c: math.copysign(abs(c) ** (2 / e), c); return [(cx + w / 2 * f(math.cos(2 * PI * i / n)), cy + h / 2 * f(math.sin(2 * PI * i / n))) for i in range(n)]


BONE = [(.17, 0), (.24, .05), (.22, .12), (.12, .22), (.085, .36), (.1, .46), (.13, .5), (.1, .54), (.085, .66), (.11, .8), (.21, .9), (.24, .96), (.18, 1)]
def street(Y):
    """Montjuic stone worked like flesh and bone: the feet on the pavement, the gallery of the noble floor, its slender bones"""
    za, zb = ZS - .05, ZS + .55; yb = L[1] - .25; yt = L[2] - .3; holes = []; rims = []
    P = [(-X, 0)]; feet = []
    for x, w, _ in STREET: q = [(x - w / 2 - .12, 0)] + [(x - (w / 2 + .12) * math.cos(PI * i / 12), 2.5 + 1.6 * math.sin(PI * i / 12)) for i in range(13)] + [(x + w / 2 + .12, 0)]; P += q; feet.append(q)
    P += [(X, 0), (X, yb), (-X, yb)]; Y.put("stone", "ground floor's stone", plate(P, [], za, zb), about="the 'house of yawns': the ground floor's pillars like an elephant's feet, the noble floor's openings like mouths, sandstone of Montjuic")
    m = M3(); [tube(m, [(*p, zb - .02) for p in q], [.34 if i in (0, len(q) - 1) else .2 if 2 < i < len(q) - 3 else .26 for i in range(len(q))], 8, up=(0, 0, 1)) for q in feet]
    for x in (-X + .4, -3.72, -1.22, 1.22, 3.72, X - .4): m.lathe([(.5, 0), (.52, .2), (.36, .6), (.3, 1.5), (.34, 2.4), (.6, 3.4), (.5, 4.4)], 10, x, zb - .1)
    # the noble floor: the plate swells forward over the middle
    f = lambda x: .55 * max(0, math.cos(min(PI / 2, abs(x) / 4.3 * PI / 2))) ** .8; H = [drop(x, L[1] + .5 + h / 2, w, h, 28 if w > 4 else 20) for x, w, h in GALLERY]
    top = [(X - 2 * X * i / 24, yt + .28 * math.cos(3 * PI * i / 12)) for i in range(25)]; V, T = earclip([(-X, yb), *[(-X + 2 * X * i / 24, yb) for i in range(1, 24)], (X, yb), *top], H); b = Buf()
    for z, n in ((zb, 1), (za, -1)): [b.poly([(V[i][0], V[i][1], z + (f(V[i][0]) if n > 0 else 0)) for i in t], (0, 0, n)) for t in T]
    for h in H: [b.poly([(*p, za), (*q, za), (*q, zb + f(q[0])), (*p, zb + f(p[0]))], (-(q[1] - p[1]), q[0] - p[0], 0)) for p, q in zip(h, h[1:] + h[:1])]
    low = [(-X + 2 * X * i / 24, yb) for i in range(25)]
    for R, n in ((low, -1), (top, 1)): [b.poly([(*p, za), (*q, za), (*q, zb + f(q[0])), (*p, zb + f(p[0]))], (0, n, 0)) for p, q in zip(R, R[1:])]
    Y.put("stone", "the gallery's stone", b)
    for h in H: tube(m, [(*p, zb + f(p[0])) for p in h + h[:2]], .17, 7, up=(0, 0, 1))
    tube(m, [(*p, zb + f(p[0]) - .05) for p in low], .22, 7, up=(0, 0, 1)); tube(m, [(*p, zb + f(p[0]) - .05) for p in top], .2, 7, up=(0, 0, 1)); Y.put("stone", "stone lips and feet", m)
    def bone(x, y, h, z): Y.share("bone", "bones of the gallery", r4(h), lambda: M3().lathe([(r, v * h) for r, v in BONE], 9), SITE.place(x, y, z))
    for x in (-2.0, -.9, .9, 2.0): c = L[1] + .5 + 1.65; d = 1.65 * (1 - (abs(x) / 3) ** 2.6) ** (1 / 2.6); bone(x, c - d - .05, 2 * d + .1, zb + f(x) - .2)
    for s in (1, -1): bone(s * 5.45, L[1] + .5, 2.7, zb - .2)
    # the mask balconies
    for k, x in MASKS: Y.share("balcony iron", "mask balconies", 0, mask, SITE.place(x, L[k], ZS + .2 + wave(x, L[k] + 1)))
    s = M3(); [s.block(x - .95, x + .95, ZS - .3, ZS + .85, L[k] - .14, L[k]) for k, x in MASKS]; Y.put("stone", "balconies' floors", s, walked=True)


def mask():
    """a balcony of cast iron like a carnival mask: two eyes, a brow, a chin that swells"""
    m = M3(); w, d = .98, .78; g = lambda a, y, k=1.0: (w * k * -math.cos(a), y, .05 + d * k * max(0, math.sin(a)) ** .7); A = [PI * i / 14 for i in range(15)]
    for y, r, k in ((1.02, .07, 1), (.34, .06, 1.02)): tube(m, [g(a, y - .1 * math.sin(a) * (y > 1), k) for a in A], r, 7)
    m.rings([[g(a, y, k) for a in A] + [g(a, y, k - .06) for a in A[::-1]] for y, k in ((-.12, .62), (.0, .92), (.16, 1.04), (.34, 1.02))])      # (the chin)
    for a, e in ((PI / 2, .16), (.12, .1), (PI - .12, .1)): m.rings([[g(a + s * e * q, y, 1.03) for s in (-1, 1)] + [g(a + s * e * q, y, .97) for s in (1, -1)] for y, q in ((.34, 1.3), (.6, .8), (.92, 1.5))])
    for c in (PI * .3, PI * .7): tube(m, [g(c + .42 * math.cos(t), .65 + .25 * math.sin(t), 1.02) for t in (2 * PI * i / 14 for i in range(16))], .035, 5); [tube(m, [g(c + u, .42, 1), g(c + u, .9, 1)], .012, 4) for u in (-.3, -.15, 0, .15, .3)]
    return m


YR = L[6] + .25
def ridge(x): return 28.35 + .55 * math.sin((x + 3) * .55) - .035 * (x - 1) ** 2
def roof(Y):
    """THE DRAGON'S BACK over the street, its spine of great tiles; the round tower with the cross; the flower balcony"""
    z0, zm, z1 = ZS + .38, 9.0, 7.1; xs = [-3.2 + (X + 3.2) * i / 26 for i in range(27)]; n = 12; b = Buf()
    def row(x): h = ridge(x); return [(x, YR + (h - YR) * math.sin(PI / 2 * j / n) ** .8 if j <= n else L[7] - .1 + (h - L[7] + .1) * math.cos(PI / 2 * (j - n) / n) ** .8, z0 + wave(x, YR) * (1 - j / n) + (zm - z0) * (1 - math.cos(PI / 2 * j / n)) if j <= n else zm + (z1 - zm) * math.sin(PI / 2 * (j - n) / n)) for j in range(2 * n + 1)]
    R = [row(x) for x in xs]
    for p, q in zip(R, R[1:]):
        for j in range(2 * n): b.poly([p[j], q[j], q[j + 1]], (0, .6, 1 if j < n else -1)); b.poly([p[j], q[j + 1], p[j + 1]], (0, .6, 1 if j < n else -1))
    for r, s in ((R[0], -1), (R[-1], 1)): [b.poly([r[j], r[j + 1], (r[0][0], L[6], r[j + 1][2]), (r[0][0], L[6], r[j][2])], (s, 0, 0)) for j in range(2 * n)]
    Y.put("dragon scales", "the dragon's back", b, about="the roof over the street: the back of Saint George's dragon, its scales shading from green to rose, its spine of glazed tiles as big as cushions")
    c = [M3() for _ in range(3)]; t = M3(); m = 22
    for i in range(m): x = -2.9 + (X + 2.5) * i / m; k = c[i % 3]; h = ridge(x); ellipsoid(k, (x, h + .1, zm), (.27, .3, .36), 9, 6)
    for i, (k, r) in enumerate(zip(c, ("spine green", "spine blue", "spine ochre"))): Y.put(r, "the dragon's spine", k)
    # the tower
    tx, tz = -4.75, 9.6; prof = [(1.45, L[6] - .6), (1.3, 25.2), (1.12, 26.4), (1.08, 27.4), (1.2, 27.9), (1.02, 28.1)]; m = M3().lathe(prof, 24, tx, tz); Y.put("trencadis tower", "round tower", m, about="the tower, Saint George's lance: the letters of Jesus, Mary and Joseph in gold upon it, a bulb of garlic and the cross to the four quarters")
    bulb = M3(); rows = [(.85, 28.05), (1.12, 28.5), (1.12, 28.9), (.85, 29.4), (.5, 29.8), (.28, 30.1), (.2, 30.3)]; bulb.rings([[(tx + r * (1 + .07 * math.cos(8 * a)) * math.cos(a), y, tz + r * (1 + .07 * math.cos(8 * a)) * math.sin(a)) for a in (2 * PI * i / 32 for i in range(32))] for r, y in rows]); Y.put("bulb", "the tower's bulb", bulb)
    EXTRA.append(("the cross", {"type": "component", "use": "components/gaudi-cross", "params": {"h": 2.1, "arm": .52, "t": .26}, "at": [[tx, 30.2, tz, 0]]}, "the four-armed cross, made in Majorca"))
    g = M3()
    for i, ch in enumerate("JHS M JHP"):
        if ch == " ": continue
        a = -1.1 + 2.2 * i / 8; from_ = {"J": [((.5, 1), (.5, .15)), ((.5, .15), (.15, .0)), ((.15, 0), (0, .25))], "H": [((0, 0), (0, 1)), ((.6, 0), (.6, 1)), ((0, .5), (.6, .5))], "S": [((.55, .9), (.1, .85)), ((.1, .85), (.1, .55)), ((.1, .55), (.5, .45)), ((.5, .45), (.5, .1)), ((.5, .1), (0, .1))], "M": [((0, 0), (0, 1)), ((0, 1), (.35, .4)), ((.35, .4), (.7, 1)), ((.7, 1), (.7, 0))], "P": [((0, 0), (0, 1)), ((0, 1), (.5, .85)), ((.5, .85), (0, .5))]}[ch]
        pt = lambda u, v, a=a: (tx + (1.11 + .04) * math.sin(a + (u - .3) * .28), 26.35 + v * .7, tz + 1.15 * math.cos(a + (u - .3) * .28)); [g.beam(pt(*p), pt(*q), .07, .09) for p, q in from_]
    Y.put("gilt", "the tower's letters", g)
    # the flat beside the tower, its lily balcony
    Y.put("terrace floor", "the little terrace by the tower", slab(rect(-X, 7.1, -3.2, ZS + .2), L[6] - .2, L[6]), walked=True); q = M3(); q.block(-5.6, -3.2, ZS, ZS + .25, L[6], L[6] + .95); q.block(-X, -X + .3, 7.1, ZS + .1, L[6], L[7] + .9); q.block(-X, -3.2, 7.0, 7.14, L[7], L[7] + .9); Y.put("garden wall", "parapets by the tower", q)
    w = M3(); [w.rings([[(-6.45 + r * k * math.cos(a), y, ZS + .15 + r * max(0, math.sin(a)) * 1.1) for a in (PI * i / 10 for i in range(11))] + [(-6.45 + (r - .05) * k * math.cos(a), y, ZS + .15 + (r - .05) * max(0, math.sin(a)) * 1.1) for a in (PI * i / 10 for i in range(10, -1, -1))] for r, y, k in ((.12, L[5] + 2.75, 1), (.35, L[5] + 3.0, 1), (.62, L[5] + 3.35, 1), (.8, L[5] + 3.95, 1))])]; Y.put("balcony iron", "the lily balcony", w)


EXTRA = []
def chimney(h):
    """a twisted flue sheathed in broken tile, its pointed cap"""
    m = M3(); n = 12; rows = [(.36, 0), (.3, .25), (.24, .6), (.22, h * .5), (.24, h - .3), (.2, h)]; m.rings([[(r * (1 + .12 * math.cos(3 * a)) * math.cos(a + y * .9), y, r * (1 + .12 * math.cos(3 * a)) * math.sin(a + y * .9)) for a in (2 * PI * i / n for i in range(n))] for r, y in ((rows[round(i / 2)][0], h * i / 10) for i in range(11))]); return m
def cap(): m = M3(); m.lathe([(.18, 0), (.4, .08), (.42, .2), (.2, .55), (.05, .95), (.1, 1.0), (.1, 1.1), (.01, 1.18)], 12); return m


def terrace(Y):
    """the roof: the terrace, four groups of chimneys, the skylight over the well, the parapets"""
    y = L[7]; hole = rect(-SX, SZ0, SX, SZ1); Y.put("terrace floor", "roof terrace", slab(rect(-X, ZR, X, 7.1), y - .3, y, [hole]), walked=True)
    for cx, cz, yaw, n in ((-5.6, -7.6, 0, 7), (5.6, -7.6, 0, 7), (5.4, 1.5, .0, 7), (-5.4, 1.5, 0, 6)):
        m = M3(); m.block(cx - .6, cx + .6, cz - 1.45, cz + 1.45, y, y + .7); Y.put("trencadis chimney", "chimneys' bases", m)
        for i in range(n): h = 1.9 + .3 * ((i * 5) % 3); p = (cx + (.27 if i % 2 else -.27), cz - 1.1 + 2.2 * i / (n - 1)); Y.share("trencadis chimney", "chimneys", r4(h), lambda h=h: chimney(h), SITE.place(p[0], y + .68, p[1], i)); Y.share(("spine blue", "spine ochre", "spine green")[i % 3], "chimneys' caps" + ("", " of ochre", " of green")[i % 3], 0, cap, SITE.place(p[0], y + .66 + h, p[1]))
    p = M3(); [p.block(s * (X - .15) - .15, s * (X - .15) + .15, ZR, 7.1, y, y + 1.1) for s in (1, -1)]; Y.put("garden wall", "roof's parapets", p)
    b = M3(); k = 24; b.rings([[(-X + 2 * X * i / k, v, z) for v, z in ((y - .2, ZR), (y + .95 + .45 * abs(math.sin(3 * PI * i / k)) ** .8, ZR), (y + .95 + .45 * abs(math.sin(3 * PI * i / k)) ** .8, ZR + .3), (y - .2, ZR + .3))] for i in range(k + 1)]); Y.put("trencadis crest", "crest over the garden front", b)
    g = Buf(); t, a = y + 2.4, (SX + .2, (SZ1 - SZ0) / 2 + .2, (SZ0 + SZ1) / 2); q = [(-a[0], a[2] - a[1]), (a[0], a[2] - a[1]), (a[0], a[2] + a[1]), (-a[0], a[2] + a[1])]; top = [(0, a[2] - 1.5), (0, a[2] + 1.5)]
    faces = [(q[0], q[1], top[0]), (q[1], q[2], top[1], top[0]), (q[2], q[3], top[1]), (q[3], q[0], top[0], top[1])]; r = M3()
    for f in faces: P = [(x, t + .05 if i < 2 else t + 1.5, z) for i, (x, z) in enumerate(f)]; g.poly(P, ((f[0][0] + f[1][0]) / 2, 2, (f[0][1] + f[1][1]) / 2 - a[2])); [r.beam(u, v, .09, .09) for u, v in zip(P, P[1:] + P[:1])]
    for s in (1, -1): [r.beam((s * a[0], t + .05, a[2] - a[1] + 2 * a[1] * i / 8), (0, t + 1.5, a[2] - 1.5 + 3 * i / 8), .05, .05) for i in range(1, 8)]
    Y.put("pane", "the skylight", g, kind="glass"); Y.put("iron", "the skylight's iron", r)


def floors(Y):
    hole = [(SX, SZ0), (SX, SZ1), (-SX, SZ1), (-SX, SZ0)]
    Y.put("hall floor", "ground floor", slab(rect(-X + .1, ZE + .1, X - .1, ZS + .5), -.1, L[0]), walked=True)
    for k in range(1, 7):
        holes = [rect(-SX, SZ0, SX, SZ1)] + ([circle(*SPIRAL, 1.9, 28)] if k == 1 else []); role = "noble floor" if k == 1 else "loft floor" if k == 6 else "room floor"
        Y.put(role, f"floor {k}", slab(rect(-X + .05, ZR + .05, X - .05, ZS - .05 if k < 6 else 7.1), L[k] - .3, L[k], holes), walked=True)
    S = Doc(); House(S).shaft("the stair round the well", (-2.05, SZ1 - 1.2), Q, L[0], [n for n in FL for _ in (0, 1)], RISE, .27, 1.15, .15, 1.2, soffit=.18, railing=False); EXTRA.append(("the stair round the well", S.parts["the stair round the well"], "the common stair, up from the street to the roof by the well of blue tiles"))
    r = M3(); zn, zw = SZ1 - 1.2, SZ1 - .02
    for k, n in enumerate(FL):                                            # (its rails: along the well, round the far landing, between the flights)
        m, t, zf = L[k] + n * RISE, L[k + 1], zn - .27 * n; rail(r, [(-2.64, m, zf - 1.17), (-.2, m, zf - 1.17), (-.2, m, zf), (-.2, t, zn), (-.2, t, zw)]); rail(r, [(-1.4, L[k] + .05, zn), (-1.4, m, zf)]); rail(r, [(-1.4, m + .05, zf), (-1.4, t, zn)])
    rail(r, [(-2.64, L[7], zn), (-1.4, L[7], zn)])
    Y.put("iron", "the stair's rails", r); n = 32; turn = 12.5; land = 52; arrive = 0; yaw = math.radians(arrive - n * turn - land / 2)
    EXTRA.append(("the family's stair", {"type": "spiral-stair", "radius": 1.82, "newel": .55, "turn": turn, "top": r4(L[1] - L[0]), "steps": n, "soffit": .22, "post": False, "landing": r4(math.radians(land) * 1.185), "at": [[SPIRAL[0], L[0], SPIRAL[1], r4(yaw)]]}, "the family's own stair of oak to the noble floor, its banister like a beast's backbone"))
    m = M3(); A = [math.radians(a) for a in range(30, 335, 15)]; at = lambda a, y: (SPIRAL[0] + 1.93 * math.sin(a), L[1] + y, SPIRAL[1] + 1.93 * math.cos(a)); tube(m, [at(a, .95) for a in A], .06, 6); [m.beam(at(a, 0), at(a, .95), .05, .05) for a in A]; Y.put("oak", "rail round the family's stair", m)


def rail(m, run, h=.95, every=.15):
    """an iron rail along points, a bar at every hand's breadth"""
    up = lambda p, d: (p[0], p[1] + d, p[2])
    for p, q in zip(run, run[1:]):
        for v, t in ((h, .05), (.12, .03)): m.beam(up(p, v), up(q, v), t, t)
        n = max(1, round(math.dist(p, q) / every)); [m.beam(up(c, 0), up(c, h), .018, .018) for c in (tuple(p[i] + (q[i] - p[i]) * j / n for i in range(3)) for j in range(n + 1))]


def inside(Y):
    """the noble floor's whirling ceiling and its sun, the mushroom fireplace, the loft's arches, the garden balconies, the terrace behind"""
    y, t = L[1], L[2] - .3; s = M3(); tube(s, [((.12 + .225 * a) * math.cos(a) * 1.0, t - .02, 7.55 + (.12 + .2 * a) * math.sin(a)) for a in (.35 * i for i in range(1, 37))], [.05 + .006 * i for i in range(36)], 6); Y.put("ceiling", "the whirling ceiling", s, about="the salon's ceiling turns like a whirlpool about its lamp, the sun")
    l = M3(); l.lathe([(.05, t - .75), (.3, t - .7), (.42, t - .55), (.3, t - .4), (.06, t - .32), (.04, t)], 12, 0, 7.55); [l.beam((.4 * math.cos(a), t - .55, 7.55 + .4 * math.sin(a)), (.62 * math.cos(a), t - .6, 7.55 + .62 * math.sin(a)), .05, .05) for a in (2 * PI * i / 12 for i in range(12))]; Y.put("glass amber", "the sun lamp", l)
    f = M3(); fx = XI - .02; f.rings([[(fx - d, y + v, 8.0 + u) for u, d in ((-w, 0), (-w * .8, e), (0, e * 1.25), (w * .8, e), (w, 0))] for v, w, e in ((1.15, 1.25, .3), (1.5, 1.2, .5), (2.1, .8, .42), (2.7, .45, .25), (t - y, .4, .2))]); [f.block(fx - .55, fx, 8.0 + a, 8.0 + b, y, y + 1.2) for a, b in ((-1.3, -.85), (.85, 1.3))]; f.block(fx - .45, fx, 7.15, 8.85, y, y + .12); Y.put("ochre tile", "the mushroom fireplace", f)
    a = M3(); y6 = L[6]; h = L[7] - .3 - y6; arc = lambda u: y6 + (h - .12) * (1 - (u / 2.72) ** 2); N = 13
    for i in range(N): x = -6.4 + 12.8 * i / (N - 1); z = -7.72; abs(x) > .25 and a.rings([[(x - .09, arc(u) + d, z + u * q) for d, q in ((0, 1), (.14, 1.03))] + [(x + .09, arc(u) + d, z + u * q) for d, q in ((.14, 1.03), (0, 1))] for u in (-2.7 + 5.4 * j / 16 for j in range(17))])
    Y.put("ceiling", "the loft's arches", a, about="the loft's parabolic arches, white as ribs, where the washing was done")
    for k in range(2, 6):
        for sx in (1, -1):
            P = [(sx * 3.4 + u, ZR - .05 - 1.05 * max(0, math.cos(u / 3.1 * PI / 2)) ** .5) for u in (-3.0 + 6.0 * i / 12 for i in range(13))]; Y.put("garden balcony", "garden balconies", slab([(sx * 3.4 + 3.0, ZR + .1), (sx * 3.4 - 3.0, ZR + .1), *P], L[k] - .16, L[k]), walked=True)
            r = M3(); E = [(x, z + .08) for x, z in [(P[0][0], ZR), *P, (P[-1][0], ZR)]]; [tube(r, [(x, L[k] + v, z) for x, z in E], .025, 5) for v in (.12, .55, 1.0)]; D = [(p[0] + (q[0] - p[0]) * j / 4, p[1] + (q[1] - p[1]) * j / 4) for p, q in zip(E[1:-1], E[2:-1]) for j in range(4)]; [r.beam((x, L[k], z), (x, L[k] + 1.0, z), .02, .02) for x, z in D]; Y.put("balcony iron", "garden balconies' railings", r)
    Y.put("court floor", "the noble floor's terrace", slab(rect(-X, ZE, X, ZR + .05), L[1] - .3, L[1]), walked=True); p = M3(); [p.block(*sorted((s_ * X, s_ * (X - .3))), ZE, ZR, L[1], L[1] + 1.9) for s_ in (1, -1)]; p.block(-X, X, ZE, ZE + .3, L[1], L[1] + 1.9); Y.put("trencadis crest", "the terrace's walls", p)
    for x in (-5.3, -1.8, 1.8, 5.3): Y.share("trencadis tower", "the terrace's planters", 0, lambda: M3().lathe([(.3, 0), (.34, .1), (.5, .45), (.62, .6), (.55, .62), (.5, .5)], 14), SITE.place(x, L[1], ZE + 1.2)); Y.share("leaves", "the planters' shrubs", 0, shrub, SITE.place(x, L[1] + .45, ZE + 1.2))
def shrub(): m = M3(); [ellipsoid(m, (.2 * math.cos(a), .3 + .12 * i, .2 * math.sin(a)), (.3, .3, .3), 7, 5) for i, a in enumerate((0, 2, 4))]; return m


ABOUT = ("CASA BATLLO, Barcelona: a plain house of 1877 on the Passeig de Gracia that Antoni Gaudi made over for the textile maker Josep Batllo in 1904-06. Below, sandstone like feet and mouths and bones; over it a rippling skin of broken glass and glazed discs "
         "with balconies like masks; on top the scaled back of Saint George's dragon and the tower with the four-armed cross. Inside, a stair climbs round a well tiled from white to deep blue, a stair of oak leads to the noble floor and its whirling ceiling, the loft stands on white parabolic arches, "
         "and the chimneys on the roof twist in sheaths of tile. Measures and what is estimated: code/tools/archgen/casa_batllo.py")
def rules(role):
    R = []
    def add(r, pattern=None, palette=None, **k): R.append({"parts": sorted(role[r]), **({"pattern": pattern} if pattern else {}), **({"palette": palette} if palette else {}), **k})
    for r in ("room floor", "noble floor", "loft floor", "terrace floor"): add(r, color="#efe8d8", accent="#ddd4c0", pat="plain", surface="ceiling")
    add("pane", "materials/paint", ["#c9d6d8", "#bccbce", "#d6e0e1", "#a9babd"], opacity=.25, moss=False); add("trencadis front", "tiles/trencadis", ["#cfd6cb", "#8fb3b8", "#b9c7a4", "#5f93a6", "#d8c9a0", "#e6e2d3", "#7aa58c", "#b9a0ae"]); add("dragon scales", "roofs/fish scale", ["#4f8a86", "#6fa08a", "#8a86a0", "#3c6f7c"], scale=1.5)
    add("trencadis tower", "tiles/trencadis", "trencadis-white"); add("trencadis chimney", "tiles/trencadis bands", "trencadis-blue"); add("trencadis crest", "tiles/trencadis", "trencadis-ochre")
    for i, c in enumerate(("#3f6ea0", "#5585b2", "#739dc2", "#93b4d0", "#b3cadd", "#cddae5", "#e0e7ec", "#ebeff1")): add(f"well {i}", "floors/checker", [c, "#%02x%02x%02x" % tuple(min(255, int(c[j:j + 2], 16) + 14) for j in (1, 3, 5)), c, "#e8edf0"], scale=.3)
    for r in ("stone", "bone"): add(r, color="#cdbf9f", accent="#b9aa88", pat="plaster")
    for r, c, a in (("backing", "#cdbf9f", "#b9aa88"), ("party wall", "#b9ad97", "#a69a84"), ("garden wall", "#d9cfb8", "#c6bba2"), ("room wall", "#e6ddc8", "#d9cfb8"), ("noble wall", "#d8c08c", "#c9ae76"), ("loft wall", "#f0ede5", "#e2ded3"), ("ceiling", "#efe8d8", "#ddd4c0"), ("ochre tile", "#b67a3c", "#9c6530"), ("balcony iron", "#ddd6c2", "#bfb79f"), ("garden balcony", "#d0c5ac", "#bcb095"),
                    ("joinery", "#7a4f2e", "#633f24"), ("door frame", "#8d6238", "#744f2c"), ("oak", "#8a5d34", "#6f4a28"), ("disc blue", "#2f6fa8", "#285d8d"), ("disc green", "#4d9478", "#3f7d65"), ("disc ochre", "#d0a24c", "#b58a3c"), ("spine green", "#5c9a72", "#4b8060"), ("spine blue", "#4c86a8", "#3d6f8d"), ("spine ochre", "#cf8f4a", "#b5783a"),
                    ("bulb", "#e3ddc9", "#8fb09c"), ("gilt", "#d3a548", "#a97f30"), ("glass blue", "#3f6fae", "#345d93"), ("glass green", "#5a9a6c", "#4a8059"), ("glass amber", "#e0b45c", "#c99a44"), ("iron", "#4a4c4e", "#3a3c3e"), ("leaves", "#4e6d3d", "#3e5931")): add(r, color=c, accent=a, pat="plain")
    for r in ("room floor", "hall floor"): add(r, "floors/octagon and dot")
    add("noble floor", "timber/herringbone", "oak"); add("loft floor", "floors/terracotta", "terracotta"); add("terrace floor", "floors/terracotta", "terracotta"); add("court floor", "tiles/trencadis", "trencadis-ochre"); add("threshold", "floors/terracotta", "terracotta")
    R += [{"parts": ["the stair round the well"], "surface": "floor", "pattern": "stone/marble", "palette": "carrara"}, {"parts": ["the family's stair"], "pattern": "timber/boards", "palette": "oak"}, {"parts": ["the cross"], "color": "#e6dfcc", "accent": "#cfc7b0", "pat": "plain"}]; return R


def write(Y, doors):
    D = Doc(); foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else 0) + min(a[1] for a in d["at"]) - (.3 if d.get("walked") else 0)
    for n, d, about in sorted([*Y.parts, *EXTRA], key=lambda p: (p[0] == "the sun lamp", foot(p[1]))): D.add(n, d, about)
    box = lambda n, R, a, b: D.add(f"room: {n}", {"type": "interior", "plan": {"points": [[r4(x), r4(z)] for x, z in R]}, "height": r4(b - a), "at": [[0, r4(a - .05), 0, 0]]})
    box("the house", rect(-XI, -10.55, XI, 10.4), L[0], L[6]); box("the loft", rect(-XI, -10.55, XI, 6.9), L[6], L[7]); box("behind", rect(-XI, ZE + .4, XI, ZR - .2), L[0], L[1]); box("the stair's head", rect(-SX, SZ0, SX, SZ1), L[7], L[7] + 2.5)
    d, = doors; D.add("doors", {"type": "marker", "role": "door", "at": [d[0]], "data": {"w": r4(d[1]), "h": r4(d[2])}})
    D.write("assets/architecture/casa-batllo.json", "Casa Batlló", ABOUT, params={"detail": 4}, railing={"type": "iron"}, era="1904-06", region="Spain, Catalonia", signature=["the dragon's back", "round tower", "mask balconies"])
    write_json("assets/finishes/casa-batllo.json", {"name": "Casa Batlló", "building": "architecture/casa-batllo", "_about": "Casa Batllo: Montjuic sandstone, broken glass and glazed tile, a well of blues (code/tools/archgen/casa_batllo.py).", "stone": {"color": "#cdbf9f", "accent": "#b9aa88", "pat": "plaster"}, "rules": rules(Y.role)})
    write_json("assets/doors/casa-batllo.json", {"name": "Casa Batlló: doors", "building": "casa-batllo", "_about": "the door from the stair's head to the roof", "doors": [{"markers": True, "near": [[d[0][0], d[0][2]] for d in doors], "look": "panel", "color": "#7a4f2e", "accent": "#633f24", "leaves": 1}]})
    index_add(("Architecture", "architecture/casa-batllo"), ("Finishes", "finishes/casa-batllo"), ("Doors", "doors/casa-batllo")); print("parts", len(D.parts))


if __name__ == "__main__":
    Y = Yard(); W = Walls(Y); floors(Y); masonry(W); W.finish(); skin(Y); street(Y); roof(Y); terrace(Y); inside(Y); Y.flush(); write(Y, W.doors)
