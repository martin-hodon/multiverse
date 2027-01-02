"""THE WARSHIPS (2027-01-01; docs/modern.md): a battleship of the First World War's last building, a nuclear aircraft carrier, a guided
missile destroyer -- in the vehicle frame (the origin under the ship's middle, +x the bow, y up from the keel, +z starboard), out of the
fittings of steam.py and sea.py. A turret (`turret`) is drawn once and laid fore or aft; `turn` trains it, `gun` raises its guns.

Component written here: `deck-jet`, a carrier's aircraft in few triangles, its wings folded, for the ranks on the flight deck."""
import math
from kit import item, box, rod, lathe, loft, ring, sphere, sweep, plate, use, write, runs, panes, spaced, ladder, hinge, tube
from air import surface
from sea import C
from steam import Lines, hull_of, railing, room, aboard, portholes, screw, lifeboats
from merchant import anchors, bitts
from street import text3

GREYS = {"hull": {"pick": ["#6d747a", "#7c8388", "#5d666d"]}, "bottom": "#6f2a26", "white": "hull", "white2": "#565d62", "deck2": "#5b6166", "dark": "#26282b", "glass": "glass", "gunm": "#4a4f54", "machine": "#50565b", "lamp": "lamp", "bronze": "bronze", "rope": "#2c2e30"}


def side_rail(H, x0, x1, n, h=1.0):
    """a rail along both sides of the deck as the sheer runs"""
    xs = [x0 + (x1 - x0) * k / 24 for k in range(25)]; P = lambda x, d: [round(x, 2), round(H.sheer(x) + d, 3), round(H.half(x, H.sheer(x)) - .2, 3)]
    return [*[sweep(f"rail{k}", "white", [P(x, d) for x in xs], .028, sides=4, seg=1, mirror="z") for k, d in enumerate((h * .5, h))], box("railPost", "white", [.05, h, .05], [P(x0 + (x1 - x0) * k / n, h / 2) for k in range(n + 1)], mirror="z")]


# ---- THE BATTLESHIP ---------------------------------------------------------------------------------------------------
def gun_turret(id_, x, y, drop, aft=False):
    """a turret of two 15-inch guns on its armoured barbette, y its floor, `drop` the barbette's depth to the deck below"""
    s, top = (1 if aft else -1), 3.1
    guns = [*[lathe(f"barrel{k}", "gunm", [[.72, 0], [.7, 2.4], [.52, 2.6], [.5, 6.0], [.36, 12.2], [.4, 12.25], [.4, 12.7], [.2, 12.72], [.19, 12.0], [0, 12.0]], [4.0, 1.75, z, 0, 0, -90], sides=18, smooth=False) for k, z in enumerate((-1.25, 1.25))], *[lathe(f"blastBag{k}", "dark", [[.95, 0], [.8, .5]], [5.0, 1.75, z, 0, 0, -90], sides=16, caps=False) for k, z in enumerate((-1.25, 1.25))]]
    house = plate("house", "hull", [[5.6, -2.9], [5.6, 2.9], [3.2, 4.4], [-3.4, 4.6], [-6.4, 2.9], [-6.4, -2.9], [-3.4, -4.6], [3.2, -4.4]], top - .25, [0, top / 2 + .1, 0, 0, 90, 0])
    return [lathe(id_ + "Barbette", "hull", [[4.7, -drop], [4.7, -.1], [1.2, -.1], [1.2, .3], [0, .3]], [x, y, 0], sides=32, caps=False),
            hinge(id_, [0, 0, 0], [house, box("roofPlate", "white2", [8.0, .1, 6.6], [-1.4, top + .02, 0]), box("sightHood", "hull", [1.1, .5, .9], [[3.0, top + .2, z] for z in (-2.7, 2.7)]), box("rangefinder", "hull", [1.5, .8, 9.9], [-4.4, top + .1, 0]), box("rangefinderEnd", "dark", [.5, .4, 10.0], [-4.1, top + .1, 0]),
                                   box("port", "dark", [.1, 1.5, 1.3], [[5.62, 1.75, z] for z in (-1.25, 1.25)]), box("ladderRung", "white2", [.06, .06, .5], [-6.45, 0, 1.6], along={"n": 7, "from": [0, .6, 0], "to": [0, 2.9, 0]}),
                                   hinge("guns", [4.6, 1.75, 0], guns, axis=(0, 0, 1), max_=20, by="gun")], max_=90 * s, by="turn", at=[x, y, 0, 180 if aft else 0, 0, 0])]


def tripod_mast(id_, x, y, h, top, spread=5.0, aft=-1):
    """a tripod mast: the post and two legs raked `aft`, its spotting top, the pole above it with its yard"""
    return [rod(id_, "hull", .55, [x, y, 0], [x, y + h, 0], 12, r1=.45), rod(id_ + "Leg", "hull", .4, [x + aft * spread * 1.3, y, spread * .7], [x, y + h - .6, .35], 10, mirror="z"), box(id_ + "Top", "hull", [4.4, 2.1, 4.6], [x, y + h + 1.0, 0], round=.3), box(id_ + "TopGlass", "dark", [4.46, .5, 4.66], [x, y + h + 1.55, 0]), box(id_ + "TopRoof", "white2", [4.9, .15, 5.0], [x, y + h + 2.1, 0]),
            rod(id_ + "Pole", "hull", .2, [x - 1.0, y + h + 2.1, 0], [x - 1.0, y + h + top, 0], 8, r1=.09), rod(id_ + "Yard", "hull", .1, [x - 1.0, y + h + top * .62, -5.2], [x - 1.0, y + h + top * .62, 5.2], 6), *[rod(f"{id_}Halyard{k}", "rope", .02, [x - 1.0, y + h + top * .62, z], [x - 3.0, y + 4, z * 1.1], 3, mirror="z") for k, z in enumerate((2.5, 4.8))]]


