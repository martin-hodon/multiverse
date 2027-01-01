"""THE GOTHIC CHOIR, dedicated in 1414: 25 m long, 13 m wide, 32 m high inside, its end nine sides of a fourteen-gon, the windows 25.55 m high."""
from aachen_kit import *

FC = F + .30                                     # the choir's floor
PX, PR = 33.3, 7.2                               # the polygon's middle and radius
SIDES = [(PX + PR * math.cos(math.radians(a)), PR * math.sin(math.radians(a))) for a in (90, 64.286, 38.571, 12.857, -12.857, -38.571, -64.286, -90)]
C = [(GO, -3.272), (GO, 3.272), (15.11, 6.5), (23.2, 6.5), (30.18, 6.5), *SIDES, (30.18, -6.5), (23.2, -6.5), (15.11, -6.5)]
T_ = 1.45; COUT = offset(C, T_); YS, YC = F + 22.6, F + 32.0; EAVE = F + 32.6
SILL, SP5, SP2 = F + 4.6, F + 25.8, F + 27.9
XW = rad(1, 0, GI)[0] - (T_ + 6.5 - rad(1, 0, GI)[1]) * math.tan(PI / 8)      # (where the choir's flank meets the line of the ambulatory's inner wall)
XG = rad(1, 0, GO)[0] - (T_ + 6.5 - rad(1, 0, GO)[1]) * math.tan(PI / 8)
OUT = [(XG, T_ + 6.5), *COUT[3:14], (XG, -T_ - 6.5)]
PF = POINT(.95)


def openings(W):
    Y = W.Y; n = len(C); west = {0, 1, n - 1}
    W.ring(C, F, YC + .1, "choir wall", out=False, bands=[(F + 1.0, "choir stone"), (F + 2.55, "choir panel"), (F + 4.35, "choir painting")], skip=west); W.ring(C, F, YC + .1, "choir wall", out=False, skip=[i for i in range(n) if i not in west])
    W.ring(OUT[::-1], 0, EAVE, "choir ashlar", closed=False, bands=[(.6, "ashlar base")]); W.ring([(XW, -T_ - 6.5), (XG, -T_ - 6.5)], F + 15.8, EAVE, "choir ashlar", closed=False); W.ring([(XG, T_ + 6.5), (XW, T_ + 6.5)], F + 15.8, EAVE, "choir ashlar", closed=False)
    a, b = GI * math.tan(PI / 16), 0; W.ring([(XW, T_ + 6.5), (GI, a), (GI, -a), (XW, -T_ - 6.5)], F + 15.8, EAVE, "choir ashlar", closed=False)
    # to the ambulatory and the gallery
    from aachen_core import banded
    for y, w, sp in ((F + .15, 4.6, F + 4.3), (G2, 4.0, F + 12.0)): W.op(rad(0, 0, (GI + GO) / 2), (1, 0), w, y, sp, reach=(1, 1), role="pier marble", floor=y, dress=[lambda Y, o, w=w, sp=sp: banded(Y, o, w, sp, .5, n=19, name="choir arches")])
    for s in (-1, 1):
        for y, sp in ((F + .15, F + 4.6), (G2, F + 11.6)): k = s % 16; W.op(rad(k, s * 1.15, (GI + GO) / 2), ray(k), 2.1, y, sp, reach=(1, 1), role="pier marble", floor=y, dress=[lambda Y, o, sp=sp: banded(Y, o, 2.1, sp, .4, n=15, name="choir side arches")])
        W.op(rad(s % 16, s * 1.45, (GI + GO) / 2), ray(s % 16), 2.6, F + 18.2, F + 26.6, "point", reach=(1, 1), role="choir stone", dress=[lambda Y, o: window(Y, o, 3, (F + 22.4,), glass="glass white", headg="glass white head", seed=1)])
        for i, x in enumerate((19.3, 26.7)): W.op((x, s * 7.2), (0, s), 5.7, SILL, SP5, "point", reach=(1, 1), role="choir stone", dress=[lambda Y, o, i=i: (window(Y, o, 5, (F + 11.4, F + 18.2), seed=i, glass="glass net", headg="glass head"), bay_hood(Y, o))])
    for i in range(4, 13):
        p, q = C[i], C[(i + 1) % n]; m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d = math.dist(p, q); N = ((q[1] - p[1]) / d, -(q[0] - p[0]) / d); N = N if N[0] * (m[0] - 28) + N[1] * m[1] > 0 else (-N[0], -N[1]); side = i in (4, 5, 11, 12)
        W.op((m[0] + N[0] * .7, m[1] + N[1] * .7), N, 2.35, SILL, SP2, "point", reach=(1, 1), role="choir stone", dress=[lambda Y, o, g=side: (window(Y, o, 2, (F + 10.6, F + 16.6, F + 22.4), glass="glass net" if g else "glass story", headg="glass head"), bay_hood(Y, o))])


