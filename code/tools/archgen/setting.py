"""setting.py -- WHAT LIES ROUND A HOUSE OF TODAY, AND ITS DOORS (2027-01-01): paving and its bands, lawns with kerbs, beds, hedges, grown trees, pools with living water and jets, lamps, benches,
flags, glass doors in steel frames. Every function puts its parts into the building T and remembers their finish (`looks`) and the doors' look (`hang`): the finish functions of modern_forms.py,
skyline.py and masonry.py take both. Heights from the ground G unless given. (a library)"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at, index_add, write_json
from meshkit import Mesh
from monument import rails
from garden import flat as plate
from geom import clip
from osmplan import Site
from towers import G, cw
T2 = 2 * math.pi
STONES = {"pale": ["#cfcdc6", "#c1bfb8", "#dad8d2", "#a3a19a"], "grey": ["#a9abab", "#9a9c9c", "#b8baba", "#7e8080"], "dark": ["#6d7072", "#606365", "#7b7e80", "#4b4e50"], "sand": ["#d9c8a6", "#ccb994", "#e4d5b7", "#ad9a77"], "warm": ["#b9a58c", "#ab967d", "#c6b49c", "#8c7962"], "white": ["#ecebe6", "#e0dfda", "#f4f3ef", "#bdbcb7"]}
LEAF = {"box": ["#456b34", "#39592b", "#547d3f", "#2c4622"], "olive": ["#7d8560", "#6c744f", "#8e9670", "#565d3e"], "dry": ["#b0a468", "#9d9158", "#c0b57c", "#7f7545"], "red": ["#a8433f", "#8f3633", "#bd5a50", "#4b6a35"], "gold": ["#d8b13c", "#c49d2e", "#e5c55c", "#5c7a36"], "violet": ["#8568a8", "#725792", "#9a80ba", "#54703a"], "white": ["#e6e4dc", "#d5d4c8", "#f3f2ec", "#6b8a4b"]}


def leaves(k): return LEAF.get(k, k) if isinstance(k, str) else k                     # a name of LEAF or of a palette, or the colours themselves
def looks(T): return getattr(T, "looks", [])
def look(T, names, **rule): T.looks = looks(T) + [{"parts": list(names), **rule}]
def oval(a, b, n=40, x=0, z=0, turn=0.0, e=2.0):
    """a plan like an egg's (e 2) or nearer a rectangle (e 3...), turned"""
    p = lambda v: math.copysign(abs(v) ** (2 / e), v); c, s = math.cos(turn), math.sin(turn); Q = [(a * p(math.sin(T2 * i / n)), b * p(math.cos(T2 * i / n))) for i in range(n)]; return [(x + u * c + v * s, z - u * s + v * c) for u, v in Q]
def rect(x0, z0, x1, z1): return [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
def curve(P, k=8, closed=False):
    """a smooth way through the points P, k steps from one to the next"""
    n = len(P); g = lambda i: P[i % n] if closed else P[min(n - 1, max(0, i))]; R = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (g(i + j) for j in (-1, 0, 1, 2)); R += [tuple(.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(len(b))) for t in [j / k for j in range(k)]]
    return R if closed else R + [tuple(P[-1])]
def band(P, w0, w1=None, closed=False):
    """the two lines w0 to the left and w1 to the right of the way P, met at its bends"""
    w1 = w0 if w1 is None else w1; n = len(P); A, B = [], []
    for i in range(n):
        a, b = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(0, i - 1)], P[min(n - 1, i + 1)]); l = math.dist(a[:2], b[:2]) or 1; u = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); A.append((P[i][0] + u[0] * w0, P[i][1] + u[1] * w0)); B.append((P[i][0] - u[0] * w1, P[i][1] - u[1] * w1))
    return A, B
def along(P, step, off=0.0, ends=0.0):
    """points every `step` along the way P, `off` to its side: [(x, z, its heading)]"""
    R, s = [], ends
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b)
        while s < l: t = s / l; u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); R.append((a[0] + u[0] * s - u[1] * off, a[1] + u[1] * s + u[0] * off, math.atan2(u[0], u[1]))); s += step
        s -= l
    return R
def ribbon(ways, w, y0, y1, M=None, closed=False, top=None):
    """low walls, hedges, kerbs, bands of stone: w wide from y0 to y1 along every way (`top`: their width up there)"""
    M = M or Mesh(); t = w if top is None else top
    for P in ways: (a, b), (c, d) = band(P, w / 2, closed=closed), band(P, t / 2, closed=closed); M.rings([[(*p[:1], y, p[1]) for p, y in ((p0, y0), (p1, y0), (p2, y1), (p3, y1))] for p0, p1, p2, p3 in zip(a, b, d, c)], loop=closed)
    return M
def flat(P): return {"points": [[r4(x), r4(z)] for x, z in cw(P)[::-1]]}


