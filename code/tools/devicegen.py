#!/usr/bin/env python3
"""DEVICES (2027-01-01): the machines, the instruments of measure and the arms of war that the world still lacked, in
craftgen2.py's manner (its helpers, its frame, materials as roles):

- MACHINES: the hand printing press, the spinning jenny, the beam steam engine, the Archimedes screw (its turning part
  components/screw-rotor), the typewriter, the phonograph
- MEASURE AND SIGHT: the balance scales, the hourglass, the telescope, the sextant, the theodolite, the magnetic compass,
  the armillary sphere, the water clock, the anemometer with its wind vane; the microscope, the barometer, the telegraph; and the kerosene lamp
- WAR: the siege tower, the field cannon, the lance, the arquebus, the Maxim gun, the towed howitzer, the infantry mortar; the Trojan horse, the Hussite war
  wagon, the war elephant's tower (its seat components/elephant-howdah), the sling, the barbed wire; and the guillotine
- THE WORKSHOP: the lathe (the turner's or the machine shop's), the power loom, the jackhammer

    python3 code/tools/devicegen.py [name ...]     # -> assets/items/**, registered (all of them without a name)

THE FRAME is craftgen's: the origin on the floor (the table) under the thing's middle, y up, its front or its user
toward +z; what shoots or travels faces +x; a held arm stands up its own +y.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "modern"))
from kit import use, slide, hinge, euler, across, region, piece, cut, shell_over, loft_z
from craftgen import D2R, body_outline
from craftgen2 import item, box, rod, sphere, lathe, plate, loft, sweep, band, beam, toward, orient, shell
from instrumentgen import publish, arcs, even

IRON_MASTER = {"axis": [0.05, 1, 0], "face": [1, 0, 0]}   # (a long arm carried upright, as the musket)
Z = lambda x, y, z=0: [x, y, z, 0, 90, 0]                 # (a lathe's axis laid along z)
X = lambda x, y, z=0: [x, y, z, 0, 0, -90]                # (...along x, its foot at -x)


# ---- helpers ----------------------------------------------------------------------------------------------------
def polar(r, a, y=None):
    """x, z at r and a degrees (x, y, z with a y)"""
    c, s = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    return [c, s] if y is None else [c, y, s]


def wheel(id_, x, y, z, r, n, w=0.07, hub=0.11, **k):
    """a wheelwright's wheel, its axle along z: the felloes, the iron tyre, n tapered spokes, the turned nave"""
    f = r * 0.11
    return [lathe(f"{id_}Felloe", "wood", [[r - f, -w / 2], [r - 0.012, -w / 2], [r - 0.012, w / 2], [r - f, w / 2], [r - f, -w / 2]], Z(x, y, z), sides=28, caps=False, **k),
            lathe(f"{id_}Tyre", "iron", [[r - 0.014, -w / 2 - 0.003], [r, -w / 2 - 0.003], [r, w / 2 + 0.003], [r - 0.014, w / 2 + 0.003]], Z(x, y, z), sides=28, caps=False, **k),
            rod(f"{id_}Spokes", "wood", w * 0.36, [0, hub * 0.7, 0], [0, r - f * 0.9, 0], 6, r1=w * 0.28, at=[x, y, z], around={"n": n, "r": 0, "plane": "xy"}, **k),
            lathe(f"{id_}Nave", "wood", [[0, -w * 1.7], [hub * 0.62, -w * 1.7], [hub, -w * 0.5], [hub, w * 0.5], [hub * 0.6, w * 2], [0, w * 2]], Z(x, y, z), sides=12, **k),
            lathe(f"{id_}NaveBands", "iron", [[hub * 0.62, -w * 1.72], [hub * 0.7, -w * 1.7], [hub * 0.84, -w * 1.2], [hub * 0.78, -w * 1.2]], Z(x, y, z), sides=12, caps=False, **k)]


def hoop(id_, mat, r, w, t, at, sides=36, **k):
    """a flat ring: a strip w wide, t thick, round its own +y"""
    return lathe(id_, mat, [[r - t / 2, -w / 2], [r + t / 2, -w / 2], [r + t / 2, w / 2], [r - t / 2, w / 2], [r - t / 2, -w / 2]], at, sides=sides, caps=False, **k)


def tripod(id_, mat, top, h, spread, r=0.016, head=0.05, start=90):
    """a surveyor's legs: three pairs of staves running together into an iron shoe"""
    out = []
    for i in range(3):
        c, s = polar(1, start + 120 * i)
        foot = [spread * c, 0, spread * s]
        knee = [spread * 0.55 * c, h * 0.45, spread * 0.55 * s]
        for j, d in enumerate((-1, 1)):
            out.append(rod(f"{id_}Stave{i}{j}", mat, r * 0.8, [head * c - d * s * 0.035, top, head * s + d * c * 0.035], [knee[0] - d * s * 0.008, knee[1], knee[2] + d * c * 0.008], 6))
        up = [foot[k] + (knee[k] - foot[k]) * 0.22 for k in range(3)]
        out += [rod(f"{id_}Foot{i}", mat, r, [knee[0], knee[1] + 0.03, knee[2]], up, 8), lathe(f"{id_}Shoe{i}", "iron" if mat == "wood" else mat, [[0, 0], [r * 1.25, math.dist(foot, up)]], toward(foot, [up[k] - foot[k] for k in range(3)]), sides=8),
                rod(f"{id_}Clasp{i}", "brass", r * 1.35, [knee[0], knee[1] - 0.012, knee[2]], [knee[0] * 0.985, knee[1] + 0.016, knee[2] * 0.985], 8)]
    return out


# ==== MACHINES =====================================================================================================
# ---- THE HAND PRESS, its carriage along x; the pressman at +z pulls the bar. `open` 1 folds the frisket and the
# tympan down on the forme and runs the bed in under the platen
def printing_press():
    C = 0.36
    t0 = 65   # (the tympan's slope as it stands open, its hinge at the bed's far end)
    u = lambda d, o=0.0: [1.17 + d * math.cos(math.radians(t0)) - o * math.sin(math.radians(t0)), 0.88 + d * math.sin(math.radians(t0)) + o * math.cos(math.radians(t0))]
    fx, fy = u(0.56)
    f0 = 82
    v = lambda d: [fx + d * math.cos(math.radians(f0)), fy + d * math.sin(math.radians(f0))]
    frame = lambda id_, mat, p, a, L, W, t, w: [box(f"{id_}Sides", mat, [L, t, w], [*p(L / 2), sz * (W - w) / 2, 0, 0, a][:6]) for sz in (1,)] and [
        box(f"{id_}Sides", mat, [L, t, w], [[*p(L / 2), sz * (W - w) / 2, 0, 0, a] for sz in (-1, 1)]),
        box(f"{id_}Ends", mat, [w, t, W - 2 * w], [[*p(d), 0, 0, 0, a] for d in (w / 2, L - w / 2)])]
    page = lambda x: box("type", "type", [0.17, 0.024, 0.25], [x, 0.867, 0])
    tympan = hinge("tympan", [1.17, 0.88, 0], [
        *frame("tympan", "wood", u, t0, 0.56, 0.42, 0.016, 0.03),
        box("parchment", "parchment", [0.5, 0.004, 0.36], [*u(0.28), 0, 0, 0, t0]),
        box("sheet", "paper", [0.36, 0.002, 0.27], [*u(0.27, 0.0035), 0, 0, 0, t0]),
        hinge("frisket", [fx, fy, 0], [
            *frame("frisket", "iron", v, f0, 0.52, 0.4, 0.006, 0.018),
            box("friskBars", "paper", [0.05, 0.003, 0.37], [[*v(d), 0, 0, 0, f0] for d in (0.05, 0.26, 0.47)]),
            box("friskEdges", "paper", [0.46, 0.0024, 0.05], [[*v(0.26), sz * 0.16, 0, 0, f0] for sz in (-1, 1)]),
        ], axis=(0, 0, 1), max_=180 + t0 - f0 + 2, range=[0, 0.3]),
    ], axis=(0, 0, 1), max_=180 - t0 - 3, range=[0.3, 0.6])
    return item("Printing press", "furniture/workshop", "THE HAND PRINTING PRESS, the common press of the printing houses from about 1450 to 1800, 2 m high: two oak cheeks tied by cap, head and winter; the iron screw hung in the head and turned a quarter by the long bar, driving the platen down; the carriage run in and out under it on its rails by the rounce, the stone in its coffin, two pages of type locked in the chase on it, the tympan that carries the paper and the frisket that masks its margins hinged at the end, two ink balls on the cheek. `open` folds them down and runs the forme in. The pressman stands at +z",
        {"open": 0}, {"wood": {"pick": ["oak", "oak", "walnut"]}, "iron": "iron", "stone": "marble-grey", "type": "pewter", "parchment": "#d9c9a0", "paper": "#efe8d6", "leather": "leather", "cord": "hemp", "strap": "leather-dark"}, [
            box("feet", "wood", [0.95, 0.13, 0.15], [0, 0.065, C], mirror="z"),
            box("cheeks", "wood", [0.2, 1.78, 0.1], [0, 1.02, C], mirror="z"),
            box("cap", "wood", [0.26, 0.1, 0.98], [0, 1.95, 0]), box("capMoulding", "wood", [0.3, 0.035, 1.02], [0, 2.017, 0]),
            box("head", "wood", [0.19, 0.26, 0.64], [0, 1.55, 0]), box("till", "wood", [0.24, 0.05, 0.64], [0, 1.13, 0]), box("winter", "wood", [0.19, 0.2, 0.64], [0, 0.61, 0]),
            box("braces", "wood", [0.09, 0.42, 0.07], [[0.2, 0.27, C, 0, 0, 38], [-0.2, 0.27, C, 0, 0, -38]], mirror="z"),
            rod("headBolts", "iron", 0.012, [0, 0, C + 0.045], [0, 0, C + 0.065], 8, at=[[0, 1.6, 0], [0, 1.48, 0], [0, 0.61, 0]], mirror="z"),
            # the screw and its bar, the hose through the till, the platen corded up to its hooks
            lathe("screw", "iron", [q for i in range(7) for q in ([0.037, 1.28 + 0.022 * i], [0.03, 1.291 + 0.022 * i])] + [[0.037, 1.434]], sides=12, caps=False),
            lathe("barEye", "iron", [[0, 1.205], [0.03, 1.21], [0.05, 1.225], [0.05, 1.27], [0.034, 1.285], [0, 1.285]], sides=12),
            sweep("bar", "iron", [[0.02, 1.247, 0.03], [0.14, 1.247, 0.2], [0.27, 1.25, 0.36], [0.36, 1.25, 0.5]], r=0.014, sides=8),
            lathe("barHandle", "wood", [[0.017, 0], [0.024, 0.02], [0.027, 0.14], [0.022, 0.27], [0.012, 0.29], [0, 0.29]], toward([0.345, 1.25, 0.476], [0.55, 0, 0.84]), sides=10),
            box("hose", "wood", [0.11, 0.2, 0.11], [0, 1.11, 0]), box("hoseBands", "iron", [0.118, 0.018, 0.118], [[0, 1.19, 0], [0, 1.03, 0]]),
            rod("toe", "iron", 0.021, [0, 0.97, 0], [0, 1.03, 0], 8), lathe("toeCup", "iron", [[0.045, 0.968], [0.04, 0.985], [0.024, 0.99]], sides=12),
            box("platen", "wood", [0.3, 0.06, 0.44], [0, 0.938, 0]), box("platenFace", "iron", [0.302, 0.008, 0.442], [0, 0.9055, 0]),
            *[rod(f"platenCord{i}", "cord", 0.005, [sx * 0.058, 1.03, sz * 0.058], [sx * 0.13, 0.966, sz * 0.19], 5) for i, (sx, sz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)))],
            # the carriage: its two rails on the winter and the stays, iron ribs on them; the rounce with its girths
            box("rails", "wood", [2.35, 0.06, 0.07], [0.42, 0.74, 0.2], mirror="z"), box("ribs", "iron", [2.3, 0.012, 0.022], [0.42, 0.776, 0.2], mirror="z"),
            box("railEnds", "wood", [0.06, 0.06, 0.34], [[1.56, 0.74, 0], [-0.72, 0.74, 0], [0.62, 0.74, 0]]),
            box("stays", "wood", [0.08, 0.71, 0.08], [[1.5, 0.355, 0.2], [-0.66, 0.355, 0.2]], mirror="z"), box("stayFeet", "wood", [0.1, 0.05, 0.62], [[1.5, 0.025, 0], [-0.66, 0.025, 0]]), box("stayTies", "wood", [0.05, 0.08, 0.34], [[1.5, 0.3, 0], [-0.66, 0.3, 0]]),
            rod("rounce", "iron", 0.013, [0.36, 0.67, -0.25], [0.36, 0.67, 0.33], 8), rod("rounceDrum", "wood", 0.05, [0.36, 0.67, -0.1], [0.36, 0.67, 0.1], 12),
            box("rounceHangers", "iron", [0.03, 0.1, 0.012], [0.36, 0.69, 0.241], mirror="z"),
            sweep("rounceCrank", "iron", [[0.36, 0.67, 0.325], [0.41, 0.6, 0.33], [0.46, 0.53, 0.335]], section=[0.022, 0.01], up=[0, 0, 1]), rod("rounceHandle", "wood", 0.018, [0.455, 0.537, 0.335], [0.455, 0.537, 0.45], 8),
            box("girths", "strap", [1.1, 0.004, 0.05], [0.67, 0.7265, 0.04], mirror="z"),
            slide("run", [-0.86, 0, 0], [
                box("plank", "wood", [0.66, 0.024, 0.47], [0.86, 0.794, 0]),
                box("coffinSides", "wood", [0.64, 0.05, 0.03], [0.86, 0.831, 0.212], mirror="z"), box("coffinEnds", "wood", [0.03, 0.05, 0.394], [[0.555, 0.831, 0], [1.165, 0.831, 0]]),
                box("stone", "stone", [0.56, 0.048, 0.38], [0.86, 0.83, 0]),
                page(0.755), {**page(0.965), "id": "type2"},
                box("chaseSides", "iron", [0.46, 0.022, 0.018], [0.86, 0.866, 0.15], mirror="z"), box("chaseEnds", "iron", [0.018, 0.022, 0.282], [[0.639, 0.866, 0], [1.081, 0.866, 0]]),
                box("furniture", "wood", [0.03, 0.016, 0.28], [0.86, 0.863, 0]),
                box("tympanJoints", "iron", [0.03, 0.03, 0.04], [1.175, 0.865, 0.16], mirror="z"),
                tympan,
            ], range=[0.6, 1]),
            # the ink balls, hung on the near cheek by their stocks
            box("ballRack", "wood", [0.24, 0.03, 0.1], [0, 1.42, 0.455]),
            lathe("inkBalls", "leather", [[0, 0], [0.055, 0.008], [0.078, 0.035], [0.07, 0.07], [0.03, 0.1], [0.02, 0.11]], [[-0.075, 1.455, 0.462], [0.085, 1.455, 0.462]], sides=14, smooth=True),
            lathe("ballStocks", "wood", [[0.022, 0.1], [0.018, 0.12], [0.014, 0.16], [0.02, 0.2], [0.018, 0.225], [0, 0.23]], [[-0.075, 1.455, 0.462], [0.085, 1.455, 0.462]], sides=10),
        ], era="1450-1830", region="Europe")


# ---- THE SPINNING JENNY, the spinner at +z: the spindles upright along the far end, the wheel on the right (+x), the
# clasp drawn back along the rails toward the spinner, the rovings coming up through it from the creel below
def spinning_jenny():
    n, x0 = 16, 0.42
    run = {"n": n, "from": [-x0, 0, 0], "to": [x0, 0, 0]}
    return item("Spinning jenny", "furniture/workshop", "THE SPINNING JENNY of the 1760s and after, sixteen spindles turned by one hand: a hip-high frame, the row of spindles at its far end with their cops of yarn, all driven by cords from a tin drum that the big wheel at the side turns; the spinner at +z draws the clasp back along the rails, holding sixteen rovings that come up from the creel under it, and the yarn twists between clasp and spindle tips. The first machine to make one spinner many",
        {}, {"wood": {"pick": ["oak", "pine", "ash"]}, "iron": "iron", "tin": "pewter", "yarn": "linen", "roving": "wool", "cord": "hemp"}, [
            box("posts", "wood", [0.07, 0.9, 0.07], [[sx * 0.52, 0.45, z] for sx in (-1, 1) for z in (-0.72, 0.78)]),
            box("rails", "wood", [0.07, 0.07, 1.6], [0.52, 0.935, 0.03], mirror="x"), box("midRails", "wood", [0.05, 0.08, 1.43], [0.52, 0.34, 0.03], mirror="x"),
            box("ties", "wood", [0.97, 0.08, 0.05], [[0, 0.34, -0.72], [0, 0.34, 0.78], [0, 0.86, 0.78], [0, 0.72, -0.72]]),
            # the spindles in their two bars, the whorl low on each, a cop wound on it
            box("spindleBars", "wood", [0.97, 0.045, 0.05], [[0, 0.58, -0.6], [0, 0.72, -0.6]]), box("barArms", "wood", [0.05, 0.05, 0.16], [[sx * 0.5, y, -0.66] for sx in (-1, 1) for y in (0.58, 0.72)]),
            rod("spindles", "iron", 0.0042, [0, 0.57, -0.6], [0, 1.02, -0.6], 5, r1=0.0025, along=run),
            lathe("whorls", "wood", [[0.006, 0], [0.015, 0.003], [0.011, 0.012], [0.015, 0.021], [0.006, 0.024]], [0, 0.64, -0.6], sides=8, along=run),
            lathe("cops", "yarn", [[0.006, 0], [0.019, 0.02], [0.018, 0.08], [0.006, 0.15]], [0, 0.765, -0.6], sides=8, along=run),
            lathe("drum", "tin", [[0, 0], [0.07, 0], [0.07, 0.92], [0, 0.92]], X(-0.46, 0.55, -0.35), sides=16), rod("drumAxle", "iron", 0.011, [-0.56, 0.55, -0.35], [0.66, 0.55, -0.35], 8),
            box("drumBlocks", "wood", [0.05, 0.26, 0.08], [0.52, 0.49, -0.35], mirror="x"),
            rod("bandsA", "cord", 0.0018, [0, 0.62, -0.35], [0, 0.655, -0.589], 3, along=run), rod("bandsB", "cord", 0.0018, [0, 0.482, -0.365], [0, 0.648, -0.611], 3, along=run),
            # the wheel, its handle, its cord to the drum's pulley
            hoop("wheelRim", "wood", 0.4, 0.05, 0.05, [0.64, 0.66, 0.16, 90, 90, 0], sides=28), rod("wheelSpokes", "wood", 0.013, [0, 0.03, 0], [0, 0.385, 0], 6, at=[[0.64, 0.66, 0.16, 90, 0, 30 * i] for i in range(0, 12)]),
            rod("wheelHub", "wood", 0.045, [0.6, 0.66, 0.16], [0.68, 0.66, 0.16], 10), rod("wheelAxle", "iron", 0.014, [0.5, 0.66, 0.16], [0.72, 0.66, 0.16], 8), box("wheelPost", "wood", [0.05, 0.62, 0.08], [0.52, 0.62, 0.16]),
            sweep("crank", "iron", [[0.712, 0.66, 0.16], [0.715, 0.72, 0.22], [0.715, 0.77, 0.27]], section=[0.022, 0.01], up=[1, 0, 0]), rod("handle", "wood", 0.016, [0.715, 0.764, 0.264], [0.83, 0.764, 0.264], 8),
            lathe("pulley", "wood", [[0.045, -0.02], [0.034, 0], [0.045, 0.02]], X(0.64, 0.55, -0.35), sides=12),
            rod("driveA", "cord", 0.004, [0.64, 1.076, 0.08], [0.64, 0.59, -0.365], 4), rod("driveB", "cord", 0.004, [0.64, 0.236, 0.14], [0.64, 0.512, -0.352], 4),
            # the clasp: two grooved bars gripping the rovings, on its little wheels
            box("claspFoot", "wood", [1.08, 0.035, 0.06], [0, 1.02, 0.36]), box("claspTop", "wood", [0.98, 0.03, 0.05], [0, 1.056, 0.36]),
            box("claspArms", "wood", [0.05, 0.04, 0.2], [0.52, 1.02, 0.36], mirror="x"), rod("claspWheels", "iron", 0.03, [0.505, 1.0, 0], [0.535, 1.0, 0], 10, at=[[0, 0, 0.28], [0, 0, 0.44]], mirror="x"),
            rod("claspGrip", "wood", 0.018, [-0.12, 1.1, 0.36], [0.12, 1.1, 0.36], 8), box("gripPosts", "wood", [0.02, 0.05, 0.024], [0.1, 1.082, 0.36], mirror="x"),
            # the creel: the bobbins of roving leaning in their two rows
            box("creelBars", "wood", [0.97, 0.035, 0.05], [[0, 0.36, 0.2], [0, 0.36, 0.52]]), box("creelEnds", "wood", [0.05, 0.05, 1.43], [0.495, 0.325, 0.03], mirror="x"),
            *[lathe(f"bobbins{j}", "roving", [[0.008, 0], [0.027, 0.004], [0.029, 0.09], [0.022, 0.15], [0.007, 0.155]], [0, 0.385, z], sides=8, along={"n": 8, "from": [-x0 + d, 0, 0], "to": [x0 - 0.056 + d, 0, 0]}) for j, (z, d) in enumerate(((0.2, 0.0), (0.52, 0.056)))],
            *[rod(f"pins{j}", "iron", 0.004, [0, 0.37, z], [0, 0.57, z], 4, along={"n": 8, "from": [-x0 + d, 0, 0], "to": [x0 - 0.056 + d, 0, 0]}) for j, (z, d) in enumerate(((0.2, 0.0), (0.52, 0.056)))],
            *[rod(f"rovings{j}", "roving", 0.003, [0, 0.53, z + 0.012], [0, 1.038, 0.36 + d2], 4, along={"n": 8, "from": [-x0 + d, 0, 0], "to": [x0 - 0.056 + d, 0, 0]}) for j, (z, d, d2) in enumerate(((0.2, 0.0, -0.01), (0.52, 0.056, 0.01)))],
            rod("yarns", "yarn", 0.0014, [0, 1.038, 0.335], [0, 1.018, -0.6], 3, along=run),
        ], era="1765-1840", region="Europe")


# ---- THE BEAM ENGINE: a rotative engine of the 1780s, about 10 horsepower, the cylinder at -x, the flywheel at +x; `turn`
# is the crank's place
def beam_engine():
    P, Bx, Cy = 3.95, 1.9, 1.9                              # (the beam's pivot, its ends' reach, the shaft's height)
    top, half = 0.4, 0.42                                   # (the bed's top; the sun's and the planet's centres apart)
    flat = [[-2.0, 0.125], [-1.2, 0.23], [0, 0.3], [1.2, 0.23], [2.0, 0.125], [2.09, 0.06], [2.09, -0.06], [2.0, -0.125], [1.2, -0.23], [0, -0.3], [-1.2, -0.23], [-2.0, -0.125], [-2.09, -0.06], [-2.09, 0.06]]
    gear = lambda id_, x, z: [lathe(id_, "iron", [[0, -0.05], [0.185, -0.05], [0.185, 0.05], [0, 0.05]], Z(x, Cy, z), sides=24),
                              box(f"{id_}Teeth", "iron", [0.026, 0.05, 0.098], [x, Cy, z], around={"n": 24, "r": 0.197, "plane": "xy", "start": 0 if id_ == "sun" else 7.5})]
    px = Bx + half
    legs = [beam(f"leg{i}", "frame", [sx * 0.82, top, sz * 0.5], [sx * 0.1, P - 0.16, sz * 0.26], 0.17, 0.15) for i, (sx, sz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)))]
    bar = lambda id_, a, b, r=0.02, mat="steel", **k: rod(id_, mat, r, a, b, 8, **k)
    return item("Beam engine", "machine", "THE STATIONARY BEAM ENGINE, a rotative steam engine of Watt's pattern (the 1780s on), some ten horsepower, 4.3 m high: the lagged cylinder at -x with its steam chests, the piston rod kept upright by the parallel motion's jointed links, the iron beam rocking on its A-frame, the connecting rod down to the sun-and-planet gear that turns the shaft and the heavy flywheel, the centrifugal governor spun off the shaft by a belt and working the throttle, the separate condenser and its air pump in the cold-water cistern. It drove mills, mints, breweries and blast furnaces",
        {}, {"iron": {"pick": ["paint-green", "gunmetal", "paint-black"]}, "frame": {"pick": ["oak", "paint-green"]}, "steel": "steel", "brass": "brass", "lag": "mahogany", "stone": "sandstone", "wood": "oak", "belt": "leather", "water": "#3c5560"}, [
            box("bed", "stone", [5.9, top, 2.1], [0.25, top / 2, -0.25]), box("bedStep", "stone", [6.1, 0.14, 2.3], [0.25, 0.07, -0.25]),
            # the cylinder: lagged staves under brass bands, flanges, the stuffing box; its steam chests and their pipe
            lathe("cylinderFoot", "iron", [[0, top], [0.48, top], [0.48, top + 0.07], [0.37, top + 0.1], [0, top + 0.1]], [-Bx, 0, 0], sides=24),
            lathe("cylinder", "lag", [[0.35, top + 0.1], [0.35, 1.98]], [-Bx, 0, 0], sides=24, caps=False, faceted=True), band("lagBands", "brass", 0.352, 0.045, 0.008, [[-Bx, y, 0] for y in (0.72, 1.24, 1.76)], sides=24),
            lathe("cylinderCap", "iron", [[0.35, 1.96], [0.43, 1.97], [0.43, 2.04], [0.12, 2.07], [0.11, 2.19], [0.07, 2.21], [0, 2.21]], [-Bx, 0, 0], sides=24), rod("capBolts", "steel", 0.016, [0.39, 2.03, 0], [0.39, 2.07, 0], 6, at=[-Bx, 0, 0], around={"n": 10, "r": 0}),
            box("chests", "iron", [0.24, 0.3, 0.34], [[-1.47, 1.86, 0], [-1.47, 0.66, 0]]), bar("steamPipe", [-1.47, 0.8, 0], [-1.47, 1.72, 0], 0.07, "iron"),
            sweep("steamMain", "iron", [[-1.47, 1.9, -0.16], [-1.47, 1.9, -0.45], [-1.5, 1.9, -0.75], [-1.7, 1.9, -0.95], [-2.3, 1.9, -1.0], [-2.66, 1.9, -1.0]], r=0.075, sides=12), rod("mainPost", "iron", 0.05, [-2.5, top, -1.0], [-2.5, 1.84, -1.0], 10),
            lathe("mainFlange", "iron", [[0, 0], [0.12, 0], [0.12, 0.03], [0, 0.03]], X(-2.67, 1.9, -1.0), sides=16),
            bar("pistonRod", [-Bx, 2.15, 0], [-Bx, P - 0.48, 0], 0.032), box("crosshead", "steel", [0.11, 0.1, 0.36], [-Bx, P - 0.48, 0]),
            # the parallel motion: two pairs of links down from the beam, the bar between their feet, the radius rods to the frame
            *[bar(f"link{i}", [x, P + 0.0, 0], [x, P - 0.48, 0], 0.02, at=[[0, 0, 0.14], [0, 0, -0.14]]) for i, x in enumerate((-Bx, -Bx / 2))],
            bar("linkBar", [-Bx, P - 0.48, 0], [-Bx / 2, P - 0.48, 0], 0.018, at=[[0, 0, 0.14], [0, 0, -0.14]]), bar("radiusRods", [-Bx / 2, P - 0.48, 0], [-0.15, P - 0.36, 0], 0.016, at=[[0, 0, 0.17], [0, 0, -0.17]]),
            bar("linkPins", [0, 0, -0.18], [0, 0, 0.18], 0.028, at=[[-Bx, P, 0], [-Bx / 2, P, 0], [-Bx / 2, P - 0.48, 0]]),
            # the beam, its flange round the web, its trunnion in two brass bearings on the A-frame
            plate("beamWeb", "iron", flat, 0.07, [0, P, 0]), sweep("beamFlange", "iron", [[x, P + y, 0] for x, y in flat], section=[0.04, 0.17], up=[0, 0, 1], closed=True, seg=2),
            lathe("beamBoss", "iron", [[0, -0.13], [0.15, -0.13], [0.15, 0.13], [0, 0.13]], Z(0, P, 0), sides=18), rod("trunnion", "steel", 0.055, [0, P, -0.42], [0, P, 0.42], 10), box("trunnionBlocks", "brass", [0.24, 0.16, 0.12], [0, P - 0.02, 0.31], mirror="z"),
            *legs, box("frameHead", "frame", [0.46, 0.14, 0.24], [0, P - 0.15, 0.28], mirror="z"), box("frameTie", "frame", [0.14, 0.13, 0.36], [[-0.13, P - 0.42, 0], [0.13, P - 0.42, 0]]),
            box("frameRails", "frame", [1.12, 0.14, 0.09], [0, 1.65, 0.406], mirror="z"),
            # the connecting rod to the planet, which it carries fast; the sun on the shaft; the link that keeps them in mesh
            bar("rodPin", [Bx, P, -0.17], [Bx, P, 0.17], 0.035), sweep("connectingRod", "iron", [[Bx, P, 0], [Bx + half * 0.5, (P + Cy) / 2, 0], [px, Cy + 0.12, 0]], radii=[0.045, 0.07, 0.05], sides=8), box("rodFork", "iron", [0.05, 0.3, 0.03], [Bx + 0.02, P - 0.1, 0.115, 0, 0, 11], mirror="z"), box("rodBridge", "iron", [0.1, 0.06, 0.26], [Bx + 0.045, P - 0.25, 0, 0, 0, 11]),
            *gear("sun", Bx, 0.0), *gear("planet", px, 0.0), box("meshLink", "steel", [half + 0.12, 0.09, 0.03], [(Bx + px) / 2, Cy, 0.085]), rod("meshPins", "steel", 0.04, [0, Cy, -0.06], [0, Cy, 0.13], 10, at=[[Bx, 0, 0], [px, 0, 0]]),
            rod("shaft", "steel", 0.07, [Bx, Cy, -1.25], [Bx, Cy, 0.03], 12),
            *[p for i, z in enumerate((-0.25, -1.12)) for p in (plate(f"pedestal{i}", "stone" if i < 0 else "iron", [[-0.4, top], [0.4, top], [0.14, Cy - 0.1], [-0.14, Cy - 0.1]], 0.16, [Bx, 0, z]), box(f"bearing{i}", "brass", [0.24, 0.2, 0.15], [Bx, Cy, z]))],
            # the flywheel, six arms to its heavy rim
            lathe("flyRim", "iron", [[1.27, -0.07], [1.43, -0.07], [1.43, 0.07], [1.27, 0.07], [1.27, -0.07]], Z(Bx, Cy, -0.62), sides=48, caps=False), lathe("flyHub", "iron", [[0, -0.13], [0.17, -0.13], [0.17, 0.13], [0, 0.13]], Z(Bx, Cy, -0.62), sides=18),
            box("flyArms", "iron", [0.1, 1.14, 0.07], [Bx, Cy, -0.62], around={"n": 6, "r": 0.72, "plane": "xy", "start": 20}),
            # the governor: belt and pulleys, the spindle, the two balls flown half out, the sleeve's rod along to the throttle
            lathe("governorDrive", "iron", [[0, -0.04], [0.16, -0.04], [0.15, 0], [0.16, 0.04], [0, 0.04]], Z(Bx, Cy, -0.87), sides=18), lathe("governorPulley", "iron", [[0, -0.04], [0.11, -0.04], [0.1, 0], [0.11, 0.04], [0, 0.04]], Z(0.3, 1.45, -0.87), sides=16),
            bar("beltA", [0.3 - 0.03, 1.555, -0.87], [Bx - 0.045, Cy + 0.152, -0.87], 0.012, "belt"), bar("beltB", [0.3 + 0.03, 1.345, -0.87], [Bx + 0.045, Cy - 0.152, -0.87], 0.012, "belt"),
            lathe("governorPost", "iron", [[0, top], [0.13, top], [0.13, top + 0.05], [0.06, top + 0.1], [0.045, 1.3], [0.07, 1.34], [0.07, 1.5], [0.03, 1.56], [0, 1.56]], [0.3, 0, -0.99], sides=14), rod("governorAxle", "steel", 0.02, [0.3, 1.45, -0.99], [0.3, 1.45, -0.86], 8),
            bar("spindle", [0.3, 1.5, -0.99], [0.3, 2.42, -0.99], 0.016), lathe("spindleTop", "brass", [[0.02, 0], [0.04, 0.02], [0.03, 0.05], [0, 0.07]], [0.3, 2.38, -0.99], sides=10),
            *[q for i, s in enumerate((-1, 1)) for q in (bar(f"ballArm{i}", [0.3, 2.38, -0.99], [0.3 + s * 0.29, 2.05, -0.99], 0.011), sphere(f"ball{i}", "brass", 0.075, [0.3 + s * 0.29, 2.05, -0.99], sides=14), bar(f"ballLink{i}", [0.3 + s * 0.17, 2.187, -0.99], [0.3 + s * 0.02, 1.96, -0.99], 0.009))],
            lathe("sleeve", "brass", [[0.018, 0], [0.04, 0], [0.028, 0.03], [0.04, 0.06], [0.018, 0.06]], [0.3, 1.92, -0.99], sides=12, caps=False), bar("throttleRod", [0.28, 1.95, -0.96], [-1.52, 2.0, -0.72], 0.01), box("throttle", "brass", [0.06, 0.14, 0.06], [-1.515, 1.965, -0.72]),
            # the cistern: the condenser and the air pump standing in its water, the pump's rod from the beam, the eduction pipe
            box("cisternSides", "wood", [0.86, 0.72, 0.05], [-0.82, top + 0.36, 0.33], mirror="z"), box("cisternEnds", "wood", [0.05, 0.72, 0.61], [[-1.225, top + 0.36, 0], [-0.415, top + 0.36, 0]]), box("cisternWater", "water", [0.76, 0.02, 0.61], [-0.82, top + 0.62, 0]),
            lathe("airPump", "iron", [[0.13, top], [0.13, 1.22], [0.17, 1.23], [0.17, 1.27], [0.05, 1.3], [0.045, 1.36], [0, 1.36]], [-Bx / 2 + 0.0, 0, 0], sides=16), bar("pumpRod", [-Bx / 2, 1.34, 0], [-Bx / 2, P - 0.48, 0], 0.02),
            lathe("condenser", "iron", [[0.1, top], [0.1, 1.16], [0.06, 1.2], [0, 1.2]], [-0.62, 0, 0.1], sides=14), bar("eduction", [-1.38, 0.66, 0.1], [-0.62, 0.66, 0.1], 0.06, "iron"),
            # the plug rod that the beam works, its tappets knocking the valve handles over
            box("plugRod", "wood", [0.06, 2.66, 0.04], [-1.3, 2.58, 0.13]), box("tappets", "steel", [0.09, 0.05, 0.07], [[-1.33, 1.7, 0.13], [-1.33, 1.34, 0.13]]), bar("plugPin", [-1.3, P - 0.07, 0.0], [-1.3, P - 0.07, 0.16], 0.02),
            *[bar(f"valveHandle{i}", [-1.4, y, 0.13], [-1.18, y + 0.05, 0.13], 0.012) for i, y in enumerate((1.76, 1.28))], bar("handleArbor", [-1.38, 0.78, 0.13], [-1.38, 1.75, 0.13], 0.014),
        ], era="1780-1900", region="Europe, North America")


