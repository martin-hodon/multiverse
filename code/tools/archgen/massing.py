"""massing.py -- A CASTLE OR A PALACE OF MANY HOUSES on a survey's outlines (2027-01-01; edinburgh, heidelberg, karlstejn, leuven, palazzo_vecchio),
on top of castlekit.Keep: houses told by outline, storeys and windows, whose windows leave out by themselves every place another house
stands against; gables plain or crow-stepped; ramparts that retain a court over a cliff; the ground as one grid in kinds.

    K = Mass(Doc())                       # castlekit's Keep and more
    K.house("great hall", P, 54, [9], [win(...)], roof=("gable", 48))      # collected ...
    K.raise_houses()                      # ... and built once all are known
    K.rampart("north wall", line, level, foot, inside=E)
    ground(K, "hill", box, cell, f, kind)

Places are (x, z) of the survey's frame; `sub(c, yaw)` is the same castle in a frame of its own, set down at c and turned."""
import math, random
from castlekit import Keep, PI, Q, R2, ptd, seg
from curtain import offset
from geom import area2, inside_pt, min_rect
from kit import FLAT, ROUND, op, r4, stacked
from meshkit import Mesh

GLASS, DARK = dict(glass=True), dict(glass=False)


def edges(P): return list(zip(P, P[1:] + P[:1]))
def seg_dist(p, a, b):
    L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 or 1e-9; t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L2))
    return math.hypot(p[0] - a[0] - t * (b[0] - a[0]), p[1] - a[1] - t * (b[1] - a[1]))
def poly_dist(p, P): return 0 if inside_pt(p, P) else min(seg_dist(p, a, b) for a, b in edges(P))
def line_dist(p, L): return min(seg_dist(p, a, b) for a, b in zip(L, L[1:]))