# ---- THE GROUND
# ---- THE SITE: once `site` has laid the ground, whatever is set out below falls away where there is none
def site(T, Ps, stone="grey", about=None, pat="floors/flagstones"):
    """the monument's own ground, one or more convex plans that touch"""
    T.site_plans = [list(P) for P in Ps]; [paving(T, "ground" if not k else f"ground {k + 1}", P, stone, 0, G, pat, about if not k else None) for k, P in enumerate(Ps)]
def _pts(T, pts, d=1.0): L = getattr(T, "site_plans", None); return [p for p in pts if not L or any(within(P, p[0], p[1], d) for P in L)]
def _plans(T, Ps):
    """the plans cut to the site, slivers left out"""
    L = getattr(T, "site_plans", None); area = lambda P: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2; return [list(P) for P in Ps] if not L else [C for P in Ps for R in L for C in [list(P) if all(within(R, *p) for p in P) else cropped(list(P), R)] if len(C) > 2 and area(C) > 3]
def _ways(T, ways): L = getattr(T, "site_plans", None); return ways if not L else [q for w in ways for R in L for q in ([w] if all(within(R, *p) for p in w) else pieces(w, R))]
def paving(T, nm, P, stone="grey", y=G, h=.03, pat="floors/flagstones", about=None):
    T.A(nm, {"type": "prism", "plan": flat(P), "height": r4(h), "flatRoof": True, "railing": False, "walked": True, "at": [at(0, y, 0)]}, about=about); look(T, [nm], surface="floor", pattern=pat, palette=STONES.get(stone, stone))
def bands(T, nm, ways, w=.6, stone="dark", y=G, h=.05, closed=False, about=None):
    """lines of another stone let into the paving"""
    ways = ways if closed else _ways(T, ways)
    if not ways: return
    T.A(nm, ribbon(ways, w, y - .02, y + h, closed=closed).part(at=[at(0, 0, 0)], walked=True), about=about); look(T, [nm], surface="floor", pattern="stone/granite", palette=STONES.get(stone, stone), moss=False)
def lawn(T, nm, Ps, h=.12, y=G, kerb="pale", about=None, leaf="lawn", walked=True):
    """mown grass on each of the plans Ps, a kerb of stone round it"""
    Ps = _plans(T, Ps)
    if not Ps: return
    M = Mesh(); [plate(M, list(P), y - .02, y + h) for P in Ps]; T.A(nm, M.part(at=[at(0, 0, 0)], **({"walked": True} if walked else {"flatRoof": True})), about=about); look(T, [nm], pattern="materials/grass", palette=leaves(leaf))
    if kerb: T.A(f"{nm} kerbs", ribbon([list(P) for P in Ps], .3, y - .02, y + h + .05, closed=True).part(at=[at(0, 0, 0)])); look(T, [f"{nm} kerbs"], pattern="stone/granite", palette=STONES[kerb], moss=False)
def mound(T, nm, L, about=None, leaf=None):
    """grassed hills [(x, z, a, b, height, turn)...]"""
    M = Mesh(); [M.rings([[(u, G - .05 + h * (1 - k * k) ** 1.3 if k else G - .05 + h, v) for u, v in oval(a * max(k, .02), b * max(k, .02), 32, x, z, t)] for k in (1, .9, .75, .58, .4, .2, 0)]) for x, z, a, b, h, t in L]; T.A(nm, M.part(at=[at(0, 0, 0)], walked=True), about=about); look(T, [nm], pattern="materials/grass", palette=leaf or "lawn")
def bed(T, nm, Ps, leaf="box", h=.5, y=G, kerb="pale", about=None):
    """planted beds: a cushion of leaves or flowers within a kerb"""
    Ps = _plans(T, Ps)
    if not Ps: return
    M = Mesh(); [M.rings([[(x, v, z) for x, z in _in(P, d)] for v, d in ((y - .02, .1), (y + h * .7, .1), (y + h, .45))]) for P in Ps]; T.A(nm, M.part(at=[at(0, 0, 0)]), about=about); look(T, [nm], pattern="materials/grass", palette=leaves(leaf))
    if kerb: T.A(f"{nm} kerbs", ribbon([list(P) for P in Ps], .3, y - .02, y + .28, closed=True).part(at=[at(0, 0, 0)])); look(T, [f"{nm} kerbs"], pattern="stone/granite", palette=STONES[kerb], moss=False)
def _in(P, d):
    """the outline P drawn in by d, or out by -d"""
    a, b = sorted(band(cw(P), d, closed=True), key=lambda L: abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(L, L[1:] + L[:1])))); return a if d > 0 else b
def hedges(T, nm, ways, w=.8, h=1.0, leaf="box", y=G, closed=False, about=None): T.A(nm, ribbon(ways, w, y - .02, y + h, closed=closed, top=w * .86).part(at=[at(0, 0, 0)]), about=about); look(T, [nm], pattern="materials/grass", palette=leaves(leaf))
def walls(T, nm, ways, w=.35, h=1.05, stone="pale", y=G, closed=False, about=None):
    """parapets and low walls along ways"""
    T.A(nm, ribbon(ways, w, y - .02, y + h, closed=closed).part(at=[at(0, 0, 0)]), about=about); look(T, [nm], pattern="stone/granite", palette=STONES[stone] if isinstance(stone, str) else stone, moss=False)