# ---- THE ARCHIMEDES SCREW: its rotor (components/screw-rotor, along +x, turned about x) laid up a bank in an open trough
def screw_rotor():
    half = 10.3   # (degrees: eighteen laths a turn, each lapping the next)
    sect = [[*reversed(polar(r, a))] for r, a in ((0.05, -half), (0.24, -half), (0.24, half), (0.05, half))]
    return item("Screw rotor", "components", "the turning part of an Archimedes screw, along +x from its foot at the origin: a round shaft, its helix built up of overlapping laths pegged into it, iron journals at the ends and the crank at the top (`crank`) -- turned about x",
        {"crank": 1}, {"wood": {"pick": ["oak", "oak-grey"]}, "iron": "iron"}, [
            rod("shaft", "wood", 0.065, [0, 0, 0], [3.3, 0, 0], 12), rod("journals", "iron", 0.028, [-0.14, 0, 0], [3.5, 0, 0], 8),
            plate("laths", "wood", sect, 0.029, ["0.1 + 0.025 * i", 0, 0, 90, 0, "20 * i"], each=125),
            band("shaftBands", "iron", 0.066, 0.05, 0.006, [X(0.03, 0), X(3.27, 0)], sides=12),
            sweep("crank", "iron", [[3.47, 0, 0], [3.5, 0.16, 0], [3.52, 0.32, 0]], section=[0.045, 0.022], up=[1, 0, 0], when="crank"), rod("handle", "wood", 0.022, [3.5, 0.31, 0], [3.86, 0.31, 0], 8, when="crank"),
        ], era="-250-1900", region="everywhere")


def archimedes_screw():
    a = 27
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    y0 = 0.36
    at = lambda d, h=0.0, z=0.0: [-1.55 + d * c - h * s, y0 + d * s + h * c, z]
    lay = lambda d, **k: [*at(d), *euler([-s, c, 0], [c, s, 0], [0, 0, -1])]   # (a lathe's axis up the slope, its 0 degrees on top)
    R = 0.262
    post = lambda id_, d, z, h=0.0: box(id_, "wood", [0.11, at(d, h)[1], 0.11], [at(d, h)[0], at(d, h)[1] / 2, z], mirror="z")
    return item("Archimedes screw", "tools/farm", "THE ARCHIMEDES SCREW: a helix of wood turned by a crank in a close-fitting trough laid up the bank, each turn of it carrying its own pool of water up to the spout -- raised along the Nile since the third century BC, and since then to drain mines, ships' holds and the Dutch polders. Its foot lies in the water at -x, its crank at the top; the turning part is components/screw-rotor",
        {}, {"wood": {"pick": ["oak-grey", "oak"]}, "iron": "iron", "water": "#4c6a70"}, [
            use("rotor", "components/screw-rotor", [*at(0), 0, 0, a]),
            lathe("trough", "wood", [[R + 0.03, 0.06], [R, 0.06], [R, 3.2], [R + 0.03, 3.2], [R + 0.03, 0.06]], lay(0), arc=[92, 268], sides=16, faceted=True),
            lathe("troughHoops", "iron", [[R + 0.03, -0.025], [R + 0.038, -0.025], [R + 0.038, 0.025], [R + 0.03, 0.025]], [lay(d) for d in (0.3, 1.2, 2.1, 3.0)], arc=[90, 270], sides=16),
            box("lips", "wood", [3.14, 0.05, 0.06], [[*at(1.63, -0.008, sz * (R + 0.02)), 0, 0, a] for sz in (-1, 1)]),
            # the foot's sill and bearing, the head's trestle, the cradle under the trough's middle
            box("footPosts", "wood", [0.1, 0.52, 0.1], [at(-0.08)[0], 0.26, 0.33], mirror="z"), box("footSill", "wood", [0.13, 0.1, 0.9], [at(-0.08)[0], 0.05, 0]), box("footBar", "wood", [0.11, 0.13, 0.62], [at(-0.08)[0], at(-0.08)[1], 0]),
            post("midPosts", 1.65, 0.34), box("midBar", "wood", [0.1, 0.1, 0.78], [at(1.65, -0.345)[0], at(1.65, -0.345)[1], 0]),
            post("headPosts", 3.36, 0.34, 0.1), box("headBar", "wood", [0.11, 0.13, 0.6], [*at(3.36), 0]), box("headSill", "wood", [0.13, 0.1, 0.9], [at(3.36)[0], 0.05, 0]), box("headTie", "wood", [0.08, 0.09, 0.62], [at(3.36)[0], 0.75, 0]),
            *[beam(f"brace{i}", "wood", [at(3.36)[0] - 0.05, 0.9, sz * 0.34], [at(1.65)[0] + 0.05, 0.28, sz * 0.34], 0.07, 0.07) for i, sz in enumerate((-1, 1))], box("longSills", "wood", [3.05, 0.09, 0.09], [0.0, 0.045, 0.34], mirror="z"),
            # the spout at the head, running off to the side
            box("spoutFloor", "wood", [0.42, 0.03, 0.9], [at(3.08, -0.3)[0], at(3.08, -0.3)[1] - 0.09, 0.42]), box("spoutSides", "wood", [0.03, 0.15, 0.9], [[at(3.08, -0.3)[0] + sx * 0.2, at(3.08, -0.3)[1] - 0.03, 0.42] for sx in (-1, 1)]), box("spoutWater", "water", [0.37, 0.012, 0.9], [at(3.08, -0.3)[0], at(3.08, -0.3)[1] - 0.04, 0.421]),
            box("spoutPost", "wood", [0.08, at(3.08, -0.3)[1] - 0.1, 0.08], [at(3.08, -0.3)[0], (at(3.08, -0.3)[1] - 0.1) / 2, 0.8]),
        ], era="-250-1900", region="Egypt, the Mediterranean, the Islamic world, Europe")


# ---- THE TYPEWRITER on the table, the typist at +z: a front-strike office machine of about 1900
def typewriter():
    rows = [(0.118, 0.056, 10, 0.0), (0.097, 0.07, 10, 0.005), (0.076, 0.084, 10, 0.01), (0.055, 0.098, 10, 0.0)]
    side = [[-0.16, 0.014], [0.15, 0.014], [0.158, 0.03], [0.15, 0.048], [0.09, 0.062], [0.045, 0.105], [0.02, 0.145], [-0.06, 0.152], [-0.13, 0.152], [-0.16, 0.12]]
    k = [[x, y, z] for z, y, n, dx in rows for x in [dx - 0.0945 + 0.021 * i for i in range(n)]]
    seg = [(math.radians(200 + 140 * i / 27)) for i in range(28)]
    return item("Typewriter", "tools/office", "THE TYPEWRITER, an office machine of about 1900, when the four rows of keys and the typebars that strike at the front, where the typist sees the line, had become the rule: a black cast frame, round glass-topped keys on their levers, the typebars lying fanned in their basket, the ribbon's two spools, the rubber platen in its carriage with the return lever at the left, a sheet wound in. The typist sits at +z",
        {"sheet": 1}, {"frame": {"pick": ["lacquer-black", "lacquer-black", "paint-maroon"]}, "steel": "steel", "chrome": "chrome", "key": "#efe9d8", "rubber": "rubber", "ribbon": "paint-black", "gold": "gilt", "paper": "#f2eee2", "dark": "mouth-dark"}, [
            # (the sides' outline is in z and y: turned a quarter about the upright)
            plate("sides", "frame", [[-z, y] for z, y in side], 0.02, [0.15, 0, 0, 90, 0, 0], mirror="x"),
            box("frontRail", "frame", [0.3, 0.034, 0.018], [0, 0.031, 0.148]), box("backPlate", "frame", [0.29, 0.12, 0.01], [0, 0.08, -0.153]), box("floor", "frame", [0.29, 0.006, 0.3], [0, 0.02, 0]), box("topPlate", "frame", [0.29, 0.008, 0.08], [0, 0.148, -0.1]),
            sweep("topBar", "frame", [[-0.145, 0.143, 0.012], [-0.06, 0.143, 0.022], [0.06, 0.143, 0.022], [0.145, 0.143, 0.012]], section=[0.026, 0.01], up=[0, 1, 0]), box("nameplate", "gold", [0.12, 0.008, 0.002], [0, 0.031, 0.158]),
            rod("feet", "rubber", 0.014, [0, 0, 0], [0, 0.016, 0], 8, at=[[sx * 0.145, 0, sz * 0.13] for sx in (-1, 1) for sz in (-1, 1)]),
            lathe("keyRings", "chrome", [[0, 0], [0.0088, 0.0006], [0.0088, 0.0036], [0.0074, 0.0042]], k, sides=8, caps=False), lathe("keyTops", "key", [[0.0076, 0.0038], [0, 0.0042]], k, sides=8),
            *[rod(f"levers{j}", "steel", 0.0016, [0, y, z], [0, y - 0.026, z - 0.014], 4, along={"n": n, "from": [dx - 0.0945, 0, 0], "to": [dx + 0.0945, 0, 0]}) for j, (z, y, n, dx) in enumerate(rows)],
            *[box(f"comb{j}", "steel", [0.2, 0.004, 0.012], [dx, y - 0.0265, z - 0.0145]) for j, (z, y, n, dx) in enumerate(rows)], box("combSides", "steel", [0.004, 0.05, 0.09], [0.105, 0.048, 0.07], mirror="x"), box("combShelf", "frame", [0.29, 0.01, 0.09], [0, 0.026, 0.075]),
            box("spaceBar", "frame", [0.13, 0.008, 0.013], [0, 0.046, 0.139]), rod("spaceArms", "steel", 0.002, [0.05, 0.045, 0.138], [0.05, 0.03, 0.118], 4, mirror="x"),
            # the basket: the typebars lying round their segment, heads up toward the printing point
            lathe("segment", "steel", [[0.055, 0], [0.062, 0], [0.062, 0.012], [0.055, 0.012], [0.055, 0]], [0, 0.135, 0.0, 0, 62, 0], arc=[15, 165], sides=18),
            *[rod(f"typebar{i}", "steel", 0.0013, [0.058 * math.cos(t), 0.137 + 0.058 * math.sin(t) * 0.88, 0.006 - 0.058 * math.sin(t) * 0.47 * -1 - 0.0], [0.018 * math.cos(t), 0.141 + 0.018 * math.sin(t) * 0.88, 0.005 + 0.018 * math.sin(t) * 0.47], 3) for i, t in enumerate(seg)],
            lathe("spools", "ribbon", [[0, 0], [0.026, 0], [0.026, 0.002], [0.019, 0.003], [0.019, 0.012], [0.026, 0.013], [0.026, 0.015], [0, 0.016]], [0.095, 0.152, -0.01], sides=16, mirror="x"), rod("spoolNuts", "chrome", 0.005, [0.095, 0.166, -0.01], [0.095, 0.174, -0.01], 8, mirror="x"),
            box("ribbon", "ribbon", [0.15, 0.011, 0.001], [0, 0.166, -0.03]), box("ribbonGuides", "chrome", [0.004, 0.024, 0.006], [0.02, 0.162, -0.031], mirror="x"),
            # the carriage on its rail: platen, knobs, paper table, bail, the return lever
            box("carriageRail", "steel", [0.38, 0.012, 0.03], [0, 0.158, -0.1]), box("carriage", "frame", [0.33, 0.014, 0.07], [0, 0.171, -0.085]), plate("carriageEnds", "frame", [[-0.02, 0], [0.055, 0], [0.05, 0.035], [0.02, 0.046], [-0.01, 0.036]], 0.008, [0.165, 0.166, -0.052, 90, 0, 0], mirror="x"),
            rod("platen", "rubber", 0.019, [-0.16, 0.19, -0.055], [0.16, 0.19, -0.055], 16), rod("platenShaft", "steel", 0.004, [-0.2, 0.19, -0.055], [0.2, 0.19, -0.055], 6), lathe("knobs", "rubber", [[0, 0], [0.014, 0], [0.016, 0.004], [0.016, 0.016], [0, 0.018]], [X(0.18, 0.19, -0.055), [-0.18, 0.19, -0.055, 0, 0, 90]], sides=12),
            box("paperTable", "frame", [0.26, 0.055, 0.004], [0, 0.212, -0.092, 0, -24, 0]), rod("bail", "chrome", 0.0025, [-0.15, 0.206, -0.036], [0.15, 0.206, -0.036], 6), rod("bailArms", "chrome", 0.002, [0.15, 0.206, -0.036], [0.158, 0.19, -0.055], 5, mirror="x"),
            sweep("returnLever", "chrome", [[-0.168, 0.196, -0.06], [-0.19, 0.208, -0.03], [-0.198, 0.212, 0.015]], section=[0.009, 0.0022], up=[0, 1, 0]), lathe("bell", "chrome", [[0.02, 0], [0.018, 0.008], [0.008, 0.014], [0, 0.015]], [0.06, 0.08, -0.16, 0, -90, 0], sides=14),
            sweep("sheet", "paper", [[0, 0.172, -0.044], [0, 0.184, -0.0352], [0, 0.198, -0.0375], [0, 0.208, -0.048], [0, 0.25, -0.078], [0, 0.33, -0.118]], section=[0.21, 0.0007], up=[0, 0, 1], when="sheet", seg=3),
        ], era="1895-1985", region="everywhere")


# ---- THE PHONOGRAPH (`style`): a DISC machine (the gramophone: a record on its turntable, the tone arm into a ribbed
# flower horn) or a CYLINDER one (the wax cylinder on its mandrel, a small black horn on a crane); wound at +x, the horn to +z
def phonograph():
    Ds, Cy = {"style": "disc"}, {"style": "cylinder"}
    d = [0, 0.5, 0.866]                                      # (the flower horn rises forward at 30 degrees)
    elbow = [0, 0.315, -0.135]
    flare = [[0.017, 0], [0.022, 0.1], [0.033, 0.2], [0.055, 0.3], [0.092, 0.39], [0.145, 0.46], [0.205, 0.5], [0.235, 0.505]]
    hc = [0, 0.16, 1]; h0 = [0.03, 0.255, 0.045]
    frame = lambda w, dp, h, when: [box("plinth", "wood", [w + 0.04, 0.03, dp + 0.04], [0, 0.021, 0], when=when), box("case", "wood", [w, h - 0.05, dp], [0, 0.036 + (h - 0.05) / 2, 0], when=when), box("lidBoard", "wood", [w + 0.03, 0.02, dp + 0.03], [0, h - 0.004, 0], when=when),
                                     box("panel", "trim", [w * 0.7, (h - 0.05) * 0.5, 0.006], [0, 0.036 + (h - 0.05) / 2, dp / 2 + 0.002], when=when)]
    crank = lambda x, y, when: [sweep("crank", "metal", [[x, y, 0], [x + 0.05, y, 0], [x + 0.065, y - 0.02, 0.01], [x + 0.065, y - 0.07, 0.04]], r=0.005, sides=6, when=when), rod("crankKnob", "wood", 0.011, [x + 0.06, y - 0.07, 0.04], [x + 0.115, y - 0.07, 0.04], 8, when=when)]
    suffix = lambda parts, s: [{**p, "id": p["id"] + s} for p in parts]
    return item("Phonograph", "furniture/music", "THE PHONOGRAPH WITH ITS HORN, sound kept and given back by a clockwork motor wound with a crank (+x): the disc machine of about 1905 (style disc: a shellac record on the turntable, the needle in its sound box at the end of the tone arm, the ribbed flower horn opening forward over an oak case) or the cylinder machine before it (cylinder: a wax cylinder on its mandrel, the reproducer carried along by the feed screw, a black horn with a brass bell on a crane)",
        {"style": {"pick": ["disc", "disc", "cylinder"]}},
        {"wood": {"pick": ["oak", "mahogany", "walnut"]}, "trim": {"pick": ["walnut", "mahogany"]}, "metal": {"pick": ["steel", "brass"]}, "horn": {"pick": ["brass", "paint-maroon", "paint-navy", "paint-green"]}, "black": "lacquer-black", "brass": "brass", "record": "#17161a", "label": {"pick": ["paint-red", "gilt", "paint-navy"]}, "felt": "velvet-green", "wax": {"pick": ["#5a3a22", "#1d1c1f"]}}, [
            rod("feetD", "wood", 0.016, [0.16, 0, 0.16], [0.16, 0.01, 0.16], 8, mirror="x", when=Ds), rod("feetD2", "wood", 0.016, [0.16, 0, -0.16], [0.16, 0.01, -0.16], 8, mirror="x", when=Ds),
            *suffix(frame(0.34, 0.34, 0.19, Ds), "D"), *suffix(crank(0.165, 0.11, Ds), "D"),
            lathe("turntable", "felt", [[0, 0], [0.122, 0], [0.122, 0.01], [0, 0.01]], [0, 0.202, 0.02], sides=28, when=Ds), rod("turnSpindle", "metal", 0.0035, [0, 0.195, 0.02], [0, 0.228, 0.02], 6, when=Ds),
            lathe("record", "record", [[0, 0], [0.126, 0], [0.126, 0.0022], [0, 0.0022]], [0, 0.2121, 0.02], sides=32, when=Ds), lathe("recordLabel", "label", [[0.04, 0], [0, 0]], [0, 0.2148, 0.02], sides=18, when=Ds),
            # the back bracket carrying the horn's elbow, the tone arm swung in over the record, the sound box on its edge
            sweep("bracket", "metal", [[0, 0.12, -0.172], [0, 0.17, -0.2], [0, 0.25, -0.2], [0, 0.295, -0.165], [0, 0.3, -0.14]], radii=[0.02, 0.016, 0.014, 0.014, 0.016], sides=8, when=Ds), lathe("bracketPad", "metal", [[0.03, 0], [0.03, 0.008], [0.018, 0.016]], [0, 0.12, -0.171, 0, -90, 0], sides=12, when=Ds),
            lathe("elbow", "metal", [[0, -0.05], [0.014, -0.045], [0.02, -0.03], [0.021, 0.0], [0.02, 0.02]], toward(elbow, d), sides=12, when=Ds),
            sweep("toneArm", "metal", [[0, 0.3, -0.145], [0.012, 0.272, -0.132], [0.05, 0.257, -0.1], [0.085, 0.254, -0.04], [0.082, 0.252, 0.0]], radii=[0.014, 0.012, 0.0105, 0.0095, 0.009], sides=8, when=Ds),
            lathe("soundBox", "metal", [[0, -0.008], [0.022, -0.008], [0.025, -0.004], [0.025, 0.004], [0.02, 0.008], [0, 0.007]], [0.08, 0.24, 0.018, 20, 90, 0], sides=18, when=Ds), rod("needle", "metal", 0.0012, [0.08, 0.224, 0.022], [0.078, 0.2143, 0.03], 4, when=Ds),
            lathe("horn", "horn", flare, toward(elbow, d), sides=40, caps=False, double=True, smooth=True, ribs=[10, 0.09], when=Ds),
            # the cylinder machine
            rod("feetC", "wood", 0.014, [0.14, 0, 0.09], [0.14, 0.01, 0.09], 8, mirror="x", when=Cy), rod("feetC2", "wood", 0.014, [0.14, 0, -0.09], [0.14, 0.01, -0.09], 8, mirror="x", when=Cy),
            *suffix(frame(0.32, 0.22, 0.165, Cy), "C"), *suffix(crank(0.155, 0.1, Cy), "C"),
            box("bedplate", "black", [0.26, 0.012, 0.17], [0, 0.176, 0], when=Cy), plate("standards", "black", [[-0.035, 0], [0.035, 0], [0.016, 0.062], [-0.016, 0.062]], 0.014, [[sx * 0.11, 0.18, 0.02, 90, 0, 0] for sx in (-1, 1)], when=Cy),
            rod("mandrelShaft", "metal", 0.006, [-0.14, 0.225, 0.02], [0.13, 0.225, 0.02], 8, when=Cy), rod("cylinder", "wax", 0.028, [-0.06, 0.225, 0.02], [0.05, 0.225, 0.02], 24, when=Cy), rod("mandrel", "metal", 0.0235, [-0.066, 0.225, 0.02], [0.066, 0.225, 0.02], 16, when=Cy),
            lathe("drivePulley", "metal", [[0, 0], [0.026, 0], [0.023, 0.006], [0.026, 0.012], [0, 0.012]], X(-0.137, 0.225, 0.02), sides=14, when=Cy), rod("feedScrew", "metal", 0.005, [-0.11, 0.225, -0.035], [0.11, 0.225, -0.035], 8, when=Cy), box("screwBlocks", "black", [0.014, 0.05, 0.02], [0.11, 0.202, -0.035], mirror="x", when=Cy),
            box("carrier", "metal", [0.03, 0.012, 0.09], [0.03, 0.262, 0.0], when=Cy), rod("carrierNut", "metal", 0.01, [0.016, 0.23, -0.035], [0.044, 0.23, -0.035], 8, when=Cy), box("carrierArm", "metal", [0.014, 0.036, 0.01], [0.03, 0.247, -0.035], when=Cy), lathe("reproducer", "metal", [[0, 0], [0.018, 0], [0.018, 0.012], [0.008, 0.016], [0.008, 0.03]], [0.03, 0.2535, 0.02], sides=14, when=Cy),
            sweep("hornNeck", "black", [[0.03, 0.28, 0.02], [0.03, 0.296, 0.022], [0.03, 0.303, 0.036], [0.03, 0.306, 0.055]], r=0.0095, sides=8, when=Cy),
            lathe("hornC", "black", [[0.0095, 0], [0.016, 0.1], [0.032, 0.24], [0.056, 0.36]], toward([0.03, 0.306, 0.05], hc), sides=20, caps=False, double=True, smooth=True, when=Cy),
            lathe("hornBell", "brass", [[0.055, 0.355], [0.075, 0.4], [0.098, 0.425], [0.102, 0.424]], toward([0.03, 0.306, 0.05], hc), sides=24, caps=False, double=True, smooth=True, when=Cy),
            sweep("crane", "metal", [[0.03, 0.03, 0.118], [0.03, 0.035, 0.2], [0.03, 0.14, 0.29], [0.03, 0.34, 0.31], [0.03, 0.45, 0.3], [0.03, 0.455, 0.275]], r=0.004, sides=6, when=Cy), rod("craneChain", "metal", 0.0018, [0.03, 0.455, 0.275], [0.03, 0.365, 0.275], 4, when=Cy),
        ], era="1888-1935", region="everywhere")


# ==== MEASURE, SIGHT AND LIGHT =====================================================================================
# ---- THE BALANCE SCALES on their stand, the weigher at +z: `tilt` degrees the beam stands off the level (+: the goods' pan,
# at +x, risen); the pans hang plumb whatever it does
def balance_scales():
    L, yb = 0.2, 0.47
    dy = lambda s: f"{yb} + {s * L} * sin(tilt * {D2R})"
    px = lambda s: f"{s * L} * cos(tilt * {D2R})"
    pans = []
    for n, s in (("L", -1), ("R", 1)):
        pans += [lathe(f"pan{n}", "brass", shell([[0.03, 0.002], [0.055, 0.008], [0.072, 0.02], [0.076, 0.026]], 0.0022, 0.0042), [px(s), f"{dy(s)} - 0.27", 0], sides=22, smooth=True),
                 *[rod(f"chain{n}{i}", "brass", 0.0015, [0, -0.025, 0], [*polar(0.075, 90 + 120 * i, -0.245)], 4, at=[px(s), dy(s), 0]) for i in range(3)],
                 sweep(f"hook{n}", "brass", [[0, 0.008, 0], [0.007, 0.0, 0], [0.0, -0.012, 0], [-0.006, -0.018, 0], [0, -0.026, 0]], r=0.0018, sides=5, at=[px(s), dy(s), 0])]
    weights = [(-0.1, 0.011, 0.02), (-0.065, 0.0135, 0.026), (-0.022, 0.016, 0.032), (0.026, 0.019, 0.038)]
    w = lambda r, h: [[0, 0], [r, 0], [r, h * 0.62], [r * 0.45, h * 0.7], [r * 0.4, h * 0.78], [r * 0.62, h * 0.9], [r * 0.4, h], [0, h]]
    return item("Balance scales", "tools/trade", "THE BALANCE, the merchant's and the apothecary's equal-armed scales: a slender beam on its knife edge at the head of a turned brass column, the pointer before its scale plate, two pans hanging plumb on three chains each -- coin in one, weights in the other -- and the set of weights standing on the box, its little drawer for the smallest. Egypt weighed on the same beam three thousand years before. `tilt` is how far the beam stands off the level",
        {"tilt": [-7, 7]}, {"wood": {"pick": ["walnut", "mahogany", "oak"]}, "brass": {"pick": ["brass", "brass", "bronze"]}, "steel": "steel", "coin": {"pick": ["gold", "silver"]}, "plate": "ivory"}, [
            box("base", "wood", [0.44, 0.06, 0.2], [0, 0.04, 0]), box("plinth", "wood", [0.47, 0.014, 0.23], [0, 0.013, 0]), box("top", "wood", [0.46, 0.012, 0.22], [0, 0.074, 0]), sphere("feet", "brass", 0.01, [[sx * 0.2, 0.01, sz * 0.09] for sx in (-1, 1) for sz in (-1, 1)], sides=8),
            box("drawerFront", "wood", [0.2, 0.036, 0.008], [0, 0.041, 0.102]), sphere("drawerKnob", "brass", 0.006, [0, 0.041, 0.112], sides=8),
            lathe("column", "brass", [[0, 0.08], [0.04, 0.08], [0.042, 0.088], [0.022, 0.1], [0.012, 0.12], [0.014, 0.16], [0.009, 0.2], [0.008, 0.33], [0.013, 0.36], [0.009, 0.38], [0.008, 0.44], [0.014, 0.452], [0.014, 0.46], [0, 0.46]], sides=14),
            box("fork", "brass", [0.012, 0.034, 0.005], [0, yb, 0.012], mirror="z"), rod("knifeEdge", "steel", 0.003, [0, yb, -0.017], [0, yb, 0.017], 4), lathe("finial", "brass", [[0.006, 0], [0.01, 0.008], [0.004, 0.018], [0.008, 0.026], [0, 0.036]], [0, yb + 0.03, 0], sides=10), box("forkTop", "brass", [0.014, 0.007, 0.034], [0, yb + 0.02, 0]),
            plate("beam", "brass", [[-L - 0.006, 0.004], [-0.12, 0.005], [-0.03, 0.012], [0, 0.016], [0.03, 0.012], [0.12, 0.005], [L + 0.006, 0.004], [L + 0.006, -0.004], [0.12, -0.004], [0.03, -0.008], [0, -0.01], [-0.03, -0.008], [-0.12, -0.004], [-L - 0.006, -0.004]], 0.006, [0, yb, 0, 0, 0, "tilt"]),
            plate("pointer", "steel", [[-0.003, -0.005], [0.003, -0.005], [0.0006, -0.105], [-0.0006, -0.105]], 0.0015, [0, yb, 0.0155, 0, 0, "tilt"]), plate("scalePlate", "plate", [[-0.022, 0.352], [0.022, 0.352], [0.019, 0.373], [0, 0.377], [-0.019, 0.373]], 0.002, [0, 0, 0.0138]), box("scaleLug", "brass", [0.01, 0.008, 0.01], [0, 0.36, 0.0078]),
            *pans,
            lathe("coins", "coin", [[0, 0], [0.011, 0], [0.011, 0.0022], [0, 0.0022]], [[f"{px(1)} + {x}", f"{dy(1)} - {round(0.2655 - y, 4)}", z, 0, t, 0] for x, y, z, t in ((0, 0, 0, 0), (0.016, 0.0005, 0.01, 4), (-0.014, 0.0005, 0.012, 3), (0.004, 0.0024, -0.006, 5), (-0.004, 0.0046, 0.008, -3), (0.006, 0.0068, 0.0, 4))], sides=12),
            lathe("panWeight", "brass", w(0.016, 0.032), [px(-1), f"{dy(-1)} - 0.2655", 0], sides=12),
            *[lathe(f"weight{i}", "brass", w(r, h), [x - 0.07, 0.0798, 0.065], sides=12) for i, (x, r, h) in enumerate(weights)],
        ], era="-500-1950", region="everywhere")


# ---- THE HOURGLASS: two blown bulbs bound at the neck between turned boards, the sand half run
def hourglass():
    half = [[0.0035, 0], [0.006, 0.006], [0.022, 0.024], [0.036, 0.046], [0.04, 0.066], [0.036, 0.086], [0.03, 0.094]]
    H = 0.125
    bulb = lambda s: [[r, H + s * y] for r, y in half]
    return item("Hourglass", "tools/household", "THE HOURGLASS, a sand-glass of a quarter of an hour: two blown bulbs meeting at a narrow neck, bound there with waxed thread, in a frame of two turned boards and four balusters, the sand half run through. At sea from the fourteenth century for the watches and the log line, then in the pulpit, the study and the kitchen",
        {}, {"wood": {"pick": ["walnut", "oak", "cherry", "ebony"]}, "glass": "window-glass", "sand": {"pick": ["#d9b77c", "#e6dcc4", "#b9704a"]}, "thread": "cord-red"}, [
            lathe("boards", "wood", [[0, 0], [0.06, 0], [0.064, 0.005], [0.064, 0.012], [0.056, 0.02], [0, 0.02]], [[0, 0, 0], [0, 2 * H, 0, 0, 180, 0]], sides=20),
            lathe("posts", "wood", [[0.005, 0.018], [0.0068, 0.03], [0.0042, 0.045], [0.0065, 0.075], [0.0042, 0.105], [0.0072, 0.125], [0.0042, 0.145], [0.0065, 0.175], [0.0042, 0.205], [0.0068, 0.22], [0.005, 0.232]], [0, 0, 0], sides=8, around={"n": 4, "r": 0.05, "start": 45}),
            lathe("glassTop", "glass", bulb(1), sides=18, caps=False, smooth=True), lathe("glassFoot", "glass", bulb(-1), sides=18, caps=False, smooth=True),
            lathe("collars", "wood", [[0.036, 0.019], [0.034, 0.032], [0.029, 0.032]], [[0, 0, 0], [0, 2 * H, 0, 0, 180, 0]], sides=16, caps=False),
            lathe("binding", "thread", [[0.0045, -0.007], [0.008, -0.004], [0.008, 0.004], [0.0045, 0.007]], [0, H, 0], sides=12),
            lathe("sandTop", "sand", [[0.003, H + 0.001], [0.005, H + 0.006], [0.021, H + 0.0245], [0.033, H + 0.0435], [0.03, H + 0.0435], [0, H + 0.036]], sides=16, caps=False),
            lathe("sandFoot", "sand", [[0, H - 0.0935], [0.0285, H - 0.0935], [0.0345, H - 0.086], [0.0365, H - 0.076], [0, H - 0.05]], sides=16), rod("stream", "sand", 0.0007, [0, H - 0.052, 0], [0, H + 0.002, 0], 4),
        ], era="1300-2030", region="everywhere")


