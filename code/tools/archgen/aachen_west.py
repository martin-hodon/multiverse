"""THE WESTERN BUILDING: porch of 1788 with the Wolf's Door, the barrel-vaulted hall, the two Carolingian stairs, the room behind the throne with Matare's window in the great
niche, the open gallery for the showing of the relics, the relic chapels on the stair towers, the tower of 1879-84, its spire, the bridge to the octagon."""
from aachen_kit import *

TB = F + 26.0                                    # the bridge's floor
SC = 18.6                                        # the stairs' middle, from the octagon's
WX = -25.7; NB = -24.7; HW = 3.13                # the west front, the back of its niche, half the hall
TX = (-23.8, -14.6); TZ = 4.6; TM = -19.2        # the tower's shaft
STAIR = {9: rad(9, 0, SC), 7: rad(7, 0, SC)}
SHAFT = F + 44.4; STAGE = F + 49.0; TIP = 74.0
PORCH = [(-25.7, -4.6), (-26.4, -4.6), (-28.5, -2.55), (-28.5, 2.55), (-26.4, 4.6), (-25.7, 4.6)]
STAIRS = {}


def well(c, flats, r=2.36, n=18):
    """a round well with flat places for its doors"""
    h = math.asin(.66 / r); keep = [2 * PI * i / n for i in range(n)]; f = [(a, h) for a in flats]; A = []
    d = lambda a, b: abs((a - b + PI) % (2 * PI) - PI)
    A = [a for a in keep if all(d(a, x) > h + .12 for x, _ in f)] + [(x + s * h) % (2 * PI) for x, _ in f for s in (-1, 1)]
    return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for a in sorted(A)]


def openings(W):
    Y = W.Y; H = [(-24.6, -HW), (-16.45, -HW), (-16.45, HW), (-24.6, HW)]; U = [(-23.8, -HW), (-16.45, -HW), (-16.45, HW), (-23.8, HW)]
    W.ring(H, F, F + 3.9, "hall wall", out=False, skip=(1, 3), bands=[(F + .3, "marble plinth")]); W.ring(H, F, F + 6.75, "hall wall", out=False, skip=(0, 2)); W.ring(U, G2, F + 13.6, "room wall", out=False, skip=(1, 3), bands=[(G2 + .3, "marble plinth")]); W.ring(U, G2, F + 16.8, "room wall", out=False, skip=(0, 2))
    # the front: rubble, its niche three floors high, cut back over the porch
    block = [(-20.9, 6.15), (WX, 6.15), (WX, -6.15), (-20.9, -6.15)]; W.ring(block, 0, TB - .35, "rubble", closed=False, skip=(1,), bands=[(.55, "ashlar base")]); W.ring(block, 0, TB - .35, "rubble", closed=False, skip=(0, 2), bands=[(.55, "ashlar base")])
    W.faces.append(((NB, 2.71), (NB, -2.71), (1, 0), F + 9.35, F + 19.3, "hidden", (), [])); W.op((-25.2, 0), (-1, 0), 5.4, F + 9.4, F + 16.5, reach=(.8, .8), role="rubble", dress=[lambda Y, o: Y.share("ashlar gold", "great niche's arch", 0, lambda: join([*voussoirs(5.4, .55, .4, 25)]), o.place(o.t1, F + 16.5))])
    W2 = Walls(Y); W2.faces.append(((NB, 2.7), (NB, -2.7), (-1, 0), F + 9.4, F + 19.2, "rubble", (), [])); W2.faces.append(((-23.8, HW), (-23.8, -HW), (1, 0), G2, F + 16.8, "room wall", (), []))
    for u, sp in ((0, F + 14.0), (-1.5, F + 13.1), (1.5, F + 13.1)): W2.op((-24.25, u), (-1, 0), 1.15, F + 10.2, sp, "point", reach=(.8, .8), role="window reveal", dress=[matare])
    # the doors
    W.op((-25.15, 0), (-1, 0), 4.4, F, F + 3.7, reach=(1, 1), role="hall wall", floor=F); W.op((-15.78, 0), (-1, 0), 2.9, F, F + 4.2, "flat", reach=(1, 1), role="portal stone", floor=F, dress=[portal])
    W.op((-15.78, 0), (-1, 0), 4.0, G2, F + 11.6, reach=(1, 1), role="gallery marble", floor=G2)
    Q = [(x + (.75 if x < -28 else .55 if x < -26 else 0), z * (.8 if x < -26 else .87)) for x, z in PORCH]
    W.ring(Q, F, F + 6.6, "hall wall", out=False, skip=(5,), bands=[(F + .3, "marble plinth")]); W.ring(PORCH, 0, F + 7.6, "bluestone", skip=(5,)); d = [(-1, 0), _n(PORCH[1], PORCH[2]), _n(PORCH[3], PORCH[4])]
    W.op((-28.1, 0), d[0], 2.75, F, F + 3.95, "flat", reach=(.8, .8), role="bluestone", floor=F, dress=[wolf]); W.op((-28.1, 0), d[0], 2.5, F + 4.45, F + 4.5, reach=(.8, .8), role="bluestone", dress=[fan])
    for s, n in ((-1, d[1]), (1, d[2])): c = (-27.2, s * 3.28); W.op(c, n, 1.0, F, F + 2.3, "flat", reach=(.8, .8), role="bluestone", floor=F, dress=[side]); W.op(c, n, .85, F + 3.05, F + 5.05, reach=(.8, .8), role="bluestone", dress=[fan])
    # the stairs: a well with a flat side to each door
    for k, c in STAIR.items():
        a = math.atan2(-c[1], -c[0]); fl = [a] + ([PI / 2] if k == 9 else []); top = TB + 3.0 if k == 9 else F + 13.4; R = well(c, fl)
        W.ring(R, F, top, "stair wall", out=False); u_ = ray(k); out = [(x + e * u_[0], z + e * u_[1]) for x, z in circle(*c, 3.95, 20) for e in (max(0, GI + .03 - x * u_[0] - z * u_[1]),)]; out = [p for i, p in enumerate(out) if any(q[0] * u_[0] + q[1] * u_[1] > GI + .04 for q in (out[i - 1], p, out[(i + 1) % 20]))]; out = [(lambda D: (x - (5.1 - D) * (-15.1 - x) / D, z - (5.1 - D) * (15.0 - z) / D) if D < 5.1 else (x, z))(math.hypot(-15.1 - x, 15.0 - z)) for x, z in out]; W.ring(out, 0, TB - .35, "rubble brick", bands=[(.55, "ashlar base")]); STAIRS[k] = (R, top)
        for y in (F, G2): W.op(rad(k, 0, (GI + SC - 2.3) / 2), ray(k), 1.0, y, y + 2.1, "semi", reach=(1.2, 1.2), role="stair wall", floor=y)
        for i, y in enumerate((F + 3.2, F + 6.3, F + 10.6, F + 14.6, F + 18.6, F + 22)):
            if y < top: e = PI + (.166 if k == 7 else -.166); W.op((c[0] + 3.2 * math.cos(e), c[1] + 3.2 * math.sin(e)), (math.cos(e), math.sin(e)), .26, y, y + .9, "flat", reach=(1.2, 1.2), role="stair wall")
    # the tower room at the bridge, the shaft over it with its belfry windows
    T = [(TX[0] + 1.4, -3.2), (TX[1] - 1.4, -3.2), (TX[1] - 1.4, 3.2), (TX[0] + 1.4, 3.2)]; W.ring(T, TB, TB + 5.0, "room wall", out=False); O = [(TX[0], -TZ), (TX[1], -TZ), (TX[1], TZ), (TX[0], TZ)]; W.ring(O, TB - .4, SHAFT, "ashlar gold")
    W.op((STAIR[9][0], -4.0), (0, 1), 1.0, TB, TB + 2.1, "semi", reach=(1.4, 1.2), role="stair wall", floor=TB); W.op((-15.3, 0), (1, 0), 1.3, TB, TB + 2.3, "point", reach=(.9, .9), role="sandstone", floor=TB, door="oak"); W.op((-23.1, 0), (-1, 0), 1.3, TB, TB + 2.3, "point", reach=(.9, .9), role="sandstone", floor=TB, door="oak")
    I = offset(O, -.9); W.ring(I, F + 32.6, F + 42.2, "dark", out=False)
    for d, m in (((1, 0), (TX[1] - .45, 0)), ((-1, 0), (TX[0] + .45, 0)), ((0, 1), (TM, TZ - .45)), ((0, -1), (TM, -TZ + .45))):
        for u in (-2.35, 0, 2.35): W.op((m[0] + d[1] * u, m[1] + d[0] * u), d, 1.35, F + 33.4, F + 39.4, "point", reach=(.7, .7), role="sandstone", dress=[louvre])
    W2.finish()


