#!/usr/bin/env python3
"""AN EVENING OUT (2026-12-31): the modern town's cinema, theatre and fitness centre (periods.json town `civic`), each one plot of
its street, 12-13 m wide, its door on +z -- built with the words of modern.py's House, written with their finishes and doors.

    python3 code/tools/archgen/leisure.py     assets/{architecture/village,finishes,doors/village}/{cinema,theatre,fitness-centre}.json

THE LIFE: `spot` markers with `show` 1 are places people come to of an evening (village-life.js); `late` 1 a post kept by night too
(the usher, the actors); `wear` a player's costume;
`stride` a belt that is run on (m/s). A `screen` marker is a cinema's (code/js/arch/filmscreen.js)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Q, op, FLAT, at, write_json, index_add
from lettering import raised
from modern import House, win, G, T, INSIDE, DOOR

TOWARD = {"+x": 0.0, "+z": -Q, "-x": 2 * Q, "-z": Q}   # a figure's heading


def spots(h, name, places, facing, **data):
    h.add(name, {"type": "marker", "role": "spot", "at": [at(x, y, z, TOWARD[facing]) for x, y, z in places], "data": data})


def shell(W, D, H, front, back=(), ends=()):
    """walls, floor and flat roof of a hall W x D x H; the openings of its front, back and ends"""
    h = House()
    h.add("walls", {"type": "enclosure", "plan": {"rect": [W, D]}, "thickness": T, "height": H, "interior": True, "openings": [], "at": [at(0, 0, 0)],
                    "faces": {k: v for k, v in {"0": list(front), "1": list(ends), "2": list(back), "3": []}.items() if v}})
    h.box("floor", -W / 2 + .02, -D / 2 + .02, W / 2 - .02, D / 2 - .02, 0, G, walked=True)
    h.box("roof", -W / 2 - .15, -D / 2 - .15, W / 2 + .15, D / 2 + .15, H, .3)
    return h


def stalls(h, rows, seats, w, z0, pitch, rise, seat="components/seat-row"):
    """rows of seats facing +z, each a step higher than the one before it; every other seat a place in the audience, all of them the player's"""
    places = []
    for k in range(rows):
        z, y = z0 - k * pitch, G + k * rise
        if k: h.box(f"tier {k}", -h.W / 2 + T, -h.D / 2 + T, h.W / 2 - T, z + pitch / 2, y - rise, rise, walked=True)
        h.item(seat, 0, y, z, -Q, 1 + k, name=f"seats {k + 1}", params={"n": seats, "w": w, "headrest": 0}, markers=False)
        places += [((i - (seats - 1) / 2) * w, y + .45, z) for i in range(k % 2, seats, 2)]
        h.add(f"sit {k + 1}", {"type": "marker", "role": "seat", "at": [at(0, y, z)], "data": {"w": round(seats * w, 2), "d": .5, "top": .46}})
    spots(h, "audience", places, "+z", pose="sit", show=1)


