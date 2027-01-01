# THE REGISTAN, Samarkand: the square of the Timurid and Shaybanid city, closed on three sides by madrasas that face it --
#   ULUGH BEG MADRASA (west, 1417-1420), built by Timur's grandson the astronomer: 83 x 55 m, its court ~32 x 34 m
#     with an iwan on each axis and two storeys of students' cells (hujras) round it; the facade a great PISHTAQ some
#     35 m high round its pointed iwan, the wings either side ~17.5 m, a MINARET (33 m) at each of its four corners (the
#     north-east one leaning; straightened in part in 1932-65); the mosque across the back (west) behind the court's
#     west iwan; its portal's mosaic of stars.
#   SHER-DOR MADRASA (east, 1619-1636), Yalangtush Bahadur's, built to mirror it across the square (67 x 58 m): the
#     portal whose spandrels show the TIGERS ("sher-dor": having lions) chasing white deer, a SUN with a human face
#     rising on each tiger's back; the two lecture halls behind the wings under RIBBED TURQUOISE DOMES on tall drums;
#     minarets at the front corners (leaning a little), small guldastas at the back.
#   TILYA-KORI MADRASA (north, 1646-1660), "gilded": a long two-storey facade (69 m) of arched niches round a lower
#     portal, guldastas at its corners; its court the largest (47 x 46 m); in its west range the Friday MOSQUE, entered
#     from the court by its own pishtaq, its hall gilded inside (kundal: gold on blue) under the turquoise ribbed dome.
#   All of buff brick dressed in glazed tile: banna'i (glazed bricks in lozenges and square kufic) on the walls and
#   minarets, cut-tile mosaic -- cobalt, turquoise, white, ochre -- on the portals, girih in the iwans.
# PLAN: OpenStreetMap ((c) OpenStreetMap contributors, ODbL 1.0; code/tools/archgen/osm/registan.json): the three madrasas'
# outlines and courts, the pishtaqs' widths and how far they stand out, the minarets' places, the square. The ensemble
# stands ~11 degrees off north; it is built square to its own frame (the square's middle at the origin, x "east" --
# toward Sher-Dor, z "south" -- toward the open side and the steps). Heights: Ulugh Beg's portal 35 m, wings 17-18 m,
# minarets 33 m (published); the others from photographs, in proportion.
# NOT BUILT: the cells' partitions and upper floor (each range is one hall behind its loggias), the darskhanas' inner
# domes, the mausoleum and the Chorsu behind; the mosaics are patterns (the tigers, deer and suns are drawn shapes).
#
# Writes assets/architecture/registan.json and assets/finishes/registan.json and (under the index lock) adds both to
# assets/index.json.
#     python3 code/tools/archgen/registan.py
import os, json, math, sys, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, ROOT, POINTED, tiles, plant
from stairs import top_flight
from timurid import Frame, madrasa, panel, pointed_outline, iwan_door, NICHE
from persian import ensure_palette

D = Doc(); add = D.add
NAME = "registan"
ROLE = {}
def keep(R):
    for k, v in R.items(): ROLE.setdefault(k, []).extend(v)
FACES = {}

