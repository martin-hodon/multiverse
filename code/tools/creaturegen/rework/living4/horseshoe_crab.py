# THE HORSESHOE CRAB (Tachypleus tridentatus, the tri-spine horseshoe crab of China and Japan; Limulus its Atlantic
# twin; 2026-12-21, rework/living4/horseshoe_crab.py), built the way rework/mesozoic/trilobite.py is: on the cockroach's
# rig (others/cockroach, dozen/dlib.py load: six legs, body, head, abdomen), its insect body dropped, the legs short and
# tucked under, the shell new, scaled up. What makes it a horseshoe crab (a "living fossil", not a crab: nearer the
# spiders): the PROSOMA -- a broad smooth HORSESHOE-shaped dome with a flat flange all round, a median ridge and two
# curved lateral ridges, the kidney-shaped COMPOUND EYES on the outer side of those, two tiny median eyes up front,
# short spines on the ridges; hinged behind it the smaller hexagonal OPISTHOSOMA with SIX movable SPINES down each side
# and three on its ridge (tridentatus: three); and the TELSON -- a long, straight, three-edged TAIL SPINE as long as the
# shell, which it steers and rights itself with. Olive- to brown-green, paler underneath. ~50 cm with the tail.
import sys, os, math, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "mesozoic"))
from mlib import load, save, shapes, shape, drop, scale_def   # noqa: E402
import l4lib   # noqa: E402

S = 9.0
d = load("others/cockroach")
d["name"] = "horseshoe-crab"
d.pop("variants", None)
drop(d, r"^(abdomen|wing|pronotum|blotch|head|eye|palp|cercus|ant)$")
P = {p["id"]: p for p in d["parts"]}
# ---- the legs short, tucked under the shell (the trilobite's way)
for i in range(3):
    hip = shape(d, f"coxa{i}L")["c"]
    for q in [q for q in shapes(d) if re.match(rf"^(coxa{i}L|femurS{i}L|tibiaS{i}L|tarsus{i}L|spine{i}L_\d+)$", q["id"])]:
        f = (0.5, 0.42, 0.3)[i] if q["id"] != f"coxa{i}L" else 0.8
        if "pts" in q: q["pts"] = [[hip[k] + (p[k] - hip[k]) * f for k in range(3)] + [p[3] * 0.8] + p[4:] for p in q["pts"]]
        if "c" in q and q["id"] != f"coxa{i}L": q["c"] = [hip[k] + (q["c"][k] - hip[k]) * f for k in range(3)]
    for s in "LR": P[f"tibia{i}{s}"]["pos"] = [v * (0.5, 0.42, 0.3)[i] for v in P[f"tibia{i}{s}"]["pos"]]
for q in shapes(d):
    if q["id"].startswith(("coxa", "femurS", "tibiaS", "tarsus", "spine")): q["color"] = "@leg"
# ---- the SHELL (cockroach units)
Y = 0.0042
sh = []
def ell(id, c, r, bone="body", color="@shell", **kw):
    q = {"id": id, "type": "ell", "c": [round(v, 5) for v in c], "r": [round(v, 5) for v in r], "k": 0.0006, "bone": bone, "color": color}
    q.update(kw); sh.append(q); return q
def spine(id, pts, bone, r0, **kw):
    q = {"id": id, "type": "horn", "bone": bone, "color": "@spine", "tip": "@spineTip", "tipAt": 0.4, "sides": 6,
         "pts": [[round(v, 5) for v in p[:3]] + [round(r0 * (1 - j / (len(pts) - 1)), 5)] for j, p in enumerate(pts)]}
    q.update(kw); sh.append(q); return q
# the PROSOMA: a broad low dome, round in front, its back corners drawn out backward; the flange round it
PX = 0.0075
ell("prosoma", [PX, Y + 0.0006, 0], [0.0118, 0.0052, 0.0138], bone="head")
ell("flange", [PX - 0.0004, Y - 0.0012, 0], [0.0128, 0.0013, 0.0148], bone="head", color="@rim")
for side in (1,):
    ell("corner", [PX - 0.0105, Y - 0.0011, 0.0118], [0.0042, 0.0009, 0.0013], bone="head", color="@rim", mirror=True, rot=[0, -18, 0])
# the hinge: a dark seam where the opisthosoma meets the prosoma's back edge
sh.append({"id": "hinge", "type": "ell", "op": "paint", "bone": "head", "color": "@seam", "c": [PX - 0.0112, Y + 0.0012, 0], "r": [0.0006, 0.004, 0.0062], "k": 0.0002, "kc": 0.0004})
# the RIDGES: the median one, the two lateral ones curving with the shell, short spines on them
MR, LR = [], []
for j in range(11):
    t = j / 10; x = PX + 0.0092 - 0.0185 * t
    MR.append([x, Y + 0.0059 - 0.0016 * abs(t - 0.45) * 2, 0, 0.0009])
    LR.append([x, Y + 0.0052 - 0.0022 * abs(t - 0.5) * 2, 0.0052 + 0.0022 * math.sin(math.pi * t), 0.00085])
sh.append({"id": "midRidge", "type": "tube", "bone": "head", "pts": [[round(v, 5) for v in q] for q in MR], "k": 0.0008, "color": "@ridge"})
sh.append({"id": "latRidge", "type": "tube", "bone": "head", "pts": [[round(v, 5) for v in q] for q in LR], "k": 0.0008, "color": "@ridge", "mirror": True})
for j, x in enumerate((PX + 0.003, PX - 0.004)):
    spine(f"ridgeSpine{j}", [[x, Y + 0.0058, 0], [x - 0.0004, Y + 0.0069, 0], [x - 0.0009, Y + 0.0074, 0]], "head", 0.0006)
