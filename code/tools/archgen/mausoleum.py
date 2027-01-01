# THE MAUSOLEUM AT HALICARNASSUS (Bodrum) -- the tomb of Mausolus, satrap of Caria (d. 353 BC), and his sister-wife
# Artemisia, c. 360-350 BC, by the architects Satyros and Pytheos, its sculpture by Skopas (east), Bryaxis (north),
# Timotheos (south) and Leochares (west): one of the Seven Wonders, standing till earthquakes of the 12th-15th
# centuries; its stones went into the Knights' castle of St Peter (1494-1522).
# RECONSTRUCTION: Kristian Jeppesen's (The Maussolleion at Halikarnassos, 1981-2004, the Danish excavations 1966-77),
# with Waywell's placing of the free-standing sculpture on the podium's steps (the British Museum's model).
# SOURCED: Pliny NH 36.30-31 -- 140 ft (about 43-45 m) high; 36 columns round the "pteron"; over it a pyramid of 24
#   steps; on top a marble four-horse chariot (quadriga). The Danish project (sdu.dk, "Maussolleion"): the FOUNDATION
#   CUTTING in the rock 32.5 x 38.5 m (the "Quadrangle"), the TOMB CHAMBER in its middle; 11 x 9 IONIC columns about
#   10 m high; a roof of 24 large marble steps; lions along the roof, the quadriga on top, the Amazon frieze; the
#   TERRACE (precinct) about 242 x 105 m, its large ENTRANCE BUILDING (propylon) in its EAST wall toward the agora, the
#   main street along its north side. Wikipedia: the statues on several levels (Pliny), horsemen at the podium's
#   corners, some twenty lions (~1.5 m long) found, a chariot wheel ~2 m across; the "western staircase" down to the
#   chamber; the friezes: Amazonomachy, centauromachy, chariot race. OpenStreetMap: the fenced site "Halikarnas
#   Mozolesi" (some 70 x 80 m, the modern museum ground over the pit and the terrace's middle) -- the pit itself is not
#   mapped, so it gives the site's orientation (on the grid, the long sides east-west) and not the plan.
# ESTIMATED: the podium's three tiers and their ledges (5.4, 6.0 and 6.4 m; the battle groups life size on the first
#   ledge, the hunt at 1.25 x on the second -- Waywell), the column height (10.8 m) and interaxial (3.0 m: 30 x 24 m
#   between the corner axes), the entablature (Asia Minor Ionic: architrave and dentils, no frieze -- the Amazon frieze
#   is the podium's crown, as Jeppesen and the BM place it), the centauromachy round the first tier's crown, the chariot
#   frieze round the cella wall's head inside the colonnade; the pyramid's tread (.33 m) and rise (.3 m); the quadriga's
#   pedestal and size; the 36 portrait statues between the columns (about 3 m); 36 lions at the pyramid's foot, one a
#   bay; the burial chamber (7 x 5 x 3.6 m) and the passage and stair from the west (Newton's "western staircase");
#   where the monument stands in its terrace; the terrace wall's height and the propylon's plan.
# Frame: +x east, +z south, y up from the terrace's paving; the monument's middle at the origin.
#     python3 code/tools/archgen/mausoleum.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, tiles, split
from statuary import statue
from stairs import top_flight
from quadriga import quadriga
from nabataean import relief_horse
from hellenistic import stepped_roof, frieze_band, marble_figure, lion_standing, boar

NAME = "mausoleum-halicarnassus"
D = Doc(); A = D.add
Q = math.pi / 2
box = lambda w, l, h, at, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": at, **kw}
bx = lambda x0, z0, x1, z1, y0, y1, **kw: box(x1 - x0, z1 - z0, y1 - y0, [P_((x0 + x1) / 2, y0, (z0 + z1) / 2)], **kw)
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]

# ---------------------------------------------------------------- THE TERRACE (242 x 105 m, the propylon east)
TX0, TX1, TZ = -92.0, 150.0, 52.5               # the terrace inside its wall (x), half its depth (z)
WT, WH = 1.4, 3.6                                # its wall's thickness and height
# the stair down to the tomb: its trench west of the podium (open), from the paving down to the passage
YF = -4.5                                        # the chamber's and the passage's floor
DW = 1.8                                         # the stair's and the passage's width
TR = (-27.8, -DW / 2 - .1, -19.4, DW / 2 + .1)   # the trench's hole in the paving (x0, z0, x1, z1)
D.slabs("terrace", split(tiles(TX0, -TZ, TX1, TZ, [TR]), 30.0), -.4, .4, walked=True)
D.parts["terrace"]["_about"] = ("the TERRACE (some 242 by 105 m, Jeppesen), paved, levelled over the slope above the harbour; the monument in its "
                                "western half, the propylon in the east wall")
