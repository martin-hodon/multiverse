"""THE CLIFF OF THE TREVI FOUNTAIN (trevi.py): the reefs of travertine that grow out of the palace's foot, the shells of Oceanus' chariot, the three wide basins
one under the other, the carved plants, the vase called the Ace of Cups, the lovers' little fountain, and the water."""
from trevi_kit import *
from trevi_clay import A, Clay, cloth, curve, frame, kept, leaf, lerp, merge, nets, rot, show, turned, unit
import inspect

SHORE = [(-24.4, 4.6), (-21.6, 6.0), (-20.4, 9.6), (-17.6, 9.9), (-15.2, 7.6), (-12.2, 8.6), (-9.0, 11.4), (-5.4, 11.9), (-4.9, 9.0), (4.9, 9.0), (5.8, 11.8), (9.4, 12.6), (12.4, 11.0), (14.6, 8.8), (17.6, 8.2), (18.9, 9.6), (20.4, 9.0), (21.8, 11.4)]      # (where the rock meets the water; between the points it is broken)
BOWLS = [((0, 5.7), 2.55, 1.9, 1.62), ((0, 6.3), 3.35, 2.3, 1.12), ((0, 6.5), 4.75, 3.75, .42)]      # the three lips: middle, half width, depth, height


def height(x, z):
    """how high the rock stands at a place, before it is broken into blocks"""
    s = np.interp(x, [p[0] for p in SHORE], [p[1] for p in SHORE]); d = s - z
    back = np.interp(x, [-24.6, -21.5, -18, -15, -12.5, -9.5, -8, -3, 3, 8, 9.8, 12.5, 15.5, 18, 20.5, 22.5, 24.4], [2.4, 3.9, 2.6, 3.5, 2.2, 3.4, 1.9, 2.4, 2.4, 1.9, 3.7, 2.7, 1.9, 2.9, 4.6, 4.9, 3.6])
    t = np.clip(d / np.maximum(s, 1), 0, 1); h = -1.7 + (back + 1.7) * np.minimum(1, t * 1.9 + .16) ** .72
    return np.where(d < 0, -4 - 0 * x, h + .55 * np.sin(x * 1.13 + z * .4) * np.sin(z * .9 + x * .31) + .3 * np.sin(x * 2.7 - z * 1.7))


def bowl_dist(x, z): return min((math.hypot((x - c[0]) / a, (z - c[1]) / b) if z > c[1] else abs(x - c[0]) / a) for (c, a, b, y) in BOWLS)


