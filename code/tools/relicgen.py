#!/usr/bin/env python3
"""RELICS, SIGNS AND THE LAID TABLE (2027-01-01): small things that each stand for an age or a people, in craftgen2.py's
manner (its helpers, its frame, materials as roles):

- THE STONE AGE: the flint hand axe, the set of chipped stone tools, the Clovis spear
- EGYPT, SUMER, PERU: the four canopic jars, the wrapped mummy, the cuneiform tablet, the quipu
- THE KITCHEN AND THE TABLE: the sugarloaf with its pincers, the wok, the chopsticks, knife, fork and spoon
- FEAST AND LEGEND: the flag on its pole (`colourway`: which), the ofrenda, the bonfire, the Round Table, the sword in
  the stone

and assets/patterns/signs.json, the family of panels they need: the flags, the tablet's wedges, the Round Table's top.

    python3 code/tools/relicgen.py [name ...]     # -> assets/items/**, registered (all without a name); the patterns

THE FRAME is craftgen's: the origin on the floor (the table) under the thing's middle, y up, its front or its user
toward +z; a held tool stands up its own +y.
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craftgen import body_outline, ring, ROOT
from craftgen2 import item, box, rod, sphere, lathe, plate, loft, sweep, toward, shell
from kit import use, slide, hinge
from instrumentgen import publish

even = lambda n, r, start=0.0: [[r * math.cos(math.radians(start + 360 * i / n)), r * math.sin(math.radians(start + 360 * i / n)), start + 360 * i / n] for i in range(n)]


# ---- THE SIGNS ------------------------------------------------------------------------------------------------------
FW, FH = 1.5, 0.9                                             # (every flag's cloth, metres: 5 by 3)
R = lambda w, h, x=0.0, y=0.0, fill=1, **k: {"shape": "rect", "w": round(w, 4), "h": round(h, 4), "at": [round(x, 4), round(y, 4)], "fill": fill, **k}
C = lambda r, x=0.0, y=0.0, fill=1: {"shape": "circle", "r": r, "at": [x, y], "fill": fill}
S = lambda r, x, y, fill=1, n=5, inner=0.382, **k: {"shape": "star", "n": n, "r": r, "inner": inner, "at": [round(x, 4), round(y, 4)], "fill": fill, **k}


def flag(about, palette, layers):
    return {"size": [FW, FH], "repeat": False, "palette": palette, "ground": 0, "res": 512, "_about": about, "layers": layers}


upright = lambda about, a, b, c: flag(about, [b, a, c], [R(FW / 3, FH, -FW / 3), R(FW / 3, FH, FW / 3, 0, 2)])
across = lambda about, a, b, c: flag(about, [b, a, c], [R(FW, FH / 3, 0, FH / 3), R(FW, FH / 3, 0, -FH / 3, 2)])
nordic = lambda about, field, cross, t=0.16: flag(about, [field, cross], [R(t, FH, -0.24), R(FW, t)])
diagonal = lambda t, fill, **k: [{"shape": "rect", "w": 2.0, "h": t, "rot": s * math.degrees(math.atan2(FH, FW)), "fill": fill, **k} for s in (-1, 1)]


def flags():
    c, sn = math.cos(math.radians(28)), math.sin(math.radians(28))
    bone = lambda s: [{"shape": "rect", "w": 0.66, "h": 0.06, "rot": s * 28, "at": [0, -0.2], "fill": 1}] + [C(0.042, round(u * c - v * s * sn, 4), round(-0.2 + u * s * sn + v * c, 4)) for u in (-0.33, 0.33) for v in (-0.032, 0.032)]
    gear = [{"shape": "line", "from": [0, 0], "to": [0, 0.125], "sym": 24, "stroke": 3, "line": 0.006}]
    return {
        "jolly roger": flag("the black flag of the pirates of 1700-1725: a skull over two crossed bones", ["#17161a", "#ece7da"], [*bone(1), *bone(-1), {"shape": "ellipse", "rx": 0.165, "ry": 0.17, "at": [0, 0.14], "fill": 1}, R(0.18, 0.12, 0, -0.03, 1, r=0.03), *[{"shape": "ellipse", "rx": 0.044, "ry": 0.05, "at": [x, 0.11], "fill": 0} for x in (-0.068, 0.068)], {"shape": "points", "points": [[-0.022, 0.02], [0.022, 0.02], [0, 0.065]], "fill": 0}, *[R(0.008, 0.06, x, -0.055, 0) for x in (-0.05, -0.017, 0.017, 0.05)]]),
        "saint george": flag("the red cross of Saint George on white: Genoa's, the crusaders', England's", ["#f1ede3", "#b9252d"], [R(0.18, FH), R(FW, 0.18)]),
        "dannebrog": nordic("the Dannebrog of Denmark, the oldest flag still flown, told of from 1219", "#b8202f", "#f3efe6", 0.13),
        "burgundian cross": flag("the ragged red cross of Burgundy, which the Spanish soldiers and ships carried from 1506 on", ["#efe9db", "#a8242c"], [*diagonal(0.1, 1), *[{"shape": "rect", "w": 0.06, "h": 0.17, "rot": s * 31 + 20, "at": [round(t * 0.857, 3), round(s * t * 0.5145, 3)], "fill": 1} for s in (-1, 1) for t in (-0.66, -0.44, -0.22, 0.22, 0.44, 0.66)]]),
        "hanse": flag("white over red, the pennon of Luebeck and of the ships of the Hanse", ["#efe9db", "#ac242b"], [R(FW, FH / 2, 0, -FH / 4)]),
        "ottoman": flag("the white crescent and star on red of the Ottoman empire, as settled in 1844, and of Turkey since", ["#bf2029", "#f4f0e8"], [C(0.225, -0.22), C(0.18, -0.165, 0, 0), S(0.115, 0.075, 0, rot=-90)]),
        "union": flag("the Union Flag of Great Britain and Ireland, 1801", ["#23305f", "#f1ede3", "#b9252d"], [*diagonal(0.18, 1), *diagonal(0.06, 2), R(0.3, FH), R(FW, 0.3), R(0.18, FH, 0, 0, 2), R(FW, 0.18, 0, 0, 2)]),
        "thirteen stars": flag("the flag of the thirteen United States, 1777, its stars in a ring", ["#f1ede3", "#a8232f", "#2b3a67"], [*[R(FW, FH / 13, 0, FH / 13 * k) for k in range(-6, 7, 2)], R(0.6, FH * 7 / 13, -0.45, FH * 3 / 13, 2), *[S(0.042, -0.45 + 0.165 * math.sin(math.tau * k / 13), FH * 3 / 13 + 0.165 * math.cos(math.tau * k / 13), 0) for k in range(13)]]),
        "france": upright("the tricolour of the French Republic, 1794", "#25407f", "#f1ede3", "#c0272f"),
        "italy": upright("the tricolour of Italy, 1797 and again 1848", "#1f7a45", "#f1ede3", "#c0272f"),
        "ireland": upright("the tricolour of Ireland, 1848", "#1f8a50", "#f1ede3", "#e07a2a"),
        "germany": across("black, red and gold: the German students' and the revolution of 1848, the republics' since", "#1b1a1c", "#c0242b", "#e3b02e"),
        "netherlands": across("red, white and blue, the oldest of the tricolours: the Dutch Republic's from about 1630", "#ad2330", "#f1ede3", "#28407d"),
        "russia": across("the white, blue and red of the Russian merchant ships from 1705", "#f1ede3", "#2b4a93", "#bf2a31"),
        "sweden": nordic("the yellow cross on blue of Sweden, from the sixteenth century", "#1f5f95", "#e6b82e"),
        "greece": flag("the cross and the nine stripes of Greece, its ships' from 1822", ["#2a63a8", "#f1ede3"], [*[R(FW, 0.1, 0, y) for y in (-0.3, -0.1, 0.1, 0.3)], R(0.5, 0.5, -0.5, 0.2, 0), R(0.1, 0.5, -0.5, 0.2), R(0.5, 0.1, -0.5, 0.2)]),
        "japan": flag("the Hinomaru, the sun's red disc: on fans and ships for centuries, the flag of Japan from 1870", ["#f4f0e8", "#b8202f"], [C(0.27)]),
        "india": flag("saffron, white and green with the wheel of Ashoka: India, 1947", ["#f1ede3", "#e08a2c", "#2c7a3c", "#26346e"], [R(FW, 0.3, 0, 0.3), R(FW, 0.3, 0, -0.3, 2), {"shape": "ring", "r": 0.125, "w": 0.014, "fill": 3}, C(0.022, 0, 0, 3), *gear]),
        "red cross": flag("the red cross on white of the Geneva Convention of 1864: the sign that protects a hospital, an ambulance, a nurse", ["#f4f1ea", "#c8201e"], [R(0.18, 0.54), R(0.54, 0.18)]),
        "truce": flag("the plain white flag of truce", ["#f1ede3"], []),
    }


def wedges():
    """a tablet's face, 9 by 12 cm: eleven ruled lines of signs, each of two to five wedges pressed by a reed -- a long
    dark triangle with its broad head lit on one side -- upright, level, or a corner wedge"""
    rnd, out, W, H = random.Random(7), [], 0.084, 0.112
    def wedge(x, y, a, L, w=0.0021):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        turn = lambda u, v: [round(x + u * c - v * s, 5), round(y + u * s + v * c, 5)]
        return [{"shape": "points", "points": [turn(-w, 0), turn(w, 0), turn(0, -L)], "fill": 1}, {"shape": "points", "points": [turn(-w, 0), turn(w, 0), turn(0, -w * 1.5)], "fill": 2}]
    for k in range(11):
        y = H / 2 - 0.0052 - k * 0.0098; x = -W / 2 + 0.004
        out.append(R(W, 0.00035, 0, y - 0.0049, 1))
        while x < W / 2 - 0.006:
            kind = rnd.random(); n = rnd.randint(1, 3)
            if kind < 0.5: [out.extend(wedge(x + 0.0026 * i, y + 0.0036, 0, rnd.uniform(0.005, 0.0074))) for i in range(n)]; x += 0.0026 * n
            if kind > 0.35: [out.extend(wedge(x, y + 0.0026 - 0.0026 * i, 90, 0.0058, 0.0016)) for i in range(n)]; x += 0.0062
            if kind > 0.8: out.extend(wedge(x + 0.001, y, 40, 0.004, 0.0024)); x += 0.003
            x += 0.0026
    return {"size": [W, H], "repeat": False, "palette": ["#b08a60", "#6e5136", "#cfab7f"], "ground": 0, "res": 1024, "_about": "the face of a clay tablet: ruled lines of cuneiform signs", "layers": out}


def round_table():
    """the painted top of the Winchester table as a unit tile (radius 0.5): four and twenty seats green and white round the
    king's, a rim with the names, the double rose in the middle"""
    wedge = lambda a0, a1, fill: {"shape": "points", "points": [[0, 0], *[[round(0.455 * math.sin(math.radians(a0 + (a1 - a0) * i / 4)), 4), round(0.455 * math.cos(math.radians(a0 + (a1 - a0) * i / 4)), 4)] for i in range(5)]], "fill": fill}
    letters = [R(0.006, 0.02 if k % 3 else 0.028, 0.478 * math.sin(math.radians(a)), 0.478 * math.cos(math.radians(a)), 2, rot=-a) for k, a in enumerate(x * 2.0 for x in range(180)) if k % 7 not in (0, 6)]
    petal = lambda r, w, fill, rot: {"shape": "petals", "n": 5, "r": r, "inner": 0.01, "w": w, "rot": rot, "fill": fill}
    return {"size": [1, 1], "repeat": False, "palette": ["#e9e1cb", "#2f5a3a", "#22201d", "#a82c2e", "#e0d8c4", "#c79a3c"], "ground": 0, "res": 1024, "_about": "the top of King Arthur's table as it was painted for Winchester: green and white by turns, a seat for each knight, the rose in the middle", "layers": [
        *[wedge(7.2 + 14.4 * k, 21.6 + 14.4 * k, 1) for k in range(0, 24, 2)], *letters, {"shape": "ring", "r": 0.455, "w": 0.006, "fill": 2}, {"shape": "ring", "r": 0.495, "w": 0.008, "fill": 2},
        wedge(-7.2, 7.2, 3), {"shape": "star", "n": 5, "r": 0.035, "inner": 0.6, "at": [0, 0.37], "fill": 5}, C(0.13, 0, 0, 1), {"shape": "ring", "r": 0.13, "w": 0.006, "fill": 5}, petal(0.115, 0.075, 3, 0), petal(0.07, 0.05, 4, 36), C(0.02, 0, 0, 5)]}


