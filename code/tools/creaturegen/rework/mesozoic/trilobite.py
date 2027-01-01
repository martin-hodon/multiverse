# TRILOBITE, CHEIRURUS-LIKE (2026-12-21, rework/mesozoic/trilobite.py) -- a cheirurid trilobite of the Ordovician-
# Devonian sea floor, ~20 cm: the three lobes lengthwise (a raised AXIS between two flat PLEURAL fields) and the three
# parts crosswise -- a half-moon head shield (CEPHALON) with a bulbous glabella, crescent compound eyes and LONG GENAL
# SPINES sweeping back from its corners; a THORAX of eleven jointed segments whose pleurae end in free spines; a small
# spiny tail shield (PYGIDIUM); short antennae; the legs mostly hidden under the shell. It crawls. Built on the cockroach's
# rig (others/cockroach, dozen/dlib.py load: six legs, antennae, body, head, abdomen), its insect body dropped, the shell
# new, scaled 5. Writes assets/creatures/sea/trilobite.json whole.
import sys, os, math, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 5.0
d = load("others/cockroach")
d["name"] = "trilobite"
d.pop("variants", None)
drop(d, r"^(abdomen|wing|pronotum|blotch|head|eye|palp|cercus)$")
P = {p["id"]: p for p in d["parts"]}
# ---- 1. the legs short, tucked under the shell: each leg's shapes 0.55x about its hip, the knee joints in with them
for i in range(3):
    hip = shape(d, f"coxa{i}L")["c"]
    for q in [q for q in shapes(d) if re.match(rf"^(coxa{i}L|femurS{i}L|tibiaS{i}L|tarsus{i}L|spine{i}L_\d+)$", q["id"])]:
        f = 0.55 if q["id"] != f"coxa{i}L" else 0.8
        if "pts" in q: q["pts"] = [[hip[k] + (p[k] - hip[k]) * f for k in range(3)] + [p[3] * 0.8] + p[4:] for p in q["pts"]]
        if "c" in q and q["id"] != f"coxa{i}L": q["c"] = [hip[k] + (q["c"][k] - hip[k]) * f for k in range(3)]
    for s in "LR": P[f"tibia{i}{s}"]["pos"] = [v * 0.55 for v in P[f"tibia{i}{s}"]["pos"]]
for q in shapes(d):
    if q["id"] == "ant": q["pts"] = [[q["pts"][0][k] + (p[k] - q["pts"][0][k]) * 0.45 for k in range(3)] + p[3:] for p in q["pts"]]
# ---- 2. the SHELL (cockroach units: ~0.04 long before scaling)
Y = 0.0048                    # (the shell's underside level)
sh = []
def ell(id, c, r, bone="body", color="@shell", **kw):
    q = {"id": id, "type": "ell", "c": [round(v, 5) for v in c], "r": [round(v, 5) for v in r], "k": 0.0006, "bone": bone, "color": color}
    q.update(kw); sh.append(q); return q
# the cephalon: a low half-dome, the glabella swelling up its middle, the fixed cheeks, the eyes
ell("cephalon", [0.0118, Y, 0], [0.0062, 0.0026, 0.0118], bone="head")
ell("genalAngle", [0.0066, Y - 0.0001, 0.0082], [0.0016, 0.0014, 0.0034], bone="head", mirror=True)   # (squaring the shield's back corners)
ell("occipital", [0.0063, Y + 0.0016, 0], [0.0009, 0.0016, 0.0032], bone="head", color="@axis")
ell("glabella", [0.0114, Y + 0.0021, 0], [0.0044, 0.0024, 0.0032], bone="head", color="@axis")
sh.append({"id": "glabellaFurrow", "type": "ell", "op": "paint", "bone": "head", "color": "@seam", "c": [0.0112, Y + 0.0036, 0.0], "r": [0.00018, 0.003, 0.0034], "k": 0.0002, "kc": 0.0003})
ell("cheek", [0.0108, Y + 0.0012, 0.0062], [0.0036, 0.0016, 0.0034], bone="head", mirror=True)
ell("eyeLobe", [0.0098, Y + 0.0027, 0.0047], [0.0013, 0.0011, 0.0006], bone="head", color="@eye", mirror=True, rot=[0, 30, 0], wet=0.4)
ell("rim", [0.0122, Y - 0.0004, 0], [0.0064, 0.0009, 0.0121], bone="head", color="@rim")
# the genal spines: from the cephalon's back corners, sweeping back along the sides
sh.append({"id": "genalSpine", "type": "horn", "bone": "head", "mirror": True, "color": "@rim", "tip": "@spineTip", "tipAt": 0.5, "aspect": 1.6, "up": [0, 1, 0],
           "pts": [[0.0068, Y + 0.0002, 0.0105, 0.0012], [0.0035, Y + 0.0002, 0.0118, 0.0009], [-0.0005, Y + 0.0001, 0.0124, 0.0006], [-0.006, Y, 0.0122, 0.0003], [-0.011, Y - 0.0001, 0.0116, 0.0]]})
