"""THE POWER IN THE LAND (2026-12-01; docs/modern.md): what carries and makes the electricity of the modern countryside --
the wooden utility pole of every village street, the steel lattice pylon of the high-voltage line, the wind turbine,
the solar array on its frames. Origin on the ground under the middle; a line runs along x (the pole's and pylon's arms
lie across it, along z); the turbine faces +x (its rotor in the yz plane), the panels face +z (the sun's side).
The wires themselves are not drawn: they belong to the line between two of these, not to either.

And what makes it and passes it on (2027-01-01): the offshore wind turbine on its monopile, the cooling tower, the coal-fired
power station with two of them, the substation with its transformer."""
import math
from kit import item, box, rod, lathe, loft, sphere, sweep, plate, use, across, write

GROUPS = {"energy": "energy"}


def insulator(id_, mat, at, n=3, r=0.07, pitch=0.06, sides=10, **k):
    # (a stack of n porcelain sheds on a pin: lathe discs one over another; at = its foot)
    prof = []
    for i in range(n):
        y = i * pitch
        prof += [[0.025, y], [r, y + pitch * 0.35], [0.025, y + pitch * 0.7]]
    prof += [[0.025, n * pitch], [0.0, n * pitch]]
    return lathe(id_, mat, [[0.0, 0.0]] + prof, at, sides=sides, caps=True, **k)


def utility_pole():
    # A WOODEN UTILITY POLE: the creosoted pole, 9 m out of the ground, a crossarm near its top with three pin
    # insulators, two braces under it; `transformer` 1 the grey pole-top can on its bracket below the arm
    H = 9.0
    return item("Utility pole", "infrastructure",
        "a wooden utility pole of the village street and the country lane, 9 m: the creosoted pole tapering to its top, the crossarm across the line (along z) with three porcelain pin insulators, two flat braces under it; `transformer` 1 the grey drum of a pole-top transformer on its bracket, its bushings up (the wires between poles are not part of it)",
        {"pole": "#5b4636", "arm": "#6a5240", "porcelain": "#e9e6dd", "can": "plastic-grey", "steel": "steel"}, [
            rod("pole", "pole", 0.14, [0, 0, 0], [0, H, 0], 12, r0=0.15, r1=0.11),
            box("crossarm", "arm", [0.1, 0.1, 2.2], [0.17, H - 0.45, 0]),
            rod("braces", "steel", 0.015, [0.13, H - 1.15, 0], [0.17, H - 0.5, 0.75], 4, mirror="z"),
            insulator("insulators", "porcelain", [[0.17, H - 0.4, -0.95], [0.17, H - 0.4, 0.95], [0.17, H - 0.4, 0.3]]),
            insulator("pinTop", "porcelain", [0, H - 0.01, 0]),
            box("bracket", "steel", [0.5, 0.08, 0.08], [-0.33, H - 2.2, 0], when="transformer"),
            rod("can", "can", 0.32, [-0.55, H - 3.0, 0], [-0.55, H - 2.05, 0], 14, when="transformer"),
            insulator("bushings", "porcelain", [[-0.55, H - 2.05, -0.12], [-0.55, H - 2.05, 0.12]], n=2, r=0.045, when="transformer"),
        ], params={"transformer": {"pick": [0, 1]}}, era="1880-2030")


def power_pylon():
    # A LATTICE PYLON of a high-voltage line, 32 m: four angle-steel legs leaning in from a 7 m square base to a 1.8 m
    # waist at 24 m, the body above, braced on every face by crossing diagonals panel by panel; three crossarms
    # (along z, the line along x) with their insulator strings hanging, the earth-wire peak on top; concrete footings
    H0, W0, Hw, Ww, Ht = 0.0, 3.5, 24.0, 0.9, 32.0
    half = lambda y: W0 + (Ww - W0) * (y - H0) / (Hw - H0) if y <= Hw else Ww   # (a leg's distance from the axis at y)
    parts = [box("footings", "concrete", [1.0, 0.4, 1.0], [[s * W0, 0.2, t * W0] for s in (-1, 1) for t in (-1, 1)])]
    for i, (s, t) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        parts.append(rod(f"leg{i}", "steel", 0.09, [s * W0, 0.3, t * W0], [s * Ww, Hw, t * Ww], 4))
        parts.append(rod(f"top{i}", "steel", 0.07, [s * Ww, Hw, t * Ww], [s * Ww, Ht, t * Ww], 4))
    levels = [0.4, 5.0, 9.6, 14.0, 18.2, 21.6, 24.0, 28.0, 32.0]
    for k in range(len(levels) - 1):
        y0, y1 = levels[k], levels[k + 1]
        h0, h1 = half(y0), half(y1)
        # (each face's two diagonals: on the +z face from (-h0, y0) to (h1, y1) and back; the -z face by mirror; the x
        #  faces likewise)
        parts.append(rod(f"braceZ{k}", "steel", 0.035, [-h0, y0, h0], [h1, y1, h1], 4, mirror="z"))
        parts.append(rod(f"braceZb{k}", "steel", 0.035, [h0, y0, h0], [-h1, y1, h1], 4, mirror="z"))
        parts.append(rod(f"braceX{k}", "steel", 0.035, [h0, y0, -h0], [h1, y1, h1], 4, mirror="x"))
        parts.append(rod(f"braceXb{k}", "steel", 0.035, [h0, y0, h0], [h1, y1, -h1], 4, mirror="x"))
        parts.append(box(f"girth{k}", "steel", [2 * h1, 0.08, 0.08], [0, y1, h1], mirror="z"))
    # (the crossarms: tapering lattice beams across the line, each end with a string of discs hanging down)
    for j, (y, L) in enumerate(((Hw, 7.5), (28.0, 6.5), (Ht, 5.5))):
        parts.append(box(f"arm{j}", "steel", [2 * Ww + 0.2, 0.7, 2 * L], [0, y - 0.35, 0]))
        parts.append(rod(f"string{j}", "glass-green", 0.12, [0, y - 0.7, L - 0.3], [0, y - 3.0, L - 0.3], 10, mirror="z"))
        parts.append(rod(f"clamp{j}", "steel", 0.05, [-0.3, y - 3.0, L - 0.3], [0.3, y - 3.0, L - 0.3], 6, mirror="z"))
    parts.append(rod("peak", "steel", 0.08, [0, Ht, 0], [0, Ht + 3.5, 0], 6))
    parts.append(box("earthArm", "steel", [0.3, 0.2, 1.4], [0, Ht + 3.4, 0]))
    return item("Power pylon", "infrastructure",
        "a steel lattice pylon of a high-voltage line, 35.5 m to its earth-wire peak: four legs leaning in from a 7 m square on their concrete footings to the waist at 24 m, the straight body above, every face braced by crossing diagonals panel by panel and girths at each level; three crossarms across the line (along z) with the green glass insulator strings hanging from both ends (the conductors between pylons are not part of it)",
        {"steel": "steel-blue", "concrete": "concrete", "glass-green": "glass-green"}, parts, era="1928-2030")


