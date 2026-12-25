"""ROUND THE FOUNTAIN (trevi.py): the sunken steps, the walk and the basin's rim, bollards and rails, the cobbles, Santi Vincenzo e Anastasio, the houses, a gelateria,
lamps. Outlines from OpenStreetMap; storeys after its levels and photographs."""
from trevi_palace import *
from trevi_front import BASE, SHAFT, acanthus, lettering
from trevi_clay import A, merge, unit
import segovia_town as T
from segovia_town import house
from segovia_kit import flat

EDGE = [(-18.94, 21.64), (-18.39, 23.11), (-17.58, 24.21), (-16.49, 25.18), (-15.21, 26.07), (-13.86, 26.86), (-12.24, 27.61), (-10.7, 28.05), (-9.08, 28.32), (-5.67, 28.51), (1.6, 28.56), (8.95, 28.62), (13.1, 28.44), (14.8, 28.04), (16.41, 27.43), (17.42, 26.92), (18.33, 26.27), (18.91, 25.42)]
LEFT = [(-22.4, -.1), (-22.15, .06), (-21.34, 4.65), (-20.69, 6.03), (-20.05, 8), (-19.08, 20.74), EDGE[0]]; RIGHT = [EDGE[-1], (23.2, 9.46), (23.92, 6.78), (24.88, 0)]
HOLE2 = (28.0, 43.9, 79.0, 93.6)
g0 = lambda x, z: G


def offs(d):
    """the sunken area's edge moved inward by d"""
    out = []; n = len(EDGE)
    for i, p in enumerate(EDGE):
        a, b = EDGE[max(0, i - 1)], EDGE[min(n - 1, i + 1)]; t = unit(A(b[0] - a[0], b[1] - a[1])); out.append((p[0] + t[1] * d, p[1] - t[0] * d))
    return out


