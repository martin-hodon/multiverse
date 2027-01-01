"""borgund.py -- BORGUND STAVE CHURCH, Laerdal (2026-12-29): its tiers of roofs, its fourteen posts, the gallery round it.
    python3 code/tools/archgen/borgund.py
z along the church, +z the west front, the altar toward -z; x across. F the floor. Everything is laid off the walls'
outline (`outline`): the gallery round them, the plinth, the roofs between."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FLAT, ROUND, at, op, r4, wall_at
from monument import Site, box, rails

F = .5                                          # the floor
NX, NZ = 3.0, 3.7                               # the nave's walls, half across and half along: 44 m2 (KNOWN: just over 40)
CH, AZ = 1.75, -7.4                             # the choir's half width; where the apse's half round begins
CX, CZ = 1.7, 2.5                               # the posts' lines
WALL, EAVE = .12, 3.9                           # the plank walls: how thick, how high
TOP = 8.4                                       # the high walls' top
WALK = 1.15                                     # the gallery's width
QUARTER = math.pi / 2
ARC = 10                                        # the apse's sides


def outline(d=0.0):
    """the walls' line carried out by `d`: round the nave, along the choir, round the apse"""
    r = CH + d; apse = [(r4(r * math.cos(math.pi * k / ARC)), r4(AZ - r * math.sin(math.pi * k / ARC))) for k in range(ARC + 1)]
    return [(NX + d, NZ + d), (NX + d, -NZ - d), (r, -NZ - d), *apse, (-r, -NZ - d), (-NX - d, -NZ - d), (-NX - d, NZ + d)]


class Shapes:
    """slopes, tubes and cones gathered into one mesh"""
    def __init__(self): self.V, self.F = [], []

    def _ring(self, pts): o = len(self.V) // 3; self.V += [r4(c) for p in pts for c in p]; return o

    def skirt(self, outer, inner, y0, y1, t=.12):
        """a sloping roof between two lines of as many points: from y0 at the outer up to y1 at the inner, `t` thick"""
        n = len(outer); a, b, c, d = (self._ring([(x, y, z) for x, z in line]) for line, y in ((outer, y0), (inner, y1), (inner, y1 - t), (outer, y0 - t)))
        for k in range(n):
            j = (k + 1) % n
            for p, q in ((a, b), (b, c), (c, d), (d, a)): self.F += [p + k, p + j, q + j, p + k, q + j, q + k]
        return self

    def tube(self, path, radii, n=8):
        """a round body through the points of `path`, as thick at each as `radii` says"""
        rings = []
        for k, p in enumerate(path):
            u, v = path[max(0, k - 1)], path[min(len(path) - 1, k + 1)]; d = [v[i] - u[i] for i in range(3)]; l = math.hypot(*d); d = [c / l for c in d]
            s = (1, 0, 0) if abs(d[0]) < .9 else (0, 0, 1); a = [d[1] * s[2] - d[2] * s[1], d[2] * s[0] - d[0] * s[2], d[0] * s[1] - d[1] * s[0]]; l = math.hypot(*a); a = [c / l for c in a]
            b = [d[1] * a[2] - d[2] * a[1], d[2] * a[0] - d[0] * a[2], d[0] * a[1] - d[1] * a[0]]; w = lambda t: 2 * math.pi * t / n
            rings.append(self._ring([[p[i] + radii[k] * (a[i] * math.cos(w(t)) + b[i] * math.sin(w(t))) for i in range(3)] for t in range(n)]))
        for p, q in zip(rings, rings[1:]):
            for t in range(n): j = (t + 1) % n; self.F += [p + t, p + j, q + j, p + t, q + j, q + t]
        for r, turn in ((rings[0], 1), (rings[-1], 0)):
            for t in range(1, n - 1): self.F += [r, r + t + turn, r + t + 1 - turn]
        return self

    def part(self, **kw): return {"type": "mesh", "verts": self.V, "faces": self.F, "at": [at(0, 0, 0)], **kw}


