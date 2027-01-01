# ARCTODUS simus, the giant SHORT-FACED BEAR (2026-12-21): EXTINCT -- Pleistocene North America, ~1.8 million to ~11,000
# years ago; one of the largest land carnivorans ever: ~1.5-1.8 m at the shoulder on all fours, ~3.4 m standing, up to
# ~900 kg. LONG LEGS (a lanky, long-striding bear), a shorter back, a SHORT, BROAD FACE (a deep short muzzle, a broad
# cranium, the forehead steep), small round ears, coarse brown fur with a paler face.
# Built from the brown bear (rig and sculpt) at 1.3: the legs lifted, the trunk a little shorter, the muzzle shortened
# and deepened, the cranium widened.
import sys, os, math, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "mammalsB"))
from clib import *                           # noqa
import ilib

NAME = "arctodus"
d = load("mammals/bear")
for k in ("variants", "_quality", "coats", "_coats"): d.pop(k, None)
S0 = 1.3
scale_def(d, S0)
T = d.get("tail")
if isinstance(T, dict) and "path" in T: T["path"] = [[x * S0, y * S0] for x, y in T["path"]]
d["name"] = NAME
d["sculpt"].pop("_about", None)
# ---- long legs, a shorter body
lift(d, 0.7, 0.62)
shorten(d, 0.9)
# (lanky: a short DEEP chest, the waist and belly drawn in, the rump smaller -- the legs carry it high)
grow(d, "chest", 0.85, 1.08, 0.95); move(d, "chest", dy=-0.04)
grow(d, "barrel", 0.92, 0.8, 0.82); move(d, "barrel", dy=0.06)
grow(d, "belly", 0.8, 0.7, 0.8); move(d, "belly", dy=0.12)
grow(d, "rump", 0.9, 0.88, 0.88)
for s in shapes(d):
    if ilib.part_of(s) in ("fore", "hind") and s.get("type") in ("cone", "tube"):
        if "ra" in s: s["ra"] = round(s["ra"] * 0.92, 4); s["rb"] = round(s["rb"] * 0.92, 4)
# ---- the SHORT BROAD FACE
snout(d, 0.58, fy=1.15, fz=1.15)
for i in ("cranium", "forehead", "cheek"):
    if any(s["id"] == i for s in shapes(d)): grow(d, i, 1.0, 1.04, 1.15)
ear_fin(d, 0.85, 0.85, 0.85)
# (the nose pad brought out onto the shortened muzzle's front -- it was left inside it)
mz = shape(d, "muzzle"); b = mz["b"]
over(d, "nose", c=[round(b[0] + mz["rb"] * 0.75, 4), round(b[1] + 0.015, 4), 0]); grow(d, "nose", 1.25)

c = d.get("c") or d.get("colors")
c.update({"body": "#6a4a30", "back": "#5a3e28", "belly": "#5e4430", "leg": "#4a3422", "muzzle": "#a08466", "head": "#7a5a3e"})
d["mount"] = {"h": 1.6, "speed": 1.6}
d["coats"] = [{"name": "brown"}, {"name": "brown"},
              {"name": "tawny", "body": "#8a6844", "back": "#78583a", "head": "#94744e"},
              {"name": "dark", "body": "#4a3424", "back": "#3e2c1e", "head": "#5a4430", "leg": "#36261a"}]
d["_coats"] = "COATS: brown, tawny, dark; the face paler"
d["young"] = {"s": 0.3, "n": 2, "side": 0.9, "hop": 0.03, "name": "short-faced bear cub"}
d["_about"] = ("ARCTODUS simus, the giant short-faced bear (2026-12-21, code/tools/creaturegen/rework/icemam/arctodus.py, ilib.py): EXTINCT -- "
               "Pleistocene North America, ~1.8 million to ~11,000 years ago; ~1.5-1.8 m at the shoulder on all fours, among the largest "
               "land carnivorans ever. Built from the brown bear at 1.3: LONG LEGS (lifted ~.65 m, slimmer), a short deep chest and slim waist, a shorter body, a SHORT "
               "BROAD FACE (the muzzle .58 as long, pug-like and deeper, the cranium and cheeks wider), small round ears; coarse brown fur, the "
               "face paler. Coats: brown, tawny, dark; young (the cubs). Region: none (extinct; North America).")
save(f"mammals/{NAME}", d)
ilib.reg(NAME)
ilib.check(NAME)
if "--shot" in sys.argv: ilib.render(NAME, sys.argv[sys.argv.index("--shot") + 1] if len(sys.argv) > sys.argv.index("--shot") + 1 else "side,q,head")
