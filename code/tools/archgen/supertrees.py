#!/usr/bin/env python3
"""THE SUPERTREE GROVE, Gardens by the Bay, Singapore (Grant Associates with Atelier One, 2012): twelve steel trees and the OCBC Skyway between two of them.
    python3 code/tools/archgen/supertrees.py

THE FRAME: +x EAST, +z SOUTH, y 0 the grove's paving. THE PLAN is OpenStreetMap's ((c) OpenStreetMap contributors, ODbL 1.0): where each tree stands, how high it is and how wide its crown, the skyway's line.
PUBLISHED (gardensbythebay.com.sg): the trees 25 to 50 m high, twelve of the eighteen here; the skyway 128 m long, 22 m up, between two trees of 42 m; the observatory in the crown of the tallest; concrete core, steel
frame, planted panels, crown of rods. ESTIMATED: the trunks' widths, how many rods, the heights of the lesser trees (those mapped), the hangers' places.
NOT BUILT: the other six trees, which stand by the lakes, the restaurant under the tallest, the ground's planting beyond the trees' own beds."""
import math
from aachen_kit import PI, SITE, M3, r4, slab
from monument import add_patterns
from stage import Bars, Sheet, Stage, lift, panel

S = Stage("supertree-grove", "Supertree Grove")
TREES = [  # (x, z, the crown's half width, height)
    (-1.9, -10.1, 15.5, 50), (-24.7, 29.1, 12.5, 42), (23.6, -52.4, 12.5, 42), (-40.3, -49.6, 10.5, 37), (41.5, -16.6, 10.2, 37), (58.6, -37.7, 8.2, 30),
    (-12.2, -64.4, 8.2, 33), (-54.0, -16.6, 8.0, 33), (51.6, 10.9, 7.4, 27), (19.8, 21.2, 7.4, 30), (-32.4, 60.1, 7.8, 36), (50.1, -71.3, 6.6, 25)]
DECK, VIEW, PLAZA = 22.0, 44.0, .12
# the skyway's middle line, as mapped, from the loop round the one tree to the loop round the other
WAY = [(-30.5, 26.1), (-32.5, 21.4), (-34.6, 18.6), (-36.5, 15.6), (-38.1, 12.3), (-40.0, 7.9), (-41.3, 3.4), (-42.2, -2.3), (-42.4, -8.9), (-42.0, -14.9), (-41.3, -18.1), (-40.5, -21.0), (-39.4, -24.4), (-38.2, -27.3), (-36.7, -30.4),
       (-34.5, -34.8), (-32.7, -37.3), (-30.3, -40.9), (-28.4, -43.4), (-27.1, -45.0), (-24.2, -48.3), (-19.9, -52.1), (-17.1, -53.9), (-13.6, -55.7), (-9.6, -57.1), (-5.9, -58.2), (-2.7, -58.9), (.6, -59.1), (4.1, -58.8), (8.5, -57.6), (12.9, -56.4), (17.0, -54.7)]
W, LOOP = .95, 6.1                                                                          # the skyway's half width; its loops' middle line


def girth(R, H, y):
    """the trunk's half width at y: a spreading foot, a waist, the crown's spring"""
    t = y / H; w = .9 + R * .155; return w * (1 + .75 * max(0, 1 - t / .3) ** 2 + .55 * max(0, (t - .5) / .3) ** 2)


def crown(R, H, s):
    """the crown's line from the trunk (s 0) to its rim (s 1): (half width, height)"""
    y0 = .7 * H; r0 = girth(R, H, y0); a = s * PI / 2; return r0 + (R - r0) * (.25 * s + .75 * (1 - math.cos(a))), y0 + (H - y0) * (.3 * s + .7 * math.sin(a))


