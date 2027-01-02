"""MORE OF THE RAILWAY (2027-01-01; docs/modern.md): the high-speed train's power car and its carriage, an underground train's
car, the engine that began it all with its tender, and the two draisines -- the platelayers' pump trolley and the running
machine the name comes from. In the vehicle frame (kit.py: the origin on the rail, or the ground, under the item's middle, +x its front)."""
import math
from kit import item, box, rod, lathe, loft, sphere, sweep, plate, use, write, hinge, plug_slide, runs, hole, region, piece, cut, tube, panes, spaced, window_holes, merge
from kit import on_loft, loft_z, station_at, shell_over, cr_at
from rail import W, G, end_wall, bogies


# ---- THE HIGH-SPEED TRAIN -------------------------------------------------------------------------------------------
# (power car and carriage share one section, so that they stand in a row: 2.95 m wide, 3.9 m high, the floor 1.22 m up)
HW, Y0, Y1, FL, RND = 1.475, 0.62, 3.9, 1.22, [0.28, 0.62]
LIVERY = {"paint": "paint-white", "band": {"pick": ["paint-red", "#1c4f9c", "paint-silver", "#7a2f8a"]}, "glass": "glass", "trim": "plastic-black", "frame": "paint-black", "chrome": "aluminium", "steel": "steel", "bellows": "rubber", "roofc": "paint-grey", "grille": "#3a3e44"}


def gangway(x, s):
    """the closed gangway at a car's end: the bellows, half the gap to the next car"""
    return loft(f"gangway{'F' if s > 0 else 'R'}", "bellows", [[min(x, x + s * 0.3), 1.2, 0.95, 3.6], [max(x, x + s * 0.3), 1.2, 0.95, 3.6]], 0.3, caps=False, double=True, seg=1)


def coupler(x, s, y=0.95):
    return [box(f"coupler{x}", "frame", [0.5, 0.22, 0.26], [x + s * 0.05, y, 0])]


def power_car():
    # THE POWER CAR of a high-speed train (the ICE 1 / TGV generation, 280 km/h, 1981-): 20.5 m, a streamlined nose at +x, flat
    # at the back where the carriages follow; one cab; the machine room; two motor bogies; one pantograph over the rear one
    L2 = 10.25
    body = [[-L2, HW, Y0, Y1], [4.6, HW, Y0, Y1], [6.2, HW, Y0, 3.86, 1.44], [7.5, 1.45, Y0, 3.5, 1.3], [8.6, 1.36, 0.6, 2.72, 1.14], [9.5, 1.16, 0.56, 2.08, .92], [10.05, .84, 0.56, 1.62, .6], [10.25, .5, 0.62, 1.32, .34]]
    zb = lambda x, y: loft_z(body, RND, x, y)
    dX, dY = (5.0, 5.66), (1.14, 3.12)
    BODY = loft("body", "paint", body, RND, seg=4, corner=5, double=True)
    D = region(*dX, *dY, "both")
    lining = loft("lining", "lining", shell_over(body, [4.42, 5.3, 6.2, 7.5, 8.2], -0.06), [RND[0] - .06, RND[1] - .06], holes=[D], caps=[True, False], seg=3, corner=5, double=True, inside=True)
    rings = lambda a, b: [x for (p, *_), (q, *_) in zip(body, body[1:]) for x in [round(p + (q - p) * k / 4, 4) for k in range(4)] if a < x < b]   # (where the body's own facets meet)
    strip = lambda id_, mat, y, h, x0, x1: sweep(id_, mat, [[x, y, zb(x, y) - 0.012] for x in (x0, *rings(x0, x1), x1)], None, section=[0.05, h], up=[0, 1, 0], seg=1, mirror="z")
    parts = [
        cut(BODY, [D]), lining,
        # (the livery: the band from the back to the nose, where it drops under the lamps; the dark cab glass)
        strip("band", "band", 1.42, 0.3, -L2, dX[0] - 0.02), strip("bandF", "band", 1.42, 0.3, dX[1] + 0.02, 9.5),
        loft("screen", "glass", [[x, zb(x, y) + 0.012, y, t[2] + 0.012, t[3] + 0.012] for x, y in zip(rings(6.8, 8.4), (2.9, 2.84, 2.78, 2.72, 2.64, 2.52)) for t in [cr_at(body, x)]], [0.01, RND[1]], seg=1, corner=5),
        box("wiper", "trim", [0.03, 0.9, 0.035], on_loft(body, RND, 7.86, z=0.3, off=0.03)),
        box("sideWin", "glass", [0.02, 0.5, 0.62], on_loft(body, RND, 6.35, y=2.75, off=0.006), mirror="z"),
        use("head", W + "lamp", on_loft(body, RND, 9.62, y=1.62, off=0.01), {"shape": "square", "r": 0.17, "h": 0.1}, mirror="z"), use("tail", W + "lamp", on_loft(body, RND, 9.62, y=1.47, off=0.01), {"shape": "square", "r": 0.17, "h": 0.05}, {"lens": "lamp-red"}, mirror="z"), box("lampTop", "lamp", [0.03, 0.1, 0.26], on_loft(body, RND, 6.75, z=0, off=0.004)),
        hinge("door", [dX[1], 2.1, zb(dX[1], 2.1) - 0.01], [piece(BODY, [region(*dX, *dY)], "skin"), box("doorWin", "glass", [0.02, 0.5, 0.4], on_loft(body, RND, sum(dX) / 2, y=2.7, off=0.006)), box("doorBand", "band", [0.66, 0.3, 0.012], [sum(dX) / 2, 1.42, HW + 0.001]), box("doorGrip", "trim", [0.03, 0.26, 0.04], [dX[0] + 0.1, 2.0, HW - 0.04], inside=True)], max_=88, mirror="z"),
        *[rod(f"grab{k}", "chrome", 0.016, [x, 1.2, HW + 0.05], [x, 2.7, HW + 0.05], 6, mirror="z") for k, x in enumerate((dX[0] - 0.08, dX[1] + 0.08))], *[rod(f"grabFoot{k}", "chrome", 0.012, [x, y, HW - 0.01], [x, y, HW + 0.05], 6, mirror="z") for k, (x, y) in enumerate((x, y) for x in (dX[0] - 0.08, dX[1] + 0.08) for y in (1.24, 2.66))],
        # (the cab: the floor, the desk under the glass, the driver's seat in the middle)
        box("cabFloor", "cabFloor", [3.5, 0.05, 2.6], [6.25, FL - 0.1, 0], inside=True), box("desk", "trim", [0.7, 0.9, 1.9], [7.55, FL + 0.36, 0], inside=True), box("deskTop", "dash", [0.5, 0.04, 1.7], [7.35, FL + 0.84, 0, 0, 0, 14], inside=True), use("screens", W + "screen", [[7.5, FL + 0.98, z, 180, 0, -20] for z in (-0.36, 0, 0.36)], {"w": 0.3, "h": 0.2}, {"glass": "screen"}, inside=True), use("driver", W + "seat", [6.5, FL - 0.07, 0], {"w": 0.55, "h": 0.5, "arms": 1}, inside=True),
        # (the machine room: the cooling air's grilles high on the sides, a service door, the roof's equipment)
        *[box(f"grille{k}", "grille", [0.02, 0.56, 1.5], on_loft(body, RND, x, y=3.0, off=0.006), mirror="z") for k, x in enumerate((-8.6, -6.9, -2.6, -0.9, 1.9))], *[box(f"louvre{k}", "trim", [0.03, 0.02, 1.46], on_loft(body, RND, x, y=y, off=0.012), mirror="z") for k, (x, y) in enumerate((x, y) for x in (-8.6, -6.9, -2.6, -0.9, 1.9) for y in (2.85, 3.0, 3.15))],
        use("panto", W + "pantograph", [-7.4, Y1 - 0.03, 0], {"h": 1.55}), box("roofHatch", "roofc", [5.0, 0.07, 1.7], [-2.6, Y1 + 0.01, 0]), box("resistor", "roofc", [1.8, 0.16, 1.5], [2.2, Y1 + 0.03, 0]), lathe("busIns", "insulator", [[0, 0], [0.05, 0], [0.08, 0.06], [0.05, 0.1], [0.08, 0.15], [0.05, 0.2], [0, 0.22]], [[-5.6, Y1 + 0.02, 0], [-4.0, Y1 + 0.03, 0]], sides=8), rod("busbar", "chrome", 0.02, [-6.7, Y1 + 0.26, 0], [-3.9, Y1 + 0.26, 0], 6),
        # (under it: two motor bogies between the skirts, the plough, the gangway and coupler behind)
        box("underframe", "frame", [13.6, 0.3, 2.5], [-0.9, 0.78, 0]), box("transformer", "frame", [3.6, 0.42, 2.3], [-0.6, 0.52, 0]), *bogies([4.8, -6.6], 0.5, 2.8), box("motor", "frame", [0.9, 0.5, 1.0], [[4.8, 0.62, 0], [-6.6, 0.62, 0]]), loft("plough", "frame", [[8.6, 1.2, 0.2, 0.66], [9.5, 1.0, 0.18, 0.62], [10.0, 0.6, 0.24, 0.66]], 0.1, seg=2), box("ploughArm", "frame", [2.4, 0.3, 1.4], [7.4, 0.6, 0]), gangway(-L2, -1), *coupler(-L2 - 0.05, -1),
    ]
    return item("High-speed power car", "vehicle", "the power car of a high-speed train of the first generation (ICE 1 / TGV type, 280 km/h, 1981-): 20.5 m long, 2.95 m wide, 3.9 m to the roof -- the long sloping nose with its lamps and wrap-round windscreen, the cab behind it (its doors hinged: open, the desk with its screens and the driver's seat), the coloured band along white sides, cooling grilles, one raised pantograph and the roof's equipment, two motor bogies, the plough; its back flat with the gangway to the carriage (modern/rail/high-speed-carriage, the same section)",
        {**LIVERY, "insulator": "#7a3a24", "lining": "#c9c6bd", "cabFloor": "#3e4044", "dash": "#2b2d31", "screen": "screen", "cover": "upholstery-grey"}, parts, params={"open": 0}, era="1981-2030", region="Europe")


