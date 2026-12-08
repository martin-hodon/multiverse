"""THE WATER SUPPLY (2026-12-01; docs/modern.md): what holds and carries a town's piped water -- the water tower, high
enough that its tank's head presses the water into every house. Origin on the ground under the middle, y up; a ring of
copies is turned to face out (yaw -angle: build/ringcheck.mjs)."""
import math
from kit import item, box, rod, lathe, sphere, write

GROUPS = {"water": "water supply"}


def ring_at(r, y, n, start=0.0):
    # (n placements round the y axis at radius r, each turned to face out: [x, y, z, yaw degrees])
    out = []
    for i in range(n):
        a = math.radians(start + 360.0 * i / n)
        out.append([round(r * math.cos(a), 4), y, round(r * math.sin(a), 4), round(-math.degrees(a), 2)])
    return out


def water_tower():
    # A WATER TOWER by `style`: 0 the European masonry tower (1870-1960) -- an octagonal brick shaft on its plinth, the
    # corbelled-out tank house rendered round its iron tank, eight windows, the slate cone and its lantern, the door at
    # +x; 1 the American steel tank on legs (1890-2030) -- four raking legs braced panel by panel on concrete footings,
    # the riser pipe up the middle, the tank with its conical roof and ball finial, the catwalk and its rail round it,
    # the ladder up the riser
    W0, W1, Ht = 2.4, 1.9, 14.0   # (style 1: a leg's distance from the axis at the ground and at the tank's ring)
    half = lambda y: W0 + (W1 - W0) * y / Ht
    legs = []
    for i, (s, t) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))):
        legs.append(rod(f"leg{i}", "steel", 0.16, [s * W0, 0.4, t * W0], [s * W1, Ht, t * W1], 8, when={"style": 1}))
    levels = [0.4, 4.9, 9.4, Ht]
    for k in range(len(levels) - 1):
        y0, y1 = levels[k], levels[k + 1]
        h0, h1 = half(y0), half(y1)
        legs += [rod(f"braceZ{k}", "steel", 0.03, [-h0, y0, h0], [h1, y1, h1], 4, mirror="z", when={"style": 1}),
                 rod(f"braceZb{k}", "steel", 0.03, [h0, y0, h0], [-h1, y1, h1], 4, mirror="z", when={"style": 1}),
                 rod(f"braceX{k}", "steel", 0.03, [h0, y0, -h0], [h1, y1, h1], 4, mirror="x", when={"style": 1}),
                 rod(f"braceXb{k}", "steel", 0.03, [h0, y0, h0], [h1, y1, -h1], 4, mirror="x", when={"style": 1}),
                 box(f"girth{k}", "steel", [2 * h1, 0.12, 0.12], [0, y1, h1], mirror="z", when={"style": 1}),
                 box(f"girthX{k}", "steel", [0.12, 0.12, 2 * h1], [h1, y1, 0], mirror="x", when={"style": 1})]
    S1, S0 = {"style": 1}, {"style": 0}
    parts = [
        # -- style 0: the masonry tower
        lathe("plinth", "stone", [[2.9, 0], [2.9, 0.5], [2.7, 0.6], [0, 0.6]], [0, 0, 0], sides=8, caps=True, faceted=True, when=S0),
        lathe("shaft", "brick", [[2.6, 0.6], [2.3, 15.0], [0, 15.0]], [0, 0, 0], sides=8, caps=True, faceted=True, when=S0),
        lathe("corbel", "stone", [[2.3, 15.0], [3.1, 15.6], [3.4, 16.0], [0, 16.0]], [0, 0, 0], sides=28, caps=True, when=S0),
        lathe("tank house", "render", [[3.4, 16.0], [3.4, 20.4], [0, 20.4]], [0, 0, 0], sides=28, caps=True, when=S0),
        lathe("eaves", "stone", [[3.4, 20.4], [3.7, 20.5], [3.7, 20.65], [0, 20.65]], [0, 0, 0], sides=28, caps=True, when=S0),
        lathe("cone", "slate", [[3.75, 20.65], [2.4, 21.6], [0.6, 22.9], [0, 23.0]], [0, 0, 0], sides=28, caps=True, when=S0),
        lathe("lantern", "slate", [[0.55, 22.85], [0.55, 23.7], [0.7, 23.75], [0.2, 24.3], [0, 24.6]], [0, 0, 0], sides=12, caps=True, when=S0),
        box("windows", "glass", [0.08, 1.4, 0.7], ring_at(3.41, 18.2, 8, 22.5), when=S0),
        box("door", "wood", [0.22, 2.2, 1.1], [2.46, 1.7, 0], when=S0),
        # -- style 1: the steel tank on legs
        box("footings", "concrete", [0.9, 0.4, 0.9], [[s * W0, 0.2, t * W0] for s in (-1, 1) for t in (-1, 1)], when=S1),
        *legs,
        rod("riser", "steel", 0.45, [0, 0, 0], [0, 13.4, 0], 14, when=S1),
        lathe("tank", "paint", [[0, 13.2], [1.6, 13.4], [3.0, 14.0], [3.0, 18.5], [0, 18.5]], [0, 0, 0], sides=32, caps=True, when=S1),
        lathe("roof", "paint", [[3.15, 18.5], [1.0, 19.8], [0.25, 20.1], [0, 20.15]], [0, 0, 0], sides=32, caps=True, when=S1),
        sphere("finial", "paint", 0.18, [0, 20.25, 0], when=S1),
        lathe("catwalk", "steel", [[3.0, 14.0], [3.75, 14.0], [3.75, 14.07], [3.0, 14.07]], [0, 0, 0], sides=32, caps=False, when=S1),
        lathe("rail", "steel", [[3.72, 15.05], [3.76, 15.05], [3.76, 15.1], [3.72, 15.1]], [0, 0, 0], sides=32, caps=False, when=S1),
        rod("posts", "steel", 0.025, [0, 14.07, 0], [0, 15.05, 0], 4, at=[[x, 0, z] for x, _, z, _ in ring_at(3.74, 0, 16)], when=S1),
        rod("ladder", "steel", 0.025, [0.5, 0.3, 0], [0.5, 14.0, 0], 4, at=[[0, 0, -0.2], [0, 0, 0.2]], when=S1),
        box("rungs", "steel", [0.04, 0.04, 0.4], [[0.5, 0.6 + 0.3 * i, 0] for i in range(45)], when=S1),
    ]
    return item("Water tower", "infrastructure",
        "a town's water tower, its tank high enough to press the water into every house -- `style` 0 the European masonry tower: an octagonal brick shaft 15 m on its stone plinth, the tank house corbelled out over it (6.8 m round, rendered, eight windows), the slate cone and its lantern 24.6 m up, the door at +x; 1 the American steel tank on legs: four raking legs on concrete footings braced panel by panel, the riser pipe up the middle with its ladder, the tank 6 m round with its conical roof and ball finial 20.4 m up, the catwalk and rail round its foot",
        {"brick": {"pick": ["#9a4a32", "#a85a3c", "#8a3f2c"]}, "stone": {"pick": ["#c9bfa8", "#b8b0a0"]}, "render": {"pick": ["#e3dccb", "#d8c9a8"]},
         "slate": "#4a5056", "glass": "#2a3440", "wood": "#5a3b24", "concrete": "concrete", "steel": "#5d6468",
         "paint": {"pick": ["#c9cdd0", "#3f5f7f", "#8d9499", "#e9e6dd"]}},
        parts, params={"style": {"pick": [0, 1]}}, era="1870-2030")


def write_all():
    write("modern/water/water-tower", water_tower(), "water")