def opened(P, gates, half):
    """a closed line cut open `half` metres either side of each gate: the lines left"""
    S = [0]; n = len(P)
    for a, b in edges(P): S.append(S[-1] + math.dist(a, b))
    at = lambda s: next((P[i][0] + (P[(i + 1) % n][0] - P[i][0]) * t, P[i][1] + (P[(i + 1) % n][1] - P[i][1]) * t) for i in range(n) if S[i] - 1e-9 <= s % S[-1] <= S[i + 1] + 1e-9 for t in [(s % S[-1] - S[i]) / (S[i + 1] - S[i])])
    G = sorted(min(((line_dist(g, [a, b]), S[i] + max(0, min(1, ((g[0] - a[0]) * (b[0] - a[0]) + (g[1] - a[1]) * (b[1] - a[1])) / math.dist(a, b) ** 2)) * math.dist(a, b)) for i, (a, b) in enumerate(edges(P))))[1] for g in gates); out = []
    for s, e in zip(G, G[1:] + [G[0] + S[-1]]): out.append([at(s + half)] + [P[k % n] for k in range(2 * n) if s + half + .5 < S[k % n] + S[-1] * (k // n) < e - half - .5] + [at(e - half)])
    return out


def squared(P, grow=0.0):
    """the survey's crooked outline as its smallest rectangle, the long side first"""
    x, z, w, l, yaw = min_rect(P); c, s = math.cos(yaw), math.sin(yaw); w, l = w / 2 + grow, l / 2 + grow
    q = [(x + u * c + v * s, z - u * s + v * c) for u, v in ((-w, l), (w, l), (w, -l), (-w, -l))]
    return q if w >= l else q[1:] + q[:1]


def row(w, sill, h, head=FLAT, every=4.0, end=1.2, us=None, **kw):
    """a storey's windows: one every `every` metres, `end` clear of the corners, or at `us` from the side's middle (along P); h to the crown"""
    rise = {"flat": 0, "semicircular": w / 2, "segmental": head.get("rise", 0), "pointed": w / 2 * math.sqrt(1 + 2 * head.get("spread", 0))}.get(head["profile"], head.get("rise", 0))
    return dict(w=w, sill=sill, spr=sill + h - rise, head=head, every=every, end=end, us=us, kw={"glass": True, **kw})


class Mass(Keep):
    def __init__(self, D, m=lambda x, z: (x, z)): super().__init__(D, m); self.H = {}

    def sub(self, c, yaw):
        """the same castle in a frame turned by yaw (its x along (cos, -sin)) with its 0 at c"""
        k, s = math.cos(yaw), math.sin(yaw); T = Mass(self.D, lambda u, v: self.m(c[0] + u * k + v * s, c[1] - u * s + v * k)); T.doors, T.roles, T.H = self.doors, self.roles, self.H; T.up = lambda p: (c[0] + p[0] * k + p[1] * s, c[1] - p[0] * s + p[1] * k)
        return T
    def up(self, p): return p

    # ---- houses
    def house(self, name, P, y0, st, win=(), *, foot=3.0, t=.8, roof=("gable", 45), hall=False, doors=(), blind=(), faces=None, courses=True, about=None, role="stone", shade=None, over=.25, crow=False, ends=True, stacks=0, orders=None, glass=True):
        """`st` its storeys' heights, `win` a row() (or None) for each, `faces` {side: rows} where one side (counted along P) has its own;
        `doors` (point, width, height, head, leaf's style or None): open ones in a `hall`, shut ones drawn on the wall elsewhere; `blind` sides without windows"""
        P = [self.up(p) for p in P]
        self.H[name] = dict(P=P, y0=y0, st=list(st), win=list(win), foot=foot, t=t, roof=roof, hall=hall, doors=[(self.up(d[0]), *d[1:]) for d in doors], blind=set(blind), faces=faces or {}, courses=courses, about=about, role=role, shade=shade, over=over, crow=crow, ends=ends, stacks=stacks, orders=orders, glass=glass, top=y0 + sum(st))

    def raise_houses(self):
        root = Mass(self.D, self.base if hasattr(self, "base") else self.m); root.doors, root.roles, root.H = self.doors, self.roles, self.H
        for n, h in self.H.items(): root._house(n, h)
        self.H.clear()

    def _taken(self, me, p, y):
        """another house stands at p as high as y"""
        return any(n != me and o["y0"] - o["foot"] < y < o["top"] + .5 and inside_pt(p, o["P"]) for n, o in self.H.items())

    def _house(self, name, h):
        P, K = h["P"], len(h["st"]); G = [self.m(*p) for p in P]; order = list(range(len(P)))
        if area2(G) > 0: G = G[::-1]; order = [(len(P) - 2 - i) % len(P) for i in order]
        levels = [h["y0"] + sum(h["st"][:k]) for k in range(K + 1)]; faces = {}; inv = Mass(self.D)
        sign = 1 if area2(P) < 0 else -1
        for i, j in enumerate(order):                                      # (face i of the plan is side j of P)
            a, b = P[j], P[(j + 1) % len(P)]; L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1] * sign, e[0] * sign); turn = 1 if area2([self.m(*p) for p in P]) < 0 else -1
            tiers = []; mine = [(((d[0][0] - a[0]) * e[0] + (d[0][1] - a[1]) * e[1]) - L / 2, *d[1:]) for d in h["doors"] if seg_dist(d[0], a, b) < .6 and min(range(len(P)), key=lambda q: seg_dist(d[0], P[q], P[(q + 1) % len(P)])) == j]
            for k in range(K):
                ops = []
                if k == 0:
                    for u, w, hh, head, style in mine:
                        c = (a[0] + e[0] * (u + L / 2), a[1] + e[1] * (u + L / 2)); rise = w / 2 if head["profile"] == "semicircular" else w / 2 * math.sqrt(1 + 2 * head["spread"]) if head["profile"] == "pointed" else head.get("rise", 0)
                        if h["hall"]:
                            ops.append(op(u * turn, w, .05, hh - rise, head, glass=False, surround={"head": False}))
                            if style: q = (c[0] - n[0] * h["t"] / 2, c[1] - n[1] * h["t"] / 2); self.door((q[0] - e[0], q[1] - e[1]), (q[0] + e[0], q[1] + e[1]), 1.0 - 1.0, levels[0] + .05, w, hh, style, 2 if w > 1.5 else 1)
                        else: self._shut_door(name, c, n, e, w, hh, levels[0])
                rw = (h["faces"].get(j, h["win"]) + [None] * K)[k] if j not in h["blind"] else None
                for r in ([] if not rw else rw if isinstance(rw, list) else [rw]):
                    free = L - 2 * r["end"] - r["w"]
                    if free < -.01 and not r.get("us"): continue
                    cnt = int(free / r["every"] + 1e-6) + 1; gap = r["every"] if cnt > 1 else 0
                    for u in r.get("us") or [(q - (cnt - 1) / 2) * gap for q in range(cnt)]:
                        if abs(u) + r["w"] / 2 + .5 > L / 2: continue
                        c = (a[0] + e[0] * (u + L / 2), a[1] + e[1] * (u + L / 2)); y = levels[k] + r["sill"]
                        if any(self._taken(name, (c[0] + n[0] * .7 + e[0] * s * r["w"] * .6, c[1] + n[1] * .7 + e[1] * s * r["w"] * .6), y + .2) for s in (-1, 0, 1)): continue
                        if k == 0 and any(abs(u - d[0]) < (d[1] + r["w"]) / 2 + .45 and d[2] + .4 > r["sill"] for d in mine): continue
                        ops.append(op(u * turn, r["w"], r["sill"], r["spr"], r["head"], **r["kw"]))
                tiers.append({**({"h": r4(h["st"][k])} if k < K - 1 else {}), "openings": sorted(ops, key=lambda o: o["at"])})
            faces[str(i)] = tiers
        H = h["top"] - h["y0"]; pts = R2(G)
        if h["foot"]: self.add(f"{name} foot", {"type": "prism", "plan": {"points": pts}, "height": r4(h["foot"]), "at": [[0, r4(h["y0"] - h["foot"]), 0, 0]], "railing": False}, None, h["role"])
        self.add(name, {"type": "enclosure", "plan": {"points": pts}, "thickness": h["t"], "height": r4(H), "glass": h["glass"], "interior": True, "faces": faces, "courses": h["courses"], "at": [[0, r4(h["y0"]), 0, 0]], **({"orders": h["orders"]} if h["orders"] else {})}, h["about"], h["role"])
        I = offset(G, -h["t"] - .02, True); I = R2(I)
        if h["hall"]: self.add(f"{name} floor", {"type": "prism", "plan": {"points": R2(offset(G, .1 - h["t"], True))}, "height": .3, "walked": True, "railing": False, "at": [[0, r4(h["y0"] - .25), 0, 0]]}, None, "floor")
        else: self.add(f"{name} dark", {"type": "prism", "plan": {"points": I}, "height": r4(H - (.4 if h["roof"][0] == "flat" else .1)), "railing": False, "at": [[0, r4(h["y0"]), 0, 0]]}, None, "dark")
        kind, *a = h["roof"]
        if kind == "gable": self._gabled(name, h, *a)
        elif kind == "hip": self.add(f"{name} roof", {"type": "roof", "outline": pts, "pitch": a[0], "overhang": h["over"], "at": [[0, r4(h["top"] + (0 if len(a) > 1 or not h["courses"] else min(.22, h["over"]) * math.tan(math.radians(a[0])))), 0, 0]], **({"gables": [order.index(g) for g in a[1]]} if len(a) > 1 else {})}, None, "roof")
        elif kind == "flat":
            self.add(f"{name} roof", {"type": "prism", "plan": {"points": R2(offset(G, -.05, True))}, "height": .3, "flatRoof": True, "railing": False, "at": [[0, r4(h["top"] - (.3 if not h["hall"] else .0)), 0, 0]]}, None, "lead")
            if a: self.battlement(f"{name} parapet", P, h["top"] - .05, **(a[0] or {}))

    def gate(self, name, q, y, w, h, st, win, *, foot=4.0, yout=None, roof=("hip", 50), about=None, t=.9, role="stone", above=None, **kw):
        """a gate tower on the four corners `q` (the way in through the side q0-q1, out through q2-q3), the passage `w` wide and `h` high from `y` (the far end `yout`), storeys `st` over it (of `above`, where that is another stuff)"""
        yo = y if yout is None else yout; mid = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); k = [.5 - w / 2 / math.dist(q[0], q[1]), .5 - w / 2 / math.dist(q[2], q[3])]; top = max(y, yo) + h + 1.1
        I, O = [mid(q[0], q[1], v) for v in (k[0], 1 - k[0])], [mid(q[3], q[2], v) for v in (k[1], 1 - k[1])]; lo = min(y, yo) - foot
        self.mass(f"{name} left", [q[0], I[0], O[0], q[3]], lo, top, about, role); self.mass(f"{name} right", [I[1], q[1], q[2], O[1]], lo, top, None, role)
        for nm, (a, b), g, s in (("front", I, y, 1), ("back", O, yo, -1)):
            (a, b) = (a, b) if s > 0 else (b, a); L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-e[1], e[0]); c = [sum(p[i] for p in q) / 4 for i in (0, 1)]; f = .5 if (c[0] - a[0]) * n[0] + (c[1] - a[1]) * n[1] > 0 else -.5
            a, b = ((p[0] + n[0] * f - u * e[0] * .05, p[1] + n[1] * f - u * e[1] * .05) for p, u in ((a, 1), (b, -1)))
            self.wall(f"{name} {nm} arch", a, b, .9, g - .6, top, [dict(at=0, width=w - .35, sill=.6, springing=.6 + h - w / 2, head=ROUND, glass=False)], None, role)
        pt = lambda p, v: (self.m(*p)[0], v, self.m(*p)[1]); self.add(f"{name} passage", Mesh().rings([[pt(a, g - .6), pt(a, g + .06), pt(b, g + .06), pt(b, g - .6)] for (a, b), g in ((I, y), (O, yo))]).part(walked=True), None, "paving")
        self.house(name, q, top, st, win, foot=0, t=t, roof=roof, role=above or role, **kw)

    # ---- what a front carries, what a ruin has lost
    def spots(self, a, b, us, y, out=0.0):
        """places along a -> b (the outside on the right), `us` from its middle, `out` before it, each turned to look out"""
        (x, z), L, yaw, e = self.line(a, b); q = self.m(a[0] - (b[1] - a[1]), a[1] + (b[0] - a[0])); p = self.m(*a); n = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        return [[r4(x + e[0] * u + n[0] * out), r4(y), r4(z + e[1] * u + n[1] * out), r4(math.atan2(n[0], n[1]))] for u in us]

    def jagged(self, name, L, t, y, low=.3, high=2.2, step=1.3, seed=1, role="stone", closed=False, inside=None):
        """the broken head of a ruin's wall: blocks of unequal height along the line, standing on it"""
        R = random.Random(seed); M = Mesh(); h = (low + high) / 2
        for a, b in (edges(L) if closed else zip(L, L[1:])):
            W = math.dist(a, b); n = max(1, round(W / step)); e = ((b[0] - a[0]) / W, (b[1] - a[1]) / W); r = (-e[1] * t / 2, e[0] * t / 2)
            for i in range(n):
                h = min(high, max(low, h + R.uniform(-.45, .45) * (high - low))); c = [(a[0] + e[0] * W * q / n + s * r[0] * .98, a[1] + e[1] * W * q / n + s * r[1] * .98) for q, s in ((i, -1), (i + 1, -1), (i + 1, 1), (i, 1))]; c = [self.m(*p) for p in c]
                M.rings([[(x, yy, z) for x, z in c] for yy in (y - .03, y + h)])
        return self.add(name, M.part(), None, role)

    def _shut_door(self, name, c, n, e, w, hh, y):
        x, z = self.m(c[0] + n[0] * .02, c[1] + n[1] * .02); f = self.m(c[0] + n[0], c[1] + n[1]); yaw = math.atan2(f[0] - x, f[1] - z); k = sum(p.startswith(f"{name} door") for p in self.D.parts)
        self.add(f"{name} door {k + 1} frame", Mesh().box(-w / 2 - .14, 0, .28, .3, 0, hh + .28).box(w / 2 + .14, 0, .28, .3, 0, hh + .28).box(0, 0, w, .3, hh, hh + .28).part(at=[[r4(x), r4(y), r4(z), r4(yaw)]]), None, "dressed")
        self.add(f"{name} door {k + 1}", {"type": "box", "width": w, "length": .14, "height": hh, "at": [[r4(x), r4(y), r4(z), r4(yaw)]]}, None, "timber")

    def _gabled(self, name, h, pitch, along=None):
        """the roof over the outline's rectangle between two gables of stone; `along` a side of P the ridge runs with (else the longest)"""
        P = h["P"]; R = squared(P) if len(P) != 4 else P; i = along if along is not None else 0 if math.dist(R[0], R[1]) >= math.dist(R[1], R[2]) else 1
        a, b, c, d = (R[(i + k) % 4] for k in range(4)); p = ((a[0] + d[0]) / 2, (a[1] + d[1]) / 2); q = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2); W = max(math.dist(a, d), math.dist(b, c)); L = math.dist(p, q); e = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); rise = W / 2 * math.tan(math.radians(pitch)); g = .5
        sh = {"shell": .25} if h["hall"] else {}; u = lambda s: (p[0] + e[0] * s, p[1] + e[1] * s)
        self.gable(f"{name} roof", u(g * .6), u(L - g * .6), W, h["top"], pitch, over=h["over"] if not h["ends"] else .12, **sh)
        if not h["ends"]: return
        for k, s in enumerate((g / 2, L - g / 2)):
            x, z = self.m(*u(s)); _, _, yaw, _ = self.line(a, d); M = Mesh(); t = .55
            if h["crow"]:
                n = max(3, round(rise / .62)); dy = rise / n
                for j in range(n + 1): M.box(0, 0, max(.9, W * (1 - j / n) + .5) if j else W, t, dy * j - .02 * (j == 0), dy * (j + 1) + .0)
            else:
                v = W / 2 + .05; M.rings([[(-v, 0, w), (v, 0, w), (v, .35, w), (.3, rise + .4, w), (-.3, rise + .4, w), (-v, .35, w)] for w in (-t / 2, t / 2)])
            self.add(f"{name} gable {k + 1}", M.part(at=[[r4(x), r4(h["top"]), r4(z), r4(yaw)]]), None, h["role"])
            if k < h["stacks"] or h["stacks"] > 2: self.add(f"{name} stack {k + 1}", Mesh().box(0, 0, 1.5, .8, -1.2, 1.5).box(0, 0, 1.7, 1.0, 1.5, 1.7).part(at=[[r4(x), r4(h["top"] + rise + .6), r4(z), r4(yaw)]]), None, h["role"])

    # ---- ramparts
    def rampart(self, name, L, level, foot, inside, *, t=1.3, breast=1.15, strip=4.8, batter=.06, guns=0, closed=False, about=None, role="rampart", walk="paving", verge=None):
        """a wall along L that retains the court behind it: from `foot` (a number or f(x, z)) up to a breastwork over `level`, a paved strip behind;
        `inside`: an outline holding the court, or a point of it; `guns`: a breastwork cut by an embrasure every so many metres;
        `verge` (role, metres): the court's ground carried on behind the strip, where a coarse hill falls off before it"""
        f = level if callable(level) else lambda x, z: level; g = foot if callable(foot) else lambda x, z: foot; P = []
        for a, b in (edges(L) if closed else zip(L, L[1:])): n = max(1, round(math.dist(a, b) / 9)); P += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
        if not closed: P.append(L[-1])
        a, b = P[0], P[1]; c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); l = math.dist(a, b); r = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)
        hit = lambda s: inside_pt((c[0] + r[0] * s, c[1] + r[1] * s), inside) if isinstance(inside[0], (tuple, list)) else ((inside[0] - c[0]) * r[0] + (inside[1] - c[1]) * r[1]) * s > 0
        s = 1 if hit(1.5) else -1; In, Far = offset(P, s * t, closed), offset(P, s * strip, closed); low = .55 if guns else breast
        Y = [f(*p) for p in P]; F = [min(g(*p), y - 1) for p, y in zip(P, Y)]; Out = offset(P, -s * 1.0, closed); mm = self.m; A, B = Mesh(), Mesh()
        o = lambda i, d: (P[i][0] + (Out[i][0] - P[i][0]) * d, P[i][1] + (Out[i][1] - P[i][1]) * d); pt = lambda p, y: (mm(*p)[0], y, mm(*p)[1])
        RA = [[pt(o(i, batter * (Y[i] - F[i])), F[i]), pt(P[i], Y[i] + low), pt(In[i], Y[i] + low), pt(In[i], F[i])] for i in range(len(P))]
        RB = [[pt(In[i], Y[i] - 2.6), pt(In[i], Y[i] + .05), pt(Far[i], Y[i] + .05), pt(Far[i], Y[i] - 2.6)] for i in range(len(P))]
        if closed: RA.append(RA[0]); RB.append(RB[0])
        A.rings(RA, caps=not closed); B.rings(RB, caps=not closed)
        self.add(name, A.part(), about, role); self.add(f"{name} walk", B.part(walked=True), None, walk)
        if verge:
            V = [q if inside_pt(q, inside) and line_dist(q, inside + inside[:1]) > strip else e for q, e in zip(offset(P, s * (strip + verge[1]), closed), Far)]
            R = [[pt(e, y - .5), pt(e, y - .05), pt(v, f(*v) - .05), pt(v, f(*v) - .5)] for e, v, y in zip(Far, V, Y)]; self.add(f"{name} verge", Mesh().rings(R + R[:1] if closed else R, caps=not closed).part(walked=True), None, verge[0])
        if guns:
            N = len(P) if closed else len(P) - 1; M = Mesh()
            for i in range(N):
                j = (i + 1) % len(P); W = math.dist(P[i], P[j]); k = max(1, round(W / guns)); gap = .9 if k and W > 3 else 0
                for q in range(k):
                    s0, s1 = (q + 0) / k + gap / 2 / W, (q + 1) / k - gap / 2 / W; mix = lambda p0, p1, s_: (p0[0] + (p1[0] - p0[0]) * s_, p0[1] + (p1[1] - p0[1]) * s_); yy = lambda s_: Y[i] + (Y[j] - Y[i]) * s_
                    M.rings([[pt(mix(P[i], P[j], v), yy(v) + low - .1), pt(mix(P[i], P[j], v), yy(v) + breast + .15), pt(mix(In[i], In[j], v), yy(v) + breast + .15), pt(mix(In[i], In[j], v), yy(v) + low - .1)] for v in (s0, s1)])
            self.add(f"{name} merlons", M.part(), None, role)
        return P, Y

    def garita(self, name, places, r=1.25, h=2.6, cap=1.8):
        """little round sentry turrets on a wall's corners: (x, z, y of the walk)"""
        M = Mesh().lathe([(.15, -2.2), (r * .8, -1.2), (r, -.6), (r, h), (r + .18, h), (r + .18, h + .2), (.12, h + .2 + cap), (.12, h + .5 + cap)], 12)
        self.add(name, M.part(at=[[r4(self.m(x, z)[0]), r4(y), r4(self.m(x, z)[1]), 0] for x, z, y in places]), "the sentry turrets on its corners", "stone")

    def ribbon(self, name, path, w, lift=.07, thick=.5, about=None, role="road"):
        """a road along [(x, z, y)], w wide, lying `lift` over the ground"""
        p2 = [(a, b) for a, b, _ in path]; l, r = offset(p2, -w / 2, False), offset(p2, w / 2, False); pt = lambda p, y: (self.m(*p)[0], r4(y), self.m(*p)[1])
        return self.add(name, Mesh().rings([[pt(a, y + lift - thick), pt(a, y + lift), pt(b, y + lift), pt(b, y + lift - thick)] for a, b, (_, _, y) in zip(l, r, path)]).part(walked=True), about, role)


