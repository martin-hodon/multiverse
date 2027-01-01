# THE EIFFEL TOWER, Paris (1887-89, Gustave Eiffel; Koechlin and Nouguier the structure, Sauvestre the arches): wrought iron, 300m to
# its top and 330m with today's mast, on a square of 125m. Four LEGS, each a square lattice box 25m across at its foot, lean in on a
# curve set by the wind -- the outer edges nearly exponential -- to merge above the second floor in one SHAFT; three floors (57.6, 115.7
# and 276m); four ARCHES, ornament that carries nothing, under the first floor's girders; the lantern on top.
#   Every member is a `truss` or `bars` part (code/js/arch/truss.js): real tubes with the sky between them, far cheaper than carved stone.
#   The lattice comes at two scales: the legs' great diagonals, and the fine lattice of the chords themselves.
#   Outer edge and inner edge are one table each of half-widths against height (Wo, Wi); everything leaning is set from them.
#   Symmetric about both axes: x and z are the same. Numbers are worked here and written as numbers.
import math, bisect
from kit import parts_build, write_json
parts, build, add = parts_build()
r3 = lambda v: round(v, 3)
pt = lambda p: [r3(p[0]), r3(p[1]), r3(p[2])]
TOP1, TOP2, TOP3 = 57.6, 115.7, 276.0            # the three floors
MERGE = 180.0                                    # where the legs have come together

def table(rows):
    """a smooth curve through (y, half-width) rows: a cubic through each span, its slopes the neighbours' (Catmull-Rom on uneven knots)"""
    ys = [r[0] for r in rows]; vs = [r[1] for r in rows]; n = len(ys)
    d = [(vs[min(i + 1, n - 1)] - vs[max(i - 1, 0)]) / (ys[min(i + 1, n - 1)] - ys[max(i - 1, 0)]) for i in range(n)]
    def f(y):
        i = max(0, min(n - 2, bisect.bisect_right(ys, y) - 1)); h = ys[i + 1] - ys[i]; t = (y - ys[i]) / h
        return ((2 * t**3 - 3 * t**2 + 1) * vs[i] + (t**3 - 2 * t**2 + t) * h * d[i] + (-2 * t**3 + 3 * t**2) * vs[i + 1] + (t**3 - t**2) * h * d[i + 1])
    return f
Wo = table([(0, 62.5), (28, 47.5), (57.6, 34.5), (86, 26.0), (115.7, 20.0), (150, 14.6), (195, 9.8), (240, 7.0), (276, 5.6), (300, 3.8)])
Wi = table([(0, 37.1), (28, 25.4), (57.6, 16.5), (86, 10.2), (115.7, 5.6), (150, 2.5), (180, .7), (200, .7)])

def turned(p, k):
    """a point on the +z side turned k quarters round the axis"""
    x, y, z = p
    for _ in range(k % 4): x, z = z, -x
    return [x, y, z]
def four(lines): return [turned(p, k) for k in range(4) for p in lines]

# ---- the masonry feet -----------------------------------------------------------------------------------------------------
FOOT = 2.4
fc = (Wo(0) + Wi(0)) / 2; fw = Wo(0) - Wi(0) + 2.0
add("feet", {"type": "prism", "plan": {"rect": [r3(fw), r3(fw)]}, "height": FOOT,
             "at": [[r3(sx * fc), 0, r3(sz * fc), 0] for sx in (-1, 1) for sz in (-1, 1)],
             "_about": "the masonry pedestal under each leg, 27m square"})

# ---- the legs -------------------------------------------------------------------------------------------------------------
# heights of the panels: each about 0.42 of the leg's width at that height, the floors landing on a station
def stops(y0, y1, share, fixed=()):
    out, y = [y0], y0
    while y < y1 - 1e-6:
        step = max(3.2, share * (Wo(y) - Wi(y) if y < MERGE else 2 * Wo(y)))
        n = y + step
        for f in fixed:
            if y < f - 1.5 and n > f - 1.5: n = f
        out.append(min(n, y1)); y = out[-1]
        if y1 - y < 1.5: out[-1] = y1; y = y1
    return out
def leg_section(y, sx, sz):
    a, b = Wi(y), Wo(y)
    return [[sx * a, y, sz * a], [sx * b, y, sz * a], [sx * b, y, sz * b], [sx * a, y, sz * b]]
