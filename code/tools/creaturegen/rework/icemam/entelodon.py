# DAEODON shoshonensis, an ENTELODONT -- the "hell pig" or "terminator pig" (2026-12-21): EXTINCT -- the early Miocene of
# North America, ~29-19 million years ago (entelodonts ~38-16 Ma across the northern continents): ~1.8 m at the
# shoulder, ~3.6 m long. Not a true pig (nearer the whales and hippos): a HUGE long head (~.9 m skull) with bony FLANGES
# hanging below the eyes (the jugal "cheek knobs") and knobs under the chin, big canines up and down; a HUMPED shoulder
# over long slim legs with TWO-TOED feet; a short tail; sparse coarse dark hair.
# Built from the wild boar (rig and sculpt) at 1.7: the legs lifted, the hump raised, the head enlarged and the snout
# drawn out without the pig's disc, the flanges and chin knobs added, the tusks replaced by canines, the dewclaws gone.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "entelodon"
d = load("mammals/boar")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
S0 = 1.7
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
drop(d, "dewo", "dewi", "hdewo", "hdewi", "disc", "^stripe", "tusk", "flange")
# ---- long slim legs, the shoulder humped
lift(d, 0.45, 0.38)
for s in shapes(d):
    if ilib.part_of(s) in ("fore", "hind") and s.get("type") == "cone":
        s["ra"] = round(s["ra"] * 1.35, 4); s["rb"] = round(s["rb"] * 1.35, 4)
grow(d, "withers", 1.1, 1.9, 1.15); move(d, "withers", dy=0.1)
grow(d, "shoulder", 1.0, 1.15, 1.0); move(d, "shoulder", dy=0.06)
# ---- the HEAD: big and long, the snout drawn out (no disc), then the flanges, chin knobs and canines
head_scale(d, 1.3)
snout(d, 1.3, fy=1.05)
sn = shape(d, "snout"); over(d, "snout", color="@muzzle"); grow(d, "snout", 1.4, 1.0, 0.9)
over(d, "nostril", c=[round(sn["c"][0] + 0.02, 4), round(sn["c"][1] + 0.02, 4), 0.03])
ck = shape(d, "cheek"); cc = ck["c"]
add(d, {"id": "jugal", "type": "ell", "bone": "head", "c": [round(cc[0] - 0.08, 4), round(cc[1] - 0.2, 4), round(cc[2] + 0.1, 4)], "r": [0.1, 0.15, 0.055],
        "rot": [0, 0, 10], "k": 0.04, "color": "@cheek", "mirror": True}, after="cheek")
lp = shape(d, "lip"); lc = lp["c"]
grow(d, "lip", 1.2, 1.6, 1.2); move(d, "lip", dy=-0.03)
for i, (dx, dy, r) in enumerate(((-0.28, -0.1, 0.06), (0.02, -0.09, 0.05))):
    add(d, {"id": f"chinKnob{i}", "type": "ell", "bone": "head", "c": [round(lc[0] + dx, 4), round(lc[1] + dy, 4), 0.05], "r": [r, r * 1.2, r * 0.8],
            "k": 0.03, "color": "@muzzle", "mirror": True}, after="lip")
add(d, ilib.horn("canU", [[lc[0] + 0.0, lc[1] + 0.08, 0.1, 0.045], [lc[0] + 0.01, lc[1] - 0.04, 0.11, 0.04], [lc[0] + 0.0, lc[1] - 0.15, 0.11, 0.024],
                          [lc[0] - 0.03, lc[1] - 0.21, 0.105, 0.0]], "@tusk", "head", up=[1, 0, 0], aspect=0.8))
add(d, ilib.horn("canL", [[lc[0] + 0.12, lc[1] - 0.14, 0.09, 0.04], [lc[0] + 0.13, lc[1] - 0.04, 0.095, 0.034], [lc[0] + 0.13, lc[1] + 0.04, 0.095, 0.018],
                          [lc[0] + 0.11, lc[1] + 0.09, 0.092, 0.0]], "@tusk", "head", up=[1, 0, 0], aspect=0.8))
ear_fin(d, 0.8, 0.8, 0.8)
grow(d, "jowl", 1.35, 1.3, 1.2)
for s in shapes(d):
    if "hair" in s: s["hair"] = min(s["hair"], 0.2)
c = d.get("c") or d["colors"]
c.update({"body": "#4a3c32", "back": "#3e322a", "belly": "#54463a", "cheek": "#5a4c40", "muzzle": "#3e342c", "leg": "#3a3028", "crest": "#2a221c",
          "crestTip": "#5a4c40", "tusk": "#e0d6c0", "nose": "#2e2622"})
d["params"] = {"adult": True}
d["mount"] = {"h": 1.8, "speed": 1.6}
d["coats"] = [{"name": "dark brown"}, {"name": "dark brown"},
              {"name": "grey", "body": "#5a5650", "back": "#4c4844", "belly": "#66625a", "cheek": "#6a665e"},
              {"name": "reddish", "body": "#5e4434", "back": "#4e382a", "belly": "#6a4e3c", "cheek": "#6e5644"}]
d["_coats"] = "COATS: dark brown; grey; reddish"
d["young"] = {"s": 0.3, "n": 3, "side": 0.9, "hop": 0.03, "name": "entelodont piglet"}
d["_about"] = ("DAEODON shoshonensis, an ENTELODONT (2026-12-21, code/tools/creaturegen/rework/icemam/entelodon.py, ilib.py): EXTINCT -- early "
               "Miocene North America, ~29 to ~19 million years ago (the 'hell pigs', entelodonts, ~38-16 Ma across the north); "
               "~1.8 m at the shoulder. Not a true pig. Built from the wild boar at 1.7: long legs (lifted ~.45 m) on TWO-TOED "
               "feet (the dewclaws gone), a high HUMP over the shoulders, a HUGE long head (1.3x, the snout 1.3x long, no pig's disc) "
               "with bony FLANGES hanging below the eyes and KNOBS under the chin, big canines up and down in place of the boar's "
               "tusks; sparse coarse dark hair, the crest kept. Coats: dark brown, grey, reddish; young. Region: none (extinct).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
