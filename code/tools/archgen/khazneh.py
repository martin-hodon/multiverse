# AL-KHAZNEH, "THE TREASURY" (Petra, Jordan): the rock-cut tomb front of the Nabataean king Aretas IV (c. 9 BC - AD 40),
# carved top-down out of the rose-red sandstone cliff where the Siq, the narrow gorge into Petra, opens on a little court.
# (Reworked 2026-12-22: the cliff as ledged, pocked beds of rock with the Siq's last bend and the Outer Siq on OSM's line;
#  the front's two orders with floral capitals, the broken pediment, the tholos; the reliefs and figures as worn carvings;
#  the chambers with their niches; the court's excavated earlier level.)
#
# THE FRONT, 24.9 m wide and 38.8 m to the top of its urn (Archnet / McKenzie, The Architecture of Petra; Wikipedia gives
# 25.3 x 39.1), cut in a recess with side cuttings, in two storeys of the Corinthian order (floral Nabataean capitals):
#   BELOW, on a stepped podium, SIX COLUMNS 12.5 m high: the middle two free before the vestibule, the next pair at the
#   vestibule's end walls (antae), the end pair against the outer bays, where the DIOSCURI stand with their horses (high
#   relief); a full entablature over all six -- its frieze GRIFFINS facing VASES -- and a PEDIMENT over the middle four
#   with acroteria. Behind: the VESTIBULE, its great DOORWAY (pilasters, entablature, pediment) up steps to the MAIN
#   CHAMBER (12.5 x 11 m, ~10 m high, plain, a burial niche in its back and each side wall), and at each end of the
#   vestibule a framed door up two steps to a SIDE CHAMBER.
#   ABOVE, on a tall attic, the BROKEN PEDIMENT: at each end a half PAVILION (two columns before a solid core, a column at
#   its inner corner) under a HALF PEDIMENT rising toward the middle, and between them the round THOLOS -- its columns
#   standing out of the rock, the goddess (Isis-Tyche, with a cornucopia) before its cella, Victories at its sides, the
#   conical roof, the floral capital on its tip and the URN (3.2 m; the Bedouin shot at it for the pharaoh's treasure).
#   AMAZONS with double axes raised in the pavilions; FOUR EAGLES on the upper pediments' ends. Every figure worn to its
#   mass (the iconoclasts' hammers and the sand). The rows of footholds the carvers cut up the side cuttings.
# THE SITE (OSM: the Khazneh's outline and the Wadi Musa's line through the Siq and on through the Outer Siq; (c)
#   OpenStreetMap contributors, ODbL): the facade faces ENE (bearing ~69 deg); the Siq comes in straight on its axis
#   and opens ~36 m in front of it through a 4-6 m slot -- from inside, the Treasury a vertical slice in the gap; the
#   Outer Siq leaves the court to the right (NNW). The court today lies on ~2 m of flood silt: the 2003 excavation in
#   front of the podium shows its lower steps (railed pits either side of the way up).
# ESTIMATED (from elevations and photographs, the totals held to): the storeys (podium 2.7, lower columns 12.5, their
#   entablature 2.6, attic 3.0, upper columns 9.0 and entablature 2.0, the cone 2.6, capital 1.2, urn 3.2); the column
#   spacing; the chambers' doors and niches; the cliff heights (~55-60 m) and the gorge's widths; the pits' size.
# NOT BUILT: the frieze's vine scrolls, the tympanum's carving, the tombs found under the court in 2003, the Siq's water
#   channels, the Outer Siq's other tombs.
#
# Frame: the front faces +z (in truth ENE); x across it (+x to the right seen from the court: NNW), the axis x = 0; y up
# from the court's floor; the facade's back plane (the vestibule's back wall) at z = 0.
# Writes assets/architecture/khazneh.json and assets/finishes/khazneh.json, and lists both in assets/index.json.
#        python3 code/tools/archgen/khazneh.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, tiles, index_add
from stairs import top_flight
from nabataean import rock_beds, rock_domes, relief_horse, floral_capital, pediment, door_aedicula, tholos, eroded_figure, griffin, vase, eagle, place

D = Doc()
def A(name, d, about=None, walked=False):
    return D.add(name, {**d, "walked": True} if walked else d, about=about)
def box(x0, x1, y0, y1, z0, z1, **kw):
    x0, x1 = sorted((x0, x1)); z0, z1 = sorted((z0, z1))
    return {"type": "box", "width": r4(x1 - x0), "length": r4(z1 - z0), "height": r4(y1 - y0), "at": [[r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0]], **kw}
