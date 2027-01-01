# PLATYBELODON grangeri (2026-12-21): EXTINCT -- the "shovel-tusker", an amebelodontid gomphothere (a proboscidean) of
# Miocene Asia, Africa and the Caucasus, ~15-4 million years ago: ~2.5-3 m at the shoulder. A LONG LOWER JAW ending in a
# broad flat SHOVEL of two wide flattened incisors side by side (used to strip bark and cut vegetation); SHORT UPPER TUSKS
# pointing down and forward; a broad flattened trunk lying over the shovel; a long low body on fairly short legs; a low
# skull; small ears; grey-brown sparsely haired skin.
# Built from the African elephant (rig and sculpt) at .82, like the mastodon and deinotherium (ilib.shorter_legs, longer).
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "platybelodon"
S = 0.82
d = load("mammals/elephant")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
scale_def(d, S)
d["tail"]["path"] = [[x * S, y * S] for x, y in d["tail"]["path"]]
for e in d["extras"]:
    if "raw" in e and "size" in e["raw"]:
        z = e["raw"]["size"]
        for k in ("a", "b", "c"): z[k] = [v * S for v in z[k]]
        z["r"] *= S
d["name"] = NAME
d["mount"] = {"h": 2.6, "speed": 1.3}
d["sculpt"].pop("_about", None)
for s in shapes(d):
    if s.get("pat") == "bark": s["pat"] = "coarse"
# ---- long and low
ilib.shorter_legs(d, 0.1)
ilib.longer(d, 1.1)
# ---- the head: lower, flatter skull; ears small
fh = shape(d, "forehead"); over(d, "forehead", r=[fh["r"][0] * 1.05, fh["r"][1] * 0.6, fh["r"][2]]); move(d, "forehead", dy=-0.16)
grow(d, "temple", 1.0, 0.7, 1.0); move(d, "temple", dy=-0.14)
sk = shape(d, "skull"); over(d, "skull", r=[sk["r"][0] * 1.22, sk["r"][1] * 0.68, sk["r"][2]]); move(d, "skull", dx=0.06, dy=-0.12)
ear = shape(d, "ear")
rm = [(ear["root"][0][i] + ear["root"][1][i]) / 2 for i in range(3)]
sh = lambda p: [rm[i] + (p[i] - rm[i]) * 0.5 for i in range(3)] + list(p[3:])
ear["root"] = [sh(p) for p in ear["root"]]; ear["edge"] = [sh(p) for p in ear["edge"]]
ear["thick"] *= 0.8; ear["fair"]["r"] *= 0.8
for e in d["extras"]:
    if "raw" in e and e["raw"]["id"].startswith("ear"):
        z = e["raw"]["size"]; a = z["a"]
        for k in ("b", "c"): z[k] = [a[i] + (z[k][i] - a[i]) * 0.5 for i in range(3)]
        z["r"] *= 0.8
# ---- no long upper tusks
drop(d, "tusk", "sheath")
d["extras"] = [e for e in d["extras"] if e.get("id") != "tusk"]
lip = shape(d, "lip"); lc = lip["c"]
# the LOWER JAW drawn out forward, long and a little down, and the SHOVEL on its end: two broad flat incisors side by side
J0 = [lc[0] - 0.3, lc[1] - 0.04]; J1 = [lc[0] + 0.85, lc[1] - 0.26]
add(d, {"id": "mandible", "type": "cone", "bone": "head", "a": [round(J0[0], 4), round(J0[1], 4), 0], "b": [round(J1[0], 4), round(J1[1], 4), 0],
        "ra": 0.2, "rb": 0.13, "k": 0.08, "color": "@chin"}, after="lip")
add(d, {"id": "jawSide", "type": "ell", "bone": "head", "c": [round(J0[0] + 0.3, 4), round(J0[1] - 0.04, 4), 0], "r": [0.38, 0.15, 0.24],
        "rot": [0, 0, -10], "k": 0.08, "color": "@chin"}, after="mandible")
# (round 2) the SHOVEL is the feature: the jaw's front a broad FLAT PLATE (~.6 m wide, ~.9 m long, as long as the head)
# running forward and a little down at mouth level, its blunt front edge the two flat incisors side by side
import math as _m
ang = _m.degrees(_m.atan2(J1[1] - J0[1], J1[0] - J0[0]))
P0 = [J0[0] + 0.35, J0[1] - 0.05]                      # (the plate's back, under the lips)
PF = [J1[0] + 0.12, J1[1] - 0.04]                      # (its front edge)
PC = [(P0[0] + PF[0]) / 2, (P0[1] + PF[1]) / 2]; PL = _m.dist(P0, PF) / 2
add(d, {"id": "shovelBed", "type": "ell", "bone": "head", "c": [round(PC[0], 4), round(PC[1], 4), 0], "r": [round(PL, 4), 0.075, 0.27],
        "rot": [0, 0, round(ang, 1)], "k": 0.05, "color": "@chin"}, after="jawSide")
