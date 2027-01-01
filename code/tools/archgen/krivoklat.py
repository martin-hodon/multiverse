# KRIVOKLAT CASTLE (Kriwoklat, Pürglitz; central Bohemia) AS IT STOOD IN ITS LATE-GOTHIC FORM -- Vladislav II Jagiellon's
# rebuilding (c. 1490-1500) over the Premyslid royal castle (c. 1230-1287), before the fires of 1597, 1643 and 1826 took
# its roofs, its tower crowns and its timber upper storeys (the 1826 fire burnt every shingle roof; what was put back is
# lower and plainer, and the great tower's crown and spire were never rebuilt as they had been).
#
# THE FRAME: OpenStreetMap's, unturned -- x EAST, z SOUTH (north is -z), metres from 50.0378 N, 13.8716 E shifted OX west
# so the origin falls in the castle; y up from the foot of the rock spur. The castle is a WEDGE on the spur over the
# Rakovnik brook: the broad LOWER CASTLE (dolni hrad) at the west, its ranges built all round its court (the long north
# range down the cliff edge, the burgrave's west range, the south range), the square HUDERKA on its north-west corner and
# the ROUND BASTION on its south-west one; the GATE TOWER (Prochodita vez) in the middle of the south front; the
# triangular UPPER CASTLE (horni hrad) at the narrow east end -- the WEST PALACE with the Royal Hall (28 x 8 x 8.5 m) on
# its upper floor and Vladislav's ORIEL over the gate passage, the SOUTH WING with the CHAPEL (polygonal east end, tall
# traceried windows, ridge turret), the NORTH (queen's) WING -- and, on the highest rock at the east tip, the GREAT
# ROUND TOWER (12 m across).
#
# THE GOTHIC CROWNS (the point of this asset): "the palaces and the tower were finished with a half-timbered or log
# defensive half-storey with a row of oriel turrets" (cs.wikipedia, Krivoklat (hrad), after the building survey); the
# 1643 drawings "before and after the fire" (reproduced at deutsche-burgen.org) and the late-gothic wooden model there show
# it: the great tower carried a corbelled timber gallery, a tall pointed spire and four little spired turrets round its
# foot; the wings steep red hipped roofs over the timber storey with small cone turrets corbelled out at the corners and
# along the fronts; the square towers tall spires.
#
# SOURCED: the plan (OSM: the ring wall way 125163751, the buildings 409019989-409020010, Huderka 409019998, the chapel
# 409020010); the great tower's 12 m diameter and its 42 m (today's height with today's roof), the Royal Hall's
# 28 x 8 x 8.5 m, the chapel in the south wing with its polygonal end, the Huderka at the north corner of the lower castle,
# the main gate on the south of the lower castle (cs.wikipedia); the roof forms, spires, gallery and oriel turrets (the
# 1643 drawings and the late-gothic model, deutsche-burgen.org/modelle/krivoklat). ESTIMATED: every other height --
# the lower court Y0 22 m over the spur's foot, the upper court YU 3 m higher (the real castle stands ~35-40 m over the brook), the great tower's shaft 27 m
# to its gallery and its spire 19 m (to ~51 m over the court with the finial: the 1643 drawing's spire is about one
# and a half times the tower's width), the wings' storeys (4.5-8.5 m), the timber half-storey 2.6 m, the roofs at 58-62
# degrees, Huderka's 16 m shaft and spire, the gate tower's 17 m.
# NOT BUILT: the interiors (the rooms are plain), the outer bailey's buildings (its walled ramp and outer gate tower are), the
# Premyslid manor (Mansky dum), the 18th/19th-century buildings in the outer zwinger.
#
# Writes assets/architecture/krivoklat.json and assets/finishes/krivoklat.json, and (under the lock every generator
# takes, /home/martin/store/apps/multiverse/temp/index.lock) adds both to assets/index.json (Architecture, Finishes) if they are not there.
#     python3 code/tools/archgen/krivoklat.py
import os, json, math, sys, fcntl
from kit import parts_build, write_json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from late_gothic import Frame, curtain_window, rect_faces, r4
from historicism import parapets, flight, POINTED
from geom import area2
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
parts, build, add = parts_build()
comp = lambda use, params, at, **kw: {"type": "component", "use": f"components/{use}", "params": params, "at": at, **kw}

OX = 50.0                                   # (OSM's x shifted: the origin in the castle's middle)
def P(x, z): return (r4(x - OX), r4(z))
def PL(pts): return [P(x, z) for x, z in pts]
def outside_right(pts): return list(reversed(pts)) if area2(pts) > 0 else list(pts)

Y0 = 22.0                                   # the courts (both castles on one level: the rock's top)
WALL = 8.0                                  # the ring's walls from the rock up to the court
YS = Y0 - 3.0                               # the lower approach along the south front
YU = Y0 + 3.0                               # the upper castle's court and the great tower's rock, over the lower court
TS = 2.6                                    # the timber half-storey under every roof
PITCH = 58

# ---------------------------------------------------------------- the ring and the rock
# THE RING WALL (OSM 125163751), the outline of both castles on the spur; the round bastion's arc left to its own tower
RING = PL([(-15.9, 51.2), (9.2, 52.6), (27.9, 50.8), (52.0, 47.1), (56.1, 51.6), (60.0, 48.6), (61.9, 47.0), (80.0, 43.4), (91.9, 38.9),
           (97.1, 37.7), (118.3, 32.5), (123.6, 31.2), (123.5, 21.5), (122.3, 15.4), (124.3, 15.0), (123.9, 12.4), (122.0, 12.8), (121.3, 9.3),
           (119.3, 5.5), (117.9, 3.8), (118.8, -0.4), (116.9, -2.4), (114.7, -2.4), (112.5, -1.0), (111.6, 0.5), (93.5, -0.2), (87.6, -0.7),
           (76.0, -8.8), (65.9, -15.4), (53.4, -23.3), (31.3, -35.8), (-4.9, -56.3), (-13.8, -53.0), (-23.2, -55.1), (-24.6, -45.4),
           (-21.6, -33.3), (-15.9, 4.0), (-15.9, 28.3), (-17.9, 46.3)])
# THE APPROACH: the strip between the south front and the outer wall (OSM 409019987), up from the east to the gate --
# the upper end before the gate tower level with the court, the lower end a flight down
X_STEP = 75.0                               # (where the approach steps down)
def ring_z(x, a, b):
    (x0, z0), (x1, z1) = a, b
    return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
