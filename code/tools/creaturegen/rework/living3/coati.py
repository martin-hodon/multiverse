# THE WHITE-NOSED COATI (Nasua narica; 2026-12-21, rework/living3/coati.py), reshaped from the raccoon (rework/carn/
# raccoon.py: its rig, sculpt and hands; carn/clib.py). What makes it a coati and not a raccoon: a LONG SLIM SNOUT, half
# the head's length again, the mobile nose overhanging and tipped up; no black mask -- a brown face with PALE marks
# above and below each eye and a pale band round the muzzle (white-nosed); small round ears; a slimmer body, the back
# arched, short strong legs with dark feet and long fore claws; the LONG tail (as long as the body, 50 cm), thin and
# tapering, faintly RINGED dark, CARRIED UPRIGHT, the tip curling back. 50 cm head-body, 30 cm at the shoulder.
# Coats: brown (the common), grizzled grey-brown, rufous (the southern ring-tailed coati's warm tone).
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import *                     # noqa: F401,F403
import l3lib

d = load("mammals/raccoon")
d["name"] = "coati"
d.pop("variants", None)
# ---- the body slimmer (z), the rump a little lower, the back arched
for s in shapes(d):
    if region(s) in ("body", "neck"): map_shape(s, lambda p: [p[0], p[1], p[2] * 0.86], 1.0, [1, 0.95, 0.86])
grow(d, "belly", 1.0, 0.9, 0.92); move(d, "belly", 0, 0.012, 0)
# ---- the LONG SNOUT: the face before the eyes stretched, slimmed, the nose big and tipped up
e0 = d["sculpt"]["eyes"]["at"][0]
snout(d, 2.4, x0=e0 - 0.012, fy=0.72, fz=0.6)
nz = shape(d, "nose"); sn = shape(d, "snout")
sn["b"][1] += 0.008; sn["rb"] *= 0.9
nz["c"] = [sn["b"][0] + 0.009, sn["b"][1] + 0.006, 0]; nz["r"] = [0.012, 0.011, 0.0125]
grow(d, "chin", 1.3, 0.9, 0.8)
grow(d, "cheek", 0.85, 0.92, 0.82); grow(d, "cranium", 1.0, 0.92, 0.86); grow(d, "forehead", 1.0, 0.9, 0.85)
d["nose"][1] = nz["c"][1]
# ---- small round ears
ear_fin(d, fx=0.85, fy=0.85, fz=0.85, dy=-0.004)
for s in shapes(d):
    if s.get("type") == "fin" and s["id"].startswith("ear"): s["rimColor"] = "@pale"; s["rim"] = s.get("rim", 0.009) * 0.5
# ---- the face marks: no raccoon mask -- pale above and below the eye, a pale band round the muzzle, the snout top dark
e = d["sculpt"]["eyes"]["at"]
drop(d, "mask", "maskLow", "bridgeStripe")
over(d, "pBrow", c=[e[0] + 0.004, e[1] + 0.014, e[2] - 0.004], r=[0.014, 0.006, 0.014], color="@pale")
over(d, "pCheek", c=[e[0] + 0.006, e[1] - 0.016, e[2] + 0.002], r=[0.016, 0.008, 0.016], color="@pale", rot=[0, 0, -10])
over(d, "pMuzzle", c=[sn["b"][0] - 0.006, sn["b"][1] - 0.002, 0], r=[0.02, 0.02, 0.03], color="@pale")
add(d, paint("eyeDark", [e[0] + 0.002, e[1], e[2] - 0.001], [0.012, 0.007, 0.012], "@dark", 0.003, bone="head", mirror=True))
add(d, paint("snoutTop", [(sn["a"][0] + sn["b"][0]) / 2, sn["a"][1] + 0.01, 0], [0.04, 0.012, 0.012], "@dark", 0.004, bone="head"))
over(d, "pNose", color="@nose")
# ---- the TAIL: long, thin, tapering, ringed, CARRIED UPRIGHT, the tip curling back
root = shape(d, "tail")["pts"][0][:2]
tail_arc(d, root, 0.42, 0.12, 1.3, 0.03, 0.022, n=7, sway=10, speed=0.5)
tail_sweep(d, lambda t: 0.027 - 0.019 * t, m=18, k=0.012, kc=0.003, hair=0.15, color="@tail", pat="agouti",
           bands=[[0.12 + 0.11 * i, 0.17 + 0.11 * i, "@ring"] for i in range(8)])
# ---- the legs: dark feet, the long fore claws (the raccoon's fingers stay)
for i in ("forearm", "shank"): over(d, i, color="@leg")
d["c"] = {"body": "#7a5a3c", "head": "#6e5236", "back": "#6a4c30", "belly": "#a88c6a", "muzzle": "#e6dccc", "ear": "#5e4630",
          "earIn": "#c0a888", "pale": "#ece4d4", "white": "#ece4d4", "black": "#2a2018", "dark": "#3a2a1c", "leg": "#4a3624",
          "paw": "#241a12", "tail": "#7a5c40", "ring": "#4a3624", "tip": "#2a2018", "eye": "#0e0806", "nose": "#1c1612", "lid": "#100c0a"}
d["coats"] = [{"name": "brown"}, {"name": "brown"},
              {"name": "grizzled", "body": "#7e705e", "head": "#706452", "back": "#6a5e4c", "tail": "#7a6c5a", "ring": "#4c4234"},
              {"name": "rufous", "body": "#9a6438", "head": "#865632", "back": "#84542e", "tail": "#9a643a", "ring": "#5a3a20", "belly": "#c09a70"}]
d["_about"] = ("THE WHITE-NOSED COATI (Nasua narica; 2026-12-21, code/tools/creaturegen/rework/living3/coati.py): reshaped from the "
               "raccoon (its rig, sculpt and hands; carn/clib.py) -- a LONG SLIM upturned SNOUT (the face before the eyes "
               "doubled), the big mobile nose overhanging; no black mask: a brown face, PALE marks above and below the eyes and a "
               "pale band round the muzzle; small round pale-rimmed ears; a slimmer body, short legs with dark feet and long fore "
               "claws; the long thin tapering TAIL faintly RINGED dark, CARRIED UPRIGHT, the tip curling back. 50 cm head-body, "
               "50 cm tail, 30 cm at the shoulder. Coats: brown, grizzled, rufous.")
save("mammals/coati", d)
l3lib.index("creatures/mammals/coati", "creatures/mammals/")
l3lib.check("creatures/mammals/coati")
if "--shot" in sys.argv:
    hd = d["head"]
    l3lib.face("creatures/mammals/coati", "coati", hd[0] + 0.05, hd[1] - 0.01, 0.36, views="side,q")