def reef():
    """slabs of travertine in their beds, broken and tipped, one over the other, cut by the facade's plane"""
    q = np.random.default_rng(12); cell = .165; lo = A(-25.2, -2.9, -.6); n = tuple(np.ceil((A(26.4, 5.9, 21.0) - lo) / cell).astype(int)); X = [lo[i] + cell * np.arange(n[i]) for i in range(3)]
    gx, gz = np.meshgrid(X[0], X[2], indexing="ij"); H = height(gx, gz) - .75; F = np.clip(X[1][None, :, None] - H[:, None, :], -3, 3).astype(np.float32); F = np.maximum(F, 0 - (np.interp(gx, [p[0] for p in SHORE], [p[1] for p in SHORE]) - .5 - gz)[:, None, :])
    B = []
    for x in np.arange(-24.3, 22.6, .92):
        sh = float(np.interp(x, [p[0] for p in SHORE], [p[1] for p in SHORE]))
        for z in np.arange(.7, sh + .4, 1.05):
            px, pz = x + q.uniform(-.45, .45), z + q.uniform(-.4, .4); h = float(height(np.array(px), np.array(min(pz, sh - .1))))
            if abs(px) < 5.6 and pz > 9.2 or bowl_dist(px, pz) < 1.0 and pz > 5.6: continue
            if abs(px) < 3.4 and pz < 5: h = min(h, 2.2)
            for k in range(1 + (pz > sh - 2.6)): B.append((px, h - .32 - k * q.uniform(.7, 1.1), pz + .25 * k, q.uniform(.85, 1.9), q.uniform(.2, .46), q.uniform(.75, 1.4), q.uniform(-40, 40), q.uniform(-13, 13), q.uniform(-10, 10)))
    for z in np.arange(1.2, 20.5, 1.0):      # (the arm along the retaining wall of the Via della Stamperia, the Ace of Cups on it)
        w = 24.4 - z * .235; h = np.interp(z, [0, 4, 8, 10.5, 13, 17, 21], [4.2, 4.4, 3.2, 2.3, 1.9, .9, -.4]); B += [(w - .9 + q.uniform(-.3, .3), h - .4 - 1.0 * k, z + q.uniform(-.3, .3), q.uniform(.7, 1.15), q.uniform(.4, .62), q.uniform(.75, 1.2), q.uniform(-35, 35), q.uniform(-12, 12), q.uniform(-9, 9)) for k in range(int(h + 3.2))]
    for x, z in ((-19.2, 11.2), (-14.9, 9.4), (-7.2, 12.9), (6.9, 13.4), (11.6, 12.6), (18.9, 11.4), (13.6, 10.4)): B.append((x, -1.72, z, .8, .4, .6, q.uniform(-40, 40), 6, -5))      # (single stones in the water)
    for px, py, pz, a, b, c, yaw, p, r in B:
        R = rot((0, 1, 0), yaw) @ rot((1, 0, 0), p) @ rot((0, 0, 1), r); e = np.abs(R) @ A(a, b, c) + .3; o = A(px, py, pz); i0 = [max(0, int((o[i] - e[i] - lo[i]) / cell)) for i in range(3)]; i1 = [min(n[i], int((o[i] + e[i] - lo[i]) / cell) + 2) for i in range(3)]
        if any(u >= v for u, v in zip(i0, i1)): continue
        P = np.stack(np.meshgrid(*[X[i][i0[i]:i1[i]] for i in range(3)], indexing="ij"), -1) - o; L = P @ R; Q = np.abs(L) - A(a, b, c); cut = (np.abs(L[..., 0]) / a + np.abs(L[..., 2]) / c - 1.32) * .55 * min(a, c); d = np.maximum(np.maximum(Q.max(-1), cut), (np.abs(L[..., 1]) / b + np.abs(L[..., 0]) / a - 1.62) * .4 * b * 1.6)
        sl = tuple(slice(u, v) for u, v in zip(i0, i1)); g = F[sl]; k = .03; h = np.clip(.5 + .5 * (g - d) / k, 0, 1); F[sl] = g * (1 - h) + d * h - k * h * (1 - h)
    P = np.stack(np.meshgrid(*X, indexing="ij"), -1); w = sum(a * np.sin(P @ A(*d) + f) for a, d, f in ((.03, (2.1, 1.3, 1.7), 0), (.028, (-1.7, 3.1, 2.3), 1), (.022, (4.3, 1.1, -3.9), 2), (.02, (-3.7, 5.3, 4.9), 3))); F = F + w.astype(np.float32) + .03 * np.sin(P[..., 1] * 13 + 2 * w * 20).astype(np.float32)
    wall = 24.35 - P[..., 2] * .235; F = np.maximum(F, .06 - P[..., 2]); F = np.maximum(F, P[..., 0] - np.minimum(wall, 24.5)); F = np.maximum(F, -24.5 - P[..., 0]); F = np.maximum(F, -2.55 - P[..., 1])
    # (room for the bowls: inside a lip nothing stands higher than it)
    for (cx, cz), a, b, y in BOWLS: r = np.sqrt(((P[..., 0] - cx) / a) ** 2 + (np.maximum(P[..., 2] - cz, 0) / b) ** 2); F = np.maximum(F, np.where(P[..., 2] > 5.55, np.minimum((1.1 - r) * 2, P[..., 1] + 1.95) if y < 1 else np.minimum(1.1 - r, P[..., 1] - (y - .6)), -9))
    V, T = nets(F, lo, cell, 0); return thin(V, T, 30000)


def top(m):
    """the rock's height at a place, from its mesh"""
    V, T = m; P = V[T]; lo, hi = P[:, :, [0, 2]].min(1), P[:, :, [0, 2]].max(1)
    def f(x, z, d=-9.):
        k = np.where((lo[:, 0] <= x) & (hi[:, 0] >= x) & (lo[:, 1] <= z) & (hi[:, 1] >= z))[0]; best = d
        for t in P[k]:
            a, b, c = t; D = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(D) < 1e-9: continue
            u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / D; v = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / D
            if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: best = max(best, a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))
        return best
    return f