def trees(T, nm, species, h, pts, pits=None, about=None, y=G):
    """grown trees of a species at [(x, z)...]; `pits`: the iron grate of a tree in paving, so wide"""
    pts = _pts(T, pts)
    if not pts: return
    T.A(nm, {"type": "marker", "role": "plant", "at": [at(x, y(x, z) if callable(y) else y, z, (k * 2.4) % T2) for k, (x, z) in enumerate(pts)], "data": {"kind": "tree", "species": species, "height": h, "seed": [1 + k % 7 for k in range(len(pts))] if len(pts) > 1 else 3}}, about=about)
    if pits: T.A(f"{nm} grates", {"type": "box", "width": pits, "length": pits, "height": .05, "at": [at(x, y, z) for x, z in pts]}); look(T, [f"{nm} grates"], pattern="materials/metal", palette=["#55585a", "#484b4d", "#636668", "#35383a"])
def bushes(T, nm, pts, h=1.2, about=None, y=G):
    pts = _pts(T, pts)
    if pts: T.A(nm, {"type": "marker", "role": "plant", "at": [at(x, y(x, z) if callable(y) else y, z, (k * 2.4) % T2) for k, (x, z) in enumerate(pts)], "data": {"kind": "bush", "height": h}}, about=about)
def within(P, x, z, d=0.0):
    """is (x, z) inside the plan P, and `d` from its edge?"""
    hit = False
    for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
        if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0: hit = not hit
        if d: l = (x1 - x0) ** 2 + (z1 - z0) ** 2 or 1; t = max(0, min(1, ((x - x0) * (x1 - x0) + (z - z0) * (z1 - z0)) / l))
        if d and math.hypot(x - x0 - t * (x1 - x0), z - z0 - t * (z1 - z0)) < d: return False
    return hit
def grove(Ps, gap, d=2.5, off=(), loose=.3, seed=1, turn=0.0):
    """points `gap` apart over the plans Ps, `d` from their edges and out of the plans `off`; `loose`: how far from the grid (0: a bosket)"""
    R, r = [], random.Random(seed); c, s = math.cos(turn), math.sin(turn)
    for P in Ps:
        X, Z = [x * c - z * s for x, z in P], [x * s + z * c for x, z in P]
        for i in range(math.ceil((max(X) - min(X)) / gap)):
            for j in range(math.ceil((max(Z) - min(Z)) / gap)):
                u, v = min(X) + gap * (i + .5 + r.uniform(-loose, loose)), min(Z) + gap * (j + .5 + r.uniform(-loose, loose)); x, z = u * c + v * s, v * c - u * s
                if within(P, x, z, d) and not any(within(Q_, x, z) for Q_ in off): R.append((r4(x), r4(z)))
    return R
def tiers(T, nm, x, z, yaw, r0, rows, span=math.pi, rise=.42, deep=1.0, y=G, stone="white", aisles=3, about=None):
    """rows of seats of stone round (x, z), opening toward yaw + pi, each `rise` over the last, with steps between"""
    M = Mesh(); n = max(8, round(span * (r0 + rows) / 2)); q = lambda r, t, v: (x + r * math.sin(t), v, z + r * math.cos(t)); A_ = [yaw - span / 2 + span * i / n for i in range(n + 1)]
    for k in range(rows): M.rings([[q(r0 + deep * k, t, y - .02), q(r0 + deep * (rows), t, y - .02), q(r0 + deep * rows, t, y + rise * (k + 1)), q(r0 + deep * k, t, y + rise * (k + 1))] for t in A_])
    for i in range(aisles):
        t = yaw - span / 2 + span * (i + .5) / aisles; c, s = math.sin(t), math.cos(t)
        for k in range(rows): r = r0 + deep * k; M.rings([[(x + (r + a) * c + b * s, v, z + (r + a) * s - b * c) for a, b in ((-.42, -.7), (.05, -.7), (.05, .7), (-.42, .7))] for v in (y + rise * k - .01, y + rise * (k + .5))])
    T.A(nm, M.part(at=[at(0, 0, 0)], walked=True), about=about); look(T, [nm], pattern="stone/granite", palette=STONES[stone], moss=False)
def bank(T, nm, inner, outer, y0, y1, leaf=None, about=None):
    """a slope of grass from the plan `inner` at y1 down to `outer` (as many points) at y0"""
    L = lambda P, y: [(a, y, b) for a, b in P]; T.A(nm, Mesh().rings([L(outer, y0 - .02), L(outer, y0), L(inner, y1), L(inner, y0 - .02)], loop=True).part(at=[at(0, 0, 0)], walked=True), about=about); look(T, [nm], pattern="materials/grass", palette=leaf or "lawn")
