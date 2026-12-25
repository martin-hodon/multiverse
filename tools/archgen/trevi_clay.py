"""CARVING FOR THE TREVI FOUNTAIN (trevi.py), 2026-12-25: a figure is a field of limbs melted into one another -- cones between two balls, ellipsoids, both
also flattened (a feather, a fin), and the same cut out again (an eye's hollow, a mouth) -- skinned with surface nets. Every shape is only reckoned near
itself, so a figure of a thousand strands of hair and folds of cloth takes seconds. What is small (heads, hands, feet) is carved as pieces of its own, finer.

Clay    cone(a, ra, b, rb, k, flat=(normal, times)), ell(c, radii, axes, k), chain(points, radii, k), hair(root, tip, r),
        each with cut=True; warp(f): a displacement f(P) added to the field; skin(cell) -> (V, T)
cloth   a sheet of drapery led by curves, in folds, as thin as cloth: its own closed mesh, laid over the body
show    a drawing of a mesh without a browser, for looking at the work while it is carved
"""
import hashlib, math, os, pickle
import numpy as np

A = lambda *v: np.array(v, float)
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) or 1)
lerp = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def frame(up, side):
    """axes (side, up, front) with `up` kept and `side` squared to it"""
    u = unit(up); s = np.asarray(side, float); s = unit(s - u * (s @ u)); return np.array([s, u, np.cross(s, u)])


def rot(ax, deg):
    """a turn about an axis, as a matrix for column vectors"""
    x, y, z = unit(ax); t = math.radians(deg); c, s = math.cos(t), math.sin(t); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K


def curve(P, n):
    """n points along a smooth line through the given ones (Catmull and Rom's)"""
    P = np.asarray(P, float)
    if len(P) == 1: return np.repeat(P, n, 0)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]); out = []
    for t in np.linspace(0, len(P) - 1 - 1e-9, n):
        i = int(t); u = t - i; a, b, c, d = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)


class Clay:
    def __init__(self): self.p, self.w = [], []

    def cone(self, a, ra, b, rb, k=.03, flat=None, cut=False): self.p.append(("c", A(*a), ra, A(*b), rb, k, flat, cut)); return self

    def ball(self, c, r, k=.03, cut=False): return self.ell(c, (r, r, r), None, k, cut)

    def ell(self, c, r, ax=None, k=.03, cut=False): self.p.append(("e", A(*c), A(*r), np.eye(3) if ax is None else np.asarray(ax, float), None, k, None, cut)); return self

    def chain(self, P, R, k=.02, n=None, flat=None, cut=False):
        if n: P = curve(P, n); R = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(R)), R) if np.ndim(R) else [R] * n
        elif not np.ndim(R): R = [R] * len(P)
        for i in range(len(P) - 1): self.cone(P[i], R[i], P[i + 1], R[i + 1], k, flat, cut)
        return self

    def hair(self, root, tip, r, k=.004, waves=1.5, amp=.012, side=(1, 0, 0), n=8, bend=None, ph=0.):
        """a lock: from its root to its tip in waves, thick in the middle"""
        a, b = A(*root), A(*tip); P = curve([a, bend, b], n) if bend is not None else np.array([lerp(a, b, t) for t in np.linspace(0, 1, n)]); s = unit(side); T = np.linspace(0, 1, n)
        P = P + s * (amp * np.sin(ph + T * waves * 6.283) * np.sqrt(T))[:, None]; return self.chain(P, r * (.75 + .5 * np.sin(T * 3.14)) * (1 - .55 * T ** 3), k)

    def warp(self, f): self.w.append(f); return self

    def map(self, M, t=(0, 0, 0)):
        """the whole piece turned and moved (M a turn, maybe times a size)"""
        M = np.asarray(M, float); s = np.cbrt(np.linalg.det(M)); R = M / s; out = []
        for q in self.p:
            fl = (R @ A(*q[6][0]), q[6][1]) if q[6] else None
            out.append(("c", M @ q[1] + t, q[2] * s, M @ q[3] + t, q[4] * s, q[5] * s, fl, q[7]) if q[0] == "c" else ("e", M @ q[1] + t, q[2] * s, q[3] @ R.T, None, q[5] * s, None, q[7]))
        self.p = out; return self

    def add(self, o): self.p += o.p; self.w += o.w; return self

    def field(self, lo, cell, n):
        X = [lo[i] + cell * np.arange(n[i]) for i in range(3)]; D = np.full(n, 9.0, np.float32)
        for q in self.p:
            k, cut = q[5], q[7]
            if q[0] == "c": _, a, ra, b, rb, _, fl, _ = q; r = max(ra, rb); mn, mx = np.minimum(a, b) - r, np.maximum(a, b) + r
            else: _, c, rr, ax, *_ = q; e = np.sqrt(((ax * rr[:, None]) ** 2).sum(0)); mn, mx = c - e, c + e
            g = k + 2.2 * cell; i0 = [max(0, int(math.floor((mn[i] - g - lo[i]) / cell))) for i in range(3)]; i1 = [min(n[i], int(math.ceil((mx[i] + g - lo[i]) / cell)) + 1) for i in range(3)]
            if any(a_ >= b_ for a_, b_ in zip(i0, i1)): continue
            P = np.stack(np.meshgrid(*[X[i][i0[i]:i1[i]] for i in range(3)], indexing="ij"), -1); sl = tuple(slice(a_, b_) for a_, b_ in zip(i0, i1))
            if q[0] == "c":
                ab = b - a; w = P - a; f = 1.
                t = np.clip((w @ ab) / max(1e-12, ab @ ab), 0, 1); w = w - t[..., None] * ab
                if fl: nn = unit(fl[0]); w = w + ((fl[1] - 1) * (w @ nn))[..., None] * nn; f = .6
                e = (np.sqrt((w * w).sum(-1)) - (ra + (rb - ra) * t)) * f
            else:
                w = (P - c) @ ax.T; s = np.sqrt(((w / rr) ** 2).sum(-1)); s2 = np.sqrt(((w / rr ** 2) ** 2).sum(-1)); e = s * (s - 1) / np.maximum(s2, 1e-9)
            d = D[sl]
            if cut: e = -e; h = np.clip(.5 - .5 * (d - e) / k, 0, 1); D[sl] = d * (1 - h) + e * h + k * h * (1 - h)
            else: h = np.clip(.5 + .5 * (d - e) / k, 0, 1); D[sl] = d * (1 - h) + e * h - k * h * (1 - h)
        if self.w:
            near = np.argwhere(np.abs(D) < 6 * cell + .1); P = lo + cell * near
            D[tuple(near.T)] += sum(f(P) for f in self.w).astype(np.float32)
        return D

    def skin(self, cell, smooth=2):
        pts = []
        for q in self.p:
            if q[7]: continue
            if q[0] == "c": r = max(q[2], q[4]); pts += [np.minimum(q[1], q[3]) - r, np.maximum(q[1], q[3]) + r]
            else: e = np.sqrt(((q[3] * q[2][:, None]) ** 2).sum(0)); pts += [q[1] - e, q[1] + e]
        lo, hi = np.min(pts, 0) - 3.1 * cell, np.max(pts, 0) + 3.1 * cell; n = np.ceil((hi - lo) / cell).astype(int) + 1
        return nets(self.field(lo, cell, tuple(n)), lo, cell, smooth)


