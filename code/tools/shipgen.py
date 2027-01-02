#!/usr/bin/env python3
"""SHIPS AND BOATS (2026-09-30): the vessels of the world up to 1800 as item definitions (assets/items/ships/*.json)
out of reusable COMPONENTS (assets/items/components/: mast, yard, square-sail, lateen-sail, junk-sail, crab-claw-sail,
oar, oars, steering-oar, rudder, figurehead, castle, cabin, outrigger, anchor, cannon, gun-row, ram, shield-row) and the
two primitives items.js gives them: `hull` (a lofted hull: sheer, keel, plan and section lines) and `sail` (a bellied
cloth between corners). Edit this script for the arithmetic, then run it:

    python3 code/tools/shipgen.py        # writes the JSON files and the catalogue's "Items: ships" category
    python3 code/tools/shipgen.py only argo ...      # the named ships alone

A ship's frame: the stern at x = 0, the bow at +x, y up from the keel's lowest point, z across (starboard +z).
Every vessel says its `era` and `region`. Materials are roles: planks (the hull), deck, wood (spars, rails), cloth
(the sails), rope, metal."""
import copy, json, math, os, sys, collections

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../..")
ITEMS = os.path.join(ROOT, "assets", "items")


def write(path, doc):
    full = os.path.join(ITEMS, path + ".json")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full + ".new", "w") as f:
        json.dump(doc, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(full + ".new", full)   # (whoever reads meanwhile gets the old one whole)


def comp(name, about, params, materials, parts, **extra):
    return {"kind": "item", "name": name, "category": "component", "_about": about, "params": params, "materials": materials,
            "parts": parts, **extra}


# ---- COMPONENTS -----------------------------------------------------------------------------------------------------
COMPONENTS = {}

COMPONENTS["mast"] = comp("Mast", "a mast standing from 0 to h, tapering; `top`: none, a topmast doubled above it (top * h more), or a crow's nest (a cup near the head)",
    {"h": 10, "r": 0.16, "top": "none", "topH": 0.5}, {"wood": "pine"}, [
    {"id": "lower", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": [0, "h", 0], "r0": "r", "r1": "r * 0.62"},
    {"id": "cap", "type": "box", "material": "wood", "size": ["r * 3", "r * 1.2", "r * 2"], "at": [0, "h", 0]},
    {"id": "topmast", "type": "rod", "when": {"top": "topmast"}, "material": "wood", "from": ["-r * 0.9", "h * 0.86", 0], "to": ["-r * 0.9", "h * (1 + topH)", 0], "r0": "r * 0.55", "r1": "r * 0.3"},
    {"id": "top", "type": "box", "when": {"top": "topmast"}, "material": "wood", "size": ["r * 9", "r * 0.6", "r * 9"], "at": [0, "h * 0.9", 0]},
    {"id": "nest", "type": "lathe", "when": {"top": "crowsnest"}, "material": "wood", "caps": False, "double": True, "at": [0, "h * 0.86", 0],
     "profile": [["r * 1.1", 0], ["r * 3.2", 0], ["r * 3.4", "r * 4"]]},
    {"id": "nest floor", "type": "lathe", "when": {"top": "crowsnest"}, "material": "wood", "at": [0, "h * 0.86", 0], "profile": [["r * 3.2", 0], ["r * 3.2", "r * 0.3"]]},
])

COMPONENTS["yard"] = comp("Yard", "a spar l long along x about its middle, tapering to both ends",
    {"l": 8, "r": 0.09}, {"wood": "pine"}, [
    {"id": "arm", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": ["l / 2", 0, 0], "r0": "r", "r1": "r * 0.5", "mirror": "x"},
])

COMPONENTS["square-sail"] = comp("Square sail", "a yard w wide with its sail hung from it, h deep, its foot `foot` of its head, bellied `belly` toward +z (the wind behind it); `set` full or furled (rolled on the yard); turned by its parent so its x lies across the ship",
    {"w": 8, "h": 6, "foot": 0.92, "belly": "w * 0.1", "r": "w * 0.011", "set": "full"}, {"wood": "pine", "cloth": "canvas"}, [
    {"id": "yard", "use": "items/components/yard", "params": {"l": "w * 1.08", "r": "r"}},
    {"id": "cloth", "type": "sail", "when": {"set": "full"}, "material": "cloth", "belly": "belly", "at": [0, "-r * 0.6", 0],
     "corners": [["-w / 2", 0], ["w / 2", 0], ["w * foot / 2", "-h"], ["-w * foot / 2", "-h"]]},
    {"id": "furled", "type": "rod", "when": {"set": "furled"}, "material": "cloth", "from": ["-w * 0.5", "-r * 1.5", 0], "to": ["w * 0.5", "-r * 1.5", 0], "r": "h * 0.03", "sides": 8},
])

COMPONENTS["lateen-sail"] = comp("Lateen sail", "the triangular sail of the Mediterranean and the Indian Ocean: a long yard slung from the masthead (the origin) at `tilt` degrees, its TACK low and FORWARD (+x, the bow: fixed near the stem or the deck), its PEAK high and aft; the clew hangs below the peak, aft. In the ship's frame as it is (its x fore and aft), bellied to +z; `set` full or furled (the cloth rolled along the yard). (2026-11-03: the tack had been aft and the peak forward -- every lateen in the catalogue flew backwards; and its third corner doubled the first, a degenerate fan drawn black)",
    {"l": 14, "tilt": 52, "drop": 0.55, "belly": "l * 0.07", "r": "l * 0.009", "set": "full"}, {"wood": "pine", "cloth": "canvas"}, [
    {"id": "yard", "type": "rod", "material": "wood", "from": ["l * 0.42 * cos(tilt * 0.017453)", "-l * 0.42 * sin(tilt * 0.017453)", 0],
     "to": ["-l * 0.58 * cos(tilt * 0.017453)", "l * 0.58 * sin(tilt * 0.017453)", 0], "r0": "r", "r1": "r * 0.7"},
    {"id": "cloth", "type": "sail", "when": {"set": "full"}, "material": "cloth", "belly": "belly", "at": [0, 0, "-r"],
     "corners": [["-l * 0.58 * cos(tilt * 0.017453)", "l * 0.58 * sin(tilt * 0.017453)"], ["l * 0.42 * cos(tilt * 0.017453)", "-l * 0.42 * sin(tilt * 0.017453)"],
                 ["(l * 0.42 * cos(tilt * 0.017453) - l * 0.58 * cos(tilt * 0.017453) + l * 0.12) / 2", "(l * 0.58 * sin(tilt * 0.017453) - l * drop - l * 0.42 * sin(tilt * 0.017453)) / 2"],
                 ["-l * 0.58 * cos(tilt * 0.017453) + l * 0.12", "l * 0.58 * sin(tilt * 0.017453) - l * drop"]]},
    {"id": "furled", "type": "rod", "when": {"set": "furled"}, "material": "cloth", "from": ["l * 0.4 * cos(tilt * 0.017453)", "-l * 0.4 * sin(tilt * 0.017453) - r * 2", 0],
     "to": ["-l * 0.56 * cos(tilt * 0.017453)", "l * 0.56 * sin(tilt * 0.017453) - r * 2", 0], "r": "l * 0.018", "sides": 8},
])

COMPONENTS["junk-sail"] = comp("Junk sail", "the Chinese lug sail: a cloth stiffened by battens across it, its head narrower and raked aft, hung from a yard with a boom at its foot, a quarter of it before the mast (the origin) and the rest abaft; set fore and aft, in the ship's frame as it is. `set` full, or furled: lowered, the battens folded down on the boom in a stack (as a junk's sail comes down)",
    {"w": 9, "h": 11, "battens": 5, "belly": "w * 0.05", "r": "w * 0.01", "set": "full"}, {"wood": "pine", "cloth": "sail-tan"}, [
    {"id": "yard", "type": "rod", "material": "wood", "when": {"set": "full"}, "from": ["-w * 0.64", 0, 0], "to": ["w * 0.12", 0, 0], "r": "r"},
    {"id": "cloth", "type": "sail", "when": {"set": "full"}, "material": "cloth", "belly": "belly", "battens": "battens", "battenR": "r * 0.6", "at": [0, "-r", 0],
     "corners": [["-w * 0.62", 0], ["w * 0.1", 0], ["w * 0.27", "-h"], ["-w * 0.75", "-h"]]},
    {"id": "boom", "type": "rod", "material": "wood", "from": ["-w * 0.78", "-h - r", 0], "to": ["w * 0.3", "-h - r", 0], "r": "r"},
    {"id": "stack", "type": "box", "when": {"set": "furled"}, "material": "cloth", "size": ["w * 1.02", "h * 0.012 * battens + r * 3", "r * 4"], "at": ["-w * 0.24", "-h + h * 0.006 * battens + r * 1.5", 0]},
    {"id": "stack battens", "type": "rod", "when": {"set": "furled"}, "material": "wood", "from": ["-w * 0.76", 0, "r * 2.1"], "to": ["w * 0.28", 0, "r * 2.1"], "r": "r * 0.5",
     "along": {"n": "battens", "from": [0, "-h + r", 0], "to": [0, "-h + h * 0.012 * battens + r * 2", 0]}, "mirror": "z"},
    {"id": "stack yard", "type": "rod", "material": "wood", "when": {"set": "furled"}, "from": ["-w * 0.64", "-h + h * 0.012 * battens + r * 4", 0], "to": ["w * 0.12", "-h + h * 0.012 * battens + r * 4", 0], "r": "r"},
])

COMPONENTS["crab-claw-sail"] = comp("Crab-claw sail", "the Oceanic sail: two spars from one tack (the origin, forward) spreading `spread` degrees apart, rising AFT (-x) and up at `lift` degrees, the cloth between them, the upper spar resting against the mast. `set` full or furled (the spars brought together, the mat rolled between them). (2026-11-03: it had risen forward, away from its mast)",
    {"l": 6, "lift": 62, "spread": 42, "belly": "l * 0.06", "r": "l * 0.012", "set": "full"}, {"wood": "bamboo", "cloth": "matting"}, [
    {"id": "upper", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": ["-l * cos(lift * 0.017453)", "l * sin(lift * 0.017453)", 0], "r0": "r", "r1": "r * 0.6"},
    {"id": "lower", "type": "rod", "material": "wood", "when": {"set": "full"}, "from": [0, 0, 0], "to": ["-l * cos((lift - spread) * 0.017453)", "l * sin((lift - spread) * 0.017453)", 0], "r0": "r", "r1": "r * 0.6"},
    {"id": "cloth", "type": "sail", "when": {"set": "full"}, "material": "cloth", "belly": "belly", "at": [0, 0, "-r"],
     "corners": [[0, 0], ["-l * cos(lift * 0.017453)", "l * sin(lift * 0.017453)"], ["-l * 0.82 * cos((lift - spread / 2) * 0.017453)", "l * 0.82 * sin((lift - spread / 2) * 0.017453)"],
                 ["-l * cos((lift - spread) * 0.017453)", "l * sin((lift - spread) * 0.017453)"]]},
    {"id": "furled", "type": "rod", "when": {"set": "furled"}, "material": "cloth", "from": [0, 0, "r * 2"], "to": ["-l * 0.95 * cos(lift * 0.017453)", "l * 0.95 * sin(lift * 0.017453)", "r * 2"], "r": "r * 2.4", "sides": 8},
])

# (2026-11-22: the ONE oar -- the ships' banks, the gondola's, the yuloh, the canoe's paddle, and propgen's fisher-oar,
#  which places it along z with its own loom and blade colours; the new params' defaults keep the ships' oars as they were)
COMPONENTS["oar"] = comp("Oar", "an oar l long along +x from its handle at the origin: a round loom (`r` at the handle, `taper` of it at its end, `loomL` long -- to the blade by default, `sides` by its radius unless given) and a flat blade at its end (`bladeL` long, `bladeW` wide, `bladeT` thick; role `blade`, the oar's wood unless the user names it)",
    {"l": 4, "r": 0.03, "bladeL": "l * 0.28", "bladeW": 0.15, "bladeT": 0.02, "loomL": "l - bladeL", "taper": 0.9, "sides": None}, {"wood": "ash", "blade": "wood"}, [
    {"id": "loom", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": ["loomL", 0, 0], "r0": "r", "r1": "r * taper", "sides": "sides"},
    {"id": "blade", "type": "box", "material": "blade", "size": ["bladeL", "bladeT", "bladeW"], "at": ["l - bladeL / 2", 0, 0]},
])

COMPONENTS["oars"] = comp("Oars", "a bank of n oars a side, from x = from to x = to at the gunwale's height y and half-breadth z, on both sides; `state` out (thrust out and down `dip` degrees, as rowing) or shipped (run in and laid fore and aft along the inside of the gunwale -- at `lay` z, on a galley's outrigger -- the blades forward, as a ship lies at a quay or sails)",
    {"n": 12, "from": 3, "to": 20, "y": 1.6, "z": 2.2, "l": 4.5, "dip": 18, "reach": 0.3, "state": "out", "lay": 0.9}, {"wood": "ash"}, [
    {"id": "oar", "use": "items/components/oar", "when": {"state": "out"}, "params": {"l": "l"}, "along": {"n": "n", "from": ["from", "y", "z * (1 - reach)"], "to": ["to", "y", "z * (1 - reach)"]},
     "at": [0, 0, 0, -90, 0, "-dip"], "mirror": "z"},
    {"id": "shipped", "use": "items/components/oar", "when": {"state": "shipped"}, "params": {"l": "l"}, "along": {"n": "max(1, round(n / 3))", "from": ["from - l * 0.25", "y + 0.05", "z * lay"], "to": ["max(from, to - l * 0.7)", "y + 0.05", "z * lay"]},
     "at": [0, 0, 0, 0, 0, 2], "mirror": "z"},
])

# (2026-11-22: the oar above, hung blade down -- its handle at l * 0.25 up, rolled -90 so its +x runs down -y; it is
#  1.1 l long, the loom .65 l of it tapering to .9, the blade the lower .6 l, bladeW across x (the oar's thickness, turned)
#  and 5 cm thick (the oar's width); only the tiller is its own)
COMPONENTS["steering-oar"] = comp("Steering oar", "a side rudder: a broad-bladed oar (components/oar, hung blade down) down the starboard quarter, its tiller across the ship",
    {"l": 3.2, "r": 0.05, "bladeW": 0.42}, {"wood": "oak"}, [
    {"id": "oar", "use": "items/components/oar", "at": [0, "l * 0.25", 0, 0, 0, -90],
     "params": {"l": "l * 1.1", "r": "r", "loomL": "l * 0.65", "bladeL": "l * 0.6", "bladeT": "bladeW", "bladeW": 0.05}},
    {"id": "tiller", "type": "rod", "material": "wood", "from": [0, "l * 0.2", 0], "to": [0, "l * 0.25", "-l * 0.35"], "r": "r * 0.6"},
])

COMPONENTS["rudder"] = comp("Rudder", "a stern-hung rudder: a blade h deep and w wide behind the sternpost (at x = 0, the ship's stern to +x), its tiller running forward over the deck",
    {"h": 3, "w": 0.7, "tiller": 2.5, "thick": 0.09}, {"wood": "oak", "metal": "iron"}, [
    {"id": "blade", "type": "plate", "material": "wood", "thick": "thick", "outline": [[0, 0], ["-w * 0.55", 0], ["-w", "-h * 0.35"], ["-w * 0.8", "-h"], [0, "-h"]]},
    {"id": "pintles", "type": "box", "material": "metal", "size": [0.12, 0.08, "thick + 0.06"], "along": {"n": 3, "from": [0, "-h * 0.1", 0], "to": [0, "-h * 0.9", 0]}},
    {"id": "tiller", "type": "rod", "material": "wood", "from": [0, "0.05", 0], "to": ["tiller", "0.25", 0], "r0": 0.06, "r1": 0.04, "when": "tiller"},
])

COMPONENTS["figurehead"] = comp("Figurehead", "what rises at the stem (or the stern): a dragon's head on a curling neck (the longship's), a swan's neck (the Roman merchantman's stern), a scroll, a lion; s scales it (1 = about 2 m)",
    {"s": 1, "style": "dragon"}, {"wood": "oak", "gilt": "gilt"}, [
    {"id": "dragon neck", "type": "sweep", "when": {"style": "dragon"}, "material": "wood", "path": [[0, 0, 0], ["s * 0.25", "s * 0.7", 0], ["s * 0.35", "s * 1.4", 0], ["s * 0.15", "s * 1.9", 0]], "radii": ["s * 0.24", "s * 0.2", "s * 0.15", "s * 0.13"]},
    {"id": "dragon head", "type": "box", "when": {"style": "dragon"}, "material": "wood", "size": ["s * 0.75", "s * 0.32", "s * 0.28"], "round": "s * 0.06", "at": ["s * 0.45", "s * 2.0", 0, 0, 0, 20]},
    {"id": "dragon jaw", "type": "box", "when": {"style": "dragon"}, "material": "wood", "size": ["s * 0.5", "s * 0.1", "s * 0.22"], "at": ["s * 0.5", "s * 1.8", 0, 0, 0, 35]},
    {"id": "dragon eye", "type": "sphere", "when": {"style": "dragon"}, "material": "gilt", "r": "s * 0.05", "at": ["s * 0.55", "s * 2.12", "s * 0.15"], "mirror": "z"},
    {"id": "dragon crest", "type": "plate", "when": {"style": "dragon"}, "material": "wood", "thick": "s * 0.04", "at": ["s * 0.2", "s * 1.5", 0, 90, 0, 0],
     "outline": [[0, 0], ["s * 0.3", "s * 0.35"], ["s * 0.12", "s * 0.3"], ["s * 0.15", "s * 0.6"], ["s * 0.0", "s * 0.55"]]},
    {"id": "swan neck", "type": "sweep", "when": {"style": "swan"}, "material": "wood", "path": [[0, 0, 0], ["s * 0.15", "s * 0.8", 0], ["s * 0.45", "s * 1.5", 0], ["s * 0.3", "s * 2.0", 0], ["s * -0.1", "s * 2.1", 0]], "radii": ["s * 0.2", "s * 0.16", "s * 0.13", "s * 0.13", "s * 0.1"]},
    {"id": "swan head", "type": "box", "when": {"style": "swan"}, "material": "wood", "size": ["s * 0.45", "s * 0.16", "s * 0.16"], "round": "s * 0.05", "at": ["s * -0.25", "s * 2.05", 0]},
    {"id": "scroll", "type": "sweep", "when": {"style": "scroll"}, "material": "gilt", "path": [[0, 0, 0], ["s * 0.3", "s * 0.5", 0], ["s * 0.5", "s * 0.95", 0], ["s * 0.35", "s * 1.2", 0], ["s * 0.15", "s * 1.05", 0], ["s * 0.28", "s * 0.9", 0]], "radii": ["s * 0.16", "s * 0.13", "s * 0.1", "s * 0.08", "s * 0.06", "s * 0.05"]},
    {"id": "lion body", "type": "box", "when": {"style": "lion"}, "material": "gilt", "size": ["s * 0.5", "s * 0.9", "s * 0.4"], "round": "s * 0.1", "at": ["s * 0.15", "s * 0.55", 0, 0, 0, -20]},
    {"id": "lion head", "type": "sphere", "when": {"style": "lion"}, "material": "gilt", "r": "s * 0.24", "at": ["s * 0.4", "s * 1.15", 0]},
    {"id": "lion mane", "type": "lathe", "when": {"style": "lion"}, "material": "gilt", "at": ["s * 0.32", "s * 1.05", 0, 0, 0, 70], "profile": [["s * 0.3", 0], ["s * 0.33", "s * 0.15"], ["s * 0.2", "s * 0.3"]]},
])

COMPONENTS["ladder"] = comp("Ship's ladder", "steep steps up to a deck h over the one it stands on, w wide: the origin under the upper deck's edge, the foot of the steps toward -x",
    {"h": 2, "w": 0.8, "n": "max(2, round(h / 0.27))", "tread": 0.21}, {"wood": "pine"}, [
    {"id": "tread", "type": "box", "material": "wood", "size": ["tread + 0.03", 0.05, "w"], "along": {"n": "n - 1", "from": ["-tread * (n - 1.5)", "h / n - 0.025", 0], "to": ["-tread / 2", "h - h / n - 0.025", 0]}},
    {"id": "string", "type": "rod", "material": "wood", "from": ["-tread * n", 0, "w / 2"], "to": [0, "h", "w / 2"], "r": 0.045, "sides": 4, "mirror": "z"},
])

COMPONENTS["castle"] = comp("Castle", "a fighting platform raised on posts: a forecastle or an aftcastle, d long (along x, from its origin forward) and w wide, its floor h up, with a parapet round it (crenellated when `crenels`) but at the origin's end, where a ladder comes up",
    {"w": 5, "d": 4, "h": 2.5, "rail": 1.0, "crenels": 1, "posts": 4}, {"wood": "planks", "deck": "deck"}, [
    {"id": "steps", "use": "items/components/ladder", "params": {"h": "h"}, "at": [0, 0, 0]},
    # (the floor's TOP is at h: the parapet stands on it from there up -- centred on h, its upper half lay inside the
    #  walls' feet, two textures over the same place)
    {"id": "floor", "type": "box", "material": "deck", "size": ["d", 0.12, "w"], "at": ["d / 2", "h - 0.06", 0]},
    {"id": "side", "type": "box", "material": "wood", "size": ["d", "rail", 0.08], "at": ["d / 2", "h + rail / 2", "w / 2 - 0.04"], "mirror": "z"},
    {"id": "end", "type": "box", "material": "wood", "size": [0.08, "rail", "w"], "at": ["d - 0.04", "h + rail / 2", 0]},
    {"id": "crenel side", "type": "box", "when": "crenels", "material": "wood", "size": [0.35, 0.3, 0.08], "along": {"n": "max(2, round(d / 0.8))", "from": [0.3, "h + rail + 0.15", "w / 2 - 0.04"], "to": ["d - 0.3", "h + rail + 0.15", "w / 2 - 0.04"]}, "mirror": "z"},
    {"id": "crenel end", "type": "box", "when": "crenels", "material": "wood", "size": [0.08, 0.3, 0.35], "along": {"n": "max(2, round(w / 0.8))", "from": ["d - 0.04", "h + rail + 0.15", "-w / 2 + 0.3"], "to": ["d - 0.04", "h + rail + 0.15", "w / 2 - 0.3"]}},
    {"id": "post", "type": "rod", "material": "wood", "r": 0.09, "from": [0, 0, 0], "to": [0, "h - 0.12", 0], "when": "posts",
     "at": [["d * 0.12", 0, "w * 0.4"], ["d * 0.88", 0, "w * 0.4"]], "mirror": "z"},
])

COMPONENTS["cabin"] = comp("Cabin", "a deckhouse: d long (from its origin forward), w wide, h high, a flat or pitched roof, windows along its sides and back",
    {"w": 4, "d": 5, "h": 2.2, "roof": "flat", "windows": 2, "door": 0}, {"wood": "planks", "roofm": "planks-tarred", "glass": "#3a4a54"}, [
    {"id": "walls", "type": "box", "when": {"door": 0}, "material": "wood", "size": ["d", "h", "w"], "at": ["d / 2", "h / 2", 0]},
    # (`door`: a room, with a way in at its forward end)
    {"id": "side", "type": "box", "when": "door", "material": "wood", "size": ["d", "h", 0.08], "at": ["d / 2", "h / 2", "w / 2 - 0.04"], "mirror": "z"},
    {"id": "back", "type": "box", "when": "door", "material": "wood", "size": [0.08, "h", "w"], "at": [0.04, "h / 2", 0]},
    {"id": "front", "type": "box", "when": "door", "material": "wood", "size": [0.08, "h", "w / 2 - 0.45"], "at": ["d - 0.04", "h / 2", "w / 4 + 0.225"], "mirror": "z"},
    {"id": "lintel", "type": "box", "when": "door", "material": "wood", "size": [0.08, "h - 1.85", 0.9], "at": ["d - 0.04", "h / 2 + 0.925", 0]},
    {"id": "flat roof", "type": "box", "when": {"roof": "flat"}, "material": "roofm", "size": ["d + 0.3", 0.1, "w + 0.3"], "at": ["d / 2", "h + 0.05", 0]},
    {"id": "pitched roof", "type": "plate", "when": {"roof": "pitched"}, "material": "roofm", "thick": "d + 0.3", "at": ["d / 2", "h", 0, 90, 0, 0],
     "outline": [["-w / 2 - 0.15", 0], ["w / 2 + 0.15", 0], [0, "w * 0.35"]]},
    {"id": "window", "type": "box", "material": "glass", "size": [0.5, 0.5, 0.14], "along": {"n": "windows", "from": ["d * 0.25", "h * 0.6", "w / 2 - 0.04"], "to": ["d * 0.75", "h * 0.6", "w / 2 - 0.04"]}, "mirror": "z"},
    {"id": "stern window", "type": "box", "material": "glass", "size": [0.14, 0.5, 0.5], "along": {"n": "windows", "from": [0.04, "h * 0.6", "-w * 0.25"], "to": [0.04, "h * 0.6", "w * 0.25"]}},
])

COMPONENTS["outrigger"] = comp("Outrigger", "a float l long lying `out` to starboard on `booms` booms from the hull at the origin's height, `inboard` of the middle to the other side, going down `drop` to the float",
    {"l": 5, "r": 0.22, "out": 2.5, "booms": 2, "boomR": 0.05, "span": 2.4, "inboard": 0, "drop": 0.2}, {"wood": "pine", "rope": "hemp"}, [
    {"id": "float", "type": "lathe", "material": "wood", "at": ["-l / 2", "-drop - 0.1", "out", 0, 0, -90],
     "profile": [[0, 0], ["r * 0.7", "l * 0.12"], ["r", "l * 0.5"], ["r * 0.7", "l * 0.88"], [0, "l"]]},
    {"id": "boom", "type": "rod", "material": "wood", "from": [0, 0, "-inboard"], "to": [0, "-drop", "out"], "r": "boomR", "along": {"n": "booms", "from": ["-span / 2", 0, 0], "to": ["span / 2", 0, 0]}},
    {"id": "lashing", "type": "ring", "material": "rope", "r": "boomR * 1.6", "tube": "boomR * 0.4", "along": {"n": "booms", "from": ["-span / 2", "-drop", "out"], "to": ["span / 2", "-drop", "out"]}, "smooth": False, "stations": 12, "sides": 6},
])

COMPONENTS["anchor"] = comp("Anchor", "an anchor h tall hanging by its ring at the origin: a shank, two curved arms with flukes, a wooden stock across the top",
    {"h": 2.2}, {"metal": "iron", "wood": "oak"}, [
    {"id": "ring", "type": "ring", "material": "metal", "r": "h * 0.07", "tube": "h * 0.012", "at": [0, "-h * 0.07", 0, 0, 90, 0], "smooth": False, "stations": 12, "sides": 6},
    {"id": "shank", "type": "rod", "material": "metal", "from": [0, "-h * 0.12", 0], "to": [0, "-h", 0], "r": "h * 0.02"},
    {"id": "arm", "type": "sweep", "material": "metal", "path": [[0, "-h", 0], ["h * 0.18", "-h * 0.96", 0], ["h * 0.34", "-h * 0.8", 0]], "r": "h * 0.02", "mirror": "x"},
    {"id": "fluke", "type": "plate", "material": "metal", "thick": "h * 0.012", "at": ["h * 0.34", "-h * 0.8", 0], "outline": [[0, 0], ["-h * 0.12", "-h * 0.1"], ["h * 0.02", "-h * 0.16"]], "mirror": "x"},
    {"id": "stock", "type": "box", "material": "wood", "size": ["h * 0.55", "h * 0.045", "h * 0.045"], "at": [0, "-h * 0.2", 0, 90, 0, 0]},
])

COMPONENTS["cannon"] = comp("Cannon", "a ship's gun on its carriage, its muzzle to +x: a bronze or iron barrel l long, the truck carriage under it",
    {"l": 2.4, "bore": 0.11}, {"metal": "iron", "wood": "oak"}, [
    {"id": "barrel", "type": "lathe", "material": "metal", "at": ["-l * 0.4", "bore * 3.2", 0, 0, 0, -90],
     "profile": [["bore * 1.6", 0], ["bore * 1.7", "l * 0.05"], ["bore * 1.5", "l * 0.06"], ["bore * 1.3", "l * 0.55"], ["bore * 1.35", "l * 0.57"], ["bore * 1.05", "l * 0.9"], ["bore * 1.3", "l * 0.96"], ["bore * 1.25", "l"]]},
    {"id": "cascabel", "type": "sphere", "material": "metal", "r": "bore * 0.7", "at": ["-l * 0.47", "bore * 3.2", 0]},
    {"id": "carriage", "type": "box", "material": "wood", "size": ["l * 0.5", "bore * 2.2", "bore * 3"], "at": ["-l * 0.2", "bore * 1.9", 0]},
    {"id": "truck", "type": "lathe", "material": "wood", "at": ["-l * 0.35", "bore * 0.9", "bore * 1.8", 0, 0, 0], "profile": [["bore * 0.9", "-bore * 0.3"], ["bore * 0.9", "bore * 0.3"]], "sides": 10,
     "stretch": [1, 1, 1], "mirror": "z"},
    {"id": "truck fore", "type": "lathe", "material": "wood", "at": ["-l * 0.05", "bore * 0.8", "bore * 1.8", 0, 0, 0], "profile": [["bore * 0.8", "-bore * 0.3"], ["bore * 0.8", "bore * 0.3"]], "sides": 10, "mirror": "z"},
])

COMPONENTS["gun-row"] = comp("Gun row", "a broadside: n gun ports along a side from x = from to x = to at height y in a hull of half-breadth z, each a dark port with its lid hinged at the top and a gun behind it -- on both sides. `open` (default 1: at sea, cleared for action): over its first half the lids swing up and out, over the second the guns run out through the ports",
    {"n": 10, "from": 4, "to": 40, "y": 3, "z": 5, "bore": 0.11, "reach": 0.5, "open": 1}, {"metal": "iron", "port": "#1a1612", "lid": "#5a3a22"}, [
    {"id": "port", "type": "box", "material": "port", "size": ["bore * 6", "bore * 5.5", 0.14], "along": {"n": "n", "from": ["from", "y", "z - 0.04"], "to": ["to", "y", "z - 0.04"]}, "mirror": "z"},   # (its frame right through the planks: the side runs in and out a little between the guns)
    # (the lid, hinged along the port's top edge: up and out over the first half of `open`)
    {"id": "lid", "type": "hinge", "pivot": [0, "bore * 2.95", "0.04"], "axis": [1, 0, 0], "max": -80, "range": [0, 0.5],
     "along": {"n": "n", "from": ["from", "y", "z"], "to": ["to", "y", "z"]}, "mirror": "z",
     "parts": [{"id": "lidBoard", "type": "box", "material": "lid", "size": ["bore * 6.4", "bore * 5.9", 0.06], "at": [0, 0, 0.04]}]},
    # (the gun, run in behind the shut lid: out through the port over the second half)
    {"id": "gun", "type": "slide", "move": [0, 0, "reach + 0.05"], "range": [0.5, 1],
     "along": {"n": "n", "from": ["from", "y", "z - 0.15 - reach"], "to": ["to", "y", "z - 0.15 - reach"]}, "mirror": "z",
     "parts": [{"id": "muzzle", "type": "rod", "material": "metal", "from": [0, 0, 0], "to": [0, 0, "reach"], "r0": "bore * 1.35", "r1": "bore * 1.25"}]},
])

COMPONENTS["shrouds"] = comp("Shrouds", "a mast's standing rigging, both sides, the mast at x = 0: n lower shrouds fanning from the masthead (y = top) to the rail (y = foot, z), abaft the mast to a little before it; with `rat` five ratlines across them; with `topmast` three topmast shrouds from ttop to the lower masthead's crosstrees (tfoot), spread by the mast's radius mr",
    {"top": 10, "foot": 2, "z": 3, "n": 4, "r": 0.03, "rat": 0, "topmast": 0, "ttop": 15, "tfoot": 9, "mr": 0.2}, {"rope": "rope"}, [
    {"id": "shroud", "type": "rod", "material": "rope", "each": "n", "from": [0, "top", 0], "to": ["(top - foot) * (-0.2 + 0.3 * i / max(1, n - 1))", "foot", "z"], "r": "r", "sides": 4, "mirror": "z"},
    {"id": "ratline", "type": "rod", "material": "rope", "each": {"n": 5, "as": "j"}, "when": "rat", "r": 0.012, "sides": 3, "mirror": "z",
     "from": ["(top - foot) * -0.2 * (0.86 - 0.14 * j)", "foot + (top - foot) * (0.14 + 0.14 * j)", "z * (0.86 - 0.14 * j)"],
     "to": ["(top - foot) * 0.1 * (0.86 - 0.14 * j)", "foot + (top - foot) * (0.14 + 0.14 * j)", "z * (0.86 - 0.14 * j)"]},
    {"id": "topshroud", "type": "rod", "material": "rope", "each": {"n": 3, "as": "k"}, "when": "topmast", "from": [0, "ttop", 0], "to": ["mr * (-3 + 2.5 * k)", "tfoot", "mr * 4.4"], "r": 0.02, "sides": 4, "mirror": "z"},
])

COMPONENTS["ram"] = comp("Ram", "the bronze beak at a war galley's stem, at the waterline, thrust `l` forward of the origin",
    {"l": 1.6, "h": 0.5}, {"metal": "bronze"}, [
    {"id": "beak", "type": "plate", "material": "metal", "at": [0, 0, 0, 90, 0, 0], "thick": "h", "taper": ["h", "h * 0.6"],
     "outline": [[0, "h * 0.7"], ["l", "h * 0.4"], ["l * 1.02", "-h * 0.1"], ["l * 0.9", "-h * 0.45"], [0, "-h * 0.6"]]},
])

COMPONENTS["shield-row"] = comp("Shield row", "round shields hung overlapping along both gunwales, n a side from x = from to x = to at height y and half-breadth z, faces out",
    {"n": 10, "from": 3, "to": 20, "y": 1.7, "z": 2.3, "w": 0.85}, {}, [
    {"id": "shield", "use": "items/shields/round", "params": {"w": "w"}, "along": {"n": "n", "from": ["from", "y", "z"], "to": ["to", "y", "z"]}, "at": [0, 0, 0, 0, 0, 0], "mirror": "z"},
])

COMPONENTS["bowsprit"] = comp("Bowsprit", "the spar over the stem, l long, `steeve` degrees above the horizontal, from the origin forward",
    {"l": 12, "r": 0.16, "steeve": 22}, {"wood": "pine"}, [
    {"id": "spar", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": ["l * cos(steeve * 0.017453)", "l * sin(steeve * 0.017453)", 0], "r0": "r", "r1": "r * 0.55"},
])

COMPONENTS["awning"] = comp("Awning", "a cloth roof on posts over a deck: d long from the origin forward, w wide, h up",
    {"w": 4, "d": 6, "h": 2}, {"wood": "pine", "cloth": "canvas"}, [
    {"id": "post", "type": "rod", "material": "wood", "r": 0.05, "from": [0, 0, 0], "to": [0, "h", 0], "at": [["d * 0.1", 0, "w * 0.45"], ["d * 0.9", 0, "w * 0.45"]], "mirror": "z"},
    {"id": "cloth", "type": "sail", "material": "cloth", "belly": "-w * 0.05", "at": [0, "h", "-w / 2", 0, -90, 0],
     "corners": [[0, 0], ["d", 0], ["d", "-w"], [0, "-w"]]},
])


COMPONENTS["hatch"] = comp("Hatch", "a cargo hatch in a deck: a raised coaming w across and d long round a dark opening (its grating), the origin at its centre on the deck -- the ship's `hold` anchor stands over it",
    {"w": 2, "d": 2.5, "h": 0.35}, {"wood": "oak", "grate": "#2a2018"}, [
    {"id": "coaming side", "type": "box", "material": "wood", "size": ["d", "h", 0.14], "at": [0, "h / 2", "w / 2 - 0.07"], "mirror": "z"},
    {"id": "coaming end", "type": "box", "material": "wood", "size": [0.14, "h", "w"], "at": ["d / 2 - 0.07", "h / 2", 0], "mirror": "x"},
    {"id": "opening", "type": "box", "material": "grate", "size": ["d - 0.2", 0.04, "w - 0.2"], "at": [0, "h * 0.7", 0]},
    {"id": "grating", "type": "box", "material": "wood", "size": [0.06, 0.05, "w - 0.22"], "along": {"n": "max(2, round(d / 0.35))", "from": ["-d / 2 + 0.2", "h * 0.75", 0], "to": ["d / 2 - 0.2", "h * 0.75", 0]}},
])

COMPONENTS["bitts"] = comp("Bitts", "a pair of stout posts with a crosspiece, where the mooring lines and cables are made fast -- the ship's `moor` anchors are at them (s: their height)",
    {"s": 0.8, "gap": 0.6}, {"wood": "oak"}, [
    {"id": "post", "type": "box", "material": "wood", "size": ["s * 0.28", "s", "s * 0.28"], "at": [0, "s / 2", "gap / 2"], "mirror": "z"},
    {"id": "cross", "type": "box", "material": "wood", "size": ["s * 0.18", "s * 0.18", "gap + s * 0.5"], "at": ["s * 0.12", "s * 0.62", 0]},
])

COMPONENTS["headsail"] = comp("Headsail", "a triangular staysail or jib set on a stay: its head at the origin (high on a mast), its tack at (x, y) forward and down (on the bowsprit or the stem), the clew `aft` back from the tack and `lift` above it; `set` full or furled (stowed along its stay)",
    {"x": 10, "y": -12, "aft": 6, "lift": 1, "belly": "x * 0.03", "set": "full"}, {"cloth": "canvas", "rope": "hemp"}, [
    {"id": "cloth", "type": "sail", "when": {"set": "full"}, "material": "cloth", "belly": "belly",
     "corners": [[0, 0], ["x", "y"], ["x - aft / 2", "y + lift / 2"], ["x - aft", "y + lift"]]},
    {"id": "furled", "type": "rod", "when": {"set": "furled"}, "material": "cloth", "from": ["x * 0.15", "y * 0.15", 0], "to": ["x * 0.92", "y * 0.92", 0], "r": "abs(y) * 0.012 + 0.04", "sides": 6},
    # (2026-12-08: the stay it is set on, head to tack -- furled, the cloth hung on nothing between them)
    {"id": "stay", "type": "rod", "material": "rope", "from": [0, 0, 0], "to": ["x", "y", 0], "r": 0.025, "sides": 4},
])

# ---- SHIPS ------------------------------------------------------------------------------------------------------------
# helpers: the parts a kind of rig adds
def mast(x, y, h, r=None, top="none", topH=0.5):
    return {"id": f"mast {x}", "use": "items/components/mast", "params": {"h": h, "r": r or round(h * 0.014, 3), "top": top, "topH": topH}, "at": [x, y, 0]}


def square(x, y, w, h, belly=None, foot=0.92, set_="set"):
    p = {"w": w, "h": h, "foot": foot, "set": set_}
    if belly is not None:
        p["belly"] = belly
    return {"id": f"square sail {x} {y}", "use": "items/components/square-sail", "params": p, "at": [x, y, 0, 90, 0, 0]}


def lateen(x, y, l, tilt=52, drop=0.55, set_="set", tack=None):
    """a lateen slung from the masthead (x, y); `tack` (a height): the yard's tilt follows from it, so its forward end
    comes down to the stem or the deck there (a lateen's tack is made fast low forward, not flown in the air)"""
    if tack is not None:
        v = f"min(0.97, max(0.3, (({y}) - ({tack})) / (({l}) * 0.42)))"
        tilt = f"atan2({v}, sqrt(1 - {v} * {v})) / 0.017453"
    return {"id": f"lateen {x}", "use": "items/components/lateen-sail", "params": {"l": l, "tilt": tilt, "drop": drop, "set": set_}, "at": [x, y, 0]}


def lateen_rig(x, base, h, l, r=0.2, drop=0.55, steep=0.32, tackH=1.2, rake=0, sid=None):
    """a mast `h` tall standing at (x, base) and its lateen: the yard hoisted no higher than lets its forward end come
    down to `tackH` above the mast's foot at a slant of about asin(steep / 0.42) (.32 about 50 degrees, a Mediterranean
    lateen; .25 about 36, a dhow's); `rake` degrees the mast leans forward (a felucca's, a xebec's foremast)"""
    import math
    hoist = f"min(({h}) * 0.92, ({l}) * {steep} + {tackH})"
    h = f"({hoist}) * 1.06"   # (the mast ends just over its yard's sling: a bare pole standing on above it looked a second mast)
    if rake:
        sx, cy = round(math.sin(math.radians(rake)), 4), round(math.cos(math.radians(rake)), 4)
        top = [f"{x} + ({hoist}) * {sx}", f"{base} + ({hoist}) * {cy}"]
        m = {"id": f"mast {x}", "use": "items/components/mast", "params": {"h": h, "r": r}, "at": [x, base, 0, 0, 0, -rake]}
    else:
        top = [x, f"{base} + {hoist}"]
        m = mast(x, base, h, r=r)
    lt = lateen(top[0], top[1], l, drop=drop, tack=f"{base} + {tackH}")
    if sid:
        lt["id"] = sid
    return [m, lt]


def crab(tx, ty, l, base, lift=62, spread=40, r=0.07, sid="sail"):
    """a crab-claw sail with its tack at (tx, ty) (forward), its spars rising aft, and the mast from `base` up to where
    the upper spar rests on it (at .55 of its length)"""
    import math
    c, s_ = round(math.cos(math.radians(lift)) * 0.55, 4), round(math.sin(math.radians(lift)) * 0.55, 4)
    mx, my = f"{tx} - ({l}) * {c}", f"{ty} + ({l}) * {s_}"
    return [{"id": f"mast {sid}", "type": "rod", "material": "wood", "from": [mx, base, 0], "to": [mx, f"{my} + ({l}) * 0.04", 0], "r0": r, "r1": round(r * 0.65, 3)},
            {"id": sid, "use": "items/components/crab-claw-sail", "params": {"l": l, "lift": lift, "spread": spread, "set": "set"}, "at": [tx, ty, 0]}]


def headsail(head, tack, aft, lift=None, sid="jib"):
    """a staysail or jib from `head` [x, y] (high on a mast) down to `tack` [x, y] (the bowsprit, the stem)"""
    dx, dy = f"({tack[0]}) - ({head[0]})", f"({tack[1]}) - ({head[1]})"
    return {"id": sid, "use": "items/components/headsail", "params": {"x": dx, "y": dy, "aft": aft, "lift": lift or f"abs({dy}) * 0.12", "set": "set"}, "at": [head[0], head[1], 0]}


def stay(a, b, r=0.02):
    return {"id": f"stay {a[0]}-{b[0]}", "type": "rod", "material": "rope", "from": a, "to": b, "r": r, "sides": 4}


def beside(plan, ts, y, out=0.0):
    """places along the hull's side at its widest, on its `plan`: for what stands or sticks out there [x, y, z]"""
    return [[f"L * {t}", y, f"B * {round(line_at(plan, t) / 2 + out, 4)}"] for t in ts]


def on_bowsprit(x, foot, y, steeve):
    """the place [x, y, z] on a bowsprit standing on (foot, y), at x (both shares of L), `steeve` degrees up"""
    import math
    return [f"L * {x}", f"{y} + L * {round((x - foot) * math.tan(math.radians(steeve)), 4)}", 0]


def hull(L, B, D, **kw):
    # (`lean`, 2026-11-22: the rail, keel beam and ribs through the stations themselves, and a `double` hull's back on
    #  its skin alone -- items.js hull; a knarr's hull 10072 -> 3816 triangles, a cog's 2772 -> 1860, nothing seen lost)
    return {"id": "hull", "type": "hull", "material": "planks", "length": L, "beam": B, "depth": D, **kw, "lean": True}


def house(a, b, y, h, rail=1.0, **kw):
    """a castle, a quarterdeck, a cabin on the hull's own lines (shiphouses.js): from a to b of its length, on the deck
    at y, its floor h over that; its open end looks along the deck: a stern house's forward, a forecastle's aft"""
    return {"from": a, "to": b, "y": y, "h": h, "rail": rail, "open": "to" if a < 0.5 else "from", **kw}


def ship(name, era, region, about, params, materials, parts, **extra):
    mats = {"planks": "planks", "deck": "deck", "wood": "pine", "cloth": "canvas", "rope": "hemp", "metal": "iron"}
    mats.update(materials)
    ps = {"set": {"pick": ["full", "full", "furled"]}}
    # STATES (2026-11-03): `set` full | furled -- every sail on board (square, lateen, junk, crab claw, headsails, the
    # spanker); `oars` out | shipped -- every bank of oars (only a ship that has them). The game passes them as params
    # (assets/world/ships.json `states`: moored, sailing, rowing); the seed picks them otherwise.
    banks = [p_ for p_ in parts if p_.get("use") == "items/components/oars"]
    for b in banks:
        b["params"].setdefault("state", "oars")
    if banks:
        ps["oars"] = {"pick": ["out", "shipped"]}
    for p_ in parts:   # (a sail drawn straight into the ship -- a spanker, a jib -- comes and goes with `set`)
        if p_.get("type") == "sail" and "when" not in p_:
            p_["when"] = {"set": "full"}
    ps.update(params)
    return {"kind": "item", "name": name, "category": "ship", "era": era, "region": region, "_about": about, "params": ps, "materials": mats, "parts": parts, **extra}


SHIPS = {}

SHIPS["dugout"] = ship("Dugout canoe", "-8000-1900", "everywhere", "a log hollowed out: the first boat, and a river's and a lagoon's boat still -- blunt ends, a round bottom, two thwarts",
    {"L": [4.2, 6], "B": 0.72, "D": 0.48}, {"planks": "oak-grey", "wood": "oak-grey"}, [
    hull("L", "B", "D", fullness=0.4, double=True, stations=16, sides=5, plan=[[0, 0.25], [0.15, 0.8], [0.5, 1], [0.85, 0.8], [1, 0.25]],
         keel=[[0, "D * 0.25"], [0.15, 0], [0.85, 0], [1, "D * 0.25"]], sheer=[[0, "D * 1.05"], [0.5, "D"], [1, "D * 1.05"]],
         thwarts={"n": 2, "y": "D * 0.7", "w": 0.18, "from": 0.3, "to": 0.7}),
])

SHIPS["reed-boat"] = ship("Reed boat", "-4000-1900", "Egypt, Mesopotamia, Lake Titicaca", "bundles of reed lashed into a boat, both ends swept up into points -- the Nile's papyrus skiff, the totora boat of Titicaca",
    {"L": [4, 6], "B": "L * 0.28", "D": "B * 0.45"}, {"planks": "reed", "wood": "reed", "rope": "hemp"}, [
    hull("L", "B", "D", fullness=0.45, stations=20, sides=6, plan=[[0, 0.02], [0.2, 0.75], [0.5, 1], [0.8, 0.75], [1, 0.02]],
         keel=[[0, "D * 1.3"], [0.1, "D * 0.3"], [0.3, 0], [0.7, 0], [0.9, "D * 0.3"], [1, "D * 1.3"]],
         sheer=[[0, "D * 2.1"], [0.15, "D * 1.2"], [0.5, "D"], [0.85, "D * 1.2"], [1, "D * 2.1"]], rail="B * 0.13", railMaterial="wood",
         ribs={"n": 7, "w": 0.05, "from": 0.2, "to": 0.8}, ribMaterial="rope"),   # (its lashings, round the bundles: rings that lay flat went round nothing)
])

SHIPS["egyptian-boat"] = ship("Egyptian river boat", "-2500--500", "Egypt", "the Nile's timber boat of the pharaohs: a papyriform hull with both ends rising, a broad low sail on a single mast, two steering oars over the stern quarters and a shelter of a deckhouse",
    {"L": [12, 16], "B": "L * 0.24", "D": "B * 0.42", "mastH": "L * 0.7"}, {"planks": "planks-pine", "cloth": "linen", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.5, plan=[[0, 0.02], [0.15, 0.6], [0.5, 1], [0.85, 0.6], [1, 0.02]],
         keel=[[0, "D * 0.9"], [0.08, "D * 0.25"], [0.25, 0], [0.75, 0], [0.92, "D * 0.25"], [1, "D * 0.9"]],
         sheer=[[0, "D * 1.9"], [0.1, "D * 1.15"], [0.5, "D"], [0.9, "D * 1.15"], [1, "D * 1.9"]],
         deck=[{"y": "D * 0.88", "from": 0.08, "to": 0.92}], rail=0.06),
    mast("L * 0.48", "D * 0.88", "mastH", r=0.14),
    square("L * 0.48", "D * 0.88 + mastH * 0.93", "L * 0.55", "mastH * 0.5", foot=1.0),
    {"id": "boom", "use": "items/components/yard", "params": {"l": "L * 0.58", "r": 0.06}, "at": ["L * 0.48", "D * 0.88 + mastH * 0.42", 0, 90, 0, 0]},
    {"id": "cabin", "use": "items/components/cabin", "params": {"w": "B * 0.6", "d": "L * 0.18", "h": 1.5, "windows": 1}, "materials": {"wood": "reed", "roofm": "reed"}, "at": ["L * 0.2", "D * 0.88", 0]},
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "L * 0.28", "bladeW": 0.5}, "at": ["L * 0.08", "D * 1.3", "B * 0.4", 0, 0, -32], "mirror": "z"},
    stay(["L * 0.48", "D * 0.88 + mastH", 0], ["L * 0.95", "D * 1.5", 0]), stay(["L * 0.48", "D * 0.88 + mastH", 0], ["L * 0.06", "D * 1.5", 0]),
])

SHIPS["trireme"] = ship("Trireme", "-550--300", "Greece, Phoenicia, Rome", "the warship of Salamis: long, low and light, a bronze ram at the waterline, three banks of oars a side (drawn as two), a single square sail furled for battle, the stern rising in its curled ornament",
    {"L": [35, 38], "B": "L * 0.15", "D": "B * 0.42", "mastH": "L * 0.3"}, {"planks": "planks-pine", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.3, plan=[[0, 0.02], [0.12, 0.55], [0.4, 1], [0.7, 0.95], [0.93, 0.35], [1, 0.02]],
         keel=[[0, "D * 0.45"], [0.1, 0], [0.92, 0], [1, "D * 0.2"]], sheer=[[0, "D * 2.6"], [0.06, "D * 1.3"], [0.15, "D * 1.05"], [0.5, "D"], [0.9, "D * 1.05"], [1, "D * 1.15"]],
         deck=[{"y": "D * 0.9", "from": 0.06, "to": 0.94}], rail=0.06, keelBeam=[0.22, 0.28]),
    {"id": "outrigger beam", "type": "box", "material": "wood", "size": ["L * 0.72", 0.15, 0.4], "at": ["L * 0.5", "D * 0.95", "B * 0.5"], "mirror": "z"},
    {"id": "oars upper", "use": "items/components/oars", "params": {"n": 27, "from": "L * 0.16", "to": "L * 0.84", "y": "D * 0.95", "z": "B * 0.55", "l": "L * 0.12", "dip": 20, "reach": 0.25}},
    {"id": "oars lower", "use": "items/components/oars", "params": {"n": 27, "from": "L * 0.17", "to": "L * 0.85", "y": "D * 0.65", "z": "B * 0.5", "l": "L * 0.11", "dip": 14, "reach": 0.3}},
    {"id": "ram", "use": "items/components/ram", "params": {"l": "L * 0.06", "h": "D * 0.35"}, "materials": {"metal": "bronze"}, "at": ["L * 0.99", "D * 0.3", 0]},
    mast("L * 0.45", "D * 0.9", "mastH", r=0.16),
    square("L * 0.45", "D * 0.9 + mastH * 0.92", "L * 0.28", "mastH * 0.55"),
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "D * 2.2", "bladeW": 0.45}, "at": ["L * 0.08", "D * 1.2", "B * 0.42", 0, 0, -35], "mirror": "z"},
    {"id": "eye", "type": "lathe", "material": "gilt", "at": ["L * 0.88", "D * 0.85", "B * 0.44", 0, 0, 0], "profile": [[0, 0], [0.35, 0], [0.35, 0.04]], "sides": 12, "mirror": "z", "double": True},
])

