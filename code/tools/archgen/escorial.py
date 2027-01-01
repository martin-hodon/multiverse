# EL ESCORIAL (the Real Sitio de San Lorenzo de El Escorial; Juan Bautista de Toledo and Juan de Herrera, 1563-84):
# Philip II's monastery, palace, college, library, basilica and pantheon in one GRIDIRON of grey granite ranges round
# sixteen courts, plain walls pierced by rows of small windows, steep slate roofs with rows of dormers, and at its four
# corners square TOWERS whose slate spires (chapiteles) end in a ball and a cross. On the middle axis from the west: the
# main front's frontispiece and door, the vestibule under the LIBRARY, the PATIO DE LOS REYES, the BASILICA's front with
# the six kings of Judah between its two bell towers, the basilica itself -- a Greek cross in a 50 m square, the dome over
# its crossing 92 m to the cross -- and east of it the "handle" of the gridiron, Philip II's palace round the head of the
# church. South of the basilica the great cloister, the PATIO DE LOS EVANGELISTAS, with its temple-pavilion.
# Rebuilt 2026-12-22 (the archpass): the plan surveyed, the courts real, the basilica, library and cloister hollow.
#
# SURVEYED (OpenStreetMap, (c) OpenStreetMap contributors, ODbL 1.0; extract code/tools/archgen/osm/el-escorial.json): the
# monastery's multipolygon (relation 1264135) -- its outer ring the whole outline with the handle, its SEVENTEEN inner
# rings the courts and light wells (the Patio de los Reyes 62.7 x 35.7 m, the Evangelistas 45.4 m square, the four small
# courts of the monastery and of the college, the palace courts, the handle's court, the light wells beside the
# sotocoro); the two bell towers (ways 887512420/887512423, 14.4 x 14.8 m); the Templete de los Evangelistas (way
# 663968140, octagonal, 9.2 m across) and its four pools; the hedges of the cloister's and the gardens' box parterres.
# The plan is turned 12.06 degrees off the meridian: the frame's x runs along the building's axis (east, toward the
# altar), z across it (south, the gardens), y up; 0 is the middle of the 207 x 162 m rectangle.
# SOURCES for the rest: es/en.wikipedia (Real Monasterio; Real Basilica): 205 x 162 m (Siguenza), the cross 95 m over the
# church floor; the basilica a square of 50 m, four piers 8 m square, the crossing 15.5-17 m, the dome 17 m across on a
# drum of eight windows with a lantern, a ball of 2 m and the cross; the front: two storeys, three arches below, six
# half-columns (the outer ones doubled) carrying the six kings (Monegro) on pedestals, a plain pediment; the sotocoro
# (a square space under the coro alto) behind the front; the capilla mayor raised by steps with its retablo 30 m high
# in four orders; the library 54 m long, 9 m wide, 10 m high, over the vestibule in the range between the Lonja and
# the Patio de los Reyes, its barrel vault frescoed (Tibaldi); slate roofs (from 1968 on iron); corner towers ~55 m, the
# bell towers ~72 m (published).
# ESTIMATED: the ranges' height (four storeys to the cornice, 20.5 m over the Lonja; five on the garden side), the
# roofs' pitch and the dormers' rows, the vaults' heights, the sotocoro's and the coro's size, the presbytery's rise,
# the Evangelistas' bays (nine a side), the towers' stages, the terraces' levels (the gardens 6 m under the Lonja).
# NOT BUILT: the rooms of the ranges (they are solid, their windows painted on), the Pantheon of the Kings under the
# altar, the Sala de Batallas, the palace's rooms, the Galeria de Convalecientes, the Casas de Oficios and the Compana
# that close the Lonja, the lower huerta.
#     python3 code/tools/archgen/escorial.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, tiles, FLAT, ROUND
from stairs import top_flight
from osmplan import Site, ATTRIBUTION
from herrerian import chapitel, ball_finials, dormer_rows
from gaudi import balls
import statuary as ST