def sunken(Y):
    prof = [(0, G)]
    for i in range(3): prof += [(.3 * i, G - .15 * (i + 1)), (.3 * (i + 1), G - .15 * (i + 1))]
    prof[-1] = (2.0, G - .45); y = G - .45
    for i in range(10): prof += [(2.0 + RUN * i, y - STEP * (i + 1)), (2.0 + RUN * (i + 1), y - STEP * (i + 1))]
    prof = prof[:-1]; m = M3(); L = [offs(d) for d, _ in prof]; k = len(EDGE)
    for a, b, (d0, h0), (d1, h1) in zip(L, L[1:], prof, prof[1:]):
        o = len(m.V); m.V += [(x, h0, z) for x, z in a] + [(x, h1, z) for x, z in b]; m.F += [t for i in range(k - 1) for t in ((o + i, o + i + 1, o + k + i + 1), (o + i, o + k + i + 1, o + k + i))]
    for e, s in ((0, 1), (-1, -1)):      # (the steps' ends)
        for a, b, (d0, h0), (d1, h1) in zip(L, L[1:], prof, prof[1:]):
            if d1 - d0 < .01: continue
            o = len(m.V); m.V += [(a[e][0], WALK - .05, a[e][1]), (b[e][0], WALK - .05, b[e][1]), (b[e][0], h1, b[e][1]), (a[e][0], h1, a[e][1])]; m.F += [(o, o + 1, o + 2), (o, o + 2, o + 3)] if s < 0 else [(o, o + 2, o + 1), (o, o + 3, o + 2)]
    Y.put("steps", "steps round the basin", m, walked=True); inner = L[-1]
    P = [(-22.3, .05), *LEFT[1:], *inner, *RIGHT, (24.8, .05), (17.81, .05), *RIMP[::-1], (-16.77, .05)]; Y.put("walk", "walk round the basin", flat(P, WALK - .2, WALK), walked=True)
    pr = [(0, BED - .1), (0, RIM - .1), (.05, RIM - .03), (.12, RIM), (.62, RIM), (.68, RIM - .05), (.68, RIM - .16), (.56, RIM - .22), (.52, WALK - .02)]; R = [(-16.77, 2.0), *RIMP, (17.81, 2.0)]; Y.put("travertine smooth", "rim of the basin", sweep(M3(), R, pr[::-1], 0, 1)); Y.put("basin floor", "floor of the basin", flat([(-16.77, .1), *RIMP, (17.81, .1)], BED - .15, BED)); w = flat([(-16.77, .5), *RIMP, (17.81, .5)], WATER - .001, WATER); w.F = [t for t in w.F if all(w.V[i][1] > WATER - .0005 for i in t)]; Y.put("water basin", "water of the basin", w)
    q = random.Random(8); c = {k: M3() for k in ("coin gold", "coin silver")}
    for i in range(420):
        a = q.uniform(-14, 15); b = q.uniform(11.5, 20.3) if i % 3 else q.uniform(17.5, 20.3)
        if not inside((a, b), [(-15.2, 9), *RIMP, (17, 8)]) or line_dist((a, b), RIMP) < .15: continue
        r = q.uniform(.035, .05); t = q.random() * 6; mm = c["coin gold" if i % 3 else "coin silver"]; o = len(mm.V); mm.V += [(a + r * math.cos(t + j * PI / 3), BED + .012, b + r * math.sin(t + j * PI / 3)) for j in range(6)]; mm.F += [(o, o + j + 1, o + j) for j in range(1, 5)]
    for k, mm in c.items(): Y.put(k, "coins " + k[5:], mm)
    # the walls at both sides under the street, their coping and railing
    for P, s, nm in ((LEFT, -1, "west"), (RIGHT, -1, "east")):
        Y.put("travertine", f"retaining wall {nm}", sweep(M3(), P, [(-.02, WALK - .1), (-.02, G + .02), (-.08, G + .04), (-.08, G + .22), (.4, G + .22), (.4, G - .1)][::-1], 0, 1)); Q = [(x, G + .22, z) for x, z in offline(P, .18, s)]; rail(Y, Q, .85, "iron", "street railing", .28, "iron")
    # bollards and the rail along the upper edge (open between them), the handrails down the steps
    for i in range(1, len(OUT := walk_(offs(-.45), 2.3)) - 1): Y.share("travertine", "bollards", 1, lambda: M3().lathe([(.21, 0), (.21, .1), (.16, .14), (.145, .72), (.19, .77), (.17, .86), (.08, .95), (0, .97)], 9), [r4(OUT[i][0]), G, r4(OUT[i][1]), 0])
    for i in (3, 7, 10, 13): a, b = offs(2.0)[i], offs(4.73)[i]; rail(Y, [(a[0], G - .45, a[1]), (b[0], WALK, b[1])], .9, "iron", "handrails of the steps", 1.3, "iron")
    # the lovers' little fountain on the right side, between the rocks' end and the steps: two spouts that cross over a small trough
    x, z, yaw = 19.563, 22.464, -(PI / 2 + .2626); Y.put("travertine", "lovers' fountain", M3().block(-.75, .75, -.02, .16, 0, 1.25).block(-.85, .85, -.02, .22, 1.25, 1.38).block(-.75, .75, .16, .72, 0, .12).block(-.75, -.62, .16, .72, .12, .46).block(.62, .75, .16, .72, .12, .46).block(-.62, .62, .6, .72, .12, .46), [[x, WALK, z, yaw]]); Y.put("water bowl", "lovers' fountain's water", M3().block(-.62, .62, .16, .6, .12, .36), [[x, WALK, z, yaw]]); j = M3()
    for s in (-1, 1): Y.share("bronze", "spouts", 1, lambda: M3().beam((0, 0, 0), (0, .02, .14), .05, .05), Frame(x, z, yaw).place(s * .32, WALK + .95, .15)); [j.beam(a, b, .022, .022) for P in [[(s * .32 - s * .5 * t, .95 + .1 * t - .72 * t * t, .28 + .14 * t) for t in [k / 7 for k in range(8)]]] for a, b in zip(P, P[1:])]
    Y.put("water fall", "crossing jets of the lovers' fountain", j, [[x, WALK, z, yaw]], cantilever=True)


def offline(P, d, s): return [(p[0] + (-d if P is LEFT else d), p[1]) for p in P]


def walk_(P, step):
    """points along a line, `step` apart"""
    out = [P[0]]; r = step
    for a, b in zip(P, P[1:]):
        L = math.dist(a, b); t = r
        while t <= L: out.append((a[0] + (b[0] - a[0]) * t / L, a[1] + (b[1] - a[1]) * t / L)); t += step
        r = t - L
    return out + [P[-1]]