A("terrace wall", box(TX1 - TX0 + 2 * WT, WT, WH, [P_((TX0 + TX1) / 2, 0, s * (TZ + WT / 2)) for s in (-1, 1)]),
  about="the TERRACE WALL (the peribolos) of green volcanic stone, ashlar")
A("terrace wall west", box(WT, 2 * TZ, WH, [P_(TX0 - WT / 2, 0, 0)]))
PG = 7.2                                        # the propylon's half width (z)
A("terrace wall east", box(WT, TZ - PG, WH, [P_(TX1 + WT / 2, 0, s * (TZ + PG) / 2) for s in (-1, 1)]))
A("wall coping", box(TX1 - TX0 + 2 * WT + .2, WT + .2, .25, [P_((TX0 + TX1) / 2, WH, s * (TZ + WT / 2)) for s in (-1, 1)]))
A("wall coping 2", box(WT + .2, 2 * TZ, .25, [P_(TX0 - WT / 2, WH, 0)]))
A("wall coping 3", box(WT + .2, TZ - PG, .25, [P_(TX1 + WT / 2, WH, s * (TZ + PG) / 2) for s in (-1, 1)]))

# ---------------------------------------------------------------- THE PROPYLON in the east wall
PX = TX1 + WT / 2                               # its cross wall on the terrace wall's line
PD = 5.0                                        # each porch's depth (x) out from the cross wall
PH, PE = 6.4, 1.4                               # its columns' height, its entablature's
A("propylon cross wall", box(1.2, PG - 1.9, PH, [P_(PX, 0, s * (PG + 1.9) / 2) for s in (-1, 1)]),
  about="the PROPYLON, the terrace's gate building on its east side toward the agora: a cross wall with one great door, a porch of "
        "four Ionic columns before and behind it, side walls (antae), a gabled roof")
A("propylon lintel", box(1.2, 3.8, PH - 5.2, [P_(PX, 5.2, 0)]))
A("propylon side walls", box(2 * PD + 1.2, .9, PH + .2, [P_(PX, 0, s * (PG - .45)) for s in (-1, 1)]))
A("propylon floor", box(2 * PD + 1.2, 2 * PG, .2, [P_(PX, 0, 0)], walked=True))
A("propylon steps", {"type": "crepidoma", "width": r4(2 * PD + 1.2), "length": r4(2 * PG), "steps": 1, "stepH": .2, "stepOut": .01, "at": [P_(PX, 0, 0)], "walked": True})
for s, nm in ((1, "propylon columns east"), (-1, "propylon columns west")):
    A(nm, {"type": "colonnade", "order": "ionic", "count": 4, "spacing": 3.4, "columnR": .38, "height": PH, "sides": 12,
           "entablature": {"h": PE, "cornice": {"h": .3, "out": .25}}, "at": [P_(PX + s * (PD - .5), .2, 0, Q)]},
      about="its porches' Ionic columns" if s > 0 else None)
A("propylon entablature", box(2 * PD + 1.2, .9, PE, [P_(PX, PH + .2, s * (PG - .45)) for s in (-1, 1)]))
A("propylon ceiling", box(2 * PD + 1.0, 2 * PG - 1.6, .4, [P_(PX, PH + .2 + PE - .4, 0)]))
A("propylon roof", {"type": "roof", "form": "gable", "width": r4(2 * PG + .6), "length": r4(2 * PD + 1.8), "pitch": 14, "rake": {"h": .5, "out": .15},
                    "at": [P_(PX, PH + .2 + PE, 0, Q)]}, about="its gabled roof, a pediment over each porch")

# ---------------------------------------------------------------- THE PODIUM: a stepped base and three tiers with ledges
B0 = (38.4, 32.4)                               # the stepped base's foot = the foundation cutting (Jeppesen 38.5 x 32.5)
A("base steps", {"type": "crepidoma", "width": 36.6, "length": 30.6, "steps": 3, "stepH": .4, "stepOut": .45, "at": [P_(0, 0, 0)], "walked": True},
  about="the podium's STEPPED BASE, three steps over the foundation cutting in the rock (38.5 x 32.5 m)")
