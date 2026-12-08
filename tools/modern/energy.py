"""THE POWER IN THE LAND (2026-12-01; docs/modern.md): what carries and makes the electricity of the modern countryside --
the wooden utility pole of every village street, the steel lattice pylon of the high-voltage line, the wind turbine,
the solar array on its frames. Origin on the ground under the middle; a line runs along x (the pole's and pylon's arms
lie across it, along z); the turbine faces +x (its rotor in the yz plane), the panels face +z (the sun's side).
The wires themselves are not drawn: they belong to the line between two of these, not to either."""
import math
from kit import item, box, rod, lathe, loft, sphere, write

GROUPS = {"energy": "energy"}


def insulator(id_, mat, at, n=3, r=0.07, pitch=0.06, **k):
    # (a stack of n porcelain sheds on a pin: lathe discs one over another; at = its foot)
    prof = []
    for i in range(n):
        y = i * pitch
        prof += [[0.025, y], [r, y + pitch * 0.35], [0.025, y + pitch * 0.7]]
    prof += [[0.025, n * pitch], [0.0, n * pitch]]
    return lathe(id_, mat, [[0.0, 0.0]] + prof, at, sides=10, caps=True, **k)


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


def write_all():
    write("modern/energy/utility-pole", utility_pole(), "energy")
    write("modern/energy/power-pylon", power_pylon(), "energy")
    write("modern/energy/wind-turbine", wind_turbine(), "energy")
    write("modern/energy/solar-array", solar_array(), "energy")
