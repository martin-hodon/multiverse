# THE PALACE OF KNOSSOS, Crete -- AS IT IS SEEN TODAY: the excavated ruins of the New Palace (c. 1700-1375 BC) round its
# CENTRAL COURT, with the parts Arthur Evans rebuilt in reinforced concrete and paint (1900-1930): the North Entrance's
# west bastion and its portico with the CHARGING BULL relief, the Throne Room and the storey over it, the South
# Propylaeum, the Grand Staircase and the storeys of the east wing over the Hall of the Double Axes. Not a speculative
# whole palace: the rest is walls broken to their lower courses, gypsum and rubble.
# PLAN: OpenStreetMap (code/tools/archgen/osm/knossos.json, (c) OpenStreetMap contributors, ODbL 1.0): the Central Court (its
# outline as mapped, 28 x 54 m, its long axis 10 deg west of north -- the frame is turned so it runs along z), the West
# Court, the West Magazines' block and the west facade's setbacks, the Throne Room complex, the Tripartite Shrine, the
# Magazine of the Medallion Pithoi, the North Entrance passage, the North Lustral Basin, the Grand Staircase's block, the
# Hall of the Double Axes, the Queen's Megaron, the South Propylaeum, the South Entrance, the Corridor of the Procession
# (mapped as "Piano Nobile"), the South House, the Theatral Area, the Royal Road, the three KOULOURES (round pits, ~5.3 m
# across) and the ruined walls mapped as lines.
# SOURCED (Wikipedia, Knossos / Throne Room; Evans, Palace of Minos; site descriptions): the throne on the north wall of
# the Throne Room between painted griffins, gypsum benches, the lustral basin opposite reached by a dog-leg of six steps
# behind a balustrade, the antechamber opening on the court through double doors; the bull relief on the back wall of the
# portico over the west bastion of the North Entrance, overlooking the passage; the Grand Staircase going down two storeys
# round a light well to the Hall of the Double Axes (inner hall, pier-and-door partition, colonnade on the east), the
# Queen's Megaron with the dolphin fresco; the columns narrowing to the foot, red with black cushion capitals; 18-odd
# West Magazines off the Long Corridor with pithoi; the Theatral Area's two flights at right angles (Evans, Knossos
# excavations 1903: the east flight eighteen tiers, its lowest 10 m broad; the south broader, six steps at most; the
# bastion -- Pendlebury's 'royal box' -- in their angle).
# UNVERIFIED: which way the bull relief faces (built charging north-to-south, toward the passage's head) and the count of
# the portico's columns (three built); the throne's outline drawn from photographs, not measured.
# ESTIMATED: storey heights (3.6 m), the ruins' heights, the rooms of the east wing between the mapped halls, the walls of
# the unmapped room blocks (drawn as broken cells), the ground levels (court 0, the north and the Theatral Area -2 m, the
# east wing's lowest floor -7.2 m), the pithoi's count; where Evans's roofs over the east wing end (the Grand Staircase's
# block, the Upper Hall of the Double Axes, the Queen's Megaron's roof, the corridor east of the light well a storey down)
# -- the rest of the wing is open ruin, a terrace stepping down east below it.
# NOT BUILT: the Little Palace and the houses along the Royal Road, the drains, the East Bastion's water stair, the
# Kephala hill's true relief (the ground is level terraces).
# Frame: +x east (toward the Kairatos valley), +z south, y 0 the central court's paving.
#     python3 code/tools/archgen/knossos.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, horn_loft, tiles
from stairs import switchback, top_flight
from osmplan import Site, ATTRIBUTION
import minoan

NAME = "knossos"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
R = random.Random(11)
Q = math.pi / 2
S = Site(NAME, origin=(35.297878, 25.163146), yaw=-10.0)      # (origin: the Central Court's middle; turned so the court runs along z)
YN, YM, YE, BOT = -2.0, -3.6, -7.2, -10.0                       # the north ground, the east wing's middle and lowest floors, the hill's foot
SLAB = .4

GROUPS = {k: [] for k in ("ground", "paving", "ruin", "recon", "gypsum", "shafts", "caps", "bases", "pithoi", "horns", "fresco", "black", "red", "wood", "orthostats")}
def add(group, name, d, about=None):
    GROUPS[group].append(A(name, d, about)); return name

def rects_boxes(group, name, rects, y0, y1, about=None, **kw):
    """boxes over rectangles (x0, z0, x1, z1) from y0 to y1, one part per size"""
    by = {}
    for a, b, c, e in rects:
        by.setdefault((r4(c - a), r4(e - b)), []).append(P_((a + c) / 2, y0, (b + e) / 2))
    for k, ((w, l), pl) in enumerate(sorted(by.items())):
        add(group, name if k == 0 else f"{name} {k + 1}", box(w, l, y1 - y0, pl, **kw), about if k == 0 else None)

# ---------------------------------------------------------------- WALLS: axis-aligned runs with doorways, gathered by size
WALLS = {}
def wall(group, x0, z0, x1, z1, y0, h, t=.6, doors=(), lintel=True):
    """a wall centred on (x0, z0)-(x1, z1) (along x or along z), t thick, from y0 up h; doors [(from, to, head)] along it
    (distances from its start): the piers between, and a lintel over each door unless lintel is False"""
    along_x = abs(x1 - x0) >= abs(z1 - z0)
    L = abs(x1 - x0) if along_x else abs(z1 - z0)
    s0 = min(x0, x1) if along_x else min(z0, z1)
    c = (z0 + z1) / 2 if along_x else (x0 + x1) / 2
    cuts, k = [], 0.0
    for a, b, hd in sorted(doors):
        if a > k: cuts.append((k, a, 0, h))
        if lintel and hd < h: cuts.append((a, b, hd, h))
        k = b
    if k < L: cuts.append((k, L, 0, h))
    for a, b, ya, yb in cuts:
        if b - a < .05: continue
        m = s0 + (a + b) / 2
        key = (group, r4(b - a), r4(t), r4(yb - ya), along_x)
        WALLS.setdefault(key, []).append(P_(m, y0 + ya, c) if along_x else P_(c, y0 + ya, m))

def flush_walls(prefix):
    n = {}
    for (group, L, t, h, ax), pl in sorted(WALLS.items(), key=lambda kv: (kv[0][0], kv[0][1:])):
        n[group] = n.get(group, 0) + 1
        add(group, f"{prefix} {group} {n[group]}", box(L, t, h, pl) if ax else box(t, L, h, pl))
    WALLS.clear()

# ---------------------------------------------------------------- THE GROUND: the Kephala hill's terraces
KOUL = []
for f in S.find(barrier="retaining_wall"):
    xs, zs = [p[0] for p in f.outer], [p[1] for p in f.outer]
    if f.area > 15 and max(xs) - min(xs) < 7 and max(zs) - min(zs) < 7 and min(xs) < -60:
        KOUL.append(((min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2, (max(xs) - min(xs) + max(zs) - min(zs)) / 4))
KOUL.sort()
assert len(KOUL) == 3, KOUL
KH = 3.3                                                          # (a kouloura's square hole in the ground, half its side)
BASIN = (-23.9, -18.6, -20.3, -15.7)                              # the Throne Room's lustral basin
NBASIN = (-25.6, -53.8, -20.6, -49.2)                             # the North Lustral Basin
holes_A = [(x - KH, z - KH, x + KH, z + KH) for x, z, _ in KOUL] + [BASIN]
ground = []
ground += tiles(-150.0, -36.0, 17.0, 80.0, holes_A)               # the hill's top: the courts and the west and south of the palace
ground += tiles(-150.0, -56.0, -4.4, -36.0, [NBASIN])             # (west of the North Entrance's passage)
ground += [(-.6, -56.0, 17.0, -36.0), (17.0, -56.0, 40.0, -8.0), (17.0, 24.0, 40.0, 80.0), (-42.0, -84.0, -28.0, -56.0)]
rects_boxes("ground", "hill", ground, BOT, 0.0, walked=True, about="the hill of KEPHALA the palace covers, its top levelled into terraces")
rects_boxes("ground", "north ground", [(-150.0, -110.0, -42.0, -56.0), (-28.0, -110.0, 40.0, -56.0), (-42.0, -110.0, -28.0, -84.0)], BOT, YN, walked=True,
            about="the ground on the north, two metres lower: the Theatral Area, the Royal Road, the North Pillar Hall")
YT = -8.8                                                         # (the terrace below the east wing, a step further down the slope)
rects_boxes("ground", "east terrace", [(63.0, -110.0, 110.0, 80.0)], BOT, YT, walked=True)
# the hillside below the palace's east edge, cut in two banks before the east wing's floor level (z outside the wing)
BANKS = [(40.0, 45.0, -2.4), (45.0, 50.0, -4.8)]
for k, (a, b, y) in enumerate(BANKS):
    rects_boxes("ground", f"east bank {k + 1}", [(a, -110.0, b, -8.0), (a, 24.0, b, 80.0)], BOT, y, walked=True,
                about="the hillside east of the palace, cut in terraces down to the east wing's floor" if k == 0 else None)
    add("ruin", f"east bank wall {k + 1}", box(.7, 102.0, .5, [P_(b - .35, y, -59.0)]), "the terraces' kerb walls" if k == 0 else None)
    add("ruin", f"east bank wall s {k + 1}", box(.7, 56.0, .5, [P_(b - .35, y, 52.0)]))
rects_boxes("ground", "east ground", [(17.0, -8.0, 40.0, 24.0), (40.0, -8.0, 50.0, 24.0), (50.0, -110.0, 63.0, 80.0)], BOT, YE, walked=True,
            about="the slope down to the Kairatos on the east, where the east wing's lowest storey opens")
A("north ramp", {"type": "prism", "plan": {"points": [[-4.4, -56.0], [-.6, -56.0], [-.6, -36.0], [-4.4, -36.0]]}, "height": 13.6, "slope": [0, .1],
                 "at": [P_(0, BOT, 0)], "walked": True}, about="the NORTH ENTRANCE passage, climbing from the north to the court between the bastions")
GROUPS["paving"].append("north ramp")

# the courts' paving
court = S.find(name="Central court")[0].outer
add("paving", "central court", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in court]}, "height": .06, "at": [P_(0, 0, 0)], "walked": True},
    about="the CENTRAL COURT as mapped: 28 by 54 m, its long axis north-south, paved with limestone and gypsum slabs")