def statue(h=1.9):
    """a robed figure standing, seen from the ground: foot, folds, shoulders, head"""
    k = h / 1.9; return Mesh().lathe([(.36, 0), (.36, .12), (.27, .14), (.3, .5), (.22, .95), (.3, 1.35), (.27, 1.48), (.09, 1.55), (.13, 1.66), (.12, 1.8), (.03, 1.9)] if k == 1 else [(r * k, y * k) for r, y in ((.36, 0), (.36, .12), (.27, .14), (.3, .5), (.22, .95), (.3, 1.35), (.27, 1.48), (.09, 1.55), (.13, 1.66), (.12, 1.8), (.03, 1.9))], 8)


def fine(path, step=4.0):
    """a path's points about `step` apart, heights between them"""
    out = []
    for a, b in zip(path, path[1:]): n = max(1, round(math.dist(a[:2], b[:2]) / step)); out += [tuple(a[k] + (b[k] - a[k]) * i / n for k in range(3)) for i in range(n)]
    return out + [tuple(path[-1])]


def on_path(p, path):
    """(how far p is from the path, the path's height there)"""
    best = (1e9, 0)
    for a, b in zip(path, path[1:]):
        L2 = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 or 1e-9; t = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L2)); d = math.hypot(p[0] - a[0] - t * (b[0] - a[0]), p[1] - a[1] - t * (b[1] - a[1]))
        if d < best[0]: best = (d, a[2] + (b[2] - a[2]) * t)
    return best


