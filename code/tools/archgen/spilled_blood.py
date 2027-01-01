# THE CHURCH OF THE SAVIOUR ON SPILLED BLOOD, St Petersburg -- Alfred Parland (with Archimandrite Ignaty), 1883-1907,
# Russian Revival, on the Griboyedov Canal where Alexander II was mortally wounded (1 March 1881): the canal was narrowed
# and the embankment carried out into it so that the spot lies inside the church, under the bell tower.
# SOURCED: the footprint, the canal, its granite walls, the widened embankment round the bell tower and the Mikhailovsky
# Garden's railing from OpenStreetMap (way 28966446, building=cathedral, height=81; the canal 3298111, its retaining wall
# 372374351; the garden fence 102265046) -- (c) OpenStreetMap contributors, ODbL. The plan is turned 11.2 degrees to its
# own axis (the west front square to the canal): x east (the altar), z south, y up; origin at the outline's centroid,
# moved 0.4 m north onto the church's axis. What OSM gives: the body 41.8 x 29 m (x -28..13.8), the bell tower's front
# 3.6 m out over the canal side (x -31.6, 16.5 m wide), the two PORCHES at the west ends of the north and south fronts
# (8.8 x 4.7 m), the big half-round east APSE (r 9.9) with the two small ones beside it; the canal 18 m wide, narrowed to
# 10.6 m along the church, a 2.4 m walk between the bell tower and the canal wall.
# ru.wikipedia (Khram Spasa na Krovi): 81 m, nine domes; the central one rising from an octagonal tent with eight
# elongated windows under kokoshniki at its foot, its small onion in white, green and blue twisted stripes; the four
# round it: north-west blue and green vertical stripes, north-east blue and gold crosses, south-west blue, green and
# white squares in diagonal lines, south-east white, blue and green squares with gold lozenges -- all four on low drums
# narrower than the domes; the bell tower's gilded onion and its EIGHT ARCHED OPENINGS divided by columns; three small
# gilded onions over the apses in the east; the coats of arms of the provinces, regions and towns in mosaic on the
# west (the bell tower); granite boards of Alexander II's reign along the plinth; 7065 m2 of mosaics inside; the canopy
# (sen') over the spot, under the bell tower, the old roadway and embankment railing kept under it.
# WELL KNOWN, NOT RE-CHECKED: the bell tower 62.5 m; the 144 coats of arms; the canopy of jasper columns under a tent;
# the marble iconostasis; the Art Nouveau railing of the garden.
# ESTIMATED: every height but the 81 m (the walls 19 m, the octagon to 35.5, the onions' crosses ~47 m, the bell tower's
# stages); the crossing's piers and vaults; the window rhythm.
# NOT BUILT: the pictures of the mosaics (mosaic patterns stand for them), the facade's tiled insets' designs, the
# Novo-Konyushenny bridge (north, 60 m) and the triple bridge.
# Shared parts: russian.py (kokoshniki, onion, shatyor, porch, cross8, ring_places, marble_iconostasis -- new with this building);
# russian.marble_iconostasis for the low white-marble screen.
#     python3 code/tools/archgen/spilled_blood.py
import os, sys, json, math, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, ROOT, write_json, op, line_wall
from shapes import tent_y_at, onion_height
from osmplan import Site, ATTRIBUTION
from stairs import top_flight
import russian as ru

D = Doc()
A = D.add
ROUND = {"profile": "semicircular"}
ZS = 0.4                                         # the OSM centroid is 0.4 m south of the church's axis
S = Site("spilled-blood", origin=(59.940056803508774, 30.328907691228068), yaw=-11.2)
osm = lambda pts: [[r4(x), r4(z - ZS)] for x, z in pts]

# ======================================================================================================== numbers
BASE = 1.0                      # the floor: the granite plinth over the embankment
WY = 20.0                       # the walls' head (the kokoshniki stand on it)
X0, X1, ZW = -28.0, 13.8, 14.5  # the body: west front, east wall, half width (OSM)
XT0, ZT = -31.6, 8.0            # the bell tower's front out over the canal side, its half width (OSM -7.7..8.8)
XC = r4((-21.6 + X1) / 2)       # the crossing's middle: the cube east of the bell tower (-3.9)
TB = 10.0                       # the bell tower's shaft, square
XB = XT0 + TB / 2               # its middle (-26.6)
WT = 1.4                        # the walls
PH = 1.1                        # the piers: half width
SH = 5.1                        # the crossing: half span between the piers
SPR = BASE + 12.0               # the great arches spring
RING = SPR + SH                 # the pendentives' crown, the deck's underside (18.1)
DECK = WY                       # the deck's top, where the towers stand
OCT_R, OCT_H = 7.0, 15.5        # the central octagon (R to its corners)
TENT_R = 6.6

# ======================================================================================================== the site: embankment, canal
CANAL = osm(S.find(name="канал Грибоедова", natural="water")[0].outer)
WALL = osm([f for f in S.features if f.id == 372374351][0].outer)          # the canal's east wall, round the church's bump
FENCE = osm([f for f in S.features if f.id == 102265046][0].outer)
ZN, ZSo, XE = -50.0, 50.0, 46.0                                              # the site's box
WEST_BANK = -44.6                                                            # the canal's west wall (OSM)
east_line = [[-26.7, ZN]] + [p for p in WALL if ZN < p[1] < ZSo] + [[-27.2, ZSo]]
WATER_Y, CANAL_D = -2.3, 4.0
A("embankment", {"type": "prism", "plan": {"points": east_line + [[XE, ZSo], [XE, ZN]]}, "height": CANAL_D + .2, "walked": True,
                 "at": [[0, r4(-CANAL_D - .2), 0, 0]]},
  about="the GRIBOYEDOV CANAL EMBANKMENT, granite-walled, carried out into the canal round the bell tower (OSM): the paving, the garden's edge")
A("west embankment", {"type": "prism", "plan": {"rect": [10.0, ZSo - ZN]}, "height": CANAL_D + .2, "walked": True,
                      "at": [[r4(WEST_BANK - 5.0), r4(-CANAL_D - .2), r4((ZN + ZSo) / 2), 0]]},
  about="the far bank, the embankment street")
A("canal water", {"type": "prism", "plan": {"points": [[WEST_BANK, ZSo], [WEST_BANK, ZN]] + east_line}, "height": r4(CANAL_D + WATER_Y - .1),
                  "at": [[0, r4(-CANAL_D - .1), 0, 0]], "flatRoof": True},
  about="the canal's water, 2.3 m below the embankment; 18 m wide, narrowed to 10.6 m along the church")


def rail_lines(pts, y, h=1.0, posts=3.0, closed=False):
    """a railing along the polyline pts (x, z) at height y: two rails and posts every `posts` m"""
    out = []
    segs = list(zip(pts, pts[1:] + pts[:1])) if closed else list(zip(pts, pts[1:]))
    for (ax, az), (bx, bz) in segs:
        for hh in (h, h * .2):
            out.append([r4(ax), r4(y + hh), r4(az), r4(bx), r4(y + hh), r4(bz)])
        n = max(1, round(math.hypot(bx - ax, bz - az) / posts))
        for j in range(n + (0 if closed else 1)):
            x, z = ax + (bx - ax) * j / n, az + (bz - az) * j / n
            out.append([r4(x), r4(y), r4(z), r4(x), r4(y + h + .04), r4(z)])
    return out


