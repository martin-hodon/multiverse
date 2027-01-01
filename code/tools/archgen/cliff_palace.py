# CLIFF PALACE, Mesa Verde, Colorado -- built by the Ancestral Puebloans c. 1190-1260 under the overhang of a sandstone
# alcove in the east wall of Cliff Canyon, left by about 1280: the largest cliff dwelling in North America.
# SOURCED (Wikipedia, Cliff Palace; the National Park Service's figures): about 150 rooms and 23 KIVAS (21 true kivas, two
# kiva-like rooms), each kiva round, sunk, with six pilasters for its cribbed roof, a hearth, a ventilator and a
# deflector; the alcove about 88 m long and 27 m deep; rooms of shaped sandstone blocks in a mortar of soil, water and
# ash, chinked with spalls, plastered yellow, white and red; rooms about 1.8 x 2.4 m, ~1.8 m high inside; nine storage
# rooms on the alcove's upper level reached by ladders; the tallest tower four storeys, nearly to the alcove's ceiling;
# the two southernmost kivas joined by a tunnel; the visitor's way today stone steps and ladders, a 30 m climb.
# WELL KNOWN, NOT RE-CHECKED: the SQUARE TOWER (four storeys, its third storey painted inside, red below and white above)
# toward the south, the ROUND TOWER (two storeys) in the middle; the kivas mostly in a row along the front, roofless
# now, their roofs once the plaza; the room blocks stepping up to the back; T-shaped doorways, small square windows,
# the vigas' ends standing out of the walls; the retaining walls along the alcove's front over the talus; the alcove's
# ceiling black with smoke, the canyon's walls streaked with desert varnish; pinyon and juniper on the mesa.
# ESTIMATED: the alcove's section (a squared half dome under a face leaning out to the brow), the plan in round numbers
# (rooms in 2.9 m bays, bands of three, two and one storeys stepping down to the plaza, three courts), the kivas' places,
# the towers' places, the mesa's height over the alcove (32 m), the canyon's profile below (talus, a cliff band, talus,
# the canyon floor ~55 m down), the cleft with the ladders up to the rim.
# NOT BUILT: the rooms' insides (solid masses), the kiva roofs, the tunnel, the hand-and-toe-hold trails, the far side of
# the canyon. OSM (fetched 2026-12-22) maps no outlines here: nothing taken from it.
# Frame: the alcove opening toward +z (west, over the canyon), its back into the cliff (-z), +x along the canyon (south),
# y 0 the plaza at the alcove's front.
#     python3 code/tools/archgen/cliff_palace.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, rough_stone

NAME = "cliff-palace"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
R = random.Random(7)
PI2 = math.pi / 2

AL, AD, AH = 45.0, 26.0, 18.0                    # the alcove's half length, depth, height at its brow
MESA = 32.0                                      # the mesa top over the plaza
XW, ZB = 96.0, -70.0                             # the cliff's half length modelled, its back
PLINTH = -3.5                                    # the rock under the plaza's fill: the retaining walls' foot
def depth(x):
    """how far into the cliff the alcove reaches at x (on its floor)"""
    return AD * math.sqrt(max(0.0, 1 - (x / AL) ** 2))
LIP = 8.0                                        # how far the brow stands out past the plaza's front
def lean(x):
    """the share of the face's lean at x: the brow over the alcove, fading to a sheer wall either side"""
    t = (abs(x) - AL - 4) / 12.0
    return 1.0 if t <= 0 else max(0.0, 1 - t * t * (3 - 2 * t)) if t < 1 else 0.0
def front(y, x=0.0):
    """the cliff's face at height y: leaning out as it rises, to the brow LIP out at the alcove's top"""
    return lean(x) * LIP * (min(y, AH) / AH) ** 1.6
# THE ALCOVE'S SECTION: a back wall HB high, then the roof sloping up and out to the brow -- low at the back, so the rooms
# at the back and the towers tuck up under the rock; the brow's height falling toward the alcove's ends (an arch in elevation)
HB, ROOFQ = 4.5, .8
CRACKS = [(5.0, 14.6), (-21.7, -13.2)]           # the cracks in the back wall where the granaries stand, x from .. to
LY, CRH, CRD = 2.6, 1.8, 1.3                      # the cracks' sill, height, depth into the rock
def brow(x):
    """the brow's height over x"""
    return HB + (AH - HB) * max(0.0, 1 - (x / AL) ** 2) ** .35
def back(x, y):
    """the alcove's back wall and roof at x and height y (the face where the alcove does not reach)"""
    f = front(y, x)
    hb = HB * max(0.0, 1 - (x / AL) ** 2) ** .2
    hf = brow(x)
    if y >= hf: return f
    if y <= hb: z = -depth(x)
    else: z = -depth(x) + (f + depth(x)) * ((y - hb) / (hf - hb)) ** (1 / ROOFQ)
    for a, b in CRACKS:                           # (the cracks)
        if a < x < b and LY <= y <= LY + CRH: z -= CRD * min(1.0, (x - a) / .6, (b - x) / .6)
    return min(z, f)
def ceiling(x, z):
    """the height of the alcove's roof over (x, z)"""
    lo, hi = 0.0, AH
    if back(x, 0) >= z: return 0.0
    for _ in range(30):
        m = (lo + hi) / 2
        if back(x, m) < z: lo = m
        else: hi = m
    return lo
# THE CLEFT the ladders climb to the rim, north of the alcove (the way out today is ladders up a crack)
CX0, CX1, CD = -70.5, -64.8, 4.0                 # its x, its depth into the face
SH = 1.2                                         # the rock shelves at its ends

# ---------------------------------------------------------------- THE CLIFF AND THE ALCOVE (rock in horizontal slabs)
# each slab of the cliff in two parts: the rock, and a LINING round the alcove's curve (its wall and the step of the
# roof over the slab below) -- the alcove's inside, smoke-black, apart from the cliff's buff outer face
NS = 26
def wig(x, k):
    return .7 * math.sin(x * .11 + k * .7) + .35 * math.sin(x * .37 + k * 1.3)
def face_line(y, k, xh):
    """the face's outline at height y, west to east, round the cleft, stopping at the alcove's mouth (|x| < xh)"""
    west, east = [], []
    xs = sorted(set([-XW + 6.0 * i for i in range(33)] + [CX0 - .01, CX1 + .01]))
    for x in xs:
        if x <= -xh - .5:
            if CX0 <= x <= CX1: continue
            west.append((x, front(y, x) + wig(x, k)))
        elif x >= xh + .5: east.append((x, front(y, x) + wig(x, k)))
    out = []
    for x, z in west:
        if abs(x - (CX1 + .01)) < 1e-6:            # (the cleft: in behind the face, and out)
            out += [(CX0, front(y, CX0)), (CX0, front(y, CX0) - CD), (CX1, front(y, CX1) - CD)]
            z = front(y, CX1)
        out.append((x, z))
    return out, east
def curve(y):
    """the alcove's outline at height y: [(x, z)] from its west mouth to its east, and its half width there"""
    r = max(0.0, (y - HB) / (AH - HB))
    xh = AL * math.sqrt(max(0.0, 1 - r ** (1 / .35))) if y > HB else AL
    xs = sorted(set([xh * (-1 + 2 * i / 24) for i in range(25)] + [v for a, b in CRACKS for v in (a, a + .6, b - .6, b) if -xh < v < xh]))
    return [(x, back(x, y)) for x in xs], xh