ZS = ring_z(X_STEP, (61.9, 47.0), (80.0, 43.4))
ZO = ring_z(X_STEP, (59.8, 56.4), (100.6, 53.3))
APP_HI = PL([(46.5, 47.95), (52.0, 47.1), (56.1, 51.6), (60.0, 48.6), (61.9, 47.0), (X_STEP, ZS), (X_STEP, ZO), (59.8, 56.4), (46.5, 57.4)])
APP_LO = PL([(X_STEP, ZS), (80.0, 43.4), (91.9, 38.9), (97.1, 37.7), (118.3, 32.5), (123.6, 31.2), (132.0, 39.0), (100.6, 53.3), (X_STEP, ZO)])
# THE ROCK: the spur under all of it, battered out wide down to its foot (a rounder outline than the walls on it)
ROCK = PL([(-35, 63), (-38, 46), (-30, -34), (-29, -60), (-13, -59), (-5, -61), (33, -40), (55, -27), (68, -19), (78, -12.5), (89, -4.5), (112, -4.5),
           (117, -6.5), (123, -1), (129, 12), (128, 33), (136, 40), (102, 57.5), (60, 60.5), (46, 61.5), (28, 55), (9, 56.5), (-15, 56)])
# the spur in three steps, each battered: the lower steps reach out further to the south and west (toward the village and
# the brook's bend), the north and east sides falling nearly sheer; the top step grey rock under the walls
RC = (sum(x for x, z in ROCK) / len(ROCK), sum(z for x, z in ROCK) / len(ROCK))
RTOP = Y0 - WALL + 0.5
for k, (sc, (sx, sz), y0, y1, out) in enumerate(((1.42, (-9.0, 13.0), 0.0, 6.0, 9.0), (1.2, (-4.0, 6.0), 6.0, 11.0, 5.0), (1.0, (0.0, 0.0), 11.0, RTOP, 2.5))):
    pl = [(r4(RC[0] + (x - RC[0]) * sc + sx), r4(RC[1] + (z - RC[1]) * sc + sz)) for x, z in ROCK]
    add(["rock foot", "rock slope", "rock"][k], {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(pl)]}, "height": r4(y1 - y0), "flatRoof": True,
                                                  "batter": {"out": out, "power": 1.2}, "at": [[0, r4(y0), 0, 0]],
                                                  "_about": ["the spur's foot over the Rakovnik brook, reaching out to the south and west", "the spur's middle step",
                                                             "the rock the walls stand on, falling nearly sheer on the north and east"][k]})
# THE RIDGE running on east-south-east from the castle (the way in), the walled RAMP down it to the OUTER GATE TOWER
RIDGE_PTS = PL([(112, 18), (128, 22), (150, 32), (188, 48), (192, 64), (176, 72), (140, 62), (112, 50)])
add("ridge", {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(RIDGE_PTS)]}, "height": 8.5, "flatRoof": True, "batter": {"out": 12.0, "power": 1.2},
              "at": [[0, 0, 0, 0]], "_about": "the ridge the castle's spur runs out of to the east-south-east: the way in comes up along it"})
RA, RB = P(127.5, 35.0), P(171.0, 56.5)                 # (the ramp's middle line, from the approach's end down to the outer gate)
RL = math.dist(RA, RB); RD = ((RB[0] - RA[0]) / RL, (RB[1] - RA[1]) / RL); RN = (-RD[1], RD[0]); RW = 5.6
Y_GATE = YS - 6.0; RBASE = 8.0
GRAD = (Y_GATE - YS) / RL
rsx, rsz = GRAD * RD[0], GRAD * RD[1]
rpt = lambda t, o: (r4(RA[0] + RD[0] * t + RN[0] * o), r4(RA[1] + RD[1] * t + RN[1] * o))
RAMP = [rpt(-1.5, -RW / 2), rpt(RL, -RW / 2), rpt(RL, RW / 2), rpt(-1.5, RW / 2)]
add("ramp", {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(RAMP)]}, "height": r4(YS - RBASE - (rsx * RA[0] + rsz * RA[1])), "slope": [r4(rsx), r4(rsz)],
             "walked": True, "at": [[0, RBASE, 0, 0]], "_about": "the walled ramp falling along the ridge from the approach to the outer gate"})
GYAW = math.atan2(RD[0], RD[1]); GC = rpt(RL + 3.4, 0)
add("outer gate platform", {"type": "prism", "plan": {"rect": [7.4, 7.4]}, "height": r4(Y_GATE - RBASE), "flatRoof": True, "walked": True,
                            "at": [[GC[0], RBASE, GC[1], r4(GYAW)]], "_about": "the outer gate tower's footing on the ridge"})
# THE WAY UP from the valley (the user, 2026-12-20: there was no way in from outside): the road on its causeway falling on
# from the outer gate along the ridge's line down to the ground, ~1 in 8 -- the old road up from the village below
ROAD_L = 104.0; T_ROAD = RL + 3.4 + 7.4 / 2                       # (from the outer gate platform's far edge)
RDW = 4.6; RG = -Y_GATE / ROAD_L
dsx, dsz = RG * RD[0], RG * RD[1]
ROAD0 = rpt(T_ROAD, 0)
ROAD = [rpt(T_ROAD, -RDW / 2), rpt(T_ROAD + ROAD_L, -RDW / 2), rpt(T_ROAD + ROAD_L, RDW / 2), rpt(T_ROAD, RDW / 2)]
add("road", {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(ROAD)]}, "height": r4(Y_GATE + 0.6 - (dsx * ROAD0[0] + dsz * ROAD0[1])),
             "slope": [r4(dsx), r4(dsz)], "walked": True, "at": [[0, -0.6, 0, 0]],
             "_about": "the road up to the outer gate on its walled causeway, from the valley floor along the ridge"})
add("ring walls", {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(RING)]}, "height": WALL, "flatRoof": True, "walked": True,
                   "at": [[0, r4(Y0 - WALL), 0, 0]], "_about": "the ring wall round both castles, carried up from the rock to the courts (OSM 125163751); its top is the courts' floor"})
add("approach upper", {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(APP_HI)]}, "height": WALL, "flatRoof": True, "walked": True,
                       "at": [[0, r4(Y0 - WALL), 0, 0]], "_about": "the approach's upper end before the gate tower, level with the court"})
add("approach lower", {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(APP_LO)]}, "height": r4(YS - (Y0 - WALL)), "flatRoof": True, "walked": True,
                       "at": [[0, r4(Y0 - WALL), 0, 0]], "_about": "the approach along the upper castle's south front, coming up from the east"})
