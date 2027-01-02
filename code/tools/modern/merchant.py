"""MORE OF THE MERCHANT SHIPPING (2027-01-01; docs/modern.md): the bulk carrier with its own cranes, the car carrier and the harbour tug,
in the vehicle frame (the origin under the ship's middle, +x the bow, y up from the keel, +z starboard), out of the fittings of steam.py,
sea.py and the tanker's house and rails (tanker.py)."""
import math
from kit import item, box, rod, lathe, loft, ring, sphere, sweep, plate, use, write, runs, spaced, panes, ladder, hinge, slide, tube
from sea import C
from steam import Lines, hull_of, railing, room, aboard, portholes
from tanker import house_aft, side_rails


def anchors(H, x, y, h=3.6, mat="dark"):
    """the two stockless anchors housed in the bows, each in the ring of its hawse"""
    z, yaw = round(H.half(x, y - 1.8) + .22, 3), round(H.yaw(x, y - 1.8), 2)
    return [use("anchor", C + "stockless-anchor", [x, y, z, yaw, 0, 0], {"h": h}, {"metal": mat}, mirror="z"), ring("hawse", mat, .52, .13, [x, y + .1, z - .18, yaw, 90, 0], mirror="z")]


def windlass(x, y, z):
    return [lathe("windlass", "machine", [[0, -.9], [.9, -.9], [.9, .9], [0, .9]], [x, y + 1.05, z, 0, 90, 0], sides=14, mirror="z"), box("windlassBed", "machine", [2.6, .6, 2 * z + 2.4], [x, y + .28, 0])]


def bitts(places, y, r=.32, h=1.1, id_="bitt"):
    """mooring bitts in pairs at each (x, z), both sides"""
    return [rod(id_, "machine", r, [0, y - .05, 0], [0, y + h, 0], 10, at=[[x + d, 0, z] for x, z in places for d in (0, 1.2)], mirror="z")]


