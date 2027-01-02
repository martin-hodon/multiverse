"""MORE OF THE ROAD'S MOTORS (2027-01-01; docs/modern.md): what stands beside the hatchback, the lorry and the van of
vehicles.py -- an estate car, an SUV and a pickup (the same car_parts from their own specs: higher, `up`), the long-nosed
articulated truck and its trailer, the motor fire engine and the ambulance, a motor car of the 1910s -- and the battle tank; a coupe
and a cabriolet, the police car, the touring caravan. The frame is the vehicles' (kit.py: the ground under its middle, +x its front, +z its right).

Components written here: `artillery-wheel`, the wooden-spoked pneumatic wheel of the first motor cars."""
import math
from kit import item, box, rod, lathe, loft, sphere, ring, sweep, plate, use, write, hinge, loft_z, cr_at, region, piece, cut, tube, body_arches, arches, pan, arch_gap, runs
from vehicles import W, car_parts, car_seats, wheels, lorry_cab, van, screen_slab, a_pillar, CAR_MATS, BODY_R, SALOON
from rail import on_loft
from street import text3

PAINTS = ["paint-white", "paint-silver", "paint-black", "paint-grey", "paint-navy", "paint-red", "#4a5348"]


# ---- ESTATE, SUV, PICKUP: car_parts from three more specs -----------------------------------------------------------
ESTATE = dict(L=4.75, xf=1.42, xr=-1.43, r=0.32, track=1.56,
    body=[[-2.375, .82, .40, 1.0, .76], [-2.3, .88, .30, 1.04, .82], [-1.8, .9, .25, 1.05, .83], [-0.5, .905, .22, 1.02, .83],
          [0.95, .9, .23, .975, .83], [1.75, .885, .25, .91, .8], [2.22, .84, .28, .85, .74], [2.375, .77, .33, .79, .64]],
    glass=[[-2.3, .69, .9, 1.04, .61], [-2.2, .72, .9, 1.22, .61], [-2.0, .735, .9, 1.39, .615], [-1.4, .75, .9, 1.45, .63],
           [-0.15, .76, .9, 1.47, .635], [0.35, .775, .9, 1.31, .67], [0.95, .8, .9, .97, .745]],
    ws=-0.05, wins=[(-0.55, 0.0), (-1.12, -0.66), (-1.92, -1.26)], rs=(-2.02, -2.29),
    doors=[dict(body=[(-0.55, 0.98)], glass=(-0.55, 0.95), handle=0.5), dict(body=[(-1.02, -0.66), (-1.2, -1.02, 0.76)], glass=(-1.12, -0.66), handle=-0.95)],
    seats=dict(front=-0.25, rear=-1.12, dash=0.52, boot=-1.45), gate=dict(x=-2.24, y=0.52, hinge=-2.01, roof=True))
SUV = dict(L=4.65, xf=1.38, xr=-1.34, r=0.36, track=1.62, w=0.235, up=0.16,
    body=[[-2.325, .84, .50, 1.15, .78], [-2.27, .91, .40, 1.19, .84], [-1.8, .935, .35, 1.2, .86], [-0.5, .94, .33, 1.17, .865],
          [0.9, .935, .34, 1.15, .86], [1.65, .925, .36, 1.14, .85], [2.15, .89, .4, 1.1, .8], [2.325, .83, .47, 1.03, .74]],
    glass=[[-2.25, .72, 1.06, 1.2, .64], [-2.14, .75, 1.06, 1.42, .645], [-1.94, .77, 1.06, 1.59, .65], [-1.3, .785, 1.06, 1.66, .665],
           [-0.15, .79, 1.06, 1.68, .67], [0.35, .81, 1.06, 1.5, .71], [0.95, .84, 1.06, 1.13, .785]],
    ws=-0.05, wins=[(-0.55, 0.0), (-1.24, -0.66), (-1.9, -1.4)], rs=(-1.96, -2.24),
    doors=[dict(body=[(-0.55, 0.92)], glass=(-0.55, 0.92), handle=0.5), dict(body=[(-0.9, -0.66), (-1.24, -0.9, 0.9)], glass=(-1.24, -0.66), handle=-1.05)],
    seats=dict(front=-0.25, rear=-1.12, dash=0.47, boot=-1.45), gate=dict(x=-2.19, y=0.68, hinge=-1.95, roof=True))
BED = dict(x0=-2.6, x1=-1.1, z=0.74, floor=0.74, top=1.27)   # (the pickup's load bed: its inside)
PICKUP = dict(L=5.3, xf=1.62, xr=-1.6, r=0.38, track=1.57, w=0.255, up=0.26, gate=None, caps=[False, True],
    body=[[-2.65, .89, .58, 1.27, .87], [-2.55, .9, .55, 1.27, .88], [-1.8, .925, .5, 1.27, .9], [-0.5, .93, .47, 1.26, .87],
          [1.1, .925, .48, 1.24, .86], [1.9, .91, .5, 1.24, .85], [2.48, .89, .54, 1.2, .82], [2.65, .84, .6, 1.13, .76]],
    glass=[[-1.03, .76, 1.16, 1.27, .71], [-0.98, .765, 1.16, 1.62, .68], [-0.86, .77, 1.16, 1.77, .66], [-0.05, .785, 1.16, 1.81, .66],
           [0.45, .8, 1.16, 1.62, .69], [1.12, .84, 1.16, 1.23, .78]],
    ws=0.05, wins=[(-0.05, 0.1), (-0.82, -0.16)],
    doors=[dict(body=[(-0.05, 1.08)], glass=(-0.05, 1.08), handle=0.12), dict(body=[(-0.93, -0.16)], glass=(-0.82, -0.16), handle=-0.8)],
    seats=dict(front=0.25, rear=-0.55, dash=0.85), bed=[region(-9, BED["x1"], 1.0, 9, "both", all=True, z=[0, BED["z"]])])


# (the two-door cars: a lower, longer-doored body; the cabriolet is the coupe without its roof, its waist level to the folded hood)
COUPE = dict(L=4.6, xf=1.42, xr=-1.36, r=0.335, track=1.58, w=0.245,
    body=[[-2.3, .80, .42, .98, .72], [-2.22, .87, .32, 1.02, .78], [-1.75, .92, .24, 1.03, .82], [-1.2, .92, .21, 1.0, .83], [-0.3, .905, .2, .97, .83],
          [0.95, .905, .21, .935, .83], [1.7, .89, .23, .87, .8], [2.14, .84, .26, .8, .73], [2.3, .76, .32, .74, .62]],
    glass=[[-2.02, .6, .88, 1.03, .56], [-1.6, .67, .88, 1.17, .57], [-1.0, .72, .88, 1.32, .585], [-0.3, .74, .88, 1.37, .6], [0.0, .75, .88, 1.345, .615], [0.4, .77, .88, 1.22, .66], [1.05, .8, .88, .93, .745]],
    ws=-0.1, wins=[(-0.64, -0.06), (-1.2, -0.74)], rs=(-1.02, -1.92),
    doors=[dict(body=[(-0.62, 1.0)], glass=(-0.64, 0.98), handle=-0.42)],
    seats=dict(front=-0.3, rear=-1.02, dash=0.5, boot=-1.45, back=0.36), gate=dict(x=-1.97, y=0.72, hinge=-1.97, roof=False))


def roof_rails(S, x0, x1):
    """two bars along the roof on their feet"""
    y, z = lambda x: cr_at(S["glass"], x)[2], cr_at(S["glass"], -0.6)[3] - 0.06
    xs = [x0 + (x1 - x0) * k / 6 for k in range(7)]
    return [sweep("roofRail", "rail", [[x, y(x) + 0.065, z] for x in xs], 0.014, sides=6, mirror="z"),
            *[rod(f"railFoot{k}", "rail", 0.016, [x, y(x) - 0.02, z], [x, y(x) + 0.065, z], 6, mirror="z") for k, x in enumerate((xs[0], (x0 + x1) / 2, xs[-1]))]]


def car_item(name, about, S, more, params, era, **mats):
    return item(name, "vehicle", about + " -- its paint drawn by the seed", {"paint": {"pick": PAINTS}, **CAR_MATS, **mats}, [*car_parts(S), *more],
                params={**params, "open": 0, "steer": 0}, markers=car_seats(S), era=era)


def estate():
    return car_item("Estate car", "an estate car (a station wagon) of the 2010s-20s, 4.75 x 1.81 x 1.52 m, wheelbase 2.85 m: the saloon's front and doors, the roof carried on level to the tail over a third side window and the long boot, rails on it, an upright tailgate hinged at the roof (open) with its screen and wiper",
                    ESTATE, roof_rails(ESTATE, -1.85, -0.25), {"hatch": 1}, "1990-2030", rail="aluminium")


def suv():
    S = SUV; tail, nose = -S["L"] / 2, S["L"] / 2
    return car_item("SUV", "a sport utility vehicle of the 2010s-20s, 4.65 x 1.88 x 1.75 m, wheelbase 2.72 m: a car's body set high over big wheels, a tall blunt bonnet, black cladding round the arches and along the sills, skid plates under bumper and tail, rails on the roof, the tailgate hinged at the roof",
                    S, [*roof_rails(S, -1.85, -0.25),
                        box("cladding", "trim", [1.7, 0.16, 0.05], [0.02, 0.45, loft_z(S["body"], BODY_R, 0, 0.45) - 0.005], mirror="z"),
                        box("skidF", "rail", [0.16, 0.05, 1.0], [nose - 0.06, 0.46, 0, 0, 0, 20]), box("skidR", "rail", [0.14, 0.05, 1.0], [tail + 0.05, 0.46, 0, 0, 0, -20])], {"hatch": 1}, "1995-2030", rail="aluminium")


def coupe():
    S = COUPE
    return car_item("Coupe", "a two-door coupe of the 2010s-20s, 4.6 x 1.84 x 1.37 m, wheelbase 2.78 m: long doors, a low windscreen laid well back and a roof falling in one line over the two small rear seats to a short boot deck, broad tyres, a lip on the boot, two exhausts",
                    S, [box("bootLip", "paint", [0.1, 0.02, 1.2], [-2.17, 1.035, 0, 0, 0, -8]), *exhausts(S)], {"hatch": 0}, "1990-2030")


def exhausts(S):
    return [rod("exhaust", "chrome", 0.045, [-S["L"] / 2 - 0.05, 0.34, 0.5], [-S["L"] / 2 + 0.2, 0.34, 0.5], 12, mirror="z")]


def cabriolet():
    # THE COUPE OPENED: no roof, no glass but the windscreen in its frame; behind the rear seats the hood lies folded under its cover
    S = {**COUPE, "gate": {**COUPE["gate"]}}
    g, xa = S["glass"], S["glass"][-1][0] - 0.01
    gone = {"glass", "roof", "headliner", "rearScreen", "screenSeal", "aPillar"}
    parts = [p for p in car_parts(S) if p["id"] not in gone]
    for p in parts:
        if p["id"] == "door0": p["parts"] = [q for q in p["parts"] if q["id"] != "pane"]   # (its window wound down)
    x0 = 0.1                                               # (the windscreen's head)
    hx, hy, hz = cr_at(g, x0)[2], cr_at(S["body"], -1.5)[2], cr_at(g, x0)[3]
    parts += [a_pillar("aPillar", "paint", g, x0, xa), screen_slab("windscreen", "glazing", g, x0, xa, 2 * hz - 0.05), rod("screenHead", "paint", 0.03, [x0, hx - 0.01, -hz + 0.02], [x0, hx - 0.01, hz - 0.02], 8), box("rearMirror", "trim", [0.03, 0.06, 0.22], [x0 + 0.06, hx - 0.07, 0]),
              loft("hoodFolded", "cloth", [[-1.95, .66, hy - 0.05, hy + 0.03, .6], [-1.8, .71, hy - 0.05, hy + 0.1, .64], [-1.45, .73, hy - 0.05, hy + 0.13, .66], [-1.3, .72, hy - 0.08, hy + 0.06, .66]], [0.02, 0.05], seg=2),
              *exhausts(S)]
    return item("Cabriolet", "vehicle", "a cabriolet of the 2010s-20s, the two-door coupe without its roof, 4.6 x 1.84 x 1.25 m to its windscreen's head: four seats open to the sky, the raked windscreen in its strong frame, the side windows wound down, the cloth hood folded on the deck behind the rear seats -- its paint drawn by the seed",
        {"paint": {"pick": ["paint-red", "paint-white", "paint-navy", "paint-silver", "#1f4a3a", "paint-black"]}, **CAR_MATS, "cloth": {"pick": ["#26262a", "#5a2a26", "#4a4034"]}}, parts, params={"hatch": 0, "open": 0, "steer": 0}, markers=car_seats(S), era="1990-2030")