def wind_turbine():
    # A WIND TURBINE, the hub 60 m up: the white tubular tower tapering on its foundation, the nacelle, the spinner,
    # three blades in the yz plane facing +x (the wind's side), each a loft root to tip, turned 120 degrees apart
    Hh, R = 60.0, 40.0
    blade = [[0.0, 0.6, -0.6, 0.6], [2.5, 1.6, -0.5, 0.5], [12.0, 1.3, -0.3, 0.3], [28.0, 0.8, -0.15, 0.15], [R, 0.2, -0.05, 0.05]]
    parts = [lathe("foundation", "concrete", [[0, 0], [5.5, 0], [5.5, 0.4], [2.4, 0.6], [0, 0.6]], [0, 0, 0], sides=24, caps=True),
             lathe("tower", "paint-white", [[0, 0.6], [2.2, 0.6], [1.3, Hh - 2.0], [0, Hh - 2.0]], [0, 0, 0], sides=24, caps=True),
             loft("nacelle", "paint-white", [[-6.5, 1.4, Hh - 2.2, Hh + 1.4], [0.0, 1.7, Hh - 2.3, Hh + 1.6], [2.5, 1.4, Hh - 1.8, Hh + 1.2]], 0.6, caps=True),
             lathe("spinner", "paint-white", [[0, 0], [1.5, 0], [1.4, 1.2], [0.8, 2.6], [0, 3.2]], [2.3, Hh, 0, 0, 0, -90], sides=20, caps=True),
             box("hatch", "plastic-grey", [0.08, 2.1, 0.9], [2.19, 1.65, 0])]
    for k in range(3):
        parts.append(loft(f"blade{k}", "paint-white", blade, 0.1, caps=True, at=[3.1, Hh, 0, 0, 120 * k, 90]))
    return item("Wind turbine", "infrastructure",
        "a three-bladed wind turbine, its hub 60 m up and its blades 40 m long: the white tubular steel tower tapering from its concrete foundation, the door at its foot, the nacelle on top with the spinner at its +x end, the three blades in the yz plane 120 degrees apart, broad at the root and thin at the tip (it faces +x: turn it into the wind)",
        {"paint-white": "paint-white", "concrete": "concrete", "plastic-grey": "plastic-grey"}, parts, era="1990-2030")


def solar_array():
    # A SOLAR ARRAY: two rows of six panels on galvanised frames, tilted 30 degrees to face +z, their dark cells in a
    # silver frame; the legs, the rails under them
    parts = []
    tilt = 30.0
    for r, z in enumerate((-1.6, 1.6)):
        parts.append(box(f"panels{r}", "cells", [1.0, 0.04, 1.7], [[x, 1.25, z, 0, tilt, 0] for x in [-2.75 + 1.1 * i for i in range(6)]]))
        # (the two rails under the panels, tilted with them, 0.75 m up and down the slope from the middle -- a panel's
        #  local z runs down the slope (y -sin, z +cos), its normal up and out (y +cos, z +sin); the legs to the rails)
        sn, cs = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))
        rl = [[0, round(1.25 - 0.05 * cs - s_ * sn, 4), round(z - 0.05 * sn + s_ * cs, 4), 0, tilt, 0] for s_ in (-0.75, 0.75)]
        parts.append(box(f"rails{r}", "steel", [6.8, 0.06, 0.06], rl))
        parts.append(rod(f"legsBack{r}", "steel", 0.035, [0, 0, rl[0][2]], [0, rl[0][1], rl[0][2]], 6, at=[[-3.0, 0, 0], [0, 0, 0], [3.0, 0, 0]]))
        parts.append(rod(f"legsFront{r}", "steel", 0.035, [0, 0, rl[1][2]], [0, rl[1][1], rl[1][2]], 6, at=[[-3.0, 0, 0], [0, 0, 0], [3.0, 0, 0]]))
    return item("Solar array", "infrastructure",
        "a ground-mounted solar array: two rows of six panels (1 x 1.7 m, their dark cells in a silver frame) on galvanised rails and legs, tilted to face +z, the sun's side",
        {"cells": "#1d2738", "steel": "aluminium"}, parts, era="1990-2030")