# ---- the chariot of shells --------------------------------------------------------------------------------------------
def chariot():
    """the great shell standing open behind him, two others curling down on either side of a ribbed tongue: scallops, their ribs running to a waved rim"""
    out = []; fan = lambda h, rims, folds, amp, o, seed, bulge=.0, t=.13, m=11: cloth([[h, lerp(h, r, .4) + A(*bulge) * .7, lerp(h, r, .75) + A(*bulge), r, A(*r) + A(*c)] for r, c in rims], folds, amp, o, m, 5, seed, (.25, 1.15), .3, t, sharp=.7)
    out.append(fan(A(0, 5.1, .15), [((-3.0, 4.9, .95), (-.12, -.1, .3)), ((-3.15, 6.2, .5), (-.28, .02, .35)), ((-2.75, 7.5, -.1), (-.25, .1, .35)), ((-1.7, 8.75, -.75), (-.15, .22, .3)), ((-.2, 9.0, -1.1), (0, .25, .3)), ((1.5, 8.9, -.85), (.12, .22, .3)), ((2.7, 7.8, -.2), (.25, .1, .35)), ((3.2, 6.3, .45), (.28, .0, .35)), ((3.0, 4.9, .95), (.12, -.1, .3))], 15, .12, (0, 0, 1), 2, (0, .0, -.55)))
    for s in (-1, 1):
        out.append(fan(A(s * .45, 4.3, 1.5), [((s * .75, 2.05, 4.15), (0, -.12, .2)), ((s * 1.9, 2.2, 3.9), (s * .05, .1, .3)), ((s * 3.1, 2.5, 3.5), (s * .18, .16, .25)), ((s * 3.95, 3.1, 2.9), (s * .25, .2, .12)), ((s * 3.9, 3.9, 2.2), (s * .25, .22, .02)), ((s * 3.2, 4.6, 1.6), (s * .2, .25, 0))], 9, .11, (s * .3, .5, 1), 5 + s, (0, .32, .42)))
        out.append(fan(A(s * .5, 4.9, 1.2), [((s * .95, 4.0, 2.75), (s * .1, .05, .3)), ((s * 1.9, 4.75, 2.45), (s * .2, .2, .25)), ((s * 2.55, 5.45, 1.75), (s * .25, .22, .1)), ((s * 2.6, 5.75, .9), (s * .25, .2, 0))], 6, .085, (s * .2, .7, 1), 8 + s, (0, .1, .3)))
    c = Clay().cone((0, 5.0, .7), .95, (0, 4.2, 1.6), .95, .2).cone((0, 4.2, 1.6), .95, (0, 2.6, 2.9), .75, .2).cone((-1.6, 4.2, 1.0), .8, (1.6, 4.2, 1.0), .8, .3).cone((-2.4, 2.9, 1.8), .9, (2.4, 2.9, 1.8), .9, .3).cone((-1.8, 5.0, .2), .5, (1.8, 5.0, .2), .5, .2).ell((0, 5.02, .85), (1.15, .42, 1.0), k=.1); c.warp(lambda P: .035 * np.sin(P[:, 1] * 7 + 2 * np.sin(P[:, 0] * 3)) + .03 * np.sin(P[:, 0] * 9 + P[:, 2] * 3)); out.append(thin(*c.skin(.13), 2600))
    out.append(cloth([[(s_, 5.3, 1.35 - abs(s_) * .3), (s_ * 1.1, 4.75, 2.35 - abs(s_) * .3), (s_ * 1.15, 3.7, 3.15 - abs(s_) * .4), (s_ * 1.05, 2.5, 3.95 - abs(s_) * .3), (s_ * .95, 1.95, 4.0 - abs(s_) * .3)] for s_ in (-.75, -.4, 0, .4, .75)], 5, .1, (0, .3, 1), 13, 6, 4, (.4, 1), .3, .12)); return merge(out)


