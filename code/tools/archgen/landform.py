"""landform.py -- THE GROUND OF A CASTLE OR A FORT AS ONE SURFACE, CUT ALONG OUTLINES (2027-01-01; stronghold.py): a height map whose kinds (court, turf,
rock, the sea's bed) meet in the lines one gives them, not in the map's squares (`soils` parts: code/js/arch/soils.js), trimmed where the hill runs out.

    S = Sheet(box, cell, sub)            # the map over box, and the finer lattice the outlines are said on: S.X, S.Z
    S.inside(P), S.far([L, ...])         # metres inside an outline (outside: less than 0), metres from the lines, over the lattice
    S.heights(f), S.up(S.H)              # the heights at the map's points, the same over the lattice
    G = S.lay(K, "hill", [(kind, field), ...], last, away)      # a part for each kind: where its field is over 0, the first that holds; nothing where `away` is
    outlines(F, x0, z0, g)               # the closed lines where a field goes through 0, the longest first
(a library)"""
import math
import numpy as np
from geom import area2
from kit import r4
from solids import heights_said, packed


def outlines(F, x0, z0, g):
    """the closed lines round where F > 0, the longest first, points where they cross the lattice's sides"""
    F = np.pad(F, 1, constant_values=-1.0); x0, z0 = x0 - g, z0 - g; F = np.where(np.abs(F) < 1e-6, -1e-6, F); on = F > 0; nxt = {}
    def cut(e): (i, j), (k, l) = e; t = F[j, i] / (F[j, i] - F[l, k]); return round(x0 + (i + (k - i) * t) * g, 3), round(z0 + (j + (l - j) * t) * g, 3)
    for j, i in zip(*np.nonzero((on[:-1, :-1] != on[1:, :-1]) | (on[:-1, :-1] != on[:-1, 1:]) | (on[:-1, :-1] != on[1:, 1:]))):
        c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; s = [on[q, p] for p, q in c]; E = [(tuple(sorted((c[k], c[(k + 1) % 4]))), s[k]) for k in range(4) if s[k] != s[(k + 1) % 4]]
        for k, e in enumerate(E):
            if e[1]: nxt[e[0]] = E[(k + 1) % len(E)][0]
    out = []
    while nxt:
        p = next(iter(nxt)); L = [p]
        while p in nxt: p = nxt.pop(p); L.append(p)
        L = [cut(e) for e in L[:-1]]; out.append([q for q, b in zip(L, L[-1:] + L) if q != b])
    return sorted((L for L in out if len(L) > 3), key=lambda L: -abs(area2(L)))


def spread(seed, room):
    """the cells of `room` one gets to from `seed` without leaving it"""
    got = seed & room
    while True:
        new = got.copy(); new[1:] |= got[:-1]; new[:-1] |= got[1:]; new[:, 1:] |= got[:, :-1]; new[:, :-1] |= got[:, 1:]; new &= room
        for ax in (0, 1):      # (whole runs at a stroke)
            for way in (1, -1):
                a, r = (np.flip(v, ax) if way < 0 else v for v in (new, room)); i = np.arange(a.shape[ax]).reshape((-1, 1) if ax == 0 else (1, -1)); hit = np.maximum.accumulate(np.where(a, i, -1), ax); wall = np.maximum.accumulate(np.where(~r, i, -1), ax); a = r & (hit > wall); new = np.flip(a, ax) if way < 0 else a
        if (new == got).all(): return got
        got = new