# ---- THE KEROSENE LAMP (`style`): a TABLE lamp (a glass font on its foot, the brass burner and its wick wheel, the
# chimney, an opal shade) or a HURRICANE lantern (the tubes that feed it air, its globe under a wire guard, the bail)
def kerosene_lamp():
    T, Hl = {"style": "table"}, {"style": "hurricane"}
    flame = lambda y, r, **k: lathe("flame" + k.pop("n"), "flame", [[r * 0.6, 0], [r, r * 1.1], [r * 0.7, r * 2.6], [0, r * 4.4]], [0, y, 0], sides=8, smooth=True, **k)
    fire = lambda y, w: {"role": "fire", "at": [0, y, 0], "when": w, "data": {"r": 0.02, "h": 0.05, "candle": 1}}
    return item("Kerosene lamp", "tools/household", "THE KEROSENE LAMP, the light of the later nineteenth century wherever the gas main did not reach, from 1853 on: a table lamp (style table: the oil in a glass font on its foot, a flat wick raised by the little wheel, the tall chimney that draws the flame up bright, an opal glass shade) or the hurricane lantern of barns, railways and ships (hurricane: two tubes feeding the burner warmed air so that no gust puts it out, the globe in its wire guard, a bail to carry it by)",
        {"style": {"pick": ["table", "table", "hurricane"]}},
        {"brass": "brass", "font": {"pick": ["glass-green", "glass-blue", "glass-red", "glass-light"]}, "foot": {"pick": ["brass", "bronze", "marble"]}, "glass": "window-glass", "shade": {"pick": ["#f1ead8", "#3f6b4c", "#f1ead8"]}, "tin": {"pick": ["paint-red", "paint-blue", "paint-black", "pewter"]}, "wire": "steel", "wick": "linen", "flame": "#ffcf70", "grip": "pine"}, [
            lathe("foot", "foot", [[0, 0], [0.068, 0], [0.068, 0.012], [0.05, 0.022], [0.024, 0.04], [0.015, 0.07], [0.02, 0.085], [0.015, 0.1], [0.024, 0.116], [0, 0.116]], sides=20, when=T),
            lathe("font", "font", [[0.02, 0.114], [0.05, 0.126], [0.066, 0.15], [0.064, 0.172], [0.045, 0.19], [0.02, 0.196], [0, 0.196]], sides=20, smooth=True, when=T),
            lathe("collar", "brass", [[0.021, 0.193], [0.023, 0.2], [0.02, 0.208], [0.03, 0.214], [0.032, 0.232], [0.027, 0.236], [0.016, 0.25], [0.011, 0.252], [0, 0.252]], sides=16, when=T), rod("prongs", "brass", 0.0016, [0.0305, 0.23, 0], [0.0305, 0.252, 0], 4, around={"n": 4, "r": 0}, when=T),
            rod("wickStem", "brass", 0.0018, [0.02, 0.222, 0], [0.062, 0.222, 0], 5, when=T), lathe("wickWheel", "brass", [[0, 0], [0.011, 0], [0.011, 0.004], [0, 0.004]], X(0.06, 0.222), sides=12, when=T), box("wick", "wick", [0.016, 0.01, 0.003], [0, 0.2555, 0], when=T),
            flame(0.259, 0.008, n="T", when=T),
            lathe("chimney", "glass", [[0.028, 0.236], [0.028, 0.25], [0.037, 0.275], [0.036, 0.295], [0.022, 0.335], [0.018, 0.4], [0.02, 0.475]], sides=18, caps=False, smooth=True, when=T),
            lathe("shade", "shade", [[0.108, 0.285], [0.106, 0.292], [0.08, 0.345], [0.044, 0.39], [0.032, 0.4], [0.033, 0.41]], sides=24, caps=False, double=True, smooth=True, when=T), lathe("shadeRing", "brass", [[0.103, 0.286], [0.109, 0.283], [0.109, 0.288]], sides=24, caps=False, double=True, when=T),
            rod("shadeArms", "brass", 0.0016, [0.03, 0.232, 0], [0.104, 0.287, 0], 4, around={"n": 3, "r": 0, "start": 60}, when=T),
            # the hurricane lantern
            lathe("tank", "tin", [[0, 0], [0.072, 0], [0.076, 0.004], [0.076, 0.03], [0.066, 0.044], [0.04, 0.052], [0, 0.052]], sides=20, when=Hl), lathe("fillerCap", "wire", [[0.012, 0], [0.012, 0.008], [0, 0.01]], [0.045, 0.048, 0.02], sides=10, when=Hl),
            lathe("burner", "tin", [[0.04, 0.05], [0.04, 0.068], [0.05, 0.072], [0.05, 0.08], [0.03, 0.084], [0.016, 0.098], [0, 0.098]], sides=16, when=Hl), box("wickH", "wick", [0.016, 0.01, 0.003], [0, 0.102, 0], when=Hl), flame(0.106, 0.008, n="H", when=Hl),
            lathe("globe", "glass", [[0.04, 0.082], [0.05, 0.1], [0.054, 0.13], [0.048, 0.165], [0.036, 0.192]], sides=18, caps=False, smooth=True, when=Hl), lathe("cap", "tin", [[0.038, 0.188], [0.044, 0.192], [0.044, 0.2], [0.03, 0.212], [0.03, 0.238], [0.042, 0.244], [0.036, 0.256], [0, 0.264]], sides=16, when=Hl),
            sweep("airTubes", "tin", [[0.066, 0.022, 0], [0.084, 0.05, 0], [0.088, 0.12, 0], [0.084, 0.2, 0], [0.066, 0.236, 0], [0.028, 0.24, 0]], radii=[0.011, 0.011, 0.01, 0.01, 0.01, 0.009], sides=8, mirror="x", when=Hl),
            ring_wire("guardTop", 0.055, 0.155, Hl), ring_wire("guardFoot", 0.058, 0.118, Hl), rod("guardTies", "wire", 0.0016, [0.056, 0.118, 0], [0.08, 0.118, 0], 4, at=[[0, 0, 0], [0, 0.037, 0]], mirror="x", when=Hl),
            sweep("lifter", "wire", [[0.088, 0.09, 0.006], [0.07, 0.085, 0.03], [0.05, 0.078, 0.02]], r=0.0018, sides=5, when=Hl),
            sweep("bail", "wire", [[-0.094, 0.17, 0], [-0.1, 0.22, 0], [-0.085, 0.31, 0], [0, 0.35, 0], [0.085, 0.31, 0], [0.1, 0.22, 0], [0.094, 0.17, 0]], r=0.0022, sides=6, when=Hl), rod("bailGrip", "grip", 0.0075, [-0.035, 0.35, 0], [0.035, 0.35, 0], 8, when=Hl),
        ], markers=[fire(0.275, T), fire(0.12, Hl)], era="1853-1950", region="everywhere")


def ring_wire(id_, r, y, when):
    return hoop(id_, "wire", r, 0.0028, 0.0028, [0, y, 0], sides=16, when=when)


# ---- THE TELESCOPE: a refractor on its tripod, looking up toward +x at 28 degrees, the observer at -x
def telescope():
    P, a = [0, 1.42, 0], 28
    d = [math.cos(math.radians(a)), math.sin(math.radians(a)), 0]; up = [-d[1], d[0], 0]
    at = lambda s, o=0.0, z=0.0: [P[i] + d[i] * s + up[i] * o + (z if i == 2 else 0) for i in range(3)]
    tube = [[0.032, -0.52], [0.036, -0.5], [0.036, -0.47], [0.041, -0.46], [0.041, 0.58], [0.045, 0.585], [0.045, 0.6], [0.043, 0.602], [0.049, 0.604], [0.049, 0.74], [0.046, 0.742]]
    return item("Telescope", "tools/science", "THE ASTRONOMER'S TELESCOPE, a refractor of the nineteenth century on its tripod, 2 m at the glass: a long brass tube with the dew cap before its objective, the rack and its milled heads drawing the eyepiece out at -x, a little finder along the top, the fork turning on the tripod's head and the steadying rod down to it. Looking up toward +x. Spyglass and observatory instrument alike come down from the Dutch spectacle makers' of 1608",
        {}, {"brass": {"pick": ["brass", "brass", "bronze"]}, "tube": {"pick": ["brass", "paint-white", "mahogany", "brass"]}, "wood": {"pick": ["mahogany", "walnut", "oak"]}, "iron": "iron", "steel": "steel", "glass": "glass-blue", "dark": "mouth-dark"}, [
            lathe("tube", "tube", tube[3:5], toward(P, d), sides=22, caps=False), lathe("tail", "brass", [[0.02, -0.535]] + tube[:4], toward(P, d), sides=20, caps=False), lathe("dewCap", "brass", tube[4:] + [[0.046, 0.62]], toward(P, d), sides=22, caps=False, double=True),
            lathe("objective", "glass", [[0.045, 0.625], [0.03, 0.63], [0, 0.633]], toward(P, d), sides=20, caps=False, smooth=True), band("tubeRings", "brass", 0.0412, 0.012, 0.003, [toward(at(s), d) for s in (-0.25, 0.3)], sides=20),
            lathe("drawTube", "brass", [[0.019, -0.535], [0.019, -0.63], [0.024, -0.632], [0.024, -0.65], [0.016, -0.655], [0.016, -0.69], [0.02, -0.695], [0.02, -0.71], [0, -0.712]][::-1], toward(P, d), sides=16), lathe("eyeHole", "dark", [[0.006, -0.7125], [0, -0.7125]][::-1], toward(P, d), sides=10, double=True),
            rod("focusAxle", "steel", 0.004, at(-0.49, -0.04, -0.045), at(-0.49, -0.04, 0.045), 6), lathe("focusHeads", "brass", [[0, 0], [0.014, 0], [0.014, 0.01], [0, 0.01]], [Z(*at(-0.49, -0.04, 0.035)), Z(*at(-0.49, -0.04, -0.045))], sides=14), box("rackBox", "brass", [0.05, 0.02, 0.03], [*at(-0.49, -0.036), 0, 0, a]),
            lathe("finder", "brass", [[0, -0.17], [0.007, -0.17], [0.007, -0.13], [0.0105, -0.125], [0.0105, 0.05], [0.014, 0.06], [0.014, 0.09], [0.011, 0.09], [0, 0.082]], toward(at(-0.3, 0.066), d), sides=12), box("finderFeet", "brass", [0.01, 0.024, 0.01], [[*at(s, 0.05), 0, 0, a] for s in (-0.4, -0.27)]),
            # the fork on its turning head, the clamp; the steadying rod from the tube's tail to the head
            lathe("head", "brass", [[0, 1.2], [0.062, 1.2], [0.066, 1.21], [0.066, 1.23], [0.034, 1.245], [0.022, 1.26], [0.022, 1.325], [0.032, 1.33], [0, 1.335]], sides=18), sweep("fork", "brass", [[0, 1.42, -0.06], [0, 1.37, -0.06], [0, 1.335, -0.03], [0, 1.332, 0], [0, 1.335, 0.03], [0, 1.37, 0.06], [0, 1.42, 0.06]], section=[0.032, 0.012], up=[0, 0, 1]),
            rod("trunnion", "brass", 0.012, [0, 1.42, -0.074], [0, 1.42, 0.074], 10), lathe("clampHeads", "brass", [[0, 0], [0.017, 0], [0.017, 0.008], [0, 0.01]], [Z(0, 1.42, 0.072)], sides=12), rod("steadyRod", "brass", 0.006, at(-0.33, -0.044), [0.0, 1.25, 0], 7),
            lathe("headWood", "wood", [[0, 1.13], [0.075, 1.13], [0.085, 1.15], [0.085, 1.19], [0.07, 1.2], [0, 1.2]], sides=18), *tripod("leg", "wood", 1.17, 1.17, 0.5, r=0.018, head=0.066, start=0),
            lathe("shelf", "wood", [[0, 0], [0.13, 0], [0.13, 0.014], [0, 0.014]], [0, 0.62, 0], sides=3),
        ], era="1700-1930", region="everywhere")


# ---- THE SEXTANT, held in the right hand, its telescope looking ahead along +x; the scale's arc at the foot, its
# handle on the right (+z), the mirrors on the left (-z)
def sextant():
    top, R = [0.0, 0.1], 0.178
    p = lambda r, a: [top[0] + r * math.sin(math.radians(a)), top[1] - r * math.cos(math.radians(a))]   # (a: degrees off the plumb, + ahead)
    arc_ = lambda r0, r1, a0, a1, n=14: [p(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [p(r0, a1 - (a1 - a0) * i / n) for i in range(n + 1)]
    limb = lambda id_, a, b, w=0.009, mat="frame": (lambda u, v: box(id_, mat, [math.dist(u, v), w, 0.006], [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2, 0, 0, 0, math.degrees(math.atan2(v[1] - u[1], v[0] - u[0]))]))(p(*a), p(*b))
    ix = 9   # (where the index arm stands on the arc)
    hx, hy = p(0.085, 34); tx, ty = p(0.085, -34)
    ray = ty
    return item("Sextant", "tools/science", "THE SEXTANT (1757 on), the navigator's: held in the right hand, it brings the sun's picture down to the horizon and reads the angle off the arc at its foot -- a lattice frame of brass with a silvered limb of sixty degrees, the index arm turning about the top and carrying the index mirror, the half-silvered horizon glass ahead, the small telescope looking through it, coloured shades to turn in before the sun, a wooden handle behind",
        {}, {"frame": {"pick": ["brass", "lacquer-black", "brass"]}, "brass": "brass", "limb": "silver", "mirror": "chrome", "wood": {"pick": ["ebony", "mahogany"]}, "red": "glass-red", "green": "glass-green", "dark": "mouth-dark"}, [
            plate("arc", "frame", arc_(0.154, R, -36, 36), 0.006), plate("scale", "limb", arc_(0.166, 0.176, -35, 35), 0.0012, [0, 0, -0.0036]), plate("crown", "frame", [p(0.018, a) for a in range(0, 360, 30)], 0.006),
            limb("legFore", (0.01, 34), (0.157, 34)), limb("legAft", (0.01, -34), (0.157, -34)), limb("tie", (0.085, -34), (0.085, 34)), limb("strutA", (0.085, -33), (0.157, -8), 0.007), limb("strutB", (0.085, 33), (0.157, 8), 0.007), limb("strutC", (0.0705, 0), (0.157, -8), 0.007), limb("strutD", (0.0705, 0), (0.157, 8), 0.007),
            # the index arm over the face, its vernier window and clamp on the arc, its mirror standing on the pivot
            plate("indexArm", "brass", [[p(0.0, 0)[0] - 0.011, top[1] + 0.012], [0.011, top[1] + 0.012], [p(0.15, ix)[0] + 0.006, p(0.15, ix)[1]], [p(0.15, ix)[0] - 0.006, p(0.15, ix)[1]]], 0.003, [0, 0, -0.0058]), plate("vernier", "brass", arc_(0.146, 0.183, ix - 7, ix + 7, 4), 0.003, [0, 0, -0.0059]), plate("vernierScale", "limb", arc_(0.167, 0.174, ix - 5, ix + 5, 4), 0.001, [0, 0, -0.0078]),
            lathe("clamp", "brass", [[0, 0], [0.008, 0], [0.008, 0.007], [0, 0.007]], [*p(0.187, ix), -0.002, 0, -90, 0], sides=12), rod("tangentScrew", "brass", 0.003, [*p(0.184, ix + 2), -0.009], [*p(0.187, ix + 15), -0.009], 6), rod("tangentHead", "brass", 0.007, [*p(0.1866, ix + 14), -0.009], [*p(0.1872, ix + 17), -0.009], 10),
            box("indexMirror", "mirror", [0.0035, 0.046, 0.032], [0, top[1], -0.0235, 0, 0, 14]), box("indexMount", "brass", [0.008, 0.048, 0.006], [0.005, top[1] - 0.001, -0.0105, 0, 0, 14]), lathe("pivot", "brass", [[0, 0], [0.014, 0], [0.014, 0.01], [0.006, 0.014], [0, 0.014]], [0, top[1], 0.002, 0, 90, 0], sides=14),
            box("horizonGlass", "mirror", [0.0035, 0.03, 0.03], [hx, hy, -0.0195, 0, 0, 30]), box("horizonFoot", "brass", [0.014, 0.034, 0.003], [hx, hy, -0.0045, 0, 0, 30]), box("horizonBack", "brass", [0.003, 0.032, 0.012], [hx + 0.003, hy + 0.0018, -0.011, 0, 0, 30]),
            # the telescope in its collar, its eye to the rear
            lathe("telescope", "brass", [[0, -0.06], [0.0085, -0.06], [0.0085, -0.045], [0.0068, -0.043], [0.0068, 0.0], [0.0095, 0.006], [0.0095, 0.05], [0.0125, 0.055], [0.0125, 0.075], [0, 0.074]], X(tx - 0.02, ray, -0.021), sides=14), lathe("eye", "dark", [[0.004, -0.0605], [0, -0.0605]], X(tx - 0.02, ray, -0.021), sides=8, double=True), box("collarPost", "brass", [0.012, 0.014, 0.018], [tx + 0.006, ray, -0.011]), band("collar", "brass", 0.0096, 0.01, 0.002, X(tx + 0.006, ray, -0.021), sides=14),
            # the shades between the mirrors on their pin, one turned in, two turned out
            *[lathe(f"shade{i}", m, [[0, -0.001], [0.0115, -0.001], [0.0115, 0.001], [0, 0.001]], toward([x, y, -0.021], [0.84, -0.54, 0]), sides=14) for i, (m, x, y) in enumerate((("red", 0.027, 0.069), ("green", 0.031, 0.0664), ("red", 0.035, 0.0638)))], rod("shadePin", "brass", 0.0025, [0.02, 0.0735, -0.007], [0.041, 0.06, -0.007], 6), box("shadePost", "brass", [0.005, 0.005, 0.008], [0.031, 0.0664, -0.0045]),
            # the handle behind on two brackets; the three feet it is laid down on
            lathe("handle", "wood", [[0, -0.052], [0.009, -0.05], [0.0125, -0.03], [0.0115, 0], [0.0135, 0.03], [0.009, 0.05], [0, 0.052]], [0.0, -0.012, 0.042, 0, 0, 0], sides=12, smooth=True), box("brackets", "brass", [0.01, 0.005, 0.044], [[0, 0.0435, 0.022], [0, -0.0545, 0.022]]), box("bracketPlates", "brass", [0.014, 0.016, 0.003], [[0, 0.036, 0.0045], [0, -0.059, 0.0045]]), None,
            rod("feet", "brass", 0.004, [0, 0, 0.002], [0, 0, 0.022], 7, at=[[*p(0.165, 33), 0], [*p(0.165, -33), 0], [0, top[1] + 0.013, 0]]),
        ], hold={"grip": [0, -0.012, 0.042], "axis": [0, 1, 0], "face": [1, 0, 0], "carry": {"axis": [0, 1, 0], "face": [1, 0, 0]}, "follow": 0.35}, era="1757-2000", region="everywhere")


# ---- THE THEODOLITE on its tripod, its telescope along x; the surveyor at -x
def theodolite():
    y = 1.3   # (the horizontal circle)
    T = [0, y + 0.155, 0]
    return item("Theodolite", "tools/science", "THE THEODOLITE, the surveyor's and the railway engineer's, as made from about 1840 (the transit, its telescope turning right over): a tripod, the levelling head on its foot screws, the horizontal circle with its verniers and the compass in the middle of it, two A-shaped standards carrying the telescope, its long bubble tube and the upright circle beside it. It measures angles both ways at once, and with a chain maps a country",
        {}, {"brass": {"pick": ["brass", "brass", "bronze"]}, "limb": "silver", "wood": {"pick": ["mahogany", "oak"]}, "iron": "iron", "dial": "ivory", "needle": "steel-blue", "glass": "glass-blue", "dark": "mouth-dark", "spirit": "glass-yellow"}, [
            *tripod("leg", "wood", 1.17, 1.17, 0.52, r=0.018, head=0.066, start=0), lathe("headWood", "wood", [[0, 1.135], [0.07, 1.135], [0.085, 1.15], [0.085, 1.185], [0, 1.185]], sides=18),
            lathe("footPlate", "brass", [[0, 1.185], [0.07, 1.185], [0.07, 1.193], [0, 1.193]], sides=20), *[lathe(f"footScrew{i}", "brass", [[0.005, 0], [0.005, 0.014], [0.015, 0.015], [0.015, 0.022], [0.005, 0.024], [0.005, 0.05]], polar(0.05, 60 + 120 * i, 1.19), sides=12) for i in range(3)], lathe("tribrach", "brass", [[0, 1.236], [0.066, 1.236], [0.066, 1.246], [0.03, 1.252], [0.024, 1.285], [0, 1.285]], sides=20),
            lathe("circle", "brass", [[0, y - 0.018], [0.06, y - 0.018], [0.085, y - 0.006], [0.085, y], [0, y]], sides=30), lathe("circleLimb", "limb", [[0.0835, y + 0.0006], [0.074, y + 0.0006]], sides=30, caps=False, double=True), lathe("vernierPlate", "brass", [[0.072, y], [0.072, y + 0.006], [0, y + 0.006]], sides=26, caps=False),
            lathe("compass", "brass", [[0.036, y + 0.006], [0.036, y + 0.016], [0.033, y + 0.016], [0.033, y + 0.01]], sides=20, caps=False), lathe("compassDial", "dial", [[0.033, y + 0.01], [0, y + 0.01]], sides=20), plate("compassNeedle", "needle", [[0.029, 0], [0, 0.003], [-0.029, 0], [0, -0.003]], 0.001, [0, y + 0.0125, 0, 30, -90, 0]),
            # the standards, the axis, the telescope and its level; the vertical circle on the near side
            *[beam(f"standard{i}", "brass", [sx * 0.04, y + 0.004, sz * 0.052], [sx * 0.006, T[1] - 0.006, sz * 0.046], 0.008, 0.008) for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))], box("standardTies", "brass", [0.046, 0.007, 0.007], [0, y + 0.065, 0.0495], mirror="z"), box("bearings", "brass", [0.022, 0.02, 0.012], [0, T[1], 0.046], mirror="z"),
            rod("axis", "brass", 0.0065, [0, T[1], -0.058], [0, T[1], 0.085], 10), lathe("axisCone", "brass", [[0.007, 0], [0.016, 0.03], [0.007, 0.06]], Z(0, T[1], -0.03), sides=12, caps=False),
            lathe("telescope", "brass", [[0, -0.17], [0.011, -0.17], [0.011, -0.145], [0.0085, -0.143], [0.0085, -0.11], [0.0145, -0.105], [0.016, 0.1], [0.021, 0.105], [0.021, 0.145], [0.0185, 0.145], [0.0185, 0.125]], X(0, T[1]), sides=18, caps=False), lathe("lens", "glass", [[0.0186, 0.127], [0, 0.13]], X(0, T[1]), sides=14, caps=False, smooth=True), lathe("eyeHole", "dark", [[0.005, -0.1704], [0, -0.1704]], X(0, T[1]), sides=8, double=True),
            rod("focusHead", "brass", 0.009, [0.045, T[1], 0.014], [0.045, T[1], 0.03], 12), rod("bubbleTube", "brass", 0.0065, [-0.065, T[1] - 0.031, 0], [0.065, T[1] - 0.031, 0], 10), box("bubblePosts", "brass", [0.006, 0.02, 0.006], [[-0.055, T[1] - 0.02, 0], [0.055, T[1] - 0.02, 0]]),
            lathe("upright", "brass", [[0.045, -0.002], [0.056, -0.002], [0.056, 0.002], [0.045, 0.002], [0.045, -0.002]], Z(0, T[1], 0.072), sides=28, caps=False), lathe("uprightLimb", "limb", [[0.0555, 0.0026], [0.049, 0.0026]], Z(0, T[1], 0.072), sides=28, caps=False, double=True), box("uprightSpokes", "brass", [0.006, 0.046, 0.003], [0, T[1], 0.072], around={"n": 4, "r": 0.023, "plane": "xy"}), box("verticalVernier", "brass", [0.012, 0.055, 0.003], [0, T[1] - 0.035, 0.0765]), box("vernierFoot", "brass", [0.01, 0.006, 0.03], [0, T[1] - 0.06, 0.064]),
            rod("plumbCord", "iron", 0.001, [0, 0.8, 0], [0, 1.14, 0], 3), lathe("plumbBob", "brass", [[0, 0.72], [0.014, 0.765], [0.012, 0.785], [0.004, 0.79], [0.004, 0.802], [0, 0.803]], sides=10),
        ], era="1800-1960", region="everywhere")


# ---- THE COMPASS (`style`): the MARINER'S (a card turning in a brass bowl slung in gimbals in its box) or a POCKET one (a
# blued needle over a dial, the lid a `hinge`); north toward -z
def compass():
    M, Pk = {"style": "mariner"}, {"style": "pocket"}
    yc = 0.088
    def star(id_, mat, n, start, R, r, y, when):
        """n points of the rose: thin kites from the middle, each R long, r its shoulder"""
        return plate(id_, mat, [[0, 0], [r * math.sin(math.pi / 8), r * math.cos(math.pi / 8)], [0, R], [-r * math.sin(math.pi / 8), r * math.cos(math.pi / 8)]], 0.0006, [[0, y, 0, start + 360 / n * i, -90, 0] for i in range(n)], when=when)
    return item("Compass", "tools/science", "THE MAGNETIC COMPASS: the mariner's (style mariner: the card with its rose of winds and a lily for the north, the needle fixed beneath it, turning in a brass bowl that hangs level in two gimbal rings in its box however the ship rolls) or the pocket compass of surveyors, soldiers and walkers (pocket: a blued needle on a pin over the dial, in a brass case whose lid `open` lifts). China's geomancers had the needle by the eleventh century, its sailors soon after, Europe's by 1190",
        {"style": {"pick": ["mariner", "pocket"]}, "open": {"pick": [1]}},
        {"wood": {"pick": ["mahogany", "walnut", "oak"]}, "brass": "brass", "card": "paint-cream", "ink": "#1d2230", "red": "#a8322a", "needle": "steel-blue", "steel": "steel", "glass": "window-glass", "dark": "mouth-dark"}, [
            # the box: floor, dovetailed walls, its inside dark round the bowl
            box("floor", "wood", [0.21, 0.01, 0.21], [0, 0.005, 0], when=M), box("wallsX", "wood", [0.01, 0.1, 0.21], [0.1, 0.06, 0], mirror="x", when=M), box("wallsZ", "wood", [0.19, 0.1, 0.01], [0, 0.06, 0.1], mirror="z", when=M), None,
            hoop("gimbal", "brass", 0.084, 0.01, 0.003, [0, yc, 0], sides=28, when=M), rod("gimbalPinsX", "brass", 0.003, [0.084, yc, 0], [0.097, yc, 0], 6, mirror="x", when=M), rod("gimbalPinsZ", "brass", 0.003, [0, yc, 0.073], [0, yc, 0.085], 6, mirror="z", when=M),
            lathe("bowl", "brass", [[0, 0.03], [0.03, 0.03], [0.058, 0.046], [0.07, 0.072], [0.071, 0.1], [0.0755, 0.1], [0.0755, 0.104], [0.068, 0.104], [0.068, 0.084]], sides=28, caps=False, when=M), lathe("card", "card", [[0.066, 0.0855], [0, 0.0855]], sides=28, double=True, when=M), lathe("cardWell", "dark", [[0.069, 0.0845], [0.0655, 0.0845]], sides=28, caps=False, double=True, when=M),
            star("winds", "red", 4, 45, 0.046, 0.016, 0.0861, M), star("quarters", "ink", 4, 0, 0.056, 0.019, 0.0867, M), star("halfWinds", "ink", 8, 22.5, 0.034, 0.012, 0.0858, M), lathe("cardRim", "ink", [[0.0625, 0.0859], [0.061, 0.0859]], sides=28, caps=False, double=True, when=M),
            plate("lily", "red", [[0, 0.0635], [0.005, 0.0575], [0.0085, 0.0585], [0.0055, 0.053], [0.002, 0.0535], [0.0015, 0.05], [-0.0015, 0.05], [-0.002, 0.0535], [-0.0055, 0.053], [-0.0085, 0.0585], [-0.005, 0.0575]], 0.0006, [0, 0.0874, 0, 0, -90, 0], when=M), lathe("cap", "brass", [[0.005, 0.087], [0.003, 0.0915], [0, 0.093]], sides=10, when=M), lathe("pane", "glass", [[0.0685, 0.1], [0, 0.1]], sides=24, when=M),
            # the pocket compass: 7 cm across
            lathe("case", "brass", [[0, 0], [0.033, 0], [0.0355, 0.003], [0.0355, 0.013], [0.032, 0.0135], [0.032, 0.006]], sides=28, caps=False, when=Pk), lathe("dial", "card", [[0.0325, 0.006], [0, 0.006]], sides=28, when=Pk), lathe("dialRing", "ink", [[0.0285, 0.0062], [0.0272, 0.0062]], sides=28, caps=False, double=True, when=Pk),
            star("dialRose", "ink", 4, 0, 0.022, 0.007, 0.0064, Pk), star("dialHalf", "red", 4, 45, 0.015, 0.005, 0.0061, Pk), rod("pin", "brass", 0.0012, [0, 0.006, 0], [0, 0.0105, 0], 6, when=Pk), plate("needleN", "needle", [[-0.0026, 0], [0.0026, 0], [0, 0.0265]], 0.0007, [0, 0.0098, 0, -12, -90, 0], when=Pk), plate("needleS", "steel", [[-0.0026, 0], [0.0026, 0], [0, 0.0265]], 0.0007, [0, 0.0098, 0, 168, -90, 0], when=Pk), lathe("jewel", "brass", [[0.0032, 0], [0.002, 0.0018], [0, 0.0022]], [0, 0.0098, 0], sides=8, when=Pk),
            lathe("crystal", "glass", [[0.032, 0.0125], [0, 0.0128]], sides=20, when=Pk), rod("stem", "brass", 0.003, [0, 0.0075, 0.034], [0, 0.0075, 0.041], 8, when=Pk), hoop("loop", "brass", 0.0062, 0.0016, 0.0016, [0, 0.0075, 0.0465], sides=14, when=Pk), rod("hingePin", "brass", 0.0018, [-0.007, 0.0135, -0.036], [0.007, 0.0135, -0.036], 6, when=Pk),
            hinge("lid", [0, 0.0135, -0.036], [lathe("lidShell", "brass", [[0.0355, 0.0137], [0.0355, 0.0165], [0.031, 0.0195], [0, 0.0205]], sides=28, when=Pk), lathe("lidInside", "brass", [[0.0325, 0.0141], [0, 0.0165]], sides=24, double=True, caps=False, when=Pk)], axis=(1, 0, 0), max_=-112, when=Pk),
        ], era="1190-2030", region="everywhere")


# ---- THE ARMILLARY SPHERE on its stand: the heavens as rings round the earth, the pole raised 48 degrees toward -x
def armillary_sphere():
    C, lat = [0, 0.4, 0], 48
    a = math.radians(lat); pole = [-math.cos(a), math.sin(a), 0]
    R = 0.178
    on = lambda f: [C[i] + pole[i] * R * math.sin(math.radians(f)) for i in range(3)]
    par = lambda id_, f, w, mat="brass": hoop(id_, mat, R * math.cos(math.radians(f)), w, 0.0025, toward(on(f), pole), sides=40)
    side = [pole[1], -pole[0], 0]   # (square to the pole, in the meridian's plane)
    e = math.radians(23.44)
    ecl = [pole[i] * math.cos(e) + side[i] * math.sin(e) for i in range(3)]
    return item("Armillary sphere", "tools/science", "THE ARMILLARY SPHERE, half a metre high: the heavens laid out as rings about a little earth -- the equator, the two tropics and the polar circles square to the axis, the colures through the poles, the broad band of the zodiac slanting across them at 23 and a half degrees -- turning on its poles inside the fixed meridian and the flat horizon, on a turned foot. Greek, Chinese and Arab astronomers observed with great ones; the small one taught the sphere in every Renaissance study",
        {}, {"brass": {"pick": ["brass", "brass", "bronze", "gilt"]}, "zodiac": {"pick": ["gilt", "silver"]}, "wood": {"pick": ["walnut", "mahogany", "ebony"]}, "paper": "paint-cream", "sea": "paint-navy", "land": "paint-green", "steel": "steel"}, [
            lathe("foot", "wood", [[0, 0], [0.11, 0], [0.115, 0.01], [0.105, 0.022], [0.07, 0.034], [0.028, 0.044], [0.018, 0.06], [0.03, 0.085], [0.034, 0.1], [0.022, 0.12], [0.014, 0.13], [0.02, 0.14], [0.02, 0.15], [0, 0.15]], sides=22),
            *[sweep(f"arm{i}", "brass", [[*polar(0.01, t, 0.145)], [*polar(0.07, t, 0.158)], [*polar(0.16, t, 0.215)], [*polar(0.215, t, 0.31)], [*polar(0.224, t, 0.392)]], section=[0.012, 0.005], up=[0, 1, 0]) for i, t in enumerate((45, 135, 225, 315))],
            hoop("horizon", "wood", 0.2215, 0.009, 0.038, [0, C[1] - 0.0035, 0], sides=44), lathe("horizonPaper", "paper", [[0.2375, C[1] + 0.0014], [0.2055, C[1] + 0.0014]], sides=44, caps=False, double=True),
            hoop("meridian", "brass", 0.196, 0.006, 0.014, Z(*C), sides=48), box("meridianFoot", "brass", [0.02, 0.05, 0.012], [0, 0.172, 0]),
            rod("axis", "steel", 0.0026, [C[i] - pole[i] * 0.2 for i in range(3)], [C[i] + pole[i] * 0.2 for i in range(3)], 6), sphere("poles", "brass", 0.0065, [[C[i] + s * pole[i] * 0.19 for i in range(3)] for s in (-1, 1)], sides=8),
            sphere("earth", "sea", 0.03, C, sides=16), *[lathe(f"land{i}", "land", [[0.0302 * math.sin(math.radians(t)), 0.0304 * math.cos(math.radians(t))] for t in (w, w * 0.5, 0)], toward(C, v), sides=7, caps=False, stretch=[1, 1, 1]) for i, (v, w) in enumerate((([0.4, 0.5, 0.8], 34), ([-0.9, 0.3, 0.35], 24), ([0.5, -0.5, 0.6], 26), ([0.3, 0.6, -0.7], 30)))],
            par("equator", 0, 0.009), par("cancer", 23.44, 0.0055), par("capricorn", -23.44, 0.0055), par("arctic", 66.56, 0.0055), par("antarctic", -66.56, 0.0055),
            hoop("colureA", "brass", R + 0.0026, 0.0055, 0.0025, toward(C, side), sides=40), hoop("colureB", "brass", R + 0.0026, 0.0055, 0.0025, toward(C, [0, 0, 1]), sides=40),
            hoop("ecliptic", "zodiac", R + 0.0055, 0.026, 0.0018, toward(C, ecl), sides=44),
        ], era="-200-1850", region="everywhere")