# ---------------------------------------------------------------- THE WEST COURT: the raised walkways, the kouloures
def walkway(name, pts, w=1.4, h=.22, about=None):
    pl = {}
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0) + w * .6
        pl.setdefault(r4(L), []).append(P_((x0 + x1) / 2, 0, (z0 + z1) / 2, math.atan2(x1 - x0, z1 - z0)))
    for k, (L, p) in enumerate(sorted(pl.items())):
        add("gypsum", f"{name} {k + 1}", box(w, L, h, p), about if k == 0 else None)
walkway("west court walkway", [(-46.0, -56.5), (-50.0, -40.0), (-58.0, -26.0), (-57.0, 4.0), (-51.6, 13.2)],
        about="the WEST COURT's raised walkways of slabs: one from the Theatral Area to the West Porch")
walkway("west court walkway b", [(-118.0, 6.0), (-97.0, 4.0), (-57.4, 3.5)])
walkway("west court walkway c", [(-97.0, 4.0), (-97.0, -30.0), (-72.0, -54.0)])
A("kouloures", {"type": "ring", "count": 24, "rOuter": r4(KH * 1.42), "rInner": r4(KOUL[1][2] + .05), "height": 2.4, "y": 0, "solid": True,
                "place": [P_(x, -2.4, z) for x, z, _ in KOUL]}, about="the three KOULOURES, round pits lined with rubble, their lips flush with the court's paving, 5.3 m across and over 2 m deep (granaries, or pits for the temple's refuse)")
GROUPS["ruin"].append("kouloures")
add("ruin", "kouloura floors", {"type": "prism", "plan": {"sides": 24, "radius": r4(KOUL[1][2] + .2)}, "height": .1, "at": [P_(x, -2.5, z) for x, z, _ in KOUL]})
KR = KOUL[1][2] + .05                                              # (the pits' mouths: the paving cut round them in three rectangles)
rects_boxes("paving", "west court", tiles(-99.0, -24.0, -52.5, 16.5, [(x - a * KR, z - b * KR, x + a * KR, z + b * KR) for x, z, _ in KOUL
                                                                      for a, b in ((1.0, .42), (.42, 1.0), (.84, .84))]), 0.0, .04, walked=True,
    about="the WEST COURT's paving before the west facade")

# ---------------------------------------------------------------- THE THEATRAL AREA AND THE ROYAL ROAD (north-west, 2 m lower)
TX0, TX1, TZ0, TZ1 = -70.4, -42.2, -78.0, -62.2                   # the mapped area
add("paving", "theatral court", box(22.4, 18.0, .06, [P_(-59.2, YN, -71.0)], walked=True),
    about="the THEATRAL AREA: a paved court with broad shallow steps on two sides at right angles, where some 500 could stand")
# (Evans, Knossos excavations 1903: of the two flights the EAST was the higher, eighteen tiers, its lowest step 10 m broad; the
# SOUTH flight broader but of six steps at most, three at its west end; the bastion -- Pendlebury's 'royal box' -- in the angle)
fl, L = top_flight(-42.0, -67.0, "+x", YN, .16, 10.0, run=.45, rise=.12)
A("theatral steps east", fl, about="its EAST flight: eighteen low tiers, 10 m broad, up to the terrace")
add("paving", "theatral terrace", box(4.0, 10.0, .16, [P_(-40.0, 0, -67.0)], walked=True), about="the terrace at the east flight's head")
fl2, L2 = top_flight(-60.5, -57.6, "+z", YN, YN + 6 * .22, 19.0, run=.7, rise=.22)
A("theatral steps south", fl2, about="its SOUTH flight, broader, six tiers (seats as much as steps) under the West Court's edge, the rest lost")
GROUPS["gypsum"] += ["theatral steps east", "theatral steps south"]
add("gypsum", "theatral south terrace", box(19.0, 1.7, 6 * .22, [P_(-60.5, YN, -56.75)], walked=True), about="the strip at the south flight's head, under the West Court's edge")
add("gypsum", "theatral bastion", box(5.0, 5.0, 2.0, [P_(-45.0, YN, -59.0)]), about="the square bastion at the corner of the two flights (the 'royal box')")
add("paving", "royal road", box(52.0, 4.6, .08, [P_(-117.0, YN, -72.4)], walked=True), about="the ROYAL ROAD, paved, going west to the town and the Little Palace")
add("paving", "royal road 2", box(16.0, 4.6, .08, [P_(-78.0, YN, -72.4)], walked=True))
for z in (-74.9, -69.9):
    wall("ruin", -142.0, z, -71.0, z, YN, .5, .5, doors=[(18.0, 19.5, 0), (40.0, 41.5, 0)], lintel=False)

# ---------------------------------------------------------------- THE WEST FACADE AND THE WEST MAGAZINES
FAC = [(-57.7, -23.1), (-57.7, -15.2), (-52.1, -15.2), (-52.1, -5.7), (-51.4, -5.7), (-51.4, 10.7), (-49.6, 10.7)]
# the WEST FACADE: a projecting plinth, a course of gypsum orthostats a metre high, rubble over them, stepping back and forth
for (x0, z0), (x1, z1) in zip(FAC, FAC[1:]):
    e = .7 if abs(x1 - x0) > abs(z1 - z0) else 0.0                 # (the runs along x reach into the corners)
    ex = (lambda a, b: (a - e, b + e) if a < b else (a + e, b - e))
    xa, xb = ex(x0, x1) if e else (x0, x1)
    wall("gypsum", xa, z0, xb, z1, 0.0, .3, 1.4)
    wall("orthostats", xa, z0, xb, z1, .3, 1.0, 1.1)
    wall("ruin", x0, z0, x1, z1, 1.3, .5, .9)
wall("gypsum", -57.7, -23.1, -37.6, -23.1, 0.0, 1.7, 1.0)
MZ0, MZ1, MX0, MX1 = -22.6, 10.2, -50.8, -37.6
NM = 14; PITCH = (MZ1 - MZ0) / NM
for i in range(NM + 1):
    z = MZ0 + PITCH * i
    x0 = -57.0 if z < -15.2 else -51.6 if z < -5.7 else -50.9
    wall("ruin", x0, z, MX1, z, 0.0, r4(1.2 + .8 * R.random()), .5)
for k, (za, zb) in enumerate(zip([MZ0 - .35] + [MZ0 + PITCH * (i + .5) + .5 for i in range(NM)], [MZ0 + PITCH * (i + .5) - .5 for i in range(NM)] + [17.0])):
    wall("ruin", MX1 + .35, za, MX1 + .35, zb, 0.0, r4(1.6 + .6 * R.random()), .7)
wall("ruin", -33.95, -23.1, -33.95, 17.0, 0.0, 1.9, .7, doors=[(4.0, 5.4, 0), (9.0, 10.4, 0), (14.0, 15.4, 0), (23.0, 24.6, 0), (33.0, 34.4, 0)], lintel=False)
wall("ruin", -50.2, 17.0, -33.6, 17.0, 0.0, 1.4, .7, doors=[(9.5, 11.0, 0)], lintel=False)
add("paving", "long corridor", box(2.8, 39.6, .05, [P_(-35.65, 0, -3.3)], walked=True), about="the LONG CORRIDOR, the magazines' doors on its west side")
pith = []
for i in range(NM):
    if i % 3 == 2: continue
    zc = MZ0 + PITCH * (i + .5)
    n = 4 if i % 2 else 2
    for j in range(n):
        pith.append(P_(MX1 - 1.3 - 2.25 * j, 0, zc - PITCH / 2 + .25 + .41, R.random() * 6))      # (to the north side: a way past them)
GROUPS["pithoi"] += minoan.pithoi(D, "pithoi", pith, H=1.5, R=.38, bands=1, sides=8,
                                  about="the PITHOI, the great jars of oil and grain, still standing in the West Magazines, rope bands moulded round them")

# ---------------------------------------------------------------- THE WEST PORCH AND THE CORRIDOR OF THE PROCESSION
cols = minoan.columns(D, "west porch column", [(-50.5, 0, 13.8)], 3.6, r=.32)
for k in cols: GROUPS[k] += cols[k]
add("gypsum", "west porch roof", box(3.2, 6.6, .45, [P_(-50.5, 3.6, 13.8)]))
add("recon", "west porch wall", box(.8, 6.6, 4.05, [P_(-48.8, 0, 13.8)]))
add("paving", "procession corridor", box(5.0, 28.0, .05, [P_(-53.1, 0, 31.0)], walked=True),
    about="the CORRIDOR OF THE PROCESSION, from the West Porch south and round to the South Propylaeum, once painted with five hundred figures")
add("paving", "procession corridor 2", box(15.0, 3.2, .05, [P_(-43.1, 0, 43.0)], walked=True))
wall("ruin", -56.0, 16.5, -56.0, 45.2, 0.0, 1.1, .8, doors=[(12.0, 13.5, 0)], lintel=False)
wall("ruin", -50.2, 17.4, -50.2, 41.0, 0.0, .9, .8, doors=[(8.0, 9.4, 0)], lintel=False)
wall("ruin", -56.0, 45.0, -35.0, 45.0, 0.0, 1.0, .8, doors=[(6.0, 7.4, 0)], lintel=False)
wall("ruin", -49.8, 41.0, -35.0, 41.0, 0.0, .8, .8)