def cinema():
    """the screen hangs on the foyer's wall, so the hall is entered beside it and rises away from the street"""
    W, D, H, ZP = 12.4, 14.0, 6.0, 3.6
    h = shell(W, D, H, [win(-4.0, 2.6, G, G + 2.5), op(0, 2.0, 0, G + 2.35, FLAT, glass=False), win(4.0, 2.6, G, G + 2.5)])
    h.W, h.D = W, D
    h.part_z(ZP, -W / 2 + T, W / 2 - T, G, H - G, doors=[(-5.0, 1.3), (5.0, 1.3)], name="screen wall", t=.2)
    h.add("screen", {"type": "marker", "role": "screen", "at": [at(0, G + 1.0, ZP - .24, 2 * Q)], "data": {"w": 7.6, "h": 3.4}})
    h.box("screen frame", -3.95, ZP - .2, 3.95, ZP - .1, G + .85, 3.7)
    for s in (-1, 1): h.box(f"speaker {'left' if s < 0 else 'right'}", s * 4.2 - .18, ZP - .42, s * 4.2 + .18, ZP - .1, G + 1.6, 1.1)
    stalls(h, 5, 13, .56, -.6, 1.15, .19)
    h.item("furniture/cafe-counter", 3.4, G, 5.0, Q * 2, 2, name="counter", markers=False)
    h.item("street/litter-bin", -5.4, G, 6.2, 0, 1)
    for x in (-3.4, -1.9): h.item("furniture/bar-stool", x, G, 4.6, 0, 1)
    spots(h, "usher", [(3.4, G, 4.3)], "+z", pose="stand", work=1, gesture="sell", late=1)
    h.box("marquee", -4.6, D / 2, 4.6, D / 2 + 1.7, 3.0, .7)
    h.box("tower sign", -.55, D / 2, .55, D / 2 + .5, 3.7, 3.6)
    h.add("letters", raised("CINEMA", h=.48, y=3.11, z=D / 2 + 1.7, width=5.4, depth=.06))
    for k, x in enumerate((-2.15, 2.15)): h.box(f"poster {k + 1}", x - .5, D / 2, x + .5, D / 2 + .05, G + .7, 1.5)
    h.door(0, D / 2 - T / 2, 2.0, 2.35)
    return h, [{"parts": ["marquee", "tower sign"], "color": "#9c2a2c", "accent": "#7c1f22", "pat": "plain"}, {"parts": "letters", "color": "#f6ecd0", "accent": "#e8d9ae"},
               {"parts": "poster 1", "color": "#2f5a78", "accent": "#e4b04a"}, {"parts": "poster 2", "color": "#b4552f", "accent": "#f1dfb8"},
               {"parts": ["screen frame", "speaker left", "speaker right"], "color": "#17171a", "accent": "#0f0f12"}, {"parts": ["screen wall"], "color": "#4a2126", "accent": "#3a191d"},
               {"parts": ["floor", "tier 1", "tier 2", "tier 3", "tier 4"], "surface": "floor", "color": "#5a262c", "accent": "#4a1f25"},
               {"parts": "walls", "side": "out", "pattern": "stone/plaster", "palette": "limestone"}, {"parts": "walls", "color": "#5b2a30", "accent": "#4a2126"}], dict(
        name="Cinema", era="1920-today", about="THE CINEMA (2026-12-31): a small-town picture house -- the marquee and its sign over glass doors, the ticket counter in the foyer, and behind the "
        "foyer's wall, on which the screen hangs, five rising rows of seats; a film runs on it (filmscreen.js)")


