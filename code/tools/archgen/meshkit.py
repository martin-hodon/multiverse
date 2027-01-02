"""MASSES AND CARVED PIECES AS MESHES (2026-12-24, written for the Brihadisvara at Thanjavur): two small builders whose results are `mesh` parts.

Solid   a building's masonry as boxes added and boxes cut out of it (rooms, doors, niches, a stair in the thickness of a wall): only the faces
        between stone and air are drawn, each plane's cells run together, so a wall with forty voids is one closed mesh with nothing hidden in it
            S = Solid(); S.add(x0, x1, z0, z1, y0, y1); S.cut(...); D.add("walls", S.part())        (in the order given: a later one wins)
Mesh    a carved piece from boxes, lathed or lofted rings and extruded outlines, each closed and wound outward by itself (a pillar, a pavilion of
        a parapet, a pot): drawn once, placed many times
            M = Mesh(); M.box(...); M.lathe(...); D.add("pillars", M.part(at=[...]))
thin    a carved figure's triangles brought down to a number
band    a moulding carried round a contour whose corners move with it: contour(e) -> the corners at `e` out; profile [(e, y), ...] a closed loop
"""
import heapq, math
try: import numpy as np
except ImportError: np = None   # (only the carving -- sdf fields, thin -- needs it; the plain solids below do without)

r3 = lambda v: round(float(v), 3)


class Solid:
    def __init__(self): self.ops = []

    def add(self, x0, x1, z0, z1, y0, y1, on=True):
        lo, hi = (min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1))
        self.ops.append(([r3(v) for v in lo], [r3(v) for v in hi], on))

    def cut(self, *a): self.add(*a, on=False)

    def part(self, **kw):
        cs = [sorted({p[a] for lo, hi, _ in self.ops for p in (lo, hi)}) for a in range(3)]
        ix = [{v: i for i, v in enumerate(c)} for c in cs]
        if np is None: return self._plain(cs, ix, **kw)
        G = np.zeros([len(c) + 1 for c in cs], bool)                      # (a rim of air on every side: cell i lies between lines i - 1 and i)
        for lo, hi, on in self.ops: G[tuple(slice(ix[a][lo[a]] + 1, ix[a][hi[a]] + 1) for a in range(3))] = on
        V, F, seen = [], [], {}

        def vert(p):
            if p not in seen: seen[p] = len(seen); V.extend(p)
            return seen[p]
        for a in range(3):
            u, v = (a + 1) % 3, (a + 2) % 3
            H = np.transpose(G, (a, u, v))
            for i in range(H.shape[0] - 1):
                for up in (True, False):
                    m = H[i] & ~H[i + 1] if up else H[i + 1] & ~H[i]
                    if not m.any(): continue
                    m = m.copy()
                    for j, k in np.argwhere(m):
                        if not m[j, k]: continue
                        k1 = k
                        while k1 + 1 < m.shape[1] and m[j, k1 + 1]: k1 += 1
                        j1 = j
                        while j1 + 1 < m.shape[0] and m[j1 + 1, k:k1 + 1].all(): j1 += 1
                        m[j:j1 + 1, k:k1 + 1] = False
                        q = []
                        for s, t in ((j - 1, k - 1), (j1, k - 1), (j1, k1), (j - 1, k1)):
                            p = [0, 0, 0]; p[a], p[u], p[v] = cs[a][i], cs[u][s], cs[v][t]; q.append(vert(tuple(p)))
                        if not up: q = q[::-1]
                        F += [q[0], q[1], q[2], q[0], q[2], q[3]]
        return {"type": "mesh", "verts": V, "faces": F, **kw}

    def _plain(self, cs, ix, **kw):
        """part() without numpy: the same cells, the same faces in the same order, slower"""
        n = [len(c) + 1 for c in cs]; on_ = set()
        for lo, hi, on in self.ops:
            r = [range(ix[a][lo[a]] + 1, ix[a][hi[a]] + 1) for a in range(3)]; cells = {(x, y, z) for x in r[0] for y in r[1] for z in r[2]}
            on_ = on_ | cells if on else on_ - cells
        V, F, seen = [], [], {}

        def vert(p):
            if p not in seen: seen[p] = len(seen); V.extend(p)
            return seen[p]
        for a in range(3):
            u, v = (a + 1) % 3, (a + 2) % 3; layers = [set() for _ in range(n[a])]
            for c in on_: layers[c[a]].add((c[u], c[v]))
            for i in range(n[a] - 1):
                for up in (True, False):
                    m = layers[i] - layers[i + 1] if up else layers[i + 1] - layers[i]
                    for j, k in sorted(m):
                        if (j, k) not in m: continue
                        k1 = k
                        while (j, k1 + 1) in m: k1 += 1
                        j1 = j
                        while all((j1 + 1, t) in m for t in range(k, k1 + 1)): j1 += 1
                        m -= {(s, t) for s in range(j, j1 + 1) for t in range(k, k1 + 1)}
                        q = []
                        for s, t in ((j - 1, k - 1), (j1, k - 1), (j1, k1), (j - 1, k1)):
                            p = [0, 0, 0]; p[a], p[u], p[v] = cs[a][i], cs[u][s], cs[v][t]; q.append(vert(tuple(p)))
                        if not up: q = q[::-1]
                        F += [q[0], q[1], q[2], q[0], q[2], q[3]]
        return {"type": "mesh", "verts": V, "faces": F, **kw}