def inset_line(pts, d):
    """the canal's edge moved d metres onto the land (east: +x)"""
    return [[r4(x + d), z] for x, z in pts]


A("canal railings", {"type": "bars", "w": .06, "h": .06, "kind": "moulding", "caps": False,
                     "lines": rail_lines(inset_line(east_line, .25), 0.0) + rail_lines([[WEST_BANK - .25, ZN], [WEST_BANK - .25, ZSo]], 0.0)},
  about="the cast-iron railings along both banks of the canal")
A("canal parapet", {"type": "sweep", "kind": "moulding", "sharp": True, "step": 4.0, "path": [[p[0], 0, p[1]] for p in east_line],
                    "profile": [[-.05, -.02], [.45, -.02], [.45, .14], [-.05, .14]]},
  about="the granite coping along the canal's edge")
A("garden railing", {"type": "bars", "w": .07, "h": .07, "kind": "moulding", "caps": False,
                     "lines": rail_lines([p for p in FENCE], 0.0, h=2.2, posts=2.0)},
  about="the Art Nouveau railing of the Mikhailovsky Garden round the church's east end (OSM; its flowers not drawn)")
A("garden railing posts", {"type": "box", "width": .55, "length": .55, "height": 2.6,
                           "at": [[r4(p[0]), 0, r4(p[1]), 0] for p in FENCE[::2]]}, about="its granite posts")

# ======================================================================================================== the plinth and the body
PLAN = [[X0, -ZW], [X1, -ZW], [X1, ZW], [X0, ZW], [X0, ZT], [XT0, ZT], [XT0, -ZT], [X0, -ZT]]
A("plinth", {"type": "prism", "plan": {"points": PLAN},
             "height": BASE, "walked": True, "at": [[0, 0, 0, 0]], "courses": {"plinth": False, "strings": False, "cornice": {"h": .25, "out": .12}}},
  about="the red granite plinth the church stands on, its floor")

# the body's faces as build.js planPoints numbers them (PLAN reversed: the outside on each edge's left): 0 the tower
# front's north side, 1 the tower front (west, on the canal), 2 its south side, 3 west south of the tower, 4 south,
# 5 east, 6 north, 7 west north of the tower. `at` from each face's middle along its run (south +x, north -x, east -z).
MIDX = (X0 + X1) / 2
north_at = lambda x: r4(MIDX - x)               # (the engine winds the plan with the outside on each edge's left: the north
south_at = lambda x: r4(x - MIDX)               #  front runs west, the south front east -- `at` along the run)
BAYS = [-15.3, XC, 7.6]                          # the window bays: west corner bay, the arm, east corner bay
SURR = {"style": "romanesque", "orders": 1, "band": .3, "depth": .25, "shafts": False}
NAL = {"band": .38, "depth": .32, "keystone": False, "head": "pediment", "pitch": 34}    # the heavy white NALICHNIKI of the fronts
lower = lambda x_at, w=2.2: op(x_at, w, 2.6, 6.4, ROUND, glass=True, surround=NAL)
upper = lambda x_at, w=1.8: op(x_at, w, 2.4, 5.8, ROUND, glass=True, surround=NAL)
DOOR_N, DOOR_S = -23.5, -23.9                    # the porches' middles (OSM)
T0 = 9.0                                         # the lower tier's height
def side_face(at_fn, door_x):
    lo = [lower(at_fn(x)) for x in BAYS] + [op(at_fn(door_x), 2.6, 0, 4.4, ROUND, glass=False)]
    lo += [lower(at_fn(x), 1.4) for x in (XC - 3.2, XC + 3.2)]
    up = [upper(at_fn(x)) for x in BAYS] + [upper(at_fn(x), 1.2) for x in (XC - 2.8, XC + 2.8)] + [upper(at_fn(door_x), 1.4)]
    return [{"h": T0, "openings": lo}, {"openings": up}]
FACES = {
    "6": side_face(north_at, DOOR_N),
    "4": side_face(south_at, DOOR_S),
    "5": [{"h": T0, "openings": [op(0, 2 * (9.9 - 1.0), 0, 8.0, {"profile": "segmental", "rise": 2.8}, glass=False),
                                  op(12.0, 2.6, 0, 4.0, ROUND, glass=False), op(-12.0, 2.6, 0, 4.0, ROUND, glass=False)]},
          {"openings": []}],
    "3": [{"h": T0, "openings": [lower(0, 1.6)]}, {"openings": [upper(0, 1.4)]}],
    "7": [{"h": T0, "openings": [lower(0, 1.6)]}, {"openings": [upper(0, 1.4)]}],
    "1": [{"h": T0, "openings": []}, {"openings": []}],
}
# (face 5's great arch: the apse's mouth, the iconostasis before it; the two small arches into the side apses)
FACES["5"][0]["h"] = 18.0
A("body", {"type": "enclosure", "plan": {"points": PLAN}, "thickness": WT, "height": r4(WY - BASE), "interior": r4(RING - BASE),
           "faces": FACES, "courses": {"plinth": True, "cornice": True, "strings": [r4(T0)]}, "at": [[0, BASE, 0, 0]]},
  about="the CHURCH's body, a near cube of red-brown brick with white-stone dressings: the arched windows in carved surrounds "
        "between colonnettes, two tiers on the long fronts; the doors from the porches; the apse's great arch in the east wall")
# the white-stone lesenes at the corners and between the bays, the tiled insets between them
LES = []
for x in (X0 + .4, -21.6, XC - 5.5, XC + 5.5, X1 - .4):
    for sz in (-1, 1):
        LES.append([r4(x), BASE, r4(sz * (ZW + .12)), 0])
A("lesenes", {"type": "box", "width": .9, "length": .3, "height": r4(WY - BASE - .2), "at": LES},
  about="the white-stone lesenes framing the bays")
# the glazed tile BANDS: one between the tiers (east of the porches), one under the cornice; on the east front too
TB0, TB1 = -18.8, X1 - .1
A("tile bands", {"type": "box", "width": r4(TB1 - TB0), "length": .1, "height": .8,
                 "at": [[r4((TB0 + TB1) / 2), r4(BASE + T0 + .35), r4(sz * (ZW + .04)), 0] for sz in (-1, 1)]},
  about="the bands of glazed tiles along the fronts, emerald, ochre and blue")
A("cornice tile bands", {"type": "box", "width": r4(X1 - X0 - .2), "length": .1, "height": .8,
                         "at": [[r4(MIDX), r4(WY - 1.85), r4(sz * (ZW + .04)), 0] for sz in (-1, 1)]})
A("east tile bands", {"type": "box", "width": .1, "length": r4(2 * ZW - .2), "height": .8, "at": [[r4(X1 + .04), r4(WY - 1.85), 0, 0]]})
PLAQ = []
for x in [X0 + 2.5 + 2.2 * k for k in range(19)]:
    if abs(x - DOOR_N) < 3.0 or x > X1 - 1: continue
    for sz in (-1, 1): PLAQ.append([r4(x), r4(BASE + .5), r4(sz * (ZW + .06)), 0])
