#!/usr/bin/env python3
"""THE JET D'EAU, Geneva (1891; its present height since 1951), with the jetty one walks out to it on.   python3 code/tools/archgen/jet_deau.py

THE FRAME: the nozzle on the origin, +x EAST, +z SOUTH, y 0 the lake. THE PLAN is OpenStreetMap's ((c) OpenStreetMap contributors, ODbL 1.0): the jetty's two legs and its round head, the timber walk along it, the
stone footbridge and the movable one (2016) beside it, the landing at the quay. PUBLISHED: the jet 140 m high, 500 litres a second, leaving a nozzle 10 cm wide at 200 km/h, some seven tonnes of water in the air.
ESTIMATED: every height over the lake, the railings, the light on the jetty's head, the platform's fittings. NOT BUILT: the quay and its gardens, the pumps under the platform, the floodlights of the shore."""
import math
from aachen_kit import PI, SITE, M3, cut, r4, slab
from stage import Bars, Sheet, Stage, climb
from waters import flow

S = Stage("jet-deau", "Jet d'Eau, Geneva")
TOP, WALK, HUMP, W = 1.92, 1.2, 2.88, 2.6                       # the jetty's top, the timber walk, the footbridge; the jetty's half width
A, B = (13.5, 2.6), (91.0, 118.2); K = math.dist(A, B); D = ((B[0] - A[0]) / K, (B[1] - A[1]) / K); N = (-D[1], D[0])   # the long leg: along, and to its west
G = lambda l, s=0: (A[0] + D[0] * l + N[0] * s, A[1] + D[1] * l + N[1] * s)
L0, L1, L2 = K, K + 8.2, K + 56                                 # the leg's end, the gap's far side, the quay
HEAD, NORTH = (5.6, -66.0), (9.6, -4.2)


def outline(d=0):
    """the jetty's edge, `d` further out: the long leg, the short one, the round head"""
    w = W + d; e = math.atan2(HEAD[1] - NORTH[1], HEAD[0] - NORTH[0]); n = (-math.sin(e), math.cos(e)); R = 4.3 + d     # (n: to the east of the short leg, as it runs north)
    line = lambda p, s: (p[0] + n[0] * s, p[1] + n[1] * s); t0 = math.asin(w / R)
    def meet(s):   # where the two legs' edges cross
        p, q = G(0, -s), line(NORTH, s); det = D[0] * math.sin(e) - D[1] * math.cos(e); u = ((q[0] - p[0]) * math.sin(e) - (q[1] - p[1]) * math.cos(e)) / det; return (p[0] + D[0] * u, p[1] + D[1] * u)
    arc = [(HEAD[0] + R * math.cos(e + PI - t0 - (2 * PI - 2 * t0) * i / 20), HEAD[1] + R * math.sin(e + PI - t0 - (2 * PI - 2 * t0) * i / 20)) for i in range(21)]
    if math.dist(arc[0], line(HEAD, w)) > math.dist(arc[-1], line(HEAD, w)): arc = arc[::-1]
    return [G(L0 + d, -w), meet(w), *arc, meet(-w), G(L0 + d, w)]


def mole():
    up = outline(); m = Sheet(); R = [[(x, y, z) for x, z in outline(d)] for d, y in ((1.5, -.6), (.25, 1.5), (.25, 1.62), (-.3, 1.62))]; n = len(up)
    for a, b in zip(R, R[1:]): [m.quad(a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]) for i in range(n)]
    S.put("rubble", "jetty's stones", m, about="the jetty of the Eaux-Vives, a breakwater of the harbour: battered stone under a paved walk")
    S.put("paving", "jetty's walk", slab(up, 1.62, TOP), walked=True)
    m = M3(); q = lambda l, d: [(*G(l, s * (W + d)),) for s in (1, -1)]; P = lambda d: [*q(L1 - d, d), *q(L2, d)[::-1]]
    m.rings([[(x, y, z) for x, z in P(d)] for d, y in ((1.5, -.6), (.25, 1.5), (.25, 1.62))]); S.put("rubble", "landing's stones", m); S.put("paving", "landing's walk", slab(P(0), 1.62, TOP), walked=True)
    S.put("paving", "quay", slab([G(L2 - .02, 16), G(L2 - .02, -16), G(L2 + 9, -16), G(L2 + 9, 16)], -.3, TOP - .004), walked=True, about="a piece of the quay, where the jetty begins")
    climb(S, "paving", "quay's steps", G(L2 + 9 + 12 * .34), (-D[0], -D[1]), 8, 0, TOP - .004, 12, .34, soffit=0)


