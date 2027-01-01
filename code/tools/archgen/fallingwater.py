"""fallingwater.py -- FALLINGWATER, Mill Run (2026-12-29): trays of concrete held out over a waterfall from a mass of stone.
    python3 code/tools/archgen/fallingwater.py
x east (up the stream), z south (toward the stream and the one who looks at it); y 0 the pool below the falls. Levels: BED the stream above
the falls, F1 the living floor, F2 and F3 those over it, F4 the roof."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FLAT, at, op, plant, r4, tiles, wall_at
from monument import Site, box
from savoye import Slopes

BED, F1, F2, F3, F4, SLAB = 6.0, 9.7, 12.45, 15.2, 17.75, .45
LAND = F1 - .15                                             # the drive, a step below the living floor
X, N, S1, S2 = 7.3, -5.6, 6.0, 1.2                          # the house: half across; its back; the living room's front; the front of the rooms over it
RISE = (F2 - F1) / 15
UP1, UP2 = (-2.9, -5.45, 1.02, -4.5), (-2.62, -4.4, 1.3, -3.5)   # the stairs' wells in the second floor and the third
HATCH = (2.6, 3.4, 6.4, 4.6)
CHIMNEY = (-8.0, -4.8, -5.4, -1.6)
QUARTER = math.pi / 2


def across(r, **kw): return box(r4(r[2] - r[0]), r4(r[3] - r[1]), kw.pop("h"), [at((r[0] + r[2]) / 2, kw.pop("y"), (r[1] + r[3]) / 2)], **kw)


# ---- the glen --------------------------------------------------------------------------------------------------------------------------
def ragged(a, b, seed, step=2.6, deep=.55):
    """a ledge's edge from a to b: blocks broken off square, a little in, a little out"""
    L = math.dist(a, b); n = max(2, round(L / step)); u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); out = [a]
    for k in range(1, n):
        s = L * k / n; d = deep * math.sin(seed * 2.3 + k * 1.9) * (1 if k % 2 else .4)
        out.append((r4(a[0] + u[0] * s - u[1] * d), r4(a[1] + u[1] * s + u[0] * d)))
    return [*out, b]


