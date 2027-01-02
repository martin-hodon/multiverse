"""castlefit.py -- WHAT MAKES A CASTLE OR A FORT FINISHED (2027-01-01), for stronghold.Hold: doors in the houses and leaves, portcullis and drawbridge in the gates, dressed
corners, chimneys and dormers on the roofs, painted shutters; wells, guns, sentry boxes, flags, powder houses, ravelin guards, carved gate fronts; gardens, pools and grown trees.

Places are (x, z) of the survey's frame, heights the asset's. What a house gets by itself (`K.fit` says what, a block's `fit` for one house): see FIT. (a library)"""
import math, random
import setting
from castlekit import PI
from geom import area2, inside_pt
from curtain import offset
from kit import FLAT, ROUND, r4
from massing import edges, fine, line_dist, seg_dist
from meshkit import Mesh

FIT = dict(doors=True, quoins=False, stacks=9.0, dormers=0.0, shutters=None)      # stacks, dormers: one every so many metres of a long side (0: none); shutters: (colour, colour)
unit = lambda a, b: ((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b))

setting.LEAF.setdefault("lawn", "lawn"); setting.STONES.update({"gravel": ["#cdbd9c", "#bfae8c", "#d9cbad", "#a8987a"], "parade": ["#b7ab92", "#a99d84", "#c5b9a0", "#8f846d"], "flags": ["#c4b08f", "#b5a180", "#d3c09f", "#9a8768"]})