A("granite boards", {"type": "box", "width": 1.6, "length": .1, "height": 1.7, "at": PLAQ},
  about="the dark red granite boards along the plinth, the events of Alexander II's reign")

# ======================================================================================================== the crossing inside
PIERS = [[r4(XC + sx * (SH + PH)), BASE, r4(sz * (SH + PH)), 0] for sx in (-1, 1) for sz in (-1, 1)]
A("piers", {"type": "box", "width": 2 * PH, "length": 2 * PH, "height": r4(RING - BASE), "at": PIERS, "inside": True},
  about="the four piers of the crossing, every face in mosaic")
A("great arches", {"type": "barrel", "width": 2 * SH, "length": 2 * PH, "springing": r4(SPR - BASE), "top": r4(RING - BASE), "head": ROUND,
                   "at": [[XC, BASE, -SH, 0], [XC, BASE, r4(SH + 2 * PH), 0], [r4(XC - SH), BASE, 0, Q], [r4(XC + SH + 2 * PH), BASE, 0, Q]]},
  about="the great arches between the piers")
A("pendentives", {"type": "pendentives", "span": 2 * SH, "springing": r4(SPR - BASE), "sides": 16, "at": [[XC, BASE, 0, 0]]},
  about="the pendentives carrying the octagon's ring")


def annulus(ri, ro, n=16, spr=0.0):
    out = [[r4(ro * math.cos(math.pi * k / n)), r4(spr + ro * math.sin(math.pi * k / n))] for k in range(n + 1)]
    inn = [[r4(ri * math.cos(math.pi * k / n)), r4(spr + ri * math.sin(math.pi * k / n))] for k in range(n, -1, -1)]
    return out + inn


IN_N, IN_S, IN_E, IN_W = -ZW + WT, ZW - WT, X1 - WT, -21.6
VA = []
VA.append(("north vault", [XC, SPR, -SH - 2 * PH, math.pi], -SH - 2 * PH - IN_N))
VA.append(("south vault", [XC, SPR, SH + 2 * PH, 0.0], IN_S - SH - 2 * PH))
VA.append(("east vault", [r4(XC + SH + 2 * PH), SPR, 0, Q], IN_E - XC - SH - 2 * PH))
VA.append(("west vault", [r4(XC - SH - 2 * PH), SPR, 0, -Q], XC - SH - 2 * PH - IN_W))
for nm, p, L in VA:
    A(nm, {"type": "sweep", "kind": "vault", "profile": annulus(SH, SH + .5, 16), "path": [[0, 0, 0], [0, 0, r4(L)]], "step": r4(L),
           "at": [[r4(p[0]), r4(p[1]), r4(p[2]), r4(p[3])]]},
      about="the barrel vaults of the four arms, every inch of them mosaic" if nm == "north vault" else None)
# the deck: the ceiling over the bays and the floor of the towers, a well over the crossing
A("deck", {"type": "prism", "plan": {"rect": [r4(X1 - IN_W), r4(2 * ZW)], "well": {"radius": SH, "sides": 16}}, "height": r4(DECK - RING), "railing": False,
           "at": [[XC, r4(RING), 0, 0]]},
  about="the deck over the vaults: the corner bays' ceilings below, the roof the towers stand on above (sheet metal)")
WD = [[XT0, -ZT], [X0, -ZT], [X0, -ZW], [IN_W, -ZW], [IN_W, ZW], [X0, ZW], [X0, ZT], [XT0, ZT]]
A("west deck", {"type": "prism", "plan": {"points": [[r4(x - XB), z] for x, z in WD][::-1], "well": {"rect": [r4(TB - 2.2)] * 2}},
                 "height": r4(DECK - RING), "railing": False, "at": [[r4(XB), r4(RING), 0, 0]]},
  about="the ceiling over the west bays, open under the bell tower: from the canopy one looks up the shaft to the bells")
# under the bell tower: the arches round the bay of the spot
line_wall(A, "tower arches", (r4(IN_W - .55), -TB / 2), (r4(IN_W - .55), TB / 2), 1.1, BASE, r4(RING - BASE),
          [{"openings": [op(0, 7.0, 0, 10.5, ROUND, glass=False)]}],
          about="the arch from the nave into the bay under the bell tower, where the canopy stands; the shaft's east wall on it")
for sz, nm in ((-1, "north"), (1, "south")):
    zz = r4(sz * (TB / 2 - .55))
    line_wall(A, f"tower {nm} arch", (r4(XT0 + WT), zz), (r4(IN_W - 1.1), zz), 1.1, BASE, r4(RING - BASE),
              [{"openings": [op(0, 4.6, 0, 9.0, ROUND, glass=False)]}])
A("crossing interior", {"type": "interior", "plan": {"sides": 16, "radius": SH}, "height": r4(DECK - RING + .2), "at": [[XC, r4(RING - .1), 0, 0]]})

# ======================================================================================================== the kokoshniki on the walls
KK = []                                            # (place, w, h) the big gables over the bays: the arms' over the middle
for sz in (-1, 1):
    yaw = 0.0 if sz > 0 else math.pi
    zf = sz * ZW
    KK.append(([r4(XC), WY, r4(zf), r4(yaw)], 10.6, 8.4))
    for x in (-15.3, 7.6):
        KK.append(([r4(x), WY, r4(zf), r4(yaw)], 8.6, 6.4))
    KK.append(([r4(-24.8), WY, r4(zf), r4(yaw)], 5.8, 5.0))
for sz in (-1, 1):
    KK.append(([X0, WY, r4(sz * (ZW + ZT) / 2), -Q], 5.6, 4.8))
    KK.append(([X1, WY, r4(sz * 12.0), Q], 4.4, 4.0))
KK.append(([X1, WY, 0.0, Q], 12.0, 7.4))
groups = {}
for p, w, h in KK: groups.setdefault((w, h), []).append(p)
for k, ((w, h), pl) in enumerate(sorted(groups.items(), key=lambda g: -g[0][0])):
    ru.kokoshniki(A, f"wall kokoshniki {k + 1}", pl, w, h, depth=1.2, kind="keel", rim=r4(w * .045), n=10,
                  about="the KOKOSHNIK GABLES crowning the fronts, each framing a mosaic icon (the Saviour, the saints)" if k == 0 else None)

# ======================================================================================================== the central tower and its tent
KR = []
KR += ru.ring_places(XC, 0, DECK, 9.6, 8, out=0.0)
ru.kokoshniki(A, "tower kokoshniki", KR, 5.8, 5.4, depth=r4(9.6 * math.cos(math.pi / 8) - OCT_R * math.cos(math.pi / 8) + .2), kind="keel", rim=.3, n=10,
              about="the tier of kokoshniki round the octagon's foot on the deck")
A("octagon", {"type": "enclosure", "plan": {"sides": 8, "radius": OCT_R}, "thickness": 1.2, "height": OCT_H, "interior": True,
              "openings": [op(0, 1.5, 5.6, 11.2, ROUND, glass=True, surround=SURR)], "courses": {"plinth": False, "cornice": True, "strings": False},
              "at": [[XC, DECK, 0, 0]]},
  about="the central OCTAGON on the crossing: eight elongated windows under kokoshniki, the light falling into the church")
