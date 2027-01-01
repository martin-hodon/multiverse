# THE ISHTAR GATE OF BABYLON (Nebuchadnezzar II, c. 575 BC) IN ITS PLACE: the DOUBLE GATE through Babylon's double inner
# wall on the north of the city, with the PROCESSIONAL WAY (Aj-ibur-shapu) coming to it between its lion walls -- not the
# museum piece. The front gate keeps the proportions of its rebuilding in Berlin's Pergamon Museum (1930: 14 m high,
# 30 m wide with its wings); the much larger rear gate, never rebuilt, stands behind it at ~25 m.
#
# THE FRAME: the front (north, up the Processional Way) is +z; so +x is WEST; y up from the paving; metres. Babylon's
# street and gate run ~12.5 degrees west of north (OSM: the lion walls' axis), the frame is turned with them.
# SOURCED -- R. Koldewey, "The Excavations at Babylon" (1914, Project Gutenberg 71398):
#   a DOUBLE gateway, two doorways one behind the other, joined into one block by short connecting walls, leading
#   through the two closely spaced walls of crude brick -- the outer NEMETTI-ENLIL (3.72 m thick) and the inner
#   IMGUR-ENLIL (6.5 m), 7.2 m apart; each gateway with TWO WIDELY PROJECTING TOWERS at its entrance and behind them a
#   GATEWAY CHAMBER closed by a second door -- the north gate's chamber lying ACROSS, the south gate's ALONG the axis,
#   in walls of such thickness that they carried towers of great height; FOUR WINGS of burnt brick, a doorway in each:
#   three entrances in all; the walls' faces in rows of BULLS and SIRRUSH (mushhushshu), never mixed in a row, each
#   figure 13 brick courses high, rows 24 courses (~2 m) foot to foot, only on the faces seen by those passing; stepped
#   battlements in blue enamel; a small square POSTAMENT by the eastern tower and a round one west of it, in the open
#   space before the gate (bronze bulls and serpents stood on such);
#   the PROCESSIONAL WAY paved down its middle with limestone flags 1.05 m square, at its sides with red breccia 66 cm
#   square; between WALLS 7 m THICK, 180 m long, with towers projecting slightly at intervals equal to their breadth,
#   black and white lines down their edges dividing the friezes into panels of two LIONS (each ~2 m long), 60 a side,
#   white with yellow manes or yellow with red (now green) ones on light or dark blue, a plinth of rosettes below;
#   Wikipedia "Ishtar Gate": 14 m x 30 m (Pergamon), the lions 46 bricks in 11 courses; A. George (SOAS), via Live
#   Science: the inner gate ~25 m from the roadway to its towers' tops. OSM (c) OpenStreetMap contributors, ODbL 1.0
#   (code/tools/archgen/osm/ishtar-gate.json): the lion walls' axis and their faces ~22 m apart, the gate's ruin 47 m across.
# ESTIMATED: every width and depth of the gate blocks (the towers 4.6 / 7 m across, the passages 4.4 / 4.8 m, the
#   chambers' sizes), the rear gate's walls' and towers' heights under its 25 m, the side doorways' size, the lion
#   walls' height (12 m), the square before the gate (8 m deep: the lion walls end short of it, as on OSM), the walls'
#   stubs and their one tower each, the lions walking TOWARD the gate (sources disagree), the bulls and dragons walking
#   toward the passage; which panel takes which lion colour; the rosette archivolt round the front passage (after the Berlin
#   rebuilding) and the four rows on the rear gate's city face; the merlons' three equal tiers.
# NOT BUILT: the cedar doors, the bronze figures on the postaments, the lower rows of unglazed relief (below the
#   raised roadway), the great inscription, the temple of Ninmakh across the square, the Southern Citadel.
#
# Writes assets/architecture/ishtar-gate.json and assets/finishes/ishtar-gate.json (+ the glazed-brick patterns in
# tiles.json: mesopotamia.py), adds both to assets/index.json under the lock.
#     python3 code/tools/archgen/ishtar.py
import os, math, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, ROUND, wall_at, index_add
import mesopotamia as M

M.install(drop=["ishtar procession", "ishtar procession left", "ishtar rosettes", "ishtar brick", "ishtar merlon"])