def battleship():
    # A FAST BATTLESHIP OF 1912-1940, the Queen Elizabeth type (launched 1913-15, in both world wars): 196 m, 27.6 m beam, 9.3 m draught, 33,000
    # t, 24 knots; eight 15-inch guns in four turrets, the inner pair firing over the outer; the forecastle deck carried aft past the third turret.
    L, B, D, WL = 196.0, 27.6, 14.6, 9.3
    step = 9 / 44
    H = Lines(L, B, D, WL, [[0, .1], [.03, .32], [.1, .62], [.2, .88], [.32, 1], [.6, 1], [.74, .84], [.87, .5], [.95, .22], [1, .02]], [[0, .2], [.12, .5], [.3, .92], [.64, .92], [.82, .5], [1, .2]], [[0, 7.4], [.05, 3.6], [.1, 0], [.97, 0], [1, 1.2]],
              [[0, 14.8], [step, D], [step + 1 / 44, 17.2], [.7, 17.3], [1, 19.3]])
    fd, x_step = 17.15, H.X0 + (step + 1 / 44) * L          # (the forecastle deck; where it begins)
    fx = lambda x: H.sheer(x) - .05
    sh = fd + 2.5                                            # (the shelter deck)
    fw = H.half(x_step, D) - .25
    casemates = [30.0, 23.0, 16.0, 9.0, 2.0, -5.0]
    at = lambda x, y, o: [round(x, 2), round(y, 2), round(H.half(x, y) + o, 3), round(H.yaw(x, y), 1), 0, 0]
    oval = lambda id_, x, h, rake: [lathe(id_, "hull", [[1, 0], [1, h]], [x, sh, 0, 0, 0, rake], sides=26, caps=False, stretch=[3.0, 1, 2.0]), lathe(id_ + "Cap", "dark", [[1.0, h], [1.05, h], [1.05, h + 1.7], [.95, h + 1.7], [.95, h + .6], [0, h + .6]], [x, sh, 0, 0, 0, rake], sides=26, stretch=[3.0, 1, 2.0], caps=False), lathe(id_ + "Band", "white2", [[1.0, 0], [1.05, 0], [1.05, .25], [1.0, .25]], [[x, sh + y, 0, 0, 0, rake] for y in (.0, h * .5)], sides=26, caps=False, stretch=[3.0, 1, 2.0]),
                                     *[rod(f"{id_}Pipe{k}", "hull", .16, [x + d, sh, 1.9], [x + d, sh + h - .6, 1.9], 8, mirror="z") for k, d in enumerate((-1.0, 1.0))]]
    light = lambda id_, places: [rod(id_ + "Post", "hull", .12, [0, 0, 0], [0, 1.0, 0], 8, at=places), lathe(id_, "hull", [[0, -.5], [.55, -.5], [.62, .45], [.55, .45]], [[x, y + 1.5, z, -90 if z > 0 else 90, 0, -90] for x, y, z in places], sides=14), lathe(id_ + "Lens", "lamp", [[.55, .42], [0, .42]], [[x, y + 1.5, z, -90 if z > 0 else 90, 0, -90] for x, y, z in places], sides=14)]
    parts = [
        *hull_of(H, [{"y": D - .05, "from": .012, "to": step + 1 / 44, "material": "deck", "under": False}, {"y": fd, "from": step + 1 / 44 - 1e-4, "to": .97, "material": "deck", "under": False}], stations=44, rail=.1, railMaterial="hull"),
        loft("blister", "bottom", [[-58, .2, 4.0, 6.5], [-46, 1.1, 2.4, 9.0], [36, 1.1, 2.4, 9.0], [50, .2, 4.0, 6.5]], 1.0, seg=2, at=[0, 0, 13.2], mirror="z"), box("bilgeKeel", "bottom", [70.0, .7, .1], [-5, 1.2, 12.3, 0, 45, 0], mirror="z"),
        *[box("bulkF", "hull", [.2, 2.4, fw - .7], [x_step, D + 1.25, (fw + .7) / 2], mirror="z"), box("bulkLintel", "hull", [.2, .45, 1.4], [x_step, D + 2.25, 0])], *ladder("quarterLadder", "deck2", (x_step - 4.0, D), (x_step, fd), 6.0),
        *portholes("light", H, [44 + 4.0 * j for j in range(11)], 14.6, .2), *portholes("lightAft", H, [-88 + 4.0 * j for j in range(9)], 12.4, .2),
        # (the main armament)
        *gun_turret("turretA", 50.0, fx(50) + 1.2, 1.4), *gun_turret("turretB", 35.5, fd + 4.6, 4.8), *gun_turret("turretX", -38.0, fd + 4.2, 4.4, True), *gun_turret("turretY", -54.5, D + 1.2, 1.4, True),
        # (the 6-inch battery: each gun in its casemate under the forecastle deck, its shield standing out of the side)
        lathe("casemate", "hull", [[1.7, 0], [1.7, 2.3], [0, 2.3]], [[x, 14.3, round(H.half(x, 15) - .75, 3)] for x in casemates], sides=18, mirror="z"), rod("battery", "gunm", .16, [0, 0, 0], [4.9, .25, 0], 10, r1=.1, at=[[x + .9, 15.4, round(H.half(x, 15) + .45, 3), -28, 0, 0] for x in casemates], mirror="z"), box("batteryPort", "dark", [.3, .7, 1.1], [[x + 1.18, 15.4, round(H.half(x, 15) + .32, 3), -28, 0, 0] for x in casemates], mirror="z"),
        # (the shelter deck between the turrets; the conning tower, the bridges about the foot of the foremast)
        loft("shelter", "hull", [[-31.0, 4.0, fd, sh], [-28.0, 7.6, fd, sh], [24.0, 7.6, fd, sh], [28.0, 4.0, fd, sh]], .1, seg=1), box("shelterDoor", "white2", [.9, 1.9, .08], [[x, fd + 1.0, 7.62] for x in (-20, -4, 12)], mirror="z"), *panes("shelterLight", "glass", "z", 7.61, spaced(-26, 22, 15, .5), (fd + 1.3, fd + 1.8), t=.06, mirror="z"),
        lathe("conningTower", "hull", [[2.6, 0], [2.6, 4.6], [2.3, 4.9], [0, 4.9]], [25.2, sh, 0], sides=24), lathe("conningSlit", "dark", [[2.64, 3.9], [2.64, 4.2]], [25.2, sh, 0], sides=24, caps=False), lathe("armouredHood", "hull", [[1.7, 0], [1.7, 1.5], [0, 1.7]], [25.2, sh + 4.9, 0], sides=18), box("hoodFinder", "hull", [1.0, .8, 5.2], [25.2, sh + 5.8, 0]),
        box("bridgeBase", "hull", [8.0, 5.4, 9.0], [17.4, sh + 2.7, 0]), box("bridgeMid", "hull", [7.0, 2.6, 8.0], [17.6, sh + 6.7, 0]), *[box(f"bridgeDeck{k}", "deck2", d, p) for k, (d, p) in enumerate((([10.0, .16, 15.0], [17.8, sh + 5.4, 0]), ([9.0, .16, 13.0], [17.8, sh + 8.0, 0])))], *panes("bridgeWin", "glass", "x", 21.11, spaced(-3.7, 3.7, 7, .8, ends=True), [(sh + 6.6, sh + 7.5)], t=.08), *panes("bridgeWinS", "glass", "z", 4.01, spaced(14.6, 20.6, 5, .8, ends=True), [(sh + 6.6, sh + 7.5)], t=.08, mirror="z"), *panes("baseLight", "glass", "z", 4.51, spaced(14, 20.6, 4, .5), [(sh + 1.3, sh + 1.9), (sh + 3.8, sh + 4.4)], t=.06, mirror="z"),
        *[p for k, (y, w, x0, x1) in enumerate(((sh + 5.48, 7.4, 12.9, 22.7), (sh + 8.08, 6.4, 13.4, 22.2))) for p in (box(f"screen{k}", "hull", [.08, 1.1, 2 * w], [x1, y + .55, 0]), *railing(f"wingRail{k}", "hull", [((x0, w), (x1, w)), ((x0, w), (x0, 0))], y, mirror="z"))], box("bridgeProp", "hull", [.25, 5.4, .25], [[x, sh + 2.7, 6.8] for x in (14.5, 21)], mirror="z"), box("compassHouse", "hull", [3.2, 2.1, 3.6], [19.4, sh + 9.1, 0]), box("compassGlass", "glass", [3.26, .7, 3.66], [19.4, sh + 9.5, 0]),
        *tripod_mast("foremast", 15.0, sh, 21.0, 13.0, aft=-1), box("director", "hull", [2.6, 1.9, 3.0], [15.0, sh + 24.0, 0]), *oval("foreFunnel", 6.0, 15.5, 0), *oval("aftFunnel", -7.5, 14.5, 0), *tripod_mast("mainmast", -19.5, sh, 15.5, 15.0, aft=1),
        *light("searchF", [(10.8, sh + 5.5, 3.6), (10.8, sh + 5.5, -3.6), (-1.0, sh + 3.9, 3.6), (-1.0, sh + 3.9, -3.6)]), box("lightStage", "hull", [3.2, 5.4, 2.0], [11.2, sh + 2.75, 3.6], mirror="z"), box("lightStageA", "hull", [3.0, 3.8, 2.0], [-1.0, sh + 1.95, 3.6], mirror="z"),
        *[box("aftControl", "hull", [5.0, 4.6, 5.0], [-27.0, sh + 2.3, 0]), box("aftFinder", "hull", [1.0, .9, 5.4], [-27.0, sh + 5.1, 0]), lathe("aftHood", "hull", [[1.5, 0], [1.5, 1.2], [0, 1.4]], [-27.0, sh + 4.6, 0], sides=16)],
        # (the high-angle guns on the shelter deck, the boats and the boom that lifts them)
        lathe("aaFoot", "hull", [[.7, 0], [.4, .3], [.35, 1.2], [0, 1.2]], [[x, sh, 5.9] for x in (-11.5, -15.5)], sides=12, mirror="z"), rod("aaGun", "gunm", .11, [-.8, 1.35, 0], [2.6, 3.0, 0], 8, at=[[x, sh, 5.9, -40, 0, 0] for x in (-11.5, -15.5)], mirror="z"), box("aaShield", "hull", [.1, 1.4, 1.5], [[x + .35, sh + 1.3, 6.2, -40, 0, 0] for x in (-11.5, -15.5)], mirror="z"),
        *lifeboats([-22.5, 1.0], sh, 6.0, l=8.0), rod("boom", "hull", .22, [-18.6, sh + 2.0, 0], [-4.0, sh + 12.5, 0], 8, r1=.14), rod("boomTopping", "rope", .04, [-19.2, sh + 15, 0], [-4.0, sh + 12.5, 0], 4),
        # (the forecastle: anchors, cable and capstans, the breakwater; aft the ensign staff; the rails)
        *anchors(H, 84.0, 16.6, h=4.0), lathe("capstan", "machine", [[1.0, 0], [.7, .25], [.55, .9], [.95, 1.2], [.95, 1.4], [0, 1.5]], [[72.0, fd, z] for z in (-2.3, 2.3)] + [[-74.0, D, 0]], sides=18), rod("cable", "dark", .16, [72.4, fd + .2, 3.0], [83.4, fd + .2, H.half(84, fd) - .9], 6, mirror="z"), box("breakwater", "hull", [.15, 1.0, 7.4], [62.9, fd + .5, 3.45, 20, 0, 0], mirror="z"),
        *bitts([(78, 2.6), (40, 11.3), (-20, 12.3)], fd, r=.25, h=.8), *bitts([(-80, 5.4), (-62, 9.6)], D, r=.25, h=.8, id_="sternBitt"), *side_rail(H, -96, x_step - 5.5, 18), *[{**p, "id": "f" + p["id"]} for p in side_rail(H, x_step, 94, 66)],
        rod("ensignStaff", "hull", .1, [-96.5, D, 0], [-98.6, D + 7.5, 0], 8), rod("jackStaff", "hull", .08, [96.4, fx(96), 0], [96.9, fx(96) + 5.0, 0], 8), box("skylight", "white2", [2.6, .9, 1.8], [[x, D + .42, 0] for x in (-68.5, -79.5)]), lathe("hatch", "white2", [[.7, 0], [.7, .5], [0, .55]], [[x, fd, z] for x, z in ((66, 0), (-31.5, 9.0), (-31.5, -9.0))], sides=14),
        *screw("screwIn", -80.0, 3.1, 3.4, 1.9, 3, .28, 14), *screw("screwOut", -72.0, 3.5, 7.6, 1.9, 3, .28, 16), box("shaftBracket", "bottom", [.5, 4.2, .25], [[-79.0, 4.8, 3.4], [-71.0, 5.2, 7.6]], mirror="z"), plate("rudder", "bottom", [[-90.5, 1.0], [-84.6, .6], [-84.6, 7.2], [-90.0, 7.2]], .5, [0, 0, 1.7], mirror="z"),
    ]
    return item("Battleship", "ship", "a battleship of the Queen Elizabeth type (launched 1913-15, in action at Jutland and again until 1945): 196 m long, 27.6 m beam, 33,000 tonnes at 24 knots on oil fuel -- eight 15-inch guns in four turrets, two forward and two aft, the inner firing over the outer, each shell of 880 kg thrown 20 km and more; the 6-inch battery in casemates along the side, the armoured conning tower, the bridges round a tripod foremast with its spotting top, two funnels, searchlights, boats; bulges against torpedoes below the water, four screws; `turn` -1..1 trains the turrets on a broadside, `gun` raises the guns",
        {**GREYS, "canvas": "canvas", "deck": "deck"}, parts, params={"turn": 0, "gun": 0},
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [19.0, sh + 8.1, 0]}, *[{**m, "data": {**m["data"], "over": 9}} for m in aboard(42.0, fd, round(H.half(42, 17), 2))],
                 {"role": "moor", "at": [78, fd, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-80, D, 0], "data": {"end": "stern"}}], era="1912-1948")


