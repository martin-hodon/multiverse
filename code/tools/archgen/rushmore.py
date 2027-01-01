# MOUNT RUSHMORE NATIONAL MEMORIAL, Black Hills, South Dakota -- Gutzon Borglum and his son Lincoln Borglum, 1927-41: the
# heads of four presidents carved in the granite of the mountain's south-east face -- George Washington, Thomas Jefferson,
# Theodore Roosevelt and Abraham Lincoln, left to right as seen from the viewing terrace; about 450,000 tonnes of rock
# blasted away, the waste left below as the talus slope. Round it the memorial as it stands since 1998: the Avenue of
# Flags, the Grand View Terrace on the roof of the Lincoln Borglum Visitor Center, the amphitheatre below it, the
# Presidential Trail along the talus's foot, the Sculptor's Studio (1939), the concession buildings at the entrance.
# SOURCED: the plan from OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0: code/tools/archgen/osm/mount-rushmore.json)
# -- the avenue's and the concourse's paving, the terrace, the visitor center, the amphitheatre's outline and its stairs,
# the stage, the studio, the shops, the NPS office, every footway and flight of the trails, the scree (the talus), the bare
# rock, the four heads' places (artwork nodes), the Hall of Records' (node), the summit (node); the ground from the AWS
# Terrain Tiles (Mapzen; USGS 3DEP and others, zoom 15: code/tools/archgen/osm/mount-rushmore-dem.json). Wikipedia (Mount
# Rushmore): each head about 18 m (60 ft); the summit 1,745 m (5,725 ft); the mountain faces south-east; Jefferson first
# carved on Washington's other side and blasted away; the Hall of Records a cut ~21 m (70 ft) into the canyon behind the
# heads; the Avenue of Flags (1976) with the flags of the 50 states, DC, three territories and two commonwealths: 56;
# the terrace and the amphitheatre of 1998, the terrace on the visitor center's roof; the trail a 0.6 mile loop with
# stairs of 160 and 262 steps by the studio; the studio of 1939 with Borglum's plaster model.
# WELL KNOWN, NOT RE-CHECKED: the heads' likenesses (Washington's rolled hair and the coat's collar and lapels, Jefferson's
# raised chin and waved hair, Roosevelt's pince-nez -- carved as the rims' line -- and moustache, Lincoln's beard with the
# lip shaved); the eyes carved as hollows round a peg of stone; the pale fresh granite of the carving against the grey
# weathered rock round it; ponderosa pines.
# ESTIMATED: each head's exact place, turn and tilt (OSM's nodes and photographs), the cliff's line behind them and the
# rock's level round them, the talus's top; the visitor complex's levels (the avenue and the terrace on one level, the
# museum's floor and the amphitheatre's top 7 m lower, the stage 9.6 m below that), the rows' number and depth; the
# flags' pillars' size, their colours; the buildings' heights.
# Frame: metres, y 0 at Y0 metres over the sea (the lowest ground on the frame's rim), x and z turned 46 degrees from
# east/south so that +z runs from the heads to the Grand View Terrace (the heads look down +z), +x to the viewer's right.
#     python3 code/tools/archgen/rushmore.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, rough_stone
from geom import inside_pt, seg_d
from osmplan import Site, ATTRIBUTION
from dem import Dem, CREDIT, Grid, nested, ground_parts
from stairs import flight_foot
from portrait import portrait_head, SITTERS

NAME = "mount-rushmore"
D = Doc(); A = D.add
YAW = 46.0
ORIGIN = (43.87893, -103.45889)
OSM = Site(NAME, origin=ORIGIN, yaw=YAW)
DEM = Dem(NAME)
byid = {f.id: f for f in OSM.features}
_c, _s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW))
def dem(x, z): return DEM(x * _c + z * _s, -x * _s + z * _c)
smooth = lambda t: 0.0 if t <= 0 else 1.0 if t >= 1 else t * t * (3 - 2 * t)
def table(T, x):
    if x <= T[0][0]: return T[0][1]
    for (xa, ya), (xb, yb) in zip(T, T[1:]):
        if x <= xb:
            t = smooth((x - xa) / (xb - xa)); return ya + (yb - ya) * t
    return T[-1][1]
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
plan = lambda pts: {"points": [[r4(x), r4(z)] for x, z in pts]}
ring = lambda i: [tuple(p) for p in byid[i].outer]
def wound(P):
    """the outline wound as the engine keeps it (planPoints: the outside on every edge's right), short edges merged:
    so a face's number here is the engine's"""
    P = [p for k, p in enumerate(P) if math.dist(p, P[k - 1]) > .4]
    a = sum(x0 * z1 - x1 * z0 for (x0, z0), (x1, z1) in zip(P, P[1:] + P[:1]))
    return P[::-1] if a > 0 else P
node = lambda name: next(f.outer[0] for f in OSM.features if f.name == name and len(f.outer) == 1)
R = random.Random(11)

# ======================================================================== THE CARVING'S FRAME (metres over the sea)
# the four heads: their chins' feet, turns (yaw: + to the viewer's right), tilt (lean: + raised), heights chin to crown
HEADS = [("washington", (-21.0, 1699.0, 5.0), -10.0, 0.0, 18.0),
         ("jefferson", (-10.5, 1702.5, -4.0), -27.0, 15.0, 17.5),       # (set back, his face at Washington's right temple, chin up)
         ("roosevelt", (5.5, 1700.5, -13.5), -16.0, 0.0, 17.5),         # (deep in his notch: the face only)
         ("lincoln", (21.5, 1698.5, -6.5), 3.0, -3.0, 18.5)]            # (a little apart, rock beside him)
# the cliff's line (the rock stands back from it): at each head about its ear plane, a little behind the skull's middle,
# so the back half of every head is in the mountain; between the heads brought forward (Roosevelt in a notch); the
# rock's level behind it over the crowns (no sky between the heads from the terrace); the talus's top under it
CLIFF = [(-80, 12), (-40, 7), (-30, 6), (-21, 3), (-16, 0), (-10.5, -6), (-5, -9), (-1, -8.5), (5.5, -15.5), (12, -9), (16, -8.5),
         (21.5, -8.5), (28, -4.5), (35, -4), (45, -3), (75, 0)]
TOP = [(-80, 1724), (-40, 1717), (-30, 1720), (-21, 1722), (-10.5, 1723), (5.5, 1721.5), (21.5, 1720.5), (30, 1716), (40, 1706), (50, 1695), (75, 1685)]
# under the heads the rock stands forward of the cliff's line as a SHELF meeting the jaws 1.5-2 m under the chins (and
# under Washington's coat lower), its front a rough face dropping to the talus: (x, how far forward, its level)
SHELF = [(-80, 0.0, 1700), (-40, 2.0, 1696), (-30, 8.0, 1687), (-21, 7.5, 1689), (-16, 6.0, 1694), (-10.5, 8.0, 1701.3), (-5, 5.0, 1699.5),
         (-1, 5.0, 1698), (5.5, 7.0, 1699.2), (12, 4.0, 1697), (16, 4.0, 1696.5), (21.5, 7.0, 1696.8), (28, 4.0, 1694), (40, 1.0, 1690), (75, 0.0, 1680)]
