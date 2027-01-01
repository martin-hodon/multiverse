# MACHU PICCHU (Cusco region, Peru): the Inca royal estate of Pachacuti (c. 1450-1540) on the saddle of its ridge between
# the peaks of MACHU PICCHU (south) and HUAYNA PICCHU (north), 450 m over the loop of the Urubamba -- as it stands today:
# roofless granite houses and temples, a few re-thatched, the agricultural terraces, the lawns of the plazas.
#
# THE FRAME: OpenStreetMap's, unturned -- x EAST, z SOUTH (north is -z), metres from 13.1631 S, 72.5450 W shifted (OX, OZ)
# so the origin falls by the Main Plaza; y up from the frame's lowest edge (the Urubamba's gorge, Y0 m over the sea).
#
# SURVEYED (OSM, (c) OpenStreetMap contributors, ODbL: code/tools/archgen/osm/machu-picchu.json): every house and temple's
# footprint (~105), the 180-odd RETAINING WALLS of the terraces -- agricultural, urban, the plaza's, the Intihuatana hill's
# -- the free-standing walls, the stairs and paths, the named places (the Intihuatana, the Temple of the Sun and the Royal
# Tomb, the Main Temple, the Three Windows, the Sacred Plaza, the Royal Residence, the Condor, the city gate, the
# Guardhouse and the Funerary Rock, the Sacred Rock, the peaks with their heights). THE GROUND: the AWS Terrain Tiles
# (SRTM, ~30 m; code/tools/archgen/osm/machu-picchu-dem.json, dem.py): the ridge, the gorge, the flanks of both mountains.
# BUILT FROM THEM:
#  THE TERRACES (inca.Terraces): each retaining wall the front of a level step running back uphill to the next wall, its top
#    the slope's height there -- so the walls' rises come out of the survey and the slope (1-3 m), each step with a steep
#    stair cut into its front where a mapped stair or path crosses it (else at its deepest): every terrace is walked.
#  THE HOUSES (inca.Houses): on their footprints, granite fieldstone 0.7 m thick, 2.5-3.2 m to the eaves, the two gables at
#    55 degrees, a trapezoid door in the long side toward the open ground, a trapezoid window opposite on the longer ones;
#    the fine houses of the Hanan sector (the Royal Residence, the Sun's precinct, the Sacred Plaza's) in fitted ashlar
#    with their inner walls lined with trapezoid niches; seven re-thatched in ichu grass with their stone roof pegs.
#  THE TEMPLES: the MAIN TEMPLE (three walls round its altar stone, open to the Sacred Plaza), the TEMPLE OF THE THREE
#    WINDOWS (its east wall of polygonal blocks pierced by the three great trapezoid windows over the Main Plaza, its west
#    side open on a stone pillar), the House of the Priest and the Ornaments (niched); the TORREON (Temple of the Sun),
#    its curved wall of the finest ashlar on its granite outcrop with the two sunrise windows, the ROYAL TOMB's cave
#    under it; the INTIHUATANA on its terraced hill-pyramid; the TEMPLE OF THE CONDOR (its walls round the rock wings,
#    the carved head on the floor); the GROUP OF THE THREE DOORWAYS on the plaza.
#  THE CITY GATE in the city wall at the top of the urban sector, the DRY MOAT and the great stairs beside it down to the
#    east between the urban and the agricultural sector, the chain of FOUNTAINS down the channel from the Sun's precinct.
#  HUAYNA PICCHU, the sugarloaf north of the city, from the DEM sharpened to its surveyed 2,693 m (the 30 m DEM blunts it to
#    ~2,510), its summit terraces; Huchuy Picchu; MACHU PICCHU mountain's flank rising south.
# ESTIMATED: the Main Plaza lowered to one level (~2,433 m; the 30 m DEM smooths it into the sectors), the Intihuatana's hill
#   raised to ~2,452 m (78 steps over the Sacred Plaza), the walls' heights and pitch, the moat's depth (~2.5 m).
# NOT BUILT: the quarry's boulders, the Inca bridge and trail, the inner partitions and the kanchas' gateways, the
#   flying stairs on the terrace faces, the two-storey houses' upper floors, the river.
#
# Writes assets/architecture/machu-picchu.json and assets/finishes/machu-picchu.json (and adds them to assets/index.json).
#     python3 code/tools/archgen/machu_picchu.py
#     MP_CHECK=1 python3 code/tools/archgen/machu_picchu.py    # the urban and agricultural sectors alone, on their own ground,
#                                                         # y 0 at the entrance -- for the reach check (written in place)
import os, json, math, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, rough_stone, wall_at, index_add
from geom import area2, inside_pt
from osmplan import Site, ATTRIBUTION
from dem import Dem, CREDIT
from inca import trap, niche_row, Houses, Terraces, yaw_of
from stairs import flight_foot

CHECK = bool(os.environ.get("MP_CHECK"))
D = Doc(); add = D.add
ORIGIN = (-13.1631, -72.5450)
OX, OZ = -25.0, 0.0
def P(x, z): return (r4(x - OX), r4(z - OZ))
Q = math.pi / 2
OSM = Site("machu-picchu", origin=ORIGIN)
DEM = Dem("machu-picchu")
byid = {f.id: f for f in OSM.features}
node = lambda name: next(f.outer[0] for f in OSM.features if f.name == name and len(f.outer) == 1)
R = random.Random(7)

# ============================================================ THE GROUND (metres over the sea)
HP_TOP, HP = 2693.0, node("Montaña Huayna Picchu")
HU_TOP, HU = 2479.0, node("Huchuy Picchu")
INTI = node("Intihuantana")
PLAZA_A, PLAZA_B, PLAZA_Y = (-36.0, -62.0), (2.0, 36.0), 2433.0      # (the Main Plaza's axis and its lawn's level)
MOAT = [(-1.0, 188.0), (31.0, 156.0), (62.0, 130.0)]                 # (between the two great stairs, down from the gate)
CORE = [((-5, 182), 2456.0), ((38, 239), 2468.0), ((-40, 150), 2447.0), ((27, 108), 2442.0), ((15, 84), 2440.0), ((-35, 63), 2441.0),
        ((-25, 100), 2444.0), ((5, -47), 2436.0), ((40, -30), 2434.0), ((50, 52), 2433.0), ((20, -90), 2432.0), ((-87, -150), 2427.0),
        ((-60, -90), 2430.0), ((60, 150), 2447.0), ((-20, -15), 2433.0), ((90, 100), 2428.0),
        ((150, 172), 2426.0), ((125, 115), 2424.0), ((100, 195), 2444.0), ((160, 200), 2432.0)]
def segd(p, a, b):
    ex, ez = b[0] - a[0], b[1] - a[1]; L2 = ex * ex + ez * ez
    t = max(0.0, min(1.0, ((p[0] - a[0]) * ex + (p[1] - a[1]) * ez) / L2))
    return math.hypot(p[0] - a[0] - t * ex, p[1] - a[1] - t * ez)
