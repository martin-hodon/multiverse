"""THE MODERN HOUSEHOLD AND THE PLAYGROUND (2026-12-08; docs/modern.md): what a modern home has besides its furniture
and its big appliances -- the shower, the pedestal basin, the panel radiator, the small kitchen things (a toaster, an
electric kettle, a filter coffee machine), the vacuum cleaner, the ironing board and its iron, the folding clothes
airer, the coat stand, the bunk bed, the child's high chair, the pedal bin, the ceiling fan -- and outside it, the
garden and the playground: a swing set, a slide, a seesaw, a kettle barbecue, a garden parasol over its table, the
recycling bins, an electric car's charging post, a kick scooter, a push lawnmower, a trampoline.

THE FRAME is the furniture's (furniture.py): the origin on the floor under the piece's middle, its WIDTH along x, its
FRONT toward +z, its back toward -z (a radiator's and a basin's back against a wall at -z). Every part stands on the
floor or is fixed to one that does (code/tools/floatcheck.mjs) -- a ceiling fan hangs from its ceiling plate at the top.
"""
import math
from kit import item, box as _box, rod, lathe as _lathe, loft, sphere, ring, sweep, plate, use, write, hinge, runs
C = "modern/components/"


def box(id_, mat, size, at, many=None, **k):   # (`many`: a list of places for the same box)
    return _box(id_, mat, size, many if many is not None else at, **k)


def lathe(id_, mat, profile, at=None, many=None, **k):
    return _lathe(id_, mat, profile, many if many is not None else at, **k)

HOUSE, OUT = "household", "garden"


# ---- THE BATHROOM ---------------------------------------------------------------------------------------------------
def shower():
    # A SHOWER CORNER: a 0.9 m square tray on the floor, a glass screen on two sides (the door's leaf hinged on the
    # front), aluminium frame strips, a riser rail on the back wall with its sliding head and hose, a mixer
    S, H, t = 0.9, 1.95, 0.06
    return item("Shower", "household", "a shower corner: a square acrylic tray, a framed glass screen on the side and a hinged glass door in front, the riser rail on the back wall with its handset on a hose, the mixer below it",
        {"tray": "paint-white", "glass": "glass-light", "frame": "aluminium", "chrome": "chrome", "hose": "chrome"}, [
            box("tray", "tray", [S, t, S], [0, t / 2, 0]),
            box("well", "#d8dcdc", [S - 0.08, 0.004, S - 0.08], [0, t + 0.001, 0]),
            lathe("waste", "chrome", [[0, 0], [0.045, 0], [0.045, 0.004], [0, 0.004]], [0, t + 0.002, 0], sides=12),
            # (the screens: their frame strips stand on the tray's rim)
            box("sideGlass", "glass", [0.008, H, S - 0.03], [S / 2 - 0.02, t + H / 2, 0]),
            box("sideFoot", "frame", [0.03, 0.02, S], [S / 2 - 0.02, t + 0.01, 0]),
            box("sidePost", "frame", [0.03, H, 0.03], [S / 2 - 0.02, t + H / 2, S / 2 - 0.015]),
            box("sideTop", "frame", [0.03, 0.02, S], [S / 2 - 0.02, t + H - 0.01, 0]),
            box("backWall", "#e8e4dc", [S, H + 0.2, 0.02], [0, t + (H + 0.2) / 2, -S / 2 - 0.01]),
            box("wallPost", "frame", [0.03, H, 0.03], [-S / 2 + 0.015, t + H / 2, S / 2 - 0.015]),
            box("frontTop", "frame", [S, 0.02, 0.03], [0, t + H - 0.01, S / 2 - 0.015]),
            hinge("door", [-S / 2 + 0.03, 0, S / 2 - 0.015], [
                box("doorGlass", "glass", [S - 0.1, H - 0.06, 0.008], [0.0, t + H / 2, S / 2 - 0.015]),
                rod("doorBar", "chrome", 0.01, [S / 2 - 0.12, t + 0.9, S / 2 + 0.005], [S / 2 - 0.12, t + 1.2, S / 2 + 0.005], 8),
            ], max_=-80),
            # (the riser rail on the back wall, the handset clipped to its slider, its hose down to the mixer)
            box("railBracket", "chrome", [0.03, 0.03, 0.05], [-0.1, t + 1.0, -S / 2 + 0.025], many=[[-0.1, t + 1.0, -S / 2 + 0.025], [-0.1, t + 1.85, -S / 2 + 0.025]]),
            rod("rail", "chrome", 0.012, [-0.1, t + 0.98, -S / 2 + 0.05], [-0.1, t + 1.87, -S / 2 + 0.05], 10),
            box("slider", "chrome", [0.04, 0.05, 0.04], [-0.1, t + 1.6, -S / 2 + 0.07]),
            rod("handset", "chrome", 0.016, [-0.1, t + 1.6, -S / 2 + 0.09], [-0.1, t + 1.78, -S / 2 + 0.13], 10),
            lathe("rose", "chrome", [[0, 0], [0.05, 0], [0.055, 0.02], [0, 0.025]], [-0.1, t + 1.78, -S / 2 + 0.13, 0, -60, 0], sides=14),
            box("mixer", "chrome", [0.18, 0.06, 0.06], [-0.1, t + 0.95, -S / 2 + 0.03]),
            rod("lever", "chrome", 0.008, [0.0, t + 0.95, -S / 2 + 0.06], [0.0, t + 0.95, -S / 2 + 0.12], 6),
            sweep("hose", "hose", [[-0.15, t + 0.95, -S / 2 + 0.06], [-0.22, t + 0.7, -S / 2 + 0.1], [-0.18, t + 1.2, -S / 2 + 0.14], [-0.1, t + 1.6, -S / 2 + 0.09]], r=0.008, sides=6),
        ], params={"open": 0})


def basin():
    # A PEDESTAL BASIN against the wall at -z: the ceramic bowl on its pedestal, a mixer tap with its lever, a mirror
    # cabinet over it on the wall (the wall itself only as a tiled splashback, standing on the floor)
    return item("Pedestal basin", "household", "a bathroom's pedestal basin against the wall: the ceramic bowl on its pedestal, a mixer tap with a lever, a tiled splashback, the mirror cabinet over it",
        {"ceramic": "paint-white", "chrome": "chrome", "tile": "#dfe6e4", "mirror": "glass-light", "cabinet": "plastic-white"}, [
            lathe("pedestal", "ceramic", [[0, 0], [0.13, 0], [0.1, 0.05], [0.085, 0.4], [0.11, 0.66], [0, 0.66]], [0, 0, -0.08], sides=16),
            box("bowl", "ceramic", [0.56, 0.16, 0.44], [0, 0.74, -0.04]),
            box("bowlIn", "#eef0f0", [0.44, 0.005, 0.28], [0, 0.82, 0.0]),
            box("splash", "tile", [0.8, 1.9, 0.015], [0, 0.95, -0.27]),
            lathe("tapBody", "chrome", [[0, 0], [0.025, 0], [0.022, 0.12], [0, 0.12]], [0, 0.82, -0.2], sides=10),
            rod("spout", "chrome", 0.012, [0, 0.91, -0.2], [0, 0.91, -0.1], 8),
            rod("lever", "chrome", 0.007, [0, 0.94, -0.21], [0, 0.97, -0.13], 6),
            box("cabinet", "cabinet", [0.6, 0.55, 0.14], [0, 1.6, -0.19]),
            box("mirror", "mirror", [0.56, 0.5, 0.008], [0, 1.6, -0.116]),
        ])


def radiator():
    # A PANEL RADIATOR on the wall at -z: a double panel (its convector fins between, seen through the grille on top),
    # on two brackets from the wall, the valve and its pipe down into the floor, the bleed screw
    W, H, y0 = 1.0, 0.6, 0.15
    return item("Radiator", "household", "a steel panel radiator under a window: a double panel with its top grille, on wall brackets, the thermostatic valve and its pipe down into the floor",
        {"paint": "paint-white", "valve": "plastic-white", "chrome": "chrome", "wall": "#e6e0d6"}, [
            box("wall", "wall", [W + 0.4, 1.0, 0.02], [0, 0.5, -0.11]),
            box("panelB", "paint", [W, H, 0.025], [0, y0 + H / 2, -0.06]),
            box("panelF", "paint", [W, H, 0.025], [0, y0 + H / 2, -0.01]),
            box("grille", "#c9cbc8", [W, 0.01, 0.025], [0, y0 + H, -0.035]),
            box("bracket", "paint", [0.03, 0.05, 0.05], [0, y0 + H - 0.1, -0.085], many=[[-W / 2 + 0.12, y0 + H - 0.1, -0.085], [W / 2 - 0.12, y0 + H - 0.1, -0.085]]),
            lathe("valve", "valve", [[0, 0], [0.03, 0], [0.03, 0.08], [0, 0.08]], [W / 2 + 0.02, y0 + 0.05, -0.035], sides=12),
            rod("tail", "chrome", 0.01, [W / 2, y0 + 0.08, -0.035], [W / 2 + 0.02, y0 + 0.08, -0.035], 8),
            rod("pipe", "chrome", 0.0075, [W / 2 + 0.02, y0 + 0.05, -0.035], [W / 2 + 0.02, 0, -0.035], 8),
            rod("pipeL", "chrome", 0.0075, [-W / 2 - 0.01, y0 + 0.03, -0.035], [-W / 2 - 0.01, 0, -0.035], 8),
            rod("lockshield", "chrome", 0.012, [-W / 2, y0 + 0.03, -0.035], [-W / 2 - 0.02, y0 + 0.03, -0.035], 8),
            rod("bleed", "chrome", 0.005, [-W / 2, y0 + H - 0.03, -0.01], [-W / 2 - 0.015, y0 + H - 0.03, -0.01], 6),
        ])


# ---- THE KITCHEN'S SMALL THINGS ---------------------------------------------------------------------------------------
def toaster():
    return item("Toaster", "household", "a two-slot pop-up toaster: a rounded steel body on plastic feet, two slots on top with a slice in one, the lever and the browning dial on its side, the crumb tray's tab",
        {"body": "paint-silver", "trim": "plastic-black", "bread": "#c98d4b"}, [
            box("body", "body", [0.27, 0.18, 0.16], [0, 0.098, 0]),
            box("feet", "trim", [0.25, 0.008, 0.14], [0, 0.004, 0]),
            box("slot", "#1a1a1a", [0.13, 0.003, 0.035], [0, 0.189, -0.035], many=[[0, 0.189, -0.035], [0, 0.189, 0.035]]),
            box("slice", "bread", [0.11, 0.07, 0.012], [0, 0.21, 0.035]),
            box("lever", "trim", [0.03, 0.02, 0.025], [0.15, 0.12, 0]),
            lathe("dial", "trim", [[0, 0], [0.012, 0], [0.012, 0.01], [0, 0.01]], [0.135, 0.06, 0.04, 0, 0, -90], sides=10),
            box("crumbTab", "trim", [0.06, 0.012, 0.03], [-0.09, 0.012, 0.09]),
        ], params={})


def kettle():
    return item("Electric kettle", "household", "an electric jug kettle on its power base: a tapered body with its water window, the spout, the handle with the switch at its foot, the lid and its button, the cord from the base",
        {"body": "plastic-white", "trim": "plastic-black", "window": "glass-light", "steel": "steel"}, [
            lathe("base", "trim", [[0, 0], [0.09, 0], [0.09, 0.02], [0, 0.02]], [0, 0, 0], sides=18),
            lathe("body", "body", [[0, 0.02], [0.08, 0.02], [0.085, 0.05], [0.07, 0.22], [0.055, 0.23], [0, 0.23]], [0, 0, 0], sides=18),
            box("window", "window", [0.012, 0.12, 0.03], [0.079, 0.11, 0]),
            sweep("spout", "body", [[0.06, 0.2, 0], [0.09, 0.22, 0], [0.11, 0.235, 0]], radii=[0.025, 0.017, 0.012], sides=10),
            sweep("handle", "trim", [[-0.07, 0.21, 0], [-0.12, 0.19, 0], [-0.125, 0.09, 0], [-0.082, 0.05, 0]], r=0.014, sides=8),
            box("switch", "#2f6fd0", [0.02, 0.012, 0.015], [-0.1, 0.055, 0]),
            lathe("lid", "body", [[0, 0.225], [0.056, 0.225], [0.05, 0.24], [0, 0.245]], [0, 0, 0], sides=16),
            box("button", "trim", [0.025, 0.01, 0.02], [-0.03, 0.247, 0]),
            sweep("cord", "trim", [[-0.085, 0.01, 0], [-0.14, 0.004, 0.02], [-0.25, 0.004, 0.05]], r=0.004, sides=5),
        ])


def coffee_machine():
    return item("Filter coffee machine", "household", "a drip filter coffee machine: the water tank and its tower behind, the swing-out filter basket under the head, the glass jug on its hotplate, the switch lit on the base",
        {"body": "plastic-black", "steel": "steel", "glass": "glass-light", "coffee": "#3a2314", "lamp": "lamp-red"}, [
            box("base", "body", [0.2, 0.05, 0.24], [0, 0.025, 0]),
            box("tower", "body", [0.2, 0.33, 0.1], [0, 0.215, -0.07]),
            box("head", "body", [0.2, 0.06, 0.2], [0, 0.35, -0.02]),
            lathe("basket", "body", [[0.03, 0], [0.065, 0.07], [0.068, 0.075], [0, 0.075]], [0, 0.245, 0.03], sides=14),
            lathe("plate", "steel", [[0, 0], [0.07, 0], [0.07, 0.008], [0, 0.008]], [0, 0.05, 0.04], sides=16),
            lathe("jug", "glass", [[0, 0.058], [0.065, 0.058], [0.07, 0.12], [0.05, 0.2], [0.048, 0.24], [0, 0.24]], [0, 0, 0.04], sides=14, caps="bottom"),
            lathe("coffee", "coffee", [[0, 0.06], [0.064, 0.06], [0.067, 0.12], [0, 0.12]], [0, 0, 0.04], sides=14),
            lathe("jugLid", "body", [[0, 0.236], [0.05, 0.236], [0.04, 0.245], [0, 0.245]], [0, 0, 0.04], sides=14),
            sweep("jugHandle", "body", [[0.045, 0.21, 0.04], [0.11, 0.2, 0.04], [0.11, 0.1, 0.04], [0.068, 0.09, 0.04]], r=0.01, sides=6),
            box("switch", "lamp", [0.025, 0.015, 0.01], [0.06, 0.025, 0.122]),
        ])


