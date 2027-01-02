"""kremlins.py -- THE KREMLINS OF KAZAN, ASTRAKHAN, PSKOV AND TULA on their surveyed lines (2027-01-01): the walls and their walk by curtain.py, gate towers, swallow-tailed merlons, tents of boards,
and what stands inside, shut: cathedrals (`church`), bell towers (`tiers`), palaces (`range_`). Lines and towers (c) OpenStreetMap contributors, ODbL 1.0 (osm/<name>.json), straightened to metres about
the middle; x east, z south. Level ground: the hills are NOT BUILT. Heights of towers MEASURED where the survey or Wikipedia has them, the rest ESTIMATED.
    python3 code/tools/archgen/kremlins.py [name...]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from masonry import *
from curtain import Curtain, Works
import pskov_town
WOOD = {"pattern": "roofs/fish scale", "palette": ["#7a6a55", "#6a5b48", "#8a7a64", "#584b3a"], "moss": False}

def ng(r, y, n, g=.5): return [(r * math.sin(T2 * (i + g) / n), y, r * math.cos(T2 * (i + g) / n)) for i in range(n)]


class Kremlin(Hall):
    def __init__(self, key, name, line, H, T=3.0, merlon=1.5, gates=(), towers=(), flights=5, clear=8):
        super().__init__(key, name); self.line, self.H_, self.T_ = line, H, T; self.g0 = G; self.mat = {"wall": [], "trim": [], "dark": [], "green": [], "gold": [], "wood": [], "blue": [], "lead": [], "red": [], "white": [], "pink": []}
        q = mitre(line); self.lid("ground", q(clear), 0, G, walked=True, about="the ground about the walls, here level"); self.W = W = Works(self.D); self.C = C = Curtain(W, "wall", line, closed=True, ref="outer", T=T, H=H, ground=G, sink=.1, breast=.9, merlon=merlon, tp=.6, step=2.4, crenel=.8, sweep_step=6.0, about=f"THE WALL, {H:g} m to its walk, swallow-tailed merlons on it")
        self.caps = []; self.gt = []
        for t in towers: self.tower_(*t)
        for g in gates: self.gt.append(g); C.gate(g[0], g[1], width=g[2].get("way", 4.2), height=g[2].get("high", 4.8), length=g[2].get("way", 4.2) + 2.4, about=g[2].get("about"))
        C.flights_auto(flights)
        W.flush(); self.swallow(); self.mat["wall"] += [n for n in self.D.parts if n not in ("ground",)]
        for nm, p, k in self.gt: self.gatetower(nm, p, k)
        for f in self.caps: f()

    def tower_(self, nm, p, R, over, tent, kind="round", tip=None, size=None, about=None, peak=0):
        """a tower on the wall: `over` its rise over the walk, `tent` its roof's height; a second little tent's stage `peak` on it"""
        C = self.C; tw = C.tower(nm, p, R=R, kind=kind, **({"size": size} if size else {"e": R * .35}), over=over, roof=None, loops=True, about=about, stair=False); c = tw["c"]; y = G + self.H_ + over; yaw = math.atan2(-tw["frame"][1][1], tw["frame"][1][0])
        def cap():
            n = 16 if kind == "round" else 4; w = (R if kind == "round" else max(size[0], tw["vf"] - tw["vb"]) / 2 * 1.4142); M = Mesh(); M.rings([ng(w + .55, 1.55, n, .5), ng(w + .55, 1.7, n, .5), ng(.03 if not peak else w * .34, 1.7 + tent * (.72 if peak else 1), n, .5)]); P_ = [at(c[0], y, c[1], yaw)]
            self.put("wood", f"{nm} posts", Mesh_cyl([((R - .7) * math.sin(T2 * i / 8), (R - .7) * math.cos(T2 * i / 8), .16, -.05, 1.7) for i in range(8)]).part(at=P_))
            self.put("wood", f"{nm} tent", M.part(at=P_), None)
            if peak: a = w * .34; z = 1.7 + tent * .72; M = Mesh().rings([ng(a * .9, z - .3, n, .5), ng(a * .9, z + peak, n, .5)]); self.put("wood", f"{nm} lookout", M.part(at=P_)); self.put("wood", f"{nm} lookout roof", Mesh().rings([ng(a * 1.3, z + peak - .02, n, .5), ng(a * 1.3, z + peak + .1, n, .5), ng(.02, z + peak + tent * .42, n, .5)]).part(at=P_))
        self.caps.append(cap)

    def put(self, m, nm, d, about=None): self.A(nm, d, about=about); self.mat[m].append(nm); return nm

    def swallow(self):
        """the merlons given their two horns"""
        for n, d in list(self.D.parts.items()):
            if n.startswith("merlons"):
                w, l, h = d["width"], d["length"], d["height"]; o = [(l / 2, 0), (l / 2, h), (l * .2, h * .84), (0, h * .62), (-l * .2, h * .84), (-l / 2, h), (-l / 2, 0)]
                m = Mesh(); m.rings([[(s * w / 2, y, z) for z, y in o] for s in (-1, 1)]); self.D.parts[n] = {**m.part(at=d["at"]), "_about": "SWALLOW-TAILED MERLONS, as Italian builders brought them to Moscow"}

    def gatetower(self, nm, p, k):
        """a square tower over a gate in the wall, hollow, the walk going through it: w wide, d deep, h to its head; `up` storeys on it [(width share, height)...], a tent, a star"""
        C = self.C; s = C.s_of(p); q, t, o = C.frame(s); w, d, h = k["w"], k["d"], k["h"]; way, hi = k.get("way", 4.2), k.get("high", 4.8); yaw = math.atan2(o[0], o[1]); H = self.H_; off = k.get("off", 0); x, z = q[0] + o[0] * off, q[1] + o[1] * off; m = k.get("mat", "wall"); pl = [at(x, G, z, yaw)]; th = k.get("t", 1.5); v = -C.tp / 2 - off; wd = C.T - C.tp - .5
        side = lambda sg: [{"h": H, "openings": []}, {"h": 2.9, "openings": [{"at": r4(sg * v), "width": r4(wd), "sill": 0, "springing": 2.2, "head": {"profile": "segmental", "rise": .4}, "glass": False}]}, {"openings": []}]
        top = H + 2.9; f = [{"h": top, "openings": [{"at": 0, "width": way, "sill": 0, "springing": r4(hi - way / 2), "head": RND, "glass": False}]}, {"openings": []}]
        self.put(m, f"{nm} tower", {"type": "enclosure", "plan": {"rect": [r4(w), r4(d)]}, "thickness": th, "height": h, "openings": [], "interior": True, "faces": {"0": f, "2": f, "1": side(-1), "3": side(1)}, "at": pl}, k.get("about"))
        self.put(m, f"{nm} tower floor", box(w - 1, d - 1, .6, [at(x, G + top + .6, z, yaw)], flatRoof=True)); self.put("trim", f"{nm} tower bands", Mesh().rings([[(a * (w / 2 + e), y, b * (d / 2 + e)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, y in ((.0, h - .6), (.35, h - .3), (.35, h + .15), (.0, h + .15))]).part(at=pl))
        M = Mesh(); [M.rings([[(s_ * (w * u - .6), y, e), (s_ * (w * u + .6), y, e), (s_ * (w * u + .6), y, e + g * .12), (s_ * (w * u - .6), y, e + g * .12)] for y in (top + 1.4, min(h - 1.2, top + 3.6))]) for s_, u in ((1, .22), (-1, .22)) for e, g in ((d / 2, 1), (-d / 2, -1))]; self.put("dark", f"{nm} tower lights", M.part(at=pl)) if h - top > 4 else None
        y = h; n = k.get("sides", 4); W_ = w
        for i, (a, hh) in enumerate(k.get("up", ())):
            n = 8 if a < 0 else 4; r = abs(a) * w / 2; R = r / math.cos(math.pi / n); g = .5; M = Mesh().rings([ng(R, y, n, g), ng(R, y + hh, n, g)]); self.put(m, f"{nm} storey {i + 2}", M.part(at=pl)); self.put("trim", f"{nm} storey {i + 2} band", Mesh().rings([ng(R, y + hh - .5, n, g), ng(R + .4, y + hh - .2, n, g), ng(R + .4, y + hh + .14, n, g), ng(R, y + hh + .14, n, g)]).part(at=pl))
            L = Mesh(); [L.rings([[(r_ * math.sin(v_) + e * math.cos(v_), yy, r_ * math.cos(v_) - e * math.sin(v_)) for r_, e in ((r - .1, -r * .18), (r + .08, -r * .18), (r + .08, r * .18), (r - .1, r * .18))] for yy in (y + hh * .25, y + hh * .7)]) for v_ in [T2 * j / n for j in range(n)]]; self.put("dark", f"{nm} storey {i + 2} lights", L.part(at=pl)); y += hh + .12; W_ = 2 * r
        R = W_ / 2 / math.cos(math.pi / n) + .4; tt = k["tent"]; self.put(k.get("roof", "wood"), f"{nm} tower tent", Mesh().rings([ng(R, y, n, .5), ng(R, y + .15, n, .5), ng(.12, y + tt, n, .5)]).part(at=pl)); y += tt
        if k.get("star"): M = Mesh(); M.lathe([(.1, y - .4), (.1, y + .6), (.3, y + .7), (.1, y + 1.0)], 8); M.rings([[(1.1 * (1 if j % 2 == 0 else .42) * math.sin(T2 * j / 10), y + 1.9 + 1.1 * (1 if j % 2 == 0 else .42) * math.cos(T2 * j / 10), e) for j in range(10)] for e in (-.1, .1)]); self.put("gold", f"{nm} star", M.part(at=pl))
        else: self.put("gold", f"{nm} vane", Mesh().lathe([(.07, y - .3), (.07, y + 1.6), (.02, y + 1.7)], 6).box(.5, 0, .9, .05, y + .9, y + 1.4).part(at=pl))

    # ---- what stands inside, shut
    def spot(self, x, z, yaw): return lambda a, b: (x + a * math.cos(yaw) + b * math.sin(yaw), z - a * math.sin(yaw) + b * math.cos(yaw))
    def church(self, nm, x, z, yaw, a, b, H, domes, mat="white", dome="green", drum=None, style="onion", apse=True, y0=0, gab=(3, 3), about=None, cross=1.7, win=True):
        """a cathedral, a by b half its sides, H its walls, the apses at its -z; `domes` [(x, z, radius, drum's height)...]; `yaw` turned about"""
        f = self.spot(x, z, yaw); y = G + y0; P_ = [at(x, y, z, yaw)]; M = Mesh().box(0, 0, 2 * a, 2 * b, 0, H)
        if y0: self.put("trim", f"{nm} foot", box(2 * a + 7, 2 * b + 7, y0, [at(x, G, z, yaw)], flatRoof=True), None); 
        self.put(mat, nm, M.part(at=P_), about)
        if apse: M, R_ = Mesh(), Mesh(); [(M.lathe([(r, 0), (r, H * k), (0, H * k)], 20, u, -b - .1), R_.lathe([(r + .25, H * k - .02), (r + .25, H * k + .2), (0, H * k + r * .6)], 20, u, -b - .1)) for u, r, k in ((0, a * .32, .8), (-a * .62, a * .24, .7), (a * .62, a * .24, .7))]; self.put(mat, f"{nm} apses", M.part(at=P_)); self.put(dome if dome != "gold" else "lead", f"{nm} apse roofs", R_.part(at=P_))
        pl = []; gw = []
        for (c, d, n, yy) in ((a, b, gab[1], 0), (b, a, gab[0], Q)):
            for s_ in (0, 1):
                for i in range(n): u = (2 * c / n) * (i + .5) - c; v_ = d; q = yy + s_ * math.pi; px = u * math.cos(q) + v_ * math.sin(q); pz = -u * math.sin(q) + v_ * math.cos(q); X, Z = f(px, pz); pl.append((X, y + H - .02, Z, q + yaw, 2 * c / n)); gw.append((X, Z, q + yaw, 2 * c / n))
        by = {}
        for X, Y, Z, q, w in pl: by.setdefault(r4(w), []).append((X, Y, Z, q))
        for i, (w, L) in enumerate(sorted(by.items())): n_ = f"{nm} gables" + (f" {i + 1}" if i else ""); self.gables(n_, L, w - .1, w * .46, 1.2, "round"); self.mat[mat].append(n_); self.mat["trim"].append(n_ + " rims")
        lw = min(.9, a * .08); self.put("dark", f"{nm} lights", {"type": "screen", "outline": [[r4(p), r4(q)] for p, q in self._head(lw, 0, H * .24, RND)], "t": .2, "at": [at(X + .12 * math.sin(q), y + H * k, Z + .12 * math.cos(q), q) for X, Z, q, w in gw for k in (.2, .6)]}) if win else None
        if win: self.put("trim", f"{nm} surrounds", {"type": "screen", "outline": [[r4(p), r4(q)] for p, q in self._ring(lw, .3, 0, H * .24, RND)], "t": .34, "at": self.D.parts[f"{nm} lights"]["at"]}); self.put("trim", f"{nm} sills", box(2 * lw + 1.0, .4, .28, [[*p[:1], r4(p[1] - .28), *p[2:]] for p in self.D.parts[f"{nm} lights"]["at"]])); self.put("trim", f"{nm} glazing bars", box(.09, .3, H * .24 + lw, self.D.parts[f"{nm} lights"]["at"])); self.put("trim", f"{nm} courses", Mesh().rings([[(s * (a + e), yy, t_ * (b + e)) for s, t_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, yy in ((-.1, H * .5 - .3), (.12, H * .5 - .3), (.3, H * .5), (.3, H * .5 + .14), (-.1, H * .5 + .14))], caps=False, loop=True).part(at=P_)); self.put("trim", f"{nm} pilasters", box(.55, .3, H, [at(X + w / 2 * math.cos(q) + .1 * math.sin(q), y, Z - w / 2 * math.sin(q) + .1 * math.cos(q), q) for X, Z, q, w in gw]))
        self.put("trim", f"{nm} strips", box(.7, .4, H, [at(*((lambda c: (c[0], y, c[1]))(f(sx * (a - .5), sz * b))), yaw) for sx in (-1, 1) for sz in (-1, 1)] + [at(*((lambda c: (c[0], y, c[1]))(f(sx * a, sz * (b - .5)))), yaw + Q) for sx in (-1, 1) for sz in (-1, 1)])); X, Z = f(0, b + .1); dw = min(1.6, a * .15); self.put("trim", f"{nm} portal", {"type": "screen", "outline": [[r4(p), r4(q)] for p, q in self._head(dw + .7, 0, 3.4, KEEL)], "t": .5, "at": [at(X, y, Z, yaw)]}); X, Z = f(0, b + .18); self.put("dark", f"{nm} door", {"type": "screen", "outline": [[r4(p), r4(q)] for p, q in self._head(dw, 0, 2.9, RND)], "t": .5, "at": [at(X, y, Z, yaw)]})
        rb = a * .92 / gab[0] * 2 * .46 * .9; self.put(mat, f"{nm} attic", box(2 * a - 2.6, 2 * b - 2.6, rb, [at(x, y + H - .02, z, yaw)], flatRoof=True)); sz = {}
        for u, v_, r, h_ in domes: sz.setdefault((r, h_), []).append(f(u, v_))
        for i, ((r, h_), L) in enumerate(sorted(sz.items(), reverse=True)):
            n_ = f"{nm} dome {i + 1}"; self.dome(n_, L, r, y + H + rb - .06, h_, style, 8, (.3, .18, .7), t=.3, cross=("rus", r4(max(1.0, r * .5)))); self.mat[drum or mat] += [n_ + " drum", n_ + " drum core"]; self.mat["trim"].append(n_ + " drum cornice"); self.mat[dome].append(n_ + " dome"); self.mat["gold"].append(n_ + " cross"); self.mat["dark"].append(n_ + " drum glass")
    def tiers(self, nm, x, z, yaw, steps, mat="white", cap="onion", capk=1.0, capmat="gold", about=None, tent=None, gate=None, cross=("rus", 2.0)):
        """a bell tower: `steps` [(width, height, sides, open)...], a dome or a tent"""
        y = G
        for i, (w, h, n, op_) in enumerate(steps):
            R = w / 2 / math.cos(math.pi / n); d = {"type": "enclosure", "plan": {"sides": n, "radius": r4(R)} if n != 4 else {"rect": [w, w]}, "thickness": r4(w * .16), "height": h, "openings": [], "glass": False, "at": [at(x, y, z, yaw)]}; o = lambda wd, a, b: [{"at": 0, "width": r4(wd), "sill": r4(a), "springing": r4(b), "head": RND, "glass": False}]
            e = 2 * R * math.sin(math.pi / n); d["faces"] = {str(j): o(e * .42, 1.0, min(h * .62, h - e * .21 - .8)) for j in range(n)} if op_ else {"0": o(gate[0], 0, gate[1]), "2": o(gate[0], 0, gate[1])} if gate and i == 0 else {}
            self.put(mat, f"{nm} {i + 1}", d, about if not i else None)
            self.put(mat, f"{nm} {i + 1} floor", {"type": "column", "radius": r4(R * .96), "height": .4, "sides": n, "at": [at(x, y + h - .38, z, yaw)]} if n != 4 else box(w - .5, w - .5, .4, [at(x, y + h - .38, z, yaw)])); g = Mesh()
            g.rings([ng(r_, yy, n, .5) for r_, yy in ((R - .02, h - .6), (R + .5, h - .2), (R + .5, h + .12), (R - .02, h + .12))]); self.put("trim", f"{nm} {i + 1} band", g.part(at=[at(x, y, z, yaw)]))
            if not op_ and h > 7 and not (gate and i == 0): L = Mesh(); [L.rings([[(r_ * math.sin(v_) + e_ * math.cos(v_), yy, r_ * math.cos(v_) - e_ * math.sin(v_)) for r_, e_ in ((w / 2 - .1, -.6), (w / 2 + .08, -.6), (w / 2 + .08, .6), (w / 2 - .1, .6))] for yy in (h * .35, h * .65)]) for v_ in [T2 * j / n for j in range(n)]]; self.put("dark", f"{nm} {i + 1} lights", L.part(at=[at(x, y, z, yaw)]))
            y += h + .1
        w, n = steps[-1][0], steps[-1][2]; R = w / 2 / math.cos(math.pi / n)
        if tent: self.put(capmat, f"{nm} tent", Mesh().rings([ng(R + .35, y, n, .5), ng(R + .35, y + .15, n, .5), ng(.16, y + tent, n, .5)]).part(at=[at(x, 0, z, yaw)])); r = .55
        else: r = w * .42
        nn = f"{nm} head"; y += tent - .5 if tent else 0; self.dome(nn, [(x, z)], r, y, max(.7, r * .5), cap, 8, None, k=capk, cross=cross); self.mat["gold"].append(nn + " cross"); self.mat[capmat if not tent else "gold"].append(nn + " dome"); self.mat["trim"] += [nn + " drum", nn + " drum core", nn + " drum cornice"]
    def range_(self, nm, x, z, yaw, w, d, h, mat="white", roof="green", floors=2, about=None):
        """a long house, shut"""
        P_ = [at(x, G, z, yaw)]; self.put(mat, nm, box(w, d, h, P_), about); self.put(roof, f"{nm} roof", {"type": "roof", "form": "hip", "width": r4(d + 1), "length": r4(w + 1), "pitch": 26, "overhang": 0, "at": [at(x, G + h, z, yaw + Q)]}); f = self.spot(x, z, yaw); n = max(2, int(w / 3.6)); m = max(1, int(d / 3.6)); fh = h / floors
        self.put("dark", f"{nm} lights", box(1.1, .16, fh * .45, [at(*(lambda c: (c[0], G + fh * (k + .28), c[1]))(f(w * ((i + .5) / n - .5), s_ * (d / 2 + .01))), yaw) for k in range(floors) for i in range(n) for s_ in (-1, 1)] + [at(*(lambda c: (c[0], G + fh * (k + .28), c[1]))(f(s_ * (w / 2 + .01), d * ((i + .5) / m - .5))), yaw + Q) for k in range(floors) for i in range(m) for s_ in (-1, 1)]))
        self.put("trim", f"{nm} bands", Mesh().rings([[(a * (w / 2 + e), y, b * (d / 2 + e)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for e, y in ((.0, h - .7), (.3, h - .4), (.3, h + .02), (.0, h + .02))]).part(at=P_))

    def done_(self, about, wall, year, region, paving=("#a9a497", "#98937f", "#bab5a6", "#87826f"), **facts):
        N = self.D.parts; M = self.mat; br = lambda *c: {"pattern": "stone/brick", "palette": list(c), "moss": False}; R = [GOLD(*[n for n in M["gold"] if n in N]), PLAIN([n for n in M["dark"] if n in N], "#3f4a50", "#333c42")]
        for k, r in (("wood", WOOD), ("trim", PLAIN([], "#f2efe6", "#dcd7ca")), ("green", {"color": "#3f7a5c", "accent": "#336549", "pat": "metal", "moss": False}), ("blue", {"color": "#2f7f9e", "accent": "#256a86", "pat": "metal", "moss": False}), ("lead", {"color": "#8d979c", "accent": "#747e84", "pat": "metal", "moss": False}), ("red", br("#a4523c", "#93452f", "#b5644c", "#7f3a28")), ("white", PLAIN([], "#f1eee5", "#dedacd")), ("pink", PLAIN([], "#dfae8e", "#cb977a"))): P = [n for n in M[k] if n in N]; R += [{**r, "parts": P}] if P else []
        R += [{"parts": ["ground"], "surface": "floor", "pattern": "floors/flagstones", "palette": list(paving)}, {"parts": ["ground"], "pattern": "stone/ashlar", "palette": list(paving)}, {**wall, "parts": [n for n in M["wall"] if n in N]}]
        self.finish(about + " +z the south. One goes in by the gates and up the flights to the wall's walk; the houses are shut.", R, ("#d9d4c6", "#c2bcab"), year, region, tool="kremlins.py", **facts)


OSM = " The walls' line and the towers' places: (c) OpenStreetMap contributors, ODbL 1.0."
def tula():
    L = [(189, 7), (55, 170), (-64, 82), (-186, -10), (-119, -96), (-55, -179), (36, -111)]; rd = lambda nm, p, **k: (nm, p, 6.2, 4.0, 9.0, "round", None, None, k.get("about"), 2.2); g = dict(w=12.0, d=12.0, h=14.5, tent=9.5, off=.8)
    K = Kremlin("tula-kremlin", "Tula Kremlin", L, 8.6, 3.0, towers=[rd("Ivanovo Gate Tower", (189, 7)), rd("Nikita Tower", (55, 170), about="THE NIKITA TOWER: gunpowder and torture in its cellar"), rd("Saviour Tower", (-186, -10)), rd("Corner Tower", (-55, -179))],
        gates=[("Odoyev Gate", (-64, 82), {**g, "up": [(-.5, 5.0)], "tent": 8, "roof": "green", "about": "THE ODOYEV GATE with its later dome and the icon of the Virgin of Kazan over the way in"}), ("Water Gate", (36, -111), dict(g, about="THE WATER GATE, to the river Upa")), ("Pyatnitsky Gate", (-119, -96), dict(g)), ("Shelter Tower", (122, 88.5), dict(g, way=3.0, high=3.8))], flights=5)
    K.church("Dormition Cathedral", -4, 23, math.radians(-53), 11.0, 13.5, 17.5, [(0, 0, 3.0, 7.5)] + [(s * 6.6, t * 7.4, 2.1, 5.8) for s in (-1, 1) for t in (-1, 1)], mat="red", dome="gold", about="THE DORMITION CATHEDRAL (1762-66), red brick, ninety scenes painted within"); K.tiers("bell tower", -40, 7, math.radians(-53), [(13, 17, 4, False), (10.4, 13, 4, True), (8, 11, 4, True), (5.6, 8, 8, True)], mat="red", tent=14, about="THE BELL TOWER, 70 m, pulled down in the 1930s and built again in 2012-14")
    K.church("Epiphany Cathedral", 55, -18, math.radians(-53), 10.5, 15, 12.5, [(0, 0, 3.6, 5)] + [(s * 7, t * 9, 1.9, 4) for s in (-1, 1) for t in (-1, 1)], dome="lead", apse=False, about="the Epiphany Cathedral (1855-62), for the men of Tula fallen in 1812: for long the museum of arms"); K.range_("trading rows", -45, -104, math.radians(-38), 84, 13, 5, floors=1, mat="pink", roof="green", about="the trading rows")
    K.done_("THE KREMLIN OF TULA (1507-20), a clean oblong by the river Upa, white stone below and brick above, never taken: in 1552 the townsfolk held it against the Crimean khan till Ivan the Terrible came up. MEASURED: nine towers, four round at the corners and five square, about a kilometre of wall 10 to 13 m high (Wikipedia)." + OSM + " NOT BUILT: the white stone foot of the walls, the exhibition hall.", {"pattern": "stone/brick", "palette": ["#a9573f", "#984a34", "#ba694f", "#85402c"], "moss": False}, "1507-1520", "Russia (Tula)")


def kazan():
    L = [(8, 240), (-53, 130), (-127, 20), (-141, -66), (-168, -80), (-190, -191), (-150, -309), (-123, -331), (-35, -373), (36, -373), (50, -364), (62, -290), (68, -245), (94, -188), (111, -62), (68, -24), (172, 184), (98, 209)]
    rd = lambda nm, p, R=4.6, o=4.0, t=7.0, about=None: (nm, p, R, o, t, "round", None, None, about, 1.6)
    K = Kremlin("kazan-kremlin", "Kazan Kremlin", L, 8.4, 3.0, towers=[rd("South-West Tower", (8, 240), 5.4), rd("Transfiguration Tower", (-53, 130)), rd("Five-Cornered Tower", (-127, 20), 4.6, 3.4, 4.0), rd("Nameless Tower", (-168, -80), 5.2), rd("North-West Tower", (-190, -191), 4.6, 3.4, 4.0), rd("Dmitrov Tower", (111, -62), 4.2, 3.4, 4.5), rd("Consistory Tower", (68, -24), 5.4, 5.5, 8.0), rd("South-East Tower", (172, 184), 5.4), rd("North-East Tower", (94, -188), 4.6)],
        gates=[("Saviour Gate", (98, 209), dict(w=15, d=15, h=15.0, up=[(.72, 9.0), (-.6, 7.0)], tent=11.5, roof="green", star=True, off=1.0, about="THE SAVIOUR TOWER (Postnik Yakovlev and Ivan Shiryai, 1556), 47 m, the way in from the town; its clock plays a Tatar song")), ("Taynitsky Gate", (-136.5, -320), dict(w=13, d=13, h=13.5, up=[(.62, 6.0)], tent=8.0, off=.6, about="THE TAYNITSKY GATE, the gate of secrets: a hidden way went from it to a spring, and through a breach here Ivan the Terrible rode in in 1552"))], flights=6)
    # Kul Sharif: two squares in a star, the dome behind a crown of leaning arches
    x, z = -78, 10; yaw = math.radians(-32); P_ = [at(x, G, z, yaw)]; sq = lambda a, t, y: [(a * math.cos(t + Q * i) * 1.414, y, a * math.sin(t + Q * i) * 1.414) for i in range(4)]; M = Mesh()
    for t in (math.pi / 4, 0): M.rings([sq(15.5, t, yy) for yy in (0, 15 if t else 14.6)])
    K.put("white", "Kul Sharif", M.part(at=P_), "THE KUL SHARIF MOSQUE (1996-2005), built where the khans' mosque is thought to have stood, for the scholar who died defending it in 1552; white marble, blue domes, four minarets of 58 m"); r = 9.6
    K.put("white", "Kul Sharif drum", Mesh().rings([ng(11, 14.5, 16), ng(10.4, 21, 16)]).part(at=P_)); cr = Mesh()
    for i in range(8): v = T2 * (i + .5) / 8; u = lambda a, y, rr: (rr * math.sin(v) + a * math.cos(v), y, rr * math.cos(v) - a * math.sin(v)); cr.rings([[u(-4.2, 14.6, 11.6 + e), u(4.2, 14.6, 11.6 + e), u(3.9, 21, 11.2 + e), u(1.9, 27, 9.6 + e), u(0, 31.5, 8.2 + e), u(-1.9, 27, 9.6 + e), u(-3.9, 21, 11.2 + e)] for e in (-.35, .35)])
    K.put("white", "Kul Sharif crown", cr.part(at=P_), "the crown of eight leaning blades, after the hat of the Kazan khans, now in the Kremlin of Moscow"); K.dome("Kul Sharif great", [(x, z)], 8.6, G + 20.9, 0, "onion", cross=("none", 0), k=.95); K.mat["blue"].append("Kul Sharif great dome")
    f = K.spot(x, z, yaw); mi = [f(s * 17.5, t * 17.5) for s in (-1, 1) for t in (-1, 1)]; K.turret("Kul Sharif minaret", mi, 2.0, G, 40, 8, "cone", 5.6, rings=(.35, .62), flare=.12, about="its minarets"); K.turret("Kul Sharif lesser minaret", [f(0, 22.5), f(0, -22.5)], 1.5, G, 24, 8, "cone", 5.2, rings=(.5,), flare=.12)
    for n in ("Kul Sharif minaret", "Kul Sharif lesser minaret"): K.mat["white"].append(n); K.mat["blue"].append(n + " cap"); K.mat["dark"].append(n + " lights"); K.mat["trim"] += [k for k in K.D.parts if k.startswith(n + " ring")]
    lo = Mesh(); [lo.rings([[(r_ * math.sin(v) + e * math.cos(v), yy, r_ * math.cos(v) - e * math.sin(v)) for r_, e in ((15.4, -w), (15.64, -w), (15.64, w), (15.4, w))] for yy, w in ((.0, 2.6), (7.5, 2.6), (11.5, .15))]) for v in [math.pi / 4 * i for i in range(8)]]; K.put("blue", "Kul Sharif windows", lo.part(at=P_), "its tall pointed windows of coloured glass")
    K.church("Annunciation Cathedral", -19, -153, math.radians(-112), 12, 15, 16.5, [(0, 0, 3.6, 7.5)] + [(s * 7.0, t * 8.4, 2.5, 6) for s in (-1, 1) for t in (-1, 1)], dome="blue", about="THE ANNUNCIATION CATHEDRAL (1555-62, Postnik Yakovlev of Pskov), blue domes, the middle one gilt"); K.mat["blue"].remove("Annunciation Cathedral dome 1 dome"); K.mat["gold"].append("Annunciation Cathedral dome 1 dome")
    K.tiers("Soyembika Tower", -75, -226, math.radians(-22), [(14.5, 12.5, 4, False), (11.6, 8.5, 4, False), (9.4, 6.6, 4, False), (7.4, 5.2, 8, False), (6.2, 4.6, 8, False), (4.8, 3.8, 8, True)], mat="red", capmat="green", tent=13.5, gate=(4.4, 4.2), cross=("none", 0), about="THE SOYEMBIKA TOWER (17th or early 18th century), 58 m, seven storeys of red brick, leaning two metres out of true: from it, they say, the last queen threw herself when Ivan wanted her; a crescent on its spire since 1918")
    K.range_("Governor's Palace", -40, -286, math.radians(25), 62, 20, 12, mat="pink", roof="lead", about="the Governor's Palace (1845-48, Konstantin Thon), now the president's"); K.range_("Cadet School", -51, -24, math.radians(-63), 82, 20, 13, floors=3, about="the cadets' school, now a museum"); K.range_("Government Offices", 72, 60, math.radians(-63), 130, 16, 9, about="the government offices of 1782"); K.range_("Cannon Yard", -104, -153, math.radians(-79), 84, 19, 9.5, floors=2, about="the Cannon Yard, where guns were cast and mended"); K.range_("Bishop's House", 42, -125, math.radians(-80), 50, 18, 9)
    K.done_("THE KREMLIN OF KAZAN, seat of the khans until Ivan the Terrible took it in 1552, then built in white stone by masters from Pskov (from 1556); World Heritage: the one Tatar fortress still standing, a mosque and a cathedral side by side. MEASURED: the Saviour Tower 47 m, Soyembika's 58, the minarets 58 (Wikipedia)." + OSM + " ESTIMATED: the walls' height, 8.4 m to the walk, the houses.", PLAIN([], "#efece3", "#d9d5c8"), "1556-2005", "Russia (Tatarstan)", minaret=58)


def astrakhan():
    L = [(196, -40), (190, 20), (172, 110), (56, 108), (-78, 124), (-236, 126), (-344, 126), (-268, 8), (-15, -137.3), (7, -148.7), (110, -180), (213, -218), (203, -130)]; bt = (196, -46)
    sq = lambda nm, p, about=None: (nm, p, 5.0, 4.5, 8.0, "square", None, (10, 2.6), about, 2.0)
    K = Kremlin("astrakhan-kremlin", "Astrakhan Kremlin", L, 7.6, 3.0, towers=[("Artillery Tower", (213, -218), 6.4, 5.0, 9.0, "round", None, None, "THE ARTILLERY TOWER, called the torture tower", 2.4), ("Bishop's Tower", (172, 110), 5.6, 4.2, 7.0, "round", None, None, None, 1.6), ("Zhitnaya Tower", (-78, 124), 5.4, 4.2, 7.0, "round", None, None, None, 1.6), ("Crimean Tower", (-344, 126), 6.0, 4.8, 8.5, "round", None, None, "THE CRIMEAN TOWER, toward the khan's road", 2.2), ("Red Gate Tower", (-268, 8), 6.4, 5.4, 9.5, "round", None, None, "THE RED GATE TOWER over the Volga, twelve-sided", 2.4)],
        gates=[("Prechistenskaya Gate", bt, dict(w=17, d=17, h=17, way=4.6, high=6.0, up=[(.76, 15), (.6, 12), (-.5, 9)], tent=18, roof="green", mat="white", off=1.5, about="THE BELL TOWER OVER THE PRECHISTENSKAYA GATE (1908-10), 80 m, five storeys and a green spire, the city's own landmark")), ("Nikolskaya Gate", (-4, -143), dict(w=12, d=12, h=12.5, up=[(.66, 6.5)], tent=8, mat="white", about="THE NIKOLSKAYA GATE with its little church, toward the harbour; Peter the Great came in by it in 1722"))], flights=5)
    y = math.radians(-82)
    K.church("Dormition Cathedral", 140, -16, y, 13.5, 17, 27, [(0, 0, 3.9, 11)] + [(s * 8.2, t * 10, 2.9, 9) for s in (-1, 1) for t in (-1, 1)], mat="white", dome="green", y0=6.0, about="THE DORMITION CATHEDRAL (Dorofei Myakishev, 1699-1710), 75 m, of brick with white stone carved like lace; Peter the Great said there was no finer in all his realm", cross=3); K.mat["trim"].remove("Dormition Cathedral foot"); K.mat["white"].append("Dormition Cathedral foot")
    K.church("Trinity Cathedral", 56, -107, math.radians(-62), 10, 14, 11, [(0, 0, 2.8, 5)] + [(s * 6.4, t * 8, 1.8, 4) for s in (-1, 1) for t in (-1, 1)], dome="green", about="the Trinity Cathedral (1576-1603, and later), the oldest here"); K.church("St Cyril's Chapel", 33, -70, y, 3.6, 4.2, 5, [(0, 0, 1.6, 2)], dome="green", apse=False, gab=(1, 1), win=False)
    for i, (x, z, w, t) in enumerate(((-130, 84, 92, 0), (-200, 46, 78, 25), (-96, 10, 96, 30), (16, 74, 90, -4))): K.range_("barracks" + (f" {i + 1}" if i else ""), x, z, math.radians(t), w, 15, 8, roof="green", about="the barracks of the 19th century" if not i else None)
    K.range_("Archbishop's House", 128, 60, math.radians(8), 52, 16, 9.5, roof="green"); K.done_("THE KREMLIN OF ASTRAKHAN (1582-89) on Hare Hill over the Volga's mouth, a long three-cornered fort built with bricks carried from the ruins of the Golden Horde's capital Sarai; Stenka Razin's rebels held it in 1670-71. MEASURED: the bell tower about 80 m, the cathedral 75 (the survey)." + OSM + " ESTIMATED: the walls, 7.6 m to the walk, the storeys.", PLAIN([], "#efebdf", "#d8d2c2"), "1582-1910", "Russia (Astrakhan)", belltower=80)


def pskov():
    L = [(-130, -212), (-112, -120), (-64, -11), (-36, 70), (-24, 126), (8, 142), (30, 147), (52, 141), (76, 118), (66, 86), (46, 72), (37, 40), (30, -34), (34, -42), (4, -108), (-13, -159), (-49, -190), (-85, -208)]
    K = Kremlin("pskov-krom", "Pskov Krom", L, 9.0, 3.6, merlon=1.3, towers=[("Kutekroma Tower", (-130, -212), 7.2, 7.0, 15.0, "round", None, None, "THE KUTEKROMA TOWER on the point where the Pskova runs into the Velikaya, 30 m", 3.0), ("Dovmont's Tower", (-24, 126), 4.8, 4.0, 8.0, "round", None, None, "Dovmont's Tower", 1.8), ("Clock Tower", (76, 118), 4.4, 4.0, 7.0, "round", None, None, None, 1.6), ("Middle Tower", (34, -42), 6.4, 10.5, 15.0, "round", None, None, "THE MIDDLE TOWER, 35 m, its tent of boards with a lookout on it", 3.2)],
        gates=[("Trinity Gate", (-1, 138), dict(w=9.4, d=9, h=13.5, tent=8.5, way=3.6, high=4.4, about="the way in past Persi, 'the breast': the wall that stood against the landward side"))], flights=4)
    K.church("Trinity Cathedral", -8, 16, math.radians(-99), 13.5, 16.0, 34, [(0, 0, 4.0, 14)] + [(s * 8, t * 9.4, 3.0, 11) for s in (-1, 1) for t in (-1, 1)], dome="lead", y0=4.0, gab=(3, 3), about="THE TRINITY CATHEDRAL (1682-99, the fourth on its spot since Princess Olga's vision), 78 m, white on its rock and seen from thirty kilometres off; here Pskov's free assembly kept its laws and its treasure", cross=3); K.mat["lead"].remove("Trinity Cathedral dome 1 dome"); K.mat["gold"].append("Trinity Cathedral dome 1 dome")
    K.tiers("bell tower", 22, 62, math.radians(-10), [(12.5, 20, 4, False), (11, 11, 4, True), (7.2, 7, 8, True)], tent=11.5, capmat="lead", about="THE BELL TOWER, 55 m, on an old tower of the wall"); porch(K); pskov_town.town(K)
    K.done_("THE KROM OF PSKOV on its tongue of rock between the Velikaya and the Pskova: grey limestone walls of the 11th to 16th century, tents of boards on the towers, and high over them the white Trinity Cathedral. It was besieged twenty-six times in the 15th century alone, and Stephen Bathory's fifty thousand broke their teeth on it in 1581. MEASURED: the cathedral 78 m, towers of 30 to 35 m (Wikipedia; the survey)." + OSM + " Before the gate lies Dovmont's Town with the footings of its churches, its wall, gate towers and chancery. ESTIMATED: the storeys of the houses. NOT BUILT: rooms within the cathedral and the houses, the fall of the rock to the rivers.", {"pattern": "stone/rubble", "palette": ["#b9b3a2", "#a8a290", "#c8c2b2", "#918b79"], "moss": False}, "1400-1699", "Russia (Pskov)", cathedral=78)


def porch(K):
    """the Trinity Cathedral's covered stair, up to its floor over the crypt"""
    f = K.spot(-8, 16, math.radians(-99)); ya = math.radians(-99); n = 24; M, R_, P = Mesh(), Mesh(), Mesh(); [M.box(0, 27.6 - .42 * i, 5.2, .44, 0, 4.0 * (i + 1) / n) for i in range(n)]; K.put("trim", "cathedral stair", {**M.part(at=[at(*((lambda c: (c[0], G, c[1]))(f(0, 0))), ya)]), "walked": True}, "the covered stair up to the cathedral, which stands over the princes' crypt"); pl = [at(*((lambda c: (c[0], G, c[1]))(f(0, 0))), ya)]
    for s in (-1, 1): P.box(s * 3.0, 28.2, 1.3, 1.3, 0, 4.6).box(s * 3.0, 23.0, 1.1, 1.1, 0, 6.6).box(s * 3.0, 18.4, 1.3, 1.3, 0, 8.4)
    K.put("white", "stair pillars", P.part(at=pl)); R_.rings([[(-3.9, 4.6 + y, z), (0, 6.6 + y, z), (3.9, 4.6 + y, z), (3.9, 4.35 + y, z), (0, 6.35 + y, z), (-3.9, 4.35 + y, z)] for y, z in ((0, 29.2), (4.0, 16.0))]); K.put("green", "stair roof", R_.part(at=pl))


ALL = {"tula-kremlin": tula, "kazan-kremlin": kazan, "astrakhan-kremlin": astrakhan, "pskov-krom": pskov}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k](); print(k)
