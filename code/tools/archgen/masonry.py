"""masonry.py -- WALLED BUILDINGS OF THE 19TH CENTURY AND THEIR FORERUNNERS, THE SHARED PIECES (2027-01-01): `Hall` is skyline.py's tower class with the things a house of stone wants:
storeys with rows of windows, mouldings round any plan, domes of several outlines on their drums, towers with a belfry, gables, crosses. Used by domed_churches.py, palaces_west.py and cairo.py."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skyline import *
from skyline import High
from meshkit import Mesh, Solid, mitre
from modern_forms import rect, side, Mesh_box, Mesh_cyl, WATER, GREEN, LAWN
from kit import r4, at, plant
from towers_east import tube
import setting
RND, PNT, KEEL = {"profile": "semicircular"}, {"profile": "pointed", "spread": .5}, {"profile": "keel"}
GOLD = lambda *p: {"parts": list(p), "pattern": "roofs/gold leaf", "moss": False}
PLAIN = lambda parts, c, a, pat="plaster": {"parts": list(parts), "color": c, "accent": a, "pat": pat, "moss": False}
# a dome's outline over its springing, in radii
DOMES = {"half": [(math.cos(Q * i / 10), math.sin(Q * i / 10)) for i in range(10)] + [(.02, 1.0)], "low": [(math.cos(Q * i / 9), .72 * math.sin(Q * i / 9)) for i in range(9)] + [(.02, .72)],
         "helmet": [(1, 0), (1.03, .15), (1.02, .35), (.95, .6), (.8, .85), (.6, 1.07), (.38, 1.25), (.18, 1.42), (.07, 1.62), (.02, 1.8)],
         "onion": [(.84, 0), (1.02, .14), (1.14, .34), (1.16, .52), (1.08, .74), (.9, .98), (.66, 1.22), (.42, 1.46), (.23, 1.7), (.1, 1.98), (.03, 2.3)],
         "point": [(1, 0), (1.0, .2), (.96, .45), (.85, .72), (.67, .97), (.45, 1.17), (.22, 1.32), (.02, 1.42)], "bulb": [(1, 0), (1.08, .18), (1.12, .4), (1.07, .64), (.92, .88), (.68, 1.1), (.4, 1.28), (.16, 1.42), (.02, 1.52)],
         "tent": [(1, 0), (.12, 2.6), (.1, 2.62)]}
CROSS = {"rus": ((0, 1, 1.0), (.42, 0, .74), (.22, 0, .9), (.26, 0, .34)), "lat": ((0, 1, 1.0), (.36, 0, .68)), "none": ()}


class Hall(High):
    """`y` the floor; walls `t` thick"""
    def storey(self, nm, P, y, h, t=.8, win=None, doors={}, glass=True, about=None, skip=()):
        """a walled storey on the plan P: on each side windows `win` = (bay, width, sill, springing, head), a door in the sides of `doors` {edge: [(where, width, springing, head)...]}"""
        C = cw(P); f = {}
        for i, l in lengths(C):
            D = [{"at": r4(d[0]), "width": d[1], "sill": 0, "springing": d[2], "head": d[3] if len(d) > 3 else RND, "glass": False} for d in doors.get(i, ())]; W = []
            if win and i not in skip and l > win[1] + 2.2 * t:
                n = max(1, int((l - 1.2 * t) / win[0])); b = (l - 1.2 * t) / n; W = [{"at": r4(b * (k - (n - 1) / 2)), "width": win[1], "sill": win[2], "springing": win[3], "head": win[4], "glass": glass} for k in range(n)]
            f[str(i)] = [w for w in W if all(abs(w["at"] - d["at"]) > (w["width"] + d["width"]) / 2 + .25 for d in D)] + D
        self.room(nm, C, y, h, {k: v for k, v in f.items() if v}, t=t, about=about); return C, f
    def frames(self, nm, C, f, y, d=.22, out=.1, keel=False, about=None):
        """a raised surround round every opening of a storey"""
        by = {}
        for i, l in lengths(C):
            a, b = C[i], C[(i + 1) % len(C)]; u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n_ = (u[1], -u[0]) if _out(C, a, b, u) else (-u[1], u[0])
            for o in f.get(str(i), []): m = l / 2 + o["at"]; by.setdefault((o["width"], o["sill"], o["springing"], o["head"]["profile"]), []).append(at(a[0] + u[0] * m + n_[0] * out, y, a[1] + u[1] * m + n_[1] * out, math.atan2(*n_)))
        for k, ((w, s, p, h), pl) in enumerate(sorted(by.items())):
            r = w / 2; top = lambda q: [(q * math.cos(math.pi * i / 10), p + (q if h != "flat" else q - r) * math.sin(math.pi * i / 10) * (1 if h != "pointed" else 1.25)) for i in range(11)] if h != "flat" else [(q, p + q - r), (-q, p + q - r)]
            self.A(f"{nm} {k + 1}", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in [(r + d, s), *top(r + d), (-r - d, s), (-r, s), *top(r)[::-1], (r, s)]], "t": out + .05, "at": pl}, about=about if not k else None)
    def trim(self, nm, P, y, prof, about=None, gap=None, **kw):
        """a moulding round the plan P: its outline [(out, up)...] closed; `gap` ([sides' directions], half a width): broken off at the doors in those sides' middles"""
        f = mitre(P)
        if gap:
            C = cw(P); n = len(C); g = mitre(C); G_ = [g(e) for e, _ in prof]; D_, M = sorted((side(C, d), d) for d in gap[0]), Mesh()
            def jamb(i, d, s):
                (ax, az), (bx, bz) = C[i], C[(i + 1) % n]; l = math.dist((ax, az), (bx, bz)); mx, mz = (ax + bx) / 2 + s * gap[1] * (bx - ax) / l, (az + bz) / 2 + s * gap[1] * (bz - az) / l; return [(mx + e * d[0], y + v, mz + e * d[1]) for e, v in prof]
            for (i, d), (i2, d2) in zip(D_, D_[1:] + D_[:1]): M.rings([jamb(i, d, 1), *[[(q[(i + 1 + k) % n][0], y + v, q[(i + 1 + k) % n][1]) for q, (_, v) in zip(G_, prof)] for k in range((i2 - i - 1) % n + 1)], jamb(i2, d2, -1)])
            self.A(nm, M.part(at=O, **kw), about=about); return
        self.A(nm, Mesh().rings([[(x, y + v, z) for x, z in f(e)] for e, v in prof], loop=True).part(at=O, **kw), about=about)
    def cornice(self, nm, P, y, h=.9, o=.6, about=None): self.trim(nm, P, y, [(-.3, 0), (.12, 0), (.18, h * .3), (o * .7, h * .55), (o, h * .7), (o, h), (-.3, h)], about=about)
    def row(self, nm, P, y, pitch, outline, t=.3, out=.1, about=None, skip=lambda x, z: False):
        """one plate after another along a plan (an arcature, a merlon, a dentil)"""
        pl = []
        for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]):
            l = math.dist((x0, z0), (x1, z1)); n = round((l - .1) / pitch)
            if n < 1: continue
            u = ((x1 - x0) / l, (z1 - z0) / l); n_ = (u[1], -u[0]) if _out(P, (x0, z0), (x1, z1), u) else (-u[1], u[0]); pl += [at(x0 + u[0] * l * (k + .5) / n + n_[0] * out, y, z0 + u[1] * l * (k + .5) / n + n_[1] * out, math.atan2(*n_)) for k in range(n) if not skip(x0 + u[0] * l * (k + .5) / n, z0 + u[1] * l * (k + .5) / n)]
        self.A(nm, {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in outline], "t": t, "at": pl}, about=about)
    def lid(self, nm, P, y0, y1, hole=None, walked=False, about=None, flat=True):
        """a slab over P, `hole` (x, z, r) open in it"""
        p = {"points": [[r4(x), r4(z)] for x, z in cw(P)[::-1]]}
        if hole: p["well"] = {"radius": r4(hole[2]), "sides": 24, "at": [hole[0], hole[1]]}
        self.A(nm, {"type": "prism", "plan": p, "height": r4(y1 - y0), "flatRoof": flat, "railing": False, "at": [at(0, y0, 0)], **({"walked": True} if walked else {})}, about=about)
    def dome(self, nm, places, R_, y, hd, style="half", n=12, win=(.34, .2, .62), t=.5, k=1.0, cross=("rus", 2.2), ribs=0, hollow=False, about=None, sides=32, lantern=None, glass=True):
        """domes of one size at `places` [(x, z)...]: a drum hd high with n windows (share of the face, sill, springing as shares of hd), the dome over it, its ball and cross. Returns the cross's head"""
        pl = [at(x, y, z) for x, z in places]
        if hd > .2:
            w = 2 * R_ * math.sin(math.pi / n); self.A(f"{nm} drum", {"type": "enclosure", "plan": {"sides": n, "radius": r4(R_)}, "thickness": r4(t), "height": r4(hd), "interior": hollow, "openings": [], "faces": {str(i): [{"at": 0, "width": r4(w * win[0]), "sill": r4(hd * win[1]), "springing": r4(min(hd * win[2], hd * .94 - w * win[0] / 2)), "head": RND, "glass": glass}] for i in range(n)} if win else {}, "at": pl}, about=about)
            if not hollow: self.A(f"{nm} drum core", {"type": "column", "radius": r4(R_ * .72), "height": r4(hd), "sides": n, "at": pl})
            self.A(f"{nm} drum cornice", turned([(R_ * .98, hd - .45), (R_ + .12, hd - .4), (R_ + .35, hd - .1), (R_ + .35, hd + .12), (R_ * .8, hd + .12), (R_ * .8, hd - .45)] if not hollow else [(R_ - t, hd - .02), (R_ * .98, hd - .45), (R_ + .12, hd - .4), (R_ + .35, hd - .1), (R_ + .35, hd + .12), (R_ - t, hd + .12)], sides).part(at=pl))
        v0 = hd + .1 if hd > .2 else 0; pr = [(max(.02, r * R_ * .98), v0 + h * R_ * k) for r, h in DOMES[style]]; sk = [(max(.01, r - .22), h - (.2 if r < R_ * .5 else .05)) for r, h in pr[::-1]]
        self.A(f"{nm} dome", (turned(pr + sk, sides if style != "tent" else 8) if hollow else Mesh().rings([circ(r, h, sides if style != "tent" else 8) for r, h in pr])).part(at=pl), about=None if hd > .2 else about); top = pr[-1][1]
        if ribs: self.A(f"{nm} ribs", rails([[a[0] * math.sin(q), a[1], a[0] * math.cos(q), b[0] * math.sin(q), b[1], b[0] * math.cos(q)] for a, b in zip(pr, pr[1:]) for q in [T2 * (j + .5) / ribs for j in range(ribs)]], max(.05, R_ * .022)) | {"at": pl})
        if lantern: rl = R_ * lantern[0]; i = next(i for i in range(1, len(pr)) if pr[i][0] < rl); (ra, va), (rb, vb) = pr[i - 1], pr[i]; top = self.dome(f"{nm} lantern", places, rl, y + va + (vb - va) * (ra - rl) / (ra - rb) - .15, R_ * lantern[1], lantern[2] if len(lantern) > 2 else "half", 8, t=.2, cross=cross, about=None) - y; return y + top
        kind, c = cross
        if c: M = Mesh(); M.lathe([(.05, top - .3), (.05 * c, top), (.12 * c, top + .08 * c), (.05 * c, top + .2 * c)], 8); [M.box(0, 0, .055 * c if not w else 2 * w * c, .055 * c, top + (.0 if not w else h * c), top + (h * c if not w else h * c + .06 * c)) for w, _, h in CROSS[kind]]; self.A(f"{nm} cross", M.part(at=pl))
        return y + top + c
    def belfry(self, nm, places, w, y0, y1, hb, style="helmet", t=.7, k=1.0, cross=("rus", 2.0), about=None, clock=False, cap=.47, hs=None):
        """square towers w wide: a shaft from y0 to y1, an open stage for the bells hb high, a cap of `style` `cap` of the width in radius"""
        pl = [at(x, y0, z) for x, z in places]; self.A(f"{nm} shaft", box(w, w, r4(y1 - y0), pl), about=about); up = [at(x, y1, z) for x, z in places]; o_ = {"at": 0, "width": r4(w * .42), "sill": .9, "springing": r4(min(hb * .62, hb - w * .21 - .3)), "head": RND, "glass": False}
        self.A(f"{nm} ledge", box(w + .8, w + .8, .45, [at(x, y1 - .44, z) for x, z in places])); self.A(f"{nm} stage", {"type": "enclosure", "plan": {"rect": [w * .94, w * .94]}, "thickness": t, "height": r4(hb), "openings": [], "faces": {str(i): [o_] for i in range(4)}, "at": up}, about="the stage for the bells")
        yb = y1 + min(hb - .22, o_["springing"] + w * .21 + .05); self.A(f"{nm} beam", box(w * .9, .2, .25, [at(x, yb, z) for x, z in places])); self.A(f"{nm} bell", Mesh().lathe([(.16, 1.25), (.3, 1.2), (.42, .7), (.66, .1), (.7, 0)], 14).part(at=[at(x, yb - 1.2, z) for x, z in places]))
        self.A(f"{nm} head", box(w + .7, w + .7, .5, [at(x, y1 + hb - .02, z) for x, z in places])); return self.dome(f"{nm} cap", places, w * cap, y1 + hb + .46, hs if hs is not None else w * .25, style, 8, None, k=k, cross=cross)
    def gables(self, nm, places, w, h, t, kind="round", about=None):
        """a wall's head over each place (x, y, z, yaw): round (a zakomara), keel or a triangle, w wide and h high, t deep behind its face"""
        o_ = {"round": [(w / 2 * math.cos(math.pi * i / 14), h * math.sin(math.pi * i / 14)) for i in range(15)], "keel": [(w / 2 * (1 - q) ** .62 * (1 if q < .99 else 0), h * (.78 * q + .22 * q ** 6)) for q in [i / 9 for i in range(10)]], "tri": [(w / 2, 0), (0, h)]}[kind]
        if kind == "keel": o_ = o_ + [(-x, y) for x, y in o_[::-1][1:]]
        if kind == "tri": o_ = [(w / 2, 0), (0, h), (-w / 2, 0)]
        pl = [at(*p) for p in places]; self.A(nm, {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in o_], "t": t, "at": pl}, about=about)
        g = lambda k: [(x * k, y * k) for x, y in o_]; self.A(f"{nm} rims", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in g(1.05) + g(.9)[::-1]], "t": .35, "at": [at(x + math.sin(a) * .12, y - .02, z + math.cos(a) * .12, a) for x, y, z, a in places]})
    def house(self, nm, P, y, levels_, door=None, t=.9, corn=(1.0, .7), about=None):
        """a house on the plan P: `levels_` its storeys from the ground up [(height, bay, window width, sill, springing, head)], solid behind dark panes but for the ground storey when it has a
        `door` [(edge direction, [(where, width, springing, head)...])...]: that one is a hall. Mouldings between the storeys, a cornice on top. Returns the top"""
        y0 = y; C = cw(P)
        for k, (h, bay, w, s, p, hd) in enumerate(levels_):
            n = f"{nm} {k + 1}" if k else nm; pane = self._head(w / 2, s, p, hd)
            if k == 0 and door:
                D = {d if isinstance(d, int) else side(P, d): L for d, L in door}; Cc, f = self.storey(n, P, y, h, t, (bay, w, s, p, hd) if w else None, D, about=about); self.frames(f"{n} surrounds", Cc, f, y, d=min(.28, w * .18) if w else .25, out=.12)
                if w and getattr(self, "glazed", False): self._bars(n, C, y, bay, w, s, p, lambda out: [at(a[0] + (b[0] - a[0]) * (.5 + o["at"] / l) + u_[0] * out, y, a[1] + (b[1] - a[1]) * (.5 + o["at"] / l) + u_[1] * out, math.atan2(*u_)) for i, l in lengths(Cc) for a, b in [(Cc[i], Cc[(i + 1) % len(Cc)])] for u_ in [((b[1] - a[1]) / l, -(b[0] - a[0]) / l) if _out(Cc, a, b, 0) else (-(b[1] - a[1]) / l, (b[0] - a[0]) / l)] for o in f.get(str(i), []) if o["sill"]])
            else:
                self.lid(n, P, y, y + h, None, about=about if not k else None)
                if w:
                    self.row(f"{n} panes", C, y, bay, pane, t=.12, out=.02); d = min(.28, w * .18); self.row(f"{n} surrounds", C, y, bay, self._ring(w / 2, d, s, p, hd), t=.3, out=.14)
                    if getattr(self, "glazed", False): self._bars(n, C, y, bay, w, s, p)
            y += h
            if k < len(levels_) - 1: self.trim(f"{n} course", P, y - .2, [(-.1, 0), (.2, 0), (.28, .3), (-.1, .3)])
        if corn: self.cornice(f"{nm} cornice", P, y - corn[0] + .02, corn[0], corn[1])
        if door and len(levels_) == 1: self.lid(f"{nm} ceiling", grow_in(P, .05), y - .25, y + .01)
        return y
    def _bars(self, n, C, y, bay, w, s, p, places=None):
        """casements in a row of windows: a mullion and a transom at the springing, a thin bar below it (a Hall whose `glazed` is set); `places(out)`: where a storey's own windows are"""
        v, t, u = w / 2 + .01, .07, .045; m = (s + p) / 2; put = lambda nm, o, t, out: self.A(nm, {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in o], "t": t, "at": places(out)}) if places else self.row(nm, C, y, bay, o, t=t, out=out)
        put(f"{n} casements", [(-t, s), (t, s), (t, p - t), (v, p - t), (v, p + t), (-v, p + t), (-v, p - t), (-t, p - t)], .16, .07)
        for k, q in enumerate((-1, 1)): put(f"{n} glazing bars {k + 1}", [(q * v, m - u), (q * v, m + u), (q * t, m + u), (q * t, m - u)][::q], .14, .05)
    def _head(self, r, s, p, hd):
        """a window's outline: half width r, sill s, springing p, its head"""
        k = hd["profile"]; top = [(r * math.cos(math.pi * i / 10), p + r * math.sin(math.pi * i / 10) * (1.3 if k != "semicircular" else 1) * (1 if k == "semicircular" else (1 - .16 * math.sin(math.pi * i / 10 * 2) ** 2))) for i in range(11)] if k != "flat" else [(r, p), (-r, p)]; return [(r, s), *top, (-r, s)]
    def _ring(self, r, d, s, p, hd): a = self._head(r + d, s - (d if s > .3 else 0), p + (d if hd["profile"] == "flat" else 0), hd); return a + [(-r, s), *self._head(r, s, p, hd)[1:-1][::-1], (r, s)]
    def roof(self, nm, P, y, h, kind="hip", over=.5, about=None, cut=None):
        """a roof over the rectangle P (its bounds): hip, gable (ridge along the longer side), mansard, pyramid (`cut`: its flat top's half width), barrel"""
        X = [p[0] for p in P]; Z = [p[1] for p in P]; x0, x1, z0, z1 = min(X) - over, max(X) + over, min(Z) - over, max(Z) + over; w, d = x1 - x0, z1 - z0; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; B = lambda e, f, yy: [(cx - e, yy, cz - f), (cx + e, yy, cz - f), (cx + e, yy, cz + f), (cx - e, yy, cz + f)]; a, b = w / 2, d / 2; m = min(a, b)
        R_ = {"hip": [B(a, b, y), B(a, b, y + .15), B(a - m + .03, b - m + .03, y + h)], "gable": [B(a, b, y), B(a, b, y + .15), B(a if a >= b else .03, b if b > a else .03, y + h)], "pyramid": [B(a, b, y), B(a, b, y + .15), B(cut or .05, cut or .05, y + h)], "mansard": [B(a, b, y), B(a, b, y + .2), B(a - m * .22, b - m * .22, y + h * .78), B(a - m * .18, b - m * .18, y + h * .8), B(a - m * .9, b - m * .9, y + h)]}[kind]
        self.A(nm, Mesh().rings(R_).part(at=O), about=about); return y + h
    def kiosk(self, nm, places, r, y, h, n=6, style="onion", k=.8, col=.13, cross=("none", 0), about=None):
        """little open pavilions (a chhatri): n posts, a broad eave, a dome"""
        pl = [at(x, y, z) for x, z in places]; self.A(f"{nm} posts", Mesh_cyl([(r * math.sin(T2 * (i + .5) / n), r * math.cos(T2 * (i + .5) / n), r * col, 0, h) for i in range(n)]).part(at=pl), about=about); self.A(f"{nm} floor", {"type": "column", "radius": r4(r * 1.15), "height": .18, "sides": n * 2, "at": pl})
        self.A(f"{nm} eave", Mesh().rings([circ(r * 1.05, h - .02, n * 2), circ(r * 1.5, h + .02, n * 2), circ(r * 1.5, h + .12, n * 2), circ(r * 1.0, h + .3, n * 2)]).part(at=pl)); return self.dome(nm, places, r * .98, y + h + .2, 0, style, k=k, cross=cross, sides=20)
    def turret(self, nm, places, r, y0, y1, n=8, cap="point", capk=1.0, crown=None, rings=(), cross=("none", 0), slit=True, flare=.18, about=None):
        """round or many-sided towers: a shaft with rings round it, a broader head, a cap (a dome's outline, or 'cone' so many radii high, or None: battlements)"""
        H_ = y1 - y0; pl = [at(x, y0, z) for x, z in places]; hd = min(H_ * .25, r * 1.6); M = Mesh(); M.rings([circ(a, b, n) for a, b in ((r, 0), (r, H_ - hd - r * .3), (r * (1 + flare), H_ - hd), (r * (1 + flare), H_))]); self.A(nm, M.part(at=pl), about=about)
        if slit: w = min(.5, r * .3); k_ = 4 if n in (4, 8, 12, 16) else 3; self.A(f"{nm} lights", {"type": "screen", "outline": [[r4(a), r4(b)] for a, b in self._head(w, 0, min(hd * .5, 1.8), RND)], "t": .12, "at": [at(x + r * (1 + flare) * math.sin(q), y0 + H_ - hd * .85, z + r * (1 + flare) * math.cos(q), q) for x, z in places for q in [T2 * i / k_ for i in range(k_)]]})
        for j, q in enumerate(rings): self.A(f"{nm} ring {j + 1}", turned([(r * .96, 0), (r + .22, .08), (r + .22, .35), (r * .96, .45)], n).part(at=[at(x, y0 + H_ * q, z) for x, z in places]))
        R_ = r * (1 + flare)
        if cap is None: m = max(6, n); self.A(f"{nm} merlons", Mesh_box([((R_ - .2) * math.sin(T2 * i / m), (R_ - .2) * math.cos(T2 * i / m), max(.5, R_ * .32), max(.5, R_ * .32), H_ - .02, H_ + .95) for i in range(m)]).part(at=pl)); return y1 + .95
        if cap == "cone": self.A(f"{nm} cap", Mesh().rings([circ(R_ + .35, H_ - .02, max(n, 8)), circ(R_ + .35, H_ + .1, max(n, 8)), circ(.04, H_ + R_ * capk, max(n, 8))]).part(at=pl)); return y1 + R_ * capk
        return self.dome(nm, places, R_ * .98, y1 - .02, 0, cap, k=capk, cross=cross, sides=max(16, n))
    def arcade(self, nm, a, b, y, h, n, pier, t=.6, head="round", about=None, out=0.0, full=False):
        """an open arcade from a to b [(x, z)], its front to the left of the way seen from above with +z down... (to the south when it runs to +x); a pier in every bay's middle, or `full`: a whole arch in it, half a pier at either end"""
        l = math.dist(a, b); bw = l / n; u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); nn = (-u[1], u[0]); r = (bw - pier) / 2; f = {"round": 1.0, "pointed": 1.25, "flat": 0, "low": .5, "cusp": 1.2}[head]; A_ = [(bw / 2 - .004 - r * math.cos(t_), h - .45 - r * f + r * f * math.sin(t_) * (1 - (.1 * abs(math.sin(5 * t_)) if head == "cusp" else 0))) for t_ in [Q * i / (8 if head != "cusp" else 15) for i in range((8 if head != "cusp" else 15) + 1)]] if f else [(pier / 2, h - .6), (bw / 2 - .004, h - .6)]
        R_ = [(pier / 2, 0), *A_, (bw / 2 - .004, h)]
        if full: R_ = [(bw / 2 - p, q) for p, q in R_]; R_[-1] = (bw / 2 - .002, h); R_ = [R_[-1], (bw / 2 - .002, 0), *R_[:-1]]
        self.A(nm, {"type": "screen", "outline": [[r4(p), r4(q)] for p, q in R_ + [(-p, q) for p, q in R_[::-1]]], "t": t, "at": [at(a[0] + u[0] * bw * (i + .5) + nn[0] * (out + t / 2), y, a[1] + u[1] * bw * (i + .5) + nn[1] * (out + t / 2), math.atan2(*nn)) for i in range(n)]}, about=about)
    def arches(self, *a, **k): self.arcade(*a, full=True, **k)
    def merlons(self, nm, P, y, kind="square", pitch=1.6, h=1.1, t=.4, about=None):
        o_ = {"square": [(pitch * .28, -.05), (pitch * .28, h), (-pitch * .28, h), (-pitch * .28, -.05)], "swallow": [(pitch * .3, -.05), (pitch * .3, h), (pitch * .12, h * .86), (0, h * .62), (-pitch * .12, h * .86), (-pitch * .3, h), (-pitch * .3, -.05)], "leaf": [(pitch * .32, -.05), (pitch * .36, h * .35), (pitch * .2, h * .68), (0, h), (-pitch * .2, h * .68), (-pitch * .36, h * .35), (-pitch * .32, -.05)], "step": [(pitch * .4, -.05), (pitch * .4, h * .4), (pitch * .22, h * .4), (pitch * .22, h), (-pitch * .22, h), (-pitch * .22, h * .4), (-pitch * .4, h * .4), (-pitch * .4, -.05)]}[kind]; self.row(nm, P, y, pitch, o_, t=t, out=-.05, about=about)
    def chairs(self, pts): self.items("benches", "furniture/bench", [(*p,) for p in pts])
    def finish(self, about, rules, stone, year, region, first=("ground",), last=(), site=None, tool="masonry.py", **facts):
        D = self.D.parts; last = [n for n in last if n in D]; up = [n for n in D if n not in last and not n.startswith("iconostasis") and n.endswith((" bell", " drum", " drum core", " drum cornice", " dome", " ribs", " cross"))]                  # (a dome stands drum, cornice, shell, ribs, lantern: as they were made)
        tip = [n for n in D if n.endswith(("finial", "eagles", "eagle", "angel", "ball", "balls", "crown"))]; order(self, [n for n in first if n in D], [n for n in last + up if n not in tip] + tip); g = [n + " glass" for n, p in D.items() if p["type"] == "enclosure" and any(o.get("glass") for f in p.get("faces", {}).values() for o in f)]
        rules = [{**r, "parts": [n for p in r["parts"] for n in D if n == p or (p[-1] == "*" and n.startswith(p[:-1])) or n.startswith(p + " ") and n[len(p) + 1:].isdigit()] + [p for p in r["parts"] if p.endswith(" glass") or p.endswith((" shafts", " capitals", " bases", " abaci")) and p not in D and p.rsplit(" ", 1)[0] in D]} if "parts" in r else r for r in rules]
        setting.hung(self); self.write(f"{about} (code/tools/archgen/{tool})", [*setting.looks(self), *([{"parts": g, "color": "#5d7078", "accent": "#4c5e66", "pat": "plaster", "opacity": .55, "moss": False}] if g else []), *[r for r in rules if r.get("parts", 1)], *([SHAFT] if self.shafts else [])], {"color": stone[0], "accent": stone[1], "pat": "plaster", "moss": False}, era=year, region=region, facts={k: {"value": v, "src": "Wikipedia"} for k, v in facts.items()}, **({"site": site} if site else {}))
def grow_in(P, d): return mitre(cw(P))(-d)
def _out(P, a, b, u):
    """does (u1, -u0) point out of the plan P from its edge a-b?"""
    s = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(P, P[1:] + P[:1])); return s > 0
def crossed(a, b, c, pf=0, pb=0, ps=0, cz=None):
    """a square 2a by 2b whose four arms, 2c wide, stand out pf to the front, pb to the back and ps at the sides"""
    d = cz if cz is not None else c; P = [(-c, b + pf), (c, b + pf), (c, b), (a, b), (a, d), (a + ps, d), (a + ps, -d), (a, -d), (a, -b), (c, -b), (c, -b - pb), (-c, -b - pb), (-c, -b), (-a, -b), (-a, -d), (-a - ps, -d), (-a - ps, d), (-a, d), (-a, b), (-c, b)]; out = []
    for p in P:
        if not out or math.dist(p, out[-1]) > .02: out.append(p)
    return [p for i, p in enumerate(out) if abs((p[0] - out[i - 1][0]) * (out[(i + 1) % len(out)][1] - p[1]) - (p[1] - out[i - 1][1]) * (out[(i + 1) % len(out)][0] - p[0])) > 1e-6]
