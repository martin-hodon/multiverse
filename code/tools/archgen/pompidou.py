#!/usr/bin/env python3
"""THE CENTRE POMPIDOU, Paris (Renzo Piano, Richard Rogers and Gianfranco Franchini, with the engineers Ove Arup & Partners, 1971-77).   python3 code/tools/archgen/pompidou.py

THE FRAME: +z WEST (the piazza, the escalators), +x SOUTH, -z the rue du Renard with the coloured services; y 0 the piazza.
MEASURED (centrepompidou.fr, "Structure et modules"): 166 x 60 m and 42 m high; 14 frames 12.80 m apart, so 13 bays; 28 columns 85 cm thick; 84 beams of 45 m; 168 cast gerberettes 8 m long, hung on the
columns and held down by ties at their outer ends; floors 7 m apart and 45 m wide without a support; St Andrew's crosses two storeys high on the long fronts. The colours: blue for air, green for water, yellow for electricity, red for what
moves people, white for the structure and the big air intakes.
ESTIMATED: the members' thinner parts, the run of every duct (bay by bay a type), how the escalators' landings fall on the bays, the rooms' partitions.
NOT BUILT: the basements, the Forum's sunken floor (it is level here) and its ten metres, the fire stairs, the 6th floor's restaurant, the piazza's fall. The escalators stand still: a stair up and a stair down in their glass tube."""
import math, random
from aachen_kit import PI, SITE, M3, slab, tube
from stage import Bars, Sheet, Stage, climb, Q
from statuary import statue

S = Stage("centre-pompidou", "Centre Pompidou")
B, N = 12.8, 13; X = [-B * N / 2 + B * i for i in range(N + 1)]          # the frames
F = [.15, 7, 14, 21, 28, 35, 42]                                         # the floors, the roof
ZC, ZT, ZI, ZG = 24.0, 30.0, 22.4, 22.9                                  # columns, ties, the beams' ends, the glass
XG = X[-1] - .7                                                          # the glass of the ends
ZE, RE = 27.7, 1.5                                                       # the escalators' tube: its middle, its half width
LAND = [0, 2, 4, 6, 8, 10]                                               # the bays where it lies level, one a floor
LIFT = (X[4] + B / 2, -26.2)
mid = lambda i: X[i] + B / 2
rect = lambda a, c, b, d: [(a, c), (b, c), (b, d), (a, d)]


def structure():
    col = M3().lathe([(.6, 0), (.6, .3), (.425, .34), (.425, 42.6), (.3, 43.0)], 16); S.put("white", "columns", col, [SITE.place(x, 0, s * ZC) for x in X for s in (1, -1)], about="28 hollow columns of spun steel, filled with water against fire")
    g = M3(); g.rings([[(a * w, y, z) for a, y in ((-1, hi), (1, hi), (1, lo), (-1, lo))] for z, w, hi, lo in ((ZI - .3, .2, -.6, -1.5), (ZC - .7, .34, -.5, -1.8), (ZC, .5, -.45, -1.95), (ZC + .7, .34, -.5, -1.8), (ZT - .5, .17, -.9, -1.35), (ZT + .25, .17, -.95, -1.3))]); g.lathe([(.66, -2.05), (.66, -.4)], 16, 0, ZC)
    at = [SITE.place(x, y, 0, 0 if s > 0 else PI) for x in X for y in F[1:] for s in (1, -1)]; S.put("white", "gerberettes", g, at, about="the gerberettes: ten-tonne castings that rock on the columns, the floor beam hung at their short end, a tie at the long one")
    t = M3(); n = 7; e = 2 * ZI / n; hi, lo = -.5, -2.75
    for s in (.28, -.28): tube(t, [(s, hi, -ZI), (s, hi, ZI)], .21, 6, up=(0, 1, 0))
    tube(t, [(0, lo, -ZI + e / 2), (0, lo, ZI - e / 2)], .16, 6)
    for i in range(n): a = -ZI + e * i; tube(t, [(0, hi, a), (0, lo, a + e / 2)], .1, 5); tube(t, [(0, lo, a + e / 2), (0, hi, a + e)], .1, 5)
    S.put("white", "floor beams", t, [SITE.place(x, y, 0) for x in X for y in F[1:]], about="the lattice beams, 45 m from side to side, no column inside")
    r = Bars(.2); [r.line((x, 0, s * ZT), (x, F[-1] - .9, s * ZT)) for x in X for s in (1, -1)]; S.put("white", "ties", r)
    h = M3(); tube(h, [(-B / 2, 0, 0), (B / 2, 0, 0)], .16, 8); S.put("white", "outer struts", h, [SITE.place(mid(i), y - 1.1, s * ZT) for i in range(N) for y in F[1:] for s in (1, -1)])
    k = Bars(.07)
    for i in range(N):
        for s in (1, -1):
            for a, b in ((.3, 13), (13, 27), (27, 41)): a += .0 if a < 1 else -.1; b -= .1; k.line((X[i], a, s * (ZT + .12)), (X[i + 1], b, s * (ZT + .12))); k.line((X[i + 1], a, s * (ZT + .2)), (X[i], b, s * (ZT + .2)))
    for s in (1, -1):
        for y, v in zip([.2] + F[1:-1], F[1:]):
            for a, b in ((-ZC, 0), (0, ZC)): k.line((s * X[-1], y, a), (s * X[-1], v - 2.75, b)); k.line((s * X[-1], y, b), (s * X[-1], v - 2.75, a))
    S.put("white", "crosses", k, about="St Andrew's crosses of thin rods, two storeys to each")


