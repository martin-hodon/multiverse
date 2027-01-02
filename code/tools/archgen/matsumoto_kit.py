"""THE CARPENTRY AND TILING OF MATSUMOTO CASTLE (matsumoto.py), 2026-12-25: a building in a frame of its own, its boarded and plastered walls cut for
loops and windows, and the roofs as they are laid -- a curved slope lifting to its corners, its cover tiles as rolls with a round tile at the eave,
white plastered rafters under it, hip and main ridges, plunging gables and an undulating one with their boards and pendants.

Frame   a building's own axes on the site: place(x, y, z, yaw) in the site's
Yard    collects the parts: put(role, mesh, places) as given, block(role, x0, x1, z0, z1, y0, y1) as instanced boxes; slope(), hipgable(), dormer()
A slope is drawn in its own axes: x along the eave from its middle, z = -e, e metres in from the eave, so four like sides are one part placed four times.
"""
import math
from collections import defaultdict
from kit import r4
from meshkit import Mesh, Solid

PI, PITCH = math.pi, .34            # (the rolls' spacing)
SIDE = {"S": 0.0, "E": PI / 2, "N": PI, "W": -PI / 2}
Y0 = 1.9                            # (the inner bailey above the moat's water, which lies on the world's ground)


class Frame:
    def __init__(self, X=0, Z=0, yaw=0): self.X, self.Z, self.yaw = X, Z, yaw

    def pt(self, x, z): c, s = math.cos(self.yaw), math.sin(self.yaw); return self.X + x * c + z * s, self.Z - x * s + z * c

    def inv(self, X, Z): c, s = math.cos(self.yaw), math.sin(self.yaw); a, b = X - self.X, Z - self.Z; return a * c - b * s, a * s + b * c

    def place(self, x=0, y=0, z=0, yaw=0): X, Z = self.pt(x, z); return [r4(X), r4(Y0 + y), r4(Z), r4(self.yaw + yaw)]


SITE = Frame()
SOFFIT = .28                        # (how the eaves' undersides rise towards the wall)


