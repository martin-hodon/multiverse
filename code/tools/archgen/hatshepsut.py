# THE MORTUARY TEMPLE OF HATSHEPSUT (Djeser-Djeseru, "holy of holies"), Deir el-Bahari, Thebes -- Senenmut for the queen
# who ruled as king, c. 1479-1458 BC: three colonnaded terraces one over another, linked by long central ramps, set into the
# bay of sheer limestone cliffs west of the Nile.
# PLAN FROM THE SURVEY (2026-12-22 rework; OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0 -- code/tools/archgen/osm/
# hatshepsut.json, `python3 code/tools/archgen/osmplan.py show hatshepsut`): the axis turned to azimuth ~116 deg (ESE, toward
# Karnak); the LOWER PORTICOES (x 4.6..31 either side, 6.6 m deep) and their 44 pillars mapped one by one (two rows of 11 a
# side, 2.4 m apart), the OSIRIS colossus at the north end; the lower ramp (9 m wide, 43 m long); the lower court (the
# T-shaped basins either side of the ramp's foot, 56 m out); the middle terrace 81 m deep; the second ramp (42 m); the
# second portico (Punt south, Birth north: x 4.1..31.4, 6.3 m deep); the upper (Osiride) portico 5.7 m deep; the upper
# (festival) court with its 94 columns in their rows (two deep at the front and the sides, three at the back); the
# sanctuary of Amun cut 28 m into the rock on the axis; the solar court (its altar and its stair) to the north, the royal
# cult chapel to the south; the chapel of HATHOR at the south end of the middle terrace (x -33..-50, its sanctuary to
# -108), the chapel of ANUBIS at the north end (its 12 columns, 3 rows of 4, mapped), the NORTH COLONNADE's 15 columns
# (x 47.2, z -84..-50.6); the temple of Mentuhotep II to the south (its platform and the tumulus).
# SOURCED (Wikipedia, Mortuary Temple of Hatshepsut): 273.5 m long, 105 m wide, 24.5 m high; the lower terrace 120 x 75 m,
# its porticoes 22 columns each in two rows, 25 m wide, OSIRIDE STATUES 7.8 m tall at their outer ends; two T-shaped
# basins and two persea trees in the lower court; two recumbent lions on the ramp's balustrade; the middle terrace 75 x
# 90 m, its west porticoes 22 columns a side in two rows, the north portico 15 columns in one row; the upper terrace's 26
# pillars each fronted by a 5.2 m Osiride statue of Hatshepsut; the HATHOR shrine: a portico of 4 Hathor columns, a
# hypostyle of 12, a second hall of 16, a vestibule, the sanctuary; the ANUBIS shrine: 12 columns in three rows of four,
# two rooms behind; the upper court two rows of pillars deep on three sides, three on the west, its west wall with 8
# small and 10 large niches; the solar court and the mortuary cult chapel each with a vestibule of 3 columns; the queen's
# offering hall 13.25 x 5.25 m, its vault 6.35 m high; the causeway 1 km long, 37 m wide, lined with sphinxes.
# WELL KNOWN, NOT RE-CHECKED: the front rows of square pillars, the back row of the lower porticoes sixteen-sided; the
# "proto-Doric" sixteen-sided columns of the north colonnade and the Anubis hall; the Osirides in the double crown, arms
# crossed with crook and flail; the red granite portal; the cliffs ~100 m sheer behind.
# ESTIMATED: the levels (middle terrace 7 m, upper 15 m: the 24.5 m height is the upper portico's top), every height,
# the rooms' heights, the cliff's line and profile, the cult chapel's and solar court's inner walls, Mentuhotep's ruin.
# NOT BUILT: the causeway's whole kilometre (its first 90 m), the valley temple, the reliefs one by one (patterns), the
# Thutmose III temple, the four Osirides in the barque hall.
# Frame: the temple faces EAST-SOUTH-EAST along +z (its front), the cliffs to the west (-z); +x north-north-east, y up;
# 0 on the axis at the lower porticoes' front line.
#     python3 code/tools/archgen/hatshepsut.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, rough_stone, plant
from egypt import boxes, cornice, osiride, hathor_capital, horus_falcon, sphinx_lofts, place
from revival import crag

NAME = "hatshepsut"
D = Doc(); A = D.add
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
def wb(x0, z0, x1, z1, y0, y1, **kw):
    """a world box from its corners"""
    return box(x1 - x0, z1 - z0, y1 - y0, [P_((x0 + x1) / 2, y0, (z0 + z1) / 2)], **kw)
L1, L2 = 7.0, 15.0                              # the middle and upper terraces' levels
col = lambda r, h, pts, sides=16, **kw: {"type": "column", "radius": r4(r), "height": r4(h), "sides": sides, "at": pts, **kw}

# ---------------------------------------------------------------- THE CLIFFS: a bay open to the east
CX, CZ, RX, RZ = -40.0, 40.0, 200.0, 168.0      # the bay's ellipse: its line at the axis 125 m behind the front
SANCT = (-8.0, -156.0, 8.0, -124.0)             # the sanctuary's hole in the rock (on the fine grid's lines)
SHELF = L2 + 9.0                                # the rock's level over the sanctuary
def ground(x, z):
    """the land: the valley floor in the bay, the talus and the rock shelf at the cliffs' foot, the sheer cliffs (their
    face ribbed with buttresses), the plateau falling away toward the bay's mouth"""
    e = math.hypot((x - CX) / RX, max(0.0, CZ - z) / RZ)         # (a U open to the east: east of its middle only x counts)
    d = (e - 1.0) * min(RX, RZ) + 3.0 * math.sin(x * .15 + z * .1) + 1.2 * math.sin(x * .41 - z * .29)
    n = 3.0 * math.sin(x * .043 + 1.1) * math.cos(z * .037) + 1.6 * math.sin(x * .11 - z * .09)
    fall = max(.12, min(1.0, (150.0 - z) / 110.0))                  # (the spurs falling away toward the valley)
    if d < -30: h = 0.0
    elif d < 0: h = 12.0 * (1 + d / 30.0) ** 2                       # the talus
    elif d < 12: h = 12.0 + d                                         # the shelf of fallen rock
    elif d < 30: h = 24.0 + (d - 12) / 18.0 * (104.0 + 2 * n - 24.0)   # the sheer face
    else: h = 104.0 + 2 * n + .25 * (d - 30)
    if h > 13: h = 13 + (h - 13) * fall
    x0, z0, x1, z1 = SANCT
    if x0 - 4 <= x <= x1 + 4 and z0 - 4 <= z <= z1 - 6: h = max(h, SHELF)   # (the rock over the sanctuary, level with its block; not its two front rows)
    if -38.0 < x < 39.0 and z > -129.0: h = min(h, L2 - .6)              # (nor the talus up through the upper terrace)
    return h
