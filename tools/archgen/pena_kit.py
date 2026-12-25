"""THE MASONRY OF PENA PALACE (pena_palace.py), 2026-12-25: walls drawn as the faces one can see, on both sides of the thickness a measured plan gives.

Walls    ring() lays the faces round a mass (seen from outside) or round a room (from inside); an Op is an opening bored through on a line: every face it meets
         gets its hole, and the two that hold masonry between them are joined by a reveal; window sashes, surrounds and door markers go where the faces are
moulding a profile carried round a contour; crest() merlons, corbel tables and pierced parapets, unit by unit, along a line
Heights are over the palace's terrace (y = 0), which lies Y0 over the foot of the hill.
"""
import math
from collections import defaultdict
import matsumoto_kit as MK
from matsumoto_kit import M3
from kit import r4

PI, Y0 = math.pi, 15.0


class Frame(MK.Frame):
    def place(self, x=0, y=0, z=0, yaw=0): X, Z = self.pt(x, z); return [r4(X), r4(Y0 + y), r4(Z), r4(self.yaw + yaw)]


SITE = Frame()


class Yard(MK.Yard):
    def put(self, role, name, m, places=None, about=None, **kw): return super().put(role, name, m, places or [SITE.place()], about, **kw)


def area(P): return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) / 2


def offset(P, e, closed=True):
    """a contour set out by e (outwards when closed, to the left of its run in plan otherwise), its corners mitred"""
    n = len(P); s = (1 if area(P) > 0 else -1) if closed else 1; out = []
    for i, p in enumerate(P):
        a = P[i - 1] if closed or i else None; b = P[(i + 1) % n] if closed or i < n - 1 else None
        N = []
        for q, r in ((a, p), (p, b)):
            if q is None or r is None: continue
            d = math.dist(q, r)
            if d > 1e-6: N.append(((r[1] - q[1]) / d * s, -(r[0] - q[0]) / d * s))
        if len(N) == 1 or not N: m = N[0] if N else (0, 0); out.append((p[0] + m[0] * e, p[1] + m[1] * e)); continue
        k = max(.25, 1 + N[0][0] * N[1][0] + N[0][1] * N[1][1]); out.append((p[0] + (N[0][0] + N[1][0]) / k * e, p[1] + (N[0][1] + N[1][1]) / k * e))
    return out


def circle(cx, cz, r, n=24, a0=0.0, a1=2 * PI, turn=0.0):
    full = a1 - a0 > 2 * PI - 1e-6; k = n if full else n + 1
    return [(cx + r * math.cos(turn + a0 + (a1 - a0) * i / n), cz + r * math.sin(turn + a0 + (a1 - a0) * i / n)) for i in range(k)]


def earclip(P, holes=()):
    """the triangles of a polygon, its holes joined to it by cuts"""
    P = list(P) if area(P) > 0 else list(P)[::-1]
    for H in sorted(holes, key=lambda h: -max(p[0] for p in h)):
        H = list(H) if area(H) < 0 else list(H)[::-1]; k = max(range(len(H)), key=lambda i: H[i][0]); h = H[k]; best = None
        for i, p in enumerate(P):      # (the nearest corner that sees it)
            if best and math.dist(p, h) >= best[0]: continue
            if not any(_cross(h, p, a, b) for R in [P, *[list(x) for x in holes]] for a, b in zip(R, R[1:] + R[:1])): best = (math.dist(p, h), i)
        i = best[1]; P = P[:i + 1] + H[k:] + H[:k + 1] + P[i:]
    ix = list(range(len(P))); T = []; turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(ix) > 3:
        best = None
        for k in range(len(ix)):
            a, b, c = ix[k - 1], ix[k], ix[(k + 1) % len(ix)]; A, B, C = P[a], P[b], P[c]; t = turn(A, B, C)
            if t <= 1e-9: continue
            if any(turn(A, B, P[j]) > -1e-9 and turn(B, C, P[j]) > -1e-9 and turn(C, A, P[j]) > -1e-9 and P[j] not in (A, B, C) for j in ix): continue
            q = t / max(math.dist(A, B), math.dist(B, C), math.dist(A, C)) ** 2
            if best is None or q > best[0]: best = (q, k)
        if best is None: ix = [i for k, i in enumerate(ix) if abs(turn(P[ix[k - 1]], P[i], P[ix[(k + 1) % len(ix)]])) > 1e-9] if any(abs(turn(P[ix[k - 1]], P[i], P[ix[(k + 1) % len(ix)]])) <= 1e-9 for k, i in enumerate(ix)) else ix[1:]; continue
        k = best[1]; T.append((ix[k - 1], ix[k], ix[(k + 1) % len(ix)])); ix.pop(k)
    if len(ix) == 3: T.append(tuple(ix))
    return P, T


