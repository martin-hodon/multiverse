"""skyline.py -- HIGH BUILDINGS FROM THEIR PLANS (2027-01-01): a tower is a plan that changes with the height, `plan(y)`, the corners in order round its middle. Every one has a glazed
hall, a lift and one storey high up to look out from; what is not walked is solid behind its glass. Around each only its own ground.
    python3 code/tools/archgen/skyline.py [name...]
MEASURED, WELL KNOWN and ESTIMATED: over each tower's function. The plans' outlines where said (c) OpenStreetMap contributors, ODbL 1.0."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import solids
from kit import r4, at
from monument import box, add_patterns
from meshkit import Mesh
from ravenna import rails
import setting
from tower import curtain_lights, fins_on
from towers import Tower, FLAT, SR, G, cw, lengths
from towers_east import glass, wall, turned, order, PAVE, SHAFT, STEEL, O, circ

T2, Q = 2 * math.pi, math.pi / 2
lerp = lambda a, b, t: a + (b - a) * t
def smooth(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def levels(a, b, step): n = max(1, round((b - a) / step)); return [a + (b - a) * i / n for i in range(n + 1)]
def oval(a, b, n=48, e=2.0, turn=0.0, x=0.0, z=0.0):
    """an oval a by b (half widths), squarer the larger `e`, turned: n corners round (x, z)"""
    out = []
    for i in range(n):
        t = T2 * (i + .5) / n; s, c = math.sin(t), math.cos(t); u, v = a * math.copysign(abs(s) ** (2 / e), s), b * math.copysign(abs(c) ** (2 / e), c)
        out.append((x + u * math.cos(turn) + v * math.sin(turn), z - u * math.sin(turn) + v * math.cos(turn)))
    return out
def box4(a, b, cut=0.0, x=0.0, z=0.0):
    """a rectangle 2a by 2b, its corners cut off `cut` wide"""
    return [(x + u, z + v) for u, v in ((a, -b + cut), (a, b - cut), (a - cut, b), (-a + cut, b), (-a, b - cut), (-a, -b + cut), (-a + cut, -b), (a - cut, -b))] if cut else [(x + u, z + v) for u, v in ((a, -b), (a, b), (-a, b), (-a, -b))]
def grow(P, d, c=None):
    """a plan with every corner d further from its middle"""
    c = c or (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); out = []
    for x, z in P: r = math.hypot(x - c[0], z - c[1]); k = (r + d) / r; out.append((c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k))
    return out
lift3 = lambda P, y: [(x, y, z) for x, z in P]
def stairs(x, y, z, d, w, n, rise, run=.32, **kw):
    """a straight flight of n steps, the middle of its foot at (x, y, z), climbing along the direction d"""
    t = math.atan2(-d[1], d[0]); return {"type": "flight", "width": w, "run": run, "rise": r4(rise), "base": 0, "top": r4(n * rise), "landing": 0, "at": [at(x + w / 2 * math.sin(t), y, z + w / 2 * math.cos(t), t)], **kw}


class High(Tower):
    """a tower with one lift at `lift`; `body` the solid storeys, `story` a walked one, `bands` a ledge round every floor"""
    def hole(self, P, y): x, z = self.lift; return [(x + (SR + .03) * math.cos(t), y, z + (SR + .03) * math.sin(t)) for t in [math.atan2(b - z, a - x) for a, b in P]]
    def body(self, nm, plan, ys, well=True, about=None, **kw):
        R = [lift3(plan(y), y) for y in ys]; M = Mesh().rings(R + [self.hole(plan(ys[-1]), ys[-1]), self.hole(plan(ys[0]), ys[0])], loop=True) if well else Mesh().rings(R); self.A(nm, M.part(at=O, **kw), about=about); return ys[-1]
    def story(self, nm, plan, y, h, d=.5, ways=(), t=.25, bay=3.2, about=None, sill=.25, wide=2.6):
        """a glazed storey on the plan at y, d in from its edge, a door in the face looking along each of `ways`"""
        C = cw(grow(plan(y), -d)); f = {}; L = lengths(C); best = {}
        for w in ways:
            def score(e): i, l = e; a, b = C[i], C[(i + 1) % len(C)]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); return m[0] * w[0] + m[1] * w[1] - 99 * (l < 1.5) - .2 * abs(m[0] * w[1] - m[1] * w[0])
            i, l = max(L, key=score); best[i] = l
        for i, l in L:
            f[str(i)] = curtain_lights(l, sill, h - .45, bay=bay, pier=.16, end=.12) if l > 1.3 else [{"at": 0, "width": r4(l - .16), "sill": sill, "springing": r4(h - .45), "head": FLAT, "glass": True}] if l > .5 else []
            if i in best:
                k = min(wide, l - .3); f[str(i)] = [o for o in f[str(i)] if abs(o["at"]) - o["width"] / 2 > k / 2 + .12] + [{"at": 0, "width": r4(k), "sill": 0, "springing": 2.9, "head": FLAT, "glass": False}]
        self.room(nm, C, y, h, {k: v for k, v in f.items() if v}, t=t, about=about)
    def bands(self, nm, plan, ys, out=.3, h=.5, deep=.6, about=None):
        M = Mesh()
        for y in ys: P = plan(y); a, b = grow(P, out), grow(P, out - deep); M.rings([lift3(a, y), lift3(a, y + h), lift3(b, y + h), lift3(b, y)], loop=True)
        self.A(nm, M.part(at=O), about=about)
    def hoops(self, nm, plan, ys, r=.12, out=.05, about=None):
        """a thin rod round the plan at every height of ys"""
        R = [lift3(grow(plan(y), out), y) for y in ys]; one = solids.as_turned([p for r_ in R for p in r_], len(R[0]), len(R))
        self.A(nm, {"type": "mesh", "solids": [solids.hoops(R, r)]} if one else rails([[*a, *b] for P in R for a, b in zip(P, P[1:] + P[:1])], r), about=about)
    def plaza(self, r=40, sides=48, about="the ground round its foot", x=0, z=0): self.A("plaza", {"type": "column", "radius": r, "height": G, "sides": sides, "at": [at(x, 0, z)], "walked": True}, about=about)
    def cap(self, y): self.A("shaft cap", {"type": "column", "radius": 1.9, "height": .3, "sides": 12, "at": [at(self.lift[0], y, self.lift[1])]})
    def rise(self, plan, top, h0, yd, hd, step=12.0, ways=((0, 1),), nm="tower", d=.5, about=None, hall="THE HALL", deck="THE VIEW", speed=8, roof=None):
        """hall, solid storeys, the storey with the view, solid storeys to the top: [the bodies' names]"""
        self.story("hall", plan, G, h0, d, ways, about=hall); self.body(nm, plan, levels(G + h0, yd, step), about=about, walked=True); self.story("deck", plan, yd, hd, d, about=deck)
        self.body(nm + " upper", plan, levels(yd + hd, top, step), well=False) if roof is None else None; self.elevator([(G, h0), (yd, hd)], speed)
        x, z = self.lift; P = grow(plan(yd), -2.2); r = min(math.hypot(a - x, b - z) for a, b in P); k = 8; self.items("deck chairs", "furniture/plain-chair", [(x + (r + 3) * .55 * math.sin(T2 * j / k), yd, z + (r + 3) * .55 * math.cos(T2 * j / k), math.degrees(T2 * j / k)) for j in range(k)])
        return [nm, nm + " upper"]
    def done(self, about, rules, stone, year, region, first=("plaza",), last=(), **facts):
        order(self, [n for n in ("ground", *first) if n in self.D.parts], list(last)); setting.hung(self); self.write(about + " (code/tools/archgen/skyline.py)", [*setting.looks(self), glass([n for n in ("hall glass", "deck glass") if n[:-6] in self.D.parts], .28), *rules, SHAFT, *[PAVE([n]) for n in ("plaza",) if n in self.D.parts], PAVE(self.floors() + ["hall", "deck"], ("#8f9392", "#838786", "#9b9f9e", "#6d7170"))], {"color": stone[0], "accent": stone[1], "pat": "plaster", "moss": False}, era=year, region=region, facts={k: {"value": v, "src": "Wikipedia"} for k, v in facts.items()})
    def land(self, key, la, lo, x, z, yaw, Ps, off, stone="pale", about=None, **kw):
        """its own ground as it is mapped, in place of a round plaza: the plans Ps (the first convex one is mapped), `off` what stands on it. Returns the survey and its features by id"""
        V = setting.plan(key, la, lo, x, z, yaw); F = {f.id: [tuple(p) for p in f.outer] for f in V.features}; setting.site(self, Ps, stone, about=about); setting.mapped(self, V, Ps[0], off(F) if callable(off) else off, **{"stone": "grey", **kw}); setting.look(self, [n for n in ("ways", "steps", "roads") if n in self.D.parts], pattern="stone/granite", palette=setting.STONES["grey"], moss=False); return V, F
    def floors(self): return [n for n, p in self.D.parts.items() if p.get("walked") and n != "plaza" and not any(n in q["parts"] for q in setting.looks(self))]


def circ2(r, x=0.0, z=0.0, n=48): return [(x + r * math.sin(T2 * i / n), z + r * math.cos(T2 * i / n)) for i in range(n)]
def radial(P, c, n=120, smooth=0):
    """a real outline as n corners seen from its middle c, in step from storey to storey"""
    R = setting.reach(P, *c, n, smooth); return [(c[0] + R(t) * math.sin(t), c[1] + R(t) * math.cos(t)) for t in [T2 * i / n for i in range(n)]]
def local(x, z, yaw, pts):
    """points east and south of a survey's origin in the building's own frame, as `setting.plan` turns them"""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return [((a - x) * c - (b - z) * s, (a - x) * s + (b - z) * c) for a, b in pts]


SKY = {}
def sky(fn): SKY[fn.__name__.replace("_", "-")] = fn; return fn


# ---- FRANKFURT ----------------------------------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: Helmut Jahn, 1988-90: 256.5 m, 63 storeys, 41 m square, red granite, the pyramid 36.3 m high. ESTIMATED: where the granite stops (205 m), the cylinder's bulge (1.6 m before each front), the pyramid's steps.
@sky
def messeturm():
    T = High("messeturm", "Messeturm, Frankfurt"); A = T.A; a = 20.5; V, F = T.land("messeturm", 50.1123, 8.6527, 1.3, -8.5, 145, [[(-52, -42), (-52, 40), (-38, 56), (38, 56), (52, 40), (52, -42)]], [setting.rect(-22.5, -22.5, 22.5, 22.5)], "warm", about="THE FORECOURT on the Friedrich-Ebert-Anlage", sparse=("plane", 11, 14))
    sq = lambda y: box4(a, a, 3.4); cyl = lambda y: oval(a + 1.6, a + 1.6, 48)
    T.story("hall", sq, G, 11, 1.2, ((0, 1), (0, -1), (1, 0), (-1, 0)), t=.5, about="THE HALL, four doors under the glass"); T.body("shaft", sq, [11 + G, 52], about="THE SQUARE SHAFT in red Swedish granite, a window to every bay")
    T.body("upper shaft", sq, [52, 205]); M = Mesh()
    for k in range(4):                                                                                       # (the cylinder shows before each front as a segment of itself)
        q = Q * k; s = [(a + 1.6) * math.sin(t) for t in [lerp(-.37, .37, i / 10) for i in range(11)]]; P = [(x, math.sqrt((a + 1.6) ** 2 - x * x)) for x in s]; P = [(P[0][0], a - .3)] + P + [(P[-1][0], a - .3)]
        M.rings([[(x * math.cos(q) + z * math.sin(q), y, -x * math.sin(q) + z * math.cos(q)) for x, z in P] for y in (56, 212)])
    A("bow windows", M.part(at=O), about="THE CYLINDER of glass that stands inside the square and swells out of each front"); T.body("cylinder", cyl, [205, 212], walked=True); T.story("deck", cyl, 212, 5, .6, about="THE VIEW, 212 m up, inside the cylinder"); T.body("cylinder head", lambda y: oval(a + 2.1, a + 2.1, 48), [217, 219.5], well=False)
    for k in range(4):                                                                                       # the ways in: a frame of polished granite and a roof of glass before each door, the corners hollowed out behind columns
        q = Q * k; L = lambda u, v, y, a_=0.0: at(u * math.cos(q) + v * math.sin(q), y, -u * math.sin(q) + v * math.cos(q), q + a_); A(f"portal {k + 1}", Mesh().box(-5.2, 0, 1.1, 2.6, 0, 9.4).box(5.2, 0, 1.1, 2.6, 0, 9.4).box(0, 0, 11.5, 2.6, 9.38, 10.8).part(at=[L(0, a + .6, G - .01)]), about="THE PORTALS of polished granite" if not k else None)
        A(f"portal roof {k + 1}", box(9.6, 3.2, .18, [L(0, a + 3.3, 4.3)], cantilever=5, flatRoof=True)); A(f"portal stays {k + 1}", rails([[*L(u, a + 4.7, 4.36)[:3], *L(u * .9, a + 1.7, 9.6)[:3]] for u in (-3.6, 3.6)], .05)); setting.look(T, [f"portal roof {k + 1}"], color="#b9cdd3", accent="#a3bac2", pat="plaster", opacity=.55, moss=False)
    A("granite steps", Mesh().box(0, 0, 47, 47, G - .02, G + .02).part(at=O, walked=True)); A("fluted piers", box(.9, .5, 38, [L_ for k in range(4) for q in [Q * k] for u in (-14.2, -10.4, 10.4, 14.2) for L_ in [at(u * math.cos(q) + (a + .1) * math.sin(q), 11.5, -u * math.sin(q) + (a + .1) * math.cos(q), q)]]), about="flat piers up the granite")
    # THE HAMMERING MAN (Jonathan Borofsky, 1990): 21.5 m of black steel, his arm beats twice a minute
    hx, hz = -29.5, 31.0; PO = [(-1.9, 0), (-.5, 0), (-.25, 5.2), (.15, 9.6), (.5, 5.2), (1.2, .35), (1.3, 0), (2.9, 0), (2.9, .5), (2.15, .8), (2.0, 5.4), (1.9, 10.6), (2.1, 14.0), (2.35, 16.6), (1.1, 17.5), (1.2, 18.3), (1.75, 19.0), (1.6, 20.4), (.7, 21.5), (-.5, 21.2), (-1.0, 20.0), (-.75, 18.4), (-.9, 17.5), (-1.9, 16.8), (-1.75, 12.6), (-1.5, 9.8), (-1.6, 5.0), (-1.9, .6)]
    A("Hammering Man", {"type": "screen", "outline": [[r4(u), r4(v)] for u, v in PO], "t": .45, "at": [at(hx, G - .01, hz, .5)]}, about="THE HAMMERING MAN, 21.5 m of black steel: he lifts and drops his hammer all the working day"); c_, s_ = math.cos(.5), math.sin(.5); W = lambda u, v, o: (hx + u * c_ + o * s_, G + v, hz - u * s_ + o * c_); bar = lambda M, P, w, o: M.rings([[W(u + du, v + dv, o + e) for du, dv, e in ((-w, -w * .4, -.14), (w, w * .4, -.14), (w, w * .4, .14), (-w, -w * .4, .14))] for u, v in P]); M = Mesh()
    bar(M, [(-1.5, 16.4), (-2.6, 13.2)], .42, .4); bar(M, [(-2.5, 13.5), (-5.0, 14.2)], .4, .4); bar(M, [(-4.9, 11.4), (-5.1, 17.3)], .2, .4); bar(M, [(2.0, 16.4), (1.5, 12.2)], .42, -.4); bar(M, [(1.6, 12.4), (-2.9, 10.3)], .4, -.4); M.rings([[W(u, v, .4 + e) for u, v in ((-7.0, 16.9), (-3.5, 16.5), (-3.4, 17.9), (-6.9, 18.3))] for e in (-.3, .3)]); M.rings([[W(u, v, -.4 + e) for u, v in ((-4.0, 9.7), (-2.5, 9.7), (-2.5, 10.9), (-4.0, 10.9))] for e in (-.2, .2)]); A("hammer and arms", M.part(at=O, cantilever=8)); setting.look(T, ["Hammering Man", "hammer and arms"], color="#23262a", accent="#1b1e21", pat="metal", moss=False)
    setting.lamps(T, [(x, z) for x in (-44, 44) for z in (-20, 0, 20, 38)] + [(-16, 48), (16, 48)], h=6); setting.benches(T, [(s * 12, z, 0) for s in (-1, 1) for z in (34, 42)], stone="grey"); setting.trees(T, "plaza trees", "plane", 10, [(s * x, z) for s in (-1, 1) for x, z in ((36, 20), (36, 6), (36, -8), (36, -22))] + [(20, 46), (28, 40)], pits=.9)
    y = 219.5; e = 19.0
    for i, (h, k) in enumerate(((12.5, .68), (11.6, .36), (12.9, 0.005))): A(f"pyramid {i + 1}", Mesh().rings([lift3(box4(e, e), y), lift3(box4(e, e), y + .9), lift3(box4(19.0 * k + .01, 19.0 * k + .01), y + h)]).part(at=O), about="THE PYRAMID in three steps, lit at night: the pencil the Frankfurters call it" if not i else None); y += h - .01; e = 19.0 * k - .7
    A("string courses", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(box4(a + .45, a + .45, 3.5))]}, "thickness": 1.0, "height": 2.2, "openings": [], "at": [at(0, 50, 0), at(0, 203.2, 0)]}); T.elevator([(G, 11), (212, 5)], 7); T.cap(216.9)
    T.items("deck chairs", "furniture/plain-chair", [(11 * math.sin(T2 * k / 8), 212, 11 * math.cos(T2 * k / 8), 45 * k) for k in range(8)]); RG = ["#a4685a", "#2f3a42", "#8a5145", "#7c463b"]
    T.done("THE MESSETURM, Frankfurt am Main (Helmut Jahn, 1988-90), a square, a cylinder and a pyramid one out of the other: for seven years the tallest building of Europe. MEASURED (OpenStreetMap contributors, ODbL; Wikipedia): 41 m square, its place and the ground round it, 256.5 m, 63 storeys, the pyramid 36.3 m, the Hammering Man 21.5 m. ESTIMATED: where the granite ends, the cylinder's bulge, the portals, where the Man stands on the forecourt. +z is the street here, not the south. The hall and a storey in the cylinder are walked, a lift between.",
           [{"parts": ["shaft", "upper shaft"], "side": "out", "pattern": "materials/office windows", "palette": RG, "moss": False}, wall(["bow windows", "cylinder"], ["#4b6470", "#3e5560", "#a4685a", "#c9b8b2"]), {"parts": ["hall", "string courses", "cylinder head"], "color": "#9c5f51", "accent": "#844a3e", "pat": "granite", "moss": False}, {"parts": ["pyramid 1", "pyramid 2", "pyramid 3"], "pattern": "materials/curtain wall", "palette": ["#8c5a4e", "#7b4b40", "#a8766a", "#c9b0a8"], "moss": False}], ("#9c5f51", "#844a3e"), "1990", "Germany", height=256.5)