def ledges(A, name, courses, about=None, **kw):
    """beds of sandstone one on another: (foot, top, outline), each a slab with an edge of its own"""
    for k, (y0, y1, pts) in enumerate(courses): A(f"{name} {k + 1}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in pts]}, "height": r4(y1 - y0), "at": [at(0, y0, 0)], "walked": True, "railing": False, "kind": "rock", **kw}, about=about if not k else None)


W, E_, NORTH, SOUTH, FALL = -30.0, 26.0, -20.0, 26.0, -5.0
def lip_x(z, k): return FALL + .1 * (z - 1) - (.9 if k < 2 else 0)   # the lip of the falls: two ledges, the lower one out
def path_x(y): return -15.0 + y / .172 * .32                # where the path up the south bank is at this height


def glen(A):
    A("forest floor", box(E_ - W + 14, SOUTH - NORTH + 14, .3, [at((W + E_) / 2, -.3, (NORTH + SOUTH) / 2)], walked=True))
    n = 6; courses = []
    for k in range(n):   # the bank the house stands on: every bed a step further back
        y0, y1 = LAND * k / n, LAND * (k + 1) / n; z = 2.6 - .38 * k; west = -20.5 + 1.75 * k
        courses.append((y0, y1, [(E_, NORTH), (W + 4 + 1.5 * k, NORTH), *ragged((west, NORTH + 6 + k), (-9.4 + .2 * k, -4.6 - .1 * k), k)[0:], *ragged((-8.4 + .1 * k, z - 1.6), (E_, z), k + 3)]))
    ledges(A, "north bank", courses, "THE BANK, beds of Pottsville sandstone: the house's floors take up their lines")
    lip = [(k, r4(BED * k / 4), r4(BED * (k + 1) / 4 - (.12 if k == 3 else 0))) for k in range(4)]
    ledges(A, "stream bed", [(y0, y1, [(E_, 1.0), (E_, 16.0), *ragged((lip_x(16.0, k), 16.0), (lip_x(1.0, k), 1.0), k + 7, 2.2, .12)]) for k, y0, y1 in lip], "the ledges the stream comes down over")
    ledges(A, "south bank", [(LAND * k / n, LAND * (k + 1) / n, [(E_, 14.6 + .3 * k), (E_, SOUTH), (path_x(LAND * (k + 1) / n) + .3, SOUTH), *ragged((path_x(LAND * (k + 1) / n) + .3, 18.2), (max(FALL + 3.4, path_x(LAND * (k + 1) / n) + 1.6), 14.6 + .3 * k), k + 11)]) for k in range(n)])
    ledges(A, "cliff", [(LAND, LAND + 2.6, [(E_, NORTH), (-15.5, NORTH), *ragged((-14.0, -11.6), (E_, -11.6), 5)]), (LAND + 2.6, LAND + 4.4, [(E_, NORTH), (-13.5, NORTH), *ragged((-12.0, -13.4), (E_, -13.4), 6)])], "the cliff behind, tied to the house by the drive's beams", walked=False, flatRoof=True)
    A("stream", {"type": "prism", "plan": {"points": [[E_, 2.2], [E_, 14.9], [-3.0, 15.4], [FALL - .55, 1.9]]}, "height": .1, "at": [at(0, BED - .12 + .02, 0)], "railing": False}, about="BEAR RUN")
    falls = Slopes(); y = BED; z0, z1 = 2.6, 13.4; m = 9
    for k in range(m):   # strands of water, each springing a little out from the ledge
        a, b = z0 + (z1 - z0) * (k + .06) / m, z0 + (z1 - z0) * (k + .94) / m; x = lip_x((a + b) / 2, 3) - .1; q = .22 + .1 * math.sin(k * 2.1)
        for x0, x1, y0, y1 in ((x - q, x + .9, y - .14, y - .02), (x - q - .12, x - q + .06, BED / 2, y - .04), (x - q - .95, x - q + .1, BED / 2 - .08, BED / 2 + .1), (x - q - 1.08, x - q - .9, -.02, BED / 2 + .06)): falls.add(x0, x1, a, b, y1, y1, None, y0)
    A("falls", falls.part(), about="THE FALLS, some 6 m in two leaps")
    A("pool", {"type": "prism", "plan": {"points": [[-26, 5], [-22, .5], [-13, -1.4], [FALL - .6, 1.4], [FALL + 1.2, 15.6], [-9, 16.6], [-19, 15.4], [-25, 11]]}, "height": .06, "at": [at(0, 0, 0)], "railing": False})
    steps = Slopes(); m = round(LAND / .172)
    for k in range(m): x = -15.0 + .32 * k; steps.add(x, x + .34, 19.6, 21.2, LAND * (k + 1) / m, LAND * (k + 1) / m, None, max(0, LAND * (k + 1) / m - 1.7))
    A("glen path", steps.part(walked=True), about="the path from the drive down to the place it is always painted from")
    b = 3.4; A("bridge", box(b, 19.2, .5, [at(17.0, LAND - .48, 8.2)], walked=True), about="the bridge the drive crosses the stream by"); A("bridge parapets", box(.3, 17.6, .95, [at(17.0 + s * (b / 2 - .15), LAND, 8.2) for s in (-1, 1)]))
    rocks = [(-13.6, 7.8, 1.1), (-17.2, 4.2, .8), (-12.0, 12.2, .7), (-19.4, 11.0, 1.2), (-10.4, 3.4, .9)]
    A("boulders", {"type": "loft", "axis": "y", "sides": 7, "smooth": 1, "sections": [{"s": s, "u": 0, "v": 0, "a": a, "b": c, "n": 2.6} for s, a, c in ((-.1, .8, .6), (.35, 1.0, .8), (.7, .7, .55), (.85, .2, .15))], "at": [at(x, 0, z, x) for x, z, _ in rocks], "kind": "rock"})


# ---- the house -------------------------------------------------------------------------------------------------------------------------
def trays(A, D):
    """THE TRAYS: each floor a slab with its parapet in one piece, round at both edges"""
    hole = [HATCH]
    D.slabs("living floor", tiles(-X, N, X, S1, hole), F1 - SLAB, SLAB, walked=True); D.slabs("terrace floors", [(-13.5, -.5, -X, 5.2), (X, .8, 12.5, S1)], F1 - SLAB, SLAB, walked=True)
    D.slabs("second floor", tiles(-X, N, X, S1, [UP1]), F2 - SLAB, SLAB, walked=True); D.slabs("second terraces", [(-3.5, S1, 4.5, 8.4), (-12.3, -4.5, -X, .8)], F2 - SLAB, SLAB, walked=True)
    D.slabs("third floor", tiles(-X, N, X, S2, [UP2]), F3 - SLAB, SLAB, walked=True); D.slabs("third terrace", [(-5.0, S2, 3.0, 2.7)], F3 - SLAB, SLAB, walked=True)
    h, t, r = SLAB + .78, .24, .07; edge = [[-t / 2 + r, 0], [-t / 2, r], [-t / 2, h - r], [-t / 2 + r, h], [t / 2 - r, h], [t / 2, h - r], [t / 2, r], [t / 2 - r, 0]]; o = t / 2 - .02
    lines = {"living parapet": (F1, [(-X, -.5 - o), (-13.5 - o, -.5 - o), (-13.5 - o, 5.2 + o), (-X - o, 5.2 + o), (-X - o, S1 + o), (12.5 + o, S1 + o), (12.5 + o, .8 - o), (X, .8 - o)]),
             "second parapet": (F2, [(-X - o, S2), (-X - o, S1 + o), (-3.5 - o, S1 + o), (-3.5 - o, 8.4 + o), (4.5 + o, 8.4 + o), (4.5 + o, S1 + o), (X + o, S1 + o), (X + o, S2)]),
             "west parapet": (F2, [(-X, -4.5 - o), (-12.3 - o, -4.5 - o), (-12.3 - o, .8 + o), (-X, .8 + o)]),
             "third parapet": (F3, [(-X - o, -1.0), (-X - o, S2 + o), (-5.0 - o, S2 + o), (-5.0 - o, 2.7 + o), (3.0 + o, 2.7 + o), (3.0 + o, S2 + o), (X + o, S2 + o), (X + o, N - o), (1.6, N - o)])}
    for nm, (y, p) in lines.items(): A(nm, {"type": "sweep", "profile": edge, "path": [[r4(x), r4(y - SLAB - .02), r4(z)] for x, z in p], "sharp": True, "step": 99, "caps": True}, about=trays.__doc__ if nm == "living parapet" else None)
    A("kitchen roof", across((-X - .5, -9.7, -1.0, N - .02), y=F2 - SLAB, h=.4)); A("entry roof", across((2.0, -8.6, X + .4, N - .02), y=F2 - SLAB, h=.3))
    piers = Slopes()
    for x in (-5.6, -1.87, 1.87, 5.6): piers.add(x - .3, x + .3, -.6, 1.9, F1 - SLAB + .02, F1 - SLAB + .02, None, 6.6); piers.add(x - .28, x + .28, 1.88, 3.0, F1 - SLAB + .01, F1 - SLAB + .01, .3)
    A("bolsters", piers.part(), about="THE FOUR PIERS on the ledge that hold the living room out over the stream")


def masonry(A):
    A("chimney", across(CHIMNEY, y=LAND - 3.2, h=r4(F4 + 2.3 - LAND + 3.2)), about="THE CHIMNEY, the stone mass everything is held by")
    A("hearth", across((CHIMNEY[2] - .02, -4.2, CHIMNEY[2] + .03, -2.1), y=F1 + .1, h=1.45)); A("hearth rock", {"type": "loft", "axis": "y", "sides": 9, "smooth": 1, "sections": [{"s": s, "u": 0, "v": 0, "a": a, "b": b, "n": 2.6} for s, a, b in ((-.1, .8, 1.3), (.14, .75, 1.2), (.24, .5, .9))], "at": [at(CHIMNEY[2] + .6, F1, -3.1)], "kind": "rock"}, about="the glen's own boulder, left where it lay and coming up through the floor as the hearth")
    q = [math.pi * k / 8 for k in range(9)]; A("kettle arm", box(.5, .05, .06, [at(CHIMNEY[2] + .2, F1 + 1.53, -4.5)])); A("kettle", {"type": "loft", "axis": "y", "sides": 16, "smooth": 2, "sections": [{"s": r4(.3 - .3 * math.cos(a)), "u": 0, "v": 0, "a": r4(max(.03, .3 * math.sin(a))), "b": r4(max(.03, .3 * math.sin(a))), "n": 2} for a in q], "at": [at(CHIMNEY[2] + .35, F1 + .95, -4.5)]}, about="the red kettle for mulled wine; it swings over the fire")


def wall(A, nm, a, b, y, top, openings=(), t=.4, glass=False, about=None):
    """a wall between two points along x or z; `openings` (where along x or z, width, sill, head, glazed)"""
    along = abs(b[0] - a[0]) > abs(b[1] - a[1]); i = 0 if along else 1; m = (a[i] + b[i]) / 2; L = abs(b[i] - a[i]); s = 1 if along else -1
    A(nm, {"type": "wall", "width": r4(L), "height": r4(top - y), "thickness": t, "glass": glass, "openings": [op(s * (u - m) + L / 2, w, lo, hi, FLAT, glass=g) for u, w, lo, hi, g in openings], "at": [wall_at(m if along else a[0], y, a[1] if along else m, 0 if along else QUARTER, t)]}, about=about)


def panes(a, b, h, doors=(), sill=.08, wide=1.2):
    """a glass front from a to b: panes between bars, a way out at each of `doors`"""
    cuts = sorted([a, b, *(d + e * .5 for d in doors for e in (-1, 1))]); out = [(d, .94, 0, 2.1, False) for d in doors]
    for p, q in zip(cuts, cuts[1:]):
        if q - p < .3 or any(abs((p + q) / 2 - d) < .1 for d in doors): continue
        n = max(1, round((q - p) / wide)); w = (q - p) / n; out += [(p + w * (k + .5), w - .07, sill, h - .08, True) for k in range(n)]
    return out


def storeys(A):
    top = [None, F2 - SLAB, F3 - SLAB, F4]; h1, h2, h3 = top[1] - F1, top[2] - F2, top[3] - F3
    way = lambda u: (u, .95, 0, 2.1, False); light = lambda u, w=1.4: (u, w, 1.0, 2.0, True)
    glass = lambda nm, a, b, y, tp, ps, **kw: wall(A, nm, a, b, y, tp, ps, .1, True, **kw)
    # the living floor
    glass("living front", (-X, S1 - .1), (X, S1 - .1), F1, top[1], panes(-X + .1, X - .1, h1, sill=.72), about="the living room's long window over the water")
    glass("living west", (-X, .6), (-X, S1), F1, top[1], panes(.7, S1 - .2, h1, [3.0])); glass("living east", (X, 1.0), (X, S1), F1, top[1], panes(1.1, S1 - .2, h1, [2.4]))
    wall(A, "west stone", (-X + .15, N), (-X + .15, .6), F1, top[1]); wall(A, "east stone", (X - .15, N), (X - .15, 1.0), F1, top[1], [light(-3.0, 1.2)]); wall(A, "back stone", (-X, N + .1), (X, N + .1), F1, top[1], [way(-4.4), way(4.6)], about="the door is hidden at the back, narrow and low")
    wall(A, "kitchen stone", (-X, -9.2), (-1.5, -9.2), F1, top[1], [light(-4.4, 2.6)]); wall(A, "kitchen stone west", (-X + .2, -9.2), (-X + .2, N), F1, top[1], [light(-7.4, 1.6)]); wall(A, "kitchen stone east", (-1.7, -9.2), (-1.7, N), F1, top[1], [way(-7.4)])
    A("kitchen floor", across((-X, -9.4, -1.5, N), y=LAND - .1, h=r4(F1 - LAND + .1), walked=True)); A("entry floor", across((3.2, -7.2, 6.0, N), y=LAND - .1, h=r4(F1 - LAND + .02), walked=True)); A("entry posts", box(.6, .6, r4(top[1] - LAND + .02), [at(2.5, LAND - .02, -8.1), at(X - .1, LAND - .02, -8.1)]))
    # the rooms over it
    glass("second front", (-X, S2), (X, S2), F2, top[2], panes(-X + .1, X - .1, h2, [-5.0, .8, 5.4])); glass("second west", (-X, -1.5), (-X, S2), F2, top[2], panes(-1.4, S2 - .1, h2, [-.2], wide=.9))
    wall(A, "second west stone", (-X + .15, N), (-X + .15, -1.5), F2, top[2]); wall(A, "second east stone", (X - .15, N), (X - .15, S2), F2, top[2], [light(-.4)]); wall(A, "second back", (-X, N + .1), (X, N + .1), F2, top[2], [light(3.4), light(5.6)])
    inner = lambda nm, a, b, y, tp, ways: wall(A, nm, a, b, y, tp, [way(u) for u in ways], .12)
    inner("second passage", (CHIMNEY[2], -2.35), (X - .3, -2.35), F2, top[2], [-3.6, 1.2, 5.0]); inner("second party west", (-1.5, -2.3), (-1.5, S2 - .1), F2, top[2], []); inner("second party east", (3.4, -2.3), (3.4, S2 - .1), F2, top[2], [])
    # the study under the roof
    glass("third front", (-X, -1.0), (1.5, -1.0), F3, top[3], panes(-X + .1, 1.4, h3, [-2.2])); wall(A, "third west stone", (-X + .15, N), (-X + .15, -1.0), F3, top[3]); wall(A, "third east stone", (1.6, N), (1.6, -1.0), F3, top[3], [way(-1.9)]); wall(A, "third back", (-X, N + .1), (1.8, N + .1), F3, top[3], [light(-4.6, 1.2), light(0)])
    A("roof", across((-X - .9, N - .7, 2.3, -.2), y=F4 - .02, h=.42)); beams = 6; A("trellis", box(.28, 6.4, .34, [at(1.6 + 1.15 * k, F2 - SLAB - .36, -8.7) for k in range(beams)]), about="beams over the drive from the house to the cliff")


def stairs(A):
    n = 15; run = .28; tread = lambda m, x, z0, z1, y, d=.12: m.add(x, x + run + .02, z0, z1, y, y, d); st = Slopes()
    for k in range(n - 1): tread(st, UP1[0] + run * k, UP1[1], UP1[3], F1 + RISE * (k + 1)); tread(st, UP2[2] - run * (k + 1) - .02, UP2[1], UP2[3], F2 + RISE * (k + 1))
    A("stairs", st.part(walked=True), about="stone treads built into the wall")
    m, run2 = 20, .27; rise = (F1 - BED - .15) / m; water = Slopes()
    for k in range(m - 1): x = HATCH[2] - run2 * (k + 1); water.add(x, x + run2 + .02, HATCH[1] + .05, HATCH[3] - .05, F1 - rise * (k + 1), F1 - rise * (k + 1), .1)
    foot = HATCH[2] - run2 * (m - 1); hang = Slopes(); down = lambda x: F1 - (HATCH[2] - x) / run2 * rise - .12
    for z in (HATCH[1] + .02, HATCH[3] - .02):
        for x in (5.2, 4.1, 3.0): hang.add(x - .03, x + .03, z - .03, z + .03, F1 - .06 if x > HATCH[0] else F1 - SLAB + .02, F1 - .06, None, down(x))
        for x in (foot + .3, foot + 1.3, foot - 1.3): hang.add(x - .03, x + .03, z - .03, z + .03, F1 - SLAB + .02, F1 - SLAB + .02, None, max(BED + .1, down(x)))
    A("stair hangers", hang.part(), about="the straps it hangs by"); A("stream landing", across((foot - 1.5, HATCH[1] - .1, foot + .02, HATCH[3] + .1), y=BED - .14, h=.29, walked=True))
    A("stair to the stream", water.part(walked=True), about="THE HATCH: a stair hangs from the living room and stops just over the water")
    edge = lambda r: {"n": (r[0], r[1], r[2], r[1]), "s": (r[0], r[3], r[2], r[3]), "w": (r[0], r[1], r[0], r[3]), "e": (r[2], r[1], r[2], r[3])}
    for nm, r, y, sides in (("hatch guard", HATCH, F1, "nsw"), ("second guard", UP1, F2, "w"), ("third guard", UP2, F3, "nse")):
        A(nm, {"type": "bars", "w": .05, "paths": [p for a, b, c, d in map(edge(r).get, sides) for p in ([[a, y, b], [a, y + .9, b], [c, y + .9, d], [c, y, d]], *([[a, y + v, b], [c, y + v, d]] for v in (.3, .6)))]})


def trees(A, D):
    """the glen's own woods: hemlock and maple by the pool, broad crowns up on the banks"""
    stand = {"hemlock": [(-25, -8), (-27, 21), (-31, 4)], "maple": [(-22, 23), (-31, -14)]}
    for k, (nm, P) in enumerate(stand.items()): A(nm + "s", {"type": "marker", "role": "plant", "at": [at(x, 0, z) for x, z in P], "data": {"kind": "tree", "species": nm, "seed": 91 + k, "height": 13 - 2 * k}}, about=trees.__doc__ if not k else None)
    plant(D, "broadleaf", [(x, LAND, z) for x, z in ((10.6, -9.6), (22.4, -5.6), (22.0, 19.0), (12.4, 20.4), (7.6, 24.0))])


def furnish(A):
    things = [("sofa", -3.6, 5.0, math.pi, F1), ("sofa", .4, 5.0, math.pi, F1), ("coffee-table", -1.6, 3.4, 0, F1), ("armchair", -5.4, 1.0, QUARTER, F1), ("dining-table", 3.4, -2.6, 0, F1), ("bookshelf", 1.6, -5.0, 0, F1),
              ("bed", -2.6, -.3, 0, F2), ("bed", 1.0, -.6, 0, F2), ("bed", 5.6, -.6, 0, F2), ("wardrobe", 6.0, -5.0, 0, F2), ("desk", -5.0, -5.0, 0, F3), ("bed", -4.2, -2.3, QUARTER, F3)]
    A("kitchen run", box(4.0, .6, .9, [at(-4.6, F1, -8.65)])); A("window seat", box(6.0, .5, .4, [at(-1.6, F1, 5.55)]))
    for k, (nm, x, z, yaw, y) in enumerate(things): A(f"{nm} {k}", {"type": "item", "item": f"items/modern/furniture/{nm}", "at": [at(x, y, z, yaw)], "seed": 21 + k})


def fallingwater():
    S = Site("fallingwater", "Fallingwater"); D, A = S.D, S.D.add
    glen(A); trays(A, D); masonry(A); storeys(A); stairs(A); furnish(A); trees(A, D)
    A("living room", {"type": "interior", "plan": {"rect": [14.2, 11.2]}, "height": 2.3, "at": [at(0, F1, .2)]}); A("bedrooms", {"type": "interior", "plan": {"rect": [14.2, 6.4]}, "height": 2.3, "at": [at(0, F2, -2.2)]}); A("study", {"type": "interior", "plan": {"rect": [8.4, 4.4]}, "height": 2.5, "at": [at(-2.9, F3, -3.3)]})
    tint = lambda c, a, names, pat="plaster": {"parts": names, "color": c, "accent": a, "pat": pat, "moss": False}
    red = ["living front", "living west", "living east", "second front", "second west", "third front", "kettle", "kettle arm", "stair hangers", "hatch guard", "second guard", "third guard"]
    floors = [k for k in D.parts if k.split(" ")[-1] in ("floor", "floors", "terrace", "terraces") or " floor " in k or " terraces " in k]
    water = {"pattern": "materials/harbour water"}
    S.write("FALLINGWATER, Mill Run, Pennsylvania (1936-39, Frank Lloyd Wright, a weekend house for the Kaufmanns; +z the stream): TRAYS of ochre concrete held out one over another above the falls of Bear Run from a chimney and walls of the glen's own sandstone. Walked: over the bridge to the door at the back, up two stairs to a terrace on every floor, by the hatch in the living room down to the water, along the path to the pool below. "
            "KNOWN: four piers, the living room held 4.6 m out over the stream, falls of some 6 m, a terrace to every storey. ESTIMATED: every plan and level. LEFT OUT: the guest house up the hill, the forest. (code/tools/archgen/fallingwater.py)",
            [{"parts": ["forest floor"], "pattern": "materials/grass"}, {"parts": ["falls"], "color": "#dfe8e8", "accent": "#b9cccf", "pat": "plain", "moss": False}, {"parts": ["stream", "pool"], **water}, {"parts": [k for k in D.parts if k.split(" ")[0] in ("north", "south")], "surface": "floor", "pattern": "materials/grass"}, {"parts": [k for k in D.parts if k.split(" ")[0] in ("north", "south", "stream", "cliff", "boulders", "hearth") and k not in ("stream", "hearth", "stream landing")] + ["glen path"], "pattern": "stone/rock face", "palette": "sandstone-grey"},
             tint("#7d2f22", "#5f2219", red, "metal"), tint("#1f1b19", "#151211", ["hearth"]),
             {"parts": floors, "surface": "ceiling", "color": "#e6d2ae", "accent": "#d8c29a", "pat": "plaster"}, {"parts": floors + ["stairs", "bridge", "stair to the stream", "stream landing"], "surface": "floor", "pattern": "floors/flagstones", "palette": "sandstone-grey"},
             {"parts": [k for k in D.parts if "stone" in k or k in ("chimney", "second back", "third back", "entry posts")], "pattern": "stone/rubble long", "palette": "sandstone"},
             tint("#4d5f35", "#3a4a28", ["broadleaf crowns"]), {"parts": ["broadleaf trunks"], "color": "#5a4a3a", "accent": "#43362a", "pat": "wood"},
             {"color": "#e3c99c", "accent": "#d2b585", "pat": "plaster", "_about": "ochre concrete"}],
            {"color": "#e3c99c", "accent": "#d2b585", "pat": "plaster"}, era="1931-today", region="United States", glazed=True, facts={"cantilever": {"value": 4.6, "src": "searched 2026-12-29"}, "falls": {"value": 6.1, "src": "searched 2026-12-29"}})


if __name__ == "__main__": fallingwater()