class Fit:
    # ---- frames
    def A(self, name, part, about=None): return self.D.add(name, part, about)                  # (setting.py's way of adding)
    def q(self, P): return [self.m(*p) for p in P]
    def yaw(self, n):
        """the turn that makes a part's +z look along n"""
        a, b = self.m(0, 0), self.m(*n); return math.atan2(b[0] - a[0], b[1] - a[1])
    def spot(self, p, y, n=(0, 1)): return [*map(r4, self.m(*p)[:1]), r4(y), r4(self.m(*p)[1]), r4(self.yaw(n))]
    def outward(self, P, j):
        """side j of an outline: its ends, its way, its way out, its length"""
        a, b = P[j], P[(j + 1) % len(P)]; L = math.dist(a, b); e = unit(a, b); s = 1 if area2(P) < 0 else -1; return a, b, e, (-e[1] * s, e[0] * s), L

    # ---- the houses
    def fit_doors(self):
        """a door where the ground outside lies at a house's floor (or steps lead up to it), on the side nearest to a way"""
        for n, h in self.H.items():
            f = {**self.fit, **self.own.get(n, {})}
            if not f["doors"] or h["doors"] or h["hall"] or h["st"][0] < 2.7: continue
            C = []
            for j in range(len(h["P"])):
                a, b, e, o, L = self.outward(h["P"], j)
                if L < 1.5: continue
                c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); p = (c[0] + o[0] * 1.3, c[1] + o[1] * 1.3); g = self.G(*p); d = h["y0"] - g
                if -.3 < d < 1.7 and not self._taken(n, p, h["y0"] + 1) and not any(line_dist(p, l) < .9 for w in self.wards for l in w["L"]): C.append((self.near_road(p)[0] - min(L, 12) * .4, j, d))
            if not C: continue
            _, j, d = min(C); a, b, e, o, L = self.outward(h["P"], j); k = max(1, round(L / 22)); w = min(1.3 if L > 7 else 1.05, L - .5); hh = min(2.35, h["st"][0] - .4)
            for i in range(k):
                u = L * (i + .5) / k; c = (a[0] + e[0] * u, a[1] + e[1] * u); h["doors"].append((c, w, hh, FLAT, None))
                if d > .12:
                    m = math.ceil(d / .18); M = Mesh(); [M.box(0, .3 * (m - s) / 2, w + .9, .3 * (m - s), 0 if not s else d * s / m - .02, d * (s + 1) / m) for s in range(m)]
                    self.add(f"{n} steps" + (f" {i + 1}" if i else ""), M.part(at=[self.spot(c, h["y0"] - d, o)], walked=True), None, "dressed")

    def _shut_door(self, name, c, n, e, w, hh, y):
        """a shut door: a dressed frame with a keystone, boards, iron straps and ring"""
        k = sum(p.startswith(f"{name} door") and p.endswith("frame") for p in self.D.parts) + 1; x, z = self.m(c[0] + n[0] * .02, c[1] + n[1] * .02); at = [[r4(x), r4(y), r4(z), r4(self.yaw(n))]]; M = Mesh()
        for s in (-1, 1): M.box(s * (w / 2 + .14), 0, .28, .34, 0, hh + .02).box(s * (w / 2 + .14), 0, .36, .42, 0, .3)
        M.box(0, 0, w + .7, .38, hh, hh + .3).box(0, 0, .3, .46, hh - .05, hh + .42); self.add(f"{name} door {k} frame", M.part(at=at), None, "dressed")
        m = max(3, round(w / .24)); B = Mesh(); [B.box(w * ((i + .5) / m - .5), .02, w / m - .025, .14, 0, hh) for i in range(m)]; self.add(f"{name} door {k}", B.part(at=at), None, "timber")
        I = Mesh(); [I.box(-.06, .1, w - .14, .03, hh * v, hh * v + .07) for v in (.2, .78)]; I.box(w * .3, .11, .1, .05, hh * .45, hh * .45 + .1); self.add(f"{name} door {k} iron", I.part(at=at), None, "iron")

    def dress(self, n, h):
        """what a house carries once it stands"""
        f = {**self.fit, **self.own.get(n, {})}; P = h["P"]; kind, *a = h["roof"]; S = [self.outward(P, j) for j in range(len(P))]; free = lambda c, o, y: not self._taken(n, (c[0] + o[0] * .8, c[1] + o[1] * .8), y)
        if f["quoins"] and len(P) < 11: self.quoins(n, P, h["y0"], h["top"] - .35)
        if f["shutters"]: self.shutters(n, h, f["shutters"])
        if kind not in ("hip", "gable") or not a[0] or a[0] > 64 or len(P) > 12: return
        t = math.tan(math.radians(a[0])); y0 = h["top"] + (min(.22, h["over"]) * t if kind == "hip" and h["courses"] and len(a) < 2 else 0); long = sorted(S, key=lambda s: -s[4])[:2] if len(P) == 4 else [s for s in S if s[4] > 7]
        up = lambda p: y0 + t * (poly_dist_in(p, P) if kind == "hip" else min(seg_dist(p, *s[:2]) for s in long)); ridge = max([up((s[0][0] + s[2][0] * s[4] / 2 - s[3][0] * d, s[0][1] + s[2][1] * s[4] / 2 - s[3][1] * d)) for s in S for d in (1, 2, 3, 4, 5, 6) if inside_pt((s[0][0] + s[2][0] * s[4] / 2 - s[3][0] * d, s[0][1] + s[2][1] * s[4] / 2 - s[3][1] * d), P)] + [y0])
        C, R = [], []
        for i, (p, _, e, o, L) in enumerate(long):
            at = lambda u, d: (p[0] + e[0] * u - o[0] * d, p[1] + e[1] * u - o[1] * d)
            if f["stacks"] and (i % 2 == 0 or len(P) > 4) and L > 6.5 and h["st"][0] < 7:
                for k in range(m := max(1, int(L / f["stacks"]))):
                    c = at(L * (k + .5 + (.22 if k % 2 else -.18)) / m, min(3.0, (ridge - y0) / t * .7))
                    if inside_pt(c, P) and up(c) > y0 + .4: C.append((c, up(c), o))
            if f["dormers"] and L > 6 and ridge - y0 > 3.2:
                for k in range(m := max(1, int((L - 3) / f["dormers"]))):
                    c = at(1.5 + (L - 3) * (k + .5) / m, .75)
                    if free(at(1.5 + (L - 3) * (k + .5) / m, 0), o, h["top"] + .2): R.append((c, y0 + .75 * t, o))
        if C:
            top = max(ridge + .9, max(c[1] for c in C) + 1.6); M, N = Mesh(), Mesh()
            for c, y, o in C: q = self.m(*c); M.box(q[0], q[1], .95, .7, y - .7, top); N.box(q[0], q[1], 1.15, .9, top - .12, top + .1).box(q[0] - .22, q[1], .26, .26, top + .1, top + .5, .8).box(q[0] + .22, q[1], .26, .26, top + .1, top + .5, .8)
            self.add(f"{n} chimneys", M.part(), None, self.stack); self.add(f"{n} chimney heads", N.part(), None, "pot")
        if R:
            w, hh = .62, 1.25; D, G, T = Mesh(), Mesh(), Mesh(); b = -(hh + .1) / t - .1; rb = -(hh + w * 1.05) / t - .15; at = [self.spot(c, y, o) for c, y, o in R]
            for s in (-1, 1): D.rings([[(s * w, -.25, .02), (s * w, hh, .02), (s * w, hh, b)], [(s * (w - .12), -.25, .02), (s * (w - .12), hh, .02), (s * (w - .12), hh, b)]]); T.rings([[(s * (w + .2), hh - .2, v), (0, hh + w * 1.05, v), (0, hh + w * 1.05 + .12, v), (s * (w + .2), hh - .06, v)] for v in (.2, rb)])
            D.box(0, -.03, 2 * w - .1, .1, -.25, .12).rings([[(-w, hh - .02, v), (w, hh - .02, v), (0, hh + w, v)] for v in (-.08, .02)]); G.box(0, -.06, 2 * w - .22, .06, .1, hh); F = Mesh().box(0, -.01, .07, .08, .1, hh); F.box(0, -.01, 2 * w - .2, .08, .68, .75)
            self.add(f"{n} dormers", D.part(at=at), None, h["role"]); self.add(f"{n} dormer roofs", T.part(at=at, cantilever=2), None, "roof"); self.add(f"{n} dormer panes", G.part(at=at), None, "pane"); self.add(f"{n} dormer bars", F.part(at=at), None, "sash")

    def quoins(self, name, P, y0, y1, step=.56, role="dressed"):
        """dressed corner stones, long and short by turns"""
        M = Mesh(); P = P if area2(P) < 0 else P[::-1]; n = len(P)
        for i, p in enumerate(P):
            u, v = unit(p, P[i - 1]), unit(p, P[(i + 1) % n]); c = u[0] * v[0] + u[1] * v[1]
            if abs(c) > .55 or not inside_pt((p[0] + (u[0] + v[0]) * .2, p[1] + (u[1] + v[1]) * .2), P): continue
            s = .05 / math.sqrt(1 - c * c); o = (p[0] - (u[0] + v[0]) * s, p[1] - (u[1] + v[1]) * s)
            for k in range(int((y1 - y0) / step)):
                a, b = (.78, .46) if k % 2 else (.46, .78); M.rings([[(self.m(*q)[0], y, self.m(*q)[1]) for q in (o, (o[0] + u[0] * a, o[1] + u[1] * a), (o[0] + u[0] * a + v[0] * b, o[1] + u[1] * a + v[1] * b), (o[0] + v[0] * b, o[1] + v[1] * b))] for y in (y0 + k * step, y0 + (k + 1) * step - .03)])
        if M.V: self.add(f"{name} quoins", M.part(), None, role)

    def openings(self, name):
        """a house's windows: (place, height, way out, width, height of the opening)"""
        d = self.D.parts[name]; G = [tuple(p) for p in d["plan"]["points"]]; n = len(G)
        for i, tiers in d["faces"].items():
            a, b = G[int(i)], G[(int(i) + 1) % n]; L = math.dist(a, b); e = unit(a, b); o = (e[1], -e[0]); o = o if not inside_pt(((a[0] + b[0]) / 2 + o[0] * .1, (a[1] + b[1]) / 2 + o[1] * .1), G) else (-o[0], -o[1]); y = d["at"][0][1]
            for t in tiers:
                for w in t["openings"]:
                    yield (a[0] + e[0] * (L / 2 + w["at"]), a[1] + e[1] * (L / 2 + w["at"])), y + w["sill"], o, w["width"], w["springing"] - w["sill"], w
                y += t.get("h", 0)

    def shutters(self, name, h, colours):
        """painted shutters, open on both sides of the windows, in two colours, a flash across them"""
        A, B = Mesh(), Mesh()
        for p, y, o, w, hh, k in self.openings(name):
            if w < .8 or w > 1.5 or not k.get("glass") or k["head"]["profile"] != "flat": continue
            a = math.atan2(o[0], o[1]); c, s = math.cos(a), math.sin(a); t = lambda q: (p[0] + q[0] * c + q[2] * s, y + q[1], p[1] - q[0] * s + q[2] * c)
            for g in (-1, 1):
                x0 = g * (w / 2 + .2); x1 = x0 + g * w / 2; A.rings([[t((x, v, z)) for x, v in ((x0, 0), (x1, 0), (x1, hh), (x0, hh))] for z in (.02, .1)]); B.rings([[t((x, v, z)) for x, v in ((x0, hh * .2), (x1, hh * .2), (x1, hh * .8), (x0, hh * .8))[::2] + ((x0, hh * .8),)] for z in (.06, .115)])
        if A.V: self.add(f"{name} shutters", A.part(), None, "shutter"); self.add(f"{name} shutter flashes", B.part(), None, "shutter 2")

    # ---- the gates
    def gate(self, name, q, y, w, h, *a, leaves=True, bars=True, **k):
        """massing's gate tower, with two leaves in its outer arch and a portcullis drawn up behind it"""
        super().gate(name, q, y, w, h, *a, **k); k.get("roof", ("hip",))[0] == "flat" and self.alt.setdefault(self.flat, []).append(f"{name} roof"); r = [.5 - w / 2 / math.dist(q[0], q[1]), .5 - w / 2 / math.dist(q[2], q[3])]; mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        I, O = [mix(q[0], q[1], v) for v in (r[0], 1 - r[0])], [mix(q[3], q[2], v) for v in (r[1], 1 - r[1])]; D = math.dist(mix(*I, .5), mix(*O, .5)); cut = lambda d: [mix(i, o, d / D) for i, o in zip(I, O)]
        if leaves: self.door(*cut(.92), 0, y + .06, r4(w - .3), r4(h - .25), "castle", 2)
        if bars and D > 3.4: self.portcullis(f"{name} portcullis", *cut(1.5), y + h - .15, r4(1.25 + max(0, (k.get("yout") or y) - y)))
    def leaves(self, c, n, y, w, h, style="castle"):
        """two leaves hung in an arch at c, the way through it along n"""
        u = (-n[1] * w / 2, n[0] * w / 2); self.door((c[0] - u[0], c[1] - u[1]), (c[0] + u[0], c[1] + u[1]), 0, y, r4(w), r4(h), style, 2)
    def drawbridge(self, name, front, y, w=3.4, l=4.4, high=5.2, about="the drawbridge, let down on its chains"):
        """a leaf of planks let down from the gate's `front` (a, b: the jambs' feet, the outside on the side away from the court), chains to the slots over the arch"""
        (a, b), n = front; c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); at = [self.spot(c, y, n)]; M, I = Mesh(), Mesh(); k = round(l / .3)
        for i in range(k): M.box(0, l * (i + .5) / k, w, l / k - .03, .0, .14)
        for s in (-1, 1): M.box(s * (w / 2 - .15), l / 2, .2, l, .13, .26); I.rings([[(s * (w / 2 - .1) + u, y + v, z) for u, v in ((-.02, -.025), (.02, -.025), (.02, .025), (-.02, .025))] for y, z in ((.2, l * .93), (high, .1))])
        self.add(name, M.part(at=at, walked=True), about, "timber"); self.add(f"{name} chains", I.part(at=at, cantilever=True), None, "iron")
    def front(self, name, c, n, y, w=3.4, h=4.0, wide=11.0, high=None, arms=True, about=None):
        """a carved front set before a gate's arch, looking along n: rusticated piers and pilasters, an entablature, a pediment with the arms in it"""
        H = high or h + 1.1; at = [self.spot(c, y, n)]; M, R = Mesh(), Mesh(); X = [w / 2 + .75, wide / 2 - .6]
        for s in (-1, 1):
            for x in X: M.box(s * x, .25, 1.2, .5, 0, .5).box(s * x, .22, .86, .44, .5, H - .35).box(s * x, .28, 1.14, .56, H - .35, H)
            k = int((H - .2) / .5); [R.box(s * (X[0] + X[1]) / 2, .1, X[1] - X[0] - .9, .2, .5 * j + .03, .5 * j + .47) for j in range(k)]
        r = w / 2; n_ = 11
        for j in range(n_): t0, t1 = (PI * (j + d) / n_ for d in (.04, .96)); big = .78 if j == n_ // 2 else .55; M.rings([[(math.cos(t) * q * 1.0, h - r + math.sin(t) * q, z) for t, q in ((t0, r - .03), (t1, r - .03), (t1, r + big), (t0, r + big))] for z in (.0, .3 if big < .6 else .42)])
        W = wide / 2 + .1; M.box(0, .3, 2 * W, .6, H, H + .35).box(0, .25, 2 * W - .1, .5, H + .35, H + .85).box(0, .4, 2 * W + .5, .8, H + .85, H + 1.1); p = W * .42
        M.rings([[(-W - .2, H + 1.1, z), (W + .2, H + 1.1, z), (0, H + 1.1 + p, z)] for z in (0, .35)]); [M.rings([[(s * (W + .25), H + 1.1, z), (s * (W + .25), H + 1.35, z), (0, H + 1.4 + p, z), (0, H + 1.1 + p, z)] for z in (0, .75)]) for s in (-1, 1)]
        self.add(name, M.part(at=at), about, "dressed"); self.add(f"{name} ashlars", R.part(at=at), None, "dressed")
        if arms: S = Mesh(); v = H + 1.1 + p * .42; S.plate([(-.62, .7), (.62, .7), (.62, -.1), (.36, -.55), (0, -.85), (-.36, -.55), (-.62, -.1)], .34, .5, 0, v); S.box(0, .42, .9, .2, v + .74, v + .84).box(0, .42, .7, .18, v + .84, v + 1.05); self.add(f"{name} arms", S.part(at=at), "the arms over the gate", "arms")

    # ---- the walls of a fort
    def cordon(self, name, lines, level, inside, about=None):
        """the round course of stone under a rampart's breastwork, along lines (closed when their ends meet)"""
        M = Mesh()
        for l in lines:
            whole = math.dist(l[0], l[-1]) < .01 or len(lines) == 1; P = fine([(*p, 0) for p in l + (l[:1] if whole and math.dist(l[0], l[-1]) > .01 else [])], 6); P = [q[:2] for q in P][:-1 if whole else None]; k = .26 if inside_pt(offset(P, -.5, whole)[len(P) // 2], inside) else -.26
            R = [[(*self.m(*c), level(*p) + y) for c, y in ((p, -.5), (a, -.44), (b, -.28), (a, -.12), (p, -.06))] for p, a, b in zip(P, offset(P, k * .75, whole), offset(P, k, whole))]; M.rings([[(x, y, z) for x, z, y in r] for r in R], loop=whole)
        self.add(name, M.part(), about, "dressed")
    def scarp(self, name, lines, level, inside, batter=.1, foot=1.9, step=.62, skip=()):
        """what a rampart's face has besides its stones: a foot of bigger, darker blocks standing out from the ground, and quoins, long and short, on the salients"""
        F, Q = Mesh(), Mesh()
        for l in lines:
            whole = math.dist(l[0], l[-1]) < .01; P = [q[:2] for q in fine([(*p, 0) for p in l], 5)]; P = P[:-1] if whole else P; s = -1 if inside_pt(offset(P, -.5, whole)[len(P) // 2], inside) else 1; s = -s
            low = [min(self.G(*c) for c in (a, b)) for a, b in zip(offset(P, s * .9, whole), offset(P, s * 2.2, whole))]; lean = lambda i, y: batter * max(0, level(*P[i]) - y); O = lambda k: offset(P, s * k, whole); far = O(1.0); at = lambda i, k: (P[i][0] + (far[i][0] - P[i][0]) * k, P[i][1] + (far[i][1] - P[i][1]) * k)
            R = [[(*self.m(*at(i, lean(i, y) + d)), y) for y, d in ((g - 1.2, -.3), (g - 1.2, .16), (g + foot - .14, .16), (g + foot, .02), (g + foot, -.3))] for i, g in enumerate(low)]; F.rings([[(x, y, z) for x, z, y in r] for r in R], loop=whole, **({} if whole else {"caps": True}))
        for p, o, sides in self.tips(inside, 128, 6):
            if any(math.dist(p, c) < 5 for c in skip): continue
            top = level(*p) - .5; g = min(self.G(p[0] + o[0] * k, p[1] + o[1] * k) for k in (1.2, 3)) - .4; (e, n, _), (f, m, _) = sides; c = 1 + n[0] * m[0] + n[1] * m[1]; w = ((n[0] + m[0]) / c, (n[1] + m[1]) / c)      # (the way out of the corner that keeps both faces a metre off)
            for k in range(int((top - g) / step)):
                y = g + k * step; a, b = (1.5, .85) if k % 2 else (.85, 1.5); r = []
                for v in (y, y + step - .04):
                    d = batter * (level(*p) - v) + .07; q = (p[0] + w[0] * d, p[1] + w[1] * d); r.append([(self.m(*c_)[0], v, self.m(*c_)[1]) for c_ in (q, (q[0] + e[0] * a, q[1] + e[1] * a), (q[0] + e[0] * a - n[0] * .3, q[1] + e[1] * a - n[1] * .3), (q[0] - w[0] * .3, q[1] - w[1] * .3), (q[0] + f[0] * b - m[0] * .3, q[1] + f[1] * b - m[1] * .3), (q[0] + f[0] * b, q[1] + f[1] * b))])
                Q.rings(r)
        self.add(f"{name} foot", F.part(), None, "foot"); Q.V and self.add(f"{name} quoins", Q.part(), None, "quoin")
    def remains(self, name, lines, level, inside, batter=.1, share=.85, seed=2, about="what the weather has left of the plaster on the coral stone"):
        """patches of old plaster on a rampart's face, ragged sheets a finger thick"""
        R, M = random.Random(seed), Mesh()
        for l in lines:
            for a, b in zip(l, l[1:]):
                L = math.dist(a, b)
                if L < 5: continue
                e = unit(a, b); n = (e[1], -e[0]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); n = (-n[0], -n[1]) if inside_pt((m[0] + n[0] * .5, m[1] + n[1] * .5), inside) else n; u = 2.5
                while u < L - 2:
                    w = R.uniform(2, min(8, L / 3)); p = (a[0] + e[0] * u, a[1] + e[1] * u); top = level(*p); low = self.G(p[0] + n[0] * 2, p[1] + n[1] * 2) + 2; u += w * .8
                    if top - low < 3 or u > L - 1 or R.random() > share: continue
                    c, h = R.uniform(low + 1.5, top - 1.6), R.uniform(1.2, 3.4); K = 14; ring = [(w * .55 * math.cos(2 * PI * k / K) * R.uniform(.62, 1.1), max(low, min(top - .7, c + h * math.sin(2 * PI * k / K) * R.uniform(.55, 1.15)))) for k in range(K)]
                    pt = lambda s, y, d: (self.m(p[0] + e[0] * s + n[0] * (batter * (top - y) + d), 0)[0], y, self.m(0, p[1] + e[1] * s + n[1] * (batter * (top - y) + d))[1]); M.rings([[pt(s, y, d) for s, y in ring] for d in (-.08, .035)])
        self.add(name, M.part(), about, "remains")
    def tips(self, P, below=112, side=9):
        """the sharp outer corners of a fort: (place, way out, the two sides' (way along, way out, length))"""
        s = 1 if area2(P) < 0 else -1; n = len(P)
        for i, p in enumerate(P):
            a, b = P[i - 1], P[(i + 1) % n]; u, v = unit(p, a), unit(p, b); c = u[0] * v[0] + u[1] * v[1]
            if c < math.cos(math.radians(below)) or min(math.dist(p, a), math.dist(p, b)) < side or not inside_pt((p[0] + (u[0] + v[0]) * .3, p[1] + (u[1] + v[1]) * .3), P): continue
            l = math.hypot(u[0] + v[0], u[1] + v[1]); yield p, (-(u[0] + v[0]) / l, -(u[1] + v[1]) / l), [(u, (u[1] * s, -u[0] * s), math.dist(p, a)), (v, (-v[1] * s, v[0] * s), math.dist(p, b))]
    def battery(self, name, P, level, step=5.5, at=(2, 4), back=2.4, kind="weapons/field-cannon", about=None, clear=()):
        """guns behind the embrasures beside a fort's sharp corners (rampart()'s `guns` = step)"""
        L = []
        for p, _, sides in self.tips(P):
            for e, o, l in sides:
                k = max(1, round(l / 9)); k *= max(1, round(l / k / step)); g = l / k
                for i in at:
                    if 4 < i * g < l - 5: q = (p[0] + e[0] * i * g - o[0] * back, p[1] + e[1] * i * g - o[1] * back); inside_pt(q, P) and sorted(line_dist(q, s) for s in zip(P, P[1:] + P[:1]))[1] > 5.6 and not any(math.dist(q, c) < 12 for c in clear) and not any(math.dist(q, g[:2]) < 5.5 for g in L) and L.append((*q, o, level(*q) + .05))
        if L: self.guns(name, L, kind, about)
    def arcade(self, name, a, b, y, h=4.2, deep=3.2, bay=3.8, rail=1.0, about=None, role="stone"):
        """a walk of round arches before a house's side a -> b (the house on the left), a terrace with a parapet over it"""
        L = math.dist(a, b); e = unit(a, b); o = (-e[1], e[0]); o = (-o[0], -o[1]) if self._taken("", ((a[0] + b[0]) / 2 + o[0], (a[1] + b[1]) / 2 + o[1]), y + 1) else o; p = lambda u, v: (a[0] + e[0] * u + o[0] * v, a[1] + e[1] * u + o[1] * v); n = max(1, round(L / bay)); w = L / n - .9
        self.wall(f"{name} arches", p(0, deep), p(L, deep), .6, y - .4, y + h, [dict(at=r4(L * ((i + .5) / n - .5)), width=r4(w), sill=.4, springing=r4(.4 + h - .7 - w / 2), head=ROUND, glass=False) for i in range(n)], about, role); self.mass(f"{name} terrace", [p(-.1, 0), p(L + .1, 0), p(L + .1, deep + .5), p(-.1, deep + .5)], y + h - .02, y + h + .28, None, "dressed"); self.parapet(f"{name} parapet", [(*p(0, deep + .2), y + h + .2), (*p(L, deep + .2), y + h + .2)], rail, .35, False, foot=lambda x, z: y + h + .2, role=role)

    # ---- what stands in the courts
    def well(self, x, z, y=None, r=1.1, roof=True, about="the well, its windlass under a little roof", name="well"):
        y = self.G(x, z) if y is None else y; at = [self.spot((x, z), y)]; self.add(f"{name} kerb", Mesh().rings([[((r if o else r - .32) * math.sin(2 * PI * k / 14), v, (r if o else r - .32) * math.cos(2 * PI * k / 14)) for k in range(14)] for o, v in ((1, -.5), (1, .85), (1, .95), (0, .95), (0, -.5))], loop=True).part(at=at), about, "dressed"); self.add(f"{name} shaft", Mesh().lathe([(r - .33, .02), (r - .33, .2)], 14).part(at=at), None, "dark")
        if not roof: return
        M = Mesh(); [M.box(s * (r + .2), t * (r * .75), .18, .18, -.1, 2.9) for s in (-1, 1) for t in (-1, 1)]; [M.box(s * (r + .2), 0, .2, 1.5 * r + .5, 2.8, 3.0).box(s * (r + .2), 0, .14, 1.5 * r, 1.45, 1.57) for s in (-1, 1)]; M.box(0, 0, 2 * r + .5, .16, 1.57, 1.73); self.add(f"{name} posts", M.part(at=at), None, "timber"); R = r + .75; self.add(f"{name} roof", Mesh().lathe([(R * 1.41, 2.95), (R * 1.41, 3.05), (.05, 3.05 + R * 1.1)], 4).part(at=at), None, "roof")
    def guns(self, name, places, kind="weapons/field-cannon", about=None):
        """guns at (x, z, way out[, y])"""
        L = []
        for x, z, n, *y in places: q = self.m(x, z); a = self.yaw(n) - PI / 2; L.append([r4(q[0]), r4(y[0] if y else self.G(x, z)), r4(q[1]), r4(a)])
        self.D.add(name, {"type": "item", "item": f"items/{kind}", "at": L}, about)
    def garitas(self, name, places, r=1.05, h=2.5, role="dressed", cap="dome", about="the sentry boxes of stone on the points of the bastions"):
        """stone sentry boxes corbelled out at (x, z, y of the walk, way out): a shaft with slits, a ribbed cap, a ball"""
        M, S = Mesh(), Mesh(); M.lathe([(.12, -2.6), (r * .55, -1.9), (r * .6, -1.75), (r * .95, -.7), (r + .12, -.55), (r + .12, -.3), (r, -.25), (r, h), (r + .2, h + .05), (r + .2, h + .28), *([(r + .02, h + .3), (r * .92, h + .75), (r * .62, h + 1.15), (.16, h + 1.4)] if cap == "dome" else [(.16, h + 1.9)]), (.1, h + (1.6 if cap == "dome" else 2.1)), (.2, h + (1.8 if cap == "dome" else 2.3)), (.02, h + (2.05 if cap == "dome" else 2.55))], 10)
        [S.box(math.sin(a) * r * .97, math.cos(a) * r * .97, .2, .2, 1.1, 1.8) for a in (-1.1, 0, 1.1)]; at = [self.spot((x + n[0] * .2, z + n[1] * .2), y, n) for x, z, y, n in places]
        self.add(name, M.part(at=at), about, role); self.add(f"{name} slits", S.part(at=at), None, "dark")
    def seats(self, name, places):
        """benches of oak on stone feet at (x, z, way out)"""
        M, F = Mesh(), Mesh(); [M.box(0, -.2 + .15 * k, 1.9, .12, .42, .48) for k in range(3)]; M.box(0, -.3, 1.9, .05, .6, .78); [F.box(s * .7, -.1, .14, .5, -.1, .42).box(s * .7, -.34, .1, .08, .42, .8) for s in (-1, 1)]; at = [self.spot((x, z), self.G(x, z) + .05, n) for x, z, n in places]; self.add(name, M.part(at=at), "benches", "timber"); self.add(f"{name} feet", F.part(at=at), None, "dressed")
    def avenues(self, name, species, h, every=11.0, off=1.9, least=40.0, room=12.0, about=None):
        """trees in rows on both sides of the mapped streets in the first ward, clear of houses, of other ways and of the ramparts"""
        P = self.wards[0]["P"]; L = self.lanes(P); T = []; clear = lambda q: inside_pt(q, P) and line_dist(q, P + P[:1]) > room and all(line_dist(q, l) > w / 2 + off - .3 for l, w in L) and self.near_road(q)[0] > 2.5 and all(not inside_pt(q, o["P"]) and line_dist(q, o["P"] + o["P"][:1]) > 4 for o in self.H.values()) and min([math.dist(q, t) for t in T] + [99]) > every * .75
        for l, w in L:
            if sum(math.dist(a, b) for a, b in zip(l, l[1:])) < least: continue
            for x, z, _ in [q for s in (-1, 1) for q in setting.along(offset(l, s * (w / 2 + off), False), every)]:
                if clear((x, z)): T.append((x, z))
        if T: self.trees(name, species, h, T, about)
    def flag(self, name, x, z, y=None, h=11.0, cloth=("#b03030",), about=None): q = self.m(x, z); setting.flags(self, name, [q], h, cloth, self.G(x, z) if y is None else y, about)
    def powder(self, name, c, e, l=12.0, w=7.0, h=3.4, y=None, role="dressed", wall=5.0, tint=None, about="THE POWDER HOUSE: a thick vault under a pitched roof, buttresses, slits that turn in the wall, a wall round it"):
        """a powder house, its length along e, in a yard of its own"""
        y = self.G(*c) if y is None else y; f = (-e[1], e[0]); p = lambda u, v: (c[0] + e[0] * u + f[0] * v, c[1] + e[1] * u + f[1] * v); P = [p(-l / 2, -w / 2), p(l / 2, -w / 2), p(l / 2, w / 2), p(-l / 2, w / 2)]
        self.own[name] = dict(stacks=0, dormers=0, doors=False, quoins=True); self.house(name, P, y, [h], [None], foot=1.5, t=1.4, roof=("gable", 44), doors=[(p(-l / 2, 0), 1.2, 2.2, FLAT, None)], about=about); M = Mesh(); n = max(2, round(l / 4)); tint and self.alt.setdefault(tint, []).append(f"{name} roof")
        for s in (-1, 1):
            for i in range(n + 1): u = (l - 1.2) * (i / n - .5); q = [self.m(*p(u + a, s * (w / 2 + b))) for a, b in ((-.5, -.1), (.5, -.1), (.5, 1.0), (-.5, 1.0))]; q2 = [self.m(*p(u + a, s * (w / 2 + b))) for a, b in ((-.5, -.1), (.5, -.1), (.5, .25), (-.5, .25))]; M.rings([[(x, v, z) for x, z in r] for r, v in ((q, y - 1), (q, y + h * .55), (q2, y + h * .92))])
        self.add(f"{name} buttresses", M.part(), None, "stone")
        if wall:
            a, b = l / 2 + wall, w / 2 + wall; self.parapet(f"{name} yard wall", [(*p(u, v), y) for u, v in ((-a, -1.1), (-a, -b), (a, -b), (a, b), (-a, b), (-a, 1.1))], 2.6, .5, merlons=False, role="stone"); self.door(p(-a, -1.1), p(-a, 1.1), 0, y + .02, 2.1, 2.4, "plain", 2)

    def clock(self, name, c, n, y, r=.9, about="the clock"):
        """a dial on a wall at c, looking along n: a pale disc in a dark ring, hours and hands"""
        at = [self.spot(c, y, n)]; disc = lambda q: [(q * math.cos(2 * PI * k / 24), q * math.sin(2 * PI * k / 24)) for k in range(24)]; self.add(name, Mesh().plate(disc(r), -.05, .1).part(at=at), about, "sash"); M = Mesh()
        for k in range(12): a = PI * k / 6; M.box(math.sin(a) * r * .84, .11, .07, .04, math.cos(a) * r * .84 - .07, math.cos(a) * r * .84 + .07)
        M.box(0, .12, .06, .03, -.1, r * .7).box(r * .24, .12, r * .5, .03, -.03, .04); self.add(f"{name} hands", M.part(at=at), None, "iron")

    # ---- green
    def walk(self, name, line, w=3.0, lift=.1, about=None): self.ribbon(name, [(x, z, self.G(x, z)) for x, z, _ in fine([(*p, 0) for p in line], 2)], w, lift, about=about)
    def berceau(self, name, a, b, y=0.0, w=3.0, leaf="box", about="the berceau, a walk roofed over with trained hornbeam"):
        """a tunnel of leaves from a to b"""
        e = unit(a, b); o = (-e[1], e[0]); R = [(s * (w / 2 + d), h) for d, top in ((.25, .25), (-.25, -.25)) for s, h in ((-1, 0), (-1, 1.7), (-.72, 2.5 + top), (0, 2.9 + top), (.72, 2.5 + top), (1, 1.7), (1, 0))]; R = R[:7] + R[7:][::-1]
        self.A(name, Mesh().rings([[(self.m(p[0] + o[0] * u, p[1] + o[1] * u)[0], y + v, self.m(p[0] + o[0] * u, p[1] + o[1] * u)[1]) for u, v in R] for p in (a, b)]).part(), about); setting.look(self, [name], pattern="materials/grass", palette=setting.LEAF[leaf])
    def trees(self, name, species, h, pts, about=None): self.A(name, {"type": "marker", "role": "plant", "at": [[r4(self.m(x, z)[0]), r4(self.G(x, z)), r4(self.m(x, z)[1]), r4(k * 2.4 % 6.28)] for k, (x, z) in enumerate(pts)], "data": {"kind": "tree", "species": species, "height": h, "seed": [1 + k % 7 for k in range(len(pts))] if len(pts) > 1 else 3}}, about)
    def parterre(self, name, c, e, l, w, y=None, nx=2, nz=2, leaf="box", flowers="red", path=2.2, centre="basin", about=None):
        """a garden on the level y: gravel, nx by nz beds of lawn hedged with box, flowers in each, a round basin with a jet (or a bush) in the middle"""
        y = self.G(*c) + .05 if y is None else y; f = (-e[1], e[0]); p = lambda u, v: self.m(c[0] + e[0] * u + f[0] * v, c[1] + e[1] * u + f[1] * v); R = lambda u0, v0, u1, v1: [p(u0, v0), p(u1, v0), p(u1, v1), p(u0, v1)]
        setting.paving(self, f"{name} gravel", R(-l / 2, -w / 2, l / 2, w / 2), "gravel", y - .24, .25, "floors/flagstones", about); a, b = (l - path) / nx - path, (w - path) / nz - path; r = min(min(l, w) * .13, .45 * min(a, b)) if centre == "basin" and nx % 2 == 0 and nz % 2 == 0 else 0; B = []
        for i in range(nx):
            for j in range(nz): u, v = -l / 2 + path + i * (a + path), -w / 2 + path + j * (b + path); B.append((u, v, u + a, v + b))
        def corner(q):
            """a bed's outline, its corner at the basin cut round"""
            if not r: return R(*q)
            P = [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])]; k = min(range(4), key=lambda i: math.hypot(*P[i])); s = r + path * .9; u, v = P[k]
            if math.hypot(u, v) > s: return R(*q)
            su, sv = (1 if u > 0 else -1), (1 if v > 0 else -1); A = [(su * math.sqrt(max(0, s * s - v * v)), v), (su * s * .72, sv * s * .72), (u, sv * math.sqrt(max(0, s * s - u * u)))]; A = A if abs(P[k - 1][1] - v) < 1e-6 else A[::-1]; return [p(*t) for t in P[:k] + A + P[k + 1:]]
        O = [corner(q) for q in B]; setting.lawn(self, f"{name} lawns", O, .12, y + .01, None, walked=False); setting.hedges(self, f"{name} box hedges", [setting._in(P, .35) for P in O], .5, .6, leaf, y + .02, closed=True)
        if flowers: setting.bed(self, f"{name} flowers", [setting._in(P, min(a, b) * .3) for P in O], flowers, .38, y + .12, None)
        if r: q = p(0, 0); C = [(q[0] + r * math.sin(2 * PI * k / 24), q[1] + r * math.cos(2 * PI * k / 24)) for k in range(24)]; self.basin(f"{name} basin", C, y); setting.jets(self, f"{name} jet", [q], max(1.6, r * 1.3), .07, 6, None, y + .5)
    def basin(self, name, P, y, rim=.5, stone="sand", about=None): setting.pool(self, name, P, rim, .42, stone, y, .1, about)
    def sentries(self, name, places, colours=("#d9d6cc", "#3a4a66"), about="sentry boxes of painted boards"):
        """wooden sentry boxes at (x, z, way out)"""
        M, R, D = Mesh(), Mesh(), Mesh(); M.box(0, -.45, 1.0, .08, 0, 2.1).box(-.46, 0, .08, .98, 0, 2.1).box(.46, 0, .08, .98, 0, 2.1).box(0, 0, 1, .98, 0, .1).box(0, .42, .9, .08, 1.85, 2.1); R.lathe([(.86, 2.08), (.86, 2.16), (.03, 2.75)], 4); [D.box(s * .46, 0, .1, 1.0, v, v + .25) for s in (-1, 1) for v in (.3, .9, 1.5)]
        at = [self.spot((x, z), self.G(x, z) + .04, n) for x, z, n in places]; self.A(name, M.part(at=at), about); self.A(f"{name} roofs", R.part(at=at)); self.A(f"{name} bands", D.part(at=at)); setting.look(self, [name], color=colours[0], accent=colours[0], pat="plain"); setting.look(self, [f"{name} roofs", f"{name} bands"], color=colours[1], accent=colours[1], pat="plain")


def poly_dist_in(p, P): return min(seg_dist(p, a, b) for a, b in edges(P))
