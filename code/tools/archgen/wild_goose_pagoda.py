# THE GIANT WILD GOOSE PAGODA (Dayan Ta), Xi'an, and the Da Ci'en Temple round it: built 652 for the sutras Xuanzang
# brought from India, rebuilt in brick 701-704 under Empress Wu with seven storeys (ten under the Tang, later seven), faced
# in brick again under the Ming. A square tower of the Tang "pavilion" kind: seven brick storeys, each smaller and lower
# than the one under it, each a hollow square of thick brick walls round a chamber; its faces divided by flat brick
# PILASTERS imitating timber columns (ten to a face, nine bays, on the two lowest storeys; eight and seven bays on the next
# two; six and five above), an architrave over them and bracket blocks on it, an arched opening in the middle bay of
# every face, and over every storey the EAVES not of timber but of brick, corbelled out course by course (a course of
# diagonal bricks, the "water-chestnut teeth", among them) and stepped back in to the foot of the next storey; on the top
# a low pyramid and the gourd-shaped finial. The four ground-floor doors are framed in stone, their lintels engraved with
# Buddhas (the west one with Amitabha preaching in a hall); in the south door's passage the two steles of Taizong's
# Preface to the Sacred Teaching and Gaozong's record. Inside, timber floors and a timber stair up round the chamber's
# walls from storey to storey to the top (248 steps today). It stands on a square brick platform 4.2 m high with its
# stair on the south.
# THE TEMPLE (Da Ci'en Si) south of it on one axis: the mountain gate, the bell (east) and drum (west) towers inside it,
# the guest and cloud-water halls, the Mahavira Hall, the Dharma Hall in front of the pagoda; north of the pagoda the
# Xuanzang Sanzang yard (the Great Bianjue Hall and its side halls); the monks' ranges round the sides. South of the gate
# the SOUTH SQUARE with the bronze statue of Xuanzang, his pilgrim's staff in his hand, looking south; north of the temple
# wall the head of the NORTH SQUARE and its fountain basins.
# Numbers: the pagoda 64.5 m to the finial's tip (64.1 in OSM's tag), its first storey 25.5 m square (published), the
# platform 48.2 x 47.8 m (OSM: the retaining wall), its south stair cut into it 4 m wide (OSM); bays by storey (zh
# Wikipedia); the storeys' heights and the taper from photographs and the elevation in Liang Sicheng's survey drawings, as
# they read; the chamber 7.2 m square (estimated). Plan of the temple and the squares: OpenStreetMap (the halls' and
# towers' outlines, the walls, the squares, the basins) -- data (c) OpenStreetMap contributors, ODbL 1.0
# (code/tools/archgen/osm/wild-goose-pagoda.json). The pieces of the pagoda: code/tools/archgen/brickpagoda.py.
# Not modelled: the pagoda's lean (1.01 m west at its worst, 1996); the murals inside; the stone tablets' carving.
#     python3 code/tools/archgen/wild_goose_pagoda.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, write_json, index_add, arch_outline, tiles, split, plant, ROUND
from stairs import top_flight
from statuary import statue, FACE_PZ
from osmplan import ATTRIBUTION
from brickpagoda import tang_storeys, square_spiral, rail_parts, simple_hall, temple_wall

D = Doc(); add = D.add
NAME = "wild-goose-pagoda"
Q = math.pi / 2
G = .15                                                     # the paving's top: everything stands on it

# ==== THE PLATFORM =======================================================================================================
PH, PX, PZ = 4.2, 24.1, 23.9                                # (OSM: the retaining wall 48.2 x 47.8)
SW, SZ = 2.0, 17.2                                          # the stair's notch: 4 m wide, cut 6.7 m in from the south edge
add("pagoda platform", {"type": "prism", "plan": {"points": [[-PX, -PZ], [PX, -PZ], [PX, PZ], [SW, PZ], [SW, SZ], [-SW, SZ], [-SW, PZ], [-PX, PZ]]},
                 "height": PH, "walked": True, "at": [[0, G, 0, 0]], "courses": [{"y": r4(PH - .35), "h": .35, "out": .12, "profile": "band"}]},
    about="THE PLATFORM: square, of brick, 4.2 m high (48.2 by 47.8 m on OSM's outline), the stair cut into its south side")