def high_speed_carriage():
    # ITS CARRIAGE: 26.4 m; flush windows in one dark band, a plug door at each end of each side, skirts to the bogies; inside one
    # saloon of two and two seats either side of the aisle, turned to the middle, racks and lamps, the glazed partitions
    L2 = 13.1
    st = [[-L2, HW, Y0, Y1], [L2, HW, Y0, Y1]]
    dX = (11.35, 12.25)
    wins = spaced(-10.4, 10.4, 11, 1.52)
    holes = window_holes(wins, 2.02, 2.82) + [hole(*dX, 1.16, 3.22), hole(-dX[1], -dX[0], 1.16, 3.22)]
    lin = [[-L2 + .06, HW - .07, Y0 + .07, Y1 - .07], [L2 - .06, HW - .07, Y0 + .07, Y1 - .07]]
    zs = lambda y: loft_z(st, RND, 0, y)
    rows = [0.75 + 0.92 * k for k in range(11)]
    seats = lambda id_, xs, yaw: runs(id_, [use(f"{id_}{k}", W + "seat-row", [round(x, 3), FL, 0.83, yaw, 0, 0], {"n": 2, "w": 0.5, "d": 0.48, "back": 0.72, "arms": 1, "headrest": 1}, mirror="z") for k, x in enumerate(xs)])
    leaf = lambda x, s: [box("leaf", "paint", [0.88, 2.04, 0.05], [x, 2.19, HW]), box("leafGlass", "glass", [0.46, 0.8, 0.012], [x, 2.42, HW + 0.028]), box("leafBand", "band", [0.88, 0.3, 0.012], [x, 1.42, HW + 0.027])]
    parts = [
        loft("body", "paint", st, RND, holes=holes, caps=False, seg=1, corner=6, double=True), loft("lining", "lining", lin, [RND[0] - .06, RND[1] - .06], holes=holes, caps=False, seg=1, corner=6, double=True),
        # (the dark band between the windows, the panes flush in it, the livery's band under them)
        *runs("pier", [box(f"pier{k}", "trim", [round(b - a, 4), 0.86, 0.02], [round((a + b) / 2, 4), 2.42, zs(2.42) + 0.002], mirror="z") for k, (a, b) in enumerate(zip([-10.55, *[w[1] for w in wins]], [*[w[0] for w in wins], 10.55]))]),
        box("bandHi", "trim", [21.1, 0.05, 0.02], [[0, y, zs(2.42) + 0.002] for y in (2.0, 2.84)], mirror="z"), *panes("pane", "glazing", "z", zs(2.42) - 0.004, wins, (2.02, 2.82), t=0.012, mirror="z"),
        box("band", "band", [2 * dX[0] - 0.06, 0.3, 0.014], [0, 1.42, HW + 0.002], mirror="z"), box("bandEnd", "band", [L2 - dX[1] - 0.03, 0.3, 0.014], [[s * ((L2 + dX[1]) / 2 + 0.015), 1.42, HW + 0.002] for s in (1, -1)], mirror="z"), box("destination", "screen", [0.9, 0.2, 0.02], [[10.95 * s, 2.5, zs(2.42) + 0.004] for s in (1, -1)], mirror="z"),
        *[plug_slide(f"door{n}", [-s * 0.94, 0, 0.07], leaf(s * sum(dX) / 2, s), mirror="z") for n, s in (("F", 1), ("R", -1))], box("step", "frame", [0.9, 0.04, 0.3], [[s * sum(dX) / 2, 0.68, HW - 0.1] for s in (1, -1)], mirror="z"), box("stepSide", "frame", [0.04, 0.5, 0.3], [[s * (sum(dX) / 2 + d), 0.92, HW - 0.1] for s in (1, -1) for d in (0.44, -0.44)], mirror="z"),
        box("floor", "floorc", [2 * L2 - 0.06, 0.08, 2 * HW - 0.14], [0, FL - 0.04, 0]), *[end_wall(f"end{k}", "paint", station_at(st, x), RND, x, 0.06, door=(0.85, Y0, 3.2), m=6) for k, x in enumerate((L2 - 0.03, 0.03 - L2))],
        *[end_wall(f"partition{k}", "lining", station_at(lin, x), [RND[0] - .06, RND[1] - .06], x, 0.04, door=(0.9, Y0 + .07, 3.15), m=5) for k, x in enumerate((10.95, -10.95))], box("partGlass", "glazing", [0.02, 1.9, 0.86], [[10.95, FL + 0.96, 0], [-10.95, FL + 0.96, 0]]),
        *seats("fore", [-x for x in rows], 0), *seats("aft", rows, 180), box("table", "table", [0.62, 0.03, 0.8], [0, FL + 0.74, 0.93], mirror="z"), rod("tableLeg", "frame", 0.03, [0, FL, 0.93], [0, FL + 0.73, 0.93], 8, mirror="z"),
        plate("rack", "lining", [[-0.72, 3.14], [-1.36, 3.14], [-1.33, 3.3], [-1.15, 3.5], [-0.78, 3.44]], 21.6, [0, 0, 0, 90, 0, 0], mirror="z"), box("lamps", "lamp", [21.4, 0.03, 0.34], [0, Y1 - 0.085, 0]),
        # (the roof's air plant, the skirts, the gear slung between the bogies)
        box("airPlant", "roofc", [3.4, 0.12, 1.7], [[9.3, Y1 + 0.02, 0], [-9.3, Y1 + 0.02, 0]]), box("underframe", "frame", [25.4, 0.2, 2.3], [0, 0.98, 0]), box("equip", "frame", [11.6, 0.5, 2.5], [0, 0.66, 0]), box("skirt", "paint", [12.2, 0.44, 0.04], [0, 0.52, HW - 0.12], mirror="z"), box("bolster", "frame", [0.6, 0.3, 2.0], [[9.5, 0.84, 0], [-9.5, 0.84, 0]]),
        *bogies([9.5, -9.5], 0.46, 2.5), gangway(L2, 1), gangway(-L2, -1), *coupler(L2 + 0.05, 1), *coupler(-L2 - 0.05, -1),
    ]
    return item("High-speed carriage", "vehicle", "a carriage of a high-speed train (ICE 1 type, 1991-), 26.4 m long over its gangways' ends 26.8 m, the section of its power car (modern/rail/high-speed-power-car): eleven flush windows in one dark band, the coloured band under them, a plug door at each end of both sides (open: out and along), skirts between the bogies; inside 88 seats two and two, turned to a table in the middle, closed racks, a strip of lamps, glazed partitions before the doors",
        {**LIVERY, "glazing": "window-glass", "lining": "#e6e3dc", "floorc": "carpet-grey", "cover": {"pick": ["#2f3e6a", "upholstery-grey", "upholstery-red"]}, "head": "#e8e6e0", "table": "#8a6a4a", "lamp": "lamp", "screen": "#e09a1a"}, merge(parts), params={"open": 0},
        markers=[{"role": "door", "at": [s * sum(dX) / 2, FL, HW + 0.2]} for s in (1, -1)], era="1985-2030", region="Europe")


