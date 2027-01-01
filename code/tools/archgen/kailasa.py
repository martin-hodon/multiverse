# THE KAILASA TEMPLE (Cave 16), Ellora -- carved under the Rashtrakuta king Krishna I (c. 756-773): a whole Dravidian
# temple to Shiva cut DOWN out of the basalt hillside, the rock round it quarried away to leave a court with the temple
# standing free in it, the pit's walls cut into galleries; about 200,000 tonnes of rock taken out.
# SOURCED: the pit's outline from OpenStreetMap (way 115566922, "Kailasa Temple"): 84.6 m east-west by 45.6 m, its long
#   axis due east-west (within a degree), the entrance notch 6 m wide in the middle of the west side (the frame here is
#   the outline's own: x along it, its middle at 0); Wikipedia (Kailasa temple, Ellora): the court 82 x 46 m at its foot,
#   the sanctuary's top 32.6 m over the court; the Nandi mandapa and the main temple each on a solid lower storey carved
#   as elephants holding it up; a mandapa of SIXTEEN pillars; the Nandi mandapa joined to the temple's porch by a rock
#   bridge; two DHVAJASTAMBHAS and two life-size ELEPHANTS in the court; five detached shrines (three to the river
#   goddesses); a low two-storey GOPURA through the screen of rock on the west; the court's sides a columned arcade in
#   storeys with great panels of the gods; the rock behind about 33 m high.
# WELL KNOWN, NOT RE-CHECKED: the Dravidian vimana in three talas (storeys) ringed by haras of kutas and shalas, the
#   octagonal shikhara with its four big nasis and the stupi; the Lankeshvara hall high in the north rock, reached by a
#   stair cut in the rock; the river goddesses' shrine in the north wall; the rock (Deccan trap basalt, laid in flows:
#   the pit's walls show its beds as ledges) dark grey-brown, traces of the white plaster that once made it snowy Kailash.
# ESTIMATED: the plinth 7.6 m and the temple's plan (50 x 33 m: porch, mandapa 19 m square, antarala, the vimana's 16 m
#   shrine), the storeys' heights (sized to the 32.6 m top), the Nandi mandapa (10 m) and the bridges, the pillars (17 m)
#   and the elephants' places, the galleries' depth (6 m) and bays, the Lankeshvara's plan, the hill's slope (15 m at the
#   front to 33 m at the back), the screen (9.5 m) and the gopura.
# NOT BUILT: the panels one by one (Ravana shaking Kailash; the Ramayana and Mahabharata friezes: a pattern), the river
#   goddesses' figures, the fallen bridges to the side shrines, the third storey of the side arcades.
# Plan data (c) OpenStreetMap contributors, ODbL 1.0.
# Frame: +x east (the vimana; the hill rises that way), the entrance on the west (-x), +z south, y 0 the court's floor.
#     python3 code/tools/archgen/kailasa.py
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, tiles
from geom import area2
from stairs import top_flight
import dravida as dv

NAME = "kailasa"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
def boxr(name, x0, z0, x1, z1, y0, y1, about=None, **kw):
    """a box over the rectangle (x0, z0)-(x1, z1) from y0 to y1"""
    return A(name, box(x1 - x0, z1 - z0, y1 - y0, [P_((x0 + x1) / 2, y0, (z0 + z1) / 2)], **kw), about=about)
def ring(name, x0, z0, x1, z1, out, y0, y1, about=None, **kw):
    """a moulding round a block (x0, z0)-(x1, z1), standing `out` from its faces from y0 to y1: four boxes, not a slab
    through it (a slab's underside inside the rock would read as a room's ceiling to the walk)"""
    w, l, h = x1 - x0, z1 - z0 + 2 * out, y1 - y0
    A(name, box(w, out, h, [P_((x0 + x1) / 2, y0, z0 - out / 2), P_((x0 + x1) / 2, y0, z1 + out / 2)], **kw), about=about)
    A(name + " ends", box(out, l, h, [P_(x0 - out / 2, y0, (z0 + z1) / 2), P_(x1 + out / 2, y0, (z0 + z1) / 2)], **kw))
    return [name, name + " ends"]
G = {k: [] for k in ("rock", "cliff", "cliff2", "carved", "relief", "niches", "panel", "panelL", "jali", "web", "plain", "dark", "floor", "beast")}   # names by finish


def near(u, us, d=1.2):
    """(a pilaster's u within d of a niche's middle: left out, the niche has its own)"""
    return any(abs(u - v) < d for v in us)


def koshtha(name, places, w, h, big=False, about=None):
    """DEVA-KOSHTHAS at `places` (the foot's middle on a wall's face, local +z out): a rectangular panel with a god in it
    (the finish draws the figure: group "panel"), a pilaster either side and a small kudu over it"""
    A(name, box(w, .16, h, [dv.off(p, 0, 0, .06) for p in places]), about=about)
    A(name + " pilasters", box(.28, .22, h + .35, [dv.off(p, sx * (w / 2 + .18), -.1, .11) for p in places for sx in (-1, 1)]))
    A(name + " lintels", box(w + .8, .3, .22, [dv.off(p, 0, h + .25, .15) for p in places]))
    G["panelL" if big else "panel"].append(name); G["carved"] += [name + " pilasters", name + " lintels"]
    G["carved"] += dv.kudu(A, name + " kudus", [dv.off(p, 0, h + .47, .02) for p in places], w * .75, w * .8, t=.18, hollow=False)

# ---------------------------------------------------------------- NUMBERS
CX, CZ = 42.0, 23.0                  # the court's half sizes (84 x 46: OSM 84.6 x 45.6, Wikipedia 82 x 46)
SX = -51.0                           # the screen of rock's west face (9 m thick)
BN, BS, BE = -39.0, 30.0, 51.0       # the rock band's outer lines (cut chambers inside them): north, south, east
G0, G1 = 5.5, 7.0                    # the ground galleries' ceiling, the upper level's floor
G2 = 13.0                            # the upper chambers' ceiling: above it the rock in its beds
PH = 7.6                             # the temple's plinth (the lower, solid storey)
TX0, TX1, TZ = -17.0, 33.0, 16.5     # the main temple's plinth
NX0, NX1, NZ = -33.0, -23.0, 5.0     # the Nandi mandapa's plinth
GX0, GX1, GZ = -53.5, -40.5, 7.0     # the gopura's block