# ---- THE WATER CLOCK after Ktesibios (3rd century BC): the supply jar kept brim full by its overflow drips at an even
# rate into the cylinder, where the float lifts a figure that points the hour on the column; `hour` 0..1, its rise
def water_clock():
    jx, y1 = -0.27, 1.02
    return item("Water clock", "instrument", "A WATER CLOCK, the clepsydra, of the kind made in Alexandria from the 3rd century BC and used in Greek and Roman courts, temples and markets until clocks with weights came in the 14th century; 1.6 m high: water drips at an even rate from the upper vessel, which an overflow keeps always full, into the bronze cylinder below; the float in it rises and lifts a small figure whose rod points to the hours on the marked column (`hour` 0 to 1)",
        {"hour": 0.5}, {"stone": {"pick": ["marble", "limestone"]}, "bronze": "bronze", "clay": "terracotta", "water": "#4f7f8c", "wood": "oak", "mark": "#3a2f28", "gilt": "gilt"}, [
            # the plinth in two steps, the stand with the supply jar, its overflow and its dripping spout
            box("plinth", "stone", [1.0, 0.09, 0.56], [0, 0.045, 0]), box("plinthStep", "stone", [0.92, 0.07, 0.48], [0, 0.125, 0]), box("pier", "stone", [0.3, y1 - 0.16, 0.3], [jx, 0.16 + (y1 - 0.16) / 2, 0]), box("pierCap", "stone", [0.37, 0.045, 0.37], [jx, y1 + 0.0225, 0]), box("pierBase", "stone", [0.37, 0.05, 0.37], [jx, 0.185, 0]),
            lathe("jar", "clay", [[0.07, 0], [0.085, 0.01], [0.14, 0.09], [0.165, 0.2], [0.15, 0.3], [0.125, 0.35], [0.15, 0.385], [0.155, 0.4], [0.138, 0.4], [0.112, 0.352], [0.13, 0.3], [0, 0.3]], [jx, y1 + 0.045, 0], sides=28), rod("jarWater", "water", 0.118, [jx, y1 + 0.34, 0], [jx, y1 + 0.385, 0], 24), hoop("jarBand", "mark", 0.1645, 0.02, 0.006, [jx, y1 + 0.245, 0], 28),
            sweep("spout", "bronze", [[jx + 0.12, y1 + 0.13, 0], [jx + 0.22, y1 + 0.13, 0], [jx + 0.27, y1 + 0.11, 0], [jx + 0.28, y1 + 0.06, 0]], r=0.012, sides=8, seg=3), rod("drip", "water", 0.0025, [jx + 0.28, 0.6, 0], [jx + 0.28, y1 + 0.06, 0], 5), sweep("overflow", "bronze", [[jx - 0.12, y1 + 0.36, 0], [jx - 0.19, y1 + 0.37, 0], [jx - 0.215, y1 + 0.33, 0], [jx - 0.215, 0.4, 0]], r=0.011, sides=8, seg=2),
            lathe("overflowBowl", "bronze", [[0.05, 0], [0.09, 0.05], [0.1, 0.1], [0.092, 0.1], [0.08, 0.055], [0, 0.03]], [jx - 0.215, 0.16, 0], sides=20), rod("bowlWater", "water", 0.084, [jx - 0.215, 0.2, 0], [jx - 0.215, 0.235, 0], 18),
            # the cylinder on its three feet, its water, the float, its rod and the figure that rises
            lathe("foot", "bronze", [[0, 0], [0.022, 0.005], [0.014, 0.03], [0.02, 0.05], [0, 0.05]], [[0.12 + x, 0.16, z] for x, z in (polar(0.11, a) for a in (90, 210, 330))], sides=10), lathe("cylinder", "bronze", [[0, 0.21], [0.145, 0.21], [0.155, 0.225], [0.14, 0.24], [0.14, 0.72], [0.155, 0.735], [0.155, 0.75], [0.132, 0.75], [0.132, 0.235], [0, 0.235]], [0.12, 0, 0], sides=30),
            slide("rising", [0, 0.42, 0], [rod("waterTop", "water", 0.13, [0.12, 0.255, 0], [0.12, 0.262, 0], 26), lathe("float", "wood", [[0, 0.262], [0.07, 0.262], [0.07, 0.285], [0, 0.29]], [0.12, 0, 0], sides=18), rod("floatRod", "bronze", 0.006, [0.12, 0.285, 0], [0.12, 0.86, 0], 8),
                lathe("figureBody", "gilt", [[0.034, 0.855], [0.03, 0.87], [0.02, 0.93], [0.024, 0.965], [0.008, 0.985], [0, 0.985]], [0.12, 0, 0], sides=14), sphere("figureHead", "gilt", 0.0155, [0.12, 0.998, 0], sides=12), rod("figureArm", "gilt", 0.006, [0.135, 0.958, 0], [0.19, 0.935, 0], 6), rod("pointer", "gilt", 0.0035, [0.18, 0.935, 0], [0.308, 0.935, 0], 6)], by="hour"),
            # the column with the hours: twelve rings, its foot and its head
            box("columnFoot", "stone", [0.15, 0.06, 0.15], [0.36, 0.19, 0]), lathe("column", "stone", [[0.065, 0.22], [0.065, 0.235], [0.052, 0.25], [0.047, 1.44], [0.055, 1.45], [0.07, 1.49], [0, 1.49]], [0.36, 0, 0], sides=24), box("columnCap", "stone", [0.15, 0.03, 0.15], [0.36, 1.505, 0]), lathe("finial", "gilt", [[0.03, 1.52], [0.012, 1.54], [0.035, 1.58], [0.02, 1.62], [0, 1.64]], [0.36, 0, 0], sides=14),
            lathe("hourRing", "mark", [[0.0505, -0.002], [0.0525, -0.002], [0.0525, 0.002], [0.0505, 0.002]], [[0.36, 0.935 + 0.035 * k, 0] for k in range(13)], sides=24, caps=False),
        ], era="300 BC-1400", region="the Greek and Roman world; water clocks of other forms in Egypt, Persia, India and China")


# ---- THE ANEMOMETER with its wind vane on one mast, as at a weather station: `turn` swings the vane
def anemometer():
    h = 2.0
    cup = [[0, -0.03], [0.018, -0.026], [0.03, -0.012], [0.034, 0.004], [0.031, 0.004], [0.027, -0.01], [0.016, -0.022], [0, -0.026]]
    cups = [p for k in range(3) for a in [120 * k] for p in (rod(f"cupArm{k}", "metal", 0.0035, [0, h + 0.2, 0], [*polar(0.085, a, h + 0.2)], 6), lathe(f"cup{k}", "dark", cup, toward(polar(0.108, a, h + 0.2), [-math.sin(math.radians(a)), 0, math.cos(math.radians(a))]), sides=16, double=True))]
    return item("Anemometer and wind vane", "instrument", "AN ANEMOMETER WITH A WIND VANE on one mast, as it stands at a weather station, on a ship or a roof since the later 19th century (the cups that whirl in the wind were thought of in 1846); 2.3 m high: three cups on arms turn the faster the harder it blows, the vane on the other end of the cross arm points into the wind (`turn`), the cables run down to the box where speed and direction are read; on a tripod held by pegs",
        {"turn": 0.3}, {"metal": "aluminium", "dark": "plastic-black", "box": "plastic-white", "cable": "plastic-black", "red": "paint-red", "iron": "iron"}, [
            rod("mast", "metal", 0.021, [0, 0.14, 0], [0, h, 0], 14), *[p for k in range(3) for c, s in [polar(1, 90 + 120 * k)] for p in (rod(f"leg{k}", "metal", 0.014, [0.02 * c, 0.92, 0.02 * s], [0.52 * c, 0.03, 0.52 * s], 8), rod(f"strut{k}", "metal", 0.008, [0.02 * c, 0.2, 0.02 * s], [0.29 * c, 0.43, 0.29 * s], 6), lathe(f"shoe{k}", "dark", [[0, 0], [0.045, 0], [0.045, 0.012], [0.018, 0.03], [0, 0.04]], [0.52 * c, 0, 0.52 * s], sides=12), rod(f"peg{k}", "iron", 0.005, [0.555 * c, 0.0, 0.555 * s], [0.555 * c, 0.05, 0.555 * s], 6))],
            lathe("legCollar", "dark", [[0.021, 0.88], [0.038, 0.885], [0.038, 0.95], [0.021, 0.955]], sides=14, caps=False), lathe("strutCollar", "dark", [[0.021, 0.17], [0.034, 0.175], [0.034, 0.225], [0.021, 0.23]], sides=14, caps=False),
            rod("crossArm", "metal", 0.014, [-0.33, h, 0], [0.33, h, 0], 10), lathe("tee", "dark", [[0.021, h - 0.05], [0.03, h - 0.045], [0.03, h + 0.02], [0, h + 0.03]], sides=14),
            lathe("hubs", "dark", [[0, h - 0.02], [0.022, h - 0.02], [0.022, h + 0.06], [0.03, h + 0.065], [0.03, h + 0.12], [0.012, h + 0.13], [0.012, h + 0.15], [0, h + 0.15]], [[-0.31, 0, 0], [0.31, 0, 0]], sides=16),
            hinge("cups", [0, 0, 0], [lathe("cupHub", "dark", [[0, h + 0.145], [0.022, h + 0.15], [0.022, h + 0.215], [0, h + 0.235]], sides=14), *cups], axis=(0, 1, 0), max_=300, by="turn", at=[-0.31, 0, 0]),
            hinge("vane", [0, 0, 0], [lathe("vaneHub", "dark", [[0, h + 0.145], [0.02, h + 0.15], [0.02, h + 0.2], [0, h + 0.215]], sides=14), rod("vaneRod", "metal", 0.006, [-0.13, h + 0.178, 0], [0.17, h + 0.178, 0], 8), plate("vaneTail", "red", [[-0.29, h + 0.1], [-0.12, h + 0.155], [-0.12, h + 0.2], [-0.29, h + 0.265]], 0.004, [0, 0, 0]), lathe("vaneNose", "red", [[0.014, 0], [0.014, 0.02], [0, 0.06]], X(0.165, h + 0.178), sides=12)], axis=(0, 1, 0), max_=150, by="turn", at=[0.31, 0, 0]),
            box("box", "box", [0.2, 0.26, 0.1], [0, 1.24, 0.072]), box("boxLid", "box", [0.21, 0.012, 0.115], [0, 1.376, 0.074]), box("display", "dark", [0.13, 0.07, 0.004], [0, 1.3, 0.1235]), lathe("dial", "dark", [[0, 0], [0.026, 0], [0.026, 0.004], [0, 0.005]], Z(0, 1.19, 0.121), sides=18), hoop("boxClip", "metal", 0.0235, 0.03, 0.005, [0, 1.24, 0], 14),
            *[sweep(f"cable{k}", "cable", [[x, h - 0.018, 0.0], [x * 0.7, h - 0.05, 0.012], [x * 0.15, h - 0.09, 0.026], [x * 0.06, 1.7, 0.027], [x * 0.06, 1.385, 0.05]], r=0.0045, sides=6, seg=3) for k, x in enumerate((-0.31, 0.31))],
        ], era="1870-2030", region="everywhere")


# ==== WAR ==========================================================================================================
# ---- THE SIEGE TOWER, rolled toward +x: five storeys drawing in as they rise, hides over the planking on three sides, the
# back open to its ladders; `open` lets the bridge down on the wall
def siege_tower():
    H, B, T = 11.6, (2.5, 2.2), (1.75, 1.65)                 # (half-depth, half-width at the foot and the top)
    hx = lambda y: B[0] + (T[0] - B[0]) * (y - 0.7) / (H - 0.7)
    hz = lambda y: B[1] + (T[1] - B[1]) * (y - 0.7) / (H - 0.7)
    floors = [0.95, 3.5, 6.0, 8.4, 10.6]
    az = math.degrees(math.atan((B[1] - T[1]) / (H - 0.7))); ax = math.degrees(math.atan((B[0] - T[0]) / (H - 0.7)))
    bridge = 8.55
    def side(id_, mat, y0, y1, t, off, inset=0.0, **k):
        """a cladding panel of the two long sides between two heights, leaned in as the posts are"""
        m = (y0 + y1) / 2; c = math.cos(math.radians(az))
        o = [[-hx(y0) + inset, (y0 - m) / c], [hx(y0) - inset, (y0 - m) / c], [hx(y1) - inset, (y1 - m) / c], [-hx(y1) + inset, (y1 - m) / c]]
        return plate(id_, mat, o, t, [0, m, hz(m) + off, 0, -az, 0], mirror="z", **k)
    def front(id_, mat, y0, y1, t, off, z0=-1.0, z1=1.0, **k):
        """...and of the front; z0, z1 shares of its half-width"""
        m = (y0 + y1) / 2; c = math.cos(math.radians(ax))
        o = [[-z1 * hz(y0), (y0 - m) / c], [-z0 * hz(y0), (y0 - m) / c], [-z0 * hz(y1), (y1 - m) / c], [-z1 * hz(y1), (y1 - m) / c]]
        return plate(id_, mat, o, t, [hx(m) + off, m, 0, 90, -ax, 0], **k)
    hides = [[x, y, w, h] for x, y, w, h in ((-1.5, 2.3, 1.5, 1.9), (0.1, 2.5, 1.55, 1.7), (1.55, 2.25, 1.3, 2.0), (-1.3, 4.7, 1.5, 1.8), (0.3, 4.55, 1.5, 2.0), (1.5, 4.75, 1.0, 1.7), (-1.15, 7.1, 1.4, 1.9), (0.2, 7.2, 1.3, 1.7), (1.25, 7.0, 1.0, 1.9), (-0.9, 9.4, 1.35, 1.6), (0.65, 9.35, 1.45, 1.75))]
    ladder = lambda id_, x0, y0, x1, y1, z: [q for j, sz in enumerate((-0.24, 0.24)) for q in [beam(f"{id_}Rail{j}", "wood", [x0, y0, z + sz], [x1, y1, z + sz], 0.07, 0.09)]] + [
        rod(f"{id_}Rungs", "wood", 0.028, [0, 0, z - 0.24], [0, 0, z + 0.24], 6, along={"n": 8, "from": [x0 + (x1 - x0) * 0.07, y0 + (y1 - y0) * 0.07, 0], "to": [x0 + (x1 - x0) * 0.9, y0 + (y1 - y0) * 0.9, 0]})]
    posts = [beam(f"post{i}", "wood", [sx * (B[0] - 0.13), 0.55, sz * (B[1] - 0.13)], [sx * (T[0] - 0.13), H, sz * (T[1] - 0.13)], 0.24, 0.24) for i, (sx, sz) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1)))]
    top = H - 0.02
    return item("Siege tower", "weapon/siege", "THE SIEGE TOWER, the belfry, rolled up to a town's wall: 12.5 m of framed timber on four solid wheels, drawing in as it rises through five storeys, planked and hung with wet hides against fire on its three attacked sides, its back open to the ladders; loops for the crossbows, the drawbridge that `open` drops on the battlements from the fourth storey, a fighting top with its parapet over that. Assyrian, Macedonian and Roman engineers built them before the crusaders did. It faces +x",
        {"open": 0}, {"wood": {"pick": ["oak", "oak-grey"]}, "plank": {"pick": ["planks", "planks-grey"]}, "hide": {"pick": ["hide", "leather"]}, "hide2": {"pick": ["#6d5238", "#8a7355"]}, "iron": "iron", "rope": "hemp", "dark": "mouth-dark"}, [
            # the undercarriage: sole beams, axles, solid wheels with iron tyres, the push bars behind
            box("soles", "wood", [5.5, 0.34, 0.3], [0, 0.72, 2.05], mirror="z"), box("crossSoles", "wood", [0.3, 0.3, 4.4], [[2.3, 0.72, 0], [0, 0.72, 0], [-2.3, 0.72, 0]]), rod("axles", "wood", 0.12, [0, 0, -1.9], [0, 0, 1.9], 10, at=[[1.55, 0.55, 0], [-1.55, 0.55, 0]]),
            *[lathe(f"wheel{i}", "wood", [[0, -0.13], [0.54, -0.13], [0.54, 0.13], [0, 0.13]], Z(x, 0.55, 1.66), sides=22, mirror="z") for i, x in enumerate((1.55, -1.55))], *[lathe(f"tyre{i}", "iron", [[0.535, -0.135], [0.55, -0.135], [0.55, 0.135], [0.535, 0.135]], Z(x, 0.55, 1.66), sides=22, caps=False, mirror="z") for i, x in enumerate((1.55, -1.55))],
            box("wheelBoards", "iron", [0.9, 0.09, 0.02], [[x, 0.55 + dy, 1.8] for x in (1.55, -1.55) for dy in (-0.22, 0.22)], mirror="z"), rod("pushBars", "wood", 0.07, [-2.45, 0, -1.9], [-2.45, 0, 1.9], 8, at=[[-0.45, 1.15, 0]]), box("pushArms", "wood", [0.75, 0.14, 0.14], [-2.75, 1.0, 1.6], mirror="z"),
            *posts,
            *[box(f"girts{i}", "wood", [2 * hx(y) - 0.3, 0.2, 0.18], [0, y - 0.13, hz(y) - 0.14], mirror="z") for i, y in enumerate(floors[1:] + [top])], *[box(f"ties{i}", "wood", [0.18, 0.2, 2 * hz(y) - 0.3], [[hx(y) - 0.14, y - 0.13, 0], [-hx(y) + 0.14, y - 0.13, 0]]) for i, y in enumerate(floors[1:] + [top])],
            # the floors, each with its ladder's hatch left open at the back on alternate sides
            box("floor0", "plank", [2 * hx(1) - 0.2, 0.08, 2 * hz(1) - 0.2], [0, floors[0], 0]),
            *[q for i, y in enumerate(floors[1:] + [top]) for s in ((-1) ** i,) for w, d in ((2 * hx(y) - 0.24, 2 * hz(y) - 0.24),) for q in (box(f"floor{i + 1}", "plank", [w, 0.07, d - 0.95], [0, y, s * 0.475]), box(f"floorEnd{i + 1}", "plank", [w - 1.5, 0.07, 0.95], [0.75, y, -s * (d / 2 - 0.475)]))],
            *[q for i, (y0, y1) in enumerate(zip(floors, floors[1:] + [top])) for q in ladder(f"ladder{i}", -hx(y1) + 1.35, y0 + 0.02, -hx(y1) + 0.5, y1 + 0.02, -((-1) ** i) * (hz(y1) - 0.6))],
            *[beam(f"backBrace{i}", "wood", [-hx(y0) + 0.06, y0 + 0.1, s * (hz(y0) - 0.25)], [-hx(y1) + 0.06, y1 - 0.25, -s * (hz(y1) - 0.25)], 0.12, 0.08) for i, (y0, y1, s) in enumerate(((floors[0], floors[1], 1), (floors[1], floors[2], -1), (floors[2], floors[3], 1)))],
            # the planking, the hides hung over it, nailed along their tops; the loops
            side("planksSide", "plank", 0.9, H, 0.07, 0.03), front("planksFront", "plank", 0.9, bridge, 0.07, 0.03), front("planksHead", "plank", 10.75, H, 0.07, 0.03), front("planksCheekA", "plank", bridge, 10.75, 0.07, 0.03, -1.0, -0.62), front("planksCheekB", "plank", bridge, 10.75, 0.07, 0.03, 0.62, 1.0),
            *[box(f"hide{i}", "hide" if i % 3 else "hide2", [w, h, 0.03], [x, y, hz(y) + 0.085 + 0.006 * (i % 2), 0, -az, (-2, 1.5, -1, 2)[i % 4]], mirror="z") for i, (x, y, w, h) in enumerate(hides)],
            *[box(f"frontHide{i}", "hide" if (i + 1) % 3 else "hide2", [w, h, 0.03], [hx(y) + 0.085 + 0.006 * (i % 2), y, z, 90, -ax, (1.5, -1.5, 2, -1)[i % 4]]) for i, (z, y, w, h) in enumerate(((-1.25, 2.3, 1.5, 1.9), (0.3, 2.45, 1.5, 1.7), (1.55, 2.3, 0.95, 1.95), (-1.2, 4.7, 1.35, 1.8), (0.25, 4.6, 1.4, 1.95), (1.45, 4.75, 0.9, 1.7), (-1.0, 7.1, 1.4, 1.8), (0.55, 7.0, 1.5, 1.95)))],
            *[box(f"loops{i}", "dark", [0.14, 0.62, 0.02], [[x, y, hz(y) + 0.071, 0, -az, 0] for x in (-0.68, 0.98)], mirror="z") for i, y in enumerate((3.95,))], box("loopsTop", "dark", [0.14, 0.5, 0.02], [[x, 10.25 + 0.55, hz(10.8) + 0.071, 0, -az, 0] for x in (-0.9, 0.0, 0.9)], mirror="z"),
            # the bridge, its chains over pulleys in the head; the parapet of the fighting top
            hinge("bridge", [hx(bridge) + 0.1, bridge, 0], [
                box("bridgeDeck", "plank", [0.1, 2.15, 2 * hz(9.6) * 0.62 + 0.1], [hx(9.6) + 0.13, bridge + 1.08, 0]), box("bridgeBattens", "wood", [0.07, 0.14, 2 * hz(9.6) * 0.62], [[hx(9.6) + 0.21, bridge + dy, 0] for dy in (0.25, 1.05, 1.85)]),
                box("bridgeHooks", "iron", [0.05, 0.3, 0.05], [hx(9.6) + 0.13, bridge + 2.24, 0.7], mirror="z"),
            ], axis=(0, 0, 1), max_=-88),
            rod("pulleyBeam", "wood", 0.09, [hx(10.9) + 0.16, 10.95, -1.25], [hx(10.9) + 0.16, 10.95, 1.25], 8), box("pulleyBrackets", "wood", [0.3, 0.14, 0.12], [hx(10.9) + 0.06, 10.95, 1.15], mirror="z"),
            rod("bridgeRopes", "rope", 0.025, [hx(10.9) + 0.25, 10.95, 0.98], [hx(10.9) + 0.25, 10.64, 0.98], 5, mirror="z"),
            box("parapetSides", "plank", [3.5, 0.62, 0.07], [0, H + 0.29, T[1] - 0.05], mirror="z"), box("parapetFront", "plank", [0.07, 0.62, 3.16], [T[0] - 0.05, H + 0.29, 0]), box("merlons", "plank", [0.56, 0.6, 0.07], [[x, H + 0.88, T[1] - 0.05] for x in (-1.3, -0.43, 0.43, 1.3)], mirror="z"), box("merlonsFront", "plank", [0.07, 0.6, 0.56], [[T[0] - 0.05, H + 0.88, z] for z in (-1.15, 0, 1.15)]),
        ], era="-800-1500", region="Europe, the Near East")


# ---- THE FIELD CANNON: a twelve-pounder of about 1770-1860 in its firing place, the muzzle to +x, the trail on the ground
def field_cannon():
    yb, L = 1.1, 2.08                                        # (the bore's height, the barrel's length)
    bx = -0.86
    barrel = [[0, 0], [0.11, 0], [0.165, 0.012], [0.168, 0.05], [0.155, 0.06], [0.152, 0.48], [0.158, 0.485], [0.158, 0.51], [0.143, 0.52], [0.136, 0.92], [0.143, 0.925], [0.143, 0.945], [0.126, 0.955], [0.1, 1.72], [0.108, 1.73], [0.108, 1.75], [0.1, 1.76], [0.1, 1.84], [0.13, 1.96], [0.134, 2.0], [0.124, 2.03], [0.118, L], [0.062, L], [0.06, L - 0.22], [0, L - 0.22]]
    cheek = [[0.3, 0.72], [0.34, 0.9], [0.27, 1.04], [0.07, 1.06], [0.05, 1.04], [-0.07, 1.04], [-0.1, 1.07], [-0.3, 1.05], [-0.95, 0.83], [-2.2, 0.3], [-2.46, 0.13], [-2.44, 0.02], [-2.25, 0], [-1.05, 0.5], [-0.3, 0.7]]
    yaw = 2.1
    skew = lambda x: 0.2 + (x + 0.1) * math.sin(math.radians(yaw))   # (the cheeks draw together toward the trail)
    balls = [[(i - (n - 1) / 2) * 0.118, 0.059 + 0.084 * lv, (j - (n - 1) / 2) * 0.118] for lv, n in enumerate((3, 2, 1)) for i in range(n) for j in range(n)]
    return item("Field cannon", "weapon/artillery", "THE FIELD GUN on its wheeled carriage, a smooth-bore twelve-pounder of the years 1740 to 1860: the bronze or iron barrel with its reinforces, mouldings, dolphins over the trunnions, cascabel and swelled muzzle; the bracket carriage of two long cheeks tied by transoms, running back to the trail on the ground; the elevating screw under the breech, two dished wheels shod with iron, the rammer with its sponge slung beneath, the handspike in the trail, the water bucket on its hook, and a pile of shot (`shot`). Six horses drew it, trail up on the limber; eight or more served it. It points +x",
        {"shot": {"pick": [0, 1]}}, {"metal": {"pick": ["bronze", "bronze", "iron"]}, "wood": {"pick": ["paint-green", "oak", "oak-grey", "olive-drab"]}, "iron": "iron", "pole": "ash", "fleece": "wool", "leather": "leather-dark", "bore": "mouth-dark"}, [
            lathe("barrel", "metal", barrel, X(bx, yb), sides=22), lathe("bore", "bore", [[0.0585, L - 0.215], [0, L - 0.215]], X(bx, yb), sides=14), lathe("cascabel", "metal", [[0, -0.16], [0.035, -0.15], [0.048, -0.12], [0.035, -0.09], [0.026, -0.07], [0.05, -0.03], [0.11, 0.002]], X(bx, yb), sides=14, caps=False),
            rod("trunnions", "metal", 0.06, [0, yb - 0.015, -0.27], [0, yb - 0.015, 0.27], 14), sweep("dolphins", "metal", [[0.13, yb + 0.1, 0.06], [0.1, yb + 0.16, 0.065], [0.02, yb + 0.175, 0.065], [-0.05, yb + 0.16, 0.065], [-0.08, yb + 0.115, 0.06]], r=0.015, sides=6, mirror="z"), rod("vent", "bore", 0.008, [bx + 0.16, yb + 0.15, 0], [bx + 0.16, yb + 0.157, 0], 6),
            # the two cheeks, drawn in toward the trail, capped with iron over the trunnions; the transoms between them
            plate("cheekR", "wood", cheek, 0.085, [0, 0, 0.2, yaw * -1, 0, 0], mirror="z"), box("trunnionCaps", "iron", [0.3, 0.014, 0.09], [0, yb + 0.05, 0.2], mirror="z"), box("capPosts", "iron", [0.03, 0.08, 0.088], [[0.085, yb + 0.01, 0.2], [-0.085, yb + 0.01, 0.2]], mirror="z"),
            *[box(f"strap{i}", "iron", [0.05, h, 0.092], [x, y, skew(x), -yaw, 0, 0], mirror="z") for i, (x, y, h) in enumerate(((0.2, 0.88, 0.3), (-0.45, 0.83, 0.33), (-1.2, 0.58, 0.27), (-1.9, 0.29, 0.25)))],
            box("transoms", "wood", [0.14, 0.2, 0.33], [[0.2, 0.84, 0], [-0.62, 0.74, 0]]), box("transomBack", "wood", [0.13, 0.17, 0.24], [-1.45, 0.45, 0]), box("trailBlock", "wood", [0.42, 0.16, 0.22], [-2.17, 0.165, 0, 0, 0, 22]), box("trailShoe", "iron", [0.3, 0.02, 0.3], [-2.33, 0.012, 0]),
            rod("elevatingScrew", "iron", 0.024, [-0.62, 0.78, 0], [-0.62, yb - 0.145, 0], 8), lathe("screwHandle", "iron", [[0.02, 0], [0.085, 0], [0.085, 0.014], [0.02, 0.014]], [-0.62, 0.845, 0], sides=8), hoop("trailRing", "iron", 0.06, 0.018, 0.018, [-2.52, 0.13, 0, 0, 20, 0], sides=14), box("ringPlate", "iron", [0.1, 0.02, 0.08], [-2.43, 0.13, 0]),
            # the axle and the wheels
            box("axleTree", "wood", [0.15, 0.17, 1.2], [0.05, 0.75, 0]), rod("axleArms", "iron", 0.038, [0.05, 0.75, -0.93], [0.05, 0.75, 0.93], 8), *[q for q in wheel("wheel", 0.05, 0.75, 0.76, 0.75, 14, 0.075, 0.13, mirror="z")], rod("linchpins", "iron", 0.01, [0.05, 0.69, 0.92], [0.05, 0.81, 0.92], 5, mirror="z"),
            # the gunners' gear: the handspike, the rammer and sponge under the near cheek, the bucket
            rod("handspike", "pole", 0.026, [-2.0, 0.37, 0.0], [-3.0, 0.78, 0.0], 8, r1=0.02), box("handspikeLoops", "iron", [0.05, 0.1, 0.07], [[-2.06, 0.37, 0, 0, 0, -22]]), rod("rammer", "pole", 0.016, [0.52, 0.66, 0.33], [-1.95, 0.33, 0.245], 7), rod("rammerHead", "pole", 0.05, [-1.9, 0.337, 0.247], [-2.08, 0.313, 0.241], 10), rod("sponge", "fleece", 0.055, [0.5, 0.657, 0.329], [0.8, 0.697, 0.34], 10),
            sweep("rammerHooks", "iron", [[-0.15, 0.72, 0.24], [-0.15, 0.61, 0.28], [-0.15, 0.545, 0.305], [-0.15, 0.56, 0.335]], r=0.007, sides=5), sweep("rammerHook2", "iron", [[-1.35, 0.48, 0.2], [-1.35, 0.42, 0.24], [-1.35, 0.385, 0.265], [-1.35, 0.4, 0.29]], r=0.007, sides=5),
            lathe("bucket", "leather", [[0, 0], [0.085, 0], [0.1, 0.2], [0.095, 0.2], [0.088, 0.03]], [0.05, 0.36, -0.42], sides=14, caps=False), sweep("bucketBail", "iron", [[0.05, 0.555, -0.52], [0.05, 0.64, -0.49], [0.05, 0.672, -0.42], [0.05, 0.64, -0.35], [0.05, 0.555, -0.32]], r=0.005, sides=5),
            sphere("shot", "iron", 0.059, [[x - 0.9, y, z + 1.15] for x, y, z in balls], sides=12, when="shot"),
        ], era="1700-1865", region="everywhere")