st, _ = top_flight(0.0, SZ, "-z", G, G + PH, 2 * SW, run=.29, rise=.19)
add("pagoda platform stair", st, about="the stair up into the platform from the south, between its brick cheeks")

# ==== THE PAGODA =========================================================================================================
C = 7.2                                                     # the chamber
EAVE = [(.10, .14), (.10, .22), (.36, .14), (.50, .14), (.64, .16), (.78, .18)]   # the corbelled eave (out, course height)
WS = [25.5, 23.5, 21.6, 19.8, 18.1, 16.5, 15.0]
HS = [10.1, 7.0, 6.6, 6.3, 6.0, 5.6, 5.1]                 # (the first storey ~1.45 times the second)
BAYS = [9, 9, 7, 7, 5, 5, 5]
def opening(k):
    if k == 0: return {"at": 0, "width": 2.8, "sill": 0, "springing": 3.2, "head": ROUND, "glass": False}
    w = 1.9 if k < 4 else 1.6
    return {"at": 0, "width": w, "sill": .45, "springing": r4(.45 + 2.1), "head": ROUND, "glass": False}
S = [{"w": w, "h": h, "bays": b, "openings": [opening(k)]} for k, (w, h, b) in enumerate(zip(WS, HS, BAYS))]
Y0 = G + PH
P = tang_storeys(add, "pagoda", S, Y0, C, EAVE, teeth=(1, .55, .26), pw=.55, proj=.13, arch=(.18, .06), block=(.5, .16, .16), about=(
    "THE PAGODA'S STOREYS: seven hollow squares of brick, each smaller and lower than the one under it (25.5 m to 15 m), "
    "the walls round a chamber 7.2 m square, an arched opening in the middle of every face (the four doors of the first storey, "
    "the windows above); the brick trim is each storey's courses: the steps back in at its foot, the architrave, the corbelled eave"))
FL, TOP = P["floors"], P["top"]
# the windows read dark from outside: a dark shutter deep in each upper opening (1.1 m in from the face) -- the chamber's
# dim inside, as it is seen through them
for k in range(1, len(S)):
    o = opening(k); w = WS[k]; ow = o["width"]
    prof = arch_outline(ow - .02, o["springing"] - o["sill"] + ow / 2 - .01)
    add(f"pagoda window shutters {k + 1}", {"type": "sweep", "profile": prof, "path": [[0, 0, -.04], [0, 0, .04]],
                                            "at": [[r4((w / 2 - 1.1) * math.sin(f * Q)), r4(FL[k] + o["sill"]), r4((w / 2 - 1.1) * math.cos(f * Q)), r4(f * Q)] for f in range(4)]},
        about="the windows' timber shutters, dark, deep in the thick walls" if k == 1 else None)

# the ground floor's doors: the stone frames in the passages, the lintels engraved (the tympana), the west door shut
R0 = 1.4                                                    # (the arch's half width)
TH = 3.2                                                    # its springing
def half_disc(r, n=12):
    return [[r4(r * math.cos(math.pi * k / n)), r4(r * math.sin(math.pi * k / n))] for k in range(n + 1)]
fr = []
for f in range(4):
    yaw = f * Q; c, s = math.cos(yaw), math.sin(yaw)
    dpt = WS[0] / 2 - 1.1                                   # (1.1 m into the passage)
    fr.append((yaw, c, s, dpt))
add("door tympana", {"type": "sweep", "profile": half_disc(R0), "path": [[0, 0, -.15], [0, 0, .15]],
                     "at": [[r4(dpt * s), r4(Y0 + TH), r4(dpt * c), r4(yaw)] for yaw, c, s, dpt in fr]},
    about="the ground floor's doors framed in stone: the half-round lintels (tympana) engraved with Buddhas -- the west one with Amitabha preaching in his hall")
