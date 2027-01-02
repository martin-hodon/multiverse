"""great.py -- CHATEAUX, PALACES, TOWN HALLS AND THEIR LIKE FROM A SHORT DESCRIPTION (2027-01-01; loire.py, residences.py, townhalls.py, classical.py,
minsters.py): massing.py's houses with what such a house wears -- roofs of any outline, helms, dormers, shaped gables, porticoes, pediments,
balustrades with their figures, steps -- and a ground floor one walks into.

    K = Great("azay-le-rideau", "Azay-le-Rideau")
    K.house("west wing", rect(-20, -10, -14, 18), 1.0, [5, 5], [win(...), win(...)], roof=("hip", 58), room=True, doors=[...])
    K.tower("corner tower", (-20, 18), 2.6, 1.0, [5, 5, 3], cap=("cone", 7))
    K.build(); K.dormers("dormers", K.on("west wing", 3, [-6, 0, 6], 11), 2.0, 2.6)
    K.done(ABOUT, era=..., region=..., paint={"stone": ...})

Places are (x, z), +z the front; an outline runs with the outside on its right, rect()'s sides: 0 front, 1 east, 2 back, 3 west."""
import math
from castlekit import PI, Q, ngon, pool, ptd, seg
from curtain import offset
from geom import area2
import dressing, garden, mapped
from kit import Doc, FLAT, ROUND, plant, r4
from massing import Mass, edges, row, statue
from meshkit import Mesh

R2 = math.sqrt(2)
SUR = {"head": False, "sill": True}                                              # a plain dressed frame
CORN, PED, SEGP = ({"head": "cornice", "sill": True}, {"head": "pediment", "pediment": "triangular", "sill": True}, {"head": "pediment", "pediment": "segmental", "sill": True})
ALT = {"head": "pediment", "pediment": "alternate", "sill": True}