# ---- THE LANCE, its butt at the origin, up +y: a rider's (`style` war, a steel point; joust, the blunt three-pronged
# coronel and painted bands), swelling before and behind the grip, the vamplate over the hand
def lance():
    W, J = {"style": "war"}, {"style": "joust"}
    wood = [[0, 0], [0.018, 0], [0.024, 0.03], [0.034, 0.3], [0.033, 0.36], [0.019, 0.4], [0.0185, 0.54], [0.034, 0.58], [0.037, 0.64], [0.03, 1.5], [0.022, 2.7], [0.0145, 3.5], [0, 3.5]]
    r = lambda y: next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (r0, y0), (r1, y1) in zip(wood, wood[1:]) if y0 <= y <= y1 and y1 > y0)
    bands = [0.72 + 0.34 * i for i in range(8)]
    return item("Lance", "weapon/polearm", "THE KNIGHT'S LANCE of the fourteenth to sixteenth centuries, 3.7 m of ash couched under the right arm at the gallop: heavy swellings before and behind the narrow grip, the round steel vamplate that guards the hand, tapering away to a small steel point and its pennon (style war), or painted in bands for the lists and tipped with the coronel, whose three blunt prongs catch the shield without piercing it (joust)",
        {"style": {"pick": ["war", "war", "joust"]}}, {"wood": {"pick": ["ash", "oak"]}, "steel": "steel", "paint": {"pick": ["paint-red", "paint-blue", "paint-green", "paint-yellow"]}, "paint2": "paint-white", "pennon": {"pick": ["velvet-red", "velvet-blue", "velvet-green"]}, "leather": "leather-dark"}, [
            lathe("shaft", "wood", wood, sides=12), lathe("vamplate", "steel", [[0.036, 0.6], [0.06, 0.6], [0.095, 0.585], [0.118, 0.555], [0.122, 0.548], [0.118, 0.56], [0.095, 0.591], [0.06, 0.607], [0.036, 0.61]], sides=22, caps=False, smooth=True), lathe("grip", "leather", [[0.0195, 0.405], [0.0205, 0.41], [0.0205, 0.53], [0.0195, 0.535]], sides=10, caps=False), lathe("graper", "steel", [[0.03, 0.372], [0.045, 0.376], [0.045, 0.388], [0.022, 0.392]], sides=14, caps=False),
            *[lathe(f"band{i}", "paint" if i % 2 else "paint2", [[r(y) + 0.0008, y], [r(y + 0.34) + 0.0008, y + 0.34]], sides=12, caps=False, when=J) for i, y in enumerate(bands)],
            lathe("socketW", "steel", [[0.0165, 3.42], [0.0165, 3.5], [0.01, 3.56], [0, 3.56]], sides=8, caps=False, when=W), lathe("point", "steel", [[0.009, 3.54], [0.016, 3.58], [0, 3.72]], sides=4, faceted=True, caps=False, when=W),
            plate("pennon", "pennon", [[0.0, 3.36], [0.5, 3.28], [0.36, 3.22], [0.5, 3.14], [0.0, 3.1]], 0.004, [0.013, 0, 0], when=W),
            lathe("socketJ", "steel", [[0.017, 3.42], [0.018, 3.5], [0.03, 3.53], [0.03, 3.55], [0, 3.555]], sides=10, caps=False, when=J), lathe("prongs", "steel", [[0.0095, 0], [0.007, 0.045], [0.0085, 0.05], [0, 0.056]], [0, 3.548, 0, 0, 0, -12], sides=6, around={"n": 3, "r": 0.02}, when=J),
        ], hold={"grip": [0, 0.47, 0], "axis": [0, 1, 0], "face": [1, 0, 0], "carry": {"axis": [0, 1, 0], "face": [1, 0, 0]}, "follow": 0, "rest": "ground"}, era="1300-1600", region="Europe")


# ---- THE ARQUEBUS, stood on its butt as the musket is, the barrel up +y on the +x side; the lock on +z
def arquebus():
    b = 0.036                                                # (the barrel's axis ahead of the stock's middle)
    return item("Arquebus", "weapon/firearm", "THE ARQUEBUS, the matchlock of the sixteenth century, 1.3 m long: a plain eight-sided barrel with its flared muzzle pinned in a beech or walnut stock whose butt drops to the cheek; on its side the flat lockplate and the serpentine, an S of iron that holds the smouldering match and dips it into the pan when the long lever beneath is squeezed; the cord wound round the stock, the scouring stick under the barrel. It armed the Spanish tercios, Nobunaga's ranks at Nagashino and the Ottoman janissaries",
        {}, {"stock": {"pick": ["walnut", "birch", "cherry"]}, "barrel": "iron", "lock": "iron", "cord": "hemp", "ember": "#e8622a", "bone": "bone", "dark": "mouth-dark"}, [
            plate("stock", "stock", [[-0.075, 0], [-0.005, -0.0], [0.016, 0.06], [0.014, 0.2], [0.02, 0.32], [0.022, 0.38], [b - 0.006, 0.385], [b - 0.006, 1.2], [0.006, 1.21], [-0.002, 1.19], [-0.01, 0.6], [-0.018, 0.42], [-0.032, 0.34], [-0.05, 0.22], [-0.088, 0.05]], 0.044),
            lathe("barrel", "barrel", [[0, 0.36], [0.0185, 0.36], [0.0185, 0.62], [0.0145, 1.2], [0.0145, 1.27], [0.019, 1.3], [0.019, 1.315], [0.0085, 1.315], [0.008, 1.25], [0, 1.25]], [b, 0, 0], sides=8, faceted=True), lathe("boreEnd", "dark", [[0.0082, 1.26], [0, 1.26]], [b, 0, 0], sides=8), box("tang", "barrel", [0.006, 0.08, 0.014], [b - 0.013, 0.335, 0, 0, 0, -4]),
            box("sights", "barrel", [0.01, 0.014, 0.006], [[b + 0.019, 0.42, 0], [b + 0.0165, 1.285, 0]]), *[box(f"bands{i}", "lock", [0.05, 0.016, 0.048], [b - 0.02, y, 0]) for i, y in enumerate((0.74, 1.02))],
            # the lock: its plate, the pan with its cover at the breech, the serpentine with the match in its jaws, the lever
            plate("lockPlate", "lock", [[-0.008, 0.3], [0.022, 0.3], [0.026, 0.4], [0.024, 0.53], [-0.002, 0.54], [-0.012, 0.42]], 0.005, [0, 0, 0.0235]), box("pan", "lock", [0.014, 0.034, 0.016], [b + 0.003, 0.405, 0.026]), box("panCover", "lock", [0.004, 0.04, 0.018], [b + 0.0125, 0.406, 0.027]), box("fenceShield", "lock", [0.018, 0.004, 0.02], [b + 0.008, 0.382, 0.027]),
            sweep("serpentine", "lock", [[0.008, 0.49, 0.03], [0.016, 0.515, 0.032], [0.036, 0.528, 0.034], [0.056, 0.512, 0.034], [0.06, 0.486, 0.033], [0.056, 0.468, 0.032]], radii=[0.0055, 0.005, 0.0045, 0.004, 0.004, 0.005], sides=6), rod("serpentinePin", "lock", 0.007, [0.008, 0.49, 0.024], [0.008, 0.49, 0.038], 8),
            rod("matchEnd", "cord", 0.0045, [0.062, 0.49, 0.033], [0.05, 0.446, 0.03], 6), sphere("ember", "ember", 0.005, [0.0495, 0.444, 0.03], sides=6),
            sweep("lever", "lock", [[-0.012, 0.42, 0], [-0.035, 0.4, 0], [-0.055, 0.34, 0], [-0.072, 0.25, 0], [-0.084, 0.2, 0]], r=0.004, sides=5), rod("scouringStick", "stock", 0.0042, [b - 0.036, 0.62, 0], [b - 0.036, 1.27, 0], 6),
            # the cord, wound three times round the butt's neck, its tail hanging
            sweep("match", "cord", [[0.06, 0.492, 0.034], [0.075, 0.45, 0.045], [0.06, 0.34, 0.05], [0.02, 0.26, 0.03]], r=0.0042, sides=5), *[sweep(f"matchTurn{i}", "cord", [[-0.0215 + x, y + x * 0.12, z] for x, z in ((-0.041, 0), (-0.036, 0.0265), (0, 0.027), (0.033, 0.0265), (0.0395, 0), (0.033, -0.0265), (0, -0.027), (-0.036, -0.0265))], r=0.0042, sides=5, closed=True, seg=2) for i, y in enumerate((0.256, 0.246, 0.236))], sweep("matchTail", "cord", [[0.012, 0.236, 0.022], [0.026, 0.19, 0.032], [0.018, 0.12, 0.034], [0.03, 0.08, 0.03]], r=0.0042, sides=5),
            box("buttPlate", "lock", [0.084, 0.006, 0.046], [-0.04, 0.0015, 0]), sphere("inlay", "bone", 0.008, [-0.035, 0.12, 0.022], sides=8, stretch=[1, 1.4, 0.2]),
        ], hold={"grip": [-0.005, 0.32, 0], "axis": [0, 1, 0], "face": [1, 0, 0], "grip2": [0.01, 0.8, 0], "carry": IRON_MASTER, "follow": 0, "rest": "ground"}, era="1470-1640", region="Europe, the Ottoman lands, India, Japan")


# ---- THE MAXIM GUN, its muzzle to +x, the gunner behind at -x: on the TRIPOD of the British army or the wheeled
# Sokolov mount of the Russian one with its shield (`mount`)
def maxim_gun():
    Tp, So = {"mount": "tripod"}, {"mount": "sokolov"}
    y = 0.62
    leg = lambda id_, a, b, r=0.024: rod(id_, "frame", r, a, b, 8, when=Tp)
    rounds = [[0.115 + 0.018 * math.sin(i * 0.35) * 0, y - 0.005 - 0.0185 * max(0, i - 1) - 0.0, 0.055 + 0.017 * min(i, 2.2) + 0.012 * math.sin(i * 0.5)] for i in range(18)]
    return item("Maxim gun", "weapon/firearm", "THE MAXIM GUN (1884), the first machine gun to load itself by its own recoil, 600 rounds a minute: the barrel in its fat water jacket, four litres boiled off in a few minutes' firing, the long flat box of the lock, the canvas belt drawn across through the feed block from its box, the spade handles behind with the trigger between, the tangent sight; on the infantry's tripod (mount tripod) or the Russian wheeled carriage with its turntable, trail and shield (sokolov). The guns of the colonial wars and of 1914",
        {"mount": {"pick": ["tripod", "tripod", "sokolov"]}}, {"metal": "gunmetal", "jacket": {"pick": ["gunmetal", "brass", "olive-drab"]}, "brass": "brass", "frame": {"pick": ["olive-drab", "gunmetal"]}, "wood": "walnut", "iron": "gunmetal", "belt": "canvas", "box": {"pick": ["oak", "olive-drab"]}, "leather": "leather", "dark": "mouth-dark"}, [
            lathe("jacket", "jacket", [[0, 0], [0.05, 0], [0.054, 0.006], [0.054, 0.02], [0.05, 0.026], [0.05, 0.58], [0.054, 0.586], [0.054, 0.605], [0.05, 0.612], [0.03, 0.62], [0, 0.62]], X(0.2, y + 0.005), sides=20), lathe("muzzle", "metal", [[0, 0.6], [0.02, 0.6], [0.02, 0.66], [0.028, 0.67], [0.028, 0.72], [0.011, 0.722], [0.01, 0.7], [0, 0.7]], X(0.2, y + 0.005), sides=12), lathe("muzzleHole", "dark", [[0.0102, 0.7005], [0, 0.7005]], X(0.2, y + 0.005), sides=8, double=True),
            lathe("fillers", "brass", [[0, 0], [0.011, 0], [0.011, 0.014], [0.015, 0.016], [0.015, 0.024], [0, 0.026]], [[0.27, y + 0.052, 0], [0.74, y + 0.052, 0]], sides=10), rod("drain", "brass", 0.009, [0.76, y - 0.06, 0], [0.76, y - 0.04, 0], 8),
            box("receiver", "metal", [0.38, 0.13, 0.078], [0.01, y - 0.005, 0]), box("receiverLid", "metal", [0.3, 0.012, 0.084], [-0.03, y + 0.066, 0]), box("backPlate", "metal", [0.014, 0.15, 0.09], [-0.185, y - 0.005, 0]), box("feedBlock", "brass", [0.085, 0.055, 0.12], [0.115, y + 0.03, 0]),
            box("fusee", "metal", [0.24, 0.07, 0.022], [0.0, y - 0.005, -0.048]), lathe("crankPivot", "metal", [[0, 0], [0.018, 0], [0.018, 0.016], [0, 0.018]], Z(-0.06, y + 0.005, 0.038), sides=12), sweep("crankHandle", "metal", [[-0.06, y + 0.005, 0.05], [-0.1, y + 0.02, 0.054], [-0.14, y + 0.035, 0.056]], section=[0.018, 0.01], up=[0, 0, 1]), sphere("crankKnob", "metal", 0.014, [-0.146, y + 0.038, 0.062], sides=8),
            rod("spadeBars", "metal", 0.008, [-0.185, 0, -0.05], [-0.245, 0, -0.05], 6, at=[[0, y + 0.05, 0], [0, y - 0.06, 0]], mirror="z"), lathe("spadeGrips", "wood", [[0.011, 0], [0.016, 0.03], [0.014, 0.06], [0.017, 0.09], [0.011, 0.124]], [-0.245, y - 0.066, 0.05], sides=10, mirror="z"), box("spadeTie", "metal", [0.012, 0.014, 0.1], [[-0.215, y + 0.05, 0], [-0.215, y - 0.06, 0]]), box("trigger", "metal", [0.006, 0.05, 0.022], [-0.222, y + 0.016, 0]),
            box("rearSight", "metal", [0.006, 0.075, 0.03], [-0.1, y + 0.108, 0]), box("rearSightBar", "brass", [0.01, 0.01, 0.036], [-0.1, y + 0.11, 0]), plate("foreSight", "metal", [[-0.012, 0], [0.012, 0], [0.003, 0.03], [-0.003, 0.03]], 0.006, [0.6, y + 0.052, 0]),
            # the belt: canvas pockets, the brass rounds lying across it, out of its box at the right (+z)
            sweep("belt", "belt", [[0.115, y + 0.03, 0.055], [0.115, y + 0.022, 0.09], [0.115, y - 0.03, 0.118], [0.115, y - 0.15, 0.122], [0.115, y - 0.27, 0.125]], section=[0.05, 0.005], up=[0, 0, 1], seg=3),
            rod("rounds", "brass", 0.0058, [0.083, 0, 0], [0.155, 0, 0], 6, at=[[0, y + 0.0265 - 0.0, 0.07], [0, y + 0.018, 0.088]] + [[0, y - 0.006 - 0.0155 * i, 0.112 + 0.001 * i if i else 0.106] for i in range(15)]),
            box("beltBoxT", "box", [0.24, 0.19, 0.11], [0.115, 0.3, 0.13], when=Tp), box("beltBoxLip", "box", [0.25, 0.012, 0.12], [0.115, 0.392, 0.13], when=Tp), box("boxArm", "frame", [0.06, 0.02, 0.1], [0.06, 0.23, 0.07], when=Tp), box("boxShelf", "frame", [0.25, 0.012, 0.13], [0.115, 0.2, 0.13], when=Tp),
            box("cradle", "frame", [0.16, 0.03, 0.06], [0.06, y - 0.083, 0]),
            # the tripod: the socket and its crosshead, two short legs ahead, the long one behind, the elevating screw
            lathe("socket", "frame", [[0, 0.3], [0.05, 0.3], [0.056, 0.33], [0.056, 0.4], [0.034, 0.43], [0.03, 0.52], [0.045, 0.53], [0.045, y - 0.095], [0, y - 0.095]], [0.06, 0, 0], sides=14, when=Tp), leg("legA", [0.08, 0.37, 0.03], [0.5, 0.03, 0.38]), leg("legB", [0.08, 0.37, -0.03], [0.5, 0.03, -0.38]), leg("legC", [0.02, 0.37, 0], [-0.78, 0.034, 0], 0.028),
            lathe("shoes", "frame", [[0, 0], [0.045, 0], [0.045, 0.01], [0.02, 0.03], [0, 0.03]], [[0.5, 0, 0.38], [0.5, 0, -0.38], [-0.78, 0, 0]], sides=10, when=Tp), rod("elevator", "metal", 0.012, [-0.13, y - 0.06, 0], [-0.13, 0.32, 0], 8, when=Tp), lathe("elevatorWheel", "brass", [[0.012, 0], [0.05, 0], [0.05, 0.01], [0.012, 0.01]], [-0.13, 0.41, 0], sides=14, when=Tp), box("elevatorFoot", "frame", [0.05, 0.05, 0.04], [-0.13, 0.305, 0], when=Tp),
            box("seat", "leather", [0.17, 0.03, 0.2], [-0.56, 0.18, 0, 0, 0, 0], when=Tp), box("seatPost", "frame", [0.03, 0.07, 0.04], [-0.56, 0.14, 0], when=Tp),
            # the Sokolov carriage: two small wheels, the turntable, the arched trail to pull it by, the shield
            *[{**q, "when": So} for q in wheel("wheel", 0.1, 0.25, 0.26, 0.25, 8, 0.045, 0.05, mirror="z")], rod("axle", "frame", 0.02, [0.1, 0.25, -0.33], [0.1, 0.25, 0.33], 8, when=So), lathe("turntable", "frame", [[0, 0.33], [0.05, 0.31], [0.16, 0.33], [0.16, 0.36], [0, 0.37]], [0.05, 0, 0], sides=22, when=So), box("bedS", "frame", [0.3, 0.1, 0.12], [0.06, 0.29, 0], when=So),
            lathe("postS", "frame", [[0.05, 0.36], [0.036, 0.4], [0.036, y - 0.095]], [0.06, 0, 0], sides=12, caps=False, when=So), rod("elevatorS", "metal", 0.011, [-0.09, 0.35, 0], [-0.12, y - 0.06, 0], 8, when=So), lathe("elevatorWheelS", "brass", [[0.011, 0], [0.042, 0], [0.042, 0.01], [0.011, 0.01]], toward([-0.1, 0.44, 0], [-0.03, 0.21, 0]), sides=14, when=So),
            sweep("trail", "frame", [[-0.06, 0.28, 0.07], [-0.3, 0.2, 0.09], [-0.7, 0.05, 0.1], [-0.92, 0.02, 0.07], [-0.96, 0.02, 0], [-0.92, 0.02, -0.07], [-0.7, 0.05, -0.1], [-0.3, 0.2, -0.09], [-0.06, 0.28, -0.07]], r=0.018, sides=7, seg=3, when=So), rod("trailTie", "frame", 0.014, [-0.5, 0.122, -0.096], [-0.5, 0.122, 0.096], 6, when=So),
            plate("shield", "frame", [[-0.25, 0.39], [-0.055, 0.39], [-0.055, y + 0.05], [0.055, y + 0.05], [0.055, 0.39], [0.25, 0.39], [0.25, 0.83], [0.19, 0.9], [-0.19, 0.9], [-0.25, 0.83]], 0.008, [0.235, 0, 0, 90, -4, 0], when=So), box("shieldArms", "frame", [0.12, 0.02, 0.02], [0.18, 0.45, 0.04], mirror="z", when=So), rod("shieldStays", "frame", 0.01, [0.1, 0.36, 0.04], [0.22, 0.46, 0.09], 6, mirror="z", when=So),
        ], era="1884-1945", region="everywhere")


# ---- THE TOWED HOWITZER, the M101 105 mm of 1941 and its like: in action, its split trail spread behind; `gun` raises
# the barrel, `turn` trains it
def howitzer():
    ty, R = 1.02, 0.46
    tyre = lambda id_, z, **k: [lathe(id_ + "Tyre", "rubber", [[0.27, -0.09], [0.4, -0.1], [0.45, -0.08], [R, -0.04], [R, 0.04], [0.45, 0.08], [0.4, 0.1], [0.27, 0.09]], Z(0, R, z), sides=30, caps=False, **k), lathe(id_ + "Disc", "paint", [[0, 0.03], [0.1, 0.035], [0.12, 0.0], [0.22, -0.02], [0.25, 0.07], [0.275, 0.08], [0.275, -0.08], [0, -0.06]], Z(0, R, z), sides=30, **k), lathe(id_ + "Nuts", "metal", [[0.012, 0], [0.012, 0.02], [0, 0.02]], [[x, R + y, z, 0, 90, 0] for x, y in (polar(0.16, 60 * i) for i in range(6))], sides=6, **k), lathe(id_ + "Cap", "metal", [[0.06, 0.03], [0.055, 0.1], [0, 0.11]], Z(0, R, z), sides=14, **k)]
    a = 24                                                   # (each trail's leg turned out)
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    leg = lambda d, y, o=0.0: [-0.12 - d * c, y, 0.3 + d * s + o]
    gun = [
        lathe("barrel", "metal", [[0.115, -0.62], [0.115, -0.2], [0.1, -0.18], [0.095, 0.5], [0.083, 0.52], [0.074, 1.72], [0.08, 1.73], [0.08, 1.8], [0.0525, 1.8], [0.0525, 1.1], [0, 1.1]], X(0, ty + 0.13), sides=22), box("breech", "metal", [0.3, 0.27, 0.27], [-0.72, ty + 0.13, 0]), box("breechBlock", "steel", [0.13, 0.14, 0.3], [-0.74, ty + 0.13, 0.012]), sweep("breechLever", "steel", [[-0.74, ty + 0.27, 0.08], [-0.72, ty + 0.32, 0.1], [-0.6, ty + 0.34, 0.11]], r=0.011, sides=6),
        box("cradle", "paint", [1.75, 0.07, 0.17], [0.02, ty - 0.015, 0]), lathe("recoil", "paint", [[0, -0.8], [0.055, -0.8], [0.055, 0.98], [0.04, 1.0], [0, 1.0]], X(0, ty - 0.085), sides=16), lathe("recuperator", "paint", [[0, -0.45], [0.05, -0.45], [0.05, 0.9], [0.035, 0.92], [0, 0.92]], X(0, ty + 0.285), sides=16), box("recuperatorBand", "paint", [0.05, 0.17, 0.12], [[x, ty + 0.235, 0] for x in (-0.3, 0.3, 0.75)]), box("barrelClamp", "paint", [0.08, 0.16, 0.22], [0.86, ty + 0.04, 0]),
        rod("trunnion", "metal", 0.05, [0, ty - 0.02, -0.27], [0, ty - 0.02, 0.27], 14), sweep("elevatingArc", "metal", [[-0.3 * math.cos(math.radians(q)), ty - 0.06 - 0.36 * math.sin(math.radians(q)), 0.0] for q in (0, 20, 40, 60, 80, 100)], section=[0.05, 0.04], up=[0, 0, 1], seg=1), box("sightBracket", "metal", [0.06, 0.34, 0.03], [-0.18, ty + 0.16, -0.24]), box("sight", "dark", [0.1, 0.1, 0.07], [-0.18, ty + 0.36, -0.24]), rod("sightEye", "dark", 0.018, [-0.27, ty + 0.36, -0.24], [-0.2, ty + 0.36, -0.24], 10)]
    return item("Howitzer", "weapon/siege", "A TOWED FIELD HOWITZER of 105 mm, of the type of the American M101 (1941), which armies of some sixty countries have used and some still do: 2.3 tonnes, a shell of 15 kg thrown 11 km in a high curve over hills and walls; the short barrel in its cradle between the recoil cylinder below and the recuperator above, rubber tyres to be towed by a lorry, the shield in front of the crew, the split trail opened behind it with its spades dug in (`gun` raises the barrel, `turn` trains it)",
        {"gun": 0.45, "turn": 0}, {"paint": {"pick": ["olive-drab", "#6f6a4c", "#55605a"]}, "metal": "gunmetal", "steel": "steel", "rubber": "rubber", "dark": "plastic-black", "brass": "brass", "wood": "pine"}, [
            *tyre("wheel", 0.84, mirror="z"), rod("axle", "metal", 0.05, [0, R, -0.82], [0, R, 0.82], 12), box("axleBeam", "paint", [0.2, 0.16, 1.1], [0, R + 0.03, 0]), lathe("pivot", "paint", [[0.16, R + 0.1], [0.16, R + 0.2], [0.13, R + 0.22], [0, R + 0.22]], sides=20),
            # the top carriage that turns on the axle's pivot: its two cheeks, the gun between them, the handwheels; the shield in front
            hinge("carriage", [0, 0, 0], [box("bed", "paint", [0.5, 0.06, 0.6], [-0.02, R + 0.24, 0]), plate("cheek", "paint", [[-0.26, R + 0.26], [0.22, R + 0.26], [0.1, ty + 0.06], [-0.1, ty + 0.06]], 0.035, [0, 0, 0.235], mirror="z"), rod("trainShaft", "metal", 0.014, [-0.2, 0.84, -0.25], [-0.42, 0.9, -0.42], 8), lathe("trainWheel", "metal", [[0.1, -0.01], [0.12, -0.01], [0.12, 0.01], [0.1, 0.01], [0.1, -0.01]], toward([-0.42, 0.9, -0.42], [-0.22, 0.06, -0.17]), sides=20, caps=False), rod("trainSpoke", "metal", 0.007, [-0.42, 0.79, -0.42], [-0.42, 1.01, -0.42], 6),
                rod("raiseShaft", "metal", 0.014, [-0.1, 0.84, 0.24], [-0.1, 0.84, 0.42], 8), lathe("raiseWheel", "metal", [[0.11, -0.01], [0.13, -0.01], [0.13, 0.01], [0.11, 0.01], [0.11, -0.01]], Z(-0.1, 0.84, 0.41), sides=20, caps=False), rod("raiseSpoke", "metal", 0.007, [-0.1, 0.72, 0.41], [-0.1, 0.96, 0.41], 6), rod("raiseGrip", "wood", 0.012, [-0.1, 0.95, 0.42], [-0.1, 0.95, 0.49], 8),
                hinge("gunBarrel", [0, ty - 0.02, 0], gun, axis=(0, 0, 1), max_=60, by="gun"),
                plate("shield", "paint", [[0.17, 0.62], [0.72, 0.62], [0.72, 1.12], [0.56, 1.5], [0.17, 1.5]], 0.008, [0.33, 0, 0, 90, -9, 0], mirror="z"), box("shieldArm", "paint", [0.24, 0.03, 0.03], [0.2, 0.8, 0.25], mirror="z")], axis=(0, 1, 0), max_=20, by="turn"),
            # the split trail: its two legs from the axle to the spades, the lunette on the one, handspikes, the rammer
            *[p for m in ({"mirror": "z"},) for p in (box("trailHead", "paint", [0.24, 0.2, 0.16], [-0.12, R + 0.0, 0.32], **m), sweep("trail", "paint", [leg(0, R), leg(1.2, 0.34), leg(2.65, 0.2)], section=[0.1, 0.14], up=[0, 1, 0], seg=1, **m), plate("spade", "metal", [[-0.17, -0.02], [0.17, -0.02], [0.2, 0.28], [-0.2, 0.28]], 0.015, [*leg(2.72, 0.0), 90 - a, 12, 0], **m), rod("grip", "metal", 0.01, leg(2.2, 0.36), leg(2.45, 0.35), 6, **m), rod("gripFoot", "metal", 0.01, leg(0, 0), leg(0, 0.14), 6, at=[[-d * c, 0.22, d * s] for d in (2.2, 2.45)], **m))],
            sweep("lunette", "metal", [[*leg(2.7, 0.22)], [*leg(2.84, 0.22)]], r=0.025, sides=8), hoop("lunetteRing", "metal", 0.055, 0.03, 0.025, leg(2.89, 0.22), 18),
            lathe("case", "brass", [[0, 0], [0.058, 0], [0.058, 0.008], [0.0545, 0.01], [0.0535, 0.37], [0.05, 0.37], [0.05, 0.3], [0, 0.3]], [[-1.0, 0, 1.28], [-1.16, 0, 1.36]], sides=18), lathe("round", "brass", [[0, 0], [0.058, 0], [0.058, 0.008], [0.0545, 0.01], [0.0535, 0.37], [0, 0.37]], [-1.0, 0, 1.5], sides=18), lathe("shell", "paint", [[0.052, 0.37], [0.052, 0.58], [0.03, 0.74], [0.018, 0.78], [0, 0.79]], [-1.0, 0, 1.5], sides=18),
        ], era="1935-2030", region="everywhere")


# ---- THE INFANTRY MORTAR of 81 mm after the Stokes-Brandt (1927): tube, base plate and bipod, `gun` raises it
def infantry_mortar():
    e = 62
    c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
    on = lambda d, o=0.0, z=0.0: [-0.34 + d * c - o * s, 0.1 + d * s + o * c, z]
    along = lambda d: toward(on(d), [c, s, 0])
    top = on(0.84)
    bomb = lambda at: [lathe("bomb", "paint", [[0.012, 0.0], [0.012, 0.09], [0.02, 0.1], [0.0395, 0.18], [0.0395, 0.24], [0.026, 0.31], [0.014, 0.335], [0.008, 0.35], [0, 0.35]], at, sides=18), lathe("bombBand", "band", [[0.0401, 0.215], [0.0401, 0.23]], at, sides=18, caps=False), box("bombFin", "metal", [0.078, 0.055, 0.003], [q for x, y, z, *r in at for q in ([x, y + 0.0275, z, 0, 0, 0], [x, y + 0.0275, z, 60, 0, 0], [x, y + 0.0275, z, 120, 0, 0])])]
    return item("Infantry mortar", "weapon/siege", "AN INFANTRY MORTAR of 81 mm, the pattern made in France in 1927 from the Stokes trench mortar of 1915 and copied by every army since: a smooth tube open at the top, a base plate that takes the kick into the ground, a bipod with screws to raise and to train it, 56 kg in three loads carried by its crew; the bomb dropped in at the muzzle falls on the pin, flies out at once and comes down steeply behind walls and into trenches 3 km away",
        {}, {"paint": {"pick": ["olive-drab", "#6f6a4c", "#55605a"]}, "metal": "gunmetal", "steel": "steel", "dark": "plastic-black", "band": "paint-yellow", "wood": "pine", "cord": "hemp"}, [
            # the base plate with its ribs and its handles, the ball of the tube in its socket; the tube with the cooling rings at its foot
            box("plate", "paint", [0.36, 0.014, 0.54], [-0.36, 0.045, 0, 0, 0, -6]), box("plateRib", "paint", [0.34, 0.05, 0.014], [[-0.36, 0.027, z, 0, 0, -6] for z in (-0.2, 0, 0.2)]), box("plateEdge", "paint", [0.014, 0.03, 0.54], [[-0.535, 0.058, 0, 0, 0, -6], [-0.185, 0.023, 0, 0, 0, -6]]), lathe("socket", "metal", [[0.07, 0.045], [0.06, 0.08], [0.045, 0.1], [0, 0.1]], [-0.35, 0, 0], sides=18), sweep("plateHandle", "metal", [[-0.43, 0.05, 0.255], [-0.43, 0.07, 0.3], [-0.29, 0.056, 0.3], [-0.29, 0.036, 0.255]], r=0.008, sides=6, seg=2, mirror="z"),
            lathe("tube", "paint", [[0, 0], [0.024, 0.01], [0.026, 0.04], [0.038, 0.06], [0.048, 0.07], [0.048, 0.36], [0.0455, 0.37], [0.0455, 1.2], [0.05, 1.205], [0.05, 1.26], [0.0407, 1.26], [0.0407, 0.9], [0, 0.9]], along(0), sides=24),
            # the bipod: the collar round the tube, the two recoil cylinders, the yoke and its traversing screw, the elevating screw in its sleeve, legs, chain and spiked feet
            lathe("collar", "metal", [[0.0455, -0.03], [0.062, -0.028], [0.062, 0.028], [0.0455, 0.03]], along(0.84), sides=20, caps=False), rod("buffer", "metal", 0.014, on(0.84, -0.055, 0.045), on(0.66, -0.055, 0.045), 10, mirror="z"), rod("bufferBar", "metal", 0.011, on(0.84, -0.055, -0.06), on(0.84, -0.055, 0.06), 8), rod("traverse", "metal", 0.013, on(0.84, -0.095, -0.13), on(0.84, -0.095, 0.13), 10), box("yokeBlock", "metal", [0.05, 0.06, 0.07], [*on(0.84, -0.075), 0, 0, e]), lathe("traverseKnob", "dark", [[0, 0], [0.03, 0], [0.03, 0.016], [0, 0.018]], [*on(0.84, -0.095, 0.13), 0, 90, 0], sides=14), box("sight", "dark", [0.05, 0.08, 0.04], [*on(0.9, 0.02, -0.11)]), rod("sightArm", "metal", 0.008, on(0.84, -0.04, -0.06), on(0.9, 0.0, -0.11), 6), rod("sightTube", "dark", 0.012, [on(0.9)[0] - 0.09, on(0.9)[1] + 0.045, -0.11], [on(0.9)[0] + 0.02, on(0.9)[1] + 0.045, -0.11], 10),
            *[rod("screw", "steel", 0.012, on(0.84, -0.11), [on(0.84)[0] + 0.19, 0.44, 0], 10), rod("sleeve", "paint", 0.022, [on(0.84)[0] + 0.155, 0.6, 0], [on(0.84)[0] + 0.21, 0.36, 0], 12), rod("crank", "metal", 0.008, [on(0.84)[0] + 0.175, 0.5, 0], [on(0.84)[0] + 0.19, 0.505, 0.09], 6), rod("crankGrip", "dark", 0.011, [on(0.84)[0] + 0.19, 0.505, 0.085], [on(0.84)[0] + 0.24, 0.515, 0.085], 8)],
            rod("leg", "paint", 0.016, [top[0] + 0.168, 0.55, 0.012], [top[0] + 0.3, 0.03, 0.27], 10, mirror="z"), lathe("shoe", "metal", [[0, 0], [0.012, 0.0], [0.034, 0.026], [0.034, 0.034], [0.018, 0.05], [0, 0.05]], [top[0] + 0.302, 0, 0.274], sides=12, mirror="z"), sweep("chain", "metal", [[top[0] + 0.25, 0.22, 0.175], [top[0] + 0.25, 0.17, 0.08], [top[0] + 0.25, 0.155, 0], [top[0] + 0.25, 0.17, -0.08], [top[0] + 0.25, 0.22, -0.175]], r=0.005, sides=5, seg=2),
            # three bombs standing ready in their open box
            box("crateSide", "wood", [0.34, 0.16, 0.014], [-0.3, 0.095, 0.62], along={"n": 2, "from": [0, 0, -0.07], "to": [0, 0, 0.07]}), box("crateEnd", "wood", [0.014, 0.16, 0.126], [[x, 0.095, 0.62] for x in (-0.463, -0.137)]), box("crateFloor", "wood", [0.34, 0.015, 0.154], [-0.3, 0.0075, 0.62]), *bomb([[x, 0.015, 0.62] for x in (-0.4, -0.3, -0.2)]),
        ], era="1915-2030", region="everywhere")