for k in range(NS):
    y0 = AH * k / NS; y1 = AH * (k + 1) / NS; ym = (y0 + y1) / 2
    cv, xh = curve(ym)
    below = AH * (k - .5) / NS
    W = [max(1.2, (z - back(x, below)) + 1.0) if k else 1.2 for x, z in cv]          # (the band: the wall + the roof's step)
    inner = [(x, z - .02) for x, z in cv]
    outer = [(x, z - w) for (x, z), w in zip(cv, W)]
    west, east = face_line(ym, k, xh)
    rock = west + [(-xh, front(ym, -xh))] + outer + [(xh, front(ym, xh))] + east + [(XW, ZB), (-XW, ZB)]
    lining = inner + outer[::-1]
    A(f"cliff {k + 1}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in rock[::-1]]}, "height": r4(y1 - y0), "at": [P_(0, y0, 0)]},
      about="the ALCOVE in the canyon's sandstone wall: 88 m long, 27 m deep, 18 m high at its brow, under a face that leans out to the overhang" if k == 0 else None)
    A(f"alcove lining {k + 1}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in lining[::-1]]}, "height": r4(y1 - y0), "at": [P_(0, y0, 0)]},
      about="the alcove's inside, its roof and back wall blackened by the smoke of the fires" if k == 0 else None)
# the OVERHANG: the rock over the alcove up to the mesa, its brow rounded in three slabs
for k, (y0, y1, out) in enumerate([(AH, AH + 1.2, 0.0), (AH + 1.2, AH + 3.0, -.8), (AH + 3.0, MESA, -2.2)]):
    west, east = face_line(AH, 40 + k, -1e9)
    pts = [(x, z + out * lean(x)) for x, z in west + east if abs(x) > 1e-9 or True]
    A(f"overhang {k + 1}", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in (pts + [(XW, ZB), (-XW, ZB)])[::-1]]}, "height": r4(y1 - y0), "at": [P_(0, y0, 0)]},
      about="the OVERHANG: the alcove's roof of rock, its brow standing out over the village, the cliff over it up to the mesa" if k == 0 else None)
# the mesa top behind the cleft (its rock in front of it the overhang's own top)
A("mesa top", {"type": "prism", "plan": {"points": [[-XW, ZB], [XW, ZB], [XW, -CD - 1.5], [-XW, -CD - 1.5]][::-1]}, "height": .4, "walked": True, "at": [P_(0, MESA, 0)]},
  about="the mesa top, pinyon and juniper")
# below: the rock under the plaza's fill, and the LEDGE either side of the alcove at the plaza's height (the trail)
LF = 2.5
A("lower cliff", {"type": "prism", "plan": {"points": [[-XW, ZB], [XW, ZB], [XW, LF], [AL, LF], [AL, .8], [-AL, .8], [-AL, LF], [-XW, LF]][::-1]},
                  "height": 56.0 + PLINTH, "at": [P_(0, -56.0, 0)]}, about="the cliff under the alcove, down to the talus")
A("ledge rock", {"type": "prism", "plan": {"rect": [XW - AL, LF - ZB]}, "height": -PLINTH, "walked": True,
                 "at": [P_(s * (AL + XW) / 2, PLINTH, (LF + ZB) / 2) for s in (-1, 1)]},
  about="the ledge along the canyon wall at the alcove's floor: the trail in from either side")
A("alcove plinth", {"type": "prism", "plan": {"points": [[r4(x), r4(min(-1.0, -depth(x) - 1.2))] for x in [AL - 2 * AL * i / 30 for i in range(31)]] + [[-AL, ZB], [AL, ZB]]},
                    "height": -PLINTH, "at": [P_(0, PLINTH, 0)]})
# the canyon below: talus under the retaining walls, a cliff band, talus again, the canyon floor
CELL = 4.0
def slope_y(z):
    """the canyon's side below the alcove"""
    if z < 18: return PLINTH - .85 * max(0.0, z - .8)
    if z < 22: return PLINTH - .85 * 17.2 - (z - 18) * 4.6
    if z < 54: return -37.5 - .5 * (z - 22)
    return -53.5 - .05 * (z - 54)
H = []
for j in range(21):
    z = j * CELL; row = []
    for i in range(int(2 * XW / CELL) + 1):
        x = -XW + i * CELL
        n = 1.2 * math.sin(x * .13 + 1.0) * math.cos(z * .2) + .7 * math.sin(x * .31 + z * .1)
        y = slope_y(z) + n * min(1, z / 8)
        if z > 70: y = -55.0 + .6 * math.sin(x * .05) - (1.4 if abs(z - 76) < 3 else 0)       # (the canyon floor, the wash in it)
        row.append(str(int(round(y * 10))))
    H.append(row)
BAND = (4, 6)                                     # (the rows of the cliff band: z 16 .. 24)
A("canyon", {"type": "terrain", "origin": [-XW, 0.0], "cell": CELL, "scale": .1, "base": -57.0, "bottom": False,
             "heights": [" ".join(r if not (BAND[0] < j < BAND[1]) else ["-"] * len(r)) for j, r in enumerate(H)]},
  about="Cliff Canyon falling away below: talus grown with pinyon, juniper and scrub oak, the canyon floor and its wash ~55 m down")
A("canyon cliff band", {"type": "terrain", "origin": [-XW, BAND[0] * CELL], "cell": CELL, "scale": .1, "base": -57.0, "bottom": False,
                        "heights": [" ".join(r) for r in H[BAND[0]:BAND[1] + 1]]}, about="a band of cliff in the canyon's side")

# ---------------------------------------------------------------- THE PLAZA, THE KIVAS SUNK IN IT
# (x, z, inner radius): fifteen along the front in two staggered rows, two in each of three courts between the room
# blocks, two more set in among the rooms toward the ends
KIVAS = [(-36.0, -3.5, 1.9), (-31.0, -3.4, 2.2), (-25.5, -8.6, 2.3), (-20.5, -3.4, 2.3), (-15.5, -8.2, 2.2),
         (-8.0, -3.6, 2.4), (-2.0, -8.0, 2.4), (4.0, -3.4, 2.5), (10.0, -8.4, 2.6), (16.0, -3.6, 2.3), (21.5, -8.4, 2.4),
         (27.0, -3.4, 2.2), (32.0, -8.2, 2.1), (36.5, -3.4, 2.0), (41.0, -6.4, 1.9)]
COURTS = [(-27.55, -21.75), (-4.35, 1.45), (18.85, 24.65)]      # the courts between the room blocks, x from .. to
for a_, b_ in COURTS: KIVAS.append(((a_ + b_) / 2, -13.8, 2.0))
KIVAS += [(-1.45, -20.0, 2.0), (21.75, -19.4, 1.8), (-24.65, -19.3, 1.7), (30.6, -12.8, 1.7), (-34.6, -11.4, 1.6)]
KDOF = lambda kr: r4(2.0 + (kr - 1.7) * .8)          # their depth: the larger the deeper
FC = 1.0
def plaza_y(x, z): return .35 * max(0.0, -z / AD) + .12 * math.sin(x * .3)
fr = []
for j in range(int(AD / FC) + 2):
    z = -AD - FC + j * FC; row = []
    for i in range(int(2 * AL / FC) + 1):
        x = -AL + i * FC
        if any(math.hypot(x - kx, z - kz) < kr + .2 for kx, kz, kr in KIVAS): row.append("-"); continue
        if z < -depth(x) - 2.5 or (abs(x) > AL - .5 and z < -depth(abs(x) - 1.5) - 2.5): row.append("-"); continue      # (inside the rock)
        row.append(str(int(round(plaza_y(x, z) * 10))))
    fr.append(" ".join(row))