D = Doc(); add = D.add
NAME = "el-escorial"
Q, PI = math.pi / 2, math.pi
P = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
arch = lambda at, w, sill, spr, **kw: {"at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(spr), "head": ROUND, **kw}
flat = lambda at, w, sill, spr, **kw: {"at": r4(at), "width": r4(w), "sill": r4(sill), "springing": r4(spr), "head": FLAT, **kw}

# ================================================================ THE SURVEY
S = Site("el-escorial", yaw=-12.06)
OX, OZ = 69.0, 114.1                                  # (the rectangle's middle in that frame)
MON = [f for f in S.features if f.id == 1264135][0]
loc = lambda p: (p[0] - OX, p[1] - OZ)
bbox = lambda r: tuple(round(v, 1) for v in (min(loc(p)[0] for p in r), min(loc(p)[1] for p in r), max(loc(p)[0] for p in r), max(loc(p)[1] for p in r)))
INNER = [bbox(r) for r in MON.rings[1:]]
X0, Z0, X1, Z1 = bbox(MON.rings[0])[0], -103.4, 81.2, 103.3   # (the rectangle; the outline's x min is the frontispiece's face)
FX0 = X0                                              # the frontispiece's face (-83.2)
X0 = -81.3                                            # the west front's
def court(cx, cz):
    """the surveyed inner ring whose middle is nearest (cx, cz)"""
    return min(INNER, key=lambda b: math.hypot((b[0] + b[2]) / 2 - cx, (b[1] + b[3]) / 2 - cz))
REYES = court(-36, 0)                                 # (-67.3, -17.8, -4.6, 17.9)
EVANG = court(38, 61)                                 # (15.4, 38.1, 60.8, 83.4)
HANDLE_COURT = court(105, 0)
WELLS = [court(14, -20), court(14, 20)]               # the light wells beside the sotocoro
SMALL = [b for b in INNER if b not in (REYES, EVANG, HANDLE_COURT, *WELLS)]   # the college's, the palace's and the monastery's courts
assert len(SMALL) == 11 and abs(REYES[2] + 4.6) < .2 and abs(EVANG[2] - EVANG[0] - 45.4) < .3, (REYES, EVANG)
TEMPLETE = [loc(p) for p in [f for f in S.features if f.id == 663968140][0].outer]
TC = (sum(p[0] for p in TEMPLETE) / len(TEMPLETE), sum(p[1] for p in TEMPLETE) / len(TEMPLETE))
POOLS = [loc(f.centre) for f in S.features if f.tags.get("amenity") == "fountain" and abs(loc(f.centre)[0] - TC[0]) < 12 and abs(loc(f.centre)[1] - TC[1]) < 12 and f.area > 20]
hb = lambda f: bbox(f.outer)
HEDGES_CLOISTER = [hb(f) for f in S.features if f.tags.get("barrier") == "hedge" and f.area > 30 and EVANG[0] < loc(f.centre)[0] < EVANG[2] and EVANG[1] < loc(f.centre)[1] < EVANG[3]]
HEDGES_GARDEN = [hb(f) for f in S.features if f.tags.get("barrier") == "hedge" and f.area > 30 and
                 ((loc(f.centre)[1] > Z1 + 1 and -82 < loc(f.centre)[0] < 131) or (131 > loc(f.centre)[0] > X1 + 1 and -100 < loc(f.centre)[1] < 102 and not (95 < loc(f.centre)[0] < 131 and abs(loc(f.centre)[1]) < 19)))]
print("survey: courts", len(INNER), "reyes", REYES, "evangelistas", EVANG, "templete", tuple(round(v, 1) for v in TC), "pools", len(POOLS),
      "hedges", len(HEDGES_CLOISTER), len(HEDGES_GARDEN))

# ================================================================ THE NUMBERS
G0 = 0.4                                              # the gardens (south and east)
F0 = 0.0                                              # the building's foot (the gardens' terrace stops at its walls)
GL = 6.4                                              # the Lonja, the courts, the church's floor: the building's main level
EH = GL + 20.5                                        # the ranges' cornice (four storeys over the Lonja)
HE = GL + 13.0                                        # the handle's (the king's palace: lower)
CLO = GL + 14.4                                       # the cloister's two storeys of arcades
PITCH = 42                                            # the slate roofs
# THE BASILICA (x along the axis)
BF, BF1 = -4.6, -2.0                                  # its front on the Patio de los Reyes, the front wall's back
TX0, TX1, TZ0, TZ1 = -4.6, 9.7, 17.8, 32.4            # the bell towers (OSM 887512420/3: 14.4 x 14.8)
SO1 = 31.2                                            # the sotocoro (from TX1 to here), the square's west face
SQ0, SQ1, SQZ, SQT = 31.2, 81.2, 25.0, 2.5            # the 50 m square, its outer half-width, its walls' thickness
CX = (SQ0 + SQ1) / 2                                  # the crossing (56.2)
HC, PE = 8.5, 16.5                                    # the crossing's half span (the dome 17 m), the piers' outer faces
IN = SQZ - SQT                                        # the square's inner half (22.5)
PR1 = 95.3                                            # the presbytery's east wall (the handle's middle block)
PRT = 2.4                                             # the presbytery's rise over the church floor
SPR = GL + 22.0                                       # the barrels' springing; crowns at SPR + 8.5
BT = GL + 31.3                                        # the barrels' extrados, the cross's roofs' foot
CZL = GL + 16.0                                       # the corner bays' ceilings
SQH = GL + 24.0                                       # the square's outer walls' top
CORO = GL + 11.0                                      # the coro alto's floor
# THE LIBRARY in the west range over the vestibule
LZ = 27.5                                             # its block from -LZ to LZ (the hall 54 m inside)
LX0, LX1, LT = X0, REYES[0], 2.5                      # the range's faces, the walls' thickness
LF = GL + 9.5                                         # the library's floor (its slab's top: LF + .6)

# ================================================================ THE TERRACES: the Lonja, the gardens
LW = 40.0                                             # the Lonja's breadth west and north of the fronts
GX1, GZ1 = 135.0, 141.0                               # the gardens' far edges (east, south)
for i, (a, b, c, d) in enumerate(tiles(X0, Z0, GX1, GZ1, [(X0, Z0, X1, Z1), (X1, -36.1, 85.5, 36.4), (85.5, -21.6, 95.3, 22.5), (95.3, -17.8, 129.6, 17.9)])):
    add(f"gardens {i + 1}", box(c - a, d - b, G0, [P((a + c) / 2, 0, (b + d) / 2)], walked=True),
        about="the GARDENS' terrace on the south and east: the Jardin de los Frailes, the Jardines del Rey" if i == 0 else None)
add("lonja west", {"type": "box", "width": LW, "length": r4(GZ1 - Z0 + LW), "height": GL, "walked": True,
                   "at": [P(X0 - LW / 2, 0, (GZ1 + Z0 - LW) / 2)]},
    about="the LONJA: the granite-paved forecourt along the west and north fronts, at the main door's level")
add("lonja north", {"type": "box", "width": r4(GX1 - X0), "length": LW, "height": GL, "walked": True, "at": [P((GX1 + X0) / 2, 0, Z0 - LW / 2)]})
# the steps down from the Lonja's south end into the Jardin de los Frailes, and the parapets where it drops
fl, FL = top_flight(X0, 122.0, "-x", G0, GL, 5.0, run=.32, rise=.165, about="the steps from the Lonja down into the Jardin de los Frailes")
add("garden steps", fl)
add("lonja parapets", {"type": "box", "width": .5, "length": r4(119.5 - Z1 - .5), "height": .9, "at": [P(X0 - .25, GL, (Z1 + 119.5) / 2), P(X0 - .25, GL, (124.5 + GZ1) / 2)]},
    about="the Lonja's parapet over the gardens")
add("lonja north parapet", box(GX1 - X1, .5, .9, [P((GX1 + X1) / 2, GL, Z0 - .25)]))

# ================================================================ THE MASSES: the ranges of the gridiron, solid
# The rectangle less its courts, less what is built hollow (the library block, the basilica, the bell towers, the
# cloister's galleries, the corner towers): cut into rectangles (kit.tiles), each a granite prism to the cornice.
CW = 6.0                                              # the cloister's galleries' depth
CLR = (EVANG[0] - CW, EVANG[1] - CW, EVANG[2] + CW, EVANG[3] + CW)
PSX = 60.0                                            # the passage from the church's south transept to the cloister
TW = 15.0                                             # the corner towers
CORNERS = [(X0, Z0), (X1 - TW, Z0), (X0, Z1 - TW), (X1 - TW, Z1 - TW)]
HOLLOW = ([REYES, EVANG, HANDLE_COURT] + WELLS + SMALL +
          [(LX0, -LZ, LX1, LZ),                                       # the library block
           (TX0, -TZ1, TX1, TZ1),                                     # the front and towers (the vestibule between them)
           (TX1, -10.5, SO1, 10.5),                                   # the sotocoro
           (SQ0, -SQZ, SQ1, SQZ),                                     # the square
           CLR,                                                       # the cloister
           (PSX - 3.0, SQZ, PSX + 3.0, CLR[1])]                                 # the passage from the church to the cloister
          + [(x, z, x + TW, z + TW) for x, z in CORNERS])
MASS = [t for t in tiles(X0, Z0, X1, Z1, HOLLOW)]
# the handle: three blocks stepping out east (the outline), less its court and the presbytery
HANDLE = [(X1, -36.1, 85.5, 36.4), (85.5, -21.6, PR1, 22.5), (PR1, -17.8, 129.6, 17.9)]
HMASS = []
for (a, b, c, d) in HANDLE:
    HMASS += tiles(a, b, c, d, [HANDLE_COURT, (X1, -10.5, PR1 + 2.0, 10.5)])
def prisms(name, rects, y0, y1, about=None, **kw):
    for i, (a, b, c, d) in enumerate(rects):
        add(f"{name} {i + 1}", {"type": "prism", "plan": {"rect": [r4(c - a), r4(d - b)]}, "height": r4(y1 - y0), "flatRoof": True,
                                "at": [P((a + c) / 2, y0, (b + d) / 2)], **kw}, about=about if i == 0 else None)
    return [f"{name} {i + 1}" for i in range(len(rects))]
RANGES = prisms("range", MASS, F0, EH, about="THE RANGES of the gridiron: granite, four storeys of small windows over the Lonja and five over the gardens, "
                "solid (their rooms not built)", courses={"plinth": True, "strings": False, "cornice": False})
HRANGES = prisms("handle", HMASS, F0, HE, about="the HANDLE: Philip II's palace round the head of the church, two storeys over the Lonja's level",
                 courses={"plinth": True, "strings": False, "cornice": False})
# THE CORNICE: a plain granite moulding at the ranges' head along every front -- the outer ones and the courts' (as boxes
# along each front's line, so it never runs on through the walls of what is built hollow against the ranges)
def cornice(name, rects, y, out=.55, h=.7, inward=False, about=None):
    pl = []
    for a, b, c, d in rects:
        o = -out if inward else out
        pl += [("x", (a + c) / 2, b - o / 2, c - a + (0 if inward else 2 * out)), ("x", (a + c) / 2, d + o / 2, c - a + (0 if inward else 2 * out)),
               ("z", a - o / 2, (b + d) / 2, d - b), ("z", c + o / 2, (b + d) / 2, d - b)]
    xs = {}
    for k, cx, cz, L in pl:
        xs.setdefault((k, r4(L)), []).append(P(cx, y - h, cz, 0 if k == "x" else Q))
    for i, ((k, L), at) in enumerate(sorted(xs.items())):
        add(f"{name} {i + 1}", box(L, out, h, at, flatRoof=True), about=about if i == 0 else None)
cornice("cornice", [(X0, Z0, X1, Z1)], EH, about="the granite CORNICE along every front at the ranges' head")
cornice("court cornice", [REYES] + SMALL + WELLS + [CLR], EH, inward=True)
cornice("handle cornice", HANDLE, HE)
cornice("handle court cornice", [HANDLE_COURT], HE, inward=True)
# the courts' floors at the main level (the Patio de los Reyes walked; the others seen from the ranges' windows)
add("patio de los reyes", {"type": "box", "width": r4(REYES[2] - REYES[0]), "length": r4(REYES[3] - REYES[1]), "height": r4(GL - F0), "walked": True,
                           "at": [P((REYES[0] + REYES[2]) / 2, F0, (REYES[1] + REYES[3]) / 2)]},
    about="the PATIO DE LOS REYES (surveyed 62.7 x 35.7 m): granite paving between the library range and the basilica's front")
for i, (a, b, c, d) in enumerate(SMALL + WELLS + [HANDLE_COURT]):
    add(f"court {i + 1}", box(c - a, d - b, GL - F0, [P((a + c) / 2, F0, (b + d) / 2)], flatRoof=True),
        about="the small courts of the college, the palace and the monastery (surveyed), and the light wells" if i == 0 else None)

# ---- the corner towers and their chapiteles
CTH = GL + 30.0                                       # the towers' granite to their cornice: a storey and more over the ranges
CTP = [P(x + TW / 2, F0, z + TW / 2) for x, z in CORNERS]
add("corner towers", {"type": "prism", "plan": {"rect": [TW, TW]}, "height": r4(CTH - F0), "flatRoof": True, "at": CTP,
                      "courses": {"plinth": True, "strings": [r4(EH - F0)], "cornice": False}},
    about="the four CORNER TOWERS: square, of the ranges' granite, rising a storey and a half over the cornice")
_, CT_TOP = chapitel(add, "corner chapitel", CTP, TW, CTH, 18.5, dormers=(.12, .36, .6), spike=3.6, ball=.8, cross=2.6,
                     about="their CHAPITELES: steep slate spires with rows of dormers, the iron spike, the ball and the cross (55 m)")

# ================================================================ THE ROOFS: slate, along the ranges' middle lines
# Each run is a range's middle line, its depth, and how its ends close: a run's end lies on the middle line of the
# range it meets (its gable inside that roof) or on a front ("hip").
def roof_run(name, pts, d, ends="gable", y=EH, pitch=PITCH, about=None):
    add(name, {"type": "roof", "path": [[r4(x), r4(z)] for x, z in pts], "width": r4(d), "pitch": pitch, "overhang": 0, "ends": ends,
               "at": [P(0, y, 0)]}, about=about)
CW1 = (X0 + REYES[0]) / 2                             # the west range's middle line
NZ, SZ_ = -96.5, 96.4                                 # the north and south ranges'
EXN = 70.65                                           # the east range's (north part)
RUNS = [
    ("roof west", [(CW1, NZ), (CW1, SZ_)], 14.0),
    ("roof north", [(CW1, NZ), (EXN, NZ)], 13.8),
    ("roof south", [(CW1, SZ_), (74.0, SZ_)], 13.8),
    ("roof east north", [(EXN, NZ), (EXN, -32.3)], 15.0),
    ("roof east south", [(74.0, SZ_), (74.0, 28.5)], 14.4),
    ("roof college", [(CW1, -60.6), (28.6, -60.6)], 15.0),
    ("roof monastery", [(CW1, 60.6), (CLR[0] + 1.0, 60.6)], 15.0),
    ("roof reyes north", [(CW1, -25.2), (BF, -25.2)], 14.8),
    ("roof reyes south", [(CW1, 24.8), (BF, 24.8)], 13.8),
    ("roof college middle", [(-39.3, NZ), (-39.3, -25.2)], 15.0),
    ("roof monastery middle", [(-39.3, 24.8), (-39.3, SZ_)], 15.0),
    ("roof college east", [(0.5, NZ), (0.5, -TZ1)], 14.0),
    ("roof monastery east", [(0.1, TZ1), (0.1, SZ_)], 15.0),
    ("roof palace", [(28.6, NZ), (28.6, -32.3)], 11.0),
]
for i, (nm, pts, d) in enumerate(RUNS):
    roof_run(nm, pts, d, about="the SLATE ROOFS along the ranges, steep, their gables meeting inside each other where the ranges cross" if i == 0 else None)
roof_run("roof church north", [(TX1, -33.25), (SQ1, -33.25)], 12.7, ends="hip", about="the ranges along the church's flanks")
roof_run("roof church south", [(TX1, 29.05), (SQ1, 29.05)], 6.1, ends="hip")
# the handle's roofs: a hip over each of its blocks round its court
for i, (a, b, c, d) in enumerate(HMASS):
    w, l = c - a, d - b
    add(f"handle roof {i + 1}", {"type": "roof", "form": "hip", "width": r4(min(w, l) + .5), "length": r4(max(w, l) + .5), "pitch": PITCH - 4, "overhang": 0,
                                 "at": [P((a + c) / 2, HE, (b + d) / 2, 0 if l >= w else Q)]},
        about="the palace's slate roofs" if i == 0 else None)
# the dormers along the outer fronts' eaves and the courts'
def eave_runs():
    out = []
    E = .25
    out.append(((X0, Z0 + TW + 3), (X0, -LZ - 2), (-1, 0)))
    out.append(((X0, LZ + 2), (X0, Z1 - TW - 3), (-1, 0)))
    out.append(((X0 + TW + 3, Z0), (X1 - TW - 3, Z0), (0, -1)))
    out.append(((X0 + TW + 3, Z1), (X1 - TW - 3, Z1), (0, 1)))
    out.append(((X1, Z0 + TW + 3), (X1, -36.1 - 3), (1, 0)))
    out.append(((X1, 36.4 + 3), (X1, Z1 - TW - 3), (1, 0)))
    # the Patio de los Reyes' long sides and its west side
    out.append(((REYES[0] + 3, REYES[1]), (REYES[2] - 3, REYES[1]), (0, 1)))
    out.append(((REYES[0] + 3, REYES[3]), (REYES[2] - 3, REYES[3]), (0, -1)))
    return out
DORMERS = dormer_rows(add, "dormers", eave_runs(), EH, PITCH, every=8.4, ends=3.0, w=1.5, h=2.1, back=1.6,
                      about="rows of small slate DORMERS along the eaves")

# ================================================================ THE MAIN FRONT: the frontispiece, the side doors
FPW = 2 * 17.8                                        # the frontispiece's breadth (the outline's step)
FPD = X0 - FX0                                        # how far it stands out (1.9)
FL0 = 13.6                                            # the Doric storey's height (to its entablature)
FE = GL + FL0                                         # the Doric entablature's foot
FE1 = FE + 2.1                                        # ... and its top: architrave .7, triglyph frieze .8, cornice .6
UW = 15.0                                             # the Ionic storey's breadth
FU1 = FE1 + 10.0                                      # the Ionic storey's top
DZ = [3.6, 5.0, 13.0, 14.4]                           # the Doric half-columns, in pairs either side
NZ = 9.0                                              # the niches between the pairs
add("frontispiece", {"type": "wall", "width": r4(FPW), "thickness": r4(FPD), "height": FL0,
                     "tiers": [{"h": 8.6, "openings": [flat(0, 3.8, 0, 7.6, glass=False)] + [arch(s * NZ, 2.2, 2.4, 7.2, glass=False) for s in (-1, 1)]},
                               {"openings": [arch(0, 2.2, .4, 3.2, glass=False)]}],
                     "courses": {"plinth": True, "strings": False, "cornice": False}, "at": [P(FX0, GL, 0, -Q)]},
    about="the FRONTISPIECE of the main (west) front, its Doric storey: eight half-columns in pairs, niches between them, the great "
          "lintelled door into the vestibule under the library, St Lawrence in his niche over it")
DXC = FX0 - .1                                        # the half-columns' axis: .75 proud of the face
add("frontispiece columns", {"type": "column", "radius": .7, "height": r4(FL0 - 1.1), "sides": 12, "taper": .9,
                             "at": [P(DXC, GL + .6, s * z) for z in DZ for s in (-1, 1)]}, about="the Doric half-columns")
add("frontispiece column bases", box(1.75, 1.75, .6, [P(DXC, GL, s * z) for z in DZ for s in (-1, 1)]))
add("frontispiece capitals", box(1.8, 1.8, .5, [P(DXC, FE - .5, s * z) for z in DZ for s in (-1, 1)]))
add("frontispiece architrave", box(FPD + .8, FPW + .4, .7, [P(X0 - (FPD + .8) / 2, FE, 0)]), about="the Doric entablature: architrave, triglyph frieze, cornice")
add("frontispiece frieze", box(FPD + .7, FPW + .4, .8, [P(X0 - (FPD + .7) / 2, FE + .7, 0)]))
add("frontispiece triglyphs", box(.2, .55, .8, [P(FX0 - .7 - .1, FE + .7, r4(-17.0 + 1.7 * k)) for k in range(21)]))
add("frontispiece cornice", box(FPD + 1.4, FPW + 1.0, .6, [P(X0 - (FPD + 1.4) / 2, FE + 1.5, 0)], flatRoof=True))
# over the door: the gridiron in relief, then St Lawrence's aedicule
add("gridiron", box(.2, 2.0, .14, [P(FX0 - .1, GL + 7.8 + k * .66, 0) for k in range(2)]), about="St Lawrence's gridiron, in relief over the door's lintel: "
    "its two rails, the bars across them, the handle")
add("gridiron bars", box(.35, .12, .8, [P(FX0 - .175, GL + 7.8, r4(-.9 + .3 * k)) for k in range(7)]))
add("gridiron handle", box(.2, .7, .14, [P(FX0 - .1, GL + 8.13, 1.35)]))
add("aedicule pilasters", box(.35, .4, 3.9, [P(FX0 - .17, GL + 9.0, s * 1.4) for s in (-1, 1)]), about="the aedicule framing St Lawrence's niche")
add("aedicule sill", box(.4, 3.2, .3, [P(FX0 - .2, GL + 8.7, 0)]))
add("aedicule cornice", box(.5, 3.4, .35, [P(FX0 - .25, GL + 12.9, 0)], flatRoof=True))
ST_L = ST.statue((FX0 + .9, GL + 9.0, 0), kind="man", style="byzantine", pose="offering", stone="limestone", scale=1.45, seed=11, face=ST.FACE_NX,
                 hold={"R": "items/tools/book"})
add("st lawrence", ST_L)
# the Ionic storey: a block standing back into the roof, four half-columns, the royal arms, the pediment
add("frontispiece upper", {"type": "wall", "width": UW, "thickness": r4(FPD), "height": r4(FU1 - FE1), "tiers": [{"openings": []}],
                           "courses": {"plinth": False, "strings": False, "cornice": False}, "at": [P(FX0, FE1, 0, -Q)]},
    about="the frontispiece's Ionic storey, four half-columns round the royal arms, under the pediment")
add("frontispiece upper mass", box(7.0, UW, FU1 - EH, [P(X0 + 3.5, EH, 0)]), about="the upper storey's body, running back into the range's roof")
add("frontispiece ionic columns", {"type": "column", "radius": .55, "height": r4(FU1 - FE1 - 1.0), "sides": 12, "taper": .9,
                                   "at": [P(FX0 - .05, FE1 + .5, s * z) for z in (2.6, 6.4) for s in (-1, 1)]})
add("frontispiece ionic bases", box(1.3, 1.3, .5, [P(FX0 - .05, FE1, s * z) for z in (2.6, 6.4) for s in (-1, 1)]))
add("frontispiece ionic capitals", box(1.0, 1.7, .5, [P(FX0 - .2, FU1 - .5, s * z) for z in (2.6, 6.4) for s in (-1, 1)]))
add("frontispiece upper entablature", box(FPD + 7.7, UW + .6, 1.2, [P(X0 + 7.0 - (FPD + 7.7) / 2, FU1, 0)], flatRoof=True))
add("frontispiece pediment", {"type": "roof", "form": "gable", "width": r4(UW + .6), "length": r4(FPD + 7.7), "pitch": 22, "overhang": 0,
                              "at": [P(X0 + 7.0 - (FPD + 7.7) / 2, FU1 + 1.2, 0, Q)]},
    about="its pediment")
AY = FE1 + 3.0
add("royal arms", box(.15, 3.0, 3.4, [P(FX0 - .075, AY, 0)]), about="the ROYAL ARMS of Philip II between the Ionic columns: a crowned shield "
    "in stepped relief")
add("arms shield", box(.3, 2.4, 2.0, [P(FX0 - .15, AY + .9, 0)]))
add("arms shield point", box(.3, 1.6, .5, [P(FX0 - .15, AY + .4, 0)]))
add("arms shield tip", box(.3, .8, .4, [P(FX0 - .15, AY + .05, 0)]))
add("arms quarters", box(.1, 1.0, .85, [P(FX0 - .35, AY + 1.0 + j * 1.0, s * .6) for s in (-1, 1) for j in range(2)]))
add("arms crown", box(.35, 2.6, .4, [P(FX0 - .175, AY + 2.9, 0)]))
add("arms crown points", box(.3, .3, .45, [P(FX0 - .15, AY + 3.3, r4(z)) for z in (-1.1, -.55, 0, .55, 1.1)]))
ball_finials(add, "frontispiece finials", [P(FX0 - .2, FE1, s * z) for z in (13.7, 17.0) for s in (-1, 1)], 3.4,
             about="granite obelisks with balls on the Doric cornice's ends")
ball_finials(add, "pediment finials", [P(FX0 - .1, FU1 + 1.2, s * (UW / 2 - .2)) for s in (-1, 1)], 2.4)
# the side doors of the west front: the college's (north) and the monastery's (south)
for s, nm in ((-1, "college"), (1, "monastery")):
    z = s * 60.0
    add(f"{nm} door", {"type": "wall", "width": 9.0, "thickness": .9, "height": 11.0,
                       "tiers": [{"openings": [arch(0, 2.6, 0, 5.2, glass=False)]}], "orders": [{"tier": 0, "kind": "doric", "proj": .35}],
                       "courses": {"plinth": True, "strings": False, "cornice": True}, "at": [P(X0 - .9, GL, z, -Q)]},
        about="the side doors of the west front: the college's (north) and the monastery's (south)")
    add(f"{nm} door pediment", {"type": "roof", "form": "gable", "width": 9.0, "length": 1.4, "pitch": 22, "overhang": 0, "at": [P(X0 - .45, GL + 11.0, z, Q)]})

# ================================================================ THE LIBRARY BLOCK: the vestibule, the Salon de los Frescos
add("library block podium", {"type": "prism", "plan": {"rect": [r4(LX1 - LX0), 2 * LZ]}, "height": r4(GL - F0), "walked": True,
                             "at": [P((LX0 + LX1) / 2, F0, 0)]})
LIN0, LIN1 = LX0 + LT, LX1 - LT                       # the hall's inner faces (9 m)
LWIN = [flat(z, 1.6, 1.4, 4.6, glass=True) for z in (-22.5, -17.5, -12.5, -7.5, -2.5, 2.5, 7.5, 12.5, 17.5, 22.5)]
def lib_face(door, upper, ground=True):
    gw = [flat(z, 1.4, 3.0, 5.6, glass=True) for z in (-21.0, -14.0, 14.0, 21.0)] if ground else []
    return [{"h": r4(LF + .6 - GL), "openings": ([arch(0, 4.6, 0, 7.2, glass=False)] if door else []) + gw}, {"openings": upper}]
add("library west wall", {"type": "wall", "width": 2 * LZ, "thickness": LT, "height": r4(EH - GL), "tiers": lib_face(True, [], False),
                          "at": [P(LX0, GL, 0, -Q)]},
    about="THE LIBRARY BLOCK in the west range: the vestibule below, the door from the frontispiece and the door into the Patio de los Reyes; "
          "above, the library's windows on both sides")
add("library east wall", {"type": "wall", "width": 2 * LZ, "thickness": LT, "height": r4(EH - GL),
                          "tiers": lib_face(True, [o for o in LWIN if abs(o["at"]) < 16]), "at": [P(LX1, GL, 0, Q)]})
for s in (-1, 1):
    add(f"library end wall {'n' if s < 0 else 's'}", {"type": "box", "width": r4(LIN1 - LIN0), "length": LT, "height": r4(EH - GL),
                                                       "at": [P((LIN0 + LIN1) / 2, GL, s * (LZ - LT / 2))]})
LI = LZ - LT                                          # the hall's inner half-length (25)
# the stair from the vestibule up to the library: a straight flight along the east wall, a hole in the floor over it
SW_ = 2.2
lf, LFL = top_flight(LIN1 - SW_ / 2, 22.8, "+z", GL, LF + .6, SW_, run=.27, rise=.2, about="the stair from the vestibule up to the library")
add("library stair", lf)
HOLE = (LIN1 - SW_, 22.8 - LFL - .2, LIN1, 22.8)
for i, (a, b, c, d) in enumerate(tiles(LIN0, -LI, LIN1, LI, [HOLE])):
    add(f"library floor {i + 1}", box(c - a, d - b, .6, [P((a + c) / 2, LF, (b + d) / 2)], railing=True),
        about="the library's floor over the vestibule, open over the stair" if i == 0 else None)
add("library stair rail", box(.2, r4(HOLE[3] - HOLE[1] - 2.0), 1.0, [P(HOLE[0] - .1, LF + .6, (HOLE[1] + HOLE[3]) / 2 - 1.0)]))
LV = LF + .6 + 5.2                                    # the vault's springing (the hall 10 m to the crown)
add("library vault", {"type": "barrel", "width": r4(LIN1 - LIN0), "length": r4(2 * LI), "springing": r4(LV), "top": r4(EH), "head": ROUND,
                      "at": [P((LIN0 + LIN1) / 2, 0, LI)]},
    about="the SALON DE LOS FRESCOS: the barrel vault over the hall, 54 x 9 m and 10 m high, painted by Tibaldi with the liberal arts")
add("bookcases", box(.7, 3.2, 3.0, [P(x, LF + .6, z) for x in (LIN0 + .35, LIN1 - .35) for z in (-20.0, -15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0, 20.0) if not (x > (LIN0 + LIN1) / 2 and z > 8.0)]),
    about="Herrera's bookcases of carved wood between the windows, the books with their spines to the wall")
add("library tables", box(1.4, 3.0, .85, [P((LIN0 + LIN1) / 2, LF + .6, z) for z in (-18.0, -9.0, 0.0, 9.0, 18.0)]),
    about="the marble tables down the middle")
add("library", {"type": "interior", "plan": {"rect": [r4(LIN1 - LIN0), 2 * LI]}, "height": r4(EH - LF - .6), "at": [P((LIN0 + LIN1) / 2, LF + .6, 0)]})
add("vestibule", {"type": "interior", "plan": {"rect": [r4(LIN1 - LIN0), 2 * LI]}, "height": r4(LF - GL), "at": [P((LIN0 + LIN1) / 2, GL, 0)]})

# ================================================================ THE BASILICA
for i, (a, b, c, d) in enumerate([(BF, -TZ0, TX1, TZ0), (TX1, -HC - 2.0, SO1, HC + 2.0), (SQ0, -SQZ, SQ1, SQZ)]):
    add(f"church floor {i + 1}", {"type": "prism", "plan": {"rect": [r4(c - a), r4(d - b)]}, "height": r4(GL - F0), "walked": True,
                                  "at": [P((a + c) / 2, F0, (b + d) / 2)]}, about="the church's floor: atrium, sotocoro, the square" if i == 0 else None)
add("presbytery floor", {"type": "prism", "plan": {"rect": [r4(PR1 - SQ1 + 2.0), 21.0]}, "height": r4(GL + PRT - F0), "walked": True,
                         "at": [P((PR1 + 2.0 + SQ1) / 2, F0, 0)]})
# ---- the bell towers
BTC = [((TX0 + TX1) / 2, s * (TZ0 + TZ1) / 2) for s in (-1, 1)]
BTT = 2.4                                             # the towers' walls
YB0 = GL + 40.0
for s, nm in ((-1, "north"), (1, "south")):
    door = [{"h": 4.0, "openings": [arch(0, 1.6, 0, 2.6, glass=False)]}, {"openings": []}]
    add(f"{nm} bell tower", {"type": "enclosure", "plan": {"rect": [r4(TX1 - TX0), r4(TZ1 - TZ0)]}, "thickness": BTT, "height": r4(YB0 - GL), "glass": False,
                             "faces": {"0": door if s < 0 else [], "2": door if s > 0 else [], "1": [], "3": []},
                             "courses": {"plinth": False, "strings": [r4(EH - GL), r4(BT - GL)], "cornice": True}, "at": [P(BTC[(s + 1) // 2][0], GL, BTC[(s + 1) // 2][1])]},
        about="the two BELL TOWERS flanking the basilica's front (surveyed 14.4 x 14.8 m): granite walls round a stair to the belfry, the door from the atrium" if s < 0 else None)
add("bell tower floors", box(TX1 - TX0, TZ1 - TZ0, GL - F0, [P(x, F0, z) for x, z in BTC], walked=True))
BW_I = r4(TX1 - TX0 - 2 * BTT)
tR = 1.8
for s, nm in ((-1, "north"), (1, "south")):
    add(f"{nm} tower stair", {"type": "component", "use": "components/tower-stair", "params": {"W": BW_I, "H": r4(YB0 - GL), "tR": tR},
                               "at": [P(BTC[(s + 1) // 2][0], GL, BTC[(s + 1) // 2][1], 0)]},
        about="the stair up each tower: a turret in its outer corner, the spiral up to the belfry's floor" if s < 0 else None)
BW_ = 12.0                                            # the belfry, set in from the shaft
YB1 = GL + 50.5
add("belfries", {"type": "enclosure", "plan": {"rect": [BW_, BW_]}, "thickness": 1.6, "height": r4(YB1 - YB0), "glass": False, "interior": False,
                 "openings": [arch(0, 4.2, 1.2, 6.6, glass=False)], "courses": {"plinth": False, "strings": False, "cornice": True},
                 "at": [P(x, YB0, z) for x, z in BTC]},
    about="the BELFRIES: an arch in each face, the bells hung in them")
add("belfry roofs", box(BW_ + .4, BW_ + .4, .6, [P(x, YB1, z) for x, z in BTC], flatRoof=True))
ball_finials(add, "belfry finials", [P(x + sx * (BW_ / 2 - .6), YB1 + .6, z + sz * (BW_ / 2 - .6)) for x, z in BTC for sx in (-1, 1) for sz in (-1, 1)], 3.6,
             about="pyramids with balls at the belfries' corners")
add("tower drums", {"type": "prism", "plan": {"sides": 8, "radius": 5.6}, "height": 3.0, "at": [P(x, YB1 + .6, z, PI / 8) for x, z in BTC],
                    "courses": {"plinth": False, "strings": False, "cornice": True}})
add("tower domes", {"type": "dome", "radius": 5.0, "thickness": 0, "sides": 24, "head": {"profile": "semicircular"},
                    "at": [P(x, YB1 + 3.6, z) for x, z in BTC]},
    about="their stone domes")
add("tower lanterns", {"type": "prism", "plan": {"sides": 8, "radius": 1.5}, "height": 4.0, "at": [P(x, YB1 + 8.3, z, PI / 8) for x, z in BTC],
                       "courses": {"plinth": False, "strings": False, "cornice": True}})
add("tower lantern caps", {"type": "roof", "form": "pyramid", "width": 3.2, "length": 3.2, "pitch": 62, "overhang": 0, "at": [P(x, YB1 + 12.3, z) for x, z in BTC]})
YS = YB1 + 12.3 + 2.6
add("tower spikes", {"type": "column", "radius": .22, "height": 3.6, "sides": 8, "taper": .45, "at": [P(x, YS, z) for x, z in BTC]})
balls(add, "tower balls", [[x, YS + 3.6 + .55, z] for x, z in BTC], .6, sides=12)
add("tower crosses", box(.16, .16, 2.4, [P(x, YS + 3.6 + 1.1, z) for x, z in BTC]))
add("tower cross arms", box(1.1, .16, .16, [P(x, YS + 3.6 + 2.7, z) for x, z in BTC]))
BELL_TOP = YS + 3.6 + 1.1 + 2.4

# ---- the front on the Patio de los Reyes
FH = BT                                               # the front's cornice, level with the church's barrels
add("church front", {"type": "wall", "width": 2 * TZ0, "thickness": r4(BF1 - BF), "height": r4(FH - GL),
                     "tiers": [{"h": 15.0, "openings": [arch(z, 4.2, 0, 8.2, glass=False) for z in (-7.0, 0.0, 7.0)]},
                               {"openings": [arch(0, 4.4, 4.5, 11.0, glass=True)] + [arch(s * 7.0, 1.8, 6.0, 9.0, glass=True) for s in (-1, 1)]}],
                     "orders": [{"tier": 0, "kind": "doric", "proj": .6}], "courses": {"plinth": True, "strings": False, "cornice": True},
                     "at": [P(BF, GL, 0, -Q)]},
    about="the basilica's FRONT on the Patio de los Reyes: three arches into the atrium between the Doric half-columns, the kings over them, "
          "the great window and the plain pediment")
add("church front pediment", {"type": "roof", "form": "gable", "width": 22.0, "length": r4(BF1 - BF + .4), "pitch": 18, "overhang": 0,
                              "at": [P((BF + BF1) / 2, FH, 0, Q)]})
KZ = [-14.6, -10.5, -3.5, 3.5, 10.5, 14.6]
add("kings' columns", {"type": "column", "radius": .75, "height": 13.0, "sides": 16, "at": [P(BF - .45, GL, z) for z in KZ] + [P(BF - .45, GL, s * 15.8) for s in (-1, 1)]},
    about="six half-columns, the outer ones doubled, carrying the kings")
add("kings' entablature", box(2.2, 2 * TZ0, 2.0, [P(BF - .6, GL + 13.0, 0)], flatRoof=True))
add("kings' pedestals", box(1.6, 1.8, 1.8, [P(BF - .9, GL + 15.0, z) for z in KZ]))
KINGS = ST.row("king", [(BF - .9, GL + 16.8, z) for z in KZ], kind="man", style="roman", stone="limestone", scale=2.7, face=ST.FACE_NX,
               hold=[{"R": "items/tools/staff"}, {"R": "items/tools/book"}])
for k, v in KINGS.items(): add(k, v)
D.parts["king 0"]["_about"] = "the SIX KINGS OF JUDAH (Monegro): Jehoshaphat, Hezekiah, David, Solomon, Josiah, Manasseh, 5 m tall, in granite"

# ---- the atrium between the towers, the sotocoro and the coro alto over it
add("atrium", {"type": "interior", "plan": {"rect": [r4(TX1 - BF1), 2 * TZ0]}, "height": r4(CORO - GL), "at": [P((TX1 + BF1) / 2, GL, 0)]},
    about="the ATRIUM behind the front's arches")
add("atrium ceiling", box(TX1 - BF1, 2 * TZ0, .8, [P((TX1 + BF1) / 2, CORO, 0)], flatRoof=True))
add("atrium upper", box(TX1 - BF1 - 1.0, 2 * TZ0, FH - CORO - .8, [P((TX1 + BF1 - 1.0) / 2, CORO + .8, 0)], flatRoof=True))
add("atrium inner wall", {"type": "wall", "width": 2 * TZ0, "thickness": 1.0, "height": r4(CORO - GL),
                          "tiers": [{"openings": [arch(z, 3.6, 0, 6.6, glass=False) for z in (-7.0, 0.0, 7.0)]}], "at": [P(TX1, GL, 0, -Q)]},
    about="the doors from the atrium into the church")
add("atrium inner upper", box(1.0, 2 * TZ0, FH - CORO, [P(TX1 - .5, CORO, 0)], flatRoof=True))
# the sotocoro: its side walls carry the nave's barrel; the coro alto's floor over it on four piers
SOW = 2.0
for s in (-1, 1):
    add(f"sotocoro wall {'n' if s < 0 else 's'}", box(SO1 - TX1, SOW, SPR - GL, [P((TX1 + SO1) / 2, GL, s * (HC + SOW / 2))]),
        about="the sotocoro's walls, carrying the nave's vault over the coro" if s < 0 else None)
CSTAIR = (TX1 + 1.2, -HC, None, -HC + 2.0)
cf, CFL = top_flight(TX1 + 1.2 + 17.0, -HC + 1.0, "+x", GL, CORO + .8, 2.0, run=.27, rise=.22, about="a stair up to the coro alto")
add("coro stair", cf)
CH_ = (TX1 + 1.2 + 17.0 - CFL - .2, -HC, TX1 + 1.2 + 17.0, -HC + 2.0)
for i, (a, b, c, d) in enumerate(tiles(TX1, -HC, SO1 - 2.0, HC, [CH_])):
    add(f"coro floor {i + 1}", box(c - a, d - b, .8, [P((a + c) / 2, CORO, (b + d) / 2)]), about="the CORO ALTO over the sotocoro: the monks' choir" if i == 0 else None)
add("coro piers", box(1.6, 1.6, CORO - GL, [P(x, GL, z) for x in (17.0, 25.0) for z in (-4.5, 4.5)]),
    about="the sotocoro's four piers under the coro (its flat vault)")
add("coro front", box(.4, 2 * HC, 1.1, [P(SO1 - 2.2, CORO + .8, 0)]), about="the coro's parapet toward the church")
add("coro stalls", box(1.4, 4.4, 1.2, [P(x, CORO + .8, z, Q) for x in (14.0, 19.0, 24.0) for z in (-5.6, HC - .8)]), about="the monks' stalls")
add("coro organs", box(1.2, 3.0, 6.0, [P(28.55, CORO + .8, s * (HC - 1.6)) for s in (-1, 1)]), about="the coro's organs")
add("sotocoro", {"type": "interior", "plan": {"rect": [r4(SO1 - TX1), 2 * HC]}, "height": r4(CORO - GL), "at": [P((TX1 + SO1) / 2, GL, 0)]})
# ---- the square: outer walls, piers, the arms' barrels, the corner bays
WTOP = SQH - GL
def side_face():
    return [{"h": r4(CZL - GL), "openings": []}, {"openings": [flat(x - CX, 2.0, 1.8, 5.6) for x in (CX - 19.5, CX - 12.5, CX + 12.5, CX + 19.5)]}]
for s, nm in ((-1, "north"), (1, "south")):
    ops = side_face()
    if s > 0: ops[0]["openings"] = [arch(PSX - CX, 2.2, 0, 3.8, glass=False)]     # (the door to the cloister's passage)
    add(f"church {nm} wall", {"type": "wall", "width": r4(SQ1 - SQ0), "thickness": SQT, "height": r4(WTOP), "tiers": ops,
                              "courses": {"plinth": False, "strings": False, "cornice": True},
                              "at": [P(CX, GL, s * SQZ, 0 if s > 0 else PI)]},
        about="the square's outer walls: plain granite, windows over the side bays" if s < 0 else None)
for s, nm in ((-1, "west"), (1, "east")):
    for t in (-1, 1):
        add(f"church {nm} wall {'n' if t < 0 else 's'}", box(SQT, IN - HC, WTOP, [P(SQ0 + SQT / 2 if s < 0 else SQ1 - SQT / 2, GL, t * (HC + IN) / 2)]))
# the arm ends (north and south) carried up to the barrels' backs; the gables over them come from the roofs
for s in (-1, 1):
    add(f"arm end {'n' if s < 0 else 's'}", {"type": "wall", "width": r4(2 * HC + 2.0), "thickness": SQT, "height": r4(BT - SQH),
                                             "tiers": [{"openings": [arch(0, 3.0, .8, 4.2, glass=True)]}], "at": [P(CX, SQH, s * SQZ, 0 if s > 0 else PI)]},
        about="the transept's ends carried up over the side bays, a window in each" if s < 0 else None)
PC = (HC + PE) / 2
PIERS = [P(CX + sx * PC, GL, sz * PC) for sx in (-1, 1) for sz in (-1, 1)]
add("crossing piers", box(PE - HC, PE - HC, SPR - GL, PIERS),
    about="the four PIERS of the crossing, 8 m square (Doric pilasters on their faces)")
add("pier pilasters", box(PE - HC + 1.0, 2.4, SPR - GL - 1.6, PIERS), about="their Doric pilasters")
add("pier pilasters 2", box(2.4, PE - HC + 1.0, SPR - GL - 1.6, PIERS))
add("pier entablature", box(PE - HC + 1.4, PE - HC + 1.4, 1.6, [P(p[0], SPR - 1.6, p[2]) for p in PIERS]))
# the corner bays: their ceilings at CZL, the masonry over them up under the hips
CB = [(sx, sz) for sx in (-1, 1) for sz in (-1, 1)]
def L_rects(sx, sz):
    a = (CX + sx * HC, CX + sx * IN); b = (sz * PE, sz * IN)
    c = (CX + sx * PE, CX + sx * IN); d = (sz * HC, sz * PE)
    return [(min(a), min(b), max(a), max(b)), (min(c), min(d), max(c), max(d))]
CBR = [r for sx, sz in CB for r in L_rects(sx, sz)]
for i, (a, b, c, d) in enumerate(CBR):
    add(f"side bay vault {i + 1}", box(c - a, d - b, SQH - CZL, [P((a + c) / 2, CZL, (b + d) / 2)], flatRoof=True),
        about="the SIDE BAYS round the cross: lower, under flat vaults, the tribunes over them (solid here)" if i == 0 else None)
    add(f"side bay {i + 1}", {"type": "interior", "plan": {"rect": [r4(c - a), r4(d - b)]}, "height": r4(CZL - GL), "at": [P((a + c) / 2, GL, (b + d) / 2)]})
add("pier heads", box(PE - HC, PE - HC, SQH - SPR, [P(p[0], SPR, p[2]) for p in PIERS], flatRoof=True))
# the barrels: the nave from the atrium over the coro to the crossing, the east arm on over the presbytery, the transept
def barrel_x(x0, x1, about=None):
    return {"type": "barrel", "width": 2 * HC, "length": r4(x1 - x0), "springing": r4(SPR), "top": r4(BT), "head": ROUND, "at": [P(x1, 0, 0, Q)],
            **({"_about": about} if about else {})}
add("nave vault", barrel_x(TX1, CX - HC, "the NAVE's barrel vault from the atrium over the coro to the crossing"))
add("chancel vault", barrel_x(CX + HC, PR1, "the east arm's barrel, on over the capilla mayor"))
for s in (-1, 1):
    z0, z1 = sorted((s * HC, s * IN))
    add(f"transept vault {'n' if s < 0 else 's'}", {"type": "barrel", "width": 2 * HC, "length": r4(z1 - z0), "springing": r4(SPR), "top": r4(BT), "head": ROUND,
                                                     "at": [P(CX, 0, z1, 0)]}, about="the transept's barrels" if s < 0 else None)
add("pendentives", {"type": "pendentives", "span": 2 * HC, "springing": r4(SPR), "sides": 16, "deck": {"thickness": .4, "out": 0}, "at": [P(CX, 0, 0)]},
    about="the PENDENTIVES carrying the drum over the crossing")
add("nave", {"type": "interior", "plan": {"rect": [r4(PR1 - TX1), 2 * HC]}, "height": r4(SPR + HC - GL), "at": [P((TX1 + PR1) / 2, GL, 0)]},
    about="the church's space: the cross's arms up to their vaults")
add("transept", {"type": "interior", "plan": {"rect": [2 * HC, 2 * IN]}, "height": r4(SPR + HC - GL), "at": [P(CX, GL, 0)]})
# the presbytery: the side walls carrying the chancel's barrel, the steps, the retablo
for s in (-1, 1):
    add(f"presbytery wall {'n' if s < 0 else 's'}", box(PR1 - SQ1, 2.0, BT - GL, [P((SQ1 + PR1) / 2, GL, s * (HC + 1.0))]),
        about="the CAPILLA MAYOR's walls (the king's oratory windows behind them)" if s < 0 else None)
add("presbytery east wall", box(2.0, 2 * HC + 4.0, BT - GL, [P(PR1 + 1.0, GL, 0)]))
add("presbytery steps", {"type": "flight", "width": 2 * HC, "run": .32, "rise": .2, "base": GL, "top": r4(GL + PRT), "landing": 0,
                         "at": [P(SQ1 - 12 * .32, 0, HC, 0)]}, about="the red marble STEPS up to the capilla mayor")
RX = PR1 - .9
add("retablo", box(1.8, 13.0, 24.0, [P(RX, GL + PRT, 0)]),
    about="the RETABLO MAYOR (Herrera, Pompeo Leoni's gilt bronzes): four storeys of jasper columns, Doric, Ionic, Corinthian, Composite")
add("retablo columns", {"type": "column", "radius": .45, "height": 5.0, "sides": 12,
                        "at": [P(RX - 1.2, GL + PRT + .4 + k * 6.0, z) for k in range(4) for z in (-5.4, -2.0, 2.0, 5.4)]})
add("retablo cornices", box(.6, 13.6, .5, [P(RX - 1.2, GL + PRT + 5.4 + k * 6.0, 0) for k in range(4)], flatRoof=True))
add("retablo top", {"type": "roof", "form": "gable", "width": 5.0, "length": 2.0, "pitch": 40, "overhang": 0, "at": [P(RX - .5, GL + PRT + 24.0, 0, Q)]})
add("tabernacle", {"type": "column", "radius": 1.0, "height": 4.5, "sides": 12, "at": [P(RX - 3.4, GL + PRT, 0)]}, about="the tabernacle")
add("high altar", box(1.6, 4.0, 1.1, [P(RX - 6.2, GL + PRT, 0)]))
add("royal cenotaphs", box(4.0, 1.4, 3.6, [P(PR1 - 6.0, GL + PRT, s * (HC - .9)) for s in (-1, 1)]),
    about="the royal cenotaphs either side: Charles V's and Philip II's families kneeling in gilt bronze")
for s, nm in ((-1, "charles"), (1, "philip")):
    for i, z in enumerate((-1.0, 0.0, 1.0)):
        add(f"{nm} figure {i}", ST.statue((PR1 - 6.0 + z * 1.1, GL + PRT + 3.6, s * (HC - .9)), kind="man" if i != 1 else "woman", pose="stand",
                                          style="roman", stone="gold", scale=1.1, seed=3 + i, face=ST.FACE_PZ if s < 0 else ST.FACE_NZ))
add("altars", box(1.2, 2.6, 1.1, [P(x, GL, s * (IN - .6), 0) for x in (CX - 19.0, CX - 12.0, CX + 12.0, CX + 19.0) for s in (-1, 1)]),
    about="side altars along the walls")
add("presbytery", {"type": "interior", "plan": {"rect": [r4(PR1 - SQ1), 2 * HC]}, "height": r4(SPR + HC - GL - PRT), "at": [P((SQ1 + PR1) / 2, GL + PRT, 0)]})

# ---- the roofs of the church: the cross's slate gables, hips over the side bays; the dome
# (each arm's roof stops at the dome's well, its gable end hidden in the drum's base, so the dome is seen from below)
RE = HC + .1
add("roof nave", {"type": "roof", "path": [[r4(BF1 + .5), 0], [r4(CX - RE), 0]], "width": r4(2 * HC + 4.4), "pitch": 30, "overhang": .3, "ends": "gable",
                  "at": [P(0, BT, 0)]}, about="the church's roofs: the cross, its gables over the transept's ends and the front")
add("roof chancel", {"type": "roof", "path": [[r4(CX + RE), 0], [r4(PR1 + 2.0), 0]], "width": r4(2 * HC + 4.4), "pitch": 30, "overhang": .3, "ends": "gable",
                     "at": [P(0, BT, 0)]})
add("roof transept", {"type": "roof", "path": [[r4(CX), r4(-SQZ - .3)], [r4(CX), r4(-RE)]], "width": r4(2 * HC + 1.0), "pitch": 30, "overhang": .3,
                      "ends": "gable", "at": [P(0, BT, 0)]})
add("roof transept 2", {"type": "roof", "path": [[r4(CX), r4(RE)], [r4(CX), r4(SQZ + .3)]], "width": r4(2 * HC + 1.0), "pitch": 30, "overhang": .3,
                        "ends": "gable", "at": [P(0, BT, 0)]})
for i, (sx, sz) in enumerate(CB):
    add(f"roof side bays {i + 1}", {"type": "roof", "form": "hip", "width": r4(IN - HC + SQT), "length": r4(IN - HC + SQT), "pitch": 28, "overhang": .2,
                                    "at": [P(CX + sx * (HC + SQZ) / 2, SQH, sz * (HC + SQZ) / 2)]}, about="the side bays' low hips" if i == 0 else None)
# the drum's base over the roofs, the drum, the dome, the lantern
YD0 = SPR + HC + .4                                   # the pendentives' deck
YD1 = BT + 9.4                                        # the base's top over the roofs
add("dome base", {"type": "prism", "plan": {"rect": [25.0, 25.0], "well": {"radius": HC, "sides": 16}}, "height": r4(YD1 - YD0), "flatRoof": True,
                  "courses": {"plinth": False, "strings": False, "cornice": True}, "at": [P(CX, YD0, 0)]},
    about="the drum's high SQUARE base over the crossing, standing clear above the cross's roofs (their gables end inside it)")
DD = {"R": HC, "dt": 1.6, "H": 16.0, "n": 16, "every": 2, "winW": 2.4, "winSill": 2.4, "winH": 6.2, "profile": "semicircular", "domeT": .9,
      "ribsN": 16, "ribW": .7, "lanternR": 3.6, "lanternH": 11.7, "lanternSides": 8, "lanternCapR": 2.8, "lanternDrumH": 2.4,
      "lucN": 8, "lucW1": .7, "lucW2": .6}
add("dome", {"type": "component", "use": "components/drum-dome", "params": DD, "at": [P(CX, YD1, 0)],
             "build": ["drum", "drum piers", "dome", "ribs", "lucarnes 1", "lucarne roofs 1", "lucarnes 2", "lucarne roofs 2",
                       "ribbed lantern", "lantern spire", "lantern ball", "lantern cross", "lantern cross arm", "interior"]},
    about="THE DOME: the drum of eight windows between paired Doric pilasters, the ribbed dome with its little lucarnes, the lantern, "
          "its spire, the ball and the cross, 92 m over the Lonja")
SPA = 2 * math.pi / 8
add("drum spurs", box(2.6, 2.0, 16.0, [P(CX + (HC + 2.4) * math.sin(SPA * (k + .5)), YD1, (HC + 2.4) * math.cos(SPA * (k + .5)), SPA * (k + .5)) for k in range(8)]),
    about="the drum's spurs between the windows, a pair of Doric pilasters on each")
add("drum pilasters", box(.8, .5, 15.0, [P(CX + (HC + 3.55) * math.sin(SPA * (k + .5)) + s * .75 * math.cos(SPA * (k + .5)), YD1,
                                           (HC + 3.55) * math.cos(SPA * (k + .5)) - s * .75 * math.sin(SPA * (k + .5)), SPA * (k + .5)) for k in range(8) for s in (-1, 1)]))
add("drum cornice", {"type": "ring", "count": 16, "rOuter": r4(HC + 3.9), "rInner": r4(HC + 1.5), "height": 1.0, "y": r4(YD1 + 15.0), "turn": .5, "solid": True,
                     "place": [P(CX, 0, 0)]})

# ================================================================ THE PATIO DE LOS EVANGELISTAS: the great cloister
E0, EZ0, E1, EZ1 = EVANG
add("cloister floor", {"type": "prism", "plan": {"rect": [r4(CLR[2] - CLR[0]), r4(CLR[3] - CLR[1])]}, "height": r4(GL - F0), "walked": True,
                       "at": [P((CLR[0] + CLR[2]) / 2, F0, (CLR[1] + CLR[3]) / 2)]},
    about="the PATIO DE LOS EVANGELISTAS (surveyed 45.4 m square): its galleries' floor and the garden of box hedges")
NB = 9
AT = 1.2                                              # the arcades' thickness
def arcade(L):
    bay = (E1 - E0) / NB
    xs = [-L / 2 + (L - (E1 - E0)) / 2 + bay * (k + .5) for k in range(NB)]
    return [{"h": 7.0, "openings": [arch(x, 3.0, 0, 4.9, glass=False) for x in xs]},
            {"openings": [arch(x, 2.6, 1.0, 4.6, glass=False) for x in xs]}]
for nm, L, at in (("north", E1 - E0 + 2 * AT, P((E0 + E1) / 2, GL, EZ0, 0)), ("south", E1 - E0 + 2 * AT, P((E0 + E1) / 2, GL, EZ1, PI)),
                  ("west", EZ1 - EZ0, P(E0, GL, (EZ0 + EZ1) / 2, Q)), ("east", EZ1 - EZ0, P(E1, GL, (EZ0 + EZ1) / 2, -Q))):
    add(f"cloister {nm}", {"type": "wall", "width": r4(L), "thickness": AT, "height": r4(CLO - GL), "tiers": arcade(L),
                           "orders": [{"tier": 0, "kind": "doric", "proj": .4}, {"tier": 1, "kind": "ionic", "proj": .35}],
                           "courses": {"plinth": True, "strings": False, "cornice": True}, "at": [at]},
        about="the cloister's ARCADES (Herrera): Doric below, Ionic above, nine bays a side" if nm == "north" else None)
# the galleries: the upper one's floor, the roofs over both, the stair between them
GAL = [(CLR[0], CLR[1], CLR[2], EZ0 - AT), (CLR[0], EZ1 + AT, CLR[2], CLR[3]), (CLR[0], EZ0 - AT, E0 - AT, EZ1 + AT), (E1 + AT, EZ0 - AT, CLR[2], EZ1 + AT)]
YU = GL + 7.0
cs, CSL = top_flight(E1 - 2.0, CLR[1] + 1.1, "+x", GL, YU, 2.0, run=.3, rise=.18, about="the stair to the upper gallery")
add("cloister stair", cs)
CSH = (E1 - 2.0 - CSL - .2, CLR[1], E1 - 2.0, CLR[1] + 2.2)
for i, (a, b, c, d) in enumerate(r for g in GAL for r in tiles(*g, [CSH])):
    add(f"upper gallery {i + 1}", box(c - a, d - b, .5, [P((a + c) / 2, YU - .5, (b + d) / 2)]), about="the upper gallery's floor" if i == 0 else None)
for i, (a, b, c, d) in enumerate(GAL):
    add(f"gallery roof {i + 1}", box(c - a, d - b, .6, [P((a + c) / 2, CLO, (b + d) / 2)], flatRoof=True), about="the galleries' leads" if i == 0 else None)
    add(f"gallery {i + 1}", {"type": "interior", "plan": {"rect": [r4(c - a), r4(d - b)]}, "height": r4(CLO - GL), "at": [P((a + c) / 2, GL, (b + d) / 2)]})
add("cloister balustrade", box(r4(E1 - E0 + 2 * AT), .4, 1.6, [P((E0 + E1) / 2, CLO, EZ0 - AT / 2, 0), P((E0 + E1) / 2, CLO, EZ1 + AT / 2, 0)]))
add("cloister balustrade 2", box(r4(EZ1 - EZ0), .4, 1.6, [P(E0 - AT / 2, CLO, (EZ0 + EZ1) / 2, Q), P(E1 + AT / 2, CLO, (EZ0 + EZ1) / 2, Q)]))
# the passage from the church's south door to the cloister
add("passage floor", box(6.0, CLR[1] - SQZ, GL - F0, [P(PSX, F0, (SQZ + CLR[1]) / 2)], walked=True))
add("passage ceiling", box(6.0, CLR[1] - SQZ, EH - GL - 5.0, [P(PSX, GL + 5.0, (SQZ + CLR[1]) / 2)], flatRoof=True))
add("passage", {"type": "interior", "plan": {"rect": [6.0, r4(CLR[1] - SQZ)]}, "height": 5.0, "at": [P(PSX, GL, (SQZ + CLR[1]) / 2)]},
    about="the passage from the church to the cloister (the sacristy's corridor)")
# the TEMPLETE DE LOS EVANGELISTAS in the middle: octagonal, four arches, its dome and lantern; the evangelists; four pools
TR = 4.95
add("templete steps", {"type": "prism", "plan": {"sides": 8, "radius": 6.4}, "height": .5, "flatRoof": True, "at": [P(TC[0], GL, TC[1], PI / 8)]},
    about="the TEMPLETE DE LOS EVANGELISTAS (Herrera; surveyed octagon 9.2 m across) on its steps")
add("templete", {"type": "ring", "count": 8, "rOuter": TR, "rInner": r4(TR - .9), "height": 7.0, "y": r4(GL + .5), "turn": .5, "every": 2, "offset": 0,
                 "opening": {"width": 2.4, "sill": 0, "springing": 4.4, "head": ROUND}, "glass": False, "place": [P(TC[0], 0, TC[1])]},
    about="its octagon: an arch on four faces, the evangelists' niches on the others")
add("templete entablature", {"type": "ring", "count": 8, "rOuter": r4(TR + .4), "rInner": r4(TR - .9), "height": 1.0, "y": r4(GL + 7.5), "turn": .5, "solid": True,
                             "place": [P(TC[0], 0, TC[1])]})
add("templete dome", {"type": "dome", "radius": r4(TR - .2), "thickness": 0, "sides": 16, "head": {"profile": "semicircular"}, "at": [P(TC[0], GL + 8.5, TC[1])]})
add("templete lantern", {"type": "prism", "plan": {"sides": 8, "radius": 1.0}, "height": 2.2, "at": [P(TC[0], GL + 8.5 + TR - .5, TC[1], PI / 8)]})
balls(add, "templete ball", [[TC[0], GL + 8.5 + TR - .5 + 2.2 + .45, TC[1]]], .5, sides=12)
add("templete cross", box(.12, .12, 1.4, [P(TC[0], GL + 8.5 + TR + 2.2 + .3, TC[1])]))
EV = []
for k in range(4):
    ang = Q * k + PI / 4
    x, z = TC[0] + (TR + .9) * math.sin(ang), TC[1] + (TR + .9) * math.cos(ang)
    EV.append((x, z, ang))
add("evangelists' pedestals", box(1.2, 1.2, 1.0, [P(x, GL + .5, z, a) for x, z, a in EV]))
for i, (x, z, a) in enumerate(EV):
    add(f"evangelist {i}", ST.statue((x, GL + 1.5, z), kind="man", style="roman", stone="marble", scale=1.25, seed=21 + i,
                                     face=r4(PI / 2 - a), hold={"R": "items/tools/book"}))
D.parts["evangelist 0"]["_about"] = "the four EVANGELISTS (Monegro) with their books, at the templete's sides"
add("pools", box(5.2, 5.2, .6, [P(x, GL, z, PI / 4) for x, z in POOLS]), about="the four pools at the templete's sides (surveyed)")
add("pool water", box(4.6, 4.6, .02, [P(x, GL + .45, z, PI / 4) for x, z in POOLS]))
hg = {}
for a, b, c, d in HEDGES_CLOISTER:
    hg.setdefault((r4(round(c - a, 1)), r4(round(d - b, 1))), []).append(P((a + c) / 2, GL, (b + d) / 2))
for i, ((w, l), at) in enumerate(sorted(hg.items())):
    add(f"cloister hedges {i + 1}", box(w, l, .8, at), about="the box hedges of the cloister's garden (surveyed)" if i == 0 else None)
# THE JARDIN DE LOS FRAILES and the king's gardens: equal square parterres of box on one grid parallel to the fronts, four
# beds a square round a little round basin, gravel walks between (the real ones are box in patterns; here plain beds)
PQ, PG = 12.0, 16.0                                   # a parterre's side, the grid's pitch (4 m walks)
OUT = [(X0 - 3, Z0 - 3, X1 + 3, Z1 + 3), (X0, 114.0, X0 + 24.0, 130.0)] + [(a - 3, b - 3, c + 3, d + 3) for a, b, c, d in HANDLE]
def clear(x, z):
    a, b, c, d = x - PQ / 2, z - PQ / 2, x + PQ / 2, z + PQ / 2
    return a >= X0 and c <= GX1 - 2 and b >= Z0 + 2 and d <= GZ1 - 2 and not any(a < r[2] and c > r[0] and b < r[3] and d > r[1] for r in OUT)
PARTERRES = [(r4(X0 + 10 + PG * i), r4(Z0 + 10 + PG * j)) for i in range(14) for j in range(16) if clear(X0 + 10 + PG * i, Z0 + 10 + PG * j)]
BQ = (PQ - 2.0) / 2                                   # a bed's side (a 2 m cross walk through each square)
add("garden hedges", box(BQ, BQ, .6, [P(x + sx * (BQ / 2 + 1.0), G0, z + sz * (BQ / 2 + 1.0)) for x, z in PARTERRES for sx in (-1, 1) for sz in (-1, 1)]),
    about="the box PARTERRES of the Jardin de los Frailes (south) and the king's garden (east): equal squares in rows along the fronts")
add("garden basins", {"type": "prism", "plan": {"sides": 8, "radius": .9}, "height": .45, "at": [P(x, G0, z) for x, z in PARTERRES]},
    about="a little round basin in the middle of each parterre")
add("garden basin water", {"type": "prism", "plan": {"sides": 8, "radius": .7}, "height": .02, "flatRoof": True, "at": [P(x, G0 + .45, z) for x, z in PARTERRES]})

# ================================================================ ORDER AND OUTPUT
def ykey(n):
    d = D.parts[n]
    if d["type"] == "marker": return 999
    if d["type"] in ("barrel", "pendentives"): return d["springing"]
    if d["type"] == "flight": return d["base"] + .01
    return min(p[1] for p in d["at"]) if d.get("at") else d.get("y", 0)
D.build.sort(key=ykey)
D.first([n for n in D.build if n.startswith("gardens ")])
def after(n, m):
    D.build.remove(n); D.build.insert(D.build.index(m) + 1, n)
for n in [k for k in D.build if k.startswith("pendentives")]:
    after(n, "crossing piers")
after("royal arms", "frontispiece upper")
for n in reversed(("arms shield", "arms shield point", "arms shield tip", "arms quarters", "arms crown", "arms crown points")): after(n, "royal arms")
TOP = None
about = ("EL ESCORIAL (Juan Bautista de Toledo and Juan de Herrera, 1563-84) on its surveyed plan: the gridiron of granite ranges, 207 x 162 m, round "
         "its sixteen courts, small windows in rows, steep slate roofs with dormers, the four corner towers with their slate chapiteles, ball and cross; "
         "the west front's frontispiece and the vestibule under the library (the Salon de los Frescos, barrel-vaulted); the Patio de los Reyes and the "
         "basilica's front with the six kings between the bell towers; the basilica -- atrium, sotocoro and coro alto, the Greek cross on four piers, "
         "the dome on its drum 92 m to the cross, the capilla mayor with its retablo; the Patio de los Evangelistas with its templete; the king's palace "
         "round the church's head; the Lonja and the gardens. Plan from OpenStreetMap, " + ATTRIBUTION + ". (code/tools/archgen/escorial.py)")
D.write(f"assets/architecture/{NAME}.json", "El Escorial", about, era="1563-1584", region="Spain")
SLATE = [n for n in D.build if ("roof" in n and "gallery roof" not in n and "presbytery" not in n) or n.endswith(" spire") or "caps" in n or n == "dormers"]
GOLD = [n for n in D.build if n.endswith((" ball", " cross", " cross arm", " spike", " spikes", " crosses", " cross arms")) or (n.endswith(" balls") and "finials" not in n)]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "El Escorial", "building": f"architecture/{NAME}",
    "_about": "El Escorial (code/tools/archgen/escorial.py): grey granite of the Guadarrama, the windows small and dark in rows, slate roofs, spires and dormers, "
              "the dome's lead, gilded balls and crosses; inside, white and grey marble floors, the library's painted vault and its walnut cases, the "
              "retablo's red jasper and gilt bronze.",
    "stone": {"color": "#a9a69b", "accent": "#94918a", "pat": "ashlar"},
    "rules": [
        {"parts": ["dormers windows"], "color": "#26282b", "accent": "#1b1d1f", "pat": "plaster", "_about": "the dormers' windows"},
        {"parts": ["dormers"], "pattern": "roofs/slate", "palette": "slate", "moss": False, "_about": "the dormers' slate cheeks"},
        {"parts": SLATE, "pattern": "roofs/slate", "palette": "slate", "moss": False, "_about": "the slate"},
        {"parts": ["dome/dome", "dome/ribs", "dome/lucarne roofs 1", "dome/lucarne roofs 2", "dome/ribbed lantern/cap", "dome/ribbed lantern/cap ribs", "tower lantern caps"],
         "side": "out", "pattern": "roofs/sheet metal", "palette": "lead", "moss": False, "_about": "the dome's lead"},
        {"parts": ["dome/dome"], "side": "in", "color": "#d8d2c2", "accent": "#c4bca8", "pat": "plaster", "moss": False,
         "_about": "the dome's inside: whitened, as Herrera left it"},
        {"parts": GOLD + ["dome/lantern ball", "dome/lantern cross", "dome/lantern cross arm", "dome/lantern spire"],
         "pattern": "materials/metal", "palette": "bronze", "moss": False, "_about": "the balls, crosses, spikes and the kings' crowns: gilt"},
        {"parts": [n for n in D.build if n.startswith("gardens ")], "surface": "floor", "pattern": "stone/sand", "palette": "gravel", "_about": "the gardens' gravel"},
        {"parts": [n for n in D.build if "hedges" in n], "color": "#3f5a2e", "accent": "#2f4622", "pat": "plaster", "moss": False,
         "_about": "the box hedges"},
        {"parts": ["gridiron", "gridiron bars", "gridiron handle", "arms quarters", "arms crown points"], "color": "#5f5f5c", "accent": "#555552", "pat": "plaster", "moss": False,
         "_about": "the gridiron's and the arms' charges picked out darker (weathered granite)"},
        {"parts": ["arms shield", "arms shield point", "arms shield tip", "arms crown"], "color": "#c4c1b6", "accent": "#b5b2a8", "pat": "plaster", "moss": False,
         "_about": "the shield and crown in paler, finer stone"},
        {"parts": ["frontispiece frieze"], "color": "#7e7d79", "accent": "#72716d", "pat": "ashlar", "moss": False, "_about": "the metopes, darker between the triglyphs"},
        {"parts": ["pool water", "garden basin water"], "color": "#2d4a55", "accent": "#21363e", "pat": "plaster", "_about": "the pools' water"},
        {"parts": ["lonja west", "lonja north", "patio de los reyes", "cloister floor", "passage floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite",
         "_about": "the granite paving of the Lonja and the courts"},
        {"parts": ["church floor 1", "church floor 2", "church floor 3", "presbytery floor", "presbytery steps", "upper gallery 1"], "surface": "floor", "pattern": "floors/checker", "palette": "marble-grey",
         "_about": "the church's white and grey marble floor"},
        {"parts": [n for n in D.build if n.startswith("library floor")], "surface": "floor", "pattern": "floors/checker diagonal", "palette": "marble-bw",
         "_about": "the library's marble floor"},
        {"parts": ["library vault"], "side": "in", "pattern": "painted/caisson", "moss": False, "_about": "the library's vault frescoed (Tibaldi)"},
        {"parts": ["bookcases"], "pattern": "timber/books", "moss": False, "_about": "the bookcases"},
        {"parts": ["library tables", "coro stalls", "coro organs"], "pattern": "timber/wood", "palette": "walnut", "moss": False, "_about": "walnut"},
        {"parts": ["retablo", "retablo cornices", "retablo top", "tabernacle", "royal cenotaphs"], "pattern": "stone/marble", "palette": "pilar-jasper", "moss": False,
         "_about": "the retablo's and the cenotaphs' jasper and marble"},
        {"parts": ["retablo columns"], "pattern": "stone/marble", "palette": "pilar-jasper", "moss": False},
        {"parts": RANGES + HRANGES + ["library west wall", "corner towers", "north bell tower", "south bell tower"], "side": "out", "surface": "wall", "pattern": "materials/punched windows",
         "palette": "escorial-granite", "scale": 1.2, "moss": False, "_about": "the granite fronts, their small windows in rows (thousands of them)"},
        {"pattern": "stone/ashlar", "palette": "escorial-granite", "moss": False, "_about": "the grey granite of the Guadarrama in its courses, the same stone as the fronts"}]})
print(NAME, "corner towers %.1f bell towers %.1f over the Lonja; parts %d" % (CT_TOP - GL, BELL_TOP - GL, len(D.parts)),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
