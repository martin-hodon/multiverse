# OURANOSAURUS NIGERIENSIS (2026-12-21, rework/extinct2/ouranosaurus.py) -- the sail-backed iguanodontian of the Early
# Cretaceous of Niger (the Elrhaz Formation, Gadoufaoua): ~8.3 m, ~2.2 t, a plant-eater like the iguanodon but with a
# tall SAIL (or hump) of long neural spines from the shoulders down the back to half way along the tail, highest over
# the hips; a long, low, FLAT-TOPPED head with a broad duck-like bill and two low BUMPS on the nose in front of the
# eyes; a small thumb spike. Built on the iguanodon (dozen/dlib.py load) -- the head flattened and drawn out, the
# bumps added, the thumb spike smaller -- and the spinosaurus's way of making a sail (mlib.py back_line + sail_fin: one
# `fin` sheet on the back line probed through the body, carried on down the tail as a crest); scaled 0.83. Writes
# assets/creatures/dinosaurs/ouranosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *

S = 0.83
d = load("dinosaurs/iguanodon")
d["name"] = "ouranosaurus"
# ---- 1. the head: longer, lower, flat-topped; a broad duck bill; two nasal bumps before the eyes
K = shape(d, "skull")["c"][:2]
head_scale(d, K, 0.86, fx=1.1)
grow(d, "bill", 1.0, 0.8, 1.3); move(d, "bill", 0.0, 0.03, 0)
grow(d, "snoutRidge", 1.0, 0.7, 1.0); move(d, "snoutRidge", 0.0, -0.04, 0)
grow(d, "face", 1.0, 0.92, 1.05)
# (the snout raised: the face, beak and jaw turned 7 degrees up about the skull -- a low level head, not a drooping one)
ROTUP = r"^(face|bill|jaw|snoutRidge|nostril|mouth)$"
a_ = math.radians(7); K2 = shape(d, "skull")["c"][:2]
def RU(p): x, y = p[0] - K2[0], p[1] - K2[1]; return [round(K2[0] + x * math.cos(a_) - y * math.sin(a_), 4), round(K2[1] + x * math.sin(a_) + y * math.cos(a_), 4)] + list(p[2:])
for i in ids(d, ROTUP):
    q = shape(d, i); q["c"] = RU(q["c"])
    if q.get("type") in ("ell", "box"): r_ = list(q.get("rot", [0, 0, 0])); r_[2] += 7; q["rot"] = r_
sr = shape(d, "snoutRidge")["c"]
d["sculpt"]["shape"].append(r4({"id": "nasalBump", "type": "ell", "bone": "head", "c": [sr[0] - 0.18, sr[1] + 0.2, 0.09], "r": [0.24, 0.13, 0.1], "rot": [0, 0, -10],
                                "k": 0.05, "color": "@brow", "pat": "scales", "frame": {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.45}, "mirror": True}))
