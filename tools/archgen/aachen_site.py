"""THE SQUARES: the Domhof with its rows of houses in the west, the Muensterplatz in the south, the Katschhof in the north, the cloister and its court, houses, trees, lamps.
Outlines, trees, lamps and fountains from OpenStreetMap (ODbL); the houses' fronts are types."""
from aachen_kit import *
_F = PK.Frame
X0, X1, Z0, Z1 = -84, 60, -96, 52
COURT = (-62.7, -33.5, -55.9, -26.7)


_W = {}
def way(i):
    if i not in _W: R = [tuple(p) for p in OSM["ways"][str(i)]["at"]]; _W[i] = tidy(R[:-1] if math.dist(R[0], R[-1]) < .05 else R); ALL.append(_W[i])
    return _W[i]


ALL = []
def tidy(P_, e=1.1):
    """an outline without its small jogs"""
    P_ = list(P_); again = True
    while again and len(P_) > 4:
        again = False
        for i in range(len(P_)):
            a, b, c = P_[i - 1], P_[i], P_[(i + 1) % len(P_)]; d = math.dist(a, c) or 1; h = abs((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / d
            if math.dist(a, b) < e or h < .35: P_.pop(i); again = True; break
    return P_


def win(w, h):
    """a house's window: its stone frame and sill, and the pane before them with its sashes painted on"""
    f, g = Buf(), Buf(); front(f, -w / 2 - .14, w / 2 + .14, -.04, h + .16, 0, .05); front(f, -w / 2 - .22, w / 2 + .22, -.2, -.04, 0, .17); g.poly([(-w / 2, 0, .055), (w / 2, 0, .055), (w / 2, h, .055), (-w / 2, h, .055)], (0, 0, 1)); return f, g


def shop(w):
    f, g, a = M3(), M3(), M3(); f.block(-w / 2, w / 2, 0, .12, 2.75, 3.25); [f.block(x - .1, x + .1, 0, .12, 0, 2.75) for x in (-w / 2 + .1, w / 2 - .1, w * .12)]; f.block(-w / 2, w * .12, 0, .1, 0, .5); g.block(-w / 2 + .1, w * .12, .0, .04, .5, 2.75); g.block(w * .12, w / 2 - .1, 0, .04, .05, 2.75); f.block(w * .12, w / 2 - .1, .02, .08, 2.1, 2.18); f.block(-w / 2 + .1, w / 2 - .1, 1.18, 1.22, 2.36, 2.4); [f.beam((x, 2.62, .1), (x, 2.38, 1.2), .03, .03) for x in (-w / 2 + .25, w / 2 - .25)]; a.rings([[(x, 2.95 + v, z) for z, v in ((.05, 0), (1.25, -.55), (1.25, -.75), (1.22, -.75), (1.22, -.58), (.05, -.05))] for x in (-w / 2 + .1, w / 2 - .1)]); return f, g, a


def door(): f, d = M3(), M3(); [f.block(*sorted((s * .55, s * .75)), 0, .12, 0, 2.5) for s in (-1, 1)]; f.block(-.75, .75, 0, .12, 2.3, 2.55); d.block(-.55, .55, 0, .05, 0, 2.3); [d.block(a, a + .38, .05, .08, b, c) for a in (-.45, .07) for b, c in ((.2, .95), (1.1, 2.05))]; return f, d


def house(Y, P_, levels, tone, roof="slate", shops=False, h0=3.4, h=3.0, inset=2.3, rise=2.8, skip=()):
    s = 1 if area(P_) > 0 else -1; top = P + h0 + h * (levels - 1) + .5; b = Buf()
    for i, (p, q) in enumerate(zip(P_, P_[1:] + P_[:1])):
        n = ((q[1] - p[1]) * s, 0, -(q[0] - p[0]) * s); b.poly([(p[0], P - .1, p[1]), (q[0], P - .1, q[1]), (q[0], top, q[1]), (p[0], top, p[1])], n)
    Y.put(f"house {tone}", f"houses {tone}", b); moulding(Y, "house trim", "houses' eaves", P_, [(0, 0), (.12, .06), (.38, .24), (.38, .36), (0, .4)], top - .36); moulding(Y, "house base", "houses' feet", P_, [(0, 0), (.06, 0), (.06, .55), (.0, .6)], P - .02)
    R1 = offset(P_, .3); wid = min(max(p[0] for p in P_) - min(p[0] for p in P_), max(p[1] for p in P_) - min(p[1] for p in P_)); k = min(inset, wid * .3); R2 = offset(P_, -k); r = Buf()
    for (p, q), (u, v) in zip(zip(R1, R1[1:] + R1[:1]), zip(R2, R2[1:] + R2[:1])): r.poly([(p[0], top - .02, p[1]), (q[0], top - .02, q[1]), (v[0], top + rise, v[1]), (u[0], top + rise, u[1])], ((q[1] - p[1]) * s, 2, -(q[0] - p[0]) * s))
    r.flat(R2, top + rise); Y.put(roof, "houses' roofs", r); Y.put("lead", "houses' roof tops", slab(R2, top + rise, top + rise + .06)) if False else None
    for i, (p, q) in enumerate(zip(P_, P_[1:] + P_[:1])):
        L = math.dist(p, q)
        if i in skip or L < 2.4: continue
        n = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); o = (c[0] + n[0] * 1.2, c[1] + n[1] * 1.2); far = (c[0] + n[0] * 5, c[1] + n[1] * 5)
        if any(inside(o, R) for R in ALL if R is not P_ and not (R is way(83732903))) or (c[0] < -30.8 and P_[0][0] > -31.1 and c[1] < -25) or not (X0 < far[0] < X1 and Z0 < far[1] < Z1): continue      # (a party wall; a back that looks out of the picture)
        for (x, z), yaw, w in along([p, q], 3.0, closed=False, ends=.5, out=s):
            f = lambda y, o=0: SITE.place(x, y, z, yaw)
            for l in range(levels):
                if l == 0 and shops: continue
                for r_, m, nm in zip(("house trim", "sash pane"), win(1.05, 1.55 if l else 1.4), ("frames", "panes")): Y.share(r_, f"houses' window {nm}", 1.55 if l else 1.4, lambda m=m: m, f(P + (h0 + h * (l - 1) + .85 if l else 1.0)))
            d = M3(); d.block(-.55, .55, -1.2, .1, 0, 1.35); d.rings([[(-.7, 1.35, a), (.7, 1.35, a), (0, 2.0, a)] for a in (-1.6, .2)]); a, c = math.sin(yaw), math.cos(yaw)
            if wid > 6: Y.share("house trim", "dormers", 0, lambda: d, SITE.place(x - a * .55, top + .45, z - c * .55, yaw)); Y.share("dark glass", "dormers' panes", 0, lambda: M3().block(-.36, .36, .1, .13, .3, 1.15), SITE.place(x - a * .55, top + .45, z - c * .55, yaw))
        if shops:
            for (x, z), yaw, w in along([p, q], 4.6, closed=False, ends=.3, out=s):
                w = round(w * 5) / 5 - .1
                for r_, m, nm in zip(("shop front", "dark glass", "awning"), shop(w), ("fronts", "panes", "awnings")): Y.share(r_, f"shops' {nm}", r4(w), lambda m=m: m, SITE.place(x, P, z, yaw))
        elif L > 5:
            c = ((p[0] * .62 + q[0] * .38), (p[1] * .62 + q[1] * .38)); f = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); [Y.share(r_, f"houses' {nm}", 0, lambda m=m: m, SITE.place(c[0], P, c[1], facing(f))) for r_, m, nm in zip(("house trim", "street door"), door(), ("door frames", "doors"))]


