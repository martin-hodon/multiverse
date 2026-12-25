"""THE CITY OF WATER (trevi.py): the excavation of the Vicus Caprarius under the houses east of the piazza, entered from the Vicolo del Puttarello 25.
Known: its place (OpenStreetMap), that it lies some nine metres under the street, was dug in 1999-2001 under the old Cinema Trevi, and shows an insula of Nero's time,
turned into a rich house in the 4th century, with a tank of the Aqua Virgo's water beside it, some 350 square metres in all; the head called Alexander Helios among the
finds. No measured plan was found: the run of the walls, the stair and the showcases are ESTIMATED."""
from trevi_palace import *
from trevi_clay import Clay, kept, turned, rot, merge

X0, X1, Z0, Z1, FL = 28.0, 43.9, 79.0, 93.6, -8.9        # the house over it, the ancient floor
TK = Room("ticket room", 35.2, 43.4, 86.6, 93.1, .15, 3.7); EX = Room("Vicus Caprarius", 28.5, 43.4, 79.5, 93.1, FL, -.5)
SX, SW = 40.4, 1.5                                        # where the stair begins, its width


def build(Y):
    S = Solid(); S.add(X0, X1, Z0, Z1, FL - .3, 15.4); S.cut(*TK.r, TK.y0, TK.y1); S.cut(*EX.r, EX.y0, EX.y1); S.cut(35.2, SX, 93.1 - SW, 93.1, -.6, .2); S.cut(X1 - .6, X1 + .1, 88.6, 90.4, .15, 2.75); S.cut(X1 - .6, X1 + .1, 91.2, 92.6, 1.0, 2.6); S.cut(X1 - .6, X1 + .1, 87.0, 88.0, 1.0, 2.6)
    Y.put("house walls ochre", "house over the excavation", S); door(SITE, X1 - .25, .15, 89.5, PI / 2, 1.8, 2.6, "glassdoor")
    Y.put("travertine", "door frame of the excavation", frame_(M3(), 1.8, 0, 2.6, .22, .1), [Frame(X1, 89.5, PI / 2).place(0, .15, 0)]); Y.put("travertine", "step of the excavation's door", M3().block(-1.1, 1.1, 0, .3, 0, .15), [Frame(X1, 89.5, PI / 2).place()], walked=True); Y.put("sign", "sign of the excavation", M3().block(-1.0, 1.0, 0, .05, 0, .42), [Frame(X1, 89.5, PI / 2).place(0, 3.05, 0)])
    from trevi_front import lettering
    Y.put("letters pale", "sign lettering", lettering("VICVS CAPRARIVS", .2, width=1.75), [Frame(X1, 89.5, PI / 2).place(0, 3.16, .055)])
    E = Frame(X1, 0, PI / 2)
    for z in (91.9, 87.5): Y.share("clear glass", "window panes", "v", lambda: M3().block(-.7, .7, -.02, 0, 0, 1.6), E.place(-z, 1.0, -.25))
    for y in (5.0, 8.4, 11.8):
        for z in (80.6, 83.4, 86.2, 89.0, 91.8): blind(Y, E, -z, y, 1.0, 1.8)
    for y in (1.4,): [blind(Y, E, -z, y, 1.0, 1.7, False) for z in (80.6, 83.4)]
    Y.put("travertine", "house string courses", M3().block(X1, X1 + .1, Z0, Z1, 4.2, 4.4)); Y.put("travertine", "eaves mouldings", M3().block(X1, X1 + .35, Z0, Z1, 15.1, 15.4)); r, l = hip([(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)][::-1], 15.4, .3, .5); Y.put("roof tiles", "house roofs", r); Y.put("ridge tiles", "house ridges", l)
    # the ticket room, its stair well fenced
    TK.cornice(Y, .2, .15); Y.put("walnut", "ticket desk", M3().block(-1.0, 1.0, -.32, .32, 0, 1.0).block(-1.08, 1.08, -.4, .4, 1.0, 1.05), [[41.6, .15, 87.5, 0]]); mod("shop-shelves", SITE, 38.0, .15, 86.9, 0); mod("shop-shelves", SITE, 36.4, .15, 86.9, 0); hang(Y, TK, "W", (2.6, 4.2, 5.6), 1.8, w=1.0, h=.8, kinds=("vicus plan", "print 3", "print 1")); hang(Y, TK, "N", (4.4,), 2.0, w=1.2, h=.9, kinds=("vicus plan",)); item("bench", SITE, 38.6, .15, 90.6, PI); hang(Y, TK, "S", (4.0, 6.0), 1.9, w=1.1, h=.8)
    rail(Y, [(35.3, .15, 93.1 - SW - .06), (SX, .15, 93.1 - SW - .06)], name="excavation rails", top="iron")
    # the stair: along the south wall westward, a landing in the corner, then along the west wall to the ancient floor
    n1, n2, r = 38, 15, 9.05 / 53; xl = SX - n1 * .28; yl = .15 - n1 * r; steps(Y, "steel step", "excavation stair", SITE, xl, 93.1 - SW / 2, 0, SW, yl, n1, r, .28, soffit=.2); Y.put("steel step", "excavation landing", M3().block(28.4, xl + .02, 93.1 - SW, 93.15, yl - .2, yl), walked=True)
    zf = 93.1 - SW - n2 * .28; steps(Y, "steel step", "excavation stair", SITE, 28.5 + .62, zf, -PI / 2, 1.24, FL, n2, r, .28, foot=0)
    rail(Y, [(xl, yl, 93.1 - SW + .05), (SX - 5.2, .15 - (5.2 / .28) * r, 93.1 - SW + .05), (SX, .1, 93.1 - SW + .05)], name="excavation rails", top="iron"); rail(Y, [(xl, yl, 93.1 - SW + .05), (29.8, yl, 93.1 - SW + .05), (29.8, FL + .15, zf + .1)], name="excavation rails", top="iron")
    for x in (xl + 1.0, xl + 4.0, xl + 7.0): Y.put("iron", "excavation stair posts", M3().block(x - .05, x + .05, 93.1 - SW + .02, 93.1 - SW + .12, FL, yl + (x - xl) / .28 * r - .15))
    # the ancient walls: (x0, x1, z0, z1, height, holes along them (from, to, head))
    R = [("opus brick", 28.5, 33.0, 84.6, 85.3, 3.4, [(30.6, 31.8, 2.2)]), ("opus brick", 32.8, 33.5, 79.5, 85.3, 4.6, [(82.0, 83.2, 2.3)]), ("opus tuff", 33.5, 37.0, 84.4, 85.1, 2.2, []), ("opus brick", 36.6, 37.3, 81.4, 85.1, 3.0, []), ("opus tuff", 33.6, 34.3, 87.4, 90.6, 2.6, []), ("tank", 37.3, 43.4, 85.0, 86.2, 5.4, [(39.0, 40.0, 2.1)]), ("tank", 37.3, 38.4, 86.2, 91.2, 5.0, []), ("tank", 38.4, 43.4, 88.4, 89.2, 3.8, [(41.4, 42.4, 2.1)])]
    for i, (role, x0, x1, z0, z1, h, H) in enumerate(R):
        S = Solid(); lx = x1 - x0 > z1 - z0; L = (x1 - x0) if lx else (z1 - z0); q = random.Random(i); k = max(3, int(L / .55)); pk = q.random()
        for j in range(k):      # (their tops broken off in steps, as they were found)
            a, b = L * j / k, L * (j + 1) / k; hh = h - .35 * abs(math.sin(j * 1.3 + pk * 5)) - (.8 if j in (0, k - 1) else 0) * q.random(); S.add(*((x0 + a, x0 + b, z0, z1) if lx else (x0, x1, z0 + a, z0 + b)), FL - .05, FL + round(hh / .15) * .15)
        for a, b, hd in H: S.cut(*((a, b, z0 - .1, z1 + .1) if lx else (x0 - .1, x1 + .1, a, b)), FL, FL + hd)
        Y.put(role, f"ancient walls {role}", S)
        for a, b, hd in H:      # (a flat arch of bricks over the door)
            g = M3(); w = b - a; [g.strip([(-w / 2 - .1 + (w + .2) * t / 9 + .01, .42), (-w / 2 - .1 + (w + .2) * (t + 1) / 9 - .01, .42)], [(-w / 2 + w * t / 9 + .01, 0), (-w / 2 + w * (t + 1) / 9 - .01, 0)], -.02 - (z1 - z0 if lx else x1 - x0), .02) for t in range(9)]; f = Frame((a + b) / 2, z1, 0) if lx else Frame(x1, (a + b) / 2, PI / 2); Y.put("arch brick", "flat arches", g, [f.place(0, FL + hd, 0)])
    # floors: black and white mosaic in the rich house's room, herringbone brick in the court, the tank's red mortar and its water
    Y.put("mosaic", "mosaic floor", M3().block(28.5, 32.8, 79.5, 84.6, FL - .02, FL + .06), walked=True); Y.put("spicatum", "herringbone floor", M3().block(33.5, 36.6, 79.5, 84.4, FL - .02, FL + .06), walked=True); Y.put("cocciopesto", "tank floor", M3().block(38.4, 43.4, 86.2, 88.4, FL - .02, FL + .06), walked=True)
    Y.put("cocciopesto", "water tank's lining", M3().block(38.42, 43.4, 89.2, 89.3, FL, FL + .95).block(38.4, 38.5, 89.2, 91.4, FL, FL + 2.2).block(38.5, 43.4, 91.3, 91.55, FL, FL + 1.2)); Y.put("water bowl", "spring water in the tank", M3().block(38.5, 43.4, 89.3, 91.3, FL + .4, FL + .75))
    S = Solid(); S.add(37.4, 43.3, 80.2, 81.2, FL - .02, FL + .42); S.cut(37.5, 43.4, 80.45, 80.95, FL + .1, FL + 1); Y.put("cocciopesto", "water channel", S); Y.put("water bowl", "running water in the channel", M3().block(37.5, 43.3, 80.46, 80.94, FL + .1, FL + .28))
    m = M3(); m.rings([[(37.45 + 5.8 * t, FL + .5 + .09 * math.sin(b), 81.55 + .09 * math.cos(b)) for b in [j * PI / 4 for j in range(8)]] for t in (0, 1)]); [m.block(37.9 + 1.7 * i, 38.1 + 1.7 * i, 81.4, 81.7, FL, FL + .45) for i in range(4)]; Y.put("lead", "lead water pipe", m)
    # fallen things and finds
    dr = M3().lathe([(.3, 0), (.31, .5), (.3, 1.0)], 14)
    for x, z, t in ((35.0, 86.0, .4), (31.2, 87.6, 1.9)): Y.share("travertine dark", "column drums", 1, lambda: m3(turned((np.array(dr.V), np.array(dr.F)), rot((1, 0, 0), 90), (0, .3, -.5))), [x, FL, z, t])
    amph = lambda: M3().lathe([(.02, 0), (.06, .06), (.16, .3), (.2, .55), (.17, .75), (.07, .85), (.06, 1.02), (.09, 1.05), (.05, 1.05), (.04, .9)], 12)
    for i in range(4): Y.share("terracotta", "amphorae", 1, amph, [32.15 + .4 * i, FL + .05, 85.62, i])
    Y.put("walnut", "amphora stand", M3().block(31.9, 33.6, 85.35, 85.9, FL, FL + .25))
    for x, z, t, w in ((35.1, 81.4, 0, "find"), (31.0, 82.0, 0, "find"), (40.8, 83.2, 0, "find")): vitrine(Y, SITE, x, FL + (.06 if x < 37 else 0), z, t, 1.6, 4, w)
    import trevi_figures as fg, trevi_clay, inspect; h = kept("helios", inspect.getsource(trevi_clay) + inspect.getsource(fg), lambda: thin(*fg.head(seed=14, curls=1, mouth=.004).cone((0, -.08, -.01), .055, (0, -.2, -.02), .07, .03).skin(.0066), 2600)); Y.put("marble", "head called Alexander Helios", raw((h[0] * 1.25, h[1])), [[35.4, FL + 1.52, 88.6, PI / 2]]); Y.put("travertine", "plinth of the head", M3().block(-.22, .22, -.22, .22, 0, 1.27), [[35.4, FL, 88.6, 0]])
    for x, z in ((29.6, 80.6), (36.0, 80.6), (42.6, 84.4), (34.9, 90.4), (39.2, 87.2), (31.0, 90.6)): Y.share("iron", "excavation lamps", 1, lambda: M3().block(-.09, .09, -.05, .05, 0, .12).block(-.02, .02, -.02, .02, -.02, .0), [x, FL + .06, z, 0]); Y.share("lamp glass", "excavation lamps' light", 1, lambda: M3().block(-.07, .07, .05, .06, .02, .1), [x, FL + .06, z, 0])
    hang(Y, EX, "W", (9.0, 11.2), 2.2, w=1.5, h=1.0, kinds=("vicus plan",)); b = M3(); [b.block(28.4, 43.5, z - .15, z + .15, -1.0, -.48) for z in (82.4, 85.4, 88.4)]; Y.put("steel beam", "beams over the excavation", b, cantilever=True)
