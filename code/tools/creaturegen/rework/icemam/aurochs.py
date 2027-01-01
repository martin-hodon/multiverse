# The AUROCHS, Bos primigenius (2026-12-21): EXTINCT -- the wild ancestor of cattle, across Eurasia and North Africa from
# the Pleistocene until the last cow died in the Jaktorów forest, Poland, in 1627. Big and long-legged (bulls ~1.6-1.8
# m at the shoulder), an athletic body with a deep chest and no big belly; long HORNS (~80 cm) curving out, then
# FORWARD and up, the tips turning in (a forward lyre), pale with dark tips; bulls BLACK with a pale EEL STRIPE down the
# back and a pale ring round the muzzle, cows smaller and reddish brown (the Lascaux paintings, the old descriptions).
# Built from the ox (rig and sculpt) at 1.1: the legs a little longer, the belly tucked, the horns redrawn forward,
# the bull's black coat with the eel stripe and muzzle ring; variant `cow`: .85, reddish brown, shorter horns.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "aurochs"
d = load("mammals/ox")
for k in ("variants", "_quality", "coats", "_coats", "draft", "beg"): d.pop(k, None)
S0 = 1.1
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
lift(d, 0.12, 0.12)
grow(d, "belly", 1.0, 0.8, 0.9); move(d, "belly", dy=0.06)
# ---- the HORNS: out, forward and up, the tips in
h = shape(d, "horn"); b = h["pts"][0][:3]
OFF = [(0, 0, 0, 0.078), (0, 0.01, 0.07, 0.076), (-0.03, 0.035, 0.24, 0.066), (0.02, 0.07, 0.39, 0.055), (0.13, 0.13, 0.48, 0.045),
       (0.26, 0.23, 0.5, 0.036), (0.35, 0.36, 0.46, 0.027), (0.4, 0.47, 0.38, 0.017), (0.4, 0.54, 0.31, 0.0)]
h["pts"] = [[round(b[0] + dx, 4), round(b[1] + dy, 4), round(b[2] + dz, 4), r] for dx, dy, dz, r in OFF]
h["color"] = "#e2d6ba"; h["tip"] = "#1e1a16"; h["tipAt"] = 0.6
# ---- the EEL STRIPE down the back and the pale MUZZLE RING
add(d, ilib.paint("eel", [0.0, round(shape(d, "back")["c"][1] + shape(d, "back")["r"][1], 4), 0], [1.1, 0.06, 0.08], "@eel", 0.03))
mz = shape(d, "muzzle")
add(d, ilib.paint("muzzleRing", [round(mz["c"][0] + 0.02, 4), round(mz["c"][1], 4), 0], [0.07, 0.08, 0.16], "@ring", 0.03, bone="head"))
c = d["c"] if "c" in d else d["colors"]
c.update({"body": "#1e1a18", "fore": "#1a1614", "head": "#1c1816", "leg": "#161210", "tail": "#1a1614", "ear": "#221c18", "earIn": "#3a302a",
          "muzzle": "#7a6e60", "ring": "#b4a68e", "eel": "#a88c62", "horn": "#e2d6ba", "hornTip": "#1e1a16", "tuft": "#141010"})
d["variants"] = {"cow": {"_about": "the aurochs cow: .85, reddish brown, no eel stripe to speak of, shorter horns", "scale": 0.85,
                         "colors": {"body": "#7a4426", "fore": "#6a3a20", "head": "#5e341e", "leg": "#4a2a18", "tail": "#6a3a20", "eel": "#8a5232", "ear": "#7a4a2e"}}}
d["coats"] = [{"name": "black bull"}, {"name": "black bull"}, {"name": "dark brown", "colors": {"body": "#3a2a1e", "fore": "#30241a", "head": "#2e2218"}}]
d["_coats"] = "COATS: black (bull, eel stripe, pale muzzle ring); dark brown; variant cow: reddish brown"
d["young"] = {"s": 0.3, "n": 1, "side": 0.9, "hop": 0.03, "name": "aurochs calf"}
d["_about"] = ("The AUROCHS, Bos primigenius (2026-12-21, code/tools/creaturegen/rework/icemam/aurochs.py): EXTINCT -- the wild ancestor of "
               "cattle, Pleistocene to 1627 (the last cow, Jaktorów forest, Poland); Eurasia and North Africa. Built from the ox at "
               "1.1, the legs .12 m longer, the belly tucked (athletic, ~1.8 m at the shoulder); long HORNS curving out, FORWARD "
               "and up with the tips turned in (a forward lyre), pale with dark tips; the bull BLACK with a pale EEL STRIPE and a "
               "pale MUZZLE RING (Lascaux); variant `cow`: .85, reddish brown. Coats: black bull, dark brown; calf. Region: none (extinct).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