def tree(seed, r=3.0, h=8.5):
    q = random.Random(seed); t, l = M3(), M3(); t.lathe([(.32, 0), (.2, .5), (.16, 2.4), (.1, h * .6)], 7); K = [(0, h * .62, 0)]
    for i in range(7): a = 2.4 * i; e = (r * .62 * math.cos(a), h * (.45 + .06 * i), r * .62 * math.sin(a)); t.beam((0, 1.9 + .35 * i, 0), e, .09, .09); K.append(e); l.beam(tuple(.5 * (u + v) for u, v in zip((0, 1.9 + .35 * i, 0), e)), e, .092, .092)
    for i in range(24):
        u, v = q.uniform(0, 2 * PI), q.uniform(-.75, 1); R = r * q.uniform(.72, 1.02) * math.sqrt(1 - v * v * .95 if abs(v) < 1 else .05); c = (R * math.cos(u), h * .64 + v * h * .34, R * math.sin(u)); s = q.uniform(1.15, 1.6); w = [q.uniform(.75, 1.2) for _ in range(3)]
        ellipsoid(l, c, (s * w[0], s * .6 * w[1], s * w[2]), 6, 3, lambda p: (p[0] + q.uniform(-.13, .13), p[1] + q.uniform(-.1, .1), p[2] + q.uniform(-.13, .13)))
    return t, l