# The frame: OSM's rotated 11 degrees, moved so the square's middle is the origin (x - 23.3)
# ---- ULUGH BEG (west, facing east) -----------------------------------------------------------------------------------------
UB = Frame(-34.1, -3.9, math.pi / 2, "e")
WING_UB = [{"h": 8.5, "openings": NICHE(.6, 5.4, 4.3, 2.0)}, {"openings": NICHE(.8, 5.6, 4.3, 2.0)}]
keep(madrasa(add, "ulugh beg", UB, {
    "W": 54.8, "Dp": 82.8, "H": 17.5, "Hc": 12.0, "court": (-17.05, 17.05, -21.8, -53.7), "outer": (-27.4, 27.4, -61.4),
    "portal": {"W": 29.1, "H": 35.0, "w": 14.0, "s": 18.0, "out": 2.8, "D": 8.7, "door": 3.6, "door_frame": True,
               "about": "its PISHTAQ, 35 m: the great frame round the pointed iwan, its tympanum a field of stars in mosaic"},
    "entrance": {"w": 10.0, "s": 6.5, "H": 16.5, "D": 7.2},
    "iwans": {"left": {"W": 14.0, "H": 16.0, "w": 8.5, "s": 7.0}, "right": {"W": 14.0, "H": 16.0, "w": 8.5, "s": 7.0},
              "back": {"W": 18.0, "H": 18.5, "w": 10.0, "s": 8.5, "door": True, "about": "the west iwan, the way into the mosque"}},
    "halls": [{"name": "mosque", "rect": (-27.4, -61.4, 27.4, -82.8), "H": 12.0,
               "faces": {"0": [{"at": 0, "width": r4(iwan_door(10.0, .7)), "sill": 0, "springing": r4(8.5 * .45), "head": POINTED}],
                         "2": {"every": 6.0, "width": 1.2, "end": 3.0, "sill": 5.0, "springing": 7.0, "head": POINTED}},
               "about": "the mosque across the back of the madrasa, behind the west iwan"}],
    "wings": {"face": WING_UB}, "vestibule_h": 11.0,
    "minarets": [(-27.4, 0, 29.0, 2.4, "minaret", 0, (0, 1)), (27.4, 0, 29.0, 2.4, "minaret", 1.8, (1, 0)),
                 (-27.4, -82.8, 29.0, 2.3, "minaret", 0, (0, 1)), (27.4, -82.8, 29.0, 2.3, "minaret", 0, (0, 1))]}))
FACES["ulugh beg portal"] = "e"
D.parts["ulugh beg wing 1"]["_about"] = ("ULUGH BEG MADRASA (1417-1420), on the west of the square: the wings of its facade in two tiers of "
                                         "arched niches, a lecture hall behind each; two storeys of cells round the court behind")

# ---- SHER-DOR (east, facing west) --------------------------------------------------------------------------------------------
SD = Frame(34.1, -7.45, -math.pi / 2, "w")
WING_SD = [{"h": 8.0, "openings": NICHE(0, 4.6, 4.6, 2.6)}, {"openings": NICHE(.8, 5.2, 4.6, 2.6)}]
P_SD = {"W": 29.1, "H": 33.0, "w": 13.0, "s": 16.5, "out": 3.0, "D": 8.2,
        "about": "its PISHTAQ: in the spandrels the tigers chasing white deer, a sun with a human face on each tiger's back"}
keep(madrasa(add, "sher-dor", SD, {
    "W": 58.1, "Dp": 67.4, "H": 16.5, "Hc": 11.5, "court": (-19.45, 19.45, -18.4, -56.5),
    "portal": P_SD, "entrance": {"w": 9.0, "s": 7.5, "H": 16.5, "D": 6.7},
    "iwans": {"left": {"W": 13.0, "H": 15.3, "w": 8.0, "s": 7.0}, "right": {"W": 13.0, "H": 15.3, "w": 8.0, "s": 7.0},
              "back": {"W": 14.0, "H": 15.6, "w": 8.5, "s": 7.0}},
    "wings": {"face": WING_SD, "dome": (5.2, 7.0), "dome_band": 2.6}, "vestibule_h": 10.0,
    "minarets": [(-29.05, 0, 26.5, 2.2, "minaret", 1.2, (-1, 0)), (29.05, 0, 26.5, 2.2, "minaret", 1.2, (1, 0)),
                 (-29.05, -67.4, 12.0, 1.0, "guldasta", 0, (0, 1)), (29.05, -67.4, 12.0, 1.0, "guldasta", 0, (0, 1))]}))
FACES["sher-dor portal"] = "w"
D.parts["sher-dor wing 1"]["_about"] = "SHER-DOR MADRASA (1619-1636), on the east, the mirror of Ulugh Beg's across the square: its wings, the domed lecture halls behind them"
# the tigers, the deer, the suns in the portal's spandrels
TIGER = [(-2.4, 1.5), (-1.0, 1.72), (.8, 1.66), (1.6, 1.86), (2.0, 2.25), (2.15, 2.52), (2.35, 2.25), (2.8, 2.2), (3.2, 1.9), (3.15, 1.6),
         (2.6, 1.45), (2.3, 1.15), (2.75, .15), (2.95, 0), (2.45, 0), (1.95, .95), (1.5, .95), (1.3, 0), (.9, 0), (1.05, .9), (-1.2, .95),
         (-1.45, 0), (-1.9, 0), (-1.75, .9), (-2.15, .95), (-2.4, .05), (-2.8, .05), (-2.55, 1.1), (-2.6, 1.35), (-2.95, 1.6), (-3.25, 2.1),
         (-3.05, 2.22), (-2.75, 1.78)]
