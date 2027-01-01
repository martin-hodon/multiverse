# ORTHOCERAS (2026-12-21, rework/mesozoic/orthoceras.py) -- the straight-shelled nautiloid of the Ordovician seas
# (Orthoceras regulare and its kin, the "straight horns" of the Baltic limestones): a long, slowly tapering CONE of a
# shell, chambered inside (the septa show as faint rings, the growth lines as fine bands), a soft head with a hood, eyes
# and a crown of short tentacles at the open end; it swam level, shell out behind. Built on the chambered nautilus
# (sea/nautilus.json, dozen/dlib.py load): its head, hood, eyes, funnel and tentacles kept, its coiled shell swapped for
# the straight cone. Writes assets/creatures/sea/orthoceras.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.0
d = load("sea/nautilus")
d["name"] = "orthoceras"
drop(d, r"^(whorl\d+|shoulder\d+|core|navel|flame\d+_\d+|opening)$")
Y = -0.0817                                    # (the head's axis: the shell lies along it, behind)
X0, X1 = -0.008, -0.39                          # (the aperture, the shell's apex)
R0, R1 = 0.043, 0.004
rad = lambda x: R1 + (R0 - R1) * (x - X1) / (X0 - X1)
sh = [{"id": "shell", "type": "cone", "a": [X0, Y, 0], "b": [X1, Y, 0], "ra": R0, "rb": R1, "k": 0.004, "color": "@shell"},
      {"id": "apex", "type": "sphere", "c": [X1, Y, 0], "r": R1 * 1.1, "k": 0.003, "color": "@shell"},
      {"id": "lip", "type": "tube", "color": "@shellRim", "k": 0.003,
       "pts": [[X0 - 0.002, Y + (R0 + 0.001) * math.cos(2 * math.pi * k / 20), (R0 + 0.001) * math.sin(2 * math.pi * k / 20), 0.0025] for k in range(21)]},
      {"id": "mouthCut", "type": "ell", "c": [X0 + 0.004, Y, 0], "r": [0.012, R0 * 0.88, R0 * 0.88], "k": 0.003, "color": "@inner", "op": "sub"}]
# growth bands: faint rings every ~2 cm down the cone, darker transverse colour bands every third
x = X0 - 0.02; i = 0
while x > X1 + 0.02:
    r = rad(x)
    sh.append({"id": f"band{i}", "type": "ell", "op": "paint", "color": "@band" if i % 3 == 0 else "@ring", "c": [round(x, 4), Y, 0],
               "r": [0.0025 if i % 3 else 0.006, round(r * 1.3, 4), round(r * 1.3, 4)], "k": 0.001, "kc": 0.002})
    x -= 0.02 * (0.55 + 0.45 * r / R0); i += 1
# a stripe down the top (the living colour some fossils keep)
sh.append({"id": "stripe", "type": "ell", "op": "paint", "color": "@band", "c": [round((X0 + X1) / 2, 4), round(Y + (R0 + R1) / 2, 4), 0], "r": [round((X0 - X1) / 2, 4), 0.006, 0.006],
           "rot": [0, 0, round(math.degrees(math.atan2(R0 - R1, X0 - X1)), 2)], "k": 0.001, "kc": 0.003})
d["sculpt"]["shape"] = sh + d["sculpt"]["shape"]
d["colors"].update({"shell": "#d8c8a4", "shellRim": "#8a6a48", "band": "#7a4a2e", "ring": "#b8a07a", "inner": "#3a2a20"})
d["coats"] = [{"name": "cream, rust bands"}, {"name": "cream, rust bands"},
              {"name": "grey, dark bands", "shell": "#c8c4b8", "shellRim": "#5a5650", "band": "#4a4640", "ring": "#a8a498"},
              {"name": "pale pink, red bands", "shell": "#e4ccc0", "shellRim": "#8a4a3e", "band": "#9a3e2e", "ring": "#c8a698"}]
for p in d["parts"]:
    if p["id"] == "body" and p.get("anim"): p["anim"].update({"axis": "y", "deg": 3, "speed": 0.25})
scale_def(d, S)
d["_about"] = ("ORTHOCERAS (2026-12-21, code/tools/creaturegen/rework/mesozoic/orthoceras.py) -- EXTINCT: a straight-shelled nautiloid cephalopod of "
               "the Ordovician seas (Orthoceras regulare, ~470-460 million years ago; the 'orthocone' limestones of Sweden and the Baltic; its "
               "kin worldwide). ~45 cm with the tentacles. A long, slowly tapering straight CONE of a shell (`cone`), chambered inside, the "
               "growth rings and rust colour bands painted on, a stripe down the top; at the open end the nautilus's soft head, hood, eyes, "
               "funnel and crown of short tentacles. It swam level, shell trailing. Cream with rust bands; grey and pale pink coats. Written "
               "whole by its script; nothing patches it after.")
save("sea/orthoceras", d)
index("creatures/sea/orthoceras", "creatures/sea/")
check(["creatures/sea/orthoceras"])
if "--shot" in sys.argv: shot("creatures/sea/orthoceras", "orthoceras", sys.argv[sys.argv.index("--shot") + 1], head=(0.0, Y * S, 0.14))
