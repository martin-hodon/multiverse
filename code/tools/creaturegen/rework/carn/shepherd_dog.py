# THE GERMAN SHEPHERD DOG (2026-11-21, rework/carn/shepherd_dog.py; replaces the kin "dog recoloured"). What makes it a
# shepherd: a wolf-like working dog, 63 cm at the shoulder and a little longer than tall, the back SLOPING from the
# withers down to a low croup over well-angled hind legs (the hocks set back); a long wedge of a head with a clear stop,
# a strong long muzzle, BIG ERECT pointed ears; black-and-tan -- the black SADDLE over the back and the black MASK over
# the muzzle up to the eyes, tan legs, chest, cheeks and brows; a bushy tail hanging low in a slight curve, black above.
# Base: the grey wolf (its rig and sculpt) at .82, the ruff gone, the croup lowered and the hind legs set back, the
# muzzle and ears enlarged, a new tail; its own colours with the saddle widened into a blanket.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/wolf")
scale_def(d, 0.82)
d["name"] = "shepherd-dog"; d.pop("variants", None)
d["shy"] = 2; d["graze"] = 0.3
shorten(d, 0.95)
# the SLOPE: withers kept, the croup down 4 cm, the hind legs' lower half set back (angulation)
lift(d, 0.01, -0.025)
for s in shapes(d):
    if region(s) == "hind":
        map_shape(s, lambda p: [p[0] - 0.035 * max(0.0, min(1.0, (0.3 - p[1]) / 0.2)), p[1], p[2]])
grow(d, "rump", 1.0, 0.95, 1.0); grow(d, "thigh", 0.72, 0.9, 0.85)
for s_ in shapes(d):
    if region(s_) in ("fore", "hind") and s_.get("type") == "cone": s_["ra"] *= 1.18; s_["rb"] *= 1.15
grow(d, "brisket", 1.05, 1.1, 1.0); move(d, "brisket", 0, -0.01, 0)
grow(d, "belly", 0.9, 0.85, 0.95); move(d, "belly", 0, 0.01, 0)

# ---- the head: a long wedge, no ruff, big erect ears
drop(d, "ruffP0", "ruffP1")
grow(d, "ruffC", 0.65, 0.8, 0.65); move(d, "ruffC", 0.006, 0.004, -0.006)
grow(d, "zygo", 0.92, 0.92, 0.85)
snout(d, 1.06, fz=0.82, fy=0.94)
# (the stop: the forehead fuller and higher over the eyes, the bridge kept straight)
grow(d, "forehead", 1.0, 1.15, 1.0); move(d, "forehead", 0, 0.006, 0)
ear_fin(d, 1.45, 1.45, 1.35, color="@ear", inner="@earIn", rimColor="@ear")
head_scale(d, 1.12)
e = d["sculpt"]["eyes"]; e["r"] *= 0.9; e["sink"] = 0.58; e["iris"] = "@eye"

# ---- the TAIL: bushy, hanging low in a slight curve
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.72, ru["c"][1] + ru["r"][1] * 0.5]
tail_arc(d, root, 0.42, 1.95, 2.95, 0.035, 0.045, n=5, sway=18, speed=0.9)
tail_sweep(d, lambda t: 0.03 + 0.018 * math.sin(min(1, t * 1.4) * math.pi / 2) - (0.022 * ((t - 0.78) / 0.22) ** 2 if t > 0.78 else 0),
           m=12, k=0.02, kc=0.01, hair=1, color="@tail", bands=[[0.0, 0.5, "@saddle"]])

# ---- the coat: black and tan, smooth (no agouti ticking); the saddle a blanket over back and flanks, the nape black
for s in shapes(d): s.pop("pat", None)
sd = shape(d, "saddle"); sd["r"] = [sd["r"][0] * 1.3, 0.14, 0.22]; sd["c"] = [sd["c"][0] - 0.04, sd["c"][1] - 0.005, 0]
sd["op"] = "paint"; sd["kc"] = 0.03
over(d, "nape", op="paint", kc=0.03)
# the black mask over the muzzle, up to the eyes
mz = shape(d, "muzzle")
# (the black strongest at the nose, fading up the muzzle into the tan: two soft paints, the dark one forward)
add(d, paint("maskFade", [mz["c"][0] - mz["r"][0] * 0.3, mz["c"][1] + 0.004, 0], [mz["r"][0] * 0.8, mz["r"][1] * 1.3, mz["r"][2] * 1.6], "@maskDark", 0.03, bone="head"))
add(d, paint("mask", [mz["c"][0] + mz["r"][0] * 0.5, mz["c"][1], 0], [mz["r"][0] * 0.9, mz["r"][1] * 1.4, mz["r"][2] * 1.6], "@black", 0.02, bone="head"))
over(d, "lip", color="@black"); over(d, "jaw", color="@lipDark")
d["c"] = {"body": "#b07a44", "muzzle": "#1c1814", "ear": "#2a221c", "leg": "#b8824a", "tail": "#9a6a3e", "eye": "#8a5420",
          "saddle": "#1a1614", "belly": "#d2a878", "chestc": "#c89660", "throat": "#cc9a64", "mask": "#c08a52", "head": "#a8743e",
          "muzzleC": "#6a4a2c", "maskDark": "#6a4a30", "lip": "#1c1814", "lipDark": "#3a2a1e", "nose": "#101010", "earIn": "#8a6a4e", "foot": "#bc8850",
          "lid": "#141210", "tip": "#1a1614", "black": "#1a1614"}
d["coats"] = [{"name": "black and tan"}, {"name": "black and tan"},
              {"name": "sable", "body": "#8a7254", "saddle": "#3a3028", "head": "#8a7052", "mask": "#9a8060", "leg": "#a88a60", "tail": "#6e5a44"},
              {"name": "black", "body": "#1e1a18", "saddle": "#161412", "head": "#201c1a", "mask": "#24201c", "leg": "#24201c", "foot": "#2a2420",
               "tail": "#1e1a18", "belly": "#2a2420", "chestc": "#26221e", "throat": "#2a2420", "earIn": "#3a3430"}]
d["_coats"] = "COATS: black and tan mostly; the sable (wolf-grey, the hairs tipped black) and the all-black shepherd"
d["_about"] = ("THE GERMAN SHEPHERD DOG (2026-11-21, code/tools/creaturegen/rework/carn/shepherd_dog.py): built from the grey wolf (its rig "
               "and sculpt) at .82 and reshaped -- the trunk shortened to .95, the back sloping to a croup 5 cm lower, the hind legs "
               "angled back below the stifle, a deeper brisket; the wolf's cheek ruff gone, the muzzle 12% longer, big erect ears "
               "(1.45x); a bushy tail hanging low in a slight curve (one sweep, black above at the root); black and tan -- the black "
               "saddle (a paint blanket over back and flanks), black nape and muzzle mask, tan legs, chest and cheeks. Written whole "
               "by its script.")
run("mammals/shepherd-dog", "shepherd-dog", d, head=0.24)