NST = round((Y0 - YS) / 0.17)
FW = 3.4; FZ = r4((ZS + ZO) / 2 - 0.5)
add("approach stair", flight((X_STEP - OX + NST * 0.3, FZ), (-1, 0), FW, YS, Y0, _about="the flight from the lower approach up to the gate's forecourt"))
# THE UPPER COURT: the upper castle's rock YU - Y0 over the lower court, reached by a flight out of the west palace's gate
# passage; its south edge the chapel's south front and the mantle wall, the south-east terrace below it at the lower level
CA = math.atan2(97.0 - 71.5, 22.6 - 29.6)          # (the chapel's axis toward the apse: +z of its frame)
CW, CL, CC = 9.2, 31.0, 3.2
CM = P((71.5 + 97.0) / 2 - 1.8, (29.6 + 22.6) / 2 + 0.5)
CEX, CEZ = (math.cos(CA), -math.sin(CA)), (math.sin(CA), math.cos(CA))   # (its frame's +x (north) and +z (east))
def cpt(u, o): return (r4(CM[0] + CEZ[0] * u - CEX[0] * o), r4(CM[1] + CEZ[1] * u - CEX[1] * o))   # (u along it, o out of its south side)
CS = CW / 2 + 1.7
XW = 71.4 - OX                                      # (the west palace's east face)
u_w = (XW - CM[0] + CEX[0] * CS) / CEZ[0]
CSE, CSW = cpt(CL / 2 + 0.5, CS), cpt(u_w, CS)
NSTU = round((YU - Y0) / 0.17); XN = r4(XW + 0.1 + NSTU * 0.3)
UPPER = PL([(71.4, 2.0), (76.5, -3.5), (87.6, -0.7), (93.5, -0.2), (111.6, 0.5), (112.5, -1.0), (114.7, -2.4), (116.9, -2.4), (118.8, -0.4), (117.9, 3.8),
            (119.3, 5.5), (121.3, 9.3), (122.0, 12.8), (123.9, 12.4), (124.3, 15.0), (122.3, 15.4), (119.7, 14.2), (117.7, 15.3)]) + [CSE, CSW] + \
        [(XW, 17.3), (XN, 17.3), (XN, 13.7), (XW, 13.7)]
add("upper court", {"type": "prism", "plan": {"points": [[x, z] for x, z in outside_right(UPPER)]}, "height": r4(YU - Y0), "flatRoof": True, "walked": True,
                    "at": [[0, Y0, 0, 0]], "_about": "the upper castle's rock, higher than the lower court: its court, the chapel and the great tower stand on it"})
add("court stair", flight((r4(XW + 0.1), 15.5), (1, 0), 3.2, Y0, YU, _about="the flight up from the west palace's gate passage into the upper court"))

# ---------------------------------------------------------------- a wing: walls, the timber half-storey, the roof, the oriel turrets
TURRETS = []; TIMBER = []; WINGS = []; ROOFS = []
def win_small(every=3.6, h=4.5, w=1.1, **kw):
    return curtain_window(w, 1.2, r4(h - 1.5), every=every, end=1.5, rise=0.3, surround=False, **kw)
def win_great(every=4.0, h=5.0, w=1.9, **kw):
    return curtain_window(w, 1.0, r4(h - 1.6), every=every, end=1.8, rise=0.45, surround=True,
                          tracery={"style": "bars", "cols": 2, "rows": 2, "bar": 0.1}, **kw)
def hall_lancets(every=4.4, h=8.5, **kw):
    return {"width": 1.8, "sill": 2.4, "springing": r4(h - 2.0), "head": {"profile": "pointed", "spread": 1.0}, "tracery": 2, "every": every, "end": 2.0, **kw}

def wing(name, c, w, l, yaw, storeys, about, blind=(), doors=None, great=None, pitch=PITCH, turret_faces=None, corners=(0, 1, 2, 3), turret_every=11.0,
         y0=Y0, ridge_along_l=True, timber=True, clears=None):
    """a WING on a rect [w, l] centred at c (x, z), yawed (its +z along l): masonry `storeys` [(h, kind)] where kind is
    small | great | hall, the timber half-storey TS over them (corbelled 0.25 out), the hipped roof; `blind` the faces
    (rect_faces' numbers: 0 +z, 1 +x, 2 -z, 3 -x) against a neighbour, `doors` {face: [opening]} on the ground storey;
    the ORIEL TURRETS (arkyrove vizky): at the timber storey's `corners` (k: the corner between face k and face k+1) and
    along the `turret_faces` every `turret_every` metres"""
    H = sum(h for h, _ in storeys)
    def tiers(face):
        out = []
        for j, (h, kind) in enumerate(storeys):
            extra = {"with": doors[face]} if (doors and face in doors and j == 0) else {}
            if clears and face in clears and j > 0: extra["clear"] = clears[face]
            o = (win_small(h=h, **extra) if kind == "small" else win_great(h=h, **extra) if kind == "great" else hall_lancets(h=h, **extra))
            out.append({"h": r4(h), "openings": o} if j < len(storeys) - 1 else {"openings": o})
        return out
    blank = [{"h": r4(h), "openings": []} for h, _ in storeys[:-1]] + [{"openings": []}]
    faces = {}
    for k in range(4):
        if k in blind:
            faces[str(k)] = ([{"h": r4(storeys[0][0]), "openings": doors[k]}] + blank[1:]) if (doors and k in doors) else blank
        else: faces[str(k)] = tiers(k)
    add(name, {"type": "enclosure", "plan": {"rect": [r4(w), r4(l)]}, "thickness": 1.3, "height": r4(H), "glass": True, "tiers": tiers(0), "faces": faces,
               "courses": {"plinth": 0.6, "strings": [storeys[0][0]], "cornice": 0.4, "skip": [str(k) for k in blind]},
               "at": [[r4(c[0]), r4(y0), r4(c[1]), r4(yaw)]], "_about": about})
    WINGS.append(name)
    top = y0 + H
    if timber:
        tw, tl = w + 0.5, l + 0.5
        tf = {str(k): ([{"openings": []}] if k in blind else [{"openings": {"width": 0.8, "sill": 0.9, "springing": 1.9, "head": {"profile": "flat"}, "every": 2.6, "end": 1.2}}]) for k in range(4)}
        add(name + " timber", {"type": "enclosure", "plan": {"rect": [r4(tw), r4(tl)]}, "thickness": 0.35, "height": TS, "glass": True, "faces": tf,
                               "openings": {"width": 0.8, "sill": 0.9, "springing": 1.9, "head": {"profile": "flat"}, "every": 2.6, "end": 1.2},
                               "at": [[r4(c[0]), r4(top), r4(c[1]), r4(yaw)]],
                               "_about": "the defensive half-storey of timber framing on the walls' head, corbelled a little out, a row of small windows"})
        TIMBER.append(name + " timber")
        top += TS
    else: tw, tl = w, l
    add(name + " roof", {"type": "roof", "form": "hip", "width": r4(tw if ridge_along_l else tl), "length": r4(tl if ridge_along_l else tw), "pitch": pitch, "overhang": 0.35,
                         "at": [[r4(c[0]), r4(top), r4(c[1]), r4(yaw if ridge_along_l else yaw + math.pi / 2)]]})
    ROOFS.append(name + " roof")
    # the iron spikes on the ridge's ends (the drawings' finials)
    W2, L2 = (tw, tl) if ridge_along_l else (tl, tw)
    rise = min(W2, L2) / 2 * math.tan(math.radians(pitch)); half = max(0.0, (L2 - W2) / 2)
    ry = yaw if ridge_along_l else yaw + math.pi / 2
    ends = [(c[0] + math.sin(ry) * u, c[1] + math.cos(ry) * u) for u in ((-half, half) if half > 0.5 else (0.0,))]
    add(name + " ridge finials", {"type": "pinnacle", "w": 0.32, "h": 0.5, "s": 2.4, "sides": 4, "at": [[r4(x), r4(top + rise - 0.25), r4(z), 0] for x, z in ends]})
    TURRETS.append(name + " ridge finials")
    F = rect_faces(c, tw, tl, yaw)
    spots = []
    for k in corners:                                   # (the corner at the end of face k: its q)
        f, g = F[k], F[(k + 1) % 4]
        out = (f.n[0] + g.n[0], f.n[1] + g.n[1]); L = math.hypot(*out)
        spots.append((f.q[0] + out[0] / L * 0.1, f.q[1] + out[1] / L * 0.1))
    for k in (turret_faces or []):
        f = F[k]
        for a in f.spread(turret_every, end=turret_every * 0.75):
            spots.append(f.at(a, 0.55))
    if timber and spots:
        tR = 1.05; yb = top - TS - 1.2
        add(name + " turret corbels upper", {"type": "prism", "plan": {"sides": 8, "radius": 0.95}, "height": 0.4, "flatRoof": True,
                                             "at": [[r4(x), r4(yb - 0.4), r4(z), 0] for x, z in spots], "_about": "the corbels under the oriel turrets (the upper course, set into the wall)"})
        add(name + " turret corbels", {"type": "prism", "plan": {"sides": 8, "radius": 0.55}, "height": 0.5, "flatRoof": True,
                                       "at": [[r4(x), r4(yb - 0.9), r4(z), 0] for x, z in spots], "_about": "the corbels' lower course, hung from the upper"})
        add(name + " turrets", comp("cone-turret", {"R": tR, "H": r4(TS + 1.2 + 0.6), "sides": 8, "storeys": 1, "door": "no", "corOut": 0.12, "corH": 0.45,
                                                     "capR": r4(tR + 0.3), "capRise": r4(pitch / 58 * 4.6), "capSides": 8, "finial": 0.9, "t": 0.25},
                                    [[r4(x), r4(yb), r4(z), 0] for x, z in spots],
                                    _about="the oriel turrets (arkyrove vizky) of the defensive half-storey, corbelled out at the corners and along the fronts, under slender spires"))
        TURRETS.extend([name + " turrets", name + " turret corbels", name + " turret corbels upper"])
    return F

