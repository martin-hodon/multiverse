"""THE COASTAL HARBOUR'S SHIPS (2026-12-29; docs/modern.md, docs/ships.md): small enough for the game's berths (20 to 40 m) and walked
over from the plank -- a coastal steamer (1890-1955) and a trawler of today. The frame is steam.py's (the origin under the
middle, +x the bow, y from the keel, +z starboard), and so are the hull, the funnel, the rails.

A raised deck is a `house` of the hull (shiphouses.js: its room, its door, its two flights of steps); what stands on it is
a `room` with a doorway. `berthing` gives the markers and the entry steps a harbour asks for (docs/ships.md)."""
from kit import item, box, rod, lathe, loft, sphere, sweep, use, write, across
from sea import C
from steam import Lines, hull_of, funnel, lifeboats, railing, portholes, room, screw


# ---- WHAT THEY SHARE --------------------------------------------------------------------------------------------------
def ladder(id_, x, y, z, h, yaw=0, **k):
    """steep steps up to (x, y + h, z), their foot toward -x (yaw 0)"""
    return use(id_, "components/ladder", [x, y, z, yaw, 0, 0], {"h": h}, {"wood": "steel"}, **k)


def cowl(id_, x, y, z, h, r=.2, **k):
    """a ventilator: its trunk, and the bell turned forward"""
    return [sweep(id_, "white", [[x, y, z], [x, y + h, z], [x + r * .7, y + h + r * 1.1, z], [x + r * 1.6, y + h + r * 1.3, z]], r, sides=10, **k),
            lathe(id_ + "Bell", "white", [[r, 0], [r * 1.7, r * 1.3], [r * 1.55, r * 1.3], [r * .9, .02]], [x + r * 1.5, y + h + r * 1.3, z, 0, 0, -90], sides=12, **k)]


def hatch(id_, x, y, l, w, h=.75):
    """a cargo hatch: its coaming, the boards under a tarpaulin, the battens along the edge"""
    return [box(id_, "low", [l, h, w], [x, y + h / 2, 0]), box(id_ + "Cover", "canvas", [l + .12, .1, w + .12], [x, y + h + .04, 0]),
            box(id_ + "Batten", "dark", [.07, .06, w + .16], [x, y + h + .1, 0], along={"n": 3, "from": [-l * .33, 0, 0], "to": [l * .33, 0, 0]})]


def bitts(id_, x, y, z):
    return rod(id_, "dark", .11, [x, y, z], [x, y + .55, z], 8, along={"n": 2, "from": [-.3, 0, 0], "to": [.3, 0, 0]}, mirror="z")


def berthing(H, deck, plank, moor, holds, helm):
    """the harbour's markers, and the steps inside the bulwark at the plank: (markers, parts); `holds` [(x, l, w, top)]"""
    y, z = H.sheer(plank), H.half(plank, H.sheer(plank))
    marks = [{"role": "waterline", "at": [0, H.WL, 0], "data": {"draught": H.WL}}, {"role": "helm", "at": helm},
             *[{"role": "moor", "at": at, "data": {"end": end}} for end, at in moor.items()],
             *[{"role": "gangplank", "at": [plank, y + .06, s * z, -90 * s], "data": {"side": side, "deck": deck}} for side, s in (("starboard", 1), ("port", -1))],
             *[{"role": "hold", "at": [x, top, 0], "data": {"i": i, "w": w, "l": l, "floor": .6}} for i, (x, l, w, top) in enumerate(holds)]]
    return marks, [ladder(f"entry{side}", plank, deck, s * (z - .04), y - deck, -90 * s) for side, s in (("S", 1), ("P", -1))]