TIERS = [(36.2, 30.2, 1.2, 6.6), (34.0, 28.0, 6.6, 12.6), (31.4, 25.4, 12.6, 18.4)]     # (w, l, foot, head) of each tier's body
for k, (w, l, y0, y1) in enumerate(TIERS):
    A(f"podium foot {k + 1}", box(w + .4, l + .4, .45, [P_(0, y0, 0)]), about="each tier's moulded foot" if k == 0 else None)
    A(f"podium tier {k + 1}", box(w, l, y1 - y0 - .45 - (.3 if k < 2 else 0), [P_(0, y0 + .45, 0)]),
      about=("the PODIUM in three tiers, some 19 m of marble ashlar over a core of green volcanic stone; the free-standing "
             "sculpture on the ledges between them -- battle groups life size on the first, the hunt larger on the second") if k == 0 else None)
    if k < 2:
        A(f"podium ledge {k + 1}", box(w + .5, l + .5, .3, [P_(0, y1 - .3, 0)]), about="each tier's crown, the ledge the statue groups stand on" if k == 0 else None)
# the friezes: the CENTAUROMACHY round the first tier's head, the AMAZONOMACHY round the podium's crown (Jeppesen)
w1, l1 = TIERS[0][:2]
FR_C = frieze_band(D, "centaur frieze", -w1 / 2, w1 / 2, -l1 / 2, l1 / 2, 5.25, .85,
                   about="the CENTAUROMACHY frieze, Lapiths and Centaurs, carved, the figures white on a blue ground")
w3, l3 = TIERS[2][:2]
FR_A = frieze_band(D, "amazon frieze", -w3 / 2, w3 / 2, -l3 / 2, l3 / 2, 17.1, 1.0, proud=.08,
                   about="the AMAZONOMACHY frieze round the podium's crown (Skopas, Bryaxis, Timotheos, Leochares: the British Museum's slabs) -- "
                         "Greeks and Amazons, on foot and mounted, white on a blue ground")
YT = 19.0
A("podium cornice", box(w3 + .8, l3 + .8, .6, [P_(0, 18.4, 0)]), about="the podium's crowning cornice")

# ---------------------------------------------------------------- THE PTERON: 36 Ionic columns round the cella
CW, CL = 30.0, 24.0                              # the corner columns' axes (x, z): 11 x 9 at 3.0 m
A("stylobate", box(CW + 1.6, CL + 1.6, .45, [P_(0, YT, 0)]), about="the stylobate the columns stand on")
YS = YT + .45
CH, ENT = 10.8, 2.0
A("peristyle", {"type": "colonnade", "plan": "peristyle", "order": "ionic", "front": 11, "side": 9, "width": CW, "length": CL,
                "columnR": .55, "height": CH, "sides": 16,
                "entablature": {"h": ENT, "cornice": {"h": .5, "out": .55}}, "at": [P_(0, YS, 0)]},
  about="the PTERON: 36 IONIC COLUMNS (Pliny), eleven along the long sides and nine on the short, about 10.8 m high; the entablature of "
        "the Asia Minor kind, architrave and dentils under the cornice")
# the dentils under the cornice, all round (small blocks, a third of a metre apart)
YD = YS + CH + ENT - .24                         # (under the cornice: the entablature is ENT high, the cornice .5 over it)
EO = .82 + .05                                   # (out from the axes: the entablature's face at .82)
dent = []
DS = .5                                          # (the dentils' spacing: fewer and larger than the real .3, for the triangles)
for i in range(int((CW + 2 * EO) / DS)):
    x = -(CW / 2 + EO) + DS / 2 + i * DS
    dent += [P_(x, YD, s * (CL / 2 + EO)) for s in (-1, 1)]
for j in range(int((CL + 2 * EO) / DS)):
    z = -(CL / 2 + EO) + DS / 2 + j * DS
    dent += [P_(s * (CW / 2 + EO), YD, z) for s in (-1, 1)]
A("dentils", box(.28, .28, .26, [P_(a, b - .02, c) for a, b, c, _ in dent]), about="the DENTILS of the Ionic cornice, white on a blue ground")
# the ARCHITRAVE's three fasciae, each standing a little out over the one below, and the small moulding over them
def ring(name, y, h, out, about=None):
    hw, hl = CW / 2 + .82 + out / 2, CL / 2 + .82 + out / 2
    A(name, box(2 * hw + out, out + .1, h, [P_(0, y, s * (hl + .05 - .05)) for s in (-1, 1)]), about=about)
    A(name + " ends", box(out + .1, 2 * hl - out, h, [P_(s * (hw + .05 - .05), y, 0) for s in (-1, 1)]))