def bay_hood(Y, o):
    from aachen_west import hood
    def shafts():
        m = M3(); H = o.spring - o.sill; [m.lathe([(e, -.2), (e, .3), (e * .75, .35), (e * .75, H - .1), (e * 1.3, H + .05)], 4, s * (o.w / 2 + d), 0) for s in (-1, 1) for d, e in ((.09, .07), (.27, .1))]; return m
    Y.share("choir stone", "choir windows' shafts", (r4(o.w), r4(o.spring - o.sill)), shafts, o.place(o.t0 - .02, o.sill))
    k = r4(o.w); Y.share("sandstone", "choir windows' hoods", k, lambda: hood(o.w, o.spring - o.sill, .22, .16), o.place(o.t1, o.sill)); Y.share("choir stone", "choir windows' sills", k, lambda: M3().rings([[(u, y, z) for y, z in ((-.35, .0), (.02, .0), (.02, -.02), (-.35, -.14))] for u in (-o.w / 2 - .1, o.w / 2 + .1)]), o.place(o.t0, o.sill))


def build(Y):
    n = len(C); G1, G3, G9 = (19.5, 0), (26.69, 0), (PX, 0); bays = [([C[0], C[1], C[2], C[3], C[-2], C[-1]], G1), ([C[3], C[4], C[-3], C[-2]], G3), ([*C[4:-2]], G9)]
    v = Buf(); r = M3()
    for P_, G in bays: cells(P_, G, YS, YC, PF, n=10, m=6, b=v); ribs(P_, G, YS, YC, PF, .24, .3, 10, r)
    Y.put("choir vault", "choir vault", v)
    for x in (23.2, 30.18): r.bar([(x, YS + (YC - YS) * PF(t), 6.5 * t) for t in (-math.cos(PI * j / 16) for j in range(17))], [(-.2, .05), (-.2, -.2), (-.08, -.36), (.08, -.36), (.2, -.2), (.2, .05)])
    Y.put("choir stone", "choir ribs", r); b = M3()
    for x, z in (G1, G3, G9): b.lathe([(.05, YC - .42), (.34, YC - .4), (.44, YC - .34), (.44, YC - .26), (.3, YC - .22), (.1, YC)], 14, x, z)
    Y.put("gilt", "choir's keystones", b, about="the gilt keystones, 80-90 cm across"); bl = M3()
    for P_, G in bays:      # (the ribs painted blue with gold stars about the keystones)
        for p in P_: d = math.dist(p, G); e = [(p[0] - G[0]) / d, (p[1] - G[1]) / d]; bl.bar([(G[0] + e[0] * u * d, YS + (YC - YS) * PF(u) - .015, G[1] + e[1] * u * d) for u in (.04, .1, .17, .24)], [(-.13, .05), (-.13, -.13), (-.06, -.32), (.06, -.32), (.13, -.13), (.13, .05)])
    Y.put("rib blue", "painted ribs by the keystones", bl)
    # ---- the slim piers' shafts, on every corner; the apostles, the Virgin and Charlemagne on consoles under tall canopies
    cap = lambda m, x, z, r, y: m.lathe([(r, y), (r * 1.1, y + .05), (r * 1.7, y + .32), (r * 1.7, y + .42)], 5, x, z)
    sh = M3(); statues = []
    for i in range(2, n):
        p = C[i]; a, b_ = C[i - 1], C[(i + 1) % n]; u = [(q[0] - p[0], q[1] - p[1]) for q in (a, b_)]; u = [(x / math.hypot(x, z), z / math.hypot(x, z)) for x, z in u]; c = (24 - p[0], -p[1]) if i not in range(5, 13) else (PX - p[0], -p[1])
        if i in (3, 4, n - 3, n - 2): c = (0, -p[1])
        elif i in (2, n - 1): c = (.35, -p[1] / abs(p[1]))
        l = math.hypot(*c); c = (c[0] / l, c[1] / l); t = (-c[1], c[0])
        for w, o, r_ in ((0, .2, .15), (.2, .1, .1), (-.2, .1, .1), (.34, .0, .08), (-.34, .0, .08)): x, z = p[0] + c[0] * o + t[0] * w, p[1] + c[1] * o + t[1] * w; sh.lathe([(r_ * 1.5, F + .3), (r_ * 1.5, F + .9), (r_, F + 1.0), (r_, YS - .3)], 5, x, z); cap(sh, x, z, r_, YS - .32)
        s = (p[0] + c[0] * .62, p[1] + c[1] * .62); f = _F(*s, facing(c)); statues.append((s, facing(c), i)); Y.share("choir stone", "apostles' consoles", 0, console, f.place(0, F + 5.0, 0)); Y.share("gilt stone", "apostles' canopies", 0, canopy, f.place(0, F + 7.75, 0))
    Y.put("choir stone", "choir shafts", sh); STAT.extend(statues)
    fl = Buf(); fl.flat(C, FC); Y.put("choir floor", "choir floor", fl, walked=True)
    # (the step from the octagon's side to the altar, and the one before the choir)
    e = Buf(); q = [(8.98, -B + .002), (8.98, B - .002), (GO, B - .002), (GO, -B + .002)]; Y.put("granite step", "sanctuary step", slab([(9.7, -B), (9.7, B), (15.1, B), (15.1, -B)], F - .1, F + .15), walked=True); Y.put("granite step", "altar step", slab([(11.2, -2.2), (11.2, 2.2), (15.1, 2.2), (15.1, -2.2)], F + .1, F + .30), walked=True); Y.put("granite step", "choir threshold", slab([(15.1, -2.2), (15.1, 2.2), (GO + .01, 2.2), (GO + .01, -2.2)], F + .1, F + .30), walked=True)
    # ---- under the windows: the frieze of the wall paintings, the blind tracery of the western wall
    s = M3()
    for p, q in zip(C[2:], C[3:] + C[:1]):
        L = math.dist(p, q)
        if q == C[0]: continue
        d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); N = (d[1], -d[0]); s.rings([[(e_[0] + N[0] * u, y, e_[1] + N[1] * u) for u, y in ((-.05, F + 4.32), (.12, F + 4.36), (.18, F + 4.5), (.18, F + 4.58), (-.05, F + 4.62))] for e_ in (p, q)])
    Y.put("choir stone", "string under the windows", s); Y.put("choir stone", "blind tracery of the west wall", tracery(5.6, 0, 7.6, 5, transoms=[3.4], seed=1, d=.16), [SITE.place(GO + .07, F + 17.6, 0, PI / 2)]); bt = M3(); L_ = lancet(5.6, 7.6); bt.strip(L_, [(u, 0) for u, _ in L_], 0, .02); Y.put("choir vault", "field of the blind tracery", bt, [SITE.place(GO + .005, F + 17.6, 0, PI / 2)])
    t = M3()
    for x in (23.2, 30.18): t.beam((x, YS + .3, -6.45), (x, YS + .3, 6.45), .06, .06)
    for a_ in (64.3, 38.6, 12.9, -12.9, -38.6, -64.3): t.beam((PX, YS + .3, 0), (PX + 7.1 * math.cos(math.radians(a_)), YS + .3, 7.1 * math.sin(math.radians(a_))), .05, .05)
    t.beam((30.18, YS + .3, 0), (PX, YS + .3, 0), .05, .05); ellipsoid(t, (PX, YS + .3, 0), (.14, .14, .14), 8, 5); Y.put("iron", "the choir's iron ties", t)
    outside(Y); space("choir", C, F - .05, YC - .5)