# ---- THE COASTAL STEAMER ----------------------------------------------------------------------------------------------
def coastal_steamer():
    # A STEAM COASTER of the smallest kind (1880-1955; the Clyde's puffers, the coasters of the North Sea): coal, slate and
    # potatoes to every quay a cart could reach -- 30 m, engine and crew aft under a raised poop with the wheelhouse on it,
    # one long hatch worked by the mast's derrick, a short forecastle, a straight stem.
    H = Lines(30.0, 6.8, 4.0, 2.75, [[0, .5], [.06, .76], [.2, .96], [.38, 1], [.7, 1], [.87, .7], [.96, .3], [1, .03]], [[0, .5], [.3, .78], [.7, .78], [1, .35]],
              [[0, 1.9], [.07, .7], [.14, 0], [1, 0]], [[0, 4.8], [.25, 4.2], [.55, 4.1], [.85, 4.8], [1, 5.4]])
    deck, tall = 3.25, 2.15
    poop = deck + tall
    decks = [{"y": deck, "from": 0, "to": 1, "material": "deck"}]
    houses = [{"from": 0, "to": .42, "y": deck, "h": tall, "rail": .95, "open": "to", "windows": 3, "side": 4, "material": "white", "deckMaterial": "deck", "glass": "glass", "trim": "wood"},
              {"from": .84, "to": .985, "y": deck, "h": tall, "rail": .85, "open": "from", "material": "hull", "deckMaterial": "deck", "glass": "glass", "trim": "wood"}]
    mast, hold = 7.2, (2.6, 5.4, 3.0)   # (the hold's hatch: its middle, long, wide)
    marks, entry = berthing(H, deck, 6.3, {"bow": [12.4, poop + .5, 0], "stern": [-13.4, poop + .5, 0]}, [(*hold, deck + .85)], [-3.8, poop, 0])
    end = [mast - 6.0, deck + 6.4]   # (the derrick's head, over the hatch)
    return item("Coastal steamer", "ship",
        "a small steam coaster of 1880-1955: 30 m by 6.8 m, engine, boiler and crew aft under a raised poop with the wheelhouse on it, a tall thin funnel, one long hatch served by the mast's derrick, a short forecastle -- every deck and room walked into from the plank",
        {"hull": "#23272b", "white": "#e4ddcb", "low": "#7a3a2c", "bottom": "#6b2f28", "deck": "deck", "wood": "planks", "metal": "iron", "steel": "#54585a", "dark": "#1f2224", "black": "#17181a", "funnel": "#a8382c",
         "glass": "window-glass", "canvas": "canvas", "mastm": "#a9793f", "rope": "hemp", "bronze": "bronze", "lamp": "lamp", "machine": "#3e4548"}, [
            *hull_of(H, decks, stations=32, houses=houses, lean=True), *entry,
            *portholes("light", H, [10.4, 11.2], 4.0, r=.14),
            # (the poop: the wheelhouse at its fore end, the engine casing with the funnel and the skylight, the boats)
            *room("wheel", "wood", -5.7, -2.9, 1.6, poop, 2.15, lights=3, front=True), box("wheelRoof", "white", [3.3, .1, 3.7], [-4.3, poop + 2.2, 0]),
            lathe("helm", "wood", [[0, -.02], [.4, -.02], [.4, .02], [0, .02]], [-3.41, poop + 1.0, 0, 90, 90, 0], sides=14), box("helmPost", "wood", [.16, 1.0, .2], [-3.3, poop + .5, 0]),
            box("casing", "white", [4.2, 1.2, 1.2], [-8.9, poop + .6, 0]), box("skylight", "wood", [1.5, .4, 1.0], [-10.1, poop + 1.35, 0]),
            *funnel("funnel", -7.9, poop + 1.1, 4.8, .5, rake=3, top=.18, sides=16),
            *cowl("cowl", -6.4, poop, 1.5, 1.6, mirror="z"),
            *lifeboats([-9.4], poop, 2.3, l=4.0),
            *railing("sternRail", "white", [((-14.6, -1.4), (-14.6, 1.4))], poop, h=.95),
            # (the mast, its derrick over the hatch, the winch at its foot)
            rod("mast", "mastm", .18, [mast, deck, 0], [mast, deck + 12.5, 0], 10), sphere("truck", "lamp", .13, [mast, deck + 12.6, 0], sides=6),
            rod("boom", "mastm", .1, [mast - .3, deck + 1.9, 0], [*end, 0], 8), rod("topping", "rope", .025, [mast, deck + 10.0, 0], [*end, 0], 4),
            rod("fall", "rope", .02, [*end, 0], [end[0], deck + 2.2, 0], 4), box("hook", "dark", [.12, .34, .12], [end[0], deck + 2.1, 0]),
            lathe("winch", "machine", [[0, -.55], [.3, -.55], [.3, .55], [0, .55]], across(mast + .75, deck + .55, 0), sides=12), box("winchBed", "machine", [.7, .35, 1.4], [mast + .75, deck + .17, 0]),
            box("table", "machine", [.8, 1.9, .8], [mast, deck + .95, 0]),
            *[rod(f"shroud{k}", "rope", .025, [mast, deck + 9.6, 0], [round(x, 2), round(H.sheer(x), 3), round(H.half(x, H.sheer(x)) - .05, 3)], 4, mirror="z") for k, x in enumerate((mast - 1.0, mast - .1, mast + .8))],
            rod("forestay", "rope", .025, [mast, deck + 12.0, 0], [14.3, poop + .5, 0], 4), rod("backstay", "rope", .02, [mast, deck + 12.0, 0], [-4.3, poop + 2.25, 0], 4),
            *hatch("hatch", hold[0], deck, hold[1], hold[2]),
            # (the forecastle: windlass, bitts, the anchors at the hawse; the rudder and the screw)
            lathe("windlass", "machine", [[0, -.6], [.3, -.6], [.3, .6], [0, .6]], across(11.6, poop + .5, 0), sides=12), box("windlassBed", "machine", [.8, .3, 1.5], [11.6, poop + .15, 0]),
            bitts("bittsAft", -12.9, poop, 1.2), bitts("bittsFore", 12.7, poop, .6),
            use("anchor", C + "stockless-anchor", [12.6, 4.5, round(H.half(12.6, 3.9) + .12, 2), round(H.yaw(12.6, 3.9), 1), 0, 0], {"h": 1.2}, {"metal": "black"}, mirror="z"),
            box("rudder", "bottom", [1.2, 2.7, .14], [-14.1, 1.65, 0]), box("skeg", "bottom", [3.2, .3, .3], [-12.9, .25, 0]), box("sternpost", "bottom", [.3, 2.4, .3], [-13.4, 1.4, 0]),
            *screw("screw", -12.7, 1.25, 0, .92, 4, .14, 3.2, both=False),
            rod("ensignStaff", "mastm", .04, [-14.4, poop, 0], [-15.4, poop + 2.4, 0], 6),
        ], era="1880-1955", region="the coasts of Europe and North America", markers=marks)


