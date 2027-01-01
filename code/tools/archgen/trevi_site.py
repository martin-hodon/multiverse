"""ROUND THE FOUNTAIN (trevi.py): the sunken steps, the walk and the basin's rim, bollards and rails, the cobbles, lamps and benches.
Outlines from OpenStreetMap. The houses and the church round the piazza are not built (2026-12-30): the fountain and its palace alone."""
from trevi_palace import *
from trevi_front import BASE, SHAFT
from trevi_clay import A, unit
from segovia_kit import flat

EDGE = [(-18.94, 21.64), (-18.39, 23.11), (-17.58, 24.21), (-16.49, 25.18), (-15.21, 26.07), (-13.86, 26.86), (-12.24, 27.61), (-10.7, 28.05), (-9.08, 28.32), (-5.67, 28.51), (1.6, 28.56), (8.95, 28.62), (13.1, 28.44), (14.8, 28.04), (16.41, 27.43), (17.42, 26.92), (18.33, 26.27), (18.91, 25.42)]
LEFT = [(-22.4, -.1), (-22.15, .06), (-21.34, 4.65), (-20.69, 6.03), (-20.05, 8), (-19.08, 20.74), EDGE[0]]; RIGHT = [EDGE[-1], (23.2, 9.46), (23.92, 6.78), (24.88, 0)]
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
    pr = [(0, BED - .1), (0, RIM - .1), (.05, RIM - .03), (.12, RIM), (.62, RIM), (.68, RIM - .05), (.68, RIM - .16), (.56, RIM - .22), (.52, WALK - .02)]; R = [(-16.77, 2.0), *RIMP, (17.81, 2.0)]; Y.put("travertine smooth", "rim of the basin", sweep(M3(), R, pr[::-1], 0, 1)); Y.put("basin floor", "floor of the basin", flat([(-16.77, .1), *RIMP, (17.81, .1)], BED - .15, BED))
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
    x, z, yaw = 19.563, 22.464, -(PI / 2 + .2626); Y.put("travertine", "lovers' fountain", M3().block(-.75, .75, -.02, .16, 0, 1.25).block(-.85, .85, -.02, .22, 1.25, 1.38).block(-.75, .75, .16, .72, 0, .12).block(-.75, -.62, .16, .72, .12, .46).block(.62, .75, .16, .72, .12, .46).block(-.62, .62, .6, .72, .12, .46), [[x, WALK, z, yaw]]); Y.put("water bowl", "lovers' fountain's water", M3().block(-.62, .62, .16, .6, .12, .36), [[x, WALK, z, yaw]])
    for s in (-1, 1): Y.share("bronze", "spouts", 1, lambda: M3().beam((0, 0, 0), (0, .02, .14), .05, .05), Frame(x, z, yaw).place(s * .32, WALK + .95, .15))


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
    out = [(-50, -40), (-24.9, -40), (-24.9, 0), *LEFT[1:], *EDGE[1:], *RIGHT[1:], (24.9, -40), (48, -40), (48, 46), (-30, 46), (-30, 0), (-50, 0)]
    Y.put("sampietrini", "cobbles of the piazza", flat(out, -.12, G), None, "sampietrini, the small square setts of Rome", walked=True)
    Y.put("travertine flags", "travertine band round the steps", (lambda a, b: [m for m in [M3()] if [m.V.extend([(x, G + .001, z) for x, z in a] + [(x, G + .001, z) for x, z in b]), m.F.extend([t for i in range(len(a) - 1) for t in ((i, i + 1, len(a) + i + 1), (i, len(a) + i + 1, len(a) + i))])]][0])(offs(-.8), offs(-.02)))


# ---- what stands on the piazza (only the palace is built round it: no houses) ----------------------------------------
def street(Y):
    for x, z in ((-20.6, 31.0), (-14.0, 31.2), (22.6, 30.4), (11.0, 38.4), (26.0, 20.6), (-24.2, 22.0)): mod("heritage-lamp", SITE, x, G, z, 0, "street")
    for x, z in ((-23.2, 27.6), (21.4, 38.6)): mod("litter-bin", SITE, x, G, z, 0, "street")
    for x, z, t in ((-22.0, 32.2, PI), (-9.0, 32.2, PI), (18.0, 34.0, PI - .5)): mod("bench", SITE, x, G, z, t, "street")


def build(Y): paving(Y); sunken(Y); street(Y)