STAT = []
def _F(x, z, yaw):
    from pena_kit import Frame; return Frame(x, z, yaw)


def console():
    m = M3(); m.lathe([(.02, .0), (.12, .05), (.16, .3), (.3, .52), (.38, .62), (.38, .72)], 8, 0, 0)
    for s in (-1, 1): m.rings([[(s * (.12 + u), y, z) for u, z in ((0, .05), (.28 * k, -.1), (.1 * k, .1))] for y, k in ((.12, .5), (.3, 1), (.55, .7))])      # (an angel's wings under the console)
    ellipsoid(m, (0, .34, .2), (.09, .11, .09), 7, 4); ellipsoid(m, (0, .14, .13), (.14, .16, .1), 7, 4); return m


def canopy():
    m = M3(); m.lathe([(.34, 0), (.42, .05), (.42, .16), (.34, .2)], 6)
    for i in range(6): a = PI / 3 * i; f = lambda u, y, z, a=a: (math.sin(a) * z + math.cos(a) * u, y, math.cos(a) * z - math.sin(a) * u); m.rings([[f(-.2, .12, z), f(.2, .12, z), f(0, .72, z)] for z in (.33, .4)]); m.box(.42 * math.sin(a + PI / 6), .42 * math.cos(a + PI / 6), .06, .06, -.12, .75, .4)
    m.lathe([(.3, .18), (.26, .9), (.17, 1.0), (.17, 1.55), (.2, 1.62), (.02, 2.7)], 6)
    for i in range(6): a = PI / 3 * i; [crocket(m, r * math.sin(a), y, r * math.cos(a), .07, math.sin(a), math.cos(a)) for r, y in ((.13, 1.95),)]
    m.lathe([(.03, 2.6), (.09, 2.7), (.02, 2.85)], 5); return m