def tree(k, x, z, R, H, doors=()):
    """`doors` [(floor, bearing)]: a way through the planted skin to the lift in the core"""
    P = lambda r, y, a: (x + r * math.sin(a), y, z + r * math.cos(a)); n = 2 * round(8 + R * .7); U = 2 * PI / n; top = .7 * H
    at_door = lambda a, y: any(abs((a - b + PI) % (2 * PI) - PI) * girth(R, H, y) < 1.02 and f - .2 < y < f + 2.75 for f, b in doors)
    skin = Sheet(); ys = sorted({.5 + (top - .5) * i / 26 for i in range(27)} | {v for f, _ in doors for v in (f, f + 2.6) if f < top}); m = 48; V = 2 * PI / m; ys = [.0] + [y for y in ys if y > .2]
    for y0, y1 in zip(ys, ys[1:]):
        for j in range(m):
            if not at_door((j + .5) * V, (y0 + y1) / 2): skin.quad(P(girth(R, H, y0) - .12, y0, j * V), P(girth(R, H, y0) - .12, y0, (j + 1) * V), P(girth(R, H, y1) - .12, y1, (j + 1) * V), P(girth(R, H, y1) - .12, y1, j * V))
    S.put("planting", "planted trunks", skin, about="the trunks: ferns, bromeliads and climbers on panels over a steel frame, some 160,000 plants" if k == 0 else None)
    rod, fine = Bars(.13), Bars(.075)
    for i in range(n):           # the rods up the trunk, out along the crown, each forking twice
        a = (i + .5) * U; L = [(girth(R, H, y) + .04, y) for y in [.0] + [top * (j + 1) / 9 for j in range(9)]]
        for (r0, y0), (r1, y1) in zip(L, L[1:]):
            cuts = sorted({y0, y1, *[v for f, _ in doors for v in (f - .15, f + 2.7) if y0 < v < y1]})
            for u, v in zip(cuts, cuts[1:]):
                if not at_door(a, (u + v) / 2): rod.line(P(girth(R, H, u) + .04, u, a), P(girth(R, H, v) + .04, v, a))
        C = lambda s, b: P(*crown(R, H, s), b); q = [.18, .36, .52]; rod.line(P(girth(R, H, top) + .04, top, a), *[C(s, a) for s in q])
        for s in (1, -1):
            b = a + s * U / 4; fine.line(C(.52, a), C(.68, b), C(.8, b))
            for e in (1, -1): fine.line(C(.8, b), C(.92, b + e * U / 8), C(1, b + e * U / 8))
    for s in (.36, .52, .68, .8, .92, 1): fine.line(*[P(*crown(R, H, s), j * U / 2) for j in range(2 * n + 1)])
    for j in range(1, 6): fine.line(*[P(girth(R, H, top * j / 6) + .1, top * j / 6, i * U) for i in range(n + 1)]) if not any(f - .2 < top * j / 6 < f + 2.8 for f, _ in doors) else None
    S.put("rods", "crowns' main rods", rod, about="the steel rods that run up the trunk and open into the crown, each forking twice" if k == 0 else None, cantilever=True); S.put("rods", "crowns' fine rods", fine, cantilever=True)
    core = M3(); y = top + 1.2
    if not doors: core.lathe([(.9 + R * .03, 0), (.9 + R * .03, y)], 12, x, z)
    for s in range(n // 2): a = (2 * s + .5) * U; core.beam(P(1.0 if not doors else 1.66, top + .6, a), P(crown(R, H, .36)[0], crown(R, H, .36)[1] - .05, a), .12, .2)
    S.put("concrete", "cores", core, about="the concrete core that carries each tree, its struts to the crown" if k == 0 else None, cantilever=True)
    if doors:                    # what fills the trunk round the shaft, a way left free before the lift's doors
        b = doors[0][1]; fill = M3(); hs = [top * j / 8 for j in range(9)]; fill.rings([[P(c, v, b + .62 + (2 * PI - 1.24) * j / 24) for c, v in [(1.74, 0)] + [(girth(R, H, v) - .3, v) for v in hs] + [(1.74, top)]] for j in range(25)]); S.put("concrete", "trunks' frames", fill)
    if not doors: bed = M3(); r = girth(R, H, 0) + .9; bed.rings([[P(c, v, j * PI / 16) for j in range(32)] for c, v in ((r, 0), (r, .5), (r - .25, .5), (r - .25, .38), (.5, .38))]); S.put("concrete", "beds", bed)
    for f, b in doors:           # the way through: cheeks and a lintel from the shaft to the skin
        d = (math.sin(b), math.cos(b)); e = (d[1], -d[0]); r0, r1 = 1.58, girth(R, H, f) + .1; g = lambda l, s: (x + d[0] * l + e[0] * s, z + d[1] * l + e[1] * s); c = M3(); T = r1 + .25
        for s in (1, -1): panel(c, g(r0 + .12, s * .82), g(T, s * .82), f - .02, f + 2.5, .12)
        panel(c, g(r0 + .02, 0), g(T, 0), f + 2.35, f + 2.5, 1.76); S.put("steel", "ways to the lifts", c, cantilever=True)
        if f > 1: S.put("deck", "lift landings", slab([g(r0 + .06, -.76), g(T, -.76), g(T, .76), g(r0 + .06, .76)], f - .15, f), walked=True, cantilever=True)


def skyway():
    a, b = TREES[1], TREES[2]; deck, rail, post, low, rope = Sheet(), Bars(.06), Bars(.035), Bars(.18), Bars(.045); loops = []
    for (x, z, R, H), end in ((a, WAY[0]), (b, WAY[-1])):
        t0 = math.atan2(end[0] - x, end[1] - z); loops.append((x, z, R, H, t0))
    (x0, z0), (x1, z1) = [(x + LOOP * math.sin(t), z + LOOP * math.cos(t)) for x, z, _, _, t in loops]; L = [(x0, z0), *WAY[1:-1], (x1, z1)]
    def band(P, closed=False, gaps=lambda p, s: False):
        """a strip of walkway along P with a rail on both sides"""
        n = len(P); E = {1: [], -1: []}
        for i, p in enumerate(P):
            u, v = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(0, i - 1)], P[min(n - 1, i + 1)]); k = math.dist(u, v); N = (-(v[1] - u[1]) / k, (v[0] - u[0]) / k); [E[s].append((p[0] + N[0] * W * s, p[1] + N[1] * W * s)) for s in (1, -1)]
        for i in range(n if closed else n - 1):
            j = (i + 1) % n; q = [(*E[s][t][:1], y, E[s][t][1]) for y in (DECK, DECK - .22) for s, t in ((1, i), (1, j), (-1, j), (-1, i))]; deck.quad(*q[:4]); deck.quad(*q[4:])
            for s in (1, -1):
                c, d = E[s][i], E[s][j]; m = ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2); deck.quad((c[0], DECK, c[1]), (d[0], DECK, d[1]), (d[0], DECK - .22, d[1]), (c[0], DECK - .22, c[1])); low.line((c[0], DECK - .12, c[1]), (d[0], DECK - .12, d[1]))
                if gaps(m, s): continue
                l = math.dist(c, d); [rail.line((c[0], DECK + h, c[1]), (d[0], DECK + h, d[1])) for h in (1.15, .12)]
                for w in range(max(1, round(l / .16))): f = w / max(1, round(l / .16)); u = (c[0] + (d[0] - c[0]) * f, c[1] + (d[1] - c[1]) * f); post.line((u[0], DECK, u[1]), (u[0], DECK + 1.15, u[1]))
        return E
    fine = [L[0]]
    for p, q in zip(L, L[1:]): k = max(1, round(math.dist(p, q) / 2.2)); fine += [(p[0] + (q[0] - p[0]) * (i + 1) / k, p[1] + (q[1] - p[1]) * (i + 1) / k) for i in range(k)]
    near = lambda m: min(math.dist(m, q) for q in (fine[0], fine[-1]))
    for x, z, R, H, t0 in loops:
        n = 32; ring = [(x + LOOP * math.sin(t0 + 2 * PI * i / n), z + LOOP * math.cos(t0 + 2 * PI * i / n)) for i in range(n)]; door = t0 + PI; d = (x + math.sin(door) * LOOP, z + math.cos(door) * LOOP)
        out = lambda m: math.hypot(m[0] - x, m[1] - z) > LOOP
        band(ring, True, lambda m, s: near(m) < 1.35 and out(m) or math.dist(m, d) < 1.35 and not out(m)); e = (math.cos(door), -math.sin(door)); g = lambda l, s: (x + math.sin(door) * l + e[0] * s, z + math.cos(door) * l + e[1] * s); T = girth(R, H, DECK) + .2
        S.put("deck", "bridges to the lifts", slab([g(T, -.76), g(LOOP - W + .2, -.76), g(LOOP - W + .2, .76), g(T, .76)], DECK - .2, DECK), walked=True, cantilever=True)
        for s in (1, -1): [rail.line((*g(T, s * .74)[:1], DECK + h, g(T, s * .74)[1]), (g(LOOP - W, s * .74)[0], DECK + h, g(LOOP - W, s * .74)[1])) for h in (1.15, .6, .12)]
        for i in range(0, n, 2): a_ = t0 + 2 * PI * (i + .5) / n; r, y = crown(R, H, .5); rope.line((x + (LOOP + (W if i % 4 else -W)) * math.sin(a_), DECK - .1, z + (LOOP + (W if i % 4 else -W)) * math.cos(a_)), (x + r * math.sin(a_), y, z + r * math.cos(a_)))
    E = band(fine, gaps=lambda m, s: near(m) < .6)
    for i in range(3, len(fine) - 3, 2):        # the hangers: each from the nearest crown's rim
        for s in (1, -1):
            p, q = E[s][i], E[-s][i]; x, z, R, H = min((T for T in TREES if T[3] > 32), key=lambda T: math.dist(p, T[:2]) - T[2] * .6)
            if math.dist(p, (x, z)) > math.dist(q, (x, z)): continue      # (the far side's would cross the walk)
            t = math.atan2(p[0] - x, p[1] - z); r, y = crown(R, H, .8); rope.line((p[0], DECK - .1, p[1]), (x + r * math.sin(t), y, z + r * math.cos(t)))
    S.put("deck", "skyway", deck, walked=True, cantilever=True, about="THE OCBC SKYWAY: 128 m from tree to tree, 22 m over the ground, hung from the crowns"); S.put("yellow", "skyway's beams", low, cantilever=True); S.put("yellow", "skyway's rails", rail, cantilever=True); S.put("yellow", "skyway's balusters", post, cantilever=True); S.put("steel", "skyway's hangers", rope, cantilever=True)
    return [t0 + PI for *_, t0 in loops]


