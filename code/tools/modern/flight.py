"""STILL MORE OF THE AIR (2027-01-01; docs/modern.md): the supersonic airliner, the helicopter with two rotors in line, the hot-air
balloon -- in the vehicle frame (kit.py: the ground under its middle, +x its nose, +z its right) -- and the moon rocket, upright over the
middle of its base."""
import math
from kit import item, box, rod, lathe, loft, sphere, ring, sweep, plate, use, write, hinge, loft_z, runs
from rail import on_loft
from air import W, surface, nacelle, leg
from planes import chord
from street import text3

rad = math.radians


# ---- CONCORDE ---------------------------------------------------------------------------------------------------------
def thin_wing(id_, mat, secs, y, at=.38, edge=.03, **k):
    """a wing with a sharp leading edge: thickest at `at` of its chord, in two lofts that meet there; secs as air.surface's"""
    mid = [(s, le, le - (le - tr) * at, tr, ht) for s, le, tr, ht in secs]
    lay = [0, y, 0, 0, 90, 90]
    return [loft(id_ + "Fore", mat, [[s, edge, -le, -m, ht] for s, le, m, _, ht in mid], .01, seg=1, corner=1, at=lay, **k), loft(id_ + "Aft", mat, [[s, ht, -m, -tr, .02] for s, _, m, tr, ht in mid], .01, seg=1, corner=1, at=lay, **k)]


