"""THE EARLY OCEAN STEAMER (2027-01-01; docs/modern.md): iron, a screw and six masts of sail, the ship between the clipper and the liner --
in the vehicle frame (the origin under its middle, +x the bow, y up from the keel, +z starboard), rigged with the sailing ships' components."""
import math
from kit import item, box, rod, lathe, loft, ring, sphere, sweep, plate, use, write, runs, panes, spaced
from sea import C
from steam import Lines, hull_of, funnel, lifeboats, aboard

S = "components/"


def rope(id_, a, b, r=.025, **k):
    return rod(id_, "rope", r, a, b, 4, **k)


def gaff_sail(k, x, y, h, l):
    """a fore-and-aft mast's sail abaft it: the boom over the deck `y`, the gaff peaked up, the cloth between them (`set`), its topping lift"""
    b, t, p = y + 2.6, y + h * .74, h * .17                  # (the boom, the gaff's jaws, how far its peak rises)
    return [rod(f"boom{k}", "wood", .11, [x - .25, b, 0], [x - l, b + .5, 0], 8, r1=.07), rod(f"gaff{k}", "wood", .09, [x - .22, t, 0], [x - l * .74, t + p, 0], 8, r1=.05), rope(f"lift{k}", [x, y + h * .96, 0], [x - l * .72, t + p, 0]), rope(f"sheet{k}", [x - l * .92, b + .45, 0], [x - l * .92, y, 0]),
            {"id": f"gaffSail{k}", "type": "sail", "material": "cloth", "belly": l * .07, "at": [x - .28, 0, 0], "corners": [[0, t - .1], [-l * .7, t + p - .15], [-l * .94, b + .6], [0, b + .15]], "when": {"set": "full"}},
            rod(f"gaffFurled{k}", "cloth", .2, [x - .4, b + .24, 0], [x - l * .9, b + .7, 0], 8, when={"set": "furled"})]