def fence(Y, P_, closed=False):
    def unit(w): m = M3(); m.block(-w / 2, w / 2, -.02, .02, .18, .22); m.block(-w / 2, w / 2, -.02, .02, .88, .92); [m.block(x - .011, x + .011, -.011, .011, 0 if i in (3, 6) else .1, 1.08) for i, x in enumerate([-w / 2 + w * (i + .5) / 7 for i in range(7)])]; m.box(-w / 2, 0, .07, .07, 0, 1.2); m.lathe([(.02, 1.2), (.055, 1.26), (.0, 1.34)], 6, -w / 2); return m
    for (x, z), yaw, w in along(P_, 2.0, closed): Y.share("iron", "railings of the green", r4(round(w, 2)), lambda w=w: unit(w), SITE.place(x, P + .14, z, yaw))


def build(Y):
    [way(i) for i in (83732904, 76831308, 216676301, 216676300, 213201665, 220173262, 76831304, 428109400, 216676303, 213201669, 220173255, 213201671, 213201659, 213201660, 213201663, 213201666, 213201668, 213201664, 220173253, 213201661, 220173256, 83266223, 83989953, 83730773, 83732909, 83732903, 213201667, 83732902)]
    b = Buf(); b.flat([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], P); [b.poly([(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], P, q[1]), (p[0], P, p[1])], (q[1] - p[1], 0, -(q[0] - p[0]))) for p, q in (((X0, Z0), (X1, Z0)), ((X1, Z0), (X1, Z1)), ((X1, Z1), (X0, Z1)), ((X0, Z1), (X0, Z0)))]; Y.put("paving", "paving of the squares", b, walked=True)
    # the Domhof: low rows of quarry stone and brick, one of the canons' houses rendered
    for i, lv, tone, rf in ((83732904, 2, "quarry", "slate"), (76831308, 2, "brick", "slate"), (216676301, 2, "brick", "slate"), (216676300, 2, "cream", "slate"), (213201665, 2, "quarry", "slate"), (220173262, 3, "cream", "slate"), (76831304, 2, "quarry", "slate"), (428109400, 3, "red", "slate"), (216676303, 3, "cream", "slate")): house(Y, way(i), lv, tone, rf, h0=3.2, h=2.8, rise=3.2)
    T = way(213201667); W = Walls(Y); W.ring(T, 0, P + 9.5, "house quarry"); W.ring(offset(T, -.8), 0, P + 9.5, "hidden", out=False)
    s = 1 if area(T) > 0 else -1
    for p, q in zip(T, T[1:] + T[:1]):
        L = math.dist(p, q)
        if L > 6: d = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); W.op(((p[0] + q[0]) / 2 - d[0] * .4, (p[1] + q[1]) / 2 - d[1] * .4), d, 1.8, P + 3.2, P + 6.4, "point", reach=(.6, .6), role="sandstone", dress=[lambda Y, o: window(Y, o, 3, glass="glass chapel", headg="glass head", rich=False, far=True)])
    W.finish(); moulding(Y, "sandstone", "baptistery's cornice", T, [(0, 0), (.1, .05), (.35, .25), (.35, .4), (0, .45)], P + 9.1); c = [sum(p[j] for p in T) / len(T) for j in (0, 1)]; r = Buf()
    for (k0, y0), (k1, y1) in zip([(1.08, 9.5), (.9, 11.2), (.55, 12.6), (.34, 14.0), (.3, 14.6)], [(.9, 11.2), (.55, 12.6), (.34, 14.0), (.3, 14.6), (.02, 16.4)]):
        for p, q in zip(T, T[1:] + T[:1]): g = lambda p, k, y: (c[0] + (p[0] - c[0]) * k, P + y, c[1] + (p[1] - c[1]) * k); r.poly([g(p, k0, y0), g(q, k0, y0), g(q, k1, y1), g(p, k1, y1)], ((p[0] + q[0]) / 2 - c[0], 6, (p[1] + q[1]) / 2 - c[1]))
    Y.put("slate", "baptistery's hood", r, about="the baptistery at the Domhof's western end, under its curved hood")
    # the Muensterplatz's south side, the Nobis corner, the houses by the Katschhof
    tones = ["rose", "cream", "red", "ochre", "brick", "cream", "ochre", "rose", "red"]
    for j, i in enumerate((213201669, 220173255, 213201671, 213201659, 213201660, 213201663, 213201666, 213201668, 213201664, 220173253, 213201661, 220173256, 83266223, 83989953)): house(Y, way(i), int(OSM["ways"][str(i)]["tags"].get("building:levels", 3)), tones[j % 9], shops=True, h0=3.7, h=3.1)
    house(Y, way(83730773), 4, "ochre", h0=4.0, h=3.2, rise=3.4); house(Y, way(83732909), 4, "brick", h0=3.6, h=3.2); house(Y, cut(way(83732903), -1, 0, 31.0), 2, "quarry", h0=4.0, h=3.4, rise=4.0); foillan(Y); cloister(Y); green(Y)
    trees = [(x, z) for n, x, z in OSM["nodes"] if n == "tree" and X0 + 3 < x < X1 - 3 and Z0 + 3 < z < Z1 - 3]
    for i, (x, z) in enumerate(trees): [Y.share(r, f"plane trees' {nm}", i % 3, lambda m=m: m, SITE.place(x, P, z, i * 1.3)) for r, m, nm in zip(("bark", f"foliage {i % 2}"), TREES[i % 3], ("trunks", "crowns"))]
    tr = M3(); tr.rings([[(1.0 * math.cos(2 * PI * i / 16) * k, y, 1.0 * math.sin(2 * PI * i / 16) * k) for i in range(16)] for y, k in ((0, 1), (.03, 1), (.03, .3), (.0, .3))], loop=True); Y.put("iron", "trees' grates", tr, [SITE.place(x, P, z) for x, z in trees])
    lamp = M3(); lamp.lathe([(.2, 0), (.2, .15), (.12, .3), (.1, .9), (.055, 1.0), (.045, 3.3), (.09, 3.4), (.03, 3.5)], 6); lamp.beam((-.3, 3.15, 0), (.3, 3.15, 0), .03, .03); lamp.lathe([(.2, 4.12), (.24, 4.16), (.1, 4.4), (.03, 4.5), (.02, 4.62)], 6); [lamp.beam((.09 * math.cos(a), 3.5, .09 * math.sin(a)), (.19 * math.cos(a), 4.14, .19 * math.sin(a)), .02, .02) for a in (PI / 3 * i for i in range(6))]; gl = M3(); gl.lathe([(.08, 3.52), (.175, 4.12)], 6)
    L = [(x, z) for n, x, z in OSM["nodes"] if n == "lamp" and X0 < x < X1 and Z0 < z < Z1] + [(-34, -6.6), (-46, -6.6), (-58, -6.6), (-40, 6.0), (-54, 6.0), (-6, 27), (8, 28), (26, 25), (-22, 27), (44, -2), (44, 14)]; at = [SITE.place(x, P, z) for x, z in L]; Y.put("iron", "street lamps", lamp, at); Y.put("lamp glass", "street lamps' lanterns", gl, at); domhof(Y); fountains(Y); cafes(Y)