YS = stops(FOOT, MERGE, .42, (TOP1, TOP2))
LOW = [y for y in YS if y <= TOP1]; MID = [y for y in YS if TOP1 <= y <= TOP2]; UP = [y for y in YS if y >= TOP2]
for nm, ys, ch, br in (("lower", LOW, [2.0, 1.5], .62), ("middle", MID, [1.5, 1.15], .5), ("upper", UP, [1.15, .9], .4)):
    add(f"{nm} legs", {"type": "truss", "bracing": "x", "chord": ch, "strut": br, "brace": br, "caps": False,
                       "stations": [[pt(p) for p in leg_section(y, 1, 1)] for y in ys],
                       "at": [[0, 0, 0, 0], [0, 0, 0, math.pi / 2], [0, 0, 0, math.pi], [0, 0, 0, -math.pi / 2]],
                       **({"_about": "one leg's great lattice, turned to its four corners: a square box of four chords, a strut and two crossing diagonals to a face"} if nm == "lower" else {})})

# THE FINE LATTICE, the second scale: a thin zigzag on the outward faces of each leg, panels a quarter of the great ones
def fine(ys, w):
    lines = []
    for sf, (A, B, C, D) in enumerate((((1, 0), (1, 1), (0, 1), (0, 0)),)):
        pass
    seq = []
    for y0, y1 in zip(ys, ys[1:]):
        for k in range(4): seq.append(y0 + (y1 - y0) * k / 4)
    seq.append(ys[-1])
    for f0, f1 in ((0, 1), (1, 2), (2, 3), (3, 0)):        # a face of the section at each pair of corners: a grid of parallel ribs and a zigzag
        for j in (.25, .5, .75):
            prev = None
            for i, y in enumerate(seq):
                S = leg_section(y, 1, 1); a, b = S[f0], S[f1]
                q = [a[c] + (b[c] - a[c]) * j for c in range(3)]
                if prev: lines.append(pt(prev) + pt(q))
                prev = q
    return lines
lower_fine = fine(LOW, .22) + fine(MID, .2)
add("leg ribs", {"type": "bars", "w": .24, "lines": lower_fine, "caps": False,
                 "at": [[0, 0, 0, 0], [0, 0, 0, math.pi / 2], [0, 0, 0, math.pi], [0, 0, 0, -math.pi / 2]],
                 "_about": "the fine lattice's ribs up each leg's faces, three to a face, so that from afar the leg's great diagonals have a screen of iron behind them"})

# ---- the shaft ------------------------------------------------------------------------------------------------------------
SH = stops(MERGE, TOP3, .34)
def shaft_section(y):
    b = Wo(y)
    return [[-b, y, -b], [b, y, -b], [b, y, b], [-b, y, b]]
add("shaft", {"type": "truss", "bracing": "x", "chord": [.95, .55], "strut": .32, "brace": .3, "caps": False,
              "stations": [[pt(p) for p in shaft_section(y)] for y in SH],
              "_about": "the four legs become one square lattice shaft, thinning to the third floor"})
# (the legs' tips are joined to the shaft's corners by the upper legs' last station, the outer corners being the shaft's)

# the lift's guides up the middle, second floor to third (the 1889 Edoux lift ran in the shaft), outside its car's shaft
add("lift guides", {"type": "bars", "w": .3, "caps": False, "lines": [[r3(sx * 1.4), TOP2, r3(sz * 1.5), r3(sx * 1.4), TOP3, r3(sz * 1.5)] for sx in (-1, 1) for sz in (-1, 1)],
                    "_about": "the lift's guides up the shaft's middle"})

# ---- the arches: on the plane of the outer faces, leg to leg under the first floor --------------------------------------
GIRD0, GIRD1 = 47.5, TOP1 - .3                   # the first floor's girders, deep bands of lattice between the legs
SP, CROWN, SPRING = 34.0, 39.5, 6.0              # the arch's half span, its crown (the top of the intrados 39m up), where it springs off the legs
DEPTH = 2.6                                      # the arch's rib, intrados to extrados
def plane(x, y): return [x, y, Wo(y)]            # a point on the +z outer face
def arch_at(t, d=0):
    a = math.pi * t
    return plane((SP + d) * -math.cos(a), SPRING + (CROWN - SPRING + d) * math.sin(a))