add("door lintels", {"type": "box", "width": 2.8, "length": .32, "height": .36, "at": [[r4(dpt * s), r4(Y0 + TH - .36), r4(dpt * c), r4(yaw)] for yaw, c, s, dpt in fr]})
add("door jambs", {"type": "box", "width": .36, "length": .32, "height": r4(TH - .36),
                   "at": [[r4(dpt * s + sx * 1.22 * c), r4(Y0), r4(dpt * c - sx * 1.22 * s), r4(yaw)] for yaw, c, s, dpt in fr for sx in (-1, 1)]})
add("door sills", {"type": "box", "width": 2.08, "length": .32, "height": .12, "at": [[r4(dpt * s), r4(Y0), r4(dpt * c), r4(yaw)] for yaw, c, s, dpt in fr]})
# (the west door is shut at the chamber's end of its passage: the stair passes in front of it inside)
add("west door leaves", {"type": "sweep", "profile": arch_outline(2.8, TH + R0), "path": [[0, 0, -.06], [0, 0, .06]],
                         "at": [[r4(-C / 2 - .25), r4(Y0), 0, r4(-Q)]]}, about="the west door shut with its timber leaves, at the passage's inner end")
# the two steles in the south door's passage, against its sides
add("steles", {"type": "box", "width": .9, "length": .28, "height": 2.6, "at": [[r4(sx * 1.25), r4(Y0), r4(WS[0] / 2 - 4.0), r4(sx * Q)] for sx in (-1, 1)]},
    about="the two steles in the south door's passage: Taizong's Preface to the Sacred Teaching, Gaozong's record (Chu Suiliang's hand)")
add("stele caps", {"type": "box", "width": 1.0, "length": .34, "height": .4, "at": [[r4(sx * 1.24), r4(Y0 + 2.6), r4(WS[0] / 2 - 4.0), r4(sx * Q)] for sx in (-1, 1)]})

# the floors and the stair: a timber stair round the chamber's walls, one turn and more a storey
STW = 1.0
start = (0, 0.0)                                            # (up the west wall from the south-west corner)
flights, landings, wells = [], [], []
for k in range(len(FL) - 1):
    y0, y1 = FL[k], FL[k + 1]
    sp = square_spiral(C / 2, STW, start, y0, y1, rise=.19, run=.27)
    flights += [(k, f) for f in sp["flights"]]
    landings += sp["landings"]
    wells.append((k + 1, sp["well"], sp["rails"]))
    i, u = sp["arrive"]
    L = C - 2 * STW
    # (the next flight starts a step's walk on: on along the lane, or round the corner a little way -- room to step off
    #  the arrival into the chamber before it)
    start = (i, u + 1.2) if u + 1.2 + 6 * .27 < L else ((i + 1) % 4, 1.2)
for j, (k, (pl, n, run, rise)) in enumerate(flights):
    add(f"pagoda stair {j + 1}", {"type": "flight", "width": STW, "run": run, "steps": n, "top": r4(n * rise), "landing": 0, "railing": {"type": "balusters"},
                                  "at": [pl]}, about="THE STAIR: timber flights up round the chamber's walls, storey to storey, to the top floor" if j == 0 else None)
lg = {}
for x0, z0, x1, z1, y in landings:
    lg.setdefault((r4(x1 - x0), r4(z1 - z0)), []).append([r4((x0 + x1) / 2), r4(y - .22), r4((z0 + z1) / 2), 0])
for j, ((w, l), pl) in enumerate(sorted(lg.items())):
    add(f"pagoda stair landings {j + 1}", {"type": "box", "width": w, "length": l, "height": .22, "at": pl},
        about="the stair's landings in the corners" if j == 0 else None)
for k, well, rails in wells:
    y = FL[k]
    rects = tiles(-C / 2 - .1, -C / 2 - .1, C / 2 + .1, C / 2 + .1, [w for w in well])
    D.slabs(f"pagoda floor {k + 1}", rects, r4(y - .25), h=.25, about="the timber floors, one a storey, the stair's well open in each" if k == 1 else None)
    rail_parts(add, f"pagoda well rail {k + 1}", rails, y, h=1.0, about="the balustrade round the stair's well" if k == 1 else None)

