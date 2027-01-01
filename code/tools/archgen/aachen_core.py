"""THE PALATINE CHAPEL: the octagon on its eight piers, the sixteen-sided ambulatory and the gallery over it, their vaults, the columns in the gallery's arches, the drum with
its mosaics, the eight-sided vault, and outside the blind arcade, the gables and the folded dome of 1664."""
from aachen_kit import *
from aachen_kit import _F

ARCH = (4.4, F + 4.4)                            # the octagon's arches below: width, springing (crown F + 6.6)
UP = (4.4, F + 17.05)                            # above: crown F + 19.25
BLIND = {1, 2, 3, 13, 14, 15}                    # sides with a building against them
WINDOWS = [4, 5, 11, 12]                         # the free sides
RING = F + 13.45                                 # the lower columns' arcade; the bridge over it
SLOPE = lambda s: 13.45 + (s - GI) / (AO - GI) * 3.45      # the gallery's barrels rise from the outer wall to the octagon (their springing, over F)


def cross_line(k, l, s):
    """where the line l in frame k meets s in the frame of the next direction (k + 1 for l < 0, k - 1 for l > 0)"""
    a, b = math.cos(PI / 8), math.sin(PI / 8); return rad(k, l, (s - abs(l) * b) / a)      # (s' = s cos + |l| sin)


def square(k, s0=AO, s1=GI): return [rad(k, -B, s0), rad(k, B, s0), rad(k, B, s1), rad(k, -B, s1)]
def wedge(k, s0=10.0): return [cross_line(k - 1, -D, s0), cross_line(k + 1, D, s0), cross_line(k + 1, D, GI), cross_line(k - 1, -D, GI)]


def pier(e=0):
    """the outline of the pier between directions 0 and 2 (22.5 degrees south of east)"""
    a = [(-2.2, AI), (-2.2, AO), (-B, AO), (-B, DM - DW / 2), (-D, DM - DW / 2)]; A = [rad(0, *p) for p in a]; Z = [rad(2, -l, s) for l, s in a]
    return [A[0], OCT[0], Z[0], *Z[1:], cross_line(2, D, 10.0), cross_line(0, -D, 10.0), *A[:0:-1]]


def banded(Y, o, w, spring, th, sides=(1, 1), n=21, name="banded arches", depth=None):
    """the black-and-white stones of an arch on both faces of its wall"""
    d = o.t1 - o.t0
    for s, t, yaw in ((sides[0], o.t0, PI), (sides[1], o.t1, 0)):
        if s:
            for i, r in enumerate(("arch light", "arch dark")): Y.share(r, f"{name}, {('light', 'dark')[i]}", (w, th, r4(d), n), lambda i=i: voussoirs(w, th, d / 2 + .02, n)[i], o.place(t, spring, yaw))