def _n(p, q): d = math.dist(p, q); n = ((q[1] - p[1]) / d, -(q[0] - p[0]) / d); return n if n[0] < 0 else (-n[0], -n[1])


def matare(Y, o):
    """Ewald Matare's window (1953): bronze with panes of rock crystal, rounded stones in a net"""
    w, h, t = o.w, o.spring - o.sill, o.top - o.spring; q = random.Random(3)
    def make():
        m = M3(); m.strip([(-w / 2, h + t * .98), (0, h + t), (w / 2, h + t * .98)], [(-w / 2, h + t * .97), (0, h + t * .97), (w / 2, h + t * .97)], -.01, .01); y = .3
        while y < h + t * .5:
            for x in ((-.3, .3) if int(y / .42) % 2 else (-.42, 0, .42)): hoop(m, (x, y), .13 + .03 * q.random(), .035, .05, 7)
            y += .42
        for y in [k * (h / 7) for k in range(8)]: m.block(-w / 2, w / 2, -.03, .03, y - .02, y + .02)
        return m
    pl = o.place((o.t0 + o.t1) / 2, o.sill); Y.share("window bronze", "Matare's bronze net", (r4(h),), make, pl); g = Buf(); L = [(u, y - o.sill) for u, y in o.line]
    for i in range(1, len(L) - 1): g.poly([(*L[0], 0), (*L[i], 0), (*L[i + 1], 0)], (0, 0, 1))
    Y.put("glass crystal", "Matare's window", g, [pl], kind="glass")


