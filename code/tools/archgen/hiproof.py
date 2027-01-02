"""hiproof.py -- A HIPPED ROOF OVER ANY OUTLINE, hollow corners and all (2027-01-01; stronghold.py): the eaves shrunk inward at one speed
(the straight skeleton), each wall's strip a slope, the ends of edges and the splits at hollow corners met one after another. The
engine's own `roof` `outline` does convex plans alone.

    hip([(x, z), ...], pitch=50, over=.3)        -> meshkit.Mesh: its eaves at y 0 over the walls, .2 thick; solid (no attic for a walker to miss)"""
import math, random
from curtain import offset
from geom import area2
from meshkit import Mesh


def convex(P):
    s = [(b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) for a, b, c in zip(P, P[1:] + P[:1], P[2:] + P[:2])]
    return all(v > -1e-3 for v in s) or all(v < 1e-3 for v in s)


def slopes(P):
    """[(edge, polygon of (x, z, distance in from the eaves))]: the strips of each edge's slope"""
    R = random.Random(len(P)); P = [(x + R.uniform(-.002, .002), z + R.uniform(-.002, .002)) for x, z in (P if area2(P) > 0 else P[::-1])]; n = len(P); E = []
    for a, b in zip(P, P[1:] + P[:1]): L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); E.append((d, (-d[1], d[0]), -d[1] * a[0] + d[0] * a[1]))
    def corner(i, j):
        """the meeting of two edges' lines: (place at 0, way a metre in)"""
        (_, m, c), (_, k, e) = E[i], E[j]; D = m[0] * k[1] - m[1] * k[0]; D = D if abs(D) > 1e-7 else 1e-7
        f = lambda u, v: ((u * k[1] - v * m[1]) / D, (m[0] * v - k[0] * u) / D); return f(c, e), f(1, 1)
    out, todo = [], [(0.0, list(range(n)))]
    while todo:
        t0, L = todo.pop(); N = len(L)
        if N < 3: continue
        V = [corner(L[k - 1], L[k]) for k in range(N)]; at = lambda k, t: (V[k % N][0][0] + V[k % N][1][0] * t, V[k % N][0][1] + V[k % N][1][1] * t); best = (1e9, None, None)
        along = lambda p, e: p[0] * E[e][0][0] + p[1] * E[e][0][1]
        for k in range(N):
            e = L[k]; l0, l1 = (along(at(k + 1, t), e) - along(at(k, t), e) for t in (t0, t0 + 1))
            if l1 < l0 - 1e-9: best = min(best, (max(t0, t0 + l0 / (l0 - l1)), k, None), key=lambda b: b[0])
            p, q = E[L[k - 1]][0], E[e][0]
            if p[0] * q[1] - p[1] * q[0] > -1e-6: continue                       # (a hollow corner may run into an edge across)
            for m in range(N):
                if m in (k, (k - 1) % N): continue
                _, nm, c = E[L[m]]; (x, z), (u, v) = V[k]; s = nm[0] * u + nm[1] * v - 1
                if abs(s) < 1e-9: continue
                t = (c - nm[0] * x - nm[1] * z) / s
                if t0 + 1e-6 < t < best[0]:
                    h = along(at(k, t), L[m])
                    if along(at(m, t), L[m]) - 1e-4 <= h <= along(at(m + 1, t), L[m]) + 1e-4: best = (t, k, m)
        t, k, m = best
        if k is None or t > 1e6: continue
        for j in range(N):
            a, b, c, d = at(j, t0), at(j + 1, t0), at(j + 1, t), at(j, t); q = [(*a, t0), (*b, t0), (*c, t)] + ([(*at(k, t), t)] if j == m else []) + [(*d, t)]
            out.append((L[j], q))
        if m is None: todo.append((t, L[:k] + L[k + 1:]))
        else:
            r = lambda a, b: [L[(a + i) % N] for i in range((b - a) % N + 1)]; todo += [(t, r(k, m)), (t, r(m, (k - 1) % N))]
    return out


def hip(P, pitch, over=.3, eave=.2):
    P = P if area2(P) > 0 else P[::-1]; Q = offset(P, -over, True); k = math.tan(math.radians(pitch)); M = Mesh(); y0 = -over * k; S = slopes(Q); ok = lambda a, b, c: abs((b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])) > 1e-5
    def face(q, flip):
        o = len(M.V); M.V += q; M.F += [(o, o + i, o + i + 1)[::-1 if flip else 1] for i in range(1, len(q) - 1) if ok(q[0], q[i], q[i + 1])]
    for _, q in S: face([(x, y0 + d * k + eave, z) for x, z, d in q], True); face([(x, y0, z) for x, z, d in q], False)
    for a, b in zip(Q, Q[1:] + Q[:1]): face([(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y0 + eave, b[1]), (a[0], y0 + eave, a[1])], True)
    return M