YA = YS + CH
for k, (y0, h, o) in enumerate(((0, .3, .04), (.3, .32, .08), (.62, .33, .12), (.95, .1, .17))):
    ring(f"architrave {('fascia 1', 'fascia 2', 'fascia 3', 'moulding')[k]}", YA + y0, h, o,
         about="the ARCHITRAVE in three fasciae, each stepped out over the one below, a small moulding over them" if k == 0 else None)
A("dentil ground", box(CW + 2 * .82 + .1, .12, .3, [P_(0, YD - .04, s * (CL / 2 + .82 + .02)) for s in (-1, 1)]))
A("dentil ground ends", box(.12, CL + 2 * .82 - .02, .3, [P_(s * (CW / 2 + .82 + .02), YD - .04, 0) for s in (-1, 1)]))
# the CELLA: a closed block of marble within (the colonnade walk 2.7 m wide round it), the chariot frieze round its head
CI = 2.7
cw, cl = CW - 2 * CI, CL - 2 * CI
A("cella", box(cw, cl, CH, [P_(0, YS, 0)]), about="the CELLA within the colonnade: a closed block of white marble (no door has been found)")
FR_R = frieze_band(D, "chariot frieze", -cw / 2, cw / 2, -cl / 2, cl / 2, YS + CH - 1.3, .9, proud=.05,
                   about="the CHARIOT-RACE frieze round the cella wall's head inside the colonnade (its place estimated), white on blue")
# the coffered ceilings of the colonnade walk, from the entablature to the cella
YC = YS + CH
for nm, (w, l, x, z, nx, nz) in {"north": (CW, CI, 0, -(CL / 2 - CI / 2), 10, 1), "south": (CW, CI, 0, CL / 2 - CI / 2, 10, 1),
                                 "east": (CI, cl, CW / 2 - CI / 2, 0, 1, 6), "west": (CI, cl, -(CW / 2 - CI / 2), 0, 1, 6)}.items():
    A(f"pteron ceiling {nm}", {"type": "coffered-ceiling", "width": r4(w), "length": r4(l), "thickness": r4(ENT - .5), "nx": nx, "nz": nz, "depth": .3,
                               "steps": 2, "at": [P_(x, YC, z)]}, about="the COFFERED CEILING of the colonnade walk, its coffers painted blue" if nm == "north" else None)
A("roof slab", box(cw + .2, cl + .2, ENT - .5, [P_(0, YC, 0)]))
YR = YS + CH + ENT + .5                          # the cornice's top: the pyramid's foot

# ---------------------------------------------------------------- THE PYRAMID OF 24 STEPS; the lions at its foot
PW0, PL0 = CW - .8, CL - .8                     # its foot, the cornice's top round it left free for the lions
pyr, (TW_, TL_, YP) = stepped_roof(PW0, PL0, YR, 24, .3, .32,
                                   about="the PYRAMID of 24 marble steps (Pliny), each .3 m high, rising over the colonnade to the quadriga's pedestal")
A("pyramid", pyr)
A("roof deck", box(CW + 1.6, CL + 1.6, .5, [P_(0, YR - .5, 0)]), about="the deck inside the cornice the pyramid stands on")
LL = 1.55                                       # the lions' length (the BM's are about 1.5 m)
lions = []
for i in range(10):
    x = -CW / 2 + 1.5 + 3.0 * i
    lions += [P_(x, YR, -(CL / 2 + .45), math.pi), P_(x, YR, CL / 2 + .45, 0.0)]
for j in range(8):
    z = -CL / 2 + 1.5 + 3.0 * j
    lions += [P_(-(CW / 2 + .45), YR, z, -Q), P_(CW / 2 + .45, YR, z, Q)]
lion_standing(D, "lions", lions, LL, about="the LIONS standing round the foot of the pyramid, one over each bay, facing out (some twenty found, in the British Museum)")

