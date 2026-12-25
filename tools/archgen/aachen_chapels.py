"""THE CHAPELS ROUND THE OCTAGON. Two are entered: Saint Nicholas and Saint Michael's in the north-west, the Hungarian chapel (Moretti, 1756-67) in the south-west. Saint Anne's,
Saint Matthias's and the chapel of Saints Charles and Hubert are shown from outside, their doors shut."""
from aachen_kit import *

NIC = [(-24, -24.2), (-5.9, -24.2), (-4.4, -23.3), (-4.4, -20.4), (-5.9, -19.5), (-10.7, -19.5), (-10.7, -12.6), (-13.3, -10.0), (-14.5, -11.2), (-14.5, -12.6), (-24, -12.6)]
NICO = [(-24.9, -25.2), (-5.6, -25.2), (-3.5, -23.9), (-3.5, -19.8), (-5.6, -18.5), (-9.6, -18.5), (-9.6, -13.9)]
HC = (-15.1, 15.0); HR = 4.65; HSP = F + 11.9
HUN = [(-8.7, 13.9), (-8.7, 16.1), (-13.8, 21.5), (-16.5, 21.5), (-22.1, 15.9), (-22.1, 13.5), (-16.6, 8.1), (-13.8, 8.1)]
HS = 1 if area(HUN) > 0 else -1
ANNA = [(2.2, 16.2), (2.2, 19.9), (6.0, 21.9), (10.3, 20.4), (11.4, 16.0), (7.3, 14.9)]
MATT = [(12.0, 13.4), (13.0, 16.6), (16.0, 17.9), (19.1, 17.1), (20.9, 14.3), (21.1, 7.9), (14.0, 7.9)]
HUB = [(9.7, -13.3), (11.7, -16.2), (12.2, -21.4), (9.2, -25.0), (3.9, -24.8), (.9, -20.6), (1.1, -16.1), (5.6, -14.9)]
NV, NC = F + 6.6, F + 12.2


def _F(x, z, yaw):
    from pena_kit import Frame; return Frame(x, z, yaw)