NARCH = 22
st = [[arch_at(i / NARCH), arch_at(i / NARCH, DEPTH)] for i in range(NARCH + 1)]
arch_st = [[pt(p) for p in s] for s in st]
ARCH_TURN = [[0, 0, 0, 0], [0, 0, 0, math.pi / 2], [0, 0, 0, math.pi], [0, 0, 0, -math.pi / 2]]
add("arches", {"type": "truss", "bracing": "n", "chord": .75, "strut": .3, "brace": .3, "stations": arch_st, "caps": False, "at": ARCH_TURN,
               "_about": "Sauvestre's arch, 68m across and to 39.5m, a lattice rib along the tower's outer face: it carries nothing and is the tower's face"})
# the spandrels: verticals from the arch's back up to the girder, and a ring in each
sp = []
for i in range(1, NARCH):
    if i % 2: continue
    a = arch_at(i / NARCH, DEPTH)
    if a[1] < GIRD0 - 2:
        sp.append(pt(a) + pt(plane(a[0], GIRD0)))
for x, r, y in ((-22.0, 3.0, 40.0), (-12.0, 2.4, 43.0), (12.0, 2.4, 43.0), (22.0, 3.0, 40.0)):
    q = [plane(x + r * math.cos(k * math.pi / 6), y + r * math.sin(k * math.pi / 6)) for k in range(13)]
    sp += [pt(q[k]) + pt(q[k + 1]) for k in range(12)]
add("spandrels", {"type": "bars", "w": .28, "caps": False, "lines": sp, "at": ARCH_TURN, "_about": "uprights from the arch's back to the girder, and iron rings in the spandrels"})

# ---- the first floor's girders -------------------------------------------------------------------------------------------
def girder(y0, y1, half, n, w, w2, plane_):
    """a flat lattice girder across a side (x -half .. half), its depth y0..y1 on the given plane"""
    return {"type": "truss", "bracing": "x", "chord": w, "strut": w2, "brace": w2, "caps": False,
            "stations": [[pt(plane_(-half + 2 * half * i / n, y0)), pt(plane_(-half + 2 * half * i / n, y1))] for i in range(n + 1)], "at": ARCH_TURN}
add("first floor girders", {**girder(GIRD0, GIRD1, Wo(52), 12, .8, .36, plane), "_about": "the great girders that hold the legs together at the first floor, 10m deep, on the outer faces"})
add("first floor inner girders", {**girder(GIRD0, GIRD1, Wi(52), 6, .6, .3, lambda x, y: [x, y, Wi(y)]), "_about": "...and between the legs' inner faces"})
# the arcade along the first floor's cornice: little round arches between two rails
ARC_N = 26
half = Wo(TOP1) + .2
arcade = []
for i in range(ARC_N):
    x0 = -half + 2 * half * i / ARC_N; w_ = 2 * half / ARC_N; R = w_ / 2 * .86; cx = x0 + w_ / 2
    y0, ys_ = TOP1 - 4.0, TOP1 - 2.6
    prof = [[cx - R, y0], [cx - R, ys_]] + [[cx - R * math.cos(k * math.pi / 5), ys_ + R * math.sin(k * math.pi / 5)] for k in range(1, 5)] + [[cx + R, ys_], [cx + R, y0]]
    arcade += [pt(plane(*prof[k])) + pt(plane(*prof[k + 1])) for k in range(len(prof) - 1)]
for y in (TOP1 - 4.0, TOP1 - .8):
    arcade.append(pt(plane(-half, y)) + pt(plane(half, y)))
add("first floor arcade", {"type": "bars", "w": .24, "caps": False, "lines": arcade, "at": ARCH_TURN,
                           "_about": "the arcade of little arches under the first floor's gallery, the band the tower's waist is known by"})