def bridges():
    """the stone hump and the movable walkway beside it over the boats' way"""
    for s, l in ((1, L0), (-1, L1)):
        f = G(l - s * 6 * .32 + s * .6, -.9); climb(S, "paving", "footbridge's steps", f, (D[0] * s, D[1] * s), 2.2, TOP, HUMP, 6, .32, soffit=0, railing=False)
    a, b = L0 + .6, L1 - .6; n = 12; arch = [(a + (b - a) * i / n, -.1 + 2.5 * math.sin(PI * i / n) ** .6) for i in range(n + 1)]; m = M3(); P = [(a - .9, 1.5), (a - .9, HUMP - .01), (b + .9, HUMP - .01), (b + .9, 1.5)]
    m.strip([(l, HUMP - .12) for l, _ in arch], [(l, min(y, HUMP - .4)) for l, y in arch], -1.1, 1.1); m.V = [(G(x, z - .9)[0], y, G(x, z - .9)[1]) for x, y, z in m.V]; m.F = [t[::-1] for t in m.F] if (G(1, 0)[0] - A[0]) * (G(0, 1)[1] - A[1]) - (G(1, 0)[1] - A[1]) * (G(0, 1)[0] - A[0]) < 0 else m.F
    S.put("rubble", "footbridge's arch", m, about="the old stone footbridge: boats pass under it", cantilever=True); S.put("paving", "footbridge's walk", slab([G(a, -2.0), G(b, -2.0), G(b, .2), G(a, .2)], HUMP - .12, HUMP), walked=True, cantilever=True)
    S.put("steel", "movable walkway", slab([G(L0 - .8, .75), G(L1 + .8, .75), G(L1 + .8, 2.35), G(L0 - .8, 2.35)], TOP, TOP + .09), walked=True, cantilever=True, about="the movable walkway of 2016, which slides open for the boats, for those who cannot climb the steps")
    r = Bars(.05); v = lambda l, s, y: (G(l, s)[0], y, G(l, s)[1])
    for s in (-1.93, .13): fence([G(L0 - 1.3, s), G(L0 + .6, s), G(L1 - .6, s), G(L1 + 1.3, s)], [TOP, HUMP, HUMP, TOP], r)
    for s in (.82, 2.28): fence([G(L0 - .7, s), G(L1 + .7, s)], [TOP + .09] * 2, r)
    S.put("rail", "footbridges' railings", r)


def fence(P, Y, m, h=1.05, step=1.6, rails=(1.0, .55)):
    """posts and rails along points at the heights Y"""
    for (a, y0), (b, y1) in zip(zip(P, Y), list(zip(P, Y))[1:]):
        k = max(1, round(math.dist(a, b) / step)); [m.line((a[0], y0 + h * f, a[1]), (b[0], y1 + h * f, b[1])) for f in rails]
        for i in range(k + 1): f = i / k; x, z, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, y0 + (y1 - y0) * f; m.line((x, y, z), (x, y + h, z))