def bowls():
    """the three lips with their hollow undersides, and the drum of rough stone under the lowest"""
    out = []; q = np.random.default_rng(4)
    for i, ((cx, cz), a, b, y) in enumerate(BOWLS):
        n = 40; foot = BOWLS[i + 1][3] - .12 if i < 2 else -2.4; prof = [(.9, y - .16), (.955, y - .13), (.975, y + .0), (1.0, y - .005), (1.02, y - .08), (.985, y - .2), (.93, y - .32), (.9, y - .5)] + ([(.88, foot)] if i < 2 else [(.93, -.55), (.9, -1.1), (.96, -1.7), (1.0, foot)]); V = []
        for k, (r, h) in enumerate(prof):
            for j in range(n + 1): t = PI * j / n; w = 1 + (.012 * math.sin(j * 2.3 + i) + .01 * math.sin(j * .9)) + (.035 * math.sin(j * 1.7 + h * 3) + .03 * math.sin(j * .7 - h * 5) if k > 6 else 0); V.append((cx - a * r * w * math.cos(t), h, cz + b * r * w * math.sin(t) - (0 if 0 < j < n else .9)))
        T = []
        for k in range(len(prof) - 1):
            for j in range(n): p = k * (n + 1) + j; T += [(p, p + n + 2, p + 1), (p, p + n + 1, p + n + 2)]
        out.append((np.array(V), np.array(T)))
    return merge(out)