def write_signs():
    doc = {"name": "Signs", "_about": "panels that say something: the flags (all cut 1.5 by 0.9 m; slot 0 the field), a clay tablet's writing, the Round Table's top; written by code/tools/relicgen.py",
           "patterns": {**flags(), "cuneiform": wedges(), "round table": round_table()}}
    path = os.path.join(ROOT, "assets/patterns/signs.json")
    with open(path + ".new", "w", encoding="utf-8") as f: json.dump(doc, f, ensure_ascii=False, indent=1); f.write("\n")
    os.replace(path + ".new", path)


# ---- THE STONE AGE --------------------------------------------------------------------------------------------------
FLINT = {"pick": ["#4a4640", "#6b6256", "#857663", "#3a3b3e"]}


def knapped(id_, mat, prof, at, flat=0.3, sides=7, **k):
    """a chipped stone: two flattened turned stones with plain facets, one a little turned in the other, so that the
    flakes' edges cross; prof [[half-width, y], ...]"""
    lying, half = len(at) > 4 and at[4] == 90, max(r for r, _ in prof) * flat   # (laid down it is thin upward: `stretch` is in the item's own axes)
    place = [at[0], round(at[1] + half * 0.8, 4), *at[2:]] if lying else at
    thin = lambda f: [1, flat * f, 1] if lying else [1, 1, flat * f]
    return [lathe(f"{id_}{i}", mat, [[r * g * (0.94 if (j + i) % 2 else 1.05), y] for j, (r, y) in enumerate(prof)], place, sides=sides + 2 * i, faceted=True, stretch=thin(f), **k) for i, (g, f) in enumerate(((1.0, 0.85), (0.9, 1.2)))]


def hand_axe():
    return item("Flint hand axe", "tools", "THE HAND AXE, the tool that people made longer than any other, from 1.7 million to some fifty thousand years ago: a flint the length of a hand, flaked from both faces to an even teardrop, the thick butt for the palm, the point and the two long edges for butchering, digging and splitting. First told for what they were from the gravels of the Somme at Saint-Acheul",
        {"L": 0.16}, {"flint": FLINT, "rind": {"pick": ["#c9bda4", "#a8977c"]}}, [
            *knapped("stone", "flint", [[0, 0], [0.026, 0.004], [0.04, 0.022], [0.0445, 0.045], [0.041, 0.07], [0.033, 0.097], [0.022, 0.125], [0.011, 0.148], [0, 0.16]], [0, 0, 0], 0.42), sphere("rind", "rind", 0.02, [0.004, 0.019, 0.0], sides=7, stretch=[1.15, 0.85, 0.72])],
        hold={"grip": [0, 0.035, 0], "axis": [0, 1, 0], "face": [1, 0, 0]}, era="-1700000--40000", region="Africa, Europe and Asia")


def stone_tools():
    lay = lambda x, z, yaw: [x, 0.006, z, yaw, 90, 0]
    blade = [[0, 0], [0.006, 0.004], [0.009, 0.03], [0.0085, 0.06], [0.005, 0.085], [0, 0.095]]
    leaf = [[0, 0], [0.008, 0.006], [0.016, 0.035], [0.0155, 0.06], [0.009, 0.09], [0, 0.112]]
    tip = [[0, 0], [0.0035, 0.001], [0.0035, 0.01], [0.011, 0.012], [0.008, 0.024], [0, 0.04]]
    chips = random.Random(3)
    return item("Chipped stone tools", "tools", "A STONE-WORKER'S TOOLS of the later Old Stone Age, set out on a hide: the core from which the long blades were struck, the round hammerstone and the antler that struck them, the blades in a row, a laurel-leaf point so thin that light comes through it, scrapers for hides, a burin for bone, two tanged arrowheads, a flake of obsidian that came from far, and the litter of chips that marks such a place forty thousand years after",
        {}, {"flint": FLINT, "pale": {"pick": ["#a39682", "#8d8578", "#9a7a58"]}, "red": "#7c4a34", "obsidian": "obsidian", "pebble": "#8b857a", "antler": "horn", "hide": "hide"}, [
            plate("hide", "hide", [[-0.34, -0.1], [-0.3, -0.24], [-0.2, -0.2], [0, -0.23], [0.2, -0.19], [0.31, -0.25], [0.35, -0.1], [0.29, 0.02], [0.34, 0.19], [0.24, 0.24], [0.08, 0.2], [-0.1, 0.235], [-0.24, 0.19], [-0.33, 0.22], [-0.3, 0.05]], 0.006, [0, 0.003, 0, 0, -90, 0]),
            lathe("core", "flint", [[0, 0], [0.022, 0.004], [0.036, 0.05], [0.041, 0.095], [0.036, 0.101], [0, 0.097]], [-0.22, 0.005, -0.09], sides=9, faceted=True), sphere("hammerstone", "pebble", 0.036, [-0.12, 0.037, -0.11], sides=12, stretch=[1.1, 0.87, 0.95]), sweep("antler", "antler", [[-0.28, 0.018, 0.02], [-0.2, 0.021, 0.035], [-0.12, 0.016, 0.03]], radii=[0.016, 0.013, 0.008], sides=8),
            *[q for i in range(5) for q in knapped(f"blade{i}", "pale" if i % 2 else "flint", [[r, y * (1 - 0.06 * (i % 3))] for r, y in blade], lay(-0.03 + 0.034 * i, -0.15, -4 + 3 * (i % 3)), 0.35, 5)],
            *knapped("laurel", "red", leaf, lay(0.2, -0.12, 20), 0.2, 7), *[q for i, (x, z) in enumerate(((-0.05, 0.03), (0.03, 0.06))) for q in knapped(f"scraper{i}", "pale", [[0, 0], [0.012, 0.003], [0.02, 0.018], [0.0225, 0.035], [0.015, 0.046], [0, 0.049]], lay(x, z, 30 - 50 * i), 0.42, 7)],
            *knapped("burin", "flint", [[0, 0], [0.008, 0.002], [0.011, 0.03], [0.009, 0.05], [0, 0.058]], lay(0.11, 0.03, 15), 0.45, 5), *[q for i, (x, yaw) in enumerate(((0.17, 10), (0.215, -12))) for q in knapped(f"arrowhead{i}", "pale" if i else "red", tip, lay(x, 0.05, yaw), 0.24, 5)], *knapped("obsidian", "obsidian", [[0, 0], [0.012, 0.004], [0.021, 0.02], [0.016, 0.042], [0, 0.055]], lay(0.25, 0.02, -30), 0.32, 6),
            lathe("chips", "flint", [[0, -0.0022], [0.008, 0], [0, 0.003]], [[round(-0.26 + chips.random() * 0.2, 3), 0.0085, round(0.09 + chips.random() * 0.08, 3), chips.randint(0, 180), chips.randint(-6, 6), 0] for _ in range(12)], sides=5, faceted=True, stretch=[1.3, 1, 0.8]),
        ], era="-45000--3000", region="everywhere")