A("plaza", {"type": "terrain", "origin": [-AL, -AD - FC], "cell": FC, "scale": .1, "base": PLINTH, "walked": True, "heights": fr},
  about="the alcove's floor, filled and levelled behind the retaining walls: the plaza, once the kivas' roofs")
# the retaining walls along the front, in lengths of different heights, a little over the plaza or level with it
rws = {}
x = -AL
while x < AL - .1:
    L_ = min(AL - x, R.choice((3.0, 4.5, 6.0)))
    top = round(plaza_y(x + L_ / 2, .4) + R.choice([-.05, .1, .2, .3, .45]), 1)
    rws.setdefault((r4(L_), top), []).append(P_(x + L_ / 2, PLINTH, .4))
    x += L_
for k, ((L_, top), at) in enumerate(sorted(rws.items())):
    A(f"retaining wall {k + 1}", box(L_, .8, top - PLINTH, at),
      about="the RETAINING WALLS along the alcove's front, holding the plaza's fill over the talus, their heads broken" if k == 0 else None)
RETAIN = [n for n in D.build if n.startswith("retaining wall")]
for k, (kx, kz, kr) in enumerate(KIVAS):
    KD = KDOF(kr)
    A(f"kiva {k + 1}", {"type": "ring", "count": 20, "rOuter": r4(kr + .45), "rInner": r4(kr), "height": r4(KD + plaza_y(kx, kz)), "y": r4(-KD), "solid": True, "walked": True,
                        "place": [P_(kx, 0, kz)]},
      about="the 23 KIVAS, round rooms sunk in the plaza, roofless now: their walls' heads level with the plaza round a pit 2-2.7 m deep" if k == 0 else None)
    A(f"kiva {k + 1} bench", {"type": "ring", "count": 14, "rOuter": r4(kr + .02), "rInner": r4(kr - .45), "height": .85, "y": r4(-KD + .2), "solid": True,
                              "place": [P_(kx, 0, kz)]},
      about="the banquette round the kiva's foot, the pilasters standing on it" if k == 0 else None)
for k, (kx, kz, kr) in enumerate(KIVAS):
    ro = min([kr + 1.7] + [math.hypot(kx - ox, kz - oz) - orr - .47 for ox, oz, orr in KIVAS if (ox, oz) != (kx, kz)])
    A(f"kiva collar {k + 1}", {"type": "ring", "count": 16, "rOuter": r4(ro), "rInner": r4(kr + .43), "height": r4(plaza_y(kx, kz) - PLINTH), "y": PLINTH,
                               "solid": True, "walked": True, "place": [P_(kx, 0, kz)]},
      about="the plaza's fill round the kiva's wall" if k == 0 else None)
A("kiva floors", {"type": "prism", "plan": {"sides": 20, "radius": 2.7}, "height": .2, "at": [P_(kx, -KDOF(kr), kz) for kx, kz, kr in KIVAS]},
  about="their floors (a disc of the largest, under the rims)")
KA = lambda m: 2 * math.pi * m / 6 + math.pi / 6           # (the pilasters' angles: the ladder between two on the back side, the vent toward the canyon)
pil, vents, defl, hearth = [], [], [], []
for kx, kz, kr in KIVAS:
    KD = KDOF(kr)
    for m in range(6):
        a = KA(m)
        pil.append(P_(kx + (kr - .25) * math.sin(a), -KD + 1.05, kz + (kr - .25) * math.cos(a), a))
    vents.append(P_(kx, plaza_y(kx, kz + kr + .75) - .1, kz + kr + .75))
    defl.append(P_(kx, -KD + .2, kz + kr - .55))
    hearth.append(P_(kx, -KD + .2, kz + kr - 1.15))
A("kiva pilasters", box(.55, .45, 1.15, pil), about="the six pilasters on the bench that carried the cribbed log roofs")
A("kiva hearths", {"type": "prism", "plan": {"sides": 8, "radius": .32}, "height": .03, "at": hearth})
A("kiva deflectors", box(.8, .12, .7, defl), about="the deflector between the hearth and the ventilator")
A("kiva vents", box(.55, .55, .12, vents), about="the ventilator shafts' mouths in the plaza, on the canyon side")

# ---------------------------------------------------------------- LADDERS (pole ladders: steep rungs, two rails standing up past the top)
LW = .8
# (pole ladders at 30 cm a rung on 22: steep. Each arrives LIFT over the floor it serves, its top rung running on LAND
#  over that floor -- so the reach check's walker, its head .5 over the rung it stands on, clears the edge it climbs past)
LIFT, LAND = .12, .45
NSTEPS = lambda top: max(1, math.ceil(top / .30 - 1e-6))
ladders = {}
LADTOPS = []
LADRECTS = []
def lad_clear(x0, x1, z0, z1, pad=.35):
    return all(x1 + pad < a or x0 - pad > b or z1 + pad < c or z0 - pad > d for a, b, c, d in LADRECTS)
def ladder(fx, fy, fz, dx, dz, rise, run=.22, name="ladders"):
    """a pole ladder whose foot's middle is (fx, fy, fz), climbing toward (dx, dz) onto a floor `rise` over its foot"""
    # (its middle on the middle of a cell of the reach check's .25 m grid, so the walker's circle fits between its sides)
    snap = lambda v: round((v - .125) / .25) * .25 + .125
    if abs(dz) > .99: fx = snap(fx)
    elif abs(dx) > .99: fz = snap(fz)
    yaw = math.atan2(-dz, dx)
    n = NSTEPS(rise + LIFT)
    LADTOPS.append((fx + dx * n * run, fy + rise, fz + dz * n * run))
    ex, ez = fx + dx * (n * run + LAND), fz + dz * (n * run + LAND)
    wx, wz = (LW / 2, 0.0) if abs(dz) > .5 else (0.0, LW / 2)       # (its width across its climb)
    LADRECTS.append((min(fx, ex) - wx, max(fx, ex) + wx, min(fz, ez) - wz, max(fz, ez) + wz))
    ladders.setdefault((name, r4(rise + LIFT), r4(run)), []).append(P_(fx + LW / 2 * math.sin(yaw), fy, fz + LW / 2 * math.cos(yaw), yaw))
    return n * run
def ladder_run(rise, run=.22):
    return NSTEPS(rise + LIFT) * run

# kiva ladders: from the floor up onto the wall's head on the back side, between two pilasters
for kx, kz, kr in KIVAS:
    KD = KDOF(kr)
    rise = KD - .2 + plaza_y(kx, kz)
    L = ladder_run(rise)
    ladder(kx, -KD + .2, kz - kr + L, 0, -1, rise)