def floors():
    hole = rect(-B, -9, B, 9)
    S.put("plaza", "forecourt", slab(rect(X[0] - 6, ZT + 2.0, X[-1] + 6, ZT + 42), -.1, .06), walked=True, about="the piazza before it"); S.put("plaza", "footing", slab(rect(X[0] - 1.5, -ZT - 1.5, X[-1] + 1.5, ZT + 1.98), -.1, .07), walked=True)
    for k, y in enumerate(F): S.put("roof" if k == 6 else "ground floor" if k == 0 else "floor", f"level {k + 1}" if k < 6 else "roof deck", slab(rect(-XG - .1, -ZG - .2, XG + .1, ZG + .2), y - (.14 if k == 0 else .3), y, [hole] if k == 1 else []), **({"walked": True} if k < 6 else {}))
    r = M3(); c = [(-B, -9), (B, -9), (B, 9), (-B, 9)]; runs = [[(*p[:1], F[1], p[1]) for p in (a, b)] for a, b in zip([(-B - .05, -9.05), (B + .05, -9.05), (B + .05, 9.05), (-B - .05, 9.05)], [(B + .05, -9.05), (B + .05, 9.05), (-B - .05, 9.05), (-B - .05, -9.05)])]; rail(runs, "forum railing")
    S.air("the building", rect(-XG, -ZG, XG, ZG), 0, F[-1] - .3)
    for k in range(1, 6):      # the outer galleries towards the piazza, open to the escalators' landings
        S.put("grating", f"west gallery {k + 1}", slab(rect(-XG - .1, ZG + .2, XG + .1, ZE - RE), F[k] - .2, F[k]), walked=True); a, b = mid(LAND[k]) - 3, mid(LAND[k]) + 3; z = ZE - RE - .06
        rail([[(-XG, F[k], ZG + .3), (-XG, F[k], z), (a, F[k], z)], [(b, F[k], z), (XG, F[k], z), (XG, F[k], ZG + .3)]], "galleries' railings")


def rail(runs, name):
    b = Bars(.05); p = Bars(.03)
    for q in runs:
        for u, v in zip(q, q[1:]):
            [b.line((u[0], u[1] + h, u[2]), (v[0], v[1] + h, v[2])) for h in (1.05, .7, .38, .1)]; n = max(1, round(math.dist(u, v) / 1.6)); [p.line((u[0] + (v[0] - u[0]) * i / n, u[1], u[2] + (v[2] - u[2]) * i / n), (u[0] + (v[0] - u[0]) * i / n, u[1] + 1.05, u[2] + (v[2] - u[2]) * i / n)) for i in range(n + 1)]
    S.put("grey", name, b); S.put("grey", name + "' posts", p)