DEER = [(-1.1, 1.0), (.5, 1.05), (.9, 1.5), (1.05, 2.0), (.95, 2.5), (1.15, 2.2), (1.3, 2.0), (1.6, 1.9), (1.55, 1.7), (1.15, 1.6), (.95, .95),
        (1.15, 0), (.85, 0), (.65, .75), (-.6, .7), (-.75, 0), (-1.05, 0), (-.95, .8), (-1.3, 1.15)]
def disc(r, n=18): return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
def rays(r0, r1, n=14):
    return [((r1 if k % 2 == 0 else r0) * math.cos(math.pi * k / n), (r1 if k % 2 == 0 else r0) * math.sin(math.pi * k / n)) for k in range(2 * n)]
ps, pw, zf = P_SD["s"], P_SD["w"], P_SD["out"]
crown = ps + pw / 2 * math.sqrt(2)
# (in the tiger's own outline: dark stripes slanting across its back and flanks, its head turned to us with eyes and
#  muzzle, the tail raised; the sun's face: eyes, nose and mouth)
STRIPES = [[(u, .98), (u + .16, .98), (u + .42, 1.62), (u + .26, 1.66)] for u in (-2.15, -1.55, -.95, -.35, .25, .85)]
TAIL_RINGS = [[(-3.0, 1.68), (-2.86, 1.62), (-2.8, 1.74), (-2.94, 1.8)]]
FACE_T = [(2.05, 1.5), (2.75, 1.45), (2.95, 1.85), (2.75, 2.3), (2.1, 2.3), (1.9, 1.85)]
for j, sx in enumerate((-1, 1)):
    cx, cy = sx * 8.75, ps + 5.4
    flip = sx < 0                                       # (each tiger strides in toward the arch's crown)
    panel(add, f"sher-dor tiger {j + 1}", SD, TIGER, cx, cy, zf, flip=flip,
          about="the tigers chasing the white deer, the human-faced sun rising on their backs (cut-tile mosaic)" if j == 0 else None)
    for k, st_ in enumerate(STRIPES + TAIL_RINGS):
        panel(add, f"sher-dor tiger {j + 1} stripe {k + 1}", SD, st_, cx, cy, zf + .14, t=.03, flip=flip)
    panel(add, f"sher-dor tiger {j + 1} head", SD, FACE_T, cx, cy, zf + .14, t=.04, flip=flip)
    for k, (eu, ev, er) in enumerate(((2.25, 2.02, .09), (2.6, 2.02, .09), (2.42, 1.68, .12))):
        panel(add, f"sher-dor tiger {j + 1} eye {k + 1}", SD, [(eu + er * math.cos(a), ev + er * math.sin(a)) for a in (0, 2.1, 4.2)][::-1], cx, cy, zf + .18, t=.02, flip=flip)
    # the white doe ahead of it, fleeing up toward the arch's crown
    panel(add, f"sher-dor deer {j + 1}", SD, DEER, sx * 4.7, cy + 2.6, zf, t=.1, flip=flip)
    sun_x = cx + sx * .2
    panel(add, f"sher-dor sun {j + 1}", SD, rays(1.0, 1.55), sun_x, cy + 3.3, zf, t=.16)
    panel(add, f"sher-dor face {j + 1}", SD, disc(.82), sun_x, cy + 3.3, zf + .16, t=.06)
    for k, (fu, fv, fr) in enumerate(((-.28, .18, .1), (.28, .18, .1), (0, -.3, .14))):
        panel(add, f"sher-dor face {j + 1} feature {k + 1}", SD, [(fu + fr * math.cos(a), fv + fr * .6 * math.sin(a)) for a in (0, 1.6, 3.1, 4.7)][::-1],
              sun_x, cy + 3.3, zf + .22, t=.02)