def observatory(x, z, R, H):
    """the deck in the tallest tree's crown"""
    n = 40; r = 7.2; C = [(x + r * math.sin(2 * PI * i / n), z + r * math.cos(2 * PI * i / n)) for i in range(n)]; hole = [(x + 1.7 * math.sin(2 * PI * (i + .5) / 12), z + 1.7 * math.cos(2 * PI * (i + .5) / 12)) for i in range(12)]
    S.put("deck", "observatory", slab(C, VIEW - .35, VIEW, [hole[::-1]]), walked=True, cantilever=True, about="THE OBSERVATORY: the deck in the crown of the tallest tree"); post, rail, beam = Bars(.05), Bars(.07), M3()
    K = [(x + (r - .12) * math.sin(2 * PI * i / 60), z + (r - .12) * math.cos(2 * PI * i / 60)) for i in range(61)]; [rail.line(*[(a, VIEW + h, b) for a, b in K]) for h in (1.2, .8, .42, .1)]; [post.line((a, VIEW - .05, b), (a, VIEW + 1.2, b)) for a, b in K[:-1]]
    for i in range(12): t = 2 * PI * i / 12; d = (math.sin(t), math.cos(t)); beam.beam((x + d[0] * 1.58, VIEW - 3.4, z + d[1] * 1.58), (x + d[0] * (r - .5), VIEW - .4, z + d[1] * (r - .5)), .18, .3)
    S.put("steel", "observatory's rails", rail); S.put("steel", "observatory's posts", post); S.put("steel", "observatory's struts", beam, cantilever=True)
    roof = M3().lathe([(0, VIEW + 2.7), (2.6, VIEW + 2.7), (2.7, VIEW + 2.9), (.3, VIEW + 3.3), (0, VIEW + 3.3)], 24, x, z); S.put("concrete", "lift heads", roof, cantilever=True)