GND = crag(A, "cliffs", ground, (-264.0, -280.0, 232.0, 224.0), 8.0, fine=(-72.0, -200.0, 80.0, -96.0), fine_cell=4.0, steep=1.0, ledge=3.2,
           seed=7, about="the CLIFFS of Deir el-Bahari: a bay of sheer limestone about 100 m high, ribbed, banded, the talus at their foot")
# (the hole the sanctuary's rock block fills: its points out of both fine sheets)
for nm in ("cliffs near", "cliffs near rock"):
    if nm not in D.parts: continue
    p = D.parts[nm]; ox, oz, c = p["origin"][0], p["origin"][1], p["cell"]
    rows = [r.split() for r in p["heights"]]
    for j, r in enumerate(rows):
        for i in range(len(r)):
            x, z = ox + i * c, oz + j * c
            if SANCT[0] < x < SANCT[2] and SANCT[1] < z < SANCT[3]: r[i] = "-"
    p["heights"] = [" ".join(r) for r in rows]
A("valley", box(496.0, 504.0, .5, [P_(-16.0, -.5, -28.0)], walked=True), about="the valley floor of Deir el-Bahari")

# ---------------------------------------------------------------- THE CAUSEWAY, THE LOWER COURT
A("lower court", {"type": "prism", "plan": {"points": [[-38.6, 3.4], [37.1, 3.4], [39.5, 131.7], [-44.6, 138.9]]}, "height": .2, "walked": True, "at": [P_(0, 0, 0)]},
  about="the LOWER COURT, 120 m deep, once a garden: myrrh trees in pits, two persea trees, two T-shaped basins")
A("lower court walls", box(1.4, 128.0, 3.0, [P_(-41.9, 0, 70.0, -.0466), P_(38.6, 0, 67.0, -.0187)]), about="its enclosure walls of limestone")
A("lower court front walls", box(37.0, 1.4, 3.0, [P_(-24.0, 0, 137.0, -.083), P_(21.5, 0, 133.4, -.083)]))
A("court gate", {"type": "prism", "plan": {"rect": [7.0, 3.6]}, "height": 5.0, "batter": {"out": .4}, "at": [P_(s * 5.1, 0, 135.4) for s in (-1, 1)]},
  about="the court's GATEWAY: a small pylon, its two towers battered, a torus at their corners and a cavetto cornice over them")
A("court gate lintel", box(3.4, 3.0, 1.0, [P_(0, 3.6, 135.4)]))
A("court gate torus", {**cornice([[-3.5, 1.8], [3.5, 1.8]], h=.3, out=.15, back=.3, profile="torus"), "at": [P_(s * 5.1, 4.2, 135.4) for s in (-1, 1)]})
A("court gate cornice", {**cornice([[-3.6, 1.8], [3.6, 1.8]], h=.8, out=.5, back=.6), "at": [P_(s * 5.1, 5.0, 135.4) for s in (-1, 1)]})
A("court gate lintel cornice", {**cornice([[-1.6, 1.5], [1.6, 1.5]], h=.5, out=.3, back=.5), "at": [P_(0, 4.6, 135.4)]})
A("causeway", box(37.0, 92.0, .3, [P_(0, 0, 182.0)], walked=True), about="the CAUSEWAY, 37 m wide, a kilometre down to the valley temple (its first 90 m)")
A("causeway walls", box(1.0, 92.0, 1.4, [P_(s * 18.0, 0, 182.0) for s in (-1, 1)]))
sph = [P_(s * 7.5, .3 + 1.0, 145.0 + 9.0 * k, -s * Q) for k in range(10) for s in (-1, 1)]
A("sphinx plinths", box(2.0, 3.6, 1.0, [P_(p[0], .3, p[2]) for p in sph]))
place(sphinx_lofts(3.2), "sphinx", sph, A, about="the AVENUE OF SPHINXES: over a hundred of sandstone, the queen's head in the nemes on a lion's body")
# the T-shaped basins (OSM: x -14.9..-4.7 and 2.1..12.4, z 51.5..58.5) and the persea trees
for s, xc in ((-1, -9.8), (1, 7.25)):
    A(f"basin {'south' if s < 0 else 'north'}", {"type": "prism", "plan": {"points": [[-5.1, 3.5], [5.1, 3.5], [5.1, 1.0], [1.4, 1.0], [1.4, -3.5], [-1.4, -3.5], [-1.4, 1.0], [-5.1, 1.0]]},
                                                   "height": .55, "at": [P_(xc, 0, 55.0)]}, about="the T-shaped basins, papyrus and flowers in them, either side of the ramp's foot" if s < 0 else None)
A("basin water", {"type": "prism", "plan": {"points": [[-4.6, 3.0], [4.6, 3.0], [4.6, 1.5], [.9, 1.5], [.9, -3.0], [-.9, -3.0], [-.9, 1.5], [-4.6, 1.5]]},
                  "height": .06, "at": [P_(-9.8, .5, 55.0), P_(7.25, .5, 55.0)]})
plant(D, "orange", [(-24.0, .2, 66.0), (22.0, .2, 64.0)], name="persea", about="the two PERSEA trees of the court, in their pits")