# the EYES: the kidney-shaped compound eyes on the outer side of the lateral ridges; two tiny median eyes up front
ell("eye", [PX + 0.0004, Y + 0.0054, 0.0077], [0.002, 0.001, 0.0011], bone="head", color="@eye", mirror=True, rot=[0, 12, 0], wet=0.5)
ell("ocellus", [PX + 0.0086, Y + 0.0054, 0.0005], [0.0004, 0.0003, 0.0003], bone="head", color="@eye", mirror=True, wet=0.5)
# the OPISTHOSOMA: a smaller hexagonal shield, lower, hinged on; its flange; six movable SPINES down each side; three on
# the ridge; two rows of muscle-scar dimples
OX = -0.0088
ell("opisthosoma", [OX, Y - 0.0002, 0], [0.0068, 0.0034, 0.0082], bone="abdomen")
ell("oflange", [OX + 0.0003, Y - 0.0014, 0], [0.0068, 0.0011, 0.0088], bone="abdomen", color="@rim")
ell("oback", [OX - 0.0055, Y - 0.0008, 0], [0.0024, 0.0016, 0.0042], bone="abdomen")
for j in range(6):
    t = j / 5; x = OX + 0.0048 - 0.0094 * t
    z = 0.0087 - 0.0026 * t ** 1.5
    spine(f"mspine{j}", [[x + 0.0004, Y - 0.0013, z - 0.0012], [x - 0.0004, Y - 0.0013, z + 0.0004], [x - 0.0011, Y - 0.0013, z + 0.0016]], "abdomen", 0.00055,
          mirror=True, aspect=0.6, up=[0, 1, 0])
for j in range(3):
    x = OX + 0.004 - 0.004 * j
    ell(f"oRidge{j}", [x, Y + 0.0031, 0], [0.0016, 0.0008, 0.0008], bone="abdomen", color="@ridge")
    spine(f"oRidgeSpine{j}", [[x, Y + 0.0034, 0], [x - 0.0004, Y + 0.0043, 0], [x - 0.0009, Y + 0.0047, 0]], "abdomen", 0.0005)
    for zz in (0.0026, 0.0048):
        sh.append({"id": f"scar{j}_{int(zz * 1e4)}", "type": "ell", "op": "paint", "bone": "abdomen", "color": "@seam", "c": [round(x - 0.001, 5), Y + 0.0022, zz],
                   "r": [0.0007, 0.002, 0.0005], "k": 0.0002, "kc": 0.0003, "mirror": True})
# the TELSON: a long straight three-edged spine as long as the shell, from the opisthosoma's notch
TL = 0.03
sh.append({"id": "telson", "type": "horn", "bone": "abdomen", "color": "@telson", "tip": "@spineTip", "tipAt": 0.7, "sides": 6, "keel": 0.3, "up": [0, 1, 0],
           "pts": [[OX - 0.0055, Y - 0.0004, 0, 0.0013], [OX - 0.008, Y - 0.0002, 0, 0.0012], [OX - 0.008 - TL * 0.35, Y - 0.0004, 0, 0.0009],
                   [OX - 0.008 - TL * 0.7, Y - 0.0009, 0, 0.0005], [OX - 0.008 - TL, Y - 0.0015, 0, 0.0]]})
d["sculpt"]["shape"] = sh + d["sculpt"]["shape"]
d["sculpt"].pop("eyes", None)
d["sculpt"]["patScale"] = 0.3
d["colors"] = {"shell": "#5a5232", "rim": "#4a4428", "ridge": "#625a38", "seam": "#2a2614", "spine": "#4a4228", "spineTip": "#8a7e5a",
               "telson": "#4a4428", "eye": "#141410", "leg": "#7a6a48"}
d["coats"] = [{"name": "olive"}, {"name": "olive"},
              {"name": "brown (Limulus)", "shell": "#5e4630", "rim": "#4e3a26", "ridge": "#6a5038", "spine": "#4e3a26", "telson": "#4e3a26", "spineTip": "#8a7058"},
              {"name": "dark green", "shell": "#3a4028", "rim": "#30361f", "ridge": "#444a30", "spine": "#30361f", "telson": "#30361f"}]
for p in d["parts"]:
    a = p.get("anim")
    if a and a.get("speed", 0) > 2: a["speed"] = 1.2
d["flags"] = {"print": "none", "legLen": 0.019 * 0.5 * S}
scale_def(d, S)
d["_about"] = ("THE HORSESHOE CRAB, Tachypleus tridentatus (the tri-spine horseshoe crab; Limulus its Atlantic twin; 2026-12-21, "
               "code/tools/creaturegen/rework/living4/horseshoe_crab.py, the trilobite's way: the cockroach's rig, legs short and tucked under, "
               "the shell new, scaled 9): ~50 cm with the tail. A living fossil, nearer the spiders than the crabs. The PROSOMA: a broad "
               "smooth HORSESHOE dome with a flat flange, its back corners drawn out, a median and two curved lateral ridges with short "
               "spines, kidney-shaped COMPOUND EYES on the lateral ridges, two tiny median eyes; hinged behind it the hexagonal "
               "OPISTHOSOMA with SIX movable SPINES down each side, three on its ridge and two rows of muscle scars; the TELSON, a long "
               "straight three-edged TAIL SPINE as long as the shell. Olive-brown. Coats: olive, brown (Limulus), dark green. "
               "Region: china (the south coast, Fujian to Hainan), japan (the Seto Inland Sea, Kyushu).")
save("sea/horseshoe-crab", d)
l4lib.finish("creatures/sea/horseshoe-crab", "creatures/sea/", views="side,q,top")