# ---------------------------------------------------------------- THE THRONE ROOM AND THE STOREY OVER IT (Evans)
TH0, TH1, TZA, TZB = -24.8, -11.2, -23.9, -15.1                  # the roofed block: antechamber (east) and Throne Room
UP = 4.4
wall("recon", TH0, TZA + .3, TH1, TZA + .3, 0.0, UP, .6)                                   # north
wall("recon", TH0, TZB - .3, TH1, TZB - .3, 0.0, UP, .6)                                   # south
wall("recon", TH0 + .3, TZA, TH0 + .3, TZB, 0.0, UP, .6, doors=[(1.5, 2.7, 2.2)])          # west, a door to the inner shrine
wall("recon", -17.2, TZA + .6, -17.2, TZB - .6, 0.0, UP, .6, doors=[(1.6, 3.4, 2.6), (4.2, 6.0, 2.6)])   # the two double doors
wall("recon", TH1 - .3, TZA + .6, TH1 - .3, TZB - .6, 0.0, UP, .6, doors=[(.5, 2.1, 2.8), (2.95, 4.55, 2.8), (5.4, 7.0, 2.8)])  # to the court
add("recon", "upper floor", box(TH1 - TH0, TZB - TZA, SLAB, [P_((TH0 + TH1) / 2, UP, (TZA + TZB) / 2)], walked=True),
    about="the floor of the storey over the Throne Room, as Evans rebuilt it")
rects_boxes("paving", "throne room floor", tiles(TH0, TZA, TH1, TZB, [BASIN]), 0.0, .04, walked=True)
# the room's own furniture, gypsum
TX = -21.0
TF = TZA + .66                                                     # (the fresco's face on the north wall)
# the back: one upright slab, its outline swelling twice on each side and rising to a peak (a profile drawn in the wall's plane)
TB = [(.25, 0), (.25, .44), (.29, .52), (.31, .62), (.26, .70), (.24, .76), (.29, .84), (.28, .92), (.18, .98), (.08, 1.02), (0, 1.1)]
add("gypsum", "throne back", {"type": "screen", "outline": [[r4(x), r4(y)] for x, y in TB + [(-x, y) for x, y in reversed(TB[:-1])]], "t": .14,
                              "at": [P_(TX, 0, TF + .14)]},
    about="the THRONE: a high-backed chair of gypsum, its back one upright slab with a wavy, leaf-like outline, against the north wall")
# the seat: its side profile run across the chair (turned a quarter: the profile's x runs out into the room), the top dished
SEAT = [(0, 0), (0, .5), (-.06, .45), (-.16, .41), (-.30, .40), (-.42, .42), (-.48, .46), (-.5, .44), (-.5, .26), (-.44, .2), (-.44, 0)]
add("gypsum", "throne seat", {"type": "screen", "outline": [[r4(x), r4(y)] for x, y in SEAT], "t": .5, "at": [P_(TX + .25, 0, TF + .14, Q)]})
add("gypsum", "benches", box(2.1, .55, .45, [P_(TX - 1.5 - .4, 0, TZA + .6 + .28), P_(TX + 1.5 + .4, 0, TZA + .6 + .28)]),
    about="the gypsum BENCHES on either side of the throne and along the walls")
add("gypsum", "benches w", box(.55, 2.6, .45, [P_(TH0 + .6 + .28, 0, TZA + .6 + 1.6)]))
add("gypsum", "antechamber benches", box(4.6, .5, .45, [P_(-14.2, 0, TZA + .6 + .25), P_(-14.2, 0, TZB - .6 - .25)]))
add("gypsum", "porphyry basin", {"type": "loft", "axis": "y", "sides": 14, "at": [P_(-14.2, 0, (TZA + TZB) / 2)],
                                 "sections": [{"s": 0, "a": .3, "b": .3}, {"s": .25, "a": .55, "b": .55}, {"s": .45, "a": .75, "b": .75}]},
    about="the stone basin set in the antechamber's middle")
# the griffins on the north wall
add("fresco", "griffin fresco", box(6.6, .05, 1.8, [P_(-20.85, .55, TZA + .63)]),
    about="the GRIFFINS fresco: wingless griffins couched among lilies on either side of the throne, on a red ground (Gillieron's copy)")
# the lustral basin: sunk 1.1 m, a dog-leg of six steps, the balustrade with its column
LB = -1.1
add("gypsum", "lustral basin floor", box(BASIN[2] - BASIN[0], BASIN[3] - BASIN[1], .1, [P_((BASIN[0] + BASIN[2]) / 2, LB - .1, (BASIN[1] + BASIN[3]) / 2)], walked=True),
    about="the LUSTRAL BASIN opposite the throne, a sunken room lined with gypsum")
for (a, b, c, d) in [(BASIN[0], BASIN[1], BASIN[2], BASIN[1] + .08), (BASIN[0], BASIN[3] - .08, BASIN[2], BASIN[3]), (BASIN[0], BASIN[1], BASIN[0] + .08, BASIN[3]), (BASIN[2] - .08, BASIN[1], BASIN[2], BASIN[3])]:
    add("gypsum", f"lustral lining {len(GROUPS['gypsum'])}", box(c - a, d - b, -LB, [P_((a + c) / 2, LB, (b + d) / 2)]))
fl, L = top_flight(BASIN[2] - .08, BASIN[1] + .58, "+x", LB, 0.0, 1.0, run=.32, rise=.19)
A("lustral basin steps", fl, about="the six steps down into it")
GROUPS["gypsum"].append("lustral basin steps")
add("gypsum", "lustral balustrade", box(BASIN[2] - BASIN[0] - 1.1 - .08, .3, .9, [P_((BASIN[0] + BASIN[2] - 1.1) / 2 - .04, 0, BASIN[1] - .15)]),
    about="its balustrade on the throne room's floor")
add("gypsum", "lustral balustrade e", box(.3, BASIN[3] - BASIN[1] - 1.2, .9, [P_(BASIN[2] + .15, 0, (BASIN[1] + 1.2 + BASIN[3]) / 2)]))
cols = minoan.columns(D, "lustral column", [(BASIN[0] + 1.1, .9, BASIN[1] - .15)], UP - .9, r=.17, base=False)
for k in cols: GROUPS[k] += cols[k]
# the inner shrine behind, in ruin
wall("ruin", -33.7, -25.4, TH0, -25.4, 0.0, 1.2, .6)
wall("ruin", -33.4, -25.4, -33.4, -15.2, 0.0, 1.0, .6, doors=[(4.0, 5.2, 0)], lintel=False)
wall("ruin", -33.7, -15.2, TH0, -15.2, 0.0, .9, .6, doors=[(3.0, 4.2, 0)], lintel=False)
wall("ruin", -29.0, -25.2, -29.0, -15.4, 0.0, .8, .5, doors=[(3.6, 4.8, 0)], lintel=False)
# the upper storey: an open hall to the court on three red columns, its back and side walls, the roof
UX0 = -19.6
cols = minoan.columns(D, "upper hall", [(TH1 - .7, UP + SLAB, z) for z in (-22.0, -19.5, -17.0)], 3.4, r=.3,
                      about="the storey over the Throne Room as Evans rebuilt it: an open hall on three red columns, looking over the court")
for k in cols: GROUPS[k] += cols[k]
wall("recon", UX0, TZA + .3, TH1, TZA + .3, UP + SLAB, 3.4, .6)
wall("recon", UX0 + .3, TZA + .6, UX0 + .3, TZB, UP + SLAB, 3.4, .6, doors=[(3.0, 4.4, 2.4)])
add("recon", "upper hall roof", box(TH1 - UX0 + .4, TZB - TZA + .2, .45, [P_((UX0 + TH1) / 2 + .2, UP + SLAB + 3.4, (TZA + TZB) / 2 - .1)]))
add("black", "upper hall beam", box(.75, TZB - TZA + .2, .4, [P_(TH1 - .7, UP + SLAB + 3.0, (TZA + TZB) / 2 - .1)]))
add("red", "throne block band", box(.1, TZB - TZA, .45, [P_(TH1 + .02, UP - .45, (TZA + TZB) / 2)]), about="the red band under the upper floor")
wall("ruin", TH0, TZA + .3, UX0, TZA + .3, UP + SLAB, .8, .6)
wall("ruin", TH0 + .3, TZA + .6, TH0 + .3, TZB, UP + SLAB, .8, .6)
# THE STEPPED PORTICO: the broad stair from the court up to that storey
SZ0, SZ1 = -14.8, -9.5
fl, L = top_flight(-19.4, (SZ0 + SZ1) / 2 - .0, "-x", 0.0, UP + SLAB, SZ1 - SZ0, run=.32, rise=.18)
A("stepped portico", fl, about="the broad STAIR from the court up to the storey over the Throne Room")
GROUPS["gypsum"].append("stepped portico")
add("recon", "stair landing", box(TH0 * -1 - 19.4 + .0, SZ1 - SZ0 + .6, UP + SLAB, [P_((TH0 - 19.4) / 2, 0, (SZ0 + SZ1) / 2 - .3)], walked=True))
add("recon", "stair wall", box(8.2, .6, 2.6, [P_(-15.3, 0, SZ1 + .3)]))
add("recon", "stair wall 2", box(5.0, .6, 2.2, [P_(-16.9, 2.6, SZ1 + .3)]))
add("recon", "landing parapet", box(TH0 * -1 - 19.4, .4, 1.0, [P_((TH0 - 19.4) / 2, UP + SLAB, SZ1 + .2)]))