# ---------------------------------------------------------------- THE LOWER PORTICOES, THE FIRST RAMP
def portico(nm, s, x0, x1, n, zf, zb, y0, H, back_row="pillar", about=None, roof_walked=True, cornice_h=.9):
    """a colonnade on the side s (+1 north, -1 south) from |x| x0 to x1: n a row, the front row of square pillars at zf,
    the back row at zb (square pillars or 16-sided columns), H to the architraves' foot; architraves, the roof slab from
    the front to the terrace behind, the cavetto cornice standing on its front edge as the parapet of the terrace above"""
    p = (x1 - x0) / n
    xs = [s * (x0 + p * (i + .5)) for i in range(n)]
    A(f"{nm} pillars", box(1.05, 1.05, H, [P_(x, y0, zf) for x in xs]), about=about)
    if back_row == "pillar":
        A(f"{nm} back pillars", box(1.05, 1.05, H, [P_(x, y0, zb) for x in xs]))
    else:
        A(f"{nm} columns", col(.5, H - .3, [P_(x, y0, zb) for x in xs], sides=16))
        A(f"{nm} abaci", box(1.1, 1.1, .3, [P_(x, y0 + H - .3, zb) for x in xs]))
    xm, w = s * (x0 + x1) / 2, x1 - x0
    A(f"{nm} architraves", box(w, 1.15, .8, [P_(xm, y0 + H, z) for z in (zf, zb)]))
    zback = zb - 1.3
    A(f"{nm} roof", box(w, zf + .58 - zback, .6, [P_(xm, y0 + H + .8, (zf + .58 + zback) / 2)], walked=roof_walked))
    A(f"{nm} soffit", box(w, zf - .58 - zback, .04, [P_(xm, y0 + H + .76, (zf - .58 + zback) / 2)]))   # (the ceiling's shade)
    ya = y0 + H + 1.4
    path = [[s * x0, zf + .58], [s * x1, zf + .58]] if s < 0 else [[s * x1, zf + .58], [s * x0, zf + .58]]
    path = sorted(path)                         # (along +x: the cornice faces +z)
    A(f"{nm} cornice", {**cornice(path, h=cornice_h, out=.45, back=.5), "at": [P_(0, ya, 0)]})
    A(f"{nm} torus", {**cornice([[a, z - .02] for a, z in path], h=.26, out=.13, back=.2, profile="torus"), "at": [P_(0, ya - .26, 0)]})
    return xs

ZF0, ZB0 = 1.9, -.3                             # the lower porticoes' rows (OSM)
for s, nm in ((-1, "south"), (1, "north")):
    portico(f"lower portico {nm}", s, 4.6, 31.0, 11, ZF0, ZB0, 0, L1 - 1.4, back_row="column",
            about=("the LOWER PORTICOES either side of the ramp: 22 supports each in two rows, the front square pillars, the back "
                   "sixteen-sided columns; their back walls carved with the obelisks' transport from Aswan (south) and the queen as a "
                   "sphinx trampling her enemies, the marsh hunts (north)") if s < 0 else None)
    A(f"lower portico {nm} reliefs", box(26.4, .16, L1 - 1.4, [P_(s * 17.8, 0, -3.22)]))
    A(f"lower portico {nm} end", box(1.2, 6.2, L1 - .6, [P_(s * 31.6, 0, -.25)]))
# the colossal Osirides at the porticoes' outer ends (OSM: the "Osiris" at x 28.9, z 4.7)
CO = 7.8
A("colossus plinths", box(2.6, 2.2, .5, [P_(s * 29.6, 0, 4.4) for s in (-1, 1)]))
place(osiride(CO), "colossus", [P_(s * 29.6, .5, 4.2) for s in (-1, 1)], A,
      about="the OSIRIDE COLOSSI, 7.8 m, at the lower porticoes' outer ends: the queen as Osiris, wrapped, in the double crown")
# the first ramp: from the court up the axis to the middle terrace (OSM: 43 m, 9.3 m wide over its balustrades)
RW = 3.9
RL1 = 42.7
A("lower ramp", {"type": "prism", "plan": {"rect": [2 * RW, RL1]}, "height": r4(L1 / 2), "slope": [0, r4(-L1 / RL1)], "flatRoof": True, "walked": True,
                 "at": [P_(0, 0, 3.3 + RL1 / 2)]}, about="the LOWER RAMP up the axis to the middle terrace")
A("lower ramp balustrades", {"type": "prism", "plan": {"rect": [.7, RL1]}, "height": r4(L1 / 2 + .9), "slope": [0, r4(-L1 / RL1)], "flatRoof": True,
                             "at": [P_(s * (RW + .35), 0, 3.3 + RL1 / 2) for s in (-1, 1)]}, about="its balustrades")
A("lower landing", box(2 * RW + 1.4, 6.6, L1, [P_(0, 0, 0)], walked=True), about="the ramp's head between the porticoes")
A("lion plinths", box(1.3, 3.4, .9, [P_(s * (RW + .35), 0, 3.3 + RL1 + 1.7) for s in (-1, 1)]))
place(sphinx_lofts(2.8, lion=True), "lion", [P_(s * (RW + .35), .9, 3.3 + RL1 + 1.6) for s in (-1, 1)], A,
      about="the recumbent LIONS at the foot of the ramp's balustrades")

