# FIVE TOWERS OF THE 20TH AND 21ST CENTURIES (2026-12-26), at their true size, each with its entrance hall, a lift that runs and at least one storey high up to walk and look out from:
#   flatiron-building        New York, Daniel Burnham, 1902
#   empire-state-building    New York, Shreve, Lamb & Harmon, 1931
#   transamerica-pyramid     San Francisco, William Pereira, 1972
#   the-gherkin              30 St Mary Axe, London, Foster + Partners, 2003
#   turning-torso            Malmoe, Santiago Calatrava, 2005
#     python3 code/tools/archgen/towers.py [name...]
# MEASURED (Wikipedia, each article): over each building's function. What the game does not walk is solid behind its windows, as in chrysler.py and burj_khalifa.py.
# Around each only its own forecourt: no neighbours.
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import r4, at
from monument import Site, box
from meshkit import Solid, Mesh
from ravenna import rails
from shapes import inset_points
from geom import area2
from tower import stack, notched_rect, fins_on, curtain_lights
from lettering import raised

FLAT = {"profile": "flat"}; SR, ST = 1.72, .14; G = .15
ccw = lambda p: p if area2(p) > 0 else p[::-1]                                       # (as a prism is wound)
cw = lambda p: p if area2(p) < 0 else p[::-1]                                        # (as an enclosure's faces run)
WHITE = {"color": "#e8e5dc", "accent": "#d5d1c6", "pat": "plaster"}


class Tower(Site):
    def __init__(self, key, name, lift=(0, 0)): super().__init__(key, name); self.A, self.lift, self.k = self.D.add, lift, 0; self.shafts = []
    @property
    def well(self): return {"radius": SR, "sides": 12, "at": list(self.lift)}
    def slab(self, nm, plan, y0, y1, well=True, about=None, **kw):
        """a solid storey (or a floor) over a plan, the lift's well through it"""
        p = {"points": [[r4(x), r4(z)] for x, z in ccw(plan)]}
        if well: p["well"] = self.well; kw.setdefault("railing", False)
        self.A(nm, {"type": "prism", "plan": p, "height": r4(y1 - y0), "at": [at(0, y0, 0)], **kw}, about=about)
    def room(self, nm, plan, y, h, faces, t=.3, about=None, **kw):
        self.A(nm, {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in cw(plan)]}, "thickness": t, "height": r4(h), "interior": True, "openings": [], "faces": faces, "at": [at(0, y, 0)], **kw}, about=about)
    def elevator(self, stops, speed):
        """one lift through every solid storey; stops [(y, the storey's height)]: its doors look north (-z)"""
        x, z = self.lift; door = {"5": [{"at": 0, "width": .8, "sill": 0, "springing": 2.15, "head": FLAT, "glass": False}]}; cut = []
        for i, (y, h) in enumerate(stops):
            cut.append((y, y + h, door))
            if i + 1 < len(stops): cut.append((y + h, stops[i + 1][0], {}))
        for i, (a, b, f) in enumerate(cut):
            n = "lift shaft" + (f" {i + 1}" if i else ""); self.shafts.append(n)
            self.A(n, {"type": "enclosure", "plan": {"sides": 12, "radius": SR}, "thickness": ST, "height": r4(b - a), "openings": [], "faces": f, "at": [at(x, a, z)]}, about="the lift's shaft, in a well through every solid floor" if not i else None)
        self.A("elevator", {"type": "marker", "role": "elevator", "at": [at(x, stops[0][0], z, math.pi / 2)], "data": {"ys": [r4(y) for y, _ in stops], "door": r4(SR * math.cos(math.pi / 12)), "wall": ST, "shaft": [-1.2, 1.2, -.8, .8], "speed": speed}}, about="the lift (elevators.js)")
    def items(self, nm, path, pts, about=None): self.A(nm, {"type": "item", "item": "items/" + path, "at": [[r4(c) for c in p] for p in pts]}, about=about)
    def write(self, about, rules, stone, **kw):
        """as Site's, but a part's name in a rule stands for its numbered fellows too ("parapet": "parapet 1", "parapet 2"...)"""
        for r in rules:
            if "parts" in r: r["parts"] = [n for p in r["parts"] for n in self.D.parts if n == p or n.startswith(p + " ") and n[len(p) + 1:].isdigit()] + [p for p in r["parts"] if p not in self.D.parts and (p.endswith(" glass") or p.endswith((" shafts", " capitals", " bases", " abaci")) and p.rsplit(" ", 1)[0] in self.D.parts)]
        super().write(about, rules, stone, **kw)
    def order(self, first, last=()):
        P = self.D.parts; self.D.build.sort(key=lambda n: min(p[1] for p in P[n]["at"]) if P[n].get("at") else 0); self.D.first(first)
        for n in last: self.D.build.remove(n); self.D.build.append(n)


def lengths(plan): return [(i, math.dist(plan[i], plan[(i + 1) % len(plan)])) for i in range(len(plan))]
def bays_on(plan, i, n, m0=0.0, m1=0.0):
    """n bays along edge i of a plan (m0, m1 kept clear at its ends): [(x, z, yaw with +z outward)], a bay's width"""
    a, b = plan[i], plan[(i + 1) % len(plan)]; L = math.dist(a, b); ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; s = 1 if area2(plan) > 0 else -1; nx, nz = uz * s, -ux * s; w = (L - m0 - m1) / n
    return [(a[0] + ux * (m0 + w * (k + .5)), a[1] + uz * (m0 + w * (k + .5)), math.atan2(nx, nz)) for k in range(n)], w