DOORS = {(0, 1): [(mid(i) + d, 2.2) for i in (4, 5, 7, 8) for d in (-1.6, 1.6)], (0, -1): [(mid(2), 2.2), (mid(10), 2.2), (LIFT[0], 1.6)], **{(k, 1): [(mid(LAND[k]) + d, 2.2) for d in (-1.6, 1.6)] for k in range(1, 6)}, **{(k, -1): [(LIFT[0], 1.6)] for k in range(1, 6)}}
def glass():
    g, m = Sheet(), Bars(.09, .14)
    for k in range(6):
        y0, y1 = F[k], F[k + 1] - .3
        for s in (1, -1):
            z = s * ZG; gaps = sorted(DOORS.get((k, s), ())); u = -XG
            for c, w in [*gaps, (XG, 0)]: g.quad((u, y0, z), (c - w / 2, y0, z), (c - w / 2, y1, z), (u, y1, z)); w and g.quad((c - w / 2, y0 + 2.7, z), (c + w / 2, y0 + 2.7, z), (c + w / 2, y1, z), (c - w / 2, y1, z)); u = c + w / 2
            for c, w in gaps: S.door(c, y0, z, 0 if s > 0 else PI, w, 2.6); [m.line((c + d * w / 2, y0, z), (c + d * w / 2, y0 + 2.7, z)) for d in (1, -1)]; m.line((c - w / 2, y0 + 2.7, z), (c + w / 2, y0 + 2.7, z))
            for i in range(round(2 * XG / 1.6) + 1):
                u = -XG + 2 * XG * i / round(2 * XG / 1.6); any(abs(u - c) < w / 2 + .05 for c, w in gaps) and m.line((u, y0 + 2.7, z), (u, y1, z)) or any(abs(u - c) < w / 2 + .05 for c, w in gaps) or m.line((u, y0, z), (u, y1, z))
            m.line((-XG, y1 - .07, z), (XG, y1 - .07, z)); x = s * XG; g.quad((x, y0, -ZG), (x, y0, ZG), (x, y1, ZG), (x, y1, -ZG)); [m.line((x, y0, v), (x, y1, v)) for v in (-ZG + 2 * ZG * i / 28 for i in range(29))]; m.line((x, y1 - .07, -ZG), (x, y1 - .07, ZG))
    S.put("glass", "glass walls", g); S.put("grey", "glass walls' frames", m)
    p = Sheet()      # (behind the services a good part of the wall is closed)
    for i in range(N):
        if i == 4: continue
        for k in range(1, 6): p.quad((X[i] + .9, F[k] + .02, -ZG + .08), (X[i + 1] - .9, F[k] + .02, -ZG + .08), (X[i + 1] - .9, F[k] + 3.0, -ZG + .08), (X[i] + .9, F[k] + 3.0, -ZG + .08))
    S.put("panel", "east wall's panels", p)