def paving(Y):
    x0, x1, z0, z1 = HOLE2; out = [(-50, -40), (-24.9, -40), (-24.9, 0), *LEFT[1:], *EDGE[1:], *RIGHT[1:], (24.9, -40), (50, -40), (50, 97), (x1, 97), (x1, z0), (x0, z0), (x0, 97), (-50, 97)]
    Y.put("sampietrini", "cobbles of the piazza", flat(out, -.12, G), None, "sampietrini, the small square setts of Rome", walked=True)
    Y.put("travertine flags", "travertine band round the steps", (lambda a, b: [m for m in [M3()] if [m.V.extend([(x, G + .001, z) for x, z in a] + [(x, G + .001, z) for x, z in b]), m.F.extend([t for i in range(len(a) - 1) for t in ((i, i + 1, len(a) + i + 1), (i, len(a) + i + 1, len(a) + i))])]][0])(offs(-.8), offs(-.02)))


# ---- Santi Vincenzo e Anastasio ---------------------------------------------------------------------------------------
CH = Frame(24.42, 49.1, math.atan2(-.7607, -.6493))
def small_cap(r, H):
    c = M3(); c.lathe([(r, 0), (r * 1.1, .03), (r * .97, .08), (r * .97, H * .5), (r * 1.2, H * .86)], 10); c.box(0, 0, r * 2.7, r * 2.7, H * .86, H); out = [(np.array(c.V), np.array(c.F))]
    for i in range(8): a = i * PI / 4; d = A(math.sin(a), 0, math.cos(a)); out.append(acanthus(d * r * .97 + A(0, .06, 0), d, H * (.72 if i % 2 else .5), r * .75, r * .45))
    return m3(merge(out))