def rect(x0, x1, z0, z1): return [(x0, z1), (x1, z1), (x1, z0), (x0, z0)]
def bar(a, b, r, M=None):
    """a four-sided bar from a to b (a chain, a stay)"""
    d = [q - p for p, q in zip(a, b)]; L = math.hypot(*d); u = (d[2] / L, 0, -d[0] / L) if abs(d[1]) < .99 * L else (1, 0, 0); v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]); k = math.hypot(*v); m = math.hypot(*u)
    return (M or Mesh()).rings([[tuple(p[i] + r * (s * u[i] / m + t * v[i] / k) for i in range(3)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (a, b)])
def win(w, sill, h, every=4.0, head=FLAT, sur=SUR, end=1.2, **kw):
    """a storey's windows, h high to the crown"""
    return {**row(w, sill, h, head, every, end, **({"surround": sur} if sur else {}), **kw), "crown": sill + h}


def fit(st, win):
    """the storeys' window rows, none taller than its storey allows"""
    one = lambda r, h: r if not isinstance(r, dict) or r.get("crown", 0) <= h - .15 else {**r, "spr": r["spr"] - r["crown"] + h - .15}
    return [[one(r, h) for r in w] if isinstance(w, list) else one(w, h) for h, w in zip(st, win)]


def cross(w, sill, h, every=4.0, sur=SUR, rows=2, end=1.2, **kw):
    """windows with a stone cross in them (mullion and transom)"""
    return win(w, sill, h, every, FLAT, sur, end, tracery={"style": "bars", "cols": 2, "rows": rows, "bar": .14}, **kw)


# ---- HELMS: (share of the radius at the eave, share of the height); an open lantern's storey (from, to) is darkened between its posts
HELMS = {"cone": [(1.1, -.01), (1.1, .01), (.05, 1)],
         "flared": [(1.16, -.01), (1.16, .01), (.9, .1), (.05, 1)],
         "dome": [(1.06, -.01), (1.06, .02)] + [(math.cos(a * PI / 16), .02 + .98 * math.sin(a * PI / 16)) for a in range(1, 8)] + [(.05, 1)],
         "bell": [(1.1, -.01), (1.1, .02), (.97, .08), (.86, .2), (.78, .36), (.62, .52), (.36, .66), (.16, .8), (.05, 1)],
         "onion": [(1.05, -.01), (1.05, .02), (.86, .06), (1.0, .16), (1.06, .26), (.98, .38), (.74, .52), (.4, .66), (.17, .8), (.05, 1)],
         "welsch": [(1.1, -.01), (1.1, .02), (1.0, .05), (1.03, .14), (.9, .25), (.62, .34), (.4, .39), (.37, .42), (.37, .6), (.47, .615), (.47, .64), (.4, .66), (.43, .72), (.3, .79), (.13, .84), (.08, .9), (.04, 1)],
         "lantern": [(1.1, -.01), (1.1, .02), (1.0, .06), (.96, .2), (.8, .34), (.5, .45), (.36, .48), (.36, .7), (.46, .72), (.46, .74), (.36, .8), (.16, .88), (.05, 1)],
         "tiered": [(1.08, -.01), (1.08, .02), (.96, .05), (.9, .12), (.66, .2), (.5, .24), (.47, .26), (.47, .36), (.56, .37), (.56, .385), (.5, .41), (.36, .47), (.29, .49), (.28, .58), (.35, .59), (.35, .6), (.28, .64), (.14, .69), (.09, .76), (.03, 1)]}
LANTERNS = {"welsch": [(.435, .59, .37)], "lantern": [(.5, .68, .36)], "tiered": [(.27, .35, .47), (.5, .57, .285)]}


def helm(r, h, kind, n=16, M=None, x=0, y=0, z=0):
    k = 1 / math.cos(PI / n); return (M or Mesh()).lathe([(r * k * a, y + h * b) for a, b in HELMS[kind]], n, x, z)


class Great(garden.Garden, dressing.Dressing, mapped.Mapped, Mass):
    def __init__(self, key, title, tail="Doc"):
        super().__init__(Doc()); self.key, self.title, self.G, self.bal = key, title, {}, None

    # ---- bodies
    def house(self, name, P, y0, st, win=(), *, room=False, floored=True, roof=("hip", 45), **kw):
        """Mass.house; `room`: its ground floor is walked into (doors open, a floor, a ceiling), the storeys over it stay dark; a `hall` is open to its top, not `floored` where another stands under it"""
        f = kw.get("foot", 0); kw["foot"] = y0 + .2 if f and y0 - f > .04 and f > .35 * y0 else f                # (a plinth reaches into the ground)
        self.G[name] = dict(P=P, y0=y0, top=y0 + sum(st)); kw["faces"] = {i: fit(st, w) for i, w in (kw.get("faces") or {}).items()}; super().house(name, P, y0, st, fit(st, win), roof=roof, hall=room or kw.pop("hall", False), **kw); self.H[name].update(room=room, floored=floored)

    def _house(self, name, h):
        super()._house(name, h); P = self.G[name]["P"]; kind, *a = h["roof"]; top, t = h["top"], h["t"]
        if f"{name} dark" in self.D.parts: d = self.D.parts[f"{name} dark"]; d["at"][0][1] = r4(d["at"][0][1] - .03); d["height"] = r4(min(d["height"], top - h["y0"] - .32) + .03)   # into its foot, and under what stands on it: no hollow left between
        if h.get("hall") and not h.get("floored", True): self.D.parts.pop(f"{name} floor"); self.D.build.remove(f"{name} floor"); self.roles["floor"].remove(f"{name} floor")
        if h.get("room"):
            I = [(r4(x), r4(z)) for x, z in offset(P, -t - .02, True)]; y = h["y0"] + h["st"][0]
            self.mass(f"{name} ceiling", I, y - .35, y - .1, None, "ceiling")
            if len(h["st"]) > 1: self.mass(f"{name} upper dark", I, y - .1, top - (.35 if kind == "flat" else .1), None, "dark")
        if kind == "rings": self.ringed(f"{name} roof", P, top, a[0], h["over"])
        elif kind == "mansard": w = min(math.dist(P[0], P[1]), math.dist(P[1], P[2])) / 2; (bi, bh), up = a[0], a[1]; self.ringed(f"{name} roof", P, top, [(bi, bh), (w - .02, bh + (w - bi) * up)], h["over"])
        elif kind == "bal": self.mass(f"{name} roof", offset(P, -.1, True), top - .02, top + .25, None, "lead", flatRoof=True, railing=False); self.balustrade(P, top + .0, **(a[0] if a else {}))

    def ringed(self, name, P, y, prof, over=.3, role="roof"):
        """a roof over an outline drawn in step by step: [(in from the wall, over the wall's top)] -- mansards, hipped wings, flattened pyramids"""
        s = [(-over, 0), *prof]; P = P if area2(P) < 0 else P[::-1]; return self.add(name, Mesh().rings([[(x, r4(y + v), z) for x, z in offset(P, -d, True)] for d, v in s]).part(), None, role)

    def lights(self, name, c, r, ys, w=.7, h=1.4, turns=(-.9, 0, .9), face=None):
        """narrow windows round a tower at the heights ys, `turns` from the way it looks out (`face`, else away from the houses' middle)"""
        if face is None: n = sum(len(g["P"]) for g in self.G.values()); cx, cz = (sum(p[i] for g in self.G.values() for p in g["P"]) / n for i in (0, 1)); face = math.atan2(c[0] - cx, c[1] - cz)
        W = Mesh(); [W.rings([[(c[0] + math.sin(face + d) * o + math.cos(face + d) * u, y + v, c[1] + math.cos(face + d) * o - math.sin(face + d) * u) for u, v in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))] for o in (r - .3, r + .04)]) for d in turns for y in ys]; self.add(f"{name} windows", W.part(), None, "pane")

    def tower(self, name, c, r, y0, st, win=None, *, lights=None, n=16, cap=("cone", None), over=None, t=.6, turn=.5, role="stone", roofrole="roof", ball=True, **kw):
        """a round (n-sided) tower and its helm (kind, height); `over` (out, height, window row): its last storey carried out on corbels"""
        P = ngon(c, r, n, turn); top = y0 + sum(st); self.house(name, P, y0, st, win or [None] * len(st), t=t, roof=("none",), role=role, **kw); R = r
        if over:
            o, h, w = over; R = r + o; self.add(f"{name} corbels", Mesh().rings([[(c[0] + q * math.sin(2 * PI * k / 24), y, c[1] + q * math.cos(2 * PI * k / 24)) for q, y in ((r * .96, top - 1.1), (r + .02, top - 1.1), (R + .04, top - .25), (R + .04, top + .02), (r * .96, top + .02))] for k in range(24)], loop=True).part(), None, "trim")
            self.house(f"{name} crown", ngon(c, R, n, turn), top, [h], [w], foot=0, t=t, roof=("none",), role=role, courses={"plinth": False, "cornice": .3}); top += h
        if lights and n <= 12:                                                                 # (flat sides: each window on the middle of one)
            f = lights.get("face", 0); S = sorted({round((f + d) * n / (2 * PI) + .5 - turn) for d in lights.get("turns", (-.9, 0, .9))}); lights = {**lights, "face": 0, "turns": [(k - .5 + turn) * 2 * PI / n for k in S]}
        if lights: self.lights(name, c, r * (math.cos(PI / n) if n <= 12 else 1), **lights)
        kind, h = cap if isinstance(cap, tuple) else (None, 0)
        if kind: self.helm(f"{name} helm", [(*c, top)], R * math.cos(PI / n), h or R * 3, kind, n, turn=turn, role=roofrole, ball=ball)
        else: self.mass(f"{name} top", ngon(c, R - .05, n, turn), top - .02, top + .12, None, "lead", railing=False)
        return top

    def turret(self, name, c, r, y, top, cap=7.0, n=14, belts=(), windows=(), kind="cone", role="stone"):
        """a corner turret hung on a cul-de-lampe from y up to `top`, belts round it, its cone"""
        M = Mesh().lathe([(.12, y - r * 1.5), (r * .45, y - r * 1.15), (r * .5, y - r * .95), (r * .78, y - r * .6), (r * .82, y - r * .4), (r, y - .1), (r, top), (r + .2, top + .02), (r + .2, top + .3), (r * .9, top + .3)], n, *c); self.add(name, M.part(), None, role)
        B = Mesh(); [B.lathe([(r * .99, b), (r + .14, b + .03), (r + .14, b + .2), (r * .99, b + .26)], n, *c) for b in (belts or (y, (y + top) / 2, top - 2.3))]; self.add(f"{name} belts", B.part(), None, "trim"); self.lights(name, c, r, windows or (y + .9, (y + top) / 2 + .9, top - 1.7), .6, 1.3)
        self.helm(f"{name} helm", [(*c, top + .28)], r + .1, cap, kind, n)

    def square(self, name, c, w, y0, st, win=None, *, cap=None, yaw=0.0, d=None, **kw):
        """a square (w by d) tower, its helm four-sided; cap (kind, height, sides)"""
        k, s = math.cos(yaw), math.sin(yaw); d = d or w; P = [(c[0] + u * k + v * s, c[1] - u * s + v * k) for u, v in rect(-w / 2, w / 2, -d / 2, d / 2)]
        self.house(name, P, y0, st, win or [None] * len(st), roof=("none",), **kw); top = y0 + sum(st)
        if cap: self.helm(f"{name} helm", [(*c, top)], w / 2, cap[1], cap[0], cap[2] if len(cap) > 2 else 4, yaw=yaw)
        return top

    def helm(self, name, places, r, h, kind, n=8, yaw=0.0, turn=.5, role="roof", ball=True):
        """helms of a kind on towers' heads (x, z, y), gilt balls on their tips, their lanterns' openings dark"""
        at = [[r4(x), r4(y), r4(z), r4(yaw)] for x, z, y in places]; k = 1 / math.cos(PI / n)
        self.add(name, Mesh().lathe([(r * k * a, h * b) for a, b in HELMS[kind]], n, turn=Q - 2 * PI * turn / n).part(at=at), None, role)
        M = Mesh()
        for a, b, q in LANTERNS.get(kind, ()):
            for i in range(n): u = 2 * PI * (i + turn + .5) / n; w = q * r * math.tan(PI / n) * .95; s, c = math.sin(u), math.cos(u); o = q * r + .03; M.rings([[(s * f + c * v, h * y, c * f - s * v) for v, y in ((-w, a), (w, a), (w, b), (-w, b))] for f in (o - .2, o)])
        if M.F: self.add(f"{name} lights", M.part(at=at), None, "pane")
        if ball: g = max(.14, r * .07); self.add(f"{name} ball", Mesh().lathe([(.04, h * .97), (.05, h + g), (g, h + 1.6 * g), (g, h + 2.4 * g), (.05, h + 3 * g), (.03, h + 7 * g)], 8).part(at=at), None, "gilt")

    def hip(self, name, P, y, pitch, gables=(), over=.35, role="roof", out=0.0):
        """a pitched roof over a convex outline of its own (`out` beyond it), `gables` the sides without a slope"""
        P = P if area2(P) < 0 else P[::-1]; P = offset(P, out, True) if out else P; self.add(name, {"type": "roof", "outline": [[r4(x), r4(z)] for x, z in P], "pitch": pitch, "overhang": over, "at": [[0, r4(y), 0, 0]], **({"gables": list(gables)} if gables else {})}, None, role)

    def walk(self, name, P, y, h, out=.55, every=1.0, w=None, skip=(), about=None, closed=True):
        """a CHEMIN DE RONDE: the storey under the eaves carried out on corbels round an outline, `h` high from y, its small windows; `skip` sides another house stands on"""
        S = edges(P); C = []; B = Mesh(); W = []
        O = offset(P, out, True); I = offset(P, -.3, True)
        for i, (a, b) in enumerate(S):
            if i in skip: continue
            j = (i + 1) % len(P); M = B; M.rings([[(p[0], r4(y + v), p[1]) for p, v in ((q0, 0), (q1, 0), (q1, h), (q0, h))] for q0, q1 in ((I[i], O[i]), (I[j], O[j]))]); L = math.dist(a, b); k = max(1, round(L / every)); C += self.spots(a, b, [(u + .5) * L / k - L / 2 for u in range(k)], y, 0)
            n = max(1, round(L / 3.2)); W += self.spots(a, b, [(u + .5) * L / n - L / 2 for u in range(n)], y, out)
        self.add(f"{name} corbels", Mesh().rings([[(-.16, v, 0), (.16, v, 0), (.16, v, o), (-.16, v, o)] for v, o in ((-.95, .06), (-.6, out * .5), (-.3, out * .95), (.02, out * .95))]).box(0, out / 2, 1.0 * every, out, -.06, .06).part(at=C), None, "trim")
        self.add(name, B.part(), about, "stone"); self.add(f"{name} windows", Mesh().box(0, 0, w or .7, .06, h * .3, h * .8).part(at=W), None, "pane")

    # ---- what stands on the eaves
    def on(self, house, side, us, y=None, out=0.0):
        """places on a side of a house, `us` from its middle (or how many, evenly), looking out; y over the house's foot, None its top"""
        g = self.G[house]; P = g["P"]; a, b = P[side], P[(side + 1) % len(P)]; L = math.dist(a, b)
        if isinstance(us, int): us = [(j + .5) * L / us - L / 2 for j in range(us)]
        return self.spots(a, b, us, g["top"] if y is None else g["y0"] + y, out) if area2(P) < 0 else self.spots(b, a, us, g["top"] if y is None else g["y0"] + y, out)

    def dormers(self, name, at, w=1.5, h=2.0, d=2.6, kind="gable", role="trim", roof="roof"):
        """dormers standing on the eaves (gable, seg, hip, round, scroll)"""
        F, T, W = Mesh(), Mesh(), Mesh(); e = w / 2; F.box(0, -d / 2, w, d, -.4, h); W.box(0, .0, w * .56, .08, h * .2, h * .84 if kind != "round" else h * .2)
        if kind == "round": W = Mesh().plate([(w * .3 * math.cos(2 * PI * i / 14), h * .55 + w * .3 * math.sin(2 * PI * i / 14)) for i in range(14)], -.04, .04)
        g = {"gable": [(-e - .15, h), (e + .15, h), (0, h + w * .5)], "hip": None, "seg": [(-e - .12, h)] + [(-(e + .12) * math.cos(PI * i / 8), h + .1 + w * .24 * math.sin(PI * i / 8)) for i in range(9)] + [(e + .12, h)]}.get("seg" if kind in ("seg", "round") else kind, None)
        if kind == "scroll": g = [(-e - .1, h), (e + .1, h), (e + .1, h + .15), (e * .62, h + .3), (e * .5, h + w * .5), (.2, h + w * .62), (0, h + w * .95), (-.2, h + w * .62), (-e * .5, h + w * .5), (-e * .62, h + .3), (-e - .1, h + .15)]
        if g: F.plate(g, -.3, .12); T.plate(g if kind != "scroll" else [(-e, h), (e, h), (0, h + w * .5)], -d, -.3)
        else: T.rings([[(-e - .15, h, .15), (e + .15, h, .15), (e + .15, h, -d), (-e - .15, h, -d)], [(-.02, h + w * .62, -w * .5), (.02, h + w * .62, -w * .5), (.02, h + w * .62, -d), (-.02, h + w * .62, -d)]])
        self.add(name, F.part(at=at), None, role); self.add(f"{name} roofs", T.part(at=at), None, roof); self.add(f"{name} panes", W.part(at=at), None, "pane")

    def stacks(self, name, places, w=1.6, d=.9, h=3.0, role="stone", base=None):
        """chimneys (x, z, y[, yaw]) standing h over y, built up from `base` (the walls' top)"""
        foot = 3.0 if base is None else max(p[2] for p in places) - base + .45
        self.add(name, Mesh().box(0, 0, w, d, -foot, h).box(0, 0, w + .22, d + .22, h - .35, h).box(0, 0, w * .7, d * .5, h, h + .35).part(at=[[r4(p[0]), r4(p[2]), r4(p[1]), r4(p[3] if len(p) > 3 else 0)] for p in places]), None, role)

    def gablet(self, name, at, w, h, kind="scroll", t=.6, tiers=2, role="trim", windows=True, pins=True):
        """a shaped gable standing on an eave or before a roof: "scroll" (volutes in `tiers`), "steps" (`tiers` a side), "plain" """
        L = []
        if kind == "plain": L = [(w / 2, 0), (w / 2, .3), (0, h)]
        elif kind == "steps": L = [p for i in range(tiers) for p in ((w / 2 * (1 - i / tiers) + .0, h * i / tiers), (w / 2 * (1 - i / tiers), h * (i + 1) / tiers))]; L = [(w / 2, 0)] + [p for i in range(tiers) for p in ((w / 2 - (w / 2 - .5) * i / max(1, tiers - 1), h * (i + 1) / tiers), (w / 2 - (w / 2 - .5) * min(i + 1, tiers - 1) / max(1, tiers - 1), h * (i + 1) / tiers))][:-1]
        else:
            L = [(w / 2, 0)]; hh = h * .8 / tiers
            for i in range(tiers): a, b = w / 2 * (1 - i / (tiers + .35)), w / 2 * (1 - (i + 1) / (tiers + .35)); y = hh * i; L += [(a, y + .3), (a - .1 * (a - b), y + .3 + hh * .1), (b + .42 * (a - b), y + hh * .3), (b + .12 * (a - b), y + hh * .55), (b, y + hh * .9), (b + .14, y + hh * .92), (b + .14, y + hh)]
            b = w / 2 * (1 - tiers / (tiers + .35)); L += [(b, h * .8), (b * .55, h * .9), (b * .5, h * .94), (.12, h)]
        O = L + [(-u, v) for u, v in reversed(L) if u > 1e-6]; M = Mesh(); self._plate(M, O, -t, 0); B = Mesh()
        if kind == "scroll":
            for i in range(1, tiers + 1): b = w / 2 * (1 - i / (tiers + .35)) + .3; M.box(0, .02, 2 * b, .34, h * .8 / tiers * i - .28, h * .8 / tiers * i)
        if pins:
            for u, v in {(round(abs(u), 2), round(v, 2)) for (u, v), (u1, v1) in zip(L, L[1:]) if kind == "steps" and abs(v1 - v) < 1e-6} if kind == "steps" else [(w / 2 * (1 - i / (tiers + .35)) - .12, h * .8 / tiers * i + (.28 if i < 1 else 0)) for i in range(tiers)]:
                for s in (-1, 1): M.rings([[(s * u + a * .17, v + y, -t / 2 + b * .17) for a, b in ((-q, -q), (q, -q), (q, q), (-q, q))] for y, q in ((-.05, 1), (.45, 1), (.5, 1.3), (.6, 1.3), (.65, .8), (1.5, .1))])
        if pins: M.rings([[(a * .15, h + y, -t / 2 + b * .15) for a, b in ((-q, -q), (q, -q), (q, q), (-q, q))] for y, q in ((-.25, 1), (.2, 1.2), (.3, .7), (1.3, .1))])
        if windows:
            n = tiers if kind != "plain" else 2
            for i in range(n):
                y0 = (h * .8 if kind != "steps" else h) / max(n, 1) * i; half = w / 2 * (1 - (i + .9) / (n + .35)); k = max(1, int(half * 2 / 2.4)); hh = (h * .8 if kind != "steps" else h) / max(n, 1)
                if half < .55 or hh < 1.4: continue
                for j in range(k): u = (j - (k - 1) / 2) * 2.2; B.box(u, .02, .95, .1, y0 + hh * .24, y0 + min(hh * .78, hh * .24 + 2.0))
        self.add(name, M.part(at=at), None, role)
        if B.F: self.add(f"{name} panes", B.part(at=at), None, "pane")

    @staticmethod
    def _plate(M, O, z0, z1):
        """an outline symmetric about u = 0 as a stack of slabs between its heights (a shaped gable is not convex)"""
        half = [p for p in O if p[0] >= 0]; ys = sorted({round(v, 4) for _, v in half})
        def at(y, up):
            us = []
            for (u0, v0), (u1, v1) in zip(half, half[1:]):
                if v0 == v1: continue
                a, b = min(v0, v1), max(v0, v1)
                if (a <= y < b - 1e-9 if up else a + 1e-9 < y <= b): us.append(u0 + (u1 - u0) * (y - v0) / (v1 - v0))
            return max(us) if us else 0.0
        for a, b in zip(ys, ys[1:]):
            p, q = at(a, True), at(b, False)
            if max(p, q) < .02: continue
            M.rings([[(-p, a, z), (p, a, z), (max(q, 1e-4), b, z), (-max(q, 1e-4), b, z)] for z in (z0, z1)])

    # ---- classical dress
    def pediment(self, name, at, w, rise=None, d=1.2, arms=True, role="trim"):
        """a pediment w wide standing on a cornice, d deep: tympanum, raking cornices, a shield in it"""
        r = rise or w * .2; M = Mesh().plate([(-w / 2, 0), (w / 2, 0), (0, r)], -d, 0); q = math.hypot(w / 2, r); k = .5 if w > 8 else .32
        for s in (-1, 1): M.rings([[(s * u, v, z) for u, v in ((w / 2 + .45, 0), (w / 2 + .45, k), (0, r + k * q / (w / 2)), (0, r))] for z in (-d, .45)])
        M.box(0, .2, w + .9, .5, 0, .3)
        if arms: a = min(r * .32, 1.6); M.rings([[(a * u, r * .4 + a * v, z) for u, v in ((-.7, .9), (.7, .9), (.75, .1), (.45, -.6), (0, -1), (-.45, -.6), (-.75, .1))] for z in (-.05, .22)])
        self.add(name, M.part(at=at), None, role)

    def portico(self, name, at, n, gap, r, h, *, order="corinthian", depth=4.0, steps=4, side=0, ped=18, ent=None, about=None, walked=True):
        """a temple front of n columns standing before a wall, on its steps"""
        ent = ent or r * 4.4; b = ["steps", "columns"] + (["side columns"] if side else []) + (["pediment"] if ped else [])
        self.add(name, {"type": "component", "use": "components/portico", "params": {"count": n, "spacing": gap, "colR": r, "colH": r4(h), "order": order, "entH": r4(ent), "depth": depth, "pitch": ped or 20, "steps": max(1, steps), "sideCount": side, "stepH": .16}, "build": b, "at": at}, about, "trim")
        if not ped: W = (n - 1) * gap + 4 * r; self.add(f"{name} deck", Mesh().box(0, depth / 2, W, depth, max(1, steps) * .16 + h + ent - .02, max(1, steps) * .16 + h + ent + .25).part(at=at), None, "lead")
        else: self.add(f"{name} ceiling", Mesh().box(0, depth / 2 - .3, (n - 1) * gap + 1.6 * r, depth - 2.6 * r - .6, max(1, steps) * .16 + h + .1, max(1, steps) * .16 + h + .4).part(at=at), None, "ceiling")

    def columns(self, name, at, h, r, *, base=0.0, order="ionic", role="trim", n=14):
        """columns standing by themselves or engaged, h from foot to the capital's top"""
        cap = {"doric": [(.98, -1.25), (1.0, -.95), (1.06, -.9), (1.5, -.42), (1.52, -.3), (1.4, -.25)], "tuscan": [(1.0, -.9), (1.0, -.7), (1.25, -.45), (1.25, 0)], "ionic": [(.95, -1.2), (1.08, -1.12), (1.0, -1.0), (1.3, -.62), (1.3, -.25), (1.2, 0)], "corinthian": [(.9, -2.5), (1.05, -2.42), (.92, -2.3), (1.0, -1.2), (1.4, -.42), (1.3, -.25), (1.2, 0)]}[order]; k = r * .88; M = Mesh(); up = [(a * k, h + b * r) for a, b in cap]
        if order == "doric":   # (twenty flutes, no base)
            M.rings([[(q * (1 if i % 2 else .93) * math.sin(PI * i / 20), y, q * (1 if i % 2 else .93) * math.cos(PI * i / 20)) for i in range(40)] for q, y in ((r, -.02), (r * .97, h * .4), (k, h - 1.2 * r))]).lathe(up, 20)
        else: M.lathe([(1.35 * r, 0), (1.4 * r, .15 * r), (1.35 * r, .3 * r), (1.12 * r, .42 * r), (1.22 * r, .6 * r), (1.16 * r, .72 * r), (1.0 * r, .9 * r), (r, h * .33), *up], n).box(0, 0, 2.8 * r, 2.8 * r, -base - .02, .02)
        ring = lambda x, y, q, m=10: [(x + q * math.cos(2 * PI * i / m), y + q * math.sin(2 * PI * i / m)) for i in range(m)]
        if order == "ionic":   # (the two bolsters whose ends are the volutes)
            for s in (-1, 1): M.rings([[(x, y, z * r) for x, y in ring(s * 1.18 * k, h - .62 * r, q * r)] for z, q in ((-1.12, .12), (-1.12, .44), (-.85, .44), (0, .3), (.85, .44), (1.12, .44), (1.12, .3), (1.05, .28), (1.05, .15), (1.18, .13), (1.18, .02))])
        if order == "corinthian":   # (two rows of acanthus, a scroll under each corner of the abacus)
            for row_, y0, y1, out in ((0, -2.3, -1.45, 1.3), (1, -2.2, -.85, 1.42)):
                for i in range(8): a = PI / 4 * (i + .5 * row_); c, s = math.cos(a), math.sin(a); M.rings([[(c * (d + e) * k - s * w * k, h + y * r, s * (d + e) * k + c * w * k) for w, e in ((-b, -.1), (b, -.1), (b * .6, .07), (-b * .6, .07))][::-1] for d, y, b in ((1.0, y0, .3), (1.1, (y0 + y1) / 2, .36), (out, y1, .24), (out + .12, y1 - .16, .1))])
            for a in (PI / 4, 3 * PI / 4, 5 * PI / 4, 7 * PI / 4): c, s = math.cos(a), math.sin(a); M.rings([[(c * (d + u) * k + s * t * k, h + y_ * r, -s * (d + u) * k + c * t * k) for u, y_ in [(.22 * math.cos(2 * PI * i / 7), -.48 + .22 * math.sin(2 * PI * i / 7)) for i in range(7)] for d in (1.5,)] for t in (-.12, .12)])
        M.box(0, 0, 2.7 * r, 2.7 * r, h - .25 * r, h)
        self.add(name, M.part(at=at), None, role)

    def balustrade(self, P, y, *, closed=True, inset=.35, every=.42, piers=4.0, urns=None, skip=(), role="trim"):
        """a balustrade with piers along an outline at y; `urns` what stands on the piers ("urn", "ball", "figure")"""
        from neoclassical import Balusters
        if self.bal is None: self.bal = {}
        B = self.bal.setdefault((every, role, round(y)), Balusters(h=1.05, every=every, post=.15, rail=(.36, .15), plinth=(.38, .2))); L = offset(P, -inset, closed) if inset else P; S = edges(L) if closed else list(zip(L, L[1:])); pts = []
        for i, (a, b) in enumerate(S):
            l = math.dist(a, b); k = max(1, round(l / piers)); q = [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k + 1)]
            if i in skip or l < .8: continue
            e = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); pts += [(*p, math.atan2(-e[1], e[0])) for p in q]
            for c, d in zip(q, q[1:]): B.run((c[0] + e[0] * .27, c[1] + e[1] * .27), (d[0] - e[0] * .27, d[1] - e[1] * .27), y)
        seen, out = set(), []
        for x, z, a in pts:
            if (round(x * 2), round(z * 2)) not in seen: seen.add((round(x * 2), round(z * 2))); out.append([r4(x), r4(y), r4(z), r4(a)])
        self.piers = getattr(self, "piers", []) + [out]; self.topped = getattr(self, "topped", []) + ([(urns, out)] if urns else [])

    def rail(self, a, b, y, every=.42, role="trim"):
        """a stretch of balustrade without piers"""
        from neoclassical import Balusters
        if self.bal is None: self.bal = {}
        self.bal.setdefault((every, role, round(y)), Balusters(h=1.05, every=every, post=.15, rail=(.26, .15), plinth=(.28, .2))).run(a, b, y)

    def _balusters(self):
        for k, ((_, role, _), B) in enumerate(sorted((self.bal or {}).items(), key=lambda t: t[0][2])):
            for n, d in B.parts(f"balustrade{k + 1 if k else ''}").items(): self.add(n, {q: v for q, v in d.items() if q != "_about"}, None, role)
        if getattr(self, "piers", None): self.add("balustrade piers", Mesh().box(0, 0, .54, .54, -.02, 1.12).box(0, 0, .66, .66, 1.05, 1.2).part(at=[p for L in self.piers for p in L]), None, "trim")
        by = {}
        for k, L in getattr(self, "topped", []): by.setdefault(k, []).extend([x, r4(y + 1.18), z, a] for x, y, z, a in L)
        for k, L in by.items(): self.add(f"roofline {k}s", TOPS[k]().part(at=L), None, "statue" if k == "figure" else "trim")

    def figures(self, name, at, h=2.2, ped=0.0, role="statue", kinds=("woman", "man"), poses=("contrapposto", "orator", "offering", "hand on hip"), style="greek", about=None, near=False, **kw):
        """figures on their pedestals: carved ones (statuary.py) where one comes near them or they are large, as many as a building may have; plain ones up on a roof"""
        if ped: [self.pedestal(x, z, y, h * .42, ped, "trim", a) for x, y, z, a in at]
        if getattr(self, "nstat", 0) + len(at) <= garden.MOST and (near or min(q[1] for q in at) < 16 or h > 2.9 or len(at) < 4):
            for i, (x, y, z, a) in enumerate(at): self.carve(name if len(at) == 1 else f"{name} {i + 1}", x, r4(y + ped), z, a, h, kinds[i % len(kinds)], garden.STONES.get(role, "limestone"), style, poses[i % len(poses)], about=about if not i else None, **kw)
        else: self.add(name, statue(h).part(at=[[x, r4(y + ped), z, a] for x, y, z, a in at]), about, role)

    def climb(self, name, top, way, w, y0, y1, run=.33, rise=.17, **kw):
        """a flight up to `top`, the middle of its last step's edge, from the side `way` (a yaw): its foot falls where its steps end"""
        n = max(2, math.ceil((y1 - y0) / rise - 1e-6)); return self.flight(name, (top[0] + math.sin(way) * n * run, top[1] + math.cos(way) * n * run), top, w, y0, y1, run=run, rise=rise, **kw)

    def horses(self, name, at, S=1.0, rider=False, role="bronze", about=None):
        """horses (components/equestrian, S 1: 1.6 m at the withers), `rider` with a man on them"""
        self.add(name, {"type": "component", "use": "components/equestrian", "params": {"S": S}, **({} if rider else {"build": HORSE}), "at": [[r4(v) for v in p] for p in at]}, about, role)

    def quadriga(self, name, at, S=1.6, role="bronze", about=None):
        """four horses abreast before a chariot, a winged driver in it; `at` [[x, y, z, yaw]] the chariot's middle"""
        H, K = [], [[x, r4(y), z, a] for x, y, z, a in at]
        for x, y, z, a in at: H += [[x + math.cos(a) * u + math.sin(a) * 1.7 * S, y, z - math.sin(a) * u + math.cos(a) * 1.7 * S, a + d] for u, d in ((-1.5 * S, -.12), (-.5 * S, -.04), (.5 * S, .04), (1.5 * S, .12))]
        self.horses(name, H, S, role=role, about=about); M = Mesh().box(0, -.2 * S, 1.5 * S, 1.3 * S, .25 * S, .5 * S).box(0, .4 * S, 1.5 * S, .12 * S, .5 * S, 1.3 * S)
        for s in (-1, 1): M.box(s * .72 * S, 0, .1 * S, .9 * S, .5 * S, 1.1 * S); M.rings([[(s * q, S * (.5 + .5 * math.cos(PI * i / 6)), S * (-.2 + .5 * math.sin(PI * i / 6))) for i in range(12)][::s] for q in (.78 * S, .9 * S)])
        for s in (-1, 1): M.rings([[(s * u * S, v * S, z * S) for u, v in ((.1, 1.9), (.9, 2.9), (1.0, 2.3), (.5, 1.5))][::s] for z in (-.5, -.4)])
        self.add(f"{name} chariot", M.part(at=K), None, role); self.add(f"{name} driver", statue(2.0 * S).part(at=[[x, r4(y + .48 * S), z, a] for x, y, z, a in at]), None, role)

    # ---- the ground
    def steps(self, name, at, w, y0, y1, run=.34, landing=1.6, about=None, role="paving"):
        """steps up to a door from y0 to y1 on three sides, their landing before the wall: `at` [x, z, yaw] on the wall's face"""
        if y0 <= .1: self.low = [*getattr(self, "low", []), name]
        n = max(1, round((y1 - y0) / .16)); M = Mesh(); rise = (y1 - y0) / n
        for i in range(n): d = landing + run * (n - 1 - i); M.box(0, d / 2 - .05, w + 2 * run * (n - 1 - i), d + .1, y0 + rise * i - (.25 if not i else .0), y0 + rise * (i + 1))
        self.add(name, M.part(at=[[r4(at[0]), 0, r4(at[1]), r4(at[2])]], walked=True), about, role)

    def slab(self, name, P, y0, y1, role="paving", hole=None, about=None, **kw):
        """ground on an outline; `hole` (x0, x1, z0, z1) left open"""
        P = P if area2(P) < 0 else P[::-1]; d = {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in P], **({"well": {"rect": [r4(hole[1] - hole[0]), r4(hole[3] - hole[2])], "at": [r4((hole[0] + hole[1]) / 2), r4((hole[2] + hole[3]) / 2)]}} if hole else {})}, "height": r4(y1 - y0), "walked": True, "railing": False, "at": [[0, r4(y0), 0, 0]], **kw}
        return self.add(name, d, about, role)

    def trees(self, kind, pts, name=None):
        K = self
        class D: add = staticmethod(lambda n, d, *a, **k: K.add(n, {q: v for q, v in d.items() if q != "_about"}, None, "bark" if "trunk" in n else "tree"))
        plant(D, kind, [p if len(p) == 3 else (p[0], 0, p[1]) for p in pts], name)

    def _raise(self, H, P, w, about=None, cuts=(), cell=3.0, wave=.16):
        """`hill` = (height, the top's outline, the slope's width, what it is, the ways cut into it as (from, to, half width) with each end (x, y, z); a fourth entry shuts one at its end, steep: a court), the grid, how uneven its foot is): everything lifted onto a hill of grass, its foot drawn out to the plain"""
        from massing import ground, inside_pt, line_dist
        for d in self.D.parts.values():
            if "lines" in d: d["lines"] = [[r4(v + H) if i % 3 == 1 else v for i, v in enumerate(l)] for l in d["lines"]]
            else: d["at"] = [[q[0], r4(q[1] + H), *q[2:]] for q in d.get("at") or [[0, 0, 0, 0]]]
        E = [*P, P[0]]; xs, zs = [p[0] for p in P], [p[1] for p in P]; far = lambda x, z: 0 if inside_pt((x, z), P) else line_dist((x, z), E); W = lambda x, z: w * (1 + wave * math.sin(.05 * x + 1) + wave * math.sin(.043 * z + 2))
        def f(x, z): t = max(0, min(1, far(x, z) / W(x, z))); return min([H * (1 - t * t * (3 - 2 * t)) - .3] + [H + a[1] + (b[1] - a[1]) * u - .35 + max(0, abs(v) - hw) * (8 if shut else .9) for a, b, hw, *shut in cuts for L in [math.hypot(b[0] - a[0], b[2] - a[2])] for u in [((x - a[0]) * (b[0] - a[0]) + (z - a[2]) * (b[2] - a[2])) / L ** 2] for v in [((x - a[0]) * (b[2] - a[2]) - (z - a[2]) * (b[0] - a[0])) / L] if u > 0 and (u < 1 or not shut)])
        m = w * 1.35; n = ground(self, "hill", (min(xs) - m, min(zs) - m, max(xs) + m, max(zs) + m), cell, f, lambda x, z, s: "grass" if -.25 < f(x, z) and far(x, z) > 0 or 0 < line_dist((x, z), E) < 6 else None, rocks=(), abouts={"grass": about}); self.roles["lawn"] = self.roles.get("lawn", []) + self.roles.pop("ground grass"); self.D.first(["hill grass", *[q for q in self.D.build if q != "hill grass"]]); return n

    # ---- the files
    def build(self):
        had = set(self.D.build); [self._house(n, h) for n, h in self.H.items()]; self.H.clear(); self.bodies = getattr(self, "bodies", []) + [n for n in self.D.build if n not in had]
    def done(self, about, *, era, region, paint, finish, signature=(), ground=("paving", "lawn", "gravel"), rules=(), site=None, **extra):
        """the asset with its finish: `paint` {role: a finish rule's keys, or (colour, its shade)} over PAINT's"""
        self._balusters(); self.grow(); g = lambda r: self.roles.get(r, []); pt = {**garden.PAINT, **dressing.PAINT, **PAINT, **paint}; f = lambda p: p if isinstance(p, dict) else {"color": p[0], "accent": p[1], "pat": "plain"}
        low = [n for r in ground for n in g(r) if n in getattr(self, "low", []) or self.D.parts.get(n, {}).get("type") == "prism" and self.D.parts[n]["at"][0][1] <= .01]; B = {n: i for i, n in enumerate([*low, *getattr(self, "bodies", [])])}
        def foot(n):
            d = self.D.parts[n]
            if "lines" in d: return min(q[1] for q in d["lines"]) + .3
            high = n.startswith(("balustrade", "roofline", "chimneys", "dormers")); return (max if high else min)(q[1] for q in d.get("at") or [[0, 0, 0]]) + .3 * (high - (n in g("lead"))) + ((max if high else min)(d["verts"][1::3]) if "verts" in d else 0)
        last = ("flowers' ", "lustres", "crossing ceiling", "dormers panes", "roofline urns", *getattr(self, "last", ())); late = lambda n: next((100 + i for i, w in enumerate(last) if w in n), None)      # (what hangs, or stands on several levels at once)
        self.D.first(sorted(self.D.build, key=lambda n: (n not in low, late(n) or (round(foot(n), 1) if n in self.D.parts else 99), B.get(n, 1e6))))      # from the ground up: nothing before what it stands on
        if hasattr(self, "hill"): self._raise(*self.hill)
        if miss := [r for r in self.roles if r not in pt]: print("  no paint for", miss)
        rooms = [n for n in self.roles.get("stone", []) if n in self.G] + [n for r in self.roles for n in self.roles[r] if n in self.G and r != "stone"]
        R = [*rules, {"parts": ["kind:glass"], "pattern": "glass/quarries", "palette": ["#55666e", "#4b5b63", "#61737b", "#586a72"], "turn": 90}, {"parts": rooms, "side": "in", **f(pt["inside"])}, *[{"parts": sorted(set(v)), **f(pt[r])} for r, v in self.roles.items() if r in pt and r != "stone"], {"parts": ["kind:moulding", "kind:column", "kind:bars"], **f(pt["trim"])}, *[{"parts": ["kind:tracery"], **f(pt["trim"])}], f(pt["stone"])]
        R = [{k: v for k, v in r.items()} for r in R]
        self.write(self.key, self.title, about, era, region, R, finish, {"color": "#cfc8ba", "accent": "#bdb5a6", "pat": "plain"}, site={"glazed": True, **(site or {})}, **({"signature": [n for n in signature if n in self.D.parts]} if signature else {}), **extra)