# ---- TILYA-KORI (north, facing south) ----------------------------------------------------------------------------------------
TK = Frame(-0.5, -57.1, 0.0, "s")
WING_TK = [{"h": 7.5, "openings": NICHE(0, 4.2, 4.4, 2.6)}, {"openings": NICHE(.8, 4.4, 4.4, 2.6)}]
MOSQ = (-40.9, -15.2, -28.7, -71.0)                     # the mosque's hall in the west range, in TK's frame
MC = (-34.8, -38.2)
MT = 1.3                                                # (the hall's walls: thick enough to take the vaults' push)                                     # under its dome: on the court's cross axis
HOLE = (MC[0] - 4.8, MC[1] - 4.8, MC[0] + 4.8, MC[1] + 4.8)
keep(madrasa(add, "tilya-kori", TK, {
    "W": 69.4, "Dp": 71.0, "H": 15.0, "Hc": 11.0, "court": (-23.7, 23.7, -15.1, -61.3), "outer": (-28.7, 34.7, -71.0), "facade": (-34.7, 34.7),
    "portal": {"W": 28.4, "H": 27.0, "w": 11.0, "s": 12.5, "out": 1.4, "D": 7.0, "about": "its portal, lower than the other two"},
    "entrance": {"w": 8.0, "s": 6.5, "H": 14.8, "D": 5.7},
    "iwans": {"left": {"W": 17.7, "H": 16.0, "w": 8.0, "s": 7.5, "proj": 1.0, "door": True,
                       "about": "the mosque's pishtaq on the court's west side"},
              "right": {"W": 14.0, "H": 14.8, "w": 8.0, "s": 6.5}, "back": {"W": 14.0, "H": 14.8, "w": 8.0, "s": 6.5}},
    "halls": [{"name": "mosque", "rect": MOSQ, "H": 12.0, "hole": HOLE, "t": MT,
               "faces": {"1": [{"at": r4(-(MC[1] - (MOSQ[1] + MOSQ[3]) / 2)), "width": r4(iwan_door(8.0, .7)), "sill": 0, "springing": r4(7.5 * .45), "head": POINTED}],
                         "3": {"every": 7.0, "width": 1.2, "end": 3.0, "sill": 2.6, "springing": 4.6, "head": POINTED}},
               "about": "the Friday mosque in the west range: its hall gilded inside, the dome over its middle"}],
    "wings": {"face": WING_TK}, "vestibule_h": 9.0,
    "minarets": [(-34.7, 0, 14.5, 1.3, "guldasta", 0, (0, 1)), (34.7, 0, 14.5, 1.3, "guldasta", 0, (0, 1))]}))
FACES["tilya-kori portal"] = "s"
D.parts["tilya-kori wing 1"]["_about"] = "TILYA-KORI MADRASA (1646-1660), on the north: the long two-storey facade of loggias, its corner guldastas"
# the mosque's dome: a hollow drum on the roof round the hole, the dome over it (seen from inside: the gilded hall rises into it)
TOP = 12.6
DRUM_R, DRUM_H, DOME_R = 5.6, 4.2, 5.5
add("tilya-kori drum", {"type": "enclosure", "plan": {"sides": 24, "radius": DRUM_R}, "thickness": .7, "height": DRUM_H, "glass": False, "interior": True,
                        "at": [TK.at(MC[0], TOP, MC[1])]}, about="the dome's drum")
add("tilya-kori drum lining", {"type": "ring", "count": 24, "rOuter": r4(DRUM_R * math.cos(math.pi / 24) - .55), "rInner": r4(DRUM_R * math.cos(math.pi / 24) - .76),
                               "height": DRUM_H, "solid": True, "place": [[TK.w(*MC)[0], TOP, TK.w(*MC)[1], 0]]},
    about="the drum's gilded lining")
add("tilya-kori dome", {"type": "dome", "radius": DOME_R, "thickness": .35, "sides": 28, "head": {"profile": "onion", "bulge": 1.08, "neck": .45},
                        "at": [TK.at(MC[0], TOP + DRUM_H, MC[1])]}, about="the mosque's turquoise ribbed dome, gilded inside")