# ---- CLEANING, LAUNDRY ----------------------------------------------------------------------------------------------
def vacuum():
    return item("Vacuum cleaner", "household", "a cylinder vacuum cleaner: the canister on its wheels, the hose from its nose to the handle, the telescopic wand down to the floor head, the cord reel",
        {"body": "paint-red", "trim": "plastic-black", "hose": "plastic-grey", "steel": "steel"}, [
            box("canister", "body", [0.38, 0.22, 0.26], [0, 0.15, 0], round=0.05),
            lathe("wheel", "trim", [[0, -0.02], [0.08, -0.02], [0.08, 0.02], [0, 0.02]], [-0.1, 0.08, 0.13, 0, 90, 0], many=[[-0.1, 0.08, 0.13, 0, 90, 0], [-0.1, 0.08, -0.13, 0, 90, 0]], sides=14),
            sphere("castor", "trim", 0.025, [0.15, 0.025, 0]),
            box("handleTop", "trim", [0.18, 0.03, 0.04], [-0.02, 0.275, 0]),
            rod("handlePost", "trim", 0.012, [-0.1, 0.26, 0], [-0.1, 0.29, 0], 6, at=[[0, 0, 0], [0.16, 0, 0]]),
            lathe("nose", "trim", [[0, 0], [0.04, 0], [0.035, 0.04], [0, 0.04]], [0.19, 0.16, 0, 0, 0, -90], sides=12),
            sweep("hose", "hose", [[0.23, 0.16, 0], [0.45, 0.35, 0.05], [0.6, 0.7, 0.1], [0.7, 0.85, 0.12]], r=0.02, sides=8),
            box("grip", "trim", [0.12, 0.04, 0.04], [0.74, 0.87, 0.12, 0, 0, -30]),
            rod("wand", "steel", 0.016, [0.79, 0.84, 0.12], [1.15, 0.05, 0.2], 10),
            box("floorHead", "trim", [0.12, 0.04, 0.28], [1.17, 0.02, 0.2]),
        ])


def ironing_board():
    # AN IRONING BOARD standing on its folding X legs, the steam iron resting on its heel on the board's iron rest
    L, Y = 1.22, 0.86
    return item("Ironing board", "household", "an ironing board on its folding steel X legs, its padded cover, the iron rest at the square end with a steam iron standing on it, its cord",
        {"cover": "#7aa6c8", "steel": "paint-silver", "iron": "plastic-white", "plate": "steel", "trim": "plastic-black"}, [
            plate("board", "cover", [[-L / 2, -0.17], [L / 2 - 0.35, -0.17], [L / 2 - 0.1, -0.12], [L / 2, 0], [L / 2 - 0.1, 0.12], [L / 2 - 0.35, 0.17], [-L / 2, 0.17]], 0.025, [0, Y, 0, 0, 90, 0]),
            rod("legA", "steel", 0.012, [-0.38, 0, -0.17], [0.3, Y - 0.02, 0], 8),
            rod("legA2", "steel", 0.012, [-0.38, 0, 0.17], [0.3, Y - 0.02, 0], 8),
            rod("legB", "steel", 0.012, [0.38, 0, -0.17], [-0.3, Y - 0.02, 0], 8),
            rod("legB2", "steel", 0.012, [0.38, 0, 0.17], [-0.3, Y - 0.02, 0], 8),
            rod("footA", "trim", 0.015, [-0.38, 0.015, -0.19], [-0.38, 0.015, 0.19], 8),
            rod("footB", "trim", 0.015, [0.38, 0.015, -0.19], [0.38, 0.015, 0.19], 8),
            rod("pivot", "steel", 0.008, [0, Y * 0.47, -0.1], [0, Y * 0.47, 0.1], 6),
            box("rest", "steel", [0.16, 0.012, 0.26], [-L / 2 - 0.07, Y + 0.006, 0]),
            # (the iron stands on its heel on the rest)
            box("ironHeel", "iron", [0.07, 0.04, 0.11], [-L / 2 - 0.07, Y + 0.032, 0]),
            plate("ironSole", "plate", [[0, -0.055], [0.06, -0.05], [0.25, 0], [0.06, 0.05], [0, 0.055]], 0.012, [-L / 2 - 0.1, Y + 0.05, 0, 0, 90, -80]),
            box("ironBody", "iron", [0.05, 0.2, 0.09], [-L / 2 - 0.08, Y + 0.14, 0]),
            sweep("ironHandle", "iron", [[-L / 2 - 0.1, Y + 0.06, 0], [-L / 2 - 0.15, Y + 0.12, 0], [-L / 2 - 0.12, Y + 0.24, 0]], r=0.014, sides=8),
            sweep("cord", "trim", [[-L / 2 - 0.13, Y + 0.05, 0], [-L / 2 - 0.2, Y - 0.2, 0.05], [-L / 2 - 0.3, 0.004, 0.1]], r=0.004, sides=5),
        ])


def clothes_airer():
    # A FOLDING CLOTHES AIRER: two wings of rails on an A-frame of tubes, washing hung over the rails
    W, H = 1.1, 0.95
    rails = [round(0.08 + 0.06 * i, 3) for i in range(6)]
    return item("Clothes airer", "household", "a folding clothes airer: an A-frame of white tubes, a deck of rails across its top and a wing on each side, washing hung over them -- a towel, a shirt, socks",
        {"frame": "paint-white", "rail": "paint-white", "towel": "#3c7fb0", "shirt": "#e8d8b0", "sock": "#404040"}, [
            rod("legF", "frame", 0.01, [-W / 2, 0, 0.28], [-W / 2, H, 0.02], 8, at=[[0, 0, 0], [W, 0, 0]]),
            rod("legB", "frame", 0.01, [-W / 2, 0, -0.28], [-W / 2, H, -0.02], 8, at=[[0, 0, 0], [W, 0, 0]]),
            rod("deckEdge", "frame", 0.01, [-W / 2, H, -0.03], [W / 2, H, -0.03], 8, at=[[0, 0, 0], [0, 0, 0.06]]),
            rod("deck", "rail", 0.004, [-W / 2, H, 0], [W / 2, H, 0], 6, at=[[0, 0, -0.03], [0, 0, 0.0], [0, 0, 0.03]]),
            rod("wingArm", "frame", 0.008, [-W / 2, H, 0.03], [-W / 2, H - 0.25, 0.4], 6, at=[[0, 0, 0], [W, 0, 0]]),
            rod("wingArmB", "frame", 0.008, [-W / 2, H, -0.03], [-W / 2, H - 0.25, -0.4], 6, at=[[0, 0, 0], [W, 0, 0]]),
            rod("wingRail", "rail", 0.004, [-W / 2, 0, 0], [W / 2, 0, 0], 6, at=[[0, H - 0.25 * (z - 0.03) / 0.37, z] for z in [0.03 + r * 0.37 / 0.38 for r in rails]]),
            rod("wingRailB", "rail", 0.004, [-W / 2, 0, 0], [W / 2, 0, 0], 6, at=[[0, H - 0.25 * (z - 0.03) / 0.37, -z] for z in [0.03 + r * 0.37 / 0.38 for r in rails]]),
            rod("brace", "frame", 0.006, [-W / 2, 0.4, 0.165], [-W / 2, 0.4, -0.165], 6, at=[[0, 0, 0], [W, 0, 0]]),
            # (the washing, hung over the deck and a wing)
            box("towel", "towel", [0.5, 0.004, 0.06], [-0.2, H + 0.006, 0]),
            box("towelF", "towel", [0.5, 0.4, 0.004], [-0.2, H - 0.2, 0.034]),
            box("towelB", "towel", [0.5, 0.4, 0.004], [-0.2, H - 0.2, -0.034]),
            box("shirt", "shirt", [0.38, 0.004, 0.2], [0.3, H - 0.085, 0.2, 0, 0, 0]),
            box("sock", "sock", [0.04, 0.16, 0.004], [0.05, H - 0.17 - 0.08, 0.34], many=[[0.05, H - 0.2 - 0.08, 0.32], [0.13, H - 0.2 - 0.08, 0.32]]),
        ])


# ---- THE HALL, THE BEDROOM, THE CHILD'S ---------------------------------------------------------------------------
def coat_stand():
    return item("Coat stand", "household", "a bentwood coat stand: a turned pole on three curved feet, a crown of hooks at the top with a coat, a scarf and a hat on them, an umbrella ring low down",
        {"wood": "#5a3a22", "coat": "#4a5560", "scarf": "#b03030", "hat": "#2e2a26"}, [
            *[sweep(f"foot{i}", "wood", [[0, 0.25, 0], [0.18 * math.cos(a), 0.06, 0.18 * math.sin(a)], [0.3 * math.cos(a), 0.01, 0.3 * math.sin(a)]], r=0.018, sides=6)
              for i, a in enumerate([0, 2.094, 4.189])],
            lathe("pole", "wood", [[0.022, 0], [0.025, 0.25], [0.022, 1.7], [0.028, 1.74], [0.012, 1.8], [0, 1.8]], [0, 0, 0], sides=10),
            *[sweep(f"hook{i}", "wood", [[0, 1.62, 0], [0.12 * math.cos(a), 1.6, 0.12 * math.sin(a)], [0.16 * math.cos(a), 1.67, 0.16 * math.sin(a)]], r=0.012, sides=6)
              for i, a in enumerate([0.4, 2.0, 3.6, 5.2])],
            ring("umbrellaRing", "wood", 0.13, 0.01, [0, 0.55, 0]),
            rod("ringArm", "wood", 0.008, [0, 0.55, 0], [0.13, 0.55, 0], 6, at=[[0, 0, 0, 0], [0, 0, 0, 120], [0, 0, 0, 240]]),
            box("coat", "coat", [0.36, 0.9, 0.12], [0.13 * math.cos(0.4), 1.17, 0.13 * math.sin(0.4), -23, 0, 0]),
            sweep("scarf", "scarf", [[0.12 * math.cos(2.0) - 0.05, 1.3, 0.12 * math.sin(2.0)], [0.12 * math.cos(2.0), 1.61, 0.12 * math.sin(2.0)], [0.12 * math.cos(2.0) + 0.04, 1.35, 0.12 * math.sin(2.0) + 0.02]], r=0.03, sides=6),
            lathe("hat", "hat", [[0, 0], [0.16, 0], [0.16, 0.012], [0.09, 0.02], [0.085, 0.11], [0, 0.12]], [0.16 * math.cos(3.6), 1.665, 0.16 * math.sin(3.6)], sides=14),
        ])


def bunk_bed():
    # A BUNK BED along x (its head at -x, as every bed): two mattresses on slats in a pine frame, four posts, a guard
    # rail round the upper bunk, the ladder at its foot end on the front
    L, W, h1, h2 = 2.0, 0.9, 0.32, 1.42
    return item("Bunk bed", "household", "a pine bunk bed: two beds one over the other on four posts, slats and mattresses with their pillows and duvets, a guard rail round the upper bunk, the ladder up its foot end",
        {"wood": "pine", "mattress": "paint-white", "duvet": "#6f93b8", "duvet2": "#c86f5a", "pillow": "paint-cream"}, [
            box("post", "wood", [0.06, h2 + 0.45, 0.06], [-L / 2, (h2 + 0.45) / 2, -W / 2], many=[[sx * (L / 2 - 0.03), (h2 + 0.45) / 2, sz * (W / 2 - 0.03)] for sx in (-1, 1) for sz in (-1, 1)]),
            *[box(f"rail{k}", "wood", [L, 0.12, 0.03], None, many=[[0, y, -(W / 2 - 0.015)], [0, y, W / 2 - 0.015]]) for k, y in enumerate([h1, h2])],
            *[box(f"end{k}", "wood", [0.03, 0.12, W], [0, y, 0], many=[[-(L / 2 - 0.015), y, 0], [L / 2 - 0.015, y, 0]]) for k, y in enumerate([h1, h2])],
            box("slats", "wood", [L - 0.06, 0.02, W - 0.06], [0, h1 + 0.05, 0], many=[[0, h1 + 0.05, 0], [0, h2 + 0.05, 0]]),
            box("mattress", "mattress", [L - 0.08, 0.15, W - 0.08], [0, h1 + 0.135, 0], many=[[0, h1 + 0.135, 0], [0, h2 + 0.135, 0]]),
            box("pillow", "pillow", [0.4, 0.1, 0.55], [-L / 2 + 0.28, h1 + 0.26, 0], round=0.04, many=[[-L / 2 + 0.28, h1 + 0.26, 0], [-L / 2 + 0.28, h2 + 0.26, 0]]),
            box("duvet", "duvet", [L - 0.55, 0.06, W - 0.06], [0.21, h1 + 0.24, 0]),
            box("duvet2", "duvet2", [L - 0.55, 0.06, W - 0.06], [0.21, h2 + 0.24, 0]),
            box("guard", "wood", [L - 0.06, 0.1, 0.03], [0, h2 + 0.38, W / 2 - 0.015], many=[[0.25, h2 + 0.38, W / 2 - 0.015], [0, h2 + 0.38, -(W / 2 - 0.015)]]),
            box("guardEnd", "wood", [0.03, 0.1, W - 0.06], [0, h2 + 0.38, 0], many=[[-(L / 2 - 0.015), h2 + 0.38, 0], [L / 2 - 0.015, h2 + 0.38, 0]]),
            # (the ladder hooked onto the upper front rail, its feet on the floor)
            rod("ladderSide", "wood", 0.02, [L / 2 - 0.45, 0, W / 2 + 0.12], [L / 2 - 0.45, h2 + 0.06, W / 2 + 0.03], 6, at=[[0, 0, 0], [0.35, 0, 0]]),
            *[rod(f"rung{i}", "wood", 0.014, [L / 2 - 0.45, y, W / 2 + 0.12 - 0.09 * y / (h2 + 0.06)], [L / 2 - 0.1, y, W / 2 + 0.12 - 0.09 * y / (h2 + 0.06)], 6) for i, y in enumerate([0.3, 0.6, 0.9, 1.2])],
        ], markers=[{"role": "bed", "at": [0, h1 + 0.21, 0, 90]}, {"role": "bed", "at": [0, h2 + 0.21, 0, 90]}])