A("sima", box(CW + 2 * 1.37, .1, .3, [P_(0, YR, s * (CL / 2 + 1.37 - .05)) for s in (-1, 1)]), about="the SIMA, a plain upturned lip round the cornice's edge")
A("sima ends", box(.1, CL + 2 * 1.37 - .2, .3, [P_(s * (CW / 2 + 1.37 - .05), YR, 0) for s in (-1, 1)]))

# ---------------------------------------------------------------- THE QUADRIGA on its pedestal
YQ = YP + 1.4
A("quadriga pedestal", box(10.0, 8.1, 1.4, [P_(0, YP, 0)]), about="the QUADRIGA's pedestal on the pyramid's top")
A("quadriga pedestal cap", box(10.3, 8.4, .2, [P_(0, YP + 1.2, 0)]), about="a thin cap moulding round its top edge")
q = quadriga(D, "quadriga ", .75, YQ, 0.0, S=2.0, yaw=Q, spacing=.95, fan=.06, material="marble", figure=None, head="draught", wheel=1.15, axle=-1.5, fine=True)
cx, cz = q["car"]
A("mausolus", statue((cx + .1, q["floor"], cz - .55), kind="man", style="greek", stone="marble", scale=1.75, seed=12, face=0.0, pose="orator"),
  about="MAUSOLUS in the chariot (the colossal 'Mausolus' of the British Museum, 3 m: here set in the car, as Pliny's chariot is read)")
A("artemisia", statue((cx - .1, q["floor"], cz + .55), kind="woman", style="greek", stone="marble", scale=1.7, seed=13, face=0.0, pose="offering"),
  about="ARTEMISIA beside him")

# ---------------------------------------------------------------- THE PORTRAIT STATUES BETWEEN THE COLUMNS
st = []
for i in range(10):
    x = -CW / 2 + 1.5 + 3.0 * i
    st += [(x, -CL / 2, Q), (x, CL / 2, -Q)]
for j in range(8):
    z = -CL / 2 + 1.5 + 3.0 * j
    st += [(-CW / 2, z, math.pi), (CW / 2, z, 0.0)]
for k, (x, z, f) in enumerate(st):
    A(f"statue {k + 1}", statue((x, YS, z), kind="woman" if k % 3 == 1 else "man", style="greek", stone="marble", scale=1.65, seed=20 + k, face=f,
                                pose=("contrapposto", "orator", "offering", "contrapposto", "hand on hip")[k % 5]),
      about="the PORTRAIT STATUES standing between the columns, about 3 m -- the Hecatomnid dynasty, Mausolus's forebears" if k == 0 else None)

# ---------------------------------------------------------------- THE STATUE GROUPS ON THE PODIUM'S LEDGES
# the first ledge (y 6.6, 1.2 m deep before the second tier): BATTLE -- Greeks against Persians and Amazons, life size
# (1.8 m): a warrior striding at his foe, the foe (an Amazon with her axe, an archer) or a fallen man between
def ledge_line(w_out, l_out, w_in, l_in, y, n_long, n_short):
    """points along a ledge's middle line (x, y, z, yaw facing out) and the direction along it: n_long a long side,
    n_short a short; ((x, y, z, yaw_out), (dx, dz)) for each"""
    mx, mz = (w_out + w_in) / 4, (l_out + l_in) / 4
    out = []
    for s in (-1, 1):
        for i in range(n_long):
            x = -w_in / 2 + w_in * (i + .5) / n_long
            out.append(((x, y, s * mz, 0.0 if s > 0 else math.pi), (1, 0)))
        for j in range(n_short):
            z = -l_in / 2 + l_in * (j + .5) / n_short
            out.append(((s * mx, y, z, Q if s > 0 else -Q), (0, 1)))
    return out
fight = {"warrior": [], "amazon": [], "fallen": [], "archer": []}
for k, ((x, y, z, yo), (dx, dz)) in enumerate(ledge_line(w1 + .5, l1 + .5, TIERS[1][0], TIERS[1][1], 6.6, 6, 5)):
    a = math.atan2(dx, dz)                       # (yaw that faces along +d)
    foe = ("amazon", "archer", "amazon", "fallen")[k % 4]
    fight["warrior"].append(P_(x - dx * .75, y, z - dz * .75, a + .35 * (1 if k % 2 else -1)))
    fight[foe].append(P_(x + dx * .75, y, z + dz * .75, a + math.pi + (.3 if foe != "fallen" else 0)))
