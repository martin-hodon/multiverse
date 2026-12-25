"""GOODS HANDLING AND LIFTS (2026-12-22; docs/modern.md): what a forklift picks up and what carries people between floors.

  cargo/pallet            a EUR pallet (EPAL 1, 1200 x 800 x 144 mm): three bottom boards, nine blocks, three cross
                          boards, five top deck boards -- the forks go in from either short end, between the blocks
  cargo/pallet-cartons    the pallet loaded: four layers of six cartons, taped, wrapped in stretch film (1.35 m)
  cargo/pallet-sacks      the pallet loaded: five layers of four paper sacks (cement, feed), a band of film round them
  lifts/lift-car          a passenger lift's car for 8 (630 kg): 1.1 x 1.4 x 2.2 m inside -- brushed steel walls, a
                          handrail, a mirror on the back wall, a ceiling light, the car operating panel with its floor
                          buttons and display, two centre-opening sliding doors (slides `doorL` / `doorR`), the sill;
                          over the roof the crosshead and the guide shoes
  lifts/lift-landing      a landing's entrance: the steel frame round the 0.8 x 2.1 m opening, its two centre-opening
                          sliding doors on the SHAFT side of the wall (`wall` thick: the doors run behind it), the sill,
                          the call button beside it and the floor indicator over it

THE FRAMES. A pallet: the origin on the ground under its middle, its 1.2 m length along x (the forks run along x), y up.
The car: the origin under the middle of its platform, its FLOOR TOP at y 0.12 (FLOOR), its doors on +x; the car's
inside spans x -0.7..0.7, z -0.55..0.55. The landing: the origin at the middle of the doorway's foot on the wall's HALL
face, +x out into the hall, the wall behind it from x 0 to -wall. The game (elevators.js) builds both jointed and opens
each door by itself: `setOpen(t, "door")` on that landing's copy, on the car."""
from kit import item, box, rod, sphere, slide, write

GROUPS = {"cargo": "cargo handling", "lifts": "lifts"}
FLOOR = 0.12           # the car's floor top over its origin
IN_X, IN_Z, IN_H = 0.7, 0.55, 2.2   # the car's inside: half its depth, half its width, its height
DOOR_W, DOOR_H = 0.8, 2.1          # the clear opening, car and landing alike
LEAF = DOOR_W / 2 + 0.02           # a door leaf: half the opening and the overlap where the two meet
RUN = DOOR_W / 2                   # how far a leaf slides to clear the opening


# ---- THE PALLET ---------------------------------------------------------------------------------------------------
def pallet_parts():
    """the EUR pallet's boards and blocks (EN 13698-1): 22 mm boards, 78 mm blocks, 144 mm over all"""
    zs = [(-0.35, 0.1), (0.0, 0.145), (0.35, 0.1)]               # (the three rows of blocks and bottom boards: middle, width)
    xs = [-0.5275, 0.0, 0.5275]                                   # (the blocks' and the cross boards' places along it)
    top = [(-0.3275, 0.145), (-0.1635, 0.1), (0.0, 0.145), (0.1635, 0.1), (0.3275, 0.145)]
    return [
        box("bottom", "board", [1.2, 0.022, 0.1], [[0, 0.011, z] for z, w in zs if w < 0.12]),
        box("bottomMid", "board", [1.2, 0.022, 0.145], [0, 0.011, 0]),
        box("block", "block", [0.145, 0.078, 0.1], [[x, 0.061, z] for x in xs for z, w in zs if w < 0.12]),
        box("blockMid", "block", [0.145, 0.078, 0.145], [[x, 0.061, 0] for x in xs]),
        box("cross", "board", [0.145, 0.022, 0.8], [[x, 0.111, 0] for x in xs]),
        box("deck", "board", [1.2, 0.022, 0.145], [[0, 0.133, z] for z, w in top if w > 0.12]),
        box("deckNarrow", "board", [1.2, 0.022, 0.1], [[0, 0.133, z] for z, w in top if w < 0.12]),
        # (the EPAL brands burnt into the corner blocks' long faces)
        box("brand", "brand", [0.06, 0.04, 0.002], [[sx * 0.5275, 0.061, sz * 0.401] for sx in (-1, 1) for sz in (-1, 1)]),
    ]