def high_chair():
    return item("High chair", "household", "a child's wooden high chair: splayed legs braced by rungs and a footrest, the seat with its back and arms, the tray across the front",
        {"wood": "birch", "tray": "plastic-white", "seat": "#d86a4a"}, [
            *[rod(f"leg{i}", "wood", 0.018, [sx * 0.22, 0, sz * 0.22], [sx * 0.15, 0.55, sz * 0.15], 8) for i, (sx, sz) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)])],
            *[rod(f"rung{i}", "wood", 0.01, a, b, 6) for i, (a, b) in enumerate([([-0.2, 0.15, -0.2], [0.2, 0.15, -0.2]), ([-0.2, 0.15, 0.2], [0.2, 0.15, 0.2]), ([-0.2, 0.15, -0.2], [-0.2, 0.15, 0.2]), ([0.2, 0.15, -0.2], [0.2, 0.15, 0.2])])],
            box("footrest", "wood", [0.38, 0.02, 0.08], [0, 0.3, 0.19]),
            box("seat", "wood", [0.34, 0.03, 0.32], [0, 0.565, 0]),
            box("cushion", "seat", [0.3, 0.025, 0.28], [0, 0.59, 0]),
            box("back", "wood", [0.34, 0.38, 0.025], [0, 0.77, -0.15, 0, -8, 0]),
            box("arm", "wood", [0.025, 0.025, 0.3], [0.16, 0.76, 0.0], many=[[-0.16, 0.76, 0.0], [0.16, 0.76, 0.0]]),
            rod("armPost", "wood", 0.01, [0.16, 0.58, 0.12], [0.16, 0.75, 0.12], 6, at=[[0, 0, 0], [-0.32, 0, 0]]),
            box("tray", "tray", [0.44, 0.02, 0.2], [0, 0.785, 0.2]),
            box("trayLip", "tray", [0.44, 0.03, 0.015], [0, 0.805, 0.295]),
        ], markers=[{"role": "seat", "at": [0, 0.6, 0], "data": {"w": 0.3, "d": 0.28, "top": 0.6}}])


def pedal_bin():
    return item("Pedal bin", "household", "a stainless steel pedal bin: the round can on its plastic foot ring, the hinged lid lifted by the pedal at the front, the bin bag's rim showing under it",
        {"steel": "steel", "trim": "plastic-black", "bag": "#2a2a2a"}, [
            lathe("foot", "trim", [[0, 0], [0.135, 0], [0.135, 0.025], [0, 0.025]], [0, 0, 0], sides=18),
            lathe("can", "steel", [[0, 0.025], [0.13, 0.025], [0.13, 0.42], [0, 0.42]], [0, 0, 0], sides=18),
            box("hingeBlock", "trim", [0.06, 0.03, 0.03], [0, 0.43, -0.13]),
            hinge("lid", [0, 0.44, -0.13], [
                lathe("lidTop", "steel", [[0, 0], [0.133, 0], [0.12, 0.03], [0, 0.04]], [0, 0.42, 0], sides=18),
            ], axis=(1, 0, 0), max_=-70),
            box("pedal", "trim", [0.1, 0.02, 0.07], [0, 0.03, 0.155]),
            rod("pedalArm", "trim", 0.006, [0, 0.03, 0.12], [0, 0.03, 0.13], 6),
        ], params={"open": 0})


def ceiling_fan():
    # A CEILING FAN hung from its ceiling plate at y 0 (the item's top, below the ceiling): the down rod, the motor
    # housing, five blades on their irons, the light bowl under it -- the origin at the ceiling
    return item("Ceiling fan", "household", "a ceiling fan: the canopy at the ceiling, the down rod, the motor housing, five wooden blades on their brass irons, the frosted light bowl beneath; hung from its origin (the ceiling) down",
        {"brass": "brass", "blade": "#6b4a2e", "bowl": "glass-light", "ceiling": "#f2f0ea"}, [
            box("ceiling", "ceiling", [0.4, 0.02, 0.4], [0, 0.01, 0]),
            lathe("canopy", "brass", [[0.08, 0], [0.075, -0.06], [0.02, -0.08], [0, -0.08]], [0, 0, 0], sides=14),
            rod("downRod", "brass", 0.012, [0, -0.08, 0], [0, -0.32, 0], 8),
            lathe("motor", "brass", [[0, -0.3], [0.1, -0.31], [0.11, -0.38], [0.08, -0.42], [0, -0.42]], [0, 0, 0], sides=16),
            plate("iron", "brass", [[0.08, -0.016], [0.15, -0.013], [0.2, -0.042], [0.245, -0.03], [0.245, 0.03], [0.2, 0.042], [0.15, 0.013], [0.08, 0.016]], 0.006, [0, -0.371, 0, 0, 90, 0], around={"n": 5, "r": 0, "plane": "xz"}),
            use("blades", C + "rotor", [0, -0.375, 0], {"shape": "paddle", "n": 5, "R": 0.52, "c": 0.14, "t": 0.012, "pitch": 11, "hubR": 0.113, "hubH": 0.01, "root": 0.19}, {"hub": "brass"}),
            lathe("bowl", "bowl", [[0, -0.42], [0.09, -0.42], [0.07, -0.48], [0, -0.5]], [0, 0, 0], sides=14),
        ])


# ---- THE GARDEN AND THE PLAYGROUND ----------------------------------------------------------------------------------
def swing_set():
    W, H = 2.4, 2.2
    return item("Swing set", "garden", "a playground swing set: an A-frame of steel tubes at each end and the top beam, two swings on chains -- a flat seat and a toddler's cradle seat",
        {"frame": "paint-green", "chain": "steel", "seat": "rubber", "cradle": "paint-red"}, [
            rod("legA", "frame", 0.035, [-W / 2, 0, -0.75], [-W / 2, H, 0], 10),
            rod("legB", "frame", 0.035, [-W / 2, 0, 0.75], [-W / 2, H, 0], 10),
            rod("legC", "frame", 0.035, [W / 2, 0, -0.75], [W / 2, H, 0], 10),
            rod("legD", "frame", 0.035, [W / 2, 0, 0.75], [W / 2, H, 0], 10),
            rod("beam", "frame", 0.045, [-W / 2 - 0.05, H, 0], [W / 2 + 0.05, H, 0], 10),
            rod("chain", "chain", 0.008, [0, H - 0.04, 0], [0, 0.45, 0], 5, at=[[-0.75, 0, 0], [-0.35, 0, 0], [0.35, 0, 0], [0.75, 0, 0]]),
            box("seat", "seat", [0.45, 0.03, 0.17], [-0.55, 0.44, 0]),
            box("cradle", "cradle", [0.42, 0.2, 0.3], [0.55, 0.42, 0]),
        ])


def slide():
    H = 1.5
    return item("Slide", "garden", "a playground slide: a platform on four posts with a ladder up the back, guard rails, the steel chute curving down to the ground at the front",
        {"frame": "paint-blue", "deck": "#6b4a2e", "chute": "steel", "rail": "paint-yellow"}, [
            rod("posts", "frame", 0.04, [0, 0, 0], [0, H + 0.6, 0], 8, at=[[sx * 0.3, 0, sz * 0.3] for sx in (-1, 1) for sz in (-1, 1)]),
            box("deck", "deck", [0.66, 0.04, 0.66], [0, H, 0]),
            rod("railL", "rail", 0.02, [-0.3, H + 0.6, -0.3], [-0.3, H + 0.6, 0.3], 8, at=[[0, 0, 0], [0.6, 0, 0]]),
            *[rod(f"rung{i}", "frame", 0.015, [-0.3, y, -0.6 + 0.3 * y / H], [0.3, y, -0.6 + 0.3 * y / H], 6) for i, y in enumerate([0.3, 0.6, 0.9, 1.2])],
            rod("ladder", "frame", 0.03, [-0.3, 0, -0.6], [-0.3, H, -0.3], 8, at=[[0, 0, 0], [0.6, 0, 0]]),
            sweep("chute", "chute", [[0, H + 0.02, 0.33], [0, H - 0.3, 0.9], [0, 0.4, 2.0], [0, 0.12, 2.5]], section=[0.5, 0.03], up=[0, 1, 0]),
            sweep("chuteSideL", "chute", [[-0.25, H + 0.1, 0.33], [-0.25, H - 0.2, 0.9], [-0.25, 0.5, 2.0], [-0.25, 0.2, 2.5]], r=0.025, sides=6),
            sweep("chuteSideR", "chute", [[0.25, H + 0.1, 0.33], [0.25, H - 0.2, 0.9], [0.25, 0.5, 2.0], [0.25, 0.2, 2.5]], r=0.025, sides=6),
            rod("chuteFoot", "frame", 0.03, [0, 0, 2.45], [0, 0.11, 2.45], 8, at=[[-0.22, 0, 0], [0.22, 0, 0]]),
        ])


def seesaw():
    return item("Seesaw", "garden", "a playground seesaw: a long plank on its pivot stand, a handle and a rubber stop under each seat",
        {"plank": "paint-red", "frame": "paint-grey", "grip": "paint-yellow", "stop": "rubber"}, [
            box("stand", "frame", [0.12, 0.42, 0.3], [0, 0.21, 0]),
            rod("pivot", "frame", 0.03, [0, 0.45, -0.18], [0, 0.45, 0.18], 10),
            box("plank", "plank", [3.2, 0.05, 0.25], [0, 0.5, 0, 0, 0, 0]),
            rod("handle", "grip", 0.015, [0, 0.52, -0.12], [0, 0.75, -0.12], 6, at=[[-1.25, 0, 0], [-1.25, 0, 0.24], [1.25, 0, 0], [1.25, 0, 0.24]]),
            rod("handleBar", "grip", 0.015, [0, 0.75, -0.12], [0, 0.75, 0.12], 6, at=[[-1.25, 0, 0], [1.25, 0, 0]]),
            box("seat", "stop", [0.3, 0.03, 0.25], [-1.42, 0.54, 0], many=[[-1.42, 0.54, 0], [1.42, 0.54, 0]]),
            lathe("stop", "stop", [[0, 0], [0.08, 0], [0.08, 0.475], [0, 0.475]], [-1.4, 0, 0], many=[[-1.4, 0, 0], [1.4, 0, 0]], sides=10),
        ])


def barbecue():
    return item("Kettle barbecue", "garden", "a kettle barbecue: the round black bowl on three legs with two wheels, the ash catcher, the grill inside, the domed lid with its vent and handle, set ajar",
        {"enamel": "lacquer-black", "steel": "steel", "trim": "plastic-black", "coal": "#2b2420", "ember": "lamp-red"}, [
            rod("leg", "steel", 0.014, [0, 0.62, 0], [0, 0, 0], 8, at=[[0.2 * math.cos(a), 0, 0.2 * math.sin(a)] for a in (0.6, 2.7, 4.8)]),
            lathe("wheel", "trim", [[0, -0.02], [0.08, -0.02], [0.08, 0.02], [0, 0.02]], [0.2 * math.cos(2.7), 0.08, 0.2 * math.sin(2.7), 0, 90, 0], sides=12, many=[[0.2 * math.cos(2.7), 0.08, 0.2 * math.sin(2.7), 0, 90, 0], [0.2 * math.cos(4.8), 0.08, 0.2 * math.sin(4.8), 0, 90, 0]]),
            lathe("ashPan", "steel", [[0, 0.2], [0.12, 0.2], [0.14, 0.24], [0, 0.24]], [0, 0, 0], sides=14),
            rod("ashTie", "steel", 0.008, [0, 0.22, 0], [0.2, 0.22, 0], 6, at=[[0, 0, 0, -math.degrees(a)] for a in (0.6, 2.7, 4.8)]),
            lathe("bowl", "enamel", [[0, 0.62], [0.12, 0.63], [0.24, 0.7], [0.29, 0.8], [0.3, 0.86], [0.29, 0.86], [0, 0.86]], [0, 0, 0], sides=20),
            lathe("coal", "coal", [[0, 0.78], [0.2, 0.78], [0, 0.8]], [0, 0, 0], sides=12),
            lathe("embers", "ember", [[0, 0.79], [0.1, 0.79], [0, 0.805]], [0, 0, 0], sides=10),
            lathe("grill", "steel", [[0, 0.84], [0.28, 0.84], [0.28, 0.846], [0, 0.846]], [0, 0, 0], sides=20),
            hinge("lid", [0, 0.86, -0.3], [
                lathe("dome", "enamel", [[0.3, 0.86], [0.29, 0.94], [0.24, 1.03], [0.12, 1.09], [0, 1.1]], [0, 0, 0], sides=20),
                lathe("vent", "steel", [[0, 1.095], [0.04, 1.095], [0.04, 1.105], [0, 1.11]], [0, 0, 0], sides=10),
                box("lidHandle", "trim", [0.14, 0.03, 0.03], [0, 1.12, 0.06]),
                rod("lidHandlePost", "steel", 0.006, [-0.05, 1.08, 0.06], [-0.05, 1.12, 0.06], 6, at=[[0, 0, 0], [0.1, 0, 0]]),
            ], axis=(1, 0, 0), max_=-40, open=0.3),
            box("sideHandle", "trim", [0.03, 0.03, 0.14], [0.33, 0.8, 0]),
            rod("sideHandlePost", "steel", 0.006, [0.29, 0.8, -0.05], [0.33, 0.8, -0.05], 6, at=[[0, 0, 0], [0, 0, 0.1]]),
        ])