def on_line(p, q, depth, inward):
    """a wing whose outer long face lies on p -> q (OSM points), `depth` deep toward `inward` (+1: the left of p->q in x,z
    -- for the ring's clockwise run that is inside): (c, w, l, yaw)"""
    p, q = P(*p), P(*q)
    dx, dz = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dz); ex, ez = dx / L, dz / L
    nx, nz = -ez * inward, ex * inward
    c = ((p[0] + q[0]) / 2 + nx * depth / 2, (p[1] + q[1]) / 2 + nz * depth / 2)
    return c, depth, L, math.atan2(ex, ez)

LOW2 = [(4.6, "small"), (4.4, "great")]             # the lower castle's ranges: a ground floor and the main floor

# ---------------------------------------------------------------- THE LOWER CASTLE
# the NORTH RANGE down the cliff edge (OSM 409020009, 409020000, 409019995): two blocks on the ring's line
c, w, l, yaw = on_line((-6.0, -55.6), (31.3, -35.8), 10.5, 1)
wing("north range west", c, w, l, yaw, LOW2, "the lower castle's north range on the cliff edge, its west half (the kitchens and the brewery)",
     turret_faces=[1], corners=(1, 2), turret_every=12.0)
c, w, l, yaw = on_line((31.3, -35.8), (66.0, -15.3), 11.0, 1)
wing("north range east", c, w, l, yaw, LOW2, "the north range's east half, up to the upper castle",
     turret_faces=[1], corners=(0,), turret_every=12.0)
# the WEST RANGE, the burgrave's house (OSM 409020002, 409019990): two blocks down the west wall
F_W1 = wing("west range north", P(-10.6, -16.9), 10.8, 25.6, math.atan2(6.2, 24.8), LOW2 + [(3.6, "small")],
            "the west range's north block, the burgrave's house", turret_faces=[3], corners=(2, 3), turret_every=10.0)
wing("west range south", P(-7.4, 16.5), 12.0, 44.0, 0.02, LOW2 + [(3.6, "small")], "the west range's south block on the west wall, over the lower court",
     turret_faces=[3], corners=(3,), turret_every=10.0)
# the SOUTH RANGE (OSM 409019992) on the south wall, in two blocks; between it and the upper castle the gate tower
wing("south range west", P(15.0, 37.0), 24.0, 22.0, 0.0, LOW2, "the south range's west block on the south wall, the lower court before it",
     turret_faces=[0], corners=(0, 3), turret_every=11.0, ridge_along_l=False)
wing("south range east", P(36.5, 40.5), 21.0, 18.0, -0.1, LOW2, "the south range's east block, against the gate tower",
     turret_faces=[0], corners=(0,), turret_every=11.0, ridge_along_l=False)
add("south range east foot", {"type": "box", "width": 21.0, "length": 18.0, "height": r4(Y0 - 11), "at": [[*(lambda c: (r4(c[0]), 11, r4(c[1])))(P(36.5, 40.5)), -0.1]], "_about": "its foot on the rock, out past the ring wall"})

# THE GATE TOWER (Prochodita vez, Wenceslas IV's) in the middle of the south front, over the gate passage: the south arch
# on the approach's forecourt, the north arch into the court through the gatehouse behind it; a timber storey with four
# corner turrets and a tall tented roof
GT = P(52.4, 47.2); GTW = 9.4
GATE = lambda u=0: [{"at": u, "width": 3.2, "sill": 0, "springing": 2.8, "head": POINTED, "glass": False}]
add("gate tower", {"type": "enclosure", "plan": {"rect": [GTW, GTW]}, "thickness": 1.6, "height": 17.0, "glass": True,
                   "tiers": [{"h": 5.5, "openings": []}, {"h": 3.5, "openings": win_small(every=4.0, h=3.5)}, {"h": 4.0, "openings": win_small(every=4.0, h=4.0)},
                             {"openings": win_small(every=4.0, h=4.0)}],
                   "faces": {"0": [{"h": 5.5, "openings": GATE()}, {"h": 3.5, "openings": win_small(every=4.0, h=3.5)}, {"h": 4.0, "openings": []}, {"openings": win_small(every=4.0, h=4.0)}],
                             "2": [{"h": 5.5, "openings": GATE()}, {"h": 3.5, "openings": []}, {"h": 4.0, "openings": []}, {"openings": win_small(every=4.0, h=4.0)}]},
                   "courses": {"plinth": 0.6, "strings": [5.5, 13.0], "cornice": 0.4}, "at": [[GT[0], Y0, GT[1], 0]],
                   "_about": "the gate tower over the main gate (Prochodita vez): the passage through its ground storey, the clock storey over it"})
WINGS.append("gate tower")
add("gate tower timber", {"type": "enclosure", "plan": {"rect": [GTW + 0.5, GTW + 0.5]}, "thickness": 0.35, "height": 3.0, "glass": True,
                          "openings": {"width": 0.8, "sill": 1.0, "springing": 2.1, "head": {"profile": "flat"}, "every": 2.4, "end": 1.4},
                          "at": [[GT[0], Y0 + 17.0, GT[1], 0]], "_about": "the gate tower's timber watch storey"})