def dome(K, name, c, y, r, drum, h, n=24, lan=5.0, order=None, role="copper", w=1.4, sq=None, lrole=None, kind="dome"):
    """a dome over y: a square foot `sq` (side, height), its drum with a window in every other face, columns of an `order` before it, its shell and lantern; returns the lantern's tip"""
    if sq: K.house(f"{name}'s foot", rect(c[0] - sq[0] / 2, c[0] + sq[0] / 2, c[1] - sq[0] / 2, c[1] + sq[0] / 2), y - .2, [sq[1] + .2], [None], foot=0, t=1, roof=("none",)); y += sq[1]
    K.house(f"{name}'s drum", ngon(c, r, n), y - .1, [drum + .1], [win(w, drum * .18, drum * .62, 3, ROUND, {"head": False}, us=[0])], foot=0, t=.9, roof=("none",), role="trim" if order else "stone", blind=set(range(1, n, 2)) if n > 16 else set()); K.build()
    if sq: K.mass(f"{name}'s foot lead", rect(c[0] - sq[0] / 2 + .1, c[0] + sq[0] / 2 - .1, c[1] - sq[0] / 2 + .1, c[1] + sq[0] / 2 - .1), y - .35, y + .05, None, "lead", railing=False)
    if order: m = n // 2; q = r + .55; K.columns(f"{name}'s columns", [[r4(c[0] + q * math.sin(2 * PI * (k + .5) / m)), r4(y), r4(c[1] + q * math.cos(2 * PI * (k + .5) / m)), 0] for k in range(m)], drum * .86, r * .05, order=order); K.add(f"{name}'s cornice", Mesh().lathe([(r - .2, y + drum * .86), (r + 1.05, y + drum * .86), (r + 1.05, y + drum * .93), (r + 1.4, y + drum * .96), (r + 1.4, y + drum), (r - .2, y + drum + .02)], 32, *c).part(), None, "trim")
    y += drum; K.helm(name, [(*c, y)], r, h, kind, n, role=role, ball=False); top = y + h * (.93 if kind == "dome" else .96)
    if lan: K.helm(f"{name}'s lantern", [(*c, top)], r * .24, lan, "lantern", 8, role=lrole or role)
    return top + lan


