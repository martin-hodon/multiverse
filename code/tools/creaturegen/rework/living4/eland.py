# THE COMMON ELAND (Taurotragus oryx; 2026-12-21, rework/living4/eland.py), reshaped from the greater kudu (living3/
# kudu.py: the impala's deer frame and sculpt at 1.55) the way the kudu was from the impala. What makes it an eland and
# not a kudu: the LARGEST antelope and OX-LIKE -- 1.6 m at the shoulder, a heavy deep body, a HUMP of muscle over the
# shoulders, the legs comparatively short; a big pendulous DEWLAP from the throat to the chest, a TUFT of dark hair at its
# front; HORNS in BOTH sexes, nearly STRAIGHT, swept back in line with the face and TIGHTLY TWISTED (a keel spiralling
# round them; the bull's ~65 cm, thick); a mat of dark hair on the bull's FOREHEAD; SMALL narrow ears; TAWNY fawn (the old
# bull grey-blue), a few thin faint WHITE STRIPES on the forequarters and flank, a BLACK CREST down the neck and spine, a
# dark garter on the back of each foreleg above the knee; a cow-like tail ending in a BLACK TUFT.
# Variant `cow`: .8, slimmer, a smaller dewlap, the horns slimmer (the same shapes: one horn set).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
L3 = os.path.join(HERE, "..", "living3")
sys.path.insert(0, HERE); sys.path.insert(0, L3); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403  (load, shapes, shape, grow, move, over, add, drop, save, scale_sculpt ...)
from hornlib import spiral_horn   # noqa: E402  (living3/hornlib.py)
import l4lib   # noqa: E402
l4lib.OUT = "/home/martin/store/apps/multiverse/temp/shots/living5/"

PATH = "mammals/eland"
G = 1.1                     # (over the kudu's size)
d = load("mammals/greater-kudu")
d["name"] = "eland"
d["params"] = {"s": round(d["params"]["s"] * G, 4), "bulk": 1.0, "horns": True}
scale_sculpt(d["sculpt"], G)
d["shy"] = 12; d["graze"] = 0.85
drop(d, *[s["id"] for s in shapes(d) if s["id"].startswith(("chev", "cheekSpot", "fringe"))], "horn", "spineLine")
drop(d, *[f"stripe{i}" for i in (0, 7, 8)])

# ---- OX-LIKE: the body heavier and deeper, the hump over the shoulders, the neck thicker
for i, g in (("chest", (1.02, 1.12, 1.15)), ("barrel", (1.0, 1.12, 1.15)), ("girth", (1.0, 1.15, 1.12)), ("loin", (1.0, 1.06, 1.12)),
             ("rump", (1.0, 1.05, 1.1)), ("haunch", (1.0, 1.05, 1.1)), ("belly", (1.0, 1.15, 1.12)), ("neck", (1.0, 1.15, 1.15)),
             ("neckBase", (1.0, 1.1, 1.12)), ("breast", (1.05, 1.1, 1.1))):
    grow(d, i, *g)
move(d, "belly", 0, -0.06, 0); move(d, "girth", 0, -0.05, 0); grow(d, "chest", 1.0, 1.08, 1.0); move(d, "chest", 0, -0.03, 0)
grow(d, "withers", 1.05, 1.55, 1.2); move(d, "withers", 0.02, 0.05, 0)
for s in shapes(d):                       # (stouter shanks under the weight)
    if s.get("type") == "cone" and s["id"] in ("cannon", "hcannon", "fetlock", "hfetlock", "pastern", "hpastern", "tendon", "htendon", "forearm", "gaskin"):
        s["ra"] = round(s["ra"] * 1.15, 5); s["rb"] = round(s["rb"] * 1.15, 5)