# ---------------------------------------------------------------- THE MIDDLE TERRACE, ITS PORTICOES AND CHAPELS
ZM0, ZM1 = -84.3, -90.6                         # the second portico's front and back (the upper terrace's face)
A("middle terrace", wb(-33.4, ZM0, 45.5, -3.3, 0, L1, walked=True), about="the MIDDLE TERRACE, 81 m deep, its retaining walls of fine limestone")
A("middle terrace back", wb(-33.4, ZM1, 35.0, ZM0, 0, L1, walked=True))
A("middle terrace north", wb(45.5, ZM0, 52.0, -43.5, 0, L1, walked=True), about="its north side, under the north colonnade")
A("hathor terrace", wb(-50.4, -97.4, -33.4, -62.0, 0, L1, walked=True), about="the terrace of the Hathor chapel, beyond the south end of the middle terrace")
A("hathor sanctuary floor", wb(-44.7, -108.0, -37.8, -97.4, 0, L1, walked=True))
A("anubis terrace", wb(35.0, -93.7, 47.4, ZM0, 0, L1, walked=True))
A("anubis rooms floor", wb(39.5, -101.0, 47.4, -93.7, 0, L1, walked=True))
for s, nm, ab in ((-1, "punt", "the SECOND PORTICO, two rows of 11 square pillars either side of the second ramp: the PUNT PORTICO on the south, "
                               "its reliefs of the expedition to the land of incense -- the ships, the myrrh trees, the queen of Punt ..."),
                  (1, "birth", "... the BIRTH PORTICO on the north: the queen's divine birth, Amun and her mother Ahmose, Khnum shaping her on his wheel")):
    portico(f"{nm} portico", s, 4.1, 31.4, 11, -85.25, -88.0, L1, L2 - L1 - 1.4, about=ab)
    A(f"{nm} portico reliefs", box(27.3, .16, L2 - L1 - 1.4, [P_(s * 17.75, L1, ZM1 + .08)]))
    A(f"{nm} portico end", box(1.2, 6.3, L2 - L1 - .6, [P_(s * 32.0, L1, (ZM0 + ZM1) / 2)]))
# the second ramp, from the middle terrace through the second portico's gap to the upper terrace (OSM: 42 m, 8 m)
RL2 = 41.2
A("upper ramp", {"type": "prism", "plan": {"rect": [2 * RW - .8, RL2]}, "height": r4((L2 - L1) / 2), "slope": [0, r4(-(L2 - L1) / RL2)], "flatRoof": True, "walked": True,
                 "at": [P_(0, L1, ZM0 + RL2 / 2)]}, about="the UPPER RAMP, the axis climbing on to the upper terrace")
A("upper ramp balustrades", {"type": "prism", "plan": {"rect": [.6, RL2]}, "height": r4((L2 - L1) / 2 + .9), "slope": [0, r4(-(L2 - L1) / RL2)], "flatRoof": True,
                             "at": [P_(s * (RW - .1), L1, ZM0 + RL2 / 2) for s in (-1, 1)]})
A("upper landing", wb(-4.1, ZM1, 4.1, ZM0, L1, L2, walked=True))
# the NORTH COLONNADE: 15 proto-Doric columns in one row on the terrace's north side (OSM x 47.2, z -84..-50.6)
npts = [P_(47.2, L1, -84.0 + 2.39 * i) for i in range(15)]
A("north colonnade columns", col(.5, 5.0, npts), about="the NORTH COLONNADE, never finished: fifteen sixteen-sided 'proto-Doric' columns in one row")
A("north colonnade abaci", box(1.15, 1.15, .4, [P_(p[0], L1 + 5.0, p[2]) for p in npts]))
A("north colonnade architrave", box(1.15, 35.0, .7, [P_(47.2, L1 + 5.4, -67.3)]))
A("north colonnade roof", box(5.3, 35.0, .5, [P_(49.35, L1 + 6.1, -67.3)]))
A("north colonnade wall", box(1.0, 35.0, 6.1, [P_(51.5, L1, -67.3)]))

# THE CHAPEL OF HATHOR (south): its portico of Hathor columns, two halls, the vestibule, the sanctuary in the rock
HX0, HX1, HXC = -50.4, -33.4, -41.9
HR = .42
hcap, HC = hathor_capital(HR, H=1.95)
HS = 5.2 - HC                                    # the shafts under the capitals
hpts = [P_(HXC + dx, L1, -78.6) for dx in (-5.4, -1.8, 1.8, 5.4)] + [P_(HXC + dx, L1, z) for dx in (-6.0, -3.6, -1.2, 1.2, 3.6, 6.0) for z in (-83.4, -86.4)]
A("hathor columns", col(HR, HS, hpts), about="the CHAPEL OF HATHOR: a portico of four HATHOR COLUMNS and a hall of twelve, the goddess's face with cow's ears on their capitals")
place(hcap, "hathor capital", [P_(p[0], L1 + HS, p[2]) for p in hpts], A, about="the HATHOR CAPITALS: the face of the goddess, cow's ears, the heavy wig curling at its ends, the sistrum's shrine on her head")
h2 = [P_(HXC + dx, L1, z) for dx in (-5.4, -1.8, 1.8, 5.4) for z in (-90.0, -91.8, -93.6, -95.4)]
A("hathor hall columns", col(.3, 4.6, h2, sides=12), about="its inner hall of sixteen columns")
A("hathor hall abaci", box(.75, .75, .3, [P_(p[0], L1 + 4.6, p[2]) for p in h2]))
boxes(A, "hathor walls", [(HX0, -96.4, HX0 + 1.2, -77.4, L1, L1 + 5.2), (HX1 - 1.2, -96.4, HX1, -77.4, L1, L1 + 5.2),
                          (HX0 + 1.2, -81.2, HXC - 1.4, -80.2, L1, L1 + 5.2), (HXC + 1.4, -81.2, HX1 - 1.2, -80.2, L1, L1 + 5.2),
                          (HX0 + 1.2, -89.0, HXC - 1.4, -88.0, L1, L1 + 5.2), (HXC + 1.4, -89.0, HX1 - 1.2, -88.0, L1, L1 + 5.2),
                          (HX0 + 1.2, -97.4, HXC - 1.2, -96.4, L1, L1 + 5.2), (HXC + 1.2, -97.4, HX1 - 1.2, -96.4, L1, L1 + 5.2),
                          (-44.7, -108.0, -43.7, -97.4, L1, L1 + 4.4), (-38.8, -108.0, -37.8, -97.4, L1, L1 + 4.4), (-43.7, -108.0, -38.8, -107.0, L1, L1 + 4.4),
                          (-43.7, -101.6, HXC - .9, -100.8, L1, L1 + 4.4), (HXC + .9, -101.6, -38.8, -100.8, L1, L1 + 4.4),
                          (HXC - 1.4, -81.2, HXC + 1.4, -80.2, L1 + 3.6, L1 + 5.2), (HXC - 1.4, -89.0, HXC + 1.4, -88.0, L1 + 3.6, L1 + 5.2),
                          (HXC - 1.2, -97.4, HXC + 1.2, -96.4, L1 + 3.4, L1 + 5.2), (HXC - .9, -101.6, HXC + .9, -100.8, L1 + 3.2, L1 + 4.4)],
      about="its walls, painted with the queen suckled by the Hathor cow")