def pair(nm, x0, x1, y0, y1, z0, z1, about=None, **kw):
    """a box on the +x side and its mirror on -x (x0, x1 > 0)"""
    b = box(x0, x1, y0, y1, z0, z1, **kw)
    p = b["at"][0]
    A(nm, {**b, "at": [p, [r4(-p[0]), p[1], p[2], 0]]}, about=about)

# ---------------------------------------------------------------- the numbers
HW = 12.45                    # half the front (24.9 m)
CUT = 15.2                    # the recess's side cuttings
FL = 0.9                      # the vestibule's floor (the podium's top) over today's court
LOW = -1.8                    # the court's earlier level, shown in the excavation
CZ = 6.0                      # the lower columns' line
XS = (2.6, 7.0, 11.5)         # their axes (+x; mirrored)
C1R, C1H = 0.6, 12.5
Y1 = FL + C1H                 # 13.4: the capitals' top
AR, FR, KH = 0.9, 1.0, 0.7    # architrave, frieze, cornice
Y2 = Y1 + AR + FR + KH        # 16.0
Y3 = 19.0                     # the attic's top: the upper storey's floor
AZ = 4.3                      # the attic's face
C2R, C2H = 0.45, 9.0
Y4 = Y3 + C2H + 2.0           # 30.0: the upper cornice's top
PXO, PXI, PZ = 11.85, 7.9, 3.4   # a pavilion's columns: outer, inner; their line
PCX = 8.4                     # its core's inner face
PEX = 7.3                     # its entablature's inner end
TZ, TR = 0.7, 2.9             # the tholos's centre and its columns' circle
TOPC = 40.5                   # the recess's head
MF = FL + 1.2                 # the main chamber's floor (six steps up)
MCX, MCZ0, MCZ1, MCH = 6.25, -1.5, -12.5, 10.0
DW, DH = 3.6, 7.0             # the great doorway (from MF)
SF = FL + 0.5                 # a side chamber's floor
SCX0, SCX1, SCZ0, SCZ1, SCH = 8.4, 12.2, -3.6, 4.2, 4.6
EWX0 = 6.6                    # the vestibule's end walls: x 6.6 .. 8.4
SDZ0, SDZ1, SDH = 1.2, 3.0, 3.2   # their doors to the side chambers
PIT = (CZ + 1.0, 12.4, 4.0)   # the excavation pits: z from (the podium's front), z to, |x| from (to HW)

# ---------------------------------------------------------------- THE GROUND: court, Siq, Outer Siq; the pits
G = (-58.0, -40.0, 58.0, 132.0)
holes = [(-HW, PIT[0], -PIT[2], PIT[1]), (PIT[2], PIT[0], HW, PIT[1]), (-HW, -16.0, HW, PIT[0])]
COURT = D.slabs("court", tiles(*G, holes), -0.3, h=0.3, walked=True,
                about="the floor of the court before the Treasury, of the Siq and the Outer Siq: pink sand over ~2 m of flood silt")
A("pit floor", box(-HW, HW, LOW - 0.3, LOW, PIT[0], PIT[1]), about="the excavated earlier level of the court (2003)")
A("pit middle", box(-PIT[2], PIT[2], LOW, -0.3, PIT[0], PIT[1]), about="the way up to the portico, left standing between the two pits")
A("pit front", box(-HW - 0.4, HW + 0.4, LOW, -0.3, PIT[1], PIT[1] + 0.4), about="the pits' walls of silt")
pair("pit ends", HW, HW + 0.4, LOW, -0.3, PIT[0], PIT[1])
A("podium foot", box(-HW, HW, LOW, 0.0, -16.0, PIT[0]), about="the podium carried down to the earlier level")
# in the pits the podium's steps run on down to the earlier level: nine of 0.3 from the portico's floor
for k in range(1, 10):
    pair(f"old step {k}", PIT[2], HW, LOW, LOW + 0.3 * k, PIT[0], PIT[0] + 0.3 * (10 - k), about="the podium's steps, down into the pit" if k == 1 else None)
# the way up between the pits: today's three steps
A("steps", top_flight(0.0, PIT[0], "-z", 0.0, FL, 2 * PIT[2], run=0.35, rise=0.19)[0], about="the steps up to the portico")
A("podium", box(-HW, HW, 0.0, FL, -16.0, PIT[0], walked=True), about="the podium: the floor of the portico and the vestibule")
# the railings round the pits (iron posts and rails)
rail = []
for s in (-1, 1):
    xa, xb, zf = s * (PIT[2] - .05), s * (HW + 0.2), PIT[1] + .2
    rail += [[xa, 1.0, PIT[0] + 1.8, xa, 1.0, zf], [xa, 1.0, zf, xb, 1.0, zf], [xb, 1.0, zf, xb, 1.0, PIT[0] + .05]]
    rail += [[x, 0.0, z, x, 1.0, z] for x, z in ((xa, PIT[0] + 1.8), (xa, PIT[0] + 3.6), (xa, zf), (s * 7.0, zf), (s * 10.0, zf), (xb, zf), (xb, PIT[0] + 2.7), (xb, PIT[0] + .05))]