# ---- THE AIRCRAFT CARRIER ---------------------------------------------------------------------------------------------
def deck_jet():
    # A CARRIER'S STRIKE FIGHTER (the F/A-18 type) as it stands in the ranks: 17 m long, 5 m high, its outer wings folded up
    body = [[-6.6, .95, 1.5, 2.5, .8], [-3, 1.25, 1.35, 2.6, .9], [1.5, 1.15, 1.35, 2.7, .6], [4.2, .55, 1.45, 2.6, .4], [7.0, .34, 1.55, 2.25, .25], [9.0, .03, 1.75, 1.85, .03]]
    return item("Deck jet", "components", "a carrier's strike fighter in few triangles, for the ranks on a flight deck: 17 m long, twin canted fins, its outer wings folded up (`fold` 0 spread)",
        {"jskin": "#8d949a", "jdark": "#33373b", "jglass": "glass", "jgear": "plastic-white"}, [
            loft("body", "jskin", body, .25, seg=2, corner=2), loft("canopy", "jglass", [[2.0, .3, 2.5, 2.7], [3.2, .42, 2.4, 3.25, .2], [5.0, .3, 2.3, 2.5, .2]], .1, seg=2, corner=2),
            surface("wing", "jskin", [(0, 1.6, -3.0, .12), (1.2, 5.0 - 3.4, -3.0, .1), (4.1, -.4, -3.1, .07)], 2.35, 0, mirror="z"), surface("strake", "jskin", [(0, 4.6, 0, .05), (1.3, 1.4, 0, .05)], 2.35, 0, mirror="z"),
            surface("wingUp", "jskin", [(0, -.4, -3.1, .07), (2.0, -1.5, -3.2, .04)], 2.35, 100, z=4.05, mirror="z", when="fold"), surface("wingOut", "jskin", [(0, -.4, -3.1, .07), (2.0, -1.5, -3.2, .04)], 2.35, 0, z=4.05, mirror="z", when={"fold": [0]}),
            surface("fin", "jskin", [(0, -2.6, -5.4, .07), (2.6, -4.9, -6.3, .03)], 2.45, 70, z=.85, mirror="z"), surface("stab", "jskin", [(0, -5.4, -7.6, .06), (2.4, -7.0, -8.3, .03)], 1.9, 0, z=.9, mirror="z"), lathe("nozzle", "jdark", [[.5, 0], [.42, -.9], [0, -.5]], [-6.5, 2.0, .5, 0, 0, -90], sides=10, mirror="z"), box("intake", "jdark", [.1, .7, .6], [1.3, 1.9, 1.08], mirror="z"),
            rod("noseLeg", "jgear", .07, [5.0, .2, 0], [4.8, 1.6, 0], 6), rod("mainLeg", "jgear", .08, [-1.7, .35, 1.5], [-1.2, 1.6, .9], 6, mirror="z"), lathe("noseWheel", "jdark", [[0, -.2], [.27, -.2], [.27, .2], [0, .2]], [5.0, .27, 0, 0, 90, 0], sides=10), lathe("mainWheel", "jdark", [[0, -.14], [.38, -.14], [.38, .14], [0, .14]], [-1.7, .38, 1.55, 0, 90, 0], sides=10, mirror="z"),
        ], params={"fold": 1}, era="1980-2030")