class Sheet:
    def __init__(s, box, cell, sub):
        s.x0, s.z0, x1, z1 = box; s.cell, s.sub, s.g = cell, sub, cell / sub; s.nx, s.nz = math.ceil((x1 - s.x0) / cell) + 1, math.ceil((z1 - s.z0) / cell) + 1
        s.X, s.Z = np.meshgrid(s.x0 + np.arange((s.nx - 1) * sub + 1) * s.g, s.z0 + np.arange((s.nz - 1) * sub + 1) * s.g); s.H = None
        s.box = (s.x0, s.z0, s.x0 + (s.nx - 1) * cell, s.z0 + (s.nz - 1) * cell)

    def far(s, lines):
        D = np.full(s.X.shape, 1e9)
        for L in lines:
            for a, b in zip(L, L[1:]):
                dx, dz = b[0] - a[0], b[1] - a[1]; t = np.clip(((s.X - a[0]) * dx + (s.Z - a[1]) * dz) / (dx * dx + dz * dz or 1e-9), 0, 1); D = np.minimum(D, (s.X - a[0] - t * dx) ** 2 + (s.Z - a[1] - t * dz) ** 2)
        return np.sqrt(D)

    def inside(s, P):
        on = np.zeros(s.X.shape, bool); P = [tuple(p[:2]) for p in P]
        for (ax, az), (bx, bz) in zip(P, P[1:] + P[:1]):
            if az != bz: on ^= ((az > s.Z) != (bz > s.Z)) & (s.X < (bx - ax) * (s.Z - az) / (bz - az) + ax)
        return np.where(on, 1, -1) * s.far([P + P[:1]])

    def heights(s, f): s.H = np.array([[f(s.x0 + i * s.cell, s.z0 + j * s.cell) for i in range(s.nx)] for j in range(s.nz)], float); return s.H

    def up(s, A):
        """values at the map's points, over the lattice"""
        t = np.arange(s.sub) / s.sub; A = np.vstack([(A[:-1, None] * (1 - t)[None, :, None] + A[1:, None] * t[None, :, None]).reshape(-1, A.shape[1]), A[-1:]]); B = A.T
        return np.vstack([(B[:-1, None] * (1 - t)[None, :, None] + B[1:, None] * t[None, :, None]).reshape(-1, B.shape[1]), B[-1:]]).T

    def steep(s):
        """metres up for a metre along, at the map's points"""
        a, b = np.gradient(s.H, s.cell); return np.hypot(a, b)

    def y(s, x, z):
        """the ground's height: the surface as the engine cuts it, along each square's shorter diagonal"""
        u, v = min(max((x - s.x0) / s.cell, 0), s.nx - 1.0001), min(max((z - s.z0) / s.cell, 0), s.nz - 1.0001); i, j = int(u), int(v); u -= i; v -= j; a, b, c, d = s.H[j, i], s.H[j, i + 1], s.H[j + 1, i + 1], s.H[j + 1, i]
        if abs(a - c) <= abs(b - d): return float(a + (b - a) * u + (c - b) * v if u > v else a + (c - d) * u + (d - a) * v)
        return float(a + (b - a) * u + (d - a) * v if u + v < 1 else c + (d - c) * (1 - u) + (b - c) * (1 - v))

    def at(s, F, x, z):
        """a field's value at the lattice's point nearest a place"""
        return F[min(max(round((z - s.z0) / s.g), 0), F.shape[0] - 1), min(max(round((x - s.x0) / s.g), 0), F.shape[1] - 1)]

    def lay(s, K, name, kinds, last, away=None, abouts={}):
        """the ground's parts on K (origin in its frame), role "ground KIND"; returns its height at a place"""
        c = lambda F: np.clip(np.round(F, 1), -1.6, 1.6); F = ([("away", away)] if away is not None else []) + list(kinds); names = []
        for k in [k for k, _ in F] + [last]: names.append(k if k not in names else next(q for n in range(2, 99) for q in [f"{k} {n}"] if q not in names))      # (one stuff in two places is two kinds)
        s.H = np.round(s.H, 2); left = np.ones(s.X.shape, bool); seen = []
        for k, f in F: on = left & (c(f) >= 0); seen.append(on); left &= ~on
        top, todo, order, laid = s.up(s.H), [q for q in [(names[-1], last, left), *zip(names, [k for k, _ in F], seen)] if q[2].any() and q[1] != "away"], [], np.zeros(left.shape, bool)
        while todo:      # (from the foot of the hill up, each against what is laid: none waits for a later one)
            by = laid.copy(); by[1:] |= laid[:-1]; by[:-1] |= laid[1:]; by[:, 1:] |= laid[:, :-1]; by[:, :-1] |= laid[:, 1:]
            q = min(todo, key=lambda q: (not (q[2] & by).any(), top[q[2]].min())); todo.remove(q); order.append(q); laid |= q[2]
        O = K.m(s.x0, s.z0); g = {"origin": [r4(O[0]), r4(O[1])], "cell": s.cell, "scale": .01, "sub": s.sub, "heights": heights_said([[round(v * 100) for v in r] for r in s.H.tolist()]),
                                  "inside": [packed(c(f).tolist(), 10) for _, f in F], "kinds": [*[[k, i, 0] for i, k in enumerate(names[:-1])], [names[-1]]]}
        for q, k, _ in order: K.add(f"{name} {q}", {"type": "soils", "layer": q, "walked": True, "ground": g}, abouts.get(k) if q == k else None, f"ground {k}")
        return s.y
