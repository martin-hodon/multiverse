"""garden.py -- THE GROUNDS OF A GREAT HOUSE (2027-01-01), a part of great.py's Great: parterres in box and flowers, pools whose water runs, hedges, avenues, bosquets,
orange trees in tubs, vases, carved statues on their pedestals, railings with gates, walls, lamps. Every piece of one stuff goes into one mesh (`garden <stuff>`), made when the house is done.

    K.parterre((-40, -8, 20, 60), kind="broderie", cut=(0, 40, 9)); K.pool(ngon((0, 40), 7, 32), jets=[(0, 40, 8)]); K.allee((-50, 10), (-50, 90), 8)

A bed is (x0, x1, z0, z1) or an outline; y the ground it lies on."""
import math, random
from castlekit import PI, Q, ngon
from curtain import offset
from geom import area2
from kit import r4
from meshkit import Mesh
from statuary import statue as carved

LEAVES = lambda *c: {"pattern": "materials/leaves", "palette": list(c), "moss": False}
BED = lambda *c: {"pattern": "materials/flower bed", "palette": ["#4d6a36", "#35502a", "#6b8a48", *c], "moss": False}
GRAVEL = lambda *c: {"pattern": "stone/gravel", "palette": list(c), "moss": False}
PAINT = {"lawn": {"pattern": "materials/grass", "palette": "lawn"}, "box": LEAVES("#3a5a2c", "#2f4b24", "#486a36", "#25391b"), "tree": LEAVES("#4a6f34", "#3c5f2a", "#5c8340", "#2e4a20"), "lime": LEAVES("#5d8340", "#4c7034", "#71984e", "#3b5a28"), "yew": LEAVES("#2c4727", "#24391f", "#375530", "#1b2c18"),
         "red flowers": BED("#b5414e", "#cf6a5a", "#9c2f48"), "red blooms": LEAVES("#b5414e", "#9c2f48", "#cf6a5a", "#9c2f48"), "yellow flowers": BED("#dcb345", "#e6cd74", "#c98f34"), "yellow blooms": LEAVES("#dcb345", "#c98f34", "#e6cd74", "#c98f34"), "blue flowers": BED("#6d62a8", "#8e86c4", "#54488c"), "blue blooms": LEAVES("#6d62a8", "#54488c", "#8e86c4", "#54488c"), "white flowers": BED("#e8e2d2", "#f4f0e6", "#cfc7ae"), "white blooms": LEAVES("#e8e2d2", "#cfc7ae", "#f4f0e6", "#cfc7ae"),
         "flower leaves": LEAVES("#567a3c", "#456532", "#6f9450", "#34502a"), "sand": GRAVEL("#a8977a", "#94846a", "#b9a98c", "#776a55"), "red sand": GRAVEL("#b3705a", "#a5634e", "#c08069", "#945542"), "dark sand": GRAVEL("#6b6660", "#5f5a55", "#79746d", "#524e49"), "rim": {"pattern": "stone/marble", "palette": "carrara"},
         "pool bed": ("#3d5f66", "#33525a"), "rail": ("#2b2f33", "#1f2225"), "gold": {"pattern": "roofs/gold leaf", "palette": "gold"}, "tub": ("#5f7f6a", "#4c6857"), "garden stone": {"pattern": "stone/ashlar fine", "palette": "limestone"}, "fruit": ("#e08a2a", "#c97620"), "lamp glass": ("#f3ead0", "#e2d6b4"), "cabbage": LEAVES("#6f9a94", "#56807c", "#8ab3a8", "#456a68"), "red cabbage": LEAVES("#6c4a72", "#533a5c", "#856090", "#465a4a"), "lettuce": LEAVES("#a4c04e", "#8aa83e", "#bcd268", "#6f8c34"), "beet": LEAVES("#7c2f3a", "#5f2430", "#96404a", "#3f5a30"), "leek": LEAVES("#7f9a7a", "#67836a", "#9ab392", "#54705a"), "carrot": LEAVES("#5f9440", "#4c7a34", "#78ac54", "#3c6428"), "pumpkin": LEAVES("#d98a34", "#5c7a38", "#e8a448", "#48642c"), "earth": {"pattern": "stone/sand", "palette": ["#6f5640", "#634c38", "#7d6350", "#543f2e"]}}
STONES = {"statue": "marble", "bronze": "bronze", "gilt": "gold", "trim": "limestone", "stone": "limestone"}
MOST = 50                                                                          # (statuary.LIMIT)


def box(b): return [(b[0], b[3]), (b[1], b[3]), (b[1], b[2]), (b[0], b[2])] if len(b) == 4 and not hasattr(b[0], "__len__") else list(b)
def oval(c, a, b, n=40, p=1.0): return [(c[0] + a * math.copysign(abs(math.sin(t)) ** p, math.sin(t)), c[1] + b * math.copysign(abs(math.cos(t)) ** p, math.cos(t))) for t in [2 * PI * (k + .5) / n for k in range(n)]]
def heart(c, r, way=0.0, n=20):
    """a heart about c, its point along `way`"""
    k, q = math.cos(way), math.sin(way); out = []
    for i in range(n): t = 2 * PI * (i + .5) / n; u, v = r * math.sin(t) ** 3, -r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16; out.append((c[0] + u * k + v * q, c[1] - u * q + v * k))
    return out
def quatrefoil(c, a, b, n=10):
    """a baroque basin: a rectangle (half sizes a, b) with a half round on every side"""
    r = min(a, b) * .62; out = []
    for dx, dz in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        m = (c[0] + dx * a, c[1] + dz * b); t0 = math.atan2(dx, dz); out += [(m[0] + r * math.sin(t0 + PI * (k / n - .5)), m[1] + r * math.cos(t0 + PI * (k / n - .5))) for k in range(n + 1)]
        s = t0 + PI / 4; out.append((c[0] + a * (1 if math.sin(s) > 0 else -1), c[1] + b * (1 if math.cos(s) > 0 else -1)))
    return out