SHIPS["roman-merchant"] = ship("Roman merchantman", "-100-400", "the Mediterranean", "the corbita of the grain fleets: a deep round hull, a broad square mainsail with a small artemon raked over the bow, a swan's neck over the stern, two steering oars, the master's cabin aft",
    {"L": [22, 28], "B": "L * 0.32", "D": "B * 0.5", "mastH": "L * 0.5"}, {"planks": "planks", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.55, plan=[[0, 0.02], [0.1, 0.55], [0.35, 0.98], [0.6, 1], [0.85, 0.7], [1, 0.02]],
         keel=[[0, "D * 0.5"], [0.1, 0], [0.9, 0], [1, "D * 0.3"]], sheer=[[0, "D * 1.35"], [0.12, "D * 1.08"], [0.5, "D"], [0.9, "D * 1.05"], [1, "D * 1.2"]],
         deck=[{"y": "D * 0.9", "from": 0.05, "to": 0.95}], rail=0.08, keelBeam=[0.3, 0.35], tumblehome=0.08),
    mast("L * 0.5", "D * 0.9", "mastH", r=0.2, top="crowsnest"),
    square("L * 0.5", "D * 0.9 + mastH * 0.9", "L * 0.5", "mastH * 0.6"),
    {"id": "artemon", "use": "items/components/mast", "params": {"h": "mastH * 0.4", "r": 0.12}, "at": ["L * 0.9", "D * 1.0", 0, 0, 0, -40]},
    square("L * 0.9 + mastH * 0.25", "D * 1.0 + mastH * 0.3", "L * 0.18", "mastH * 0.25"),
    {"id": "swan", "use": "items/components/figurehead", "params": {"style": "swan", "s": "D * 0.45"}, "at": [0.3, "D * 1.3", 0, 180, 0, 0]},
    {"id": "cabin", "use": "items/components/cabin", "params": {"w": "B * 0.6", "d": "L * 0.16", "h": 2.05, "windows": 2, "door": 1}, "at": ["L * 0.08", "D * 0.9", 0]},
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "D * 1.6", "bladeW": 0.5}, "at": ["L * 0.12", "D * 1.15", "B * 0.45", 0, 0, -30], "mirror": "z"},
    stay(["L * 0.5", "D * 0.9 + mastH", 0], ["L * 0.96", "D * 1.3", 0]), stay(["L * 0.5", "D * 0.9 + mastH", 0], ["L * 0.05", "D * 1.35", 0]),
])

SHIPS["longship"] = ship("Longship", "800-1100", "Scandinavia", "the Viking longship: a clinker shell on a keel, the stem and stern sweeping up into a dragon's head and a curled tail, shields along the gunwales, a single striped square sail, sixteen oars a side and a side rudder on the starboard quarter",
    {"L": [20, 28], "B": "L * 0.2", "D": "B * 0.38", "mastH": "L * 0.45", "oarsN": "round(L * 0.65)"}, {"planks": {"pick": ["planks", "planks-tarred"]}, "wood": "pine", "cloth": {"pick": ["sail-striped", "canvas"]}}, [
    hull("L", "B", "D", fullness=0.35, double=True, stations=32, sides=7, plan=[[0, 0.02], [0.1, 0.45], [0.35, 0.95], [0.5, 1], [0.65, 0.95], [0.9, 0.45], [1, 0.02]],
         keel=[[0, "D * 0.9"], [0.08, "D * 0.15"], [0.2, 0], [0.8, 0], [0.92, "D * 0.15"], [1, "D * 0.9"]],
         sheer=[[0, "D * 2.2"], [0.06, "D * 1.5"], [0.15, "D * 1.12"], [0.5, "D"], [0.85, "D * 1.12"], [0.94, "D * 1.5"], [1, "D * 2.2"]],
         rail=0.06, keelBeam=[0.18, 0.3], postRise="D * 0.2", thwarts={"n": "oarsN", "y": "D * 0.55", "w": 0.22, "from": 0.16, "to": 0.84}, ribs={"n": 14, "w": 0.06}),
    {"id": "dragon", "use": "items/components/figurehead", "params": {"style": "dragon", "s": "D * 0.7"}, "at": ["L * 0.99", "D * 2.3", 0]},
    {"id": "tail", "use": "items/components/figurehead", "params": {"style": "scroll", "s": "D * 0.6"}, "at": [0.1, "D * 2.3", 0, 180, 0, 0]},
    {"id": "shields", "use": "items/components/shield-row", "params": {"n": "oarsN", "from": "L * 0.16", "to": "L * 0.84", "y": "D * 1.02", "z": "B * 0.5 - 0.02", "w": "B * 0.17"}},
    {"id": "oars", "use": "items/components/oars", "params": {"n": "oarsN", "from": "L * 0.17", "to": "L * 0.83", "y": "D * 0.82", "z": "B * 0.5", "l": "L * 0.2", "dip": 16, "reach": 0.28}},
    mast("L * 0.48", "D * 0.15", "mastH + D * 0.15", r=0.18),
    square("L * 0.48", "D * 0.3 + mastH * 0.94", "L * 0.42", "mastH * 0.62", belly="L * 0.05"),
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "D * 2.2", "bladeW": 0.5}, "at": ["L * 0.1", "D * 1.05", "B * 0.5", 0, 0, -25]},
    stay(["L * 0.48", "D * 0.3 + mastH", 0], ["L * 0.96", "D * 1.6", 0]), stay(["L * 0.48", "D * 0.3 + mastH", 0], ["L * 0.05", "D * 1.6", 0]),
])

SHIPS["knarr"] = ship("Knarr", "800-1200", "Scandinavia, the North Atlantic", "the Norsemen's cargo ship, the one that reached Iceland, Greenland and Vinland: broader and deeper than the longship, half-decked at bow and stern with an open hold between, one square sail and a few oars for harbour work",
    {"L": [14, 18], "B": "L * 0.3", "D": "B * 0.45", "mastH": "L * 0.6"}, {"planks": {"pick": ["planks", "planks-tarred"]}, "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.5, double=True, plan=[[0, 0.02], [0.1, 0.5], [0.4, 1], [0.6, 1], [0.9, 0.5], [1, 0.02]],
         keel=[[0, "D * 0.6"], [0.1, 0], [0.9, 0], [1, "D * 0.6"]], sheer=[[0, "D * 1.6"], [0.1, "D * 1.15"], [0.5, "D"], [0.9, "D * 1.15"], [1, "D * 1.6"]],
         rail=0.07, keelBeam=[0.2, 0.3], postRise="D * 0.15", deck=[{"y": "D * 0.75", "from": 0.05, "to": 0.28}, {"y": "D * 0.75", "from": 0.72, "to": 0.95}, {"y": "D * 0.2", "from": 0.3, "to": 0.7}], ribs={"n": 10, "w": 0.07}),
    {"id": "ladder aft", "use": "items/components/ladder", "params": {"h": "D * 0.56"}, "at": ["L * 0.28", "D * 0.19", 0, 180, 0, 0]},
    {"id": "ladder fore", "use": "items/components/ladder", "params": {"h": "D * 0.56"}, "at": ["L * 0.72", "D * 0.19", 0]},
    {"id": "oars", "use": "items/components/oars", "params": {"n": 3, "from": "L * 0.1", "to": "L * 0.22", "y": "D * 0.9", "z": "B * 0.5", "l": "L * 0.25", "dip": 16, "reach": 0.3}},
    {"id": "cargo", "type": "lathe", "material": "oak", "at": ["L * 0.5", "D * 0.2", 0], "profile": [[0.3, 0], [0.4, 0.5], [0.3, 1.0]], "sides": 12, "along": {"n": 4, "from": ["-L * 0.12", 0, "-B * 0.18"], "to": ["L * 0.12", 0, "B * 0.18"]}},
    mast("L * 0.45", "D * 0.15", "mastH", r=0.17),
    square("L * 0.45", "D * 0.15 + mastH * 0.94", "L * 0.55", "mastH * 0.6", belly="L * 0.06"),
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "D * 2", "bladeW": 0.5}, "at": ["L * 0.1", "D * 1.1", "B * 0.5", 0, 0, -25]},
    stay(["L * 0.45", "D * 0.15 + mastH", 0], ["L * 0.96", "D * 1.5", 0]), stay(["L * 0.45", "D * 0.15 + mastH", 0], ["L * 0.05", "D * 1.5", 0]),
])

SHIPS["cog"] = ship("Cog", "1200-1450", "the Hanseatic north", "the Hansa's cog: a flat bottom, straight raked stem and sternpost, high clinker sides, a stern rudder on the sternpost, one great square sail, a castle raised over the stern and a smaller over the bow",
    {"L": [20, 26], "B": "L * 0.31", "D": "B * 0.55", "mastH": "L * 0.85"}, {"planks": "planks", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.8, plan=[[0, 0.06], [0.12, 0.6], [0.4, 1], [0.6, 1], [0.88, 0.6], [1, 0.05]],
         keel=[[0, "D * 0.45"], [0.12, 0], [0.88, 0], [1, "D * 0.45"]], sheer=[[0, "D * 1.15"], [0.5, "D"], [1, "D * 1.2"]],
         deck=[{"y": "D * 0.85", "from": 0.04, "to": 0.96}], rail=0.09, keelBeam=[0.3, 0.3], postRise="D * 0.05",
         houses=[house(0, 0.24, "D * 0.85", "max(D * 0.5, 2.05)", 1.1, crenels=1, least=[[0, 0.42], [1, 0.8]], windows=2),
                 house(0.86, 1.0, "D * 0.85", "max(D * 0.5, 2.05)", 0.9, crenels=1, least=[[0, 0.6], [1, 0.34]])]),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.1", "w": "B * 0.09", "tiller": "L * 0.12"}, "at": [0, "D * 1.0", 0]},
    mast("L * 0.5", "D * 0.85", "mastH", r=0.24, top="crowsnest"),
    square("L * 0.5", "D * 0.85 + mastH * 0.86", "L * 0.55", "mastH * 0.58", belly="L * 0.07"),
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.5"}, "at": ["L * 0.9", "D * 1.05", "B * 0.5"]},
    stay(["L * 0.5", "D * 0.85 + mastH", 0], ["L * 0.97", "D * 1.35", 0]), stay(["L * 0.5", "D * 0.85 + mastH", 0], ["L * 0.03", "D * 1.34", 0]),
])

SHIPS["carrack"] = ship("Carrack", "1450-1600", "Portugal, Spain, Genoa, England", "the ocean ship of the discoveries -- the Santa María, the Mary Rose: a deep round hull with tumblehome, a forecastle jutting over the stem and an aftcastle in two tiers, three masts -- square sails fore and main, a lateen mizzen -- and a bowsprit",
    {"L": [28, 36], "B": "L * 0.3", "D": "B * 0.6", "mastH": "L * 0.8"}, {"planks": "planks", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.55, tumblehome=0.15, plan=[[0, 0.2], [0.12, 0.7], [0.4, 1], [0.6, 1], [0.85, 0.7], [1, 0.03]],
         keel=[[0, "D * 0.3"], [0.1, 0], [0.9, 0], [1, "D * 0.45"]], sheer=[[0, "D * 1.15"], [0.5, "D"], [1, "D * 1.25"]],
         deck=[{"y": "D * 0.82", "from": 0.03, "to": 0.97}], rail=0.1, keelBeam=[0.35, 0.35],
         houses=[house(0, 0.32, "D * 0.82", "D * 0.45", least=[[0, 0.55], [0.5, 0.8]], windows=3),
                 house(0, 0.17, "D * 1.27", "D * 0.4", 0.9, least=[[0, 0.55], [1, 0.8]], windows=3),
                 house(0.83, 1.05, "D * 0.82", "D * 0.6", least=[[0, 0.72], [0.5, 0.6], [0.8, 0.48], [1, 0.3]])]),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.0", "w": "B * 0.08", "tiller": "L * 0.1"}, "at": [0, "D * 0.85", 0]},
    mast("L * 0.5", "D * 0.82", "mastH", r=0.3, top="topmast", topH=0.45),
    square("L * 0.5", "D * 0.82 + mastH * 0.85", "L * 0.55", "mastH * 0.5", belly="L * 0.07"),
    square("L * 0.5", "D * 0.82 + mastH * 1.4", "L * 0.28", "mastH * 0.3", belly="L * 0.03"),
    mast("L * 0.85", "D * 1.3", "mastH * 0.65", r=0.22, top="topmast", topH=0.4),
    square("L * 0.85", "D * 1.3 + mastH * 0.58", "L * 0.38", "mastH * 0.36", belly="L * 0.05"),
    *lateen_rig("L * 0.15", "D * 1.67", "mastH * 0.5", "L * 0.42", r=0.18, drop=0.5),
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.35", "r": 0.2, "steeve": 28}, "at": ["L * 0.97", "D * 1.3", 0]},
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.45"}, "at": ["L * 0.85", "D * 1.0", "B * 0.5"]},
    stay(["L * 0.5", "D * 0.82 + mastH * 1.45", 0], ["L * 0.97", "D * 1.35", 0]), stay(["L * 0.85", "D * 1.3 + mastH * 0.65", 0], on_bowsprit(1.25, 0.97, "D * 1.3", 28)),
    stay(["L * 0.5", "D * 0.82 + mastH", 0], ["L * 0.1", "D * 1.66", 0]),
])

SHIPS["caravel"] = ship("Caravel", "1440-1550", "Portugal, Spain", "the caravel of the African coast and the Atlantic islands: small, shallow and quick, lateen sails on two or three masts, a low aftcastle, a stern rudder",
    {"L": [18, 24], "B": "L * 0.28", "D": "B * 0.5", "mastH": "L * 0.75", "masts": {"pick": [2, 3]}}, {"planks": "planks", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.5, tumblehome=0.08, plan=[[0, 0.18], [0.15, 0.7], [0.45, 1], [0.7, 0.9], [0.9, 0.5], [1, 0.03]],
         keel=[[0, "D * 0.25"], [0.1, 0], [0.9, 0], [1, "D * 0.4"]], sheer=[[0, "D * 1.15"], [0.5, "D"], [1, "D * 1.2"]],
         deck=[{"y": "D * 0.82", "from": 0.03, "to": 0.97}], rail=0.08, keelBeam=[0.28, 0.3],
         houses=[house(0, 0.27, "D * 0.82", "D * 0.45", 0.9, least=[[0, 0.5], [0.5, 0.75]], windows=2)]),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 0.95", "w": "B * 0.08", "tiller": "L * 0.1"}, "at": [0, "D * 0.85", 0]},
    *lateen_rig("L * 0.55", "D * 0.82", "mastH", "L * 0.8", r=0.22, drop=0.55),
    *lateen_rig("L * 0.22", "D * 1.17", "mastH * 0.7", "L * 0.55", r=0.16, drop=0.5),
    *[{**p_, "when": {"masts": 3}} for p_ in lateen_rig("L * 0.8", "D * 0.82", "mastH * 0.5", "L * 0.4", r=0.13, drop=0.5)],
    stay(["L * 0.55", "D * 0.82 + min((mastH) * 0.92, (L * 0.8) * 0.32 + 1.2) * 1.04", 0], ["L * 0.97", "D * 1.18", 0]),   # (from its mast's head: the lateen's is no taller than its yard needs)
])