def clovis_spear():
    y = 2.02
    return item("Clovis spear", "weapon/polearm", "THE SPEAR OF THE CLOVIS HUNTERS who followed the mammoth over North America thirteen thousand years ago: a long lance-shaped point of chert, its edges flaked true, a flute struck up each face from the base so that it beds in the split end of the foreshaft, bound with sinew and set in pitch; the foreshaft socketed into the long shaft, so that a hunter could leave it in the beast and arm the spear again. Named for Clovis, New Mexico, where the points were dug from among mammoth bones in 1932",
        {}, {"shaft": {"pick": ["ash", "birch"]}, "fore": "bone", "chert": {"pick": ["#9a8a76", "#7d5b48", "#8f9496", "#b8a88c"]}, "flute": "#c4b49c", "sinew": "gut", "pitch": "#2a221b", "feather": "plumage-dark-brown"}, [
            rod("shaft", "shaft", 0.0135, [0, 0, 0], [0, 1.72, 0], 10), lathe("socket", "sinew", [[0.0138, 0], [0.0165, 0.006], [0.0165, 0.07], [0.0138, 0.078]], [0, 1.645, 0], sides=10), rod("foreshaft", "fore", 0.0095, [0, 1.72, 0], [0, y, 0], 8), lathe("pitchBed", "pitch", [[0.0095, -0.055], [0.013, -0.045], [0.0135, 0.008], [0.0105, 0.02]], [0, y, 0], sides=9), lathe("binding", "sinew", [[0.0125, 0], [0.0152, 0.002], [0.0145, 0.005], [0.0152, 0.008], [0.0145, 0.011], [0.0152, 0.014], [0.0145, 0.017], [0.0152, 0.02], [0.0125, 0.023]], [[0, y - 0.045, 0], [0, y - 0.015, 0]], sides=9),
            *knapped("point", "chert", [[0, 0], [0.0125, 0.0005], [0.0148, 0.03], [0.0152, 0.055], [0.0115, 0.085], [0.0055, 0.106], [0, 0.116]], [0, y - 0.012, 0], 0.3, 7), plate("flute", "flute", [[-0.0045, 0.02], [0.0045, 0.02], [0.0038, 0.052], [0, 0.058], [-0.0038, 0.052]], 0.0104, [0, y - 0.012, 0]),
            rod("thongs", "sinew", 0.0015, [0.012, 1.64, 0], [0.03, 1.5, 0.008], 4, mirror="x"), plate("feathers", "feather", body_outline([(0, 0.002), (0.02, 0.008), (0.06, 0.01), (0.09, 0.005), (0.1, 0.001)]), 0.001, [[0.031, 1.405, 0.008, 20, 0, 0], [-0.031, 1.405, 0.008, -20, 0, 0]]),
        ], hold={"grip": [0, 0.85, 0], "axis": [0, 1, 0], "face": [1, 0, 0], "grip2": [0, 1.35, 0], "follow": 0, "rest": "ground"}, era="-11500--10800", region="North America")


# ---- EGYPT, SUMER, PERU ---------------------------------------------------------------------------------------------
def canopic_jars():
    jar = [[0.062, 0], [0.07, 0.012], [0.092, 0.11], [0.103, 0.18], [0.098, 0.222], [0.078, 0.248], [0.072, 0.256]]
    nemes = lambda t: [lathe(f"{t}Cap", "cloth", [[0.066, 0], [0.071, 0.02], [0.067, 0.05], [0.05, 0.085], [0.025, 0.102], [0, 0.106]], [0, 0.032, -0.006], sides=16, smooth=True), loft(f"{t}Lappets", "cloth", [[-0.012, 0.018, 0.012, 0.075], [0.012, 0.018, 0.012, 0.075]], 0.006, seg=1, at=[[s * 0.056, 0, 0.032, 90, 0, 0] for s in (-1, 1)])]
    eyes = lambda t, x, y, z, r=0.007: [sphere(f"{t}Eyes", "white", r, [x, y, z], sides=8, stretch=[1.3, 0.75, 0.5], mirror="x"), sphere(f"{t}Pupils", "ink", r * 0.62, [x, y, z + r * 0.34], sides=8, stretch=[1, 1, 0.5], mirror="x"), box(f"{t}Kohl", "ink", [0.016, 0.0022, 0.003], [x + 0.008, y + 0.001, z - 0.0015, 16, 0, 0], mirror="x")]
    heads = {
        "imsety": [*nemes("imsety"), sphere("imsetyFace", "face", 0.05, [0, 0.075, 0.03], sides=16, stretch=[0.88, 1.06, 0.84]), sphere("imsetyNose", "face", 0.0085, [0, 0.07, 0.0725], sides=8, stretch=[0.75, 1.5, 0.9]), box("imsetyMouth", "lip", [0.019, 0.005, 0.005], [0, 0.0485, 0.0665]), *eyes("imsety", 0.017, 0.083, 0.0665), rod("imsetyBeard", "ink", 0.0055, [0, 0.03, 0.062], [0, 0.004, 0.068], 8), sphere("imsetyEars", "face", 0.011, [0.0475, 0.077, 0.034], sides=8, stretch=[0.5, 1.2, 0.9], mirror="x")],
        "hapy": [sphere("hapyMane", "fur", 0.068, [0, 0.06, -0.004], sides=16, stretch=[1.08, 0.98, 0.95]), sphere("hapyBrow", "fur", 0.04, [0, 0.092, 0.03], sides=14, stretch=[1, 0.7, 0.9]), loft("hapyMuzzle", "face", [[0.03, 0.026, 0.045, 0.086], [0.07, 0.021, 0.045, 0.078], [0.1, 0.016, 0.047, 0.07], [0.106, 0.008, 0.052, 0.064]], 0.012, seg=2, at=[0, 0, 0, -90, 0, 0]), box("hapyMouth", "ink", [0.03, 0.0022, 0.024], [0, 0.0535, 0.094]), sphere("hapyNostrils", "ink", 0.0033, [0.006, 0.066, 0.1045], sides=6, mirror="x"), *eyes("hapy", 0.0175, 0.0905, 0.0645, 0.006)],
        "duamutef": [*nemes("duamutef"), sphere("duamutefSkull", "dark", 0.042, [0, 0.09, 0.022], sides=14, stretch=[0.9, 0.95, 1.1]), loft("duamutefSnout", "dark", [[0.03, 0.026, 0.066, 0.11], [0.075, 0.016, 0.066, 0.097], [0.115, 0.0105, 0.07, 0.089], [0.122, 0.005, 0.075, 0.085]], 0.008, seg=2, at=[0, 0, 0, -90, 0, 0]), lathe("duamutefEars", "dark", [[0.016, 0], [0.018, 0.018], [0.01, 0.05], [0, 0.07]], [0.024, 0.118, 0.006, 0, 0, -8], sides=8, stretch=[1, 1, 0.5], mirror="x"), *eyes("duamutef", 0.022, 0.1, 0.055, 0.0055), sphere("duamutefNose", "ink", 0.0055, [0, 0.083, 0.1215], sides=8)],
        "qebehsenuef": [*nemes("qebehsenuef"), sphere("qebehsenuefSkull", "feather", 0.047, [0, 0.08, 0.026], sides=16, stretch=[0.9, 1, 0.95]), lathe("qebehsenuefBeak", "ink", [[0.0155, 0], [0.013, 0.012], [0.007, 0.024], [0, 0.03]], [0, 0.074, 0.064, 0, 122, 0], sides=8), *eyes("qebehsenuef", 0.024, 0.088, 0.061, 0.0075), plate("qebehsenuefMarks", "ink", [[-0.004, 0], [0.004, 0], [0.002, -0.026], [-0.0035, -0.024]], 0.002, [0.029, 0.079, 0.0615, 32, 0, 0], mirror="x")]}
    parts = []
    for i, (who, head) in enumerate(heads.items()):
        x = (i - 1.5) * 0.25
        parts += [lathe(f"{who}Jar", "stone", shell(jar, 0.012), [x, 0, 0], sides=24, smooth=True), box(f"{who}Text", "text", [0.058, 0.125, 0.003], [x, 0.123, 0.0905, 0, 7, 0]), box(f"{who}Rule", "ink", [0.0035, 0.13, 0.0035], [[x + d, 0.123, 0.0903, 0, 7, 0] for d in (-0.031, 0.031)]),
                  slide(f"{who}Lid", [0, 0.17, 0.0], [set_on(q, x) for q in [lathe(f"{who}Stopper", "stone", [[0, -0.018], [0.058, -0.018], [0.058, 0], [0.073, 0.001], [0.071, 0.03], [0.066, 0.04], [0, 0.04]], [0, 0, 0], sides=20), *head]])]
    return item("Canopic jars", "graves", "THE FOUR CANOPIC JARS of an Egyptian burial, which kept what the embalmers took out of the body, each under the head of one of Horus's sons: Imsety the man had the liver, Hapy the baboon the lungs, Duamutef the jackal the stomach, Qebehsenuef the falcon the bowels. Calcite, a column of writing down the front of each calling on its god. Heads on all four from about 1300 BC. `open` lifts the lids",
        {"open": 0}, {"stone": {"pick": ["#dfd0ae", "#e4d9bf", "#d3bf97"]}, "cloth": {"pick": ["#d8c79d", "#3c6a83"]}, "face": "#c98f5e", "fur": "#8f8a6a", "dark": "#2c2a2a", "feather": "#b9a070", "white": "#efe9da", "ink": "#23201f", "lip": "#a2644a", "text": {"pattern": "hieroglyphs/tomb wall", "scale": 0.05}}, parts, era="-2500--300", region="Egypt")


