"""STEAMERS AND SUBMARINES (2026-12-29; docs/modern.md): the ships between the last sail and the container -- a
Mississippi sternwheeler, a four-funnelled ocean steamer, a diesel submarine of the 1940s and a nuclear one -- in the
vehicle frame (kit.py: the origin under the item's middle, +x the bow, y up from the keel, +z starboard).

The fittings they share are functions here: `hull_of` (a ship's side in two colours), `funnel`, `lifeboats`, `railing`,
`portholes`; the anchor and the screws are the components of sea.py and parts.py."""
import math
from kit import item, hinge, box, rod, lathe, loft, sphere, sweep, plate, use, write, across, runs, spaced, panes, tube, ladder
from sea import C, hull_half, line_at


DOOR = (0.9, 1.95)   # (a doorway: wide, high)


# ---- FITTINGS ---------------------------------------------------------------------------------------------------------
class Lines:
    """a hull's lines: the `hull` primitive's own numbers, and the breadth it will draw"""
    def __init__(self, L, B, D, WL, plan, fullness, keel, sheer):
        self.L, self.B, self.D, self.WL, self.X0 = L, B, D, WL, -L / 2
        self.of = {"plan": plan, "fullness": fullness, "keel": keel, "sheer": sheer}

    def t(self, x): return (x - self.X0) / self.L
    def half(self, x, y): return hull_half(self.of, self.B, self.t(x), y)
    def sheer(self, x): return line_at(self.of["sheer"], self.t(x))
    def yaw(self, x, y, d=1.0): return math.degrees(math.atan2(self.half(x - d, y) - self.half(x + d, y), 2 * d))   # (how the side runs there)


def hull_of(H, decks, stations=40, **k):
    """the side to its sheer, and below the waterline a second hull of the same lines, a hair wider, in the bottom's paint"""
    below = {**H.of, "sheer": [[0, H.WL], [1, H.WL]]}
    return [{"id": "hull", "type": "hull", "material": "hull", "length": H.L, "beam": H.B, "depth": H.D, **H.of, "stations": stations, "sides": 8, "deck": decks, "at": [H.X0, 0, 0], **k},
            {"id": "bottom", "type": "hull", "material": "bottom", "length": H.L + 0.1, "beam": H.B * 1.003, "depth": H.WL, **below, "stations": stations, "sides": 7, "at": [H.X0 - 0.05, 0, 0]}]


def funnel(id_, x, y, h, r, z=0, rake=0, top=0.2, mat="funnel", sides=20, crown=1.0, **k):
    """a funnel open at its head: `top` the share of it that is black, `rake` degrees aft, `crown` its lip's flare"""
    b, t = h * (1 - top), r * 0.06
    floor = b if crown == 1 else h * 0.94   # (a flaring crown's own well is shallow)
    at = [x, y, z, 0, 0, rake]
    return [lathe(id_, mat, [[r, 0], [r, b]], at, sides=sides, **k),
            lathe(id_ + "Top", "black", [[r * 0.9, b], [r * 1.015, b], [r * 1.015, h * 0.96], [r * 1.05 * crown, h], [r * 1.05 * crown - t, h], [r - t, h * 0.95], [r - t, floor], [0, floor]], at, sides=sides, **k)]


def railing(id_, mat, ends, y, h=1.05, every=2.4, bars=2, r=0.03, **k):
    """a rail along each of `ends` ((x, z), (x, z)): its posts and `bars` rods"""
    out = []
    for j, ((x0, z0), (x1, z1)) in enumerate(ends):
        n = max(2, round(math.hypot(x1 - x0, z1 - z0) / every) + 1)
        out.append(rod(f"{id_}{j}", mat, r, [x0, y + h, z0], [x1, y + h, z1], 4, along={"n": bars, "from": [0, 0, 0], "to": [0, -h * (bars - 1) / bars, 0]}, **k))
        out.append(rod(f"{id_}Post{j}", mat, r, [0, y, 0], [0, y + h, 0], 4, along={"n": n, "from": [x0, 0, z0], "to": [x1, 0, z1]}, **k))
    return out


def room(id_, mat, x0, x1, half, y, h, door="aft", lights=0, glass="glass", front=False, t=.08):
    """a deckhouse one walks into: x0..x1, `half` its breadth to each side, a doorway in its `door` end (aft | fore | both);
    `lights` windows along each side, `front`: a band of glass round the end away from the door"""
    (dw, dh), mid, cy = DOOR, (x0 + x1) / 2, y + h / 2
    ends = {"aft": x0 + t / 2, "fore": x1 - t / 2}
    doors, far = [x for end, x in ends.items() if door in (end, "both")], [x for end, x in ends.items() if door not in (end, "both")]
    step = (x1 - x0) / max(1, lights)
    band = (y + h * .45, h * .38)
    return [box(id_ + "Side", mat, [x1 - x0, h, t], [mid, cy, half - t / 2], mirror="z"),
            box(id_ + "Jamb", mat, [t, h, half - dw / 2], [[x, cy, (half + dw / 2) / 2] for x in doors], mirror="z"),
            box(id_ + "Lintel", mat, [t, h - dh, dw], [[x, y + (h + dh) / 2, 0] for x in doors]),
            box(id_ + "End", mat, [t, h, 2 * half], [[x, cy, 0] for x in far]) if far else None,
            box(id_ + "Light", glass, [min(.8, step * .65), band[1], t + .06], [0, band[0] + band[1] / 2, half - t / 2], along={"n": lights, "from": [x0 + step / 2, 0, 0], "to": [x1 - step / 2, 0, 0]}, mirror="z") if lights else None,
            box(id_ + "Front", glass, [t + .06, band[1], 2 * half / 5 - .14], [far[0], band[0] + band[1] / 2, 0], along={"n": 5, "from": [0, 0, -half * .8], "to": [0, 0, half * .8]}) if front else None]