# ---- WATER
def pool(T, nm, P, rim=.45, w=.4, stone="grey", y=0.0, deep=.1, about=None):
    """a pool of any outline: its coping, its bed, living water `deep` under the rim's head"""
    C = cw(P); T.A(f"{nm} rim", ribbon([C], w, y, y + rim, closed=True).part(at=[at(0, 0, 0)]), about=about); T.A(nm, {"type": "prism", "plan": flat(P), "height": r4(rim - deep), "flatRoof": True, "railing": False, "at": [at(0, y, 0)]})
    T.A(f"{nm} water", {"type": "marker", "role": "flow", "at": [at(0, y + rim - deep + .012, 0)], "data": {"kind": "basin", "pts": [r4(c) for p in _in(P, w * .4) for c in p]}}); look(T, [f"{nm} rim"], pattern="stone/granite", palette=STONES[stone], moss=False); look(T, [nm], color="#4f7f86", accent="#41707a", pat="plain")
def jets(T, nm, pts, h=3.0, r=.06, n=5, spread=None, y=.4, about=None): T.A(nm, {"type": "marker", "role": "flow", "at": [at(x, y, z) for x, z in pts], "data": {"kind": "spray", "h": h, "r": r, "n": n, "spread": r4(spread or h * .1)}}, about=about)
def jetring(T, nm, x, z, R, count, h=2.5, out=1.5, y=.4, wide=.06, rz=None, about=None): T.A(nm, {"type": "marker", "role": "flow", "at": [at(x, y, z)], "data": {"kind": "ring", "r": R, **({"rz": rz} if rz else {}), "count": count, "h": h, "out": out, "wide": wide, "n": 3, "spread": .15}}, about=about)
def jetrow(T, nm, rows, count, gap, h=2.0, out=0.0, y=.4, wide=.06, about=None): T.A(nm, {"type": "marker", "role": "flow", "at": [at(x, y, z, a) for x, z, a in rows], "data": {"kind": "row", "count": count, "gap": gap, "h": h, "out": out, "wide": wide, "n": 3, "spread": .12}}, about=about)
def fall(T, nm, places, w, h, out=.6, about=None): T.A(nm, {"type": "marker", "role": "flow", "at": [at(*p) for p in places], "data": {"kind": "fall", "w": w, "h": h, "out": out}}, about=about)
# ---- WHAT STANDS ABOUT
def item(T, nm, path, pts, y=G): T.A(nm, {"type": "item", "item": f"items/{path}", "at": [at(p[0], y, p[1], p[2] if len(p) > 2 else 0) for p in pts]})
def lamps(T, pts, nm="lamps", h=5.0, y=G, about=None):
    """slim lamps with a flat head, lit at night"""
    pts = _pts(T, pts, .5)
    if not pts: return
    M = Mesh(); [M.box(x, z, .34, .34, y, y + .08).box(x, z, .11, .11, y + .06, y + h).box(x, z, .62, .62, y + h - .02, y + h + .1) for x, z, *_ in pts]; T.A(nm, M.part(at=[at(0, 0, 0)]), about=about); T.A(f"{nm} light", {"type": "marker", "role": "lamp", "at": [at(x, y + h - .2, z) for x, z, *_ in pts]}); look(T, [nm], color="#50555a", accent="#43484c", pat="plain", moss=False)
def benches(T, pts, nm="stone benches", L=2.6, y=G, stone="white"):
    """long blocks of stone to sit on [(x, z, yaw)]"""
    pts = _pts(T, pts)
    if not pts: return
    T.A(nm, {"type": "box", "width": L, "length": .55, "height": .45, "at": [at(x, y - .01, z, a) for x, z, a in pts]}); look(T, [nm], pattern="stone/granite", palette=STONES[stone], moss=False)
def flags(T, nm, pts, h=12.0, cloth=("#b8bcc0",), y=G, about=None):
    """poles, a cloth on each, of the colours from its head down"""
    k = len(cloth); T.A(nm, {"type": "column", "radius": .09, "height": h, "sides": 10, "taper": .55, "at": [at(x, y - .01, z) for x, z in pts]}, about=about); look(T, [nm], color="#dfe2e3", accent="#c9cdcf", pat="plain", moss=False); H = h * .17
    for i, c in enumerate(cloth): M = Mesh(); [M.rings([[(x + .06 + H * 1.5 * s, yy, z + .22 * math.sin(5 * s + .6) * s + d) for yy, d in ((y + h - .15 - H * (i + 1) / k, -.02), (y + h - .15 - H * (i + 1) / k, .02), (y + h - .15 - H * i / k, .02), (y + h - .15 - H * i / k, -.02))] for s in (0, .25, .5, .75, 1)]) for x, z in pts]; T.A(f"{nm} cloth {i + 1}", M.part(at=[at(0, 0, 0)], cantilever=4)); look(T, [f"{nm} cloth {i + 1}"], color=c, accent=c, pat="plain", moss=False)