smooth = lambda t: 0.0 if t <= 0 else 1.0 if t >= 1 else t * t * (3 - 2 * t)
def elev(x, z):
    """the ground: the DEM, Huayna Picchu and Huchuy Picchu sharpened to their surveyed tops, the plaza and the hill shaped"""
    e = DEM(x, z)
    # (the 30 m DEM fills the saddle: ~2,446 m on the plaza, surveyed ~2,430 -- the city's ground let down 12 m, fading out
    #  250 m off; the peaks are set to their own surveyed heights below)
    e -= 12.0 * (1 - smooth((math.hypot(x - 20, (z - 60) * .8) - 170) / 130))
    # (in the city the 30 m DEM even turns the sectors round -- the Sacred Plaza under the Main Plaza: its relief there is
    #  set from the sectors' known order instead, the ridge falling north-east from the city gate; ESTIMATED levels)
    k = 1 - smooth((math.hypot(x - 20, (z - 50) * .75) - 135) / 70)
    if k > 0:
        num = den = 0.0
        for (cx, cz), ce in CORE:
            w_ = 1.0 / (25.0 + (x - cx) ** 2 + (z - cz) ** 2)
            num += w_ * ce; den += w_
        e = e * (1 - k) + (num / den) * k
    r = math.hypot(x - HP[0], (z - HP[1]) / 1.15)
    e = max(e, HP_TOP - 232 * (r / 125) ** 1.45)                    # (a sugarloaf: 60 degrees on its flanks, rounded on top)
    e = max(e, HU_TOP - 55 * (math.hypot(x - HU[0], z - HU[1]) / 45) ** 1.4)
    w = 1 - smooth((segd((x, z), PLAZA_A, PLAZA_B) - 14) / 26)        # (the plaza: one lawn level, lower than both sectors)
    e = e * (1 - w) + (PLAZA_Y + .012 * (z - PLAZA_A[1])) * w
    e = max(e, 2452.0 - .62 * math.hypot(x - INTI[0], z - INTI[1]))   # (the Intihuatana's hill)
    return e
# the frame: 1.2 km by 1.68 km round the saddle, the ground every 30 m; finer (10 m) over the city and over Huayna Picchu
FX0, FX1, FZ0, FZ1, C0 = -570.0, 630.0, -990.0, 690.0, 30.0
SITE_BOX = (-150.0, -210.0, 270.0, 330.0)
HP_BOX = (-300.0, -900.0, 60.0, -540.0)
if CHECK: FX0, FZ0, FX1, FZ1 = SITE_BOX
FINE = [SITE_BOX] if CHECK else [SITE_BOX, HP_BOX]
MOATD = lambda p: min(segd(p, a, b) for a, b in zip(MOAT, MOAT[1:]))
def ground(x, z):
    """the ground as drawn: in the city a little under the slope (the terraces stand on it), the moat sunk into it"""
    e = elev(x, z)
    if SITE_BOX[0] <= x <= SITE_BOX[2] and SITE_BOX[1] <= z <= SITE_BOX[3]:
        e -= .35 + 2.6 * max(0.0, 1 - MOATD((x, z)) / 9.0)
    return e
ENTRY = (205.0, 300.0)            # (the way in from the road: the Control by the bus stop)
if CHECK: Y0 = ground(*ENTRY) - .2
else:
    nx0, nz0 = int((FX1 - FX0) / C0) + 1, int((FZ1 - FZ0) / C0) + 1
    Y0 = math.floor(min([ground(FX0 + i * C0, z) for i in range(nx0) for z in (FZ0, FZ1)] + [ground(x, FZ0 + j * C0) for j in range(nz0) for x in (FX0, FX1)]) - .1)

class Grid:
    """a terrain grid's nodes (metres over the sea) and its surface as the engine splits it (the shorter diagonal)"""
    def __init__(self, box, cell, f):
        self.x0, self.z0, self.x1, self.z1 = box; self.c = cell
        self.nx, self.nz = int(round((self.x1 - self.x0) / cell)) + 1, int(round((self.z1 - self.z0) / cell)) + 1
        self.H = [[f(self.x0 + i * cell, self.z0 + j * cell) for i in range(self.nx)] for j in range(self.nz)]
    def has(self, x, z): return self.x0 <= x <= self.x1 and self.z0 <= z <= self.z1
    def y(self, x, z):
        fi, fj = (x - self.x0) / self.c, (z - self.z0) / self.c
        i, j = max(0, min(self.nx - 2, int(fi))), max(0, min(self.nz - 2, int(fj))); u, v = fi - i, fj - j
        h00, h10, h01, h11 = self.H[j][i], self.H[j][i + 1], self.H[j + 1][i], self.H[j + 1][i + 1]
        if abs(h00 - h11) <= abs(h10 - h01):
            return h00 + (h10 - h00) * u + (h11 - h10) * v if u >= v else h00 + (h11 - h01) * u + (h01 - h00) * v
        return h00 + (h10 - h00) * u + (h01 - h00) * v if u + v <= 1 else h11 + (h01 - h11) * (1 - u) + (h10 - h11) * (1 - v)
OUT = Grid((FX0, FZ0, FX1, FZ1), C0, ground)
def edge_matched(box, cell):
    """a finer grid whose rim follows the coarse one's surface (no crack where they meet)"""
    x0, z0, x1, z1 = box
    def f(x, z):
        if x in (x0, x1) or z in (z0, z1): return OUT.y(x, z)
        return ground(x, z)
    return Grid(box, cell, f)
FG = [OUT] if CHECK else []
FG = [edge_matched(b, 10.0) for b in FINE] if not CHECK else [Grid(SITE_BOX, 10.0, ground)]
def gy(x, z):
    """the drawn ground's height (metres over the sea)"""
    for g in FG:
        if g.has(x, z): return g.y(x, z)
    return OUT.y(x, z)

# ============================================================ THE TERRACES
inbox = lambda p, b=SITE_BOX, m=0.0: b[0] + m <= p[0] <= b[2] - m and b[1] + m <= p[1] <= b[3] - m
RET = [f.outer for f in OSM.find(barrier="retaining_wall") if all(inbox(p, m=12) for p in f.outer) and math.dist(f.centre, (20, 50)) < 200]
WAYS = [f.outer for f in OSM.find(highway="steps")] + [f.outer for f in OSM.find(highway="footway")]
# (the walls' lower side is on their right, as OSM draws them. Each STACK hangs from its top terrace, held to the slope
#  behind it, every step under it a fixed rise lower: 2.2 m in the fields and on the flanks, 1.3 m among the houses,
#  1.0 m in the plaza -- and the ground under them is let down to them, the forest below the lowest wall taking the
#  difference, never more than ~3 m under it)
from shapes import inset_points
AVOID = [[tuple(q) for q in inset_points(list(reversed(f.outer)) if area2(f.outer) > 0 else f.outer, -1.6)] for f in OSM.find(building=None) if f.closed and len(f.outer) > 2 and inbox(f.centre)]
AVOID.append([(INTI[0] + 3.2 * math.cos(k * math.pi / 6), INTI[1] + 3.2 * math.sin(k * math.pi / 6)) for k in range(12)])
for a, b in zip(MOAT, MOAT[1:]):                 # (nor across the moat's side walls)
    L = math.dist(a, b); ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L; w = 3.0
    AVOID.append([(a[0] - ux * w - uz * w, a[1] - uz * w + ux * w), (b[0] + ux * w - uz * w, b[1] + uz * w + ux * w),
                  (b[0] + ux * w + uz * w, b[1] + uz * w - ux * w), (a[0] - ux * w + uz * w, a[1] - uz * w - ux * w)])
HOUSEC = [f.centre for f in OSM.find(building=None) if f.closed and inbox(f.centre)]
def rise0(p):
    if segd(p, PLAZA_A, PLAZA_B) < 28: return 1.0
    if any(math.dist(p, c) < 14 for c in HOUSEC): return 1.8 if (p[0] < -40 or p[0] > 90) else 1.3    # (the flanks' house terraces steeper than the town's)
    return 2.2
