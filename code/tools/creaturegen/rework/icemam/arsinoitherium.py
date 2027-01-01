# ARSINOITHERIUM zitteli (2026-12-21): EXTINCT -- an embrithopod of the late Eocene / early Oligocene of North Africa
# (Fayum, Egypt; ~36-30 million years ago), rhinoceros-like but nearer the elephants and hyraxes: ~1.8 m at the shoulder,
# ~3 m long. Two HUGE conical bony horns side by side over the nose, joined at their base, rising forward and up (skin-
# covered, not keratin), and two small knob horns behind them over the eyes; short pillar legs with five-toed feet; a
# short tail; plain wrinkled grey-brown skin.
# Built from the white rhinoceros (rig and sculpt) at 1.0: horns, hump and folds replaced, the head held a little higher.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "arsinoitherium"
d = load("mammals/rhinoceros")
for k in ("variants", "_quality", "coats", "_coats", "extras"): d.pop(k, None)
d["name"] = NAME
d["sculpt"].pop("_about", None)
drop(d, "horn", "horn2", "neckFold2", "flankFold", "shoulderFold", "^tailLock")
for s in shapes(d):
    if s.get("pat") == "bark": s["pat"] = "coarse"
lift(d, 0.12, 0.1)
w = shape(d, "hump"); over(d, "hump", r=[w["r"][0] * 1.1, w["r"][1] * 0.6, w["r"][2]]); move(d, "hump", dy=-0.12)
ilib.tilt_head(d, 14)
head_scale(d, 0.95)
grow(d, "skull", 1.0, 0.92, 0.95)
# ---- the HORNS, set in the head's final frame: the face cone's line gives "forward along the nose"
fc = shape(d, "face"); A, B = fc["a"], fc["b"]
ax = ilib.nrm(ilib.sub(B, A))                          # (along the face, down toward the nose)
upn = [-ax[1], ax[0], 0]                               # (the face's up, perpendicular)
if upn[1] < 0: upn = [-upn[0], -upn[1], 0]
def P(t, h, z):                                         # (t along the face from A, h up off its line, z out)
    q = [A[0] + ax[0] * t + upn[0] * h, A[1] + ax[1] * t + upn[1] * h, z]; return q
# (the big pair: rooted over the nose, rising steeply forward-up, diverging a little, ~.75 m)
L = math.dist(A[:2], B[:2])
hp = [(0.5, 0.12, 0.06, 0.14), (0.58, 0.3, 0.075, 0.13), (0.7, 0.52, 0.095, 0.105), (0.82, 0.7, 0.11, 0.075), (0.9, 0.82, 0.12, 0.045), (0.94, 0.89, 0.125, 0.02), (0.96, 0.92, 0.127, 0.0)]
add(d, ilib.horn("horn", [P(t * L, h, z) + [r] for t, h, z, r in hp], "@horn", "head", up=[0, 0, 1], aspect=0.85, tip="@hornTip", tipAt=0.75, fair=0.07))
add(d, {"id": "hornWeb", "type": "ell", "bone": "head", "c": [round(v, 4) for v in P(0.6 * L, 0.24, 0)], "r": [0.12, 0.17, 0.08], "rot": [0, 0, round(math.degrees(math.atan2(upn[1], upn[0])) - 90 + 20, 1)],
        "k": 0.06, "color": "@horn"})
# (the small pair: low knobs over the eyes, leaning back)
sp = [(0.14, 0.1, 0.12, 0.09), (0.13, 0.24, 0.14, 0.07), (0.1, 0.36, 0.155, 0.04), (0.07, 0.42, 0.16, 0.0)]
add(d, ilib.horn("horn2", [P(t * L, h, z) + [r] for t, h, z, r in sp], "@horn", "head", up=[0, 0, 1], aspect=0.9, fair=0.04))
ear_fin(d, 0.8, 0.8, 0.8)

d["c"].update({"body": "#6e655a", "skin": "#6e655a", "back": "#625a50", "belly": "#7a7064", "leg": "#605850", "dust": "#74685a",
               "horn": "#6a6156", "hornTip": "#8a8070", "front": "#766c60"})
d["sculpt"]["shade"] = {"back": 0.9, "belly": 0.9, "low": 0.85, "on": "@body"}
d["mount"] = {"h": 1.9, "speed": 1.3}
d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"},
              {"name": "dusty", "body": "#857664", "skin": "#857664", "back": "#766856", "belly": "#908270"},
              {"name": "dark", "body": "#544c44", "skin": "#544c44", "back": "#48423a", "belly": "#5e564c"}]
d["_coats"] = "COATS: grey-brown; dusty; dark"
d["young"] = {"s": 0.3, "n": 1, "side": 1.6, "hop": 0.03, "name": "arsinoitherium calf"}
d["_about"] = ("ARSINOITHERIUM zitteli (2026-12-21, code/tools/creaturegen/rework/icemam/arsinoitherium.py, ilib.py): EXTINCT -- an "
               "embrithopod (nearer the elephants and hyraxes than the rhinos) of North Africa, the late Eocene to early Oligocene, "
               "~36 to ~30 million years ago (the Fayum of Egypt); ~1.8 m at the shoulder, ~3 m long. Built from the white "
               "rhinoceros: the keratin horns replaced by TWO HUGE conical bony horns side by side over the nose, joined at the "
               "base and rising forward and up (~.75 m), and two small knob horns behind them over the eyes; the head held a "
               "little higher, the hump lowered, the legs a little longer; plain wrinkled grey-brown skin. Coats: grey-brown, "
               "dusty, dark; young (the calf). Region: none (extinct; it lived in North Africa).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
