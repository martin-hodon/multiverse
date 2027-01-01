# TOKYO TOWER, Shiba Park, Minato -- Tachu Naito (structure) with Nikken Sekkei, 1957-58: a radio and television tower
# after the Eiffel Tower's pattern but steeper, 332.9 m, painted in bands of international orange and white for the
# aviation rules. Rebuilt 2026-12-23 on a survey (the arch pass).
#
# SOURCED:
#  - Wikipedia (ja: 東京タワー; en: Tokyo Tower): 332.9-333 m; the legs' centres 88.0 m apart; the legs joined by an arch at
#    about 40 m; the MAIN DECK two storeys and the TOP DECK one -- their official heights (145 / 150 and 250 m) are
#    "海抜表記", above sea level, the decks' floors in fact ~120 / 125 m and ~223.5 m over the ground (ja's notes and OSM's
#    min_height 120 / height 130 for the deck agree); the OUTDOOR STAIR from FootTown's roof to the Main Deck, ~600 steps
#    (ja 590, en "approximately 660"); FootTown a four- to five-storey building under the legs; four lifts (three from
#    FootTown to the Main Deck, one on to the Top Deck); the antenna above the lattice, the tip 332.9 m.
#  - OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0 (code/tools/archgen/osm/tokyo-tower.json): the tower square turned
#    ~34 degrees off north (the legs point N, E, S, W); FootTown's outline (4 levels, 20 m); the four leg foundations;
#    the lattice's widths at 40, 53, 66, 77, 88, 97, 106, 130, 161, 188 m (its stacked building:part frusta); the Main
#    Deck's chamfered outline (29.6 x 29.2 m) and the Top Deck's 16-gon (~13 m); the lift core (14 m, from FootTown's
#    roof to the deck) and the Top Deck lift (5 m); the antenna mast 3 m square from 251 to 311 m, the pole above; the
#    paint above the Main Deck in bands (orange 130-161, white 161-188, white round the Top Deck, orange 251-274, white
#    274-301, orange to the tip); the footways on the plaza's north side.
#  - the paint (news.mynavi.jp 2013-09-16, nippon.com "Japan glances: Tokyo Tower"): since 1987 the tower is orange up
#    to the Main Deck, the deck white (since 1996-98), and over it SEVEN equal bands, orange and white in turn (eleven over
#    the whole height before 1987); OSM's colours over the deck (130-161 orange ... 301-333 orange) fall on them.
# ESTIMATED: the legs' inner edges against height and where they
#    meet the shaft (84 m); the arches' springing; the members' sizes; the bracing's patterns by height (X with a middle
#    horizontal in the legs and the lower shaft, plain X above the Main Deck, chevrons over the Top Deck); FootTown's
#    inside (storeys of 5 m, a stair core, the lifts' hall); the outdoor stair's course (a square spiral up the south
#    leg's outer corner, drifting in with the leg, into the shaft and up through the Main Deck's floor).
# NOT BUILT: the digital antenna's panels at 260-280 m, the aviation lights, the refuge walkways at 53 and 88 m, the
#    transmission rooms under the Main Deck, the shops inside FootTown, Shiba Park's trees and the slope of the ground.
# Frame: the tower's own -- its faces square to x and z, y up from the plaza; the SOUTH leg at +x +z, the east at +x -z,
#    the north at -x -z, the west at -x +z (true north lies toward -x -z, 33.7 degrees from -z toward -x).
#     python3 code/tools/archgen/tokyo_tower.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, tiles
from geom import area2, clip
from tower import curtain_lights
from stairs import switchback, drifting_spiral
from lattice import table, stations, square, lattice, clear_of, band_of
from osmplan import ATTRIBUTION

NAME = "tokyo-tower"
D = Doc(); add = D.add
r3 = lambda v: round(v, 3)
PI = math.pi

# ---- the numbers -------------------------------------------------------------------------------------------------------------
TIP = 332.9
# the paint (since 1987; ja: mynavi 2013, nippon.com): orange from the ground to the Main Deck, the deck white, and over it
# seven equal bands, orange and white in turn, orange at the tip (before 1987 eleven bands over the whole height)
DECK_TOP = 130.8                                                  # (the Main Deck's roof: MR + its slab, below)
BH = (TIP - DECK_TOP) / 7
BANDS = [(0.0, DECK_TOP, "o")] + [(r3(DECK_TOP + k * BH), r3(DECK_TOP + (k + 1) * BH), "o" if k % 2 == 0 else "w") for k in range(7)]
CUTS = [b[0] for b in BANDS[1:]]
# the lattice's outer half-width against height (OSM's frusta, the legs' centres 88 m apart at the foot)
Wo = table([(0, 49.0), (10, 42.6), (20, 36.8), (30, 31.2), (40, 26.1), (53, 20.7), (66, 16.8), (77, 15.4), (88, 14.0), (97, 12.6),
            (106, 11.3), (120, 10.2), (130, 9.7), (161, 7.6), (188, 5.9), (217, 4.7), (232, 4.25), (241, 3.4), (251, 1.5)])
# the legs' inner edges, to where they meet the shaft (they stop 4.5 m off the axis: the lifts' core goes up between them)
Wi = table([(0, 39.0), (10, 33.2), (20, 27.6), (30, 22.4), (40, 17.4), (53, 11.5), (66, 7.4), (77, 5.2), (84, 4.5)])
FOOT, MERGE = 1.5, 84.0
ARCH0, ARCH1, BELT0, BELT1 = 8.0, 38.0, 40.0, 53.0                 # the arches' springing and crown; the belt girder over them
FT = 20.0                                                         # FootTown's roof
M1, M2, MR = 120.0, 125.0, 130.0                                  # the Main Deck's floors and roof (over the ground)
T1, TR = 223.5, 227.6                                             # the Top Deck's floor and roof
LAT_TOP, MAST_TOP = 251.0, 311.0                                  # the lattice's top (OSM: the mast 3 m square from here) and the mast's
SLAB = .6
ORANGE, WHITE = [], []


def turned(p, k):
    """a point on the south (+x +z) leg turned k quarters round the axis"""
    x, y, z = p
    for _ in range(k % 4): x, z = z, -x
    return [x, y, z]


# ---- the plaza, the feet --------------------------------------------------------------------------------------------------------
add("plaza", {"type": "box", "width": 180, "length": 180, "height": .4, "walked": True, "at": [[0, -.4, 0, 0]]},
    about="the plaza round the tower in Shiba Park (the ground there falls to the south-east: left level)")