# ---- the floors ------------------------------------------------------------------------------------------------------------
def slab(nm, y, t, x0, x1, z0, z1, well=None, about=None):
    """a floor from x0 to x1 and z0 to z1, its top at y; `well` (x0, x1, z0, z1): what comes up through it"""
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    hole = {"well": {"rect": [r3(well[1] - well[0]), r3(well[3] - well[2])], "at": [r3((well[0] + well[1]) / 2 - cx), r3((well[2] + well[3]) / 2 - cz)]}} if well else {}
    add(nm, {"type": "prism", "plan": {"rect": [r3(x1 - x0), r3(z1 - z0)], **hole}, "railing": False, "height": t, "at": [[r3(cx), r3(y - t), r3(cz), 0]], **({"_about": about} if about else {})})
def rail(nm, y, a, h=1.3, every=2.4, w=.09):
    n = max(2, round(2 * a / every)); L = []
    C = [[-a, a], [a, a], [a, -a], [-a, -a]]
    for j in range(4):
        (x0, z0), (x1, z1) = C[j], C[(j + 1) % 4]
        for lev in (h, h * .5):
            L.append([r3(x0), r3(y + lev), r3(z0), r3(x1), r3(y + lev), r3(z1)])
        for i in range(n):
            f = i / n; x, z = x0 + (x1 - x0) * f, z0 + (z1 - z0) * f
            L.append([r3(x), r3(y), r3(z), r3(x), r3(y + h), r3(z)])
    add(nm, {"type": "bars", "w": w, "caps": False, "lines": L})
