# DEINOTHERIUM (Deinotherium giganteum, the "terrible beast"; 2026-12-20, rework/icemam/deinotherium.py, ilib.py): EXTINCT --
# a proboscidean of its own family (not an elephant: the deinotheres split off very early), Miocene and Pliocene Europe,
# Africa and southern Asia, ~10 to ~1 million years ago (the African D. bozasi the last). One of the largest land mammals
# ever: a bull ~3.6-4 m at the shoulder, 8-12 t, on LONG, comparatively slender legs (a long-striding browser of open
# woodland), the body short for its height; a rather small, LOW, FLAT head; NO upper tusks -- the TUSKS are in the LOWER
# JAW, whose front end is bent sharply DOWN, and they curve DOWN AND BACK toward the chest like two hooks (used to strip
# bark and pull down branches); a SHORT trunk (shorter than an elephant's, ~to the knees in today's reconstructions --
# its nasal opening shows it was there but not long); moderate ears; sparsely haired grey-brown skin.
# Base: the African elephant (its rig and sculpt) at 1.12, the legs .3 m longer, the forehead flattened, the ears at .48,
# the upper tusks and their sheaths gone, the trunk at .55 of its reach, a down-bent MANDIBLE (a chin ell) carrying the
# two lower tusks (`horn`s curving down and back). Coats: grey-brown, reddish dust, dark; the cow (smaller, slighter
# tusks); young.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa  (dlib: load, scale_def, shape, over, add, drop, grow, save ...)
import ilib

S = 1.12
d = load("mammals/elephant")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
scale_def(d, S)
d["tail"]["path"] = [[x * S, y * S] for x, y in d["tail"]["path"]]
for e in d["extras"]:
    if "raw" in e and "size" in e["raw"]:
        z = e["raw"]["size"]
        for k in ("a", "b", "c"): z[k] = [v * S for v in z[k]]
        z["r"] *= S
d["name"] = "deinotherium"
d["mount"] = {"h": 4.2, "speed": 1.4}
d["sculpt"].pop("_about", None)

# ---- the build: tall on long legs, the body short for its height
ilib.shorter_legs(d, -0.3)
ilib.longer(d, 0.94)
for i, f in (("arm", 0.9), ("forearm", 0.9), ("wrist", 0.92), ("thigh", 0.9), ("shank", 0.9)):
    grow(d, i, f)          # (slenderer columns)
move(d, "rump", dy=-0.05)

# ---- the head: low and flat, the forehead without the elephant's dome
fh = shape(d, "forehead"); over(d, "forehead", r=[fh["r"][0] * 1.05, fh["r"][1] * 0.8, fh["r"][2] * 0.9], rot=[0, 0, -30]); move(d, "forehead", dy=-0.12)
move(d, "temple", dy=-0.1)
sk = shape(d, "skull"); over(d, "skull", r=[sk["r"][0] * 1.12, sk["r"][1] * 0.68, sk["r"][2] * 0.92], rot=[0, 0, -6]); move(d, "skull", dy=-0.12)
move(d, "forehead", dy=-0.14); move(d, "temple", dy=-0.16)
grow(d, "forehead", 1.0, 0.6, 1.0); grow(d, "temple", 1.0, 0.7, 1.0); move(d, "forehead", dy=-0.08, dx=-0.04)
move(d, "trunkRoot", dy=-0.08)
# the whole head a little smaller (.88 about the back of the skull: the deinothere's head is small for its size)
sk = shape(d, "skull"); piv = [sk["c"][0] - sk["r"][0] * 0.9, sk["c"][1], 0]
hs = lambda p: [piv[i] + (p[i] - piv[i]) * 0.88 for i in range(3)]
ilib.transform(d, {"head": hs}, radius={"head": 0.88})
# no upper tusks
drop(d, "tusk", "sheath")
d["extras"] = [e for e in d["extras"] if e.get("id") != "tusk"]
# moderate ears: the fin and the rig's ear triangles at .48
ear = shape(d, "ear")
rm = [(ear["root"][0][i] + ear["root"][1][i]) / 2 for i in range(3)]
sh = lambda p: [rm[i] + (p[i] - rm[i]) * 0.48 for i in range(3)] + list(p[3:])
ear["root"] = [sh(p) for p in ear["root"]]; ear["edge"] = [sh(p) for p in ear["edge"]]
ear["thick"] *= 0.8; ear["fair"]["r"] *= 0.8
for e in d["extras"]:
    if "raw" in e and e["raw"]["id"].startswith("ear"):
        z = e["raw"]["size"]; a = z["a"]
        for k in ("b", "c"): z[k] = [a[i] + (z[k][i] - a[i]) * 0.48 for i in range(3)]
        z["r"] *= 0.8