def lifeboats(xs, y, z, l=8.5):
    """clinker lifeboats under their covers, in chocks between two davits each, both sides"""
    w, h, n = l * 0.15, l * 0.14, len(xs)
    run = {"n": n, "from": [xs[0], 0, 0], "to": [xs[-1], 0, 0]}
    return [loft("boat", "white", [[-l / 2, 0.06, y + h * 0.75, y + h * 1.4], [-l * 0.36, w * 0.75, y + h * 0.4, y + h * 1.2], [0, w, y + h * 0.35, y + h * 1.12], [l * 0.36, w * 0.75, y + h * 0.4, y + h * 1.2], [l / 2, 0.06, y + h * 0.75, y + h * 1.4]], [w * 0.7, 0.05], seg=3, along=run, mirror="z", at=[0, 0, z]),
            loft("boatCover", "canvas", [[-l * 0.47, 0.08, y + h * 1.3, y + h * 1.42], [-l * 0.3, w * 0.8, y + h * 1.12, y + h * 1.45, 0.1], [l * 0.3, w * 0.8, y + h * 1.12, y + h * 1.45, 0.1], [l * 0.47, 0.08, y + h * 1.3, y + h * 1.42]], 0.03, along=run, mirror="z", at=[0, 0, z]),
            *[box("chock" + s, "dark", [0.25, h * 0.6, w * 1.2], [d, y + h * 0.3, z], along=run, mirror="z") for s, d in (("A", -l * 0.22), ("F", l * 0.22))],
            *[sweep("davit" + s, "white", [[d, y, z - w - 0.25], [d, y + h * 2.1, z - w - 0.25], [d, y + h * 2.7, z - w * 0.6], [d, y + h * 2.75, z]], 0.09, sides=6, along=run, mirror="z") for s, d in (("A", -l * 0.4), ("F", l * 0.4))],
            *[rod("fall" + s, "rope", 0.03, [d, y + h * 1.25, z], [d, y + h * 2.75, z], 4, along=run, mirror="z") for s, d in (("A", -l * 0.4), ("F", l * 0.4))]]


def portholes(id_, H, xs, y, r=0.2):
    """a row of round lights along the side at height y, each turned as the side runs"""
    lamp = lambda x: lathe(id_, "glass", [[0, -0.12], [r, -0.12], [r * 0.9, 0.04], [0, 0.05]], [round(x, 2), y, round(H.half(x, y), 3), round(H.yaw(x, y), 1), 90, 0], sides=8, mirror="z")
    return runs(id_, [lamp(x) for x in xs])


def screw(id_, x, y, z, R, blades, r_shaft, length, both=True):
    m = {"mirror": "z"} if both else {}
    return [use(id_, C + "rotor", [x, y, z, 0, 0, 90], {"shape": "screw", "n": blades, "R": R, "c": R * 0.55, "t": R * 0.06, "pitch": 32, "hubR": R * 0.24, "hubH": R * 0.5}, {"blade": "bronze", "hub": "bronze"}, **m),
            rod(id_ + "Shaft", "bronze", r_shaft, [x, y, z], [x + length, y, z], 8, **m)]


def aboard(x, y, half):
    """where the gangplank comes down, on either side"""
    return [{"role": "gangplank", "at": [x, y + .02, s * half, -90 * s], "data": {"side": side, "deck": y}} for side, s in (("starboard", 1), ("port", -1))]