TREES = [tree(3), tree(5, 3.5, 9.5), tree(8, 2.6, 7.4)]


def domhof(Y):
    """before the porch: two clipped yews, flower pots, the flags of Mary's blue and white; benches"""
    y, p, f = M3(), M3(), M3(); q = random.Random(2)
    for i in range(9): k = i / 9; r = .62 * (1 - k) + .05; y.lathe([(r * .8, .45 + 2.3 * k), (r * 1.06, .58 + 2.3 * k), (r * .72, .78 + 2.3 * k)], 11, turn=.3 * i)
    p.lathe([(.3, 0), (.42, .5), (.45, .55), (.38, .55), (.3, .45)], 10); at = [SITE.place(-29.9, P, s * 2.35) for s in (-1, 1)]; Y.put("yew", "clipped yews", y, at); Y.put("terracotta", "yews' pots", p, at)
    for s in (-1, 1): [Y.share("flowers pink" if j % 2 else "yew", "flower balls", j % 2, lambda: _ball(q), SITE.place(-30.4 + .55 * j, P + .29, s * (3.05 + .1 * j))) for j in range(3)]; Y.share("terracotta", "flower balls' pots", 0, lambda: M3().lathe([(.17, 0), (.25, .32), (.2, .34)], 8), SITE.place(-30.4, P, s * 3.05)); Y.share("terracotta", "flower balls' pots", 0, lambda: M3(), SITE.place(-29.85, P, s * 3.15)); Y.share("terracotta", "flower balls' pots", 0, lambda: M3(), SITE.place(-29.3, P, s * 3.25))
    pole = M3(); pole.lathe([(.06, 0), (.045, 7.0), (.09, 7.05), (.0, 7.2)], 8); at = [SITE.place(-31.2, P, s * 5.4) for s in (-1, 1)]; Y.put("steel pale", "flag poles", pole, at)
    for c, u0, u1 in (("flag blue", .06, .5), ("flag white", .5, .94)): m = M3(); m.sheet([[(u0 + (u1 - u0) * i / 5, 6.8 - 3.0 * j / 7 - .15 * i / 5, .1 * math.sin(3 * (u0 + (u1 - u0) * i / 5) * 2 + j * .5) * (j + 1) / 8) for i in range(6)] for j in range(8)], .012); Y.put(c, f"flags, {c.split()[1]}", m, [[*a[:3], PI / 2 * .8] for a in at])
    bench = lambda: _bench(); [Y.share(r, f"benches' {nm}", nm, lambda i=i: _bench()[i], SITE.place(x, P, z, yw)) for i, (r, nm) in enumerate((("oak", "boards"), ("iron", "feet"))) for x, z, yw in ((-37, 7.4, PI), (-44, 7.4, PI), (-36, -8.6, 0), (-50, -8.6, 0), (-15, 29, 0), (4, 31, PI), (17, 30, PI), (28, 22, 0), (-14, -58, PI / 2), (3, -58, -PI / 2), (-14, -70, PI / 2), (3, -70, -PI / 2))]