def build(Y):
    W = Walls(Y); E8 = range(8); up = lambda k: rad(k, 0, (AI + AO) / 2)
    # ---- the octagon's inner faces, floor to vault
    W.ring(OCT, F, F + 7.0, "pier marble", out=False, bands=[(F + .45, "marble plinth")]); W.ring(OCT, F + 7.0, F + 7.45, "x", out=False, roles={i: f"inscription {(i + 1) % 8}" for i in E8}); W.ring(OCT, F + 7.45, G2, "cornice stone", out=False); W.ring(OCT, G2, F + 17.0, "pier marble up", out=False); W.ring(OCT, F + 17.0, SPR, "x", out=False, roles={i: f"drum mosaic {(i + 1) % 8}" for i in E8})
    for i in E8:
        k = 2 * i; d = ray(k); nm = lambda s: s
        W.op(up(k), d, ARCH[0], F, ARCH[1], reach=(1.0, 1.0), role="pier marble", floor=F, dress=[lambda Y, o: banded(Y, o, *ARCH, .62)])
        W.op(up(k), d, UP[0], G2, UP[1], reach=(1.0, 1.0), role="pier marble up", floor=G2, dress=[lambda Y, o: banded(Y, o, *UP, .62)])
        W.op(up(k), d, 1.75, F + 21.3, F + 23.75, reach=(1.0, 1.0), role="window reveal", dress=[grille])
    # ---- the ambulatory's bays below and above: square ones on the octagon's sides, wedges between
    for y0, y1, sp, up_ in ((F, F + 7.15, F + 4.3, 0), (G2, F + 13.2, F + 10.8, 1)):
        r = ["ambulatory marble", "gallery marble"][up_]; hi = y1
        for i in E8:
            k = 2 * i; Q = square(k); W.ring(Q, y0, hi, r, out=False, skip=(0, 2), bands=[(y0 + .4, "marble plinth")]); W.ring(Q, y0, F + 19.7 if up_ else hi, r, out=False, skip=(1, 2, 3)); W.ring(Q, y0, F + 16.0 if up_ else hi, r, out=False, skip=(0, 1, 3), bands=[(y0 + .4, "marble plinth")])
            T = wedge(k + 1); W.ring(T, y0, hi, r, out=False, skip=(0, 2), bands=[(y0 + .4, "marble plinth")]); W.ring(T, y0, hi, r, out=False, skip=(1, 2, 3)); W.ring(T, y0, F + 16.0 if up_ else hi, r, out=False, skip=(0, 1, 3), bands=[(y0 + .4, "marble plinth")])
            for s in (-1, 1): W.op(rad(k, s * (B + D) / 2, DM), tuple(a - b for a, b in zip(rad(k, s, 0), rad(k, 0, 0))), DW, y0, sp, reach=(.8, .8), role=r, floor=y0, dress=[lambda Y, o, sp=sp: banded(Y, o, DW, sp, .5, n=17, name="cross walls' arches")])
    for k in WINDOWS:
        for y, sp, w in ((F + 3.6, F + 5.55, 1.45), (F + 10.6, F + 13.0, 1.7)): W.op(rad(k, 0, (GI + GO) / 2), ray(k), w, y, sp, reach=(1.0, 1.0), role="window reveal", dress=[grille, frame])
    # ---- the outer wall. Its free stretches only: what stands against the others hides them
    W.ring(XVIO, 0, F + 16.35, "rubble", bands=[(.55, "ashlar base")], skip=[i for i in range(16) if (i + 1) % 16 in (0, 1, 7, 8, 9, 15)]); W.ring(XVIO, F + 14.5, F + 16.35, "rubble", skip=[i for i in range(16) if (i + 1) % 16 not in (7, 8, 9)])
    # ---- the drum outside: Carolingian rubble with its corner pilasters, the Romanesque arcade over it
    W.ring(OCTO, F + 16.0, F + 25.9, "rubble pink"); W.ring(OCTO, F + 25.9, F + 29.2, "ashlar gold")
    from aachen_west import openings; openings(W)
    from aachen_chapels import openings as more; more(W)
    from aachen_choir import openings as choir; choir(W); W.finish()
    fr_ = PK.SITE
    # ---- floors
    of = Buf(); of.flat(OCT, F); Y.put("octagon floor", "octagon floor", of, walked=True)
    for y, r, nm in ((F, "ambulatory floor", "ambulatory floor"), (G2, "gallery floor", "gallery floor")):
        b = Buf(); c = Buf()
        for i in E8: b.flat(square(2 * i), y); c.flat(wedge(2 * i + 1), y)
        Y.put(r, nm, b, walked=True); Y.put(r + " wedge", nm + " between", c, walked=True)
    # ---- vaults: groined below; above them barrels climbing to the octagon
    b, c = Buf(), Buf()
    for i in E8:
        cells(square(2 * i), rad(2 * i, 0, DM + .04), F + 4.25, F + 6.95, n=10, m=5, b=b); T = wedge(2 * i + 1); G = [sum(p[j] for p in T) / 4 + (.35 * ray(2 * i + 1)[j]) for j in (0, 1)]; cells(T, G, F + 4.25, F + 6.95, n=10, m=5, b=c)
    Y.put("vault scrolls", "ambulatory vaults", b); Y.put("vault stars", "ambulatory vaults between", c); b, c = Buf(), Buf(); n = 14
    A = [PI * j / n for j in range(n + 1)]
    for i in E8:
        k = 2 * i; q = lambda a, s: (lambda p: (p[0], F + SLOPE(s) + B * math.sin(a), p[1]))(rad(k, -B * math.cos(a), s)); S = [GI, 13.1, 11.0, AO]
        for s0, s1 in zip(S, S[1:]):
            for a0, a1 in zip(A, A[1:]): m = (a0 + a1) / 2; b.poly([q(a0, s0), q(a1, s0), q(a1, s1), q(a0, s1)], (0, -1, 0))
        for s in (-1, 1): W.buf[("gallery marble", "z")].poly([(lambda p, y=y: (p[0], y, p[1]))(rad(k, s * B, u)) for u, y in ((GI, F + 13.2), (AO, F + 13.2), (AO, F + SLOPE(AO)), (GI, F + SLOPE(GI)))], (*[-s * v for v in (rad(k, 1, 0)[0],)], 0, -s * rad(k, 1, 0)[1]))
        T = wedge(k + 1); I, O = (T[0], T[1]), (T[3], T[2]); hw = lambda t: 1
        def g(a, t):
            p = [I[0][j] + (I[1][j] - I[0][j]) * a for j in (0, 1)]; o = [O[0][j] + (O[1][j] - O[0][j]) * a for j in (0, 1)]; r = math.dist(*O) / 2 * (1 - t) + math.dist(*I) / 2 * t; ang = math.acos(max(-1, min(1, 1 - 2 * a))); return (o[0] + (p[0] - o[0]) * t, F + 13.45 + 3.6 * t + r * math.sin(ang), o[1] + (p[1] - o[1]) * t)
        for t0, t1 in zip((0, .34, .67), (.34, .67, 1)):
            for a0, a1 in zip(A, A[1:]): u0, u1 = (1 - math.cos(a0)) / 2, (1 - math.cos(a1)) / 2; c.poly([g(u0, t0), g(u1, t0), g(u1, t1), g(u0, t1)], (0, -1, 0))
        for p, r in ((T[0], T[3]), (T[1], T[2])): o = [T[0][j] + T[1][j] - p[j] for j in (0, 1)]; W.buf[("gallery marble", "z")].poly([(r[0], F + 13.2, r[1]), (p[0], F + 13.2, p[1]), (p[0], F + 17.05, p[1]), (r[0], F + 13.45, r[1])], (o[0] - p[0], 0, o[1] - p[1]))
        W.buf[("gallery marble", "z")].poly([(p[0], y, p[1]) for p, y in ((T[0], F + 13.1), (T[1], F + 13.1), (T[1], F + 18), (T[0], F + 18))], (*ray(k + 1), 0)[0:1] + (0,) + (ray(k + 1)[1],))
    Y.put("gallery vault", "gallery barrels", b); Y.put("gallery vault wedge", "gallery barrels between", c); Y.put("gallery marble", "cross walls over the arches", W.buf[("gallery marble", "z")])
    dome(Y); outside(Y); columns(Y)
    # ---- mouldings: round the piers at the springings, their feet, the great cornice under the gallery, the string over the columns' bridge
    IMP = [(0, 0), (.06, .02), (.1, .1), (.2, .2), (.2, .3), (0, .3)]; FOOT = [(0, 0), (.09, 0), (.09, .16), (.05, .24), (0, .26)]
    from pena_kit import moulding as mo
    for i in E8:
        PP = [_turn(p, i) for p in pier()]
        mo(Y, "impost", "piers' imposts", PP, IMP, F + 3.98); mo(Y, "cornice stone", "piers' feet", PP, FOOT, F); mo(Y, "impost", "gallery piers' feet", PP, FOOT, G2)
        for s in (-1, 1):
            for l, o_ in ((B, "a"),):
                R = [rad(2 * i, s * B, DM + DW / 2), rad(2 * i, s * D, DM + DW / 2), rad(2 * i, s * D, (GI + .02 - D * math.sin(PI / 8)) / math.cos(PI / 8)), rad(2 * i, s * B, GI)]; R = R if s > 0 else R[::-1]; mo(Y, "impost", "responds' imposts", R, IMP, F + 3.98); mo(Y, "impost", "gallery responds' imposts", R, IMP, F + 10.42)
        # (over the gallery the string runs from arch to arch round the pier's inner side)
        S = [_turn(p, i) for p in (rad(0, -2.2, AO - .5), rad(0, -2.2, AI), OCT[0], rad(2, 2.2, AI), rad(2, 2.2, AO - .5))]; mo(Y, "impost", "strings round the gallery's piers", S, IMP, F + 14.2, closed=False, out=1)
        X = [_turn(p, i) for p in (rad(0, -D, DM - DW / 2 - .02), rad(0, -B, DM - DW / 2 - .02), rad(0, -B, AO))]; Z = [_turn(p, i) for p in (rad(2, B, AO), rad(2, B, DM - DW / 2 - .02), rad(2, D, DM - DW / 2 - .02))]
        mo(Y, "impost", "gallery imposts", X, IMP, F + 10.42, closed=False, out=1); mo(Y, "impost", "gallery imposts", Z, IMP, F + 10.42, closed=False, out=1)
    mo(Y, "cornice stone", "great cornice", OCT, [(0, 0), (.06, 0), (.12, .14), (.16, .16), (.26, .34), (.34, .38), (.34, .55), (0, .55)], G2 - .56, out=-1); mo(Y, "drum band", "band under the vault", OCT, [(0, 0), (.07, .03), (.1, .12), (.07, .2), (0, .22)], SPR - .1, out=-1)
    space("octagon", OCT, F - .05, F + 31); space("ambulatory", gon(GI + .02, 16), F - .05, F + 15.4); return W