# ---------------------------------------------------------------- THE ROOMS: bays 1.8-3.2 m wide, bands stepping up from the plaza under the roof
ST = 2.1                                          # a storey
blocks = {}                                       # (w, d, h, finish) -> [at]
ruins = {}                                        # (w, d, h) -> [at]: the roofless rooms' walls
patches = []                                      # roofs: (x0, x1, z0, z1, top, bay, storeys)
fronts = []                                       # (x, w, z front, top, storeys, bay, storeys in front)
TX0, TX1 = 13.6, 16.6                             # the square tower's bay
bays = []
for a_, b_ in [(-43.6, TX0), (TX0, TX1), (TX1, 43.6)]:          # (the courts' kivas: bays too, their rooms behind and beside them)
    if (a_, b_) == (TX0, TX1): bays.append((a_, b_)); continue
    x = a_                                        # (widths from a few sizes, the last bay what is left)
    while b_ - x > 3.4:
        w = R.choice((1.8, 2.2, 2.6, 3.0))
        if b_ - x - w < 1.8: w = b_ - x - 1.8 if b_ - x - 1.8 >= 1.8 else w
        bays.append((x, x + w)); x += w
    bays.append((x, b_))
def free_of_kivas(x0, x1, z0, z1, pad=.1):
    return all(math.hypot(max(x0 - kx, 0, kx - x1), max(z0 - kz, 0, kz - z1)) > kr + .45 + pad for kx, kz, kr in KIVAS)
ROOMS = 0
TOWER = None
BAYFRONT = {}
RUINS = []
in_crack = lambda x0, x1: any(x1 > a - .3 and x0 < b + .3 for a, b in CRACKS)
for b, (x0, x1) in enumerate(bays):
    x = (x0 + x1) / 2; w = x1 - x0
    dd = min(depth(x0), depth(x1))
    if dd < 5: continue
    zb = -dd + .5
    zf = -11.0 + .5 * math.sin(b * 1.9) + max(0.0, abs(x) - 30) * .7
    for kx, kz, kr in KIVAS:                                          # (up to the kivas in front: their walls against the rooms')
        if max(x0 - kx, 0, kx - x1) < kr + .45 and kz > -9.5: zf = min(zf, kz - math.sqrt(max(0.0, (kr + .5) ** 2 - max(x0 - kx, 0, kx - x1) ** 2)) - .05)
    zf = max(zf, zb + 2.0)
    BAYFRONT[b] = zf
    z = zf; i = 0; prev = 0; gone = False; built = False; nb = 0; jag = R.uniform(-.2, .2)
    want = [1, 2, 3, 3, 3, 3]
    while z > zb + 1.2:
        d = R.choice((3.0, 3.2, 3.4)) if nb < 2 else R.choice((2.2, 2.6, 3.0))
        z0 = max(zb, z - d)
        if z0 - zb < 1.4: z0 = zb
        d = z - z0
        n = want[min(nb, len(want) - 1)]
        while n > 0 and ceiling(x, z0 + .05) < ST * n + .3: n -= 1          # (up under the roof, the back rooms tucked right under the rock)
        if z0 == zb and in_crack(x0, x1): n = min(n, 1)                  # (the granaries' cracks over the back rooms)
        if n and not free_of_kivas(x0, x1, z0, z): n = 0
        if TX0 - 3.2 < x < TX1 + 3.2 and z0 > -20.0:                     # (round the square tower: lower, so it stands clear)
            n = min(n, 1 if z0 > -14.0 else 2)
        if not n and not built: BAYFRONT[b] = z0                        # (the bay's rooms begin behind a kiva)
        if b == bays.index((TX0, TX1)) and i == 0 and TOWER is None:     # (the square tower: the front of its bay, free on three sides)
            TOWER = (z - (x1 - x0), z); z0 = z - (x1 - x0); prev = 2; nb = 1; built = True
            z = z0; i += 1; continue
        if n:
            built = True; nb += 1
            h = r4(ST * n + R.choice((-.2, -.1, 0.0, .1)))
            back_band = z0 == zb
            lower = 0 < n < prev and ceiling(x, z + .3) < ST * prev + 1.9          # (lower than the room in front, whose roof is too low under the rock to step down from)
            if lower or gone or (back_band and R.random() < .4 and ceiling(x, z0 + .3) > h + .8):
                gone = True   # (a ROOFLESS room: its walls' heads ragged)
                fronts.append([x, w, z, h, n, b, prev, True]); RUINS.append((x0, x1, z0, z, h))
                ROOMS += n
            else:
                fin = "pl" if R.random() < .05 else ("gr" if R.random() < .1 else "gb")
                patches.append((x0, x1, z0, z, h, b, n, fin))
                fronts.append([x, w, z, h, n, b, prev, False])
                ROOMS += n * max(1, round(d / 2.6))
        prev = n
        z = z0; i += 1