for pose, pl in fight.items():
    marble_figure(D, f"battle {pose}", pl, 1.8, pose=pose, seed=len(pose),
                  about="the BATTLE GROUPS on the first ledge, life size: Greeks fighting Amazons and Persian archers, a fallen man between" if pose == "warrior" else None)
# the four corners of the first ledge: a HORSEMAN each (Wikipedia: horsemen at the podium's corners)
HS1 = 1.1
LEGS_FIRST = ("hindleg right", "foreleg left", "hindleg left", "body", "foreleg right", "neck", "head", "mane", "tail")
corners = [P_(s * (w1 / 2 - .55), 6.6, t * (l1 / 2 - .55), math.atan2(s, t)) for s in (-1, 1) for t in (-1, 1)]
relief_horse(D, "corner horses", corners, HS1, sides=8, smooth=1, parts=LEGS_FIRST, about="a HORSEMAN at each corner of the first ledge, facing out on the diagonal")
from nabataean import place
marble_figure(D, "corner riders", [place(c, [0, 1.5 * HS1, -.08 * HS1, 0]) for c in corners], 1.8 * HS1, pose="rider", seed=4)
# the second ledge (y 12.6, 1.3 m deep): the HUNT at 1.25 x life -- a rider spearing a lion or a boar, a hunter on foot
HS2 = 1.15
w2, l2 = TIERS[1][:2]
horses, riders, hunters, prey_l, prey_b = [], [], [], [], []
for k, ((x, y, z, yo), (dx, dz)) in enumerate(ledge_line(w2 + .5, l2 + .5, w3, l3, 12.6, 4, 3)):
    a = math.atan2(dx, dz); sg = 1 if k % 2 else -1
    hx, hz = x - sg * dx * 1.6, z - sg * dz * 1.6
    ha = a if sg > 0 else a + math.pi            # (the horse faces the quarry)
    horses.append(P_(hx, y, hz, ha))
    riders.append(place(horses[-1], [0, 1.5 * HS2, -.08 * HS2, 0]))
    qa = ha + math.pi
    (prey_l if k % 3 else prey_b).append(P_(x + sg * dx * 1.2, y, z + sg * dz * 1.2, qa))
    hunters.append(P_(x + sg * dx * 2.9, y, z + sg * dz * 2.9, qa))
relief_horse(D, "hunt horses", horses, HS2, sides=8, smooth=1, parts=LEGS_FIRST, about="the HUNT on the second ledge, larger than life: riders spearing lions and boars, hunters on foot")
marble_figure(D, "hunt riders", riders, 1.8 * HS2, pose="rider", seed=7)
lion_standing(D, "hunted lions", prey_l, 2.0)
boar(D, "hunted boars", prey_b, 1.9)
marble_figure(D, "hunters", hunters, 2.2, pose="hunter", seed=9)

# ---------------------------------------------------------------- THE TOMB: the stair from the west, the passage, the chamber
CX0, CX1, CZ0, CZ1 = -3.5, 3.5, -2.5, 2.5        # the chamber inside its walls
CHH, WS = 3.6, .8                                # its height, its walls' thickness
fl, Lf = top_flight(TR[0] + .2, 0.0, "-x", YF, 0.0, DW, railing=False,
                    about="the WESTERN STAIRCASE down to the tomb (Newton's: the Xerxes jar was found at its foot), cut in the rock in an open trench")
A("tomb stair", fl)
XF = TR[0] + .2 + Lf                             # the stair's foot
A("trench walls", box(XF - TR[0] + .6, .5, -YF, [P_((TR[0] + XF) / 2 - .3, YF, s * (DW / 2 + .25)) for s in (-1, 1)]),
  about="the trench's sides, faced with green volcanic stone")
A("trench end", box(.5, DW + 1.0, -YF, [P_(TR[0] - .05, YF, 0)]))
A("trench floor", bx(TR[0], -DW / 2, CX0, DW / 2, YF - .3, YF, walked=True), about="the PASSAGE (dromos) east under the podium to the chamber")
PHt = 2.7
A("passage walls", box(CX0 - WS - XF, .6, PHt, [P_((XF + CX0 - WS) / 2, YF, s * (DW / 2 + .3)) for s in (-1, 1)]))
A("passage roof", box(CX0 - WS - XF + .6, DW + 1.2, .6, [P_((XF + CX0 - WS) / 2 - .3, YF + PHt, 0)]), about="its roof of great slabs")
A("passage portal", box(.6, DW + 1.2, -YF - PHt, [P_(XF + .3, YF + PHt, 0)]))
A("chamber floor", bx(CX0, CZ0, CX1, CZ1, YF - .3, YF, walked=True),
  about="THE BURIAL CHAMBER in the middle of the foundation cutting, under the podium: walls and roof of great blocks of green volcanic stone")