def _cross(a, b, c, d):
    f = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return f(a, b, c) * f(a, b, d) < -1e-9 and f(c, d, a) * f(c, d, b) < -1e-9


class Buf:
    """a mesh gathered triangle by triangle, wound as given"""
    def __init__(self): self.V, self.F, self.ix = [], [], {}

    def v(self, p):
        k = tuple(round(c, 3) for c in p)
        if k not in self.ix: self.ix[k] = len(self.V); self.V.append(k)
        return self.ix[k]

    def poly(self, P, n=None):
        """a convex polygon, turned to look along n"""
        ids = [self.v(p) for p in P]; ids = [a for i, a in enumerate(ids) if a != ids[i - 1]]
        if len(ids) < 3: return
        if n:
            c = [0, 0, 0]
            for i in range(1, len(ids) - 1):
                a, b, d = (self.V[ids[j]] for j in (0, i, i + 1)); u, w = [b[k] - a[k] for k in range(3)], [d[k] - a[k] for k in range(3)]
                c = [c[0] + u[1] * w[2] - u[2] * w[1], c[1] + u[2] * w[0] - u[0] * w[2], c[2] + u[0] * w[1] - u[1] * w[0]]
            if sum(x * y for x, y in zip(c, n)) < 0: ids = ids[::-1]
        for i in range(1, len(ids) - 1):
            if len({ids[0], ids[i], ids[i + 1]}) == 3: self.F.append((ids[0], ids[i], ids[i + 1]))

    def flat(self, P, y, up=True, holes=()):
        Q, T = earclip(P, holes); f = y if callable(y) else (lambda x, z: y)
        for t in T: self.poly([(Q[i][0], f(*Q[i]), Q[i][1]) for i in t], (0, 1 if up else -1, 0))

    def part(self, **kw): return {"type": "mesh", "verts": [c for v in self.V for c in v], "faces": [i for t in self.F for i in t], **kw}