def _turn(p, i): a = PI / 4 * i; c, s = math.cos(a), math.sin(a); return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def grille(Y, o):
    """a round-headed window's bronze lattice and its glass"""
    w, h, r = o.w, o.spring - o.sill, o.w / 2; k = (r4(w), r4(h))
    def make():
        m = M3(); lim = lambda u: h + math.sqrt(max(0, r * r - u * u)); n = 3; e = w / n; rows = int((h + r) / e) + 1
        for i in range(1, n): u = -r + e * i; m.block(u - .015, u + .015, -.02, .02, 0, lim(u))
        for j in range(1, rows):
            y = e * j; x = r if y <= h else math.sqrt(max(0, r * r - (y - h) ** 2))
            if x > .1: m.block(-x, x, -.02, .02, y - .015, y + .015)
        barb(m, [(-r + .03, 0), *[(-(r - .03) * math.cos(PI * i / 12), h + (r - .03) * math.sin(PI * i / 12)) for i in range(13)], (r - .03, 0)], .07, .08); return m
    pl = o.place((o.t0 + o.t1) / 2, o.sill); Y.share("window bronze", "windows' bronze lattices", k, make, pl); g = Buf(); L = [(-r, 0), *[(-r * math.cos(PI * i / 12), h + r * math.sin(PI * i / 12)) for i in range(13)], (r, 0)]
    for i in range(1, len(L) - 1): g.poly([(*L[0], 0), (*L[i], 0), (*L[i + 1], 0)], (0, 0, 1))
    Y.put("glass lattice", "chapel windows", g, [pl], kind="glass")