A("chamber walls", box(CX1 - CX0 + 2 * WS, WS, CHH, [P_(0, YF, s * ((CZ1 - CZ0) / 2 + WS / 2)) for s in (-1, 1)]))
A("chamber wall east", box(WS, CZ1 - CZ0, CHH, [P_(CX1 + WS / 2, YF, 0)]))
DH = 2.3                                         # the chamber's door (from the passage)
A("chamber wall west", box(WS, (CZ1 - CZ0 - DW) / 2, CHH, [P_(CX0 - WS / 2, YF, s * ((CZ1 - CZ0) / 2 + DW / 2) / 2) for s in (-1, 1)]))
A("chamber door head", box(WS, DW, CHH - DH, [P_(CX0 - WS / 2, YF + DH, 0)]))
A("chamber roof", box(CX1 - CX0 + 2 * WS, CZ1 - CZ0 + 2 * WS, .8, [P_(0, YF + CHH, 0)]))
A("sarcophagus plinth", box(3.0, 1.7, .25, [P_(1.2, YF, 0)]))
A("sarcophagus", box(2.6, 1.3, 1.0, [P_(1.2, YF + .25, 0)]), about="the SARCOPHAGUS (the knights found 'a great coffin' in 1522, robbed the next day)")
A("sarcophagus lid", {"type": "roof", "form": "gable", "width": 1.4, "length": 2.7, "pitch": 18, "at": [P_(1.2, YF + 1.25, 0, Q)]})

TOMB = ["trench floor", "chamber floor", "tomb stair", "trench walls", "trench end", "passage walls", "passage roof", "passage portal", "chamber walls",
        "chamber wall east", "chamber wall west", "chamber door head", "chamber roof", "sarcophagus plinth", "sarcophagus", "sarcophagus lid"]
D.first(TOMB + [n for n in D.build if n.startswith("terrace") and "wall" not in n])
ABOUT = ("THE MAUSOLEUM AT HALICARNASSUS (Satyros and Pytheos, sculpture by Skopas, Bryaxis, Timotheos, Leochares; c. 350 BC), one "
         "of the Seven Wonders, as Kristian Jeppesen reconstructs it from the Danish excavations, the sculpture placed after Waywell "
         "(the British Museum's model), with Pliny's figures: in its walled TERRACE (242 x 105 m) entered by the PROPYLON in the east "
         "wall, on a stepped base over the 38.5 x 32.5 m foundation cutting, the PODIUM in three tiers of white marble -- the "
         "centauromachy frieze round the first, battle groups life size on its ledge with a horseman at each corner, the hunt on the "
         "second ledge, the AMAZONOMACHY round the podium's crown; the PTERON of 36 IONIC columns (11 x 9) round the closed cella, "
         "portrait statues between the columns, the chariot frieze on the cella wall, coffered ceilings; the PYRAMID of 24 steps with "
         "lions standing round its foot; on top the marble QUADRIGA with Mausolus and Artemisia, %.1f m over the terrace. Under the "
         "podium the BURIAL CHAMBER, reached by the western stair and the passage. Site orientation from OpenStreetMap, (c) "
         "OpenStreetMap contributors, ODbL. The colonnade walk has no known way up (reached only by flying). (code/tools/archgen/mausoleum.py)" % (YQ + 4.6))
D.write(f"assets/architecture/{NAME}.json", name="Mausoleum at Halicarnassus", about=ABOUT, params={"detail": 4}, era="350 BC - 1400", region="Caria (Bodrum, Turkey)",
        site={"dig": [[r4(TR[0]), r4(TR[1]), r4(TR[2]), r4(TR[3])]], "_dig": "the trench of the western stair down to the tomb passage, 4.5 m"})

# ---------------------------------------------------------------- THE FINISH
fr = lambda names, pat, W, H, about=None: {"parts": names, "pattern": "greek/" + pat, "map": "face", "align": "part", "params": {"W": W, "H": H},
                                           **({"_about": about} if about else {})}