# ---- THE STERNWHEELER -------------------------------------------------------------------------------------------------
def sternwheeler():
    # A MISSISSIPPI STERNWHEELER (1850-1910): a flat hull a man could wade beside, everything on top of it -- the main
    # deck with boilers, engines and cotton, the boiler deck's cabins and galleries, the hurricane roof, the little
    # "texas" for the officers and the pilot house; two tall crowned chimneys forward, the red wheel across the stern.
    H = Lines(52.0, 10.6, 2.1, 1.1, [[0, .92], [.06, .97], [.2, 1], [.72, 1], [.86, .82], [.95, .45], [1, .1]], [[0, .85], [.8, .9], [1, .4]],
              [[0, .5], [.06, 0], [.92, 0], [1, .8]], [[0, 2.1], [.8, 2.1], [1, 2.5]])
    main, boiler, roof = 2.1, 5.5, 8.7   # (the three decks' floors)
    aft, fore, g = -25.0, 17.5, 5.6      # (the decks' ends, and their half-breadth: the guards overhang the hull)
    wx, wy, wr, ww = -29.6, 3.1, 3.0, 4.1   # (the wheel: its shaft, its radius, half its width)
    gallery = [((aft, g - .1), (fore, g - .1))]
    posts = lambda id_, y0, y1: rod(id_, "white", 0.07, [0, y0, 0], [0, y1, 0], 6, along={"n": 15, "from": [aft + .3, 0, g - .12], "to": [fore - .3, 0, g - .12]}, mirror="z")
    lace = lambda id_, y: box(id_, "white", [1.3, 0.26, 0.04], [0, y - .13, g - .1], along={"n": 30, "from": [aft + .9, 0, 0], "to": [fore - .9, 0, 0]}, mirror="z")
    wheel = hinge("wheel", [wx, wy, 0], [
        rod("wheelShaft", "black", 0.17, [wx, wy, -ww - .8], [wx, wy, ww + .8], 10),
        *[box(f"arm{j}", "red", [wr * 2 - .2, 0.16, 0.1], [wx, wy, z], around={"n": 6, "r": 0, "plane": "xy", "span": 150}) for j, z in enumerate((-ww + .1, -ww / 3, ww / 3, ww - .1))],
        *[lathe(f"rim{j}", "red", [[wr * .8, -.05], [wr * .86, -.05], [wr * .86, .05], [wr * .8, .05], [wr * .8, -.05]], across(wx, wy, z), sides=24) for j, z in enumerate((-ww + .1, -ww / 3, ww / 3, ww - .1))],
        box("bucket", "red", [0.07, 0.62, 2 * ww], [wx, wy, 0], around={"n": 12, "r": wr - .3, "plane": "xy"}),
    ], axis=(0, 0, 1), max_=180, by="roll")
    return item("Sternwheel steamboat", "ship",
        "a Mississippi sternwheeler of the steamboat age: 52 m of flat hull drawing 1.1 m, the main deck with its boilers and cotton bales, the boiler deck's cabins behind their galleries, the hurricane roof, the texas and the glazed pilot house, two crowned chimneys, the red paddle wheel across the stern (`roll` turns it) on its cylinder timbers, the landing stage slung over the bow",
        {"hull": "white", "white": "#e9e6dc", "bottom": "#6d2f28", "deck": "deck", "black": "#1d1d1f", "funnel": "#1d1d1f", "red": "#a52b22", "glass": "window-glass", "dark": "#4b3b2c", "trim": "#2f5a43", "roofm": "#7d8387",
         "cotton": "#d8cfb8", "rope": "hemp", "gilt": "gilt", "iron": "iron", "lamp": "lamp", "wood": "planks"}, [
            *hull_of(H, [{"y": main - .02, "from": 0, "to": 1, "material": "deck", "under": False}], stations=28),
            box("guards", "deck", [fore - aft, 0.16, 2 * g], [(aft + fore) / 2, main + .04, 0]),
            # (the main deck: the engine room aft, the boilers under the chimneys, bales between them and the rail)
            *room("engineRoom", "white", aft + .5, aft + 19.5, 3.8, main + .12, boiler - main - .2, door="both"),
            *panes("engineWindow", "glass", "z", 3.81, spaced(aft + 1.5, aft + 18.5, 8, .9), (main + 1.3, main + 2.5), t=.05, mirror="z"),
            box("engineDoor", "trim", [.9, 1.9, 0.06], [aft + 19.54, main + 1.1, 1.0, 90, 0, 0]),   # (slid open)
            lathe("boilerDrum", "iron", [[0, 0], [.62, 0], [.62, 8.0], [0, 8.0]], [[4.5, main + 1.1, z, 0, 0, -90] for z in (-1.5, 0, 1.5)], sides=14),
            box("furnace", "iron", [1.4, 2.0, 4.6], [12.6, main + 1.1, 0]),
            box("boilerBed", "dark", [7.4, 0.42, 4.4], [8.2, main + .32, 0]),
            box("bale", "cotton", [1.4, 0.8, 0.8], [0, main + .52, 3.9], along={"n": 8, "from": [-2.6, 0, 0], "to": [10.0, 0, 0]}, mirror="z", round=.12),
            box("bale2", "cotton", [1.4, 0.8, 0.8], [0, main + 1.31, 3.9], along={"n": 5, "from": [-1.8, 0, 0], "to": [5.4, 0, 0]}, mirror="z", round=.12),
            posts("post", main + .1, boiler), lace("lace", boiler - .1),
            # (the boiler deck: the saloon's long cabin, a door to every stateroom, the gallery round it)
            box("boilerDeck", "deck", [fore - aft, 0.18, 2 * g], [(aft + fore) / 2, boiler, 0]),
            *room("cabin", "white", -22.0, 11.0, 3.6, boiler + .09, roof - boiler - .18, door="fore"),
            *panes("cabinDoor", "trim", "z", 3.61, spaced(-21.5, 10.5, 16, .8), (boiler + .1, boiler + 2.2), t=.05, mirror="z"),
            *panes("cabinLight", "glass", "z", 3.62, spaced(-20.5, 9.5, 15, .6), (boiler + 1.1, boiler + 2.1), t=.05, mirror="z"),
            *panes("cabinFront", "glass", "x", 11.01, [(-2.9, -2.1), (-1.6, -.8), (.8, 1.6), (2.1, 2.9)], (boiler + .9, boiler + 2.3), t=.05),
            posts("post2", boiler + .09, roof), lace("lace2", roof - .1),
            *railing("gallery", "white", gallery, boiler + .09, bars=3, mirror="z"),
            *railing("galleryEnd", "white", [((fore - .1, -g + .1), (fore - .1, -1.0)), ((fore - .1, 1.0), (fore - .1, g - .1)), ((aft + .1, -g + .1), (aft + .1, g - .1))], boiler + .09, bars=3),
            # (the grand stair from the bow up to the gallery)
            box("stair", "wood", [0.34, 0.07, 1.8], [0, 0, 0], along={"n": 14, "from": [fore + 3.6, main + .2, 0], "to": [fore + .1, boiler - .02, 0]}),
            rod("stairString", "white", 0.09, [fore + 3.8, main + .12, 0.95], [fore, boiler - .02, 0.95], 6, mirror="z"),
            # (the hurricane roof, the texas and the pilot house on it)
            box("hurricane", "roofm", [fore - aft + .5, 0.18, 2 * g + .4], [(aft + fore) / 2, roof, 0]),
            box("skylight", "white", [27.0, 0.6, 4.4], [-6.0, roof + .36, 0]),
            box("texas", "white", [15.0, 2.5, 4.0], [-1.0, roof + 1.8, 0]),
            *panes("texasWindow", "glass", "z", 2.01, spaced(-8.0, 6.0, 8, .7), (roof + 1.5, roof + 2.6), t=.05, mirror="z"),
            box("texasRoof", "roofm", [16.2, 0.14, 5.0], [-1.0, roof + 3.1, 0]),
            box("pilotBase", "white", [3.4, 1.1, 3.4], [3.0, roof + 3.7, 0]),
            box("pilotGlass", "glass", [3.3, 1.3, 3.3], [3.0, roof + 4.85, 0]),
            box("pilotPost", "white", [0.14, 1.4, 0.14], [3.0, roof + 4.9, 0], around={"n": 4, "r": 2.33, "plane": "xz", "start": 45}),
            loft("pilotRoof", "roofm", [[1.0, 1.9, roof + 5.5, roof + 5.65], [3.0, 1.95, roof + 5.5, roof + 6.15, .3], [5.0, 1.9, roof + 5.5, roof + 5.65]], .04),
            sphere("finial", "gilt", 0.22, [3.0, roof + 6.35, 0], sides=8),
            # (the chimneys, crowned, a stay between them; the steam whistle and the bell)
            *funnel("chimney", 13.4, main + .5, 17.5, 0.62, z=2.4, top=.1, crown=1.55, sides=14, mirror="z", double=True),
            rod("spreader", "iron", 0.05, [13.4, roof + 7.4, -2.4], [13.4, roof + 7.4, 2.4], 6),
            rod("bellFrame", "iron", 0.05, [15.6, roof, 0.45], [15.6, roof + 1.2, 0], 6, mirror="z"),
            lathe("bell", "gilt", [[0, .5], [.16, .48], [.22, .2], [.34, 0], [.3, 0]], [15.6, roof + .62, 0], sides=12),
            # (the wheel between its cylinder timbers, braced to the roof by the hog chains; the pitmans drive it)
            wheel,
            box("timber", "white", [10.6, 0.5, 0.34], [wx + 4.7, wy - .42, ww + .55], mirror="z"),
            rod("hogChain", "iron", 0.05, [wx + .1, wy - .2, ww + .55], [aft + 5.5, roof + 2.4, ww + .55], 6, mirror="z"),
            rod("hogPost", "white", 0.11, [aft + 5.5, main + .1, ww + .55], [aft + 5.5, roof + 2.5, ww + .55], 6, mirror="z"),
            rod("hogChain2", "iron", 0.05, [aft + 5.5, roof + 2.4, ww + .55], [fore - 7, main + .1, ww + .55], 6, mirror="z"),
            rod("pitman", "red", 0.13, [wx, wy, ww + .3], [aft + 2.6, wy - .1, ww + .3], 6, mirror="z"),
            box("rudder", "bottom", [2.4, 1.5, 0.12], [aft - .6, 1.15, 0], along={"n": 3, "from": [0, 0, -2.6], "to": [0, 0, 2.6]}),
            # (the landing stage on its boom over the bow, the jackstaff at the stem)
            box("stage", "wood", [9.0, 0.16, 1.5], [fore + 6.6, main + 3.0, 3.0, 0, 0, 10]),
            rod("stageMast", "white", 0.16, [fore + 1.6, main, 3.0], [fore + 1.6, boiler + 5.2, 3.0], 8),
            rod("stageBoom", "white", 0.11, [fore + 1.6, main + 1.6, 3.0], [fore + 7.0, boiler + 3.6, 3.0], 8),
            rod("stageTopping", "rope", 0.03, [fore + 1.6, boiler + 5.1, 3.0], [fore + 7.0, boiler + 3.6, 3.0], 4),
            rod("stageFall", "rope", 0.03, [fore + 7.0, boiler + 3.6, 3.0], [fore + 7.0, main + 3.1, 3.0], 4),
            rod("jackstaff", "white", 0.07, [H.L / 2 - 1.2, main - .1, 0], [H.L / 2 - 1.2, main + 9.5, 0], 6),
            sphere("jackball", "gilt", 0.16, [H.L / 2 - 1.2, main + 9.6, 0], sides=8),
            lathe("capstan", "iron", [[0, 0], [.4, 0], [.24, .3], [.24, .7], [.42, .9], [0, .95]], [H.L / 2 - 4.2, main - .02, 0], sides=12),
        ], params={"roll": 0}, era="1850-1910", region="the Mississippi, the Ohio and the Missouri",
        markers=[{"role": "waterline", "at": [0, H.WL, 0], "data": {"draught": H.WL}}, {"role": "helm", "at": [3.4, roof + 4.25, 0]},
                 {"role": "moor", "at": [H.L / 2 - 4.2, main, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [aft + 1, main, 0], "data": {"end": "stern"}},
                 # (the plank at the guards' fore end, before the bales; the cargo stowed there too)
                 *[{"role": "gangplank", "at": [fore - 2.2, main + .14, s * g, -90 * s], "data": {"side": side, "deck": main + .12}} for side, s in (("starboard", 1), ("port", -1))],
                 {"role": "hold", "at": [fore - 1.6, main + .12, 0], "data": {"i": 0, "w": 5.0, "l": 2.0, "floor": main + .12}}])


# ---- THE OCEAN STEAMER ------------------------------------------------------------------------------------------------
def ocean_steamer():
    # A FOUR-FUNNELLED ATLANTIC LINER (1897-1935, about as the ships of 1910): 240 m by 28, a straight stem and a counter
    # stern, black sides with five rows of lights, white houses in three tiers, the boats along the top, derricks at the
    # wells fore and aft, three screws.
    H = Lines(240.0, 28.0, 19.0, 10.4, [[0, .12], [.03, .5], [.1, .82], [.22, 1], [.66, 1], [.8, .84], [.92, .42], [1, .015]],
              [[0, .2], [.12, .6], [.3, .92], [.68, .92], [.88, .55], [1, .3]], [[0, 11.5], [.035, 7.5], [.05, 0], [.985, 0], [1, .8]],
              [[0, 20.6], [.2, 19.2], [.5, 19.0], [.8, 19.6], [1, 22.4]])
    D = H.D
    tier = 2.9
    prom, boat = D + tier, D + 2 * tier   # (the promenade's and the boat deck's floors)
    x0, x1 = -62.0, 56.0                  # (the houses amidships)
    hw = 12.6
    funnels = [-34.0, -12.0, 10.0, 32.0]
    rake = 5
    rows = [p for k, y in enumerate((12.6, 14.8, 17.0)) for p in portholes(f"light{k}", H, [-90 + 3.0 * j for j in range(61)], y, .24)]
    beside = lambda spans: [s for s in spans if min(abs(s[0]), abs(s[1])) > .6]   # (the windows beside a door in the middle)
    cowl = lambda id_, ats: [rod(id_, "white", 0.42, [0, 0, 0], [0, 2.2, 0], 8, at=ats), lathe(id_ + "Mouth", "white", [[.42, 0], [.5, .3], [.95, .95], [.88, .95], [.4, .35], [0, .3]], [[x, y + 2.15, z, 0, 0, -78] for x, y, z in ats], sides=10)]
    return item("Ocean steamer", "ship",
        "a four-funnelled Atlantic liner as built about 1910: 240 m long, 28 m in beam, drawing 10.4 m -- the straight stem and counter stern, black sides with their rows of lights over red bottom paint, three white tiers of promenades and cabins, sixteen boats under davits on the boat deck, the bridge and its wings, four raked buff funnels with black tops, two masts with their derricks at the hatches of the well decks, the anchors, the rudder and three bronze screws",
        {"hull": "#1c1d20", "bottom": "#7f2d27", "white": "#ebe8df", "deck": "deck", "black": "#19191b", "funnel": {"pick": ["#c98f4a", "#b8452f", "#d7b25a"]}, "glass": "window-glass", "dark": "#3a3b3e", "canvas": "canvas",
         "rope": "#55504a", "gold": "#c9a24a", "machine": "#4b4e50", "bronze": "bronze", "lamp": "lamp", "mastm": "#b98548", "roofm": "#a8a498"}, [
            *hull_of(H, [{"y": D - .05, "from": .01, "to": .985, "material": "deck", "under": False}], stations=44, rail=.1, railMaterial="white"),
            # (the gold line under the sheer strake)
            sweep("sheerLine", "gold", [[x, H.sheer(x) - 1.2, round(H.half(x, H.sheer(x) - 1.2) + .04, 3)] for x in [-112 + 224 * j / 28 for j in range(29)]], .09, sides=4, mirror="z"),
            *rows,
            # (the raised forecastle and the poop: their bulkheads and decks)
            *[plate(id_, "deck", [[x, H.half(x, D + 1) - .15] for x in xs] + [[x, -(H.half(x, D + 1) - .15)] for x in reversed(xs)], .12, [0, y, 0, 0, 90, 0]) for id_, xs, y in (("fcDeck", [84, 92, 100, 108, 114, 118], D + 2.35),)],
            box("fcBulk", "white", [.2, 2.4, H.half(84, D) - .2 - DOOR[0] / 2], [84.0, D + 1.15, (H.half(84, D) - .2 + DOOR[0] / 2) / 2], mirror="z"),
            *room("poopHouse", "white", -104, -85, 6.4, D - .06, 2.56, door="fore"), box("poopRoof", "deck", [21.0, .14, 14.2], [-94, D + 2.55, 0]),
            *panes("poopLight", "glass", "z", 6.41, spaced(-103, -86, 9, .8), (D + 1.1, D + 1.9), t=.05, mirror="z"),
            # (the houses: shelter deck and promenade across the ship, the boat deck's cabins between the funnels)
            *room("shelter", "white", x0, x1, hw, D - .05, tier - .05, door="both"), box("promDeck", "deck", [x1 - x0 + 10, .2, 27.4], [(x0 + x1) / 2, prom, 0]),
            *room("promHouse", "white", x0 + 3, x1 - 3, hw - 2.4, prom + .1, tier - .2, door="both"), box("boatDeck", "deck", [x1 - x0 + 2, .2, 27.4], [(x0 + x1) / 2, boat, 0]),
            *panes("shelterLight", "glass", "z", hw + .01, spaced(x0 + 1, x1 - 1, 40, 1.1), (D + 1.0, D + 2.1), t=.06, mirror="z"),
            *panes("promLight", "glass", "z", hw - 2.39, spaced(x0 + 4, x1 - 4, 38, 1.4), (prom + .9, prom + 2.2), t=.06, mirror="z"),
            *panes("promFront", "glass", "x", x1 - 2.99, beside(spaced(-9.5, 9.5, 9, 1.2)), (prom + 1.0, prom + 2.1), t=.06),
            *panes("shelterFront", "glass", "x", x1 + .01, beside(spaced(-11.5, 11.5, 11, 1.0)), (D + 1.1, D + 2.0), t=.06),
            box("promPost", "white", [.16, tier - .2, .16], [0, prom + tier / 2, 13.5], along={"n": 30, "from": [x0 + 1, 0, 0], "to": [x1 - 1, 0, 0]}, mirror="z"),
            *railing("promRail", "white", [((x0 - 4, 13.6), (x1 + 4, 13.6))], prom + .1, bars=3, every=4, mirror="z"),
            *railing("boatRail", "white", [((x0 - 1, 13.6), (x1 + 1, 13.6))], boat + .1, bars=3, every=4, mirror="z"),
            *room("officers", "white", 40, 53, 7.0, boat + .1, 2.5), *room("casing", "white", -44, 38, 4.6, boat + .1, 2.15, door="both"), *room("lounge", "white", -58, -46, 6.0, boat + .1, 2.5, lights=5),
            box("officersRoof", "roofm", [14.6, .16, 15.2], [46.6, boat + 2.68, 0]), box("casingRoof", "roofm", [82.6, .14, 9.8], [-3, boat + 2.27, 0]), box("loungeRoof", "roofm", [12.8, .14, 12.8], [-52, boat + 2.67, 0]),
            *panes("casingLight", "glass", "z", 4.61, spaced(-43, 37, 26, 1.0), (boat + .9, boat + 1.7), t=.05, mirror="z"),
            *panes("officersLight", "glass", "z", 7.01, spaced(40.5, 52.5, 6, .9), (boat + 1.0, boat + 1.9), t=.05, mirror="z"),
            # (the bridge: the wheelhouse, the open wings to the ship's sides and their cabs)
            *room("wheelhouse", "white", 46.5, 51.5, 4.5, boat + 2.76, 2.5, lights=2), box("wheelRoof", "roofm", [6.0, .15, 10.0], [49, boat + 5.33, 0]),
            *panes("wheelGlass", "glass", "x", 51.51, spaced(-4.3, 4.3, 7, 1.0), (boat + 3.9, boat + 4.8), t=.05),
            box("wing", "deck", [3.2, .16, 28.6], [52.0, boat + 2.7, 0]), box("wingFront", "white", [.12, 1.15, 28.6], [53.55, boat + 3.3, 0]),
            box("wingCab", "white", [2.4, 2.3, 1.8], [52.2, boat + 3.9, 13.3], mirror="z"), box("wingLeg", "white", [.22, 2.6, .22], [52.6, boat + 1.35, 13.0], mirror="z"),
            # (the companionways: the wells to the promenade at both ends of the houses, on to the boat deck, to the bridge's
            #  wings, and up the forecastle and the poop)
            *[p for id_, foot, head, z in (("stairF", (65.6, D - .02), (x1 + 5, prom + .1), 8.0), ("stairA", (-71.6, D - .02), (x0 - 5, prom + .1), 8.0), ("boatF", (x1 + 4, prom + .1), (x1 + 1, boat + .1), 5.0),
                                           ("boatA", (x0 - 4, prom + .1), (x0 - 1, boat + .1), 5.0), ("bridgeStair", (46.6, boat + .1), (50.4, boat + 2.78), 9.0), ("fcStair", (80.6, D - .02), (84.0, D + 2.42), 5.4),
                                           ("poopStair", (-79.8, D - .02), (-83.5, D + 2.62), 5.0)) for p in ladder(id_, "deck", foot, head, z)],
            # (the funnels, each with its steam pipes, their stays; the ventilators about them)
            *[p for k, x in enumerate(funnels) for p in funnel(f"funnel{k}", x, boat + 2.1, 19.0, 3.0, rake=rake, top=.22)],
            rod("steamPipe", "black", .22, [2.95, boat + 2.2, 0], [2.95 - 17.5 * math.sin(math.radians(rake)), boat + 19.6, 0], 6, along={"n": 4, "from": [funnels[0] + .1, 0, 0], "to": [funnels[-1] + .1, 0, 0]}),
            *[rod(f"stay{s}", "rope", .04, [-1.0, boat + 16.5, 2.8], [d, boat + .1, 12.8], 3, along={"n": 4, "from": [funnels[0], 0, 0], "to": [funnels[-1], 0, 0]}, mirror="z") for s, d in (("A", -7.5), ("F", 6.0))],
            *cowl("cowl", [[x + d, boat + 2.2, z] for x in funnels for d, z in ((-5.5, 3.4), (-5.5, -3.4))]),
            *lifeboats([-56 + 13.4 * j for j in range(8)], boat + .1, 11.4),
            # (the masts, raked with the funnels; the crow's nest, the wireless between them; the derricks at the hatches)
            *[p for id_, x, y in (("fore", 72.0, D), ("main", -74.0, D)) for p in (
                rod(id_ + "Mast", "mastm", .5, [x, y - .1, 0], [x - 3.2, y + 40, 0], 10),
                *[rod(f"{id_}Shroud{k}", "rope", .05, [x - 2.2, y + 28, 0], [x - 2.5 + 2.2 * k, y, H.half(x, D) - .5], 3, mirror="z") for k in range(3)],
                *[rod(f"{id_}Boom{k}", "mastm", .22, [x + s * .7, y + 2.4, 2.0], [x + s * 10.5, y + 9.0, 3.2], 8, mirror="z") for k, s in enumerate((-1, 1))],
                *[rod(f"{id_}Topping{k}", "rope", .04, [x - 1.1, y + 14, 0], [x + s * 10.5, y + 9.0, 3.2], 3, mirror="z") for k, s in enumerate((-1, 1))],
                box(id_ + "Table", "machine", [2.2, 2.4, 5.2], [x, y + 1.15, 0]))],
            lathe("nest", "white", [[0, 0], [.95, 0], [1.05, 1.2], [.98, 1.2], [.9, .1], [0, .1]], [70.7, D + 17.5, 0], sides=12),
            rod("aerial", "rope", .03, [-77.0, D + 38.6, 0], [68.9, D + 38.6, 0], 3),
            sphere("mastLight", "lamp", .28, [70.1, D + 25.0, 0], sides=6),
            *[p for k, x in enumerate((78.5, 65.0, -68.0, -80.5)) for p in (box(f"coaming{k}", "dark", [6.0, .9, 6.0], [x, D + .4, 0]), box(f"tarpaulin{k}", "canvas", [6.2, .14, 6.2], [x, D + .9, 0]))],
            # (the ends: anchors, windlass and bitts; the rudder under the counter; three screws)
            use("anchor", C + "stockless-anchor", [108.0, 17.2, round(H.half(108, 15.6) + .3, 2), round(H.yaw(108, 15.6), 1), 0, 0], {"h": 3.4}, {"metal": "black"}, mirror="z"),
            lathe("windlass", "machine", [[0, -.7], [.7, -.7], [.7, .7], [0, .7]], across(103.0, D + 3.1, 1.7), sides=12, mirror="z"), box("windlassBed", "machine", [2.2, .5, 5.0], [103.0, D + 2.6, 0]),
            rod("bitt", "machine", .28, [0, 0, 0], [0, 1.0, 0], 8, at=[[96, D + 2.4, 5.6], [97, D + 2.4, 5.6], [-107, D - .05, 4.6], [-108, D - .05, 4.6]], mirror="z"),
            plate("rudder", "bottom", [[-114.6, .6], [-109.2, .3], [-109.0, 11.4], [-113.0, 11.4], [-115.4, 7.0]], .5, [0, 0, 0]),
            *screw("screw", -101.5, 4.2, 5.2, 3.4, 3, .5, 16), *screw("midScrew", -107.6, 4.0, 0, 2.6, 4, .45, 4, both=False),
            rod("ensignStaff", "mastm", .09, [-117.3, D - .1, 0], [-119.6, D + 8.0, 0], 6),
        ], era="1897-1935", region="the North Atlantic",
        markers=[{"role": "waterline", "at": [0, H.WL, 0], "data": {"draught": H.WL}}, {"role": "helm", "at": [49.5, boat + 2.8, 0]},
                 *[{"role": "gangplank", "at": [70.0, D, s * round(H.half(70, D), 2), -90 * s], "data": {"side": side, "deck": D - .05}} for side, s in (("starboard", 1), ("port", -1))],
                 {"role": "moor", "at": [96.5, D + 2.4, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-107.5, D, 0], "data": {"end": "stern"}}])


# ---- SUBMARINES -------------------------------------------------------------------------------------------------------
def periscopes(spec, y):
    """the masts in a tower's roof: (x, height, radius) each, a head on the thicker ones"""
    return [p for k, (x, h, r) in enumerate(spec) for p in (rod(f"scope{k}", "steel", r, [x, y - .4, 0], [x, y + h, 0], 8), rod(f"scopeHead{k}", "dark", r * 1.35, [x, y + h - r * 4, 0], [x, y + h, 0], 8))]


def diesel_submarine():
    # AN OCEAN-GOING DIESEL-ELECTRIC BOAT OF 1935-1945: a surface ship that could dive -- 67 m by 6.2 m, the pressure
    # hull round, the saddle tanks bulging from its sides, the slotted free-flooding casing with its planked deck on top,
    # the open bridge on the conning tower and the gun platform behind it, one deck gun, four tubes at the bow.
    L, WL, deck = 67.0, 4.7, 5.9
    r = 2.35
    skin = [[-33.4, .08, 2.9, 4.2], [-30, .55, 2.0, 5.0], [-24, 1.5, 1.15, 5.15], [-14, 2.25, .45, 5.1], [-6, r, .4, 5.1], [8, r, .4, 5.1], [18, 2.1, .5, 5.1], [26, 1.35, .75, 5.2], [31, .6, 1.2, 5.5], [33.4, .1, 2.2, 5.9]]
    casing = [[-33.2, .1, 4.1, 5.15], [-28, .55, 4.4, 5.45], [-16, 1.0, 4.4, 5.75], [-9.5, 1.3, 4.4, deck - .05], [-5, 1.95, 4.4, deck], [3.5, 1.95, 4.4, deck], [7.5, 1.35, 4.4, deck], [12, 1.35, 4.4, deck], [24, 1.0, 4.6, deck + .15], [31, .5, 5.0, deck + .4], [33.5, .08, 5.4, deck + .6]]
    tower, top = [[-3.0, .5, deck - .2, deck + 2.5], [-1.6, 1.0, deck - .2, deck + 2.5], [1.4, 1.1, deck - .2, deck + 2.5], [3.0, .35, deck - .2, deck + 2.5]], deck + 2.5
    beam = [[x, w] for x, w, _, _ in casing]      # (the casing is broader beside the tower: that is the way past it)
    slots = lambda x: box("slot", "dark", [.55, .16, .05], [round(x, 2), 5.35, round(line_at(beam, x) - .005, 3), round(math.degrees(math.atan2(line_at(beam, x - .2) - line_at(beam, x + .2), .4)), 1), 0, 0], mirror="z")
    return item("Submarine (1940s)", "ship",
        "an ocean-going diesel-electric submarine of the Second World War: 67 m long, 6.2 m over the saddle tanks, the round pressure hull under a slotted casing with a planked deck, the conning tower with its open bridge, two periscopes and the railed gun platform abaft it, the deck gun, jumping wires from bow to stern, four bow torpedo tubes, bow and stern planes, twin screws and rudders",
        {"skin": "#6e7577", "low": "#3b4043", "casing": "#666d6f", "deck": "planks-tarred", "dark": "#202325", "steel": "#8b9194", "bronze": "bronze", "rope": "#4a4d4f", "gun": "gunmetal"}, [
            loft("pressureHull", "skin", skin, 2.3, seg=6),
            loft("saddle", "low", [[-17, .15, 1.9, 3.1], [-12, 2.75, 1.05, 4.2], [-6, 3.1, .85, 4.45], [8, 3.1, .85, 4.45], [15, 2.6, 1.05, 4.2], [20, .15, 1.9, 3.1]], 1.5, seg=5),
            loft("casing", "casing", casing, .18, seg=2),
            sweep("deckPlank", "deck", [[x, y + .012, 0] for x, _, _, y in casing[1:-1]], section=[1.0, .03]),
            *runs("slot", [slots(-3.6 + 1.1 * j) for j in range(15)]),
            box("keel", "low", [40.0, .5, .9], [0, .25, 0]),
            # (the tower: its fairwater, the bridge's screen standing round it, the platform and its rail)
            loft("tower", "casing", tower, .45, seg=4),
            loft("screen", "casing", [[-1.8, .95, top - .05, top + .12], [1.3, 1.15, top - .05, top + .12], [3.1, .4, top - .05, top + .12]], .05),
            sweep("bridgeWall", "casing", [[-1.7, top + .55, .98], [1.3, top + .55, 1.12], [2.5, top + .55, .75], [3.1, top + .55, 0], [2.5, top + .55, -.75], [1.3, top + .55, -1.12], [-1.7, top + .55, -.98]], section=[.07, 1.1]),
            box("platform", "deck", [3.6, .12, 2.6], [-4.4, top - .06, 0]), box("platformLeg", "casing", [.2, 2.6, 1.2], [-5.4, deck + 1.2, 0]),
            *railing("platformRail", "steel", [((-1.9, 1.22), (-6.1, 1.22)), ((-1.9, -1.22), (-6.1, -1.22)), ((-6.1, -1.22), (-6.1, -.5)), ((-6.1, .5), (-6.1, 1.22))], top, every=1.1, bars=3, r=.022),
            *[{k: v for k, v in p.items() if k != "mirror"} for p in ladder("platformLadder", "steel", (-9.0, 5.78), (-6.2, top), 0, wide=.8, rise=.24, rail="steel")],
            rod("flakPost", "gun", .13, [-4.4, top, 0], [-4.4, top + 1.1, 0], 8), rod("flak", "gun", .035, [-4.8, top + 1.15, .1], [-2.9, top + 1.55, .1], 6, mirror="z"), box("flakBody", "gun", [.7, .22, .36], [-4.5, top + 1.2, 0, 0, 0, 12]),
            *periscopes([(-.6, 3.6, .1), (.5, 3.0, .13)], top + .1),
            # (the deck gun forward on its pedestal)
            lathe("gunPedestal", "gun", [[0, 0], [.5, 0], [.34, .3], [.3, .85], [0, .85]], [9.0, deck, 0], sides=12), box("gunCradle", "gun", [1.0, .34, .5], [9.0, deck + 1.0, 0]),
            rod("gunBarrel", "gun", .075, [9.2, deck + 1.06, 0], [12.4, deck + 1.2, 0], 10), rod("gunBreech", "gun", .15, [8.2, deck + 1.0, 0], [9.4, deck + 1.07, 0], 10),
            # (the jumping wires over the tower that kept nets off it, their insulators)
            rod("wireFore", "rope", .025, [33.0, deck + .6, 0], [2.6, top + 1.0, 0], 4), rod("wireAft", "rope", .025, [-32.6, 5.1, 0], [-1.7, top + 1.0, .9], 4, mirror="z"),
            # (the torpedo tubes' shutters at the bow, the planes, the screws and the rudders behind them)
            lathe("tube", "dark", [[0, 0], [.29, 0], [.29, .5], [0, .5]], [[31.2, y, .46, -14, 0, -90] for y in (2.6, 3.35)], sides=12, mirror="z"),
            plate("bowPlane", "low", [[27.2, .8], [29.4, .5], [29.2, 2.2], [27.8, 2.4]], .14, [0, 2.5, 0, 0, 90, 0], mirror="z"),
            plate("sternPlane", "low", [[-31.6, .2], [-29.2, .3], [-28.8, 2.5], [-30.6, 2.6]], .14, [0, 2.6, 0, 0, 90, 0], mirror="z"),
            *screw("screw", -28.0, 2.2, 1.6, .78, 3, .1, 8.0),
            box("rudder", "low", [1.5, 2.1, .12], [-30.0, 2.3, 1.55], mirror="z"), box("rudderHead", "low", [.24, .24, 1.7], [-30.0, 3.3, .8], mirror="z"),
            *railing("deckRail", "steel", [((-4.6, 1.85), (-9.4, 1.22)), ((-9.4, 1.22), (-14.0, .95))], 5.8, every=2.1, bars=2, r=.02, mirror="z"),
        ], era="1935-1955", region="everywhere",
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [1.2, top + .1, 0]}, *aboard(6.0, deck, 1.3),
                 {"role": "moor", "at": [22, deck, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-20, 5.6, 0], "data": {"end": "stern"}}])