# ---------------------------------------------------------------- THE TRIPARTITE SHRINE AND THE MAGAZINE OF THE MEDALLION PITHOI
add("gypsum", "shrine stylobate", box(1.6, 13.0, .35, [P_(-12.0, 0, -2.25)]), about="the TRIPARTITE SHRINE's front on the court, in ruin to its stylobate and column bases")
add("gypsum", "shrine column bases", {"type": "column", "radius": .42, "height": .2, "sides": 12, "at": [P_(-12.0, .35, z) for z in (-6.0, -2.25, 1.5)]})
wall("ruin", -20.4, -8.8, -11.6, -8.8, 0.0, 1.3, .6)
wall("ruin", -20.4, 4.3, -11.6, 4.3, 0.0, 1.0, .6)
wall("ruin", -20.4, -8.8, -20.4, 4.3, 0.0, 1.4, .6, doors=[(5.0, 6.2, 0)], lintel=False)
wall("ruin", -16.0, -8.6, -16.0, 4.1, 0.0, .7, .5, doors=[(2.0, 3.2, 0), (9.0, 10.2, 0)], lintel=False)
wall("ruin", -31.8, 3.9, -24.4, 3.9, 0.0, 1.2, .6, doors=[(3.0, 4.2, 0)], lintel=False)
wall("ruin", -31.6, 3.9, -31.6, 20.6, 0.0, 1.1, .6)
wall("ruin", -24.6, 3.9, -24.6, 20.6, 0.0, 1.0, .6, doors=[(12.0, 13.2, 0)], lintel=False)
wall("ruin", -31.8, 20.6, -24.4, 20.6, 0.0, .8, .6)
GROUPS["pithoi"] += minoan.pithoi(D, "medallion pithoi", [P_(-28.1, 0, z, z) for z in (5.6, 7.8, 10.0, 12.2, 15.0, 17.6)], H=1.9, R=.62, bands=3,
                                  about="the MAGAZINE OF THE MEDALLION PITHOI: tall jars with rows of round stamped bosses")
# the giant pithoi of the north-east magazines
GROUPS["pithoi"] += minoan.pithoi(D, "giant pithoi", [P_(19.4 + 2.0 * c, 0, -23.0 + 2.2 * r, c + r) for c in range(3) for r in range(3)], H=2.1, R=.68, bands=3,
                                  about="the GIANT PITHOI of the north-east magazines, taller than a man")
wall("ruin", 17.6, -25.0, 25.8, -25.0, 0.0, 1.3, .6)
wall("ruin", 17.6, -15.6, 25.8, -15.6, 0.0, 1.0, .6, doors=[(1.0, 2.2, 0)], lintel=False)
wall("ruin", 25.8, -25.0, 25.8, -15.6, 0.0, 1.2, .6)

# ---------------------------------------------------------------- THE NORTH ENTRANCE: the west bastion and its portico, the bull relief
BX0, BX1, BZ0, BZ1, BY = -11.0, -4.35, -50.0, -38.0, 1.4
add("gypsum", "west bastion", box(BX1 - BX0, BZ1 - BZ0, BY - YN, [P_((BX0 + BX1) / 2, YN, (BZ0 + BZ1) / 2)], walked=True),
    about="the WEST BASTION of the North Entrance, gypsum and limestone ashlar rising from the passage (Evans's rebuilding)")
add("recon", "bastion portico back", box(.6, BZ1 - BZ0, 3.2, [P_(BX0 + .3, BY, (BZ0 + BZ1) / 2)]))
add("recon", "bastion portico end", box(2.4, .6, 3.2, [P_(BX0 + .6 + 1.2, BY, BZ0 + .3)]))
add("recon", "bastion portico pier", box(.8, .8, 3.2, [P_(BX1 - .7, BY, BZ0 + .4)]))
cols = minoan.columns(D, "bastion portico", [(BX1 - .7, BY, z) for z in (-46.0, -42.0, -38.6)], 3.2, r=.3,
                      about="the PORTICO over the bastion, open to the passage on red MINOAN COLUMNS (narrowing to the foot, black cushion capitals)")
for k in cols: GROUPS[k] += cols[k]
add("recon", "bastion portico roof", box(BX1 - BX0 + .3, BZ1 - BZ0 + .3, .45, [P_((BX0 + BX1) / 2 + .15, BY + 3.2, (BZ0 + BZ1) / 2 + .15)]))
add("black", "bastion portico beam", box(.75, BZ1 - BZ0, .4, [P_(BX1 - .7, BY + 2.8, (BZ0 + BZ1) / 2)]))
add("red", "bastion portico band", box(.08, BZ1 - BZ0 + .3, .35, [P_(BX1 + .17, BY + 3.25, (BZ0 + BZ1) / 2 + .15)]))
add("fresco", "bull fresco", box(.06, 8.6, 2.2, [P_(BX0 + .63, BY + .5, -44.4)]),
    about="the CHARGING BULL relief (a cast of the painted stucco) on the portico's back wall: the bull galloping, head down, an olive tree behind")
BXr = BX0 + .75
# the bull: a relief, his outline in the wall's plane (u along the wall, + toward the entrance; v up from the fresco's foot)
# in the flying gallop -- forelegs stretched forward, hind legs back -- his head lowered, mouth open, tail raised; a rounded
# body swelling out of the slab
BU = [(-1.40, 1.38), (-1.55, 1.55), (-1.70, 1.80), (-1.62, 2.02), (-1.50, 2.05), (-1.58, 1.86), (-1.46, 1.62), (-1.32, 1.44),     # rump, the tail up
      (-0.8, 1.45), (0.0, 1.50), (0.55, 1.62), (0.85, 1.56), (1.10, 1.42), (1.25, 1.30),                                     # back, withers, neck
      (1.55, 1.05), (1.80, .88), (1.88, .78), (1.82, .70), (1.62, .71), (1.80, .62), (1.62, .55), (1.30, .62), (1.0, .55), (0.85, .52),   # the head down, mouth open, dewlap
      (1.15, .45), (1.55, .36), (1.95, .27), (2.04, .20), (1.96, .13), (1.5, .20), (1.05, .30), (0.7, .42),                    # the near foreleg, stretched
      (0.3, .50), (-0.4, .52), (-0.9, .60), (-1.3, .42), (-1.7, .25), (-2.0, .16), (-2.08, .24), (-1.75, .36), (-1.45, .60), (-1.45, .95)]  # belly, the near hind leg
BL = [[(0.55, .50), (1.0, .34), (1.45, .12), (1.56, .06), (1.46, .02), (0.9, .22), (0.45, .42)],
      [(-0.75, .55), (-1.25, .26), (-1.62, .07), (-1.74, .05), (-1.70, .13), (-1.28, .40), (-1.0, .62)]]
BV, BF = BY + .6, BX0 + .66                                        # (his foot line; the fresco's face)
bu = lambda pts: [[r4(-u), r4(v)] for u, v in pts]                 # (turned a quarter: the outline's x runs along -z)
A("bull body", {"type": "screen", "outline": bu(BU), "t": .14, "at": [P_(BF + .14, BV, -44.0, Q)]},
  about="the CHARGING BULL in painted relief: in the flying gallop, his head lowered, mouth open, horns forward, tail raised")
A("bull far legs", {"type": "screen", "outline": bu(BL[0]), "t": .07, "at": [P_(BF + .07, BV, -44.0, Q)]})
A("bull far hind", {"type": "screen", "outline": bu(BL[1]), "t": .07, "at": [P_(BF + .07, BV, -44.0, Q)]})
A("bull barrel", {"type": "loft", "axis": "z", "sides": 10, "smooth": 1, "at": [P_(BF, BV, -44.0)],
                  "sections": [{"s": -1.35, "u": 0, "v": 1.05, "a": .08, "b": .3}, {"s": -.9, "u": 0, "v": 1.0, "a": .2, "b": .42}, {"s": .4, "u": 0, "v": 1.08, "a": .24, "b": .46},
                               {"s": 1.0, "u": 0, "v": 1.08, "a": .2, "b": .36}, {"s": 1.55, "u": 0, "v": .92, "a": .14, "b": .17}, {"s": 1.8, "u": 0, "v": .8, "a": .06, "b": .08}]})
add("black", "bull eye", box(.04, .09, .07, [P_(BF + .155, BV + .92, -44.0 + 1.5)]))
for s_ in (-1, 1):
    A(f"bull horn {'1' if s_ < 0 else '2'}", {**horn_loft([(BF + .14 + s_ * .07, BV + 1.2, -44.0 + 1.28), (BF + .16 + s_ * .11, BV + 1.25, -44.0 + 1.46), (BF + .16 + s_ * .09, BV + 1.29, -44.0 + 1.66)],
                                                          .06, .02, axis="z", sides=6, even=True), "at": [P_(0, 0, 0)]})
GROUPS["wood"] += ["bull body", "bull far legs", "bull far hind", "bull barrel", "bull horn 1", "bull horn 2"]
fl, L = top_flight(-8.4, BZ1, "-z", 0.0, BY, 2.2, run=.3, rise=.175)
A("bastion stair", fl, about="steps up from the terrace to the portico")
GROUPS["gypsum"].append("bastion stair")
add("gypsum", "east bastion", box(5.4, 10.0, 2.6, [P_(2.1, YN, -45.0)]), about="the EAST BASTION across the passage, in ruin")
# the North Pillar Hall at the passage's foot
add("ruin", "north pillar hall piers", box(.9, .9, 1.4, [P_(x, YN, z) for x in (-11.2, -7.8, 1.6, 5.0) for z in (-66.0, -63.0, -60.0)]),
    about="the NORTH PILLAR HALL (Evans's 'Customs House'): the stumps of its square pillars")