D = Doc()
Y0 = .12                                    # the paving's top
MER = M.Merlons(mh=1.5)                     # the stepped merlons, by group ("glazed", "mud")
MER_LW = M.Merlons(mh=1.5, step=3.0)        # (the lion walls': one to a panel or tower, on the street's edge)
MER_MUD = M.Merlons(mh=1.5, step=2.6)       # (the crude-brick walls')
GLAZED, MUD = [], []                        # the glazed blocks; the crude-brick walls
SIDE = {-1: "east", 1: "west"}              # (+x is west)


def box(name, x0, x1, z0, z1, y0, y1, about=None, group=GLAZED):
    group.append(name)
    return D.add(name, {"type": "box", "width": r4(x1 - x0), "length": r4(z1 - z0), "height": r4(y1 - y0),
                        "at": [[r4((x0 + x1) / 2), r4(y0), r4((z0 + z1) / 2), 0]]}, about)


def passage_wall(name, x0, x1, z0, z1, h, pw, spr, about=None, group=GLAZED):
    """a block x0..x1 by z0..z1 with an arched passage (pw wide, springing at spr) through it along z, centred"""
    group.append(name)
    w = x1 - x0
    return D.add(name, {"type": "wall", "width": r4(w), "height": r4(h), "thickness": r4(z1 - z0), "glass": False,
                        "openings": [{"at": r4(w / 2), "width": pw, "sill": 0, "springing": spr, "head": ROUND, "glass": False}],
                        "at": [wall_at((x0 + x1) / 2, Y0, (z0 + z1) / 2, 0, z1 - z0)]}, about)


# ---- the paving -----------------------------------------------------------------------------------------------------
SQ = (-46.0, 46.0, -62.0, 12.0)             # the square before, between and behind the gates (x0, x1, z0, z1)
WAY = (-11.0, 11.0, 12.0, 192.0)            # the Processional Way between its lion walls
D.add("square paving", {"type": "prism", "plan": {"rect": [SQ[1] - SQ[0], SQ[3] - SQ[2]]}, "height": Y0, "flatRoof": True, "walked": True,
                        "at": [[0, 0, r4((SQ[2] + SQ[3]) / 2), 0]]},
      about="the open space before the gate, the road through it and the high open space behind (limestone flags in bitumen)")
D.add("processional way", {"type": "prism", "plan": {"rect": [WAY[1] - WAY[0], WAY[3] - WAY[2]]}, "height": Y0, "flatRoof": True, "walked": True,
                           "at": [[0, 0, r4((WAY[2] + WAY[3]) / 2), 0]]},
      about="the Processional Way: limestone flags 1.05 m square down its middle, red breccia slabs 66 cm square at its sides")

# ---- THE FRONT (NORTH) GATE: Pergamon's proportions ---------------------------------------------------------------
TH1, MH1, SH1, EH1 = 12.3, 10.6, 8.6, 9.6   # towers, middle, wings, end buttresses (to the merlons' foot: +1.6 -> 14 m)
PW1, SP1 = 4.4, 6.6                          # the passage: width, springing (crown 8.8)
F_TF, F_MF, F_CH0, F_CH1, F_B = 5.2, 0.0, -4.0, -8.5, -13.3      # z: towers' front, middle's front, the chamber, the back
F_MX, F_TX, F_CX, F_WX, F_EX = 3.4, 8.0, 6.5, 12.6, 15.0         # x: middle, towers, chamber, wings, buttresses (halves)
F_WF, F_EF = 3.0, 4.0                                             # the wings' and buttresses' fronts
DOOR_W, DOOR_S = 2.4, 3.4                                         # the side doorways (crown 4.6)
passage_wall("front gate middle", -F_MX, F_MX, F_CH0, F_MF, MH1, PW1, SP1,
             about="the front gate's middle between its towers: the arched passage (the first of its doors)")