# the footways on the north side (OSM), paved strips over the plaza
PATHS = [[(0.9, -29.9), (23.3, -29.9), (40.1, -29.9), (53.4, -29.6)], [(53.4, -29.6), (55.9, -20.8), (55.7, -3.5), (53.3, 9.8)],
         [(37.9, -47.2), (0.2, -46.5), (-16.6, -46.5), (-36.8, -46.4), (-44.7, -46.5)], [(0.2, -46.5), (0.0, -50.3), (-0.3, -56.2)],
         [(0.9, -29.9), (0.9, -22.0)], [(46.0, -34.8), (40.1, -29.9)], [(0.9, -29.9), (0.2, -46.5)], [(46.8, -47.8), (37.9, -47.2)],
         [(70.9, -46.7), (62.6, -46.0), (56.0, -45.6), (50.0, -48.1), (46.8, -47.8)]]
walk = []
for path in PATHS:
    for a, b in zip(path, path[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        walk.append([r3((a[0] + b[0]) / 2), 0, r3((a[1] + b[1]) / 2), r4(math.atan2(-(b[1] - a[1]), b[0] - a[0])), r3(L + 3.0)])
lens = sorted({w[4] for w in walk})
for k, L in enumerate(lens):
    add(f"footway {k + 1}", {"type": "box", "width": L, "length": 3.0, "height": .04, "walked": True,
                             "at": [[w[0], 0, w[2], w[3]] for w in walk if w[4] == L]},
        about="the footways from the street to FootTown's door on the north side (OSM)" if k == 0 else None)
FOOTWAYS = [f"footway {k + 1}" for k in range(len(lens))]
fc = (Wo(FOOT) + Wi(FOOT)) / 2
add("feet", {"type": "box", "width": 12.0, "length": 12.0, "height": FOOT, "at": [[r3(sx * fc), 0, r3(sz * fc), 0] for sx in (-1, 1) for sz in (-1, 1)]},
    about="the concrete foundation under each leg (on eight piles 2 m across: ja.wikipedia), 88 m apart centre to centre")

# ---- the stairs and the lifts first: the lattice is kept clear of them ----------------------------------------------------------
# THE OUTDOOR STAIR: from FootTown's roof into the south leg, a square spiral up its outer corner (4.8 m in from the two
# outer faces), drifting in as the leg leans, on up the shaft's south corner and through the Main Deck's floor
SW, SHALF, SOFF = 1.1, 1.4, 4.8                                    # width, the loop's half, the loop's centre in from the outer faces
def stair_target(y): c = Wo(y) - SOFF; return (c, c)
SPIRAL = drifting_spiral((30.2, 25.0), 1, FT, M1, stair_target, w=SW, rise=.17, run=.27, half=SHALF, nmin=2, nmax=20)
STEPS = sum(f["steps"] for f in SPIRAL)
for k, f in enumerate(SPIRAL):
    add(f"outdoor stair {k + 1}", {"type": "flight", "steps": f["steps"], "run": f["run"], "top": r4(f["steps"] * f["rise"]), "width": SW,
                                   "landing": f["landing"], "soffit": .22, "railing": False, "at": [f["at"]]},
        about=f"the OUTDOOR STAIR (the 600 steps; here {STEPS} of {f['rise'] * 100:.1f} cm): from FootTown's roof up the south leg "
              "in a square spiral that follows the leg in, then up the shaft's south corner to the Main Deck's lower floor" if k == 0 else None)
    WHITE.append(f"outdoor stair {k + 1}")
def way_boxes(f, chunk=.9, head=2.3, side=.3):
    """the room a flight of the spiral needs, in short pieces up its slope (treads and headroom) and over its landing"""
    (fx, fz), (dx, dz) = f["foot"], f["dir"]; L = f["steps"] * f["run"]; h = f["steps"] * f["rise"]; y0 = f["at"][1]
    hw = SW / 2 + side; out = []
    cuts = [min(L, k * chunk) for k in range(int(math.ceil(L / chunk)) + 1)]
    for s0, s1 in [(a, b) for a, b in zip(cuts, cuts[1:]) if b > a] + [(L, L + f["landing"])]:
        ya, yb = y0 + h * min(s0, L) / L, y0 + h * min(s1, L) / L
        xs = [fx + dx * s0, fx + dx * s1]; zs = [fz + dz * s0, fz + dz * s1]
        out.append((min(xs) - (hw if dz else side), ya - .3, min(zs) - (hw if dx else side), max(xs) + (hw if dz else side), yb + head, max(zs) + (hw if dx else side)))
    return out
STAIR_BOXES = [b for f in SPIRAL for b in way_boxes(f)]
# its railings, light bars (the engine's iron railing on 85 flights would cost ~60k triangles): both sides of each flight,
# the two outer sides of each landing (the one it is reached by and the one it is left by are open)
SR = []
for i, f in enumerate(SPIRAL):
    (fx, fz), (dx, dz) = f["foot"], f["dir"]; L = f["steps"] * f["run"]; h = f["steps"] * f["rise"]; y0 = f["at"][1]
    px, pz = -dz * SW / 2, dx * SW / 2
    for sg in (-1, 1):
        a = (fx + sg * px, y0, fz + sg * pz); b = (fx + dx * L + sg * px, y0 + h, fz + dz * L + sg * pz)
        for hh in (.5, 1.0): SR.append([a[0], a[1] + hh, a[2], b[0], b[1] + hh, b[2]])
        SR.append([b[0], b[1], b[2], b[0], b[1] + 1.0, b[2]])
    if i + 1 < len(SPIRAL):                                       # the landing: ahead, and the side away from the next flight
        nd = SPIRAL[i + 1]["dir"]; e = (fx + dx * (L + SW), fz + dz * (L + SW)); c = (fx + dx * (L + SW / 2), fz + dz * (L + SW / 2))
        yt = y0 + h
        far = [(c[0] + dx * SW / 2 + sx * (-dz) * SW / 2, c[1] + dz * SW / 2 + sx * dx * SW / 2) for sx in (-1, 1)]
        back = (c[0] - nd[0] * SW / 2, c[1] - nd[1] * SW / 2)
        corner = max(far, key=lambda q: -((q[0] - c[0]) * nd[0] + (q[1] - c[1]) * nd[1]))
        start = (back[0] - dx * SW / 2, back[1] - dz * SW / 2); end = (back[0] + dx * SW / 2, back[1] + dz * SW / 2)
        for hh in (.5, 1.0):
            SR.append([far[0][0], yt + hh, far[0][1], far[1][0], yt + hh, far[1][1]])
            SR.append([start[0], yt + hh, start[1], end[0], yt + hh, end[1]])
        SR.append([corner[0], yt, corner[1], corner[0], yt + 1.0, corner[1]])
add("outdoor stair railings", {"type": "bars", "w": .05, "caps": False, "lines": [[r3(v) for v in ln] for ln in SR]},
    about="the outdoor stair's railings: a handrail and a middle rail both sides of every flight and round the landings' open sides")
WHITE.append("outdoor stair railings")

# THE LIFTS: three from FootTown's ground floor to the Main Deck's lower floor in a row on the axis, their doors +z; one
# from the deck's upper floor to the Top Deck on the axis over the middle one (shafts walled in boxes; cars: elevators.js)
LX = (-2.0, 0.0, 2.0)
HX, HZ, TW = .85, 1.0, .15                                        # a shaft's inside: half across (x), half deep (z); its walls
DOOR_W, DOOR_H = 1.0, 2.3
CAGE = []
def shaft(nm, xs, solids, stops, about):
    """lift shafts at the xs (each 2 m square outside): walls over the heights `solids` [(y0, y1)], a doorway +z at each
    stop; between them (up the open lattice) only a cage of light bars (CAGE: the core's lattice takes it)"""
    o = HX + TW / 2; zf = r3(HZ + TW / 2); jw = (2 * HX + 2 * TW - DOOR_W) / 2; names = []
    for j, (y0, y1) in enumerate(solids):
        H = r3(y1 - y0); sfx = f" {j + 1}" if len(solids) > 1 else ""
        add(f"{nm} back{sfx}", {"type": "box", "width": r3(2 * HX + 2 * TW), "length": TW, "height": H, "at": [[x, y0, r3(-HZ - TW / 2), 0] for x in xs]},
            about=about if j == 0 else None)
        add(f"{nm} sides{sfx}", {"type": "box", "width": TW, "length": r3(2 * HZ), "height": H, "at": [[r3(x + s * o), y0, 0, 0] for x in xs for s in (-1, 1)]})
        names += [f"{nm} back{sfx}", f"{nm} sides{sfx}"]
        ys = sorted(s_ for s_ in stops if y0 - 1e-6 <= s_ < y1); runs, y = [], y0
        for s_ in ys:
            if s_ - y > .05: runs.append((y, s_))
            y = s_ + DOOR_H
        if y1 - y > .05: runs.append((y, y1))
        for k, (a, b) in enumerate(runs):
            add(f"{nm} front{sfx}.{k + 1}", {"type": "box", "width": r3(2 * HX + 2 * TW), "length": TW, "height": r3(b - a), "at": [[x, r3(a), zf, 0] for x in xs]})
            names.append(f"{nm} front{sfx}.{k + 1}")
        if ys:
            add(f"{nm} jambs{sfx}", {"type": "box", "width": r3(jw), "length": TW, "height": DOOR_H,
                                     "at": [[r3(x + s * (DOOR_W / 2 + jw / 2)), r3(s_y), zf, 0] for x in xs for s in (-1, 1) for s_y in ys]})
            names.append(f"{nm} jambs{sfx}")
    return names
LIFT_A_TOP = M2 - SLAB
SHAFTS = shaft("lift shafts", LX, [(0.0, FT), (M1 - SLAB, LIFT_A_TOP)], [0.0, M1],
               "the MAIN LIFTS' shafts: three in a row on the axis, walled through FootTown's floors and at the Main Deck, open in the "
               "core's lattice between (the real ride ~45 s)")
SHAFTS += shaft("top lift shaft", [0.0], [(M2, M2 + 3.3), (T1 - SLAB, r3(T1 + 3.4))], [M2, T1],
                "the TOP DECK LIFT's shaft (2018): walled at the Main Deck's upper floor and at the Top Deck, a cage up the shaft's axis between")
CAGE_YS = (M2 + 3.3, T1 - SLAB)
add("top lift cap", {"type": "box", "width": r3(2 * HX + 2 * TW), "length": r3(2 * HZ + 2 * TW), "height": .2, "at": [[0, r3(T1 + 3.4), 0, 0]]})
SHAFTS.append("top lift cap")
add("lifts", {"type": "marker", "role": "elevator", "at": [[x, 0.0, 0.0, r4(-PI / 2)] for x in LX],
              "data": {"ys": [0.0, M1], "door": r4(HZ + TW), "wall": TW, "shaft": [-HZ, HZ, -HX, HX], "speed": 4}},
    about="the main lifts: their cars on FootTown's ground floor, doors +z into the hall; up to the Main Deck at 4 m/s (the game's: elevators.js)")
add("top lift", {"type": "marker", "role": "elevator", "at": [[0.0, M2, 0.0, r4(-PI / 2)]],
                 "data": {"ys": [M2, T1], "door": r4(HZ + TW), "wall": TW, "shaft": [-HZ, HZ, -HX, HX], "speed": 4}},
    about="the Top Deck lift: from the Main Deck's upper floor to the Top Deck")
LIFT_HOLE = (-3.0, -1.15, 3.0, 1.15)                               # the three shafts' outside, through FootTown's floors and the deck's
TOP_HOLE = (-1.0, -1.15, 1.0, 1.15)

# ---- FOOTTOWN: the OSM outline (4 levels, 20 m), cut back at the south corner where the south leg comes down through it --------
FT_PLAN = [(-38.8, -21.9), (37.4, -21.9), (37.4, 27.0), (27.0, 27.0), (27.0, 30.2), (19.2, 30.2), (15.8, 27.5), (15.8, 24.0), (-38.8, 24.0)]
FT_PIECES = [[(-38.8, -21.9), (37.4, -21.9), (37.4, 24.0), (-38.8, 24.0)], [(15.8, 24.0), (27.0, 24.0), (27.0, 30.2), (19.2, 30.2), (15.8, 27.5)],
             [(27.0, 24.0), (37.4, 24.0), (37.4, 27.0), (27.0, 27.0)]]
STOREY = FT / 4
FT_FL = .4
# its stair: a switchback, eight flights of 14, landing at every floor at its west end
FS_X, FS_Z, FS_W, FS_GAP, FS_D, FS_RUN = -24.0, -14.0, 1.4, .2, 1.5, .28
fs_rise = FT / (8 * 14)
FS_HOLE = (r3(FS_X - FS_D), r3(FS_Z - FS_W / 2), r3(FS_X + 14 * FS_RUN + FS_D), r3(FS_Z + FS_W + FS_GAP + FS_W / 2))
add("foottown stair", {**switchback([14] * 8, fs_rise, FS_RUN, FS_W, FS_GAP, FS_D, [FS_X, 0, FS_Z, 0]), "railing": False},
    about="FootTown's stair: a switchback from the ground floor to the roof, landing at every floor, walled on three sides (its "
          "landings open west onto the floors)")
x0, z0, x1, z1 = FS_HOLE
for k in range(4):
    h = STOREY - (.4 if k < 3 else .8); y = k * STOREY
    add(f"stairwell {k + 1}", {"type": "box", "width": r3(x1 - x0 + .4), "length": .2, "height": r3(h),
                               "at": [[r3((x0 + x1) / 2 + .1), y, r3(z), 0] for z in (z0 - .1, z1 + .1)] + [[r3(x1 + .1), y, r3((z0 + z1) / 2), r4(PI / 2)]]},
        about="the stairwell's walls, storey by storey" if k == 0 else None)
STAIRWELL = [f"stairwell {k + 1}" for k in range(4)]


def convex_less_rects(poly, holes, name, y, h, about=None, **kw):
    """a convex plan less rectangular holes, as floor pieces (boxes where a piece is a whole rectangle, prisms where the
    plan's edge cuts it); poly wound x toward z (area2 > 0)"""
    xs = [p[0] for p in poly]; zs = [p[1] for p in poly]
    rects = tiles(min(xs), min(zs), max(xs), max(zs), [h_ for h_ in holes])
    n = len(poly); out = []
    for (a, b, c, d) in rects:
        pc = [(a, b), (c, b), (c, d), (a, d)]
        for i in range(n):
            p, q = poly[i], poly[(i + 1) % n]
            pc = clip(pc, lambda r, p=p, q=q: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]))
            if len(pc) < 3: break
        if len(pc) < 3 or abs(area2(pc)) < .02: continue
        out.append(pc)
    names = []
    for k, pc in enumerate(out):
        nm = f"{name} {k + 1}"
        if area2(pc) < 0: pc = pc[::-1]
        add(nm, {"type": "prism", "plan": {"points": [[r3(x), r3(z)] for x, z in pc]}, "height": h, "at": [[0, r3(y - h), 0, 0]], **kw},
            about=about if k == 0 else None)
        names.append(nm)
    return names


