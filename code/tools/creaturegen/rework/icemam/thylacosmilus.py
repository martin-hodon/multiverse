# THYLACOSMILUS atrox (2026-12-21): EXTINCT -- a sparassodont (a carnivorous metatherian, kin of the marsupials) of the
# late Miocene to Pliocene of South America, ~9-3 million years ago: a "marsupial sabre-tooth", jaguar-sized (~1.2-1.5 m
# long, ~80-110 kg). Ever-growing upper CANINES, very long and curved, their roots running up over the snout to the
# forehead; deep bony FLANGES hanging from the lower jaw, sheathing the fangs when the mouth closed; no lower incisors;
# wide-set forward eyes; a short face, powerful neck and forelimbs, a long heavy tail.
# Built from the smilodon (rig and sculpt) at .78: the sabre membrane replaced by two long `horn` fangs, the chin
# flanges made deep and long, the bob tail drawn out long.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib
from dlib import scale_rig, scale_sculpt

NAME = "thylacosmilus"
d = load("mammals/smilodon")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
S0 = 0.78
scale_rig(d, S0); scale_sculpt(d["sculpt"], S0)
d["name"] = NAME
d["sculpt"].pop("_about", None)
drop(d, "sabre")
# ---- the FANGS: from high on the upper jaw (the root's bulge up the snout's side), curving down and a little back past
#      the chin, flattened side to side (a blade 2.4:1)
mz = shape(d, "muzzle"); fl = shape(d, "flange"); ch = shape(d, "chin")
mx, my = mz["c"][0], mz["c"][1]
z0 = 0.036
F = [[mx - 0.005, my - 0.005, z0, 0.014], [mx + 0.002, my - 0.04, z0 + 0.002, 0.0135], [mx + 0.004, my - 0.085, z0 + 0.003, 0.0125],
     [mx - 0.002, my - 0.13, z0 + 0.003, 0.0105], [mx - 0.014, my - 0.17, z0 + 0.002, 0.007], [mx - 0.028, my - 0.195, z0, 0.0025], [mx - 0.034, my - 0.2, z0, 0.0]]
add(d, ilib.horn("fang", [[round(v, 4) for v in p] for p in F], "@ivory", "head", up=[1, 0, 0], aspect=0.42, tip="#f4ecd8", tipAt=0.7, fair=0.01))
add(d, {"id": "fangRoot", "type": "ell", "bone": "head", "c": [round(mx - 0.035, 4), round(my + 0.02, 4), 0.045], "r": [0.06, 0.022, 0.016], "rot": [0, 0, -25],
        "k": 0.012, "color": "@head", "mirror": True}, after="muzzle")
# ---- the FLANGES: deep bony plates hanging from the lower jaw's front, outside the fangs
over(d, "flange", c=[round(mx - 0.02, 4), round(my - 0.115, 4), 0.042], r=[0.032, 0.07, 0.014], rot=[0, 0, 8])
grow(d, "chin", 1.0, 1.3, 1.05)
# ---- the TAIL: long and heavy (the smilodon's was a bob)
ru = shape(d, "rump"); rc, rr = ru["c"], ru["r"]
root = [rc[0] - rr[0] * 0.75, rc[1] + rr[1] * 0.2]
for k in ("tuft", "_tuft"): d["tail"].pop(k, None)
tail_arc(d, root, 1.6, 1.62, 2.05, 0.055, 0.014, n=4, sway=8, speed=0.5)
tail_sweep(d, lambda t: 0.014 + (0.055 - 0.014) * (1 - t) ** 1.1, m=14, k=0.03, kc=0.008, color="@tail")
d["colors"] = dict(d["colors"])
d["colors"].update({"body": "#8a7058", "head": "#8c745c", "muzzle": "#b8a084", "leg": "#806650", "tail": "#7a624c", "back": "#6a5440",
                    "cream": "#c8b49a", "eye": "#3a2a1a", "ear": "#5a4632"})
d["mount"] = {"h": 0.6, "speed": 1.6}
d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"},
              {"name": "tawny", "body": "#a07c54", "head": "#a2805a", "leg": "#94724c", "tail": "#8e6c48", "back": "#7e5e3c"},
              {"name": "dark", "body": "#5e4c3e", "head": "#624e40", "leg": "#584636", "tail": "#54443a", "back": "#463a2e"}]
d["_coats"] = "COATS: grey-brown; tawny; dark (the coat is unknown: plain, darker above)"
d["young"] = {"s": 0.35, "n": 2, "side": 0.6, "hop": 0.03, "name": "thylacosmilus cub"}
d["_about"] = ("THYLACOSMILUS atrox (2026-12-21, code/tools/creaturegen/rework/icemam/thylacosmilus.py, ilib.py): EXTINCT -- a sparassodont "
               "(a meat-eating metatherian, kin of the marsupials) of South America, the late Miocene to the Pliocene, ~9 to ~3 million "
               "years ago; jaguar-sized, ~1.2-1.5 m long. The 'marsupial sabre-tooth' -- its sabres grew all its life. Built from the "
               "smilodon at .78: the sabres two long flattened `horn` fangs curving down and back from high on the upper jaw, their "
               "roots a bulge up the snout's side; deep bony FLANGES hanging from the lower jaw outside them (the sheath); a deeper "
               "chin; a long heavy tail in place of the bob; a plain grey-brown coat (unknown; darker above). Coats: grey-brown, "
               "tawny, dark; young. Region: none (extinct; South America).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