_det = lambda a, b, c: a[0] * (b[1] * c[2] - b[2] * c[1]) + a[1] * (b[2] * c[0] - b[0] * c[2]) + a[2] * (b[0] * c[1] - b[1] * c[0])


class Mesh:
    def __init__(self): self.V, self.F = [], []

    def rings(self, R, caps=True, loop=False):
        """rings of as many points each, skinned one to the next (`loop`: the last to the first), the ends capped from their middles"""
        n, o = len(R[0]), len(self.V)
        self.V += [tuple(map(float, p)) for r in R for p in r]
        T = []
        for i in range(len(R) if loop else len(R) - 1):
            a, b = o + i * n, o + (i + 1) % len(R) * n
            for j in range(n):
                k = (j + 1) % n
                T += [(a + j, a + k, b + k), (a + j, b + k, b + j)]
        if caps and not loop:
            for r, s in ((0, 1), (len(R) - 1, -1)):
                if max(math.dist(p, R[r][0]) for p in R[r]) < 1e-6: continue
                if n == 4: q = [o + r * n + j for j in range(4)][::-s]; T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]; continue
                self.V.append(tuple(sum(p[c] for p in R[r]) / n for c in range(3))); m = len(self.V) - 1
                T += [(m, o + r * n + (j + 1) % n, o + r * n + j)[::s] for j in range(n)]
        vol = sum(_det(self.V[a], self.V[b], self.V[c]) for a, b, c in T)
        ok = lambda t: len({tuple(round(c, 4) for c in self.V[i]) for i in t}) == 3
        self.F += [t if vol > 0 else t[::-1] for t in T if ok(t)]
        return self

    def box(self, x, z, w, d, y0, y1, tw=1.0, td=None):
        """a block w by d about (x, z), its top `tw` (`td`) of its foot"""
        td = tw if td is None else td
        return self.rings([[(x + sx * w / 2 * a, y, z + sz * d / 2 * b) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, a, b in ((y0, 1, 1), (y1, tw, td))])

    def lathe(self, prof, n=8, x=0, z=0, sq=0, turn=None):
        """rings (r, y) round an upright axis; `sq` 0 .. 1: how far the round is drawn out to a square"""
        t0 = math.pi / n if turn is None else turn
        def ring(r, y):
            out = []
            for k in range(n):
                t = t0 + 2 * math.pi * k / n; c, s = math.cos(t), math.sin(t); f = r * (1 - sq + sq / max(abs(c), abs(s)))
                out.append((x + f * c, y, z + f * s))
            return out
        return self.rings([ring(max(r, 1e-7), y) for r, y in prof])

    def plate(self, pts, z0, z1, x=0, y=0, k=1.0, axis="z"):
        """an outline (u, v) seen from its middle, from depth z0 to z1, its far face scaled by k about its middle"""
        cu, cv = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        at = lambda u, v, w: (x + u, y + v, w) if axis == "z" else (w, y + v, x + u)
        return self.rings([[at(u, v, z0) for u, v in pts], [at(cu + (u - cu) * k, cv + (v - cv) * k, z1) for u, v in pts]])

    def put(self, V, T, f=lambda p: p):
        o = len(self.V); self.V += [tuple(map(float, f(p))) for p in V]
        T = [int(i) for t in T for i in (t if hasattr(t, '__len__') else (t,))]; self.F += [tuple(i + o for i in T[k:k + 3]) for k in range(0, len(T), 3)]
        return self

    def part(self, **kw):
        return {"type": "mesh", "verts": [r3(c) for v in self.V for c in v], "faces": [i for t in self.F for i in t], **kw}


def tube(out, holes=(), ri=1.2, n=72):
    """a hollow drum round an upright axis, angles from +z toward +x: its outside a profile [(y, r) ...] up, its well `ri`; `holes` (first strip, how many, sill, head) cut through it"""
    M = Mesh(); V, F = M.V, M.F; pt = lambda r, a, y: (r * math.sin(a), y, r * math.cos(a))
    def quad(a, b, c, d): o = len(V); V.extend((a, b, c, d)); F.extend(((o, o + 1, o + 2), (o, o + 2, o + 3)))
    def r_at(y):
        for (y0, r0), (y1, r1) in zip(out, out[1:]):
            if y0 <= y <= y1 and y1 > y0: return r0 + (r1 - r0) * (y - y0) / (y1 - y0)
    y0, y1 = out[0][0], out[-1][0]
    for i in range(n):
        a, b = ((i + d) * 2 * math.pi / n for d in (-.5, .5)); mine = sorted((h[2], h[3], (i - h[0]) % n == 0, (i - h[0]) % n == h[1] - 1) for h in holes if (i - h[0]) % n < h[1])
        for (ya, ra), (yb, rb) in zip(out, out[1:]):
            cuts = [ya] + [y for h in mine for y in h[:2] if ya < y < yb] + [yb]
            for u, v in zip(cuts, cuts[1:]):
                if any(h[0] <= (u + v) / 2 <= h[1] for h in mine) and v > u: continue
                f = lambda y: ra if yb == ya else ra + (rb - ra) * (y - ya) / (yb - ya)
                ru, rv = (ra, rb) if yb == ya else (f(u), f(v)); quad(pt(ru, a, u), pt(ru, b, u), pt(rv, b, v), pt(rv, a, v))
        ys = [y0] + [y for h in mine for y in h[:2]] + [y1]
        for u, v in zip(ys[::2], ys[1::2]):
            if v > u: quad(pt(ri, b, u), pt(ri, a, u), pt(ri, a, v), pt(ri, b, v))
        quad(pt(ri, a, y0), pt(ri, b, y0), pt(out[0][1], b, y0), pt(out[0][1], a, y0)); quad(pt(out[-1][1], a, y1), pt(out[-1][1], b, y1), pt(ri, b, y1), pt(ri, a, y1))
        for s, h, first, last in mine:
            rs, rh = r_at(s), r_at(h)
            if s > y0: quad(pt(rs, a, s), pt(rs, b, s), pt(ri, b, s), pt(ri, a, s))
            if h < y1: quad(pt(ri, a, h), pt(ri, b, h), pt(rh, b, h), pt(rh, a, h))
            if first: quad(pt(rs, a, s), pt(ri, a, s), pt(ri, a, h), pt(rh, a, h))
            if last: quad(pt(ri, b, s), pt(rs, b, s), pt(rh, b, h), pt(ri, b, h))
    return M


def band(contour, profile):
    """a moulding round a closed contour: a closed skin over `profile`'s loop"""
    return Mesh().rings([[(x, y, z) for x, z in contour(e)] for e, y in profile], loop=True)


rect_contour = lambda x0, x1, z0, z1: (lambda e: [(x0 - e, z0 - e), (x1 + e, z0 - e), (x1 + e, z1 + e), (x0 - e, z1 + e)])


def thin(V, T, n):
    """a closed mesh brought down to about n triangles by joining the edges that matter least (Garland and Heckbert's quadrics): a figure carved
    finely and thinned keeps its limbs, one carved coarsely loses them. (V, T) as (n, 3) arrays"""
    V, T = np.array(V, float).reshape(-1, 3), np.array(T, int).reshape(-1, 3)
    N = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); a = np.linalg.norm(N, axis=1); T, N, a = T[a > 1e-14], N[a > 1e-14], a[a > 1e-14]
    pl = np.c_[N / a[:, None], -np.einsum("ij,ij->i", N / a[:, None], V[T[:, 0]])]
    K = np.einsum("i,ij,ik->ijk", a, pl, pl); Qd = np.zeros((len(V), 4, 4))
    for c in range(3): np.add.at(Qd, T[:, c], K)
    F = {i: tuple(t) for i, t in enumerate(T.tolist())}; at = [set() for _ in V]; ver = [0] * len(V); heap = []
    for i, t in F.items():
        for c in t: at[c].add(i)

    def offer(i, j):
        Z = Qd[i] + Qd[j]; best = None
        try:
            p = np.linalg.solve(Z[:3, :3] + np.eye(3) * 1e-9 * np.trace(Z[:3, :3]), -Z[:3, 3])
            if np.linalg.norm(p - (V[i] + V[j]) / 2) > 1.5 * np.linalg.norm(V[i] - V[j]): p = (V[i] + V[j]) / 2
        except np.linalg.LinAlgError: p = (V[i] + V[j]) / 2
        h = np.append(p, 1); heapq.heappush(heap, (float(h @ Z @ h) + 1e-9 * float(np.sum((V[i] - V[j]) ** 2)), i, j, ver[i], ver[j], tuple(p)))
    ring = lambda i: {c for f in at[i] for c in F[f]} - {i}
    for i in range(len(V)):
        for j in ring(i):
            if i < j: offer(i, j)
    while len(F) > n and heap:
        _, i, j, a, b, p = heapq.heappop(heap)
        if ver[i] != a or ver[j] != b or j not in ring(i) or len(ring(i) & ring(j)) != 2: continue
        p, bad = np.array(p), False
        for k, o in ((i, j), (j, i)):
            for f in at[k]:
                if o in F[f]: continue
                q = [V[c] for c in F[f]]; r = [p if c == k else V[c] for c in F[f]]
                if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), np.cross(r[1] - r[0], r[2] - r[0])) <= 0: bad = True
        if bad: continue
        V[i] = p; Qd[i] += Qd[j]; ver[j] = -1; ver[i] += 1
        for f in list(at[j]):
            t = F[f]
            if i in t:
                for c in t: at[c].discard(f)
                del F[f]
            else: F[f] = tuple(i if c == j else c for c in t); at[i].add(f)
        at[j] = set()
        for k in ring(i): offer(min(i, k), max(i, k))
    used = sorted({c for t in F.values() for c in t}); ix = {c: k for k, c in enumerate(used)}
    return V[used], np.array([[ix[c] for c in t] for t in F.values()])