def openings(W):
    from aachen_west import hood
    Y = W.Y; hd = lambda Y, o: Y.share("sandstone", "chapel windows' hoods", (r4(o.w), r4(o.spring - o.sill)), lambda: hood(o.w, o.spring - o.sill, .16, .12), o.place(o.t1, o.sill)); stone = "chapel ashlar"
    W.ring(NIC, F, NC + .1, "chapel wall", out=False, bands=[(F + .5, "chapel stone")]); W.ring(NICO, 0, F + 13.0, stone, closed=False, bands=[(.6, "ashlar base")]); W.ring([(-24.9, -11.6), (-24.9, -25.2)], 0, F + 13.0, stone, closed=False, bands=[(.6, "ashlar base")])
    W.ring([(-15.2, -11.6), (-24.9, -11.6)], 0, F + 13.0, stone, closed=False, bands=[(.6, "ashlar base")]); W.op((-21.6, -12.1), (0, 1), 1.5, F + 5.2, F + 8.8, "point", reach=(1, 1), role="chapel stone", dress=[lambda Y, o: (window(Y, o, 2, seed=1, glass="glass chapel", headg="glass head", rich=False), hd(Y, o))]); W.op(rad(10, .0, (GI + 16.48) / 2), ray(10), 2.6, F, F + 4.0, reach=(1.1, 1.1), role="pier marble", floor=F)
    for x, w, n, sp in ((-22.5, 1.5, 2, F + 8.6), (-17.2, 5.0, 5, F + 7.3), (-12.05, 1.7, 2, F + 8.6), (-8.4, 1.7, 2, F + 8.6)): W.op((x, -24.7), (0, -1), w, F + 2.9, sp, "point", reach=(1, 1), role="chapel stone", dress=[lambda Y, o, n=n: (window(Y, o, n, seed=1, glass="glass chapel", headg="glass head", rich=n > 2), hd(Y, o))])
    for p, d in (((-3.95, -21.85), (1, 0)), ((-4.75, -24.1), _n((-5.9, -24.2), (-4.4, -23.3))), ((-4.75, -19.6), _n((-4.4, -20.4), (-5.9, -19.5)))): W.op(p, d, 1.15 if d != (1, 0) else 1.7, F + 2.9, F + 8.9, "point", reach=(.9, .9), role="chapel stone", dress=[lambda Y, o: (window(Y, o, 2, glass="glass story", headg="glass head", rich=False), hd(Y, o))])
    W.op((-10.15, -16.1), (1, 0), 1.7, F + 6.2, F + 9.2, "point", reach=(.9, .9), role="chapel stone", dress=[lambda Y, o: (window(Y, o, 2, glass="glass chapel", headg="glass head", rich=False), hd(Y, o))])
    # the Hungarian chapel: a round room in an eight-cornered block of blue stone
    R = room(); W.ring(R, F, HSP, "stucco", out=False, bands=[(F + .35, "marble plinth")]); W.ring(HUN, 0, F + 15.4, "bluestone pale", skip=(6, 7)); W.op(rad(6, 0, (GI + 16.7) / 2), ray(6), 2.3, F, F + 3.6, reach=(1.2, 1.4), role="pier marble", floor=F)
    from aachen_west import fan
    for a in (45, 90, 135, 180):
        t = math.radians(a); d = (math.cos(t), math.sin(t)); at = (HC[0] + d[0] * 5.6, HC[1] + d[1] * 5.6)
        for y, sp, pr in ((F + 2.9, F + 5.5, "seg"), (F + 8.0, F + 9.6, "seg")):
            if not (a == 135 and y < F + 5): W.op(at, d, 1.75 if a % 90 else 1.5, y, sp, pr, reach=(1.6, 3), role="stucco", dress=[baroque])
    for nm, P_, hide, eave, rows in (("Anna", ANNA, (4, 5), F + 15.6, ((F + 1.5, F + 4.4), (F + 9.0, F + 12.4))), ("Matthias", MATT, (0, 5, 6), F + 15.6, ((F + 2.0, F + 5.0), (F + 9.2, F + 12.6))), ("Hubertus", HUB, (6, 7), F + 12.0, ((F + 1.8, F + 4.2), (F + 6.9, F + 9.9)))):
        W.ring(P_, 0, eave, stone, skip=hide, bands=[(.6, "ashlar base")]); W.ring(offset(P_, -.8), 0, eave, "hidden", out=False, skip=hide); s = 1 if area(P_) > 0 else -1
        for i, (p, q) in enumerate(zip(P_, P_[1:] + P_[:1])):
            L = math.dist(p, q)
            if i in hide or L < 2.6: continue
            d = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); m = ((p[0] + q[0]) / 2 - d[0] * .4, (p[1] + q[1]) / 2 - d[1] * .4)
            for y, sp in rows: W.op(m, d, min(2.2, L - 1.7), y, sp, "point", reach=(.7, .7), role="chapel stone", dress=[lambda Y, o, n=2, i=i: (window(Y, o, n, seed=i, glass="glass chapel", headg="glass head", rich=False), hd(Y, o))])


def _n(p, q): d = math.dist(p, q); n = ((q[1] - p[1]) / d, -(q[0] - p[0]) / d); return n if n[0] > 0 else (-n[0], -n[1])


def room():
    h = math.asin(1.4 / HR); A = sorted((PI / 4 * i + s * h) % (2 * PI) for i in range(8) for s in (-1, 1)); return [(HC[0] + HR * math.cos(a), HC[1] + HR * math.sin(a)) for a in A]