ru.kokoshniki(A, "octagon kokoshniki", ru.ring_places(XC, 0, DECK + OCT_H - .2, OCT_R, 8, out=.2), 4.6, 4.2, depth=1.0, kind="keel", rim=.24, n=10,
              about="the kokoshniki over its windows, crowning the octagon at the tent's foot")
TY = DECK + OCT_H
A("crossing dome", {"type": "dome", "radius": r4(OCT_R - 1.2 / math.cos(math.pi / 8) + .08), "thickness": .3, "sides": 8,
                    "head": {"profile": "segmental", "rise": 2.6}, "at": [[XC, r4(TY - 3.0), 0, 0]], "inside": True},
  about="the vault closing the octagon under the tent, gold")
MED_R = 4.6                                   # (the medallion: as wide as the vault lets it hang flat under its crown)
_rho = ((OCT_R - 1.2 / math.cos(math.pi / 8)) ** 2 + 2.6 ** 2) / (2 * 2.6)
MED_Y = r4(TY - 3.0 + 2.6 - .3 - (_rho - math.sqrt(_rho ** 2 - (MED_R + .4) ** 2)) - .3)   # (rim and all, clear of the vault)
A("medallion rim", {"type": "column", "radius": r4(MED_R + .4), "height": .1, "sides": 32, "inside": True, "at": [[XC, r4(MED_Y + .05), 0, 0]]},
  about="the medallion's blue and red rim")
A("pantocrator medallion", {"type": "column", "radius": MED_R, "height": .12, "sides": 32, "inside": True,
                            "at": [[XC, MED_Y, 0, 0]]},
  about="the PANTOCRATOR in his medallion at the vault's crown")
# the low sheet-metal roofs over the arms and the west bays, between the kokoshnik rings, the octagon and the drums
AR_W, AR_IN = 9.6, OCT_R * math.cos(math.pi / 8) - .2
A("arm roofs", {"type": "roof", "form": "gable", "width": AR_W, "length": r4(ZW - AR_IN), "pitch": 22, "overhang": 0.0,
                "at": [[XC, DECK, r4(-(AR_IN + ZW) / 2), 0], [XC, DECK, r4((AR_IN + ZW) / 2), 0]]},
  about="the arms' low gabled roofs of green sheet metal, running in from the kokoshniki to the octagon")
A("east arm roof", {"type": "roof", "form": "gable", "width": AR_W, "length": r4(X1 - XC - AR_IN), "pitch": 22, "overhang": 0.0,
                    "at": [[r4((X1 + XC + AR_IN) / 2), DECK, 0, Q]]})
A("west arm roof", {"type": "roof", "form": "gable", "width": AR_W, "length": r4(XC - AR_IN - IN_W), "pitch": 22, "overhang": 0.0,
                    "at": [[r4((XC - AR_IN + IN_W) / 2), DECK, 0, Q]]})
A("west bay roofs", {"type": "roof", "form": "hip", "width": r4(IN_W - X0), "length": r4(ZW - TB / 2), "pitch": 20, "overhang": 0.0,
                     "at": [[r4((IN_W + X0) / 2), DECK, r4(sz * (ZW + TB / 2) / 2), 0] for sz in (-1, 1)]})
# the lantern and its onion; the tent's rise set so that the cross stands at 81 m
LA, LDR, LDH = 1.45, 1.15, 2.6
LB, LN = 1.38, .95
LH = onion_height(LA, LB, LN)
CROSS_C = 2.6
lantern_r = 1.25
top_extra = LDH + max(.18, LA * .07) * .5 + LH + max(.12, LA * .1) * 1.4 + CROSS_C * 1.1
rise = (81.0 - top_extra - TY) / (1 - lantern_r / TENT_R)
TIP = ru.shatyor(A, "tent", [XC, TY, 0], TENT_R, rise, sides=8, rib=.3,
                 dormers=[(.08, 1.3, 2.4), (.3, 1.0, 1.9), (.52, .8, 1.5), (.7, .6, 1.1, [0, 2, 4, 6])],
                 about="the TENT (shatyor) over the crossing, 81 m to the cross: enamelled tiles in a lattice of white, green and gold, its dormers in four tiers")
LY = TY + tent_y_at(TENT_R, rise, lantern_r) - .25
ru.onion(A, "lantern", [[XC, r4(LY), 0, 0]], LA, lantern_r, LDH + .25, bulge=LB, neck=LN, sides=20, seg=12, drum_sides=8, hoods=False, cross=CROSS_C,
         about="the small onion on the tent: white, green and blue enamel stripes wound round it")

# ======================================================================================================== the four onions
OD = 9.6
ON = [("northwest", -1, -1, {}), ("northeast", 1, -1, {"ribs": 0}), ("southwest", -1, 1, {}), ("southeast", 1, 1, {"facets": 8, "seg": 7})]
for nm, sx, sz, kw in ON:
    x, z = XC + sx * OD, sz * OD
    A(f"{nm} base", {"type": "prism", "plan": {"sides": 8, "radius": 4.2}, "height": 4.6, "flatRoof": True, "at": [[r4(x), DECK, r4(z), 0]],
                     "courses": {"plinth": False, "strings": False, "cornice": True}},
      about="the octagonal bases the four onions' drums rise from, ringed with kokoshniki" if nm == "northwest" else None)
    ru.kokoshniki(A, f"{nm} base kokoshniki", ru.ring_places(x, z, DECK + 4.6 - .3, 4.2, 8, out=.15), 2.9, 2.7, depth=.7, kind="keel", rim=0, n=8)
    ru.onion(A, nm, [[r4(x), r4(DECK + 4.6), r4(z), r4(math.atan2(sx, sz))]], 3.25, 2.8, 6.8, bulge=1.42, neck=.92, sides=24,
             drum_sides=8, cross=3.0, **{"seg": 14, **kw},
             about={"northwest": "the NORTH-WEST onion: blue and green stripes from foot to tip",
                    "northeast": "the NORTH-EAST onion: gold crosses on blue",
                    "southwest": "the SOUTH-WEST onion: squares of blue, green and white in diagonal lines (chevrons)",
                    "southeast": "the SOUTH-EAST onion, faceted: white, blue and green squares set with gold lozenges"}[nm])

# ======================================================================================================== the apses
AX, AR = 16.3, 9.9                                # the great apse's centre and radius (OSM)
AH = 11.0                                         # its walls (over the floor)
HALF = list(range(9))
A("apse", {"type": "ring", "count": 18, "rOuter": AR, "rInner": r4(AR - 1.0), "height": AH, "y": 0, "turn": .5, "at": HALF,
           "opening": {"width": 1.3, "sill": 4.0, "springing": 8.4, "head": ROUND}, "place": [[AX, BASE, 0, 0]]},
  about="the great APSE at the east end: its half ring of windows behind the iconostasis")
A("apse flanks", {"type": "box", "width": r4(AX - X1 + .3), "length": 1.0, "height": AH, "at": [[r4((AX + X1) / 2 - .15), BASE, r4(sz * (AR - .5)), 0] for sz in (-1, 1)]})
ARISE = 4.5
A("apse ceiling", {"type": "box", "width": r4(AX - X1), "length": r4(2 * AR), "height": r4(WY - BASE - AH), "at": [[r4((AX + X1) / 2), r4(BASE + AH), 0, 0]]},
  about="the vault of the apse's straight bay, the mass between the east wall and the semidome's face")