def pickup():
    S, B = PICKUP, BED; tail = -S["L"] / 2
    xm, lx, hy = (B["x0"] + B["x1"]) / 2, B["x1"] - B["x0"], B["top"] - B["floor"]
    wx, wr = S["xr"], S["r"] + 0.09   # (the wheel boxes standing in the bed)
    bed = [
        box("bedFloor", "liner", [lx + 0.05, 0.04, 2 * B["z"] + 0.04], [xm, B["floor"] - 0.02, 0]),
        box("bedRib", "liner", [lx, 0.015, 0.05], [xm, B["floor"] + 0.006, 0], along={"n": 9, "from": [0, 0, -0.6], "to": [0, 0, 0.6]}),
        box("bedSide", "liner", [lx + 0.05, hy, 0.03], [xm, B["floor"] + hy / 2 - 0.01, B["z"]], mirror="z"),
        box("bedHead", "paint", [0.04, hy + 0.04, 2 * B["z"] + 0.1], [B["x1"] + 0.01, B["floor"] + hy / 2 + 0.01, 0]),
        box("wheelBox", "liner", [2 * wr, 2 * wr - B["floor"] + 0.04, 0.2], [wx, (2 * wr + B["floor"]) / 2 - 0.01, B["z"] - 0.1], mirror="z"),
        sweep("bedRail", "trim", [[x, cr_at(S["body"], x)[2] + 0.005, 0.82] for x in (-2.62, -2.2, -1.8, -1.4, -1.06)], None, section=[0.1, 0.02], up=[0, 1, 0], mirror="z"),
        # (the tail: a lamp in each corner, the gate between them hinged along its foot, the step bumper)
        box("tailPost", "paint", [0.06, hy + 0.06, 0.16], [tail + 0.01, B["floor"] + hy / 2, 0.79], mirror="z"),
        box("tail", "lamp-red", [0.03, 0.3, 0.12], [tail - 0.02, 1.08, 0.8], mirror="z"), box("reverse", "lamp", [0.03, 0.08, 0.12], [tail - 0.02, 0.87, 0.8], mirror="z"),
        box("tailSill", "paint", [0.06, 0.16, 1.74], [tail + 0.01, 0.66, 0]),
        hinge("gate", [tail, B["floor"] + 0.01, 0], [
            box("skin", "paint", [0.05, hy - 0.02, 1.41], [tail, B["floor"] + hy / 2 + 0.005, 0]), box("press", "paint", [0.012, 0.2, 1.1], [tail - 0.028, 0.95, 0]),
            box("handle", "trim", [0.02, 0.07, 0.24], [tail - 0.035, 1.15, 0]), box("lining", "liner", [0.012, hy - 0.1, 1.3], [tail + 0.028, B["floor"] + hy / 2, 0])], axis=(0, 0, 1), max_=88),
        box("bumperR", "chrome", [0.2, 0.17, 1.72], [tail - 0.06, 0.5, 0]), box("bumperStep", "trim", [0.16, 0.015, 0.9], [tail - 0.07, 0.59, 0]), box("plateR", "plate", [0.01, 0.11, 0.52], [tail - 0.165, 0.5, 0]),
        box("rearWin", "glass", [0.03, 0.3, 1.1], [B["x1"] + 0.085, 1.48, 0, 0, 0, -8]),
        box("grilleHi", "trim", [0.03, 0.15, 1.0], [-tail + 0.004, 1.02, 0]), box("grilleEdge", "chrome", [0.03, 0.025, 1.04], [[-tail + 0.008, y, 0] for y in (1.1, 1.02, 0.94)]),
        # (the ladder frame, seen under the bed; the side steps)
        box("rail", "under", [4.6, 0.12, 0.07], [-0.1, 0.5, 0.42], mirror="z"), rod("axleR", "under", 0.05, [wx, S["r"], -0.7], [wx, S["r"], 0.7], 8), sphere("differential", "under", 0.15, [wx, S["r"], 0], sides=10),
        rod("step", "trim", 0.045, [-0.95, 0.42, 0.9], [1.05, 0.42, 0.9], 8, mirror="z"), box("stepArm", "trim", [0.05, 0.05, 0.5], [[x, 0.47, 0.68] for x in (-0.8, 0.05, 0.9)], mirror="z"),
    ]
    return car_item("Pickup", "a double-cab pickup of the 2010s-20s, 5.3 x 1.86 x 1.82 m, wheelbase 3.22 m: the four-door cab and a tall bonnet on a ladder frame, behind it the open load bed (1.5 m long) with its ribbed liner, wheel boxes and rails, the tailgate hinged at its foot (open: let down), a chrome step bumper, side steps, big tyres", S, bed, {"hatch": 0}, "1990-2030", liner="#2a2b2d")


# ---- A MOTOR CAR OF THE 1910s ---------------------------------------------------------------------------------------
def artillery_wheel():
    return item("Artillery wheel", "components", "the wheel of the first motor cars: twelve wooden spokes from a bolted steel hub to a wooden felloe, a narrow high-pressure tyre on its clincher rim, a brass hub cap -- the axle along z, the outside face at +z",
        {"tyre": "rubber", "awood": "#1b1b1c", "arim": "#1b1b1c", "ahub": "steel", "acap": "brass"}, [
            ring("tyre", "tyre", "r - t", "t", [0, 0, 0, 0, 90, 0], sides=8),
            lathe("felloe", "arim", [["r - t * 2.9", "-t * 0.7"], ["r - t * 1.6", "-t * 0.85"], ["r - t * 1.6", "t * 0.85"], ["r - t * 2.9", "t * 0.7"], ["r - t * 2.9", "-t * 0.7"]], [0, 0, 0, 0, 90, 0], caps=False, sides=28),
            rod("spoke", "awood", 0.018, ["hr * 0.7", 0, 0], ["r - t * 2.5", 0, 0], 6, r0=0.02, r1=0.014, around={"n": "n", "r": 0, "plane": "xy"}),
            lathe("hub", "ahub", [[0, -0.08], ["hr", -0.05], ["hr", 0.035], ["hr * 0.5", 0.04], ["hr * 0.5", 0.07], [0, 0.07]], [0, 0, 0, 0, 90, 0], sides=14),
            lathe("cap", "acap", [["hr * 0.48", 0.06], ["hr * 0.44", 0.1], [0, 0.11]], [0, 0, 0, 0, 90, 0], sides=12),
        ], params={"r": 0.38, "t": 0.045, "n": 12, "hr": 0.075}, era="1900-1930")