A("hathor roof", wb(HX0, -97.4, HX1, -77.9, L1 + 5.2, L1 + 5.8))
A("hathor sanctuary roof", wb(-44.7, -108.0, -37.8, -97.4, L1 + 4.4, L1 + 5.0))
A("hathor vestibule columns", col(.3, 4.1, [P_(HXC + dx, L1, -99.0) for dx in (-1.6, 1.6)], sides=12), about="the vestibule's two columns, the sanctuary cut into the rock behind")
A("hathor cornice", {**cornice([[HX0, -77.4], [HX1, -77.4]], h=.8, out=.45, back=.6), "at": [P_(0, L1 + 5.8, 0)]})

# THE CHAPEL OF ANUBIS (north): its hall of 12 sixteen-sided columns, 3 rows of 4 (OSM), two rooms behind
apts = [P_(x, L1, z) for x in (36.2, 38.6, 41.4, 43.8) for z in (-87.1, -88.8, -90.4)]
A("anubis columns", col(.34, 4.4, apts), about="the CHAPEL OF ANUBIS: a hall of twelve sixteen-sided columns, three rows of four, its paint still bright")
A("anubis abaci", box(.85, .85, .35, [P_(p[0], L1 + 4.4, p[2]) for p in apts]))
boxes(A, "anubis walls", [(45.4, -93.7, 46.4, -85.6, L1, L1 + 4.75), (35.0, -93.7, 42.4, -92.7, L1, L1 + 4.75), (44.0, -93.7, 45.4, -92.7, L1, L1 + 4.75),
                          (39.5, -101.0, 40.5, -93.7, L1, L1 + 4.4), (46.4, -101.0, 47.4, -85.6, L1, L1 + 4.4), (40.5, -101.0, 46.4, -100.0, L1, L1 + 4.4),
                          (40.5, -97.4, 42.4, -96.6, L1, L1 + 4.4), (44.0, -97.4, 46.4, -96.6, L1, L1 + 4.4)])
D.parts["anubis walls"]["_about"] = "its walls; behind, two rooms, Anubis and the queen before Amun painted on them"
A("anubis door lintels", box(1.6, 1.0, 1.4, [P_(43.2, L1 + 3.35, -93.2)]))
A("anubis roof", wb(35.0, -101.0, 47.4, -85.6, L1 + 4.75, L1 + 5.35))
A("anubis cornice", {**cornice([[35.0, -85.6], [47.4, -85.6]], h=.7, out=.4, back=.6), "at": [P_(0, L1 + 5.35, 0)]})

# ---------------------------------------------------------------- THE UPPER TERRACE: THE OSIRIDE PORTICO
A("upper terrace", wb(-33.4, -124.8, 35.0, ZM1, 0, L2, walked=True), about="the UPPER TERRACE, its back against the rock")
ZU0, ZU1, ZW = -91.2, -93.9, -95.8               # the Osiride row, the back row, the court's front wall
OH = 6.6
oxs = []
for s, nm in ((-1, "south"), (1, "north")):
    xs = portico(f"upper portico {nm}", s, 4.3, 31.4, 13, ZU0, ZU1, L2, OH, roof_walked=False, cornice_h=1.1,
                 about="THE UPPER PORTICO: 26 square pillars, each fronted by an OSIRIDE STATUE of the queen, a row of pillars behind" if s < 0 else None)
    oxs += xs
    A(f"upper portico {nm} end", box(1.2, 5.0, OH + 1.4, [P_(s * 32.0, L2, -93.3)]))
OS = 5.2
A("osiride plinths", box(1.0, .8, .25, [P_(x, L2, ZU0 + .85) for x in oxs]))
place(osiride(OS), "osiride", [P_(x, L2 + .25, ZU0 + .95) for x in oxs], A,
      about="the OSIRIDE STATUES, 5.2 m: Hatshepsut as Osiris, wrapped as a mummy, arms crossed with crook and flail, the divine beard, the double crown")
# the court's front wall behind the portico and the GRANITE PORTAL on the axis
boxes(A, "upper portico wall", [(-31.4, -97.4, -1.6, ZW, L2, L2 + OH + .8), (1.6, -97.4, 31.4, ZW, L2, L2 + OH + .8), (-1.6, -97.4, 1.6, ZW, L2 + 5.4, L2 + OH + .8)],
      about="the wall behind it, its reliefs of the festivals")
boxes(A, "granite portal", [(-3.1, ZW, -1.6, ZW + .45, L2, L2 + 6.6), (1.6, ZW, 3.1, ZW + .45, L2, L2 + 6.6), (-1.6, ZW, 1.6, ZW + .45, L2 + 5.4, L2 + 6.6),
                            (-1.6, -97.85, -1.3, ZW, L2, L2 + 5.4), (1.3, -97.85, 1.6, ZW, L2, L2 + 5.4)],
      about="the GRANITE PORTAL into the upper court, of red Aswan granite")
A("granite portal cornice", {**cornice([[-3.3, ZW + .45], [3.3, ZW + .45]], h=.7, out=.35, back=.45), "at": [P_(0, L2 + 6.6, 0)]})
# the falcons of Horus at the head of the upper ramp: seated upright, wings folded, the double crown on the head
A("falcon plinths", box(1.5, 2.2, .4, [P_(s * 3.3, L2, -89.4) for s in (-1, 1)]))
place(horus_falcon(3.4), "falcon", [P_(s * 3.3, L2 + .4, -89.2) for s in (-1, 1)], A,
      about="the FALCONS OF HORUS at the ramp's head: seated upright, wings folded, the double crown on the head")