def offshore_turbine():
    # AN OFFSHORE WIND TURBINE of some 8 MW: the sea's surface SEA over its foot; a monopile 7 m thick, the yellow transition
    # piece over it with its platform and boat landing, the tower, the hub 110 m over the sea, blades of 82 m
    SEA, R = 20.0, 82.0
    deck, Hh = SEA + 17.0, SEA + 110.0
    blade = [[0.0, 1.7, -1.7, 1.7], [4.0, 1.9, -1.6, 1.6], [16.0, 2.9, -0.75, 0.75], [34.0, 2.1, -0.45, 0.45], [60.0, 1.3, -0.25, 0.25], [R - 3, 0.6, -0.12, 0.12], [R, 0.1, -0.03, 0.03]]
    ringed = lambda r, n: [[r * math.cos(2 * math.pi * i / n), 0, r * math.sin(2 * math.pi * i / n)] for i in range(n)]
    parts = [lathe("scour", "rock", [[0, 0], [13.0, 0], [10.0, 1.2], [3.4, 1.8], [0, 1.8]], [0, 0, 0], sides=18, faceted=True),
             lathe("monopile", "pile", [[0, 0], [3.5, 0], [3.5, SEA - 2], [0, SEA - 2]], [0, 0, 0], sides=28),
             lathe("transition", "yellow", [[0, SEA - 2], [3.7, SEA - 2], [3.7, deck - 1.4], [3.2, deck - .4], [0, deck - .4]], [0, 0, 0], sides=28),
             lathe("platform", "steel", [[0, deck - .4], [6.3, deck - .4], [6.3, deck], [0, deck]], [0, 0, 0], sides=24),
             lathe("platformRail", "yellow", [[6.18, -.03], [6.24, -.03], [6.24, .03], [6.18, .03], [6.18, -.03]], [[0, deck + 1.1, 0], [0, deck + .55, 0]], sides=24, caps=False),
             rod("platformPost", "yellow", 0.035, [0, deck, 0], [0, deck + 1.1, 0], 6, at=ringed(6.21, 20)),
             *[rod(f"bracket{i}", "yellow", 0.16, [3.6 * c, deck - 3.6, 3.6 * s], [5.9 * c, deck - .35, 5.9 * s], 8) for i, (c, s) in enumerate((x[0], x[2]) for x in ringed(1, 8))],
             # (the boat landing: two fenders a crew boat pushes its bow against, the ladder between them)
             rod("fender", "yellow", 0.28, [5.0, SEA - 3.5, 1.1], [5.0, SEA + 6.5, 1.1], 12, mirror="z"),
             rod("fenderArm", "yellow", 0.18, [3.5, 0, 1.0], [5.0, 0, 1.1], 8, at=[[0, SEA - 1.2, 0], [0, SEA + 2.5, 0], [0, SEA + 6.0, 0]], mirror="z"),
             rod("ladder", "yellow", 0.04, [4.55, SEA - 2, 0.25], [4.55, deck + 1.1, 0.25], 6, mirror="z"),
             box("rungs", "yellow", [0.04, 0.04, 0.5], [4.55, 0, 0], along={"n": 60, "from": [0, SEA - 1.8, 0], "to": [0, deck - .1, 0]}),
             rod("ladderTie", "yellow", 0.05, [3.5, 0, 0.25], [4.55, 0, 0.25], 6, at=[[0, SEA + 1, 0], [0, SEA + 7, 0], [0, SEA + 13, 0]], mirror="z"),
             rod("cable", "pile", 0.2, [-3.9, 1.0, 0.9], [-3.9, SEA + 9, 0.9], 8, mirror="z"), box("cableClamp", "yellow", [0.5, 0.2, 2.4], [[-3.85, SEA + 3, 0], [-3.85, SEA + 8.5, 0], [-3.85, 8, 0]]),
             lathe("tower", "white", [[0, deck], [3.1, deck], [3.1, deck + .3], [2.0, Hh - 3.2], [0, Hh - 3.2]], [0, 0, 0], sides=32),
             box("door", "grey", [0.12, 2.3, 1.1], [3.08, deck + 1.35, 0]),
             rod("davit", "yellow", 0.14, [-5.2, deck, 2.2], [-5.2, deck + 3.4, 2.2], 10), rod("davitArm", "yellow", 0.1, [-5.2, deck + 3.3, 2.2], [-7.6, deck + 3.9, 2.9], 8),
             # (the nacelle, the winching deck at its back, the coolers, the hub with its spinner)
             loft("nacelle", "white", [[-13.0, 3.2, Hh - 3.2, Hh + 3.4], [-4.0, 3.6, Hh - 3.5, Hh + 3.8], [4.5, 3.0, Hh - 2.8, Hh + 3.0]], 1.1),
             box("winchDeck", "red", [6.0, 0.25, 6.6], [-10.2, Hh + 3.72, 0]), rod("winchRail", "red", 0.05, [-13.1, Hh + 4.9, 3.25], [-7.3, Hh + 4.9, 3.25], 6, mirror="z"),
             rod("winchRailBack", "red", 0.05, [-13.1, Hh + 4.9, -3.25], [-13.1, Hh + 4.9, 3.25], 6),
             rod("winchPost", "red", 0.05, [0, Hh + 3.8, 3.25], [0, Hh + 4.9, 3.25], 6, along={"n": 4, "from": [-13.1, 0, 0], "to": [-7.3, 0, 0]}, mirror="z"),
             sphere("light", "lamp-red", 0.3, [-5.0, Hh + 3.95, 1.0], sides=8, mirror="z"),
             lathe("hub", "white", [[0, 0], [2.6, 0], [2.9, 1.2], [2.9, 4.0], [2.1, 5.4], [0, 6.3]], [4.3, Hh, 0, 0, 0, -90], sides=24)]
    for k in range(3):
        parts.append(loft(f"blade{k}", "white", blade, 3.0, at=[6.8, Hh, 0, 0, 120 * k, 90]))
    return item("Offshore wind turbine", "infrastructure",
        "an offshore wind turbine of about 8 MW (the North Sea's since 2015), its foot on the seabed and the water 20 m up it: a steel monopile 7 m thick in its rock scour bed, the yellow transition piece with the boat landing -- two fenders and the ladder between them -- and the railed platform at the tower's door, the two cables up from the seabed, the davit crane; the hub 110 m over the sea, three blades of 82 m, the nacelle with its red winching deck for the helicopter. It faces +x",
        {"white": "paint-white", "yellow": "#e3b322", "pile": "#5b5147", "rock": "#6c6d6a", "steel": "steel", "grey": "plastic-grey", "red": "#b8352b", "lamp-red": "lamp-red"},
        parts, markers=[{"role": "waterline", "at": [0, SEA, 0], "data": {"draught": SEA}}], era="2002-2030")