def timber():
    """the walk of planks along the lake side, a step down from the stones"""
    s0, s1, a, b = -W - .27, -W - 2.6, 14.0, K - 8; deck = M3(); beam, pile = M3(), M3(); n = round((b - a) / .2); v = lambda l, s, y: (G(l, s)[0], y, G(l, s)[1])
    S.put("planks", "timber walk", slab([G(a, s0), G(b, s0), G(b, s1), G(a, s1)], WALK - .08, WALK), walked=True, cantilever=True, about="the timber walk along the jetty's lake side")
    for s in (s0 - .25, s1 + .2): beam.beam(v(a + .02, s, WALK - .2), v(b - .02, s, WALK - .2), .16, .24)
    for i in range(25): l = a + .4 + (b - a - .8) * i / 24; pile.lathe([(.13, -.6), (.13, WALK - .32)], 8, *G(l, s1 + .2)); beam.beam(v(l, s0 + .2, WALK - .4), v(l, s1, WALK - .4), .16, .18)
    S.put("timber", "timber walk's beams", beam, cantilever=True); S.put("timber", "timber walk's piles", pile)
    for l, s in ((a, 1), (b, -1)):    # the steps at its ends, along the jetty's side
        climb(S, "planks", "timber walk's steps", G(l - s * .02, (s0 + s1) / 2), (-D[0] * s, -D[1] * s), 2.2, WALK, TOP, 5, .3, soffit=0, railing=False); p = l - s * 1.5
        S.put("planks", "timber walk's landings", slab([G(p, s1 + .05), G(p, -W + .02), G(p - s * 1.6, -W + .02), G(p - s * 1.6, s1 + .05)], -.3, TOP - .006), walked=True)
    r = Bars(.05); fence([G(a - 2.9, s1 + .12), G(a - 1.5, s1 + .12), G(a, s1 + .12), G(b, s1 + .12), G(b + 1.5, s1 + .12), G(b + 2.9, s1 + .12)], [TOP, TOP, WALK, WALK, TOP, TOP], r); S.put("rail", "timber walk's railing", r)


def railings():
    """along the jetty's top, open at the jet's footbridge and the timber walk's landings"""
    P = outline(-.15); r = Bars(.05); east, west = P[1], P[-2]; n = len(P); g = lambda l, s: G(l, s * (W - .15))
    fence([east, g(11.0, -1)], [TOP] * 2, r); fence([g(12.3, -1), g(K - 6.6, -1)], [TOP] * 2, r); fence([g(K - 4.8, -1), g(K - .2, -1)], [TOP] * 2, r); e = (-.3 - west[1]) / D[1]; fence([g(K - .2, 1), (west[0] + D[0] * e, -.3)], [TOP] * 2, r); fence(P[1:3], [TOP] * 2, r); fence(P[2:-2], [TOP] * (n - 4), r, step=.9)
    fence([P[-3], west], [TOP] * 2, r)
    for s in (1, -1): fence([G(L1 + .2, s * (W - .15)), G(L2, s * (W - .15))], [TOP] * 2, r); fence([G(L2 + .15, s * 15.85), G(L2 + .15, s * (W - .1))], [TOP] * 2, r); fence([G(L2 + 8.9, s * 4.1), G(L2 + 8.9, s * 15.85), G(L2 + .15, s * 15.85)], [TOP] * 2, r)
    S.put("rail", "jetty's railings", r)