def baroque(Y, o):
    """a leaded window in its stone frame with a keystone"""
    w, h = o.w, o.top - o.sill; pl = o.place(o.t0 + (o.t1 - o.t0) * .6, o.sill); g = Buf(); L = [(u, y - o.sill) for u, y in o.line]
    for i in range(1, len(L) - 1): g.poly([(*L[0], 0), (*L[i], 0), (*L[i + 1], 0)], (0, 0, 1))
    m = M3(); [m.block(x - .02, x + .02, -.03, .03, 0, h - .1 - abs(x) * .2) for x in (-w / 4, 0, w / 4)]; [m.block(-w / 2, w / 2, -.03, .03, y - .02, y + .02) for y in [h * k / 5 for k in range(5)]]; Y.put("iron", "baroque windows' bars", m, [pl]); Y.put("glass pale", "baroque windows", g, [pl], kind="glass"); f = M3(); T = [(u * (1 + .36 / w), y - o.sill + .18) for u, y in o.line[1:-1]]; f.strip(T, [(u, y - o.sill) for u, y in o.line[1:-1]], -.03, .1); [f.block(*sorted((s * w / 2, s * (w / 2 + .18))), -.03, .1, -.02, o.spring - o.sill + .02) for s in (-1, 1)]; f.block(-.13, .13, -.03, .18, h - .06, h + .3); f.block(-w / 2 - .25, w / 2 + .25, -.03, .16, -.16, 0); Y.put("bluestone pale", "baroque windows' frames", f, [o.place(o.t1, o.sill)])


def build(Y): nicholas(Y); hungarian(Y); gothic(Y)


def pier(h, r=.42):
    m = M3(); m.lathe([(r * 1.5, 0), (r * 1.5, .3), (r * 1.15, .45), (r * 1.15, .6), (r, .7), (r, h - .4), (r * 1.15, h - .36), (r * 1.5, h - .08), (r * 1.5, h)], 8, turn=PI / 8); [m.lathe([(.1, .6), (.1, h - .35)], 6, r * math.cos(a), r * math.sin(a)) for a in (0, PI / 2, PI, -PI / 2)]; return m