def early_motor_car():
    # THE FORD MODEL T TYPE, a five-seat touring car of about 1914 (1908-1927): 3.4 m long, 1.7 m wide over the wings, 2.05 m to
    # the hood, wheelbase 2.54 m, track 1.42 m, 30-inch wheels. The body is an open tub on the frame, the frame on one
    # crosswise spring over each axle.
    xf, xr, r, tr = 1.2, -1.34, 0.38, 1.42
    tub, TR = [[-1.5, .5, .74, 1.2], [-1.36, .6, .7, 1.27], [-0.7, .62, .68, 1.24], [0.0, .6, .68, 1.2], [0.44, .5, .7, 1.2]], [0.06, 0.02]
    bonnet, HR = [[0.44, .36, .72, 1.19], [1.24, .25, .72, 1.15]], [0.02, 0.13]
    TUB = loft("tub", "paint", tub, TR, seg=3, double=True, bare=["top"])
    zt = lambda x, y: loft_z(tub, TR, x, y)
    rear, front = region(-0.74, -0.26, 0.78), region(-0.06, 0.34, 0.78)   # (the doors: two behind, one in front on the kerb side)
    door = lambda id_, R, **k: hinge(id_, [R["x"][1], 1.0, zt(R["x"][1], 1.0) - 0.005], [piece(TUB, [R], "skin"), rod("handle", "brass", 0.008, [R["x"][0] + 0.04, 1.12, zt(R["x"][0], 1.12) + 0.02], [R["x"][0] + 0.14, 1.12, zt(R["x"][0], 1.12) + 0.025], 6),
                                                     rod("handlePin", "brass", 0.008, [R["x"][0] + 0.05, 1.12, zt(R["x"][0], 1.12) - 0.01], [R["x"][0] + 0.05, 1.12, zt(R["x"][0], 1.12) + 0.022], 6)], max_=75, **k)
    wing = lambda id_, P: sweep(id_, "paint", [[x, y, 0.72] for x, y in P], None, section=[0.014, 0.25], up=[0, 0, 1], seg=3, mirror="z")
    lamp = lambda s: [lathe("lamp", "brass", [[0, -0.1], [0.05, -0.09], [0.1, -0.02], [0.11, 0.05], [0.1, 0.05]], [1.4, 1.02, 0.36, 0, 0, -90], caps=False, double=True, sides=16, mirror="z"), lathe("lens", "lens", [[0.1, 0.035], [0.05, 0.05], [0, 0.055]], [1.4, 1.02, 0.36, 0, 0, -90], sides=16, mirror="z"),
                      rod("lampFork", "iron", 0.014, [1.37, 0.62, 0.34], [1.37, 0.95, 0.36], 6, mirror="z")]
    bow = lambda k, x0, x1, y: sweep(f"bow{k}", "bow", [[x0, 1.22, .62], [(x0 + x1) / 2, (1.22 + y) / 2, .635], [x1, y - .05, .6], [x1, y, .5], [x1, y + .01, 0], [x1, y, -.5], [x1, y - .05, -.6], [(x0 + x1) / 2, (1.22 + y) / 2, -.635], [x0, 1.22, -.62]], 0.014, sides=6)
    shell = [[-.24, .7], [.24, .7], [.255, 1.12], [.2, 1.2], [.08, 1.23], [-.08, 1.23], [-.2, 1.2], [-.255, 1.12]]
    parts = [
        cut(TUB, [{**rear, "side": "both"}, front]), door("rearDoor", rear, mirror="z"), door("frontDoor", front),
        sweep("bead", "paint", [[x, cr_at(tub, x)[2], zt(x, 1.1) + 0.002] for x in (-1.48, -1.36, -1.0, -0.76)], 0.016, sides=6, mirror="z"),
        box("tubFloor", "wood", [1.9, 0.03, 0.96], [-0.5, 0.715, 0]), box("firewall", "wood", [0.035, 0.54, 1.02], [0.46, 0.96, 0]),
        # (the seats: button-backed benches on their boxes, the petrol tank under the front one)
        *[p for k, x in enumerate((-0.28, -1.1)) for p in (box(f"seatBox{k}", "paint", [0.42, 0.24, 1.04], [x, 0.84, 0]), box(f"cushion{k}", "leather", [0.5, 0.15, 1.1], [x + 0.02, 1.02, 0], round=0.04), box(f"back{k}", "leather", [0.14, 0.52, 1.08], [x - 0.27, 1.22, 0, 0, 0, 12], round=0.04),
                                                           box(f"pleat{k}", "paint", [0.008, 0.46, 0.006], [x - 0.2, 1.22, 0, 0, 0, 12], along={"n": 7, "from": [0, 0, -0.42], "to": [0, 0, 0.42]}))],
        use("wheelS", W + "steering-wheel", [0.02, 1.3, -0.27, 0, 0, -42], {"R": 0.2, "tube": 0.014, "col": 0.62}, {"rim": "wood", "hub": "iron", "column": "iron"}),
        rod("lever", "iron", 0.011, [0.12, 0.72, -0.44], [0.0, 1.16, -0.44], 6), box("pedal", "iron", [0.02, 0.07, 0.05], [[0.36, 0.84, z] for z in (-0.36, -0.27, -0.18)]), rod("pedalArm", "iron", 0.008, [0.44, 0.72, 0], [0.36, 0.84, 0], 4, at=[[0, 0, z] for z in (-0.36, -0.27, -0.18)]),
        # (the bonnet with its louvres, the brass radiator, the starting handle under it)
        loft("bonnet", "paint", bonnet, HR, seg=1, corner=4), box("louvre", "paint", [0.03, 0.2, 0.02], [0, 0.94, 0.3], along={"n": 7, "from": [0.64, 0, 0.02], "to": [1.04, 0, -0.032]}, mirror="z"), rod("bonnetHinge", "brass", 0.008, [0.46, 1.19, 0], [1.24, 1.15, 0], 6),
        plate("radiator", "brass", shell, 0.1, [1.3, 0, 0, 90, 0, 0]), box("core", "core", [0.012, 0.4, 0.4], [1.352, 0.93, 0]), box("coreFin", "brass", [0.006, 0.4, 0.005], [1.359, 0.93, 0], along={"n": 11, "from": [0, 0, -0.18], "to": [0, 0, 0.18]}),
        lathe("filler", "brass", [[0.035, 0], [0.035, 0.04], [0.05, 0.045], [0.05, 0.065], [0, 0.07]], [1.3, 1.22, 0], sides=12),
        rod("crank", "iron", 0.012, [1.16, 0.6, 0], [1.46, 0.6, 0], 6), rod("crankArm", "iron", 0.012, [1.46, 0.6, 0], [1.46, 0.44, 0], 6), rod("crankGrip", "iron", 0.016, [1.45, 0.44, 0], [1.56, 0.44, 0], 6),
        *lamp(1), use("sideLamp", W + "carriage-lamp", [0.45, 1.26, 0.53, 0, 0, 0], None, {"lbody": "paint", "lglass": "lens", "lmetal": "brass"}, scale=0.75, mirror="z"),
        box("tailLamp", "lamp-red", [0.05, 0.07, 0.07], [-1.53, 0.95, -0.34]), box("numberPlate", "paint", [0.01, 0.13, 0.36], [-1.51, 0.95, 0]), box("number", "white", [0.006, 0.07, 0.035], [-1.518, 0.95, 0], along={"n": 5, "from": [0, 0, -0.12], "to": [0, 0, 0.12]}),
        sphere("hornBulb", "core", 0.04, [0.3, 1.22, -0.6], sides=8), tube("horn", "brass", [[0.012, 0], [0.014, 0.16], [0.05, 0.26]], 0.32, 1.22, -0.6, sides=10, caps=False, double=True), rod("hornArm", "iron", 0.008, [0.4, 1.18, -0.49], [0.4, 1.22, -0.6], 4),
        # (the windscreen in two panes, the hood on its bows, its strap to the frame; the back curtain and its light)
        rod("screenPost", "brass", 0.013, [0.44, 1.18, 0.5], [0.44, 1.86, 0.5], 6, mirror="z"), rod("screenBar", "brass", 0.011, [0.44, 0, -0.5], [0.44, 0, 0.5], 6, at=[[0, y, 0] for y in (1.22, 1.54, 1.86)]), box("pane", "glazing", [0.008, 0.3, 0.98], [[0.44, 1.38, 0], [0.44, 1.7, 0]]),
        bow(0, -0.72, -0.3, 1.95), bow(1, -0.74, -0.92, 1.95), bow(2, -0.76, -1.46, 1.86), rod("screenStay", "brass", 0.008, [0.44, 1.84, 0.49], [0.98, 1.13, 0.27], 4, mirror="z"),
        loft("hood", "cloth", [[-1.5, .58, 1.77, 1.9, .52], [-0.92, .62, 1.82, 1.98, .55], [-0.3, .62, 1.84, 1.99, .55], [0.5, .58, 1.82, 1.91, .53]], [0.01, 0.1], seg=3, double=True, bare=["bottom"]),
        box("curtain", "cloth", [0.012, 0.62, 1.0], [-1.5, 1.52, 0]), box("curtainLight", "glazing", [0.016, 0.16, 0.4], [-1.5, 1.62, 0]),
        # (the wings and the running boards, a tool box on the left one)
        wing("wingF", [(xf + 0.44, 0.66), (xf + 0.3, 0.8), (xf, 0.865), (xf - 0.3, 0.78), (xf - 0.52, 0.5), (xf - 0.64, 0.36)]), wing("wingR", [(xr + 0.66, 0.36), (xr + 0.54, 0.5), (xr + 0.34, 0.76), (xr, 0.865), (xr - 0.26, 0.8), (xr - 0.42, 0.62)]),
        box("board", "paint", [1.28, 0.03, 0.27], [-0.06, 0.35, 0.72], mirror="z"), box("boardApron", "paint", [1.3, 0.3, 0.012], [-0.06, 0.49, 0.585], mirror="z"), box("boardArm", "iron", [0.04, 0.04, 0.6], [[x, 0.325, 0.5] for x in (-0.5, 0.4)], mirror="z"), rod("boardHanger", "iron", 0.014, [0, 0.33, 0.3], [0, 0.6, 0.3], 6, at=[[x, 0, 0] for x in (-0.5, 0.4)], mirror="z"),
        *[rod(f"wingIron{k}", "iron", 0.012, [x, 0.6, 0.3], [x, 0.852, 0.72], 6, mirror="z") for k, x in enumerate((xf, xr))], box("toolBox", "paint", [0.4, 0.18, 0.2], [0.2, 0.455, -0.71]),
        # (the running gear: the frame, a crosswise spring over each axle, the axles, the engine's pan, the silencer)
        box("frame", "iron", [2.95, 0.08, 0.05], [-0.1, 0.63, 0.3], mirror="z"), box("crossmember", "iron", [0.08, 0.08, 0.64], [[xf, 0.64, 0], [xr, 0.66, 0]]),
        *[sweep(f"spring{k}", "iron", [[x, r + 0.06, -0.52], [x, 0.54, -0.25], [x, 0.6, 0], [x, 0.54, 0.25], [x, r + 0.06, 0.52]], None, section=[0.045, 0.035], up=[1, 0, 0], seg=2) for k, x in enumerate((xf, xr))],
        *[rod(f"shackle{k}", "iron", 0.014, [x, r - 0.01, 0.52], [x, r + 0.08, 0.52], 6, mirror="z") for k, x in enumerate((xf, xr))],
        rod("axleF", "iron", 0.022, [xf, r, -tr / 2], [xf, r, tr / 2], 6), rod("axleR", "iron", 0.035, [xr, r, -tr / 2], [xr, r, tr / 2], 8), sphere("differential", "iron", 0.13, [xr, r, 0], sides=10), rod("torqueTube", "iron", 0.03, [xr, r, 0], [0.35, 0.55, 0], 8),
        loft("pan", "iron", [[0.3, .15, .5, .72], [0.5, .17, .44, .72], [1.1, .15, .46, .72], [1.24, .1, .55, .72]], 0.05, seg=2), tube("silencer", "iron", [[0, 0], [0.06, 0.01], [0.06, 0.5], [0, 0.51]], -0.9, 0.5, 0.2, sides=10), rod("exhaust", "iron", 0.02, [-0.4, 0.5, 0.2], [0.6, 0.6, 0.2], 6),
        *[use(f"wheel{k}", W + "artillery-wheel", [x, r, tr / 2], {"r": r}, {"awood": "paint", "arim": "iron", "acap": "brass"}, mirror="z") for k, x in enumerate((xf, xr))],
    ]
    return item("Early motor car", "vehicle", "a touring car of the Ford Model T type as built about 1914 (1908-1927), the car that put the farm and the factory hand on the road: 3.4 m long, 1.7 m wide, 2 m to its hood, wheelbase 2.54 m -- an open five-seat tub with buttoned leather benches on a light frame, one crosswise spring over each axle, the folding hood up on its bows, a two-pane windscreen, the narrow louvred bonnet behind a brass radiator, brass lamps and bulb horn, the starting handle, flat wings and running boards, 30-inch wheels with wooden spokes, three pedals and the wheel on the left; no door on the driver's side",
        {"paint": {"pick": ["paint-black", "paint-black", "#1c2638", "#4a1c1c", "#223225"]}, "brass": "brass", "iron": "#232325", "leather": "leather-dark", "cloth": "#26241f", "bow": "ash", "wood": "walnut", "core": "#151515", "glazing": "window-glass", "lens": "lamp", "white": "plastic-white"}, parts,
        params={"open": 0}, markers=[{"role": "seat", "at": [x, 1.08, z], "data": {"face": 0}} for x, z in ((-0.26, -0.27), (-0.26, 0.27), (-1.08, -0.27), (-1.08, 0.27))], era="1908-1930")


# ---- THE POLICE CAR -------------------------------------------------------------------------------------------------
def police_car():
    # THE SALOON ON DUTY: white, a band of blue and yellow squares along the doors, POLICE on them and on the bonnet, the blue lamps
    S = {**SALOON, "seats": {**SALOON["seats"], "back": 0.4}}; B = S["body"]
    zb = lambda x, y: loft_z(B, BODY_R, x, y)
    parts = car_parts(S)
    square = lambda k, a, b: box(f"square{k}", "square" if k % 2 else "yellow", [0.008, 0.17, b - a], on_loft(B, BODY_R, (a + b) / 2, y=0.72, off=0.0))
    doors = {p["id"]: p["parts"] for p in parts if p["id"].startswith("door")}
    doors["door0"] += [square(k, -0.535 + 0.3 * k, -0.235 + 0.3 * k) for k in range(5)]
    doors["door1"] += [square(5, -1.0, -0.675)]
    word = lambda id_, h, at, right, up, normal: text3(id_, "ink", "POLICE", h, at, right, up, normal, weight=0.17, depth=0.008)
    bx = 1.45; by, slope = cr_at(B, bx)[2], (cr_at(B, 1.2)[2] - cr_at(B, 1.7)[2]) / 0.5
    parts += [*word("bonnet", 0.17, [bx, by, 0], (0, 0, -1), (-1, slope, 0), (slope, 1, 0)), *word("boot", 0.11, [-2.05, cr_at(B, -2.05)[2], 0], (0, 0, 1), (1, 0, 0), (0, 1, 0)),
              *light_bar("bar", -0.5, 1.475, 0.56), box("grilleLamp", "blue", [0.03, 0.04, 0.12], [S["L"] / 2 + 0.014, 0.7, 0.2], mirror="z"),
              rod("aerial", "trim", 0.005, [-1.0, 1.43, 0.3], [-1.12, 1.95, 0.3], 5)]
    return item("Police car", "vehicle", "a police patrol car of the 2000s-20s on the four-door saloon, 4.7 x 1.8 x 1.6 m: white, a band of blue and yellow squares along its doors, POLICE on the bonnet and the boot, the blue lamp bar across the roof and two blue lamps in the grille, a whip aerial",
        {"paint": "paint-white", **CAR_MATS, "square": "#1d4fa8", "yellow": "paint-yellow", "ink": "#1d3f8a", "blue": BLUE}, parts, params={"hatch": 0, "open": 0, "steer": 0}, markers=car_seats(S), era="1995-2030")