def nuclear_submarine():
    # A NUCLEAR ATTACK BOAT (since ~1975): a ship of the deep that only visits the surface -- 108 m by 10, one smooth body
    # of revolution under rubber tiles, the sail forward, the planes on the bow or the sail, a cross of fins at the tail
    # and one seven-bladed screw turning slowly behind it.
    L, R, WL = 108.0, 5.0, 8.9
    nose = 11.0
    prof = [[0, 0], [.55, 3.0], [1.5, 9.0], [2.9, 17.0], [4.2, 24.0], [4.85, 29.0], [R, 35.0], [R, L - nose - 2], [4.85, L - 8.2], [4.3, L - 5.0], [3.3, L - 2.4], [2.0, L - .8], [.9, L - .15], [0, L]]
    sx0, sx1, sh = 14.0, 23.5, 5.6
    y0, y1 = 2 * R - .5, 2 * R + sh
    fin = [[-51.0, 0], [-43.0, 0], [-46.6, 6.4], [-50.4, 6.4]]
    return item("Submarine (nuclear)", "ship",
        "a nuclear-powered attack submarine: 108 m long, 10 m in the beam, a smooth black body of revolution floating with only its back and sail above water -- the sail with its raised periscopes and masts and the bridge at its front, the flat walkway along the casing with its hatches, bow planes, the cross of rudders and stern planes, a seven-bladed skewed bronze screw",
        {"skin": "#25282b", "dark": "#141618", "steel": "#6f767a", "walk": "#33373a", "bronze": "bronze", "white": "#d8d8d2", "glass": "glass"}, [
            tube("body", "skin", prof, -L / 2, R, 0, sides=28, smooth=True),
            box("walk", "walk", [62.0, .3, 2.3], [-3.0, 2 * R - .06, 0], round=.1),
            lathe("hatch", "walk", [[0, 0], [.55, 0], [.55, .14], [.45, .2], [0, .2]], [[x, 2 * R + .08, 0] for x in (-28, -9, 6)], sides=14),
            box("cleat", "steel", [.5, .18, .14], [0, 2 * R + .14, .85], along={"n": 5, "from": [-30, 0, 0], "to": [26, 0, 0]}, mirror="z"),
            # (the sail: a wing standing on the back, the bridge a well at its fore end, the masts through its roof)
            loft("sail", "skin", [[sx0 - 1.2, .06, y0, y1 - .5], [sx0 + 1, .62, y0, y1], [sx0 + 5.5, .95, y0, y1], [sx1 - 1.4, .75, y0, y1], [sx1, .1, y0, y1 - .35]], .3, seg=4),
            box("bridgeWell", "dark", [1.3, .06, .9], [sx1 - 2.4, y1 + .01, 0]), plate("windscreen", "glass", [[-.55, 0], [.55, 0], [.5, .5], [-.5, .5]], .03, [sx1 - 1.7, y1, 0, 90, 0, 0]),
            *periscopes([(sx0 + 2.4, 3.4, .17), (sx0 + 3.6, 4.4, .13), (sx0 + 4.8, 2.2, .24), (sx0 + 6.0, 3.0, .1)], y1),
            plate("bowPlane", "skin", [[34.5, 0], [38.0, 0], [37.0, 6.6], [35.4, 6.6]], .32, [0, R + .9, 0, 0, 90, 0], mirror="z"),
            # (the tail's cross: rudder above and below, the planes either side)
            plate("rudderUp", "skin", [[x, y + R] for x, y in fin], .42, [0, 0, 0]), plate("rudderDown", "skin", [[x, R - y * .74] for x, y in fin], .42, [0, 0, 0]),
            plate("sternPlane", "skin", fin, .38, [0, R, 0, 0, 90, 0], mirror="z"),
            use("screw", C + "rotor", [-L / 2 - .1, R, 0, 0, 0, 90], {"shape": "screw", "n": 7, "R": 2.5, "c": 1.0, "t": .12, "pitch": 34, "hubR": .55, "hubH": 1.4}, {"blade": "bronze", "hub": "bronze"}),
        ], era="1975-2030", region="everywhere",
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [sx1 - 2.4, y1, 0]}, *aboard(-5.0, 2 * R + .09, 1.15),
                 {"role": "moor", "at": [26, 2 * R, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-30, 2 * R, 0], "data": {"end": "stern"}}])


def write_all():
    for name, f in (("sternwheeler", sternwheeler), ("ocean-steamer", ocean_steamer), ("submarine-1940", diesel_submarine), ("submarine-nuclear", nuclear_submarine)):
        write("modern/sea/" + name, f(), "sea")


GROUPS = {"sea": "sea"}