def gable(w, l, pitch, places, over=.35, **kw):
    return {"type": "roof", "form": "gable", "width": r4(w), "length": r4(l), "pitch": pitch, "overhang": over, "at": places, **kw}


def pent(w, l, top, pitch, y, z=0, over=.3):
    return {"type": "roof", "form": "pent", "width": r4(w), "length": r4(l), "top": [r4(c) for c in top], "pitch": pitch, "overhang": over, "at": [at(0, y, z)]}


def way(u=0, w=.95, h=2.05): return op(u, w, 0, h, ROUND, glass=False)


def base(A, D):
    A("green", box(32, 34, .1, [at(3, -.02, -2)], walked=True))
    A("plinth", {"type": "prism", "plan": {"points": outline(WALK + .1)}, "height": F - .12, "at": [at(0, 0, 0)]}, about="the sill stones: the timbers lie clear of the ground, and so have not rotted")
    A("floor", {"type": "prism", "plan": {"points": outline(WALK + .02)}, "height": .12, "walked": True, "railing": False, "at": [at(0, F - .12, 0)]})
    out = WALK + 1.4; places = [(0, NZ + out, 0), (NX + out, 0, QUARTER), (-NX - out, 0, QUARTER)]
    for k, (h, more) in enumerate(((.18, .3), (.36, 0))): A(f"step {k}", box(1.7, .62 + 2 * more, h, [at(x, 0, z, yaw) for x, z, yaw in places], walked=True))


def walls(A):
    pts = outline(); n = len(pts); faces = {str(k): [] for k in range(n)}
    faces["0"] = [way()]; faces[str(n - 2)] = [way()]; faces[str(n - 1)] = [way(0, 1.05, 2.3)]; faces["2"] = [op(.4, .5, 2.2, 2.6, ROUND, glass=False)]
    A("walls", {"type": "enclosure", "plan": {"points": pts}, "thickness": WALL, "height": EAVE, "faces": faces, "openings": [], "at": [at(0, F, 0)]}, about="THE PLANK WALLS: upright boards, tongue in groove, set between a sill beam and a wall plate")
    A("choir screen", {"type": "wall", "width": r4(2 * CH), "height": EAVE, "thickness": .1, "openings": [op(CH, 1.1, 0, 2.2, ROUND, glass=False), *[op(CH + s * 1.15, .5, 1.1, 1.8, ROUND, glass=False) for s in (-1, 1)]], "at": [wall_at(0, F, -NZ, 0, .1)]})
    port = lambda length, n: [op((k - (n - 1) / 2) * length / n, .24, .95, 1.1, ROUND, glass=False) for k in range(n)]
    hx, hz = CX + .16, CZ + .16; y = F + 5.3
    A("high walls", {"type": "enclosure", "plan": {"rect": [r4(2 * hx), r4(2 * hz)]}, "thickness": .1, "height": r4(TOP - y), "openings": [], "at": [at(0, y, 0)],
                     "faces": {"0": port(2 * hx, 3), "1": port(2 * hz, 4), "2": port(2 * hx, 3), "3": port(2 * hz, 4)}}, about="the high walls over the posts, with the round port-holes under their eaves that are all the light the nave has")


def gallery(A):
    """THE GALLERY (svalgang): a low boarded wall round the whole church, an arcade of little posts on it, the lowest roof over it"""
    pts = outline(WALK); n = len(pts); faces = {}; H = 2.2
    for k in range(n):
        (x0, z0), (x1, z1) = pts[k], pts[(k + 1) % n]; l = math.hypot(x1 - x0, z1 - z0); m = int((l - .25) / .52); door = k in (0, n - 2, n - 1)
        row = [(j - (m - 1) / 2) * .52 for j in range(m)]
        faces[str(k)] = ([way(0, 1.1, 1.55)] if door else []) + [op(r4(u), .36, 1.0, 1.55, ROUND, glass=False) for u in row if not door or abs(u) > .95]
    A("gallery", {"type": "enclosure", "plan": {"points": pts}, "thickness": .1, "height": H, "openings": [], "faces": faces, "at": [at(0, F, 0)]}, about=gallery.__doc__)
    A("gallery roof", Shapes().skirt(outline(WALK + .35), outline(-.02), F + H - .12, F + H + 1.15).part())


