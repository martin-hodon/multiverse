"""THE OIL TANKER (2027-01-01; docs/modern.md): a loaded crude carrier, in the vehicle frame (the origin under its middle, +x the
bow, y up from the keel, +z starboard), out of the fittings of steam.py and the container ship's (sea.py)."""
from kit import item, box, rod, lathe, loft, ring, sphere, sweep, use, write, runs, spaced, panes, ladder
from sea import C, free_fall
from steam import Lines, hull_of, railing, room, aboard


def house_aft(H, hx0, hx1, hw, step, boat=12.0):
    """a merchantman's house all the way aft: five decks of cabins `step` high, x hx0..hx1 and `hw` to each side; the bridge on top with its
    wings across the beam, the stairs outside that lead up to it; the engine casing and the funnel behind, the boat on its ramp"""
    B, D = H.B, H.D
    hy = D + 5 * step                                        # (the bridge deck)
    ways = [D + step * k for k in range(6)]
    lo, hi = hx0 + 5.5, hx0 + 9.5                            # (the outside stairs' two ends)
    return [
        # (the house: five decks of cabins; the bridge on top, a room with its wings out to the ship's sides; the stairs outside)
        box("house", "white", [hx1 - hx0, hy - D, 2 * hw], [(hx0 + hx1) / 2, (D + hy) / 2, 0]), *[box(f"deckLine{k}", "white2", size, at, along={"n": 5, "from": [0, D + step, 0], "to": [0, hy - .11, 0]}) for k, (size, at) in enumerate((([0.16, 0.22, 2 * hw + .16], [[hx0, 0, 0], [hx1, 0, 0]]), ([hx1 - hx0, 0.22, 0.16], [[(hx0 + hx1) / 2, 0, hw], [(hx0 + hx1) / 2, 0, -hw]])))],
        *panes("winF", "glass", "x", hx1 + .01, spaced(-hw + 1.2, hw - 1.2, 11, 1.1, ends=True), [(y + 1.1, y + 2.1) for y in ways[:-1]], t=.06), *panes("winS", "glass", "z", hw + .01, spaced(hx0 + 1, hx1 - 1, 7, 1.0, ends=True), [(y + 1.1, y + 2.1) for y in ways[:-1]], t=.06, mirror="z"), box("houseDoor", "dark", [0.06, 1.95, 0.9], [hx0 - .01, D + .98, 5.0], mirror="z"),
        *[p for k, (a, b) in enumerate(zip(ways, ways[1:])) for p in ladder(f"stair{k}", "deck2", *(((lo, a), (hi, b)) if k % 2 == 0 else ((hi, a), (lo, b))), hw + (.75 if k % 2 == 0 else 2.15), wide=1.2)],
        *runs("landing", [box(f"landing{k}", "deck2", [1.3, .12, 2.9], [hi + .65 if k % 2 == 0 else lo - .65, y - .06, hw + 1.45], mirror="z") for k, y in enumerate(ways[1:])]), *runs("landingRail", [box(f"landingRail{k}", "white", [.05, .05, 2.9], [hi + 1.28 if k % 2 == 0 else lo - 1.28, y + 1.0, hw + 1.45], mirror="z") for k, y in enumerate(ways[1:])]), box("landingPost", "white", [.12, hy - D, .12], [[x, (hy + D) / 2, hw + 2.84] for x in (hi + 1.24, lo - 1.24)], mirror="z"),
        *room("bridge", "white", hx0 + 4.0, hx1 - .4, 8.6, hy, 3.1, door="aft", lights=5, front=True), box("bridgeRoof", "white", [hx1 - hx0 - 3.0, 0.25, 18.2], [(hx0 + hx1) / 2 + 1.9, hy + 3.22, 0]), box("console", "machine", [0.8, 1.05, 9.0], [hx1 - 1.8, hy + .52, 0]), box("consoleScreens", "dark", [0.1, 0.45, 0.8], [hx1 - 1.8, hy + 1.26, 0, 0, 0, -15], along={"n": 6, "from": [0, 0, -3.9], "to": [0, 0, 3.9]}),
        box("wing", "deck2", [3.4, 0.3, B / 2 - hw], [hx1 - 1.7, hy - .15, (hw + B / 2) / 2], mirror="z"), box("wingBracket", "white", [0.3, 0.3, B / 2 - hw + 1.2], [hx1 - 1.7, hy - 2.1, (hw + B / 2) / 2 - .6, 0, -20, 0], mirror="z"), *railing("wingRail", "white", [((hx1, 0), (hx1, B / 2)), ((hx1, B / 2), (hx1 - 3.4, B / 2)), ((hx1 - 3.4, B / 2), (hx1 - 3.4, hw + .1))], hy, mirror="z"), *railing("roofRail", "white", [((hx0, 0), (hx0, hw)), ((hx0, hw), (lo - 1.3, hw))], hy, mirror="z"),
        lathe("mast", "white", [[0.45, 0], [0.3, 8.5], [0, 8.5]], [hx0 + 7, hy + 3.3, 0], sides=12), box("yard", "white", [0.3, 0.3, 6.0], [hx0 + 7, hy + 9.5, 0]), box("radar", "dark", [0.4, 0.22, 5.0], [hx0 + 7.9, hy + 7.0, 0, 25, 0, 0]), box("radarArm", "white", [1.3, 0.2, 0.3], [hx0 + 7.5, hy + 6.8, 0]), sphere("satDome", "white", 1.0, [hx0 + 10, hy + 4.2, 5.5], sides=14), sphere("mastLamp", "lamp", 0.28, [hx0 + 7, hy + 11.95, 0], sides=8),
        # (the engine casing and the funnel with the owner's band, abaft the house; the stern boat on its ramp)
        loft("casing", "white", [[hx0 - 10.0, 6.0, D, D + 8.0], [hx0 + .1, 6.0, D, D + 8.0]], .2, seg=1), loft("funnel", "white", [[hx0 - 9.0, 2.6, D + 7.9, hy + 4.4, 2.3], [hx0 - 6.0, 3.3, D + 7.9, hy + 5.0, 2.9], [hx0 - 2.0, 3.2, D + 7.9, hy + 5.0, 2.8], [hx0 - 1.0, 2.6, D + 7.9, hy + 4.8, 2.3]], 1.0, seg=2), box("funnelBand", "band", [5.4, 3.2, 6.62], [hx0 - 4.3, hy + .6, 0]), rod("exhaust", "dark", 0.5, [hx0 - 4.5, hy + 4.7, 0], [hx0 - 4.5, hy + 6.4, 0], 10, at=[[0, 0, 1.2], [0, 0, 0], [0, 0, -1.2]]),
        *[{**p, "at": [[*q[:2], q[2] + boat, *q[3:]] for q in (p["at"] if isinstance(p["at"][0], list) else [p["at"]])]} for p in free_fall(hx0 - 5.0, D)],
    ]