# ---- THE CARAVAN ----------------------------------------------------------------------------------------------------
def caravan():
    # A TOURING CARAVAN (1975-2030): 5 m of body on one axle, 6.3 m with its drawbar, 2.25 m wide, 2.6 m high, ~1300 kg; standing on its
    # corner steadies and the jockey wheel. +x the coupling, the door on the right behind the front seats.
    r, ax, tr = 0.32, -0.45, 2.0
    B, R = [[-2.6, 1.07, .62, 2.36, 1.02], [-2.5, 1.12, .46, 2.52, 1.07], [-2.0, 1.125, .42, 2.58, 1.08], [1.4, 1.125, .42, 2.58, 1.08], [1.85, 1.125, .43, 2.5, 1.07], [2.3, 1.1, .5, 1.72, 1.06], [2.42, 1.06, .62, 1.2, 1.03]], [0.1, 0.12]
    fl = 0.56
    zb = lambda x, y: loft_z(B, R, x, y)
    BODY = loft("body", "paint", B, R, seg=3, double=True, bare=["bottom"], arches=body_arches([ax], r))
    dr, pane = region(0.28, 0.9, 0.55, 2.3), region(0.38, 0.8, 1.4, 2.05)
    wins = [(1.05, 1.75), (-2.3, -1.15)]
    left = [(0.95, 1.75), (-0.05, 0.75), (-2.3, -1.15)]
    win = lambda k, a, b, side: [piece(BODY, [region(a, b, 1.32, 2.05, side)], f"pane{k}", gap=0, material="glazing", arches=[]), *[box(f"frame{k}{j}", "trim", d, [x, y, (1 if side == "right" else -1) * zb(x, y)]) for j, (d, x, y) in enumerate((([b - a + 0.06, 0.03, 0.03], (a + b) / 2, 1.32), ([b - a + 0.06, 0.03, 0.03], (a + b) / 2, 2.05), ([0.03, 0.7, 0.03], a, 1.685), ([0.03, 0.7, 0.03], b, 1.685)))]]
    parts = [
        cut(BODY, [dr, *[region(a, b, 1.32, 2.05, "right") for a, b in wins], *[region(a, b, 1.32, 2.05, "left") for a, b in left]]),
        *[p for k, (a, b) in enumerate(wins) for p in win(f"R{k}", a, b, "right")], *[p for k, (a, b) in enumerate(left) for p in win(f"L{k}", a, b, "left")],
        hinge("door", [0.9, 1.4, zb(0.9, 1.4) - 0.01], [piece(BODY, [dr], "skin", holes=[pane], arches=[]), box("lining", "lining", [0.57, 0.8, 0.02], [0.59, 0.98, zb(0.59, 0.98) - 0.03]), piece(BODY, [pane], "pane", gap=0, material="glazing", arches=[]), box("handle", "trim", [0.05, 0.14, 0.03], [0.35, 1.25, zb(0.35, 1.25) + 0.01])], max_=150),
        # (the front's three panes on its slope, the tail's window, its lamps in their panel, the plate; the stripes)
        *[box(f"front{k}", "glass", [0.02, w, 0.62], on_loft(B, R, 2.1, z=z, off=0.008), **m) for k, (w, z, m) in enumerate(((0.72, 0.001, {}), (0.52, 0.68, {"mirror": "z"})))],
        box("rear", "glass", [0.02, 0.62, 1.5], [-2.605, 1.68, 0]), box("rearFrame", "trim", [0.02, 0.68, 1.56], [-2.6, 1.68, 0]), box("lampPanel", "trim", [0.03, 0.14, 1.9], [-2.606, 0.84, 0]), box("tail", "lamp-red", [0.02, 0.1, 0.26], [-2.625, 0.84, 0.78], mirror="z"), box("indicator", "lamp-amber", [0.02, 0.1, 0.12], [-2.625, 0.84, 0.56], mirror="z"), box("plateR", "plate", [0.02, 0.11, 0.52], [-2.625, 0.84, 0]), box("grabR", "trim", [0.05, 0.03, 0.5], [-2.63, 1.18, 0.7], mirror="z"),
        *[sweep(f"stripe{s}{k}", "stripe", [[x, 1.14, s * (zb(x, 1.14) + 0.003)] for x in [a + (b - a) * j / 8 for j in range(9)]], None, section=[0.12, 0.012], up=[0, 0, 1], seg=1) for s, runs_ in ((1, ((-2.45, 0.26), (0.92, 2.1))), (-1, ((-2.45, 2.1),))) for k, (a, b) in enumerate(runs_)],
        box("hatch", "trim", [0.5, 0.06, 0.5], [[-1.5, 2.6, 0], [0.9, 2.6, 0]]), box("awningRail", "trim", [3.4, 0.03, 0.025], [-0.35, 2.43, zb(-0.35, 2.43) + 0.006], mirror="z"), box("vent", "trim", [0.4, 0.26, 0.015], [-0.5, 1.25, -zb(-0.5, 1.25) - 0.004]),
        # (the running gear: the chassis rails and the axle, the wheels in their arches, the steadies let down, the step)
        box("rail", "steel", [4.6, 0.12, 0.05], [-0.2, 0.4, 0.62], mirror="z"), rod("axle", "steel", 0.05, [ax, r, -tr / 2], [ax, r, tr / 2], 8), box("axleArm", "steel", [0.3, 0.14, 0.07], [ax + 0.1, 0.36, 0.62], mirror="z"),
        *arches([ax], r, zb(ax, 0.5) - 0.01, tr, inner=0.8, cup=True, skin=zb, low=lambda x: cr_at(B, x)[1], floor=0.43), *pan("pan", "under", B, R, -2.55, 2.3, [arch_gap(ax, r, 0.43)], 0.8), *wheels([ax], tr, r, 0.185, spokes=6),
        rod("steady", "steel", 0.03, [0, 0.42, 0.8], [0, 0.03, 0.86], 8, at=[[-2.2, 0, 0], [1.9, 0, 0]], mirror="z"), box("steadyFoot", "steel", [0.18, 0.03, 0.14], [[-2.2, 0.015, 0.86], [1.9, 0.015, 0.86]], mirror="z"),
        box("step", "trim", [0.55, 0.05, 0.32], [0.59, 0.27, 1.27]), box("stepHook", "trim", [0.03, 0.3, 0.05], [[x, 0.42, 1.115] for x in (0.4, 0.78)]), rod("stepLeg", "trim", 0.016, [0.35, 0, 0], [0.35, 0.25, 0], 6, at=[[x, 0, z] for x in (0, 0.48) for z in (1.14, 1.4)]),
        # (the drawbar: two beams running together to the coupling, its handbrake, the jockey wheel; the gas locker on it)
        rod("drawbar", "steel", 0.045, [2.1, 0.42, 0.62], [3.45, 0.44, 0.03], 8, mirror="z"), box("coupling", "steel", [0.34, 0.1, 0.1], [3.52, 0.45, 0]), sphere("couplingHead", "steel", 0.06, [3.68, 0.45, 0], sides=10), rod("couplingLever", "trim", 0.016, [3.55, 0.48, 0], [3.35, 0.62, 0], 6), rod("handbrake", "trim", 0.016, [3.28, 0.47, 0.06], [3.14, 0.82, 0.06], 6),
        rod("jockey", "steel", 0.028, [3.18, 0.14, -0.19], [3.18, 0.9, -0.19], 8), rod("jockeyCrank", "steel", 0.012, [3.18, 0.9, -0.19], [3.32, 0.94, -0.19], 6), box("jockeyClamp", "steel", [0.08, 0.08, 0.1], [3.18, 0.44, -0.16]), lathe("jockeyWheel", "rubber", [[0, -0.035], [0.1, -0.035], [0.1, 0.035], [0, 0.035]], [3.18, 0.1, -0.19, 0, 90, 0], sides=16), rod("jockeyFork", "steel", 0.014, [3.18, 0.1, -0.24], [3.18, 0.1, -0.14], 6), box("jockeyYoke", "steel", [0.03, 0.14, 0.1], [3.18, 0.2, -0.19]),
        loft("locker", "paint", [[2.35, 0.78, 0.5, 1.12], [2.7, 0.72, 0.5, 1.08], [2.85, 0.62, 0.52, 0.86]], 0.08, seg=2), box("lockerSeam", "trim", [0.5, 0.012, 1.58], [2.56, 0.62, 0]),
        # INSIDE: the seats round the table under the front windows, the kitchen along the left, the bed across the tail, a wardrobe
        box("floor", "boards", [4.7, 0.04, 2.1], [-0.15, fl - 0.02, 0]), box("bedBase", "lining", [1.35, 0.42, 2.0], [-1.85, fl + 0.21, 0]), box("mattress", "cushion", [1.35, 0.14, 1.98], [-1.85, fl + 0.49, 0], round=0.04), box("pillow", "plate", [0.34, 0.1, 0.55], [[-2.28, fl + 0.6, -0.55], [-2.28, fl + 0.6, 0.55]], round=0.04),
        box("seatBase", "lining", [1.0, 0.36, 0.5], [1.55, fl + 0.18, 0.78], mirror="z"), box("seatTop", "cushion", [1.0, 0.13, 0.54], [1.55, fl + 0.42, 0.77], mirror="z", round=0.03), box("seatBack", "cushion", [1.0, 0.34, 0.1], [1.45, fl + 0.64, 1.0], mirror="z", round=0.03), box("table", "wood", [0.8, 0.035, 0.7], [1.5, fl + 0.72, 0]), rod("tableLeg", "steel", 0.03, [1.5, fl, 0], [1.5, fl + 0.72, 0], 10),
        box("kitchen", "lining", [0.95, 0.86, 0.5], [0.35, fl + 0.43, -0.83]), box("worktop", "wood", [0.99, 0.035, 0.54], [0.35, fl + 0.875, -0.82]), lathe("hob", "trim", [[0.07, 0], [0.07, 0.02], [0, 0.02]], [[0.15, fl + 0.89, z] for z in (-0.72, -0.94)], sides=12), lathe("sink", "steel", [[0.15, 0], [0.16, 0.012], [0.14, 0.012], [0.12, 0.004], [0, 0.004]], [0.6, fl + 0.893, -0.83], sides=16), box("wardrobe", "lining", [0.5, 1.8, 0.5], [-0.85, fl + 0.9, 0.8]), box("locker", "lining", [1.0, 0.3, 0.3], [0.35, 2.28, -0.88]), box("lockerPost", "lining", [0.02, 2.14 - fl - 0.88, 0.03], [[x, (2.14 + fl + 0.88) / 2, -1.01] for x in (-0.13, 0.83)]),
    ]
    return item("Caravan", "vehicle", "a touring caravan, the holiday house towed behind a car (1975-2030): 5 m of body on one axle, 6.3 m with its drawbar, 2.25 m wide, 2.6 m high -- a white shell with a coloured band, its raked front with three panes, windows all round, the door on the right (open) onto the inside: cushioned seats round a table, a little kitchen, a wardrobe, the bed across the tail; it stands on its corner steadies and jockey wheel, the gas locker on the drawbar, the step at the door",
        {"paint": "paint-white", "stripe": {"pick": ["paint-blue", "#8a3a2c", "#3f7a5a", "#b98a3a"]}, "glass": "glass", "glazing": "window-glass", "trim": "plastic-grey", "steel": "steel", "rubber": "rubber", "plate": "plastic-white", "well": "#141416", "under": "#232426", "lining": "#e2dccb", "wood": "birch", "boards": "#9a8468", "cushion": {"pick": ["upholstery", "#a5623c", "#4a6a5a"]}}, parts, params={"open": 0}, era="1975-2030")


# ---- THE ARTICULATED TRUCK ------------------------------------------------------------------------------------------
TL, TF, KING = 16.15, 1.24, 0.91   # (the trailer's length, its floor's underside, its kingpin back from its front)