def porches(A):
    """THE PORCHES: a steep gable on two carved posts before each door"""
    out = WALK + .55; y = F + 2.1; spots = [(0, NZ + out, 0), (NX + out, 0, QUARTER), (-NX - out, 0, -QUARTER)]
    A("porch roof", gable(1.7, 1.5, 60, [at(x, y, z, yaw) for x, z, yaw in spots], .22), about=porches.__doc__)
    A("porch floor", box(1.7, 1.2, .12, [at(x, F - .12, z, yaw) for x, z, yaw in spots], walked=True)); A("porch sill", box(1.6, 1.1, F - .12, [at(x, 0, z, yaw) for x, z, yaw in spots]))
    turn = lambda u, v, yaw: (u * math.cos(yaw) + v * math.sin(yaw), -u * math.sin(yaw) + v * math.cos(yaw))
    A("porch posts", {"type": "column", "radius": .09, "height": r4(y - F + .05), "sides": 10, "at": [at(x + turn(s * .74, .45, yaw)[0], F, z + turn(s * .74, .45, yaw)[1]) for x, z, yaw in spots for s in (-1, 1)]})
    A("porch beams", box(.12, 1.45, .14, [at(x + turn(s * .74, 0, yaw)[0], y - .1, z + turn(s * .74, 0, yaw)[1], yaw) for x, z, yaw in spots for s in (-1, 1)]))
    doors = [(0, NZ, 0), (NX, 0, QUARTER), (-NX, 0, -QUARTER)]
    A("portals", {"type": "column", "radius": .11, "height": 2.05, "sides": 10, "at": [at(x + turn(s * .68, .1, yaw)[0], F, z + turn(s * .68, .1, yaw)[1]) for x, z, yaw in doors for s in (-1, 1)]}, about="THE PORTALS, carved with vines and fighting dragons from sill to lintel")
    A("portal lions", lions(doors, turn))


def lions(doors, turn):
    """a little beast looking out on each of the portals' posts"""
    S = Shapes()
    for x, z, yaw in doors:
        for s in (-1, 1):
            p = lambda u, h, v: (x + turn(u, v, yaw)[0], F + h, z + turn(u, v, yaw)[1])
            S.tube([p(s * .68, 2.1, .02), p(s * .68, 2.16, .16), p(s * .64, 2.26, .27), p(s * .6, 2.24, .36)], [.09, .1, .08, .03], 6)
    return S.part()


def roofs(A):
    y = F + EAVE; hx, hz = CX + .16, CZ + .16
    A("aisle roof", pent(2 * NX, 2 * NZ, [2 * hx - .1, 2 * hz - .1], 58, y)); A("nave roof", gable(2 * hx, 2 * hz, 60, [at(0, TOP, 0)], .42), about="the nave's steep roof, a dragon at each end of its ridge")
    A("choir roof", gable(2 * CH, NZ - hz - AZ - NZ, 58, [at(0, y, (AZ - hz) / 2)], .3)); west = NZ + .1 - hz
    A("west gable", gable(2.2, west, 60, [at(0, y + .9, hz + west / 2)], .22)); A("west gable wall", box(2.1, .1, 1.3, [at(0, y - .35, NZ - .02)]))
    A("apse roof", Shapes().skirt(arc(CH + .3, 9), arc(.72, 9), y - .1, y + 1.5).part()); A("apse drum", {"type": "column", "radius": .78, "height": 1.5, "sides": 16, "at": [at(0, y + 1.1, AZ - .1)]}, about="the little round tower over the apse")
    A("apse spire", Shapes().tube([(0, y + 2.45, AZ - .1), (0, y + 5.0, AZ - .1)], [1.0, .03], 16).part())