def side_rails(H, xs, n):
    """the rail along both sides through the points `xs` and across the stern, on `n` gaps of posts"""
    D, side = H.D, lambda x: round(H.half(x, H.D) - .15, 2)
    return [
        *[sweep(f"rail{k}", "white", [[x, D + h, side(x)] for x in xs], .035, sides=4, mirror="z") for k, h in enumerate((.55, 1.05))], box("sternRail", "white", [.05, .05, 2 * side(xs[0])], [xs[0], D + .55, 0], along={"n": 2, "from": [0, 0, 0], "to": [0, .5, 0]}), *runs("railPost", [box(f"railPost{k}", "white", [.06, 1.05, .06], [round(x, 2), D + .52, side(x)], mirror="z") for k, x in enumerate(xs[0] + (xs[-1] - xs[0]) * i / n for i in range(n + 1))]),
    ]


def oil_tanker():
    # AN AFRAMAX CRUDE CARRIER (~115,000 t deadweight, double-hulled, built since ~1995): 250 m, 44 m beam, 21 m deep, loaded to 14.5 m.
    # Six pairs of tanks under one long flush deck; on it the cargo lines fore and aft to the manifold amidships, where the hoses come
    # aboard, between two hose cranes; the house, the funnel and the engine aft.
    L, B, D, WL = 250.0, 44.0, 21.0, 14.5
    H = Lines(L, B, D, WL, [[0, .7], [.05, .88], [.12, 1], [.84, 1], [.91, .84], [.96, .55], [.99, .22], [1, .05]], [[0, .6], [.14, .93], [.8, .95], [.92, .8], [1, .5]],
              [[0, 6.0], [.05, 1.2], [.1, 0], [.975, 0], [1, 2.0]], [[0, D], [1, D]])
    hx0, hx1, hw, step = -107.0, -93.0, 11.0, 2.9
    hy = D + 5 * step                                        # (the bridge deck)
    px0, px1 = -86.0, 88.0                                   # (the cargo lines, from the pump room to the foremost tank)
    lines = (-1.75, -1.05, -0.35, 0.35, 1.05, 1.75)        # (close together: nobody climbs in between)
    my = D + 2.35                                            # (the crossovers, a head over the deck)
    tanks = [-70.0 + 27.5 * k for k in range(6)]
    xs = [-L / 2 + .4, -120, -112, -95, 0, 85, 102, 112, 119, 123.2]
    xa = 109.0; ya = D - 2.0; za = H.half(xa, ya - 2) + .25   # (the hawse)
    parts = [
        *hull_of(H, [{"y": D, "from": 0, "to": 1, "material": "deck", "under": False}], stations=44, rail=0.12, railMaterial="white"),
        loft("bulb", "bottom", [[108, 2.6, 1.0, 10.5], [118, 3.0, 1.8, 10.8], [126, 2.6, 2.8, 10.0], [129.5, 0.8, 5.2, 7.8]], 2.4, seg=3, corner=4),
        # (the cargo deck: six lines on their sleepers, the crossovers and the manifold's flanges over their drip trays, valves, the catwalk)
        *[rod(f"line{k}", "pipe", 0.3, [px0, D + 1.0, z], [px1, D + 1.0, z], 12) for k, z in enumerate(lines)], box("sleeper", "machine", [0.3, 0.72, 4.4], [0, D + .35, 0], along={"n": 30, "from": [px0 + 1, 0, 0], "to": [px1 - 1, 0, 0]}),
        *[rod(f"crossover{k}", "pipe", 0.28, [x, my, -17.2], [x, my, 17.2], 12) for k, x in enumerate((-4.5, -1.5, 1.5, 4.5))], rod("riser", "pipe", 0.26, [0, D + 1.0, 0], [0, my, 0], 10, at=[[x, 0, z] for x, z in zip((-4.5, -1.5, 1.5, 4.5), (-1.75, -1.05, 1.05, 1.75))]), lathe("flange", "steel", [[0, 0], [0.48, 0], [0.48, 0.1], [0, 0.1]], [[x, my, 17.2, 0, 90, 0] for x in (-4.5, -1.5, 1.5, 4.5)], sides=16, mirror="z"),
        box("tray", "machine", [12.0, 0.5, 3.0], [0, D + .55, 17.0], mirror="z"), box("trayLeg", "machine", [0.25, 2.1, 0.25], [[x, D + 1.05, z] for x in (-4.5, -1.5, 1.5, 4.5) for z in (9.0, 15.8)], mirror="z"),
        rod("valveStem", "machine", 0.05, [0, my, 14.6], [0, my + .9, 14.6], 6, at=[[x, 0, 0] for x in (-4.5, -1.5, 1.5, 4.5)], mirror="z"), lathe("valveWheel", "red", [[0, -.03], [0.45, -.03], [0.45, .03], [0, .03]], [[x, my + .9, 14.6] for x in (-4.5, -1.5, 1.5, 4.5)], sides=14, mirror="z"),
        # (each pair of tanks: two hatches, the vent's riser, a line across to either side; monitors on their stands)
        lathe("tankHatch", "machine", [[0.85, 0], [0.85, 0.9], [0.95, 0.9], [0.95, 1.05], [0, 1.15]], [[x, D, 9.5] for x in tanks], sides=16, mirror="z"), lathe("cleaning", "machine", [[0.35, 0], [0.35, 0.5], [0.42, 0.5], [0.42, 0.6], [0, 0.62]], [[x + d, D, z] for x in tanks for d, z in ((-9, 7), (8, 13))], sides=12, mirror="z"),
        rod("vent", "pipe", 0.16, [0, D, 6.4], [0, D + 3.4, 6.4], 8, at=[[x + 4, 0, 0] for x in tanks], mirror="z"), lathe("ventHead", "pipe", [[0.16, 0], [0.36, 0.1], [0.36, 0.5], [0.1, 0.62], [0, 0.62]], [[x + 4, D + 3.4, 6.4] for x in tanks], sides=12, mirror="z"), rod("branch", "pipe", 0.16, [0, D + 1.0, 1.75], [0, D + 1.0, 12.4], 8, at=[[x - 4, 0, 0] for x in tanks if abs(x - 4) > 8], mirror="z"), rod("drop", "pipe", 0.16, [0, D, 12.4], [0, D + 1.1, 12.4], 8, at=[[x - 4, 0, 0] for x in tanks if abs(x - 4) > 8], mirror="z"),
        lathe("monitorStand", "red", [[0.5, 0], [0.22, 0.3], [0.22, 2.6], [0.4, 2.7], [0, 2.75]], [[x, D, 5.4] for x in (-58.0, -30.0, 24.0, 52.0)], sides=10, mirror="z"), rod("monitor", "red", 0.12, [0, D + 2.72, 5.4], [1.6, D + 3.5, 5.9], 8, at=[[x - .2, 0, 0] for x in (-58.0, -30.0, 24.0, 52.0)], mirror="z"),
        # (the hose cranes either side of the manifold: the post, the cab, the jib laid fore and aft on its rest)
        lathe("cranePost", "crane", [[1.1, 0], [1.0, 0.6], [0.9, 8.4], [1.2, 8.8], [1.2, 9.6], [0, 9.7]], [9.5, D, 12.0], sides=18, mirror="z"), box("craneCab", "white", [1.8, 1.8, 1.4], [9.5, D + 8.0, 13.5], mirror="z"), box("craneGlass", "glass", [1.5, 0.9, 1.44], [9.7, D + 8.3, 13.52], mirror="z"), box("jib", "crane", [19.0, 0.9, 0.7], [18.5, D + 10.0, 12.0], mirror="z"), rod("ram", "steel", 0.2, [10.3, D + 6.4, 12.0], [15.0, D + 9.7, 12.0], 8, mirror="z"), box("jibRest", "crane", [0.5, 9.55, 0.5], [26.5, D + 4.78, 12.0], mirror="z"), rod("hook", "dark", 0.05, [27.6, D + 8.2, 12.0], [27.6, D + 9.7, 12.0], 5, mirror="z"), box("hookBlock", "dark", [0.4, 0.7, 0.3], [27.6, D + 8.0, 12.0], mirror="z"),
        *house_aft(H, hx0, hx1, hw, step), *side_rails(H, xs, 70),
        # (the ends: windlasses, anchors in their pockets, bitts, the foremast; the rudder and the screw)
        use("anchor", C + "stockless-anchor", [xa, ya, za, H.yaw(xa, ya - 2), 0, 0], {"h": 4.0}, {"metal": "dark"}, mirror="z"), ring("hawse", "dark", 0.6, 0.15, [xa, ya + .1, za - .2, H.yaw(xa, ya - 2), 90, 0], mirror="z"), lathe("windlass", "machine", [[0, -1.1], [1.0, -1.1], [1.0, 1.1], [0, 1.1]], [104.0, D + 1.5, 5.0, 0, 90, 0], sides=14, mirror="z"), box("windlassBed", "machine", [3.0, 0.9, 4.4], [104.0, D + .45, 5.0], mirror="z"), rod("chain", "dark", 0.18, [104.6, D + .35, 5.6], [xa - .6, D + .35, za - 3.0], 6, mirror="z"),
        rod("bitt", "machine", 0.35, [0, D, 0], [0, D + 1.2, 0], 10, at=[[x + d, 0, z] for x, z in ((112, 5), (96, 15.5), (60, 20.2), (-60, 20.2), (-88, 20.2)) for d in (0, 1.3)], mirror="z"), rod("sternBitt", "machine", 0.35, [0, D, 0], [0, D + 1.2, 0], 10, at=[[x + d, 0, z] for x, z in ((-121, 13.5), (-121, 4)) for d in (0, 1.3)], mirror="z"), lathe("winch", "machine", [[0, -1.0], [0.8, -1.0], [0.8, 1.0], [0, 1.0]], [[x, D + 1.3, z, 0, 90, 0] for x, z in ((-120.0, 8.5), (82.0, 12.0), (-78.0, 12.0))], sides=12, mirror="z"), box("winchBed", "machine", [1.8, 0.6, 2.4], [[x, D + .3, z] for x, z in ((-120.0, 8.5), (82.0, 12.0), (-78.0, 12.0))], mirror="z"),
        lathe("foremast", "white", [[0.4, 0], [0.25, 12.0], [0, 12.0]], [114.0, D, 0], sides=12), sphere("foreLamp", "lamp", 0.28, [114.0, D + 12.2, 0], sides=8), box("rudder", "bottom", [7.0, 11.0, 1.0], [-121.6, 7.6, 0]), use("screw", C + "rotor", [-115.6, 5.0, 0, 0, 0, 90], {"shape": "screw", "n": 4, "R": 3.8, "c": 1.9, "t": 0.28, "pitch": 28, "hubR": 0.95, "hubH": 2.0}, {"blade": "bronze", "hub": "bronze"}), rod("shaft", "bronze", 0.55, [-115.6, 5.0, 0], [-109, 5.0, 0], 8),
    ]
    return item("Oil tanker", "ship",
        "a crude oil tanker of the Aframax size (~115,000 tonnes of cargo, double-hulled, built since ~1995): 250 m over all, 44 m beam, 21 m deep, loaded to 14.5 m -- one long flush deck over six pairs of tanks, along it the cargo lines and their branches, tank hatches, vents and fire monitors; amidships the manifold where the shore's hoses are made fast, between two hose cranes; all the way aft the white house, the bridge on top with its wings across the beam (stairs outside lead up), the funnel behind; anchors, windlasses, a bulbous bow, rudder and screw",
        {"hull": {"pick": ["#22252b", "#2b1f22", "#1d3550", "#3d2322"]}, "bottom": "#8f2f28", "deck": "#7c3a30", "deck2": "#6e3a31", "pipe": "#9c9a90", "white": "#e3e2dc", "white2": "#c9c8c2", "glass": "glass", "dark": "#232426", "band": {"pick": ["#2b5ea8", "#c7382c", "#2f7a52", "#e0b030"]}, "crane": "#d9b23a", "red": "#b0302a", "machine": "#5b6158", "steel": "steel", "lamp": "lamp", "bronze": "brass"}, parts,
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [hx1 - 2.9, hy, 0]}, *[{**m, "data": {**m["data"], "over": 18}} for m in aboard(-89.5, D, round(H.half(-89.5, D), 2))],
                 {"role": "moor", "at": [112, D + 1.2, 5], "data": {"end": "bow"}}, {"role": "moor", "at": [-121, D + 1.2, 4], "data": {"end": "stern"}}], era="1995-2030")


def write_all():
    write("modern/sea/oil-tanker", oil_tanker(), "sea")

GROUPS = {"sea": "sea"}