# ---- THE LAND AS IT IS MAPPED
def plan(key, la, lo, x=0.0, z=0.0, yaw=0.0):
    """the survey of a place, its 0 lying x east and z south of (la, lo), then turned by yaw"""
    return Site(key, origin=(la - z / 110540, lo + x / (111320 * math.cos(math.radians(la)))), yaw=yaw)
def outline(S, x, z, **tags):
    """the outline (by default a building's) whose middle lies nearest to (x, z)"""
    return [tuple(p) for p in min((f for f in S.find(**(tags or {"building": None})) if f.closed and f.area > 30), key=lambda f: math.dist(f.centre, (x, z))).outer]
def reach(P, x, z, n=96, smooth=1):
    """how far the outline P lies from (x, z) in every direction: R(t) for a surface round that place, x = R sin t, z = R cos t"""
    A = []
    for i in range(n):
        u, v = math.sin(T2 * i / n), math.cos(T2 * i / n); far = [0]
        for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
            d = u * (z1 - z0) - v * (x1 - x0)
            if abs(d) > 1e-9:
                r, s = ((x0 - x) * (z1 - z0) - (z0 - z) * (x1 - x0)) / d, ((x0 - x) * v - (z0 - z) * u) / d
                if r > 0 and -1e-6 <= s <= 1 + 1e-6: far.append(r)
        A.append(max(far))
    for _ in range(smooth): A = [(A[i - 1] + 2 * A[i] + A[(i + 1) % n]) / 4 for i in range(n)]
    def R(t): q = t / T2 % 1 * n; i = int(q); return A[i % n] + (A[(i + 1) % n] - A[i % n]) * (q - i)
    return R
def cropped(P, region):
    """the part of an outline in the convex `region`"""
    C = cw(region)
    for (x0, z0), (x1, z1) in zip(C, C[1:] + C[:1]): P = clip([tuple(p) for p in P], lambda p: (z1 - z0) * (p[0] - x0) - (x1 - x0) * (p[1] - z0)) if len(P) > 2 else []
    return P
def pieces(L, region, off=(), d=0.0):
    """a way cut to the region (`d` from its edge), and out of the plans `off`"""
    R, c = [], []
    for a, b in zip(L, L[1:]):
        n = max(1, math.ceil(math.dist(a, b) / 2))
        for i in range(n + (b is L[-1])):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            if within(region, *p, d) and not any(within(o, *p) for o in off): c.append(p)
            elif c: R.append(c); c = []
    return [thin(c) for c in R + [c] if len(c) > 2]
def thin(L, d=.12):
    """a way without the points that lie on the straight between their neighbours"""
    if len(L) < 3: return L
    (x0, z0), (x1, z1) = L[0], L[-1]; l = math.hypot(x1 - x0, z1 - z0); D = [abs((x1 - x0) * (p[1] - z0) - (z1 - z0) * (p[0] - x0)) / l if l > 1e-6 else math.dist(p, L[0]) for p in L]; k = max(range(len(L)), key=D.__getitem__); return [L[0], L[-1]] if D[k] < d else thin(L[:k + 1], d)[:-1] + thin(L[k:], d)
GREEN = (("landuse", ("grass", "forest", "flowerbed", "village_green", "meadow", "recreation_ground")), ("leisure", ("garden", "pitch")), ("natural", ("wood", "scrub", "shrubbery", "grassland", "heath"))); PARK = (("leisure", ("park",)),)
WAYS = {"footway": 2.6, "path": 2.0, "cycleway": 2.4, "pedestrian": 5.0, "steps": 3.0, "service": 4.5, "residential": 7.0, "unclassified": 7.0, "tertiary": 9.0, "secondary": 11.0, "primary": 12.0}
def _treads(T, nm, ways, W, y, f):
    """broad steps cut into a slope: every tread level, one riser of .16 or so to the next"""
    M = Mesh()
    for L, w in zip(ways, W):
        L = L if f(*L[0][:2]) < f(*L[-1][:2]) else L[::-1]; k0 = 0
        for k in range(1, len(L)):
            if k < len(L) - 1 and f(*L[k][:2]) - f(*L[k0][:2]) < .15: continue
            P = [L[i][:2] for i in range(k0, k + 1)]; h = f(*P[-1]); ribbon([P], w, y + f(*P[0]) - .6, y + h, M); k0 = k
    T.A(nm, M.part(at=[at(0, 0, 0)], walked=True, cantilever=99))             # (flights far apart in one mesh: none of them overhangs)