# ---------------------------------------------------------------- THE UPPER (FESTIVAL) COURT
CW0, CW1, CB = -19.8, 18.8, -124.8               # its side walls' inner faces, its back (west) wall's face
CH = 5.0
cxs = [s * (1.75 + 2.5 * i) for i in range(7) for s in (-1, 1)]
rowsz = (-98.9, -101.4, -118.3, -120.8, -123.0)
sidez = (-103.9, -106.4, -108.9, -111.4, -113.9, -116.4)
cpts = [P_(x, L2, z) for z in rowsz for x in sorted(cxs)] + [P_(x, L2, z) for z in sidez for x in (-16.75, -14.25, 14.25, 16.75)]
A("court columns", col(.4, CH + .3, cpts, sides=10), about="the UPPER (FESTIVAL) COURT: its colonnades two rows deep at the front and the sides, three at the back -- 94 sixteen-sided columns")
A("court architraves", box(38.6, .95, .7, [P_(-.5, L2 + CH + .3, z) for z in rowsz]))
A("court side architraves", box(.95, 15.0, .7, [P_(x, L2 + CH + .3, -110.15) for x in (-16.75, -14.25, 14.25, 16.75)]))
boxes(A, "court roofs", [(CW0, -102.0, CW1, -97.4, L2 + CH + 1.0, L2 + CH + 1.5), (CW0, CB, CW1, -117.7, L2 + CH + 1.0, L2 + CH + 1.5),
                          (CW0, -117.7, -13.65, -102.0, L2 + CH + 1.0, L2 + CH + 1.5), (13.65, -117.7, CW1, -102.0, L2 + CH + 1.0, L2 + CH + 1.5)],
      about="the colonnades' flat roofs")
# its walls: the side walls with the doors to the solar court and the cult chapel; the back wall with its niches and the sanctuary portal
WH = L2 + CH + 1.5
boxes(A, "court walls", [(CW0 - 1.2, CB, CW0, -101.4, L2, WH), (CW0 - 1.2, -99.0, CW0, -97.4, L2, WH), (CW0 - 1.2, -101.4, CW0, -99.0, L2 + 3.6, WH),
                          (CW1, CB, CW1 + 1.2, -101.4, L2, WH), (CW1, -99.0, CW1 + 1.2, -97.4, L2, WH), (CW1, -101.4, CW1 + 1.2, -99.0, L2 + 3.6, WH),
                          (CW0 - 1.2, CB - 1.6, -1.3, CB, L2, WH), (1.3, CB - 1.6, CW1 + 1.2, CB, L2, WH), (-1.3, CB - 1.6, 1.3, CB, L2 + 4.6, WH)],
      about="its walls; in the back (west) wall eight small and ten large niches for the statues of the queen, and the sanctuary's door")
nl = [x for x in (-17.0, -14.2, -11.4, -8.6, -5.6, 5.6, 8.6, 11.4, 14.2, 17.0)]
A("court niches", box(1.3, .1, 3.0, [P_(x, L2 + .6, CB + .04) for x in nl]), about="the niches' dark")
A("court small niches", box(.8, .1, 1.6, [P_(x, L2 + 3.9, CB + .04) for x in (-15.6, -12.8, -10.0, -7.1, 7.1, 10.0, 12.8, 15.6)]))
boxes(A, "sanctuary portal", [(-2.6, CB, -1.3, CB + .4, L2, L2 + 5.6), (1.3, CB, 2.6, CB + .4, L2, L2 + 5.6), (-1.3, CB, 1.3, CB + .4, L2 + 4.6, L2 + 5.6)],
      about="the sanctuary's granite portal")
A("sanctuary portal cornice", {**cornice([[-2.8, CB + .4], [2.8, CB + .4]], h=.6, out=.3, back=.4), "at": [P_(0, L2 + 5.6, 0)]})

# THE SANCTUARY OF AMUN, cut into the rock on the axis: the barque hall, the cross chapel, the inner (Ptolemaic) sanctuary
SX0, SZ0, SX1, SZ1 = SANCT[0] - .3, SANCT[1], SANCT[2] + .3, SANCT[3]   # (a little wider than the hole: the terrain's skirts inside it)
A("sanctuary floor", wb(SX0 + .3, SZ0, SX1 - .3, CB, 0, L2, walked=True), about="the SANCTUARY OF AMUN, cut into the cliff: the barque hall, the chapel across it, the inner sanctuary")
boxes(A, "sanctuary rock", [(SX0, -139.6, -2.4, CB - 1.6, L2, SHELF), (2.4, -139.6, SX1, CB - 1.6, L2, SHELF),
                             (SX0, -142.6, -6.4, -139.6, L2, SHELF), (5.7, -142.6, SX1, -139.6, L2, SHELF),
                             (SX0, SZ0, -2.0, -142.6, L2, SHELF), (3.0, SZ0, SX1, -142.6, L2, SHELF), (-2.0, SZ0, 3.0, -152.0, L2, SHELF),
                             (-2.4, -139.6, 2.4, CB - 1.6, L2 + 5.2, SHELF), (-6.4, -142.6, 5.7, -139.6, L2 + 4.0, SHELF), (-2.0, -152.0, 3.0, -142.6, L2 + 3.6, SHELF),
                             (SX0, CB - 1.6, SX1, CB, WH, SHELF)],
      about="the living rock round its rooms")

# THE SOLAR COURT (north) and THE ROYAL CULT CHAPEL (south)
boxes(A, "solar court walls", [(30.9, CB, 32.4, -97.4, L2, L2 + 5.8), (CW1 + 1.2, CB - 1.4, 32.4, CB, L2, L2 + 5.8),
                                (CW1 + 1.2, -103.0, 23.6, -102.2, L2, L2 + 5.8), (26.2, -103.0, 30.9, -102.2, L2, L2 + 5.8)],
      about="the SOLAR COURT, open to the sky, entered through a vestibule of three columns")