def hp(x):
    """the hill's height over the court along x: 15 m at the front, 33 m at the back wall, rising gently beyond"""
    return 15.0 + 18.0 * min(1.0, max(0.0, (x - SX) / (BE - SX))) + .05 * max(0.0, x - BE)


# ---------------------------------------------------------------- THE HILL (terrain) AND THE COURT'S FLOOR
CELL, OX, OZ = 3.0, -90.0, -78.0
NXp, NZp = 63, 49
def fall(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
rows = []
for j in range(NZp):
    z = OZ + j * CELL; row = []
    for i in range(NXp):
        x = OX + i * CELL
        if SX < x < BE and BN < z < BS: row.append("-"); continue
        d = max(0.0, max(SX - x, x - BE, BN - z, z - BS))           # how far out from the cut
        wob = min(1.0, d / 9.0) * (1.3 * math.sin(z * .11 + 1.0) * math.cos(x * .07) + .8 * math.sin(x * .19 + z * .05))
        if x <= SX and BN < z < BS: h = 0.0                       # the approach before the screen, level with the court
        elif x <= SX:                                             # the hill's flanks north and south of the screen, down to the plain
            f = max(0.0, min(1.0, (x - (SX - 36.0)) / 36.0))
            h = hp(SX) * f * f * (3 - 2 * f) + (wob if f > 0 else 0.0)
        else: h = hp(x) + wob
        # (round the cut the hill comes down to the plain on every side -- quicker toward the front, so from outside the
        #  vimana's crown shows over the hill's western half)
        reach = 22.0 + 14.0 * fall((x - SX) / (BE - SX))
        if x > BE: h *= fall(1 - (x - BE) / 40.0)
        if z < BN: h *= fall(1 - (BN - z) / reach)
        if z > BS: h *= fall(1 - (z - BS) / min(reach, 34.0))
        row.append(str(int(round(max(0.0, h) * 10))))
    rows.append(" ".join(row))
A("court floor", box(BE - SX, BS - BN, 1.0, [P_((SX + BE) / 2, -1.0, (BN + BS) / 2)], walked=True), about="the floor of the court, cut level in the rock")
A("hill", {"type": "terrain", "origin": [OX, OZ], "cell": CELL, "scale": .1, "base": -.5, "bottom": False, "walked": True, "heights": rows},
  about="the BASALT HILLSIDE of the Ellora scarp the temple was cut from: 15 m over the court at the front, 33 m at the back wall; "
        "its flanks north and south of the screen come down to the plain, the way up to the classic view from the rim")
G["rock"] += ["hill"]; G["floor"] += ["court floor"]

# ---------------------------------------------------------------- THE ROCK ROUND THE COURT: CHAMBERS CUT IN IT
REG = [(SX, BN, BE, -CZ), (SX, CZ, BE, BS), (CX, -CZ, BE, CZ)]       # north, south, east bands
GN = (-20.0, -29.0, CX, -CZ)          # the north gallery
GS = (-36.0, CZ, CX, 29.0)            # the south gallery
GE = (CX, -29.0, 48.0, 29.0)          # the east (back) gallery
RG = (-34.0, -30.0, -22.0, -CZ)       # the river goddesses' shrine
LSL = (-12.8, -31.5, -1.1, -29.0)     # the Lankeshvara's stair, cut behind the north gallery
LH = (-1.1, -37.0, 30.0, -CZ)         # the LANKESHVARA, over the north gallery
ESL = (48.0, 11.1, 50.5, 23.0)        # the stair to the back gallery's upper storey
EU = (CX, -20.0, 48.0, 20.0)          # the back gallery's upper storey
LEVELS = [(0.0, G0, [GN, GS, GE, RG, LSL, ESL]), (G0, G1, [RG, LSL, ESL]), (G1, G2, [LH, LSL, EU, (48.0, 8.0, 50.5, 23.0)])]
k = 0
for y0, y1, holes in LEVELS:
    for reg in REG:
        for (x0, z0, x1, z1) in tiles(*reg, holes):
            k += 1
            boxr(f"rock {k}", x0, z0, x1, z1, y0, y1, **({"walked": True} if y1 == G1 else {}),
                 about="the ROCK left round the court: the galleries, shrines and stairs cut into it, their floors and ceilings its beds" if k == 1 else None)
            G["cliff"].append(f"rock {k}")

# the rock above the chambers, in its BEDS: each a U round the court, 3 m deep, its face ragged and stepping back as it
# rises, ending westward where the hill falls below it -- the ledges of the Deccan lava flows the pit's walls show
R = random.Random(16)
CAVES = []
BEDS = [(G2, 16.0), (16.0, 19.0), (19.0, 22.0), (22.0, 25.0), (25.0, 28.0), (28.0, 31.0)]
SL = 18.0 / (BE - SX)                                       # (the hill's rise a metre eastward over the court)
xat = lambda y: SX + (y - 15.0) / SL                        # (where the hill's top comes to height y)


def edge(xa, xb, zs_, jit, caves=(), y0=0.0, y1=0.0):
    """a bed's ragged face along the court's north (zs_ -1) or south (+1) side from xa to xb, west to east; `caves`
    (a, b) cut 2.2 m in as notches -- each a cave's mouth"""
    xs_ = [xa]; xx = xa + 2.2 + R.random() * 1.6
    while xx < xb - 1.2: xs_.append(xx); xx += 2.2 + R.random() * 1.6
    xs_.append(xb)
    pts = [[x, zs_ * (CZ + jit())] for x in xs_ if not any(c0 - .6 < x < c1 + .6 for c0, c1 in caves)]
    for c0, c1 in caves:
        k_ = next((i for i, q in enumerate(pts) if q[0] > c0), len(pts))
        jn = jit()
        pts[k_:k_] = [[c0, -CZ - jn], [c0, -CZ - 2.2], [c1, -CZ - 2.2], [c1, -CZ - jn]]
        CAVES.append(((c0 + c1) / 2, y0, -CZ - 2.15, c1 - c0, y1 - y0))
    return pts


def bed_plans(xa, xb, jit, caves, y0, y1):
    """the plan(s) of a bed's rock from xa to xb: a U round the court's east end if it reaches BE, else a strip on
    either side (points relative to xa)"""
    if xb >= BE:
        south = edge(xa, CX, 1, jit)
        north = edge(xa, CX, -1, jit, caves, y0, y1)
        east = []
        zz = CZ - 2.0
        while zz > -CZ + 1.0: east.append([CX + jit(), zz]); zz -= 2.2 + R.random() * 1.6
        plans = [[[xa, BN], [BE, BN], [BE, BS], [xa, BS]] + south + east + list(reversed(north))]
    else:
        plans = [[[xa, BN], [xb, BN]] + list(reversed(edge(xa, xb, -1, jit, caves, y0, y1))),
                 [[xa, BS], [xb, BS]] + list(reversed(edge(xa, xb, 1, jit)))]
    out = []
    for pts in plans:
        pts = [[r4(x - xa), r4(z)] for x, z in pts]
        if area2(pts) > 0: pts.reverse()
        out.append(pts)
    return out


for kb, (y0, y1) in enumerate(BEDS):
    last = kb == len(BEDS) - 1
    rec = .08 + .05 * kb                                     # (a near-vertical cliff: each bed only a hand's breadth back)
    jit = lambda: rec + .08 + R.random() * .25
    caves = {1: [(-26.0, -22.0), (19.0, 23.0)], 2: [(-5.0, -1.0)]}.get(kb, [])   # (cave mouths cut into the upper north wall)
    xa, xb = max(SX, xat(y0)), (BE if last else max(SX, xat(y1)))
    # where the hill's top falls through the bed, westward, its rock follows the hill's slope (a ramp, not a step); east
    # of that it is whole, its top flat (the top bed: the hill's slope all the way)
    pieces = ([("slope", xa, xb)] if xb > xa + .5 else []) + ([] if last else [("flat", xb, BE)])
    for kind, a_, b_ in pieces:
        cv = [c for c in caves if a_ + 1.5 < c[0] and c[1] < min(b_, CX) - 1.5]
        caves = [c for c in caves if c not in cv]
        for i, pts in enumerate(bed_plans(a_, b_, jit, cv, y0, y1)):
            nm = f"bed {kb + 1}" + ("" if kind == "flat" else " slope") + (f" {'north' if i == 0 else 'south'}" if b_ < BE else "")
            d = {"type": "prism", "plan": {"points": pts}, "at": [P_(a_, y0, 0)]}
            if kind == "flat": d.update({"height": r4(y1 - y0), "flatRoof": True})
            else: d.update({"height": r4(hp(a_) + .1 - y0), "slope": [r4(SL), 0]})
            A(nm, d, about="the rock over the chambers in its BEDS, each a ledge of the lava flows; westward the hill's slope cuts down through them" if kb == 0 and i == 0 and kind == pieces[0][0] else None)
            G["cliff" if kb % 2 == 0 else "cliff2"].append(nm)
A("cave mouths", box(4.0, .12, 2.6, [P_(x, y, z) for x, y, z, w, h in CAVES]), about="the dark mouths of caves cut high in the north wall")
G["dark"].append("cave mouths")

# ---------------------------------------------------------------- THE GALLERIES, THE LANKESHVARA, THE RIVER GODDESSES
def row(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)]
gp = [P_(x, 0, -CZ - .55) for x in row(GN[0] + .7, CX - .6, 18)] + [P_(x, 0, CZ + .55) for x in row(GS[0] + .7, CX - .6, 22)] + \
     [P_(CX + .55, 0, z) for z in row(-CZ + 3.2, CZ - 3.2, 13)]