figs = [n for n in D.parts if n.startswith(("battle ", "corner riders", "hunt riders", "hunters", "lions", "hunted ", "corner horses", "hunt horses", "quadriga "))]
rules = [
    {"parts": [n for n in D.parts if n.startswith("terrace") and "wall" not in n] + ["propylon floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": "limestone",
     "_about": "the terrace's limestone paving"},
    fr(FR_A, "mausoleum-amazonomachy", 8.6, 1.0, "the Amazonomachy, white on blue"),
    fr(FR_C, "mausoleum-centauromachy", 7.7, .85, "the centauromachy"),
    fr(FR_R, "mausoleum-chariot-race", 7.2, .9, "the chariot race"),
    {"parts": [n for n in D.parts if " frieze fillets" in n],
     "color": "#a8332a", "accent": "#8c2a22", "pat": "plaster", "_about": "the mouldings over and under the friezes painted red"},
    {"parts": ["dentil ground", "dentil ground ends"], "color": "#2a4a80", "accent": "#223d6a", "pat": "plaster", "_about": "the ground behind the white dentils painted blue"},
    {"parts": [n for n in D.parts if n.startswith("pteron ceiling")], "surface": "ceiling", "color": "#2c4f8c", "accent": "#d7b04a", "pat": "plaster",
     "_about": "the coffers painted blue"},
    {"parts": ["tomb stair", "trench walls", "trench end", "passage walls", "passage roof", "passage portal", "chamber walls", "chamber wall east",
               "chamber wall west", "chamber door head", "chamber roof"], "pattern": "stone/ashlar", "palette": "mausoleum-andesite", "moss": False,
     "_about": "the tomb of the green volcanic stone (andesite) the podium's core is built of"},
    {"parts": ["trench floor", "chamber floor"], "surface": "floor", "pattern": "floors/flagstones", "palette": "mausoleum-andesite", "_about": "the passage's and the chamber's floor"},
    {"parts": ["sarcophagus plinth", "sarcophagus", "sarcophagus lid"], "pattern": "stone/marble", "palette": "mausoleum-marble", "moss": False, "_about": "the alabaster-white sarcophagus"},
    {"parts": ["terrace wall", "terrace wall west", "terrace wall east", "wall coping", "wall coping 2", "wall coping 3"], "pattern": "stone/ashlar", "palette": "mausoleum-andesite", "moss": False, "align": "part",
     "_about": "the terrace wall of the local green volcanic stone"},
    {"parts": figs, "pattern": "stone/marble", "palette": "mausoleum-marble", "moss": False, "_about": "the statue groups, the lions and the quadriga of white marble"},
    {"parts": [f"podium tier {k}" for k in (1, 2, 3)] + ["base steps"], "pattern": "stone/ashlar fine", "palette": "mausoleum-marble", "moss": False, "align": "part",
     "_about": "the podium's marble ashlar, the blocks drafted at their edges"},
    {"pattern": "stone/marble", "palette": "mausoleum-marble", "moss": False, "align": "part", "_about": "the white marble of the monument (Proconnesian, Pentelic), new and clean (`align: part`: no rain streaks)"}]
# the tomb's and the terrace wall's GREEN volcanic stone (andesite): a palette of its own, added once under the index lock
def ensure_palette(name, colours):
    import fcntl, json as _j
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..", "..")
    with open("/home/martin/store/apps/multiverse/temp/index.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            pp = os.path.join(root, "assets", "patterns", "palettes.json")
            txt = open(pp).read()
            if name in _j.loads(txt)["palettes"]: return
            end = txt.rstrip().rfind("}", 0, len(txt.rstrip()) - 1)
            txt = txt[:end].rstrip() + f',\n  "{name}": [{", ".join(_j.dumps(c) for c in colours)}]' + "\n " + txt[end:]
            _j.loads(txt)
            open(pp, "w").write(txt)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
ensure_palette("mausoleum-andesite", ["#636d5a", "#525c4a", "#76816b", "#3a4334"])
write_json(f"assets/finishes/{NAME}.json", {"name": "Mausoleum at Halicarnassus", "building": f"architecture/{NAME}",
           "_about": "The Mausoleum at Halicarnassus (code/tools/archgen/mausoleum.py): white marble, the friezes white on a blue ground, mouldings red, dentils and coffers blue; the terrace wall and the tomb in green volcanic stone.",
           "stone": {"color": "#ebe7de", "accent": "#d9d4c8", "pat": "ashlar"}, "rules": rules})
print(NAME, "top %.1f" % (YQ + 4.6), "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