WOOD = {"board": {"pick": ["#c9ad7f", "#bfa06f", "#cdb68c"]}, "block": "#b59a6c", "brand": "#3a2c1c"}


def pallet():
    return item("EUR pallet", "cargo",
        "a EUR pallet (EPAL, 1200 x 800 x 144 mm): three bottom boards, nine blocks, three cross boards and five deck boards of "
        "pine, the brands on the corner blocks -- forked from either short end, between the blocks",
        WOOD, pallet_parts(), era="1961-2030")


def pallet_cartons():
    # (24 cartons of 400 x 300 x 400 mm: three along, two across, four layers -- each taped along its top, the stack
    #  wrapped in stretch film from the deck to the top layer's shoulder, a film cap over the top)
    Y0, cw, ch, cd = 0.144, 0.4, 0.3, 0.4
    at = [[-0.4 + i * cw, Y0 + ch / 2 + k * ch, -0.2 + j * cd] for k in range(4) for i in range(3) for j in range(2)]
    tape = [[x, y + ch / 2 + 0.001, z] for x, y, z in at[-6:]]
    H = 4 * ch
    parts = pallet_parts() + [
        box("carton", "carton", [cw - 0.006, ch - 0.004, cd - 0.006], at),
        box("tape", "tape", [cw - 0.006, 0.002, 0.05], tape),
        box("label", "label", [0.1, 0.07, 0.002], [[x, y, 0.4 - 0.0005] for x, y, z in at if z > 0 and (round((y - Y0) / ch) % 2 == 0)]),
        # (the film: wound round the stack in two bands, over the deck and the first layer's foot and round the top
        #  layer's shoulder -- a clear sheet over the whole face, and broad clear bands, greyed the cartons out in the game)
        box("filmSide", "film", [1.21, 0.16, 0.004], [[0, Y0 + 0.08, 0.403], [0, Y0 + H - 0.1, 0.403]], mirror="z"),
        box("filmEnd", "film", [0.004, 0.16, 0.81], [[0.603, Y0 + 0.08, 0], [0.603, Y0 + H - 0.1, 0]], mirror="x"),
    ]
    return item("Pallet of cartons", "cargo",
        "a EUR pallet loaded with 24 cartons (400 x 300 x 400 mm) in four layers, taped, labelled, wrapped in stretch film -- "
        "1.34 m high, some 300 kg",
        {**WOOD, "carton": {"pick": ["#b8895a", "#c29667", "#a97f53"]}, "tape": "#d9c296", "label": "#ecebe6", "film": "#dfe6ea"},
        parts, era="1961-2030")


def pallet_sacks():
    # (20 paper sacks of 600 x 400 x 120 mm, each a stretched sphere's pillow: two along, two across, five layers; a band
    #  of film round the middle of the stack)
    Y0, sh = 0.144, 0.13
    at = [[sx * 0.3, Y0 + sh / 2 + k * (sh - 0.012), sz * 0.2] for k in range(5) for sx in (-1, 1) for sz in (-1, 1)]
    H = 5 * (sh - 0.012) + 0.012
    parts = pallet_parts() + [
        sphere("sack", "sack", 1.0, at, stretch=[0.3, sh / 2, 0.2], sides=10),
        box("print", "print", [0.22, 0.002, 0.16], [[x, y + sh / 2 - 0.004, z] for x, y, z in at[-4:]]),
        box("band", "film", [1.21, 0.3, 0.004], [0, Y0 + H / 2, 0.403], mirror="z"),
        box("bandEnd", "film", [0.004, 0.3, 0.81], [0.603, Y0 + H / 2, 0], mirror="x"),
    ]
    return item("Pallet of sacks", "cargo",
        "a EUR pallet loaded with 20 paper sacks (cement, feed: 25 kg each) in five layers, a band of stretch film round them -- "
        "0.74 m high, half a tonne",
        {**WOOD, "sack": {"pick": ["#e6dfcf", "#d9d2bf", "#d8cdb0"]}, "print": {"pick": ["#9c2a22", "#2d5a8c", "#3e6b35"]}, "film": "window-glass"},
        parts, era="1961-2030")


