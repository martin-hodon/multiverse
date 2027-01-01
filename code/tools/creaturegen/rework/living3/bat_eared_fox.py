# THE BAT-EARED FOX (Otocyon megalotis; 2026-12-21, rework/living3/bat_eared_fox.py), reshaped from the fennec
# (rework/mammalsA/fennec.py: its rig, sculpt and ear fins; carn/clib.py). Not a fennec in grey: a bigger (50 cm
# head-body, 35 cm at the shoulder), longer-legged little fox whose ENORMOUS ears are BROAD -- wide ovals as wide as
# half their 13 cm height, set out to the sides, dark-backed and dark-rimmed, pale within; a short pointed muzzle with a
# BLACK MASK (a band through the eyes down onto a black muzzle and chin) under a pale forehead; LEGS BLACK from the elbow
# and the knee down; a grizzled buff-grey body, paler below; a bushy tail with a black stripe above and a BLACK TIP.
# Coats: grey (Southern), tawny (the eastern race), pale.
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import *                     # noqa: F401,F403
import l3lib

d = load("mammals/fennec")
d["name"] = "bat-eared-fox"
d.pop("variants", None)
scale_def(d, 1.3)
lift(d, -0.025, -0.025)      # (the fennec's stilts shortened: a compact little fox)
# ---- the head: the muzzle a little shorter and finer, the forehead broad
snout(d, 0.92, fy=0.92, fz=0.92)
grow(d, "cranium", 1.0, 1.0, 1.06)
# ---- the EARS: broad ovals, wider than the fennec's spear points, tipped out a little more
ear_fin(d, fx=1.55, fy=1.0, fz=1.05, curl=0.06)
# ---- the tail: bushier, the black tip longer, a black stripe along its top
tl = shape(d, "tail")
tl["pts"] = [p[:3] + [p[3] * 1.3] for p in tl["pts"]]
tl["bands"] = [[0.72, 1.0, "@tip"]]
pts = tl["pts"]
for i, g in enumerate((0.15, 0.35, 0.55)):
    p = pts[int(g * (len(pts) - 1))]
    add(d, paint(f"tailStripe{i}", [p[0], p[1] + p[3] * 0.9, 0], [0.03, p[3] * 0.5, p[3] * 0.55], "@tip", 0.006, bone="tail"))
# ---- the BLACK LEGS: forearm/pastern/paw and gaskin/hock/hpaw dark; the upper limbs grizzled
for i in ("forearm", "pastern", "paw", "gaskin", "hock", "hpaw"):
    over(d, i, color="@leg")
    s = shape(d, i); s.pop("pat", None)
ar = shape(d, "arm")["pts"]
add(d, paint("armDark", [ar[-1][0], ar[-1][1] + 0.012, ar[-1][2]], [0.03, 0.03, 0.03], "@leg", 0.012, bone="legFLu", mirror=True))
# ---- the MASK: the eye band and the muzzle black, the forehead and cheeks pale grizzled
e = d["sculpt"]["eyes"]["at"]
over(d, "muzzle", color="@black"); over(d, "jaw", color="@black"); over(d, "lip", color="@black"); over(d, "bridge", color="@head")
over(d, "cheek", color="@cheekc"); over(d, "brow", color="@brow")
drop(d, "streak")
mz = shape(d, "muzzle")
add(d, paint("maskEye", [e[0] + 0.002, e[1] - 0.004, e[2] + 0.006], [0.022, 0.015, 0.03], "@black", 0.005, bone="head", mirror=True))
add(d, paint("maskLine", [(e[0] + mz["b"][0]) / 2, (e[1] + mz["b"][1]) / 2 - 0.004, e[2] * 0.7], [0.03, 0.015, 0.03], "@black", 0.005,
             bone="head", mirror=True, rot=[0, 0, -25]))
add(d, paint("bridgeDark", [mz["b"][0] - 0.012, mz["b"][1] + 0.008, 0], [0.02, 0.008, 0.01], "@black", 0.004, bone="head"))
d["c"] = {"body": "#867c6c", "saddle": "#6e665a", "head": "#8e8574", "mask": "#a49a88", "cheekc": "#b0a694", "brow": "#cec4b0",
          "muzzleC": "#1c1814", "muzzle": "#1c1814", "lip": "#1c1814", "black": "#15120f", "belly": "#d6cebe", "chestc": "#c8c0b0",
          "throat": "#cbc3b2", "ear": "#4e483e", "earIn": "#cfc6b6", "earRim": "#24201c", "leg": "#1e1a16", "foot": "#1a1612",
          "tail": "#7a7264", "tip": "#15120f", "gland": "#15120f", "eye": "#1a120c", "streak": "#15120f", "nose": "#0e0c0a", "lid": "#100c0a"}
d["coats"] = [{"name": "grey"}, {"name": "grey"},
              {"name": "tawny (East Africa)", "body": "#a8926e", "saddle": "#907a5a", "head": "#b09a78", "tail": "#9a8462", "ear": "#86704e"},
              {"name": "pale", "body": "#b4ae9e", "saddle": "#9e9888", "head": "#bcb6a6", "tail": "#a8a292"}]
d["_about"] = ("THE BAT-EARED FOX (Otocyon megalotis; 2026-12-21, code/tools/creaturegen/rework/living3/bat_eared_fox.py): reshaped from "
               "the fennec (its rig, sculpt and ears; carn/clib.py) at 1.3, the legs lengthened -- 50 cm head-body, 35 cm at the "
               "shoulder; ENORMOUS BROAD ears (13 cm, wide ovals, dark-backed and dark-rimmed, pale within); a short fine muzzle "
               "with a BLACK MASK through the eyes onto a black muzzle, a pale forehead; the LEGS BLACK below the elbow and knee; "
               "grizzled buff-grey, paler below; a bushy tail with a black stripe above and a black tip. Eats termites. "
               "Coats: grey, tawny (East Africa), pale.")
save("mammals/bat-eared-fox", d)
l3lib.index("creatures/mammals/bat-eared-fox", "creatures/mammals/")
l3lib.check("creatures/mammals/bat-eared-fox")
if "--shot" in sys.argv:
    hd = d["head"]
    l3lib.face("creatures/mammals/bat-eared-fox", "bat-eared-fox", hd[0] + 0.02, hd[1] + 0.02, 0.32, views="side,q")