def arc(r, n):
    """half a circle round the apse's middle and back along its chord"""
    return [(r4(r * math.cos(math.pi * k / n)), r4(AZ - .1 - r * math.sin(math.pi * k / n))) for k in range(n + 1)]


def turret(A):
    """THE RIDGE TURRET: three stages, each with its own steep roof"""
    ridge = TOP + (CX + .16) * math.tan(math.radians(60)); y = ridge - .9; stages = [(1.35, 1.95), (.95, .95), (.62, .8)]
    for k, (w, h) in enumerate(stages):
        A(f"turret {k}", box(w, w, h, [at(0, y, 0)])); y += h
        if k < 2: over = w / 2 + .32; top = stages[k + 1][0]; A(f"turret skirt {k}", pent(2 * over, 2 * over, [top - .06, top - .06], 60, y - .25, over=.05)); y += (over - top / 2) * math.tan(math.radians(60)) - .55
    A("turret spire", {"type": "roof", "form": "pyramid", "width": 1.0, "length": 1.0, "pitch": 74, "overhang": .05, "at": [at(0, y, 0)]}); tip = y + .5 * math.tan(math.radians(74))
    A("vane", rails([[0, tip - .2, 0, 0, tip + .8, 0], [0, tip + .5, 0, 0, tip + .5, .45]], .02), about="the wind vane"); return ridge


def carving(A, ridge):
    """dragons on the high ridge's ends, crosses on the lower gables, the pierced cresting between them"""
    S = Shapes(); e = CZ + .5
    for s in (-1, 1):
        S.tube([(0, ridge - .3, s * (e - .25)), (0, ridge + .15, s * (e + .05)), (0, ridge + .6, s * (e + .12)), (0, ridge + .95, s * (e + .3)), (0, ridge + 1.05, s * (e + .62)), (0, ridge + .95, s * (e + .95))], [.11, .11, .1, .09, .11, .04])
        S.tube([(0, ridge + .98, s * (e + .5)), (0, ridge + .82, s * (e + .7)), (0, ridge + .74, s * (e + .85))], [.05, .045, .02], 6); S.tube([(0, ridge + 1.08, s * (e + .5)), (0, ridge + 1.35, s * (e + .3)), (0, ridge + 1.42, s * (e + .1))], [.05, .035, .01], 6)
    A("dragons", S.part(), about="THE DRAGONS' HEADS on the ridge, looking out to either side of the valley")
    bars = []; west = F + EAVE + .9 + 1.1 * math.tan(math.radians(60)); choir = F + EAVE + CH * math.tan(math.radians(58)); zw = NZ + .25
    for y, x, z, along in ((west, 0, zw, "x"), (choir, 0, AZ - .2, "x"), (F + 2.1 + .85 * math.tan(math.radians(60)), 0, NZ + WALK + 1.4, "x"), (F + 2.1 + .85 * math.tan(math.radians(60)), NX + WALK + 1.4, 0, "z"), (F + 2.1 + .85 * math.tan(math.radians(60)), -NX - WALK - 1.4, 0, "z")):
        dx, dz = (.24, 0) if along == "x" else (0, .24); bars += [[x, y - .15, z, x, y + .85, z], [x - dx, y + .55, z - dz, x + dx, y + .55, z + dz]]
    A("crosses", rails(bars, .035)); crest = [[0, ridge, s * z / 10, 0, ridge + .3, s * (z + 1.5) / 10] for s in (-1, 1) for z in range(9, 28, 3)] + [[0, ridge + .3, s * .85, 0, ridge + .3, s * 2.9] for s in (-1, 1)]
    A("cresting", rails(crest, .03))