# ---- THE UNDERGROUND TRAIN ------------------------------------------------------------------------------------------
def metro_car():
    # A DRIVING CAR of an underground railway (the steel stock of the 1970s-2000s: 18 m x 2.8 m x 3.6 m, 900 mm wheels, 750 V from
    # a third rail): the cab at +x with its flat face and end door, four double doors a side, benches along the walls, poles
    L2, hw, y0, y1, fl = 9.0, 1.4, 0.92, 3.6, 1.1
    rnd = [0.08, 0.5]
    st = [[-L2, hw, y0, y1], [8.3, hw, y0, y1], [8.85, hw - .03, y0, y1 - .06, hw - .08], [L2, hw - .1, y0 + .03, y1 - .16, hw - .17]]
    zs = lambda y: loft_z(st, rnd, 0, y)
    doors = [(-7.9, -6.5), (-3.9, -2.5), (0.1, 1.5), (4.1, 5.5)]
    wins = [(-8.75, -8.1), (-6.25, -5.28), (-5.12, -4.15), (-2.25, -1.28), (-1.12, -0.15), (1.75, 2.72), (2.88, 3.85), (5.75, 6.5)]
    cabD = (7.25, 7.95)
    holes = window_holes(wins, 1.95, 2.85) + [hole(a, b, fl + .02, 3.0) for a, b in doors] + [hole(*cabD, fl + .02, 2.98)]
    lin = [[-L2 + .05, hw - .06, y0 + .06, y1 - .06], [7.0, hw - .06, y0 + .06, y1 - .06]]
    leaf = lambda a, b: [box("leaf", "door", [b - a - .01, 1.88, 0.045], [(a + b) / 2, fl + .96, hw - 0.015]), box("leafGlass", "glass", [b - a - .26, 0.82, 0.012], [(a + b) / 2, fl + 1.3, hw + 0.01]), box("leafSeal", "trim", [0.02, 1.88, 0.05], [b if a in [d[0] for d in doors] else a, fl + .96, hw - 0.015])]
    bays = [(-6.5, -3.9), (-2.5, 0.1), (1.5, 4.1)]
    face = 9.0
    parts = [
        loft("body", "paint", st, rnd, holes=holes, seg=3, corner=5, double=True, caps=[False, True]), loft("lining", "lining", lin, [0.05, 0.44], holes=holes[:-1], caps=False, seg=1, corner=5, double=True),
        *panes("pane", "glazing", "z", zs(2.4) - 0.03, wins, (1.95, 2.85), t=0.012, mirror="z"), *panes("sill", "trim", "z", zs(1.95) + 0.002, wins, [(1.92, 1.96), (2.84, 2.88)], t=0.02, over=0.01, mirror="z"),
        *[box(f"stripe{k}", "band", [round(b - a, 3), 0.26, 0.01], [round((a + b) / 2, 3), 1.55, hw + 0.001], mirror="z") for k, (a, b) in enumerate([(-8.95, -7.92), (-6.48, -3.92), (-2.48, 0.08), (1.52, 4.08), (5.52, 7.23), (7.97, 8.35)])],
        # (the double doors: each leaf slides along into the wall's line; the lamp over each)
        *runs("leafA", [plug_slide("leafA", [-0.68, 0, 0.05], leaf(a, (a + b) / 2), mirror="z") for a, b in doors], least=2), *runs("leafB", [plug_slide("leafB", [0.68, 0, 0.05], leaf((a + b) / 2, b), mirror="z") for a, b in doors], least=2), box("doorLamp", "lamp-amber", [0.12, 0.05, 0.02], [[(a + b) / 2, 3.1, zs(3.1)] for a, b in doors], mirror="z"),
        hinge("cabDoor", [cabD[0], 2.0, hw - 0.02], [box("skin", "paint", [cabD[1] - cabD[0] - .01, 1.84, 0.04], [sum(cabD) / 2, fl + .95, hw - 0.02]), box("win", "glass", [0.44, 0.6, 0.012], [sum(cabD) / 2, 2.5, hw + 0.004]), box("grip", "chrome", [0.04, 0.16, 0.03], [cabD[1] - 0.1, 1.95, hw + 0.01])], max_=-85, mirror="z"),
        # (the face: two windscreens either side of the end door, the destination over it, lamps, the line's number, the coupler)
        box("faceBand", "trim", [0.02, 1.0, 2.34], [face + 0.005, 2.42, 0]), box("windscreen", "glass", [0.02, 0.86, 0.74], [face + 0.016, 2.42, 0.74], mirror="z"), box("endDoor", "paint", [0.03, 2.05, 0.66], [face + 0.012, 2.06, 0]), box("endDoorWin", "glass", [0.02, 0.72, 0.44], [face + 0.03, 2.45, 0]), box("endDoorSeam", "trim", [0.022, 2.1, 0.015], [face + 0.01, 2.06, 0.34], mirror="z"),
        box("destination", "screen", [0.02, 0.16, 1.3], [face - 0.0, 3.13, 0]), box("faceStripe", "band", [0.012, 0.26, 0.9], [face + 0.004, 1.55, 0.82], mirror="z"), use("head", W + "lamp", [face + 0.012, 1.25, 0.95], {"shape": "round", "r": 0.1}, mirror="z"), use("tail", W + "lamp", [face + 0.012, 1.25, 0.68], {"shape": "round", "r": 0.06}, {"lens": "lamp-red"}, mirror="z"), rod("grabFace", "chrome", 0.014, [face + 0.07, 1.35, 0.42], [face + 0.07, 1.95, 0.42], 6, mirror="z"), rod("grabFaceFoot", "chrome", 0.01, [face - 0.01, 0, 0.42], [face + 0.07, 0, 0.42], 6, at=[[0, 1.38, 0], [0, 1.92, 0]], mirror="z"),
        # (inside: benches along the walls in every bay, glass screens by the doors, poles and straps, lamps; the cab's wall, desk and seat)
        box("floor", "floorc", [2 * L2 - .1, 0.06, 2 * hw - .12], [0, fl - .03, 0]),
        *runs("bench", [box(f"bench{k}", "cover", [b - a - .5, 0.1, 0.46], [(a + b) / 2, fl + .42, hw - .32], mirror="z") for k, (a, b) in enumerate(bays)]), *runs("benchBox", [box(f"benchBox{k}", "trim", [b - a - .5, 0.38, 0.3], [(a + b) / 2, fl + .19, hw - .24], mirror="z") for k, (a, b) in enumerate(bays)]), *runs("benchBack", [box(f"benchBack{k}", "cover", [b - a - .5, 0.5, 0.06], [(a + b) / 2, fl + .7, hw - .1, 0, 6, 0], mirror="z") for k, (a, b) in enumerate(bays)]),
        box("screen", "glazing", [0.02, 1.0, 0.44], [[x + d, fl + .95, hw - .3] for a, b in bays for x, d in ((a, .22), (b, -.22))], mirror="z"), rod("screenPost", "pole", 0.018, [0, fl, hw - .54], [0, y1 - .14, hw - .54], 8, at=[[x + d, 0, 0] for a, b in bays for x, d in ((a, .22), (b, -.22))], mirror="z"),
        rod("pole", "pole", 0.019, [0, fl, 0], [0, y1 - .05, 0], 8, at=[[(a + b) / 2, 0, 0] for a, b in doors]), rod("rail", "pole", 0.016, [-8.4, 3.0, 0.62], [6.7, 3.0, 0.62], 6, mirror="z"), rod("railDrop", "pole", 0.012, [0, 3.0, 0.62], [0, y1 - .05, 0.62], 6, along={"n": 9, "from": [-8.2, 0, 0], "to": [6.5, 0, 0]}, mirror="z"), box("strap", "trim", [0.03, 0.22, 0.05], [0, 2.88, 0.62], along={"n": 16, "from": [-7.8, 0, 0], "to": [6.2, 0, 0]}, mirror="z"), box("lamps", "lamp", [15.0, 0.03, 0.16], [-0.9, y1 - .075, 0.42], mirror="z"), box("lineMap", "plastic-white", [0.9, 0.16, 0.012], [[(a + b) / 2, 3.1, hw - .1, 0, -8, 0] for a, b in bays], mirror="z"),
        end_wall("cabWall", "lining", station_at(st, 6.95), rnd, 6.95, 0.05, shrink=.05, door=(0.66, y0, 2.98)), box("cabWallDoor", "door", [0.03, 1.86, 0.62], [6.95, fl + .93, 0]), box("desk", "trim", [0.5, 0.85, 1.0], [8.55, fl + .42, 0.72]), use("driver", W + "seat", [7.95, fl, 0.72], {"w": 0.46, "h": 0.5, "pedestal": 1}), end_wall("endWall", "paint", station_at(st, -L2 + .03), rnd, -L2 + .03, 0.06, door=(0.7, y0, 3.0)), box("rearDoor", "door", [0.03, 1.9, 0.72], [-L2 + .03, fl + .94, 0]), box("rearDoorWin", "glass", [0.04, 0.7, 0.44], [-L2 + .03, fl + 1.35, 0]),
        # (under it: the frame, the gear, the bogies with the shoe that runs on the third rail, the couplers; the ventilators on the roof)
        box("underframe", "frame", [17.6, 0.18, 2.5], [0, 0.88, 0]), box("equip", "frame", [2.0, 0.42, 0.8], [[-2.2, 0.62, 0.7], [0.2, 0.62, -0.7], [2.3, 0.62, 0.7]]), *bogies([5.9, -5.9], 0.43, 2.1), box("bolster", "frame", [0.6, 0.24, 1.8], [[5.9, 0.76, 0], [-5.9, 0.76, 0]]), box("shoeBeam", "planks", [0.9, 0.1, 0.14], [[5.9, 0.38, 0.95], [-5.9, 0.38, 0.95]], mirror="z"), box("shoe", "steel", [0.22, 0.03, 0.22], [[5.9, 0.33, 1.12], [-5.9, 0.33, 1.12]], mirror="z"),
        box("coupler", "frame", [0.56, 0.24, 0.3], [[L2 + .1, 0.74, 0], [-L2 - .1, 0.74, 0]]), box("couplerArm", "frame", [0.6, 0.16, 0.2], [[L2 - .4, 0.78, 0], [-L2 + .4, 0.78, 0]]), box("vent", "roofc", [0.8, 0.1, 0.5], [0, y1 + .02, 0], along={"n": 6, "from": [-7.5, 0, 0], "to": [7.0, 0, 0]}),
    ]
    return item("Metro car", "vehicle", "a driving car of an underground railway (the steel stock of the 1970s to 2000s), 18 m long, 2.8 m wide, 3.6 m high: a flat face with two windscreens and an end door between them, the destination over it, four sliding double doors a side (open), the coloured stripe along the sides; inside long benches facing each other, glass screens by the doors, poles, rails and straps, the lamps, the driver's cab behind its wall; two bogies with the shoes that take the current from the third rail",
        {"paint": {"pick": ["paint-silver", "paint-silver", "paint-white", "paint-yellow", "paint-red"]}, "band": {"pick": ["#1c4f9c", "#2c7a49", "paint-orange", "#7a2f8a"]}, "door": {"pick": ["paint-silver", "paint-grey"]}, "glass": "glass", "glazing": "window-glass", "trim": "plastic-black", "lining": "#dcd9cf", "floorc": "#4a4c50", "cover": {"pick": ["upholstery", "upholstery-red", "#c46a1e"]},
         "pole": "chrome", "chrome": "aluminium", "screen": "#e09a1a", "lamp": "lamp", "frame": "paint-black", "steel": "steel", "planks": "planks", "roofc": "paint-grey"}, [p for p in parts if p], params={"open": 0}, markers=[{"role": "door", "at": [(a + b) / 2, fl, hw + .2]} for a, b in doors], era="1970-2030")