def semi_trailer():
    # A 53-FOOT VAN TRAILER: 16.15 x 2.6 x 4.1 m; `legs` 1: unhitched, standing on its landing gear and its two axles
    h, hw, r = TL / 2, 1.3, 0.51
    ax = (-h + 1.9, -h + 3.15)
    ribs = [-h + 0.5 + (TL - 1.0) * k / 24 for k in range(25)]
    parts = [
        loft("box", "skin", [[-h, hw, TF, 4.1], [h, hw, TF, 4.1]], 0.03, seg=1, caps=[False, True], double=True),
        box("floor", "planks", [TL - 0.1, 0.04, 2 * hw - 0.06], [0, TF + 0.04, 0], inside=True),
        box("rib", "skin", [0.035, 2.5, 0.012], [0, 2.68, hw + 0.004], along={"n": 25, "from": [ribs[0], 0, 0], "to": [ribs[-1], 0, 0]}, mirror="z"),
        box("railLo", "alu", [TL, 0.16, 0.03], [0, TF + 0.07, hw + 0.006], mirror="z"), box("railHi", "alu", [TL, 0.1, 0.03], [0, 4.04, hw + 0.006], mirror="z"),
        rod("cornerPost", "alu", 0.05, [h - 0.02, TF, hw - 0.04], [h - 0.02, 4.08, hw - 0.04], 8, mirror="z"), box("noseBand", "alu", [0.03, 0.12, 2.5], [[h + 0.006, TF + 0.07, 0], [h + 0.006, 4.0, 0]]),
        box("gladhand", "frame", [0.06, 0.16, 0.5], [h + 0.02, 1.9, 0]),
        # (the doors: two leaves swinging right round flat against the sides, their lock bars; the frame, lamps and bumper)
        hinge("rearDoor", [-h, 1.5, hw], [
            box("panel", "skin", [0.05, 2.62, hw - 0.07], [-h - 0.01, 2.68, hw / 2 - 0.03]), box("hinge", "alu", [0.06, 0.1, 0.12], [-h - 0.015, 0, hw - 0.06], along={"n": 4, "from": [0, 1.6, 0], "to": [0, 3.8, 0]}),
            rod("lockBar", "alu", 0.018, [-h - 0.055, 1.42, 0], [-h - 0.055, 3.95, 0], 6, at=[[0, 0, 0.25], [0, 0, 0.8]]), box("lockGuide", "alu", [0.04, 0.06, 0.06], [[-h - 0.04, y, z] for z in (0.25, 0.8) for y in (1.5, 2.7, 3.9)]), box("lockHandle", "alu", [0.03, 0.03, 0.22], [[-h - 0.06, 2.0, 0.35], [-h - 0.06, 2.0, 0.7]])], max_=265, mirror="z"),
        box("sill", "frame", [0.12, 0.16, 2 * hw], [-h + 0.05, TF + 0.02, 0]), box("lintel", "alu", [0.08, 0.1, 2 * hw], [-h + 0.03, 4.04, 0]), box("tail", "lamp-red", [0.03, 0.09, 0.16], [[-h - 0.02, TF + 0.02, z] for z in (0.75, 0.98, -0.75, -0.98)]), box("tailHi", "lamp-red", [0.03, 0.04, 0.1], [[-h - 0.02, 4.04, z] for z in (-0.3, 0, 0.3)]),
        box("underrun", "frame", [0.1, 0.12, 2.3], [-h + 0.08, 0.56, 0]), box("underrunArm", "frame", [0.08, 0.64, 0.08], [-h + 0.09, 0.9, 0.55], mirror="z"), box("reflector", "stripes", [0.006, 0.05, 0.28], [-h + 0.026, 0.56, 0], along={"n": 4, "from": [0, 0, -0.9], "to": [0, 0, 0.9]}),
        box("sideStripe", "stripes", [0.3, 0.05, 0.008], [0, TF + 0.07, hw + 0.022], along={"n": 14, "from": [-h + 0.5, 0, 0], "to": [h - 0.5, 0, 0]}, mirror="z"), box("marker", "lamp-amber", [0.1, 0.05, 0.03], [[h - 0.2, TF + 0.07, hw + 0.03], [0, TF + 0.07, hw + 0.03], [h - 0.2, 4.04, hw + 0.03]], mirror="z"),
        # (under it: the crossmembers, the coupler plate and its kingpin, the bogie on its slide, the landing gear)
        box("crossmember", "frame", [0.07, 0.11, 2.5], [0, TF - 0.05, 0], along={"n": 30, "from": [-h + 0.3, 0, 0], "to": [h - 1.9, 0, 0]}), box("coupler", "frame", [1.7, 0.05, 1.3], [h - 0.95, TF - 0.02, 0]), rod("kingpin", "steel", 0.045, [h - KING, TF - 0.13, 0], [h - KING, TF, 0], 10),
        box("slide", "frame", [3.6, 0.14, 0.1], [sum(ax) / 2 + 0.1, TF - 0.17, 0.5], mirror="z"), *[rod(f"axle{k}", "frame", 0.065, [x, r, -1.1], [x, r, 1.1], 8) for k, x in enumerate(ax)],
        *[box(f"hanger{k}", "frame", [0.12, 0.55, 0.09], [x, TF - 0.46, 0.5], mirror="z") for k, x in enumerate((ax[0] - 0.55, sum(ax) / 2, ax[1] + 0.55))],
        *[sweep(f"spring{k}", "frame", [[x - 0.55, r + 0.3, 0.5], [x, r + 0.1, 0.5], [x + 0.55, r + 0.3, 0.5]], None, section=[0.06, 0.08], up=[0, 0, 1], seg=3, mirror="z") for k, x in enumerate(ax)],
        box("mudflap", "rubber", [0.015, 0.7, 0.62], [ax[0] - 0.62, 0.68, 0.95], mirror="z"), box("flapArm", "frame", [0.04, 0.2, 0.04], [ax[0] - 0.62, TF - 0.13, 0.95], mirror="z"),
        *wheels(ax, 2.22, r, 0.27, spokes=0, rim=0.56, name="outer"), *wheels(ax, 1.6, r, 0.27, spokes=0, rim=0.56, name="inner"),
        rod("leg", "frame", 0.07, [h - 3.0, 0.75, 0.85], [h - 3.0, TF, 0.85], 8, mirror="z"), rod("legBrace", "frame", 0.03, [h - 3.0, 0.85, 0.85], [h - 3.9, TF - 0.04, 0.5], 6, mirror="z"), rod("legBar", "frame", 0.03, [h - 3.0, 0.95, -0.85], [h - 3.0, 0.95, 0.85], 6),
        rod("foot", "steel", 0.05, [h - 3.0, "0.52 - 0.48 * legs", 0.85], [h - 3.0, 0.8, 0.85], 8, mirror="z"), box("shoe", "steel", [0.28, 0.04, 0.28], [h - 3.0, "0.52 - 0.5 * legs", 0.85], mirror="z"),
    ]
    return item("Semi-trailer", "vehicle", "a 53-foot van trailer, 16.15 x 2.6 x 4.1 m: the ribbed aluminium box, its two rear doors swinging right round against the sides (open), a tandem bogie of eight wheels on its slide far back, the coupler plate and kingpin under the nose, reflective tape along the rails, the under-run bar; `legs` 1: unhitched, down on its landing gear, 0: wound up behind a tractor",
        {"skin": "plastic-white", "alu": "aluminium", "frame": "paint-black", "steel": "steel", "planks": "planks", "rubber": "rubber", "stripes": "paint-red"}, parts, params={"open": 0, "legs": 1}, era="1985-2030", region="North America")