q = shape(d, "thumbSpike"); b0 = q["pts"][0]; q["pts"] = [[b0[k] + (p[k] - b0[k]) * 0.65 for k in range(3)] + [p[3] * 0.75] for p in q["pts"]]
# ---- 2. the SAIL: one fin on the body's back line (shoulders to hips, highest over the hips), carried on down the tail
# (the tail's sheet starts a little inside the body's, so the two overlap at the hips and no seam opens between them)
tmpd = json.loads(json.dumps(d))
xs_sail = [1.3, 1.0, 0.6, 0.2, -0.2, -0.6, -1.0, -1.4, -1.9]
xs_tail = [-1.72, -2.4, -2.9, -3.4, -3.9, -4.4, -4.9]
top = back_line(tmpd, xs_sail + xs_tail, top=7.0, bottom=1.5)
SINK = 0.05
rs = [[p[0], p[1] - SINK, 0] for p in top[:len(xs_sail)]]
rt = [[p[0], p[1] - SINK, 0] for p in top[len(xs_sail):]]
hs = [0.2, 0.65, 0.95, 1.12, 1.22, 1.27, 1.27, 1.22, 1.12]
ht = [1.13, 0.92, 0.7, 0.48, 0.28, 0.12, 0.01]
d["sculpt"]["shape"] += [
    sail_fin("sail", rs, hs, bone="body", color="@sail", tip="@sailTip", tipAt=0.6, thick=0.07, slope=0.25, fair=0.06, pat="finrays", scallop=0.025, lean=0.05, n=40, across=8, square=(False, True)),
    sail_fin("tailSail", rt, ht, bone="tail", color="@sail", tip="@sailTip", tipAt=0.6, thick=0.05, slope=0.3, fair=0.05, pat="finrays", scallop=0.025, lean=0.05, n=32, across=6, square=(True, False)),
]
# ---- 3. a slimmer body than the iguanodon's (lighter animal), the arms a touch slighter
for i, f in (("torso", (1.0, 0.92, 0.9)), ("belly", (1.0, 0.9, 0.88)), ("chest", (1.0, 0.95, 0.92))):
    grow(d, i, *f)
move(d, "belly", 0, 0.06, 0)
# ---- 4. scale, colours, coats
scale_def(d, S)
recolor(d, body="#8a7458", front="#8a7458", neck="#8a7458", head="#86705a", leg="#74604a", tail="#8a7458", back="#5a4836", belly="#d8c8a4",
        bill="#7a6650", brow="#6a5642", sail="#a0583a", sailTip="#3e2a20", spike="#b8a88a", spikeTip="#4a4234")
d["coats"] = [{"name": "sand, rust sail"}, {"name": "sand, rust sail"},
              {"name": "grey-olive, banded sail", "body": "#6a6a56", "front": "#6a6a56", "neck": "#6a6a56", "head": "#6a6a56", "leg": "#5a5a48", "tail": "#6a6a56",
               "back": "#44443a", "belly": "#c4c2a8", "brow": "#54544a", "sail": "#c8a050", "sailTip": "#2a2a22"},
              {"name": "brown, blue-grey sail", "body": "#7a5e44", "front": "#7a5e44", "neck": "#7a5e44", "head": "#7a604a", "leg": "#664e3a", "tail": "#7a5e44",
               "back": "#4a3828", "belly": "#cdb898", "brow": "#5a4430", "sail": "#56687a", "sailTip": "#a8463a"}]
d["young"]["name"] = "ouranosaurus juvenile"
d["_about"] = ("OURANOSAURUS NIGERIENSIS (2026-12-21, code/tools/creaturegen/rework/extinct2/ouranosaurus.py) -- EXTINCT: a sail-backed iguanodontian "
               "ornithopod of the Early Cretaceous of North Africa (Aptian, ~115 million years ago; the Elrhaz Formation, Gadoufaoua, Niger). ~8.3 m. "
               "Built on the iguanodon, scaled 0.83: a tall SAIL of long neural spines (one `fin` on the back line probed through the body, "
               "finrays, scalloped) from the shoulders down the back, highest (~1.1 m) over the hips, carried on down the tail as a crest to half "
               "its length; a long LOW FLAT-TOPPED head with a broad duck bill and two low nasal BUMPS before the eyes; a smaller thumb spike; a "
               "lighter body. Sand with a rust sail; grey-olive with a gold banded sail; brown with a blue-grey sail. Region: none (extinct; "
               "Africa). Written whole by its script; nothing patches it after.")
save("dinosaurs/ouranosaurus", d)
index("creatures/dinosaurs/ouranosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/ouranosaurus"])
tris("creatures/dinosaurs/ouranosaurus")
if "--shot" in sys.argv: shot("creatures/dinosaurs/ouranosaurus", "ouranosaurus", sys.argv[sys.argv.index("--shot") + 1], head=((K[0] + 0.7) * S, (K[1] - 0.1) * S, 1.7))