# the thorax: eleven segments, front to back, each an axial ring and a pleural band ending in a free spine
N = 11; X0, X1 = 0.0058, -0.0112
for i in range(N):
    t = i / (N - 1); x = X0 + (X1 - X0) * t
    w = 0.0098 - 0.0028 * t ** 1.4            # (the pleurae narrowing toward the tail)
    bone = "body" if x > -0.002 else "abdomen"
    ell(f"ring{i}", [x, Y + 0.0019, 0], [0.00092, 0.0018, 0.0026 - 0.0008 * t], bone=bone, color="@axis")
    ell(f"pleura{i}", [x, Y + 0.0004, 0], [0.00088, 0.0012, w], bone=bone)
    sh.append({"id": f"pspine{i}", "type": "horn", "bone": bone, "mirror": True, "color": "@rim", "tip": "@spineTip", "tipAt": 0.4, "aspect": 1.3, "up": [0, 1, 0],
               "pts": [[round(x, 5), Y + 0.0003, round(w - 0.0008, 5), 0.0006], [round(x - 0.0006, 5), Y + 0.0002, round(w + 0.0008, 5), 0.0004], [round(x - 0.0014, 5), Y, round(w + 0.0019, 5), 0.0]]})
    if i: sh.append({"id": f"seam{i}", "type": "ell", "op": "paint", "bone": bone, "color": "@seam", "c": [round(x + 0.00085, 5), Y + 0.0012, 0],
                     "r": [0.00012, 0.003, round(w, 5)], "k": 0.0002, "kc": 0.0003})
# the pygidium: a small shield with two pairs of spines
ell("pygidium", [-0.0132, Y + 0.0006, 0], [0.0022, 0.0012, 0.0052], bone="abdomen")
ell("pygAxis", [-0.0128, Y + 0.0014, 0], [0.0017, 0.0012, 0.0016], bone="abdomen", color="@axis")
for j, (z, L) in enumerate(((0.0028, 0.004), (0.0012, 0.003))):
    sh.append({"id": f"pygSpine{j}", "type": "horn", "bone": "abdomen", "mirror": True, "color": "@rim", "tip": "@spineTip", "tipAt": 0.4, "aspect": 1.3, "up": [0, 1, 0],
               "pts": [[-0.0138, Y + 0.0004, z, 0.0006], [-0.0138 - L * 0.5, Y + 0.0002, z + 0.0006, 0.0004], [-0.0138 - L, Y, z + 0.0008, 0.0]]})
d["sculpt"]["shape"] = sh + d["sculpt"]["shape"]
d["sculpt"].pop("eyes", None)
# ---- 3. colours, size, ways
d["colors"] = {"shell": "#6a5a46", "axis": "#7a6a52", "rim": "#4a3e30", "seam": "#2e261c", "spineTip": "#8a7a62", "eye": "#2a2a26", "leg": "#6a5440", "ant": "#5e4a38"}
d["coats"] = [{"name": "brown"}, {"name": "grey, dark-ringed", "shell": "#6a6a64", "axis": "#7a7a72", "rim": "#3a3a36", "seam": "#22221e", "spineTip": "#8a8a80"},
              {"name": "rust", "shell": "#8a5236", "axis": "#9a6244", "rim": "#5a3220", "seam": "#3a1e12", "spineTip": "#b08060"}]
for p in d["parts"]:
    a = p.get("anim")
    if a and a.get("speed", 0) > 2: a["speed"] = 1.6
d["flags"] = {"print": "none", "legLen": 0.019 * 0.55 * S}
scale_def(d, S)
d["_about"] = ("TRILOBITE, CHEIRURUS-LIKE (2026-12-21, code/tools/creaturegen/rework/mesozoic/trilobite.py) -- EXTINCT: a cheirurid trilobite, a marine "
               "arthropod of the sea floor (trilobites ~521-252 million years ago, Cambrian to the end of the Permian; Cheirurus in the Ordovician "
               "to Devonian of Europe and North America). ~20 cm. The three lobes lengthwise (a raised AXIS between flat PLEURAL fields) and the "
               "three parts crosswise: a half-moon head shield (CEPHALON) with a bulbous glabella, crescent compound eyes and LONG GENAL SPINES "
               "sweeping back from its corners; a THORAX of eleven segments whose pleurae end in free spines; a small spiny tail shield "
               "(PYGIDIUM); short antennae; the six legs (on the cockroach's rig) short and tucked under the shell. It crawls. Brown; grey "
               "dark-ringed and rust coats. Written whole by its script; nothing patches it after.")
save("sea/trilobite", d)
index("creatures/sea/trilobite", "creatures/sea/")
check(["creatures/sea/trilobite"])
if "--shot" in sys.argv: shot("creatures/sea/trilobite", "trilobite", sys.argv[sys.argv.index("--shot") + 1], head=(0.008 * S, 0.006 * S, 0.12))