def parasol_table():
    return item("Garden table and parasol", "garden", "a round garden table on its pedestal, a parasol through its middle -- the pole, the ribs and the canvas -- in its heavy base, two folding chairs",
        {"table": "paint-white", "canvas": "#d8c39a", "pole": "#6b4a2e", "base": "concrete", "chair": "paint-white"}, [
            lathe("base", "base", [[0, 0], [0.25, 0], [0.24, 0.08], [0.05, 0.1], [0, 0.1]], [0, 0, 0], sides=16),
            rod("pole", "pole", 0.022, [0, 0.1, 0], [0, 2.4, 0], 10),
            lathe("tableTop", "table", [[0, 0.72], [0.5, 0.72], [0.5, 0.75], [0, 0.75]], [0, 0, 0], sides=24),
            lathe("pedestal", "table", [[0.06, 0.1], [0.045, 0.3], [0.045, 0.72], [0.06, 0.72]], [0, 0, 0], sides=12, caps=False),
            *[rod(f"tableFoot{i}", "table", 0.02, [0, 0.1, 0], [0.4 * math.cos(a), 0.01, 0.4 * math.sin(a)], 6) for i, a in enumerate([0.3, 1.87, 3.44, 5.01])],
            lathe("canopy", "canvas", [[1.3, 1.95], [0.9, 2.12], [0.4, 2.3], [0, 2.38]], [0, 0, 0], sides=8, caps=False, double=True),
            *[rod(f"rib{i}", "pole", 0.008, [0, 2.36, 0], [1.29 * math.cos(a), 1.95, 1.29 * math.sin(a)], 5) for i, a in enumerate([k * math.pi / 4 + math.pi / 8 for k in range(8)])],
            lathe("finial", "pole", [[0, 2.38], [0.03, 2.38], [0, 2.46]], [0, 0, 0], sides=8),
            *[box(f"chair{i}", "chair", [0.44, 0.03, 0.42], [0.78 * math.cos(a), 0.45, 0.78 * math.sin(a), -math.degrees(a) + 90, 0, 0]) for i, a in enumerate([0.0, math.pi])],
            *[box(f"chairBack{i}", "chair", [0.44, 0.42, 0.03], [0.98 * math.cos(a), 0.68, 0.98 * math.sin(a), -math.degrees(a) + 90, -10, 0]) for i, a in enumerate([0.0, math.pi])],
            *[rod(f"chairLeg{i}{j}", "chair", 0.012, [r1 * math.cos(a) + dz * math.sin(a), 0, r1 * math.sin(a) - dz * math.cos(a)], [r2 * math.cos(a) + dz * math.sin(a), y2, r2 * math.sin(a) - dz * math.cos(a)], 6)
              for i, a in enumerate([0.0, math.pi]) for j, (r1, r2, y2) in enumerate([(0.6, 0.98, 0.9), (0.98, 0.6, 0.45)]) for dz in (-0.2, 0.2)],
        ])


def recycling_bins():
    cols = [("paper", "paint-blue"), ("glass", "paint-green"), ("packaging", "paint-yellow"), ("rest", "paint-black")]
    parts = [box("pad", "concrete", [2.9, 0.08, 1.0], [0, 0.04, 0])]
    for i, (k, c) in enumerate(cols):
        x = -1.05 + 0.7 * i
        parts += [box(f"bin_{k}", c, [0.6, 1.0, 0.72], [x, 0.58, 0]),
                  lathe(f"wheel_{k}", "rubber", [[0, -0.02], [0.1, -0.02], [0.1, 0.02], [0, 0.02]], [x - 0.22, 0.18, -0.3, 0, 90, 0], many=[[x - 0.22, 0.18, -0.3, 0, 90, 0], [x + 0.22, 0.18, -0.3, 0, 90, 0]], sides=12),
                  hinge(f"lid_{k}", [x, 1.08, -0.36], [box(f"lidTop_{k}", c, [0.62, 0.04, 0.76], [x, 1.1, 0])], axis=(1, 0, 0), max_=-95),
                  box(f"label_{k}", "paint-white", [0.3, 0.1, 0.004], [x, 0.85, 0.362]),
                  box(f"handle_{k}", "plastic-black", [0.5, 0.03, 0.04], [x, 1.02, -0.38])]
    return item("Recycling bins", "garden", "a row of wheelie bins on a concrete pad, sorted by colour: paper (blue), glass (green), packaging (yellow), the rest (black); each on two wheels, its lid hinged at the back, its label",
        {}, parts, params={"open": 0})


def ev_charger():
    return item("Charging post", "garden", "an electric car's charging post on its concrete footing: the pillar with its screen and its lit ring, the cable coiled on its hook, the plug in its holster",
        {"body": "paint-white", "trim": "#2a6b4a", "screen": "screen", "base": "concrete", "cable": "plastic-black", "lamp": "lamp-green"}, [
            box("footing", "base", [0.4, 0.1, 0.3], [0, 0.05, 0]),
            box("pillar", "body", [0.28, 1.3, 0.18], [0, 0.75, 0]),
            box("band", "trim", [0.282, 0.12, 0.182], [0, 1.3, 0]),
            box("screen", "screen", [0.16, 0.1, 0.004], [0, 1.15, 0.091]),
            ring("lightRing", "lamp", 0.04, 0.006, [0, 1.0, 0.092, 0, 90, 0]),
            box("hook", "trim", [0.06, 0.03, 0.08], [0.17, 0.9, 0]),
            ring("coil", "cable", 0.12, 0.012, [0.2, 0.84, 0, 0, 0, 90]),
            box("holster", "trim", [0.06, 0.1, 0.08], [-0.17, 0.85, 0]),
            box("plug", "cable", [0.05, 0.14, 0.05], [-0.17, 0.93, 0]),
            sweep("cable", "cable", [[0.2, 0.72, 0], [0.12, 0.4, 0.15], [-0.1, 0.45, 0.15], [-0.17, 0.86, 0.03]], r=0.012, sides=6),
        ])


def kick_scooter():
    return item("Kick scooter", "garden", "a folding aluminium kick scooter: the deck on two small polyurethane wheels, the rear brake over the back wheel, the steering column with its T-bar and grips",
        {"alu": "aluminium", "wheel": "plastic-grey", "grip": "rubber", "deck": "plastic-black"}, [
            lathe("wheelF", "wheel", [[0, -0.012], [0.1, -0.012], [0.1, 0.012], [0, 0.012]], [0.38, 0.1, 0, 0, 90, 0], sides=14),
            lathe("wheelR", "wheel", [[0, -0.012], [0.1, -0.012], [0.1, 0.012], [0, 0.012]], [-0.36, 0.1, 0, 0, 90, 0], sides=14),
            box("deck", "alu", [0.6, 0.03, 0.12], [0, 0.085, 0]),
            box("grip", "deck", [0.56, 0.004, 0.11], [0, 0.102, 0]),
            box("brake", "alu", [0.16, 0.012, 0.06], [-0.34, 0.205, 0, 0, 0, -8]),
            rod("rearFork", "alu", 0.01, [-0.28, 0.09, 0.03], [-0.36, 0.1, 0.03], 6, at=[[0, 0, 0], [0, 0, -0.06]]),
            rod("frontFork", "alu", 0.012, [0.38, 0.1, 0.025], [0.36, 0.25, 0.025], 6, at=[[0, 0, 0], [0, 0, -0.05]]),
            rod("neck", "alu", 0.02, [0.29, 0.09, 0], [0.36, 0.25, 0], 8),
            rod("column", "alu", 0.016, [0.36, 0.2, 0], [0.33, 0.95, 0], 8),
            rod("tbar", "alu", 0.012, [0.33, 0.95, -0.22], [0.33, 0.95, 0.22], 8),
            rod("grips", "grip", 0.017, [0.33, 0.95, 0.12], [0.33, 0.95, 0.22], 8, at=[[0, 0, 0], [0, 0, -0.34]]),
        ])


def lawnmower():
    return item("Push lawnmower", "garden", "a petrol rotary lawnmower: the steel deck on four wheels, the engine with its pull cord and fuel cap, the folding handle with its bail bar, the grass box at the back",
        {"deck": "paint-red", "engine": "plastic-black", "wheel": "plastic-black", "handle": "paint-grey", "box": "plastic-grey", "steel": "steel"}, [
            box("deck", "deck", [0.5, 0.1, 0.48], [0.05, 0.15, 0], round=0.04),
            lathe("wheel", "wheel", [[0, -0.02], [0.09, -0.02], [0.09, 0.02], [0, 0.02]], [0, 0.09, 0, 0, 90, 0], sides=12, many=[[sx, 0.09, sz, 0, 90, 0] for sx in (-0.15, 0.25) for sz in (-0.26, 0.26)]),
            rod("axle", "steel", 0.008, [0, 0.09, -0.26], [0, 0.09, 0.26], 6, at=[[-0.15, 0, 0], [0.25, 0, 0]]),
            lathe("engine", "engine", [[0, 0.2], [0.13, 0.2], [0.12, 0.33], [0, 0.36]], [0.08, 0, 0], sides=12),
            lathe("fuelCap", "deck", [[0, 0], [0.025, 0], [0.025, 0.02], [0, 0.02]], [0.03, 0.34, 0.05], sides=8),
            rod("handle", "handle", 0.012, [-0.2, 0.2, -0.2], [-0.62, 0.95, -0.2], 8, at=[[0, 0, 0], [0, 0, 0.4]]),
            rod("handleTop", "handle", 0.012, [-0.62, 0.95, -0.2], [-0.62, 0.95, 0.2], 8),
            rod("bail", "steel", 0.008, [-0.6, 0.93, -0.18], [-0.6, 0.93, 0.18], 6),
            rod("handleFoot", "handle", 0.012, [-0.2, 0.2, -0.2], [-0.15, 0.17, -0.2], 6, at=[[0, 0, 0], [0, 0, 0.4]]),
            box("grassBox", "box", [0.28, 0.26, 0.36], [-0.34, 0.28, 0]),
            rod("pullCord", "engine", 0.004, [0.0, 0.32, 0], [-0.5, 0.82, -0.18], 4),
        ])


def trampoline():
    R, H = 1.8, 0.75
    return item("Garden trampoline", "garden", "a round garden trampoline: its steel ring on bowed legs, the springs round the black mat, the padded rim, the safety net on its poles",
        {"frame": "paint-grey", "mat": "plastic-black", "pad": "paint-blue", "net": "#202020", "spring": "steel"}, [
            ring("ringFrame", "frame", R, 0.025, [0, H, 0]),
            *[sweep(f"leg{i}", "frame", [[R * math.cos(a - 0.25), H, R * math.sin(a - 0.25)], [R * 1.02 * math.cos(a), 0.0, R * 1.02 * math.sin(a)], [R * math.cos(a + 0.25), H, R * math.sin(a + 0.25)]], r=0.022, sides=6) for i, a in enumerate([k * math.pi / 3 for k in range(6)])],
            lathe("mat", "mat", [[0, H - 0.005], [R - 0.25, H - 0.005], [R - 0.25, H + 0.005], [0, H + 0.005]], [0, 0, 0], sides=28),
            *[rod(f"spring{i}", "spring", 0.008, [(R - 0.25) * math.cos(a), H, (R - 0.25) * math.sin(a)], [R * math.cos(a), H, R * math.sin(a)], 4) for i, a in enumerate([k * math.pi / 18 for k in range(36)])],
            ring("pad", "pad", R - 0.1, 0.06, [0, H + 0.05, 0]),
            *[rod(f"pole{i}", "pad", 0.02, [R * math.cos(a), H, R * math.sin(a)], [R * math.cos(a), H + 1.8, R * math.sin(a)], 8) for i, a in enumerate([k * math.pi / 3 + math.pi / 6 for k in range(6)])],
            # (the safety net as its cords: rings round, lines up between the poles -- a see-through mesh)
            *[ring(f"netRing{i}", "net", R, 0.004, [0, H + 0.06 + 0.43 * (i + 1), 0]) for i in range(3)],
            *[rod(f"netLine{i}", "net", 0.004, [R * math.cos(a), H + 0.06, R * math.sin(a)], [R * math.cos(a), H + 1.78, R * math.sin(a)], 3) for i, a in enumerate([k * math.pi / 12 for k in range(24)])],
            ring("netTop", "pad", R, 0.015, [0, H + 1.78, 0]),
        ])


