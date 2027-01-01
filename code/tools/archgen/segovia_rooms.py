"""SEGOVIA'S AQUEDUCT (segovia_aqueduct.py): what one goes into. The visitor centre of 1931 under its roof terrace; the roast house on the Azoguejo (a Castilian meson
after the well-known one that stands there: its outline is the map's, its front after photographs, the rooms arranged here); the settling house of San Gabriel."""
from collections import defaultdict
from segovia_site import *

DOORS, G_ = [], defaultdict(list)
def item(kind, fr, x, y, z, yaw=0, lib="furniture", solid=None, mats=(), **params): G_[(f"items/{lib}/{kind}", tuple(sorted(params.items())), solid, tuple(mats))].append(fr.place(x, y, z, yaw))
def at_edge(P, F, x, z, w, u, v):
    """an opening given by a point near its wall, as (edge, hole) of a turned outline"""
    p = F.pt(x, z); i = min(range(len(P)), key=lambda k: seg_dist(p, P[k], P[(k + 1) % len(P)])); return i, (along(P[i], P[(i + 1) % len(P)]).inv(*p)[0], w, u, v)
def gather(P, F, L):
    H = defaultdict(list)
    for t in L: i, h = at_edge(P, F, *t); H[i].append(h)
    return H
def glaze(Y, P, H, t, skip=()):
    """clear casements in the openings of an entered house"""
    for i, L in H.items():
        f = along(P[i], P[(i + 1) % len(P)])
        for c, w, u, v in L:
            if (i, c) in skip: continue
            n = max(2, round(w / .45)); k = max(2, round((v - u) / .5)); h = v - u
            def frame(w=w, h=h, n=n, k=k):
                m = M3(); s = .06
                for a in (-w / 2, w / 2 - s): m.block(a, a + s, -.035, .035, 0, h)
                for b in (0, h - s): m.block(-w / 2 + s, w / 2 - s, -.035, .035, b, b + s)
                for j in range(1, n): x = -w / 2 + w * j / n; m.block(x - .012, x + .012, -.015, .015, s, h - s)
                for j in range(1, k): m.block(-w / 2 + s, w / 2 - s, -.013, .013, h * j / k - .012, h * j / k + .012)
                return m
            Y.share("oak", "glazing", (r4(w), r4(h)), frame, f.place(c, u, -t / 2)); Y.share("clear glass", "clear panes", (r4(w), r4(h)), lambda w=w, h=h: M3().block(-w / 2 + .05, w / 2 - .05, -.004, .004, .05, h - .05), f.place(c, u, -t / 2))


def lining(Y, role, F, name, a, b, y, h, gaps=(), d=.03, cap=True):
    """a dado along an inner wall from a to b (its face to the right of a -> b), left open at the gaps (middle, width along it)"""
    f = Frame(*F.pt(*a), along(F.pt(*a), F.pt(*b)).yaw); L = math.dist(a, b); x = 0
    for c, w in sorted(gaps) + [(L + 1, 2)]:
        e = min(L, c - w / 2)
        if e - x > .08: pool(Y, role, name, M3().block(x, e, -.01, d, y, y + h), f); pool(Y, "oak", "dado rails", M3().block(x, e, -.01, d + .025, y + h, y + h + .05), f) if cap else None
        x = c + w / 2