# ---- THE BULK CARRIER ------------------------------------------------------------------------------------------------
def bulk_carrier():
    # A SUPRAMAX BULK CARRIER (58,000 t deadweight, since ~2000): 190 m, 32.26 m beam, 18 m deep, loaded to 12.8 m. Five holds under
    # side-rolling covers, four deck cranes with grabs between them, so that it can load where the quay has none; the house aft.
    L, B, D, WL = 190.0, 32.26, 18.0, 12.8
    H = Lines(L, B, D, WL, [[0, .74], [.05, .9], [.12, 1], [.82, 1], [.9, .84], [.96, .52], [.99, .22], [1, .05]], [[0, .6], [.14, .92], [.8, .95], [.92, .75], [1, .4]],
              [[0, 5.5], [.05, 1.0], [.1, 0], [.975, 0], [1, 1.8]], [[0, D], [39 / 44, D], [40 / 44, D + 2.6], [1, D + 3.1]])
    fc, top = H.X0 + 40 / 44 * L, D + 2.55                  # (the forecastle's bulkhead and deck)
    holds = [-50.0 + 27.0 * k for k in range(5)]
    hl, hw, ch = 20.0, 7.8, 2.05                              # (a hatch: its length, half its breadth, its coaming)
    cranes, py = [x + 13.5 for x in holds[:-1]], D + 13.0
    fw = H.half(fc, D) - .3
    grab = [[-1.5, 0.05], [-1.3, 1.0], [-.5, 1.9], [.5, 1.9], [1.3, 1.0], [1.5, .05], [.1, 0], [-.1, 0]]
    parts = [
        *hull_of(H, [{"y": D, "from": 0, "to": 1, "material": "deck", "under": False}, {"y": top, "from": 40 / 44 - 1e-4, "to": 1, "material": "deck", "under": False}], stations=44, rail=.12, railMaterial="white"),
        loft("bulb", "bottom", [[80, 2.2, 1.0, 9.0], [88, 2.5, 1.5, 9.2], [95.5, 2.1, 2.4, 8.6], [98.6, .7, 4.4, 6.8]], 2.0, seg=3, corner=4),
        # (the hatches: the coaming's four walls with the cargo heaped between them, the two halves of the cover on their rails, rolling out to the sides)
        box("coamingSide", "hatch", [hl, ch, .3], [[x, D + ch / 2 - .02, s * hw] for x in holds for s in (1, -1)]), box("coamingEnd", "hatch", [.3, ch, 2 * hw], [[x + s * hl / 2, D + ch / 2 - .02, 0] for x in holds for s in (1, -1)]),
        box("holdFloor", "hatch", [hl - .2, .6, 2 * hw - .2], [[x, D + .02, 0] for x in holds]), box("cargo", "cargo", [hl - .2, 1.1, 2 * hw - .2], [[x, D + .3, 0] for x in holds], inside=True), *[loft("heap", "cargo", [[-hl * .48, hw * .5, D + .8, D + .86], [-hl * .2, hw * .9, D + .8, D + 1.6, .6], [hl * .2, hw * .9, D + .8, D + 1.6, .6], [hl * .48, hw * .5, D + .8, D + .86]], .02, seg=2, at=[[x, 0, 0] for x in holds], inside=True)],
        *[slide("cover", [0, 0, hw + .05], [box("leaf", "cover", [hl + .5, .75, hw + .1], [[x, D + ch + .4, hw / 2 + .06] for x in holds]), box("rib", "cover", [.14, .12, hw - .2], [[x - hl / 2 + 2.5 * j, D + ch + .82, hw / 2 + .06] for x in holds for j in range(9)])], mirror="z")],
        box("coverRail", "hatch", [.3, .25, 7.3], [[x + s * (hl / 2 - .6), D + ch - .14, hw + 3.75] for x in holds for s in (1, -1)], mirror="z"), box("railPost", "hatch", [.3, ch - .2, .3], [[x + s * (hl / 2 - .6), D + ch / 2 - .15, hw + 7.0] for x in holds for s in (1, -1)], mirror="z"),
        # (the cranes: the post, the turning house with its cab and its ballast, the jib laid down forward on its rest, the ropes; the grabs on deck)
        lathe("post", "crane", [[1.9, 0], [1.7, .8], [1.5, 2.0], [1.5, 12.0], [1.9, 12.6], [1.9, 13.0], [0, 13.0]], [[x, D, 0] for x in cranes], sides=22), box("house", "crane", [3.6, 5.6, 3.8], [[x - .3, py + 2.8, 0] for x in cranes]), box("houseTop", "crane", [1.8, 1.6, 2.4], [[x - .9, py + 6.3, 0] for x in cranes]),
        box("cab", "white", [1.6, 2.1, 1.5], [[x + 1.4, py + 1.9, 2.3] for x in cranes]), box("cabGlass", "glass", [1.3, 1.3, 1.56], [[x + 1.62, py + 2.0, 2.3] for x in cranes]),
        rod("jib", "crane", .42, [1.4, py + .75, 1.1], [24.5, py + .75, .35], 10, at=[[x, 0, 0] for x in cranes], mirror="z"), box("jibTie", "crane", [.3, .35, 1.9], [[x + 1.4 + 3.3 * j, py + .75, 0] for x in cranes for j in range(1, 4)]), box("jibHead", "crane", [1.6, .9, 1.0], [[x + 24.6, py + .75, 0] for x in cranes]),
        rod("topping", "dark", .05, [-.3, py + 6.8, .5], [24.2, py + 1.2, .3], 5, at=[[x, 0, 0] for x in cranes], mirror="z"), box("jibRest", "crane", [.5, .4, 1.6], [[x + 24.6, py + .12, 0] for x in cranes]), *[rod("restArm", "crane", .2, [24.6, py - .05, .5], [25.6, py - 2.6, .5], 8, at=[[x, 0, 0] for x in cranes[:-1]], mirror="z")],
        box("lastRest", "crane", [.5, 13.0, .5], [[cranes[-1] + 24.6, D + 6.45, z] for z in (.55, -.55)]), box("lastRestBar", "crane", [.3, .3, 1.5], [[cranes[-1] + 24.6, D + y, 0] for y in (4.5, 8.5)]),
        plate("grab", "red", grab, 2.4, [[x + 1.2, D + .02, 5.2, 90, 0, 0] for x in cranes]), box("grabHead", "dark", [.9, .9, .9], [[x + 1.2, D + 2.3, 5.2] for x in cranes]), box("grabArm", "dark", [.16, .8, 2.0], [[x + 1.2 + d, D + 1.6, 5.2] for x in cranes for d in (-1.24, 1.24)]),
        # (along the deck: the hatches' access trunks and the vents between the holds)
        box("trunk", "hatch", [1.1, 1.5, 1.1], [[x - 1.8, D + .74, 4.4] for x in cranes], mirror="z"), lathe("vent", "hatch", [[.3, 0], [.3, 1.3], [.55, 1.45], [.55, 1.85], [0, 2.0]], [[x - 1.9, D, 6.6] for x in cranes], sides=12, mirror="z"),
        box("landingHead", "white", [.12, 1.06, .12], [-68.13, D + 14.52, 12.84], mirror="z"), *house_aft(H, -79.0, -67.0, 10.0, 2.8, boat=9.5), *side_rails(H, [-94.6, -90, -84, -72, 0, 55, 68, fc], 58),
        # (the forecastle: its bulkhead and its ladders, windlass, anchors, bitts, the foremast; aft the winches, the rudder and the screw)
        box("fcBulk", "white", [.2, 2.5, fw - .5], [fc, D + 1.25, (fw + .5) / 2], mirror="z"), box("fcLintel", "white", [.2, .5, 1.0], [fc, D + 2.25, 0]), *ladder("fcLadder", "deck2", (fc - 3.9, D), (fc, top), 7.0),
        *windlass(84.0, top, 2.9), rod("chain", "dark", .16, [84.6, top + .2, 2.9], [87.6, top + .2, H.half(87.6, top) - 1.2], 6, mirror="z"), *anchors(H, 87.0, D - 1.0), *bitts([(80.5, 7.2)], top, id_="foreBitt"), *bitts([(62, 14.6), (-62, 14.6), (-93.4, 4.0), (-93.4, 9.0)], D),
        lathe("winch", "machine", [[0, -.9], [.7, -.9], [.7, .9], [0, .9]], [[x, D + 1.1, z, 0, 90, 0] for x, z in ((-91.0, 6.5), (70.5, 9.5))], sides=12, mirror="z"), box("winchBed", "machine", [1.6, .5, 2.2], [[x, D + .24, z] for x, z in ((-91.0, 6.5), (70.5, 9.5))], mirror="z"),
        lathe("foremast", "white", [[.35, 0], [.22, 11.0], [0, 11.0]], [88.5, top, 0], sides=12), sphere("foreLamp", "lamp", .26, [88.5, top + 11.2, 0], sides=8),
        box("rudder", "bottom", [6.0, 9.6, .9], [-92.3, 6.9, 0]), use("screw", C + "rotor", [-87.4, 4.3, 0, 0, 0, 90], {"shape": "screw", "n": 4, "R": 3.1, "c": 1.6, "t": .25, "pitch": 28, "hubR": .8, "hubH": 1.8}, {"blade": "bronze", "hub": "bronze"}), rod("shaft", "bronze", .45, [-87.4, 4.3, 0], [-82, 4.3, 0], 8),
    ]
    px = -62.2
    return item("Bulk carrier", "ship", "a bulk carrier of the Supramax size (58,000 tonnes of grain, coal or ore, built since ~2000): 190 m over all, 32.3 m beam, 18 m deep, loaded to 12.8 m -- five holds in a row under steel covers that roll out to the sides (open: the cargo heaped in them), between them four deck cranes with their jibs laid down forward and their grabs on deck; the white house aft with the bridge across the beam, the funnel and the boat behind it; the raised forecastle, windlass and anchors, a bulbous bow, rudder and screw",
        {"hull": {"pick": ["#2a3038", "#5a2622", "#1f3a5a", "#2d4a3a"]}, "bottom": "#8f2f28", "deck": "#6b3a30", "deck2": "#5f3a31", "hatch": "#7a4338", "cover": {"pick": ["#7a4338", "#6f7563", "#8a8d8a"]}, "cargo": {"pick": ["#c8a04a", "#26262a", "#7a3f2c", "#b9b4a4"]}, "crane": {"pick": ["#e3e2dc", "#d9b23a"]}, "white": "#e3e2dc", "white2": "#c9c8c2",
         "glass": "glass", "dark": "#232426", "band": {"pick": ["#2b5ea8", "#c7382c", "#2f7a52", "#e0b030"]}, "red": "#b0302a", "orange": "#e2671f", "machine": "#5b6158", "lamp": "lamp", "bronze": "brass"}, parts, params={"open": 0},
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [-69.9, D + 14.0, 0]}, *[{**m, "data": {**m["data"], "over": 20}} for m in aboard(px, D, round(H.half(px, D), 2))],
                 {"role": "moor", "at": [81, top, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-93, D, 4], "data": {"end": "stern"}}], era="1985-2030")