# ---- THE SECOND ROUND (2026-12-08): more of the house -----------------------------------------------------------------
def bathtub():
    # A BUILT-IN BATH along the wall at -z: the acrylic tub behind its front panel, the mixer and spout on the rim at the
    # tap end (+x), the waste and overflow, a bath mat on the floor in front
    W, D, H = 1.7, 0.75, 0.56
    return item("Bathtub", "household", "a built-in bath against the wall: the acrylic tub behind its front panel, the mixer and spout on the rim at the tap end, the plug on its chain, a bath mat in front",
        {"tub": "paint-white", "inside": "#e9eeee", "chrome": "chrome", "mat": "paint-blue", "tile": "#dfe6e4"}, [
            box("panel", "tub", [W, H, D], [0, H / 2, 0]),
            box("well", "inside", [W - 0.16, 0.004, D - 0.2], [0, H + 0.002, 0.01]),
            box("splash", "tile", [W, 0.5, 0.015], [0, H + 0.25, -D / 2 - 0.0075]),
            lathe("tapBody", "chrome", [[0, 0], [0.03, 0], [0.026, 0.1], [0, 0.1]], [W / 2 - 0.12, H, -D / 2 + 0.1], sides=10),
            rod("spout", "chrome", 0.014, [W / 2 - 0.12, H + 0.08, -D / 2 + 0.1], [W / 2 - 0.22, H + 0.08, -D / 2 + 0.1], 8),
            rod("lever", "chrome", 0.007, [W / 2 - 0.12, H + 0.1, -D / 2 + 0.1], [W / 2 - 0.12, H + 0.13, -D / 2 + 0.17], 6),
            lathe("overflow", "chrome", [[0, 0], [0.03, 0], [0.03, 0.006], [0, 0.006]], [W / 2 - 0.1, H + 0.004, -0.1], sides=10),
            box("mat", "mat", [0.8, 0.012, 0.5], [0, 0.006, D / 2 + 0.25]),
        ])


def dishwasher():
    # A DISHWASHER under the worktop: the white cabinet on its plinth, the drop-down door (hinged at its foot) with the
    # control strip and the recessed handle along its top
    W, H, D = 0.6, 0.85, 0.6
    return item("Dishwasher", "household", "a freestanding dishwasher: the white cabinet, the drop-down door hinged at its foot, the control strip and its buttons along the top, the handle, the plinth",
        {"body": "paint-white", "strip": "plastic-grey", "plinth": "plastic-black", "lamp": "lamp-green", "steel": "steel"}, [
            box("plinth", "plinth", [W - 0.02, 0.1, D - 0.06], [0, 0.05, -0.03]),
            box("body", "body", [W, H - 0.1, D - 0.04], [0, 0.1 + (H - 0.1) / 2, -0.02]),
            hinge("door", [0, 0.1, D / 2 - 0.02], [
                box("doorLeaf", "body", [W, H - 0.1, 0.04], [0, 0.1 + (H - 0.1) / 2, D / 2]),
                box("strip", "strip", [W - 0.04, 0.08, 0.006], [0, H - 0.06, D / 2 + 0.023]),
                box("button", "steel", [0.025, 0.02, 0.01], [-0.2, H - 0.06, D / 2 + 0.028], many=[[-0.2 + 0.05 * i, H - 0.06, D / 2 + 0.028] for i in range(4)]),
                box("light", "lamp", [0.01, 0.01, 0.006], [0.15, H - 0.06, D / 2 + 0.027]),
                box("handle", "steel", [0.3, 0.02, 0.025], [0, H - 0.13, D / 2 + 0.03]),
            ], axis=(1, 0, 0), max_=85),
        ], params={"open": 0})


def chest_of_drawers():
    # A CHEST OF DRAWERS: the carcass on a plinth, four drawer fronts (the top two half-width), their knobs, the top
    # overhanging a little
    W, H, D = 0.9, 0.85, 0.45
    rows = [0.12, 0.33, 0.53, 0.7]
    fronts, knobs = [], []
    for i, y in enumerate(rows):
        h = 0.18 if i < 3 else 0.14
        if i < 3:
            fronts.append([0, y + h / 2, D / 2 + 0.009]); knobs += [[-0.22, y + h / 2, D / 2 + 0.03], [0.22, y + h / 2, D / 2 + 0.03]]
    return item("Chest of drawers", "household", "a chest of drawers: the carcass on its plinth, three wide drawers and two small ones over them, wooden knobs, the top overhanging the sides",
        {"wood": "oak", "front": "#b88a5a", "knob": "walnut"}, [
            box("plinth", "wood", [W - 0.04, 0.08, D - 0.04], [0, 0.04, -0.01]),
            box("carcass", "wood", [W, H - 0.1, D], [0, 0.08 + (H - 0.1) / 2, 0]),
            box("top", "wood", [W + 0.03, 0.025, D + 0.02], [0, H - 0.02 + 0.0125, 0.005]),
            box("drawer", "front", [W - 0.06, 0.18, 0.018], fronts[0], many=fronts),
            box("smallDrawer", "front", [W / 2 - 0.045, 0.14, 0.018], [-W / 4 + 0.0075, 0.77, D / 2 + 0.009], many=[[-W / 4 + 0.0075, 0.77, D / 2 + 0.009], [W / 4 - 0.0075, 0.77, D / 2 + 0.009]]),
            box("knob", "knob", [0.03, 0.03, 0.025], knobs[0], many=knobs + [[-W / 4, 0.77, D / 2 + 0.03], [W / 4, 0.77, D / 2 + 0.03]], round=0.012),
        ])


def cot():
    # A BABY'S COT: four corner posts, solid head and foot boards, slatted sides between top and bottom rails, the
    # mattress on its base board
    L, Wd, H = 1.24, 0.66, 0.92
    x0, z0 = L / 2, Wd / 2
    slats = [-x0 + 0.08 * (i + 1) for i in range(int((L - 0.1) / 0.08))]
    return item("Cot", "household", "a baby's cot: four corner posts, the head and foot boards, slatted sides between their rails, the mattress on its base board, a small blanket",
        {"wood": "birch", "mattress": "paint-white", "blanket": "#a8c8e0"}, [
            rod("post", "wood", 0.024, [-x0, 0, -z0], [-x0, H, -z0], 8, at=[[0, 0, 0], [2 * x0, 0, 0], [0, 0, 2 * z0], [2 * x0, 0, 2 * z0]]),
            box("endBoard", "wood", [0.02, 0.62, Wd - 0.04], [-x0, 0.27 + 0.31, 0], many=[[-x0, 0.58, 0], [x0, 0.58, 0]]),
            rod("rail", "wood", 0.018, [-x0, 0.25, -z0], [x0, 0.25, -z0], 8, at=[[0, 0, 0], [0, 0.63, 0], [0, 0, 2 * z0], [0, 0.63, 2 * z0]]),
            *[rod(f"slat{s}", "wood", 0.01, [x, 0.25, -z0], [x, 0.88, -z0], 6, at=[[0, 0, 0], [0, 0, 2 * z0]]) for s, x in enumerate(slats)],
            box("base", "wood", [L - 0.02, 0.02, Wd - 0.02], [0, 0.29, 0]),
            box("mattress", "mattress", [L - 0.06, 0.1, Wd - 0.06], [0, 0.35, 0], round=0.03),
            box("blanket", "blanket", [0.5, 0.02, Wd - 0.1], [0.25, 0.41, 0], round=0.01),
        ])


def stepladder():
    # AN ALUMINIUM STEPLADDER open on the floor: two front stiles with three treads, the back stiles, the top platform
    # they both hinge on, the spreader stays, rubber feet
    Ht = 1.2
    def zf(y): return 0.32 - 0.3 * y / Ht   # (the front stiles' z at height y)
    return item("Stepladder", "household", "an aluminium stepladder standing open: the front stiles with three treads, the back stiles, the top platform, the spreader stays between them, rubber feet",
        {"alu": "aluminium", "tread": "#9aa0a4", "foot": "rubber", "top": "plastic-grey"}, [
            rod("frontStile", "alu", 0.016, [-0.23, 0, zf(0)], [-0.2, Ht, zf(Ht)], 6),
            rod("frontStileR", "alu", 0.016, [0.23, 0, zf(0)], [0.2, Ht, zf(Ht)], 6),
            *[box(f"tread{i}", "tread", [0.44 - 0.05 * y / Ht, 0.03, 0.1], [0, y, zf(y) - 0.02]) for i, y in enumerate([0.3, 0.58, 0.86])],
            rod("backStile", "alu", 0.016, [-0.23, 0, -0.38], [-0.2, Ht, -0.02], 6),
            rod("backStileR", "alu", 0.016, [0.23, 0, -0.38], [0.2, Ht, -0.02], 6),
            box("top", "top", [0.48, 0.05, 0.16], [0, Ht + 0.01, 0]),
            rod("stay", "alu", 0.006, [-0.22, 0.6, zf(0.6)], [-0.22, 0.6, -0.38 + 0.36 * 0.5], 4),
            rod("stayR", "alu", 0.006, [0.22, 0.6, zf(0.6)], [0.22, 0.6, -0.38 + 0.36 * 0.5], 4),
            box("foot", "foot", [0.05, 0.03, 0.05], [-0.23, 0.015, zf(0)], many=[[-0.23, 0.015, zf(0)], [0.23, 0.015, zf(0)], [-0.23, 0.015, -0.38], [0.23, 0.015, -0.38]]),
        ])


def laundry_basket():
    return item("Laundry basket", "household", "a round woven laundry basket: its tapered wall, the rim with two handle slots, a towel and a shirt heaped in it",
        {"weave": "cane", "rim": "#c9b48a", "towel": "#d97c6c", "shirt": "paint-white"}, [
            lathe("basket", "weave", [[0, 0], [0.19, 0], [0.24, 0.5], [0.225, 0.5], [0.175, 0.015], [0, 0.015]], [0, 0, 0], sides=18),
            ring("rim", "rim", 0.235, 0.012, [0, 0.5, 0]),
            box("handle", "rim", [0.1, 0.04, 0.03], [0, 0.46, 0.226], many=[[0, 0.46, 0.226], [0, 0.46, -0.226]]),
            sphere("towel", "towel", 0.16, [0.03, 0.42, 0.02], stretch=[1.2, 0.5, 1]),
            sphere("shirt", "shirt", 0.11, [-0.06, 0.48, -0.05], stretch=[1.3, 0.4, 1]),
        ])


def cheval_mirror():
    # A CHEVAL MIRROR: a tall framed glass that tilts between two uprights on splayed feet, a stretcher low between them
    return item("Cheval mirror", "household", "a cheval mirror: the tall framed glass tilting on its pivots between two uprights, the uprights on their feet, the stretcher between them",
        {"wood": "mahogany", "glass": "glass-light", "brass": "brass"}, [
            box("foot", "wood", [0.06, 0.05, 0.46], [-0.31, 0.025, 0], many=[[-0.31, 0.025, 0], [0.31, 0.025, 0]], round=0.015),
            rod("upright", "wood", 0.022, [-0.31, 0.05, 0], [-0.31, 1.55, 0], 8, at=[[0, 0, 0], [0.62, 0, 0]]),
            rod("stretcher", "wood", 0.015, [-0.31, 0.2, 0], [0.31, 0.2, 0], 8),
            hinge("glassFrame", [0, 0.95, 0], [
                box("frame", "wood", [0.52, 1.3, 0.035], [0, 0.95, 0]),
                box("glass", "glass", [0.46, 1.24, 0.006], [0, 0.95, 0.019]),
            ], axis=(1, 0, 0), max_=20),
            rod("pivot", "brass", 0.01, [-0.32, 0.95, 0], [0.32, 0.95, 0], 8),
            lathe("finial", "brass", [[0, 0], [0.025, 0.01], [0.02, 0.04], [0, 0.05]], [-0.31, 1.55, 0], many=[[-0.31, 1.55, 0], [0.31, 1.55, 0]], sides=8),
        ], params={"open": 0})


def sewing_machine():
    # AN ELECTRIC SEWING MACHINE: the bed, the pillar at the right, the arm across to the head over the needle plate, the
    # needle and presser foot, the handwheel on the right, a spool on its pin, the foot pedal and its cable
    return item("Sewing machine", "household", "an electric sewing machine: the bed, the pillar and the arm over to the head, the needle and presser foot over the plate, the handwheel, a spool of thread on its pin, the foot pedal on its cable",
        {"body": "paint-cream", "steel": "steel", "wheel": "plastic-grey", "thread": "paint-red", "pedal": "plastic-black", "cable": "plastic-black"}, [
            box("bed", "body", [0.42, 0.07, 0.19], [0, 0.035, 0], round=0.02),
            box("plate", "steel", [0.08, 0.004, 0.08], [-0.14, 0.072, 0.02]),
            box("pillar", "body", [0.1, 0.22, 0.15], [0.13, 0.18, -0.01], round=0.02),
            box("arm", "body", [0.42, 0.08, 0.13], [0, 0.32, -0.01], round=0.03),
            box("head", "body", [0.09, 0.13, 0.13], [-0.15, 0.22, -0.01], round=0.02),
            rod("needleBar", "steel", 0.004, [-0.16, 0.16, 0.02], [-0.16, 0.08, 0.02], 6),
            box("presser", "steel", [0.03, 0.006, 0.03], [-0.15, 0.077, 0.02]),
            lathe("handwheel", "wheel", [[0, -0.03], [0.055, -0.03], [0.055, 0], [0, 0]], [0.21, 0.29, 0, 0, 0, 90], sides=16),
            rod("spoolPin", "steel", 0.003, [0.05, 0.36, -0.03], [0.05, 0.41, -0.03], 4),
            lathe("spool", "thread", [[0, 0], [0.014, 0], [0.014, 0.04], [0, 0.04]], [0.05, 0.36, -0.03], sides=10),
            box("pedal", "pedal", [0.12, 0.05, 0.16], [0.35, 0.025, 0.25], round=0.02),
            sweep("cable", "cable", [[0.21, 0.04, -0.06], [0.28, 0.01, 0.05], [0.35, 0.01, 0.17]], r=0.004, sides=4),
        ])