def _ball(q): m = M3(); [ellipsoid(m, (.2 * math.cos(a) * math.cos(b), .1 + .2 * math.sin(b), .2 * math.sin(a) * math.cos(b)), (.1, .09, .1), 5, 3) for a, b in ((1.05 * i, .2 + .5 * (i % 3)) for i in range(12))]; return m
def _bench(): m, f = M3(), M3(); [m.rings([[(x, y, z + v) for y, v in ((.43, -.05), (.43, .05), (.47, .05), (.47, -.05))] for x in (-.95, -.75, .75, .95)]) for z in (-.16, -.04, .08, .2)]; [m.block(-.95, .95, -.27, -.23, y, y + .09) for y in (.62, .78)]; [f.bar([(x, 0, .22), (x, .42, .16), (x, .42, -.2), (x, .9, -.3)], [(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)]) for x in (-.75, .75)]; [f.block(x - .03, x + .03, -.24, -.18, 0, .43) for x in (-.75, .75)]; return m, f


def fountains(Y):
    b, w, z = M3(), M3(), M3(); b.lathe([(2.0, 0), (2.0, .18), (1.75, .2), (1.75, .55), (1.85, .62), (1.6, .62), (1.55, .3), (.35, .3), (.35, 1.0), (.25, 1.1), (.22, 2.6), (.4, 2.75), (.4, 2.9), (.0, 2.95)], 8); w.lathe([(1.58, .45), (1.58, .5), (.3, .5)], 16)
    at = [SITE.place(*(lambda p: (p[0], P, p[1]))(next((x, y) for n, x, y in OSM["nodes"] if n == "Vinzenzbrunnen")))]; Y.put("bluestone", "Vinzenz fountain", b, at); Y.put("water", "Vinzenz fountain's water", w, at); f = next((x, y) for n, x, y in OSM["nodes"] if n.startswith("Fisch")); m, fi = M3(), M3(); m.lathe([(1.3, 0), (1.3, .5), (1.4, .58), (1.1, .58), (1.05, .25), (.3, .25), (.3, .9), (.0, .95)], 12); ellipsoid(fi, (0, 1.15, 0), (.16, .4, .16), 8, 5); fi.beam((-.12, 1.0, .1), (-.35, 1.35, .22), .07, .07); fi.beam((.12, 1.0, .1), (.35, 1.35, .22), .07, .07); ellipsoid(fi, (0, 1.72, 0), (.13, .16, .14), 8, 5); [fi.beam((s * .08, .95, .05), (s * .12, .5, .1), .09, .09) for s in (-1, 1)]; [ellipsoid(fi, (s * .4, 1.45, .25), (.06, .19, .05), 6, 4) for s in (-1, 1)]; at = [SITE.place(f[0], P, f[1])]; Y.put("bluestone", "fish fountain", m, at); Y.put("dark bronze", "the fishpudding boy", fi, at, "the Fischpueddelchen: a boy with two fishes"); q = M3(); q.lathe([(1.08, .45), (1.08, .5), (.28, .5)], 14); Y.put("water", "fish fountain's water", q, at)