A("solar vestibule columns", col(.36, 4.6, [P_(x, L2, -99.8) for x in (22.4, 25.4, 28.4)], sides=12))
A("solar vestibule roof", wb(CW1 + 1.2, -103.0, 30.9, -97.4, L2 + 4.6, L2 + 5.2))
A("solar altar", wb(22.4, -112.2, 27.4, -108.1, L2, L2 + 1.6), about="the great ALTAR of Ra-Horakhty, its steps from the west")
A("solar altar steps", wb(23.6, -116.0, 26.2, -114.8, L2, L2 + .4))
A("solar altar steps 2", wb(23.6, -114.8, 26.2, -113.5, L2, L2 + .8))
A("solar altar steps 3", wb(23.6, -113.5, 26.2, -112.2, L2, L2 + 1.2))
boxes(A, "cult chapel walls", [(-33.4, CB, -30.9, -97.4, L2, L2 + 7.2), (-33.4, CB - 1.4, CW0 - 1.2, CB, L2, L2 + 7.2),
                                (-30.9, -103.0, -27.0, -102.2, L2, L2 + 7.2), (-24.8, -103.0, CW0 - 1.2, -102.2, L2, L2 + 7.2),
                                (-30.9, CB, -28.6, -103.0, L2, L2 + 7.2), (-23.35, CB, CW0 - 1.2, -103.0, L2, L2 + 7.2),
                                (-28.6, CB, -23.35, -117.75, L2, L2 + 7.2)],
      about="the ROYAL CULT CHAPEL: a vestibule of three columns, then the queen's offering hall, 13.25 x 5.25 m, under a vault 6.35 m high")
A("cult vestibule columns", col(.36, 4.6, [P_(x, L2, -99.8) for x in (-23.5, -26.0, -28.5)], sides=12))
A("cult vestibule roof", wb(-30.9, -103.0, CW0 - 1.2, -97.4, L2 + 4.6, L2 + 5.2))
A("offering hall vault", {"type": "loft", "axis": "z", "sides": 12, "half": True, "at": [P_(-25.975, L2 + 5.15, 0)],
                          "sections": [{"s": -117.75, "a": 2.63, "b": 1.2}, {"s": -103.0, "a": 2.63, "b": 1.2}]})
A("offering hall roof", wb(-28.6, -117.75, -23.35, -103.0, L2 + 6.35, L2 + 7.2))
A("false door", wb(-27.6, -117.75, -24.35, -117.45, L2, L2 + 5.0), about="the FALSE DOOR of red granite at the hall's end")

# ---------------------------------------------------------------- THE TEMPLE OF MENTUHOTEP II (to the south), in ruins
A("mentuhotep platform", wb(-132.3, -116.6, -72.3, -50.8, 0, 5.0, walked=True), about="the TEMPLE OF MENTUHOTEP II (c. 2000 BC), the model Senenmut followed: its terrace in ruins (OSM)")
A("mentuhotep ramp", {"type": "prism", "plan": {"rect": [7.0, 40.0]}, "height": 2.5, "slope": [0, -5.0 / 40.0], "flatRoof": True, "walked": True,
                      "at": [P_(-102.3, 0, -50.8 + 20.0)]})
A("mentuhotep core", wb(-113.8, -92.4, -94.9, -73.6, 5.0, 8.5), about="the core of its tumulus, robbed to a stump")
A("mentuhotep pillar stumps", box(1.1, 1.1, 1.6, [P_(x, 5.0, z) for x in (-128.0, -124.0, -80.0, -76.5) for z in (-108.0, -98.0, -88.0, -78.0, -68.0, -58.0)]))
blocks = [P_(-102.0 + 24.0 * math.cos(k * 2.4), 5.0, -83.0 + 28.0 * math.sin(k * 2.4), k * 1.3) for k in range(10)]
A("fallen blocks", {**rough_stone(1.8, 1.2, .9, seed=3, sides=8), "at": blocks})

D.first(["valley"])
ABOUT = ("THE MORTUARY TEMPLE OF HATSHEPSUT, Djeser-Djeseru, Deir el-Bahari (Senenmut, c. 1470 BC; its front to the ESE, +z), its plan "
         "from the survey ((c) OpenStreetMap contributors, ODbL 1.0): the causeway and its sphinxes; the lower court with the T-shaped "
         "basins and the persea trees; the LOWER PORTICOES either side of the first ramp, lions at its foot, Osiride colossi at their "
         "ends; the middle terrace, the second portico (Punt south, Birth north), the chapel of HATHOR (Hathor columns) and of ANUBIS "
         "at its ends, the north colonnade; the second ramp, falcons of Horus at its head; the upper portico of 26 OSIRIDE pillars, "
         "the granite portal, the festival court's colonnades, the sanctuary of Amun cut into the rock, the solar court and the royal "
         "cult chapel; all against the sheer cliffs of the bay; to the south the ruined terrace of Mentuhotep II. (code/tools/archgen/hatshepsut.py)")
D.write(f"assets/architecture/{NAME}.json", name="Mortuary Temple of Hatshepsut", about=ABOUT, params={"detail": 4}, era="1470 BC - today", region="Egypt")