# ---- THE CAR CARRIER --------------------------------------------------------------------------------------------------
def car_carrier():
    # A PURE CAR AND TRUCK CARRIER (6,000-6,500 cars on a dozen decks, since ~1985): 200 m, 32.26 m beam, 9.5 m draught, and a box of
    # steel 31 m over the keel from end to end; the bridge right forward on its roof; cars drive in over the great ramp folded up against the starboard quarter.
    L, B, D, WL, top = 200.0, 32.26, 15.5, 9.5, 31.0
    H = Lines(L, B, D, WL, [[0, .56], [.045, 1], [.8, 1], [.89, .86], [.95, .58], [.985, .3], [1, .06]], [[0, .7], [.14, .9], [.72, .9], [.88, .5], [1, .25]], [[0, 7.0], [.05, 2.0], [.11, 0], [.97, 0], [1, 1.5]], [[0, D], [1, D]])
    xs = [-99.9, -91.0, -60.0, 60.0, 70.0, 78.0, 86.0]
    hs = lambda x: H.half(min(x, 99.9), D - .01) + .03
    upper = [[x, hs(x), D - .05, top] for x in xs] + [[90.0, hs(90), D - .05, 27.0], [94.5, hs(94.5), D - .05, 21.8], [99.2, hs(99.2), D - .05, D + 1.0]]
    chx, chz, yaw = (-99.95 - 91.0) / 2, (hs(-99.9) + B / 2) / 2, -math.degrees(math.atan2(8.9, -(hs(-91) - hs(-99.9))))   # (the chamfered quarter: its middle, and the way it faces)
    n = [math.cos(math.radians(yaw)), -math.sin(math.radians(yaw))]
    Q = [round(chx + .12 * n[0], 3), 0, round(chz + .12 * n[1], 3), round(yaw, 2), 0, 0]          # (the ramp's own frame: +x out of the ship)
    Rl, Rw, ry = 15.0, 7.6, D - 1.6
    rib = lambda id_, x0, m: box(id_, "rampm", [.3, .16, Rw - .5], [[x0, ry + 1.2 + 2.0 * j, 0] for j in range(7)])
    hx0, hx1, hy = 62.0, 80.0, top + 2.9                     # (the house on the roof)
    side = lambda x: round(hs(x), 3)
    vents = spaced(-84, 56, 24, 2.2)
    edge = [-99.5, -91.2, -60, 60, 70, 78, 84.5]
    parts = [
        *hull_of(H, [], stations=44), loft("bulb", "bottom", [[84, 2.2, .8, 7.2], [93, 2.4, 1.2, 7.4], [100.5, 2.0, 2.0, 7.0], [103.6, .7, 3.6, 5.4]], 1.8, seg=3, corner=4),
        loft("upper", "upper", upper, [.01, .25], seg=1, corner=2), sweep("belt", "white2", [[x, D, side(x) + .03] for x in (-91, -60, 0, 60, 70, 78, 86, 92, 96)], None, section=[.3, .16], up=[0, 1, 0], seg=1, mirror="z"),
        *panes("louvre", "dark", "z", B / 2 + .03, vents, [(top - 2.6, top - 1.5)], t=.08, mirror="z"), *panes("louvreLow", "dark", "z", B / 2 + .03, vents[1::3], [(D + 2.2, D + 3.0)], t=.08, mirror="z"),
        *[sweep(f"strake{k}", "upper", [[x, y, side(x) + .02] for x in (-91, 0, 60, 70, 78, 84)], .09, sides=4, seg=1, mirror="z") for k, y in enumerate((D + 4.4, D + 8.8))],
        # (the quarter ramp in two lengths, the outer folded back on the inner; open: let down to the quay. The doorway behind it, the A-frame and its wires)
        box("doorway", "dark", [.1, 6.4, Rw - .2], [Q[0], ry + 3.3, Q[2], Q[3], 0, 0]), box("doorFrame", "white2", [.3, .4, Rw + .9], [Q[0], ry + 6.7, Q[2], Q[3], 0, 0]), box("rampSill", "rampm", [1.0, .5, Rw + .6], [round(Q[0] + .2 * n[0], 3), ry - .3, round(Q[2] + .2 * n[1], 3), Q[3], 0, 0]),
        hinge("ramp", [.7, ry, 0], [box("rampInner", "rampm", [.4, Rl, Rw], [.75, ry + Rl / 2, 0]), box("rampEdge", "rampm", [.9, Rl, .2], [[.95, ry + Rl / 2, s * (Rw / 2 - .1)] for s in (1, -1)]), rib("rampRib", 1.05, 0),
              hinge("flap", [1.5, ry + Rl, 0], [box("rampOuter", "rampm", [.35, Rl - .6, Rw], [1.65, ry + Rl / 2 + .3, 0]), rib("flapRib", 1.95, 0)], axis=(0, 0, 1), max_=176)], axis=(0, 0, 1), max_=-96, at=Q),
        rod("rampGuide", "white2", .28, [.25, D + 6, 0], [.25, top + 4.2, 0], 8, at=[[Q[0] + s * (Rw / 2 + .7) * n[1], 0, Q[2] - s * (Rw / 2 + .7) * n[0]] for s in (1, -1)]), rod("rampHead", "white2", .24, [Q[0] + .25 - (Rw / 2 + .7) * n[1], top + 4.0, Q[2] + (Rw / 2 + .7) * n[0]], [Q[0] + .25 + (Rw / 2 + .7) * n[1], top + 4.0, Q[2] - (Rw / 2 + .7) * n[0]], 8),
        # (the side door amidships on the starboard, its ramp drawn up in it; the stern's mooring openings; the pilot's door)
        box("sideDoor", "rampm", [9.0, 6.2, .2], [6.0, D + 2.0, B / 2 + .05]), box("sideDoorRib", "white2", [.2, 6.0, .14], [6.0, D + 2.0, B / 2 + .17], along={"n": 5, "from": [-3.8, 0, 0], "to": [3.8, 0, 0]}), box("sternPort", "dark", [.16, 1.5, 2.2], [-100.0, D - 2.6, 0], along={"n": 5, "from": [0, 0, -6.4], "to": [0, 0, 6.4]}), box("bowPort", "dark", [2.0, 1.3, .16], [[x, D + 1.9, side(x) - .0, round(H.yaw(x, D - .1), 1), 0, 0] for x in (82, 88)], mirror="z"),
        # (the roof: the weather deck, the vents' boxes along it, the rail; the house forward with the bridge across the beam; the funnel and the casing aft)
        plate("roofDeck", "deck", [[x, round(hs(x) - .45, 3)] for x in edge] + [[x, -round(hs(x) - .45, 3)] for x in reversed(edge)], .06, [0, top + .03, 0, 0, 90, 0]),
        box("ventBox", "upper", [2.6, 1.5, 2.2], [[x, top + .75, z] for x in range(-78, 56, 12) for z in (8.5, -8.5)]), box("ventGrille", "dark", [1.9, .8, 2.26], [[x, top + .85, z] for x in range(-78, 56, 12) for z in (8.5, -8.5)]),
        *[sweep(f"rail{k}", "white", [[x, top + h, round(hs(x) - .3, 2)] for x in edge[1:]], .035, sides=4, seg=1, mirror="z") for k, h in enumerate((.55, 1.1))], *runs("railPost", [box("railPost", "white", [.06, 1.1, .06], [round(x, 2), top + .55, round(hs(x) - .3, 2)], mirror="z") for x in [-91.2 + 175.7 * k / 60 for k in range(61)]]), *railing("sternRail", "white", [((-99.3, -8.6), (-99.3, 8.6)), ((-99.3, 8.6), (-91.2, 15.8)), ((-99.3, -8.6), (-91.2, -15.8))], top + .03), *railing("foreRail", "white", [((84.5, -hs(84.5) + .3), (84.5, hs(84.5) - .3))], top + .03),
        box("house", "white", [hx1 - hx0, 2.9, 24.0], [(hx0 + hx1) / 2, top + 1.45, 0]), *panes("houseWin", "glass", "x", hx1 + .01, spaced(-10.8, 10.8, 10, 1.1, ends=True), [(top + 1.2, top + 2.2)], t=.06), *panes("houseWinS", "glass", "z", 12.01, spaced(hx0 + 1, hx1 - 1, 9, 1.0, ends=True), [(top + 1.2, top + 2.2)], t=.06, mirror="z"),
        *room("bridge", "white", hx1 - 8.0, hx1 - .3, 11.0, hy, 3.0, door="aft", lights=5, front=True), box("bridgeRoof", "white", [8.9, .22, 23.0], [hx1 - 4.1, hy + 3.1, 0]), box("console", "machine", [.8, 1.05, 9.0], [hx1 - 1.7, hy + .52, 0]), *ladder("houseStair", "deck2", (hx0 - 4.4, top + .06), (hx0, hy), 5.0, wide=1.2),
        box("wing", "deck2", [3.2, .25, B / 2 - 10.5], [hx1 - 2.1, hy - .12, (B / 2 + 10.5) / 2], mirror="z"), box("wingFront", "white", [.1, 1.1, B / 2 - 11.0], [hx1 - .55, hy + .5, (B / 2 + 11.0) / 2], mirror="z"), box("wingEnd", "white", [3.2, 1.1, .1], [hx1 - 2.1, hy + .5, B / 2 - .05], mirror="z"), box("wingAft", "white", [.1, 1.1, B / 2 - 12.0], [hx1 - 3.65, hy + .5, (B / 2 + 12.0) / 2], mirror="z"), rod("wingStay", "white", .14, [hx1 - 2.1, top + .05, 14.0], [hx1 - 2.1, hy - .2, 15.4], 8, mirror="z"),
        *railing("houseRail", "white", [((hx0, 1.0), (hx0, 4.2)), ((hx0, 5.8), (hx0, 12.0)), ((hx0, 12.0), (hx1 - 3.7, 12.0))], hy, mirror="z"), lathe("mast", "white", [[.5, 0], [.3, 7.5], [0, 7.5]], [hx1 - 5.0, hy + 3.2, 0], sides=12), box("yard", "white", [.3, .3, 5.0], [hx1 - 5.0, hy + 8.6, 0]), box("radar", "dark", [.4, .22, 4.4], [hx1 - 4.0, hy + 6.6, 0, 20, 0, 0]), box("radarArm", "white", [1.2, .2, .3], [hx1 - 4.5, hy + 6.4, 0]), sphere("satDome", "white", .9, [hx1 - 7.0, hy + 3.9, 6.0], sides=14), sphere("mastLamp", "lamp", .26, [hx1 - 5.0, hy + 10.9, 0], sides=8),
        loft("lifeboat", "orange", [[-4.6, .1, 1.5, 2.4], [-3.6, 1.2, .5, 2.9, .9], [0, 1.45, .3, 3.2, 1.0], [3.6, 1.2, .5, 2.9, .9], [4.6, .1, 1.5, 2.4]], [.6, .7], seg=3, at=[46.0, top + 1.1, 14.2], mirror="z"), sweep("davit", "white", [[0, top, 12.2], [0, top + 3.6, 12.2], [0, top + 5.2, 13.0], [0, top + 5.3, 14.2]], .18, sides=8, seg=2, at=[[43.0, 0, 0], [49.0, 0, 0]], mirror="z"), rod("fall", "dark", .04, [0, top + 4.0, 14.2], [0, top + 5.3, 14.2], 4, at=[[43.0, 0, 0], [49.0, 0, 0]], mirror="z"), box("boatChock", "white", [.3, 1.9, 2.0], [[43.6, top + .95, 14.0], [48.4, top + .95, 14.0]], mirror="z"),
        loft("casing", "white", [[-90.0, 3.2, top, top + 4.6], [-76.0, 3.2, top, top + 4.6]], .2, seg=1), loft("funnel", "white", [[-88.5, 1.9, top + 4.5, top + 10.6, 1.6], [-86.0, 2.5, top + 4.5, top + 11.4, 2.1], [-80.5, 2.5, top + 4.5, top + 11.4, 2.1], [-78.8, 1.9, top + 4.5, top + 11.0, 1.6]], .8, seg=2), box("funnelBand", "upper", [6.0, 2.6, 5.04], [-83.3, top + 7.6, 0]), rod("exhaust", "dark", .4, [-83.5, top + 11.0, 0], [-83.5, top + 12.8, 0], 10, at=[[0, 0, -.9], [0, 0, .9]]),
        *anchors(H, 88.0, D - 2.4), box("rudder", "bottom", [6.0, 8.6, .9], [-95.6, 5.9, 0]), use("screw", C + "rotor", [-91.0, 3.9, 0, 0, 0, 90], {"shape": "screw", "n": 5, "R": 3.1, "c": 1.5, "t": .25, "pitch": 30, "hubR": .8, "hubH": 1.8}, {"blade": "bronze", "hub": "bronze"}), rod("shaft", "bronze", .45, [-91.0, 3.9, 0], [-82, 3.9, 0], 8),
    ]
    return item("Car carrier", "ship", "a pure car and truck carrier (RORO: the cargo rolls on and off) for some 6,000 cars on twelve decks, built since ~1985: 200 m long, 32.3 m beam, drawing 9.5 m and standing 31 m from the keel to its roof, a windowless steel box with a raked bow, rows of ventilation louvres along its sides; the bridge and the boats right forward on the roof, the funnel aft; at the starboard quarter the great folding stern ramp (open: let down to the quay) before its doorway, a second door amidships",
        {"hull": {"pick": ["#20365c", "#23272c", "#7a2a24", "#1f4f3a"]}, "upper": {"pick": ["#e3e2dc", "#e3e2dc", "#9fb4c4", "#c9c2a8"]}, "bottom": "#8f2f28", "deck": "#4f6a58", "deck2": "#59614f", "white": "#e9e8e2", "white2": "#b9bab6", "rampm": "#8d9196", "glass": "glass", "dark": "#232426", "machine": "#5b6158", "orange": "#e2671f", "lamp": "lamp", "bronze": "brass"}, parts, params={"open": 0},
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [hx1 - 2.8, hy, 0]}, *[{**m, "data": {**m["data"], "over": 12}} for m in aboard(20.0, top + .06, round(B / 2, 2))],
                 {"role": "moor", "at": [84, D + 1.9, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-99, D - 2.6, 0], "data": {"end": "stern"}}], era="1985-2030")