A("apse semidome", {"type": "dome", "sweep": .5, "sides": 18, "radius": AR, "thickness": 1.0, "head": {"profile": "segmental", "rise": ARISE},
                    "at": [[AX, r4(BASE + AH), 0, Q]]},
  about="its semidome, the Saviour in mosaic inside, the copper roof outside")
A("apse interior", {"type": "interior", "plan": {"points": [[r4(X1 - WT), r4(-AR + 1.0)]] + [[r4(AX + (AR - 1.0) * math.cos(t)), r4((AR - 1.0) * math.sin(t))]
                                                             for t in [math.radians(-90 + 15 * k) for k in range(13)]] + [[r4(X1 - WT), r4(AR - 1.0)]]},
                    "height": r4(AH), "at": [[0, BASE, 0, 0]]})
SAX, SAZ, SAR, SAH = X1 - .2, 12.1, 2.4, 7.0
A("side apses", {"type": "ring", "count": 8, "rOuter": SAR, "rInner": r4(SAR - .7), "height": SAH, "y": 0, "turn": .5, "at": list(range(4)),
                 "opening": {"width": .8, "sill": 2.6, "springing": 4.6, "head": ROUND}, "place": [[SAX, BASE, -SAZ, 0], [SAX, BASE, SAZ, 0]]},
  about="the two small apses either side")
A("side apse semidomes", {"type": "dome", "sweep": .5, "sides": 8, "radius": SAR, "thickness": .6, "head": ROUND,
                          "at": [[SAX, r4(BASE + SAH), -SAZ, Q], [SAX, r4(BASE + SAH), SAZ, Q]]})
# the gilded onions over the apses
SEGR = (AR ** 2 + ARISE ** 2) / (2 * ARISE)        # the segmental dome's radius, its centre ARISE - SEGR under the crown
ay = BASE + AH + ARISE - SEGR + math.sqrt(SEGR ** 2 - 3.0 ** 2) - .5
ru.kokoshniki(A, "apse zakomary", [[r4(AX + (AR + .05) * math.cos(a)), r4(BASE + AH), r4((AR + .05) * math.sin(a)), r4(Q - a)]
                                   for a in [math.radians(-72 + 24 * k) for k in range(7)]], 4.0, 3.4, depth=.9, kind="keel", rim=.2, n=10,
              about="the kokoshniki crowning the apse, a mosaic saint in each")
ru.onion(A, "apse onion", [[r4(AX + 3.0), r4(ay), 0, Q]], 1.8, 1.55, 4.6, bulge=1.4, neck=.95, sides=20, seg=12, drum_sides=8, cross=2.0,
         about="the three gilded onions over the apses")
say = BASE + SAH + math.sqrt(SAR ** 2 - 1.0 ** 2) - .35
ru.onion(A, "side apse onion", [[r4(SAX + 1.0), r4(say), -SAZ, Q], [r4(SAX + 1.0), r4(say), SAZ, Q]], 1.0, .8, 1.8, bulge=1.4, neck=.95, sides=16, seg=10,
         drum_sides=0, hoods=False, cross=1.3)

# ======================================================================================================== the bell tower
BT0 = WY                                          # the shaft over the deck; under it the bay of the spot
A("bell tower", {"type": "enclosure", "plan": {"rect": [TB, TB]}, "thickness": 1.1, "height": 22.0, "interior": True,
                 "tiers": [{"h": 9.0, "openings": [op(0, 1.4, 2.0, 6.0, ROUND, glass=True, surround=SURR)]},
                           {"h": 3.6, "openings": []},
                           {"openings": [op(a, 2.6, .8, 6.6, ROUND, glass=False) for a in (-2.15, 2.15)]}],
                 "faces": {"3": [{"h": 9.0, "openings": []}, {"h": 3.6, "openings": []},
                                 {"openings": [op(a, 2.6, .8, 6.6, ROUND, glass=False) for a in (-2.15, 2.15)]}]},
                 "courses": {"plinth": False, "strings": [9.0, 12.6], "cornice": True},
                 "at": [[r4(XB), BT0, 0, 0]]},
  about="the BELL TOWER over the spot where Alexander II fell, rising from the canal side: a window a face, the band of the "
        "coats of arms, then the belfry's EIGHT ARCHED OPENINGS, two a face, divided by columns")
A("belfry columns", {"type": "column", "radius": .32, "height": 5.8, "sides": 10,
                     "at": [[r4(XB + dx), r4(BT0 + 12.6 + .8), r4(dz), 0] for dx, dz in ((0, -(TB / 2 - .55)), (0, TB / 2 - .55), (-(TB / 2 - .55), 0), (TB / 2 - .55, 0))]})
# the bells, hung from a beam across the belfry
BEAM_Y = BT0 + 12.6 + 7.0
BIN = TB / 2 - 1.1 - .45                           # the beams' middle line, just inside each face
A("bell beam", {"type": "box", "width": r4(TB - 2.0), "length": .4, "height": .45, "inside": True,
                "at": [[r4(XB + BIN * math.sin(f * Q)), r4(BEAM_Y), r4(BIN * math.cos(f * Q)), r4(f * Q)] for f in range(4)]},
  about="the bells, one in each of the eight arches, hung from a beam inside each face: seen against the sky")
from shapes import bell_height
BELLS = {"great bell": [], "small bells": []}
for f in range(4):
    for j, u in enumerate((-2.15, 2.15)):
        BELLS["great bell" if (f + j) % 2 == 0 else "small bells"].append(
            (XB + BIN * math.sin(f * Q) + u * math.cos(f * Q), BIN * math.cos(f * Q) - u * math.sin(f * Q)))
for nm, a_ in (("great bell", .8), ("small bells", .58)):
    h_ = bell_height(a_, .78, 1.0)
    A(nm, {"type": "dome", "radius": a_, "thickness": 0, "sides": 14, "head": {"profile": "bell", "waist": .78, "lift": 1.0}, "inside": True,
           "at": [[r4(x), r4(BEAM_Y - h_ + .02), r4(z), 0] for x, z in BELLS[nm]]})
# the coats of arms: 144 shields in two rows round the band, in mosaic
ARMS_Y = BT0 + 9.0
A("arms band", {"type": "prism", "plan": {"rect": [TB + .16, TB + .16]}, "height": 3.6, "at": [[r4(XB), r4(ARMS_Y), 0, 0]], "flatRoof": True},
  about="the band of the COATS OF ARMS of the provinces, regions and towns of the Empire, in mosaic (144, as many as the shields here)")
TINCT = {"gules": [], "azure": [], "or": [], "vert": [], "argent": []}
names_t = list(TINCT)
CHG = {"gold": [], "black": []}
SW, SHH = .58, .86                                  # a shield's width and height: a heater, flat-topped, pointed below
SHIELD = [[-SW / 2, SHH], [SW / 2, SHH], [SW / 2, SHH * .4], [SW * .28, SHH * .12], [0, 0], [-SW * .28, SHH * .12], [-SW / 2, SHH * .4]]
k = 0
for face in range(4):
    a = face * Q
    for row in range(3):
        for i in range(12):
            u = (i - 5.5) * .8
            ap = TB / 2 + .06
            x, z = XB + ap * math.sin(a) + u * math.cos(a), ap * math.cos(a) - u * math.sin(a)
            t = names_t[(k * 7 + row * 3) % 5]
            y0 = ARMS_Y + .22 + row * 1.12
            TINCT[t].append([r4(x), r4(y0), r4(z), r4(a)])
            cx, cz = x + .07 * math.sin(a), z + .07 * math.cos(a)
            CHG["black" if t in ("or", "argent") else "gold"].append([r4(cx), r4(y0 + SHH * .3), r4(cz), r4(a)])
            k += 1
