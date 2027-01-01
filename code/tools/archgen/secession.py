# THE SECESSION BUILDING, Vienna (Joseph Maria Olbrich, 1897-98): the exhibition house of the Vienna Secession on the
# Friedrichstrasse at the Karlsplatz end of the Naschmarkt -- white rendered walls in pure cubic masses, the "square as
# the basic motif" in plan; a representative ENTRANCE block and a plain EXHIBITION wing behind, lit only from above.
#
# PLAN from OpenStreetMap (way 25371168 "Secession", (c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/
# secession.json), turned 43.1 degrees so the building's axis is the asset's: +z is the entrance front on the
# Friedrichstrasse (south-east), -z the rear toward the Getreidemarkt; -x the Naschmarkt side (south-west). The outline,
# 987 m2 (the Secession gives "about 1,000 m2", 40 x 30 m): the FRONT 25.5 m wide and 9.5 m deep (the entrance block
# and its two wings), the EXHIBITION WING 30.2 m wide and 20.4 m deep behind it, and a 21 m wide, 6.2 m deep TRANSVERSE
# WING at the rear (the basilica's "transept at the far end").
# FACTS (secession.at "The building", vielfaltdermoderne.de, de.wikipedia "Wiener Secessionsgebaeude"): the DOME 8.5 m
# across, of gilded wrought-iron laurel -- 2,500 leaves and 311 berries since the 2018 regilding (3,000 leaves is the
# figure often given), on an iron frame, held between FOUR PYLONS; the motto "DER ZEIT IHRE KVNST / DER KVNST IHRE
# FREIHEIT" in gold under the dome; "VER SACRUM" to the left of the entrance; the THREE GORGON masks over the door
# (Othmar Schimkowitz: painting, sculpture, architecture); laurel on the front pilasters and in the entrance recess;
# Moser's OWLS on the side facades; Robert Oerley's two plant BOWLS on bronze TURTLES flanking the entrance stair;
# the bronze doors (Georg Klimt); Arthur Strasser's MARK ANTONY on his chariot drawn by lions, bronze, beside the
# building; the exhibition hall top-lit under a glass roof with a translucent ceiling below it (no side windows);
# KLIMT'S BEETHOVEN FRIEZE (1902) in the basement: 34.14 m long, 2.15 m high, round three walls of its room (two long
# walls of 13.9 m and the end wall of 6.3 m between them).
# DRAWN: the dome's leaves as 1,250 of about twice the real leaf's area, laid along its ribs and hoops (half the triangles).
# ESTIMATED (from photographs): the heights -- the wings and the hall 9.3 m, the entrance block 12 m, the pylons 15.4 m,
# the dome's top 19.5 m; the pylons 2.7 m square; the entrance recess 1.9 m deep; the rooms inside (vestibule, the
# two wing rooms, the stair down in the left wing, the hall under its translucent ceiling, the transverse hall); the
# basement foyer; Mark Antony's group drawn simply (lions and chariot as masses, the figure a statue marker).
# NOT BUILT: Moser's wreath-bearers on the rear facade, Hoffmann's linear ornament on the side walls; the 1963 upper
# floor over the entrance hall (the Grafisches Kabinett); the lift of 2018.
# WALKED: the pavement round it, the steps up between the turtle bowls, the recess and the bronze doors (open) into the
# VESTIBULE; from it into the two wing rooms and through to the MAIN HALL under its glass ceiling and the TRANSVERSE
# HALL; in the left wing the stair (a dog-leg, 36 risers) down to the basement FOYER and the BEETHOVEN FRIEZE room.
#     python3 code/tools/archgen/secession.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, tiles, split, at, door
from stairs import top_flight, dogleg
from osmplan import Site, ATTRIBUTION
from statuary import statue, FACE_PZ
from shapes import inset_points
from jugendstil import (face_pt, lettering, Strokes, Leaves, Figures, laurel_tree, festoon, leaf_band, owl, gorgon,
                        leaf_dome, turtle_bowl, balls, wreath_bearer, frieze_figure)

D = Doc(); add = D.add
NAME = "secession-building"
FLAT = {"profile": "flat"}

# ---- the survey: OSM's outline in the building's frame ------------------------------------------------------------
S = Site("secession", origin=(48.2005028, 16.3657624), yaw=43.1)
OUT = S.outline(name="Secession")
XC = (max(p[0] for p in OUT) + min(p[0] for p in OUT)) / 2               # (the mapped outline's axis is 0.5 m off: centred)
OUT = [(x - XC, z) for x, z in OUT]
def fit(sel, k, f):
    return r4(f([p[k] for p in OUT if sel(p)]))
half = lambda v: (max(v) - min(v)) / 2
mean = lambda v: sum(v) / len(v)
FZ = fit(lambda p: p[1] > 15, 1, mean)                                      # the front             18.46
WX = fit(lambda p: p[1] > 12, 0, half)                                      # the front's half-width 12.8
HX = fit(lambda p: abs(p[0]) > 14, 0, half)                                 # the hall's half-width  15.1
AX = fit(lambda p: p[1] < -15, 0, half)                                     # the rear wing's       10.47
ZS = fit(lambda p: abs(p[0]) > 14 and p[1] > 0, 1, mean)                    # the step at the hall's front  8.93
ZR = fit(lambda p: abs(p[0]) > 14 and p[1] < 0, 1, mean)                    # at its rear          -11.46
ZB = fit(lambda p: p[1] < -15, 1, mean)                                     # the back            -17.64

G = .3                                  # the pavement's top
FL = 1.2                                # the floor: five steps up
T = .6                                  # the outer walls
HW = 9.3                                # the wings' and the hall's walls' head
HC = 12.0                               # the entrance block's
PT = 15.4                               # the pylons' tops (their caps over)
BF = -5.0                               # the basement's floor