FT_FLOORS = []
for s in range(1, 5):
    holes = [FS_HOLE, LIFT_HOLE]
    for pi_, poly in enumerate(FT_PIECES):
        nm = f"foottown {'roof' if s == 4 else f'floor {s + 1}'}" + (f" {'abc'[pi_]}" if pi_ else "")
        hs = [h for h in holes if h[0] < max(p[0] for p in poly) and h[2] > min(p[0] for p in poly) and h[1] < max(p[1] for p in poly) and h[3] > min(p[1] for p in poly)]
        FT_FLOORS += convex_less_rects(poly, hs, nm, s * STOREY, FT_FL if s < 4 else .8,
                                       ("FootTown's roof: the deck the outdoor stair starts from" if s == 4 else f"FootTown's floor {s + 1}") if pi_ == 0 else None,
                                       walked=True, **({"flatRoof": True} if s == 4 else {}))
def ft_faces(plan, ground):
    out = {}
    for i in range(len(plan)):
        a, b = plan[i], plan[(i + 1) % len(plan)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        ops = curtain_lights(L, .9, 3.9, bay=3.2, pier=.5, end=.8)
        mz = (a[1] + b[1]) / 2
        if ground and L > 30 and abs(a[1] - b[1]) < .01 and mz in (-21.9, 24.0):   # the doors: the north face's middle (the footway's) and the south's
            ops = [o for o in ops if abs(o["at"]) - o["width"] / 2 > 2.6] + [{"at": 0, "width": 4.4, "sill": 0, "springing": 3.4, "head": {"profile": "flat"}, "glass": False}]
        out[str(i)] = ops
    return out
ENC = FT_PLAN[::-1] if area2(FT_PLAN) > 0 else FT_PLAN
for s in range(4):
    add(f"foottown {s + 1}", {"type": "enclosure", "plan": {"points": [[x, z] for x, z in ENC]}, "thickness": .3, "height": r3(STOREY - (FT_FL if s < 3 else .8)),
                              "interior": True, "openings": [], "faces": ft_faces(ENC, s == 0), "at": [[0, r3(s * STOREY), 0, 0]]},
        about="FOOTTOWN, the building under the legs (OSM's outline: 76 x 46 m and a wing at the south corner, cut back where the south "
              "leg comes down through it): four storeys of shops, the lift hall and the aquarium's old floor, glazed in bands" if s == 0 else None)
FOOTTOWN = [f"foottown {s + 1}" for s in range(4)]

# ---- THE LATTICE: legs, shaft, the narrowing top, the mast --------------------------------------------------------------------
GROUPS = {}                                                       # (tier, kind, colour) -> lines
TIERS = {"leg low": (1.3, .4), "antenna": (.28, .14), "walkway": (.12, .12), "leg high": (1.25, .48), "shaft low": (1.05, .42), "shaft": (.8, .34), "top": (.55, .26), "mast": (.32, .14),
         "core": (.35, .18), "arch": (.7, .32), "belt": (.6, .3), "bracket": (.45, .45)}
DROPPED = []
def put(tier, L, keep_clear=True):
    for kind, lines in L.items():
        if keep_clear:
            lines, gone = clear_of(lines, STAIR_BOXES, w=TIERS[tier][0] if kind == "chord" else TIERS[tier][1])
            if gone and kind == "chord": raise ValueError(f"{tier}: the stair runs through {len(gone)} chords: {gone}")
            DROPPED.extend((tier, g) for g in gone)
        for ln in lines:
            c = BANDS.index(band_of(BANDS, (ln[1] + ln[4]) / 2))
            GROUPS.setdefault((tier, "chords" if kind == "chord" else "web", c), []).append(ln)

# the legs: four square lattice boxes leaning in on the curve, cut at the bands, the arch's and belt's heights
leg_ys = stations(FOOT, MERGE, lambda y: .62 * (Wo(y) - Wi(y)), fixed=CUTS + [BELT0, BELT1, 66.0])
for k in range(4):
    secs = [[turned(p, k) for p in square(Wi(y), Wo(y), Wi(y), Wo(y), y)] for y in leg_ys]
    lo = [s for s in secs if s[0][1] <= BELT0 + 1e-6]; hi = [s for s in secs if s[0][1] >= BELT0 - 1e-6]
    put("leg low", lattice(lo, "xh", top=False))
    put("leg high", lattice(hi, "xh"))
# the shaft: one square lattice from where the legs meet to the top; inside the decks only the chords (the floors go through)
def sq(y): b = Wo(y); return square(-b, b, -b, b, y)
sh_ys = stations(MERGE, LAT_TOP, lambda y: .44 * 2 * Wo(y), fixed=CUTS + [M1 - SLAB, MR + .8, T1 - SLAB, TR + .6, 160.0, 190.0, 241.0], least=2.0)
def shaft_pattern(i, y):
    if M1 - SLAB - 1e-6 <= y < MR + .8 - 1e-6 or T1 - SLAB - 1e-6 <= y < TR + .6 - 1e-6: return "none"
    return "xh" if y < M1 else ("x" if y < T1 else "k")
for tier, y0, y1 in (("shaft low", MERGE, MR + .8), ("shaft", MR + .8, TR + .6), ("top", TR + .6, LAT_TOP)):
    ys = [y for y in sh_ys if y0 - 1e-6 <= y <= y1 + 1e-6]
    L = lattice([sq(y) for y in ys], shaft_pattern, bottom=tier == "shaft low")
    inside = lambda y: M1 - SLAB + .01 < y < MR + .79 or T1 - SLAB + .01 < y < TR + .59
    L["strut"] = [ln for ln in L["strut"] if not inside(ln[1])]     # (no rings inside the decks: the floors go round there)
    put(tier, L)
# the antenna mast: 3 m square (OSM), to 311 m
ma_ys = stations(LAT_TOP, MAST_TOP, lambda y: 3.0, fixed=CUTS)
put("mast", lattice([square(-1.5, 1.5, -1.5, 1.5, y) for y in ma_ys], "x"))

# THE ARCHES: one between each pair of legs, on the plane of the tower's face, from the legs' inner chords to a crown at 38 m
def face_pt(x, y): return [x, y, Wo(y)]
def arch_pts(d=0.0, n=24):
    """the arch's outer chord (d 0) or its inner one, d lower at the crown and meeting the outer at the springings"""
    out = []
    for i in range(n + 1):
        a = PI * i / n; s_ = math.sin(a)
        y = ARCH0 + (ARCH1 - ARCH0 - d * s_) * s_ ** .8
        out.append([r3(v) for v in face_pt(-Wi(ARCH0) * math.cos(a) * (1 - .03 * d * s_), y)])
    return out
A0, A1 = arch_pts(0.0), arch_pts(2.0)
arch = {"chord": [], "strut": [], "brace": []}
for i in range(len(A0) - 1):
    arch["chord"] += [A0[i] + A0[i + 1], A1[i] + A1[i + 1]]
    arch["strut"].append(A0[i] + A1[i])
    arch["brace"].append(A0[i] + A1[i + 1] if i % 2 == 0 else A1[i] + A0[i + 1])
arch["strut"].append(A0[-1] + A1[-1])
# THE BELT: a lattice girder between the legs' inner chords from 40 to 53 m, on each face, over the arch's crown
NB = 8
bot = [face_pt(-Wi(BELT0) + 2 * Wi(BELT0) * i / NB, BELT0) for i in range(NB + 1)]
top = [face_pt(-Wi(BELT1) + 2 * Wi(BELT1) * i / NB, BELT1) for i in range(NB + 1)]
belt = lattice([[b, t] for b, t in zip(bot, top)], "x")
# (a girder's "sections" are its posts: chords = posts, struts = the top and bottom chords, braces the X's)
crown = {"chord": [[r3(v) for v in face_pt(0, ARCH1) + face_pt(0, BELT0)]]}
for k in range(4):
    for nm, L in (("arch", arch), ("belt", belt), ("arch", crown)):
        put(nm, {kind: [turned(ln[:3], k) + turned(ln[3:], k) for ln in lines] for kind, lines in L.items()}, keep_clear=False)

# THE LIFT CORE: a light lattice round the three shafts from FootTown's roof to under the deck (OSM: the lift core)
core_ys = stations(FT, M1 - SLAB, lambda y: 6.0, fixed=CUTS)
put("core", lattice([square(-3.4, 3.4, -1.55, 1.55, y) for y in core_ys], "n"))
cage_ys = stations(CAGE_YS[0], CAGE_YS[1], lambda y: 4.0, fixed=CUTS + [MR + .8 - .8, MR + .8])
put("core", lattice([square(-1.0, 1.0, -1.15, 1.15, y) for y in cage_ys], "n"))   # (the top lift's cage up the axis)

# THE BRACKETS under the decks: struts from the shaft's faces out to the decks' edges
MD_H, MD_C = 14.8, 5.0                                            # the Main Deck's half-width and chamfer (OSM 29.6 x 29.2 m)
TD_R = 7.0                                                        # the Top Deck's 16-gon (OSM ~13 m; widened to clear the corner chords)
br = []
for k in range(4):
    for t in (-8.0, -4.0, 0.0, 4.0, 8.0):
        br.append(turned([Wo(110.0), 110.0, t], k) + turned([MD_H - .3, M1 - SLAB, t * 1.05], k))
        br.append(turned([Wo(M1 - SLAB), M1 - SLAB, t], k) + turned([MD_H - .3, M1 - SLAB, t * 1.05], k))
    for t in (-2.5, 2.5):
        br.append(turned([Wo(216.0), 216.0, t], k) + turned([TD_R - .5, T1 - SLAB, t * 1.2], k))
        br.append(turned([Wo(T1 - SLAB), T1 - SLAB, t], k) + turned([TD_R - .5, T1 - SLAB, t * 1.2], k))
put("bracket", {"brace": [[r3(v) for v in ln] for ln in br]}, keep_clear=False)

# THE DIGITAL ANTENNA (2012; ja.wikipedia: a cylinder 13 m across and ~12 m tall at 260-280 m): a ring of panels in a lattice
# drum round the mast, 262-274 m, tied to it by radial arms top and bottom
DA_R, DA0, DA1 = 6.5, 262.0, 274.0
ring = lambda y: [[r3(DA_R * math.cos(2 * PI * i / 16)), y, r3(DA_R * math.sin(2 * PI * i / 16))] for i in range(16)]
put("antenna", lattice([ring(y) for y in (DA0, DA0 + 4, DA0 + 8, DA1)], "x"), keep_clear=False)
put("antenna", {"chord": [[r3(1.5 * math.copysign(1, p[0]) if abs(p[0]) > .1 else 0), y, r3(1.5 * math.copysign(1, p[2]) if abs(p[2]) > .1 else 0)] + p
                          for y in (DA0, DA1) for p in ring(y)]}, keep_clear=False)
# THE REFUGE WALKWAYS at 53 and 88 m (ja.wikipedia: where a stopped lift is let down to): gratings along the belt's top on the four
# faces and round the inside of the shaft where the legs meet, drawn as stringers, slats and a handrail (not walked: no way on)
wk = []
for k in range(4):
    for y, x0, z0, d in ((BELT1, Wi(BELT1), Wo(BELT1), -1.2), (88.0, Wo(88.0) - .2, Wo(88.0) - .2, -1.2)):
        for zz in (z0, z0 + d):
            wk.append(turned([-x0, y, zz], k) + turned([x0, y, zz], k))
        wk.append(turned([-x0, y + 1.1, z0 + d], k) + turned([x0, y + 1.1, z0 + d], k))
        n = int(2 * x0 / 1.5)
        for i in range(n + 1):
            x = -x0 + 2 * x0 * i / n
            wk.append(turned([x, y, z0], k) + turned([x, y, z0 + d], k))
            if i % 2 == 0: wk.append(turned([x, y, z0 + d], k) + turned([x, y + 1.1, z0 + d], k))
put("walkway", {"brace": [[r3(v) for v in ln] for ln in wk]}, keep_clear=False)

LATTICE = []; FIRST = set()
for (tier, kind, c), lines in sorted(GROUPS.items(), key=lambda kv: (kv[0][2], kv[0][0], kv[0][1])):
    w = TIERS[tier][0 if kind == "chords" else 1]
    nm = f"{tier} {kind} {c + 1}"
    cc = "o" if (tier, kind) not in FIRST else None
    FIRST.add((tier, kind))
    about = None if cc is None else {("leg low", "chords", "o"): "the four LEGS, square lattice boxes leaning in on a curve (OSM's widths), each corner a chord, "
                                         "each face X-braced with a horizontal through the crossing; cut where the paint's bands change",
             ("shaft low", "chords", "o"): "the SHAFT, one square lattice from where the legs meet (84 m) to the top; inside the decks "
                                           "only the corner chords, the floors passing between them",
             ("shaft", "web", "o"): "plain X bracing between the Main Deck and the Top Deck, the panels smaller as the shaft narrows",
             ("top", "web", "o"): "over the Top Deck the faces braced in chevrons, narrowing to the mast's foot at 251 m",
             ("mast", "chords", "o"): "the ANTENNA MAST, 3 m square (OSM), 251 to 311 m",
             ("arch", "chords", "o"): "the ARCHES between the legs, on the tower's faces: a double chord with a zigzag web, the crown at 38 m",
             ("belt", "chords", "o"): "the BELT: a lattice girder from leg to leg on each face between 40 and 53 m, over the arch",
             ("core", "chords", "o"): "the LIFT CORE: a light lattice round the three main lifts' shafts, FootTown's roof to the Main Deck",
             ("antenna", "chords", "o"): "the DIGITAL ANTENNA (2012): a drum of panels 13 m across round the mast, 262-274 m",
             ("walkway", "web", "o"): "the refuge walkways at 53 and 88 m: gratings with a handrail along the belt and round the shaft",
             ("bracket", "web", "o"): "the brackets under the decks, from the shaft's faces out to their edges"}.get((tier, kind, cc))
    add(nm, {"type": "bars", "w": w, "caps": False, "lines": lines}, about=about)
    (ORANGE if BANDS[c][2] == "o" else WHITE).append(nm)
    LATTICE.append(nm)

# ---- THE MAIN DECK: two storeys glazed all round (OSM's chamfered square), the stair up through its floor -----------------------
MD = [(-MD_H + MD_C, -MD_H), (MD_H - MD_C, -MD_H), (MD_H, -MD_H + MD_C), (MD_H, MD_H - MD_C), (MD_H - MD_C, MD_H), (-MD_H + MD_C, MD_H),
      (-MD_H, MD_H - MD_C), (-MD_H, -MD_H + MD_C)]
MD = MD if area2(MD) > 0 else MD[::-1]
# the outdoor stair's opening: round the flights within 2.6 m under the floor (its last landing on the opening's edge)
near = [f["box"] for f in SPIRAL if f["box"][4] > M1 - 2.6]
OUT_HOLE = (r3(min(b[0] for b in near) - .05), r3(min(b[2] for b in near) - .05), r3(max(b[3] for b in near) + .05), r3(max(b[5] for b in near) + .05))
# the stair between the two floors: a switchback on the west side, two flights of 14, arriving at its west end
MS_X, MS_Z, MS_W, MS_GAP, MS_D, MS_RUN = -10.0, 3.6, 1.4, .2, 1.5, .28
MS_HOLE = (r3(MS_X - MS_D), r3(MS_Z - MS_W / 2), r3(MS_X + 14 * MS_RUN + MS_D), r3(MS_Z + MS_W + MS_GAP + MS_W / 2))
add("deck stair", switchback([14, 14], (M2 - M1) / 28, MS_RUN, MS_W, MS_GAP, MS_D, [MS_X, M1, MS_Z, 0]),
    about="the stair between the Main Deck's two floors")
WHITE.append("deck stair")
LOOK = [(-2.0, 11.0, 0.0, 13.0), (11.0, -2.0, 13.0, 0.0)]          # the two LOOK DOWN WINDOWS in the lower floor (glass, walked on)
add("look down windows", {"type": "box", "width": 2.0, "length": 2.0, "height": SLAB, "walked": True,
                          "at": [[r3((a + c) / 2), r3(M1 - SLAB), r3((b + d) / 2), 0] for a, b, c, d in LOOK]},
    about="the Main Deck's two LOOK DOWN WINDOWS: glass panels in the floor, 120 m over the plaza")
DECK_FLOORS = convex_less_rects(MD, [LIFT_HOLE, OUT_HOLE] + LOOK, "main deck floor", M1, SLAB,
                                "the MAIN DECK's lower floor (~120 m over the ground; the official 145 m is over the sea): the main lifts and the outdoor stair arrive here",
                                walked=True)
DECK_FLOORS += convex_less_rects(MD, [MS_HOLE], "main deck upper floor", M2, SLAB, "the Main Deck's upper floor (~125 m; officially 150 m over the sea)", walked=True)
DECK_FLOORS += convex_less_rects(MD, [TOP_HOLE], "main deck roof", r3(MR + .8), .8, "the Main Deck's roof (not walked)", flatRoof=True)
WHITE += DECK_FLOORS
MDE = MD[::-1]
def deck_faces(plan, h):
    out = {}
    for i in range(len(plan)):
        a, b = plan[i], plan[(i + 1) % len(plan)]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        out[str(i)] = curtain_lights(L, .25, r3(h - .35), bay=2.4, pier=.22, end=.25)
    return out
for k, (y0, y1) in enumerate(((M1, M2 - SLAB), (M2, MR))):
    add(f"main deck {k + 1}", {"type": "enclosure", "plan": {"points": [[r3(x), r3(z)] for x, z in MDE]}, "thickness": .25, "height": r3(y1 - y0),
                               "interior": True, "openings": [], "faces": deck_faces(MDE, y1 - y0), "at": [[0, y0, 0, 0]]},
        about="the MAIN DECK's glass, both storeys all round: the city to every side" if k == 0 else None)
    WHITE.append(f"main deck {k + 1}")
# the railings round the openings in its floors (not on the side a stair arrives by)
def rail(rect, y, skip=None):
    x0, z0, x1, z1 = rect; ed = [((x0, z0), (x1, z0), "-z"), ((x1, z0), (x1, z1), "+x"), ((x1, z1), (x0, z1), "+z"), ((x0, z1), (x0, z0), "-x")]
    L = []
    for a, b, s in ed:
        if s == skip: continue
        for h in (.5, 1.0): L.append([a[0], y + h, a[1], b[0], y + h, b[1]])
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / 1.4))
        for i in range(n + 1):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); L.append([p[0], y, p[1], p[0], y + 1.0, p[1]])
    return [[r3(v) for v in ln] for ln in L]
