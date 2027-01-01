#!/usr/bin/env python3
"""THE BRANCH LINE'S STATIONS (2026-12-31; code/js/land/railway.js, docs/world.md "The railway"): `train-station`, the town's --
a brick station house with its platform canopy, in use since the steam age -- and `train-halt`, the far end's shelter.

    python3 code/tools/archgen/stations.py

THE FRAME: the track runs along x through z = 0, its ballast at y 0 and its rail top at RAILTOP; the platform on +z, the street
beyond it. Laid on the land's own height by the param `lift`, as the outskirts' sites are; `yaw` turns them to their line."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Q, op, FLAT, at, write_json, index_add
from lettering import raised
from leisure import spots
from modern import House, win, T, DOOR

RAILTOP, TOP, EDGE = .2, .96, 1.65     # (the rail's top over the ballast; a platform's top; its edge from the track's middle)
LONG = 66.0                            # (the platform: a locomotive and two carriages)


def platform(h, back):
    """the platform from the edge back to `back`, its white line and coping, two steps down at either end"""
    X = LONG / 2
    h.box("platform", -X, EDGE + .35, X, back, 0, TOP, walked=True)
    h.box("coping", -X, EDGE, X, EDGE + .35, 0, TOP + .005, walked=True)
    h.box("safety line", -X, EDGE + .75, X, EDGE + .87, TOP, .006)
    for s, n in ((-1, "west"), (1, "east")):
        for k in (1, 2): h.box(f"steps {n} {k}", min(s * X, s * (X + .4 * k)), EDGE + .8, max(s * X, s * (X + .4 * k)), back - .4, 0, round(TOP * (3 - k) / 3, 3), walked=True)


def lamps(h, places):
    for x, z in places:
        h.item("street/heritage-lamp", x, TOP, z, -Q, 1, solid=False)
        h.add(h.num("light"), {"type": "marker", "role": "lamp", "at": [at(x, TOP + 3.5, z)]})


def lifted(h):
    """every part stood on `lift` (outskirts.py Site.lifted)"""
    for part in h.parts.values(): part["at"] = [[x, f"lift + {y}" if y else "lift", *r] for x, y, *r in part.get("at", [at(0, 0, 0)])]
    return h


def station():
    h = House()
    BACK, X0, X1, Z0, Z1, H = 6.4, -8.0, 8.0, 6.4, 12.6, 3.7
    platform(h, BACK)
    W, D, ZC = X1 - X0, Z1 - Z0, (Z0 + Z1) / 2
    h.box("floor", X0, Z0, X1, Z1, 0, TOP, walked=True)
    door = lambda x: op(x, 1.3, 0, 2.3, FLAT, glass=False)
    pane = lambda x: win(x, 1.1, .95, 2.45)
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "interior": True, "openings": [], "at": [at(0, TOP, ZC)],
                    "faces": {"0": [pane(-6), pane(-3.4), door(0), pane(3.4), pane(6)], "2": [pane(-6), pane(-3.4), door(0), pane(3.4), pane(6)]}})
    h.part_x(-4.4, Z0 + T, Z1 - T, TOP, H, doors=[(ZC + 1.6, 1.0)], name="office wall", t=.16)
    h.add("roof", {"type": "roof", "form": "gable", "width": D, "length": W, "pitch": 32, "overhang": .45, "at": [at(0, TOP + H, ZC, Q)]})
    for x in (-6.2, 6.2): h.box(h.num("chimney"), x - .3, ZC - .3, x + .3, ZC + .3, TOP + H + .6, 2.6)
    for k in range(1, 5): h.box(f"street steps {k}", -1.4, Z1, 1.4, Z1 + .34 * k, 0, round(TOP * (5 - k) / 5, 3), walked=True)
    # the canopy over the platform, on iron columns
    h.box("canopy", X0 - 4, EDGE + .5, X1 + 4, Z0 + .1, TOP + 3.3, .14)
    h.box("valance", X0 - 4, EDGE + .42, X1 + 4, EDGE + .5, TOP + 3.0, .44)
    h.add("columns", {"type": "column", "radius": .075, "height": 3.3, "sides": 10, "taper": .8, "at": [at(x, TOP, 3.5) for x in (-11, -6.6, -2.2, 2.2, 6.6, 11)]})
    # the hall: the ticket counter before the office, benches; the platform's
    h.item("furniture/shop-counter", -3.4, TOP, ZC - 1.4, Q, 1, name="ticket counter", markers=False)
    for x, z, yaw in ((2.6, Z0 + .8, 0), (5.6, Z0 + .8, 0), (4.1, Z1 - .8, 2 * Q)): h.item("street/bench", x, TOP, z, yaw - Q, 1)
    for x in (-16, -22, 16, 22): h.item("street/bench", x, TOP, BACK - .7, Q, 1)
    h.item("infra/clock", 13.6, TOP, 4.4, Q, 1, solid=False)
    h.item("street/litter-bin", -13.4, TOP, BACK - .5, 0, 1)
    lamps(h, [(x, BACK - .5) for x in (-29, -19, 19, 29)])
    for x in (-8.8, 0, 8.8): h.add(h.num("light"), {"type": "marker", "role": "lamp", "at": [at(x, TOP + 3.0, 3.9)]})
    h.add("letters", raised("STATION", h=.42, y=TOP + 3.02, z=Z1, width=4.2, depth=.05))
    spots(h, "clerk", [(-3.95, TOP, ZC - 1.4)], "+x", pose="stand", work=1, gesture="sell")
    spots(h, "waiting", [(-16, TOP, 4.4), (-1.2, TOP, 3.0), (4.6, TOP, 3.2), (17.5, TOP, 4.2)], "-z", pose="stand")
    h.add("door", {"type": "marker", "role": "door", "at": [at(0, TOP, Z1 - T / 2)], "data": {"w": 1.3, "h": 2.3}})
    h.add("platform door", {"type": "marker", "role": "door", "at": [at(0, TOP, Z0 + T / 2, 2 * Q)], "data": {"w": 1.3, "h": 2.3}})
    iron = {"color": "#2f5a44", "accent": "#244736"}
    return h, [{"parts": ["canopy", "roof"], "pattern": "materials/metal", "palette": "charcoal"}, {"parts": ["columns", "valance"], **iron}, {"parts": "letters", "color": "#f2ead2", "accent": "#e0d4b4"},
               {"parts": "platform", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": "floor", "surface": "floor", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": "safety line", "color": "#f0eee6", "accent": "#e2dfd4"},
               {"parts": ["coping", "street steps 1", "street steps 2", "street steps 3", "street steps 4"], "pattern": "stone/ashlar", "palette": "granite"},
               {"parts": ["walls"], "side": "in", "pattern": "stone/plaster", "palette": "plaster-white"}, {"parts": "office wall", "pattern": "stone/plaster", "palette": "plaster-white"},
               {"parts": ["walls", "floor"], "pattern": "stone/brick", "palette": "brick"}, {"pattern": "stone/brick", "palette": "brick"}], dict(
        name="Station", era="1860-today", about="THE STATION (2026-12-31): the branch line's station in the town -- a brick house of the railway age with its hall, ticket counter and office between the "
        "street and the platform, an iron canopy along the train, benches, lamps and the clock")


def halt():
    h = House()
    BACK = 5.4
    platform(h, BACK)
    h.box("shelter back", -2.6, BACK - .25, 2.6, BACK - .1, TOP, 2.3)
    for s, n in ((-1, "west"), (1, "east")): h.box(f"shelter {n}", min(s * 2.45, s * 2.6), BACK - 1.7, max(s * 2.45, s * 2.6), BACK - .25, TOP, 2.3)
    h.box("shelter roof", -2.9, BACK - 2.1, 2.9, BACK, TOP + 2.3, .14)
    h.item("street/bench", 0, TOP, BACK - .75, Q, 1)
    for x in (-12, 12): h.item("street/bench", x, TOP, BACK - .7, Q, 1)
    h.item("street/litter-bin", 4.0, TOP, BACK - .5, 0, 1)
    h.item("infra/clock", 6.5, TOP, 4.2, Q, 1, solid=False)
    lamps(h, [(x, BACK - .5) for x in (-26, -8.5, 9.5, 26)])
    spots(h, "waiting", [(-1.2, TOP, 3.0), (7.6, TOP, 3.4)], "-z", pose="stand")
    return h, [{"parts": "platform", "pattern": "floors/flagstones", "palette": "granite"}, {"parts": "coping", "pattern": "stone/ashlar", "palette": "granite"}, {"parts": "safety line", "color": "#f0eee6", "accent": "#e2dfd4"},
               {"parts": "shelter roof", "pattern": "materials/metal", "palette": "charcoal"}, {"parts": ["shelter back", "shelter west", "shelter east"], "pattern": "timber/boards", "palette": "oak-grey"},
               {"pattern": "stone/brick", "palette": "brick"}], dict(
        name="Halt", era="1860-today", about="THE HALT (2026-12-31): the branch line's far end -- a platform with a timber shelter, benches, lamps and a clock")


def main():
    for key, make in {"train-station": station, "train-halt": halt}.items():
        h, rules, K = make()
        if "walls" in h.parts: h.glaze("walls")
        lifted(h).write(f"assets/architecture/village/{key}.json", K["name"], K["about"], params={"detail": 4, "glazed": 1, "plate": 1, "lift": 0, "_lift": "the height of the land it lies on"}, era=K["era"], region="everywhere", railing={"type": "iron"}, walked=True)
        write_json(f"assets/finishes/{key}.json", {"name": K["name"], "building": f"architecture/village/{key}", "_about": K["name"], "rules": rules})
        index_add(("Village", f"architecture/village/{key}"), ("Finishes", f"finishes/{key}"))
        if "walls" in h.parts:
            write_json(f"assets/doors/village/{key}.json", {"name": f"{K['name']}: doors", "building": f"village/{key}", "_about": "its doors, to the street and to the platform", "doors": [{"markers": True, "style": "modern"}]})
            index_add(("Doors", f"doors/village/{key}"))
        print(key)


if __name__ == "__main__":
    main()
