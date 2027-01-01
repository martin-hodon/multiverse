# DEINOSUCHUS (2026-12-21, rework/mesozoic/deinosuchus.py) -- the "terrible crocodile" of the Late Cretaceous coasts
# of North America, a giant alligatoroid: ~9 m, the body of a crocodile at 2.5 times the size, a BROAD, ROUNDED SNOUT
# swelling at its tip (the bulbous nasal rosette), stout blunt teeth (for turtle shells and dinosaur bones), heavy back
# armour of pitted osteoderms. Built on the Nile crocodile (others/crocodile.json, dozen/dlib.py load): its body, legs,
# armour and tail kept, the snout widened and its tip swollen, the teeth re-cut as stout cones (mlib.py cone_teeth),
# scaled 2.5. Writes assets/creatures/dinosaurs/deinosuchus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 2.5
d = load("others/crocodile")
d["name"] = "deinosuchus"
d.pop("variants", None)
# ---- 1. the BROAD SNOUT: everything on the head and jaw ahead of the eyes 1.3x wider (its sides spread, its widths grown)
W = 1.3; X0 = 0.96
f = lambda x: 1 + (W - 1) * min(1.0, max(0.0, (x - 0.86) / 0.14))    # (1 behind the eyes, W from just ahead of them: no step)
for q in shapes(d):
    if q.get("bone") not in ("head", "jaw"): continue
    if "c" in q:
        q["c"] = [q["c"][0], q["c"][1], q["c"][2] * f(q["c"][0])]
        if isinstance(q.get("r"), list): q["r"] = [q["r"][0], q["r"][1], q["r"][2] * f(q["c"][0])]
    if "pts" in q and q["type"] in ("tube", "sweep"):
        q["pts"] = [[p[0], p[1], p[2] * f(p[0]), p[3] * (1.15 if p[0] > X0 and q["id"] == "snout" else 1.0)] + p[4:] for p in q["pts"]]
grow(d, "rosette", 1.25, 1.35, 1.35); move(d, "rosette", 0.01, 0.006, 0)
grow(d, "nares", 1.3, 1.2, 1.3)
grow(d, "skull", 1.0, 1.1, 1.12); grow(d, "chin", 1.2, 1.1, 1.3)
# ---- 2. the teeth: stout blunt cones down the upper jaw and up the lower, the 4th lower and the front upper bigger
drop(d, r"^(toothU\d+|toothL\d+)$")
lipz = lambda x: (0.1664 - (x - 0.86) * 0.2525) * f(x) - 0.014     # (just inside the lip line, widened with it)
up = lambda t: [0.98 + 0.36 * t, 0.252, lipz(0.98 + 0.36 * t)]
lo = lambda t: [1.01 + 0.31 * t, 0.232, lipz(1.01 + 0.31 * t) - 0.008]
d["sculpt"]["shape"] += cone_teeth("toothU", up, 8, 0.046, 0.009, bone="head", down=True, lean=0.05, big=(5, 6), color="@tooth")
d["sculpt"]["shape"] += cone_teeth("toothL", lo, 6, 0.042, 0.0085, bone="jaw", down=False, lean=-0.05, big=(3,), color="@tooth")
# ---- 3. colours, coats, size
d["colors"].update({"back": "#33362a", "flank": "#4c4c38", "belly": "#c4ba90", "scute": "#1e2016", "band": "#16180f", "inter": "#626046",
                    "plate": "#3e4430", "flankBar": "#282c20", "keel": "#262a1c", "tooth": "#d8ceb0"})
d["coats"] = [{"name": "dark olive"}, {"name": "dark olive"},
              {"name": "grey-brown", "back": "#3e3830", "flank": "#5a5244", "belly": "#cfc4a4", "scute": "#24201a", "band": "#1a1712", "inter": "#6e6452",
               "plate": "#4a4236", "flankBar": "#302a22", "keel": "#2a2620"},
              {"name": "blackish", "back": "#24261e", "flank": "#36382c", "belly": "#b4ac8c", "scute": "#141510", "band": "#0e0f0a", "inter": "#4a4a38",
               "plate": "#2c2e24", "flankBar": "#1c1e16", "keel": "#1a1c14"}]
d["flags"]["legLen"] = d["flags"].get("legLen", 0.61)
scale_def(d, S)
d["_about"] = ("DEINOSUCHUS (2026-12-21, code/tools/creaturegen/rework/mesozoic/deinosuchus.py) -- EXTINCT: a giant alligatoroid crocodylian of the Late "
               "Cretaceous coasts and estuaries of North America (Campanian, ~82-73 million years ago; D. riograndensis, D. schwimmeri). ~9 m. "
               "Built on the Nile crocodile (scaled 2.5): its sprawling body, armour of osteoderms and tail kept; the snout BROADENED (1.3x) "
               "and swollen at the tip (the bulbous nasal rosette), the teeth re-cut as stout blunt cones (mlib.py cone_teeth; the bigger "
               "4th lower and front upper) for crushing turtles and seizing dinosaurs at the water's edge. Dark olive; grey-brown and blackish "
               "coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/deinosuchus", d)
index("creatures/dinosaurs/deinosuchus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/deinosuchus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/deinosuchus", "deinosuchus", sys.argv[sys.argv.index("--shot") + 1], head=(1.1 * S, 0.27 * S, 2.2))