G["plain"] += dv.pillar(A, "gallery pillars", gp, G0, 1.1, lite=True, about="the GALLERIES (the cloisters) cut into the pit's walls on three sides: their massive square pillars with cushion capitals")
# the panels of the gods on the galleries' back walls, one to a bay
pan = [P_(x, 0, -29.0 + .08) for x in row(GN[0] + 2.4, CX - 2.0, 14) if not LSL[0] - 1.6 < x < LSL[2] + 1.6] + [P_(x, 0, 29.0 - .08, math.pi) for x in row(GS[0] + 2.4, CX - 2.0, 17)] + \
      [P_(48.0 - .08, 0, z, -Q) for z in row(-CZ + 2.0, CZ - 2.0, 10) if z < ESL[1] - 1.6]
A("gallery panels", box(3.0, .16, 4.3, pan), about="the great PANELS of the galleries' back walls: Shiva's and Vishnu's stories, a god to a bay")
G["panelL"].append("gallery panels")
# the back gallery's upper storey: its pillars, its parapet, the stair up to it
eu = [P_(CX + .55, G1, z) for z in row(EU[1] + .8, EU[3] - .8, 12)]
G["plain"] += dv.pillar(A, "upper gallery pillars", eu, G2 - G1, 1.0, lite=True, about="the back gallery's upper storey")
boxr("upper gallery parapet", CX, EU[1], CX + .45, EU[3], G1, G1 + 1.0); G["carved"].append("upper gallery parapet")
fl, L = top_flight(49.25, ESL[1], "-z", 0.0, G1, ESL[2] - ESL[0], run=.27, about="the stair cut in the rock up to the back gallery's upper storey")
fl["railing"] = False
A("upper gallery stair", fl); G["plain"].append("upper gallery stair")
# the LANKESHVARA: a pillared hall over the north gallery, open to the court behind its parapet, its stair in the rock
lp = [P_(x, G1, z) for x in row(LH[0] + 1.6, LH[2] - 1.6, 9) for z in (-CZ - .55, -28.0, -32.5)]
G["plain"] += dv.pillar(A, "lankeshvara pillars", lp, G2 - G1, 1.0, lite=True, about="the LANKESHVARA, the great hall high in the north rock: its pillars in rows of nine")
boxr("lankeshvara parapet", LH[0], -CZ - .45, LH[2], -CZ, G1, G1 + 1.0); G["carved"].append("lankeshvara parapet")
A("lankeshvara panels", box(3.0, .16, 4.2, [P_(x, G1 + .8, LH[1] + .08) for x in row(LH[0] + 2.5, LH[2] - 2.5, 7)]))
A("lankeshvara shrine", box(4.0, 3.0, 4.6, [P_(14.5, G1, LH[1] + 1.5)]), about="its shrine cell at the back")
A("lankeshvara shrine door", box(1.6, .1, 2.8, [P_(14.5, G1, LH[1] + 3.0)]))
G["panelL"].append("lankeshvara panels"); G["carved"].append("lankeshvara shrine"); G["dark"].append("lankeshvara shrine door")
fl, L = top_flight(LSL[2], (LSL[1] + LSL[3]) / 2, "+x", 0.0, G1, LSL[3] - LSL[1], run=.27, about="the stair cut in the rock behind the north gallery up to the Lankeshvara")
fl["railing"] = False
A("lankeshvara stair", fl); G["plain"].append("lankeshvara stair")
# the RIVER GODDESSES' shrine: a pillared porch on a podium, Ganga, Yamuna and Saraswati in the niches at its back
boxr("river shrine podium", RG[0], RG[1], RG[2], RG[3], 0.0, 1.2, walked=True, about="the shrine of the RIVER GODDESSES in the north wall, on its podium")
G["plain"].append("river shrine podium")
fl, L = top_flight(-28.0, RG[3], "-z", 0.0, 1.2, 3.0, run=.3)
fl["railing"] = False
A("river shrine steps", fl); G["plain"].append("river shrine steps")
G["plain"] += dv.pillar(A, "river shrine pillars", [P_(x, 1.2, -CZ - .55) for x in (-33.2, -31.0, -25.0, -22.8)], G1 - 1.2, .9)
A("river goddesses", box(3.0, .2, 4.2, [P_(x, 1.6, RG[1] + .1) for x in (-31.6, -28.0, -24.4)]), about="the three river goddesses in their niches")
G["panelL"].append("river goddesses")