def nicholas(Y):
    f = POINT(.95); X, Z = [-24, -21, -13.4, -10.7], [-24.2, -18.8, -12.6]; b, r = Buf(), M3(); K = M3()
    B_ = [[(x0, z0), (x1, z0), (x1, z1), (x0, z1)] for x0, x1 in zip(X, X[1:]) for z0, z1 in zip(Z, Z[1:])]; B_[-2] = [(-13.4, -24.2), (-10.7, -24.2), (-10.7, -18.8), (-13.4, -18.8)]
    B_ += [[(-10.7, -24.2), (-7.4, -24.2), (-7.4, -19.5), (-10.7, -19.5)], [(-7.4, -24.2), (-5.9, -24.2), (-4.4, -23.3), (-4.4, -20.4), (-5.9, -19.5), (-7.4, -19.5)], [(-10.7, -12.6), (-13.3, -10.0), (-14.5, -11.2), (-14.5, -12.6)]]
    for P_ in B_: G = [sum(p[j] for p in P_) / len(P_) for j in (0, 1)]; cells(P_, G, NV, NC, f, 8, 4, b); ribs(P_, G, NV, NC, f, .15, .18, 7, r); K.lathe([(.02, NC - .3), (.24, NC - .28), (.24, NC - .18), (.1, NC)], 8, *G)
    for z in (-18.8,): r.bar([(x, NV + (NC - NV) * f((x - (X[1] + X[2]) / 2) / 3.8), z) for x in [X[1] + 7.6 * i / 12 for i in range(13)]], [(-.17, .05), (-.17, -.15), (-.08, -.26), (.08, -.26), (.17, -.15), (.17, .05)])
    for x in X[1:3]: [r.bar([(x, NV + (NC - NV) * f(t), (a + c) / 2 + (c - a) / 2 * t) for t in (-math.cos(PI * i / 10) for i in range(11))], [(-.17, .05), (-.17, -.15), (-.08, -.26), (.08, -.26), (.17, -.15), (.17, .05)]) for a, c in zip(Z, Z[1:])]
    Y.put("chapel vault", "Saint Nicholas's vault", b); Y.put("chapel stone", "Saint Nicholas's ribs", r); Y.put("gilt", "Saint Nicholas's keystones", K); fl = Buf(); fl.flat(NIC, F); Y.put("chapel floor", "Saint Nicholas's floor", fl, walked=True)
    P_ = [(-21, -18.8), (-13.4, -18.8)]; [Y.share("chapel stone", "Saint Nicholas's piers", 0, lambda: pier(NV - F + .1), SITE.place(x, F, z)) for x, z in P_]; half = [(-21, -24.1), (-13.4, -24.1), (-10.8, -24.1), (-7.4, -24.1), (-21, -12.7), (-10.8, -19.4), (-7.4, -19.6), (-23.9, -18.8), (-14.4, -12.6)]; [Y.share("chapel stone", "Saint Nicholas's wall shafts", 0, lambda: M3().lathe([(.24, 0), (.24, .5), (.15, .6), (.15, NV - F - .35), (.26, NV - F - .1), (.26, NV - F + .05)], 8), SITE.place(x, F, z)) for x, z in half]
    # outside: buttresses, parapet, the steep roof with its dormers
    for (x, z), d in (((-20.6, -25.1), (0, -1)), ((-13.6, -25.1), (0, -1)), ((-10.4, -25.1), (0, -1)), ((-5.7, -25.1), (.4, -.92)), ((-24.8, -25.1), (-.707, -.707)), ((-24.8, -11.7), (-.707, .707)), ((-3.6, -23.8), (.9, -.44)), ((-3.6, -19.9), (.9, .44)), ((-5.7, -18.6), (.4, .92))): f_ = _F(x, z, facing(d)); Y.share("chapel ashlar", "Saint Nicholas's buttresses", 0, lambda: buttress([(5.5, 1.1), (F + 10.6, .8), (F + 12.4, .35)], .8), f_.place())
    moulding(Y, "sandstone", "Saint Nicholas's cornice", [(-24.9, -11.6), *NICO], [(0, 0), (.1, .05), (.32, .2), (.32, .32), (0, .4)], F + 12.7, closed=False, out=-1 if False else 1)
    e, y0, y1 = .35, F + 13.05, F + 20.6; b = Buf(); q = lambda x, z, y: (x, y, z); a = (-24.9 - e, -25.2 - e, -9.6 + e); s0, s1 = -11.2, -18.4
    b.poly([q(a[0], a[1], y0), q(a[2], a[1], y0), q(-13.4, s1, y1), q(-20.6, s1, y1)], (0, 1, -1)); b.poly([q(a[0], s0, y0), q(-14.6, s0, y0), q(-13.4, s1, y1), q(-20.6, s1, y1)], (0, 1, 1)); b.poly([q(-14.6, s0, y0), q(a[2], -13.6, y0), q(-13.4, s1, y1)], (1, 1, 1)); b.poly([q(a[0], a[1], y0), q(a[0], s0, y0), q(-20.6, s1, y1)], (-1, 1, 0)); b.poly([q(a[2], a[1], y0), q(a[2], -13.6, y0), q(-13.4, s1, y1)], (1, 1, 0)); Y.put("slate", "Saint Nicholas's roof", b)
    c = [(-9.4, -25.2 - e), (-5.6, -25.2 - e), (-3.2, -24.0), (-3.2, -19.7), (-5.6, -18.2), (-9.4, -18.2)]; b = Buf(); y1 = F + 17.4; b.poly([q(*c[0], y0), q(*c[1], y0), q(-6.2, -21.85, y1), q(-11.5, -21.85, y1)], (0, 1, -1)); b.poly([q(*c[5], y0), q(*c[4], y0), q(-6.2, -21.85, y1), q(-11.5, -21.85, y1)], (0, 1, 1)); [b.poly([q(*c[i], y0), q(*c[i + 1], y0), q(-6.2, -21.85, y1)], (1, 1, (-1, 0, 1)[i - 1])) for i in (1, 2, 3)]; Y.put("slate", "Saint Nicholas's choir roof", b)
    d, dr = M3(), M3()
    for x in (-19.5, -14.8): d.block(x - .4, x + .4, -22.4, -21.0, F + 16.0, F + 17.5); dr.rings([[(x + sx * r_, y, -22.0 + sz * r_) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r_ in ((F + 17.45, .6), (F + 19.4, .03))])
    Y.put("dormer red", "Saint Nicholas's dormers", d); Y.put("slate", "Saint Nicholas's dormers' roofs", dr); space("Saint Nicholas", NIC, F - .05, NC - .6)


def hungarian(Y):
    R = room(); n = len(R); fl = Buf(); fl.flat(R, F); Y.put("chapel marble floor", "Hungarian chapel floor", fl, walked=True); moulding(Y, "stucco white", "Hungarian chapel's cornice", R, [(0, 0), (.08, .02), (.12, .2), (.3, .42), (.42, .5), (.42, .62), (0, .7)], HSP - .75, out=-1); moulding(Y, "stucco white", "Hungarian chapel's string", R, [(0, 0), (.1, .03), (.16, .14), (0, .2)], F + 7.1, out=-1)
    b = Buf(); H = 4.35; m = 7
    for j in range(m):
        t0, t1 = PI / 2 * j / m, PI / 2 * (j + 1) / m
        for p, q in zip(R, R[1:] + R[:1]): g = lambda p, t: (HC[0] + (p[0] - HC[0]) * max(.06, math.cos(t)), HSP + H * math.sin(t), HC[1] + (p[1] - HC[1]) * max(.06, math.cos(t))); b.poly([g(p, t0), g(q, t0), g(q, t1), g(p, t1)], (0, -1, 0))
    b.flat([(HC[0] + (p[0] - HC[0]) * .061, HC[1] + (p[1] - HC[1]) * .061) for p in R], HSP + H, False); Y.put("stucco dome", "Hungarian chapel's dome", b)
    s, g = M3(), M3()
    for i in range(8):
        a = PI / 8 + PI / 4 * i; f = lambda t, r=4.62: (HC[0] + r * math.cos(t) * math.cos(a), HSP + H * math.sin(t), HC[1] + r * math.cos(t) * math.sin(a)); s.bar([f(t) for t in [PI / 2 * .84 * j / 8 for j in range(9)]], [(-.16, .06), (-.16, -.08), (-.06, -.12), (.06, -.12), (.16, -.08), (.16, .06)])
        for j in range(3, 7): t = PI / 2 * .84 * j / 8; p = f(t, 4.5); ellipsoid(g, (p[0], p[1] - .1, p[2]), (.09, .07, .09), 6, 3)
        c = (HC[0] + 4.55 * math.cos(a), HC[1] + 4.55 * math.sin(a)); q = _F(*c, facing((-math.cos(a), -math.sin(a)))); Y.share("stucco white", "Hungarian chapel's pilasters", 0, lambda: _pil()[0], q.place(0, F, 0)); Y.share("gilt", "Hungarian chapel's capitals", 0, lambda: _pil()[1], q.place(0, F, 0))
    for i in range(16): a = 2 * PI * i / 16; L = 1.25 if i % 2 else .95; y = HSP + H - .1; g.rings([[(HC[0] + r * math.cos(a) - w * math.sin(a), y + d - .1 * r, HC[1] + r * math.sin(a) + w * math.cos(a)) for w, d in ((-e, 0), (e, 0), (e, .04), (-e, .04))] for r, e in ((.35, .1), (L, .015))])
    g.lathe([(.4, HSP + H - .18), (.4, HSP + H - .08), (.02, HSP + H)], 14, *HC); g.lathe([(.02, HSP + H - .28), (.36, HSP + H - .17), (.05, HSP + H - .1)], 14, *HC); Y.put("stucco white", "Hungarian chapel's ribs", s); Y.put("gilt", "Hungarian chapel's sun", g)
    moulding(Y, "bluestone pale", "Hungarian chapel's base", HUN[:7], [(0, 0), (.14, 0), (.14, .9), (.06, 1.05), (0, 1.05)], 0, closed=False, out=HS); moulding(Y, "bluestone pale", "Hungarian chapel's entablature", HUN[:7], [(0, 0), (.08, .02), (.08, .5), (.14, .55), (.14, 1.1), (.5, 1.5), (.6, 1.55), (.6, 1.8), (0, 1.95)], F + 10.6, closed=False, out=HS)
    P_, C_ = M3(), M3(); S = [(1, .28), (1, .72), (2, .13), (2, .87), (3, .16), (3, .84), (4, .28), (4, .72), (0, .12), (0, .88)]; m = area(HUN) > 0
    for i, t in ((1, .1), (1, .27), (1, .73), (1, .9), (2, .1), (2, .9), (3, .1), (3, .27), (3, .73), (3, .9), (4, .15), (4, .85), (0, .15), (0, .85)):
        p, q = HUN[i], HUN[i + 1]; L = math.dist(p, q); d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); N = (d[1], -d[0]) if m else (-d[1], d[0]); x, z = p[0] + d[0] * L * t, p[1] + d[1] * L * t; f = _F(x, z, facing(N)); Y.share("bluestone pale", "Hungarian chapel's outer pilasters", 0, _opil, f.place(0, 0, 0))
    y0 = F + 12.5; I = offset(HUN, -.35); W = Buf(); [W.poly([(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], F + 15.4, q[1]), (p[0], F + 15.4, p[1])], (0, 0, 0)) for p, q in ()]; moulding(Y, "bluestone pale", "Hungarian chapel's attic cornice", HUN[:7], [(0, 0), (.1, .05), (.3, .2), (.3, .34), (0, .4)], F + 15.05, closed=False, out=HS)
    b = Buf(); c = (sum(p[0] for p in HUN) / 8, sum(p[1] for p in HUN) / 8); O = offset(HUN, .25); m = 7; pr = lambda t: (math.cos(t * PI / 2) ** .72, math.sin(t * PI / 2))
    for j in range(m):
        (k0, h0), (k1, h1) = pr(j / (m + .8)), pr((j + 1) / (m + .8)); g = lambda p, k, h: (c[0] + (p[0] - c[0]) * k, F + 15.4 + 6.2 * h, c[1] + (p[1] - c[1]) * k)
        for p, q in zip(O, O[1:] + O[:1]): b.poly([g(p, k0, h0), g(q, k0, h0), g(q, k1, h1), g(p, k1, h1)], (((p[0] + q[0]) / 2 - c[0]), 4, (p[1] + q[1]) / 2 - c[1]))
    k, h = pr(m / (m + .8)); b.flat([(c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k) for p in O], F + 15.4 + 6.2 * h); Y.put("dome lead", "Hungarian chapel's outer dome", b); t = M3(); y = F + 15.4 + 6.2 * h - .1; t.lathe([(1.7, y), (1.5, y + .3), (.9, y + .5), (.75, y + 1.3), (1.0, y + 1.4), (.9, y + 1.6), (.3, y + 2.1), (.12, y + 2.5), (.22, y + 2.7), (.03, y + 3.1)], 8, *c); Y.put("dome lead", "Hungarian chapel's finial", t); space("Hungarian chapel", R, F - .05, HSP + 3)