def frame(Y, o):
    """the dressed stones round a window in the rubble: long and short work, an arch of wedges"""
    w, h, r = o.w, o.spring - o.sill, o.w / 2
    def make():
        m = M3(); y, i = -.3, 0
        while y < h - .1:
            for s in (-1, 1): e = .55 if i % 2 else .34; x0, x1 = sorted((s * r, s * (r + e))); m.block(x0, x1, -.05, .04, y, min(y + .4, h) - .012)
            y += .4; i += 1
        for j in range(11): a0, a1 = PI * j / 11 + .008, PI * (j + 1) / 11 - .008; m.rings([[(-R * math.cos(a), h + R * math.sin(a), z) for a, R in ((a0, r), (a1, r), (a1, r + .46), (a0, r + .46))] for z in (-.05, .04)])
        m.block(-r - .15, r + .15, -.05, .12, -.18, 0); return m
    Y.share("ashlar gold", "windows' dressed frames", (r4(w), r4(h)), make, o.place(o.t1, o.sill))


def dome(Y):
    """the vault of eight webs: its lower strips with the elders, the gores over them"""
    H = CROWN - SPR; R = [AI, 7.12, 6.92, 6.6, 6.1, 5.5, 4.7, 3.8, 2.8, 1.7, .42]; hy = lambda r: SPR + H * math.sqrt(max(0, 1 - (r / AI) ** 2)) ; t = math.tan(PI / 8)
    for i in range(8):
        for nm, Rs in (("dome elders", R[:6]), ("dome gore", R[5:])):
            b = Buf()
            for r0, r1 in zip(Rs, Rs[1:]):
                for u0, u1 in ((-1, 0), (0, 1)): b.poly([(lambda p, r=r: (p[0], hy(r), p[1]))(rad(2 * i, u * r * t, r)) for u, r in ((u0, r0), (u1, r0), (u1, r1), (u0, r1))], (0, -1, 0))
            Y.put(f"{nm} {i}", f"{nm} {i}", b)
    m = M3().lathe([(.05, 0), (.62, -.02), (.62, .1), (.44, .12), (.3, .3), (.05, .32)], 16); Y.put("gilt", "the chain's boss", m, [SITE.place(0, CROWN - .1, 0)])


