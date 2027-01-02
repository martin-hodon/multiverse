#!/usr/bin/env python3
"""FRUIT AND VEGETABLES (2026-09-30): the produce of the fields, orchards and markets as items (assets/items/food/*.json)
-- lathe-turned fruits and roots, sweeps for pods and cucumbers, clusters of spheres for grapes and berries, leaves as
plates -- each low-poly, seeded a little its own in size, with a `hold` so a hand can carry it, and the catalogue's
"Items: food" category. Edit this for the numbers, then run it:

    python3 code/tools/foodgen.py                  # the first foods, all
    python3 code/tools/foodgen.py more [name ...]  # the later ones (MORE), all or those named
"""
import json, math, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
ITEMS = os.path.join(ROOT, "assets", "items")


def write(path, doc):
    full = os.path.join(ITEMS, path + ".json")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")


def item(key, name, kind, era, region, about, params, materials, parts, hold=None):
    doc = {"kind": "item", "name": name, "category": "food/" + kind, "era": era, "region": region, "_about": about,
           "params": params, "materials": materials, "parts": parts}
    doc["hold"] = hold or {"grip": [0, "s * 0.03", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}
    return key, doc


def lathe(id_, material, profile, **kw):
    return {"id": id_, "type": "lathe", "material": material, "profile": profile, **kw}


def stem(y0, y1, r=0.003, lean=0.0, material="stem"):
    return {"id": "stem", "type": "rod", "material": material, "from": [0, y0, 0], "to": [lean, y1, 0], "r": r, "sides": 4}


# ---- LEAVES: as the stall sells them, with their greens on -- a fan of leaves is the `feathers` primitive (one vane a
# leaf, 7 triangles, seen from both sides), a lobed leaf (vine, fig, pumpkin) a thin plate.
#   fan(at, rot, n, length, width, spread, shape, material): the vanes from a point, +z along them before `rot`
#   (yaw, pitch, roll degrees: pitch -90 points them up, -30 out and up); lobed(at, rot, size, material)
def fan(at, rot, n, length, width, spread, shape="rounded", material="leaf", droop=0.5):
    return {"type": "feathers", "material": material, "n": n, "shape": shape, "lift": 0.0004, "droop": droop, "lead": 1,
            "roots": [[0, 0], [0, 0]], "dir": [-spread / 2, spread / 2], "length": [f"s * {length}", f"s * {length * 0.85}"], "width": [f"s * {width}", f"s * {width * 0.85}"],
            "at": [*at, *rot]}


def lobed(at, rot, size, material="leaf"):
    S = f"s * {size}"
    pts = [[0, 0], [.25, .15], [.55, .1], [.45, .4], [.6, .7], [.3, .65], [.15, 1], [0, .85], [-.15, 1], [-.3, .65], [-.6, .7], [-.45, .4], [-.55, .1], [-.25, .15]]
    return {"type": "plate", "material": material, "thick": 0.0008, "at": [*at, *rot], "outline": [[f"s * {x * size:.4f}", f"s * {y * size:.4f}"] for x, y in pts]}


def cuts(at, stretch):   # the baker's cuts, opened pale in the crust
    return {"id": "cut", "type": "sphere", "material": "cut", "r": "s * 0.016", "sides": 6, "at": at, "stretch": stretch}


# ---- ROUND THINGS (2026-12-30): every fruit, root and loaf was a banded lathe, a cut stone of ten sides. Its profile is
# a curve now (`curve`) and its shading round (`smooth`), the lobed ones ribbed (`ribs` [lobes, how deep]).
ROUND = {   # item -> part -> what is set on it
    **{k: {"body": {"sides": 12}} for k in ("apple", "pear", "plum", "orange", "lemon", "fig", "pomegranate", "beetroot")},
    "peach": {"body": {"sides": 14, "ribs": [1, 0.07]}}, "melon": {"body": {"sides": 14}},
    "tomato": {"body": {"sides": 15, "ribs": [5, 0.06]}}, "marrow": {"body": {"sides": 14, "ribs": [7, 0.06], "faceted": None}},
    "pumpkin": {"body": {"sides": 20, "ribs": [10, 0.12], "faceted": None}, "stalk": {"curve": None}},
    "garlic": {"head": {"sides": 14, "ribs": [7, 0.14], "faceted": None}},
    "corn": {"ear": {"sides": 16, "ribs": [8, 0.12], "curve": None, "faceted": None}},
    "cabbage": {"leaves": {"sides": 14, "ribs": [7, 0.14], "faceted": None}},
    "potatoes": {"potato": {"sides": 9, "ribs": [3, 0.1], "faceted": None}},
    "strawberries": {"berry": {"sides": 9}}, "radish": {"radish": {"sides": 9}}, "onion": {"bulb": {"sides": 12}},
    "carrot": {"root": {"sides": 9}}, "parsnip": {"root": {"sides": 9}}, "turnip": {"body": {"sides": 12}, "shoulder": {"sides": 12}},
    "mushroom": {"cap": {"sides": 12}, "gills": {"sides": 12, "curve": None}, "stem": {"sides": 8, "curve": None}},
    "bread": {"loaf": {"sides": 12}}, "round-loaf": {"loaf": {"sides": 14}}, "ham": {"ham": {"sides": 12}},
    "sausages": {"link": {"sides": 8}}, "fish": {"body": {"sides": 10}}, "eggs": {"egg": {"sides": 10, "curve": None}},
    "cheese": {"wheel": {"sides": 18, "curve": None, "smooth": None}},
}
BALLS = {"cherries": 8, "grapes": 6, "cabbage": 12}   # (their spheres' sides)


def rounded(key, parts):
    for q in parts:
        kw = ROUND.get(key, {}).get(q["id"])
        if kw is not None:
            q.update({"curve": 2, "smooth": True, **kw})
            for k in [k for k, v in q.items() if v is None]:
                del q[k]
        if q["type"] == "sphere" and key in BALLS:
            q["sides"] = BALLS[key]


LEAVES = {   # item -> its greens (ids given when applied)
    "apple": [fan([0.003, "s * 0.08", 0], (0, -25, 0), 1, 0.05, 0.025, 0)],
    "pear": [fan([0.004, "s * 0.11", 0], (40, -20, 0), 1, 0.05, 0.022, 0)],
    "plum": [fan([0, "s * 0.058", 0], (0, -15, 0), 1, 0.045, 0.02, 0, "pointed")],
    "cherries": [fan([0, "s * 0.052", 0], (160, -20, 0), 1, 0.045, 0.022, 0, "pointed")],
    "grapes": [lobed([0, "s * 0.125", 0], (0, 70, 0), 0.1, "vine-leaf")],
    "peach": [fan(["s * 0.01", "s * 0.062", 0], (0, 10, 0), 1, 0.06, 0.016, 0, "pointed")],
    "orange": [fan(["s * 0.012", "s * 0.064", 0], (0, 5, 0), 1, 0.045, 0.022, 0, "pointed")],
    "lemon": [fan([0, "s * 0.08", 0], (90, 20, 0), 1, 0.045, 0.02, 0, "pointed")],
    "fig": [lobed([0, "s * 0.066", 0], (0, 70, 0), 0.07)],
    "pomegranate": [fan(["s * 0.012", "s * 0.088", 0], (0, 10, 0), 2, 0.035, 0.012, 30, "pointed")],
    "melon": [lobed(["s * 0.02", "s * 0.17", 0], (0, 75, 0), 0.1), {"type": "rod", "material": "stem", "from": [0, 0, 0], "to": ["s * 0.03", "s * 0.02", 0], "r": 0.003, "sides": 4, "at": [0, "s * 0.172", 0]}],
    "strawberries": [fan([0, "s * 0.03", 0], (0, -45, 0), 3, 0.035, 0.022, 70), fan(["s * 0.025", "s * 0.03", "s * 0.008"], (120, -45, 0), 3, 0.03, 0.02, 70)],
    "carrot": [fan([0, "s * 0.178", 0], (0, -90, 0), 5, 0.08, 0.012, 70, "pointed", "leaf-light", 0.0), fan([0, "s * 0.178", 0], (90, -90, 0), 5, 0.07, 0.012, 70, "pointed", "leaf-light", 0.0)],
    "parsnip": [fan([0, "s * 0.198", 0], (0, -90, 0), 4, 0.07, 0.012, 60, "pointed", "leaf-light", 0.0), fan([0, "s * 0.198", 0], (90, -90, 0), 4, 0.06, 0.012, 60, "pointed", "leaf-light", 0.0)],
    "turnip": [fan([0, "s * 0.068", 0], (0, -70, 0), 3, 0.09, 0.035, 60), fan([0, "s * 0.068", 0], (180, -70, 0), 3, 0.08, 0.035, 60)],
    "beetroot": [fan([0, "s * 0.07", 0], (0, -70, 0), 3, 0.1, 0.035, 60, "rounded", "beet-leaf"), fan([0, "s * 0.07", 0], (180, -70, 0), 3, 0.09, 0.035, 60, "rounded", "beet-leaf")],
    "radish": [fan([0, "s * 0.03", 0], (0, -60, 0), 3, 0.07, 0.03, 60), fan(["s * 0.028", "s * 0.03", "s * 0.006"], (120, -60, 0), 3, 0.06, 0.03, 60), fan(["s * 0.012", "s * 0.03", "-s * 0.024"], (240, -60, 0), 3, 0.065, 0.03, 60)],
    "garlic": [fan([0, "s * 0.06", 0], (0, -80, 0), 3, 0.12, 0.008, 25, "pointed", "husk", 0.8)],
    "onion": [fan([0, "s * 0.1", 0], (0, -75, 0), 2, 0.1, 0.006, 20, "pointed", "husk", 0.6)],
    "pumpkin": [lobed(["s * 0.02", "s * 0.25", 0], (0, 75, 0), 0.14)],
    "marrow": [lobed([0, "s * 0.31", 0], (0, 60, 0), 0.12)],
    "cucumber": [lobed([0, "s * 0.005", 0], (90, 70, 0), 0.08)],
    "pea-pods": [fan([0, "s * 0.012", 0], (180, -30, 0), 2, 0.03, 0.02, 40)],
    "bean-pods": [fan([0, "s * 0.016", 0], (180, -30, 0), 2, 0.05, 0.03, 40)],
    "tomato": [fan([0, "s * 0.064", 0], (0, -30, 0), 1, 0.05, 0.02, 0, "pointed")],
}


FOOD = dict([
    # ---- fruits
    item("apple", "Apple", "fruit", "-1000-1900", "everywhere temperate", "an apple: round, dimpled at the stalk and the eye, a short stalk",
         {"s": [0.9, 1.1]}, {"skin": {"pick": ["apple-red", "apple-red", "apple-green", "apple-yellow"]}, "stem": "stem"}, [
        lathe("body", "skin", [[0, "s * 0.008"], ["s * 0.028", "s * 0.006"], ["s * 0.038", "s * 0.02"], ["s * 0.04", "s * 0.038"], ["s * 0.034", "s * 0.06"], ["s * 0.018", "s * 0.07"], [0, "s * 0.066"]], sides=10),
        stem("s * 0.064", "s * 0.085", 0.0025, 0.004)]),
    item("pear", "Pear", "fruit", "-1000-1900", "everywhere temperate", "a pear: its belly below, its neck narrowing up to the stalk",
         {"s": [0.9, 1.1]}, {"skin": {"pick": ["pear", "pear", "apple-green"]}, "stem": "stem"}, [
        lathe("body", "skin", [[0, "s * 0.004"], ["s * 0.03", "s * 0.004"], ["s * 0.04", "s * 0.03"], ["s * 0.035", "s * 0.055"], ["s * 0.02", "s * 0.075"], ["s * 0.012", "s * 0.09"], [0, "s * 0.096"]], sides=10),
        stem("s * 0.094", "s * 0.115", 0.0025, 0.005)]),
    item("plum", "Plum", "fruit", "-500-1900", "everywhere temperate", "a plum, dark and oval",
         {"s": [0.9, 1.1]}, {"skin": {"pick": ["plum", "plum", "plum-yellow"]}, "stem": "stem"}, [
        lathe("body", "skin", [[0, 0], ["s * 0.02", "s * 0.004"], ["s * 0.025", "s * 0.02"], ["s * 0.021", "s * 0.04"], [0, "s * 0.048"]], sides=10),
        stem("s * 0.046", "s * 0.06", 0.002)]),
    item("cherries", "Cherries", "fruit", "-500-1900", "everywhere temperate", "a pair of cherries on their stalks",
         {"s": [0.9, 1.1]}, {"skin": "cherry-red", "stem": "stem-green"}, [
        {"id": "cherry", "type": "sphere", "material": "skin", "r": "s * 0.011", "sides": 6, "at": [["s * 0.012", "s * 0.011", 0], ["-s * 0.012", "s * 0.011", "s * 0.006"]]},
        {"id": "stalk", "type": "rod", "material": "stem", "from": ["s * 0.012", "s * 0.018", 0], "to": [0, "s * 0.055", 0], "r": 0.0012, "sides": 4},
        {"id": "stalk 2", "type": "rod", "material": "stem", "from": ["-s * 0.012", "s * 0.018", "s * 0.006"], "to": [0, "s * 0.055", 0], "r": 0.0012, "sides": 4}]),
    item("grapes", "Bunch of grapes", "fruit", "-3000-1900", "the Mediterranean, the vine lands", "a bunch of grapes hanging from its stalk, purple or green",
         {"s": [0.9, 1.1], "n": 4}, {"skin": {"pick": ["grape-purple", "grape-green"]}, "stem": "stem-green"}, [
        {"id": "ring 1", "type": "sphere", "material": "skin", "r": "s * 0.0085", "sides": 5, "around": {"n": 7, "r": "s * 0.02", "plane": "xz"}, "at": [0, "s * 0.09", 0]},
        {"id": "ring 2", "type": "sphere", "material": "skin", "r": "s * 0.0085", "sides": 5, "around": {"n": 6, "r": "s * 0.017", "plane": "xz", "start": 25}, "at": [0, "s * 0.075", 0]},
        {"id": "ring 3", "type": "sphere", "material": "skin", "r": "s * 0.0085", "sides": 5, "around": {"n": 5, "r": "s * 0.013", "plane": "xz", "start": 10}, "at": [0, "s * 0.06", 0]},
        {"id": "ring 4", "type": "sphere", "material": "skin", "r": "s * 0.0085", "sides": 5, "around": {"n": 3, "r": "s * 0.008", "plane": "xz", "start": 40}, "at": [0, "s * 0.046", 0]},
        {"id": "tip", "type": "sphere", "material": "skin", "r": "s * 0.0085", "sides": 5, "at": [0, "s * 0.034", 0]},
        {"id": "core", "type": "sphere", "material": "skin", "r": "s * 0.011", "sides": 5, "at": [[0, "s * 0.085", 0], [0, "s * 0.068", 0]]},
        stem("s * 0.095", "s * 0.13", 0.002, 0.006, "stem")]),
    item("peach", "Peach", "fruit", "-300-1900", "China, Persia, the Mediterranean", "a peach, round with its seam and a soft dimple",
         {"s": [0.9, 1.1]}, {"skin": "peach"}, [
        lathe("body", "skin", [[0, "s * 0.004"], ["s * 0.028", "s * 0.004"], ["s * 0.036", "s * 0.02"], ["s * 0.035", "s * 0.045"], ["s * 0.02", "s * 0.064"], [0, "s * 0.062"]], sides=10)]),
    item("orange", "Orange", "fruit", "900-1900", "the Mediterranean, China, India", "an orange, a little flattened, the navel on top",
         {"s": [0.9, 1.1]}, {"skin": "orange"}, [
        lathe("body", "skin", [[0, "s * 0.005"], ["s * 0.03", "s * 0.005"], ["s * 0.038", "s * 0.025"], ["s * 0.035", "s * 0.052"], ["s * 0.015", "s * 0.066"], [0, "s * 0.066"]], sides=10)]),
    item("lemon", "Lemon", "fruit", "1000-1900", "the Mediterranean, Persia, India", "a lemon: an oval with a nipple at each end",
         {"s": [0.9, 1.1]}, {"skin": "lemon"}, [
        lathe("body", "skin", [[0, 0], ["s * 0.006", "s * 0.006"], ["s * 0.024", "s * 0.02"], ["s * 0.028", "s * 0.04"], ["s * 0.022", "s * 0.062"], ["s * 0.006", "s * 0.075"], [0, "s * 0.082"]], sides=9)]),
    item("fig", "Fig", "fruit", "-3000-1900", "the Mediterranean, the Near East", "a fig: a soft purple drop, its stalk on top",
         {"s": [0.9, 1.1]}, {"skin": {"pick": ["fig", "fig-green"]}, "stem": "stem"}, [
        lathe("body", "skin", [[0, 0], ["s * 0.022", "s * 0.006"], ["s * 0.026", "s * 0.02"], ["s * 0.018", "s * 0.04"], ["s * 0.008", "s * 0.052"], [0, "s * 0.056"]], sides=9),
        stem("s * 0.054", "s * 0.068", 0.002)]),
    item("pomegranate", "Pomegranate", "fruit", "-3000-1900", "Persia, the Mediterranean, India", "a pomegranate: a leathery red ball with its crown",
         {"s": [0.9, 1.1]}, {"skin": "pomegranate"}, [
        lathe("body", "skin", [[0, "s * 0.004"], ["s * 0.03", "s * 0.004"], ["s * 0.04", "s * 0.03"], ["s * 0.034", "s * 0.06"], ["s * 0.012", "s * 0.072"], [0, "s * 0.073"]], sides=10),
        lathe("crown", "skin", [["s * 0.009", "s * 0.068"], ["s * 0.0095", "s * 0.079"], ["s * 0.017", "s * 0.09"]], sides=12, caps=False, double=True, smooth=True, ribs=[6, 0.4])]),
    item("melon", "Melon", "fruit", "-2000-1900", "Egypt, Persia, the Mediterranean", "a melon, green and netted, the size of a head",
         {"s": [0.9, 1.15]}, {"skin": {"pick": ["melon", "melon-yellow"]}}, [
        lathe("body", "skin", [[0, 0], ["s * 0.06", "s * 0.01"], ["s * 0.08", "s * 0.06"], ["s * 0.078", "s * 0.12"], ["s * 0.05", "s * 0.165"], [0, "s * 0.175"]], sides=12)],
         hold={"grip": [0, "s * 0.09", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("strawberries", "Strawberries", "fruit", "1300-1900", "Europe", "three strawberries with their green caps",
         {"s": [0.9, 1.1]}, {"skin": "strawberry", "cap": "leaf"}, [
        lathe("berry", "skin", [[0, 0], ["s * 0.009", "s * 0.006"], ["s * 0.011", "s * 0.016"], ["s * 0.006", "s * 0.026"], [0, "s * 0.028"]], sides=8,
              at=[[0, 0, 0], ["s * 0.025", 0, "s * 0.008"], ["-s * 0.02", 0, "s * 0.015"]]),
        lathe("cap", "cap", [["s * 0.004", "s * 0.024"], ["s * 0.012", "s * 0.027"], ["s * 0.002", "s * 0.028"]], sides=6, caps=False, double=True,
              at=[[0, 0, 0], ["s * 0.025", 0, "s * 0.008"], ["-s * 0.02", 0, "s * 0.015"]])]),
    # ---- vegetables
    item("carrot", "Carrot", "vegetable", "900-1900", "Persia, then everywhere", "a carrot: a long orange root tapering to its tip, the green tops cut short",
         {"s": [0.9, 1.15]}, {"skin": "carrot", "top": "leaf"}, [
        lathe("root", "skin", [[0, 0], ["s * 0.006", "s * 0.03"], ["s * 0.012", "s * 0.1"], ["s * 0.016", "s * 0.16"], ["s * 0.014", "s * 0.18"], [0, "s * 0.18"]], sides=8),
        ],
         hold={"grip": [0, "s * 0.12", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("turnip", "Turnip", "vegetable", "-1000-1900", "everywhere temperate", "a turnip: a flattened white globe blushing purple at the shoulder, a tap root below",
         {"s": [0.9, 1.15]}, {"skin": "turnip", "shoulder": "turnip-purple", "root": "root", "top": "leaf"}, [
        lathe("body", "skin", [[0, "s * 0.01"], ["s * 0.03", "s * 0.012"], ["s * 0.045", "s * 0.035"], ["s * 0.043", "s * 0.045"]], sides=10),
        lathe("shoulder", "shoulder", [["s * 0.043", "s * 0.045"], ["s * 0.04", "s * 0.055"], ["s * 0.028", "s * 0.066"], ["s * 0.012", "s * 0.07"]], sides=10),
        lathe("root", "root", [[0, 0], ["s * 0.006", "s * 0.006"], ["s * 0.028", "s * 0.012"]], sides=8),
        ]),
    item("onion", "Onion", "vegetable", "-3000-1900", "everywhere", "an onion in its papery brown skin, the neck twisted to a point",
         {"s": [0.9, 1.1]}, {"skin": {"pick": ["onion", "onion", "onion-red"]}}, [
        lathe("bulb", "skin", [[0, 0], ["s * 0.01", "s * 0.002"], ["s * 0.032", "s * 0.02"], ["s * 0.035", "s * 0.04"], ["s * 0.024", "s * 0.06"], ["s * 0.008", "s * 0.072"], ["s * 0.004", "s * 0.09"], [0, "s * 0.1"]], sides=9)]),
    item("garlic", "Garlic", "vegetable", "-3000-1900", "everywhere", "a head of garlic: the cloves' ridges under the white skin, the stalk cut",
         {"s": [0.9, 1.1]}, {"skin": "garlic"}, [
        lathe("head", "skin", [[0, 0], ["s * 0.012", "s * 0.002"], ["s * 0.026", "s * 0.016"], ["s * 0.025", "s * 0.03"], ["s * 0.012", "s * 0.044"], ["s * 0.005", "s * 0.05"], ["s * 0.004", "s * 0.06"]], sides=7, faceted=True)]),
    item("leek", "Leek", "vegetable", "-2000-1900", "Egypt, Europe", "a leek: the white shank below, the flat green leaves fanning above",
         {"s": [0.9, 1.15]}, {"shank": "leek-white", "leaf": "leek-green", "root": "root"}, [
        lathe("shank", "shank", [[0, 0], ["s * 0.012", "s * 0.005"], ["s * 0.014", "s * 0.15"], ["s * 0.012", "s * 0.2"]], sides=7),
        {"id": "leaf", "type": "box", "material": "leaf", "size": [0.002, "s * 0.2", "s * 0.022"], "at": [0, "s * 0.29", 0, 0, 0, -12], "around": {"n": 5, "r": "s * 0.012", "plane": "xz", "span": 300}},
        {"id": "roots", "type": "rod", "material": "root", "from": [0, "s * 0.004", 0], "to": ["s * 0.006", "-s * 0.02", 0], "r": 0.0012, "sides": 3, "around": {"n": 6, "r": 0.004, "plane": "xz"}}],
         hold={"grip": [0, "s * 0.15", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("cabbage", "Cabbage", "vegetable", "-500-1900", "Europe", "a cabbage: a pale green head with its darker outer leaves cupping it from below",
         {"s": [0.9, 1.15]}, {"head": "cabbage", "leaf": "cabbage-leaf"}, [
        {"id": "head", "type": "sphere", "material": "head", "r": "s * 0.075", "sides": 8, "at": [0, "s * 0.075", 0]},
        lathe("leaves", "leaf", [["s * 0.03", 0], ["s * 0.085", "s * 0.025"], ["s * 0.1", "s * 0.075"], ["s * 0.095", "s * 0.115"]], sides=9, caps=False, double=True, faceted=True)]),

    item("pumpkin", "Pumpkin", "vegetable", "1550-1900", "the Americas, then Europe", "a pumpkin: a ribbed orange globe, flattened, with a stalk",
         {"s": [0.85, 1.2]}, {"skin": {"pick": ["pumpkin", "pumpkin", "pumpkin-green"]}, "stem": "stem-green"}, [
        lathe("body", "skin", [[0, "s * 0.01"], ["s * 0.08", "s * 0.012"], ["s * 0.13", "s * 0.06"], ["s * 0.135", "s * 0.13"], ["s * 0.09", "s * 0.2"], ["s * 0.03", "s * 0.21"], ["s * 0.028", "s * 0.2"]], sides=12, faceted=True),
        lathe("stalk", "stem", [["s * 0.02", "s * 0.2"], ["s * 0.016", "s * 0.24"], ["s * 0.018", "s * 0.25"]], sides=6)],
         hold={"grip": [0, "s * 0.1", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("cucumber", "Cucumber", "vegetable", "-1000-1900", "India, then everywhere", "a cucumber, long and a little bent, dark green",
         {"s": [0.9, 1.15]}, {"skin": "cucumber"}, [
        {"id": "body", "type": "sweep", "material": "skin", "radii": ["s * 0.012", "s * 0.02", "s * 0.021", "s * 0.02", "s * 0.012"], "sides": 8, "seg": 1,
         "path": [[0, 0, 0], ["s * 0.06", "s * 0.006", 0], ["s * 0.12", "s * 0.012", 0], ["s * 0.18", "s * 0.01", 0], ["s * 0.24", "s * 0.002", 0]]}],
         hold={"grip": ["s * 0.12", 0, 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("beetroot", "Beetroot", "vegetable", "-300-1900", "the Mediterranean, Europe", "a beetroot: a dark red globe, its tap root and red-veined leaves",
         {"s": [0.9, 1.15]}, {"skin": "beet", "leaf": "beet-leaf"}, [
        lathe("body", "skin", [[0, 0], ["s * 0.004", "s * 0.004"], ["s * 0.03", "s * 0.02"], ["s * 0.036", "s * 0.045"], ["s * 0.028", "s * 0.066"], ["s * 0.01", "s * 0.072"]], sides=9),
        ]),
    item("radish", "Radish", "vegetable", "-2000-1900", "everywhere", "a bunch of red radishes, their roots and leaves",
         {"s": [0.9, 1.1]}, {"skin": "radish", "leaf": "leaf"}, [
        lathe("radish", "skin", [[0, 0], ["s * 0.003", "s * 0.003"], ["s * 0.013", "s * 0.012"], ["s * 0.013", "s * 0.024"], ["s * 0.005", "s * 0.03"]], sides=8,
              at=[[0, 0, 0], ["s * 0.028", 0, "s * 0.006"], ["s * 0.012", 0, "-s * 0.024"]]),
        ]),
    item("parsnip", "Parsnip", "vegetable", "-300-1900", "Europe", "a parsnip: a pale tapering root, broad at the shoulder",
         {"s": [0.9, 1.15]}, {"skin": "parsnip", "top": "leaf"}, [
        lathe("root", "skin", [[0, 0], ["s * 0.004", "s * 0.02"], ["s * 0.012", "s * 0.1"], ["s * 0.022", "s * 0.17"], ["s * 0.02", "s * 0.19"], ["s * 0.006", "s * 0.2"]], sides=8),
        ],
         hold={"grip": [0, "s * 0.12", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("mushroom", "Mushroom", "vegetable", "everywhere", "everywhere", "a field mushroom: a pale cap, its gills brown beneath, on a short stem",
         {"s": [0.8, 1.2]}, {"cap": "mushroom", "gills": "mushroom-gills", "stem": "mushroom-stem"}, [
        lathe("stem", "stem", [[0, 0], ["s * 0.012", "s * 0.002"], ["s * 0.01", "s * 0.04"], ["s * 0.012", "s * 0.05"]], sides=7),
        lathe("gills", "gills", [["s * 0.012", "s * 0.048"], ["s * 0.045", "s * 0.052"]], sides=10, caps=False, double=True),
        lathe("cap", "cap", [["s * 0.045", "s * 0.052"], ["s * 0.04", "s * 0.066"], ["s * 0.024", "s * 0.078"], [0, "s * 0.082"]], sides=10, caps=False, double=True)],
         hold={"grip": [0, "s * 0.025", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("pea-pods", "Pea pods", "vegetable", "-1000-1900", "everywhere", "three pea pods, green and a little bent, their peas swelling them",
         {"s": [0.9, 1.1]}, {"skin": "pea"}, [
        {"id": "pod", "type": "sweep", "material": "skin", "radii": ["s * 0.004", "s * 0.007", "s * 0.007", "s * 0.007", "s * 0.003"], "sides": 6, "seg": 1,
         "path": [[0, 0, 0], ["s * 0.02", "s * 0.003", 0], ["s * 0.04", "s * 0.005", 0], ["s * 0.06", "s * 0.004", 0], ["s * 0.075", 0, 0]],
         "at": [[0, "s * 0.007", 0], ["-s * 0.01", "s * 0.007", "s * 0.02", 15, 0, 0], ["s * 0.005", "s * 0.007", "-s * 0.018", -10, 0, 0]]}],
         hold={"grip": ["s * 0.03", 0, 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("bean-pods", "Bean pods", "vegetable", "-1000-1900", "everywhere", "broad bean pods, long and lumpy",
         {"s": [0.9, 1.1]}, {"skin": "bean"}, [
        {"id": "pod", "type": "sweep", "material": "skin", "radii": ["s * 0.006", "s * 0.011", "s * 0.01", "s * 0.011", "s * 0.005"], "sides": 6, "seg": 1,
         "path": [[0, 0, 0], ["s * 0.04", "s * 0.004", 0], ["s * 0.08", "s * 0.008", 0], ["s * 0.12", "s * 0.006", 0], ["s * 0.15", 0, 0]],
         "at": [[0, "s * 0.011", 0], ["-s * 0.01", "s * 0.011", "s * 0.028", 12, 0, 0]]}],
         hold={"grip": ["s * 0.07", 0, 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("tomato", "Tomato", "vegetable", "1600-1900", "the Americas, then the Mediterranean", "a tomato: a red globe, ribbed a little, its green calyx on top",
         {"s": [0.9, 1.1]}, {"skin": "tomato", "cap": "leaf"}, [
        lathe("body", "skin", [[0, "s * 0.004"], ["s * 0.026", "s * 0.004"], ["s * 0.036", "s * 0.022"], ["s * 0.032", "s * 0.048"], ["s * 0.014", "s * 0.06"], [0, "s * 0.058"]], sides=10),
        lathe("calyx", "cap", [["s * 0.004", "s * 0.058"], ["s * 0.018", "s * 0.062"], ["s * 0.003", "s * 0.064"]], sides=5, caps=False, double=True)]),
    item("potatoes", "Potatoes", "vegetable", "1600-1900", "the Andes, then Europe", "three potatoes, lumpy and earthy",
         {"s": [0.9, 1.15]}, {"skin": "potato"}, [
        lathe("potato", "skin", [[0, 0], ["s * 0.02", "s * 0.006"], ["s * 0.026", "s * 0.03"], ["s * 0.022", "s * 0.055"], [0, "s * 0.064"]], sides=7, faceted=True,
              at=[[0, 0, 0, 0, 0, 80], ["s * 0.03", 0, "s * 0.045", 30, 0, 75], ["-s * 0.03", 0, "s * 0.03", -50, 0, 85]], stretch=[1.3, 1, 1])]),
    item("corn", "Ear of maize", "vegetable", "-5000-2030", "the Americas; the Mediterranean from 1550", "an ear of maize, its yellow kernels in rows, the husk peeled back",
         {"s": [0.9, 1.1]}, {"kernels": "maize", "husk": "husk"}, [
        lathe("ear", "kernels", [[0, 0], ["s * 0.018", "s * 0.01"], ["s * 0.024", "s * 0.06"], ["s * 0.022", "s * 0.14"], ["s * 0.01", "s * 0.18"], [0, "s * 0.19"]], sides=10, faceted=True),
        {"id": "husk", "type": "plate", "material": "husk", "thick": 0.001, "at": [0, 0, 0, 90, 12, 0],
         "outline": [[0, 0], ["s * 0.03", "s * 0.06"], ["s * 0.02", "s * 0.16"], [0, "s * 0.2"], ["-s * 0.02", "s * 0.16"], ["-s * 0.03", "s * 0.06"]],
         "around": {"n": 3, "r": "s * 0.024", "plane": "xz"}}],
         hold={"grip": [0, "s * 0.08", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("marrow", "Marrow", "vegetable", "1600-1900", "Europe", "a marrow: a long striped green gourd",
         {"s": [0.9, 1.15]}, {"skin": "marrow"}, [
        lathe("body", "skin", [[0, 0], ["s * 0.03", "s * 0.01"], ["s * 0.045", "s * 0.08"], ["s * 0.048", "s * 0.18"], ["s * 0.04", "s * 0.26"], ["s * 0.02", "s * 0.3"], [0, "s * 0.31"]], sides=10, faceted=True)],
         hold={"grip": [0, "s * 0.15", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    # ---- the market's other wares (2026-10-02: the stalls are assets now -- items/furniture/market-stall)
    item("bread", "Loaf", "bread", "-3000-1900", "everywhere", "a long loaf, its crust split along the top",
         {"s": [0.9, 1.1]}, {"crust": {"pick": ["crust", "crust-dark"]}, "cut": "crust-cut"}, [
        lathe("loaf", "crust", [[0, 0], ["s * 0.05", "s * 0.006"], ["s * 0.06", "s * 0.035"], ["s * 0.045", "s * 0.065"], [0, "s * 0.075"]], sides=8, stretch=[2.2, 1, 1]),
        cuts([[x, "s * 0.071", 0, 25, 0, 0] for x in ("s * -0.07", "s * -0.024", "s * 0.024", "s * 0.07")], [0.5, 0.35, 2.2])],
         hold={"grip": [0, "s * 0.04", 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("round-loaf", "Round loaf", "bread", "-3000-1900", "everywhere", "a round country loaf, domed",
         {"s": [0.9, 1.15]}, {"crust": {"pick": ["crust", "crust-dark"]}, "cut": "crust-cut"}, [
        lathe("loaf", "crust", [[0, 0], ["s * 0.09", "s * 0.006"], ["s * 0.1", "s * 0.03"], ["s * 0.075", "s * 0.07"], [0, "s * 0.085"]], sides=10),
        cuts([[0, "s * 0.081", 0, 45, 0, 0], [0, "s * 0.081", 0, -45, 0, 0]], [0.5, 0.4, 3.6])]),
    item("cheese", "Cheese wheel", "dairy", "-1000-1900", "everywhere", "a wheel of hard cheese in its rind",
         {"s": [0.9, 1.1]}, {"rind": {"pick": ["cheese-rind", "cheese-rind-red"]}}, [
        lathe("wheel", "rind", [[0, 0], ["s * 0.16", 0], ["s * 0.17", "s * 0.045"], ["s * 0.16", "s * 0.09"], [0, "s * 0.09"]], sides=12)]),
    item("cheese-wedge", "Wedge of cheese", "dairy", "-1000-1900", "everywhere", "a wedge cut from the wheel",
         {"s": [0.9, 1.1]}, {"cheese": "cheese", "rind": "cheese-rind"}, [
        {"id": "wedge", "type": "plate", "material": "cheese", "thick": "s * 0.09", "at": [0, "s * 0.045", 0, 0, -90, 0],
         "outline": [[0, 0], ["s * 0.16", "s * -0.05"], ["s * 0.16", "s * 0.05"]]}]),
    item("ham", "Ham", "meat", "-500-1900", "everywhere", "a cured ham on its bone, hung by a cord",
         {"s": [0.9, 1.1]}, {"skin": "ham", "bone": "bone"}, [
        lathe("ham", "skin", [[0, 0], ["s * 0.06", "s * 0.02"], ["s * 0.1", "s * 0.1"], ["s * 0.08", "s * 0.2"], ["s * 0.03", "s * 0.26"], [0, "s * 0.27"]], sides=9, stretch=[1, 1, 0.75]),
        {"id": "bone", "type": "rod", "material": "bone", "r": "s * 0.012", "sides": 5, "from": [0, "s * 0.26", 0], "to": [0, "s * 0.32", 0]}],
         hold={"grip": [0, "s * 0.3", 0], "axis": [0, 1, 0], "face": [1, 0, 0]}),
    item("sausages", "String of sausages", "meat", "-500-1900", "everywhere", "a string of four sausages",
         {"s": [0.9, 1.1]}, {"skin": "sausage"}, [
        lathe("link", "skin", [[0, 0], ["s * 0.014", "s * 0.01"], ["s * 0.015", "s * 0.06"], [0, "s * 0.07"]], sides=6,
              at=[[0, 0, 0, 0, 0, -90], ["s * 0.072", 0, 0, 0, 0, -90], ["s * 0.144", 0, 0, 0, 0, -90], ["s * 0.216", 0, 0, 0, 0, -90]])],
         hold={"grip": [0, 0, 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("fish", "Fish", "fish", "everywhere", "everywhere", "a fresh fish: a herring, a carp, a trout, its tail fanned",
         {"s": [0.8, 1.3]}, {"skin": {"pick": ["fish-silver", "fish-grey", "fish-trout"]}}, [
        lathe("body", "skin", [[0, 0], ["s * 0.02", "s * 0.03"], ["s * 0.025", "s * 0.1"], ["s * 0.01", "s * 0.18"], [0, "s * 0.2"]], sides=7, stretch=[1, 1, 0.45], at=[0, "s * 0.012", 0, 0, 0, 90]),
        {"id": "tail", "type": "plate", "material": "skin", "thick": 0.003, "at": ["s * -0.2", "s * 0.012", 0, 0, 0, 0],
         "outline": [[0, 0], ["s * -0.05", "s * 0.03"], ["s * -0.04", 0], ["s * -0.05", "s * -0.03"]]}],
         hold={"grip": ["s * -0.17", "s * 0.012", 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("eggs", "Eggs", "dairy", "-3000-1900", "everywhere", "a few hen's eggs",
         {"s": [0.9, 1.1]}, {"shell": {"pick": ["egg-white", "egg-brown"]}}, [
        lathe("egg", "shell", [[0, 0], ["s * 0.01", "s * 0.002"], ["s * 0.0185", "s * 0.01"], ["s * 0.0205", "s * 0.023"], ["s * 0.016", "s * 0.039"], ["s * 0.008", "s * 0.049"], [0, "s * 0.052"]], sides=7,
              at=[[0, 0, 0, 0, 0, 80], ["s * 0.05", 0, "s * 0.02", 40, 0, 85], ["s * 0.02", 0, "s * -0.045", -30, 0, 82]])]),
])

MATERIALS = {
    "apple-red": "#b8302a", "apple-green": "#8fb54a", "apple-yellow": "#d8c45a", "pear": "#c9c26a", "plum": "#4a2a5a", "plum-yellow": "#d8b84a",
    "cherry-red": "#8a1a22", "grape-purple": "#5a2a62", "grape-green": "#a9c96a", "peach": "#e8a070", "orange": "#e88a2a", "lemon": "#e8d040",
    "fig": "#5a3a5a", "fig-green": "#8aa050", "pomegranate": "#b03a2a", "melon": "#9aa868", "melon-yellow": "#d8c060", "strawberry": "#c8302a",
    "carrot": "#e07a2a", "turnip": "#f0e8d8", "turnip-purple": "#8a4a8a", "root": "#c8b898", "onion": "#c89a5a", "onion-red": "#7a3a58",
    "garlic": "#ece4d8", "leek-white": "#eeeadc", "leek-green": "#4a8a3a", "cabbage": "#a8c47a", "cabbage-leaf": "#6a9a48", "leaf": "#4a8a3a",
    "pumpkin": "#e0802a", "pumpkin-green": "#7a9a48", "cucumber": "#3a7a2a", "beet": "#6a1a3a", "beet-leaf": "#5a7a3a", "radish": "#c8303a",
    "parsnip": "#e8dcb8", "mushroom": "#e0d8c8", "mushroom-gills": "#8a6a58", "mushroom-stem": "#ece6da", "pea": "#6aa848", "bean": "#7aa858",
    "crust": "#b8803e", "crust-dark": "#8a5a28", "crust-cut": "#dcb478", "cheese": "#f0d070", "cheese-rind": "#d8a840", "cheese-rind-red": "#b8402a",
    "ham": "#a84a3a", "bone": "#e8dcc4", "sausage": "#8a3a2a", "fish-silver": "#a6b0b8", "fish-grey": "#7a8a7a", "fish-trout": "#8a8a5a",
    "egg-white": "#f2ecd8", "egg-brown": "#d8b088",
    "leaf-light": "#6aa848", "vine-leaf": "#5a9a3a", "tomato": "#c8302a", "potato": "#b89a68", "maize": "#e8c040", "husk": "#c8c088", "marrow": "#4a7a3a", "stem": "#6a4a2a", "stem-green": "#6a8a3a",
}


# ---- THE FAR FRUITS, THE SUMMER VEGETABLES, NUTS, THE DAIRY AND THE FEASTS' DOUGH (2027-01-01) ------------------------
K = lambda x: f"s * {round(x, 5)}"                            # (a length, at the piece's own size)
P3 = lambda *v: [K(c) if c else 0 for c in v]
turned = lambda id_, mat, prof, at=None, **kw: lathe(id_, mat, [[K(r) if r else 0, K(y) if y else 0] for r, y in prof], **({"at": at} if at else {}), **{"sides": 14, "curve": 2, "smooth": True, **kw})
ball = lambda id_, mat, r, at, **kw: {"id": id_, "type": "sphere", "material": mat, "r": K(r), "sides": kw.pop("sides", 8), "at": at, **kw}
tube = lambda id_, mat, path, radii, **kw: {"id": id_, "type": "sweep", "material": mat, "path": [P3(*q) for q in path], "radii": [K(r) for r in radii], "sides": 8, "seg": 2, **kw}
slab = lambda id_, mat, size, at, **kw: {"id": id_, "type": "box", "material": mat, "size": [K(v) for v in size], "at": at, **kw}
GRIP = lambda y: {"grip": [0, K(y), 0], "axis": [0, 1, 0], "face": [1, 0, 0]}
TROPIC, SIZES = "the tropics of Asia, Africa and the Americas", {"s": [0.9, 1.1]}


def florets(mat, heart, n, r, y0, up, sides=6, mat2=None):
    """a head of buds: balls in rings over a dome of radius `heart`, `n` of them a ring from the rim up"""
    out = []
    for k, m in enumerate(n):
        t = k / max(1, len(n) - 1); a = math.radians(8 + 76 * t)
        out.append({"id": f"buds {k + 1}", "type": "sphere", "material": mat2 if mat2 and k % 2 else mat, "r": K(r * (1 - .12 * t)), "sides": sides, "around": {"n": m, "r": K(heart * math.cos(a)), "plane": "xz", "start": 17 * k}, "at": [0, K(y0 + up * math.sin(a)), 0]})
    return out


MORE = dict([
    item("banana", "Hand of bananas", "fruit", "-500-2030", TROPIC, "a hand of five bananas on their stalk, each a curved five-sided finger 18 cm long, black at the tip: grown from New Guinea to India since before writing, in Africa for two thousand years, in the Americas from 1516, in Europe's shops since the steamships of the 1880s",
         SIZES, {"skin": {"pick": ["banana", "banana", "banana-green"]}, "tip": "stem"}, [
        *[tube(f"finger {i + 1}", "skin", [(0, .13, 0), (.034, .106, z * .6), (.066, .066, z), (.064, .024, z * 1.25), (.034, .006, z * 1.35)], [.007, .0125, .0165, .015, .0055], sides=5) for i, z in enumerate((-.062, -.031, 0, .031, .062))],
        ball("tips", "tip", .0055, [[K(.032), K(.0055), K(z * 1.35)] for z in (-.062, -.031, 0, .031, .062)], sides=6),
        {"id": "crown", "type": "sweep", "material": "tip", "path": [P3(-.002, .128, -.014), P3(-.006, .134, 0), P3(-.002, .128, .014)], "r": K(.0095), "sides": 6, "seg": 2}], GRIP(.13)),
    item("coconut", "Coconut", "fruit", "-1000-2030", "the coasts of the Indian Ocean and the Pacific, later all the tropics", "a coconut out of its husk: a hairy brown ball 12 cm across, three ridges and the three dark eyes, one of them soft; the sailors' water, oil, cup and rope from Madagascar to Polynesia. `half`: split, the white flesh inside",
         {"s": [0.9, 1.1], "half": {"pick": [0, 0, 1]}}, {"shell": {"pick": ["coconut", "#6a4a2c"]}, "flesh": "egg-white", "eye": "mouth-dark"}, [
        {**turned("nut", "shell", [(0, 0), (.04, .008), (.06, .045), (.056, .085), (.03, .112), (0, .118)], sides=15, ribs=[3, .05]), "when": {"half": [0]}},
        {**ball("eyes", "eye", .006, [[K(.011), K(.1135), 0], [K(-.007), K(.1135), K(.011)], [K(-.007), K(.1135), K(-.011)]], sides=6, stretch=[1, .6, 1]), "when": {"half": [0]}},
        {**turned("halfShell", "shell", [(0, 0), (.04, .008), (.06, .045), (.0595, .058), (.0565, .058)], sides=15, caps=False, curve=1), "when": {"half": [1]}},
        {**turned("meat", "flesh", [(.0568, .058), (.0455, .058), (.044, .04), (.028, .02), (0, .0165)], sides=15, caps=False, double=True, curve=1), "when": {"half": [1]}}]),
    item("pineapple", "Pineapple", "fruit", "1500-2030", "the Americas, from 1550 the tropics of Asia and Africa", "a pineapple: a knobbly amber barrel of eyes set in spirals, 18 cm, under a stiff crown of grey-green leaves; the Tupi's nana, which Columbus tasted in Guadeloupe in 1493, for two centuries the dearest fruit at a European table and carved on gateposts for welcome",
         SIZES, {"skin": {"pick": ["pineapple", "#b8862e", "#9a8a3a"]}, "eye": "#7a5a26", "leaf": "pineapple-leaf"}, [
        lathe("body", "skin", [[0, 0], *[[K(r * (1.03 if k % 2 else .95)), K(.004 + .0144 * k)] for k, r in enumerate((.036, .044, .05, .053, .055, .056, .0555, .054, .051, .047, .041, .032))], [0, K(.174)]], sides=20, ribs=[10, .07], smooth=True),
        *[{"type": "feathers", "id": f"crown {k + 1}", "material": "leaf", "n": 5, "shape": "pointed", "lift": .0004, "droop": d, "lead": 1, "roots": [[0, 0], [0, 0]], "dir": [-40, 40], "length": [K(L), K(L * .8)], "width": [K(.017), K(.014)], "at": [0, K(.163), 0, a, -pt, 0]}
          for k, (a, pt, L, d) in enumerate([(0, 62, .085, .6), (90, 62, .085, .6), (180, 62, .085, .6), (270, 62, .085, .6), (45, 76, .11, .25), (135, 76, .11, .25), (225, 76, .11, .25), (315, 76, .11, .25)])],
        turned("heart", "leaf", [(.016, .165), (.011, .2), (0, .245)], sides=6)], GRIP(.17)),
    item("mango", "Mango", "fruit", "-2000-2030", "India and South-East Asia, from 1500 the tropics of Africa and the Americas", "a mango: a flattened kidney of a fruit 11 cm long, green, gold or flushed with red, the stalk off its middle; the king of fruits of India, its leaf and fruit the paisley of the weavers",
         SIZES, {"skin": {"pick": ["mango", "#d8a032", "#8aa044", "#c8642e"]}, "stem": "stem"}, [
        turned("body", "skin", [(0, 0), (.026, .006), (.039, .032), (.04, .058), (.03, .088), (.012, .104), (0, .107)], stretch=[1, 1, .8]),
        stem(K(.104), K(.114), .0025, .003)]),
    item("kiwi", "Kiwi fruit", "fruit", "1900-2030", "China, and since 1906 New Zealand", "kiwi fruit, one whole in its brown down, one cut: green flesh, a ring of black seeds round a white heart. The Chinese gooseberry of the Yangtze hills, carried to New Zealand by a schoolteacher in 1904 and named again for the market in 1959",
         SIZES, {"skin": "kiwi-skin", "flesh": "kiwi-flesh", "heart": "egg-white", "seed": "pupil"}, [
        {**turned("whole", "skin", [(0, 0), (.016, .003), (.0245, .024), (.0235, .043), (.012, .058), (0, .06)]), "at": [K(-.03), K(.0245), 0, 30, 0, 90]},
        turned("half", "skin", [(0, 0), (.014, .002), (.0235, .016), (.0248, .03)], [K(.034), 0, K(.016)], caps=False),
        turned("cut", "flesh", [(.0248, .03), (.0235, .0305), (0, .0305)], [K(.034), 0, K(.016)], caps=False, curve=1), turned("middle", "heart", [(.0062, .0304), (.0055, .0312), (0, .0312)], [K(.034), 0, K(.016)], sides=10, curve=1),
        {"id": "seeds", "type": "box", "material": "seed", "size": [K(.003), K(.0012), K(.0014)], "around": {"n": 18, "r": K(.0095), "plane": "xz"}, "at": [K(.034), K(.0309), K(.016)]}]),
    item("avocado", "Avocado", "fruit", "-5000-2030", "Mexico and Central America, since 1900 the warm lands", "an avocado, whole in its pebbled dark skin and halved, the round stone in the yellow-green flesh: ahuacatl of the Aztecs, eaten in Mexico for nine thousand years",
         SIZES, {"skin": {"pick": ["avocado-skin", "#3a4a26"]}, "flesh": "avocado-flesh", "rim": "#a8b84e", "stone": "#7a4a2a"}, [
        {**turned("whole", "skin", [(0, 0), (.026, .005), (.0355, .034), (.029, .066), (.0165, .09), (0, .101)]), "at": [K(-.03), K(.0345), K(-.035), 20, 0, 82]},
        {**turned("half", "skin", [(0, 0), (.026, .005), (.0355, .034), (.029, .066), (.0165, .09), (0, .101)], arc=[180, 360], caps=False), "at": [K(-.045), K(.0352), K(.045), 0, -90, -90]},
        {"id": "face", "type": "plate", "material": "flesh", "thick": K(.002), "at": [K(-.045), K(.0352), K(.045), 0, -90, -90], "outline": [[K(r * sg), K(y)] for sg, rows in ((1, [(0, 0), (.0165, .001), (.026, .005), (.033, .018), (.0355, .034), (.0335, .05), (.029, .066), (.023, .079), (.0165, .09), (.008, .099)]), (-1, [(.008, .099), (.0165, .09), (.023, .079), (.029, .066), (.0335, .05), (.0355, .034), (.033, .018), (.026, .005), (.0165, .001)])) for r, y in rows]},
        ball("pit", "stone", .0165, [K(-.045 + .034), K(.0395), K(.045)], sides=12)]),
    item("persimmon", "Persimmon", "fruit", "-500-2030", "China, Korea and Japan, since 1800 the warm lands", "a persimmon: a squat, four-cornered orange fruit with its dry grey calyx of four leaves; kaki, left orange on the bare autumn tree and strung up to dry under every farmhouse eave in Japan",
         SIZES, {"skin": {"pick": ["persimmon", "#e08426"]}, "calyx": "#8a8450", "stem": "stem"}, [
        turned("body", "skin", [(0, .005), (.02, .001), (.037, .013), (.0385, .03), (.03, .046), (.012, .05), (0, .0475)], sides=16, ribs=[4, .06]),
        {"id": "calyx", "type": "feathers", "material": "calyx", "n": 4, "shape": "rounded", "lift": .0006, "droop": .35, "lead": 1, "roots": [[0, 0], [0, 0]], "dir": [-135, 135], "length": [K(.023), K(.023)], "width": [K(.022), K(.022)], "at": [0, K(.0505), 0, 0, -4, 0]},
        stem(K(.047), K(.061), .0028)]),
    item("lychee", "Lychees", "fruit", "-200-2030", "South China, later India and the tropics", "a sprig of lychees: rough red shells over white flesh, one peeled; the fruit that the Tang emperor had brought by relays of horses a thousand kilometres to Chang'an for Yang Guifei",
         SIZES, {"shell": {"pick": ["lychee", "#a83a3a"]}, "flesh": "egg-white", "stem": "stem", "leaf": "leaf"}, [
        *[turned(f"fruit {i + 1}", "shell", [(0, 0), (.0115, .003), (.0165, .015), (.012, .028), (0, .032)], [K(x), K(y), K(z)], sides=11, ribs=[11, .05]) for i, (x, y, z) in enumerate([(0, 0, 0), (.035, 0, .008), (.012, 0, .034), (-.026, 0, .018), (.018, 0, -.03)])],
        turned("peeled", "flesh", [(0, 0), (.0115, .003), (.015, .014), (.011, .026), (0, .029)], [K(-.05), 0, K(-.01)], sides=11),
        *[{"id": f"stalk {i + 1}", "type": "rod", "material": "stem", "from": P3(x, .03, z), "to": P3(.01, .052, .004), "r": .0011, "sides": 4} for i, (x, z) in enumerate([(0, 0), (.035, .008), (.012, .034), (-.026, .018), (.018, -.03)])],
        {"id": "leaf 1", **fan([K(.01), K(.052), K(.004)], (200, -20, 0), 2, .07, .022, 70, "pointed")}], GRIP(.05)),
    # ---- vegetables
    item("broccoli", "Broccoli", "vegetable", "-500-2030", "Italy, since 1700 Europe, since 1900 everywhere", "a head of broccoli: a thick pale stalk branching into a dome of tight blue-green buds; the Romans' flowering cabbage, Calabria's for two thousand years before the rest of the world ate it",
         SIZES, {"bud": {"pick": ["broccoli", "#486a3c"]}, "bud2": "#557a44", "stalk": "#9ab878"}, [
        turned("stalk", "stalk", [(.018, 0), (.0175, .05), (.03, .085), (.05, .11)], sides=9), ball("heart", "bud", .052, [0, K(.118), 0], sides=12, stretch=[1, .72, 1]), *florets("bud", .05, (11, 9, 6, 1), .0205, .11, .038, 7, "bud2")], GRIP(.03)),
    item("cauliflower", "Cauliflower", "vegetable", "1200-2030", "the Near East and Italy, since 1600 Europe", "a cauliflower: the white curd of buds that never open, in its ring of ribbed blue-green leaves; the Arabs' Syrian cabbage, by way of Cyprus and Genoa to the table of Louis XIV",
         SIZES, {"curd": "cauliflower", "curd2": "#e4dcc2", "leaf": "#6a8f5a", "rib": "#c6d4a8"}, [
        turned("foot", "rib", [(.03, 0), (.05, .02), (.06, .05)], sides=10), ball("heart", "curd", .072, [0, K(.075), 0], sides=14, stretch=[1, .74, 1]), *florets("curd", .066, (12, 11, 7, 1), .0235, .074, .046, 7, "curd2"),
        *[{"id": f"leaves {k + 1}", **fan([0, K(.012), 0], (72 * k + 20, -40, 0), 1, .15, .085, 0, "rounded", "leaf", -.5)} for k in range(5)], *[{"id": f"outer {k + 1}", **fan([0, K(.006), 0], (72 * k + 56, -24, 0), 1, .165, .09, 0, "rounded", "leaf", -.4)} for k in range(5)]], GRIP(.06)),
    item("eggplant", "Aubergine", "vegetable", "-300-2030", "India and China, since 900 the Islamic lands and the Mediterranean", "an aubergine (eggplant): a glossy black-purple club 20 cm long under its green cap; from India by the Persians and the Arabs to Spain, and in white and no bigger than an egg in the English gardens that named it",
         SIZES, {"skin": {"pick": ["aubergine", "aubergine", "#5a2a5e"]}, "cap": "#5a7a3e"}, [
        {**turned("body", "skin", [(0, 0), (.03, .006), (.0405, .045), (.036, .095), (.025, .15), (.019, .178), (0, .19)], sides=14), "at": [K(-.1), K(.0405), 0, 0, 0, -86]},
        {**turned("cap", "cap", [(.0285, .157), (.0235, .174), (.0195, .186), (.008, .194)], sides=10, caps=False, ribs=[5, .22], curve=1), "at": [K(-.1), K(.0405), 0, 0, 0, -86]},
        tube("stalk", "cap", [(.09, .054, 0), (.113, .058, 0), (.13, .066, 0)], [.008, .006, .0065], sides=6)], {"grip": [0, K(.04), 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("pepper", "Bell pepper", "vegetable", "1500-2030", "the Americas, since 1550 the Old World", "a sweet bell pepper: a hollow four-lobed box, red, yellow or green, on a crooked green stalk; of the chillies that Columbus took for the pepper he was looking for, the mild one that Hungary bred",
         SIZES, {"skin": {"pick": ["pepper-red", "pepper-red", "pepper-yellow", "pepper-green"]}, "stalk": "#5a7a3e"}, [
        turned("body", "skin", [(0, .008), (.018, .001), (.032, .012), (.038, .045), (.0415, .072), (.033, .088), (.013, .086), (0, .078)], sides=16, ribs=[4, .2]), tube("stalk", "stalk", [(0, .077, 0), (.001, .093, 0), (.009, .108, 0)], [.011, .005, .006], sides=6)]),
    item("zucchini", "Courgettes", "vegetable", "1850-2030", "Italy, since 1920 everywhere", "two courgettes (zucchini), dark green and finely flecked along their length, a shrivelled yellow flower still on one: the American marrow as the gardeners of Milan learned to pick it, young",
         SIZES, {"skin": {"pick": ["zucchini", "#4a6e34"]}, "stalk": "#9ab06a", "bloom": "#e0a42c"}, [
        *[tube(f"body {i + 1}", "skin", [(x0, .019, z), (x0 + .06, .02, z + b), (x0 + .13, .0205, z + b), (x0 + .19, .019, z)], [.012, .02, .0195, .0125], sides=9) for i, (x0, z, b) in enumerate(((-.1, -.022, -.005), (-.085, .024, .005)))],
        tube("stalks", "stalk", [(.09, .019, -.022), (.108, .021, -.022)], [.0105, .008], sides=5), tube("stalk 2", "stalk", [(.105, .019, .024), (.122, .021, .024)], [.0105, .008], sides=5),
        {"id": "bloom", **fan([K(-.099), K(.019), K(-.022)], (-90, 0, 0), 4, .045, .02, 50, "pointed", "bloom", .2)}], {"grip": [0, K(.02), 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    # ---- nuts
    item("walnut", "Walnuts", "nut", "-2000-2030", "Persia, the Mediterranean, China, Europe", "a few walnuts and one cracked open, the kernel in its halves like a little brain: from the mountains of Persia, the Romans' acorn of Jupiter, thrown at weddings",
         SIZES, {"shell": "walnut-shell", "kernel": "#c89a5e", "seam": "#8a6238"}, [
        *[turned(f"nut {i + 1}", "shell", [(0, 0), (.0125, .003), (.0175, .017), (.0125, .032), (0, .0375)], [K(x), K(y), K(z), a, 0, r], sides=10, ribs=[5, .08]) for i, (x, y, z, a, r) in enumerate([(0, .0165, 0, 0, 84), (.045, .0165, .012, 60, 82), (.014, .0165, .046, 130, 86)])],
        turned("half", "shell", [(0, 0), (.0125, .004), (.0178, .016)], [K(-.045), 0, K(.028)], sides=10, caps=False, double=True), turned("kernel", "kernel", [(.015, .012), (.011, .018), (0, .0175)], [K(-.045), 0, K(.028)], sides=14, ribs=[7, .3])]),
    item("hazelnut", "Hazelnuts", "nut", "-8000-2030", "Europe and Asia Minor", "a handful of hazelnuts, two still in their ragged green husk: the winter bread of the first hunters after the ice, whose shells lie heaped at their camps",
         SIZES, {"shell": "hazelnut", "scar": "#d8c09a", "husk": "#8a9a58"}, [
        *[x for i, (px, pz, a) in enumerate([(0, 0, 0), (.022, .006, 50), (.004, .023, 110), (-.02, .012, 170), (.026, .027, 20)]) for x in (turned(f"nut {i + 1}", "shell", [(0, .0005), (.0072, .0025), (.0085, .0085), (.005, .0155), (0, .0185)], [K(px), 0, K(pz), a, 0, 0], sides=8), turned(f"scar {i + 1}", "scar", [(0, .0002), (.0066, .0022), (.0075, .0031)], [K(px), 0, K(pz)], sides=8, caps=False, curve=1))],
        turned("husk 1", "husk", [(.006, .0), (.0105, .004), (.0115, .012), (.0155, .021)], [K(-.02), 0, K(.012)], sides=12, caps=False, double=True, ribs=[6, .3]), turned("husk 2", "husk", [(.006, .0), (.0105, .004), (.0115, .012), (.0155, .021)], [K(.022), 0, K(.006)], sides=12, caps=False, double=True, ribs=[6, .3])]),
    item("almond", "Almonds", "nut", "-3000-2030", "the Near East, the Mediterranean, India", "a handful of almonds, brown in their skins, two in the pitted buff shell: Aaron's rod budded with them, and the medieval kitchen ground them for milk in Lent",
         SIZES, {"kernel": "almond", "shell": "#c8a878"}, [
        *[turned(f"kernel {i + 1}", "kernel", [(0, 0), (.0062, .003), (.0068, .011), (.0035, .0195), (0, .0235)], [K(x), K(.0036), K(z), a, 90, 0], sides=8, stretch=[1, .55, 1]) for i, (x, z, a) in enumerate([(0, 0, 0), (.02, .004, 40), (.006, .022, 100), (-.018, .012, 160), (.03, .024, 70), (-.006, -.024, 200), (.014, -.02, 310)])],
        *[turned(f"shell {i + 1}", "shell", [(0, 0), (.0105, .004), (.0118, .016), (.006, .03), (0, .036)], [K(x), K(.0078), K(z), a, 90, 0], sides=9, stretch=[1, .68, 1], ribs=[9, .05]) for i, (x, z, a) in enumerate([(-.045, -.01, 20), (-.04, .03, 120)])]]),
    item("peanut", "Peanuts", "nut", "-1500-2030", "South America, since 1550 Africa and China", "peanuts in their netted, waisted shells, one open on its two red-skinned seeds: buried with the lords of Sipan in Peru, carried by the Portuguese to Africa, eaten since at every fair",
         SIZES, {"shell": "peanut", "seed": "#9a4a32"}, [
        *[turned(f"shell {i + 1}", "shell", [(0, 0), (.0066, .003), (.0074, .01), (.0055, .0175), (.0073, .026), (.0062, .034), (0, .038)], [K(x), K(.0072), K(z), a, 90, 0], sides=9, ribs=[9, .07]) for i, (x, z, a) in enumerate([(0, 0, 0), (.022, .01, 60), (-.02, .016, 130), (.006, .03, 20), (.03, -.016, 100)])],
        turned("open", "shell", [(0, 0), (.0066, .003), (.0074, .01), (.0055, .0175), (.0073, .026), (.0062, .034), (0, .038)], [K(-.04), K(.0072), K(-.018), 40, 90, 0], sides=9, arc=[0, 180], caps=False, double=True),
        ball("seeds", "seed", .0052, [[K(-.04 + .01 * math.sin(math.radians(40))), K(.007), K(-.018 + .01 * math.cos(math.radians(40)))], [K(-.04 + .027 * math.sin(math.radians(40))), K(.007), K(-.018 + .027 * math.cos(math.radians(40)))]], sides=8)]),
    # ---- the kitchen's
    item("pasta", "Pasta", "grain", "1150-2030", "Italy, since 1900 everywhere", "dried pasta: a sheaf of spaghetti tied with string and a wooden bowl of short shapes -- the quills of penne, shells, little tubes; al-Idrisi saw the threads of itriyya dried and shipped from Sicily in 1154",
         SIZES, {"dough": "pasta", "dough2": "#e0b860", "string": "hemp", "wood": {"pick": ["oak", "walnut"]}}, [
        {"id": "sheaf", "type": "rod", "material": "dough", "r0": K(.0165), "r1": K(.0165), "from": P3(-.13, .0165, -.07), "to": P3(.13, .0165, -.07), "sides": 12},
        {"id": "ends", "type": "rod", "material": "dough2", "r": K(.0016), "from": P3(-.1335, 0, 0), "to": P3(.1335, 0, 0), "sides": 4, "at": [[0, K(.0165 + r * math.sin(a)), K(-.07 + r * math.cos(a))] for r, n in ((.0155, 11), (.009, 6)) for a in [math.tau * j / n for j in range(n)]]},
        {"id": "string", "type": "rod", "material": "string", "r0": K(.0176), "r1": K(.0176), "from": P3(-.006, .0165, -.07), "to": P3(.006, .0165, -.07), "sides": 12},
        turned("bowl", "wood", [(0, 0), (.04, 0), (.045, .006), (.08, .036), (.088, .056), (.083, .056), (.072, .036), (.04, .014), (0, .012)], [0, 0, K(.06)], sides=20, curve=1),
        turned("heap", "dough2", [(.0745, .044), (.05, .054), (0, .061)], [0, 0, K(.06)], sides=14, caps=False),
        *[{"id": f"quills {i + 1}", "type": "rod", "material": "dough" if i % 2 else "dough2", "r": K(.0042), "from": P3(-.0175, 0, 0), "to": P3(.0175, 0, 0), "sides": 6, "at": [K(r * math.cos(a)), K(.066 - r * .28 + .002 * (i % 3)), K(.06 + r * math.sin(a)), 67 * i, 0, 9 * (i % 3 - 1)]} for i, (r, a) in enumerate([(.012 + .0032 * j, 2.4 * j) for j in range(15)])],
        *[turned(f"shells {i + 1}", "dough", [(.003, 0), (.0085, .008), (.006, .019)], [K(r * math.cos(a)), K(.067 - r * .25), K(.06 + r * math.sin(a)), 50 * i, 90, 20], sides=8, arc=[0, 250], caps=False, double=True) for i, (r, a) in enumerate([(.02 + .0055 * j, 1.1 + 2.1 * j) for j in range(7)])]], {"grip": [0, K(.0165), K(-.07)], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("steak", "Steaks", "meat", "everywhere", "everywhere", "two raw steaks cut across the rib, dark red with a rim of white fat, a marbled eye and the bone at one edge, on butcher's paper",
         SIZES, {"meat": {"pick": ["steak", "#9a2c2a"]}, "fat": "#ecdcc2", "bone": "bone", "paper": "#d8c8a4"}, [
        slab("paper", "paper", (.34, .0016, .24), [0, K(.0008), 0, 6, 0, 0]),
        *[q for i, (x, z, a, y) in enumerate(((-.065, 0, 10, .0135), (.07, .01, 190, .0135))) for q in (
            {"id": f"fat {i + 1}", "type": "plate", "material": "fat", "thick": K(.022), "at": [K(x), K(y), K(z), a, -90, 0], "outline": [[K(u), K(v)] for u, v in ((-.055, -.05), (.01, -.075), (.052, -.05), (.06, .005), (.045, .055), (0, .078), (-.045, .06), (-.058, .01))]},
            {"id": f"meat {i + 1}", "type": "plate", "material": "meat", "thick": K(.0236), "at": [K(x), K(y), K(z), a, -90, 0], "outline": [[K(u), K(v)] for u, v in ((-.053, -.045), (.008, -.065), (.042, -.042), (.05, .004), (.036, .046), (-.002, .066), (-.041, .052), (-.056, .01))]},
            {"id": f"marbling {i + 1}", "type": "sweep", "material": "fat", "r": K(.0015), "sides": 4, "seg": 2, "path": [P3(.0, .0118, -.045), P3(.015, .012, -.012), P3(-.004, .012, .018), P3(.012, .0118, .05)], "at": [K(x), K(y), K(z), a, 0, 0]},
            {"id": f"bone {i + 1}", "type": "sweep", "material": "bone", "section": [K(.011), K(.0245)], "up": [0, 1, 0], "seg": 3, "path": [P3(-.06, 0, -.035), P3(-.064, 0, .01), P3(-.052, 0, .055)], "at": [K(x), K(y), K(z), a, 0, 0]})]], {"grip": [0, K(.0135), 0], "axis": [1, 0, 0], "face": [0, 1, 0]}),
    item("yogurt", "Yogurt", "dairy", "-5000-2030", "the steppes, the Balkans, the Near East, India", "a shallow earthen bowl of set yogurt, its skin dented by a wooden spoon: the milk of ewes, goats and buffaloes that keeps, the Turks' yoghurt and India's dahi",
         SIZES, {"clay": {"pick": ["terracotta", "stoneware", "#7a4a32"]}, "milk": "#f4efe2", "wood": "oak"}, [
        turned("bowl", "clay", [(0, 0), (.045, 0), (.05, .005), (.085, .045), (.092, .07), (.0865, .07), (.079, .045), (.046, .01), (0, .008)], sides=20, curve=1), turned("milk", "milk", [(.0845, .06), (.05, .0615), (.02, .059), (0, .0575)], sides=18, caps=False),
        tube("spoonHandle", "wood", [(.02, .066, .01), (.07, .078, .02), (.15, .095, .035)], [.005, .0045, .0055], sides=6), ball("spoonBowl", "wood", .02, [K(.008), K(.0625), K(.008)], sides=10, stretch=[1.25, .4, 1])], GRIP(.05)),
    item("butter", "Butter", "dairy", "-2500-2030", "the cool lands of Europe, Asia and Africa", "a pat of butter on a wooden board, stamped with the dairy's flower, a slice cut off and the knife beside it",
         SIZES, {"butter": "butter", "stamp": "#d8b04a", "wood": "oak", "steel": "steel", "horn": "horn"}, [
        slab("board", "wood", (.26, .016, .17), [0, K(.008), 0], round=.004), slab("block", "butter", (.11, .055, .07), [K(-.035), K(.0435), 0], round=.005), slab("slice", "butter", (.009, .053, .068), [K(.045), K(.022), K(.002), 0, 0, 72], round=.002),
        {"id": "petals", "type": "sphere", "material": "stamp", "r": K(.007), "sides": 8, "stretch": [1, .3, 1], "around": {"n": 6, "r": K(.013), "plane": "xz"}, "at": [K(-.035), K(.071), 0]}, ball("heart", "stamp", .005, [K(-.035), K(.0712), 0], stretch=[1, .5, 1]),
        {"id": "blade", "type": "plate", "material": "steel", "thick": K(.0015), "at": [K(-.03), K(.0168), K(.062), 0, -90, 0], "outline": [[0, K(-.008)], [K(.085), K(-.008)], [K(.1), 0], [K(.085), K(.007)], [0, K(.006)]]},
        {"id": "handle", "type": "rod", "material": "horn", "r0": K(.007), "r1": K(.006), "from": P3(-.11, .023, .062), "to": P3(-.028, .023, .062), "sides": 8}]),
    # ---- the feasts'
    item("mooncake", "Mooncakes", "feast", "960-2030", "China and its neighbours", "mooncakes for the full moon of the eighth month: three round golden cakes with fluted sides and a flower pressed in the top, one cut open on its dark bean paste and the salted yolk like the moon in it, on a red plate",
         SIZES, {"crust": "mooncake", "press": "#9a5a24", "paste": "#4a2418", "yolk": "#e89a2a", "plate": "lacquer-red"}, [
        turned("plate", "plate", [(0, 0), (.06, 0), (.065, .004), (.115, .014), (.11, .016), (.06, .007), (0, .007)], sides=24, curve=1),
        *[q for i, (x, z) in enumerate(((-.045, -.034), (.045, -.034))) for q in (turned(f"cake {i + 1}", "crust", [(0, .007), (.034, .007), (.036, .012), (.0355, .034), (.033, .037), (.029, .035), (0, .035)], [K(x), 0, K(z)], sides=32, ribs=[16, .06], curve=1), turned(f"rim {i + 1}", "press", [(.027, .0352), (.0255, .0366), (.024, .0352)], [K(x), 0, K(z)], sides=18, curve=1, caps=False), {"id": f"flower {i + 1}", "type": "sphere", "material": "press", "r": K(.0062), "sides": 8, "stretch": [1, .35, 1], "around": {"n": 7, "r": K(.0135), "plane": "xz"}, "at": [K(x), K(.0353), K(z)]}, ball(f"middle {i + 1}", "press", .0058, [K(x), K(.0355), K(z)], stretch=[1, .45, 1]))],
        *[turned(f"half {k}", mat, [(0, a), (r, a), (r, b), (0, b)], [0, 0, K(.05)], sides=32, curve=1, smooth=False, arc=[180, 360], **({"ribs": [16, .06]} if mat == "crust" else {})) for k, mat, r, a, b in (("crust", "crust", .036, .007, .036),)],
        {"id": "cut", "type": "box", "material": "crust", "size": [K(.07), K(.029), K(.002)], "at": [0, K(.0215), K(.0505)]}, {"id": "paste", "type": "box", "material": "paste", "size": [K(.062), K(.0215), K(.002)], "at": [0, K(.0215), K(.0512)]}, ball("yolk", "yolk", .0095, [0, K(.0215), K(.0515)], sides=12, stretch=[1, 1, .15])]),
    item("rice-dumpling", "Rice dumplings (zongzi)", "feast", "-300-2030", "China, Korea, Japan, South-East Asia", "zongzi, the dumplings of the Dragon Boat festival on the fifth of the fifth month: sticky rice folded into a bamboo leaf, a pyramid of four corners tied with coloured thread, three of them on one string and one opened; thrown in the river, they say, so that the fish would leave the poet Qu Yuan alone",
         SIZES, {"leaf": {"pick": ["zongzi-leaf", "#6a7a3e"]}, "fold": "#55682e", "thread": {"pick": ["cord-red", "#d8b04a", "hemp"]}, "rice": "#f0ead8"}, [
        *[q for i, (x, z, a) in enumerate(((-.05, -.02, 0), (.04, -.035, 50), (0, .05, 100))) for q in (
            {"id": f"dumpling {i + 1}", "type": "lathe", "material": "leaf", "profile": [[0, 0], [K(.043), K(.002)], [K(.04), K(.012)], [K(.004), K(.07)], [0, K(.071)]], "sides": 3, "faceted": True, "at": [K(x), 0, K(z), a, 0, 0]},
            {"id": f"folds {i + 1}", "type": "lathe", "material": "fold", "profile": [[K(.0435), K(.004)], [K(.0315), K(.0275)], [K(.0305), K(.0275)]], "sides": 3, "faceted": True, "caps": False, "at": [K(x), 0, K(z), a, 0, 0]},
            {"id": f"thread {i + 1}", "type": "lathe", "material": "thread", "profile": [[K(.0262), K(.035)], [K(.0246), K(.038)], [K(.0236), K(.037)]], "sides": 3, "faceted": True, "caps": False, "at": [K(x), 0, K(z), a, 0, 0]},
            {"id": f"string {i + 1}", "type": "sweep", "material": "thread", "r": K(.0011), "sides": 4, "seg": 2, "path": [P3(x, .07, z), P3(x * .5, .085, z * .5), P3(0, .1, 0)]})],
        {"id": "knot", "type": "sphere", "material": "thread", "r": K(.005), "sides": 6, "at": [0, K(.1), 0]}, {"id": "loop", "type": "sweep", "material": "thread", "r": K(.0011), "sides": 4, "seg": 2, "path": [P3(0, .1, 0), P3(.012, .125, 0), P3(0, .145, 0), P3(-.012, .125, 0), P3(0, .1, 0)]},
        {"id": "open leaf", "type": "plate", "material": "fold", "thick": .0012, "at": [K(.13), K(.0008), K(.03), 30, -90, 0], "outline": [[K(u), K(v)] for u, v in ((-.1, 0), (-.05, -.03), (.03, -.035), (.1, 0), (.03, .035), (-.05, .03))]},
        {"id": "rice", "type": "lathe", "material": "rice", "profile": [[0, K(.001)], [K(.038), K(.002)], [K(.035), K(.011)], [K(.006), K(.056)], [0, K(.058)]], "sides": 3, "faceted": True, "at": [K(.13), 0, K(.03), 20, 0, 0]}], GRIP(.13)),
])
MORE_MATERIALS = {
    "banana": "#e6c234", "banana-green": "#a8b848", "coconut": "#5a3e26", "pineapple": "#c8923a", "pineapple-leaf": "#6a8a5e", "mango": "#c8a83c", "kiwi-skin": "#7a5c38", "kiwi-flesh": "#86b03a", "avocado-skin": "#2e3a22",
    "avocado-flesh": "#dcd488", "persimmon": "#e0702a", "lychee": "#b04444", "broccoli": "#3e6a3a", "cauliflower": "#f0ead6", "aubergine": "#3a1e44", "pepper-red": "#c42a22", "pepper-yellow": "#e8b42a", "pepper-green": "#4a8a34",
    "zucchini": "#3a6030", "walnut-shell": "#b08a5a", "hazelnut": "#a8703a", "almond": "#a8683a", "peanut": "#d0ac74", "pasta": "#ecca74", "steak": "#a83230", "butter": "#f0d678", "mooncake": "#c8843a", "zongzi-leaf": "#7a8a48",
}


def more(names=()):
    """the later foods (`names`, or all): written and listed one by one, after the one before them (code/tools/register.py)"""
    import subprocess
    mpath = os.path.join(ITEMS, "materials.json"); lib = json.load(open(mpath)); new = {k: v for k, v in MORE_MATERIALS.items() if k not in lib["materials"]}
    if new:
        lib["materials"].update({k: {"pattern": "materials/paint", "palette": [v] * 4} for k, v in new.items()})
        with open(mpath + ".new", "w") as f: f.write(json.dumps(lib, indent=1, ensure_ascii=False))
        os.replace(mpath + ".new", mpath)
    after = "food/eggs"
    for k, v in MORE.items():
        if not names or k in names:
            write("food/" + k, v)
            if f'"items/food/{k}"' not in open(os.path.join(ROOT, "assets/index.json")).read():
                subprocess.run([sys.executable, os.path.join(ROOT, "code/tools/register.py"), f"items/food/{k}", "--after", f"items/{after}"], check=True)
        after = "food/" + k


def main():
    for k, v in FOOD.items():
        rounded(k, v["parts"])
        for i, part in enumerate(LEAVES.get(k, [])):
            v["parts"].append({"id": f"leaf {i + 1}", **part})
            v["materials"].setdefault(part["material"], part["material"])
        write("food/" + k, v)
    mpath = os.path.join(ITEMS, "materials.json")
    lib = json.load(open(mpath))
    added = 0
    for k, v in MATERIALS.items():
        if k not in lib["materials"]:
            lib["materials"][k] = {"pattern": "materials/paint", "palette": [v, v, v, v]}; added += 1
    json.dump(lib, open(mpath, "w"), indent=1, ensure_ascii=False)
    ipath = os.path.join(ROOT, "assets", "index.json")
    index = json.load(open(ipath))
    cats = {c["name"]: c for c in index["categories"]}
    if "Items: food" not in cats:
        pos = index["categories"].index(cats["Items: furniture"]) + 1
        index["categories"].insert(pos, {"name": "Items: food", "kind": "item", "paths": []})
        cats = {c["name"]: c for c in index["categories"]}
    cats["Items: food"]["paths"] = ["items/food/" + k for k in FOOD] + [q for q in cats["Items: food"]["paths"] if q[len("items/food/"):] not in FOOD]   # (propgen.py's, and those written by hand)
    open(ipath, "w").write(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    print(len(FOOD), "foods,", added, "materials added")


if __name__ == "__main__":
    more(sys.argv[2:]) if sys.argv[1:2] == ["more"] else main()