last = SPIRAL[-1]; yaw = last["at"][3]
arrive = {0: "+x", 1: "+z", 2: "-x", 3: "-z"}[round(-yaw / (PI / 2)) % 4]   # (the side its last landing reaches)
rl = rail(OUT_HOLE, M1, skip=arrive) + rail(MS_HOLE, M2, skip="-x") + rail(FS_HOLE, FT, skip="-x")
add("railings", {"type": "bars", "w": .06, "caps": False, "lines": rl}, about="the railings round the stairs' openings in the floors")
WHITE.append("railings")

# ---- THE TOP DECK: a small glazed 16-gon round the shaft (OSM), the lift up its axis --------------------------------------------
TD = [(r3(TD_R * math.cos(2 * PI * i / 16)), r3(TD_R * math.sin(2 * PI * i / 16))) for i in range(16)]
TD_FLOORS = convex_less_rects(TD, [TOP_HOLE], "top deck floor", T1, SLAB, "the TOP DECK's floor (~223.5 m; officially 250 m over the sea), reached by the lift", walked=True)
add("top deck", {"type": "enclosure", "plan": {"points": [[x, z] for x, z in TD[::-1]]}, "thickness": .2, "height": r3(TR - T1), "interior": True,
                 "openings": [{"at": 0, "width": 2.2, "sill": .3, "springing": r3(TR - T1 - .4), "head": {"profile": "flat"}, "glass": True}],
                 "at": [[0, T1, 0, 0]]},
    about="the TOP DECK: a sixteen-sided ring of glass round the shaft")