wall("ruin", -14.0, -68.5, 8.0, -68.5, YN, .9, .7, doors=[(7.5, 14.0, 0)], lintel=False)
wall("ruin", -14.0, -68.5, -14.0, -57.5, YN, 1.1, .7)
wall("ruin", 8.0, -68.5, 8.0, -57.5, YN, .8, .7, doors=[(3.0, 4.4, 0)], lintel=False)
# the North Lustral Basin, sunk to the north ground's level
NX0, NZ0, NX1, NZ1 = NBASIN
NBY = -1.2
add("gypsum", "north basin floor", box(NX1 - NX0, NZ1 - NZ0, .1, [P_((NX0 + NX1) / 2, NBY - .1, (NZ0 + NZ1) / 2)], walked=True),
    about="the NORTH LUSTRAL BASIN, a sunken room reached by a dog-leg of steps (Evans rebuilt its balustrade and columns)")
fl, L = top_flight(NX1, NZ1 - .72, "+x", NBY, 0.0, 1.2, run=.3, rise=.2)
A("north basin steps", fl); GROUPS["gypsum"].append("north basin steps")
for (a, b, c, d) in [(NX0, NZ0, NX1, NZ0 + .1), (NX0, NZ0, NX0 + .1, NZ1), (NX1 - .1, NZ0, NX1, NZ1 - 1.32), (NX0, NZ1 - .1, NX1, NZ1)]:
    add("gypsum", f"north basin lining {len(GROUPS['gypsum'])}", box(c - a, d - b, -NBY, [P_((a + c) / 2, NBY, (b + d) / 2)]))
add("gypsum", "north basin parapet", box(NX1 - NX0 + .7, .35, .9, [P_((NX0 + NX1) / 2, 0, z) for z in (NZ0 - .17, NZ1 + .17)]))
add("gypsum", "north basin parapet w", box(.35, NZ1 - NZ0, .9, [P_(NX0 - .17, 0, (NZ0 + NZ1) / 2)]))
add("gypsum", "north basin parapet e", box(.35, NZ1 - NZ0 - 1.2, .9, [P_(NX1 + .17, 0, (NZ0 + NZ1 - 1.2) / 2)]))
cols = minoan.columns(D, "north basin", [(NX0 + 1.0, .9, NZ1 + .17), (NX1 - 1.0, .9, NZ1 + .17)], 1.9, r=.17, base=False)
add("black", "north basin beam", box(NX1 - NX0 - 1.2, .45, .3, [P_((NX0 + NX1) / 2, 2.8, NZ1 + .17)]))
for k in cols: GROUPS[k] += cols[k]

# ---------------------------------------------------------------- THE SOUTH: the Propylaeum, the South Entrance, the great horns
PX0, PX1, PZ0, PZ1 = -34.9, -26.6, 29.7, 40.6
add("paving", "propylaeum floor", box(PX1 - PX0, PZ1 - PZ0, .06, [P_((PX0 + PX1) / 2, 0, (PZ0 + PZ1) / 2)], walked=True))
for x in (PX0 + .35, PX1 - .35):
    wall("recon", x, PZ0, x, PZ1, 0.0, 4.6, .7)
cols = minoan.columns(D, "propylaeum", [(x, 0, z) for x in (PX0 + 2.9, PX1 - 2.9) for z in (PZ0 + 1.0, PZ1 - 1.0)], 4.15, r=.4,
                      about="the SOUTH PROPYLAEUM, the monumental gateway Evans rebuilt: a pair of great columns at each end")
for k in cols: GROUPS[k] += cols[k]
add("recon", "propylaeum roof", box(PX1 - PX0 + .4, PZ1 - PZ0, .5, [P_((PX0 + PX1) / 2, 4.6, (PZ0 + PZ1) / 2)]))
add("black", "propylaeum beams", box(PX1 - PX0 - 1.4, .9, .45, [P_((PX0 + PX1) / 2, 4.15, z) for z in (PZ0 + 1.0, PZ1 - 1.0)]))
add("fresco", "procession fresco", box(.05, 8.0, 2.0, [P_(PX0 + .73, .7, (PZ0 + PZ1) / 2)]),
    about="the PROCESSION fresco (the Cup-bearer and his companions bringing gifts), a copy on the propylaeum's west wall")
add("fresco", "procession fresco e", box(.05, 8.0, 2.0, [P_(PX1 - .73, .7, (PZ0 + PZ1) / 2)]))
GROUPS["horns"] += minoan.horns(D, "great horns", [P_(-30.75, .9, 47.6)], 2.3,
                                about="the great HORNS OF CONSECRATION, set up again on the south front (Mount Juktas behind them)")
add("gypsum", "great horns plinth", box(4.6, 1.6, .9, [P_(-30.75, 0, 47.6)]))
# the South Entrance's corridor and the relief of the 'Prince of the Lilies'
wall("recon", -9.3, 25.8, -9.3, 39.0, 0.0, 3.0, .8)
wall("ruin", -2.2, 25.8, -2.2, 39.0, 0.0, 1.1, .8, doors=[(6.0, 7.4, 0)], lintel=False)
add("red", "south entrance band", box(.85, 13.2, .3, [P_(-9.3, 3.0, 32.4)]))
add("fresco", "prince fresco", box(.05, 3.2, 2.2, [P_(-8.88, .5, 31.0)]), about="the 'PRINCE OF THE LILIES' relief (a cast) on the South Entrance's west wall")

# ---------------------------------------------------------------- THE EAST WING: the Grand Staircase, its light well, the Hall of the Double Axes
# the stair: three storeys, two flights each, round a spine wall; the light well beside it on the east
LB_X, LA_X, W2, GAP, RUN, RISE, DEP = 18.2, 20.7, 2.0, .5, .3, .18, 1.8       # (the lanes' middles: B, the return flights, by the court; A by the light well)
FZ = -1.0                                                          # (the flights' foot: the storey landings lie north of it)
A("grand staircase", switchback([10] * 6, RISE, RUN, W2, GAP, DEP, [LA_X, YE, FZ, -Q]),
  about="the GRAND STAIRCASE: flights of gypsum steps going back and forth round a spine wall, from the east wing's lowest floor up past the court to the storey Evans rebuilt over it")
GROUPS["gypsum"].append("grand staircase")
SX0, SX1, SZ0g, SZ1g = LB_X - W2 / 2, LA_X + W2 / 2, FZ - DEP, FZ + 10 * RUN + DEP      # 17.2..21.7, -2.8..3.8
add("recon", "stair spine", box(GAP, 10 * RUN, 4 * 3.6 / 4 * 3 + 1.0, [P_((LB_X + LA_X) / 2, YE, FZ + 5 * RUN)]),
    about="the solid spine wall between the flights, from the lowest floor up to the top landing")
PW = .6                                                            # (the parapet's width, on the light well's side of lane A)
WX0, WX1 = SX1 + PW, SX1 + PW + 3.8                                # the LIGHT WELL beside it: a shaft 3.8 by 6.6 m
CAN = 3.6 + 2.8                                                    # (the canopy's underside over the stairwell)
# the parapet between lane A and the light well, a storey at a time (so each is built after what it stands on): level on the
# landings, STEPPING DOWN with the flight (a piece to every two treads, its top a metre over them); a red column on it at the
# landing, the flight's middle and the half landing, carrying the parapet of the storey above
PX = SX1 + PW / 2
for k in range(4):
    L0 = YE + 3.6 * k
    pl = [P_(PX, L0 - .4, SZ0g + DEP / 2)]
    if k < 3:
        pl += [P_(PX, L0 + 1.8 - .4, SZ1g - DEP / 2)]
        pl += [P_(PX, L0 + 2 * RISE * (i + 1) - .4, FZ + RUN * (2 * i + 1)) for i in range(5)]
    add("recon", f"stair parapet {k + 1}", box(PW, DEP, 1.4, pl[:2]),
        "the parapet on the light well's side, stepping down with the flights" if k == 0 else None)
    if k == 3: break
    add("recon", f"stair parapet steps {k + 1}", box(PW, 2 * RUN, 1.4, pl[2:]))
    pts = [(PX, L0 + 1.0, SZ0g + DEP / 2), (PX, L0 + 6 * RISE + 1.0, FZ + 5 * RUN), (PX, L0 + 2.8, SZ1g - DEP / 2)]
    if k < 2:
        cols = minoan.columns(D, f"grand staircase {k + 1}", pts, 2.2, r=.2, base=False,
                              about="the Grand Staircase's red COLUMNS standing on the stepped parapet beside the light well, storey over storey" if k == 0 else None)
        for g in cols: GROUPS[g] += cols[g]
    else:
        for i, (x, y, z) in enumerate(pts):
            cols = minoan.columns(D, f"grand staircase {k + 1}{'abc'[i]}", [(x, y, z)], 2.2 if i == 0 else CAN - y, r=.2, base=False)
            for g in cols: GROUPS[g] += cols[g]
cols = minoan.columns(D, "stair top", [(PX, 4.6, SZ0g + DEP / 2)], CAN - 4.6, r=.2, base=False)
for k in cols: GROUPS[k] += cols[k]
# EVANS'S ROOFS, cut back to what he rebuilt: the Grand Staircase's block with the light well, the corridor east from it
# (the 'Hall of the Colonnades' and the upper east-west corridor) to the Hall of the Double Axes and its Upper Hall; the Queen's
# Megaron roofed at the middle storey. Each slab ends on its walls' outer faces. Everything else is open ruin.
EX0, EX1, EZ0, EZ1 = 17.0, 58.4, -8.0, 24.3
add("paving", "east wing lower floor", box(EX1 - EX0 + 2.0, EZ1 - EZ0, .05, [P_((EX0 + EX1) / 2 + 1.0, YE, (EZ0 + EZ1) / 2)], walked=True),
    about="the lowest storey's floors, gypsum slabs")