def standing_fan():
    # A PEDESTAL FAN: the round base, the telescopic pole, the motor, three blades on their hub behind the wire guard
    return item("Standing fan", "household", "a pedestal fan: its round weighted base, the pole, the motor housing, three blades on the hub turning behind the wire guard",
        {"base": "plastic-white", "pole": "chrome", "motor": "plastic-white", "blade": "glass-light", "guard": "chrome"}, [
            lathe("base", "base", [[0, 0], [0.2, 0], [0.18, 0.04], [0.04, 0.06], [0, 0.06]], [0, 0, 0], sides=20),
            rod("pole", "pole", 0.016, [0, 0.05, 0], [0, 1.12, 0], 8),
            sphere("motor", "motor", 0.075, [0, 1.17, -0.01], stretch=[1, 1, 1.2]),
            rod("spindle", "pole", 0.008, [0, 1.17, 0.07], [0, 1.17, 0.13], 6),
            use("blades", C + "rotor", [0, 1.17, 0.13, 0, 90, 0], {"shape": "fan", "n": 3, "R": 0.175, "c": 0.19, "t": 0.006, "pitch": 24, "hubR": 0.036, "hubH": 0.05}, {"hub": "motor"}),
            # (the cage: a hoop, and wires bulging from it to a boss before and behind)
            ring("guard", "guard", 0.23, 0.005, [0, 1.17, 0.13, 0, 90, 0]),
            lathe("boss", "motor", [[0.045, 0], [0.045, 0.008], [0, 0.012]], [0, 1.17, 0.205, 0, 90, 0], sides=18),
            *[sweep(f"cage{s}", "guard", [[0, 0.03, z], [0, 0.13, 0.9 * z], [0, 0.205, 0.55 * z], [0, 0.23, 0]], r=0.0018, sides=3, seg=2, at=[0, 1.17, 0.13], around={"n": 30, "r": 0, "plane": "xy"}) for s, z in (("Front", 0.078), ("Back", -0.075))],
        ])


def shoe_rack():
    return item("Shoe rack", "household", "a hall shoe rack: two side panels, three shelves, a pair of trainers and a pair of boots on them",
        {"wood": "pine", "shoe": "plastic-white", "sole": "rubber", "boot": "leather-dark"}, [
            box("side", "wood", [0.02, 0.6, 0.3], [-0.35, 0.3, 0], many=[[-0.35, 0.3, 0], [0.35, 0.3, 0]]),
            box("shelf", "wood", [0.68, 0.016, 0.28], [0, 0.1, 0], many=[[0, 0.1, 0], [0, 0.32, 0], [0, 0.584, 0]]),
            box("trainer", "shoe", [0.1, 0.08, 0.27], [-0.2, 0.148, 0], many=[[-0.2, 0.148, 0], [-0.08, 0.148, 0]], round=0.035),
            box("boot", "boot", [0.1, 0.2, 0.27], [0.12, 0.428, 0], many=[[0.12, 0.428, 0], [0.24, 0.428, 0]], round=0.04),
        ])


# ---- THE SECOND ROUND: the garden ------------------------------------------------------------------------------------
def wheelbarrow():
    # A WHEELBARROW: the steel tray on its tube frame, the wheel at the front on its axle, two legs, the grips
    wx, wy = 0.6, 0.18
    def frame_at(x):   # (a frame tube's y and z at x: from the axle out to the grips)
        t = (wx - x) / (wx + 0.8); return wy + 0.44 * t, 0.05 + 0.23 * t
    y35, z35 = frame_at(-0.35)
    yb = frame_at(0.02)[0] + 0.016   # (the tray's floor, on the frame tubes)
    return item("Wheelbarrow", "garden", "a builder's wheelbarrow: the steel tray on its tube frame, the pneumatic wheel at the front, the two legs at the back, the rubber grips",
        {"tray": "paint-green", "frame": "paint-grey", "tyre": "rubber", "hub": "steel", "grip": "rubber"}, [
            ring("tyre", "tyre", 0.14, 0.04, [wx, wy, 0, 0, 90, 0]),
            lathe("hub", "hub", [[0, -0.04], [0.1, -0.04], [0.1, 0.04], [0, 0.04]], [wx, wy, 0, 0, 90, 0], sides=14),
            rod("axle", "hub", 0.01, [wx, wy, -0.07], [wx, wy, 0.07], 6),
            rod("frame", "frame", 0.016, [wx, wy, 0.06], [-0.8, wy + 0.44, 0.28], 8),
            rod("frameL", "frame", 0.016, [wx, wy, -0.06], [-0.8, wy + 0.44, -0.28], 8),
            # (the tray: an open tub -- its flat bottom on the frame, the sides splayed out, the front sloping far forward)
            box("trayBottom", "tray", [0.5, 0.02, 0.36], [0.02, yb + 0.01, 0]),
            box("traySide", "tray", [0.74, 0.24, 0.015], [0.03, yb + 0.116, 0.211, 0, 15, 0]),
            box("traySideL", "tray", [0.74, 0.24, 0.015], [0.03, yb + 0.116, -0.211, 0, -15, 0]),
            box("trayFront", "tray", [0.015, 0.26, 0.6], [0.02 + 0.25 + 0.13 * math.sin(math.radians(30)), yb + 0.13 * math.cos(math.radians(30)), 0, 0, 0, -30]),
            box("trayBack", "tray", [0.015, 0.24, 0.6], [0.02 - 0.25 - 0.12 * math.sin(math.radians(12)), yb + 0.12 * math.cos(math.radians(12)), 0, 0, 0, 12]),
            rod("leg", "frame", 0.014, [-0.35, y35, z35], [-0.35, 0, z35 + 0.02], 6),
            rod("legL", "frame", 0.014, [-0.35, y35, -z35], [-0.35, 0, -z35 - 0.02], 6),
            rod("brace", "frame", 0.01, [-0.35, y35 - 0.1, -z35], [-0.35, y35 - 0.1, z35], 6),
            rod("grip", "grip", 0.02, [-0.68, wy + 0.405, 0.255], [-0.84, wy + 0.455, 0.29], 8),
            rod("gripL", "grip", 0.02, [-0.68, wy + 0.405, -0.255], [-0.84, wy + 0.455, -0.29], 8),
        ])


def hose_reel():
    # A GARDEN HOSE REEL: the drum with the green hose wound on it between two side wheels, on its tube frame, the crank,
    # the hose's end lying out on the grass with its spray gun
    Y = 0.36
    return item("Hose reel", "garden", "a garden hose reel: the green hose wound on its drum between the side wheels, the tube frame on the ground, the crank handle, the free end lying out with its spray gun",
        {"frame": "paint-grey", "hose": "paint-green", "wheel": "plastic-black", "gun": "paint-orange", "steel": "steel"}, [
            lathe("coil", "hose", [[0, -0.13], [0.19, -0.13], [0.19, 0.13], [0, 0.13]], [0, Y, 0, 0, 90, 0], sides=20),
            ring("wheel", "wheel", 0.2, 0.015, [0, Y, 0.14, 0, 90, 0]),
            ring("wheelL", "wheel", 0.2, 0.015, [0, Y, -0.14, 0, 90, 0]),
            rod("axle", "steel", 0.012, [0, Y, -0.19], [0, Y, 0.19], 8),
            rod("frame", "frame", 0.014, [-0.25, 0.0, 0.18], [0, Y, 0.18], 6, at=[[0, 0, 0], [0, 0, -0.36]]),
            rod("frameB", "frame", 0.014, [0.25, 0.0, 0.18], [0, Y, 0.18], 6, at=[[0, 0, 0], [0, 0, -0.36]]),
            rod("foot", "frame", 0.014, [-0.25, 0.014, 0.18], [0.25, 0.014, 0.18], 6, at=[[0, 0, 0], [0, 0, -0.36]]),
            rod("crank", "steel", 0.01, [0, Y, 0.19], [0.12, Y + 0.05, 0.19], 6),
            rod("crankGrip", "wheel", 0.014, [0.12, Y + 0.05, 0.19], [0.12, Y + 0.05, 0.26], 6),
            sweep("hoseEnd", "hose", [[0.05, Y - 0.18, 0.05], [0.2, 0.05, 0.15], [0.45, 0.015, 0.3], [0.75, 0.015, 0.35]], r=0.013, sides=6),
            box("gun", "gun", [0.14, 0.04, 0.04], [0.8, 0.02, 0.36, -10, 0, 0], round=0.015),
        ])


def picnic_table():
    # A PICNIC TABLE with its benches joined on: the plank top and the two bench seats on A-frame legs, the cross bars
    # under the benches and the cleats under the top
    L = 1.8
    def leg_z(y): return 0.25 + 0.45 * (0.72 - y) / 0.72
    return item("Picnic table", "garden", "a wooden picnic table with its two benches built on: the plank top and seats, the A-frame legs at each end, the cross bars under the benches, the cleats under the top",
        {"wood": "planks-pine"}, [
            *[box(f"top{i}", "wood", [L, 0.04, 0.135], [0, 0.74, -0.28 + 0.14 * i]) for i in range(5)],
            box("bench", "wood", [L, 0.04, 0.25], [0, 0.44, 0.62], many=[[0, 0.44, 0.62], [0, 0.44, -0.62]]),
            box("cleat", "wood", [0.06, 0.05, 0.7], [-0.7, 0.695, 0], many=[[-0.7, 0.695, 0], [0.7, 0.695, 0], [0, 0.695, 0]]),
            box("crossBar", "wood", [0.06, 0.06, 1.5], [-0.7, 0.39, 0], many=[[-0.7, 0.39, 0], [0.7, 0.39, 0]]),
            rod("leg", "wood", 0.035, [-0.7, 0.71, 0.25], [-0.7, 0.0, 0.7], 4, at=[[0, 0, 0], [1.4, 0, 0]]),
            rod("legB", "wood", 0.035, [-0.7, 0.71, -0.25], [-0.7, 0.0, -0.7], 4, at=[[0, 0, 0], [1.4, 0, 0]]),
        ])


def sandpit():
    return item("Sandpit", "garden", "a children's sandpit: four boards round a square of sand, corner seats, a bucket and a spade left in it",
        {"wood": "planks-pine", "sand": "#e6d3a0", "bucket": "paint-red", "spade": "paint-blue"}, [
            box("board", "wood", [1.5, 0.26, 0.04], [0, 0.13, 0.73], many=[[0, 0.13, 0.73], [0, 0.13, -0.73]]),
            box("boardSide", "wood", [0.04, 0.26, 1.42], [0.73, 0.13, 0], many=[[0.73, 0.13, 0], [-0.73, 0.13, 0]]),
            box("sand", "sand", [1.42, 0.18, 1.42], [0, 0.09, 0]),
            box("seat", "wood", [0.3, 0.03, 0.3], [-0.58, 0.275, -0.58], many=[[-0.58, 0.275, -0.58], [0.58, 0.275, 0.58]]),
            lathe("bucket", "bucket", [[0, 0], [0.06, 0], [0.08, 0.12], [0.074, 0.12], [0.055, 0.01], [0, 0.01]], [0.3, 0.18, 0.2], sides=12),
            ring("bucketHandle", "bucket", 0.075, 0.004, [0.3, 0.12 + 0.18, 0.2, 0, 90, 0], stretch=[1, 0.6, 1]),
            box("spadeBlade", "spade", [0.08, 0.1, 0.01], [-0.2, 0.19, -0.1, 0, -20, 0]),
            rod("spadeShaft", "spade", 0.008, [-0.2, 0.23, -0.1], [-0.26, 0.45, -0.18], 6),
        ])


def sun_lounger():
    # A SUN LOUNGER: the frame's two side rails on four legs, the cushioned seat, the backrest propped up at the head
    return item("Sun lounger", "garden", "a garden sun lounger: its aluminium frame on four legs, the cushioned seat, the backrest propped up at the head end",
        {"frame": "aluminium", "cushion": "#e8e0c8", "stripe": "paint-navy"}, [
            box("rail", "frame", [1.9, 0.04, 0.04], [0, 0.32, 0.3], many=[[0, 0.32, 0.3], [0, 0.32, -0.3]]),
            box("leg", "frame", [0.04, 0.3, 0.04], [0.85, 0.15, 0.3], many=[[sx, 0.15, sz] for sx in (-0.85, 0.85) for sz in (-0.3, 0.3)]),
            box("crossRail", "frame", [0.04, 0.04, 0.6], [0.93, 0.32, 0], many=[[0.93, 0.32, 0], [-0.93, 0.32, 0]]),
            box("seat", "cushion", [1.25, 0.06, 0.6], [0.325, 0.37, 0], round=0.02),
            box("backrest", "cushion", [0.7, 0.06, 0.6], [-0.3 - 0.35 * math.cos(math.radians(40)), 0.37 + 0.35 * math.sin(math.radians(40)), 0, 0, 0, -40], round=0.02),
            box("stripe", "stripe", [0.06, 0.004, 0.6], [0.5, 0.402, 0], many=[[0.2, 0.402, 0], [0.5, 0.402, 0], [0.8, 0.402, 0]]),
            rod("prop", "frame", 0.01, [-0.7, 0.34, 0.25], [-0.7, 0.66, 0.25], 6, at=[[0, 0, 0], [0, 0, -0.5]]),
        ])


def rotary_airer():
    # A ROTARY WASHING LINE: the pole in its ground spike, four arms out from the top with their struts, the lines strung
    # round between the arms in three squares, a towel and a shirt pegged on
    def at(r, k):
        a = k * math.pi / 2 + math.pi / 4
        return [r * math.cos(a), 1.75 + 0.1 * r / 1.3, r * math.sin(a)]
    lines = []
    for r in (0.5, 0.85, 1.2):
        for k in range(4): lines.append(rod(f"line{r}_{k}", "line", 0.003, at(r, k), at(r, k + 1), 3))
    p = at(0.85, 0); q = at(0.85, 1)
    mid = [(p[0] + q[0]) / 2, p[1], (p[2] + q[2]) / 2]
    return item("Rotary airer", "garden", "a rotary washing line: the pole in its ground spike, four arms out from the top on their struts, the lines strung round between them, a towel and a shirt pegged on",
        {"pole": "aluminium", "line": "#e0e0e0", "towel": "#6a9ad0", "shirt": "paint-white", "spike": "plastic-grey"}, [
            lathe("spike", "spike", [[0, 0], [0.04, 0], [0.04, 0.12], [0, 0.12]], [0, 0, 0], sides=8),
            rod("pole", "pole", 0.02, [0, 0.12, 0], [0, 1.8, 0], 8),
            *[rod(f"arm{k}", "pole", 0.01, [0, 1.75, 0], at(1.3, k), 6) for k in range(4)],
            *[rod(f"strut{k}", "pole", 0.007, [0, 1.4, 0], at(0.5, k), 5) for k in range(4)],
            *lines,
            box("towel", "towel", [0.4, 0.5, 0.01], [mid[0], mid[1] - 0.25, mid[2], 45, 0, 0]),
        ])