class M3(Mesh):
    """meshkit's Mesh with bars between points, curved sheets, thick outlines"""

    def tris(self, V, T):
        o = len(self.V); self.V += [tuple(map(float, p)) for p in V]
        vol = sum(V[a][0] * (V[b][1] * V[c][2] - V[b][2] * V[c][1]) + V[a][1] * (V[b][2] * V[c][0] - V[b][0] * V[c][2]) + V[a][2] * (V[b][0] * V[c][1] - V[b][1] * V[c][0]) for a, b, c in T)
        k3 = [tuple(round(c, 3) for c in p) for p in V]
        self.F += [tuple(o + i for i in (t if vol > 0 else t[::-1])) for t in T if len({k3[i] for i in t}) == 3]
        return self

    def sheet(self, P, t):
        """a skin P[row][col] and its like t lower (`t` a number or t(row, col)), closed round the edges"""
        n, m = len(P), len(P[0]); V = [p for r in P for p in r] + [(p[0], p[1] - (t(i, j) if callable(t) else t), p[2]) for i, r in enumerate(P) for j, p in enumerate(r)]; o = n * m; T = []
        q = lambda a, b, c, d: T.extend([(a, b, c), (a, c, d)])
        for i in range(n - 1):
            for j in range(m - 1): a = i * m + j; q(a, a + 1, a + m + 1, a + m); q(o + a, o + a + m, o + a + m + 1, o + a + 1)
        for i in range(n - 1):
            for j, f in ((0, 1), (m - 1, 0)): a, b = i * m + j, i * m + m + j; q(*((a, b, o + b, o + a) if f else (b, a, o + a, o + b)))
        for j in range(m - 1):
            for i, f in ((0, 0), (n - 1, 1)): a, b = i * m + j, i * m + j + 1; q(*((a, b, o + b, o + a) if f else (b, a, o + a, o + b)))
        return self.tris(V, T)

    def bar(self, path, sec, up=(0, 1, 0)):
        """a section [(side, up), ...] carried along points, kept upright"""
        R = []
        for i, p in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; d = [b[k] - a[k] for k in range(3)]; n = math.hypot(d[0], d[2]) or 1
            sx, sz = -d[2] / n, d[0] / n; R.append([(p[0] + u * sx, p[1] + v, p[2] + u * sz) for u, v in sec])
        return self.rings(R)

    def beam(self, a, b, w, h):
        """a straight timber from point to point, w wide and h deep, its middle on the line"""
        d = [b[k] - a[k] for k in range(3)]; L = math.sqrt(sum(c * c for c in d)); d = [c / L for c in d]; n = math.hypot(d[0], d[2])
        s = (-d[2] / n, 0, d[0] / n) if n > 1e-6 else (1, 0, 0); u = (s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0])
        return self.rings([[tuple(p[k] + s[k] * i * w / 2 + u[k] * j * h / 2 for k in range(3)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (a, b)])

    def block(self, x0, x1, z0, z1, y0, y1): return self.box((x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0, y0, y1)

    def strip(self, top, bot, z0, z1):
        """a board between two curves [(x, y), ...] of as many points, from depth z0 to z1"""
        return self.tris(*_strip(top, bot, z0, z1))


def _strip(top, bot, z0, z1):
    n = len(top); V = [(x, y, z) for z in (z0, z1) for q in (top, bot) for x, y in q]; T = []
    q = lambda a, b, c, d: T.extend([(a, b, c), (a, c, d)])
    A, B, C, D = 0, n, 2 * n, 3 * n     # (front top, front foot, back top, back foot)
    for i in range(n - 1): q(A + i, A + i + 1, B + i + 1, B + i); q(C + i, D + i, D + i + 1, C + i + 1); q(A + i, C + i, C + i + 1, A + i + 1); q(B + i, B + i + 1, D + i + 1, D + i)
    q(A, B, D, C); q(A + n - 1, C + n - 1, D + n - 1, B + n - 1)
    return V, T


RIDGE = lambda w, h: [(-w / 2, 0), (w / 2, 0), (w / 2, h * .3), (w * .36, h * .34), (w * .36, h * .72), (w * .2, h), (-w * .2, h), (-w * .36, h * .72), (-w * .36, h * .34), (-w / 2, h * .3)]


class Yard:
    def __init__(self): self.shared, self.role, self.boxes = {}, defaultdict(list), defaultdict(list); self.parts = []; self.count = defaultdict(int); self.used = set(); self.about, self.owner, self.of = {}, {}, {}

    def put(self, role, name, m, places=None, about=None, **kw):
        """a part under a role (its finish); a name used again is numbered"""
        if self.owner.setdefault(name, role) != role: name = f"{name}, {role}"      # (a finish takes a name with or without its number: one role a name)
        self.count[name] += 1; n = name if self.count[name] == 1 else f"{name} {self.count[name]}"
        while n in self.used: self.count[name] += 1; n = f"{name} {self.count[name]}"
        self.used.add(n); at = places if places is not None else [SITE.place()]
        d = m.part(at=at, **kw) if hasattr(m, "part") else {**m, "at": at, **kw}
        self.parts.append((n, d, about)); self.role[role].append(name) if name not in self.role[role] else None; self.of[n] = role
        return n

    def share(self, role, name, key, make, place):
        """a piece drawn once for a key, placed wherever that key comes again"""
        k = (role, name, key)
        if k not in self.shared: self.shared[k] = (make(), [])
        self.shared[k][1].append(place)

    def block(self, role, name, fr, x0, x1, z0, z1, y0, y1, yaw=0, **kw):
        w, l, h = (round(abs(v), 2 if name in ("battens",) else 3) for v in (x1 - x0, z1 - z0, y1 - y0))
        self.boxes[(role, name, w, l, h, tuple(sorted(kw.items())))].append(fr.place((x0 + x1) / 2, min(y0, y1), (z0 + z1) / 2, yaw))

    def flush(self):
        for (role, name, _), (m, at) in self.shared.items():
            if m.V: self.put(role, name, m, at)
        for (role, name, w, l, h, kw), at in self.boxes.items(): self.put(role, name, {"type": "box", "width": w, "length": l, "height": h}, at, **dict(kw))
        self.shared, self.boxes = {}, defaultdict(list)

    # ---- walls ------------------------------------------------------------------------------------------------
    def shell(self, fr, name, rect, t, bands, holes=(), sides="NESW", skip=()):
        """four walls (outer faces `rect`) in bands [(y0, y1, role, out), ...], `out` how far a band stands proud; holes (side, along, width, y0, y1)"""
        x0, x1, z0, z1 = rect
        for k, (a, b, role, out) in enumerate(bands):
            S = Solid(); o = out
            box = {"N": (x0 - o, x1 + o, z0 - o, z0 + t), "S": (x0 - o, x1 + o, z1 - t, z1 + o), "W": (x0 - o, x0 + t, z0 - o, z1 + o), "E": (x1 - t, x1 + o, z0 - o, z1 + o)}
            for s in sides: S.add(*box[s], a, b)
            for s, c, w, h0, h1 in holes:
                if h1 <= a or h0 >= b: continue
                p, q, r, u = box[s]; g = (c - w / 2, c + w / 2)
                S.cut(*((*g, r - .1, u + .1) if s in "NS" else (p - .1, q + .1, *g)), max(a, h0), min(b, h1))
            self.put(role, f"{name} {role}", S, [fr.place()])

    def battens(self, fr, rect, y0, y1, holes=(), sides="NESW", step=.47, w=.05, d=.045, out=.05, trim=True, spans=None):
        """the upright battens over the weatherboards, a sill and a sloping cap board round them; `spans` {side: (from, to)} where a side is only partly outside"""
        x0, x1, z0, z1 = rect
        for s in sides:
            lo, hi = (x0, x1) if s in "NS" else (z0, z1)
            if spans and s in spans: lo, hi = spans[s]
            f = {"N": z0, "S": z1, "W": x0, "E": x1}[s]; sg = -1 if s in "NW" else 1; n = max(1, round((hi - lo) / step)); yaw = SIDE[s]
            H = [h for h in holes if h[0] == s and h[4] > y0 + .05 and h[3] < y1 - .02]
            for i in range(n + 1):
                c = lo + (hi - lo) * i / n; c = min(max(c, lo + w / 2), hi - w / 2)
                if any(abs(c - h[1]) < h[2] / 2 + .09 for h in H): continue
                m = f + sg * (out + d / 2); X, Z = (c, m) if s in "NS" else (m, c)
                self.boxes[("lacquer rib", "battens", w, d, r4(y1 - y0), ())].append(fr.place(X, y0, Z, yaw))
            if trim:
                e = 0 if spans and s in spans else .08; m = f + sg * (out + .05)
                for nm, y, t, d2 in (("board caps", y1 - .03, .16, .06), ("board sills", y0 - .02, .14, .12)):      # (stopped at the doors)
                    cuts = sorted((h[1] - h[2] / 2, h[1] + h[2] / 2) for h in holes if h[0] == s and h[2] > .6 and h[3] < y + d2 and h[4] > y); at = lo - e
                    for a, b in cuts + [(hi + e, 0)]:
                        L = a - at; c = (a + at) / 2; at = b
                        if L > .05: X, Z = (c, m) if s in "NS" else (m, c); self.boxes[("lacquer rib", nm, r4(L), t, d2, ())].append(fr.place(X, y, Z, yaw))

    def loops(self, fr, rect, t, floor, sides, holes, avoid, step=1.98, out=.05, hi=.78):
        """arrow slits (tall) and gun ports (square) by turns along the walls, a frame round each; adds to `holes`"""
        x0, x1, z0, z1 = rect
        for s, (lo, hi_) in sides.items():
            n = max(1, round((hi_ - lo) / step))
            for i in range(n):
                c = lo + (hi_ - lo) * (i + .5) / n; tall = i % 2 == 0; w, h, y = (.17, .56, floor + hi) if tall else (.24, .24, floor + hi - .02)
                if any(a[0] == s and abs(a[1] - c) < a[2] / 2 + .3 and a[4] > y - .1 and a[3] < y + h + .1 for a in list(avoid) + list(holes)): continue
                holes.append((s, r4(c), w, r4(y), r4(y + h)))
                f = {"N": z0, "S": z1, "W": x0, "E": x1}[s]; sg = -1 if s in "NW" else 1; X, Z = (c, f + sg * out) if s in "NS" else (f + sg * out, c)
                def make(w=w, h=h):
                    S = Solid(); S.add(-w / 2 - .06, w / 2 + .06, -.02, .06, -.07, h + .07); S.cut(-w / 2, w / 2, -.1, .1, 0, h); return S2(S)
                self.share("lacquer rib", "arrow slit frames" if tall else "gun port frames", (w, h), make, fr.place(X, y, Z, SIDE[s]))

    def lattice(self, fr, rect, t, s, c, w, y0, y1, role="bars", gap=.25, bw=.12, shutter=False, out=.0, prop=.98):
        """an opening's upright bars; with `shutter` the board flaps pushed up and out on their poles"""
        x0, x1, z0, z1 = rect; f = {"N": z0 + t / 2, "S": z1 - t / 2, "W": x0 + t / 2, "E": x1 - t / 2}[s]; n = max(1, round(w / gap) - 1)
        for i in range(n):
            u = c - w / 2 + w * (i + 1) / (n + 1); X, Z = (u, f) if s in "NS" else (f, u)
            self.boxes[(role, "window bars", bw, .13, r4(y1 - y0), ())].append(fr.place(X, y0, Z, SIDE[s]))
        if shutter:
            k = max(1, round(w / 1.3)); fw = w / k; h = y1 - y0
            for i in range(k):
                u = c - w / 2 + fw * (i + .5); e = {"N": z0, "S": z1, "W": x0, "E": x1}[s] + (-.05 if s in "NW" else .05); X, Z = (u, e) if s in "NS" else (e, u)
                def make(b=fw - .04, h=h + .1):
                    m = M3(); co, si = math.cos(prop), math.sin(prop); at = lambda v, d: (.02 - v * co + d * si, v * si + d * co)
                    for a, z, th in [(0, b, .045)] + [(-b / 2 + .04 + (b - .08) * j / 4, .05, .085) for j in range(5)]:
                        m.rings([[(q, *at(v, d)) for q, d in ((a - z / 2, 0), (a + z / 2, 0), (a + z / 2, th), (a - z / 2, th))] for v in (0, h)])
                    for q in (-b * .36, b * .36): m.beam((q, -h + .03, .0), (q, *at(h * .94, .0)), .03, .03)
                    return m
                self.share("lacquer rib", "push-up shutters", (r4(fw), r4(h)), make, fr.place(X, y1, Z, SIDE[s]))

    # ---- roofs ------------------------------------------------------------------------------------------------
    def slope(self, fr, mx, mz, side, L, E, prof, a, b, lift=.0, D=3.0, over=1.7, t=.16, rolls=True, rafters=True, role="tiles"):
        """one side of a roof, its eave's middle at (mx, mz): y(e) = prof(e); its ends `a`, `b`: ("hip", k) e * k in from the corner, ("cut", d) d in,
        ("verge", g, v) hipped to g and then a gable's edge v out from there. Returns surf(x, e)"""
        def bound(q, e): return q[1] * e if q[0] == "hip" else q[1] if q[0] == "cut" else (e if e < q[1] else q[1] - q[2])
        lo, hi = (lambda e: -L / 2 + bound(a, e)), (lambda e: L / 2 - bound(b, e))
        def surf(x, e):
            up = 0
            for q, d in ((a, x - lo(min(e, a[1] if a[0] == "verge" else e))), (b, hi(min(e, b[1] if b[0] == "verge" else e)) - x)):
                if q[0] != "cut": up += lift * max(0, 1 - max(d, 0) / D) ** 2 * max(0, 1 - e / min(E, q[1] if q[0] == "verge" else E))
            return prof(e) + up
        es = [E * k / 5 for k in range(6)]
        for q in (a, b):
            if q[0] == "verge": es = sorted({r4(e) for e in es if abs(e - q[1]) > .2} | {q[1] - .001, q[1]})
        ov = min(over, E - .12); es = sorted({r4(e) for e in es if min(abs(e - ov), abs(e - ov - .1)) > .08} | {r4(ov), r4(ov + .1)})
        low = lambda e: prof(e) - t if e > ov + .01 else min(prof(e) - t, prof(0) - t + SOFFIT * e)      # (its underside: nearly flat out to the wall)
        cs = [0, .05, .11, .18, .27, .4, .6, .73, .82, .89, .95, 1] if L > 3 else [0, .5, 1]
        yaw = SIDE[side]; key = tuple(map(str, (r4(L), r4(E), [r4(prof(e)) for e in (0, E / 3, E)], a, b, lift, D, over, t))); base = prof(0); P = fr.place(mx, base, mz, yaw)
        ys = lambda x, e: surf(x, e) - base
        self.share(role, "roof slopes", key, lambda: M3().sheet([[(lo(e) + (hi(e) - lo(e)) * c, ys(lo(e) + (hi(e) - lo(e)) * c, e), -e) for c in cs] for e in es], lambda i, j: prof(es[i]) - low(es[i])), P)
        r = .078; sec = lambda x, y, z, k=1: [(x - r * k, y - .03, z), (x - r * .62 * k, y + r * .95 * k, z), (x + r * .62 * k, y + r * .95 * k, z), (x + r * k, y - .03, z)]
        def roll(m, x, e1, f, disc=True):
            m.rings([sec(x, f(x, e), -e) for e in ([e1 * k / (3 if e1 > 2.6 else 2 if e1 > 1 else 1) for k in range((3 if e1 > 2.6 else 2 if e1 > 1 else 1) + 1)])])
            if disc and e1 > .6: y = f(x, 0) + .02; m.rings([[(x + .1 * math.cos(q * PI / 3), y + .1 * math.sin(q * PI / 3), z) for q in range(6)] for z in (.05, -.01)])
        n = int(L / PITCH); straight = E * (max([1] + [q[1] for q in (a, b) if q[0] == "hip"])); own = M3()
        if rolls:
            for i in range(n):
                x = (i - (n - 1) / 2) * PITCH; e1 = E
                if x < lo(0) + .06 or x > hi(0) - .06: continue
                while e1 > .2 and (x < lo(e1) + .1 or x > hi(e1) - .1): e1 -= .04
                if e1 < .25: continue
                if e1 == E and abs(surf(x, 0) - prof(0)) < .002:
                    X, Z = Frame(mx, mz, yaw).pt(x, 0)
                    self.share("rolls", "cover tiles", (r4(E), *[r4(prof(e) - base) for e in (E / 3, E / 2, E)]), lambda: (lambda m: (roll(m, 0, E, lambda x, e: prof(e) - base), m)[1])(M3()), fr.place(X, base, Z, yaw))
                else: roll(own, x, e1, ys)
            self.share("rolls", "corner tiles", key, lambda: own, P)
        if rafters:
            n = max(1, int((hi(over * .5) - lo(over * .5)) / .5)); u0, u1 = lo(over * .5) + .1, hi(over * .5) - .1
            for i in range(n + 1):
                x = u0 + (u1 - u0) * i / n; X, Z = Frame(mx, mz, yaw).pt(x, 0); e0 = .16
                mk = lambda: M3().rings([[(q, low(e) - base + d, -e) for q, d in ((-.075, .03), (.075, .03), (.075, -.13), (-.075, -.13))] for e in (e0, ov)])
                self.share("eaves", "plastered rafters", (over, t, r4(low(ov) - base)), mk, fr.place(X, r4(base + (surf(x, .3) - prof(.3)) * .92), Z, yaw))
            xs = [lo(.1) + (hi(.1) - lo(.1)) * c for c in cs]
            self.share("eaves", "eave boards", key, lambda: M3().rings([[(x, ys(x, .05) - t + d, -e) for e, d in ((.05, .02), (.2, .02), (.2, -.1), (.05, -.1))] for x in xs]), P)
        return surf

    def ridge(self, name, fr, path, w=.3, h=.36, oni=(0,), role="ridges", size=1.0):
        """a ridge of stacked tiles along points, a demon tile and a horn at the ends named"""
        m = M3().bar(path, RIDGE(w, h))
        for e in oni:
            p, q = (path[0], path[1]) if e == 0 else (path[-1], path[-2]); d = (p[0] - q[0], p[2] - q[2]); n = math.hypot(*d); d = (d[0] / n, d[1] / n); s = size
            W = [(-.24, -.16), (.24, -.16), (.3, .06), (.2, .2), (.17, .42), (0, .52), (-.17, .42), (-.2, .2), (-.3, .06)]
            m.rings([[(p[0] + d[0] * k + u * s * f * -d[1], p[1] + v * s, p[2] + d[1] * k + u * s * f * d[0]) for u, v in W] for k, f in ((-.02, 1), (.1, .86))])
            m.rings([[(p[0] + d[0] * k + r * math.cos(a) * -d[1], p[1] + (.44 + rise) * s + r * math.sin(a), p[2] + d[1] * k + r * math.cos(a) * d[0]) for a in (i * PI / 3 for i in range(6))] for k, rise, r in ((-.25, 0, .07), (.28 * s, .1, .085))])
        self.put(role, name, m, [fr.place()])

    def skirt(self, fr, wall, over, top, ye, yt, c=.22, lift=.35, sides="NESW", D=3.0, cut={}, hips="NE SE SW NW", name="hips", t=.16, bays={}):
        """a pent roof round a storey: eave `over` out from the wall rectangle, up to the rectangle `top`; `cut` {side: (a, b)} ends sliced off (metres from the
        eave's ends, looking at the side from outside, left then right; None: hipped)"""
        x0, x1, z0, z1 = wall[0] - over, wall[1] + over, wall[2] - over, wall[3] + over; X0, X1, Z0, Z1 = top
        In = {"N": Z0 - z0, "S": z1 - Z1, "W": X0 - x0, "E": x1 - X1}; H = yt - ye; out = {}
        L = {"N": x1 - x0, "S": x1 - x0, "E": z1 - z0, "W": z1 - z0}; mid = {"N": ((x0 + x1) / 2, z0), "S": ((x0 + x1) / 2, z1), "W": (x0, (z0 + z1) / 2), "E": (x1, (z0 + z1) / 2)}
        nb = {"S": "WE", "E": "SN", "N": "EW", "W": "NS"}
        for s in sides:
            E = In[s] + .1; prof = lambda e, E=In[s]: ye + H * ((1 - c) * (e / E) + c * (e / E) ** 2)
            ends = [("hip", In[n] / In[s]) if q is None else ("cut", q) for n, q in zip(nb[s], cut.get(s, (None, None)))]
            kw = dict(lift=lift, D=D, over=over, t=t)
            if s in bays:      # (a room under a gable comes through the roof here: its middle ends below that room's floor)
                hw, em = bays[s]; far, near = ("cut", L[s] / 2 + hw), ("cut", L[s] / 2 - hw)
                self.slope(fr, *mid[s], s, L[s], E, prof, ends[0], far, **kw); self.slope(fr, *mid[s], s, L[s], E, prof, far, ends[1], **kw); surf = self.slope(fr, *mid[s], s, L[s], em, prof, near, near, **kw)
            else: surf = self.slope(fr, *mid[s], s, L[s], E, prof, *ends, **kw)
            out[s] = (surf, Frame(*mid[s], SIDE[s]), prof, In[s], L[s])
        for h in hips.split():
            cx, cz = (x1 if "E" in h else x0), (z1 if "S" in h else z0); tx, tz = (X1 if "E" in h else X0), (Z1 if "S" in h else Z0)
            y = lambda k: ye + H * ((1 - c) * k + c * k * k) + lift * (1 - k)
            self.ridge(name, fr, [(cx + (tx - cx) * k, y(k) + .02, cz + (tz - cz) * k) for k in (.03, .2, .4, .6, .8, .97)], .3, .3, (0,), size=.8)
        return out

    def hipgable(self, fr, wall, over, ye, yr, g, axis="z", c=.3, lift=.35, ends=("gable", "gable"), D=2.2, shachi=True, name="top", t=.16, field="gable field", v=.38, rh=.55):
        """the hip-and-gable roof: `axis` the ridge's; `g` how far in from the eave the gable stands; `ends` first and last along the axis: "gable", "hip", ("cut", d)"""
        x0, x1, z0, z1 = wall[0] - over, wall[1] + over, wall[2] - over, wall[3] + over; alongz = axis == "z"
        W, L = (x1 - x0, z1 - z0) if alongz else (z1 - z0, x1 - x0); H = yr - ye; E = W / 2; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
        prof = lambda e: ye + H * ((1 - c) * (e / E) + c * (e / E) ** 2)
        en = lambda q: ("verge", g, v) if q == "gable" else ("hip", 1.0) if q == "hip" else q
        A, B = en(ends[0]), en(ends[1])      # (first = north or west)
        long = (("W", (x0, cz), A, B), ("E", (x1, cz), B, A)) if alongz else (("N", (cx, z0), B, A), ("S", (cx, z1), A, B))
        for s, m, a, b in long: self.slope(fr, *m, s, L, E, prof, a, b, lift=lift, D=D, over=over, t=t)
        P = (lambda u, l, y: (cx + u, y, cz + l)) if alongz else (lambda u, l, y: (cx + l, y, cz + u))
        reach = []
        for q, sg, s in ((ends[0], -1, "N" if alongz else "W"), (ends[1], 1, "S" if alongz else "E")):
            if isinstance(q, tuple): reach.append(sg * (L / 2 - q[1])); continue
            ge = g if q == "gable" else E; m = (cx, cz + sg * L / 2) if alongz else (cx + sg * L / 2, cz)
            self.slope(fr, *m, s, W, ge + .35 if q == "gable" else E, prof, ("hip", 1.0), ("hip", 1.0), lift=lift, D=D, over=over, t=t)
            for w in (-1, 1):
                ks = (.03, .25, .5, .75, 1); self.ridge(name + " hips", fr, [P(w * (W / 2 - ge * k), sg * (L / 2 - ge * k), prof(ge * k) + lift * (1 - k) ** 1 * (1 if k < 1 else 0) + .02) for k in ks], .3, .3, (0,), size=.8)
            if q == "hip": reach.append(sg * (L / 2 - E)); continue
            reach.append(sg * (L / 2 - g + v)); self.gable(fr.place(*(cx, 0, cz + sg * (L / 2 - g - .3)) if alongz else (cx + sg * (L / 2 - g - .3), 0, cz), SIDE[s]), E - g + .12, lambda u: prof(E - abs(u)) - t, .3 + v, prof(g) - .3, field, key=(name, g, E, ye, yr))
            for w in (-1, 1):
                ks = [g + (E - g) * k for k in (.02, .2, .45, .7, .96)]; self.ridge(name + " gable ridges", fr, [P(w * (E - e), sg * (L / 2 - g + v - .55), prof(e) + .03) for e in ks], .26, .26, (0,), size=.7)
        a, b = reach; self.ridge(name + " ridge", fr, [P(0, a, yr - .06), P(0, b, yr - .06)], .42, rh, tuple(i for i in (0, 1) if ends[i] == "gable" or ends[i] == "hip"), size=1.1)
        return prof, reach

    def gable(self, P, w, under, d, foot, field, key, n=8, bw=.36, lattice=None, pend=1.0):
        """a gable's face: the field set `d` back from the roof's edge, the white boards under the edge and the carved pendant. `under(u)`: the roof's soffit"""
        us = [w * (i / n * 2 - 1) for i in range(2 * n + 1) if i <= 2 * n]; us = [w * (i / n - 1) for i in range(2 * n + 1)]
        def face():
            top = [(u, max(under(u), foot + .01)) for u in us]; m = M3()
            if not lattice: return m.strip(top, [(u, foot) for u, _ in top], -.1, 0)
            lw, l0, l1 = lattice; cl = lambda u: max(-lw, min(lw, u))
            for a, b in ((-w, -lw), (lw, w)): q = [a + (b - a) * i / n for i in range(n + 1)]; m.strip([(u, max(under(u), foot + .01)) for u in q], [(u, foot) for u in q], -.1, 0)
            q = [-lw + 2 * lw * i / n for i in range(n + 1)]; m.strip([(u, under(u)) for u in q], [(u, l1) for u in q], -.1, 0); l0 > foot + .02 and m.strip([(u, l0) for u in q], [(u, foot) for u in q], -.1, 0)
            return m
        self.share(field, "gable fields", key, face, P)
        if field != "plaster": self.share("gable ribs", "gable lattice", key, lambda: _ribs(w, under, foot, lattice), P)
        def boards():
            m = M3()
            for sg in (-1, 1):
                q = [sg * w * i / 10 for i in range(11)]; f = lambda u: under(u) + .02
                m.strip([(u, f(u)) for u in q], [(u, f(u) - bw * (1 - .18 * abs(u) / w)) for u in q], d - .16, d - .06)
                m.strip([(u, f(u) + .0) for u in q], [(u, f(u) - bw * .36) for u in q], d - .1, d - .01)
            return m
        self.share("eaves", "barge boards", key, boards, P)
        def pendant():
            k = pend; y = under(0) - bw * .55; m = M3()
            half = [(0, .12), (.13, .1), (.3, -.1), (.4, -.12), (.36, -.26), (.22, -.24), (.2, -.38), (.1, -.5), (0, -.62)]; O = half + [(-a, b) for a, b in half[-2:0:-1]]
            m.rings([[(a * k, y + b * k, z) for a, b in O] for z in (d - .06, d + .02)])
            m.rings([[(.09 * k * math.cos(i * PI / 3), y - .02 * k + .09 * k * math.sin(i * PI / 3), z) for i in range(6)] for z in (d, d + .07)])
            return m
        self.share("eaves", "gable pendants", key, pendant, P)

    def dormer(self, fr, S, u0, w, yp, ef, key, kara=False, foot=None, field="gable field", c=.45, lattice=None, wall=.5, name="gable", t=.13, rh=.42, back=None):
        """a gable on a slope S = (surf, frame of its eave, prof, inset, length): middle u0 along the eave, half width w, ridge at yp, its edge ef in from the eave;
        `kara`: the undulating gable (its curve hollow at the feet, round at the crown)"""
        surf, sf, prof, E, _ = S; yf = foot if foot is not None else prof(ef) + .1; H = yp - yf; E = back or E
        def h(u):
            k = min(1.0, abs(u) / w)
            return yp - H * (.5 - .5 * math.cos(PI * min(1, k * 1.04))) if kara else yp - H * ((1 + c) * k - c * k * k)
        def reach(u):
            y = h(u) - .02
            if prof(E) <= y: return E + .1
            a, b = 0, E
            for _ in range(30): m = (a + b) / 2; a, b = (m, b) if prof(m) < y else (a, m)
            return max(b + .12, ef + .05)
        P = fr.place(*(lambda q: (q[0], 0, q[1]))(sf.pt(u0, 0)), sf.yaw); n = 12; us = [w * (i / n - 1) for i in range(2 * n + 1)]
        self.share("tiles", "gable roofs", key, lambda: M3().sheet([[(u, h(u), -(ef + (reach(u) - ef) * k)) for u in us] for k in (0, 1)], t), P)
        m = M3(); r = .075; e = ef + .1
        while e < reach(0) - .1:
            for sg in (-1, 1):
                q = [w * i / 8 for i in range(9)]; q = [u for u in q if reach(u) > e + .12 or u == 0]
                if len(q) < 2: continue
                edge = q[-1] == w
                m.rings([[(sg * u, h(u) + y, -e + z) for z, y in ((-r, -.03), (-r * .6, r * .95), (r * .6, r * .95), (r, -.03))] for u in q])
                if edge and kara: y = h(w) + .01; m.rings([[(sg * (w + k), y + .09 * math.sin(i * PI / 3), -e + .09 * math.cos(i * PI / 3)) for i in range(6)] for k in (.05, -.02)])
            e += PITCH
        self.share("rolls", "gable tiles", key, lambda: m, P)
        # the edge along the gable: a row of round tiles standing over the boards
        def edge():
            b = M3(); L = 0
            for sg in (-1, 1): b.bar([(sg * w * i / 10, h(w * i / 10) + .02, -ef - .02 - .14) for i in range(11)], RIDGE(.26, .2))
            N = int(w * 2 / .3)
            for i in range(N):
                u = w * ((i + .5) / N * 2 - 1); b.rings([[(u + .085 * math.cos(q * PI / 3), h(u) - .02 + .085 * math.sin(q * PI / 3), -ef + z) for q in range(6)] for z in (.06, -.02)])
            return b
        self.share("ridges", "gable edges", key, edge, P)
        f2 = Frame(*sf.pt(u0, 0), sf.yaw); f3 = Frame(*fr.pt(f2.X, f2.Z), fr.yaw + sf.yaw)
        self.ridge(name + " ridge", f3, [(0, yp - .04, -ef + .02), (0, yp - .04, -reach(0))], .36, rh, (0,), size=1.0)
        self.gable(fr.place(*(lambda q: (q[0], 0, q[1]))(sf.pt(u0, -(ef + wall))), sf.yaw), w - .1, lambda u: h(u) - t, wall, (foot - .4 if foot else prof(ef + wall) - .15), field, key, lattice=lattice, bw=.4 if not kara else .3, pend=1.15 if not kara else .8)
        return h, reach


class S2:
    """a Solid's part as a Mesh (so that shared pieces are all alike)"""
    def __init__(self, S): p = S.part(); self.V = [tuple(p["verts"][i:i + 3]) for i in range(0, len(p["verts"]), 3)]; self.F = [tuple(p["faces"][i:i + 3]) for i in range(0, len(p["faces"]), 3)]

    def part(self, **kw): return Mesh.part(self, **kw)


def _ribs(w, under, foot, lattice):
    m = M3(); s = .3; k = int(w / s)
    for i in range(-k, k + 1):
        u = i * s; top = under(u) - .1
        if top > foot + .25 and not (lattice and abs(u) < lattice[0] and False): m.box(u, .02, .05, .05, foot, top)
    y = foot + .3
    while y < under(0) - .4:
        a = w
        while a > .1 and under(a) - .1 < y: a -= .05
        m.box(0, .015, 2 * a, .035, y, y + .05); y += .3
    return m


def shachi(k=1.0, mouth=.12):
    """head down on the ridge, the body arching up to a spread tail; looks along -z (into the ridge's middle)"""
    m = M3(); P = [(0, .12, .3, .18), (.16, .34, .28, .24), (.42, .46, .25, .24), (.72, .44, .2, .2), (1.0, .32, .14, .15), (1.22, .2, .08, .09)]
    m.rings([[(math.cos(a * PI / 4) * w * k, (y + math.sin(a * PI / 4) * d * .55) * k, (-z + .3 - math.sin(a * PI / 4) * d) * k) for a in range(8)] for y, z, w, d in P])
    m.box(0, .02 * k, .42 * k, .34 * k, 0, mouth * k); m.box(0, -.14 * k, .34 * k, .4 * k, (.14 + mouth) * k, (.34 + mouth) * k, .8)
    for s in (-1, 1):
        m.rings([[(s * (.18 + .3 * u) * k, (y + v) * k, (z + w) * k) for v, w in ((-.02, -.08), (.04, .1), (-.06, .16))] for u, y, z in ((-.2, .3, -.05), (.75, .6, .0))])
        m.rings([[(s * x * k + d, y * k, z * k) for x, y, z in ((0, 1.12, .08), (.34, 1.62, .22), (.12, 1.5, .1), (0, 1.75, .04))] for d in (-.03, .03)])
        m.box(s * .13 * k, -.3 * k, .07 * k, .07 * k, (.3 + mouth) * k, (.4 + mouth) * k)
    for (y, z, w, d), (y1, z1, w1, d1) in zip(P[1:], P[2:]):      # (the spines down its back)
        for q in (.1, .6): b, c = y + (y1 - y) * q, -(z + (z1 - z) * q) + .3 - (d + (d1 - d) * q) * .85; m.rings([[(t, (b + u) * k, (c + v) * k) for u, v in ((0, .06), (.16, -.13), (.17, .06))] for t in (-.02, .02)])
    return m