# the top: the low pyramid, the finial
TW = WS[-1] + 2 * EAVE[-1][0]
# (the top: not a tiled roof but the brick stepped in once more, course over course, to a low pyramid -- the corbelled
#  "roof" of a Tang brick pagoda -- and the finial on its flat crown)
NTOP, TOPH, TOPW = 11, .26, 3.0
tops = {}
for k in range(NTOP):
    w = TW - .1 - (TW - .1 - TOPW) * k / (NTOP - 1)
    tops[k] = (r4(w), r4(TOP + k * TOPH))
for k, (w, y) in tops.items():
    add(f"pagoda top step {k + 1}", {"type": "box", "width": w, "length": w, "height": TOPH, "flatRoof": True, "at": [[0, y, 0, 0]]},
        about="the top: the brick stepped in course over course to a low pyramid over the seventh storey (the top storey's ceiling under it)" if k == 0 else None)
rise = NTOP * TOPH
yb = TOP + rise
add("finial base", {"type": "column", "radius": 1.05, "height": .7, "sides": 12, "at": [[0, r4(yb), 0, 0]]},
    about="THE FINIAL: a lotus base and the gourd-shaped spire (baoping, a bottle-gourd jewel) on its mast")
add("finial lotus", {"type": "loft", "axis": "y", "sides": 16, "at": [[0, r4(yb + .7), 0, 0]],
                     "sections": [{"s": 0, "a": .7, "b": .7}, {"s": .25, "a": 1.05, "b": 1.05}, {"s": .45, "a": 1.15, "b": 1.15}, {"s": .55, "a": .45, "b": .45}]})
yg = yb + 1.25
FT = 64.5                                                   # (the tip, from the ground)
GH = FT - yg
add("finial gourd", {"type": "loft", "axis": "y", "sides": 16, "at": [[0, r4(yg), 0, 0]],
                     "sections": [{"s": 0, "a": .3, "b": .3}, {"s": r4(GH * .08), "a": .62, "b": .62}, {"s": r4(GH * .2), "a": .9, "b": .9}, {"s": r4(GH * .33), "a": .78, "b": .78},
                                  {"s": r4(GH * .45), "a": .32, "b": .32}, {"s": r4(GH * .55), "a": .55, "b": .55}, {"s": r4(GH * .66), "a": .6, "b": .6}, {"s": r4(GH * .76), "a": .38, "b": .38},
                                  {"s": r4(GH * .84), "a": .12, "b": .12}, {"s": r4(GH), "a": .02, "b": .02}]})

# ==== THE TEMPLE =========================================================================================================
# (OSM's outlines, in the pagoda's frame: x east, z south, metres)
HALL = {"colR": .3, "t": .35, "archH": .6, "sill": .9, "backSill": .9, "backSteps": 0, "s": .7, "roofForm": "gablet", "pitch": 32, "hipH": .5,
        "over": 2.0, "lo": .35, "hi": 1.3, "upturn": .7, "flare": .5}
def axis_hall(name, cx, cz, Lo, Do, nx, nz, H, platOut, plat, yaw=0.0, about=None, **kw):
    """a `chinese-hall` on OSM's outline Lo x Do (its platform)"""
    L, Dd = Lo - 2 * platOut, Do - 2 * platOut
    p = {**HALL, "nx": nx, "bw": r4(L / nx), "nz": nz, "bd": r4(Dd / nz), "H": H, "platOut": platOut, "plat": plat, **kw}
    D.comp(name, "components/chinese-hall", p, [[r4(cx), G, r4(cz), r4(yaw)]], about=about)
axis_hall("dharma hall", 0, 39.95, 25.4, 16.7, 5, 3, 5.6, 1.6, 1.0, backSill=0, backSteps=1,
          about="THE DHARMA HALL (Fatang) in front of the pagoda, five bays, where the sutras were expounded -- walked through to the pagoda")