# ==== OF THE WORKSHOP AND THE LABORATORY (2027-01-01) ===============================================================
# ---- THE LATHE (`style`): the turner's pole lathe or the machine shop's screw-cutting lathe; the work's axis along x,
# the headstock at -x, the turner at +z
def lathe_machine():
    P, E = {"style": "pole"}, {"style": "engine"}
    c = 1.04                                                  # (the centres' height)
    leg = [[0.021, 0], [0.03, 0.02], [0.022, 0.06], [0.034, 0.1], [0.026, 0.13], [0.022, 0.3], [0.033, 0.42], [0.022, 0.5], [0.034, 0.53], [0.034, 0.66]]
    step = [[0.1, -0.02], [0.1, 0.03], [0.078, 0.03], [0.078, 0.08], [0.056, 0.08], [0.056, 0.13], [0, 0.13]]
    return item("Lathe", "furniture/workshop", "THE LATHE, which turns the work against the tool: the turner's POLE LATHE (style pole), unchanged from the Viking age to the chair bodgers of 1950 -- two heads wedged between the rails of its bed, the chair leg spinning between their points by a cord wound once round it, from the treadle up to a springy pole that pulls it back; and the ENGINE LATHE (style engine) of the machine shop after Maudslay's of 1800 -- an iron bed, a headstock with its belt cone, gears and chuck, the carriage driven along by the long lead screw, the tailstock with its handwheel",
        {"style": {"pick": ["pole", "engine"]}}, {"wood": {"pick": ["oak", "ash", "birch"]}, "work": "birch", "cord": "hemp", "iron": "iron", "paint": {"pick": ["#4a5a52", "#3f4a55", "paint-grey"]}, "steel": "steel", "dark": "gunmetal", "belt": "leather", "grip": "plastic-black", "shaving": "#d9bd8c"}, [
            # THE POLE LATHE: the trestle bed, the two heads and their wedges, the work, the rest, treadle, cord and pole
            box("rails", "wood", [1.9, 0.14, 0.07], [0, 0.78, 0.075], mirror="z", when=P), *[beam(f"trestle{i}", "wood", [x * 1.08, 0, 0.34], [x, 0.84, 0.08], 0.08, 0.07, mirror="z", when=P) for i, x in enumerate((-0.82, 0.82))], box("trestleTies", "wood", [0.06, 0.07, 0.5], [[x, 0.36, 0] for x in (-0.855, 0.855)], when=P), rod("stretcher", "wood", 0.03, [-0.85, 0.36, 0], [0.85, 0.36, 0], 8, when=P),
            box("heads", "wood", [0.13, 0.62, 0.078], [[x, 0.87, 0] for x in (-0.5, 0.46)], when=P), box("headCaps", "wood", [0.13, 0.33, 0.16], [[x, 1.015, 0] for x in (-0.5, 0.46)], when=P), box("wedges", "wood", [0.045, 0.05, 0.34], [[x, 0.665, 0, 0, 4, 0] for x in (-0.5, 0.46)], when=P), *[lathe(f"point{i}", "iron", [[0.011, 0], [0.011, 0.06], [0, 0.1]], [x, c, 0, 0, 0, -90 * s], sides=8, when=P) for i, (x, s) in enumerate(((-0.45, 1), (0.41, -1)))],
            lathe("work", "work", [[r, y] for r, y in leg], X(-0.35, c), sides=14, when=P), box("restArms", "wood", [0.045, 0.045, 0.24], [[x, 0.985, 0.15] for x in (-0.5, 0.46)], when=P), box("rest", "wood", [1.1, 0.06, 0.03], [-0.02, 0.985, 0.13], when=P),
            lathe("cordTurns", "cord", [[0.03, -0.014], [0.036, -0.008], [0.03, 0], [0.036, 0.008], [0.03, 0.014]], X(-0.14, c), sides=12, caps=False, when=P), rod("cordUp", "cord", 0.0045, [-0.14, c, -0.033], [-0.16, 2.5, -0.05], 5, when=P), rod("cordDown", "cord", 0.0045, [-0.14, c, 0.033], [-0.12, 0.2, 0.36], 5, when=P), beam("treadle", "wood", [-0.12, 0.22, 0.42], [-0.12, 0.03, -0.55], 0.09, 0.025, when=P), rod("treadleBar", "wood", 0.022, [-0.5, 0.215, 0.38], [0.26, 0.215, 0.38], 8, when=P),
            *[beam(f"poleFork{i}", "wood", [x, 0, -0.62], [x, h, -0.58], 0.09, 0.09, when=P) for i, (x, h) in enumerate(((-2.1, 1.85), (-1.25, 2.3)))], sweep("pole", "wood", [[-2.5, 1.74, -0.6], [-2.1, 1.9, -0.6], [-1.25, 2.34, -0.56], [-0.65, 2.53, -0.28], [-0.14, 2.5, -0.045]], radii=[0.034, 0.032, 0.026, 0.018, 0.011], sides=7, when=P), box("forkPins", "wood", [0.05, 0.2, 0.05], [[x, h + 0.03, z] for x, h in ((-2.1, 1.92), (-1.25, 2.36)) for z in (-0.665, -0.5)], when=P),
            rod("gouge", "iron", 0.008, [0.15, 1.022, 0.1], [0.19, 1.02, 0.3], 6, when=P),
            *[box(f"chips{i}", "shaving", [0.05, 0.006, 0.012], [[-0.3 + 0.13 * ((k * 7 + i * 3) % 6), 0.004 + 0.003 * i, 0.15 + 0.09 * ((k * 5 + i) % 4), 47 * k + 30 * i, 0, 0] for k in range(8)], when=P) for i in range(2)],
            # THE ENGINE LATHE: bed and ways on two cabinet legs, the tray
            loft("bed", "paint", [[-1.0, 0.13, 0.72, 0.9], [1.0, 0.13, 0.72, 0.9]], 0.02, seg=1, when=E), box("ways", "steel", [1.98, 0.025, 0.045], [[0, 0.91, z] for z in (-0.1, 0.1)], when=E), box("legLeft", "paint", [0.5, 0.7, 0.36], [-0.72, 0.37, 0], when=E), box("legRight", "paint", [0.3, 0.7, 0.36], [0.82, 0.37, 0], when=E), box("feet", "paint", [0.06, 0.02, 0.44], [[x, 0.01, 0] for x in (-0.93, -0.51, 0.7, 0.94)], when=E), box("tray", "dark", [1.9, 0.03, 0.52], [0, 0.705, 0], when=E), box("legPanel", "dark", [0.36, 0.5, 0.01], [-0.72, 0.38, 0.183], when=E),
            # ...the headstock, its spindle, back gear, belt cone, the gear train's guard, the chuck and the work
            box("headBase", "paint", [0.5, 0.06, 0.28], [-0.72, 0.945, 0], when=E), loft("headCheeks", "paint", [[-0.03, 0.12, 0.96, 1.16], [0.03, 0.12, 0.96, 1.16]], [0.0, 0.1], seg=1, at=[[-0.94, 0, 0], [-0.5, 0, 0]], when=E), rod("spindle", "steel", 0.022, [-1.02, c, 0], [-0.44, c, 0], 12, when=E), lathe("cone", "dark", step, X(-0.86, c), sides=24, when=E), lathe("bull", "dark", [[0, 0], [0.115, 0], [0.115, 0.03], [0, 0.03]], X(-0.63, c), sides=36, faceted=True, when=E),
            rod("backShaft", "steel", 0.014, [-0.9, c + 0.02, -0.15], [-0.54, c + 0.02, -0.15], 8, when=E), lathe("backGears", "dark", [[0, 0], [0.045, 0], [0.045, 0.035], [0, 0.035]], [X(-0.635, c + 0.02, -0.15), X(-0.84, c + 0.02, -0.15)], sides=16, faceted=True, when=E), box("backBrackets", "paint", [0.03, 0.16, 0.05], [[x, c - 0.03, -0.14] for x in (-0.92, -0.52)], when=E),
            loft("gearGuard", "paint", [[-1.05, 0.14, 0.72, 1.14], [-0.98, 0.14, 0.72, 1.14]], 0.06, seg=1, when=E),
            lathe("chuck", "steel", [[0, 0], [0.05, 0], [0.05, 0.025], [0.09, 0.03], [0.09, 0.09], [0.03, 0.09], [0, 0.09]], X(-0.46, c), sides=24, when=E), box("jaw", "dark", [0.05, 0.05, 0.024], [[-0.35, c + 0.05 * math.cos(math.radians(t)), 0.05 * math.sin(math.radians(t)), 0, t, 0] for t in (0, 120, 240)], when=E), rod("bar", "steel", 0.024, [-0.38, c, 0], [0.3, c, 0], 16, when=E),
            # ...the carriage: saddle, apron, cross slide, tool post; the lead screw and feed rod before the bed
            box("saddle", "paint", [0.3, 0.04, 0.34], [-0.02, 0.943, 0.02], when=E), box("apron", "paint", [0.28, 0.2, 0.05], [-0.02, 0.845, 0.165], when=E), box("crossSlide", "steel", [0.12, 0.03, 0.26], [-0.02, 0.975, 0.06], when=E), box("topSlide", "steel", [0.17, 0.028, 0.08], [-0.01, 1.003, 0.09], when=E), box("toolPost", "dark", [0.07, 0.055, 0.07], [-0.05, 1.043, 0.09], when=E), box("tool", "steel", [0.014, 0.014, 0.1], [-0.05, c - 0.005, 0.06], when=E), rod("postScrew", "steel", 0.008, [-0.05, 1.06, 0.09], [-0.05, 1.1, 0.09], 8, when=E), rod("postLever", "steel", 0.005, [-0.05, 1.09, 0.09], [0.04, 1.11, 0.11], 6, when=E),
            lathe("handwheel", "steel", [[0.055, -0.007], [0.07, 0], [0.055, 0.007], [0.048, 0], [0.055, -0.007]], Z(-0.1, 0.85, 0.215), sides=18, caps=False, when=E), box("handwheelSpokes", "steel", [0.11, 0.012, 0.006], [[-0.1, 0.85, 0.215, 0, 0, a] for a in (0, 60, 120)], when=E), rod("handwheelAxle", "steel", 0.008, [-0.1, 0.85, 0.18], [-0.1, 0.85, 0.225], 8, when=E), rod("handwheelGrip", "grip", 0.008, [-0.1, 0.91, 0.215], [-0.1, 0.91, 0.27], 8, when=E), rod("crossHandle", "steel", 0.007, [-0.02, 0.975, 0.18], [-0.02, 0.975, 0.25], 8, when=E), rod("crossCrank", "steel", 0.006, [-0.06, 0.975, 0.245], [0.03, 0.975, 0.245], 6, when=E), rod("crossGrip", "grip", 0.008, [0.028, 0.975, 0.24], [0.028, 0.975, 0.29], 8, when=E), rod("engage", "steel", 0.006, [0.06, 0.86, 0.19], [0.09, 0.93, 0.24], 6, when=E), sphere("engageKnob", "grip", 0.013, [0.09, 0.935, 0.243], sides=8, when=E),
            lathe("leadScrew", "steel", [[0.0135 - 0.002 * (i % 2), i * 0.02] for i in range(91)], X(-0.97, 0.79, 0.165), sides=10, when=E), rod("feedRod", "steel", 0.008, [-0.97, 0.745, 0.165], [0.9, 0.745, 0.165], 8, when=E), box("screwBearing", "paint", [0.05, 0.12, 0.08], [0.9, 0.77, 0.155], when=E), box("feedBox", "paint", [0.34, 0.15, 0.07], [-0.72, 0.8, 0.16], when=E), rod("feedLever", "steel", 0.006, [-0.72, 0.8, 0.19], [-0.69, 0.72, 0.24], 6, when=E), sphere("feedKnob", "grip", 0.013, [-0.69, 0.715, 0.243], sides=8, when=E),
            # ...the tailstock on the ways
            box("tailBase", "paint", [0.2, 0.05, 0.25], [0.6, 0.946, 0], when=E), loft("tailBody", "paint", [[0.52, 0.045, 0.965, 1.085], [0.6, 0.05, 0.965, 1.095], [0.72, 0.045, 0.965, 1.085]], 0.035, seg=2, when=E), rod("quill", "steel", 0.02, [0.38, c, 0], [0.53, c, 0], 12, when=E), lathe("centre", "steel", [[0.013, 0], [0.013, 0.03], [0, 0.07]], [0.38, c, 0, 0, 0, 90], sides=10, when=E), lathe("tailWheel", "steel", [[0.055, -0.007], [0.07, 0], [0.055, 0.007], [0.048, 0], [0.055, -0.007]], X(0.79, c), sides=18, caps=False, when=E), box("tailSpokes", "steel", [0.006, 0.012, 0.11], [[0.79, c, 0, 0, a, 0] for a in (0, 60, 120)], when=E), rod("tailScrew", "steel", 0.01, [0.7, c, 0], [0.8, c, 0], 8, when=E), rod("tailGrip", "grip", 0.008, [0.79, c + 0.06, 0], [0.85, c + 0.06, 0], 8, when=E), rod("tailClamp", "steel", 0.006, [0.56, 1.09, 0], [0.55, 1.15, 0.05], 6, when=E),
        ], era="800-2030", region="everywhere")


# ---- THE POWER LOOM of cast iron, the weaver at +z, the cloth rolled up before them, the warp beam behind
def power_loom():
    W = 0.78                                                  # (the side frames' place, half the loom's breadth)
    frame = [[-0.62, 0], [-0.5, 0], [-0.44, 0.34], [0.38, 0.34], [0.46, 0], [0.58, 0], [0.56, 0.66], [0.52, 0.9], [0.4, 0.9], [0.36, 0.62], [0.16, 0.62], [0.13, 1.36], [-0.02, 1.36], [-0.06, 0.62], [-0.42, 0.62], [-0.46, 0.98], [-0.62, 0.98], [-0.6, 0.5]]
    side = lambda id_, x: plate(id_, "frame", [[-z, y] for z, y in frame], 0.045, [x, 0, 0, 90, 0, 0])
    gear = lambda id_, r, y, z, x=W + 0.1, w=0.035: [lathe(id_, "iron", [[r * 0.8, -w / 2], [r, -w / 2], [r, w / 2], [r * 0.8, w / 2], [r * 0.8, -w / 2]], X(x, y, z), sides=max(16, round(r * 180)), faceted=True, caps=False), box(id_ + "Arms", "iron", [0.018, 2 * r * 0.84, 0.035], [[x, y, z, 0, a, 0] for a in (0, 60, 120)]), lathe(id_ + "Hub", "iron", [[0, -0.03], [0.035, -0.03], [0.035, 0.03], [0, 0.03]], X(x, y, z), sides=12)]
    heald = lambda id_, z, y: [box(id_ + "Staves", "wood", [1.3, 0.04, 0.014], [[0, y + d, z] for d in (-0.16, 0.16)]), box(id_, "wire", [1.24, 0.29, 0.003], [0, y, z]), rod(id_ + "Cords", "cord", 0.004, [0, y + 0.17, z], [0, 1.33, z * 0.9], 4, at=[[x, 0, 0] for x in (-0.45, 0.45)]), rod(id_ + "Ties", "cord", 0.004, [0, 0.2, z], [0, y - 0.17, z], 4, at=[[x, 0, 0] for x in (-0.45, 0.45)]), beam(id_ + "Treadle", "iron", [6 * z - 0.4, 0.17, -0.45], [6 * z - 0.4, 0.19, 0.3], 0.03, 0.03)]
    return item("Power loom", "furniture/workshop", "THE POWER LOOM of the cotton mills, the Lancashire pattern of the 1840s that stood by the hundred in one weaving shed: two cast-iron frames, the warp from its beam at the back over the back rest, through the two shafts of healds that part it and the reed in the swinging batten that beats the weft home, the shuttle thrown from box to box by the picking sticks two hundred times a minute, the cloth wound up in front; the belt from the line shaft under the roof comes down on the fast and loose pulleys at its side. Cartwright's patent is of 1785; one weaver minded four",
        {}, {"frame": {"pick": ["#3d4a44", "#3a3f45", "#4b4038"]}, "iron": "iron", "steel": "steel", "wood": {"pick": ["birch", "oak"]}, "warp": "canvas", "cloth": {"pick": ["linen", "canvas", "#9fb0bd"]}, "wire": {"pattern": "materials/paint", "palette": ["#9a9488", "#8b867b"], "opacity": 0.45, "side": "double"}, "cord": "hemp", "belt": "leather", "bobbin": "#d8cfb8"}, [
            side("sideL", -W), side("sideR", W), box("archRail", "frame", [2 * W, 0.09, 0.07], [0, 1.32, 0.055]), box("crossRails", "frame", [2 * W, 0.08, 0.05], [[0, 0.38, -0.3], [0, 0.38, 0.3], [0, 0.94, 0.47]]), lathe("healdRoller", "wood", [[0.03, -0.6], [0.03, 0.6]], X(0, 1.27, 0.055), sides=10),
            # the warp: its flanged beam, the back rest, the sheet of threads to the fell, the cloth over the breast beam to its roller
            lathe("warpBeam", "warp", [[0, -0.62], [0.14, -0.62], [0.14, 0.62], [0, 0.62]], X(0, 0.52, -0.66), sides=20), lathe("beamFlanges", "iron", [[0, -0.012], [0.2, -0.012], [0.2, 0.012], [0, 0.012]], [X(s * 0.63, 0.52, -0.66) for s in (-1, 1)], sides=22), rod("beamAxle", "iron", 0.022, [-W - 0.06, 0.52, -0.66], [W + 0.06, 0.52, -0.66], 10), box("beamBrackets", "frame", [0.045, 0.09, 0.14], [[s * W, 0.52, -0.63] for s in (-1, 1)]), rod("backRest", "steel", 0.03, [-W, 0.98, -0.54], [W, 0.98, -0.54], 10),
            beam("warpUp", "warp", [0, 0.58, -0.79], [0, 0.99, -0.57], 1.22, 0.004), *[beam(f"shed{i}", "warp", [0, 1.008, -0.53], [0, 0.965 + dy, 0.06], 0.003, 1.22) for i, dy in enumerate((0.045, -0.045))], *[beam(f"shedFront{i}", "warp", [0, 0.965 + dy, 0.06], [0, 0.965, 0.3], 0.003, 1.22) for i, dy in enumerate((0.045, -0.045))],
            beam("clothFlat", "cloth", [0, 0.965, 0.3], [0, 0.985, 0.5], 0.004, 1.2), rod("breastBeam", "wood", 0.035, [-W, 0.948, 0.5], [W, 0.948, 0.5], 12), beam("clothDown", "cloth", [0, 0.95, 0.537], [0, 0.56, 0.54], 1.2, 0.004), lathe("clothRoller", "cloth", [[0, -0.6], [0.075, -0.6], [0.075, 0.6], [0, 0.6]], X(0, 0.52, 0.47), sides=18), rod("rollerAxle", "iron", 0.016, [-W - 0.05, 0.52, 0.47], [W + 0.05, 0.52, 0.47], 8),
            *heald("healdA", 0.03, 0.99), *heald("healdB", 0.1, 0.93),
            # the batten on its swords, the reed in it, the race board running out to the shuttle boxes; the shuttle
            *[beam(f"sword{i}", "iron", [s * 0.66, 0.1, 0.27], [s * 0.66, 1.16, 0.21], 0.03, 0.05) for i, s in enumerate((-1, 1))], rod("rockShaft", "iron", 0.02, [-W, 0.1, 0.27], [W, 0.1, 0.27], 8), rod("treadleRail", "iron", 0.018, [-W, 0.17, -0.46], [W, 0.17, -0.46], 8), box("race", "wood", [2.1, 0.06, 0.1], [0, 0.89, 0.18]), box("reed", "wire", [1.26, 0.17, 0.006], [0, 1.0, 0.216]), box("reedCap", "wood", [1.4, 0.05, 0.05], [0, 1.1, 0.214]),
            *[box(f"boxWalls{i}", "wood", [0.36, 0.08, 0.016], [[s * 0.88, 0.96, z] for z in (0.138, 0.222)]) for i, s in enumerate((-1, 1))], box("boxIron", "iron", [0.02, 0.1, 0.1], [[s * 1.06, 0.95, 0.18] for s in (-1, 1)]), loft("shuttle", "wood", [[0.72, 0.003, 0.938, 0.944], [0.77, 0.018, 0.922, 0.955], [0.97, 0.018, 0.922, 0.955], [1.02, 0.003, 0.938, 0.944]], 0.01, seg=2, at=[0, 0, 0.18]), rod("pirn", "bobbin", 0.01, [0.8, 0.955, 0.18], [0.94, 0.955, 0.18], 8),
            *[beam(f"pickStick{i}", "wood", [s * 0.93, 0.12, -0.05], [s * 0.96, 1.12, 0.0], 0.05, 0.022) for i, s in enumerate((-1, 1))], *[rod(f"pickStrap{i}", "belt", 0.007, [s * 0.96, 1.06, 0.0], [s * 1.0, 0.97, 0.165], 5) for i, s in enumerate((-1, 1))], box("pickBracket", "iron", [0.2, 0.05, 0.05], [[s * 0.87, 0.14, -0.05] for s in (-1, 1)]),
            # the crank shaft and the tappet shaft under it, their gears two to one; the fast and loose pulleys, the belt up to the line shaft, the hand-wheel, the starting handle
            rod("crankShaft", "steel", 0.02, [-W - 0.14, 0.66, -0.24], [W + 0.36, 0.66, -0.24], 10), rod("tappetShaft", "steel", 0.02, [-W - 0.05, 0.37, -0.24], [W + 0.14, 0.37, -0.24], 10), *gear("crankGear", 0.1, 0.66, -0.24), *gear("tappetGear", 0.19, 0.37, -0.24), *[rod(f"crankArm{i}", "iron", 0.014, [s * 0.66, 0.66, -0.24], [s * 0.66, 0.84, 0.22], 6) for i, s in enumerate((-1, 1))], lathe("tappets", "iron", [[0, -0.02], [0.1, -0.02], [0.1, 0.02], [0, 0.02]], [[x, 0.33, -0.24, 0, 0, -90] for x in (-0.45, 0.45)], sides=14),
            lathe("pulleys", "iron", [[0.14, -0.045], [0.155, -0.045], [0.16, 0], [0.155, 0.045], [0.14, 0.045], [0.14, -0.045]], [X(W + x, 0.66, -0.24) for x in (0.2, 0.3)], sides=24, caps=False), box("pulleyArms", "iron", [0.03, 0.29, 0.03], [[W + x, 0.66, -0.24, 0, a, 0] for x in (0.2, 0.3) for a in (20, 80, 140)]), sweep("handWheel", "iron", [[-W - 0.13, 0.66 + 0.15 * math.cos(math.radians(a)), -0.24 + 0.15 * math.sin(math.radians(a))] for a in range(0, 360, 30)], r=0.012, closed=True, sides=6, seg=1), box("handWheelArms", "iron", [0.015, 0.3, 0.02], [[-W - 0.13, 0.66, -0.24, 0, a, 0] for a in (0, 90)]),
            beam("beltUp", "belt", [W + 0.2, 0.62, -0.398], [W + 0.2, 2.3, -0.33], 0.07, 0.006), beam("beltDown", "belt", [W + 0.2, 0.7, -0.082], [W + 0.2, 2.3, -0.15], 0.07, 0.006), lathe("beltTop", "belt", [[0.088, -0.035], [0.094, -0.035], [0.094, 0.035], [0.088, 0.035], [0.088, -0.035]], X(W + 0.2, 2.3, -0.24), sides=18, caps=False), lathe("linePulley", "iron", [[0, -0.05], [0.09, -0.05], [0.09, 0.05], [0, 0.05]], X(W + 0.2, 2.3, -0.24), sides=18), rod("lineShaft", "steel", 0.025, [W - 0.1, 2.3, -0.24], [W + 0.5, 2.3, -0.24], 10),
            rod("starter", "iron", 0.012, [W + 0.06, 0.7, 0.5], [W + 0.08, 1.12, 0.52], 6), sphere("starterKnob", "wood", 0.025, [W + 0.08, 1.13, 0.52], sides=8), box("starterPlate", "iron", [0.1, 0.05, 0.1], [W + 0.05, 0.72, 0.5]),
        ], era="1785-1960", region="Britain, Europe and America")


# ---- THE MICROSCOPE (`style`): the brass stand of the nineteenth century or the laboratory's; the eye at +z
def microscope():
    B, M = {"style": "brass"}, {"style": "laboratory"}
    t = 28                                                    # (the brass one leans back to the eye)
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
    on = lambda d, o=0.0, x=0.0: [x, 0.155 + d * c - o * s, d * s + o * c]   # (along the tube from the joint, out toward the eye's side)
    tube = lambda d, o=0.0, x=0.0: toward(on(d, o, x), [0, c, s])
    return item("Microscope", "tools/science", "THE COMPOUND MICROSCOPE: the BRASS stand of the naturalist and the physician of 1850-1910 (style brass) on its horseshoe foot, leaning back on its joint, the draw tube with its eyepiece over the turning nosepiece, rack and fine screw, the square stage with its two clips and the round mirror that throws the daylight up through the slide; and the LABORATORY one of today (style laboratory), two eyepieces, four objectives, a lamp in its foot. Hooke drew his flea with one in 1665, Leeuwenhoek saw the first bacteria in 1676",
        {"style": {"pick": ["brass", "laboratory"]}}, {"brass": "brass", "foot": {"pick": ["lacquer-black", "brass"]}, "black": "plastic-black", "white": "plastic-white", "steel": "steel", "glass": "glass-light", "mirror": "silver", "slide": "glass", "grey": "plastic-grey", "stain": "#a04a7a"}, [
            # THE BRASS ONE: foot, pillar and joint; the limb, the tube
            plate("foot", "foot", [[-0.06, 0.07], [-0.065, -0.02], [-0.045, -0.06], [0, -0.072], [0.045, -0.06], [0.065, -0.02], [0.06, 0.07], [0.034, 0.07], [0.036, -0.005], [0.022, -0.03], [-0.022, -0.03], [-0.036, -0.005], [-0.034, 0.07]], 0.018, [0, 0.009, 0, 0, 90, 0], when=B),
            lathe("pillar", "brass", [[0.016, 0], [0.016, 0.01], [0.009, 0.02], [0.009, 0.1], [0.014, 0.115], [0.014, 0.125]], [0, 0.018, -0.05], sides=14, when=B), box("joint", "brass", [0.034, 0.034, 0.03], [0, 0.155, -0.045], when=B), rod("jointScrew", "brass", 0.009, [-0.03, 0.155, -0.045], [0.03, 0.155, -0.045], 10, when=B),
            beam("limb", "brass", on(-0.075, -0.05), on(0.17, -0.05), 0.02, 0.014, when=B), beam("limbArm", "brass", on(0.15, -0.055), on(0.15, -0.012), 0.026, 0.03, when=B), lathe("tube", "brass", [[0.0095, 0.055], [0.016, 0.06], [0.016, 0.2], [0.0185, 0.2], [0.0185, 0.206], [0.0135, 0.206], [0.0135, 0.245], [0.017, 0.246], [0.017, 0.256], [0.011, 0.26], [0.005, 0.26]], tube(0), sides=18, when=B), sphere("eyeLens", "glass", 0.005, on(0.257), sides=8, when=B),
            lathe("nosepiece", "brass", [[0, 0.047], [0.02, 0.05], [0.02, 0.056], [0, 0.056]], tube(0), sides=14, when=B), lathe("objective", "brass", [[0.003, 0.012], [0.0055, 0.016], [0.0085, 0.022], [0.0085, 0.05], [0, 0.05]], tube(0), sides=12, when=B), lathe("objectiveB", "brass", [[0.004, 0.0], [0.008, 0.006], [0.008, 0.028], [0, 0.028]], toward(on(0.03, 0.033), [0, c + s * 0.9, s - c * 0.9]), sides=12, when=B),
            rod("focusAxle", "brass", 0.004, on(0.125, -0.035, -0.04), on(0.125, -0.035, 0.04), 8, when=B), lathe("focusKnobs", "brass", [[0, -0.005], [0.015, -0.005], [0.015, 0.005], [0, 0.005]], [[*on(0.125, -0.035, x), 0, 0, 90] for x in (-0.038, 0.038)], sides=18, faceted=True, when=B), lathe("fineScrew", "brass", [[0, 0], [0.01, 0], [0.01, 0.014], [0, 0.014]], tube(0.17, -0.05), sides=14, faceted=True, when=B),
            # ...the stage, its clips, the slide; the mirror on its swinging arm
            box("stage", "foot", [0.09, 0.008, 0.085], [*on(-0.0, -0.004), *orient([0, 0, 0], ("x", t))[3:]], when=B), box("slide", "slide", [0.076, 0.0014, 0.025], [*on(0.0048), *orient([0, 0, 0], ("x", t))[3:]], when=B), box("specimen", "stain", [0.008, 0.001, 0.007], [*on(0.0059), *orient([0, 0, 0], ("x", t))[3:]], when=B), beam("clips", "brass", on(0.0075, -0.035, 0.026), on(0.007, 0.012, 0.022), 0.006, 0.0015, mirror="x", when=B),
            lathe("mirrorRim", "brass", [[0.019, -0.003], [0.024, -0.003], [0.024, 0.003], [0.019, 0.003], [0.019, -0.003]], [*on(-0.085, 0.0), *orient([0, 0, 0], ("x", 52))[3:]], sides=18, caps=False, when=B), lathe("mirror", "mirror", [[0, -0.001], [0.02, -0.001], [0.02, 0.001], [0, 0.001]], [*on(-0.085, 0.0), *orient([0, 0, 0], ("x", 52))[3:]], sides=18, when=B), beam("mirrorArm", "brass", on(-0.07, -0.05), on(-0.088, -0.018), 0.008, 0.005, when=B),
            # THE LABORATORY'S: the foot with its lamp, the curved arm, the stage and its condenser, the turret, the inclined head
            loft("base", "white", [[-0.13, 0.07, 0.0, 0.035], [-0.1, 0.09, 0, 0.05], [0.05, 0.085, 0, 0.045], [0.1, 0.07, 0, 0.035]], 0.014, seg=2, at=[0, 0, 0, -90, 0, 0], when=M), lathe("lamp", "black", [[0, 0], [0.03, 0], [0.027, 0.025], [0.022, 0.028], [0, 0.026]], [0, 0.04, 0.03], sides=18, when=M), sphere("lampGlass", "glass", 0.018, [0, 0.055, 0.03], sides=12, stretch=[1, 0.7, 1], when=M),
            sweep("arm", "white", [[0, 0.03, -0.095], [0, 0.13, -0.105], [0, 0.23, -0.09], [0, 0.29, -0.04], [0, 0.305, 0.02]], section=[0.05, 0.05], up=[1, 0, 0], seg=3, when=M), lathe("focusM", "black", [[0, -0.1], [0.012, -0.1], [0.013, -0.082], [0.025, -0.08], [0.025, -0.055], [0.015, -0.05], [0.015, 0.05], [0.025, 0.055], [0.025, 0.08], [0.013, 0.082], [0.012, 0.1], [0, 0.1]], X(0, 0.085, -0.095), sides=18, when=M),
            box("stageM", "black", [0.16, 0.012, 0.13], [0, 0.165, 0.03], when=M), box("stageBracket", "black", [0.05, 0.05, 0.06], [0, 0.145, -0.055], when=M), box("slideM", "slide", [0.076, 0.0014, 0.025], [0, 0.1716, 0.03], when=M), box("specimenM", "stain", [0.01, 0.001, 0.008], [0, 0.1726, 0.03], when=M), box("holder", "steel", [0.1, 0.004, 0.012], [0, 0.173, 0.0], when=M), rod("stageKnob", "black", 0.009, [0.065, 0.1, 0.01], [0.065, 0.16, 0.01], 10, when=M), lathe("condenser", "black", [[0, 0], [0.02, 0], [0.024, 0.01], [0.024, 0.035], [0.012, 0.045], [0, 0.045]], [0, 0.115, 0.03], sides=16, when=M), box("condenserArm", "black", [0.03, 0.014, 0.1], [0, 0.125, -0.03], when=M),
            lathe("turret", "steel", [[0, 0], [0.034, 0.008], [0.036, 0.016], [0.03, 0.03], [0, 0.03]], [0, 0.25, 0.02, 0, 12, 0], sides=18, when=M), lathe("objectives", "steel", [[0.003, 0], [0.006, 0.006], [0.0095, 0.012], [0.0095, 0.05], [0, 0.05]], [toward([0, 0.2, 0.03], [0, 1, 0.0]), *[toward([0.055 * math.sin(a), 0.222, -0.005 - 0.045 * math.cos(a)], [-0.8 * math.sin(a), 1.0, 0.5 * math.cos(a)]) for a in (math.pi / 2, 0.15, -math.pi / 2)]], sides=12, when=M), box("headBlock", "white", [0.055, 0.05, 0.07], [0, 0.325, 0.02], when=M), lathe("headRing", "black", [[0, 0], [0.032, 0], [0.032, 0.012], [0, 0.012]], [0, 0.348, 0.02], sides=18, when=M),
            box("headM", "white", [0.095, 0.045, 0.07], [0, 0.385, 0.025, 0, -28, 0], when=M), *[q for i, x in enumerate((-0.031, 0.031)) for q in (lathe(f"ocular{i}", "black", [[0, 0], [0.0155, 0], [0.0155, 0.05], [0.0125, 0.052], [0.0125, 0.07], [0.018, 0.074], [0.018, 0.088], [0.008, 0.088], [0, 0.084]], toward([x, 0.392, 0.045], [0, 0.55, 1]), sides=16, when=M),)],
        ], hold={"grip": [0, 0.17, -0.06], "axis": [0, 1, 0], "face": [0, 0, 1]}, era="1660-2030", region="everywhere")