def screw_steamer():
    # THE GREAT BRITAIN (1843-45), the first iron ship driven by a screw across an ocean: 98 m over the hull, 15.4 m beam, 9.9 m deep, 4.9 m draught, 1000
    # horsepower. As first rigged: six masts, the second square-rigged, the others with gaff sails that few hands could work.
    L, B, D, WL = 98.0, 15.4, 9.9, 4.9
    H = Lines(L, B, D, WL, [[0, .28], [.03, .5], [.1, .74], [.25, .95], [.42, 1], [.58, 1], [.75, .86], [.88, .5], [.96, .2], [1, .03]], [[0, .15], [.15, .3], [.35, .55], [.65, .55], [.85, .25], [1, .12]],
              [[0, 6.2], [.035, 4.6], [.05, 0], [.93, 0], [.97, 1.0], [1, 5.6]], [[0, 10.9], [.2, 10.1], [.5, D], [.8, 10.3], [1, 11.9]])
    dk = 8.75                                                # (the weather deck, its bulwark over it)
    X = lambda t: round(H.X0 + t * L, 2)
    masts = [(X(.845), 21.0, 11.5), (X(.63), 27.0, 0), (X(.455), 21.0, 11.0), (X(.335), 21.0, 11.0), (X(.215), 20.5, 11.0), (X(.095), 19.0, 12.4)]
    side = lambda x, y, o=.0: round(H.half(x, y) + o, 3)
    line = lambda id_, m, d, sec: sweep(id_, m, [[x, H.sheer(x) - d, side(x, H.sheer(x) - d, .02)] for x in [X(.01) + (X(.975) - X(.01)) * j / 36 for j in range(37)]], None, section=sec, up=[0, 1, 0], seg=1, mirror="z")
    at = lambda x, y, o: [round(x, 2), round(y, 2), side(x, y, o), round(H.yaw(x, y), 1), 0, 0]
    ports = [X(.14 + .0235 * k) for k in range(32)]
    mx, mh, _ = masts[1]
    square = lambda id_, y, w, h, foot: use(id_, S + "square-sail", [mx + .55, y, 0, 90, 0, 0], {"w": w, "h": h, "foot": foot, "belly": w * .09, "set": "set"}, {"wood": "wood"})
    spr = [H.L / 2 - 1.5, 11.3, 0]
    tip = lambda l: [spr[0] + l * math.cos(math.radians(17)), spr[1] + l * math.sin(math.radians(17)), 0]
    jib = lambda id_, head, l, aft: use(id_, S + "headsail", [masts[0][0] + .2, head, 0], {"x": tip(l)[0] - masts[0][0] - .2, "y": tip(l)[1] - head, "aft": aft, "lift": 1.6, "set": "set"}, {"rope": "rope"})
    fx = X(.545)
    parts = [
        *hull_of(H, [{"y": dk, "from": .012, "to": .975, "material": "deck", "under": False}], stations=48, rail=.1, railMaterial="wood"),
        # (the painted band with its sham gun ports, gold mouldings, the iron strakes' laps; the gilded stern windows and the trail boards)
        line("band", "white", 1.75, [.08, 1.0]), line("goldHi", "gilt", 1.16, [.11, .1]), line("goldLo", "gilt", 2.34, [.1, .07]), *[line(f"lap{k}", "hull", d, [.05, .05]) for k, d in enumerate((3.1, 3.9, 4.7))],
        box("gunPort", "hull", [1.0, .82, .1], [at(x, H.sheer(x) - 1.75, .05) for x in ports], mirror="z"),
        box("sternLight", "glass", [.08, .7, .44], [[H.X0 - .03, 9.1, z] for z in (-1.35, -.68, 0, .68, 1.35)]), box("sternFrame", "gilt", [.06, .1, 3.5], [[H.X0 - .03, y, 0] for y in (8.66, 9.54)]), box("sternPost", "gilt", [.07, .9, .08], [[H.X0 - .04, 9.1, z] for z in (-1.7, -1.02, -.34, .34, 1.02, 1.7)]), plate("sternCarving", "gilt", [[-1.6, 0], [1.6, 0], [1.1, .34], [.4, .36], [0, .58], [-.4, .36], [-1.1, .34]], .08, [H.X0 - .04, 9.72, 0, 90, 0, 0]),
        sweep("trailBoard", "gilt", [[x, H.sheer(x) - .62, side(x, H.sheer(x) - .62, .05)] for x in [X(.9 + .011 * j) for j in range(8)]], None, section=[.08, .3], up=[0, 1, 0], seg=1, mirror="z"), plate("cutwater", "hull", [[H.L / 2 - .9, 5.4], [H.L / 2 + .2, 7.6], [H.L / 2 + 1.3, 9.6], [H.L / 2 + 3.5, 11.5], [H.L / 2 + 3.3, 12.0], [H.L / 2 - .9, 11.0]], .34, [0, 0, 0]), use("figurehead", S + "figurehead", [H.L / 2 + 3.1, 11.3, 0], {"style": "scroll", "s": .55}, {"wood": "gilt"}), plate("arms", "gilt", [[H.L / 2 + .2, 9.4], [H.L / 2 + .9, 9.4], [H.L / 2 + 2.6, 11.0], [H.L / 2 + 2.5, 11.4], [H.L / 2 + .2, 10.4]], .42, [0, 0, 0]),
        # (on deck: the saloons' skylights, the companions down to them, the engine's skylight round the funnel, the boats in their davits)
        box("skylightBase", "white", [4.6, .7, 2.2], [[x, dk + .33, 0] for x in (X(.395), X(.275), X(.155), X(.74))]), *[plate("skylightGlass", "glass", [[-1.16, 0], [1.16, 0], [0, .62]], 4.5, [[x, dk + .67, 0, 90, 0, 0] for x in (X(.395), X(.275), X(.155), X(.74))])], box("skylightBar", "white", [4.66, .1, .1], [[x, dk + 1.3, 0] for x in (X(.395), X(.275), X(.155), X(.74))]),
        *[p for k, x in enumerate((X(.43) - .6, X(.31) - .4, X(.69))) for p in (box(f"companion{k}", "white", [1.9, 2.0, 1.5], [x, dk + .98, 3.0], mirror="z"), box(f"companionRoof{k}", "wood", [2.1, .1, 1.7], [x, dk + 2.02, 3.0], mirror="z"), box(f"companionDoor{k}", "wood", [.06, 1.75, .8], [x - .96, dk + .9, 3.0], mirror="z"))],
        box("engineCasing", "white", [8.0, 1.3, 4.6], [fx, dk + .63, 0]), box("casingLight", "glass", [6.8, .1, 1.1], [fx, dk + 1.3, 1.5], mirror="z"), *funnel("funnel", fx, dk + 1.25, 11.4, 1.22, top=.12, mat="funnel", sides=24), lathe("steamPipe", "iron", [[.16, 0], [.16, 9.6], [.24, 9.7], [.24, 10.1], [0, 10.1]], [fx - 1.55, dk + 1.25, 0], sides=10), *[rope(f"funnelStay{k}", [fx, dk + 11.0, 1.2], [fx + d, dk + .9, side(fx + d, 9.6, -.15)], mirror="z") for k, d in enumerate((-4.5, 4.5))],
        lathe("cowl", "white", [[.34, 0], [.34, 1.9], [.5, 2.1], [.5, 2.35], [0, 2.5]], [[x, dk, z] for x in (fx - 5.4, fx + 5.4) for z in (1.9, -1.9)], sides=12),
        *lifeboats([X(.27), X(.38), X(.5)], dk + .6, 6.35, l=7.4), box("chockBeam", "wood", [6.6, .62, .3], [[x, dk + .3, 6.1] for x in (X(.27), X(.38), X(.5))], mirror="z"),
        # (the wheel, its double rims abaft the last mast; the binnacle; capstan, windlass and bell before; the bitts)
        *[ring(f"wheel{k}", "wood", .8, .045, [X(.045) + d, dk + 1.15, 0, 90, 90, 0], sides=6) for k, d in enumerate((-.2, .2))], *[rod(f"wheelSpoke{k}", "wood", .024, [0, -1.0, 0], [0, 1.0, 0], 5, at=[[X(.045) + d, dk + 1.15, 0, 0, a, 0] for a in (0, 45, 90, 135)]) for k, d in enumerate((-.2, .2))], rod("wheelDrum", "wood", .2, [X(.045) - .5, dk + 1.15, 0], [X(.045) + .5, dk + 1.15, 0], 10), box("wheelStand", "wood", [.14, 1.2, .4], [[X(.045) + d, dk + .58, 0] for d in (-.42, .42)]),
        lathe("binnacle", "brass", [[.24, 0], [.18, .1], [.18, .8], [.26, .9], [.24, 1.15], [0, 1.3]], [X(.045) + 1.6, dk, 0], sides=12), lathe("capstan", "iron", [[.5, 0], [.34, .2], [.28, .7], [.48, .95], [.48, 1.1], [0, 1.15]], [[X(.91), dk, 0], [X(.125), dk, 0]], sides=14),
        lathe("windlass", "iron", [[0, -1.7], [.36, -1.7], [.3, 0], [.36, 1.7], [0, 1.7]], [X(.875) + .4, dk + .7, 0, 0, 90, 0], sides=12), box("windlassCheek", "wood", [.7, 1.1, .2], [X(.875) + .4, dk + .53, 1.5], mirror="z"), rod("bitt", "iron", .17, [0, dk, 0], [0, dk + .8, 0], 8, at=[[X(t) + d, 0, side(X(t), dk, -.7)] for t in (.87, .6, .07) for d in (0, .6)], mirror="z"),
        use("anchor", S + "anchor", [X(.93), 10.4, side(X(.93), 10.4, .32), round(H.yaw(X(.93), 10.4), 1), 0, 0], {"h": 3.2}, {"metal": "iron", "wood": "wood"}, mirror="z"), rod("cathead", "wood", .16, [X(.93), 10.5, side(X(.93), 10.4, -.9)], [X(.93), 10.6, side(X(.93), 10.4, .5)], 8, mirror="z"),
        # (the rig: five masts with gaff sails, the square-rigged second in two lengths; the bowsprit and its jibs; stays from each masthead to the next mast's foot)
        *[rod(f"mast{k}", "wood", .3, [x, dk - .1, 0], [x, dk + h, 0], 12, r0=.32, r1=.15) for k, (x, h, _) in enumerate(masts)], *[p for k, (x, h, l) in enumerate(masts) if l for p in gaff_sail(k, x, dk, h, l)],
        *[use(f"shrouds{k}", S + "shrouds", [x, 0, 0], {"top": dk + h * .8, "foot": H.sheer(x) - .05, "z": side(x, H.sheer(x) - .05, -.08), "n": 4, "r": .028, "rat": 1}) for k, (x, h, _) in enumerate(masts)],
        rod("topmast", "wood", .2, [mx + .42, dk + mh * .72, 0], [mx + .42, dk + mh + 9.0, 0], 10, r1=.09), lathe("top", "wood", [[.3, 0], [1.3, .25], [1.3, .36], [0, .36]], [mx, dk + mh * .74, 0], sides=14), square("course", dk + mh * .7, 24.0, 13.5, .96), square("topsail", dk + mh + 4.0, 19.0, 10.8, 1.2), square("topgallant", dk + mh + 8.2, 13.0, 3.8, 1.35),
        use("bowsprit", S + "bowsprit", spr, {"l": 16.0, "r": .32, "steeve": 17}), jib("jib", dk + 19.5, 14.8, 8.5), jib("foreStaysail", dk + 14.0, 8.5, 6.5), rope("bobstay", tip(13.0), [H.L / 2 - .9, 6.0, 0], .04),
        *[rope(f"stay{k}", [x, dk + h * .98, 0], [x2 - .3, dk + 1.2 if k != 2 else dk + 1.2, 0] if k != 2 else [mx + .4 - .3, dk + mh * .62, 0]) for k, ((x, h, _), (x2, *_)) in enumerate(zip(masts[1:], masts))], rope("topStay", [mx + .42, dk + mh + 8.8, 0], [masts[0][0], dk + 20.6, 0]),
        # (under the counter: the six-bladed screw 4.7 m across in its frame, the balanced rudder behind it)
        use("screw", C + "rotor", [X(.05) - .3, 2.55, 0, 0, 0, 90], {"shape": "screw", "n": 6, "R": 2.35, "c": .75, "t": .1, "pitch": 32, "hubR": .36, "hubH": .6}, {"blade": "iron", "hub": "iron"}), rod("shaft", "iron", .2, [X(.05) - .6, 2.55, 0], [X(.085), 2.55, 0], 10), plate("rudder", "bottom", [[X(.012), .3], [X(.012) + 2.0, .3], [X(.012) + 2.0, 4.5], [X(.012), 4.5]], .22, [0, 0, 0]), rod("rudderStock", "bottom", .14, [X(.012) + .7, 0, 0], [X(.012) + .7, 6.6, 0], 8), box("sternFrame2", "bottom", [X(.06) - X(.012), .28, .3], [(X(.06) + X(.012)) / 2, .14, 0]),
    ]
    return item("Early ocean steamer", "ship", "an iron screw steamer of the 1840s with sails, of the SS Great Britain type (launched 1843, to New York in 1845 in 14 days), the first iron ship to cross an ocean under a screw and then the largest afloat: 98 m long, 15.4 m beam, drawing 4.9 m -- a clipper's bow and a round gilded stern, black sides with a white band of sham gun ports, one tall funnel amidships, and six masts, the second square-rigged, the others with gaff sails (`set` full or furled) that a small crew could work; skylights over the saloons, boats in their davits, a double wheel aft, the six-bladed screw 4.7 m across",
        {"hull": "#1b1c1f", "bottom": "#7f2d27", "deck": "deck", "white": "#ece7d8", "wood": "pine", "gilt": "gilt", "glass": "window-glass", "funnel": "#1d1d1f", "black": "#111112", "iron": "iron", "brass": "brass", "rope": "#4a4034", "cloth": "canvas", "canvas": "canvas", "dark": "#33302c"}, parts, params={"set": {"pick": ["full", "full", "furled"]}},
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [X(.045) + 1.0, dk, 0]}, *[{**m, "data": {**m["data"], "over": 6}} for m in aboard(X(.56) + 4, dk, side(X(.56) + 4, 9.8))],
                 {"role": "moor", "at": [X(.87), dk, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [X(.07), dk, 0], "data": {"end": "stern"}}], era="1838-1875", region="the North Atlantic, Britain and Australia")


WHERE = "modern/sea/"
MADE = {"screw-steamer": screw_steamer}


def write_all():
    for name, make in MADE.items(): write(WHERE + name, make(), "sea")

GROUPS = {"sea": "sea"}