def cafes(Y):
    u, t, c = M3(), M3(), M3(); u.rings([[(0 + r * math.cos(PI / 4 * i + PI / 8), y, r * math.sin(PI / 4 * i + PI / 8)) for i in range(8)] for y, r in ((2.25, 1.9), (2.32, 1.9), (3.0, .06))]); t.lathe([(.35, 0), (.35, .08), (.03, .12), (.03, 2.9)], 8); t.lathe([(.42, .72), (.42, .75), (.02, .76)], 12, .75); t.lathe([(.2, 0), (.03, .05), (.03, .72)], 6, .75); t.lathe([(.42, .72), (.42, .75), (.02, .76)], 12, -.75); t.lathe([(.2, 0), (.03, .05), (.03, .72)], 6, -.75)
    for x in (-.75, .75):
        for a in (1.2, 4.3): X, Z = x + .68 * math.cos(a), .68 * math.sin(a); c.block(X - .2, X + .2, Z - .2, Z + .2, .43, .47); [c.box(X + e * .18, Z + g * .18, .03, .03, 0, .43) for e in (-1, 1) for g in (-1, 1)]; s = 1 if math.sin(a) > 0 else -1; c.block(X - .2, X + .2, *sorted((Z + s * .17, Z + s * .2)), .47, .85)
    at = [SITE.place(x, P, z, .2 * i) for i, (x, z) in enumerate(((-26, 33.4), (-21.6, 34.6), (-17, 34.4), (-13.6, 33.0), (49, -1), (49, 3.6), (38, -24)))]; Y.put("awning", "cafe umbrellas", u, at); Y.put("steel pale", "cafe tables", t, at); Y.put("rush", "cafe chairs", c, at)