# the SHORT, THICK trunk (round 2: shorter still): its points pulled toward the root -- the tip about at the chin's bend
tr = shape(d, "trunk"); r0 = list(tr["pts"][0])
# (drawn afresh: a thick tube hanging just forward of the chin, its tip about level with the tusks' roots)
TP = [[0.0, 0.0, 0.26], [0.1, -0.22, 0.23], [0.17, -0.44, 0.2], [0.21, -0.62, 0.17], [0.23, -0.76, 0.15]]
tr["pts"] = [[round(r0[0] + u, 4), round(r0[1] + v, 4), 0.0, r] for u, v, r in TP]
tt = shape(d, "trunkTip"); tt["c"] = [round(r0[0] + 0.25, 4), round(r0[1] - 0.82, 4), 0.0]; tt["r"] = [0.15, 0.08, 0.15]
grow(d, "trunkRoot", 1.1)
for e in d["extras"]:
    if e.get("id") == "trunk": e["arc"]["R"] *= 0.3
# the MANDIBLE: the lower jaw drawn out forward under the trunk, its front end (the symphysis) BENT sharply DOWN below
# the trunk's tip -- a thick down-turned chin -- and out of its end the two TUSKS, going on down and then curving BACK
# toward the chest (nothing comes out of the upper jaw)
lip = shape(d, "lip"); lc = lip["c"]
over(d, "lip", r=[lip["r"][0] * 0.8, lip["r"][1], lip["r"][2] * 0.8])
J0 = [lc[0] + 0.02, lc[1] - 0.08]                 # (the jaw's front, under the trunk's root)
J1 = [J0[0] + 0.1, J0[1] - 0.66]                   # (the bend's end: well below the trunk's tip)
add(d, {"id": "mandible", "type": "cone", "bone": "head", "a": [round(lc[0] - 0.2, 4), round(lc[1] - 0.02, 4), 0], "b": [round(J0[0], 4), round(J0[1], 4), 0],
        "ra": 0.2, "rb": 0.17, "k": 0.08, "color": "@skin"}, after="lip")
add(d, {"id": "chin", "type": "cone", "bone": "head", "a": [round(J0[0], 4), round(J0[1], 4), 0], "b": [round(J1[0], 4), round(J1[1], 4), 0],
        "ra": 0.17, "rb": 0.15, "k": 0.08, "color": "@chin"}, after="mandible")
add(d, {"id": "chinBend", "type": "ell", "bone": "head", "c": [round(J0[0] + 0.06, 4), round(J0[1] - 0.08, 4), 0], "r": [0.18, 0.18, 0.16], "k": 0.08, "color": "@chin"}, after="chin")
add(d, {"id": "chinLip", "type": "ell", "bone": "head", "c": [round(J0[0] + 0.02, 4), round(J0[1] + 0.06, 4), 0], "r": [0.12, 0.06, 0.13], "k": 0.05, "color": "@dark"}, after="chin")
tx, ty = J1[0] + 0.02, J1[1] - 0.02
TU = [[-0.06, 0.12, 0.0, 0.11], [0.0, 0.0, 0.04, 0.11], [0.04, -0.16, 0.07, 0.1], [0.03, -0.34, 0.09, 0.088], [-0.05, -0.5, 0.105, 0.072],
      [-0.18, -0.62, 0.115, 0.054], [-0.34, -0.68, 0.12, 0.034], [-0.48, -0.67, 0.12, 0.014], [-0.54, -0.64, 0.115, 0.0]]