axis_hall("mahavira hall", 0, 70.4, 22.8, 15.2, 5, 3, 5.8, 1.6, 1.2, backSill=0, backSteps=1, over=2.2,
          about="THE MAHAVIRA HALL (Daxiong Baodian), the temple's main hall: the Three Buddhas inside")
axis_hall("mountain gate", 0, 187.15, 14.6, 9.7, 3, 2, 5.0, 1.0, .8, backSill=0, backSteps=1, s=.6,
          about="THE MOUNTAIN GATE (Shanmen), the temple's front gate in its south wall, walked through")
axis_hall("guest hall", 23.35, 123.45, 17.3, 10.7, 3, 2, 4.8, 1.2, .6, yaw=-Q, about="the guest hall (Ketang), east of the axis")
axis_hall("cloud water hall", -23.3, 123.45, 17.3, 10.6, 3, 2, 4.8, 1.2, .6, yaw=Q, about="the cloud-water hall (Yunshui Tang) for wandering monks, west of the axis")
# the bell and drum towers: a brick ground storey with its arched doors, a timber upper storey, a hip-and-gable top
TB, TS = 4.7, 3.8
for sx, nm, door in ((1, "bell tower", "w"), (-1, "drum tower", "e")):
    x = sx * 13.1
    add(f"{nm} platform", {"type": "box", "width": 5.9, "length": 5.9, "height": .5, "walked": True, "at": [[r4(x), G, 150.5, 0]]})
    st, _ = top_flight(r4(x - sx * 2.95), 150.5, "+x" if sx > 0 else "-x", G, G + .5, 1.8, run=.3, rise=.17)
    add(f"{nm} steps", st)
    add(nm, {"type": "tiered", "storeys": [{"w": TB, "l": TB, "h": 4.0, "windows": False, "rail": {"out": .45, "h": .8, "every": 1.1}},
                                           {"w": TS, "l": TS, "h": 3.4, "windows": {"every": 1.9, "width": 1.2, "end": .7, "sill": .7, "springing": 2.4, "head": {"profile": "flat"}}}],
             "wall": {"t": .5}, "roof": {"pitch": 26, "overhang": 1.2, "lo": .4, "hi": 1.0, "upturn": .45, "flare": .4},
             "top": {"form": "gablet", "pitch": 34, "overhang": 1.4, "hipH": .5, "lo": .32, "hi": 1.2, "upturn": .6, "flare": .5},
             "brackets": {"s": .42, "every": 1.3}, "floors": False, "door": [{"side": door, "width": 1.6, "height": 2.8}],
             "at": [[r4(x), r4(G + .5), 150.5, 0]],
             "_about": ("THE BELL TOWER (east): the morning bell" if sx > 0 else "THE DRUM TOWER (west): the evening drum") + " -- inside the gate, a brick ground storey, a timber upper one with its railing"})