def battle(K, name, P, y, closed=True, skip=(), h=1.5, every=1.9, t=.45, role="stone"):
    """a battlement along an outline's edge at y"""
    M = Mesh(); S = list(zip(P, P[1:] + P[:1])) if closed else list(zip(P, P[1:]))
    for i, (a, b) in enumerate(S):
        if i in skip: continue
        L = math.dist(a, b); e = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); q = (-e[1], e[0]); n = max(1, round(L / every)); w = L / n
        box = lambda u0, u1, y0, y1: M.rings([[(a[0] + e[0] * u + q[0] * v, yy, a[1] + e[1] * u + q[1] * v) for u, v in ((u0, 0), (u1, 0), (u1, t), (u0, t))] for yy in (y0, y1)])
        box(0, L, y - .05, y + h * .5); [box(w * (k + .22), w * (k + .78), y + h * .5, y + h) for k in range(n)]
    return K.add(name, M.part(), None, role)


def towers2(K, name, c, w, y0, st, W, cap, x, **kw):
    """a pair of church towers at -x and x"""
    for s, n in ((-1, "west"), (1, "east")): K.square(f"{n} {name}", (c[0] + s * x, c[1]), w, y0, st, W, **{"foot": 1, "t": 1.1, **kw})
    K.build(); t = y0 + sum(st); K.mass(f"{name}s' lead", rect(c[0] - x - w / 2 + .1, c[0] - x + w / 2 - .1, c[1] - w / 2 + .1, c[1] + w / 2 - .1), t - .3, t + .06, None, "lead", railing=False); K.mass(f"{name}s' lead east", rect(c[0] + x - w / 2 + .1, c[0] + x + w / 2 - .1, c[1] - w / 2 + .1, c[1] + w / 2 - .1), t - .3, t + .06, None, "lead", railing=False)
    K.helm(f"{name}s' helms", [(c[0] + s * x, c[1], t) for s in (-1, 1)], w * .46, cap[1], cap[0], cap[2] if len(cap) > 2 else 8, role=cap[3] if len(cap) > 3 else "roof")