def cloth(G, folds, amp, out, m=16, per=7, seed=0, grow=(.35, 1.), sway=.8, t=.012, hem=.0, sharp=.75, back=True):
    """a sheet of cloth led by guide curves G side by side (each from the cloth's top to its hem), `t` thick, in `folds` of uneven width whose ridges are round and
    whose hollows are creased, `amp` high towards `out`, opening from its top (`grow` 0) to its hem; `back` False where nobody sees its other side"""
    q = np.random.default_rng(seed); n = max(4, int(folds * per)) + 1; L = np.array([curve(g, m) for g in G]); S = np.array([curve(L[:, j], n) for j in range(m)]).transpose(1, 0, 2)
    def normal(S): a, b = np.gradient(S, axis=0), np.gradient(S, axis=1); N = np.cross(a, b); return N / (np.linalg.norm(N, axis=2)[:, :, None] + 1e-9)
    N = normal(S); d = np.broadcast_to(A(*out), S.shape)
    if (N * d).sum() < 0: S, L = S[::-1], L[::-1]; N = normal(S)
    e = np.concatenate([[0], np.cumsum(q.uniform(.6, 1.4, max(2, round(folds))))]); e = e / e[-1] * folds; w = np.interp(np.linspace(0, len(e) - 1, n), np.arange(len(e)), e); J = np.linspace(0, 1, m); ph = q.uniform(0, 6.3, 3)
    u = w[:, None] + sway * .35 * np.sin(J * 2.4 + ph[0])[None] * np.sin(np.linspace(0, 3.1, n))[:, None]; big = 1 + .35 * np.sin(u * 2.1 + ph[1]); f = np.abs(np.sin(u * math.pi)) ** sharp * 1.5 - .75 + .3 * np.sin(u * 2 * math.pi * 2 + ph[2]) * J[None] ** 2 * .6
    P = S + N * (f * big * amp * (grow[0] + (grow[1] - grow[0]) * J)[None])[:, :, None]
    if hem: P[:, :, 1] += hem * np.sin(u * math.pi * 2 + ph[1]) * J[None] ** 4
    M = normal(P); B = P - M * t; V = np.concatenate([P.reshape(-1, 3), B.reshape(-1, 3)]); T = []; k = n * m; I = np.arange(k).reshape(n, m)
    a, b, c, d = I[:-1, :-1].ravel(), I[1:, :-1].ravel(), I[1:, 1:].ravel(), I[:-1, 1:].ravel(); s = np.linalg.norm(V[a] - V[c], axis=1) <= np.linalg.norm(V[b] - V[d], axis=1)
    F = np.concatenate([np.stack(x, 1) for x in ((a[s], b[s], c[s]), (a[s], c[s], d[s]), (b[~s], c[~s], d[~s]), (b[~s], d[~s], a[~s]))]); T = [F, F[:, ::-1] + k] if back else [F]
    for E, rev in ((I[:, 0], 1), (I[:, -1], 0), (I[0], 0), (I[-1], 1)):
        x, y = E[:-1], E[1:]; q4 = np.concatenate([np.stack((x, x + k, y + k), 1), np.stack((x, y + k, y), 1)]); T.append(q4 if rev else q4[:, ::-1])
    return V, np.concatenate(T)