def mitre(P):
    """any closed plan's contour for band(): every side moved out by e and met again at the corners"""
    N = len(P); sg = 1 if sum(P[i][0] * P[(i + 1) % N][1] - P[(i + 1) % N][0] * P[i][1] for i in range(N)) > 0 else -1
    S = [((b[1] - a[1]) / math.dist(a, b) * sg, -(b[0] - a[0]) / math.dist(a, b) * sg) for a, b in zip(P, P[1:] + P[:1])]
    K = [1 + a[0] * b[0] + a[1] * b[1] for a, b in zip(S[-1:] + S, S)]
    return lambda e: [(p[0] + e * (a[0] + b[0]) / k, p[1] + e * (a[1] + b[1]) / k) for p, a, b, k in zip(P, S[-1:] + S, S, K)]


def small(V, T, n, h, back=None):
    """a carving thinned to n triangles, h high, its foot at 0 and its middle at x 0, without what lies behind `back`"""
    V, T = thin(np.reshape(V, (-1, 3)), np.reshape(T, (-1, 3)), n); lo, hi = V.min(0), V.max(0); k = h / (hi[1] - lo[1]); V = (V - [(lo[0] + hi[0]) / 2, lo[1], 0]) * k
    if back is not None: T = T[(V[T][:, :, 2] > back).any(1)]; use, T = np.unique(T, return_inverse=True); V = V[use]; T = T.reshape(-1, 3)
    return Mesh().put(V, T)