add(d, {"id": "shovel", "type": "ell", "bone": "head", "c": [round(PF[0] - 0.06, 4), round(PF[1] - 0.005, 4), 0.125], "r": [0.15, 0.04, 0.135],
        "rot": [0, 0, round(ang, 1)], "k": 0.012, "color": "@tusk", "mirror": True}, after="shovelBed")
# the TRUNK: broad, lying forward over the shovel (not hanging): its points laid along the jaw's top
tr = shape(d, "trunk"); r0 = list(tr["pts"][0])
top = lambda t: [J0[0] + (J1[0] - 0.05 - J0[0]) * t, J0[1] + (J1[1] - J0[1]) * t + 0.17 - 0.03 * t]
pts = [r0[:3] + [r0[3] * 1.05]]
for i, t in enumerate((0.45, 0.62, 0.78, 0.9, 1.0)):
    q = top(t); pts.append([round(q[0], 4), round(q[1], 4), 0.0, round(r0[3] * (0.95 - 0.35 * t), 4)])
tr["pts"] = pts
tt = shape(d, "trunkTip"); tt["c"] = [round(pts[-1][0] + 0.03, 4), round(pts[-1][1] - 0.01, 4), 0]
for e in d["extras"]:
    if e.get("id") == "trunk": e["arc"]["R"] *= 0.35
add(d, {"id": "trunkFlat", "type": "ell", "bone": "head", "c": [round(PC[0] + 0.02, 4), round(PC[1] + 0.13, 4), 0], "r": [round(PL * 0.95, 4), 0.09, 0.2],
        "rot": [0, 0, round(ang, 1)], "k": 0.06, "color": "@trunk"}, after="trunk")
# SHORT UPPER TUSKS: down and forward from the upper jaw, outside the trunk
TU = [[0.0, 0.0, 0.0, 0.06], [0.05, -0.08, 0.01, 0.058], [0.12, -0.17, 0.02, 0.05], [0.2, -0.24, 0.025, 0.035], [0.27, -0.28, 0.025, 0.015], [0.3, -0.29, 0.025, 0.0]]
tx, ty = lc[0] - 0.02, lc[1] + 0.18
add(d, {"id": "tusk", "type": "horn", "bone": "head", "pts": [[round(tx + u, 4), round(ty + v, 4), round(0.2 + w, 4), r] for u, v, w, r in TU],
        "color": "@tusk", "mirror": True, "up": [0, 0, 1], "aspect": 0.9, "tip": "#e8dcc0", "tipAt": 0.7, "fair": 0.05})
for s in shapes(d):
    if s.get("type") in ("horn", "fin") or s.get("op"): continue
    if s.get("bone") in (None, "legFLu", "legHLu"): s["hair"] = 0.04
d["c"].update({"body": "#766a5c", "skin": "#726658", "muzzle": "#726658", "back": "#665a4e", "belly": "#827666", "leg": "#625648", "dust": "#827464",
               "trunk": "#6a5e50", "chin": "#6c6052", "ear": "#6a5e50", "tusk": "#d6caa8", "nail": "#8f887c"})
d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"},
              {"name": "muddy", "body": "#6e5c48", "skin": "#6a5844", "back": "#5e4e3c", "dust": "#7a644c", "muzzle": "#6a5844"},
              {"name": "grey", "body": "#6e6c68", "skin": "#6a6864", "back": "#5e5c58", "belly": "#7a7874", "muzzle": "#6a6864"}]
d["_coats"] = "COATS: grey-brown; muddy; grey"
d["young"] = {"s": 0.3, "n": 1, "side": 1.6, "hop": 0.03, "name": "platybelodon calf"}
d["_about"] = ("PLATYBELODON grangeri, the shovel-tusker (2026-12-21, code/tools/creaturegen/rework/icemam/platybelodon.py, ilib.py): EXTINCT -- an "
               "amebelodontid gomphothere of Miocene Asia, Africa and the Caucasus, ~15 to ~4 million years ago; ~2.5-3 m at the shoulder. "
               "Built from the African elephant at .82: long and low (legs .1 m shorter, body 1.1x), a lower flatter skull, ears at .5; "
               "the LOWER JAW drawn out ~.9 m forward and ending in a broad flat SHOVEL of two wide flattened incisors (flat `ell`s, "
               "tusk-coloured) side by side; SHORT UPPER TUSKS curving down and forward; the trunk broad and short, lying forward over "
               "the shovel; sparse hair, grey-brown wrinkled skin. Coats: grey-brown, muddy, grey; young. Region: none (extinct).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