def arch(w, sill, spring, prof="semi", n=8):
    """an opening's outline (u, y), from its left foot up and over; returns the points"""
    h = w / 2; P = []
    if isinstance(prof, tuple):      # ("arcade", arches, head): several arches side by side, standing on columns
        _, k, head = prof; e = w / k; one = arch(e * .94, sill, spring, head, 6 if n == 8 else n)[1:-1]; out = [(-h, sill)]
        for i in range(k): c = -h + e * (i + .5); out += [(u + c, y) for u, y in one if abs(u) <= e / 2]
        return out + [(h, sill)]
    if prof == "flat": P = [(-h, spring), (h, spring)]
    elif prof == "semi": P = [(-h * math.cos(PI * i / n), spring + h * math.sin(PI * i / n)) for i in range(n + 1)]
    elif prof == "seg": P = [(-h * math.cos(PI * i / n), spring + h * .45 * math.sin(PI * i / n)) for i in range(n + 1)]
    elif prof == "shoe":
        R = h * 1.13; c = math.sqrt(R * R - h * h); a = math.asin(c / R); P = [(-R * math.cos(-a + (PI + 2 * a) * i / (n + 2)), spring + c + R * math.sin(-a + (PI + 2 * a) * i / (n + 2))) for i in range(n + 3)]
    elif prof == "point": R = w * .95; c = R - h; t = math.acos(c / R); L = [(c - R * math.cos(t * i / (n // 2)), spring + R * math.sin(t * i / (n // 2))) for i in range(n // 2 + 1)]; P = L + [(-u, y) for u, y in L[-2::-1]]
    elif prof == "ogee":      # (round at the haunch, hollow to its tip)
        L = [(-h * math.cos(PI * i / 10), spring + h * .92 * math.sin(PI * i / 10)) for i in range(4)] + [(-h * .3, spring + h * .92), (-h * .1, spring + h * 1.08), (0, spring + h * 1.3)]; P = L + [(-u, y) for u, y in L[-2::-1]]
    elif prof == "round": return [(-h * math.cos(2 * PI * i / 16 + .01), spring + h * math.sin(2 * PI * i / 16 + .01)) for i in range(16)]
    return [(-h, sill)] + P + [(h, sill)]


class Op:
    """an opening on a line: a point, the way it looks out (dx, dz), its width, sill, springing and head; `reach` how far in and out it bores"""
    def __init__(self, at, d, w, sill, spring, prof="semi", reach=(2.6, 2.6), **kw):
        n = math.hypot(*d); self.at, self.d, self.w, self.sill, self.spring, self.prof, self.reach, self.kw = at, (d[0] / n, d[1] / n), w, sill, spring, prof, reach, kw
        self.line = arch(w, sill, spring, prof); self.top = max(y for _, y in self.line); self.low = min(y for _, y in self.line); self.hits = []

    def yaw(self): return math.atan2(*self.d)

    def pt(self, u, t): return (self.at[0] + self.d[0] * t + self.d[1] * u, self.at[1] + self.d[1] * t - self.d[0] * u)      # (u: along the frame's own x)


class Walls:
    def __init__(self, Y): self.Y, self.faces, self.ops, self.buf, self.doors = Y, [], [], defaultdict(Buf), []

    def ring(self, P, y0, y1, role, out=True, bands=(), skip=(), closed=True, roles={}):
        """the faces along a contour, from y0 to y1; `bands` [(y, role), ...] what lies under those heights, `roles` {edge: role}; out: seen from outside the contour (to the right of an open one)"""
        s = (1 if area(P) > 0 else -1) if closed else 1; n = len(P)
        for i in range(n if closed else n - 1):
            p, q = P[i], P[(i + 1) % n]; L = math.dist(p, q)
            if i in skip or L < .01: continue
            nx, nz = (q[1] - p[1]) / L * s, -(q[0] - p[0]) / L * s
            if not out: nx, nz = -nx, -nz
            self.faces.append((p, q, (nx, nz), y0, y1, roles.get(i, role), bands, []))

    def op(self, *a, **kw): o = Op(*a, **kw); self.ops.append(o); return o

    def finish(self):
        for o in self.ops:
            for f in self.faces:
                p, q, n, y0, y1, *_ = f; k = n[0] * o.d[0] + n[1] * o.d[1]
                if abs(k) < .5 or o.low > y1 - .02 or o.top < y0 + .02: continue
                t = ((p[0] - o.at[0]) * n[0] + (p[1] - o.at[1]) * n[1]) / k
                if not -o.reach[0] <= t <= o.reach[1]: continue
                L = math.dist(p, q); e = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
                def at(u, t0=((p[0] - o.at[0]) * n[0] + (p[1] - o.at[1]) * n[1]), k=k, n=n): t = (t0 - (o.d[1] * u * n[0] - o.d[0] * u * n[1])) / k; return o.pt(u, t)
                us = [(at(u)[0] - p[0]) * e[0] + (at(u)[1] - p[1]) * e[1] for u, _ in o.line]
                if max(us) < 0 or min(us) > L: continue
                if min(us) < .02 or max(us) > L - .02:
                    if min(us) < -.3 or max(us) > L + .3 or max(us) - min(us) > L: continue
                    print(f"  opening at {o.at[0]:.1f},{o.at[1]:.1f} sill {o.sill} w {o.w} runs off its face ({min(us):.2f}..{max(us):.2f} of {L:.2f})")
                f[7].append([(u, y) for u, (_, y) in zip(us, o.line)]); o.hits.append((t, k, at))
            o.hits.sort(key=lambda h: h[0])
        for f in self.faces: self._face(*f)
        for o in self.ops: self._reveal(o)
        for (role, name), b in self.buf.items():
            if b.F: self.Y.put(role, name, b, **({"walked": True} if role in ("threshold",) else {}))

    def _face(self, p, q, n, y0, y1, role, bands, holes):
        L = math.dist(p, q); e = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); B = []; lo = y0
        for y, r in bands:
            if y > lo + .005: B.append((lo, min(y, y1), r)); lo = min(y, y1)
        if lo < y1 - .005: B.append((lo, y1, role))
        us = sorted({0.0, L} | {min(max(u, 0), L) for h in holes for u, _ in h}); us = [u for i, u in enumerate(us) if i == 0 or u - us[i - 1] > 1e-4]
        run = {}      # (level strips side by side are one)
        for a, b in zip(us, us[1:]):
            m = (a + b) / 2; gaps = []
            for h in holes:
                ys = []
                for (u0, v0), (u1, v1) in zip(h, h[1:] + h[:1]):
                    if (u0 - m) * (u1 - m) < 0: g = lambda u: v0 + (v1 - v0) * (u - u0) / (u1 - u0); ys.append((g(m), g(a), g(b)))
                if len(ys) >= 2: ys.sort(); gaps.append((ys[0], ys[-1]))
            gaps.sort(); low = (y0, y0); cells = []
            for g0, g1 in gaps: cells.append((low, (max(g0[1], y0), max(g0[2], y0)))); low = (g1[1], g1[2])
            cells.append((low, (y1, y1)))
            for (la, lb), (ha, hb) in cells:
                if ha - la < 1e-4 and hb - lb < 1e-4: continue
                for c0, c1, r in B:
                    P = [(a, la), (b, lb), (b, hb), (a, ha)]
                    for lim, sg in ((c0, 1), (c1, -1)):
                        Q = []
                        for (u0, v0), (u1, v1) in zip(P, P[1:] + P[:1]):
                            i0, i1 = (v0 - lim) * sg >= -1e-9, (v1 - lim) * sg >= -1e-9
                            if i0: Q.append((u0, v0))
                            if i0 != i1: t = (lim - v0) / (v1 - v0); Q.append((u0 + (u1 - u0) * t, lim))
                        P = Q
                        if len(P) < 3: break
                    if len(P) == 4 and abs(la - lb) + abs(ha - hb) < 1e-6:
                        k = (r, round(P[0][1], 4), round(P[2][1], 4)); R_ = run.setdefault(k, [])
                        if R_ and abs(R_[-1][1] - a) < 1e-6: R_[-1][1] = b
                        else: R_.append([a, b])
                        continue
                    if len(P) >= 3: self.buf[(r, r)].poly([(p[0] + e[0] * u, v, p[1] + e[1] * u) for u, v in P], (n[0], 0, n[1]))
        for (r, v0, v1), R_ in run.items():
            for a, b in R_: self.buf[(r, r)].poly([(p[0] + e[0] * u, v, p[1] + e[1] * u) for u, v in ((a, v0), (b, v0), (b, v1), (a, v1))], (n[0], 0, n[1]))

    def _reveal(self, o):
        H = o.hits; k = o.kw; pairs = [(H[i], H[i + 1]) for i in range(len(H) - 1) if H[i][1] < 0 < H[i + 1][1]]
        if not pairs: print(f"  opening at {o.at[0]:.1f},{o.at[1]:.1f} sill {o.sill} w {o.w}: no wall ({[(round(h[0], 2), h[1] > 0) for h in H]})"); return
        role = k.get("role", "reveal"); D = (o.d[0], 0, o.d[1])
        for (t0, _, a0), (t1, _, a1) in pairs:
            n = len(o.line)
            for i in range(n if o.prof == "round" else n):
                (u0, y0), (u1, y1) = o.line[i], o.line[(i + 1) % n]; last = i == n - 1 and o.prof != "round"
                A, B = a0(u0), a0(u1); C, E = a1(u1), a1(u0); 
                s = lambda u: (o.d[1] * u, -o.d[0] * u); nu, ny = y1 - y0, u0 - u1      # (the air is to the right of the outline's run)
                N = (s(nu)[0], ny, s(nu)[1])
                r = "threshold" if last and k.get("walk", o.sill < o.kw.get("floor", -99) + .05) else role
                self.buf[(r, r)].poly([(A[0], y0, A[1]), (B[0], y1, B[1]), (C[0], y1, C[1]), (E[0], y0, E[1])], N)
        t0, t1 = pairs[0][0][0], pairs[-1][1][0]; yaw = o.yaw(); at = lambda t, y=0, turn=0: SITE.place(*(lambda p: (p[0], y, p[1]))(o.pt(0, t)), yaw + turn)
        o.t0, o.t1, o.place = t0, t1, at
        for hook in k.get("dress", ()): hook(self.Y, o)
        if k.get("door"): self.doors.append((at(k.get("leaf", (t0 + t1) / 2)), o.w, o.top - o.sill, k["door"], o.sill)); self.doors[-1][0][1] = r4(Y0 + o.sill)


# ---- pieces along a line ---------------------------------------------------------------------------------------------
def moulding(Y, role, name, P, prof, y, closed=True, out=1):
    """a profile [(e, y), ...] (a closed loop) carried round a contour, set out to e; out -1: into a room"""
    C = [offset(P, e * out, closed) for e, _ in prof]; k = len(P)
    m = M3().rings([[(*(lambda q: (q[0], y + v, q[1]))(C[j][i]),) for j, (_, v) in enumerate(prof)] for i in range(k)], caps=not closed, loop=closed); Y.put(role, name, m)


def along(P, step, closed=True, ends=0.0, out=1):
    """(middle, yaw, width) of whole units about `step` wide along a contour's edges, looking out"""
    s = (1 if area(P) > 0 else -1) if closed else 1; n = len(P); s *= out
    for i in range(n if closed else n - 1):
        p, q = P[i], P[(i + 1) % n]; L = math.dist(p, q) - 2 * ends
        if L < step * .45: continue
        k = max(1, round(L / step)); d = ((q[0] - p[0]) / (L + 2 * ends), (q[1] - p[1]) / (L + 2 * ends)); yaw = math.atan2(d[1] * s, -d[0] * s)
        for j in range(k): t = ends + L * (j + .5) / k; yield (p[0] + d[0] * t, p[1] + d[1] * t), yaw, r4(L / k)


def crest(Y, role, name, P, y, step, make, closed=True, ends=0.0, out=1, inset=0.0, wd=.05):
    """a unit made for its width, drawn once a width and set along a contour"""
    if inset: P = offset(P, -inset * out, closed)
    for (x, z), yaw, w in along(P, step, closed, ends, out): w = round(round(w / wd) * wd, 3); Y.share(role, name, (w,), lambda w=w: make(w), SITE.place(x, y, z, yaw))


def tube(m, path, r, n=6, up=(0, 1, 0), twist=0.0, lobes=0, depth=0.0):
    """a round bar along points; with lobes a rope"""
    R = []; L = 0
    for i, p in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; d = [b[k] - a[k] for k in range(3)]; l = math.sqrt(sum(c * c for c in d)) or 1; d = [c / l for c in d]
        s = [up[1] * d[2] - up[2] * d[1], up[2] * d[0] - up[0] * d[2], up[0] * d[1] - up[1] * d[0]]; q = math.sqrt(sum(c * c for c in s)) or 1; s = [c / q for c in s]
        t = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]]; rr = r[i] if isinstance(r, (list, tuple)) else r
        if i: L += math.dist(path[i - 1], p)
        R.append([tuple(p[k] + rr * (1 + (depth * math.cos(lobes * (2 * PI * j / n) + twist * L) if lobes else 0)) * (math.cos(2 * PI * j / n) * s[k] + math.sin(2 * PI * j / n) * t[k]) for k in range(3)) for j in range(n)])
    return m.rings(R)


def lathe(prof, n=10, **kw): return M3().lathe(prof, n, **kw)


def ellipsoid(m, c, r, n=8, k=5, f=None):
    R = []
    for i in range(k + 1):
        a = -PI / 2 + PI * i / k; R.append([(c[0] + r[0] * max(.02, math.cos(a)) * math.cos(2 * PI * j / n), c[1] + r[1] * math.sin(a), c[2] + r[2] * max(.02, math.cos(a)) * math.sin(2 * PI * j / n)) for j in range(n)])
    return m.rings([[f(p) for p in r_] for r_ in R] if f else R)


def knob(m, c, r, axis=2, n=5):
    """half a bead standing out of a face along an axis (its root open)"""
    a = [i for i in range(3) if i != axis]; o = len(m.V); s = 1 if r > 0 else -1; r = abs(r)
    for k, h in ((1, -.2), (.8, .62)):
        for i in range(n): p = list(c); p[a[0]] += r * k * math.cos(2 * PI * i / n + h); p[a[1]] += r * k * math.sin(2 * PI * i / n + h); p[axis] += s * r * h; m.V.append(tuple(p))
    p = list(c); p[axis] += s * r; m.V.append(tuple(p)); f = s * (1 if axis != 1 else -1)
    for i in range(n):
        j = (i + 1) % n
        for t in ((o + i, o + j, o + n + j), (o + i, o + n + j, o + n + i), (o + n + i, o + n + j, o + 2 * n)): m.F.append(t if f > 0 else t[::-1])
    return m


def vault(x0, x1, z0, z1, ys, yc, n=8):
    """a groined bay seen from below: the higher of two crossing arches (so its edges are the wall arches)"""
    b = Buf(); f = lambda t: math.sqrt(max(0, 1 - t * t)); h = lambda a, c: ys + (yc - ys) * max(f(a), f(c)); g = [-math.cos(PI * i / n) for i in range(n + 1)]
    X = lambda a: (x0 + x1) / 2 + a * (x1 - x0) / 2; Z = lambda c: (z0 + z1) / 2 + c * (z1 - z0) / 2; p = lambda a, c: (X(a), h(a, c), Z(c))
    for i in range(n):
        for j in range(n):
            q = [p(g[i], g[j]), p(g[i + 1], g[j]), p(g[i + 1], g[j + 1]), p(g[i], g[j + 1])]; k = (i < n / 2) == (j < n / 2)
            for t in (((0, 1, 2), (0, 2, 3)) if k else ((0, 1, 3), (1, 2, 3))): b.poly([q[c] for c in t], (0, -1, 0))
    return b


def rib(m, a, b, ys, yc, w=.16, d=.2, n=8, prof=None):
    """a groin's rib from corner to corner under the web"""
    f = lambda t: math.sqrt(max(0, 1 - t * t)); g = [-math.cos(PI * i / n) for i in range(n + 1)]; P = [((a[0] + b[0]) / 2 + t * (b[0] - a[0]) / 2, ys + (yc - ys) * f(t), (a[1] + b[1]) / 2 + t * (b[1] - a[1]) / 2) for t in g]
    return m.bar(P, prof or [(-w / 2, .04), (-w / 2, -d * .4), (-w * .22, -d), (w * .22, -d), (w / 2, -d * .4), (w / 2, .04)])
