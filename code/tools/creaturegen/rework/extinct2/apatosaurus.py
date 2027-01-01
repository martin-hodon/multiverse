# APATOSAURUS LOUISAE (2026-12-21, rework/extinct2/apatosaurus.py) -- the heavy diplodocid of the Late Jurassic of North
# America (the Morrison Formation; Brontosaurus is its close cousin, the name everyone knows): ~22 m, ~20 t. Like the
# diplodocus but built heavier everywhere: a DEEP, BROAD NECK (its vertebrae wide and with deep downward ribs -- the
# neck thick and triangular in section, wider than tall at its root), a deeper, broader barrel of a body, pillar legs
# thicker, the small head a bit deeper and squarer, a whip tail. Built on the diplodocus (dozen/dlib.py load), scaled
# 0.9, thickened. Writes assets/creatures/dinosaurs/apatosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *

S = 0.9
d = load("dinosaurs/diplodocus")
d["name"] = "apatosaurus"
# ---- 1. the NECK: thick and deep -- the tubes' radii up (most at the root), the belly tube lowered (the cervical ribs)
for i, f0, f1 in (("neck", 1.32, 1.2), ("neckBelly", 1.55, 1.25), ("neckTop", 1.2, 1.1)):
    q = shape(d, i); n = len(q["pts"])
    q["pts"] = [p[:3] + [p[3] * (f0 + (f1 - f0) * j / (n - 1))] + p[4:] for j, p in enumerate(q["pts"])]
q = shape(d, "neckBelly"); n = len(q["pts"])
q["pts"] = [[p[0], p[1] - 0.1 * (1 - j / (n - 1)) ** 1.2] + p[2:] for j, p in enumerate(q["pts"])]
for e in d["extras"]:
    if e.get("id") == "neck": e["arc"]["r1"] = round(e["arc"]["r1"] * 1.3, 4); e["arc"]["r2"] = round(e["arc"]["r2"] * 1.2, 4)
# (the neck carried higher -- raised TH degrees about its root: the rig's arc turned with it, every neck and head shape too)
TH = 13.0
nk = [x for x in d["extras"] if x.get("id") == "neck"][0]["arc"]
O = [nk["c"][0] + nk["R"] * math.cos(nk["a0"]), nk["c"][1] + nk["R"] * math.sin(nk["a0"])]
a = math.radians(TH); ca, sa = math.cos(a), math.sin(a)
def R(p): x, y = p[0] - O[0], p[1] - O[1]; return [round(O[0] + x * ca - y * sa, 4), round(O[1] + x * sa + y * ca, 4)] + list(p[2:])
nk["c"] = R(nk["c"]); nk["a0"] = round(nk["a0"] + a, 4); nk["a1"] = round(nk["a1"] + a, 4)
for q in shapes(d):
    if q.get("bone") not in ("neck", "neckTuft"): continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = R(q[k])
    if "pts" in q: q["pts"] = [R(p) for p in q["pts"]]
    if q.get("type") in ("ell", "box"): r_ = list(q.get("rot", [0, 0, 0])); r_[2] += TH; q["rot"] = r_
    if q.get("type") == "tri": pass
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = R(e[k])
# ---- 2. a deeper, broader body; thicker legs
for i, f in (("torso", (1.0, 1.12, 1.18)), ("chest", (1.05, 1.15, 1.18)), ("hips", (1.0, 1.1, 1.15)), ("belly", (1.05, 1.3, 1.15)), ("spine", (1.0, 1.1, 1.1))):
    grow(d, i, *f)
move(d, "belly", 0, -0.12, 0)
for i, f in (("humerus", 1.2), ("forearm", 1.2), ("manus", 1.15), ("shank", 1.2)):
    grow(d, i, f)
for i, f in (("thigh", (1.15, 1.0, 1.2)), ("knee", (1.18, 1.1, 1.18)), ("pes", (1.1, 1.0, 1.12)), ("scapula", (1.1, 1.05, 1.15))):
    grow(d, i, *f)
for i, f in (("tail", 1.15), ("tailBelly", 1.15), ("tailTop", 1.1)):
    q = shape(d, i); q["pts"] = [p[:3] + [p[3] * (f if j < 4 else 1.0)] + p[4:] for j, p in enumerate(q["pts"])]
# ---- 3. the head: a little deeper and squarer, the snout shorter
K = shape(d, "skull")["c"][:2]
head_scale(d, K, 1.12, fx=1.0, bone="neckTuft")
grow(d, "snout", 0.92, 1.25, 1.08); move(d, "snout", -0.03, 0.01, 0)
grow(d, "muzzleTip", 1.0, 1.2, 1.05); move(d, "muzzleTip", -0.05, 0, 0)
for i in ("jaw", "mouth", "mouthFront") + tuple(f"peg{k}" for k in range(4)): move(d, i, -0.05, -0.0, 0)
grow(d, "jaw", 0.95, 1.3, 1.05)
# ---- 4. scale, colours, coats
scale_def(d, S)
recolor(d, body="#5e5a50", front="#5e5a50", neck="#5e5a50", head="#625e52", leg="#545046", foot="#3c3a32", tail="#5e5a50", back="#3e3a32",
        belly="#b4aa92", spine="#3e3a32", lid="#34302a")
d["coats"] = [{"name": "slate brown"}, {"name": "slate brown"},
              {"name": "red-brown, pale belly", "body": "#7a5a44", "front": "#7a5a44", "neck": "#7a5a44", "head": "#7c5e48", "leg": "#6a4e3a", "tail": "#7a5a44",
               "back": "#4e3828", "belly": "#cdb698", "spine": "#4e3828"},
              {"name": "olive", "body": "#6a6a52", "front": "#6a6a52", "neck": "#6a6a52", "head": "#6e6c55", "leg": "#5f5f4a", "tail": "#6a6a52",
               "back": "#4a4834", "belly": "#b8b090", "spine": "#4a4836"}]
d["_about"] = ("APATOSAURUS LOUISAE (2026-12-21, code/tools/creaturegen/rework/extinct2/apatosaurus.py) -- EXTINCT: a diplodocid sauropod of the "
               "Late Jurassic of North America (Kimmeridgian-Tithonian, ~152-151 million years ago; the Morrison Formation of Colorado, Utah, "
               "Wyoming; Brontosaurus is its close cousin, and long its other name). ~22 m, ~20 t. Built on the diplodocus, scaled 0.9 and "
               "made heavier everywhere: a DEEP BROAD NECK (the cervical ribs hanging low: the belly tube lowered at the root), a deeper, broader "
               "barrel of a body, thicker pillar legs and tail root, the small head deeper and squarer with a shorter snout; the whip tail. Slate brown "
               "with a dark back and a pale belly; red-brown and olive coats. Region: none (extinct; North America). Written whole by its script; "
               "nothing patches it after.")
save("dinosaurs/apatosaurus", d)
index("creatures/dinosaurs/apatosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/apatosaurus"])
tris("creatures/dinosaurs/apatosaurus")
if "--shot" in sys.argv: shot("creatures/dinosaurs/apatosaurus", "apatosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(K[0] * S + 0.2, K[1] * S, 1.4))