B = D.build
has = lambda *ks: [n for n in B if any(k in n for k in ks)]
rules = [
    {"parts": [n for n in B if n.startswith("cliffs")] + ["sanctuary rock"], "pattern": "stone/rock face", "palette": "hatshepsut-cliff", "moss": False,
     "_about": "the cliffs' tawny limestone, banded"},
    {"parts": ["valley", "lower court", "causeway"], "surface": "floor", "pattern": "stone/sand", "palette": "djoser-sand", "_about": "the desert floor"},
    {"parts": ["persea crowns"], "color": "#4f6b3a", "accent": "#3f5a2c", "_about": "the persea trees' dark green crowns"},
    {"parts": ["persea trunks"], "color": "#6b5340", "accent": "#5a4535"},
    {"parts": ["basin water"], "color": "#4d6b5c", "accent": "#425e50", "pat": "plaster", "_about": "the basins' water, papyrus green"},
    {"parts": ["court niches", "court small niches"], "color": "#3a2f25", "accent": "#2e251d", "pat": "plaster", "_about": "the niches' and doorways' dark"},
    {"parts": ["granite portal", "granite portal cornice", "sanctuary portal", "sanctuary portal cornice", "false door"], "pattern": "stone/granite",
     "palette": "hatshepsut-granite", "moss": False, "_about": "red Aswan granite"},
    {"parts": ["falcon eyes", "falcon tear", "osiride eyes", "colossus eyes", "hathor capital eye r", "hathor capital eye l"], "color": "#2c2622", "accent": "#221d1a", "pat": "plaster",
     "_about": "the eyes, outlined in black"},
    {"parts": ["falcon wings", "falcon tail"], "color": "#7d6a52", "accent": "#6b5a45", "_about": "the folded wings and the tail, darker, their feathers once painted"},
    {"parts": ["falcon body", "falcon head"], "color": "#c9b38d", "accent": "#b8a27c", "_about": "the falcon's breast and head"},
    {"parts": ["falcon beak"], "color": "#3a3128", "accent": "#2c251f"},
    {"parts": ["falcon crown white"], "color": "#ece6d6", "accent": "#dcd3bf"},
    {"parts": ["falcon crown red", "falcon crown plate"], "color": "#a8443a", "accent": "#933a31"},
    {"parts": [f"{p} {k}" for p in ("osiride", "colossus") for k in ("body", "arm r", "arm l", "crown white")], "color": "#ece6d6", "accent": "#dcd3bf", "pat": "plaster",
     "_about": "the Osiride figures' white wrappings and the white crown"},
    {"parts": [f"{p} {k}" for p in ("osiride", "colossus") for k in ("head",)], "color": "#b5683f", "accent": "#a35a35", "pat": "plaster",
     "_about": "the faces painted red-brown, as a king's"},
    {"parts": [f"{p} {k}" for p in ("osiride", "colossus") for k in ("crown red",)], "color": "#a8443a", "accent": "#933a31", "pat": "plaster", "_about": "the red crown"},
    {"parts": [f"{p} {k}" for p in ("osiride", "colossus") for k in ("beard", "crook", "flail")], "color": "#2f4a78", "accent": "#263d63", "pat": "plaster",
     "_about": "the divine beard and the crook and flail, painted blue"},
    {"parts": ["osiride crown plate", "colossus crown plate"], "color": "#a8443a", "accent": "#933a31", "pat": "plaster"},
    {"parts": ["hathor capital naos", "hathor capital naos cornice"], "pattern": "hieroglyphs/painted columns", "palette": "hatshepsut-limestone", "moss": False,
     "_about": "the sistrum's shrine, painted"},
    {"parts": ["hathor capital brow r", "hathor capital brow l", "hathor capital mouth"], "color": "#6b4220", "accent": "#5a3719", "_about": "the brows and the lips, dark ochre"},
    {"parts": ["hathor capital face", "hathor capital ears", "hathor capital nose"], "color": "#d9a94a", "accent": "#c8973c", "_about": "the goddess's face and cow's ears, yellow ochre"},
    {"parts": ["hathor capital wig", "hathor capital curls", "hathor capital lappet r", "hathor capital lappet l"], "color": "#26324f", "accent": "#1f2942", "_about": "the heavy wig, painted dark blue"},
    {"parts": [n for n in B if n.startswith("sphinx ")] + ["sphinx plinths"], "pattern": "stone/ashlar fine", "palette": "djoser-core", "moss": False,
     "_about": "the sphinxes of sandstone, browner than the temple's limestone"},
    {"parts": ["fallen blocks", "mentuhotep core", "mentuhotep pillar stumps"], "pattern": "stone/rubble", "palette": "djoser-core", "moss": False},
    {"parts": [n for n in B if n.endswith("soffit")], "color": "#4f4535", "accent": "#433a2d", "_about": "the porticoes' ceilings in deep shade (once blue with yellow stars)"},
    {"parts": [n for n in B if n.endswith("reliefs")] + has("upper portico wall"), "pattern": "hieroglyphs/sunk relief shade", "moss": False,
     "_about": "the porticoes' back walls carved with the reliefs (the obelisks, Punt, the divine birth, the festivals) in the deep shade behind the pale pillars"},
    {"parts": has("hathor walls", "anubis walls"), "pattern": "hieroglyphs/temple frieze",
     "palette": "hatshepsut-limestone", "moss": False, "_about": "the reliefs, carved and painted: the obelisks, Punt, the divine birth, the festivals, Hathor and Anubis"},
    {"parts": ["anubis columns", "hathor hall columns"], "pattern": "hieroglyphs/painted columns", "palette": "hatshepsut-limestone", "moss": False,
     "_about": "the chapels' columns, their paint still bright"},
    {"parts": ["middle terrace", "middle terrace back", "middle terrace north", "hathor terrace", "anubis terrace"], "surface": "floor", "pattern": "stone/sand",
     "palette": "djoser-sand", "_about": "the middle terrace's court, sand and gravel over the fill"},
    {"parts": [n for n in B if "terrace" in n or "ramp" in n or "floor" in n or "landing" in n], "surface": "floor", "pattern": "stone/ashlar fine", "palette": "hatshepsut-limestone"},
    {"pattern": "stone/ashlar fine", "palette": "hatshepsut-limestone", "moss": False, "_about": "the fine pale limestone of the terraces and colonnades"}]
write_json(f"assets/finishes/{NAME}.json", {"name": "Mortuary Temple of Hatshepsut", "building": f"architecture/{NAME}",
           "_about": "The Mortuary Temple of Hatshepsut (code/tools/archgen/hatshepsut.py): the terraces and colonnades in fine pale limestone, the pillars and walls carved in relief and painted, the Osiride figures with white wrappings, red faces, blue beards, the red and white crowns; the Hathor capitals with blue wigs; the red granite portals; the tawny banded cliffs and the desert floor.",
           "stone": {"color": "#e3d6bb", "accent": "#d2c4a6", "pat": "ashlar"}, "rules": rules})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