# ---- THE FIRST ENGINES ----------------------------------------------------------------------------------------------
def early_locomotive():
    # STEPHENSONS' ROCKET AS SHE RAN AT RAINHILL, October 1829: the boiler 6 ft long and 3 ft 4 in through, 25 tubes, the copper-
    # jacketed firebox behind it, the tall white chimney; the cylinders high at the back at 35 degrees driving the front wheels (4 ft
    # 8 1/2 in), the small ones behind (2 ft 6 in); the tender with its water butt and coke. Front at +x. About 6.9 m together.
    R, r, tr = 0.718, 0.38, 0.375
    fx, bx, by, br = 2.45, 0.95, 1.36, 0.51              # (the driving axle, the carrying axle; the boiler's middle line)
    gw = G / 2 + 0.05
    b0, b1 = 1.06, 2.89                                   # (the boiler, from the firebox to the smokebox end)
    wheel = lambda id_, x, rad, n: [lathe(id_ + "Tyre", "iron", [[rad - 0.03, -0.06], [rad + 0.025, -0.06], [rad + 0.025, -0.04], [rad, -0.03], [rad, 0.06], [rad - 0.03, 0.06], [rad - 0.03, -0.06]], [x, rad, gw, 0, 90, 0], caps=False, sides=36, mirror="z"), lathe(id_ + "Felloe", "yellow", [[rad - 0.11, -0.04], [rad - 0.025, -0.04], [rad - 0.025, 0.045], [rad - 0.11, 0.045], [rad - 0.11, -0.04]], [x, rad, gw, 0, 90, 0], caps=False, sides=36, mirror="z"),
                                    rod(id_ + "Spoke", "yellow", 0.03, [0.08, 0, 0], [rad - 0.09, 0, 0], 6, at=[x, rad, gw], around={"n": n, "r": 0, "plane": "xy"}, r0=0.034, r1=0.024, mirror="z"), lathe(id_ + "Nave", "iron", [[0, -0.1], [0.11, -0.1], [0.12, 0], [0.1, 0.1], [0, 0.1]], [x, rad, gw, 0, 90, 0], sides=14, mirror="z"), rod(id_ + "Axle", "iron", 0.045, [x, rad, -gw], [x, rad, gw], 10)]
    a = math.radians(35); ux, uy = math.cos(a), -math.sin(a)   # (the cylinder's line: forward and down, to the crank pin)
    crank = 0.21                                               # (the throw: a stroke of 16 1/2 in)
    zc = gw + 0.22
    pin = [fx - crank * math.sin(a), R - crank * math.cos(a), zc]
    cyl = [0.62, 2.02]                                          # (the cylinder's upper end)
    at = lambda d, z=zc: [cyl[0] + ux * d, cyl[1] + uy * d, z]
    T = -2.3                                                     # (the tender's middle)
    parts = [
        tube("boiler", "yellow", [[br, 0], [br, b1 - b0]], b0, by, 0, sides=28, caps=False), *[tube(f"boilerBand{k}", "brass", [[br + .012, 0], [br + .012, 0.045]], x, by, 0, sides=28, caps=False) for k, x in enumerate((b0 + .02, 1.66, 2.26, b1 - .09))],
        tube("smokebox", "black", [[br + .02, 0], [br + .02, 0.05], [0, 0.06]], b1 - .01, by, 0, sides=28), tube("tubePlate", "black", [[0, 0], [br, 0]], b0, by, 0, sides=28),
        # (the chimney: from a box low on the boiler's end, standing white over everything to its crown, its stays)
        box("smokeChest", "black", [0.3, 0.66, 0.62], [b1 + .17, by - .12, 0]), lathe("chimney", "white", [[0.2, 0], [0.16, 0.12], [0.16, 2.75]], [b1 + .17, by + .2, 0], sides=20), lathe("crown", "black", [[0.16, 0], [0.2, 0.05], [0.26, 0.24], [0.24, 0.26], [0.15, 0.1], [0.15, 0]], [b1 + .17, by + 2.93, 0], caps=False, double=True, sides=20), *[lathe(f"chimneyBand{k}", "black", [[0.175, 0], [0.175, 0.05]], [b1 + .17, by + y, 0], caps=False, sides=20) for k, y in enumerate((0.32, 1.5, 2.9))],
        rod("chimneyStay", "iron", 0.014, [1.75, by + br - .03, 0.16], [b1 + .03, by + 1.52, 0.05], 6, mirror="z"),
        # (on the boiler: the safety valve with its lever, the dome, the gauge column and the exhaust pipes to the chimney)
        lathe("dome", "copper", [[0.15, 0], [0.14, 0.16], [0.08, 0.25], [0, 0.27]], [1.5, by + br - .02, 0], sides=16), lathe("valve", "brass", [[0.06, 0], [0.045, 0.16], [0.06, 0.18], [0, 0.2]], [2.1, by + br - .01, 0], sides=12), rod("valveLever", "iron", 0.01, [2.1, by + br + .18, 0], [1.55, by + br + .24, 0], 4),
        sweep("exhaust", "copper", [at(0.3, 0.62), [1.15, by + .66, 0.5], [2.2, by + .56, 0.34], [b1 + .1, by + .46, 0.12]], 0.035, sides=8, mirror="z"), sweep("steamPipe", "copper", [[0.72, by + .3, 0.3], [0.68, by + .62, 0.44], at(0.12, 0.62)], 0.035, sides=8, mirror="z"),
        # (the firebox in its copper jacket, the backplate with its door and cocks)
        loft("firebox", "copper", [[0.18, 0.43, 0.46, 1.7], [0.3, 0.45, 0.42, 1.76], [b0 - .02, 0.45, 0.42, 1.76]], [0.03, 0.3], seg=1, corner=5), box("fireDoor", "black", [0.03, 0.3, 0.36], [0.17, 1.0, 0]), lathe("fireKnob", "brass", [[0.02, 0], [0.025, 0.05], [0, 0.06]], [0.155, 1.0, 0.1, 0, 0, 90], sides=8), rod("cock", "brass", 0.018, [0.18, 0, 0.3], [0.08, 0, 0.3], 6, at=[[0, y, 0] for y in (1.2, 1.32, 1.44)]), rod("regulator", "iron", 0.014, [0.2, 1.52, 0], [0.04, 1.52, 0], 6), rod("regulatorArm", "iron", 0.014, [0.05, 1.42, -0.12], [0.05, 1.62, 0.12], 6), rod("gaugeTube", "iron", 0.018, [1.2, by + .1, -br - .03], [1.2, by + 0.95, -br - .03], 6), box("gaugeFoot", "iron", [0.06, 0.05, 0.1], [1.2, by + .12, -br + .02]),
        # (the frame: two bars along, cranked down at the back, the buffer beam with its leather buffers, the footplate)
        sweep("frame", "yellow", [[3.25, 0.84, 0.5], [0.72, 0.84, 0.5], [0.5, 0.78, 0.5], [-0.42, 0.72, 0.5]], None, section=[0.05, 0.1], up=[0, 1, 0], seg=2, mirror="z"), box("bufferBeam", "yellow", [0.1, 0.16, 1.5], [3.28, 0.84, 0]), tube("buffer", "leather", [[0.12, 0], [0.13, 0.14], [0.1, 0.2], [0, 0.21]], 3.32, 0.84, 0.5, sides=12, mirror="z"), box("bufferFoot", "iron", [0.3, 0.05, 0.05], [3.15, 0.95, 0.5], mirror="z"), box("saddle", "yellow", [0.1, 0.16, 1.02], [[1.3, 0.87, 0], [2.75, 0.87, 0]]),
        box("footplate", "planks", [0.72, 0.05, 1.3], [-0.16, 0.72, 0]), rod("railPost", "iron", 0.014, [0, 0.72, 0.62], [0, 1.5, 0.62], 6, at=[[-0.48, 0, 0], [0.14, 0, 0]], mirror="z"), rod("railTop", "iron", 0.014, [-0.48, 1.5, 0.62], [0.14, 1.5, 0.62], 6, mirror="z"),
        *[box(f"hornplate{k}", "iron", [0.16, 0.34, 0.03], [x, 0.72, 0.53], mirror="z") for k, x in enumerate((fx, bx))], rod("pedestal", "iron", 0.03, [bx, r, 0.53], [bx, 0.8, 0.53], 8, mirror="z"), *[sweep(f"spring{k}", "iron", [[x - .32, 0.98, 0.58], [x, 0.93, 0.58], [x + .32, 0.98, 0.58]], None, section=[0.05, 0.05], up=[0, 0, 1], seg=2, mirror="z") for k, x in enumerate((fx, bx))], *[box(f"springPin{k}", "iron", [0.03, 0.2, 0.09], [[x + d, 0.92, 0.56] for d in (-.3, .3)], mirror="z") for k, x in enumerate((fx, bx))],
        *wheel("driver", fx, R, 12), *wheel("carrier", bx, r, 10),
        # (the cylinders on their plates at the firebox's corners, piston rods, crossheads in their bars, connecting rods to the pins)
        *[lathe(id_, m, prof, [*at(d), 0, 0, -125], sides=18, mirror="z") for id_, m, d, prof in (("cylinder", "iron", 0.02, [[0.13, 0], [0.13, 0.52], [0, 0.52]]), ("cylinderCap", "brass", 0.0, [[0, 0], [0.155, 0], [0.155, 0.035], [0.13, 0.035]]), ("cylinderHead", "brass", 0.52, [[0.155, 0], [0.155, 0.035], [0.05, 0.04], [0.05, 0.08], [0, 0.08]]))], box("valveChest", "iron", [0.4, 0.12, 0.2], [*[v + o for v, o in zip(at(0.27), (0.1, 0.15, 0))], 0, 0, -35], mirror="z"),
        plate("cylinderPlate", "iron", [[0.5, 1.3], [1.05, 1.1], [1.28, 1.62], [0.66, 2.1]], 0.03, [0, 0, 0.6], mirror="z"), box("plateArm", "iron", [0.5, 0.06, 0.2], [0.72, 1.42, 0.52], mirror="z"), box("cylinderFoot", "iron", [0.3, 0.16, 0.24], [*at(0.28, zc - .14), 0, 0, -35], mirror="z"),
        rod("pistonRod", "steel", 0.02, at(0.5), at(1.0), 8, mirror="z"), box("guideBar", "steel", [0.56, 0.025, 0.05], [[*[v + o for v, o in zip(at(0.86), (s * 0.055 * math.sin(a), s * 0.055 * math.cos(a), 0))], 0, 0, -35] for s in (1, -1)], mirror="z"), box("guideStay", "iron", [0.05, 0.2, 0.36], [*at(1.13, zc - .14), 0, 0, -35], mirror="z"), rod("guideArm", "iron", 0.022, at(1.13, 0.56), [1.52, 0.86, 0.5], 6, mirror="z"), box("crosshead", "brass", [0.12, 0.09, 0.07], [*at(1.0), 0, 0, -35], mirror="z"),
        rod("connectingRod", "steel", 0.024, at(1.0), pin, 8, mirror="z"), rod("crankPin", "steel", 0.03, [pin[0], pin[1], gw + .02], [pin[0], pin[1], zc + .04], 10, mirror="z"), plate("crankBoss", "iron", [[-.08, -.08], [.08, -.08], [.06, .3], [-.06, .3]], 0.05, [pin[0], pin[1], gw + .07, 0, 0, -35], mirror="z"),
        # THE TENDER: four wheels under a timber frame, the water butt across its back on chocks, the coke in front of it
        box("tFrame", "yellow", [2.1, 0.14, 0.09], [T, 0.86, 0.56], mirror="z"), box("tCross", "yellow", [0.1, 0.14, 1.2], [[T + 1.0, 0.86, 0], [T - 1.0, 0.86, 0]]), box("tFloor", "planks", [2.1, 0.05, 1.24], [T, 0.95, 0]), *wheel("tenderF", T + .62, tr, 10), *wheel("tenderR", T - .62, tr, 10), box("axleGuard", "iron", [0.14, 0.5, 0.04], [[T + .62, 0.62, 0.6], [T - .62, 0.62, 0.6]], mirror="z"),
        box("tSide", "yellow", [1.0, 0.42, 0.04], [T + .5, 1.18, 0.6], mirror="z"), box("tFront", "yellow", [0.04, 0.3, 1.2], [T + .98, 1.12, 0]), box("tBack", "yellow", [0.04, 0.42, 1.2], [T + .02, 1.18, 0]), loft("coke", "coke", [[T + .04, 0.52, 0.96, 1.34, 0.4], [T + .3, 0.56, 0.96, 1.46, 0.36], [T + .7, 0.56, 0.96, 1.4, 0.34], [T + .96, 0.52, 0.96, 1.22, 0.42]], [0.02, 0.1], seg=3),
        lathe("butt", "staves", [[0, -.62], [0.33, -.62], [0.385, -.3], [0.4, 0], [0.385, .3], [0.33, .62], [0, .62]], [T - .52, 1.4, 0, 0, 90, 0], sides=20), lathe("hoop", "iron", [[0.352, -.02], [0.36, -.02], [0.36, .02], [0.352, .02]], [[T - .52, 1.4, z, 0, 90, 0] for z in (-.54, .54)], caps=False, double=True, sides=20), lathe("hoopIn", "iron", [[0.39, -.02], [0.4, -.02], [0.4, .02], [0.39, .02]], [[T - .52, 1.4, z, 0, 90, 0] for z in (-.22, .22)], caps=False, sides=20), lathe("bung", "staves", [[0.1, 0], [0.1, 0.08], [0, 0.08]], [T - .52, 1.78, 0], sides=12), box("chock", "yellow", [0.16, 0.14, 0.9], [[T - .78, 1.03, 0], [T - .26, 1.03, 0]]),
        sweep("feedPipe", "copper", [[T - .3, 1.02, -0.3], [T + .2, 0.72, -0.3], [-0.7, 0.62, -0.3], [0.3, 0.6, -0.3]], 0.022, sides=6), rod("drawbar", "iron", 0.03, [T + 1.0, 0.82, 0], [0.3, 0.74, 0], 8),
    ]
    return item("Early locomotive", "vehicle", "a steam locomotive of the Rocket type with its tender, as it ran in the trials at Rainhill in 1829 and opened the railway age: about 6.8 m together, 4.5 m to the chimney's crown -- the yellow boiler with its brass bands (the first with many tubes), the copper-jacketed firebox behind, the tall white chimney; two cylinders high at the back, aslant, driving the big front wheels direct, all wheels of wood with iron tyres; the open footplate; the tender carrying coke and a water butt on four small wheels",
        {"yellow": "#d8a62c", "white": "plastic-white", "black": "#1b1b1c", "iron": "#2b2a29", "steel": "steel", "brass": "brass", "copper": "#b0683c", "planks": "planks", "leather": "leather-dark", "coke": "#232326", "staves": "oak"}, parts, era="1829-1840", region="England")