def articulated_truck():
    # THE LONG-NOSED AMERICAN TRACTOR (the Peterbilt 379 / Kenworth W900 type, 1987-) with its trailer: 22.6 m over all, the
    # tractor 8.8 m, three axles. Everything is placed by d, its distance back from the front bumper: x = X(d).
    F, r = 11.3, 0.52
    X = lambda d: round(F - d, 3)
    d5 = 7.3                                              # (the fifth wheel, between the drive axles)
    nose, NR = [[X(2.5), .8, 1.0, 2.08, .7], [X(0.55), .54, .98, 1.93, .48]], [0.04, 0.16]
    cab, CR = [[X(4.0), 1.06, 1.02, 2.98, .99], [X(2.42), 1.06, 1.02, 2.94, .99]], [0.05, 0.14]
    zc = lambda y: loft_z(cab, CR, X(3), y)
    dX, dY, wX, wY = (X(3.72), X(2.66)), (1.12, 2.82), (X(3.58), X(2.74)), (2.06, 2.7)
    CAB = loft("cab", "paint", cab, CR, seg=1, double=True, caps=[True, False])
    fender = [(X(0.5), 0.86), (X(0.66), 1.06), (X(0.95), 1.18), (X(1.3), 1.2), (X(1.7), 1.1), (X(2.0), 0.88), (X(2.25), 0.62)]
    bar = lambda id_, a, b, rad=0.018, **k: rod(id_, "chrome", rad, a, b, 6, **k)
    parts = [
        # (the nose: the bumper, the tall grille, the bonnet, the wings over the steered wheels, the lamps in their pods)
        box("bumper", "chrome", [0.1, 0.42, 2.44], [X(0.05), 0.6, 0]), box("bumperArm", "frame", [0.6, 0.16, 0.08], [X(0.36), 0.78, 0.42], mirror="z"), box("plateF", "plastic-white", [0.01, 0.15, 0.31], [X(-0.006), 0.6, 0]),
        box("grilleFrame", "chrome", [0.1, 1.08, 1.08], [X(0.51), 1.42, 0]), box("grille", "dark", [0.02, 0.94, 0.94], [X(0.455), 1.42, 0]), box("grilleBar", "chrome", [0.012, 0.94, 0.016], [X(0.44), 1.42, 0], along={"n": 13, "from": [0, 0, -0.42], "to": [0, 0, 0.42]}),
        loft("bonnet", "paint", nose, NR, seg=1), box("bonnetLine", "stripe", [1.9, 0.09, 0.012], [X(1.52), 1.72, 0.64, 7.6, 0, 0], mirror="z"), lathe("mascot", "chrome", [[0.03, 0], [0.02, 0.05], [0.035, 0.09], [0, 0.13]], [X(0.62), 1.92, 0], sides=8),
        sweep("wing", "paint", [[x, y, 0.94] for x, y in fender], None, section=[0.03, 0.56], up=[0, 0, 1], seg=3, mirror="z"), box("apron", "paint", [1.4, 0.5, 0.05], [X(1.35), 1.02, 0.68, 6, 0, 0], mirror="z"),
        *[use(f"head{k}", W + "lamp", [X(0.53), 1.33, z], {"shape": "square", "r": 0.085, "h": 0.12}, mirror="z") for k, z in enumerate((0.69, 0.88))], box("lampPod", "chrome", [0.24, 0.19, 0.4], [X(0.67), 1.33, 0.785], mirror="z"), box("lampPost", "chrome", [0.06, 0.3, 0.08], [X(0.72), 1.13, 0.8], mirror="z"),
        lathe("cleaner", "chrome", [[0, 0], [0.13, 0.02], [0.17, 0.08], [0.17, 0.62], [0.19, 0.64], [0.19, 0.72], [0.1, 0.78], [0, 0.79]], [X(2.2), 1.5, 0.98], sides=16, mirror="z"), box("cleanerStrap", "chrome", [0.06, 0.05, 0.3], [[X(2.2), y, 0.78] for y in (1.68, 1.98)], mirror="z"),
        # (the cab: windscreen in two panes, doors, visor, lamps and horns on its roof; inside the dash and two seats)
        cut(CAB, [region(*dX, *dY, "both")]), box("front", "paint", [0.04, 1.08, 2.0], [X(2.43), 1.58, 0]), box("frontTop", "paint", [0.04, 0.16, 1.9], [X(2.43), 2.8, 0]), box("frontPost", "paint", [0.05, 0.66, 0.1], [X(2.43), 2.42, 0.97], mirror="z"), box("frontMid", "trim", [0.045, 0.62, 0.05], [X(2.43), 2.42, 0]),
        box("windscreen", "glazing", [0.02, 0.62, 1.88], [X(2.42), 2.42, 0]), box("wiper", "trim", [0.015, 0.02, 0.5], [[X(2.4), 2.2, z, 0, 20, 0] for z in (-0.45, 0.45)]), box("visor", "chrome", [0.26, 0.03, 1.98], [X(2.3), 2.78, 0, 0, 0, -22]),
        hinge("cabDoor", [dX[1], 1.9, zc(1.9) - 0.01], [piece(CAB, [region(*dX, *dY)], "skin", holes=[region(*wX, *wY)]), box("pane", "glazing", [wX[1] - wX[0] + 0.02, wY[1] - wY[0] + 0.02, 0.01], [(wX[0] + wX[1]) / 2, sum(wY) / 2, zc(2.38) - 0.02]),
            box("handle", "chrome", [0.16, 0.03, 0.03], [X(3.55), 1.86, zc(1.86) + 0.01]), use("card", W + "door-card", [X(3.19), 1.56, zc(1.56) - 0.05], {"w": 0.96, "h": 0.6}), bar("mirrorArm", [X(2.72), 2.72, zc(2.72) - 0.01], [X(2.66), 2.72, 1.3]), bar("mirrorArmLo", [X(2.72), 1.98, zc(1.98) - 0.01], [X(2.66), 1.98, 1.3]), box("mirror", "chrome", [0.06, 0.66, 0.2], [X(2.66), 2.35, 1.34]), box("mirrorGlass", "trim", [0.008, 0.6, 0.16], [X(2.694), 2.35, 1.34])], max_=70, mirror="z"),
        lathe("roofLamp", "lamp-amber", [[0, -0.07], [0.045, -0.05], [0.05, 0.05], [0, 0.09]], [[X(2.62), 3.0, z, 0, 0, -90] for z in (-0.7, -0.35, 0, 0.35, 0.7)], sides=10), tube("horn", "chrome", [[0.03, 0], [0.03, 0.4], [0.08, 0.62]], X(3.55), 3.06, 0.52, sides=10, caps=False, double=True, mirror="z"), box("hornFoot", "chrome", [0.06, 0.08, 0.06], [X(3.45), 3.0, 0.52], mirror="z"),
        box("cabFloor", "rubberMat", [1.5, 0.04, 2.0], [X(3.2), 1.1, 0]), use("dash", W + "car-dash", [X(2.8), 1.98, 0], {"w": 1.94, "d": 0.34, "h": 0.55, "sz": 0.5}), use("seat", W + "car-seat", [X(3.42), 1.12, 0.52], {"h": 0.46, "back": 0.66}, mirror="z"),
        # (the sleeper behind it, the exhaust stacks at its corners; the tanks and the battery boxes, their steps)
        loft("sleeper", "paint", [[X(5.72), 1.1, 1.02, 3.1, 1.03], [X(4.02), 1.1, 1.02, 3.06, 1.03]], CR, seg=1), box("sleeperWin", "glass", [0.42, 0.34, 0.02], [X(4.75), 2.45, loft_z([[0, 1.1, 1.02, 3.1, 1.03], [1, 1.1, 1.02, 3.1, 1.03]], CR, 0.5, 2.45) + 0.004, 0, -2, 0], mirror="z"), box("sleeperLine", "stripe", [1.66, 0.09, 0.012], [X(4.87), 1.72, 1.08], mirror="z"),
        *[lathe(f"stack{k}", "chrome", [[R0, a], [R0, b]], [X(5.86), 0, 0.98], caps=False, double=True, sides=14, mirror="z") for k, (R0, a, b) in enumerate(((0.075, 0.95, 1.5), (0.115, 1.45, 2.5), (0.085, 2.45, 3.85)))], lathe("stackCollar", "chrome", [[0.07, 0], [0.115, 0.01], [0.115, 0.02], [0.07, 0.03]], [[X(5.86), y, 0.98] for y in (1.44, 2.49)], sides=14, mirror="z"), box("stackStay", "chrome", [0.16, 0.05, 0.05], [[X(5.77), y, 0.95] for y in (1.7, 2.9)], mirror="z"),
        rod("fuel", "chrome", 0.32, [X(4.25), 0.72, 0.84], [X(2.55), 0.72, 0.84], 20, mirror="z"), box("fuelStrap", "frame", [0.05, 0.655, 0.655], [[X(d), 0.72, 0.84] for d in (2.8, 4.0)], mirror="z"), box("fuelStep", "chrome", [0.5, 0.03, 0.3], [X(3.2), 1.05, 0.9], mirror="z"), box("battery", "chrome", [1.1, 0.56, 0.5], [X(4.95), 0.76, 0.84], mirror="z"),
        # (the frame, the fifth wheel, the axles, the half wings over the drive wheels, the lamps)
        box("rail", "frame", [8.25, 0.27, 0.08], [X(4.7), 0.9, 0.42], mirror="z"), box("crossmember", "frame", [0.1, 0.2, 0.84], [0, 0.9, 0], along={"n": 6, "from": [X(8.75), 0, 0], "to": [X(1.9), 0, 0]}), box("engine", "frame", [1.7, 0.5, 0.7], [X(1.6), 0.9, 0]),
        box("fifthWheel", "steel", [0.95, 0.06, 0.9], [X(d5 + 0.05), 1.15, 0]), box("fifthFoot", "frame", [0.5, 0.14, 0.92], [X(d5), 1.07, 0]),
        rod("axleF", "frame", 0.06, [X(1.25), r, -1.0], [X(1.25), r, 1.0], 8), sweep("springF", "frame", [[X(0.72), 0.78, 0.42], [X(1.25), r + 0.08, 0.42], [X(1.8), 0.78, 0.42]], None, section=[0.05, 0.08], up=[0, 0, 1], seg=3, mirror="z"),
        *[p for k, d in enumerate((d5 - 0.66, d5 + 0.66)) for p in (rod(f"axleD{k}", "frame", 0.07, [X(d), r, -1.1], [X(d), r, 1.1], 8), sphere(f"diff{k}", "frame", 0.22, [X(d), r, 0], sides=10), box(f"airSpring{k}", "trim", [0.22, 0.32, 0.22], [X(d), 0.72, 0.42], mirror="z"))],
        sweep("halfWing", "chrome", [[X(d5 + 0.72), 2 * r + 0.06, 0.95], [X(d5 + 1.02), 2 * r + 0.01, 0.95], [X(d5 + 1.24), r + 0.26, 0.95]], None, section=[0.012, 0.62], up=[0, 0, 1], seg=3, mirror="z"), box("wingArm", "frame", [0.05, 0.05, 0.5], [X(d5 + 0.95), 1.04, 0.68], mirror="z"),
        box("mudflap", "rubber", [0.012, 0.62, 0.6], [X(d5 + 1.26), 0.52, 0.95], mirror="z"), box("tailBar", "frame", [0.08, 0.16, 1.7], [X(8.8), 0.9, 0]), use("tail", W + "lamp", [X(8.85), 0.9, 0.62, 180, 0, 0], {"shape": "round", "r": 0.06}, {"lens": "lamp-red"}, mirror="z"),
        *[sweep(f"airLine{k}", m, [[X(5.72), 1.95, z], [X(6.05), 1.55, z * 1.6], [X(6.38), 1.9, z]], 0.014, sides=5) for k, (m, z) in enumerate((("paint-red", -0.15), ("paint-blue", 0.0), ("trim", 0.15)))],
        *wheels([X(1.25)], 2.06, r, 0.28, spokes=0, rim=0.58, lock=32), *wheels([X(d5 - 0.66), X(d5 + 0.66)], 2.22, r, 0.27, spokes=0, rim=0.56, name="outer"), *wheels([X(d5 - 0.66), X(d5 + 0.66)], 1.6, r, 0.27, spokes=0, rim=0.56, name="inner"),
        use("trailer", "modern/vehicles/semi-trailer", [X(d5 - KING + TL / 2), 0, 0], {"legs": 0}),
    ]
    return item("Articulated truck", "vehicle", "an American long-haul truck of the Peterbilt 379 type (1987-) with its 53-foot van trailer, 22.6 m over all: the three-axle tractor with its long square bonnet behind a tall chromed grille, lamps in pods, wings over the steered wheels, air cleaners by the cab, a split windscreen under a visor, five amber lamps and two horns on the roof, hinged doors (open; inside the dash and two seats), the sleeper, two exhaust stacks, chromed fuel tanks; the fifth wheel between the drive axles carrying the trailer's nose (modern/vehicles/semi-trailer)",
        {"paint": {"pick": ["paint-red", "paint-navy", "#1f5b3a", "paint-black", "#5a2a6a", "paint-white"]}, "stripe": {"pick": ["paint-white", "paint-yellow", "paint-silver"]}, "chrome": "chrome", "dark": "#1c1d1f", "frame": "paint-black", "steel": "steel", "rubber": "rubber", "rubberMat": "#2b2d30",
         **{k: CAR_MATS[k] for k in ("glass", "glazing", "trim", "under")}}, parts, params={"open": 0, "steer": 0}, markers=[{"role": "seat", "at": [X(3.42), 1.6, -0.52], "data": {"face": 0, "driver": 1}}], era="1987-2030", region="North America")


# ---- FIRE ENGINE, AMBULANCE -----------------------------------------------------------------------------------------
BLUE = "#1f55d8"   # (the lamps' blue)


def light_bar(id_, x, y, half):
    return [box(id_, "blue", [0.28, 0.13, half * 0.62], [x, y + 0.1, half * 0.68], mirror="z"), box(id_ + "Mid", "trim", [0.24, 0.1, half * 0.72], [x, y + 0.09, 0]), box(id_ + "Foot", "trim", [0.3, 0.05, 2 * half], [x, y + 0.02, 0])]