# ---------------------------------------------------------------- THE SCREEN OF ROCK AND THE GOPURA
for s in (-1, 1):
    nm = "north" if s < 0 else "south"
    boxr(f"screen {nm}", SX, -CZ if s < 0 else GZ, -CX, -GZ if s < 0 else CZ, 0.0, 9.5,
         about="the SCREEN of rock left standing across the front, its outer face carved with gods in their niches" if s < 0 else None)
    G["carved"].append(f"screen {nm}")
A("screen coping", box(9.4, 2 * CZ, .6, [P_((SX + -CX) / 2, 9.5, 0)])); G["carved"].append("screen coping")
# its west face in two tiers of plain dressed rock: a base moulding, a string course, a few god-niches between pilasters
A("screen base", box(.45, CZ - GZ, .8, [P_(SX - .2, 0, s * (CZ + GZ) / 2) for s in (-1, 1)]), about="the screen's west face: two tiers over a base moulding")
A("screen string", box(.3, CZ - GZ, .3, [P_(SX - .15, 4.75, s * (CZ + GZ) / 2) for s in (-1, 1)]))
G["carved"] += ["screen base", "screen string"]
koshtha("screen niches", [P_(SX, y_, s * z_, -Q) for s in (-1, 1) for z_ in (10.8, 15.6, 20.4) for y_ in (1.1, 5.35)], 1.8, 2.65,
        about="the gods in their niches (deva-koshthas) on the screen, between pilasters, a kudu over each")
# the gopura: the lower storey with the passage, the upper with its room over it, the barrel crown
GP = 2.2                                                   # the passage's half width
for s in (-1, 1):
    boxr(f"gopura {'north' if s < 0 else 'south'} pier", GX0, -GZ if s < 0 else GP, GX1, -GP if s < 0 else GZ, 0.0, PH - .6,
         walked=False, about="the GOPURA: its lower storey, the passage through it guarded by the door-keepers" if s < 0 else None)
    G["carved"].append(f"gopura {'north' if s < 0 else 'south'} pier")
boxr("gopura lintel", GX0, -GP, GX1, GP, 5.2, PH - .6); G["carved"].append("gopura lintel")
boxr("gopura floor", GX0, -GZ, GX1, GZ, PH - .6, PH, walked=True); G["carved"].append("gopura floor")
koshtha("gopura guardians", [P_(GX0, .8, s * 4.0, -Q) for s in (-1, 1)] + [P_(GX1, .8, s * 4.0, Q) for s in (-1, 1)], 1.8, 2.65,
        about="the door-keepers (dvarapalas) beside the passage, west and east")
A("gopura base", box(.45, GZ - GP, .7, [P_(GX0 - .2, 0, s * (GZ + GP) / 2) for s in (-1, 1)]))
G["carved"].append("gopura base")
UT, UH = .8, 4.0                                           # the upper storey's walls
for nm, (x0, z0, x1, z1) in {"west": (GX0, -GZ, GX0 + UT, GZ), "north": (GX0 + UT, -GZ, GX1 - UT, -GZ + UT), "south": (GX0 + UT, GZ - UT, GX1 - UT, GZ),
                             "east n": (GX1 - UT, -GZ, GX1, -1.3), "east s": (GX1 - UT, 1.3, GX1, GZ)}.items():
    boxr(f"gopura upper {nm}", x0, z0, x1, z1, PH, PH + UH); G["carved"].append(f"gopura upper {nm}")
boxr("gopura upper lintel", GX1 - UT, -1.3, GX1, 1.3, PH + 2.8, PH + UH); G["carved"].append("gopura upper lintel")
G["carved"] += dv.pilasters(A, "gopura pilasters", (GX0 + GX1) / 2, 0.0, GX1 - GX0, 2 * GZ, PH, UH, every=2.2, skip=lambda side, u: (side == 2 and abs(u) < 2.0) or (side == 3 and near(u, (-4.4, 0.0, 4.4))))
koshtha("gopura niches", [P_(GX0, PH + .6, z_, -Q) for z_ in (-4.4, 0.0, 4.4)], 1.8, 2.65, about="the upper storey's bays: gods in niches between the pilasters")
boxr("gopura roof", GX0 - .4, -GZ - .4, GX1 + .4, GZ + .4, PH + UH, PH + UH + .7); G["carved"].append("gopura roof")
yt, hn = dv.hara(A, "gopura hara", (GX0 + GX1) / 2, PH + UH + .7, 0.0, GX1 - GX0, 2 * GZ, 1.3)
G["carved"] += hn
yg, sn = dv.shala(A, "gopura crown", [P_((GX0 + GX1) / 2, PH + UH + .7, 0.0, Q)], 8.4, 4.2, 1.6, pots=5, about="its barrel-roofed crown, the shala, a kudu at each end")
G["carved"] += sn