def aircraft_carrier():
    # A NUCLEAR AIRCRAFT CARRIER OF THE NIMITZ TYPE (1975-): 333 m, 41 m beam at the water, 77 m over the flight deck, 11.3 m draught, 100,000 t, 5,000 people
    # and seventy aircraft; the landing deck turned 9 degrees to port, four steam catapults, four lifts at the deck's edge, the island far to starboard.
    L, B, WL, hd, fd = 325.0, 41.0, 11.3, 24.0, 30.9        # (the hull's top under the galleries; the flight deck)
    H = Lines(L, B, hd, WL, [[0, .62], [.04, .76], [.14, .94], [.26, 1], [.66, 1], [.8, .8], [.92, .42], [.98, .16], [1, .05]], [[0, .55], [.2, .85], [.68, .92], [.86, .5], [1, .25]], [[0, 9.5], [.06, 4.0], [.12, 0], [.975, 0], [1, 1.5]], [[0, hd], [1, hd]])
    stbd = [[166.5, 9.5], [162, 11.5], [138, 18.5], [104, 20.5], [98, 32.0], [-118, 34.0], [-126, 31.0], [-146, 27.0], [-166.5, 26.0]]
    port = [[-166.5, -17.0], [-146, -22.5], [-112, -32.0], [-60, -36.5], [22, -42.8], [36, -40.0], [52, -24.0], [100, -21.0], [138, -18.5], [162, -11.5], [166.5, -9.5]]
    a9 = 9.05; u = (math.cos(math.radians(a9)), -math.sin(math.radians(a9)))
    strip = lambda s, o: [round(-158.0 + s * u[0] - o * u[1], 2), round(1.5 + s * u[1] + o * u[0], 2)]   # (a place on the landing deck: s along it, o to its right)
    mark = lambda id_, mat, size, s, o, h=.03: box(id_, mat, [size[0], h, size[1]], [strip(s, o)[0], fd + h / 2, strip(s, o)[1], a9, 0, 0])
    lifts = [(74.0, 27.0), (41.0, 27.6), (-62.0, 28.6), (-88.0, -28.5)]
    cats = [(112.0, 7.6, -1.5), (112.0, -7.6, 2.2), (-4.0, -24.5, 7.0), (-9.0, -33.0, 5.0)]
    J = lambda x, z, yaw: [x, fd, z, yaw, 0, 0]
    ranks = [J(97.0 - 9.5 * k, 21.2, 128) for k in range(7) if k not in (2, 5)] + [J(-88.0 - 9.5 * k, 23.8, 128) for k in range(6)] + [J(-140.0 + 9.0 * k, -14.5 - 1.0 * k, 40) for k in range(3)]
    ix, iz = -22.0, 27.5                                    # (the island)
    I = lambda y0, y1, x0, x1, w, mat="hull", id_="island", z=iz: box(id_, mat, [x1 - x0, y1 - y0, w], [ix + (x0 + x1) / 2, fd + (y0 + y1) / 2, z])
    catwalk = lambda id_, a, b, s: box(id_, "deck2", [math.dist(a, b), .12, 1.6], [(a[0] + b[0]) / 2, fd - 1.5, (a[1] + b[1]) / 2 + s * .75, round(-math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), 2), 0, 0])
    phalanx = lambda ats: [lathe("ciwsFoot", "hull", [[.9, 0], [.9, .5], [.6, .9], [.6, 1.4], [0, 1.4]], ats, sides=14), lathe("ciwsDome", "dome", [[.62, 1.3], [.62, 3.0], [.45, 3.5], [0, 3.7]], ats, sides=14), rod("ciwsGun", "gunm", .12, [.3, 1.9, 0], [1.9, 2.0, 0], 8, at=ats)]
    parts = [
        *hull_of(H, [], stations=44), loft("bulb", "bottom", [[150, 2.6, .6, 8.6], [158, 2.8, 1.0, 8.8], [166, 2.3, 1.8, 8.0], [169.0, .8, 3.8, 6.0]], 2.0, seg=3, corner=4),
        # (the hull spreading under the flight deck; the sponson that carries the angled deck; the lifts' openings in the hangar's side)
        loft("gallery", "hull", [[-162.4, 12.6, hd - 2.5, fd - 1.1, 17.0], [-140, 17.6, hd - 2.5, fd - 1.1, 22.0], [-110, 20.3, hd - 3, fd - 1.1, 30.0], [96, 20.3, hd - 3, fd - 1.1, 29.0], [101, 16.9, hd - 2.5, fd - 1.1, 19.5], [136, 11.4, hd - 2, fd - 1.1, 17.0], [160, 3.2, hd - 1.5, fd - 1.1, 10.8]], .05, seg=1, corner=1),
        loft("angleSponson", "hull", [[-104, 1.0, hd, fd - 1.1, 2.4], [-60, 2.6, hd - 2, fd - 1.1, 6.5], [20, 3.0, hd - 2, fd - 1.1, 12.0], [34, 2.6, hd - 2, fd - 1.1, 9.5], [48, .6, hd + 2, fd - 1.1, 2.0]], .05, seg=1, corner=1, at=[0, 0, -28.5]),
        *[box(f"hangarDoor{k}", "dark", [21.0, 7.6, 1.0], [x, fd - 5.6, math.copysign(24.5, z)]) for k, (x, z) in enumerate(lifts)], *[box(f"liftRail{k}", "hull", [.6, 8.4, 8.5], [x + d, fd - 5.3, math.copysign(26.5, z)]) for k, (x, z) in enumerate(lifts) for d in (-10.6, 10.6)],
        # (the flight deck, its markings: the landing strip's lines, the centre dashes, the foul line, the catapults' tracks with their blast shields, the wires, the lifts' yellow edges)
        plate("flightDeck", "deck", stbd + port, 1.2, [0, fd - .6, 0, 0, 90, 0]), plate("roundDown", "rounddown", [[-166.4, fd], [-168.2, fd - .5], [-168.8, fd - 1.5], [-166.4, fd - 1.2]], 42.0, [0, -.02, 4.5]),
        *[mark(f"edgeLine{k}", "line", (196.0, .5), 102.0, o) for k, o in enumerate((-12.2, 12.2))], mark("threshold", "line", (.8, 24.0), 5.0, 0), *[mark(f"dash{k}", "line", (7.0, .6), 12.0 + 12.4 * k, 0, .035) for k in range(16)], *[mark(f"ladderLine{k}", "yellow", (.35, 2.6), 62 + 9.0 * k, o, .03) for k in range(4) for o in (-15.0,)],
        *[rod(f"wire{k}", "dark", .05, *[[strip(40.0 + 12.0 * k, o)[0], fd + .09, strip(40.0 + 12.0 * k, o)[1]] for o in (-14.5, 14.5)], 5) for k in range(4)], *[box(f"wireSheave{k}", "machine", [.9, .2, .9], [strip(40.0 + 12.0 * k, o)[0], fd + .08, strip(40.0 + 12.0 * k, o)[1], a9, 0, 0]) for k in range(4) for o in (-14.8, 14.8)],
        *[p for k, (x, z, y_) in enumerate(cats) for p in (box(f"catapult{k}", "dark", [92.0, .03, .5], [x, fd + .02, z, y_, 0, 0]), box(f"catEdge{k}", "line", [92.0, .025, .14], [[x, fd + .015, z + d, y_, 0, 0] for d in (-.75, .75)]), box(f"shield{k}", "white2", [.3, 3.6, 9.5], [x - 52.0 * math.cos(math.radians(y_)), fd + 1.3, z + 52.0 * math.sin(math.radians(y_)), y_, 0, 42]))],
        *[p for k, (x, z) in enumerate(lifts) for p in (box(f"liftSeam{k}", "yellow", [20.4, .03, .22], [[x, fd + .018, z + s * 7.0 * 1 - math.copysign(1.0, z)] for s in (-1,)] if z > 0 else [[x, fd + .018, z + 7.0]]), box(f"liftEnd{k}", "yellow", [.22, .03, 13.0], [[x + d, fd + .018, z - math.copysign(.9, z)] for d in (-10.2, 10.2)]))],
        *[p for right, up, org in (((0, 0, -1), (-1, 0, 0), [150.0, fd, 0]),) for p in text3("bowNumber", "line", "68", 11.0, org, right, up, (0, 1, 0), weight=.16, depth=.06)],
        *[catwalk(f"walkS{k}", a, b, 1) for k, (a, b) in enumerate(zip(stbd[1:], stbd[2:])) if math.dist(a, b) > 12 and k not in (3,)], *[catwalk(f"walkP{k}", a, b, -1) for k, (a, b) in enumerate(zip(port, port[1:])) if math.dist(a, b) > 12],
        # (the island: the block, the bridges with their slanting glass, the stack of radars, the mast)
        I(0, 11.5, -16.0, 13.5, 8.0), I(11.5, 16.5, -12.0, 12.0, 8.6, id_="island2"), I(16.5, 21.0, -6.0, 10.5, 9.6, id_="island3"), I(21.0, 24.6, -4.0, 8.0, 7.6, id_="island4"), I(11.45, 11.65, -16.4, 15.2, 10.6, "deck2", "islandDeck"), I(16.4, 16.6, -12.4, 13.4, 11.2, "deck2", "islandDeck2"), I(20.9, 21.1, -7.0, 11.5, 11.0, "deck2", "islandDeck3"),
        *[box(f"bridgeGlass{k}", "glass", d, p) for k, (d, p) in enumerate((([.1, 1.3, 8.2], [ix + 12.05, fd + 14.6, iz]), ([23.0, 1.3, 8.7], [ix, fd + 14.6, iz]), ([.1, 1.4, 9.2], [ix + 10.55, fd + 19.3, iz]), ([15.5, 1.4, 9.7], [ix + 2.2, fd + 19.3, iz]), ([10.0, 1.3, 7.7], [ix + 2.0, fd + 23.2, iz])))], *[p for s in (1, -1) for p in text3(f"islandNo{s}", "line", "68", 5.5, [ix - 1.5, fd + 7.2, iz + s * 4.0], (s, 0, 0), (0, 1, 0), (0, 0, s), weight=.16, depth=.08)], box("islandDoor", "dark", [1.0, 2.0, .1], [[ix + d, fd + 1.0, iz - 4.0] for d in (-10, 8)]),
        rod("mast", "hull", .75, [ix - 2, fd + 24.5, iz], [ix - 2, fd + 41.0, iz], 12, r1=.4), *[box(f"mastYard{k}", "hull", [.35, .35, w], [ix - 2, fd + y, iz]) for k, (w, y) in enumerate(((11.0, 31.0), (8.0, 35.0), (5.0, 38.5)))], box("flatRadar", "dark", [.6, 4.6, 7.6], [ix + 3.6, fd + 28.2, iz, 20, 0, 0]), rod("flatRadarPost", "hull", .35, [ix + 3.4, fd + 24.5, iz], [ix + 3.4, fd + 28.2, iz], 10), box("barRadar", "dark", [.5, .5, 6.0], [ix - 1.3, fd + 36.2, iz, 70, 0, 0]), sphere("dome", "dome", 1.5, [[ix - 9.0, fd + 17.7, iz - 2.2], [ix - 9.0, fd + 17.7, iz + 2.2], [ix + 6.0, fd + 25.6, iz + 2.4]], sides=16), sphere("mastLamp", "lamp", .35, [ix - 2, fd + 41.2, iz], sides=8),
        lathe("aftMast", "hull", [[1.1, 0], [.6, 21.0], [0, 21.0]], [ix - 24.0, fd, iz + .8], sides=14), box("aftRadar", "dark", [.7, 3.4, 7.0], [ix - 24.0, fd + 22.4, iz + .8, -35, 0, 0]),
        # (the ranks on deck, a plane on the bow catapult; the deck crane and the tractors)
        use("jet", C + "deck-jet", ranks), use("jetOnCat", C + "deck-jet", [[69.0, fd, 8.7, cats[0][2], 0, 0]], {"fold": 0}), box("tractor", "yellow", [3.4, 1.0, 1.8], [J(-20, 16.5, 0)[:1] + [fd + .75, 16.5, 30, 0, 0], [20, fd + .75, 15.0, 10, 0, 0], [-60, fd + .75, 14.0, 80, 0, 0]]), lathe("tractorWheel", "dark", [[0, -1.0], [.38, -1.0], [.38, 1.0], [0, 1.0]], [[x + d * math.cos(math.radians(y)), fd + .38, z - d * math.sin(math.radians(y)), y, 90, 0] for x, z, y in ((-20, 16.5, 30), (20, 15.0, 10), (-60, 14.0, 80)) for d in (-1.1, 1.1)], sides=10),
        # (the guns and missiles on their sponsons, whip aerials; the stern's openings, anchors, four screws and two rudders)
        box("sponson", "hull", [7.0, 1.0, 6.0], [[118, fd - 3.2, 19.5], [118, fd - 3.2, -19.5], [-150, fd - 3.2, 24.5], [-150, fd - 3.2, -21.5]]), *phalanx([[118, fd - 2.7, 20.9, 0, 0, 0], [118, fd - 2.7, -20.9, 0, 0, 0]]), box("launcherFoot", "hull", [1.4, 1.0, 1.4], [[-150, fd - 2.3, 26.3], [-150, fd - 2.3, -23.3]]), box("launcher", "dome", [2.6, 1.6, 2.6], [[-150, fd - 1.0 - .2, 26.3, 180, 0, 20], [-150, fd - 1.2, -23.3, 180, 0, 20]]),
        rod("whip", "white2", .09, [0, fd - 1.4, 0], [0, fd + 9.0, 0], 5, at=[[x, 0, z] for x, z in ((126, 22.0), (-132, 31.5), (-128, -29.0))]), box("sternOpening", "dark", [.3, 4.0, 5.0], [[-162.45, hd + 1.2, z] for z in (-7.0, 0, 7.0)]), box("sternGallery", "deck2", [1.6, .2, 25.0], [-163.1, hd - 1.2, 0]), *railing("galleryRail", "white", [((-163.8, -12.4), (-163.8, 12.4))], hd - 1.1),
        *anchors(H, 148.0, 19.0, h=5.2), rod("bridle", "hull", .5, [158, fd - .7, 7.6], [169.5, fd - .9, 7.6], 8, mirror="z"), *screw("screwIn", -134.0, 4.6, 5.0, 3.2, 5, .5, 26), *screw("screwOut", -122.0, 4.9, 12.0, 3.2, 5, .5, 26), box("rudder", "bottom", [6.5, 8.6, .9], [-143.0, 5.6, 5.0], mirror="z"), box("shaftBracket", "bottom", [.8, 5.0, .4], [[-131.5, 6.8, 5.0], [-119.5, 7.0, 12.0]], mirror="z"),
    ]
    return item("Aircraft carrier", "ship", "a nuclear-powered aircraft carrier of the Nimitz type (since 1975): 333 m long, 41 m in beam at the water and 77 m across the flight deck, 100,000 tonnes, some 5,000 people and up to seventy aircraft -- the landing deck turned nine degrees to port so that a plane that misses the four arresting wires can go round again, four steam catapults with their blast shields, four lifts at the deck's edge up from the hangar, the island far over to starboard with its bridges, radars and mast; strike fighters ranked with folded wings, gun and missile mounts on sponsons, four screws",
        {**GREYS, "deck": "#3d4143", "rounddown": "#3b3f41", "line": "paint-white", "yellow": "paint-yellow", "dome": "plastic-white"}, parts,
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [ix + 9.5, fd + 11.7, iz]}, *[{"role": "gangplank", "at": [x, fd, z, -90 * s], "data": {"side": side, "deck": fd, "over": 8}} for side, s, x, z in (("starboard", 1, 5.0, 33.0), ("port", -1, 5.0, -41.0))],
                 {"role": "moor", "at": [150, fd - 2, 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-163, hd - 1, 0], "data": {"end": "stern"}}], era="1975-2030")


