# THE PUMA (2026-11-21, rework/carn/puma.py; replaces the kin "leopard, plain"). What makes it a puma (cougar, mountain
# lion): a big PLAIN cat -- tawny all over, no spots, the back a little darker and greyer, belly, throat and chin white;
# a SMALL head on a long neck, the face pale round the mouth with a dark brown-black MOUSTACHE mark at each side of the
# muzzle behind the whisker pads, pale patches over the eyes, the ears' backs dark; long hind legs (the hips stand
# higher than the shoulders); a very long HEAVY tail (75 cm, nearly as thick at the end as at the root) held low with
# the end curled up, its tip dark. Base: the leopard (cat frame, the tiger's sculpt) at 1.0, the legs longer (hind
# more), the trunk a little slimmer, the head at .84, a new tail sweep; the rosettes gone.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/leopard")
d["name"] = "puma"
d.pop("variants", None)

# ---- a slimmer trunk, the legs a touch leaner
region_map(d, ("body", "neck"), lambda p: [p[0], p[1], p[2] * 0.92], 1.0, [1, 1, 0.92])
for s in shapes(d):
    if region(s) in ("fore", "hind"):
        map_shape(s, lambda p: [p[0], p[1], p[2] * 0.95], 1.0, [0.9, 1, 0.88])
        if s.get("type") == "cone": s["ra"] *= 0.9; s["rb"] *= 0.9
        if s.get("type") == "tube": s["pts"] = [p[:3] + [p[3] * 0.9] for p in s["pts"]]
for k in ("front", "hind"): d["legs"][k][2] *= 0.95
d["legs"]["radii"] = [v * 0.9 for v in d["legs"]["radii"]]
for k in ("rear", "front"): d[k][5] *= 0.92
# ---- longer legs, the hind ones more (the back slopes up to the hips)
lift(d, 0.07, 0.11)
grow(d, "belly", 0.95, 0.8, 0.9); move(d, "belly", 0, 0.025, 0)
grow(d, "pouch", 0.9, 0.85, 0.9); move(d, "pouch", 0, 0.02, 0)
grow(d, "neck", 1.06, 0.95, 0.95)

# ---- the small head
head_scale(d, 0.84)
grow(d, "ruff", 0.75); grow(d, "skull", 1.0, 1.06, 0.97); move(d, "skull", 0, 0.004, 0)
# the ears: rounder and a little smaller, dark backs (the fin's outer face), pale inside
for s in shapes(d):
    if s.get("id") == "ear":
        c0 = [sum(p[i] for p in s["root"]) / len(s["root"]) for i in range(3)]
        map_shape(s, lambda p: [c0[0] + (p[0] - c0[0]) * 0.92, c0[1] + (p[1] - c0[1]) * 0.9, c0[2] + (p[2] - c0[2]) * 0.95], 0.92)
        s["color"] = "@earBack"; s["inner"] = "@cream"; s["rimColor"] = "@earBack"
# the face: no dark tear line (a puma's is faint brown), the brow patches pale
drop(d, "^tear")
for i in ("muzzle", "pad", "chin"): over(d, i, color="@white" if i != "muzzle" else "@cream", pat=None, frame=None)
for s in shapes(d):
    if region(s) == "head" and s.get("pat"): s.pop("pat"); s.pop("frame", None)
# the MOUSTACHE: a dark mark at each side of the muzzle, behind and above the whisker pad
pad = shape(d, "pad")["c"]
add(d, paint("moustache", [pad[0] - 0.008, pad[1] + 0.012, pad[2] + 0.022], [0.022, 0.013, 0.03], "@black", 0.005, bone="head", rot=[0, 0, 32], mirror=True))
add(d, paint("lipDark", [pad[0] - 0.006, pad[1] - 0.012, pad[2] + 0.018], [0.02, 0.005, 0.03], "@black", 0.003, bone="head", mirror=True))
e = d["sculpt"]["eyes"]["at"]
add(d, paint("eyePale", [e[0] + 0.004, e[1] + 0.012, e[2]], [0.014, 0.006, 0.03], "@cream", 0.005, bone="head", mirror=True))

# ---- the TAIL: 75 cm and heavy, low, the end curled up, dark tipped
root = [d["rear"][0] - d["rear"][3] * 0.95, d["rear"][1] + 0.03]
tail_arc(d, root, 0.6, -0.3, -2.45, 0.04, 0.036, n=6, sway=14, speed=0.7)
tail_sweep(d, lambda t: 0.042 - 0.008 * t, m=16, k=0.024, kc=0.01, hair=1, color="@tail", bands=[[0.84, 1.0, "@tip"]])

# ---- the COAT: plain
for s in shapes(d):
    s.pop("pat", None)
    if isinstance(s.get("frame"), (dict, str)): s.pop("frame", None)
d.pop("pat", None); d.pop("patOn", None)
drop(d, "^bspot")
d["colors"] = {"body": "#b58c5e", "muzzle": "#e8dccb", "ear": "#2a1f18", "earBack": "#2c221a", "leg": "#b48a5c", "eye": "#b4a050",
               "nose": "#b88878", "back": "#9c7650", "tuft": "#b58c5e", "tail": "#a8825a", "tip": "#2a2018", "white": "#efe8dc",
               "cream": "#e4d6c0", "pale": "#d8c4a4", "black": "#2a1e16", "tear": "#5a4030"}
d["coats"] = [{"name": "tawny"}, {"name": "tawny"},
              {"name": "grey", "body": "#9a8c7c", "back": "#82766a", "leg": "#9a8c7c", "tail": "#90826f", "tuft": "#9a8c7c"},
              {"name": "red", "body": "#b8774a", "back": "#9c603a", "leg": "#b47448", "tail": "#a86c42", "tuft": "#b8774a"}]
d["_about"] = ("THE PUMA (2026-11-21, code/tools/creaturegen/rework/carn/puma.py): built from the leopard (cat frame, the tiger's sculpt) "
               "and reshaped -- plain tawny, the back darker, white belly, chin and throat; legs longer, the hind more (hips above "
               "the shoulders), the trunk slimmer; a small head (.84) with a pale muzzle, a dark moustache mark at each side and dark "
               "lip line, pale brows, rounded dark-backed ears; a 75 cm heavy tail (one sweep) low with the end curled up, its tip "
               "dark. Coats: tawny, grey, red. Written whole by its script.")
run("mammals/puma", "puma", d, head=0.2)
