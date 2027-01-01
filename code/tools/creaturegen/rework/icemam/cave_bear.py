# The CAVE BEAR, Ursus spelaeus (2026-12-21): EXTINCT -- Middle to Late Pleistocene Europe, ~300,000 to ~24,000 years ago;
# bigger and heavier than a brown bear (males ~1.3 m at the shoulder on all fours, ~500 kg), mostly a plant-eater.
# Its mark: a DOMED skull with a steep forehead (a sharp step from the brow down to the snout, no flat profile), a
# short broad snout; heavy forequarters, short stout legs, a sloping back; a dark brown shaggy coat.
# Built from the brown bear (rig and sculpt) at 1.25: the forehead raised and domed into a steep stop, the snout
# shortened and lowered, the forequarters and legs stouter, a darker shaggier coat.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "cave-bear"
d = load("mammals/bear")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
S0 = 1.25
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
# ---- the DOMED head: the forehead up and forward into a steep stop, the snout shorter
snout(d, 0.9)
grow(d, "forehead", 1.1, 1.35, 1.05); move(d, "forehead", dx=0.01, dy=0.045)
fh = shape(d, "forehead")
mz = shape(d, "muzzle")      # (the nose out to the shortened muzzle's front: it was buried)
over(d, "nose", c=[round(mz["b"][0] + mz["rb"] * 0.85, 4), round(mz["b"][1] + 0.015, 4), 0.0])
add(d, ilib.ell("dome", [round(fh["c"][0] - 0.04, 4), round(fh["c"][1] + 0.03, 4), 0], [0.12, 0.07, 0.12], "@head", k=0.06, bone="head"), after="forehead")
# ---- heavier forequarters, stout legs
grow(d, "hump", 1.1, 1.15, 1.15); grow(d, "chest", 1.05, 1.06, 1.1); grow(d, "scapula", 1.1, 1.05, 1.1)
for s in shapes(d):
    if ilib.part_of(s) in ("fore", "hind"):
        if s.get("type") == "cone": s["ra"] = round(s["ra"] * 1.12, 4); s["rb"] = round(s["rb"] * 1.12, 4)
for s in shapes(d):
    if "hair" in s: s["hair"] = max(s["hair"], 0.6)
c = d["c"] if "c" in d else d["colors"]
c.update({"body": "#4e3420", "hump": "#64462a", "belly": "#44301e", "head": "#523822", "cheek": "#5a3e26", "muzzle": "#5e4430", "leg": "#3a2818",
          "tail": "#4a321e", "ear": "#44301c", "foot": "#2e2014"})
d["coats"] = [{"name": "dark brown"}, {"name": "dark brown"}, {"name": "russet", "colors": {"body": "#6a4428", "hump": "#7e5632", "head": "#6e482a", "leg": "#4e321e"}}]
d["_coats"] = "COATS: dark brown; russet"
d["young"] = {"s": 0.3, "n": 2, "side": 0.8, "hop": 0.03, "name": "cave bear cub"}
d["_about"] = ("The CAVE BEAR, Ursus spelaeus (2026-12-21, code/tools/creaturegen/rework/icemam/cave_bear.py): EXTINCT -- Middle to Late "
               "Pleistocene Europe, ~300,000 to ~24,000 years ago (its bones fill Alpine caves; mostly a plant-eater). Built from "
               "the brown bear at 1.25: the skull DOMED with a steep forehead (the forehead raised and a dome over the cranium, a "
               "sharp stop down to a shorter snout), heavier forequarters and a higher hump, stouter legs, a dark brown shaggy "
               "coat. Coats: dark brown, russet; cubs. Region: none (extinct).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