def fire_engine():
    # A WATER TENDER LADDER (a pumping fire engine, 8.6 x 2.5 x 3.3 m, 16 t): the lorry's cab and chassis (vehicles.py), a
    # crew cab behind it, the body of lockers under roller shutters over the tank and the pump, the ladder on the roof
    xf, xr, r = 3.25, -1.75, 0.5
    cab, under = lorry_cab(xf, r)
    cab = [p for p in cab if p["id"] not in ("bunk", "bunkBase", "curtain", "deflector", "visor")]
    crew, body, CR, BR = [[0.72, 1.2, .72, 3.0, 1.1], [2.16, 1.2, .72, 3.0, 1.1]], [[-4.25, 1.24, .62, 3.06], [0.7, 1.24, .62, 3.06]], [0.06, 0.16], 0.04
    zc = lambda y: loft_z(crew, CR, 1.4, y)
    CREW = loft("crew", "paint", crew, CR, seg=1, double=True, bare=["bottom"])
    dX, dY, wX, wY = (0.95, 1.95), (0.8, 2.82), (1.05, 1.85), (2.0, 2.72)
    shutters = [(-4.0, -2.75, 0.84), (-2.6, -0.9, 1.3), (-0.75, 0.55, 0.84)]   # (x from, to, the foot: over the wheel higher)
    shutter = lambda k, a, b, y: [box(f"shutter{k}", "alu", [b - a, 2.62 - y, 0.02], [(a + b) / 2, (2.62 + y) / 2, 1.245], mirror="z"), box(f"slat{k}", "slat", [b - a - 0.04, 0.012, 0.012], [(a + b) / 2, 0, 1.256], along={"n": round((2.56 - y) / 0.1), "from": [0, y + 0.1, 0], "to": [0, 2.56, 0]}, mirror="z"), rod(f"shutterBar{k}", "trim", 0.018, [a + 0.05, y + 0.05, 1.27], [b - 0.05, y + 0.05, 1.27], 6, mirror="z")]
    low = lambda x: body[0][2]
    parts = [
        *cab, cut(CREW, [region(*dX, *dY, "both")]),
        hinge("crewDoor", [dX[1], 1.9, zc(1.9) - 0.01], [piece(CREW, [region(*dX, *dY)], "skin", holes=[region(*wX, *wY)]), box("pane", "glazing", [0.82, 0.74, 0.01], [1.45, 2.36, zc(2.36) - 0.02]), box("handle", "chrome", [0.18, 0.03, 0.03], [1.12, 1.85, zc(1.85) + 0.01]), box("stripe", "stripe", [0.96, 0.24, 0.008], [1.45, 1.5, zc(1.5) + 0.004, 0, -2, 0])], max_=70, mirror="z"),
        box("crewFloor", "rubberMat", [1.4, 0.04, 2.3], [1.44, 0.82, 0]), use("crewBench", W + "car-seat", [1.05, 0.84, 0], {"w": 2.0, "bolster": 0, "h": 0.45, "back": 0.6, "heads": 1.2}),
        # (the body: a shell notched over the rear wheels, its lockers' shutters, the stripe round it, the steps, the pump's panel)
        loft("body", "paint", body, BR, seg=1, arches=body_arches([xr], r, 0.08), bare=["bottom"], double=True), *[p for k, q in enumerate(shutters) for p in shutter(k, *q)],
        box("bodyStripe", "stripe", [4.9, 0.2, 0.012], [-1.78, 2.76, 1.242], mirror="z"), box("cabStripe", "stripe", [0.32, 0.24, 0.008], [2.4, 1.5, loft_z(crew, CR, 1.4, 1.5) + 0.004, 0, -2, 0], mirror="z"), box("lockerLamp", "lamp", [0.3, 0.08, 0.03], [[x, 2.94, 1.25] for x in (-3.4, -1.75, -0.1)], mirror="z"),
        box("pumpPanel", "alu", [0.02, 1.5, 1.5], [-4.255, 1.75, 0]), lathe("gauge", "plastic-white", [[0.09, 0], [0.09, 0.02], [0.08, 0.03], [0, 0.03]], [[-4.265, 2.2, z, 0, 0, 90] for z in (-0.35, 0, 0.35)], sides=14), lathe("outlet", "brass", [[0.06, 0], [0.06, 0.14], [0.085, 0.15], [0.085, 0.2], [0, 0.2]], [[-4.26, 1.35, z, 0, 0, 90] for z in (-0.5, -0.17, 0.17, 0.5)], sides=12), rod("valve", "paint-red", 0.012, [-4.3, 1.65, -0.07], [-4.3, 1.65, 0.07], 6, at=[[0, 0, z] for z in (-0.5, -0.17, 0.17, 0.5)]), rod("valveStem", "steel", 0.012, [-4.25, 1.65, 0], [-4.3, 1.65, 0], 6, at=[[0, 0, z] for z in (-0.5, -0.17, 0.17, 0.5)]),
        box("chevron", "stripe", [0.012, 1.7, 0.16], [[-4.256, 1.9, s * z] for s in (1, -1) for z in (0.85, 1.1)]), box("tail", "lamp-red", [0.03, 0.3, 0.12], [-4.27, 1.0, 1.1], mirror="z"), box("tailInd", "lamp-amber", [0.03, 0.12, 0.12], [-4.27, 0.78, 1.1], mirror="z"), box("blueTail", "blue", [0.06, 0.14, 0.2], [-4.27, 2.94, 1.05], mirror="z"),
        box("bumperR", "bumper", [0.14, 0.2, 2.4], [-4.28, 0.58, 0]), box("plateR", "plastic-white", [0.01, 0.11, 0.52], [-4.355, 0.58, 0]),
        # (the roof: its rail, the ladder on its gantry, the lamp bar over the cab, the floodlight mast folded)
        box("roofRail", "alu", [4.8, 0.1, 0.04], [-1.78, 3.1, 1.18], mirror="z"), box("gantry", "trim", [0.08, 0.16, 1.1], [[x, 3.12, 0.35] for x in (-3.8, -1.8, 0.2)]), *[p for k, (y, z, L_) in enumerate(((3.22, 0.55, 6.2), (3.3, 0.55, 5.6))) for p in (box(f"ladder{k}", "alu", [L_, 0.08, 0.035], [[-1.3, y, z - 0.24], [-1.3, y, z + 0.24]]), rod(f"rung{k}", "alu", 0.014, [0, y, z - 0.24], [0, y, z + 0.24], 6, along={"n": round(L_ / 0.3), "from": [-1.3 - L_ / 2 + 0.15, 0, 0], "to": [-1.3 + L_ / 2 - 0.15, 0, 0]}))],
        rod("suction", "trim", 0.07, [-3.9, 3.14, -0.45], [0.3, 3.14, -0.45], 10, at=[[0, 0, 0], [0, 0, -0.18]]), box("suctionClip", "alu", [0.08, 0.05, 0.5], [[x, 3.07, -0.54] for x in (-3.4, -0.3)]),
        *light_bar("bar", 3.3, 2.99, 0.9), box("blueF", "blue", [0.04, 0.08, 0.16], [4.325, 1.9, 0.55], mirror="z"), *text3("fire", "stripe", "FIRE", 0.09, [4.3, 2.87, 0], (0, 0, -1), (0, 1, 0), (1, 0, 0), weight=0.17, depth=0.006),
        # (the chassis, the pans and the wheels)
        box("rail", "frame", [8.2, 0.26, 0.08], [0.1, 0.9, 0.42], mirror="z"), box("cross", "frame", [0.1, 0.2, 0.84], [0, 0.9, 0], along={"n": 6, "from": [-3.9, 0, 0], "to": [2.0, 0, 0]}), rod("driveAxle", "frame", 0.07, [xr, r, -1.1], [xr, r, 1.1], 8), sphere("differential", "frame", 0.2, [xr, r, 0], sides=10), sweep("rearSpring", "frame", [[xr - 0.6, 0.8, 0.42], [xr, r + 0.08, 0.42], [xr + 0.6, 0.8, 0.42]], None, section=[0.05, 0.08], up=[0, 0, 1], seg=3, mirror="z"),
        *under, *pan("panC", "under", crew, CR, 0.72, 2.15), *pan("panB", "under", body, BR, -4.25, 0.7, [arch_gap(xr, r, 0.624)], 0.55), *arches([xr], r, 1.245, 2.22, inner=0.55, lip=0.12, gap=0.05, skin=lambda x, y: 1.24, low=low, floor=0.624, notch=r + 0.08),
        *wheels([xf], 2.1, r, 0.3, spokes=0, rim=0.58, lock=35), *wheels([xr], 2.14, r, 0.28, spokes=0, rim=0.58, name="rearO"), *wheels([xr], 1.54, r, 0.28, spokes=0, rim=0.58, name="rearI"),
    ]
    return item("Fire engine", "vehicle", "a motor fire engine, the water tender with its pump and ladders (16 t, 8.7 x 2.5 x 3.4 m, 1990-): a forward-control cab and a crew cab behind it with hinged doors (open), the body of lockers behind aluminium roller shutters, a reflective band round it, the pump's panel with its gauges and brass outlets at the back, two ladders and the suction hoses on the roof, blue lamps on the cab and the corners; single front and twin rear wheels",
        {"paint": {"pick": ["paint-red", "paint-red", "#c4281e"]}, "stripe": {"pick": ["paint-white", "paint-yellow"]}, "alu": "aluminium", "slat": "#8d9196", "blue": BLUE, "brass": "brass", "steel": "steel", "chrome": "chrome", "bumper": "plastic-white", "frame": "paint-black", "well": "#141416", "rubberMat": "#2b2d30", "moquette": "#3a3f4a",
         **{k: CAR_MATS[k] for k in ("glass", "glazing", "trim", "under")}}, parts, params={"open": 0, "steer": 0}, markers=[{"role": "seat", "at": [3.35, 1.6, -0.6], "data": {"face": 0, "driver": 1}}], era="1985-2030")


def ambulance():
    # AN AMBULANCE: the high-roofed van (vehicles.py van) in its livery -- a band of two-coloured squares along the sides,
    # ending on the sliding door and running on over it, the six-armed star of life, the lamp bars; the cot in the bay
    d = van()
    w, y, h = 0.3125, 1.12, 0.3
    side = lambda id_, k, x, s: box(id_, "square" if k % 2 else "square2", [w, h, 0.01], [round(x, 4), y, s * 1.0, 0, -1.5 * s, 0])
    star = lambda id_, x, s: [lathe(id_ + "Disc", "plastic-white", [[0.27, 0], [0.27, 0.004], [0, 0.004]], [x, 1.95, s * 0.964, 0, 88.5 * s, 0], sides=24), box(id_, "star", [0.13, 0.46, 0.01], [[x, 1.95, s * 0.968, 0, -1.5 * s, a] for a in (0, 60, 120)])]
    door = next(p for p in d["parts"] if p["id"] == "sideDoorOut")["parts"][0]["parts"]
    door += [side(f"square{k}", k, -0.65 + w * (k + 0.5), 1) for k in range(4)]
    d["parts"] += [
        *runs("squareR", [side(f"r{k}", k + 1, -0.65 - w * (k + 0.5), 1) for k in range(6)]), *runs("squareL", [side(f"l{k}", k, 0.6 - w * (k + 0.5), -1) for k in range(10)]),
        *star("starR", -1.9, 1), *star("starL", -1.4, -1), box("sideWin", "glass", [0.8, 0.42, 0.012], [-0.3, 1.97, -0.964, 0, 1.5, 0]),
        *light_bar("bar", 0.6, 2.63, 0.75), *light_bar("barR", -2.75, 2.63, 0.75), box("blueF", "blue", [0.04, 0.06, 0.14], [2.97, 0.76, 0.2], mirror="z"),
        *text3("word", "star", "AMBULANCE", 0.13, [2.62, 1.095, 0], (0, 0, -1), (-0.987, 0.16, 0), (0.16, 0.987, 0), weight=0.17, depth=0.006),
        # (the bay, seen with its doors open: the cot on its wheels, the bench, the lockers)
        box("cot", "cushion", [1.9, 0.1, 0.55], [-1.75, 1.15, -0.2], inside=True), box("cotHead", "cushion", [0.5, 0.1, 0.5], [-0.95, 1.27, -0.2, 0, 0, 28], inside=True), box("cotFrame", "aluminium", [1.95, 0.05, 0.58], [-1.75, 1.08, -0.2], inside=True), rod("cotLeg", "aluminium", 0.018, [-2.5, 0.6, 0.04], [-1.2, 1.07, 0.04], 6, at=[[0, 0, 0], [0, 0, -0.48]], inside=True), rod("cotLeg2", "aluminium", 0.018, [-1.0, 0.6, 0.04], [-2.3, 1.07, 0.04], 6, at=[[0, 0, 0], [0, 0, -0.48]], inside=True),
        lathe("cotWheel", "trim", [[0, -0.02], [0.07, -0.02], [0.07, 0.02], [0, 0.02]], [[x, 0.635, z, 0, 90, 0] for x in (-2.5, -1.0) for z in (0.04, -0.44)], sides=12, inside=True), box("lockers", "plastic-white", [3.2, 0.5, 0.3], [-1.1, 2.2, -0.74], inside=True), box("carer", "cushion", [1.1, 0.45, 0.4], [-2.1, 0.8, 0.42], inside=True),
    ]
    d.update(name="Ambulance", era="1995-2030", _about="an ambulance on a high-roofed van (5.93 x 2.02 x 2.8 m, 1995-): white, a band of yellow and green squares round it, the blue six-armed star on both sides, blue lamp bars over the cab and the tail, AMBULANCE on the bonnet; the side door sliding and the rear doors swinging open on the bay with its wheeled cot, the carer's seat and the lockers")
    d["materials"].update(paint="paint-white", ply="plastic-white", square="#3f9a3a", square2="paint-yellow", star="#1d4fa8", blue=BLUE, cushion="paint-navy")
    return d


