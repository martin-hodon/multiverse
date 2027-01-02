#!/usr/bin/env python3
"""CHINAMPAS (the lakes of Mexico, about 1200 to today): assets/architecture/village/chinampas.json, a plot 15 by 13 m that repeats side by side.

Long narrow beds heaped up of lake mud and water weed between straight canals, half a metre over the water, their banks held by stakes, wattle and the roots of
willows (ahuejote), worked from a dugout; seed beds cut in squares of mud. The beds are 3 m wide, as the narrow old ones at Chalco and Tenochtitlan were dug up; real ones run on for 20
to 100 m.

    python3 code/tools/archgen/chinampas.py
"""
import math, random
from kit import Doc, index_add, r4, write_json
from meshkit import Mesh, Solid

D = Doc(); A = D.add; RND = random.Random(1200); R = lambda a, b: RND.uniform(a, b)
W, L, TOP, WL = 15.0, 13.0, .55, .14
BEDS = (-4.33, 0.0, 4.33); BW = 2.95; X0, X1 = -6.4, 6.4                          # the beds' middles, their width, their ends
A("lake bed", {"type": "box", "width": W, "length": L, "height": .05, "at": [[0, 0, 0, 0]]}, "the lake's bed under the canals")
S = Solid()
for z in BEDS: S.add(X0, X1, z - BW / 2, z + BW / 2, 0, TOP)
S.add(-1.2, -.2, BEDS[0], BEDS[1], 0, TOP - .12); S.add(2.3, 3.3, BEDS[1], BEDS[2], 0, TOP - .12)   # (two banks of earth from bed to bed)
A("beds", S.part(walked=True), "the beds, black mud off the lake's bottom heaped on water weed")
gaps = [(-4.33 + BW / 2 + .69, -7.5, -1.2), (-4.33 + BW / 2 + .69, -.2, 7.5), (4.33 - BW / 2 - .69, -7.5, 2.3), (4.33 - BW / 2 - .69, 3.3, 7.5), (-6.15, -7.5, 7.5), (6.15, -7.5, 7.5)]
for k, (z, a, b) in enumerate(gaps): A("water" if not k else f"water {k + 1}", {"type": "marker", "role": "flow", "at": [[r4((a + b) / 2), WL, r4(z), 0]], "data": {"kind": "sheet", "r": r4((b - a) / 2), "h": .34 if abs(z) > 6 else .69}})
for k, s in enumerate((-1, 1)): A(f"water {7 + k}", {"type": "marker", "role": "flow", "at": [[s * 6.95, WL, 0, 0]], "data": {"kind": "sheet", "r": .55, "h": 5.8}})
side = [(x, z + s * (BW / 2 + .05)) for z in BEDS for s in (-1, 1) for x in [X0 + .2 + .62 * i for i in range(21)]] + [(x, z + u) for z in BEDS for x in (X0 - .05, X1 + .05) for u in (-1.1, -.5, .1, .7, 1.25)]
A("stakes", {"type": "column", "radius": .045, "height": .74, "sides": 5, "taper": .8, "at": [[r4(x), 0, r4(z), r4(R(0, 6))] for x, z in side if not (abs(z + 2.16) < .9 and -1.3 < x < -.1 or abs(z - 2.16) < .9 and 2.2 < x < 3.4)]}, "stakes along the banks")
A("wattle", {"type": "box", "width": r4(X1 - X0 + .06), "length": .06, "height": .12, "at": [[0, y, r4(z + s * (BW / 2 + .02)), 0] for z in BEDS for s in (-1, 1) for y in (.06, .24, .42)]}, "branches woven between them")
# the willows: slim as poplars, so that they give no shade
tr = [(x, z + s * (BW / 2 - .17)) for z, s, xs in ((BEDS[0], -1, (-5.6, -2.3, 1.2, 4.9)), (BEDS[2], 1, (-4.2, -.6, 2.9, 5.9)), (BEDS[1], 1, (-5.9, 5.6))) for x in xs]
A("willow trunks", {"type": "column", "radius": .1, "height": 2.2, "sides": 6, "taper": .8, "at": [[x, .4, r4(z), 0] for x, z in tr]}, "the willows whose roots hold the banks")
fol = Mesh().lathe([(.08, 1.3), (.42, 2.0), (.55, 3.2), (.46, 4.8), (.24, 6.2), (0, 7.1)], 7)
A("willow crowns", fol.part(at=[[x, .3, r4(z), r4(R(0, 6))] for x, z in tr]), "their slim crowns, lopped every year")
# what grows
it = lambda name, path, pts, **kw: A(name, {"type": "item", "item": path, "solid": False, "at": [[r4(x), TOP, r4(z), r4(R(0, 6.2))] for x, z in pts], **kw})
maize = [(x + R(-.08, .08), BEDS[0] + u + R(-.07, .07)) for k, u in enumerate((-.78, .78)) for x in [X0 + .8 + .85 * k + 1.75 * i for i in range(7)]]
for k in range(3): it(f"maize {k + 1}", "items/tools/maize-plant", maize[k::3], seed=k + 1)
it("squash", "items/food/pumpkin", [(x, BEDS[1] + R(-.9, .9)) for x in (-5.6, -4.7, -3.9, -3.1)], seed=3); it("cabbages", "items/food/cabbage", [(X0 + .5 + .62 * i, BEDS[2] + u) for i in range(9) for u in (-1.0, -.4, .25)], seed=2)
leaf = Mesh().lathe([(.03, 0), (.17, .12), (.2, .24), (.1, .36), (0, .4)], 6); flower = Mesh().lathe([(.05, .36), (.09, .42), (.05, .49), (0, .5)], 6)
gold = [[r4(.9 + .42 * i + R(-.05, .05)), TOP, r4(BEDS[1] + .42 * j + R(-.05, .05)), r4(R(0, 6))] for i in range(12) for j in range(-2, 3) if not (i in (3, 4, 5) and j > 1)]
A("marigold leaves", leaf.part(at=gold), "marigolds, the flowers of the dead"); A("marigolds", flower.part(at=gold))
A("seed bed", {"type": "box", "width": 2.3, "length": 1.9, "height": .1, "at": [[-1.55, TOP, BEDS[1] - .1, 0]]}, "the seed bed: a cake of mud cut into squares, a seed in each")
A("seed bed cuts", {"type": "box", "width": .2, "length": .2, "height": .03, "at": [[r4(-1.55 + .27 * i), TOP + .09, r4(-.1 + .27 * j), 0] for i in range(-3, 4) for j in range(-2, 3)]})
sprout = Mesh().box(0, 0, .09, .015, 0, .1, .4).box(0, 0, .015, .09, 0, .09, .4)
A("seedlings", sprout.part(at=[[r4(-1.55 + .27 * i), TOP + .115, r4(-.1 + .27 * j), r4(R(0, 3))] for i in range(-3, 4) for j in range(-2, 3)])); it("baskets", "items/tools/basket", [(.35, BEDS[1] + 1.0), (-5.9, BEDS[2] + .9)], seed=1)
A("canoe", {"type": "item", "item": "items/ships/dugout", "seed": 4, "solid": False, "at": [[-4.4, .0, r4(4.33 - BW / 2 - .69), 0]]}, "the dugout that mud, seedlings and harvest go by")
for k, p in enumerate(((.3, BEDS[1] - .9, 0), (4.9, BEDS[2] - .6, 3.0))): A(f"tending {k + 1}", {"type": "marker", "role": "spot", "at": [[p[0], TOP, r4(p[1]), p[2]]], "data": {"pose": "stand", "work": 1}})
D.write("assets/architecture/village/chinampas.json", name="Chinampas", era="1200-today", region="Mesoamerica", site={"origin": True},
        about=("CHINAMPAS, the \"floating gardens\" of the lakes of Mexico, which never floated: narrow beds of lake mud and water weed heaped up between straight canals, always moist from below, their banks held by stakes, wattle and slim willows. Mud scooped from the canals was spread on them again and again, seedlings raised in squares of it, "
               "and a bed gave several harvests a year: maize, squash, greens, chillies and marigolds. They fed Tenochtitlan; at Xochimilco some are worked to this day. This plot of 15 by 13 m repeats side by side. (code/tools/archgen/chinampas.py)"))
p = lambda parts, pat, pal: {"parts": parts, "pattern": pat, "palette": pal}; c = lambda parts, a, b: {"parts": parts, "color": a, "accent": b, "pat": "plaster"}
MUD = ["#4d4034", "#40352b", "#5b4c3e", "#332a22"]
write_json("assets/finishes/chinampas.json", {"name": "Chinampas", "building": "architecture/village/chinampas", "_about": "Black mud, grey wattle, willows.", "stone": {"color": "#4d4034", "accent": "#40352b", "pat": "plaster"}, "rules": [
    p(["beds", "lake bed"], "stone/sand", MUD), p(["stakes", "wattle", "willow trunks"], "timber/bark", "oak-grey"), c(["willow crowns"], "#6f8a48", "#5d773b"), c(["marigold leaves", "seedlings"], "#55743a", "#466330"), c(["marigolds"], "#e08a1e", "#c97414"), c(["seed bed"], "#5c4d3f", "#4d4034"), c(["seed bed cuts"], "#3d3229", "#332a22")]})
index_add(("Finishes", "finishes/chinampas"))