add("tilya-kori dome ribs", {"type": "ribs", "on": "tilya-kori dome", "count": 28, "width": r4(2 * math.pi * DOME_R / 28 * .55), "depth": r4(DOME_R * .07)})
add("tilya-kori dome girdle", {"type": "ring", "count": 24, "rOuter": r4(DRUM_R + .12), "rInner": r4(DRUM_R - .05), "height": 1.0, "solid": True,
                               "place": [[TK.w(*MC)[0], r4(TOP + DRUM_H - 1.2), TK.w(*MC)[1], 0]]})
from shapes import onion_height
add("tilya-kori dome finial", {"type": "column", "radius": .12, "height": 1.8, "sides": 8,
                               "at": [TK.at(MC[0], TOP + DRUM_H + onion_height(DOME_R, 1.08, .45) - .3, MC[1])]})
# the mihrab in the west wall under the dome, and the minbar beside it
G = Frame(*TK.w(MOSQ[0] + MT, MC[1]), TK.yaw + math.pi / 2)
panel(add, "tilya-kori mihrab", G, pointed_outline(1.3, 3.2), 0.0, 0.0, .12, t=.25, about="the mihrab, gilded, in the qibla wall")
panel(add, "tilya-kori mihrab frame", G, [(-2.4, 0), (2.4, 0), (2.4, 6.4), (-2.4, 6.4)][::-1], 0.0, 0.0, 0.0, t=.12)
add("tilya-kori minbar", {"type": "flight", "width": 1.0, "run": .28, "rise": .18, "base": .15, "top": 1.95, "landing": 0,
                          "at": [TK.at(MOSQ[0] + MT + 1.4, 0, MC[1] + 2.8, math.pi / 2)]}, about="the minbar: its stair of ten steps up to the seat")
add("tilya-kori minbar seat", {"type": "box", "width": 1.0, "length": 1.2, "height": 1.8, "flatRoof": True, "at": [TK.at(MOSQ[0] + MT + .9, .15, MC[1] - .6)]})
GOLD_MINBAR = ["tilya-kori minbar", "tilya-kori minbar seat"]
# the domed bay: four arches on the bay's sides (open to the aisles north and south, blind on the walls), the
# pendentives turning the square into the drum's circle, the aisles either side under their own barrel vaults
BAY, SPR_B, VTOP = MOSQ[2] - MOSQ[0] - 2 * MT, 6.9, 12.0
y0b, y1b = MC[1] + BAY / 2, MC[1] - BAY / 2              # (the bay's south and north edges, in TK's frame)
xin0, xin1 = MOSQ[0] + MT, MOSQ[2] - MT                # (the hall's inner faces)
SEMI = {"profile": "semicircular"}
add("tilya-kori bay arches", {"type": "barrel", "width": BAY, "length": .8, "springing": SPR_B, "top": VTOP, "head": SEMI,
                              "at": [TK.at(MC[0], 0, y0b), TK.at(MC[0], 0, y1b + .8), TK.at(xin1, 0, MC[1], math.pi / 2), TK.at(xin0 + .8, 0, MC[1], math.pi / 2)]},
    about="the four arches of the domed bay: open to the aisles, blind on the walls")
add("tilya-kori pendentives", {"type": "pendentives", "span": BAY, "springing": SPR_B, "sides": 16, "deck": {"thickness": .9, "out": 0},
                               "at": [TK.at(MC[0], 0, MC[1])]}, about="the pendentives carrying the drum's circle over the square bay")
add("tilya-kori aisle vaults", {"type": "barrel", "width": BAY, "length": r4(y1b - (MOSQ[3] + MT)), "springing": SPR_B, "top": VTOP, "head": SEMI,
                                "at": [TK.at(MC[0], 0, y1b)]}, about="the aisles' barrel vaults either side of the bay")
add("tilya-kori aisle vaults 2", {"type": "barrel", "width": BAY, "length": r4((MOSQ[1] - MT) - y0b), "springing": SPR_B, "top": VTOP, "head": SEMI,
                                  "at": [TK.at(MC[0], 0, MOSQ[1] - MT)]})