# ---------------------------------------------------------------- THE COURT: DHVAJASTAMBHAS AND ELEPHANTS
DZ, DX = 12.5, -28.0
for s in (-1, 1):
    nm = "north" if s < 0 else "south"
    A(f"dhvajastambha {nm} base", box(3.0, 3.0, 1.6, [P_(DX, 0, s * DZ)]), about="the two DHVAJASTAMBHAS, the pillars of the standard, 17 m, carved all over; Shiva's trident once on their tops" if s < 0 else None)
    A(f"dhvajastambha {nm} foot", box(1.7, 1.7, 3.4, [P_(DX, 1.6, s * DZ)]))
    A(f"dhvajastambha {nm}", {"type": "prism", "plan": {"sides": 8, "radius": .8}, "height": 9.4, "at": [P_(DX, 5.0, s * DZ, math.pi / 8)]})
    A(f"dhvajastambha {nm} bands", box(1.65, 1.65, .5, [P_(DX, y_, s * DZ, math.pi / 4 * (i % 2) / 2) for i, y_ in enumerate((5.0, 8.0, 11.2, 14.0))]))
    A(f"dhvajastambha {nm} capital", {"type": "loft", "axis": "y", "sides": 12, "at": [P_(DX, 14.4, s * DZ)],
                                      "sections": [{"s": 0, "a": .72, "b": .72}, {"s": .5, "a": 1.15, "b": 1.15}, {"s": 1.0, "a": .9, "b": .9}, {"s": 1.15, "a": .55, "b": .55},
                                                   {"s": 1.4, "a": .55, "b": .55}]})
    A(f"dhvajastambha {nm} abacus", box(1.9, 1.9, .5, [P_(DX, 15.8, s * DZ)]))
    A(f"dhvajastambha {nm} trident", {"type": "column", "radius": .22, "height": 1.0, "sides": 8, "taper": .4, "at": [P_(DX, 16.3, s * DZ)]})
    G["carved"] += [f"dhvajastambha {nm}", f"dhvajastambha {nm} capital", f"dhvajastambha {nm} abacus", f"dhvajastambha {nm} trident", f"dhvajastambha {nm} bands"]
    G["relief"] += [f"dhvajastambha {nm} base", f"dhvajastambha {nm} foot"]
A("court elephant bases", box(5.6, 3.0, .5, [P_(-37.0, 0, s * DZ) for s in (-1, 1)]))
G["plain"].append("court elephant bases")
G["beast"] += dv.elephant(A, "court elephant", [P_(-36.4, .5, s * DZ, math.pi) for s in (-1, 1)], 3.0,
                          about="the two life-size ELEPHANTS in the court, facing the gate (their trunks broken today)")

# ---------------------------------------------------------------- THE NANDI MANDAPA AND THE BRIDGES
NC = (NX0 + NX1) / 2
boxr("nandi plinth", NX0, -NZ, NX1, NZ, 1.4, PH, walked=True, about="the NANDI MANDAPA: its solid lower storey, carved as the main temple's is")
G["relief"].append("nandi plinth")
nb = dv.adhishthana(A, "nandi base", NC, 0.0, 0.0, NX1 - NX0, 2 * NZ, 1.4)
for n_ in nb: D.build.remove(n_)
D.build[D.build.index("nandi plinth"):D.build.index("nandi plinth")] = nb
G["carved"] += nb
G["carved"] += ring("nandi plinth cornice", NX0, -NZ, NX1, NZ, .45, PH - .55, PH)
NW, NT, NH = 8.6, .7, 5.4
n0, n1 = NC - NW / 2, NC + NW / 2
for nm, (x0, z0, x1, z1) in {"north": (n0, -NW / 2, n1, -NW / 2 + NT), "south": (n0, NW / 2 - NT, n1, NW / 2),
                             "west n": (n0, -NW / 2 + NT, n0 + NT, -1.2), "west s": (n0, 1.2, n0 + NT, NW / 2 - NT),
                             "east n": (n1 - NT, -NW / 2 + NT, n1, -1.2), "east s": (n1 - NT, 1.2, n1, NW / 2 - NT)}.items():
    boxr(f"nandi shrine {nm}", x0, z0, x1, z1, PH, PH + NH, about="its shrine, Nandi inside facing the linga, doors to both bridges" if nm == "north" else None)
    G["niches"].append(f"nandi shrine {nm}")
A("nandi lintels", box(NT, 2.4, NH - 3.4, [P_(n0 + NT / 2, PH + 3.4, 0), P_(n1 - NT / 2, PH + 3.4, 0)])); G["carved"].append("nandi lintels")
A("nandi windows", box(2.0, .1, 2.4, [P_(NC + dx, PH + 1.2, s * (NW / 2 + .03)) for dx in (-1.8, 1.8) for s in (-1, 1)]), about="the latticed windows north and south")
G["jali"].append("nandi windows")
G["carved"] += dv.pilasters(A, "nandi pilasters", NC, 0.0, NW, NW, PH, NH, every=2.0, skip=lambda side, u: side >= 2 and abs(u) < 1.6)
boxr("nandi roof", n0 - .5, -NW / 2 - .5, n1 + .5, NW / 2 + .5, PH + NH, PH + NH + .7); G["carved"].append("nandi roof")
yt, hn = dv.hara(A, "nandi hara", NC, PH + NH + .7, 0.0, NW + 1.0, NW + 1.0, 1.2)
G["carved"] += hn
G["beast"] += dv.nandi(A, "nandi", [P_(NC - .6, PH, 0)], 2.6, about="NANDI, Shiva's bull, lying facing the shrine")
for nm, (x0, x1) in {"gopura bridge": (GX1, NX0), "nandi bridge": (NX1, TX0)}.items():
    boxr(nm, x0, -1.6, x1, 1.6, PH - 1.1, PH, walked=True,
         about="the rock BRIDGES: from the gopura's upper storey to the Nandi mandapa, and from it to the temple's porch -- the court passes under them" if nm == "gopura bridge" else None)
    A(f"{nm} parapets", box(x1 - x0, .35, .9, [P_((x0 + x1) / 2, PH, s * 1.425) for s in (-1, 1)]))
    G["carved"] += [nm, f"{nm} parapets"]

# ---------------------------------------------------------------- THE PLINTH: THE ELEPHANTS AND LIONS THAT CARRY IT
TC = (TX0 + TX1) / 2
boxr("plinth", TX0, -TZ, TX1, TZ, 0.0, PH, walked=True,
     about="the PLINTH, the temple's solid lower storey, 7.6 m: the frieze of elephants and lions that seem to carry the whole temple, the epics' panels over them")
