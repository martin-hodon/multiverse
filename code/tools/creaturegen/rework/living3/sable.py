# THE SABLE ANTELOPE (Hippotragus niger; 2026-12-21, rework/living3/sable.py). What makes it a sable, not an impala: BIG
# and HORSE-LIKE (1.35 m at the shoulder), a deep chest, a thick neck with a short ERECT MANE from the poll to the withers;
# the bull GLOSSY BLACK, the cow and young chestnut; the belly and the inside of the rump WHITE; a BLACK FACE with a WHITE
# STRIPE from above each eye down the side of the face to the muzzle, the muzzle sides and chin white; long narrow ears;
# the long ringed SCIMITAR HORNS (the bull's ~1.1 m along the curve): up from the brow and swept back in one great arc;
# a tufted tail. Base: the impala (deer frame and sculpt) at 1.45, made heavier.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bigmam"))
from bigC_lib import *        # noqa: F401,F403
from l3lib import check, face, index

PATH = "mammals/sable-antelope"
F = 1.45
S = 0.74 * F
d = load("mammals/impala")
d["name"] = "sable-antelope"
d["params"] = {"s": round(S, 4), "bulk": 1.05, "horns": True}
scale_sculpt(d["sculpt"], F)
d["shy"] = 10; d["graze"] = 1.0
drop(d, "tuft", "tailStripe", "rumpB", "rumpPatch", "gland", "horn0", "browW")

# ---- the HORSE-LIKE trunk and neck: deeper, broader, the neck thick
for i, (fx, fy, fz) in {"chest": (1.0, 1.12, 1.12), "girth": (1.0, 1.12, 1.12), "barrel": (1.0, 1.1, 1.1), "belly": (1.0, 1.08, 1.1),
                        "withers": (1.05, 1.25, 1.1), "rump": (1.05, 1.08, 1.1), "loin": (1.0, 1.08, 1.1), "haunch": (1.05, 1.08, 1.1),
                        "neck": (1.0, 1.3, 1.25), "neckBase": (1.05, 1.18, 1.15), "throat": (1.1, 1.2, 1.2)}.items():
    grow(d, i, fx, fy, fz)
move(d, "chest", 0, -0.02, 0); move(d, "girth", 0, -0.02, 0); move(d, "withers", 0, 0.02, 0)
d["neck"][6] = "0.2*s*bulk"; d["neck"][7] = "0.15*s*bulk"
# the head: longer, heavier (a horse-like face), the muzzle broad
cr = shape(d, "cranium")["c"]
for s in shapes(d):
    if s.get("bone") == "head":
        for k in ("c", "a", "b"):
            if k in s and s[k][0] > cr[0] + 0.02: s[k] = [s[k][0] + 0.04 * min(1, (s[k][0] - cr[0]) / 0.25), s[k][1] - 0.02 * min(1, (s[k][0] - cr[0]) / 0.25), s[k][2]]
for i in ("cranium", "jaw", "muzzle", "lip", "chin", "chinW"): grow(d, i, 1.12, 1.1, 1.15)
grow(d, "face", 1.15)
e = d["sculpt"]["eyes"]

# ---- the ERECT MANE: a short upright crest along the top of the neck to the withers
nk = shape(d, "neck"); th = math.radians(nk["rot"][2]); u = (math.cos(th), math.sin(th)); n = (math.sin(th), -math.cos(th))
a, b = nk["r"][0], nk["r"][1]
for i in range(8):
    s_ = -1.0 + 1.75 * i / 7
    p = [nk["c"][0] + u[0] * a * s_ - n[0] * b * 0.86, nk["c"][1] + u[1] * a * s_ - n[1] * b * 0.86]
    add(d, {"id": f"mane{i}", "type": "ell", "bone": "neck", "c": [round(p[0], 4), round(p[1], 4), 0], "r": [0.05, 0.032, 0.012],
            "rot": [0, 0, round(nk["rot"][2], 1)], "k": 0.012, "color": "@mane", "hair": 0.8})

# ---- the FACE: black, a white stripe from above each eye down the side of the face to the muzzle; the muzzle sides, chin white
fc = shape(d, "face"); mz = shape(d, "muzzle")
for j in range(11):
    t = j / 10
    p = [e["at"][0] - 0.01 + t * (mz["c"][0] - e["at"][0] - 0.01), e["at"][1] + 0.022 - t * (e["at"][1] - mz["c"][1] + 0.0), e["at"][2] * (1 - 0.35 * t) + 0.004]
    add(d, {"id": f"faceW{j}", "type": "ell", "op": "paint", "bone": "head", "c": [round(v, 4) for v in p], "r": [0.032, 0.016, 0.03],
            "rot": [0, 0, -28], "kc": 0.003, "color": "@white", "mirror": True})