TIMBER.append("gate tower timber")
add("gate tower roof", {"type": "roof", "form": "pyramid", "width": GTW + 0.5, "length": GTW + 0.5, "pitch": 68, "overhang": 0.4, "at": [[GT[0], Y0 + 20.0, GT[1], 0]],
                        "_about": "the gate tower's tall tented roof"})
ROOFS.append("gate tower roof")
GSP = [(GT[0] + sx * (GTW / 2 + 0.25), GT[1] + sz * (GTW / 2 + 0.25)) for sx in (-1, 1) for sz in (-1, 1)]
add("gate tower turret corbels", {"type": "prism", "plan": {"sides": 8, "radius": 0.6}, "height": 0.6, "flatRoof": True, "at": [[r4(x), Y0 + 15.8, r4(z), 0] for x, z in GSP]})
add("gate tower turrets", comp("cone-turret", {"R": 1.1, "H": 4.6, "sides": 8, "storeys": 1, "door": "no", "corOut": 0.12, "corH": 0.45, "capR": 1.4, "capRise": 5.4, "capSides": 8,
                                                "finial": 1.0, "t": 0.25}, [[r4(x), Y0 + 16.4, r4(z), 0] for x, z in GSP], cantilever=2.0,
                               _about="the four corner turrets round the gate tower's roof"))
add("gate tower finial", {"type": "pinnacle", "w": 0.4, "h": 0.5, "s": 2.4, "sides": 4, "at": [[GT[0], r4(Y0 + 20.0 + (GTW + 0.5) / 2 * math.tan(math.radians(68)) - 0.3), GT[1], 0]]})
TURRETS.extend(["gate tower turrets", "gate tower turret corbels", "gate tower finial"])
# the gatehouse behind it (OSM 409019999): the passage on into the lower court
wing("gatehouse", P(51.0, 36.3), 11.0, 12.0, -0.2, [(5.5, "small"), (3.6, "small")], "the gatehouse behind the gate tower, the passage on through it into the lower court",
     blind=(0, 1), doors={0: GATE(2.6), 2: GATE()}, corners=(2, 3), turret_faces=[], pitch=60)   # (it stands askew behind the tower: its arch set over to meet the tower's)

# HUDERKA: the square tower on the lower castle's north-west corner (OSM 409019998), Vladislav's, under a tall spire with
# gables and corner turrets (components/castle-tower, top spire)
HU = P(-19.1, -49.6)
HUW, HUH, HUYAW = 9.4, 21.0, r4(math.atan2(2.1, 9.4))
slit = lambda: {"width": 0.5, "sill": 1.4, "springing": 2.6, "head": POINTED, "every": 3.4, "end": 2.6}
add("huderka", {"type": "enclosure", "plan": {"rect": [HUW, HUW]}, "thickness": 1.8, "height": HUH, "glass": True,
                "tiers": [{"h": 6.0, "openings": []}, {"h": 5.0, "openings": slit()}, {"h": 5.0, "openings": []}, {"openings": slit()}],
                "courses": {"plinth": 0.8, "strings": [], "cornice": 0.45}, "at": [[HU[0], Y0, HU[1], HUYAW]],
                "_about": "HUDERKA, the plain square tower on the lower castle's north-west corner: bare walls, a few slits"})
add("huderka foot", {"type": "box", "width": HUW + 0.6, "length": HUW + 0.6, "height": r4(Y0 - 6), "at": [[HU[0], 6, HU[1], HUYAW]], "_about": "its foot on the rock, below the ring wall's head"})
add("huderka roof", {"type": "roof", "form": "pyramid", "width": HUW, "length": HUW, "pitch": 71, "overhang": 0.35, "at": [[HU[0], Y0 + HUH, HU[1], HUYAW]],
                     "_about": "Huderka's tall pyramid spire"})
HAPEX = Y0 + HUH + HUW / 2 * math.tan(math.radians(71))
add("huderka finial", {"type": "pinnacle", "w": 0.4, "h": 0.5, "s": 2.6, "sides": 4, "at": [[HU[0], r4(HAPEX - 0.3), HU[1], 0]]})
HC = [(HU[0] + sx * (HUW / 2 - 0.35) * math.cos(HUYAW) + sz * (HUW / 2 - 0.35) * math.sin(HUYAW), HU[1] - sx * (HUW / 2 - 0.35) * math.sin(HUYAW) + sz * (HUW / 2 - 0.35) * math.cos(HUYAW))
      for sx in (-1, 1) for sz in (-1, 1)]
add("huderka corner spikes", {"type": "pinnacle", "w": 0.7, "h": 1.4, "s": 3.4, "sides": 4, "at": [[r4(x), Y0 + HUH, r4(z), HUYAW] for x, z in HC],
                              "_about": "the stone spikes on Huderka's corners round the spire's foot"})
WINGS.append("huderka")
# THE ROUND BASTION on the south-west corner, from the rock under a conical roof
BC = P(-24.4, 53.0)
add("bastion", comp("cone-turret", {"R": 7.2, "H": r4(WALL + 5.5), "sides": 24, "storeys": 3, "door": "no", "corOut": 0.5, "corH": 1.0, "capR": 8.0, "capRise": 9.0,
                                     "capSides": 24, "finial": 1.6, "t": 1.4, "winW": 0.7},
                    [[BC[0], r4(Y0 - WALL), BC[1], 0]], _about="the late-gothic round bastion flanking the lower castle's south-west corner, under a conical roof"))

# ---------------------------------------------------------------- THE UPPER CASTLE
# THE WEST PALACE (OSM 409019991): the Royal Hall on its upper floor, the gate passage through its ground floor from the
# lower court, Vladislav's ORIEL over the passage; its north end turned along the cliff
HALL = [(5.5, "small"), (8.5, "hall"), (3.8, "small")]
WP = P(64.4, 15.5)
PASS_AT = 6.0                                       # (the passage along the wing, from its middle)
FWP = wing("west palace", WP, 14.0, 40.0, 0.0, HALL, "the upper castle's west palace: the vaulted ground floor, the ROYAL HALL (28 x 8 x 8.5 m) on the floor over it lit by tall traceried windows",
           doors={1: GATE(), 3: GATE()}, clears={3: [[-2.6, 2.6]]}, turret_faces=[3], corners=(2, 3), turret_every=10.0)
c = P(67.0, -5.5)
wing("west palace north", c, 11.0, 12.5, math.atan2(10.8, 7.3), HALL, "the west palace's north end, turned along the cliff",
     turret_faces=[], corners=(1, 2))
# the oriel over the passage, on the court front (face 3, -x), at the hall's floor
f3 = FWP[3]
add("vladislav oriel", comp("oriel", {"w": 3.4, "d": 1.6, "H": 5.2, "foot": 2.2, "cap": "helm", "capRise": 3.6}, [f3.place(0.0, 0.0, Y0 + 5.6)],
                            _about="Vladislav's ORIEL over the gate passage, on the lower court's front, its reliefs of Vladislav and Louis"))