add("top deck roof", {"type": "prism", "plan": {"sides": 16, "radius": r3(TD_R + .2)}, "height": .6, "flatRoof": True, "at": [[0, TR, 0, 0]]})
WHITE += TD_FLOORS + ["top deck", "top deck roof"]

# ---- THE ANTENNA: the pole over the mast to 332.9 m, the platforms on the mast ---------------------------------------------------
add("mast seat", {"type": "box", "width": 3.6, "length": 3.6, "height": .4, "at": [[0, r3(LAT_TOP - .4), 0, 0]]},
    about="the plate the mast stands on, over the lattice's top")
add("pole seat", {"type": "box", "width": 3.6, "length": 3.6, "height": .4, "at": [[0, r3(MAST_TOP - .4), 0, 0]]}, about="the plate on the mast the pole stands on")
WHITE.append("mast seat"); ORANGE.append("pole seat")
add("antenna", {"type": "column", "radius": .45, "height": r3(TIP - MAST_TOP), "taper": .5, "sides": 8, "at": [[0, MAST_TOP, 0, 0]]},
    about="the antenna's top, the pole to 332.9 m (renewed 2012), orange like the band it is in")
ORANGE.append("antenna")

# ---- the Main Deck's furniture: a cafe counter on the lower floor, the shrine on the upper (Tokyo Tower Daijingu) ---------
add("cafe counter", {"type": "box", "width": 3.6, "length": .7, "height": 1.05, "at": [[-7.5, M1, -11.8, 0]]},
    about="the cafe's counter on the Main Deck's lower floor")