for t, pl in TINCT.items():
    A(f"arms {t}", {"type": "sweep", "profile": [[r4(u), r4(v)] for u, v in SHIELD], "path": [[0, 0, 0], [0, 0, .07]], "step": .07, "caps": True, "at": pl},
      about="the 144 SHIELDS of the provinces, regions and towns, field by field" if t == "gules" else None)
for c, pl in CHG.items():
    A(f"arms charges {c}", {"type": "box", "width": .2, "length": .04, "height": .36, "at": pl}, about="their charges (an eagle, a beast, a tower: one mark each)" if c == "gold" else None)
# the kokoshniki round the belfry's head, the octagon and the gilded onion
BY = BT0 + 22.0
ru.kokoshniki(A, "bell tower kokoshniki", ru.ring_places(XB, 0, BY, TB / math.sqrt(2), 4, out=.0, start=0.0), 7.6, 6.2, depth=1.2, kind="keel", rim=.36, n=10,
              about="the great kokoshnik on each face of the bell tower's head")
ru.kokoshniki(A, "bell tower corner kokoshniki", ru.ring_places(XB, 0, BY, TB / math.sqrt(2) * .93, 4, out=0.0, start=math.pi / 4), 2.6, 3.0, depth=.8, kind="keel", rim=.14, n=8)
A("bell tower roof", {"type": "roof", "form": "hip", "width": TB, "length": TB, "pitch": 28, "overhang": .1, "at": [[r4(XB), BY, 0, 0]]})
A("bell tower octagon", {"type": "prism", "plan": {"sides": 8, "radius": 3.6}, "height": 4.2, "at": [[r4(XB), r4(BY), 0, 0]], "flatRoof": True,
                         "courses": {"plinth": False, "strings": False, "cornice": True}},
  about="the octagon the onion's drum stands on")
ru.kokoshniki(A, "bell octagon kokoshniki", ru.ring_places(XB, 0, BY + 4.0, 3.6, 8, out=.1), 2.5, 2.3, depth=.6, kind="keel", rim=0, panel=False, n=8)
_, BTOP = ru.onion(A, "bell tower onion", [[r4(XB), r4(BY + 4.2), 0, -Q]], 2.9, 2.5, 4.2, bulge=1.4, neck=.95, sides=24, seg=14, drum_sides=8, cross=3.6,
                   about="its GILDED ONION and cross, 62.5 m")
# the west front of the tower over the canal: the great mosaic of the Crucifixion in its keeled frame, the wings
ru.kokoshniki(A, "crucifixion", [[r4(XT0), r4(BASE + 8.5), 0, -Q]], 6.4, 9.4, depth=.5, kind="keel", rim=.4, n=10,
              about="the great mosaic of the CRUCIFIXION on the bell tower's west face, over the canal")
ru.kokoshniki(A, "front kokoshnik", [[r4(XT0), WY, 0, -Q]], 2 * ZT - .6, 7.0, depth=1.2, kind="keel", rim=.5, n=10,
              about="the front's crowning kokoshnik under the shaft, its mosaic the Saviour Not Made by Hands")
A("crucifixion hood", {"type": "roof", "form": "hip", "width": 7.4, "length": 1.6, "pitch": 55, "overhang": .1, "cantilever": 1.8,
                       "at": [[r4(XT0 - .7), r4(BASE + 18.6), 0, Q]]},
  about="the little tented hood over it")

# ======================================================================================================== the porches
for sz, nm, dx in ((-1, "north", DOOR_N), (1, "south", DOOR_S)):
    yaw = 0.0 if sz > 0 else math.pi
    ru.porch(A, f"{nm} porch", [[r4(dx), BASE, r4(sz * ZW), r4(yaw)]], 8.6, 4.7, 6.6, tent=6.0, onion_a=.7,
             about="the PORCHES at the west ends of the long fronts, the entrances: arches on four piers, kokoshniki, a steep tent with an onion" if sz < 0 else None)
    A(f"{nm} porch floor", {"type": "box", "width": 8.6, "length": 4.9, "height": BASE, "walked": True, "at": [[r4(dx), 0, r4(sz * (ZW + 2.45)), 0]]})
    fl, L = top_flight(r4(dx), r4(sz * (ZW + 4.9)), "-z" if sz > 0 else "+z", 0.0, BASE, 3.4, run=.34, rise=.17)
    A(f"{nm} porch steps", fl)

# ======================================================================================================== inside
ICO = ru.marble_iconostasis(A, "iconostasis", (r4(X1 - WT - .6), BASE, 0.0, -Q), 15.0, bays=3, door_w=2.8, col_h=4.0,
                            about="the low ICONOSTASIS of Italian marble before the apse: three arched bays each side of the "
                                  "Royal Door on jasper colonnettes, icons on gold, the door raised under its kokoshnik")
# the canopy over the spot: jasper columns, a tent, the cross
CX = r4(XB - 1.0)
A("canopy columns", {"type": "column", "radius": .26, "height": 4.6, "sides": 12, "inside": True,
                     "at": [[r4(CX + sx * 1.55), BASE, r4(sz * 1.55), 0] for sx in (-1, 1) for sz in (-1, 1)]},
  about="the CANOPY over the spot where the Tsar fell: four columns of Altai jasper")
A("canopy entablature", {"type": "box", "width": 3.8, "length": 3.8, "height": .7, "inside": True, "at": [[CX, r4(BASE + 4.6), 0, 0]]})
ru.kokoshniki(A, "canopy kokoshniki", ru.ring_places(CX, 0, BASE + 5.3, 3.8 / math.sqrt(2), 4, out=-.05), 3.2, 1.8, depth=.4, kind="keel", rim=.12, panel=False, n=8)
A("canopy tent", {"type": "dome", "radius": 2.0, "thickness": 0, "sides": 8, "head": {"profile": "trigonal", "rise": 3.4}, "inside": True,
                  "at": [[CX, r4(BASE + 5.3), 0, 0]]})
ru.onion(A, "canopy onion", [[CX, r4(BASE + 5.3 + tent_y_at(2.0, 3.4, .32) - .1), 0, -Q]], .42, .28, .5, bulge=1.35, sides=12, seg=8, drum_sides=0, hoods=False, cross=.9)
A("old roadway", {"type": "box", "width": 3.0, "length": 3.0, "height": .12, "walked": True, "inside": True, "at": [[CX, BASE, 0, 0]]},
  about="under it, the cobbles of the old roadway and a piece of the embankment's railing, kept")
A("old railing", {"type": "bars", "w": .05, "h": .05, "kind": "moulding", "caps": False, "inside": True,
                  "lines": rail_lines([[r4(CX - 1.2), 1.2], [r4(CX + 1.2), 1.2]], BASE + .12, h=.9, posts=.6)})

