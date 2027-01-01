# BARYONYX WALKERI (2026-12-21, rework/extinct2/baryonyx.py) -- the "heavy claw", a spinosaurid of the Early Cretaceous
# of England (the Weald Clay, Surrey; found 1983): ~8-9 m, ~1.7 t. Like a Spinosaurus without the sail: a long, low,
# narrow CROCODILE-LIKE SNOUT with a rosette of teeth at its tip and a notch behind it, a small crest on the nose, many
# small conical teeth; a long, fairly straight neck; a LOW RIDGE of short spines on the back (no sail); ordinary
# theropod legs (longer than the spinosaurus's); strong arms with the famous huge (~30 cm) THUMB CLAW; a long level
# tail (no paddle). Built on the spinosaurus (dozen/dlib.py load) -- its sail and tail fins dropped, its short legs
# made long again, a low ridge in their place -- and scaled 0.62. Writes assets/creatures/dinosaurs/baryonyx.json whole.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

S = 0.62
d = load("dinosaurs/spinosaurus")
d["name"] = "baryonyx"
drop(d, r"^(sail|tailCrest|tailKeel)$")
# ---- 1. the hind legs made long (the spinosaurus's were squashed to .62 of a theropod's): G as tall, the body lifted
LEG = r"^(thigh|thighLow|knee|shin|calf|ankle|metatarsus|toe\d|claw\d)$"
G = 1.3
hy = d["legs"]["hind"][1]
squash_legs(d, G, LEG)
DY = hy * (G - 1) * 0.95
shift(d, 0, DY, keep=LEG)
for i in ("thigh",): move(d, i, 0, -0.06, 0)
grow(d, "thigh", 1.0, 1.0, 0.95)
# ---- 2. the neck: less raised -- the head lowered and brought nearer (a longer straighter neck, the head held low-forward)
D = [-0.1, -0.42]
for q in [q for q in shapes(d) if q.get("bone") == "head"]:
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list) and isinstance(q[k][0], (int, float)): q[k] = [q[k][0] + D[0], q[k][1] + D[1]] + q[k][2:]
    if "pts" in q: q["pts"] = [[p[0] + D[0], p[1] + D[1]] + p[2:] for p in q["pts"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + D[0], e[k][1] + D[1], e[k][2]]
d["head"][0] += D[0]; d["head"][1] += D[1]; d["eyes"][0] += D[0]; d["eyes"][1] += D[1]
n0 = d["neck"][:2]; n1 = d["neck"][3:5]
d["neck"][3] += D[0]; d["neck"][4] += D[1]
for i in ("neck", "nape", "throat"):
    q = shape(d, i)
    q["pts"] = [[p[0] + D[0] * max(0, min(1, (p[0] - n0[0]) / (n1[0] - n0[0]))), p[1] + D[1] * max(0, min(1, (p[0] - n0[0]) / (n1[0] - n0[0]))), p[2], p[3]] for p in q["pts"]]
# (a narrower head than the spinosaurus's: the rosette smaller, the crest lower; more, smaller teeth)
for i in ("rosette", "chin"): grow(d, i, 0.85, 0.85, 0.85)
grow(d, "crest", 0.9, 0.75, 1.0); move(d, "crest", 0, -0.03, 0)
for q in [q for q in shapes(d) if q.get("id", "").startswith("tooth")]:
    t0 = q["pts"][0]; q["pts"] = [[t0[0] + (p[0] - t0[0]) * 0.8, t0[1] + (p[1] - t0[1]) * 0.8, p[2], p[3] * 0.85] for p in q["pts"]]
# ---- 3. the THUMB CLAW: big, hooked (the "heavy claw")
q = shape(d, "fclaw0"); b0 = q["pts"][0]
q["pts"] = [[b0[0] + (p[0] - b0[0]) * 2.0, b0[1] + (p[1] - b0[1]) * 2.0, b0[2] + (p[2] - b0[2]) * 1.4, p[3] * 1.35] for p in q["pts"]]
for i in ("arm", "fore"): grow(d, i, 1.08)
# ---- 4. a LOW RIDGE of short spines over the back and the tail root (no sail)
tmpd = json.loads(json.dumps(d))
xs = [2.4, 2.0, 1.6, 1.2, 0.8, 0.4, 0.0, -0.4, -0.8, -1.3, -1.8, -2.3]
top = back_line(tmpd, xs, top=9.0, bottom=1.0)
root = [[p[0], p[1] - 0.04, 0] for p in top]
hh = [0.03, 0.15, 0.24, 0.29, 0.32, 0.33, 0.31, 0.27, 0.21, 0.14, 0.07, 0.01]
d["sculpt"]["shape"] += [sail_fin("ridge", root, hh, bone="body", color="@back", tip="@sailTip", tipAt=0.5, thick=0.06, slope=0.3, fair=0.05, scallop=0.03, n=28, across=5)]
# ---- 5. scale, colours, coats
scale_def(d, S)
d["mount"] = {"h": round(d["rear"][1] + 0.7, 2), "speed": 1.7}
recolor(d, body="#6e6a52", front="#6e6a52", neck="#6e6a52", head="#66624a", muzzle="#6e6a52", leg="#625e48", foot="#3c3a30", tail="#6e6a52",
        back="#3e3c2e", flank="#807a60", belly="#d0c6a2", lip="#78725a", brow="#4e4a38", crest="#8a5a2c", sailTip="#2e2c22", eye="#c8a030")
d["coats"] = [{"name": "olive, dark ridge"}, {"name": "olive, dark ridge"},
              {"name": "muddy brown, banded", "body": "#7a604a", "front": "#7a604a", "neck": "#7a604a", "head": "#70584a", "muzzle": "#7a604a", "leg": "#6a5240",
               "tail": "#7a604a", "back": "#4a3a2c", "flank": "#8c7058", "belly": "#d8c4a0", "lip": "#82684e", "brow": "#5a4636", "crest": "#a04a30"},
              {"name": "grey-green, pale throat", "body": "#5c645a", "front": "#5c645a", "neck": "#5c645a", "head": "#56604f", "muzzle": "#5c645a", "leg": "#525a4c",
               "tail": "#5c645a", "back": "#383e36", "flank": "#6e7666", "belly": "#d4d4bc", "lip": "#666e5c", "brow": "#444a3e", "crest": "#c09040"}]
d["_about"] = ("BARYONYX WALKERI (2026-12-21, code/tools/creaturegen/rework/extinct2/baryonyx.py) -- EXTINCT: a spinosaurid theropod of the Early "
               "Cretaceous of England (Barremian, ~130-125 million years ago; the Weald Clay of Surrey, found 1983; Suchomimus of Niger and "
               "Irritator of Brazil are its kin). ~8.5 m, a fish-eater. Built on the spinosaurus, scaled 0.62, WITHOUT the sail and the paddle "
               "tail: a long low narrow CROCODILE-LIKE SNOUT with a small rosette and notch, a small nasal crest, many small conical teeth; a "
               "longer, straighter, lower-held neck; a LOW RIDGE of short spines along the back (one `fin`, scalloped); ordinary long theropod "
               "legs (the spinosaurus's short ones lengthened 1.3x, the body lifted); strong arms with the huge hooked THUMB CLAW (~30 cm) that "
               "names it. Olive with a dark ridge; muddy-brown and grey-green coats. Region: none (extinct; Europe). Written whole by its "
               "script; nothing patches it after.")
save("dinosaurs/baryonyx", d)
index("creatures/dinosaurs/baryonyx", "creatures/dinosaurs/")
check(["creatures/dinosaurs/baryonyx"])
tris("creatures/dinosaurs/baryonyx")
H = d["head"]
if "--shot" in sys.argv: shot("creatures/dinosaurs/baryonyx", "baryonyx", sys.argv[sys.argv.index("--shot") + 1], head=(H[0] + 0.3, H[1], 1.1))