# ---- THE DRAISINES --------------------------------------------------------------------------------------------------
def hand_car():
    # THE PUMP TROLLEY (a rail draisine, a handcar), 1850s-: four wheels of 50 cm under a plank deck 1.9 x 1.5 m, the A-frame with the
    # walking beam, the crank and its big gear on the axle; two or four people pump it along at 15 km/h
    r, wb, gw, dk = 0.25, 1.1, G / 2 + 0.05, 0.62
    beam = 1.62
    parts = [
        *[p for k, x in enumerate((wb / 2, -wb / 2)) for p in (lathe(f"wheel{k}", "iron", [[0, -0.05], [r + .025, -0.05], [r + .025, -0.03], [r, -0.02], [r, 0.05], [r * .84, 0.05], [r * .8, 0.02], [r * .3, 0.03], [r * .26, 0.06], [0, 0.06]], [x, r, gw, 0, 90, 0], sides=26, mirror="z"), rod(f"axle{k}", "steel", 0.025, [x, r, -gw], [x, r, gw], 8), box(f"bearing{k}", "iron", [0.13, 0.24, 0.07], [x, r + .08, 0.58], mirror="z"))],
        box("sill", "paint", [1.9, 0.14, 0.1], [0, dk - .12, 0.58], mirror="z"), box("sillMid", "paint", [1.9, 0.14, 0.08], [0, dk - .12, 0.17], mirror="z"), box("crossBeam", "paint", [0.1, 0.14, 1.26], [[0.9, dk - .12, 0], [-0.9, dk - .12, 0]]), *[box(f"deck{k}", "planks", [0.178, 0.04, 1.5], [-0.855 + .19 * k, dk - .03, 0]) for k in range(10) if k not in (4, 5)], box("deckMid", "planks", [0.372, 0.04, 0.55], [0, dk - .03, 0.475], mirror="z"),
        # (the A-frame and the walking beam with a bar at each end, one up, one down)
        rod("leg", "paint", 0.035, [0.34, dk - .05, 0.17], [0.03, beam, 0.13], 8, mirror="z"), rod("legB", "paint", 0.035, [-0.34, dk - .05, 0.17], [-0.03, beam, 0.13], 8, mirror="z"), rod("brace", "iron", 0.014, [0.2, 1.06, 0.15], [-0.2, 1.06, 0.15], 6, mirror="z"), rod("pivot", "steel", 0.028, [0, beam, -.19], [0, beam, .19], 10),
        sweep("beam", "paint", [[1.02, beam - .3, 0], [0.5, beam - .09, 0], [0, beam + .03, 0], [-0.5, beam + .19, 0], [-1.02, beam + .3, 0]], None, section=[0.1, 0.05], up=[0, 0, 1], seg=3), rod("handle", "ash", 0.02, [0, 0, -.55], [0, 0, .55], 8, at=[[1.02, beam - .3, 0], [-1.02, beam + .3, 0]]), box("handleSocket", "iron", [0.08, 0.1, 0.12], [[1.0, beam - .3, 0], [-1.0, beam + .3, 0]]),
        # (the drive: the rod from the beam to the crank on its shaft, the big gear to the small one on the axle; the brake's pedal)
        rod("pitman", "iron", 0.018, [-0.3, beam + .11, 0.0], [-0.1, 0.55, 0.0], 8), rod("crankPin", "steel", 0.018, [-0.1, 0.55, -.05], [-0.1, 0.55, .07], 8), box("crank", "iron", [0.16, 0.05, 0.03], [-0.04, 0.52, 0.065, 0, 0, -28]), rod("shaft", "steel", 0.022, [0.02, 0.48, -.18], [0.02, 0.48, .2], 8), box("shaftBearing", "iron", [0.1, 0.12, 0.05], [0.02, 0.48, 0.17], mirror="z"),
        lathe("gear", "iron", [[0.15, -.02], [0.2, -.02], [0.2, .02], [0.15, .02], [0.15, -.02]], [0.02, 0.48, -0.1, 0, 90, 0], caps=False, sides=28), box("gearSpoke", "iron", [0.3, 0.03, 0.02], [[0.02, 0.48, -0.1, 0, 0, q] for q in (0, 60, 120)]), box("gearTooth", "iron", [0.02, 0.014, 0.036], [0.02, 0.48, -0.1], around={"n": 28, "r": 0.205, "plane": "xy"}), lathe("idlerGear", "iron", [[0, -.02], [0.165, -.02], [0.165, .02], [0, .02]], [0.3, 0.33, -0.1, 0, 90, 0], sides=20), rod("idlerShaft", "steel", 0.018, [0.3, 0.33, -.2], [0.3, 0.33, .2], 8), box("idlerHanger", "iron", [0.05, 0.2, 0.03], [0.3, 0.42, 0.17], mirror="z"), lathe("pinion", "iron", [[0, -.02], [0.1, -.02], [0.1, .02], [0, .02]], [wb / 2, r, -0.1, 0, 90, 0], sides=16),
        rod("brake", "iron", 0.014, [-0.42, 0.45, 0.4], [-0.5, 0.76, 0.4], 6), box("brakePedal", "iron", [0.13, 0.02, 0.09], [-0.5, 0.765, 0.4]), box("brakeBlock", "ash", [0.06, 0.16, 0.08], [-wb / 2 + r + .05, 0.3, gw - .02], mirror="z"), rod("brakeBar", "iron", 0.016, [-0.25, 0.4, -gw], [-0.25, 0.4, gw], 6), rod("brakeLink", "iron", 0.012, [-0.42, 0.46, 0.4], [-0.25, 0.4, 0.4], 6),
        box("toolbox", "paint", [0.3, 0.2, 0.4], [0.72, dk + .09, 0.5]), rod("crowbar", "iron", 0.014, [-0.85, dk + .005, -0.62], [0.55, dk + .005, -0.62], 6), rod("signalStaff", "ash", 0.012, [0.84, dk - .03, -0.66], [0.84, dk + 0.9, -0.66], 6), box("signalFlag", "flag", [0.3, 0.24, 0.008], [0.69, dk + .77, -0.66]),
    ]
    return item("Rail draisine", "vehicle", "a pump trolley (a handcar, a rail draisine), 1850s-1930s, on which the gangs who kept the line rode to their work: a plank deck on four flanged wheels, 1.9 m long, the walking beam on its A-frame with a bar at each end -- two and two, they push it down in turns -- a rod from it to the crank and the gears on the axle; a foot brake, the tool box, crowbar and red flag",
        {"paint": {"pick": ["#8a2a20", "paint-green", "paint-yellow"]}, "iron": "#2f2d2b", "steel": "steel", "planks": "planks", "ash": "ash", "flag": "paint-red"}, parts, era="1850-1940", markers=[{"role": "stand", "at": [s * 0.8, dk, 0], "data": {"face": 180 if s > 0 else 0}} for s in (1, -1)])