def theatre():
    """the house stands with its back to the street: the audience comes in beside the stage, which is under the front"""
    W, D, H, ZP = 12.8, 14.6, 7.0, 4.2
    h = shell(W, D, H, [win(-4.4, 1.2, G + .6, G + 2.9), op(0, 2.0, 0, G + 2.35, FLAT, glass=False), win(4.4, 1.2, G + .6, G + 2.9)])
    h.W, h.D = W, D
    h.part_z(ZP, -W / 2 + T, W / 2 - T, G, H - G, doors=[(-5.35, 1.2), (5.35, 1.2)], name="backdrop", t=.2)
    h.box("stage", -4.4, 1.1, 4.4, ZP - .2, G, .76, walked=True)
    h.box("stage step", -4.4, .7, -3.2, 1.1, G, .38, walked=True)
    for s in (-1, 1):
        h.box(f"curtain {'left' if s < 0 else 'right'}", min(s * 3.3, s * 4.5), 1.1, max(s * 3.3, s * 4.5), 1.35, G + .76, 4.0)
        h.box(f"proscenium {'left' if s < 0 else 'right'}", min(s * 4.4, s * 4.75), .95, max(s * 4.4, s * 4.75), 1.45, G, 5.0)
    h.box("pelmet", -4.75, .95, 4.75, 1.45, G + 5.0, .9)
    stalls(h, 5, 13, .56, -1.4, 1.1, .19)
    spots(h, "actors", [(-1.1, G + .77, 2.4)], "-z", pose="stand", work=1, gesture="bless", late=1, wear="jester")
    spots(h, "singer", [(1.0, G + .77, 2.0)], "-z", pose="stand", work=1, gesture="dance", late=1)
    h.item("furniture/armchair", 2.7, G + .76, 2.9, 2 * Q, 1, solid=False, markers=False)
    h.item("household/coat-stand", -2.9, G + .76, 3.3, 0, 1, solid=False)
    h.box("steps", -4.2, D / 2, 4.2, D / 2 + 1.9, 0, G, walked=True)
    h.add("columns", {"type": "column", "radius": .26, "height": 4.2, "sides": 16, "taper": .86, "at": [at(x, G, D / 2 + 1.45) for x in (-3.6, -1.35, 1.35, 3.6)]})
    h.box("entablature", -4.1, D / 2, 4.1, D / 2 + 1.9, G + 4.2, .8)
    h.add("letters", raised("THEATRE", h=.44, y=G + 4.38, z=D / 2 + 1.9, width=5.6, depth=.05))
    h.door(0, D / 2 - T / 2, 2.0, 2.35)
    red = {"color": "#8c1f2b", "accent": "#6d1721"}
    return h, [{"parts": ["curtain left", "curtain right", "pelmet"], **red}, {"parts": "letters", "color": "#b98d3a", "accent": "#8f6a26"},
               {"parts": ["proscenium left", "proscenium right"], "color": "#c8a45a", "accent": "#9c7c3c"}, {"parts": "backdrop", "color": "#33506a", "accent": "#27405a"},
               {"parts": ["stage", "stage step"], "surface": "floor", "pattern": "timber/boards", "palette": "oak"},
               {"parts": ["floor", "tier 1", "tier 2", "tier 3", "tier 4"], "surface": "floor", **red},
               {"parts": ["columns", "entablature", "steps"], "pattern": "stone/plaster", "palette": "limestone"},
               {"parts": "walls", "side": "out", "below": .9, "pattern": "stone/ashlar", "palette": "limestone"}, {"parts": "walls", "side": "out", "color": "#e2cf9f", "accent": "#d3bd88"},
               {"parts": "walls", "color": "#efe2c4", "accent": "#e0cfa8"}], dict(
        name="Theatre", era="1880-today", about="THE THEATRE (2026-12-31): the town's small playhouse -- a portico of four columns, the stage with its gold frame and red curtains under the front, and "
        "five rising rows of seats before it; two players on the boards every evening")