# ---- THE LIFT CAR ---------------------------------------------------------------------------------------------------
def lift_car():
    F, X, Z, H = FLOOR, IN_X, IN_Z, IN_H
    t = 0.04                                    # the car's wall panels
    XO, ZO = X + t, Z + t                       # the outside faces
    xd = XO + 0.025                             # the car doors' middle plane, just in front of the front wall
    parts = [
        # (the platform and its floor: a steel frame under a granite-look vinyl floor)
        box("platform", "frame", [2 * XO, F - 0.01, 2 * ZO], [0, (F - 0.01) / 2, 0]),
        box("floor", "floor", [2 * X, 0.01, 2 * Z], [0, F - 0.005, 0]),
        box("toeGuard", "frame", [0.01, 0.5, DOOR_W + 0.1], [xd + 0.03, -0.25 + 0.01, 0]),   # (the apron under the sill)
        box("sill", "sill", [0.08, 0.012, DOOR_W + 0.1], [xd, F - 0.006, 0]),
        # (the walls: back and sides full height, the front two returns either side of the opening and the head over it)
        box("wallBack", "wall", [t, H, 2 * ZO], [-X - t / 2, F + H / 2, 0]),
        box("wallSide", "wall", [2 * XO, H, t], [0, F + H / 2, Z + t / 2], mirror="z"),
        box("wallFront", "wall", [t, H, ZO - DOOR_W / 2], [X + t / 2, F + H / 2, (ZO + DOOR_W / 2) / 2], mirror="z"),
        box("wallHead", "wall", [t, H - DOOR_H, DOOR_W], [X + t / 2, F + (H + DOOR_H) / 2, 0]),
        box("roof", "frame", [2 * XO, 0.05, 2 * ZO], [0, F + H + 0.025, 0]),
        # (the skirting: a dark kick plate round the walls' foot)
        box("kick", "trim", [0.005, 0.1, 2 * Z], [-X + 0.0025, F + 0.05, 0]),
        box("kickSide", "trim", [2 * X, 0.1, 0.005], [0, F + 0.05, Z - 0.0025], mirror="z"),
        # (the ceiling: a suspended panel, its light a lit diffuser in the middle)
        box("ceiling", "trim", [2 * X, 0.02, 2 * Z], [0, F + H - 0.01, 0]),
        box("light", "light", [0.7, 0.01, 0.4], [0, F + H - 0.025, 0]),
        # (the mirror on the back wall over the handrail, and the handrail on the back and the left wall)
        box("mirror", "mirror", [0.006, 1.05, 0.9], [-X + 0.003, F + 1.5, 0]),
        rod("rail", "chrome", 0.016, [-X + 0.06, F + 0.9, -0.45], [-X + 0.06, F + 0.9, 0.45], 10),
        rod("railPost", "chrome", 0.01, [-X, F + 0.9, -0.4], [-X + 0.06, F + 0.9, -0.4], 6, mirror="z"),
        rod("railSide", "chrome", 0.016, [-0.55, F + 0.9, -Z + 0.06], [0.45, F + 0.9, -Z + 0.06], 10),
        rod("railSidePost", "chrome", 0.01, [-0.45, F + 0.9, -Z], [-0.45, F + 0.9, -Z + 0.06], 6, along={"n": 2, "from": [0, 0, 0], "to": [0.8, 0, 0]}),
        # (THE CAR OPERATING PANEL on the right return, facing in: the plate, the display over three floor buttons -- 1 2
        #  3, bottom up -- the door open and close buttons, the alarm bell, the keyswitch)
        box("cop", "panel", [0.012, 0.62, 0.16], [X - 0.006, F + 1.15, (ZO + DOOR_W / 2) / 2]),
        box("copDisplay", "display", [0.004, 0.06, 0.1], [X - 0.014, F + 1.38, (ZO + DOOR_W / 2) / 2]),
        rod("button", "button", 0.016, [X - 0.012, 0, 0], [X - 0.02, 0, 0], 12, along={"n": 3, "from": [0, F + 1.0, (ZO + DOOR_W / 2) / 2], "to": [0, F + 1.24, (ZO + DOOR_W / 2) / 2]}),
        rod("buttonDoor", "button", 0.013, [X - 0.012, F + 0.9, 0], [X - 0.018, F + 0.9, 0], 12, along={"n": 2, "from": [0, 0, (ZO + DOOR_W / 2) / 2 - 0.035], "to": [0, 0, (ZO + DOOR_W / 2) / 2 + 0.035]}),
        rod("alarm", "alarm", 0.016, [X - 0.012, F + 0.9 - 0.08, (ZO + DOOR_W / 2) / 2], [X - 0.02, F + 0.9 - 0.08, (ZO + DOOR_W / 2) / 2], 12),
        # (the display over the doorway inside, and the car's ventilation slots in the head)
        box("display", "display", [0.004, 0.05, 0.16], [X - 0.002, F + DOOR_H + 0.05, 0]),
        # (over the roof: the crosshead the ropes hang from, the guide shoes on the rails, a balustrade round the roof
        #  for the fitter)
        box("crosshead", "frame", [0.16, 0.16, 2 * ZO + 0.12], [0, F + H + 0.13, 0]),
        box("stile", "frame", [0.16, H + 0.25, 0.06], [0, F + (H + 0.25) / 2 - 0.1, ZO + 0.03], mirror="z"),
        box("shoe", "shoe", [0.1, 0.12, 0.05], [[0, F + H + 0.1, ZO + 0.085], [0, 0.02, ZO + 0.085]], mirror="z"),
        rod("rope", "rope", 0.006, [0, F + H + 0.21, -0.06], [0, F + H + 0.6, -0.06], 6, along={"n": 4, "from": [0, 0, 0], "to": [0, 0, 0.12]}),
        rod("guard", "frame", 0.015, [-XO + 0.03, F + H + 0.75, -ZO + 0.03], [-XO + 0.03, F + H + 0.75, ZO - 0.03], 6),
        rod("guardPost", "frame", 0.015, [-XO + 0.03, F + H + 0.05, 0], [-XO + 0.03, F + H + 0.75, 0], 6, along={"n": 2, "from": [0, 0, -ZO + 0.03], "to": [0, 0, ZO - 0.03]}),
        # (THE CAR DOORS: two leaves meeting in the middle, each sliding out its own way over the front returns; the
        #  hanger over them)
        box("hanger", "frame", [0.06, 0.1, 2 * (DOOR_W / 2 + RUN) + 0.1], [xd + 0.01, F + DOOR_H + 0.08, 0]),
        slide("doorL", [0, 0, -RUN], [box("leafL", "door", [0.025, DOOR_H, LEAF], [xd, F + DOOR_H / 2, -LEAF / 2 + 0.01])]),
        slide("doorR", [0, 0, RUN], [box("leafR", "door", [0.025, DOOR_H, LEAF], [xd, F + DOOR_H / 2, LEAF / 2 - 0.01])]),
    ]
    return item("Lift car", "lift",
        "a passenger lift's car for 8 people (630 kg, EN 81-20): 1.1 m wide, 1.4 m deep, 2.2 m high inside -- brushed steel "
        "walls, a mirror on the back wall over the handrail, a lit ceiling, the operating panel with its display, the floor "
        "buttons 1-3, door open and close and the alarm; two centre-opening sliding doors 0.8 m clear; over the roof the "
        "crosshead with its ropes, the guide shoes and the fitter's balustrade",
        {"frame": "#3b3e42", "floor": "granite-black", "sill": "aluminium", "wall": "#b9bcbf", "trim": "#8d9094",
         "light": "lamp", "mirror": "chrome", "chrome": "chrome", "panel": "steel", "display": "screen", "button": "#d7d9db",
         "alarm": "#d9b23a", "shoe": "#202224", "rope": "#55585c", "door": "#a9acaf"}, parts,
        params={"open": 0}, era="1950-2030")