# MEASURED (OpenStreetMap contributors, ODbL; Wikipedia): both towers' broken outlines, the podium's, 155 m, 40 and 38 storeys; WELL KNOWN: mirror glass, 'Soll und Haben', debit and credit; Max Bill's loop of granite, Kontinuitaet, before the door (1986). ESTIMATED: the podium's storeys, its roof garden, the forecourt's planting.
@sky
def deutsche_bank():
    K = (50.1140, 8.6683, -7.8, 12.8, 37); V = setting.plan("deutsche-bank", *K); pts = lambda i: setting.thin([tuple(p) for p in next(f for f in V.features if f.id == i).outer] + [tuple(next(f for f in V.features if f.id == i).outer[0])], .6 if i != 174461753 else 2.5)[:-1]; TA, TB, PO = pts(174461751), pts(174461752), pts(174461753); mid = lambda P: tuple(sum(p[i] for p in P) / len(P) for i in (0, 1)); ma, mb = mid(TA), mid(TB)
    T = High("deutsche-bank", "Deutsche Bank Towers, Frankfurt", ma); A = T.A; H = 155.0; h0, hp = 9.0, 20.0; zf = max(z for _, z in PO); T.land("deutsche-bank", *K, [[(-66, -62), (-66, 50), (-48, zf + 26), (48, zf + 26), (68, 46), (68, -62)]], [PO], "pale", about="the bank's own ground on the Taunusanlage", sparse=("plane", 11, 13), woods=("plane", 11, 10), skip=[f.id for f in V.features if "highway" in f.tags])
    C = cw(PO); L = lengths(C); fr = max(L, key=lambda e: (C[e[0]][1] + C[(e[0] + 1) % len(C)][1]) / 2 - 99 * (e[1] < 12)); T.slab("podium floor", PO, G, G + .05, well=False, walked=True)
    T.room("podium", PO, G + .05, h0, {str(i): [*curtain_lights(l, .4, h0 - 1, bay=4.2, pier=.5)] if i != fr[0] else [o for o in curtain_lights(l, .4, h0 - 1, bay=4.2, pier=.5) if abs(o["at"]) - o["width"] / 2 > 5.2] + [{"at": x, "width": 2.6, "sill": 0, "springing": 3.2, "head": FLAT, "glass": False} for x in (-3.4, 0, 3.4)] for i, l in L if l > 3}, t=.6, about="THE PODIUM, one hall under the two towers")
    T.slab("podium storeys", PO, G + h0 + .05, hp, flatRoof=True, about="three storeys of meeting rooms over the hall"); [setting.walls(T, f"podium band {k + 1}", [PO], .7, .9, "pale", y, closed=True) for k, y in enumerate((G + h0 - .1, hp - .5))]
    a, b = C[fr[0]], C[(fr[0] + 1) % len(C)]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); ya = math.atan2(-(b[1] - a[1]), b[0] - a[0]); n_ = (math.sin(ya), math.cos(ya)); s_ = -1 if setting.within(PO, m[0] + n_[0], m[1] + n_[1]) else 1; ya += math.pi * (s_ < 0); n_ = (n_[0] * s_, n_[1] * s_)
    A("entrance roof", box(16, 7.0, .5, [at(m[0] + n_[0] * 3.5, 4.6, m[1] + n_[1] * 3.5, ya)], cantilever=9, flatRoof=True), about="the roof before the doors"); A("entrance posts", {"type": "column", "radius": .22, "height": 4.5, "sides": 14, "at": [at(m[0] + n_[0] * 6.4 + n_[1] * u, G - .01, m[1] + n_[1] * 6.4 - n_[0] * u) for u in (-7.2, 7.2)]}); setting.look(T, ["entrance roof", "entrance posts"], color="#8b9296", accent="#767d81", pat="metal", moss=False)
    RA, RB = radial(TA, ma), radial(TB, mb); one, two = lambda y: RB, lambda y: RA; T.body("debit", two, [hp - .02, 136], about="THE TWO TOWERS, each the other's image: 'debit and credit'", walked=True); T.story("deck", two, 136, 4.2, .4, about="a storey near the top"); T.body("debit upper", two, [140.2, H], well=False); T.body("credit", one, [hp - .02, 148], well=False); T.elevator([(G + .05, h0), (136, 4.2)], 6); T.cap(140.1)
    A("roof plant", box(12, 14, 3, [at(mb[0], 147.98, mb[1]), at(ma[0], H - .02, ma[1])])); T.items("deck chairs", "furniture/plain-chair", [(ma[0] + 6.5 * math.sin(T2 * k / 6), 136, ma[1] + 6.5 * math.cos(T2 * k / 6), 60 * k) for k in range(6)])
    fz = lambda x: max([z_ for (x0, z0), (x1, z1) in zip(PO, PO[1:] + PO[:1]) if min(x0, x1) <= x <= max(x0, x1) and abs(x1 - x0) > .01 for z_ in [z0 + (z1 - z0) * (x - x0) / (x1 - x0)]] or [zf]); S = setting; ins = lambda P: all(S.within(S._in(T.site_plans[0], 1), *p) for p in P); far = lambda x, z, d: math.hypot(x - m[0] - n_[0] * 19, z - m[1] - n_[1] * 19) > d and abs((x - m[0]) * n_[1] - (z - m[1]) * n_[0]) > 9.5
    BD = [P for x in range(-44, 60, 14) for P in [S.rect(x, fz(x + 5) + 7.5, x + 10, fz(x + 5) + 11.5)] if ins(P) and far(x + 5, fz(x + 5) + 9, 11) and all(far(a, b, 9) for a, b in P)]; S.bed(T, "forecourt beds", BD, "box", .6, about="beds of box under plane trees along the front"); S.trees(T, "forecourt trees", "plane", 11, [(sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4) for P in BD]); S.trees(T, "square trees", "plane", 11, [(x, z) for x in range(-44, 50, 13) for z in [fz(x) + 20] if ins([(x, z)]) and far(x, z, 9)], pits=1.1); S.lamps(T, [(x, z) for x in range(-38, 50, 19) for z in [fz(x) + 15] if ins([(x, z)]) and far(x, z, 7)], h=5)
    S.lawn(T, "roof garden", [S.oval(11, 6, 32, x, z) for x, z in ((-8, 30), (36, 8), (-34, -14), (8, -36)) if S.within(S._in(PO, 8), x, z) and min(math.dist((x, z), q) for q in RA + RB) > 12], .25, hp, about="green on the podium's roof")
    # Max Bill's endless ribbon: a square band bent round three ways, one face and one edge of 4.5 m
    bx, bz = m[0] + n_[0] * 19, m[1] + n_[1] * 19; n = 72; M = Mesh(); R_ = []
    for i in range(n): t = T2 * i / n; cr = (1.55 * math.cos(t) + .55 * math.cos(2 * t), 2.35 + 1.5 * math.sin(t) - .35 * math.sin(2 * t), .75 * math.sin(3 * t)); q = 1.5 * t; e1, e2 = (math.cos(t) * math.cos(q), math.sin(t) * math.cos(q), math.sin(q)), (-math.cos(t) * math.sin(q), -math.sin(t) * math.sin(q), math.cos(q)); R_.append([tuple(cr[j] + u * e1[j] * .62 + v * e2[j] * .2 for j in range(3)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    V0 = [p for R in R_ for p in R]; F0 = [(4 * i + j, 4 * i + (j + 1) % 4, (4 * i + 4 + (j + 1) % 4) if i < n - 1 else ((j + 1) % 4 + 2) % 4, (4 * i + 4 + j) if i < n - 1 else (j + 2) % 4) for i in range(n) for j in range(4)]; lo = min(p[1] for p in V0); M.V, M.F = [(x, y - lo, z) for x, y, z in V0], [f for a, b, c, d in F0 for f in ((a, b, c), (a, c, d))]; M.solid = None
    A("Kontinuitaet", {**M.part(at=[at(bx, G + .2, bz, ya)], cantilever=20)}, about="KONTINUITAET (Max Bill, 1986), an endless ribbon cut from one block of Sardinian granite, before the door"); setting.pool(T, "sculpture pool", oval(4.6, 4.6, 32, x=bx, z=bz), .5, .5, "grey", about="the basin it stands in"); A("sculpture foot", box(1.8, 1.4, .56, [at(bx, G - .01, bz, ya)])); setting.look(T, ["Kontinuitaet", "sculpture foot"], pattern="stone/granite", palette=["#b9b4ab", "#a8a39a", "#cac5bc", "#8b8780"], moss=False)
    T.done("THE DEUTSCHE BANK TOWERS, Frankfurt am Main (Walter Hanig, Heinz Scheid, Johannes Schmidt, 1979-84): two mirrors of broken glass facing each other over one hall. +z the Taunusanlage. MEASURED (OpenStreetMap contributors, ODbL; Wikipedia): the towers' and the podium's outlines, 155 m, 40 and 38 storeys. ESTIMATED: the podium's storeys, the forecourt. The hall and a storey high up are walked, a lift between.",
           [{"parts": ["debit", "debit upper", "credit"], "side": "out", "pattern": "materials/curtain wall", "palette": ["#7f98a8", "#6c8698", "#8fa7b5", "#b9c8d1"], "moss": False}, {"parts": ["podium storeys"], "surface": "wall", "pattern": "materials/curtain wall", "palette": ["#6f8896", "#5d7684", "#8299a5", "#a9a49a"], "moss": False}, {"parts": ["podium floor"], "pattern": "stone/marble", "palette": ["#d9d5cb", "#c6c1b5", "#e6e2d9", "#a8a296"]}, {"parts": ["roof plant"], **STEEL}, glass(["podium glass"], .35)], ("#a9a49a", "#948f85"), "1984", "Germany", height=155)


# WELL KNOWN: 180 m, 47 floors; white bands that wave round rounded balconies, glass bent round the corners. ESTIMATED: the plan (40 by 27 m, a lozenge), the balconies' rhythm: their bulge wanders up the corners.
@sky
def grand_tower():
    T = High("grand-tower", "Grand Tower, Frankfurt"); A = T.A; H = 178.0; fl = 3.55; V, F = T.land("grand-tower", 50.1085, 8.6544, 3.2, .7, 0, [[(-30, -36), (-38, 33), (34, 33), (28, -36)]], lambda F: [F[375714704]], "pale", about="EUROPE'S ALLEY, the square it stands on", sparse=("plane", 9, 8)); tier = [radial(F[i], (0, 0), 72, 1) for i in (375714704, 1391177594)]
    def plan(y): t = .5 * smooth((y - 146) / 4) + .5 * smooth((y - 163) / 4); return [(lerp(p[0], q[0], t), lerp(p[1], q[1], t)) for p, q in zip(*tier)]                                     # drawn in twice near the top
    def rim(y):
        P = plan(y); k = (y - 12) / fl; out = []
        for x, z in P: t = math.atan2(z, x); d = 1.1 + 1.25 * max(0, math.cos(4 * t + 1.1 + .34 * math.sin(k / 47 * T2 * 1.5) * 3)); r = math.hypot(x, z); out.append((x * (r + d) / r, z * (r + d) / r))
        return out
    T.rise(plan, H - .6, 11, 138, 3.55, step=3.0, ways=((0, 1), (0, -1)), about="THE TOWER, all glass behind its balconies", speed=6, hall="THE HALL", deck="a flat's floor near the top, all round")
    ys = [12 - .3 + fl * k for k in range(47)]; M = Mesh()
    for y in ys: a, b = rim(y), grow(plan(y), -.2); M.rings([lift3(a, y), lift3(a, y + .34), lift3(b, y + .34), lift3(b, y)], loop=True)
    A("balconies", M.part(at=O, cantilever=3), about="THE BALCONIES, a white rim to every floor, swelling and shrinking round the corners"); T.hoops("balcony rails", rim, [y + 1.35 for y in ys], r=.05, out=-.1); A("balcony posts", rails([[*lift3(grow(rim(y), -.1), y + .2)[j], *lift3(grow(rim(y), -.1), y + 1.35)[j]] for y in ys for j in range(0, len(rim(y)), 4)], .05)); T.body("crown", lambda y: grow(plan(y), 1.0), [H - .6, H + 1.4], well=False)
    T.cap(141.6); setting.lamps(T, [(-26, 22), (26, 24), (-24, -8), (24, -8), (0, 31)], h=5); setting.bed(T, "square beds", [setting.oval(4.5, 2.6, 24, s * 23, 15, s * .5) for s in (-1, 1)], "box", .6); setting.trees(T, "square trees", "plane", 9, [(-26, 8), (-29, 30), (29, 30), (26, -20), (-25, -22)], pits=.9); setting.benches(T, [(-18, 27, .2), (18, 28, -.2), (-26, 0, Q), (26, 2, Q)], stone="white")
    A("canopy", box(12, 5, .35, [at(0, 4.3, max(z for _, z in plan(0)) + 1.5)], cantilever=9, flatRoof=True), about="the roof before the door"); setting.look(T, ["canopy"], color="#e4e2dc", accent="#d0cdc6", pat="plain", moss=False)
    T.done("THE GRAND TOWER, Frankfurt am Main (Magnus Kaminiarz, 2016-20), the tallest house of flats in Germany. +z the south. MEASURED (Wikipedia): 180 m, 47 floors, 413 flats. (OpenStreetMap contributors, ODbL): its outline, 49 by 37 m, and the slimmer one at the top. ESTIMATED: at which floors it draws in, the balconies' swelling. The hall and the thirty-sixth floor are walked, a lift between.",
           [wall(["tower", "tower upper"], ["#6d828c", "#5d737d", "#8a9ca4", "#dfe3e3"], side="out"), {"parts": ["balcony rails", "balcony posts"], **STEEL}], ("#eceae5", "#d8d5ce"), "2020", "Germany", last=("balcony posts", "balcony rails"), height=180, floors=47)


# ---- BARCELONA ----------------------------------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: Jean Nouvel, 2005: 144.4 m, 38 storeys, an oval of 39.4 m, straight to the 18th storey or so and drawn in to a dome; 40 colours of sheet metal, earth red below to blue and white above, glass blades before them. ESTIMATED: the outline's curve.
@sky
def torre_agbar():
    T = High("torre-agbar", "Torre Agbar, Barcelona"); A = T.A; H = 144.4; ring_ = lambda r0, r1, y0, y1, a0, a1, n=14: Mesh().rings([[(r * math.sin(t), y, r * .96 * math.cos(t)) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))] for t in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]).part(at=O)
    V, F = T.land("torre-agbar", 41.4034, 2.1895, 1.7, -12.7, 0, [[(-46, 2), (-38, -22), (34, -52), (62, -46), (66, -22), (30, 46), (18, 52), (-4, 42)]], [oval(28, 27, 32)], "grey", about="THE GARDEN at its foot, as it is mapped", sparse=("plane", 9, 13), woods=("plane", 9, 9)); wy = G - .03
    for k, (a0, a1) in enumerate(((.13, Q - .13), (Q + .13, 3 * Q - .13), (3 * Q + .13, 4 * Q - .13))):
        for nm, r0, r1, y0, y1 in (("moat", 21.6, 26.4, wy - .1, G + .05), ("moat rim", 26.4, 26.9, 0, G + .42), ("moat kerb", 21.1, 21.6, 0, G + .3)): A(f"{nm} {k + 1}", ring_(r0, r1, y0, y1, a0, a1, 28 if k == 1 else 14), about="THE MOAT: a sheet of water round the tower, bridges over it to the doors" if nm == "moat" and not k else None)
    setting.look(T, [f"moat {k}" for k in (1, 2, 3)], pattern="materials/harbour water", palette=["#4d6c70", "#425f63", "#5a7c80", "#34494d"], moss=False); setting.look(T, [f"{n} {k}" for n in ("moat rim", "moat kerb") for k in (1, 2, 3)], pattern="stone/granite", palette=setting.STONES["grey"], moss=False)
    for k, q in enumerate((0, Q, 3 * Q)): A(f"door roof {k + 1}", box(7, 4.6, .22, [at(19.7 * math.sin(q), 3.5, 19.3 * math.cos(q), q)], cantilever=6, flatRoof=True), about="a thin roof over each door" if not k else None)
    setting.look(T, [f"door roof {k}" for k in (1, 2, 3)], color="#c9ced0", accent="#b4babd", pat="plain", moss=False)
    setting.lamps(T, [(30 * math.sin(t), 30 * math.cos(t)) for t in [T2 * i / 12 + .26 for i in range(12)]], h=4); setting.benches(T, [(28.4 * math.sin(t), 28.4 * math.cos(t), t) for t in (.5, .9, 2.0, 2.5, 3.8, 4.2, 5.2, 5.8)], stone="grey")
    def r(y): return 19.0 + .9 * math.sin(math.pi * min(1, y / 110)) if y < 62 else (19.0 + .9 * math.sin(math.pi * 62 / 110)) * max(.0, 1 - ((y - 62) / (H - 62)) ** 2.35) ** .5
    plan = lambda y: oval(r(y), r(y) * .94, 48); T.story("hall", plan, G, 8, .8, ((0, 1), (1, 0), (-1, 0)), about="THE HALL, in a dry moat in truth"); edges = [8 + G, 19, 30, 41, 52, 63, 74, 85, 96, 109, 122.0]
    for i, (a, b) in enumerate(zip(edges, edges[1:])): T.body(f"colours {i + 1}", plan, levels(a, b, 5.5 if b > 60 else 11), about="THE SKIN: squares of sheet metal in forty colours, from the red of the earth to the blue of the sky" if not i else None, **({"walked": True} if i == 9 else {}))
    T.story("deck", plan, 122, 4.0, .35, t=.15, about="under the dome of glass"); T.body("dome", plan, [126] + [126 + (H - .1 - 126) * math.sin(Q * k / 9) for k in range(1, 10)], well=False, about="THE DOME, clear glass over six floors"); ys = levels(9, 141, 2.75)
    T.hoops("blades", plan, ys, r=.07, out=.55, about="THE BLADES of glass standing off the skin, that blur its colours"); A("blade bars", rails([[*lift3(grow(plan(a), .5), a)[j], *lift3(grow(plan(b), .5), b)[j]] for a, b in zip(ys[::2], ys[2::2]) for j in range(0, 48, 4)], .05))
    T.elevator([(G, 8), (122, 4)], 5); T.items("deck chairs", "furniture/plain-chair", [(5 * math.sin(T2 * k / 6), 122, 5 * math.cos(T2 * k / 6), 60 * k) for k in range(6)]); T.cap(125.9)
    PAL = (["#8e2b27", "#b5402f", "#c96a3a", "#5d2a3a"], ["#a8352c", "#c4623a", "#4a5f86", "#d7a24a"], ["#b8503a", "#4d6f9c", "#7f93ad", "#d9b46a"], ["#4468a0", "#7c9cc0", "#b8524a", "#c9d3da"], ["#6f95c4", "#a9c2d9", "#dbe4ea", "#4f79b2"])
    MIX = lambda p, q, t: ["#" + "".join(f"{round(int(a[k:k + 2], 16) * (1 - t) + int(b[k:k + 2], 16) * t):02x}" for k in (1, 3, 5)) for a, b in zip(p, q)]; PAL10 = [MIX(PAL[min(4, int(v))], PAL[min(4, int(v) + 1)], v % 1) for v in [4 * i / 9 for i in range(10)]]      # (one scale of colours from foot to dome, no hard bands)
    add_patterns("materials", {"agbar panels": {"size": [3.7, 3.7], "palette": PAL[1], "_about": "the Torre Agbar's skin: squares of lacquered metal .92 m across in four colours by turns, a small window here and there (slots: the four colours)", "layers": [
        *[{"shape": "rect", "w": .9, "h": .9, "at": [r4(-1.3875 + .925 * i), r4(-1.3875 + .925 * j)], "fill": (i * 3 + j * 2 + i * j) % 4} for i in range(4) for j in range(4)], *[{"shape": "rect", "w": .74, "h": .74, "at": [r4(-1.3875 + .925 * i), r4(-1.3875 + .925 * j)], "fill": "#26333c"} for i, j in ((0, 1), (2, 3), (3, 0), (1, 2))]]}})
    T.done("THE TORRE AGBAR (Torre Glories), Barcelona (Jean Nouvel, 1999-2005): a geyser of concrete under a skin of colours and a veil of glass. +z the south. MEASURED (Wikipedia): 144.4 m, 38 storeys. (OpenStreetMap contributors, ODbL): 40 by 37 m at the foot, its garden. WELL KNOWN: forty colours, the moat. ESTIMATED: the outline's curve, the colours' order, the moat's width (in truth it lies deeper, a dry crater of steps and planting under the water's edge). The hall and a floor under the dome are walked, a lift between.",
           [*[{"parts": [f"colours {i + 1}"], "side": "out", "pattern": "materials/agbar panels", "palette": p, "moss": False} for i, p in enumerate(PAL10)], {"parts": ["dome"], "color": "#a9c4d4", "accent": "#8fb0c4", "pat": "plaster", "moss": False}, glass(["blades"], .5, "#c9dbe4", "#a9c3cf"), {"parts": ["blade bars"], **STEEL}], ("#8e5a50", "#74463e"), "2005", "Spain", last=("blades", "blade bars"), height=144.4, storeys=38)


# ---- THE GULF AND THE NEAR EAST -----------------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: SOM, 2011: 412.6 m, 80 floors, a square of about 60 m with a quarter cut away, the cut turning 130 degrees round the tower as it rises; limestone in two flared ribbons beside it, glass on the other sides; a hall 24 m high under a net of ribs. ESTIMATED: the plan's curve, the ribbons.
@sky
def al_hamra():
    T = High("al-hamra", "Al Hamra Tower, Kuwait City", (0, 0)); A = T.A; V, F = T.land("al-hamra", 29.3794, 47.9928, 28.4, 6.5, -9.5, [[(-46, -50), (-46, 60), (-40, 134), (40, 134), (46, 60), (46, -50)]], lambda F: [F[1456434410]], "sand", about="ITS GROUND on Al Shuhada Street", sparse=("palm", 9, 12)); mall = setting.cropped(F[1456434410], setting.rect(-60, 33, 60, 131)); mc = [sum(p[i] for p in mall) / len(mall) for i in (0, 1)]
    A("mall", {"type": "prism", "plan": setting.flat(mall), "height": 38, "railing": False, "flatRoof": True, "at": [at(0, G - .01, 0)]}, about="THE MALL at its foot, shops, a theatre and the cars over them, clad in stone"); M = Mesh(); [M.rings([lift3(grow(mall, .45, mc), y), lift3(grow(mall, .45, mc), y + .7)]) for y in (9.5, 16, 22.5, 29, 35.5)]; A("mall ledges", M.part(at=O), about="its ledges"); setting.look(T, ["mall"], surface="wall", pattern="materials/office windows", palette=["#d5c8ad", "#4f6672", "#c6b99e", "#b3a68b"], moss=False); setting.look(T, ["mall", "mall ledges"], pattern="stone/ashlar fine", palette="limestone", moss=False)
    mz = max(z for _, z in mall); mx = sum(x for x, z in mall if z > mz - 3) / max(1, sum(1 for x, z in mall if z > mz - 3)); S = setting; S.porch(T, "mall porch", mx, mz + .2, 0, 14, 5.0, 3.0, 5, about="the way into the mall, its doors closed here", shut=True); S.lawn(T, "mall roof garden", [S.oval(13, 7, 32, mc[0], z) for z in (62, 84, 106)], .3, G + 37.98, about="palms on the mall's roof"); S.trees(T, "mall roof palms", "palm", 6, [(mc[0] + d, z) for z in (62, 84, 106) for d in (-7, 0, 7)], y=G + 38.2); S.trees(T, "mall palms", "palm", 9, [(mx + d, mz + 2.2) for d in (-24, -16, 16, 24)], pits=1.1)
    for k, (x, z, q) in enumerate(((34.5, 0, Q), (-34.5, 0, -Q), (0, -34.5, math.pi))): A(f"door roof {k + 1}", box(13, 7, .4, [at(x, 5.2, z, q)], cantilever=9, flatRoof=True), about="a roof of steel before each door" if not k else None); A(f"door posts {k + 1}", {"type": "column", "radius": .2, "height": 5.1, "sides": 12, "at": [at(x + 2.8 * math.sin(q) + u * math.cos(q), G - .01, z + 2.8 * math.cos(q) - u * math.sin(q)) for u in (-5.8, 5.8)]}); setting.look(T, [f"door roof {k + 1}", f"door posts {k + 1}"], color="#b9bfc2", accent="#a2a9ac", pat="metal", moss=False)
    for s in (-1, 1): setting.pool(T, f"pool {'east' if s > 0 else 'west'}", [(s * a, b) for a, b in ((11, -46), (34, -46), (34, -40), (11, -40))[::s]], .45, .5, "sand", about="long basins before the northern door" if s < 0 else None); setting.jetrow(T, f"jets {'east' if s > 0 else 'west'}", [(s * 22.5, -43, 0)], 9, 2.3, 1.6, 0, .6)
    setting.trees(T, "palms", "palm", 9, [(s * x, z) for s in (-1, 1) for x, z in ((41.5, -36), (41.5, -24), (41.5, -12), (41.5, 12), (41.5, 24))] + [(s * 8.5, z) for s in (-1, 1) for z in (-41, -47)], pits=1.1); setting.lamps(T, [(s * x, z) for s in (-1, 1) for x, z in ((38, -43), (43, -18), (43, 18))], h=6); H = 380.0; n = 64; W = math.radians(52)
    mid = lambda y: lerp(math.radians(8), math.radians(-122), smooth(y / 412))
    def edge(t, a=30.5, e=7): s, c = abs(math.sin(t)), abs(math.cos(t)); return a / (s ** e + c ** e) ** (1 / e)
    def plan(y, d=0.0):
        """a square with round corners less the cut: the core's wall stands 9 m from the middle there"""
        m = mid(y); w = W * (1 - .25 * smooth((y - 300) / 110)); out = [(9 * math.sin(m + w * .8 * u), 9 * math.cos(m + w * .8 * u)) for u in (.9, .45, 0, -.45, -.9)][::-1]
        for i in range(n + 1): t = m + w + .035 + (T2 - 2 * w - .07) * i / n; r = edge(t) - d; out.append((r * math.sin(t), r * math.cos(t)))
        return out
    h0 = 20.0; T.story("hall", lambda y: plan(G, 0), G, h0, 1.2, ((1, 0), (-1, 0), (0, -1)), t=.5, bay=4, about="THE HALL, 20 m high under a net of ribs"); yd = 352.0
    T.body("tower", plan, levels(G + h0, yd, 7.0), walked=True, about="THE TOWER: a square wrapped round its cut, like a robe"); T.story("deck", plan, yd, 4.6, .5, about="the view, 352 m up"); T.body("tower upper", plan, levels(yd + 4.6, H, 5.0), well=False)
    M = Mesh()
    for s in (-1, 1):                                                                                             # (the robe's stone hems: from the cut's edges out past the top, to 412.6 m)
        R = []
        for y in levels(G, 412.4, 7.4):
            m = mid(y); w = W * (1 - .25 * smooth((y - 300) / 110)); top = smooth((412.6 - y) / (70 if s > 0 else 46)) ** .5; t = m + s * w; u = (math.sin(t), math.cos(t)); v = (math.cos(t) * s, -math.sin(t) * s); r1 = 9 + (edge(t) + .7 - 9) * max(.03, top if y > 365 else 1)
            R.append([(u[0] * r + v[0] * q, y, u[1] * r + v[1] * q) for r, q in ((8.0, -1.6), (r1, -2.2 - 2.6 * (1 - y / 412)), (r1, .9), (8.0, .9))])
        M.rings(R)
    A("stone hems", M.part(at=O), about="THE TWO HEMS of Jura limestone beside the cut, 412.6 m to their tips"); T.body("core head", lambda y: oval(9, 9, 24), [H, 398], well=False)
    T.hoops("floor lines", plan, [y for y in levels(G + h0 + 4, H, 12.2)], r=.14, out=.05); A("hall ribs", rails([[18 * math.sin(a), G, 18 * math.cos(a), 24 * math.sin(a + d), G + h0 - .1, 24 * math.cos(a + d)] for a in [T2 * k / 14 for k in range(14)] if not -.9 < (a + math.pi) % T2 - math.pi < 1.2 for d in (-.16, .16)], .7), about="THE LAMELLAS, the net of ribs the columns spread into")
    T.elevator([(G, h0), (yd, 4.6)], 9); T.cap(yd + 4.5); T.done("AL HAMRA TOWER, Kuwait City (Skidmore, Owings & Merrill, 2005-11): a square tower with a quarter of its floor cut away, the cut turning with the height, so that the sea is seen from every floor and the desert's sun meets stone. +z the south, where the cut begins. MEASURED (Wikipedia): 412.6 m, 80 floors. (OpenStreetMap contributors, ODbL): 60 by 58 m, the mall's outline, 98 m of its 130 here. WELL KNOWN: the cut's turn of 130 degrees, its hems of limestone. ESTIMATED: the curves, the forecourt with its basins. The hall and a storey at 352 m are walked, a lift between.",
        [wall(["tower", "tower upper"], ["#5f7f8c", "#50707d", "#7f9ba6", "#c9cfcc"], side="out"), {"parts": ["floor lines"], **STEEL}, {"parts": ["stone hems", "core head"], "pattern": "stone/ashlar fine", "palette": "limestone", "scale": 2.0, "moss": False}], ("#d9cdb4", "#c4b698"), "2011", "Kuwait", last=("floor lines",), height=412.6, floors=80)


# MEASURED (the structure's papers): 300 m; the core of concrete 18 m across below and 13 above; no column at the ground; a pool 80 m up standing 12 m out; steel mesh all over. ESTIMATED: the outline (the torch of the Asian Games), which storeys fill it.
@sky
def aspire_tower():
    T = High("aspire-tower", "Aspire Tower, Doha"); A = T.A; T.plaza(46); H = 238.0; core = lambda y: oval(*[lerp(9.0, 6.5, min(1, y / 238))] * 2, 32); w = SR + .03
    P = [(G, 20.0), (18, 16.6), (40, 13.9), (70, 12.6), (105, 12.5), (140, 13.6), (175, 15.8), (205, 18.6), (228, 21.4), (243, 23.5)]
    def r(y): i = max(k for k in range(len(P) - 1) if P[k][0] <= max(y, G)); (a, b), (c, d) = P[i], P[i + 1]; return lerp(b, d, smooth((y - a) / (c - a)) * .35 + .65 * (y - a) / (c - a))
    skin = lambda y: oval(r(y), r(y), 48); A("core foot", {"type": "enclosure", "plan": {"sides": 16, "radius": 9.1}, "thickness": 1.5, "height": 9 - G, "interior": True, "openings": [], "faces": {str(k): [{"at": 0, "width": 2.4, "sill": 0, "springing": 2.9, "head": FLAT, "glass": False}] for k in (0, 4, 8, 12)}, "at": [at(0, G, 0)]}, about="the way in, through the core itself: nothing else stands on the ground")
    T.body("core", core, [9, 212], walked=False, about="THE CORE of concrete, 18 m across at the foot, that carries everything")
    for i, (a, b) in enumerate(((9, 15), (47, 72), (97, 130), (152, 196))): T.body(f"storeys {i + 1}", lambda y: oval(r(y) - 1.4, r(y) - 1.4, 48), levels(a, b, 8), about="what hangs on it: a clubhouse, a hotel, a museum" if not i else None)
    T.body("deck floor", lambda y: oval(r(y) - .8, r(y) - .8, 48), [204, 212], walked=True); T.story("deck", skin, 212, 5, 1.4, about="THE RESTAURANT that turned, 212 m up"); T.body("head", lambda y: oval(r(y) - .8, r(y) - .8, 48), [217, 224, 231, H], well=False)
    lv = levels(5, 243, 7.0); N = 32; pt = lambda y, k, q=.0: ((r(y) + q) * math.sin(T2 * k / N), y, (r(y) + q) * math.cos(T2 * k / N)); A("mesh", Mesh().rings([[pt(y, k) for k in range(N)] for y in lv] + [[pt(y, k, -.1) for k in range(N)] for y in lv[::-1]], loop=True).part(at=O, cantilever=12), about="THE SKIN of stainless steel mesh, 30,000 square metres, half to be seen through")
    A("net", rails([[*pt(a, k + d, .1), *pt(b, k + 1 - d, .1)] for i, (a, b) in enumerate(zip(lv, lv[1:])) for k in range(N) for d in ((0, 1) if (i + k) % 2 else ())] + [[*pt(y, k, .1), *pt(y, k + 1, .1)] for y in lv[::4] for k in range(N)], .11), about="the net of steel that holds it")
    A("pool", box(9, 24, 2.2, [at(0, 79, 15)], cantilever=20), about="THE POOL, 80 m up, standing 12 m out of the skin"); A("pool water", box(7.6, 11, .03, [at(0, 81.2, 20.6)])); A("torch", Mesh().rings([circ(4.6, H, 24), circ(3.6, 270, 24), circ(.25, 300, 24)]).part(at=O), about="THE FLAME's mast, to 300 m: it burned for the Asian Games of 2006"); A("torch rim", turned([(23.6, 242.6), (23.6, 243.6), (22.9, 243.6), (22.9, 242.6)], 48).part(at=O, cantilever=12)); A("rim stays", rails([[4.4 * math.sin(T2 * k / 16), 247, 4.4 * math.cos(T2 * k / 16), 23.2 * math.sin(T2 * k / 16), 243.3, 23.2 * math.cos(T2 * k / 16)] for k in range(16)], .2)); T.elevator([(G, 9 - G), (212, 5)], 6); T.cap(216.9)
    T.items("deck chairs", "furniture/plain-chair", [(11 * math.sin(T2 * k / 8), 212, 11 * math.cos(T2 * k / 8), 45 * k) for k in range(8)])
    T.done("THE ASPIRE TOWER (the Torch), Doha (Hadi Simaan with Arup, 2005-07): a torch held up for the Asian Games of 2006, all its storeys hung on one core. +z the pool's side. MEASURED (Wikipedia; the engineers' papers): 300 m, the core 18 to 13 m across, the pool at 80 m, 12 m out. ESTIMATED: the outline, the storeys' places. The way in and the restaurant are walked, a lift between.",
        [{"parts": ["mesh"], "color": "#b9c4cc", "accent": "#a5b2bb", "pat": "plaster", "opacity": .42, "moss": False}, {"parts": ["pool water"], "color": "#58b4c4", "accent": "#46a0b0", "pat": "plain"}, wall(["storeys 1", "storeys 2", "storeys 3", "storeys 4", "deck floor", "head"], ["#51717f", "#44626f", "#8ba0a9", "#c8d0d3"], side="out"), {"parts": ["net", "torch", "torch rim", "rim stays", "pool"], **STEEL}], ("#c6c0b4", "#b2aca0"), "2007", "Qatar", last=("pool", "pool water", "mesh", "torch rim", "rim stays", "net"), height=300)


# MEASURED (the Council on Tall Buildings): 180 m, 48 floors, 2019-23; WELL KNOWN: pointed arches after the citadel's at its head. ESTIMATED: all else -- a square of 34 m with cut corners, the arches' size.
@sky
def e1_tower():
    T = High("e1-tower", "E1 Tower, Erbil"); A = T.A; T.plaza(40); a = 17.0; sq = lambda y: box4(a, a, 3.2); T.rise(sq, 156, 12, 148, 4.4, step=200, ways=((0, 1), (0, -1), (1, 0), (-1, 0)), about="THE TOWER of flats and offices", speed=6, deck="the view over the citadel"); n = 10
    def arch(w, s, rise): return [(-w + 2 * w * i / (2 * n), s + rise * (1 - abs(1 - i / n) ** 1.9)) for i in range(2 * n + 1)]
    wing = 13.8; out = [(-wing, 0), (-wing, 24)] + [(wing, 24), (wing, 0)]; holes = [[(c + x, y) for x, y in [(-2.6, 0)] + arch(2.6, 11 if c else 14, 4.6) + [(2.6, 0)]] for c in (-8.4, 0, 8.4)]; line = [(-wing, 0)]
    for h in holes: line += h
    line += [(wing, 0), (wing, 21)] + arch(wing, 21, 3.0)[::-1][1:-1] + [(-wing, 21)]
    A("crown arches", {"type": "screen", "outline": [[r4(u), r4(v)] for u, v in line], "t": 1.0, "at": [at((a - .5) * math.sin(q), 156, (a - .5) * math.cos(q), q) for q in (0, Q, 2 * Q, 3 * Q)]}, about="THE CROWN: pointed arches after the doors of Erbil's citadel, one on every side"); A("crown corners", {"type": "prism", "plan": {"points": [[1.7, -1.7], [1.7, 1.7], [-1.7, 1.7], [-1.7, -1.7]]}, "height": 22, "flatRoof": True, "at": [at(s * (a - 1.95), 155.98, t * (a - 1.95), math.pi / 4) for s in (-1, 1) for t in (-1, 1)]}); A("crown lantern", Mesh().rings([lift3(oval(8, 8, 16), y) for y in (155.98, 172)] + [lift3(oval(.1, .1, 16), 180)]).part(at=O), about="the glass point within, 180 m")
    A("piers", box(.8, .7, 156 - 12 - G, [at(x + nx * .2, 12 + G, z + nz * .2, math.atan2(nx, nz)) for x, z, y, nx, nz in fins_on(sq(0), 5.4)]), about="its piers"); T.cap(152.3)
    T.done("THE E1 TOWER (Erbil One), Kurdistan (Rapar Wali Jabbar, 2019-23), the tallest building of Iraq when it was done; its head remembers the citadel, lived in for six thousand years. +z the south. MEASURED (the Council on Tall Buildings): 180 m, 48 floors. ESTIMATED: the plan, 34 m square, and the crown's arches. The hall and a storey under the crown are walked, a lift between.",
        [wall(["tower", "tower upper", "crown lantern"], ["#48677a", "#3c596b", "#8c8475", "#d9cdb2"], side="out"), {"parts": ["hall", "piers", "crown arches", "crown corners"], "pattern": "stone/ashlar fine", "palette": "sandstone", "scale": 1.6, "moss": False}], ("#d8c49c", "#c0aa80"), "2023", "Iraq", height=180, floors=48)


# ---- CHINA --------------------------------------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: SOM (Adrian Smith), 1994-99: 420.5 m, 88 floors, built on the eight: tiers of fewer and fewer floors, each a little flared, a concrete core of eight sides, eight great columns; the view on the 88th floor at 340 m, the hotel's atrium under it. ESTIMATED: the tiers' widths, the crown.
@sky
def jin_mao():
    T = High("jin-mao", "Jin Mao Tower, Shanghai"); A = T.A; V, F = T.land("jin-mao", 31.2372, 121.5014, -.4, -5.6, 0, [[(-92, -72), (-92, 66), (60, 82), (56, -46), (40, -62), (-60, -92)]], lambda F: [setting.rect(-28, -28, 28, 28), setting.rect(-46, -10, 46, 10), setting.rect(-10, -48, 10, 48), F[167061959]], "warm", about="ITS OWN BLOCK on Century Avenue", roads=True, sparse=("ginkgo", 9, 12))
    hall_ = F[167061959]; hc = [sum(p[i] for p in hall_) / len(hall_) for i in (0, 1)]; X0, X1, Z0_, Z1_ = min(p[0] for p in hall_), max(p[0] for p in hall_), min(p[1] for p in hall_), max(p[1] for p in hall_); A("podium", {"type": "prism", "plan": setting.flat(hall_), "height": 21, "railing": False, "flatRoof": True, "at": [at(0, G - .01, 0)]}, about="THE LOW HALL beside it: shops, a concert hall, a theatre"); M = Mesh(); nz = 24
    for s, x0, x1 in ((-1, X0 - .5, hc[0] - 1.2), (1, hc[0] + 1.2, X1 + .5)): M.rings([[(x, 21 + h + e, z) for x, h, e in ((x0 if s < 0 else x1, 9.5, 0), (x1 if s < 0 else x0, 1.6, 0), (x1 if s < 0 else x0, 1.6, .6), (x0 if s < 0 else x1, 9.5, .6))] for z in (Z0_ + 2, Z1_ - 2)])
    A("podium roof", M.part(at=O, cantilever=20), about="its roof, an open book: two leaves of steel rising from the spine"); A("podium ribs", rails([[x, 21, z, x, 21 + h, z] for z in levels(Z0_ + 6, Z1_ - 6, 11) for x, h in ((X0 + 2.0, 8.9), (X1 - 2.0, 8.9), (hc[0] - 9, 4.4), (hc[0] + 9, 4.4))], .16)); setting.look(T, ["podium"], surface="wall", pattern="materials/curtain wall", palette=["#6b7f86", "#5b6f77", "#9aa4a5", "#d5d3c6"], moss=False); setting.look(T, ["podium roof", "podium ribs"], pattern="materials/metal", palette=["#c9c8bc", "#b5b4a8", "#dcdbd0", "#98978c"], moss=False)
    for k in range(4):                                                                                           # the four halls before the doors, granite piers under an arched roof of glass and steel
        q = Q * k; L = lambda u, v, y, a_=0.0, q=q: at(u * math.cos(q) + v * math.sin(q), y, -u * math.sin(q) + v * math.cos(q), q + a_); A(f"porch piers {k + 1}", box(1.5, 1.5, 8.0, [L(s * 7.6, v, G - .01) for s in (-1, 1) for v in (31, 37.5, 44)]), about="FOUR PORCHES, one to each side, granite piers under a vault of glass and steel" if not k else None); vt = Mesh(); vt.rings([[(r * math.sin(t) * 1.02, 8.1 + r * .32 * math.cos(t) - .1, v) for r, ts in ((8.3, 1), (7.95, -1)) for t in [ts * (-Q + math.pi * i / 12) for i in range(13)]] for v in (27.8, 45.6)]); A(f"porch vault {k + 1}", vt.part(at=[L(0, 0, 0)], cantilever=9)); A(f"porch beams {k + 1}", box(16.9, .5, .7, [L(0, v, 7.7) for v in (31, 37.5, 44)], flatRoof=True))
        setting.look(T, [f"porch piers {k + 1}"], pattern="stone/granite", palette="granite-red", moss=False); setting.look(T, [f"porch vault {k + 1}"], color="#a9bfc4", accent="#90a8ae", pat="plaster", opacity=.6, moss=False); setting.look(T, [f"porch beams {k + 1}"], color="#c9c8bc", accent="#b5b4a8", pat="metal", moss=False)
    setting.trees(T, "plaza trees", "ginkgo", 9, [(s * x, z) for s in (-1, 1) for x, z in ((20, 50), (20, 60), (30, 42), (42, 30), (42, 42), (42, -30))] + [(-20, -44), (20, -44)], pits=.9); setting.bed(T, "beds", [setting.rect(14, 34, 24, 44), setting.rect(-24, 34, -14, 44)], "box", .5); setting.bed(T, "flowers", [setting.rect(16.5, 36.5, 21.5, 41.5), setting.rect(-21.5, 36.5, -16.5, 41.5)], "red", .75); setting.lamps(T, [(s * x, z) for s in (-1, 1) for x, z in ((12, 52), (12, 64), (34, 34), (50, 12), (34, -34))], h=6); setting.pool(T, "fountain", oval(6, 6, 36, z=60), .55, .6, "warm", about="the round basin of the drive"); setting.jetring(T, "fountain jets", 0, 60, 4.2, 20, 2.4, 1.8, .6); setting.jets(T, "fountain jet", [(0, 60)], 5, .1, 7, .5, .6)
    tops = [68, 126, 174, 212, 242, 266, 285, 300, 312, 322, 331, 340.1]; hw = lambda i: 27.0 - .78 * i
    def plan(i, f=0.0):
        a = hw(i) + f; n1, n2 = 3.0, 6.0; return [(s * x, t * z) for s, t, P in ((1, 1, ((a, a - n2), (a - n1 * .5, a - n2), (a - n1 * .5, a - n1), (a - n1, a - n1), (a - n1, a - n1 * .5), (a - n2, a - n1 * .5), (a - n2, a))), (-1, 1, None), (-1, -1, None), (1, -1, None)) for x, z in (P or [])]
    def ring(i, f=0.0): P = plan(i, f); return P + [(-x, z) for x, z in P[::-1]] + [(-x, -z) for x, z in P] + [(x, -z) for x, z in P[::-1]]
    T.story("hall", lambda y: ring(0), G, 12, 1.4, ((0, 1), (0, -1), (1, 0), (-1, 0)), t=.5, bay=3.6, about="THE HALL"); y = 12 + G; M = Mesh()
    for i, b in enumerate(tops):
        h = b - y; f = lambda u, i=i, y=y, h=h: ring(i, [0.0, -.55, .5, .5][min(3, [0, .55, .985, 1].index(round((u - y) / h, 3)))]); T.body(f"tier {i + 1}", f, [y, y + .55 * h, y + .985 * h, b], flatRoof=i < len(tops) - 1, about="THE TIERS of sixteen floors, fourteen, twelve ..., each leaning in and flaring out again like a pagoda's" if not i else None, **({"walked": True} if i == len(tops) - 1 else {}))
        P, R = ring(i, -.3), ring(i, .9); M.rings([lift3(R, b - .8), lift3(R, b + .9), lift3(P, b + .9), lift3(P, b - .8)], loop=True); y = b
    A("tier crowns", M.part(at=O), about="steel crowns at every tier's head"); i = len(tops); T.story("deck", lambda y: ring(i), 340.1, 5, .8, about="THE SKYWALK on the 88th floor, 340 m up"); y = 345.1
    for k, (b0, b1) in enumerate(zip([12 + G] + tops, tops)): A(f"mullions {k + 1}", box(.3, .5, r4((b1 - b0) * .97), [at(x + nx * .1, b0, z + nz * .1, math.atan2(nx, nz)) for x, z, _, nx, nz in fins_on(ring(k, -.1), 3.6)]), about="the lattice of steel bars before the glass" if not k else None)
    for k, (h, j) in enumerate(((9, 15), (8, 18.5), (8, 22))): T.slab(f"crown {k + 1}", ring(min(j, 22), .2), y - .01, y + h, well=False, flatRoof=True, about="the crown, three more steps" if not k else None); y += h
    R = lambda r, y: lift3(oval(r, r, 8), y); M = Mesh().rings([R(8.2, y - .01), R(6.0, y + 7), R(2.6, y + 16), R(1.5, y + 24)]); M.rings([R(3.4, y + 15), R(3.8, y + 16), R(2.2, y + 17)]); M.rings([R(1.2, y + 23), R(.9, 408), R(.1, 420.5)]); [M.rings([[(x * c - z * s, yy, x * s + z * c) for x, z in ((1.0, -.15), (r, -.15), (r, .15), (1.0, .15))] for yy, r in ((y + 4, 8.0), (y + 14, 5.4), (y + 27, 1.6))]) for q in range(8) for s, c in [(math.sin(Q * q / 2), math.cos(Q * q / 2))]]; A("spire", M.part(at=O), about="THE SPIRE, a lotus bud of steel, to 420.5 m"); T.elevator([(G, 12), (340.1, 5)], 9.1); T.cap(345.0)
    T.items("deck chairs", "furniture/plain-chair", [(10 * math.sin(T2 * k / 8), 340.1, 10 * math.cos(T2 * k / 8), 45 * k) for k in range(8)])
    T.done("THE JIN MAO TOWER, Shanghai ('golden prosperity'; Skidmore, Owings & Merrill, Adrian Smith, 1994-99): a pagoda of steel and glass counted in eights. +z the south. MEASURED (Wikipedia): 420.5 m, 88 floors, the view at 340.1 m. ESTIMATED: the tiers' heights and widths (54 m square at the foot), the spire. The hall and the 88th floor are walked, a lift between. Around it: the porches (OpenStreetMap contributors, ODbL: 17 by 18 m), the low hall with its roof like an open book, its outline MEASURED, its roof ESTIMATED. NOT BUILT: the hotel's atrium.",
        [wall([f"tier {k}" for k in range(1, 13)] + [f"crown {k}" for k in (1, 2, 3)], ["#6b7f86", "#5b6f77", "#9aa4a5", "#d5d3c6"], side="out"), {"parts": ["hall"], "pattern": "stone/granite", "palette": "granite-red"}, {"parts": ["tier crowns", "spire"] + [f"mullions {k}" for k in range(1, 13)], "pattern": "materials/metal", "palette": ["#c9c8bc", "#b5b4a8", "#dcdbd0", "#98978c"]}], ("#c9c8bc", "#b0afa4"), "1999", "China", height=420.5, floors=88, view=340.1)


# MEASURED (the Council on Tall Buildings): two towers of 220 m, 58 floors, 2018. ESTIMATED: all else: squares of 42 m with round corners, a slit of light down two sides, a low hall between.
@sky
def tianfu_ifc():
    T = High("tianfu-ifc", "Tianfu International Financial Center, Chengdu", (-30, 0)); A = T.A; H = 220.0; S = setting; KE = ("tianfu-ifc", 30.58447, 104.06350, -119, -64, 90); _, F = T.land(*KE, [[(-72, -42), (-72, 60), (-44, 100), (44, 100), (72, 60), (72, -42)]], lambda F: [F[475895964], F[475895965]], "pale", about="THEIR FORECOURT on the city's axis, its two basins as they are mapped", sparse=("ginkgo", 9, 11)); cen = lambda P: tuple((min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in (0, 1)); RW, RE = (radial(F[i], cen(F[i]), 44, 1) for i in (475895964, 475895965)); two, one = lambda y: RE, lambda y: RW; mx, me = cen(RW), cen(RE)
    S.trees(T, "forecourt trees", "ginkgo", 9, [(s * x, z) for s in (-1, 1) for x, z in ((8, 36), (8, 48), (52, 44), (60, 30), (64, 8), (64, -12), (42, 86), (24, 94))], pits=.9); S.lawn(T, "forecourt lawns", [S.oval(11, 5, 30, s * 46, 62, -s * .8) for s in (-1, 1)] + [S.oval(5, 12, 30, 0, -24, 0), S.oval(4, 9, 30, 0, 10, 0)], .25, about="lawns rounded as the towers"); S.bed(T, "forecourt flowers", [S.oval(6, 2, 24, s * 46, 62, -s * .8) for s in (-1, 1)], "red", .4, G + .2); S.lamps(T, [(s * x, z) for s in (-1, 1) for x, z in ((12, 42), (40, 40), (12, 92), (68, 20), (68, -30))], h=6); S.jets(T, "basin jets", [(s * x, z) for s in (-1, 1) for x in (13, 20, 27) for z in (62, 70, 78) if any(S.within(f, s * x, z) for i, f in F.items() if len(f) > 3 and i not in (475895964, 475895965) and max(p[1] for p in f) < 92 and min(p[1] for p in f) > 45)], 3, .07, 6, .4); S.porch(T, "east porch", me[0], max(z for _, z in RE) - .3, 0, 9, 4.2, 3.2, 4, about="the way into the eastern tower, its doors closed here"); A("door roof", box(11, 5, .35, [at(mx[0], 5.0, max(z for _, z in RW) + .9)], cantilever=9, flatRoof=True), about="the roof before the hall's doors"); A("door posts", {"type": "column", "radius": .2, "height": 4.9, "sides": 12, "at": [at(mx[0] + s * 5, G - .01, max(z for _, z in RW) + 2.9) for s in (-1, 1)]}); S.look(T, ["door roof", "door posts"], color="#c9ced0", accent="#b1b8bb", pat="metal", moss=False)
    T.story("hall", one, G, 14, 1.2, ((0, 1), (0, -1), (1, 0)), about="the hall of the western tower"); T.body("west tower", one, [14 + G, 196], walked=True, about="TWO TOWERS alike"); T.story("deck", one, 196, 4.4, .5); T.body("west tower upper", one, [200.4, H - 18], well=False); T.body("east tower", two, [G, H - 18], well=False)
    for s, nm in ((-1, "west"), (1, "east")): P = (two if s > 0 else one)(0); lo_, hi_ = min(s * p[0] for p in P), max(s * p[0] for p in P); A(f"{nm} crown", Mesh().rings([lift3(P, H - 18.02), [(x, H - 17 + 17 * (hi_ - s * x) / (hi_ - lo_), z) for x, z in P]]).part(at=O), about="their heads cut aslant, leaning toward each other" if s < 0 else None)
    A("light slits", box(1.0, .6, H - 33, [at(c[0], 15, min((p for p in P if (p[1] - c[1]) * t > 0), key=lambda p: abs(p[0] - c[0]))[1]) for P, c in ((RW, mx), (RE, me)) for t in (-1, 1)]), about="a line of light down two sides")
    A("fins", box(.35, .6, H - 33, [at(x + nx * .2, 15, z + nz * .2, math.atan2(nx, nz)) for P in (one(0), two(0)) for x, z, _, nx, nz in fins_on(P[::-1], 5.2)]), about="its fins"); T.elevator([(G, 14), (196, 4.4)], 7); T.cap(200.3); T.items("deck chairs", "furniture/plain-chair", [(mx[0] + 9 * math.sin(T2 * k / 8), 196, mx[1] + 9 * math.cos(T2 * k / 8), 45 * k) for k in range(8)])
    T.done("THE TIANFU INTERNATIONAL FINANCIAL CENTER, Chengdu (2018): twin towers at the southern end of the city's axis. +z the east, the axis. MEASURED (the Council on Tall Buildings; OpenStreetMap contributors, ODbL): 220 m, 58 floors each, the two outlines, their heads 18 m aslant, the basins. ESTIMATED: the fins, which way the heads fall, the planting. NOT BUILT: the low houses of the centre round them. The western tower's hall and a storey at 196 m are walked, a lift between.",
        [wall(["west tower", "west tower upper", "east tower", "west crown", "east crown"], ["#688796", "#587684", "#88a1ad", "#cfd7da"], side="out"), {"parts": ["light slits"], "color": "#f4ecd2", "accent": "#e6dab4", "pat": "plain"}, {"parts": ["fins"], **STEEL}], ("#c9ced0", "#b1b8bb"), "2018", "China", height=220, floors=58)


# ---- TWISTED, BENT AND ROUND --------------------------------------------------------------------------------------------------------------------------------
# WELL KNOWN: MAD, 2007-12: 179.5 m (56 storeys, turned 209 degrees) and 161 m (50, turned 200), every floor the same oval turned a little on the last, 1 to 8 degrees, most in the middle; a balcony all round. ESTIMATED: the oval (half widths 19 and 13.5 m), how the turn is shared out.
@sky
def absolute_world():
    T = High("absolute-world", "Absolute World, Mississauga", (-35, 0)); A = T.A; fl = 3.15; V, F = T.land("absolute-world", 43.5949, -79.6355, 7.0, 22.2, 134.2, [[(-62, -30), (-62, 30), (-30, 52), (40, 52), (62, 30), (62, -38), (-20, -46)]], lambda F: [oval(20.5, 15.5, 24, x=-35), oval(20.5, 15.5, 24, x=35), F[57827130]], "pale", about="THE COURT between the two towers and the shops, its round drive as it is mapped", roads=True, sparse=("maple", 9, 12), woods=("maple", 9, 10))
    sh = setting.cropped(F[57827130], setting.rect(-61, -60, 61, 60)); A("shops", {"type": "prism", "plan": setting.flat(sh), "height": 10.5, "railing": False, "flatRoof": True, "at": [at(0, G - .01, 0)]}, about="THE ROW OF SHOPS and offices along the street, three storeys of glass"); cs = [sum(p[i] for p in sh) / len(sh) for i in (0, 1)]; A("shops' roof", Mesh().rings([lift3(grow(sh, .8, cs), y) for y in (G + 10.45, G + 11.1)]).part(at=O, cantilever=3)); setting.look(T, ["shops"], pattern="materials/glass wall", palette=["#6f8792", "#a9bcc4", "#4b6069", "#dfe2e1"], moss=False); setting.look(T, ["shops' roof"], color="#eceeed", accent="#d8dbda", pat="plain", moss=False)
    setting.pool(T, "court pool", oval(7.5, 3.6, 28, z=18), .5, .5, "pale", about="a basin in the court"); setting.jets(T, "court jets", [(x, 18) for x in (-4.5, -2.2, 0, 2.2, 4.5)], 2.6, .05, 5, .25, .6); setting.trees(T, "court trees", "maple", 8, [(x, z) for z in (28, 38) for x in (-46, -38, -28, 28, 40, 48)] + [(-14, 32), (14, 32), (-8, -24), (8, -24)], pits=.9); setting.hedges(T, "hedges", [[(-12, 25), (-4, 27), (4, 27), (12, 25)], [(-56, -22), (-40, -27), (-24, -25)], [(24, -25), (40, -27), (56, -22)]]); setting.benches(T, [(-9, 22.8, math.pi), (0, 23.4, math.pi), (9, 22.8, math.pi)]); setting.lamps(T, [(x, z) for x in (-54, -18, 18, 54) for z in (-18, 24)], h=4.5)
    setting.porch(T, "smaller porch", 35, 12.3, 0, 7.5, 3.4, 2.6, 3, about="the way into the smaller tower, its doors closed here"); [A(f"door roof {k + 1}", box(8, 4.4, .25, [at(x, 3.7, z)], cantilever=6, flatRoof=True), about="a roof over the doors" if not k else None) for k, (x, z) in enumerate(((-35, 12.4), (-35, -12.4)))]
    for s, H, deg, n in ((-1, 179.5, 209, 56), (1, 161.0, 200, 50)):
        cx, cz = s * 35, 0; turn = lambda y: math.radians(deg) * smooth(max(0, y - 8) / (H - 8)) + (0 if s < 0 else 1.2); nm = "taller" if s < 0 else "smaller"
        plan = lambda y, a=16.6, b=11.2: oval(a, b, 44, 2.0, turn(y), cx, cz); rim = lambda y: plan(y, 19.4, 13.8)
        if s < 0: T.story("hall", plan, G, 7.5, .6, ((0, 1), (0, -1)), about="the hall"); T.body(f"{nm} tower", plan, levels(G + 7.5, 166, fl), walked=True, about="TWO TOWERS of one oval floor, turned a little at every storey: the people call the taller Marilyn"); T.story("deck", plan, 166, fl, .3, sill=.15, about="a storey near the top"); T.body(f"{nm} tower upper", plan, levels(166 + fl, H - 1.5, fl), well=False); T.elevator([(G, 7.5), (166, fl)], 6); T.cap(166 + fl - .1)
        else: T.body(f"{nm} tower", plan, levels(G, H - 1.5, fl), well=False)
        ys = [7.6 + (H - 9.5) * j / (n - 2) for j in range(n - 1)]; M = Mesh()
        for y in ys: M.rings([lift3(P, h) for P, h in ((rim(y), y - .24), (rim(y), y), (plan(y, 16.3, 10.9), y), (plan(y, 16.3, 10.9), y - .24))], loop=True)
        A(f"{nm} balconies", M.part(at=O, cantilever=3), about="the BALCONIES, one all round each floor" if s < 0 else None); T.hoops(f"{nm} rails", rim, [y + 1.05 for y in ys], r=.04, out=-.12); T.body(f"{nm} roof", rim, [H - 1.52, H], well=False)
    T.items("deck chairs", "furniture/plain-chair", [(-35 + 7 * math.sin(T2 * k / 6), 166, 7 * math.cos(T2 * k / 6), 60 * k) for k in range(6)])
    T.done("ABSOLUTE WORLD, Mississauga, Ontario (MAD, Ma Yansong, 2007-12): two towers of flats, turned round like a body in a dance. +z the court and its round drive. MEASURED (OpenStreetMap contributors, ODbL; Wikipedia): where the two stand, 70 m apart, ovals of 41 by 30 m, the shops, the drive; 179.5 and 161 m, 56 and 50 storeys, turned 209 and 200 degrees. ESTIMATED: the turn's shares, the court's basin and planting. The taller one's hall and a storey near its top are walked, a lift between.",
        [wall(["taller tower", "taller tower upper", "smaller tower"], ["#5d7a88", "#4e6a77", "#8aa0aa", "#cdd3d5"], side="out"), {"parts": ["taller rails", "smaller rails"], "color": "#bcd0d8", "accent": "#a5bcc6", "pat": "plain", "moss": False}], ("#e9ebea", "#d2d6d6"), "2012", "Canada", last=("taller balconies", "smaller balconies", "taller rails", "smaller rails"), height=179.5, turned=209)


def bent(x, z, a, b, bow, top, e=5, n=36):
    """a tower's plan that leans and comes back: its middle moved by `bow(y)` along z"""
    return lambda y: oval(a, b, n, e, x=x, z=z + bow(y))


if __name__ == "__main__":
    for n in sys.argv[1:] or SKY: SKY[n]()