# ---- THE DESTROYER ----------------------------------------------------------------------------------------------------
def destroyer():
    # A GUIDED MISSILE DESTROYER OF THE ARLEIGH BURKE TYPE (1991-; this later form with a hangar 2000-): 155 m, 20 m beam, 9.4 m draught at the sonar dome, 9,200
    # t, 30 knots; the slanted sides and flat faces that scatter radar, the four fixed eight-sided radar faces on the deckhouse, 96 missiles upright in the deck.
    L, B, D, WL = 155.0, 20.0, 12.4, 6.6
    H = Lines(L, B, D, WL, [[0, .78], [.06, .88], [.2, .98], [.36, 1], [.56, 1], [.72, .82], [.86, .48], [.95, .2], [1, .02]], [[0, .55], [.2, .5], [.5, .5], [.8, .22], [1, .1]], [[0, 4.6], [.12, 2.4], [.3, .3], [.45, 0], [.93, 0], [.97, 1.8], [1, 8.0]], [[0, D], [.55, D], [.8, 13.6], [1, 16.2]])
    d = D - .05
    fx = lambda x: H.sheer(x)
    dh = d + 9.0                                             # (the forward deckhouse's roof)
    fore = [[10.0, 8.2, d - .1, dh, 6.6], [29.0, 8.2, d - .1, dh, 6.6], [33.6, 4.0, d + .2, dh, 2.6]]
    octagon = [[1.85 * math.cos(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5)), 1.85 * math.sin(math.radians(22.5 + 45 * k)) / math.cos(math.radians(22.5))] for k in range(8)]
    face = lambda id_, x, y, z, yaw, tilt=0: plate(id_, "panel", octagon, .18, [x, y, z, yaw, tilt, 0], mirror="z")
    stack = lambda id_, x, y, h: [loft(id_, "hull", [[x - 4.4, 3.2, y, y + h - .6, 2.3], [x - 3.4, 3.5, y, y + h, 2.5], [x + 2.6, 3.5, y, y + h, 2.5], [x + 4.4, 3.0, y, y + h - 1.4, 2.0]], .15, seg=1), box(id_ + "Top", "dark", [5.4, .25, 4.2], [x - .4, y + h + .06, 0]), rod(id_ + "Pipe", "dark", .6, [x - 2.2, y + h, 0], [x - 2.5, y + h + 1.5, 0], 12, at=[[dx, 0, z] for dx in (0, 2.4) for z in (-1.0, 1.0)]), box(id_ + "Louvre", "white2", [4.6, 1.5, 6.2], [x - .3, y + h * .42, 0])]
    cells = lambda id_, x, y, nx, nz: [box(id_ + "Plinth", "white2", [nx * 1.25 + .6, .36, nz * 1.25 + .5], [x, y + .16, 0]), box(id_, "hull", [1.05, .1, 1.05], [[round(x + (i - (nx - 1) / 2) * 1.25, 3), y + .38, round((j - (nz - 1) / 2) * 1.25, 3)] for i in range(nx) for j in range(nz)])]
    illum = lambda id_, x, y, yaw: [lathe(id_ + "Foot", "hull", [[.8, 0], [.6, .3], [.6, 1.0], [0, 1.0]], [x, y, 0], sides=14), lathe(id_, "panel", [[0, 0], [.8, .1], [1.15, .5], [1.2, .5], [.85, -.1], [0, -.3]], [x, y + 1.75, 0, yaw, 0, -68], sides=18), box(id_ + "Arm", "hull", [.5, 1.0, 1.9], [x, y + 1.3, 0])]
    ciws = lambda x, y, yaw: [lathe("ciwsFoot", "hull", [[.9, 0], [.9, .5], [.6, .9], [.6, 1.4], [0, 1.4]], [x, y, 0], sides=14), lathe("ciwsDome", "dome", [[.62, 1.3], [.62, 3.0], [.45, 3.5], [0, 3.7]], [x, y, 0], sides=14), rod("ciwsGun", "gunm", .12, [.3, 1.9, 0], [1.9, 2.0, 0], 8, at=[x, y, 0, yaw, 0, 0])]
    gx, gy = 51.0, fx(51) - .05
    nx = 60.0
    parts = [
        *hull_of(H, [{"y": d, "from": .008, "to": .55, "material": "deck", "under": False}], stations=44, rail=.06, railMaterial="hull"), loft("keelDome", "bottom", [[62, 1.2, -1.0, 3.0], [66, 2.0, -2.2, 3.0], [72.5, 1.9, -2.4, 2.4], [76.0, .5, -1.2, .8]], 1.2, seg=3, corner=4),
        # (the foredeck rising with the sheer: a deck laid station by station)
        loft("foredeck", "deck", [[x, round(H.half(x, fx(x) - .05) - .1, 3), fx(x) - .3, fx(x) - .05] for x in [7.0 + 68.0 * k / 24 for k in range(25)]], .01, seg=1, corner=1),
        # (the 5-inch gun in its flat-faced shield, the missiles' cells before the house and on the hangar)
        lathe("gunRing", "white2", [[2.0, 0], [2.0, .4], [0, .4]], [gx, gy, 0], sides=24), hinge("gunMount", [0, 0, 0], [loft("gunShield", "hull", [[-2.6, 1.5, .1, 2.2, 1.1], [-1.2, 1.7, .1, 2.9, 1.1], [.9, 1.6, .1, 2.7, 1.0], [2.5, 1.1, .1, 1.4, .8]], .05, seg=1, corner=1), hinge("gunBarrel", [1.0, 1.75, 0], [tube("barrel", "gunm", [[.24, 0], [.2, 1.6], [.13, 1.7], [.1, 6.6], [.06, 6.6], [0, 6.3]], 1.0, 1.75, 0, sides=14)], axis=(0, 0, 1), max_=55, by="gun")], max_=-90, by="turn", at=[gx, gy + .4, 0]),
        *cells("cellsF", 40.0, fx(40) - .1, 4, 8), *cells("cellsA", -42.0, d + 6.3, 6, 8),
        # (the deckhouse: its chamfered corners with the radar's four faces, the bridge's windows round the front, the wings)
        loft("foreHouse", "hull", fore, .05, seg=1, corner=1), loft("bridge", "hull", [[13.0, 6.3, dh - .05, dh + 3.4, 5.9], [26.5, 6.3, dh - .05, dh + 3.4, 5.9], [30.2, 3.0, dh - .05, dh + 3.4, 2.7]], .05, seg=1, corner=1),
        face("radarF", 31.36, d + 6.3, 5.12, 42.4, -7), face("radarA", 9.94, d + 6.3, 4.4, 90), 
        *[box(f"bridgeGlass{k}", "glass", dd, p, **m) for k, (dd, p, m) in enumerate((([.14, 1.1, 4.8], [30.15, dh + 2.3, 0], {}), ([4.4, 1.1, .14], [28.35, dh + 2.3, 4.5, 41.7, 0, 0], {"mirror": "z"}), ([4.0, 1.1, .14], [23.8, dh + 2.3, 6.02], {"mirror": "z"})))], box("wing", "hull", [3.0, 1.1, 3.4], [21.5, dh + .6, 7.6], mirror="z"), box("wingFloor", "deck2", [3.0, .1, 3.3], [21.5, dh + .05, 7.6], mirror="z"),
        box("bridgeRoof", "white2", [12.4, .12, 11.0], [19.8, dh + 3.44, 0]), *illum("illumF", 25.0, dh + 3.45, 0), *ciws(37.0, fx(37) - .05 + 2.9, 0), box("ciwsBase", "hull", [3.0, 3.0, 3.4], [37.0 - .0, fx(37) + 1.4, 0]),
        # (the raked mast with its yards, the two stacks, the director between them, the after house and the hangar with its two doors)
        rod("mast", "hull", .5, [18.0, dh + 3.4, 0], [10.5, dh + 24.0, 0], 10, r1=.25), rod("mastLeg", "hull", .32, [10.8, dh - .1, 2.6], [13.2, dh + 16.4, .1], 8, mirror="z"), *[box(f"yard{k}", "hull", [.3, .3, w], [18.0 - 7.5 * (y - 3.4) / 20.6, dh + y, 0]) for k, (w, y) in enumerate(((11.0, 12.5), (8.6, 16.0), (4.6, 20.5)))], box("mastRadar", "dark", [.5, .9, 3.6], [15.2, dh + 9.4, 0, 20, 0, 0]), box("mastRadarArm", "hull", [1.4, .25, .5], [15.4, dh + 8.8, 0]), lathe("mastTop", "dome", [[.5, 0], [.5, 1.0], [0, 1.3]], [10.5, dh + 23.9, 0], sides=12), sphere("satDome", "dome", 1.1, [14.0, dh + 4.4, 4.6], sides=14, mirror="z"), sphere("mastLamp", "lamp", .2, [10.5, dh + 25.3, 0], sides=8),
        loft("midHouse", "hull", [[-7.0, 7.4, d - .1, d + 4.2, 6.6], [10.1, 7.4, d - .1, d + 4.2, 6.6]], .05, seg=1, corner=1), *stack("stackF", 2.0, d + 4.1, 9.0), loft("aftHouse", "hull", [[-34.0, 7.8, d - .1, d + 4.6, 6.9], [-13.0, 7.4, d - .1, d + 4.6, 6.6]], .05, seg=1, corner=1), *stack("stackA", -19.0, d + 4.5, 8.0), loft("hangar", "hull", [[-52.0, 8.3, d - .1, d + 6.4, 7.4], [-31.0, 8.3, d - .1, d + 6.4, 7.4]], .05, seg=1, corner=1),
        box("hangarDoor", "white2", [.12, 4.7, 5.2], [-52.0, d + 2.5, 3.9, 0, 0, 0], mirror="z"), box("hangarSlat", "hull", [.06, .06, 5.1], [-52.08, 0, 3.9], along={"n": 7, "from": [0, d + .6, 0], "to": [0, d + 4.4, 0]}, mirror="z"), box("doorFrame", "dark", [.1, 5.0, .2], [[-52.02, d + 2.6, z] for z in (1.1, 6.7)], mirror="z"), loft("directorBase", "hull", [[-31.5, 3.0, d + 4.5, d + 9.2, 2.2], [-26.0, 3.0, d + 4.5, d + 9.2, 2.2]], .05, seg=1, corner=1), *illum("illumA1", -28.7, d + 9.15, 180), *illum("illumA2", -35.2, d + 6.35, 180), *[{**p, "id": "aft" + p["id"]} for p in ciws(-49.2, d + 6.35, 180)],
        # (in the gap between the stacks' houses: torpedo tubes, the boats and their crane; the anti-ship missiles' canisters)
        rod("canister", "white2", .42, [0, 0, -2.1], [0, 2.1, 2.3], 10, at=[[-10.0 + dx, d + .75 + .0, z0] for dx in (-.55, .55) for z0 in (1.6,)] + [[-10.0 + dx, d + .75, -1.6, 180, 0, 0] for dx in (-.55, .55)]), box("canisterRack", "white2", [2.2, .8, 2.6], [[-10.0, d + .35, z] for z in (1.0, -1.0)]),
        loft("boat", "boatm", [[-3.4, .9, .4, 1.3], [1.6, 1.0, .3, 1.35], [3.6, .15, .9, 1.5]], .3, seg=2, at=[1.5, d + 4.5, 5.2], mirror="z"), box("boatCradle", "white2", [4.0, .6, 1.5], [1.3, d + 4.45, 5.2], mirror="z"), rod("davit", "hull", .2, [-3.8, d + 4.1, 5.0], [-3.8, d + 8.4, 5.0], 8, mirror="z"), rod("davitArm", "hull", .16, [-3.8, d + 8.3, 5.0], [1.5, d + 9.4, 5.6], 8, mirror="z"),
        # (the flight deck's marks; the hull's number; rails, anchors, bitts; two screws and rudders)
        *[ring("landingRing", "line", 5.2, .06, [-64.0, d + .0, 0], sides=4, stretch=[1, .6, 1])], box("landingLine", "line", [22.0, .05, .3], [-64.0, d + .02, 0]), box("landingAcross", "line", [.3, .05, 14.0], [-58.0, d + .02, 0]), box("grid", "dark", [3.4, .05, 1.6], [-66.0, d + .035, 0]),
        *[p for s in (1, -1) for p in text3(f"number{s}", "line", "81", 3.2, [nx, 12.4, s * (H.half(nx, 12.4) + .12)], (s * math.cos(math.radians(H.yaw(nx, 12.4, 3.0))), 0, -math.sin(math.radians(H.yaw(nx, 12.4, 3.0)))), (0, 1, 0), (math.sin(math.radians(H.yaw(nx, 12.4, 3.0))), 0, s * math.cos(math.radians(H.yaw(nx, 12.4, 3.0)))), weight=.17, depth=.34)],
        *side_rail(H, -77, 74.5, 84), rod("sternRail", "white", .028, [-77.2, d + .55, -7.6], [-77.2, d + .55, 7.6], 4, along={"n": 2, "from": [0, 0, 0], "to": [0, .5, 0]}), *anchors(H, 66.0, 14.0, h=2.8), lathe("capstan", "machine", [[.6, 0], [.4, .2], [.35, .6], [.6, .8], [0, .9]], [[63.0, fx(63) - .06, z] for z in (-1.3, 1.3)], sides=14), *bitts([(-74, 5.6), (-46, 8.9), (-9.0, 9.0)], d, r=.18, h=.6), *bitts([(68.5, 1.1)], fx(68) - .05, r=.18, h=.6, id_="bowBitt"), rod("jackStaff", "hull", .05, [75.5, fx(75) - .1, 0], [75.9, fx(75) + 3.6, 0], 6), rod("ensign", "hull", .06, [-76.8, d, 0], [-77.6, d + 4.0, 0], 6),
        *screw("screw", -60.0, 1.9, 4.6, 2.3, 5, .3, 20), box("shaftBracket", "bottom", [.5, 3.0, .3], [-58.5, 3.3, 4.6], mirror="z"), box("rudder", "bottom", [4.0, 4.6, .5], [-66.5, 2.6, 4.6], mirror="z"),
    ]
    return item("Destroyer", "ship", "a guided missile destroyer of the Arleigh Burke type (since 1991), the navy's escort of our day: 155 m long, 20 m beam, 9,200 tonnes, 30 knots on gas turbines -- a flared, sharply raked bow over its sonar dome, slanted sides that throw radar aside, the flat eight-sided faces of a radar that looks all ways at once on the deckhouse, missiles standing upright in their cells under the deck fore and aft, a 5-inch gun (`turn` trains it, `gun` raises it), the raked mast, two stacks, close-in guns in white domes, the hangar for two helicopters and their landing deck at the stern",
        {**GREYS, "deck": "#50565a", "panel": "#8f969b", "dome": "plastic-white", "line": "paint-white", "boatm": "#3a3d40"}, parts, params={"turn": 0, "gun": 0},
        markers=[{"role": "waterline", "at": [0, WL, 0], "data": {"draught": WL}}, {"role": "helm", "at": [26.5, dh, 0]}, *[{**m, "data": {**m["data"], "over": 6}} for m in aboard(-10.0, d, round(H.half(-10, 12.3), 2))],
                 {"role": "moor", "at": [68, fx(68), 0], "data": {"end": "bow"}}, {"role": "moor", "at": [-74, d, 0], "data": {"end": "stern"}}], era="1990-2030")


WHERE = "modern/sea/"
MADE = {"battleship": battleship, "aircraft-carrier": aircraft_carrier, "destroyer": destroyer}


def write_all():
    write("modern/components/deck-jet", deck_jet(), "components")
    for name, make in MADE.items(): write(WHERE + name, make(), "sea")

GROUPS = {"sea": "sea", "components": "components"}