# THE SOUTH WING WITH THE CHAPEL (OSM 409020010): one tall vessel of traceried windows on the south front, its east end
# polygonal; its west end in the west palace. A steep roof, a ridge turret (the sanctus bell turret).
CH = 16.5
LANCET = lambda w=2.0, sill=5.0, spring=13.0: {"width": w, "sill": sill, "springing": spring, "head": {"profile": "pointed", "spread": 1.0}, "tracery": 2}
add("chapel", {"type": "enclosure", "plan": {"rect": [CW, CL], "chamfer": CC}, "thickness": 1.3, "height": CH, "glass": True,
               "openings": {"every": 4.6, "end": 1.2, **LANCET()},
               "courses": {"plinth": 0.6, "strings": [4.4], "cornice": 0.45},
               "at": [[CM[0], YU, CM[1], r4(CA)]],
               "_about": "the CHAPEL of the Coronation of the Virgin in the south wing (late gothic, consecrated anew under Vladislav): tall traceried windows, the polygonal east end"})
WINGS.append("chapel")
add("chapel buttresses", {"type": "box", "width": 1.5, "length": 1.0, "height": r4(CH - 3.0),
                          "at": [[r4(CM[0] + math.sin(CA) * u + math.cos(CA) * s * (CW / 2 + 0.6)), YU, r4(CM[1] + math.cos(CA) * u - math.sin(CA) * s * (CW / 2 + 0.6)), r4(CA)]
                                 for u in (-6.9, -2.3, 2.3, 6.9) for s in (-1,)], "_about": "the buttresses between the chapel's south windows"})
add("chapel roof", {"type": "roof", "form": "hip", "width": CW, "length": CL, "chamfer": CC, "pitch": 62, "overhang": 0.4, "at": [[CM[0], YU + CH, CM[1], r4(CA)]],
                    "_about": "the chapel's steep roof, hipped round its polygonal end"})
ROOFS.append("chapel roof")
RIDGE = YU + CH + CW / 2 * math.tan(math.radians(62))
RT = (r4(CM[0] + math.sin(CA) * 4.0), r4(CM[1] + math.cos(CA) * 4.0))
add("chapel ridge turret", {"type": "pinnacle", "w": 1.1, "h": 2.6, "s": 6.0, "sides": 8, "at": [[RT[0], r4(RIDGE - 1.4), RT[1], 0]],
                            "_about": "the ridge turret over the chapel, a slender spire"})
TURRETS.append("chapel ridge turret")

# THE NORTH (QUEEN'S) WING (OSM 409020006) along the north cliff to the tower
c, w, l, yaw = on_line((74.5, -4.7), (93.0, 5.3), 10.0, 1)
wing("north wing", c, w, l + 1.5, yaw, storeys=[(4.8, "small"), (5.2, "great"), (4.0, "great")], about="the upper castle's north wing, the queen's wing, on the cliff",
     turret_faces=[1], corners=(0, 1), turret_every=9.0, y0=YU)

# THE GREAT TOWER (OSM 409019989) on the highest rock at the east tip: 12 m across, walls 2.5-3 m to the court and far
# thicker to the field, a few slits; at 27 m the corbelled TIMBER GALLERY, the tall pointed SPIRE and four spired
# TURRETS round its foot
GTC = P(103.6, 14.0); R = 6.0; HT = 28.0; HG = 3.2
slits = lambda k: [{"h": 6.0, "openings": [{"at": 0, "width": 1.3, "sill": 0, "springing": 2.6, "head": POINTED, "glass": False}] if k == 18 else []}] + \
                  [{"h": 5.5, "openings": [{"at": 0, "width": 0.45, "sill": 1.6, "springing": 3.6, "head": POINTED}] if k % 4 == (j % 4) else []} for j in range(3)] + \
                  [{"openings": [{"at": 0, "width": 0.6, "sill": 1.4, "springing": 3.4, "head": POINTED}] if k % 3 == 0 else []}]
add("great tower", {"type": "enclosure", "plan": {"sides": 24, "radius": R}, "thickness": 2.6, "height": HT, "glass": True,
                    "faces": {str(k): slits(k) for k in range(24)}, "courses": {"plinth": 1.0, "strings": [], "cornice": False},
                    "at": [[GTC[0], YU, GTC[1], 0]], "_about": "THE GREAT ROUND TOWER (Velka vez), 12 m across, on the highest rock: slits up its shaft"})
for k, (dr, y) in enumerate(((0.35, HT - 1.2), (0.7, HT - 0.8), (1.05, HT - 0.4))):
    add(f"great tower corbel {k + 1}", {"type": "prism", "plan": {"sides": 24, "radius": R + dr}, "height": 0.4, "flatRoof": True, "at": [[GTC[0], r4(YU + y), GTC[1], 0]],
                                        "_about": "the corbel table the gallery is carried out on"})
add("great tower gallery", {"type": "enclosure", "plan": {"sides": 24, "radius": R + 1.0}, "thickness": 0.4, "height": HG, "glass": True,
                            "openings": [{"at": 0, "width": 0.7, "sill": 1.0, "springing": 2.3, "head": {"profile": "flat"}}],
                            "at": [[GTC[0], YU + HT, GTC[1], 0]], "_about": "the timber defensive gallery (hurdice) round the tower's head, a small window in every face"})
TIMBER.append("great tower gallery")
add("great tower cornice", {"type": "prism", "plan": {"sides": 24, "radius": R + 1.25}, "height": 0.3, "flatRoof": True, "at": [[GTC[0], YU + HT + HG, GTC[1], 0]]})
SR, SRISE = R + 1.45, 21.0
add("great tower spire", {"type": "dome", "radius": SR, "thickness": 0, "sides": 24, "head": {"profile": "trigonal", "rise": SRISE},
                          "at": [[GTC[0], r4(YU + HT + HG + 0.3), GTC[1], 0]], "standsOn": ["great tower cornice"], "_about": "the tall pointed spire over the gallery"})
ROOFS.append("great tower spire")
add("great tower finial", {"type": "column", "radius": 0.12, "height": 3.2, "sides": 6, "taper": 0.4, "at": [[GTC[0], r4(YU + HT + HG + 0.3 + SRISE - 0.1), GTC[1], 0]],
                           "standsOn": ["great tower spire"], "_about": "the vane's rod on the spire's tip"})