# the ROUND TOWER in the middle, two storeys, its back against the rooms
RX = -10.5
rz = [f for f in fronts if abs(f[0] - RX) < f[1] / 2 + .1]
RZ = (max(f[2] for f in rz) if rz else -12.0) + 1.2
# ladders up the terraces: every run of roofs at one level reached from the one in front (or the plaza)
def comps():
    """the roofs joined into terraces: patches of one level, side by side in neighbouring bays overlapping >= 1 m"""
    par = list(range(len(patches)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, a in enumerate(patches):
        for j, b in enumerate(patches):
            if j <= i or a[6] != b[6] or abs(a[4] - b[4]) > .45: continue
            if (abs(a[1] - b[0]) < .01 or abs(b[1] - a[0]) < .01) and min(a[3], b[3]) - max(a[2], b[2]) > 1.0: par[f(i)] = f(j)
            if a[5] == b[5] and (abs(a[2] - b[3]) < .01 or abs(a[3] - b[2]) < .01): par[f(i)] = f(j)
    g = {}
    for i in range(len(patches)): g.setdefault(f(i), []).append(i)
    return list(g.values())
def room_ladders():
  missing = []; reached = set()
  for grp in sorted(comps(), key=lambda g: patches[g[0]][6]):
      lvl = patches[grp[0]][6]
      done = all(ceiling((patches[i][0] + patches[i][1]) / 2, patches[i][3] - .3) < patches[i][4] + 2.0 for i in grp)   # (all tucked under the rock: no floor)
      for i in ([] if done else sorted(grp, key=lambda i: abs(patches[i][0]))):        # (from the middle out)
          x0, x1, z0, z1, h, b, n = patches[i][:7]
          below = [p for p in patches if p[5] == b and abs(p[2] - z1) < .01 and p[6] == n - 1]
          for xm in ((x0 + .4, (x0 + x1) / 2, x1 - .4) if n == 1 else (x1 - .5, (x0 + x1) / 2, x0 + .5)):
              if n == 1 and abs(z1 - BAYFRONT[b]) > .01: continue
              if ceiling(xm, z1 - .5) < h + 2.0: continue                     # (no floor up there: too low under the rock)
              if n == 1:
                  yb = plaza_y(xm, z1 + 2); L = ladder_run(h - yb)
                  clear = all(math.hypot(max(xm - .6 - kx, 0, kx - xm - .6), max(z1 - kz, 0, kz - z1 - L - .8)) > kr + 1.1 for kx, kz, kr in KIVAS)
                  clear = clear and all(xm + .45 < r0 or xm - .45 > r1 or z1 + L < q0 or z1 + .05 > q1 for r0, r1, q0, q1 in [r[:4] for r in RUINS] + [p[:4] for p in patches])
                  if clear and lad_clear(xm - .4, xm + .4, z1 - LAND, z1 + L, pad=.05) and math.hypot(xm - RX, z1 + 1 - RZ) > 3.2 and not (TOWER and TX0 - .7 < xm < TX1 + .7 and z1 > TOWER[0] - .5):
                      ladder(xm, yb, z1 + L, 0, -1, h - yb); done = True; break
              elif below and below[0][3] - below[0][2] >= ladder_run(h - below[0][4]) + 1.0 and lad_clear(xm - .4, xm + .4, z1 - LAND, z1 + ladder_run(h - below[0][4]), pad=.05):
                  ladder(xm, below[0][4], z1 + ladder_run(h - below[0][4]), 0, -1, h - below[0][4]); done = True; break
          if done: break
          if any(p[5] == b and abs(p[2] - z1) < .01 and p[4] > h and ceiling((x0 + x1) / 2, z1 + .3) > p[4] + 1.75 and j in reached for j, p in enumerate(patches)): done = True; break   # (dropped onto from the higher roof in front)
      if not done and lvl == 1:                                        # (else up the side of the run's end bay, from the plaza beside it)
          for i in grp:
              x0, x1, z0, z1, h, b, n = patches[i][:7]
              for side, xe in ((1, x1), (-1, x0)):
                  if ceiling(xe + side * 2, (z0 + z1) / 2) < h + 2.4: continue
                  if any(min(p[1], xe + side * 3) - max(p[0], xe + side * .01) > 0 if side > 0 else min(p[1], xe - .01) - max(p[0], xe - 3) > 0
                         for p in [q[:4] for q in patches if q is not patches[i]] + [r[:4] for r in RUINS] if min(p[3], z1) - max(p[2], z0) > 0): continue
                  zm = (z0 + z1) / 2 + .35; yb = plaza_y(xe + side, zm); L = ladder_run(h - yb)
                  xa, xb = sorted((xe, xe + side * (L + .8)))
                  if all(math.hypot(max(xa - kx, 0, kx - xb), max(zm - .5 - kz, 0, kz - zm - .5)) > kr + .5 for kx, kz, kr in KIVAS):
                      ladder(xe + side * L, yb, zm, -side, 0, h - yb); done = True; break
              if done: break
      if not done: missing.append(grp)
      else: reached.update(grp)
  return missing
# (a terrace no ladder can reach -- behind a kiva, say -- is left roofless, and so is all behind it in its bay)
import copy
snap = (copy.deepcopy(ladders), len(LADTOPS), len(LADRECTS))
while True:
    missing = room_ladders()
    if not missing: break
    i = missing[0][0]
    pb, pz = patches[i][5], patches[i][3]
    for q in [q for q in patches if q[5] == pb and q[3] <= pz + .01]:
        patches.remove(q); RUINS.append((q[0], q[1], q[2], q[3], q[4])); print('  roofless now:', q[5], r4(q[2]), r4(q[3]), q[6])
        for f in fronts:
            if f[5] == pb and abs(f[2] - q[3]) < .01: f[7] = True
    ladders.clear(); ladders.update(copy.deepcopy(snap[0])); del LADTOPS[snap[1]:]; del LADRECTS[snap[2]:]
unreached = len(missing)
for grp in missing: print("  no ladder: level", patches[grp[0]][6], sorted((patches[i][5], r4(patches[i][0]), r4(patches[i][2]), r4(patches[i][3])) for i in grp))
blocks, ruins = {}, {}
RR = random.Random(3)
for x0, x1, z0, z1, h, b, n, fin in patches:
    blocks.setdefault((r4(x1 - x0), r4(z1 - z0), h, fin), []).append(P_((x0 + x1) / 2, 0, (z0 + z1) / 2))
def ruin_walls(x0, x1, z0, z1, h, low=None):
    """a roofless room's four walls, their heads ragged (the `low` side broken down to a sill)"""
    x, w, d = (x0 + x1) / 2, x1 - x0, z1 - z0
    for side in range(4):
        hh = .3 if side == low else r4(max(.6, h - RR.choice((0.0, .4, .8, 1.2))))
        if side < 2: ruins.setdefault((r4(w), .35, hh), []).append(P_(x, 0, (z1 - .175) if side == 0 else (z0 + .175)))
        else: ruins.setdefault((.35, r4(d - .7), hh), []).append(P_((x0 + .175) if side == 2 else (x1 - .175), 0, (z0 + z1) / 2))
for r in RUINS: ruin_walls(*r)
FINS = {"gb": "rooms", "gr": "rooms grey", "pl": "rooms plastered"}
for k, ((w, d, h, fin), at) in enumerate(sorted(blocks.items())):
    A(f"{FINS[fin]} {k + 1}", box(w, d, h, at),
      about="the ROOMS: shaped sandstone blocks in mud mortar, one to three storeys stepping up from the plaza to the roof of the alcove, the roofs the terraces of the rooms behind" if k == 0 else None)
# ---------------------------------------------------------------- IN THE PLAZA: small rooms, roofless rooms and broken walls between the kivas
# (so the kivas sit in courts walled on two or three sides; a walk of 90 cm kept round each, the ladders' feet clear)
FR = random.Random(5)
taken = [p[:4] for p in patches] + [r[:4] for r in RUINS] + [(TX0, TX1, TOWER[0], TOWER[1]), (RX - 1.9, RX + 1.9, RZ - 1.9, RZ + 1.9)]
def clear_of(x0, x1, z0, z1, gap):
    return all(x1 + gap <= a or x0 - gap >= b or z1 + gap <= c or z0 - gap >= d for a, b, c, d in taken)
fills, fstubs, fdoors, fwins = [], {}, [], []
froom = {}
for _ in range(20000):
    if len(fills) >= 48: break
    w = FR.choice((1.6, 2.0, 2.4)); d = FR.choice((1.6, 2.0, 2.4))
    x0 = FR.uniform(-AL + 1.5, AL - 1.5 - w); z1 = FR.uniform(-15.0, -1.4); z0 = z1 - d; x1 = x0 + w
    if z0 < -depth(x0) + .8 or z0 < -depth(x1) + .8 or ceiling((x0 + x1) / 2, z0) < 3.0: continue
    if not free_of_kivas(x0, x1, z0, z1, pad=.4) or not clear_of(x0, x1, z0, z1, .75) or not lad_clear(x0, x1, z0, z1, pad=.9): continue
    kind = FR.random()
    if kind < .18:                                                   # (a wall left standing alone)
        hh = FR.choice((.6, .9, 1.3)); taken.append((x0, x1, z1 - .35, z1))
        fstubs.setdefault((r4(w), hh), []).append(P_((x0 + x1) / 2, 0, z1 - .175)); fills.append(0); continue
    if kind < .45:                                                   # (a room with its roof: a ladder up from the plaza in front)
        h = r4(ST + FR.choice((-.2, -.1, 0.0)))
        xm = round(((x0 + x1) / 2 - .125) / .25) * .25 + .125; yb = plaza_y(xm, z1 + 1); L = ladder_run(h - yb)
        if z1 + L + .9 < -1.0 and free_of_kivas(xm - .5, xm + .5, z1, z1 + L + .9, pad=.2) and clear_of(xm - .5, xm + .5, z1, z1 + L + .9, .5) and lad_clear(xm - .5, xm + .5, z1 - LAND, z1 + L + .9, pad=.3):
            ladder(xm, yb, z1 + L, 0, -1, h - yb)
            taken.append((x0, x1, z0, z1)); taken.append((xm - .5, xm + .5, z1, z1 + L + .9))
            froom.setdefault((r4(w), r4(d), h), []).append(P_((x0 + x1) / 2, 0, (z0 + z1) / 2))
            fdoors.append(P_(x0 + .5 if xm > (x0 + x1) / 2 else x1 - .5, .25, z1 + .02)); fills.append(1); ROOMS += 1; continue
    taken.append((x0, x1, z0, z1))                                   # (a roofless room, one wall broken down to a sill)
    ruin_walls(x0, x1, z0, z1, r4(ST + FR.choice((-.3, 0.0))), low=FR.randrange(4)); fills.append(2); ROOMS += 1
# (the court north of the square tower: the walls of rooms fallen down along its sides)
cside = {}
for xw in (COURTS[2][0] + .2, COURTS[2][1] - .2):
    z = -10.6
    while z > -depth(xw) + 1.0:
        L_ = FR.choice((1.6, 2.0, 2.6)); z0_ = max(z - L_, -depth(xw) + 1.0)
        if z - z0_ > 1.0 and free_of_kivas(xw - .18, xw + .18, z0_, z, pad=.05) and clear_of(xw - .18, xw + .18, z0_, z, .5) and lad_clear(xw - .18, xw + .18, z0_, z, pad=.6):
            cside.setdefault((r4(z - z0_), FR.choice((1.2, 1.6, 2.0))), []).append(P_(xw, 0, (z + z0_) / 2)); taken.append((xw - .18, xw + .18, z0_, z))
        z = z0_ - 1.0
for k, ((L_, hh), at) in enumerate(sorted(cside.items())):
    A(f"wall stubs court {k + 1}", box(.35, L_, hh, at), about="the walls of fallen rooms along the court by the square tower" if k == 0 else None)
for k, ((w, d, h), at) in enumerate(sorted(froom.items())):
    A(f"plaza rooms {k + 1}", box(w, d, h, at), about="small ROOMS standing out in the plaza between the kivas" if k == 0 else None)
for k, ((w, hh), at) in enumerate(sorted(fstubs.items())):
    A(f"wall stubs {k + 1}", box(w, .35, hh, at), about="walls left standing alone among the kivas" if k == 0 else None)
for k, ((w, d, h), at) in enumerate(sorted(ruins.items())):
    A(f"ruined walls {k + 1}", box(w, d, h, at), about="ROOFLESS rooms, their walls' heads ragged, their walls' heads ragged" if k == 0 else None)
# their doorways (T-shaped) and windows on the fronts, the vigas' ends; plaster left on a few
tdoor = [[-.22, 0], [.22, 0], [.22, .85], [.4, .85], [.4, 1.4], [-.4, 1.4], [-.4, .85], [-.22, .85]]
doors, wins, vigas = list(fdoors), [], []
plaster, whites, dado = {}, [], []
for x, w, zf, h, n, b, s0, ruin in fronts:
    s0 = min(s0, n)
    for s in range(s0, s0 if ruin else n):                              # (a roofless room: its walls too broken down for openings)
        y = ST * s
        if s == n - 1 or R.random() < .4:
            if R.random() < .6: doors.append(P_(x + R.uniform(-.25, .25) * w, y + .25, zf + .02))
            else: wins.append(P_(x + R.uniform(-.3, .3) * w, y + .95, zf + .02))
        if s > 0 and not ruin:
            k_ = max(1, round(w / .7))
            for j in range(k_): vigas.append(P_(x - w / 2 + w * (j + .5) / k_ + R.uniform(-.08, .08), y - .18, zf))
    if not ruin and h - ST * s0 > 1.5:
        if R.random() < .05 and len(whites) < 4:
            whites.append(P_(x, ST * s0, zf + .015)); dado.append(P_(x, ST * s0, zf + .03))
        elif R.random() < .16:
            plaster.setdefault(r4(w - .3), []).append(P_(x + R.uniform(-.1, .1), ST * s0 + R.uniform(0, .4), zf + .015))
for k, (w, at) in enumerate(sorted(plaster.items())):
    A(f"wall plaster {k + 1}", box(w, .03, 1.2, at), about="the yellowish plaster left in patches on the walls" if k == 0 else None)
A("white plaster", box(2.0, .03, 1.7, whites), about="the white plaster over a red dado, kept on a few walls")
A("red dado", box(2.02, .03, .65, dado))

# ---------------------------------------------------------------- THE TOWERS
# the SQUARE TOWER toward the south: four storeys, nearly to the alcove's roof, standing free over its neighbours
TX, TW = (TX0 + TX1) / 2, TX1 - TX0
TZ = (TOWER[0] + TOWER[1]) / 2
TH = r4(min(4 * ST + .3, ceiling(TX, TOWER[0]) - .9))
TF = TOWER[1]
A("square tower", {"type": "ring", "count": 4, "rOuter": r4(TW / math.sqrt(2)), "rInner": .05, "height": TH, "solid": True, "place": [P_(TX, 0, TZ, 0.0)]},
  about="the SQUARE TOWER, four storeys and 8.7 m, nearly to the alcove's roof, its third storey painted inside (red below, white above: not drawn)")
A("square tower band", box(r4(TW + .06), r4(TW + .06), .4, [P_(TX, r4(TH - .7), TZ)]), about="a band of white plaster round its top storey")
doors.append(P_(TX - .5, ST + .2, TF + .02)); doors.append(P_(TX + .3, 2 * ST + .2, TF + .02))
wins += [P_(TX + .6, ST + 1.0, TF + .02), P_(TX - .4, 3 * ST + .9, TF + .02), P_(TX + .5, 3 * ST + .9, TF + .02),
         P_(TX1 + .02, 2 * ST + 1.0, TZ + .6, PI2), P_(TX1 + .02, 3 * ST + .9, TZ - .7, PI2), P_(TX0 - .02, 3 * ST + .9, TZ, -PI2), P_(TX0 - .02, 2 * ST + .8, TZ + .5, -PI2)]
for s_ in range(1, 4):
    for d_ in (-1.05, -.35, .35, 1.05): vigas.append(P_(TX + d_, s_ * ST - .18, TF))
A("round tower", {"type": "ring", "count": 20, "rOuter": 1.9, "rInner": .05, "height": 2 * ST + .5, "solid": True, "place": [P_(RX, 0, RZ)]},
  about="the ROUND TOWER, two storeys of coursed blocks")
wins += [P_(RX + 1.92 * math.sin(a), y, RZ + 1.92 * math.cos(a), a) for a, y in ((0.0, 3.0), (.6, 1.0), (-.7, 3.4))]

# ---------------------------------------------------------------- THE GRANARIES in the cracks at the back
gran, gdoors = {}, []
for k, (a_, b_) in enumerate(CRACKS):
    xs_ = [a_ + .7 + (b_ - a_ - 1.4) * i / 8 for i in range(9)]
    A(f"crack sill {k + 1}", {"type": "prism", "plan": {"points": [[r4(x), r4(-depth(x) + .35)] for x in xs_[::-1]] + [[r4(x), r4(-depth(x) - CRD - .3)] for x in xs_]},
                              "height": .4, "at": [P_(0, LY - .4, 0)]}, about="the sill of a crack in the back wall, the granaries on it" if k == 0 else None)
    x = a_ + .75
    while x < b_ - 1.6:
        gw = min(b_ - .75 - x, 1.3 + R.random() * .7); gh = r4(1.0 + R.random() * .5)
        zc = -max(depth(x), depth(x + gw)) - CRD + .62
        gran.setdefault((r4(gw), gh), []).append(P_(x + gw / 2, LY, zc))
        gdoors.append(P_(x + gw / 2 + R.uniform(-.2, .2) * gw, LY + .3, zc + .6))
        x += gw + .05
for k, ((gw, gh), at) in enumerate(sorted(gran.items())):
    A(f"granaries {k + 1}", box(gw, 1.2, gh, at), about="the GRANARIES: small closed storerooms for maize in the cracks of the back wall, tiny doors" if k == 0 else None)
A("granary doors", {"type": "sweep", "profile": [[-.16, 0], [.16, 0], [.16, .36], [-.16, .36]], "path": [[0, 0, -.1], [0, 0, .05]], "step": 1.0, "at": gdoors})

A("t doorways", {"type": "sweep", "profile": tdoor, "path": [[0, 0, -.1], [0, 0, .05]], "step": 1.0, "at": doors}, about="the T-SHAPED DOORWAYS")
A("windows", {"type": "sweep", "profile": [[-.18, 0], [.18, 0], [.18, .36], [-.18, .36]], "path": [[0, 0, -.1], [0, 0, .05]], "step": 1.0, "at": wins},
  about="the small square windows")
vigas = [v for v in vigas if not any(abs(v[0] - tx) < .85 and abs(v[2] - tz) < .8 and ty - 2.4 < v[1] < ty + .3 for tx, ty, tz in LADTOPS)]
A("vigas", {"type": "loft", "axis": "z", "sides": 5, "at": vigas, "sections": [{"s": -.3, "v": 0, "a": .08, "b": .08}, {"s": .45, "v": 0, "a": .08, "b": .08}]},
  about="the ends of the vigas, the juniper roof beams, standing out of the walls")

# ---------------------------------------------------------------- LOW WALLS between the kivas' groups (a gap in each)
pw = []
for xw in [-38.5, -28.4, -18.0, -5.0, 7.0, 13.0, 24.2, 34.2]:
    zf_ = max([f[2] for f in fronts if f[0] - f[1] / 2 <= xw <= f[0] + f[1] / 2] or [-10.0])
    if any(abs(xw - t[0]) < 1.2 for t in LADTOPS): continue
    segs, z = [], -.2
    while z > zf_ + .3:
        z1_ = max(zf_ + .1, z - (1.5 + R.random() * 2.0))
        clear = free_of_kivas(xw - .18, xw + .18, z1_, z, pad=.05)
        if clear and z - z1_ > .6 and clear_of(xw - .18, xw + .18, z1_, z, .6) and lad_clear(xw - .18, xw + .18, z1_, z, pad=.6): segs.append((z1_, z))
        z = z1_ - 1.0                                              # (a gap a metre wide)
    for z1_, z2_ in segs: pw.append((xw, (z1_ + z2_) / 2, z2_ - z1_))
pwg = {}
for xw, zm, L_ in pw: pwg.setdefault((r4(L_), r4(.45 + R.random() * .5)), []).append(P_(xw, plaza_y(xw, zm) - .05, zm))
for k, ((L_, hh), at) in enumerate(sorted(pwg.items())):
    A(f"court walls {k + 1}", box(.35, L_, hh, at), about="low walls between the groups of kivas, broken" if k == 0 else None)

# ---------------------------------------------------------------- THE CLEFT: shelves and ladders up to the rim
NL = 10
rise = MESA / NL
gap = CX1 - CX0 - 2 * SH
fz = front(0, CX0)
lanes = (fz - CD + .7, fz - .9)                   # (the two lanes' middles, against the back and the front)
shelves = []
for k in range(1, NL + 1):
    west = k % 2 == 1
    shelves.append(P_((CX0 + SH / 2) if west else (CX1 - SH / 2), k * rise - .5, fz - CD / 2))
    # ladder k: from the other end's shelf (or the floor) to this one
    if west: ladder(CX1 - SH, (k - 1) * rise, lanes[0], -1, 0, rise, run=gap / NSTEPS(rise + LIFT), name="cleft ladders")
    else: ladder(CX0 + SH, (k - 1) * rise, lanes[1], 1, 0, rise, run=gap / NSTEPS(rise + LIFT), name="cleft ladders")
A("cleft shelves", box(SH, CD, .5, shelves), about="the rock shelves in the cleft north of the alcove, the ladders between them: the way up to the rim")

# all the ladders: steep rungs and rails
for k, ((nm, rs, run), at) in enumerate(sorted(ladders.items())):
    n = NSTEPS(rs)
    L = n * run; sl = rs / L
    A(f"{nm} {k + 1}", {"type": "flight", "steep": True, "run": r4(run), "rise": r4(rs / n), "width": LW, "base": 0, "top": rs, "landing": LAND, "soffit": .3, "railing": False, "at": at},
      about="LADDERS of juniper poles between the levels, the kivas' floors and the rim" if k == 0 else None)
    A(f"{nm} {k + 1} rails", {"type": "sweep", "pitch": True, "profile": [[-.04, -.04], [.04, -.04], [.04, .04], [-.04, .04]], "step": 9.0,
                              "paths": [[[-.05, 0, zz], [r4(L + .3), r4(rs + .3 * sl), zz]] for zz in (r4(.02), r4(-LW - .02))], "at": at})

# ---------------------------------------------------------------- DESERT VARNISH: dark streaks down the cliff from the rim
west, east = face_line(AH, 42, -1e9)
fl = sorted((x, z - 2.2 * lean(x)) for x, z in west + east if not (CX0 - 1 < x < CX1 + 1))
def face_at(x):
    for (xa, za), (xb, zb) in zip(fl, fl[1:]):
        if xa <= x <= xb: return za + (zb - za) * (x - xa) / max(1e-9, xb - xa)
    return fl[-1][1]
streaks = {}
VR = random.Random(7)
for k in range(90):
    x = VR.uniform(-93, 93)
    if CX0 - 3 < x < CX1 + 3: continue
    w = VR.choice((.25, .4, .6, .9)); hgt = VR.choice((2.5, 4.0, 6.0, 9.0, 12.0)); top = MESA - VR.choice((0.0, .3, .8, 1.5))
    xa, xb = x - w / 2, x + w / 2
    z = min(face_at(xa), face_at(x), face_at(xb))
    streaks.setdefault((w, hgt), []).append(P_(x, top - hgt, z - .05))
for k, ((w, hgt), at) in enumerate(sorted(streaks.items())):
    A(f"varnish {k + 1}", box(w, .4, hgt, at), about="DESERT VARNISH: dark streaks down the sandstone from the rim" if k == 0 else None)

# ---------------------------------------------------------------- THE TALUS, THE TREES (in clumps, of three sizes)
bl = [P_(-40.0 + 80.0 * ((k * .618) % 1), slope_y(3 + 12.0 * ((k * .382) % 1)) - .3, 3 + 12.0 * ((k * .382) % 1), k) for k in range(24)]
A("boulders", {**rough_stone(2.2, 1.8, 1.4, seed=3, flat_top=False, sides=9), "at": bl}, about="blocks fallen from the overhang")
TR = random.Random(11)
trees = {0: [], 1: [], 2: []}
def clump(cx, cz, n, rad, ground):
    for _ in range(n):
        x = cx + TR.uniform(-rad, rad); z = cz + TR.uniform(-rad, rad)
        y = ground(x, z)
        if y is None: continue
        trees[TR.choice((0, 0, 1, 1, 1, 2))].append(P_(x, y, z, TR.uniform(0, 6.28)))
for _ in range(14):                                              # (on the mesa, behind the rim)
    clump(TR.uniform(-88, 88), TR.uniform(ZB + 6, -CD - 9), TR.randint(3, 7), 6.0, lambda x, z: MESA + .4 if ZB + 2 < z < -CD - 4 else None)
def talus(x, z):
    if not (1.5 < z < 78) or 15 < z < 25 or (abs(x) < 47 and z < 12) or abs(x) > 93: return None
    return slope_y(z) - .4
for _ in range(22):                                              # (on the talus and the canyon's floor)
    clump(TR.uniform(-90, 90), TR.choice((TR.uniform(4, 14), TR.uniform(27, 52), TR.uniform(55, 76))), TR.randint(2, 6), 5.0, talus)
for g, sc in ((0, .7), (1, 1.0), (2, 1.4)):
    A(f"tree trunks {g + 1}", {"type": "column", "radius": r4(.22 * sc), "height": r4(1.6 * sc), "sides": 4, "at": trees[g]},
      about="PINYON and JUNIPER, low and dark, in clumps" if g == 0 else None)
    A(f"tree crowns {g + 1}", {"type": "dome", "radius": r4(1.8 * sc), "thickness": 0, "sides": 8, "head": {"profile": "semicircular"}, "stretch": [1, .8, 1],
                               "at": [P_(p[0], p[1] + 1.4 * sc, p[2], p[3]) for p in trees[g]]})

ABOUT = ("CLIFF PALACE, Mesa Verde (Ancestral Puebloans, c. 1190-1260; the alcove open to +z, west over Cliff Canyon): under the overhang "
         "of a sandstone alcove 88 m long and 27 m deep, its roof sloping from the 18 m brow down to a back wall 4.5 m high, about 150 ROOMS "
         "of shaped stone in mud mortar in bays 1.8-3.2 m wide, one to three storeys stepping up from the plaza into the roof's slope, their "
         "roofs the terraces of the rooms behind, ladders between them, a share of the back rooms roofless with ragged walls; T-shaped "
         "doorways, small windows, the vigas' ends, plaster in patches; the 23 KIVAS sunk in the plaza along the front and in three courts, "
         "their walls' heads level with it, with bench, six pilasters, hearth, deflector, ventilator and a ladder down, low walls between their "
         "groups; the broken retaining walls over the talus; the four-storey SQUARE TOWER toward the south nearly reaching the rock, and the "
         "two-storey ROUND TOWER in the middle; nine granaries in cracks of the back wall; the ledge trail along the canyon wall and the "
         "ladders up a cleft to the mesa; desert varnish down the cliff, the canyon below, pinyon and juniper. (code/tools/archgen/cliff_palace.py)")
D.write(f"assets/architecture/{NAME}.json", name="Cliff Palace, Mesa Verde", about=ABOUT, params={"detail": 4}, era="1190-1280", region="United States (Colorado)")

import re
B = D.build
GB = ["#b88f5e", "#9f7a4f", "#c9a272", "#4e3e30"]               # golden-brown sandstone, dark chinking
GR = ["#ad9676", "#957f62", "#bca586", "#4c4034"]               # its greyer blocks
LADS = [n for n in B if "ladders" in n]
rules = [
    {"parts": [f"alcove lining {k + 1}" for k in range(NS)], "pattern": "stone/rock face", "palette": "cliff-palace-soot", "moss": False,
     "_about": "the alcove's roof and back wall, blackened by the smoke of the fires"},
    {"parts": [n for n in B if n.startswith("cliff ") or n.startswith("overhang ") or n.startswith("crack sill")] + ["lower cliff", "ledge rock", "alcove plinth", "canyon cliff band", "boulders", "cleft shelves"],
     "pattern": "stone/rock face", "palette": "cliff-palace-rock", "moss": False, "_about": "the canyon's buff sandstone"},
    {"parts": [n for n in B if n.startswith("varnish")], "color": "#6a5240", "accent": "#56412f", "pat": "plaster", "_about": "desert varnish"},
    {"parts": ["mesa top"], "surface": "floor", "pattern": "stone/sand", "palette": "cliff-palace-mesa"},
    {"parts": ["canyon"], "pattern": "stone/sand", "palette": "cliff-palace-floor", "_about": "the talus, sandy soil and scree"},
    {"parts": ["plaza", "kiva floors"] + [n for n in B if n.startswith("kiva collar")], "pattern": "stone/sand", "palette": ["#8c7258", "#7d654c", "#9a8064", "#5e4a38"],
     "_about": "the alcove's dull brown dust"},
    {"parts": ["t doorways", "windows", "granary doors", "kiva vents"], "color": "#2a221c", "accent": "#221b16", "pat": "plaster", "_about": "the doorways' dark"},
    {"parts": ["vigas"] + [n for n in B if n.startswith("tree trunks")] + LADS, "color": "#7a6448", "accent": "#5e4b34", "pat": "plaster", "_about": "the juniper beams' and ladders' grey-brown"},
    {"parts": [n for n in B if n.startswith("tree crowns")], "color": "#4a5a3a", "accent": "#3e4c30", "pat": "plaster"},
    {"parts": [n for n in B if n.startswith("wall plaster")], "color": "#c4a874", "accent": "#b39866", "pat": "plaster", "_about": "faded yellowish plaster"},
    {"parts": ["white plaster", "square tower band"], "color": "#ddd2bc", "accent": "#cfc3aa", "pat": "plaster", "_about": "the white plaster"},
    {"parts": ["red dado"], "color": "#8e4430", "accent": "#7a3826", "pat": "plaster", "_about": "the red dado"},
    {"parts": [n for n in B if n.startswith("rooms plastered")], "pattern": "stone/plaster", "palette": ["#bfa070", "#ad8f62", "#cbad7e", "#7e6a4a"], "moss": False,
     "_about": "walls still under their yellowish plaster"},
    {"parts": [n for n in B if n.startswith("rooms grey")] + [n for n in B if n.startswith("court walls")], "pattern": "stone/ashlar", "palette": GR, "moss": False,
     "_about": "greyer sandstone blocks"},
    {"parts": [n for n in B if re.match(r"rooms \d", n) or n.startswith("ruined walls") or n.startswith("plaza rooms") or n.startswith("wall stubs") or n.startswith("granaries") or n.startswith("retaining wall")]
     + ["square tower", "round tower"] + [n for n in B if re.match(r"kiva \d+( bench)?$", n)] + ["kiva pilasters", "kiva hearths", "kiva deflectors"],
     "pattern": "stone/ashlar", "palette": GB, "moss": False, "_about": "the coursed sandstone blocks in mud mortar, golden brown, dark chinking"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Cliff Palace, Mesa Verde", "building": f"architecture/{NAME}",
           "_about": "Cliff Palace (code/tools/archgen/cliff_palace.py): the rooms and kivas of golden-brown and greyer sandstone in mud mortar with dark chinking, plaster in a few patches, the alcove's ceiling blackened, desert varnish down the cliff, juniper vigas and ladders, pinyon and juniper.",
           "stone": {"color": "#b88f5e", "accent": "#9f7a4f", "pat": "ashlar"}, "rules": rules})
print(NAME, "parts", len(D.parts), "rooms ~", ROOMS, "kivas", len(KIVAS), "terraces without a ladder", unreached, "in the plaza", [fills.count(k) for k in range(3)],
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
