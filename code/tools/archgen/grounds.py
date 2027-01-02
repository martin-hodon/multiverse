"""grounds.py -- THE GROUND ROUND A CHURCH, AND ITS DOORS (2027-01-01): its close, its square, its churchyard, laid out round what the building covers (grounds.mjs measures it), for any generator
with an `add(name, part)`. The pieces are setting.py's, and the old town's own: turf that follows the walls with a paved strip along them, gravel walks, iron railings, precinct walls, graves, crosses,
fountains, figures. The building stands on the level ground (base: one flat slab as large as the site), y = 0 its floor and the paving.

    S = Ground(key, add); S.site(w=20, e=14, n=12, s=12)       metres beyond the building: west (+z), east (-z), north (-x), south (+x)
    S.way("west walk", [(0, z), ...], 3); S.turf()             every walk and square laid first is cut out of the grass
    S.base, S.looks, S.doorways(style...)                      for the building's file, its finish, its doors
Used by minster.py."""
import json, math, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import setting
from setting import STONES, LEAF, ribbon, band, along, rect
from kit import ROOT, at, r4, write_json, index_add
from meshkit import Mesh
from monument import rails
from statuary import statue
from towers import G, cw
T2 = 2 * math.pi; INF = 1e9


def measure(key):
    o = subprocess.run(["node", os.path.join(ROOT, "code/tools/archgen/grounds.mjs"), key], capture_output=True, text=True); L = [l for l in o.stdout.splitlines() if l.startswith("{")]
    if not L: raise SystemExit(f"{key}: not measured: {o.stderr[-600:]}")
    return json.loads(L[-1])