def frame(A):
    """THE FOURTEEN POSTS and what ties them: twelve stand on the floor; the middle one of each long side is cut short and hangs"""
    longs = [CZ * k / 2 for k in (-2, -1, 1, 2)]; spots = [(s * CX, z) for s in (-1, 1) for z in longs] + [(s * CX / 3, e * CZ) for s in (-1, 1) for e in (-1, 1)]
    A("posts", {"type": "column", "radius": .15, "height": r4(TOP - F), "sides": 12, "at": [at(x, F, z) for x, z in spots]}, about=frame.__doc__)
    A("hanging posts", {"type": "column", "radius": .15, "height": r4(TOP - F - 3.3), "sides": 12, "at": [at(s * CX, F + 3.3, 0) for s in (-1, 1)]})
    A("post feet", {"type": "column", "radius": .22, "height": .22, "sides": 12, "at": [at(x, F, z) for x, z in spots]})
    ring = lambda y, h: [box(.12, 2 * CZ + .5, h, [at(s * (CX + o), y, 0) for s in (-1, 1) for o in (-.17, .17)]), box(2 * CX + .5, .12, h, [at(0, y, s * (CZ + o)) for s in (-1, 1) for o in (-.17, .17)])]
    for k, y in enumerate((F + 3.3, F + 4.5)): a, b = ring(y, .2); A(f"pincer beams {k} long", a); A(f"pincer beams {k} across", b)
    lo, hi = F + 3.5, F + 4.5; bars = []; zs = [CZ * k / 2 for k in range(-2, 3)]; xs = [-CX, -CX / 3, CX / 3, CX]
    for s in (-1, 1):
        for a, b in zip(zs, zs[1:]): bars += [[s * CX, lo, a, s * CX, hi, b], [s * CX, hi, a, s * CX, lo, b]]
        for a, b in zip(xs, xs[1:]): bars += [[a, lo, s * CZ, b, hi, s * CZ], [a, hi, s * CZ, b, lo, s * CZ]]
    A("crosses of st andrew", rails(bars, .07), about="St Andrew's crosses between the two rings of beams: they keep the tall frame from leaning")
    rise = math.tan(math.radians(60)); hx = CX - .02; scissors = []
    for z in zs: scissors += [[-hx, TOP, z, hx * .45, TOP + .45 * hx * rise, z], [hx, TOP, z, -hx * .45, TOP + .45 * hx * rise, z], [-hx, TOP - .05, z, hx, TOP - .05, z]]
    A("scissor beams", rails(scissors, .07), about="the roof's scissor beams"); tie = [[s * CX, F + 3.35, z, s * (NX - .05), F + 3.35, z] for s in (-1, 1) for z in zs] + [[x, F + 3.35, s * CZ, x, F + 3.35, s * (NZ - .05)] for s in (-1, 1) for x in xs]
    A("aisle ties", rails(tie, .06))


def furnish(A):
    A("altar", box(1.5, .7, 1.0, [at(0, F, AZ - .4)]), about="the altar's stone table"); A("altar step", box(2.4, 1.5, .14, [at(0, F, AZ - .3)], walked=True))
    A("font", {"type": "column", "radius": .34, "height": .95, "sides": 8, "at": [at(-.9, F, 1.6)]}, about="the font of soapstone")
    benches(A)


def benches(A):
    """a bench along the walls, broken at the side doors"""
    l = NZ - .95; A("wall bench", box(.36, l, .42, [at(s * (NX - .26), F, e * (NZ - .1 - l / 2)) for s in (-1, 1) for e in (-1, 1)]), about=benches.__doc__)