def cut_out(P, c, r):
    """an outline with a round bite (middle c, radius r) out of it"""
    S = []
    for a, b in zip(P, P[1:] + P[:1]): n = max(1, round(math.dist(a, b) / .8)); S += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    far = [math.dist(p, c) > r for p in S]
    if all(far): return P
    i0 = next(i for i in range(len(S)) if far[i] and not far[i - 1]); S = S[i0:] + S[:i0]; far = far[i0:] + far[:i0]; keep = [p for p, f in zip(S, far) if f]; a, b = keep[-1], keep[0]
    t0, t1 = math.atan2(a[0] - c[0], a[1] - c[1]), math.atan2(b[0] - c[0], b[1] - c[1]); d = (t1 - t0 + PI) % (2 * PI) - PI; n = max(2, round(abs(d) * r / 1.0)); arc = [(c[0] + r * math.sin(t0 + d * k / n), c[1] + r * math.cos(t0 + d * k / n)) for k in range(n + 1)]
    L = keep + arc; out = []
    for i, p in enumerate(L):                                                      # (straight runs back to their ends)
        u, v = L[i - 1], L[(i + 1) % len(L)]
        if abs((p[0] - u[0]) * (v[1] - p[1]) - (p[1] - u[1]) * (v[0] - p[0])) > 1e-4 and math.dist(p, u) > .05: out.append(p)
    return out


def ears(P):
    """an outline cut into triangles"""
    I = list(range(len(P))); I = I if area2(P) > 0 else I[::-1]; T = []; X = lambda a, b, c: (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]
            if X(a, b, c) > 1e-9 and not any(X(a, b, q) > -1e-9 and X(b, c, q) > -1e-9 and X(c, a, q) > -1e-9 for q in I if q not in (a, b, c)): T.append((a, b, c)); del I[k]; break
        else: del I[0]
    return T + [tuple(I)]


def flat(M, P, y0, y1):
    """a plate of any outline"""
    n, o = len(P), len(M.V); M.V += [(float(x), float(y), float(z)) for y in (y0, y1) for x, z in P]; s = 1 if area2(P) > 0 else -1
    for a, b, c in ears(P): M.F += [(o + n + a, o + n + c, o + n + b), (o + a, o + b, o + c)]
    for i in range(n): j = (i + 1) % n; M.F += [t[::s] for t in ((o + i, o + n + i, o + n + j), (o + i, o + n + j, o + j))]
    return M


def ribbon(M, L, w, y0, y1, closed=False, top=1.0):
    """a strip along a line, w wide: a hedge, a border, a kerb"""
    L = [p for i, p in enumerate(L) if i == 0 or math.dist(p, L[i - 1]) > .02]; n = len(L); R = []
    for i, p in enumerate(L):
        a, b = (L[i - 1], L[(i + 1) % n]) if closed else (L[max(i - 1, 0)], L[min(i + 1, n - 1)]); u = (p[0] - a[0], p[1] - a[1]); v = (b[0] - p[0], b[1] - p[1]); lu, lv = math.hypot(*u), math.hypot(*v); u = (u[0] / lu, u[1] / lu) if lu else (v[0] / lv, v[1] / lv); v = (v[0] / lv, v[1] / lv) if lv else u
        q = (-(u[1] + v[1]), u[0] + v[0]); k = math.hypot(*q) or 1; q = (q[0] / k, q[1] / k); m = min(2.0, 1 / max(.3, q[0] * -u[1] + q[1] * u[0])); R.append([(p[0] + q[0] * s * w / 2 * m * f, y, p[1] + q[1] * s * w / 2 * m * f) for s, y, f in ((-1, y0, 1), (1, y0, 1), (1, y1, top), (-1, y1, top))])
    return M.rings(R, loop=closed)


def scroll(c, L, way, turn=5.2, kind="S", n=26):
    """a box scroll: a line that curls up at both its ends, the S or the C of the embroiderers; L long over all"""
    P, x, z, N = [(0.0, 0.0)], 0.0, 0.0, 120
    for i in range(N): s = 2 * (i + .5) / N - 1; t = turn * (s * s if kind == "S" else s * abs(s)) * (1 + .6 * s * s); x += math.sin(t); z += math.cos(t); P.append((x, z))
    P = [P[round(i * N / n)] for i in range(n + 1)]; x0, x1 = min(p[0] for p in P), max(p[0] for p in P); z0, z1 = min(p[1] for p in P), max(p[1] for p in P); k = L / max(x1 - x0, z1 - z0); m = ((x0 + x1) / 2, (z0 + z1) / 2); s, co = math.sin(way), math.cos(way)
    return [(c[0] + k * ((a - m[0]) * co + (b - m[1]) * s), c[1] + k * ((b - m[1]) * co - (a - m[0]) * s)) for a, b in P]


def leaf(M, x, y, z, way, l, w, rise, tip, low=False):
    """a leaf from (x, y, z) along `way`: bowed, `rise` over its root in the middle and `tip` at its end; `low`: only its upper side, all one sees of it from above"""
    c, q = math.sin(way), math.cos(way); o = len(M.V); M.V += [(x, y, z), (x + .55 * l * c + w / 2 * q, y + rise, z + .55 * l * q - w / 2 * c), (x + .55 * l * c - w / 2 * q, y + rise, z + .55 * l * q + w / 2 * c), (x + l * c, y + tip, z + l * q)]
    up = lambda a, b, c: (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]) > 0; T = [(0, 1, 2), (1, 3, 2), (0, 3, 1), (0, 2, 3)][:2 if low else 4]; m = [sum(p[k] for p in M.V[o:]) / 4 for k in range(3)]
    for t in T:
        a, b, e = (M.V[o + i] for i in t); n = [(b[1] - a[1]) * (e[2] - a[2]) - (b[2] - a[2]) * (e[1] - a[1]), (b[2] - a[2]) * (e[0] - a[0]) - (b[0] - a[0]) * (e[2] - a[2]), (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])]; M.F.append(tuple(o + i for i in (t if sum(n[k] * (a[k] - m[k]) for k in range(3)) > 0 else t[::-1])))
    return M