# ---- the ground ------------------------------------------------------------------------------------------------------
FOOT = [(-WX, ZS, WX, FZ), (-HX, ZR, HX, ZS), (-AX, ZB, AX, ZR)]          # the outline as three rectangles (x0, z0, x1, z1)
PAVE = split(tiles(-34.0, -32.0, 34.0, 36.0, FOOT), 18.0)
D.slabs("pavement", PAVE, 0, h=G, walked=True, railing=False,
        about="the pavements of the Friedrichstrasse (front) and round the building, the forecourt with the steps")

# ---- the basement: the foyer under the entrance block and the Beethoven Frieze room under the hall ---------------------
# (an enclosure's plan is its walls' OUTER face: they stand inward of it)
BT = .4
FRX = 3.15 + BT                         # the frieze room's walls' outer face (6.3 m inside)
FRZ0 = -8.9 - BT                        # its end wall's (13.9 m long walls)
FOZ = 5.2                               # where the foyer begins
BPLAN = [[-12.2, 17.8], [FRX, 17.8], [FRX, FRZ0], [-FRX, FRZ0], [-FRX, FOZ], [-12.2, FOZ]]
add("basement floor", {"type": "prism", "plan": {"points": [[-12.2, 17.8], [FRX, 17.8], [FRX, FRZ0], [-FRX, FRZ0], [-FRX, FOZ], [-12.2, FOZ]]},
                       "height": .3, "flatRoof": True, "walked": True, "railing": False, "at": [[0, BF - .3, 0, 0]]},
    about="the basement's floor")
add("basement", {"type": "enclosure", "plan": {"points": BPLAN}, "thickness": BT, "height": r4(-BF), "interior": True, "openings": [], "at": [[0, BF, 0, 0]]},
    about="the basement: the lower FOYER under the entrance block, the stair from the left wing coming down into it, and "
          "opening from it the BEETHOVEN FRIEZE room under the hall, 13.9 x 6.3 m")
# the frieze: 2.15 m high round the room's three walls, its foot 2.65 m over the floor
FH, FY = 2.15, BF + 2.65
add("beethoven frieze sides", {"type": "box", "width": .05, "length": 13.9, "height": FH,
                               "at": [[r4(s * (3.15 - .025)), r4(FY), r4(-8.9 + 6.95), 0] for s in (-1, 1)]},
    about="KLIMT'S BEETHOVEN FRIEZE (1902): the long walls -- left, the Longing for Happiness, the knight in golden armour; "
          "right, the Longing finding repose in Poetry, the choir of angels and the Kiss (Freude, schoener Goetterfunken)")
add("beethoven frieze end", {"type": "box", "width": 6.3, "length": .05, "height": FH, "at": [[0, r4(FY), r4(-8.9 + .025), 0]]},
    about="the end wall: the Hostile Powers -- Typhoeus, the gorgons, Sickness, Madness, Death")
add("beethoven frieze rails", {"type": "box", "width": .06, "length": 13.9, "height": .06,
                               "at": [[r4(s * (3.15 - .03)), r4(FY - .1), r4(-8.9 + 6.95), 0] for s in (-1, 1)]},
    about="the slim rails under it")

# ---- the building's floor: one slab from the ground to the floor (its edge the plinth), the stair well cut through it --
SW = 1.4; SGAP = .2; SRUN = .27; NR = 36
SRISE = (FL - BF) / NR
SX0 = -11.0                              # the lower flight's middle (x)
SZ0 = 16.0                               # its foot (z): it climbs toward -z
SL = NR // 2 * SRUN; SDEP = 1.3
WELL = (SX0 - SW / 2, SZ0 - SL - SDEP, SX0 + SW / 2 + SGAP + SW, SZ0)       # the stair's well (x0, z0, x1, z1)
FLOOR = []
for r in FOOT:
    FLOOR += tiles(*r, [WELL] if r[3] > WELL[1] and r[1] < WELL[3] and r[0] < WELL[0] else [])
D.slabs("floor", split(FLOOR, 16.0), 0, h=FL, walked=True, railing=False,
        about="the building's floor, 1.2 m over the pavement, its edge the plain granite plinth")

# ---- the outer walls on the outline ---------------------------------------------------------------------------------
c = T / 2
SHELL = [[-WX, FZ], [WX, FZ], [WX, ZS], [HX, ZS], [HX, ZR], [AX, ZR], [AX, ZB], [-AX, ZB], [-AX, ZR], [-HX, ZR], [-HX, ZS], [-WX, ZS]]
SHELL = [[r4(x), r4(z)] for x, z in SHELL]
PX0, PX1 = 3.7, 6.45                     # the pylons across: inner and outer faces (2.75 m square)
PXA = 6.4                                # the entrance block's (and its attic's) half-width, just inside the pylons
PZ1 = FZ + .25                           # the pylons' front (standing .25 proud of the front)
PZ0 = PZ1 - 2.71                         # the recess's back wall's back
PL = 2.76                                # the pylons' depth (their backs just behind it)
RECESS = PZ0 + T                         # the recess's back wall's face
PORTAL_H = 7.6
add("walls", {"type": "enclosure", "plan": {"points": SHELL}, "thickness": T, "height": r4(HW - FL), "interior": True, "glass": False, "beam": 13,
              "openings": [], "faces": {"0": [{"at": 0, "width": r4(2 * PX0 + .2), "sill": 0, "springing": PORTAL_H, "head": FLAT, "glass": False}]},
              "at": [[0, FL, 0, 0]]},
    about="the outer walls, white render on the OSM outline: no windows -- the hall is lit from above; the entrance recess "
          "cut into the front between the pylons")