add(d, {"id": "tusk", "type": "horn", "bone": "head", "pts": [[round(tx + u, 4), round(ty + v, 4), round(0.04 + w, 4), r] for u, v, w, r in TU],
        "color": "@tusk", "mirror": True, "up": [0, 0, 1], "aspect": 0.92, "tip": "#e8dcc0", "tipAt": 0.7, "fair": 0.06, "when": "bull"}, after="chinLip")
add(d, {"id": "tuskCow", "type": "horn", "bone": "head", "pts": [[round(tx + u * 0.7, 4), round(ty + v * 0.7, 4), round(0.04 + w * 0.8, 4), r * 0.75] for u, v, w, r in TU],
        "color": "@tusk", "mirror": True, "up": [0, 0, 1], "aspect": 0.92, "tip": "#e8dcc0", "tipAt": 0.7, "fair": 0.05, "when": "cow"}, after="tusk")
# (the elephant's `bark` ribbing taken off: plain, finely wrinkled grey skin -- `coarse` at low hair)
for q in shapes(d):
    if q.get("pat") == "bark": q["pat"] = "coarse"

# ---- sparse hair, grey-brown
for s in shapes(d):
    if s.get("type") in ("horn", "fin") or s.get("op"): continue
    if s.get("bone") in (None, "legFLu", "legHLu"): s["hair"] = 0.04
d["c"].update({"body": "#7a6c5e", "skin": "#76685a", "muzzle": "#76685a", "back": "#6a5c4e", "belly": "#857868", "leg": "#64584c", "dust": "#86786a",
               "trunk": "#6c5f52", "chin": "#685a4c", "dark": "#3e342c", "ear": "#6c5e50", "earIn": "#8a7468", "tusk": "#d8ccae", "nail": "#8f887c", "lid": "#3e3630"})
d["params"] = {"bull": True, "cow": False}
d["variants"] = {"cow": {"params": {"bull": False, "cow": True}, "scale": 0.82, "colors": {}}}
d["_variants"] = "VARIANTS: `cow`, the female -- .82 the bull's size, shorter slighter tusks (`tuskCow`)"
d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"},
              {"name": "red dust", "body": "#8a6a52", "skin": "#86664e", "back": "#7a5c46", "dust": "#9a7458", "muzzle": "#86664e"},
              {"name": "dark", "body": "#5e5248", "skin": "#5a4e44", "back": "#52483e", "belly": "#665a4e", "muzzle": "#5a4e44"}]
d["young"] = {"s": 0.28, "n": 1, "side": 1.8, "hop": 0.03, "name": "deinotherium calf"}
d["_about"] = ("DEINOTHERIUM giganteum (2026-12-20, code/tools/creaturegen/rework/icemam/deinotherium.py, ilib.py): EXTINCT -- a proboscidean of its own "
               "family, Miocene-Pliocene Europe, Africa and southern Asia, ~10 to ~1 million years ago; one of the largest land mammals, a bull "
               "~3.8 m at the shoulder. Built from the African elephant (rig and sculpt) at 1.12: the legs .3 m longer and slenderer, the body "
               "a little shorter (tall for its length); the head low and flat (no domed forehead); NO upper tusks -- the lower jaw drawn out "
               "and bent sharply DOWN (a `mandible` ell and a `chin` cone) and on its end the two TUSKS curving down and back toward the chest "
               "(`horn`s, ~1 m; the cow's shorter, `when: cow`); a SHORT trunk (.55 of the elephant's reach); ears at .48; sparsely haired "
               "grey-brown skin. Coats: grey-brown, red dust, dark; variant cow; young. Region: none (extinct; lived in Europe, Africa, India).")
save("mammals/deinotherium", d)
ilib.reg("deinotherium")
ilib.check("deinotherium")
if "--shot" in sys.argv: ilib.render("deinotherium", sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