T = Terraces(RET, elev, gy, ways=WAYS, avoid=AVOID, dmax=9.0, dflt=3.0, tol=.35, uphill="osm", rise0=rise0, top_down=True, defer=True, sink=7.0)
from inca import _inside
SG = FG[0]
def node_of(x, z): return int(round((x - SG.x0) / SG.c)), int(round((z - SG.z0) / SG.c))
rim = lambda i, j: i <= 0 or j <= 0 or i >= SG.nx - 1 or j >= SG.nz - 1
# the ground before a stack's lowest wall: down the slope from its foot at ~35 deg, blending into the land within 25 m
# (the stack hangs from its top; the forest below takes the difference) -- and never a sheer drop of more than ~3 m
foot = {}
for st in T.steps:
    if st["in_front"] is not None: continue
    for p, n in zip(st["front"], st["N"]):
        for j in range(SG.nz):
            for i in range(SG.nx):
                x, z = SG.x0 + i * SG.c, SG.z0 + j * SG.c
                d = -((x - p[0]) * n[0] + (z - p[1]) * n[1]); lat = abs((x - p[0]) * n[1] - (z - p[1]) * n[0])
                if not (0 < d < 25 and lat < 6): continue
                w = 1 - smooth(d / 25)
                foot.setdefault((i, j), []).append((w, st["top"] - 1.2 - .65 * d, st["top"] - 3.0 - .25 * d, id(st)))
for (i, j), L in foot.items():
    if rim(i, j): continue
    h = SG.H[j][i]
    w = max(q[0] for q in L)
    h = min(h, h + w * (min(q[1] for q in L) - h)) if min(q[1] for q in L) < h else h
    SG.H[j][i] = max(h, max(q[2] for q in L))
# ... and the ground under every terrace let down below it: every node of a cell a terrace covers
low = {}
for st in T.steps:
    x0, z0, x1, z1 = st["box"]
    xs = [x0 + k * 2.0 for k in range(int((x1 - x0) / 2.0) + 2)]; zs = [z0 + k * 2.0 for k in range(int((z1 - z0) / 2.0) + 2)]
    for x in xs:
        for z in zs:
            if not _inside((x, z), st["pts"]): continue
            i, j = int((x - SG.x0) // SG.c), int((z - SG.z0) // SG.c)
            for a in (0, 1):
                for b in (0, 1):
                    low[(i + a, j + b)] = min(low.get((i + a, j + b), 1e9), st["top"] - .5)
for (i, j), h in low.items():
    if 0 <= j < SG.nz and 0 <= i < SG.nx and not rim(i, j): SG.H[j][i] = min(SG.H[j][i], h)
# (and before a lowest wall no drop of more than ~3 m, even where a lower stack's terrace has let a node down)
for (i, j), L in foot.items():
    if not rim(i, j) and (i, j) not in low: SG.H[j][i] = max(SG.H[j][i], max(q[2] for q in L))
# (where that still leaves a wall standing over 4 m above the ground -- a stack's corner over a lower stack -- the ground
#  there brought up all the same: the lower terrace rises with it)
tall = {id(st) for st in T.steps if st["in_front"] is None
        and st["top"] - sum(gy(p[0] - n[0] * .5, p[1] - n[1] * .5) for p, n in zip(st["front"], st["N"])) / len(st["front"]) > 4}
for (i, j), L in foot.items():
    hi = [q[2] for q in L if q[3] in tall]
    if hi and not rim(i, j): SG.H[j][i] = max(SG.H[j][i], max(hi))
T.finish(gy)
level = T.level
if os.environ.get("MP_PROBE"):         # (heights in the asset's frame at OSM points "x,z;x,z": for setting up views)
    for q in os.environ["MP_PROBE"].split(";"):
        x, z = map(float, q.split(",")); print(f"osm {x:g},{z:g} -> asset {x - OX:g}, {level(x, z) - Y0:.1f}, {z - OZ:g}  (ground {gy(x, z) - Y0:.1f})")
    sys.exit()
# (the moat: its sides are the terraces' ends; its floor the ground sunk under them)

# ============================================================ THE SACRED PLACES' LEVELS
def pad(name, pts, margin=.6):
    """the floor a footprint stands on: the highest level under it; where the levels under it differ (a house over a
    terrace's edge, over the slope), a platform raised to it, its sides retaining walls. Returns the floor's level."""
    xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
    cx, cz = sum(xs) / len(xs), sum(zs) / len(zs)
    probe = list(pts) + [(cx, cz)] + [((p[0] + cx) / 2, (p[1] + cz) / 2) for p in pts]
    probe += [(x, z) for x in [min(xs) + .8 * k for k in range(int((max(xs) - min(xs)) / .8) + 1)]
              for z in [min(zs) + .8 * k for k in range(int((max(zs) - min(zs)) / .8) + 1)] if inside_pt((x, z), pts)]   # (and across it, every 0.8 m)
    lv = [level(*p) for p in probe]
    hi, lo = max(lv), min(lv)
    mid = level(cx, cz)
    base = hi                       # (the highest under it: no terrace's edge coming up through the floor as a step)
    if base - lo > .08:
        pl = grow(pts, margin)
        lo2 = min(gy(*p) for p in pl) - .3
        add(name + " platform", {"type": "prism", "plan": plan(pl), "height": r4(base - lo2), "flatRoof": True, "walked": True,
                                 "at": [[0, r4(lo2 - Y0), 0, 0]]})
        PLAT.append(name + " platform")
    return base
def grow(pts, d):
    from shapes import inset_points
    return [tuple(p) for p in inset_points(outside_right(pts), -d)]
def outside_right(pts): return list(reversed(pts)) if area2(pts) > 0 else list(pts)
def plan(pts): return {"points": [[r4(x - OX), r4(z - OZ)] for x, z in outside_right([tuple(p) for p in pts])]}
PLAT, STONE, WALLS, FINEW, DARK, ROCK, GRASS = [], [], [], [], [], [], []
POLY = ["main temple", "main temple niches", "main temple altar", "three windows wall", "three windows end", "three windows end 2", "three windows pillar"]

# ============================================================ BUILDINGS: which are what
SUN, TOMB = node("Templo del Sol"), node("Tumba Real")
ROYAL, SACRED = node("Residencia Real / Casa del Inca"), node("Plaza Sagrada")
PRIEST, ORNAM = node("Casa del sacerdote"), node("Casa de los Ornamentos")
CONDOR, GATE = node("Templo del Condor"), node("Puerta de la Ciudad")
FUNER, THREE = node("Roca Funeraria"), next(f.centre for f in OSM.features if f.name == "Grupo de las Tres Portadas")
SPECIAL = {844865406: "main temple", 844865407: "three windows", 1436032059: "torreon", 1436032058: "condor", 1591393591: "guardhouse"}
RESTORED = {1591393591, 480263540, 844988214, 844988216, 844863626, 844865417, 844865418}
MODERN = {36115454, 789627077, 789627078, 480263539, 103254341, 787556291, 136131090, 840960221}
near = lambda c, p, r: math.dist(c, p) < r
def fit(pts):
    """the rectangle a footprint is: centre, long side L, short side W, the unit along L"""
    edges = [(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts))]
    a, b = max(edges, key=lambda e: math.dist(*e))
    L0 = math.dist(a, b); e = ((b[0] - a[0]) / L0, (b[1] - a[1]) / L0); n = (-e[1], e[0])
    us = [p[0] * e[0] + p[1] * e[1] for p in pts]; vs = [p[0] * n[0] + p[1] * n[1] for p in pts]
    um, vm = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    return (um * e[0] + vm * n[0], um * e[1] + vm * n[1]), max(us) - min(us), max(vs) - min(vs), e