_P = []
def _pil():
    if not _P:
        m, c = M3(), M3(); h = 6.9; m.block(-.42, .42, -.2, .16, 0, .9); m.block(-.34, .34, -.2, .1, .9, h - .8); m.block(-.4, .4, -.2, .16, h - .14, h); m.block(-.34, .34, -.2, .1, h + .35, 11.1); m.block(-.2, .2, .08, .13, 1.5, h - 1.4)
        c.block(-.35, .35, -.1, .12, h - .8, h - .72); [c.rings([[(x + u * k, y, z) for u, z in ((-.09, .08), (.09, .08), (.05, .08 + e), (-.05, .08 + e))] for y, k, e in ((h - .72, 1, .05), (h - .45, 1.1, .1), (h - .3, .5, .2))]) for x in (-.24, 0, .24)]; [c.rings([[(s * .3 + .1 * math.cos(q), h - .26 + .1 * math.sin(q), z) for q in [PI / 4 * i for i in range(8)]] for z in (.05, .22)]) for s in (-1, 1)]; [c.lathe([(.02, 9.2 + dy), (.1, 9.25 + dy), (.02, 9.4 + dy)], 6, 0, .1) for dy in (0, .5, 1.0)]; _P.extend((m, c))
    return _P


def _opil():
    m = M3(); h = F + 10.6; m.block(-.5, .5, -.1, .26, 0, 1.3); m.block(-.42, .42, -.1, .18, 1.3, h - .55); m.block(-.5, .5, -.1, .24, h - .14, h); [m.block(-.5, .5, -.1, .22, y, y + .1) for y in (1.3, 1.55)]
    for s in (-1, 1): m.rings([[(s * .38 + .16 * math.cos(q), h - .32 + .16 * math.sin(q), z) for q in [PI / 5 * i for i in range(10)]] for z in (.1, .3)]); hoop(m, (s * .38, h - .32), .08, .035, .06, 8, z=.31)
    m.block(-.3, .3, .1, .26, h - .42, h - .22); return m