# ---- the head: broader, the face shorter than the kudu's; the bull's dark FOREHEAD MAT
grow(d, "face", 1.0, 1.1, 1.12); grow(d, "cranium", 1.05, 1.05, 1.1)
cr = shape(d, "cranium"); fc = shape(d, "face")
add(d, {"id": "brush", "type": "ell", "bone": "head", "c": [round(fc["a"][0] + 0.035, 4), round(fc["a"][1] + fc["ra"] * 0.85, 4), 0],
        "r": [0.06, 0.03, 0.05], "rot": [0, 0, -28], "k": 0.015, "color": "@brush", "hair": 1})
# ---- SMALL narrow ears (the kudu's big round ones shrunk about their roots)
for s in shapes(d):
    if s.get("type") == "fin" and s.get("id") == "ear":
        r0 = [(s["root"][0][j] + s["root"][1][j]) / 2 for j in range(3)]
        s["edge"] = [[round(r0[j] + (p[j] - r0[j]) * (0.62 if j else 0.5), 5) for j in range(3)] for p in s["edge"]]
        s["tipAt"] = 0.95
# ---- the HORNS: nearly straight, back in line with the face, a tight keeled twist (a helix of small radius round the line)
base = [cr["c"][0] + 0.045, cr["c"][1] + 0.08, 0.045]
pts = spiral_horn(base, [-0.62, 0.78, 0.1], 0.68, 2.0, lambda t: 0.012 * (1 - t) + 0.003, 0.05)
add(d, {"id": "horn", "type": "horn", "bone": "head", "pts": pts, "color": "@hornc", "mirror": True, "pat": "ridges",
        "bands": [[0.55, 1.0, "@hornTip"]], "fair": 0.014})
# ---- the DEWLAP: a thin pendulous fold hanging under the neck from the throat to the chest, deepest in the middle;
# a tuft of dark hair at its front
nk = shape(d, "neck"); th = math.radians(nk["rot"][2]); u = (math.cos(th), math.sin(th)); n = (math.sin(th), -math.cos(th))
a, b = nk["r"][0], nk["r"][1]
for i in range(6):
    s_ = -0.95 + 1.5 * i / 5
    p = [nk["c"][0] + u[0] * a * s_ + n[0] * b * 0.7, nk["c"][1] + u[1] * a * s_ + n[1] * b * 0.7]
    L = 0.08 + 0.15 * ((i + 1) / 6) ** 0.8
    add(d, {"id": f"dewlap{i}", "type": "ell", "bone": "neck", "c": [round(p[0] + 0.01, 4), round(p[1] - L * 0.75, 4), 0], "r": [0.08, round(L, 4), 0.022],
            "rot": [0, 0, -6], "k": 0.016, "color": "@dewlap"})
p = [nk["c"][0] + u[0] * a * 0.5 + n[0] * b * 0.9, nk["c"][1] + u[1] * a * 0.5 + n[1] * b * 0.9]
add(d, {"id": "dewTuft", "type": "ell", "bone": "neck", "c": [round(p[0] + 0.02, 4), round(p[1] - 0.06, 4), 0], "r": [0.035, 0.07, 0.03], "rot": [0, 0, -15],
        "k": 0.012, "color": "@brush", "hair": 1})
for i in ("lip", "chin", "chinW"): over(d, i, color="@muzzle")
# ---- the stripes faint; the crest black; the dark garter behind each foreleg above the knee
for s in shapes(d):
    if s["id"].startswith("stripe"): s["r"] = [s["r"][0] * 0.7, s["r"][1] * 0.9, s["r"][2]]
fa = shape(d, "forearm")
add(d, {"id": "garter", "type": "ell", "op": "paint", "bone": "legFLl", "c": [round(fa["a"][0] - 0.04, 4), round(fa["a"][1] * 0.35 + fa["b"][1] * 0.65, 4), fa["a"][2]],
        "r": [0.03, 0.06, 0.035], "kc": 0.006, "color": "@black", "mirror": True})