H = Houses(add)
NH = 0
BLD = [f for f in OSM.find(building=None) if f.closed and f.id not in MODERN and inbox(f.centre) and f.id not in SPECIAL]
FOOT = {f.id: f.outer for f in OSM.find(building=None) if f.closed}
DOORSTEPS, DOORPADS = {}, []
GROWN = {f.id: grow([tuple(p) for p in f.outer], .65) for f in OSM.find(building=None) if f.closed and inbox(f.centre)}
WSEG = [(a, b) for f in list(OSM.find(barrier="wall")) for a, b in zip(f.outer, f.outer[1:])]
for f in BLD:
    pts = [tuple(p) for p in f.outer]
    c, L, W, e = fit(pts)
    if L < 2.5 or W < 2.0: continue
    L, W = L - .15, W - .15
    n = (-e[1], e[0])
    # the door: in the long side whose outside is nearest the floor's level (else the lower), not against a neighbour;
    # where the ground outside is lower still, a short flight up to the sill
    fine = near(c, ROYAL, 22) or near(c, SUN, 16) or near(c, SACRED, 22) or near(c, PRIEST, 6) or near(c, ORNAM, 6)
    np0 = len(PLAT)
    base = pad(f"house {f.id}", pts)
    door_at = 0.0 if L < 6 else R.choice((-1.0, 0.0, 1.0))
    own = grow(pts, .62) if len(PLAT) > np0 else grow(pts, .02)     # (the platform's edge, else the wall's face)
    def edge_of(s):
        d = W / 2
        while d < W / 2 + 4 and inside_pt((c[0] + n[0] * s * d + e[0] * door_at, c[1] + n[1] * s * d + e[1] * door_at), own): d += .05
        return d
    yard = W > 7.5 and f.id not in RESTORED                # (a walled yard, a kancha's court: no roof, no gables)
    def outside(s, d=.4):
        edge = edge_of(s)
        return (c[0] + n[0] * s * (edge + d) + e[0] * door_at, c[1] + n[1] * s * (edge + d) + e[1] * door_at)
    def openness(s):
        p = outside(s, 2.0)
        blocked = any(inside_pt(p, FOOT[g]) for g in FOOT if g != f.id and math.dist(p, FOOT[g][0]) < 25)
        dv = level(*outside(s)) - base
        return (-9 if blocked else 0) - (abs(dv) if dv > -.45 else .3 + abs(dv) * .5) - (2.0 if dv > .45 else 0.0)
    s = 1 if openness(1) >= openness(-1) else -1
    dv = base - level(*outside(s))
    if .4 < dv < 3.4:
        k = max(2, math.ceil(dv / .21))
        for _ in range(2):          # (the foot's own level, then the steps again from it)
            foot = outside(s, k * .26 + .05)
            sd = (n[1] * s, -n[0] * s)
            yf = max(level(foot[0] + sd[0] * o + n[0] * s * d_, foot[1] + sd[1] * o + n[1] * s * d_) for o in (-.45, 0, .45) for d_ in (-.25, 0, .3, .6, .95))
            k = max(2, math.ceil((base - yf) / .21))
        rq = round((base - yf) / k, 2)
        up = (-n[0] * s, -n[1] * s)
        side = (-up[1], up[0])
        pts_ = [(foot[0] + up[0] * (t * k * .26) + side[0] * o, foot[1] + up[1] * (t * k * .26) + side[1] * o, t) for t in (0, .1, .3, .5, .7, .9) for o in (-.4, 0, .4)]
        why = [all(level(x_, z_) <= yf + max(t, .02) * k * rq + .03 for x_, z_, t in pts_),
               yf - min(level(foot[0] + side[0] * o - up[0] * d_, foot[1] + side[1] * o - up[1] * d_) for o in (-.55, 0, .55) for d_ in (.05, .5, 1.0)) < 1.6,
               not any(inside_pt((x_, z_), GROWN[g]) for x_, z_, t in pts_ + [(foot[0] + side[0] * o - up[0] * d_, foot[1] + side[1] * o - up[1] * d_, 0) for o in (-.5, .5) for d_ in (.5, 1.1)]
                       for g in GROWN if g != f.id and math.dist((x_, z_), GROWN[g][0]) < 30)
               and not any(inside_pt((x_, z_), own) for x_, z_, t in pts_ if t < .95),
               not any(segd((x_, z_), a_, b_) < .9 for x_, z_, t in pts_ for a_, b_ in WSEG if math.dist((x_, z_), a_) < 40)]
        clear = all(why)
        if .12 <= rq <= .25 and k <= 16 and clear:
            x, z, yaw = flight_foot(foot, up, .9)
            X, Z = P(x, z)
            DOORSTEPS.setdefault((k, rq), []).append([X, r4(yf - Y0), Z, r4(yaw)])
            lo_ = min(level(foot[0] + side[0] * o - up[0] * d_, foot[1] + side[1] * o - up[1] * d_) for o in (-.55, 0, .55) for d_ in (.05, .5, 1.0))
            if yf - lo_ > .02:       # (a block under the foot where the ground falls away from it)
                fx, fz = P(foot[0] - up[0] * .55, foot[1] - up[1] * .55)
                DOORPADS.append([fx, r4(lo_ - .3 - Y0), fz, r4(yaw_of(*up)), r4(yf - lo_ + .3)])
    H.place(P(*c), L, W, (n[0] * s, n[1] * s), r4(base - Y0), H=2.6 + R.choice((0, .25, .5)), restored=f.id in RESTORED, niches=fine,
            gable=not yard, fine=fine, door_at=door_at)
    NH += 1
# the GUARDHOUSE (Casa del Guardian): a masma, its long side open to the terraces and the view, restored under its thatch
gh = [tuple(p) for p in byid[1591393591].outer]; c, L, W, e = fit(gh); n = (-e[1], e[0])
pm = ((PLAZA_A[0] + PLAZA_B[0]) / 2, (PLAZA_A[1] + PLAZA_B[1]) / 2)     # (its open side to the city and Huayna Picchu: the classic view)
s = 1 if n[0] * (pm[0] - c[0]) + n[1] * (pm[1] - c[1]) > 0 else -1
ghb = pad("guardhouse", gh)
H.place(P(*c), L, W, (n[0] * s, n[1] * s), r4(ghb - Y0), H=2.75, restored=True, open_front=True)
GUARD = (c, ghb); NH += 1

# ============================================================ THE SACRED PLAZA
MT = [tuple(p) for p in byid[844865406].outer]
mtb = pad("main temple", MT, margin=.3)
add("main temple", {"type": "prism", "plan": plan(MT), "height": 4.6, "flatRoof": True, "at": [[0, r4(mtb - Y0), 0, 0]],
                    "_about": "the MAIN TEMPLE on the Sacred Plaza: three walls of huge polygonal blocks round its altar, open to the plaza (OSM 844865406)"})
alt = P(-41.6, 52.9)
add("main temple altar", {"type": "box", "width": 4.2, "length": 1.0, "height": 1.1, "at": [[alt[0], r4(mtb - Y0), alt[1], r4(yaw_of(9.3, -5.5))]],
                          "_about": "its altar: one granite block 4 m long"})
FINEW += ["main temple", "main temple altar", "main temple niches"]
TA, TB, TC, TD = [tuple(p) for p in byid[844865407].outer]
ttb = pad("three windows", [TA, TB, TC, TD], margin=.4)
def wall_between(name, a, b, t, h, y0, openings=(), about=None, part="wall"):
    L = math.dist(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); yaw = yaw_of(b[0] - a[0], b[1] - a[1])
    X, Z = P(*m)
    add(name, {"type": "wall", "width": r4(L), "height": r4(h), "thickness": t, "glass": False, "openings": [{**o, "at": r4(L / 2 + o["at"])} for o in openings],
               "at": [wall_at(X, y0 - Y0, Z, yaw, t)], **({"_about": about} if about else {})})
    return name
