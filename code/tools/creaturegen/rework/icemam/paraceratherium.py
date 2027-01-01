# PARACERATHERIUM (2026-12-21): EXTINCT -- the giant HORNLESS rhinoceros of Oligocene Asia (~34-23 million years ago), among
# the largest land mammals ever: ~4.8 m at the shoulder, 7.4 m long, ~15-20 t. Long slender legs (three-toed), a long
# thick neck carrying a SMALL, long, hornless head high, a PREHENSILE upper lip overhanging the lower jaw (a browser of
# treetops), two downward conical tusk-like upper incisors, small ears; wrinkled grey skin.
# Built from the white rhinoceros (rig and sculpt): scaled 1.6, horns, hump and folds gone, the legs lifted ~1.3 m, the
# trunk shortened, the neck drawn out up and forward (ilib.reach), the head smaller and turned level (ilib.tilt_head).
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "paraceratherium"
d = load("mammals/rhinoceros")
for k in ("variants", "_quality", "coats", "_coats", "extras"): d.pop(k, None)
S0 = 1.6
scale_def(d, S0)
d["tail"]["path"] = [[x * S0, y * S0] for x, y in d["tail"]["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
drop(d, "horn", "horn2", "hump", "neckFold", "neckFold2", "shoulderFold", "flankFold", "elbowFold", "^tailLock")

# ---- the build: long legs, a shorter deep trunk, the withers high
shorten(d, 0.9)
lift(d, 1.35, 1.15)
for s in shapes(d):
    if s.get("pat") == "bark": s["pat"] = "coarse"
    if ilib.part_of(s) in ("fore", "hind") and s.get("type") == "cone":
        s["ra"] = round(s["ra"] * 0.85, 4); s["rb"] = round(s["rb"] * 0.85, 4)
w = shape(d, "withers"); over(d, "withers", r=[w["r"][0], w["r"][1] * 1.25, w["r"][2]]); move(d, "withers", dy=0.1)

# ---- the long neck: the head carried up and forward, then turned level; a thick tapering neck tube in place of the ell
x0 = shape(d, "withers")["c"][0]; x1 = d["neck"][3]
ilib.reach(d, 1.0, 1.55, x0, x1)
ilib.tilt_head(d, 24)
head_scale(d, 0.8)
drop(d, "neck")
n = d["neck"]; wc = shape(d, "withers")["c"]
add(d, {"id": "neck", "type": "cone", "a": [round(wc[0] + 0.25, 4), round(wc[1] + 0.05, 4), 0], "b": [round(n[3] - 0.05, 4), round(n[4] - 0.05, 4), 0],
        "ra": 0.58, "rb": 0.34, "k": 0.2, "color": "@skin"}, after="withers")
add(d, {"id": "dewlap", "type": "ell", "c": [round((wc[0] + n[3]) / 2 + 0.1, 4), round((wc[1] + n[4]) / 2 - 0.3, 4), 0], "r": [0.5, 0.3, 0.3],
        "rot": [0, 0, 55], "k": 0.2, "color": "@skin"}, after="neck")

# ---- the head: long and narrow, no horns; the PREHENSILE upper lip drawn forward over a shorter lower jaw; two
#      small down-pointing incisor tusks under the lip
drop(d, "lip", "mouth")
fc = shape(d, "face"); tip = fc["b"]
over(d, "face", ra=round(fc["ra"] * 0.9, 4), rb=round(fc["rb"] * 0.72, 4))
grow(d, "skull", 1.0, 0.9, 0.85); grow(d, "jaw", 1.0, 0.85, 0.8); grow(d, "cheek", 0.9, 0.9, 0.8)
add(d, {"id": "upLip", "type": "ell", "bone": "head", "c": [round(tip[0] + 0.06, 4), round(tip[1] - 0.03, 4), 0], "r": [0.17, 0.13, 0.13],
        "rot": [0, 0, -30], "k": 0.06, "color": "@lip"}, after="face")
add(d, {"id": "lipTip", "type": "ell", "bone": "head", "c": [round(tip[0] + 0.17, 4), round(tip[1] - 0.15, 4), 0], "r": [0.08, 0.1, 0.09],
        "rot": [0, 0, -50], "k": 0.04, "color": "@lip"}, after="upLip")
add(d, {"id": "nostril", "type": "ell", "bone": "head", "c": [round(tip[0] + 0.12, 4), round(tip[1] + 0.03, 4), 0.07], "r": [0.035, 0.022, 0.02],
        "k": 0.01, "op": "sub", "color": "@lid", "mirror": True}, after="lipTip")
jw = shape(d, "jaw")
add(d, {"id": "chin", "type": "ell", "bone": "head", "c": [round(tip[0] - 0.12, 4), round(tip[1] - 0.2, 4), 0], "r": [0.16, 0.08, 0.1],
        "rot": [0, 0, -20], "k": 0.05, "color": "@skin"}, after="jaw")
add(d, ilib.horn("tusk", [[tip[0] - 0.02, tip[1] - 0.08, 0.06, 0.03], [tip[0] - 0.01, tip[1] - 0.16, 0.065, 0.025], [tip[0] + 0.0, tip[1] - 0.25, 0.065, 0.0]],
                 "@tusk", "head", up=[0, 0, 1], aspect=0.9))
drop(d, "nostril")       # (the rhino's)
ear_fin(d, 0.85, 0.85, 0.85)

d["c"].update({"body": "#7e766a", "skin": "#7e766a", "back": "#70685c", "belly": "#8a8276", "leg": "#6e665a", "dust": "#7a6e60",
               "lip": "#6a6258", "tusk": "#cfc4a8", "front": "#868074"})
d["sculpt"]["shade"] = {"back": 0.9, "belly": 0.9, "low": 0.85, "on": "@body"}
d["mount"] = {"h": 4.8, "speed": 1.3}
d["coats"] = [{"name": "grey"}, {"name": "grey"},
              {"name": "brown-grey", "body": "#7a6a5a", "skin": "#7a6a5a", "back": "#6a5a4c", "belly": "#867464"},
              {"name": "dark", "body": "#5e5850", "skin": "#5e5850", "back": "#524c44", "belly": "#6a645a"}]
d["_coats"] = "COATS: grey; brown-grey; dark"
d["young"] = {"s": 0.3, "n": 1, "side": 1.6, "hop": 0.03, "name": "paraceratherium calf"}
d["_about"] = ("PARACERATHERIUM (Paraceratherium transouralicum; 2026-12-21, code/tools/creaturegen/rework/icemam/paraceratherium.py, ilib.py): "
               "EXTINCT -- a giant hornless rhinoceros of Oligocene Asia, ~34 to ~23 million years ago (Mongolia, Kazakhstan, China, "
               "Pakistan); ~4.8 m at the shoulder, ~7.4 m long, among the largest land mammals ever. Built from the white rhinoceros at "
               "1.6: horns, hump and skin folds gone, the legs lifted ~1.3 m and slimmed (long, pillar-like, three-toed), the trunk "
               "shortened, a LONG thick neck (ilib.reach) carrying a small, long hornless head held level (ilib.tilt_head), a "
               "PREHENSILE upper lip overhanging a shorter lower jaw, two small down-pointing incisor tusks; plain wrinkled grey skin. "
               "Coats: grey, brown-grey, dark; young (the calf). Region: none (extinct; it lived in central Asia).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
