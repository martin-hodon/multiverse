# SANSSOUCI'S CARVED FIGURES as `mesh` parts: Friedrich Christian Glume's bacchants and bacchantes who bear the garden front's
# entablature, the putti on the roof. Each is a field of rounded limbs (cones between two balls) melted together and skinned with
# surface nets -- one mesh of a couple of thousand points, placed many times. Schemes after the statues, not copies of them.
# A figure's frame: +z out of the wall, +x to its left hand's side of the page, y up, metres.
import math
import numpy as np


def field(prims, P):
    """the distance to the limbs (a, ra, b, rb, blend): the smooth least of the cones between balls"""
    d = np.full(P.shape[:-1], 9.0)
    for a, ra, b, rb, k in prims:
        a, b = np.array(a, float), np.array(b, float)
        ab = b - a
        t = np.clip(((P - a) @ ab) / max(1e-9, ab @ ab), 0, 1)
        e = np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
        h = np.clip(.5 + .5 * (d - e) / k, 0, 1)
        d = d * (1 - h) + e * h - k * h * (1 - h)
    return d


def skin(prims, cell, folds=None):
    """surface nets over the field: (verts, faces) as flat lists, the faces wound outward"""
    pts = np.array([p for a, ra, b, rb, k in prims for p in (a, b)], float)
    r = max(max(p[1], p[3]) for p in prims) + 3 * cell
    lo, hi = pts.min(0) - r, pts.max(0) + r
    n = np.ceil((hi - lo) / cell).astype(int) + 1
    G = np.stack(np.meshgrid(*[lo[i] + cell * np.arange(n[i]) for i in range(3)], indexing="ij"), -1)
    F = field(prims, G)
    if folds: F = F + folds(G)
    S = F < 0
    ix, V = -np.ones(n - 1, int), []
    corners = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    C = np.stack([S[i:n[0] - 1 + i, j:n[1] - 1 + j, k:n[2] - 1 + k] for i, j, k in corners], -1)
    for c in np.argwhere(C.any(-1) & ~C.all(-1)):
        q = []
        for p in range(8):
            for ax in range(3):
                o = corners[p]
                if o[ax]: continue
                a, b = c + o, c + o
                b[ax] += 1
                fa, fb = F[tuple(a)], F[tuple(b)]
                if (fa < 0) != (fb < 0): q.append(a + (b - a) * (fa / (fa - fb)))
        ix[tuple(c)] = len(V)
        V.append(lo + cell * np.mean(q, 0))
    T = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        e = [0, 0, 0]; e[ax] = 1
        A = S[:n[0] - e[0], :n[1] - e[1], :n[2] - e[2]]
        B = S[e[0]:, e[1]:, e[2]:]
        for c in np.argwhere(A != B):
            if c[u] < 1 or c[v] < 1 or c[u] >= n[u] - 1 or c[v] >= n[v] - 1: continue
            quad = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)):
                p = c.copy(); p[u] -= du; p[v] -= dv
                quad.append(ix[tuple(p)])
            if not A[tuple(c)]: quad = quad[::-1]
            T += [quad[0], quad[1], quad[2], quad[0], quad[2], quad[3]]
    return np.array(V), np.array(T)


def part(V, T, **kw):
    return {"type": "mesh", "verts": [round(float(c), 3) for v in V for c in v], "faces": [int(i) for i in T], **kw}


ball = lambda p, r, k=.04: (p, r, p, r, k)


def bunch(x, y, z, w, h, r=.055):
    """a bunch of grapes hanging from (x, y, z)"""
    out = []
    for j in range(5):
        m = max(1, round((5 - j) * w / .3))
        out += [ball((x + (i - (m - 1) / 2) * r * 1.6, y - j * h / 5, z + .04 * math.sin(i * 2.1 + j)), r, .015) for i in range(m)]
    return out


