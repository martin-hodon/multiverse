# THE RACCOON (2026-11-21, rework/carn/raccoon.py; replaces the kin "red panda recoloured"). What makes it a raccoon:
# a stout grizzled-grey climber, 55 cm nose to rump and 28 cm at the shoulder, the back HUNCHED -- the hind legs
# longer, the spine rising to its top over the hips; a broad face with fluffy cheeks, a POINTED muzzle, the BLACK MASK
# across the eyes between a white brow and a white muzzle, a dark stripe down the bridge of the nose; rounded
# white-rimmed ears; dark legs on HAND-LIKE paws (five long fingers spread on the ground); a bushy 28 cm tail with five
# black RINGS and a black tip. Base: the red panda (its rig and sculpt: the procyonid build, the fleece) at 1.1, the
# hind raised, the muzzle stretched, its tail replaced by one ringed sweep, the colours and face paints its own.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/redpanda")
scale_def(d, 1.1)
d["name"] = "raccoon"; d.pop("variants", None)
# ---- the hunch: hind legs longer (hips up 4 cm), the loin arched
lift(d, 0.004, 0.04)
move(d, "saddle", -0.01, 0.012, 0); grow(d, "saddle", 1.0, 1.1, 1.05)
move(d, "rump", 0, 0.008, 0); grow(d, "rump", 1.04, 1.04, 1.04)
grow(d, "barrel", 1.04, 1.05, 1.06)
# ---- the head: a longer, pointed muzzle, fuller cheeks, smaller rounder ears
snout(d, 1.3, fz=0.92)
grow(d, "cheek", 1.12, 1.05, 1.12); move(d, "cheek", -0.004, -0.002, 0)
ear_fin(d, 0.9, 0.82, 0.9, color="@ear", inner="@earIn", rimColor="@white")
for s in shapes(d):
    if s.get("type") == "fin": s["rim"] = s.get("rim", 0.004) * 1.4

# ---- the face paints: the mask, the white brow and muzzle, the dark bridge stripe
e = d["sculpt"]["eyes"]["at"]; sn = shape(d, "snout")
for i in ("pTear",): drop(d, i)
add(d, paint("mask", [e[0] - 0.002, e[1] - 0.004, e[2] + 0.01], [0.028, 0.016, 0.03], "@black", 0.004, bone="head", rot=[0, 0, -18], mirror=True))
add(d, paint("maskLow", [e[0] + 0.004, e[1] - 0.02, e[2] + 0.012], [0.02, 0.014, 0.03], "@black", 0.004, bone="head", rot=[0, 0, 30], mirror=True))
add(d, paint("bridgeStripe", [(sn["a"][0] + sn["b"][0]) / 2 - 0.004, sn["a"][1] + 0.012, 0], [0.036, 0.012, 0.0075], "@dark", 0.004, bone="head", rot=[0, 0, -12]))
over(d, "pBrow", c=[e[0] - 0.002, e[1] + 0.018, e[2] - 0.004], r=[0.018, 0.008, 0.022])
over(d, "pMuzzle", r=[0.03, 0.022, 0.03])
pm = shape(d, "pMuzzle"); pm["c"] = [shape(d, "nose")["c"][0] - 0.022, pm["c"][1] - 0.004, 0]
# (the nose's black painted again last: the muzzle's white must not reach it)
pn = shape(d, "pNose"); shapes(d).remove(pn); shapes(d).append(pn)
pn["c"] = shape(d, "nose")["c"]

# ---- hand-like paws: five fingers each, fore and hind
for pid, foot in (("paw", "footFL"), ("foot", "footHL")):
    p = shape(d, pid); c, r = p["c"], p["r"]
    for i, a in enumerate((-40, -18, 0, 18, 38)):
        A = math.radians(a); L = r[0] * (0.62 if i in (0, 4) else 0.78)
        x = c[0] + r[0] * 0.75 + math.cos(A) * L * 0.6; z = c[2] + math.sin(A) * (r[2] * 1.1)
        add(d, {"id": f"{pid}F{i}", "type": "ell", "bone": foot, "c": [round(x, 4), c[1] - r[1] * 0.25, round(z, 4)], "r": [L * 0.55, r[1] * 0.55, r[2] * 0.2],
                "rot": [0, -a, 0], "k": 0.003, "color": "@paw", "mirror": True})
    grow(d, pid, 0.9, 1.0, 1.05)
drop(d, "^claw")

# ---- the TAIL: bushy, ringed, held out low
ru = shape(d, "rump"); root = [ru["c"][0] - ru["r"][0] * 0.7, ru["c"][1] + ru["r"][1] * 0.3]
tail_arc(d, root, 0.5, -0.72, -1.48, 0.04, 0.04, n=6, sway=12, speed=0.5)
rings = [[0.2 + i * 0.14, 0.27 + i * 0.14, "@black"] for i in range(5)] + [[0.9, 1.0, "@black"]]
tail_sweep(d, lambda t: 0.034 + 0.02 * math.sin(min(1, t * 2) * math.pi / 2) - (0.022 * ((t - 0.8) / 0.2) ** 2 if t > 0.8 else 0),
           m=16, k=0.02, kc=0.003, hair=0.15, pat="agouti", color="@tail", bands=rings, fleece={"amp": 0.004, "size": 0.016})

# ---- colours: grizzled grey, darker back, paler below; dark legs
for i in ("belly", "breast", "throat"): over(d, i, color="@belly")
for i in ("arm", "forearm", "shank"): over(d, i, color="@leg")
d["c"] = {"body": "#7e786e", "muzzle": "#e8e4dc", "ear": "#6e685e", "leg": "#3e3934", "tail": "#8a8070", "eye": "#0e0806",
          "nose": "#141010", "white": "#ece8e0", "black": "#16120f", "head": "#8a8478", "back": "#5c564e", "belly": "#a29c90",
          "earIn": "#a8a296", "paw": "#2e2a26", "lid": "#100c0a", "tip": "#16120f", "dark": "#3a3530"}
d["coats"] = [{}, {"name": "brown", "colors": {"body": "#7e6e5a", "head": "#8a7a64", "back": "#5e5040", "tail": "#8a785e", "belly": "#a08e76"}},
              {"name": "pale", "colors": {"body": "#9a948a", "head": "#a49e94", "back": "#7a746a", "tail": "#a49c8c", "belly": "#b8b2a6"}}]
d["_about"] = ("THE RACCOON (2026-11-21, code/tools/creaturegen/rework/carn/raccoon.py): built from the red panda (its rig, sculpt and fleece) "
               "at 1.1 and reshaped -- the hind legs longer and the loin arched (the hunch), a muzzle 30% longer and pointed, fuller "
               "cheeks, smaller rounded white-rimmed ears; the black mask across the eyes, a white brow and muzzle, a dark stripe down "
               "the bridge (paints); hand-like paws with five long fingers, fore and hind; a bushy ringed tail (one sweep: five black "
               "rings and a black tip); grizzled grey, darker on the back, dark legs. Written whole by its script.")
run("mammals/raccoon", "raccoon", d, head=0.13)