def outside(Y):
    prof = lambda e, h: [(0, 0), (e * .4, .05), (e, h * .6), (e, h), (0, h + .12)]; O2 = [(XW, T_ + 6.5), *COUT[3:14], (XW, -T_ - 6.5), (GI, -GI * math.tan(PI / 16)), (GI, GI * math.tan(PI / 16))]
    moulding(Y, "sandstone", "choir cornice", O2, prof(.4, .45), EAVE - .4); [moulding(Y, "sandstone", "choir strings", OUT[::-1], prof(.16, .14), y, closed=False) for y in (F + 4.1,)]
    n = len(C)
    for i in [*range(3, 14), 2, 15]:
        if i in (2, 15): s = 1 if i == 2 else -1; p, d = (15.75, s * (T_ + 6.5)), (0, s)
        else: p = COUT[i]; c = C[i]; d = (p[0] - c[0], p[1] - c[1]); l = math.hypot(*d); d = (d[0] / l, d[1] / l)
        if i in (3, 13): d = (0, 1 if p[1] > 0 else -1); p = (C[i][0], p[1])
        f = _F(p[0] - d[0] * .12, p[1] - d[1] * .12, facing(d)); Y.share("choir ashlar", "choir buttresses", 0, lambda: buttress([(7.0, 2.15), (14.0, 1.85), (F + 18.6, 1.6), (F + 27.5, .95), (EAVE - .5, .7)], 1.15), f.place(0, 0, 0))
        Y.share("sandstone", "buttress pinnacles", 0, lambda: pinnacle(.72, 2.0, 3.0, 3), f.place(0, EAVE + .05, .25)); Y.share("sandstone", "buttresses' tabernacles", 0, taber, f.place(0, F + 19.55, 0)); BUTT.append((f.place(0, F + 20.0, 1.28), i))
        Y.share("sandstone", "gargoyles", 0, gargoyle, f.place(0, EAVE - .75, .6)); Y.share("sandstone", "buttresses' panels", 0, lambda: tracery(.8, 0, 2.6, 2, t=.07, d=.1, rich=False, far=True), f.place(0, F + 24.0, 1.0))
    E = offset(O2, .1)
    for (x, z), yaw, w in along(E, 20, True): Y.share("sandstone", "choir's parapet", r4(w), lambda w=w: balustrade(w - .1, 1.05, step=.45), SITE.place(x, EAVE + .05, z, yaw))
    R = offset(O2, -.75); r0, r1 = (19.0, 0), (PX, 0); y0, y1 = EAVE + .1, F + 41.2; b = Buf(); m = len(R)
    g = Buf(); g.flat(offset(O2, .2), EAVE + .07); Y.put("lead", "choir gutter", g)
    for i, (p, q) in enumerate(zip(R, R[1:] + R[:1])):
        c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); near = lambda p: r0 if p[0] < 21 else (r1 if p[0] > 29 else (p[0] if 21 <= p[0] <= 29 else 0, 0)); A_, B_ = near(p), near(q); pts = [(p[0], y0, p[1]), (q[0], y0, q[1]), (B_[0], y1, B_[1]), (A_[0], y1, A_[1])]; b.poly(pts, (c[0] - (A_[0] + B_[0]) / 2, 3, c[1]))      # (outward from the ridge over it)
    Y.put("slate", "choir roof", b, about="the choir's steep slate roof, its ridge 41 m up"); k = M3(); k.beam((r0[0], y1 + .05, 0), (r1[0], y1 + .05, 0), .3, .16)
    for i in range(32): x = r0[0] + .3 + (r1[0] - r0[0] - .6) * i / 31; k.beam((x, y1 + .1, 0), (x, y1 + .6, 0), .05, .05); k.beam((x - .16, y1 + .3, 0), (x + .16, y1 + .5, 0), .04, .04)
    k.beam((r0[0], y1 + .28, 0), (r1[0], y1 + .28, 0), .04, .04); Y.put("verdigris", "choir's ridge cresting", k); c = M3(); c.lathe([(.18, y1), (.1, y1 + .5), (.3, y1 + .8), (.1, y1 + 1.1), (.05, y1 + 1.2)], 8, PX, 0); cross(c, PX, y1 + 1.0, 0, 2.6, .09, PI / 2); Y.put("gilt", "choir's cross", c)
    e = M3(); e.lathe([(.18, y1), (.08, y1 + .6), (.22, y1 + .85), (.05, y1 + 1.1)], 8, r0[0], 0); y = y1 + 1.0; x = r0[0]; ellipsoid(e, (x, y + .55, 0), (.16, .4, .2), 8, 5); ellipsoid(e, (x - .05, y + 1.1, 0), (.16, .13, .11), 7, 4); e.beam((x - .15, y + 1.1, 0), (x - .36, y + 1.02, 0), .06, .06)
    for s in (-1, 1): [e.beam((x, y + .75, s * .15), (x, y + 1.15 - .33 * j, s * (.72 - .05 * j)), .06, .16) for j in range(5)]
    [e.beam((x, y + .25, 0), (x, y - .15, .1 * j), .05, .07) for j in (-2, -1, 0, 1, 2)]; Y.put("verdigris", "the eagle on the choir's roof", e)


