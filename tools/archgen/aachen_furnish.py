"""THE FURNISHING: Barbarossa's chandelier, Charlemagne's throne, the high altar with the Pala d'Oro, the ambo of Henry II, the two golden shrines, the Madonna in her rays, the
she-wolf and the pine cone, stalls, chairs, lamps, the altars of the two chapels -- and the statues."""
from aachen_kit import *
import numpy as np
from aachen_west import TB, WX
from aachen_choir import BUTT, FC, STAT
from aachen_chapels import FIG, HC, HR
from statuary import madonna, statue

RY = F + 4.0                                     # the chandelier's ring
_F = PK.Frame
STATUES = {}
E_, W_, S_, N_ = PI / 2, -PI / 2, 0.0, PI        # yaws that turn +z to the east, the west ...


def build(Y):
    chandelier(Y); throne(Y); altar(Y); ambo(Y); shrines(Y); rays(Y); hall(Y); seats(Y); lamps(Y); organ(Y); nicholas(Y); hungarian(Y); figures()


def chandelier(Y):
    """THE BARBAROSSA CHANDELIER (between 1165 and 1170): the wall of the heavenly Jerusalem in eight arcs, sixteen towers, forty-eight candles; gilt copper, 4.16 m across"""
    R = 2.08; pts = [(R * math.cos(PI / 4 * i + PI / 8), R * math.sin(PI / 4 * i + PI / 8)) for i in range(8)]; m, cr, w, wi = M3(), M3(), Buf(), Buf(); wax, fl, ir = M3(), M3(), M3()
    def arc(i, t, e=0): p, q = pts[i], pts[(i + 1) % 8]; b = .3 * (1 - (2 * t - 1) ** 2); mx, mz = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t; a = PI / 4 * (i + 1); k = 1 + 0; return (mx + math.cos(a) * (b + e), mz + math.sin(a) * (b + e))
    for i in range(8):
        T = [j / 10 for j in range(11)]
        for (y0, y1), e in (((.0, .09), .015), ((.36, .45), .015), ((.09, .36), 0)):
            for s in (1, -1):
                for t0, t1 in zip(T, T[1:]): a, b = arc(i, t0, s * e + s * .012), arc(i, t1, s * e + s * .012); (w if s > 0 else wi).poly([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (s * a[0], 0, s * a[1])) if e == 0 else None
            if e: m.rings([[(arc(i, t, d)[0], y, arc(i, t, d)[1]) for d, y in ((-e, y0), (e, y0), (e, y1), (-e, y1))] for t in T])
        for j in range(26): t = (j + .5) / 26; x, z = arc(i, t); a = math.atan2(z, x); h = .1 if j % 2 else .07; cr.rings([[(x - math.sin(a) * u, y, z + math.cos(a) * u) for u in (-k, k)] + [(x + .012 * math.cos(a) - math.sin(a) * u, y, z + .012 * math.sin(a) + math.cos(a) * u) for u in (k, -k)] for y, k in ((.44, .03), (.44 + h * .6, .034), (.44 + h, .008))])
        for h_ in (0, .5):
            for d in (.125, .25, .375):
                x, z = arc(i, h_ + d); m.lathe([(.012, .45), (.012, .58), (.03, .6), (.012, .62), (.05, .68), (.062, .72), (.0, .7)], 5, x, z); wax.lathe([(.026, .7), (.026, .95), (.0, .96)], 5, x, z); fl.lathe([(.0, .96), (.013, .985), (.0, 1.03)], 4, x, z)
        x, z = arc(i, .5); lantern(m, x, z, .2, 1.0, 6); x, z = pts[i]; lantern(m, x * 1.03, z * 1.03, .27, 1.28, 4 if i % 2 else 8, PI / 4 * i + PI / 8)
    r = lambda a, b, t=.014: ir.beam(a, b, t, t); N = [(1.05 * math.cos(PI / 2 * j), 1.75, 1.05 * math.sin(PI / 2 * j)) for j in range(4)]; top = (0, 2.7, 0)
    for j, n in enumerate(N):
        for i in range(8):
            a = PI / 4 * i + PI / 8
            if abs(((a - PI / 2 * j + PI) % (2 * PI)) - PI) < PI / 4 + .01: r((pts[i][0], .45, pts[i][1]), n); ellipsoid(m, tuple(.5 * (u + v) for u, v in zip((pts[i][0], .45, pts[i][1]), n)), (.05, .05, .05), 5, 3)
        ellipsoid(m, n, (.1, .1, .1), 6, 3); r(n, top)
    m.lathe([(.02, 2.45), (.2, 2.6), (.26, 2.8), (.2, 3.0), (.07, 3.08), (.09, 3.2), (.02, 3.3)], 12); at = [SITE.place(0, RY, 0)]; Y.put("gilt copper", "Barbarossa's chandelier", m, at, "THE BARBAROSSA CHANDELIER, given between 1165 and 1170: 4.16 m across, sixteen towers, forty-eight candles"); Y.put("gilt copper", "the chandelier's battlements", cr, at); Y.put("chandelier words", "the chandelier's inscribed band", w, at); Y.put("gilt copper", "the chandelier's band inside", wi, at); Y.put("wax", "the chandelier's candles", wax, at); Y.put("flame", "the chandelier's flames", fl, at); Y.put("iron", "the chandelier's rods", ir, at)
    # its chain: links by turns, thickening towards the vault
    L = CROWN - .12 - (RY + 3.28); n = 72; e = L / n
    for i in range(n): k = 1 + .45 * i / n; Y.share("iron", "the chandelier's chain", i // 24, lambda k=1 + .45 * (i // 24) / 3: _link(e), SITE.place(0, RY + 3.28 + e * i, 0, PI / 2 * (i % 2)))


def _link(e):
    m = M3(); w = .055; P_ = [(-w, .06), (-w, e - .02), (0, e + .045), (w, e - .02), (w, .06), (0, -.0)]; m.rings([[(x * k, y + d, z) for k, d, z in ((1.25, 0, -.013), (1.25, 0, .013), (.78, 0, .013), (.78, 0, -.013))] for x, y in P_], loop=True); return m


def lantern(m, x, z, w, h, n, turn=0):
    """a little tower: foot, open storey of posts with an arch, a smaller storey, a roof and a knob"""
    f = lambda r, y0, y1, k=1.0: m.rings([[(x + r * q * math.cos(2 * PI * i / n + turn), y, z + r * q * math.sin(2 * PI * i / n + turn)) for i in range(n)] for y, q in ((y0, 1), (y1, k))]); r = w * .62; b = -.12
    f(r * 1.15, b, b + .05); f(r * 1.05, b + .4 * h, b + .45 * h); [m.box(x + r * .92 * math.cos(2 * PI * i / n + turn), z + r * .92 * math.sin(2 * PI * i / n + turn), w * .16, w * .16, b + .05, b + .4 * h) for i in range(n)]; f(r * .75, b + .45 * h, b + .5 * h); [m.box(x + r * .58 * math.cos(2 * PI * i / n + turn), z + r * .58 * math.sin(2 * PI * i / n + turn), w * .12, w * .12, b + .5 * h, b + .72 * h) for i in range(n)]
    f(r * .8, b + .72 * h, b + .76 * h); f(r * .72, b + .76 * h, b + .95 * h, .12); ellipsoid(m, (x, b + .985 * h, z), (.03, .04, .03), 6, 4); [m.block(x - .0 - .01, x + .01, z - .01, z + .01, b, b + .01) for _ in ()]


def throne(Y):
    """CHARLEMAGNE'S THRONE: four slabs of Parian marble held by bronze clamps, on four pillars, six steps before it, the altar of Saint Nicasius behind"""
    m, st, br, wd = M3(), M3(), M3(), M3(); X = -9.95; w = 1.16; y0 = G2
    for i in range(6): st.block(X - .3 * i - (.32 if i < 5 else 0) , X - .3 * i, -w / 2, w / 2, y0 + (.0 if i < 1 else .2 * i - .02), y0 + .2 * (i + 1) - .0) if i < 5 else None
    for i in range(1, 5): st.block(X - .3 * i - .32, X - .3 * i - .02, -w / 2 + .03, w / 2 - .03, y0, y0 + .2 * i - .02)
    a, b = X - 1.5, X - 2.62; st.block(b, a, -w / 2 - .02, w / 2 + .02, y0 + 1.02, y0 + 1.2); [st.block(x - .13, x + .13, z - .13, z + .13, y0, y0 + 1.02) for x in (a - .16, b + .16) for z in (-w / 2 + .15, w / 2 - .15)]; Y.put("throne steps", "steps and pillars of the throne", st, about="the six steps and the four stone pillars of the throne"); y = y0 + 1.2; f = a - .28
    side = [(f, y), (f, y + .72), (f - .06, y + .76), (f - .22, y + .72), (f - .4, y + .8), (f - .52, y + .98), (f - .62, y + 1.0), (f - .82, y + 1.0), (f - .82, y)]
    def plate(P_, z0, z1): Q, T = earclip([(u, v) for u, v in P_]); n = len(Q); m.tris([(u, v, z0) for u, v in Q] + [(u, v, z1) for u, v in Q], [t for t in T] + [(c + n, b_ + n, a_ + n) for a_, b_, c in T] + [t for i in range(n) for j in ((i + 1) % n,) for t in ((j, i, i + n), (j, i + n, j + n))])
    for s in (-1, 1): plate(side, *sorted((s * .47, s * .405)))
    B_ = [(-.405, 0), (.405, 0), (.405, 1.12), (.33, 1.15), (.25, 1.27), (.12, 1.36), (0, 1.38), (-.12, 1.36), (-.25, 1.27), (-.33, 1.15), (-.405, 1.12)]; Q, T = earclip(B_); n = len(Q); m.tris([(x, y + v, u) for x in (f - .84, f - .77) for u, v in Q], [t for t in T] + [(c + n, b_ + n, a_ + n) for a_, b_, c in T] + [t for i in range(n) for j in ((i + 1) % n,) for t in ((j, i, i + n), (j, i + n, j + n))])
    m.block(f - .06, f, -.405, .405, y, y + .5); Y.put("parian", "Charlemagne's throne", m, about="CHARLEMAGNE'S THRONE: Parian marble, bronze clamps, an oak seat"); wd.block(f - .77, f - .06, -.4, .4, y + .44, y + .49); wd.block(f - .72, f - .1, -.38, .38, y + .02, y + .06); Y.put("oak dark", "the throne's oak seat", wd)
    for s in (-1, 1):
        for v in (.12, .55): br.block(f - .1, f + .012, *sorted((s * .46, s * .482)), y + v, y + v + .05); br.block(f - .002, f + .012, *sorted((s * .3, s * .482)), y + v, y + v + .05); br.block(f - .86, f - .7, *sorted((s * .46, s * .482)), y + v, y + v + .05)
    Y.put("window bronze", "the throne's clamps", br); n_ = M3(); n_.block(b - 1.05, b - .2, -.7, .7, G2, G2 + .92); n_.block(b - 1.1, b - .15, -.76, .76, G2 + .92, G2 + 1.05); Y.put("throne steps", "Saint Nicasius's altar", n_); c = M3()
    for z in (-1.6, 1.6): [c.lathe([(.12, 0), (.12, .04), (.03, .08), (.025, .85), (.05, .9), (.02, .95)], 8, x, z) for x in (X + .25, X - 1.5, X - 3.0)]; c.bar([(X + .25 - 3.25 * i / 8, .82 - .14 * (1 - abs((i % 4) / 2 - 1)), z) for i in range(9)], [(-.018, -.018), (.018, -.018), (.018, .018), (-.018, .018)])
    Y.put("window bronze", "chains beside the throne", c, [SITE.place(0, G2, 0)])


def altar(Y):
    """the high altar: marble slabs, before them the Pala d'Oro of about 1020"""
    m = M3(); x0, x1 = 12.75, 13.85; y = F + .30; w = 1.3; m.block(x0, x1, -w, w, y, y + .98); m.block(x0 - .12, x1 + .12, -w - .1, w + .1, y + .98, y + 1.12); m.block(x0 - .08, x1 + .05, -w - .04, w + .04, y, y + .1); Y.put("altar marble", "high altar", m, about="THE HIGH ALTAR in the eastern bay, the Pala d'Oro before it"); b = Buf(); X = x0 - .05; b.poly([(X, y + .1, -w + .04), (X, y + .1, w - .04), (X, y + .96, w - .04), (X, y + .96, -w + .04)], (-1, 0, 0)); Y.put("pala", "Pala d'Oro", b)
    g = M3(); rim = lambda a, b_, c, d: g.block(X - .035, X + .04, a, b_, c, d); W = w - .04; H = .86; y1 = y + .1; [rim(-W, W, y1 + v - .015, y1 + v + .015) for v in (.0, .86)]; [rim(*sorted((s * W * .6, s * W)), y1 + v - .015, y1 + v + .015) for v in (.285, .575) for s in (-1, 1)]; [rim(z - .015, z + .015, y1, y1 + .86) for z in (-W, -W * .6, W * .6, W)]; mm = [(.23 * math.cos(2 * PI * i / 20), .43 + .41 * math.sin(2 * PI * i / 20)) for i in range(20)]
    g.rings([[(X - d, y1 + .43 + (v - .43) * k, u * k) for u, v in mm] for d, k in ((-.02, 1.06), (.04, 1.05), (.04, .93), (-.02, .92))]) if False else None
    ring_ = lambda cz, cy, ru, rv, t: g.rings([[(X - d, y1 + cy + (rv + e) * math.sin(a), cz + (ru + e) * math.cos(a)) for d, e in ((0, 0), (.035, .0), (.035, t), (0, t))] for a in (2 * PI * i / 18 for i in range(18))], loop=True); ring_(0, .43, .2, .4, .025); [ring_(s * W * .42, c, .11, .11, .02) for s in (-1, 1) for c in (.285, .575)]; Y.put("gilt", "the Pala's ridges", g); c = M3()
    for s in (-1, 1): c.lathe([(.11, 0), (.11, .03), (.03, .07), (.02, .25), (.05, .3), (.02, .34), (.02, .42), (.06, .46), (.0, .46)], 8, x0 + .35, s * 1.05); c.lathe([(.2, -1.12), (.2, -1.06), (.05, -1.0), (.035, -.2), (.08, -.12), (.035, -.05), (.035, .2), (.11, .27), (.0, .27)], 8, x0 - .4, s * 1.75)
    Y.put("gilt", "altar candlesticks", c, [SITE.place(0, y + 1.12, 0)]); w_ = M3(); [w_.lathe([(.022, .45), (.022, .8), (0, .81)], 6, x0 + .35, s * 1.05) for s in (-1, 1)]; [w_.lathe([(.045, .26), (.045, .75), (0, .77)], 7, x0 - .4, s * 1.75) for s in (-1, 1)]; Y.put("wax", "altar candles", w_, [SITE.place(0, y + 1.12, 0)])
    k = M3(); k.lathe([(.16, 0), (.16, .05), (.03, .1), (.025, .9)], 8, x0 - .35, -2.0 + .0); Y.put("gilt", "processional cross's foot", k, [SITE.place(0, y, .0)]); q = M3(); cross(q, x0 - .35, y + .9, -2.0, 1.05, .04, PI / 2); Y.put("gilt", "processional cross", q)
    fl = M3(); [ellipsoid(fl, (x0 - .7 + .3 * math.cos(a) * r, y + .75 + .28 * v, s * 2.35 + .3 * math.sin(a) * r), (.09, .08, .09), 5, 3) for s in (-1, 1) for a, r, v in [(1.3 * i, .3 + .7 * ((i * 7) % 5) / 5, ((i * 3) % 7) / 7) for i in range(16)]]; Y.put("lilies", "altar flowers", fl); v = M3(); [v.lathe([(.13, 0), (.2, .25), (.12, .5), (.16, .56), (.0, .5)], 9, x0 - .7, s * 2.35) for s in (-1, 1)]; Y.put("window bronze", "flower vases", v, [SITE.place(0, F + .16, 0)]); lf = M3(); [lf.beam((x0 - .7, F + .7, s * 2.35), (x0 - .7 + .32 * math.cos(1.3 * i + .4), F + 1.0 + .1 * (i % 4), s * 2.35 + .32 * math.sin(1.3 * i + .4)), .05, .012) for s in (-1, 1) for i in range(14)]; Y.put("leaves", "flower leaves", lf)


def ambo(Y):
    """THE AMBO OF HENRY II (1002-14): a trefoil of gilt copper with ivories, bowls of agate and crystal, set high on the south wall of the choir's first bay"""
    c = (18.4, 5.55); y = FC + 1.95; n = 10; P_ = []
    for a0, a1, r, o in ((-200, -110, .42, (-.72, .1)), (-160, -20, .75, (0, 0)), (-70, 20, .42, (.72, .1))): P_ += [(o[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), o[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    P_ = [(-1.12, .28), *[p for p in P_ if True], (1.12, .28)]; Q = [p for i, p in enumerate(P_) if i == 0 or math.dist(p, P_[i - 1]) > .02]; Q = [p for p in Q if not (abs(p[0]) < .55 and p[1] > -.3)]
    # (one curve: a small lobe, the great one, a small lobe)
    lob = lambda cx, cz, r, a, b, n: [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cz + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    Q = lob(-.86, .0, .38, 170, 300, 6) + lob(0, 0, .74, 205, 335, 10) + lob(.86, .0, .38, 240, 370, 6); g, b, h = M3(), Buf(), 1.12
    [b.poly([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], h, q[1]), (p[0], h, p[1])], (q[1] - p[1], 0, -(q[0] - p[0]))) for p, q in zip(Q, Q[1:])]; at = [SITE.place(c[0], y, c[1])]; Y.put("ambo gold", "Henry II's ambo", b, at, "THE AMBO OF HENRY II, 1002-14")
    N = lambda i: (lambda a, b_: (lambda d: ((b_[1] - a[1]) / d, -(b_[0] - a[0]) / d))(math.dist(a, b_) or 1))(Q[max(0, i - 1)], Q[min(len(Q) - 1, i + 1)])
    for v0, v1, e in ((-.1, .0, .06), (h, h + .09, .07), (.36, .4, .025), (.74, .78, .025)): g.rings([[(p[0] + N(i)[0] * d, v, p[1] + N(i)[1] * d) for d, v in ((-.03, v0), (e, v0), (e, v1), (-.03, v1))] for i, p in enumerate(Q)])
    for i in (1, 4, 7, 10, 13, 15, 18, 21): p = Q[min(i, len(Q) - 1)]; nn = N(min(i, len(Q) - 1)); g.rings([[(p[0] + nn[0] * d - nn[1] * u, v, p[1] + nn[1] * d + nn[0] * u) for u, d in ((-.025, 0), (.025, 0), (.025, .03), (-.025, .03))] for v in (0, h)])
    Y.put("gilt", "the ambo's bands", g, at); j = M3(); d_ = M3()
    for i in (9, 12, 15):
        for v in (.18, .57, .95): p, nn = Q[min(i, len(Q) - 1)], N(min(i, len(Q) - 1)); (j if (i + round(v * 10)) % 2 else d_).lathe([(.0, 0)], 3) if False else ellipsoid(j if (i + round(v * 10)) % 2 else d_, (p[0] + nn[0] * .02, v, p[1] + nn[1] * .02), (.07, .07, .05), 9, 5)
    Y.put("agate", "the ambo's bowls", j, at); Y.put("ivory", "the ambo's chessmen of chalcedony", d_, at); w = M3(); fl = [(p[0], p[1]) for p in Q] + [(1.2, .9), (-1.2, .9)]; sl = slab(fl[::-1], -.14, -.02); Y.put("oak dark", "the ambo's floor", sl, at); w.rings([[(p[0] * k, v, p[1] * k + (1 - k) * .7) for p in Q + [(1.1, .85), (-1.1, .85)]] for v, k in ((-.14, 1.0), (-.5, .8), (-.75, .7), (-1.5, .16))]); w.block(-1.2, 1.2, .82, .9, -1.4, 1.5); [w.block(1.25 + .3 * i, 1.55 + .3 * i, .25, .85, -.2 - .2 * i, -.14 - .2 * i) for i in range(8)]; w.beam((1.25, -.2, .24), (3.75, -1.87, .24), .05, .22); w.beam((1.25, .8, .24), (3.75, -.87, .24), .05, .07); [w.beam((1.25 + .5 * i, -.2 - .333 * i, .24), (1.25 + .5 * i, .8 - .333 * i, .24), .04, .04) for i in range(6)]; Y.put("oak dark", "the ambo's oak stair of 1782", w, at); e = M3(); e.lathe([(.1, h - .9), (.03, h - .8), (.03, h + .3)], 6, 0, -.35); e.rings([[(u, h + .3 + v, -.35 + z) for u, z, v in ((-.25, -.2, 0), (.25, -.2, 0), (.25, .15, .22), (-.25, .15, .22))], [(u, h + .33 + v, -.35 + z) for u, z, v in ((-.25, -.2, 0), (.25, -.2, 0), (.25, .15, .22), (-.25, .15, .22))]]); Y.put("gilt", "the ambo's desk", e, at)


def shrine(Y, nm, x, L, W, h, about, trans=False):
    """a golden house: figures under arches along its sides, a roof with reliefs, a crest of filigree and knobs; on a dark stand in a case of glass"""
    y = FC + 1.35; f = SITE.place(x, y, 0); b, r, g, k = Buf(), Buf(), M3(), M3(); e = h * .56; a, c = L / 2, W / 2; tag = nm.split()[-1]
    for s in (-1, 1): b.poly([(-a, 0, s * c), (a, 0, s * c), (a, e, s * c), (-a, e, s * c)], (0, 0, s)); r.poly([(-a, e, s * (c + .03)), (a, e, s * (c + .03)), (a, h, 0), (-a, h, 0)], (0, 1, s)); en = Buf(); en.poly([(s * a, 0, -c), (s * a, 0, c), (s * a, e, c), (s * a, h, 0), (s * a, e, -c)], (s, 0, 0)); Y.put("shrine end", f"{nm}, its ends", en, [f])
    Y.put("shrine side", f"{nm}, its sides", b, [f], about); Y.put("shrine roof", f"{nm}, its roof", r, [f]); g.block(-a - .06, a + .06, -c - .06, c + .06, -.07, 0); n = 8; [g.box(-a + L * i / n, s * (c + .02), .035, .05, 0, e) for i in range(n + 1) for s in (-1, 1)]; [g.block(-a - .03, a + .03, *sorted((s * c, s * (c + .05))), e - .03, e + .025) for s in (-1, 1)]
    P_ = [(-c - .03, e), (0, h + .03), (c + .03, e)]; [g.bar([(sx * (a + .01), v + .01, u) for u, v in P_], [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)]) for sx in (-1, 1)]; m_ = round(L / .055); [k.rings([[(-a + L * (i + .5) / m_ + u, v, z) for u, z in ((-q, -.008), (q, -.008), (q, .008), (-q, .008))] for v, q in ((h, .02), (h + .05, .024), (h + .085, .004))]) for i in range(m_)]; [k.lathe([(.015, h), (.02, h + .08), (.05, h + .13), (.02, h + .18), (.0, h + .2)], 8, u, 0) for u in (-a, -a / 2, 0, a / 2, a)]; [k.lathe([(.01, h * .8), (.035, h * .86), (.0, h * .92)], 6, sx * (a + .02), sz * c * .5) for sx in (-1, 1) for sz in (-1, 1)]
    if trans:
        for s in (-1, 1): g.block(-.24, .24, *sorted((s * c * .5, s * (c + .13))), 0, e); g.rings([[(u, v, z) for z in (s * (c + .13), 0)] + [(u, v, z) for z in ()] for u, v in ()]) if False else g.rings([[(u, v, s * (c + .15)) for u, v in ((-.26, e), (.26, e), (0, h))], [(u, v, 0) for u, v in ((-.26, e), (.26, e), (0, h))]])
    if trans:
        en = Buf(); [en.poly([(-.23, .01, s * (c + .134)), (.23, .01, s * (c + .134)), (.23, e, s * (c + .134)), (0, h - .04, s * (c + .151)), (-.23, e, s * (c + .134))], (0, 0, s)) for s in (-1, 1)]; Y.put("shrine end", f"{nm}, its transept", en, [f])
    Y.put("gilt", f"{nm}, its frame", g, [f]); Y.put("gilt", f"{nm}, its crest", k, [f]); s_ = M3(); s_.block(-a - .25, a + .25, -c - .25, c + .25, -.24, -.07); s_.block(-a * .7, a * .7, -c * .6, c * .6, -1.35, -.24); s_.block(-a - .1, a + .1, -c - .15, c + .15, -1.35, -1.25); Y.put("steel black", f"{nm}'s stand", s_, [f]); q, gl = M3(), Buf(); A_, C_, T = a + .32, c + .32, h + .55
    [q.block(sx * A_ - .02, sx * A_ + .02, sz * C_ - .02, sz * C_ + .02, -.24, T) for sx in (-1, 1) for sz in (-1, 1)]; [q.block(-A_, A_, s * C_ - .02, s * C_ + .02, v - .02, v + .02) for s in (-1, 1) for v in (-.24, T)]; [q.block(s * A_ - .02, s * A_ + .02, -C_, C_, v - .02, v + .02) for s in (-1, 1) for v in (-.24, T)]; [gl.poly([(-A_, -.24, s * C_), (A_, -.24, s * C_), (A_, T, s * C_), (-A_, T, s * C_)], (0, 0, s)) for s in (-1, 1)]; [gl.poly([(s * A_, -.24, -C_), (s * A_, -.24, C_), (s * A_, T, C_), (s * A_, T, -C_)], (s, 0, 0)) for s in (-1, 1)]; Y.put("steel black", f"{nm}'s glass case", q, [f]); Y.put("clear glass", f"{nm}'s panes", gl, [f])


def shrines(Y):
    shrine(Y, "Shrine of Mary", 26.6, 1.84, .54, .95, "THE SHRINE OF MARY, finished in 1239, 1.84 m long", True); shrine(Y, "Shrine of Charlemagne", 35.4, 2.04, .57, .94, "THE SHRINE OF CHARLEMAGNE, finished in 1215, 2.04 m long")
    m = M3(); m.block(31.1, 32.07, -.485, .485, FC, FC + .97); Y.put("travertine", "altar in the choir", m); s = M3(); s.block(21.5, 23.7, -.53, .53, FC, FC + .03); Y.put("black marble", "slab over Otto III", s)
    e = M3(); X, Z = 20.6, 2.6; e.lathe([(.32, 0), (.32, .06), (.24, .12), (.1, .2), (.07, .5), (.13, .56), (.07, .62), (.07, .95), (.15, 1.02), (.18, 1.14), (.1, 1.2)], 10); ellipsoid(e, (0, 1.42, 0), (.13, .24, .15), 9, 6); ellipsoid(e, (-.05, 1.72, 0), (.08, .1, .07), 8, 5); e.beam((-.1, 1.73, 0), (-.2, 1.69, 0), .035, .04)
    for s in (-1, 1): [e.beam((.02, 1.56 - .05 * i, s * .08), (.08, 1.86 - .13 * i, s * (.38 - .03 * i)), .025, .075) for i in range(6)]
    e.rings([[(u, 1.8 + v, z) for u, v, z in ((-.06, 0, -.3), (.2, .28, -.3), (.2, .28, .3), (-.06, 0, .3))], [(u + .03, 1.79 + v, z) for u, v, z in ((-.06, 0, -.3), (.2, .28, -.3), (.2, .28, .3), (-.06, 0, .3))]]); Y.put("gilt", "eagle lectern", e, [SITE.place(X, FC, Z)], "the eagle lectern, 1.87 m, 15th century")


def rays(Y):
    """THE MADONNA IN HER RAYS (Jan van Steffeswert, 1524), hung from the vault: two figures back to back in an almond of flames, angels about them"""
    c = (24.6, F + 8.4, 0); m = M3(); a, b = .8, 1.12
    for i in range(48): t = 2 * PI * i / 48; L = .32 if i % 2 else .22; C_, S = math.cos(t), math.sin(t); u = (C_ / a, S / b); q = math.hypot(*u); u = (u[0] / q, u[1] / q); wav = .03 * (1 if i % 4 < 2 else -1); m.rings([[(d, S * b + u[1] * s + e * u[0], C_ * a + u[0] * s - e * u[1]) for d, e in ((-.015, off - w), (.015, off - w), (.015, off + w), (-.015, off + w))] for s, w, off in ((-.02, .035, 0), (L * .5, .035, wav), (L, .006, 0))])
    m.rings([[(d, (b + e) * math.sin(t), (a + e) * math.cos(t)) for d, e in ((-.03, -.04), (.03, -.04), (.03, .03), (-.03, .03))] for t in (2 * PI * i / 40 for i in range(40))], loop=True); cl = M3()
    for i in range(14): t = 2 * PI * i / 14; ellipsoid(cl, (0, (b - .1) * math.sin(t), (a - .08) * math.cos(t)), (.1, .1, .12), 7, 4)
    m.lathe([(.05, -1.0), (.3, -.96), (.34, -.9), (.2, -.86)], 10); Y.put("gilt", "the Madonna's rays", m, [SITE.place(*c)], "THE MADONNA IN HER RAYS, 1524"); Y.put("gilt stone", "the Madonna's clouds", cl, [SITE.place(*c)]); r = M3(); r.beam((c[0], c[1] + b, 0), (c[0], F + 31.4, 0), .025, .025); Y.put("iron", "the Madonna's rod", r)
    for s, f, nm in ((-1, PI, "west"), (1, 0.0, "east")): STATUES.update(madonna((c[0] + s * .14, c[1] - .87, 0), .9, f, "gold", 3, "gothic", child=(.6, .13, .1), prefix=f"Madonna in the rays, {nm}"))


def wolf_mesh():
    """the bronze she-bear, long called the wolf: seated on her haunches, the left forepaw gone, a hole in her chest"""
    from trevi_clay import Clay; from meshkit import thin
    c = Clay(); c.chain([(0, .3, -.3), (0, .42, -.12), (0, .5, .06), (0, .58, .2)], [.17, .185, .17, .13], .05); c.ell((0, .2, -.32), (.19, .17, .2), k=.05); c.cone((0, .58, .18), .125, (0, .68, .33), .105, .05); c.ell((0, .71, .38), (.095, .09, .115), k=.03); c.cone((0, .69, .44), .06, (0, .665, .55), .038, .02); c.ell((0, .635, .51), (.03, .018, .045), k=.008); c.ell((0, .69, .575), (.022, .016, .014), k=.006)
    for s in (-1, 1):
        c.cone((s * .12, .5, .16), .075, (s * .12, .28, .27), .052, .04).cone((s * .12, .28, .27), .05, (s * .12, .06, .3), .042, .02); c.ell((s * .12, .035, .345), (.052, .036, .075), k=.02); c.ell((s * .17, .19, -.2), (.085, .15, .17), k=.04); c.cone((s * .18, .1, -.12), .06, (s * .18, .045, .06), .042, .03); c.ell((s * .18, .035, .1), (.05, .035, .075), k=.02); c.cone((s * .065, .775, .34), .026, (s * .078, .845, .33), .009, .012); c.ell((s * .043, .725, .475), (.014, .012, .012), k=.004, cut=True)
        for k in range(9): y = .58 - .035 * k; c.hair((s * .05, y + .05, .28 - .016 * k), (s * (.115 + .004 * k), y - .05, .2 - .03 * k), .014, waves=1, amp=.006)
        for k in range(5): c.hair((s * (.02 + .02 * k), .52, .3), (s * (.02 + .028 * k), .38, .27), .013, waves=1.2, amp=.007)
    c.cone((0, .16, -.5), .035, (.1, .03, -.52), .02, .03); c.ell((0, .47, .33), (.02, .024, .05), k=.006, cut=True); return thin(*c.skin(.013), 3600)


def hall(Y):
    from trevi_kit import raw
    m = M3()
    for z in (-2.15, 2.15): m.block(-22.65, -21.55, z - .5, z + .5, F, F + .95); m.block(-22.72, -21.48, z - .57, z + .57, F, F + .12); m.block(-22.72, -21.48, z - .57, z + .57, F + .95, F + 1.05)
    Y.put("bluestone", "plinths of the she-wolf and the pine cone", m); V, T = wolf_mesh(); V = np.asarray(V) * 1.0; V[:, 1] -= V[:, 1].min(); Y.put("dark bronze", "the she-wolf", raw((V, T)), [SITE.place(-22.1, F + 1.05, 2.15, PI)], "THE SHE-WOLF, properly a bear: Roman bronze, 85 cm"); p, b = M3(), M3(); b.block(-.3, .3, -.3, .3, 0, .16); b.lathe([(.3, .16), (.2, .2), (.24, .26), (.16, .3)], 12)
    prof = lambda t: .16 + .18 * math.sin(PI * min(1, t * 1.25)) ** .8 if t < .5 else .335 * math.cos((t - .45) / .57 * PI / 2) ** .85; p.lathe([(max(.02, prof(k / 9) * .9), .28 + .6 * k / 9) for k in range(10)], 12); rows, n = 9, 14
    for r in range(rows):
        t = (r + .5) / rows; q = max(3, round(n * prof(t) / .335)); y = .29 + .6 * t; R = prof(t)
        for i in range(q): a = 2 * PI * (i + (r % 2) / 2) / q; g = lambda u, v, d: ((R * .86 + d) * math.cos(a) - u * math.sin(a), y + v, (R * .86 + d) * math.sin(a) + u * math.cos(a)); w = PI * R / q * .95; p.rings([[g(-w * k, v, d), g(w * k, v, d), g(w * k * .8, v - .02, d + .03), g(-w * k * .8, v - .02, d + .03)] for v, k, d in ((-.045, .6, .0), (0, 1, .035), (.04, .5, .06), (.055, .12, .05))])
    Y.put("dark bronze", "the pine cone", p, [SITE.place(-22.1, F + 1.05, -2.15)], "THE PINE CONE, bronze of about 1000, 91 cm, with water holes in its 129 scales"); Y.put("dark bronze", "the pine cone's foot", b, [SITE.place(-22.1, F + 1.05, -2.15)]); d = M3(); d.lathe([(.26, 0), (.26, .1), (.13, .2), (.11, .75), (.2, .85), (.34, .95), (.36, 1.05), (.3, 1.05), (.05, .95)], 14); Y.put("bluestone", "holy-water basin", d, [SITE.place(-17.4, F, 2.35)])
    m = M3(); m.lathe([(.05, 0), (.22, .2), (.28, .3)], 10); Y.put("altar marble", "console of the hall's Madonna", m, [SITE.place(-19.6, F + 1.35, -2.92)]); STATUES.update(madonna((-19.6, F + 1.66, -2.9), .62, -PI / 2, "marble", 5, "gothic", child=(.6, .13, .1), prefix="alabaster Madonna")); n = Buf(); pt = lambda u, v: (u, v, 0); L = [(u, v) for u, v in lancet(1.3, 1.7)]; q = M3(); q.strip([(u * 1.22, v * 1.0 + (.18 if v > 1.7 else .0)) for u, v in L], L, 0, .1); [q.block(*sorted((s * .65, s * .79)), 0, .1, -.1, 1.72) for s in (-1, 1)]; Y.put("bluestone", "frame of the hall's Madonna", q, [SITE.place(-19.6, F + 1.5, -3.125)]); r = M3(); r.block(-.42, .42, -.16, .16, 0, .95); r.block(-.46, .46, -.2, .2, .95, 1.0); Y.put("steel black", "alms boxes", r, [SITE.place(-17.0, F, -2.3, .3)])


def chair():
    """the church's oak chair with a woven seat and a shelf for the hymnal"""
    m, s = M3(), M3(); [m.rings([[(x + a * .018, y, z + b * .018) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (0, h)], caps=False) for x in (-.19, .19) for z, h in ((.2, .44), (-.2, .92))]; [m.block(-.19, .19, -.212, -.188, y, y + .055) for y in (.66, .84)]; s.block(-.215, .215, -.215, .215, .43, .465); return m, s


_CH = []
def seats(Y):
    global _CH; _CH = _CH or chair(); n = 0
    def put(x, z, yaw, y=F): f = SITE.place(x, y, z, yaw); Y.share("oak", "chairs", 0, lambda: _CH[0], f); Y.share("rush", "chairs' seats", 0, lambda: _CH[1], f)
    for i in range(10):
        x = -5.1 + .98 * i; lim = min(6.3, 9.9 - abs(x) - .5)
        for j in range(9):
            z = 1.05 + .52 * j
            if z < min(lim, 5.4): [put(x, s * z, E_) for s in (-1, 1)]
    for k in (4, 12):      # (in the bays north and south, turned to the altar)
        for i in range(4):
            for j in range(4): x = -1.7 + .95 * i; z = (10.0 + .55 * j) * (1 if k == 4 else -1); put(x, z, E_)
    # the choir's stalls: a row either side, their backs carved, a desk before them
    for s in (-1, 1):
        x0, x1 = (23.7, 29.9); L = x1 - x0; k = 9; e = L / k; m, d = M3(), M3(); m.block(x0, x1, *sorted((s * 6.42, s * 6.34)), FC, FC + 2.35); m.block(x0 - .05, x1 + .05, *sorted((s * 6.44, s * 5.75)), FC + 2.35, FC + 2.5); m.block(x0, x1, *sorted((s * 6.4, s * 5.7)), FC, FC + .15)
        for i in range(k + 1): x = x0 + e * i; m.block(x - .035, x + .035, *sorted((s * 6.4, s * 5.8)), FC + .15, FC + 1.05); m.lathe([(.05, FC + 1.05), (.03, FC + 1.1), (.03, FC + 2.2), (.05, FC + 2.35)], 6, x, s * 5.85)
        for i in range(k): c = x0 + e * (i + .5); m.block(c - e / 2 + .035, c + e / 2 - .035, *sorted((s * 6.35, s * 5.88)), FC + .56, FC + .61); barb_ = [(c + u * .8, FC + 1.75 + v * .8) for u, v in lancet(e, 0, .8, 6)]; m.strip([(u, FC + 2.3) for u, _ in barb_], barb_, *sorted((s * 6.34, s * 6.28)))
        d.block(x0, x1, *sorted((s * 4.85, s * 4.79)), FC, FC + .85); d.rings([[(x, FC + .85 + v, s * z) for z, v in ((4.72, 0), (5.1, .1), (5.1, .13), (4.72, .03))] for x in (x0, x1)]); [d.block(x0 + e * i - .03, x0 + e * i + .03, *sorted((s * 4.8, s * 4.755)), FC, FC + .85) for i in range(k + 1)]; p_ = Buf(); front(p_, x0 + .02, x1 - .02, FC + 1.08, FC + 1.72, 0, .01) if False else [p_.poly([(x0 + .03, a, s * z), (x1 - .03, a, s * z), (x1 - .03, b, s * z), (x0 + .03, b, s * z)], (0, 0, -s)) for a, b, z in ((FC + 1.0, FC + 1.72, 6.335), (FC + .05, FC + .82, 4.75))]; Y.put("stall panel", "choir stalls' panels", p_); Y.put("oak dark", "choir stalls", m); Y.put("oak dark", "choir stalls' desks", d)
        for i in range(8): put(17.0 + .7 * i, s * 3.9, PI if s > 0 else 0, FC)
        for i in range(6): put(31.0 + .6 * i, s * 4.6, PI if s > 0 else 0, FC)


def chapel_doors(Y):
    """the bronze doors of Saint Anne's and Saint Charles-Hubert's chapels, shut: two leaves of framed panels flush in the ambulatory's marble"""
    d, g, f = Buf(), Buf(), Buf()
    for s in (-1, 1):
        x0, x1 = sorted((s * .01, s * .82)); front(d, x0, x1, 0, 2.7, 0, .05)
        for j in range(4):
            y0, y1 = .12 + .65 * j, .12 + .65 * j + .53; a, b = x0 + .1, x1 - .1; front(g, a, b, y0, y0 + .04, .05, .075); front(g, a, b, y1 - .04, y1, .05, .075); front(g, a, a + .04, y0, y1, .05, .075); front(g, b - .04, b, y0, y1, .05, .075); front(g, (a + b) / 2 - .09, (a + b) / 2 + .09, (y0 + y1) / 2 - .09, (y0 + y1) / 2 + .09, .05, .08)
        front(g, *sorted((s * .06, s * .1)), 1.15, 1.45, .05, .11); front(f, *sorted((s * .83, s * 1.03)), 0, 2.72, 0, .1)
    front(f, -1.1, 1.1, 2.72, 3.0, 0, .13); front(f, -1.2, 1.2, 3.0, 3.08, 0, .19); at = []
    for k in (3, 13): x, z = rad(k, 0, GI - .01); at.append(SITE.place(x, F, z, facing((-x, -z))))
    Y.put("window bronze", "closed doors of Saint Anne's and Saint Hubert's", d, at); Y.put("bronze pale", "closed chapel doors' mouldings", g, at); Y.put("pier marble", "closed chapel doors' frames", f, at)


def lamps(Y):
    chapel_doors(Y)
    def bowl(): m = M3(); m.lathe([(.02, -.16), (.08, -.14), (.2, -.03), (.24, .06), (.22, .06), (.02, -.08)], 8); return m
    def rods(h): m = M3(); m.lathe([(.25, .04), (.265, .07), (.25, .1)], 6); [m.beam((.24 * math.cos(a), .08, .24 * math.sin(a)), (0, .95, 0), .012, .012) for a in (0, 2.09, 4.19)]; m.lathe([(.03, .9), (.05, .95), (.03, 1.0)], 6); m.beam((0, .95, 0), (0, h, 0), .016, .016); return m
    for k in range(16):
        p = rad(k, 0, DM + (.04 if k % 2 == 0 else .7)); q = rad(k, 0, 12.3)
        for y, h in ((F + 4.3, 2.55), (F + 12.0, 4.2 if k % 2 else 5.5)):
            if y > F + 9 and k in (8,): continue
            c = p if y < F + 9 else q; Y.share("alabaster", "alabaster lamps", 0, bowl, SITE.place(c[0], y, c[1])); Y.share("window bronze", "alabaster lamps' chains", h, lambda h=h: rods(h), SITE.place(c[0], y, c[1]))
    for x, z, y, h in ((-20.5, 0, F + 4.4, 2.3), (-20.0, 0, F + 11.6, 5.0), (-17.2, -21.6, F + 6.5, 5.6), (-22.5, -15.6, F + 6.5, 5.6), (HC[0], HC[1], F + 8.0, 8.1), (TM_, 0, TB + 2.8, 1.75)): Y.share("alabaster", "alabaster lamps", 0, bowl, SITE.place(x, y, z)); Y.share("window bronze", "alabaster lamps' chains", h, lambda h=h: rods(h), SITE.place(x, y, z))
TM_ = -19.2


def organ(Y):
    """the organ's three cases on the gallery (Klais, 1939, renewed 1991-93): ranks of tin pipes behind the arches of the north-east and south-east bays; their rooms stay open to the walk"""
    for k in (2, 14):
        f = fr(k, 0, 13.4); t, c = M3(), M3(); c.block(-2.3, 2.3, -.1, 1.2, 0, 1.5); c.block(-2.36, 2.36, -.16, 1.2, 1.5, 1.62); [c.block(x - .06, x + .06, -.13, -.09, .1, 1.45) for x in (-2.2, -1.1, 0, 1.1, 2.2)]
        for i in range(27): u = -2.18 + 4.36 * i / 26; h = 1.9 + 2.3 * abs(math.cos(PI * 1.5 * (i - 13) / 13)); r = .062; t.lathe([(.02, 1.62), (r, 1.95), (r, 1.62 + h), (.0, 1.62 + h)], 8, u, .04 + .05 * (i % 2)); t.block(u - .04, u + .04, -.03 + .05 * (i % 2), .0 + .05 * (i % 2), 2.05, 2.16)
        Y.put("tin", "organ pipes", t, [f.place(0, G2, 0, PI)]) if False else Y.put("tin", "organ pipes", t, [SITE.place(*[v for v in (rad(k, 0, 13.4)[0], G2, rad(k, 0, 13.4)[1])], facing(ray(k)))]); Y.put("oak dark", "organ cases", c, [f.place(0, G2, 0)])
    m = M3(); m.block(-.8, .8, -.35, .35, 0, 1.05); m.block(-.9, .9, -.5, -.3, .72, .78); m.block(-.9, .9, .0, .4, 1.05, 1.35); m.block(-.6, .6, -1.15, -.8, .5, .56); [m.block(x - .03, x + .03, -1.12, -.83, 0, .5) for x in (-.55, .55)]; Y.put("oak dark", "organ console", m, [SITE.place(13.6, G2, 0, PI / 2)]); r = M3()
    for x, z, w, yaw in ((GO - .15, 0, 4.0, E_), (*rad(1, 1.15, GO - .15), 2.1, facing(ray(1))), (*rad(15, -1.15, GO - .15), 2.1, facing(ray(15)))): f = _F(x, z, yaw); q = M3(); q.block(-w / 2, w / 2, -.04, .04, 1.05, 1.12); q.block(-w / 2, w / 2, -.03, .03, .06, .1); [q.block(u - .012, u + .012, -.012, .012, .1, 1.05) for u in [-w / 2 + w * i / round(w / .12) for i in range(1, round(w / .12))]]; Y.put("railing bronze", "parapets towards the choir", q, [f.place(0, G2, 0)])


def pew(L):
    m = M3(); m.block(-L / 2, L / 2, -.2, .2, .42, .46); m.rings([[(x, y, z) for y, z in ((.46, -.2), (.46, -.16), (.95, -.26), (.95, -.3))] for x in (-L / 2, L / 2)]); m.block(-L / 2, L / 2, -.42, -.28, .8, .83); m.block(-L / 2, L / 2, -.62, -.44, .12, .16); [m.block(x - .03, x + .03, -.32, .24, 0, .62) for x in (-L / 2 + .03, L / 2 - .03)]; [m.lathe([(.03, .62), (.07, .68), (.05, .76), (.0, .8)], 7, x, 0) for x in (-L / 2 + .03, L / 2 - .03)]; return m


def retable(w, h):
    """a baroque altarpiece: two pairs of columns, a broken pediment, scrolls, rays; a niche in its middle. (wood, gold)"""
    m, g = M3(), M3(); m.block(-w / 2, w / 2, -.25, .1, 0, .7); m.block(-w * .36, w * .36, -.25, -.1, .7, h * .72)
    for s in (-1, 1):
        for u, d in ((.3, .14), (.42, .02)): m.lathe([(.1, .7), (.075, .85), (.065, h * .62), (.1, h * .66)], 9, s * w * u, d); g.lathe([(.07, h * .61), (.12, h * .66), (.12, h * .68)], 8, s * w * u, d); g.lathe([(.11, .72), (.11, .78), (.08, .84)], 8, s * w * u, d)
        m.block(*sorted((s * w * .24, s * w * .5)), -.25, .26, h * .68, h * .75); P_ = [(s * (w * .5 - w * .32 * t), h * .75 + h * .13 * math.sin(t * PI * .75)) for t in [i / 7 for i in range(8)]]; m.strip([(u, v + .1) for u, v in P_][::s], P_[::s], -.2, .22); g.rings([[(P_[-1][0] + .09 * math.cos(a), P_[-1][1] + .02 + .09 * math.sin(a), z) for a in [PI / 4 * i for i in range(8)]] for z in (-.1, .24)]); [hoop(g, (s * w * (.53 + .02 * j), 1.0 + .55 * j), .17 - .03 * j, .05, .08, 9) for j in range(3)]
    for i in range(17): a = PI * i / 16; r = .62 if i % 2 else .45; barb(g, [(.16 * math.cos(a), h * .86 + .16 * math.sin(a)), (r * math.cos(a), h * .86 + r * math.sin(a))], .035, .03)
    L = [(-.42, 1.0), *[(-.42 * math.cos(PI * i / 10), h * .52 + .42 * math.sin(PI * i / 10)) for i in range(11)], (.42, 1.0)]; barb(g, L, .07, .08, z=-.06); ellipsoid(g, (0, h * .86, 0), (.15, .15, .1), 10, 6); [g.lathe([(.06, .7), (.02, .75), (.02, .95), (.05, 1.0)], 6, s * u, .2) for s in (-1, 1) for u in (.55, .8, 1.05)]; return m, g


def nicholas(Y):
    x, z = -5.05, -21.85; m, g = retable(3.0, 5.4); at = [SITE.place(x, F + .3, z, W_)]; Y.put("walnut", "Saint Nicholas's altarpiece", m, at); Y.put("gilt", "Saint Nicholas's altarpiece, its gilding", g, at); t = M3(); t.block(-1.35, 1.35, .15, .95, 0, .95); t.block(-1.45, 1.45, .1, 1.05, .95, 1.05); Y.put("walnut", "Saint Nicholas's altar", t, at); STATUES.update(madonna((x - .0, F + 1.35, z), .82, PI, "painted", 9, "gothic", child=(.6, .13, .1), prefix="Virgin of Saint Nicholas's altar")); s = M3(); s.block(-7.3, -4.8, -23.6, -20.1, F, F + .15); s.block(-6.5, -4.8, -23.4, -20.3, F + .15, F + .3); Y.put("granite step", "Saint Nicholas's altar steps", s, walked=True)
    for i in range(7):
        for zz in (-20.35, -23.1) if i < 0 else (-20.2, -16.7): X = -12.2 - 1.05 * i; Y.share("oak", "pews", 2.6, lambda: pew(2.6), SITE.place(X, F, zz + (-.3 if zz < -18 else .2), E_)) if not (abs(X + 13.4) < .8 and False) else None
    r = M3(); r.block(-.9, .9, -.2, .2, 0, .75); [r.block(-.9, .9, -.2 + .13 * i, -.1 + .13 * i, .75 + .1 * (2 - i), .8 + .1 * (2 - i)) for i in range(3)]; Y.put("iron", "candle racks", r, [SITE.place(-17.2, F, -13.2, PI), SITE.place(-21.2, F, -13.2, PI)]); w, f = M3(), M3()
    for i in range(3):
        for j in range(12): u = -.8 + .145 * j; v = -.15 + .13 * i; y = .8 + .1 * (2 - i); h = .05 + .03 * ((i * 5 + j * 3) % 4); w.lathe([(.022, y), (.022, y + h), (0, y + h)], 5, u, v); f.lathe([(0, y + h), (.012, y + h + .025), (0, y + h + .06)], 4, u, v)
    P_ = [SITE.place(-17.2, F, -13.2, PI), SITE.place(-21.2, F, -13.2, PI)]; Y.put("wax", "votive candles", w, P_); Y.put("flame", "votive flames", f, P_); c = M3(); c.block(-1.25, 1.25, -.35, .45, 0, .16); [c.block(x_ - .05, x_ + .05, -.35, .4, .16, 2.4) for x_ in (-1.2, -.42, .42, 1.2)]; c.block(-1.25, 1.25, -.35, -.28, .16, 2.4); c.block(-1.32, 1.32, -.4, .5, 2.4, 2.55); c.block(-.37, .37, .3, .36, .16, 1.0); [c.rings([[(x_ + u, 2.55 + v, z_) for u, v in ((-.4, 0), (.4, 0), (0, .5))] for z_ in (-.3, .45)]) for x_ in (0,)]; Y.put("walnut", "confessional", c, [SITE.place(-23.55, F, -15.8, E_)]); q = Buf(); q.poly([(u, y, .3) for u, y in ((.47, .2), (1.15, .2), (1.15, 2.35), (.47, 2.35))], (0, 0, 1)); q.poly([(u, y, .3) for u, y in ((-1.15, .2), (-.47, .2), (-.47, 2.35), (-1.15, 2.35))], (0, 0, 1)); Y.put("curtain", "confessional's curtains", q, [SITE.place(-23.55, F, -15.8, E_)])
    k = M3(); cross(k, 0, 0, 0, 2.6, .1); Y.put("walnut", "great crucifix", k, [SITE.place(-23.85, F + 3.4, -21.6, E_)]); STATUES["crucifix in Saint Nicholas's"] = statue((-23.72, F + 3.75, -21.6), kind="man", pose="stand", style="greek", stone="painted", scale=.95, seed=2, face=0.0) if False else None; STATUES.pop("crucifix in Saint Nicholas's"); d = M3(); ellipsoid(d, (0, 1.62, .1), (.07, .1, .08), 8, 5); d.rings([[(u * w_, y, .1 + v * .5 * w_) for u, v in [(math.cos(2 * PI * i / 8), math.sin(2 * PI * i / 8)) for i in range(8)]] for y, w_ in ((.55, .06), (.75, .1), (.98, .15), (1.15, .13), (1.42, .18), (1.52, .07))]); [d.beam((s * .12, 1.42, .1), (s * .7, 1.66, .06), .06, .06) for s in (-1, 1)]; [d.beam((s * .06, .85, .12), (s * .03, .15, .08), .08, .08) for s in (-1, 1)]; Y.put("carved figure", "great crucifix's figure", d, [SITE.place(-23.85, F + 3.4, -21.6, E_)])


def hungarian(Y):
    a = math.radians(135); d = (math.cos(a), math.sin(a)); f = _F(HC[0] + d[0] * (HR - .75), HC[1] + d[1] * (HR - .75), facing((-d[0], -d[1]))); m, g, s = M3(), M3(), M3(); m.rings([[(u * k, y, z) for u, z in ((-1.1, -.35), (1.1, -.35), (1.1, .35), (-1.1, .35))] for y, k in ((.15, .8), (.45, .84), (.85, .98), (.95, 1.0), (1.05, 1.0))]); s.block(-1.7, 1.7, -.5, 1.1, 0, .15); m.block(-.95, .95, -.42, -.1, 1.05, 1.3); m.block(-.38, .38, -.42, -.08, 1.3, 2.35)
    [hoop(m, (e * .62, 1.52), .2, .1, .2, 10, z=-.25) for e in (-1, 1)]; m.strip([(-.5, 2.38), (-.3, 2.55), (0, 2.65), (.3, 2.55), (.5, 2.38)], [(-.5, 2.3), (-.3, 2.35), (0, 2.4), (.3, 2.35), (.5, 2.3)], -.45, .0); m.lathe([(.12, 2.6), (.05, 2.75), (.09, 2.85), (.03, 2.95)], 8, 0, -.22); L = [(u, y) for u, y in [(-.2, 1.42), *[(-.2 * math.cos(PI * i / 8), 1.98 + .2 * math.sin(PI * i / 8)) for i in range(9)], (.2, 1.42)]]; g.strip([(u, v) for u, v in L], [(u, 1.42) for u, v in L], -.09, -.06); cross(g, 0, 2.92, -.22, .5, .035); [g.lathe([(.07, 1.3), (.02, 1.36), (.02, 1.55), (.05, 1.6)], 6, e * u, -.25) for e in (-1, 1) for u in (.5, .75)]
    at = [f.place(0, F, 0)]; Y.put("porphyry", "altar of the Hungarian chapel", m, at); Y.put("gilt", "tabernacle of the Hungarian chapel", g, at); Y.put("granite step", "altar step of the Hungarian chapel", s, at, walked=True); w = M3(); [w.lathe([(.025, 1.6), (.025, 2.0), (0, 2.01)], 6, e * u, -.25) for e in (-1, 1) for u in (.5, .75)]; Y.put("wax", "candles of the Hungarian chapel", w, at)
    for i, t in enumerate((-90, 225, 0)):
        b = math.radians(t); q = (HC[0] + math.cos(b) * (HR - .62), HC[1] + math.sin(b) * (HR - .62)); p = M3(); p.lathe([(.4, 0), (.4, .15), (.32, .22), (.32, .95), (.42, 1.05), (.42, 1.15)], 10); Y.share("altar marble", "pedestals of the Hungarian kings", 0, lambda: p, SITE.place(q[0], F, q[1]))
        if i != 2 or True: STATUES[f"Hungarian saint {i + 1}"] = statue((q[0], F + 1.15, q[1]), kind="man", pose="stand", style="gothic", stone="marble", scale=1.08, seed=20 + i, face=PI - b)
    for i in range(3):
        for e in (-1, 1): Y.share("oak", "pews", 1.7, lambda: pew(1.7), f.place(e * 1.35, F, 2.7 + .95 * i, PI))


def figures():
    """the statues: Mary, Charlemagne and the apostles in the choir, the saints on the buttresses and the chapels (at most fifty in all)"""
    from statuary import LIMIT
    AP = {}
    for (p, yaw, i) in STAT:
        nm = "Charlemagne" if i == 8 else "the Virgin" if i == 9 else f"apostle {len(AP) + 1}"
        AP[nm] = statue((p[0], F + 5.72, p[1]), kind="woman" if i == 9 else "man", pose="stand", style="gothic", stone="painted", scale=1.02, seed=30 + i, face=r4(yaw - PI / 2))
    for q, i in BUTT: STATUES[f"buttress saint {i}"] = statue(q[:3], kind="woman" if i % 4 == 1 else "man", pose="stand", style="gothic", stone="limestone", scale=1.12, seed=60 + i, face=r4(q[3] - PI / 2))
    out = {**{k: v for k, v in STATUES.items() if "buttress" not in k}, **AP, **{k: v for k, v in STATUES.items() if "buttress" in k}}
    for q, nm, i in sorted(FIG, key=lambda t: (t[2], t[1])):
        if len(out) < LIMIT: out[f"figure on {nm} {i}"] = statue(q[:3], kind="man", pose="stand", style="gothic", stone="limestone", scale=.85, seed=90 + i, face=r4(q[3] - PI / 2))
    STATUES.clear(); STATUES.update(out); print("statues", len(out))