def picture(Y, fr, x, y, z, yaw, w, h, role="picture 1"):
    at = fr.place(x, y, z, yaw); Y.share("oak", "picture frames", (w, h), lambda: M3().rings([[(sx * (w / 2 + a), sy * (h / 2 + a), d) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, d in ((.07, 0), (.07, .035), (0, .02))]), at)
    def leaf(): m = M3(); m.V = [(-w / 2, -h / 2, .026), (w / 2, -h / 2, .026), (w / 2, h / 2, .026), (-w / 2, h / 2, .026)]; m.F = [(0, 1, 2), (0, 2, 3)]; return m
    Y.share(role, f"{role} sheets", (w, h), leaf, at)


def door(fr, x, y, z, yaw, w, h, look): DOORS.append((fr.place(x, y, z, yaw), w, h - .06, look))


def balustrade(Y, pts, y):
    for a, b in zip(pts, pts[1:]):
        f = along(a, b); L = math.dist(a, b); n = max(1, round(L / 2.6)); pool(Y, "granite trim", "terrace rails", M3().block(0, L, -.13, .13, y + .84, y + 1.0).block(0, L, -.12, .12, y, y + .14), f)
        for i in range(n + 1): Y.share("granite trim", "terrace posts", 1, lambda: M3().box(0, 0, .38, .38, 0, 1.12).lathe([(.1, 1.12), (.09, 1.17), (.17, 1.3), (.16, 1.42), (0, 1.5)], 8), f.place(min(max(L * i / n, .0), L), y, 0))
        for i in range(n):
            for j in range(8): Y.share("granite low", "terrace balusters", 1, lambda: M3().rings([[(r * math.cos(PI / 2 * i), y_, r * math.sin(PI / 2 * i)) for i in range(4)] for r, y_ in ((.05, 0), (.085, .2), (.045, .55), (.06, .7))], caps=False), f.place(L * (i + (j + .9) / 8.8) / n, y + .14, 0))


# ---- its shop -------------------------------------------------------------------------------------------------------
def shop(Y, f):
    """books and souvenirs of the city along the walls, postcards on turning racks, a till on the desk, a model of the aqueduct on its hill, seats"""
    q = random.Random(6)
    def case():
        m = M3().block(-.95, .95, 0, .03, 0, 1.95).block(-.98, .98, 0, .36, 1.95, 2.0).block(-.95, .95, .03, .34, 0, .12)
        for x in (-.95, -.02, .91): m.block(x, x + .04, .03, .34, .12, 1.95)
        for k in range(1, 4): m.block(-.91, .91, .03, .32, .12 + .46 * k, .15 + .46 * k)
        return m
    C = [Frame(*V.pt(.5, z), V.yaw + PI / 2) for z in (4.75, 7.3, 9.85)]
    def book(m, x0, x1, z0, z1, y0, y1): o = len(m.V); m.V += [(x, y, z) for y in (y0, y1) for x, z in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))]; m.F += [tuple(o + i for i in t) for t in ((0, 1, 5), (0, 5, 4), (4, 5, 6), (4, 6, 7), (1, 2, 6), (1, 6, 5), (3, 0, 4), (3, 4, 7))]
    rows = [M3() for _ in range(4)]      # (one case's books, in four colours; the other bays hold jugs, plates and little aqueducts)
    for k in range(4):
        for b, x0 in enumerate((-.88, .05)):
            if (k + b) % 3 == 2: continue
            x = x0
            while x < x0 + (.8 if k else .72): w, h = q.uniform(.03, .065), q.uniform(.24, .37); book(rows[q.randrange(4)], x, x + w, .08, .08 + q.uniform(.17, .21), .15 + .46 * k - (.03 if k == 0 else 0), .15 + .46 * k + h); x += w + .004
    for c in C:
        Y.share("oak", "shop bookcases", 1, case, c.place(0, f, 0))
        for i, m in enumerate(rows): Y.share(f"book {i}", f"rows of books {i}", 1, lambda m=m: m, c.place(0, f, 0))
        for k, x0 in ((1, .05), (2, -.88)):
            y = f + .15 + .46 * k
            for j in range(3): Y.share(("clay", "ware")[k % 2], f"souvenir {('jugs', 'cups')[k % 2]}", 1, lambda k=k: M3().lathe([(.05, 0), (.075, .08), (.035, .17), (.05, .21)] if k % 2 == 0 else [(.04, 0), (.05, .12), (.04, .12)], 7), c.place(x0 + .14 + .28 * j, y, .2))
    # postcards
    def stand():
        m = M3().lathe([(.26, 0), (.24, .04), (.03, .06), (.025, 1.78), (.05, 1.8), (0, 1.84)], 8)
        for a in range(4): t = PI / 2 * a; g_ = lambda u, d: (u * math.cos(t) + d * math.sin(t), -u * math.sin(t) + d * math.cos(t)); [m.beam((g_(-.2, .17)[0], y, g_(-.2, .17)[1]), (g_(.2, .17)[0], y, g_(.2, .17)[1]), .03, .02) for y in (.62, .88, 1.14, 1.4)]
        return m
    for n, (x, z) in enumerate(((8.3, 5.3), (3.9, 5.2), (7.9, 11.6))):
        c = Frame(*V.pt(x, z), V.yaw + .4 + n); Y.share("steel", "postcard racks", 1, stand, c.place(0, f, 0))
        for a in range(4):
            for k in range(4):
                for j in range(3):
                    d = Frame(*c.pt(0, 0), c.yaw + PI / 2 * a); r = ("picture 1", "picture 2", "picture 3", "panel elevation")[(a + k * 2 + j + n) % 4]
                    def leaf(): m = M3(); m.V = [(-.058, 0, 0), (.058, 0, 0), (.058, .17, -.03), (-.058, .17, -.03)]; m.F = [(0, 1, 2), (0, 2, 3)]; return m
                    Y.share(r, f"postcards {r}", 1, leaf, d.place(-.13 + .13 * j, f + .635 + .26 * k, .19))
    # the till, and what lies beside it
    t = Frame(*V.pt(5.9, 9.45), V.yaw + .5); Y.put("ink", "till", M3().block(-.2, .2, -.2, .2, 0, .1).block(-.05, .05, .02, .08, .1, .22), [t.place(0, f + 1.0, 0)])
    m = M3().rings([[(sx * .19, .2 + sy * .13, .03 + d + .06 * -sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k, d in ((0, 0), (1, .03))]); Y.put("ink", "till", m, [t.place(0, f + 1.05, 0)]); Y.put("lantern", "till screen", M3().tris([(-.16, .11, .115), (.16, .11, .115), (.16, .31, .025), (-.16, .31, .025), (0, .2, .04)], [(0, 1, 2), (0, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)]), [t.place(0, f + 1.05, .012)])
    Y.put("ware", "leaflets", M3().block(-.34, -.13, -.15, .15, 0, .05).block(-.6, -.39, -.15, .15, 0, .07).block(.36, .57, -.15, .15, 0, .04), [t.place(0, f + 1.0, 0)])
    # the whole line in small: the two tiers over a hollow, on a table under a rail
    x0, L = 9.2, 3.2; m = Solid(); m.add(0, L, -.04, .04, 0, .5)
    for i in range(16):
        c = .1 + .2 * i; depth = .02 + .0036 * (i - 7.5) ** 2; m.cut(c - .068, c + .068, -1, 1, depth, .24); m.cut(c - .045, c + .045, -1, 1, .24, .268); m.cut(c - .068, c + .068, -1, 1, .3, .43); m.cut(c - .045, c + .045, -1, 1, .43, .455)
    H = [.02 + .0036 * (i - 7.5) ** 2 for i in range(17)]; Y.put("granite 3", "small model of the whole aqueduct", m, [V.place(x0, f + .88, 10.1)]); Y.put("hedge", "hill of the small model", M3().strip([(L * i / 16, H[i] + .012) for i in range(17)], [(L * i / 16, -.02) for i in range(17)], -.42, .42), [V.place(x0, f + .88, 10.1)])
    Y.put("oak panel", "small model's table", M3().block(x0 - .05, x0 + L + .05, 9.6, 10.6, f, f + .8), [V.place()]); Y.put("oak", "small model's table top", M3().block(x0 - .15, x0 + L + .15, 9.5, 10.7, f + .8, f + .88), [V.place()])
    # seats by the windows
    for x, yaw in ((11.1, .35), (12.9, -.35)): item("armchair", V, x, f, 4.35, yaw, lib="modern/furniture")
    item("coffee-table", V, 12.0, f, 5.4, 0, lib="modern/furniture")


# ---- the visitor centre ---------------------------------------------------------------------------------------------
def visitor(Y, G):
    F, H = 2.15, 6.95; O = turned(VISITOR); R = turned([V.pt(*p) for p in ((.02, 3), (27.1, 3), (24.38, 12.98), (.02, 12.98))])
    HO = gather(R, V, [(6.2, 3, 1.8, F, 4.75), (19.2, 3, 1.8, F, 4.75), *[(x, 3, 2.3, F + .5, 4.9) for x in (2.6, 9.7, 12.6 + .9, 16.2, 22.2, 25.1)]])
    walls(Y, "granite wall", "visitor centre walls", R, .35, 1.6, H, HO); walls(Y, "lime plaster", "visitor centre lining", R, .06, F - .1, H, HO, inset=.35)
    door(V, 6.2, F, 3, PI, 1.8, 2.6, "glass"); door(V, 19.2, F, 3, PI, 1.8, 2.6, "glass"); i = [k for k in HO if len(HO[k]) > 3][0]; glaze(Y, R, {i: [h for h in HO[i] if h[1] > 2]}, .3)
    Y.put("granite flags", "visitor centre floor", flat(grown(O, -.03), 1.6, F), None, walked=True); Y.put("terracotta", "visitor centre tiled floor", flat(grown(R, -.41), F - .02, F + .012), None, walked=True)
    Y.put("granite flags", "roof terrace", flat(O, H, UP), None, "the terrace over the visitor centre, level with Santa Columba", walked=True); Y.put("granite trim", "terrace cornice", band_(O, H + .12, .3, .16, .04))
    Y.put("granite wall", "portico lintel", M3().block(0, 27.9, .02, .6, 6.2, H).block(0, .6, .6, 3, 6.2, H).block(26.9, 27.5, .6, 3, 6.2, H), [V.place()])
    for k in range(9):
        x = .32 + 3.36 * k; x -= .25 if k == 8 else 0
        for i, (y0, y1, w) in enumerate(((F, F + .5, .66), (F + .5, 5.85, .54), (5.85, 6.2, .7))): Y.block(f"granite {1 + (k + i) % 3}", "portico posts", V, x - w / 2, x + w / 2, .3 - w / 2 + .02, .3 + w / 2 + .02, y0, y1)
    # the portal's raised block with the date over it, and the arms of the front
    Y.put("granite wall", "date block", M3().block(16.6, 21.8, -.14, .5, UP, UP + 1.9).block(16.3, 22.1, -.3, .66, UP + 1.9, UP + 2.15), [V.place()]); Y.put("ink", "date", lettering("MCMXXXI", .5), [V.place(19.2, UP + .75, -.15, PI)])
    Y.put("ink", "centre's name", lettering("CENTRO DE RECEPCION DE VISITANTES", .2), [V.place(12, 6.45, .01, PI)])
    A = lambda z: [V.pt(.2, .2)]; balustrade(Y, [V.pt(16.3, .2), V.pt(.2, .2), V.pt(.2, 20.8)], UP); balustrade(Y, [V.pt(24.5, 12.9), V.pt(27.7, .2), V.pt(22.1, .2)], UP); balustrade(Y, [V.pt(22, 27.9), V.pt(22, 13.0), V.pt(24.5, 12.95)], UP)
    # inside: the partition, beams, shop and exhibition
    S = Solid(); S.add(13.9, 14.1, 3.41, 12.56, F - .1, H); S.cut(13, 15, 6.9, 9.1, 0, F + 2.6); Y.put("lime plaster", "partition", S, [V.place()])
    for k in range(9): x = 1.6 + 2.72 * k; Y.block("oak", "ceiling beams", V, x - .11, x + .11, 3.42, 12.55, H - .3, H)
    f = F + .012; lining(Y, "oak panel", V, "dado", (.44, 12.55), (.44, 3.42), f, 1.1); lining(Y, "oak panel", V, "dado", (13.88, 12.55), (.44, 12.55), f, 1.1); lining(Y, "oak panel", V, "dado", (24.05, 12.55), (14.12, 12.55), f, 1.1)
    lining(Y, "oak panel", V, "dado", (14.12, 12.55), (14.12, 3.42), f, 1.1, [(4.55, 2.3)]); lining(Y, "oak panel", V, "dado", (13.88, 3.42), (13.88, 12.55), f, 1.1, [(4.58, 2.3)])
    for a, b in (((.44, 12.55), (.44, 3.42)), ((13.88, 12.55), (.44, 12.55)), ((24.05, 12.55), (14.12, 12.55)), ((14.12, 12.55), (14.12, 3.42)), ((13.88, 3.42), (13.88, 12.55)), ((.44, 3.42), (13.88, 3.42)), ((14.12, 3.42), (26.4, 3.42)), ((26.55, 3.45), (24.08, 12.5))): lining(Y, "frieze", V, "sgraffito frieze", a, b, 5.82, .8, d=.02, cap=False)
    lining(Y, "oak panel", V, "dado", (26.55, 3.45), (24.08, 12.5), f, 1.1); FE = Frame(*V.pt(25.315, 7.975), along(V.pt(26.55, 3.45), V.pt(24.08, 12.5)).yaw); [picture(Y, FE, x, 4.5, .0, 0, 2.2, 1.65, f"panel {r}") for x, r in ((-2.6, "stonework"), (2.4, "map"))]
    Y.put("oak panel", "reception desk", M3().block(4.2, 7.2, 9.2, 9.8, f, f + .95).block(4.2, 4.8, 9.8, 11.4, f, f + .95), [V.place()]); Y.put("oak", "reception desk top", M3().block(4.1, 7.3, 9.05, 9.9, f + .95, f + 1.0).block(4.1, 4.9, 9.9, 11.5, f + .95, f + 1.0), [V.place()])
    for x in (1.9, 9.6, 11.3, 13.0): item("shop-shelves", V, x, f, 12.15, PI, lib="modern/furniture")
    for x in (5.4, 7.2): item("desk", V, x, f, 11.7, 0, lib="modern/furniture") if x < 6 else None; item("dining-chair", V, x, f, 10.5, 0, lib="modern/furniture")
    shop(Y, f)
    for i, (x, z) in enumerate(((3.3, 7.2), (9.6, 7.4))):
        Y.share("oak", "book tables", 1, lambda: M3().block(-.8, .8, -.45, .45, .74, .8).block(-.7, -.6, -.35, .35, 0, .74).block(.6, .7, -.35, .35, 0, .74), V.place(x, f, z, PI / 2 * (i > 0)))
        for j in range(8): Y.share(f"book {j % 4}", f"books {j % 4}", j, lambda j=j: M3().block(-.11, .11, -.15, .15, 0, .05 + .04 * (j % 3)), Frame(*V.pt(x, z), V.yaw + PI / 2 * (i > 0)).place(-.55 + .36 * (j % 4), f + .8, -.2 + .4 * (j // 4), .1 * (j % 3 - 1)))
    for i, (x, z, yaw, w, h, y, r) in enumerate(((6.4, 12.565, PI, 4.6, 1.5, 5.0, "elevation"), (.435, 9.6, PI / 2, 2.0, 1.3, 5.02, "map"), (.435, 5.4, PI / 2, 2.0, 1.3, 5.02, "stonework"), (17.6, 12.565, PI, 5.0, 1.65, 4.5, "elevation"), (22.0, 12.565, PI, 2.2, 1.65, 4.5, "map"), (14.105, 11.0, PI / 2, 2.2, 1.65, 4.5, "stonework"), (14.105, 4.95, PI / 2, 2.2, 1.65, 4.5, "map"), (13.895, 11.0, -PI / 2, 2.2, 1.5, 4.6, "map"), (13.895, 5.0, -PI / 2, 2.2, 1.5, 4.6, "elevation"))): picture(Y, V, x, y, z, yaw, w, h, f"panel {r}")
    # the model of the double arches on a table, the crane's tongs with their stone, letters in a case
    m = Solid(); m.add(0, 3.3, -.07, .07, 0, .98)
    for i in range(11):
        c = .15 + .3 * i
        for hw, top in ((.105, .52), (.09, .56), (.06, .595)): m.cut(c - hw, c + hw, -.2, .2, 0 if i % 11 else 0, top)
        for hw, top in ((.115, .83), (.095, .865), (.06, .895)): m.cut(c - hw, c + hw, -.2, .2, .64, top)
    Y.put("granite 2", "model of the aqueduct", m, [V.place(17.2, f + .86, 8.3)]); Y.put("oak panel", "model table", M3().block(16.9, 20.8, 7.7, 8.9, f, f + .8), [V.place()]); Y.put("oak", "model table top", M3().block(16.8, 20.9, 7.6, 9.0, f + .8, f + .86), [V.place()])
    C = Frame(*V.pt(23.0, 8.2), V.yaw); m = M3(); [m.beam((1.1 * math.cos(a), f, 1.1 * math.sin(a)), (.06 * math.cos(a), f + 3.3, .06 * math.sin(a)), .11, .11) for a in (.5, 2.6, 4.7)]; Y.put("oak", "lifting tripod", m, [C.place()])
    m = M3(); m.beam((0, f + 3.25, 0), (0, f + 1.75, 0), .03, .03); [(m.beam((0, f + 1.75, 0), (s * .42, f + 1.35, 0), .03, .05), m.beam((s * .42, f + 1.35, 0), (s * .36, f + .92, 0), .03, .05)) for s in (-1, 1)]; Y.put("iron", "lifting tongs", m, [C.place()]); st = Stones(9, holes=1); st.course(.8, .62, 0, .5, 2); st.put(Y, "block in the tongs", [C.place(0, f + .5, 0)])
    Y.put("granite trim", "sill under the block", M3().block(-.45, .45, -.35, .35, f, f + .5), [C.place()])
    for x in (16.4, 19.2): Y.put("oak panel", "show cases", M3().block(x - .8, x + .8, 10.9, 11.6, f, f + .85), [V.place()]); Y.put("clear glass", "show case glass", M3().block(x - .78, x + .78, 10.92, 11.58, f + .86, f + 1.25), [V.place()]); Y.put("bronze", "bronze letters", lettering("TRAIANI" if x < 17 else "SEGOVIENSI", .13), [V.place(x, f + .87, 11.2, PI)])
    for x, z in ((4, 6), (8, 6), (11.5, 8), (17, 6), (20.5, 6), (20, 10)): Y.share("iron", "hanging lamps", 1, lambda: M3().beam((0, 0, 0), (0, -1.2, 0), .02, .02).lathe([(.05, -1.2), (.24, -1.45), (.25, -1.5)], 10), V.place(x, H, z)); Y.share("lantern", "lamp glasses", 1, lambda: M3().lathe([(0, -1.56), (.1, -1.51), (.1, -1.46)], 8), V.place(x, H, z))
    item("bench", V, 16.4, f, 5.2, 0, lib="modern/street"); item("bench", V, 21.6, f, 5.2, 0, lib="modern/street"); Y.interior("visitor centre", R, .4, F, H)


# ---- the roast house ------------------------------------------------------------------------------------------------
def meson(Y, G):
    F, U, TOP1, TOP2 = 2.15, 5.45, 8.75, 11.55; A = turned(MESON); B = turned([M.pt(*p) for p in ((.12, 1.35), (12.0, 1.35), (13.28, 6.5), (15.18, 13.18), (4.2, 13.78), (.57, 6.6))]); T3 = turned([M.pt(*p) for p in ((0, 0), (5.3, 0), (5.3, 6.6), (.55, 6.6))])
    H0 = gather(B, M, [(1.75, 1.35, 1.3, F, F + 2.35), (8.5, 1.35, 1.3, F, F + 2.35), (4.0, 1.35, 1.6, F + .55, F + 2.35), (6.7, 1.35, 1.2, F + .8, F + 2.3), (10.4, 1.35, 1.2, F + .8, F + 2.3), (12.55, 3.6, 1.1, F + 1.0, F + 2.3), (13.9, 8.6, 1.3, F + 1.0, F + 2.3)])
    H1 = gather(A, M, [(2.65, 0, 1.3, U + .75, U + 2.4), (7.2, 0, 1.1, U + .1, U + 2.3), (9.9, 0, 1.1, U + .1, U + 2.3), (12.5, 3.2, 1.3, U + .85, U + 2.3), (13.8, 8.2, 1.3, U + .85, U + 2.3), (14.6, 11.2, 1.3, U + .85, U + 2.3)])
    walls(Y, "lime plaster out", "roast house ground floor", B, .32, 1.6, U - .3, H0); walls(Y, "lime plaster", "roast house lining", B, .06, F - .1, U - .3, H0, inset=.32)
    walls(Y, "brick", "roast house upper floor", A, .3, U - .3, TOP1, H1); walls(Y, "lime plaster", "roast house upper lining", A, .06, U - .02, TOP1 - .3, H1, inset=.3)
    Y.put("lime plaster", "closed attic", flat(grown(T3, -1.0), TOP1 - .02, TOP2 - .4)); HT = gather(T3, M, [(2.65, 0, 1.2, TOP1 + .55, TOP1 + 2.15)]); walls(Y, "brick", "roast house top floor", T3, .25, TOP1, TOP2, HT); glaze(Y, T3, HT, .25)
    glaze(Y, B, {i: [h for h in L if h[3] - h[2] < 2.2] for i, L in H0.items()}, .32); glaze(Y, A, H1, .3)
    door(M, 1.75, F, 1.35, PI, 1.3, 2.35, "boards"); door(M, 8.5, F, 1.35, PI, 1.3, 2.35, "boards")
    Y.put("granite flags", "roast house portico floor", flat(grown(A, -.02), 1.6, F), None, walked=True); Y.put("terracotta", "roast house floor", flat(grown(B, -.38), F - .02, F + .012), None, walked=True)
    for q in (((.02, .02), (11.68, .02), (12.84, 4.75), (.4, 4.75)), ((.4, 4.75), (5.1, 4.75), (5.1, 6), (.5, 6)), ((9.6, 4.75), (12.84, 4.75), (13.15, 6), (9.6, 6)), ((.5, 6), (13.15, 6), (13.28, 6.5), (15.16, 13.17), (4.21, 13.76), (.56, 6.6))): P = [M.pt(*p) for p in q]; Y.put("floor boards", "roast house first floor", flat(P, U - .3, U), None, walked=True)
    Y.put("lime plaster", "roast house ceiling", flat(grown(A, -.02), TOP1 - .3, TOP1 - .02)); E1 = turned([M.pt(*p) for p in ((5.32, 0), (11.7, 0), (13.3, 6.5), (5.32, 6.6))]); E2 = turned([M.pt(*p) for p in ((.55, 6.62), (13.3, 6.5), (15.2, 13.2), (4.2, 13.8))])
    for P, y in ((E1, TOP1), (E2, TOP1), (T3, TOP2)): r, l = hip(P, y, .4, .6); Y.put("roof tiles", "house roofs", r); Y.put("ridge tiles", "house ridges", l)
    Y.put("chimney", "oven chimney", M3().block(12.4, 13.3, 11.3, 12.2, TOP1, TOP1 + 3.4).block(12.3, 13.4, 11.2, 12.3, TOP1 + 3.4, TOP1 + 3.55), [M.place()])
    # the front: granite posts, the white panel over two arches, timbering, gabled windows, balconies
    for k, u in enumerate((.3, 2.65, 5.1, 7.35, 9.6, 11.4)):
        for i, (y0, y1, w) in enumerate(((F, F + .3, .5), (F + .3, 4.75, .36), (4.75, U - .3, .52))): Y.block(f"granite {1 + (k + i) % 3}", "roast house posts", M, u - w / 2, u + w / 2, .3 - w / 2, .3 + w / 2, y0, y1)
    n = 10; bot = [(.0, 3.7)]
    for c in (1.47, 3.88): bot += [(c + 1.02 * -math.cos(PI * i / n), 3.75 + 1.02 * math.sin(PI * i / n)) for i in range(n + 1)]
    bot += [(5.3, 3.7)]; bot[0] = (0, 3.75); bot[-1] = (5.3, 3.75); Y.put("white wash", "white panel over the arches", M3().strip([(x, U - .3) for x, _ in bot], bot, -.06, .1), [M.place()]); Y.put("red letters", "sign of the roast house", lettering("HORNO DE ASAR", .3), [M.place(2.65, 4.8, -.07, PI)])
    tb = M3(); d0, d1 = -.05, .0; tim = lambda *b: tb.block(*b[:2], d0, d1, *b[2:]); bar = lambda a, b, w=.14: tb.beam((a[0], a[1], -.02), (b[0], b[1], -.02), .06, w)
    for y in (U - .3, U + 2.62): tim(0, 11.7, y, y + .2)
    for y in (TOP1 - .1, TOP2 - .3): tim(0, 5.3, y, y + .2)
    for u in (.0, 1.55, 3.6, 5.2, 6.3, 7.98, 9.0, 10.68, 11.54): tim(u, u + .16, U - .1, U + 2.62)
    for u in (.0, 1.6, 3.55, 5.14): tim(u, u + .16, TOP1 + .1, TOP2 - .3)
    for a, b in (((.16, U + .9), (1.55, U + 1.9)), ((5.14, U + .9), (3.76, U + 1.9)), ((.16, TOP1 + .5), (1.6, TOP1 + 1.7)), ((5.14, TOP1 + .5), (3.71, TOP1 + 1.7)), ((5.36, U + .4), (6.3, U + 1.6)), ((11.54, U + .4), (10.84, U + 1.6))): bar(a, b)
    Y.put("dark oak", "timbering", tb, [M.place()])
    for y, w, h, t in ((U + .75, 1.3, 1.65, "COMIDAS"), (TOP1 + .55, 1.2, 1.6, "MESON")):
        m = M3().block(2.65 - w / 2 - .32, 2.65 - w / 2, -.09, 0, y - .1, y + h + .35).block(2.65 + w / 2, 2.65 + w / 2 + .32, -.09, 0, y - .1, y + h + .35).block(2.65 - w / 2, 2.65 + w / 2, -.09, 0, y + h, y + h + .35); Y.put("white wash", "white window surrounds", m, [M.place()])
        m = M3(); [m.beam((2.65, y + h + .86, -.25), (2.65 + s * 1.35, y + h + .3, -.25), .6, .08) for s in (-1, 1)]; Y.put("dark oak", "little gables over the windows", m, [M.place()]); Y.put("white wash", "little gable fields", M3().plate([(-.95, 0), (.95, 0), (0, .42)], -.1, -.01, x=2.65, y=y + h + .35), [M.place()]); Y.put("ink", "small signs", lettering(t, .17), [M.place(2.65, y + h + .1, -.1, PI)])
    f = Frame(*M.pt(0, 0), M.yaw + PI)
    for u, w, y in ((2.65, 5.0, U - .05), (8.6, 5.9, U - .05)): balcony(Y, f, -u, y, w, .75); Y.put("dark oak", "bracket heads", M3().rings([[(0, 0, 0), (0, 0, -.01)]]) if 0 else brackets(u, w, y), [M.place()])
    for u, t in ((2.65, "ASADOR DE COCHINILLO"), (8.6, "MESON DEL ACUEDUCTO")): Y.put("parchment", "boards on the balconies", M3().block(u - 1.9, u + 1.9, -.765, -.69, U + .035, U + .72), [M.place()]); Y.put("red letters", "board letters", lettering(t, .22), [M.place(u, U + .31, -.768, PI)])
    # inside
    f0, f1 = F + .012, U; S = Solid(); S.add(.95, 12.83, 6.15, 6.3, F - .1, U - .3); S.cut(3.05, 4.15, 6, 6.5, 0, F + 2.2); S.cut(11.1, 12.1, 6, 6.5, 0, F + 2.2); Y.put("lime plaster", "roast house partitions", S, [M.place()])
    S = Solid(); S.add(8.3, 8.45, 6.3, 13.12, F - .1, U - .3); S.cut(8, 9, 9.9, 11.1, 0, F + 2.2); Y.put("lime plaster", "roast house partitions", S, [M.place()])
    S = Solid(); S.add(.9, 12.83, 6.15, 6.3, U - .02, TOP1 - .3); S.cut(2.6, 3.8, 6, 6.5, 0, U + 2.2); S.cut(10.6, 11.7, 6, 6.5, 0, U + 2.2); Y.put("lime plaster", "roast house partitions", S, [M.place()])
    steps(Y, "oak", "roast house stair", M, 10.7, 5.46, PI, 1.28, F + .012, 20, (U - F - .012) / 20, .28, soffit=.2)
    m = M3(); [m.block(u, u + .05, 4.75, 4.8, U, U + .92) for u in (5.1 + .2 * i for i in range(23))]; m.block(5.05, 9.7, 4.72, 4.83, U + .92, U + 1.0); [m.block(9.6, 9.65, v, v + .05, U, U + .92) for v in (4.95, 5.2, 5.4, 5.6, 5.8)]; m.block(9.57, 9.68, 4.83, 6.15, U + .92, U + 1.0); Y.put("oak", "stairwell rail", m, [M.place()])
    m = M3(); m.beam((10.6, F + 1.0, 4.86), (6.4, F + 4.2 * .5877 + 1.0, 4.86), .06, .07); [m.block(10.6 - .56 * i - .02, 10.6 - .56 * i + .02, 4.84, 4.88, F + .05 + .3291 * i, F + 1.0 + .3291 * i) for i in range(8)]; Y.put("oak", "stair rail", m, [M.place()])
    for k in range(13):
        v = 1.9 + .92 * k; u0 = (.12 + (v - 1.35) * .0857 if v < 6.6 else .57 + (v - 6.6) * .5056) + .06; u1 = (12.0 + (v - 1.35) * .2485 if v < 6.5 else 13.28 + (v - 6.5) * .2844) - .06
        for y, a, b in ((U - .3, u0, u1), (TOP1 - .3, u0, u1)):
            if y < U and 4.7 < v < 6.4: continue
            pool(Y, "dark oak", "ceiling joists", M3().block(a, b, v - .07, v + .07, y - .17, y), M)
    def dado(role, y, h, front, holes_): [lining(Y, role, M, f"{role} dado", a, b, y, h, g_) for a, b, g_ in holes_]
    for y, lo in ((f0, 1.75), (f1, .38)):
        e = .985 if y == f0 else .8; far = 12.9 if y == f0 else 12.9; dp = (3.6 if y == f0 else 3.2, 11.6 if y == f0 else 11.15)
        lining(Y, "tile dado", M, "tiled dado", (far - .15, 6.13), (e, 6.13), y, 1.15, [(far - .15 - c, 1.3) for c in dp] + ([(4.9, 5.8)] if y == f0 else [])); lining(Y, "tile dado", M, "tiled dado", (e, 6.32), (8.28 if y == f0 else far - .05, 6.32), y, 1.15, [(c - e, 1.3) for c in dp if c < 8.28 or y != f0])
        lining(Y, "tile dado", M, "tiled dado", (.965 if y == f0 else .885, 6.1), (.575 if y == f0 else .405, lo + .05), y, 1.15); lining(Y, "tile dado", M, "tiled dado", (4.62, 13.36 if y == f0 else 13.4), (1.02 if y == f0 else .98, 6.6), y, 1.15)
    lining(Y, "tile dado", M, "tiled dado", (8.28, 6.32), (8.28, 13.1), f0, 1.15, [(4.18, 1.4)]); lining(Y, "tile dado", M, "tiled dado", (14.6, 12.84), (4.65, 13.38), f1, 1.15); lining(Y, "white tiles", M, "kitchen tiles", (8.47, 13.1), (8.47, 6.32), f0, 1.8, [(2.6, 1.4)]); lining(Y, "white tiles", M, "kitchen tiles", (14.5, 12.8), (8.5, 13.12), f0, 1.8)
    def table(x, y, z, k):
        fr = Frame(*M.pt(x, z), M.yaw + .06 * (k % 3 - 1)); at = fr.place(0, y, 0); item("plain-table", fr, 0, y, 0, solid=None)
        Y.share("cloth " + ("white", "wine")[k % 2], f"table cloths {k % 2}", 1, lambda: M3().box(0, 0, 1.9, 1.04, .46, .797, .965), at); Y.share("cloth white", "over cloths", 1, lambda: M3().rings([[(r * math.cos(PI / 2 * i), yy, r * .52 * math.sin(PI / 2 * i)) for i in range(4)] for r, yy in ((.86, .796), (.85, .802))]), at)
        Y.share("ware", "plates", 1, lambda: [m := M3(), *[m.lathe([(.08, .802), (.13, .822)], 8, x=a, z=b) for a, b in ((-.44, -.29), (.44, -.29), (-.44, .29), (.44, .29))]][0], at); Y.share("glassware", "glasses", 1, lambda: [m := M3(), *[m.lathe([(.03, .8), (.009, .85), (.036, .95)], 6, x=a, z=b) for a, b in ((-.22, .3), (.66, -.27), (.22, .3), (-.66, -.27))]][0], at)
        Y.share("clay", "wine jugs", 1, lambda: M3().lathe([(.05, .8), (.075, .87), (.035, .97), (.045, 1.02)], 8, x=.4, z=.02), at)
        if k % 3 == 0: Y.share("clay", "roasting dishes", 1, dish, fr.place(-.05, y + .803, 0, .5)); Y.share("roast", "roast suckling pigs", 1, pig, fr.place(-.05, y + .828, 0, .5))
        for a, b, w in ((-.44, -.74, 0), (.44, -.74, 0), (-.44, .74, PI), (.44, .74, PI)): item("plain-chair", fr, a, y, b, w)
    for k, (x, z) in enumerate(((3.9, 3.05), (6.7, 3.0), (6.65, 7.95), (3.95, 9.6), (6.3, 12.25))): table(x, f0, z, k)
    for k, (x, z) in enumerate(((2.0, 2.0), (4.7, 2.0), (7.3, 2.1), (10.0, 2.1), (3.2, 8.4), (6.1, 8.2), (9.0, 8.2), (12.0, 8.4), (5.6, 11.2), (8.5, 11.2), (11.5, 11.1))): table(x, f1, z, k + 1)
    Y.put("oak panel", "bar counter", M3().block(10.0, 10.6, 1.8, 3.7, f0, f0 + 1.02), [M.place()]); Y.put("granite trim", "bar counter top", M3().block(9.9, 10.7, 1.75, 3.8, f0 + 1.02, f0 + 1.08), [M.place()]); Y.put("clay", "jugs on the bar", M3().lathe([(.07, 0), (.1, .1), (.05, .24), (.06, .3)], 9, x=10.2, z=2.1).lathe([(.07, 0), (.1, .1), (.05, .24), (.06, .3)], 9, x=10.4, z=2.5).lathe([(.16, 0), (.2, .03), (.19, .04)], 12, x=10.3, z=3.3), [M.place(0, f0 + 1.08, 0)])
    for i in range(3): item("cask", M, .98 + .02 * i, f0, 3.0 + .78 * i, PI / 2)
    item("dresser", M, 2.0, f0, 6.65 - .75 + .0, PI) if 0 else item("settle", M, 1.6 + .55, f0, 5.8, PI); shelf(Y, 12.05, f0, 4.85)
    pics = [(2.2, 6.145, PI, 4.5), (1.9, 6.305, 0, 4.6), (5.7, 6.305, 0, 4.4), (7.2, 6.305, 0, 4.4), (8.295, 7.8, -PI / 2, 4.4), (8.295, 12.3, -PI / 2, 4.4)]
    for i, (x, z, yaw, y) in enumerate(pics): picture(Y, M, x, y - .25, z, yaw, .75, .55, f"picture {1 + i % 3}")
    for i, (x, z, yaw) in enumerate(((1.6, 6.145, PI), (4.7, 6.145, PI), (7.4, 6.145, PI), (9.3, 6.145, PI), (4.9, 6.305, 0), (6.9, 6.305, 0), (9.3, 6.305, 0))): picture(Y, M, x, U + 1.85, z, yaw, .85, .6, f"picture {1 + i % 3}")
    W2 = Frame(*M.pt(2.38, 9.9), along(M.pt(4.2, 13.8), M.pt(.55, 6.6)).yaw)
    for i, y in ((0, F + 1.95), (1, U + 1.85)): [picture(Y, W2, x, y, .225 + .03 * (1 - i), 0, .85, .6, f"picture {1 + (i + k) % 3}") for k, x in enumerate((-2.2, -.6, 1.0, 2.4))]
    B2 = Frame(*M.pt(9.6, 13.1), along(M.pt(15.2, 13.2), M.pt(4.2, 13.8)).yaw); [picture(Y, B2, x, U + 1.85, -.04, 0, .85, .6, f"picture {1 + k % 3}") for k, x in enumerate((-3.6, -1.6, .4, 2.4))]
    for x, z, y in ((4.0, 3.74, U - .47), (6.6, 3.74, U - .47), (3.8, 8.34, U - .47), (6.4, 9.26, U - .47), (11.2, 8.34, U - .47), *[(a, b, TOP1 - .47) for a, b in ((3.3, 2.82), (8.6, 2.82), (4.6, 9.26), (8.4, 9.26), (11.8, 9.26))]): Y.share("iron", "iron wheels of lamps", 1, wheel, M.place(x, y, z)); Y.share("lantern", "lamp flames", 1, lambda: [m := M3(), *[m.lathe([(.022, -.62), (.03, -.57), (0, -.5)], 5, x=.36 * math.cos(PI / 3 * i), z=.36 * math.sin(PI / 3 * i)) for i in range(6)]][0], M.place(x, y, z))
    kitchen(Y, f0, U - .3); Y.interior("roast house, ground floor", B, .38, F, U - .3); Y.interior("roast house, first floor", A, .36, U, TOP1 - .3)


def brackets(u, w, y): m = M3(); [m.block(u - w / 2 + .15 + (w - .4) * i / 7, u - w / 2 + .27 + (w - .4) * i / 7, -.72, 0, y - .3, y - .13) for i in range(8)]; return m
def wheel(): m = M3(); m.rings([[(r * math.cos(PI / 6 * i), y, r * math.sin(PI / 6 * i)) for r, y in ((.34, -.68), (.38, -.68), (.38, -.63), (.34, -.63))] for i in range(12)], loop=True); [m.beam((0, 0, 0), (.36 * math.cos(a), -.64, .36 * math.sin(a)), .014, .014) for a in (0, 2.09, 4.19)]; return m
def dish(): return M3().lathe([(.13, 0), (.21, .05), (.2, .055), (.125, .015)], 12)
def pig():
    """a suckling pig split and roasted flat, as it comes to the table"""
    m = M3(); e = lambda x, rx, ry, rz, y=.02: [(x, y + ry * math.sin(PI * i / 4), rz * math.cos(PI * i / 4)) for i in range(8)]
    m.rings([e(*t) for t in ((-.17, 0, .015, .03), (-.13, 0, .035, .085), (-.02, 0, .045, .1), (.07, 0, .045, .085), (.11, 0, .05, .05), (.16, 0, .035, .035), (.195, 0, .025, .025), (.2, 0, .02, .02))])
    for s in (-1, 1): m.beam((-.12, .015, s * .07), (-.17, .01, s * .15), .035, .025); m.beam((.05, .015, s * .07), (.1, .01, s * .15), .035, .025); m.plate([(-.02, 0), (.02, 0), (0, .045)], s * .035 - .004, s * .035 + .004, x=.11, y=.055)
    return m


def shelf(Y, u, y, v):
    """bottles and jars on boards along the wall behind the bar"""
    f = Frame(*M.pt(u - .02, 3.7), along(M.pt(13.28, 6.5), M.pt(12.0, 1.35)).yaw + PI)
    for k in range(3):
        Y.put("oak", "bar shelves", M3().block(-1.0, 1.0, -.28, 0, y + 1.0 + .45 * k - .03, y + 1.0 + .45 * k) if 0 else M3().block(-2.2, -.72, -.05, .25, y + 1.0 + .45 * k - .03, y + 1.0 + .45 * k), [f.place(0, 0, -.0)])
        for j in range(7): Y.share(("bottle green", "bottle dark", "clay")[(j + k) % 3], f"bottles {(j + k) % 3}", 1, (lambda: M3().lathe([(.04, 0), (.042, .2), (.016, .26), (.016, .33)], 7)) if (j + k) % 3 < 2 else (lambda: M3().lathe([(.05, 0), (.075, .1), (.04, .2), (.05, .24)], 8)), f.place(-2.1 + .21 * j, y + 1.0 + .45 * k, .1))


def kitchen(Y, y, top):
    """the domed wood oven with its tiled face and hood, dishes of pigs waiting, table, chopping block, wood"""
    O = Frame(*M.pt(12.75, 11.55), M.yaw + PI + .12); n = 14; R = 1.3      # (its mouth to the room, +z of its own frame)
    Y.put("oven brick", "oven base", M3().lathe([(R + .06, y), (R + .06, y + .85)], 16).block(-1.0, 1.0, 1.0, 1.55, y, y + .85), [O.place()]); Y.put("oven clay", "oven dome", M3().lathe([(R, y + .85), (R, y + 1.1), (R * .93, y + 1.45), (R * .74, y + 1.8), (R * .42, y + 2.02), (.0, y + 2.1)], 16), [O.place()])
    k = 9; arc = [(-.34 * math.cos(PI * i / k), y + 1.05 + .34 * math.sin(PI * i / k)) for i in range(k + 1)]; bot = [(-.95, y + .9), (-.34, y + .9), *arc, (.34, y + .9), (.95, y + .9)]; Y.put("tile dado", "oven face", M3().strip([(a, y + 1.75) for a, _ in bot], bot, 1.1, 1.5), [O.place()]); Y.put("granite trim", "oven sill", M3().block(-1.05, 1.05, 1.05, 1.66, y + .85, y + .9), [O.place()])
    Y.put("soot", "oven mouth", M3().strip(arc, [(a, y + .9) for a, _ in arc], 1.2, 1.3), [O.place()]); Y.put("ember", "embers", M3().block(-.24, .24, 1.3, 1.36, y + .9, y + .97), [O.place()]); Y.put("white wash", "oven hood", M3().rings([[(sx * a, h, z0 if sz < 0 else z1) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, a, z0, z1 in ((y + 1.75, 1.0, .9, 1.6), (y + 2.0, .95, .85, 1.5), (top, .4, .3, .85))]), [O.place()])
    Y.put("oak", "wood for the oven", [m := M3(), *[m.beam((9.0 + .13 * (i % 7) + .06 * (i // 7 % 2), y + .07 + .12 * (i // 7), 12.95), (9.0 + .13 * (i % 7) + .06 * (i // 7 % 2), y + .07 + .12 * (i // 7), 12.4), .12, .11) for i in range(35)]][0], [M.place()])
    item("kitchen-table", M, 10.6, y, 8.6); item("chopping-block", M, 9.0, y, 7.0); item("oven-peel", M, 11.0, y + .0, 12.95, 0, lib="tools"); item("cupboard", M, 9.9, y, 6.6)
    for i, (a, b) in enumerate(((10.15, 8.55), (10.65, 8.7), (11.05, 8.5))): Y.share("clay", "roasting dishes", 1, dish, M.place(a, y + .765, b, .4 * i)); Y.share("roast", "roast suckling pigs", 1, pig, M.place(a, y + .79, b, .4 * i))
    Y.put("oak", "side board of the kitchen", M3().block(13.55, 14.1, 8.2, 9.4, y + .82, y + .88).block(13.6, 13.7, 8.25, 9.35, y, y + .82).block(13.95, 14.02, 8.25, 9.35, y, y + .82), [M.place(-.55, 0, 0)])
    Y.put("copper", "copper pans", [m := M3(), *[m.lathe([(.13, 0), (.15, .1), (.14, .105)], 10, x=13.25, z=8.45 + .4 * i) for i in range(3)]][0], [M.place(0, y + .88, 0)]); Y.put("roast", "hams on their cords", [m := M3(), *[(m.lathe([(.03, top - 1.0), (.09, top - .92), (.11, top - .78), (.06, top - .58), (.02, top - .5)], 7, x=u, z=9.26), m.beam((u, top - .5, 9.26), (u, top - .16, 9.26), .012, .012)) for u in (9.0, 9.35, 9.7)]][0], [M.place()])


# ---- the settling house of San Gabriel --------------------------------------------------------------------------------
def settling(Y, G, TOP):
    g = G.y; gr = 30.0; F = 33.1; e = .85; P = turned([HQ.pt(*p) for p in ((0, 0), (HW, 0), (HW, HD), (0, HD))]); sp = 34.7; mid = HD / 2; hw = mid - e
    H = gather(P, HQ, [(HW, 1.75, 1.1, F, F + 2.1), *[(x, z, .45, F + 1.2, F + 2.05) for z in (0, HD) for x in (2.6, 5.7)], (0, mid, .5, 33.75, 34.4), (HW, mid, .5, 33.9, 34.5)])
    walls(Y, "granite wall", "settling house walls", P, e, 29.3, 35.6, H); door(HQ, HW, F, 1.75, PI / 2, 1.1, 2.1, "boards"); glaze(Y, P, {i: [h for h in L if h[1] == .45] for i, L in H.items()}, .5)
    n = 12; f = arch_curve(hw, .3); cv = [(mid - f(PI * i / n) * math.cos(PI * i / n), sp + f(PI * i / n) * math.sin(PI * i / n)) for i in range(n + 1)]; ry = lambda z: 38.6 - abs(z - mid) * .7; E = Frame(*HQ.pt(0, 0), HQ.yaw - PI / 2)      # (its x along HQ's z)
    X = Frame(*HQ.pt(0, 0), HQ.yaw - PI / 2); rol = lambda pts: [(z, y) for z, y in pts]
    Y.put("vault stone", "pointed vault", M3().strip([(z, ry(z) - .12) for z, _ in cv], cv, -(HW - e), -e), [X.place()], "the pointed barrel vault, 15th century in its kind")
    for a, b in ((0, e), (HW - e, HW)): Y.put("granite wall", "settling house gables", M3().strip([(0, max(35.61, ry(0) - .12)), (mid, ry(mid) - .12), (HD, max(35.61, ry(0) - .12))], [(0, 35.6), (mid, 35.6), (HD, 35.6)], -b, -a), [X.place()])
    for s in (0, 1): Y.put("granite wall", "settling house shoulders", M3().strip([(z, ry(z) - .12) for z in ((0, e) if not s else (HD - e, HD))], [(z, 35.6) for z in ((0, e) if not s else (HD - e, HD))], -(HW - e), -e), [X.place()])
    Z = [-.35, mid, HD + .35]; Y.put("roof tiles", "settling house roof", M3().strip([(z, ry(z) + .04) for z in Z], [(z, ry(z) - .12) for z in Z], -(HW + .3), .3), [X.place()]); Y.put("ridge tiles", "settling house ridge", M3().block(-.3, HW + .3, mid - .13, mid + .13, 38.6, 38.75), [HQ.place()]); Y.put("granite trim", "settling house plinth", band_(P, 29.3, 1.2, .12))
    # floor with the basin let into it, the basin's rim, water, sluice
    S = Solid(); S.add(e, HW - e, e, HD - e, 31.2, F); S.cut(1.75, 6.6, 2.85, HD - e - .35, 31.6, F + 1); Y.put("granite flags", "settling house floor", S, [HQ.place()], walked=True)
    S = Solid(); S.add(1.4, 6.95, 2.5, HD - e, F, F + .95); S.cut(1.75, 6.6, 2.85, HD - e - .35, F - 1, F + 2); S.cut(0, 2, mid - .2, mid + .2, 33.78, 40); S.cut(6, 8, mid - .2, mid + .2, 33.9, 40); Y.put("granite 2", "basin rim", S, [HQ.place()], "the basin where the water stood and let its sand fall before the arches")
    Y.put("water", "water in the basin", M3().block(1.76, 6.59, 2.86, HD - e - .36, 33.6, 33.84), [HQ.place()]); Y.put("water", "water in the troughs", M3().block(-.5, 1.76, mid - .14, mid + .14, 33.8, 33.845).block(6.59, 8.6, mid - .14, mid + .14, 33.93, 33.98), [HQ.place()])
    for a, b, y in ((e - .02, 1.42, 33.62), (6.93, HW - e + .02, 33.76)): Y.put("granite 1", "stone troughs", M3().block(a, b, mid - .4, mid - .15, F, y + .55).block(a, b, mid + .15, mid + .4, F, y + .55).block(a, b, mid - .15, mid + .15, F, y + .16), [HQ.place()])
    m = M3().block(1.5, 1.6, mid - .32, mid - .22, F + .95, F + 2.0).block(1.5, 1.6, mid + .22, mid + .32, F + .95, F + 2.0).block(1.48, 1.62, mid - .4, mid + .4, F + 2.0, F + 2.12); Y.put("dark oak", "sluice frame", m, [HQ.place()]); Y.put("oak", "sluice board", M3().block(1.53, 1.57, mid - .21, mid + .21, F + .98, F + 1.45), [HQ.place()]); Y.put("iron", "sluice screw", M3().lathe([(.02, F + 1.4), (.02, F + 2.4)], 6, x=1.55, z=mid).block(1.53, 1.57, mid - .25, mid + .25, F + 2.38, F + 2.42), [HQ.place()])
    picture(Y, HQ, 3.0 + 1.1, F + 1.7, e + .005, 0, 1.6, 1.0, "panel elevation"); picture(Y, HQ, HW - e - .005, F + 2.0, 5.0, -PI / 2, 1.1, .9, "panel stonework"); item("bucket", HQ, 1.15, F, 1.3, .4, lib="tableware"); item("shovel", HQ, 1.0, F, 2.3, PI / 2, lib="tools") if os.path.exists("assets/items/tools/shovel.json") else None
    Y.put("oak", "bench in the settling house", M3().block(2.6, 4.4, .95, 1.3, F + .4, F + .46).block(2.7, 2.8, .98, 1.27, F, F + .4).block(4.2, 4.3, .98, 1.27, F, F + .4), [HQ.place()])
    for x in (2.8, 5.6): Y.share("iron", "hanging lamps", 1, lambda: M3().beam((0, 0, 0), (0, -1.2, 0), .02, .02).lathe([(.05, -1.2), (.24, -1.45), (.25, -1.5)], 10), HQ.place(x, sp + arch_curve(hw, .3)(PI / 2) + .03, mid)); Y.share("lantern", "lamp glasses", 1, lambda: M3().lathe([(0, -1.56), (.1, -1.51), (.1, -1.46)], 8), HQ.place(x, sp + arch_curve(hw, .3)(PI / 2) + .03, mid))
    # nineteen steps up to its door
    r = (F - gr - .05) / 19; z = 1.62; foot = 1.0; steps(Y, "granite step", "steps of the settling house", HQ, 16.2, z, PI, 1.6, gr + .05, 14, r, .3, foot=foot); ym = gr + .05 + 14 * r
    Y.put("granite step", "landings of the settling house", M3().block(11.1, 12.0, z - .8, z + .8, gr - 1, ym), [HQ.place()], walked=True); steps(Y, "granite step", "steps of the settling house", HQ, 11.1, z, PI, 1.6, ym, 5, r, .3, foot=ym - gr + 1); Y.put("granite step", "landings of the settling house", M3().block(HW - .01, 9.6, z - .8, z + .8, gr - 1, F), [HQ.place()], walked=True)
    L = [(16.2, gr + .05), (12.0, ym), (11.1, ym), (9.6, F), (HW, F)]; Y.put("granite low", "parapet of the steps", M3().strip([(-x, y + .9) for x, y in L], [(-x, y - .3) for x, y in L], -.12, .12), [Frame(*HQ.pt(0, z - .92), HQ.yaw + PI).place()])
    # the conduit goes on up the valley: its first ten metres
    y = TOP(772 + HW); f2 = Frame(*HQ.pt(HW + .02, mid + .02), HQ.yaw); lo = min(g(*HQ.pt(HW + u, mid + v)) for u in (0, 5, 10) for v in (-1, 1)); n = math.ceil((y - 1.15 - lo) / .6)
    for k in (0, 1): Stones(200 + k, holes=.1).run(10.0, 1.5, 0, .6, ends=True).put(Y, "conduit beyond the settling house", [f2.place(0, y - 1.15 - .6 * (i + 1), 0) for i in range(k, n, 2)])
    Y.put("lime bed", "conduit bed", M3().block(0, 10.0, -.6, -.17, y - 1.15, y - .1).block(0, 10.0, .17, .6, y - 1.15, y - .1).block(0, 10.0, -.17, .17, y - 1.15, y - .4), [f2.place()])
    Y.interior("settling house", P, e, F, sp + 1.6)


def build(Y, G, TOP):
    rooms = []
    Y.interior = lambda name, P, inset, y0, y1: rooms.append((f"inside {name}", {"type": "interior", "plan": {"points": [[r4(a + SHIFT[0]), r4(b + SHIFT[1])] for a, b in grown(P, -inset)]}, "height": r4(y1 - y0), "at": [[0, r4(y0), 0, 0]]}))
    visitor(Y, G); meson(Y, G); settling(Y, G, TOP); items = []
    for at, w, h, _ in DOORS: Y.put("oak", "door heads", M3().block(-w / 2, w / 2, -.06, .06, h - .1, h + .06), [at])      # (over the leaves, up to the opening's head)
    for i, ((it, params, solid, mats), at) in enumerate(sorted(G_.items(), key=str)): items.append((f"{it.split('/')[-1]} {i + 1}", {"type": "item", "item": it, "at": at, **({"params": dict(params)} if params else {}), **({"materials": dict(mats)} if mats else {}), **({"solid": solid} if solid is not None else {})}))
    return {"doors": DOORS, "items": rooms + items, "looks": {"boards": {"style": "boards", "color": "#4a3324", "accent": "#2a2019", "leaves": 2}, "glass": {"style": "boards", "color": "#59442f", "accent": "#31261c", "leaves": 2}}}