D.first(["embankment", "west embankment", "canal water", "plinth"])
ABOUT = ("THE CHURCH OF THE SAVIOUR ON SPILLED BLOOD, St Petersburg (Alfred Parland, 1883-1907, Russian Revival; x east, z south) on its "
         "OSM plan by the Griboyedov Canal, the embankment carried out round it: the red-brown brick body with white-stone "
         "dressings and tiled insets, crowned with KOKOSHNIK gables framing mosaic icons; over the crossing the OCTAGON and the TENT "
         "with its dormers to 81 m and its small enamelled onion; round it the FOUR ONIONS, each its own enamel (NW stripes, NE "
         "crosses, SW chevrons, SE faceted lozenges); the three gilded apse onions in the east; at the west, over the canal and the spot "
         "where Alexander II was mortally wounded, the BELL TOWER (62.5 m) -- the Crucifixion mosaic, the band of the 144 coats of arms, "
         "the eight arches of the belfry, the gilded onion; tented PORCHES at the entrances. Inside, every wall, pier and vault in "
         "mosaic; the CANOPY of jasper over the spot, the marble ICONOSTASIS. Plan: " + ATTRIBUTION + " (OpenStreetMap contributors). "
         "(code/tools/archgen/spilled_blood.py, russian.py)")
D.write("assets/architecture/spilled-blood.json", name="Church of the Saviour on Spilled Blood", about=ABOUT, params={"detail": 4}, era="1907-today", region="Russia")

# ======================================================================================================== the finish
import fnmatch
def pk(*globs):
    """the parts these names or globs ("*cross*") name -- a rule names parts exactly (finish.js partNames)"""
    out = []
    for g in globs:
        out += [n for n in D.parts if fnmatch.fnmatchcase(n, g) and n not in out] if any(c in g for c in "*?[") else [g]
    return out