# ---- THE BAROMETER for the wall (`style`): the mercury stick or the banjo wheel; its back at z 0
def barometer():
    S, W = {"style": "stick"}, {"style": "wheel"}
    y0 = 1.05
    ticks = lambda r0, r1, n, y, **k: box("ticks", "ink", [0.0012, r1 - r0, 0.0006], [[(r0 + r1) / 2 * math.sin(math.radians(a)), y + (r0 + r1) / 2 * math.cos(math.radians(a)), 0.0375, 0, 0, -a] for a in [-150 + 300 * i / (n - 1) for i in range(n)]], **k)
    return item("Barometer", "furniture/other", "THE BAROMETER on the parlour wall, which tells by the weight of the air what weather is coming: the STICK (style stick), Torricelli's tube of 1643 in a walnut case, 76 cm of quicksilver standing in it over the boxwood cistern, read at the silvered plate at its head; and the WHEEL or banjo barometer (style wheel) of 1800-1880, whose float turns a hand on a dial from Stormy to Very dry, a thermometer above it. Hung on the wall at z 0, the face +z, its foot at 1.05 m",
        {"style": {"pick": ["stick", "wheel"]}}, {"wood": {"pick": ["walnut", "mahogany"]}, "ebony": "ebony", "brass": "brass", "dial": "silver", "ink": "#23201c", "mercury": "chrome", "glass": {"pattern": "materials/paint", "palette": ["#dfe8ea", "#d2dde0"], "opacity": 0.18}, "ivory": "ivory", "hand": "steel-blue"}, [
            # THE STICK: a long narrow board, moulded edges, the pediment; the tube, the cistern's turned cover, the plate
            box("board", "wood", [0.06, 0.86, 0.018], [0, y0 + 0.5, 0.009], when=S), box("beads", "ebony", [0.005, 0.8, 0.006], [0.0235, y0 + 0.5, 0.02], mirror="x", when=S), plate("pediment", "wood", [[-0.045, 0], [0.045, 0], [0.045, 0.014], [0.028, 0.026], [0.012, 0.05], [0, 0.06], [-0.012, 0.05], [-0.028, 0.026], [-0.045, 0.014]], 0.03, [0, y0 + 0.925, 0.015], when=S), box("cornice", "ebony", [0.1, 0.008, 0.04], [0, y0 + 0.924, 0.02], when=S),
            box("plate", "dial", [0.05, 0.13, 0.002], [0, y0 + 0.84, 0.019], when=S), box("plateLines", "ink", [0.014, 0.0009, 0.0006], [0.015, 0, 0.0204], along={"n": 13, "from": [0, y0 + 0.79, 0], "to": [0, y0 + 0.89, 0]}, when=S), box("plateWords", "ink", [0.012, 0.0022, 0.0006], [-0.0155, 0, 0.0204], along={"n": 5, "from": [0, y0 + 0.8, 0], "to": [0, y0 + 0.885, 0]}, when=S), rod("mercury", "mercury", 0.0034, [0, y0 + 0.09, 0.0255], [0, y0 + 0.845, 0.0255], 8, when=S), rod("tubeTop", "glass", 0.0046, [0, y0 + 0.845, 0.0255], [0, y0 + 0.905, 0.0255], 8, when=S), box("pointer", "hand", [0.02, 0.0016, 0.001], [0.012, y0 + 0.85, 0.031], when=S), box("pointerSlide", "brass", [0.005, 0.012, 0.012], [0.022, y0 + 0.85, 0.025], when=S),
            box("tubeClips", "brass", [0.016, 0.01, 0.0135], [[0, y0 + y, 0.0245] for y in (0.3, 0.6)], when=S), lathe("cistern", "wood", [[0, -0.022], [0.006, -0.014], [0.012, 0], [0.032, 0.012], [0.038, 0.034], [0.032, 0.056], [0.03, 0.062], [0.018, 0.07], [0.012, 0.1], [0, 0.1]], [0, y0 + 0.024, 0.034], sides=18, when=S), sphere("key", "brass", 0.006, [0, y0 + 0.0, 0.034], sides=8, when=S), lathe("roseRing", "ebony", [[0.03, 0.056], [0.036, 0.058], [0.03, 0.064]], [0, y0 + 0.024, 0.034], sides=18, caps=False, when=S),
            # THE WHEEL: the banjo of its case, the dial under its convex glass, the thermometer, the level at the foot
            plate("banjo", "wood", body_outline([(0, 0.012), (0.03, 0.035), (0.06, 0.03), (0.09, 0.05), (0.16, 0.115), (0.25, 0.142), (0.34, 0.115), (0.42, 0.055), (0.5, 0.042), (0.62, 0.046), (0.78, 0.06), (0.84, 0.07), (0.87, 0.045)]), 0.024, [0, y0, 0.012], when=W),
            plate("scroll", "wood", [[-0.075, 0], [0.075, 0], [0.072, 0.03], [0.045, 0.05], [0.022, 0.036], [0.01, 0.02], [0, 0.018], [-0.01, 0.02], [-0.022, 0.036], [-0.045, 0.05], [-0.072, 0.03]], 0.026, [0, y0 + 0.86, 0.013], when=W), lathe("finialW", "brass", [[0.006, 0], [0.01, 0.01], [0.004, 0.02], [0.008, 0.03], [0, 0.045]], [0, y0 + 0.876, 0.013], sides=10, when=W),
            lathe("dial", "dial", [[0, 0], [0.11, 0], [0.11, 0.013], [0, 0.013]], [0, y0 + 0.25, 0.024, 0, 90, 0], sides=32, when=W), lathe("bezel", "brass", [[0.106, 0.0], [0.126, 0.0], [0.124, 0.012], [0.114, 0.02], [0.106, 0.018], [0.106, 0.0]], [0, y0 + 0.25, 0.024, 0, 90, 0], sides=32, caps=False, when=W), ticks(0.082, 0.1, 31, y0 + 0.25, when=W), box("words", "ink", [0.03, 0.004, 0.0006], [[0.062 * math.sin(math.radians(a)), y0 + 0.25 + 0.062 * math.cos(math.radians(a)), 0.0375, 0, 0, -a] for a in (-120, -70, -25, 25, 70, 120)], when=W),
            plate("handW", "hand", [[-0.003, -0.03], [0.003, -0.03], [0.0022, 0.06], [0.006, 0.066], [0, 0.088], [-0.006, 0.066], [-0.0022, 0.06]], 0.0012, [0, y0 + 0.25, 0.0395, 0, 0, -38], when=W), plate("handSet", "brass", [[-0.002, -0.025], [0.002, -0.025], [0.0012, 0.085], [-0.0012, 0.085]], 0.001, [0, y0 + 0.25, 0.0415, 0, 0, 12], when=W), lathe("boss", "brass", [[0, 0], [0.006, 0], [0.004, 0.007], [0, 0.008]], [0, y0 + 0.25, 0.037, 0, 90, 0], sides=12, when=W),
            box("thermoBoard", "dial", [0.034, 0.2, 0.004], [0, y0 + 0.62, 0.0255], when=W), box("thermoFrame", "brass", [0.003, 0.206, 0.01], [0.018, y0 + 0.62, 0.0275], mirror="x", when=W), rod("thermoTube", "mercury", 0.0017, [0, y0 + 0.535, 0.029], [0, y0 + 0.65, 0.029], 6, when=W), sphere("thermoBulb", "mercury", 0.0045, [0, y0 + 0.532, 0.03], sides=8, when=W), box("thermoLines", "ink", [0.009, 0.0009, 0.0006], [0.009, 0, 0.0278], along={"n": 15, "from": [0, y0 + 0.545, 0], "to": [0, y0 + 0.705, 0]}, when=W),
            lathe("hygro", "dial", [[0, 0], [0.026, 0], [0.026, 0.005], [0, 0.005]], [0, y0 + 0.79, 0.024, 0, 90, 0], sides=18, when=W), lathe("hygroRim", "brass", [[0.024, 0], [0.032, 0], [0.028, 0.009], [0.024, 0.008]], [0, y0 + 0.79, 0.024, 0, 90, 0], sides=18, caps=False, when=W), box("hygroHand", "hand", [0.002, 0.034, 0.001], [0, y0 + 0.79, 0.0298, 0, 0, 30], when=W), box("level", "dial", [0.04, 0.012, 0.004], [0, y0 + 0.1, 0.0255], when=W),
        ], era="1643-1950", region="Europe and America")


# ---- THE TELEGRAPH of the railway office: the key before the clerk's hand (right), the sounder (left), the cells
def telegraph():
    key = [0.1, 0.0, 0.06]
    wire = lambda id_, pts, mat="wire": sweep(id_, mat, pts, r=0.0016, sides=5)
    coil = lambda x: [lathe("coils", "coil", [[0.006, 0], [0.017, 0], [0.017, 0.045], [0.006, 0.045]], [[x + d, 0.033, -0.03] for d in (-0.021, 0.021)], sides=16), lathe("coilEnds", "ebonite", [[0, 0], [0.02, 0], [0.02, 0.004], [0, 0.004]], [[x + d, y, -0.03] for d in (-0.021, 0.021) for y in (0.029, 0.078)], sides=16), lathe("cores", "iron", [[0, 0], [0.006, 0], [0.006, 0.005], [0, 0.005]], [[x + d, 0.082, -0.03] for d in (-0.021, 0.021)], sides=10)]
    return item("Telegraph key and sounder", "tools/science", "THE ELECTRIC TELEGRAPH as it stood on the table of a railway station from 1850 to 1950: the brass key that closes the circuit under the clerk's fingers, the sounder whose lever clacks down and up so that the dots and dashes are read by ear, two glass cells of the battery, the line's wires, and the form with a message half written. Morse's first line, Washington to Baltimore, opened in May 1844; twenty years later a cable lay across the Atlantic. `open` presses the key",
        {"open": 0}, {"board": {"pick": ["mahogany", "walnut"]}, "brass": "brass", "iron": "iron", "coil": {"pick": ["#5a2f1c", "#2f4a33"]}, "ebonite": "plastic-black", "wire": {"pick": ["copper", "cord-green"]}, "glass": {"pattern": "materials/paint", "palette": ["#bcd3cf", "#aac5c1"], "opacity": 0.4}, "acid": {"pattern": "materials/paint", "palette": ["#5f8fb0", "#4f82a5"], "opacity": 0.7}, "zinc": "#9ba0a2", "copper": "copper-bright", "paper": "ivory", "ink": "#2a2a34", "felt": "#3d5240"}, [
            box("board", "board", [0.44, 0.022, 0.24], [0, 0.011, 0]), box("boardEdge", "board", [0.46, 0.008, 0.26], [0, 0.004, 0]),
            # the key: its base, the lever on its trunnions, knob, the gap's screws, the spring; the circuit closer
            plate("keyBase", "brass", body_outline([(-0.055, 0.012), (-0.05, 0.022), (-0.02, 0.028), (0.03, 0.022), (0.05, 0.014)]), 0.006, [key[0], 0.025, key[2], 0, 90, 0]), box("trunnions", "brass", [0.006, 0.024, 0.012], [[key[0] + x, 0.039, key[2] - 0.012] for x in (-0.016, 0.016)]), rod("trunnionScrews", "brass", 0.003, [key[0] - 0.024, 0.045, key[2] - 0.012], [key[0] + 0.024, 0.045, key[2] - 0.012], 8),
            lathe("anvil", "brass", [[0, 0], [0.006, 0], [0.005, 0.01], [0, 0.011]], [key[0], 0.028, key[2] + 0.02], sides=10), lathe("spring", "iron", [[0.004, 0], [0.005, 0.003], [0.004, 0.006], [0.005, 0.009], [0.004, 0.012]], [key[0], 0.029, key[2] + 0.005], sides=8, caps=False),
            hinge("lever", [key[0], 0.045, key[2] - 0.012], [sweep("keyLever", "brass", [[key[0], 0.049, key[2] - 0.055], [key[0], 0.047, key[2] - 0.02], [key[0], 0.046, key[2] + 0.02], [key[0], 0.053, key[2] + 0.045], [key[0], 0.052, key[2] + 0.064]], section=[0.008, 0.005], up=[0, 1, 0]), lathe("knob", "ebonite", [[0, 0], [0.006, 0], [0.006, 0.004], [0.016, 0.007], [0.017, 0.011], [0.012, 0.014], [0, 0.015]], [key[0], 0.053, key[2] + 0.06], sides=16), rod("gapScrew", "brass", 0.003, [key[0], 0.033, key[2] - 0.048], [key[0], 0.062, key[2] - 0.048], 8), lathe("gapNut", "brass", [[0, 0], [0.007, 0], [0.007, 0.004], [0, 0.004]], [key[0], 0.054, key[2] - 0.048], sides=12, faceted=True), rod("contact", "brass", 0.003, [key[0], 0.041, key[2] + 0.02], [key[0], 0.046, key[2] + 0.02], 8)], axis=(1, 0, 0), max_=2.5),
            # the sounder: the two coils on their yoke, the armature on the lever, the frame it strikes, its screws
            box("sounderBase", "brass", [0.13, 0.006, 0.075], [-0.1, 0.025, -0.02]), *coil(-0.1), box("armature", "iron", [0.062, 0.005, 0.014], [-0.1, 0.092, -0.03]), beam("sounderLever", "brass", [-0.1, 0.097, -0.055], [-0.1, 0.095, 0.03], 0.01, 0.007), box("pivotPosts", "brass", [0.007, 0.07, 0.01], [[-0.1 + d, 0.063, -0.052] for d in (-0.014, 0.014)]), rod("pivot", "brass", 0.003, [-0.122, 0.096, -0.052], [-0.078, 0.096, -0.052], 8),
            box("arch", "brass", [0.01, 0.1, 0.006], [[-0.1 + d, 0.077, 0.022] for d in (-0.011, 0.011)]), box("archTop", "brass", [0.032, 0.007, 0.01], [[-0.1, 0.125, 0.022], [-0.1, 0.082, 0.022]]), rod("strikeScrews", "brass", 0.0035, [-0.1, 0.101, 0.022], [-0.1, 0.135, 0.022], 8), lathe("strikeNut", "brass", [[0, 0], [0.008, 0], [0.008, 0.005], [0, 0.005]], [-0.1, 0.13, 0.022], sides=12, faceted=True), rod("strikeLow", "brass", 0.0035, [-0.1, 0.083, 0.022], [-0.1, 0.092, 0.022], 8),
            # terminals, wires, the two cells behind, the form and the pencil
            lathe("terminals", "brass", [[0, 0], [0.007, 0], [0.007, 0.008], [0.004, 0.01], [0.008, 0.014], [0.008, 0.02], [0, 0.022]], [[x, 0.022, -0.1] for x in (-0.15, -0.05, 0.05, 0.15)], sides=12), wire("wireA", [[-0.15, 0.033, -0.1], [-0.17, 0.027, -0.06], [-0.145, 0.0295, -0.03], [-0.121, 0.036, -0.03]]), wire("wireB", [[-0.05, 0.033, -0.1], [-0.045, 0.026, -0.06], [-0.055, 0.0295, -0.035], [-0.079, 0.036, -0.03]]), wire("wireC", [[0.05, 0.033, -0.1], [0.06, 0.025, -0.04], [0.085, 0.027, 0.01]]), wire("wireD", [[0.15, 0.033, -0.1], [0.145, 0.025, -0.03], [0.12, 0.027, 0.03]]),
            *[q for i, x in enumerate((-0.07, 0.07)) for q in (lathe(f"jar{i}", "glass", shell([[0.046, 0], [0.05, 0.004], [0.05, 0.13], [0.053, 0.134]], 0.004), [x, 0, -0.2], sides=18), lathe(f"acid{i}", "acid", [[0, 0.005], [0.045, 0.005], [0.045, 0.1], [0, 0.1]], [x, 0, -0.2], sides=18), box(f"zinc{i}", "zinc", [0.03, 0.02, 0.03], [x + 0.014, 0.12, -0.2]), rod(f"zincRod{i}", "zinc", 0.004, [x + 0.014, 0.09, -0.2], [x + 0.014, 0.13, -0.2], 6), box(f"copper{i}", "copper", [0.004, 0.12, 0.03], [x - 0.02, 0.085, -0.2]), box(f"bar{i}", "board", [0.11, 0.008, 0.014], [x, 0.138, -0.2]))],
            wire("cellLink", [[-0.056, 0.14, -0.2], [-0.02, 0.17, -0.2], [0.03, 0.165, -0.2], [0.05, 0.142, -0.2]]), wire("cellA", [[-0.09, 0.142, -0.2], [-0.15, 0.13, -0.19], [-0.17, 0.05, -0.14], [-0.15, 0.036, -0.1]]), wire("cellB", [[0.084, 0.14, -0.2], [0.14, 0.13, -0.19], [0.17, 0.05, -0.14], [0.15, 0.036, -0.1]]),
            box("form", "paper", [0.15, 0.003, 0.11], [0.32, 0.0015, 0.05, -8, 0, 0]), box("formLines", "ink", [0.12, 0.0006, 0.0016], [[0.32, 0.0033, 0.05 + d, -8, 0, 0] for d in (-0.04, -0.022, -0.004, 0.014)]), rod("pencil", "board", 0.0035, [0.28, 0.0065, 0.085], [0.38, 0.0065, 0.098], 6),
        ], era="1844-1960", region="everywhere")


# ---- THE PNEUMATIC BREAKER, standing on its point as it is set to the road; its hose away over the ground
def jackhammer():
    return item("Jackhammer", "tools/trade", "THE JACKHAMMER, the road-mender's and the quarryman's pneumatic breaker: compressed air throws a piston up and down in the cylinder twenty times a second against the head of the steel below; the T handle with its throttle lever, the inlet and the hose to the compressor, the spring latch that keeps the steel in. 25 kg of iron that does its own falling. First made for the mines and tunnels of the 1870s, on every street from 1900 on. It stands on its chisel, the hose running off behind",
        {"steel": {"pick": ["point", "chisel"]}}, {"body": {"pick": ["paint-yellow", "paint-orange", "gunmetal", "#5b6a72"]}, "metal": "steel", "dark": "gunmetal", "rubber": "rubber", "hose": {"pick": ["#b5502c", "plastic-black", "#a88b2f"]}, "brass": "brass"}, [
            rod("shank", "metal", 0.014, [0, 0.1, 0], [0, 0.42, 0], 6), lathe("collar", "metal", [[0.014, -0.012], [0.024, -0.012], [0.024, 0.012], [0.014, 0.012]], [0, 0.33, 0], sides=12), lathe("point", "metal", [[0, 0], [0.004, 0.008], [0.014, 0.12]], [0, 0, 0], sides=6, when={"steel": "point"}), plate("chisel", "metal", [[-0.025, 0], [0.025, 0], [0.025, 0.03], [0.013, 0.12], [-0.013, 0.12], [-0.025, 0.03]], 0.014, [0, 0, 0], when={"steel": "chisel"}),
            lathe("front", "dark", [[0.02, 0.36], [0.034, 0.37], [0.036, 0.46], [0.045, 0.48], [0.045, 0.5], [0, 0.5]], [0, 0, 0], sides=18), sweep("latch", "metal", [[0.04, 0.47, 0.03], [0.055, 0.4, 0.026], [0.05, 0.35, 0.0], [0.055, 0.4, -0.026], [0.04, 0.47, -0.03]], r=0.005, sides=6),
            lathe("cylinder", "body", [[0.045, 0.5], [0.056, 0.505], [0.056, 0.54], [0.048, 0.55], [0.048, 0.8], [0.056, 0.815], [0.056, 0.85], [0.05, 0.9], [0, 0.9]], [0, 0, 0], sides=20), lathe("muffler", "rubber", [[0.048, 0.57], [0.068, 0.58], [0.07, 0.67], [0.066, 0.76], [0.048, 0.77]], [0, 0, 0], sides=18, caps=False), box("ports", "dark", [0.03, 0.03, 0.006], [[0.0, y, 0.07] for y in (0.63, 0.7)]), rod("sideRods", "metal", 0.008, [0.062, 0.49, 0], [0.062, 0.87, 0], 8, mirror="x"), lathe("rodNuts", "metal", [[0, -0.01], [0.014, -0.01], [0.014, 0.01], [0, 0.01]], [[s * 0.062, y, 0] for s in (-1, 1) for y in (0.5, 0.84)], sides=6, faceted=True),
            loft("backhead", "body", [[-0.07, 0.03, 0.885, 0.96], [0, 0.045, 0.875, 0.98], [0.07, 0.03, 0.885, 0.96]], 0.02, seg=2), rod("handles", "body", 0.014, [0.05, 0.93, 0], [0.14, 0.945, 0], 10, mirror="x"), rod("grips", "rubber", 0.019, [0.115, 0.942, 0], [0.245, 0.958, 0], 12, mirror="x"), beam("throttle", "metal", [0.03, 0.985, 0.0], [0.19, 0.988, 0.0], 0.006, 0.022),
            rod("inlet", "brass", 0.014, [0, 0.92, -0.035], [0, 0.915, -0.09], 10), lathe("inletNut", "brass", [[0, 0], [0.02, 0], [0.02, 0.02], [0, 0.02]], toward([0, 0.917, -0.075], [0, 0, -1]), sides=6, faceted=True), sweep("hose", "hose", [[0, 0.915, -0.09], [0.0, 0.88, -0.2], [0.02, 0.6, -0.3], [0.03, 0.2, -0.33], [0.06, 0.03, -0.45], [0.2, 0.017, -0.75], [0.5, 0.017, -0.8], [0.62, 0.017, -0.55], [0.45, 0.02, -0.4], [0.2, 0.045, -0.5], [0.05, 0.02, -0.85], [-0.3, 0.017, -1.2]], r=0.016, sides=8), lathe("coupling", "brass", [[0, 0], [0.018, 0], [0.02, 0.02], [0.016, 0.05], [0.02, 0.06], [0, 0.06]], toward([-0.3, 0.02, -1.2], [-0.35, 0, -0.35]), sides=10),
        ], hold={"grip": [0.18, 0.95, 0], "axis": [1, 0, 0], "face": [0, 1, 0], "grip2": [-0.18, 0.95, 0], "carry": {"axis": [0, 0, 1], "face": [0, 1, 0]}}, era="1890-2030", region="everywhere")


# ==== OF LEGEND, LAW AND WAR (2027-01-01) ===========================================================================
# ---- THE WOODEN HORSE, its head toward +x; `open` lets the hatch in its right flank (+z) down on its ropes, the rope
# ladder unrolled from it
def trojan_horse():
    body = [[-2.75, 0.35, 4.75, 5.95], [-2.35, 0.95, 4.1, 6.45], [-1.3, 1.25, 3.85, 6.6], [0, 1.18, 3.85, 6.35], [1.3, 1.25, 3.8, 6.5], [2.1, 0.95, 4.15, 6.5], [2.55, 0.4, 4.7, 6.2]]
    hatch = region(-0.6, 0.6, 4.55, 5.6)
    trunk = loft("body", "wood", body, 0.9, seg=3, double=True)
    def on(x, y, a, lx, ly): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [x + lx * c - ly * s, y + lx * s + ly * c]
    N = lambda lx, ly: on(1.75, 5.5, 58, lx, ly)
    Hd = lambda lx, ly: on(2.95, 8.1, -38, lx, ly)
    wheel_at = [(x, z) for x in (2.6, -2.6) for z in (1.72, -1.72)]
    sill = loft_z(body, 0.9, 0, 4.55)
    leg = lambda id_, pts, rs: sweep(id_, "wood", pts, radii=rs, sides=9, seg=3, mirror="z")
    return item("Trojan horse", "weapon/siege", "THE WOODEN HORSE of Troy, as the poems tell it: after ten years of siege the Greeks built a hollow horse of fir planks as high as the gate, hid their best men in its belly, left it on the shore as a gift to Athena and sailed out of sight; the Trojans drew it in through their own wall. 9 m to the ears, planked over ribs and bound with bronze, on a wheeled platform with the hauling ropes before it; `open` lets down the hatch in its right flank, where the rope ladder hangs by night. It faces +x",
        {"open": 0}, {"wood": {"pick": ["planks", "planks-pine"]}, "beam": {"pick": ["oak", "oak-grey"]}, "dark": "#1c1610", "bronze": "bronze", "mane": {"pick": ["#4a3524", "#5b3a22"]}, "rope": "hemp", "eye": "ivory"}, [
            # the platform on its four solid wheels
            box("soles", "beam", [7.0, 0.36, 0.34], [0, 0.94, 1.3], mirror="z"), box("crossBeams", "beam", [0.34, 0.3, 2.9], [[x, 0.93, 0] for x in (-3.1, -1.2, 1.2, 3.1)]), box("deck", "wood", [7.2, 0.1, 3.1], [0, 1.17, 0]),
            rod("axles", "beam", 0.11, [0, 0, -1.98], [0, 0, 1.98], 10, at=[[x, 0.62, 0] for x in (2.6, -2.6)]), box("axleBlocks", "beam", [0.5, 0.3, 0.3], [[x, 0.66, z] for x in (2.6, -2.6) for z in (1.3, -1.3)]),
            lathe("wheels", "wood", [[0, -0.12], [0.6, -0.12], [0.6, 0.12], [0, 0.12]], [Z(x, 0.62, z) for x, z in wheel_at], sides=24), lathe("tyres", "bronze", [[0.595, -0.125], [0.62, -0.125], [0.62, 0.125], [0.595, 0.125]], [Z(x, 0.62, z) for x, z in wheel_at], sides=24, caps=False),
            lathe("hubs", "beam", [[0, -0.2], [0.17, -0.18], [0.17, 0.18], [0, 0.2]], [Z(x, 0.62, z) for x, z in wheel_at], sides=12), box("wheelBattens", "beam", [0.95, 0.12, 0.3], [[x, 0.62 + dy, z] for x, z in wheel_at for dy in (-0.3, 0.3)]),
            # the legs: hooves, pasterns, the knee before, the hock behind
            leg("foreleg", [[1.35, 1.5, 0.78], [1.42, 2.1, 0.78], [1.5, 2.75, 0.78], [1.45, 3.6, 0.78], [1.25, 4.7, 0.7]], [0.27, 0.22, 0.3, 0.34, 0.55]),
            leg("hindleg", [[-1.75, 1.5, 0.78], [-1.85, 2.1, 0.78], [-2.05, 2.85, 0.78], [-1.7, 3.7, 0.78], [-1.45, 4.8, 0.7]], [0.27, 0.22, 0.3, 0.42, 0.66]),
            lathe("hooves", "bronze", [[0, 0], [0.42, 0], [0.34, 0.34], [0.26, 0.4], [0, 0.4]], [[x + 0.05, 1.22, z] for x in (1.3, -1.8) for z in (0.78, -0.78)], sides=12),
            # the hull of its body, planked, its hoops of bronze; the hatch and the dark inside
            cut(trunk, [hatch]), *[loft(f"hoop{i}", "bronze", shell_over(body, [x, x + 0.14], 0.02), 0.91, seg=1) for i, x in enumerate((-1.95, -0.85, 0.72, 1.75))],
            box("hold", "beam", [3.0, 0.08, 1.9], [0, 4.5, 0]), box("holdBenches", "beam", [2.6, 0.3, 0.3], [0, 4.69, -0.75]),
            hinge("hatch", [0, 4.55, sill], [piece(trunk, [hatch], "hatchLeaf"), box("hatchBattens", "beam", [0.1, 0.85, 0.06], [[x, 5.07, sill + 0.02] for x in (-0.4, 0.4)], inside=True)], axis=(1, 0, 0), max_=95),
            *[rod(f"hatchRope{i}", "rope", 0.018, [x, 5.55, sill - 0.05], [x * 0.95, 4.5, sill + 1.0], 5, inside=True) for i, x in enumerate((-0.55, 0.55))],
            rod("ladderRopes", "rope", 0.022, [0, 0.02, sill + 0.98], [0, 4.5, sill + 0.98], 5, at=[[x, 0, 0] for x in (-0.24, 0.24)], inside=True), rod("ladderRungs", "beam", 0.024, [-0.28, 0, sill + 0.98], [0.28, 0, sill + 0.98], 6, along={"n": 13, "from": [0, 0.35, 0], "to": [0, 4.3, 0]}, inside=True),
            # the neck, its mane of boards, the head
            loft("neck", "wood", [[0, 0.72, -1.0, 0.95], [1.2, 0.6, -0.78, 0.75], [2.4, 0.46, -0.58, 0.6], [3.1, 0.36, -0.45, 0.45]], 0.4, at=[1.75, 5.5, 0, 0, 0, 58], seg=3),
            *[box(f"mane{i}", "mane", [0.3, 0.55, 0.16], [*N(0.35 + i * 0.33, 0.98 - i * 0.05), 0, 0, 0, 62]) for i in range(9)], box("forelock", "mane", [0.5, 0.34, 0.16], [*Hd(0.05, 0.56), 0, 0, 0, -38]),
            loft("head", "wood", [[-0.45, 0.34, -0.4, 0.42], [0.3, 0.42, -0.52, 0.44], [1.1, 0.32, -0.36, 0.32], [1.75, 0.27, -0.27, 0.22], [2.1, 0.22, -0.2, 0.15]], 0.18, at=[2.95, 8.1, 0, 0, 0, -38], seg=3),
            lathe("ears", "wood", [[0, 0], [0.17, 0], [0.13, 0.32], [0, 0.66]], orient([*Hd(-0.12, 0.34), 0.22], ("x", 8), ("z", -8)), sides=6, mirror="z"),
            lathe("eyeRims", "bronze", [[0, 0], [0.17, 0], [0.17, 0.05], [0, 0.06]], Z(*Hd(0.42, 0.14), 0.4), sides=14, mirror="z"), lathe("eyes", "eye", [[0, 0], [0.11, 0], [0.07, 0.05], [0, 0.06]], Z(*Hd(0.42, 0.14), 0.45), sides=12, mirror="z"), lathe("pupils", "dark", [[0, 0], [0.05, 0], [0, 0.03]], Z(*Hd(0.42, 0.14), 0.5), sides=10, mirror="z"),
            sphere("nostrils", "dark", 0.06, [*Hd(1.95, 0.0), 0.23], sides=8, mirror="z"), box("mouth", "dark", [0.55, 0.035, 0.52], [*Hd(1.72, -0.16), 0, 0, 0, -41]),
            # bridle and breast collar, the tail of ropes
            *[loft(f"bridle{i}", "bronze", shell_over([[-0.45, 0.34, -0.4, 0.42], [0.3, 0.42, -0.52, 0.44], [1.1, 0.32, -0.36, 0.32], [1.75, 0.27, -0.27, 0.22], [2.1, 0.22, -0.2, 0.15]], [x, x + 0.1], 0.015), 0.19, at=[2.95, 8.1, 0, 0, 0, -38], seg=1) for i, x in enumerate((-0.1, 1.2))],
            *[sweep(f"tail{i}", "mane", [[-2.55, 5.9, z * 0.3], [-3.05, 5.75, z * 0.7], [-3.35, 4.6, z], [-3.3, 3.2, z * 0.8], [-3.45, 2.5, z * 0.5]], radii=[0.12, 0.14, 0.15, 0.12, 0.04], sides=7) for i, z in enumerate((-0.14, 0, 0.14))],
            # the hauling ropes thrown down before it
            *[sweep(f"haul{i}", "rope", [[3.45, 0.95, s * 1.3], [4.1, 0.2, s * 1.35], [4.8, 0.035, s * 1.5], [5.8, 0.035, s * 1.2], [6.9, 0.035, s * 1.6]], r=0.035, sides=6) for i, s in enumerate((-1, 1))], lathe("haulRings", "bronze", [[0.06, -0.02], [0.1, -0.02], [0.1, 0.02], [0.06, 0.02], [0.06, -0.02]], [Z(3.52, 0.95, z) for z in (1.3, -1.3)], sides=12, caps=False),
        ], era="-1300--100", region="the Aegean")


