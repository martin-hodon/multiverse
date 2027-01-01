# THE VIRGINIA OPOSSUM (2026-11-21, rework/carn/opossum.py; replaces the kin "rat at 2.0"). What makes it an opossum:
# a cat-sized marsupial, 45 cm nose to rump and 18 cm at the shoulder, a stout low body with a hunched back, a LONG
# POINTED snout ending in a PINK NOSE, a WHITE FACE (cream to the ears, a faint dark line above each eye), black beady
# eyes, thin NAKED round ears, BLACK with pale tips; the body GRIZZLED GREY -- white-tipped guard hairs over dark
# underfur -- the legs BLACK down to pink-toed, hand-like feet (the hind foot's thumb set apart); a BARE SCALY prehensile
# tail ~30 cm, BLACK at the root third and pinkish white beyond. Base: the brown rat (its rig and sculpt: the snout,
# naked ears, five-toed hands, scaly sweep tail) at 1.6, the body fuller and higher on its legs, the snout lengthened,
# the ears re-coloured black, its own colours.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/rat")
scale_def(d, 1.6)
d["name"] = "opossum"; d.pop("variants", None)
d["shy"] = 4
lift(d, 0.02, 0.026)
for i, (gx, gy, gz) in (("rump", (1.05, 1.15, 1.18)), ("loin", (1.05, 1.15, 1.15)), ("chest", (1.0, 1.1, 1.1)), ("belly", (1.0, 1.1, 1.1))):
    grow(d, i, gx, gy, gz)
move(d, "rump", 0, 0.008, 0); move(d, "loin", 0, 0.006, 0)
for s in shapes(d):
    if region(s) in ("fore", "hind") and s.get("type") == "cone" and not s["id"].startswith("toe"): s["ra"] *= 1.15; s["rb"] *= 1.2
grow(d, "thigh", 1.05, 1.1, 1.1)
# ---- the head: a long pointed snout, ears rounder and thinner
snout(d, 1.35, fz=0.85, fy=0.9)
grow(d, "skull", 1.05, 0.95, 1.05)
ear_fin(d, 1.0, 0.95, 1.0, color="@ear", inner="@earIn", rimColor="@earTip")

# ---- the TAIL: bare and scaly, black at the root third, pinkish white beyond (the rat's scale rings kept, faint)
t = shape(d, "tail")
t["bands"] = [[0.0, 0.34, "@tailBase"]] + [b for b in t["bands"] if b[0] > 0.34]
over(d, "tailRoot", color="@tailBase")

# ---- the coat: grizzled grey body, black legs, white face, pink nose and toes
for s in shapes(d):
    if region(s) in ("body", "neck") and s.get("color") in ("@body", "@front", "@belly"):
        s["pat"] = "agouti"; s["hair"] = 0.2
for i in ("arm", "forearm", "thigh", "shin", "paw", "hfoot"): over(d, i, color="@leg")
grow(d, "hfoot", 0.75, 1.1, 1.3)
for i in ("skull", "cheek", "snout", "bridge", "whiskerPad", "lip", "jaw"): over(d, i, color="@face")
e = d["sculpt"]["eyes"]["at"]
add(d, paint("eyeLine", [e[0] - 0.006, e[1] + 0.006, e[2] - 0.002], [0.012, 0.003, 0.008], "@line", 0.003, bone="head", rot=[0, 0, -12], mirror=True))
add(d, paint("eyeRing", list(e), [0.0075, 0.0065, 0.0075], "@line", 0.003, bone="head", mirror=True))
sk = shape(d, "skull")
add(d, paint("crown", [sk["c"][0] - sk["r"][0] * 0.7, sk["c"][1] + sk["r"][1] * 0.6, 0], [0.025, 0.016, 0.028], "@body", 0.008, bone="head"))
d["c"].update({"body": "#7a7670", "front": "#7a7670", "belly": "#a8a49c", "head": "#ece6da", "face": "#ece6da", "cheek": "#ece6da",
               "muzzle": "#ece6da", "chin": "#e8e0d4", "pad": "#e8dcd4", "leg": "#1e1a18", "foot": "#e6b4b0", "hand": "#e6b4b0",
               "nose": "#e8a0a8", "ear": "#1a1616", "earIn": "#2a2222", "earTip": "#e8dcd4", "eye": "#060404", "lid": "#100c0a",
               "tail": "#e8d4cc", "ring": "#d8c0b8", "tailBase": "#2a2420", "line": "#5a5248", "whisker": "#e8e2da"})
d["coats"] = [{"name": "grey"}, {"name": "grey"},
              {"name": "dark", "body": "#4a4642", "front": "#4a4642", "belly": "#6a6660", "line": "#3a3430"},
              {"name": "pale", "body": "#b4b0a8", "front": "#b4b0a8", "belly": "#cac6be"}]
d["_coats"] = "COATS: grizzled grey mostly; the dark, near-black-bodied phase of the south and pale whitish animals"
d["_about"] = ("THE VIRGINIA OPOSSUM (2026-11-21, code/tools/creaturegen/rework/carn/opossum.py): built from the brown rat (its rig and "
               "sculpt: the snout, naked ears, five-toed hands, the scaly sweep tail) at 1.6 and reshaped -- the body fuller and "
               "raised on longer, stouter legs, the rump higher (a hunch); the snout 35% longer and narrower; the white face with "
               "a faint dark line over each eye and dark eye rings, a pink nose, black naked ears with pale tips; a grizzled grey "
               "agouti body, black legs, pink toes; the bare scaly tail black at its root third, pinkish white beyond. "
               "Written whole by its script.")
run("mammals/opossum", "opossum", d, head=0.08)