def cooling_tower():
    # A NATURAL-DRAUGHT COOLING TOWER, 120 m: a shell of concrete 20 cm thick, a hyperbola turned about its axis, its waist at
    # three quarters of its height; it stands on raking columns, the air drawn in between them over the falling water
    H, rim, waist, yw, b, n = 120.0, 9.0, 26.0, 90.0, 55.5, 40
    rad = lambda y: waist * math.sqrt(1 + ((y - yw) / b) ** 2)
    ys = [rim + (H - rim) * i / 16 for i in range(17)]
    t = lambda y: 0.9 if y == rim else 0.3
    r0, r1 = rad(0) + .4, rad(rim) - .45
    foot = lambda r, y, a: [r * math.cos(math.radians(a)), y, r * math.sin(math.radians(a))]
    return item("Cooling tower", "infrastructure",
        "a power station's natural-draught cooling tower, 120 m high: a thin concrete shell in the shape of a hyperboloid, 92 m across at its foot, 52 at the waist and 59 at the mouth, standing on forty pairs of raking columns in its round basin; the warm water falls through the packing behind the columns and the air it heats rises through the open shell, drawing the cool air in below. A stair rail runs up the shell to the red lights at the rim (the cloud over it is not part of it)",
        {"shell": {"pick": ["#b9b7af", "#aeaca4", "#c3c0b6"]}, "concrete": "concrete", "pack": "#4a5154", "water": "#4f7282", "steel": "steel", "lamp-red": "lamp-red"}, [
            lathe("basinWall", "concrete", [[r0 + 2.2, 0], [r0 + 2.2, 1.4], [r0 + 1.8, 1.4], [r0 + 1.8, 0]], [0, 0, 0], sides=64, caps=False),
            lathe("water", "water", [[0, 0], [r0 + 1.9, 0], [r0 + 1.9, 0.9], [0, 0.9]], [0, 0, 0], sides=64),
            lathe("packing", "pack", [[0, 5.2], [r1 - 2.0, 5.2], [r1 - 2.0, 11.0], [0, 11.0]], [0, 0, 0], sides=48),
            rod("packingPosts", "concrete", 0.35, [0, 0.5, 0], [0, 5.4, 0], 6, at=[foot(r, 0, 360 * i / k) for r, k in ((38, 24), (22, 14), (7, 5)) for i in range(k)]),
            *[rod(f"column{s}", "concrete", 0.42, foot(r0, 0, 360 * i / n), foot(r1, rim + .35, 360 * (i + s * .5) / n), 8) for s in (1, -1) for i in range(n)],
            lathe("shell", "shell", [[rad(y), y] for y in ys] + [[rad(H) + .5, H], [rad(H) + .5, H + 1.0], [rad(H) - t(H), H + 1.0]] + [[rad(y) - t(y), y] for y in ys[::-1]] + [[rad(rim), rim]], [0, 0, 0], sides=72, caps=False),
            sweep("stairRail", "steel", [[rad(y) + .25, y, 0] for y in ys] + [[rad(H) + .8, H + 1.2, 0]], 0.18, sides=4, seg=1),
            sphere("light", "lamp-red", 0.5, [foot(rad(H) + .25, H + 1.3, a) for a in (45, 135, 225, 315)], sides=8)],
        era="1918-2030")