def bloom(M, x, z, h, r, n=3, y=-.01):
    """a flower's head on its stalk"""
    o = len(M.V); M.V += [(x, y, z), *[(x + r * math.sin(2 * PI * k / n + 9 * x), y + h - r * .5, z + r * math.cos(2 * PI * k / n + 9 * x)) for k in range(n)], (x, y + h + r * .25, z)]; M.F += [t for k in range(n) for t in ((o, o + 1 + (k + 1) % n, o + 1 + k), (o + n + 1, o + 1 + k, o + 1 + (k + 1) % n))]; return M
def clump(k):
    """a clump of bedding flowers, three of them: its leaves, its blossoms"""
    R = random.Random(31 + k); L, B = Mesh(), Mesh(); H = (.24, .32, .2)[k]
    for i in range(7): leaf(L, .1 * math.sin(i * 2.4), -.03, .1 * math.cos(i * 2.4), i * 2 * PI / 7 + R.uniform(-.3, .3), R.uniform(.2, .34), .13, H * R.uniform(.5, .75), H * R.uniform(.3, .6), True)
    for i in range((7, 5, 8)[k]): a, d = i * 2.4 + k, .05 + .27 * math.sqrt((i + .5) / 8); bloom(B, d * math.sin(a), d * math.cos(a), H * R.uniform(.8, 1.35), R.uniform(.04, .065))
    return L, B
def plant(c):
    """a vegetable: a head of cupped leaves, a leek's fan, a tuft"""
    M = Mesh()
    if c == "leek": [leaf(M, 0, -.03, 0, k * PI + .2 * (k % 3), .1 + .05 * k, .07, .2 + .03 * k, .46 - .05 * k) for k in range(5)]; return M
    if c in ("carrot", "beet"): [leaf(M, .03 * math.sin(k * 2.4), -.03, .03 * math.cos(k * 2.4), k * 2.4, .14 + .02 * k, .12 if c == "beet" else .08, .26 - .02 * k, .34 - .04 * k, k > 2) for k in range(7)]; return M
    for k in range(9): o = k < 6; leaf(M, 0, -.03, 0, k * PI / 3 if o else (k + .5) * 2 * PI / 3, .4 if o else .24, .3 if o else .28, .15 if o else .22, .13 if o else .28, o)
    return M


