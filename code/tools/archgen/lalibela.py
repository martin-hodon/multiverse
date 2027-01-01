# THE CHURCH OF ST GEORGE (Bete Giyorgis), Lalibela: hewn early in the 13th century (by tradition for King Gebre Meskel
# Lalibela) DOWN out of the living red volcanic tuff -- not built but carved, a monolith in the shape of a Greek CROSS
# standing in the square PIT cut round it, its roof level with the rock it was freed from and carved with three nested
# crosses; it stands on a stepped plinth, its walls pierced by two rows of windows -- the lower row blind, in Aksumite
# frames whose beam ends stand out as square "monkey heads", the upper row open, with ogee heads under a carved cross
# and foliage -- three doors (west, north, south). A trench cut through the rock leads down to the pit, its last stretch
# a tunnel; burial caves open in the pit's walls.
# SOURCED: the church's outline from OpenStreetMap (way 266054164, "Biete Ghiorgis", height=12): a cross 12.4 m each way,
#   its arms 5.2 m wide (the OSM outline is turned ~9 degrees off north; the asset is drawn in the church's own frame);
#   the pit 72 by 72 ft (22 m) and 36 ft (11 m) deep, the church on a stepped platform, three doors, twelve windows each
#   with a cross and floral relief over it, nine blind windows at door level, the roof's Greek crosses (Biblical
#   Archaeology Society, "The rock-hewn churches of Lalibela"); the height 12 m (OSM) -- the roof flush with the rock.
#   (The often quoted "25 x 25 x 30 m" is not borne out by the survey outline or the pit's published size.)
# ESTIMATED: the plinth (three steps of .5 m), the walls' thickness, the windows' sizes and heights, the cornice and the
#   string course, the trench's line (from the west, open then a tunnel) and its steps, the caves, the interior: the
#   cross-shaped hall under a flat ceiling, arches at the crossing, the sanctuary (maqdas) in the east arm behind its
#   screen under a dome carved up into the rock.
# Frame: +x east, +z south, y 0 the rock's surface round the pit (the ground: the game opens it over the pit and the
#   trench by `site.dig`), the pit's floor at -12.
# Plan data (c) OpenStreetMap contributors, ODbL 1.0.
#     python3 code/tools/archgen/lalibela.py
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Doc, r4, Q, write_json, index_add, cross_plan, arch_outline, op, FLAT

D = Doc(); add = D.add
NAME = "bete-giyorgis"
box = lambda w, l, h, places, **kw: {"type": "box", "width": r4(w), "length": r4(l), "height": r4(h), "at": places, **kw}
P_ = lambda x, y, z, yaw=0.0: [r4(x), r4(y), r4(z), r4(yaw)]

# ---------------------------------------------------------------- NUMBERS
PD = 12.0                  # the pit's depth: the rock's top (0) over its floor
FL = -PD                   # the pit's floor
PIT = 11.0                 # the pit's half width (22 m)
TOP = -.02                 # the rock's top (a hair under the game's ground, which covers it outside the dig)
W, ARM = 12.4, 5.2         # the church: across the arms, an arm's width (OSM)
H, A = W / 2, ARM / 2
PH, PSTEP = 1.5, .6        # the plinth: three steps of .5, each .6 out
Y0 = FL + PH               # the church's floor
T = 1.0                    # its walls
YT = -.6                   # the walls' head: the roof deck
CEIL = 7.9                 # the interior's height
YC = Y0 + CEIL             # the ceiling's underside
LOW = 4.5                  # the lower tier of the walls (doors, blind windows)
TZ0, TZ1 = -7.1, -4.9      # the trench, across (from the west)
TX = -42.0                 # where it starts at the rim
TUN = -19.0                # where its tunnel starts
RX0, RX1, RZ = -45.0, 19.0, 19.0   # the rock's extent

# ---------------------------------------------------------------- THE ROCK, THE PIT, THE TRENCH
add("pit floor", box(2 * PIT, 2 * PIT, 1.0, [P_(0, FL - 1, 0)], walked=True), about="the floor of the pit, cut level in the tuff")
add("trench floor", box(33.0 - PIT, TZ1 - TZ0, 1.0, [P_((-PIT - 33.0) / 2, FL - 1, (TZ0 + TZ1) / 2)], walked=True),
    about="the floor of the trench's lower end and its tunnel")