def caterpillar():
    """the escalators in their tube of glass, a flight to every floor, climbing across the front; red beneath"""
    T = [(mid(0) - 2, F[0])]
    for k in range(5): i = LAND[k] + 1; T += [(X[i] + .4, F[k]), (X[i] + 12.4, F[k + 1])]
    T.append((mid(LAND[5]) + 5.6, F[5])); red, gl, hoop, mid_ = Sheet(), Sheet(), M3(), M3(); n = 10
    arch_ = lambda x, y: [(x, y + .25, ZE - RE)] + [(x, y + 1.3 + RE * math.sin(PI * j / n), ZE - RE * math.cos(PI * j / n)) for j in range(n + 1)] + [(x, y + .25, ZE + RE)]
    tray = lambda x, y: [(x, y + .25, ZE + RE), (x, y - .2, ZE + RE), (x, y - .6, ZE + RE * .75), (x, y - .6, ZE - RE * .75), (x, y - .2, ZE - RE), (x, y + .25, ZE - RE)]
    for q, ((x0, y0), (x1, y1)) in enumerate(zip(T, T[1:])):
        flat = abs(y0 - y1) < .01; cuts = [(x0, y0), (x1, y1)]
        if flat and q: c = mid(LAND[q // 2]); cuts = [(x0, y0), (c - 3, y0), (c + 3, y0), (x1, y1)]
        for w, (a, b) in enumerate(zip(cuts, cuts[1:])):
            A, C = arch_(*a), arch_(*b); gap = flat and q and w == 1
            for j in range(len(A) - 1): (gap and j < 2) or gl.quad(A[j], C[j], C[j + 1], A[j + 1])
            A, C = tray(*a), tray(*b); [red.quad(A[j], C[j], C[j + 1], A[j + 1]) for j in range(5) if not (gap and j == 4)]
        k = max(1, round((x1 - x0) / 1.6))
        for v in range(k + (q == len(T) - 2)): t = v / k; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t; A = arch_(x, y); c = mid(LAND[q // 2]); A = [p for p in A if not (flat and q and abs(x - c) < 2.9 and p[2] < ZE - RE + .2 and p[1] < y + 1.4)]; tube(hoop, A, .045, 4, up=(1, 0, 0))
        if flat and q: S.put("grating", f"escalators' landing {q // 2 + 1}", slab(rect(x0 - .02, ZE - RE, x1 + .02, ZE + RE), y0 - .15, y0), walked=True)
        if not flat: mid_.rings([[(x, y + v, ZE + u) for u, v in ((-.07, -.1), (.07, -.1), (.07, 1.0), (-.07, 1.0))] for x, y in ((x0 + .3, y0 + .15), (x1, y1 + .1))]); [climb(S, "steps", nm, (x0, ZE + s * .7), (1, 0), 1.14, y0, y1, 40, .3, "the escalators, one up and one down, here as stairs" if (q, s) == (1, 1) else None, railing=False) for s, nm in ((1, "escalators up"), (-1, "escalators down"))]
    A = tray(*T[-1]); red.poly(A); gl.poly(arch_(*T[-1])); S.put("red", "escalators' red trough", red, about="the caterpillar's red underside"); S.put("tube glass", "escalators' glass tube", gl); S.put("grey", "escalators' hoops", hoop); S.put("dark", "escalators' balustrades", mid_)
    S.put("plaza", "escalators' first landing", slab(rect(T[0][0], ZE - RE, T[1][0] + .02, ZE + RE), .02, F[0]), walked=True)


def services():
    """the east front: every pipe outside, each kind in its colour"""
    R = random.Random(1977); up = (1, 0, 0); blue, green, yellow, red, collar = M3(), M3(), M3(), M3(), M3(); top = F[-1] + 1.6
    def duct(x, z, r, y0, y1, k=14): tube(blue, [(x, y0, z), (x, y1, z)], r, k, up=up); [tube(collar, [(x, y, z), (x, y + .12, z)], r + .05, k, up=up) for y in range(int(y0) + 3, int(y1), 7)]
    def elbow(m, x, z, r, y, to, k=10): a = .9 * r + .15; tube(m, [(x, y - 1.6, z), (x, y - a, z), (x, y - .3 * a, z + .3 * a), (x, y, z + a), (x, y, to)], r, k, up=up)
    for i in range(N):
        c = mid(i); kind = "RWBBGBYBBRBWB"[i]
        if i == 4: kind = "R"
        if kind in "BWG":
            for j, (d, r) in enumerate(((-4.1, .85), (-1.4, 1.05), (1.6, 1.05), (4.2, .75)) if kind != "G" else ((-4.0, .8), (3.9, .8))):
                z = -27.0 - .5 * (j % 2); low = .07 if (i + j) % 3 else F[1 + (i + j) % 2] + 4.9; duct(c + d, z, r, low, top - j * .4); low < 1 or tube(blue, [(c + d, low, z), (c + d, low - .9 * r, z + .4 * r), (c + d, low - 1.3 * r, z + 1.3 * r), (c + d, low - 1.3 * r, -ZG + .1)], r, 14, up=up); tube(blue, [(c + d, top - j * .4, z), (c + d, top + .9, z + .4), (c + d, top + 1.2, z + 1.6), (c + d, top + 1.2, -17 + 2 * j)], r, 14, up=up)
                for k in range(1 + j % 2, 6, 2): elbow(blue, c + d, z + r * .6, .42, F[k] + 4.9, -ZG + .1)
        if kind in "GW":
            for j in range(5 if kind == "G" else 2): x = c - 1.7 + .8 * j; tube(green, [(x, .07, -28.3), (x, top + .4, -28.3), (x, top + .8, -27.6), (x, top + .8, -14)], .26, 8, up=up); [tube(green, [(x, F[k] + 4.2 + .1 * j, -28.3), (x, F[k] + 4.2 + .1 * j, -ZG + .1)], .15, 6, up=up) for k in range(1, 6) if (k + j) % 2]
        if kind == "Y":
            for j in range(4): x = c - 3.6 + 2.4 * j; yellow.block(x - .55, x + .55, -28.2, -27.6, .07, F[-1] + .6); [yellow.block(x - .4, x + .4, -27.6, -ZG + .1, F[k] + 3.6, F[k] + 4.1) for k in range(1, 6)]
        for k in range(1, 6):      # (what runs along the front from bay to bay)
            if kind != "R" and i + 1 < N and i != 3: y = F[k] + 5.35; tube(green, [(X[i] - 1, y, -25.35), (X[i + 1] + 1, y, -25.35)], .17, 6, up=(0, 1, 0)); yellow.block(X[i] - 1, X[i + 1] + 1, -24.95, -24.65, y - .6, y - .45)
    lift_towers(red, [(0, 2), (9, 2), (4, 1)])
    S.put("blue", "air ducts", blue, about="blue for air"); S.put("green", "water pipes", green, about="green for water"); S.put("yellow", "cable trays", yellow, about="yellow for electricity", cantilever=True); S.put("grey", "ducts' collars", collar); S.put("red", "lift towers", red, about="red for what moves people and goods")


def lift_towers(red, where):
    """steel shafts faced in red; the one at the fifth bay runs, with a bridge to every floor"""
    for i, n in where:
        for j in range(n):
            x = mid(i) + (j - (n - 1) / 2) * 4.4; real = i == 4; zc = LIFT[1]; h = F[5] + 4.2 if real else F[-1] + .5; W, D = 1.15, 1.2
            for s in (1, -1): red.block(*sorted((x + s * W, x + s * (W + .15))), zc - D - .15, zc + D + .15, .07, h)
            red.block(x - W, x + W, zc - D - .15, zc - D, .07, h); red.block(x - W, x + W, zc - D, zc + D, h - .1, h); z0, z1 = zc + D, zc + D + .15
            if not real: red.block(x - W, x + W, z0, z1, .07, h); [red.block(x - W - .25, x + W + .25, zc - D - .3, zc + D + .2, y - .5, y - .2) for y in F[1:]]; continue
            for a in (-1, 1): red.block(*sorted((x + a * .4, x + a * W)), z0, z1, .07, h)
            [red.block(x - .4, x + .4, z0, z1, y + 2.15, (F[k + 1] if k < 5 else h)) for k, y in enumerate(F[:6])]
            for k, y in enumerate(F[:6]):
                S.put("grating", f"lift bridge {k + 1}", slab(rect(x - 1.3, z1, x + 1.3, -ZG - .2), y - (.14 if k == 0 else .2), y), walked=True)
                if k: rail([[(x + s * 1.25, y, z1 + .02), (x + s * 1.25, y, -ZG - .25)] for s in (1, -1)], f"lift bridge railings {k + 1}")
            S.part("lift", {"type": "marker", "role": "elevator", "at": [[round(x, 3), F[0], zc, round(-Q, 4)]], "data": {"ys": F[:6], "door": D, "wall": .15, "shaft": [-D, D, -W, W], "speed": 2}}, "the lift (elevators.js)")


def roofscape():
    y = F[-1]; w = M3()
    for x in (X[3], X[4] + 3, X[9] - 3, X[10]): w.block(x - 3.4, x + 3.4, -4, 4, y, y + 4.2); w.lathe([(2.9, y + 4.2), (2.7, y + 4.6), (2.7, y + 6.2), (3.0, y + 6.4)], 20, x, 0)
    S.put("white", "cooling towers", w, about="the four cooling towers on the roof, white since 1974, when a president disliked them blue"); b = M3()
    for i in (1, 2, 5, 6, 7, 11): b.block(mid(i) - 4.5, mid(i) + 4.5, -17.5, -9.5, y, y + 3.6); tube(b, [(mid(i), y + 2.0, -9.5), (mid(i), y + 2.0, 6)], .8, 10, up=(1, 0, 0)); tube(b, [(mid(i), y + 2.0, 6), (mid(i), y - .1, 6.01)], .8, 10, up=(1, 0, 0))
    S.put("blue", "air handling plant", b); e = M3(); [e.block(-XG - .1, XG + .1, *sorted((s * (ZG + .05), s * (ZG + .2))), y, y + .6) for s in (1, -1)]; [e.block(*sorted((s * (XG - .05), s * (XG + .1))), -ZG - .05, ZG + .05, y, y + .6) for s in (1, -1)]; S.put("white", "roof's edge", e)
    p = M3()
    for x, z, h, r in ((52, 48, 5.2, 1.5), (59, 50, 7.0, 1.5), (66, 47, 5.8, 1.5), (74, 52, 4.4, 1.2)): tube(p, [(x, .06, z), (x, h - 2, z), (x, h - .9, z + .25), (x, h - .1, z + 1.1), (x, h, z + 2.1)], [r, r, r, r, r * 1.35], 18, up=(1, 0, 0))
    S.put("white", "air intakes", p, about="the white periscopes on the piazza: the air intakes of the halls below")


def inside():
    """the Forum, the library on levels 2 and 3, the museum above: open floors, white partitions, paintings"""
    S.first("footing", "columns", "gerberettes", "floor beams"); S.after("escalators' balustrades", "ceilings' ducts", "ceilings' lights", "museum's partitions", "paintings in", "sculptures' plinths"); R = random.Random(71); pipe = M3()
    for z, r in ((-12, .45), (0, .55), (12, .45)): tube(pipe, [(-XG + .5, 0, z + 1.6), (XG - .5, 0, z + 1.6)], r, 10); [pipe.block(mid(i) - .03, mid(i) + .03, z + 1.57, z + 1.63, 0, 1.46) for i in range(N)]
    S.put("silver", "ceilings' ducts", pipe, [SITE.place(0, y - 1.75, 0) for y in F[1:]]); lamps = M3(); [lamps.block(-XG + 1, XG - 1, z - .08, z + .08, -3.02, -2.95) for z in (-16, -8, 8, 16)]; [lamps.block(x - .02, x + .02, z - .02, z + .02, -2.96, -.29) for z in (-16, -8, 8, 16) for x in X[1:-1]]; S.put("lamp", "ceilings' lights", lamps, [SITE.place(0, y, 0) for y in F[1:]])
    wall = M3(); wall.block(-4.6, 4.6, -.15, .15, 0, 3.6); hue = {k: Sheet() for k in ("red", "blue", "yellow", "dark", "canvas", "green")}; places = []
    for k in (3, 4, 5):
        for i in range(N):
            for z in (-14, -5, 5, 14):
                if (i + k + z) % 3 == 0 or (i == LAND[k] and z > 10): continue
                places.append(SITE.place(mid(i), F[k], z))
                for s in (1, -1):
                    w, h = R.uniform(1.6, 3.2), R.uniform(1.3, 2.2); u = mid(i) + R.uniform(-2, 2); y = F[k] + 1.75; box = [(u - w / 2, y - h / 2, u + w / 2, y + h / 2)]
                    for _ in range(4):
                        a, b, c, d = box.pop(R.randrange(len(box))); t = R.uniform(.3, .7); box += [(a, b, a + (c - a) * t, d), (a + (c - a) * t, b, c, d)] if c - a > d - b else [(a, b, c, b + (d - b) * t), (a, b + (d - b) * t, c, d)]
                    for a, b, c, d in box: hue[R.choice(("red", "blue", "yellow", "canvas", "canvas", "dark", "green"))].quad(*[(p, q, z + s * .17) for p, q in ((a + .02, b + .02), (c - .02, b + .02), (c - .02, d - .02), (a + .02, d - .02))]); hue["dark"].quad(*[(p, q, z + s * .163) for p, q in ((a, b), (c, b), (c, d), (a, d))])
    S.put("partition", "museum's partitions", wall, places); [S.put(r, f"paintings in {r}", m) for r, m in hue.items()]
    shelf = [(mid(i) + d, F[k], z, 0) for k in (1, 2) for i in (0, 1, 2, 3, 9, 10, 11, 12) for z in (-17, -13, 13) for d in (-3, -1.5, 0, 1.5, 3) if not (k == 2 and i in (4, 3) and z > 0) and not (k == 1 and i == 2 and z > 0)]
    S.item("library's shelves", "furniture/bookcase", shelf); S.item("library's tables", "furniture/trestle-table", [(mid(i), F[k], z, 0) for k in (1, 2) for i in (0, 1, 2, 3, 9, 10, 11, 12) for z in (-5, 0, 5)]); S.item("library's stools", "furniture/stool", [(mid(i) + d, F[k], z + e, 0) for k in (1, 2) for i in (0, 1, 2, 3, 9, 10, 11, 12) for z in (-5, 0, 5) for d in (-.5, .5) for e in (.8, -.8)])
    S.item("benches", "furniture/bench", [(mid(i), F[k], 0, 0) for k in (3, 4, 5) for i in range(1, N, 2)]); d = M3(); d.block(-6, 6, -.6, .6, F[0], 1.15); d.block(-6.1, 6.1, -.7, .7, 1.15, 1.22); S.put("red", "forum's desk", d, [SITE.place(0, 0, -14)])
    p = M3(); p.block(-.6, .6, -.6, .6, 0, .9); P = [(mid(6) + 4, F[3], 9), (mid(3), F[4], 9), (mid(9), F[4], -9), (mid(4), F[5], 9)]; S.put("partition", "sculptures' plinths", p, [SITE.place(*q) for q in P])
    for k, (x, y, z) in enumerate(P): S.part(f"sculpture {k + 1}", statue((x, y + .9, z), kind="woman" if k % 2 else "man", pose=("stand", "contrapposto")[k % 2], style="greek", stone="bronze", seed=700 + k, face=0))


METAL = lambda a, b: {"pattern": "materials/metal", "palette": [a, b, a, b]}; CLEAR = lambda o, *c: {"pattern": "materials/paint", "palette": list(c), "opacity": o, "moss": False}
PAINT = {"white": ("#eef0ee", "#d3d8d8"), "grey": ("#a8aeb0", "#8f9598"), "dark": ("#2c2f32", "#232629"), "silver": METAL("#c6ccd0", "#aeb5ba"), "blue": ("#1f6cb4", "#195a97"), "green": ("#2e8b4f", "#257342"), "yellow": ("#eebd2c", "#d3a522"), "red": ("#cf2f2a", "#af2622"), "canvas": ("#efe9da", "#dcd5c3"), "partition": ("#f4f3ef", "#e4e2dc"), "lamp": ("#fbf7e6", "#f0ead2"),
         "plaza": {"pattern": "floors/sampietrini", "palette": ["#b9b4a8", "#aaa59a", "#c6c1b5", "#98938a"]}, "ground floor": {"pattern": "floors/flagstones", "palette": ["#b6b6b2", "#aaaaa6", "#c2c2be", "#9a9a96"]}, "floor": {"pattern": "timber/boards", "palette": "birch"}, "grating": ("#8d9396", "#767c80"), "steps": ("#6f7579", "#565c60"), "roof": ("#b4b2aa", "#a09e96"), "panel": ("#d9dcdb", "#c3c8c8"),
         "glass": CLEAR(.24, "#9fb9c2", "#8fabb5", "#b1c8cf", "#809ba5"), "tube glass": CLEAR(.3, "#bcd0d6", "#a9c0c7", "#cfdfe3", "#98b0b8")}
ABOUT = ("THE CENTRE POMPIDOU, Paris, opened in 1977: a museum and library turned inside out so that its floors stay free. Fourteen steel frames carry six floors 45 m wide on castings that rock on the columns; on the street side every duct and pipe hangs outside in the colour of what it carries, "
         "blue air, green water, yellow current, red lifts; on the piazza the escalators climb across the front in a glass tube. Up the tube, out on the galleries, through the library and the museum one can walk. Measures and what is estimated: code/tools/archgen/pompidou.py")

if __name__ == "__main__":
    structure(); floors(); glass(); caterpillar(); services(); roofscape(); inside()
    S.write(ABOUT, PAINT, ("#eef0ee", "#d3d8d8"), look={"style": "shopfront"}, rules=[{"parts": ["level 2", "level 3", "level 4", "level 5", "level 6", "roof deck"], "surface": "ceiling", "color": "#c9cccb", "accent": "#b9bdbc", "pat": "plain"}], era="1977", region="France", railing={"type": "iron"}, signature=["escalators' glass tube", "gerberettes", "air ducts", "lift towers"])