A("pit railings", {"type": "bars", "w": 0.06, "h": 0.06, "at": [[0, 0, 0, 0]], "lines": [[r4(v) for v in l] for l in rail]},
  about="the iron railings round the excavation")

# ---------------------------------------------------------------- THE CLIFF (rock_beds: ledged, pocked beds of sandstone)
BEDS = [(0.0, 7.0, 0.0), (7.0, 14.0, 0.25), (14.0, 22.0, 0.0), (22.0, 30.0, 0.35), (30.0, 38.0, 0.1), (38.0, 46.0, 0.45)]
WEST = [(-CUT, -16.0), (-CUT, 7.5), (-18.5, 9.0), (-20.0, 20.0), (-18.0, 29.0), (-9.0, 34.5), (-2.5, 37.5),
        (-1.5, 45.0), (-2.0, 55.0), (-2.8, 66.0), (-1.2, 78.0), (1.5, 92.0), (7.0, 106.0), (13.0, 120.0), (19.0, 132.0),
        (-55.0, 132.0), (-55.0, -38.0), (55.0, -38.0), (55.0, 1.0), (40.0, 2.5), (24.0, 4.0), (CUT + 1.5, 6.5), (CUT, 7.5), (CUT, -16.0)]
rock = rock_beds(D, "cliff", WEST, BEDS, seed=3, plain=(0, 22, 23), far=(14, 15, 16, 17),
                 about="the cliff the Treasury is cut in, running round the court into the Siq's west wall and along the Outer Siq: "
                       "beds of rose sandstone, each weathered back its own way (ledges, honeycomb pockets)")
EAST = [(26.0, 27.0), (40.0, 25.0), (55.0, 23.0), (55.0, 132.0), (25.0, 132.0), (18.0, 120.0), (12.0, 106.0), (6.0, 92.0),
        (3.3, 78.0), (2.2, 66.0), (2.6, 55.0), (3.0, 45.0), (3.5, 37.5), (9.0, 35.0), (17.0, 31.5)]
rock += rock_beds(D, "cliff east", EAST, BEDS, seed=7, far=(2, 3),
                  about="the rock between the Siq and the Outer Siq: the Siq's east wall, 4-6 m from the west one")