# ---- the entrance block: the vestibule between the pylons, its walls carrying the attic and the dome -------------------
EX = PXA - c                             # its side walls' middle (x)
ZBK = PZ0 - 7.5                          # the rear pylons' front face: the dome's square between the four
RZ0 = ZBK - 2.7                          # the rear pylons' back = the entrance block's back
VZ = 9.7                                 # the vestibule's back wall (middle)
def iwall(name, a, b, t, y0, h, ops, about=None):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    yaw = math.atan2(-(b[1] - a[1]), b[0] - a[0])
    mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    d = {"type": "wall", "width": r4(L), "height": r4(h), "thickness": t, "glass": False, "interior": True, "beam": 13,
         "openings": [{**q, "at": r4(L / 2 + q["at"])} for q in ops], "at": [[r4(mx + t / 2 * math.sin(yaw)), r4(y0), r4(mz + t / 2 * math.cos(yaw)), r4(yaw)]]}
    if about: d["_about"] = about
    return add(name, d)
# (an opening's `at` here runs from the wall's middle toward its b end; a `wall` part counts it from its a end)
for s, nm in ((-1, "left"), (1, "right")):
    a, b = (s * EX, FZ - T), (s * EX, RZ0 + c)
    mid = (a[1] + b[1]) / 2
    iwall(f"entrance block {nm} wall", a, b, T, FL, HW - FL,
          [{"at": r4(mid - 12.6), "width": 1.6, "sill": 0, "springing": 3.2, "head": FLAT, "glass": False},
           {"at": r4(mid - 7.35), "width": 1.8, "sill": 0, "springing": 6.2, "head": FLAT, "glass": False}],
          about="the entrance block's side walls: a door from the vestibule into each wing; behind, a tall opening from the "
                "hall's front bay into its side" if s < 0 else None)
iwall("vestibule back wall", (-EX + c, VZ), (EX - c, VZ), T, FL, HW - FL,
      [{"at": 0, "width": 4.4, "sill": 0, "springing": 5.4, "head": FLAT, "glass": False}],
      about="the vestibule's back wall, its wide doorway into the hall")
iwall("entrance block back wall", (-EX + c, RZ0 + c), (EX - c, RZ0 + c), T, FL, HW - FL,
      [{"at": 0, "width": 10.2, "sill": 0, "springing": 6.6, "head": FLAT, "glass": False}],
      about="the entrance block's back wall over the hall: a beam of wall on two short piers")
add("recess back wall", {"type": "box", "width": r4(2 * PX0 + .1), "length": T, "height": r4(PORTAL_H),
                         "at": [[0, FL, r4(PZ0 + T / 2), 0]]}, about="the back of the entrance recess, the doorway cut in it")
add("portal soffit", {"type": "box", "width": r4(2 * PX0 + .1), "length": r4(FZ - PZ0 - T), "height": r4(HW - FL - PORTAL_H),
                      "at": [[0, r4(FL + PORTAL_H), r4((FZ - T + PZ0) / 2), 0]]}, about="the recess's ceiling")
# the doorway: a gap in the recess wall's box is a part of its own -- the wall in three pieces round it
DW, DH = 3.2, 4.6
D.parts["recess back wall"].update({"width": r4(PX0 + .05 - DW / 2), "at": [[r4(s * (DW / 2 + (PX0 + .05 - DW / 2) / 2)), FL, r4(PZ0 + T / 2), 0] for s in (-1, 1)]})
add("door head", {"type": "box", "width": DW, "length": T, "height": r4(PORTAL_H - DH), "at": [[0, r4(FL + DH), r4(PZ0 + T / 2), 0]]},
    about="the wall over the bronze doors")
# the bronze doors, standing open against the vestibule's walls, and their ornament
add("bronze doors", {"type": "box", "width": .09, "length": r4(DW / 2), "height": DH,
                     "at": [[r4(s * (DW / 2 + .05)), FL, r4(PZ0 - DW / 4), 0] for s in (-1, 1)]},
    about="the bronze doors (Georg Klimt), standing open")
dorn = []
for s in (-1, 1):
    x = s * (DW / 2 + .005 - .02)
    z0, z1 = PZ0 - .1, PZ0 - DW / 2 + .1
    for k in range(5):
        y = FL + .5 + k * .95
        dorn.append([[r4(x), r4(y), r4(z0)], [r4(x), r4(y), r4(z1)]])
    for zz in (z0 + .15, (z0 + z1) / 2, z1 - .15):
        dorn.append([[r4(x), r4(FL + .3), r4(zz)], [r4(x), r4(FL + DH - .3), r4(zz)]])
add("door ornament", {"type": "bars", "w": .05, "h": .05, "paths": dorn}, about="their raised ornament: a grid of bands and laurel bosses")

# the wings' rooms: a wall between each wing and the hall (a door through), the left wing's stair well
for s, nm in ((-1, "left"), (1, "right")):
    iwall(f"{nm} wing back wall", (s * (EX + c), ZS - c), (s * (WX - T), ZS - c), T, FL, HW - FL,
          [{"at": r4(-((WX - T) - (EX + c)) / 2 + 1.25), "width": 1.4, "sill": 0, "springing": 3.0, "head": FLAT, "glass": False}],
          about="the wings' back walls, a door from each into the hall" if s < 0 else None)