def power_station():
    # A COAL-FIRED POWER STATION with two cooling towers. Along x from the towers: the turbine hall, the bunker bay, the boiler
    # houses (the tallest: a boiler hangs in each from its roof), the flue-gas ducts through the precipitators, the chimney;
    # the coal comes from the yard (+z) up the long gallery, no steeper than coal will lie on a belt, to the bunkers' head
    def E(id_, mat, x, y, z):
        return box(id_, mat, [x[1] - x[0], y[1] - y[0], z[1] - z[0]], [(x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2])
    def gallery(id_, a, b, legs):
        """a conveyor's gallery from a to b (its middle line), on trestles at the shares `legs` of its way"""
        L, run = math.dist(a, b), math.hypot(b[0] - a[0], b[2] - a[2])
        mid, tr = [(p + q) / 2 for p, q in zip(a, b)], [[p + (q - p) * t for p, q in zip(a, b)] for t in legs]
        yaw = math.degrees(math.atan2(-(b[2] - a[2]), b[0] - a[0]))
        side = [-(b[2] - a[2]) / run, (b[0] - a[0]) / run]
        return [box(id_, "clad2", [L, 3.2, 3.6], [*mid, yaw, 0, math.degrees(math.atan2(b[1] - a[1], run))]),
                *[rod(f"{id_}Leg{i}{k}", "dark", 0.3, [x + k * 2.6 * side[0], 0, z + k * 2.6 * side[1]], [x + k * 1.2 * side[0], y - 1.5, z + k * 1.2 * side[1]], 8) for i, (x, y, z) in enumerate(tr) for k in (-1, 1)]]
    two, four = (-26, 26), (-37, -17, 17, 37)   # (the two units; their precipitators)
    parts = [use("tower", "modern/energy/cooling-tower", [[-120, 0, -62], [-120, 0, 62, 180, 0, 0]]),
             E("yard", "asphalt", (-62, 140), (0, .05), (-75, 75)),
             E("turbineHall", "clad", (-40, -8), (0, 27), (-62, 62)), E("turbinePlinth", "concrete", (-40.4, -7.9), (0, 4), (-62.4, 62.4)), E("turbineRoof", "roof", (-41, -7.8), (27, 28), (-63, 63)),
             E("turbineVent", "roof", (-27, -21), (28, 30.5), (-52, 52)), E("hallGlass", "glass", (-40.3, -39.9), (8, 21), (-58, 58)),
             box("hallMullion", "roof", [0.3, 13, 0.5], [-40.35, 14.5, 0], along={"n": 30, "from": [0, 0, -57.9], "to": [0, 0, 57.9]}),
             E("bunkerBay", "clad2", (-8, 4), (0, 48), (-50, 50)), E("bunkerRoof", "roof", (-8.4, 4.1), (48, 49), (-50.4, 50.4)),
             E("bunkerHead", "clad2", (-7, 3), (49, 58), (-48, 56)), E("bunkerHeadRoof", "roof", (-7.3, 3.3), (58, 58.6), (-48.3, 56.3)),
             box("boilerHouse", "clad", [42, 72, 42], [[25, 36, z] for z in two]), E("boilerLink", "clad2", (4.5, 40), (0, 56), (-5, 5)),
             box("boilerRoof", "roof", [43.2, 1.2, 43.2], [[25, 72.6, z] for z in two]), box("boilerBand", "band", [42.4, 6, 42.4], [[25, 65, z] for z in two]),
             box("boilerStair", "clad2", [6, 76, 5.2], [[31, 38, z] for z in (-49.5, 49.5)]), box("boilerVent", "roof", [20, 3, 5], [[25, 74.6, z] for z in two]),
             box("ductIn", "steel", [14, 7, 9], [[52.5, 22, z] for z in four]), box("precipitator", "steel", [26, 16, 15], [[72, 20, z] for z in four]),
             plate("hopper", "steel", [[-6, 0], [6, 0], [1.0, -7], [-1.0, -7]], 13, [[x, 12, z] for x in (65.5, 78.5) for z in four]),
             rod("precipitatorLeg", "dark", 0.45, [0, 0, 0], [0, 12.2, 0], 8, at=[[x, 0, z + d] for x in (59.5, 72, 84.5) for z in four for d in (-7, 7)]),
             box("rectifier", "dark", [3, 2, 3], [[x, 29, z] for x in (66, 78) for z in four]),
             box("ductOut", "steel", [10, 7, 9], [[89.5, 22, z] for z in four]), box("flueMain", "steel", [8, 8, 92], [98, 22, 0]), box("flueToStack", "steel", [20, 8, 9], [110, 22, 0]),
             rod("flueLeg", "dark", 0.5, [0, 0, 0], [0, 18.2, 0], 8, at=[[98, 0, z] for z in (-42, -26, -8, 8, 26, 42)]),
             lathe("chimney", "shell", [[0, 0], [9.5, 0], [6.0, 90], [4.6, 170], [0, 170]], [124, 0, 0], sides=32),
             *[lathe(f"chimneyBand{i}", "red", [[6.0 - 1.4 * (y - 90) / 80 + .08, y], [6.0 - 1.4 * (y - 75) / 80 + .08, y + 15]], [124, 0, 0], sides=32, caps=False) for i, y in enumerate((95, 125, 154.9))],
             lathe("chimneyFlue", "dark", [[0, 170], [3.6, 170], [3.6, 173], [0, 173]], [124, 0, 0], sides=24),
             lathe("chimneyGallery", "steel", [[4.5, 0], [7.2, 0], [7.2, 1.2], [7.1, 1.2], [7.1, .2], [4.5, .2], [4.5, 0]], [[124, 88.8, 0], [124, 148, 0]], sides=32, caps=False),
             # (the coal: its heaps, the belt along them, the transfer tower, the gallery to the bunkers' head)
             E("coalYard", "concrete", (14, 130), (0, .12), (88, 172)),
             loft("coal", "coal", [[18, 1.0, .1, .6, .3], [30, 15, .1, 11, .8], [114, 15, .1, 11, .8], [126, 1.0, .1, .6, .3]], 0.05, seg=1, at=[[0, 0, 108], [0, 0, 150]]),
             E("transferTower", "clad2", (-7, 3), (0, 18), (175, 185)), E("transferRoof", "roof", (-7.4, 3.4), (18, 18.6), (174.6, 185.4)),
             *gallery("conveyorLow", [122, 2.2, 180], [2, 10, 180], (.25, .5, .75)), *gallery("conveyor", [-2, 13, 176], [-2, 53, 54], (.12, .3, .48, .66, .84)),
             E("controlBlock", "brick", (-38, -14), (0, 14), (66, 82)), E("controlRoof", "roof", (-38.4, -13.6), (14, 14.6), (65.6, 82.4)),
             box("controlGlass", "glass", [24.2, 2, 13], [[-26, y, 74] for y in (3, 7, 11)]),
             box("unitTransformer", "dark", [5, 5, 7], [[-48, 2.5, z] for z in (-36, 36)]), rod("busDuct", "steel", 0.6, [-46, 4.6, 0], [-39, 6.5, 0], 10, at=[[0, 0, z + d] for z in (-36, 36) for d in (-2, 0, 2)]),
             rod("coolingPipe", "steel", 1.3, [-76, 1.3, 0], [-40, 1.3, 0], 14, at=[[0, 0, z] for z in (-50, -46, 46, 50)])]
    return item("Power station", "infrastructure",
        "a coal-fired power station of the later 20th century with its two natural-draught cooling towers (items/modern/energy/cooling-tower), laid out the way the heat goes: the coal heaps (+z), the belt beside them and the long gallery up to the head of the bunker bay; two boiler houses 72 m high; the ducts through the electrostatic precipitators on their legs and hoppers to the chimney, 173 m high with its red bands; on the other side the long glazed turbine hall, the generators' transformers and the cooling-water pipes to the towers; the control block at the hall's end. About 310 x 300 m",
        {"clad": {"pick": ["#a9b0b2", "#b5b2a6", "#98a5ab"]}, "clad2": "#7f8a8f", "band": {"pick": ["#4f7896", "#6b8f78", "#a5623f"]}, "roof": "#50565a", "glass": "glass", "brick": "#9a5a42", "concrete": "concrete", "shell": "#b9b7af", "steel": "#8b9296", "dark": "#3a3f43", "red": "#b0392c", "coal": "#1d1d1f", "asphalt": "asphalt"},
        parts, era="1955-2030")


def substation():
    # AN OUTDOOR SUBSTATION, 110 kV down to 20 kV, one bay: the line comes in at -x to the gantry, and its three phases (z -2.5,
    # 0, 2.5) go on through the disconnector, the circuit breaker, the current transformers and the arresters to the
    # transformer, out at 20 kV by cable to the switch house at +x
    ph = (-2.5, 0, 2.5)
    at3 = lambda x, y, dz=0: [[x, y, z + dz] for z in ph]
    frame = lambda id_, x, h, w=0.14: [box(id_, "steel", [w, h, w], at3(x, h / 2)), box(id_ + "Foot", "concrete", [.7, .3, .7], at3(x, .12)), box(id_ + "Top", "steel", [.5, .1, .5], at3(x, h + .05))]
    wire = lambda id_, a, b, r=0.022: rod(id_, "conductor", r, [*a, 0], [*b, 0], 5, at=at3(0, 0))
    Xg, Xd, Xb, Xc, Xa, Xt = -12.0, -7.6, -3.8, -0.6, 2.0, 6.6
    top = 8.4
    parts = [box("gravel", "gravel", [34, .08, 20], [0, .04, 0]),
             # the gantry: two lattice masts as tapered frames, the beam between them, the strain strings, the earth spikes
             *[rod(f"mast{i}{j}", "steel", 0.06, [Xg + sx * .7, 0, s * 6 + sz * .7], [Xg + sx * .25, top + .4, s * 6 + sz * .25], 5) for i, s in enumerate((-1, 1)) for j, (sx, sz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1)))],
             *[rod(f"mastBrace{i}{j}{k}", "steel", 0.03, [Xg + a * (.7 - .45 * k / 6), 1.47 * k + .1, s * 6 + b * (.7 - .45 * k / 6)], [Xg + c * (.7 - .45 * (k + 1) / 6), 1.47 * (k + 1), s * 6 + d * (.7 - .45 * (k + 1) / 6)], 4)
               for i, s in enumerate((-1, 1)) for k in range(5) for j, (a, b, c, d) in enumerate(((1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1), (-1, 1, 1, 1)))],
             box("mastFoot", "concrete", [2, .3, 2], [[Xg, .12, s * 6] for s in (-1, 1)]),
             box("beamChord", "steel", [.09, .09, 12.6], [[Xg + a * .28, top + b, 0] for a in (-1, 1) for b in (-.1, .5)]),
             *[rod(f"beamLace{a}{d}", "steel", 0.025, [Xg + a * .28, top - .1, -6.2], [Xg + a * .28, top + .5, -5.5], 4, along={"n": 9, "from": [0, 0, d], "to": [0, 0, 11.2 + d]}) for a in (-1, 1) for d in (0,)],
             rod("spike", "steel", 0.05, [Xg, top + .4, 6], [Xg, top + 3.4, 6], 6, mirror="z"),
             *[lathe(f"strain{k}", "glassG", [[0, 0]] + [q for i in range(8) for q in ([.03, .16 * i], [.13, .16 * i + .05], [.03, .16 * i + .11])] + [[.03, 1.3], [0, 1.3]], [[Xg + .28 * s, top + .05, z, 0, 0, -s * 100] for z in ph], sides=10) for k, s in enumerate((-1, 1))],
             wire("jumper", [Xg - 1.5, top - .17], [Xg + 1.5, top - .17]),
             # the disconnector: three posts' pairs, the blade shut between their heads
             *frame("dsFrame", Xd - 1, 2.4), *frame("dsFrameB", Xd + 1, 2.4), insulator("dsPost", "porcelain", [*at3(Xd - 1, 2.5), *at3(Xd + 1, 2.5)], n=6, r=.12, pitch=0.195, sides=8),
             box("dsBlade", "conductor", [2.2, .07, .07], at3(Xd, 3.72)), box("dsClamp", "steel", [.18, .14, .2], [*at3(Xd - 1, 3.72), *at3(Xd + 1, 3.72)]), box("dsDrive", "grey", [.4, .6, .35], [Xd - 1, 1.2, 3.0]), rod("dsRod", "steel", .03, [Xd - 1, 1.5, -2.5], [Xd - 1, 1.5, 3.0], 6),
             wire("drop1", [Xg + 1.5, top - .17], [Xd - 1, 3.75]), wire("link1", [Xd + 1, 3.75], [Xb, 5.0]),
             # the circuit breaker: each pole a support insulator and its chamber over it
             *frame("cbFrame", Xb, 2.0, .2), box("cbDrive", "grey", [.8, 1.0, .6], at3(Xb, 1.1)), insulator("cbSupport", "porcelain", at3(Xb, 2.1), n=6, r=.14, pitch=0.195, sides=8), box("cbHead", "steel", [.3, .2, .3], at3(Xb, 3.36)),
             insulator("cbChamber", "porcelain", at3(Xb, 3.46), n=7, r=.18, pitch=0.2121, sides=8), box("cbCap", "steel", [.3, .12, .3], at3(Xb, 4.99)),
             wire("link2", [Xb, 3.36], [Xc, 4.55]),
             # the current transformers, the surge arresters
             *frame("ctFrame", Xc, 2.2), insulator("ctPost", "porcelain", at3(Xc, 2.3), n=7, r=.17, pitch=0.22, sides=8), lathe("ctHead", "grey", [[0, 0], [.3, 0], [.34, .25], [.3, .6], [0, .7]], at3(Xc, 3.84), sides=14),
             wire("link3", [Xc, 4.5], [Xa, 4.0]),
             *frame("arFrame", Xa, 2.4), insulator("arrester", "porcelain", at3(Xa, 2.5), n=6, r=.13, pitch=0.2333, sides=8), lathe("arRing", "conductor", [[.3, 0], [.33, .03], [.3, .06], [.27, .03], [.3, 0]], at3(Xa, 3.7), sides=16, caps=False), rod("arSpoke", "conductor", .02, [-.3, 0, 0], [.3, 0, 0], 4, at=at3(Xa, 3.73)),
             wire("link4", [Xa, 3.95], [Xt - 1.0, 5.72]),
             # the transformer: its tank in an oil-tight pit, the radiators on both sides, the conservator, the bushings
             box("pit", "concrete", [7.4, .5, 9.6], [Xt, .2, 0]), box("pitStone", "gravel", [6.8, .1, 9.0], [Xt, .47, 0]), box("rails", "steel", [6, .25, .2], [[Xt, .6, z] for z in (-.9, .9)]),
             box("tank", "tank", [4.4, 2.9, 2.4], [Xt, 2.15, 0]), box("tankRim", "tank", [4.7, .14, 2.7], [Xt, 3.55, 0]), box("tankRib", "tank", [.12, 2.6, 2.6], [Xt, 2.15, 0], along={"n": 6, "from": [-1.9, 0, 0], "to": [1.9, 0, 0]}),
             box("radiator", "tank", [.07, 2.3, 1.1], [0, 2.2, 2.2], along={"n": 16, "from": [Xt - 1.9, 0, 0], "to": [Xt + 1.9, 0, 0]}, mirror="z"), rod("header", "tank", .1, [Xt - 2.0, 3.2, 1.75], [Xt + 2.0, 3.2, 1.75], 8, at=[[0, 0, 0], [0, -2.0, 0]], mirror="z"),
             rod("headerPipe", "tank", .1, [0, 3.2, 1.1], [0, 3.2, 1.8], 8, at=[[Xt - 1.2, 0, 0], [Xt + 1.2, 0, 0]], mirror="z"), rod("headerPipeLow", "tank", .1, [0, 1.2, 1.1], [0, 1.2, 1.8], 8, at=[[Xt - 1.2, 0, 0], [Xt + 1.2, 0, 0]], mirror="z"),
             lathe("conservator", "tank", [[0, -1.5], [.4, -1.5], [.45, -1.4], [.45, 1.4], [.4, 1.5], [0, 1.5]], across(Xt + 1.9, 4.9), sides=18), box("conservatorLeg", "tank", [.1, 1.0, .1], [[Xt + 1.9, 4.05, z] for z in (-.9, .9)]), rod("oilPipe", "tank", .05, [Xt + 1.2, 3.5, .5], [Xt + 1.75, 4.55, .5], 6),
             rod("turretHV", "tank", .28, [Xt - .8, 3.5, 0], [Xt - .9, 4.2, 0], 12, at=[[0, 0, z] for z in (-.85, 0, .85)]),
             insulator("bushingHV", "porcelain", [[Xt - .9, 4.15, z, 0, 0, 5] for z in (-.85, 0, .85)], n=7, r=.15, pitch=0.22, sides=8),
             *[rod(f"tail{i}", "conductor", .022, [Xt - 1.0, 5.72, z], [Xt - 1.03, 5.68, z * .34], 5) for i, z in enumerate((-2.5, 2.5))],
             insulator("bushingLV", "porcelain", [[Xt + .7, 3.6, z] for z in (-.7, 0, .7)], n=4, r=.09, pitch=.09),
             sweep("cableBox", "conductor", [[Xt + .7, 3.95, 0], [Xt + 1.1, 4.0, 0], [Xt + 2.7, 3.3, 0], [Xt + 2.9, 1.5, 0], [Xt + 3.0, .4, 0]], 0.06, sides=6, at=[[0, 0, z] for z in (-.7, 0, .7)]),
             box("firewall", "concrete", [7.4, 5.2, .25], [Xt, 2.6, -5.1]),
             # the switch house
             box("house", "render", [4.4, 3.0, 9], [13.6, 1.5, 0]), box("houseRoof", "roof", [5.0, .25, 9.6], [13.6, 3.12, 0]), box("houseDoor", "grey", [.08, 2.2, 1.6], [11.38, 1.15, 2.6]), box("houseVent", "grey", [.06, .6, 1.0], [[11.38, 2.1, z] for z in (-3, -1, .8)])]
    # the fence: posts, the netting, the gate at +z
    X, Z, h = 16.8, 9.8, 2.2
    side = lambda id_, a, b: [rod(id_, "steel", .025, [a[0], y, a[1]], [b[0], y, b[1]], 5) | {"id": f"{id_}{k}"} for k, y in enumerate((.1, h, h + .15))] + \
        [box(id_ + "Net", "mesh", [abs(b[0] - a[0]) or .01, h - .1, abs(b[1] - a[1]) or .01], [(a[0] + b[0]) / 2, h / 2 + .05, (a[1] + b[1]) / 2]),
         rod(id_ + "Post", "steel", .035, [0, 0, 0], [0, h + .2, 0], 6, along={"n": max(2, round(math.dist(a, b) / 3) + 1), "from": [a[0], 0, a[1]], "to": [b[0], 0, b[1]]})]
    parts += [*side("fenceW", [-X, -Z], [-X, Z]), *side("fenceE", [X, -Z], [X, Z]), *side("fenceN", [-X, -Z], [X, -Z]), *side("fenceSW", [-X, Z], [8, Z]), *side("fenceSE", [11.5, Z], [X, Z]),
              *side("gate", [8.1, Z], [11.4, Z]), box("warning", "warn", [.4, .4, .02], [[x, 1.5, Z + .03] for x in (9.75, -4)]), box("warningBack", "warn", [.02, .4, .4], [-X - .03, 1.5, 0])]
    return item("Substation", "infrastructure",
        "an outdoor transformer substation where a 110 kV line is brought down to the town's 20 kV, 34 x 20 m behind its fence: the lattice gantry the line ends on (-x) with its green glass strings and earth spikes, then for each of the three phases in turn the disconnector with its blade between two posts, the circuit breaker, the current transformer, the surge arrester with its ring; the transformer in its oil pit -- the tank, the radiator fins on both sides, the conservator drum on top, the tall bushings in and the small ones out -- beside its fire wall; the switch house (+x)",
        {"steel": "#8f979b", "concrete": "concrete", "gravel": "#8d8a83", "porcelain": {"pick": ["#6b3a26", "#8d9a9c"]}, "glassG": "glass-green", "conductor": "aluminium", "grey": "plastic-grey", "tank": "#6f7f86", "render": "#cfc8b6", "roof": "#50565a", "warn": "paint-yellow",
         "mesh": {"pattern": "materials/paint", "palette": ["#8b9296", "#7c8387"], "opacity": 0.25, "side": "double"}},
        parts, era="1920-2030")


def write_all():
    write("modern/energy/utility-pole", utility_pole(), "energy")
    write("modern/energy/power-pylon", power_pylon(), "energy")
    write("modern/energy/wind-turbine", wind_turbine(), "energy")
    write("modern/energy/solar-array", solar_array(), "energy")
    write("modern/energy/offshore-wind-turbine", offshore_turbine(), "energy")
    write("modern/energy/cooling-tower", cooling_tower(), "energy")
    write("modern/energy/power-station", power_station(), "energy")
    write("modern/energy/substation", substation(), "energy")