def bacchant(female=False):
    """a herm of the garden front, 3.0 m of figure over its shaft (which is the building's own): the loins at y 0, the head at 2.3,
    one arm up under the entablature at 2.95, the other at a garland of grapes"""
    s = -1 if female else 1
    w = .88 if female else 1.0
    X = lambda x, y, z: (s * x * w, y, z)
    L = [(X(0, .12, .02), .33, X(0, .42, .04), .30, .1), (X(0, .42, .04), .28, X(.02, .85, .06), .26 * w, .12), (X(-.13, 1.28, .08), .27, X(.13, 1.28, .08), .27, .16),
         (X(-.36, 1.55, .04), .17, X(.36, 1.6, .04), .17, .14), (X(0, 1.6, .06), .13, X(.03, 1.85, .14), .125, .08), (X(.03, 2.02, .16), .19, X(.03, 2.13, .13), .2, .06), ball(X(.03, 1.9, .24), .1, .06), ball(X(.03, 2.0, .36), .045, .05),
         (X(.42, 1.62, .04), .16, X(.72, 1.9, .16), .12, .08), (X(.72, 1.9, .16), .115, X(.42, 2.45, .2), .085, .04), (X(.42, 2.45, .2), .08, X(.26, 2.62, .24), .09, .04),
         (X(-.42, 1.58, .04), .155, X(-.62, 1.12, .2), .115, .08), (X(-.62, 1.12, .2), .11, X(-.22, .86, .4), .08, .04), ball(X(-.2, .85, .42), .095, .04)]
    if female: L += [ball(X(d, 1.3, .3), .13, .07) for d in (-.17, .17)] + [(X(.03, 2.16, .02), .2, X(-.12, 1.7, -.02), .1, .08)]
    else: L += [ball(X(d, 1.38, .25), .15, .12) for d in (-.17, .17)] + [(X(.03, 1.86, .3), .11, X(.02, 1.62, .32), .05, .05)] + [ball(X(.02 + d, 1.75, .32), .06, .04) for d in (-.07, .07)]
    # the wreath of vine, the garland over the shoulder and round the loins, the grapes, the falling cloth, the cushion of fruit under the entablature
    L += [ball(X(.03 + .2 * math.cos(a), 2.2 + .03 * math.sin(3 * a), .13 + .2 * math.sin(a)), .075, .03) for a in np.arange(0, 6.28, .7)]
    L += [ball(X(.36 - .62 * t, 1.62 - .85 * t - .18 * math.sin(math.pi * t), .2 + .2 * math.sin(math.pi * t)), .07 + .02 * math.sin(9 * t * 3), .03) for t in np.linspace(0, 1, 9)]
    L += [ball(X(.4 * math.cos(a), .3 - .12 * abs(math.sin(a * 1.5)), .05 + .36 * math.sin(a)), .12, .05) for a in np.linspace(0, math.pi, 9)]
    L += bunch(s * -.2 * w, .72, .46, .32, .5) + bunch(s * .3 * w, .12, .36, .28, .42)
    L += [(X(-.33, .2, .22), .13, X(-.28, -.75, .22), .06, .08), (X(-.12, .1, .33), .12, X(-.14, -.55, .3), .06, .08), (X(.2, .1, .3), .13, X(.16, -.4, .28), .06, .08)]
    L += [ball(X(.03 + .3 * math.cos(a), 2.5 + .1 * math.sin(2 * a), .1 + .2 * math.sin(a)), .16, .06) for a in np.arange(0, 6.28, .8)] + [(X(-.3, 2.78, .06), .17, X(.34, 2.78, .06), .17, .06)]
    folds = lambda G: np.where(G[..., 1] < .15, .018 * np.sin(38 * G[..., 0]), 0)
    return skin(L, .078, folds)


def putti():
    """two winged children and a garland on a cloud, 1.5 m high: the groups along the roof"""
    L = [ball((x, .14 + .05 * math.sin(5 * x), z), .2, .1) for x in (-.6, -.3, 0, .3, .6) for z in (-.12, .14)]
    for s, dy in ((-1, 0), (1, .14)):
        c = lambda x, y, z: (s * x, y + dy, z)
        L += [(c(.38, .42, 0), .19, c(.36, .72, 0), .17, .08), (c(.35, .92, .03), .05, c(.34, 1.0, .03), .05, .05), ball(c(.33, 1.1, .05), .155, .03), ball(c(.3, 1.08, .19), .05, .04), ball(c(.36, 1.2, 0), .13, .05),
              (c(.3, .4, .1), .11, c(.24, .42, .42), .085, .05), (c(.24, .42, .42), .08, c(.28, .1, .46), .055, .04), (c(.5, .38, .1), .11, c(.62, .3, .38), .08, .05), (c(.62, .3, .38), .08, c(.6, .02, .36), .055, .04),
              (c(.22, .82, .02), .065, c(.06, .72, .22), .05, .05), (c(.52, .82, .02), .065, c(.7, 1.02 if s > 0 else .66, .1), .05, .05), (c(.7, 1.02 if s > 0 else .66, .1), .05, c(.74, 1.32 if s > 0 else .5, .16), .045, .04),
              (c(.42, .78, -.17), .07, c(.68, 1.1, -.26), .04, .05), (c(.42, .74, -.17), .07, c(.76, .88, -.26), .035, .05)]
    L += [ball((.3 * math.cos(a), .66 + .16 * math.sin(a), .24), .085, .03) for a in np.arange(0, 6.28, .62)]
    return skin(L, .072)


if __name__ == "__main__":                             # a look at them: python3 code/tools/archgen/sanssouci_carve.py out.png
    import sys
    from PIL import Image
    sheet = Image.new("RGB", (1200, 760))
    for k, (V, T) in enumerate((bacchant(), bacchant(True), putti())):
        print(len(V), len(T) // 3)
        img, zb = np.zeros((760, 400, 3), np.uint8), np.full((760, 400), -9.0)
        for t in T.reshape(-1, 3):
            A, B, C = V[t]
            n = np.cross(B - A, C - A); n = n / (np.linalg.norm(n) + 1e-9)
            if n[2] <= 0: continue
            for i in range(6):
                for j in range(6 - i):
                    p = A + (B - A) * i / 5 + (C - A) * j / 5
                    x, y = int(200 + p[0] * 190), int(560 - p[1] * 175)
                    if 0 <= x < 400 and 0 <= y < 760 and p[2] > zb[y, x]: zb[y, x] = p[2]; img[y, x] = int(40 + 210 * max(0, n @ np.array([-.5, .6, .62])))
        sheet.paste(Image.fromarray(img), (400 * k, 0))
    sheet.save(sys.argv[1])