SHIPS["galleon"] = ship("Galleon", "1550-1650", "Spain, England, the Netherlands", "the galleon of the Armada and the treasure fleets: long and lower than the carrack, a beakhead under the bowsprit, a towering stern in tiers, marked tumblehome, two gun decks, square sails on fore and main with topsails and lateens on mizzen and bonaventure",
    {"L": [40, 48], "B": "L * 0.26", "D": "B * 0.62", "mastH": "L * 0.7"}, {"planks": "planks", "wood": "pine", "trim": "gilt"}, [
    hull("L", "B", "D", fullness=0.55, tumblehome=0.28, plan=[[0, 0.25], [0.1, 0.65], [0.35, 1], [0.6, 0.97], [0.85, 0.6], [1, 0.05]],
         keel=[[0, "D * 0.25"], [0.08, 0], [0.9, 0], [1, "D * 0.3"]], sheer=[[0, "D * 1.1"], [0.4, "D"], [1, "D * 1.1"]],
         deck=[{"y": "D * 0.85", "from": 0.03, "to": 0.97}], rail=0.1, keelBeam=[0.4, 0.4],
         houses=[house(0, 0.37, "D * 0.85", "D * 0.4", least=[[0, 0.52], [0.3, 0.72]], windows=4, side=3),
                 house(0, 0.19, "D * 1.25", "D * 0.38", 0.9, least=[[0, 0.52], [0.6, 0.72]], windows=4, side=2, trim="trim"),
                 house(0.78, 0.95, "D * 0.85", "D * 0.4", 0.9)]),
    {"id": "guns lower", "use": "items/components/gun-row", "params": {"n": 12, "from": "L * 0.12", "to": "L * 0.86", "y": "D * 0.5", "z": "B * 0.49", "bore": 0.12}},
    {"id": "guns upper", "use": "items/components/gun-row", "params": {"n": 11, "from": "L * 0.14", "to": "L * 0.84", "y": "D * 0.75", "z": "B * 0.46", "bore": 0.1}},
    {"id": "stern trim", "type": "box", "material": "trim", "size": [0.12, 0.2, "B * 0.54"], "along": {"n": 2, "from": [0.0, "D * 1.25", 0], "to": [0.0, "D * 1.63", 0]}},
    {"id": "beakhead", "type": "plate", "material": "planks", "thick": "B * 0.12", "at": ["L * 0.99", "D * 0.75", 0], "outline": [[0, 0], ["L * 0.1", "D * 0.12"], ["L * 0.1", "D * 0.2"], [0, "D * 0.45"]]},   # (2026-11-03: it had stood across the bow, yawed 90)
    {"id": "beakhead rails", "type": "rod", "material": "trim", "from": ["L * 0.99", "D * 1.15", "B * 0.2"], "to": ["L * 1.09", "D * 0.95", 0.1], "r": 0.08, "mirror": "z"},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.0", "w": "B * 0.07", "tiller": 0}, "at": [0, "D * 0.85", 0]},
    mast("L * 0.48", "D * 0.85", "mastH", r=0.34, top="topmast", topH=0.5),
    square("L * 0.48", "D * 0.85 + mastH * 0.85", "L * 0.5", "mastH * 0.45", belly="L * 0.06"),
    square("L * 0.48", "D * 0.85 + mastH * 1.42", "L * 0.28", "mastH * 0.32", belly="L * 0.03"),
    mast("L * 0.78", "D * 1.2", "mastH * 0.75", r=0.26, top="topmast", topH=0.5),
    square("L * 0.78", "D * 1.2 + mastH * 0.64", "L * 0.38", "mastH * 0.34", belly="L * 0.05"),
    square("L * 0.78", "D * 1.2 + mastH * 1.05", "L * 0.2", "mastH * 0.24", belly="L * 0.02"),
    *lateen_rig("L * 0.22", "D * 1.63", "mastH * 0.5", "L * 0.38", r=0.2, drop=0.5),
    *lateen_rig("L * 0.07", "D * 1.63", "mastH * 0.35", "L * 0.25", r=0.15, drop=0.5),
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.35", "r": 0.22, "steeve": 25}, "at": ["L * 0.98", "D * 1.15", 0]},
    # THE SPRITSAIL (2026-11-03: it hung off the bowsprit like a flag): slung a little under the bowsprit by its yard,
    # its clews sheeted back to the beakhead
    square("L * 0.98 + L * 0.17", "D * 1.15 + L * 0.075 - 0.5", "L * 0.22", "mastH * 0.16", belly="L * 0.025", foot=0.85),
    {"id": "spritsail slings", "type": "rod", "material": "rope", "from": ["L * 1.15", "D * 1.15 + L * 0.075 - 0.5", 0], "to": ["L * 1.15", "D * 1.15 + L * 0.079", 0], "r": 0.04, "sides": 4},
    {"id": "spritsail sheets", "type": "rod", "material": "rope", "when": {"set": "full"}, "from": ["L * 1.15", "D * 1.15 + L * 0.075 - 0.5 - mastH * 0.16", "L * 0.093"], "to": ["L * 1.0", "D * 1.1", "B * 0.3"], "r": 0.03, "sides": 4, "mirror": "z"},
    {"id": "lantern", "type": "lathe", "material": "trim", "at": ["L * 0.01", "D * 1.63 + 0.9", 0], "profile": [[0.2, 0], [0.32, 0.2], [0.32, 0.7], [0.15, 0.95], [0, 1.05]]},
    {"id": "lantern bracket", "type": "sweep", "material": "metal", "path": [["L * 0.025", "D * 1.63", 0], ["L * 0.024", "D * 1.63 + 0.5", 0], ["L * 0.01", "D * 1.63 + 0.85", 0]], "r": 0.06, "sides": 6, "seg": 3},
    stay(["L * 0.48", "D * 0.85 + mastH * 1.5", 0], ["L * 0.98", "D * 1.25", 0]), stay(["L * 0.78", "D * 1.2 + mastH * 1.12", 0], on_bowsprit(1.3, 0.98, "D * 1.15", 25)),
    stay(["L * 0.48", "D * 0.85 + mastH", 0], ["L * 0.1", "D * 1.63", 0]),
])

SHIPS["galley"] = ship("Galley", "1300-1750", "the Mediterranean", "the war galley of Lepanto and the corsairs: very long and low, a spur at the bow, twenty-five great oars a side on their outrigger, two lateen masts, guns on the bow platform and an awning over the stern where the captain sat",
    {"L": [40, 48], "B": "L * 0.13", "D": "B * 0.4", "mastH": "L * 0.42"}, {"planks": "planks", "wood": "pine", "cloth": {"pick": ["canvas", "sail-striped"]}}, [
    hull("L", "B", "D", fullness=0.4, plan=[[0, 0.15], [0.1, 0.6], [0.35, 1], [0.7, 0.95], [0.93, 0.4], [1, 0.03]],
         keel=[[0, "D * 0.35"], [0.08, 0], [0.92, 0], [1, "D * 0.2"]], sheer=[[0, "D * 1.3"], [0.15, "D * 1.05"], [0.5, "D"], [0.9, "D * 1.05"], [1, "D * 1.15"]],
         deck=[{"y": "D * 0.9", "from": 0.04, "to": 0.96}], rail=0.06, keelBeam=[0.25, 0.3]),
    {"id": "outrigger", "type": "box", "material": "wood", "size": ["L * 0.7", 0.18, 0.5], "at": ["L * 0.5", "D * 0.95", "B * 0.62"], "mirror": "z"},
    {"id": "outrigger beams", "type": "box", "material": "wood", "size": [0.16, 0.14, "B * 0.34"], "along": {"n": 8, "from": ["L * 0.18", "D * 0.95 - 0.02", "B * 0.5"], "to": ["L * 0.82", "D * 0.95 - 0.02", "B * 0.5"]}, "mirror": "z"},   # (the beams that carry it: it hung in the air beside the hull)
    {"id": "oars", "use": "items/components/oars", "params": {"n": 25, "from": "L * 0.16", "to": "L * 0.85", "y": "D * 0.98 - 0.07", "z": "B * 0.75", "l": "L * 0.23", "dip": 20, "reach": 0.3, "lay": 0.82}},   # (shipped: laid on the outrigger)
    {"id": "spur", "type": "rod", "material": "wood", "from": ["L * 0.97", "D * 1.1", 0], "to": ["L * 1.12", "D * 1.25", 0], "r0": 0.18, "r1": 0.08},
    {"id": "bow gun", "use": "items/components/cannon", "params": {"l": 2.6, "bore": 0.13}, "materials": {"metal": "bronze"}, "at": ["L * 0.9", "D * 0.9", 0]},
    {"id": "awning", "use": "items/components/awning", "params": {"w": "B * 0.7", "d": "L * 0.18", "h": 2.2}, "at": ["L * 0.03", "D * 0.9", 0]},
    *lateen_rig("L * 0.55", "D * 0.9", "mastH", "L * 0.75", r=0.24, drop=0.5, steep=0.34),
    *lateen_rig("L * 0.8", "D * 0.9", "mastH * 0.7", "L * 0.45", r=0.18, drop=0.5, steep=0.34),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.1", "w": "B * 0.1", "tiller": "L * 0.06"}, "at": [0, "D * 1.0", 0]},
])

SHIPS["dhow"] = ship("Dhow", "800-1900", "Arabia, the Persian Gulf, East Africa, India", "the trading dhow of the monsoon: a sharp raked stem, a square transom stern with a cabin, and great lateen sails on a mainmast and a mizzen",
    {"L": [18, 26], "B": "L * 0.27", "D": "B * 0.55", "mastH": "L * 0.65"}, {"planks": "planks-pine", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.45, plan=[[0, 0.3], [0.15, 0.75], [0.4, 1], [0.65, 0.95], [0.9, 0.45], [1, 0.03]],
         keel=[[0, "D * 0.2"], [0.1, 0], [0.85, 0], [1, "D * 0.7"]], sheer=[[0, "D * 1.15"], [0.5, "D"], [1, "D * 1.35"]],
         deck=[{"y": "D * 0.85", "from": 0.03, "to": 0.97}], rail=0.08, keelBeam=[0.28, 0.3],
         houses=[house(0, 0.2, "D * 0.85", 1.9, 0.5, windows=2, side=2)]),
    *lateen_rig("L * 0.58", "D * 0.85", "mastH", "L * 0.95", r=0.24, drop=0.5, steep=0.26, rake=8),
    *lateen_rig("L * 0.24", "D * 0.85", "mastH * 0.6", "L * 0.5", r=0.16, drop=0.5, steep=0.28, rake=4),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.1", "w": "B * 0.1", "tiller": "L * 0.1"}, "at": [0, "D * 1.0", 0]},
    stay(["L * 0.58 + (min((mastH) * 0.92, (L * 0.95) * 0.26 + 1.2)) * 1.06 * 0.1392", "D * 0.85 + (min((mastH) * 0.92, (L * 0.95) * 0.26 + 1.2)) * 1.06 * 0.9903", 0], ["L * 0.97", "D * 1.4", 0]),   # (from the raked masthead, as lateen_rig stands it)
])

SHIPS["junk"] = ship("Junk", "1200-1900", "China, South-East Asia", "the sea-going junk: a flat-bottomed hull with a blunt bow and a high stern, bulkheads inside, a great stern rudder, and battened lug sails on three masts",
    {"L": [28, 40], "B": "L * 0.26", "D": "B * 0.5", "mastH": "L * 0.75"}, {"planks": "planks", "wood": "pine", "cloth": "sail-tan", "trim": "lacquer-red"}, [
    hull("L", "B", "D", fullness=0.85, plan=[[0, 0.35], [0.15, 0.8], [0.45, 1], [0.75, 0.95], [1, 0.45]],
         keel=[[0, "D * 0.5"], [0.15, 0], [0.85, 0], [1, "D * 0.3"]], sheer=[[0, "D * 1.7"], [0.25, "D * 1.1"], [0.5, "D"], [1, "D * 1.05"]],
         deck=[{"y": "D * 0.85", "from": 0.03, "to": 0.99}], rail=0.1, keelBeam=[0.3, 0.2],
         houses=[house(0, 0.24, "D * 0.85", "D * 0.55", 0.8, windows=3, side=3)]),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.4", "w": "B * 0.16", "tiller": "L * 0.15", "thick": 0.12}, "at": [0, "D * 1.2", 0]},
    mast("L * 0.55", "D * 0.85", "mastH", r=0.3),
    {"id": "main sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.3", "h": "mastH * 0.8", "battens": 6, "set": "set"}, "at": ["L * 0.55", "D * 0.85 + mastH * 0.92", 0]},
    mast("L * 0.82", "D * 0.85", "mastH * 0.6", r=0.2),
    {"id": "fore sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.2", "h": "mastH * 0.48", "battens": 4, "set": "set"}, "at": ["L * 0.82", "D * 0.85 + mastH * 0.56", 0]},
    mast("L * 0.2", "D * 0.85 + D * 0.55", "mastH * 0.45", r=0.16),
    {"id": "mizzen sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.14", "h": "mastH * 0.34", "battens": 3, "set": "set"}, "at": ["L * 0.2", "D * 1.4 + mastH * 0.42", 0]},
    {"id": "eye", "type": "lathe", "material": "trim", "at": ["L * 0.9", "D * 0.9", "B * 0.46", 0, 0, 0], "profile": [[0, 0], [0.3, 0], [0.3, 0.04]], "sides": 12, "mirror": "z", "double": True},
])

SHIPS["sampan"] = ship("Sampan", "1000-1900", "China, South-East Asia", "the river and harbour boat of the East: flat-bottomed and blunt, an arched matting shelter amidships, sculled by a yuloh over the stern",
    {"L": [5, 7], "B": "L * 0.27", "D": "B * 0.4"}, {"planks": "planks-pine", "wood": "bamboo", "cloth": "matting"}, [
    hull("L", "B", "D", fullness=0.85, double=True, stations=16, sides=5, plan=[[0, 0.45], [0.2, 0.85], [0.5, 1], [0.8, 0.85], [1, 0.4]],
         keel=[[0, "D * 0.4"], [0.15, 0], [0.85, 0], [1, "D * 0.35"]], sheer=[[0, "D * 1.2"], [0.5, "D"], [1, "D * 1.15"]], rail=0.05,
         thwarts={"n": 2, "y": "D * 0.6", "w": 0.2, "from": 0.2, "to": 0.4}, deck=[{"y": "D * 0.35", "from": 0.1, "to": 0.9}]),
    # (half a barrel standing on the gunwale and its hoops round the outside: the whole barrel hung through the bottom, forward of its hoops)
    {"id": "shelter", "type": "lathe", "material": "cloth", "double": True, "caps": False, "arc": [-90, 90], "at": ["L * 0.72", "D", 0, 0, 0, 90], "sides": 10, "profile": [["B * 0.45", 0], ["B * 0.45", "L * 0.3"]]},
    {"id": "hoop", "type": "ring", "material": "wood", "r": "B * 0.455", "tube": 0.02, "arc": [-90, 90], "at": ["L * 0.42", "D", 0, 0, 0, 90], "along": {"n": 4, "from": [0, 0, 0], "to": ["L * 0.3", 0, 0]}, "smooth": False, "stations": 11, "sides": 6},
    {"id": "yuloh", "use": "items/components/oar", "params": {"l": "L * 0.6", "r": 0.035, "bladeW": 0.2}, "at": ["L * 0.217", "D * 1.2 + 0.08 + L * 0.101", 0, 180, 0, -25]},   # (over the transom, two fifths of it inboard, its blade in the water: it stood up into the air)
])

SHIPS["outrigger-canoe"] = ship("Outrigger canoe", "-1000-1900", "Polynesia, Micronesia, Melanesia", "the Oceanic canoe: a narrow dugout hull with washstrakes, a float held out on two booms, a crab-claw sail on a raked mast",
    {"L": [7, 10], "B": "L * 0.1", "D": "B * 0.75", "mastH": "L * 0.5"}, {"planks": "oak-grey", "wood": "bamboo", "cloth": "matting", "rope": "hemp"}, [
    hull("L", "B", "D", fullness=0.45, double=True, stations=20, sides=5, plan=[[0, 0.02], [0.15, 0.7], [0.5, 1], [0.85, 0.7], [1, 0.02]],
         keel=[[0, "D * 0.5"], [0.12, 0], [0.88, 0], [1, "D * 0.5"]], sheer=[[0, "D * 1.5"], [0.15, "D * 1.05"], [0.5, "D"], [0.85, "D * 1.05"], [1, "D * 1.5"]],
         rail=0.04, thwarts={"n": 3, "y": "D * 0.7", "w": 0.15, "from": 0.25, "to": 0.75}),
    {"id": "outrigger", "use": "items/components/outrigger", "params": {"l": "L * 0.6", "r": "B * 0.3", "out": "L * 0.3", "span": "L * 0.35", "inboard": "B * 0.5", "drop": "0.27 + D * 0.2"}, "at": ["L * 0.5", "D * 1.05 + 0.07", 0]},
    *crab("L * 0.88", "D * 1.05", "mastH * 1.15", "D * 0.3", r=0.06),
])

SHIPS["voyaging-canoe"] = ship("Voyaging canoe", "800-1800", "Polynesia", "the double-hulled canoe that settled the Pacific: two hulls under one platform with a shelter on it, two crab-claw sails, steered with a great paddle",
    {"L": [15, 20], "B": "L * 0.09", "D": "B * 0.9", "gap": "L * 0.22", "mastH": "L * 0.55"}, {"planks": "oak-grey", "wood": "bamboo", "cloth": "matting", "deck": "bamboo"}, [
    {**hull("L", "B", "D", fullness=0.45, stations=20, sides=5, plan=[[0, 0.02], [0.15, 0.7], [0.5, 1], [0.85, 0.7], [1, 0.02]],
            keel=[[0, "D * 0.5"], [0.12, 0], [0.88, 0], [1, "D * 0.5"]], sheer=[[0, "D * 1.6"], [0.15, "D * 1.05"], [0.5, "D"], [0.85, "D * 1.05"], [1, "D * 1.6"]],
            deck=[{"y": "D * 0.85", "from": 0.1, "to": 0.9}], rail=0.05), "at": [0, 0, "gap / 2"], "mirror": "z"},
    {"id": "platform", "type": "box", "material": "deck", "size": ["L * 0.5", 0.08, "gap + B * 0.6"], "at": ["L * 0.5", "D * 1.0", 0]},
    {"id": "beam", "type": "rod", "material": "wood", "from": [0, 0, "-gap / 2 - B * 0.3"], "to": [0, 0, "gap / 2 + B * 0.3"], "r": 0.07, "along": {"n": 4, "from": ["L * 0.28", "D * 0.95", 0], "to": ["L * 0.72", "D * 0.95", 0]}},
    {"id": "shelter", "use": "items/components/cabin", "params": {"w": "gap * 0.5", "d": "L * 0.16", "h": 1.4, "roof": "pitched", "windows": 0}, "materials": {"wood": "matting", "roofm": "matting"}, "at": ["L * 0.42", "D * 1.04", 0]},
    *crab("L * 0.84", "D * 1.1", "mastH * 1.1", "D * 1.04", r=0.08),
    *crab("L * 0.5", "D * 1.1", "mastH * 0.9", "D * 1.04", r=0.07, sid="sail aft"),
    {"id": "steering paddle", "use": "items/components/steering-oar", "params": {"l": "D * 2.5", "bladeW": 0.4}, "at": ["L * 0.06", "D * 1.1", "gap / 2", 0, 0, -35]},
])

SHIPS["gondola"] = ship("Gondola", "1500-1900", "Venice", "the gondola: long, narrow and black, its keel rockered so it turns on a point, the iron ferro at the prow and the curl at the stern, rowed standing by one oar on a forcola on the starboard quarter, a felze cabin for the passengers",
    {"L": [10.5, 11.5], "B": 1.42, "D": 0.62}, {"planks": "lacquer-black", "wood": "lacquer-black", "metal": "iron", "cloth": "lacquer-black"}, [
    hull("L", "B", "D", fullness=0.5, double=True, stations=30, sides=5, plan=[[0, 0.02], [0.12, 0.55], [0.4, 1], [0.6, 1], [0.88, 0.55], [1, 0.02]],
         keel=[[0, "D * 0.9"], [0.1, "D * 0.3"], [0.3, "D * 0.05"], [0.5, 0], [0.7, "D * 0.05"], [0.9, "D * 0.3"], [1, "D * 0.9"]],
         sheer=[[0, "D * 1.7"], [0.1, "D * 1.25"], [0.5, "D"], [0.9, "D * 1.25"], [1, "D * 1.75"]], rail=0.04, deck=[{"y": "D * 0.45", "from": 0.1, "to": 0.9}],
         thwarts={"n": 1, "y": "D * 0.75", "w": 0.4, "from": 0.45, "to": 0.45}),
    {"id": "ferro", "type": "plate", "material": "metal", "thick": 0.03, "at": ["L * 0.99", "D * 1.7", 0], "outline": [[0, 0], [0.25, 0.1], [0.2, 0.5], [0.35, 0.55], [0.15, 0.85], [-0.1, 0.9], [-0.05, 0.4], [-0.15, 0.1]]},
    {"id": "risso", "type": "sweep", "material": "metal", "path": [[0.05, "D * 1.7", 0], [-0.1, "D * 1.9", 0], [0.1, "D * 2.1", 0]], "r": 0.03},
    {"id": "felze", "use": "items/components/cabin", "params": {"w": "B * 0.8", "d": "L * 0.14", "h": 1.1, "windows": 1}, "materials": {"wood": "cloth", "roofm": "cloth"}, "at": ["L * 0.42", "D * 0.45", 0]},
    {"id": "forcola", "type": "sweep", "material": "wood", "path": [["L * 0.2", "D * 1.2", "B * 0.5 - 0.14"], ["L * 0.2", "D * 1.7", "B * 0.55 - 0.14"], ["L * 0.18", "D * 2.0", "B * 0.62 - 0.14"]], "radii": [0.06, 0.05, 0.03]},
    {"id": "oar", "use": "items/components/oar", "params": {"l": 4.2, "r": 0.03, "bladeW": 0.14}, "at": ["L * 0.13", "D * 2.05 - 0.3", "B * 0.3 - 0.18", -30, 0, -18]},
])

SHIPS["birchbark-canoe"] = ship("Birchbark canoe", "-1000-1900", "North America", "the canoe of the northern forests: birch bark sewn over cedar ribs and gunwales, its ends rising, three thwarts, light enough to carry",
    {"L": [4.5, 6], "B": "L * 0.18", "D": "B * 0.48"}, {"planks": "birch", "wood": "cedar"}, [
    hull("L", "B", "D", fullness=0.4, double=True, stations=20, sides=5, plan=[[0, 0.02], [0.15, 0.65], [0.5, 1], [0.85, 0.65], [1, 0.02]],
         keel=[[0, "D * 0.6"], [0.12, "D * 0.1"], [0.3, 0], [0.7, 0], [0.88, "D * 0.1"], [1, "D * 0.6"]], sheer=[[0, "D * 1.6"], [0.12, "D * 1.1"], [0.5, "D"], [0.88, "D * 1.1"], [1, "D * 1.6"]],
         rail=0.035, thwarts={"n": 3, "y": "D * 0.85", "w": 0.08, "from": 0.25, "to": 0.75, "thick": 0.025}, ribs={"n": 16, "w": 0.04}),
])

SHIPS["kayak"] = ship("Kayak", "-2000-1900", "the Arctic: Inuit, Aleut", "the hunter's kayak: sealskin stretched over a driftwood frame, decked over but for the round cockpit, low and narrow, a double paddle",
    {"L": [5, 6], "B": 0.56, "D": 0.3}, {"planks": "hide", "deck": "hide", "wood": "ash"}, [
    hull("L", "B", "D", fullness=0.35, stations=24, sides=4, plan=[[0, 0.02], [0.2, 0.6], [0.5, 1], [0.8, 0.6], [1, 0.02]],
         keel=[[0, "D * 0.5"], [0.15, 0], [0.85, 0], [1, "D * 0.5"]], sheer=[[0, "D * 1.25"], [0.5, "D"], [1, "D * 1.3"]], deck=[{"y": "D * 0.98", "from": 0.02, "to": 0.98}]),
    {"id": "coaming", "type": "lathe", "material": "wood", "caps": False, "double": True, "at": ["L * 0.45", "D * 0.95", 0], "sides": 14, "profile": [[0.26, 0], [0.27, 0.1]], "stretch": [1.7, 1, 1]},
    {"id": "paddle", "use": "items/components/oar", "params": {"l": 2.4, "r": 0.02, "bladeL": 0.5, "bladeW": 0.14}, "at": ["L * 0.45", "D * 1.3", "-1.2", -90, 0, 0]},
])

SHIPS["umiak"] = ship("Umiak", "-1000-1900", "the Arctic: Inuit", "the open skin boat of the Arctic for a family or a whaling crew: walrus hide over a lashed frame, broad and flat, rowed and paddled",
    {"L": [8, 10], "B": "L * 0.22", "D": "B * 0.45"}, {"planks": "hide", "wood": "ash"}, [
    hull("L", "B", "D", fullness=0.65, double=True, stations=20, sides=5, plan=[[0, 0.3], [0.2, 0.8], [0.5, 1], [0.8, 0.8], [1, 0.15]],
         keel=[[0, "D * 0.3"], [0.15, 0], [0.85, 0], [1, "D * 0.4"]], sheer=[[0, "D * 1.15"], [0.5, "D"], [1, "D * 1.25"]], rail=0.04,
         thwarts={"n": 5, "y": "D * 0.6", "w": 0.15, "from": 0.15, "to": 0.85}, ribs={"n": 12, "w": 0.05}),
    {"id": "oars", "use": "items/components/oars", "params": {"n": 4, "from": "L * 0.25", "to": "L * 0.75", "y": "D * 1.0", "z": "B * 0.5", "l": "L * 0.35", "dip": 18, "reach": 0.3}},
])

SHIPS["coracle"] = ship("Coracle", "-500-1900", "Wales, Ireland, Iraq, India", "the one-man basket boat: hide or tarred cloth over a woven frame, round, paddled from the bow",
    {"L": [1.5, 1.8], "B": "L * 0.92", "D": "L * 0.3"}, {"planks": "hide", "wood": "ash"}, [
    hull("L", "B", "D", fullness=0.45, double=True, stations=16, sides=6, plan=[[0, 0.05], [0.15, 0.75], [0.5, 1], [0.85, 0.75], [1, 0.05]],
         keel=[[0, "D * 0.35"], [0.2, 0], [0.8, 0], [1, "D * 0.35"]], sheer=[[0, "D * 1.05"], [0.5, "D"], [1, "D * 1.05"]], rail=0.03,
         thwarts={"n": 1, "y": "D * 0.6", "w": 0.15, "from": 0.5, "to": 0.5}, ribs={"n": 7, "w": 0.03}),
])

SHIPS["fishing-boat"] = ship("Fishing boat", "1000-1900", "the coasts of Europe", "the village's boat: a clinker-built open boat with a small mast and a lugsail, thwarts for the rowers, a rudder on the sternpost, the nets in the bottom",
    {"L": [6, 8], "B": "L * 0.34", "D": "B * 0.42", "mastH": "L * 0.7"}, {"planks": {"pick": ["planks", "planks-tarred"]}, "wood": "oak", "cloth": {"pick": ["canvas", "sail-tan"]}}, [
    hull("L", "B", "D", fullness=0.45, double=True, stations=20, sides=6, plan=[[0, 0.3], [0.15, 0.75], [0.45, 1], [0.8, 0.75], [1, 0.03]],
         keel=[[0, "D * 0.25"], [0.1, 0], [0.9, 0], [1, "D * 0.35"]], sheer=[[0, "D * 1.15"], [0.5, "D"], [1, "D * 1.3"]], rail=0.05, keelBeam=[0.1, 0.15],
         thwarts={"n": 3, "y": "D * 0.62", "w": 0.22, "from": 0.25, "to": 0.75}, ribs={"n": 8, "w": 0.05}),
    mast("L * 0.62", "D * 0.15", "mastH", r=0.07),
    square("L * 0.62", "D * 0.15 + mastH * 0.92", "L * 0.45", "mastH * 0.55", belly="L * 0.04", foot=0.85),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.0", "w": "B * 0.12", "tiller": "L * 0.15", "thick": 0.04}, "at": [0, "D * 1.05", 0]},
    {"id": "oars", "use": "items/components/oars", "params": {"n": 2, "from": "L * 0.35", "to": "L * 0.5", "y": "D * 1.0", "z": "B * 0.5", "l": "L * 0.45", "dip": 18, "reach": 0.3}},
    {"id": "net", "type": "box", "material": "hemp", "size": ["L * 0.2", "D * 0.25", "B * 0.5"], "round": 0.1, "at": ["L * 0.15", "D * 0.3", 0]},
])

SHIPS["skiff"] = ship("Skiff", "1200-today", "everywhere", "a rowing boat: a transom stern, three thwarts, a pair of oars",
    {"L": [3.8, 5], "B": "L * 0.34", "D": "B * 0.4"}, {"planks": "planks", "wood": "oak"}, [
    hull("L", "B", "D", fullness=0.5, double=True, stations=16, sides=5, plan=[[0, 0.42], [0.2, 0.85], [0.5, 1], [0.8, 0.7], [1, 0.03]],
         keel=[[0, "D * 0.2"], [0.15, 0], [0.85, 0], [1, "D * 0.4"]], sheer=[[0, "D * 1.05"], [0.5, "D"], [1, "D * 1.25"]], rail=0.04,
         thwarts={"n": 3, "y": "D * 0.6", "w": 0.2, "from": 0.2, "to": 0.75}, ribs={"n": 7, "w": 0.04}),
    {"id": "oars", "use": "items/components/oars", "params": {"n": 1, "from": "L * 0.5", "to": "L * 0.5", "y": "D * 0.98", "z": "B * 0.5", "l": "L * 0.6", "dip": 15, "reach": 0.3}},
])

SHIPS["fluyt"] = ship("Fluyt", "1600-1750", "the Netherlands", "the Dutch fluyt that carried the Baltic trade: a capacious hull narrowing steeply at the deck (to dodge the Sound dues), a round stern, plain rigging on three masts with few hands",
    {"L": [28, 34], "B": "L * 0.24", "D": "B * 0.7", "mastH": "L * 0.75"}, {"planks": "planks", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.6, tumblehome=0.42, plan=[[0, 0.12], [0.1, 0.6], [0.35, 1], [0.65, 1], [0.9, 0.55], [1, 0.03]],
         keel=[[0, "D * 0.2"], [0.08, 0], [0.92, 0], [1, "D * 0.3"]], sheer=[[0, "D * 1.2"], [0.5, "D"], [1, "D * 1.1"]],
         deck=[{"y": "D * 0.85", "from": 0.03, "to": 0.97}], rail=0.1, keelBeam=[0.35, 0.35],
         houses=[house(0, 0.22, "D * 0.85", "D * 0.45", 0.7, least=[[0, 0.36], [0.5, 0.5]], windows=2, side=1)]),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.0", "w": "B * 0.08", "tiller": "L * 0.1"}, "at": [0, "D * 0.9", 0]},
    mast("L * 0.5", "D * 0.85", "mastH", r=0.3, top="topmast", topH=0.5),
    square("L * 0.5", "D * 0.85 + mastH * 0.85", "L * 0.45", "mastH * 0.45", belly="L * 0.05"),
    square("L * 0.5", "D * 0.85 + mastH * 1.42", "L * 0.26", "mastH * 0.32", belly="L * 0.03"),
    mast("L * 0.82", "D * 0.85", "mastH * 0.8", r=0.24, top="topmast", topH=0.5),
    square("L * 0.82", "D * 0.85 + mastH * 0.68", "L * 0.36", "mastH * 0.36", belly="L * 0.04"),
    square("L * 0.82", "D * 0.85 + mastH * 1.14", "L * 0.2", "mastH * 0.25", belly="L * 0.02"),
    *lateen_rig("L * 0.18", "D * 1.2", "mastH * 0.55", "L * 0.35", r=0.18, drop=0.5),
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.3", "r": 0.2, "steeve": 28}, "at": ["L * 0.98", "D * 1.05", 0]},
    stay(["L * 0.5", "D * 0.85 + mastH * 1.5", 0], ["L * 0.98", "D * 1.1", 0]), stay(["L * 0.82", "D * 0.85 + mastH * 1.2", 0], on_bowsprit(1.25, 0.98, "D * 1.05", 28)),
])