BUTT = []
def taber():
    """the place of a buttress's figure: a console, a pointed canopy with crockets"""
    m = M3(); m.lathe([(.05, -.35), (.3, 0), (.5, .3), (.55, .45)], 8, 0, 1.28); m.rings([[(-.5, y, .8), (.5, y, .8), (.5, y, 1.75), (-.5, y, 1.75)] for y in (2.75, 2.95)])
    for a, x, z in ((0, 0, 1.72), (PI / 2, .47, 1.28), (-PI / 2, -.47, 1.28)): f = lambda u, y, v: (x + math.cos(a) * u + math.sin(a) * v, y, z - math.sin(a) * u + math.cos(a) * v); m.rings([[f(-.45, 2.8, v), f(.45, 2.8, v), f(0, 3.8, v)] for v in (-.03, .06)])
    m.rings([[(-.4, 2.95, .85), (.4, 2.95, .85), (.4, 2.95, 1.65), (-.4, 2.95, 1.65)], [(-.05, 5.0, .95), (.05, 5.0, .95), (.05, 5.0, 1.05), (-.05, 5.0, 1.05)]]); [crocket(m, s * .22 * (1 - k * .5), 3.7 + .55 * k, 1.35 - .15 * k, .15, s * .7, .7) for s in (-1, 1) for k in (0, 1)]; return m


def gargoyle():
    m = M3(); m.bar([(0, 0, -.2), (0, 0, .1), (0, .05, .7), (0, .16, 1.3)], [(-.14, -.16), (.14, -.16), (.12, .14), (-.12, .14)]); ellipsoid(m, (0, .24, 1.42), (.15, .15, .24), 7, 4); [m.beam((s * .08, .33, 1.35), (s * .16, .5, 1.3), .05, .05) for s in (-1, 1)]; [m.beam((s * .12, -.05, .6), (s * .2, -.3, .75), .07, .07) for s in (-1, 1)]; return m