# ---- THE TRAWLER ------------------------------------------------------------------------------------------------------
def trawler():
    # A STERN TRAWLER (since ~1965): 24 m of steel, high in the bow and open aft -- the crew's cabins in the forward
    # house, the wheelhouse on it with windows all round, the working deck behind with the winch, the net on its drum
    # under the gantry that hauls it, the trawl doors hanging at the quarters, the lights that burn all night.
    H = Lines(24.0, 7.4, 4.1, 2.9, [[0, .9], [.1, .97], [.3, 1], [.62, 1], [.82, .76], [.94, .36], [1, .04]], [[0, .62], [.5, .66], [1, .3]],
              [[0, 1.3], [.12, .2], [.2, 0], [.9, 0], [1, 1.2]], [[0, 4.25], [.45, 4.2], [.6, 4.6], [.85, 5.6], [1, 6.3]])
    deck, tall = 3.3, 2.2
    top, g = deck + tall, -10.4
    decks = [{"y": deck, "from": 0, "to": 1, "material": "deck"}]
    houses = [{"from": .5, "to": .97, "y": deck, "h": tall, "rail": .9, "open": "from", "side": 4, "material": "white", "deckMaterial": "steel", "glass": "glass", "trim": "hull"}]
    marks, entry = berthing(H, deck, -3.4, {"bow": [9.0, top + .5, 0], "stern": [-10.9, deck + .5, 0]}, [(-5.2, 1.6, 1.8, deck + .5)], [5.0, top, 0])
    return item("Stern trawler", "ship",
        "a stern trawler of today: 24 m by 7.4 m, a high flared bow, the crew's cabins and a glazed wheelhouse forward, radar and working lights on its mast, the open deck aft with winch, net drum, fish boxes and the hauling gantry over the stern",
        {"hull": "#1f5a86", "white": "#e8e8e2", "bottom": "#8a2f2a", "deck": "#4d6a58", "steel": "#8b9296", "wood": "#8b9296", "metal": "#5a6064", "low": "#5a6064", "canvas": "#5a6064", "dark": "#1f2224", "black": "#17181a",
         "glass": "window-glass", "net": "#3f8f6a", "yellow": "#d9a52b", "crate": "#d9742b", "door": "#7a4632", "rope": "hemp", "bronze": "bronze", "lamp": "lamp", "machine": "#4a5054"}, [
            *hull_of(H, decks, stations=28, houses=houses, lean=True), *entry,
            sweep("strake", "white", [[x, H.sheer(x) - .28, H.half(x, H.sheer(x) - .28) + .02] for x in (-11.9, -9, -6, -3, 0, 2.5, 5, 7.5, 9.0)], section=[.08, .16], mirror="z"),
            # (the wheelhouse, its mast: radar, aerials, the working lights over the deck)
            *room("bridge", "white", 1.6, 6.2, 2.1, top, 2.3, lights=4, front=True), box("bridgeRoof", "white", [5.2, .12, 4.7], [4.0, top + 2.36, 0]),
            box("console", "machine", [.7, 1.0, 2.6], [5.6, top + .5, 0]), box("screen", "glass", [.06, .36, .5], [5.45, top + 1.2, 0], along={"n": 3, "from": [0, 0, -.8], "to": [0, 0, .8]}),
            box("chair", "dark", [.55, .12, .55], [4.4, top + .75, 0]), rod("chairPost", "steel", .06, [4.4, top, 0], [4.4, top + .7, 0], 8), box("chairBack", "dark", [.1, .7, .5], [4.15, top + 1.1, 0]),
            rod("mast", "white", .11, [3.0, top + 2.4, 0], [3.0, top + 6.2, 0], 8), rod("spreader", "white", .05, [3.0, top + 4.3, -1.4], [3.0, top + 4.3, 1.4], 6),
            box("radar", "white", [.16, .14, 1.9], [3.0, top + 6.26, 0]), sphere("satcom", "white", .34, [2.2, top + 2.75, 1.3], sides=12), rod("aerial", "white", .015, [3.0, top + 4.3, 1.35], [3.0, top + 7.2, 1.35], 4, mirror="z"),
            lathe("funnel", "hull", [[0, 0], [.36, 0], [.36, 1.7], [.2, 1.75], [.2, 2.0], [0, 2.0]], [1.0, top, 1.75], sides=12, mirror="z"),
            # (the working deck: winch, hatch, net drum, boxes)
            lathe("winch", "machine", [[0, -.5], [.5, -.5], [.5, -.42], [.26, -.42], [.26, .42], [.5, .42], [.5, .5], [0, .5]], across(-1.7, deck + .7, 1.75), sides=16, mirror="z"), box("winchBed", "machine", [1.0, .5, 1.3], [-1.7, deck + .25, 1.75], mirror="z"),
            *hatch("hatch", -5.2, deck, 1.6, 1.8, .45),
            lathe("drum", "machine", [[0, -1.3], [.95, -1.3], [.95, -1.2], [.3, -1.2], [.3, 1.2], [.95, 1.2], [.95, 1.3], [0, 1.3]], across(-8.4, deck + 1.1, 0), sides=18), lathe("net", "net", [[.3, -1.18], [.72, -1.18], [.8, 0], [.72, 1.18], [.3, 1.18]], across(-8.4, deck + 1.1, 0), sides=14),
            box("drumLeg", "machine", [.5, 1.15, .14], [-8.4, deck + .57, 1.36], mirror="z"),
            box("crate", "crate", [.8, .32, .5], [-3.0, deck + .18, -2.7], along={"n": 3, "from": [-1.6, 0, 0], "to": [-3.4, 0, 0]}), box("crate2", "crate", [.8, .32, .5], [-4.6, deck + .52, -2.7], along={"n": 2, "from": [0, 0, 0], "to": [-.9, 0, 0]}),
            # (the gantry over the stern, its blocks and warps, the trawl doors at the quarters)
            rod("gantry", "yellow", .17, [g, deck, 2.7], [g - .5, deck + 4.6, 2.3], 10, mirror="z"), rod("gantryBeam", "yellow", .17, [g - .5, deck + 4.6, -2.3], [g - .5, deck + 4.6, 2.3], 10),
            rod("gantryBrace", "yellow", .09, [g + 2.4, deck, 2.8], [g - .35, deck + 3.3, 2.42], 8, mirror="z"),
            lathe("block", "dark", [[0, -.07], [.2, -.07], [.2, .07], [0, .07]], across(g - .5, deck + 4.3, 1.4), sides=10, mirror="z"), rod("warp", "rope", .02, [-1.7, deck + .95, 1.75], [g - .5, deck + 4.25, 1.4], 4, mirror="z"),
            box("trawlDoor", "door", [.14, 1.9, 1.1], [-12.15, deck + .9, 2.0], mirror="z"), rod("doorChain", "dark", .03, [-12.1, deck + 1.8, 2.0], [g - .5, deck + 4.5, 2.0], 4, mirror="z"),
            box("workLight", "lamp", [.12, .2, .34], [2.86, top + 4.2, 1.1], mirror="z"),
            # (the bow: windlass, bitts, anchor; the screw in its nozzle, the rudder)
            lathe("windlass", "machine", [[0, -.45], [.26, -.45], [.26, .45], [0, .45]], across(8.6, top + .5, 0), sides=12), box("windlassBed", "machine", [.7, .3, 1.2], [8.6, top + .15, 0]),
            bitts("bittsAft", -11.0, deck, 2.9), bitts("bittsFore", 9.6, top, .8),
            use("anchor", C + "stockless-anchor", [9.3, 4.9, round(H.half(9.3, 4.4) + .1, 2), round(H.yaw(9.3, 4.4), 1), 0, 0], {"h": 1.0}, {"metal": "black"}, mirror="z"),
            *screw("screw", -10.9, 1.15, 0, .85, 4, .14, 2.6, both=False), box("rudder", "bottom", [1.0, 2.0, .16], [-11.7, 1.2, 0]), rod("rudderStock", "bottom", .1, [-11.6, 2.1, 0], [-11.6, 3.0, 0], 8),
        ], era="1965-2030", region="everywhere", markers=marks)


def write_all():
    for name, f in (("coastal-steamer", coastal_steamer), ("trawler", trawler)):
        write("modern/sea/" + name, f(), "sea")


GROUPS = {"sea": "sea"}