def stopul(A, x=12.5, z=3.0):
    """THE BELL TOWER, the only free-standing one of the Middle Ages left in Norway: leaning boarded walls, an open chamber, a steep gable"""
    A("bell tower", {"type": "loft", "axis": "y", "sides": 8, "smooth": 0, "sections": [{"s": s_, "u": 0, "v": 0, "a": a, "b": a, "n": 40} for s_, a in ((0, 2.7), (6.2, 1.9))], "at": [at(x, 0, z)], "_about": "THE BELL TOWER (13th century), its boarded walls leaning in"})
    A("bell chamber", {"type": "enclosure", "plan": {"rect": [3.9, 3.9]}, "thickness": .14, "height": 2.3, "glass": False, "openings": [{"at": s_ * .8, "width": .7, "sill": .7, "springing": 1.5, "head": ROUND} for s_ in (-1, 1)], "at": [at(x, 6.15, z)]})
    A("bell tower roof", gable(4.1, 4.1, 58, [at(x, 8.45, z)]))


def borgund():
    S = Site("borgund-stave-church", "Borgund stave church"); D, A = S.D, S.D.add
    base(A, D); walls(A); gallery(A); porches(A); roofs(A); carving(A, turret(A)); frame(A); furnish(A); stopul(A)
    A("nave", {"type": "interior", "plan": {"rect": [r4(2 * NX - .3), r4(2 * NZ - .3)]}, "height": 3.6, "at": [at(0, F, 0)]}); A("choir", {"type": "interior", "plan": {"rect": [3.2, 3.6]}, "height": 3.6, "at": [at(0, F, -5.6)]})
    shingled = ["bell tower roof", "gallery roof", "porch roof", "aisle roof", "nave roof", "choir roof", "west gable", "apse roof", "apse spire", "turret skirt 0", "turret skirt 1", "turret spire"]; tar = {"color": "#4a3222", "accent": "#33221a", "moss": False}
    boards = ["bell tower", "bell chamber", "walls", "choir screen", "high walls", "gallery", "west gable wall", "turret 0", "turret 1", "turret 2", "apse drum"]
    S.write("BORGUND STAVE CHURCH, Laerdal, Norway (~1180-1200; +z the west front, its altar to -z): the best kept of the stave churches, tarred brown and black, six tiers of shingled roofs one over another, dragons' heads on the ridge, a gallery all round. Inside a "
            "high middle stands on tall posts with a low aisle about it. KNOWN: the nave's 40 m2 and more, the fourteen posts of which two hang, about 11 m from floor to ridge. ESTIMATED: the walls' height, the gallery's width, the turret. The bell tower beside it is ESTIMATED.",
            [{"parts": ["nave roof", "choir roof", "west gable", "porch roof"], "surface": "wall", "pattern": "timber/planks", "palette": "walnut", "turn": 90}, {"parts": ["green"], "pattern": "materials/grass"}, {"parts": ["plinth", "step 0", "step 1", "porch sill"], "color": "#8b877d", "accent": "#77736a", "pat": "rubble"}, {"parts": shingled, "surface": "ceiling", "pattern": "timber/planks", "palette": "walnut"}, {"parts": shingled, "pattern": "roofs/beaver tail", "palette": "walnut"},
             {"parts": boards, "pattern": "timber/planks", "palette": "walnut", "turn": 90}, {"parts": ["floor", "porch floor", "altar step"], "surface": "floor", "pattern": "timber/planks", "palette": "oak"}, {"parts": ["altar", "font"], "color": "#8f8e88", "accent": "#7b7a74", "pat": "plaster"},
             {"parts": ["dragons", "crosses", "cresting", "vane"], "color": "#2e2019", "accent": "#251a14", "pat": "plaster", "moss": False}, {**tar, "pat": "plaster", "_about": "tarred pine"}],
            {**tar, "pat": "plaster"}, era="1180-today", region="Norway", facts={"nave_m2": {"value": 44, "src": "just over 40 m2: searched 2026-12-29"}, "posts": {"value": 14, "src": "searched 2026-12-29"}})


if __name__ == "__main__": borgund()