def ground():
    ring = [(x + (g := girth(R, H, 0) + 7.5 + R * .5) * math.sin(2 * PI * i / 24), z + g * math.cos(2 * PI * i / 24)) for x, z, R, H in TREES for i in range(24)]
    from geom import hull
    S.put("paving", "plaza", slab(hull(ring), 0, PLAZA), walked=True, about="the grove's paving")


ground(); D = skyway(); PLANT = {"size": [6.4, 6.4], "res": 1024, "ground": 0, "palette": ["#3f5f2e", "#2f4a24", "#5c7f3a", "#7f9a48", "#a8456a", "#c9854a"], "_about": "the Supertrees' planted skin: ferns and climbers, drifts of bromeliads in red and amber (code/tools/archgen/supertrees.py)",
    "layers": [{"field": "cloud", "colors": [0, 1], "freq": 5, "amount": 1.5}, {"shape": "ellipse", "rx": .22, "ry": .09, "rot": 35, "fill": 2, "vary": .3, "grid": {"n": [17, 15], "offset": .5}, "alpha": .8}, {"shape": "ellipse", "rx": .2, "ry": .08, "rot": -50, "fill": 3, "vary": .3, "grid": {"n": [11, 13], "offset": .4}, "alpha": .7},
               {"shape": "circle", "r": .13, "fill": 4, "vary": .4, "grid": {"n": [7, 5], "offset": .5}, "alpha": .85}, {"shape": "circle", "r": .1, "fill": 5, "vary": .4, "grid": {"n": [5, 7], "offset": .3}, "alpha": .85}, {"field": "speckle", "colors": [1, 2], "grain": .03, "amount": .6, "alpha": .5}]}