def running_machine():
    # THE RUNNING MACHINE of 1817 (Laufmaschine, draisine, velocipede, in England the hobby horse or dandy horse), Mannheim: two
    # wheels in line under a beam of ash, no pedals; one sat astride, leaned on the rest and struck out with the feet. ~22 kg
    r, xf, xr = 0.345, 0.56, -0.55
    w = lambda id_, x: [lathe(id_ + "Tyre", "iron", [[r - .006, -.016], [r, -.016], [r, .016], [r - .006, .016], [r - .006, -.016]], [x, r, 0, 0, 90, 0], caps=False, sides=36), lathe(id_ + "Felloe", "wood", [[r - .05, -.015], [r - .005, -.015], [r - .005, .015], [r - .05, .015], [r - .05, -.015]], [x, r, 0, 0, 90, 0], caps=False, sides=36), rod(id_ + "Spoke", "wood", .011, [0.02, 0, 0], [r - .045, 0, 0], 6, at=[x, r, 0], around={"n": 8, "r": 0, "plane": "xy"}, r0=.013, r1=.009), lathe(id_ + "Nave", "wood", [[0, -.055], [.026, -.055], [.036, 0], [.026, .055], [0, .055]], [x, r, 0, 0, 90, 0], sides=12), rod(id_ + "Axle", "iron", .008, [x, r, -.085], [x, r, .085], 6)]
    parts = [
        *w("rear", xr), sweep("beam", "wood", [[-0.72, 0.755, 0], [-0.4, 0.75, 0], [0.1, 0.735, 0], [0.5, 0.76, 0], [0.66, 0.79, 0]], None, section=[0.05, 0.075], up=[0, 0, 1], seg=3),
        box("fork", "wood", [0.045, 0.44, 0.022], [xr, 0.54, 0.072], mirror="z"), box("forkHead", "wood", [0.07, 0.04, 0.166], [xr, 0.735, 0]), rod("stay", "iron", .007, [xr, 0.36, 0.084], [-0.28, 0.745, 0.03], 6, mirror="z"),
        # (the saddle on its iron props, the padded rest for the forearms)
        sphere("saddle", "leather", 0.13, [-0.2, 0.845, 0], stretch=[1.5, .36, .75], sides=14), rod("saddleProp", "iron", .008, [0, 0.755, 0], [0, 0.835, 0], 6, at=[[-0.33, 0, 0], [-0.08, 0, 0]]),
        rod("restPost", "wood", .013, [0.2, 0.75, 0], [0.2, 0.985, 0], 8), sweep("rest", "leather", [[0.12, 1.0, -.27], [0.2, 1.01, -.14], [0.22, 1.01, 0], [0.2, 1.01, .14], [0.12, 1.0, .27]], .026, sides=8),
        # (the steered wheel: turning with its fork under the bow, by the tiller that reaches back to the hands)
        hinge("steering", [xf, 0.4, 0], [*w("front", xf), box("forkF", "wood", [0.045, 0.5, 0.022], [xf, 0.57, 0.072], mirror="z"), box("forkFHead", "wood", [0.16, 0.04, 0.17], [xf, 0.83, 0]), rod("kingpin", "iron", .012, [xf, 0.7, 0], [xf, 0.89, 0], 8), sweep("tiller", "wood", [[xf, 0.87, 0], [0.47, 0.97, 0], [0.36, 1.07, 0]], .012, sides=8), rod("tillerGrip", "wood", .013, [0.36, 1.07, -.17], [0.36, 1.07, .17], 8)], max_=30, by="steer"),
        rod("kickstand", "iron", .008, [-0.44, 0.74, 0.02], [-0.3, 0.0, 0.3], 6), rod("kickstand2", "iron", .008, [-0.44, 0.74, -0.02], [-0.3, 0.0, -0.3], 6), box("valise", "leather", [0.22, 0.1, 0.16], [-0.62, 0.842, 0]),
    ]
    return item("Draisine", "vehicle", "the running machine shown at Mannheim in 1817, the bicycle's forefather, called draisine, velocipede or dandy horse: two wooden wheels in line with iron tyres (27 inches) under a beam of ash, a padded saddle, a rest for the forearms, a tiller that steers the front wheel -- and no pedals: the rider sat astride and struck the ground with the feet, 15 km in an hour; standing here on its props",
        {"wood": {"pick": ["ash", "cherry", "walnut"]}, "iron": "#2f2d2b", "leather": "leather-dark"}, parts, params={"steer": 0}, markers=[{"role": "seat", "at": [-0.2, 0.89, 0], "data": {"face": 0}}], era="1817-1830", region="Germany, France, England")


# ---- WRITTEN --------------------------------------------------------------------------------------------------------
MADE = {"rail/high-speed-power-car": power_car, "rail/high-speed-carriage": high_speed_carriage, "rail/metro-car": metro_car, "rail/early-locomotive": early_locomotive, "rail/rail-draisine": hand_car, "vehicles/draisine": running_machine}


def write_all():
    for name, make in MADE.items(): write("modern/" + name, make(), name.split("/")[0])

GROUPS = {"rail": "railway", "vehicles": "vehicles"}