# the lesser halls round the courts (OSM outlines: centre, length along the front, depth, which way the front faces)
LESSER = [
    ("east monks range", 75.55, 47.45, 39.5, 10.9, "w"), ("west monks range", -72.5, 105.95, 44.1, 9.2, "e"),
    ("abbot's yard", -66.75, 39.55, 18.5, 19.5, "e"), ("refectory", -62.0, 73.85, 12.7, 16.0, "e"),
    ("west range", -54.05, 97.15, 27.1, 8.7, "e"), ("east range", 76.85, 78.2, 22.4, 9.1, "w"),
    ("pagoda keepers' house", 76.55, 102.9, 27.4, 10.7, "w"), ("east court hall", 64.75, 126.9, 30.7, 12.8, "s"),
    ("wenbao pavilion", 64.7, 152.9, 32.2, 14.0, "w"), ("west court north", -62.05, 137.15, 30.9, 11.3, "s"),
    ("west court south", -62.05, 164.75, 30.9, 11.3, "n"), ("west gate range", -45.55, 186.25, 37.3, 6.9, "n"),
    ("east gate range", 45.55, 186.25, 37.3, 6.9, "n"),
    # the Xuanzang Sanzang yard, north of the pagoda (2007)
    ("great bianjue hall", 0.0, -99.25, 28.5, 22.1, "s"), ("guangming hall", -32.65, -103.2, 23.7, 20.4, "s"),
    ("bore hall", 32.7, -103.2, 23.7, 20.4, "s"), ("ci'en library", -49.8, -81.95, 39.9, 12.4, "e"),
    ("wenhui hall", 49.85, -81.95, 39.9, 12.5, "w"), ("sanzang west range", -13.9, -65.85, 21.1, 12.2, "e"),
    ("sanzang east range", 13.95, -65.85, 21.1, 12.1, "w"), ("sanzang west hall", -32.65, -60.75, 21.8, 14.9, "s"),
    ("sanzang east hall", 32.7, -60.75, 21.8, 14.9, "s"), ("sanzang gate", 0.0, -56.8, 15.7, 11.2, "s"),
]
for j, (nm, cx, cz, Lf, Df, fr_) in enumerate(LESSER):
    big = Lf * Df > 400
    simple_hall(add, nm, cx, cz, Lf - 1.8, Df - 1.8, G, fr_, H=5.6 if big else 4.4, pitch=30, over=1.6 if big else 1.2,
                about=("the lesser halls round the courts, on OSM's outlines: the monks' ranges, the abbot's yard, the refectory, the library and "
                       "the halls of the Xuanzang Sanzang yard north of the pagoda -- simple, without their brackets") if j == 0 else None)
# the temple's wall, on OSM's line (straightened), the mountain gate in it on the south
WALL = [((-7.3, 189.0), (-78.4, 189.0)), ((-78.4, 189.0), (-81.4, -78.0)), ((-81.4, -78.0), (-63.3, -122.5)), ((-63.3, -122.5), (63.7, -122.5)),
        ((63.7, -122.5), (79.0, -110.0)), ((79.0, -110.0), (83.4, 170.5)), ((83.4, 170.5), (84.0, 189.0)), ((84.0, 189.0), (7.3, 189.0))]
for j, (a, b) in enumerate(WALL):
    temple_wall(add, f"temple wall {j + 1}", a, b, G, about="the temple's wall, red-plastered under its grey tile coping, on OSM's line" if j == 0 else None)

# ==== THE GROUND: the courts, the street, the squares =====================================================================
X0, X1, ZN, ZS = -92.0, 92.0, -190.0, 318.0
BASINS = [(-54.0, -178.4, 53.3, -158.6), (-49.3, -161.0, 48.7, -153.5)]
pave = split(tiles(X0, ZN, X1, ZS, []), 24.0)
D.slabs("paving", pave, 0.0, h=G, about="the paving: the temple's courts, the street before its gate, the South Square, the head of the North Square", walked=True)
for j, (x0, z0, x1, z1) in enumerate(BASINS):
    w, l = x1 - x0, z1 - z0
    add(f"basin {j + 1} rim", {"type": "enclosure", "plan": {"rect": [r4(w), r4(l)]}, "thickness": .5, "height": .45, "glass": False, "openings": [],
                               "at": [[r4((x0 + x1) / 2), G, r4((z0 + z1) / 2), 0]]},
        about="the North Square's fountain basins nearest the temple (the musical fountain steps down north from here)" if j == 0 else None)
    add(f"basin {j + 1} water", {"type": "box", "width": r4(w - 1.0), "length": r4(l - 1.0), "height": .05, "at": [[r4((x0 + x1) / 2), r4(G + .25), r4((z0 + z1) / 2), 0]]})
# the statue of Xuanzang in the South Square, on its pedestal, looking south down the square
XZ = 262.0
add("xuanzang plinth", {"type": "box", "width": 7.0, "length": 7.0, "height": .45, "walked": True, "at": [[0, G, XZ, 0]]},
    about="THE STATUE OF XUANZANG (2001) in the South Square: bronze, the pilgrim monk with his staff, on a granite pedestal")
add("xuanzang pedestal", {"type": "box", "width": 3.2, "length": 3.2, "height": 3.4, "at": [[0, r4(G + .45), XZ, 0]],
                          "courses": [{"y": 0, "h": .4, "out": .18, "profile": "plinth"}, {"y": 3.0, "h": .4, "out": .2, "profile": "cornice"}]})