class Garden:
    """what Great can lay out round a house"""
    def stuff(self, role):
        self.gm = getattr(self, "gm", {}); return self.gm.setdefault(role, Mesh())

    def flow(self, name, at, **data):
        """living water (code/js/water/fountains.js)"""
        self.nflow = getattr(self, "nflow", 0) + 1; self.D.add(f"{name} {self.nflow}", {"type": "marker", "role": "flow", "at": [[r4(v) for v in q] for q in at], "data": {k: [r4(c) for c in v] if k == "pts" else v for k, v in data.items()}})

    # ---- beds
    def strew(self, role, y, P=None, L=None, w=.8, closed=False, gap=.66):
        """flowers in clumps over a bed P, or along a border L, w wide, here and there one of another colour"""
        R = random.Random(round(sum(p[0] * 7 + p[1] * 3 for p in P or L))); C = self.clumps = getattr(self, "clumps", {}); pts = []
        if P:
            from massing import inside_pt, line_dist
            xs, zs = [p[0] for p in P], [p[1] for p in P]; E = [*P, P[0]]
            for i in range(math.ceil((max(xs) - min(xs)) / gap)):
                for j in range(math.ceil((max(zs) - min(zs)) / gap)):
                    p = (min(xs) + gap * (i + .5 + .5 * (j % 2) + R.uniform(-.25, .25)), min(zs) + gap * (j + .5 + R.uniform(-.25, .25)))
                    if inside_pt(p, P) and line_dist(p, E) > .3: pts.append(p)
        else:
            for a, b in zip(L, [*L[1:], *([L[0]] if closed else [])]):
                l = math.dist(a, b); n = round(l / gap * max(1, w / .7)) or (R.random() < l / gap); u = ((b[0] - a[0]) / (l or 1), (b[1] - a[1]) / (l or 1)); side = lambda: R.uniform(-1, 1) * max(0, w / 2 - .25)
                for i in range(n): t, e = l * (i + .5) / n, side(); t = max(min(t, l - .7), .7) if l > 1.4 else l / 2; e *= .3 if l < 1.4 else 1; pts.append((a[0] + u[0] * t - u[1] * e, a[1] + u[1] * t + u[0] * e))
        other = {"red": "white", "yellow": "red", "blue": "yellow", "white": "blue"}; c = role.split()[0]
        for x, z in pts:
            if R.random() > .1: C.setdefault(other.get(c, c) if R.random() < .15 else c, []).append([r4(x), r4(y), r4(z), r4(R.uniform(0, 6.28))])
    def flowers(self, role, y, P=None, L=None, w=.8, closed=False, h=.1, sink=.12):
        """flowers growing in their earth: a bed P or a border L"""
        flat(self.stuff(role), P, y - sink, y + h) if P else ribbon(self.stuff(role), L, w, y - sink, y + h, closed, .85); self.strew(role, y + h, P, L, w * .85, closed)

    def bed(self, P, y=.05, fill="lawn", edge="box", border=None, h=.1, eh=.42, corners=None):
        """a bed: its ground, a clipped edge, a flower border inside it, something clipped on its corners ("cone", "ball")"""
        P = box(P); flat(self.stuff(fill), P, y - .12, y + h); inner = P
        if edge: inner = offset(P, -.35, True) if area2(P) < 0 else offset(P[::-1], -.35, True); ribbon(self.stuff(edge), inner, .5, y, y + eh, True)
        if border: L = offset(inner, -.75, True); self.flowers(border if border != True else "red flowers", y + h, L=L, closed=True, h=.06, sink=.02)
        if corners:
            o = offset(inner, -.15, True); big = [p for i, p in enumerate(o) if abs(math.sin(math.atan2(p[0] - o[i - 1][0], p[1] - o[i - 1][1]) - math.atan2(o[(i + 1) % len(o)][0] - p[0], o[(i + 1) % len(o)][1] - p[1]))) > .6]; self.topiary(big, y, corners)

    def parterre(self, b, kind="broderie", y=.05, cut=None, sand="red sand", flowers=("red flowers", "yellow flowers"), corners="cone", mid=True):
        """one bed of a parterre, (x0, x1, z0, z1). broderie: box scrolls on coloured sand in a frame of turf; anglaise: turf with a border and a flower oval; cut: pieces of flowers round a middle; `cut` (x, z, r) a round bite for a pool"""
        P = box(b); P = cut_out(P, cut[:2], cut[2]) if cut else P; cx, cz = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2; a, d = (b[1] - b[0]) / 2, (b[3] - b[2]) / 2; bx = self.stuff("box"); inside = lambda q: not cut or math.dist(q, cut[:2]) > cut[2] + 2.4
        if kind == "anglaise":
            self.bed(P, y, border=flowers[0], corners=corners)
            if mid and min(a, d) > 4: o = oval((cx, cz), a * .42, d * .42, 28); self.flowers(flowers[-1], y + .1, o, h=.06); ribbon(bx, o, .4, y, y + .36, True)
            return
        if kind == "cut":
            flat(self.stuff("sand"), P, y - .12, y + .03); g = 1.0; A, B = a - g, d - g
            for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                for tri in ([(sx * (g + 1.0), sz * g * .6), (sx * A, sz * g * .6), (sx * A, sz * (B - 1.6))], [(sx * g * .6, sz * (g + 1.0)), (sx * g * .6, sz * B), (sx * (A - 1.6), sz * B)]):
                    T = [(cx + u, cz + v) for u, v in tri]
                    if all(inside(q) for q in T) and min(math.dist(p, q) for p, q in zip(T, T[1:] + T[:1])) > 2: T = T if area2(T) < 0 else T[::-1]; self.flowers(flowers[0 if sx * sz > 0 else -1], y, offset(T, -.3, True), sink=0); ribbon(bx, offset(T, -.25, True), .4, y, y + .4, True)
            self.topiary([(cx, cz)], y, "cone", 1.2); return
        flat(self.stuff(sand), P, y - .12, y + .04); P = P if area2(P) < 0 else P[::-1]; ribbon(self.stuff("lawn"), offset(P, -.8, True), 1.6, y, y + .1, True); ribbon(bx, offset(P, -.3, True), .45, y, y + .42, True); self.flowers(flowers[0], y, L=offset(P, -2.0, True), w=.7, closed=True, h=.12, sink=0)
        long = d >= a; L, W = (d, a) if long else (a, d); L, W = L - 2.6, W - 2.6; w = .34; turn = lambda u, v: (cx + v, cz + u) if long else (cx + u, cz + v)
        S = [((.52, .46), .92, .34, "S", .5), ((.86, .5), .62, 0, "C", .34), ((.2, .62), .5, 1.2, "C", .3)]
        for (u, v), l, way, k, _ in S:
            for su in (-1, 1):
                for sv in (-1, 1):
                    q = [turn(su * p[1], sv * p[0]) for p in scroll((v * W, u * L), l * min(W, L * .62), way, kind=k)]
                    if all(inside(p) for p in q): ribbon(bx, q, w, y, y + .32)
        if mid: o = [turn(v, u) for u, v in oval((0, 0), W * .2, L * .17, 20)]; (all(inside(p) for p in o) and (self.flowers(flowers[-1], y, o, sink=0), ribbon(bx, o, .36, y, y + .36, True)))
        if corners: self.topiary([p for p in (turn(s * (L + 1.5), t * (W + 1.5)) for s in (-1, 1) for t in (-1, 1)) if inside(p)], y + .05, corners)

    def four(self, b, kind="broderie", walk=4.0, r=6.0, jet=6.0, y=.05, P=None, **kw):
        """the classic parterre: four beds in a cross of walks round a pool with its jet; b (x0, x1, z0, z1) the whole of it"""
        cx, cz = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2; flat(self.stuff("sand"), box((b[0] - walk, b[1] + walk, b[2] - walk, b[3] + walk)), y - .2, y)
        for X in ((b[0], cx - walk / 2), (cx + walk / 2, b[1])):
            for Z in ((b[2], cz - walk / 2), (cz + walk / 2, b[3])): self.parterre((*X, *Z), kind, y, cut=(cx, cz, r + walk) if r else None, **kw)
        if r: return self.pool(P or ngon((cx, cz), r, 32), y, jets=[(cx, cz, jet)] if jet else ())

    def shapes(self, L, flowers, y=.05, edge="box"):
        """small beds of any outline, each box-edged"""
        for i, P in enumerate(L): P = P if area2(P) < 0 else P[::-1]; self.flowers(flowers[i % len(flowers)], y, P, sink=0); ribbon(self.stuff(edge), P, .38, y, y + .42, True)

    def kitchen(self, c, a, motif, crops, y=.05):
        """a square of a kitchen garden, half side a: beds on a grid of a pattern's letters, one quarter given and mirrored, each letter a crop; box round each bed, standard roses on its corners"""
        flat(self.stuff("sand"), box((c[0] - a, c[0] + a, c[1] - a, c[1] + a)), y - .15, y); self.hedge([(c[0] + s * (a - .3), c[1] + t * (a - .3)) for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))], .5, .5, y, True); n = len(motif); w = (a - 1.6) / n; done = set()
        for i in range(n):
            for j in range(n):
                if (k := motif[i][j]) == "." or (i, j) in done: continue
                e = j
                while e + 1 < n and motif[i][e + 1] == k and (i, e + 1) not in done: e += 1
                f = i
                while f + 1 < n and all(motif[f + 1][q] == k and (f + 1, q) not in done for q in range(j, e + 1)): f += 1
                done |= {(p, q) for p in range(i, f + 1) for q in range(j, e + 1)}
                for s in (-1, 1):
                    for t in (-1, 1):
                        X, Z = sorted((c[0] + s * (.45 + j * w), c[0] + s * (.15 + (e + 1) * w))), sorted((c[1] + t * (.45 + i * w), c[1] + t * (.15 + (f + 1) * w))); B = box((*X, *Z)); ribbon(self.stuff("box"), offset(B, -.12, True), .24, y, y + .32, True); role = crops[k]; M = self.stuff(role)
                        m = max(1, round((Z[1] - Z[0] - .5) / .8)); d = (Z[1] - Z[0] - .5) / m; [M.box((X[0] + X[1]) / 2, Z[0] + .25 + d * (q + .5), X[1] - X[0] - .5, d * .72, y - .02, y + (.3 if "leek" in role else .22), .97, .6) for q in range(m)]
        for s in (-1, 1):
            for t in (-1, 1): x, z = c[0] + s * (a - 1.1), c[1] + t * (a - 1.1); self.stuff("bark").lathe([(.04, y - .05), (.035, y + 1.3)], 5, x, z); self.stuff("red flowers").lathe([(.05, y + 1.2), (.36, y + 1.45), (.32, y + 1.75), (.04, y + 1.95)], 7, x, z)

    def arbour(self, pts, y=.05, w=2.6, h=2.3):
        """arbours of open lattice under a cage of hoops, roses climbing over them, at the crossings of the walks"""
        from great import bar
        M = Mesh(); r = w / 2; C = Mesh(); B = Mesh(); R = random.Random(5); dome = lambda a, t: (r * 1.02 * math.cos(t) * math.sin(a) / max(abs(math.sin(a)), abs(math.cos(a))) ** math.cos(t), h + 1.15 * math.sin(t), r * 1.02 * math.cos(t) * math.cos(a) / max(abs(math.sin(a)), abs(math.cos(a))) ** math.cos(t))
        for a in range(4):
            c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[a]; q = lambda u, yy: (c * r + s * u, yy, s * r - c * u)
            M.box(*q(r, 0)[::2], .1, .1, -.1, h + .05); bar(q(-r, h), q(r, h), .035, M); [bar(q(e * r * .62, -.05), q(e * r * .62, h), .02, M) for e in (-1, 1)]
            [bar(q(e * r, v), q(e * r * .62, v), .014, M) for e in (-1, 1) for v in (.4, .8, 1.2, 1.6, 2.0)]
        for k in range(8): [bar(dome(k * PI / 4, t0), dome(k * PI / 4, t1), .022, M) for t0, t1 in zip((0, .4, .8, 1.2), (.4, .8, 1.2, 1.56))]
        for t in (.4, .8, 1.2): [bar(dome(k * PI / 4, t), dome((k + 1) * PI / 4, t), .014, M) for k in range(8)]
        V = [((1, -1)[k & 1] * (r + .02), .15 + .2 * i, (1, -1)[k >> 1] * (r + .02)) for k in range(4) for i in range(11)] + [dome(R.uniform(0, 6.28), R.uniform(.02, 1.3)) for _ in range(60)]
        for x, yy, z in V:
            for _ in range(2): leaf(C, x + R.uniform(-.1, .1), yy, z + R.uniform(-.1, .1), R.uniform(0, 6.28), R.uniform(.16, .3), .15, R.uniform(.0, .08), R.uniform(-.1, .06))
            if R.random() < .45: a = R.uniform(0, 6.28); bloom(B, x + .06 * math.sin(a), z + .06 * math.cos(a), .1, .065, 5, yy)
        at = [[r4(x), y, r4(z), 0] for x, z in pts]; self.narb = getattr(self, "narb", 0) + 1; n = f"arbours {self.narb}"
        for e, m, role in (("", M, "tub"), (" leaves", C, "flower leaves"), (" roses", B, "red blooms")): self.add(n + e, m.part(at=at), None, role)

    def tunnel(self, L, w=4.0, h=4.0, role="box"):
        """a walk grown over (a berceau): an arched shell along (x, y, z) points, open at both ends"""
        A = [(math.cos(PI * k / 6), math.sin(PI * k / 6)) for k in range(7)]; sec = [(1, -.1), *[(a, .55 + .45 * b) for a, b in A], (-1, -.1)]; S = [(w / 2 * a, h * b) for a, b in sec] + [((w / 2 - .4) * a, (h - .4) * b if b > 0 else h * b) for a, b in sec[::-1]]; R = []
        for i, (x, y, z) in enumerate(L):
            a, b = L[max(i - 1, 0)], L[min(i + 1, len(L) - 1)]; d = math.hypot(b[0] - a[0], b[2] - a[2]); n = (-(b[2] - a[2]) / d, (b[0] - a[0]) / d); R.append([(x + n[0] * u, y + v, z + n[1] * u) for u, v in S])
        M = self.stuff(role); n = len(S); o = len(M.V); M.V += [q for r in R for q in r]; T = [t for i in range(len(R) - 1) for j in range(n) for c, e, f, g in [(o + i * n + j, o + i * n + (j + 1) % n, o + (i + 1) * n + (j + 1) % n, o + (i + 1) * n + j)] for t in ((c, e, f), (c, f, g))]
        for b, s in ((o, 1), (o + (len(R) - 1) * n, -1)): T += [t[::s] for j in range(n // 2 - 1) for t in ((b + j, b + n - 1 - j, b + j + 1), (b + j + 1, b + n - 1 - j, b + n - 2 - j))]
        v = sum(M.V[a][0] * (M.V[b][1] * M.V[c][2] - M.V[b][2] * M.V[c][1]) - M.V[a][1] * (M.V[b][0] * M.V[c][2] - M.V[b][2] * M.V[c][0]) + M.V[a][2] * (M.V[b][0] * M.V[c][1] - M.V[b][1] * M.V[c][0]) for a, b, c in T); M.F += [t if v > 0 else t[::-1] for t in T]

    def topiary(self, pts, y=.05, kind="cone", s=1.0):
        """yew clipped to a cone, a ball, a pillar of three balls"""
        F = {"cone": [(.8, 0), (.95, .12), (.93, .3), (.5, 1.65), (.14, 2.6), (.04, 2.7)], "ball": [(.2, 0), (.48, .08), (.68, .3), (.76, .62), (.68, .94), (.46, 1.18), (.2, 1.3), (.04, 1.33)], "tiers": [(.6, 0), (.86, .2), (.9, .45), (.66, .78), (.24, .92), (.24, 1.02), (.5, 1.1), (.62, 1.34), (.46, 1.62), (.16, 1.76), (.16, 1.86), (.36, 1.95), (.42, 2.16), (.28, 2.4), (.04, 2.5)], "pillar": [(.6, 0), (.6, 2.2), (.35, 2.9), (.05, 3.1)]}[kind]
        for p in pts: self.stuff("yew").lathe([(r * s, y + h * s) for r, h in F], 14, *p)

    def hedge(self, L, h=1.2, w=.8, y=.05, closed=False, role="box"): ribbon(self.stuff(role), L, w, y - .1, y + h, closed, .94)
    def border(self, L, role="red flowers", w=1.0, y=.05, closed=False): self.flowers(role, y, L=L, w=w, closed=closed)
    def path(self, L, w, y=.05, role="sand", closed=False): ribbon(self.stuff(role), L, w, y - .1, y + .03, closed)

    # ---- water
    def pool(self, P, y=.05, jets=(), rings=(), rim=.5, h=.5, role="rim", low=.12):
        """a basin with its kerb and running water; `jets` (x, z, h[, spread]); `rings` (x, z, r, count, h, out): sprays thrown in toward the middle"""
        P = list(P); P = P if area2(P) < 0 else P[::-1]; M = self.stuff(role); n = len(P); I = offset(P, -rim, True)
        M.rings([[(x, v, z) for (x, z), v in zip((a, a, a2, a2, b2, b, b), (y - .1, y + h - .16, y + h - .12, y + h, y + h, y + h - .1, y - .1))] for a, a2, b, b2 in zip(P, offset(P, .12, True), I, offset(P, -rim - .06, True))], loop=True)
        flat(self.stuff("pool bed"), I, y - .1, y + min(.14, h - low - .05)); m = (sum(p[0] for p in I) / n, sum(p[1] for p in I) / n); w = y + h - low; self.flow("pool water", [[*[m[0], w, m[1]], 0]], kind="basin", pts=[v for x, z in I for v in (x - m[0], z - m[1])])
        for x, z, hh, *s in jets: self.flow("pool jet", [[x, w + .02, z, 0]], kind="spray", h=hh, r=r4(.05 + .012 * hh), n=min(14, 4 + round(hh)), spread=s[0] if s else r4(.12 * hh + .1))
        for x, z, r, c, hh, out in rings: self.flow("pool sprays", [[x, w + .05, z, 0]], kind="ring", r=r, count=c, h=hh, out=out, wide=.06, n=3, spread=.2)
        return w

    def bowls(self, x, z, y=.05, k=1.0, tiers=2, jet=1.2, role="rim"):
        """a fountain of bowls one over another on a stem, the water spilling from each"""
        pr = [(.9 * k, y - .1), (.9 * k, y + .2), (.45 * k, y + .5)]; yy = y + .5; F = []
        for i in range(tiers):
            r = (2.3 - .95 * i) * k; up = (1.25 - .15 * i) * k; pr += [((.34 - .06 * i) * k, yy + .1 * k), ((.26 - .05 * i) * k, yy + up * .6), ((.5 - .1 * i) * k, yy + up * .78), (r, yy + up), (r + .05 * k, yy + up + .1 * k), (r - .1 * k, yy + up + .1 * k), (r * .5, yy + up - .06 * k)]; yy += up; F.append((r, yy + .09 * k))
        pr += [(.16 * k, yy + .1 * k), (.12 * k, yy + .5 * k), (.02, yy + .55 * k)]; self.stuff(role).lathe(pr, 20, x, z)
        for i, (r, v) in enumerate(F): self.flow("bowl water", [[x, v, z, 0]], kind="pool", r=r4(r - .08), seg=20); self.flow("bowl spill", [[x, v, z, 0]], kind="rim", r=r4(r + .03), h=r4(v - (F[i - 1][1] if i else y + .35)), out=.2)
        self.flow("bowl jet", [[x, yy + .55 * k, z, 0]], kind="spray", h=jet, r=.05, n=5, spread=r4(.3 * k)); return yy

    # ---- trees
    def grove(self, pts, kind="lime", s=1.0, y=.05):
        """trees: lime, oak, chestnut, poplar, fir, or any species, grown (code/js/plants) in three heights; boxed: limes cut square, a shape"""
        self.ngrove = getattr(self, "ngrove", 0) + 1; nm = f"{kind}s {self.ngrove}"; put = lambda P, turn: [[r4(p[0]), r4(p[2] if len(p) > 2 else y), r4(p[1]), r4(i * turn % 6.28)] for i, p in P]; P = list(enumerate(pts))
        if kind != "boxed":
            sp, h = {"lime": ("linden", 10.5), "oak": ("oak", 11), "chestnut": ("chestnut", 11.5), "poplar": ("poplar", 17), "fir": ("fir", 15)}.get(kind, (kind, 9))
            for v, f in enumerate((1, .9, 1.12)):
                at = put(P[v::3], 2.4)
                if at: self.D.add(f"{nm} {v + 1}", {"type": "marker", "role": "plant", "at": at, "data": {"kind": "tree", "species": sp, "height": r4(h * s * f), "seed": [1 + k % 3 for k in range(len(at))] if len(at) > 1 else 1 + v}})
            return
        H, r, h = 2.6 * s, 1.7 * s, 2.9 * s; C = Mesh().rings([[(u * a, H + b, v * a) for u, v in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for a, b in ((r * .94, -.62 * s), (r, -.5 * s), (r, h - .6 * s), (r * .95, h - .5 * s))]); self.add(f"{nm} trunks", Mesh().lathe([(.3 * s, -.35), (.19 * s, .5), (.17 * s, H - .75 * s), (.5 * s, H - .58 * s), (.1 * s, H + h * .2)], 7).part(at=put(P, 0)), None, "bark"); self.add(f"{nm} crowns", C.part(at=put(P, 0)), None, "lime")

    def allee(self, a, b, step=8.0, kind="lime", s=1.0, y=.05):
        n = max(1, round(math.dist(a, b) / step)); return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]

    def bosquet(self, P, h=3.4, step=8.0, y=.05, kind="lime", s=.9):
        """a block of woodland behind clipped walls of hornbeam; gives its trees' places back"""
        P = box(P); P = P if area2(P) < 0 else P[::-1]; flat(self.stuff("lawn"), P, y - .12, y + .08); ribbon(self.stuff("box"), offset(P, -.7, True), 1.2, y, y + h, True, .95); I = offset(P, -4.0, True); x0, x1, z0, z1 = min(p[0] for p in I), max(p[0] for p in I), min(p[1] for p in I), max(p[1] for p in I)
        from massing import inside_pt
        nx, nz = max(1, round((x1 - x0) / step)), max(1, round((z1 - z0) / step)); return [q for i in range(nx + 1) for j in range(nz + 1) for q in [(x0 + (x1 - x0) * i / nx + (j % 2) * .9 - .45, z0 + (z1 - z0) * j / nz + (i % 2) * .9 - .45)] if inside_pt(q, offset(P, -2.5, True))]

    # ---- what stands about
    def tubs(self, pts, y=.05, k=1.0):
        """orange trees in their boxes"""
        at = [[r4(x), r4(y), r4(z), 0] for x, z in pts]; self.ntub = getattr(self, "ntub", 0) + 1; n = f"orange trees {self.ntub}"
        self.add(f"{n} boxes", Mesh().box(0, 0, 1.0 * k, 1.0 * k, .08, .95 * k).box(-.46 * k, -.46 * k, .14, .14, 0, 1.1 * k).box(.46 * k, -.46 * k, .14, .14, 0, 1.1 * k).box(-.46 * k, .46 * k, .14, .14, 0, 1.1 * k).box(.46 * k, .46 * k, .14, .14, 0, 1.1 * k).part(at=at), None, "tub"); self.add(f"{n} stems", Mesh().lathe([(.07 * k, .9 * k), (.05 * k, 2.2 * k)], 6).part(at=at), None, "bark"); self.add(f"{n} crowns", Mesh().lathe([(.1, 1.95 * k), (.5 * k, 2.03 * k), (.8 * k, 2.3 * k), (.9 * k, 2.7 * k), (.8 * k, 3.12 * k), (.5 * k, 3.45 * k), (.05, 3.58 * k)], 14).part(at=at), None, "tree")
        self.add(f"{n} fruit", Mesh().put(*(lambda q: (q.V, q.F))(self._fruit(k))).part(at=at), None, "fruit")
    def _fruit(self, k):
        M = Mesh(); [M.box(.86 * k * math.cos(i * 2.4) * (1 - .25 * abs(i / 6 - 1)), .86 * k * math.sin(i * 2.4) * (1 - .25 * abs(i / 6 - 1)), .13 * k, .13 * k, (2.25 + .08 * i) * k, (2.38 + .08 * i) * k) for i in range(12)]; return M

    def vases(self, pts, y=.05, k=1.0, ped=1.0, role="garden stone", flowers=None):
        for x, z in pts:
            M = self.stuff(role); M.box(x, z, .95 * k, .95 * k, y - .05, y + .14).box(x, z, .74 * k, .74 * k, y + .14, y + ped - .12).box(x, z, .92 * k, .92 * k, y + ped - .12, y + ped); q = y + ped; M.lathe([(.26 * k, q), (.12 * k, q + .14 * k), (.14 * k, q + .26 * k), (.42 * k, q + .5 * k), (.46 * k, q + .85 * k), (.36 * k, q + 1.0 * k), (.52 * k, q + 1.12 * k), (.42 * k, q + 1.12 * k), (.1, q + 1.05 * k)], 12, x, z)
            if flowers: self.stuff(flowers).lathe([(.4 * k, q + 1.05 * k), (.62 * k, q + 1.25 * k), (.45 * k, q + 1.5 * k), (.05, q + 1.62 * k)], 8, x, z)

    def pedestal(self, x, z, y, w, h, role="garden stone", yaw=0.0):
        """a moulded pedestal; its top"""
        M = self.stuff(role); c, s = math.cos(yaw), math.sin(yaw)
        for ww, a, b in ((1.24, -.05, .12), (1.12, .12, .2), (1.0, .2, .84), (1.12, .84, .91), (1.22, .91, 1.0)): M.rings([[(x + (u * c + v * s) * w * ww / 2, y + h * t, z + (v * c - u * s) * w * ww / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for t in (a, b)])
        return y + h

    def carve(self, name, x, y, z, yaw=0.0, h=1.9, kind="woman", stone="marble", style="greek", pose=None, seed=None, about=None, **kw):
        """a carved figure (statuary.py), h high standing, facing `yaw`"""
        self.nstat = getattr(self, "nstat", 0) + 1; self.D.add(name, carved((x, y, z), kind=kind, style=style, stone=stone, scale=r4(h / 1.8), seed=seed or 11 + 7 * self.nstat, face=r4(yaw - Q), **({"pose": pose} if pose else {}), **kw), about=about)

    def statues(self, name, pts, h=1.9, ped=1.3, y=.05, stone="marble", kinds=("woman", "man"), poses=("contrapposto", "offering", "hand on hip", "orator"), style="greek", about=None, role="garden stone"):
        """statues on pedestals along a walk: (x, z, yaw)"""
        for i, (x, z, a) in enumerate(pts): self.carve(f"{name} {i + 1}", x, self.pedestal(x, z, y, h * .46, ped, role, a), z, a, h, kinds[i % len(kinds)], stone, style, poses[i % len(poses)], about=about if i == 0 else None)

    def railing(self, L, y=.05, h=2.4, gates=(), every=6.0, role="garden stone", base=.5, gilt=True, piers=True):
        """an iron railing between stone piers along a line; `gates` [(distance along it, width)] left open between two taller piers with a lantern or a vase"""
        from great import bar
        d0 = 0.0; I, G, S = self.stuff("rail"), self.stuff("gold"), self.stuff(role); P = []
        for a, b in zip(L, L[1:]):
            l = math.dist(a, b); e = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); at = lambda u: (a[0] + e[0] * u, a[1] + e[1] * u); g = sorted((m - d0 - w / 2, m - d0 + w / 2) for m, w in gates if 0 < m - d0 < l); cuts = [0.0] + [c for q in g for c in q] + [l]
            for u, v in zip(cuts[::2], cuts[1::2]):
                n = max(1, round((v - u) / every))
                for k in range(n):
                    p, q = at(u + (v - u) * k / n), at(u + (v - u) * (k + 1) / n); m = max(2, round((v - u) / n / .2)); ribbon(S, [p, q], .45, y - .1, y + base)
                    for yy in (base + .18, h - .3): bar((p[0], y + yy, p[1]), (q[0], y + yy, q[1]), .025, I)
                    for j in range(1, m): x, z = p[0] + (q[0] - p[0]) * j / m, p[1] + (q[1] - p[1]) * j / m; I.lathe([(.016, y + base - .02), (.016, y + h)], 4, x, z); gilt and G.lathe([(.04, y + h - .02), (.02, y + h + .2)], 4, x, z)
                P += [(at(u + (v - u) * k / n), (k == 0 and u > 0) or (k == n and v < l)) for k in range(n + 1)]
            d0 += l
        seen = set()
        for (x, z), gate in sorted(P, key=lambda t: not t[1]):
            if (k := (round(x), round(z))) in seen or not (piers or gate): continue
            seen.add(k); w, hh = (1.1, h + 1.0) if gate else (.6, h - .1); S.box(x, z, w * 1.2, w * 1.2, y - .1, y + base + .05).box(x, z, w, w, y + base + .05, y + hh - .25).box(x, z, w * 1.25, w * 1.25, y + hh - .25, y + hh); S.lathe([(.16 * w, y + hh), (.1 * w, y + hh + .14), (.42 * w, y + hh + .5), (.45 * w, y + hh + .7), (.2 * w, y + hh + .95), (.05, y + hh + 1.15)], 9, x, z) if gate else S.lathe([(.12, y + hh), (.24, y + hh + .22), (.04, y + hh + .46)], 7, x, z)

    def wall(self, L, h=3.0, t=.5, y=.05, role="garden stone", closed=False): ribbon(self.stuff(role), L, t, y - .2, y + h - .2, closed); ribbon(self.stuff(role), L, t + .25, y + h - .22, y + h, closed, .5)
    def lamps(self, pts, y=.05, h=4.2):
        """street lamps of cast iron"""
        for x, z in pts: self.stuff("rail").lathe([(.24, y), (.22, y + .5), (.09, y + .7), (.06, y + h * .8), (.1, y + h * .82), (.03, y + h * .86)], 8, x, z).lathe([(.2, y + h * .98), (.24, y + h), (.03, y + h + .25)], 6, x, z); self.stuff("lamp glass").lathe([(.1, y + h * .85), (.19, y + h * .985)], 6, x, z)
        self.D.add(f"lamps' light {len(self.D.parts)}", {"type": "marker", "role": "lamp", "at": [[r4(x), r4(y + h * .9), r4(z), 0] for x, z in pts]})

    def seats(self, pts, y=.05):
        """stone benches, (x, z, yaw)"""
        self.nseat = getattr(self, "nseat", 0) + 1; self.add(f"garden benches {self.nseat}", Mesh().box(0, 0, 1.9, .5, .4, .52).box(-.7, 0, .2, .42, -.05, .41).box(.7, 0, .2, .42, -.05, .41).part(at=[[r4(x), r4(y), r4(z), r4(a)] for x, z, a in pts]), None, "garden stone")

    def grow(self):
        """the meshes into the house"""
        ground = ("lawn", "sand", "red sand", "dark sand", "earth")
        for role, M in getattr(self, "gm", {}).items():
            if not M.V: continue
            nm = f"garden {role}" if not role.startswith("garden") else role; low = [min(M.V[i][1] for i in f) for f in M.F]; cuts = [1e9]
            if role in ground: u = sorted({round(v, 2) for v in low}); cuts = [(a + b) / 2 for a, b in zip(u, u[1:]) if b - a > .6] + [1e9]       # (each terrace's ground a part of its own)
            for k, top in enumerate(cuts):
                F = [f for f, v in zip(M.F, low) if (cuts[k - 1] if k else -1e9) < v <= top]; used = sorted({i for f in F for i in f}); ix = {v: n for n, v in enumerate(used)}; N = Mesh(); N.V = [M.V[i] for i in used]; N.F = [tuple(ix[i] for i in f) for f in F]
                self.add(nm + (f" {k + 1}" if k else ""), N.part(**({"walked": True} if role in ground else {})), None, role)
        self.gm = {}; self.sow()