# ---- the stair down: a dog-leg in the left wing, from the basement foyer to the floor ---------------------------------
sh = SW / 2 + SGAP / 2
st = dogleg(r4(SRISE), SRUN, NR // 2, SW, SGAP, SDEP, sh, [r4(SX0), BF, r4(SZ0), r4(math.pi / 2)], then_depth=1.0)
st["_about"] = "the stair down to the Beethoven Frieze: a dog-leg in the left wing, 36 risers, the landing at the back"
add("basement stair", st)
# the well's railing: along its front edge over the lower flight and down the upper flight's open side
RY = FL + 1.0
rail = [[[r4(WELL[0]), RY, r4(WELL[3])], [r4(SX0 + SW / 2 + SGAP / 2), RY, r4(WELL[3])]],
        [[r4(WELL[2]), RY, r4(WELL[3])], [r4(WELL[2]), RY, r4(WELL[1])]],
        [[r4(WELL[0]), RY, r4(WELL[1])], [r4(WELL[2]), RY, r4(WELL[1])]],
        [[r4(WELL[0]), RY, r4(WELL[3])], [r4(WELL[0]), RY, r4(WELL[1])]]]
for x, z in [(WELL[0], WELL[3]), (SX0 + SW / 2 + SGAP / 2, WELL[3]), (WELL[2], WELL[1]), (WELL[0], WELL[1]), (WELL[2], (WELL[1] + WELL[3]) / 2),
             (WELL[0], (WELL[1] + WELL[3]) / 2)]:
    rail.append([[r4(x), FL, r4(z)], [r4(x), RY, r4(z)]])
add("stair railing", {"type": "bars", "w": .05, "h": .05, "paths": rail}, about="the railing round the stair's well")

# ---- the hall: its translucent ceiling on steel beams, the glass roof over it -----------------------------------------
VH = 8.6                                 # the glass ceiling's underside
HZ0, HZ1 = ZR + T, RZ0                   # the glass ceiling's run (the rear wing's opening to the hall's back wall)
beams = []
nz = 9
for k in range(nz + 1):
    z = HZ0 + .05 + (HZ1 - HZ0 - .1) * k / nz
    beams.append([[r4(-HX + .1), r4(VH - .14), r4(z)], [r4(HX - .1), r4(VH - .14), r4(z)]])
add("ceiling beams", {"type": "bars", "w": .14, "h": .28, "lines": [a + b for a, b in beams]},
    about="the steel beams the glass ceiling lies on, wall to wall")
add("glass ceiling", {"type": "box", "width": r4(2 * (HX - T)), "length": r4(HZ1 - HZ0), "height": .06, "at": [[0, VH, r4((HZ0 + HZ1) / 2), 0]]},
    about="the hall's translucent glass ceiling (the velarium), lit by the glass roof over it")
add("glass ceiling grid", {"type": "bars", "w": .05, "h": .05, "lines":
                           [[r4(x), VH - .02, r4(HZ0), r4(x), VH - .02, r4(HZ1)] for x in [-HX + T + k * (2 * (HX - T)) / 12 for k in range(1, 12)]]},
    about="its glazing bars")
add("glass roof", {"type": "roof", "form": "gable", "width": r4(2 * (HX - c)), "length": r4(RZ0 - (ZR + c)), "pitch": 6, "overhang": .2,
                   "at": [[0, HW, r4((RZ0 + ZR + c) / 2), 0]]},
    about="the glass roof over the exhibition hall: a low gable of glass, the light falling through the ceiling below")
# the rear (transverse) wing: open to the hall through a wide opening, a flat ceiling under its roof
iwall("transverse hall wall", (-AX + c, ZR + c), (AX - c, ZR + c), T, FL, HW - FL,
      [{"at": 0, "width": 12.0, "sill": 0, "springing": 6.6, "head": FLAT, "glass": False}],
      about="the opening from the main hall into the transverse hall at its far end")
# the flat roofs: over the wings and the hall's front bays, over the transverse wing
ROOFS = [(-WX, ZS, -PXA, FZ), (PXA, ZS, WX, FZ), (-HX, RZ0, -PXA, ZS), (PXA, RZ0, HX, ZS), (-AX, ZB, AX, ZR + .0)]
D.slabs("flat roofs", ROOFS, HW, h=.35, flatRoof=True, about="the flat roofs of the wings, the hall's front bays and the transverse wing")
add("cornice", {"type": "enclosure", "plan": {"points": inset_points(SHELL, -.22)}, "thickness": r4(T + .44), "height": .55, "glass": False, "openings": [],
                "at": [[0, HW, 0, 0]]},
    about="the crowning cornice round the low walls: a plain slab standing .22 m out")

# ---- the attic of the entrance block, the four pylons, the dome --------------------------------------------------------
add("attic", {"type": "box", "width": r4(2 * PXA), "length": r4(FZ - RZ0), "height": r4(HC - HW), "flatRoof": True,
              "at": [[0, HW, r4((FZ + RZ0) / 2), 0]]},
    about="the entrance block's upper storey, over the wings' roofs: the motto on its front")
add("attic cornice", {"type": "enclosure", "plan": {"rect": [r4(2 * PXA + .44), r4(FZ - RZ0 + .44)]}, "thickness": .44, "height": .4, "glass": False, "openings": [],
                      "at": [[0, r4(HC - .4), r4((FZ + RZ0) / 2), 0]]},
    about="its cornice")
PYL = [(s * (PX0 + PX1) / 2, zc) for zc in (PZ1 - PL / 2, ZBK - 1.35) for s in (-1, 1)]
add("front pylons", {"type": "box", "width": r4(PX1 - PX0), "length": PL, "height": r4(PT), "flatRoof": True,
                     "at": [[r4(x), 0, r4(z), 0] for x, z in PYL[:2]]},
    about="the two front PYLONS: the broad piers either side of the entrance, rising from the ground past the cornice")
add("rear pylons", {"type": "box", "width": r4(PX1 - PX0), "length": 2.7, "height": r4(PT - HC), "flatRoof": True,
                    "at": [[r4(x), HC, r4(z), 0] for x, z in PYL[2:]]},
    about="the two rear pylons, standing on the entrance block")
add("pylon caps", {"type": "box", "width": r4(PX1 - PX0 + .5), "length": r4(PL + .5), "height": .4, "flatRoof": True,
                   "at": [[r4(x), PT, r4(z), 0] for x, z in PYL]}, about="their caps, a slab standing out")
add("pylon tops", {"type": "box", "width": r4(PX1 - PX0 - .3), "length": r4(PL - .3), "height": .3, "flatRoof": True,
                   "at": [[r4(x), PT + .4, r4(z), 0] for x, z in PYL]})
add("pylon bands", {"type": "box", "width": r4(PX1 - PX0 + .14), "length": r4(PL + .14), "height": .3,
                    "at": [[r4(x), PT - 1.3, r4(z), 0] for x, z in PYL]}, about="the gilt band round each pylon under its cap")
DZ = (PZ0 + ZBK) / 2                     # the dome's middle, between the four
DR = 4.25                                # 8.5 m across
DY = 15.2
add("dome seat", {"type": "column", "radius": 3.0, "height": .25, "sides": 32, "at": [[0, HC, r4(DZ), 0]]}, about="the ring the dome stands on")
DN, DTOP = leaf_dome(add, "dome", (0, DY, r4(DZ)), DR, HC + .25, leaves=1250, berries=311, seed=1898, L=.56, W=.25, meridians=16, rings=6,
                     about="THE DOME ('the golden cabbage'): an openwork sphere 8.5 m across of gilded wrought-iron laurel on an "
                           "iron frame of ribs and hoops, between the four pylons, the sky showing through")

# ---- the ornament ------------------------------------------------------------------------------------------------------
LV = Leaves("laurel", L=.34, W=.11, T=.04)
STK = Strokes("gilt stems", w=.05, h=.06)
FG = Figures("relief")
# the laurel trees on the front pylons' faces, the crowns spreading under the caps
for s in (-1, 1):
    o = (s * (PX0 + PX1) / 2, 0, PZ1)
    laurel_tree(LV, STK, o, 0, FL + .4, PT - 4.6, 2.3, 3.0, stems=3, seed=7 + s, spread=.6, density=.8)
# laurel up the recess's sides (the pylons' inner faces) and along its head
for s in (-1, 1):
    yaw = -s * math.pi / 2
    o = (s * PX0, 0, FZ - .1)
    for k in range(18):
        LV.leaf(o, yaw, s * (.0 + .25 * (k % 2)) - s * .1, FL + .6 + k * .38, 90 + (25 if k % 2 else -25))
leaf_band(LV, (0, 0, PZ0 + T), 0, -PX0 + .3, PX0 - .3, FL + PORTAL_H - .45, rows=2)
# the three Gorgons over the door, their snakes and laurel round them
o = (0, 0, PZ0 + T)
for k, u in enumerate((-1.55, 0, 1.55)):
    gorgon(FG, STK, o, 0, u, FL + DH + 1.35, S=1.0, seed=3 + k)
leaf_band(LV, o, 0, -PX0 + .3, PX0 - .3, FL + DH + .25, rows=1)
# the motto on the attic between the pylons; VER SACRUM on the left wing
lettering(add, "motto", ["DER ZEIT IHRE KVNST", "DER KVNST IHRE FREIHEIT"], (0, (HW + HC) / 2 - .02, FZ), 0, .5, depth=.05,
          about="the motto in gold: DER ZEIT IHRE KVNST / DER KVNST IHRE FREIHEIT (to the age its art, to art its freedom)")
lettering(add, "ver sacrum", ["VER SACRVM"], (-(PX1 + WX) / 2, HW - 1.9, FZ), 0, .5, depth=.05,
          about="VER SACRUM ('sacred spring', the Secession's name for itself and its journal), left of the entrance")
# the attic's sides: a band of laurel under its cornice
for s in (-1, 1):
    o = (s * PXA, 0, (FZ + RZ0) / 2); yaw = s * math.pi / 2
    # (not where the front pylons stand against it)
    leaf_band(LV, o, yaw, -(FZ - RZ0) / 2 + PL + .3, (FZ - RZ0) / 2 - .5, HC - .75)
# the owls on the wings' side faces, three a side, and festoons of laurel along the hall's sides
for s in (-1, 1):
    o = (s * WX, 0, (FZ + ZS) / 2); yaw = s * math.pi / 2
    for u in (-3.0, 0.0, 3.0):
        owl(FG, STK, o, yaw, u, HW - 3.4, S=1.25)
    leaf_band(LV, o, yaw, -(FZ - ZS) / 2 + .4, (FZ - ZS) / 2 - .4, HW - .55)
    o = (s * HX, 0, (ZS + ZR) / 2)
    n = 7; Lh = ZS - ZR - 1.6
    for k in range(n):
        a = -Lh / 2 + Lh * k / n; b = -Lh / 2 + Lh * (k + 1) / n
        festoon(LV, o, yaw, (a, HW - .7), (b, HW - .7), .7)
# the wings' fronts: a laurel band at their head
for s in (-1, 1):
    leaf_band(LV, (s * (PX1 + WX) / 2, 0, FZ), 0, -(WX - PX1) / 2 + .3, (WX - PX1) / 2 - .3, HW - .55)

# ---- before the door: the steps and Oerley's bowls on turtles -----------------------------------------------------------
add("entrance apron", {"type": "box", "width": r4(2 * PX0), "length": r4(PZ1 - FZ), "height": FL, "walked": True, "railing": False,
                       "at": [[0, 0, r4((FZ + PZ1) / 2), 0]]}, about="the recess's floor carried out level with the pylons")
stp, SLn = top_flight(0, PZ1, "-z", G, FL, 9.0, run=.34, rise=.19, about="the five steps up to the entrance, the whole width between the bowls")
add("entrance steps", stp)
turtle_bowl(add, "plant", [(-6.1, PZ1 + 1.1), (6.1, PZ1 + 1.1)], G, R=.78,
            about="the bronze turtles, three to a bowl (Robert Oerley)")

# ---- Mark Antony's chariot (Arthur Strasser, 1899), beside the building to the right of the entrance (north-east) ---------------------------
MX, MZ = 28.2, 14.9                    # OSM's node "Marc Anton Gruppe" (48.20058, 16.36618): north-east of the front, right of the entrance
PH = .6                                # (a low granite plinth)
add("mark antony plinth", {"type": "box", "width": 3.2, "length": 7.0, "height": PH, "flatRoof": True, "at": [[r4(MX), G, r4(MZ), 0]]},
    about="the granite plinth of Arthur Strasser's MARK ANTONY GROUP (bronze, 1899): the triumvir on his chariot drawn by three lions")
YT = G + PH
# the lions, a little over life size (2.3 m nose to rump), walking abreast with their heads low, the middle one ahead
LIONS = [(MX + dx, MZ + 1.1 + dz) for dx, dz in ((-.95, 0), (0, .35), (.95, 0))]
def lion_at(dx=0, dy=0, dz=0):
    return [[r4(x + dx), r4(YT + dy), r4(z + dz), 0] for x, z in LIONS]
legs = []
for (x, z) in LIONS:
    for lx, lz, step in ((-.19, .5, .14), (.19, .5, -.1), (-.18, -.85, -.12), (.18, -.85, .12)):
        legs.append([r4(x + lx), r4(YT), r4(z + lz + step), 0])
add("lion legs", {"type": "loft", "axis": "y", "sides": 8, "smooth": 1, "at": legs, "sections": [
    {"s": 0, "a": .11, "b": .14}, {"s": .1, "a": .085, "b": .1}, {"s": .45, "a": .09, "b": .1}, {"s": .75, "a": .14, "b": .2}, {"s": .95, "a": .17, "b": .26}]},
    about="the lions' legs, stepping out")
add("lion bodies", {"type": "loft", "axis": "z", "sides": 12, "smooth": 2, "at": lion_at(), "sections": [
    {"s": -1.15, "v": .86, "a": .1, "b": .1}, {"s": -1.05, "v": .88, "a": .27, "b": .3}, {"s": -.6, "v": .86, "a": .3, "b": .3},
    {"s": -.1, "v": .86, "a": .27, "b": .27}, {"s": .35, "v": .9, "a": .31, "b": .33}, {"s": .65, "v": .92, "a": .27, "b": .3}, {"s": .8, "v": .94, "a": .1, "b": .1}]},
    about="the three lions, walking abreast: lean flanks, the deep chest")
add("lion manes", {"type": "loft", "axis": "z", "sides": 12, "smooth": 2, "at": lion_at(), "sections": [
    {"s": .2, "v": .98, "a": .3, "b": .3}, {"s": .45, "v": 1.02, "a": .46, "b": .5}, {"s": .75, "v": 1.0, "a": .48, "b": .55}, {"s": .98, "v": .95, "a": .34, "b": .42},
    {"s": 1.05, "v": .93, "a": .12, "b": .14}]}, about="their heavy manes")
add("lion heads", {"type": "loft", "axis": "z", "sides": 10, "smooth": 2, "at": lion_at(), "sections": [
    {"s": .85, "v": .95, "a": .2, "b": .22}, {"s": 1.08, "v": .9, "a": .22, "b": .22}, {"s": 1.3, "v": .82, "a": .15, "b": .14}, {"s": 1.4, "v": .79, "a": .1, "b": .09},
    {"s": 1.44, "v": .78, "a": .03, "b": .03}]}, about="their heads, carried low, the muzzles")
add("lion tails", {"type": "bars", "w": .06, "h": .06, "paths": [[[r4(x), r4(YT + .9), r4(z - 1.1)], [r4(x + .05), r4(YT + .7), r4(z - 1.45)],
                                                                 [r4(x + .12), r4(YT + .35), r4(z - 1.55)], [r4(x + .2), r4(YT + .25), r4(z - 1.4)]] for x, z in LIONS]})
balls(add, "lion tail tufts", [[x + .2, YT + .25, z - 1.4] for x, z in LIONS], .09, sides=6, n=3)
# the chariot behind them: two wheels, a car floor and its curved breastwork open behind, the pole forward to the yoke
CZ = MZ - 2.1
add("chariot wheels", {"type": "loft", "axis": "x", "sides": 18, "smooth": 1, "at": [[r4(MX + s * .78), r4(YT + .62), r4(CZ), 0] for s in (-1, 1)], "sections": [
    {"s": -.05, "a": .62, "b": .62}, {"s": .05, "a": .62, "b": .62}]}, about="its two wheels")
add("chariot axle", {"type": "bars", "w": .1, "h": .1, "lines": [[r4(MX - .85), r4(YT + .62), r4(CZ), r4(MX + .85), r4(YT + .62), r4(CZ)]]})
add("chariot floor", {"type": "box", "width": 1.4, "length": 1.1, "height": .12, "at": [[r4(MX), r4(YT + .67), r4(CZ + .1), 0]]}, about="the car's floor on the axle")
CB = [[r4(MX + 1.0 * .62 * math.cos(t)), r4(YT + .79 + .42), r4(CZ + .1 + .1 + .5 * math.sin(t))] for t in [math.pi * k / 10 for k in range(11)]]
add("chariot breastwork", {"type": "bars", "w": .07, "h": .84, "paths": [CB]}, about="the car's breastwork, round at the front and open behind")
add("chariot pole", {"type": "bars", "w": .09, "h": .09, "lines": [[r4(MX), r4(YT + .72), r4(CZ + .75), r4(MX), r4(YT + 1.05), r4(LIONS[1][1] + .3)]]})
add("chariot yoke", {"type": "bars", "w": .08, "h": .08, "lines": [[r4(LIONS[0][0]), r4(YT + 1.2), r4(LIONS[1][1] + .15), r4(LIONS[2][0]), r4(YT + 1.2), r4(LIONS[1][1] + .15)]]})
add("mark antony", statue((MX, YT + .79, CZ + .05), kind="man", pose="stand", style="roman", stone="bronze", scale=1.15, face=FACE_PZ, seed=31),
    about="Mark Antony standing in the car")

# Moser's wreath-bearers dancing along the rear facade's head
o = (0, 0, ZB)
for k in range(9):
    wreath_bearer(FG, STK, o, math.pi, -8.4 + 2.05 * k, HW - 3.1, S=1.15, lean=.15 if k % 2 else -.15)
# the Beethoven Frieze's figures (Klimt) on its three panels: left wall from the entrance to the end, the end wall, the right
FST = Strokes("frieze gilt", w=.03, h=.04)
FF = Figures("beethoven")
oL, oE, oR = (-3.10, 0, 5.0), (0, 0, -8.85), (3.10, 0, -8.9)
for u in (.6, 2.0, 3.4): frieze_figure(FF, FST, oL, math.pi / 2, u, FY, "genius")
for u in (4.6, 5.1): frieze_figure(FF, FST, oL, math.pi / 2, u, FY, "suppliant", .9)
frieze_figure(FF, FST, oL, math.pi / 2, 6.6, FY, "knight")
for u in (7.3, 7.75): frieze_figure(FF, FST, oL, math.pi / 2, u, FY, "choir", .95)
for u in (9.2, 10.6, 12.0, 13.3): frieze_figure(FF, FST, oL, math.pi / 2, u, FY, "genius", .9)
for u in (-2.7, -2.25, -1.8): frieze_figure(FF, FST, oE, 0, u, FY, "gorgon", .95)
frieze_figure(FF, FST, oE, 0, .35, FY, "typhoeus")
for k in range(3):                                   # his serpent coils, writhing along the band's foot
    FST.path(oE, 0, [(-1.4 + .35 * j, FY + .2 + .16 * k + .09 * math.sin(j * 1.6 + k * 2)) for j in range(13)])
for u in (2.35, 2.8): frieze_figure(FF, FST, oE, 0, u, FY, "gorgon", .9)
for u in (.6, 2.0, 3.4): frieze_figure(FF, FST, oR, -math.pi / 2, u, FY, "genius", .9)
frieze_figure(FF, FST, oR, -math.pi / 2, 5.3, FY, "poetry")
for k in range(7): frieze_figure(FF, FST, oR, -math.pi / 2, 7.2 + .48 * k, FY, "choir", .95)
frieze_figure(FF, FST, oR, -math.pi / 2, 12.7, FY, "kiss")

# the rooms, so their walls are finished as inside (clean white, no rain on them)
for nm, (x0, z0, x1, z1), y0, h in (("vestibule", (-EX + c, VZ + c, EX - c, PZ0), FL, HW - FL), ("left wing room", (-WX + T, ZS, -PXA, FZ - T), FL, HW - FL),
                                     ("right wing room", (PXA, ZS, WX - T, FZ - T), FL, HW - FL), ("main hall", (-HX + T, ZR + T, HX - T, ZS - T), FL, HW - FL),
                                     ("transverse hall", (-AX + T, ZB + T, AX - T, ZR), FL, HW - FL),
                                     ("basement foyer", (-12.2 + BT, FOZ + BT, FRX - BT, 17.8 - BT), BF, -BF), ("frieze room", (-FRX + BT, FRZ0 + BT, FRX - BT, FOZ + BT), BF, -BF)):
    add(f"{nm} air", {"type": "interior", "plan": {"rect": [r4(x1 - x0), r4(z1 - z0)]}, "height": r4(h), "at": [[r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0]]})

# the ornament's parts, built after the walls they are laid on
LV.emit(add, about="gilded LAUREL in relief: the trees up the front pylons, the recess, the garlands on the hall's sides, the bands",
        berry_about="the laurel's berries")
STK.emit(add, about="gilt stems and snakes: the laurel trees' trunks, the Gorgons' snakes, the owls' perches")
FST.emit(add, about="the frieze's gilding: the knight's sword, Poetry's lyre")
FF.emit(add, {"frieze genii": "the Beethoven Frieze's figures: the floating genii (the Longing for Happiness), the suppliants, the "
                              "knight, the Hostile Powers (Typhoeus, his daughters the gorgons), Poetry, the choir of angels, the Kiss"})
FG.emit(add, {"bearer gown": "MOSER'S WREATH-BEARERS dancing along the rear facade (reconstructed 2018)", "owl body": "MOSER'S OWLS on the side facades, three a side", "gorgon face": "the THREE GORGONS over the door (Othmar Schimkowitz): painting, sculpture, architecture"})

# ---- build order: the ground, the floors, the walls, what stands on them ------------------------------------------------
first = ["pavement", "basement floor", "basement"] + [n for n in D.build if n.startswith("floor")] + ["front pylons"]
D.first(first)
D.write(f"assets/architecture/{NAME}.json", "Secession Building",
        "THE SECESSION BUILDING, Vienna (Joseph Maria Olbrich, 1897-98) on its OpenStreetMap outline (%s): white cubic "
        "masses -- the entrance block between its four PYLONS carrying the openwork DOME of 2,500 gilded laurel leaves (drawn as 1,250 of twice the area) and "
        "311 berries (8.5 m across, %.1f m from the pavement), the motto DER ZEIT IHRE KVNST / DER KVNST IHRE FREIHEIT in "
        "gold under it, VER SACRUM, the three Gorgons over the bronze doors, laurel trees up the pylons, Moser's owls, "
        "garlands, Oerley's bowls on turtles and Strasser's Mark Antony beside it; inside the vestibule, the wing rooms, the "
        "top-lit exhibition hall under its glass ceiling and glass roof, the transverse hall, and down a stair the "
        "basement with KLIMT'S BEETHOVEN FRIEZE round its room. (code/tools/archgen/secession.py)" % (ATTRIBUTION, DTOP),
        era="1897-1898", region="Austria")
def named(*pre):
    """the parts whose names begin with one of these (finish rules name parts exactly)"""
    return [n for n in D.parts if any(n == q or n.startswith(q + " ") for q in pre)]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Secession Building", "building": f"architecture/{NAME}",
    "_about": "The Secession (code/tools/archgen/secession.py): white render, gilded laurel, letters and reliefs, the white owls and "
              "Gorgons, the bronze doors, turtles and Mark Antony, the glass roof and ceiling, granite plinth and steps, the "
              "Beethoven Frieze.",
    "stone": {"color": "#f1efe8", "accent": "#e2ded3", "pat": "plaster"},
    "rules": [
        {"parts": DN + ["dome seat", "motto", "ver sacrum", "pylon bands", "door ornament"]
                       + named("gilt stems", "laurel", "relief owl eyes"),
         "pattern": "roofs/gold leaf", "palette": "gold", "moss": False, "_about": "the gilding"},
        {"parts": named("lion", "chariot"), "color": "#1c241f", "accent": "#121813", "pat": "plaster", "moss": False,
         "_about": "Strasser's bronze, patinated black-green"},
        {"parts": ["bronze doors", "stair railing", "beethoven frieze rails"] + named("plant turtles", "plant turtle"),
         "pattern": "materials/metal", "palette": "bronze", "moss": False, "_about": "bronze"},
        {"parts": ["plant bowls"], "pattern": "mosaic/gold scales", "moss": False, "_about": "the bowls' mosaic"},
        {"parts": ["plant bushes"], "color": "#3f5a2e", "accent": "#2f4522", "pattern": "materials/grass", "moss": False, "_about": "the laurel bushes"},
        {"parts": ["glass roof"], "pattern": "materials/curtain wall", "palette": "dubai-glass", "moss": False, "_about": "the glass roof"},
        {"parts": ["glass ceiling"], "color": "#eef0ec", "accent": "#dfe3df", "pat": "plaster", "moss": False, "_about": "the translucent ceiling"},
        {"parts": ["ceiling beams", "glass ceiling grid"], "color": "#d8d8d4", "accent": "#bfbfba", "pattern": "materials/metal", "moss": False},
        {"parts": named("beethoven frieze gold figures") + named("frieze gilt"), "pattern": "roofs/gold leaf", "palette": "gold", "moss": False,
         "_about": "the frieze's gold: the knight's armour, the Kiss"},
        {"parts": named("beethoven frieze hair"), "pattern": "roofs/gold leaf", "palette": "gold", "moss": False, "_about": "the gorgons' red-gold hair"},
        {"parts": named("beethoven frieze typhoeus"), "color": "#3b332d", "accent": "#2a241f", "pat": "plaster", "moss": False,
         "_about": "Typhoeus's dark fur, the gorgons' hair"},
        {"parts": named("beethoven frieze wings"), "color": "#2d5856", "accent": "#1e3c3b", "pat": "plaster", "moss": False, "_about": "his blue wings"},
        {"parts": named("beethoven frieze pale figures", "beethoven frieze genii", "beethoven frieze genii heads"), "color": "#efe3cf", "accent": "#d9c8ad",
         "pat": "plaster", "moss": False, "_about": "the pale bodies"},
        {"parts": ["beethoven frieze sides", "beethoven frieze end"], "color": "#ece5d2", "accent": "#d8cdb0", "pat": "plaster", "moss": False,
         "_about": "the frieze's ground: casein on plaster, left bare between the figures"},
        {"parts": named("floor"), "surface": "ceiling", "pattern": "stone/plaster", "palette": "plaster-white", "moss": False, "_about": "the basement's ceiling"},
        {"parts": ["pavement"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the pavement"},
        {"parts": ["entrance steps", "entrance apron", "mark antony plinth"], "pattern": "stone/ashlar", "palette": "granite", "moss": False},
        {"parts": named("floor"), "side": "out", "surface": "wall", "pattern": "stone/ashlar", "palette": "granite", "moss": False, "_about": "the plinth"},
        {"parts": named("floor") + ["basement floor", "basement stair"], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "moss": False,
         "_about": "the floors inside"},
        {"side": "in", "surface": "wall", "color": "#f4f2ec", "accent": "#eceae3", "pat": "plaster", "moss": False, "_about": "the rooms' walls: clean white"},
        {"pattern": "stone/plaster", "palette": "plaster-white", "moss": False, "_about": "white render"}]})
print(NAME, "front %.2f wings %.2f hall %.2f rear %.2f step %.2f/%.2f back %.2f; dome top %.2f; laurel %d" % (FZ, WX, HX, AX, ZS, ZR, ZB, DTOP, LV.count()),
      "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