BLUE, WHITE, GREEN, GOLD, EMER, OCHRE = "#2a55a0", "#efeadf", "#2e8a57", "#d8b343", "#1f7a63", "#d79a3a"
TENT_PAL = ["#f3eedf", "#3f9a5c", "#e8b520", "#1f6a3e", "#a8862a"]   # the enamel: white and emerald lozenges, gold at the crossings
BRICK = ["#cdbfac", "#8a3a27", "#70301f", "#9c4630"]                # deep red-brown brick, pale joints
DADO = (BASE + 2.5)
rules = [
    {"parts": ["canal water"], "color": "#3e5a5c", "accent": "#36504f", "pat": "plaster", "_about": "the canal's dark water"},
    {"parts": "kind:glass", "pattern": "glass/quarries"},
    {"parts": ["canal railings", "garden railing", "old railing"], "color": "#1d1f1e", "accent": "#2a2c2a", "pat": "plaster", "_about": "the cast iron, black"},
    {"parts": ["embankment", "west embankment"], "surface": "wall", "pattern": "stone/ashlar", "palette": "granite-rose", "_about": "the canal walls, rose granite"},
    {"parts": ["embankment", "west embankment"], "pattern": "floors/flagstones", "palette": "granite", "_about": "the embankment's granite paving"},
    {"parts": ["plinth", "old roadway"], "surface": "floor", "side": "in", "pattern": "floors/cosmati", "palette": "florence", "scale": 1.6,
     "_about": "the church's floor: coloured Italian marbles in patterned panels"},
    {"parts": ["canal parapet", "garden railing posts", "plinth", "granite boards"], "pattern": "stone/ashlar", "palette": "granite-red"},
    # the domes: big bold patterns, saturated, each its own -- they must read from across the canal
    {"parts": ["lantern onion"], "pattern": "roofs/onion spiral", "palette": ["#1f4fb0", "#f4f1e8", "#1f9a4a", GOLD], "scale": 1.3,
     "_about": "the tent's onion: white, green and blue wound round it"},
    {"parts": ["northwest onion"], "pattern": "roofs/onion stripes", "palette": ["#1f4fb0", "#f4f1e8", "#1f9a4a", "#e8b520"], "scale": 2.4,
     "_about": "the north-west onion: blue and green stripes from foot to tip"},
    {"parts": ["northeast onion"], "pattern": "roofs/onion diamonds", "palette": ["#e8b520", "#1a3f96", "#1a3f96", "#f4f1e8"], "scale": 6.0,
     "_about": "the north-east onion: gold crosses on deep blue"},
    {"parts": ["southwest onion"], "pattern": "roofs/glazed chevrons", "palette": ["#f4f1e8", "#1f4fb0", "#1f9a4a", "#14306e", "#e8b520"], "scale": 3.0,
     "_about": "the south-west onion: blue, green and white in diagonal chevrons"},
    {"parts": ["southeast onion"], "pattern": "roofs/glazed diamonds", "palette": ["#f4f1e8", "#1f9a4a", "#e8b520", "#1f4fb0", "#14306e"], "scale": 7.0,
     "_about": "the south-east onion, faceted like a jewel: white and green squares, gold lozenges"},
    {"parts": ["bell tower onion onion", "apse onion onion", "side apse onion onion", "canopy onion onion", "north porch onion onion", "south porch onion onion"],
     "pattern": "roofs/gold leaf", "_about": "the gilded onions"},
    {"parts": pk("*cross*") + ICO["gold"], "pattern": "roofs/gold leaf", "_about": "the gilt crosses"},
    {"parts": pk("*neck", "* cornice"), "pattern": "roofs/gold leaf"},
    {"parts": ["tent"], "pattern": "roofs/glazed diamonds", "palette": TENT_PAL, "scale": 2.6, "_about": "the tent's enamelled tiles: a lattice of white, emerald and gold"},
    {"parts": ["tent ribs", "tent foot"], "pattern": "roofs/gold leaf", "_about": "its gilt arrises"},
    {"parts": pk("tent dormer*"), "surface": "roof", "pattern": "roofs/gold leaf"},
    {"parts": pk("tent dormer*"), "color": "#e9e2d0", "accent": "#c4453a", "pat": "ashlar", "_about": "the dormers: white stone, red frames"},
    {"parts": ["north porch tent", "south porch tent"], "pattern": "roofs/glazed diamonds", "palette": TENT_PAL, "scale": 2.5, "_about": "the porches' tents, enamelled like the great one"},
    # the iconostasis: white marble, jasper colonnettes, icons on gold
    {"parts": ICO["columns"], "color": "#7a4a3a", "accent": "#4f6a4a", "pat": "marble", "_about": "the colonnettes of jasper"},
    {"parts": ICO["icons"], "pattern": "mosaic/wall pantocrator", "scale": 1.6, "_about": "its icons, on gold"},
    {"parts": ICO["tympana"], "pattern": "mosaic/gold ground"},
    {"parts": ICO["marble"], "pattern": "stone/ashlar fine", "palette": "carrara", "_about": "the iconostasis' white Italian marble"},
    # the kokoshniki: their hoods sheet metal, their rims white stone, their panels mosaic
    {"parts": pk("*kokoshnik*", "* hoods", "crucifixion", "tent dormer gables*", "apse zakomary"), "surface": "roof", "pattern": "roofs/sheet metal", "palette": "copper", "_about": "the kokoshniki's green metal hoods"},
    {"parts": pk("*rims"), "pattern": "stone/ashlar fine", "palette": "limestone", "_about": "their white-stone mouldings"},
    {"parts": ["crucifixion panels"], "pattern": "mosaic/wall deesis", "scale": 3, "_about": "the Crucifixion, in mosaic"},
    {"parts": ["front kokoshnik panels", "wall kokoshniki 1 panels", "wall kokoshniki 2 panels"], "pattern": "mosaic/wall pantocrator", "scale": 5, "_about": "the mosaic icons in the gables"},
    {"parts": pk("*panels"), "pattern": "mosaic/wall arcade", "scale": 1.6, "_about": "saints under arches, in mosaic"},
    {"parts": ["arms band"], "pattern": "mosaic/gold ground", "_about": "the coats of arms' gold ground"},
    {"parts": ["arms gules"], "color": "#b3322a", "accent": "#d8b343", "pat": "plaster"},
    {"parts": ["arms azure"], "color": "#2a55a0", "accent": "#d8b343", "pat": "plaster"},
    {"parts": ["arms or"], "color": "#d8b343", "accent": "#1d1f1e", "pat": "plaster"},
    {"parts": ["arms vert"], "color": "#2e8a57", "accent": "#efeadf", "pat": "plaster"},
    {"parts": ["arms argent"], "color": "#efeadf", "accent": "#b3322a", "pat": "plaster"},
    {"parts": ["arms charges gold"], "pattern": "roofs/gold leaf"},
    {"parts": ["arms charges black"], "color": "#1d1f1e", "accent": "#3a3a3a", "pat": "plaster"},
    {"parts": ["tile bands", "cornice tile bands", "east tile bands"], "pattern": "roofs/glazed diamonds", "palette": ["#1f8a63", "#e0a03a", "#1f4fb0", "#f4f1e8", "#0f4a37"],
     "scale": 2.0, "_about": "the glazed tile bands: emerald, ochre, blue"},
    {"parts": pk("lesenes", "belfry columns", "*drum lid", "* base"), "pattern": "stone/ashlar fine", "palette": "limestone", "_about": "white stone"},
    {"parts": "kind:moulding", "pattern": "stone/ashlar fine", "palette": "limestone", "_about": "the white-stone courses and the heavy window surrounds (nalichniki)"},
    {"parts": ["crucifixion hood", "bell tower roof"], "pattern": "roofs/sheet metal", "palette": "copper"},
    # inside
    {"parts": ["canopy columns"], "color": "#5f7a5a", "accent": "#3f5a46", "pat": "marble", "_about": "the canopy's jasper"},
    {"parts": ["canopy entablature", "canopy kokoshniki"], "color": "#c9b48a", "accent": "#5f7a5a", "pat": "marble"},
    {"parts": ["canopy tent"], "pattern": "roofs/gold leaf"},
    {"parts": ["great bell", "small bells"], "color": "#8a6a3a", "accent": "#5a4426", "pat": "plaster", "_about": "the bells' bronze"},
    {"parts": ["bell beam"], "color": "#5a4632", "accent": "#3f3122", "pat": "plaster"},
    {"parts": ["bell tower", "belfry columns"], "side": "in", "pattern": "stone/brick", "palette": BRICK, "_about": "the belfry inside: bare brick"},
    {"parts": ["pantocrator medallion"], "fit": [r4(XC - MED_R), -MED_R, r4(XC + MED_R), MED_R], "pattern": "mosaic/wall pantocrator", "scale": r4(2 * MED_R / 1.5),
     "_about": "the PANTOCRATOR in his medallion over the crossing"},
    {"parts": ["medallion rim"], "color": "#1a3f96", "accent": "#b3322a", "pat": "plaster"},
    {"parts": ["crossing dome"], "side": "in", "pattern": "mosaic/gold ground"},
    {"parts": ["octagon"], "side": "in", "surface": "wall", "pattern": "mosaic/wall arcade", "scale": 2.4, "_about": "the band of prophets round the drum"},
    {"parts": ["north vault", "south vault", "east vault", "west vault", "pendentives", "great arches", "deck", "west deck"], "side": "in",
     "pattern": "mosaic/wall roundels", "scale": 2.0, "_about": "the vaults: saints in roundels on gold"},
    {"parts": ["apse semidome", "apse ceiling"], "side": "in", "pattern": "mosaic/wall deesis", "scale": 3, "_about": "the apse: Christ in glory"},
    {"parts": ["apse semidome", "side apse semidomes"], "side": "out", "pattern": "roofs/sheet metal", "palette": "copper"},
    {"parts": ["apse ceiling", "deck", "west deck"], "surface": ["floor", "roof"], "side": "out", "pattern": "roofs/sheet metal", "palette": "copper",
     "_about": "the flat roofs between the towers, sheet metal"},
    {"surface": "floor", "side": "in", "pattern": "floors/cosmati", "palette": "florence", "scale": 1.6},
    {"surface": "wall", "side": "in", "below": DADO, "pattern": "stone/revetment", "palette": "marble-rose", "_about": "the marble dado round the walls and piers"},
    {"parts": ["piers"], "pattern": "mosaic/wall deesis", "scale": 2.0, "_about": "the piers, saints in mosaic"},
    {"surface": "wall", "side": "in", "pattern": "mosaic/wall arcade", "scale": 2.4, "_about": "inside, every wall in mosaic on gold (7,065 m2)"},
    {"surface": "ceiling", "side": "in", "pattern": "mosaic/gold scales"},
    {"parts": ["deck"], "surface": "roof", "pattern": "roofs/sheet metal", "palette": "copper"},
    {"surface": "roof", "pattern": "roofs/sheet metal", "palette": "copper", "_about": "the green metal roofs"},
    {"pattern": "stone/brick", "palette": BRICK, "_about": "the deep red-brown brick"}]
write_json("assets/finishes/spilled-blood.json", {"name": "Church of the Saviour on Spilled Blood", "building": "architecture/spilled-blood",
           "_about": "Spilled Blood (written by code/tools/archgen/spilled_blood.py): red-brown brick with white-stone dressings and glazed insets, the enamelled onions each its own pattern, the gilded onions and crosses, the tent's enamel lattice, mosaic icons in the kokoshniki and the coats of arms on the bell tower, mosaic over every surface inside, the granite embankment and the canal.",
           "stone": {"color": "#9a4a36", "accent": "#e8e0d0", "pat": "brick"}, "rules": rules})

p = os.path.join(ROOT, "assets", "index.json")
lock = open("/home/martin/store/apps/multiverse/temp/index.lock", "w"); fcntl.flock(lock, fcntl.LOCK_EX)
try:
    idx = json.loads(open(p).read()); changed = False
    cats = {c["name"]: c for c in idx["categories"]}
    for cat, path in (("Architecture", "architecture/spilled-blood"), ("Finishes", "finishes/spilled-blood")):
        if path not in cats[cat]["paths"]: cats[cat]["paths"].append(path); changed = True
    if changed:
        with open(p, "w") as f: json.dump(idx, f, indent=2, ensure_ascii=False); f.write("\n")
finally:
    fcntl.flock(lock, fcntl.LOCK_UN)
print("spilled-blood index", "added" if changed else "unchanged")
