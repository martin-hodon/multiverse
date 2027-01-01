# DIPROTODON optatum (2026-12-21): EXTINCT -- the largest marsupial that ever lived, Pleistocene Australia (~1.6 million
# to ~40,000 years ago): a rhinoceros-sized "giant wombat", ~1.8 m at the shoulder, ~3-3.8 m long, ~2.7 t. A wombat's
# build made huge -- a deep barrel body, pillar legs longer than a wombat's, the feet turned inward (plantigrade, short
# claws), a big long head with a broad deep snout and heavy jaws, small ears, a stub tail; short coarse brown fur.
# Built from the wombat (rig and sculpt) at 5.2, the legs lifted, the snout and head longer, whiskers and big claws gone.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "diprotodon"
d = load("mammals/wombat")
for k in ("variants", "_quality", "coats", "_coats", "extras"): d.pop(k, None)
S0 = 5.2
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
drop(d, "whiskers")
# ---- longer pillar legs, the trunk a little longer
lift(d, 0.7, 0.62)
shorten(d, 1.06)
# (the belly drawn up off the ground: the legs show)
for i, fy, dy in (("belly", 0.72, 0.16), ("chest", 0.88, 0.08), ("loin", 0.92, 0.05)):
    grow(d, i, 1.0, fy, 1.0); move(d, i, dy=dy)
for s in shapes(d):
    if ilib.part_of(s) in ("fore", "hind") and s.get("type") == "cone" and s["id"].startswith(("arm", "forearm", "shin")):
        s["ra"] = round(s["ra"] * 1.12, 4); s["rb"] = round(s["rb"] * 1.15, 4)
    if s.get("type") == "horn" and s["id"].startswith("toe"):          # (the claws: short and blunt)
        p0 = s["pts"][0]; s["pts"] = [[p0[i] + (p[i] - p0[i]) * 0.5 for i in range(3)] + [p[3] * 0.8] for p in s["pts"]]
# ---- the head: longer, the snout broad and deep, the jaw heavy
snout(d, 1.4, fy=1.1, fz=1.0)
head_scale(d, 1.05)
grow(d, "jaw", 1.15, 1.2, 1.05)
ear_fin(d, 0.75, 0.75, 0.75)

d["c"] = {k: v for k, v in d["c"].items()}
d["c"].update({"body": "#6a5844", "front": "#685642", "head": "#665440", "cheek": "#6c5a46", "belly": "#5e4e3e", "muzzle": "#5a4a3c",
               "pad": "#4a3e34", "chin": "#6a5846", "nose": "#2a221c", "noseRim": "#3a3028", "leg": "#58483a", "foot": "#3a3028", "hand": "#3a3028",
               "ear": "#5a4a3a", "earIn": "#3e342c"})
# (the wombat's broad bare nose pad: smaller for the giant, its rim kept)
for i in ("nosePad", "noseTip"):
    if any(q["id"] == i for q in shapes(d)): grow(d, i, 0.7)
d["mount"] = {"h": 1.8, "speed": 1.2}
d["coats"] = [{"name": "brown"}, {"name": "brown"},
              {"name": "grey-brown", "body": "#6e6458", "back": "#5e564c", "belly": "#7c7266"},
              {"name": "dark", "body": "#4e4034", "back": "#42362c", "belly": "#5a4c40"}]
d["_coats"] = "COATS: brown; grey-brown; dark"
d["young"] = {"s": 0.3, "n": 1, "side": 1.4, "hop": 0.03, "name": "diprotodon joey"}
d["_about"] = ("DIPROTODON optatum (2026-12-21, code/tools/creaturegen/rework/icemam/diprotodon.py, ilib.py): EXTINCT -- the largest "
               "marsupial ever, a rhinoceros-sized 'giant wombat' of Pleistocene Australia, ~1.6 million to ~40,000 years ago; ~1.8 m "
               "at the shoulder, ~3-3.8 m long. Built from the wombat at 5.2: the legs lifted to pillars (~.7 m longer), the trunk "
               "a little longer, the head longer with a broad deep snout and heavy jaw, the claws short and blunt, no whiskers, "
               "small ears, the stub tail; short coarse brown fur. Coats: brown, grey-brown, dark; young (the joey). Region: none "
               "(extinct; it lived across Australia).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