def u_ring(r0, r1, spr, n=16):
    """an arch's ring from radius r0 to r1 carried down its jambs to the ground: a U outline for a `screen` (x across, y up)"""
    arc = lambda r, a0, a1: [(r4(r * math.cos(a0 + (a1 - a0) * k / n)), r4(spr + r * math.sin(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
    return [(-r1, 0.0)] + arc(r1, math.pi, 0.0) + [(r1, 0.0), (r0, 0.0)] + arc(r0, 0.0, math.pi) + [(-r0, 0.0)]


ARCHI = []
def archivolt(name, z, pw, spr, band=.5, e=.07, look=1):
    """THE ARCHIVOLT round a passage on a face looking +z at z: a border of rosettes `band` wide between a yellow edge on
    the arch and a white one outside, each a screen standing a little proud of the face (the edges prouder)"""
    r0 = pw / 2
    for k, (a, b, t, what) in enumerate(((r0, r0 + e, .14, "yellow"), (r0 + e, r0 + e + band, .1, "band"), (r0 + e + band, r0 + 2 * e + band, .14, "white"))):
        nm = D.add(f"{name} {what}", {"type": "screen", "outline": [list(q) for q in u_ring(a, b, spr)], "t": t, "at": [[0, Y0, r4(z + look * t), 0 if look > 0 else r4(math.pi)]]},
                   about="the archivolt round a passage: a border of rosettes edged yellow on the arch and white outside" if k == 0 and not ARCHI else None)
        ARCHI.append((nm, what))


archivolt("front archivolt", F_MF, PW1, SP1)
for s in (-1, 1):
    sd = SIDE[s]
    box(f"front tower {sd}", s * F_MX if s > 0 else -F_TX, F_TX if s > 0 else -F_MX, F_CH0, F_TF, Y0, Y0 + TH1,
        about="the two widely projecting towers at the front gate's entrance" if s < 0 else None)
    box(f"front chamber wall {sd}", F_CX if s > 0 else -F_TX, F_TX if s > 0 else -F_CX, F_CH1, F_CH0, Y0, Y0 + MH1,
        about="the ends of the gateway chamber lying ACROSS the axis (where the door leaves opened back)" if s < 0 else None)
passage_wall("front gate back", -F_TX, F_TX, F_B, F_CH1, MH1, PW1, SP1, about="the chamber's back wall: the second door's passage")
box("front chamber roof", -F_CX, F_CX, F_CH1, F_CH0, Y0 + 9.2, Y0 + MH1, about="the chamber's roof (it was probably roofed: Koldewey)")
for s in (-1, 1):
    sd = SIDE[s]; x0, x1 = (F_TX, F_WX) if s > 0 else (-F_WX, -F_TX)
    GLAZED.append(f"front wing {sd}")
    D.add(f"front wing {sd}", {"type": "wall", "width": r4(x1 - x0), "height": SH1, "thickness": r4(F_WF - F_B), "glass": False,
                                "openings": [{"at": r4((x1 - x0) / 2), "width": DOOR_W, "sill": 0, "springing": DOOR_S, "head": ROUND, "glass": False}],
                                "at": [wall_at((x0 + x1) / 2, Y0, (F_WF + F_B) / 2, 0, F_WF - F_B)]},
          about="the front gate's wings of burnt brick carried on lower either side, a doorway through each (the side entrances)" if s < 0 else None)
    x0, x1 = (F_WX, F_EX) if s > 0 else (-F_EX, -F_WX)
    box(f"front buttress {sd}", x0, x1, F_B, F_EF, Y0, Y0 + EH1, about="the buttresses ending the wings" if s < 0 else None)
for s in (-1, 1):
    sd = SIDE[s]
    MER.rect("glazed", s * (F_MX + F_TX) / 2, F_CH0, F_TF, F_TX - F_MX, Y0 + TH1)
    MER.rect("glazed", s * (F_TX + F_WX) / 2, F_B, F_WF, F_WX - F_TX, Y0 + SH1, sides="ns")
    MER.rect("glazed", s * (F_WX + F_EX) / 2, F_B, F_EF, F_EX - F_WX, Y0 + EH1)
MER.rect("glazed", 0, F_CH0, F_MF, 2 * F_MX, Y0 + MH1, sides="s")
MER.rect("glazed", 0, F_B, F_CH1, 2 * F_TX, Y0 + MH1, sides="nwe")
for s in (-1, 1):
    MER.rect("glazed", s * (F_CX + F_TX) / 2, F_CH1, F_CH0, F_TX - F_CX, Y0 + MH1, sides="e" if s > 0 else "w")

# ---- the court between the gates: the space between the two city walls -------------------------------------------
R_TF = -17.0                                # the rear gate's towers' front
for s in (-1, 1):
    sd = SIDE[s]
    box(f"connecting wall {sd}", 8.0 if s > 0 else -10.0, 10.0 if s > 0 else -8.0, R_TF, F_B, Y0, Y0 + 8.0,
        about="the short walls joining the two gateways into one block, closing the court between them" if s < 0 else None)
    MER.rect("glazed", s * 9.0, R_TF, F_B, 2.0, Y0 + 8.0, sides="ew")

# ---- THE REAR (SOUTH, MAIN) GATE: ~25 m -----------------------------------------------------------------------------
TH2, MH2, SH2, EH2 = 23.4, 19.0, 15.0, 16.5
PW2, SP2 = 4.8, 9.0                          # (crown 11.4)
R_MF, R_CH0, R_TB, R_CH1, R_B = -20.5, -25.0, -30.0, -38.0, -46.0
R_MX, R_TX, R_WX, R_EX = 4.0, 11.0, 19.0, 21.5
R_WB, R_EB, R_EF = -27.0, -28.0, -19.5
passage_wall("rear gate middle", -R_MX, R_MX, R_CH0, R_MF, MH2, PW2, SP2, about="the rear gate's middle: its passage between the towers")
for s in (-1, 1):
    sd = SIDE[s]
    box(f"rear tower {sd}", R_MX if s > 0 else -R_TX, R_TX if s > 0 else -R_MX, R_TB, R_TF, Y0, Y0 + TH2,
        about="the rear gate's towers, ~25 m to their merlons' tops" if s < 0 else None)
    box(f"rear chamber wall {sd}", R_MX if s > 0 else -R_TX, R_TX if s > 0 else -R_MX, R_CH1, R_TB, Y0, Y0 + MH2,
        about="the colossal walls of the gateway chamber running ALONG the axis" if s < 0 else None)
passage_wall("rear gate back", -R_TX, R_TX, R_B, R_CH1, MH2, PW2, SP2, about="the chamber's back wall and the passage out into the city")
archivolt("rear archivolt", R_B, PW2, SP2, look=-1)
box("rear chamber roof", -R_MX, R_MX, R_CH1, R_CH0, Y0 + 14.0, Y0 + MH2, about="the long chamber's roof")
for s in (-1, 1):
    sd = SIDE[s]; x0, x1 = (R_TX, R_WX) if s > 0 else (-R_WX, -R_TX)
    GLAZED.append(f"rear wing {sd}")
    D.add(f"rear wing {sd}", {"type": "wall", "width": r4(x1 - x0), "height": SH2, "thickness": r4(R_MF - R_WB), "glass": False,
                               "openings": [{"at": r4((x1 - x0) / 2), "width": DOOR_W, "sill": 0, "springing": DOOR_S, "head": ROUND, "glass": False}],
                               "at": [wall_at((x0 + x1) / 2, Y0, (R_MF + R_WB) / 2, 0, R_MF - R_WB)]},
          about="the rear gate's wings, each with its doorway" if s < 0 else None)
    x0, x1 = (R_WX, R_EX) if s > 0 else (-R_EX, -R_WX)
    box(f"rear buttress {sd}", x0, x1, R_EB, R_EF, Y0, Y0 + EH2)
for s in (-1, 1):
    sd = SIDE[s]
    MER.rect("glazed", s * (R_MX + R_TX) / 2, R_TB, R_TF, R_TX - R_MX, Y0 + TH2)
    MER.rect("glazed", s * (R_MX + R_TX) / 2, R_CH1, R_TB, R_TX - R_MX, Y0 + MH2, sides="e" if s > 0 else "w")
    MER.rect("glazed", s * (R_TX + R_WX) / 2, R_WB, R_MF, R_WX - R_TX, Y0 + SH2, sides="ns")
    MER.rect("glazed", s * (R_WX + R_EX) / 2, R_EB, R_EF, R_EX - R_WX, Y0 + EH2)
MER.rect("glazed", 0, R_CH0, R_MF, 2 * R_MX, Y0 + MH2, sides="s")
MER.rect("glazed", 0, R_B, R_CH1, 2 * R_TX, Y0 + MH2, sides="nwe")

# ---- the city walls' stubs: crude brick --------------------------------------------------------------------------------
N_Z0, N_Z1 = F_B, F_B + 3.72                # Nemetti-Enlil, the outer: 3.72 m; its towers 5.1 across, 5.8 deep
I_Z0, I_Z1 = R_WB, R_WB + 6.5               # Imgur-Enlil, the inner: 6.5 m, 7.2 m behind (I_Z1 = R_MF; N_Z0 - I_Z1 = 7.2)
WALL_END = 46.0
for s in (-1, 1):
    sd = SIDE[s]
    x0, x1 = (F_EX, WALL_END) if s > 0 else (-WALL_END, -F_EX)
    M.mudbrick_wall(D, f"nemetti-enlil {sd}", x0, x1, N_Z0, N_Z1, Y0 + 11.0, towers=[(s * 33.0, 5.1, N_Z1, N_Z1 + 5.8, Y0 + 13.0)], merl=MER_MUD,
                    about="NEMETTI-ENLIL, the outer of the inner town's two walls of crude brick, 3.72 m thick, its towers 5.1 m across standing out 5.8 m (Koldewey)" if s < 0 else None)
    x0, x1 = (R_EX, WALL_END) if s > 0 else (-WALL_END, -R_EX)
    M.mudbrick_wall(D, f"imgur-enlil {sd}", x0, x1, I_Z0, I_Z1, Y0 + 14.0, towers=[(s * 34.0, 9.5, I_Z0, I_Z0 + 8.06, Y0 + 16.5)], merl=MER_MUD,
                    about="IMGUR-ENLIL, the inner wall, 6.5 m thick, 7.2 m behind the outer, its towers 9.4-9.7 m across (Koldewey)" if s < 0 else None)
MUD += [n for n in D.parts if n.startswith(("nemetti", "imgur")) and "merlons" not in n]

# ---- the postaments before the gate ----------------------------------------------------------------------------------
POST = []
for nm, x, z, kind in (("postament east", -6.2, 7.4, "box"), ("postament west", 10.5, 8.6, "column")):
    for k, (y0, h, w) in enumerate(((Y0, .22, 2.0), (Y0 + .22, .9, 1.5), (Y0 + 1.12, .14, 1.75))):
        d = ({"type": "box", "width": w, "length": w, "height": h} if kind == "box" else {"type": "column", "radius": r4(w / 2), "height": h, "sides": 16})
        POST.append(D.add(f"{nm} {('plinth', 'die', 'cap')[k]}", {**d, "at": [[x, r4(y0), z, 0]]},
                          about=("the small square postament by the eastern tower (a bronze bull or serpent stood on such: Koldewey): a bitumen-dark "
                                 "plinth, the limestone die and its cap" if x < 0 else "the round postament to the west of it, in the open space before the gate")
                          if k == 0 else None))


# ---- THE PROCESSIONAL WAY'S LION WALLS --------------------------------------------------------------------------------
LW_T, LW_H, LW_P = 7.0, 12.0, 0.6           # 7 m thick (Koldewey), 12 m high (estimated), the towers standing out 0.6 m
N_BAYS = 30                                 # 30 towers and 30 panels a side, 6 m a pair: 180 m
LION_Y = 1.55                               # the lions' feet over the paving (on the plinth of rosettes)
LIONS = {}
for s in (-1, 1):
    sd = SIDE[s]
    x_in = s * -WAY[0]                      # the inner face (|x| 11)
    box(f"lion wall {sd}", x_in if s > 0 else x_in - LW_T, x_in + LW_T if s > 0 else x_in, WAY[2], WAY[3], 0, LW_H,
        about="the Processional Way's walls, 7 m thick and 180 m long, guarding the approach to the gate" if s < 0 else None)
    tw = [[r4(x_in - s * LW_P / 2), 0, r4(WAY[2] + 6 * k + 4.5), 0] for k in range(N_BAYS)]
    GLAZED.append(f"lion wall towers {sd}")
    D.add(f"lion wall towers {sd}", {"type": "box", "width": LW_P, "length": 3.0, "height": LW_H, "at": tw},
          about="its towers, standing out slightly, as far apart as they are broad" if s < 0 else None)
    MER_LW.rect("glazed", x_in + s * LW_T / 2, WAY[2], WAY[3], LW_T, LW_H, sides="w" if s > 0 else "e")
    side = "+x" if s < 0 else "-x"           # (the inner faces look across the street)
    right = M.walks_right(side, -1)          # toward the gate: -z
    for k in range(N_BAYS):
        for kind, x, z in (("lion white" if k % 2 == 0 else "lion yellow", x_in, WAY[2] + 6 * k + 1.5),
                           ("lion yellow" if k % 2 == 0 else "lion white", x_in - s * LW_P, WAY[2] + 6 * k + 4.5)):
            LIONS.setdefault((sd, kind, not right), []).append([r4(x), r4(Y0 + LION_Y), r4(z), r4(M.face_yaw(side))])

# ---- THE RELIEFS: bulls and dragons on the faces seen by those passing ----------------------------------------------
ROWS = lambda y_top, y0=1.0: [y for y in (y0 + 2.0 * k for k in range(20)) if y + 1.35 <= y_top - 0.8]
FIG = {}


def faces(side, face, t0, t1, h, n, toward, y0=1.0, coarse=False, top=None, coarse_over=10.0):
    """rows of figures on one face: bulls and dragons in alternate rows, walking `toward` (+1/-1 along t); plaques over
    10 m (or every one, `coarse`: faces seen only from a distance) get the cheaper outline"""
    right = M.walks_right(side, toward)
    for i, y in enumerate(ROWS(h, y0)):
        if top is not None and y > top: break
        kind = "bull" if i % 2 == 0 else "dragon"
        eps = M.COARSE if coarse or y > coarse_over else M.FINE
        FIG.setdefault((kind, not right, eps), []).extend(M.row_places(side, face, t0, t1, [Y0 + y], n))


for s in (-1, 1):
    # the front gate: towers' fronts and both their sides, the wings' fronts over the doorways, the buttresses
    faces("+z", F_TF, s * F_MX, s * F_TX, TH1, 2, -s)
    faces("-x" if s > 0 else "+x", s * F_MX, F_MF, F_TF, TH1, 2, -1)
    faces("+x" if s > 0 else "-x", s * F_TX, F_WF, F_TF, TH1, 1, -1)
    faces("+z", F_WF, s * F_TX, s * F_WX, SH1, 2, -s, y0=5.0)
    faces("+z", F_EF, s * F_WX, s * F_EX, EH1, 1, -s, y0=5.0 if s > 0 else 1.0)       # (the west one over the inscription)
    # the rear gate, across the court and the space between the walls
    faces("+z", R_TF, s * R_MX, s * R_TX, TH2, 3, -s, coarse=True)
    faces("-x" if s > 0 else "+x", s * R_MX, R_MF, R_TF, TH2, 1, -1, coarse=True)
    faces("+x" if s > 0 else "-x", s * R_TX, R_MF, R_TF, TH2, 1, -1, coarse=True)
    faces("+z", R_MF, s * R_TX, s * R_WX, SH2, 3, -s, y0=5.0, coarse=True)
    faces("+z", R_EF, s * R_WX, s * R_EX, EH2, 1, -s, coarse=True)
    # the rear gate's CITY face, where most walkers come to it: four rows either side of the passage
    faces("-z", R_B, s * (PW2 / 2 + 0.3), s * R_TX, MH2, 3, -s, top=11.0, coarse_over=8.0)
for i, y in enumerate(ROWS(MH2, 13.0)):       # over the rear gate's passages, the court's and the city's
    for s in (-1, 1):
        kind = "bull" if i % 2 == 0 else "dragon"
        FIG.setdefault((kind, not M.walks_right("+z", -s), M.COARSE), []).extend(M.row_places("+z", R_MF, s * 0.0, s * R_MX, [Y0 + y], 1, margin=0.1))
        FIG.setdefault((kind, not M.walks_right("-z", -s), M.COARSE), []).extend(M.row_places("-z", R_B, s * 0.0, s * R_TX, [Y0 + y], 3, margin=0.1))

# THE BUILDING INSCRIPTION beside the gate, as in Berlin: on the west buttress's front, under its figures
INS = (2.0, 3.4)
D.add("inscription", {"type": "screen", "outline": [[-1.0, 0], [1.0, 0], [1.0, INS[1]], [-1.0, INS[1]]], "t": .06,
                      "at": [[r4((F_WX + F_EX) / 2), r4(Y0 + .7), r4(F_EF + .05), 0]]},   # (set 1 cm into the face)
      about="Nebuchadnezzar's building inscription in white cuneiform on blue glaze, set beside the gate (as in the Pergamon Museum)")

PLAQUES = []
for (kind, flip, eps), places in sorted(FIG.items()):
    nm = f"relief {kind}s{' left' if flip else ''}{' far' if eps == M.COARSE else ''}"
    D.add(nm, M.figure_part(kind, places, flip, eps=eps),
          about="the reliefs: AUROCHS (Adad's bulls) and MUSHHUSHSHU (Marduk's dragons) in alternate rows, moulded brick a few cm proud, glazed" if not PLAQUES else None)
    PLAQUES.append((nm, kind, flip))
for (sd, kind, flip), places in sorted(LIONS.items()):
    nm = f"lions {sd} {kind.split()[1]}"
    D.add(nm, M.figure_part(kind, places, flip, eps=.035),
          about="the 120 striding lions of Ishtar, 60 a side, one to each panel between the towers and one on each tower" if not any(p[0].startswith("lions") for p in PLAQUES) else None)
    PLAQUES.append((nm, kind, flip))

GLZ_M = MER.write(D, "merlons", "glazed", about="the stepped merlons: little three-tier ziggurats of blue glaze, each step edged white and yellow")
LW_M = MER_LW.write(D, "lion wall merlons", "glazed")
MUD_M = MER_MUD.write(D, "mud merlons", "mud", about="the crude-brick walls' stepped merlons")
D.first(["square paving", "processional way"])

ABOUT = ("THE ISHTAR GATE OF BABYLON (Nebuchadnezzar II, c. 575 BC) in its place on the north of the city: the DOUBLE GATE through "
         "the two inner town walls -- the front gate (14 m, 30 m across its wings: the part rebuilt in Berlin's Pergamon Museum) and the "
         "rear gate rising to ~25 m behind it, each with two widely projecting towers at its entrance and a gateway chamber behind "
         "(across the axis in the front gate, along it in the rear), joined into one block round a small court, wings with side doorways, "
         "stepped blue-glazed merlons on every head; the crude-brick walls NEMETTI-ENLIL and IMGUR-ENLIL as stubs; before it the "
         "PROCESSIONAL WAY, 22 m wide between 7 m walls 180 m long, paved with limestone and red breccia, its 120 LIONS striding toward "
         "the gate over a plinth of rosettes. Every face seen by those passing is lapis-blue glazed brick in rows of AUROCHS and "
         "MUSHHUSHSHU in moulded relief, 13 courses high on rows 2 m apart; rosette borders under the merlons. "
         "Sources: R. Koldewey, The Excavations at Babylon (1914); Wikipedia; OSM plan (c) OpenStreetMap contributors, ODbL 1.0. "
         "Frame: +z north (the street's axis, ~12.5 deg west of true north), +x west. (code/tools/archgen/ishtar.py, mesopotamia.py)")
D.write("assets/architecture/ishtar-gate.json", name="Ishtar Gate", about=ABOUT, params={"detail": 4}, era="-575-today", region="Mesopotamia")

# ---- the finish ------------------------------------------------------------------------------------------------------
BANDS = [([f"front tower {SIDE[s]}" for s in (-1, 1)], TH1), (["front gate middle", "front gate back"], MH1),
         ([f"front wing {SIDE[s]}" for s in (-1, 1)], SH1), ([f"front buttress {SIDE[s]}" for s in (-1, 1)], EH1),
         ([f"rear tower {SIDE[s]}" for s in (-1, 1)], TH2), (["rear gate middle", "rear gate back"] + [f"rear chamber wall {SIDE[s]}" for s in (-1, 1)], MH2),
         ([f"rear wing {SIDE[s]}" for s in (-1, 1)], SH2), ([f"rear buttress {SIDE[s]}" for s in (-1, 1)], EH2)]
LW = [f"lion wall {SIDE[s]}" for s in (-1, 1)]; LT = [f"lion wall towers {SIDE[s]}" for s in (-1, 1)]
rules = [{"parts": ["processional way"], "within": [-5.25, WAY[2], 5.25, WAY[3]], "pattern": "floors/flagstones", "palette": "limestone", "scale": 1.0,
          "_about": "the middle: limestone flags 1.05 m square"},
         {"parts": ["processional way"], "pattern": "floors/flagstones", "palette": "granite-red", "scale": 0.63, "_about": "the sides: red breccia, 66 cm"},
         {"parts": ["square paving"], "pattern": "floors/flagstones", "palette": "limestone", "_about": "the flags before and through the gate"},
         {"parts": [n for n in POST if n.endswith("plinth")], "color": "#2e2924", "accent": "#1f1b18", "pat": "ashlar", "_about": "the postaments' bitumen-dark plinths"},
         {"parts": POST, "pattern": "stone/ashlar", "palette": "limestone", "_about": "their limestone dies and caps"}]
rules += [{"parts": ["inscription"], "pattern": "tiles/babylon inscription", "whole": True, "align": "part", "_about": "the cuneiform"},
          {"parts": [nm for nm, w in ARCHI if w == "band"], "pattern": "tiles/babylon archivolt", "_about": "the archivolt's rosettes"},
          {"parts": [nm for nm, w in ARCHI if w == "yellow"], "pattern": "tiles/babylon edge yellow"},
          {"parts": [nm for nm, w in ARCHI if w == "white"], "pattern": "tiles/babylon edge white"}]
rules += [M.plaque_rule([nm], kind, flip) for nm, kind, flip in PLAQUES]
rules += [{"parts": MUD_M, "pattern": "stone/brick", "palette": "mudbrick", "_about": "the crude-brick walls' battlements"},
          {"parts": GLZ_M + LW_M, "surface": "wall", "pattern": "tiles/babylon merlon", "params": {"H": 0.5}, "align": "part",
           "_about": "every step of the merlons edged white and yellow along its top"},
          {"parts": GLZ_M + LW_M, "pattern": "tiles/babylon brick"}]
for parts, h in BANDS:
    rules.append({"parts": parts, "surface": "wall", "above": r4(Y0 + h - .6), "below": r4(Y0 + h), "pattern": "tiles/babylon rosettes", "align": "above",
                  "_about": "the rosette border under the merlons"})
IN = [-WAY[1] - .01, WAY[2], -WAY[0] + .01, WAY[3]]        # (the street's faces only: the walls' and towers' inner faces)
LB = r4(Y0 + LION_Y + 1.4)                                   # the band over the lions
rules += [{"parts": LW + LT, "surface": "wall", "within": IN, "above": .3, "below": 1.5, "pattern": "tiles/babylon rosettes 2", "align": "above",
           "_about": "the lion walls' plinth: two rows of rosettes"},
          {"parts": LW + LT, "surface": "wall", "within": IN, "above": 1.5, "below": 1.62, "pattern": "tiles/babylon lion plinth edge", "align": "above",
           "_about": "the orange line the lions walk on"},
          {"parts": LW + LT, "surface": "wall", "within": IN, "above": LB, "below": r4(LB + .6), "pattern": "tiles/babylon rosettes", "align": "above",
           "_about": "the band over the lions"},
          {"parts": LW, "surface": "wall", "within": IN, "above": 1.62, "below": LB, "pattern": "tiles/babylon brick light",
           "_about": "the panels between the towers: the lions' light blue ground"},
          {"parts": LT, "surface": "wall", "within": IN, "pattern": "tiles/babylon tower edge", "whole": True,
           "_about": "the towers' faces, a dark line down their edges dividing the friezes into panels"},
          {"parts": LW, "surface": "wall", "within": IN, "pattern": "tiles/babylon brick", "_about": "the street faces over the frieze: dark blue"}]
rules += [{"parts": LT, "pattern": "tiles/babylon brick"},
          {"parts": LW, "pattern": "stone/brick", "palette": "ur-brick", "_about": "the lion walls' backs and heads: plain burnt brick"},
          {"parts": MUD, "pattern": "stone/brick", "palette": "mudbrick", "_about": "Imgur-Enlil and Nemetti-Enlil: crude brick"},
          {"parts": ["connecting wall east", "connecting wall west"], "pattern": "tiles/babylon brick"},
          {"surface": "floor", "pattern": "tiles/babylon brick", "_about": "the heads of the towers and walls"},
          {"pattern": "tiles/babylon brick", "_about": "every other face: the plain lapis-blue glaze"}]
fin = {"name": "Ishtar Gate", "building": "architecture/ishtar-gate",
       "_about": "The Ishtar Gate in Babylon (written by code/tools/archgen/ishtar.py): lapis-blue glazed brick, the bulls and dragons in moulded relief, "
                 "white rosette borders, the lions of the Processional Way on light blue, limestone and breccia paving, crude-brick city walls.",
       "stone": {"color": "#1d4f9c", "accent": "#16397a", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/ishtar-gate.json", fin)
index_add(("Architecture", "architecture/ishtar-gate"), ("Finishes", "finishes/ishtar-gate"))
print("ishtar-gate: parts", len(D.parts), "plaques", sum(len(D.parts[n]["at"]) for n, _, _ in PLAQUES))