RH = TOP - (FL - 1)
rock = [("rock north", (RX0, -RZ, RX1, -PIT)), ("rock south", (RX0, PIT, RX1, RZ)), ("rock east", (PIT, -PIT, RX1, PIT)),
        ("rock west north", (RX0, -PIT, -PIT, TZ0)), ("rock west south", (RX0, TZ1, -PIT, PIT)), ("rock west end", (RX0, TZ0, TX, TZ1))]
for k, (nm, (x0, z0, x1, z1)) in enumerate(rock):
    add(nm, box(x1 - x0, z1 - z0, RH, [P_((x0 + x1) / 2, FL - 1, (z0 + z1) / 2)], walked=True),
        about="the red TUFF the church was freed from: the pit's near-vertical walls and the trench's sides are its cut faces, "
              "its top the ground round the pit" if k == 0 else None)
YTUN = FL + 2.8
add("tunnel roof", box(-PIT - TUN, TZ1 - TZ0, TOP - YTUN, [P_((TUN - PIT) / 2, YTUN, (TZ0 + TZ1) / 2)], walked=True),
    about="the rock left standing over the trench's last stretch: the TUNNEL into the pit's west wall")
TW = TZ1 - TZ0
add("trench lower flight", {"type": "flight", "run": .3, "width": TW, "base": FL, "top": FL + 6.0, "steps": 30, "landing": 0,
                            "at": [P_(TUN - 2.0, 0, TZ0, math.pi)]},
    about="the steps cut in the trench's floor, down to the tunnel")
add("trench landing", box(3.0, TW, FL + 6.0 - (FL - 1), [P_(TUN - 2.0 - 9.0 - 1.5, FL - 1, (TZ0 + TZ1) / 2)], walked=True),
    about="the landing between the trench's two flights")
add("trench upper flight", {"type": "flight", "run": .3, "width": TW, "base": FL + 6.0, "top": TOP, "steps": 30, "landing": 0, "ground": FL - 1,
                            "at": [P_(TUN - 2.0 - 9.0 - 3.0, 0, TZ0, math.pi)]},
    about="the upper flight, from the rim at the west")
# the caves in the pit's walls (burial places and hermits' cells): dark mouths cut into the faces
caves = [P_(-4.5, FL, -PIT, math.pi), P_(5.0, FL, -PIT, math.pi), P_(-6.0, FL, PIT, 0), P_(3.5, FL, PIT, 0), P_(PIT, FL, -5.0, Q),
         P_(PIT, FL, 6.0, Q), P_(-PIT, FL, 5.5, -Q), P_(2.0, FL + 5.5, -PIT, math.pi), P_(PIT, FL + 4.8, 1.0, Q)]
add("caves", {"type": "sweep", "profile": arch_outline(1.3, 1.9, n=6), "path": [[0, 0, -.1], [0, 0, .03]], "step": 1.0, "at": caves},
    about="the CAVES cut into the pit's walls: burial places, monks' and hermits' cells")

# ---------------------------------------------------------------- THE PLINTH
for k in range(3):
    s = PSTEP * (3 - k)
    add(f"plinth {k + 1}", {"type": "prism", "plan": {"points": cross_plan(W + 2 * s, ARM + 2 * s)}, "height": .5, "walked": True,
                            "at": [P_(0, FL + .5 * k, 0)]}, about="the STEPPED PLINTH the church stands on, three steps round the cross" if k == 0 else None)
add("plinth floor", {"type": "prism", "plan": {"points": cross_plan(W, ARM)}, "height": .01, "walked": True, "at": [P_(0, Y0 - .01, 0)]},
    about="the church's floor, the plinth's top inside the walls")

# ---------------------------------------------------------------- THE FACES: which way each looks, its middle, its length
# twelve faces: each arm's end and its two sides. (u: along the face to the right seen from outside, n: out)
faces = []                                    # (key, centre (x, z), normal (nx, nz), length)
for name, (dx, dz) in (("east", (1, 0)), ("south", (0, 1)), ("west", (-1, 0)), ("north", (0, -1))):
    px, pz = -dz, dx                          # the perpendicular
    faces.append((f"{name} end", (dx * H, dz * H), (dx, dz), ARM))
    for s, sn in ((1, "a"), (-1, "b")):
        faces.append((f"{name} side {sn}", (dx * (A + H) / 2 + s * px * A, dz * (A + H) / 2 + s * pz * A), (s * px, s * pz), H - A))