def water_butt():
    return item("Water butt", "garden", "a garden water butt: the barrel on its stand, the lid, the brass tap low on the front, a watering can under it",
        {"butt": "paint-green", "stand": "plastic-black", "tap": "brass", "can": "#4a8a4a"}, [
            box("stand", "stand", [0.5, 0.25, 0.5], [0, 0.125, 0]),
            lathe("barrel", "butt", [[0, 0], [0.28, 0], [0.32, 0.45], [0.28, 0.9], [0, 0.9]], [0, 0.25, 0], sides=20),
            lathe("lid", "butt", [[0, 0], [0.29, 0], [0.29, 0.03], [0, 0.04]], [0, 1.15, 0], sides=20),
            rod("tap", "tap", 0.012, [0, 0.4, 0.28], [0, 0.4, 0.36], 6),
            box("tapLever", "tap", [0.04, 0.01, 0.01], [0, 0.42, 0.34]),
            lathe("can", "can", [[0, 0], [0.1, 0], [0.09, 0.22], [0, 0.22]], [0.05, 0, 0.45], sides=12),
            rod("canSpout", "can", 0.012, [0.12, 0.04, 0.45], [0.3, 0.25, 0.45], 6),
            rod("canHandle", "can", 0.01, [-0.03, 0.22, 0.45], [0.1, 0.22, 0.45], 6),
        ])


def compost_bin():
    return item("Compost bin", "garden", "a plastic compost bin: the tapered body standing on the soil, the lid with its handle, the hatch low on the front to take the compost out",
        {"bin": "plastic-black", "hatch": "plastic-grey"}, [
            lathe("body", "bin", [[0, 0], [0.4, 0], [0.32, 0.9], [0, 0.9]], [0, 0, 0], sides=16),
            lathe("lid", "bin", [[0, 0], [0.34, 0], [0.2, 0.1], [0, 0.12]], [0, 0.9, 0], sides=16),
            box("handle", "hatch", [0.14, 0.03, 0.04], [0, 1.03, 0]),
            box("hatch", "hatch", [0.3, 0.2, 0.03], [0, 0.15, 0.385]),
        ])


def letterbox():
    return item("Letterbox", "garden", "a garden-gate letterbox: the box on its post, the slot and the hinged front, the house number",
        {"post": "paint-grey", "box": "paint-black", "brass": "brass", "white": "paint-white"}, [
            box("post", "post", [0.08, 1.0, 0.08], [0, 0.5, 0]),
            box("box", "box", [0.3, 0.26, 0.4], [0, 1.13, 0], round=0.02),
            box("slot", "brass", [0.22, 0.02, 0.01], [0, 1.2, 0.2]),
            box("number", "white", [0.06, 0.06, 0.004], [0.1, 1.1, 0.201]),
            box("bracket", "post", [0.12, 0.02, 0.2], [0, 0.99, 0]),
        ])


def bird_table():
    def foot(a): return [0.3 * math.cos(a), 0.0, 0.3 * math.sin(a)]
    return item("Bird table", "garden", "a wooden bird table: the post on its cross feet, the tray with a rim, four corner posts holding a pitched roof",
        {"wood": "cedar", "roof": "planks-tarred", "seed": "#b9975b"}, [
            *[rod(f"foot{i}", "wood", 0.025, [0, 0.03, 0], foot(i * math.pi / 2), 4) for i in range(4)],
            rod("post", "wood", 0.03, [0, 0, 0], [0, 1.3, 0], 4),
            box("tray", "wood", [0.4, 0.03, 0.4], [0, 1.315, 0]),
            box("seed", "seed", [0.2, 0.01, 0.2], [0, 1.335, 0]),
            rod("cornerPost", "wood", 0.012, [-0.17, 1.33, -0.17], [-0.17, 1.575, -0.17], 4, at=[[0, 0, 0], [0.34, 0, 0], [0, 0, 0.34], [0.34, 0, 0.34]]),
            box("roof", "roof", [0.48, 0.02, 0.26], [0, 1.615, 0.1126, 0, 30, 0]),
            box("roofB", "roof", [0.48, 0.02, 0.26], [0, 1.615, -0.1126, 0, -30, 0]),
        ])


def greenhouse():
    # A GLASS GREENHOUSE, 3.2 x 4.8 m, its ridge along z and its door in the front gable: white timber on a dwarf wall of brick,
    # a pane to every bay between the bars; staging with pots down one side, tomatoes on canes in the bed on the other
    X, Z, B, E, R, T = 1.6, 2.4, 0.6, 1.9, 2.95, 0.05      # (half the width, half the length, the wall, the eaves, the ridge, a bar)
    bays, d, dw = 8, 2 * Z / 8, 0.45
    slope, run = math.degrees(math.atan2(R - E, X)), math.hypot(X, R - E)
    mid = lambda t, up=0.0: [X * (1 - t) + up * math.sin(math.radians(slope)), E + (R - E) * t + up * math.cos(math.radians(slope))]
    zs = [-Z + d * i for i in range(bays + 1)]
    gable = lambda x: E + (R - E) * (1 - abs(x) / X)
    parts = [box("floor", "paving", [2 * X - .2, .05, 2 * Z - .2], [0, .025, 0]), box("wallSide", "brick", [.22, B, 2 * Z + .22], [X, B / 2, 0], mirror="x"), box("wallBack", "brick", [2 * X - .22, B, .22], [0, B / 2, -Z]),
             box("wallFront", "brick", [X - .11 - dw - T, B, .22], [(X - .11 + dw + T) / 2, B / 2, Z], mirror="x"), box("step", "paving", [1.1, .08, .5], [0, .04, Z + .35]),
             box("sillSide", "frame", [.28, .05, 2 * Z + .28], [X, B + .025, 0], mirror="x"), box("sillBack", "frame", [2 * X - .28, .05, .28], [0, B + .025, -Z]), box("sillFront", "frame", [X - .14 - dw - T, .05, .28], [(X - .14 + dw + T) / 2, B + .025, Z], mirror="x"),
             # (the side walls and the roof: a bar at every bay, the eaves' plate, the ridge with its cresting)
             box("post", "frame", [T, E - B - .05, T], [X, (E + B + .05) / 2, 0], along={"n": bays + 1, "from": [0, 0, -Z], "to": [0, 0, Z]}, mirror="x"), box("eaves", "frame", [.1, .1, 2 * Z + .1], [X, E, 0], mirror="x"),
             box("rafter", "frame", [run, .06, T], [*mid(.5), 0, 0, 0, -slope], along={"n": bays + 1, "from": [0, 0, -Z], "to": [0, 0, Z]}, mirror="x"), box("ridge", "frame", [.07, .16, 2 * Z + .2], [0, R + .02, 0]),
             box("cresting", "frame", [.02, .12, .1], [0, R + .15, 0], along={"n": 24, "from": [0, 0, -Z], "to": [0, 0, Z]}), lathe("finial", "frame", [[0, 0], [.03, 0], [.03, .08], [.055, .15], [.03, .22], [0, .36]], many=[[0, R + .08, z] for z in (-Z - .05, Z + .05)], sides=10),
             box("glassSide", "pane", [.008, E - B - .1, 2 * Z - T], [X, (E + B) / 2, 0], mirror="x"), box("gutter", "frame", [.1, .07, 2 * Z + .3], [X + .1, E - .02, 0], mirror="x"), rod("downpipe", "frame", .03, [X + .16, 0, -Z + .1], [X + .16, E - .02, -Z + .1], 8),
             # (the roof's glass; on either slope one light in the third bay and the sixth stands open on its stay)
             *[box(f"glassRoof{i}", "pane", [run * (.62 if i in (2, 5) else 1), .008, d - T], [*mid(.31 if i in (2, 5) else .5), z + d / 2, 0, 0, -slope], mirror="x") for i, z in enumerate(zs[:-1])],
             *[q for i in (2, 5) for q in (box(f"lightRail{i}", "frame", [.04, .05, d], [*mid(.62), zs[i] + d / 2, 0, 0, -slope], mirror="x"), box(f"lightGlass{i}", "pane", [run * .36, .008, d - .08], [*[a + b for a, b in zip(mid(1), (run * .2 * math.cos(math.radians(10)), -run * .2 * math.sin(math.radians(10)) + .05))], zs[i] + d / 2, 0, 0, -10], mirror="x"),
                     box(f"lightFrame{i}", "frame", [run * .4, .035, .04], [[*[a + b for a, b in zip(mid(1), (run * .2 * math.cos(math.radians(10)), -run * .2 * math.sin(math.radians(10)) + .05))], zs[i] + d / 2 + e, 0, 0, -10] for e in (-d / 2 + .02, d / 2 - .02)], mirror="x"), rod(f"stay{i}", "iron", .008, [*mid(.64), zs[i] + d / 2], [mid(.64)[0], R - .11 - .05, zs[i] + d / 2], 5, mirror="x"),
                     box(f"lightFoot{i}", "frame", [.04, .035, d], [run * .4 * math.cos(math.radians(10)), R - run * .4 * math.sin(math.radians(10)) + .05, zs[i] + d / 2, 0, 0, -10], mirror="x"))]]
    for s, nm in ((-1, "Back"), (1, "Front")):   # the gables: bars up to the rafters, the front's round its door
        xs = (.53, 1.06) if s < 0 else (dw + T / 2, 1.06)
        parts += [box(f"bar{nm}{k}", "frame", [T, gable(x) - (B + .05 if s < 0 or k else 0), T], [x, (gable(x) + (B + .05 if s < 0 or k else 0)) / 2, s * Z], mirror="x") for k, x in enumerate(xs)]
        parts += [box(f"tie{nm}", "frame", [2 * X, .06, T], [0, E + .12, s * Z])]
        lo = B + .03
        parts += [plate(f"glass{nm}", "pane", [[-X, lo], [X, lo], [X, E], [0, R], [-X, E]] if s < 0 else [[dw + T, lo], [X, lo], [X, E], [0, R], [-X, E], [-X, lo], [-dw - T, lo], [-dw - T, E + .12], [dw + T, E + .12]], .008, [0, 0, s * Z])]
    parts += [box("barMid", "frame", [T, R - E - .1, T], [0, (R + E + .1) / 2, Z]), box("barMidBack", "frame", [T, R - B - .05, T], [0, (R + B + .05) / 2, -Z]),
              hinge("door", [-dw, 0, Z], [box("doorStile", "frame", [.08, E, .04], [dw - .04, E / 2 + .07, Z], mirror="x"), box("doorRail", "frame", [2 * dw - .16, .1, .04], [0, 0, Z], many=[[0, y, Z] for y in (.12, .62, E + .02)]),
                                          box("doorPanel", "frame", [2 * dw - .16, .42, .02], [0, .37, Z]), box("doorGlass", "pane", [2 * dw - .16, E - .68, .008], [0, (E + .65) / 2, Z]), rod("doorKnob", "iron", .018, [dw - .05, 1.0, Z - .06], [dw - .05, 1.0, Z + .06], 8)], max_=-100, open=.95),
              # the staging at -x: slats on trestles, the pots on it, cans and empty pots beneath
              box("slat", "wood", [.1, .025, 4.2], [0, .8, -.15], along={"n": 6, "from": [-1.4, 0, 0], "to": [-.78, 0, 0]}), box("trestle", "wood", [.72, .05, .05], [-1.09, .765, 0], along={"n": 4, "from": [0, 0, -2.15], "to": [0, 0, 1.85]}), box("trestleLeg", "wood", [.05, .74, .05], [0, .395, 0], many=[[x, .395, -2.15 + 4 / 3 * k] for x in (-1.42, -.76) for k in range(4)]),
              *[use(f"pot{i}", "tools/flowerpot", [x, .812, z, 50 * i, 0, 0], {"plant": "items/flowers/" + f if f else "", "ph": h}, seed=i) for i, (x, z, f, h) in enumerate(((-1.25, -1.95, "tulip", .4), (-.95, -1.55, "daisy", .35), (-1.28, -1.15, "lavender", .45), (-.98, -.6, "", .4), (-1.26, -.25, "rose", .5), (-.95, .25, "cornflower", .45), (-1.27, .65, "iris", .5), (-.98, 1.15, "poppy", .45), (-1.24, 1.6, "", .4)))],
              use("can", "tools/watering-can", [-1.05, .05, 1.3, 70, 0, 0]),
              # the bed at +x behind its board, six tomato plants up their canes
              box("bed", "soil", [.66, .2, 4.3], [1.14, .15, -.1]), box("bedBoard", "wood", [.03, .25, 4.36], [.8, .175, -.1]), box("bedEnd", "wood", [.68, .25, .03], [1.14, .175, 2.065])]
    for k in range(6):
        z, x = -1.95 + .75 * k, 1.14
        parts += [rod(f"cane{k}", "cane", .009, [x, .2, z], [x, 2.0, z], 5), sweep(f"stem{k}", "stem", [[x + .03, .24, z], [x + .02, .8, z + .02], [x - .02, 1.3, z - .02], [x + .01, 1.8, z]], .009, sides=5, seg=2),
                  *[{"id": f"leaves{k}", "each": 8, "type": "petals", "material": "leaf", "n": 3, "shape": "fringed", "length": .25, "width": .13, "cup": 20, "curl": -55, "rows": 2, "cols": 1, "at": [x, ".42 + .19 * i", z, f"{40 * k} + 77 * i", 0, 0]}],
                  *runs(f"truss{k}", [sphere("", "fruit" if j < 2 else "green", .032, [x + .07 * math.cos(2.4 * m + j + k), .62 + .3 * j - .05 * m, z + .07 * math.sin(2.4 * m + j + k)], sides=5) for j in range(3) for m in range(3)])]
    return item("Greenhouse", "garden",
        "a garden greenhouse of glass and white-painted timber on a dwarf wall of brick, 3.2 m wide, 4.8 m long and 3.1 m to its crested ridge: a pane to every bay between the bars, two lights in either slope of the roof propped open for the air, gutters and a downpipe, the half-glazed door in the front gable (+z); inside a slatted staging with flowerpots along one side, six tomato plants on their canes in the bed along the other",
        {"brick": {"pick": ["#9a5440", "#a5674c", "#86493a"]}, "frame": {"pick": ["paint-white", "paint-white", "#4f6b57"]}, "pane": {"pattern": "materials/paint", "palette": ["#a9c6c9", "#b5d0d1", "#9dbbbf"], "opacity": .24, "side": "double"},
         "paving": "#a59d8e", "wood": "cedar", "iron": "iron", "soil": "#4a3728", "cane": "#c2a566", "stem": "#6d8f3c", "leaf": "#4f7f35", "fruit": "#d23a22", "green": "#9db04a"}, parts, era="1840-2030")