# ---- THE BATTLE TANK ------------------------------------------------------------------------------------------------
def battle_tank():
    # A MAIN BATTLE TANK of the third generation (the Leopard 2 / M1 type, 1979-): the hull 7.7 m, 9.7 m with the gun forward,
    # 3.7 m wide, 2.5 m to the turret's roof, ~55 t; seven road wheels a side, the sprocket at the back; the turret goes round
    # (`turret`, -1..1 half a turn) and the gun up and down in it (`gun`, 20 degrees).
    zt, tw, wr = 1.5, 0.62, 0.35                          # (the tracks' middle, their width; the road wheels' radius)
    # the track: a stretched loop round the idler (front), the sprocket (back) and along the ground
    idler, sprocket, R = (3.12, 0.78), (-3.2, 0.74), 0.36
    loop = [[x / 10, 0.042] for x in range(-24, 25, 4)] + [[idler[0] + R * math.cos(math.radians(a)), idler[1] + R * math.sin(math.radians(a))] for a in range(-60, 91, 25)] \
        + [[x, 1.13 - 0.02 * (x % 2)] for x in (2.0, 1.0, 0.0, -1.0, -2.0)] + [[sprocket[0] + R * math.cos(math.radians(a)), sprocket[1] + R * math.sin(math.radians(a))] for a in range(90, 241, 25)]
    def shoes():
        out, step, carry = [], 0.17, 0.0
        for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
            L = math.hypot(x1 - x0, y1 - y0); a = math.degrees(math.atan2(y1 - y0, x1 - x0))
            while carry < L: out.append([round(x0 + (x1 - x0) * carry / L, 3), round(y0 + (y1 - y0) * carry / L, 3), zt, 0, 0, round(a, 1)]); carry += step
            carry -= L
        return out
    roads = [2.45 - 0.8 * k for k in range(7)]
    disc = lambda id_, x, y, rad, w, mat="paint": [lathe(id_ + "Tyre", "rubber", [[rad * 0.8, -w / 2], [rad, -w / 2], [rad, w / 2], [rad * 0.8, w / 2]], [x, y, zt, 0, 90, 0], sides=22, mirror="z"), lathe(id_, mat, [[0, w * 0.3], [rad * 0.25, w * 0.34], [rad * 0.3, w * 0.12], [rad * 0.72, w * 0.2], [rad * 0.82, w * 0.52], [rad * 0.82, -w * 0.5], [0, -w * 0.5]], [x, y, zt, 0, 90, 0], sides=20, mirror="z")]
    hull, turret = [[-3.85, 1.78, 1.18, 1.66], [1.7, 1.78, 1.18, 1.66], [3.72, 1.72, 1.1, 1.17]], [[-2.55, 1.22, 1.76, 2.3, 1.12], [-0.9, 1.42, 1.74, 2.44, 1.22], [1.0, 1.36, 1.74, 2.44, 1.14], [1.95, 1.0, 1.78, 2.28, 0.84]]
    zT = lambda x, y: loft_z(turret, 0.03, x, y)
    yT = lambda x: cr_at(turret, x)[2]
    gy, gx = 2.03, 1.75
    guard = lambda x, z: [lathe(f"hatch{x}", "paint", [[0.34, 0], [0.34, 0.07], [0.29, 0.1], [0, 0.11]], [x, yT(x) - 0.02, z], sides=18)]
    gun = [tube("barrel", "paint", [[0.1, 0], [0.1, 2.1], [0.095, 2.1], [0.088, 4.05], [0.088, 4.08], [0.06, 4.08], [0.06, 3.7], [0, 3.7]], gx, gy, 0, sides=18), tube("evacuator", "paint", [[0.095, 0], [0.135, 0.08], [0.135, 0.62], [0.095, 0.7]], gx + 1.95, gy, 0, sides=18, caps=False),
           *[tube(f"sleeveBand{k}", "dark", [[0.104, 0], [0.104, 0.03]], gx + x, gy, 0, sides=18, caps=False) for k, x in enumerate((0.75, 1.4, 3.2, 3.8))], box("mantlet", "paint", [0.62, 0.5, 0.8], [gx + 0.05, gy, 0]), loft("mantletNose", "paint", [[gx + 0.34, 0.36, gy - 0.22, gy + 0.22], [gx + 0.62, 0.16, gy - 0.15, gy + 0.15]], 0.06, seg=1), rod("coax", "dark", 0.02, [gx + 0.3, gy + 0.02, -0.3], [gx + 0.6, gy + 0.02, -0.3], 6)]
    top = [
        loft("turret", "paint", turret, 0.03, seg=1, corner=2), lathe("turretRing", "dark", [[1.05, 0], [1.05, 0.14]], [0, 1.64, 0], caps=False, sides=32), hinge("gun", [gx, gy, 0], gun, axis=(0, 0, 1), max_=20, by="gun"),
        *guard(-0.35, -0.5), *guard(-0.35, 0.5), box("periscope", "glass", [0.1, 0.08, 0.14], [[-0.35 + 0.42 * math.cos(a), yT(-0.35) + 0.03, 0.5 + 0.42 * math.sin(a), -math.degrees(a), 0, 0] for a in [k * math.pi / 4 for k in range(8)]]),
        box("gunnerSight", "paint", [0.5, 0.26, 0.42], [0.75, yT(0.75) + 0.1, 0.62]), box("gunnerGlass", "glass", [0.012, 0.16, 0.3], [1.004, yT(0.75) + 0.12, 0.62]), lathe("panorama", "paint", [[0.15, 0], [0.15, 0.16], [0.11, 0.18], [0.11, 0.4], [0, 0.43]], [0.1, yT(0.1) - 0.01, 0.95], sides=14), box("panoramaGlass", "glass", [0.012, 0.13, 0.13], [0.212, yT(0.1) + 0.27, 0.95]),
        # (the loader's machine gun on its ring, the smoke dischargers, the basket on the bustle, two aerials)
        rod("mgPost", "dark", 0.025, [0.0, yT(0) - 0.02, -0.5], [0.0, yT(0) + 0.28, -0.5], 8), box("mg", "dark", [0.55, 0.1, 0.07], [0.02, yT(0) + 0.3, -0.5]), rod("mgBarrel", "dark", 0.014, [0.28, yT(0) + 0.31, -0.5], [0.85, yT(0) + 0.31, -0.5], 8), box("mgBelt", "paint", [0.16, 0.14, 0.12], [0.02, yT(0) + 0.27, -0.6]),
        *[rod(f"smoke{k}", "paint", 0.045, [-0.55 - 0.16 * k, 2.08, zT(-0.55, 2.08) - 0.04], [-0.37 - 0.16 * k, 2.2, zT(-0.55, 2.08) + 0.14], 8, mirror="z") for k in range(4)], box("smokeRack", "paint", [0.66, 0.1, 0.06], [-0.8, 2.07, zT(-0.8, 2.07) + 0.01], mirror="z"),
        *[rod(f"basket{k}", "paint", 0.016, [-3.05, y, -1.05], [-3.05, y, 1.05], 6) for k, y in enumerate((1.86, 2.05, 2.24))], *[rod(f"basketSide{k}", "paint", 0.016, [-3.05, y, 1.05], [-2.5, y, 1.12], 6, mirror="z") for k, y in enumerate((1.86, 2.05, 2.24))], rod("basketPost", "paint", 0.016, [-3.05, 1.86, 0], [-3.05, 2.24, 0], 6, at=[[0, 0, z] for z in (-1.05, -0.5, 0, 0.5, 1.05)]), box("basketFloor", "paint", [0.52, 0.02, 2.1], [-2.8, 1.86, 0]), rod("tarpaulin", "canvas", 0.13, [-2.78, 2.0, -0.9], [-2.78, 2.0, 0.4], 10), box("kit", "canvas", [0.36, 0.26, 0.42], [-2.78, 2.0, 0.72]),
        rod("aerial", "dark", 0.008, [-2.3, yT(-2.3) - 0.01, 0.9], [-2.42, yT(-2.3) + 1.9, 0.9], 4, mirror="z"), lathe("aerialFoot", "dark", [[0.04, 0], [0.03, 0.14], [0, 0.15]], [-2.3, yT(-2.3) - 0.01, 0.9], sides=8, mirror="z"),
    ]
    parts = [
        loft("tub", "paint", [[-3.62, 1.14, .74, 1.3], [-3.3, 1.16, .5, 1.3], [2.5, 1.16, .5, 1.3], [3.7, 1.12, 1.02, 1.16]], 0.03, seg=1, corner=2), loft("hull", "paint", hull, 0.02, seg=1, corner=2),
        hinge("turret", [0, 1.7, 0], top, max_=180, by="turret"),
        # (the running gear: the track a closed belt with its shoes, road wheels on their arms, idler, sprocket, return rollers, the skirts)
        sweep("belt", "track", [[x, y, zt] for x, y in loop], None, section=[0.035, tw], up=[0, 0, 1], closed=True, seg=1, mirror="z"), box("shoe", "track", [0.1, 0.06, tw + 0.02], shoes(), mirror="z"),
        *[p for k, x in enumerate(roads) for p in (*disc(f"road{k}", x, wr + 0.055, wr, tw * 0.8), box(f"arm{k}", "paint", [0.5, 0.12, 0.1], [x + 0.2, wr + 0.15, 1.19, 0, 0, 28], mirror="z"))], *disc("idler", *idler, 0.33, tw * 0.7), *disc("sprocket", *sprocket, 0.27, tw * 0.6, "track"),
        box("tooth", "track", [0.08, 0.07, tw * 0.5], [[sprocket[0] + 0.3 * math.cos(a), sprocket[1] + 0.3 * math.sin(a), zt, 0, 0, math.degrees(a)] for a in [k * math.pi / 5.5 for k in range(11)]], mirror="z"), *[rod(f"hub{k}", "paint", 0.1, [x, y, 1.1], [x, y, 1.4], 10, mirror="z") for k, (x, y) in enumerate((idler, sprocket))],
        *runs("skirt", [box(f"skirt{k}", "paint", [1.02, 0.56, 0.05], [2.72 - 1.05 * k, 1.0, 1.83], mirror="z") for k in range(6)]), box("skirtRail", "paint", [6.4, 0.07, 0.06], [0.1, 1.26, 1.8], mirror="z"),
        box("mudguard", "paint", [0.42, 0.03, 0.66], [3.72, 1.13, 1.5, 0, 0, -12], mirror="z"), box("flapR", "rubber", [0.02, 0.42, 0.62], [-3.84, 1.0, 1.5], mirror="z"),
        # (the glacis: the lamps, the driver's hatch and periscope, tow hooks and the cable, a spare track; the engine deck and the stern)
        use("head", W + "lamp", [3.42, 1.36, 1.3], {"shape": "round", "r": 0.085}, {"bezel": "paint"}, mirror="z"), box("lampFoot", "paint", [0.16, 0.16, 0.1], [3.36, 1.28, 1.3], mirror="z"), lathe("driverHatch", "paint", [[0.34, 0], [0.34, 0.05], [0, 0.06]], [1.5, 1.655, 0.62], sides=18), box("driverScope", "glass", [0.06, 0.08, 0.26], [1.84, 1.66, 0.62, 0, 0, -14]),
        box("spare", "track", [0.26, 0.05, 0.3], [[2.5, 1.5, z, 0, 0, -13.6] for z in (-0.95, -0.62, -0.29)]), rod("towHook", "dark", 0.035, [3.66, 1.0, 0.75], [3.84, 0.94, 0.75], 8, mirror="z"), box("towEye", "dark", [0.1, 0.16, 0.05], [3.82, 0.95, 0.75], mirror="z"),
        sweep("cable", "dark", [[1.2, 1.68, 1.55], [-0.6, 1.68, 1.66], [-2.4, 1.68, 1.62], [-3.5, 1.68, 1.5]], 0.022, sides=6, mirror="z"), box("bin", "paint", [1.1, 0.16, 0.34], [[-1.9, 1.73, 1.56], [0.9, 1.73, 1.56]], mirror="z"),
        lathe("fan", "dark", [[0.42, 0], [0.42, 0.03], [0.36, 0.035], [0, 0.03]], [-3.1, 1.65, 0.62], sides=22, mirror="z"), box("fanSlat", "paint", [0.8, 0.02, 0.03], [-3.1, 1.685, 0.62], along={"n": 5, "from": [0, 0, -0.24], "to": [0, 0, 0.24]}, mirror="z"), box("engineGrille", "dark", [0.4, 0.02, 2.2], [-2.35, 1.665, 0]),
        box("sternGrille", "dark", [0.03, 0.3, 2.3], [-3.855, 1.42, 0]), box("sternSlat", "paint", [0.03, 0.03, 2.3], [-3.87, 1.42, 0], along={"n": 4, "from": [0, -0.12, 0], "to": [0, 0.12, 0]}), use("tail", W + "lamp", [-3.86, 1.45, 1.4, 180, 0, 0], {"shape": "square", "r": 0.06, "h": 0.06}, {"lens": "lamp-red", "bezel": "paint"}, mirror="z"), box("jerrycan", "paint", [0.17, 0.4, 0.3], [-3.94, 1.42, 1.56], mirror="z"), box("towBar", "dark", [0.2, 0.12, 0.14], [-3.68, 0.86, 0]),
    ]
    return item("Battle tank", "vehicle", "a main battle tank of the third generation (the Leopard 2 / M1 type, since 1979): hull 7.7 m, 9.7 m with the gun forward, 3.7 m wide, 2.5 m to the turret roof, some 55 t -- a low welded hull with a long glacis, seven rubber-tyred road wheels a side under skirts, the sprocket at the back, shoe by shoe tracks; the flat-faced turret with its bustle basket, smoke dischargers, panoramic sight, two hatches and the loader's machine gun; the smooth-bore 120 mm gun in its thermal sleeve with the bulge of the fume extractor; `turret` -1..1 turns it half round, `gun` raises it",
        {"paint": {"pick": ["olive-drab", "olive-drab", "#9a8660", "#4c5340"]}, "track": "#33322f", "rubber": "rubber", "dark": "#1e1f1e", "glass": "glass", "canvas": "#6b6447"}, parts, params={"turret": 0, "gun": 0}, era="1979-2030")


# ---- WRITTEN --------------------------------------------------------------------------------------------------------
WHERE = "modern/vehicles/"
MADE = {"coupe": coupe, "cabriolet": cabriolet, "police-car": police_car, "caravan": caravan, "estate-car": estate, "suv": suv, "pickup": pickup, "early-motor-car": early_motor_car, "semi-trailer": semi_trailer, "articulated-truck": articulated_truck, "fire-engine": fire_engine, "ambulance": ambulance, "battle-tank": battle_tank}


def write_all():
    write("modern/components/artillery-wheel", artillery_wheel(), "components")
    for name, make in MADE.items(): write(WHERE + name, make(), "vehicles")

GROUPS = {"vehicles": "vehicles", "components": "components"}