# ---- THE TUG ----------------------------------------------------------------------------------------------------------
def tugboat():
    # A HARBOUR TUG (the twin-screw tug of 1975-2030): 30 m, 10.4 m beam, 5 m deep, drawing 3.5 m, 50-60 t of pull. All engine: a
    # high round bow and a low open stern, the wheelhouse glazed all round to see the ship it holds, the winch and the hook at its middle, tyres for fenders.
    L, B, D, WL = 30.0, 10.4, 5.0, 3.5
    H = Lines(L, B, D, WL, [[0, .8], [.06, .93], [.2, 1], [.66, 1], [.8, .88], [.9, .64], [.96, .4], [1, .14]], [[0, .55], [.2, .7], [.7, .6], [1, .3]], [[0, 2.6], [.16, 1.0], [.35, 0], [.86, 0], [.96, .9], [1, 2.4]], [[0, 5.1], [.3, 5.0], [.6, 5.3], [.8, 6.0], [1, 7.3]])
    dk, bd, wy = 4.35, 6.9, 9.5                              # (the working deck, the boat deck, the wheelhouse's floor)
    S = lambda x, d=0: H.sheer(x) - d
    hx0, hx1, hw = -1.5, 9.5, 3.0
    ties = [-13.5 + 2.35 * k for k in range(11)]
    at_side = lambda x, y, o: [round(x, 2), round(y, 2), round(H.half(x, y) + o, 3), round(H.yaw(x, y, .5), 1), 0, 0]
    parts = [
        *hull_of(H, [{"y": dk, "from": .01, "to": .97, "material": "deck", "under": False}], stations=40, rail=.11, railMaterial="white"), sweep("rubbing", "rubber", [[x, S(x, .36), round(H.half(x, S(x, .36)) + .08, 3)] for x in [-14.6 + 28.4 * k / 24 for k in range(25)]], .2, sides=8, mirror="z"),
        *[ring("tyre", "rubber", .42, .15, [at_side(x, S(x, 1.0), .16)[:4] + [90, 0] for x in ties], sides=6, mirror="z"), rod("tyreChain", "dark", .025, [0, -.62, .02], [0, 0, -.12], 4, at=[at_side(x, S(x, .0), .1)[:4] + [0, 0] for x in ties], mirror="z")],
        sweep("bowFender", "rubber", [[H.X0 + L * t, 6.3 + dy, s * (H.half(H.X0 + L * t, 6.3) + .18)] for t, s, dy in ((.86, 1, -.35), (.93, 1, -.1), (.98, 1, 0))] + [[L / 2 + .38, 6.35, 0]] + [[H.X0 + L * t, 6.3 + dy, s * (H.half(H.X0 + L * t, 6.3) + .18)] for t, s, dy in ((.98, -1, 0), (.93, -1, -.1), (.86, -1, -.35))], .42, sides=10, seg=3), sweep("sternFender", "rubber", [[-15.12, 4.55, -4.0], [-15.18, 4.55, 0], [-15.12, 4.55, 4.0]], .32, sides=8, seg=2),
        # (the deckhouse, the boat deck on it with its rails and stairs, the wheelhouse with its glass all round)
        *room("cabin", "white", hx0, hx1, hw, dk, bd - dk - .1, door="aft", lights=5), box("boatDeck", "deck", [hx1 - hx0 + 1.2, .12, 2 * hw + 1.0], [(hx0 + hx1) / 2 - .3, bd - .06, 0]), *ladder("deckStair", "deck", (-5.7, dk), (-2.42, bd), 2.5, wide=1.25), *railing("deckRail", "white", [((hx0 - .8, hw + .4), (hx1 + .2, hw + .4)), ((hx0 - .8, .0), (hx0 - .8, 1.7))], bd, every=1.5, mirror="z"), *railing("deckRailF", "white", [((hx1 + .2, -hw - .4), (hx1 + .2, hw + .4))], bd, every=1.5),
        *room("underBridge", "white", 2.2, 7.6, 2.2, bd, wy - bd, door="aft", lights=3), box("bridgeDeck", "deck", [6.45, .12, 5.6], [4.875, wy - .02, 0]), *ladder("bridgeStair", "deck", (-.45, bd), (1.63, wy + .04), 1.72, wide=.9), *railing("bridgeRail", "white", [((1.7, 2.75), (8.05, 2.75)), ((1.7, 0), (1.7, 1.2))], wy + .04, every=1.4, mirror="z"), *railing("bridgeRailF", "white", [((8.05, -2.75), (8.05, 2.75))], wy + .04, every=1.4),
        box("wheelSill", "white", [4.1, 1.0, .1], [4.95, wy + .54, 2.0], mirror="z"), box("wheelSillF", "white", [.1, 1.0, 4.0], [7.0, wy + .54, 0]), box("wheelSillA", "white", [.1, 1.0, 1.5], [2.9, wy + .54, 1.25], mirror="z"), box("wheelGlass", "glazing", [3.9, 1.15, .04], [4.95, wy + 1.6, 2.0], mirror="z"), box("wheelGlassF", "glazing", [.04, 1.15, 3.9], [7.0, wy + 1.6, 0]), box("wheelGlassA", "glazing", [.04, 1.15, 1.45], [2.9, wy + 1.6, 1.25], mirror="z"),
        box("wheelPost", "white", [.1, 1.2, .1], [[x, wy + 1.6, z] for x, z in ((7.0, 2.0), (4.7, 2.0), (2.9, 2.0), (7.0, .68), (2.9, .5))], mirror="z"), box("wheelRoof", "white", [5.4, .2, 4.8], [4.8, wy + 2.28, 0]), box("console", "machine", [.6, 1.0, 2.6], [6.4, wy + .54, 0]), use("chair", C + "seat", [5.3, wy + .04, 0], {"w": .55, "h": .55, "back": .65, "arms": 1}, {"cover": "dark", "frame": "machine"}),
        # (the mast with its lamps for the tow and the radar, two fire monitors, the searchlight; the funnels at the boat deck's sides)
        lathe("mast", "white", [[.16, 0], [.1, 4.6], [0, 4.6]], [3.4, wy + 2.35, 0], sides=10), rod("mastStay", "white", .05, [2.4, wy + 2.35, .8], [3.4, wy + 5.4, 0], 6, mirror="z"), box("yard", "white", [.1, .1, 2.6], [3.4, wy + 5.2, 0]), sphere("towLamp", "lamp", .11, [[3.55, wy + y, 0] for y in (4.5, 5.6, 6.5)], sides=8), box("radar", "dark", [.2, .12, 2.0], [3.9, wy + 4.0, 0, 25, 0, 0]), box("radarArm", "white", [.5, .1, .16], [3.66, wy + 3.9, 0]), sphere("sidelamp", "lamp-green", .1, [5.2, wy + 2.1, 2.42], sides=8), sphere("sidelampL", "lamp-red", .1, [5.2, wy + 2.1, -2.42], sides=8),
        lathe("monitorFoot", "red", [[.2, 0], [.12, .15], [.12, .5], [0, .5]], [6.6, wy + 2.37, 1.5], sides=10, mirror="z"), rod("monitor", "red", .07, [6.5, wy + 2.85, 1.5], [7.5, wy + 3.2, 1.6], 8, mirror="z"), tube("search", "dark", [[0, 0], [.2, 0], [.22, .3], [0, .3]], 6.4, wy + 2.68, 0, sides=12), rod("searchPost", "dark", .05, [6.5, wy + 2.35, 0], [6.5, wy + 2.6, 0], 6),
        loft("funnel", "funnel", [[-.6, .36, bd, bd + 3.3, .32], [-.3, .48, bd, bd + 3.6, .43], [.7, .48, bd, bd + 3.6, .43], [1.0, .36, bd, bd + 3.4, .32]], .2, seg=2, at=[-.1, 0, .6], mirror="z"), box("funnelBand", "white", [1.2, .5, .99], [.1, bd + 2.4, .6], mirror="z"), rod("exhaust", "dark", .16, [.1, bd + 3.4, .6], [0, bd + 4.3, .6], 10, mirror="z"),
        # (the working deck: the towing winch abaft the house, the hook, the gob eye and the rail over the stern that keeps the rope off; the windlass forward)
        lathe("winch", "machine", [[0, -1.0], [.85, -1.0], [.85, -.9], [.5, -.9], [.5, .9], [.85, .9], [.85, 1.0], [0, 1.0]], [-4.6, dk + 1.05, 0, 0, 90, 0], sides=18), lathe("rope", "ropem", [[.5, -.88], [.68, -.88], [.68, .88], [.5, .88]], [-4.6, dk + 1.05, 0, 0, 90, 0], sides=18), box("winchCheek", "machine", [1.2, 1.3, .18], [-4.6, dk + .62, 1.1], mirror="z"), box("winchMotor", "machine", [.7, .7, .6], [-4.6, dk + 1.0, 1.45]),
        *[rod(id_, "deck", .045, a, b, 6, at=[[0, 0, d] for d in (-w, w)], mirror="z") for id_, a, b, w in (("deckString", [-5.55, dk + .12, 2.5], [-2.55, bd - .05, 2.5], .58), ("bridgeString", [-.35, bd + .12, 1.72], [1.55, wy, 1.72], .42))], box("hookPost", "dark", [.5, 1.3, .5], [-6.9, dk + .62, 0]), sweep("hook", "red", [[-7.1, dk + 1.05, 0], [-7.6, dk + 1.05, 0], [-7.85, dk + 1.2, 0], [-7.7, dk + 1.4, 0]], .08, sides=8, seg=3), sweep("towRail", "dark", [[-10.6, dk, -3.9], [-10.6, dk + 1.9, -3.3], [-10.6, dk + 2.2, 0], [-10.6, dk + 1.9, 3.3], [-10.6, dk, 3.9]], .1, sides=8, seg=3), sweep("coil", "ropem", [[-9.0 + .55 * math.cos(a * .6), dk + .08 + .012 * a, 2.6 + .55 * math.sin(a * .6)] for a in range(32)], .06, sides=6, seg=1),
        *bitts([(-13.2, 3.2), (-2.6, 4.4)], dk, r=.15, h=.75), *[box("bow bitt", "machine", [.3, 1.6, .3], [11.2, dk + .78, .55], mirror="z"), rod("bowBar", "machine", .11, [11.2, dk + 1.2, -.9], [11.2, dk + 1.2, .9], 8), lathe("foreWinch", "machine", [[0, -.5], [.4, -.5], [.4, .5], [0, .5]], [10.4, dk + .5, 1.5, 0, 90, 0], sides=14, mirror="z")],
        rod("hatch", "deck2", .45, [-11.8, dk - .02, 0], [-11.8, dk + .3, 0], 16), lathe("lifebuoy", "orange", [[.24, -.05], [.38, -.05], [.38, .05], [.24, .05], [.24, -.05]], [[3.0, bd + 1.3, 2.26, 0, 90, 0]], sides=16, caps=False, mirror="z"), loft("raft", "white", [[-.7, .3, 0, .62], [.7, .3, 0, .62]], .28, seg=1, at=[8.9, bd, .5], mirror="z"),
        # (under the stern: two screws in their nozzles, the rudders)
        use("screw", C + "rotor", [-12.4, 1.75, 2.1, 0, 0, 90], {"shape": "screw", "n": 4, "R": 1.15, "c": .7, "t": .1, "pitch": 30, "hubR": .25, "hubH": .6}, {"blade": "bronze", "hub": "bronze"}, mirror="z"), lathe("nozzle", "bottom", [[1.2, -.55], [1.34, -.5], [1.42, .2], [1.28, .55], [1.2, .5], [1.2, -.55]], [-12.4, 1.75, 2.1, 0, 0, -90], sides=24, caps=False, mirror="z"), box("nozzleStrut", "bottom", [.6, 1.4, .2], [-12.4, 3.5, 2.1], mirror="z"), rod("shaft", "bronze", .13, [-12.6, 1.75, 2.1], [-7.5, 1.75, 2.1], 8, mirror="z"), box("rudder", "bottom", [1.1, 2.4, .16], [-13.9, 2.0, 2.1], mirror="z"), rod("rudderStock", "bottom", .12, [-13.7, 2.4, 2.1], [-13.7, 4.2, 2.1], 8, mirror="z"), box("skeg", "bottom", [9.0, 1.4, .4], [-6.5, .75, 0]),
    ]
    return item("Tugboat", "ship", "a harbour tug, as since ~1975: 30 m long, 10.4 m beam, drawing 3.5 m, 4,000 horsepower in a hull no longer than a barge's -- the high round bow with its great rubber fender to push with, tyres along its sides, the low open stern; the wheelhouse set high with glass all round, twin funnels behind it, the towing winch and the hook near the middle where the pull cannot heave it over, the rail that keeps the rope off the deck; fire monitors, mast and searchlight; two screws in nozzles",
        {"hull": {"pick": ["#1d1f22", "#1f3a5a", "#7a2a24", "#1f4f3a"]}, "bottom": "#8f2f28", "deck": "#6e3a31", "deck2": "#59614f", "white": "#ece9df", "funnel": {"pick": ["#c98f2a", "#b0302a", "#2b5ea8"]}, "glass": "glass", "glazing": "window-glass", "dark": "#232426", "machine": "#5b6158", "rubber": "rubber", "red": "#b0302a", "orange": "#e2671f", "ropem": "hemp", "lamp": "lamp", "bronze": "brass"}, parts,
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [5.3, wy + .04, 0]}, *[{**m, "data": {**m["data"], "over": 7}} for m in aboard(-7.0, dk, round(H.half(-7.0, 5.0), 2))],
                 {"role": "moor", "at": [11.2, dk + 1.0, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-12.6, dk, 3.2], "data": {"end": "stern"}}], era="1970-2030")


WHERE = "modern/sea/"
MADE = {"bulk-carrier": bulk_carrier, "car-carrier": car_carrier, "tugboat": tugboat}


def write_all():
    for name, make in MADE.items(): write(WHERE + name, make(), "sea")

GROUPS = {"sea": "sea"}