def jet():
    R = 3.6; m = M3().lathe([(R + .5, -.6), (R + .2, 1.3), (R + .35, 1.36), (R + .35, 1.6), (R, 1.72)], 24); S.put("concrete", "jet's platform", m, walked=True, about="THE JET'S PLATFORM, the pumps in the rock under it")
    S.put("concrete", "jet's footbridge", slab([(R - .5, -2.05), (7.5, -2.05), (8.65, -.45), (R - .5, -.45)], 1.55, TOP - .005), walked=True, cantilever=True); r = Bars(.05)
    for z, x in ((-1.97, 7.2), (-.53, 8.3)): fence([(R, z), (x, z)], [TOP] * 2, r)
    a0 = math.asin(1.97 / (R - .1)); a1 = math.asin(.53 / (R - .1)); C = [((R - .1) * math.cos(t), -(R - .1) * math.sin(t)) for t in [a0 + (2 * PI - a0 + a1) * i / 18 for i in range(19)]]; fence(C, [1.72] * 19, r, rails=(1.0, .7, .4)); S.put("rail", "platform's railing", r)
    n = M3().lathe([(.75, 1.7), (.75, 1.95), (.45, 2.05), (.3, 2.1), (.16, 2.9), (.1, 3.0)], 20); S.put("steel", "nozzle", n, about="the nozzle, 10 cm wide"); lamp = M3()
    for k in range(13): t = 2 * PI * (k + .5) / 13; lamp.lathe([(.16, 1.7), (.16, 1.95), (.22, 2.05), (.2, 2.08)], 8, 1.55 * math.cos(t), 1.55 * math.sin(t))
    S.put("lamp", "floodlights", lamp, about="the lamps that light it at night"); a = math.atan2(-1, -.35)
    S.part("jet", flow([[0, 3.0, 0, a]], kind="spray", h=137, r=.42, out=9, drop=3, n=14, spread=4), "THE JET: 140 m, half a tonne of water a second at 200 km/h")
    S.part("jet's veil", flow([[0, 3.0, 0, a]], kind="spray", h=130, r=.2, out=30, drop=3, n=30, spread=13), "what the wind takes: it comes down in a veil to one side")
    S.part("jet's foot", flow([[0, 3.0, 0, a]], kind="spray", h=70, r=.3, out=.8, drop=1, n=5, spread=.5))


def light():
    x, z = HEAD; m = M3().lathe([(1.25, TOP - .05), (1.25, TOP + .5), (1.0, TOP + .6), (.8, TOP + 4.6), (1.15, TOP + 4.8), (1.15, TOP + 4.95)], 12, x, z); S.put("white", "head's light", m, about="the harbour light on the jetty's head")
    l = M3().lathe([(.55, TOP + 4.95), (.55, TOP + 5.8)], 8, x, z); S.put("green", "light's lantern", l); S.put("rail", "light's cap", M3().lathe([(.75, TOP + 5.8), (.1, TOP + 6.35), (.04, TOP + 6.9), (.02, TOP + 6.9)], 12, x, z))


if __name__ == "__main__":
    s = L2; lake = cut([(150 * math.cos(-2 * PI * i / 48) + 20, 150 * math.sin(-2 * PI * i / 48) + 20) for i in range(48)], D[0], D[1], A[0] * D[0] + A[1] * D[1] + L2 + .5)
    S.put("water", "lake", slab(lake, -.5, 0), about="the lake, the harbour of Geneva behind the jetty"); mole(); bridges(); timber(); railings(); jet(); light(); S.first("lake")
    S.write("THE JET D'EAU, GENEVA: a single jet of water 140 m high at the end of the lake, half a tonne a second thrown up at 200 km/h through a nozzle 10 cm wide; what the wind takes comes down as a veil. It began in 1886 as the safety valve of the city's hydraulic works, moved out to the harbour in 1891 as a sight, and got its present height in 1951. "
            "One walks out to it from the quay along the stones of the Jetée des Eaux-Vives or the planks beside them. Plan (c) OpenStreetMap contributors, ODbL 1.0. Estimated: the heights over the lake, the railings, the light on the jetty's head. Not built: the quay beyond its first steps.",
            {"water": {"pattern": "materials/harbour water", "palette": ["#3f6f80", "#4c7f8f", "#355f70", "#7fa4ae"]}, "rubble": {"pattern": "stone/rubble", "palette": "limestone"}, "paving": {"pattern": "floors/flagstones", "palette": "limestone"}, "concrete": ("#b4b1a8", "#a4a198"), "steel": ("#8f9496", "#7f8486"), "rail": ("#46525a", "#3a454c"),
             "planks": {"pattern": "timber/planks", "palette": "oak-grey"}, "timber": {"pattern": "timber/planks", "palette": "oak-grey"}, "lamp": ("#2f3436", "#f2e6b8"), "white": ("#ecebe4", "#dddcd4"), "green": ("#2f8a5b", "#27774e")},
            era="1891-", region="Switzerland", railing={"type": "iron"}, signature=["jetty's walk", "jet's platform"])