def mapped(T, S, region, off=(), skip=(), stone="pale", lawns="pale", park=False, water=True, woods=("linden", 11, 9), sparse=("linden", 9, 16), roads=False, rim=.3, about="", y=G, pre="", tilt=None):
    """everything OpenStreetMap has round a house within the convex `region`: lawns, gardens and woods with their trees, hedges, pools, ways and roads. `off`: plans that stay free (the house), `skip`: features left to the caller (by id), `y`: the level it lies on, `pre`: before its parts' names, `tilt`: how much higher the ground is at (x, z), a plane: pools lie level on it, steps are cut into it. Returns {"green": [(plan, kind)], "water": [...], "ways": [...]}"""
    f_ = tilt or (lambda x, z: 0.0)
    def lay_(nm, M, **kw): M.V = [(a, b + f_(a, c), c) for a, b, c in M.V] if tilt else M.V; T.A(pre + nm, M.part(at=[at(0, 0, 0)], **kw.pop("part", {})), **kw)
    F = [f for f in S.features if f.rings and f.id not in skip and len(f.outer) > 1]; mid = lambda P: next(((x, z) for a, b, c in zip(P, P[1:] + P[:1], P[2:] + P[:2]) for x, z in [((a[0] + b[0] + c[0]) / 3, (a[1] + b[1] + c[1]) / 3)] if within(P, x, z)), P[0]); has = lambda f, K: next((v for k, V in K for v in V if f.tags.get(k) == v), None); GR, WA, LN = [], [], {}
    for f in F:
        if not f.closed or len(f.outer) < 3: continue
        k = has(f, GREEN + (PARK if park else ())); w = water and (f.tags.get("natural") == "water" or f.tags.get("amenity") == "fountain" or f.tags.get("leisure") == "swimming_pool")
        if not k and not w: continue
        for ring in f.rings[:1]:
            P = cropped(ring, region); P = thin(P + P[:1], .15)[:-1] if len(P) > 2 else P; A = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1]))) / 2 if len(P) > 2 else 0
            if A > 14 and not any(within(o, *mid(P)) for o in off): (WA if w else GR).append((P, k or "water", A))
    GR.sort(key=lambda g: -g[2]); M, W = Mesh(), Mesh(); lay = []
    for P, k, A in GR: d = sum(1 for Q_, *_ in lay if within(Q_, *mid(P))); lay.append((P, k, A)); plate(W if k in ("forest", "wood", "scrub", "shrubbery", "garden", "heath") else M, P, y - .02, y + .1 + .05 * d)
    for nm, m, pal in (("lawns", M, "lawn"), ("gardens", W, LEAF["box"])):
        if m.V: lay_(nm, m, part={"walked": True}, about=(about or "the lawns as they are mapped") if nm == "lawns" else None); look(T, [pre + nm], pattern="materials/grass", palette=pal)
    if lay and lawns: lay_("lawn kerbs", ribbon([P for P, _, A in lay if A > 40], .26, y - .02, y + .16, closed=True)); look(T, [pre + "lawn kerbs"], pattern="stone/granite", palette=STONES[lawns], moss=False)
    for f in F:
        k = f.tags.get("highway")
        if k in WAYS and (roads or k in ("footway", "path", "pedestrian", "steps", "cycleway")) and not f.tags.get("area") and not f.tags.get("tunnel"): LN.setdefault("roads" if WAYS[k] >= 4.5 and k != "pedestrian" else "steps" if k == "steps" else "ways", []).extend((L, WAYS[k]) for L in pieces(f.outer + (f.outer[:1] if f.closed else []), region, [*off, *(P for P, *_ in WA)], WAYS[k] / 2 + .1))
    for nm, h, pal, pat in (("roads", .18, "dark", "stone/granite"), ("ways", .24, stone, "floors/flagstones"), ("steps", .27, "grey", "stone/granite")):
        if LN.get(nm): M = Mesh(); cut = [[q for q in along(L, 1.0) + [(*L[-1], 0)]] for L, _ in LN[nm]] if tilt and nm == "steps" else []; lay_(nm, M if cut else [ribbon([L], w, y - .02, y + h, M) for L, w in LN[nm]] and M, part={"walked": True}) if not cut else _treads(T, pre + nm, cut, [w for _, w in LN[nm]], y + h, f_); look(T, [pre + nm], surface="floor", pattern=pat, palette=STONES[pal], moss=False)
    for i, (P, _, A) in enumerate(sorted(WA, key=lambda w: -w[2])): lo, hi = min(f_(*p) for p in P), max(f_(*p) for p in P); pool(T, f"{pre}pool {i + 1}", P, rim + hi - lo, .4, "pale", y + lo)
    H = [L for f in F if f.tags.get("barrier") == "hedge" for L in pieces(f.outer, region, off)]; R = [p for f in F if f.tags.get("natural") == "tree_row" for L in pieces(f.outer, region, off) for p in along(L, 8)]
    if H: lay_("hedges", ribbon(H, .9, y - .02, y + 1.1, top=.78)); look(T, [pre + "hedges"], pattern="materials/grass", palette=LEAF["box"])
    block = [*off, *(P for P, *_ in WA)]; free = lambda p: not any(min(math.dist(p, q[:2]) for q in along(L, 2) or [L[0]]) < w / 2 + .8 for V in LN.values() for L, w in V); wood = lambda k: k in ("forest", "wood", "shrubbery", "garden", "scrub")
    for nm, (sp, h, gap), sel in (("wood trees", woods, [P for P, k, A in lay if wood(k)]), ("lawn trees", sparse, [P for P, k, A in lay if not wood(k) and k != "pitch" and A > 60])):
        pts = list(dict.fromkeys(p for p in grove(sel, gap, 1.5, block, .3, 5) if free(p))) if gap else []
        if pts: trees(T, pre + nm, sp, h, pts, y=(lambda x, z: y + f_(x, z)) if tilt else y)
    if R: trees(T, pre + "row trees", sparse[0], sparse[1], [p[:2] for p in R], y=(lambda x, z: y + f_(x, z)) if tilt else y)
    return {"green": lay, "water": WA, "ways": LN}