def green(Y):
    """the strip of lawn round the choir behind its iron railing"""
    from aachen_choir import OUT
    A = [(23.8, -13.2), (30.4, -13.2), (38.5, -12.2), (44.6, -7.6), (46.0, 0), (44.6, 7.6), (38.5, 12.2), (30.4, 13.4), (24.4, 13.4)]; I = [(24.4, 7.6), (30.2, 7.6), (36, 7.0), (40.6, 3.6), (40.9, 0), (40.6, -3.6), (36, -7.0), (30.2, -7.6), (23.8, -7.6)]; Y.put("lawn", "lawn round the choir", slab(A + I, P - .02, P + .12)); k = M3(); fence(Y, [(24.4, 9.6), *A[::-1], (23.8, -9.8)][1:-1][::-1]); h = M3(); q = random.Random(6)
    for i in range(46):
        t = i / 45 * (len(I) - 1); j = min(int(t), len(I) - 2); e = t - j; x, z = I[j][0] + (I[j + 1][0] - I[j][0]) * e, I[j][1] + (I[j + 1][1] - I[j][1]) * e; d = math.hypot(x - 28, z) or 1; x += (x - 28) / d * 2.9 if x > 33 else 0; z += (z / abs(z) if abs(z) > .1 else 0) * (2.9 if x <= 33 else 1.6); ellipsoid(h, (x, P + .4, z), (.62, .5 + .2 * q.random(), .62), 7, 4, lambda p: (p[0] + q.uniform(-.09, .09), p[1] + q.uniform(-.07, .07), p[2] + q.uniform(-.09, .09)))
    Y.put("yew", "shrubs round the choir", h)