# ---- THE GUILLOTINE on its scaffold, the plank and the basket along x (the basket at +x); `open` lets the blade down
def guillotine():
    Y = 2.0                                                  # (the scaffold's deck)
    half = lambda s: [[-0.3, s * 0.0], [-0.075, 0.0], *[[0.075 * math.cos(math.radians(a)), s * 0.075 * math.sin(math.radians(a))] for a in range(165, 0, -30)], [0.075, 0.0], [0.3, 0.0], [0.3, s * 0.26], [-0.3, s * 0.26]]
    return item("Guillotine", "furniture/street", "THE GUILLOTINE, first used in Paris in April 1792 and in France until 1977, here on its scaffold as it stood in the squares in 1793: two grooved uprights 4 m high joined by the crosshead, between them the weighted block with its slanting blade drawn up on a rope over a pulley; the two-part collar board below, the tipping plank on its bench, the wicker basket; a railed platform of raw timber with its steps. It was made so that rich and poor should die in the same way, and quickly. `open` lets the blade down",
        {"open": 0}, {"wood": {"pick": ["oak", "#6e3a2c", "oak-grey"]}, "plank": "planks-pine", "steel": "steel", "iron": "iron", "rope": "hemp", "strap": "leather", "wicker": "cane"}, [
            # the scaffold: posts, girts, braces, deck, rail; the steps at -x
            box("posts", "wood", [0.18, Y - 0.06, 0.18], [[x, (Y - 0.06) / 2, z] for x in (-1.9, 0, 1.9) for z in (-1.5, 1.5)]), box("girtsX", "wood", [4.0, 0.2, 0.14], [0, Y - 0.16, 1.5], mirror="z"), box("girtsZ", "wood", [0.14, 0.2, 3.0], [[x, Y - 0.17, 0] for x in (-1.9, 0, 1.9)]),
            *[beam(f"brace{i}", "wood", [a, 0.25, 1.5], [b, Y - 0.25, 1.5], 0.12, 0.08, mirror="z") for i, (a, b) in enumerate(((-1.85, -0.1), (1.85, 0.1)))], box("deck", "plank", [4.2, 0.06, 3.3], [0, Y - 0.03, 0]),
            box("railPosts", "wood", [0.08, 1.0, 0.08], [[x, Y + 0.5, z] for x in (-2.02, 0, 2.02) for z in (-1.57, 1.57)] + [[-2.02, Y + 0.5, z] for z in (-0.55, 0.55)]), box("railsX", "wood", [4.12, 0.07, 0.06], [[0, Y + y, 1.57] for y in (0.55, 1.0)], mirror="z"), box("railsEnd", "wood", [0.06, 0.07, 3.14], [[2.02, Y + y, 0] for y in (0.55, 1.0)]), box("railsStep", "wood", [0.06, 0.07, 1.02], [[-2.02, Y + y, 1.06] for y in (0.55, 1.0)], mirror="z"),
            box("steps", "plank", [0.3, 0.05, 0.98], [0, -0.025, 0], along={"n": 9, "from": [-4.1, Y / 10, 0], "to": [-2.24, Y * 0.9, 0]}), *[beam(f"string{i}", "wood", [-4.35, 0.02, z], [-2.1, Y - 0.16, z], 0.06, 0.24) for i, z in enumerate((-0.52, 0.52))], *[beam(f"hand{i}", "wood", [-4.15, 1.02, z], [-2.06, Y + 1.0, z], 0.05, 0.06) for i, z in enumerate((-0.55, 0.55))], box("handPosts", "wood", [0.07, 1.0, 0.07], [[-4.12, 0.52, z] for z in (-0.55, 0.55)]),
            # the frame: soles, uprights with their grooves, braces, crosshead and pulley
            box("soleX", "wood", [2.3, 0.14, 0.14], [0, Y + 0.07, 0.3], mirror="z"), box("soleZ", "wood", [0.16, 0.14, 1.9], [0, Y + 0.075, 0]), box("uprights", "wood", [0.17, 4.1, 0.12], [0, Y + 2.05, 0.27], mirror="z"), box("grooves", "iron", [0.05, 3.3, 0.012], [0, Y + 2.35, 0.208], mirror="z"),
            *[beam(f"prop{i}", "wood", [s * 1.0, Y + 0.14, 0.3], [s * 0.06, Y + 1.5, 0.3], 0.1, 0.09, mirror="z") for i, s in enumerate((-1, 1))], beam("propSide", "wood", [0, Y + 0.14, 0.9], [0, Y + 1.5, 0.32], 0.1, 0.1, mirror="z"),
            box("crosshead", "wood", [0.24, 0.24, 0.98], [0, Y + 4.2, 0]), lathe("pulley", "iron", [[0, -0.02], [0.08, -0.02], [0.06, 0], [0.08, 0.02], [0, 0.02]], Z(0.16, Y + 4.28, 0.1), sides=14), box("pulleyCheek", "iron", [0.14, 0.1, 0.012], [[0.14, Y + 4.28, z] for z in (0.07, 0.13)]),
            rod("rope", "rope", 0.011, [0.2, Y + 4.3, 0.1], [0.13, Y + 1.35, 0.35], 5), box("cleat", "iron", [0.05, 0.2, 0.03], [0.1, Y + 1.3, 0.34]), lathe("ropeCoil", "rope", [[0.05, -0.05], [0.075, -0.03], [0.075, 0.03], [0.05, 0.05]], [0.15, Y + 1.25, 0.35, 0, 90, 20], sides=12, caps=False),
            # the weighted block and the slanting blade
            slide("blade", [0, -2.42, 0], [box("weight", "iron", [0.13, 0.3, 0.404], [0, Y + 3.78, 0]), plate("knife", "steel", [[-0.19, 0.12], [-0.19, -0.1], [0.19, -0.34], [0.19, 0.12]], 0.012, [0, Y + 3.57, 0, 90, 0, 0]), rod("knifeBolts", "iron", 0.014, [-0.075, 0, 0], [0.075, 0, 0], 8, at=[[0, Y + 3.67, z] for z in (-0.1, 0.1)]), rod("ropeEnd", "rope", 0.011, [0, Y + 3.92, 0.05], [0.1, Y + 4.24, 0.1], 5)]),
            # the collar board's two halves, the plank on its bench, the basket
            plate("collarLow", "wood", half(-1), 0.05, [0.02, Y + 0.95, 0, 90, 0, 0]), plate("collarHigh", "wood", half(1), 0.05, [0.02, Y + 0.956, 0, 90, 0, 0]), box("collarIron", "iron", [0.06, 0.03, 0.42], [0.02, Y + 1.2, 0]),
            box("bench", "wood", [1.5, 0.08, 0.34], [-0.85, Y + 0.72, 0]), box("benchLegs", "wood", [0.1, 0.55, 0.3], [[x, Y + 0.415, 0] for x in (-1.5, -0.25)]), box("plank", "plank", [1.65, 0.035, 0.4], [-0.86, Y + 0.785, 0]), box("straps", "strap", [0.05, 0.006, 0.41], [[x, Y + 0.805, 0] for x in (-1.35, -0.55)]), box("strapEnds", "strap", [0.05, 0.3, 0.006], [[x, Y + 0.66, 0.205] for x in (-1.35, -0.55)], mirror="z"),
            lathe("basket", "wicker", [[0, 0], [0.27, 0], [0.32, 0.42], [0.335, 0.44], [0.31, 0.44], [0.26, 0.03], [0, 0.03]], [0.5, Y, 0], sides=18), sweep("basketHandles", "wicker", [[0.42, Y + 0.38, 0.3], [0.44, Y + 0.5, 0.36], [0.56, Y + 0.5, 0.36], [0.58, Y + 0.38, 0.3]], r=0.014, sides=6, mirror="z"),
        ], era="1792-1977", region="Europe")


# ---- THE WAR WAGON of the Hussites, its pole toward +x, its fighting side +z; `open` drops the ramp in its safe side
def war_wagon():
    F, half = 0.98, 0.58                                      # (the floor; the bed's half-breadth there)
    out = lambda y: half + (y - F) * 0.2                      # (the sides lean out)
    a = math.degrees(math.atan(0.2))
    def boards(id_, y0, y1, x0, x1, side, t=0.04, **k): m = (y0 + y1) / 2; return box(id_, "plank", [x1 - x0, (y1 - y0) / math.cos(math.radians(a)), t], [(x0 + x1) / 2, m, side * out(m), 0, side * a, 0], **k)
    link = lambda p, yaw: [*p, yaw, 90, 0]
    chain = lambda id_, x, s: lathe(id_, "iron", [[0.03, -0.009], [0.048, 0], [0.03, 0.009], [0.024, 0], [0.03, -0.009]], [link([x + s * 0.03 * (i % 2), 1.2 - i * 0.075, 0.45], 90 * (i % 2)) for i in range(13)], sides=8, caps=False)
    gun = lambda id_, x: [rod(id_ + "Barrel", "iron", 0.032, [x, 2.0, out(2.0) - 0.05], [x, 2.03, out(2.0) + 0.42], 10), rod(id_ + "Muzzle", "iron", 0.042, [x, 2.025, out(2.0) + 0.37], [x, 2.032, out(2.0) + 0.44], 10), rod(id_ + "Stock", "wood", 0.026, [x, 2.0, out(2.0)], [x + 0.03, 1.9, -0.45], 8), box(id_ + "Hook", "iron", [0.02, 0.12, 0.03], [x, 1.97, out(2.0) + 0.1])]
    return item("Hussite war wagon", "carriage", "THE WAR WAGON of the Hussites (Bohemia, 1419-1434): a farm waggon made into a piece of a fortress. Drawn up in a ring and chained wheel to wheel, sixty of them held off mounted knights; each carried some twenty people with crossbows, flails, handguns and a box of stones. Its outer side (+z) is raised with a second wall of boards pierced by loopholes, another wall hangs under it between the wheels; on the inner side `open` drops the ramp. Chains at both ends, the pole toward +x",
        {"open": 0}, {"wood": {"pick": ["oak", "oak-grey"]}, "plank": {"pick": ["planks", "planks-grey"]}, "iron": "iron", "dark": "mouth-dark", "stone": "stone", "rope": "hemp"}, [
            *[q for id_, x, r in (("rear", -1.25, 0.62), ("front", 1.25, 0.52)) for s in (1, -1) for q in wheel(f"{id_}{'R' if s > 0 else 'L'}", x, r, s * 0.84, r, 10 if r > 0.6 else 8)],
            box("axles", "wood", [0.13, 0.13, 1.66], [[-1.25, 0.62, 0], [1.25, 0.52, 0]]), box("bolsters", "wood", [0.16, 0.22, 1.2], [[-1.25, 0.79, 0], [1.25, 0.79, 0]]), box("bolsterFront", "wood", [0.13, 0.18, 0.7], [1.25, 0.64, 0]), rod("reach", "wood", 0.05, [-1.3, 0.7, 0], [1.3, 0.66, 0], 8),
            box("floor", "plank", [3.7, 0.06, 2 * half + 0.06], [0, F - 0.03, 0]), box("sills", "wood", [3.8, 0.12, 0.1], [0, F - 0.06, half + 0.02], mirror="z"),
            # the bed's walls: the fighting side's two storeys, the safe side with its ramp, the ends
            boards("sideOut", F, 1.72, -1.85, 1.85, 1), *[boards(f"sideIn{i}", F, 1.72, x0, x1, -1) for i, (x0, x1) in enumerate(((-1.85, -0.5), (0.5, 1.85)))],
            hinge("ramp", [0, F, -half], [boards("rampBoard", F + 0.01, 1.72, -0.49, 0.49, -1), *[boards(f"rampBatten{i}", y, y + 0.08, -0.46, 0.46, -1, 0.08) for i, y in enumerate((1.1, 1.35, 1.6))]], axis=(1, 0, 0), max_=-145),
            *[plate(f"end{i}", "plank", [[-half, 0], [half, 0], [out(1.72), 1.72 - F], [-out(1.72), 1.72 - F]], 0.04, [x, F, 0, 90, 0, 0]) for i, x in enumerate((-1.84, 1.84))],
            beam("stakesOut", "wood", [0, F - 0.1, out(F - 0.1) + 0.05], [0, 2.55, out(2.55) + 0.05], 0.08, 0.07, along={"n": 5, "from": [-1.8, 0, 0], "to": [1.8, 0, 0]}),
            *[beam(f"stakeIn{i}", "wood", [x, F - 0.1, -out(F - 0.1) - 0.05], [x, 1.78, -out(1.78) - 0.05], 0.08, 0.07) for i, x in enumerate((-1.8, -0.55, 0.55, 1.8))],
            # (the upper wall in strips round its three loopholes)
            boards("wallLow", 1.74, 1.88, -1.85, 1.85, 1), boards("wallHigh", 2.14, 2.5, -1.85, 1.85, 1), *[boards(f"wallPier{i}", 1.88, 2.14, x0, x1, 1) for i, (x0, x1) in enumerate(((-1.85, -1.27), (-1.13, -0.07), (0.07, 1.13), (1.27, 1.85)))],
            # the wall hung under the bed on its chains, its own loopholes
            box("skirt", "plank", [1.55, 0.6, 0.04], [0, 0.5, 0.66]), box("skirtLoops", "dark", [0.14, 0.1, 0.05], [[x, 0.52, 0.66] for x in (-0.45, 0.45)]), box("skirtBattens", "wood", [0.08, 0.62, 0.03], [[x, 0.5, 0.692] for x in (-0.68, 0, 0.68)]), box("skirtStraps", "iron", [0.04, 0.24, 0.015], [[x, 0.86, 0.668] for x in (-0.6, 0.6)]),
            *gun("gunA", -1.2), *gun("gunB", 1.2),
            # the box of stones; the chains
            box("stoneBoxSides", "plank", [0.7, 0.3, 0.03], [[-1.35, F + 0.15, z] for z in (-0.5, -0.08)]), box("stoneBoxEnds", "plank", [0.03, 0.3, 0.39], [[x, F + 0.15, -0.29] for x in (-1.69, -1.01)]), *[lathe(f"stones{i}", "stone", [[0, -r], [r * 0.8, -r * 0.55], [r, 0.1 * r], [r * 0.7, r * 0.7], [0, r]], [[-1.56 + 0.17 * k + 0.05 * i, F + 0.17 + 0.05 * i, -0.38 + 0.17 * ((k + i) % 2), 40 * k, 20 * i, 0] for k in range(4 - i)], sides=7, faceted=True) for i, r in enumerate((0.1, 0.085))], box("stoneBed", "stone", [0.64, 0.1, 0.38], [-1.35, F + 0.05, -0.29]),
            chain("chainBack", -1.93, -1), chain("chainFront", 1.93, 1), box("chainStaples", "iron", [0.16, 0.03, 0.05], [[-1.9, 1.24, 0.45], [1.9, 1.24, 0.45]]),
            sweep("pole", "wood", [[1.1, 0.52, 0], [2.2, 0.4, 0], [3.4, 0.17, 0], [4.3, 0.055, 0]], r=0.05, sides=8), box("swingle", "wood", [0.07, 0.07, 1.1], [2.1, 0.47, 0]),
        ], era="1419-1480", region="Bohemia")


# ---- THE WAR ELEPHANT'S TOWER: its seat in its own frame, the origin where the beast's back is highest; `style` tower
# (the Hellenistic kings', Carthage's) or howdah (India's)
def elephant_howdah():
    T, H = {"style": "tower"}, {"style": "howdah"}
    X, W, D = 0.62, 0.55, 0.14                                # (half its length, half its breadth, the pad's top)
    girth = lambda x: [[x, y - 2.75, z] for y, z in ((2.82, 0.3), (2.55, 0.62), (2.1, 0.74), (1.7, 0.81), (1.35, 0.68), (1.1, 0.35), (1.06, 0), (1.1, -0.35), (1.35, -0.68), (1.7, -0.81), (2.1, -0.74), (2.55, -0.62), (2.82, -0.3))]
    merlon = [[x, D + 1.14, z] for x in (-0.52, -0.17, 0.17, 0.52) for z in (W, -W)] + [[x, D + 1.14, z, 90] for x in (X, -X) for z in (-0.28, 0.0, 0.28)]
    return item("Elephant howdah", "component", "the seat on a war elephant's back, in the beast's own frame (its head toward +x), the origin at the top of the back 2.75 m over the ground: a quilted pad and a cloth hanging down both flanks, two girths round the belly, and on it the fighting TOWER of planks with battlements and shields of the Hellenistic kings and Carthage (`style` tower) or the HOWDAH, India's railed seat under a canopy (howdah); `girths` the straps of the beast that wears it",
        {"style": {"pick": ["tower", "howdah"]}, "girths": 1}, {"pad": {"pick": ["wool", "leather"]}, "cloth": {"pick": ["damask-red", "velvet-red", "velvet-blue", "#8a2f2a"]}, "fringe": "gilt", "strap": "leather-dark", "plank": "planks", "wood": "oak", "gilt": "gilt", "bronze": "bronze", "shield": {"pick": ["paint-red", "#c9a24a"]}, "silk": {"pick": ["damask-red", "damask-green", "damask-blue"]}, "iron": "iron"}, [
            # the cloth over the back, its gilt hem, the pad and its roll; the girths
            loft("cloth", "cloth", [[-0.95, 0.8, -1.05, 0.04], [0, 0.86, -1.05, 0.07], [0.8, 0.8, -1.05, 0.05]], [0.02, 0.6], caps=False, bare=["bottom"], double=True, seg=2), loft("hem", "fringe", [[-0.96, 0.815, -1.1, -0.96], [0, 0.875, -1.1, -0.96], [0.81, 0.815, -1.1, -0.96]], 0.01, caps=False, bare=["bottom", "top"], double=True, seg=2),
            loft("pad", "pad", [[-0.8, 0.52, -0.12, D - 0.02], [0, 0.6, -0.06, D], [0.75, 0.52, -0.12, D - 0.02]], 0.07, seg=2), *[sweep(f"girth{i}", "strap", girth(x), section=[0.07, 0.014], up=[0, 1, 0], closed=True, seg=2, when="girths") for i, x in enumerate((-0.42, 0.4))],
            # THE TOWER: corner posts, two storeys of boards on ledges, the walk's sole, battlements, its shields
            box("sole", "wood", [2 * X + 0.1, 0.07, 2 * W + 0.1], [0, D + 0.03, 0], when=T), box("posts", "wood", [0.09, 1.1, 0.09], [[x, D + 0.55, z] for x in (-X, X) for z in (-W, W)], when=T), box("wallsX", "plank", [2 * X - 0.05, 0.94, 0.035], [0, D + 0.53, W], mirror="z", when=T), box("wallsZ", "plank", [0.035, 0.94, 2 * W - 0.05], [[X, D + 0.53, 0], [-X, D + 0.53, 0]], when=T),
            box("ledgesX", "wood", [2 * X + 0.16, 0.08, 0.11], [[0, D + y, W] for y in (0.12, 0.98)], mirror="z", when=T), box("ledgesZ", "wood", [0.11, 0.08, 2 * W - 0.05], [[x, D + y, 0] for x in (-X, X) for y in (0.12, 0.98)], when=T), box("merlons", "plank", [0.21, 0.26, 0.05], merlon, when=T),
            lathe("shields", "shield", [[0, 0.09], [0.1, 0.085], [0.24, 0.045], [0.25, 0.02], [0, 0.01]], [*[[x, D + 0.56, W + 0.03, 0, 90, 0] for x in (-0.3, 0.3)], *[[x, D + 0.56, -W - 0.03, 180, 90, 0] for x in (-0.3, 0.3)], [X + 0.03, D + 0.56, 0, 90, 90, 0]], sides=20, when=T), lathe("shieldRims", "bronze", [[0.235, 0.0], [0.27, 0.01], [0.27, 0.03], [0.235, 0.05]], [*[[x, D + 0.56, W + 0.03, 0, 90, 0] for x in (-0.3, 0.3)], *[[x, D + 0.56, -W - 0.03, 180, 90, 0] for x in (-0.3, 0.3)], [X + 0.03, D + 0.56, 0, 90, 90, 0]], sides=20, caps=False, when=T),
            *[rod(f"pikes{i}", "wood", 0.016, [x, D + 0.1, z], [x * 1.25, D + 2.5, z * 1.15], 6, when=T) for i, (x, z) in enumerate(((-0.52, 0.45), (0.5, -0.45)))], *[lathe(f"pikeHeads{i}", "iron", [[0.014, 0], [0.028, 0.06], [0, 0.26]], toward([x * 1.25, D + 2.49, z * 1.15], [x * 0.25, 2.4, z * 0.15]), sides=4, when=T) for i, (x, z) in enumerate(((-0.52, 0.45), (0.5, -0.45)))],
            # THE HOWDAH: a gilt panelled box, the seat and its cushions, four turned posts, the domed canopy
            box("base", "gilt", [2 * X + 0.3, 0.09, 2 * W + 0.16], [0, D + 0.04, 0], when=H), box("panelsX", "silk", [2 * X + 0.16, 0.34, 0.04], [0, D + 0.25, W + 0.03], mirror="z", when=H), box("panelsZ", "silk", [0.04, 0.34, 2 * W + 0.02], [[x, D + 0.25, 0] for x in (-X - 0.1, X + 0.1)], when=H), box("railX", "gilt", [2 * X + 0.28, 0.05, 0.07], [[0, D + y, W + 0.03] for y in (0.1, 0.44)], mirror="z", when=H), box("railZ", "gilt", [0.07, 0.05, 2 * W], [[x, D + y, 0] for x in (-X - 0.1, X + 0.1) for y in (0.1, 0.44)], when=H),
            box("cushion", "cloth", [0.62, 0.14, 0.95], [-0.22, D + 0.16, 0], round=0.05, when=H), lathe("bolster", "silk", [[0, -0.46], [0.11, -0.43], [0.12, 0], [0.11, 0.43], [0, 0.46]], Z(-0.56, D + 0.34), sides=12, when=H),
            lathe("canopyPosts", "gilt", [[0.035, 0], [0.035, 0.08], [0.02, 0.12], [0.03, 0.5], [0.018, 0.56], [0.018, 1.1], [0.03, 1.14], [0.03, 1.2]], [[x, D + 0.42, z] for x in (-X - 0.1, X + 0.1) for z in (-W - 0.03, W + 0.03)], sides=8, when=H), box("canopyFrame", "gilt", [2 * X + 0.42, 0.06, 2 * W + 0.28], [0, D + 1.64, 0], when=H), box("valanceX", "cloth", [2 * X + 0.4, 0.18, 0.02], [0, D + 1.53, W + 0.13], mirror="z", when=H), box("valanceZ", "cloth", [0.02, 0.18, 2 * W + 0.26], [[x, D + 1.53, 0] for x in (-X - 0.2, X + 0.2)], when=H),
            lathe("dome", "silk", [[0.7, 0], [0.68, 0.14], [0.54, 0.3], [0.33, 0.42], [0.12, 0.49], [0, 0.5]], [0, D + 1.66, 0], sides=20, smooth=True, stretch=[1.12, 1, 0.92], when=H), lathe("finial", "gilt", [[0.05, 0], [0.02, 0.03], [0.05, 0.08], [0.03, 0.14], [0.01, 0.18], [0, 0.3]], [0, D + 2.15, 0], sides=10, when=H),
        ], era="-320-1800", region="India, Persia and the Mediterranean")


# ---- ...and as a thing of its own: on a trestle in the elephant yard, or (`worn` 1) at the height of the Asian elephant's
# back, to be placed where the beast (creatures/mammals/asian-elephant) stands
def war_elephant_tower():
    S = {"worn": [0]}
    return item("War elephant's tower", "weapon/siege", "THE TOWER OF A WAR ELEPHANT: what the Indian kings, Seleucus, Pyrrhus and Hannibal strapped on the beast's back for three or four archers and pikemen; in India it grew into the canopied howdah of princes. Standing on its trestle as it waits to be hoisted; with `worn` 1 it hangs at its height on the bull Asian elephant (2.75 m at the back), girths and all: place it where the elephant stands, turned as it is. `style` tower or howdah",
        {"style": {"pick": ["tower", "tower", "howdah"]}, "worn": 0}, {"wood": "oak"}, [
            use("seat", "components/elephant-howdah", [0, "1.28 + 1.47 * worn", 0], {"style": "style", "girths": "worn"}),
            box("trestleBeam", "wood", [1.9, 0.16, 0.16], [0, 1.1, 0], when=S), box("trestleCross", "wood", [0.12, 0.1, 1.1], [[x, 1.2, 0] for x in (-0.5, 0.5)], when=S), *[beam(f"trestleLeg{i}", "wood", [x, 0, 0.62], [x, 1.16, 0.05], 0.1, 0.1, mirror="z", when=S) for i, x in enumerate((-0.82, 0.82))], box("trestleTie", "wood", [1.7, 0.08, 0.06], [0, 0.4, 0.43], mirror="z", when=S),
        ], era="-320-1800", region="India, Persia and the Mediterranean")


# ---- THE SLING, held by its two cords' ends, the stone in the pouch below
def sling():
    return item("Sling", "weapon/ranged", "THE SLING, the shepherd's and the light soldier's weapon from the Stone Age to the Middle Ages: two cords of plaited wool or sinew, a loop on one for the finger and a knot on the other to be let go, a leather pouch between them with a stone (in Greece and Rome a cast lead bullet) in it. Whirled once and loosed, it outranged the bow; the slingers of Rhodes and the Balearic islands were hired by every army. Held by its cords, the pouch hanging",
        {"shot": {"pick": ["stone", "stone", "lead"]}}, {"cord": {"pick": ["hemp", "wool", "#7a5a3c"]}, "leather": {"pick": ["leather", "leather-dark"]}, "stone": {"pick": ["stone", "limestone"]}, "lead": "#6c7074"}, [
            lathe("loop", "cord", [[0.012, -0.002], [0.016, 0], [0.012, 0.002], [0.01, 0], [0.012, -0.002]], [0.004, 0.018, 0, 0, 90, 0], sides=10, caps=False), sphere("knot", "cord", 0.007, [-0.006, 0.006, 0.004], sides=6),
            *[sweep(f"cord{i}", "cord", [[s * 0.004, 0.004, 0], [s * 0.02, -0.2, s * 0.004], [s * 0.035, -0.45, 0], [s * 0.046, -0.665, 0]], r=0.0032, sides=5) for i, s in enumerate((1, -1))],
            sweep("pouch", "leather", [[-0.046, -0.66, 0], [-0.034, -0.7, 0], [0, -0.722, 0], [0.034, -0.7, 0], [0.046, -0.66, 0]], section=[0.011, 0.0025], radii=[1, 4, 5, 4, 1], up=[0, 1, 0], seg=4),
            lathe("stone", "stone", [[0, -0.024], [0.016, -0.018], [0.024, 0], [0.017, 0.018], [0, 0.023]], [0, -0.697, 0, 0, 0, 75], sides=9, when={"shot": "stone"}), lathe("lead", "lead", [[0, -0.022], [0.01, -0.012], [0.0125, 0], [0.01, 0.012], [0, 0.022]], [0, -0.708, 0, 0, 0, 90], sides=8, when={"shot": "lead"}),
        ], hold={"grip": [0, 0, 0], "axis": [0, 1, 0], "face": [1, 0, 0]}, era="-10000-1500", region="everywhere")


# ---- THE WIRE before a trench: a double-apron fence along x, the enemy at +z
def barbed_wire():
    L, P = 6.0, (-3.0, 0.0, 3.0)
    strands = [(0.35, 0.0), (0.7, 0.0), (1.02, 0.0), (1.3, 0.0), (0.622, 1.1), (0.917, 0.66), (1.139, 0.33), (0.622, -1.1), (0.917, -0.66), (1.139, -0.33)]   # (the last six where the apron wires pass)
    sag = lambda y, z, k: [[-L / 2, y, z], [-L / 4, y - 0.05 - 0.015 * (k % 3), z + 0.02 * (k % 2)], [0, y, z], [L / 4, y - 0.06 + 0.02 * (k % 3), z], [L / 2, y, z]]
    coil = [[-L / 2 + L * i / 72, 0.37 + 0.34 * math.sin(i * math.pi / 4 + 0.3 * math.sin(i)), 1.75 + 0.36 * math.cos(i * math.pi / 4)] for i in range(73)]
    barb = lambda p, k: [*p, 37 * k % 180, 0, 25 + 50 * (k % 3)]
    bits = [barb([x0 + 0.03 * (k % 2), y - 0.045 * (1 - abs(2 * abs(x0) / (L / 2) - 1)), z], n + k) for k, (y, z) in enumerate(strands) for n, x0 in enumerate([-2.75 + 0.5 * j for j in range(12)])]
    bits += [barb(coil[i], i) for i in range(1, 72, 2)]
    screw = lambda id_, pts, h: [rod(id_, "steel", 0.009, [0, 0, 0], [0, h, 0], 6, at=[[*p] for p in pts]), lathe(id_ + "Eyes", "steel", [[0.018, -0.005], [0.03, 0], [0.018, 0.005], [0.012, 0], [0.018, -0.005]], [[x, h - 0.02, z, 90, 90, 0] for x, _, z in pts], sides=8, caps=False)]
    return item("Barbed wire entanglement", "weapon/siege", "THE WIRE of the First World War, six metres of it: a double apron on wooden posts and iron pickets, a row of them to chest height with wires sloping down on both sides to stakes in the ground, more strands along, and a loose coil thrown out in front (+z). The cattle fence of the American plains (patented in 1874) stopped whole armies from 1914 on. Laid end to end along x it makes any length of front",
        {}, {"wood": {"pick": ["oak-grey", "birch"]}, "steel": "iron", "wire": {"pick": ["#6a5140", "#5d5a55", "#7a4f35"]}}, [
            *[beam(f"post{i}", "wood", [x, 0, 0], [x + 0.03 * (i - 1), 1.42, 0.03 * (1 - i)], 0.09, 0.09) for i, x in enumerate(P)], *screw("picketOut", [[x, 0, 1.55] for x in P], 0.34), *screw("picketIn", [[x, 0, -1.55] for x in P], 0.34), *screw("picketMid", [[-1.5, 0, 0], [1.5, 0, 0]], 1.3),
            *[sweep(f"strand{k}", "wire", sag(y, z, k), r=0.0035, sides=4, seg=3) for k, (y, z) in enumerate(strands)],
            rod("apron", "wire", 0.0035, [0, 1.36, 0.0], [0, 0.32, 1.55], 4, at=[[x, 0, 0] for x in P], mirror="z"), *[rod(f"apronCross{i}", "wire", 0.0035, [a, 1.36, 0], [b, 0.32, 1.55], 4, mirror="z") for i, (a, b) in enumerate(((-3, 0), (0, -3), (0, 3), (3, 0)))],
            sweep("coil", "wire", coil, r=0.004, sides=4, seg=2), rod("barbs", "wire", 0.0026, [0, -0.03, 0], [0, 0.03, 0], 3, at=bits), rod("coilPegs", "steel", 0.012, [0, 0, 0], [0, 0.5, 0], 6, at=[[coil[i][0], 0, coil[i][2]] for i in (8, 32, 64)]),
        ], era="1899-1953", region="everywhere")


DEVICES = {"tools/balance-scales": balance_scales, "tools/hourglass": hourglass, "tools/kerosene-lamp": kerosene_lamp, "tools/telescope": telescope, "tools/sextant": sextant, "tools/theodolite": theodolite, "tools/compass": compass,
           "tools/armillary-sphere": armillary_sphere, "tools/typewriter": typewriter, "tools/phonograph": phonograph, "tools/archimedes-screw": archimedes_screw,
           "tools/water-clock": water_clock, "tools/anemometer": anemometer, "tools/microscope": microscope, "tools/telegraph": telegraph, "tools/jackhammer": jackhammer}
COMPONENTS = {"components/screw-rotor": screw_rotor, "components/elephant-howdah": elephant_howdah}
WORKSHOP = {"furniture/printing-press": printing_press, "furniture/spinning-jenny": spinning_jenny, "furniture/power-loom": power_loom, "furniture/lathe": lathe_machine}
WALL = {"furniture/barometer": barometer}
SQUARE = {"furniture/guillotine": guillotine}
CARRIAGES = {"carriages/war-wagon": war_wagon}
SIEGE = {"siege/siege-tower": siege_tower, "siege/trojan-horse": trojan_horse, "siege/war-elephant-tower": war_elephant_tower, "siege/barbed-wire": barbed_wire}
THROWN = {"weapons/sling": sling}
ARMS = {"weapons/lance": lance, "weapons/arquebus": arquebus, "weapons/field-cannon": field_cannon, "weapons/maxim-gun": maxim_gun, "weapons/howitzer": howitzer, "weapons/infantry-mortar": infantry_mortar}
MACHINES = {"modern/machines/beam-engine": beam_engine}


if __name__ == "__main__":
    for group, after in ((COMPONENTS, "components/water-wheel"), (DEVICES, "tools/globe"), (WORKSHOP, "furniture/spinning-wheel"), (WALL, "furniture/longcase-clock"), (SQUARE, "furniture/stocks"), (CARRIAGES, "carriages/hung-waggon"), (SIEGE, "siege/battering-ram"), (THROWN, "weapons/javelin"), (ARMS, "weapons/musket"), (MACHINES, "modern/machines/tractor")):
        publish(group, sys.argv[1:], after)