# the Main Temple's niches: a row of trapezoid niches along its back wall -- the inner face lined with a wall .4 m thick,
# the niches cut through it, the temple's own stone their backs
na, nb = (-38.9, 53.0), (-43.4, 55.6)
ux, uz = 2.3 / math.hypot(2.3, 3.8), 3.8 / math.hypot(2.3, 3.8)             # (into the temple, off its back)
LN = math.dist(na, nb) - .1
wall_between("main temple niches", (na[0] + ux * .2, na[1] + uz * .2), (nb[0] + ux * .2, nb[1] + uz * .2), .4, 4.6, mtb,
             openings=niche_row(LN, every=.78, w=.5, top=.38, h=.8, sill=1.15, margin=.35),
             about="the Main Temple's back wall: its row of trapezoid niches")
wall_between("main temple niche backs", (na[0] + ux * .03, na[1] + uz * .03), (nb[0] + ux * .03, nb[1] + uz * .03), .04, 4.6, mtb,
             about="the niches' backs: the same granite, a shade darker in their recess (seen only through them)")
# (its window wall is the one over the Main Plaza -- the east, TA-TB; the plaza side TC-TD open but for the pillar)
wall_between("three windows wall", TA, TB, 1.0, 4.4, ttb, [trap(1.15, .9, 1.45, 1.05, d) for d in (-3.1, 0, 3.1)],
             about="the TEMPLE OF THE THREE WINDOWS: its wall of fitted polygonal blocks, the three great trapezoid windows to the east, over the Main Plaza")
wall_between("three windows end", TB, TC, 1.0, 4.4, ttb)
wall_between("three windows end 2", TD, TA, 1.0, 4.4, ttb)
pil = P((TC[0] + TD[0]) / 2, (TC[1] + TD[1]) / 2)
add("three windows pillar", {"type": "box", "width": .7, "length": .7, "height": 4.4, "at": [[pil[0], r4(ttb - Y0), pil[1], 0]], "_about": "the stone pillar in its open side"})
FINEW += ["three windows wall", "three windows end", "three windows end 2", "three windows pillar"]

# ============================================================ THE INTIHUATANA
ib = max([level(*INTI)] + [level(INTI[0] + 2.2 * math.cos(k * math.pi / 4), INTI[1] + 2.2 * math.sin(k * math.pi / 4)) for k in range(8)])
IXZ = P(*INTI)
add("intihuatana", {**rough_stone(2.6, 1.9, 0.9, seed=3, sink=.2, rough=.04, sides=12), "at": [[IXZ[0], r4(ib - Y0), IXZ[1], .4]],
                    "_about": "the INTIHUATANA: the granite carved in place into a block with its stepped faces ..."})
add("intihuatana post", {"type": "box", "width": .42, "length": .36, "height": .62, "at": [[IXZ[0], r4(ib - Y0 + .86), IXZ[1], .4]],
                         "_about": "... and the short post on it, the 'hitching post of the sun'"})
FINEW += ["intihuatana", "intihuatana post"]

# ============================================================ THE TEMPLE OF THE SUN (the Torreon)
tsb = level(*SUN)
tsx, tsz = P(*SUN)
add("sun rock", {**rough_stone(9.5, 8.0, 2.6, seed=11, sink=.6, rough=.07, n=2.4, taper=.92, sides=16), "at": [[tsx, r4(tsb - Y0), tsz, .3]],
                 "_about": "the granite outcrop the Torreon is built on, the Royal Tomb's cave in it"})
ROCK.append("sun rock")
# the curved wall: a D -- its round side to the east (the sunrise), its straight side to the west
ARC = [(4.4 * math.cos(a), 4.4 * math.sin(a)) for a in [math.radians(-105 + 210 * i / 14) for i in range(15)]]
TPL = outside_right(ARC)
def tface(az):
    """the face of the curved wall looking most nearly to the azimuth `az` (degrees from north), the wall turned .2"""
    want = (math.sin(math.radians(az)), -math.cos(math.radians(az)))
    def look(i):
        p, q = TPL[i], TPL[(i + 1) % len(TPL)]; mx, mz = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; L = math.hypot(mx, mz)
        wx, wz = mx * math.cos(.2) + mz * math.sin(.2), -mx * math.sin(.2) + mz * math.cos(.2)
        return (wx * want[0] + wz * want[1]) / L
    return max(range(len(TPL)), key=look)
# its openings cut through the wall: the two trapezoid windows -- the east one to the June solstice sunrise (azimuth ~65),
# the other to the December solstice's (~115) -- and the SERPENT WINDOW, the doorway-like opening on the north side
TFACES = {str(tface(65)): [trap(.6, .45, .8, 1.25)], str(tface(115)): [trap(.6, .45, .8, 1.25)], str(tface(0)): [trap(.8, .55, 1.7, .25)]}
add("torreon", {"type": "enclosure", "plan": {"points": [[r4(x), r4(z)] for x, z in TPL]}, "thickness": .85, "height": 4.4, "glass": False, "openings": [],
                "faces": TFACES, "at": [[tsx, r4(tsb - Y0 + 2.4), tsz, .2]],
                "_about": "the TEMPLE OF THE SUN: the curved wall of the finest ashlar on its rock, closed to the west by a straight "
                          "wall (a D); its two trapezoid windows to the solstice sunrises, the Serpent Window to the north"})
FINEW.append("torreon")
tx, tz = P(*TOMB)
add("royal tomb", {"type": "box", "width": 1.8, "length": .5, "height": 1.4, "at": [[tx, r4(tsb - Y0 + .05), tz, r4(-Q + .3)]],
                   "_about": "the mouth of the ROYAL TOMB, the cave under the Torreon, its stepped altar carved in the rock"})
DARK.append("royal tomb")
add("royal tomb altar", {"type": "box", "width": 1.6, "length": .5, "height": .45, "at": [[r4(tx + .6), r4(tsb - Y0), r4(tz - .3), r4(-Q + .3)]]})
FINEW.append("royal tomb altar")

# ============================================================ THE TEMPLE OF THE CONDOR
CO = [tuple(p) for p in byid[1436032058].outer]
cb = pad("condor", CO, margin=.3)
add("condor walls", {"type": "enclosure", "plan": plan(CO), "thickness": .8, "height": 3.6, "glass": False, "openings": [], "faces": {"0": [trap(1.1, .85, 2.0)]},
                     "at": [[0, r4(cb - Y0), 0, 0]], "_about": "the TEMPLE OF THE CONDOR: walls built up round two outcrops, the condor's spread wings"})
FINEW.append("condor walls")
cc = (sum(p[0] for p in CO) / len(CO), sum(p[1] for p in CO) / len(CO))
for i, (dx, dz, a) in enumerate(((-3.0, -1.0, .9), (3.0, -1.5, -.6))):
    X, Z = P(cc[0] + dx, cc[1] + dz)
    add(f"condor wing {i + 1}", {**rough_stone(6.0, 2.8, 4.2, seed=20 + i, sink=.3, rough=.08, n=2.3, taper=.55, flat_top=False, sides=12),
                                 "at": [[X, r4(cb - Y0), Z, a]], **({"_about": "the two rocks rising behind it, the wings"} if i == 0 else {})})
    ROCK.append(f"condor wing {i + 1}")
X, Z = P(cc[0] - .5, cc[1] + 4.0)
add("condor head", {"type": "prism", "plan": {"points": [[0, -1.6], [1.1, .8], [0, 1.2], [-1.1, .8]]}, "height": .3, "flatRoof": True, "at": [[X, r4(cb - Y0), Z, .5]],
                    "_about": "the condor's head and white collar carved in a stone on the floor before them"})
FINEW.append("condor head")