GT4 = [(GTC[0] + (R + 0.9) * math.cos(a), GTC[1] + (R + 0.9) * math.sin(a)) for a in (math.pi / 4 + k * math.pi / 2 for k in range(4))]
add("great tower turret corbels", {"type": "prism", "plan": {"sides": 8, "radius": 1.0}, "height": 0.8, "flatRoof": True, "at": [[r4(x), r4(YU + HT - 2.0), r4(z), 0] for x, z in GT4]})
add("great tower turrets", comp("cone-turret", {"R": 1.4, "H": r4(HG + 1.2 + 2.0), "sides": 8, "storeys": 1, "door": "no", "corOut": 0.14, "corH": 0.5, "capR": 1.75,
                                                 "capRise": 7.0, "capSides": 8, "finial": 1.2, "t": 0.3},
                                [[r4(x), r4(YU + HT - 1.2), r4(z), 0] for x, z in GT4],
                                _about="the four spired turrets corbelled out round the foot of the great tower's spire"))
TURRETS.extend(["great tower turrets", "great tower turret corbels"])
# the mantle wall round the tower's foot on the south (OSM 409019988)
MANTLE = [CSE, P(117.7, 15.3)]

# ---------------------------------------------------------------- the parapets: the ring where no range stands, the approach
def covered(x, z, pad=0.8):
    """is (x, z) on or under one of the ranges (its rect grown by pad)?"""
    for n in WINGS:
        d = parts[n]
        if d["type"] == "component": a = d["at"][0]; w = l = 9.4
        else:
            pl = d["plan"]
            if "rect" not in pl: continue
            w, l = pl["rect"]; a = d["at"][0]
        yaw = a[3]; dx, dz = x - a[0], z - a[2]
        u = dx * math.cos(yaw) - dz * math.sin(yaw); v = dx * math.sin(yaw) + dz * math.cos(yaw)
        if abs(u) <= w / 2 + pad and abs(v) <= l / 2 + pad: return True
    if math.dist((x, z), GTC) < R + 2.0 or math.dist((x, z), BC) < 7.6: return True
    return False
def open_runs(pts, step=1.0):
    """the stretches of a closed outline not covered by a range: lists of points (the run's ends and the corners between)"""
    samples = []                                        # (x, z, is a corner)
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]; k = max(1, int(math.dist(p, q) / step))
        samples += [(p[0] + (q[0] - p[0]) * j / k, p[1] + (q[1] - p[1]) * j / k, j == 0) for j in range(k)]
    free = [not covered(x, z) for x, z, _ in samples]
    if all(free): return [[(r4(x), r4(z)) for x, z, c in samples if c]]
    s0 = free.index(False)                              # (start the walk on a covered sample: runs never wrap)
    order = samples[s0:] + samples[:s0]; fr = free[s0:] + free[:s0]
    runs, cur = [], []
    for (x, z, c), f in zip(order, fr):
        if f: cur.append((r4(x), r4(z), c))
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    return [[(x, z) for k, (x, z, c) in enumerate(r) if c or k in (0, len(r) - 1)] for r in runs if len(r) >= 3]
PARAPETS = []
RINGW = outside_right(RING)
GAP_GATE = ((r4((56.1 + 60.0) / 2 - OX), r4((51.6 + 48.6) / 2)), 5.0)
for k, run in enumerate(open_runs(RINGW)):
    if len(run) < 2: continue
    mx, mz = sum(x for x, z in run) / len(run), sum(z for x, z in run) / len(run)
    PARAPETS += parapets(add, f"ring parapet {k}", run, YU if (mx > XW and mz < 15.4) else Y0, h=1.3, step=2.0, t=0.6, closed=False, skip=1.5, gaps=[GAP_GATE])
OUTER_LINE = PL([(46.5, 57.4), (59.8, 56.4), (X_STEP, ZO)])
PARAPETS += parapets(add, "approach parapet", list(reversed(OUTER_LINE)), Y0, h=1.2, step=2.0, t=0.5, closed=False)
PARAPETS += parapets(add, "approach lower parapet", list(reversed(PL([(X_STEP, ZO), (100.6, 53.3), (132.0, 39.0)]))), YS, h=1.2, step=2.0, t=0.5, closed=False)
PARAPETS += parapets(add, "approach step parapet", [P(X_STEP, ZO), P(X_STEP, ZS)], Y0, h=1.0, step=2.0, t=0.4, closed=False, gaps=[((r4(X_STEP - OX), FZ), FW + 0.4)])
PARAPETS += parapets(add, "approach west parapet", [P(46.5, 47.95), P(46.5, 57.4)], Y0, h=1.2, step=2.0, t=0.5, closed=False)
add("mantle wall", {"type": "box", "width": 1.6, "length": 1.0, "height": 5.0, "at": [],
                    "_about": "the mantle wall round the great tower's foot on the south"})
MW = []
for p, q in zip(MANTLE, MANTLE[1:]):
    L = math.dist(p, q); MW.append(L)
parts["mantle wall"] = {"type": "box", "width": 1.6, "length": r4(MW[0] + 0.8), "height": r4(YU - Y0 + 5.0),
                        "at": [[r4((MANTLE[0][0] + MANTLE[1][0]) / 2), Y0, r4((MANTLE[0][1] + MANTLE[1][1]) / 2), r4(math.atan2(MANTLE[1][0] - MANTLE[0][0], MANTLE[1][1] - MANTLE[0][1]))]],
                        "_about": "the mantle wall round the great tower's foot on the south"}
PARAPETS += parapets(add, "mantle parapet", MANTLE[:2], YU + 5.0, h=1.0, step=1.8, t=0.5, closed=False)
# the ramp's walls, stepping down with it; the outer gate tower at its foot
NSEG = 7
for side, o in (("north", RW / 2), ("south", -RW / 2)):
    for j in range(NSEG):
        t0, t1 = RL * j / NSEG, RL * (j + 1) / NSEG
        yj = YS + GRAD * (t0 + t1) / 2
        pts_ = [rpt(t0, o), rpt(t1, o)] if side == "north" else [rpt(t1, o), rpt(t0, o)]
        PARAPETS += parapets(add, f"ramp wall {side} {j}", pts_, r4(yj - 0.1), h=1.4, step=1.8, t=0.5, closed=False, skip=0.5)
OG = 6.6
add("outer gate tower", {"type": "enclosure", "plan": {"rect": [OG, OG]}, "thickness": 1.1, "height": 9.0, "glass": True,
                         "tiers": [{"h": 5.4, "openings": []}, {"openings": win_small(every=3.0, h=3.6)}],
                         "faces": {"0": [{"h": 5.4, "openings": GATE()}, {"openings": win_small(every=3.0, h=3.6)}],
                                   "2": [{"h": 5.4, "openings": GATE()}, {"openings": []}]},
                         "courses": {"plinth": 0.5, "strings": [5.4], "cornice": 0.35}, "at": [[GC[0], r4(Y_GATE), GC[1], r4(GYAW)]],
                         "_about": "the small outer gate tower at the foot of the ramp, the way in through it"})