add("counter top", {"type": "box", "width": 3.8, "length": .85, "height": .06, "at": [[-7.5, r3(M1 + 1.05), -11.8, 0]]})
SX, SZ = 6.0, -11.8
add("shrine", {"type": "box", "width": 1.2, "length": .9, "height": 1.3, "at": [[SX, M2, SZ, 0]]},
    about="TOKYO TOWER DAIJINGU, the highest shrine in the 23 wards, on the Main Deck's upper floor: its little hall")
add("shrine roof", {"type": "box", "width": 1.6, "length": 1.3, "height": .12, "at": [[SX, r3(M2 + 1.3), SZ, 0]]})
tz = SZ + 1.6
add("shrine torii", {"type": "bars", "w": .1, "caps": False, "lines": [
    [SX - .55, M2, tz, SX - .55, M2 + 1.7, tz], [SX + .55, M2, tz, SX + .55, M2 + 1.7, tz],
    [SX - .8, M2 + 1.75, tz, SX + .8, M2 + 1.75, tz], [SX - .65, M2 + 1.45, tz, SX + .65, M2 + 1.45, tz]]},
    about="its torii, vermilion")
# ---- the aviation lights: red lamps at the pole's tip, on the mast, on the decks' roofs' corners -----------------------------
LAMPS = {"aviation lights": [[r3(sx * (MD_H - MD_C / 2 - .3)), r3(MR + .8), r3(sz * (MD_H - MD_C / 2 - .3)), 0] for sx in (-1, 1) for sz in (-1, 1)],
         "aviation lights 2": [[r3(TD_R * math.cos(PI / 4 + k * PI / 2)), r3(TR + .6), r3(TD_R * math.sin(PI / 4 + k * PI / 2)), 0] for k in range(4)],
         "aviation lights 3": [[sx * 1.5, y, sz * 1.5, 0] for y in (275.0, 304.0, MAST_TOP) for sx in (-1, 1) for sz in (-1, 1)],
         "aviation lights 4": [[0, r3(TIP), 0, 0]]}