VAULTS = ["tilya-kori bay arches", "tilya-kori pendentives", "tilya-kori aisle vaults", "tilya-kori aisle vaults 2"]
GOLD = ["tilya-kori drum lining"] + VAULTS + [n for n in D.build if n.startswith("tilya-kori mosque roof")] + ["tilya-kori mosque", "tilya-kori drum", "tilya-kori dome", "tilya-kori mihrab", "tilya-kori mihrab frame"]

# ---- the square: its paving, and the steps up to the street on its open (south) side --------------------------------------
X0, X1, Z0, Z1 = -34.1, 34.1, -57.1, 44.9
NXT, NZT = 4, 6
tw, tl = (X1 - X0) / NXT, (Z1 - Z0) / NZT
add("square", {"type": "box", "width": r4(tw), "length": r4(tl), "height": .15, "walked": True,
               "at": [[r4(X0 + tw * (i + .5)), 0, r4(Z0 + tl * (j + .5)), 0] for i in range(NXT) for j in range(NZT)]},
    about="the square's paving, in OSM's outline between the three facades")
TY = 1.02
st, L = top_flight(0.0, 47.0, "+z", .15, TY, X1 - X0, run=.35, about="the broad steps down into the square from the street on its open side")
add("square steps", st)
add("terrace", {"type": "box", "width": r4((X1 - X0) / 2), "length": 8.8, "height": TY, "walked": True,
                "at": [[r4(X0 + (X1 - X0) * (i + .5) / 2), 0, 51.4, 0] for i in range(2)]}, about="the terrace along the street, over the steps")
# beyond it the street's level falls away gently to the ground: the square reads sunk below the street, not raised on a plinth
add("street apron", {"type": "prism", "plan": {"rect": [r4(X1 - X0), 10.2]}, "height": .52, "slope": [0, -.098], "walked": True,
                     "at": [[0, 0, 60.9, 0]]}, about="the street's edge beyond the terrace, falling away to the ground")
D.first(["square", "terrace", "street apron"] + ROLE["floors"])
# trees in the courts, as in the photographs: a few planes and mulberries among the paving
TREES = []
for F_, (hw, hd, zc_) in ((UB, (8.5, 8.0, -37.75)), (SD, (9.7, 9.5, -37.45)), (TK, (11.8, 11.5, -38.2))):
    for sx in (-1, 1):
        for sz in (-1, 1):
            x_, z_ = F_.w(sx * hw, zc_ + sz * hd); TREES.append((x_, .15, z_))
plant(D, "broadleaf", TREES, name="court trees", about="the courts' trees, four to a court")

D.write(f"assets/architecture/{NAME}.json", "Registan",
        "THE REGISTAN, Samarkand, on OpenStreetMap's plan ((c) OpenStreetMap contributors, ODbL 1.0): the square closed by three "
        "madrasas facing it -- ULUGH BEG's (1417-1420) on the west, its 35 m pishtaq and four 33 m minarets (one leaning); SHER-DOR "
        "(1619-1636) mirroring it on the east, the tigers chasing deer with the human-faced sun on their backs in its portal's "
        "spandrels, its two ribbed turquoise domes on tall drums, its minarets leaning a little; TILYA-KORI (1646-1660) on the north, "
        "its long two-storey facade of loggias and the gilded mosque under the turquoise ribbed dome in its west range. Each round "
        "its court: two storeys of cells behind arched loggias, an iwan on each axis (timurid.py `madrasa`). Buff brick in banna'i "
        "glazed lozenges, the portals in cobalt and turquoise mosaic. (code/tools/archgen/registan.py)", params={"detail": 4}, era="1417-1660", region="Uzbekistan")

ensure_palette("tilya-kori-gold", ["#1c2d6e", "#d9b04a", "#f0d27a", "#b8892a", "#2f4a9a", "#13204f"])
R = ROLE
def facing(yaw):
    sx, cz = math.sin(yaw), math.cos(yaw)
    return ("e" if sx > 0 else "w") if abs(sx) > abs(cz) else ("s" if cz > 0 else "n")