# ---- THE FLATIRON BUILDING --------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 22 storeys, 94 m; every storey 53 m on Fifth Avenue, 58 on Broadway, 27 on 22nd Street, the two avenues meeting at 25 degrees, the point 2 m wide; eighteen bays on each avenue,
# in pairs, eight on 22nd Street; a base of three storeys in limestone, glazed terracotta over it; three oriels on each avenue from the 7th to the 14th storey; the 16th's arched
# windows, an arcade two storeys high on the 18th and 19th, small square windows on the 20th under a cornice standing 1.7 m out; the "cowcatcher" shop at the point 7.6 m long and 4 high; entrances
# in the middle of both avenues between banded columns. THE FRAME: +z 22nd Street, -x Fifth Avenue, +x Broadway, the point to -z (north).
# ESTIMATED: the storeys (4.1 m), the bays' piers, the ornament's drawing. NOT BUILT: the terracotta's masks and wreaths one by one, the penthouse's rooms. SHOWN: the ground floor and the 15th, as an office of 1905.
def flatiron():
    T = Tower("flatiron-building", "Flatiron Building", (-3.6, 12.5)); A = T.A
    W, L = 26.6, 53.0; X0, Z1 = -12.5, 22.0; P = [(X0, Z1 - L), (X0 + .9, Z1 - L - .9), (X0 + 2.0, Z1 - L - .1), (X0 + W, Z1 - 1.2), (X0 + W - 1.2, Z1), (X0 + 1.2, Z1), (X0, Z1 - 1.2)]
    out = lambda d: [(r4(x), r4(z)) for x, z in min((ccw(inset_points(ccw(P), e)) for e in (d, -d)), key=lambda q: -abs(area2(q)))]
    C = cw(P); C = [(r4(x), r4(z)) for x, z in C]; E = sorted(lengths(C), key=lambda q: -q[1])[:3]; SIDES = [(i, 18 if l > 40 else 8) for i, l in E]
    H0, HS = 5.6, 4.08; lev = lambda n: G + (0 if n <= 1 else H0 + HS * (n - 2))
    A("sidewalk", box(36, 66, G, [at(X0 + W / 2, 0, Z1 - L / 2)], walked=True), about="the sidewalk round it")
    # the storeys: dark glass behind, the terracotta standing before it
    F = 15
    for i, (a, b) in enumerate(((2, 4), (4, F), (F + 1, 21))): T.slab(f"body {i + 1}", P, lev(a) if a != F + 1 else lev(F) + HS - .5, lev(b), about="what is not walked is solid behind its windows" if not i else None, **({"flatRoof": True} if b == 21 else {"walked": True} if b == F else {}))
    shop, doors = {}, {}
    for i, n in SIDES:
        l = dict(lengths(C))[i]; m = n // 2; w = l / m; ops = []
        for k in range(m):
            q = -l / 2 + w * (k + .5); d = n == 18 and k == 4 or n == 8 and k in (0, 3)
            ops.append({"at": r4(q), "width": r4(w - 1.9 if not d else 2.0), "sill": 0 if d else .7, "springing": 3.1 if d else 4.2, "head": FLAT, "glass": not d})
        shop[str(i)] = ops
    T.room("ground floor", P, G, H0, shop, t=.6, about="THE GROUND FLOOR: shops behind plate glass between banded limestone piers, a door in the middle of each avenue and at both ends of 22nd Street")
    wins = {}
    for i, n in SIDES:
        l = dict(lengths(C))[i]; w = l / n; wins[str(i)] = [{"at": r4(-l / 2 + w * (k + .5)), "width": r4(w - 1.25), "sill": .75, "springing": 3.05, "head": FLAT, "glass": True} for k in range(n)]
    T.room("office floor", P, lev(F), HS - .5, wins, t=.35, about="THE FIFTEENTH FLOOR as an office of 1905: every room outside, nobody far from a window")
    # the terracotta, a bay a mesh, placed all over
    PW, D = .62, .42
    def bay(w, h, sill, head, d=D, arch=False):
        M = Mesh(); B = lambda x0, x1, y0, y1, z0, z1: M.rings([[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)] for y in (y0, y1)])
        for s in (-1, 1): B(*sorted((s * w / 2, s * (w / 2 - PW + .12))), 0, h, -.05, d); B(*sorted((s * (w / 2 - .06), s * (w / 2 - PW + .28))), .3, h - .3, d - .02, d + .09)
        B(-w / 2, w / 2, 0, sill - .12, -.05, d - .12); B(-w / 2 + PW - .2, w / 2 - PW + .2, sill - .12, sill, -.05, d + .06); B(-w / 2 + PW, w / 2 - PW, .16, sill - .28, d - .14, d - .05); B(-w / 2, w / 2, head, h, -.05, d - .1)
        x = w / 2 - PW + .12
        for s in (-1, 1): B(*sorted((s * x, s * (x - .09))), sill, head, .02, .16)
        B(-x, x, (sill + head) / 2 - .05, (sill + head) / 2 + .05, .02, .2); B(-x, x, head - .08, head, .02, .16)
        if arch:
            r = x; n = 8; pts = [(-r, head)] + [(-r * math.cos(math.pi * j / n), head - r + r * math.sin(math.pi * j / n)) for j in range(n + 1)] + [(r, head)]
            for j in range(1, n + 1): a, b = pts[j], pts[j + 1]; M.rings([[(a[0], a[1], z), (b[0], b[1], z), (b[0], head + .02, z), (a[0], head + .02, z)] for z in (.0, d - .1)])
        return M
    def spread(nm, rows, h, sill, head, group=1, about=None, **kw):
        by = {}
        for i, n in SIDES:
            pts, w = bays_on(C, i, n // group); by.setdefault(r4(w), []).extend(at(x, lev(y), z, a) for y in rows for x, z, a in pts)
        for k, (w, p) in enumerate(sorted(by.items())): A(nm + (f" {k + 1}" if k else ""), bay(w, h, sill, head, **kw).part(at=p), about=about if not k else None)
    spread("base bays", (2, 3), HS, .7, 3.35, 2, d=.5, about="the second and third storeys, two bays to a window, in limestone")
    spread("bays", [n for n in range(4, 21) if n not in (16, 18, 19)], HS, .75, 3.05, about="THE TERRACOTTA: a pier, a sill, a panel and a sash window eighteen times along each avenue")
    spread("arched bays", (16,), HS, .75, 3.6, arch=True, about="the sixteenth storey's arched windows"); spread("crown arcade", (18,), 2 * HS, .7, 7.6, 2, d=.62, arch=True, about="the arcade two storeys high, under the cornice")
    # corners and the round point
    ys = [(G + H0, lev(4), .75), (lev(4), lev(21), .66)]
    for j, (a, b, r) in enumerate(ys): A(f"corner shafts {j + 1}", {"type": "column", "radius": r4(1.05 + (r - .6)), "height": r4(b - a), "sides": 14, "at": [at(x, a, z) for x, z in ((X0 + W - .95, Z1 - .95), (X0 + .95, Z1 - .95), (X0 + .95, Z1 - L + .2))]}, about="the rounded corners; at the point the whole tower is two metres wide" if not j else None)
    A("corner foot", {"type": "column", "radius": 1.25, "height": H0, "sides": 14, "at": [at(x, G, z) for x, z in ((X0 + W - .95, Z1 - .95), (X0 + .95, Z1 - .95))]})
    # the banded piers of the ground floor
    M = Mesh()
    for k in range(9): M.rings([[(-.82 - o, y, -.05), (.82 + o, y, -.05), (.82 + o, y, .5 + o), (-.82 - o, y, .5 + o)] for y, o in ((k * .5 + .02, 0), (k * .5 + .06, .05), (k * .5 + .4, .05), (k * .5 + .46, 0))])
    pts = []
    for i, n in SIDES:
        a, b = C[i], C[(i + 1) % len(C)]; q, w = bays_on(C, i, n // 2); L_ = math.dist(a, b); u = ((b[0] - a[0]) / L_, (b[1] - a[1]) / L_)
        pts += [at(x + u[0] * w / 2, G, z + u[1] * w / 2, y) for x, z, y in q[:-1]]
    A("banded piers", M.part(at=pts), about="the ground floor's piers, bands of smooth and of worm-eaten limestone by turns")
    # cornices: a slab of the plan let out, blocks under it
    for j, (y, h, o) in enumerate(((G + H0 - .75, .75, .75), (lev(4) - .3, .5, .85), (lev(5) - .3, .45, .75), (lev(7) - .2, .3, .6), (lev(16) - .2, .3, .6), (lev(17) - .25, .5, .8), (lev(18) - .25, .5, .8), (lev(20) - .3, .45, .9))):
        q = out(o); T.slab(f"string course {j + 1}", q, y, y + h, flatRoof=True) if y > lev(F) + 3 or y < lev(F) - .5 else None
    yc = lev(21) - .4
    T.slab("cornice bed", out(.8), yc, yc + .5, well=False); T.slab("cornice", out(1.75), yc + .95, yc + 1.5, well=False, about="THE GREAT CORNICE, standing 1.7 m out", flatRoof=True); T.slab("cornice core", out(.6), yc + .5, yc + .95, well=False)
    q = out(.55); A("cornice brackets", box(.34, 1.05, .45, [at(x + nx * .5, yc + .5, z + nz * .5, math.atan2(nx, nz)) for x, z, y, nx, nz in fins_on(q, 1.05)]), about="its brackets")
    q = out(1.25); A("roof balustrade", box(.16, .16, .75, [at(x, yc + 1.5, z) for x, z, y, nx, nz in fins_on(q, .5)])); A("roof rail", rails([[a[0], yc + 2.32, a[1], b[0], yc + 2.32, b[1]] for a, b in zip(q, q[1:] + q[:1])], .13))
    A("penthouse", box(9, 14, 4.2, [at(-3.5, yc + 1.5, 11.0)]), about="the penthouse of 1905"); A("penthouse roof", box(9.8, 14.8, .4, [at(-3.5, yc + 5.7, 11.0)]))
    # the oriels, three to an avenue, the 7th to the 14th storey
    M = Mesh(); tr = lambda w, d, y: [(-w / 2, y, -.05), (w / 2, y, -.05), (w / 2 - .75, y, d), (-w / 2 + .75, y, d)]
    H = lev(15) - lev(7); w = 5.6; dd = 1.15
    for y0, y1, e in [(0, .75, 0)] + [(n * HS - (.95 if n < 8 else .6), n * HS + (.7 if n < 8 else .2), 0) for n in range(1, 9)]: M.rings([tr(w + e, dd, y0), tr(w + e, dd, y1)])
    M.rings([tr(1.2, .12, -1.3), tr(w * .7, dd * .55, -.5), tr(w + .1, dd + .05, 0)]); M.rings([tr(w + .5, dd + .25, H + .15), tr(w + .5, dd + .25, H + .4), tr(1.4, .1, H + .9)])
    for x in (-w / 2 + .75, -.72, .72, w / 2 - .75): M.rings([[(x - .16, y, dd - .5), (x + .16, y, dd - .5), (x + .16, y, dd + .04), (x - .16, y, dd + .04)] for y in (.4, H)])
    M2 = Mesh(); M2.rings([tr(w - .24, dd - .14, .3), tr(w - .24, dd - .14, H + .1)]); op = []
    for i, n in SIDES:
        if n == 18: q, _ = bays_on(C, i, 18); op += [at((q[k][0] + q[k + 1][0]) / 2, lev(7), (q[k][1] + q[k + 1][1]) / 2, q[k][2]) for k in (3, 8, 13)]
    A("oriels", M.part(at=op, cantilever=3), about="THE ORIELS, three to an avenue from the seventh to the fourteenth storey, a ripple in the long flat walls"); A("oriel glass", M2.part(at=op, cantilever=3))
    # the entrances: banded columns and an entablature
    ent = []
    for i, n in SIDES:
        if n == 18: q, _ = bays_on(C, i, 9); ent.append(q[4])
    cp = [at(x + s * 1.75 * math.cos(y) + .62 * math.sin(y), G, z - s * 1.75 * math.sin(y) + .62 * math.cos(y), y) for x, z, y in ent for s in (-1, 1)]
    A("door columns", {"type": "column", "radius": .42, "height": 4.5, "sides": 14, "at": cp}, about="the avenues' doors between banded columns"); [A(f"door column bands {k + 1}", {"type": "column", "radius": .5, "height": .4, "sides": 14, "at": [[p[0], r4(G + .5 + k * 1.05), p[2], 0] for p in cp]}) for k in range(4)]
    A("door entablatures", box(4.7, 1.0, .85, [at(x + .62 * math.sin(y), G + 4.5, z + .62 * math.cos(y), y) for x, z, y in ent]))
    # the cowcatcher
    nx = X0 + 1.0; zc = Z1 - L - .9
    cc = [(nx - 1.4, zc + 2.0), (nx - 1.4, zc - 3.6), (nx - .5, zc - 5.0), (nx + .5, zc - 5.0), (nx + 1.5, zc - 3.6), (nx + 2.0, zc + 1.4)]
    A("cowcatcher", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in ccw(cc)]}, "height": 3.6, "at": [at(0, G, 0)]}, about="the COWCATCHER, the little glass shop at the point that Black wanted and Burnham did not")
    A("cowcatcher roof", {"type": "prism", "plan": {"points": [[r4(x + (x - nx) * .12), r4(z + (-.2 if z < zc - 4 else 0))] for x, z in ccw(cc)]}, "height": .4, "at": [at(0, G + 3.6, 0)]})
    # inside
    lx, lz = T.lift; Hn = HS - .5
    T.elevator([(G, H0), (lev(F), Hn)], 2.5)
    A("lift cage", box(.12, 5.0, 2.6, [at(lx + s * 2.6, G, lz + .6) for s in (-1, 1)]), about="the lift hall's marble screens")
    A("shop counters", box(.8, 5.2, 1.0, [at(7.4, G, 9.0), at(-8.6, G, -6.0)]))
    e = lev(F)
    T.items("desks", "furniture/bureau", [(-8.9, e, 1.5, 90), (-8.9, e, -5.5, 90), (6.8, e, 12.5, -90), (3.4, e, 4.0, -90), (-8.9, e, 14.5, 90)]); T.items("tables", "furniture/refectory-table", [(1.5, e, 17.0, 0), (-6.5, e, -13.0, 90)])
    T.items("office chairs", "furniture/windsor-chair", [(-7.6, e, 1.5, -90), (-7.6, e, -5.5, -90), (5.4, e, 12.5, 90), (2.0, e, 4.0, 90), (-7.6, e, 14.5, -90), (.6, e, 18.3, 180), (2.4, e, 18.3, 180), (.6, e, 15.7, 0), (2.4, e, 15.7, 0)]); T.items("bookcases", "furniture/bookcase", [(-3.6, e, 20.9, 180), (-6.4, e, 20.9, 180)]); T.items("clock", "furniture/longcase-clock", [(5.2, e, 20.9, 180)])
    T.order(["sidewalk", "ground floor"], ["roof rail"])
    lime = {"pattern": "stone/ashlar", "palette": ["#d9cfba", "#c9bfa8", "#e4dbc8", "#a99f89"]}; terra = {"color": "#d8c7a4", "accent": "#c2b08c", "pat": "plaster"}; dark = {"pattern": "materials/office windows", "palette": ["#39434a", "#2a333a", "#2f3a41", "#20282e"]}
    T.write("THE FLATIRON BUILDING, New York (Daniel Burnham, 1902): a steel frame in glazed terracotta on the sliver of land where Broadway cuts Fifth Avenue. +z 22nd Street, -x Fifth Avenue, the point north (-z). MEASURED (Wikipedia): 22 storeys, 94 m, 53 by 58 by 27 m, the point 2 m wide, 18 bays to an avenue and 8 on 22nd Street, "
            "oriels from the 7th to the 14th storey, the cornice 1.7 m out. ESTIMATED: the storeys (4.08 m), the ornament. The ground floor and the 15th are walked, a lift between them.",
            [{"parts": ["office floor glass", "ground floor glass"], "color": "#8fa3ab", "accent": "#7d929b", "pat": "plaster", "opacity": .3}, {"parts": ["body 1", "body 2", "body 3"], "surface": "floor", "side": "in", "pattern": "timber/wood", "palette": "oak"}, {"parts": ["body 1", "body 2", "body 3"], "surface": "ceiling", **WHITE},
             {"parts": ["ground floor", "office floor"], "side": "in", "surface": "wall", **WHITE}, {"parts": ["body 1", "body 2", "body 3", "oriel glass"], **{"color": "#333d44", "accent": "#28323a", "pat": "plaster"}}, {"parts": ["cowcatcher"], "pattern": "materials/curtain wall", "palette": ["#3b464c", "#2d373d", "#6f7a70", "#5d6a5c"]}, {"parts": ["cowcatcher roof"], "pattern": "materials/metal", "palette": "bronze"},
             {"parts": ["ground floor", "banded piers", "base bays", "corner shafts 1", "corner foot", "door columns", "door column bands", "door entablatures", "string course 1", "string course 2"], **lime}, {"parts": ["sidewalk"], "pattern": "floors/flagstones", "palette": "limestone"}, {"parts": ["lift cage"], "pattern": "stone/marble", "palette": ["#e9e4da", "#d8d1c4", "#f3efe7", "#b9b0a2"]},
             {"parts": ["shop counters"], "pattern": "timber/wood", "palette": "walnut"}, {"parts": ["lift shaft"], "pattern": "materials/metal", "palette": "bronze"}, terra],
            terra, era="1902", region="United States", facts={"height": {"value": 94, "src": "Wikipedia"}, "storeys": {"value": 22, "src": "Wikipedia"}, "length": {"value": 53, "src": "Wikipedia"}})