# ============================================================ THE GROUP OF THE THREE DOORWAYS
# (its front to the plaza: three kanchas, each entered by a great trapezoid doorway from the plaza's side -- OSM wall 844988563)
TW = [tuple(p) for p in byid[844988563].outer]
FREE = []
def free_wall(name, pts, h=2.4, t=.7, doors=None, about=None):
    """a free-standing wall on its line, each run standing on the lower side's level and rising h over the higher"""
    out = []
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        L = math.dist(a, b)
        if L < .6: continue
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); nx_, nz_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
        l1, l2 = level(m[0] + nx_ * .9, m[1] + nz_ * .9), level(m[0] - nx_ * .9, m[1] - nz_ * .9)
        lo, hi = min(l1, l2), max(l1, l2)
        ops = [o for o in (doors or {}).get(k, []) if L > o["width"] + .6]
        out.append(wall_between(f"{name} {k + 1}", a, b, t, (hi - lo) + h, lo - .1, ops, about=about if k == 0 else None))
    return out
FREE += free_wall("three doorways wall", TW, h=2.6, doors={4: [trap(1.4, 1.1, 2.4, 0, d) for d in (-5.0, 1.0, 7.0)]},
                  about="the GROUP OF THE THREE DOORWAYS: the kanchas' front on the plaza, entered by their great trapezoid doorways")
for f in OSM.find(barrier="wall"):
    if f.id in (844988563,) or not all(inbox(p) for p in f.outer): continue
    FREE += free_wall(f"wall {f.id}", [tuple(p) for p in f.outer], h=2.2,
                      about="the compounds' free-standing walls (the Royal Residence's, the Sun's precinct's...)" if f.id == 844988219 else None)
WALLS += FREE

# ============================================================ THE CITY GATE, THE MOAT, THE FOUNTAINS
GA, GB = (-22.0, 178.6), (12.0, 186.0)
gb = max(level(*GA), level(*GB), level(*GATE)) - .05
gl = min(level(GA[0], GA[1] + 2), level(GB[0], GB[1] + 2), level(GATE[0], GATE[1] + 2))
g0 = math.dist(GA, (GATE[0], GATE[1])) - math.dist(GA, GB) / 2
wall_between("city gate", GA, GB, 1.3, 4.0 + gb - gl, gl - .1, [trap(1.9, 1.5, 2.9, gb - gl + .1, g0)],
             about="the CITY GATE: a trapezoid doorway under its granite lintel in the city wall, the way in from the Inca trail")
WALLS.append("city gate")
# the moat's lining: its two faces of fieldstone down to its floor, the great stairs beside it
for k, (a, b) in enumerate(zip(MOAT, MOAT[1:])):
    L = math.dist(a, b); nx_, nz_ = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    for s in (1, -1):
        aa = (a[0] + nx_ * s * 1.7, a[1] + nz_ * s * 1.7); bb = (b[0] + nx_ * s * 1.7, b[1] + nz_ * s * 1.7)
        m = ((aa[0] + bb[0]) / 2, (aa[1] + bb[1]) / 2)
        lo = min(gy(*aa), gy(*bb), gy(*m)) - .2; hi = level(m[0] + nx_ * s * 1.5, m[1] + nz_ * s * 1.5)
        wall_between(f"moat side {k + 1}{'ab'[s < 0]}", aa, bb, .6, max(.5, hi - lo), lo,
                     about="the DRY MOAT between the city and its fields: a trench lined with fieldstone" if k == 0 and s == 1 else None)
        WALLS.append(f"moat side {k + 1}{'ab'[s < 0]}")