# ---- A COURT UNDER THE SQUARE
def sunken(T, outer, x, z, a, b, deep, stair=(0, 1), w=8.0, about=None, court="A COURT UNDER THE SQUARE", stone="grey"):
    """the ground on the plan `outer` (any number of points, round the middle) with a court let into it round (x, z), a by b, `deep` down: its walls, its floor, a broad stair in at the side `stair`, a rail. Returns what its `site` must dig away"""
    n = len(outer); th = lambda p: math.atan2(p[0] - x, p[1] - z); hole = [(x + a * f(math.sin(q)), z + b * f(math.cos(q))) for f in [lambda v: math.copysign(abs(v) ** .25, v)] for q in map(th, outer)]; L = lambda P, y: [(u, y, v) for u, v in P]
    T.A("ground", Mesh().rings([L(outer, 0), L(outer, G), L(hole, G), L(hole, 0)], loop=True).part(at=[at(0, 0, 0)], walked=True), about=about); out = [(x + (u - x) * (1 + .5 / a), z + (v - z) * (1 + .5 / b)) for u, v in hole]
    T.A("court walls", Mesh().rings([L(out, -deep - .3), L(out, 0), L(hole, 0), L(hole, -deep - .3)], loop=True).part(at=[at(0, 0, 0)]), about=court); T.A("court floor", {"type": "prism", "plan": flat(out), "height": .3, "railing": False, "flatRoof": True, "walked": True, "at": [at(0, -deep - .3, 0)]})
    R = deep + G; k = math.ceil(R / .16); dx, dz = stair; e = (a if dx else b) - .02; ex, ez = x + dx * e, z + dz * e; S = Mesh(); q = lambda u, v, y: (ex - dx * v + dz * u, y, ez - dz * v + dx * u)
    for i in range(k): d = .32 * (k - i); S.rings([[q(u, v, y) for u, v in ((-w / 2, -.0), (w / 2, -.0), (w / 2, d), (-w / 2, d))] for y in (-deep + R * i / k - .01, -deep + R * (i + 1) / k)])
    T.A("court stair", S.part(at=[at(0, 0, 0)], walked=True)); B = []; H = hole + hole[:1]
    for p0, p1 in zip(H, H[1:]):
        m = ((p0[0] + p1[0]) / 2 - ex, (p0[1] + p1[1]) / 2 - ez); u, v = abs(m[0] * dz + m[1] * dx), abs(m[0] * dx + m[1] * dz)
        if u < w / 2 and v < .6: continue
        o = [(x + (c - x) * (1 + .25 / a), z + (d - z) * (1 + .25 / b)) for c, d in (p0, p1)]; B += [[o[0][0], G + h, o[0][1], o[1][0], G + h, o[1][1]] for h in (.2, .45, .7, .95, 1.15)] + [[o[0][0], G - .02, o[0][1], o[0][0], G + 1.15, o[0][1]]]
    T.A("court rail", rails(B, .03)); look(T, ["court rail"], color="#8d9498", accent="#7b8286", pat="plain", moss=False); look(T, ["court walls", "court stair"], pattern="stone/granite", palette=STONES[stone], moss=False); look(T, ["ground", "court floor"], surface="floor", pattern="floors/flagstones", palette=STONES[stone])
    return {"origin": True, "dig": [[r4(x - a - .5), r4(z - b - .5), r4(x + a + .5), r4(z + b + .5)]]}