# ---- A LANDING'S ENTRANCE -------------------------------------------------------------------------------------------
def lift_landing():
    # (`wall`: how thick the wall it stands in is, the doors behind it on the shaft side)
    W = 0.12
    xd = -W - 0.02                              # the leaves' middle plane, behind the wall
    fz = DOOR_W / 2 + 0.04                      # the frame's jambs' middles
    parts = [
        # (the frame: two jambs and the head round the opening, standing 15 mm proud of the wall, returned through it)
        box("jamb", "frame", [W + 0.015, DOOR_H + 0.04, 0.08], [-W / 2 + 0.0075, (DOOR_H + 0.04) / 2, fz], mirror="z"),
        box("head", "frame", [W + 0.015, 0.08, DOOR_W + 0.16], [-W / 2 + 0.0075, DOOR_H + 0.04 + 0.04 - 0.04, 0]),
        box("sill", "sill", [W + 0.06, 0.012, DOOR_W + 0.1], [-W / 2 - 0.01, 0.006, 0]),
        # (the floor indicator over the head: a dark glass bar, its digits the game's (elevators.js), an arrow either side)
        box("indicator", "panel", [0.015, 0.14, 0.36], [0.0075, DOOR_H + 0.25, 0]),
        box("indicatorGlass", "display", [0.004, 0.09, 0.26], [0.017, DOOR_H + 0.25, 0]),
        # (the call station on the wall at the right of the doorway: its plate and the round button with its lit ring)
        box("call", "panel", [0.012, 0.2, 0.1], [0.006, 1.1, fz + 0.27]),
        rod("callRing", "ring", 0.022, [0.012, 1.1, fz + 0.27], [0.016, 1.1, fz + 0.27], 16),
        rod("callButton", "button", 0.017, [0.016, 1.1, fz + 0.27], [0.022, 1.1, fz + 0.27], 16),
        # (THE LANDING DOORS: two leaves behind the wall, hung from a track over the opening, each sliding out of sight
        #  behind the wall -- they open only with the car there)
        box("track", "frame", [0.05, 0.08, 2 * (DOOR_W / 2 + RUN) + 0.1], [xd, DOOR_H + 0.06, 0]),
        slide("doorL", [0, 0, -RUN], [box("leafL", "door", [0.025, DOOR_H, LEAF], [xd, DOOR_H / 2, -LEAF / 2 + 0.01])]),
        slide("doorR", [0, 0, RUN], [box("leafR", "door", [0.025, DOOR_H, LEAF], [xd, DOOR_H / 2, LEAF / 2 - 0.01])]),
    ]
    return item("Lift landing", "lift",
        "a passenger lift's landing entrance: the steel frame round the 0.8 x 2.1 m opening, two centre-opening sliding doors "
        "behind the wall (they open only with the car there), the aluminium sill, the call button with its lit ring and the floor "
        "indicator over the doorway -- set in a wall 12 cm thick",
        {"frame": "#9fa3a7", "sill": "aluminium", "panel": "steel", "display": "screen", "ring": "lamp-amber", "button": "#d7d9db",
         "door": "#a9acaf"}, parts, params={"open": 0}, era="1950-2030")


def write_all():
    write("modern/cargo/pallet", pallet(), "cargo")
    write("modern/cargo/pallet-cartons", pallet_cartons(), "cargo")
    write("modern/cargo/pallet-sacks", pallet_sacks(), "cargo")
    write("modern/lifts/lift-car", lift_car(), "lifts")
    write("modern/lifts/lift-landing", lift_landing(), "lifts")