def portal(Y, o):
    """the stone portal to the church, its Latin lintel; the grille of black steel and glass stands open"""
    m = M3(); w, h = o.w, o.top - o.sill
    for s, t in ((1, o.t1), (-1, o.t0)):
        z = lambda a, b: sorted((s * a, s * b)); m = M3(); [m.block(*sorted((e * w / 2, e * (w / 2 + .75))), *z(-.02, .1), 0, h + .8) for e in (-1, 1)]; m.block(-w / 2, w / 2, *z(-.02, .1), h, h + .8); [m.block(*sorted((e * (w / 2 + .62), e * (w / 2 + .82))), *z(-.02, .2), 0, h + .98) for e in (-1, 1)]; m.block(-w / 2 - .62, w / 2 + .62, *z(-.02, .2), h + .78, h + .98); Y.put("portal stone", "portal of the church", m, [o.place(t, F)])
    b = Buf(); b.poly([(-w / 2, h + .16, .105), (w / 2, h + .16, .105), (w / 2, h + .6, .105), (-w / 2, h + .6, .105)], (0, 0, 1)); Y.put("portal words", "the lintel's words", b, [o.place(o.t1, F)])
    g, p = M3(), Buf(); W_ = w / 2 - .06; [g.block(x - .018, x + .018, -.02, .02, .02, h - .05) for x in [W_ * i / 6 for i in range(7)]]; [g.block(0, W_, -.02, .02, y - .018, y + .018) for y in [(h - .07) * i / 9 + .03 for i in range(10)]]; p.poly([(0, .02, 0), (W_, .02, 0), (W_, h - .06, 0), (0, h - .06, 0)], (0, 0, 1))
    Y.put("steel black", "grille doors", g, [o.place(o.t0 + .1, F, 0)[:3] + [r4(o.yaw() + PI / 2)] if False else SITE.place(*_at(o, -w / 2 + .03, o.t0 - .02), o.yaw() + PI / 2 + .12), SITE.place(*_at(o, w / 2 - .03, o.t0 - .02), o.yaw() + PI / 2 - .12)]); Y.put("clear glass", "grille doors' glass", p, [SITE.place(*_at(o, -w / 2 + .03, o.t0 - .02), o.yaw() + PI / 2 + .12), SITE.place(*_at(o, w / 2 - .03, o.t0 - .02), o.yaw() + PI / 2 - .12)])


def _at(o, u, t, y=F): p = o.pt(u, t); return (p[0], y, p[1])


def wolf(Y, o):
    """THE WOLF'S DOOR, Carolingian bronze cast in one piece a leaf, eight fields, a lion's head with a ring in a wreath of acanthus: its leaves stand open"""
    def make():
        m = M3(); w, h = 1.36, 3.93; m.block(0, w, -.04, .04, 0, h); xs, ys = [.07, .69, 1.29], [.09 + (h - .16) * k / 4 for k in range(5)]
        for i in range(2):
            for j in range(4):
                x0, x1, y0, y1 = xs[i], xs[i + 1] - .04, ys[j], ys[j + 1] - .05
                for s in (-1, 1): [m.block(a, b, *sorted((s * .038, s * .062)), c, d) for a, b, c, d in ((x0, x1, y0, y0 + .05), (x0, x1, y1 - .05, y1), (x0, x0 + .05, y0 + .05, y1 - .05), (x1 - .05, x1, y0 + .05, y1 - .05))]; [0 for _ in ()]
        for s in (-1, 1):
            c = (.69, 1.62); g = lambda a, r, z: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), s * z)
            for i in range(24): a = 2 * PI * i / 24; m.rings([[g(a - .11, .13, .06), g(a + .11, .13, .06), g(a + .11, .13, .075), g(a - .11, .13, .075)], [g(a - .12, .18, .07), g(a + .12, .18, .07), g(a + .12, .18, .09), g(a - .12, .18, .09)], [g(a - .02, .23, .065), g(a + .02, .23, .065), g(a + .02, .23, .072), g(a - .02, .23, .072)]])
            ellipsoid(m, (c[0], c[1], s * .1), (.115, .125, .08), 10, 6); ellipsoid(m, (c[0], c[1] - .035, s * .17), (.055, .045, .04), 8, 4); [ellipsoid(m, (c[0] + e * .045, c[1] + .035, s * .165), (.02, .016, .015), 6, 3) for e in (-1, 1)]; [ellipsoid(m, (c[0] + e * .095, c[1] + .1, s * .1), (.03, .035, .03), 6, 3) for e in (-1, 1)]; hoop(m, (c[0], c[1] - .13), .085, .018, .02, 12, z=s * .17)
        return m
    m = make(); Y.put("door bronze", "Wolf's Door", m, [SITE.place(*_at(o, -o.w / 2 + .02, o.t0 - .05), o.yaw() + PI / 2 + .1), SITE.place(*_at(o, o.w / 2 - .02, o.t0 - .05), o.yaw() + PI / 2 - .1)], "THE WOLF'S DOOR (Wolfstuer), about 800: 3.95 x 2.75 m; its leaves stand open")
    f = M3(); w, h = o.w, o.top - o.sill; [f.block(*sorted((s * w / 2, s * (w / 2 + .3))), -.03, .13, 0, h + .32) for s in (-1, 1)]; f.block(-w / 2, w / 2, -.03, .13, h, h + .32); f.block(-w / 2 - .35, w / 2 + .35, -.03, .24, h + .32, h + .5); Y.put("bluestone", "Wolf's Door frame", f, [o.place(o.t1, F)])


def fan(Y, o):
    w, h, r = o.w, o.spring - o.sill, o.w / 2; pl = o.place((o.t0 + o.t1) / 2, o.sill); g = Buf(); L = [(u, y - o.sill) for u, y in o.line]
    for i in range(1, len(L) - 1): g.poly([(*L[0], 0), (*L[i], 0), (*L[i + 1], 0)], (0, 0, 1))
    m = M3(); [m.block(x - .015, x + .015, -.02, .02, 0, h + math.sqrt(max(0, r * r - x * x)) - .02) for x in [-r + w * i / max(3, round(w / .22)) for i in range(1, max(3, round(w / .22)))]]; [m.block(-r, r, -.02, .02, y - .012, y + .012) for y in [h * i / max(1, round(h / .4)) for i in range(max(1, round(h / .4)) + 1)]]; Y.put("steel black", "porch windows' bars", m, [pl]); Y.put("glass pale", "porch windows", g, [pl], kind="glass")
    f = M3(); q = lambda R: [(-R * math.cos(PI * i / 12), h + R * math.sin(PI * i / 12)) for i in range(13)]; f.strip(q(r + .2), q(r + .01), -.03, .09); [f.block(*sorted((s * r, s * (r + .2))), -.03, .09, -.1, h) for s in (-1, 1)]; f.block(-.13, .13, -.03, .2, h + r - .05, h + r + .4); Y.put("bluestone", "porch windows' frames", f, [o.place(o.t1, o.sill)])