def concorde():
    # CONCORDE (1969; in service 1976-2003): 61.7 m long, 25.6 m span, 12.2 m high, a hundred passengers at twice the speed of sound, 18 km up. The ogee delta wing
    # with no tailplane, four engines in two boxes under it, the legs tall for its steep landings, the nose that drops so the pilots see the runway.
    R = [.95, 1.25]
    fus = [[-30.6, .04, 6.95, 7.06], [-27.0, .52, 5.95, 7.22], [-22.0, 1.02, 4.95, 7.3], [-16.0, 1.4, 4.2, 7.32], [-10.0, 1.44, 4.0, 7.32], [16.0, 1.44, 4.0, 7.32], [20.0, 1.36, 4.08, 7.26], [22.6, 1.2, 4.22, 7.1], [24.2, 1.02, 4.4, 6.72]]
    nose = [[24.16, 1.02, 4.4, 5.95], [26.0, .78, 4.58, 5.86], [28.5, .42, 4.8, 5.6], [30.4, .13, 5.0, 5.27], [31.0, .03, 5.1, 5.17]]
    wing = [(0, 13.5, -18.3, .36), (1.35, 12.0, -18.3, .36), (1.9, 7.6, -18.3, .36), (2.6, 4.0, -18.35, .35), (3.6, .6, -18.4, .33), (5.0, -3.0, -18.5, .3), (6.6, -6.3, -18.6, .25), (8.4, -9.5, -18.75, .2), (10.2, -12.6, -18.9, .14), (11.6, -15.3, -19.05, .09), (12.4, -17.2, -19.2, .06), (12.8, -18.9, -19.4, .04)]
    wy, nz = 4.72, 5.35
    under = lambda s, x: wy - (lambda le, tr, ht: ht * (1 - abs((le - x) / (le - tr) - .38)))(*chord(wing, s))
    wins = [round(20.0 - .53 * k, 2) for k in range(64) if abs(20.0 - .53 * k - 2.2) > .6]
    bogie = [(x, z) for x in (-.72, .72) for z in (-.34, .34)]
    side = lambda x, y, off=.0: on_loft(fus, R, x, y=y, off=off)
    parts = [
        loft("fuselage", "paint", fus, R, seg=2, corner=7), *thin_wing("wing", "paint", wing, wy, mirror="z"), box("belly", "paint", [26.0, .5, 2.3], [-4.0, 4.22, 0]),
        box("window", "glass", [.012, .2, .15], [side(x, 6.02, .002) for x in wins], mirror="z"), *[box(f"door{k}", "seam", d, side(x, y, .004), mirror="z") for k, (x, y, d) in enumerate(p for X in (21.2, 2.2, -12.4) for p in ((X - .42, 5.72, [.01, 1.6, .03]), (X + .42, 5.72, [.01, 1.6, .03]), (X, 6.52, [.01, .03, .86]), (X, 4.92, [.01, .03, .86])))],
        # (the pilots' screen, which the raised visor of the nose covers; the nose turns down: 0 up for the flight, .4 to taxi, 1 to land)
        box("screen", "glass", [.05, .72, .84], [24.24, 6.3, .0]), box("screenSide", "glass", [.02, .46, .62], on_loft(fus, R, 23.5, y=6.36, off=.01), mirror="z"), box("screenBar", "paint", [.07, .74, .05], [24.25, 6.3, .0]),
        hinge("nose", [24.2, 4.6, 0], [loft("noseCone", "paint", nose, [.5, .7], seg=3, corner=6), loft("visor", "visor", [[24.18, .8, 5.9, 6.7, .5], [25.4, .6, 5.84, 6.28, .36], [26.9, .36, 5.6, 5.9, .2]], [.05, .2], seg=2, corner=4), rod("probe", "metal", .025, [30.95, 5.13, 0], [31.9, 5.13, 0], 6)], axis=(0, 0, 1), max_=-12.5, by="droop"),
        # (the fin with its rudder in two halves, the elevons along the wing's trailing edge)
        surface("fin", "paint", [(0, -11.2, -27.2, .2), (1.0, -15.0, -27.7, .17), (2.2, -18.2, -28.2, .13), (3.9, -21.6, -28.7, .09), (5.1, -24.2, -28.9, .05)], 7.1, vertical=True), box("rudderLine", "seam", [.03, 4.6, .24], [-25.35, 9.4, 0, 0, 0, 8]), box("rudderSplit", "seam", [3.0, .04, .2], [-27.0, 9.5, 0]),
        *[box(f"elevonLine{k}", "seam", [2.0, .03, .03], [-17.7, round(wy + .09, 3), z], mirror="z") for k, z in enumerate((3.3, 7.6, 9.9, 11.9))], sweep("elevonHinge", "seam", [[-16.7, wy + .14, 3.3], [-16.9, wy + .11, 7.5], [-17.2, wy + .08, 11.8]], .02, sides=4, seg=1, mirror="z"),
        *[plate(f"cheat{k}", m, [[0, 0], [7.0, 0], [3.2, 3.6], [.9, 3.6]], .03, [-28.4 + 0 * k, 7.55, s * .2, 0, s * -1.6, 0]) for k, (m, s) in enumerate((("stripe", 1), ("stripe", -1)))],
        # (the two engine boxes: slanting intakes split down the middle, two nozzles behind each)
        loft("nacelle", "paint", [[-20.2, 1.55, 3.1, 4.72], [-17.0, 1.72, 2.85, 4.75], [-11.0, 1.72, 2.85, 4.62], [-8.6, 1.66, 2.95, 4.55]], .12, seg=1, at=[0, 0, nz], mirror="z"), plate("intakeLip", "paint", [[-8.7, 2.95], [-7.9, 2.95], [-7.0, 4.5], [-8.7, 4.5]], .09, [[0, 0, nz + d] for d in (-1.61, 0, 1.61)], mirror="z"), box("intakeMouth", "dark", [.06, 1.44, 3.1], [-8.56, 3.74, nz], mirror="z"), box("intakeRoof", "paint", [1.5, .1, 3.3], [-7.85, 4.5, nz], mirror="z"),
        lathe("nozzle", "nozzle", [[.74, 0], [.72, .8], [.62, 1.7], [.56, 1.7], [.58, .6], [0, .5]], [[-20.1, 3.88, nz + d, 0, 0, 90] for d in (-.78, .78)], sides=20, mirror="z"),
        # (the gear: tall legs leaning to the wheels' bogies of four, the nose's pair, the small tail wheel; doors)
        rod("mainLeg", "gear", .16, [-3.1, round(under(3.86, -3.1), 2) + .2, 3.86], [-3.3, .72, 3.86], 12, mirror="z"), rod("mainBrace", "gear", .07, [-3.2, 2.2, 3.86], [-3.1, 4.5, 2.3], 8, mirror="z"), rod("dragBrace", "gear", .07, [-3.2, 1.9, 3.86], [-.9, 4.5, 3.86], 8, mirror="z"), rod("bogieBeam", "gear", .11, [-4.02, .62, 3.86], [-2.58, .62, 3.86], 8, mirror="z"), rod("bogieAxle", "gear", .07, [0, .6, 3.5], [0, .6, 4.22], 8, at=[[-4.02, 0, 0], [-2.58, 0, 0]], mirror="z"),
        *[use(f"mainWheel{k}", W + "wheel", [-3.3 + x, .6, 3.86 + z, 0 if z > 0 else 180, 0, 0], {"r": .6, "w": .4, "spokes": 0, "rim": .5}, mirror="z") for k, (x, z) in enumerate(bogie)], plate("gearDoor", "paint", [[-4.5, 3.1], [-2.0, 3.1], [-2.0, 4.5], [-4.5, 4.5]], .05, [0, 0, 4.5], mirror="z"),
        *leg("noseLeg", 14.9, 4.1, 0, .4, 2, .52, .26, .13), rod("noseBrace", "gear", .07, [14.9, 2.0, 0], [17.0, 4.1, 0], 8), plate("noseDoor", "paint", [[14.2, 3.2], [16.6, 3.2], [16.6, 4.3], [14.2, 4.3]], .04, [0, 0, .62], mirror="z"), rod("tailLeg", "gear", .06, [-25.2, 5.6, 0], [-25.6, 3.9, 0], 8), use("tailWheel", W + "wheel", [-25.6, 3.75, 0], {"r": .24, "w": .2, "spokes": 0, "rim": .5}),
        use("navR", W + "lamp", [-18.6, wy, 12.72, -90, 0, 0], {"shape": "round", "r": .05}, {"lens": "lamp-green"}), use("navL", W + "lamp", [-18.6, wy, -12.72, 90, 0, 0], {"shape": "round", "r": .05}, {"lens": "lamp-red"}),
    ]
    return item("Concorde", "vehicle", "the supersonic airliner of Britain and France (first flown 1969, carrying passengers 1976-2003): 61.7 m long, 25.6 m span, a hundred passengers at twice the speed of sound 18 km up, the Atlantic in three and a half hours -- the thin delta wing whose edge curves like an S and which needs no tailplane, four engines in two boxes under it, a tail fin, tiny windows, tall legs for the steep landing, and the long nose that turns down (`droop` 0 up, .4 to taxi, 1 to land) so the pilots can see the runway",
        {"paint": "paint-white", "stripe": {"pick": ["#22335f", "#a02c26"]}, "glass": "glass", "visor": "#2c3136", "seam": "#9a9ea2", "dark": "#1d1e1e", "nozzle": "#55504b", "metal": "aluminium", "gear": "aluminium"}, parts, params={"droop": .4}, era="1969-2003", region="Britain and France; the North Atlantic")