DOORS = ("west end", "north end", "south end")
def fyaw(n): return math.atan2(n[0], n[1])
def place(face, u, y, out=0.0):
    """a placement on a face: u along it (right seen from outside), y, `out` from its plane; yawed to face out"""
    _, (cx, cz), (nx, nz), _ = face
    yaw = fyaw((nx, nz)); tx, tz = math.cos(yaw), -math.sin(yaw)
    return P_(cx + tx * u + nx * out, y, cz + tz * u + nz * out, yaw)

# the enclosure's faces, numbered as the engine numbers its plan (planPoints keeps a clockwise-in-(x,z) winding)
PLAN = cross_plan(W, ARM)
if sum(PLAN[i][0] * PLAN[(i + 1) % 12][1] - PLAN[(i + 1) % 12][0] * PLAN[i][1] for i in range(12)) > 0: PLAN = PLAN[::-1]
def face_index(face):
    _, (cx, cz), _, _ = face
    for i in range(12):
        (x0, z0), (x1, z1) = PLAN[i], PLAN[(i + 1) % 12]
        if abs((x0 + x1) / 2 - cx) < 1e-6 and abs((z0 + z1) / 2 - cz) < 1e-6: return i
    raise ValueError(face[0])
DW, DH = 1.4, 3.0                             # a door
UW, USILL, USPR = .9, .9, 2.0                 # an upper window (over the lower tier)
OGEE = {"profile": "ogee", "seg": 8}
fspec = {}
for f in faces:
    lower = [op(0, DW, 0, DH, FLAT, glass=False)] if f[0] in DOORS else []
    fspec[str(face_index(f))] = [{"h": LOW, "openings": lower}, {"openings": [op(0, UW, USILL, USPR, OGEE, glass=False, surround={"band": .16, "depth": .08, "head": False, "keystone": False, "sill": False})]}]
add("church", {"type": "enclosure", "plan": {"points": PLAN}, "thickness": T, "height": r4(YT - Y0), "glass": False,
               "faces": fspec, "interior": CEIL, "at": [P_(0, Y0, 0)]},
    about="BETE GIYORGIS: a Greek cross 12.4 m each way carved from the rock in one piece -- its walls, three doors, the twelve "
          "upper windows that light the inside")
add("ceiling", {"type": "prism", "plan": {"points": cross_plan(W - 2 * T, ARM - 2 * T), "well": {"rect": [3.0, 3.0], "at": [3.4, 0]}},
                "height": r4(YT - YC), "flatRoof": True, "at": [P_(0, YC, 0)]},
    about="the rock left over the hall: its flat ceiling, the sanctuary's dome carved up into it")
add("cornice", {"type": "prism", "plan": {"points": cross_plan(W + .3, ARM + .3)}, "height": .7, "flatRoof": True, "at": [P_(0, YT - .7, 0)]},
    about="the band round the walls' head, under the roof's edge")
add("string course", {"type": "prism", "plan": {"points": cross_plan(W + .16, ARM + .16)}, "height": .22, "flatRoof": True, "at": [P_(0, Y0 + LOW - .22, 0)]},
    about="the band between the two rows of windows")
# the roof: the deck (the walls' and the ceiling's tops), the three nested crosses stepping up from it to the rock's level
for k, (w, a) in enumerate(((W - 1.0, ARM - 1.0), (W - 3.6, ARM - 2.4), (W - 6.0, ARM - 3.8))):
    add(f"roof cross {k + 1}", {"type": "prism", "plan": {"points": cross_plan(w, a)}, "height": .2, "flatRoof": True,
                                "at": [P_(0, YT + .2 * k, 0)]},
        about="the three NESTED GREEK CROSSES carved on the roof, stepping up to the level of the rock round the pit" if k == 0 else None)

# ---------------------------------------------------------------- THE WINDOWS AND DOORS: Aksumite frames, the reliefs
# an Aksumite frame: jambs, a lintel and a sill beam running past them, and the beams' square ends standing out (the
# "monkey heads") -- round each blind window and each door
BW, BS, BH = 1.0, 1.0, 1.7                    # a blind window: width, sill, height
FR, FD = .2, .24                              # the frame's members: width, depth (.04 of it in the wall: they stand out .2)
jambs, beams, heads, blinds, threshold = {}, {}, [], [], []
def frame(f, w, y0, y1, sill_beam=True):
    jh = y1 - y0 + (FR if sill_beam else 0) + FR
    jy = y0 - (FR if sill_beam else 0)
    jambs.setdefault(r4(jh), []).extend(place(f, s * (w / 2 + FR / 2), jy, FD / 2 - .04) for s in (-1, 1))
    L = w + 2 * FR + .4
    ys = [y1] + ([y0 - FR] if sill_beam else [])
    beams.setdefault(r4(L), []).extend(place(f, 0, y, FD / 2 - .04) for y in ys)
    for y in ys:
        heads.extend(place(f, s * (L / 2 - .12), y - .03, FD - .04 + .02) for s in (-1, 1))   # (standing .1 out of the beam's face)