# ---- DOORS
def porch(T, nm, x, z, yaw, w=9.0, h=3.6, d=4.0, n=4, y=G, color=("#d9dcdd", "#c6cacc"), sign=None, about=None, shut=False):
    """the way in through a skin: a passage w wide and h high, d deep behind its front at (x, z), side walls and a roof of white metal, a row of n glass doors, glass over them; within it is open"""
    c, s = math.cos(yaw), math.sin(yaw); p = lambda u, v: (x + u * c + v * s, z - u * s + v * c); M, GL, B = Mesh(), Mesh(), []; W = w / 2; bx = lambda M, u0, u1, v0, v1, y0, y1: M.rings([[(*p(u, v)[:1], yy, p(u, v)[1]) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))] for yy in (y0, y1)])
    [bx(M, sg * W - .15, sg * W + .15, -d, .5, y - .01, y + h) for sg in (-1, 1)]; bx(M, -W - .15, W + .15, -d, 1.4, y + h - .01, y + h + .35); b = w / n; dw = min(2.0, b - .5); dh = min(2.6, h - .6); bx(GL, -W + .1, W - .1, -.06, .0, y + dh + .15, y + h)
    for i in range(n):
        m = -W + b * (i + .5)
        for u0, u1 in ((m - b / 2 + .04, m - dw / 2 - .1), (m + dw / 2 + .1, m + b / 2 - .04)): bx(GL, u0, u1, -.06, 0, y, y + dh + .2)
        if i: q = p(m - b / 2, -.03); B.append([q[0], y - .01, q[1], q[0], y + h, q[1]])
    T.A(nm, M.part(at=[at(0, 0, 0)], flatRoof=True), about=about); T.A(f"{nm} glass", GL.part(at=[at(0, 0, 0)])); look(T, [nm], color=color[0], accent=color[1], pat="plain", moss=False); look(T, [f"{nm} glass"], color="#a9c3cd", accent="#90aeba", pat="plaster", opacity=.35, moss=False)
    if B: T.A(f"{nm} posts", rails(B, .05)); look(T, [f"{nm} posts"], color="#7c8488", accent="#6b7377", pat="plain", moss=False)
    doors(T, [(*p(-W + b * (i + .5), -.03)[:1], y, p(0, 0)[1] - (-W + b * (i + .5)) * s, yaw) for i in range(n)], dw, dh, f"{nm} doors", shut=shut)
def doors(T, places, w=1.9, h=2.6, nm="glass doors", lead=.14, style="shopfront", leaves=2, about=None, shut=False):
    """doors of glass hung at [(x, y, z, yaw)] (their faces' way), each in a frame of steel; shut: nothing behind them, so no one goes in"""
    B = []
    for x, y, z, a in places:
        c, s = math.cos(a), math.sin(a); p = lambda u, v: (x + u * c, y + v, z - u * s); B += [[*p(-w / 2 - .07, -.02), *p(-w / 2 - .07, h + .14)], [*p(w / 2 + .07, -.02), *p(w / 2 + .07, h + .14)], [*p(-w / 2 - .14, h + .07), *p(w / 2 + .14, h + .07)]]
    T.A(f"{nm} frames", rails(B, lead / 2), about=about); look(T, [f"{nm} frames"], color="#7c8488", accent="#6b7377", pat="plain", moss=False); T.A(nm, {"type": "marker", "role": "shut" if shut else "door", "at": [at(*p) for p in places], "data": {"w": w, "h": h}}); hang(T, {"markers": True, "near": [[r4(p[0]), r4(p[2])] for p in places], "style": style, "leaves": leaves})
def hang(T, entry): T.doors = getattr(T, "doors", []) + [entry]
def hung(T):
    """the doors' file of a building that has any"""
    if getattr(T, "doors", None): write_json(f"assets/doors/{T.key}.json", {"name": f"{T.name}: doors", "building": T.key, "_about": "its doors (code/tools/archgen/setting.py)", "doors": T.doors}); index_add(("Doors", f"doors/{T.key}"))


if __name__ == "__main__":                                                                                         # the patterns these buildings share
    from paintkit import add_patterns
    R = lambda w, h, f, **k: {"shape": "rect", "w": w, "h": h, "fill": f, **k}
    add_patterns("materials", {
        "smooth cladding": {"size": [6.0, 6.0], "palette": ["#efefec", "#dededa", "#fafaf8", "#c9cac8"], "ground": 0, "_about": "smooth panels of glass-fibre concrete, resin or lacquered aluminium: a faint cloud of tone and a trace of weather, no joints (they are built: freeform.py seams) (slots: the skin, its shade, its sheen, the weather)", "layers": [
            {"field": "cloud", "colors": [1, 2], "freq": .5, "amount": .7, "alpha": .45}, {"field": "cloud", "colors": [0, 3], "freq": 2.2, "amount": .25, "alpha": .3}]},
        "metal standing seam": {"size": [2.4, 2.4], "palette": ["#b9bec1", "#aab0b3", "#cdd2d4", "#7f8689"], "ground": 0, "_about": "sheets of metal .6 m wide, a raised seam between (slots: the sheet, its cloud, the seam's lit side, its shade)", "layers": [{"field": "cloud", "colors": [0, 1], "freq": 1.2, "amount": .5}, R(.05, 2.4, 2, grid={"n": [4, 1]}), R(.02, 2.4, 3, at=[.035, 0], grid={"n": [4, 1]})]},
        "glass wall": {"size": [3.0, 4.0], "palette": ["#6f8e9b", "#a9c4ce", "#4b6570", "#c3cbce"], "ground": 0, "_about": "a wall of clear glass in slim metal: panes 1.5 by 2 m, the sky clouded across them (slots: the glass, the sky in it, its depth, the metal)", "layers": [{"field": "cloud", "colors": [0, 1], "freq": .4, "amount": .9}, {"field": "cloud", "colors": [0, 2], "freq": .9, "amount": .6, "alpha": .4}, R(.06, 4.0, 3, grid={"n": [2, 1]}), R(3.0, .05, 3, grid={"n": [1, 2]})]}})