# ---- THE TANDEM-ROTOR HELICOPTER -----------------------------------------------------------------------------------------
def tandem_helicopter():
    # THE CHINOOK (CH-47, 1962-): two three-bladed rotors of 18.3 m turning against each other, 11.9 m apart, so that it needs no tail rotor; the
    # fuselage 15.5 m, 5.7 m high at the aft rotor; a hold 9.3 m long behind a ramp, 33 to 55 soldiers, or 12 t on a hook.
    R = [.3, .62]
    body = [[-4.9, 1.2, .62, 3.08], [5.2, 1.2, .62, 3.08]]
    nose = [[5.16, 1.2, .62, 3.08], [6.3, 1.12, .68, 2.9], [7.1, .92, .82, 2.3], [7.6, .5, 1.05, 1.75], [7.75, .12, 1.25, 1.5]]
    tail = [[-7.7, 1.0, 2.35, 3.0], [-6.9, 1.16, 2.02, 3.1], [-4.86, 1.2, 1.98, 3.08]]
    fl = .86
    zs = lambda x, y: loft_z(nose, R, x, y)
    rotor = lambda id_, x, y, turn: use(id_, W + "rotor", [x, y, 0, turn, 0, 0], {"shape": "wing", "n": 3, "R": 9.14, "c": .81, "t": .07, "pitch": 5, "hubR": .34, "hubH": .34})
    wins = [3.9 - 1.55 * k for k in range(5)]
    parts = [
        loft("body", "paint", body, R, caps=False, seg=2, corner=5, double=True), loft("nose", "paint", nose, R, caps=[False, True], seg=3, corner=5, double=True), loft("tail", "paint", tail, [.05, .5], seg=2, corner=5), plate("tailCheek", "paint", [[-4.9, .66], [-4.9, 2.1], [-7.2, 2.1]], .07, [0, 0, 1.15], mirror="z"),
        box("floor", "floor", [12.0, .06, 2.1], [1.1, fl, 0]), box("cabinBack", "trim", [.05, 1.9, .55], [4.9, fl + .95, .8], mirror="z"), box("lining", "trim", [9.6, .05, 1.5], [-.1, 2.98, 0]),
        # (the ramp: shut it closes the tail's underside, `open` it lies with its lip on the ground)
        hinge("ramp", [-4.9, .74, 0], [plate("rampPlate", "paint", [[-4.9, .66], [-7.22, 1.97], [-7.16, 2.07], [-4.9, .82]], 2.2, [0, 0, 0]), box("rampTread", "floor", [.06, .04, 1.9], [-4.95, .83, 0], along={"n": 7, "from": [-.25, .15, 0], "to": [-2.0, 1.14, 0]})], axis=(0, 0, 1), max_=44),
        # (the nose's glazing: two panes before the pilots, the side windows, the chin windows)
        box("screen", "glass", [.03, .74, .82], [6.83, 2.34, .45, 0, 0, 37], mirror="z"), box("screenBar", "paint", [.05, .8, .07], [6.84, 2.35, 0, 0, 0, 37]), box("cockpitSide", "glass", [.02, .7, .8], on_loft(nose, R, 5.95, y=2.12, off=.008), mirror="z"), box("chinGlass", "glass", [.03, .42, .5], on_loft(nose, R, 7.25, y=1.2, off=.01), mirror="z"), 
        rod("porthole", "glass", .22, [0, 0, 0], [0, 0, .03], 16, at=[[x, 2.05, 1.19] for x in wins], mirror="z"), ring("portholeRim", "trim", .23, .025, [[x, 2.05, 1.215, 0, 90, 0] for x in wins], mirror="z"), box("crewDoor", "seam", [.02, 1.55, .02], [[4.45, 1.65, 1.205], [5.2, 1.65, 1.205]]), box("crewDoorTop", "seam", [.76, .02, .02], [[4.82, 2.43, 1.2], [4.82, .88, 1.2]]),
        # (the long fuel pods along its flanks, with their rounded ends; the shaft's tunnel along the roof)
        loft("pod", "paint", [[-5.3, .12, .9, 1.3], [-4.7, .34, .62, 1.6], [3.6, .36, .58, 1.66], [4.3, .3, .66, 1.5], [4.6, .1, .9, 1.25]], .2, seg=3, corner=4, at=[0, 0, 1.5], mirror="z"), loft("tunnel", "paint", [[-4.6, .34, 2.95, 3.42], [3.9, .34, 2.95, 3.42]], .14, seg=1),
        loft("frontPylon", "paint", [[3.4, .3, 2.95, 3.4, .2], [4.4, .62, 2.95, 4.0, .42], [6.0, .66, 2.8, 4.02, .42], [6.45, .46, 2.6, 3.4, .28], [6.7, .16, 2.5, 2.8, .08]], .18, seg=3), lathe("frontMast", "metal", [[.4, 0], [.24, .12], [.17, .2], [.17, .5], [0, .5]], [5.6, 3.98, 0], sides=14), rotor("frontRotor", 5.6, 4.46, 0),
        loft("aftPylon", "paint", [[-7.95, .1, 3.6, 5.2, .1], [-7.5, .42, 2.7, 5.3, .32], [-6.0, .72, 2.9, 5.32, .46], [-4.9, .6, 2.9, 5.1, .36], [-3.9, .34, 2.9, 3.9, .2], [-3.3, .2, 2.9, 3.3, .12]], .16, seg=3), lathe("aftMast", "metal", [[.44, 0], [.26, .1], [.17, .16], [.17, .5], [0, .5]], [-6.26, 5.28, 0], sides=14), rotor("aftRotor", -6.26, 5.76, 60), box("pylonIntake", "dark", [.04, .5, .5], [-4.45, 4.62, 0, 0, 0, 40]),
        # (the two engines slung beside the aft pylon: the screen before the intake, the exhaust behind)
        lathe("engine", "paint", [[.3, -1.25], [.36, -.9], [.38, .5], [.33, .8]], [-5.6, 3.72, 1.12, 0, 0, -90], sides=18, mirror="z"), lathe("engineScreen", "trim", [[.35, .78], [.35, 1.15], [.2, 1.36], [0, 1.4]], [-5.6, 3.72, 1.12, 0, 0, -90], sides=18, mirror="z"), lathe("exhaust", "dark", [[.25, -1.6], [.3, -1.2], [0, -1.2]], [-5.6, 3.72, 1.12, 0, 0, -90], sides=16, mirror="z"), box("enginePylon", "paint", [1.5, .26, .7], [-5.6, 3.6, .8], mirror="z"),
        # (four legs: twin wheels before, single ones aft; the cargo hook; inside the folding seats along the walls, the pilots' seats and panel)
        rod("foreLeg", "metal", .08, [3.4, 1.0, 1.62], [3.4, .36, 1.72], 10, mirror="z"), rod("foreAxle", "metal", .05, [3.4, .33, 1.4], [3.4, .33, 2.0], 8, mirror="z"), use("foreWheel", W + "wheel", [3.4, .33, 1.9], {"r": .33, "w": .22, "spokes": 0, "rim": .55}, mirror="z"), use("foreWheelIn", W + "wheel", [3.4, .33, 1.54, 180, 0, 0], {"r": .33, "w": .22, "spokes": 0, "rim": .55}, mirror="z"),
        rod("aftLeg", "metal", .08, [-4.1, 1.0, 1.66], [-4.5, .36, 1.74], 10, mirror="z"), rod("aftAxle", "metal", .05, [-4.5, .33, 1.6], [-4.5, .33, 1.9], 8, mirror="z"), use("aftWheel", W + "wheel", [-4.5, .33, 1.86], {"r": .33, "w": .22, "spokes": 0, "rim": .55}, mirror="z"), box("hookBeam", "metal", [.3, .12, .3], [0, .58, 0]), ring("hook", "metal", .1, .025, [0, .44, 0, 0, 90, 0]),
        box("bench", "canvasm", [8.4, .05, .42], [-.2, fl + .42, .88], mirror="z"), box("benchBack", "canvasm", [8.4, .6, .03], [-.2, fl + .85, 1.08], mirror="z"), rod("benchLeg", "metal", .014, [0, fl, .7], [0, fl + .42, .7], 6, along={"n": 8, "from": [-4.3, 0, 0], "to": [3.9, 0, 0]}, mirror="z"),
        use("pilot", W + "seat", [5.75, fl, .5], {"w": .5, "h": .4, "back": .75, "d": .46, "pedestal": 1}, mirror="z"), box("panel", "trim", [.2, .5, 1.5], [6.75, 1.55, 0, 0, 0, 15]), box("pedestal", "trim", [.5, .55, .3], [6.5, fl + .27, 0]), rod("cyclic", "trim", .016, [6.25, fl, .5], [6.2, fl + .6, .5], 6, mirror="z"), rod("probe", "metal", .025, [7.6, 1.6, .2], [8.2, 1.6, .2], 6, mirror="z"), use("strobe", W + "lamp", [-7.94, 4.9, 0, 180, 0, 0], {"shape": "round", "r": .05}, {"lens": "lamp-red"}),
    ]
    return item("Tandem-rotor helicopter", "vehicle", "a heavy transport helicopter of the Chinook type (since 1962): two rotors of 18.3 m in line, turning against each other so that it needs no tail rotor, 30 m from tip to tip, the fuselage 15.5 m and 5.7 m high at the aft rotor -- the long square hold with seats along its walls and round windows, the ramp under the tail (open: let down to the ground), fuel in pods along its flanks, the tall aft pylon with an engine on either side, four legs, a hook for loads under the belly",
        {"paint": {"pick": ["#4a5140", "#5d6467", "#8d8468"]}, "glass": "glass", "trim": "plastic-black", "dark": "#1d1e1e", "seam": "#2b2e28", "metal": "aluminium", "gear": "aluminium", "floor": "#55585a", "blade": "#2a2a2c", "canvasm": "#8a3a2c", "cover": "upholstery-grey", "frame": "plastic-grey"}, parts, params={"open": 0}, era="1962-2030")


