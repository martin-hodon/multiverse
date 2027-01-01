# THE HONEY BADGER / RATEL (Mellivora capensis; 2026-12-20, rework/living3/honey_badger.py), reshaped by region from the
# European badger (its rig, sculpt and claws; carn/clib.py). What makes it a ratel and not a badger: no striped face --
# the coat split in two along the flank: JET BLACK below (legs, belly, the lower flanks, the whole face below the eyes)
# and a SILVER-WHITE/GREY CAPE from the crown over the neck and back to the tail, the edge running level along the side;
# the body less wedge-shaped, the back flatter, a broad blunt head with SMALL eyes and the ears no more than tiny ridges
# (no visible pinnae); a short thick tail, grey above; LONG pale FORE CLAWS (4 cm, for digging), the hind claws short.
# 70 cm head-body, 25 cm at the shoulder, an 18 cm tail. Coats: silver (the common cape), grey (a darker cape), the
# all-black form of the Congo forests.
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "carn"))
from clib import *                     # noqa: F401,F403 (load, save, shapes, shape, region, grow, move, over, drop, add, paint, lift, shorten, ear_fin, snout)
import l3lib

d = load("mammals/badger")
d["name"] = "honey-badger"
d["shy"] = 3
d.pop("variants", None)
scale_def(d, 0.94)
lift(d, 0.02, 0.016)
# ---- the body: the badger's wedge and skirt gone, the back flatter and longer, the rump lower
drop(d, "fringe")
move(d, "rump", 0, -0.008, 0); grow(d, "rump", 1.0, 0.95, 0.95); move(d, "hips", 0, -0.01, 0)
grow(d, "chest", 1.05, 1.05, 1.08); grow(d, "shoulder", 1.05, 1.08, 1.1); move(d, "shoulder", 0, 0.006, 0)
grow(d, "barrel", 1.03, 1.0, 1.0)
grow(d, "belly", 0.96, 0.9, 0.95); move(d, "belly", 0, 0.008, 0)
for s in shapes(d):
    if region(s) == "fore" and s.get("type") == "cone": s["ra"] *= 1.12; s["rb"] *= 1.12
grow(d, "paw", 1.08, 1.0, 1.1)
# ---- the head: broader and blunter, the snout shorter, the eyes small, the ears tiny ridges
snout(d, 0.74, fy=1.08, fz=1.15)
grow(d, "cranium", 1.0, 0.98, 1.14); grow(d, "cheek", 1.05, 1.05, 1.15); grow(d, "jaw", 0.95, 1.05, 1.1)
drop(d, "ear")   # (the ear: a tiny ridge only -- the cape's edge runs over where it sits)
d["sculpt"]["eyes"]["r"] *= 0.85
# ---- the LONG FORE CLAWS: each stretched forward 2.3x from its root (kept at the ground), pale horn
for i in range(5):
    c = shape(d, f"claw{i}"); p0 = c["pts"][0]
    c["pts"] = [[p0[0] + (p[0] - p0[0]) * 2.3, p[1], p[2], p[3] * 1.15] for p in c["pts"]]
    c["color"] = "@claw"
for i in range(5): over(d, f"hclaw{i}", color="#3a3632")
# ---- the coat: the badger's face-stripe pattern gone; black, the cape painted
for s in shapes(d):
    if s.get("pat") == "badger": s.pop("pat")
    if s.get("color") in ("@body", "@muzzle", "@white"): s["color"] = "@body"
for i in ("arm", "forearm", "shank", "thigh"): over(d, i, color="@leg")
over(d, "paw", color="@paw"); over(d, "foot", color="@paw"); over(d, "tail", color="@tail")
ba, ru, ch, cr = shape(d, "barrel"), shape(d, "rump"), shape(d, "chest"), shape(d, "cranium")
yb = ba["c"][1] + ba["r"][1] * 0.15          # the cape's edge on the flank: a little above the barrel's middle
H = 0.16
# (the CAPE: big soft paints whose lower surface is the edge, levelled by a wide z radius; trunk, neck, crown, tail)
x_tail, x_neck = ru["c"][0] - ru["r"][0] * 1.0, ch["c"][0] + ch["r"][0] * 0.4
for i in range(7):   # (seven overlapping a third of the length each: the edge scallops by under 5 mm)
    t = i / 6; x = x_tail + (x_neck - x_tail) * t
    add(d, paint(f"cape{i}", [x, yb + H + 0.012 * (1 - t), 0], [(x_neck - x_tail) / 3.0, H, 0.34], "@cape", 0.01))
nk = shape(d, "neck")["pts"]
add(d, paint("capeNeck", [nk[1][0], nk[1][1] + 0.105, 0], [0.09, 0.1, 0.2], "@cape", 0.012, bone="neck"))
e = d["sculpt"]["eyes"]["at"]
add(d, paint("capeCrown", [cr["c"][0] - 0.01, e[1] + 0.012 + 0.08, 0], [0.085, 0.08, 0.16], "@cape", 0.008, bone="head"))
add(d, paint("earRidge", [d["ears"][0], d["ears"][1] - 0.002, d["ears"][2] + 0.008], [0.012, 0.006, 0.012], "@cape", 0.004, bone="head", mirror=True))
tl = shape(d, "tail")["pts"]
add(d, paint("capeTail", [tl[4][0], tl[4][1] + 0.04, 0], [0.07, 0.045, 0.1], "@cape", 0.008, bone="tail"))
d["c"] = {"body": "#151311", "muzzle": "#151311", "ear": "#1a1816", "leg": "#0e0d0c", "tail": "#1c1a18", "eye": "#0e0a08",
          "nose": "#0c0a0a", "white": "#151311", "paw": "#0c0b0a", "lid": "#0a0808", "claw": "#c8bca4", "pad": "#1a1614",
          "cape": "#c9c6bc", "earIn": "#2a2622"}
d["coats"] = [{"name": "silver"}, {"name": "silver"},
              {"name": "grey", "cape": "#8e8b84"},
              {"name": "black (Congo)", "cape": "#2a2826"}]
d["_about"] = ("THE HONEY BADGER / RATEL (Mellivora capensis; 2026-12-20, code/tools/creaturegen/rework/living3/honey_badger.py): reshaped "
               "by region from the European badger (its rig, sculpt and claws, carn/clib.py) at .94 -- the badger's skirt and wedge "
               "gone, the back flatter, the legs a little longer and the forelegs stouter; a broad blunt head, the snout shortened, "
               "small eyes, the ears reduced to tiny ridges; LONG pale FORE CLAWS (stretched 2.3x), short dark hind claws; JET "
               "BLACK below and on the legs and face, a SILVER-WHITE CAPE (paints) from the crown over the neck and back to the "
               "short thick tail, its edge level along the flank. 70 cm head-body. Coats: silver, grey, black (Congo).")
save("mammals/honey-badger", d)
l3lib.index("creatures/mammals/honey-badger", "creatures/mammals/")
l3lib.check("creatures/mammals/honey-badger")
if "--shot" in sys.argv:
    hd = d["head"]
    l3lib.face("creatures/mammals/honey-badger", "honey-badger", hd[0] + 0.03, hd[1], 0.3, views="side,q,top")