# ---- the tail: longer, cow-like, the end a black tuft
grow(d, "tail", 0.8, 1.35, 0.8); move(d, "tail", 0, -0.06, 0)
tl = shape(d, "tail")
over(d, "tailTip", c=[round(tl["c"][0] - 0.05, 4), round(tl["c"][1] - tl["r"][1] * 0.85, 4), 0], r=[0.05, 0.08, 0.05])
add(d, {"id": "tuft", "type": "ell", "bone": "tail", "c": [round(tl["c"][0] - 0.06, 4), round(tl["c"][1] - tl["r"][1] * 1.05, 4), 0], "r": [0.04, 0.08, 0.04],
        "rot": [0, 0, -20], "k": 0.015, "color": "@black", "hair": 1})
d["colors"].update({"body": "#b8956c", "front": "#b8956c", "neck": "#ae8b64", "head": "#a8845c", "muzzle": "#8a6c4c", "back": "#a8865e", "upleg": "#ae8c66",
                    "limb": "#b8956c", "leg": "#a4835e", "belly": "#cdb698", "throat": "#ae8b64", "ear": "#a8845c", "earTip": "#5a4636",
                    "stripe": "#d6c6aa", "dewlap": "#a8845e", "crest": "#2a221c", "brush": "#3a2c22", "hornc": "#3e342a", "hornTip": "#2a241e", "tail": "#a8865e",
                    "black": "#1a1612", "white": "#e8e0d0"})
d["coats"] = [{"name": "tawny"}, {"name": "tawny"},
              {"name": "grey-blue (old bull)", "body": "#8a8478", "front": "#867e72", "neck": "#7a7266", "head": "#7a6e60", "back": "#7c766c", "upleg": "#827a6e",
               "limb": "#8a8478", "leg": "#867e72"},
              {"name": "red (Lord Derby's)", "body": "#a8724a", "front": "#a8724a", "neck": "#2e2620", "head": "#94643e", "back": "#9a6842", "upleg": "#a06c46",
               "limb": "#a8724a", "stripe": "#f0e8dc"}]
d["variants"] = {"cow": {"scale": 0.82, "params": {"bulk": 0.88}, "colors": {"body": "#c49c70", "front": "#c49c70", "limb": "#c49c70", "neck": "#ba9468",
                                                                                "back": "#b48e64", "brush": "#a8845c"}}}
d["_variants"] = "VARIANTS: `cow` -- .82, slimmer, warmer fawn, no dark forehead mat (the horns the same shapes, scaled)"
d["sculpt"]["_about"] = "the common eland, from the greater kudu's sculpt (the impala's at 1.55) at 1.1 (rework/living4/eland.py)"
d["sculpt"]["mesh"]["focus"] = {"head": 4}
d["_about"] = ("THE COMMON ELAND, Taurotragus oryx (2026-12-21, code/tools/creaturegen/rework/living4/eland.py): reshaped from the greater kudu "
               "(the impala's deer frame and sculpt) at 1.1 -- the largest antelope, 1.6 m at the shoulder, OX-LIKE: a heavy deep body, a "
               "HUMP over the shoulders, stout legs; a big pendulous DEWLAP from the throat to the chest with a dark tuft at its front; "
               "nearly STRAIGHT HORNS swept back in line with the face, TIGHTLY TWISTED (both sexes); the bull's dark FOREHEAD MAT; small "
               "narrow ears; TAWNY, a few faint white stripes on the forequarters and flank, a BLACK CREST down the neck and back, a dark "
               "garter behind each foreleg; a cow-like tail with a BLACK TUFT. Coats: tawny, grey-blue (old bull), red (the giant / Lord "
               "Derby's eland, a black neck). Variant `cow` (.82, slimmer). Region: none of the fauna regions (the savanna and "
               "woodland of East and southern Africa).")
save(PATH, d)
e = d["sculpt"]["eyes"]
l4lib.finish("creatures/" + PATH, "creatures/mammals/", head=(e["at"][0] + 0.06, e["at"][1] + 0.04, 0.85))