LW2 = (34.6, 13.0, 37.8, 20.0)                                    # the Queen's Megaron's light well
GS = (EX0, EZ0, WX1 + .6, SZ1g + .6)                               # the Grand Staircase's block
PASS = (WX1 + .6, EZ0, 41.7, SZ0g)                                 # the north corridor east of it to the Upper Hall, roofed a storey down
PASS2 = (WX1 + .6, -.4, 41.7, 3.0)                                 # the passage beside it; a light well between the two
PLINK = (WX1 + .6, SZ0g, 30.0, -.4)                                # (joined at the west end, over the landing)
HDA = (41.7, -.4, EX1, 13.9)                                       # the Hall of the Double Axes
MEG = (21.6, 12.4, LW2[0], 20.6)                                   # the Queen's Megaron
HOLES = [(SX0 - .02, SZ0g, WX0, SZ1g), (WX0, SZ0g, WX1, SZ1g)]
def cut(rect):
    return tiles(*rect, [h for h in HOLES if h[0] < rect[2] and h[2] > rect[0] and h[1] < rect[3] and h[3] > rect[1]])
MID = [GS, PASS, PASS2, PLINK, HDA, MEG]; TOP = [GS, HDA]
rects_boxes("recon", "east wing middle floor", [r for c in (GS, PASS, PASS2, PLINK, HDA) for r in cut(c)], YM - SLAB, YM, walked=True,
            about="the floors of the east wing's middle storey, Evans's concrete slabs on the Minoan walls")
add("recon", "corridor well parapets", box(41.7 - 30.0, .3, .9, [P_(35.85, YM, SZ0g + .15), P_(35.85, YM, -.4 - .15)]),
    about="the parapets round the light well between the corridor roofs")
add("recon", "stairwell west wall", box(.4, SZ1g - SZ0g + .6, -YE, [P_(EX0 - .2, YE, (SZ0g + SZ1g) / 2 + .3)]),
    about="the stairwell's west wall, cut into the hill under the court")
add("recon", "queens megaron roof", box(MEG[2] - MEG[0], MEG[3] - MEG[1], SLAB, [P_((MEG[0] + MEG[2]) / 2, YM - SLAB, (MEG[1] + MEG[3]) / 2)]),
    about="the roof Evans set over the Queen's Megaron")
rects_boxes("recon", "east wing court floor", cut(GS), -SLAB, 0.0, walked=True)
add("recon", "double axes roof", box(HDA[2] - HDA[0], HDA[3] - HDA[1], SLAB, [P_((HDA[0] + HDA[2]) / 2, -SLAB, (HDA[1] + HDA[3]) / 2)]),
    about="the roof Evans set over the Upper Hall of the Double Axes")
# a red band round each roof's edge
bands = []
for (a, b, c, d), y in [(GS, 0.0), (PASS, YM), (PASS2, YM), (HDA, 0.0), (MEG, YM)]:
    bands += [(c - a + .16, .08, ((a + c) / 2, y, b - .04)), (c - a + .16, .08, ((a + c) / 2, y, d + .04)), (.08, d - b, (a - .04, y, (b + d) / 2)), (.08, d - b, (c + .04, y, (b + d) / 2))]
by = {}
for w, l, (x, y, z) in bands: by.setdefault((r4(w), r4(l)), []).append(P_(x, y - .32, z))
for k, ((w, l), pl) in enumerate(sorted(by.items())):
    add("red", f"roof bands {k + 1}", box(w, l, .28, pl), "the red band round the edge of each of Evans's slabs" if k == 0 else None)
def under(rects, x, z): return any(a <= x <= c and b <= z <= d for a, b, c, d in rects)
def wall_cov(g, x0, z0, x1, z1, y0, h, t, doors=(), cover=(), drop=False):
    """a wall full height where a roof is over it (cover), else broken to a ruin's height -- or left out (drop: a storey that
    stands only where Evans rebuilt it)"""
    ax = abs(x1 - x0) >= abs(z1 - z0)
    a0, a1 = (min(x0, x1), max(x0, x1)) if ax else (min(z0, z1), max(z0, z1))
    cuts = sorted({a0, a1, *[v for c in cover for v in ((c[0], c[2]) if ax else (c[1], c[3])) if a0 < v < a1]})
    for u, v in zip(cuts, cuts[1:]):
        m = (u + v) / 2
        cov = under(cover, m, (z0 + z1) / 2) if ax else under(cover, (x0 + x1) / 2, m)
        if not cov and drop: continue
        dd = [(max(0, d0 - (u - a0)), min(v - u, d1 - (u - a0)), hd) for d0, d1, hd in doors if d1 > u - a0 and d0 < v - a0]
        hh = h if cov else round(.9 + 1.6 * R.random(), 1)
        if ax: wall(g if cov else "ruin", u, z0, v, z1, y0, hh, t, doors=dd, lintel=cov)
        else: wall(g if cov else "ruin", x0, u, x1, v, y0, hh, t, doors=dd, lintel=cov)
# the walls of the two lower storeys: the lowest full height under a roof, in ruin elsewhere; the middle one only under Evans's roofs
def east_walls(y0, h, upper=False):
    g = "recon"
    wall = (lambda *a, **k: wall_cov(*a, **k, cover=TOP, drop=True)) if upper else (lambda *a, **k: wall_cov(*a, **k, cover=MID))
    wall(g, WX1 + .3, SZ0g, WX1 + .3, SZ1g + .6, y0, h, .6, doors=[(3.0, 4.6, 2.4)])                                      # the light well's east wall: the passage
    wall(g, EX0, SZ1g + .3, WX1 + .6, SZ1g + .3, y0, h, .6, doors=[(WX0 - EX0, WX0 - EX0 + 1.6, 2.4)] if not upper else [])  # its south wall: the dog's-leg corridor
    wall(g, WX1 + .3, EZ0, WX1 + .3, SZ0g - .6, y0, h, .6, doors=[(1.8, 3.4, 2.4)])                                        # the north corridor goes on east
    wall(g, WX1 + .3, SZ0g - .3, 40.0, SZ0g - .3, y0, h, .6, doors=[(2.0, 3.6, 2.4)])                                      # its south wall
    wall(g, 40.0, EZ0, 40.0, SZ0g - .6, y0, h, .6, doors=[(1.8, 3.4, 2.4)])                                                # its east end
    wall(g, WX1 + .6, 2.7, 42.0, 2.7, y0, h, .6, doors=[(5.0, 6.6, 2.4)])                                                  # the passage's south wall
    wall(g, 21.9, SZ1g + .6, 21.9, 24.3, y0, h, .6, doors=[(1.2, 2.6, 2.4)])                                                # the corridor's west wall
    wall(g, 24.5, SZ1g + .6, 24.5, 12.4, y0, h, .6, doors=[(2.4, 4.0, 2.4)])                                                # its east wall
    wall(g, 21.9, 12.7, 42.0, 12.7, y0, h, .6, doors=[(.7, 2.0, 2.4)])                                                      # the megaron's north wall
    wall(g, 21.9, 20.3, 38.4, 20.3, y0, h, .6, doors=[(2.4, 3.8, 2.4)])                                                     # its south wall
    wall(g, 38.1, 13.0, 38.1, 20.0, y0, h, .6, doors=[(2.5, 4.0, 2.4)])                                                     # the light well's east wall
    wall(g, 28.3, 20.6, 28.3, 24.3, y0, h, .6)                                                                              # the bathroom's
    wall(g, 42.0, -.4, 42.0, 13.9, y0, h, .6, doors=[(.8, 2.6, 2.4)])                                                       # the Hall of the Double Axes: west
    wall(g, 40.0, -.1, EX1, -.1, y0, h, .6, doors=[(9.0, 10.6, 2.4)])                                                       # north
    wall(g, 42.0, 13.6, EX1, 13.6, y0, h, .6, doors=[(3.0, 4.6, 2.4)])                                                      # south
    wall(g, 40.0, EZ1 - .3, EX1, EZ1 - .3, y0, h, .6, doors=[(8.0, 9.4, 0)])                                                # the south rooms' south wall
    wall(g, EX1 - .3, 13.9, EX1 - .3, EZ1, y0, h, .6, doors=[(3.0, 4.6, 2.4)])
    wall(g, EX1 - .3, EZ0, EX1 - .3, -.4, y0, h, .6, doors=[(3.0, 4.8, 2.4)])
    wall(g, 40.0, EZ0 + .3, EX1, EZ0 + .3, y0, h, .6)
    # the pier-and-door partition (polythyron) between the inner and outer halls
    wall(g, 50.0, .2, 50.0, 13.3, y0, h, .7, doors=[(.6, 2.6, 2.6), (3.4, 5.4, 2.6), (6.2, 8.2, 2.6), (9.0, 11.0, 2.6)])
    wall(g, 54.0, .2, 54.0, 13.3, y0, h, .7, doors=[(.6, 2.6, 2.6), (3.4, 5.4, 2.6), (6.2, 8.2, 2.6), (9.0, 11.0, 2.6)])
east_walls(YE, 3.6 - SLAB)
east_walls(YM, 3.6 - SLAB, upper=True)
# the light well's north side: the corridors open on it past a column, each storey; a low balustrade where it drops
cols = minoan.columns(D, "light well", [((WX0 + WX1) / 2, y, SZ0g - .25) for y in (YE, YM, 0.0)], 3.2, r=.24,
                      about="the columns of the light well's colonnades, storey over storey (the 'Hall of the Colonnades' at the foot)")