nf = lambda x: table([(a, b) for a, b, _ in SHELF], x)
shelf_y = lambda x: table([(a, c) for a, _, c in SHELF], x)
TALUS = [(-80, 1700), (-40, 1691), (-21, 1688), (-8, 1692), (5.5, 1692), (20.5, 1690), (32, 1688), (50, 1680), (75, 1672)]
SUMMIT, SUMMIT_Y = node("Mount Rushmore"), 1745.0
HOR = node("Hall of Records")
CANYON = [(-20.0, -52.0), (-8.0, -52.0), (12.0, -46.0), (34.0, -38.0)]   # (behind the heads, from the Hall of Records out north-east)
CANYON_Y = 1703.0
SCREE = ring(823076723)
ROCKS = [ring(i) for i in (823076720, 1006827511, 1340165911)]

def carve(x, z, e):
    """the carved face: the rock behind the cliff's line held up at its level (rising behind), the face dropping to the
    talus's top in front, the talus falling at ~36 degrees and blending into the ground; the canyon behind cut down"""
    w = smooth((x + 85) / 20) * (1 - smooth((x - 60) / 20)) * smooth((z + 75) / 20) * (1 - smooth((z - 70) / 25))
    if w > 0:
        d = z - table(CLIFF, x)
        if d <= 0: c = max(e, table(TOP, x) + max(0.0, -d - 4) * .25)
        elif d <= nf(x): c = shelf_y(x)
        else:
            d2 = d - nf(x)
            tal = table(TALUS, x) - .72 * max(0.0, d2 - 1.5)
            if d2 < 1.5: tal = shelf_y(x) + (table(TALUS, x) - shelf_y(x)) * d2 / 1.5
            k = smooth((d2 - 10) / 35)
            c = tal * (1 - k) + e * k
        e = e * (1 - w) + c * w
    dc = min(seg_d((x, z), a, b) for a, b in zip(CANYON, CANYON[1:]))
    if dc < 14: e = min(e, CANYON_Y + max(0.0, dc - 3.5) * 2.4)
    r = math.dist((x, z), SUMMIT)
    e = max(e, SUMMIT_Y - 17 * (r / 22) ** 1.3)
    if any(inside_pt((x, z), P) for P in ROCKS):      # (the granite's crags)
        e += 1.6 * math.sin(x * .23 + z * .11) * math.cos(x * .09 - z * .21) + .9 * math.sin(x * .41 - z * .37)
    return e

# ======================================================================== THE MEMORIAL'S LEVELS AND PLATFORMS
PL = 1599.6          # the avenue, the terrace, the concourse
MF = 1592.6          # the museum's floor, the amphitheatre's top walk
ST = 1583.0          # the amphitheatre's orchestra; the stage .45 over it
AVENUE = ring(14213473)                 # (the avenue's paving, its plaza before the cafe)
CONCOURSE = ring(1232490224)
TERRACE = ring(1278898847)
MUSEUM = ring(168994089)
STAIR_Z0, STAIR_N = 285.8, round((PL - MF) / .175)            # (the terrace's two stairs: their feet on the top walk)
STAIR_Z1 = STAIR_Z0 + STAIR_N * .3
WEST_LANDING = [(-31.0, STAIR_Z1), (-4.0, STAIR_Z1), (-4.0, 312.0), (-31.0, 312.0)]
EAST_LANDING = [(38.6, STAIR_Z1), (46.0, STAIR_Z1), (46.0, 311.0), (31.0, 311.0), (31.0, 303.0), (38.6, 303.0)]
WALK = [(-20.0, 278.5), (45.0, 278.5), (45.0, 287.0), (-20.0, 287.0)]     # (the amphitheatre's top walk before the museum)
AM_C, AM_R0, AM_ROWS, AM_D = (10.0, 216.0), 13.0, 24, 2.08                # (the rows' centre, the first row, rows, depth)
AM_RISE = (MF - ST) / AM_ROWS
def am_hw(r): return 12.0 + (r - AM_R0) * .3                               # (its half width at r from the centre)
def am_at(x, z):
    """(r, t, inside) of a point in the amphitheatre's frame"""
    dx, dz = x - AM_C[0], z - AM_C[1]; r = math.hypot(dx, dz); t = math.atan2(dx, dz)
    return r, t, abs(r * t) <= am_hw(r) + 1.0 and AM_R0 - 3 <= r <= AM_R0 + AM_ROWS * AM_D + 1.5
STAGE = ring(1009004162)
# buildings on their own ground: (OSM id, floor level or None (the ground at its middle), walls' height)
BUILDINGS = {"gift shop": (1007087084, PL, 6.0), "cafe": (1007087085, PL, 6.5), "information center": (168994092, PL, 4.5),
             "kiosk": (168994097, PL, 3.6), "nps office": (168994098, None, 5.0), "nps annex": (1009185488, None, 4.2),
             "sculptors studio": (232284860, None, 5.5), "studio annex": (1009185487, None, 4.0), "restrooms": (1278898854, None, 3.6)}
PLATFORMS = [(AVENUE, PL), (CONCOURSE, PL), (TERRACE, PL), (WEST_LANDING, PL), (EAST_LANDING, PL), (MUSEUM, MF), (WALK, MF)]

MUSEUM0 = list(MUSEUM)
MBOX = (min(x for x, _ in MUSEUM), min(z for _, z in MUSEUM), max(x for x, _ in MUSEUM), max(z for _, z in MUSEUM))
STAIR_X = (("west stair", -17.5), ("east stair", 41.5))
RAMPS = [(x - 1.6, x + 1.6, STAIR_Z0, STAIR_Z0 + STAIR_N * .3, MF, PL) for _, x in STAIR_X]
def elev0(x, z):
    return carve(x, z, dem(x, z))
for nm, (i, lvl, h) in BUILDINGS.items():
    if lvl is None:
        c = byid[i].centre; BUILDINGS[nm] = (i, round(elev0(*c) + .3, 2), h)
    PLATFORMS.append((ring(i), BUILDINGS[nm][1]))
def poly_d(p, P):
    return 0.0 if inside_pt(p, P) else min(seg_d(p, a, b) for a, b in zip(P, P[1:] + P[:1]))