SHIPS["xebec"] = ship("Xebec", "1650-1800", "the Barbary coast, Spain, France", "the corsairs' xebec: a fast lateen-rigged hull with a long overhanging stern, three masts, the foremast raked forward, oars for a calm",
    {"L": [30, 38], "B": "L * 0.24", "D": "B * 0.42", "mastH": "L * 0.6"}, {"planks": "planks", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.4, plan=[[0, 0.15], [0.12, 0.65], [0.4, 1], [0.7, 0.9], [0.95, 0.35], [1, 0.03]],
         keel=[[0, "D * 0.4"], [0.1, 0], [0.9, 0], [1, "D * 0.35"]], sheer=[[0, "D * 1.3"], [0.4, "D"], [1, "D * 1.15"]],
         deck=[{"y": "D * 0.85", "from": 0.03, "to": 0.97}], rail=0.08, keelBeam=[0.3, 0.3]),
    # THE OVERHANGING STERN (2026-11-03: it had been a board floating behind the transom): a platform carried aft over
    # the rudder on the hull's counter -- a wedge rising from the quarters, wider than the narrow stern below it,
    # its underside sweeping up aft, two knees under it, a rail round it
    {"id": "stern overhang", "type": "plate", "material": "planks", "taper": ["B * 0.56", "B * 0.44"], "at": [0, 0, 0],
     "outline": [["-L * 0.085", "D * 1.24"], ["-L * 0.04", "D * 1.12"], [0, "D * 1.02"], ["L * 0.05", "D * 0.92"], ["L * 0.11", "D * 0.9"], ["L * 0.11", "D * 1.28"], [0, "D * 1.33"], ["-L * 0.085", "D * 1.38"]]},
    {"id": "overhang knees", "type": "rod", "material": "wood", "from": ["L * 0.02", "D * 0.8", "B * 0.12"], "to": ["-L * 0.07", "D * 1.24", "B * 0.24"], "r": 0.12, "mirror": "z"},
    {"id": "overhang rail", "type": "rod", "material": "wood", "from": ["L * 0.08", "D * 1.3 + 0.9", "B * 0.24"], "to": ["-L * 0.083", "D * 1.38 + 0.9", "B * 0.27"], "r": 0.05, "mirror": "z"},
    {"id": "overhang stanchions", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": [0, 0.9, 0], "r": 0.04, "at": [["-L * 0.08", "D * 1.38", "B * 0.27"], ["-L * 0.04", "D * 1.36", "B * 0.26"], [0, "D * 1.33", "B * 0.25"], ["-L * 0.08", "D * 1.38", "-B * 0.27"], ["-L * 0.04", "D * 1.36", "-B * 0.26"], [0, "D * 1.33", "-B * 0.25"]]},
    {"id": "taffrail", "type": "rod", "material": "wood", "from": ["-L * 0.084", "D * 1.38 + 0.9", "B * 0.27"], "to": ["-L * 0.084", "D * 1.38 + 0.9", "-B * 0.27"], "r": 0.05},
    {"id": "guns", "use": "items/components/gun-row", "params": {"n": 9, "from": "L * 0.2", "to": "L * 0.8", "y": "D * 0.95", "z": "B * 0.48", "bore": 0.08, "reach": 0.4}},
    *lateen_rig("L * 0.5", "D * 0.85", "mastH", "L * 0.8", r=0.26, drop=0.55),
    *lateen_rig("L * 0.84", "D * 0.85", "mastH * 0.8", "L * 0.55", r=0.2, drop=0.55, rake=15),
    *lateen_rig("L * 0.15", "D * 0.85", "mastH * 0.6", "L * 0.4", r=0.16, drop=0.5),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.0", "w": "B * 0.08", "tiller": "L * 0.08"}, "at": [0, "D * 0.9", 0]},
])