def tunnel(n):
    """the world box round a pishtaq's arch, back to front: where its reveal is (not its flanks)"""
    x, _, z, yaw = D.parts[n]["at"][0]; P_ = D.parts[n]["params"]; h = P_["w"] / 2 + P_["it"] + .5
    nx, nz, ux, uz = math.sin(yaw), math.cos(yaw), math.cos(yaw), -math.sin(yaw)
    pts = [(x + ux * k * h + nx * d, z + uz * k * h + nz * d) for k in (-1, 1) for d in (.7, P_["D"])]
    return [r4(min(p[0] for p in pts)), r4(min(p[1] for p in pts)), r4(max(p[0] for p in pts)), r4(max(p[1] for p in pts))]
OPP = {"e": "w", "w": "e", "n": "s", "s": "n"}
IWAN_FACES = {n: facing(D.parts[n]["at"][0][3]) for n in R["frame"] if n not in FACES}
rules = [
    {"parts": [n for n in D.build if " stripe " in n or " eye " in n or " feature " in n], "color": "#2a1a10", "accent": "#1a1008", "pat": "plaster",
     "_about": "the tigers' stripes and eyes, the suns' features"},
    {"parts": [n for n in D.build if n.endswith(" head") and "tiger" in n], "color": "#e8a948", "accent": "#c98a2b", "pat": "plaster", "_about": "the tigers' faces"},
    {"parts": [n for n in D.build if " tiger " in n], "color": "#d98a2b", "accent": "#2a1d12", "pat": "plaster", "_about": "the tigers, orange on the cobalt"},
    {"parts": [n for n in D.build if " deer " in n], "color": "#efe8d8", "accent": "#c9bfa9", "pat": "plaster", "_about": "the white deer"},
    {"parts": [n for n in D.build if " sun " in n], "color": "#e2b23a", "accent": "#b8892a", "pat": "plaster", "_about": "the suns' rays"},
    {"parts": [n for n in D.build if " face " in n], "color": "#f1dcb5", "accent": "#d8be92", "pat": "plaster", "_about": "the suns' human faces"},
    {"parts": ["tilya-kori mihrab", "tilya-kori mihrab frame"], "pattern": "ornament/star12 arabesque", "palette": "tilya-kori-gold", "scale": .8,
     "_about": "the mihrab, gilded"},
    {"parts": ["tilya-kori drum lining"] + VAULTS + [f"tilya-kori pendentives deck {k}" for k in (1, 2, 3, 4)], "pattern": "ornament/star12 arabesque",
     "palette": "tilya-kori-gold", "scale": 1.4, "_about": "the drum's lining, the arches, pendentives and vaults: gilded"},
    {"parts": GOLD, "side": "in", "pattern": "ornament/star12 arabesque", "palette": "tilya-kori-gold", "scale": 1.4,
     "_about": "the mosque's hall and dome inside: KUNDAL, gold leaf on blue, flowers and stars"},
    {"parts": [n for n in D.build if n.endswith(" finial")], "pattern": "roofs/gold leaf", "_about": "the domes' finials"},
    {"parts": R["domes"] + ["tilya-kori dome", "tilya-kori dome ribs"], "pattern": "tiles/bannai", "palette": "samarkand-dome", "scale": 2.0,
     "_about": "the ribbed domes: turquoise glazed brick, a net of cobalt"},
    {"parts": [n for n in R["drums"] if not n.endswith("girdle")], "pattern": "tiles/bannai", "palette": "samarkand-dome", "scale": 1.2,
     "_about": "the tall drums: turquoise glazed brick under the band of script"},
    {"parts": [n for n in R["drums"] if n.endswith("girdle")], "pattern": "tiles/kufic band", "palette": "kufic", "scale": 2.2,
     "_about": "the drums' broad girdles of kufic: white on cobalt"},
    {"parts": ["tilya-kori drum", "tilya-kori dome girdle"] + R["bands"] + R["minaret_bands"], "pattern": "tiles/kufic band", "palette": "kufic",
     "_about": "the drums' girdles, the bands round the portals' arches and frames and round the minarets: white script on cobalt"},
    *[{"parts": [f"{n} back"], "facing": OPP[f], "pattern": "tiles/bannai", "palette": "bannai",
       "_about": "the back of the wall shutting the iwan's tunnel: flush with the pishtaq's back, in its banna'i"} for n, f in {**FACES, **IWAN_FACES}.items() if f"{n} back" in D.parts],
    *[{"parts": [n], "surface": "wall", "facing": f, "below": r4(D.parts[n]["params"]["Hh"] - .3), "pattern": "ornament/star12 strap", "palette": "samarkand-mosaic", "scale": 2.4,
       "_about": "the portals' faces: the spandrels and piers in cut-tile mosaic, stars on cobalt"} for n, f in FACES.items()],
    *[{"parts": [n], "surface": "wall", "facing": f, "below": r4(D.parts[n]["params"]["Hh"] - .3), "pattern": "ornament/star8 strap", "palette": "samarkand-mosaic", "scale": 1.6,
       "_about": "the court iwans' faces in mosaic"} for n, f in IWAN_FACES.items()],
    *[{"parts": [n], "surface": ["wall", "ceiling"], "below": r4(D.parts[n]["params"]["Hh"] - .3), "within": tunnel(n), "pattern": "ornament/star10 girih",
       "palette": "isfahan-girih", "scale": 1.6, "_about": "the iwans' sides and vaults: girih in turquoise, cobalt and white"} for n in R["frame"]],
    {"parts": R["iwan"] + R["back"], "pattern": "ornament/star10 girih", "palette": "isfahan-girih", "scale": 1.6, "_about": "the iwans' backs and half domes"},
    {"parts": R["frame"], "pattern": "tiles/bannai", "palette": "bannai", "_about": "the pishtaqs' backs and sides: buff brick in banna'i"},
    {"parts": R["muq"] + R["minaret_muq"], "pattern": "ornament/star10 girih", "palette": "isfahan-girih", "_about": "the muqarnas"},
    {"parts": R["minarets"] + R["minaret_caps"], "pattern": "tiles/bannai", "palette": "bannai", "_about": "the minarets: banna'i lozenges and square kufic"},
    {"parts": R["wing_frames"], "pattern": "ornament/star8 strap", "palette": "samarkand-mosaic", "scale": 1.2,
     "_about": "the facade niches' frames and spandrels: cut-tile mosaic, stars on cobalt"},
    {"parts": R["faces"], "reveal": True, "surface": ["wall", "ceiling"], "pattern": "ornament/star10 girih", "palette": "isfahan-girih", "scale": 1.2,
     "_about": "the facade niches' reveals and vaults in turquoise girih"},
    {"parts": R["plinths"], "pattern": "stone/brick", "palette": "persian-buff", "_about": "the cells' plinths: brick"},
    {"parts": ["court trees crowns"], "color": "#4f6e34", "accent": "#3b5527", "pat": "plaster", "_about": "the trees' crowns"},
    {"parts": ["court trees trunks"], "color": "#6b5843", "accent": "#4f4030", "pat": "plaster", "_about": "their trunks"},
    {"parts": R["floors"], "surface": "floor", "pattern": "floors/basketweave", "palette": "persian-buff", "scale": .7,
     "_about": "the courts' and halls' paving: buff brick in basketweave"},
    {"surface": "floor", "pattern": "floors/basketweave", "palette": "samarkand-paving", "_about": "the square's and the courts' paving"},
    {"parts": R["tiles"], "side": "out", "pattern": "tiles/bannai", "palette": "bannai", "_about": "the facades and the courts: buff brick with its net of glazed lozenges"},
    {"pattern": "stone/brick", "palette": "persian-buff", "_about": "every other wall: buff brick"}]
fin = {"name": "Registan", "building": f"architecture/{NAME}",
       "_about": "The Registan (written by code/tools/archgen/registan.py): buff brick in banna'i, mosaic portals, ribbed turquoise domes, the Sher-Dor tigers and suns, Tilya-Kori's gilded mosque.",
       "stone": {"color": "#d3c2a0", "accent": "#b89b70", "pat": "brick"}, "rules": rules}
write_json(f"assets/finishes/{NAME}.json", fin)

p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    idx = json.loads(open(p).read()); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, pth in (("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")):
        if pth not in cats[cat]["paths"]: cats[cat]["paths"].append(pth); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print(f"{NAME}: parts", len(D.parts), "index", "added" if changed else "unchanged")