# ---- the plants, carved in the same stone -----------------------------------------------------------------------------
def plant(kind, seed=1):
    """one of the thirty: a metre or so high, about its root"""
    q = random.Random(seed); out = []; c = Clay(); U = lambda a, e: A(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))
    def lobes(p, d, L, up, n=5, w=.3): s = np.cross(d, up); [out.append(leaf([p, p + (d * math.cos(b) + s * math.sin(b)) * L * (1 - .35 * abs(b)) * .55, p + (d * math.cos(b) + s * math.sin(b)) * L * (1 - .35 * abs(b)) - up * L * .08], [.03, L * w, .02], up, .02, 1)) for b in np.linspace(-1.1, 1.1, n)]
    if kind in ("fig", "vine", "ivy", "oak", "caper"):
        N, H, L = dict(fig=(2, 1.5, .6), vine=(2, 1.3, .46), ivy=(3, 1.0, .3), oak=(1, 2.4, .5), caper=(3, .9, .28))[kind]
        for i in range(N):
            a = i / N * 6.28 + q.uniform(-.4, .4); up = .5 if kind in ("ivy", "vine", "caper") else 1.1; P = curve([(0, -.25, 0), U(a, up) * H * .5, U(a, up - .35) * H, U(a + .4, up - .8) * H * 1.2], 7); c.chain(P, np.linspace(.09 if kind in ("fig", "oak") else .065, .045, 7), .02)
            for j in range(2, 7) if kind != "ivy" else (2, 4, 6):
                for s in (-1, 1): d = unit(P[j] - P[j - 1] + U(a + s * 1.3, .3) * .8 * np.linalg.norm(P[j] - P[j - 1]) * 2.); lobes(P[j], d, L * q.uniform(.8, 1.15), unit(U(a, .9)), 3, .4 if kind != "oak" else .5)
        if kind == "vine": [c.ball((.45 + .1 * math.sin(i * 2.4) * (1 - i / 18), .2 - .04 * i, .3 + .1 * math.cos(i * 2.4) * (1 - i / 18)), .062, .01) for i in range(14)]
        if kind == "fig": [c.ball(U(i * 1.3, .6) * .8, .07, .01) for i in range(4)]
    if kind == "pear":
        for i in range(8): a = q.uniform(0, 6.28); b = A(math.cos(a) * .28, .28 + .3 * (i % 4), math.sin(a) * .2); t = b + U(a, 1.0) * .22; c.ell(t, (.23, .3, .085), rot((0, 1, 0), q.uniform(-60, 60)) @ rot((0, 0, 1), q.uniform(-35, 35)), .02); [c.ball(t + U(a + k, 1.1) * .3, .045, .01) for k in (-.5, .3)]
        c.cone((0, -.25, 0), .14, (0, .5, 0), .12, .05)
    if kind in ("reed", "calla"):
        for i in range(11 if kind == "reed" else 8): a = q.uniform(0, 6.28); L = q.uniform(1.1, 1.8) if kind == "reed" else q.uniform(.7, 1.1); out.append(leaf([(0, -.2, 0), U(a, 1.35) * L * .6, U(a, 1.0) * L, U(a, .65) * L * 1.12], [.06, .11 if kind == "reed" else .3, .08 if kind == "reed" else .26, .01], U(a + PI, .5), .02, 1, 6))
        if kind == "reed": [c.cone(U(i * 2.1, 1.4) * .1, .045, U(i * 2.1, 1.45) * 1.7, .038, .01).cone(U(i * 2.1, 1.45) * 1.65, .07, U(i * 2.1, 1.45) * 1.95, .06, .01) for i in range(3)]
    if kind in ("artichoke", "mullein", "water"):
        n, L, w = dict(artichoke=(16, .75, .2), mullein=(14, .7, .26), water=(7, .8, .55))[kind]
        for i in range(n): a = i * 2.4; e = .25 + .9 * i / n if kind != "water" else .35; out.append(leaf([(0, -.1, 0), U(a, e + .45) * L * .5, U(a, e + .1) * L, U(a, e - .35) * L * 1.15], [.06, w, w * .85, .02], U(a + PI, 1.0) if e < 1 else U(a + PI, .2), .02, 1, 6))
        if kind == "artichoke": c.ell((0, .95, 0), (.17, .2, .17)).cone((0, 0, 0), .05, (0, .9, 0), .05, .03); [out.append(leaf([A(*((.15 * math.cos(b), .85 + .07 * (i // 6), .15 * math.sin(b)))), A(.17 * math.cos(b), 1.0 + .07 * (i // 6), .17 * math.sin(b)), A(.09 * math.cos(b), 1.12 + .07 * (i // 6), .09 * math.sin(b))], [.1, .11, .01], (math.cos(b), .2, math.sin(b)), .02, 1)) for i in range(18) for b in [i * 1.047 + (i // 6) * .5]]
        if kind == "mullein": c.cone((0, 0, 0), .06, (0, 1.6, 0), .05, .02); [c.ball((.06 * math.cos(i * 2.4), .7 + .055 * i, .06 * math.sin(i * 2.4)), .045, .01) for i in range(17)]
    if c.p: s = c.skin(.055); out.append(thin(*s, 280) if len(s[1]) > 280 else s)
    return merge(out)


PLANTS = [("fig", -20.6, 3.6, 1.1), ("ivy", -23.4, 2.6, 1.2), ("caper", -17.8, 2.2, 1.), ("oak", 9.6, 3.1, 1.15), ("pear", -12.0, 3.4, 1.05), ("reed", -9.6, 7.4, .9), ("artichoke", -14.6, 4.2, .9), ("mullein", -19.0, 5.6, .8), ("ivy", -10.2, 2.0, 1.), ("vine", 12.6, 4.2, 1.2), ("calla", 8.8, 7.4, .9), ("water", 10.6, 9.0, 1.), ("fig", 20.6, 3.4, 1.2), ("ivy", 17.4, 2.0, 1.1), ("reed", 13.8, 6.4, .9), ("caper", 15.4, 3.4, .9), ("pear", 22.2, 6.6, 1.), ("ivy", 22.4, 12.4, 1.),
          ("artichoke", 17.0, 5.0, .8), ("mullein", 19.4, 6.0, .85), ("water", -7.6, 9.6, .9), ("calla", -12.6, 6.4, .85), ("vine", -16.4, 5.4, 1.), ("caper", 11.2, 6.2, .9), ("ivy", -21.8, 4.6, .9), ("reed", 20.8, 8.6, .8), ("caper", 21.6, 15.0, .9), ("water", 14.2, 8.0, .8), ("artichoke", -9.0, 4.2, .75), ("fig", -14.0, 1.8, .9), ("oak", -8.9, 2.0, .8)]


def cup():
    """the Ace of Cups: a great vase of travertine, its lid like a rock, gadroons round its body"""
    m = M3(); m.lathe([(.55, 0), (.62, .1), (.4, .22), (.3, .42), (.42, .52), (.78, .78), (.98, 1.15), (1.02, 1.5), (.92, 1.72), (.8, 1.8), (.98, 1.9), (1.04, 2.02), (.9, 2.1), (.62, 2.22), (.3, 2.42), (.16, 2.5), (.22, 2.62), (.0, 2.75)], 22)
    for i in range(22): a = i / 22 * 2 * PI; m.beam((.6 * math.cos(a), .62, .6 * math.sin(a)), (.95 * math.cos(a), 1.12, .95 * math.sin(a)), .1, .1)
    for s in (-1, 1): m.rings([[(s * (1.02 + .3 * math.sin(t) + .07 * math.cos(b) * math.sin(t)), 1.32 + .34 * -math.cos(t) - .07 * math.cos(b) * math.cos(t), .07 * math.sin(b)) for b in [j * PI / 3 for j in range(6)]] for t in np.linspace(0, PI, 9)])
    return m


# ---- water ------------------------------------------------------------------------------------------------------------
def water(Y, f):
    n = 40; surf, falls, foam = M3(), M3(), M3(); q = random.Random(5)
    for i, ((cx, cz), a, b, y) in enumerate(BOWLS):
        rim = lambda k, r=1.: [(cx - a * r * math.cos(PI * j / n), k, cz + b * r * math.sin(PI * j / n)) for j in range(n + 1)]
        o = len(surf.V); P = rim(y + .025, .985); surf.V += [(cx, y + .025, cz - 1.2 if i == 0 else cz - .4)] + P; surf.F += [(o, o + j + 2, o + j + 1) for j in range(n)]
        low = BOWLS[i + 1][3] + .03 if i < 2 else WATER + .02; H = y - low; R = [(y + .03, .985), (y + .012, 1.045), (y - H * .12, 1.055), (y - H * .4, 1.068), (y - H * .7, 1.075), (low, 1.08)]; S = []
        for k, (h, r) in enumerate(R): S.append([(cx - a * (r + (.012 * math.sin(j * 2.7) + .008 * math.sin(j * 5.1)) * (k > 1)) * math.cos(PI * j / n), h, cz + b * (r + (.012 * math.sin(j * 2.7) + .008 * math.sin(j * 5.1)) * (k > 1)) * math.sin(PI * j / n)) for j in range(n + 1)])
        gap = {0, 1, n - 1, n - 2} if i == 2 else {0, n - 1}
        o = len(falls.V); falls.V += [p for r in S for p in r]
        for k in range(len(R) - 1):
            for j in range(n):
                if j in gap and k > 1: continue
                p = o + k * (n + 1) + j; falls.F += [(p, p + n + 2, p + 1), (p, p + n + 1, p + n + 2)]
        for j in range(n):      # (the white where it strikes)
            if j in gap: continue
            t = PI * (j + .5) / n; x, z = cx - a * 1.09 * math.cos(t), cz + b * 1.09 * math.sin(t); foam.lathe([(.0, low + .015), (.24 + .1 * q.random(), low + .02), (.13, low + .07 + .05 * q.random()), (0, low + .11)][1:], 5, x, z, turn=q.random())
    jets = [((-9.9, 1.1, 8.6), (-10.4, WATER, 10.6)), ((6.6, .4, 9.2), (7.1, WATER, 11.9)), ((-17.6, .3, 6.6), (-17.9, WATER, 9.2)), ((13.2, .5, 7.4), (13.6, WATER, 10.0)), ((17.9, .5, 6.9), (17.8, WATER, 9.4)), ((-6.2, .2, 9.6), (-6.4, WATER, 12.3))]
    for a, b in jets:      # (a thin vein from a cleft in the rock: thrown out, then falling)
        P = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t * t, a[2] + (b[2] - a[2]) * t) for t in [k / 7 for k in range(8)]]; P = [(x, max(y, f(x, z) + .03) if k < 7 else y, z) for k, (x, y, z) in enumerate(P)]; w = .14 if a[0] != 6.6 else .42; r = lambda t: w * (.5 + .7 * t); falls.rings([[(p[0] + r(k / 7) * math.cos(j * 2 * PI / 6), p[1] + .02 * math.sin(j * 2), p[2] + .055 * math.sin(j * 2 * PI / 6)) for j in range(6)] for k, p in enumerate(P)]); foam.lathe([(.38, b[1] + .015), (.2, b[1] + .09), (.02, b[1] + .13)], 7, b[0], b[2])
    Y.put("water bowl", "water in the bowls", surf); Y.put("water fall", "falling water", falls); Y.put("foam", "foam", foam); return jets


def build(Y):
    import trevi_clay, trevi_figures as fg
    src = lambda *f: "".join(inspect.getsource(x) for x in f); clay = inspect.getsource(trevi_clay); figs = clay + inspect.getsource(fg)
    R = fitted("reef", src(reef, height, bowl_dist) + str(SHORE) + str(BOWLS) + clay, reef, 24000); Y.put("rock", "scogliera", raw(R), None, "the cliff of carved travertine: Salvi's reefs, laid out after photographs and OpenStreetMap's shoreline, not a survey"); f = top(R)
    Y.put("rock wet", "bowls", raw(bowls())); Y.put("shell", "chariot of shells", raw(fitted("chariot", src(chariot) + clay, chariot, 9000)))
    at = defaultdict(list)
    for i, (k, x, z, s) in enumerate(PLANTS): y = f(x, z); at[k].append([r4(x), r4(max(y, WATER) - .06), r4(z), r4(i * 2.1), r4(s)])
    for k, P in at.items():
        m = fitted("plant-" + k, src(plant) + clay, lambda: plant(k), 700)
        for p in P: V, T = turned(m, rot((0, 1, 0), math.degrees(p[3])) * p[4], p[:3]); Y.put("rock plant", f"carved {dict(pear='prickly pear', water='colocasia', calla='arum').get(k, k)}", raw((V, T)), cantilever=True)
    y = min(f(21.4 + dx, 10.4 + dz) for dx in (-.4, 0, .4) for dz in (-.4, 0, .4)); Y.put("rock", "ace of cups", cup(), [[21.4, r4(y - .1), 10.4, .3]], "the vase the Romans call the Ace of Cups")
    O = fitted("oceanus", figs, fg.oceanus, 32000); s = 3.22; Y.put("marble", "oceanus", raw((O[0] * s + A(.05, 5.42, .95), O[1])), None, "Oceanus by Pietro Bracci, 1759-62, 5.8 m")
    for n, m in zip(("wild horse", "triton of the wild horse", "calm horse", "triton with the conch"), kept("group", figs, fg.group)): m = fitted(n, figs, lambda: m, 23000 if n.endswith("horse") and "triton" not in n else 18500); Y.put("marble", n, raw(m), None, "Pietro Bracci, 1759-62", cantilever=True)
    jets = water(Y, f); return f, jets


if __name__ == "__main__":
    import sys, trevi_figures as fg; out = sys.argv[1]; src = lambda *f: "".join(inspect.getsource(x) for x in f)
    R = reef(); print(len(R[1])); f = top(R); st = (.86, .8, .7); M = [(*R, st), (*chariot(), (.9, .83, .74)), (*bowls(), (.8, .7, .55))]; print([len(m[1]) for m in M]); O = fg.oceanus(); M.append((O[0] * 3.22 + A(.05, 5.42, .95), O[1])); M += [(*g,) for g in fg.group()]
    pl = 0
    for i, (k, x, z, s) in enumerate(PLANTS): m = plant(k); pl += len(m[1]); M.append((*turned(m, rot((0, 1, 0), i * 120) * s, (x, max(f(x, z), WATER) - .06, z)), (.8, .74, .64)))
    c = cup(); M.append((np.array(c.V) + A(21.4, f(21.4, 10.4) - .1, 10.4), np.array(c.F), st)); print("plants", pl)
    b = [(-26, WATER, 4), (24, WATER, 4), (24, WATER, 21), (-26, WATER, 21)]; M.append((np.array(b), np.array([(0, 2, 1), (0, 3, 2)]), (.45, .75, .78))); w = [(-25, -2, 0), (25, -2, 0), (25, 12, 0), (-25, 12, 0)]; M.append((np.array(w), np.array([(0, 1, 2), (0, 2, 3)]), (.75, .7, .62)))
    for i, (e, a, v, sz) in enumerate((((0, 3, 27), (0, 3, 3), 50, (1500, 620)), ((0, 3.6, 17), (0, 5, 2), 50, (900, 700)), ((-15, 3, 17), (-15, 1, 3), 50, (900, 700)), ((14, 3, 20), (17, 1.5, 4), 50, (900, 700)))): show(M, f"{out}/r{i}.png", e, a, v, sz)
    os.system(f"cd {out}; magick r1.png r2.png r3.png +append r123.png")