def blend(points, power=3.0):
    """a height field through (x, z, y) points: each weighs by its nearness"""
    def f(x, z):
        s = w = 0.0
        for a, b, y in points: d = ((a - x) ** 2 + (b - z) ** 2 + 4) ** (-power / 2); s += d * y; w += d
        return s / w
    return f


def ground(K, name, box, cell, f, kind, ledge=2.4, rocks=("rock",), seed=3, abouts={}):
    """the ground over box as one grid, a `terrain` part for each kind(x, z, steepness) gives its cells (None: no ground there), all on
    the same heights; the points inside `rocks` pulled to ledges. Returns its height at (x, z)"""
    R = random.Random(seed); x0, z0, x1, z1 = box; nx, nz = round((x1 - x0) / cell) + 1, round((z1 - z0) / cell) + 1
    H = [[f(x0 + i * cell, z0 + j * cell) for i in range(nx)] for j in range(nz)]; C = {}
    for j in range(nz - 1):
        for i in range(nx - 1):
            q = (H[j][i], H[j][i + 1], H[j + 1][i], H[j + 1][i + 1]); k = kind(x0 + (i + .5) * cell, z0 + (j + .5) * cell, (max(q) - min(q)) / cell)
            if k: C[i, j] = k
    for j in range(nz):
        for i in range(nx):
            if all(C.get((i + a, j + b)) in rocks for a in (-1, 0) for b in (-1, 0)): h = H[j][i]; H[j][i] = max(0, .45 * h + .55 * round(h / ledge) * ledge + R.uniform(-.3, .3) * ledge)
    for k in dict.fromkeys(C.values()):
        pts = {(i + a, j + b) for (i, j), v in C.items() if v == k for a in (0, 1) for b in (0, 1)}      # (a cell of another kind among them is drawn by both: finish.js leaves one)
        K.add(f"{name} {k}", {"type": "terrain", "origin": [r4(x0), r4(z0)], "cell": cell, "scale": .1, "base": -1.0, "skirt": 2.5, "bottom": False, "walked": True,
                              "heights": [" ".join(str(round(H[j][i] * 10)) if (i, j) in pts else "-" for i in range(nx)) for j in range(nz)]}, abouts.get(k), f"ground {k}")
    from revival import terrain_y
    return lambda x, z: terrain_y(H, x0, z0, cell, x, z)