def set_on(part, x, y=0.257):
    """a part of a lid, drawn about the jar's own middle, set `x` along and `y` up; its `mirror` written out, the jar being off the item's middle"""
    at = part.get("at") or [0, 0, 0]
    places = [[*q, 0, 0, 0][:6] for q in (at if isinstance(at[0], list) else [at])]
    if part.get("mirror"): places += [[-a, b, c, -yaw, pitch, -roll] for a, b, c, yaw, pitch, roll in places]
    return {**{k: v for k, v in part.items() if k != "mirror"}, "at": [[a + x, b + y, *q] for a, b, *q in places]}


def mummy():
    body = [(-0.86, 0.075, 0.005, 0.2), (-0.83, 0.1, 0.0, 0.245), (-0.79, 0.098, 0.0, 0.235), (-0.74, 0.085, 0.01, 0.17), (-0.6, 0.095, 0.01, 0.165), (-0.4, 0.118, 0.006, 0.185), (-0.2, 0.15, 0.0, 0.21), (-0.05, 0.178, 0.0, 0.225), (0.08, 0.18, 0.0, 0.232), (0.25, 0.195, 0.0, 0.25), (0.42, 0.212, 0.0, 0.25), (0.52, 0.195, 0.004, 0.22), (0.575, 0.11, 0.025, 0.185), (0.62, 0.08, 0.035, 0.185), (0.68, 0.09, 0.02, 0.215), (0.75, 0.096, 0.015, 0.232), (0.82, 0.08, 0.03, 0.215), (0.86, 0.045, 0.06, 0.18)]
    def at(x):
        for (a, *p), (b, *q) in zip(body, body[1:]):
            if a <= x <= b: return [u + (v - u) * (x - a) / (b - a) for u, v in zip(p, q)]
    def wrap(x0, x1, step, grow):   # (the bandages: a band's breadth at a time, each lapping over the last by a cloth's thickness)
        out, x = [], x0
        while x < x1 - 1e-6:
            b = min(x1, x + step)
            for q, g in ((x + 0.0005, grow), (b, grow * 0.15)):
                hw, lo, hi = at(q); out.append([round(q, 4), round(hw + g, 4), round(lo, 4), round(hi + g, 4)])
            x = b
        return out
    M = {"mask": [1]}
    hoop = lambda id_, mat, x, w, g, **k: loft(id_, mat, [[q, at(q)[0] + g, max(0, at(q)[1] - 0.001), at(q)[2] + g] for q in (x - w / 2, x + w / 2)], round=1, seg=4, **k)
    top = lambda x, g=0.006: at(x)[2] + g
    def on(x, z):   # (a place on the breast, z across: where the crossed arms lie under the cloth)
        hw, lo, hi = at(x); return [x, round((lo + hi) / 2 + (hi - lo) / 2 * math.sqrt(1 - (z / hw) ** 2) - 0.004, 4), z]
    return item("Mummy", "graves", "AN EGYPTIAN MUMMY, lying on its back with the head to +x: the body seventy days in natron, oiled, and wound in several hundred metres of torn linen, a band at a time from the toes up, the arms crossed beneath the cloth on the breast, the whole held by a net of crossed tapes; `mask` 1 puts the cartonnage mask of the better burials over the head, gilt face, striped headcloth and broad collar. Made so from before 2600 BC into Roman times; fits inside furniture/sarcophagus",
        {"mask": {"pick": [0, 1, 1]}}, {"linen": {"pick": ["#c9b48a", "#bda57a", "#d2c19c"]}, "tape": {"pick": ["#8f5a3a", "#a58a5c"]}, "gold": "gold", "blue": "lapis", "stripe": "gilt", "white": "#efe9da", "ink": "#23201f", "red": "carnelian", "green": "faience-green"}, [
            loft("body", "linen", wrap(-0.86, 0.6, 0.07, 0.0055), round=1, seg=4, smooth=False), loft("head", "linen", wrap(0.6, 0.86, 0.04, 0.005), round=1, seg=4, when={"mask": [0]}),
            *[sweep(f"arm{i}", "linen", [on(0.1, s * 0.165), on(0.16, s * 0.12), on(0.25, s * 0.02), on(0.33, -s * 0.07)], radii=[0.03, 0.036, 0.034, 0.028], sides=8) for i, s in enumerate((-1, 1))],
            *[hoop(f"tape{i}", "tape", x, 0.022, 0.0075) for i, x in enumerate((-0.72, -0.56, -0.4, -0.22, -0.04, 0.12))], sweep("tapeDown", "tape", [[x, top(x, 0.0065), 0] for x in (-0.74, -0.6, -0.4, -0.2, -0.05, 0.1)], section=[0.0025, 0.024], up=[0, 1, 0], seg=2),
            # the mask: headcloth, its lappets, face, collar
            loft("headcloth", "blue", [[x, hw + 0.014, 0.0, hi + 0.012] for x, hw, lo, hi in body[-5:]] + [[0.885, 0.05, 0.03, 0.19]], round=1, seg=5, when=M), *[hoop(f"stripe{i}", "stripe", x, 0.011, 0.0165, when=M) for i, x in enumerate((0.64, 0.675, 0.71, 0.745, 0.78, 0.815))], loft("lappets", "blue", [[0.38, 0.035, 0.2, 0.262], [0.5, 0.04, 0.17, 0.258], [0.64, 0.036, 0.15, 0.232]], 0.008, seg=2, at=[0, 0, 0.082], mirror="z", when=M), box("lappetStripes", "stripe", [0.01, 0.004, 0.073], [[x, 0.262, 0.082] for x in (0.4, 0.43, 0.46)], mirror="z", when=M),
            sphere("face", "gold", 0.072, [0.735, 0.19, 0], sides=18, stretch=[1.16, 0.92, 0.9], when=M), sphere("nose", "gold", 0.011, [0.73, 0.2575, 0], sides=8, stretch=[1.5, 0.9, 0.8], when=M), sphere("eyes", "white", 0.011, [0.752, 0.2475, 0.026], sides=8, stretch=[0.65, 0.5, 1.3], mirror="z", when=M), sphere("pupils", "ink", 0.0062, [0.752, 0.2515, 0.026], sides=8, stretch=[1, 0.5, 1], mirror="z", when=M), box("brows", "blue", [0.005, 0.004, 0.032], [0.771, 0.2455, 0.027, 0, 14, 0], mirror="z", when=M), box("mouth", "red", [0.006, 0.005, 0.026], [0.702, 0.2505, 0], when=M), rod("beard", "blue", 0.009, [0.655, 0.235, 0], [0.585, 0.262, 0], 8, when=M),
            *[hoop(f"collar{i}", mat, x, 0.026, 0.01 + 0.0015 * i, when=M) for i, (x, mat) in enumerate(((0.3, "green"), (0.33, "gold"), (0.36, "red"), (0.39, "blue"), (0.42, "gold"), (0.45, "green")))],
            sphere("scarab", "green", 0.021, [0.2, 0.264, 0], sides=10, stretch=[1.25, 0.5, 0.9]),
        ], era="-2600-400", region="Egypt")


def cuneiform_tablet():
    return item("Cuneiform tablet", "tools/office", "A CLAY TABLET of Mesopotamia, a hand's breadth, filled on both sides with cuneiform: signs of short wedges pressed in the damp clay with the corner of a cut reed, in ruled lines from left to right, then dried in the sun -- an account of barley, a letter, a law, a tale of Gilgamesh; the stylus lies beside it. Written so from about 3200 BC for three thousand years. It leans on its small stand, its face to +z",
        {}, {"clay": {"pick": ["#b08a60", "#a67f58"]}, "writing": {"pattern": "signs/cuneiform"}, "reed": "reed", "stand": "oak-grey"}, [
            loft("tablet", "clay", [[-0.049, 0.008, 0.005, 0.12], [-0.045, 0.0125, 0.0015, 0.124], [0, 0.0155, 0, 0.1255], [0.045, 0.0125, 0.0015, 0.124], [0.049, 0.008, 0.005, 0.12]], 0.007, seg=3, at=[0, 0.0135, 0, 0, -14, 0]), *[plate(f"face{i}", "writing", [[-0.042, -0.056], [0.042, -0.056], [0.042, 0.056], [-0.042, 0.056]], 0.0012, [0, 0.0135 + 0.06275 * math.cos(math.radians(14)) + s * 0.0153 * math.sin(math.radians(14)), -0.06275 * math.sin(math.radians(14)) + s * 0.0153 * math.cos(math.radians(14)), 0 if s > 0 else 180, -14 * s, 0]) for i, s in enumerate((1, -1))],
            box("standFoot", "stand", [0.1, 0.012, 0.075], [0, 0.006, -0.012]), box("standLip", "stand", [0.1, 0.014, 0.006], [0, 0.018, 0.0225]), *[box(f"standArms{i}", "stand", [0.008, 0.075, 0.008], [s * 0.032, 0.045, -0.039, 0, -14, 0]) for i, s in enumerate((-1, 1))],
            rod("stylus", "reed", 0.004, [0.075, 0.004, 0.06], [0.105, 0.004, -0.07], 3),
        ], era="-3200-75", region="Mesopotamia")