def columns(Y):
    """the screens in the gallery's arches: two columns, three little arches and a bridge on them, two columns more up to the great arch"""
    low, high = column(RING - G2 - .02, .235, .36, .72, 12), column(F + 18.86 - (RING + 1.16), .19, .3, .56, 8); w = 4.4
    def bridge():
        m = M3(); c = Buf(); n = 6; U = [(-2.2, .0)]; e = [(-2.2, -.95), (-.55, .55), (.95, 2.2)]; T, Bt = [], []
        for a, b in ((-2.2, -.97), (-.55, .55), (.97, 2.2)): r = (b - a) / 2; q = (a + b) / 2; Bt += [(q - r * math.cos(PI * i / n), .06 + min(r, .62) * math.sin(PI * i / n)) for i in range(n + 1)]
        T = [(u, .98) for u, _ in Bt]; m.strip(T, Bt, -.3, .3); return m
    def cor(): m = M3(); m.rings([[(x, y, z * s) for z, y in ((.3, .9), (.36, .95), (.36, 1.02), (.44, 1.08), (.44, 1.16), (0, 1.16), (0, .9))][::s] for x in (-2.2, 2.2)]) if False else [m.block(-2.2, 2.2, -.3 - e, .3 + e, a, b) for a, b, e in ((.96, 1.04, .07), (1.04, 1.16, .15), (-.02, .06, .0))]; return m
    def disc(): m = M3(); [m.rings([[(u + r * math.cos(2 * PI * j / 12), .62 + r * math.sin(2 * PI * j / 12), s * z) for j in range(12)] for z in (.28, .325)]) for u, r in ((-.76, .15), (.76, .15)) for s in (-1, 1)]; return m
    TONES = ["porphyry", "granite grey", "granite green", "porphyry", "granite grey", "granite red", "granite green", "granite red"]
    for i in range(8):
        k = 2 * i; s = AO - .75; q = fr(k, 0, s)
        for u in (-.76, .76):
            Y.share(TONES[i], "lower antique columns", i % 2, lambda: low[0], q.place(u, G2, 0)); Y.share("capital marble", "lower columns' bases and capitals", 0, lambda: low[1], q.place(u, G2, 0)); Y.share(TONES[(i + 3) % 8], "upper antique columns", 1, lambda: high[0], q.place(u, RING + 1.16, 0)); Y.share("capital marble", "upper columns' bases and capitals", 0, lambda: high[1], q.place(u, RING + 1.16, 0))
            Y.share("capital marble", "blocks over the upper columns", 0, lambda: M3().box(0, 0, .5, .55, 0, .28, 1.12), q.place(u, F + 18.85, 0))
        Y.share("bridge marble", "little arches on the columns", 0, bridge, q.place(0, RING, 0)); Y.share("impost", "bridge cornices", 0, cor, q.place(0, RING, 0)); Y.share("porphyry", "porphyry discs", 0, disc, q.place(0, RING, 0))
        railing(Y, i, fr(k, 0, AI + .16))