# THE SIQ'S WALLS: beds of darker, purple-brown rock in the shade of the slot, each bed standing out or back of the one
# under it (ledges, horizontal banding), up to ~27 m -- the slot dark, so the Treasury glows in its gap
def lining(line, side, seed):
    """the bands along a Siq wall's line (x, z) [mouth first]; `side` +1 when the slot is on the line's left (+x for a
    line running +z)... the slot side found from the wall's rock: offsets go toward the slot"""
    import random
    Rr = random.Random(seed)
    pts = []
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        L = math.hypot(bx - ax, bz - az); m = max(1, int(L // 6.0))
        for j in range(m): pts.append((ax + (bx - ax) * j / m, az + (bz - az) * j / m))
    pts.append(line[-1])
    nrm = []
    for i, (x, z) in enumerate(pts):
        (ax, az), (bx, bz) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        L = math.hypot(bx - ax, bz - az) or 1
        nrm.append((side * (bz - az) / L, -side * (bx - ax) / L))
    names = []
    y = 0.0
    for k in range(9):
        h = 3.0 + Rr.uniform(-.4, .4); o = (.5, .85, .6, .95, .7, .55, .9, .65, .8)[k]
        out = [[r4(x + nx * (o + Rr.uniform(-.15, .15))), r4(z + nz * (o + Rr.uniform(-.15, .15)))] for (x, z), (nx, nz) in zip(pts, nrm)]
        inn = [[r4(x - nx * 1.2), r4(z - nz * 1.2)] for (x, z), (nx, nz) in zip(pts, nrm)]
        nm = f"siq lining {seed} {k + 1}"
        A(nm, {"type": "prism", "plan": {"points": out + inn[::-1]}, "height": r4(h), "flatRoof": True, "at": [[0, r4(y), 0, 0]]},
          about="the Siq's wall in the slot's shade: beds of purple-brown sandstone, ledged" if k == 0 and seed == 1 else None)
        names.append(nm); y += h
    return names
SIQW = WEST[6:15]
SIQE = EAST[4:13][::-1]
LINING = lining(SIQW, 1, 1) + lining(SIQE, -1, 2)
# the domes over them (the recess closed over the front)
TOPW = [(-CUT, 0.0), (-CUT, 7.5)] + WEST[2:-2] + [(CUT, 7.5), (CUT, 0.0)]
rock += rock_beds(D, "cliff top", TOPW, [(46.0, 50.0, 1.5), (50.0, 53.0, 4.5)], seed=11, far=(14, 15, 16, 17), plain=(0, 22, 23), spacing=4.0, jitter=.8,
                  about="the cliff's top stepping back")
rock += rock_beds(D, "cliff east top", EAST, [(46.0, 50.0, 1.5), (50.0, 53.0, 4.5)], seed=13, far=(2, 3), spacing=4.0, jitter=.8)
rock += rock_domes(D, "domes", TOPW, 52.0, 18, edge=.8, seed=5, about="the plateau weathered into rounded domes of sandstone")
rock += rock_domes(D, "domes east", EAST, 52.0, 9, edge=.8, seed=9)

# ---------------------------------------------------------------- the rock round the chambers, and over them
rc = [(-CUT, 0.0), (-SCX1, 0.0), (-SCX1, SCZ0), (-SCX0, SCZ0), (-SCX0, 0.0), (-DW / 2, 0.0), (-DW / 2, MCZ0), (-MCX, MCZ0), (-MCX, -6.0), (-8.0, -6.0),
      (-8.0, -9.5), (-MCX, -9.5), (-MCX, MCZ1), (-1.8, MCZ1), (-1.8, -14.5), (1.8, -14.5), (1.8, MCZ1), (MCX, MCZ1), (MCX, -9.5), (8.0, -9.5), (8.0, -6.0),
      (MCX, -6.0), (MCX, MCZ0), (DW / 2, MCZ0), (DW / 2, 0.0), (SCX0, 0.0), (SCX0, SCZ0), (SCX1, SCZ0), (SCX1, 0.0), (CUT, 0.0), (CUT, -16.0), (-CUT, -16.0)]
A("rock round the chambers", {"type": "prism", "plan": {"points": [[r4(x), r4(z)] for x, z in rc]}, "height": r4(MF + MCH - FL), "flatRoof": True, "at": [[0, FL, 0, 0]]},
  about="the living rock round the main chamber, its niches and the side chambers")
A("rock over", box(-CUT, CUT, MF + MCH, TOPC, -16.0, 0.0), about="the rock over the chambers, its face the back plane of the carved front: the face the upper storey is cut out of")
A("recess head", box(-CUT, CUT, TOPC, 46.0, -16.0, 0.0), about="the rock over the front, the cliff going on up behind the recess's head")
pair("side chamber ceiling", SCX0, SCX1, SF + SCH, MF + MCH, SCZ0, 0.0, flatRoof=True, about="the rock over the side chambers")
A("door head", box(-DW / 2, DW / 2, MF + DH, MF + MCH, MCZ0, 0.0, flatRoof=True), about="the rock over the great doorway")
A("niche head", box(-1.8, 1.8, MF + 4.2, MF + MCH, MCZ1, -14.5, flatRoof=True), about="over the back niche")
pair("side niche heads", MCX, 8.0, MF + 3.8, MF + MCH, -9.5, -6.0, flatRoof=True)
A("chamber floor", box(-MCX, MCX, FL, MF, -14.5, 0.0), walked=True, about="the main chamber's floor, six steps over the vestibule's")
A("niche sill", box(-1.8, 1.8, MF, MF + 0.45, -14.5, MCZ1), walked=True, about="the back niche's floor, a step up")
pair("side niche sills", MCX, 8.0, MF - 1.2, MF + 0.45, -9.5, -6.0, walked=True)
A("door steps", top_flight(0.0, 0.0, "-z", FL, MF, DW, run=0.3, rise=0.2)[0], about="the six steps up to the great doorway")
A("chamber niches", {"type": "interior", "plan": {"rect": [3.6, 2.0]}, "height": 3.75, "at": [[0, MF + 0.45, -13.5, 0]]}, about="the burial niches' air")
A("chamber side niches", {"type": "interior", "plan": {"rect": [1.75, 3.5]}, "height": 3.35, "at": [[r4(s * (MCX + 0.875)), MF + 0.45, -7.75, 0] for s in (-1, 1)]})
A("main chamber", {"type": "interior", "plan": {"rect": [MCX * 2, MCZ0 - MCZ1]}, "height": MCH, "at": [[0, MF, r4((MCZ0 + MCZ1) / 2), 0]]},
  about="the MAIN CHAMBER: a plain cube cut in the rock, 12.5 x 11 m and 10 m high, a burial niche in three walls")

# ---------------------------------------------------------------- the vestibule: end walls, side doors, side chambers
for s, nm in ((1, "east"), (-1, "west")):
    o = lambda a, b: sorted((s * a, s * b))
    A(f"end wall {nm}", box(*o(EWX0, SCX0), FL, Y1, 0.0, SDZ0), about="the vestibule's end wall" if s > 0 else None)
    A(f"end wall {nm} 2", box(*o(EWX0, SCX0), FL, Y1, SDZ1, CZ - 1.4))
    A(f"end wall {nm} 3", box(*o(EWX0, 7.6), FL, Y1, CZ - 1.4, CZ - 0.4))
    A(f"side door head {nm}", box(*o(EWX0, SCX0), SF + SDH, Y1, SDZ0, SDZ1), about="over the door to the side chamber" if s > 0 else None)
    A(f"side door sill {nm}", box(*o(EWX0, SCX0), FL, SF, SDZ0, SDZ1), walked=True)
    A(f"side door steps {nm}", top_flight(s * EWX0, (SDZ0 + SDZ1) / 2, "+x" if s > 0 else "-x", FL, SF, SDZ1 - SDZ0, run=0.3, rise=0.17)[0])
    A(f"side chamber floor {nm}", box(*o(SCX0, SCX1), FL, SF, SCZ0, SCZ1), walked=True)
    A(f"outer bay {nm}", box(*o(SCX0, HW), FL, Y1, SCZ1, CZ - 1.4), about="the outer bay's ground, where the Dioscuri stand with their horses" if s > 0 else None)
    A(f"side chamber wall {nm}", box(*o(SCX1, CUT), 0.0, Y1, 0.0, SCZ1))
    A(f"side chamber over {nm}", box(*o(SCX0, SCX1), SF + SCH, Y1, 0.0, SCZ1))
    A(f"anta {nm}", box(*o(10.9, HW), FL, Y1, CZ - 1.4, CZ - 0.4), about="the pilaster behind the end column" if s > 0 else None)
    A(f"side chamber {nm}", {"type": "interior", "plan": {"rect": [r4(SCX1 - SCX0), r4(SCZ1 - SCZ0)]}, "height": SCH,
                             "at": [[r4(s * (SCX0 + SCX1) / 2), SF, r4((SCZ0 + SCZ1) / 2), 0]]},
      about="a SIDE CHAMBER, plain, entered from the vestibule's end" if s > 0 else None)
    door_aedicula(D, f"side door {nm}", s * EWX0, FL, (SDZ0 + SDZ1) / 2, SDZ1 - SDZ0, SF + SDH - FL, yaw=-s * math.pi / 2, pil=.35, depth=.25, ent=.5)
A("vestibule", {"type": "interior", "plan": {"rect": [EWX0 * 2, CZ - 0.6]}, "height": r4(Y1 - FL), "at": [[0, FL, r4((CZ - 0.6) / 2), 0]]},
  about="the VESTIBULE behind the columns, 13 m wide and 12.5 m high")
door_aedicula(D, "great door", 0.0, FL, 0.0, DW, MF + DH - FL, pil=.55, depth=.4, ent=.85)

# ---------------------------------------------------------------- THE LOWER ORDER
cols1 = [[s * x, FL, CZ, 0] for x in XS for s in (-1, 1)]
A("portico", {"type": "colonnade", "order": "corinthian", "carved": False, "count": 1, "spacing": 1, "columnR": C1R, "height": C1H, "taper": .88, "at": cols1},
  about="the PORTICO: six Corinthian columns 12.5 m high -- the middle two free, the next at the vestibule's end walls, the end ones before the outer bays")
floral_capital(D, "portico capital", cols1, C1R, C1H, about="the floral capitals: two rows of acanthus, volutes at the corners")
A("architrave", box(-HW, HW, Y1, Y1 + AR, CZ - 0.9, CZ + 0.75), about="the lower entablature: the architrave over all six columns...")
A("frieze", box(-HW, HW, Y1 + AR, Y1 + AR + FR, CZ - 0.9, CZ + 0.65), about="...the frieze, griffins facing vases...")
A("cornice", box(-HW - 0.3, HW + 0.3, Y1 + AR + FR, Y2, 0.0, CZ + 1.05), about="...and the cornice")
A("vestibule ceiling", box(-HW, HW, Y1, Y1 + AR + FR, 0.0, CZ - 0.9), about="the rock over the vestibule")
A("attic", box(-HW, HW, Y2, Y3, 0.0, AZ, flatRoof=True), about="the ATTIC between the storeys, the upper storey standing on it")
# the attic's top: a moulded course (a cap and a fillet under it) under each pavilion and under the tholos
for nm, x0, x1 in (("east", PEX - 0.2, HW + 0.15), ("west", -HW - 0.15, -PEX + 0.2), ("middle", -TR - 0.9, TR + 0.9)):
    A(f"attic course {nm}", box(x0, x1, Y3 - 0.38, Y3, AZ - 0.6, AZ + 0.2), about="the attic's moulded cap, a base course under the upper storey" if nm == "east" else None)
    A(f"attic fillet {nm}", box(x0 + .1, x1 - .1, Y3 - 0.56, Y3 - 0.38, AZ - 0.6, AZ + 0.1))
# the frieze: over each intercolumniation a kantharos between two griffins facing it
gx = [0.0] + [s * (a + b) / 2 for a, b in ((XS[0], XS[1]), (XS[1], XS[2])) for s in (-1, 1)]
fz = CZ + 0.62
A("frieze vases", {**vase(0.78), "at": [[r4(x), r4(Y1 + AR + .1), r4(fz), 0] for x in gx]}, about="the frieze's kantharoi")
G1 = griffin(1.05)
gp = [[r4(x - 0.72), r4(Y1 + AR + .08), r4(fz), 0] for x in gx] + [[r4(x + 0.72), r4(Y1 + AR + .08), r4(fz), r4(math.pi)] for x in gx]
for k, v in G1.items():
    A(f"griffin {k}", {**v, "at": gp}, about="the GRIFFINS of the frieze, in pairs facing each vase" if k == "body" else None)
# the PEDIMENT over the middle four, its acroteria
ped, ptop = pediment(D, "pediment", -(XS[1] + 0.9), XS[1] + 0.9, Y2, AZ, CZ - 0.2, pitch=20.0, frame=(.7, .5),
                     about="the PEDIMENT over the middle four columns (its tympanum's vine not carved)")
A("acroteria", {**vase(1.1), "at": [[0, r4(ptop + .4), r4(CZ - .5), 0]]}, about="the acroterion on the pediment's apex (worn: drawn as an urn)")
A("acroterion plinths", {"type": "box", "width": 0.9, "length": 0.9, "height": 0.5, "at": [[0, r4(ptop - .1), r4(CZ - .5), 0]]})

# ---------------------------------------------------------------- the DIOSCURI in the outer bays: a youth and his horse
HS = 1.3
relief_horse(D, "dioscuri horse", [[r4(s * (9.25 - .26 * HS)), FL, r4(CZ - 1.4 + .3), r4(s * math.pi / 2)] for s in (-1, 1)], HS, sides=8, smooth=2,
             about="the DIOSCURI's horses, in high relief out of the outer bays (components/equestrian's horse, coarser), turned outward")
eroded_figure(D, "dioscurus", [[r4(s * 8.75), FL, r4(CZ - 0.45), 0] for s in (-1, 1)], 3.0, pose="twin", seed=21,
              about="CASTOR AND POLLUX, each at his horse's head, worn to their mass")

# ---------------------------------------------------------------- THE UPPER STOREY
for s, nm in ((1, "east"), (-1, "west")):
    o = lambda a, b: sorted((s * a, s * b))
    A(f"pavilion core {nm}", box(*o(PCX, HW), Y3, Y3 + C2H, 0.0, 1.9), about="the PAVILION's core, the Amazons' niche between its columns" if s > 0 else None)
    A(f"pavilion entablature {nm}", box(*o(PEX, HW), Y3 + C2H, Y4 - 0.5, 0.0, PZ + 0.75))
    A(f"pavilion cornice {nm}", box(*o(PEX - 0.1, HW + 0.25), Y4 - 0.5, Y4, 0.0, PZ + 1.15))
    hp, htop = pediment(D, f"half pediment {nm}", *o(PEX, HW + 0.25), Y4, 0.0, PZ + 0.9, pitch=22.0, half="left" if s > 0 else "right",
                        frame=(.45, .4), about="the HALF PEDIMENT over the pavilion, rising toward the tholos: the broken pediment" if s > 0 else None)
cols2 = [[s * x, Y3, z, 0] for x, z in ((PXO, PZ), (PXI, PZ), (PXI, 0.55)) for s in (-1, 1)]
A("pavilion columns", {"type": "colonnade", "order": "corinthian", "carved": False, "count": 1, "spacing": 1, "columnR": C2R, "height": C2H, "taper": .88, "at": cols2},
  about="the PAVILIONS' columns: two at the front, one at the inner corner")
floral_capital(D, "pavilion capital", cols2, C2R, C2H, arc=120)
ytop = tholos(D, "tholos", 0.0, Y3, TZ, TR, C2R, C2H, (2.0, .4), 2.6, (-105, -67.5, -22.5, 22.5, 67.5, 105), urn=3.2, knob=1.2, cella=1.9,
              about="the THOLOS's Corinthian columns, the back ones engaged in the rock")
# THE FIGURES (worn): Isis-Tyche before the tholos, Victories at its sides, Amazons in the pavilions
A("tyche pedestal", {"type": "column", "radius": 0.6, "height": 1.3, "sides": 12, "at": [[0, Y3, r4(TZ + 2.05), 0]]}, about="the goddess's pedestal")
eroded_figure(D, "tyche", [[0, Y3 + 1.3, r4(TZ + 2.05), 0]], 3.3, pose="tyche", seed=5, about="ISIS-TYCHE before the tholos, a cornucopia in her arm")
eroded_figure(D, "nike", [[r4(s * 2.15 * math.sin(math.radians(45))), Y3, r4(TZ + 2.15 * math.cos(math.radians(45))), r4(s * math.radians(45))] for s in (-1, 1)],
              3.0, pose="nike", seed=8, about="the VICTORIES at the tholos's sides")
eroded_figure(D, "amazon", [[r4(s * (PXO + PXI) / 2), Y3, 2.3, 0] for s in (-1, 1)] + [[r4(s * 7.95), Y3, 1.95, r4(-s * math.pi / 2)] for s in (-1, 1)],
              3.0, pose="amazon", seed=11, about="the AMAZONS, double axes raised over their heads, in the pavilions' bays")
# THE EAGLES on the upper pediments' ends, on plinths
E = eagle(1.3)
ep = []
for s in (-1, 1):
    hi_y = Y4 + (HW + 0.25 - PEX) * math.tan(math.radians(22.0))
    ep += [[r4(s * (PEX + 0.45)), r4(hi_y + .1), 1.6, 0], [r4(s * (HW - 0.2)), r4(Y4 + .55), 1.6, 0]]
A("eagle plinths", {"type": "box", "width": 0.9, "length": 0.9, "height": 0.7,
                    "at": [[p[0], r4(p[1] - .7), p[2], 0] for p in ep]}, about="the acroteria's plinths on the half pediments' ends")
for k, v in E.items():
    A(f"eagles {k}", {**v, "at": ep}, about="the FOUR EAGLES (said to carry the souls away), worn" if k == "body" else None)
# THE FOOTHOLDS: the rows of notches the carvers climbed by, up the side cuttings
fh = [[r4(s * (CUT - 0.04)), r4(y), r4(z + .25 * (k % 2)), 0] for s in (-1, 1) for z in (3.2,) for k, y in enumerate([2.0 + 1.4 * k for k in range(27)])]
A("footholds", {"type": "box", "width": 0.14, "length": 0.3, "height": 0.22, "at": fh},
  about="the footholds cut up the side cuttings, by which the carvers climbed to work the front from the top down")

D.first(["court", "podium"])

ABOUT = ("AL-KHAZNEH, THE TREASURY (Petra, Jordan), the rock-cut tomb front of the Nabataean king Aretas IV (c. 9 BC - AD 40), carved "
         "out of the rose-red sandstone cliff where the Siq's narrow gorge opens on a little court: 24.9 m wide and 38.8 m to its urn, "
         "in two Corinthian storeys with floral capitals -- below, on a stepped podium, six columns 12.5 m high (the middle two free), the "
         "Dioscuri with their horses in the outer bays, the frieze of griffins and vases, the pediment over the middle four with acroteria; "
         "behind, the vestibule, the great doorway up six steps to the plain main chamber (12.5 x 11 x 10 m, three burial niches) and a "
         "framed door at each end to a side chamber; above, on its attic, the BROKEN PEDIMENT -- two half pavilions under half pediments "
         "either side of the round THOLOS with Isis-Tyche before it and Victories at its sides, its conical roof, the capital and the URN "
         "on top; Amazons with double axes raised, four eagles; every figure worn to its mass. The cliff round it in ledged, pocked beds; "
         "the Siq's last bend (its slot 4-6 m wide, the Treasury a slice in it) and the Outer Siq leaving to the right, on OSM's line of the "
         "Wadi Musa ((c) OpenStreetMap contributors, ODbL); the court on its silt with the 2003 excavation's railed pits showing the "
         "podium's earlier steps. Storey heights, chambers and cliff estimated within the measured totals. (code/tools/archgen/khazneh.py)")
FACTS = {"front": {"parts": ["tholos urn"], "top": 37.0, "src": "Archnet/McKenzie: 38.77 m to the urn's top from the podium's foot (here y -1.8)"},
         "width": {"parts": ["architrave"], "width": 24.9, "src": "Archnet/McKenzie 24.9 m (Wikipedia 25.3)"},
         "lower columns": {"parts": ["portico"], "count": 6, "height": 12.5, "src": "McKenzie"},
         "main chamber": {"parts": ["main chamber"], "width": 12.5, "length": 11.0, "height": 10.0, "src": "12.5 x 11 m, ~10 m high"},
         "siq": {"parts": ["cliff 1", "cliff east 1"], "src": "OSM Wadi Musa line: the Siq on the front's axis, its mouth ~36 m out"}}
SIGNATURE = ["portico", "pediment", "half pediment east", "half pediment west", "tholos roof", "tholos urn", "dioscuri horses",
             "amazon body", "griffin body", "cliff east 1", "great door pediment", "main chamber"]
D.write("assets/architecture/khazneh.json", name="Al-Khazneh (Petra)", about=ABOUT, params={"detail": 4}, era="1-40", region="Arabia",
        railing={"type": "stone", "height": 0.9}, facts=FACTS, signature=SIGNATURE)

ROCK = rock + ["rock round the chambers", "rock over", "recess head", "side chamber wall east", "side chamber wall west"]
FIG = [n for n in D.parts if n.split()[0] in ("dioscurus", "tyche", "nike", "amazon", "eagles", "griffin", "frieze", "acroteria") and n != "frieze"] + [n for n in D.parts if n.startswith("dioscuri horse ")]
rules = [
    {"parts": COURT + ["pit floor", "pit middle", "pit front", "pit ends"],
     "pattern": "stone/sand", "palette": "petra-rose", "_about": "the pink sand and silt of the court and the gorge"},
    {"parts": ["footholds"], "pattern": "stone/plaster", "palette": "leather-red", "_about": "the footholds' shadowed notches"},
    {"parts": ["pit railings"], "pattern": "stone/plaster", "palette": "leather-red"},
    {"parts": ["main chamber", "side chamber west", "side chamber east", "chamber niches", "chamber side niches"], "side": "in", "pattern": "stone/petra strata", "palette": "petra-banded",
     "_about": "the chambers: the bare rock cut through its swirling bands -- red, purple, ochre, white"},
    {"parts": ["vestibule"], "side": "in", "pattern": "stone/petra strata", "palette": "petra-banded-dark", "_about": "the vestibule's banded rock, in the portico's shade"},
    {"surface": "wall", "side": "in", "pattern": "stone/petra strata", "palette": "petra-banded"},
    {"surface": "ceiling", "side": "in", "pattern": "stone/petra strata", "palette": "petra-banded-dark"},
    {"parts": [n for n in LINING if int(n.split()[-1]) <= 4], "pattern": "stone/rock face", "palette": "petra-siq-low", "_about": "the Siq's walls low down, darkest"},
    {"parts": [n for n in LINING if int(n.split()[-1]) > 4], "pattern": "stone/rock face", "palette": "petra-siq", "_about": "the Siq's walls higher up, purple-brown"},
    {"parts": ROCK, "pattern": "stone/rock face", "palette": "rose-sandstone", "_about": "the living cliff, its rose sandstone banded and weathered"},
    {"parts": FIG, "pattern": "stone/rock face", "palette": "petra-rose", "scale": 0.3, "_about": "the carvings, worn rough"},
    {"surface": "floor", "pattern": "stone/sand", "palette": "petra-rose"},
    {"pattern": "stone/plaster", "palette": "petra-front", "_about": "the carved front: the same rock, dressed smooth, salmon-pink in the light"}]
fin = {"name": "Al-Khazneh (Petra)", "building": "architecture/khazneh",
       "_about": "The Treasury at Petra (written by code/tools/archgen/khazneh.py): everything one rose-red sandstone -- the front dressed smooth, the cliff rough and banded, the chambers inside dark red rock.",
       "stone": {"color": "#c48f7c", "accent": "#a26a59", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/khazneh.json", fin)
index_add(("Architecture", "architecture/khazneh"), ("Finishes", "finishes/khazneh"))
print("khazneh: parts", len(D.parts))