for k, (nm, at_) in enumerate(LAMPS.items()):
    add(nm, {"type": "box", "width": .4, "length": .4, "height": .4, "at": at_},
        about="the red aviation lights: the Main Deck's roof corners, the Top Deck's, the mast, the tip" if k == 0 else None)

def low(d):
    """a part's lowest point (the build goes up: what a part stands on is built before it)"""
    if d.get("type") == "bars": return min(min(ln[1], ln[4]) for ln in d["lines"])
    return min(a[1] for a in d["at"])
order = {n: i for i, n in enumerate(D.build)}
D.build.sort(key=lambda n: (round(low(D.parts[n]), 1), 0 if n.startswith("leg ") else 1, 0 if " web " in n and not n.startswith("antenna") else 1, order[n]))
D.first(["plaza", "feet"])
STEPS_TOTAL = STEPS
D.write(f"assets/architecture/{NAME}.json", name="Tokyo Tower",
        about="TOKYO TOWER, Shiba Park, Tokyo (Tachu Naito with Nikken Sekkei, 1957-58): a lattice radio tower after the Eiffel Tower's "
              "pattern but steeper, 332.9 m -- four legs 88 m apart leaning in on a curve to merge at 84 m in a square shaft, arches "
              "between them under a belt at 40-53 m, the two-storey MAIN DECK (floors ~120 and 125 m over the ground: the official "
              "145/150 m are over the sea), the TOP DECK (~223.5 m; officially 250), the narrowing lattice, the 3 m mast and the pole; "
              f"FootTown under the legs. Painted international orange to the Main Deck and in seven bands of orange and white over it (since 1987). Walked: the plaza, FootTown's "
              f"floors and roof, the outdoor stair up the south leg ({STEPS_TOTAL} steps), both floors of the Main Deck (three lifts), "
              f"the Top Deck (a lift). Plan, deck outlines and widths: {ATTRIBUTION}. (code/tools/archgen/tokyo_tower.py)",
        era="1958-today", region="Japan", railing={"type": "iron"},
        facts={"height": {"value": 332.9, "parts": ["antenna"], "src": "Wikipedia"}, "leg spacing": {"value": 88.0, "parts": ["feet"], "src": "ja.wikipedia"},
               "main deck": {"value": M1, "parts": ["main deck 1"], "src": "ja.wikipedia notes, OSM"}, "top deck": {"value": T1, "parts": ["top deck"], "src": "ja.wikipedia notes"},
               "outdoor stair steps": {"value": STEPS_TOTAL, "src": "ja.wikipedia 590, en ~600-660"}},
        signature=["international orange below, seven orange and white bands above the Main Deck", "four splayed lattice legs and the arches between them",
                   "the two-storey Main Deck", "the small Top Deck high up", "the antenna mast", "FootTown between the legs"])

