"""THE GROUND OF MATSUMOTO CASTLE (matsumoto.py), 2026-12-25: the stone bases of uncut stones, the moat, the vermilion Uzumi bridge, the Black Gate with its
square court and second gate, walls with tiled copings, the inner bailey's lawns, paths, trees and the lost palace's outline -- after OpenStreetMap,
(c) OpenStreetMap contributors, ODbL 1.0 (osm/matsumoto.json) -- and the finish and the files."""
import json, math, os, random, re
from kit import Doc, ROOT, index_add, r4, write_json
from matsumoto_kit import Frame, M3, SIDE, SITE, SOFFIT, Y0, PI
from meshkit import Solid
from osmplan import ATTRIBUTION

R = random.Random(29); SLOPE = .77
O = {e["id"]: e["pts"] for e in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "osm/matsumoto.json")))["elements"]}
KX, KZ = 111320 * math.cos(math.radians(36.238624935714284)), 110950
xz = lambda i: [(r4((lo - 137.9689311142857) * KX + 5), r4(-(la - 36.238624935714284) * KZ - 1.1)) for la, lo in O[i]]


# ---- uncut stones ---------------------------------------------------------------------------------------------------
def cells(W, H, lo, hi, size=.95, seed=1):
    """a face W wide and H up the slope cut into irregular stones (Voronoi cells, wider than high), clipped to lo(v) <= u <= hi(v)"""
    q = random.Random(seed); S = []; v = 0; row = 0
    while v < H + .3:
        h = size * q.uniform(.5, 1.05); u = lo(0) - q.uniform(0, 1)
        while u < hi(0) + 1:
            w = size * q.choice((.4, .55, .8, 1.05, 1.4, 1.85)); S.append((u + w / 2, v + h * q.uniform(.25, .75))); u += w
        v += h; row += 1
    out = []; near = {}
    for i, (a, b) in enumerate(S): near.setdefault((int(a // 2), int(b // 2)), []).append(i)
    def clip(P, nx, ny, d):
        r = []
        for (a, b), (c, e) in zip(P, P[1:] + P[:1]):
            s, t = a * nx + b * ny - d, c * nx + e * ny - d
            if s <= 0: r.append((a, b))
            if s * t < 0: k = s / (s - t); r.append((a + (c - a) * k, b + (e - b) * k))
        return r
    e0, e1 = lo(H) - lo(0), hi(0) - hi(H)
    for i, (a, b) in enumerate(S):
        P = [(a - 1.7, b - 1.2), (a + 1.7, b - 1.2), (a + 1.7, b + 1.2), (a - 1.7, b + 1.2)]
        for I in range(-1, 2):
            for J in range(-1, 2):
                for j in near.get((int(a // 2) + I, int(b // 2) + J), ()):
                    if j == i: continue
                    c, d = S[j]; nx, ny = c - a, (d - b) * 1.5
                    if P: P = clip(P, nx, ny, (nx * (a + c) + ny * (b + d)) / 2)
        for n in ((0, -1, 0), (0, 1, H), (-H, e0, -H * lo(0)), (H, e1, H * hi(0))):
            if P: P = clip(P, *n)
        if len(P) < 3: continue
        A = sum(p[0] * r[1] - r[0] * p[1] for p, r in zip(P, P[1:] + P[:1])) / 2
        if abs(A) > .02: out.append(P)
    return out


def face(ms, P3, W, H, lo, hi, size, seed, bulge=.13):
    """the stones on a face; P3(u, v, d) the point d out from it. ms: three meshes, one a tone"""
    q = random.Random(seed * 7 + 1)
    for P in cells(W, H, lo, hi, size, seed):
        n = len(P); cu, cv = sum(p[0] for p in P) / n, sum(p[1] for p in P) / n; r = min(math.hypot(a - cu, b - cv) for a, b in P); d = min(bulge, r * .4) * q.uniform(.6, 1.35); tu, tv = q.uniform(-.09, .09), q.uniform(-.09, .09)
        k = 1 - min(.035, r * .2) / max(r, .05); k2 = 1 - min(.13, r * .42) / max(r, .05)
        f = lambda m, dd: [P3(cu + (a - cu) * m, cv + (b - cv) * m, dd + (tu * (a - cu) + tv * (b - cv) if dd > 0 else 0)) for a, b in P]
        q.choice(ms).rings([f(k, -.06), f(k, d * .45), f(k2, d)])


def battered(Y, fr, rect, top, foot, outs, sides, name, size=.95, seed=1, spans={}, core=True):
    """a stone base: its top the rectangle, its foot `outs` {side: metres} wider; the stones on `sides` (only within spans {side: (u0, u1)} of the top's coordinates)"""
    x0, x1, z0, z1 = rect; o = {**dict(N=0, S=0, E=0, W=0), **outs}; H = top - foot
    if core: Y.put("base core", name + " core", M3().rings([[(x0 - o["W"] * k + .1, y, z0 - o["N"] * k + .1), (x1 + o["E"] * k - .1, y, z0 - o["N"] * k + .1), (x1 + o["E"] * k - .1, y, z1 + o["S"] * k - .1), (x0 - o["W"] * k + .1, y, z1 + o["S"] * k - .1)] for y, k in ((foot, 1), (top, 0))]), [fr.place()])
    n = int(H / 1.3) if core else 0
    for i in range(1, n + 1):      # (layers in the heart of the base: no hollow in it that a walker could be thought to stand in)
        k = 1 - i / (n + 1); Y.block("base core", name + " heart", fr, x0 - o["W"] * k + .3, x1 + o["E"] * k - .3, z0 - o["N"] * k + .3, z1 + o["S"] * k - .3, foot + H * i / (n + 1) - .1, foot + H * i / (n + 1))
    ms = [M3(), M3(), M3()]
    for s in sides:
        L = math.hypot(H, o[s]); ny, no = o[s] / L, H / L; a, b, oa, ob = (x0, x1, o["W"], o["E"]) if s in "NS" else (z0, z1, o["N"], o["S"]); c0, sg = {"N": (z0, -1), "S": (z1, 1), "W": (x0, -1), "E": (x1, 1)}[s]
        def P3(u, v, d):
            y = foot + H * v / L + d * ny; q = c0 + sg * (o[s] * (1 - v / L) + d * no - .06); return (u, y, q) if s in "NS" else (q, y, u)
        sp = spans.get(s); lo = lambda v: max(a - oa * (1 - v / L), sp[0] if sp else -99); hi = lambda v: min(b + ob * (1 - v / L), sp[1] if sp else 999)
        if sp: lo0, hi0 = lo(0), hi(0); lo = (lambda v, k=lo: k(v)) if sp[0] < -90 else (lambda v, k=lo0: k); hi = (lambda v, k=hi: k(v)) if sp[1] > 90 else (lambda v, k=hi0: k)
        face(ms, P3, b - a, L, lo, hi, size, seed + ord(s))
    for i, m in enumerate(ms):
        if m.V: Y.put(f"stones {i + 1}", name + " stones", m, [fr.place()])


def bases(Y, K, I, T, R1, RI, RT, RM):
    F = -2.2
    battered(Y, K, (R1[0] - .08, R1[1] + .08, R1[2] - .08, R1[3] + .08), 4.3, F, {s: SLOPE * (4.3 - F) for s in "NSEW"}, "SWEN", "keep base", 1.06, 3, spans={"E": (-99, 7)})
    battered(Y, I, (RI[0] - .08, RI[1] + .08, RI[2] - .08, RI[3] + .08), 3.05, F, {s: SLOPE * (3.05 - F) for s in "NSEW"}, "NWES", "small keep base", 1.02, 5)
    battered(Y, I, (-4.73, -3.3, 3.5, 11.0), 3.05, F, {"W": SLOPE * (3.05 - F)}, "W", "passage base", .95, 9)
    battered(Y, T, (-2.58, 2.5, -3.13, 3.13), 3.95, F, {s: SLOPE * (3.95 - F) for s in "NSW"}, "NSW", "tower base", .9, 11); battered(Y, T, (-2.58, 2.5, -3.13, 3.13), 3.95, F, {"N": SLOPE * (3.95 - F), "S": SLOPE * (3.95 - F)}, "E", "tower base", .9, 12, spans={"E": (-99, -2.6)}, core=False); battered(Y, T, (-2.58, 2.5, -3.13, 3.13), 3.95, F, {"N": SLOPE * (3.95 - F), "S": SLOPE * (3.95 - F)}, "E", "tower base", .9, 13, spans={"E": (2.6, 99)}, core=False)
    # the moon-viewing room's foot is hollow: walls of stone round the way out, open on the north
    h = 2.55 - F; o = SLOPE * h; at = lambda q: (q, 2.55, F)
    for rect, outs, sides, sp in (((2.3, 9.78, 2.36, 2.68), {"S": o, "E": o}, "SE", {}), ((9.42, 9.78, -2.68, 2.68), {"E": o, "S": o, "N": o}, "E", {}), ((8.95, 9.78, -2.68, -2.3), {"N": o, "E": o}, "NW", {}), ((2.3, 6.45, -2.68, -2.3), {"N": o}, "NE", {})):
        battered(Y, T, rect, 2.55, F, outs, sides, "moon tower base", .85, 20 + len(sides) + int(rect[0]))
    for a, b, c, d in ((2.3, 6.45, -2.7, -2.3), (8.95, 9.8, -2.7, -2.3), (2.3, 9.8, 2.3, 2.7), (9.4, 9.8, -2.7, 2.7)): Y.block("timber b", "moon room sill", T, a, b, c, d, 2.4, 2.56)


# ---- the site -------------------------------------------------------------------------------------------------------
SHORE = [(89.92, 61.4), (82.32, 59.94), (85.44, 42.67), (66.41, 38.32), (63.79, 49.13), (38.57, 46.48), (38.61, 41.62), (22.6, 25.0), (20.2, 20.4), (20.2, 12.4), (8.6, 12.4), (8.6, 9.5), (-8.9, 9.5), (-8.9, -12.0), (-8.2, -14.0), (-7.2, -24.5), (-7.89, -27.06),
         (-8.62, -39.8), (-35.93, -37.17), (-36.78, -76.16), (99.38, -82.42), (103.31, -80.3), (133.02, -77.8), (127.21, 14.54), (130.58, 16.05), (121.28, 53.96), (118.22, 52.97), (113.72, 64.52), (96.03, 62.83)]
BANK = [(-86, -74.3), (-81.91, -73.7), (-80.66, -74.92), (-75.64, -77.2), (-72.2, -78.2), (-65.97, -78.06), (-59.86, -76.14), (-58.36, -72.98), (-60, -65), (-67.36, -62.84), (-71.47, -62.53), (-71.87, -51.06), (-69.44, -48.29), (-68.84, -37.1), (-67.76, -17), (-66.11, -1.97), (-63.01, 14.14),
        (-59.16, 29.8), (-56.73, 36.11), (-52.37, 43.99), (-47.48, 51.17), (-41.47, 58.23), (-37.53, 60.8), (-27.91, 64.95), (-20.96, 66.96), (87.67, 74.49), (93.86, 75.16), (123.36, 79.36), (133.71, 38.35), (149.51, 40.27), (151.66, 16.32), (146.42, -58.67), (147.1, -63.38), (153.05, -64.93), (156, -65.5), (156, 88), (-86, 88)]
NORTH = [(-86, -104), (156, -104), (156, -89), (132.62, -93.83), (107.75, -98.16), (104.14, -98.38), (103.31, -80.3), (99.38, -82.42), (100.29, -98.38), (-80.13, -97.88), (-82.04, -97.38), (-86, -93.6)]


def land(Y, role, name, P, y0, y1, **kw): Y.put(role, name, {"type": "prism", "plan": {"points": [[r4(a), r4(b)] for a, b in P]}, "height": r4(y1 - y0)}, [SITE.place(0, y0, 0)], **kw)


def dobei(Y, path, y=0, h=1.75, loops=True, name="wall", fine=True):
    """a clay wall under a tiled coping: black boards below, white plaster above, loops by turns"""
    for (a, b), (c, d) in zip(path, path[1:]):
        L = math.hypot(c - a, d - b); f = Frame(a, b, math.atan2(-(d - b), c - a)); n = int(L / 3.2) if loops else 0; H = [((i + .5) * L / n, *((.16, .5) if i % 2 else (.24, .24))) for i in range(n)]
        for role, z, y0, y1 in (("wall foot", .24, y - .4, y + .22), ("lacquer", .17, y + .22, y + .98), ("plaster", .15, y + .98, y + h)):
            S = Solid(); S.add(0, L, -z, z, y0, y1)
            for u, w, t in H:
                if role != "wall foot": S.cut(u - w / 2, u + w / 2, -1, 1, max(y0, y + .8), min(y1, y + .8 + t)) if min(y1, y + .8 + t) > max(y0, y + .8) else None
            Y.put(role, name + " " + role, S, [f.place()])
        m = round(L / .47)
        for i in range(m + 1 if fine else 0):
            u = L * i / m
            if any(abs(u - q[0]) < q[1] / 2 + .05 for q in H): continue
            for s in (-1, 1): Y.boxes[("lacquer rib", "wall battens", .045, .03, .76, ())].append(f.place(min(max(u, .03), L - .03), y + .22, s * .185))
        P = lambda e: y + h - .04 + .42 * e / .5 * .8
        for s, z in (("N", -.46), ("S", .46)): Y.slope(f, L / 2, z, s, L, .5, P, ("cut", 0), ("cut", 0), over=.2, t=.08, rafters=False, rolls=fine, role="tiles" if fine else "tiles plain")
        Y.ridge(name + " coping", f, [(0, y + h + .3, 0), (L, y + h + .3, 0)], .24, .22, ())


def pine(seed):
    """a tended Japanese pine: a leaning trunk, flat pads of needles on level boughs"""
    q = random.Random(seed); t, g = M3(), [M3(), M3()]; H = q.uniform(5.2, 6.8); lean = q.uniform(-.8, .8)
    C = lambda k: (lean * math.sin(k * 2.6) * k + .25 * math.sin(k * 7), H * k, .5 * math.sin(k * 4 + seed) * k); hexa = lambda c, r: [(c[0] + r * math.cos(a * PI / 3), c[1], c[2] + r * math.sin(a * PI / 3)) for a in range(6)]
    t.rings([hexa(C(k / 6), .24 * (1 - k / 6 * .75)) for k in range(7)])
    for i in range(11):
        k = .32 + .68 * i / 10; c = C(min(k, 1)); a = i * 2.4 + seed; r = (1 - k) * 2.6 + .35 if i < 10 else 0; e = (c[0] + r * math.cos(a), c[1] + .15, c[2] + r * math.sin(a))
        if r: t.beam((c[0], c[1] - .15, c[2]), e, .09, .09)
        w = q.uniform(.85, 1.2) * (1.25 - .55 * k)
        R3 = [[(e[0] + w * f * q.uniform(.85, 1.15) * math.cos(b * PI / 4 + a), e[1] + dy + (.07 if b % 2 else -.04), e[2] + w * f * q.uniform(.85, 1.15) * math.sin(b * PI / 4 + a)) for b in range(8)] for f, dy in ((.55, -.1), (1.0, .02), (.75, .24), (.3, .4))]
        g[i % 2].rings(R3)
    return t, g


def cherry(seed):
    """a cherry in flower: a short black trunk, spreading boughs, clouds of blossom"""
    q = random.Random(seed); t, g = M3(), [M3(), M3()]; hexa = lambda c, r: [(c[0] + r * math.cos(a * PI / 3), c[1], c[2] + r * math.sin(a * PI / 3)) for a in range(6)]
    t.rings([hexa((0, 0, 0), .3), hexa((.05, .9, 0), .2), hexa((.1, 1.9, .05), .17)]); n = 0
    for i in range(6):
        a = i * 2 * PI / 6 + q.uniform(-.3, .3); r = q.uniform(1.7, 2.6); e = (r * math.cos(a), q.uniform(3.2, 4.3), r * math.sin(a)); t.rings([hexa((.1, 1.7, .05), .12), hexa((e[0] * .55, 1.7 + (e[1] - 1.7) * .62, e[2] * .55), .08), hexa(e, .04)])
        if i < 2: g[i].box(e[0] * .55, e[2] * .55, .05, .05, 1.67 + (e[1] - 1.7) * .62, 1.72 + (e[1] - 1.7) * .62)      # (what the blossom hangs on, inside the bough)
        for j in range(4):
            w = q.uniform(.6, 1.0); c = (e[0] * (.55 + .19 * j) + q.uniform(-.6, .6), e[1] + q.uniform(-.55, .7), e[2] * (.55 + .19 * j) + q.uniform(-.6, .6)); n += 1
            g[n % 2].rings([[(c[0] + w * f * q.uniform(.75, 1.25) * math.cos(b * PI / 3 + a), c[1] + dy * w + (.12 if b % 2 else -.06) * w, c[2] + w * f * q.uniform(.75, 1.25) * math.sin(b * PI / 3 + a)) for b in range(6)] for f, dy in ((.5, -.45), (1.0, .02), (.42, .5))])
    return t, g


def build(Y, DOORS, flight):
    inside = lambda p, P: sum((a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(P, P[1:] + P[:1])) % 2 == 1
    land(Y, "gravel", "inner bailey", SHORE, -1.95, 0, walked=True); land(Y, "bank", "outer bank", BANK, -1.9, 0, walked=True); land(Y, "bank", "north bank", NORTH, -1.9, 0, walked=True)
    Y.put("water", "moat water", {"type": "mesh", "kind": "water", "verts": [-86, -1.84, -104, 156, -1.84, -104, 156, -1.84, 88, -86, -1.84, 88, -86, -1.88, -104, 156, -1.88, -104, 156, -1.88, 88, -86, -1.88, 88],
        "faces": [0, 2, 1, 0, 3, 2, 4, 5, 6, 4, 6, 7, 0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6, 3, 0, 4, 3, 4, 7]}, [SITE.place()], "THE MOAT, about 60 m wide on the west")
    e = 5.5; Q = lambda k, y: [(-86 - k, y, -104 - k), (156 + k, y, -104 - k), (156 + k, y, 88 + k), (-86 - k, y, 88 + k)]
    for i, (a, b) in enumerate(((3, 0), (1, 2), (2, 3), (0, 1))):      # (the banks' grassy fall to the ground outside)
        t, u = Q(0, 0), Q(e, -1.9); lo = (lambda p: (p[0], -1.95, p[2])); Y.put("bank", "outer slope", M3().tris([t[a], t[b], u[b], u[a], lo(t[a]), lo(t[b])], [(0, 1, 2), (0, 2, 3), (0, 4, 5), (0, 5, 1), (4, 3, 2), (4, 2, 5), (0, 3, 4), (1, 5, 2)]), [SITE.place()], walked=True)
    land(Y, "gravel", "approach", [(84, 74.3), (87.67, 74.4), (93.86, 75.1), (97.5, 75.7), (99, 88), (90, 88)], -.5, .03, walked=True)
    Y.put("gravel", "approach ramp", M3().rings([[(90, y, z) for y, z in ((.03, 87.9), (-1.9, 97.5), (-1.94, 87.9))], [(99, y, z) for y, z in ((.03, 87.9), (-1.9, 97.5), (-1.94, 87.9))]]), [SITE.place()], walked=True)
    land(Y, "gravel", "causeway", [(87.6, 75), (89.8, 61.0), (96.2, 62.2), (94.0, 75.8)], -1.95, .02, walked=True)
    # lawns, a hand's breadth over the gravel, and the river stones along the paths
    LAWN = [xz(i)[:-1] for i in (442049811, 442049812, 442049814, 624297776, 624315920)] + [[(x, z) for x, z in xz(442049809)[:-1] if x > 6], xz(624315930)[:-1]]
    ring = [(6.6, -30.6), (7.2, -48.8), (14, -54), (22, -56), (44, -55.8), (64, -54.6), (75, -52), (85, -46), (86.4, -42), (83.5, -35), (84.6, -27), (85.6, -15.2), (26.4, -15.2), (22, -21), (13, -27.5)]
    Y1 = []
    for P in LAWN + [ring]: Y1.append(P); land(Y, "lawn", "lawn", P, -.1, .07, walked=True)
    land(Y, "lawn", "north-west lawn", [(-25.5, -51.4), (-26.3, -56.8), (-8.6, -56.7), (-1.8, -53), (.8, -50), (.8, -47.1)], -.1, .07, walked=True); land(Y, "lawn", "east lawn", [(121, -69), (131, -68.8), (126, 11.5), (127.3, 21.5), (123.4, 36), (117, 36), (120, 22), (121.5, 1), (123, -20), (124, -33)], -.1, .07, walked=True)
    q = random.Random(4); N = []
    for P in Y1:
        if P is LAWN[4]: P = P[3:]
        for a, b in zip(P, P[1:] + P[:1]):
            L = math.dist(a, b); n = int(L / 2.4)
            if P is LAWN[5] or L > 99: continue
            for i in range(n): k = (i + q.random() * .4) / n; N.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    st = [M3().rings([[(w * f * (1 + .12 * ((a * (k + 2)) % 3 - 1)) * math.cos(a * PI / 2.5), y, w * f * .7 * math.sin(a * PI / 2.5)) for a in range(5)] for f, y in ((1.05, -.02), (.62, .2 - .03 * k))]) for k, w in enumerate((.36, .46, .4))]
    for i, (x, z) in enumerate(N): Y.share(f"stones {i % 3 + 1}", "river stones along the paths", i % 3, lambda: st[i % 3], SITE.place(x, 0, z, q.random() * 6))
    # the palace burnt in 1727: its rooms drawn on the lawn in tiles set on edge
    for i in (624315915, 624315916, 624315917, 624315918, 624315919, 624315914):
        P = xz(i)
        for (a, b), (c, d) in zip(P, P[1:]):
            L = math.dist((a, b), (c, d)); f = Frame((a + c) / 2, (b + d) / 2, math.atan2(-(d - b), c - a)); Y.block("ridges", "palace outline", f, -L / 2 - .12, L / 2 + .12, -.12, .12, .03, .1)
    for x in (49, 55, 62, 69, 76): Y.block("ridges", "palace outline", SITE, x - .1, x + .1, -39.5 if x > 60 else -34.5, -21, .03, .095)
    for z, a in ((-33, 42.3), (-27, 42.3)): Y.block("ridges", "palace outline", SITE, a, 82.4, z - .1, z + .1, .03, .09)
    # UZUMI-BASHI, the vermilion bridge of 1955 over the inner moat
    U = xz(223953065)
    for (a, b), (c, d) in zip(U, U[1:]):
        L = math.dist((a, b), (c, d)); f = Frame(a, b, math.atan2(-(d - b), c - a)); w = 1.5 if L > 5 else 1.3; o = 1.3
        Y.block("bridge deck", "bridge deck", f, -o, L + o, -w, w, -.12, .06, walked=True)
        for z in (-w + .15, 0, w - .15): Y.block("vermilion", "bridge beams", f, -o, L + o, z - .1, z + .1, -.45, -.12)
        if L < 5: continue
        for i in range(int(L / 3.6) + 1):
            x = i * 3.6 + .3; Y.block("vermilion", "bridge cross beams", f, x - .14, x + .14, -w - .25, w + .25, -.72, -.45)
            for z in (-w + .1, w - .1): Y.block("vermilion", "bridge piles", f, x - .13, x + .13, z - .13, z + .13, -2.2, -.72)
        for z in (-w + .08, w - .08):
            x0, x1 = (0 if a > -40 else 1.3), L - (0 if c < -60 else 1.3); n = round((x1 - x0) / 1.8)
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n; Y.block("vermilion", "bridge posts", f, x - .08, x + .08, z - .08, z + .08, .06, 1.12); Y.share("iron", "bridge finials", 1, lambda: M3().lathe([(.09, 0), (.1, .1), (.06, .13), (.09, .2), (.0, .32)], 8), f.place(x, 1.12, z))
            for y in (.35, .62, .92): Y.block("vermilion", "bridge rails", f, x0, x1, z - .04, z + .04, y, y + .09)
    gates(Y, DOORS)
    # trees: the pines by the moon-viewing room and round the garden, cherries, clipped azaleas
    PN = [(26.5, 8.5), (23.5, 19.5), (30, 21), (14, -22), (34, 1.5), (52, 20.5), (68, 24), (80, 20), (92, 27), (45, -48), (70, -47), (20, -48), (90, -40), (93, 9), (125, -20), (124, 5), (-20, -52), (-14, -46), (34, 32), (52, 33)]
    CH = [(33, 25), (60, 28), (99, 28), (31, -22), (78, -19), (92, -20), (96, -37), (124, -45), (126, -60), (122, 25), (10, -40), (57, -50), (-30, -70)] + [(-74 + 1.2 * math.sin(i), -44 + 13.5 * i) for i in range(7)] + [(-56 + 13 * i, 70 + 5 * math.sin(i * 2) + (3 if i > 1 else 7)) for i in range(8)]
    FO = [(6 + 11.5 * i + 3 * math.sin(i * 5), -66 + 3.2 * math.sin(i * 3)) for i in range(7)]
    for i, (x, z) in enumerate(PN + FO):
        k = i % 3; t, g = pine(k + 1); p = SITE.place(x, 0, z, i * 1.9); Y.share("bark", "pine trunks", k, lambda: t, p)
        for j in (0, 1): Y.share(f"needles {j + 1}", "pine needles", (k, j), lambda: g[j], p)
    for i, (x, z) in enumerate(CH):
        k = i % 3; t, g = cherry(k + 11); p = SITE.place(x, 0, z, i * 2.3); Y.share("bark", "cherry trunks", k, lambda: t, p)
        for j in (0, 1): Y.share(f"blossom {j + 1}", "cherry blossom", (k, j), lambda: g[j], p)
    B = [M3().rings([[(w * f * (1 + .07 * math.sin(a * 2.1 + k)) * math.cos(a * PI / 5), y * w, w * f * (1 + .07 * math.cos(a * 3 + k)) * math.sin(a * PI / 5)) for a in range(10)] for f, y in ((.8, -.05), (1, .25), (.93, .55), (.6, .82), (.2, .92))]) for k, w in enumerate((.6, .8, 1.0))]
    AZ = [(24.8 + 2.6 * i, -7.5 + (.8 if i % 2 else -.1) + (1.25 * max(0, i - 2) if i < 9 else 8)) for i in range(9)] + [(24.5 + 2.4 * i, -17.6 - (i % 2)) for i in range(1, 9)] + [(28 + 3.1 * i, 19.6 + .9 * (i % 3)) for i in range(22)] + [(89.5, -30 + 3 * i) for i in range(5)] + [(40 + 2.1 * i, 11.5 + 1.1 * (i % 2) - (2.5 if i < 3 else 0)) for i in range(5)] + [(9 + 1.5 * i, -25.5 + 1.35 * i) for i in range(6)]
    for i, (x, z) in enumerate(AZ):
        if any(inside((x, z), P) for P in Y1): Y.share(f"shrub {i % 2 + 1}", "clipped azaleas", i % 3, lambda: B[i % 3], SITE.place(x, .05, z, i))


def gates(Y, DOORS):
    """KUROMON, the Black Gate: the gate house on its stone base (1960), the square court, the second gate (1989)"""
    G = Frame(102.2, 38.3, -.225); bk = {"N": .75, "S": .75, "W": .75, "E": .75}
    battered(Y, G, (.25, 4.3, .25, 6.2), 3.65, -.1, {**bk, "E": .12}, "NSWE", "gate base west", 1.05, 31); battered(Y, G, (10.6, 19.1, .25, 6.2), 3.65, -.1, {**bk, "W": .12}, "NEWS", "gate base east", 1.05, 37); battered(Y, G, (12.25, 19.1, 6.1, 9.45), 3.65, -.1, {**bk, "N": 0}, "SEW", "gate base wing", 1.05, 41)
    a, b, c = (0, 12.0, 0, 6.45), (12.0, 19.35, 0, 9.7), 3.6; so = 6.25 - .16 + SOFFIT * 1.1 + .06; yb = 4.85
    W1 = [(s, x, 1.2, 5.05, 5.85) for s, x in (("S", 2.2), ("S", 5.9), ("S", 7.5), ("N", 2.2), ("N", 5.0), ("N", 8.8))]; W2 = [("S", 14.2, 1.2, 5.05, 5.85), ("S", 17.1, 1.2, 5.05, 5.85), ("E", 3, 1.2, 5.05, 5.85), ("E", 6.8, 1.2, 5.05, 5.85), ("N", 14.5, 1.2, 5.05, 5.85)]
    for r, H, sd in ((a, W1, "NSW"), (b, W2, "NSE")):
        H2 = [h[:5] for h in H]; Y.loops(G, r, .2, 3.6, {s: (r[0] + .5, r[1] - .5) if s in "NS" else (r[2] + .5, r[3] - .5) for s in sd}, H2, [], step=2.1, hi=.55); Y.shell(G, "gate house", r, .2, [(c, yb, "lacquer", .04), (yb, so, "plaster", 0)], H2, sd); Y.battens(G, r, c, yb, H2, sd, out=.04)
        for h in H: Y.lattice(G, r, .2, *h)
    r = (12.0, 19.35, 6.45, 9.7); Y.shell(G, "gate house", r, .2, [(c, yb, "lacquer", .04), (yb, so, "plaster", 0)], [], "W"); Y.battens(G, r, c, yb, [], "W", out=.04)
    Y.hipgable(G, (0, 13.2, 0, 6.45), 1.1, 6.25, 9.1, 1.5, "x", name="gate top", ends=("gable", ("cut", 0)), rh=.45, v=.32); Y.hipgable(G, b, 1.1, 6.25, 9.35, 1.6, "z", name="gate wing", rh=.45, v=.32)
    Y.slope(G, 7.45, 7.95, "S", 7.6, 1.75, lambda e: 3.95 + .62 * e / 1.75 * (.9 + .1 * e), ("cut", 0), ("cut", 0), over=1.4, t=.12)
    Y.block("inner boards", "gate house floor", G, .15, 19.2, .15, 6.3, 3.52, 3.66)
    for r in ((.2, 19.1, .2, 6.2), (12.3, 19.1, 6.2, 9.5)): [Y.block("inner boards", f"gate house ceiling{', upper' if i else ''}", G, r[0] + i, r[1] - i, r[2] + i, r[3] - i, y, y + .07) for y, i in ((5.45, 0), (7.1, .9))]; [Y.block("timber b", "gate house struts", G, x - .08, x + .08, z - .08, z + .08, 5.5, 7.12) for x in (r[0] + 1.1, (r[0] + r[1]) / 2, r[1] - 1.1) for z in (r[2] + 1.1, r[3] - 1.1)]
    for x in (5.1, 9.8):      # (the mirror posts, bound with brass, and their struts)
        Y.block("gate wood", "gate posts", G, x - .3, x + .3, 4.3, 4.72, .12, 3.52); Y.block("steps", "gate post footings", G, x - .42, x + .42, 4.15, 4.87, -.05, .14)
        for y in (.3, 2.5, 3.1): Y.block("brass", "gate post bands", G, x - .32, x + .32, 4.28, 4.74, y, y + (.3 if y > 3 else .1))
        for z in (1.0, 6.3): Y.block("gate wood", "gate back posts", G, x - .17, x + .17, z - .17, z + .17, 0, 3.52)
    for x in (4.45, 10.45): Y.block("gate wood", "gate side posts", G, x - .16, x + .16, 4.35, 4.67, 0, 3.52); Y.block("gate wood", "gate side boards", G, min(x, 4.8 if x < 7 else 10.1), max(x, 4.8 if x < 7 else 10.1), 4.44, 4.56, .05, 3.2)
    Y.block("gate wood", "gate lintel", G, 4.3, 10.6, 4.25, 4.77, 3.12, 3.54)
    for x in (4.6, 5.8, 7.0, 7.9, 9.1, 10.3): Y.block("gate wood", "gate ceiling beams", G, x - .12, x + .12, .3, 6.9, 3.3, 3.52)
    DOORS.append((G.place(7.45, 0, 4.4, 0), 4.05, 3.1, {"style": "gate"}))
    C = Frame(93.2, 60.95, -.16)
    for x in (-2.35, 2.35):
        Y.block("gate wood", "second gate posts", C, x - .25, x + .25, .3, .68, 0, 3.65); Y.block("gate wood", "second gate back posts", C, x - .14, x + .14, -1.65, -1.37, 0, 2.7); Y.block("gate wood", "second gate ties", C, x - .08, x + .08, -1.5, .4, 2.3, 2.52); Y.block("gate wood", "second gate ties", C, x - .08, x + .08, -1.5, .4, .7, .85)
        Y.block("brass", "gate post bands", C, x - .27, x + .27, .28, .7, .25, .35); Y.block("brass", "gate post bands", C, x - .27, x + .27, .28, .7, 2.7, 2.95)
        Y.hipgable(C, (x - .45, x + .45, -1.9, .2), .35, 2.78, 3.3, 0, "z", name="second gate wing roof", ends=(("cut", 0), ("cut", 0)), lift=0, rh=.25)
        for s in (-1, 1): Y.block("gate wood", "second gate side boards", C, x + (.25 if x > 0 else -.95), x + (.95 if x > 0 else -.25), .44, .54, 0, 2.9)
    Y.block("gate wood", "second gate lintel", C, -3.2, 3.2, .28, .7, 3.0, 3.4); Y.block("gate wood", "second gate lintel", C, -3.3, 3.3, .36, .62, 3.62, 3.85)
    for z in (-.5, 1.5): Y.block("gate wood", "second gate purlins", C, -3.4, 3.4, z - .1, z + .1, 3.6, 3.88)
    for x in (-2.9, -1.2, 0, 1.2, 2.9): Y.block("gate wood", "second gate rafters", C, x - .1, x + .1, -.75, 1.7, 3.4, 3.62)
    Y.hipgable(C, (-3.0, 3.0, -.55, 1.55), .75, 3.8, 5.05, 0, "x", name="second gate", ends=(("cut", 0), ("cut", 0)), lift=0, rh=.42)
    for s in (-1, 1): Y.gable(C.place(s * 3.45, 0, .5, s * PI / 2), 1.65, lambda u: 3.8 + 1.25 * (.7 * (1 - abs(u) / 1.8) + .3 * (1 - abs(u) / 1.8) ** 2) - .14, .3, 3.85, "plaster", key="second gate")
    DOORS.append((C.place(0, 0, .49, 0), 4.1, 2.95, {"style": "gate"}))
    # the walls of the court, and along the bailey's east side
    e = lambda x: C.pt(x, .5); w = lambda x, z: G.pt(x, z)
    dobei(Y, [e(-3.2), (83.7, 59.4), (87.0, 42.96), (96.3, 44.7), w(-.3, 4.0)], name="court wall"); dobei(Y, [e(3.2), (113.2, 63.4), (117.3, 52.9)], name="court wall")
    dobei(Y, [(121.0, 53.2), (129.9, 16.3), (126.7, 14.6), (132.4, -77.3), (105.5, -79.6)], name="bailey wall", loops=False, fine=False)
    dobei(Y, [(98.6, -81.6), (40, -78.8), (-36.0, -75.4), (-35.3, -46.4)], name="bailey wall", loops=False, fine=False); dobei(Y, [(-35.2, -41.2), (-35.2, -38.0), (-9.3, -40.4)], name="bailey wall", loops=False, fine=False)


# ---- the finish and the files ---------------------------------------------------------------------------------------
def tone(role, **k): return (role, k)


LACQ = ["#121215", "#2b2c31", "#1d1e22", "#3e4046"]
TIM = {"a": ["#4a3527", "#61472f", "#563e2c", "#6d5139"], "b": ["#3a2b22", "#4d3a2c", "#443226", "#594535"], "c": ["#59432e", "#745839", "#674d34", "#826544"]}
CYP = ["#6d4c2e", "#b98e60", "#a57a4e", "#cba878"]


def rules(role):
    P = [{"parts": role["none"]}] if False else []
    def add(r, **k): P.append({"parts": list(role[r]), **k}) if role.get(r) else None
    wood = lambda pal, turn=0, pat="timber/wood", **k: {"pattern": pat, "palette": pal, "turn": turn, **k}
    P.append({"parts": ["gable roofs"], "surface": "wall", "side": "in", "pattern": "timber/planks", "palette": TIM["b"], "_about": "the gables' roof boards seen from their rooms"}); add("tiles", surface="ceiling", pattern="stone/plaster", palette="plaster-white", _about="the eaves plastered white underneath")
    add("tiles", pattern="timber/weatherboard", palette=["#34383d", "#5d6369", "#4d5359", "#71777d"], scale=.8, _about="the flat tiles between the rolls: their courses")
    add("tiles plain", pattern="roofs/tube tiles", palette="kawara")
    add("rolls", pattern="stone/plaster", palette=["#6a7076", "#585e64", "#7d8389", "#4a4f55"], scale=.7, _about="the cover tiles of grey smoked clay"); add("ridges", pattern="stone/plaster", palette=["#5a6066", "#484d53", "#6e747a", "#3a3f44"], scale=.6)
    add("eaves", pattern="stone/plaster", palette="plaster-white"); 
    for r in ("lacquer",): add(r, side="in", pattern="timber/planks", palette=TIM["c"], _about="the walls inside: boards"); add(r, pattern="timber/weatherboard", palette=LACQ, scale=.8, _about="weatherboards under black lacquer, renewed every autumn")
    add("lacquer rib", surface="floor", color="#3c3e45", accent="#2a2c31", pat="plaster"); add("lacquer rib", pattern="timber/wood", palette=["#17171a", "#303136", "#232428", "#45474d"], turn=90)
    add("plaster", pattern="stone/plaster", palette="plaster-white"); add("plaster in", pattern="stone/plaster", palette=["#e6dfcd", "#d8d0bb", "#eee8d9", "#c5bba3"])
    add("inner boards", pattern="timber/planks", palette=TIM["b"]); add("gable field", side="in", pattern="timber/planks", palette=TIM["b"]); add("gable field", pattern="timber/planks", palette=LACQ, turn=90); add("gable ribs", pattern="timber/wood", palette=["#1b1b1f", "#36373c", "#292a2f", "#4a4c52"])
    add("bars", **wood(["#2a221c", "#53463a", "#41362c", "#685a4a"], 90))
    for t, pal in TIM.items():
        add(f"timber {t}", **wood(pal, 90)); add(f"timber {t} x", **wood(pal)); add(f"timber {t} z", surface="wall", **wood(pal)); add(f"timber {t} z", **wood(pal, 90))
    add("cypress", **wood(CYP, 90, "timber/wood")); add("cypress x", **wood(CYP, 0, "timber/wood")); add("cypress z", surface="wall", **wood(CYP, 0, "timber/wood")); add("cypress z", **wood(CYP, 90, "timber/wood"))
    add("moon wood", **wood(["#4a2c1c", "#7a4a30", "#683d27", "#8f5b3e"], 90, "timber/wood")); add("moon wood x", **wood(["#4a2c1c", "#7a4a30", "#683d27", "#8f5b3e"], 0, "timber/wood")); add("mairado", **wood(["#4a2c1c", "#8a5637", "#74452b", "#a06a47"], 0, "timber/wood")); add("case wood", **wood("walnut", 0, "timber/wood")); add("roof wood", **wood("oak-grey"))
    add("floor", surface="floor", pattern="timber/planks", palette=["#35271b", "#735a3f", "#624a33", "#86694a"], _about="wide boards trodden to a shine"); add("floor", pattern="timber/planks", palette=TIM["b"]); add("stairs", **wood(["#5a432f", "#73583d", "#664d36", "#80644a"])); add("ceiling", pattern="timber/planks", palette=TIM["b"]); add("ceiling pale", pattern="timber/planks", palette=CYP)
    add("tatami", surface="floor", pattern="fabrics/straw", palette=["#8f8a55", "#c2b87c", "#b3a96d", "#d0c78e"], scale=.5); add("tatami", color="#b3a96d", accent="#8f8a55", pat="plaster"); add("tatami turned", surface="floor", pattern="fabrics/straw", palette=["#8f8a55", "#c2b87c", "#b3a96d", "#d0c78e"], scale=.5, turn=90); add("tatami turned", color="#b3a96d", accent="#8f8a55", pat="plaster")
    add("tatami edge", color="#26324a", accent="#1b2436", pat="plaster"); add("blinds", pattern="timber/boards", palette=["#6d5a30", "#b59c5e", "#a28a50", "#c8b073"], scale=.12); add("silk", color="#4e2f55", accent="#3a2240", pat="plaster"); add("straw", pattern="fabrics/straw", palette="straw", scale=.4); add("paper", color="#efe9da", accent="#ddd5c2", pat="plaster"); add("red felt", color="#9c2a24", accent="#7d1f1b", pat="plaster")
    add("iron", color="#2d2f33", accent="#1f2124", pat="plaster"); add("brass", color="#b08a3c", accent="#7e6128", pat="plaster"); add("glass", color="#c9d6d6", accent="#b6c6c6", pat="plaster")
    add("vermilion", pattern="materials/lacquer", palette=["#a32c18", "#c63a20", "#b5331c", "#d9553a"]); add("vermilion floor", surface="floor", pattern="timber/planks", palette=["#4a2a1c", "#87543a", "#74452e", "#9b6a4c"]); add("vermilion floor", pattern="materials/lacquer", palette=["#a32c18", "#c63a20", "#b5331c", "#d9553a"]); add("boat ceiling", pattern="timber/planks", palette=["#7a2c18", "#b04a2a", "#9c3f23", "#c25f3d"])
    add("bridge deck", surface="floor", pattern="timber/planks", palette="oak-grey", turn=90); add("bridge deck", pattern="materials/lacquer", palette=["#a32c18", "#c63a20", "#b5331c", "#d9553a"]); add("gate wood", **wood(["#2a1a14", "#5e3a2b", "#4a2d21", "#74503d"], 90))
    for i, pal in enumerate((["#8b8478", "#766f64", "#9d968a", "#5f594f"], ["#978669", "#837257", "#a9987c", "#695a45"], ["#81847c", "#6d7068", "#949789", "#575a53"])): add(f"stones {i + 1}", pattern="stone/plaster", palette=pal, scale=.6)
    add("base core", pattern="stone/rubble", palette=["#4c483f", "#5b564b", "#3e3a33", "#2c2923"]); add("base stone", pattern="stone/rubble", palette=["#8b8478", "#766f64", "#9d968a", "#5f594f"]); add("wall foot", pattern="stone/field rubble", palette=["#8b8478", "#766f64", "#9d968a", "#5f594f"])
    add("steps", pattern="floors/flagstones", palette=["#8f897d", "#7d776b", "#a19b8e", "#5f594f"])
    add("gravel", surface="floor", pattern="stone/sand", palette=["#a9a496", "#9c9789", "#b6b1a3", "#878274"], scale=1.5); add("gravel", pattern="stone/field rubble", palette=["#8b8478", "#766f64", "#9d968a", "#4f4a41"], scale=1.6, _about="the moat's walls")
    add("water", color="#54696a", accent="#42585a", pat="plaster")
    add("bank", surface="floor", pattern="materials/grass", palette=["#7a8450", "#69743f", "#8b9460", "#566034"], scale=2); add("bank", pattern="stone/field rubble", palette=["#8b8478", "#766f64", "#9d968a", "#4f4a41"], scale=1.6); add("lawn", pattern="materials/grass", palette=["#8b9155", "#7a8247", "#9ca267", "#676f3a"], scale=2)
    add("bark", pattern="timber/bark", palette=["#2e2722", "#5b4e43", "#483d34", "#6f6153"], turn=90); add("needles 1", pattern="materials/grass", palette=["#3f5a38", "#324a2d", "#4f6b45", "#263a23"], scale=.6); add("needles 2", pattern="materials/grass", palette=["#4d6a40", "#3e5834", "#5f7d50", "#2f4628"], scale=.6)
    add("blossom 1", pattern="materials/grass", palette=["#efd3d8", "#e5c0c8", "#f8e6e9", "#d3a5b0"], scale=.6); add("blossom 2", pattern="materials/grass", palette=["#f4e0e3", "#ebccd2", "#fbf0f1", "#dcb4bd"], scale=.6); add("shrub 1", pattern="materials/grass", palette=["#4a6335", "#3b522a", "#5b7643", "#2c3f1f"], scale=.5); add("shrub 2", pattern="materials/grass", palette=["#5a6b3a", "#4a5a2e", "#6c7e4a", "#394722"], scale=.5)
    return P


ORDER = ["bank", "gravel", "water", "lawn", "base core", "stones", "base stone", "steps", "wall foot"]


def write(Y, DOORS):
    D = Doc(); rank = lambda n: next((i for i, r in enumerate(ORDER) if Y.of[n].startswith(r)), 99)
    foot = lambda d: (min(d["verts"][1::3]) if d["type"] == "mesh" else 0) + min(a[1] for a in d["at"])
    LATE = (("shachi", 4), ("hips|ridge$|ridge |finials|push-up|papers", 3), ("blind|purlins|suits|lacing", 2), ("inner boards|roof boards|cross beams|bent|braces|rafters|window bars|frames|battens|chests|brackets|flame|gable fields|eave boards", 1), ("barge|pendants", 1.5), ("ceiling, upper", 1), ("gate house struts", .5), ("nageshi", 1.8), ("king posts", .5), ("hatch rails", .5), ("^beams", .4), ("^posts", .3))
    late = lambda n: next((k for w, k in LATE if re.search(w, n)), 0)
    for n, d, about in sorted(Y.parts, key=lambda p: (rank(p[0]), late(p[0]), foot(p[1]))): D.add(n, d, about)      # (built from the ground up)
    D.add("castle doors", {"type": "marker", "role": "door", "at": [d[0] for d in DOORS], "data": {"w": [d[1] for d in DOORS], "h": [d[2] for d in DOORS]}})
    D.write("assets/architecture/matsumoto.json", "Matsumoto Castle", "MATSUMOTO CASTLE, Nagano, the \"Crow Castle\", AS IT STANDS TODAY (keep about 1594 under the Ishikawa; the south-east tower and the moon-viewing room 1633-38; restored 1950-55; the Black Gate rebuilt 1960 and 1989): "
            "the great keep, five roofs outside and six floors inside, 29.4 m over the bailey, the north-west small keep, the roofed passage between them, the south-east tower and the open moon-viewing room; black lacquered boards under white plaster; the base of uncut stones in the wide moat, the vermilion Uzumi bridge, the inner bailey with the outline of the palace burnt in 1727. "
            "In at the Black Gate, across the court and the garden, through the door in the passage and up six floors. Plans and heights: the measured drawings of 'Kokuho Matsumoto-jo' (Matsumoto City, 1930s); the castle's own pages; the site after OpenStreetMap " + ATTRIBUTION + ". The stairs are about 50 degrees, the steepest that can be walked (the real ones up to 61). (tools/archgen/matsumoto.py)",
            era="1594-1638", region="Japan, Nagano", signature=[n for n in ("keep base core", "keep 1 lacquer", "keep 6 lacquer", "south gable ridge", "shachi, the male", "vermilion railing", "moat water", "inui 4 lacquer") if n in D.parts],
            facts={"keep": {"parts": ["keep top ridge"], "top": r4(29.4 + Y0), "src": "29.4 m over the bailey (the castle's page), and the bailey's height over the moat"}})
    path = os.path.join(ROOT, "assets/architecture/matsumoto.json"); text = re.sub(r"\[\s+(-?[\d.][^\[\]{}\"]*?)\s+\]", lambda m: "[" + re.sub(r",\s+", ",", m[1]) + "]", open(path).read()); open(path, "w").write(re.sub(r"(\d)\.0(?=[,\]])", r"\1", text))
    write_json("assets/finishes/matsumoto.json", {"name": "Matsumoto Castle", "building": "architecture/matsumoto", "_about": "Matsumoto (tools/archgen/matsumoto.py): black lacquered weatherboards, white plaster, grey smoked tiles, old pine and cypress inside, vermilion on the moon-viewing room and the bridge.", "stone": {"color": "#8b8478", "accent": "#6f695e", "pat": "ashlar"}, "rules": rules(Y.role)})
    write_json("assets/doors/matsumoto.json", {"name": "Matsumoto Castle", "building": "matsumoto", "_about": "the gates and the keep's entrance under iron plates; inside, doors of dark boards",
        "doors": [{"markers": True, "near": [[r4(d[0][0]), r4(d[0][2])] for d in DOORS if bool(d[3]) == out], **look} for out, look in ((True, {"style": "japanese-castle"}), (False, {"look": "boards", "color": "#4a3324", "accent": "#1c1a19", "leaves": 2}))]})
    index_add(("Architecture", "architecture/matsumoto"), ("Finishes", "finishes/matsumoto"), ("Doors", "doors/matsumoto"))
    print("json", os.path.getsize(path) // 1000, "kB")