G["relief"].append("plinth")
A("plinth foot", box(TX1 - TX0 + .7, .35, .45, [P_(TC, 0, s * (TZ + .175)) for s in (-1, 1)]))       # (a ring round the plinth, not a slab under it:
A("plinth foot ends", box(.35, 2 * TZ, .45, [P_(x, 0, 0) for x in (TX0 - .175, TX1 + .175)]))  #  its top would read as a floor under the rock)
G["carved"] += ["plinth foot", "plinth foot ends"]
G["carved"] += ring("frieze cornice", TX0, -TZ, TX1, TZ, .9, 3.65, 4.15, cantilever=1.0)
G["carved"] += ring("plinth string", TX0, -TZ, TX1, TZ, .3, 5.6, 5.85)
G["carved"] += ring("plinth cornice", TX0, -TZ, TX1, TZ, .55, PH - .55, PH, walked=True)
SE = 2.85                                    # the elephants' shoulder
el, li = [], []
xs = row(-.8, TX1 - 1.8, 10)
for x in xs: el += [P_(x, 0, -TZ, Q), P_(x, 0, TZ, -Q)]
for a, b in zip(xs, xs[1:]): li += [P_((a + b) / 2, 0, -TZ, Q), P_((a + b) / 2, 0, TZ, -Q)]
zs = row(-TZ + 1.8, TZ - 1.8, 9)
for z in zs: el.append(P_(TX1, 0, z, 0))
for a, b in zip(zs, zs[1:]): li.append(P_(TX1, 0, (a + b) / 2, 0))
for s in (-1, 1):
    for z in (6.4, 10.0, 13.6): el.append(P_(TX0, 0, s * z, math.pi))
    for z in (8.2, 11.8): li.append(P_(TX0, 0, s * z, math.pi))
G["beast"] += dv.elephant(A, "frieze elephant", el, SE, half=True, lite=True, about="the ELEPHANTS of the plinth's frieze, standing out of the rock as if bearing the temple up")
G["beast"].remove("frieze elephant webs"); G["web"].append("frieze elephant webs")
G["beast"] += dv.lion(A, "frieze lion", li, 2.2, lite=True, about="the LIONS (vyalas) between them")
# the stairs up the plinth's flanks, north and south, to the terrace
for s in (-1, 1):
    nm = "north" if s < 0 else "south"
    zc = s * (TZ + .35 + 1.1)
    fl, L = top_flight(-4.6, zc, "+x", 0.0, PH, 2.2, run=.28)
    fl["railing"] = False
    A(f"{nm} stair", fl, about="the STAIRS up the plinth's flanks to the terrace round the temple" if s < 0 else None)
    boxr(f"{nm} stair landing", -4.6, min(zc - 1.1, zc + 1.1), -2.4, max(zc - 1.1, zc + 1.1), 0.0, PH, walked=True)
    zo = s * (TZ + .35 + 2.2 + .2)                       # its outer parapet: a sloped slab of rock, solid to the ground
    A(f"{nm} stair parapet", {"type": "prism", "plan": {"rect": [r4(L), .4]}, "height": r4(PH / 2 + 1.0), "slope": [r4(PH / L), 0],
                              "at": [P_(-4.6 - L / 2, 0, zo)]})
    A(f"{nm} landing parapet", box(2.2, .4, PH + 1.0, [P_(-3.5, 0, zo)]))
    G["plain"] += [f"{nm} stair"]; G["carved"] += [f"{nm} stair landing", f"{nm} stair parapet", f"{nm} landing parapet"]

# ---------------------------------------------------------------- THE TEMPLE ON THE PLINTH: PORCH, MANDAPA, ANTARALA, SHRINE
Y = PH
MX0, MX1, MZ, MT, MH = -12.5, 6.5, 9.5, 1.2, 6.4       # the mandapa: its walls' outer lines, thickness, height
MC = (MX0 + MX1) / 2
# the west porch, open, on four pillars
G["plain"] += dv.pillar(A, "porch pillars", [P_(x, Y, z) for x in (-16.3, -13.6) for z in (-3.6, 3.6)], 5.2, 1.0, about="the west PORCH, open on its pillars")
boxr("porch roof", -17.0, -4.6, MX0, 4.6, Y + 5.2, Y + 5.9); G["carved"].append("porch roof")
# the mandapa's walls, doors W, N, S (to the porches) and E (to the antarala)
DW, DH = 2.6, 4.2
walls = {"west n": (MX0, -MZ, MX0 + MT, -DW / 2), "west s": (MX0, DW / 2, MX0 + MT, MZ), "east n": (MX1 - MT, -MZ, MX1, -DW / 2), "east s": (MX1 - MT, DW / 2, MX1, MZ),
         "north w": (MX0 + MT, -MZ, -3.0 - DW / 2, -MZ + MT), "north e": (-3.0 + DW / 2, -MZ, MX1 - MT, -MZ + MT),
         "south w": (MX0 + MT, MZ - MT, -3.0 - DW / 2, MZ), "south e": (-3.0 + DW / 2, MZ - MT, MX1 - MT, MZ)}
for k_, (nm, (x0, z0, x1, z1)) in enumerate(walls.items()):
    boxr(f"mandapa {nm}", x0, z0, x1, z1, Y, Y + MH, about="the MANDAPA, the hall of sixteen pillars, its walls carved with gods in niches between pilasters" if k_ == 0 else None)
    G["niches"].append(f"mandapa {nm}")
A("mandapa lintels", box(MT, DW, MH - DH, [P_(MX0 + MT / 2, Y + DH, 0), P_(MX1 - MT / 2, Y + DH, 0)]))
A("mandapa side lintels", box(DW, MT, MH - DH, [P_(-3.0, Y + DH, s * (MZ - MT / 2)) for s in (-1, 1)]))
G["carved"] += ["mandapa lintels", "mandapa side lintels"]
G["carved"] += dv.pilasters(A, "mandapa pilasters", MC, 0.0, MX1 - MX0, 2 * MZ, Y, MH, every=2.3,
                            skip=lambda side, u: abs(u) < 2.2 or (side == 2 and abs(u) < 4.5) or near(abs(u), (7.0 if side == 2 else 7.3,)))
koshtha("mandapa niches", [P_(x, Y + 1.0, s * MZ, 0 if s > 0 else math.pi) for s in (-1, 1) for x in (MX0 + 2.2, MX1 - 2.2)] +
        [P_(MX1, Y + 1.0, s * 7.0, Q) for s in (-1, 1)], 1.8, 2.65, about="the gods in their niches on the mandapa's walls")