add(d, {"id": "muzzleW", "type": "ell", "op": "paint", "bone": "head", "c": [round(mz["c"][0] - 0.01, 4), round(mz["c"][1] - 0.012, 4), round(mz["r"][2] * 0.8, 4)],
        "r": [0.05, 0.035, 0.03], "kc": 0.004, "color": "@white", "mirror": True})
for i in ("lip", "chin", "chinW"): over(d, i, color="@white")
for i in ("throatW", "throatW2"): over(d, i, color="@throat")

# ---- the SCIMITAR HORNS: up from the brow and back in one great arc, ringed, thick at the base
from hornlib import scimitar   # (living3/hornlib.py)
base = [round(e["at"][0] - 0.015, 4), round(e["at"][1] + 0.06, 4), 0.045]
add(d, {"id": "horn", "type": "horn", "bone": "head", "pts": scimitar(base, 1.05, 105, 215, 0.045, 0.07), "color": "@hornc", "mirror": True,
        "pat": "ridges", "bands": [[0.8, 1.0, "@hornTip"]], "fair": 0.015, "when": "horns"})

# ---- the tail: tufted, black
over(d, "tail", color="@tailc"); grow(d, "tail", 1.1, 1.4, 1.1)
tl = shape(d, "tail")
add(d, {"id": "tailTuft", "type": "ell", "bone": "tail", "c": [round(tl["c"][0] - 0.03, 4), round(tl["c"][1] - 0.13, 4), 0], "r": [0.04, 0.08, 0.04],
        "rot": [0, 0, -20], "k": 0.03, "color": "@tailc", "hair": 1})

d["colors"].update({"body": "#1c1816", "front": "#1c1816", "neck": "#1c1816", "head": "#181412", "muzzle": "#1a1614", "back": "#141110",
                    "belly": "#efe8dc", "upleg": "#1c1816", "leg": "#201a18", "limb": "#1e1916", "throat": "#1c1816", "throatW": "#1c1816",
                    "ear": "#4a3020", "earIn": "#e8dccc", "earTip": "#141010", "mane": "#120f0e", "tailc": "#121010", "patch": "#efe8dc",
                    "hornc": "#2a2420", "hornTip": "#3e3630", "white": "#f2ede4", "chin": "#f2ede4"})
d["sculpt"].pop("shade", None)   # (the impala's countershade's `low` tone turned the black legs white: the belly is painted instead)
bl = shape(d, "belly")
add(d, {"id": "bellyW", "type": "ell", "op": "paint", "c": [round(bl["c"][0] + 0.02, 4), round(bl["c"][1] - bl["r"][1] * 0.9, 4), 0.0],
        "r": [round(bl["r"][0] * 0.9, 4), 0.05, 0.5], "kc": 0.03, "color": "@belly"})
d["coats"] = [{"name": "black bull"}, {"name": "black bull"}, {"name": "dark brown", "body": "#3a2618", "front": "#3a2618", "neck": "#3a2618", "upleg": "#3a2618", "limb": "#3a2618", "leg": "#3a2618", "back": "#2e1e14"}]
d["variants"] = {"cow": {"scale": 0.92, "colors": {"body": "#6e3a1e", "front": "#6e3a1e", "neck": "#6a381c", "upleg": "#6a381c", "limb": "#6a381c",
                                                    "leg": "#5a3018", "back": "#5e3018", "head": "#4a2a18", "muzzle": "#3e2414", "throat": "#6a381c",
                                                    "throatW": "#6a381c", "mane": "#4a2614", "tailc": "#3a2010"}}}
d["_variants"] = "VARIANTS: `cow` -- chestnut, a little smaller, the horns as the bull's (shorter in life)"
d["sculpt"]["_about"] = "the sable antelope, from the impala's sculpt at 1.45 (rework/living3/sable.py)"
d["sculpt"]["mesh"]["tris"] = [9000, 2600]; d["sculpt"]["mesh"]["focus"] = {"head": 5}
d["_about"] = ("THE SABLE ANTELOPE (Hippotragus niger; 2026-12-21, code/tools/creaturegen/rework/living3/sable.py): from the impala (deer frame "
               "and sculpt) at 1.45, made horse-like -- 1.35 m at the shoulder, a deep chest, a thick neck with a short erect black mane; "
               "the bull glossy black, the belly white; a black face with a white stripe from above each eye down to the muzzle, the "
               "muzzle and chin white; long narrow ears; the long ringed SCIMITAR horns swept back in one arc; a tufted black tail. "
               "Coats: black bull, dark brown. Variant `cow`: chestnut. Written whole by its script.")
save(PATH, d)
index("creatures/" + PATH, "creatures/mammals/")
check("creatures/" + PATH)
if "--shot" in sys.argv:
    face("creatures/" + PATH, "sable-antelope", e["at"][0] + 0.05, e["at"][1] + 0.05, 0.85, views="side,q")