PBOX = [(min(x for x, _ in P) - 10, min(z for _, z in P) - 10, max(x for x, _ in P) + 10, max(z for _, z in P) + 10) for P, _ in PLATFORMS]
def graded(x, z):
    """the ground let down (or built up) to the platforms, the amphitheatre's rows on their slope"""
    e = elev0(x, z)
    r, t, inn = am_at(x, z)
    if inn or (AM_R0 - 6 < r < AM_R0 + AM_ROWS * AM_D + 6 and abs(r * t) < am_hw(r) + 6):
        lvl = ST + max(0.0, min(AM_ROWS, (r - AM_R0) / AM_D)) * AM_RISE - 1.3
        k = 1.0 if inn else 1 - smooth((max(abs(r * t) - am_hw(r) - 1.0, AM_R0 - 3 - r, r - AM_R0 - AM_ROWS * AM_D - 1.5)) / 5)
        e = e * (1 - k) + lvl * k
    if poly_d((x, z), MUSEUM) < 7.0 or (MBOX[0] - 3 < x < MBOX[2] + 3 and MBOX[1] - 3 < z < MBOX[3] + 3 and inside_pt((x, z), TERRACE)):              # (the museum dug in under the terrace: no slope through its rooms)
        return min(e, MF - 1.2)
    for x0, x1, z0, z1, y0, y1 in RAMPS:          # (the terrace's stairs: the ground under their slope)
        if x0 - 6 < x < x1 + 6 and z0 - 6 < z < z1 + 6:
            lv = y0 + (y1 - y0) * min(1.0, max(0.0, (z - z0) / (z1 - z0))) - 1.0
            dd = max(x0 - x, x - x1, z0 - z, z - z1, 0.0)
            return min(e, lv + .3 * max(0.0, dd - 3.0))
    best = None
    for (P, lvl), (a, b, c, d) in zip(PLATFORMS, PBOX):
        if not (a <= x <= c and b <= z <= d): continue
        dd = poly_d((x, z), P)
        if dd < 9 and (best is None or (dd, lvl) < best): best = (dd, lvl)      # (inside two: the lower -- the museum under its terrace)
    if best:
        k = 1 - smooth((best[0] - 1.0) / 8)
        e = e * (1 - k) + (best[1] - .25) * k        # (.25 under the paving: a kerb's step up onto it)
    return e

# ======================================================================== THE WAYS (OSM): their levels
WAYS = []    # (kind, width, [(x, z)...], osm id)
for i, kind, w in [(110477649, "concrete", 3.0), (806655855, "boardwalk", 2.6), (232284648, "boardwalk", 2.6), (232284862, "boardwalk", 2.2),
                   (110477648, "boardwalk", 2.2), (168994094, "concrete", 2.6), (1009185489, "path", 2.0), (806655857, "paving", 2.6),
                   (806655858, "paving", 2.6), (806655856, "paving", 2.6), (232284864, "concrete", 2.6), (823273218, "path", 2.0),
                   (110477660, "asphalt", 3.0), (110477708, "concrete", 2.6), (768083640, "concrete", 3.0), (544766741, "asphalt", 3.0),
                   (110477598, "concrete", 2.4), (1530690304, "concrete", 2.4),
                   (232284863, "steps", 2.2), (232284861, "steps", 2.6), (1278898841, "steps", 1.4), (1278898843, "steps", 1.4)]:
    WAYS.append((kind, w, ring(i), i))
LEVEL = {}       # (a node's level, shared by the ways meeting there)
def key(p): return (round(p[0]), round(p[1]))
def on_platform(p):
    for P, lvl in PLATFORMS:
        if poly_d(p, P) < .6: return lvl
    return None
def way_profile(pts):
    """each node's level: on a platform its level, else the ground averaged along the way (+-6 m)"""
    out = []
    for k, p in enumerate(pts):
        if key(p) in LEVEL: out.append(LEVEL[key(p)]); continue
        lv = on_platform(p)
        if lv is None:
            acc = []
            for q in (-6, -3, 0, 3, 6):
                a, b = (pts[k], pts[k + 1]) if q >= 0 and k + 1 < len(pts) else (pts[k], pts[k - 1]) if k > 0 else (pts[k], pts[k + 1])
                L = math.dist(a, b) or 1; f = min(1.0, abs(q) / L)
                acc.append(graded(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
            lv = sum(acc) / len(acc) + .15
        LEVEL[key(p)] = lv; out.append(lv)
    return out
WAYP = [(kind, w, pts, way_profile(pts), i) for kind, w, pts, i in WAYS]
SEGS = [(a, b, ya, yb, w, kind) for kind, w, pts, ys, _ in WAYP for a, b, ya, yb in zip(pts, pts[1:], ys, ys[1:])]
SBOX = [(min(a[0], b[0]) - w - 6, min(a[1], b[1]) - w - 6, max(a[0], b[0]) + w + 6, max(a[1], b[1]) + w + 6) for a, b, _, _, w, _ in SEGS]
def ground(x, z):
    """the ground as drawn: graded; cut back under every way and the hillside above it (never over a way's level), and
    filled up close under a way that runs over a hollow (never more than 2 m under it: the way's bank is 2.5 m deep)"""
    e = graded(x, z); best = None
    for (a, b, ya, yb, w, kind), (x0, z0, x1, z1) in zip(SEGS, SBOX):
        if not (x0 <= x <= x1 and z0 <= z <= z1): continue
        dx, dz = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dz * dz or 1
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[1]) * dz) / L2))
        d = math.hypot(x - a[0] - dx * t, z - a[1] - dz * t)
        tgt = ya + (yb - ya) * t - (1.1 if kind == "boardwalk" else .8)
        e = min(e, tgt + .35 * max(0.0, d - w / 2 - .5))
        if best is None or d < best[0]: best = (d, tgt, w)
    if best and best[0] < best[2] / 2 + 1.5 and poly_d((x, z), MUSEUM0) > 3.0:     # (never filled up into the museum)
        e = max(e, best[1] - 1.2)
    return e

# ======================================================================== THE GROUND
FX0, FZ0, FX1, FZ1, C0 = -240.0, -168.0, 264.0, 528.0, 12.0
COARSE = Grid((FX0, FZ0, FX1, FZ1), C0, ground)
rim = [COARSE.H[j][i] for j in range(COARSE.nz) for i in range(COARSE.nx) if i in (0, COARSE.nx - 1) or j in (0, COARSE.nz - 1)]
Y0 = math.floor((min(rim) - .25) * 10) / 10    # (the lowest point of the rim .25 over y 0: where the access walk comes in)
FINE, gy = nested(COARSE, [((-84.0, -84.0, 72.0, 36.0), 3.0), ((-144.0, 84.0, 228.0, 516.0), 6.0)], ground)
def y_(e): return r4(e - Y0)
def gy_rel(x, z): return gy(x, z) - Y0
def kind_of(x, z, slope):
    d = z - table(CLIFF, x)
    if -36 < x < 34 and -10 < d <= nf(x) + 1.5: return "carved"
    if inside_pt((x, z), SCREE) and d > nf(x) + 1.5: return "talus"
    if -60 < x < 70 and -40 < d <= nf(x) + 14: return "rock"      # (the rough face under the shelf down to the talus)
    j = .18 * (math.sin(x * .071 + z * .043) + math.sin(x * .029 - z * .083))     # (a jitter on the rock's edge: no straight runs of cells)
    if slope > .85 + j or any(inside_pt((x, z), P) for P in ROCKS) and slope > .35 + j: return "rock"
    return "forest"
# (the mountain is ground, not a floor: walked on in the game all the same, but the access check asks after the memorial's
#  walks -- the Avenue, the terrace, the amphitheatre, the trail -- not after every crag of the granite)
GROUND = ground_parts(A, COARSE, FINE, kind_of, Y0, prefix="ground", kinds=("forest", "rock", "scrub", "carved", "talus"), base=-.3,
                      edge={("rock", "forest"): "scrub", ("talus", "forest"): "scrub"},
                      about=f"the ground from the DEM ({CREDIT}): the granite mountain and its crags, the carved cliff, the talus of blasted rock below, "
                            "the forest floor; let down to the memorial's platforms and its ways")