mp = [P_(x, Y, z) for x in (MC - 6.0, MC - 2.0, MC + 2.0, MC + 6.0) for z in (-6.0, -2.0, 2.0, 6.0)]
G["plain"] += dv.pillar(A, "mandapa pillars", mp, MH, 1.05, octagonal=True, about="its SIXTEEN PILLARS, four by four")
boxr("mandapa roof", MX0 - .3, -MZ - .3, MX1 + .3, MZ + .3, Y + MH, Y + MH + .8); G["carved"].append("mandapa roof")
boxr("mandapa kapota", MX0 - .9, -MZ - .9, MX1 + .9, MZ + .9, Y + MH + .8, Y + MH + 1.3, cantilever=1.0); G["carved"].append("mandapa kapota")
YR = Y + MH + 1.3
yt, hn = dv.hara(A, "mandapa hara", MC, YR, 0.0, MX1 - MX0 + 1.8, 2 * MZ + 1.8, 1.4, about="the parapet of little shrines along the mandapa's roof")
G["carved"] += hn
A("roof lotus", {"type": "column", "radius": 2.5, "height": .2, "sides": 16, "at": [P_(MC, YR, 0)]}, about="the great lotus carved on the mandapa's roof, four lions round it")
A("roof lotus heart", {"type": "column", "radius": 1.3, "height": .42, "sides": 16, "taper": .85, "at": [P_(MC, YR, 0)]})
A("ceiling lotus", {"type": "column", "radius": 1.7, "height": .12, "sides": 16, "at": [P_(MC, Y + MH - .12, 0)]}, about="the lotus carved on the mandapa's ceiling")
G["carved"] += ["roof lotus", "roof lotus heart", "ceiling lotus"]
G["beast"] += dv.lion(A, "roof lion", [P_(MC + 3.4 * math.cos(a), YR, 3.4 * math.sin(a), -a) for a in (Q / 2, 3 * Q / 2, 5 * Q / 2, 7 * Q / 2)], 1.7)
# the side porches, north and south, on two pillars each
for s in (-1, 1):
    nm = "north" if s < 0 else "south"
    G["plain"] += dv.pillar(A, f"{nm} porch pillars", [P_(-3.0 + d, Y, s * (MZ + 3.0)) for d in (-2.2, 2.2)], 5.2, .95)
    boxr(f"{nm} porch roof", -6.0, min(s * MZ, s * (MZ + 3.8)), 0.0, max(s * MZ, s * (MZ + 3.8)), Y + 5.2, Y + 5.9)
    G["carved"].append(f"{nm} porch roof")
# the antarala, the passage to the shrine
AX0, AX1, AZ = MX1, 10.5, 4.0
for s in (-1, 1):
    boxr(f"antarala {'north' if s < 0 else 'south'}", AX0, -AZ if s < 0 else 1.3, AX1, -1.3 if s < 0 else AZ, Y, Y + MH + .8)
    G["niches"].append(f"antarala {'north' if s < 0 else 'south'}")
boxr("antarala roof", AX0, -1.3, AX1, 1.3, Y + 4.2, Y + MH + .8); G["carved"].append("antarala roof")
# the shrine (garbhagriha): its walls round the linga, the vimana over it
VX0, VX1, VZ = 10.5, 26.5, 8.0
VC = (VX0 + VX1) / 2; VH = 8.0
S0, S1 = VC - 3.0, VC + 3.0                              # the sanctum, 6 m square
for nm, (x0, z0, x1, z1) in {"north": (VX0, -VZ, VX1, -3.0), "south": (VX0, 3.0, VX1, VZ), "east": (S1, -3.0, VX1, 3.0),
                             "west n": (VX0, -3.0, S0, -1.3), "west s": (VX0, 1.3, S0, 3.0)}.items():
    boxr(f"shrine {nm}", x0, z0, x1, z1, Y, Y + VH, about="the SHRINE's walls, gods in niches on every face, the linga within" if nm == "north" else None)
    G["niches"].append(f"shrine {nm}")
boxr("shrine lintel", VX0, -1.3, S0, 1.3, Y + 4.2, Y + VH); G["carved"].append("shrine lintel")
boxr("sanctum ceiling", S0, -3.0, S1, 3.0, Y + 6.2, Y + VH); G["carved"].append("sanctum ceiling")
G["carved"] += dv.pilasters(A, "shrine pilasters", VC, 0.0, VX1 - VX0, 2 * VZ, Y, VH, every=2.6, skip=lambda side, u: (side == 3 and abs(u) < 4.5) or near(u, (-4.6, 0.0, 4.6), 1.6))
koshtha("shrine niches", [P_(VC + d, Y + 1.2, s * VZ, 0 if s > 0 else math.pi) for s in (-1, 1) for d in (-4.6, 0.0, 4.6)] +
        [P_(VX1, Y + 1.2, d, Q) for d in (-4.6, 0.0, 4.6)], 2.9, 4.25, big=True, about="the great niches of the gods on the shrine's faces: Shiva's forms")
A("yoni", box(2.4, 2.4, .7, [P_(VC, Y, 0)]), about="the linga on its yoni pedestal")
A("linga", {"type": "column", "radius": .55, "height": 1.3, "sides": 16, "at": [P_(VC, Y + .7, 0)]})
A("linga top", {"type": "dome", "radius": .55, "thickness": 0, "sides": 16, "head": {"profile": "semicircular"}, "at": [P_(VC, Y + 2.0, 0)]})
G["carved"] += ["yoni", "linga", "linga top"]
boxr("shrine kapota", VX0 - .3, -VZ - .3, VX1 + .3, VZ + .3, Y + VH, Y + VH + .6); G["carved"].append("shrine kapota")
# the VIMANA: three talas in their haras, the octagonal griva and shikhara, the stupi -- to 32.6 m
VTOP, VN = dv.vimana(A, "vimana", VC, Y + VH + .6, 0.0, VX1 - VX0 + .6, [(13.0, 3.0), (10.2, 2.6), (7.6, 2.3)], griva=(5.6, 1.25),
                     shikhara="octagon", crown=(3.15, 1.04), stupi=2.4, about="the VIMANA's storeys (talas), each ringed by its HARA of kutas (square, on the corners) and shalas (barrel-roofed, between)")