# ---- ON THE HOUSE'S WALL (2027-01-01) -------------------------------------------------------------------------------
def satellite_dish():
    # A HOUSEHOLD SATELLITE DISH, 80 cm, offset fed, on its wall bracket (the wall at -z) or on a weighted stand
    # (`mount`); it looks along +z and up, the converter on its arm before it
    W, F, e, Y, Z = {"mount": "wall"}, {"mount": "stand"}, 8, 1.55, 0.3
    c, s = math.cos(math.radians(e)), math.sin(math.radians(e))
    on = lambda u, v, x=0.0: [x, Y + u * c + v * s, Z + v * c - u * s]   # (u up the dish's face, v out of it)
    bowl = [[0, 0], [0.1, 0.0045], [0.2, 0.018], [0.3, 0.04], [0.385, 0.067], [0.4, 0.072], [0.405, 0.069], [0.395, 0.06], [0.3, 0.032], [0.2, 0.01], [0.1, -0.004], [0, -0.008]]
    return item("Satellite dish", "household", "a household satellite dish, 80 cm of pressed steel: the shallow bowl, the arm from its lower edge with the converter at the focus (set low, so that it throws no shadow on the bowl), the clamp on its tube, the cable looped down; on a wall bracket (`mount` wall) or on a weighted stand for the flat roof and the balcony (stand). From the late 1980s on they grew on every block of flats, all turned the same way",
        {"dish": {"pick": ["plastic-white", "#8f9496", "#7d4a3a"]}, "steel": "steel", "lnb": "plastic-grey", "black": "plastic-black", "wall": "#d9d2c4", "slab": "concrete"}, [
            lathe("dish", "dish", bowl[::-1], [*on(0.06, 0.06), 0, 90 - e, 0], sides=28, smooth=True, stretch=[0.95, 1, 1], caps=False),
            box("backBracket", "steel", [0.12, 0.18, 0.11], [*on(0.03, -0.005), 0, -e, 0]), rod("tube", "steel", 0.024, [0, Y - 0.25, Z - 0.06], [0, Y + 0.15, Z - 0.06], 12), box("clamps", "black", [0.09, 0.025, 0.07], [[0, Y + d, Z - 0.05] for d in (-0.02, 0.09)]),
            sweep("arm", "steel", [on(-0.06, 0.0), on(-0.3, 0.02), on(-0.42, 0.1), on(-0.36, 0.5)], section=[0.022, 0.03], up=[1, 0, 0], seg=3), rod("lnbNeck", "lnb", 0.02, on(-0.33, 0.49), on(-0.25, 0.43), 12), rod("lnbHorn", "lnb", 0.03, on(-0.25, 0.43), on(-0.222, 0.408), 14), box("lnbBody", "lnb", [0.05, 0.07, 0.06], [*on(-0.335, 0.5), 0, -45, 0]),
            sweep("cable", "black", [on(-0.36, 0.5), on(-0.47, 0.3), on(-0.47, 0.1), [0.03, Y - 0.5, Z - 0.08], [0.05, Y - 0.75, 0.005]], r=0.004, sides=5, seg=3, when=W), sweep("cableS", "black", [on(-0.36, 0.5), on(-0.47, 0.3), on(-0.47, 0.1), [0.03, 0.75, Z - 0.02], [0.05, 0.1, Z + 0.1], [0.3, 0.006, 0.55]], r=0.004, sides=5, seg=3, when=F),
            # (on the wall: its plate and the tube out of it)
            box("wallPiece", "wall", [1.0, 2.1, 0.03], [0, 1.05, -0.015], when=W), box("plate", "steel", [0.16, 0.2, 0.008], [0, Y - 0.25, 0.004], when=W), rod("elbow", "steel", 0.024, [0, Y - 0.25, 0.0], [0, Y - 0.25, Z - 0.04], 12, when=W), rod("strut", "steel", 0.01, [0, Y - 0.33, 0.005], [0, Y - 0.25, Z - 0.1], 8, when=W), lathe("bolts", "steel", [[0, 0], [0.012, 0], [0.012, 0.01], [0, 0.01]], [[x, Y - 0.25 + d, 0.008, 0, 90, 0] for x in (-0.055, 0.055) for d in (-0.075, 0.075)], sides=6, when=W),
            # (on its stand: the mast, two cross bars, four paving slabs)
            rod("mast", "steel", 0.024, [0, 0.05, Z - 0.06], [0, Y - 0.2, Z - 0.06], 12, when=F), box("feet", "steel", [1.0, 0.035, 0.05], [[0, 0.067, Z - 0.06, a, 0, 0] for a in (45, 135)], when=F), box("slabs", "slab", [0.3, 0.05, 0.3], [[x, 0.025, Z - 0.06 + z] for x in (-0.27, 0.27) for z in (-0.27, 0.27)], when=F), rod("stays", "steel", 0.01, [0.0, 0.6, 0], [0.28, 0.08, 0], 6, at=[[0, 0, Z - 0.06, a, 0, 0] for a in (45, 135, 225, 315)], when=F),
        ], params={"mount": {"pick": ["wall", "stand"]}}, era="1985-2030")


def air_conditioner():
    # THE OUTDOOR UNIT of a split air conditioner, on its two wall brackets (the wall at -z) or on feet (`mount`)
    W, F = {"mount": "wall"}, {"mount": "floor"}
    w, h, z, cx = 0.8, 0.56, 0.24, -0.11
    zf = z + 0.15   # (the front)
    def unit(y, when, tag):
        mid = y + h / 2; face = lambda off: [cx, mid, zf + off, 0, 90, 0]
        return [{**q, "when": when, "id": q["id"] + tag} for q in [
            loft("case", "case", [[-w / 2, 0.15, y, y + h], [w / 2, 0.15, y, y + h]], 0.02, seg=1, at=[0, 0, z]), box("lid", "case", [w + 0.02, 0.02, 0.32], [0, y + h, z]), lathe("well", "dark", [[0, 0], [0.225, 0], [0.225, 0.004], [0, 0.004]], face(-0.001), sides=28),
            plate("blades", "blade", [[0.03, -0.03], [0.2, -0.07], [0.21, 0.03], [0.12, 0.07], [0.03, 0.035]], 0.003, [[cx, mid, zf + 0.006, 0, 0, a] for a in (10, 130, 250)]), lathe("fanHub", "blade", [[0, 0], [0.045, 0], [0.04, 0.012], [0, 0.014]], face(0.003), sides=14),
            *[lathe(f"guard{i}", "guard", [[r, 0], [r + 0.0025, 0.003], [r, 0.006], [r - 0.0025, 0.003], [r, 0]], face(0.014), sides=24, caps=False) for i, r in enumerate((0.05, 0.085, 0.12, 0.155, 0.19, 0.225))], box("guardSpokes", "guard", [0.45, 0.005, 0.004], [[cx, mid, zf + 0.018, 0, 0, a] for a in (0, 45, 90, 135)]), box("guardFeet", "guard", [0.012, 0.012, 0.02], [[cx + sx * 0.157, mid + sy * 0.157, zf + 0.008] for sx in (-1, 1) for sy in (-1, 1)]),
            box("panelSeam", "dark", [0.003, h - 0.05, 0.002], [0.19, mid, zf + 0.0005]), box("badge", "badge", [0.07, 0.016, 0.002], [0.29, y + h - 0.08, zf + 0.001]), box("sideGrille", "dark", [0.002, 0.012, 0.2], [-w / 2 - 0.0005, 0, z], along={"n": 10, "from": [0, y + 0.1, 0], "to": [0, y + h - 0.1, 0]}),
            box("valveCover", "case", [0.03, 0.16, 0.16], [w / 2 + 0.014, y + 0.14, z + 0.02]), lathe("valves", "brass", [[0, 0], [0.012, 0], [0.012, 0.02], [0.008, 0.024], [0.008, 0.035], [0, 0.035]], [[w / 2 + 0.029, y + dy, z + 0.02, 0, 0, -90] for dy in (0.1, 0.17)], sides=6)]]
    return item("Air conditioner (outdoor unit)", "household", "the outdoor unit of a split air conditioner: a painted steel box with the fan behind its round wire guard, the valves and the lagged copper pipes at its right, going up in their duct to the cool room within; on two brackets on the wall (`mount` wall) or on rubber feet on the balcony or the flat roof (floor). It drips and hums, and since the 1980s it has covered the fronts of every warm city",
        {"case": {"pick": ["plastic-white", "#d9d6cb", "#c6c8c4"]}, "dark": "#26292b", "blade": "plastic-grey", "guard": {"pick": ["plastic-white", "plastic-black"]}, "badge": "paint-blue", "brass": "brass", "lagging": "#d8d4c6", "duct": "plastic-white", "steel": "steel", "rubber": "rubber", "wall": "#cfc6b4"}, [
            *unit(1.0, W, ""), box("wallPiece", "wall", [1.5, 2.3, 0.03], [0.1, 1.15, -0.015], when=W), box("bracketArms", "steel", [0.035, 0.035, 0.42], [[x, 0.983, 0.21] for x in (-0.27, 0.27)], when=W), box("bracketBacks", "steel", [0.035, 0.36, 0.03], [[x, 0.82, 0.015] for x in (-0.27, 0.27)], when=W), rod("bracketStruts", "steel", 0.011, [0, 0.68, 0.02], [0, 0.97, 0.36], 6, at=[[x, 0, 0] for x in (-0.27, 0.27)], when=W),
            sweep("pipes", "lagging", [[w / 2 + 0.05, 1.14, z + 0.02], [w / 2 + 0.1, 1.16, z - 0.01], [w / 2 + 0.1, 1.3, 0.05], [w / 2 + 0.1, 1.6, 0.03]], r=0.02, sides=8, seg=3, when=W), box("pipeDuct", "duct", [0.08, 0.5, 0.06], [w / 2 + 0.1, 1.82, 0.03], when=W), sweep("drip", "duct", [[0.1, 1.005, 0.2], [0.1, 0.95, 0.18], [0.12, 0.7, 0.05], [0.12, 0.3, 0.01]], r=0.007, sides=6, seg=3, when=W),
            *unit(0.07, F, "F"), box("feet", "rubber", [0.05, 0.075, 0.34], [[x, 0.0375, 0.24] for x in (-0.27, 0.27)], when=F), sweep("pipesF", "lagging", [[w / 2 + 0.05, 0.21, z + 0.02], [w / 2 + 0.1, 0.19, z], [w / 2 + 0.11, 0.06, 0.12], [w / 2 + 0.1, 0.02, -0.1]], r=0.02, sides=8, seg=3, when=F),
        ], params={"mount": {"pick": ["wall", "wall", "floor"]}}, era="1970-2030")


def write_all():
    for name, f in [("shower", shower), ("pedestal-basin", basin), ("radiator", radiator), ("toaster", toaster), ("electric-kettle", kettle),
                    ("coffee-machine", coffee_machine), ("vacuum-cleaner", vacuum), ("ironing-board", ironing_board), ("clothes-airer", clothes_airer),
                    ("coat-stand", coat_stand), ("bunk-bed", bunk_bed), ("high-chair", high_chair), ("pedal-bin", pedal_bin), ("ceiling-fan", ceiling_fan),
                    ("bathtub", bathtub), ("dishwasher", dishwasher), ("chest-of-drawers", chest_of_drawers), ("cot", cot), ("stepladder", stepladder),
                    ("laundry-basket", laundry_basket), ("cheval-mirror", cheval_mirror), ("sewing-machine", sewing_machine), ("standing-fan", standing_fan), ("shoe-rack", shoe_rack), ("satellite-dish", satellite_dish), ("air-conditioner", air_conditioner)]:
        write("modern/household/" + name, f(), HOUSE)
    for name, f in [("swing-set", swing_set), ("slide", slide), ("seesaw", seesaw), ("kettle-barbecue", barbecue), ("garden-table", parasol_table),
                    ("recycling-bins", recycling_bins), ("charging-post", ev_charger), ("kick-scooter", kick_scooter), ("lawnmower", lawnmower), ("trampoline", trampoline),
                    ("wheelbarrow", wheelbarrow), ("hose-reel", hose_reel), ("picnic-table", picnic_table), ("sandpit", sandpit), ("sun-lounger", sun_lounger),
                    ("rotary-airer", rotary_airer), ("water-butt", water_butt), ("compost-bin", compost_bin), ("letterbox", letterbox), ("bird-table", bird_table), ("greenhouse", greenhouse)]:
        write("modern/garden/" + name, f(), OUT)


GROUPS = {HOUSE: "household", OUT: "garden and playground"}