for k in cols: GROUPS[k] += cols[k]
add("recon", "light well parapets", box(WX1 - WX0, .3, .9, [P_((WX0 + WX1) / 2, y, SZ0g - .25) for y in (YM, 0.0)]),
    about="the light well's low balustrades")
add("recon", "court floor parapets", box(.3, SZ1g - SZ0g + .3, .9, [P_(WX1 + .15, 0, (SZ0g + SZ1g) / 2 + .15)]))
add("recon", "court floor parapets s", box(WX1 + .3 - SX0, .3, .9, [P_((WX1 + .3 + SX0) / 2, 0, SZ1g + .15)]))
# the storey over the court (Evans): the stairwell walled on the court side and roofed, a terrace north of it
add("recon", "stair court wall", box(.6, SZ1g - SZ0g + 1.2, CAN, [P_(EX0 - .1, 0, (SZ0g + SZ1g) / 2 + .3)]),
    about="the storey over the court Evans rebuilt above the Grand Staircase, ochre with red bands")
add("recon", "east upper floor", box(WX1 + .6 - EX0, SZ0g - EZ0, SLAB, [P_((EX0 + WX1 + .6) / 2, 3.6 - SLAB, (EZ0 + SZ0g) / 2)], walked=True))
add("recon", "east upper walls", box(WX1 + .6 - EX0, .6, 3.6 - SLAB, [P_((EX0 + WX1 + .6) / 2, 0, EZ0 + .3)]))
add("recon", "east upper walls e", box(.6, SZ0g - EZ0, 3.6 - SLAB, [P_(WX1 + .3, 0, (EZ0 + SZ0g) / 2)]))
cols = minoan.columns(D, "upper colonnade", [(x, 0, SZ0g - .25) for x in (EX0 + 1.2,)], 3.2, r=.24)
for k in cols: GROUPS[k] += cols[k]
add("recon", "east upper parapet", box(WX1 + .6 - EX0 - 4.6, .3, 1.0, [P_((EX0 + 4.6 + WX1 + .6) / 2, 3.6, SZ0g - .15)]))
add("recon", "east upper parapet e", box(.3, SZ0g - EZ0, 1.0, [P_(WX1 + .45, 3.6, (EZ0 + SZ0g) / 2)]))
add("red", "east upper band", box(WX1 + .6 - EX0 + .16, SZ0g - EZ0 + .16, .25, [P_((EX0 + WX1 + .6) / 2, 3.6 - SLAB - .27, (EZ0 + SZ0g) / 2)]))
add("recon", "stair canopy", box(WX0 - EX0 + .4, SZ1g - SZ0g + .6, .45, [P_((EX0 + WX0) / 2, CAN, (SZ0g + SZ1g) / 2 + .3)]),
    about="the roof Evans set over the stairwell")
add("red", "stair canopy band", box(WX0 - EX0 + .5, SZ1g - SZ0g + .7, .2, [P_((EX0 + WX0) / 2, CAN - .2, (SZ0g + SZ1g) / 2 + .3)]))
# the Hall of the Double Axes' east colonnade, two storeys, looking over the valley
cols = minoan.columns(D, "double axes colonnade", [(EX1 + .9, y, z) for y in (YE, YM) for z in (1.2, 4.6, 8.0, 11.4)], 3.6 - SLAB, r=.3,
                      about="the HALL OF THE DOUBLE AXES' colonnade on the east, and the Upper Hall's over it, looking out over the Kairatos valley")
for k in cols: GROUPS[k] += cols[k]
add("recon", "double axes portico floor", box(1.9, 13.6, SLAB, [P_(EX1 + .95, YM - SLAB, 6.75)], walked=True))
add("recon", "double axes portico roof", box(1.9, 13.6, SLAB, [P_(EX1 + .95, -SLAB, 6.75)]))
add("black", "double axes beams", box(.75, 13.6, .4, [P_(EX1 + .9, y - SLAB - .4, 6.75) for y in (YM, 0.0)]))
for z in (-.1, 13.6):
    wall("recon", EX1, z, EX1 + 1.9, z, YE, 7.2 - SLAB, .6)
# the frescoes of the lower floor
add("fresco", "dolphin fresco", box(8.0, .05, 1.5, [P_(29.8, YE + 1.3, 13.03)]),
    about="the DOLPHIN FRESCO over the Queen's Megaron's door: dolphins and fish among sea-urchins on blue (a copy)")
add("fresco", "double axes fresco", box(.05, 8.0, .45, [P_(42.33, YE + 2.4, 6.6)]), about="the spiral frieze of the Hall of the Double Axes")
cols = minoan.columns(D, "queens megaron", [(LW2[0] - .1, YE, z) for z in (14.8, 18.2)], 3.2, r=.22)
for k in cols: GROUPS[k] += cols[k]
add("gypsum", "megaron bench", box(.5, 6.0, .45, [P_(22.5, YE, 16.6)]))
add("gypsum", "queens bath", {"type": "loft", "axis": "x", "sides": 10, "half": False, "at": [P_(25.0, YE + .3, 22.6)],
                              "sections": [{"s": 0, "a": .3, "b": .28}, {"s": .3, "a": .4, "b": .32}, {"s": 1.5, "a": .42, "b": .34}, {"s": 1.8, "a": .3, "b": .28}]},
    about="the clay bath-tub painted with reeds, in the Queen's bathroom")
GROUPS["horns"] += minoan.horns(D, "east horns", [P_(EX0 + 1.0 + 3.0 * i, CAN + .45, SZ0g + .5) for i in range(2)], .7)

# ---------------------------------------------------------------- THE RUINS: OSM's walls, and the room blocks drawn as broken cells
SKIP = [(-58.5, -26.0, -33.0, 18.0), (-35.0, -26.0, -10.5, -9.0), (-21.0, -9.5, -11.0, 5.0), (-32.5, 3.0, -24.0, 21.0), (-12.0, -57.0, 6.0, -29.0),
        (16.5, -9.0, 60.0, 25.0), (-36.0, 28.5, -26.0, 41.5), (-10.5, 25.0, -1.5, 40.0), (-57.0, 16.0, -34.0, 46.0), (-15.0, -30.0, 17.5, 26.0),
        (-27.0, -56.0, -16.5, -47.0), (-18.0, -48.5, -12.0, -41.0), (17.0, -26.0, 26.5, -15.0), (-72.0, -80.0, -40.0, -55.0), (-142.0, -77.0, -70.0, -68.0)]
def skipped(x, z): return any(a <= x <= c and b <= z <= d for a, b, c, d in SKIP)
ruin_lines = [f.outer for f in S.features if ("barrier" in f.tags or f.tags.get("historic") == "ruins") and not f.closed]
ruin_lines += [f.outer + [f.outer[0]] for f in S.features if f.closed and f.tags.get("historic") == "ruins" and f.area < 260 and f.name not in ("Central court",)]
RW = {}
def ruin_seg(x0, z0, x1, z1, h, t=.7, y=0.0):
    L = math.hypot(x1 - x0, z1 - z0)
    if L < .6: return
    Lq = max(.5, round(L * 2) / 2); hq = .6 if h < .8 else 1.0 if h < 1.3 else 1.5   # (lengths to the half metre, three heights: few parts)
    RW.setdefault((Lq, hq, r4(t)), []).append(P_((x0 + x1) / 2, y, (z0 + z1) / 2, math.atan2(x1 - x0, z1 - z0)))
for line in ruin_lines:
    if any(abs(x) > 90 or z < -60 or z > 80 for x, z in line): continue
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        n = max(1, round(L / 5.0))
        for i in range(n):                                       # (broken every five metres or so: a gap a metre wide)
            a, b = i / n, (i + 1) / n - (1.1 / L if n > 1 or L > 4 else 0)
            if b <= a: continue
            xa, za, xb, zb = x0 + (x1 - x0) * a, z0 + (z1 - z0) * a, x0 + (x1 - x0) * b, z0 + (z1 - z0) * b
            if skipped((xa + xb) / 2, (za + zb) / 2): continue
            ruin_seg(xa, za, xb, zb, round((.5 + 1.1 * R.random()) * 2) / 2)
def cells(x0, z0, x1, z1, nx, nz, hmin, hmax, y=0.0):
    """a block of rooms in ruin: its walls on a grid, each with a doorway gap, a quarter of them gone"""
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        for j in range(nz):
            za, zb = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
            if R.random() < .25 and 0 < i < nx: continue
            g = za + (zb - za - 1.1) * R.random()
            for a, b in ((za, g), (g + 1.1, zb)):
                if b - a > .4: ruin_seg(x, a, x, b, round((hmin + (hmax - hmin) * R.random()) * 2) / 2, y=y)
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        for i in range(nx):
            xa, xb = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
            if R.random() < .25 and 0 < j < nz: continue
            g = xa + (xb - xa - 1.1) * R.random()
            for a, b in ((xa, g), (g + 1.1, xb)):
                if b - a > .4: ruin_seg(a, z, b, z, round((hmin + (hmax - hmin) * R.random()) * 2) / 2, y=y)