for f in faces:
    if f[0] in DOORS:
        frame(f, DW, Y0, Y0 + DH, sill_beam=False)
    else:
        frame(f, BW, Y0 + BS, Y0 + BS + BH)
        blinds.append(place(f, 0, Y0 + BS))
add("blind windows", {"type": "sweep", "profile": [[-BW / 2, 0], [BW / 2, 0], [BW / 2, BH], [-BW / 2, BH]], "path": [[0, 0, -.05], [0, 0, .01]], "step": 1.0,
                      "at": blinds}, about="the nine BLIND WINDOWS at the doors' level (they open into nothing), each a dark recess in its frame")
for k, (h, pl) in enumerate(sorted(jambs.items())):
    add(f"frame jambs {k + 1}", box(FR, FD, h, pl), about="the AKSUMITE FRAMES of the doors and the blind windows: jambs, beams and the beams' square ends" if k == 0 else None)
for k, (L, pl) in enumerate(sorted(beams.items())):
    add(f"frame beams {k + 1}", box(L, FD, FR, pl))
add("monkey heads", box(.24, .16, .26, heads), about="the MONKEY HEADS: the frame beams' square ends standing out of the wall")
# the upper windows (their raised frames the openings' own surrounds): over each the relief of a cross among leaves
# (a cross with flared arms and two leaves curling out from its foot: one outline)
def cross_flory(s=1.0):
    c = [(-.07, 0), (.07, 0), (.07, .22), (.26, .25), (.3, .32), (.26, .39), (.07, .36), (.07, .55), (.12, .62), (0, .7), (-.12, .62),
         (-.07, .55), (-.07, .36), (-.26, .39), (-.3, .32), (-.26, .25), (-.07, .22)]
    return [[r4(x * s), r4(y * s)] for x, y in c]
def leaves(s=1.0):
    return [[r4(x * s), r4(y * s)] for x, y in ((-.62, 0), (.62, 0), (.5, .12), (.3, .1), (.15, .02), (-.15, .02), (-.3, .1), (-.5, .12))]
YR = Y0 + LOW + USPR + 1.0
add("window crosses", {"type": "sweep", "profile": cross_flory(1.1), "path": [[0, 0, -.04], [0, 0, .12]], "step": 1.0, "at": [place(f, 0, YR + .1) for f in faces]},
    about="over each upper window a CROSS AND FOLIAGE carved in relief")
add("window leaves", {"type": "sweep", "profile": leaves(1.0), "path": [[0, 0, -.04], [0, 0, .1]], "step": 1.0, "at": [place(f, 0, YR) for f in faces]})
# the steps up the plinth to each door
fl = []
for f in faces:
    if f[0] not in DOORS: continue
    _, (cx, cz), (nx, nz), _ = f
    d = H + 3 * PSTEP + .6                           # (from before the plinth's foot, arriving on its top step)
    # the flight rises along its local +x, toward the church (-n); its local z spans [-w, 0]
    ix, iz = -nx, -nz                                # inward
    yaw = math.atan2(-iz, ix)                        # (local +x -> (cos yaw, -sin yaw) = inward)
    sx, sz = math.sin(yaw), math.cos(yaw)            # (local +z)
    mx, mz = nx * d, nz * d
    fl.append(P_(mx + sx * 1.0, 0, mz + sz * 1.0, yaw))
add("door steps", {"type": "flight", "run": .26, "width": 2.0, "base": FL, "top": Y0, "steps": 7, "landing": 0, "at": fl},
    about="the steps up the plinth to the doors")

# ---------------------------------------------------------------- INSIDE
IA = A - T                                          # the arms' inner half width
add("crossing arches", {"type": "wall", "width": r4(2 * IA), "height": CEIL, "thickness": .6, "glass": False,
                        "openings": [op(IA, 2.4, 0, 4.2, {"profile": "semicircular"}, glass=False)],
                        "at": [[r4(-IA + .3), Y0, 0, r4(Q)], [0, Y0, r4(-IA + .3), 0], [0, Y0, r4(IA + .3), 0]]},
    about="the ARCHES between the crossing and the west, north and south arms")