rules = [
    {"parts": list(LAMPS) + ["shrine torii"], "pattern": "materials/paint", "palette": "lacquer-red", "_about": "the aviation lights, the torii"},
    {"parts": ["look down windows"], "pattern": "materials/curtain wall", "palette": "dubai-glass", "_about": "the glass floor panels"},
    {"parts": ["cafe counter", "counter top", "shrine", "shrine roof"], "pattern": "materials/paint", "palette": "kintai-wood", "_about": "the counter, the shrine"},
    {"parts": ["plaza"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite"},
    {"parts": FOOTWAYS, "pattern": "floors/flagstones", "palette": "concrete-white", "_about": "the footways"},
    {"parts": ["main deck 1", "main deck 2", "top deck"], "pattern": "materials/curtain wall", "palette": "dubai-glass", "_about": "the decks' glass"},
    {"parts": FOOTTOWN, "pattern": "materials/office windows", "palette": "concrete-white", "_about": "FootTown's walls and windows"},
    {"parts": ["feet", "foottown stair"] + STAIRWELL + FT_FLOORS, "pattern": "stone/plaster", "palette": "concrete-white"},
    {"parts": ["foottown stair railing", "foottown stair landing railing", "deck stair railing", "deck stair landing railing"], "pattern": "materials/paint",
     "palette": "iron-white", "_about": "the inside stairs' railings (the engine's)"},
    {"parts": SHAFTS, "pattern": "stone/plaster", "palette": "concrete-white", "_about": "the lifts' shafts"},
    {"parts": WHITE, "pattern": "materials/paint", "palette": "iron-white", "_about": "the white bands"},
    {"parts": ORANGE, "pattern": "materials/paint", "palette": "tokyo-orange", "_about": "international orange"},
    {"pattern": "materials/paint", "palette": "tokyo-orange"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Tokyo Tower", "building": f"architecture/{NAME}",
           "_about": "Tokyo Tower (code/tools/archgen/tokyo_tower.py): the steel international orange, seven bands of orange and white over the Main Deck, the decks' glass, FootTown's white walls and windows.",
           "stone": {"color": "#e8562a", "accent": "#d14a22", "pat": "plaster"}, "rules": rules})
print(NAME, "parts", len(D.parts), "steps", STEPS_TOTAL, "flights", len(SPIRAL), "dropped members", len(DROPPED), "outdoor hole", OUT_HOLE, "arrive", arrive,
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