def quipu():
    rnd, n, y = random.Random(11), 38, 0.92
    parts = [rod("posts", "wood", 0.022, [0.42, 0, 0], [0.42, 1.0, 0], 8, mirror="x"), box("feet", "wood", [0.06, 0.05, 0.36], [0.42, 0.025, 0], mirror="x"), rod("rail", "wood", 0.014, [-0.47, 0.97, 0], [0.47, 0.97, 0], 8), rod("primary", "cord", 0.006, [-0.38, y, 0.0], [0.38, y, 0.0], 6), rod("loops", "cord", 0.002, [0, y, 0.0], [0, 0.987, 0.0], 4, at=[[x, 0, 0] for x in (-0.37, -0.12, 0.12, 0.37)]), sphere("endKnot", "cord", 0.014, [0.385, y, 0], sides=8)]
    knots = {c: [] for c in "abcd"}
    for i in range(n):
        x = -0.35 + 0.7 * i / (n - 1) + (0.0 if (i // 6) % 2 else 0.004); L = rnd.uniform(0.42, 0.72); c = "abcd"[(i // 2 + i // 9) % 4]; z = 0.006 * (-1) ** i
        sway = rnd.uniform(-0.012, 0.012); at = lambda t: [x + sway * t * t, y - L * t, z]
        parts.append(sweep(f"pendant{i}", c, [[x, y + 0.007, 0], at(0.05), at(0.5), at(1)], r=0.0028, sides=4, seg=2))
        for group, t in enumerate((0.3, 0.55, 0.8)):   # (hundreds, tens and ones, each knot a unit, at the same height on every cord)
            for k in range(rnd.randint(0, 4)): knots[c].append([round(v, 4) for v in at(t * 0.42 / L + k * 0.011 / L)])
        if i % 5 == 2: parts.append(sweep(f"subsidiary{i}", "abcd"[(i + 1) % 4], [at(0.16), [x + 0.006, at(0.2)[1], z + 0.009], [x + 0.006, at(0.6)[1], z + 0.009]], r=0.0016, sides=4, seg=2))
    return item("Quipu", "tools/office", "THE QUIPU, the knotted record of the Incas, who ran an empire of ten million people without writing: from a main cord hang the pendants of spun cotton or llama wool in their colours, and on each the knots count in tens -- the ones lowest, then tens, then hundreds -- so many llamas, so much maize, so many households; side cords add to some. The quipucamayoc, its keeper, read it with eyes and fingers. It hangs on a bar",
        {}, {"wood": {"pick": ["oak-grey", "cedar"]}, "cord": "#b79a6b", "a": "#cdb88c", "b": {"pick": ["#7a4a2c", "#8d5a34"]}, "c": {"pick": ["#9a3a30", "#4a6a78"]}, "d": "#e2d6ba"}, [*parts, *[sphere(f"knots{c}", c, 0.0056, at, sides=6, stretch=[1, 0.9, 1]) for c, at in knots.items()]], era="700-1600", region="The Andes")


# ---- THE KITCHEN AND THE TABLE --------------------------------------------------------------------------------------
def sugarloaf():
    loaf = [[0, 0.0], [0.074, 0.0], [0.078, 0.006], [0.07, 0.1], [0.054, 0.22], [0.036, 0.32], [0.024, 0.36], [0.012, 0.378], [0, 0.382]]
    grip = lambda s: [[0.19 + s * d, 0.008, z] for d, z in ((0.045, 0.1), (0.036, 0.03), (0.012, -0.02), (-0.006, -0.045), (-0.02, -0.062), (-0.014, -0.088), (-0.002, -0.096))]
    return item("Sugarloaf and nippers", "food", "THE SUGARLOAF, in which all white sugar was sold until the cube came in the 1840s: the syrup poured into tall clay moulds and drained through the tip, the hard cone wrapped in blue paper to make it look the whiter; the household broke it with the iron sugar nippers that lie by it, and the bits are in the dish. In 1700 a luxury of the rich, by 1850 in every kitchen",
        {}, {"sugar": "#f0ece2", "broken": "#e4dfd3", "paper": {"pick": ["#3b5278", "#46608c"]}, "string": "hemp", "iron": "iron", "board": "oak", "dish": "pewter"}, [
            box("board", "board", [0.24, 0.02, 0.24], [-0.02, 0.01, 0]), lathe("loaf", "sugar", loaf, [-0.02, 0.02, 0], sides=24), lathe("paper", "paper", [[0.0795, 0.0], [0.0805, 0.007], [0.0725, 0.1], [0.0655, 0.15], [0.07, 0.158], [0.063, 0.153]], [-0.02, 0.0201, 0], sides=24, caps=False), ring("string", "string", 0.0768, 0.0016, [-0.02, 0.085, 0], sides=18),
            *[sweep(f"nipper{i}", "iron", grip(s), radii=[0.0048, 0.0045, 0.005, 0.006, 0.0055, 0.005, 0.003], sides=7) for i, s in enumerate((-1, 1))], lathe("rivet", "iron", [[0, 0], [0.009, 0], [0.007, 0.017], [0, 0.018]], [0.19, 0.0, -0.038], sides=10), box("spring", "iron", [0.003, 0.006, 0.055], [0.205, 0.008, 0.01, 28, 0, 0]),
            lathe("dish", "dish", shell([[0.035, 0], [0.04, 0.006], [0.068, 0.018]], 0.0025), [-0.21, 0, 0.03], sides=20), box("lumps", "broken", [0.022, 0.015, 0.018], [[-0.225, 0.0135, 0.03, 20, 0, 0], [-0.2, 0.0135, 0.045, 65, 0, 0], [-0.197, 0.0135, 0.018, -20, 0, 0], [-0.212, 0.0275, 0.03, 45, 8, 0]]),
        ], era="1100-1900", region="Europe and the Near East")


def wok():
    pan = [[0, 0], [0.03, 0.0006], [0.07, 0.007], [0.11, 0.024], [0.145, 0.052], [0.172, 0.088], [0.18, 0.102]]
    inner = [[max(0, r - 0.0012), y + 0.0022] for r, y in reversed(pan)]
    return item("Wok", "tableware", "THE WOK of the Chinese kitchen, since the Han cooks: a round-bottomed pan of thin hammered iron or steel, 36 cm, black with the seasoning of years, so that a handful of fuel heats its bottom fiercely and food is tossed up its cool sides; with the two ears of the south (`style` ears) or the one long handle of the north (handle); on its ring, the ladle-spatula in it",
        {"style": {"pick": ["ears", "handle"]}, "spatula": 1}, {"iron": {"pick": ["#2b2a29", "gunmetal"]}, "ring": "steel", "wood": {"pick": ["birch", "bamboo"]}, "steel": "steel"}, [
            lathe("ring", "ring", [[0.115, 0], [0.118, 0], [0.101, 0.05], [0.098, 0.05], [0.115, 0]], [0, 0, 0], sides=24, caps=False), lathe("pan", "iron", pan + [[0.181, 0.1035]] + inner, [0, 0.032, 0], sides=32, smooth=True),
            *[sweep(f"ear{i}", "iron", [[s * 0.174, 0.125, 0.04], [s * 0.2, 0.142, 0.032], [s * 0.212, 0.15, 0], [s * 0.2, 0.142, -0.032], [s * 0.174, 0.125, -0.04]], r=0.0052, sides=7, when={"style": "ears"}) for i, s in enumerate((-1, 1))], rod("socket", "iron", 0.012, [0.17, 0.122, 0], [0.24, 0.15, 0], 10, when={"style": "handle"}), lathe("handle", "wood", [[0.0135, 0], [0.0165, 0.03], [0.015, 0.11], [0.018, 0.17], [0, 0.18]], toward([0.235, 0.148, 0], [1, 0.4, 0]), sides=12, when={"style": "handle"}),
            rod("spatulaShaft", "steel", 0.004, [-0.05, 0.045, 0.02], [-0.16, 0.2, 0.14], 8, when={"spatula": [1]}), plate("spatulaBlade", "steel", [[-0.03, -0.035], [0.03, -0.035], [0.034, 0.01], [0.022, 0.03], [-0.022, 0.03], [-0.034, 0.01]], 0.0016, toward([-0.041, 0.046, 0.018], [-0.9, 0.55, 0.8]), when={"spatula": [1]}), lathe("spatulaGrip", "wood", [[0.007, 0], [0.01, 0.02], [0.0085, 0.08], [0.0105, 0.12], [0, 0.126]], toward([-0.155, 0.193, 0.1345], [-0.11, 0.155, 0.12]), sides=10, when={"spatula": [1]}),
        ], hold={"grip": [0.3, 0.17, 0], "axis": [1, 0.4, 0], "face": [0, 1, 0]}, era="-100-2030", region="China and east Asia")


def chopsticks():
    stick = lambda id_, z, yaw: [lathe(f"{id_}Body", "stick", [[0, 0], [0.0021, 0.0006], [0.0038, 0.16], [0.0044, 0.235], [0, 0.236]], [-0.1, 0.0155, z, yaw, 0, -91.5], sides=4, faceted=True), *[lathe(f"{id_}Band{i}", "band", [[0.0046, 0], [0.0046, w], [0.004, w]], [-0.1 + d * math.cos(math.radians(yaw)), 0.0155 - d * 0.0262, z - d * math.sin(math.radians(yaw)), yaw, 0, -91.5], sides=4, faceted=True, caps=False) for i, (d, w) in enumerate(((0.178, 0.004), (0.196, 0.03)))]]
    return item("Chopsticks", "tableware", "A PAIR OF CHOPSTICKS on their porcelain rest: two slim sticks a good hand long, square above so that they do not roll, tapering to the tips; bamboo or wood, lacquered with a gold band, or ivory for the rich. Cooks in China stirred with them by 1200 BC; as the table's own tool they spread with noodles and rice over the whole east of Asia. The tips lie to -x on the rest",
        {}, {"stick": {"pick": ["lacquer-red", "lacquer-black", "bamboo", "ivory"]}, "band": {"pick": ["gilt", "silver"]}, "rest": {"pick": ["faience-white", "faience-blue", "jade"]}}, [
            *stick("a", -0.0045, 1), *stick("b", 0.0065, -1.5), loft("rest", "rest", [[-0.026, 0.0045, 0, 0.0145], [-0.018, 0.0075, 0, 0.0125], [0, 0.0085, 0, 0.0088], [0.018, 0.0075, 0, 0.0125], [0.026, 0.0045, 0, 0.0145]], 0.003, seg=3, at=[-0.06, 0, 0.001, 90, 0, 0])],
        hold={"grip": [0.07, 0.01, 0], "axis": [-1, 0, 0], "face": [0, 1, 0]}, era="-1200-2030", region="China, Korea, Japan and Vietnam")


def cutlery():
    S_, H_ = {"style": "silver"}, {"style": "handled"}
    neck = lambda id_, x, z1: [sweep(id_, "metal", [[x, 0.006, 0.1], [x, 0.0065, 0.05], [x, 0.0085, 0.0], [x, 0.009, z1]], section=[0.0045, 0.0022], up=[0, 1, 0], radii=[1.5, 1.1, 0.75, 0.8], when=S_), loft(id_ + "Handle", "handle", [[0.025, 0.0055, 0.002, 0.0125], [0.06, 0.0065, 0.001, 0.013], [0.1, 0.0085, 0.0, 0.0145], [0.108, 0.006, 0.002, 0.0125]], 0.004, seg=2, at=[x, 0, 0, -90, 0, 0], when=H_), rod(id_ + "Rivets", "metal", 0.0016, [x, 0.011, 0], [x, 0.0148, 0], 8, at=[[0, 0, z] for z in (0.05, 0.085)], when=H_), sweep(id_ + "Tang", "metal", [[x, 0.007, 0.03], [x, 0.0085, 0.0], [x, 0.009, z1]], section=[0.0045, 0.0022], up=[0, 1, 0], when=H_)]
    tine = lambda dx: [[-0.05 + dx * 0.55, 0.0088, -0.028], [-0.05 + dx, 0.0055, -0.045], [-0.05 + dx, 0.0045, -0.072], [-0.05 + dx, 0.0085, -0.098]]
    return item("Knife, fork and spoon", "tableware", "KNIFE, FORK AND SPOON for one at the table, laid on the napkin: the round-ended knife, the four curved tines, the spoon; all of silver (`style` silver) or iron-bladed with riveted handles of bone or wood (handled). Everyone carried a knife and a spoon from antiquity; the fork came from Byzantium to Italy in the eleventh century, was laughed at in the north until after 1600, and made the knife's point needless",
        {"style": {"pick": ["silver", "handled"]}}, {"metal": {"pick": ["silver", "steel", "pewter"]}, "handle": {"pick": ["bone", "walnut", "horn", "ebony"]}, "napkin": {"pick": ["linen", "#b9c4cc", "#c98f7c"]}}, [
            box("napkin", "napkin", [0.19, 0.0035, 0.25], [0, 0.00175, 0]),
            *neck("fork", -0.05, -0.02), *[sweep(f"tine{i}", "metal", tine(dx), section=[0.0017, 0.0012], up=[0, 1, 0], radii=[1.3, 1, 1, 0.5]) for i, dx in enumerate((-0.0105, -0.0035, 0.0035, 0.0105))], loft("forkRoot", "metal", [[0.014, 0.0035, 0.0078, 0.0105], [0.028, 0.0095, 0.007, 0.0098], [0.042, 0.0122, 0.0048, 0.0076]], 0.0012, seg=1, at=[-0.05, 0, 0, 90, 0, 0]),
            *neck("knife", 0.0, 0.0), plate("knifeBlade", "metal", [[-0.006, 0.0], [0.0075, 0.0], [0.0095, 0.03], [0.0095, 0.09], [0.006, 0.108], [-0.001, 0.112], [-0.0065, 0.1]], 0.0017, [0, 0.009, 0.005, 0, -90, 0]),
            *neck("spoon", 0.05, -0.03), lathe("spoonBowl", "metal", [[0, 0], [0.008, 0.0008], [0.0145, 0.004], [0.0175, 0.0085], [0.0165, 0.0088], [0.0138, 0.005], [0.0075, 0.0021], [0, 0.0014]], [0.05, 0.0037, -0.053], sides=20, smooth=True, stretch=[1, 1, 1.45]),
        ], era="1600-2030", region="Europe and the world")


# ---- FEAST AND LEGEND -----------------------------------------------------------------------------------------------
def flagpole():
    H, x0, top = 6.2, 0.05, 6.02
    w3, yc = FW / 3, top - FH / 2
    # (the waves: three sails side by side, bellied by turns to one side and the other, each the cloth's own third of the picture)
    cloth = [{"id": f"cloth{i}", "type": "sail", "material": "cloth", "corners": [[-FW / 2 + w3 * i, FH / 2], [-FW / 2 + w3 * (i + 1), FH / 2], [-FW / 2 + w3 * (i + 1), -FH / 2], [-FW / 2 + w3 * i, -FH / 2]], "belly": b, "seg": 6} for i, b in enumerate((0.05, -0.075, 0.09))]
    return item("Flag on its pole", "furniture/street", "A FLAG ON ITS POLE, streaming toward +x: a cloth of 1.5 by 0.9 m on a tapering mast set in a stone foot, the halyard and its cleat, a gilt ball on top. `colourway` says which: the black flag of the pirates, the Hanse's and the Ottomans', Saint George's cross, the ragged cross of Burgundy, the Dannebrog, the thirteen stars, and the flags of a dozen nations, each a pattern of the family signs",
        {}, {"pole": {"pick": ["paint-white", "pine"]}, "stone": "limestone", "rope": "hemp", "ball": "gilt", "iron": "iron"}, [
            box("foot", "stone", [0.62, 0.22, 0.62], [0, 0.11, 0]), box("footTop", "stone", [0.42, 0.14, 0.42], [0, 0.29, 0]), lathe("pole", "pole", [[0.05, 0.36], [0.05, 1.2], [0.028, H], [0, H]], [0, 0, 0], sides=12), lathe("collar", "iron", [[0.05, 0], [0.07, 0], [0.07, 0.05], [0.05, 0.06]], [0, 0.36, 0], sides=12), sphere("ball", "ball", 0.06, [0, H + 0.045, 0], sides=14), rod("truck", "iron", 0.012, [0.0, H - 0.08, 0], [0.06, H - 0.08, 0], 8),
            rod("halyard", "rope", 0.004, [0.055, 1.12, 0], [0.05, H - 0.08, 0], 5), rod("halyardBack", "rope", 0.004, [0.055, 1.12, 0.016], [0.05, H - 0.08, 0.012], 5), box("cleat", "iron", [0.018, 0.14, 0.016], [0.062, 1.12, 0.005]), rod("hoist", "rope", 0.007, [x0 + 0.003, yc - FH / 2 - 0.04, 0], [x0 + 0.003, yc + FH / 2 + 0.04, 0], 6),
            *[{**q, "at": [x0 + FW / 2, yc, 0, 0, 0, -3]} for q in cloth]],
        era="1000-2030", region="everywhere") | {"colourways": {k: {"cloth": {"pattern": f"signs/{k}"}} for k in flags()}}


def ofrenda():
    rnd = random.Random(5)
    tiers = [(0.0, 0.62, 0.38), (-0.36, 1.0, 0.34), (-0.70, 1.36, 0.32)]   # (z of the middle, top, depth)
    W, parts, blooms = 1.7, [], {"orange": [], "yellow": [], "magenta": []}
    for i, (z, y, d) in enumerate(tiers):
        parts += [box(f"tier{i}", "cloth" if i % 2 else "white", [W - 0.1 * i, y, d], [0, y / 2, z]), box(f"runner{i}", "white" if i % 2 else "cloth", [W - 0.1 * i + 0.012, 0.012, d + 0.01], [0, y + 0.002, z]), box(f"paper{i}", "abc"[i], [0.2, 0.17, 0.003], [[x, y - 0.092, z + d / 2 + 0.006] for x in [(-3.5 + k) * 0.208 * (1 - 0.06 * i) for k in range(8)]]), box(f"cuts{i}", "hole", [0.035, 0.035, 0.0045], [[x + dx, y - 0.09 + dy, z + d / 2 + 0.006, 0, 0, 45] for x in [(-3.5 + k) * 0.208 * (1 - 0.06 * i) for k in range(8)] for dx, dy in ((0, 0.035), (-0.055, -0.02), (0.055, -0.02))])]
    bloom = lambda x, y, z, c=None: blooms[c or rnd.choice(("orange", "orange", "yellow"))].append([round(x, 3), round(y, 3), round(z, 3), rnd.randint(0, 90), 0, 0])
    for k in range(33):   # (the arch of marigolds over it all, the gate the dead come in by)
        a = math.pi * k / 32; bloom(-0.86 * math.cos(a), 1.3 + 0.95 * math.sin(a), -0.9 + 0.03 * (k % 2))
    for s in (-1, 1):
        for k in range(14): bloom(s * (0.86 + 0.02 * (k % 2)), 0.06 + k * 0.095, -0.9)
    for k in range(15): bloom(-0.78 + k * 0.111, 0.66, 0.13)
    for k in range(40): bloom(rnd.uniform(-0.4, 0.4) * (1.1 - 0.2 * (k / 40)), 0.02, 0.32 + k * 0.022)   # (the path of petals up to it)
    for x in (-0.66, 0.66): [bloom(x + rnd.uniform(-0.07, 0.07), 1.2 + rnd.uniform(0, 0.09), -0.36 + rnd.uniform(-0.05, 0.05), c) for c in ("magenta", "orange", "magenta", "yellow", "magenta")]
    candles = [(-0.5, 0.632, 0.08), (0.5, 0.632, 0.08), (-0.3, 1.012, -0.28), (0.3, 1.012, -0.28), (-0.6, 1.372, -0.62), (0.6, 1.372, -0.62)]
    skull = lambda id_, x, y, z: [sphere(f"{id_}Skull", "sugar", 0.05, [x, y + 0.058, z], sides=14, stretch=[0.92, 1, 1.05]), box(f"{id_}Jaw", "sugar", [0.052, 0.032, 0.045], [x, y + 0.016, z + 0.022]), sphere(f"{id_}Eyes", "a", 0.0125, [[x + s * 0.0185, y + 0.06, z + 0.0455] for s in (-1, 1)], sides=8, stretch=[1, 1, 0.5]), sphere(f"{id_}Nose", "hole", 0.006, [x, y + 0.041, z + 0.05], sides=6), box(f"{id_}Teeth", "hole", [0.002, 0.014, 0.002], [[x + d, y + 0.018, z + 0.045] for d in (-0.014, -0.005, 0.005, 0.014)]), sphere(f"{id_}Brow", "c", 0.006, [[x + d, y + 0.088 + h, z + 0.038 - h] for d, h in ((-0.016, 0), (0, 0.006), (0.016, 0))], sides=6)]
    frame = lambda id_, x, y, z, w, h: [box(f"{id_}Frame", "frame", [w, h, 0.02], [x, y + h / 2, z, 0, -8, 0]), box(f"{id_}Picture", "photo", [w - 0.04, h - 0.04, 0.02], [x, y + h / 2, z + 0.0015, 0, -8, 0]), sphere(f"{id_}Head", "face", 0.03, [x, y + h * 0.6, z + 0.009], sides=12, stretch=[0.85, 1.1, 0.25]), sphere(f"{id_}Hair", "hole", 0.034, [x, y + h * 0.645, z + 0.0055], sides=12, stretch=[0.9, 0.95, 0.24]), sphere(f"{id_}Shoulders", "coat", 0.052, [x, y + h * 0.27, z + 0.0115], sides=12, stretch=[1, 0.65, 0.16])]
    return item("Ofrenda", "household", "THE OFRENDA of the Mexican Day of the Dead, the first and second of November: an altar in steps set up at home for the family's dead to visit -- their photographs, candles to light the way, a glass of water for the thirst of the journey, salt, pan de muerto with its bones of dough, fruit, sugar skulls, rows of cut tissue paper that stir when they come, and everywhere the strong-smelling marigold, the cempasuchil: an arch of it for the gate, a path of its petals up from the door. Older than the conquest in its root",
        {}, {"white": "#efe9dd", "cloth": {"pick": ["#8c2f6b", "#a8363a", "#2f6a7a"]}, "a": "#c0397f", "b": "#e0a22c", "c": "#3f8f8a", "hole": "#2a2226", "orange": "#e2761b", "yellow": "#eeb022", "magenta": "#a02657", "wax": "ivory", "glassRed": "glass-red", "clay": "terracotta", "sugar": "#f2eee6", "crust": "crust", "glass": "glass-light", "water": "#c6d6da", "frame": {"pick": ["gilt", "walnut"]}, "photo": "#b8a685", "face": "#8f7656", "coat": "#4b3f33", "salt": "#f4f2ec", "apple": "apple-red", "orangeFruit": "orange", "banana": "#dcb73a", "wood": "pine", "leaf": "leaf"}, [
            *parts, sweep("archPole", "wood", [[0.86, 0, -0.92], [0.86, 1.3, -0.92], [0.61, 1.97, -0.92], [0, 2.25, -0.92], [-0.61, 1.97, -0.92], [-0.86, 1.3, -0.92], [-0.86, 0, -0.92]], r=0.02, sides=6), sweep("archLeaves", "leaf", [[0.86, 0.05, -0.91], [0.86, 1.3, -0.91], [0.61, 1.97, -0.91], [0, 2.25, -0.91], [-0.61, 1.97, -0.91], [-0.86, 1.3, -0.91], [-0.86, 0.05, -0.91]], r=0.045, sides=6),
            *[lathe(f"{c}Blooms", c, [[0, -0.02], [0.034, -0.01], [0.042, 0.012], [0.018, 0.033], [0, 0.034]], at, sides=6, faceted=True) for c, at in blooms.items()],
            lathe("vases", "clay", [[0, 0], [0.04, 0], [0.058, 0.05], [0.05, 0.11], [0.036, 0.145], [0.045, 0.165], [0.03, 0.165]], [[x, 1.01, -0.36] for x in (-0.66, 0.66)], sides=14), *frame("grandmother", 0, 1.372, -0.72, 0.24, 0.3), *frame("uncle", -0.33, 1.372, -0.72, 0.18, 0.23), *frame("sister", 0.33, 1.372, -0.72, 0.18, 0.23),
            lathe("candles", "wax", [[0, 0], [0.019, 0], [0.019, 0.12], [0.014, 0.123], [0, 0.118]], [list(c) for c in candles], sides=12), lathe("saucers", "clay", [[0, 0], [0.03, 0], [0.045, 0.012], [0.03, 0.006], [0, 0.005]], [list(c) for c in candles], sides=12), rod("wicks", "hole", 0.0015, [0, 0.115, 0], [0, 0.132, 0], 4, at=[list(c) for c in candles]),
            *skull("skullA", -0.14, 1.01, -0.27), *skull("skullB", 0.0, 1.01, -0.27), *skull("skullC", 0.14, 1.01, -0.27),
            # bread of the dead, fruit, water, salt
            lathe("breadPlates", "clay", [[0, 0], [0.06, 0], [0.115, 0.014], [0.1, 0.012], [0, 0.008]], [[x, 0.632, 0.0] for x in (-0.26, 0.26)], sides=18), lathe("bread", "crust", [[0, 0], [0.08, 0.002], [0.088, 0.02], [0.07, 0.045], [0.035, 0.058], [0, 0.061]], [[x, 0.641, 0.0] for x in (-0.26, 0.26)], sides=18, smooth=True), sweep("breadBones", "crust", [[-0.084, 0.03, 0], [-0.05, 0.06, 0], [0, 0.07, 0], [0.05, 0.06, 0], [0.084, 0.03, 0]], r=0.011, sides=6, at=[[x, 0.641, 0.0, a, 0, 0] for x in (-0.26, 0.26) for a in (45, 135)]), sphere("breadKnob", "crust", 0.021, [[x, 0.722, 0.0] for x in (-0.26, 0.26)], sides=10),
            lathe("fruitBowl", "clay", shell([[0.06, 0], [0.065, 0.01], [0.12, 0.05]], 0.008), [0, 0.632, 0.0], sides=18), sphere("oranges", "orangeFruit", 0.036, [[-0.05, 0.682, 0.02], [0.045, 0.682, 0.035], [0.0, 0.728, 0.0]], sides=12), sphere("apples", "apple", 0.034, [[0.045, 0.682, -0.045], [-0.03, 0.682, -0.055], [0.0, 0.68, 0.068]], sides=12),
            lathe("glass", "glass", shell([[0.025, 0], [0.034, 0.11]], 0.002), [0.63, 0.632, -0.05], sides=14), lathe("water", "water", [[0, 0.004], [0.0235, 0.004], [0.031, 0.09], [0, 0.09]], [0.63, 0.632, -0.05], sides=14), lathe("saltDish", "clay", shell([[0.03, 0], [0.05, 0.02]], 0.004), [-0.63, 0.632, -0.05], sides=14), lathe("salt", "salt", [[0, 0.004], [0.043, 0.016], [0, 0.042]], [-0.63, 0.632, -0.05], sides=14),
        ], markers=[{"role": "fire", "at": [x, y + 0.14, z], "data": {"r": 0.006, "h": 0.035, "candle": 1}} for x, y, z in candles], era="1750-2030", region="Mexico")


def bonfire():
    rnd = random.Random(9)
    poles = [rod(f"pole{i}", ("wood", "char", "bark")[i % 3], 0.05 + 0.02 * rnd.random(), turned(1.02 + 0.12 * rnd.random(), 27.7 * i, 0.03), turned(-0.16 - 0.06 * rnd.random(), 27.7 * i + 8, 1.9 + 0.5 * rnd.random()), 7) for i in range(13)]
    return item("Bonfire", "furniture/street", "THE BONFIRE of the feasts that turn the year -- Midsummer's and Saint John's eve, Beltane, Samhain, Easter, the fifth of November: poles and split logs leaned together as high as a person can reach over a heart of brushwood, the whole village round it, the young leaping over it when it has burned low. The name was a fire of bones. The fire's marker stands in its middle; ash and embers round the foot, stones to keep it in",
        {}, {"wood": {"pick": ["oak-grey", "pine"]}, "bark": "#5a4634", "char": "#1e1a18", "ash": "#8a8480", "ember": {"pick": ["#c8481c", "#d55a1e"]}, "stone": {"pick": ["#8b867c", "#777a78"]}, "twig": "#6b523a", "cut": "#c9a574"}, [
            lathe("ash", "ash", [[1.25, 0], [1.05, 0.022], [0.5, 0.06], [0, 0.09]], [0, 0, 0], sides=18), sphere("stones", "stone", 0.14, [[x, 0.04, z, 31 * i, 0, 0] for i, (x, z, _) in enumerate(even(18, 1.4))], sides=6, stretch=[1.25, 0.75, 0.9]), *poles,
            rod("logs", "char", 0.085, [-0.55, 0.13, 0], [0.55, 0.13, 0], 8, at=[[0, 0, 0.25, 20, 0, 0], [0, 0, -0.25, -10, 0, 0], [0.05, 0.17, 0, 95, 0, 0]]), rod("billets", "wood", 0.07, [0, 0.07, -0.3], [0, 0.07, 0.3], 7, at=[[*turned(1.75, a), a + 20, 0, 0] for i, a in enumerate((20, 31, 205))]), *[rod(f"twigs{i}", "twig", 0.011, [0.12, 0.05, 0], [0.62, 0.72, 0.1], 4, at=[[0, 0, 0, a + 7 * i, 0, 0] for a in range(0, 360, 40)]) for i in range(2)],
            lathe("embers", "ember", [[0, 0], [0.05, 0.005], [0.035, 0.035], [0, 0.045]], [[*turned(0.3 + 0.55 * rnd.random(), rnd.randint(0, 359), 0.045), rnd.randint(0, 90), 0, 0] for _ in range(26)], sides=5, faceted=True),
        ], markers=[{"role": "fire", "at": [0, 0.3, 0], "data": {"r": 0.75, "h": 2.3}}], era="-3000-2030", region="everywhere")


def turned(r, a, y=0.0):
    return [round(r * math.cos(math.radians(a)), 4), y, round(r * math.sin(math.radians(a)), 4)]


def table_round():
    R_, H, n = 2.75, 0.76, 24
    stools = even(25, 3.15, -90)                              # (the king's place at -z, the top of the painting)
    return item("Round Table", "furniture/table", "KING ARTHUR'S ROUND TABLE, at which no knight sat above another: as the one that has hung in the great hall of Winchester since the thirteenth century -- 5.5 m of oak on a heavy middle post and twelve legs, painted under Henry VIII in the Tudors' green and white, a field for each of the twenty-four knights, the names round the rim, the double rose in the middle and the king's own place under it all -- with five and twenty stools, the king's chair at -z. Told of first by Wace in 1155",
        {"stools": 1}, {"top": {"pattern": "signs/round table"}, "wood": "oak", "dark": "oak-grey", "cushion": "velvet-red", "gold": "gilt"}, [
            lathe("top", "top", [[R_ - 0.02, H], [0, H]], [0, 0, 0], sides=60, disc=R_, caps=False), lathe("rim", "wood", [[0, H - 0.085], [R_ - 0.03, H - 0.085], [R_, H - 0.07], [R_, H - 0.012], [R_ - 0.02, H - 0.0005], [R_ - 0.3, H - 0.006], [0, H - 0.006]], [0, 0, 0], sides=60),
            lathe("post", "wood", [[0.42, 0], [0.42, 0.1], [0.24, 0.16], [0.22, 0.5], [0.34, 0.6], [0.34, H - 0.08], [0, H - 0.08]], [0, 0, 0], sides=12, faceted=True), lathe("legs", "wood", [[0.075, 0], [0.075, 0.06], [0.05, 0.08], [0.062, 0.3], [0.045, 0.4], [0.068, 0.52], [0.068, H - 0.085], [0, H - 0.085]], [[x, 0, z] for x, z, _ in even(12, 1.95)], sides=10), box("beams", "dark", [1.9, 0.1, 0.09], [[0.98 * math.cos(math.radians(a)), H - 0.13, -0.98 * math.sin(math.radians(a)), a, 0, 0] for a in range(0, 360, 30)]),
            lathe("stoolSeats", "wood", [[0, 0.42], [0.17, 0.42], [0.18, 0.43], [0.18, 0.455], [0.165, 0.46], [0, 0.46]], [[x, 0, z] for x, z, _ in stools[1:]], sides=12, when={"stools": [1]}), *[rod(f"stoolLegs{k}", "dark", 0.019, [0.1, 0.425, 0], [0.17, 0, 0], 6, at=[[x, 0, z, 120 * k - a, 0, 0] for x, z, a in stools[1:]], when={"stools": [1]}) for k in range(3)],
            box("chairSeat", "wood", [0.62, 0.42, 0.5], [0, 0.21, -3.2], when={"stools": [1]}), box("chairCushion", "cushion", [0.56, 0.05, 0.46], [0, 0.445, -3.19], when={"stools": [1]}), plate("chairBack", "wood", [[-0.31, 0], [0.31, 0], [0.31, 1.25], [0.16, 1.42], [0, 1.6], [-0.16, 1.42], [-0.31, 1.25]], 0.05, [0, 0, -3.475], when={"stools": [1]}), box("chairArms", "wood", [0.06, 0.25, 0.46], [0.28, 0.545, -3.22], mirror="x", when={"stools": [1]}), box("chairHanging", "cushion", [0.46, 0.7, 0.012], [0, 0.86, -3.445], when={"stools": [1]}), sphere("finials", "gold", 0.035, [[x, y, -3.475] for x, y in ((-0.28, 1.28), (0, 1.62), (0.28, 1.28))], sides=10, when={"stools": [1]}),
        ], markers=[{"role": "seat", "at": [round(x, 3), 0.46, round(z, 3), round(-90 - a, 2)], "data": {"h": 0.46}} for x, z, a in stools], era="1150-1600", region="Britain")


def sword_in_stone():
    return item("Sword in the stone", "monuments", "THE SWORD IN THE STONE of Arthur's story: before a church in London one Christmas stood a great block of stone with an anvil of steel on it, and a naked sword thrust through both by the point; gold letters said that whoso pulled it out was rightwise born king of all England. Robert de Boron told it first about 1200; at San Galgano in Tuscany a real one of the 1180s is still in its rock. `open` draws it",
        {"open": 0, "anvil": {"pick": [0, 1]}}, {"rock": {"pick": ["#7f7d77", "#8a8375", "#6f7470"]}, "moss": {"pick": ["#5d6b3c", "#67733f"]}, "iron": "gunmetal", "gold": "gilt"}, [
            lathe("rock", "rock", [[0.72, 0], [0.76, 0.1], [0.66, 0.3], [0.56, 0.46], [0.42, 0.56], [0.2, 0.61], [0, 0.62]], [0, 0, 0, 12, 0, 0], sides=9, faceted=True, stretch=[1.15, 1, 0.9]), lathe("rockB", "rock", [[0.5, 0], [0.56, 0.12], [0.44, 0.34], [0.2, 0.44], [0, 0.45]], [[0.36, 0, 0.22, 40, 0, 0], [-0.42, -0.06, -0.14, 100, 0, 0]], sides=7, faceted=True), sphere("moss", "moss", 0.2, [[-0.42, 0.34, 0.24], [0.52, 0.36, 0.14], [0.0, 0.5, -0.32]], sides=8, stretch=[1.2, 0.3, 0.9]),
            box("anvilFoot", "iron", [0.3, 0.07, 0.22], [0, 0.64, 0], when={"anvil": [1]}), box("anvilWaist", "iron", [0.17, 0.09, 0.14], [0, 0.72, 0], when={"anvil": [1]}), box("anvilFace", "iron", [0.36, 0.09, 0.14], [-0.02, 0.805, 0], when={"anvil": [1]}), lathe("anvilHorn", "iron", [[0.055, 0], [0.045, 0.08], [0.022, 0.15], [0, 0.17]], [0.16, 0.802, 0, 0, 0, -84], sides=10, when={"anvil": [1]}),
            slide("drawn", [0, 0.95, 0], [use("sword", "weapons/longsword", [0, "1.28 + anvil * 0.23", 0, 0, 0, 180], {"bladeL": 0.95, "guardW": 0.24, "gripL": 0.22, "pommelStyle": "wheel"})]),
        ], era="1200-1500", region="Britain")


STONE = {"tools/hand-axe": hand_axe, "tools/stone-tools": stone_tools, "tools/cuneiform-tablet": cuneiform_tablet, "tools/quipu": quipu}
SPEAR = {"weapons/clovis-spear": clovis_spear}
GRAVES = {"furniture/canopic-jars": canopic_jars, "furniture/mummy": mummy}
TABLE = {"tableware/wok": wok, "tableware/chopsticks": chopsticks, "tableware/cutlery": cutlery}
FOOD = {"food/sugarloaf": sugarloaf}
STREET = {"furniture/flag": flagpole, "furniture/bonfire": bonfire, "furniture/ofrenda": ofrenda}
HALL = {"furniture/round-table": table_round}
LEGEND = {"monuments/sword-in-the-stone": sword_in_stone}

if __name__ == "__main__":
    write_signs()
    for group, after in ((STONE, "tools/scroll"), (SPEAR, "weapons/spear"), (GRAVES, "furniture/sarcophagus"), (TABLE, "tableware/frying-pan"), (FOOD, "food/cabbage-head"),
                         (STREET, "furniture/stocks"), (HALL, "furniture/trestle-table"), (LEGEND, "monuments/standing-stone")):
        publish(group, sys.argv[1:], after)