G["carved"] += VN["haras"] + VN["walls"] + VN["crown"]
# the five subsidiary shrines on the terrace round the vimana
SH = [(30.5, -12.6), (30.5, 0.0), (30.5, 12.6), (VC, -13.3), (VC, 13.3)]
yss, sn = dv.kuta(A, "subshrine", [P_(x, Y, z) for x, z in SH], 3.4, 4.0, roof="octagon",
                  about="the five SUBSIDIARY SHRINES on the terrace round the vimana, each a little vimana of its own")
G["niches"].append("subshrine"); G["carved"] += sn[1:]

D.first(["court floor"])
ABOUT = ("THE KAILASA TEMPLE, Ellora Cave 16 (Krishna I, Rashtrakuta, c. 760; +x east): a Dravidian temple to Shiva carved down out of "
         "the basalt hill, in the court of 84 by 46 m (OSM) cut 33 m deep at the back. The low two-storey GOPURA through the screen of "
         "rock; the rock BRIDGE from its upper storey to the NANDI MANDAPA and on to the temple's porch; the two DHVAJASTAMBHAS (17 m) "
         "and two life-size ELEPHANTS in the court; the temple on its 7.6 m PLINTH borne by a frieze of elephants and lions, stairs up "
         "its flanks to the terrace; the porch, the MANDAPA of sixteen pillars with its side porches and its roof's lotus and lions; "
         "the antarala; the shrine and the linga; the VIMANA in three talas ringed by haras of kutas and shalas, the octagonal "
         "shikhara with its four nasis and the stupi, %.1f m over the court; five subsidiary shrines; the pillared GALLERIES cut "
         "round the pit's walls, the back one in two storeys, the LANKESHVARA high in the north rock with its stair, the river "
         "goddesses' shrine; the rock over them in its beds, the hill's flanks the way up to the rim. Plan: (c) OpenStreetMap "
         "contributors, ODbL. (code/tools/archgen/kailasa.py, code/tools/archgen/dravida.py)" % VTOP)
D.write(f"assets/architecture/{NAME}.json", name="Kailasa Temple, Ellora", about=ABOUT, params={"detail": 4}, era="760-today", region="India (Maharashtra)")

uniq = lambda xs: [x for i, x in enumerate(xs) if x not in xs[:i] and x in D.parts]
rules = [
    {"parts": uniq(G["rock"]), "pattern": "stone/rock face", "palette": "kailasa-basalt", "moss": False, "scale": 3,
     "_about": "the Deccan basalt of the hill, weathered dark, scrub in its cracks"},
    {"parts": uniq(G["cliff"]), "pattern": "stone/rock face", "palette": "kailasa-basalt", "moss": False, "scale": 2,
     "_about": "the rock round the court: the pit's walls, the beds of the lava flows, cut rough"},
    {"parts": uniq(G["cliff2"]), "pattern": "stone/rock face", "palette": "kailasa-basalt-dark", "moss": False, "scale": 2,
     "_about": "every other bed a shade darker: the weathering bands of the flows"},
    {"parts": uniq(G["floor"]), "surface": "floor", "pattern": "stone/rubble long", "palette": "kailasa-floor", "_about": "the court's floor, the rock cut level"},
    {"parts": uniq(G["dark"]), "color": "#211d1a", "accent": "#1a1714", "pat": "plaster", "_about": "the doorways', windows' and lattices' shade"},
    {"parts": uniq(G["carved"] + G["plain"] + G["niches"] + G["relief"] + G["panel"] + G["panelL"]), "surface": "floor", "pattern": "stone/plaster", "palette": "kailasa-floor", "moss": False,
     "_about": "floors, terraces, steps: the rock dressed plain"},
    {"parts": uniq(G["carved"] + G["plain"] + G["niches"] + G["relief"] + G["panel"] + G["panelL"]), "surface": "ceiling", "pattern": "stone/plaster", "palette": "kailasa-plastered", "moss": False,
     "_about": "the ceilings, dressed plain"},
    {"parts": uniq(G["panel"]), "pattern": "stone/deva koshtha", "palette": "kailasa-niche", "moss": False, "scale": 1.4, "whole": True, "align": "part",
     "_about": "the gods in their niches: the deva-koshthas, a figure to a panel"},
    {"parts": uniq(G["panelL"]), "pattern": "stone/deva koshtha", "palette": "kailasa-niche", "moss": False, "scale": 2.25, "whole": True, "align": "part",
     "_about": "the great panels: the shrine's gods, the galleries', the Lankeshvara's and the river goddesses'"},
    {"parts": uniq(G["relief"]), "pattern": "stone/deva koshtha", "palette": "kailasa-niche", "moss": False, "scale": 1.5,
     "_about": "the plinths' upper band: a register of figures over the elephants"},
    {"parts": uniq(G["jali"]), "pattern": "panels/jali", "palette": "kailasa-jali", "moss": False, "scale": 2.0,
     "_about": "the Nandi mandapa's windows: the rock pierced in a lattice (jali), the dark behind its holes"},
    {"parts": uniq(G["web"]), "pattern": "stone/plaster", "palette": "kailasa-basalt-dark", "moss": False,
     "_about": "the rock left between the frieze elephants' legs, in their shadow"},
    {"parts": uniq(G["beast"]), "pattern": "stone/plaster", "palette": "kailasa-plastered", "moss": False,
     "_about": "the elephants, lions and Nandi, carved in the round from the same rock, traces of the white plaster on them"},
    {"parts": uniq(G["carved"] + G["plain"]), "pattern": "stone/plaster", "palette": "kailasa-plastered", "moss": False,
     "_about": "the carved basalt: dark grey-brown, traces of the white plaster that once made it snowy Kailash"},
    {"pattern": "stone/plaster", "palette": "kailasa-plastered", "moss": False, "_about": "the rest of the carved basalt"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Kailasa Temple, Ellora", "building": f"architecture/{NAME}",
           "_about": "The Kailasa Temple (code/tools/archgen/kailasa.py): dark grey-brown Deccan basalt throughout -- the hill and the pit's walls in their beds, the temple carved out of it with gods and beasts, the galleries' deep shade -- with traces of white plaster.",
           "stone": {"color": "#5d564c", "accent": "#4a443c", "pat": "plaster"}, "rules": rules})
print(NAME, "top %.1f" % VTOP, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