HORSE = ["hindleg right", "foreleg left", "hindleg left", "body", "neck", "foreleg right", "head", "mane", "ear right", "ear left", "tail"]
TOPS = {"urn": lambda: Mesh().lathe([(.2, 0), (.1, .14), (.12, .24), (.3, .6), (.32, .8), (.2, .9), (.24, .98), (.08, 1.15), (.02, 1.4)], 10), "ball": lambda: Mesh().lathe([(.16, 0), (.08, .12), (.24, .3), (.3, .5), (.24, .7), (.05, .82)], 10), "figure": lambda: statue(2.1)}
PAINT = {"column": {"pattern": "stone/ashlar fine", "palette": "limestone"}, "trim": {"pattern": "stone/ashlar fine", "palette": "limestone"}, "roof": {"pattern": "roofs/slate", "palette": "slate"}, "lead": {"pattern": "roofs/sheet metal", "palette": "lead"}, "copper": {"pattern": "roofs/sheet metal", "palette": "copper"}, "dark": ("#2c2a28", "#211f1e"), "pane": ("#46545c", "#3a474e"),
         "floor": {"pattern": "floors/checker", "palette": "marble-grey"}, "ceiling": {"pattern": "stone/plaster", "palette": "plaster-white"}, "inside": {"pattern": "stone/plaster", "palette": "plaster-white"}, "timber": {"pattern": "timber/boards", "palette": "oak"}, "iron": ("#3a3836", "#2c2b29"), "gilt": {"pattern": "roofs/gold leaf", "palette": "gold"},
         "water": ("#3c5a55", "#2f4a46"), "statue": {"pattern": "stone/marble", "palette": "carrara"}, "bronze": ("#4f5f56", "#3e4c45"), "paving": {"pattern": "floors/flagstones", "palette": "granite"}, "gravel": garden.PAINT["sand"], "lawn": {"pattern": "materials/grass", "palette": "lawn"}, "dressed": {"pattern": "stone/ashlar fine", "palette": "limestone"},
         "bark": {"pattern": "timber/bark", "palette": "oak-grey"}, "stone": {"pattern": "stone/ashlar", "palette": "limestone"}, "brick": {"pattern": "stone/brick", "palette": "brick"}}