# (a low bronze base under the feet, the figure set into it: its soles on it)
add("xuanzang base", {"type": "loft", "axis": "y", "sides": 16, "at": [[0, r4(G + 3.85), XZ, 0]],
                      "sections": [{"s": 0, "a": 1.15, "b": .95}, {"s": .22, "a": 1.12, "b": .92}, {"s": .32, "a": 1.0, "b": .8}]})
add("xuanzang", statue((0, G + 3.85 + .1, XZ), kind="man", pose="spear bearer", style="chinese", stone="bronze", scale=3.0, seed=7, face=FACE_PZ,
                       outfit={"hair": "shaved", "hat": "none", "beard": "none"}, hold={"L": "items/tools/khakkhara"}))
# trees: pines in the courts, round the platform, along the squares
PINES = [(sx * x, G, z) for sx in (-1, 1) for x, z in ((34, -30), (34, 0), (34, 30), (20, 95), (20, 105), (36, 140), (36, 165), (20, 165), (42, 70), (42, 20), (50, -10), (22, -40))]
PINES += [(sx * x, G, z) for sx in (-1, 1) for x, z in ((40, 230), (40, 300), (70, 300), (30, -140), (60, -140))]
plant(D, "pine", PINES, about="the pines of the courts and the squares")

# ==== WRITE ==============================================================================================================
D.first(["paving"] + [n for n in D.build if n.startswith("paving ")] + ["pagoda platform", "pagoda platform stair"])
D.build.sort(key=lambda n: 0 if n.startswith("paving") else 1)       # (stable: the paving first)
D.write(f"assets/architecture/{NAME}.json", "Giant Wild Goose Pagoda",
        "THE GIANT WILD GOOSE PAGODA (Dayan Ta), Xi'an (652; rebuilt 701-704, refaced under the Ming), and the Da Ci'en Temple: seven "
        "square brick storeys diminishing as they rise, each a hollow square round a chamber, its faces divided by flat pilasters into "
        "bays (nine, seven, five) under an architrave and bracket blocks, an arched opening in the middle of every face, the eaves of "
        "corbelled brick with their diagonal teeth stepped back to the storey above, the low pyramid and the gourd finial, %.1f m from the "
        "ground; the platform with its south stair; the stone-framed doors with their engraved lintels; inside, timber floors and the "
        "stair to the top. South on the axis the Dharma Hall, the Mahavira Hall, the guest and cloud-water halls, the bell and drum "
        "towers and the mountain gate; the lesser halls round the courts; the Xuanzang Sanzang yard north; the South Square with "
        "Xuanzang's statue and the head of the North Square. Plan: OpenStreetMap, %s. (code/tools/archgen/wild_goose_pagoda.py, "
        "code/tools/archgen/brickpagoda.py)" % (FT, ATTRIBUTION), era="652-1600", region="China")