def gothic(Y):
    prof = [(0, 0), (.1, .05), (.34, .22), (.34, .36), (0, .42)]
    for nm, P_, hide, eave, tip in (("Anna", ANNA, (4, 5), F + 15.6, F + 20.6), ("Matthias", MATT, (0, 5, 6), F + 15.6, F + 20.6), ("Hubertus", HUB, (6, 7), F + 12.0, F + 17.0)):
        n = len(P_); s = 1 if area(P_) > 0 else -1; moulding(Y, "sandstone", f"{nm}'s cornice", P_, prof, eave - .4); ys = (F + 7.0,) if nm != "Hubertus" else (F + 5.6,); [moulding(Y, "sandstone", f"{nm}'s string", P_, [(0, 0), (.18, .04), (.18, .16), (0, .3)], y) for y in ys]
        for i, (p, q) in enumerate(zip(P_, P_[1:] + P_[:1])):
            if i in hide: continue
            L = math.dist(p, q); d = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); Y.share("sandstone", f"chapels' parapets", r4(L), lambda L=L: balustrade(L - .5, 1.0, step=.8), SITE.place((p[0] + q[0]) / 2 + d[0] * .12, eave, (p[1] + q[1]) / 2 + d[1] * .12, facing(d)))
        for i, p in enumerate(P_):
            if i in hide and (i - 1) % n in hide: continue
            a, b = P_[i - 1], P_[(i + 1) % n]; d1, d2 = [((v[1] - u[1]) / math.dist(u, v) * s, -(v[0] - u[0]) / math.dist(u, v) * s) for u, v in ((a, p), (p, b))]; d = (d1[0] + d2[0], d1[1] + d2[1])
            if i in hide: d = d1
            elif (i - 1) % n in hide: d = d2
            l = math.hypot(*d); d = (d[0] / l, d[1] / l); f = _F(p[0] - d[0] * .15, p[1] - d[1] * .15, facing(d)); hb = nm == "Hubertus"
            Y.share("chapel ashlar", "chapels' buttresses", hb, lambda: buttress([(4.6, 1.15), (F + (5.6 if hb else 8.4), .9), (F + (11.4 if hb else 14.8), .55)], .72), f.place()); Y.share("sandstone", "chapels' pinnacles", 0, lambda: pinnacle(.5, 1.5, 2.2, 1), f.place(0, eave, .2)); Y.share("sandstone", "chapels' tabernacles", 0, small, f.place(0, F + (6.3 if hb else 8.2), -.12 if hb else 0)); FIG.append((f.place(0, F + (6.6 if hb else 8.5), .86 if hb else .98), nm, i))
        g = Buf(); g.flat(offset(P_, .2), eave + .03); Y.put("lead", f"{nm}'s gutter", g); Y.put("slate" if nm != "Matthias" else "roof stone", f"{nm}'s roof", spire(offset(P_, -.7), eave + .05, tip)); t = M3(); G = [sum(p[j] for p in P_) / n for j in (0, 1)]; G = [sum(p[j] for p in offset(P_, -.7)) / n for j in (0, 1)]; t.lathe([(.14, tip - .5), (.2, tip - .1), (.06, tip), (.18, tip + .3), (.02, tip + .8)], 7, *G); Y.put("lead", f"{nm}'s finial", t)


FIG = []
def small():
    m = M3(); m.lathe([(.03, -.3), (.2, .05), (.33, .25), (.33, .33)], 7, 0, .98); m.box(0, .9525, .8, .805, 2.15, 2.3); m.rings([[(-.36, 2.3, .62), (.36, 2.3, .62), (.36, 2.3, 1.34), (-.36, 2.3, 1.34)], [(-.03, 3.7, .7), (.03, 3.7, .7), (.03, 3.7, .78), (-.03, 3.7, .78)]]); m.rings([[(-.36, 2.2, z), (.36, 2.2, z), (0, 2.95, z)] for z in (1.3, 1.38)]); return m