# the FOUNTAINS: the chain down the stone channel from the Sun's precinct (OSM ditch 1562970422), each a basin under a spout
CH = [tuple(p) for p in byid[1562970422].outer]
from inca import resample
fp = resample(CH, 1.0)
fa, chan = [], []
for k in range(1, 9):
    p = fp[min(len(fp) - 2, k * (len(fp) - 2) // 9)]; q = fp[min(len(fp) - 1, k * (len(fp) - 2) // 9 + 1)]
    yaw = yaw_of(q[0] - p[0], q[1] - p[1])
    X, Z = P(*p)
    fa.append([X, r4(level(*p) - Y0), Z, r4(yaw)])
add("fountain backs", {"type": "box", "width": .45, "length": 1.5, "height": 1.25, "at": [[a[0] - .45 * math.cos(a[3]), a[1], a[2] + .45 * math.sin(a[3]), a[3]] for a in fa],
                       "_about": "the FOUNTAINS: sixteen down the channel from the Sun's precinct (eight drawn), each a basin under a stone lip"})
add("fountain basins", {"type": "enclosure", "plan": {"rect": [1.0, 1.3]}, "thickness": .14, "height": .28, "glass": False, "openings": [],
                        "at": [[a[0] + .3 * math.cos(a[3]), a[1], a[2] - .3 * math.sin(a[3]), a[3]] for a in fa]})
add("fountain spouts", {"type": "box", "width": .35, "length": .16, "height": .07, "cantilever": .3,
                        "at": [[a[0] - .1 * math.cos(a[3]), r4(a[1] + 1.0), a[2] + .1 * math.sin(a[3]), a[3]] for a in fa]})
FINEW += ["fountain backs", "fountain basins", "fountain spouts"]
# the Funerary Rock by the Guardhouse: the carved slab of the dead
FX_, FZ_ = P(*FUNER)
add("funerary rock", {**rough_stone(4.2, 2.2, .9, seed=31, sink=.2, rough=.05, n=2.6, taper=.85, sides=12), "at": [[FX_, r4(level(*FUNER) - Y0), FZ_, .7]],
                      "_about": "the FUNERARY ROCK by the Guardhouse, its top carved into steps and a ring"})
ROCK.append("funerary rock")
SRK = node("Roca Sagrada")
X, Z = P(*SRK)
add("sacred rock", {**rough_stone(7.5, 1.3, 3.2, seed=5, sink=.4, rough=.05, flat_top=False, taper=.6), "at": [[X, r4(level(*SRK) - Y0), Z, .5]],
                    "_about": "the SACRED ROCK at the north end, its outline the mountains' behind it"})
ROCK.append("sacred rock")

# ============================================================ THE TERRACES AND THEIR STAIRS (parts)
TER = []
for k, s in enumerate(T.steps):
    lo = min(gy(*p) for p in s["pts"]) - .6
    add(f"terrace {k + 1}", {"type": "prism", "plan": plan(s["pts"]), "height": r4(s["top"] - lo), "flatRoof": True, "walked": True,
                             "at": [[0, r4(lo - Y0), 0, 0]], **({"_about": "the TERRACES, each on its surveyed retaining wall: the level step from it back to the next wall uphill"} if k == 0 else {})})
    TER.append(f"terrace {k + 1}")
# where a terrace still stands more than ~4 m over what is in front of it (a stack's corner over a lower one), one to
# three lower steps built out in front of it, 2 m deep and ~2.2 m apart: a flight of terraces, not one sheer wall
from inca import _simple
APRON = []
APRON_ABOUT = "lower steps built out in front of a terrace that stood too high over the ground or the stack below it"
STP = [(st.get("stair") or {}) for st in T.steps]
SFEET = [sp["foot"] for sp in STP if sp.get("foot")]
for st in T.steps:
    F, N, top = st["front"], st["N"], st["top"]
    lf = [level(p[0] - n[0] * .5, p[1] - n[1] * .5, but=st) for p, n in zip(F, N)]
    for j in (1, 2, 3):
        dep = 2.0 * j
        flag = [top - 2.2 * j > lf[i] + .8 and level(F[i][0] - N[i][0] * (dep + .3), F[i][1] - N[i][1] * (dep + .3)) < top - 2.2 * j - .3
                and not any(math.dist(F[i], q) < 3.5 for q in SFEET) for i in range(len(F))]
        i = 0
        while i < len(F):
            if not flag[i]: i += 1; continue
            k = i
            while k + 1 < len(F) and flag[k + 1]: k += 1
            if k - i >= 2:
                inner = [(F[t][0] - N[t][0] * .01, F[t][1] - N[t][1] * .01) for t in range(i, k + 1)]
                outer = [(F[t][0] - N[t][0] * dep, F[t][1] - N[t][1] * dep) for t in range(i, k + 1)]
                poly = inner + outer[::-1]
                if _simple(poly):
                    lo = min(gy(*q) for q in poly) - .6
                    nm = f"terrace apron {len(APRON) + 1}"
                    add(nm, {"type": "prism", "plan": plan(poly), "height": r4(top - 2.2 * j - lo), "flatRoof": True,
                             "at": [[0, r4(lo - Y0), 0, 0]], **({"_about": APRON_ABOUT} if not APRON else {})})
                    APRON.append(nm)
            i = k + 1
APRON_ABOUT = "lower steps built out in front of a terrace that stood too high over the ground or the stack below it"
TER += APRON
STAIRS = {}
for s in T.steps:
    st = s.get("stair")
    if not st: continue
    rq = round(st["rise"], 2); n = st["n"]
    x, z, yaw = flight_foot(st["foot"], st["dir"], .9)
    X, Z = P(x, z)
    STAIRS.setdefault((n, rq), []).append([X, r4(st["y1"] - n * rq - Y0), Z, r4(yaw)])
SNAMES = []
PADS = [s["stair"]["pad"] for s in T.steps if s.get("stair") and s["stair"].get("pad")]
for k, pd in enumerate(PADS):
    X, Z = P(*pd["c"])
    add(f"stair foot {k + 1}", {"type": "box", "width": pd["d"], "length": pd["w"], "height": r4(pd["y1"] - pd["y0"]), "walked": True,
                                "at": [[X, r4(pd["y0"] - Y0), Z, r4(yaw_of(*pd["dir"]))]], **({"_about": "a block under a stair's foot where the ground falls away"} if k == 0 else {})})
    PLAT.append(f"stair foot {k + 1}")
for (n, rq), places in sorted(STAIRS.items()):
    nm = f"terrace stair {n}x{int(round(rq * 100))}"
    add(nm, {"type": "flight", "width": .9, "run": .26, "rise": rq, "base": 0, "top": r4(n * rq), "landing": 0, "steep": True, "railing": False, "at": places,
             **({"_about": "the terraces' stairs: steep flights of granite cut into each terrace's front"} if not SNAMES else {})})
    SNAMES.append(nm)
for k, (fx, fy, fz, fyaw, fh) in enumerate(DOORPADS):
    add(f"door foot {k + 1}", {"type": "box", "width": 1.1, "length": 1.2, "height": fh, "walked": True, "at": [[fx, fy, fz, fyaw]]})
    PLAT.append(f"door foot {k + 1}")
for (k, rq), places in sorted(DOORSTEPS.items()):
    nm = f"door steps {k}x{int(round(rq * 100))}"
    add(nm, {"type": "flight", "width": .9, "run": .26, "rise": rq, "base": 0, "top": r4(k * rq), "landing": 0, "steep": True, "railing": False, "at": places,
             **({"_about": "the few steps up from the terrace to a house's door where its floor stands higher"} if nm == min(f"door steps {a}x{int(round(b * 100))}" for a, b in DOORSTEPS) else {})})
    SNAMES.append(nm)

# ============================================================ THE GROUND (parts)
ROCKY = 1.35
def cells(g):
    out = {}
    for j in range(g.nz - 1):
        for i in range(g.nx - 1):
            x, z = g.x0 + (i + .5) * g.c, g.z0 + (j + .5) * g.c
            if g is OUT and any(f.has(x, z) for f in FG): continue
            hs = [g.H[j][i], g.H[j][i + 1], g.H[j + 1][i], g.H[j + 1][i + 1]]
            if g is not OUT and inside_pt((x, z), LAWN_P) or (g is not OUT and any(inside_pt((x, z), p) for p in LAWNS)): out[(i, j)] = "lawn"
            elif (max(hs) - min(hs)) / g.c > ROCKY * (2.4 if math.dist((x, z), HP) < 260 else 1.0) * (1 + .3 * math.sin(x * .07 + z * .11)): out[(i, j)] = "rock"
            else: out[(i, j)] = "forest"
    # (the rock and the forest evened out -- each cell what most of its neighbours are, twice: no sawtooth of single
    #  cells along the slope's contours)
    for _ in range(2):
        nxt = dict(out)
        for (i, j), k in out.items():
            if k == "lawn": continue
            nb = [out.get((i + a, j + b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
            r, fo = nb.count("rock"), nb.count("forest")
            if k == "forest" and r >= 5: nxt[(i, j)] = "rock"
            elif k == "rock" and fo >= 5: nxt[(i, j)] = "forest"
        out = nxt
    # (a cell whose four corners all belong to cells of another kind would be drawn by that kind's part too -- two
    #  grounds in one place, flickering: it is taken into that kind)
    for _ in range(6):
        nodes = {}
        for (i, j), k in out.items():
            for a in (0, 1):
                for b in (0, 1): nodes.setdefault(k, set()).add((i + a, j + b))
        moved = 0
        for (i, j), k in list(out.items()):
            for k2, ns in nodes.items():
                if k2 != k and all((i + a, j + b) in ns for a in (0, 1) for b in (0, 1)):
                    out[(i, j)] = k2; moved += 1; break
        if not moved: break
    return out
CORNER = [(0, 0), (1, 0), (1, 1), (0, 1)]
def halves(cl):
    """the cells where two kinds of ground meet in a step -- a cell with three cells of another kind round one of its
    corners -- split along the diagonal: that kind's half by that corner, its own the other (no staircase of cells).
    {(i, j): (A the other kind, B its own, o the corner on A's side, m the opposite one)}"""
    def around(n): return [(n[0] - 1, n[1] - 1), (n[0], n[1] - 1), (n[0] - 1, n[1]), (n[0], n[1])]
    split = {}
    for (i, j), B in cl.items():
        for o in range(4):
            no = (i + CORNER[o][0], j + CORNER[o][1]); m = (o + 2) % 4; nm = (i + CORNER[m][0], j + CORNER[m][1])
            ot = [cl.get(c) for c in around(no) if c != (i, j)]
            if None in ot or len(set(ot)) != 1 or ot[0] == B: continue
            A = ot[0]
            if any(cl.get(c) == A for c in around(nm) if c != (i, j)): continue
            split[(i, j)] = (A, B, o, m); break
    # (each half's corners must be its kind's, the far corner not -- taken one at a time, kept only if every half
    #  taken so far still holds)
    def ok(sp):
        nodes = {}
        for c, k in cl.items():
            if c in sp: continue
            for a, b in CORNER: nodes.setdefault(k, set()).add((c[0] + a, c[1] + b))
        for (i, j), (A, B, o, m) in sp.items():
            nd = lambda q: (i + CORNER[q][0], j + CORNER[q][1])
            NA, NB = nodes.get(A, set()), nodes.get(B, set())
            d = [nd(q) for q in range(4) if q not in (o, m)]
            if nd(m) in NA or nd(o) in NB or nd(o) not in NA or nd(m) not in NB or not all(q in NA and q in NB for q in d): return False
        return True
    kept = {}
    for c, v in split.items():
        loc = {q: w for q, w in kept.items() if abs(q[0] - c[0]) <= 2 and abs(q[1] - c[1]) <= 2}
        sub = {q: k for q, k in cl.items() if abs(q[0] - c[0]) <= 4 and abs(q[1] - c[1]) <= 4}
        # (checked on the neighbourhood: the halves near it and the cells round them)
        def ok_local(sp):
            nodes = {}
            for q, k in sub.items():
                if q in sp: continue
                for a, b in CORNER: nodes.setdefault(k, set()).add((q[0] + a, q[1] + b))
            for (i, j), (A, B, o, m) in sp.items():
                nd = lambda r: (i + CORNER[r][0], j + CORNER[r][1])
                NA, NB = nodes.get(A, set()), nodes.get(B, set())
                d = [nd(r) for r in range(4) if r not in (o, m)]
                if nd(m) in NA or nd(o) in NB or nd(o) not in NA or nd(m) not in NB or not all(r in NA and r in NB for r in d): return False
            return True
        if ok_local({**loc, c: v}): kept[c] = v
    split = kept
    assert ok(split)
    return split
LAWN_P = [tuple(p) for p in byid[157376572].outer]
LAWNS = [[tuple(p) for p in byid[i].outer] for i in (942151331, 942151330, 942151351)]
GR = {"lawn": [], "forest": [], "rock": []}
for gi, g in enumerate([OUT] + FG if not CHECK else FG):
    cl = cells(g)
    split = halves(cl) if g is not OUT else {}
    full = {c: k for c, k in cl.items() if c not in split}
    for kind in GR:
        keep = {(i + a, j + b) for (i, j), k in full.items() if k == kind for a in (0, 1) for b in (0, 1)}
        tris = [[i, j, m] for (i, j), (A, B, o, m) in split.items() if A == kind] + [[i, j, o] for (i, j), (A, B, o, m) in split.items() if B == kind]
        if not keep: continue
        nm = f"ground {kind} {gi + 1}"
        add(nm, {"type": "terrain", "origin": list(P(g.x0, g.z0)), "cell": g.c, "scale": .1, "base": -.3 if not CHECK else r4(min(min(r) for r in g.H) - Y0 - 5),
                 "bottom": False, **({} if gi == 0 else {"skirt": 2.0}), **({"tris": sorted(tris)} if tris else {}), "walked": True,
                 "heights": [" ".join(str(round((g.H[j][i] - Y0) * 10)) if (i, j) in keep else "-" for i in range(g.nx)) for j in range(g.nz)],
                 **({"_about": f"the ground from the DEM ({CREDIT}): the saddle, the gorge, the mountains; {kind}"} if gi == 0 else {})})
        GR[kind].append(nm)

# Huayna Picchu's summit terraces (OSM 'ruins' 942151351 round the top), three rings under it
if not CHECK:
    for j, rr in enumerate((19.0, 13.0, 7.0)):
        y = HP_TOP - 232 * ((rr - 4.0) / 125) ** 1.45 + .3
        pts = [(HP[0] + rr * math.cos(a), HP[1] + rr * 1.15 * math.sin(a)) for a in [i * 2 * math.pi / 14 + .2 for i in range(14)]]
        lo = min(gy(*p) for p in pts) - 1
        add(f"huayna summit terrace {j + 1}", {"type": "prism", "plan": plan(pts), "height": r4(y - lo), "flatRoof": True, "walked": True, "at": [[0, r4(lo - Y0), 0, 0]],
                                               **({"_about": "the Inca terraces just under Huayna Picchu's summit"} if j == 0 else {})})
        TER.append(f"huayna summit terrace {j + 1}")

roles = H.emit()
D.first(GR["forest"] + GR["rock"] + GR["lawn"] + TER + PLAT)      # (the outer forest first: it alone goes down to the frame's floor)
ABOUT = (f"MACHU PICCHU (Peru), the Inca estate of c. 1450 as it stands today, on its surveyed plan ({ATTRIBUTION}; {CREDIT}; x east, z south, y 0 at "
         f"{Y0:.0f} m): the saddle between Huayna Picchu's sugarloaf and Machu Picchu mountain over the Urubamba's gorge; {len(T.steps)} terraces on their "
         f"retaining walls, {sum(len(v) for v in STAIRS.values())} with their stairs; {NH} houses on their footprints, gabled and trapezoid-doored, the "
         "Hanan sector's in fitted ashlar with niched walls, seven re-thatched; the Main Plaza's lawn between the sectors; the Sacred Plaza with the "
         "MAIN TEMPLE and the TEMPLE OF THE THREE WINDOWS; the INTIHUATANA on its terraced hill; the TEMPLE OF THE SUN's curved wall over the Royal Tomb; "
         "the Condor, the Three Doorways, the city gate, the dry moat, the fountains, the Guardhouse over it all. (code/tools/archgen/machu_picchu.py)")
D.write("assets/architecture/machu-picchu.json", name="Machu Picchu", about=ABOUT, params={"detail": 3}, era="1450-1572", region="Peru")

rules = [
    {"parts": roles["thatch"], "pattern": "roofs/thatch", "palette": "thatch", "_about": "the restored roofs: ichu grass thatch"},
    {"parts": GR["forest"], "pattern": "materials/grass", "palette": "cloud-forest", "scale": 9.0, "_about": "the cloud forest on the mountains"},
    {"parts": GR["rock"], "pattern": "stone/rock face", "palette": "andes-rock", "scale": 5.0, "_about": "the bare granite of the steepest faces"},
    {"parts": GR["lawn"], "pattern": "materials/grass", "palette": "lawn", "_about": "the lawns of the site"},
    {"parts": ROCK, "pattern": "stone/rock face", "palette": "inca-granite", "_about": "the living granite: the outcrops"},
    {"parts": DARK, "color": "#211f1c", "accent": "#171512", "pat": "plaster", "_about": "the windows' and the tomb's shadow"},
    {"parts": ["main temple niche backs"], "pattern": "stone/ashlar fine", "palette": "inca-fieldstone", "_about": "the niches' backs, a shade darker than the wall"},
    {"parts": POLY, "pattern": "stone/inca polygonal", "palette": "inca-ashlar", "scale": 1.0, "_about": "the Main Temple and the Three Windows: great polygonal blocks fitted to each other"},
    {"parts": [p for p in FINEW if p not in POLY] + roles["fine"], "pattern": "stone/ashlar fine", "palette": "inca-ashlar", "_about": "the temples and the royal houses: the finest fitted ashlar -- the same grey granite as the fieldstone, a little lighter and smoother"},
    {"parts": roles["lining"], "pattern": "stone/ashlar fine", "palette": "inca-ashlar", "_about": "the niched linings"},
    {"parts": TER + PLAT, "surface": "floor", "pattern": "materials/grass", "palette": "lawn", "_about": "the terraces' lawns"},
    {"parts": TER + PLAT + SNAMES, "pattern": "stone/rubble", "palette": "inca-fieldstone", "_about": "the terraces' retaining walls and stairs: grey fieldstone, dark joints"},
    {"parts": WALLS + roles["walls"] + roles["gables"] + roles["pegs"], "pattern": "stone/rubble", "palette": "inca-fieldstone",
     "_about": "the houses: grey granite fieldstone laid in clay, dark joints"}]
fin = {"name": "Machu Picchu", "building": "architecture/machu-picchu",
       "_about": "Machu Picchu (written by code/tools/archgen/machu_picchu.py): grey-white granite -- fitted ashlar in the temples, fieldstone in the houses and terraces -- the lawns, the ichu thatch, the cloud forest and the bare rock of the mountains.",
       "stone": {"color": "#a9a7a0", "accent": "#8d8b84", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/machu-picchu.json", fin)
index_add(("Architecture", "architecture/machu-picchu"), ("Finishes", "finishes/machu-picchu"))
print("machu-picchu: parts", len(D.parts), "houses", NH, "terraces", len(T.steps), "stairs", sum(len(v) for v in STAIRS.values()), "Y0", Y0, "check" if CHECK else "")