cells(-33.0, -48.0, -12.5, -27.0, 4, 4, .5, 2.0)                  # north-west: the rooms by the North Lustral Basin
cells(1.0, -50.0, 15.5, -30.5, 3, 4, .5, 1.5)                     # north-east of the passage
cells(27.0, -50.0, 39.5, -10.0, 3, 6, .5, 2.0)                    # the north-east wing: workshops, the magazines
cells(17.5, -50.0, 26.5, -26.5, 2, 4, .5, 1.5)
cells(-24.0, 22.0, -15.5, 27.5, 2, 1, .5, 1.5)                    # the south-west
cells(-25.5, 41.5, -10.5, 54.0, 3, 2, .5, 1.5)                    # the south front
cells(-0.5, 27.0, 16.0, 46.0, 4, 4, .5, 1.5)
cells(17.5, 25.5, 39.0, 46.0, 4, 4, .5, 1.5)                      # the south-east
cells(-33.0, -14.5, -21.5, 2.5, 3, 4, .5, 1.5)                    # behind the shrine
cells(-55.5, 60.8, -36.2, 72.6, 4, 3, .5, 2.5)                    # the SOUTH HOUSE
cells(51.0, 25.5, 61.5, 44.0, 2, 3, .5, 1.5, y=YE)                # the south-east of the east wing, a storey down the slope
cells(51.0, -30.0, 61.5, -9.0, 2, 4, .5, 1.5, y=YE)               # the north-east, below the magazines
cells(65.0, -22.0, 82.0, 30.0, 3, 6, .5, 1.2, y=YT)               # the terrace below: the East Bastion's quarter
add("ruin", "east terrace wall", box(.9, 120.0, YE - YT + .8, [P_(63.45, YT, -15.0)]), about="the terrace wall where the slope steps down east to the Kairatos")
for k, ((L, h, t), pl) in enumerate(sorted(RW.items())):
    add("ruin", f"ruin walls {k + 1}", box(t, L, h, pl), "the RUINS: the walls of the rooms broken to their lower courses, gypsum slabs and rubble" if k == 0 else None)
flush_walls("walls")

def foot(n):                                                      # (a part's lowest placement: built in order of it, so each comes after what it stands on)
    d = D.parts[n]; pl = d.get("at") or d.get("place") or [[0, 0, 0]]
    return min(p[1] for p in pl) + (d.get("base", 0) if d.get("type") == "flight" else 0)
D.build.sort(key=foot)
D.first([n for n in GROUPS["ground"]] + ["north ramp"])
ABOUT = ("THE PALACE OF KNOSSOS, Crete, as it is seen today (New Palace c. 1700-1375 BC; dug and partly rebuilt in concrete by "
         "Arthur Evans, 1900-1930; +x east, the frame turned 10 degrees so the court runs along z). On its OpenStreetMap plan "
         f"({ATTRIBUTION}): the CENTRAL COURT, 28 by 54 m; the WEST COURT with its raised walkways and the three KOULOURES; the "
         "west facade's gypsum orthostats and the WEST MAGAZINES off the Long Corridor, pithoi standing in them; the THRONE ROOM -- "
         "the gypsum throne against the north wall between painted griffins, benches, the lustral basin opposite behind its "
         "balustrade, the antechamber's double doors on the court -- under the storey Evans rebuilt with its open hall of three "
         "red columns and the broad stair up to it; the NORTH ENTRANCE: the passage climbing between the bastions, the portico "
         "of red MINOAN COLUMNS (narrowing to the foot, black cushion capitals) over the west bastion with the CHARGING BULL "
         "relief on its back wall, the North Pillar Hall and the North Lustral Basin; the GRAND STAIRCASE going down two storeys "
         "round its light well, columns on its parapet, to the HALL OF THE DOUBLE AXES (its pier-and-door partitions and its "
         "two-storey colonnade over the valley) and the QUEEN'S MEGARON with the dolphins; the SOUTH PROPYLAEUM with the "
         "procession fresco, the South Entrance, the great HORNS OF CONSECRATION; the THEATRAL AREA's two flights at right angles "
         "and the ROYAL ROAD; the rest of the palace in ruin to its lower courses. Walk the courts, the walkways, the "
         "Throne Room and its basin, the north ramp and the bastion's portico, the Grand Staircase from the top storey to the "
         "lowest floor, the theatral steps. Unverified: which way the bull faces and the portico's column count (three). (code/tools/archgen/knossos.py, code/tools/archgen/minoan.py)")
D.write(f"assets/architecture/{NAME}.json", name="Palace of Knossos", about=ABOUT, params={"detail": 4}, era="1700 BC - today", region="Crete (Greece)")

G = GROUPS
rules = [
    {"parts": G["ground"], "surface": "floor", "pattern": "stone/sand", "palette": "knossos-earth", "_about": "the red-brown earth of the hill, dry grass"},
    {"parts": G["ground"] + ["north ramp"], "surface": "wall", "within": [-5.0, -57.0, 0.0, -29.0], "pattern": "stone/ashlar", "palette": "knossos-gypsum", "moss": True,
     "_about": "the North Entrance passage's walls, limestone and gypsum blocks"},
    {"parts": G["ground"], "surface": "wall", "within": [16.0, -8.5, 41.0, 25.0], "pattern": "stone/ashlar", "palette": "knossos-gypsum", "moss": False,
     "_about": "the east wing's cut walls, faced with gypsum ashlar"},
    {"parts": G["ground"], "pattern": "stone/rubble", "palette": "knossos-earth", "moss": True, "_about": "the terraces' cut sides, earth and rubble"},
    {"parts": "griffin fresco", "pattern": "painted/minoan griffins", "params": {"W": 6.4, "H": 1.8}, "align": "part", "whole": True, "_about": "the griffins couched among lilies, on red"},
    {"parts": "bull fresco", "pattern": "painted/minoan bull", "params": {"W": 8.6, "H": 2.2}, "align": "part", "whole": True, "_about": "the charging bull's ground: olive branches on blue"},
    {"parts": "dolphin fresco", "pattern": "painted/minoan dolphins", "params": {"W": 8.0, "H": 1.5}, "align": "part", "whole": True, "_about": "dolphins and fish on the sea's blue"},
    {"parts": ["procession fresco", "procession fresco e", "prince fresco"], "pattern": "painted/minoan procession", "params": {"W": 8.0, "H": 2.0}, "align": "part", "whole": True,
     "_about": "the procession: youths in kilts carrying vessels, on blue and ochre bands"},
    {"parts": "double axes fresco", "pattern": "painted/minoan spirals", "align": "part", "_about": "the running spiral frieze"},
    {"parts": "central court", "pattern": "floors/flagstones", "palette": "knossos-gypsum", "_about": "the Central Court's paving, gypsum and limestone slabs"},
    {"parts": [n for n in G["paving"] if n.startswith("west court")] + ["theatral court", "royal road", "royal road 2", "north ramp", "procession corridor", "procession corridor 2", "long corridor"],
     "pattern": "floors/flagstones", "palette": "knossos-earth", "_about": "the courts' and roads' paving, worn limestone slabs in the red-brown earth"},
    {"parts": "kouloures", "surface": "floor", "pattern": "floors/flagstones", "palette": "knossos-earth", "_about": "(the court's paving round the pits' lips)"},
    {"parts": G["paving"], "pattern": "floors/flagstones", "palette": "knossos-gypsum", "_about": "the rooms' paving of gypsum slabs"},
    {"parts": G["shafts"], "color": "#a8322a", "accent": "#8e2a23", "pat": "plaster", "_about": "the columns' red"},
    {"parts": G["caps"] + G["black"], "color": "#2a2522", "accent": "#1e1a18", "pat": "plaster", "_about": "the black capitals and beams"},
    {"parts": G["red"], "color": "#a8322a", "accent": "#2a2522", "pat": "plaster", "_about": "the red bands"},
    {"parts": G["wood"], "color": "#9a6a48", "accent": "#7a5236", "pat": "plaster", "_about": "the bull in painted relief; the wooden throne"},
    {"parts": G["pithoi"], "color": "#b57d55", "accent": "#9c6a46", "pat": "plaster", "_about": "the pithoi's terracotta"},
    {"parts": G["horns"], "pattern": "stone/ashlar fine", "palette": "knossos-gypsum", "moss": False, "_about": "the horns of consecration in white stone"},
    {"parts": G["recon"], "surface": "floor", "pattern": "floors/flagstones", "palette": "knossos-gypsum", "_about": "the rebuilt storeys' floors, gypsum slabs"},
    {"parts": G["recon"], "below": 1.1, "above": -1.0, "pattern": "stone/ashlar fine", "palette": "knossos-gypsum", "moss": False, "_about": "the gypsum dado of the rebuilt walls"},
    {"parts": G["recon"], "pattern": "stone/plaster", "palette": "knossos-ochre", "moss": False, "_about": "Evans's concrete rebuildings, rendered and painted ochre"},
    {"parts": G["ruin"], "pattern": "stone/rubble", "palette": "knossos-gypsum", "moss": True, "_about": "the ruined walls: rubble and gypsum slabs, weathered"},
    {"parts": G["orthostats"], "pattern": "stone/ashlar fine", "palette": "knossos-gypsum", "scale": 1.7, "moss": False, "_about": "the west facade's orthostats, gypsum slabs a metre high"},
    {"parts": G["gypsum"] + G["bases"], "pattern": "stone/ashlar fine", "palette": "knossos-gypsum", "moss": False, "_about": "gypsum: benches, the throne, steps, orthostats"},
    {"pattern": "stone/ashlar fine", "palette": "knossos-gypsum", "moss": False, "_about": "gypsum and limestone"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Palace of Knossos", "building": f"architecture/{NAME}",
           "_about": "The Palace of Knossos (code/tools/archgen/knossos.py): ruined walls of rubble and grey-white gypsum, the courts' paving, Evans's concrete rebuildings in ochre with red bands and a gypsum dado, the red Minoan columns with black capitals, the frescoes (griffins, the charging bull's olive ground, dolphins, the procession, spirals: painted/minoan *), terracotta pithoi, the red earth of the hill.",
           "stone": {"color": "#d9d3c4", "accent": "#c6bfae", "pat": "ashlar"}, "rules": rules})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