# ---- the way up: stairs in the south leg as the real ones (674 steps to the second floor), a lift from there, a stair to the deck
SW, LAND, LANE = 1.1, 1.2, 1.15                  # a flight's width, a landing's depth, half between the two lanes
def climb(nm, y0, y1, n, steps, tread, x, z, drift, about):
    """n flights up a leg from y0 to y1, there and back, each `drift` nearer the tower's axis (x and z) than the one before: those that climb
    inwards have the deeper treads, so that both come out on their landings' edges. x, z: the first one's middle and its foot. Gives the last flight's x0, x1, z0, z1"""
    rise = (y1 - y0) / n; back, out = steps * tread + 2 * drift, steps * tread; inw, outw, near, far = [], [], [], []
    for k in range(n):
        cx = x - drift * k + (LANE if k % 2 == 0 else -LANE); nx = x - drift * (k + 1) + (-LANE if k % 2 == 0 else LANE); y = y0 + rise * k
        foot = z - 2 * drift * (k // 2) - (back if k % 2 else 0); end = foot + (out if k % 2 else -back)
        (outw if k % 2 else inw).append([r3(cx + (-SW / 2 if k % 2 else SW / 2)), r3(y), r3(foot), r3(-math.pi / 2 if k % 2 else math.pi / 2)])
        if k < n - 1: (near if k % 2 else far).append([r3((cx + nx) / 2), r3(y + rise), r3(end + (LAND / 2 if k % 2 else -LAND / 2)), 0]); w = abs(nx - cx) + SW
        if k < 2: widths[k] = r3(w)
    # the landings of a side stand in one leaning line: two posts carry them all. Those of the outer side lean in over it,
    # so they stand clear of it (a head's height's lean), a bracket to each landing
    clear = r3(2.1 * 2 * drift / (2 * rise)); lines = []
    corners = lambda w, s, off: [(-w / 2, s * (LAND / 2 + off)), (w / 2 + off, s * (LAND / 2 + off))]
    for places, w, s, off in ((far, widths[0], -1, 0), (near, widths[1], 1, clear)):
        (ax, ay, az, _), (bx, by, bz, _) = places[0], places[-1]; lean = lambda a, b, y: a + (b - a) * (y - ay) / (by - ay)
        lines += [[r3(c) for y in (y0 - .1, y1 - .3) for c in (lean(ax, bx, y) + dx, y, lean(az, bz, y) + dz)] for dx, dz in corners(w, s, off)]
    add(nm + " posts", {"type": "bars", "w": .16, "caps": False, "lines": lines, "_about": "the leaning posts that carry its landings"})
    add(nm + " brackets", {"type": "bars", "w": .12, "caps": False, "at": near, "lines": [[r3(dx), -.2, r3(dz), r3(e * (widths[1] / 2 - .1)), -.2, LAND / 2 - .1] for e, (dx, dz) in zip((-1, 1), corners(widths[1], 1, clear))]})
    for sfx, w, s, places in ((" landings in", widths[0], -1, far), (" landings out", widths[1], 1, near)):
        add(nm + sfx, {"type": "box", "width": w, "length": LAND, "height": .15, "walked": True, "at": [[a, r3(b - .15), c, d] for a, b, c, d in places]})
        h, e = r3(w / 2 - .04), r3(s * (LAND / 2 - .04)); b = r3(-s * LAND / 2)
        add(nm + sfx + " rail", {"type": "bars", "w": .05, "caps": False, "at": places, "lines":
            [[p, q, r, u, q, v] for q in (.5, 1.05) for p, r, u, v in ((-h, b, -h, e), (-h, e, h, e), (h, e, h, b))] + [[p, -.1, r, p, 1.05, r] for p, r in ((-h, b), (-h, e), (0, e), (h, e), (h, b))]})
    for sfx, run, places in ((" in", back / steps, inw), (" out", tread, outw)):
        add(nm + sfx, {"type": "flight", "steps": steps, "run": round(run, 4), "top": round(rise, 4), "width": SW, "landing": 0, "soffit": .2, "at": places, **({"_about": about} if sfx == " in" else {})})
    return cx - SW / 2, cx + SW / 2, foot, end
widths = [0, 0]
mid = lambda y: (Wo(y) + Wi(y)) / 2
def leg_stair(nm, y0, y1, n, steps, tread, dx, about):
    drift = (mid(y0) - mid(y1)) / n; return climb(nm, y0, y1, n, steps, tread, mid(y0) + dx, mid(y0) + steps * tread / 2 + drift, drift, about)
ENTRY = 45.5                                     # (between the ribs of the leg's inner face)
add("entry stair", {"type": "flight", "steps": 16, "run": .28, "top": FOOT + .3, "width": 1.6, "landing": .3, "at": [[r3(ENTRY), 0, r3(fc - fw / 2 - 16 * .28 + .1), r3(-math.pi / 2)]], "_about": "up the south leg's masonry foot, on its inner side, over the leg's lowest strut"})
UP1 = leg_stair("lower stair", FOOT, TOP1, 22, 14, .25, 0, "the STAIRS in the south leg (the real climb is 674 steps to the second floor; here 14 + 308 + 336): flights there and back that lean in with it")
UP2 = leg_stair("upper stair", TOP1, TOP2, 24, 14, .27, -3.5, "...from the first floor on to the second")
opening = lambda f: (f[0] - .12, f[1] + .12, f[2] - .6, f[3])
def guard(nm, y, w):
    """a rail round a stair's opening, but for the side it arrives on (+z)"""
    x0, x1, z0, z1 = map(r3, w); L = [[a, r3(y + h), b, c, r3(y + h), d] for h in (.55, 1.1) for a, b, c, d in ((x0, z1, x0, z0), (x0, z0, x1, z0), (x1, z0, x1, z1))]
    add(nm, {"type": "bars", "w": .07, "caps": False, "lines": L + [[a, r3(y), b, a, r3(y + 1.1), b] for a in (x0, x1) for b in (z0, r3((z0 + z1) / 2), z1)]})
A1 = Wo(TOP1) + 1.0; H1 = 16.2
slab("first floor", TOP1, .5, -A1, A1, H1, A1, opening(UP1), "the first floor, a square ring round its well, 71m across; the stair comes up through it in the south leg")
slab("first floor north", TOP1, .5, -A1, A1, -A1, -H1)
slab("first floor west", TOP1, .5, -A1, -H1, -H1, H1); slab("first floor east", TOP1, .5, H1, A1, -H1, H1)
guard("first floor stair rail", TOP1, opening(UP1))
rail("first floor rail", TOP1, A1 - .1)
rail("first floor well rail", TOP1, H1 + .1)
def pavilion(nm, y, L, D, at, h, about):
    add(nm, {"type": "enclosure", "plan": {"rect": [L, D]}, "thickness": .25, "height": h,
             "tiers": [{"openings": {"every": 2.6, "width": 1.9, "end": 1.0, "sill": .7, "springing": h - .5, "head": {"profile": "flat"}}}], "faces": {"0": [{"at": 0, "width": 2.0, "sill": 0, "springing": h - .6, "head": {"profile": "flat"}}]},
             "at": [[r3(x), y, r3(z), r3(a)] for x, z, a in at], "_about": about})
    add(nm + " roof", {"type": "roof", "form": "hip", "width": D, "length": L, "pitch": 18, "overhang": .5, "at": [[r3(x), y + h, r3(z), r3(a + math.pi / 2)] for x, z, a in at]})
RING1 = (A1 + H1) / 2
pavilion("first floor pavilions", TOP1, 26.0, 7.0, [(0, RING1, 0), (RING1, 0, math.pi / 2), (0, -RING1, math.pi), (-RING1, 0, -math.pi / 2)], 5.5,
         "the four pavilions of the first floor, between the legs")
# the second floor
A2 = Wo(TOP2) + 1.2; H2 = 5.6
GD2 = 4.0
HOIST = (-1.0, 1.0, -1.15, 1.15)                 # the lift's shaft, over its walls
slab("second floor", TOP2, .45, -A2, A2, H2, A2, opening(UP2), "the second floor, 42m across: the stair comes up through it, the lift to the top stands in its middle")
slab("second floor middle", TOP2, .45, -A2, A2, -A2, H2, HOIST)
guard("second floor stair rail", TOP2, opening(UP2))
rail("second floor rail", TOP2, A2 - .1)
add("second floor girders", {**girder(TOP2 - GD2, TOP2 - .3, Wo(TOP2 - 2), 8, .55, .24, plane), "_about": "its girders, on the outer faces"})
RING2 = (A2 + H2) / 2
pavilion("second floor pavilions", TOP2, 7.0, 6.0, [(0, RING2, 0), (RING2, 0, math.pi / 2), (0, -RING2, math.pi), (-RING2, 0, -math.pi / 2)], 4.0,
         "the small pavilions of the second floor, between the legs' heads: a way past them on both sides")
# the third floor: a closed glazed gallery and the open deck on it
A3 = Wo(TOP3) + 2.5
slab("third floor", TOP3, .5, -A3, A3, -A3, A3, HOIST, "the third floor, 16m across")
TW = .15
add("lift shaft", {"type": "enclosure", "plan": {"rect": [HOIST[1] - HOIST[0], r3(HOIST[3] - HOIST[2])]}, "thickness": TW, "height": 3.0, "openings": [],
                   "faces": {"0": [{"at": 0, "width": 1.0, "sill": 0, "springing": 2.3, "head": {"profile": "flat"}, "glass": False}]}, "at": [[0, TOP2, 0, 0], [0, TOP3, 0, 0]],
                   "_about": "the lift's shaft on both its floors, its doors +z"})
add("lift shaft top", {"type": "box", "width": 2.0, "length": 2.3, "height": .15, "at": [[0, TOP2 + 3.0, 0, 0], [0, TOP3 + 3.0, 0, 0]][1:]})
add("lift", {"type": "marker", "role": "elevator", "at": [[0, TOP2, 0, r3(-math.pi / 2)]],
             "data": {"ys": [TOP2, TOP3], "door": 1.15, "wall": TW, "shaft": [-1.0, 1.0, -.85, .85], "speed": 5}, "_about": "the lift from the second floor to the third"})
G3 = 3.2
add("third floor gallery", {"type": "enclosure", "plan": {"rect": [r3(2 * A3 - .6), r3(2 * A3 - .6)]}, "thickness": .2, "height": G3, "interior": True,
                            "tiers": [{"openings": {"every": 1.8, "width": 1.4, "end": .6, "sill": .8, "springing": 2.8, "head": {"profile": "flat"}}}], "at": [[0, TOP3, 0, 0]],
                            "_about": "the glazed gallery all round the third floor"})
D3 = A3 + 1.0
DECK = (5.9, 5.9 + SW, 2.5, -2.5)                  # the stair up to it: x0, x1, its foot, its head
add("deck stair", {"type": "flight", "steps": 20, "run": .25, "top": G3 + .3, "width": SW, "landing": 0, "soffit": .2, "at": [[r3(DECK[1]), TOP3, DECK[2], r3(math.pi / 2)]], "_about": "from the gallery to the open deck"})
slab("third floor deck", TOP3 + G3 + .3, .3, -D3, D3, -D3, D3, (DECK[0] - .1, DECK[1] + .1, DECK[3], DECK[2] - .6), "the open deck over it, overhanging")
_y = r3(TOP3 + G3 + .3); _a, _b, _c = r3(DECK[0] - .1), r3(DECK[1] + .1), r3(DECK[2] - .6)
add("deck stair rail", {"type": "bars", "w": .07, "caps": False, "lines": [[p, r3(_y + h), q, u, r3(_y + h), v] for h in (.55, 1.1) for p, q, u, v in ((_a, DECK[3], _a, _c), (_a, _c, _b, _c), (_b, _c, _b, DECK[3]))]
                        + [[p, _y, q, p, r3(_y + 1.1), q] for p in (_a, _b) for q in (DECK[3], _c)]})
rail("third floor rail", TOP3 + G3 + .3, D3 - .1)
# ---- the crown: four arched ribs from the deck's corners in to the lantern, the lantern, the mast --------------------------
Y0 = TOP3 + G3 + .3; LY = 296.0; LR = 2.6
def crown(t): return LR * .72 + (A3 - .5 - LR * .72) * (1 - t) ** 1.8
CN = 8
add("crown", {"type": "truss", "bracing": "n", "chord": .38, "strut": .16, "brace": .14, "caps": False,
              "stations": [[pt(p) for p in ((-crown(k / CN), Y0 + (LY - Y0) * k / CN, -crown(k / CN)), (crown(k / CN), Y0 + (LY - Y0) * k / CN, -crown(k / CN)),
                                            (crown(k / CN), Y0 + (LY - Y0) * k / CN, crown(k / CN)), (-crown(k / CN), Y0 + (LY - Y0) * k / CN, crown(k / CN)))] for k in range(CN + 1)],
              "_about": "the crown that carries the lantern over the deck: four ribs curving in as the tower's own edges do, braced"})
add("crown room", {"type": "enclosure", "plan": {"rect": [8.4, 8.4]}, "thickness": .2, "height": 3.0, "interior": True,
                   "tiers": [{"openings": {"every": 2.0, "width": 1.2, "end": .8, "sill": .8, "springing": 2.2, "head": {"profile": "semicircular"}}}], "faces": {"0": [{"at": 0, "width": 1.2, "sill": 0, "springing": 2.2, "head": {"profile": "flat"}}]},
                   "at": [[0, Y0, 0, 0]], "_about": "Eiffel's own small room on the deck"})
add("crown room roof", {"type": "roof", "form": "pyramid", "width": 8.4, "length": 8.4, "pitch": 18, "overhang": .3, "at": [[0, Y0 + 3.0, 0, 0]]})
add("lantern deck", {"type": "column", "radius": LR + .5, "height": .3, "sides": 12, "at": [[0, LY, 0, 0]], "_about": "the lantern's small deck where the ribs meet"})
add("lantern", {"type": "column", "radius": LR - .4, "height": 3.2, "sides": 12, "at": [[0, LY + .3, 0, 0]], "_about": "the lighthouse lantern at 300m"})
add("lantern dome", {"type": "dome", "radius": LR - .2, "thickness": 0, "sides": 12, "head": {"profile": "semicircular"}, "at": [[0, LY + 3.5, 0, 0]]})
add("mast", {"type": "column", "radius": .55, "taper": .2, "height": 29.0, "sides": 6, "at": [[0, LY + 5.0, 0, 0]], "_about": "the mast, to 330m (1889's flagstaff stood to 312m)"})

doc = {"name": "Eiffel Tower",
       "_about": "THE EIFFEL TOWER, Paris (1887-89): four lattice legs on a 125m square, leaning in on a nearly exponential curve to merge in one shaft; floors at 57.6, 115.7 and 276m; "
                 "Sauvestre's four arches under the first floor's girders; the lantern at 300m and the mast to 330m. Every iron member is a real bar (`truss`, `bars`: code/js/arch/truss.js). "
                 "Generated by code/tools/archgen/eiffel_tower.py -- edit the script for arithmetic changes.",
       "params": {"detail": 4}, "railing": {"type": "iron"}, "build": build, "parts": parts}
write_json("assets/architecture/eiffel-tower.json", doc)
print(len(parts), "parts")