class Ground:
    def __init__(s, key, name=None, add=None, data=None):
        import numpy as np
        s.np, s.key, s.name, s.add_, s.looks, s.doors, s.cuts, s.parts = np, key, name or key, add, [], [], [], []; d = s.d = data or measure(key); c = s.c = d["cell"]; pad = s.pad = 40; n = int(pad / c); M = np.zeros((d["nx"] + 2 * n, d["nz"] + 2 * n), bool)
        for i, r in enumerate(d["mask"]):
            j = 0
            for k, v in enumerate(r): M[i + n, n + j:n + j + v] = bool(k % 2); j += v
        s.ox, s.oz = d["x0"] - pad, d["z0"] - pad; s.x0, s.z0 = d["x0"], d["z0"]; s.x1, s.z1 = d["x0"] + d["nx"] * c, d["z0"] + d["nz"] * c; s.R = random.Random(len(key) * 7)
        # how far every cell lies from the building, up to 16 m: first along z, then across
        K = int(16 / c); g = np.where(M, 0, K).astype(float)
        for j in range(1, g.shape[1]): g[:, j] = np.minimum(g[:, j], g[:, j - 1] + 1)
        for j in range(g.shape[1] - 2, -1, -1): g[:, j] = np.minimum(g[:, j], g[:, j + 1] + 1)
        D = g * g
        for k in range(1, K + 1): q = (g * g + k * k); D[k:] = np.minimum(D[k:], q[:-k]); D[:-k] = np.minimum(D[:-k], q[k:])
        s.D = np.sqrt(np.minimum(D, K * K)) * c; s.M = M; s.gutter = False
    # ---- setting.py's T: its parts come in over G, and lie on y = 0 here
    def A(s, nm, d, about=None):
        d = {**d, "at": [[p[0], r4(p[1] - G) if isinstance(p[1], (int, float)) else p[1], *p[2:]] for p in d["at"]]} if "at" in d and not d.pop("_own", 0) else d; s.put(nm, d, about)
    def put(s, nm, d, about=None): s.parts.append(nm); s.add_(nm, {**d, **({"_about": about} if about else {})})
    def look(s, names, **rule): s.looks.append({"parts": list(names), **rule})
    def off(s, x, z):
        """metres from the building"""
        i, j = int((x - s.ox) / s.c), int((z - s.oz) / s.c); return float(s.D[i, j]) if 0 <= i < s.D.shape[0] and 0 <= j < s.D.shape[1] else 16.0
    def site(s, w=20, e=14, n=12, s_=12, stone="grey", pat="floors/flagstones"):
        s.sx0, s.sz0, s.sx1, s.sz1 = s.x0 - n, s.z0 - e, s.x1 + s_, s.z1 + w; s.base = {"height": .3, "steps": 1, "margin": 0, "plan": {"points": [[r4(x), r4(z)] for x, z in rect(s.sx0, s.sz0, s.sx1, s.sz1)]}}
        s.ground = {"parts": ["base"], "surface": "floor", "side": "out", "pattern": pat, "palette": STONES.get(stone, stone)}; return s
    def outline(s, gap=1.4, fill=6.6):
        """the edge of the strip paved along the walls, `gap` from them: [closed polygons], straight from buttress to buttress (bays under `fill` wide are closed over), its corners square"""
        np, c = s.np, s.c
        def spread(B, k):
            """B grown by k cells each way, squarely"""
            for ax in (0, 1):
                n = B.cumsum(ax); pad_ = np.concatenate([np.zeros_like(n.take([0], ax)), n], ax); N = B.shape[ax]; i = np.arange(N); B = (pad_.take(np.minimum(i + k + 1, N), ax) - pad_.take(np.maximum(i - k, 0), ax)) > 0
            return B
        k = round(fill / 2 / c); B = spread(~spread(~spread(s.M, k), k), round(gap / c)); B[0] = B[-1] = False; B[:, 0] = B[:, -1] = False
        # its edges, each with the full cell on the left, joined into loops
        E = {}
        for (i, j), e in ((d, q) for q, a, b in ((0, B & ~np.roll(B, 1, 0), 0), (1, B & ~np.roll(B, -1, 0), 0), (2, B & ~np.roll(B, 1, 1), 0), (3, B & ~np.roll(B, -1, 1), 0)) for d in zip(*(v.tolist() for v in np.nonzero(a)))):
            p, q = {0: ((i, j), (i, j + 1)), 1: ((i + 1, j + 1), (i + 1, j)), 2: ((i + 1, j), (i, j)), 3: ((i, j + 1), (i + 1, j + 1))}[e]; E.setdefault(p, []).append(q)
        L = []
        while E:
            a = next(iter(E)); P = [a]; q = E[a].pop(); E[a] or E.pop(a)
            while q != a: P.append(q); n = E[q].pop(0); E[q] or E.pop(q); q = n
            if len(P) > 40: L.append(s._straight([(s.ox + x * c, s.oz + z * c) for x, z in P], .75 * c))
        return [P for P in L if len(P) > 3]
    def _straight(s, P, tol):
        """a closed line told by as few points as lie within `tol` of it"""
        import sys; sys.setrecursionlimit(20000)
        def cut(a, b):
            (ax, az), (bx, bz) = P[a], P[b % len(P)]; l = math.hypot(bx - ax, bz - az); d, m = max(((abs((bx - ax) * (P[i][1] - az) - (bz - az) * (P[i][0] - ax)) / l if l else math.hypot(P[i][0] - ax, P[i][1] - az)), i) for i in range(a + 1, b)) if b - a > 1 else (0, 0)
            return cut(a, m) + cut(m, b) if d > tol else [P[a]]
        k = min(range(len(P)), key=lambda i: (P[i][0] + P[i][1], P[i][0])); P = P[k:] + P[:k]; m = max(range(len(P)), key=lambda i: math.dist(P[i], P[0])); E = cut(0, m) + cut(m, len(P)); n = len(E); L = []
        for a, b in zip(E, E[1:] + E[:1]):                                                         # (what runs nearly along an axis runs along it)
            u, v = b[0] - a[0], b[1] - a[1]; c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); L.append((*c, *((u, 0) if abs(v) < .12 * abs(u) else (0, v) if abs(u) < .12 * abs(v) else (u, v))))
        out = []
        for i in range(n):
            (x, z, u, v), (X, Z, U, V) = L[i - 1], L[i]; D = u * V - v * U; f = lambda q: q / (math.hypot(u, v) * math.hypot(U, V) or 1)
            if abs(f(D)) > .2: k = ((X - x) * V - (Z - z) * U) / D; out.append((x + u * k, z + v * k))
            else: e = E[i]; out += [(x + u * k, z + v * k) for k in [((e[0] - x) * u + (e[1] - z) * v) / (u * u + v * v or 1)]] + [(X + U * k, Z + V * k) for k in [((e[0] - X) * U + (e[1] - Z) * V) / (U * U + V * V or 1)]]
        return [p for i, p in enumerate(out) if math.dist(p, out[i - 1]) > .05]
    # ---- what is laid
    def cut(s, P, r=None, closed=False): s.cuts.append((list(P), r, closed))
    def free(s, x, z, r=0.0): return s.off(x, z) >= r + 1.0 and s.sx0 + r < x < s.sx1 - r and s.sz0 + r < z < s.sz1 - r and all(s._cut(x, z, q) < -r for q in s.cuts)
    def _cut(s, x, z, q):
        """over 0 inside a walk or a square: how deep"""
        P, r, closed = q; d = INF; ins = False; n = len(P)
        for i in range(n if r is None or closed else n - 1):
            (ax, az), (bx, bz) = P[i], P[(i + 1) % n]; vx, vz = bx - ax, bz - az; t = max(0, min(1, ((x - ax) * vx + (z - az) * vz) / ((vx * vx + vz * vz) or 1))); d = min(d, math.hypot(x - ax - vx * t, z - az - vz * t))
            if r is None and (az > z) != (bz > z) and x < ax + (z - az) * vx / (vz or 1e-9): ins = not ins
        return r - d if r is not None else d if ins else -d
    def pave(s, nm, P, stone="sand", pat="floors/flagstones", h=.03, cut=True, about=None, **k):
        """a square or a court of its own paving"""
        s.put(nm, {"type": "prism", "plan": setting.flat(P), "height": h, "flatRoof": True, "railing": False, "walked": True, "at": [at(0, 0, 0)]}, about); s.look([nm], surface="floor", pattern=pat, palette=STONES.get(stone, stone), **k)
        if cut: s.cut(P)
    def way(s, nm, P, w=2.4, stone="sand", pat="stone/sand", edge=None, closed=False, about=None):
        """a walk w wide through the points P, of gravel or stone"""
        a, b = band(P, w / 2, closed=closed); M = Mesh(); M.rings([[(p[0], y, p[1]) for p, y in ((u, -.05), (v, -.05), (v, .025), (u, .025))] for u, v in zip(a, b)], loop=closed); s.put(nm, M.part(at=[at(0, 0, 0)], walked=True), about); s.look([nm], pattern=pat, palette=STONES.get(stone, stone), moss=False); s.cut(P, w / 2, closed)
    def turf(s, gap=1.4, step=1.0, h=.07, palette="lawn", nm="turf", about="THE GRASS, up to a paved strip along the walls"):
        """grass over all that is left of the site: full cells joined into strips, the ones at an edge cut to it"""
        np = s.np; nx, nz = round((s.sx1 - s.sx0 - .8) / step), round((s.sz1 - s.sz0 - .8) / step); X = [s.sx0 + .4 + step * i for i in range(nx + 1)]; Z = [s.sz0 + .4 + step * j for j in range(nz + 1)]
        edge = s.outline(gap) if s.gutter else []; F = np.array([[min(s.off(x, z) - gap, 3.0) for z in Z] for x in X]) if not edge else np.full((nx + 1, nz + 1), 3.0)
        if edge:
            W = Mesh()
            for P in edge:                                                                          # (its gutter, left out where a walk or a square comes up to the wall)
                Q_ = [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, not i) for a, b in zip(P, P[1:] + P[:1]) for n in [max(1, round(math.dist(a, b) / .5))] for i in range(n)]; free = [all(s._cut(x, z, q) < .1 for q in s.cuts) for x, z, _ in Q_]
                if all(free): ribbon([P], .5, -.02, .085, W, closed=True); continue
                k = free.index(False); Q_, free = Q_[k:] + Q_[:k], free[k:] + free[:k]; run = []
                for (x, z, corner), ok_ in zip(Q_ + Q_[:1], free + [False]):
                    if ok_: run.append((x, z, corner)); continue
                    if len(run) > 3: ribbon([[q[:2] for i, q in enumerate(run) if q[2] or i in (0, len(run) - 1)]], .5, -.02, .085, W)
                    run = []
            s.put("gutter", W.part(at=[at(0, 0, 0)], walked=True), "the paved border along the walls, its gutter of setts"); s.look(["gutter"], surface="floor", pattern="stone/granite", palette=STONES["dark"], moss=False)
            s.cuts = [*((P, None, True) for P in edge), *s.cuts]
        for q in s.cuts:
            x0, x1, z0, z1 = (f(p[i] for p in q[0]) + e for i in (0, 1) for f, e in ((min, -4 - (q[1] or 0)), (max, 4 + (q[1] or 0))))
            for i, x in enumerate(X):
                if x0 < x < x1:
                    for j, z in enumerate(Z):
                        if z0 < z < z1: F[i, j] = min(F[i, j], -s._cut(x, z, q))
        M, ok = Mesh(), F > 0; full = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]; V, T = M.V, M.F
        def face(P):
            k = len(V) // 1; V.extend((x, h, z) for x, z in P); T.extend((k, k + i, k + i + 1) for i in range(1, len(P) - 1))
        def skirt(p, q): k = len(V); V.extend([(p[0], h, p[1]), (q[0], h, q[1]), (q[0], -.03, q[1]), (p[0], -.03, p[1])]); T.extend([(k, k + 2, k + 1), (k, k + 3, k + 2)])
        done = np.zeros_like(full)
        for i in range(nx):
            for j in range(nz):
                if full[i, j] and not done[i, j]:
                    b = j
                    while b + 1 < nz and full[i, b + 1] and not done[i, b + 1] and b - j < 23: b += 1
                    a = i
                    while a + 1 < nx and full[a + 1, j:b + 1].all() and not done[a + 1, j:b + 1].any() and a - i < 23: a += 1
                    done[i:a + 1, j:b + 1] = True; face([(X[i], Z[j]), (X[i], Z[b + 1]), (X[a + 1], Z[b + 1]), (X[a + 1], Z[j])])
                elif not full[i, j] and (ok[i, j] or ok[i + 1, j] or ok[i, j + 1] or ok[i + 1, j + 1]):
                    C = [(X[i], Z[j], F[i, j]), (X[i], Z[j + 1], F[i, j + 1]), (X[i + 1], Z[j + 1], F[i + 1, j + 1]), (X[i + 1], Z[j], F[i + 1, j])]; P, E = [], []
                    for p, q in zip(C, C[1:] + C[:1]):
                        if p[2] > 0: P.append(p[:2])
                        if (p[2] > 0) != (q[2] > 0): t = p[2] / (p[2] - q[2]); P.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)); E.append((P[-1], p[2] > 0))
                    if len(P) > 2: face(P)
                    for k in range(0, len(E) - 1, 2): a_, b_ = (E[k], E[k + 1]) if E[k][1] else (E[k + 1], E[k]); skirt(a_[0], b_[0])
        for i in range(nx):
            for j, d in ((0, 1), (nz, -1)):
                if full[i, min(j, nz - 1)]: p, q = (X[i], Z[j]), (X[i + 1], Z[j]); skirt(*((q, p) if d > 0 else (p, q)))
        for j in range(nz):
            for i, d in ((0, 1), (nx, -1)):
                if full[min(i, nx - 1), j]: p, q = (X[i], Z[j]), (X[i], Z[j + 1]); skirt(*((p, q) if d > 0 else (q, p)))
        if V: s.put(nm, M.part(at=[at(0, 0, 0)], walked=True), about); s.look([nm], pattern="materials/grass", palette=palette, moss=False)
    # ---- what stands on it
    def trees(s, nm, species, h, pts, clear=3.5, pits=None, about=None):
        L = [p for p in pts if s.off(*p) >= clear + .5 and s.sx0 + 1 < p[0] < s.sx1 - 1 and s.sz0 + 1 < p[1] < s.sz1 - 1]
        if L: setting.trees(s, nm, species, h, L, pits, about)
        return L
    def railing(s, nm, ways, h=1.25, step=.28, kerb=True, about=None):
        """iron railings on a low kerb along each way"""
        B, M = [], Mesh(); foot = .3 if kerb else 0
        for P in ways:
            for a, b in zip(P, P[1:]):
                l = math.dist(a, b); n = max(1, round(l / step)); p = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                B += [[*(p(0)[0], foot + e, p(0)[1]), *(p(1)[0], foot + e, p(1)[1])] for e in (.12, h - .18)]; M_ = [p(i / n) for i in range(n + 1)]; B += [[x, foot - .03, z, x, foot + h, z] for x, z in M_]
        if kerb: s.put(f"{nm} kerb", ribbon(ways, .3, -.02, foot).part(at=[at(0, 0, 0)])); s.look([f"{nm} kerb"], pattern="stone/ashlar", palette=STONES["sand"])
        s.put(nm, rails(B, .016), about); s.look([nm], color="#26292a", accent="#3a3e40", pat="plain", moss=False)
    def wall(s, nm, ways, h=2.6, t=.6, stone=None, closed=False, pat="stone/rubble", cap="stone", about=None):
        """a precinct wall with its coping"""
        M = ribbon(ways, t, -.02, h, closed=closed); ribbon(ways, t + .24, h - .01, h + .2, M, closed=closed, top=.12); s.put(nm, M.part(at=[at(0, 0, 0)]), about)
        if stone: s.look([nm], pattern=pat, palette=stone)
    def graves(s, nm, areas, n, style=("stone", "stone", "cross", "kerb"), about=None):
        """old graves in rows over the rectangles [(x0, z0, x1, z1)...], their heads to the west"""
        L = [(x + s.R.uniform(-.25, .25), z + s.R.uniform(-.2, .2)) for x0, z0, x1, z1 in areas for x in _steps(x0, x1, 1.9) for z in _steps(z0, z1, 3.2)]; L = [p for p in L if s.free(*p, 1.0)]; s.R.shuffle(L)
        for i, k in enumerate(dict.fromkeys(style)):
            P = [p for j, p in enumerate(L[:n]) if style[j % len(style)] == k]
            if P: s.put(f"{nm}, {k}", {"type": "item", "item": "items/graves/grave", "params": {"style": k}, "at": [at(x, .06, z, math.pi / 2 + s.R.uniform(-.05, .05)) for x, z in P]}, about if not i else None)
    def item(s, nm, path, pts, y=0.0): s.put(nm, {"type": "item", "item": f"items/{path}", "at": [at(p[0], y, p[1], p[2] if len(p) > 2 else 0) for p in pts]})
    def lamps(s, pts, nm="street lamps"): s.item(nm, "modern/street/heritage-lamp", [p for p in pts if s.off(p[0], p[1]) > 1.2])
    def benches(s, pts, nm="benches"): s.item(nm, "modern/street/bench", [(x, z, a - math.pi / 2) for x, z, a in pts])      # (a: the way one looks)
    def fountain(s, nm, x, z, R=3.4, h=3.2, stone=None, sides=8, figure=None, bowls=1, about=None):
        """a basin on its step, a pillar in it with a bowl or two, jets; `figure` a statue's words on top"""
        st = stone or STONES["sand"]; M = Mesh(); q = math.pi / sides; M.lathe([(R + .9, -.02), (R + .9, .16), (R + .45, .16), (R + .45, .32), (R + .1, .32), (R + .1, .95), (R + .22, .98), (R + .22, 1.12), (R - .22, 1.12), (R - .22, .4), (.02, .4)], sides, turn=q); y = .38; rs = []
        prof = [(.55, y), (.55, y + .5), (.34, y + .62), (.3, y + h * .42), (.42, y + h * .46)]; r = R * .42; yb = y + h * .5; prof += [(r, yb + .3), (r + .06, yb + .42), (r - .08, yb + .42), (.25, yb + .22)]; rs.append((r, yb + .36))
        if bowls > 1: r2, y2 = r * .55, y + h * .8; prof += [(.2, y2 - .1), (r2, y2 + .2), (r2 + .05, y2 + .3), (r2 - .08, y2 + .3), (.18, y2 + .12)]; rs.append((r2, y2 + .25))
        top = y + h; prof += [(.17, top - .25), (.3, top - .15), (.3, top), (.02, top)]; M.lathe(prof, 16, turn=0); s.put(nm, M.part(at=[at(x, 0, z)]), about); s.look([nm], pattern="stone/ashlar fine", palette=st)
        pts = [r4(c) for k in range(24) for c in ((R - .2) * math.sin(T2 * k / 24), (R - .2) * math.cos(T2 * k / 24))]; s.put(f"{nm} water", {"type": "marker", "role": "flow", "at": [at(x, .86, z)], "data": {"kind": "basin", "pts": pts}})
        for k, (r, yy) in enumerate(rs): s.put(f"{nm} falls{'' if not k else ' 2'}", {"type": "marker", "role": "flow", "at": [at(x, yy, z)], "data": {"kind": "ring", "r": r4(r * .96), "count": 8, "h": .12, "out": r4(r * .35), "wide": .05, "n": 3, "spread": .05}})
        if figure: s.figure(f"{nm} figure", x, z, top, 0, foot=False, **figure)
        else: s.put(f"{nm} jet", {"type": "marker", "role": "flow", "at": [at(x, top, z)], "data": {"kind": "spray", "h": 1.1, "r": .04, "n": 4, "spread": .12}})
        s.cut([(x + (R + 2.2) * math.sin(T2 * k / 16), z + (R + 2.2) * math.cos(T2 * k / 16)) for k in range(16)])
    def figure(s, nm, x, z, y=0.0, yaw=0.0, foot=True, h=2.4, w=1.5, stone=None, about=None, of="bronze", **d):
        """a statue of bronze or marble (`of`), on a pedestal of its own if `foot`, looking to `yaw` (0: to the west)"""
        if foot: M = Mesh(); M.box(0, 0, w + .9, w + .9, -.02, .22).box(0, 0, w + .4, w + .4, .2, .45).box(0, 0, w, w, .43, h - .25, .92).box(0, 0, w + .3, w + .3, h - .27, h); s.put(f"{nm} pedestal", M.part(at=[at(x, y, z, yaw)]), about); s.look([f"{nm} pedestal"], pattern="stone/ashlar fine", palette=stone or STONES["sand"]); y += h
        s.put(nm, {**statue((x, y, z), **{"kind": "man", "pose": "stand", "style": "gothic", "stone": of, "scale": 1.3, **d, "face": r4(yaw - math.pi / 2)})}, None if foot else about)
    def cross(s, nm, x, z, h=5.0, stone=None, steps=3, sides=8, head="cross", about=None):
        """a churchyard cross or a market cross on its steps"""
        M = Mesh(); q = math.pi / sides
        for k in range(steps): M.lathe([(.9 + .42 * (steps - k), .22 * k - .02), (.9 + .42 * (steps - k), .22 * (k + 1)), (.02, .22 * (k + 1))], sides, turn=q)
        y = .22 * steps; M.box(0, 0, .8, .8, y - .02, y + .7).lathe([(.24, y + .65), (.16, y + h - 1.2), (.3, y + h - 1.05), (.3, y + h - .85), (.1, y + h - .8)], 8)
        t = y + h - .82; M.box(0, 0, .2, .18, t, t + 1.3); M.box(0, 0, .86, .18, t + .62, t + .84)
        if head == "ring": M.rings([[(math.cos(u) * r, t + .73 + math.sin(u) * r, d) for r, d in ((.26, -.06), (.36, -.06), (.36, .06), (.26, .06))] for u in [T2 * k / 20 for k in range(20)]], loop=True)
        s.put(nm, M.part(at=[at(x, 0, z)]), about); s.look([nm], pattern="stone/ashlar fine", palette=stone or STONES["sand"]); R = 1.3 + .42 * steps; s.cut([(x + R * math.sin(T2 * k / 12), z + R * math.cos(T2 * k / 12)) for k in range(12)])
    # ---- its doors
    def doorways(s, fill, small="gothic", great="gothic-great", over=3.4, skip=("cloister arcade",), leaf=1.75, styles=None, most=7.5, also=(), carve=None):
        """doors hung in every doorway that leads from under the roof out into the open; the ones over `over` wide have the great leaves with a wicket; `fill`: the stone of the field over them; `also`: parts whose doors stand under a porch; `carve`
        {part: what its tympanum shows (tympana.js)}, "great" and "small" for the rest"""
        E = []; carve = carve or {}
        for d in s.d["doors"]:
            out = lambda q: s.off(d["x"] + d["dx"] * q, d["z"] + d["dz"] * q); a, b = max(out(q) for q in (1.2, 2.2, 3.2)), max(out(-d["t"] - q) for q in (1.0, 2.0))
            if (not (a > .4) != (b > .4) and d["part"] not in also) or not .8 < d["w"] < most or any(d["part"].startswith(k) for k in skip): continue
            if d["part"] in also and any(o is not d and o["part"] == d["part"] and abs((o["x"] - d["x"]) * d["dz"] - (o["z"] - d["z"]) * d["dx"]) < 1 and (o["x"] - d["x"]) * d["dx"] + (o["z"] - d["z"]) * d["dz"] > 1 for o in s.d["doors"]): continue      # (an inner arch behind the door)
            g = d["w"] > over; cut = next((v for k, v in carve.items() if k in d["part"]), carve.get("great" if g else "small")); h = min(d["h"], d["w"] * leaf) if d["crown"] - d["h"] > .1 else d["h"]; e = {"part": d["part"], "near": [[r4(d["x"] - d["dx"] * d["t"] / 2), r4(d["z"] - d["dz"] * d["t"] / 2)]], "style": (styles or {}).get(d["part"], great if g else small), **({"leafH": r4(h), "fill": fill, **({"carving": cut} if cut else {})} if d["crown"] > h + .1 else {})}; E.append(e)
        s.doors += E; return E
    def write_doors(s):
        if s.doors: write_json(f"assets/doors/{s.key}.json", {"name": f"{s.name}: doors", "building": s.key, "_about": "its doors (code/tools/archgen/grounds.py: every doorway that leads out of doors)", "doors": s.doors}); index_add(("Doors", f"doors/{s.key}"))


def _steps(a, b, d): n = max(1, int((b - a) / d)); return [a + (b - a) * (i + .5) / n for i in range(n)]