add("outer gate tower roof", {"type": "roof", "form": "pyramid", "width": OG, "length": OG, "pitch": 66, "overhang": 0.35, "at": [[GC[0], r4(Y_GATE + 9.0), GC[1], r4(GYAW)]]})
ROOFS += ["outer gate tower roof", "huderka roof"]
add("outer gate tower finial", {"type": "pinnacle", "w": 0.35, "h": 0.4, "s": 2.0, "sides": 4, "at": [[GC[0], r4(Y_GATE + 9.0 + OG / 2 * math.tan(math.radians(66)) - 0.3), GC[1], 0]]})
# the round wall towers on the approach's outer wall along the south front
WT = PL([(82.0, 54.7), (104.0, 51.8)])
add("wall towers", comp("cone-turret", {"R": 2.7, "H": r4(YS - (Y0 - WALL) + 4.5), "sides": 16, "storeys": 3, "door": "no", "corOut": 0.25, "corH": 0.6, "capR": 3.2,
                                         "capRise": 6.5, "capSides": 16, "finial": 1.0, "t": 0.8, "winW": 0.5},
                        [[x, r4(Y0 - WALL), z, 0] for x, z in WT], _about="the small round towers on the approach's outer wall, under cone roofs"))
# the well in the lower court (OSM: 42 m deep)
WL = P(-1.9, -27.8)
add("well", {"type": "enclosure", "plan": {"sides": 12, "radius": 1.3}, "thickness": 0.35, "height": 0.9, "glass": False, "openings": [], "at": [[WL[0], Y0, WL[1], 0]],
             "_about": "the castle well in the lower court, 42 m deep"})

# ---------------------------------------------------------------- write
ABOUT = ("KRIVOKLAT CASTLE (Bohemia) IN ITS LATE-GOTHIC FORM, as Vladislav II left it c. 1500 and before the fires of 1597, 1643 and 1826 "
         "(x east, z south, from OSM): the wedge on the rock spur -- the lower castle at the broad west end, its ranges round the court, the square "
         "HUDERKA under its tall spire on the north-west corner, the round bastion on the south-west, the GATE TOWER over the main gate in the south "
         "front; the triangular upper castle at the narrow east end -- the west palace with the Royal Hall's tall windows and Vladislav's ORIEL over "
         "the gate passage, the CHAPEL in the south wing (traceried windows, polygonal end, ridge turret), the queen's north wing -- and the GREAT ROUND "
         "TOWER on the upper castle's higher rock with its corbelled timber gallery, tall spire and four spired turrets. Every wing carries the timber defensive "
         "half-storey with its row of ORIEL TURRETS under steep red roofs, as the 1643 drawings and the late-gothic model show them. The road "
         "comes up from the valley on a causeway to the outer gate tower, then climbs up a walled ramp along the ridge and the south front (two round wall towers) to the gate; the spur falls in battered steps. (code/tools/archgen/krivoklat.py)")
HILL = ["rock foot", "rock slope", "rock", "ridge", "road", "ring walls", "upper court", "approach upper", "approach lower", "ramp", "outer gate platform"]
build = HILL + [n for n in build if n not in HILL]
doc = {"name": "Krivoklat Castle", "_about": ABOUT, "params": {"detail": 3}, "railing": {"type": "stone"}, "build": build, "parts": parts}
write_json("assets/architecture/krivoklat.json", doc, indent=2)

rules = [
    {"parts": "kind:glass", "pattern": "glass/quarries", "_about": "leaded diamond quarries"},
    {"parts": TIMBER, "surface": "wall", "side": "out", "pattern": "timber/frame", "palette": "oak", "_about": "the defensive half-storeys and the tower's gallery: half-timbering, dark oak and white infill"},
    {"parts": TIMBER, "pattern": "timber/boards", "palette": "oak"},
    # THE ROOFS IN TWO COLOURS, as the drawings before the 1643 fire (NPU, hrad-krivoklat.cz "Dobova vyobrazeni" 1 and 2) show
    # them: the royal buildings -- the upper castle's palaces, chapel and north wing, the great tower, the gate tower, the
    # Huderka and the turrets' cones -- under bright red tile; the lower castle's ranges, the gatehouse and the outer gate
    # tower under grey (weathered shingle)
    {"parts": [f"{w} roof" for w in ("north range west", "north range east", "west range north", "west range south", "south range west", "south range east")]
     + ["gatehouse roof", "outer gate tower roof"], "surface": "roof", "pattern": "roofs/beaver tail", "palette": "oak-grey",
     "_about": "the lower castle's ranges and the gates: grey weathered shingles, as the 1643 drawings show them"},
    {"parts": "kind:roof", "surface": "roof", "pattern": "roofs/beaver tail", "palette": "tile-red", "_about": "the royal buildings' steep roofs: bright red tile (the 1643 drawings)"},
    {"parts": ["great tower spire", "cap", "helm"], "pattern": "roofs/beaver tail", "palette": "tile-red",
     "_about": "the great tower's spire and the turrets' cones: the same red tile"},
    {"parts": ["chapel ridge turret", "gate tower finial", "great tower finial", "huderka finial", "outer gate tower finial", "finial", "helm finial"], "pattern": "roofs/slate", "palette": "slate"},
    {"parts": ["rock foot", "rock slope", "ridge"], "pattern": "stone/rock face", "palette": "earth", "_about": "the spur's and the ridge's slopes"},
    {"parts": ["rock"], "pattern": "stone/rock face", "palette": "acropolis-rock", "_about": "the grey rock under the walls"},
    {"parts": ["ring walls", "upper court", "approach upper", "approach lower", "ramp", "road", "outer gate platform", "bastion", "wall towers", "mantle wall", "outer gate tower"] + PARAPETS, "surface": "wall", "pattern": "stone/rubble", "palette": "acropolis-rock",
     "_about": "the ring walls on the rock: bare rubble"},
    {"surface": "floor", "side": "in", "pattern": "floors/flagstones", "palette": "sandstone-grey"},
    {"surface": "floor", "pattern": "stone/field rubble", "palette": "acropolis-rock", "_about": "the courts: the rock and rubble paving"},
    {"surface": "wall", "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"},
    {"parts": ["great tower", "huderka", "huderka corner spikes"], "pattern": "stone/rubble long", "palette": "acropolis-rock", "_about": "the great tower and Huderka: the bare stone"},
    {"pattern": "stone/plaster", "palette": "plaster-white", "_about": "the ranges, palaces and chapel: lime plaster"}]
fin = {"name": "Krivoklat Castle", "building": "architecture/krivoklat",
       "_about": ("Krivoklat in its late-gothic form (written by code/tools/archgen/krivoklat.py): white lime-plastered ranges and palaces under steep red roofs, "
                  "their timber half-storeys framed in dark oak, the towers and the ring walls in the bare grey stone of the spur, leaded quarries in the windows."),
       "stone": {"color": "#e9e3d6", "accent": "#cfc6b4", "pat": "ashlar"}, "rules": rules}
write_json("assets/finishes/krivoklat.json", fin, indent=2)

# ---------------------------------------------------------------- the catalogue, under the lock
p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    txt = open(p).read(); idx = json.loads(txt); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, path in (("Architecture", "architecture/krivoklat"), ("Finishes", "finishes/krivoklat")):
        if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print("krivoklat: parts", len(parts), "rules", len(rules), "index", "added" if changed else "unchanged")