def side(Y, o):
    m = M3(); m.block(0, .96, -.03, .03, 0, 2.27); [m.block(a, a + .36, -.045, .045, b, c) for a in (.09, .52) for b, c in ((.12, .95), (1.08, 2.14))]; s = 1 if o.at[1] > 0 else -1; Y.put("oak dark", "porch side doors", m, [SITE.place(*_at(o, -o.w / 2 + .02, o.t0 - .02), o.yaw() + PI / 2 + .1)])


def louvre(Y, o):
    def make():
        m = M3(); w = o.w; h = o.top - o.sill; [m.rings([[(-w / 2, y, .16), (w / 2, y, .16), (w / 2, y + .3, -.16), (-w / 2, y + .3, -.16)], [(-w / 2, y + .05, .17), (w / 2, y + .05, .17), (w / 2, y + .35, -.15), (-w / 2, y + .35, -.15)]]) for y in [.1 + .5 * k for k in range(int((o.spring - o.sill) / .5))]]; return m
    Y.share("louvre", "belfry louvres", 0, make, o.place(o.t0 + .35, o.sill)); Y.share("sandstone", "belfry tracery", 0, lambda: tracery(o.w, 0, o.spring - o.sill, 2, t=.12, d=.2, rich=False, far=True), o.place(o.t1 - .18, o.sill))
    Y.share("ashlar gold", "belfry hoods", 0, lambda: hood(o.w, o.spring - o.sill), o.place(o.t1, o.sill))


def hood(w, h, t=.16, out=.12, q=.95):
    m = M3(); a = lancet(w + 2 * t, h, q, 12); b = lancet(w, h, q, 12); m.strip(a, b, -.03, out); [m.block(*sorted((s * w / 2, s * (w / 2 + t))), -.03, out * .8, h - 1.0, h) for s in (-1, 1)]; return m