# ---- THE EMPIRE STATE BUILDING ----------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 102 storeys, the 86th floor's deck, the roof 381 m, 443.2 with the antenna, the pinnacle 61.9 m; a base of five storeys, an 18 m setback over it toward Fifth Avenue, more at the 21st, 25th, 30th, 72nd, 81st and
# 85th storeys; limestone, nickel-chrome mullions, aluminium spandrels; the Fifth Avenue door under a tall window and the gold name, piers with eagles; the lobby in two tiers of marble, a corridor west to the
# relief of the building with rays behind it, corridors to 33rd and 34th Street. The lot 424 by 187 ft (129 by 57 m). THE FRAME: +x Fifth Avenue (east), -z 34th Street.
# ESTIMATED: the tiers' plans, the storeys (3.76 m), the lobby (three storeys, 10 m), the mooring mast's drawing. SHOWN: the lobby, the 86th floor with its open terrace, the 102nd.
def empire():
    T = Tower("empire-state-building", "Empire State Building"); A = T.A; HX, HZ = 64.7, 28.6; HG = 10.0; HB = 21.0
    lev = lambda n: r4(G + (HB + (320 - HB) * (n - 6) / 80 if n >= 6 else HG + (HB - HG) * (n - 3) / 3))
    A("sidewalk", box(2 * HX + 12, 2 * HZ + 12, G, [at(0, 0, 0)], walked=True))
    S = Solid(); S.add(-HX, HX, -HZ, HZ, G, G + HG); S.cut(16, HX + 1, -5, 5, G - 1, G + 9.4)                  # the lobby
    S.cut(-16, 16.1, -7.5, -1.6, G - 1, G + 5.2); S.cut(-16, -12, -7.5, 7.5, G - 1, G + 5.2); S.cut(-16, 16.1, 4.0, 7.5, G - 1, G + 5.2); S.cut(-SR, SR, -SR, SR, G - 1, G + HG + 1); S.cut(12, 16.1, -7.5, 7.5, G - 1, G + 5.2)
    S.add(12.0, 16.0, -3.4, 3.4, G, G + 9.4); S.cut(12, 16.1, -5, -3.4, G - 1, G + 5.2)
    for s in (-1, 1):
        S.cut(-15, -12, *sorted((s * 7, s * (HZ + 1))), G - 1, G + 5.2)
    A("ground storeys", S.part(flatRoof=True), about="THE BASE. Cut into it the LOBBY from Fifth Avenue, the corridor round the lift banks, ways out to 33rd and 34th Street")
    A("lobby floor", box(2 * HX - .2, 2 * HZ - .2, .04, [at(0, G, 0)], walked=True), about="terrazzo in zigzags, leading west")
    tiers = [(HG, HB, None, notched_rect(HX, HZ)), (HB, lev(21) - G, None, notched_rect(46.5, 24.5, 1.6)), (lev(21) - G, lev(25) - G, None, notched_rect(40.5, 23.0, 1.6)), (lev(25) - G, lev(30) - G, None, notched_rect(35.0, 21.8, 1.8)), (lev(30) - G, lev(72) - G, None, notched_rect(28.5, 20.5, 2.6)), (lev(72) - G, lev(81) - G, None, notched_rect(26.0, 18.8, 2.4)), (lev(81) - G, lev(86) - G, None, notched_rect(23.4, 17.0, 2.2))]
    r = stack(A, "tower", tiers, y0=G, well=T.well, about="THE TOWER, set back over the 5th, 20th, 24th, 29th, 71st and 80th storeys")["solid"]
    for n in r[:-1]: T.D.parts[n]["flatRoof"] = True
    T.D.parts[r[-1]].pop("flatRoof"); T.D.parts[r[-1]]["walked"] = True
    # the piers of limestone, the full height of each tier, a pair of steel mullions between
    for k, (a, b, _, pl) in enumerate(tiers):
        f = [q for q in fins_on(pl, 5.4 if k else 5.6)]; m = [q for q in fins_on(pl, 1.8)]
        A(f"limestone piers {k + 1}", box(1.35, .7, r4(b - (a if k else 0) + (.9 if k else .5)), [at(x + nx * .2, G + (a if k else 0), z + nz * .2, math.atan2(nx, nz)) for x, z, y, nx, nz in f if k or not (x > HX - 1 and abs(z) < 7.6 or abs(z) > HZ - 1 and abs(x + 13.5) < 2.6)]), about="limestone piers running up each tier without a break" if not k else None)
        if k: A(f"steel mullions {k + 1}", box(.16, .5, r4(b - a), [at(x + nx * .1, G + a, z + nz * .1, math.atan2(nx, nz)) for x, z, y, nx, nz in m]), about="nickel-chrome mullions, that shine in the sun" if k == 1 else None)
        q = [(r4(x), r4(z)) for x, z in min((inset_points(ccw(pl), e) for e in (.28, -.28)), key=lambda q: -abs(area2(q)))]
        if k < 6: T.slab(f"parapet {k + 1}", q, G + b - .9, G + b, flatRoof=True)
    # Fifth Avenue's portal
    A("portal glass", box(.2, 7.6, 11.0, [at(HX + .05, G + 5.0, 0)]), about="the tall window over the door, its bars in zigzags"); br = []
    for z in (-3.8, -1.9, 0, 1.9, 3.8): br.append([HX + .22, G + 5, z, HX + .22, G + 16, z])
    for j in range(6): br += [[HX + .22, G + 5.6 + 1.8 * j, z, HX + .22, G + 6.5 + 1.8 * j, z + .95] for z in (-3.8, -1.9, 0, 1.9)] + [[HX + .22, G + 6.5 + 1.8 * j, z + .95, HX + .22, G + 5.6 + 1.8 * j, z + 1.9] for z in (-3.8, -1.9, 0, 1.9)]
    A("portal bars", rails(br, .07)); A("portal piers", box(1.9, 2.0, 20.0, [at(HX + .5, G, s * 5.9) for s in (-1, 1)]), about="the piers either side, eagles on them")
    A("portal head", box(1.2, 9.9, 4.4, [at(HX + .1, G + 16, 0)])); nm = raised("EMPIRE STATE", h=1.15, z=0, y=0, width=8.6)
    nm["at"] = [at(HX + .72, G + 17.6, 0, math.pi / 2)]; A("name", nm, about="the name in gold letters")
    M = Mesh()
    for s in (-1, 1): M.rings([[(s * .15, 0, -.2), (s * .75, .5, -.1), (s * .95, 2.0, 0), (s * .55, 2.5, .05), (s * .15, 1.6, .1)], [(s * .15, 0, .3), (s * .75, .5, .15), (s * .95, 2.0, .1), (s * .55, 2.5, .12), (s * .15, 1.6, .35)]])
    M.lathe([(.38, 0), (.5, .7), (.42, 1.5), (.24, 1.9), (.28, 2.2), (.12, 2.5)], 10); M.rings([[(-.06, 2.2, .2), (.06, 2.2, .2), (.06, 2.32, .2), (-.06, 2.32, .2)], [(-.02, 2.08, .52), (.02, 2.08, .52), (.02, 2.12, .52), (-.02, 2.12, .52)]]); A("eagles", M.part(at=[at(HX + .5, G + 20, s * 5.9, math.pi / 2) for s in (-1, 1)]), about="the eagles")
    A("revolving doors", rails([[HX - 1.4 + 1.1 * math.cos(q), G + .05, z + 1.1 * math.sin(q), HX - 1.4 + 1.1 * math.cos(q), G + 2.7, z + 1.1 * math.sin(q)] for z in (-3.2, 3.2) for q in (.4, 1.97, 3.54, 5.11)] + [[HX - 1.4 - 1.1 * math.cos(q), y, z - 1.1 * math.sin(q), HX - 1.4 + 1.1 * math.cos(q), y, z + 1.1 * math.sin(q)] for z in (-3.2, 3.2) for q in (.4, 1.97) for y in (G + .1, G + 1.1, G + 2.7)], .045), about="a revolving door either side, the double door between")
    A("door lintel", box(.5, 10, .5, [at(HX - .4, G + 4.4, 0)])); A("side canopies", box(6.0, 3.2, .35, [at(-13.5, G + 4.0, s * (HZ + 1.4)) for s in (-1, 1)], cantilever=3.4), about="the streets' canopies of stainless steel")
    # the relief at the lobby's west end: the building and the sun's rays, in aluminium
    X = 16.0; out = [(2.6, 0), (2.6, .7), (1.75, .7), (1.75, 1.7), (1.4, 1.7), (1.4, 2.0), (1.0, 2.0), (1.0, 5.2), (.85, 5.2), (.85, 5.8), (.5, 5.8), (.5, 6.2), (.22, 6.2), (.22, 7.1), (.05, 7.4), (.03, 7.9)]
    A("relief", {"type": "screen", "outline": [[-u, v] for u, v in out][::1] + [[u, v] for u, v in out[::-1]], "t": .12, "at": [at(X + .1, G + .9, 0, math.pi / 2)]}, about="THE RELIEF at the lobby's end: the building itself in aluminium, rays going out from its mast")
    A("relief rays", rails([[X + .04, G + 7.6 + 1.0 * math.sin(q), 1.0 * math.cos(q), X + .04, G + 7.6 + rr * math.sin(q), rr * math.cos(q)] for i in range(24) for q in [2 * math.pi * i / 24] for rr in [min(3.1 / max(.01, abs(math.cos(q))), 1.65 / max(.01, math.sin(q)) if math.sin(q) > 0 else 6.0 / max(.01, -math.sin(q)))]], .04)); A("relief ground", box(.05, 6.7, 9.0, [at(X + .0, G + .3, 0)]))
    A("lobby wainscot", box(HX - 17.5, .12, 2.6, [at((HX + 16.2) / 2 - .5, G, s * 4.95) for s in (-1, 1)]), about="dark marble below, pale above"); A("lobby bands", box(HX - 17.5, .16, .3, [at((HX + 16.2) / 2 - .5, y, s * 4.94) for s in (-1, 1) for y in (G + 2.6, G + 7.6)]))
    A("lobby columns", {"type": "column", "radius": .34, "height": 7.6, "sides": 14, "at": [at(x, G, s * 4.85) for x in (22, 30, 38, 46, 54) for s in (-1, 1)]}, about="tubes of dark rounded marble")
    A("ceiling mural", box(HX - 17.5, 9.6, .05, [at((HX + 16.2) / 2 - .5, G + 9.36, 0)]), about="the ceiling: a sky of gears and stars in gold leaf"); R = []
    for i, x in enumerate(range(22, 62, 8)):
        for rr, n in ((3.2, 24), (2.0, 16)): R += [[x + rr * math.cos(2 * math.pi * j / n), G + 9.34, rr * math.sin(2 * math.pi * j / n), x + rr * math.cos(2 * math.pi * (j + 1) / n), G + 9.34, rr * math.sin(2 * math.pi * (j + 1) / n)] for j in range(n)]
        R += [[x + 2 * math.cos(q), G + 9.34, 2 * math.sin(q), x + 3.7 * math.cos(q), G + 9.34, 3.7 * math.sin(q)] for j in range(12) for q in [math.pi * j / 6]]
    A("ceiling gold", rails(R, .05)); A("chandeliers", {"type": "column", "radius": 1.1, "height": .7, "sides": 16, "taper": 1.3, "at": [at(x, G + 7.2, 0) for x in (26, 42, 54)]}); A("chandelier rods", box(.08, .08, 1.5, [at(x, G + 7.85, 0) for x in (26, 42, 54)])); A("reception desk", box(1.0, 4.0, 1.1, [at(19.6, G, 0)]))
    # the 86th floor
    Y = lev(86); PX, PZ = 23.4, 17.0; HH = 5.2; hx, hz = 15.5, 10.5
    hall = [(-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)]; C = cw(hall); fc = {}
    for i, l in lengths(C):
        fc[str(i)] = [{**o, "glass": abs(o["at"]) > 1.0, **({"sill": 0, "springing": 2.6} if abs(o["at"]) < 1.0 else {})} for o in curtain_lights(l, .6, 3.6, bay=2.3, pier=.7)]
    T.room("deck 86", hall, Y, HH, fc, about="THE 86TH FLOOR, 320 m up: the observatory, a glazed hall and the open terrace round it"); wp = [[x, z] for x, z in (tiers[-1][3])]
    b = []; q = inset_points(ccw(wp), .25); q2 = inset_points(ccw(wp), -.25); q = q if abs(area2(q)) < abs(area2(q2)) else q2
    for a_, b_ in zip(q, q[1:] + q[:1]): b.append(at((a_[0] + b_[0]) / 2, Y, (a_[1] + b_[1]) / 2, math.atan2(-(b_[1] - a_[1]), b_[0] - a_[0]))); L_ = math.dist(a_, b_); T.k += 1; A(f"terrace parapet {T.k}", box(L_ + .3, .35, 1.25, [b[-1]]), about="the terrace's parapet and its curved steel fence" if T.k == 1 else None)
    fb = []
    for x, z, y, nx, nz in fins_on(q, .55): fb.append([x, Y + 1.2, z, x, Y + 2.7, z]); fb.append([x, Y + 2.7, z, x - nx * .5, Y + 3.3, z - nz * .5])
    A("terrace fence", rails(fb, .02)); A("fence rails", rails([[a_[0], Y + h, a_[1], b_[0], Y + h, b_[1]] for h in (1.9, 2.7) for a_, b_ in zip(q, q[1:] + q[:1])], .03))
    A("telescopes", {"type": "column", "radius": .13, "height": 1.35, "sides": 10, "at": [at(x, Y, s * (PZ - 1.4)) for x in (-12, -4, 4, 12) for s in (-1, 1)] + [at(s * (PX - 1.4), Y, z) for z in (-6, 6) for s in (-1, 1)]}, about="coin telescopes"); A("telescope heads", box(.3, .55, .3, [at(x, Y + 1.35, s * (PZ - 1.4)) for x in (-12, -4, 4, 12) for s in (-1, 1)] + [at(s * (PX - 1.4), Y + 1.35, z, math.pi / 2) for z in (-6, 6) for s in (-1, 1)]))
    y = Y + HH
    for k, (a_, c, h) in enumerate(((hx + .3, hz + .3, .8), (12.6, 8.6, 5.0), (9.8, 7.4, 4.5))): T.slab(f"mast foot {k + 1}", notched_rect(a_, c, 1.0 if k else 0), y, y + h, flatRoof=True, about="THE MOORING MAST, meant for airships, that only ever took one, for three minutes" if not k else None); y = r4(y + h)
    Y2 = r4(G + 373); T.slab("mast", [(5.3 * math.cos(2 * math.pi * i / 24), 5.3 * math.sin(2 * math.pi * i / 24)) for i in range(24)], y, Y2, walked=True)
    M = Mesh()
    for y0, y1, r0, r1, w in ((y, Y2 - 16, 8.2, 7.3, 1.7), (Y2 - 16, Y2 - 6, 7.0, 6.5, 1.4), (Y2 - 6, Y2 - 1, 6.3, 5.6, 1.1)): M.rings([[(-w, yy, 4.6), (w, yy, 4.6), (w * .7, yy, rr), (-w * .7, yy, rr)] for yy, rr in ((y0, r0), (y1, r1))])
    A("mast wings", M.part(at=[at(0, 0, 0, math.pi / 4 + k * math.pi / 2) for k in range(4)]), about="four winged buttresses of cast aluminium"); A("mast lights", box(.35, .3, r4(Y2 - y - 3), [at(5.35 * math.sin(q), y, 5.35 * math.cos(q), q) for k in range(4) for j in (-2, -1, 0, 1, 2) for q in [k * math.pi / 2 + j * .17]]))
    A("mast collar", {"type": "prism", "plan": {"sides": 24, "radius": 6.1, "well": T.well}, "height": .5, "railing": False, "at": [at(0, Y2 - .5, 0)]})
    A("deck 102", {"type": "enclosure", "plan": {"sides": 24, "radius": 5.2}, "thickness": .2, "height": 3.4, "interior": True, "openings": [{"at": 0, "width": 1.08, "sill": .25, "springing": 2.8, "head": FLAT, "glass": True}], "at": [at(0, Y2, 0)]}, about="THE 102ND FLOOR, a round room of glass 373 m over the street")
    A("dome", {"type": "column", "radius": 5.4, "height": 2.4, "sides": 24, "taper": .72, "at": [at(0, Y2 + 3.4, 0)]}); A("dome head", {"type": "column", "radius": 3.6, "height": 2.4, "sides": 24, "taper": .45, "at": [at(0, Y2 + 5.8, 0)]}, about="the roof, 381 m")
    yy = Y2 + 8.2
    for k, (r_, h) in enumerate(((1.5, 14.0), (1.0, 16.0), (.6, 14.0), (.25, 17.9))): A(f"antenna {k + 1}", {"type": "column", "radius": r_, "height": h, "sides": 10, "taper": .8, "at": [at(0, yy, 0)]}, about="the antenna, to 443.2 m" if not k else None); A(f"antenna ring {k + 1}", {"type": "column", "radius": r4(r_ + .45), "height": .3, "sides": 12, "at": [at(0, yy + h * f, 0) for f in ((.0, .33, .66) if k < 3 else (.0,))]}); yy = r4(yy + h)
    T.elevator([(G, 5.2), (Y, HH), (Y2, 3.4)], 7)
    T.order(["sidewalk", "ground storeys", "lobby floor"], ["portal bars", "terrace fence", "fence rails", "mast wings"]); lime = ["#d8d0bf", "#2c3339", "#8d9499", "#b9b1a0"]
    steel = {"pattern": "materials/metal", "palette": "chrysler-steel", "moss": False}; stone = {"pattern": "stone/ashlar", "palette": ["#d8d0bf", "#cbc3b1", "#e2dbcc", "#ada593"], "moss": False}; gold = {"pattern": "materials/metal", "palette": "gold"}
    T.write("THE EMPIRE STATE BUILDING, New York (Shreve, Lamb & Harmon, 1930-31), built in 410 days, for forty years the tallest in the world. +x Fifth Avenue. MEASURED (Wikipedia): 102 storeys, the roof at 381 m, 443.2 with its antenna, a base of five storeys, setbacks at the 21st, 25th, 30th, 72nd, 81st and 85th; the lobby's marble, its relief and ceiling. "
            "ESTIMATED: the tiers' plans, the storeys (3.74 m), the mast's drawing. The lobby, the 86th floor with its terrace and the 102nd are walked, a lift between them.",
            [{"parts": ["deck 86 glass", "deck 102 glass"], "color": "#9fb4bd", "accent": "#8aa1ab", "pat": "plaster", "opacity": .25}, {"parts": ["relief", "relief rays", "chandeliers", "revolving doors", "side canopies"], **steel}, {"parts": ["name", "ceiling gold", "lobby bands", "portal bars"], **gold}, {"parts": ["ceiling mural"], "color": "#3d5a63", "accent": "#b08d3e", "pat": "plaster"},
             {"parts": ["lobby wainscot", "lobby columns", "reception desk"], "pattern": "stone/marble", "palette": ["#4a2a26", "#38201d", "#6b433b", "#8a6a5e"]}, {"parts": ["relief ground"], "pattern": "stone/marble", "palette": ["#8f8272", "#7a6e60", "#a69a89", "#5f5548"]}, {"parts": ["lobby floor"], "pattern": "floors/checker", "palette": ["#b9a58a", "#7c4a3d", "#a08d73", "#5d3a31"]},
             {"parts": ["ground storeys"], "within": [-17, -8, 64.5, 8], "above": .2, "below": 9.8, "pattern": "stone/marble", "palette": ["#c9b8a4", "#b8a691", "#d8c9b7", "#957f69"]}, {"parts": ["ground storeys"], "within": [-15.2, -28.4, -11.8, 28.4], "above": .2, "below": 9.8, "pattern": "stone/marble", "palette": ["#c9b8a4", "#b8a691", "#d8c9b7", "#957f69"]},
             {"parts": ["ground storeys"], "side": "out", "pattern": "materials/office windows", "palette": lime, "moss": False}, {"parts": ["portal glass"], "color": "#2b343a", "accent": "#3a464d", "pat": "plaster"}, {"parts": ["deck 86", "deck 102", *r, "mast"], "side": "in", "surface": "wall", "pattern": "stone/marble", "palette": ["#c9b8a4", "#b8a691", "#d8c9b7", "#957f69"]},
             {"parts": [r[-1], "mast", "deck 86", "deck 102"], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#9a968d", "#8a867d", "#aaa69d", "#6f6b63"]}, {"parts": r, "surface": "floor", "pattern": "stone/pebbles", "palette": "gravel"}, {"parts": r, "side": "out", "pattern": "materials/office windows", "palette": lime, "moss": False},
             {"parts": ["steel mullions", "mast wings", "dome", "dome head", "antenna", "mast collar", "terrace fence", "fence rails", "telescopes", "telescope heads", "chandelier rods", "lift shaft"], **steel}, {"parts": ["mast lights"], "color": "#dfe6e6", "accent": "#c5d0d2", "pat": "plaster"}, {"parts": ["mast"], **steel}, {"parts": ["sidewalk"], "pattern": "floors/flagstones", "palette": "limestone"}, stone],
            {"color": "#d8d0bf", "accent": "#b9b1a0", "pat": "ashlar"}, era="1931", region="United States", facts={"height": {"value": 443.2, "src": "Wikipedia"}, "roof": {"value": 381, "src": "Wikipedia"}, "storeys": {"value": 102, "src": "Wikipedia"}})


# ---- THE TRANSAMERICA PYRAMID -----------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 260 m, the top 65 m the spire clad in aluminium; 48 floors; 3,678 windows; panels faced with crushed white quartz; two wings, the lifts' on the east, the stair's and smoke tower's on the west; a base of four storeys; the meeting room with a view all round on
# the 48th floor. ESTIMATED: the plan (46.6 m square at the ground, 44 at the 5th floor, 14 at the 48th), the base's struts, storeys of 3.93 m. NOT BUILT: Redwood Park's trees. THE FRAME: +x east.
def transamerica():
    T = Tower("transamerica-pyramid", "Transamerica Pyramid"); A = T.A; hw = lambda y: 23.6 * (1 - y / 263.0); Y5, Y48 = 19.0, 191.0; HF = (Y48 - Y5) / 43; lev = lambda n: r4(Y5 + HF * (n - 5))
    A("plaza", box(66, 66, G, [at(0, 0, 0)], walked=True), about="its own plaza")
    sq = lambda h: [(-h, -h), (h, -h), (h, h), (-h, h)]
    h = hw(Y48) - .32
    M = Mesh(); M.rings([[(x, y, z) for x, z in sq(hw(y) - .3)] for y in (Y5 + .6, Y48 - .1)], caps=False); A("glass body", M.part(), about="the 3,678 windows, dark behind the panels")
    M = Mesh()
    for n in range(5, 48):
        y = lev(n); a, b = y - .15, y + 1.75
        M.rings([[(x, a, z) for x, z in sq(hw(a) - .5)], [(x, a, z) for x, z in sq(hw(a) + .02)], [(x, b, z) for x, z in sq(hw(b) + .02)], [(x, b, z) for x, z in sq(hw(b) - .5)]], caps=False)
    A("quartz panels", M.part(), about="THE PANELS of white crushed quartz, a band to each floor")
    post = []
    for n in range(5, 47):
        y = lev(n) + 1.7; q = hw(y + 1.1) - .1; k = max(4, round(2 * q / 1.95))
        for i in range(k + 1):
            u = -q + 2 * q * i / k
            post += [at(u, y, -q), at(u, y, q)] + ([at(-q, y, u, math.pi / 2), at(q, y, u, math.pi / 2)] if 0 < i < k else [])
    A("window piers", box(.55, .5, r4(HF - 1.75), post), about="the piers between the windows, that can turn right over to be washed from inside")
    # the wings
    yw, xt = lev(29), hw(lev(29)) + .1; yt = 209.0
    M = Mesh(); xi = lambda y: hw(y) - .8
    M.rings([[(xi(y), y, -w), (x, y, -w), (x, y, w), (xi(y), y, w)] for y, x, w in ((yw - 9, hw(yw - 9) - .1, 3.6), (yw, xt, 3.6), (yt - 6, xt - .1, 3.4), (yt, xt - 3.6, 3.2))])
    A("wings", M.part(at=[at(0, 0, 0), at(0, 0, 0, math.pi)], cantilever=16), about="THE WINGS from the 29th floor up: lifts in the east one, a stair and a smoke tower in the west, where the pyramid grows too narrow for them")
    A("wing slits", box(.4, 1.0, 1.9, [at(s * (xt - .16), lev(n) + 1.2, z) for n in range(30, 48) for s in (-1, 1) for z in (-1.6, 1.6)], cantilever=16))
    # the base: a belt and the tetrahedra under it
    T.slab("belt", sq(hw(Y5) + .1), Y5 - 2.6, Y5 + .7, about="the belt over the struts", flatRoof=True); T.slab("lower floors", sq(15.6), 7.4, Y5 - 2.6, about="the base's upper storeys, drawn in behind the struts")
    bars = []; n = 5; B = hw(0) + 1.0; t = hw(Y5 - 2.6) - .8
    for i in range(n):
        u0, u1 = -t + 2 * t * i / n, -t + 2 * t * (i + 1) / n; m = (u0 + u1) / 2 * B / t * .97
        for f in range(4):
            c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][f]; R = lambda u, v: (u * c + v * s, -u * s + v * c)
            g = R(m, B - .6); i0 = R((u0 + u1) / 2, 15.2)
            for u in (u0, u1): p = R(u, t); bars.append([g[0], G - .3, g[1], p[0], Y5 - 2.4, p[1]])
            bars.append([g[0], G - .3, g[1], i0[0], Y5 - 2.4, i0[1]])
    A("struts", rails(bars, .62), about="THE TETRAHEDRA the pyramid stands on: they carry it through an earthquake"); A("strut feet", {"type": "column", "radius": 1.5, "height": .7, "sides": 10, "taper": .8, "at": [at(b[0], G, b[2]) for b in bars[::3]]})
    LB = sq(15.6); C = cw(LB); fc = {str(i): [{**o, "glass": abs(o["at"]) > 1.6, **({"sill": 0, "springing": 3.0} if abs(o["at"]) < 1.6 else {})} for o in curtain_lights(l, .3, 6.2, bay=3.0, pier=.4)] for i, l in lengths(C)}
    T.room("lobby", LB, G, 7.4 - G, fc, t=.4, about="THE LOBBY, glazed all round")
    A("lobby core", box(5.6, .3, 7.2, [at(0, G, 3.6)])); A("lobby core sides", box(.3, 5.4, 7.2, [at(s * 2.65, G, 1.0) for s in (-1, 1)]), about="the lift hall's walls"); A("lobby desk", box(5.0, 1.0, 1.1, [at(-8, G, -6)])); T.items("lobby sofas", "furniture/sofa", [(8, G, -8, 0), (8, G, 8, 180), (-8, G, 8, 180)])
    A("view screens", box(1.0, .12, .7, [at(-1.9 + 1.27 * i, G + 3.0, 3.38) for i in range(4)]), about="four screens with the spire's cameras' views, north, east, south and west")
    T.slab("core", sq(5.0), Y5 + .7, Y48 - .4, about="the core"); T.slab("floor 48", sq(h - .02), Y48 - .4, Y48, walked=True)
    hh = HF - .35; rm = sq(hw(Y48 + hh) - .1); C = cw(rm); fc = {str(i): [{**o, "glass": True} for o in curtain_lights(l, .75, 2.9, bay=1.35, pier=.3, end=.35)] for i, l in lengths(C)}
    T.room("floor 48 room", rm, Y48, hh, fc, t=.25, about="THE 48TH FLOOR: one meeting room, the whole city round it"); T.slab("floor 48 roof", sq(hw(Y48 + HF - .3)), Y48 + hh, Y48 + HF + .2, well=False, flatRoof=True)
    T.items("chairs", "furniture/plain-chair", [(x, Y48, z, a) for x, z, a in ((-4.4, -3.6, 90), (4.4, -3.6, -90), (-4.4, 3.6, 90), (4.4, 3.6, -90), (0, 4.6, 180))]); 
    A("round table", {"type": "column", "radius": .8, "height": .76, "sides": 18, "at": [at(3.2, Y48, 3.4), at(-3.2, Y48, 3.4)]})
    # the spire
    ys = Y48 + HF + .2; M = Mesh(); M.rings([[(x, y, z) for x, z in sq(hw(y) - .12)] for y in (ys, 256.0)]); A("spire", M.part(), about="THE SPIRE, 65 m, hollow, in aluminium louvres"); M = Mesh()
    y = ys
    while y < 246: M.rings([[(x, a, z) for x, z in sq(hw(a) + e)] for a, e in ((y, -.2), (y, .06), (y + .5, .04), (y + .5, -.2))], caps=False); y += 1.05
    A("spire louvres", M.part()); A("spire light", (lambda M: (M.rings([[(x, y, z) for x, z in sq(w)] for y, w in ((255.9, .85), (259.4, .1))]), M)[1])(Mesh()).part(), about="the crown of glass, lit at Christmas: today")
    T.elevator([(G, 7.4 - G), (Y48, hh)], 6); T.order(["plaza"]); q = ["#e9e6de", "#dcd8ce", "#f3f1eb", "#bfbab0"]
    T.write("THE TRANSAMERICA PYRAMID, San Francisco (William Pereira, 1969-72). MEASURED (Wikipedia): 260 m, the spire 65 of them, 48 floors, 3,678 windows, wings on the east (+x) and west from the 29th floor, a base of four storeys. ESTIMATED: the plan (47 m square at the ground), the struts, storeys of 4.0 m. "
            "NOT BUILT: Redwood Park's trees. The lobby and the 48th floor are walked, a lift between them.",
            [{"parts": ["lobby glass", "floor 48 room glass"], "color": "#9fb4bd", "accent": "#8aa1ab", "pat": "plaster", "opacity": .25}, {"parts": ["glass body", "wing slits"], "color": "#2b343b", "accent": "#222a30", "pat": "plaster"}, {"parts": ["spire", "spire louvres"], "pattern": "materials/metal", "palette": "chrysler-steel", "moss": False}, {"parts": ["spire light"], "color": "#fff3cf", "accent": "#f4e2ae", "pat": "plaster"},
             {"parts": ["plaza", "lobby"], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#a9a59c", "#98948b", "#bab6ad", "#7e7a72"]}, {"parts": ["floor 48"], "surface": "floor", "color": "#5a5f66", "accent": "#4d5259", "pat": "plaster"}, {"parts": ["lobby desk", "round table"], "pattern": "timber/wood", "palette": "walnut"}, {"parts": ["view screens"], "color": "#1d2b38", "accent": "#5a87a6", "pat": "plaster"},
             {"parts": ["lobby core", "lobby core sides", "lift shaft"], "pattern": "stone/marble", "palette": ["#8c7f70", "#7a6d5f", "#a09483", "#5f5448"]}, {"parts": ["lower floors"], "side": "out", "pattern": "materials/curtain wall", "palette": ["#2e383f", "#262f35", "#cfcbc1", "#b9b5ab"], "moss": False}, {"parts": ["quartz panels", "window piers", "wings", "belt", "struts", "strut feet"], "color": "#e9e6de", "accent": "#d9d5ca", "pat": "plaster", "moss": False}, WHITE],
            {"color": q[0], "accent": q[1], "pat": "plaster"}, era="1972", region="United States", facts={"height": {"value": 260, "src": "Wikipedia"}, "storeys": {"value": 48, "src": "Wikipedia"}, "windows": {"value": 3678, "src": "Wikipedia"}})


# ---- THE GHERKIN ------------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 180 m, 41 floors; a round plan, six shafts of air that wind up through the floors behind darker glass; every pane flat but one, the lens at the top; the bar on the 40th floor, with a view all round.
# WELL KNOWN (Foster + Partners): 49 m across at the ground, 56.5 at the 17th floor, 26.5 near the top; each floor turned 5 degrees against the one below, so the shafts spiral; a diagonal steel grid carries it.
# ESTIMATED: the curve between, storeys of 4.15 m, 36 panes round. THE FRAME: the entrance +z.
def gherkin():
    T = Tower("the-gherkin", "30 St Mary Axe (The Gherkin)"); A = T.A; PT = [(0, 24.6), (20, 26.1), (45, 27.8), (68, 28.25), (90, 27.6), (112, 25.6), (132, 22.3), (148, 18.2), (160, 13.9), (168, 9.9), (174, 6.1), (178, 2.6), (179.2, 1.25)]
    def rad(y):
        for (a, p), (b, q) in zip(PT, PT[1:]):
            if y <= b: t = (y - a) / (b - a); i = PT.index((a, p)); s0 = (q - PT[i - 1][1]) / (b - PT[i - 1][0]) if i else (q - p) / (b - a); s1 = (PT[i + 2][1] - p) / (PT[i + 2][0] - a) if i + 2 < len(PT) else (q - p) / (b - a); h = b - a; return (2 * t**3 - 3 * t**2 + 1) * p + (t**3 - 2 * t**2 + t) * h * s0 + (-2 * t**3 + 3 * t**2) * q + (t**3 - t**2) * h * s1
        return PT[-1][1]
    HF = 4.15; N = 36; J0, JT = 2, 42; yj = lambda j: G + (HF * j if j <= JT else 177.6); st = 2 * math.pi / N
    P = lambda j, i, o=0.0: (lambda a, r: (r * math.sin(a), yj(j), r * math.cos(a)))((i + j / 2) * st, rad(yj(j)) + o)
    A("plaza", {"type": "column", "radius": 36, "height": G, "sides": 48, "at": [at(0, 0, 0)], "walked": True}, about="the plaza round its foot")
    CL, DK, TP = Mesh(), Mesh(), Mesh(); g1, g2 = [], []
    def tri(M, a, b, c): o = len(M.V); M.V += [a, b, c]; M.F += [(o, o + 1, o + 2)]
    for j in range(J0, JT + 1):
        for i in range(N):
            M = TP if j >= 39 else DK if i % 6 in (0, 1) else CL
            tri(M, P(j, i), P(j, i + 1), P(j + 1, i)); tri(M, P(j, i + 1), P(j + 1, i + 1), P(j + 1, i))
            (g1 if i % 2 == 0 else g2).append([*P(j, i, .1), *P(j + 1, i, .1)]); (g1 if (i + j) % 2 == 0 else g2).append([*P(j, i + 1, .1), *P(j + 1, i, .1)])
    JL = JT + 1
    mk = lambda M: {"type": "mesh", "verts": [r4(c) for v in M.V for c in v], "faces": [k for f in M.F for k in f]}
    A("clear glass", mk(CL), about="THE GLASS: flat panes, two to a diamond, round and round"); A("spiral glass", mk(DK), about="the six SPIRALS of darker glass before the shafts that let the building breathe"); A("top glass", mk(TP), about="the dome over the bar")
    A("steel grid", rails(g1, .16), about="THE GRID of steel diagonals that carries it"); A("fine grid", rails(g2, .07)); A("floor lines", rails([[*P(j, i, .06), *P(j, i + 1, .06)] for j in range(J0, JL + 1) for i in range(N)], .07))
    yl = yj(JL); A("lens", {"type": "dome", "radius": r4(rad(yl) + .1), "head": {"profile": "segmental", "rise": .9}, "sides": 24, "at": [at(0, yl, 0)]}, about="THE LENS, the only curved pane in the building")
    # the foot: the grid coming down in pointed frames, the hall set back behind
    legs = []
    for i in range(0, N, 2): top = P(J0, i); f = lambda k: (lambda a: (24.8 * math.sin(a), G, 24.8 * math.cos(a)))(k * st + J0 / 2 * st); legs += [[*f(i - 1), *top], [*f(i + 1), *top]]
    A("legs", rails(legs, .28), about="the frames it stands on")
    A("arcade head", {"type": "prism", "plan": {"sides": 36, "radius": r4(rad(yj(J0)) - .05), "well": T.well}, "height": .5, "railing": False, "at": [at(0, yj(J0) - .3, 0)]})
    A("hall", {"type": "enclosure", "plan": {"sides": 24, "radius": 21.0}, "thickness": .35, "height": r4(yj(J0) - .3 - G), "interior": True, "openings": [{"at": 0, "width": 4.6, "sill": .2, "springing": 6.9, "head": FLAT, "glass": True}], "faces": {str(k): [{"at": 0, "width": 3.0, "sill": 0, "springing": 3.0, "head": FLAT, "glass": False}] for k in (5, 17)}, "at": [at(0, G, 0)]}, about="THE HALL behind them")
    A("hall core", {"type": "enclosure", "plan": {"sides": 6, "radius": 8.0}, "thickness": .5, "height": r4(yj(J0) - .3 - G), "openings": [{"at": 0, "width": 3.0, "sill": 0, "springing": 3.2, "head": FLAT, "glass": False}], "at": [at(0, G, 0)]}, about="the lifts' core"); A("hall desk", box(6, 1.1, 1.1, [at(0, G, 13.5)]))
    # the 39th and 40th floors under the dome
    YB = yj(39); T.slab("core", [(7.5 * math.cos(2 * math.pi * i / 24), 7.5 * math.sin(2 * math.pi * i / 24)) for i in range(24)], yj(J0) + .2, YB - .4)
    A("bar floor", {"type": "prism", "plan": {"sides": 36, "radius": r4(rad(YB) - .1), "well": T.well}, "height": .4, "railing": False, "walked": True, "at": [at(0, YB - .4, 0)]}, about="THE BAR on the 40th floor, nothing over it but glass")
    A("bar counter", box(4.2, .6, 1.1, [at(0, YB, 4.4)]))
    T.items("bar tables", "furniture/tripod-table", [(6.6 * math.sin(q), YB, 6.6 * math.cos(q), 0) for k in range(8) for q in [k * math.pi / 4 + .39]]); T.items("bar chairs", "furniture/plain-chair", [(6.6 * math.sin(q) + .85 * math.sin(q + s), YB, 6.6 * math.cos(q) + .85 * math.cos(q + s), math.degrees(q + s) + 180) for k in range(8) for q in [k * math.pi / 4 + .39] for s in (1.57, -1.57)])
    T.elevator([(G, yj(J0) - .3 - G), (YB, 2.7)], 6); A("shaft cap", {"type": "column", "radius": 2.0, "height": .3, "sides": 12, "flatRoof": True, "at": [at(0, YB + 2.7, 0)]})
    T.order(["plaza"]); white = {"color": "#e4e8ea", "accent": "#cfd6d9", "pat": "plaster", "moss": False}
    T.write("30 ST MARY AXE, London, called THE GHERKIN (Foster + Partners, 2001-03). MEASURED (Wikipedia): 180 m, 41 floors, six spiralling shafts for air, one curved pane, the lens on top. WELL KNOWN: 49 m across at the ground, 56.5 at the 17th floor. ESTIMATED: the curve between, storeys of 4.15 m, 36 panes round. The hall and the bar under the dome are walked, a lift between them.",
            [{"parts": ["top glass", "hall glass"], "color": "#a9c3cc", "accent": "#8fb0bc", "pat": "plaster", "opacity": .28}, {"parts": ["lens"], "color": "#bcd3da", "accent": "#a6c4cd", "pat": "plaster", "opacity": .4}, {"parts": ["clear glass"], "color": "#8fb0ba", "accent": "#6f98a6", "pat": "plaster", "moss": False}, {"parts": ["spiral glass"], "color": "#2c4650", "accent": "#223a44", "pat": "plaster", "moss": False},
             {"parts": ["steel grid", "legs", "floor lines", "fine grid"], **white}, {"parts": ["plaza", "bar floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#8c8f90", "#7c7f80", "#9da0a1", "#63666a"]}, {"parts": ["bar counter", "hall desk"], "pattern": "timber/wood", "palette": "walnut"}, {"parts": ["lift shaft", "shaft cap"], "pattern": "materials/metal", "palette": "chrysler-steel"}, WHITE],
            {"color": "#7f9ca6", "accent": "#5d7b86", "pat": "plaster"}, era="2003", region="United Kingdom", facts={"height": {"value": 180, "src": "Wikipedia"}, "storeys": {"value": 41, "src": "Wikipedia"}})


# ---- TURNING TORSO ----------------------------------------------------------------------------------------------------------------------
# MEASURED (Wikipedia): 190 m, 54 storeys, nine blocks of five storeys, irregular pentagons turning about a core, the top one 90 degrees clockwise from the ground floor; an outer frame of steel; the viewing floor the 49th. WELL KNOWN (Calatrava): white aluminium, the spine at the pentagon's point
# with struts to each block. ESTIMATED: the plan (a square of 24 m and a point), storeys of 3.5 m, the frame's drawing. THE FRAME: the point toward +z at the ground.
def torso():
    T = Tower("turning-torso", "Turning Torso"); A = T.A; HF, NF = 3.5, 54; TW = -math.radians(90) / (NF - 1); yaw = lambda n: TW * n
    PL = [(-11.6, -11.6), (11.6, -11.6), (12.4, 4.0), (0.0, 15.4), (-12.4, 4.0)]
    def bulge(p, d=.7, k=4):
        o = []
        for a, b in zip(p, p[1:] + p[:1]):
            L = math.dist(a, b); nx, nz = (b[1] - a[1]) / L, -(b[0] - a[0]) / L; s = 1 if area2(p) > 0 else -1
            o += [(r4(a[0] + (b[0] - a[0]) * j / k + s * nx * d * 4 * (j / k) * (1 - j / k)), r4(a[1] + (b[1] - a[1]) * j / k + s * nz * d * 4 * (j / k) * (1 - j / k))) for j in range(k)]
        return o
    PB = bulge(PL); ins = lambda d: [(r4(x), r4(z)) for x, z in min((inset_points(ccw(PB), e) for e in (d, -d)), key=lambda q: abs(area2(q)))]
    y0 = G + 5.2; lev = lambda n: r4(y0 + HF * n)                                       # (floor n = 0 the first over the hall)
    TOPN = 53; full = [n for n in range(TOPN) if n % 6 != 5]; gap = [n for n in range(TOPN) if n % 6 == 5]; DECK = 48
    A("pool", box(70, 58, G, [at(0, 0, 4)], walked=True), about="its forecourt")
    pr = lambda p, h, ns, **kw: {"type": "prism", "plan": {"points": [list(q) for q in ccw(p)], "well": {"radius": SR + .02, "sides": 12}}, "height": h, "railing": False, "at": [at(0, lev(n), 0, yaw(n)) for n in ns], **kw}
    A("window bands", pr(ins(.3), HF, [n for n in full if n != DECK]), about="the windows, a dark band to a storey"); A("recessed storeys", pr(ins(2.0), HF, gap), about="the storey left out between two blocks: only the core and glass")
    A("white bands", {**pr(PB, 1.2, [n for n in full if n != DECK])}, about="THE NINE BLOCKS in white aluminium, each storey turned 1.7 degrees on the one below"); A("block heads", {"type": "prism", "plan": {"points": [list(q) for q in ccw(PB)], "well": {"radius": SR + .02, "sides": 12}}, "height": .5, "railing": False, "flatRoof": True, "at": [at(0, lev(n) - .4, 0, yaw(n - 1)) for n in gap]})
    fx = fins_on(ccw(PB), 1.55); M = Mesh()
    for x, z, y, nx, nz in fx:
        c, s = math.cos(y), math.sin(y); M.rings([[(x + u * c * w - nx * d, yy, z - u * s * w - nz * d) for u, d in ((-1, .5), (1, .5), (1, .0), (-1, .0))] for yy, w in ((1.15, .42), (2.3, .22), (HF + .02, .42))])
    A("window posts", M.part(at=[at(0, lev(n), 0, yaw(n)) for n in full if n != DECK]), about="the panels between the windows, that lean as the tower turns")
    # the hall
    hp = ins(1.4); C = cw(hp); fc = {str(i): [{"at": 0, "width": r4(l - .5), "sill": 0 if k in (2, 11) else .25, "springing": 3.2 if k in (2, 11) else 4.3, "head": FLAT, "glass": k not in (2, 11)}] for k, (i, l) in enumerate(lengths(C)) if l > 1.5}
    T.room("hall", hp, G, 5.2, fc, t=.3, about="THE HALL"); A("hall core", {"type": "enclosure", "plan": {"sides": 16, "radius": 5.3}, "thickness": .5, "height": 5.2, "openings": [], "faces": {str(k): [{"at": 0, "width": 1.5, "sill": 0, "springing": 2.6, "head": FLAT, "glass": False}] for k in (7, 3, 11)}, "at": [at(0, G, 0)]}, about="the core, a round tube of concrete the whole tower turns about")
    T.items("hall sofas", "furniture/sofa", [(7.6, G, -7.0, -45), (-7.6, G, -7.0, 45)])
    # the 49th floor
    yd = yaw(DECK); rot = lambda p: [(r4(x * math.cos(yd) + z * math.sin(yd)), r4(-x * math.sin(yd) + z * math.cos(yd))) for x, z in p]
    dp = rot(ins(.25)); C = cw(dp); fc = {str(i): curtain_lights(l, .55, 2.7, bay=2.6, pier=.35, end=.2) for i, l in lengths(C)}; Yd = lev(DECK)
    T.slab("deck floor", rot(PB), Yd - .02, Yd + .2, walked=True); T.room("deck 49", dp, Yd + .2, HF - .2, fc, t=.25, about="THE 49TH FLOOR, open to visitors: the Sound, the bridge and Copenhagen")
    T.items("deck chairs", "furniture/plain-chair", [(8.0 * math.sin(k * math.pi / 3 + .4), Yd + .2, 8.0 * math.cos(k * math.pi / 3 + .4), math.degrees(k * math.pi / 3 + .4)) for k in range(6)])
    T.elevator([(G, 5.2), (Yd + .2, HF - .2)], 5)
    yt = lev(TOPN); A("roof slab", {"type": "prism", "plan": {"points": [list(q) for q in ccw(PB)]}, "height": .5, "flatRoof": True, "at": [at(0, yt, 0, yaw(TOPN - 1))]}, about="the roof, turned a quarter from the ground"); A("roof plant", {"type": "column", "radius": 5.2, "height": 1.6, "sides": 24, "at": [at(0, yt + .5, 0)]}) if yt + 2 < 190.2 else None
    # the spine: a column up the turning point, struts to each block
    pt = lambda n, x, z: (lambda a: (x * math.cos(a) + z * math.sin(a), lev(n), -x * math.sin(a) + z * math.cos(a)))(yaw(n))
    sp = [[*pt(n, 0, 18.6), *pt(n + 1, 0, 18.6)] for n in range(0, TOPN)]; g0 = pt(0, 0, 18.6); sp.insert(0, [g0[0], G, g0[2], *g0]); A("spine", rails(sp, .55), about="THE SPINE of steel up the pentagon's point: with its struts it holds the tower against the wind")
    st, th = [], []
    for b in range(9):
        a, m, e = 6 * b, 6 * b + 2, min(6 * b + 5, TOPN - 1)
        for s in (-1, 1): st += [[*pt(m, 0, 18.6), *pt(a, s * 12.6, 4.2)], [*pt(m, 0, 18.6), *pt(e, s * 12.6, 4.2)]]; th += [[*pt(m, 0, 18.6), *pt(m, s * 5.6, 10.4)], [*pt(e, 0, 18.6), *pt(e, s * 4.0, 11.4)]]
        th.append([*pt(a, 0, 18.6), *pt(a, 0, 15.0)])
    A("struts", rails(st, .3)); A("spine ties", rails(th, .2)); A("spine foot", {"type": "column", "radius": 1.6, "height": .8, "sides": 16, "at": [at(g0[0], G, g0[2])]})
    T.order(["pool"]); white = {"color": "#eceded", "accent": "#dcdedf", "pat": "plaster", "moss": False}
    T.write("TURNING TORSO, Malmo (Santiago Calatrava, 2001-05). MEASURED (Wikipedia): 190 m, 54 storeys, nine blocks of five storeys on a pentagon, the top turned 90 degrees clockwise from the ground, an outer steel frame, the 49th floor open to visitors. ESTIMATED: the plan (24 m and a point), storeys of 3.5 m, the frame's drawing. The hall and the 49th floor are walked, a lift between them.",
            [{"parts": ["hall glass", "deck 49 glass"], "color": "#a9c0c9", "accent": "#93aeb9", "pat": "plaster", "opacity": .25}, {"parts": ["window bands", "recessed storeys"], "color": "#303c45", "accent": "#26313a", "pat": "plaster", "moss": False}, {"parts": ["pool", "hall", "deck floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": ["#b4b6b5", "#a4a6a5", "#c4c6c5", "#8a8c8b"]}, {"parts": ["spine", "struts", "spine ties"], "color": "#e4e6e7", "accent": "#cdd1d3", "pat": "plaster", "moss": False}, {"parts": ["lift shaft"], "pattern": "materials/metal", "palette": "chrysler-steel"}, white],
            {"color": "#eceded", "accent": "#d5d8d9", "pat": "plaster"}, era="2005", region="Sweden", facts={"height": {"value": 190, "src": "Wikipedia"}, "storeys": {"value": 54, "src": "Wikipedia"}, "twist": {"value": 90, "src": "Wikipedia"}})


ALL = {"flatiron-building": flatiron, "empire-state-building": empire, "transamerica-pyramid": transamerica, "the-gherkin": gherkin, "turning-torso": torso}
if __name__ == "__main__":
    for k in sys.argv[1:] or ALL: ALL[k]()