LAT = {}
def railing(Y, i, q):
    """the Carolingian bronze railings, 4.27 x 1.24 m: each its own lattice; those facing each other are pairs, the western one has a door in its middle"""
    W, H = 4.27, 1.24; kind = {0: "xring", 4: "west", 2: "framed", 6: "framed", 3: "fret", 5: "studs", 1: "fret", 7: "studs"}[i]
    if kind not in LAT:
        m, p = M3(), M3(); LAT[kind] = (m, p); bar = lambda a, b, t=.03: barb(m, [a, b], t, .03) if math.dist(a, b) > .02 else None; ring_ = lambda c, r, t=.022: hoop(m, c, r, t, .035, 6); stud = lambda c, r=.035: m.rings([[(c[0] + e * math.cos(PI / 2 * j), c[1] + e * math.sin(PI / 2 * j), z) for j in range(4)] for z, e in ((-.028, r), (.028, r))])
        def field(x0, x1, y0, y1, kind, n):
            """a lattice of cells n across"""
            e = (x1 - x0) / n; r = max(1, round((y1 - y0) / e)); g = (y1 - y0) / r; X = lambda a: x0 + a * e; Z = lambda a: y0 + a * g
            if kind in ("x", "xring", "studs"):      # (the diagonals run through from edge to edge)
                for c in range(1 - r, n): a, b = max(c, 0), max(-c, 0); t = min(n - a, r - b); bar((X(a), Z(b)), (X(a + t), Z(b + t)), .024); bar((X(a), Z(r - b)), (X(a + t), Z(r - b - t)), .024)
            if kind == "ring": [bar((X(a + .5), y0), (X(a + .5), y1), .018) for a in range(n)]; [bar((x0, Z(b + .5)), (x1, Z(b + .5)), .018) for b in range(r)]
            for a in range(n):
                for b in range(r):
                    c = (X(a + .5), Z(b + .5))
                    if kind in ("x", "xring", "studs"):
                        if kind == "xring": ring_(c, e * .24)
                        if kind == "studs": stud(c, e * .16); stud((X(a), Z(b)), e * .13)
                    elif kind == "ring": ring_(c, min(e, g) * .46)
                    elif kind == "fret":
                        f = (a + b) % 2; bar((c[0], Z(b)), (c[0], Z(b + 1)), .026) if f else bar((X(a), c[1]), (X(a + 1), c[1]), .026)
                        for s in (-1, 1): bar(*(((c[0] + s * e * .3, c[1] - g * .3), (c[0] + s * e * .3, c[1] + g * .3)) if f else ((c[0] - e * .3, c[1] + s * g * .3), (c[0] + e * .3, c[1] + s * g * .3))), .022)
                        for s in (-1, 1): bar(*(((c[0], c[1] + s * g * .3), (c[0] + e * .3 * s, c[1] + s * g * .3)) if f else ((c[0] + s * e * .3, c[1]), (c[0] + s * e * .3, c[1] + s * g * .3))), .022)
                    elif kind == "scale": [barb(m, [(c[0] - e / 2 * math.cos(PI * j / 6), Z(b) + g * .98 * math.sin(PI * j / 6) * (.55 if (a + b) % 2 else .98)) for j in range(7)], .024, .03)]; stud((c[0], Z(b) + g * .3), .025)
            if kind in ("ring", "fret"): [bar((X(a), y0), (X(a), y1), .02) for a in range(1, n)]; [bar((x0, Z(b)), (x1, Z(b)), .02) for b in range(1, r)]
        def boxed(x0, x1, y0, y1, t=.05): [p.block(a, b, -.035, .035, c, d) for a, b, c, d in ((x0, x1, y0, y0 + t), (x0, x1, y1 - t, y1), (x0, x0 + t, y0 + t, y1 - t), (x1 - t, x1, y0 + t, y1 - t))]
        h = W / 2; p.block(-h, h, -.06, .06, H - .07, H); p.block(-h, h, -.05, .05, 0, .07); [p.block(x - .05, x + .05, -.05, .05, .07, H - .07) for x in (-h + .05, h - .05)]
        if kind == "west":
            E = [-h + .1, -1.32, -.52, .52, 1.32, h - .1]
            for j, (a, b) in enumerate(zip(E, E[1:])): boxed(a, b, .07, H - .07); field(a + .05, b - .05, .12, H - .12, ("xring", "ring", "scale", "ring", "xring")[j], (3, 3, 4, 3, 3)[j])
        elif kind == "xring":
            for j, (a, b) in enumerate(((-h + .1, -.72), (-.72, .72), (.72, h - .1))): boxed(a, b, .07, H - .07); field(a + .05, b - .05, .12, H - .12, ("x", "xring", "x")[j], (4, 5, 4)[j])
        elif kind == "framed":
            field(-h + .1, h - .1, H - .32, H - .07, "xring", 11); p.block(-h + .1, h - .1, -.035, .035, H - .36, H - .31)
            for j in range(4): e = (W - .2) / 4; a = -h + .1 + e * j; boxed(a + .02, a + e - .02, .07, H - .36); field(a + .07, a + e - .07, .12, H - .41, ("x", "ring")[j % 2], 4)
        elif kind == "fret": [(boxed(a, b, .07, H - .07), field(a + .05, b - .05, .12, H - .12, f, n)) for a, b, f, n in ((-h + .1, -.95, "studs", 3), (-.95, .95, "fret", 5), (.95, h - .1, "studs", 3))]
        else: [(boxed(a, b, .07, H - .07), field(a + .05, b - .05, .12, H - .12, f, n)) for a, b, f, n in ((-h + .1, -.62, "ring", 4), (-.62, .62, "studs", 4), (.62, h - .1, "ring", 4))]
    m, p = LAT[kind]; Y.share("railing bronze", "gallery railings' lattices", kind, lambda: m, q.place(0, G2, 0)); Y.share("railing bronze", "gallery railings' frames", kind, lambda: p, q.place(0, G2, 0))


def before(P, m):
    """the part of a polygon [(x, y, z)] nearer the middle than the upright plane through m that faces it"""
    d = [p[0] * m[0] + p[2] * m[1] - m[0] ** 2 - m[1] ** 2 for p in P]; out = []
    for p, q, s, t in zip(P, P[1:] + P[:1], d, d[1:] + d[:1]):
        if s <= 0: out.append(p)
        if s * t < 0: out.append(tuple(a + (b - a) * s / (s - t) for a, b in zip(p, q)))
    return out