SHIPS["felucca"] = ship("Felucca", "1500-1900", "Egypt, the Levant", "the Nile's sailing boat: a shallow hull, a great lateen on a raked mast, a small mizzen, an awning aft",
    {"L": [10, 14], "B": "L * 0.3", "D": "B * 0.4", "mastH": "L * 0.65"}, {"planks": "planks-pine", "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.5, plan=[[0, 0.35], [0.15, 0.8], [0.45, 1], [0.8, 0.7], [1, 0.03]],
         keel=[[0, "D * 0.25"], [0.1, 0], [0.9, 0], [1, "D * 0.5"]], sheer=[[0, "D * 1.1"], [0.5, "D"], [1, "D * 1.4"]],
         deck=[{"y": "D * 0.8", "from": 0.03, "to": 0.97}], rail=0.06),
    *lateen_rig("L * 0.62", "D * 0.8", "mastH", "L * 1.1", r=0.15, drop=0.55, steep=0.34, tackH=0.6, rake=10),
    {"id": "awning", "use": "items/components/awning", "params": {"w": "B * 0.9", "d": "L * 0.25", "h": 1.8}, "at": ["L * 0.03", "D * 0.8", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.1", "w": "B * 0.12", "tiller": "L * 0.12", "thick": 0.06}, "at": [0, "D * 0.95", 0]},
])

SHIPS["ship-of-the-line"] = ship("Ship of the line", "1700-1800", "England, France, Spain", "a 74-gun ship of the line: two full gun decks and a quarterdeck, the stern galleries with their windows, a lion at the head, three masts in three tiers of square sails, a bowsprit with its jibs",
    {"L": [50, 58], "B": "L * 0.26", "D": "B * 0.65", "mastH": "L * 0.58"}, {"planks": "planks", "wood": "pine", "trim": "gilt", "band": "#e0c46a"}, [
    hull("L", "B", "D", fullness=0.6, tumblehome=0.3, plan=[[0, 0.35], [0.1, 0.72], [0.35, 1], [0.65, 1], [0.88, 0.6], [1, 0.05]],
         keel=[[0, "D * 0.2"], [0.08, 0], [0.92, 0], [1, "D * 0.25"]], sheer=[[0, "D * 1.08"], [0.5, "D"], [1, "D * 1.05"]],
         deck=[{"y": "D * 0.9", "from": 0.03, "to": 0.97}], rail=0.12, keelBeam=[0.45, 0.45],
         houses=[house(0, 0.44, "D * 0.9", "D * 0.3", 1.1, least=[[0, 0.58], [0.25, 0.76]], windows=6, trim="trim"),
                 house(0, 0.16, "D * 1.2", "D * 0.25", least=[[0, 0.58], [0.7, 0.76]], windows=6, side=2, trim="trim"),
                 house(0.82, 0.97, "D * 0.9", "D * 0.3", 1.1)]),
    {"id": "band", "type": "box", "material": "band", "size": ["L * 0.9", 0.25, 0.04], "at": ["L * 0.5", "D * 0.56", "B * 0.5"], "mirror": "z"},
    {"id": "band upper", "type": "box", "material": "band", "size": ["L * 0.88", 0.25, 0.04], "at": ["L * 0.5", "D * 0.78", "B * 0.465"], "mirror": "z"},
    {"id": "guns lower", "use": "items/components/gun-row", "params": {"n": 14, "from": "L * 0.1", "to": "L * 0.88", "y": "D * 0.45", "z": "B * 0.5", "bore": 0.13}},
    {"id": "guns middle", "use": "items/components/gun-row", "params": {"n": 14, "from": "L * 0.11", "to": "L * 0.86", "y": "D * 0.67", "z": "B * 0.476", "bore": 0.11}},
    {"id": "guns upper", "use": "items/components/gun-row", "params": {"n": 8, "from": "L * 0.12", "to": "L * 0.5", "y": "D * 0.98", "z": "B * 0.44", "bore": 0.09}},
    {"id": "stern trim", "type": "box", "material": "trim", "size": [0.14, 0.22, "B * 0.6"], "along": {"n": 3, "from": [0, "D * 0.9", 0], "to": [0, "D * 1.45", 0]}},
    {"id": "figurehead", "use": "items/components/figurehead", "params": {"style": "lion", "s": "D * 0.3"}, "at": ["L * 1.0", "D * 0.9", 0]},
    {"id": "beakhead", "type": "plate", "material": "planks", "thick": "B * 0.1", "at": ["L", "D * 0.7", 0, 90, 0, 0], "outline": [[0, 0], ["L * 0.08", "D * 0.15"], ["L * 0.08", "D * 0.22"], [0, "D * 0.4"]]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 0.95", "w": "B * 0.06", "tiller": 0}, "at": [0, "D * 0.9", 0]},
    mast("L * 0.5", "D * 0.9", "mastH", r=0.45, top="topmast", topH=0.55),
    square("L * 0.5", "D * 0.9 + mastH * 0.86", "L * 0.55", "mastH * 0.4", belly="L * 0.05"),
    square("L * 0.5", "D * 0.9 + mastH * 1.35", "L * 0.42", "mastH * 0.36", belly="L * 0.04"),
    square("L * 0.5", "D * 0.9 + mastH * 1.55 + mastH * 0.25", "L * 0.28", "mastH * 0.22", belly="L * 0.02"),
    {"id": "main royal mast", "type": "rod", "material": "wood", "from": ["L * 0.5", "D * 0.9 + mastH * 1.5", 0], "to": ["L * 0.5", "D * 0.9 + mastH * 1.85", 0], "r0": 0.14, "r1": 0.08},
    mast("L * 0.8", "D * 1.2", "mastH * 0.88", r=0.4, top="topmast", topH=0.55),
    square("L * 0.8", "D * 1.2 + mastH * 0.75", "L * 0.48", "mastH * 0.36", belly="L * 0.05"),
    square("L * 0.8", "D * 1.2 + mastH * 1.18", "L * 0.36", "mastH * 0.3", belly="L * 0.03"),
    square("L * 0.8", "D * 1.2 + mastH * 1.55", "L * 0.24", "mastH * 0.18", belly="L * 0.02"),
    {"id": "fore royal mast", "type": "rod", "material": "wood", "from": ["L * 0.8", "D * 1.2 + mastH * 1.32", 0], "to": ["L * 0.8", "D * 1.2 + mastH * 1.62", 0], "r0": 0.12, "r1": 0.07},
    mast("L * 0.17", "D * 1.45", "mastH * 0.65", r=0.3, top="topmast", topH=0.5),
    square("L * 0.17", "D * 1.45 + mastH * 0.56", "L * 0.34", "mastH * 0.26", belly="L * 0.03"),
    square("L * 0.17", "D * 1.45 + mastH * 0.88", "L * 0.22", "mastH * 0.18", belly="L * 0.02"),
    {"id": "spanker gaff", "type": "rod", "material": "wood", "from": ["L * 0.17", "D * 1.45 + mastH * 0.5", 0], "to": ["L * 0.02", "D * 1.45 + mastH * 0.62", 0], "r": 0.1},
    {"id": "spanker", "type": "sail", "material": "cloth", "belly": "L * 0.02", "at": ["L * 0.17", "D * 1.45 + mastH * 0.5", 0], "corners": [[0, 0], ["-L * 0.15", "mastH * 0.12"], ["-L * 0.2", "-mastH * 0.22"], [0, "-mastH * 0.28"]]},
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.4", "r": 0.3, "steeve": 20}, "at": ["L * 0.98", "D * 1.1", 0]},
    headsail(["L * 0.8", "D * 1.2 + mastH * 1.33"], ["L * 1.33", "D * 1.1 + L * 0.13"], "L * 0.13", sid="jib"),
    headsail(["L * 0.8", "D * 1.2 + mastH * 0.82"], ["L * 1.1", "D * 1.1 + L * 0.045"], "L * 0.1", sid="fore staysail"),
    stay(["L * 0.5", "D * 0.9 + mastH * 1.85", 0], ["L * 0.8", "D * 1.2 + mastH * 1.3", 0]), stay(["L * 0.8", "D * 1.2 + mastH * 1.62", 0], on_bowsprit(1.35, 0.98, "D * 1.1", 20)),
    stay(["L * 0.5", "D * 0.9 + mastH * 1.5", 0], ["L * 0.17", "D * 1.45 + mastH * 1.0", 0]),
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.5"}, "at": ["L * 0.86", "D * 0.95", "B * 0.5"], "mirror": "z"},
    {"id": "boats", "type": "hull", "material": "planks", "length": "L * 0.115", "beam": "B * 0.2", "depth": "B * 0.09", "fullness": 0.5, "stations": 10, "sides": 4, "plan": [[0, 0.4], [0.2, 0.85], [0.5, 1], [0.8, 0.7], [1, 0.03]], "at": ["L * 0.672", "D * 0.898", 0], "lean": True},   # (between the fore hatch and the foremast: it had lain before the cabin's door)
])

SHIPS["frigate"] = ship("Frigate", "1750-1800", "England, France, America", "a frigate: one gun deck, fast and weatherly, a full ship rig in three tiers, the eyes of the fleet",
    {"L": [42, 48], "B": "L * 0.25", "D": "B * 0.55", "mastH": "L * 0.58"}, {"planks": "planks", "wood": "pine", "band": "#e0c46a", "trim": "gilt"}, [
    hull("L", "B", "D", fullness=0.5, tumblehome=0.22, plan=[[0, 0.3], [0.1, 0.65], [0.35, 1], [0.65, 0.97], [0.9, 0.55], [1, 0.04]],
         keel=[[0, "D * 0.2"], [0.08, 0], [0.92, 0], [1, "D * 0.25"]], sheer=[[0, "D * 1.08"], [0.5, "D"], [1, "D * 1.05"]],
         deck=[{"y": "D * 0.9", "from": 0.03, "to": 0.97}], rail=0.1, keelBeam=[0.4, 0.4],
         houses=[house(0, 0.42, "D * 0.9", "D * 0.28", least=[[0, 0.52], [0.25, 0.7]], windows=5, side=3, trim="trim"),
                 house(0.83, 0.97, "D * 0.9", "D * 0.28")]),
    {"id": "band", "type": "box", "material": "band", "size": ["L * 0.9", 0.22, 0.04], "at": ["L * 0.5", "D * 0.66", "B * 0.49"], "mirror": "z"},
    {"id": "guns", "use": "items/components/gun-row", "params": {"n": 14, "from": "L * 0.1", "to": "L * 0.88", "y": "D * 0.6", "z": "B * 0.49", "bore": 0.11}},
    {"id": "guns upper", "use": "items/components/gun-row", "params": {"n": 6, "from": "L * 0.12", "to": "L * 0.42", "y": "D * 0.98", "z": "B * 0.44", "bore": 0.08}},
    {"id": "figurehead", "use": "items/components/figurehead", "params": {"style": "scroll", "s": "D * 0.3"}, "at": ["L * 1.0", "D * 0.85", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 0.95", "w": "B * 0.06", "tiller": 0}, "at": [0, "D * 0.9", 0]},
    mast("L * 0.5", "D * 0.9", "mastH", r=0.38, top="topmast", topH=0.55),
    square("L * 0.5", "D * 0.9 + mastH * 0.86", "L * 0.52", "mastH * 0.4", belly="L * 0.05"),
    square("L * 0.5", "D * 0.9 + mastH * 1.35", "L * 0.4", "mastH * 0.34", belly="L * 0.04"),
    square("L * 0.5", "D * 0.9 + mastH * 1.78", "L * 0.26", "mastH * 0.2", belly="L * 0.02"),
    {"id": "main royal mast", "type": "rod", "material": "wood", "from": ["L * 0.5", "D * 0.9 + mastH * 1.5", 0], "to": ["L * 0.5", "D * 0.9 + mastH * 1.85", 0], "r0": 0.12, "r1": 0.07},
    mast("L * 0.8", "D * 1.18", "mastH * 0.88", r=0.34, top="topmast", topH=0.55),
    square("L * 0.8", "D * 1.18 + mastH * 0.75", "L * 0.46", "mastH * 0.36", belly="L * 0.05"),
    square("L * 0.8", "D * 1.18 + mastH * 1.18", "L * 0.34", "mastH * 0.3", belly="L * 0.03"),
    square("L * 0.8", "D * 1.18 + mastH * 1.55", "L * 0.22", "mastH * 0.18", belly="L * 0.02"),
    {"id": "fore royal mast", "type": "rod", "material": "wood", "from": ["L * 0.8", "D * 1.18 + mastH * 1.32", 0], "to": ["L * 0.8", "D * 1.18 + mastH * 1.62", 0], "r0": 0.1, "r1": 0.06},
    mast("L * 0.18", "D * 1.18", "mastH * 0.66", r=0.26, top="topmast", topH=0.5),
    square("L * 0.18", "D * 1.18 + mastH * 0.57", "L * 0.32", "mastH * 0.26", belly="L * 0.03"),
    square("L * 0.18", "D * 1.18 + mastH * 0.9", "L * 0.2", "mastH * 0.18", belly="L * 0.02"),
    {"id": "spanker gaff", "type": "rod", "material": "wood", "from": ["L * 0.18", "D * 1.18 + mastH * 0.5", 0], "to": ["L * 0.02", "D * 1.18 + mastH * 0.62", 0], "r": 0.09},
    {"id": "spanker", "type": "sail", "material": "cloth", "belly": "L * 0.02", "at": ["L * 0.18", "D * 1.18 + mastH * 0.5", 0], "corners": [[0, 0], ["-L * 0.16", "mastH * 0.12"], ["-L * 0.21", "-mastH * 0.22"], [0, "-mastH * 0.3"]]},
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.4", "r": 0.26, "steeve": 20}, "at": ["L * 0.98", "D * 1.05", 0]},
    headsail(["L * 0.8", "D * 1.18 + mastH * 1.33"], ["L * 1.33", "D * 1.1 + L * 0.13"], "L * 0.13", sid="jib"),
    headsail(["L * 0.8", "D * 1.18 + mastH * 0.82"], ["L * 1.1", "D * 1.1 + L * 0.045"], "L * 0.1", sid="fore staysail"),
    stay(["L * 0.5", "D * 0.9 + mastH * 1.85", 0], ["L * 0.8", "D * 1.18 + mastH * 1.3", 0]), stay(["L * 0.8", "D * 1.18 + mastH * 1.62", 0], on_bowsprit(1.35, 0.98, "D * 1.05", 20)),
    stay(["L * 0.5", "D * 0.9 + mastH * 1.5", 0], ["L * 0.18", "D * 1.18 + mastH * 1.0", 0]),
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.5"}, "at": ["L * 0.86", "D * 0.95", "B * 0.5"], "mirror": "z"},
])

SHIPS["east-indiaman"] = ship("East Indiaman", "1700-1800", "England, the Netherlands, France, Sweden", "an East India Company ship: as big as a ship of the line and armed like a frigate, a merchant's hull with a high stern and galleries, a full ship rig",
    {"L": [46, 54], "B": "L * 0.26", "D": "B * 0.65", "mastH": "L * 0.57"}, {"planks": "planks", "wood": "pine", "band": "#d8c890", "trim": "gilt"}, [
    hull("L", "B", "D", fullness=0.62, tumblehome=0.25, plan=[[0, 0.35], [0.1, 0.72], [0.35, 1], [0.65, 1], [0.88, 0.6], [1, 0.05]],
         keel=[[0, "D * 0.2"], [0.08, 0], [0.92, 0], [1, "D * 0.25"]], sheer=[[0, "D * 1.12"], [0.5, "D"], [1, "D * 1.05"]],
         deck=[{"y": "D * 0.9", "from": 0.03, "to": 0.97}], rail=0.12, keelBeam=[0.45, 0.45],
         houses=[house(0, 0.47, "D * 0.9", "D * 0.3", 1.1, least=[[0, 0.58], [0.25, 0.76]], windows=6, trim="trim"),
                 house(0, 0.18, "D * 1.2", "D * 0.25", least=[[0, 0.58], [0.7, 0.76]], windows=6, side=2, trim="trim"),
                 house(0.82, 0.97, "D * 0.9", "D * 0.3", 1.1)]),
    {"id": "band", "type": "box", "material": "band", "size": ["L * 0.9", 0.3, 0.04], "at": ["L * 0.5", "D * 0.68", "B * 0.485"], "mirror": "z"},
    {"id": "guns", "use": "items/components/gun-row", "params": {"n": 13, "from": "L * 0.1", "to": "L * 0.88", "y": "D * 0.62", "z": "B * 0.49", "bore": 0.1}},
    {"id": "stern trim", "type": "box", "material": "trim", "size": [0.14, 0.22, "B * 0.6"], "along": {"n": 3, "from": [0, "D * 0.9", 0], "to": [0, "D * 1.45", 0]}},
    {"id": "figurehead", "use": "items/components/figurehead", "params": {"style": "scroll", "s": "D * 0.3"}, "at": ["L * 1.0", "D * 0.88", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 0.95", "w": "B * 0.06", "tiller": 0}, "at": [0, "D * 0.9", 0]},
    mast("L * 0.5", "D * 0.9", "mastH", r=0.42, top="topmast", topH=0.55),
    square("L * 0.5", "D * 0.9 + mastH * 0.86", "L * 0.54", "mastH * 0.4", belly="L * 0.05"),
    square("L * 0.5", "D * 0.9 + mastH * 1.35", "L * 0.42", "mastH * 0.36", belly="L * 0.04"),
    square("L * 0.5", "D * 0.9 + mastH * 1.78", "L * 0.28", "mastH * 0.22", belly="L * 0.02"),
    {"id": "main royal mast", "type": "rod", "material": "wood", "from": ["L * 0.5", "D * 0.9 + mastH * 1.5", 0], "to": ["L * 0.5", "D * 0.9 + mastH * 1.85", 0], "r0": 0.13, "r1": 0.08},
    mast("L * 0.8", "D * 1.2", "mastH * 0.88", r=0.38, top="topmast", topH=0.55),
    square("L * 0.8", "D * 1.2 + mastH * 0.75", "L * 0.48", "mastH * 0.36", belly="L * 0.05"),
    square("L * 0.8", "D * 1.2 + mastH * 1.18", "L * 0.36", "mastH * 0.3", belly="L * 0.03"),
    square("L * 0.8", "D * 1.2 + mastH * 1.55", "L * 0.24", "mastH * 0.18", belly="L * 0.02"),
    {"id": "fore royal mast", "type": "rod", "material": "wood", "from": ["L * 0.8", "D * 1.2 + mastH * 1.32", 0], "to": ["L * 0.8", "D * 1.2 + mastH * 1.62", 0], "r0": 0.11, "r1": 0.07},
    mast("L * 0.17", "D * 1.45", "mastH * 0.65", r=0.28, top="topmast", topH=0.5),
    square("L * 0.17", "D * 1.45 + mastH * 0.56", "L * 0.34", "mastH * 0.26", belly="L * 0.03"),
    square("L * 0.17", "D * 1.45 + mastH * 0.88", "L * 0.22", "mastH * 0.18", belly="L * 0.02"),
    {"id": "spanker gaff", "type": "rod", "material": "wood", "from": ["L * 0.17", "D * 1.45 + mastH * 0.5", 0], "to": ["L * 0.02", "D * 1.45 + mastH * 0.62", 0], "r": 0.1},
    {"id": "spanker", "type": "sail", "material": "cloth", "belly": "L * 0.02", "at": ["L * 0.17", "D * 1.45 + mastH * 0.5", 0], "corners": [[0, 0], ["-L * 0.15", "mastH * 0.12"], ["-L * 0.2", "-mastH * 0.22"], [0, "-mastH * 0.28"]]},
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.4", "r": 0.3, "steeve": 20}, "at": ["L * 0.98", "D * 1.1", 0]},
    headsail(["L * 0.8", "D * 1.2 + mastH * 1.33"], ["L * 1.33", "D * 1.1 + L * 0.13"], "L * 0.13", sid="jib"),
    headsail(["L * 0.8", "D * 1.2 + mastH * 0.82"], ["L * 1.1", "D * 1.1 + L * 0.045"], "L * 0.1", sid="fore staysail"),
    stay(["L * 0.5", "D * 0.9 + mastH * 1.85", 0], ["L * 0.8", "D * 1.2 + mastH * 1.3", 0]), stay(["L * 0.8", "D * 1.2 + mastH * 1.62", 0], on_bowsprit(1.35, 0.98, "D * 1.1", 20)),
    stay(["L * 0.5", "D * 0.9 + mastH * 1.5", 0], ["L * 0.17", "D * 1.45 + mastH * 1.0", 0]),
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.5"}, "at": ["L * 0.86", "D * 0.95", "B * 0.5"], "mirror": "z"},
])


# ---- FITTING OUT (2026-11-03): what the game needs of a ship, and the rigging every masted one lacked ------------------
# Read off each ship's own hull LINES (so the anchors follow the hull as L, B, D are drawn by the seed), per ship from
# FIT below:
#   MARKERS (items.js `markers`, resolved at the drawn size, in the ship's frame: stern x = 0, bow +x, keel y = 0):
#     waterline  [L/2, the waterline, 0]       data {draught}: float the ship so this marker sits on the water
#     moor       at the bow and the stern      data {end: bow|stern}: where the lines are made fast (bitts drawn there on a decked ship)
#     gangplank  on each side at the waist     data {side: starboard|port}: the gunwale's top, yaw turned outboard (+x of the marker points off the ship)
#     hold       over each hatch (or the open waist's floor)  data {i, w, l, floor}: where cargo goes in and out; `floor` the hold's bottom
#     helm       where the steersman stands
#   SHROUDS: every upright mast gets its standing rigging, lower shrouds to the rail and, on a mast with a topmast, the
#   topmast's to its top.
import re


def _num(v):
    return isinstance(v, (int, float))


def line_at(line, t):
    """a hull line's value at t, as an expression (the lines are lists of [t, value], value a number or an expression)"""
    if line is None:
        return None
    for k in range(1, len(line)):
        if t <= line[k][0] + 1e-9:
            t0, a = line[k - 1]; t1, b = line[k]
            f = 0 if t1 == t0 else max(0, min(1, (t - t0) / (t1 - t0)))
            return lerp(a, b, f)
    return line[-1][1]


def coef(v):
    """an expression `D * k` / `D` / a number -> (name, k) where it can be read so"""
    if _num(v):
        return (None, float(v))
    m = re.fullmatch(r"\s*([A-Za-z]+)\s*\*\s*([\d.]+)\s*", str(v))
    if m:
        return (m.group(1), float(m.group(2)))
    if re.fullmatch(r"\s*[A-Za-z]+\s*", str(v)):
        return (str(v).strip(), 1.0)
    return None


def lerp(a, b, f):
    if f <= 1e-9:
        return a
    if f >= 1 - 1e-9:
        return b
    ca, cb = coef(a), coef(b)
    if ca and cb and (ca[0] == cb[0] or ca[1] == 0 or cb[1] == 0):
        name = ca[0] or cb[0]
        k = round(ca[1] + (cb[1] - ca[1]) * f, 4)
        return k if name is None else f"{name} * {k}"
    return f"(({a}) + (({b}) - ({a})) * {round(f, 4)})"


def ex(*xs):
    """join expressions with + (numbers folded)"""
    num, terms = 0.0, []
    for x in xs:
        if _num(x):
            num += x
        elif x not in (None, ""):
            terms.append(f"({x})" if any(c in str(x) for c in "+-") and not str(x).startswith("(") else str(x))
    if num or not terms:
        terms.append(str(round(num, 4)))
    return " + ".join(terms)


def mul(a, k):
    return round(a * k, 4) if _num(a) else f"({a}) * {k}"


def tfrom(x):
    """the t (share of L) a mast or a part stands at, read off its x (`L * k`, or a number over L's middle)"""
    c = coef(x)
    if c and c[0] == "L":
        return c[1]
    m = re.match(r"\s*L\s*\*\s*([\d.]+)", str(x))
    return float(m.group(1)) if m else None


class Lines:
    def __init__(self, h):
        self.h = h
        D = "D"
        self.sheer = h.get("sheer") or [[0, "D * 1.12"], [0.5, "D"], [1, "D * 1.2"]]
        self.keel = h.get("keel") or [[0, "D * 0.35"], [0.12, 0], [0.88, 0], [1, "D * 0.4"]]
        self.plan = h.get("plan") or [[0, 0], [0.08, 0.38], [0.3, 0.9], [0.55, 1], [0.8, 0.7], [0.95, 0.25], [1, 0]]
        self.tumble = h.get("tumblehome", 0) or 0
        self.decks = h.get("deck") or []
        self.L, self.B = h.get("length", "L"), h.get("beam", "B")

    def sheer_at(self, t):
        return line_at(self.sheer, t)

    def hb_top(self, t):
        """the half-breadth at the gunwale (its tumblehome taken off)"""
        k = line_at(self.plan, t)
        k = k if _num(k) else 1
        return mul(f"{self.B} * 0.5", round(k * (1 - self.tumble), 4))

    def hb_at_height(self, t, frac):
        """the half-breadth at a share `frac` of the side's height (0 the keel .. 1 the sheer), as the hull's section draws it"""
        k = line_at(self.plan, t); k = k if _num(k) else 1
        return mul(f"{self.B} * 0.5", round(k * (1 - self.tumble * max(0, frac - 0.55) / 0.45), 4))

    def deck_at(self, t):
        for d in self.decks:
            if d.get("from", 0) - 1e-6 <= t <= d.get("to", 1) + 1e-6:
                return d["y"]
        return None


# per ship: wl the waterline (a share of D); hold [t...] the hatches (or the open hold's middle), hatch [w (share of
# B), l (share of L)] or None for an open hold, floor the hold's bottom (share of D); plank t of the gangway; helm t;
# bow / stern t of the mooring bitts; shrouds n a side (0: none -- a lateen's mast has a few, a canoe's none);
# deck an expression where the ship has no deck line; ratio of the hull this all reads: `hull` (the part's id)
FIT = {
    "dugout":         dict(wl=0.45, hold=[0.5], hatch=None, floor=0.2, plank=0.5, helm=0.12, bow=0.95, stern=0.05, shrouds=0),
    "reed-boat":      dict(wl=0.45, hold=[0.5], hatch=None, floor=0.6, plank=0.5, helm=0.15, bow=0.92, stern=0.08, shrouds=0),
    "egyptian-boat":  dict(wl=0.5, hold=[0.6, 0.75], hatch=None, floor=0.88, plank=0.55, helm=0.08, bow=0.94, stern=0.06, shrouds=0),
    "trireme":        dict(wl=0.55, hold=[0.3], hatch=None, floor=0.9, plank=0.5, helm=0.1, bow=0.94, stern=0.06, shrouds=0),
    "roman-merchant": dict(wl=0.6, hold=[0.42, 0.62], hatch=[0.35, 0.09], floor=0.2, plank=0.5, helm=0.14, bow=0.93, stern=0.06, shrouds=3),
    "longship":       dict(wl=0.5, hold=[0.5], hatch=None, floor=0.25, plank=0.5, helm=0.1, bow=0.93, stern=0.07, shrouds=2),
    "knarr":          dict(wl=0.55, hold=[0.42, 0.58], hatch=None, floor=0.2, plank=0.5, helm=0.1, bow=0.93, stern=0.07, shrouds=2),
    "cog":            dict(wl=0.6, hold=[0.38, 0.66], hatch=[0.4, 0.09], floor=0.15, plank=0.5, helm=0.12, bow=0.9, stern=0.06, shrouds=4),
    "carrack":        dict(wl=0.6, hold=[0.38, 0.65], hatch=[0.32, 0.07], floor=0.15, plank=0.55, helm=0.25, bow=0.88, stern=0.06, shrouds=5),
    "caravel":        dict(wl=0.58, hold=[0.4, 0.7], hatch=[0.3, 0.07], floor=0.15, plank=0.45, helm=0.15, bow=0.92, stern=0.06, shrouds=3),
    "galleon":        dict(wl=0.6, hold=[0.56, 0.67], hatch=[0.3, 0.06], floor=0.12, plank=0.52, helm=0.3, bow=0.86, stern=0.05, shrouds=6),
    "galley":         dict(wl=0.5, hold=[0.4], hatch=[0.3, 0.04], floor=0.2, plank=0.45, helm=0.08, bow=0.92, stern=0.05, shrouds=2),
    "dhow":           dict(wl=0.58, hold=[0.4, 0.68], hatch=[0.35, 0.08], floor=0.15, plank=0.5, helm=0.08, bow=0.92, stern=0.25, shrouds=2),
    "junk":           dict(wl=0.6, hold=[0.4, 0.68], hatch=[0.35, 0.07], floor=0.15, plank=0.45, helm=0.08, bow=0.95, stern=0.27, shrouds=0),
    "sampan":         dict(wl=0.4, hold=[0.3], hatch=None, floor=0.35, plank=0.3, helm=0.08, bow=0.94, stern=0.06, shrouds=0),
    "outrigger-canoe": dict(wl=0.45, hold=[0.4], hatch=None, floor=0.3, plank=0.4, helm=0.1, bow=0.94, stern=0.06, shrouds=0),
    "voyaging-canoe": dict(wl=0.5, hold=[0.5], hatch=None, floor=1.04, plank=0.6, helm=0.08, bow=0.92, stern=0.08, shrouds=0, deck="D * 1.04"),
    "gondola":        dict(wl=0.4, hold=[0.45], hatch=None, floor=0.45, plank=0.5, helm=0.18, bow=0.9, stern=0.1, shrouds=0),
    "birchbark-canoe": dict(wl=0.4, hold=[0.5], hatch=None, floor=0.2, plank=0.5, helm=0.12, bow=0.94, stern=0.06, shrouds=0),
    "kayak":          dict(wl=0.5, hold=[0.45], hatch=None, floor=0.3, plank=0.45, helm=0.45, bow=0.96, stern=0.04, shrouds=0),
    "umiak":          dict(wl=0.42, hold=[0.5], hatch=None, floor=0.2, plank=0.5, helm=0.1, bow=0.94, stern=0.06, shrouds=0),
    "coracle":        dict(wl=0.4, hold=[0.5], hatch=None, floor=0.2, plank=0.5, helm=0.7, bow=0.95, stern=0.05, shrouds=0),
    "fishing-boat":   dict(wl=0.45, hold=[0.4], hatch=None, floor=0.2, plank=0.5, helm=0.08, bow=0.94, stern=0.04, shrouds=1),
    "skiff":          dict(wl=0.42, hold=[0.5], hatch=None, floor=0.2, plank=0.5, helm=0.12, bow=0.95, stern=0.04, shrouds=0),
    "fluyt":          dict(wl=0.62, hold=[0.4, 0.66], hatch=[0.28, 0.07], floor=0.12, plank=0.55, helm=0.22, bow=0.9, stern=0.06, shrouds=5),
    "xebec":          dict(wl=0.55, hold=[0.4], hatch=[0.3, 0.06], floor=0.15, plank=0.45, helm=0.08, bow=0.92, stern=0.05, shrouds=2),
    "felucca":        dict(wl=0.45, hold=[0.45], hatch=None, floor=0.8, plank=0.45, helm=0.1, bow=0.94, stern=0.05, shrouds=0),
    "ship-of-the-line": dict(wl=0.62, hold=[0.36, 0.64], hatch=[0.22, 0.05], floor=0.12, plank=0.58, helm=0.3, bow=0.88, stern=0.06, shrouds=7),
    "frigate":        dict(wl=0.6, hold=[0.36, 0.64], hatch=[0.22, 0.05], floor=0.12, plank=0.58, helm=0.3, bow=0.88, stern=0.06, shrouds=6),
    "east-indiaman":  dict(wl=0.62, hold=[0.36, 0.64], hatch=[0.24, 0.06], floor=0.12, plank=0.58, helm=0.3, bow=0.88, stern=0.06, shrouds=7),
}


def fit_out(name, sh):
    f = FIT.get(name)
    if not f:
        return
    hp = next((p for p in sh["parts"] if p.get("type") == "hull" and p.get("id") == "hull"), None)
    if not hp:
        return
    Ln = Lines(hp)
    zoff = hp.get("at", [0, 0, 0])[2] if hp.get("at") else 0
    wl = mul("D", f["wl"])
    deckY = lambda t: f.get("deck") or Ln.deck_at(t)
    mk, parts = [], []
    mk.append({"role": "waterline", "at": ["L * 0.5", wl, 0], "data": {"draught": wl}})
    # MOORING: at the bitts on a decked ship, else at the stem- and sternhead
    for end, t in (("bow", f["bow"]), ("stern", f["stern"])):
        d = deckY(t)
        if d is not None and f.get("hatch"):
            s_ = 0.7 if "L" else 0
            parts.append({"id": f"bitts {end}", "use": "items/components/bitts", "params": {"s": "max(0.45, min(1.0, B * 0.07))", "gap": "max(0.35, B * 0.06)"}, "at": [f"L * {t}", d, 0]})
            mk.append({"role": "moor", "at": [f"L * {t}", ex(d, "max(0.45, min(1.0, B * 0.07))"), 0], "data": {"end": end}})
        else:
            mk.append({"role": "moor", "at": [f"L * {t}", Ln.sheer_at(t), 0], "data": {"end": end}})
    # THE GANGPLANK: the gunwale's top at the waist, both sides, turned outboard
    t = f["plank"]
    for side, sg, yaw in (("starboard", 1, -90), ("port", -1, 90)):
        z = f.get("plankZ") or Ln.hb_top(t)   # (plankY / plankZ / plankDeck: a gate in a wall rather than the rail)
        zz = ex(zoff, z) if zoff else z   # (a twin hull's outer side)
        py = f.get("plankY") or ex(Ln.sheer_at(t), 0.06)
        pdeck = f.get("plankDeck") or (deckY(t) if deckY(t) is not None else mul("D", f["floor"]))
        mk.append({"role": "gangplank", "at": [f"L * {t}", py, zz if sg > 0 else mul(zz, -1), yaw], "data": {"side": side, "deck": pdeck}})
        if f.get("hatch"):   # (a decked ship's bulwark: steps down inside it from the plank, and up again)
            parts.append({"id": f"entry steps {side}", "use": "items/components/ladder", "params": {"h": f"({py}) - ({pdeck})"}, "at": [f"L * {t}", pdeck, mul(z, sg), yaw]})
    # THE HOLD: over each hatch (drawn), or the open hold's floor
    for i, t in enumerate(f["hold"]):
        d = deckY(t)
        if f.get("hatch") and d is not None:
            w, l = f["hatch"]
            parts.append({"id": f"hatch {i}", "use": "items/components/hatch", "params": {"w": f"B * {w}", "d": f"L * {l}", "h": "min(0.45, D * 0.08)"}, "at": [f"L * {t}", d, 0]})
            mk.append({"role": "hold", "at": [f"L * {t}", ex(d, "min(0.45, D * 0.08)"), 0], "data": {"i": i, "w": f"B * {w}", "l": f"L * {l}", "floor": mul("D", f["floor"])}})
        else:
            y = mul("D", f["floor"]) if d is None or not f.get("hatch") else d
            mk.append({"role": "hold", "at": [f"L * {t}", y, 0 if f.get("deck") else zoff], "data": {"i": i, "w": f"B * 0.5", "l": f"L * {round(0.5 / max(1, len(f['hold'])), 3)}", "floor": y}})
    # THE HELM
    t = f["helm"]; d = deckY(t)
    mk.append({"role": "helm", "at": [f"L * {t}", d if d is not None else mul("D", f["floor"]), zoff]})
    # SHROUDS for every upright mast (a raked one -- an artemon, a felucca's -- keeps its stays)
    n = f.get("shrouds", 0)
    if n:
        for p in list(sh["parts"]):
            if p.get("use") != "items/components/mast" or len(p.get("at", [])) > 3 and any(p["at"][3:]):
                continue
            t = tfrom(p["at"][0])
            if t is None:
                continue
            x, y, h, r = p["at"][0], p["at"][1], p["params"]["h"], p["params"].get("r", 0.2)
            top = ex(y, mul(h, 0.97))
            foot = Ln.sheer_at(t)
            z = Ln.hb_top(t)
            topm = p["params"].get("top") == "topmast"
            tH = p["params"].get("topH", 0.5)
            parts.append({"id": f"shrouds {x}", "use": "items/components/shrouds", "at": [x, 0, 0], "params": {
                "top": top, "foot": foot, "z": z if not zoff else ex(zoff, z), "n": n, "r": round(max(0.015, min(0.05, (r if _num(r) else 0.2) * 0.12)), 3),
                "rat": 1 if n >= 3 else 0, "topmast": 1 if topm else 0,
                **({"ttop": ex(y, mul(h, round(0.97 * (1 + tH), 3))), "tfoot": ex(y, mul(h, 0.9)), "mr": r} if topm else {})}})
    sh["parts"].extend(parts)
    sh["markers"] = mk + sh.get("markers", [])
    sh["params"].setdefault("wl", wl)


# ---- THE LARGE SHIPS EACH PERIOD LACKED (2026-11-03) ---------------------------------------------------------------
# Sizes: sourced where a find or a record gives them (said so), else estimates from the pictures (said so).

PUNT_PLAN = [[0, 0.02], [0.1, 0.45], [0.4, 1], [0.7, 0.95], [0.9, 0.45], [1, 0.03]]
SHIPS["punt-ship"] = ship("Egyptian seagoing ship", "-2500--1000", "Egypt, the Red Sea", "the ship of Hatshepsut's expedition to Punt (the Deir el-Bahari reliefs, about -1470): a long keel-less hull held from sagging by a hogging truss -- a great cable from stern to stem over forked crutches -- the deck beams' ends through the sides, the stern rising and curling forward into a papyrus umbel, a broad sail far wider than it is tall between a yard and a boom, fifteen oars a side, two great steering oars on the quarters and a railed platform at either end. (About 21-25 m and 5 m in the beam: the Min of the Desert reconstruction is 20 m; the rest estimated from the reliefs)",
    {"L": [21, 25], "B": "L * 0.21", "D": "B * 0.36", "mastH": "L * 0.42"}, {"planks": "planks-pine", "wood": "pine", "cloth": "linen", "trim": "#2f6f7a", "band": "#a8452e"}, [
    hull("L", "B", "D", fullness=0.4, plan=PUNT_PLAN,
         keel=[[0, "D * 1.9"], [0.1, "D * 0.5"], [0.28, 0], [0.75, 0], [0.92, "D * 0.6"], [1, "D * 1.3"]],
         sheer=[[0, "D * 3.0"], [0.05, "D * 1.8"], [0.14, "D * 1.15"], [0.5, "D"], [0.86, "D * 1.15"], [0.95, "D * 1.5"], [1, "D * 1.75"]],
         deck=[{"y": "D * 0.88", "from": 0.08, "to": 0.92}], rail=0.07),
    {"id": "band", "type": "box", "material": "band", "size": ["L * 0.66", 0.16, 0.04], "at": ["L * 0.5", "D * 0.98", "B * 0.5"], "mirror": "z"},
    {"id": "beam ends", "type": "box", "material": "wood", "size": [0.22, 0.2, 0.3], "at": beside(PUNT_PLAN, [round(0.2 + 0.05 * k, 2) for k in range(13)], "D * 0.8"), "mirror": "z"},
    {"id": "umbel stalk", "type": "sweep", "material": "trim", "path": [[0.0, "D * 2.9", 0], ["-L * 0.01", "D * 3.6", 0], ["L * 0.02", "D * 4.1", 0], ["L * 0.05", "D * 4.2", 0]], "radii": [0.2, 0.17, 0.14, 0.12]},
    {"id": "umbel", "type": "lathe", "material": "trim", "at": ["L * 0.05", "D * 4.2", 0, 0, 0, -70], "profile": [[0.08, 0], [0.25, 0.25], [0.55, 0.6], [0.6, 0.65]], "caps": False, "double": True},
    {"id": "prow", "type": "box", "material": "planks", "size": ["L * 0.05", 0.3, "B * 0.12"], "at": ["L * 1.0", "D * 1.7", 0]},
    {"id": "truss post", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": [0, "D * 2.6", 0], "r": 0.08,
     "at": [["L * 0.24", "D * 0.88", 0], ["L * 0.38", "D * 0.88", 0], ["L * 0.66", "D * 0.88", 0], ["L * 0.8", "D * 0.88", 0]]},
    {"id": "truss", "type": "sweep", "material": "rope", "r": 0.07, "path": [["L * 0.06", "D * 2.4", 0], ["L * 0.24", "D * 3.45", 0], ["L * 0.38", "D * 3.5", 0], ["L * 0.66", "D * 3.5", 0], ["L * 0.8", "D * 3.45", 0], ["L * 0.95", "D * 1.6", 0]]},
    {"id": "stern platform", "use": "items/components/castle", "params": {"w": "B * 0.55", "d": "L * 0.1", "h": "max(D * 0.9, 1.85)", "rail": 0.8, "crenels": 0, "posts": 1}, "at": ["L * 0.17", "D * 0.88", 0, 180, 0, 0]},
    {"id": "bow platform", "use": "items/components/castle", "params": {"w": "B * 0.5", "d": "L * 0.08", "h": "D * 0.7", "rail": 0.8, "crenels": 0, "posts": 1}, "at": ["L * 0.84", "D * 0.88", 0]},
    mast("L * 0.5", "D * 0.88", "mastH", r=0.18),
    square("L * 0.5", "D * 0.88 + mastH * 0.95", "L * 0.68", "mastH * 0.55", belly="L * 0.03", foot=1.0),
    {"id": "boom", "use": "items/components/yard", "params": {"l": "L * 0.7", "r": 0.1}, "at": ["L * 0.5", "D * 0.88 + mastH * 0.4", 0, 90, 0, 0]},
    {"id": "oars", "use": "items/components/oars", "params": {"n": 15, "from": "L * 0.22", "to": "L * 0.78", "y": "D * 1.0", "z": "B * 0.5", "l": "L * 0.2", "dip": 22, "reach": 0.25}},
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "L * 0.3", "bladeW": 0.55}, "at": ["L * 0.1", "D * 1.6", "B * 0.32", 0, 0, -38], "mirror": "z"},
    {"id": "steering post", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": [0, "D * 1.3", 0], "r": 0.08, "at": ["L * 0.13", "D * 0.88", "B * 0.26"], "mirror": "z"},
    stay(["L * 0.5", "D * 0.88 + mastH", 0], ["L * 0.96", "D * 1.6", 0]), stay(["L * 0.5", "D * 0.88 + mastH", 0], ["L * 0.08", "D * 2.4", 0]),
])

SHIPS["gaulos"] = ship("Phoenician merchantman", "-1100--300", "Phoenicia, Carthage, the Greek and Punic Mediterranean", "the gaulos -- the 'tub' the Greeks named the Phoenicians' round merchant ship: a beamy, deep hull with its stem and sternpost rising alike, a horse's head on the stem, a wicker fence round the open hold heaped with amphorae, one broad square sail brailed up to its yard and a crow's nest on the mast, two steering oars. (About 18-25 m; the Uluburun and Kyrenia wrecks are 15 m and smaller, the Ma'agan Michael 13 m -- the size estimated from the texts' cargoes of 100-400 t)",
    {"L": [18, 24], "B": "L * 0.32", "D": "B * 0.48", "mastH": "L * 0.55"}, {"planks": "planks", "wood": "pine", "cloth": {"pick": ["canvas", "sail-tan"]}, "wicker": "reed", "trim": "#7a2a24"}, [
    hull("L", "B", "D", fullness=0.5, plan=[[0, 0.03], [0.12, 0.6], [0.4, 1], [0.6, 1], [0.88, 0.6], [1, 0.03]],
         keel=[[0, "D * 0.6"], [0.12, "D * 0.05"], [0.3, 0], [0.7, 0], [0.88, "D * 0.05"], [1, "D * 0.6"]],
         sheer=[[0, "D * 1.75"], [0.1, "D * 1.2"], [0.5, "D"], [0.9, "D * 1.2"], [1, "D * 1.75"]],
         deck=[{"y": "D * 0.82", "from": 0.04, "to": 0.2}, {"y": "D * 0.82", "from": 0.8, "to": 0.96}, {"y": "D * 0.3", "from": 0.2, "to": 0.8}], rail=0.08, keelBeam=[0.25, 0.3], postRise="D * 0.25"),
    {"id": "ladder aft", "use": "items/components/ladder", "params": {"h": "D * 0.52"}, "at": ["L * 0.2", "D * 0.3", 0, 180, 0, 0]},
    {"id": "ladder fore", "use": "items/components/ladder", "params": {"h": "D * 0.52"}, "at": ["L * 0.8", "D * 0.3", 0]},
    {"id": "wicker fence", "type": "box", "material": "wicker", "size": ["L * 0.6", 0.7, 0.06], "at": ["L * 0.5", "D + 0.35", "B * 0.49"], "mirror": "z"},
    {"id": "horse neck", "type": "sweep", "material": "trim", "path": [["L * 0.995", "D * 1.95", 0], ["L * 1.02", "D * 2.2", 0], ["L * 1.035", "D * 2.4", 0]], "radii": [0.22, 0.18, 0.15]},
    {"id": "horse head", "type": "box", "material": "trim", "size": [0.7, 0.3, 0.26], "round": 0.08, "at": ["L * 1.035 + 0.2", "D * 2.4 + 0.05", 0, 0, 0, -25]},
    {"id": "horse ears", "type": "box", "material": "trim", "size": [0.08, 0.2, 0.05], "at": ["L * 1.035 + 0.02", "D * 2.4 + 0.22", 0.07], "mirror": "z"},
    {"id": "amphorae", "use": "items/tools/transport-amphora", "along": {"n": 5, "from": ["L * 0.28", "D * 0.3", "-B * 0.22"], "to": ["L * 0.72", "D * 0.3", "-B * 0.22"]}, "at": [0, 0, 0, 0, 0, 0]},
    {"id": "amphorae 2", "use": "items/tools/transport-amphora", "along": {"n": 5, "from": ["L * 0.3", "D * 0.3", "B * 0.22"], "to": ["L * 0.7", "D * 0.3", "B * 0.22"]}, "at": [0, 0, 0, 0, 0, 0]},
    {"id": "amphorae 3", "use": "items/tools/transport-amphora", "along": {"n": 4, "from": ["L * 0.34", "D * 0.3", 0], "to": ["L * 0.68", "D * 0.3", 0]}, "at": [0, 0, 0, 0, 0, 0]},
    mast("L * 0.48", "D * 0.3", "mastH + D * 0.5", r=0.22, top="crowsnest"),
    square("L * 0.48", "D * 0.8 + mastH * 0.9", "L * 0.55", "mastH * 0.55", belly="L * 0.05"),
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "D * 1.8", "bladeW": 0.5}, "at": ["L * 0.1", "D * 1.3", "B * 0.38", 0, 0, -32], "mirror": "z"},
    stay(["L * 0.48", "D * 0.8 + mastH", 0], ["L * 0.97", "D * 1.7", 0]), stay(["L * 0.48", "D * 0.8 + mastH", 0], ["L * 0.04", "D * 1.7", 0]),
])


def galley_parts(oars_n=25, masts=2, banks=1, sail_l=0.72):
    """the hull, outrigger, spur and rig a Mediterranean war galley shares (the galley, the dromon, the kadirga)"""
    ps = [
        hull("L", "B", "D", fullness=0.4, plan=[[0, 0.15], [0.1, 0.6], [0.35, 1], [0.7, 0.95], [0.93, 0.4], [1, 0.03]],
             keel=[[0, "D * 0.35"], [0.08, 0], [0.92, 0], [1, "D * 0.2"]], sheer=[[0, "D * 1.3"], [0.15, "D * 1.05"], [0.5, "D"], [0.9, "D * 1.05"], [1, "D * 1.15"]],
             deck=[{"y": "D * 0.9", "from": 0.04, "to": 0.96}], rail=0.06, keelBeam=[0.25, 0.3]),
        {"id": "outrigger", "type": "box", "material": "wood", "size": ["L * 0.7", 0.18, 0.5], "at": ["L * 0.5", "D * 0.95", "B * 0.62"], "mirror": "z"},
        # (2026-12-08: the beams across that carry it -- it hung in the air beside the hull)
        {"id": "outrigger beams", "type": "box", "material": "wood", "size": [0.16, 0.14, "B * 0.34"], "along": {"n": 8, "from": ["L * 0.18", "D * 0.95 - 0.02", "B * 0.5"], "to": ["L * 0.82", "D * 0.95 - 0.02", "B * 0.5"]}, "mirror": "z"},
        {"id": "oars", "use": "items/components/oars", "params": {"n": oars_n, "from": "L * 0.16", "to": "L * 0.85", "y": "D * 0.98 - 0.07", "z": "B * 0.75", "l": "L * 0.23", "dip": 20, "reach": 0.3, "lay": 0.82}},   # (shipped: laid on the outrigger)
        {"id": "spur", "type": "rod", "material": "wood", "from": ["L * 0.97", "D * 1.1", 0], "to": ["L * 1.12", "D * 1.25", 0], "r0": 0.18, "r1": 0.08},
        *lateen_rig("L * 0.55", "D * 0.9", "mastH", f"L * {sail_l}", r=0.24, drop=0.5, steep=0.34),
        {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.1", "w": "B * 0.1", "tiller": "L * 0.06"}, "at": [0, "D * 1.0", 0]},
    ]
    if masts > 1:
        ps += lateen_rig("L * 0.8", "D * 0.9", "mastH * 0.7", "L * 0.45", r=0.18, drop=0.5, steep=0.34)
    if banks > 1:
        ps.append({"id": "oars lower", "use": "items/components/oars", "params": {"n": oars_n, "from": "L * 0.17", "to": "L * 0.84", "y": "D * 0.62", "z": "B * 0.5", "l": "L * 0.2", "dip": 14, "reach": 0.3}})
    return ps


SHIPS["dromon"] = ship("Dromon", "500-1200", "Byzantium", "the Byzantine war galley of the Taktika of Leo VI: two banks of twenty-five oars a side, the lower worked from below the deck, a spur (not a ram) over the waterline, two lateen masts, the siphon for the Greek fire in the prow under its little forecastle, a wooden castle by the mainmast and the commander's tent at the stern, shields along the bulwarks. (Its length sourced from the reconstructions after the Taktika, about 31-32 m by 4.5 m)",
    {"L": [30, 34], "B": "L * 0.145", "D": "B * 0.45", "mastH": "L * 0.42"}, {"planks": {"pick": ["planks", "planks-tarred"]}, "wood": "pine", "cloth": {"pick": ["canvas", "sail-striped"]}}, [
    *galley_parts(oars_n=25, masts=2, banks=2, sail_l=0.66),
    {"id": "forecastle", "use": "items/components/castle", "params": {"w": "B * 0.7", "d": "L * 0.06", "h": 1.3, "rail": 0.9, "crenels": 1, "posts": 1}, "at": ["L * 0.88", "D * 0.9", 0]},
    {"id": "siphon", "type": "rod", "material": "bronze", "from": ["L * 0.92", "D * 0.9 + 0.6", 0], "to": ["L * 0.99", "D * 0.9 + 0.75", 0], "r0": 0.14, "r1": 0.09},
    {"id": "xylokastron", "use": "items/components/castle", "params": {"w": "B * 0.6", "d": "L * 0.07", "h": 2.6, "rail": 1.0, "crenels": 1, "posts": 1}, "at": ["L * 0.67", "D * 0.9", 0, 180, 0, 0]},
    {"id": "tent", "use": "items/components/awning", "params": {"w": "B * 0.8", "d": "L * 0.12", "h": 2.2}, "materials": {"cloth": "sail-striped"}, "at": ["L * 0.04", "D * 0.9", 0]},
    {"id": "shields", "use": "items/components/shield-row", "params": {"n": 10, "from": "L * 0.25", "to": "L * 0.75", "y": "D * 1.05", "z": "B * 0.52", "w": 0.8}},
])

SHIPS["kadirga"] = ship("Kadırga", "1450-1800", "the Ottoman Empire", "the Ottoman war galley of Preveze and Lepanto: long and low on twenty-five oars a side, three great guns over the spur, a lateen main and foremast, the stern's pavilion (köşk) under a red canopy, gilded, with its three lanterns on the poop. (About 40-46 m by 5.5-6 m, from the arsenal's records of a standard kadırga; the flagship baştarda was larger)",
    {"L": [40, 46], "B": "L * 0.13", "D": "B * 0.42", "mastH": "L * 0.42"}, {"planks": "planks", "wood": "pine", "cloth": {"pick": ["canvas", "sail-striped"]}, "trim": "gilt", "red": "lacquer-red"}, [
    *galley_parts(oars_n=25, masts=2, banks=1, sail_l=0.72),
    {"id": "bow guns", "use": "items/components/cannon", "params": {"l": 2.8, "bore": 0.14}, "materials": {"metal": "bronze"}, "at": [["L * 0.9", "D * 0.9", 0], ["L * 0.9", "D * 0.9", -1.1], ["L * 0.9", "D * 0.9", 1.1]]},
    {"id": "kosk", "use": "items/components/cabin", "params": {"w": "B * 0.85", "d": "L * 0.1", "h": 2.05, "roof": "flat", "windows": 2, "door": 1}, "materials": {"wood": "red", "roofm": "trim"}, "at": ["L * 0.03", "D * 0.9", 0]},
    {"id": "canopy", "use": "items/components/awning", "params": {"w": "B * 0.95", "d": "L * 0.14", "h": 2.6}, "materials": {"cloth": "red"}, "at": ["L * 0.02", "D * 0.9", 0]},
    {"id": "lantern post", "type": "rod", "material": "trim", "from": [0, 0, 0], "to": [0, 2.2, 0], "r": 0.05, "at": [["L * 0.01", "D * 1.3", 0], ["L * 0.02", "D * 1.3", "B * 0.3"], ["L * 0.02", "D * 1.3", "-B * 0.3"]]},
    {"id": "lantern", "type": "lathe", "material": "trim", "profile": [[0.15, 0], [0.3, 0.2], [0.3, 0.75], [0.12, 1.0], [0, 1.15]], "at": [["L * 0.01", "D * 1.3 + 2.2", 0], ["L * 0.02", "D * 1.3 + 2.2", "B * 0.3"], ["L * 0.02", "D * 1.3 + 2.2", "-B * 0.3"]]},
    {"id": "gilt band", "type": "box", "material": "trim", "size": ["L * 0.8", 0.14, 0.04], "at": ["L * 0.5", "D * 0.9", "B * 0.5"], "mirror": "z"},
])

SHIPS["hulk"] = ship("Hulk", "1300-1550", "the Hanseatic north, England, the Low Countries", "the hulk (holk) that took over the Hansa's trade from the cog: a banana-shaped hull without stem or sternpost, its planks running up into the ends, very full and deep, a castle over the stern and a forecastle jutting over the bow, a main square sail with a topsail, a small foremast and a lateen mizzen (the later fifteenth century's rig). (About 28-34 m by 9-10 m, estimated from the seals of New Shoreham and Danzig and the town views; the Utrecht ship of the type is smaller)",
    {"L": [28, 34], "B": "L * 0.3", "D": "B * 0.58", "mastH": "L * 0.72"}, {"planks": {"pick": ["planks", "planks-tarred"]}, "wood": "pine"}, [
    hull("L", "B", "D", fullness=0.6, tumblehome=0.1, plan=[[0, 0.12], [0.12, 0.65], [0.35, 1], [0.65, 1], [0.88, 0.65], [1, 0.1]],
         keel=[[0, "D * 0.95"], [0.12, "D * 0.25"], [0.3, 0], [0.7, 0], [0.88, "D * 0.25"], [1, "D * 1.0"]],
         sheer=[[0, "D * 1.5"], [0.12, "D * 1.15"], [0.5, "D"], [0.88, "D * 1.15"], [1, "D * 1.55"]],
         deck=[{"y": "D * 0.86", "from": 0.06, "to": 0.94}], rail=0.1,
         houses=[house(0.01, 0.27, "D * 0.86", "D * 0.55", 1.1, crenels=1, least=[[0, 0.5], [0.5, 0.75]], windows=2),
                 house(0.84, 1.03, "D * 0.86", "D * 0.72", crenels=1, least=[[0, 0.7], [0.6, 0.56], [1, 0.34]])]),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.2", "w": "B * 0.09", "tiller": "L * 0.1"}, "at": ["L * 0.005", "D * 1.15", 0, 0, 0, -12]},
    mast("L * 0.5", "D * 0.86", "mastH", r=0.32, top="topmast", topH=0.35),
    square("L * 0.5", "D * 0.86 + mastH * 0.86", "L * 0.55", "mastH * 0.55", belly="L * 0.06"),
    square("L * 0.5", "D * 0.86 + mastH * 1.28", "L * 0.24", "mastH * 0.22", belly="L * 0.02"),
    mast("L * 0.84", "D * 1.35", "mastH * 0.45", r=0.18),
    square("L * 0.84", "D * 1.35 + mastH * 0.42", "L * 0.26", "mastH * 0.3", belly="L * 0.03"),
    *lateen_rig("L * 0.16", "D * 1.34", "mastH * 0.45", "L * 0.36", r=0.16, drop=0.5),
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.25", "r": 0.2, "steeve": 30}, "at": ["L * 0.97", "D * 1.45", 0]},
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.45"}, "at": ["L * 0.88", "D * 1.05", "B * 0.48"]},
    stay(["L * 0.5", "D * 0.86 + mastH", 0], ["L * 0.97", "D * 1.5", 0]), stay(["L * 0.5", "D * 0.86 + mastH * 1.3", 0], ["L * 1.15", "D * 1.5 + L * 0.1", 0]),
])

SHIPS["treasure-ship"] = ship("Treasure ship", "1400-1500", "Ming China", "a baochuan of Zheng He's fleets (1405-1433): a great flat-bottomed junk with a broad transom bow and a towering stern of two storeys of cabins, the rudder hung deep in its well, six masts with battened red-brown sails -- the foremost raked over the bow, the after ones stepped off the centre line -- painted eyes at the bow, a gallery round the stern. (Sized as the 2000-liao ships the Longjiang shipyard's rudderposts suggest and the Nanjing reconstruction follows, about 60 m by 14 m; the chronicles' 125 m is doubted)",
    {"L": [55, 64], "B": "L * 0.23", "D": "B * 0.48", "mastH": "L * 0.55"}, {"planks": "planks", "wood": "pine", "cloth": "sail-red", "trim": "lacquer-red", "gilt": "gilt", "white": "#e0dccc", "dark": "#1e1a16"}, [
    hull("L", "B", "D", fullness=0.82, plan=[[0, 0.62], [0.1, 0.86], [0.4, 1], [0.75, 0.95], [0.95, 0.68], [1, 0.55]],
         keel=[[0, "D * 0.55"], [0.15, 0], [0.82, 0], [1, "D * 0.45"]], sheer=[[0, "D * 1.9"], [0.15, "D * 1.3"], [0.4, "D"], [0.8, "D * 1.02"], [1, "D * 1.3"]],
         deck=[{"y": "D * 0.9", "from": 0.02, "to": 0.99}], rail=0.12,
         houses=[house(0, 0.22, "D * 0.9", "D * 0.55", 0.8, windows=4, side=4, material="trim")]),
    {"id": "wale", "type": "box", "material": "trim", "size": ["L * 0.9", 0.3, 0.06], "at": ["L * 0.5", "D * 0.72", "B * 0.5"], "mirror": "z"},
    {"id": "bulwark", "type": "box", "material": "trim", "size": ["L * 0.6", 0.9, 0.08], "at": ["L * 0.57", "D * 1.0 + 0.45", "B * 0.49"], "mirror": "z"},
    {"id": "upper cabin", "use": "items/components/cabin", "params": {"w": "B * 0.48", "d": "L * 0.12", "h": "D * 0.45", "roof": "pitched", "windows": 3, "door": 1}, "materials": {"wood": "trim", "roofm": "planks-tarred"}, "at": ["L * 0.03", "D * 1.47", 0]},
    {"id": "stern gallery", "type": "box", "material": "wood", "size": ["L * 0.03", 0.12, "B * 0.95"], "at": ["L * 0.005", "D * 1.47", 0]},
    {"id": "transom bow", "type": "box", "material": "trim", "size": [0.12, "D * 0.6", "B * 0.5"], "at": ["L * 0.999", "D * 1.0", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.7", "w": "B * 0.18", "tiller": "L * 0.12", "thick": 0.16}, "at": ["L * 0.005", "D * 1.5", 0]},
    {"id": "eye", "type": "box", "material": "white", "size": [1.3, 0.8, 0.06], "round": 0.25, "at": ["L * 0.955", "D * 1.0", "B * 0.3"], "mirror": "z"},
    {"id": "pupil", "type": "box", "material": "dark", "size": [0.55, 0.55, 0.08], "round": 0.2, "at": ["L * 0.958", "D * 1.0", "B * 0.3"], "mirror": "z"},
    mast("L * 0.55", "D * 0.9", "mastH", r=0.55),
    {"id": "main sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.24", "h": "mastH * 0.82", "battens": 9, "set": "set"}, "at": ["L * 0.55", "D * 0.9 + mastH * 0.94", 0]},
    mast("L * 0.72", "D * 0.9", "mastH * 0.85", r=0.45),
    {"id": "fore main sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.2", "h": "mastH * 0.7", "battens": 8, "set": "set"}, "at": ["L * 0.72", "D * 0.9 + mastH * 0.8", 0]},
    {"id": "foremast", "use": "items/components/mast", "params": {"h": "mastH * 0.6", "r": 0.35}, "at": ["L * 0.9", "D * 0.9", 0, 0, 0, -10]},
    {"id": "fore sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.14", "h": "mastH * 0.48", "battens": 6, "set": "set"}, "at": ["L * 0.9 + mastH * 0.09", "D * 0.9 + mastH * 0.56", 0, 0, 0, -10]},
    {"id": "mizzen mast", "use": "items/components/mast", "params": {"h": "mastH * 0.7", "r": 0.38}, "at": ["L * 0.36", "D * 0.9", "B * 0.12"]},
    {"id": "mizzen sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.16", "h": "mastH * 0.56", "battens": 7, "set": "set"}, "at": ["L * 0.36", "D * 0.9 + mastH * 0.66", "B * 0.12"]},
    {"id": "after mast", "use": "items/components/mast", "params": {"h": "mastH * 0.5 + D * 0.55", "r": 0.3}, "at": ["L * 0.25", "D * 0.9", "-B * 0.14"]},   # (stepped on the deck: it stood in the air at the cabins' roof height, past their end)
    {"id": "after sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.11", "h": "mastH * 0.4", "battens": 5, "set": "set"}, "at": ["L * 0.25", "D * 1.45 + mastH * 0.47", "-B * 0.14"]},
    {"id": "jigger mast", "use": "items/components/mast", "params": {"h": "mastH * 0.36", "r": 0.24}, "at": ["L * 0.08", "D * 1.9", 0]},
    {"id": "jigger sail", "use": "items/components/junk-sail", "params": {"w": "L * 0.08", "h": "mastH * 0.28", "battens": 4, "set": "set"}, "at": ["L * 0.08", "D * 1.9 + mastH * 0.34", 0]},
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.5"}, "at": ["L * 0.93", "D * 1.1", "B * 0.4"], "mirror": "z"},
])

BEZAISEN_PLAN = [[0, 0.62], [0.12, 0.92], [0.45, 1], [0.75, 0.85], [0.93, 0.4], [1, 0.04]]
SHIPS["bezaisen"] = ship("Bezaisen", "1650-1870", "Edo Japan", "the sengoku-bune of the Edo coastal trade (the higaki and taru-kaisen of the Osaka-Edo run, the kitamae-bune of the Sea of Japan): a slab-sided, flat-bottomed hull with a long raked stem, an open transom stern carrying a huge rudder, the cargo walled in amidships by removable side boards, one great square sail of cotton strips on a single mast. (A 1000-koku ship about 29 m overall and 7.5 m in the beam, from the Naniwa-maru reconstruction (Osaka Maritime Museum); the sail about 18 x 20 m)",
    {"L": [24, 30], "B": "L * 0.26", "D": "B * 0.42", "mastH": "L * 0.8"}, {"planks": "planks-pine", "deck": "deck", "wood": "pine", "cloth": "sail-cotton", "dark": "planks-tarred", "copper": "#7a5a3a"}, [
    hull("L", "B", "D", fullness=0.85, plan=BEZAISEN_PLAN,
         keel=[[0, "D * 0.6"], [0.12, "D * 0.05"], [0.2, 0], [0.7, 0], [0.88, "D * 0.35"], [1, "D * 1.2"]],
         sheer=[[0, "D * 1.85"], [0.12, "D * 1.3"], [0.45, "D"], [0.8, "D * 1.08"], [1, "D * 1.9"]],
         deck=[{"y": "D * 0.88", "from": 0.03, "to": 0.95}], rail=0.1),
    {"id": "stem", "type": "box", "material": "dark", "size": ["L * 0.12", 0.35, 0.3], "at": ["L * 1.0", "D * 1.8", 0, 0, 0, 18]},
    {"id": "kakoi", "type": "box", "material": "planks", "size": ["L * 0.5", 1.3, 0.08], "at": ["L * 0.47", "D * 1.0 + 0.65", "B * 0.48"], "mirror": "z"},
    {"id": "kakoi post", "type": "rod", "material": "wood", "from": [0, 0, 0], "to": [0, 1.4, 0], "r": 0.06, "at": beside(BEZAISEN_PLAN, [0.22, 0.3, 0.38, 0.47, 0.55, 0.63, 0.7], "D * 1.0", -0.02), "mirror": "z"},
    {"id": "transom", "type": "box", "material": "dark", "size": [0.15, "D * 1.0", "B * 0.62"], "at": ["L * 0.005", "D * 1.35", 0]},
    {"id": "stern house", "use": "items/components/cabin", "params": {"w": "B * 0.6", "d": "L * 0.1", "h": 2.05, "roof": "pitched", "windows": 1, "door": 1}, "materials": {"wood": "planks-pine", "roofm": "dark"}, "at": ["L * 0.04", "D * 0.88", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 2.0", "w": "B * 0.3", "tiller": "L * 0.12", "thick": 0.14}, "at": ["L * 0.0", "D * 1.6", 0]},
    mast("L * 0.52", "D * 0.88", "mastH", r=0.32),
    square("L * 0.52", "D * 0.88 + mastH * 0.95", "L * 0.6", "mastH * 0.78", belly="L * 0.04", foot=1.0),
    {"id": "boom", "use": "items/components/yard", "params": {"l": "L * 0.6", "r": 0.08}, "when": {"set": "full"}, "at": ["L * 0.52", "D * 0.88 + mastH * 0.16", 0, 90, 0, 0]},
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.6"}, "materials": {"wood": "dark"}, "at": ["L * 0.9", "D * 1.3", "B * 0.35"], "mirror": "z"},
    stay(["L * 0.52", "D * 0.88 + mastH", 0], ["L * 0.99", "D * 1.9", 0], r=0.04), stay(["L * 0.52", "D * 0.88 + mastH", 0], ["L * 0.02", "D * 1.85", 0], r=0.03),
])

ATAKE_HATCH = ["L * 0.7", "L * 0.7 + 2.3", 0.5]   # (x from, to, half its breadth: the way up from the oars to the fighting deck)


def round_opening(sid, material, x, y, z, size, hole):
    """a board `size` [along x, along y or z, thick] about (x, y, z), left open over `hole` [x0, x1, half its breadth]: a deck round a hatch"""
    (l, w, t), (x0, x1, half) = size, hole; a, b = f"{x} - {l} / 2", f"{x} + {l} / 2"
    piece = lambda n, p, q, d, zz, **kw: {"id": f"{sid} {n}", "type": "box", "material": material, "size": [f"({q}) - ({p})", t, d], "at": [f"(({p}) + ({q})) / 2", y, zz], **kw}
    return [piece("aft", a, x0, w, z), piece("fore", x1, b, w, z), piece("beside", x0, x1, f"({w}) / 2 - {half}", f"({w}) / 4 + {half} / 2", mirror="z")]


SHIPS["atakebune"] = ship("Atakebune", "1550-1640", "Sengoku and early Edo Japan", "the warship of the warring states and of the Korean war: a broad flat hull carrying a fortress -- a box of planked shields (tatebita) the length of the ship, black-beamed, pierced by two rows of loopholes for the arquebuses and bows and by the ports the oars run out through, a gate in each side; its roof a fighting deck behind a loopholed parapet, and on it the yagura, a castle keep of three white-walled storeys under dark tiled eaves with gilt finials; one square sail of matting on a mast that can be lowered, banners along the parapet. (About 30-45 m: the Atake-maru of 1635 was about 47 m, most were smaller -- estimated from the screens and the Kaiyō records)",
    {"L": [30, 42], "B": "L * 0.3", "D": "B * 0.32", "mastH": "L * 0.42", "wallH": 2.6}, {"planks": "planks-tarred", "deck": "deck", "wood": "planks-tarred", "wall": "planks", "cloth": "matting", "white": "#e2dccb", "roofm": "#34383c", "dark": "#141210", "beam": "#1e1a16", "gilt": "gilt"}, [
    hull("L", "B", "D", fullness=0.8, plan=[[0, 0.6], [0.1, 0.9], [0.4, 1], [0.75, 0.9], [0.93, 0.45], [1, 0.12]],
         keel=[[0, "D * 0.5"], [0.12, 0], [0.8, 0], [1, "D * 0.7"]], sheer=[[0, "D * 1.35"], [0.4, "D"], [1, "D * 1.5"]],
         deck=[{"y": "D * 0.92", "from": 0.02, "to": 0.97}], rail=0.08),
    # THE SHIELD BOX (tatebita): the length of the ship, a little outboard of the hull
    {"id": "box side", "type": "box", "material": "wall", "size": ["L * 0.44 - 0.7", "wallH", 0.14], "at": [["L * 0.28 - 0.35", "D + wallH / 2", "B * 0.5 + 0.12"], ["L * 0.72 + 0.35", "D + wallH / 2", "B * 0.5 + 0.12"]], "mirror": "z"},
    {"id": "over the gate", "type": "box", "material": "wall", "size": [1.4, "wallH - 1.95", 0.14], "at": ["L * 0.5", "D + wallH / 2 + 0.975", "B * 0.5 + 0.12"], "mirror": "z"},
    {"id": "box end", "type": "box", "material": "wall", "size": [0.14, "wallH", "B + 0.38"], "at": ["L * 0.94", "D + wallH / 2", 0]},
    # (the stern's: with a way out to the steering oar)
    {"id": "stern end", "type": "box", "material": "wall", "size": [0.14, "wallH", "B / 2 - 0.26"], "at": ["L * 0.06", "D + wallH / 2", "B / 4 + 0.32"], "mirror": "z"},
    {"id": "over the stern door", "type": "box", "material": "wall", "size": [0.14, "wallH - 1.9", 0.9], "at": ["L * 0.06", "D + wallH / 2 + 0.95", 0]},
    {"id": "box sill", "type": "box", "material": "beam", "size": ["L * 0.44 - 0.55", 0.3, 0.2], "at": [["L * 0.28 - 0.425", "D + 0.12", "B * 0.5 + 0.16"], ["L * 0.72 + 0.425", "D + 0.12", "B * 0.5 + 0.16"]], "mirror": "z"},
    *round_opening("box cap", "beam", "L * 0.5", "D + wallH", 0, ["(L * 0.88 + 0.3)", "(B + 0.56)", 0.24], ATAKE_HATCH),
    {"id": "box posts", "type": "box", "material": "beam", "size": [0.16, "wallH", 0.06], "along": {"n": 15, "from": ["L * 0.07", "D + wallH / 2", "B * 0.5 + 0.21"], "to": ["L * 0.93", "D + wallH / 2", "B * 0.5 + 0.21"]}, "mirror": "z"},
    {"id": "loopholes", "type": "box", "material": "dark", "size": [0.2, 0.26, 0.04], "along": {"n": 26, "from": ["L * 0.09", "D + wallH * 0.72", "B * 0.5 + 0.2"], "to": ["L * 0.91", "D + wallH * 0.72", "B * 0.5 + 0.2"]}, "mirror": "z"},
    {"id": "oar ports aft", "type": "box", "material": "dark", "size": [0.3, 0.3, 0.04], "along": {"n": 13, "from": ["L * 0.12", "D + 0.5", "B * 0.5 + 0.2"], "to": ["L * 0.44", "D + 0.5", "B * 0.5 + 0.2"]}, "mirror": "z"},
    {"id": "oar ports fore", "type": "box", "material": "dark", "size": [0.3, 0.3, 0.04], "along": {"n": 13, "from": ["L * 0.56", "D + 0.5", "B * 0.5 + 0.2"], "to": ["L * 0.88", "D + 0.5", "B * 0.5 + 0.2"]}, "mirror": "z"},
    {"id": "gate", "type": "box", "material": "dark", "size": [0.7, 1.9, 0.05], "at": [["L * 0.5 - 1.1", "D + 0.95", "B * 0.5 - 0.03"], ["L * 0.5 + 1.1", "D + 0.95", "B * 0.5 - 0.03"]], "mirror": "z"},   # (its leaves slid back within)
    {"id": "gate posts", "type": "box", "material": "beam", "size": [0.18, "wallH", 0.1], "at": [["L * 0.5 - 0.8", "D + wallH / 2", "B * 0.5 + 0.22"], ["L * 0.5 + 0.8", "D + wallH / 2", "B * 0.5 + 0.22"]], "mirror": "z"},
    {"id": "oars aft", "use": "items/components/oars", "params": {"n": 13, "from": "L * 0.12", "to": "L * 0.44", "y": "D + 0.5", "z": "B * 0.5 + 0.2", "l": "L * 0.17", "dip": 26, "reach": 0.25}},
    {"id": "oars fore", "use": "items/components/oars", "params": {"n": 13, "from": "L * 0.56", "to": "L * 0.88", "y": "D + 0.5", "z": "B * 0.5 + 0.2", "l": "L * 0.17", "dip": 26, "reach": 0.25}},
    # THE FIGHTING DECK on the box's roof, behind a loopholed parapet
    *round_opening("roof deck", "deck", "L * 0.5", "D + wallH + 0.16", 0, ["(L * 0.88)", "(B + 0.3)", 0.1], ATAKE_HATCH),
    {"id": "ladder", "use": "items/components/ladder", "params": {"h": "D * 0.08 + wallH + 0.21"}, "at": ["L * 0.7 + 2.3", "D * 0.92", 0]},
    {"id": "parapet", "type": "box", "material": "wall", "size": ["L * 0.88", 0.9, 0.1], "at": ["L * 0.5", "D + wallH + 0.66", "B * 0.5 + 0.1"], "mirror": "z"},
    {"id": "parapet end", "type": "box", "material": "wall", "size": [0.1, 0.9, "B + 0.3"], "at": [["L * 0.065", "D + wallH + 0.66", 0], ["L * 0.935", "D + wallH + 0.66", 0]]},
    {"id": "parapet cap", "type": "box", "material": "beam", "size": ["L * 0.88", 0.1, 0.16], "at": ["L * 0.5", "D + wallH + 1.14", "B * 0.5 + 0.1"], "mirror": "z"},
    {"id": "parapet loopholes", "type": "box", "material": "dark", "size": [0.18, 0.2, 0.04], "along": {"n": 20, "from": ["L * 0.1", "D + wallH + 0.72", "B * 0.5 + 0.16"], "to": ["L * 0.9", "D + wallH + 0.72", "B * 0.5 + 0.16"]}, "mirror": "z"},
    # THE YAGURA: a keep of three storeys, white walls over black boards, each under tiled eaves
    {"id": "yagura 1", "use": "items/components/cabin", "params": {"w": "B * 0.66", "d": "L * 0.28", "h": 2.5, "roof": "flat", "windows": 5}, "materials": {"wood": "white", "roofm": "roofm", "glass": "dark"}, "at": ["L * 0.12", "D + wallH + 0.21", 0]},
    {"id": "yagura 1 boards", "type": "box", "material": "beam", "size": ["L * 0.28 + 0.06", 1.0, "B * 0.66 + 0.06"], "at": ["L * 0.26", "D + wallH + 0.71", 0]},
    {"id": "eaves 1", "type": "plate", "material": "roofm", "thick": "L * 0.28 + 1.4", "at": ["L * 0.26", "D + wallH + 2.71", 0, 90, 0, 0], "outline": [["-B * 0.33 - 0.9", 0], ["B * 0.33 + 0.9", 0], ["B * 0.24", 0.75], ["-B * 0.24", 0.75]]},
    {"id": "yagura 2", "use": "items/components/cabin", "params": {"w": "B * 0.46", "d": "L * 0.18", "h": 2.1, "roof": "flat", "windows": 3}, "materials": {"wood": "white", "roofm": "roofm", "glass": "dark"}, "at": ["L * 0.17", "D + wallH + 3.4", 0]},
    {"id": "yagura 2 boards", "type": "box", "material": "beam", "size": ["L * 0.18 + 0.06", 0.8, "B * 0.46 + 0.06"], "at": ["L * 0.26", "D + wallH + 3.8", 0]},
    {"id": "eaves 2", "type": "plate", "material": "roofm", "thick": "L * 0.18 + 1.2", "at": ["L * 0.26", "D + wallH + 5.5", 0, 90, 0, 0], "outline": [["-B * 0.23 - 0.8", 0], ["B * 0.23 + 0.8", 0], ["B * 0.15", 0.65], ["-B * 0.15", 0.65]]},
    {"id": "yagura 3", "use": "items/components/cabin", "params": {"w": "B * 0.3", "d": "L * 0.11", "h": 1.8, "roof": "pitched", "windows": 2}, "materials": {"wood": "white", "roofm": "roofm", "glass": "dark"}, "at": ["L * 0.205", "D + wallH + 6.1", 0]},
    {"id": "finial", "type": "box", "material": "gilt", "size": [0.35, 0.55, 0.18], "at": [["L * 0.205 - 0.1", "D + wallH + 7.9 + B * 0.105 + 0.2", 0], ["L * 0.315 + 0.1", "D + wallH + 7.9 + B * 0.105 + 0.2", 0]]},
    # THE RIG: one square sail of matting
    mast("L * 0.62", "D + wallH + 0.21", "mastH", r=0.3),
    square("L * 0.62", "D + wallH + 0.21 + mastH * 0.95", "L * 0.36", "mastH * 0.66", belly="L * 0.03", foot=1.0),
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 2.0", "w": "B * 0.2", "tiller": 0, "thick": 0.14}, "at": ["L * 0.0", "D * 1.3", 0]},
    {"id": "banner pole", "type": "rod", "material": "beam", "from": [0, 0, 0], "to": [0, 4.2, 0], "r": 0.04, "at": [["L * 0.5", "D + wallH + 1.2", "B * 0.5"], ["L * 0.7", "D + wallH + 1.2", "B * 0.5"], ["L * 0.85", "D + wallH + 1.2", "B * 0.5"], ["L * 0.5", "D + wallH + 1.2", "-B * 0.5"], ["L * 0.7", "D + wallH + 1.2", "-B * 0.5"], ["L * 0.85", "D + wallH + 1.2", "-B * 0.5"]]},
    {"id": "banner", "type": "box", "material": "white", "size": [0.6, 2.6, 0.03], "at": [["L * 0.5 - 0.32", "D + wallH + 4.0", "B * 0.5"], ["L * 0.7 - 0.32", "D + wallH + 4.0", "B * 0.5"], ["L * 0.85 - 0.32", "D + wallH + 4.0", "B * 0.5"], ["L * 0.5 - 0.32", "D + wallH + 4.0", "-B * 0.5"], ["L * 0.7 - 0.32", "D + wallH + 4.0", "-B * 0.5"], ["L * 0.85 - 0.32", "D + wallH + 4.0", "-B * 0.5"]]},
])

# the turtle's shell: half an arch in five planks a side, [out, up, breadth, pitch] in shares of the beam (half-breadth 0.53, rise 0.2)
SHELL = [(0.53 * math.cos(a), 0.2 * math.sin(a)) for a in (math.pi / 2 * k / 5 for k in range(6))]
SLATS = [(round((z0 + z1) / 2, 4), round((y0 + y1) / 2, 4), round(math.hypot(z1 - z0, y1 - y0), 4), round(math.degrees(math.atan2(y1 - y0, z0 - z1)), 2)) for (z0, y0), (z1, y1) in zip(SHELL, SHELL[1:])]
def turtle_head(x=0, y=0, z=0, *turn):
    """a place in the frame of the turtle ship's dragon's head, at the end of its neck"""
    return [f"L * 0.94 + 2.0 + {x}", f"D + wallH * 1.3 + {y}", z, *turn]


SHIPS["turtle-ship"] = ship("Turtle ship", "1592-1800", "Joseon Korea", "the geobukseon, the ram of Admiral Yi Sun-sin's fleet against the invasion of 1592: a flat-bottomed oared warship of pine, its whole deck shut in by heavy plank walls and roofed over like a turtle's back with a shell of planks set with iron spikes, so that nobody could board it; eleven guns a side, more in the bow and stern, a dragon's head at the prow that fired a gun or breathed sulphur smoke, the turtle's tail behind, ten great sculls a side, two masts that let down into the slot along the ridge. Row it into the enemy's line and fire all round. (Length and beam after the measures in Yi's collected works of 1795: about 35 m over all, 10 m broad; whether the shell was plated with iron is disputed: here it is of planks, or dark plates, by the seed)",
    {"L": [27, 30], "B": "L * 0.31", "D": "B * 0.3", "mastH": "L * 0.42", "wallH": 2.5}, {"planks": "planks", "deck": "deck", "wood": "planks", "wall": "planks", "cloth": "matting", "shell": {"pick": ["planks-tarred", "gunmetal"]}, "dark": "#141210", "beam": "planks-tarred", "iron": "iron", "bronze": "bronze", "green": "#2f6a55", "red": "#a8382c", "white": "ivory", "gold": "gilt"}, [
    hull("L", "B", "D", fullness=0.92, plan=[[0, 0.62], [0.1, 0.84], [0.35, 1], [0.7, 0.97], [0.9, 0.76], [1, 0.58]],
         keel=[[0, "D * 0.62"], [0.14, 0], [0.82, 0], [1, "D * 0.66"]], sheer=[[0, "D * 1.15"], [0.25, "D"], [0.8, "D"], [1, "D * 1.15"]],
         deck=[{"y": "D * 0.9", "from": 0.055, "to": 0.93}], rail=0.08),
    # THE WALLS: heavy planks the length of the ship, a little outboard of the hull; a gate in each side
    {"id": "wall side", "type": "box", "material": "wall", "size": ["L * 0.44 - 0.7", "wallH", 0.16], "at": [["L * 0.28 - 0.35", "D + wallH / 2", "B * 0.5 + 0.08"], ["L * 0.72 + 0.35", "D + wallH / 2", "B * 0.5 + 0.08"]], "mirror": "z"},
    {"id": "over the gate", "type": "box", "material": "wall", "size": [1.4, "wallH - 1.95", 0.16], "at": ["L * 0.5", "D + wallH / 2 + 0.975", "B * 0.5 + 0.08"], "mirror": "z"},
    {"id": "gate posts", "type": "box", "material": "beam", "size": [0.18, "wallH", 0.1], "at": [["L * 0.5 - 0.8", "D + wallH / 2", "B * 0.5 + 0.2"], ["L * 0.5 + 0.8", "D + wallH / 2", "B * 0.5 + 0.2"]], "mirror": "z"},
    {"id": "wall end", "type": "box", "material": "wall", "size": [0.16, "wallH", "B + 0.32"], "at": [["L * 0.06", "D + wallH / 2", 0], ["L * 0.94", "D + wallH / 2", 0]]},
    {"id": "sill", "type": "box", "material": "beam", "size": ["L * 0.44 - 0.55", 0.28, 0.2], "at": [["L * 0.28 - 0.425", "D + 0.1", "B * 0.5 + 0.14"], ["L * 0.72 + 0.425", "D + 0.1", "B * 0.5 + 0.14"]], "mirror": "z"},
    {"id": "sill ends", "type": "box", "material": "beam", "size": [0.3, 0.28, "B + 0.5"], "at": [["L * 0.06", "D + 0.1", 0], ["L * 0.94", "D + 0.1", 0]]},
    {"id": "posts", "type": "box", "material": "beam", "size": [0.16, "wallH", 0.06], "along": {"n": 12, "from": ["L * 0.07", "D + wallH / 2", "B * 0.5 + 0.185"], "to": ["L * 0.93", "D + wallH / 2", "B * 0.5 + 0.185"]}, "mirror": "z"},
    {"id": "eave", "type": "box", "material": "beam", "size": ["L * 0.9", 0.22, 0.26], "at": ["L * 0.5", "D + wallH", "B * 0.5 + 0.12"], "mirror": "z"},
    # the guns, between the posts: a dark port and the bronze muzzle run out; two in the bow, one in the stern
    *[q for end, x0 in (("aft", 0.11), ("fore", 0.578)) for q in (
        {"id": f"gun ports {end}", "type": "box", "material": "dark", "size": [0.42, 0.42, 0.05], "along": {"n": 5, "from": [f"L * {x0}", "D + wallH * 0.6", "B * 0.5 + 0.15"], "to": [f"L * {round(x0 + 0.313, 4)}", "D + wallH * 0.6", "B * 0.5 + 0.15"]}, "mirror": "z"},
        {"id": f"guns {end}", "type": "lathe", "material": "bronze", "profile": [[0.1, 0], [0.1, 0.5], [0.13, 0.52], [0.13, 0.62], [0.06, 0.62], [0.05, 0.4]], "sides": 10, "along": {"n": 5, "from": [f"L * {x0}", "D + wallH * 0.6", "B * 0.5 - 0.1"], "to": [f"L * {round(x0 + 0.313, 4)}", "D + wallH * 0.6", "B * 0.5 - 0.1"]}, "at": [0, 0, 0, 0, 90, 0], "mirror": "z"})],
    {"id": "bow ports", "type": "box", "material": "dark", "size": [0.05, 0.42, 0.42], "at": ["L * 0.94 + 0.08", "D + wallH * 0.55", "B * 0.3"], "mirror": "z"},
    {"id": "bow guns", "type": "lathe", "material": "bronze", "profile": [[0.1, 0], [0.1, 0.5], [0.13, 0.52], [0.13, 0.62], [0.06, 0.62], [0.05, 0.4]], "sides": 10, "at": ["L * 0.94 - 0.2", "D + wallH * 0.55", "B * 0.3", 0, 0, -90], "mirror": "z"},
    # THE SHELL: its planks along the ship, the ridge with the slot the masts let down into, the spikes; the gables
    *[{"id": f"shell {k}", "type": "box", "material": "shell", "size": ["L * 0.9", 0.1, f"B * {w} + 0.03"], "at": ["L * 0.5", f"D + wallH + B * {y}", f"B * {z}", 0, a, 0], "mirror": "z"} for k, (z, y, w, a) in enumerate(SLATS)],
    {"id": "ridge", "type": "box", "material": "beam", "size": ["L * 0.9 + 0.1", 0.12, 0.3], "at": ["L * 0.5", "D + wallH + B * 0.2 + 0.07", 0]},
    *[{"id": f"spikes {k}", "type": "lathe", "material": "iron", "profile": [[0.03, 0], [0, 0.34]], "sides": 4, "along": {"n": 17 - k % 2, "from": [f"L * {0.08 + 0.02 * (k % 2)}", f"D + wallH + B * {y} + 0.04", f"B * {z}"], "to": [f"L * {0.92 - 0.02 * (k % 2)}", f"D + wallH + B * {y} + 0.04", f"B * {z}"]}, "at": [0, 0, 0, 0, a, 0], "mirror": "z"} for k, (z, y, w, a) in enumerate(SLATS)],
    {"id": "gable", "type": "plate", "material": "wall", "thick": 0.12, "at": [["L * 0.06", "D + wallH", 0, 90, 0, 0], ["L * 0.94", "D + wallH", 0, 90, 0, 0]], "outline": [[f"B * {round(s * z, 4)}", f"B * {round(y, 4)}"] for s, pts in ((1, SHELL), (-1, SHELL[-2::-1])) for z, y in pts]},
    # THE DRAGON'S HEAD at the prow on its thick neck, the smoke's mouth open; the demon's mask under it on the stem; the tail
    {"id": "neck", "type": "sweep", "material": "green", "path": [["L * 0.94", "D + wallH * 0.64", 0], ["L * 0.94 + 0.9", "D + wallH * 0.72", 0], ["L * 0.94 + 1.5", "D + wallH * 1.05", 0], ["L * 0.94 + 2.0", "D + wallH * 1.3", 0]], "radii": [0.5, 0.46, 0.4, 0.38], "sides": 10},
    {"id": "dragon skull", "type": "loft", "material": "green", "round": 0.14, "seg": 2, "stations": [[-0.5, 0.3, -0.25, 0.42], [0, 0.4, -0.12, 0.55], [0.35, 0.36, 0, 0.46], [0.75, 0.27, 0.06, 0.34], [1.15, 0.26, 0.08, 0.36], [1.25, 0.16, 0.12, 0.3]], "at": turtle_head()},
    {"id": "dragon jaw", "type": "loft", "material": "green", "round": 0.06, "seg": 2, "stations": [[-0.2, 0.28, -0.3, -0.06], [0.4, 0.26, -0.2, -0.08], [1.0, 0.2, -0.14, -0.04], [1.1, 0.1, -0.1, -0.05]], "at": turtle_head(0, -0.02, 0, 0, 0, -10)},
    {"id": "dragon mouth", "type": "box", "material": "red", "size": [1.15, 0.2, 0.34], "at": turtle_head(0.4, -0.04)},
    {"id": "dragon teeth", "type": "lathe", "material": "white", "profile": [[0.045, 0], [0, -0.15]], "sides": 5, "at": [turtle_head(x, 0.09, s * 0.21) for x in (0.5, 0.7, 0.9, 1.1) for s in (-1, 1)]},
    {"id": "dragon eyes", "type": "sphere", "material": "white", "r": 0.13, "at": [turtle_head(0.22, 0.42, s * 0.31) for s in (-1, 1)]},
    {"id": "dragon pupils", "type": "sphere", "material": "dark", "r": 0.07, "at": [turtle_head(0.28, 0.43, s * 0.4) for s in (-1, 1)]},
    {"id": "dragon brows", "type": "box", "material": "gold", "size": [0.42, 0.08, 0.14], "at": [turtle_head(0.2, 0.56, s * 0.33, 0, 0, 14) for s in (-1, 1)]},
    {"id": "dragon nostrils", "type": "sphere", "material": "gold", "r": 0.1, "at": [turtle_head(1.15, 0.36, s * 0.13) for s in (-1, 1)]},
    {"id": "dragon horns", "type": "lathe", "material": "gold", "profile": [[0.08, 0], [0.065, 0.4], [0, 0.95]], "sides": 7, "at": [turtle_head(-0.05, 0.48, s * 0.2, 0, s * 14, 52) for s in (-1, 1)]},
    {"id": "dragon ears", "type": "lathe", "material": "green", "profile": [[0.1, 0], [0.13, 0.15], [0, 0.42]], "sides": 6, "at": [turtle_head(-0.25, 0.25, s * 0.34, 0, s * 62, 30) for s in (-1, 1)]},
    {"id": "dragon mane", "type": "plate", "material": "red", "thick": 0.07, "outline": [[0.05, 0.5], [-0.35, 0.75], [-0.4, 0.45], [-0.85, 0.5], [-0.75, 0.15], [-1.1, 0], [-0.8, -0.2], [-0.95, -0.5], [-0.45, -0.3]], "at": turtle_head()},
    {"id": "dragon beard", "type": "lathe", "material": "red", "profile": [[0.1, 0], [0.07, -0.25], [0, -0.55]], "sides": 7, "at": turtle_head(0.75, -0.3)},
    {"id": "tail", "type": "sweep", "material": "green", "path": [["L * 0.06", "D + wallH * 0.7", 0], ["L * 0.06 - 0.9", "D + wallH * 0.66", 0], ["L * 0.06 - 1.7", "D + wallH * 0.85", 0], ["L * 0.06 - 2.1", "D + wallH * 1.15", 0]], "radii": [0.34, 0.26, 0.16, 0.05], "sides": 8},
    {"id": "stem board", "type": "box", "material": "wall", "size": [0.16, "D * 0.75", "B * 0.5"], "at": ["L * 1.0 - 0.02", "D * 0.95", 0, 0, 0, -14]},
    {"id": "mask", "type": "sphere", "material": "red", "r": 0.42, "stretch": [0.35, 1, 1], "at": ["L * 1.0 + 0.1", "D * 1.0", 0]},
    {"id": "mask eyes", "type": "sphere", "material": "white", "r": 0.1, "at": ["L * 1.0 + 0.23", "D * 1.0 + 0.13", 0.17], "mirror": "z"},
    {"id": "mask teeth", "type": "box", "material": "white", "size": [0.06, 0.1, 0.4], "at": ["L * 1.0 + 0.23", "D * 1.0 - 0.17", 0]},
    # THE SCULLS through the gap under the sill, and the rig
    {"id": "oars aft", "use": "items/components/oars", "params": {"n": 5, "from": "L * 0.14", "to": "L * 0.43", "y": "D + 0.42", "z": "B * 0.5 + 0.18", "l": "L * 0.26", "dip": 28, "reach": 0.28, "lay": 0.955}},
    {"id": "oars fore", "use": "items/components/oars", "params": {"n": 5, "from": "L * 0.57", "to": "L * 0.86", "y": "D + 0.42", "z": "B * 0.5 + 0.18", "l": "L * 0.26", "dip": 28, "reach": 0.28, "lay": 0.955}},
    *[{"id": f"oar ports {end}", "type": "box", "material": "dark", "size": [0.34, 0.3, 0.12], "along": {"n": 5, "from": [f"L * {a}", "D + 0.42", "B * 0.5 + 0.18"], "to": [f"L * {b}", "D + 0.42", "B * 0.5 + 0.18"]}, "mirror": "z"} for end, a, b in (("aft", 0.14, 0.43), ("fore", 0.57, 0.86))],
    mast("L * 0.36", "D * 0.9", "mastH + wallH", r=0.24), mast("L * 0.68", "D * 0.9", "mastH * 0.9 + wallH", r=0.22),
    {"id": "sail main", "use": "items/components/junk-sail", "params": {"w": "L * 0.27", "h": "mastH * 0.58", "battens": 7, "set": "set"}, "at": ["L * 0.36", "D * 0.9 + wallH + mastH * 0.95", 0]},
    {"id": "sail fore", "use": "items/components/junk-sail", "params": {"w": "L * 0.23", "h": "mastH * 0.5", "battens": 6, "set": "set"}, "at": ["L * 0.68", "D * 0.9 + wallH + mastH * 0.86", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.7", "w": "B * 0.17", "tiller": 0, "thick": 0.14}, "at": ["L * 0.0", "D * 1.05", 0]},
])

SHIPS["maya-canoe"] = ship("Maya trading canoe", "-500-1550", "the Maya coasts: Yucatán, Belize, Honduras", "the great dugout of the Maya sea trade that Columbus's men met off Honduras in 1502 -- 'as long as a galley and eight feet wide', two dozen paddlers, a palm-thatched shelter amidships over the cargo of cotton cloth, cacao, copper and pottery, the women and children under it; its ends rising square and flat as the Tikal graffiti and the Altun Ha bones draw them. (Its breadth sourced from Ferdinand Columbus's account, about 2.4 m; the length estimated, 14-18 m)",
    {"L": [14, 18], "B": [2.2, 2.5], "D": "B * 0.4"}, {"planks": "planks", "wood": "oak", "cloth": "thatch", "paint": "#2e5f6e", "red": "#8e3a26"}, [
    hull("L", "B", "D", fullness=0.55, stations=24, sides=6, plan=[[0, 0.35], [0.1, 0.75], [0.35, 1], [0.65, 1], [0.9, 0.75], [1, 0.35]],
         keel=[[0, "D * 0.9"], [0.12, "D * 0.1"], [0.25, 0], [0.75, 0], [0.88, "D * 0.1"], [1, "D * 0.9"]], sheer=[[0, "D * 1.55"], [0.1, "D * 1.15"], [0.5, "D"], [0.9, "D * 1.15"], [1, "D * 1.55"]],
         rail=0.06, deck=[{"y": "D * 0.15", "from": 0.3, "to": 0.7}], thwarts={"n": 6, "y": "D * 0.7", "w": 0.22, "from": 0.18, "to": 0.82}),
    {"id": "end platform", "type": "box", "material": "planks", "size": ["L * 0.08", 0.14, "B * 0.62"], "at": [["L * 0.985", "D * 1.55", 0], ["L * 0.015", "D * 1.55", 0]]},
    {"id": "band", "type": "box", "material": "red", "size": ["L * 0.7", 0.14, 0.03], "at": ["L * 0.5", "D * 0.8", "B * 0.5"], "mirror": "z"},
    {"id": "shelter", "use": "items/components/awning", "params": {"w": "B * 0.8", "d": "L * 0.2", "h": 1.5}, "at": ["L * 0.4", "D * 0.2", 0]},
    {"id": "jars", "use": "items/tools/storage-jar", "at": [["L * 0.44", "D * 0.15", -0.4], ["L * 0.47", "D * 0.15", 0.35], ["L * 0.53", "D * 0.15", -0.3], ["L * 0.56", "D * 0.15", 0.4]]},
    {"id": "paddles", "use": "items/components/oars", "params": {"n": 10, "from": "L * 0.18", "to": "L * 0.82", "y": "D * 1.0", "z": "B * 0.5", "l": 1.6, "dip": 50, "reach": 0.1}},
    {"id": "steering paddle", "use": "items/components/oar", "params": {"l": 2.6, "r": 0.04, "bladeW": 0.22}, "at": ["L * 0.06", "D * 1.6", 0.3, 0, 0, -130]},
])

SHIPS["koch"] = ship("Koch", "1400-1800", "the Russian north: the Pomors of the White Sea, Mangazeya, Siberia's rivers", "the Pomor koch: a stout single-decked ship with a rounded 'nutshell' hull sheathed with an ice belt of planks at the waterline so the ice squeezes it up instead of crushing it, one mast with a square sail of hide or canvas (a small foremast often), a stern rudder, a deckhouse aft. (About 18-24 m by 5-8 m, sourced from the Mangazeya finds and the Arctic expeditions' descriptions)",
    {"L": [18, 24], "B": "L * 0.3", "D": "B * 0.5", "mastH": "L * 0.65"}, {"planks": {"pick": ["planks-grey", "planks-tarred"]}, "wood": "pine", "cloth": {"pick": ["canvas", "hide"]}}, [
    hull("L", "B", "D", fullness=0.38, tumblehome=0.18, plan=[[0, 0.15], [0.12, 0.65], [0.4, 1], [0.65, 1], [0.88, 0.6], [1, 0.04]],
         keel=[[0, "D * 0.3"], [0.1, 0], [0.88, 0], [1, "D * 0.45"]], sheer=[[0, "D * 1.2"], [0.5, "D"], [1, "D * 1.25"]],
         deck=[{"y": "D * 0.86", "from": 0.03, "to": 0.97}], rail=0.08, keelBeam=[0.28, 0.3], postRise="D * 0.1"),
    {"id": "ice belt", "type": "box", "material": "wood", "size": ["L * 0.46", "D * 0.22", 0.1], "at": ["L * 0.52", "D * 0.55", "B * 0.5"], "mirror": "z"},   # (z on the side: hug() lays it along the hull)
    {"id": "deckhouse", "use": "items/components/cabin", "params": {"w": "B * 0.5", "d": "L * 0.13", "h": 2.05, "roof": "pitched", "windows": 1, "door": 1}, "materials": {"wood": "planks", "roofm": "planks-tarred"}, "at": ["L * 0.05", "D * 0.86", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 1.05", "w": "B * 0.1", "tiller": "L * 0.12"}, "at": [0, "D * 1.0", 0]},
    mast("L * 0.5", "D * 0.86", "mastH", r=0.24),
    square("L * 0.5", "D * 0.86 + mastH * 0.92", "L * 0.5", "mastH * 0.62", belly="L * 0.06"),
    mast("L * 0.86", "D * 0.86", "mastH * 0.45", r=0.14),
    square("L * 0.86", "D * 0.86 + mastH * 0.42", "L * 0.2", "mastH * 0.28", belly="L * 0.02"),
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.5"}, "at": ["L * 0.9", "D * 1.05", "B * 0.45"]},
    stay(["L * 0.5", "D * 0.86 + mastH", 0], ["L * 0.97", "D * 1.3", 0]), stay(["L * 0.5", "D * 0.86 + mastH", 0], ["L * 0.03", "D * 1.25", 0]),
])

FIT.update({
    "punt-ship":     dict(wl=0.55, hold=[0.3, 0.7], hatch=None, floor=0.88, plank=0.45, helm=0.1, bow=0.92, stern=0.08, shrouds=0),
    "gaulos":        dict(wl=0.6, hold=[0.4, 0.6], hatch=None, floor=0.3, plank=0.5, helm=0.12, bow=0.92, stern=0.08, shrouds=3),
    "dromon":        dict(wl=0.5, hold=[0.4], hatch=[0.3, 0.04], floor=0.2, plank=0.45, helm=0.08, bow=0.92, stern=0.05, shrouds=2),
    "kadirga":       dict(wl=0.5, hold=[0.4], hatch=[0.3, 0.04], floor=0.2, plank=0.45, helm=0.12, bow=0.92, stern=0.05, shrouds=2),
    "hulk":          dict(wl=0.6, hold=[0.38, 0.64], hatch=[0.32, 0.07], floor=0.15, plank=0.5, helm=0.2, bow=0.82, stern=0.08, shrouds=5),
    "treasure-ship": dict(wl=0.6, hold=[0.42, 0.62, 0.8], hatch=[0.3, 0.05], floor=0.15, plank=0.48, helm=0.1, bow=0.96, stern=0.24, shrouds=0),
    "bezaisen":      dict(wl=0.55, hold=[0.4, 0.6], hatch=[0.45, 0.08], floor=0.15, plank=0.48, helm=0.08, bow=0.9, stern=0.16, shrouds=0),
    "atakebune":     dict(wl=0.55, hold=[0.7], hatch=None, floor=0.2, plank=0.5, helm=0.08, bow=0.96, stern=0.03, shrouds=0, deck="D + wallH + 0.21",
                          plankY="D", plankZ="B * 0.5 + 0.24", plankDeck="D * 0.92"),   # (at the gates in the shield box)
    "turtle-ship":   dict(wl=0.5, hold=[0.3], hatch=None, floor=0.2, plank=0.5, helm=0.09, bow=0.96, stern=0.03, shrouds=0,
                          plankY="D", plankZ="B * 0.5 + 0.2", plankDeck="D * 0.9"),   # (at the gates in the walls, as the atakebune's)
    "maya-canoe":    dict(wl=0.45, hold=[0.45, 0.55], hatch=None, floor=0.2, plank=0.5, helm=0.07, bow=0.96, stern=0.04, shrouds=0),
    "koch":          dict(wl=0.58, hold=[0.38, 0.66], hatch=[0.35, 0.08], floor=0.15, plank=0.5, helm=0.12, bow=0.9, stern=0.06, shrouds=3),
})


# ---- THE LAST OF SAIL, AND A RACING BOAT (2027-01-01) ----------------------------------------------------------------
def tier(x, base, yards):
    """a mast's square sails from the course up, each [yard's height over `base`, its breadth in L, its depth], in mastH"""
    return [square(x, f"{base} + mastH * {y}", f"L * {w}", f"mastH * {h}", belly=f"L * {round(w * 0.09, 4)}", foot=foot) for y, w, h, foot in yards]


def clipper_mast(x, base, k, r):
    """a clipper's mast: lower mast and topmast, the topgallant and royal mast in one pole above; five sails on it, `k` its size"""
    at = [[0.8, 0.36, 0.6, 0.9], [1.04, 0.31, 0.23, 1.06], [1.34, 0.29, 0.29, 1.03], [1.62, 0.225, 0.26, 1.2], [1.85, 0.17, 0.21, 1.22]]
    return [mast(x, base, f"mastH * {k}", r=r, top="topmast", topH=0.55),
            {"id": f"pole {x}", "type": "rod", "material": "wood", "from": [x, f"{base} + mastH * {round(1.46 * k, 4)}", 0], "to": [x, f"{base} + mastH * {round(2.02 * k, 4)}", 0], "r0": round(r * 0.34, 3), "r1": round(r * 0.18, 3)},
            *tier(x, base, [[round(y * k, 4), round(w * k, 4), round(h * k, 4), f] for y, w, h, f in at])]


CLIPPER_LINES = dict(fullness=0.34, tumblehome=0.05, plan=[[0, 0.42], [0.07, 0.72], [0.22, 0.95], [0.45, 1], [0.62, 0.96], [0.8, 0.66], [0.92, 0.27], [1, 0.03]], keel=[[0, "D * 0.5"], [0.05, "D * 0.12"], [0.1, 0], [0.9, 0], [0.96, "D * 0.12"], [1, "D * 0.62"]])
SHIPS["clipper"] = ship("Clipper", "1845-1890", "Britain, North America; the China, Australia and California trades", "the clipper of the tea and wool races -- the Cutty Sark of 1869: a hull six times as long as broad, hollow and sharp at the bow, 65 m of it, black with a gold line over its coppered bottom; three tall masts with five square sails each, three headsails and the spanker, 3000 m2 of canvas and 17 knots in a good wind; white deckhouses, the boats on top of them, the wheel aft",
    {"L": [58, 66], "B": "L * 0.17", "D": "B * 0.66", "mastH": "L * 0.315"}, {"planks": "paint-black", "wood": "pine", "trim": "gilt", "copper": "#a9684a", "white": "paint-white", "house": "paint-white", "metal": "iron", "brass": "brass", "teak": "walnut"}, [
    hull("L", "B", "D", **CLIPPER_LINES, sheer=[[0, "D * 1.07"], [0.25, "D * 1.01"], [0.5, "D"], [0.8, "D * 1.05"], [1, "D * 1.16"]],
         deck=[{"y": "D * 0.87", "from": 0.02, "to": 0.97}], rail=0.1, keelBeam=[0.35, 0.3],
         houses=[house(0, 0.14, "D * 0.87", "D * 0.2", 0.9, least=[[0, 0.46], [0.5, 0.74]], windows=3, side=3), house(0.86, 0.96, "D * 0.87", "D * 0.24", 0.9)]),
    # (the copper: a second hull of the same lines, a hair wider, up to the waterline)
    {"id": "copper", "type": "hull", "material": "copper", "length": "L + 0.08", "beam": "B * 1.005", "depth": "D * 0.78", **CLIPPER_LINES, "sheer": [[0, "D * 0.78"], [1, "D * 0.78"]], "at": [-0.04, 0, 0]},
    {"id": "gold line", "type": "box", "material": "trim", "size": ["L * 0.94", 0.1, 0.04], "at": ["L * 0.5", "D * 0.93", "B * 0.49"], "mirror": "z"},
    {"id": "figurehead", "use": "items/components/figurehead", "params": {"style": "scroll", "s": "D * 0.2"}, "at": ["L * 0.995", "D * 0.94", 0]},
    {"id": "rudder", "use": "items/components/rudder", "params": {"h": "D * 0.9", "w": "B * 0.1", "tiller": 0}, "at": [0, "D * 0.9", 0]},
    # (on deck: the crew's house and the after house, white, two boats on the first, the galley's pipe; the wheel in its stand)
    {"id": "fore house", "use": "items/components/cabin", "params": {"w": "B * 0.42", "d": "L * 0.12", "h": 2.1, "windows": 4}, "materials": {"wood": "house", "roofm": "teak"}, "at": ["L * 0.625", "D * 0.87", 0]},
    {"id": "after house", "use": "items/components/cabin", "params": {"w": "B * 0.36", "d": "L * 0.07", "h": 2.1, "windows": 2}, "materials": {"wood": "house", "roofm": "teak"}, "at": ["L * 0.385", "D * 0.87", 0]},
    {"id": "boat", "type": "loft", "material": "white", "stations": [[-3.4, 0.06, 0.1, 0.5], [-2.2, 0.75, 0, 0.72, 0.3], [0, 0.95, 0, 0.8, 0.35], [2.2, 0.75, 0, 0.72, 0.3], [3.4, 0.06, 0.1, 0.5]], "round": [0.03, 0.3], "seg": 3, "at": ["L * 0.685", "D * 0.87 + 2.34", "B * 0.105"], "mirror": "z"},
    {"id": "boat chocks", "type": "box", "material": "wood", "size": [0.16, 0.2, "B * 0.4"], "at": [["L * 0.685 - 1.8", "D * 0.87 + 2.28", 0], ["L * 0.685 + 1.8", "D * 0.87 + 2.28", 0]]},
    {"id": "galley pipe", "type": "rod", "material": "metal", "from": ["L * 0.64", "D * 0.87 + 2.1", "B * 0.1"], "to": ["L * 0.64", "D * 0.87 + 3.3", "B * 0.1"], "r": 0.1},
    {"id": "wheel box", "type": "box", "material": "teak", "size": [0.9, 0.9, 0.6], "at": ["L * 0.168", "D * 0.87 + 0.45", 0]},
    {"id": "wheel rim", "type": "ring", "material": "teak", "r": 0.62, "tube": 0.035, "at": ["L * 0.168 + 0.56", "D * 0.87 + 0.95", 0, 90, 0, 0]},
    {"id": "wheel spoke", "type": "rod", "material": "teak", "from": [0, -0.82, 0], "to": [0, 0.82, 0], "r": 0.022, "at": [["L * 0.168 + 0.56", "D * 0.87 + 0.95", 0, 0, a, 0] for a in (0, 45, 90, 135)]},
    {"id": "wheel shaft", "type": "rod", "material": "brass", "from": ["L * 0.168 + 0.3", "D * 0.87 + 0.95", 0], "to": ["L * 0.168 + 0.64", "D * 0.87 + 0.95", 0], "r": 0.07},
    {"id": "wheel post", "type": "box", "material": "teak", "size": [0.12, 1.0, 0.2], "at": ["L * 0.168 + 0.4", "D * 0.87 + 0.5", 0]},
    {"id": "capstan", "type": "lathe", "material": "metal", "profile": [[0.42, 0], [0.3, 0.15], [0.24, 0.6], [0.4, 0.8], [0.4, 0.95], [0, 1.0]], "at": ["L * 0.8", "D * 0.87", 0], "sides": 14},
    # (the rig: fore, main and mizzen)
    *clipper_mast("L * 0.76", "D * 0.87", 0.96, 0.36), *clipper_mast("L * 0.5", "D * 0.87", 1, 0.38), *clipper_mast("L * 0.235", "D * 0.87", 0.84, 0.3),
    {"id": "spanker gaff", "type": "rod", "material": "wood", "from": ["L * 0.2335", "D * 0.87 + mastH * 0.66", 0], "to": ["L * 0.075", "D * 0.87 + mastH * 0.86", 0], "r": 0.1},
    {"id": "spanker boom", "type": "rod", "material": "wood", "from": ["L * 0.2335", "D * 0.87 + mastH * 0.2", 0], "to": ["-L * 0.01", "D * 0.87 + mastH * 0.25", 0], "r": 0.12},
    {"id": "spanker", "type": "sail", "material": "cloth", "belly": "L * 0.015", "at": ["L * 0.23", "D * 0.87 + mastH * 0.65", 0], "corners": [[0, 0], ["-L * 0.15", "mastH * 0.2"], ["-L * 0.225", "-mastH * 0.39"], [0, "-mastH * 0.44"]]},
    {"id": "bowsprit", "use": "items/components/bowsprit", "params": {"l": "L * 0.27", "r": 0.3, "steeve": 17}, "at": ["L * 0.96", "D * 1.12", 0]},
    headsail(["L * 0.76", "D * 0.87 + mastH * 1.55"], on_bowsprit(1.2, 0.96, "D * 1.12", 17)[:2], "L * 0.13", sid="flying jib"),
    headsail(["L * 0.76", "D * 0.87 + mastH * 1.3"], on_bowsprit(1.12, 0.96, "D * 1.12", 17)[:2], "L * 0.12", sid="jib"),
    headsail(["L * 0.76", "D * 0.87 + mastH * 0.95"], on_bowsprit(1.03, 0.96, "D * 1.12", 17)[:2], "L * 0.1", sid="fore staysail"),
    stay(["L * 0.76", "D * 0.87 + mastH * 1.9", 0], on_bowsprit(1.215, 0.96, "D * 1.12", 17)), stay(["L * 0.5", "D * 0.87 + mastH * 1.5", 0], ["L * 0.76", "D * 0.87 + mastH * 0.9", 0]), stay(["L * 0.5", "D * 0.87 + mastH * 0.95", 0], ["L * 0.755", "D * 0.9", 0]),
    stay(["L * 0.235", "D * 0.87 + mastH * 1.25", 0], ["L * 0.5", "D * 0.87 + mastH * 0.9", 0]), stay(["L * 0.235", "D * 0.87 + mastH * 0.8", 0], ["L * 0.495", "D * 0.9", 0]),
    {"id": "anchor", "use": "items/components/anchor", "params": {"h": "D * 0.42"}, "at": ["L * 0.9", "D * 1.02", "B * 0.4"], "mirror": "z"},
])

SHIPS["dragon-boat"] = ship("Dragon boat", "600-2030", "South China, South-East Asia", "the boat of the fifth month's races: 12.5 m long and hardly more than a metre wide, ten thwarts for twenty paddlers side by side, the drum and its beater's seat at the bow, the steerer standing at the stern with a long oar; a carved and painted dragon's head with horns and beard set on the stem, its tail on the stern, its scales along the sides",
    {"L": [11.8, 12.8], "B": "L * 0.093", "D": "B * 0.46"}, {"planks": {"pick": ["paint-red", "paint-green", "paint-yellow", "paint-blue"]}, "wood": "pine", "head": {"pick": ["paint-red", "paint-green", "paint-yellow"]}, "horn": "gilt", "white": "paint-white", "black": "paint-black", "scale": "gilt", "beard": "paint-red", "skin": "leather", "drum": "paint-red"}, [
    hull("L", "B", "D", fullness=0.6, stations=30, sides=6, plan=[[0, 0.2], [0.08, 0.6], [0.25, 0.94], [0.5, 1], [0.75, 0.94], [0.92, 0.6], [1, 0.2]],
         keel=[[0, "D * 0.75"], [0.08, "D * 0.25"], [0.2, 0], [0.8, 0], [0.92, "D * 0.25"], [1, "D * 0.75"]], sheer=[[0, "D * 1.45"], [0.1, "D * 1.12"], [0.5, "D"], [0.9, "D * 1.12"], [1, "D * 1.45"]],
         rail=0.03, thwarts={"n": 10, "y": "D * 0.72", "w": 0.2, "from": 0.17, "to": 0.79}),
    {"id": "scales", "type": "box", "material": "scale", "size": ["L * 0.84", 0.05, 0.012], "at": ["L * 0.5", "D * 0.86", "B * 0.49"], "mirror": "z"},
    {"id": "scales low", "type": "box", "material": "white", "size": ["L * 0.8", 0.03, 0.012], "at": ["L * 0.5", "D * 0.74", "B * 0.48"], "mirror": "z"},
    # (the head: neck, skull and snout, the jaw open, horns, eyes, teeth, beard, a mane down the neck)
    {"id": "neck", "type": "sweep", "material": "head", "path": [["L - 0.35", "D * 1.1", 0], ["L", "D * 1.5", 0], ["L + 0.2", "D * 1.5 + 0.32", 0], ["L + 0.3", "D * 1.5 + 0.55", 0]], "radii": [0.09, 0.13, 0.13, 0.15], "sides": 12},
    {"id": "skull", "type": "loft", "material": "head", "stations": [[-0.16, 0.1, -0.08, 0.14], [0.05, 0.17, -0.1, 0.2], [0.26, 0.13, 0.0, 0.16], [0.5, 0.12, 0.04, 0.17], [0.6, 0.09, 0.07, 0.19]], "round": 0.06, "seg": 3, "at": ["L + 0.3", "D * 1.5 + 0.62", 0]},
    {"id": "jaw", "type": "loft", "material": "head", "stations": [[0, 0.11, -0.07, 0.0], [0.3, 0.09, -0.06, 0.0], [0.44, 0.05, -0.04, 0.0]], "round": 0.02, "seg": 2, "at": ["L + 0.34", "D * 1.5 + 0.58", 0, 0, 0, -14]},
    {"id": "tongue", "type": "box", "material": "beard", "size": [0.3, 0.015, 0.08], "at": ["L + 0.55", "D * 1.5 + 0.57", 0, 0, 0, -6]},
    {"id": "fang", "type": "rod", "material": "white", "from": ["L + 0.84", "D * 1.5 + 0.69", 0.07], "to": ["L + 0.86", "D * 1.5 + 0.6", 0.07], "r0": 0.016, "r1": 0.003, "mirror": "z"},
    {"id": "teeth", "type": "box", "material": "white", "size": [0.03, 0.045, 0.015], "along": {"n": 5, "from": ["L + 0.57", "D * 1.5 + 0.645", 0.1], "to": ["L + 0.78", "D * 1.5 + 0.66", 0.09]}, "mirror": "z"},
    {"id": "eye", "type": "sphere", "material": "white", "r": 0.05, "at": ["L + 0.44", "D * 1.5 + 0.79", 0.12], "mirror": "z"}, {"id": "pupil", "type": "sphere", "material": "black", "r": 0.024, "at": ["L + 0.47", "D * 1.5 + 0.795", 0.155], "mirror": "z"},
    {"id": "nostril", "type": "sphere", "material": "horn", "r": 0.035, "at": ["L + 0.87", "D * 1.5 + 0.81", 0.05], "mirror": "z"},
    {"id": "horn", "type": "sweep", "material": "horn", "path": [["L + 0.27", "D * 1.5 + 0.78", 0.09], ["L + 0.14", "D * 1.5 + 0.95", 0.15], ["L - 0.04", "D * 1.5 + 1.02", 0.17], ["L - 0.13", "D * 1.5 + 1.1", 0.14]], "radii": [0.035, 0.028, 0.018, 0.006], "sides": 8, "mirror": "z"},
    {"id": "beard", "type": "sweep", "material": "beard", "path": [["L + 0.62", "D * 1.5 + 0.49", 0.03], ["L + 0.64", "D * 1.5 + 0.34", 0.04], ["L + 0.56", "D * 1.5 + 0.2", 0.03]], "radii": [0.035, 0.025, 0.005], "sides": 7, "mirror": "z"},
    {"id": "whisker", "type": "sweep", "material": "horn", "path": [["L + 0.84", "D * 1.5 + 0.74", 0.08], ["L + 0.98", "D * 1.5 + 0.7", 0.2], ["L + 0.94", "D * 1.5 + 0.56", 0.3]], "r": 0.008, "sides": 5, "mirror": "z"},
    {"id": "mane", "type": "plate", "material": "beard", "thick": 0.03, "outline": [["L - 0.3", "D * 1.1 + 0.07"], ["L - 0.32", "D * 1.1 + 0.3"], ["L - 0.14", "D * 1.5 + 0.18"], ["L - 0.16", "D * 1.5 + 0.42"], ["L + 0.03", "D * 1.5 + 0.38"], ["L - 0.0", "D * 1.5 + 0.66"], ["L + 0.16", "D * 1.5 + 0.62"], ["L + 0.2", "D * 1.5 + 0.4"], ["L + 0.05", "D * 1.5 + 0.1"], ["L - 0.1", "D * 1.35"]]},
    {"id": "tail", "type": "sweep", "material": "head", "path": [[0.25, "D * 1.12", 0], [-0.05, "D * 1.5", 0], [-0.25, "D * 1.5 + 0.4", 0], [-0.1, "D * 1.5 + 0.75", 0], [-0.25, "D * 1.5 + 1.0", 0]], "radii": [0.08, 0.09, 0.065, 0.045, 0.012], "sides": 10},
    {"id": "tail fin", "type": "plate", "material": "beard", "thick": 0.025, "outline": [[-0.16, "D * 1.5 + 0.55"], [-0.42, "D * 1.5 + 0.72"], [-0.3, "D * 1.5 + 0.8"], [-0.46, "D * 1.5 + 1.02"], [-0.27, "D * 1.5 + 0.98"], [-0.24, "D * 1.5 + 1.16"], [-0.12, "D * 1.5 + 0.92"], [-0.08, "D * 1.5 + 0.72"]]},
    # (the drum on its stand and the beater's seat; the paddles laid by the thwarts; the steering oar on its pin)
    {"id": "drum stand", "type": "box", "material": "wood", "size": [0.3, 0.06, "B * 0.72"], "at": ["L * 0.86", "D * 0.72", 0]},
    {"id": "drum", "type": "lathe", "material": "drum", "profile": [[0.19, 0], [0.235, 0.12], [0.235, 0.26], [0.19, 0.38]], "at": ["L * 0.86", "D * 0.72 + 0.03", 0], "sides": 20, "caps": False},
    {"id": "drum skin", "type": "lathe", "material": "skin", "profile": [[0.195, -0.03], [0.195, 0.005], [0, 0.01]], "at": ["L * 0.86", "D * 0.72 + 0.41", 0], "sides": 20},
    {"id": "drummer's seat", "type": "box", "material": "wood", "size": [0.26, 0.04, 0.4], "at": ["L * 0.91", "D * 1.12 + 0.12", 0]}, {"id": "seat leg", "type": "box", "material": "wood", "size": [0.2, "D * 0.9 + 0.1", 0.04], "at": ["L * 0.91", "D * 0.67 + 0.05", 0.12], "mirror": "z"},
    {"id": "paddle", "use": "items/components/oar", "params": {"l": 1.15, "r": 0.015, "bladeL": 0.45, "bladeW": 0.18, "bladeT": 0.015}, "along": {"n": 10, "from": ["L * 0.15", "D * 0.72 + 0.03", "B * 0.24"], "to": ["L * 0.7", "D * 0.72 + 0.03", "B * 0.24"]}, "mirror": "z"},
    {"id": "oar pin", "type": "box", "material": "wood", "size": [0.08, 0.14, 0.05], "at": ["L * 0.06", "D * 1.22 + 0.05", "B * 0.21"]},
    {"id": "steering oar", "use": "items/components/oar", "params": {"l": 3.0, "r": 0.025, "bladeL": 0.8, "bladeW": 0.2}, "at": ["L * 0.06 + 1.3", "D * 1.22 + 0.68", "B * 0.21 + 0.06", 180, 0, -25]},
])

FIT.update({
    "clipper":       dict(wl=0.78, hold=[0.34, 0.57], hatch=[0.26, 0.05], floor=0.1, plank=0.47, helm=0.185, bow=0.89, stern=0.05, shrouds=6),
    "dragon-boat":   dict(wl=0.5, hold=[0.5], hatch=None, floor=0.12, plank=0.5, helm=0.08, bow=0.94, stern=0.06, shrouds=0),
})

# ---- SHIPS OF THE STORIES, AND THE MANILA GALLEON (2027-01-01) --------------------------------------------------------
SHIPS["argo"] = ship("Argo", "-1300--300", "Greece, the Black Sea", "the ARGO, the ship of Jason and the fifty heroes who rowed for the Golden Fleece: a penteconter, one bank of twenty-five oars a side, long, narrow and open, pine black with pitch below a red wale; the stern curling up and over, Athena's speaking beam of Dodona's oak carved as a woman's head at the stem, painted eyes, shields along the rail, one broad sail",
    {"L": [28, 31], "B": "L * 0.145", "D": "B * 0.44", "mastH": "L * 0.32"}, {"planks": "planks-tarred", "wood": "pine", "wale": "#8e2f24", "face": "oak", "white": "paint-white"}, [
    hull("L", "B", "D", fullness=0.32, plan=[[0, 0.02], [0.12, 0.55], [0.4, 1], [0.7, 0.95], [0.92, 0.4], [1, 0.02]],
         keel=[[0, "D * 0.5"], [0.1, 0], [0.92, 0], [1, "D * 0.35"]], sheer=[[0, "D * 2.2"], [0.06, "D * 1.4"], [0.15, "D * 1.08"], [0.5, "D"], [0.88, "D * 1.1"], [1, "D * 1.75"]],
         deck=[{"y": "D * 0.62", "from": 0.08, "to": 0.92}], rail=0.07, keelBeam=[0.2, 0.26], thwarts={"n": 13, "y": "D * 0.82", "w": 0.22, "from": 0.2, "to": 0.8}),
    {"id": "oars", "use": "items/components/oars", "params": {"n": 25, "from": "L * 0.17", "to": "L * 0.83", "y": "D * 1.0", "z": "B * 0.5", "l": "L * 0.13", "dip": 17, "reach": 0.28}},
    {"id": "shields", "use": "items/components/shield-row", "params": {"n": 14, "from": "L * 0.24", "to": "L * 0.78", "y": "D * 1.12", "z": "B * 0.5"}},
    {"id": "stern curl", "type": "sweep", "material": "wale", "path": [["L * 0.004", "D * 2.1", 0], ["-L * 0.018", "D * 2.9", 0], ["L * 0.01", "D * 3.6", 0], ["L * 0.055", "D * 3.7", 0], ["L * 0.07", "D * 3.3", 0]], "radii": [0.13, 0.12, 0.1, 0.08, 0.04], "seg": 4},
    # (the speaking beam: a woman's head and shoulders on the stem's top, looking ahead)
    {"id": "beam", "type": "sweep", "material": "face", "path": [["L * 0.985", "D * 1.45", 0], ["L * 1.002", "D * 1.8", 0], ["L * 1.006", "D * 1.75 + 0.45", 0]], "radii": [0.16, 0.19, 0.1], "seg": 3},
    {"id": "beam head", "type": "sphere", "material": "face", "r": 0.17, "stretch": [0.95, 1.25, 0.85], "at": ["L * 1.01", "D * 1.75 + 0.6", 0]}, {"id": "beam nose", "type": "box", "material": "face", "size": [0.07, 0.1, 0.045], "at": ["L * 1.01 + 0.17", "D * 1.75 + 0.59", 0]},
    {"id": "beam hair", "type": "sphere", "material": "wood", "r": 0.19, "stretch": [0.9, 1.25, 1.0], "at": ["L * 1.01 - 0.06", "D * 1.75 + 0.63", 0]}, {"id": "beam eye", "type": "sphere", "material": "white", "r": 0.026, "at": ["L * 1.01 + 0.135", "D * 1.75 + 0.64", 0.06], "mirror": "z"},
    mast("L * 0.5", "D * 0.62", "mastH", r=0.14),
    square("L * 0.5", "D * 0.62 + mastH * 0.93", "L * 0.3", "mastH * 0.6", belly="L * 0.035"),
    {"id": "steering", "use": "items/components/steering-oar", "params": {"l": "D * 2.4", "bladeW": 0.4}, "at": ["L * 0.09", "D * 1.3", "B * 0.42", 0, 0, -35], "mirror": "z"},
    {"id": "eye white", "type": "lathe", "material": "white", "at": ["L * 0.9", "D * 0.95", "B * 0.44"], "profile": [[0, 0], [0.26, 0], [0.26, 0.04]], "sides": 14, "mirror": "z", "double": True},
    stay(["L * 0.5", "D * 0.62 + mastH", 0], ["L * 0.97", "D * 1.55", 0]), stay(["L * 0.5", "D * 0.62 + mastH", 0], ["L * 0.05", "D * 1.45", 0]),
])

SHIPS["noahs-ark"] = ship("Noah's Ark", "-3000-2030", "the story of the Flood: Mesopotamia, Ararat; rebuilt in America and the Netherlands", "NOAH'S ARK after Genesis 6: three hundred cubits long, fifty wide and thirty high (about 137 by 23 by 14 m), built of gopher wood and pitched within and without, three decks high, the door set in the side with its ramp let down for the pairs, a window running below the roof; no mast, no oar and no rudder, for it only had to float. The pitched house on the deck is the painters'",
    {"L": 137, "B": "L * 0.168", "D": "B * 0.6"}, {"planks": "planks-tarred", "house": "planks-pine", "roof": "planks-grey", "dark": "#1b1713"}, [
    hull("L", "B", "D", fullness=0.8, plan=[[0, 0.3], [0.06, 0.72], [0.2, 1], [0.8, 1], [0.94, 0.68], [1, 0.1]], keel=[[0, "D * 0.35"], [0.08, 0], [0.9, 0], [1, "D * 0.5"]], sheer=[[0, "D * 1.16"], [0.15, "D * 1.02"], [0.5, "D"], [0.85, "D * 1.04"], [1, "D * 1.3"]],
         deck=[{"y": "D * 0.9", "from": 0.02, "to": 0.98}], rail=0.2, keelBeam=[0.8, 0.7]),
    {"id": "wale", "type": "box", "material": "house", "size": ["L * 0.56", 0.5, 0.3], "along": {"n": 3, "from": ["L * 0.5", "D * 0.52", "B * 0.5"], "to": ["L * 0.5", "D * 0.9", "B * 0.5"]}, "mirror": "z"},
    # (the house: its long wall, the window under the eaves all round, the roof)
    {"id": "house", "type": "box", "material": "house", "size": ["L * 0.62", 4.2, "B * 0.62"], "at": ["L * 0.49", "D * 0.9 + 2.1", 0]},
    {"id": "window", "type": "box", "material": "dark", "size": [1.3, 0.9, "B * 0.62 + 0.06"], "along": {"n": 22, "from": ["L * 0.2", "D * 0.9 + 3.3", 0], "to": ["L * 0.78", "D * 0.9 + 3.3", 0]}},
    {"id": "roof", "type": "loft", "material": "roof", "round": 0.02, "seg": 1, "stations": [["L * 0.165", "B * 0.36", "D * 0.9 + 4.0", "D * 0.9 + 7.4", 0.3], ["L * 0.815", "B * 0.36", "D * 0.9 + 4.0", "D * 0.9 + 7.4", 0.3]]},
    {"id": "ridge", "type": "box", "material": "house", "size": ["L * 0.66", 0.5, 0.7], "at": ["L * 0.49", "D * 0.9 + 7.45", 0]},
    {"id": "gable door", "type": "box", "material": "dark", "size": [0.1, 2.6, 2.0], "at": [["L * 0.18 - 0.02", "D * 0.9 + 1.3", 0], ["L * 0.8 + 0.02", "D * 0.9 + 1.3", 0]]},
    # (the door in the side and the ramp down from it to the ground, cleated for the hooves)
    {"id": "door", "type": "box", "material": "dark", "size": [6, 5.4, 0.5], "at": ["L * 0.56", "D * 0.28 + 2.7", "B * 0.5 - 0.1"]}, {"id": "door frame", "type": "box", "material": "house", "size": [0.5, 5.9, 0.7], "at": [["L * 0.56 - 3.2", "D * 0.28 + 2.75", "B * 0.5"], ["L * 0.56 + 3.2", "D * 0.28 + 2.75", "B * 0.5"]]},
    {"id": "door lintel", "type": "box", "material": "house", "size": [6.9, 0.5, 0.7], "at": ["L * 0.56", "D * 0.28 + 5.7", "B * 0.5"]},
    {"id": "ramp", "type": "sweep", "material": "house", "path": [["L * 0.56", "D * 0.28", "B * 0.5 - 0.3"], ["L * 0.56", 0.15, "B * 0.5 + 13"]], "section": [5.6, 0.3], "up": [0, 1, 0], "seg": 1}, {"id": "ramp cleat", "type": "box", "material": "roof", "size": [5.4, 0.12, 0.2], "along": {"n": 14, "from": ["L * 0.56", "D * 0.28 * 0.93 + 0.17", "B * 0.5 + 0.6"], "to": ["L * 0.56", "D * 0.28 * 0.04 + 0.3", "B * 0.5 + 12.2"]}},
    # (the cradle of logs that holds it upright until the water comes)
    {"id": "shore", "type": "rod", "material": "house", "from": [0, 0, "B * 0.5 + 3"], "to": [0, "D * 0.6", "B * 0.46"], "r": 0.3, "at": [["L * 0.25", 0, 0], ["L * 0.38", 0, 0], ["L * 0.68", 0, 0], ["L * 0.78", 0, 0]], "mirror": "z"},
    {"id": "block", "type": "box", "material": "house", "size": [0.9, 0.5, "B * 0.9"], "along": {"n": 8, "from": ["L * 0.18", 0.02, 0], "to": ["L * 0.82", 0.02, 0]}},
], markers=[{"role": "waterline", "at": ["L * 0.5", "D * 0.5", 0], "data": {"draught": "D * 0.5"}}])

SHIPS["manila-galleon"] = copy.deepcopy(SHIPS["galleon"])
SHIPS["manila-galleon"].update(name="Manila galleon", era="1565-1815", region="the Philippines, Mexico, Spain", _about="the MANILA GALLEON, the yearly ship between Manila and Acapulco that joined Asia to America for two hundred and fifty years: built at Cavite of Philippine hardwoods, broader and deeper than the Atlantic galleons and far more heavily laden -- bales of silk, chests of porcelain and jars lashed on deck above the full hold, silver coming back; the cross of Burgundy at the stern, the lower gun ports half empty to make room for cargo")
SHIPS["manila-galleon"]["params"].update(L=[46, 54], B="L * 0.29")
SHIPS["manila-galleon"]["materials"].update(burgundy="#a82a22", bale="canvas", chest="oak", lashing="hemp", white="paint-white")
next(p for p in SHIPS["manila-galleon"]["parts"] if p["id"] == "guns lower")["params"]["n"] = 6
SHIPS["manila-galleon"]["parts"] += [
    {"id": "bales", "use": "items/tools/bale", "at": [[f"L * {x}", "D * 0.85", f"B * {z}", a, 0, 0] for x, z, a in ((0.44, 0.2, 5), (0.465, 0.24, 90), (0.52, -0.22, 0), (0.545, -0.2, 84), (0.72, 0.2, 10), (0.745, 0.17, 90), (0.73, -0.2, 0))]},
    {"id": "jars", "use": "items/tools/storage-jar", "at": [[f"L * {x}", "D * 0.85", f"B * {z}"] for x, z in ((0.5, 0.24), (0.515, 0.27), (0.53, 0.235), (0.44, -0.24), (0.455, -0.28))]},
    {"id": "china chest", "type": "box", "material": "chest", "size": [1.1, 0.7, 0.7], "round": 0.02, "at": [["L * 0.7", "D * 0.85 + 0.35", "-B * 0.17"], ["L * 0.755", "D * 0.85 + 0.35", "-B * 0.16", 12, 0, 0]]}, {"id": "chest lashing", "type": "box", "material": "lashing", "size": [0.05, 0.73, 0.73], "at": [["L * 0.7 - 0.3", "D * 0.85 + 0.36", "-B * 0.17"], ["L * 0.7 + 0.3", "D * 0.85 + 0.36", "-B * 0.17"]]},
    {"id": "ensign staff", "type": "rod", "material": "wood", "from": ["L * 0.004", "D * 1.63", "B * 0.1"], "to": ["-L * 0.015", "D * 1.63 + 5.2", "B * 0.1"], "r": 0.06},
    {"id": "ensign", "type": "box", "material": "white", "size": [2.9, 1.9, 0.02], "at": ["-L * 0.014 - 1.42", "D * 1.63 + 4.1", "B * 0.1"]},
    {"id": "ensign saltire", "type": "box", "material": "burgundy", "size": [3.1, 0.2, 0.034], "at": [["-L * 0.014 - 1.42", "D * 1.63 + 4.1", "B * 0.1", 0, 0, 30], ["-L * 0.014 - 1.42", "D * 1.63 + 4.1", "B * 0.1", 0, 0, -30]]},
]

FIT.update({
    "argo":           dict(wl=0.55, hold=[0.34], hatch=None, floor=0.62, plank=0.5, helm=0.12, bow=0.92, stern=0.07, shrouds=2),
    "manila-galleon": dict(FIT["galleon"], wl=0.64),
})

# ---- MATERIALS the ships add to the library -----------------------------------------------------------------------
MATERIALS = {
    "planks": {"pattern": "timber/boards", "palette": "oak", "scale": 1.5},
    "planks-pine": {"pattern": "timber/boards", "palette": "pine", "scale": 1.5},
    "planks-grey": {"pattern": "timber/boards", "palette": "oak-grey", "scale": 1.5},
    "planks-tarred": {"pattern": "timber/boards", "palette": ["#2a2018", "#4a3a2a", "#3a2c1e", "#5a4632"], "scale": 1.5},
    "deck": {"pattern": "timber/boards", "palette": "pine", "scale": 1.2},
    "sail-striped": {"pattern": "fabrics/stripes", "palette": "stripe-madder", "scale": 4},
    "sail-tan": {"pattern": "fabrics/linen", "palette": ["#b89a6a", "#a48858", "#c8ac7c", "#8a7048"]},
    "matting": {"pattern": "fabrics/straw", "palette": "straw", "scale": 3},
    "reed": {"pattern": "fabrics/straw", "palette": ["#c9b076", "#a8905a", "#dcc48e", "#8a7444"], "scale": 2},
    "bamboo": {"pattern": "timber/wood", "palette": ["#7a6a3a", "#c8b070", "#a89050", "#d8c890"]},
    "cedar": {"pattern": "timber/bark", "palette": ["#5a3a26", "#a87050", "#8a5a3c", "#c08868"]},
    "hide": {"pattern": "fabrics/leather", "palette": ["#7a5a3a", "#a88060", "#8e6a48", "#c09a78"], "scale": 2},
    "sail-cotton": {"pattern": "fabrics/stripes", "palette": ["#e6dfcc", "#ebe5d3", "#6e665a", "#d8d0bc"], "scale": 12},
    "sail-red": {"pattern": "fabrics/linen", "palette": ["#8a4a30", "#7a3e28", "#9a5838", "#6a3422"]},
    "thatch": {"pattern": "fabrics/straw", "palette": ["#a8935a", "#8e7a46", "#c0a86c", "#6e5c34"], "scale": 4},
}



# ---- THE WORLD'S SHIPS: assets/world/ships.json (2026-11-03) ----------------------------------------------------------
# What a world sails, keyed like assets/world/goods.json (the world's period, else its dress's first style, else
# "default"): per culture its merchant, war and small craft by weight; per ship its kind of work, its drive, its crew,
# its burden and the sizes the game needs to float it (the draught is from the keel to the `waterline` marker).
# type: merchant | war | small; drive: sail | oar | paddle | pole | sail+oar | sail+paddle; crew [min, max] (rowers and
# soldiers counted); cargo tons (an estimate of the burden), holds (its `hold` markers)
WORLD_SHIPS = {
    # name                type        drive          crew          tons
    "dugout":           ("small",    "paddle",      [1, 3],       0.3),
    "reed-boat":        ("small",    "paddle",      [1, 3],       0.3),
    "egyptian-boat":    ("merchant", "sail+oar",    [6, 14],      10),
    "trireme":          ("war",      "sail+oar",    [170, 200],   5),
    "roman-merchant":   ("merchant", "sail",        [10, 20],     150),
    "longship":         ("war",      "sail+oar",    [30, 70],     5),
    "knarr":            ("merchant", "sail+oar",    [6, 12],      25),
    "cog":              ("merchant", "sail",        [8, 20],      100),
    "carrack":          ("merchant", "sail",        [40, 100],    400),
    "caravel":          ("merchant", "sail",        [15, 25],     60),
    "galleon":          ("war",      "sail",        [100, 250],   500),
    "galley":           ("war",      "sail+oar",    [200, 350],   20),
    "dhow":             ("merchant", "sail",        [12, 30],     100),
    "junk":             ("merchant", "sail",        [20, 60],     200),
    "sampan":           ("small",    "oar",         [1, 4],       1),
    "outrigger-canoe":  ("small",    "sail+paddle", [1, 4],       0.3),
    "voyaging-canoe":   ("merchant", "sail+paddle", [12, 30],     5),
    "gondola":          ("small",    "oar",         [1, 2],       0.5),
    "birchbark-canoe":  ("small",    "paddle",      [1, 4],       0.3),
    "kayak":            ("small",    "paddle",      [1, 1],       0.05),
    "umiak":            ("small",    "oar",         [4, 12],      1.5),
    "coracle":          ("small",    "paddle",      [1, 1],       0.1),
    "fishing-boat":     ("small",    "sail+oar",    [2, 6],       2),
    "skiff":            ("small",    "oar",         [1, 3],       0.5),
    "fluyt":            ("merchant", "sail",        [12, 20],     300),
    "xebec":            ("war",      "sail+oar",    [100, 300],   30),
    "felucca":          ("small",    "sail",        [2, 5],       6),
    "ship-of-the-line": ("war",      "sail",        [550, 750],   300),
    "frigate":          ("war",      "sail",        [220, 300],   150),
    "east-indiaman":    ("merchant", "sail",        [100, 150],   800),
    "clipper":          ("merchant", "sail",        [28, 40],     900),
    "punt-ship":        ("merchant", "sail+oar",    [30, 40],     40),
    "gaulos":           ("merchant", "sail",        [6, 15],      150),
    "dromon":           ("war",      "sail+oar",    [150, 230],   15),
    "kadirga":          ("war",      "sail+oar",    [250, 400],   20),
    "hulk":             ("merchant", "sail",        [20, 40],     300),
    "treasure-ship":    ("merchant", "sail",        [300, 600],   1500),
    "bezaisen":         ("merchant", "sail",        [12, 18],     150),
    "atakebune":        ("war",      "sail+oar",    [100, 200],   20),
    "turtle-ship":      ("war",      "sail+oar",    [120, 160],   15),
    "maya-canoe":       ("merchant", "paddle",      [20, 30],     3),
    "koch":             ("merchant", "sail",        [10, 15],     30),
    "argo":             ("war",      "sail+oar",    [50, 54],     5),
    "manila-galleon":   ("merchant", "sail",        [150, 400],   1000),
    # (propgen.py's two, not fitted here: their origin is the waterline's centre, their markers `hold` and `plank`)
    "barge":            ("merchant", "pole",        [2, 4],       30),
    "fisher-boat":      ("small",    "oar",         [1, 3],       0.5),
}

# the steel ones (code/tools/modern/coast.py, steam.py: items/modern/sea/): one size each, their markers their own
MODERN_SHIPS = {
    "coastal-steamer":  ("merchant", "steam", [4, 8],   180),
    "sternwheeler":     ("merchant", "steam", [40, 80], 600),
    "trawler":          ("merchant", "steam", [5, 9],   120),
}

CULTURE_SHIPS = {   # merchant / war / small, [ship, weight]
    "greek":      ([["gaulos", 2], ["roman-merchant", 1]], [["trireme", 1]], [["fishing-boat", 2], ["skiff", 1]]),
    "roman":      ([["roman-merchant", 3], ["gaulos", 1]], [["trireme", 1]], [["fishing-boat", 2], ["skiff", 1]]),
    "egyptian":   ([["punt-ship", 1], ["egyptian-boat", 2]], [["punt-ship", 1]], [["reed-boat", 2], ["dugout", 1]]),
    "chinese":    ([["junk", 3], ["treasure-ship", 1]], [["treasure-ship", 1], ["junk", 1]], [["sampan", 1]]),
    "japanese":   ([["bezaisen", 1]], [["atakebune", 1]], [["sampan", 1], ["fisher-boat", 1]]),
    "indian":     ([["dhow", 1]], [["dhow", 1]], [["fishing-boat", 1], ["outrigger-canoe", 1]]),
    "maya":       ([["maya-canoe", 1]], [["maya-canoe", 1]], [["dugout", 1]]),
    "medieval":   ([["cog", 3], ["hulk", 2], ["knarr", 1], ["carrack", 1]], [["cog", 1], ["longship", 1]], [["fishing-boat", 2], ["skiff", 1]]),
    "byzantine":  ([["roman-merchant", 1]], [["dromon", 1]], [["fishing-boat", 1]]),
    "ottoman":    ([["galleon", 1], ["xebec", 1], ["dhow", 1]], [["kadirga", 2], ["galley", 1]], [["felucca", 1], ["skiff", 1]]),
    "islamic":    ([["dhow", 1]], [["galley", 1], ["dhow", 1]], [["felucca", 1], ["fishing-boat", 1]]),
    "russian":    ([["koch", 1]], [["longship", 1]], [["dugout", 1], ["skiff", 1]]),
    "industrial": ([["coastal-steamer", 3], ["clipper", 1], ["east-indiaman", 1], ["fluyt", 1], ["sternwheeler", 1]], [["ship-of-the-line", 1], ["frigate", 2]], [["fishing-boat", 2], ["skiff", 1]]),
    "modern":     ([["trawler", 3], ["coastal-steamer", 1]], [], [["fishing-boat", 1], ["skiff", 1]]),
    "default":    ([["cog", 1], ["fluyt", 1]], [["frigate", 1]], [["fishing-boat", 2], ["skiff", 1]]),
}


def resolve(params):
    """the ship's sizes at their middle: ranges at their mean, picks at their first, expressions evaluated in order"""
    env, todo = {"min": min, "max": max, "abs": abs, "round": round}, dict(params)
    for _ in range(6):
        for k, v in list(todo.items()):
            if isinstance(v, list) and len(v) == 2 and all(isinstance(q, (int, float)) for q in v):
                env[k] = (v[0] + v[1]) / 2
            elif isinstance(v, (int, float)):
                env[k] = v
            elif isinstance(v, dict) and "pick" in v:
                env[k] = v["pick"][0]
            elif isinstance(v, str):
                try:
                    env[k] = eval(v, {"__builtins__": {}}, env)
                except Exception:
                    continue
            else:
                continue
            del todo[k]
    return env


def world_ships():
    ships = {}
    for k, (typ, drive, crew, tons) in WORLD_SHIPS.items():
        path = os.path.join(ITEMS, "ships", k + ".json")
        d = SHIPS.get(k) or json.load(open(path))
        P = d["params"]
        e = {"item": "items/ships/" + k, "name": d.get("name", k), "type": typ, "drive": drive, "crew": crew}
        if k in SHIPS:
            env = resolve(P)
            Lr = P["L"] if isinstance(P["L"], list) else [env["L"], env["L"]]
            e["length"] = [round(Lr[0], 1), round(Lr[1], 1)]
            e["beam"] = round(env["B"], 2)
            e["draught"] = round(env["D"] * FIT[k]["wl"], 2) if k in FIT else None
            e["cargo"] = {"tons": tons, "holds": len(FIT[k]["hold"]) if k in FIT else 0}
            e["era"], e["region"] = d.get("era"), d.get("region")
            e["frame"] = "stern"
            states = []
            if any(p_.get("use") in ("items/components/square-sail", "items/components/lateen-sail", "items/components/junk-sail", "items/components/crab-claw-sail", "items/components/headsail") for p_ in d["parts"]):
                states.append("set")
            if "oars" in P:
                states.append("oars")
            e["params"] = states
        else:   # (propgen's: a waterline-centred frame)
            e["length"] = [round(P.get("halfL", 2) * 2, 1)] * 2
            e["beam"] = round(P.get("halfW", 0.7) * 2, 2)
            e["draught"] = next((m["data"]["draught"] for m in d.get("markers") or [] if m.get("role") == "waterline"), None)
            e["cargo"] = {"tons": tons, "holds": sum(1 for m in d.get("markers") or [] if m.get("role") == "hold")}
            e["era"], e["region"] = d.get("era"), d.get("region")
            e["frame"] = "centre"
            e["params"] = []
        ships[k] = e
    for k, (typ, drive, crew, tons) in MODERN_SHIPS.items():
        d = json.load(open(os.path.join(ITEMS, "modern/sea", k + ".json")))
        h = next(p for p in d["parts"] if p.get("type") == "hull")
        ships[k] = {"item": "items/modern/sea/" + k, "name": d["name"], "type": typ, "drive": drive, "crew": crew, "length": [h["length"]] * 2, "beam": h["beam"],
                    "draught": next(m["data"]["draught"] for m in d["markers"] if m["role"] == "waterline"),
                    "cargo": {"tons": tons, "holds": sum(m["role"] == "hold" for m in d["markers"])}, "era": d["era"], "region": d["region"], "frame": "keel", "params": []}
    cultures = {c: {"merchant": m, "war": w, "small": sm} for c, (m, w, sm) in CULTURE_SHIPS.items()}
    for c in cultures.values():
        for lst in c.values():
            for n, _ in lst:
                assert n in ships, n
    return {
        "name": "Ships", "kind": "ships",
        "_about": "the world's ships (written by code/tools/shipgen.py; see docs/ships.md). `cultures` keyed like goods.json -- the world's period, else its dress's first style, else default -- each listing its merchant, war and small craft as [ship, weight]. `ships`: per ship its item, type (merchant|war|small), drive (sail|oar|paddle|pole|sail+oar|sail+paddle), crew [min, max], hull length [min, max] m, beam m, draught m (keel to the waterline marker, at the middle size; for the centre-framed boats the waterline is their origin), cargo {tons, holds: its hold markers}, `params` the state params it takes, `frame` stern (x = 0 the stern, +x the bow, y up from the keel, +z starboard) or centre (the origin at the waterline amidships). `states`: the params a pose passes to buildItem. `anchors`: the marker roles every shipgen ship carries.",
        "states": {
            "moored":  {"set": "furled", "oars": "shipped"},
            "sailing": {"set": "full", "oars": "shipped"},
            "rowing":  {"set": "furled", "oars": "out"},
            "under way": {"set": "full", "oars": "out"},
        },
        "anchors": {
            "waterline": "one, amidships on the centre line at the load waterline; data {draught}: sink the ship until it sits at the water's surface",
            "moor": "two, data {end: bow|stern}: on the bitts (a decked ship) or the stem- and sternpost heads -- where the lines run to the quay's bollards",
            "gangplank": "two, data {side: starboard|port, deck}: on the rail amidships, its yaw outboard -- the plank's inboard end; people board here",
            "hold": "one per hatch (data {i, w, l, floor}) or per stowage place on an open boat: where cargo is lowered and stowed",
            "helm": "one: where the steersman stands (at the tiller, the wheel, the steering oar)",
        },
        "ships": ships,
        "cultures": cultures,
    }


# ---- ON THE HULL (2026-12-08): parts hung on a hull's side, where the side really is -----------------------------------
# A wale, a port, an eye, an anchor written at `z: B * 0.5` stood off the hull wherever the side was not at its full
# half-breadth -- lower down (the section rounds in to the keel), toward the ends (the plan narrows), under a tumblehome
# -- floating in the air (code/tools/floatcheck.mjs found 34 of 43 ships with parts apart). Here the hull's own section, as
# items.js `hull` draws it, gives the half-breadth at (t, y); the side parts are moved onto it:
#   * a long box along the side (a wale, a band, a rubbing strake): a sweep through the side at its height, bow to stern
#   * a gun row, a shield row: split into runs, each at the side's breadth there (a run where it changes < 3 cm)
#   * an eye, a lantern bracket, an anchor (by its ring, a hand off the side), a steering oar (pivot at the gunwale)

FNS = {"min": min, "max": max, "abs": abs, "round": round, "sqrt": math.sqrt, "atan2": math.atan2, "sin": math.sin, "cos": math.cos, "floor": math.floor, "ceil": math.ceil}


def evalx(v, env):
    if _num(v):
        return float(v)
    return float(eval(str(v), {"__builtins__": {}}, {**FNS, **env}))


def sizes(params):
    """the ship's params at their middle size (a range [a, b] its middle; expressions in order)"""
    env = {}
    for k, v in params.items():
        if isinstance(v, list) and len(v) == 2 and all(_num(x) for x in v):
            env[k] = (v[0] + v[1]) / 2
        elif _num(v):
            env[k] = float(v)
        elif isinstance(v, str):
            try:
                env[k] = evalx(v, env)
            except Exception:
                pass
    return env


class Side:
    """the hull's half-breadth at a share t of its length and a height y (metres at the middle size)"""
    def __init__(self, hp, env):
        self.env = env
        g = lambda v: evalx(v, env)
        self.L, self.B, self.D = g(hp.get("length", "L")), g(hp.get("beam", "B")), g(hp.get("depth", "D"))
        e2 = {**env, "L": self.L, "B": self.B, "D": self.D}
        num = lambda line: [[t, evalx(v, e2)] for t, v in line]
        D = self.D
        self.sheer = num(hp.get("sheer") or [[0, D * 1.12], [.5, D], [1, D * 1.2]])
        self.keel = num(hp.get("keel") or [[0, D * .35], [.12, 0], [.88, 0], [1, D * .4]])
        self.plan = hp.get("plan") or [[0, 0], [.08, .38], [.3, .9], [.55, 1], [.8, .7], [.95, .25], [1, 0]]
        self.full = hp.get("fullness", .5)
        self.tumble = hp.get("tumblehome", 0) or 0
        self.zoff = g(hp["at"][2]) if hp.get("at") else 0.0
        self.houses = [{**h, "y": evalx(h["y"], e2)} for h in hp.get("houses", [])]
        self.nS = max(8, round(hp.get("stations", 28))); self.m = max(3, round(hp.get("sides", 7)))

    @staticmethod
    def at(line, t):
        if _num(line):
            return line
        for k in range(1, len(line)):
            if t <= line[k][0] + 1e-9:
                f = (t - line[k - 1][0]) / max(1e-9, line[k][0] - line[k - 1][0])
                return line[k - 1][1] + (line[k][1] - line[k - 1][1]) * max(0, min(1, f))
        return line[-1][1]

    def sheer_at(self, t):
        return self.at(self.sheer, t)

    def half(self, t, y):
        """the half-breadth at (t, y) on the hull AS DRAWN: its stations (nS along) and its section's facets (m from the
        keel up), straight between them -- a smooth section stood a wale 17 cm off a koch's side"""
        f = t * self.nS; i = min(self.nS - 1, int(f)); a = f - i
        return self._faceted(i / self.nS, y) * (1 - a) + self._faceted((i + 1) / self.nS, y) * a

    def skin(self, t, y):
        """...and from a house's foot up its side (shiphouses.js: as broad as the hull at its sheer, or as its `least`)"""
        w = self.half(t, y)
        for h in self.houses:
            if y > h["y"] and h["from"] <= t <= h["to"]:
                w = max(w, self.half(t, self.sheer_at(t)), self.B / 2 * self.at(h.get("least", 0), (t - h["from"]) / (h["to"] - h["from"])))
        return w

    def _faceted(self, t, y):
        ky, sy = self.at(self.keel, t), self.at(self.sheer, t)
        if sy - ky < 1e-6:
            return 0.0
        n = 1 + 4 * max(0, min(1, self.at(self.full, t))); hb = self.B / 2 * self.at(self.plan, t)
        pts = []
        for j in range(self.m + 1):   # (from the keel, s = 0, up to the gunwale, s = 1)
            phi = (1 - j / self.m) * math.pi / 2
            w = hb * max(0.0, math.cos(phi)) ** (2 / n); yy = ky + (sy - ky) * (1 - max(0.0, math.sin(phi)) ** (2 / n))
            up = (yy - ky) / (sy - ky)
            if self.tumble:
                w *= 1 - self.tumble * max(0, up - .55) / .45
            pts.append((yy, w))
        if y >= pts[-1][0]:
            return pts[-1][1]
        for (y0, w0), (y1, w1) in zip(pts, pts[1:]):
            if y <= y1:
                return w0 + (w1 - w0) * (y - y0) / max(1e-9, y1 - y0)
        return pts[-1][1]

    def half_smooth(self, t, y):
        """the half-breadth at (t, y): 0 under the keel, the gunwale's above the sheer"""
        ky, sy = self.at(self.keel, t), self.at(self.sheer, t)
        if sy - ky < 1e-6:
            return 0.0
        u = max(0.0, min(1.0, (y - ky) / (sy - ky)))
        n = 1 + 4 * max(0, min(1, self.at(self.full, t)))
        w = self.B / 2 * self.at(self.plan, t) * max(0.0, 1 - (1 - u) ** n) ** (1 / n)
        if self.tumble:
            w *= 1 - self.tumble * max(0, u - .55) / .45
        return w


def _r(v, k=4):
    return round(v, k)


def hug(name, sh):
    hp = next((p for p in sh["parts"] if p.get("type") == "hull" and p.get("id") == "hull"), None)
    if not hp or hp.get("at"):   # (a hull set off the centre line -- a double canoe's -- left as it is)
        return
    env = sizes(sh["params"])
    S = Side(hp, env)
    L, B = S.L, S.B
    g = lambda v: evalx(v, {**env, "L": L, "B": B, "D": S.D})
    out = []
    for p in sh["parts"]:
        at = p.get("at")
        try:
            # A LONG BOX ON THE SIDE: a sweep through the side
            pureB = at is not None and len(at) > 2 and (coef(at[2]) or (None,))[0] == "B"   # (a wall set off the side on purpose -- `B * 0.5 + 0.12`, an atakebune's fortress -- is left)
            if pureB and p.get("type") == "box" and p.get("mirror") == "z" and len(at) == 3 and g(p["size"][0]) > L * 0.3 \
                    and abs(g(at[2]) - S.half(g(at[0]) / L, g(at[1]))) < B * 0.06:   # (an outrigger, out past the side on purpose, is left)
                x0, y, ln = g(at[0]), g(at[1]), g(p["size"][0])
                t0, t1 = max(0.01, (x0 - ln / 2) / L), min(0.99, (x0 + ln / 2) / L)
                th, hh = g(p["size"][2]), g(p["size"][1])
                k = 24
                path = []
                for i in range(k + 1):
                    t = t0 + (t1 - t0) * i / k
                    w = S.half(t, y)
                    if w < 0.05:
                        continue
                    path.append([f"L * {_r(t)}", at[1], f"B * {_r((w + th * 0.3) / B)}"])   # (in L and B: the seed draws the size)
                q = {"id": p["id"], "type": "sweep", "material": p.get("material", "wood"), "path": path, "section": [_r(th, 3), _r(hh, 3)], "up": [0, 1, 0], "seg": 2, "mirror": "z"}
                for k_ in ("when",):
                    if k_ in p:
                        q[k_] = p[k_]
                out.append(q); continue
            # A SMALL BOARD ON THE SIDE (an eye painted on the bow, a plaque): on the side, half its thickness out
            if pureB and p.get("type") == "box" and p.get("mirror") == "z" and g(p["size"][0]) < L * 0.1:
                t, y = g(at[0]) / L, g(at[1])
                th = g(p["size"][2]); w = S.half(t, y)
                q = dict(p); q["at"] = [at[0], at[1], f"B * {_r((w + th * 0.3) / B)}"] + list(at[3:])
                out.append(q); continue
            # AN EYE, A ROUNDEL on the side
            if pureB and p.get("type") == "lathe" and p.get("mirror") == "z":
                t, y = g(at[0]) / L, g(at[1])
                w = S.half(t, y)
                q = dict(p); q["at"] = [at[0], at[1], _r(w / B + 0.004)] + list(at[3:]); q["at"][2] = f"B * {q['at'][2]}"
                out.append(q); continue
            u = p.get("use")
            # AN ANCHOR: its ring a hand off the side at the gunwale (a cathead)
            if u == "items/components/anchor" and at:
                t = g(at[0]) / L
                sy = S.sheer_at(t); w = S.half(t, min(g(at[1]), sy))
                q = dict(p); q["at"] = [at[0], _r(min(g(at[1]), sy) / S.D) and f"D * {_r(min(g(at[1]), sy) / S.D)}", f"B * {_r(w / B + 0.012)}"] + list(at[3:])
                out.append(q); continue
            # A STEERING OAR: hung at the gunwale of its quarter
            if u == "items/components/steering-oar" and at and "B" in str(at[2]):
                t = g(at[0]) / L
                sy = S.sheer_at(t); w = S.half(t, sy)
                q = dict(p); q["at"] = [at[0], f"D * {_r(sy / S.D + 0.02)}", f"B * {_r(w / B + 0.01)}"] + list(at[3:])
                out.append(q); continue
            # A BANK OF OARS: worked over the gunwale -- z the side's breadth at the bank's middle, at its height
            if u == "items/components/oars" and (coef(p["params"].get("z", "")) or (None,))[0] == "B":
                pr = p["params"]; tm = (g(pr["from"]) + g(pr["to"])) / 2 / L
                wz = S.half(tm, min(g(pr['y']), S.sheer_at(tm)))
                if abs(g(pr["z"]) - wz) < B * 0.1:   # (a bank on an outrigger, out past the side on purpose, is left)
                    q = json.loads(json.dumps(p)); q["params"]["z"] = f"B * {_r(wz / B)}"
                    out.append(q); continue
            # A ROW OF PORTS OR SHIELDS: runs along the side at its breadth
            if u in ("items/components/gun-row", "items/components/shield-row") and "B" in str(p["params"].get("z", "")):
                pr = p["params"]
                n, x0, x1, y = int(round(g(pr["n"]))), g(pr["from"]), g(pr["to"]), g(pr["y"])
                xs = [x0 + (x1 - x0) * (i / (n - 1) if n > 1 else .5) for i in range(n)]
                ws = [S.skin(x / L, y) for x in xs]
                runs, cur = [], [0]
                for i in range(1, n):
                    if max(ws[j] for j in cur + [i]) - min(ws[j] for j in cur + [i]) < 0.015:
                        cur.append(i)
                    else:
                        runs.append(cur); cur = [i]
                runs.append(cur)
                for ri, run in enumerate(runs):
                    a, b = xs[run[0]] / L, xs[run[-1]] / L
                    w = sum(ws[j] for j in run) / len(run)
                    q = json.loads(json.dumps(p)); q["id"] = p["id"] if len(runs) == 1 else f"{p['id']} {ri}"
                    q["params"].update({"n": len(run), "from": f"L * {_r(a)}", "to": f"L * {_r(b)}", "z": f"B * {_r((w - 0.02) / B)}"})   # (a hair into the planks)
                    out.append(q)
                continue
        except Exception as e:
            print("hug:", name, p.get("id"), e)
        out.append(p)
    sh["parts"] = out


def only(names):
    """the named ships alone, and their lines in world/ships.json"""
    wpath = os.path.join(ROOT, "assets", "world", "ships.json")
    for k in names:
        hug(k, SHIPS[k])
        fit_out(k, SHIPS[k])
        write("ships/" + k, SHIPS[k])
    lines = {k: v for k, v in world_ships()["ships"].items() if k in names}
    world = json.load(open(wpath))
    world["ships"].update(lines)
    with open(wpath + ".new", "w") as f:
        json.dump(world, f, indent=1, ensure_ascii=False)
    os.replace(wpath + ".new", wpath)


def main():
    for k, v in COMPONENTS.items():
        write("components/" + k, v)
    for k, v in SHIPS.items():
        hug(k, v)
        fit_out(k, v)
        write("ships/" + k, v)
    wpath = os.path.join(ROOT, "assets", "world", "ships.json")
    # (2027-01-01: the list is added to by hand too -- giants, roads, whole cultures: what the file holds stays, this script's ships brought up to date in it)
    new, old = world_ships(), json.load(open(wpath)) if os.path.exists(wpath) else {}
    kept = {**new, **old, "ships": {**old.get("ships", {}), **new["ships"]}, "cultures": {**new["cultures"], **old.get("cultures", {})}}
    with open(wpath + ".new", "w") as f:
        json.dump(kept, f, indent=1, ensure_ascii=False)
    os.replace(wpath + ".new", wpath)
    # the materials, added to the library where the library has none of that name
    mpath = os.path.join(ITEMS, "materials.json")
    lib = json.load(open(mpath))
    added = 0
    for k, v in MATERIALS.items():
        if k not in lib["materials"]:
            lib["materials"][k] = v; added += 1
    if added:   # (the library is shared: written only when something is new, the rest left as it is)
        json.dump(lib, open(mpath, "w"), indent=1, ensure_ascii=False)
    # the catalogue (assets/index.json) is SHARED -- other tools and people edit it at the same time, and it once listed
    # the barge and the fisher's boat (propgen.py) that this script does not write: it is never rewritten here. What it
    # lacks is printed, to be added by hand (or with --index, which only appends the missing paths).
    ipath = os.path.join(ROOT, "assets", "index.json")
    index = json.load(open(ipath))
    cats = {c["name"]: c for c in index["categories"]}
    missing = [("Items: components", "items/components/" + k) for k in COMPONENTS if "items/components/" + k not in cats["Items: components"]["paths"]]
    missing += [("Items: ships", "items/ships/" + k) for k in SHIPS if "items/ships/" + k not in cats.get("Items: ships", {"paths": []})["paths"]]
    if missing and "--index" in sys.argv:
        for cat, p in missing:
            cats[cat]["paths"].append(p)
        open(ipath, "w").write(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
        print("index: appended", len(missing))
    elif missing:
        print("index.json lacks (add them):", ", ".join(p for _, p in missing))
    if "world/ships" not in [q for c in index["categories"] for q in c["paths"]]:
        print("index.json lacks world/ships (the World category)")
    print(len(COMPONENTS), "components,", len(SHIPS), "ships,", added, "materials added")


if __name__ == "__main__":
    only(sys.argv[2:]) if sys.argv[1:2] == ["only"] else main()