add("sanctuary screen", {"type": "wall", "width": r4(2 * IA), "height": CEIL, "thickness": .6, "glass": False,
                         "openings": [op(IA, 1.2, 0, 2.4, {"profile": "semicircular"}, glass=False)],
                         "at": [[r4(IA + .3), Y0, 0, r4(Q)]]},
    about="the screen before the SANCTUARY (the maqdas) in the east arm, where the tabot is kept; only the priests go in")
add("sanctuary dome", {"type": "dome", "radius": 1.45, "thickness": .2, "head": {"profile": "semicircular"}, "at": [P_(3.4, YC, 0)]},
    about="the DOME carved up into the rock over the sanctuary")
add("altar", box(1.0, .9, 1.0, [P_(4.2, Y0, 0)]), about="the altar (manbara) that holds the tabot")
D.build.sort(key=lambda n: min(p[1] for p in D.parts[n]["at"]) if "at" in D.parts[n] else -20)
D.first(["pit floor", "trench floor"])
D.write(f"assets/architecture/{NAME}.json", "Church of St George, Lalibela",
        "THE CHURCH OF ST GEORGE (Bete Giyorgis), Lalibela (early 13th century): a Greek cross 12.4 m each way and 12 m high carved "
        "down out of the red tuff in one piece, standing on its stepped plinth in the square pit (22 m, 12 m deep) cut round it, its "
        "roof level with the rock and carved with three nested crosses; nine blind windows in Aksumite frames with their "
        "'monkey heads' at the doors' level, twelve open windows with ogee heads and a cross among leaves over each; doors west, "
        "north and south up steps on the plinth; inside, the cross-shaped hall, arches at the crossing, the sanctuary in the east "
        "arm under a dome cut up into the rock; the trench from the west with its steps and tunnel, caves in the pit's walls. "
        "The church's outline from OpenStreetMap (c) OpenStreetMap contributors, ODbL 1.0; drawn in the church's own frame, axis-aligned (OSM has it turned ~9 degrees off north). y 0 is the rock round the pit. "
        "(code/tools/archgen/lalibela.py)", era="1200-1250", region="Ethiopia",
        site={"dig": [[-PIT, -PIT, PIT, PIT], [TX, TZ0, TUN, TZ1]],
              "_dig": "the ground opened over the pit and the trench's open stretch: the church stands below grade"})
write_json(f"assets/finishes/{NAME}.json", {
    "name": "Church of St George, Lalibela", "building": f"architecture/{NAME}",
    "_about": "Bete Giyorgis (code/tools/archgen/lalibela.py): red-brown volcanic tuff, the cut rock rougher than the dressed church, the openings and caves dark.",
    "stone": {"color": "#9b6b4b", "accent": "#875a3e", "pat": "plaster"},
    "rules": [
        {"parts": ["caves"], "color": "#2a1e17", "accent": "#1e1510", "pat": "plaster", "_about": "the caves' dark mouths"},
        {"parts": ["blind windows"], "color": "#7a5238", "accent": "#6c4831", "pat": "plaster", "_about": "the blind windows' recess: the tuff in the shadow of its frame (blind, not a hole)"},
        {"parts": ["window crosses", "window leaves"], "color": "#835940", "accent": "#744e37", "pat": "plaster", "_about": "the reliefs over the upper windows, a shade darker"},
        {"parts": ["frame jambs 1", "frame jambs 2", "frame beams 1", "frame beams 2", "monkey heads"], "color": "#a77656", "accent": "#94664a", "pat": "plaster", "_about": "the Aksumite frames, catching the light"},
        {"parts": ["rock north", "rock south", "rock east", "rock west north", "rock west south", "rock west end", "tunnel roof",
                   "pit floor", "trench floor", "trench lower flight", "trench upper flight", "trench landing"],
         "pattern": "stone/rock face", "palette": "lalibela-tuff", "moss": False, "_about": "the cut rock"},
        {"pattern": "stone/plaster", "palette": "lalibela-tuff", "moss": False, "_about": "the dressed tuff of the church"}]})
print(NAME, "parts", len(D.parts), "index", "added" if index_add(("Architecture", f"architecture/{NAME}"), ("Finishes", f"finishes/{NAME}")) else "unchanged")