def church(Y):
    f = CH; W, H1, H2 = 8.0, 9.6, 17.2; put = lambda role, n, m, x=0, y=0, z=0, **k: Y.put(role, n, m, [f.place(x, y, z)], **k)
    put("church front", "church front", M3().block(-W, W, -1.0, 0, 0, H1 + 1.4).block(-5.6, 5.6, -1.0, -.1, H1 + 1.4, H2 + 1.0)); put("church wall", "church body", M3().block(-7.4, 7.4, -24, -1.0, 0, 12.89).block(-4.6, 4.6, -29, -24, 0, 10.89))
    r, l = hip([f.pt(x, z) for x, z in ((-7.4, -24), (-7.4, -.9), (7.4, -.9), (7.4, -24))], 13.0, .42, .35); Y.put("roof tiles", "house roofs", r); Y.put("ridge tiles", "house ridges", l); r, l = hip([f.pt(x, z) for x, z in ((-4.6, -29), (-4.6, -23.9), (4.6, -23.9), (4.6, -29))], 11.0, .42, .35); Y.put("roof tiles", "house roofs", r)
    put("travertine flags", "church steps", M3().block(-6.0, 6.0, .3, 2.9, 0, .22).block(-5.6, 5.6, .3, 2.5, .22, .36).block(-5.2, 5.2, .3, 2.1, .36, .5), walked=True); r1, h1 = .43, 7.5; q1 = lambda: M3().block(-.62, .62, -.62, .62, 0, .7).lathe([(a, .7 + b) for a, b in BASE(r1, .3)], 11).lathe(SHAFT(r1, 1.0, h1 + .1), 11); r2, h2 = .34, 5.0; q2 = lambda: M3().block(-.48, .48, -.48, .48, 0, .5).lathe([(a, .5 + b) for a, b in BASE(r2, .25)], 10).lathe(SHAFT(r2, .75, h2 + .1), 10)
    for s in (-1, 1):
        for x, z in ((2.35, 1.05), (3.55, 1.05), (5.0, .85), (6.15, .7), (7.3, .55)): Y.share("church stone smooth", "church columns", 1, q1, f.place(s * x, G, z)); Y.share("church stone", "church capitals", 1, lambda: small_cap(r1 * .87, .95), f.place(s * x, r4(G + h1 + .08), z))
        for x, z in ((1.95, .95), (3.05, .95), (4.4, .7)): Y.share("church stone smooth", "upper church columns", 1, q2, f.place(s * x, H1 + 1.4, z)); Y.share("church stone", "upper church capitals", 1, lambda: small_cap(r2 * .87, .75), f.place(s * x, r4(H1 + 1.4 + h2 + .08), z))
        put("church stone", "church volutes", M3().strip([(s * 5.5, 5.2), (s * 5.8, 3.4), (s * 6.5, 1.6), (s * 7.6, .8), (s * 7.9, .3)], [(s * 5.5, 0), (s * 5.8, 0), (s * 6.5, 0), (s * 7.6, 0), (s * 7.9, 0)], -.8, -.2), 0, H1 + 1.4)
    ln = lambda S_: [(-x, z) for x, z in S_[::-1]] + S_; P1 = ln([(2.0, 1.45), (4.05, 1.45), (4.05, 1.25), (5.5, 1.25), (5.5, 1.1), (6.65, 1.1), (6.65, .95), (7.85, .95), (7.85, -.2)]); P2 = ln([(1.6, 1.3), (3.45, 1.3), (3.45, 1.05), (4.85, 1.05), (4.85, -.2)]); pr = lambda k: [(-1.2, 0), (0, 0), (0, .45 * k), (.05, .5 * k), (0, .55 * k), (0, .95 * k), (.1, 1.0 * k), (.4, 1.12 * k), (.45, 1.35 * k), (-1.4, 1.4 * k)]
    put("church stone", "church entablature", sweep(M3(), P1, pr(1.0), G + h1 + 1.03)); put("church stone", "upper church entablature", sweep(M3(), P2, pr(.8), H1 + 1.4 + h2 + .83)); y = H1 + 1.4 + h2 + .83 + 1.1; ped = lambda w, h, d, y, z: put("church stone", "church pediments", M3().strip([(-w, .28), (0, h + .28), (w, .28)], [(-w, 0), (0, h), (w, 0)], z - .1, z + d).strip([(-w + .2, .02), (0, h), (w - .2, .02)], [(-w + .2, 0), (0, 0), (w - .2, 0)], z - .1, z + d * .5), 0, y); ped(5.3, 2.1, 1.5, y, .1); ped(3.4, 1.25, 1.5, y - .02, .35); ped(3.6, 1.2, .9, G + h1 + 2.4, .55)
    put("church stone", "upper church plinth", M3().block(-4.95, 4.95, -.1, 1.22, 9.98, H1 + 1.4).block(-3.6, 3.6, 1.2, 1.46, 9.98, H1 + 1.4))
    put("church stone", "church top", M3().block(-5.6, 5.6, -1.0, .1, y - 1.2, y))
    m = frame_(M3(), 2.3, 0, 4.3, .35, .25); m.block(-1.9, 1.9, 0, .5, 4.7, 4.95); put("church stone", "church portal", m, 0, .5, 0); put("closed door", "church doors", [m for m in [M3().block(-1.15, 1.15, 0, .06, 0, 4.3)] if [m.block(s * .58 - .42, s * .58 + .42, .06, .1, a, b) for s in (-1, 1) for a, b in ((.25, 1.3), (1.5, 2.7), (2.9, 4.05))]][0], 0, .5, 0); m = frame_(M3(), 1.9, 0, 3.2, .28, .2, sill=True); put("church stone", "church window", m, 0, H1 + 2.4, -.1); put("dark glass", "church panes", M3().block(-.95, .95, 0, .03, 0, 3.2), 0, H1 + 2.4, -.1); put("sash", "church window bars", sash(1.9, 3.2, 5), 0, H1 + 2.4, -.07)
    put("church stone", "church ceiling between the columns", M3().block(-7.6, 7.6, -.05, .9, G + h1 + .9, G + h1 + 1.1)); put("church stone", "upper church ceiling", M3().block(-4.6, 4.6, -.1, .9, H1 + 1.4 + h2 + .7, H1 + 1.4 + h2 + .9))
    m = M3(); m.lathe([(.0, 0), (.5, .1), (.62, .6), (.5, 1.2), (.0, 1.35)], 12); m.V = [(x, y_, z * .35) for x, y_, z in m.V]; put("church stone", "arms of cardinal Mazarin", m, 0, G + h1 + 2.55, 1.35)
    b = Frame(42.7, 57.0, CH.yaw); Y.put("house walls ochre", "bell tower", M3().block(-1.6, 1.6, -1.6, 1.6, 0, 17.5), [b.place()]); Y.put("travertine", "bell tower's mouldings", M3().block(-1.75, 1.75, -1.75, 1.75, 17.5, 17.8).block(-1.75, 1.75, -1.75, 1.75, 21.0, 21.35), [b.place()]); Y.put("house walls ochre", "bell tower's bells storey", [m for m in [M3()] if [m.block(*sorted((sx * 1.0, sx * 1.5)), *sorted((sz * 1.0, sz * 1.5)), 17.8, 21.0) for sx in (-1, 1) for sz in (-1, 1)]][0], [b.place()]); Y.put("bronze", "bell", M3().lathe([(.55, 18.6), (.5, 18.7), (.36, 19.3), (.28, 19.6), (.05, 19.7), (.05, 21.0)], 12), [b.place()]); Y.put("roof tiles", "house roofs", M3().rings([[(s * w, y_, t * w) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, y_ in ((1.85, 21.35), (.05, 22.6))]), [b.place()])


# ---- the houses -------------------------------------------------------------------------------------------------------
def houses(Y):
    old = T.window
    def window(Y_, fr, x, y, w, h, z=-.2, kind="casement"):
        old(Y_, fr, x, y, w, h, z, kind)
        if kind == "casement" and y > 4: [Y.share("shutter", "shutters", (w, h), lambda: M3().block(-w / 4, w / 4, 0, .045, 0, h), fr.place(x + s * (w * .75 + .02), y, .022)) for s in (-1, 1)]
    T.window = window; mid = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    L = [("caffe front", [(-25.63, 12.57), (-24.59, 30.75), (-35.05, 31.86), (-39.94, 17.57), (-38.84, 12.47)], [4.4, 3.7, 3.6, 3.4, 3.0], "house rose", [(-30, 31.3), (-37.5, 24.7), (-39.4, 15), (-32, 12.5)]), ("house at the Via Poli", [(-28.4, 3.2), (-27.6, 12.4), (-38.84, 12.47), (-47, 6), (-48.02, -1.56)], [4.4, 3.8, 3.6, 3.4], "house ochre", [(-33, 12.4), (-43, 9), (-47.5, 2)]),
         ("house of the Via dei Crociferi", [(-31.09, 35.97), (-24.25, 34.74), (-23.17, 34.64), (-23.67, 58.8), (-31.33, 59.19)], [4.4, 3.7, 3.5, 3.3], "house terracotta", [(-23.4, 46.7), (-27.5, 59), (-31.2, 47.5)]), ("narrow house", [(-20.94, 34.46), (-13.44, 33.82), (-14.06, 58.23), (-22.1, 57.81)], [4.4, 3.7, 3.5, 3.3, 3.0], "house ochre", [(-13.8, 46), (-18, 58), (-21.5, 46)]), ("house in the middle", [(-13.40, 33.85), (-12.15, 33.7), (-7.72, 34.64), (-9.0, 42.34), (-8.6, 57.6), (-13.95, 56.6)], [4.4, 3.8, 3.6, 3.4], "house rose", [(-13.7, 45), (-11, 57), (-8.8, 50), (-8.3, 38.5)]),
         ("house facing the fountain", [(-7.62, 34.7), (-2.5, 36.14), (13.51, 43.28), (13.48, 65.53), (-5.48, 62.48), (-8.9, 48.77)], [4.5, 3.9, 3.7, 3.4], "house terracotta", [(4, 64), (-7, 55.6), (-8.3, 41.7), (13.5, 54)]), ("Palazzo Castellani", [(43.89, -10.32), (34.97, -9.74), (32.9, -.84), (29.3, 14.55), (26.95, 24.7), (41.14, 22.8), (42.33, 8.44)], [4.8, 4.2, 3.9, 3.5], "house terracotta", [(34, 23.8), (41.7, 15.6), (43.1, -1), (39.4, -10)]), ("house at the corner", [(26.89, 25.0), (37.0, 23.65), (38.4, 33.1), (24.43, 35.1)], [4.5, 3.8, 3.6, 3.3], "house ochre", [(32, 24.3), (37.7, 28.4), (31.4, 34.1)]),
         ("house beside the church", [(29.7, 42.9), (36.62, 41.25), (44, 39.4), (46, 47), (39.5, 51.0)], [4.5, 3.7, 3.5, 3.2], "house rose", [(45, 43), (43, 49), (34.6, 47)]), ("house of the Vicolo dei Modelli", [(15.2, 94.0), (17.34, 65.3), (18.71, 64.1), (27.6, 69.0), (27.6, 94.0)], [4.2, 3.6, 3.4, 3.2], "house ochre", [(27.6, 81.5), (21, 94)]), ("house over the lane", [(28.0, 69.3), (43.9, 77.8), (43.9, 78.95), (28.0, 78.95)], [4.2, 3.6, 3.4, 3.2], "house rose", [(36, 78.95), (28, 74)])]
    for i, (n, P, st, skin, party) in enumerate(L): house(Y, g0, n, P, st, skin, base="house base", y=G, party=party, bay=2.95, ground="shop" if i in (0, 5, 6, 7) else "window", balconies=False, trim="travertine", pitch=.3, seed=i + 3)
    T.window = old
    # the gelateria in the house facing the fountain: an awning, its sign, a counter window with the tubs behind the glass
    f = along((13.51, 43.28), (-2.5, 36.14))
    Y.put("awning", "gelateria awning", M3().strip([(-2.6, 0), (2.6, 0)], [(-2.6, -.05), (2.6, -.05)], 0, .04).rings([[(-2.6, 0, 0), (2.6, 0, 0), (2.6, -.04, 0), (-2.6, -.04, 0)], [(-2.6, -.75, 1.35), (2.6, -.75, 1.35), (2.6, -.79, 1.35), (-2.6, -.79, 1.35)], [(-2.6, -1.0, 1.35), (2.6, -1.0, 1.35), (2.6, -1.0, 1.32), (-2.6, -1.0, 1.32)]]), [f.place(9.4, 3.6, -.03)], cantilever=True); Y.put("sign", "gelateria sign", M3().block(-1.7, 1.7, 0, .08, 0, .5), [f.place(9.4, 3.72, 0)], cantilever=True); Y.put("letters pale", "sign lettering", lettering("GELATERIA", .3, width=2.7), [f.place(9.4, 3.82, .085)], cantilever=True)
    Y.put("travertine smooth", "gelateria counter", M3().block(-1.5, 1.5, 0, .7, 0, .95), [f.place(9.4, G, .1)]); Y.put("glass", "gelateria's glass", M3().block(-1.45, 1.45, .05, .65, .95, 1.32), [f.place(9.4, G, .1)])
    for i in range(12): Y.share(f"gelato {i % 6}", f"ice cream {i % 6}", 1, lambda: M3().lathe([(.1, 0), (.11, .06), (.07, .15), (0, .18)], 8), f.place(9.4 - 1.25 + .5 * (i % 6), G + .96, .1 + .2 + .28 * (i // 6)))
    for x, z in ((-20.6, 31.0), (-14.0, 31.2), (22.6, 30.4), (11.0, 38.4), (26.0, 20.6), (-24.2, 22.0)): mod("heritage-lamp", SITE, x, G, z, 0, "street")
    for x, z in ((-23.2, 27.6), (21.4, 38.6)): mod("litter-bin", SITE, x, G, z, 0, "street")
    for x, z, t in ((-22.0, 32.2, PI), (-9.0, 32.2, PI), (18.0, 34.0, PI - .5)): mod("bench", SITE, x, G, z, t, "street")
    s = Frame(-24.95, 19.4, PI / 2); [mod("cafe-table", s, x, G, 1.1, 0) for x in (-3, -.8, 1.4)]; [mod("dining-chair", s, x + d, G, 1.1, math.copysign(PI / 2, -d)) for x in (-3, -.8, 1.4) for d in (-.6, .6)]


def build(Y): paving(Y); sunken(Y); church(Y); houses(Y); T.drain(Y)