if __name__ == "__main__":
    add_patterns("materials", {"supertree planting": PLANT}); DOORS = {1: [(PLAZA, D[0]), (DECK, D[0])], 2: [(PLAZA, D[1]), (DECK, D[1])], 0: [(PLAZA, 0.0)]}
    for k, (x, z, R, H) in enumerate(TREES): tree(k, x, z, R, H, DOORS.get(k, ()))
    for k in (1, 2): x, z, R, H = TREES[k]; lift(S, f"lift {k}", x, z, D[k - 1], [(PLAZA, 3), (DECK, 3)], about="the lifts run in the trees' cores" if k == 1 else None); S.put("concrete", "cores", M3().lathe([(1.72, DECK + 3), (1.6, .7 * H + 1.2)], 12, x, z))
    x, z, R, H = TREES[0]; observatory(x, z, R, H); lift(S, "lift 3", x, z, 0, [(PLAZA, 3), (VIEW, 2.75)], 4); S.first("plaza"); S.after("crowns' main rods", "crowns' fine rods", "skyway's hangers", "bridges to the lifts", "skyway", "skyway's beams", "skyway's rails", "skyway's balusters", "observatory's struts", "observatory", "observatory's posts", "observatory's rails")
    S.write("THE SUPERTREE GROVE, Gardens by the Bay, Singapore (Grant Associates with Atelier One and Atelier Ten, 2012): twelve trees of steel and concrete, 25 to 50 m high, their trunks grown over with ferns, orchids and bromeliads, their crowns open fans of rods that carry solar cells and lights. "
            "Between the two of 42 m the OCBC Skyway hangs 22 m over the ground, a yellow walk 128 m long; lifts in the cores take one up to it, and in the tallest to the deck in its crown. Plan (c) OpenStreetMap contributors, ODbL 1.0. Estimated: the trunks' widths, the number of rods, the lesser trees' heights. Not built: the six other trees by the lakes.",
            {"planting": {"pattern": "materials/supertree planting"}, "rods": ("#8d3f6b", "#7a345c"), "concrete": ("#a5a29b", "#96938c"), "lift": ("#b5b2ab", "#a5a29b"), "steel": ("#8b8f91", "#7c8082"), "deck": ("#9a9b98", "#8b8c89"), "yellow": ("#e0b43a", "#cfa32e"), "paving": {"pattern": "floors/flagstones", "palette": ["#a89d8d", "#9c9181", "#b3a999", "#8a8072"]}},
            era="2012", region="Singapore", railing={"type": "iron"}, signature=["planted trunks", "crowns' main rods", "skyway"])