def foillan(Y):
    """Saint Foillan's behind the choir: its west front, hall and tower in simple masses with their windows"""
    f = _F(63, -22, -math.radians(-22)); W = Walls(Y); Q = [f.pt(*p) for p in ((-15, -8.5), (14, -8.5), (14, 8.5), (-15, 8.5))]; Q = cut(Q, 1, 0, X1 + 20); W.ring(Q, 0, 20, "house brick"); W.ring(offset(Q, -.8), 0, 20, "hidden", out=False); s = 1 if area(Q) > 0 else -1
    for i, (p, q) in enumerate(zip(Q, Q[1:] + Q[:1])):
        L = math.dist(p, q); d = ((q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s); k = max(1, round(L / 8))
        for j in range(k): t = (j + .5) / k; m = (p[0] + (q[0] - p[0]) * t - d[0] * .4, p[1] + (q[1] - p[1]) * t - d[1] * .4); W.op(m, d, 2.6, 5.0, 12.5, "point", reach=(.7, .7), role="sandstone", dress=[lambda Y, o: window(Y, o, 3, glass="glass chapel", headg="glass head", rich=False, far=True)])
    W.finish(); R = Buf(); a, b = f.pt(-15, 0), f.pt(14, 0); [R.poly([(Q[i][0], 20, Q[i][1]), (Q[j][0], 20, Q[j][1]), (*[(b if j in (1, 2) else a)[0]], 28, (b if j in (1, 2) else a)[1]), ((b if i in (1, 2) else a)[0], 28, (b if i in (1, 2) else a)[1])], ((Q[i][0] + Q[j][0]) / 2 - 63, 4, (Q[i][1] + Q[j][1]) / 2 + 22)) for i, j in ((0, 1), (2, 3))]; Y.put("slate", "Saint Foillan's roof", R); G = Buf(); [G.poly([(Q[i][0], 20, Q[i][1]), (Q[j][0], 20, Q[j][1]), (c[0], 28, c[1])], (c[0] - 63, 0, c[1] + 22)) for i, j, c in ((3, 0, a), (1, 2, b))]; Y.put("house brick", "Saint Foillan's gables", G)


def cloister(Y):
    """the cloister of about 1500 round its court: closed wings, eight traceried bays a side, an upper floor, steep roofs; the Paradise fountain of 1897"""
    x0, x1, z0, z1 = COURT; C_ = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]; O = [(x0 - 6, z0 - 6.5), (x1 + 2.4, z0 - 6.5), (x1 + 2.4, z1 + 7.0), (x0 - 6, z1 + 7.0)]; Y_ = P + 8.6; W = Walls(Y); W.ring(C_, 0, Y_, "chapel stone", out=False); W.ring(offset(C_, .7), 0, Y_, "hidden"); W.ring(O, 0, Y_, "house quarry")
    for (m, d) in ((((x0 + x1) / 2, z0 - .35), (0, 1)), (((x0 + x1) / 2, z1 + .35), (0, -1)), ((x0 - .35, (z0 + z1) / 2), (1, 0)), ((x1 + .35, (z0 + z1) / 2), (-1, 0))):
        for i in range(8):
            u = -12.8 + 3.657 * i; p = (m[0] + abs(d[1]) * u, m[1] + abs(d[0]) * u); W.op(p, d, 2.4, P + 1.1, P + 3.0, "point", reach=(.6, .6), role="sandstone", dress=[lambda Y, o: window(Y, o, 3, glass="glass chapel", headg="glass head", rich=False, far=True)]); [Y.share(r_, f"houses' window {nm}", 1.4, lambda m=m_: m, SITE.place(p[0] + d[0] * .35, P + 6.2, p[1] + d[1] * .35, facing(d))) for r_, m_, nm in zip(("house trim", "sash pane"), win(1.05, 1.4), ("frames", "panes"))]
            if i: q = (m[0] + abs(d[1]) * (u - 1.83) + d[0] * .33, m[1] + abs(d[0]) * (u - 1.83) + d[1] * .33); Y.share("sandstone", "cloister's buttresses", 0, lambda: buttress([(3.2, .5), (5.2, .25)], .42), SITE.place(q[0], P, q[1], facing(d)))
    W.finish(); R = Buf(); M_ = [(x0 - 3, z0 - 3.25), (x1 + 1.2, z0 - 3.25), (x1 + 1.2, z1 + 3.5), (x0 - 3, z1 + 3.5)]
    for A, e in ((C_, -.25), (O, .35)):
        A = offset(A, e)
        for i in range(4): j = (i + 1) % 4; n = ((A[i][0] + A[j][0]) / 2 - (M_[i][0] + M_[j][0]) / 2, 1, (A[i][1] + A[j][1]) / 2 - (M_[i][1] + M_[j][1]) / 2); R.poly([(A[i][0], Y_ - .05, A[i][1]), (A[j][0], Y_ - .05, A[j][1]), (M_[j][0], Y_ + 4.6, M_[j][1]), (M_[i][0], Y_ + 4.6, M_[i][1])], n)
    Y.put("slate", "cloister's roofs", R); c = Buf(); c.flat(C_, P + .02); Y.put("court paving", "cloister court's paving", c); b = M3(); b.lathe([(2.6, 0), (2.6, .2), (2.2, .22), (2.2, .8), (2.35, .9), (2.0, .9), (1.95, .4), (.5, .4), (.5, 2.2), (.35, 2.4), (.35, 3.6), (.55, 3.8), (.3, 4.2), (.12, 6.0), (.0, 6.2)], 8); [b.lathe([(.12, 2.2), (.1, 2.4), (.06, 3.3), (.12, 3.5), (.02, 4.4)], 6, .55 * math.cos(a), .55 * math.sin(a)) for a in (PI / 4 * i for i in range(8))]; Y.put("sandstone", "Paradise fountain", b, [SITE.place(-48.1, P + .02, -41.3)]); w = M3(); w.lathe([(1.98, .6), (1.98, .66), (.45, .66)], 14); Y.put("water", "Paradise fountain's water", w, [SITE.place(-48.1, P + .02, -41.3)])