# ======================================================================== THE FOUR HEADS
FACES, EYES, SHADE = [], [], []
for nm, (x, y, z), yaw, lean, H in HEADS:
    names = portrait_head(A, (x, y - Y0, z), H, math.radians(yaw), SITTERS[nm], prefix=nm + " ", lean_deg=lean,
                          about={"washington": "GEORGE WASHINGTON, foremost, the coat's collar and lapels roughed out below",
                                 "jefferson": "THOMAS JEFFERSON, set back behind Washington's shoulder, his chin raised",
                                 "roosevelt": "THEODORE ROOSEVELT deep in the recess between Jefferson and Lincoln, his pince-nez and moustache",
                                 "lincoln": "ABRAHAM LINCOLN on the right, bearded"}[nm])
    FACES += names; EYES += names.eyes; SHADE += names.shade
# (Washington's skull's far side left half-finished against the cliff: rough blocks of grey granite, as Borglum left it)
A("washington rough rock", {**rough_stone(4.2, 3.4, 3.2, seed=11, flat_top=False, sides=8), "cantilever": True,
                            "at": [[-27.6, y_(1703.0), 5.4, .4], [-28.2, y_(1707.5), 4.6, 1.3], [-27.4, y_(1711.8), 4.2, 2.2], [-26.0, y_(1715.2), 3.6, .9]]},
  about="the far side of Washington's head left rough, unfinished granite against the cliff")
MASS = []
# THE HALL OF RECORDS: the vault's door cut into the canyon's wall behind the heads
hx, hz = HOR
A("hall of records", box(2.6, 1.0, 5.4, [[r4(hx), y_(CANYON_Y - .2), r4(hz - 3.4), 0]]),
  about="the HALL OF RECORDS: the unfinished vault cut ~21 m into the canyon wall behind the heads (1938-39); a titanium vault with the "
        "1998 time capsule under a granite capstone at its mouth")
A("hall of records capstone", box(2.4, 1.6, .35, [[r4(hx), y_(CANYON_Y - .1), r4(hz - 1.6), 0]]), about="the granite capstone over the time capsule")

# THE TALUS: blocks of blasted granite on it
for nm_, n_, size, sd in (("talus blocks", 34, (2.8, 2.2, 1.6), 5), ("talus boulders", 14, (5.0, 3.8, 2.8), 9)):
    bl = []
    while len(bl) < n_:
        x, z = R.uniform(-88, 68), R.uniform(-14, 105)
        if inside_pt((x, z), SCREE) and z > table(CLIFF, x) + nf(x) + 3 and all(seg_d((x, z), a, b) > 4 for a, b, *_ in SEGS):
            bl.append([r4(x), r4(gy_rel(x, z) - .25 * size[2]), r4(z), r4(R.uniform(0, 6.28))])
    A(nm_, {**rough_stone(*size, seed=sd, flat_top=False, sides=8), "at": bl}, about="blocks of the blasted granite, broken rubble on the talus" if sd == 5 else None)