# ---- THE MOON ROCKET --------------------------------------------------------------------------------------------------
def moon_rocket():
    # THE SATURN V (1967-73), which carried men to the moon: 110.6 m, 2,900 t, three stages and the spacecraft; on the ground it
    # stood on its tail over the middle of its base: y 0 is the lip of the engines' bells.
    r1, r3, rs = 5.03, 3.3, 1.955
    band = lambda id_, m, r, y0, y1, n=0, first=0, r2=None: [lathe(id_, m, [[r + .012, y0], [(r2 or r) + .012, y1]], [0, 0, 0], arc=[360 / (2 * n) * (2 * k + first), 360 / (2 * n) * (2 * k + 1 + first)], sides=max(3, 48 // (2 * n))) for k in range(n)] if n else [lathe(id_, m, [[r + .012, y0], [(r2 or r) + .012, y1]], sides=48, caps=False)]
    ids = lambda ps: [{**p, "id": f"{p['id']}{k}"} for k, p in enumerate(ps)] if len(ps) > 1 else ps
    e = 4.45 * math.sqrt(.5)
    f1 = [[1.86, 0], [1.72, .7], [1.42, 1.9], [1.0, 3.1], [.56, 3.9], [.5, 4.2], [.62, 4.5], [.62, 5.6], [0, 5.6]]
    corrugate = lambda id_, r, y0, y1, n: [box(id_, "white", [.07, y1 - y0, .12], [[round((r + .02) * math.cos(2 * math.pi * k / n), 3), (y0 + y1) / 2, round((r + .02) * math.sin(2 * math.pi * k / n), 3), round(-360 * k / n, 2), 0, 0] for k in range(n)])]
    letters = lambda id_, s, r, y, h, a, mat, step: [p for k, c in enumerate(s) for t in [rad(a)] for p in text3(f"{id_}{k}", mat, c, h, [(r + .02) * math.cos(t), y - step * k, (r + .02) * math.sin(t)], (-math.sin(t) * -1, 0, math.cos(t) * -1), (0, 1, 0), (math.cos(t), 0, math.sin(t)), weight=.17, depth=.16)]
    y2, y3, yi, ya, ys, yc, yt = 42.1, 67.0, 72.6, 84.6, 85.5, 94.0, 98.9      # (where the second stage, the step in, the third, the ring, the adapter, the service module, the capsule begin)
    tower = [(yt + 3.35, .62), (yt + 6.4, .36)]
    parts = [
        # (the first stage: five engines, the four outer under cones with a fin to each; the heat shield, the tank)
        lathe("engine", "nozzle", f1, [[x, 0, z] for x, z in ((e, e), (e, -e), (-e, e), (-e, -e), (0, 0))], sides=28), ring("bellRib", "nozzle", 1.73, .05, [[x, y, z] for x, z in ((e, e), (e, -e), (-e, e), (-e, -e), (0, 0)) for y in (.72,)]),
        lathe("heatShield", "dark", [[0, 5.0], [r1 - .1, 5.0], [r1, 5.15], [r1, 5.6]], sides=48), lathe("fairing", "white", [[2.35, 3.9], [2.3, 4.6], [.35, 13.6], [0, 13.7]], [[x, 0, z] for x, z in ((e, e), (e, -e), (-e, e), (-e, -e))], sides=24), lathe("fairingFoot", "dark", [[1.9, 3.95], [2.35, 3.9]], [[x, 0, z] for x, z in ((e, e), (e, -e), (-e, e), (-e, -e))], sides=24, caps=False),
        plate("fin", "metal", [[5.9, 4.3], [9.3, 4.1], [9.3, 6.4], [6.0, 9.2]], .22, [[0, 0, 0, a, 0, 0] for a in (45, 135, 225, 315)]),
        lathe("stage1", "white", [[r1, 5.6], [r1, y2]], sides=48, caps=False), *ids(band("aftBlack", "black", r1, 5.6, 11.4, 4)), *ids(band("midBlack", "black", r1, 18.6, 24.6, 2)), *ids(band("foreBlack", "black", r1, 36.6, y2 - .1, 2, 1)), *corrugate("rib1", r1, 20.0, 23.6, 72), *corrugate("rib1b", r1, 37.6, 41.6, 72),
        *[lathe(f"seam{k}", "seam", [[r1, y], [r1 + .05, y + .05], [r1 + .05, y + .2], [r1, y + .25]], sides=48, caps=False) for k, y in enumerate((18.3, 24.7, 36.3, y2))], sweep("tunnel", "white", [[(r1 + .08) * math.cos(rad(8)), 12, (r1 + .08) * math.sin(rad(8))], [(r1 + .08) * math.cos(rad(8)), 36, (r1 + .08) * math.sin(rad(8))]], None, section=[.3, .5], up=[1, 0, 0], seg=1), *[p for a in (0, 180) for p in letters(f"usa{a}", "USA", r1, 34.5, 3.0, a + 45, "red", 3.75)],
        # (the second stage and the step in to the third, a cone with its black upper band)
        lathe("stage2", "white", [[r1, y2 + .2], [r1, y3]], sides=48, caps=False), *band("ring2", "black", r1, y2 + .5, y2 + 1.9), *corrugate("rib2", r1, y2 + 2.0, y2 + 7.4, 72), *[lathe(f"seam2{k}", "seam", [[r1, y], [r1 + .05, y + .05], [r1 + .05, y + .2], [r1, y + .25]], sides=48, caps=False) for k, y in enumerate((y2 + 7.5, y3 - 3.2, y3 - .25))], *letters("united", "USA", r1, y3 - 6.0, 2.2, 135, "red", 2.9), *letters("unitedB", "USA", r1, y3 - 6.0, 2.2, 315, "red", 2.9),
        lathe("step", "white", [[r1, y3], [r3, yi]], sides=48, caps=False), *band("stepBlack", "black", r3 + (r1 - r3) * .42, yi - (yi - y3) * .42, yi, r2=r3),
        # (the third stage, the instrument ring; the adapter with the lander in it, the service module and its bell hidden, the capsule)
        lathe("stage3", "white", [[r3, yi], [r3, ya]], sides=48, caps=False), *ids(band("black3", "black", r3, yi + .2, yi + 2.6, 4)), *corrugate("rib3", r3, ya - 3.0, ya - .1, 54), lathe("instrument", "black", [[r3 + .03, ya], [r3 + .03, ys]], sides=48, caps=False), *[lathe(f"seam3{k}", "seam", [[r3, y], [r3 + .05, y + .04], [r3 + .05, y + .14], [r3, y + .18]], sides=48, caps=False) for k, y in enumerate((yi - .05, ya - .1, ys))], *[box(f"motorPod{k}", "white", [.5, 1.9, .9], [(r3 + .18) * math.cos(a), yi + 1.7, (r3 + .18) * math.sin(a), -math.degrees(a), 0, 0]) for k, a in enumerate((rad(67), rad(247)))],
        lathe("adapter", "white", [[r3, ys + .1], [rs, yc]], sides=48, caps=False), rod("adapterSeam", "seam", .03, [r3 + .01, ys + .15, 0], [rs + .01, yc, 0], 4, at=[[0, 0, 0, a, 0, 0] for a in (45, 135, 225, 315)]), lathe("service", "silver", [[rs, yc], [rs, yt]], sides=40, caps=False), *[box("servicePanel", "white", [.04, 2.6, 1.1], [[round((rs + .0) * math.cos(a), 3), yc + 2.6, round((rs + .0) * math.sin(a), 3), round(-math.degrees(a), 1), 0, 0] for a in (rad(20), rad(110), rad(200), rad(290))])], lathe("thruster", "dark", [[.16, 0], [.05, .28], [0, .28]], [[round((rs + .1) * math.cos(a) - dz * math.sin(a), 3), yc + 3.4 + dy, round((rs + .1) * math.sin(a) + dz * math.cos(a), 3), round(-math.degrees(a), 1), rx, 0] for a in (rad(65), rad(155), rad(245), rad(335)) for dy, dz, rx in ((-.36, 0, 0), (.36, 0, 180), (0, .36, -90), (0, -.36, 90))], sides=10),
        lathe("capsule", "white", [[rs, yt], [rs, yt + .25], [.55, yt + 3.2], [.4, yt + 3.4], [0, yt + 3.45]], sides=36), box("hatch", "seam", [.05, .9, .8], [round(rs - .78, 3), yt + 1.55, 0, 0, 0, 25.4]), rod("capsuleWindow", "glass", .14, [0, 0, 0], [.05, 0, 0], 12, at=[[round((rs - .8) * math.cos(a), 3), yt + 1.75, round((rs - .8) * math.sin(a), 3), round(-math.degrees(a), 1), 0, 25.4] for a in (rad(38), rad(-38))]),
        # (the escape tower that could pull the capsule away: the lattice, the motor with its four slanted nozzles, the pointed cap)
        *[rod("towerLeg", "red", .05, [tower[0][1], tower[0][0] - .84, tower[0][1]], [tower[1][1], tower[1][0], tower[1][1]], 6, at=[[0, 0, 0, a, 0, 0] for a in (0, 90, 180, 270)])], *[rod(f"towerTie{k}", "red", .03, [w, y, w], [w, y, -w], 5, at=[[0, 0, 0, a, 0, 0] for a in (0, 90, 180, 270)]) for k, (y, w) in enumerate(((yt + 3.9, .575), (yt + 5.1, .47)))], *[rod(f"towerX{k}", "red", .025, [w0, y0, w0], [w1, y1, -w1], 5, at=[[0, 0, 0, a, 0, 0] for a in (0, 90, 180, 270)]) for k, (y0, w0, y1, w1) in enumerate(((yt + 3.9, .575, yt + 5.1, .47), (yt + 5.1, .47, yt + 6.35, .36)))],
        lathe("escapeMotor", "white", [[.5, yt + 6.3], [.5, yt + 6.9], [.33, yt + 7.2], [.33, yt + 10.3], [.28, yt + 10.9], [.06, yt + 11.5], [.05, 110.6], [0, 110.6]], sides=18), lathe("escapeNozzle", "dark", [[.2, 0], [.09, .5], [0, .5]], [[.5 * math.cos(a), yt + 6.5, .5 * math.sin(a), round(-math.degrees(a), 1), 0, 30] for a in (rad(45), rad(135), rad(225), rad(315))], sides=10), *band("escapeBand", "red", .33, yt + 9.6, yt + 10.0),
    ]
    return item("Moon rocket", "vehicle", "a moon rocket of the Saturn V type (1967-73), the one that took the first men to the moon in July 1969: 110.6 m high, 2,900 tonnes, 10 m thick -- the first stage on five great engines, the outer four under cones with a fin to each, burnt out in two and a half minutes; the second stage of the same width, the cone in to the third; over it the adapter that held the lander, the silver service module, the capsule for three, and the red lattice of the escape tower; white with black bands by which its roll could be seen from the ground",
        {"white": "paint-white", "black": "paint-black", "red": "#b3282a", "metal": "#b9bdc0", "silver": "aluminium", "nozzle": "#57524e", "dark": "#232426", "seam": "#8f9397", "glass": "glass"}, parts, era="1967-1973", region="Florida")


# ---- THE HOT-AIR BALLOON ------------------------------------------------------------------------------------------------
def hot_air_balloon():
    # A SPORT BALLOON (1960-): 2,800 m3 of hot air in a nylon envelope 17 m across, 22 m from basket to crown, a wicker basket for
    # four; the burner on its frame over their heads. Made of gores, each a colour of its own.
    n, y0 = 16, 4.4
    prof = [[1.55, y0], [2.5, y0 + 1.6], [4.2, y0 + 3.9], [6.3, y0 + 6.7], [7.9, y0 + 9.6], [8.5, y0 + 12.0], [8.2, y0 + 14.2], [6.9, y0 + 16.2], [4.6, y0 + 17.6], [2.0, y0 + 18.25], [0, y0 + 18.35]]
    hx, hz, top = .78, .58, 1.12                             # (the basket's half length and half breadth, its rim)
    corners = [(x, z) for x in (-hx, hx) for z in (-hz, hz)]
    skirt = [[1.2, y0 - 1.15], [1.55, y0]]
    parts = [
        *[lathe(f"gore{k}", ("colA", "colB")[k % 2] if k % 4 != 3 else "colC", prof, [0, 0, 0], arc=[360 / n * k, 360 / n * (k + 1)], sides=4, smooth=True, double=True) for k in range(n)], lathe("skirt", "colA", skirt, sides=32, caps=False, double=True), ring("mouthHoop", "ropem", 1.55, .03, [0, y0, 0]), ring("skirtHoop", "ropem", 1.2, .02, [0, y0 - 1.15, 0]),
        *[sweep(f"tape{k}", "ropem", [[round((r + .02) * math.cos(a), 3), y, round((r + .02) * math.sin(a), 3)] for r, y in prof[:-1]], .022, sides=4, seg=1) for k in range(n) for a in [2 * math.pi * k / n]], lathe("crown", "colC", [[1.5, y0 + 18.33], [0, y0 + 18.42]], sides=24),
        # (the basket of wicker on its runners: walls, the leather-bound rim, the suede foot; gas bottles in the corners)
        *[box("wall", "wicker", [2 * hx, top - .1, .05], [0, .1 + (top - .1) / 2, hz], mirror="z"), box("wallEnd", "wicker", [.05, top - .1, 2 * hz - .05], [[s * (hx - .025), .1 + (top - .1) / 2, 0] for s in (1, -1)]), box("floor", "wood", [2 * hx - .1, .05, 2 * hz - .05], [0, .12, 0]), box("runner", "wood", [2 * hx, .1, .07], [[0, .05, z] for z in (-.42, 0, .42)])],
        sweep("rim", "leather", [[-hx, top, -hz], [hx, top, -hz], [hx, top, hz], [-hx, top, hz]], .05, closed=True, seg=1, sides=8), box("weave", "wood", [2 * hx + .01, .03, .065], [[0, y, hz] for y in (.36, .62, .88)], mirror="z"), box("weaveEnd", "wood", [.065, .03, 2 * hz], [[s * (hx - .025), y, 0] for s in (1, -1) for y in (.36, .62, .88)]), box("foot", "leather", [2 * hx + .03, .16, .07], [0, .19, hz], mirror="z"), box("footEnd", "leather", [.07, .16, 2 * hz + .03], [[s * (hx - .02), .19, 0] for s in (1, -1)]), box("step", "dark", [.22, .1, .08], [[-.2, .5, hz + .0], [.2, .78, hz]]),
        lathe("gasBottle", "metal", [[.13, 0], [.15, .05], [.15, .78], [.1, .88], [.05, .9], [.05, .98], [0, .98]], [[s * .56, .145, z] for s in (1, -1) for z in (-.37, .37)], sides=14),
        # (four padded uprights, the burner's frame with its two coils, the wires up to the mouth; the hoses; the instruments)
        *[rod(f"upright{k}", "leather", .03, [x, top, z], [x * .74, 2.25, z * .74], 8) for k, (x, z) in enumerate(corners)], sweep("frame", "metal", [[-hx * .74, 2.25, -hz * .74], [hx * .74, 2.25, -hz * .74], [hx * .74, 2.25, hz * .74], [-hx * .74, 2.25, hz * .74]], .025, closed=True, seg=1, sides=8), rod("frameBar", "metal", .02, [-hx * .74, 2.25, 0], [hx * .74, 2.25, 0], 8),
        lathe("burner", "metal", [[.05, 2.2], [.08, 2.25], [.15, 2.3], [.15, 2.36], [0, 2.36]], [[x, 0, 0] for x in (-.2, .2)], sides=14), sweep("coil", "metal", [[.15 * math.cos(a * .7), 2.37 + .0065 * a, .15 * math.sin(a * .7)] for a in range(46)], .014, sides=5, seg=1, at=[[-.2, 0, 0], [.2, 0, 0]]), rod("blastLever", "red", .012, [-.2, 2.22, .06], [-.2, 2.12, .24], 6), sweep("hose", "dark", [[.56, 1.12, .37], [.52, 1.5, .38], [.5, 2.0, .38], [.2, 2.22, .05]], .014, sides=6, seg=3), sweep("hoseB", "dark", [[-.56, 1.12, -.37], [-.52, 1.5, -.38], [-.5, 2.0, -.38], [-.2, 2.22, -.05]], .014, sides=6, seg=3),
        *[rod(f"wire{k}", "dark", .007, [x * .74, 2.26, z * .74], [1.55 * math.cos(a), y0, 1.55 * math.sin(a)], 4) for x, z in corners for d in (-22.5, 0, 22.5) for a in [math.atan2(z, x) + 0 * d + rad(d) * .9] for k in [int(round(math.degrees(a))) % 360]], rod("ventLine", "red", .008, [.1, 1.5, -.3], [.1, y0 + 18.3, 0], 4), box("instrument", "dark", [.14, .18, .05], [.1, 1.3, hz - .06]), box("instrumentStrap", "leather", [.03, .2, .02], [.1, 1.16, hz - .05]),
    ]
    return item("Hot-air balloon", "vehicle", "a sport balloon as flown since ~1960 (the first balloon carried men over Paris in 1783): an envelope of coloured nylon gores 17 m across holding 2,800 cubic metres of hot air, 23 m from the ground to its crown, a skirt at its open mouth; under it on wires the burner's frame with two coiled burners, and the wicker basket for four with its leather rim, its gas bottles in the corners, the red line to the vent in the crown",
        {"colA": {"pick": ["#c23a2e", "#2f62a8", "#e0a52a", "#3f8a54"]}, "colB": {"pick": ["#f0e3c0", "#f2c94c", "#ece9df"]}, "colC": {"pick": ["#24406e", "#7a2c5a", "#d9762b"]}, "ropem": "#3a3634", "wicker": "wicker", "wood": "oak", "leather": "leather", "metal": "aluminium", "dark": "#1d1e1e", "red": "#b3282a"}, parts, era="1960-2030")


WHERE = "modern/air/"
MADE = {"concorde": concorde, "tandem-helicopter": tandem_helicopter, "moon-rocket": moon_rocket, "hot-air-balloon": hot_air_balloon}


def write_all():
    for name, make in MADE.items(): write(WHERE + name, make(), "air")

GROUPS = {"air": "aircraft"}