def leaf(P, w, up, t=.012, keel=.5, n=None):
    """a feather, a fin or a leaf along points P, `w` wide at each, its face towards `up`, `t` thick at the rib: closed, a rib down its middle"""
    if n: w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w); P = curve(P, n)
    P = np.asarray(P, float); d = np.gradient(P, axis=0); up = np.broadcast_to(A(*up), P.shape); s = np.cross(d, up); s /= np.linalg.norm(s, axis=1)[:, None] + 1e-9; u = np.cross(s, d); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.asarray(w, float)[:, None]
    R = np.stack([P - s * w / 2, P + u * (t + w * keel * .12), P + s * w / 2, P - u * t * .6], 1); m = len(P); V = R.reshape(-1, 3); T = []
    for i in range(m - 1):
        for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; T += [(a, b, b + 4), (a, b + 4, a + 4)]
    o = 4 * (m - 1); T += [(0, 2, 1), (0, 3, 2), (o, o + 1, o + 2), (o, o + 2, o + 3)]; T = np.array(T); a, b, c = V[T].transpose(1, 0, 2); return V, T if (np.cross(a, b) * c).sum() > 0 else T[:, ::-1]


def nets(F, lo, cell, smooth=1):
    """surface nets, all cells at once; the vertices drawn a little towards their neighbours' middle (`smooth` rounds)"""
    S = F < 0; S[0] = S[-1] = False; S[:, 0] = S[:, -1] = False; S[:, :, 0] = S[:, :, -1] = False; F = np.where(S, np.minimum(F, -1e-6), np.maximum(F, 1e-6)); N = np.array(S.shape) - 1
    cnt = sum(S[i:N[0] + i, j:N[1] + j, k:N[2] + k].astype(np.int8) for i in (0, 1) for j in (0, 1) for k in (0, 1)); C = np.argwhere((cnt > 0) & (cnt < 8)); ix = np.full(N, -1); ix[tuple(C.T)] = np.arange(len(C))
    V = np.zeros((len(C), 3)); W = np.zeros(len(C))
    for ax in range(3):
        for o in np.ndindex(2, 2, 2):
            if o[ax]: continue
            a = C + o; b = a.copy(); b[:, ax] += 1; fa, fb = F[tuple(a.T)], F[tuple(b.T)]; m = (fa < 0) != (fb < 0); t = np.where(m, fa / np.where(m, fa - fb, 1), 0); q = a.astype(float); q[:, ax] += t; V += q * m[:, None]; W += m
    V = lo + cell * V / W[:, None]; T = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; s0 = [slice(None)] * 3; s1 = [slice(None)] * 3; s0[ax] = slice(0, -1); s1[ax] = slice(1, None); a, b = S[tuple(s0)], S[tuple(s1)]
        for up in (True, False):
            c = np.argwhere(a & ~b if up else b & ~a); Q = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)): p = c.copy(); p[:, u] -= du; p[:, v] -= dv; Q.append(ix[tuple(p.T)])
            Q = np.array(Q).T; Q = Q if up else Q[:, ::-1]
            # (the quad cut along its shorter diagonal: smoother light over it)
            s = np.linalg.norm(V[Q[:, 0]] - V[Q[:, 2]], axis=1) <= np.linalg.norm(V[Q[:, 1]] - V[Q[:, 3]], axis=1); T += [Q[s][:, [0, 1, 2]], Q[s][:, [0, 2, 3]], Q[~s][:, [1, 2, 3]], Q[~s][:, [1, 3, 0]]]
    T = np.concatenate(T)
    # (loose crumbs go: only pieces of more than a few dozen faces stay)
    lab = np.arange(len(V))
    while True:
        m = lab[T].min(1); new = lab.copy(); np.minimum.at(new, T.ravel(), np.repeat(m, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    keep = np.bincount(lab[T[:, 0]], minlength=len(V)) > 60; T = T[keep[lab[T[:, 0]]]]; us = np.unique(T); re = np.full(len(V), -1); re[us] = np.arange(len(us)); V, T = V[us], re[T]
    for _ in range(smooth):
        E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); s = np.zeros_like(V); c = np.zeros(len(V)); np.add.at(s, E[:, 0], V[E[:, 1]]); np.add.at(c, E[:, 0], 1); V = V * .72 + s / np.maximum(c, 1)[:, None] * .28
    return V, T


def merge(parts):
    V, T, o = [], [], 0
    for v, t in parts: V.append(v); T.append(np.asarray(t) + o); o += len(v)
    return np.concatenate(V), np.concatenate(T)


def turned(m, M, t=(0, 0, 0)): V, T = m; V = V @ np.asarray(M, float).T + A(*t); return V, (T if np.linalg.det(M) > 0 else np.asarray(T)[:, ::-1])


CACHE = os.environ.get("TREVI_CACHE")      # (a folder where carved pieces are kept between runs)
def kept(name, src, make):
    """a piece as it was carved last time, if what it is made from has not changed"""
    if not CACHE: return make()
    f = os.path.join(CACHE, f"{name}-{hashlib.md5(src.encode()).hexdigest()[:10]}.pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    for g in os.listdir(CACHE):
        if g.startswith(name + "-"): os.remove(os.path.join(CACHE, g))
    m = make(); pickle.dump(m, open(f, "wb")); return m


def show(meshes, out, eye, at, fov=30, size=(700, 800), light=(-.45, .75, .55)):
    """meshes [(V, T)] or [(V, T, (r, g, b))] seen from `eye`: points strewn over every face, the nearest kept"""
    from PIL import Image
    w, h = size; w2, h2 = w * 2, h * 2; f = unit(A(*at) - A(*eye)); s = unit(np.cross(f, (0, 1, 0))); u = np.cross(s, f); K = h2 / 2 / math.tan(math.radians(fov) / 2); Z = np.full(w2 * h2, 1e9); I = np.zeros((w2 * h2, 3)); I[:] = (.72, .8, .9); L = unit(light)
    for M in meshes:
        V, T = np.asarray(M[0], float), np.asarray(M[1]).reshape(-1, 3); col = A(*(M[2] if len(M) > 2 else (.93, .9, .84))); P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        face = np.einsum("ij,ij->i", n, P[:, 0] - A(*eye)) < 0; P, n = P[face], n[face]; q = P - A(*eye); z = q @ f; px = np.stack([w2 / 2 + K * (q @ s) / z, h2 / 2 - K * (q @ u) / z], -1); sh = .34 + .16 * n[:, 1] + .62 * np.clip(n @ L, 0, 1) + .1 * np.clip(-n @ f, 0, 1)
        e = np.maximum(np.linalg.norm(px[:, 0] - px[:, 1], axis=1), np.maximum(np.linalg.norm(px[:, 1] - px[:, 2], axis=1), np.linalg.norm(px[:, 2] - px[:, 0], axis=1))); k = np.minimum(np.ceil(e * 1.35).astype(int) + 1, 400)
        for m in np.unique(k):
            g = np.where(k == m)[0]
            a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1)); ok = a + b <= m; a, b = a[ok] / m, b[ok] / m; B = np.stack([1 - a - b, a, b], -1)
            for c in np.array_split(g, max(1, len(g) * len(B) // 3000000 + 1)):
                xy = np.einsum("kj,ijd->ikd", B, px[c]).astype(int); zz = np.einsum("kj,ij->ik", B, z[c]); cc = np.repeat(sh[c][:, None], len(B), 1); ok = (xy[..., 0] >= 0) & (xy[..., 0] < w2) & (xy[..., 1] >= 0) & (xy[..., 1] < h2) & (zz > .05); id_ = xy[..., 1][ok] * w2 + xy[..., 0][ok]; zz, cc = zz[ok], cc[ok]
                o = np.argsort(-zz); id_, zz, cc = id_[o], zz[o], cc[o]; best = np.full(w2 * h2, 1e9); best[id_] = zz; val = np.zeros(w2 * h2); val[id_] = cc; b_ = best < Z; Z[b_] = best[b_]; I[b_] = val[b_][:, None] * col
    im = Image.fromarray((np.clip(I, 0, 1).reshape(h2, w2, 3) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS); im.save(out)