def fitness():
    W, D, H = 13.0, 10.0, 3.9
    wide = [win(x, 2.4, G, G + 2.9) for x in (-5.0, -2.4)]
    h = shell(W, D, H, [*wide, op(.2, 1.8, 0, G + 2.35, FLAT, glass=False), win(2.8, 2.4, G, G + 2.9), win(5.2, 1.8, G, G + 2.9)])
    F = "gym/"
    mills = [(-5.0 + k * 1.15, G, 2.9) for k in range(4)]
    for k, (x, y, z) in enumerate(mills):
        h.item(F + "treadmill", x, y, z, -Q, 1, name=f"treadmill {k + 1}")
        h.box(f"tread {k + 1}", x - .24, z - .78, x + .24, z + .55, y, .155, walked=True)   # (what a runner stands on, inside the machine's belt)
    bikes = [(2.6 + k * 1.1, G, 3.2) for k in range(3)]
    for k, (x, y, z) in enumerate(bikes): h.item(F + "exercise-bike", x, y, z, -Q, 1, name=f"bike {k + 1}")
    for k, x in enumerate((-4.6, -2.0)): h.item(F + "weight-bench", x, G, -2.4, -Q, 1, name=f"bench {k + 1}")
    h.item(F + "dumbbell-rack", 1.2, G, -4.4, 0, 1, name="rack")
    h.item(F + "punch-bag", 5.2, G, -3.4, 2 * Q, 1, name="bag")
    for k, x in enumerate((2.9, 3.8)): h.item(F + "exercise-mat", x, G, -.6, Q, 1, name=f"mat {k + 1}", solid=False)
    h.item("furniture/shop-counter", -5.0, G, .2, Q, 1, name="desk", markers=False)
    h.box("mirror", -3.4, -D / 2 + T, 4.0, -D / 2 + T + .03, G + .95, 1.7)
    spots(h, "runners", [(x, y + .16, z - .1) for x, y, z in mills], "+z", pose="stand", show=1, stride=2.6)
    spots(h, "lifters", [(.4, G, -3.0), (2.0, G, -3.0)], "-z", pose="stand", show=1, gesture="press", tool="items/modern/gym/dumbbell")
    spots(h, "boxer", [(4.45, G, -3.4)], "+x", pose="stand", show=1, gesture="punch")
    spots(h, "on the mats", [(2.9, G, -.2), (3.8, G, -.2)], "+z", pose="stand", show=1, gesture="stretch")
    spots(h, "trainer", [(-3.4, G, .1)], "+z", pose="stand", work=1, gesture="sell")
    h.box("fascia", -W / 2 - .02, D / 2, W / 2 + .02, D / 2 + .12, 3.15, .75)
    h.add("letters", raised("FITNESS", h=.42, y=3.32, z=D / 2 + .12, width=3.6, depth=.06))
    h.door(.2, D / 2 - T / 2, 1.8, 2.35)
    return h, [{"parts": "fascia", "color": "#1f2a33", "accent": "#17212a"}, {"parts": [f"tread {k}" for k in range(1, 5)], "color": "#26282a", "accent": "#26282a"}, {"parts": "letters", "color": "#f08a24", "accent": "#d8741a"}, {"parts": "mirror", "color": "#aebfc7", "accent": "#98abb5"},
               {"parts": "floor", "surface": "floor", "color": "#3c4146", "accent": "#33383d"}, {"parts": "walls", "side": "out", "color": "#d9dcdd", "accent": "#c6cacc"},
               {"parts": "walls", "pattern": "stone/plaster", "palette": "plaster-white"}], dict(
        name="Fitness centre", era="1980-today", about="THE FITNESS CENTRE (2026-12-31): a glass-fronted hall -- running machines and bikes at the window, weight benches, a rack of dumbbells before the mirror, a "
        "punch bag, mats; those who run there run (village-life.js `stride`)")


def main():
    for key, make in {"cinema": cinema, "theatre": theatre, "fitness-centre": fitness}.items():
        h, rules, K = make()
        h.glaze("walls")
        h.write(f"assets/architecture/village/{key}.json", K["name"], K["about"], params={"detail": 4, "glazed": 1, "plate": 1}, era=K["era"], region="everywhere", railing={"type": "iron"}, walked=True)
        write_json(f"assets/finishes/{key}.json", {"name": K["name"], "building": f"architecture/village/{key}", "_about": f"{K['name']}: its front, its hall",
                                                   "stone": {"color": "#efebe4", "accent": "#d8d2c8", "pat": "ashlar"},
                                                   "rules": [*rules, {"parts": "roof", "pattern": "materials/metal", "palette": "charcoal"}, {"pattern": "stone/plaster", "palette": "plaster-white"}]})
        write_json(f"assets/doors/village/{key}.json", {"name": f"{K['name']}: doors", "building": f"village/{key}", "_about": "its street door: a flush slab", "doors": [{"markers": True, **DOOR}]})
        index_add(("Village", f"architecture/village/{key}"), ("Finishes", f"finishes/{key}"), ("Doors", f"doors/village/{key}"))
        print(key)


if __name__ == "__main__":
    main()