def outside(Y):
    """the lean-to roof, the drum's pilasters and arcade, gables, the folded dome and its lantern"""
    b = Buf()
    for i in range(16):
        p, q = [(x * (GO + .35) / GO, z * (GO + .35) / GO) for x, z in (XVIO[i], XVIO[(i + 1) % 16])]; k = (i + 1) % 16
        a = lambda j: (lambda t: rad(k, *t))(j)
        P = [(p[0], F + 16.3, p[1]), (q[0], F + 16.3, q[1]), *[(v[0], F + 20.3, v[1]) for v in ((OCTO[k // 2], OCTO[k // 2 - 1]) if k % 2 == 0 else (OCTO[k // 2],))]]
        if k in (0, 1, 15): P = before(P, rad(k, 0, GI + .1))                    # (as far as the choir's west wall, which stands on the ambulatory's inner line)
        b.poly(P, (0, 1, 0))
    Y.put("lead", "gallery roof", b)
    moulding(Y, "ashlar gold", "gallery eaves", XVIO, [(0, -.35), (.12, -.3), (.12, -.12), (.34, 0), (.34, .1), (0, .1)], F + 16.2)
    # corner pilasters in two tiers, their capitals worn antique ones
    def pil(h):
        m = M3(); a = PI / 8
        for s in (-1, 1): c, d = math.cos(s * a), math.sin(s * a); R = lambda u, z: (u * c + z * d, -u * d + z * c)
        for s in (-1, 1):
            c, d = math.cos(s * a), math.sin(s * a); g = lambda u, z, y: (u * c + z * d, y, -u * d + z * c); q = lambda w0, w1, z, y0, y1: m.rings([[g(s * u, v, y) for u, v in ((w0, -.1), (w1, -.1), (w1, z), (w0, z))] for y in (y0, y1)])
            q(.02, .62, .2, 0, .3); q(.05, .55, .13, .3, h - .5); q(.02, .6, .18, h - .5, h - .42); q(.04, .62, .24, h - .42, h - .12); q(0, .7, .3, h - .12, h)
        return m
    for i in range(8):
        a = PI / 8 + PI / 4 * i; p = OCTO[i]; f = _F(*p, facing((math.cos(a), math.sin(a))))
        Y.share("ashlar gold", "drum's corner pilasters", 1, lambda: pil(5.2), f.place(0, F + 20.3, 0)); q = fr(2 * i, 0, AO); w = 2 * AO * math.tan(PI / 8); Y.share("ashlar gold", "the drum's blind arcade", 1, lambda: arcade(w), q.place(0, F + 26.15, 0)); Y.share("ashlar gold", "ring of gables", 1, lambda: gable(w)[0], q.place(0, F + 29.2, 0)); Y.share("dark opening", "gables' little windows", 1, lambda: gable(w)[1], q.place(0, F + 29.2, 0)); Y.share("sandstone pale", "gables' windows", 1, lambda: gable(w)[2], q.place(0, F + 29.2, 0))
        def fr2(o_):
            m = M3(); r, h = .875, 2.45; [m.rings([[(-R * math.cos(u), h + R * math.sin(u), z) for u, R in ((PI * j / 9 + .01, r), (PI * (j + 1) / 9 - .01, r), (PI * (j + 1) / 9 - .01, r + .4), (PI * j / 9 + .01, r + .4))] for z in (-.05, .04)]) for j in range(9)]; [m.block(*sorted((s * r, s * (r + (.5 if j % 2 else .32)))), -.05, .04, .35 * j, .35 * (j + 1) - .012) for s in (-1, 1) for j in range(7)]; m.block(-r - .1, r + .1, -.05, .14, -.16, 0); return m
        Y.share("ashlar gold", "drum windows' frames", 1, lambda: fr2(0), q.place(0, F + 21.3, 0))
    for y, h, e in ((F + 25.6, .35, .3), (F + 29.0, .4, .42)): moulding(Y, "ashlar gold", "drum cornices", OCTO, [(0, 0), (e * .35, 0), (e * .5, h * .4), (e, h * .7), (e, h), (0, h + .12)], y)
    # the folded dome: ridges off the gables' tips, a belly over every corner, a fold between the two
    y0, y1, yt = F + 29.35, F + 35.5, F + 41.7; n = 12; V = {}; b = Buf(); w = AO * math.tan(PI / 8)
    def S(t): return AO + .15 - (AO - 1.75) * (.82 * t + .18 * t ** 3), y1 + (yt - y1) * (1 - (1 - t) ** 1.45)
    def C(t): a = t * PI / 2; r = 1.95 + (9.72 - 1.95) * math.cos(a) ** .8 + .55 * math.sin(2 * a) * (1 - t * .3); return r, y0 + (yt - y0) * math.sin(a) ** 1.12
    for i in range(8):
        for s in (-1, 1):
            rows = []
            for j in range(n + 1):
                t = j / n; rs, ys = S(t); rc, yc = C(t); p = rad(2 * i, 0, rs); c = rad(2 * i + s, 0, rc)
                gx = rad(2 * i, -s * w * .5, AO + .12); g = (gx[0], (y0 + y1) / 2, gx[1]); u = (1 - t) ** 1.0; m = [(p[0] + c[0]) / 2, (ys + yc) / 2, (p[1] + c[1]) / 2]; k = .945 - .05 * math.sin(PI * min(1, t * 1.15)); m = [m[0] * k, m[1], m[2] * k]; f = max(0, 1 - t * 3); f = f * f; v = tuple(g[q] * f + m[q] * (1 - f) for q in range(3))
                cc = [rad(2 * i + s, s * e * rc * .115 * (1 - .25 * t), rc * .985 * (1 if e else 1)) for e in (1,)][0]; rows.append([(p[0], ys, p[1]), v, (lambda z: (z[0], yc * .985 + ys * .015, z[1]))(cc), (c[0], yc, c[1])])
            for A_, B_ in zip(rows, rows[1:]):
                for q in range(3): b.poly([A_[q], A_[q + 1], B_[q + 1], B_[q]], (A_[q][0], 4, A_[q][2]))
    Y.put("dome lead", "folded dome", b)
    m = M3(); L = M3(); T = yt - .2; m.lathe([(2.25, T), (2.25, T + .25), (1.7, T + .4), (1.7, T + .95), (1.85, T + 1.0), (1.85, T + 1.12), (1.2, T + 1.14)], 8, turn=PI / 8)
    for i in range(8): a = PI / 4 * i + PI / 8; m.box(1.45 * math.cos(a), 1.45 * math.sin(a), .3, .3, T + 1.1, T + 3.2)
    for i in range(8):
        a = PI / 4 * i; f = _F(1.36 * math.cos(a), 1.36 * math.sin(a), facing((math.cos(a), math.sin(a)))); o = M3(); o.strip([(u, .65) for u, _ in _semi(.88)], [(u, v) for u, v in _semi(.88)], -.1, .1); Y.share("lantern wood", "lantern's arches", 0, lambda: o, f.place(0, T + 2.62, 0))
    m.lathe([(1.5, T + 3.15), (1.95, T + 3.3), (1.95, T + 3.45), (1.4, T + 3.5)], 8, turn=PI / 8); Y.put("lantern wood", "lantern", m); L.lathe([(1.85, T + 3.45), (1.72, T + 3.8), (1.3, T + 4.4), (.6, T + 4.8), (.2, T + 5.0), (.12, T + 5.3), (.3, T + 5.5), (.08, T + 5.75), (.05, T + 5.9)], 8, turn=PI / 8); Y.put("dome lead", "lantern's cap", L); x = M3(); cross(x, 0, T + 5.8, 0, 1.6, .07, PI / 2); Y.put("gilt", "lantern's cross", x)


def _semi(w, n=8): return [(-w / 2 * math.cos(PI * i / n), w / 2 * math.sin(PI * i / n)) for i in range(n + 1)]


def arcade(w):
    """a side's row of blind arches on little shafts"""
    m = M3(); n = 7; e = (w - .5) / n; m.block(-w / 2 + .02, w / 2 - .02, -.05, .1, 0, .35); m.block(-w / 2 + .02, w / 2 - .02, -.05, .12, 2.35, 2.85)
    for i in range(n + 1): x = -w / 2 + .25 + e * i; m.lathe([(.1, .35), (.075, .45), (.075, 1.55), (.13, 1.75), (.13, 1.85)], 4, x, .08)
    for i in range(n): x = -w / 2 + .25 + e * (i + .5); m.strip([(x + u, 2.36) for u, _ in _semi(e * .86, 6)], [(x + u, 1.85 + v) for u, v in _semi(e * .86, 6)], -.05, .11)
    for s in (-1, 1): m.block(*sorted((s * (w / 2 - .02), s * (w / 2 - .26))), -.05, .11, .35, 2.36)
    return m


_G = {}
def gable(w, h=6.25):
    """a gable with its little windows, two and one: (stone, dark, shafts)"""
    if _G: return _G[0]
    m, d, s_ = M3(), Buf(), M3(); hw = w / 2 + .1; m.rings([[(-hw, 0, z), (hw, 0, z), (0, h, z)] for z in (-.35, .06)]); a = math.atan2(h, hw)
    for s in (-1, 1): m.rings([[(s * hw, 0, z), (s * (hw + .28), 0, z), (0, h + .4, z), (0, h, z)] for z in (-.5, .2)])
    for x, y, k in ((-1.25, .55, 1), (1.25, .55, 1), (0, 3.0, .86)):
        for j in (-1, 1):
            c = x + j * .34 * k; L = [(c - .23 * k, y), *[(c + u * k, y + 1.05 * k + v * k) for u, v in _semi(.46, 6)], (c + .23 * k, y)]
            for i in range(1, len(L) - 1): d.poly([(*L[0], .075), (*L[i], .075), (*L[i + 1], .075)], (0, 0, 1))
        for c in (-.62, 0, .62): s_.lathe([(.09 * k, y), (.06 * k, y + .1), (.06 * k, y + .85 * k), (.12 * k, y + 1.05 * k)], 4, x + c * k, .12)
        P_ = _semi(1.42 * k, 10); s_.strip([(x + u * 1.16, y + 1.05 * k + v * 1.2) for u, v in P_], [(x + u, y + 1.05 * k + v) for u, v in P_], .04, .18); s_.block(x - .8 * k, x + .8 * k, .03, .2, y - .12, y)
        hoop(s_, (x, y + 1.42 * k), .13 * k, .06, .1, 8, z=.09)
    _G[0] = (m, d, s_); return _G[0]