def build(Y):
    A = [PI * j / 12 for j in range(13)]
    def barrel(x0, x1, ys, r, role, nm, n=3, rise=1.0):
        b = Buf()
        for i in range(n):
            for a0, a1 in zip(A, A[1:]): b.poly([(x, ys + r * rise * math.sin(a), -r * math.cos(a)) for x, a in ((x0 + (x1 - x0) * i / n, a0), (x0 + (x1 - x0) * i / n, a1), (x0 + (x1 - x0) * (i + 1) / n, a1), (x0 + (x1 - x0) * (i + 1) / n, a0))], (0, -1, 0))
        Y.put(role, nm, b)
    barrel(-24.6, -16.45, F + 3.85, HW, "hall vault", "hall vault", rise=.93); barrel(-23.8, -16.45, F + 13.55, HW, "room vault", "vault of the room behind the throne")
    def fl(role, nm, P_, y, up=True): b = Buf(); b.flat(P_, y, up); Y.put(role, nm, b, **({"walked": True} if up else {}))
    Q = [(x + (.75 if x < -28 else .55 if x < -26 else 0), z * (.8 if x < -26 else .87)) for x, z in PORCH]; fl("hall floor", "hall floor", [(-24.6, -HW), (-16.45, -HW), (-16.45, HW), (-24.6, HW)], F); fl("hall floor", "porch floor", Q, F); fl("hall vault", "porch ceiling", Q, F + 6.6, False); fl("gallery floor", "floor behind the throne", [(-23.8, -HW), (-16.45, -HW), (-16.45, HW), (-23.8, HW)], G2)
    m = M3(); PB = PORCH[1:5]; moulding(Y, "bluestone", "porch cornice", [(-25.7, -4.6), *PB, (-25.7, 4.6)][::-1] if area(PORCH) < 0 else PORCH, [(-.02, 0), (.1, .05), (.16, .2), (.4, .32), (.4, .5), (0, .56)], F + 5.95, closed=False, out=1 if area(PORCH) > 0 else -1)
    fl("lead", "porch roof", PORCH, F + 7.45); b = M3()
    for (x, z), yaw, w in along(PB, .8, closed=False, out=-1): b.block(0, 0, 0, 0, 0, 0) if False else None; Y.share("flower box", "flowers on the porch", r4(w), lambda w=w: _flowers(w), SITE.place(x, F + 7.6, z, yaw))
    hw = 1.375; g = M3(); p = lambda k: [(-(hw + .95) * math.cos(PI * i / 14) * k, (hw + .5) * math.sin(PI * i / 14) * k) for i in range(15)]; g.strip([(u, F + 5.7 + v * 1.0) for u, v in p(1.0)], [(u, F + 5.55 + v * .86) for u, v in p(.9)], 0, .5); g.block(-.24, .24, 0, .62, F + 6.95, F + 7.75); [g.block(*sorted((s * 2.05, s * 2.5)), -.02, .3, 0, F + 5.95) for s in (-1, 1)]; [g.block(*sorted((s * 1.98, s * 2.57)), -.02, .38, *y) for s in (-1, 1) for y in ((0, .5), (F + 5.6, F + 5.95))]; Y.put("bluestone", "porch's curved gable", g, [SITE.place(-28.5, 0, 0, -PI / 2)])
    # the stairs
    for k, c in STAIR.items():
        a = math.atan2(-c[1], -c[0]); phi = PI / 2 - a; R, top = STAIRS[k]; r0, r1 = .8, 2.25; L = math.radians(48); n = 41; turn = (360 - 48) / n; ra = (r0 + r1) / 2; st = phi - math.radians(n * turn) - L / 2
        Y.parts.append((f"stair to the gallery {'north' if k == 9 else 'south'}", {"type": "spiral-stair", "radius": r1, "newel": r0, "turn": r4(turn), "top": 8.1, "steps": n, "soffit": .22, "landing": r4(L * ra), "postAbove": 3.6, "at": [[r4(c[0]), F, r4(c[1]), r4(st)]]}, "THE STAIR IN THE NORTH TURRET, some forty steps round a thick newel" if k == 9 else None))
        b = Buf(); b.flat(R, F); Y.put("stair floor", "stairs' floors", b, walked=True); b = Buf(); b.flat(R, top, False); Y.put("stair wall", "stairs' ceilings", b); space("stair", R, F - .05, top)
        if k != 9:   # (the south stair ends here: a barrier across the drop to its own last turn -- the north one goes on up)
            e = phi + L / 2; rail = lambda r, y: [r4(c[0] + r * math.sin(e) - .05 * math.cos(e)), r4(y), r4(c[1] + r * math.cos(e) + .05 * math.sin(e))]
            t = M3(); [t.beam(rail(r0 - .05, G2 + y), rail(r1, G2 + y), .04, .04) for y in (.5, 1.0)]; [t.beam(rail(r, G2), rail(r, G2 + 1.0), .04, .04) for r in (r0 + .1, ra, r1 - .05)]; Y.put("iron", "barrier at the stair's head", t)
        if k == 9:
            s0 = phi + L / 2; n = 92; e = 6 * PI - math.radians(24); turn = math.degrees(e - s0) / n; Y.parts.append(("stair to the bridge", {"type": "spiral-stair", "radius": r1, "newel": r0, "turn": r4(turn), "top": r4(TB - G2), "steps": n, "soffit": .22, "landing": r4(L * ra), "postAbove": 2.95, "at": [[r4(c[0]), r4(G2), r4(c[1]), r4(s0)]]}, "on up inside the same turret to the bridge, ninety-two steps"))
    m, i_ = M3(), M3()      # (the tower room's furniture: a long table with two benches, an iron-bound chest, a shelf of ledgers)
    m.block(TM - 1.1, TM + 1.1, 1.33, 2.17, TB + .72, TB + .79); [m.block(TM + s * .85 - .05, TM + s * .85 + .05, 1.45, 2.05, TB, TB + .72) for s in (-1, 1)]; m.block(TM - .85, TM + .85, 1.72, 1.78, TB + .25, TB + .35)
    for z in (.95, 2.55): m.block(TM - 1.05, TM + 1.05, z - .16, z + .16, TB + .42, TB + .47); [m.block(TM + s * .8 - .04, TM + s * .8 + .04, z - .13, z + .13, TB, TB + .42) for s in (-1, 1)]
    x0 = TX[0] + 1.4; m.block(x0 + .03, x0 + .65, 1.3, 2.7, TB, TB + .62); m.block(x0 + .01, x0 + .68, 1.27, 2.73, TB + .62, TB + .7); [i_.block(x0 + .0, x0 + .69, z - .03, z + .03, TB + .02, TB + .72) for z in (1.5, 2.0, 2.5)]
    m.block(TM - .9, TM - .84, 2.85, 3.2, TB, TB + 1.9); m.block(TM + .84, TM + .9, 2.85, 3.2, TB, TB + 1.9); [m.block(TM - .84, TM + .84, 2.85, 3.2, TB + y, TB + y + .04) for y in (.1, .7, 1.3, 1.86)]; bk = [M3(), M3()]; q = random.Random(2)
    for y in (.14, .74, 1.34):
        x = TM - .8
        while x < TM + .72: w = q.uniform(.05, .1); bk[q.random() < .4].block(x, x + w - .008, 2.92, 3.17, TB + y, TB + y + q.uniform(.3, .44)); x += w
    Y.put("oak dark", "tower room's furniture", m); Y.put("iron", "tower room's chest bands", i_); Y.put("awning", "tower room's ledgers", bk[0]); Y.put("oak beams", "tower room's ledgers, brown", bk[1])
    # the tower's floors at the bridge; the relics' gallery on the front
    fl("plank floor", "tower room floor", [(TX[0] + 1.4, -3.2), (TX[1] - 1.4, -3.2), (TX[1] - 1.4, 3.2), (TX[0] + 1.4, 3.2)], TB); b = M3(); b.block(TX[0] + 1.4, TX[1] - 1.4, -3.2, 3.2, TB + 4.6, TB + 4.9); [b.block(TX[0] + 1.4, TX[1] - 1.4, z - .14, z + .14, TB + 4.28, TB + 4.6) for z in (-2.4, -1.2, 0, 1.2, 2.4)]; Y.put("oak beams", "tower room beams", b)
    deck = [(WX - .55, -6.4), (TX[0], -6.4), (TX[0], 6.4), (WX - .55, 6.4)]; Y.put("bridge stone", "relics' gallery floor", slab(deck, TB - .35, TB), walked=True); c = M3(); [c.rings([[(WX + .02, y, z + s * .16) for s in (-1, 1)] + [(WX - x, y, z + s * .16) for s in (1, -1)] for y, x in ((TB - 1.2, .05), (TB - .75, .35), (TB - .35, .5))]) for z in [-5.9 + 1.18 * i for i in range(11)]]; Y.put("sandstone", "relics' gallery corbels", c)
    cx = [(TX[0], -6.4 + .15), (WX - .4, -6.25), (WX - .4, 6.25), (TX[0], 6.25)]
    for p, q in zip(cx, cx[1:]): L = math.dist(p, q); f = _F_((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, math.atan2(q[1] - p[1], -(q[0] - p[0]))); Y.put("sandstone", "relics' gallery parapet", balustrade(L - .2, 1.1), [f.place(0, TB, 0)])
    po, ro = M3(), Buf()
    for x, z in [(WX - .4, -6.25 + 12.5 * i / 6) for i in range(7)]: po.box(x, z, .3, .3, TB, TB + 1.25); po.lathe([(.13, TB + 1.25), (.1, TB + 1.35), (.1, TB + 2.3), (.2, TB + 2.55)], 8, x, z); po.block(x - .1, x + .1, z - .5, z + .5, TB + 2.5, TB + 2.68)
    po.block(WX - .55, WX - .25, -6.4, 6.4, TB + 2.68, TB + 2.9); Y.put("sandstone", "relics' gallery posts", po); R4 = [(WX - .95, -6.7), (TX[0] + .1, -6.7), (TX[0] + .1, 6.7), (WX - .95, 6.7)]; y0, y1 = TB + 2.85, TB + 3.9
    ro.poly([(R4[0][0], y0, R4[0][1]), (R4[1][0], y1, R4[1][1]), (R4[2][0], y1, R4[2][1]), (R4[3][0], y0, R4[3][1])], (0, 1, 0)); ro.poly([(R4[0][0], y0 - .1, R4[0][1]), (R4[1][0], y1 - .1, R4[1][1]), (R4[2][0], y1 - .1, R4[2][1]), (R4[3][0], y0 - .1, R4[3][1])], (0, -1, 0))
    for (x0, z0), (x1, z1), h0, h1, n in ((R4[0], R4[3], y0, y0, (-1, 0, 0)), (R4[0], R4[1], y0, y1, (0, 0, -1)), (R4[3], R4[2], y0, y1, (0, 0, 1))): ro.poly([(x0, h0 - .1, z0), (x1, h1 - .1, z1), (x1, h1, z1), (x0, h0, z0)], n)
    k_ = (y1 - y0) / (R4[1][0] - R4[0][0]); xw = TX[0] - .25; Y.put("oak dark", "relics' gallery wall plate", M3().block(xw, TX[0] + .02, -6.4, 6.4, TB + 3.2, y0 - .1 + k_ * (xw - R4[0][0]) + .005)); Y.put("slate", "relics' gallery roof", ro)
    roofs = Buf()      # (what is left of the western block beside the tower, between the relic chapels)
    roofs.flat([(TX[0], -6.15), (-15, -6.15), (-15, 6.15), (TX[0], 6.15)], TB - .34); Y.put("lead", "flat roofs by the tower", roofs)
    relic(Y); tower(Y); bridge(Y); niches(Y)
    space("hall", [(-28.4, -4.2), (-15.2, -4.2), (-15.2, 4.2), (-28.4, 4.2)], F - .05, F + 6.9); space("room behind the throne", [(-23.7, -HW), (-15.1, -HW), (-15.1, HW), (-23.7, HW)], G2 - .05, F + 16.6); space("tower room", [(TX[0] + 1, -3.2), (TX[1] - 1, -3.2), (TX[1] - 1, 3.2), (TX[0] + 1, 3.2)], TB - .05, TB + 4.7)


def _F_(x, z, yaw):
    from pena_kit import Frame; return Frame(x, z, yaw)


def _flowers(w):
    q = random.Random(4); m = M3(); m.block(-w / 2, w / 2, -.3, .0, 0, .22)
    for i in range(3): x = -w / 2 + w * (i + .5) / 3; ellipsoid(m, (x, .3 + .08 * q.random(), -.12), (.2, .15, .16), 5, 3); ellipsoid(m, (x, -.05 - .3 * q.random(), .06), (.07, .24, .05), 5, 3)
    return m


def relic(Y):
    """the relic chapels on the stair towers: eight-sided, with traceried windows, a parapet and a steep roof"""
    y0, y1 = TB - .35, F + 30.6
    for k, c in STAIR.items():
        s = 1 if k == 7 else -1; O = [(c[0] + x, c[1] + z) for x, z in gon(3.75, 8)]; W = Walls(Y); W.ring(O, y0, y1, "ashlar gold"); W.ring([(c[0] + x, c[1] + z) for x, z in gon(3.0, 8)], y0, y1, "hidden", out=False)
        for i in range(8):
            a = PI / 4 * (i + 1); d = (math.cos(a), math.sin(a))
            if d[1] * s < -.5: continue
            W.op((c[0] + 3.4 * d[0], c[1] + 3.4 * d[1]), d, 1.5, F + 26.9, F + 28.7, "point", reach=(.6, .6), role="sandstone", dress=[lambda Y, o: (window(Y, o, 2, depth=.55, glass="glass net", headg="glass net", rich=False, far=True), Y.share("sandstone", "relic chapels' hoods", 0, lambda: hood(o.w, o.spring - o.sill), o.place(o.t1, o.sill)))])
        if k == 9: W.op((c[0], c[1] + 3.4), (0, 1), 1.0, TB, TB + 2.1, "semi", reach=(.6, .6), role="stair wall", floor=TB)      # (the stair's door into the tower room goes through)
        W.finish(); moulding(Y, "ashlar gold", "relic chapels' cornices", O, [(0, 0), (.1, .05), (.3, .25), (.3, .4), (0, .42)], y1 - .4); j = next(j for j in range(8) if (O[j][1] + O[(j + 1) % 8][1]) / 2 * s < c[1] * s - 3.6); moulding(Y, "ashlar gold", "relic chapels' strings", [O[(j + 1 + n) % 8] for n in range(8)], [(0, 0), (.14, .0), (.14, .12), (0, .2)], F + 26.5, closed=False, out=1 if area(O) > 0 else -1)
        for i, ((x, z), yaw, w) in enumerate(along(offset(O, .1), 3, True)): Y.share("sandstone", "relic chapels' parapets", r4(w), lambda w=w: balustrade(w - .5, 1.0, step=.8), SITE.place(x, y1, z, yaw))
        for i, (x, z) in enumerate(offset(O, .12)): a = math.atan2(z - c[1], x - c[0]); Y.share("sandstone", "relic chapels' pinnacles", 0, lambda: pinnacle(.42, 1.35, 1.9, 0), SITE.place(x, y1, z, PI / 2 - a)); Y.share("sandstone", "relic chapels' corner shafts", 0, lambda: M3().box(0, 0, .4, .4, 0, y1 - y0 - .02), SITE.place(x, y0, z, PI / 2 - a))
        R = offset(O, -.7); Y.put("slate", "relic chapels' roofs", spire(R, y1 + .02, F + 35.8)); b = Buf(); b.flat(O, y1); Y.put("lead", "relic chapels' gutters", b)


def tower(Y):
    O = [(TX[0], -TZ), (TX[1], -TZ), (TX[1], TZ), (TX[0], TZ)]; prof = lambda e, h: [(0, 0), (e * .4, .04), (e, h * .6), (e, h), (0, h + .15)]
    for y in (F + 32.4, F + 43.0): moulding(Y, "ashlar gold", "tower's strings", O, prof(.22, .3), y)
    moulding(Y, "ashlar gold", "tower's cornice", O, prof(.5, .5), SHAFT - .5); b = Buf(); b.flat(offset(O, .3), SHAFT); Y.put("lead", "tower's walk", b); I = offset(O, -1.0)
    m = M3(); m.box(TM, 0, 7.4, 7.4, SHAFT, STAGE); Y.put("ashlar gold", "clock stage", m); mk = lambda: _clock()
    for d, (x, z) in (((1, 0), (TX[1] + .05, 0)), ((-1, 0), (TX[0] - .05, 0)), ((0, 1), (TM, TZ + .05)), ((0, -1), (TM, -TZ - .05))):
        Y.share("sandstone", "tower's parapets", 0, lambda: balustrade(5.6, 1.35, step=.42), SITE.place(x, SHAFT, z, facing(d))); q = (TM + d[0] * 3.7, d[1] * 3.7)
        for r, i in (("ashlar gold", 0), ("clock", 1), ("gilt", 2), ("slate", 3)): Y.share(r, ("clock gables", "clock faces", "clocks' hands", "clock gables' roofs")[i], i, lambda i=i: mk()[i], SITE.place(q[0], SHAFT, q[1], facing(d)))
        for u in (-2.6, 2.6): f = _F_(q[0], q[1], facing(d)); Y.share("dark opening", "clock stage's slits", 0, lambda: M3().block(-.25, .25, -.02, .03, .0, 1.0), f.place(u, SHAFT + 2.2, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = TM + sx * (TZ - .55), sz * (TZ - .55); t = M3(); t.box(0, 0, 1.75, 1.75, 0, 4.7); t.box(0, 0, 2.0, 2.0, 4.6, 4.9)
            Y.share("ashlar gold", "corner turrets", 0, lambda: t, SITE.place(x, SHAFT, z)); [Y.share("sandstone", "corner turrets' tracery", 0, lambda: tracery(1.0, 0, 2.3, 2, t=.09, d=.12, rich=False, far=True), SITE.place(x + .89 * math.sin(a), SHAFT + 1.5, z + .89 * math.cos(a), a)) for a in (0, PI / 2, PI, -PI / 2)]; [Y.share("dark opening", "corner turrets' panels", 0, lambda: M3().strip([(u, v) for u, v in lancet(1.0, 2.3)], [(u, 0) for u, v in lancet(1.0, 2.3)], -.02, .02), SITE.place(x + .88 * math.sin(a), SHAFT + 1.5, z + .88 * math.cos(a), a)) for a in (0, PI / 2, PI, -PI / 2)]
            r = M3(); r.lathe([(1.5, 0), (1.18, .5), (.05, 9.6)], 4, turn=PI / 4); g = M3(); g.lathe([(.05, 9.4), (.09, 9.7), (.28, 9.95), (.28, 10.1), (.08, 10.35), (.02, 10.7)], 8); Y.share("slate", "corner turrets' spires", 0, lambda: r, SITE.place(x, SHAFT + 4.85, z)); Y.share("gilt", "corner turrets' balls", 0, lambda: g, SITE.place(x, SHAFT + 4.85, z))
    s = M3(); y = STAGE; T = TIP - y; oct_ = lambda r, sq: [(TM + (r / max(abs(math.cos(a)), abs(math.sin(a))) if False else r * (1 / math.cos(PI / 8) if not sq else (1 / max(abs(math.cos(a)), abs(math.sin(a)))))) * math.cos(a), 0, (r * (1 / math.cos(PI / 8) if not sq else (1 / max(abs(math.cos(a)), abs(math.sin(a)))))) * math.sin(a)) for a in (PI / 8 + PI / 4 * i for i in range(8))]
    s.rings([[(x, y + h, z) for x, _, z in oct_(r, q)] for h, r, q in ((-.05, 4.3, True), (.25, 4.0, True), (2.6, 2.9, False), (T - .4, .1, False))]); Y.put("slate", "tower's spire", s, about="THE SPIRE of 1879-84, its tip 74 m up"); g = M3(); g.lathe([(.12, TIP - .6), (.14, TIP), (.45, TIP + .35), (.45, TIP + .55), (.14, TIP + .9), (.06, TIP + 1.4)], 10, TM, 0); hoop(g, (0, 0), .01, .001, .001, 3) if False else None; cross(g, TM, TIP + 1.3, 0, 3.0, .09, PI / 2); Y.put("gilt", "spire's ball and cross", g)


_CK = []
def _clock():
    if not _CK:
        m, c, h, r = M3(), M3(), M3(), M3(); m.block(-1.55, 1.55, -.1, .75, 0, 4.7); m.block(-1.7, 1.7, -.1, .85, 4.55, 4.8); [m.block(*sorted((s * 1.5, s * 1.2)), .7, .85, 0, 4.6) for s in (-1, 1)]; c.block(-1.1, 1.1, .74, .79, 2.1, 4.3)
        for i in range(12): a = PI / 6 * i; u, v = math.sin(a), math.cos(a); barb(h, [(.72 * u, 3.2 + .72 * v), (.95 * u, 3.2 + .95 * v)], .07, .03, .8)
        for a, l in ((.9, .5), (2.6, .82)): barb(h, [(0, 3.2), (l * math.sin(a), 3.2 + l * math.cos(a))], .07, .03, .83)
        r.rings([[(-1.75, 4.78, z), (1.75, 4.78, z), (0, 8.2, z0)] for z, z0 in ((.9, .3), (-1.0, -1.0))]); r.lathe([(.05, 8.0), (.08, 8.5), (.02, 8.9)], 5, 0, .1); _CK.extend((m, c, h, r))
    return _CK


def bridge(Y):
    """the bridge of the fourteenth century: an arch from the tower to the octagon, traceried parapets, posts and a leaded roof"""
    x0, x1, w = TX[1], -AO, 1.15; n = 12; m = M3(); L = x1 - x0; c = (x0 + x1) / 2; B_ = [(c + L / 2 * -math.cos(PI * i / n), TB - 2.9 + 2.2 * math.sin(PI * i / n)) for i in range(n + 1)]; m.strip([(x, TB - .22) for x, _ in B_], B_, -w, w); Y.put("bridge stone", "bridge", m, about="THE BRIDGE between the tower and the octagon, mid-fourteenth century"); d = M3(); d.block(x0, x1, -w - .12, w + .12, TB - .24, TB); Y.put("bridge stone", "bridge floor", d, walked=True)
    p, r = M3(), Buf()
    for s in (-1, 1):
        Y.put("sandstone", "bridge parapets", balustrade(L - .1, 1.05, step=.5), [SITE.place(c, TB, s * w, 0 if s > 0 else PI)]); p.block(x0, x1, s * w - .12, s * w + .12, TB + 2.35, TB + 2.55)
        for x in (x0 + .16, c - .95, c + .95, x1 - .16): p.box(x, s * w, .24, .24, TB + 1.05, TB + 1.4); p.lathe([(.09, TB + 1.4), (.09, TB + 2.0), (.18, TB + 2.35)], 8, x, s * w); p.rings([[(x + a * .5, y, s * w + e) for a, e in ((-1, -.09), (1, -.09), (1, .09), (-1, .09))] if y > TB + 2.2 else [(x + a * .1, y, s * w + e) for a, e in ((-1, -.09), (1, -.09), (1, .09), (-1, .09))] for y in (TB + 2.05, TB + 2.35)])
    e = w + .35
    for s in (-1, 1): r.poly([(x0, TB + 2.5, s * e), (x1, TB + 2.5, s * e), (x1, TB + 3.05, 0), (x0, TB + 3.05, 0)], (0, 1, 0)); r.poly([(x0, TB + 2.45, s * e), (x1, TB + 2.45, s * e), (x1, TB + 3.0, 0), (x0, TB + 3.0, 0)], (0, -1, 0)); r.poly([(x0, TB + 2.45, s * e), (x1, TB + 2.45, s * e), (x1, TB + 2.5, s * e), (x0, TB + 2.5, s * e)], (0, 0, s))
    Y.put("sandstone", "bridge posts", p); Y.put("lead", "bridge roof", r); q = M3(); [q.beam((x, TB + 3.0, 0), (x, TB + 3.35, 0), .04, .04) for x in [x0 + .2 + .4 * i for i in range(int(L / .4))]]; q.beam((x0, TB + 3.2, 0), (x1, TB + 3.2, 0), .03, .03); Y.put("iron", "bridge cresting", q)
    g = M3(); g.strip([(u, v) for u, v in lancet(1.05, 1.7)], [(u, 0) for u, v in lancet(1.05, 1.7)], -.02, .06); f = M3(); f.strip([(u, v) for u, v in lancet(1.45, 1.7)], [(u, v) for u, v in lancet(1.05, 1.7)], -.02, .16); [f.block(*sorted((s * .525, s * .725)), -.02, .16, 0, 1.7) for s in (-1, 1)]; pl = [SITE.place(-AO, TB, 0, -PI / 2)]; Y.put("oak dark", "closed door to the octagon's loft", g, pl); Y.put("sandstone", "loft door's frame", f, pl)


def niches(Y):
    """ornament of the front: string courses, quoins, the old mosaic field over Matare's window"""
    q = M3()
    for z in (-6.15, 6.15):
        s = 1 if z > 0 else -1; y = .6; i = 0
        while y < TB - .9: a = .85 if i % 2 else .5; b = .5 if i % 2 else .85; q.block(WX - .035, WX + a, *sorted((z - s * b, z + s * .035)), y, y + .5); y += .52; i += 1
    Y.put("ashlar gold", "western block's quoins", q); m = M3(); m.block(WX - .16, WX + .1, -6.3, 6.3, F + 9.05, F + 9.38); m.block(WX - .16, WX + .1, -6.3, 6.3, F + 20.6, F + 20.9); Y.put("ashlar gold", "western block's strings", m)