# ======================================================================== THE WAYS: paths, boardwalks, stairs
RAMPWAYS = {806655856}    # (the Nature Trail's second arm, leaving the first at a narrow fork: a ramp beside it, as the first is)
LAND = 2.0          # (a landing's length at a flight's foot and head, centred on the way's node)
def run_parts():
    """each way split into runs: a gentle run a sweep; a steep stretch (or OSM's steps) a straight flight on each
    segment between two landings centred on its nodes (one landing where two flights meet at a bend)"""
    paths = {"boardwalk": [], "concrete": [], "paving": [], "asphalt": [], "path": []}
    flights, landings = [], {}
    for kind, w, pts, ys, oid in WAYP:
        segs = list(zip(pts, pts[1:], ys, ys[1:]))
        steep = [abs(yb - ya) >= .25 and abs(yb - ya) / max(math.dist(a, b), .1) > (.08 if kind == "steps" else .2) and oid not in RAMPWAYS
                 for a, b, ya, yb in segs]
        # (a stair on its own segment between gentler ones -- in a chain of steep zigzags the way is a ramp)
        steep = [st and (kind == "steps" or (math.dist(segs[i][0], segs[i][1]) >= 5 and not (i > 0 and steep[i - 1]) and not (i + 1 < len(segs) and steep[i + 1])))
                 for i, st in enumerate(steep)]
        k = 0
        while k < len(segs):
            if steep[k]:
                a, b, ya, yb = segs[k]; L = math.dist(a, b)
                lo, hi, foot, top = (ya, yb, a, b) if ya <= yb else (yb, ya, b, a)
                dd = ((top[0] - foot[0]) / L, (top[1] - foot[1]) / L)
                h = min(max(LAND, w) / 2, L / 4); avail = L - 2 * h; dh = hi - lo
                n = max(2, round(dh / .165)); st = {}
                if avail / n < .27:
                    n = max(2, math.ceil(dh / .2))
                    if avail / n < .26: n = max(2, math.ceil(dh / .28)); st = {"steep": True}
                run = max(.22 if st else .26, avail / n)
                fx, fz, fyaw = flight_foot((foot[0] + dd[0] * h, foot[1] + dd[1] * h), dd, w)
                for q, yq in ((foot, lo), (top, hi)):
                    kk = (round(q[0], 2), round(q[1], 2))
                    if kk not in landings: landings[kk] = (max(LAND, w) + .3, q[0], q[1], yq, fyaw)
                flights.append((oid, {"type": "flight", "width": r4(w), "run": r4(run), "steps": n, "base": y_(lo), "top": y_(hi), "landing": 0,
                                      "ground": y_(lo - 1.5), "railing": False, **st, "at": [[r4(fx), 0, r4(fz), r4(fyaw)]]}))
                k += 1; continue
            j = k
            while j < len(segs) and not steep[j]: j += 1
            run_ = [(segs[k][0], segs[k][2])] + [(sg[1], sg[3]) for sg in segs[k:j]]
            dense = []
            for (p, yp), (q, yq) in zip(run_, run_[1:]):
                n = max(1, int(math.dist(p, q) // 3))
                for i in range(n): f = i / n; dense.append([r4(p[0] + (q[0] - p[0]) * f), y_(yp + (yq - yp) * f), r4(p[1] + (q[1] - p[1]) * f)])
            dense.append([r4(run_[-1][0][0]), y_(run_[-1][1]), r4(run_[-1][0][1])])
            paths["boardwalk" if kind == "steps" else kind].append((w, dense))
            k = j
    return paths, flights, list(landings.values())
PATHS, FLIGHTS, LANDINGS = run_parts()
WAYPARTS = []
LG = {}
for size, x, z, yq, yaw in LANDINGS:
    LG.setdefault(r4(size), []).append([r4(x), y_(yq - 3.0), r4(z), r4(yaw)])
for k, (size, P) in enumerate(sorted(LG.items())):
    A(f"trail landings {k + 1}", box(size, size, 3.0, P, walked=True), "the landings at the stairs' feet and heads, built up from the slope" if k == 0 else None)
    WAYPARTS.append(f"trail landings {k + 1}")
ABOUT_WAY = {"concrete": "the concrete walks of the Presidential Trail and round the terrace", "paving": "the paved Nature Trail down to the Sculptor's Studio",
             "asphalt": "the asphalt walk from the avenue's east side down to the trail", "path": "the trail's earth paths",
             "boardwalk": "the PRESIDENTIAL TRAIL's BOARDWALK along the foot of the talus, raised on posts"}
# the boardwalk's posts, from the ground to its deck, grouped by length
posts = {}
for w, pth in PATHS["boardwalk"]:
    for x, y, z in pth[::2]:
        g = gy_rel(x, z)
        if y - .35 - g > .25:
            for side in (-1, 1):
                posts.setdefault(round(y - .35 - g + .35, 1), []).append([r4(x), r4(g - .3), r4(z), 0])
for hk, (h, P) in enumerate(sorted(posts.items())):
    A(f"boardwalk posts {hk + 1}", {"type": "column", "radius": .14, "height": r4(h), "sides": 4, "at": P}, "the boardwalk's posts" if hk == 0 else None)
    WAYPARTS.append(f"boardwalk posts {hk + 1}")
seen = {}
for kind in ("concrete", "paving", "asphalt", "path", "boardwalk"):
    for w, pth in PATHS[kind]:
        seen[kind] = seen.get(kind, 0) + 1
        nm = f"{kind} {seen[kind]}"
        T = .35 if kind == "boardwalk" else 2.5
        # (`cantilever`: a ramp on the ground -- the overhang check weighs a sloping solid by its lowest 5 cm only, as it
        #  would a beam held at its foot; a flight is not weighed at all)
        A(nm, {"type": "sweep", "step": 1.5, "profile": [[-w / 2, -T], [w / 2, -T], [w / 2, 0], [-w / 2, 0]], "path": pth, "walked": True,
               "cantilever": True}, ABOUT_WAY[kind] if seen[kind] == 1 else None)
        WAYPARTS.append(nm)
        if kind == "boardwalk":
            for side in (-1, 1):
                rn = f"{nm} rail {'lr'[side > 0]}"
                u0, u1 = (w / 2 - .07, w / 2) if side > 0 else (-w / 2, -w / 2 + .07)
                A(rn, {"type": "sweep", "step": 3.0, "profile": [[u0, -.05], [u1, -.05], [u1, 1.0], [u0, 1.0]], "path": pth},
                  "the boardwalk's timber railing" if seen[kind] == 1 and side < 0 else None)
                WAYPARTS.append(rn)
for k, (oid, f) in enumerate(FLIGHTS):
    nm = f"trail flight {k + 1}"
    A(nm, f, "the trails' stairs (OSM steps, and where the way climbs more than 1 in 7)" if k == 0 else None)
    WAYPARTS.append(nm)

# ======================================================================== THE AVENUE OF FLAGS, THE CONCOURSE
def slab(name, P, lvl, depth=1.2, about=None, **kw):
    A(name, {"type": "prism", "plan": plan(P), "height": r4(depth), "walked": True, "at": [[0, y_(lvl - depth), 0, 0]], **kw}, about)
    return name
PAVE = [slab("avenue paving", AVENUE, PL, about="the AVENUE OF FLAGS (1976), granite paving from the concourse to the terrace, its plaza before the cafe"),
        slab("concourse paving", CONCOURSE, PL, about="the entrance concourse between the shops"),
        slab("west landing", WEST_LANDING, PL, about="the landing west of the terrace: the trail's start"),
        slab("east landing", EAST_LANDING, PL)]
# 56 flags: the states, DC, three territories, two commonwealths -- 28 a side on granite pillars, the state's name on each
FL_Z0, FL_Z1 = 316.0, 379.0
# (on the paving's two edges, which open out by 2 m toward the concourse)
PIL = [[r4(x0 + 2.0 * (z - 311.0) / 71.0), y_(PL), r4(z), 0] for x0 in (7.0 + .75, 17.0 - .75) for z in [FL_Z0 + (FL_Z1 - FL_Z0) * k / 27 for k in range(28)]]
A("flag pillars", box(.9, .9, 3.2, PIL), about="the AVENUE OF FLAGS' granite pillars, 28 a side, each with a state's name and the year it joined")
A("flagpoles", {"type": "column", "radius": .07, "height": 8.5, "sides": 4, "taper": .7, "at": [[p[0], r4(p[1] + 3.2), p[2], 0] for p in PIL]},
  about="a flagpole on every pillar")
FLAG_KINDS = {"blue": [], "white": [], "red": [], "gold": []}
SEQ = "bbwbbbbrbbbwbbbbbwbbrbbbbbbgbbwbbbrbbwbbbbbgbbbwbbbrbwbb"     # (blue fields the most of them)
for k, p in enumerate(PIL):
    kind = {"b": "blue", "w": "white", "r": "red", "g": "gold"}[SEQ[k % len(SEQ)]]
    FLAG_KINDS[kind].append([r4(p[0] + 1.1), r4(p[1] + 10.2), p[2], 0])
FLAGS = []
for kind, at_ in FLAG_KINDS.items():
    if not at_: continue
    # (5 cm thick, each drooping a little from its pole: tipped 9 degrees about its hoist's top)
    A(f"flags {kind}", box(2.2, .05, 1.4, at_, cantilever=True, lean={"deg": 9, "toward": [-1, 0], "at": [-1.1, 1.4, 0], "each": True}),
      "the 56 FLAGS, hanging in a light wind" if kind == "blue" else None); FLAGS.append(f"flags {kind}")
# the shops and the information center by the concourse; the entrance's canopy
BLD = []
def building(name, oid, lvl, h, about=None, door_to=None, glass=False, interior=True):
    P = wound(ring(oid))
    if len(P) > 3 and math.dist(P[0], P[-1]) < .05: P = P[:-1]
    # (the outline's faces; a door and windows in the face nearest door_to)
    faces = {}
    if door_to:
        best = min([i for i in range(len(P)) if math.dist(P[i], P[(i + 1) % len(P)]) >= 3.5], key=lambda i: math.dist(((P[i][0] + P[(i + 1) % len(P)][0]) / 2, (P[i][1] + P[(i + 1) % len(P)][1]) / 2), door_to)
                   - math.dist(P[i], P[(i + 1) % len(P)]) * .15)
        L = math.dist(P[best], P[(best + 1) % len(P)])
        ops = [{"at": 0, "width": 2.0, "sill": 0, "springing": 2.6, "head": {"profile": "flat"}, "glass": False}]
        for k in range(1, int((L / 2 - 1.5) // 3.6) + 1):
            for s in (-1, 1): ops.append({"at": r4(s * (1.0 + 3.6 * k - 1.5)), "width": 2.4, "sill": .9, "springing": r4(min(h - .8, 3.0)), "head": {"profile": "flat"}, "glass": True})
        faces[str(best)] = ops
    lo = min(gy(x, z) for x, z in P) - .6
    if lvl - lo > .3:
        A(f"{name} plinth", {"type": "prism", "plan": plan(P), "height": r4(lvl - lo), "walked": True, "at": [[0, y_(lo), 0, 0]]}); BLD.append(f"{name} plinth")
    if glass:
        for i in range(len(P)):
            L = math.dist(P[i], P[(i + 1) % len(P)])
            if str(i) not in faces and L >= 4.5:
                n = int((L - 1.0) // 3.6)
                faces[str(i)] = [{"at": r4((k - (n - 1) / 2) * 3.6), "width": 2.8, "sill": 1.0, "springing": r4(min(h - .8, 3.6)), "head": {"profile": "flat"}, "glass": True}
                                 for k in range(n)]
    A(name, {"type": "enclosure", "plan": plan(P), "thickness": .35, "height": r4(h), "openings": [], "faces": faces, "interior": interior,
             "at": [[0, y_(lvl), 0, 0]]}, about)
    A(f"{name} floor", {"type": "prism", "plan": plan(P), "height": .2, "walked": True, "at": [[0, y_(lvl - .2), 0, 0]]})
    A(f"{name} roof", {"type": "prism", "plan": plan(P), "height": .45, "flatRoof": True, "at": [[0, y_(lvl + h), 0, 0]]})
    BLD.extend([name, f"{name} floor", f"{name} roof"])
CONC = (19.0, 450.0)
building("gift shop", 1007087084, PL, 6.0, "the GIFT SHOP by the concourse (OSM), granite-faced", door_to=CONC)
building("cafe", 1007087085, PL, 6.5, "CARVERS CAFE and the ice-cream shop (OSM)", door_to=CONC)
building("information center", 168994092, PL, 4.5, "the INFORMATION CENTER and bookstore at the entrance (OSM)", door_to=(19.0, 500.0))
building("kiosk", 168994097, PL, 3.6, door_to=(19.0, 500.0))
CAN = ring(1232490225)
PIER_LO = min(min(PL, gy(x, z)) for x, z in CAN[::2]) - .5
A("entrance piers", box(1.2, 1.2, r4(PL + 5.2 - PIER_LO), [[r4(x), y_(PIER_LO), r4(z), 0] for x, z in CAN[::2]]),
  about="the ENTRANCE: a flat canopy on granite piers over the way in (OSM)")
A("entrance canopy", {"type": "prism", "plan": plan(CAN), "height": .6, "flatRoof": True, "at": [[0, y_(PL + 5.2), 0, 0]]})
BLD += ["entrance canopy", "entrance piers"]
building("nps office", 168994098, BUILDINGS["nps office"][1], 5.0, "the NPS ADMINISTRATION building west of the terrace (OSM)", door_to=(-30.0, 330.0), glass=True)
building("nps annex", 1009185488, BUILDINGS["nps annex"][1], 4.2, door_to=(-30.0, 305.0))
building("restrooms", 1278898854, BUILDINGS["restrooms"][1], 3.6, door_to=(110.0, 298.0))
# THE SCULPTOR'S STUDIO (1939): a timber hall, the great north-west window toward the mountain, Borglum's plaster model inside
st_lvl = BUILDINGS["sculptors studio"][1]
building("sculptors studio", 232284860, st_lvl, 5.5, "the SCULPTOR'S STUDIO (1939, OSM): Borglum's second studio, timber, its great window toward the mountain",
         door_to=(0.0, 0.0), glass=True)
building("studio annex", 1009185487, BUILDINGS["studio annex"][1], 4.0, door_to=(200.0, 260.0))
sc = byid[232284860].centre
A("studio model stand", box(5.4, 2.2, .9, [[r4(sc[0]), y_(st_lvl), r4(sc[1]), r4(math.radians(-46))]]))
A("studio model", {"type": "loft", "axis": "y", "sides": 10, "smooth": 2, "at": [[r4(sc[0]), y_(st_lvl + .9), r4(sc[1]), r4(math.radians(-46))]],
                   "sections": [{"s": 0, "a": 2.6, "b": 1.0}, {"s": 1.0, "a": 2.3, "b": .9}, {"s": 2.0, "a": 2.0, "b": .7}, {"s": 2.6, "a": 1.2, "b": .5}, {"s": 3.0, "a": .3, "b": .2}]},
  about="Borglum's plaster MODEL of the four, 1:12, on its stand (a mass only)")
BLD += ["studio model", "studio model stand"]

# ======================================================================== THE TERRACE, THE MUSEUM, THE AMPHITHEATRE
MH = PL - .5 - MF
P = wound(MUSEUM)
while any(math.dist(P[i], P[(i + 1) % len(P)]) < 3.5 for i in range(len(P))):     # (no stub faces: a short jog in OSM's outline evened out)
    i = next(i for i in range(len(P)) if math.dist(P[i], P[(i + 1) % len(P)]) < 3.5); del P[(i + 1) % len(P)]
MUSEUM = P
front = [i for i in range(len(P)) if (P[i][1] + P[(i + 1) % len(P)][1]) / 2 < 292 and (P[i][0] + P[(i + 1) % len(P)][0]) / 2 < 30 and abs(P[(i + 1) % len(P)][0] - P[i][0]) > abs(P[(i + 1) % len(P)][1] - P[i][1])]
mfaces = {}
for i in front:
    L = math.dist(P[i], P[(i + 1) % len(P)])
    n = int((L - 1.0) // 3.4)
    ops = [{"at": r4((k - (n - 1) / 2) * 3.4), "width": 2.8, "sill": .4, "springing": r4(MH - .7), "head": {"profile": "flat"}, "glass": True} for k in range(n)]
    if L > 14 and n % 2: ops[n // 2] = {"at": 0, "width": 2.8, "sill": 0, "springing": 3.0, "head": {"profile": "flat"}, "glass": False}
    mfaces[str(i)] = ops
A("museum", {"type": "enclosure", "plan": plan(P), "thickness": .5, "height": r4(MH), "openings": [], "faces": mfaces, "interior": True,
             "at": [[0, y_(MF), 0, 0]]},
  about="the LINCOLN BORGLUM VISITOR CENTER and museum (1998), under the terrace, its glass front on the amphitheatre (OSM)")
A("museum floor", {"type": "prism", "plan": plan(P), "height": .3, "walked": True, "at": [[0, y_(MF - .3), 0, 0]]})
A("terrace slab", {"type": "prism", "plan": plan(TERRACE), "height": .5, "walked": True, "at": [[0, y_(PL - .5), 0, 0]]},
  about="the GRAND VIEW TERRACE (1998) on the museum's roof: the classic view of the heads, ~300 m off and 100 m up")
A("museum roof", {"type": "prism", "plan": plan(P), "height": .5, "flatRoof": True, "walked": True, "at": [[0, y_(PL - .5), 0, 0]]})
EDGE = [(-12.5, 289.0), (-6.0, 289.4), (9.9, 290.2), (25.4, 289.0), (36.2, 287.0)]
A("terrace parapet", {"type": "sweep", "step": 1.0, "profile": [[-.3, 0], [.3, 0], [.3, 1.1], [-.3, 1.1]], "path": [[r4(x), y_(PL), r4(z)] for x, z in EDGE]},
  about="the terrace's granite parapet")
# exhibits: cases, the model of the mountain, benches
mc = (12.0, 298.0)
A("museum cases", box(1.2, 3.6, 1.1, [[r4(mc[0] + dx), y_(MF), r4(mc[1] + dz), 0] for dx, dz in ((-18, 0), (-12, 4), (-6, 0), (6, 4), (12, 0), (17, 1))], flatRoof=True),
  about="the museum's exhibit cases: the carving, the presidents, the workers' tools")
A("museum model stand", box(4.4, 3.2, .9, [[r4(mc[0]), y_(MF), r4(mc[1] + 1), 0]]))
A("museum model", {"type": "loft", "axis": "y", "sides": 10, "smooth": 1, "at": [[r4(mc[0]), y_(MF + .9), r4(mc[1] + 1), 0]],
                   "sections": [{"s": 0, "a": 2.0, "b": 1.4}, {"s": .7, "a": 1.6, "b": 1.1}, {"s": 1.3, "a": .7, "b": .6}, {"s": 1.6, "a": .1, "b": .1}]})
MUS = ["museum", "museum floor", "museum roof", "museum cases", "museum model", "museum model stand"]
AMPH_W = []
# the stairs from the terrace's level down to the museum's door and the amphitheatre's top walk, either side
slab("amphitheatre walk", WALK, MF, depth=1.0, about="the walk along the amphitheatre's top before the museum's glass front")
for nm, x in STAIR_X:
    n = STAIR_N
    fx, fz, fyaw = flight_foot((x, STAIR_Z0), (0.0, 1.0), 3.0)
    A(nm, {"type": "flight", "width": 3.0, "run": .3, "steps": n, "base": y_(MF), "top": y_(PL), "landing": 0, "ground": y_(MF - 1.0), "railing": False,
           "at": [[r4(fx), 0, r4(fz), r4(fyaw)]]}, "the stairs from the terrace down to the museum's door and the amphitheatre (OSM)" if x < 0 else None)
# the rows: 24 of them, each AM_RISE over the one before, on arcs round the stage; benches on them, broken by the aisles
rows, benches = [], []
AISLES = [-.2, .17]
for k in range(AM_ROWS):
    r = AM_R0 + (k + .5) * AM_D; th = am_hw(r) / r
    n = 10
    rows.append([[r4(AM_C[0] + r * math.sin(-th + 2 * th * i / n)), y_(ST + (k + 1) * AM_RISE), r4(AM_C[1] + r * math.cos(-th + 2 * th * i / n))] for i in range(n + 1)])
    rb = AM_R0 + (k + 1) * AM_D - .45
    g = 1.0 / rb
    cuts = [(-th + 1.4 / rb, AISLES[0] - g), (AISLES[0] + g, AISLES[1] - g), (AISLES[1] + g, th - 1.4 / rb)]
    for t0, t1 in cuts:
        m = max(2, int((t1 - t0) * rb / 4))
        benches.append([[r4(AM_C[0] + rb * math.sin(t0 + (t1 - t0) * i / m)), y_(ST + (k + 1) * AM_RISE), r4(AM_C[1] + rb * math.cos(t0 + (t1 - t0) * i / m))] for i in range(m + 1)])
A("amphitheatre rows", {"type": "sweep", "step": 4.0, "profile": [[-AM_D / 2 - .02, -1.6], [AM_D / 2 + .02, -1.6], [AM_D / 2 + .02, 0], [-AM_D / 2 - .02, 0]],
                        "paths": rows, "walked": True},
  about="the AMPHITHEATRE (1998): 24 rows stepping down to the stage, the heads over it as its backdrop (OSM outline)")
A("amphitheatre benches", {"type": "sweep", "step": 5.0, "profile": [[-.22, 0], [.22, 0], [.22, .45], [-.22, .45]], "paths": benches},
  about="its benches, broken by two aisles and the stairs at its sides")
A("orchestra", {"type": "prism", "plan": plan([(-6.0, 219.0), (26.0, 219.0), (26.0, 231.5), (-6.0, 231.5)]), "height": 1.0, "walked": True,
                "at": [[0, y_(ST - 1.0), 0, 0]]}, about="the floor before the stage")
A("stage", {"type": "prism", "plan": plan(STAGE), "height": .45, "walked": True, "at": [[0, y_(ST), 0, 0]]},
  about="the stage (OSM), the evening programme's and the lighting ceremony's")
# (a granite cheek wall either side of each: its foot on the ground under the walk, its top sloping with the flight)
WL = STAIR_Z1 - STAIR_Z0 + .3
A("stair cheek walls", {"type": "prism", "plan": plan([(-.15, 0.0), (.15, 0.0), (.15, WL), (-.15, WL)]), "height": 2.2,
                        "slope": [0, r4((PL - MF) / WL)], "at": [[r4(x + sx * 1.65), y_(MF - 1.2), r4(STAIR_Z0 - .3), 0] for _, x in STAIR_X for sx in (-1, 1)]},
  about="the stairs' granite cheek walls, their coping at the handrail's height over the treads")
AMPH_W.append("stair cheek walls")
AMPH = AMPH_W + ["amphitheatre walk", "west stair", "east stair", "amphitheatre rows", "amphitheatre benches", "orchestra", "stage"]

# ======================================================================== THE PONDEROSA PINES
NOT = [P for P, _ in PLATFORMS] + [STAGE]
pines = []
SPOTS = [(gx, gz, 11) for gx in range(int(FX0) + 6, int(FX1) - 6, 33) for gz in range(int(FZ0) + 6, int(FZ1) - 6, 33)]
SPOTS += [(gx, gz, 7) for gx in range(-110, 170, 19) for gz in range(112, 282, 19) if (gx + gz) % 33 > 9]   # (the wood between the terrace and the talus)
for gx, gz, jit in SPOTS:
        x, z = min(FX1 - 3, max(FX0 + 3, gx + R.uniform(-jit, jit))), min(FZ1 - 3, max(FZ0 + 3, gz + R.uniform(-jit, jit)))
        if any(math.dist((x, z), (p[0], p[2])) < 6 for p in pines): continue
        far = math.hypot((x - 10) / 260, (z - 200) / 380) > 1
        if far and R.random() < .45: continue
        d = z - table(CLIFF, x)
        if (-90 < x < 75 and -45 < d < 6): continue
        if inside_pt((x, z), SCREE) and (d < 28 or R.random() < .3): continue       # (pines into the talus's lower reaches and sides)
        if any(inside_pt((x, z), P) for P in ROCKS) and R.random() < .6: continue
        if am_at(x, z)[2] or any(poly_d((x, z), P) < 6 for P in NOT) or poly_d((x, z), MUSEUM) < 9: continue
        if any(seg_d((x, z), a, b) < w / 2 + 3 for a, b, _, _, w, _ in SEGS): continue
        if max(abs(gy_rel(x + 2, z) - gy_rel(x - 2, z)), abs(gy_rel(x, z + 2) - gy_rel(x, z - 2))) > 1.6: continue   # (not on the steepest pitches)
        pines.append([r4(x), r4(gy_rel(x, z) - .4), r4(z), r4(R.uniform(0, 6.28))])
A("pine trunks", {"type": "column", "radius": .32, "height": 9.0, "sides": 3, "taper": .55, "at": pines},
  about="PONDEROSA PINES of the Black Hills: tall straight trunks, open crowns")
A("pine crowns", {"type": "loft", "axis": "y", "sides": 5, "smooth": 1, "at": [[p[0], r4(p[1] + 6.0), p[2], p[3]] for p in pines],
                  "sections": [{"s": 0, "a": 2.2, "b": 2.0}, {"s": 4.0, "a": 3.4, "b": 3.0, "u": .4}, {"s": 12.0, "a": .5, "b": .5}]})

# ======================================================================== WRITE
D.first(GROUND["rock"] + GROUND["carved"] + GROUND["talus"] + GROUND["forest"])
ABOUT = (f"MOUNT RUSHMORE NATIONAL MEMORIAL, Black Hills, South Dakota (Gutzon and Lincoln Borglum, 1927-41), on its surveyed plan ({ATTRIBUTION}) "
         f"and ground ({CREDIT}): the four heads, each about 18 m, carved in the granite of the south-east face -- WASHINGTON foremost, the "
         "coat's collar and lapels below; JEFFERSON set back, his chin raised; ROOSEVELT deep in the recess, pince-nez and moustache; LINCOLN "
         "bearded on the right; the eyes carved as hollows round a peg of stone -- the pale carving in the grey weathered rock, the summit "
         "(1,745 m) behind, the canyon with the HALL OF RECORDS' door, the TALUS of blasted rock below; the AVENUE OF FLAGS (56 flags on granite "
         "pillars), the GRAND VIEW TERRACE on the LINCOLN BORGLUM VISITOR CENTER, the AMPHITHEATRE, the PRESIDENTIAL TRAIL's walks, boardwalk and "
         "stairs along the talus's foot, the SCULPTOR'S STUDIO, the shops at the entrance; ponderosa pines. (code/tools/archgen/rushmore.py)")
D.write(f"assets/architecture/{NAME}.json", name="Mount Rushmore", about=ABOUT, params={"detail": 4}, era="1941-today", region="United States (South Dakota)")

HEADPARTS = [n for n in FACES if n not in SHADE]     # (the eyes the same granite: their depth makes their shadow)
rules = [
    {"parts": GROUND["forest"], "color": "#4b5431", "accent": "#3c4628", "pat": "plaster", "_about": "the forest floor under the pines, dark with needles and grass"},
    {"parts": GROUND["rock"], "pattern": "stone/rock face", "palette": ["#8e8a83", "#6f6b65", "#a19d95", "#4d4a46"], "moss": False,
     "_about": "the grey weathered granite of the mountain, dark-streaked"},
    {"parts": GROUND["scrub"], "pattern": "stone/rock face", "palette": ["#7e7a68", "#66654f", "#8f8b7c", "#4e5634"], "moss": False,
     "_about": "the rock's broken edge into the forest: granite with grass and needles in its cracks"},
    {"parts": GROUND["talus"], "pattern": "stone/rock face", "palette": ["#857b6e", "#6c6357", "#978e81", "#5a5349"], "moss": False,
     "_about": "the talus: blasted granite rubble, weathered grey-brown"},
    {"parts": ["talus blocks", "talus boulders"], "color": "#8a8174", "accent": "#6e665b", "pat": "plaster", "_about": "the rubble's blocks"},
    {"parts": ["pine trunks"], "color": "#6b4a32", "accent": "#55392a", "pat": "plaster", "_about": "the ponderosas' red-brown bark"},
    {"parts": ["pine crowns"], "color": "#3a4f2e", "accent": "#2e4025", "pat": "plaster", "_about": "the dark ponderosa pines"},
    {"parts": GROUND["carved"], "pattern": "stone/rock face", "palette": ["#c2beb5", "#aeaaa1", "#d0ccc4", "#97938a"], "moss": False,
     "_about": "the rock cut back round the heads, fresh and pale"},
    {"parts": SHADE, "color": "#7d786f", "accent": "#6c675f", "pat": "plaster", "_about": "the shadow line under Washington's collar"},
    {"parts": ["washington rough rock"], "pattern": "stone/rock face", "palette": ["#9a958c", "#7b776f", "#aaa69d", "#5e5b55"], "moss": False,
     "_about": "unfinished granite"},
    {"parts": HEADPARTS, "pattern": "stone/granite", "palette": ["#d8d4cc", "#cbc7be", "#e4e0d8", "#b4b0a6"], "moss": False, "_about": "the carved faces, the granite fresh and pale"},
    {"parts": ["hall of records"], "color": "#2e2c2a", "accent": "#242220", "pat": "plaster", "_about": "the vault's dark mouth"},
    {"parts": ["hall of records capstone"] + PAVE + ["terrace slab", "museum roof", "terrace parapet", "amphitheatre walk", "orchestra", "stage",
                                                     "flag pillars", "entrance piers"],
     "color": "#c9bfb2", "accent": "#b8ad9f", "pat": "ashlar", "_about": "the memorial's pale pink-grey granite: the paving, the pillars, the terrace"},
    {"parts": AMPH_W, "color": "#c9bfb2", "accent": "#b8ad9f", "pat": "ashlar"},
    {"parts": ["amphitheatre rows", "west stair", "east stair"], "color": "#bdb5aa", "accent": "#aaa296", "pat": "plaster", "_about": "the rows' concrete"},
    {"parts": ["amphitheatre benches"], "color": "#8a6a48", "accent": "#765a3c", "pat": "plaster", "_about": "the benches' timber"},
    {"parts": ["flagpoles"], "color": "#c8c8c4", "accent": "#b0b0ac", "pat": "plaster"},
    {"parts": ["flags blue"], "color": "#2c4a8c", "accent": "#d8c070", "pat": "plaster", "_about": "the state flags, most of them a seal on blue"},
    {"parts": ["flags white"], "color": "#ecebe6", "accent": "#b83a32", "pat": "plaster"},
    {"parts": ["flags red"], "color": "#b8352e", "accent": "#efeee8", "pat": "plaster"},
    {"parts": ["flags gold"], "color": "#d9b13a", "accent": "#2c4a8c", "pat": "plaster"},
    {"parts": [n for n in WAYPARTS if n.startswith("boardwalk")], "color": "#8a6c4c", "accent": "#735a3e", "pat": "plaster", "_about": "the boardwalk's timber"},
    {"parts": [n for n in WAYPARTS if not n.startswith("boardwalk")], "color": "#b9b2a6", "accent": "#a59e92", "pat": "plaster", "_about": "the walks' concrete and paving"},
    {"parts": [n for n in BLD if n.startswith(("sculptors studio", "studio annex")) and not n.endswith(("floor", "plinth"))], "color": "#7a5a3e", "accent": "#5e4430",
     "pat": "plaster", "_about": "the studio's timber"},
    {"parts": ["studio model", "museum model"], "color": "#e8e4dc", "accent": "#d4d0c8", "pat": "plaster", "_about": "plaster models"},
    {"parts": [n for n in BLD + MUS if not n.startswith(("sculptors studio", "studio annex", "studio model", "museum model"))], "color": "#b9ab9c", "accent": "#a4968a",
     "pat": "ashlar", "_about": "the 1990s buildings faced in the memorial's granite"},
]
write_json(f"assets/finishes/{NAME}.json", {"name": "Mount Rushmore", "building": f"architecture/{NAME}",
           "_about": "Mount Rushmore (code/tools/archgen/rushmore.py): the heads in pale fresh granite, the mountain's grey weathered granite, the pale talus, "
                     "dark ponderosa pines on the needle floor; the memorial's pale pink-grey granite paving, pillars and buildings, the flags.",
           "stone": {"color": "#bdb8ae", "accent": "#a8a398", "pat": "ashlar"}, "rules": rules})
print(NAME, "Y0", Y0, "parts", len(D.parts), "pines", len(pines), "flights", len(FLIGHTS),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