WALLS = [n for n in D.build if n.startswith("temple wall") and not n.endswith("coping")]
LH = [n for n in D.build if any(n.startswith(h[0]) for h in LESSER)]
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Giant Wild Goose Pagoda", "building": f"architecture/{NAME}",
    "_about": "The Wild Goose Pagoda (code/tools/archgen/wild_goose_pagoda.py): grey-buff Tang and Ming brick, the doors framed in grey stone, "
              "the finial bronze, the timber stair and floors; the temple's red walls and columns under grey tile, its grey brick courts, "
              "the squares' granite.",
    "stone": {"color": "#a39a86", "accent": "#857d6c", "pat": "brick"},
    "rules": [
        {"parts": ["pine crowns"], "color": "#34552f", "accent": "#263f24", "pat": "marble", "_about": "the pines"},
        {"parts": ["pine trunks"], "pattern": "timber/bark"},
        {"parts": ["basin 1 water", "basin 2 water"], "color": "#5d7f8c", "accent": "#46656f", "pat": "marble", "_about": "the basins' water"},
        {"parts": ["xuanzang pedestal", "xuanzang plinth", "basin 1 rim", "basin 2 rim"], "pattern": "stone/ashlar fine", "palette": "granite", "_about": "grey granite"},
        {"parts": ["finial base", "finial lotus", "finial gourd", "xuanzang base"], "pattern": "materials/metal", "palette": "bronze", "_about": "the bronze finial"},
        {"parts": ["door tympana", "door lintels"], "pattern": "stone/candi reliefs", "palette": "granite", "_about": "the stone lintels, engraved with Buddhas"},
        {"parts": ["door jambs", "door sills", "steles", "stele caps"], "pattern": "stone/ashlar fine", "palette": "granite", "_about": "the doors' stone frames and the steles"},
        {"parts": ["west door leaves"] + [n for n in D.build if n.startswith("pagoda stair") or n.startswith("pagoda well rail")]

                  + [n for n in D.build if n.startswith("pagoda floor")], "pattern": "timber/boards", "palette": "walnut", "_about": "the timber: the stair, its landings, the floors, the doors"},
        {"parts": [n for n in D.build if n.startswith("pagoda window shutters")], "color": "#211d19", "accent": "#16130f", "pat": "plaster", "_about": "the windows' shutters, dark"},
        {"parts": [n for n in D.build if n.startswith("pagoda teeth")], "pattern": "stone/brick", "palette": "xian-brick-light", "_about": "the diagonal teeth, a shade paler"},
        {"parts": [n for n in D.build if n.startswith("pagoda storey") or n.startswith("pagoda pilasters") or n.startswith("pagoda blocks")], "surface": "floor",
         "pattern": "stone/brick", "palette": "xian-brick", "_about": "the window passages' brick floors, the ledges"},
        {"parts": "kind:railing", "pattern": "timber/boards", "palette": "walnut", "_about": "the stair's balustrades, timber"},
        {"parts": "kind:glass", "pattern": "painted/lattice", "palette": "chinese-red", "_about": "the halls' lattice doors and windows"},
        {"surface": "roof", "pattern": "roofs/tube tiles", "palette": "tile-grey", "_about": "the temple's roofs and copings: grey tile"},
        {"parts": "kind:column", "color": "#8f2a1e", "accent": "#741f16", "_about": "red lacquer: the columns"},
        {"parts": ["ridge", "ridge beasts"], "color": "#55585a", "accent": "#3f4244"},
        {"parts": ["dou", "tongue 1", "tongue 2", "blocks 1", "blocks 2"], "color": "#3a7d68", "_about": "the brackets blue and green"},
        {"parts": ["arm 1", "arm 2", "arm 3", "beams"], "color": "#2f5f8f"},
        {"parts": ["architrave"], "pattern": "painted/caihua", "palette": "caihua", "align": "part"},
        {"parts": ["walls"] + WALLS + [n for n in LH if n.endswith(" walls")] + ["bell tower", "drum tower"], "surface": "wall", "side": "out",
         "color": "#9c3324", "accent": "#7e281c", "_about": "the halls' and the temple's walls, red"},
        {"parts": ["platform", "front steps", "back steps"] + [n for n in LH if n.endswith(" platform") or n.endswith(" steps")]
                  + ["bell tower platform", "drum tower platform", "bell tower steps", "drum tower steps"], "pattern": "stone/ashlar", "palette": "granite", "_about": "the halls' grey stone platforms"},
        {"surface": "floor", "side": "in", "pattern": "floors/terracotta", "palette": "slate", "_about": "grey brick floors inside"},
        {"parts": ["paving"] + [n for n in D.build if n.startswith("paving ")], "surface": "floor", "pattern": "floors/flagstones", "palette": "granite", "_about": "the courts' and squares' grey paving"},
        {"surface": "floor", "pattern": "floors/flagstones", "palette": "xian-brick", "_about": "the platform's paving"},
        {"pattern": "stone/brick", "palette": "xian-brick", "_about": "the brick: grey-buff, its joints pale"}]})
print(NAME, "top %.2f" % FT, "storeys' feet", FL, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
