# MAMENCHISAURUS (2026-12-21, rework/extinct2/mamenchisaurus.py) -- the long-necked sauropod of the Late Jurassic of
# China (the Shaximiao Formation, Sichuan; M. hochuanensis, M. sinocanadorum): ~22 m, the NECK alone ~10-12 m -- half
# the animal, one of the longest of any animal, slender and held forward and up; a short deep body, the shoulders about
# level with the hips, pillar legs; a SHORTER TAIL than a diplodocid's, ending (as in its kin Omeisaurus and Shunosaurus,
# the notes: "very long neck, club on tail") in a small bony CLUB; a small boxy head with spoon teeth. Built on the
# diplodocus (dozen/dlib.py load): the neck drawn out 1.55x about its root (the rig's arc scaled with it), raised 10
# degrees, slimmer; the whip tail cut to 0.72 of its length, its end thickened round a club; the head shorter-snouted
# and deeper; scaled 0.9. Writes assets/creatures/dinosaurs/mamenchisaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

S = 0.9
d = load("dinosaurs/diplodocus")
d["name"] = "mamenchisaurus"
nk = [x for x in d["extras"] if x.get("id") == "neck"][0]["arc"]
O = [nk["c"][0] + nk["R"] * math.cos(nk["a0"]), nk["c"][1] + nk["R"] * math.sin(nk["a0"])]
# ---- 1. the NECK drawn out NF about its root: neck shapes stretched (radii kept), the head (neckTuft) carried along
NF = 1.55
K = shape(d, "skull")["c"][:2]
K2 = [O[0] + (K[0] - O[0]) * NF, O[1] + (K[1] - O[1]) * NF]
N0 = [p[:2] for p in shape(d, "neck")["pts"]]
OFF = {i: [[p[0] - N0[j][0], p[1] - N0[j][1]] for j, p in enumerate(shape(d, i)["pts"])] for i in ("neckBelly", "neckTop")}
along(d, r"^(neck|nspine\d)$", O, NF)
N1 = shape(d, "neck")["pts"]
for i in ("neckBelly", "neckTop"):     # (the belly and top tubes keep their offsets from the neck's axis: the neck no deeper)
    for j, p in enumerate(shape(d, i)["pts"]): p[0] = round(N1[j][0] + OFF[i][j][0], 4); p[1] = round(N1[j][1] + OFF[i][j][1], 4)
DK = [K2[0] - K[0], K2[1] - K[1]]
for q in shapes(d):
    if q.get("bone") != "neckTuft": continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list) and isinstance(q[k][0], (int, float)): q[k] = [q[k][0] + DK[0], q[k][1] + DK[1]] + q[k][2:]
    if "pts" in q: q["pts"] = [[p[0] + DK[0], p[1] + DK[1]] + p[2:] for p in q["pts"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + DK[0], e[k][1] + DK[1], e[k][2]]
nk["c"] = [round(O[0] + (nk["c"][0] - O[0]) * NF, 4), round(O[1] + (nk["c"][1] - O[1]) * NF, 4)]; nk["R"] = round(nk["R"] * NF, 4)
# a long slender neck: the radii taper faster than the diplodocus's (which were set for a neck 1/1.55 as long)
for i, rr in (("neck", [1.3, 0.85, 0.6, 0.45, 0.34, 0.24, 0.15]), ("neckBelly", [0.9, 0.55, 0.38, 0.29, 0.22, 0.17]), ("neckTop", [0.64, 0.4, 0.29, 0.23, 0.18, 0.13])):
    for p, r in zip(shape(d, i)["pts"], rr): p[3] = r
# ---- 2. the neck raised TH degrees about its root (as apatosaurus.py: arc, neck and head shapes, eyes)
TH = 10.0
a = math.radians(TH); ca, sa = math.cos(a), math.sin(a)
def R(p): x, y = p[0] - O[0], p[1] - O[1]; return [round(O[0] + x * ca - y * sa, 4), round(O[1] + x * sa + y * ca, 4)] + list(p[2:])
nk["c"] = R(nk["c"]); nk["a0"] = round(nk["a0"] + a, 4); nk["a1"] = round(nk["a1"] + a, 4)
for q in shapes(d):
    if q.get("bone") not in ("neck", "neckTuft"): continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = R(q[k])
    if "pts" in q: q["pts"] = [R(p) for p in q["pts"]]
    if q.get("type") in ("ell", "box"): r_ = list(q.get("rot", [0, 0, 0])); r_[2] += TH; q["rot"] = r_
for k in ("at", "from"): e[k] = R(e[k])
# ---- 3. the head: shorter snout, deeper (a boxier, camarasaur-like head with spoon teeth)
K3 = shape(d, "skull")["c"][:2]
head_scale(d, K3, 1.1, fx=1.0, bone="neckTuft")
grow(d, "snout", 0.85, 1.35, 1.1); move(d, "snout", -0.06, 0.02, 0)
grow(d, "muzzleTip", 1.0, 1.3, 1.05); move(d, "muzzleTip", -0.1, 0.01, 0)
for i in ("jaw", "mouth", "mouthFront") + tuple(f"peg{k}" for k in range(4)): move(d, i, -0.09, 0, 0)
grow(d, "jaw", 0.9, 1.4, 1.05)
grow(d, "nares", 1.1, 1.2, 1.1)
# ---- 4. the TAIL cut to TF of its length about its root, the rig's arc too; the end thickened round a CLUB
TF = 0.72
T = d["tail"]; T0 = [T["c"][0] + T["R"] * math.cos(T["a0"]), T["c"][1] + T["R"] * math.sin(T["a0"])]
T["a1"] = round(T["a0"] + (T["a1"] - T["a0"]) * TF, 4)
along(d, r"^(tail|tailBelly|tailTop|tspine\d)$", T0, TF)
P = shape(d, "tail")["pts"]
for j, p in enumerate(P): p[3] = round(max(p[3], [0.85, 0.66, 0.5, 0.36, 0.26, 0.2, 0.17, 0.15][j]), 4)
end = P[-1]
d["sculpt"]["shape"] += [r4({"id": "club", "type": "ell", "bone": "tail", "c": [end[0] + 0.05, end[1] - 0.02, 0], "r": [0.5, 0.32, 0.33], "rot": [0, 0, 4],
                             "k": 0.12, "color": "@back", "pat": "scales", "frame": {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.6}}),
                         r4({"id": "clubKnob", "type": "ell", "bone": "tail", "c": [end[0] - 0.05, end[1] + 0.02, 0.17], "r": [0.16, 0.12, 0.12],
                             "k": 0.05, "color": "@spine", "mirror": True})]
d["tail"]["sway"] = 6
# ---- 5. the body a touch shorter and deeper (a short-bodied euhelopodid), the shoulders up
grow(d, "torso", 0.94, 1.04, 1.0); grow(d, "belly", 0.94, 1.08, 1.0); move(d, "belly", 0, -0.05, 0)
# ---- 6. scale, colours, coats
scale_def(d, S)
d["mount"] = {"h": round(d["rear"][1] + 1.0, 2), "speed": 1.0}
recolor(d, body="#6e6650", front="#6e6650", neck="#6e6650", head="#72694f", leg="#5e5644", foot="#3e3a30", tail="#6e6650", back="#4a4232",
        belly="#c4b898", spine="#3a3428", lid="#3a3428")
d["coats"] = [{"name": "dun, dark back"}, {"name": "dun, dark back"},
              {"name": "grey, banded neck", "body": "#64666a", "front": "#64666a", "neck": "#64666a", "head": "#686a6c", "leg": "#585a5c", "tail": "#64666a",
               "back": "#3e4044", "belly": "#b8b8b0", "spine": "#2e3034"},
              {"name": "rusty, pale belly", "body": "#86604a", "front": "#86604a", "neck": "#86604a", "head": "#8a644c", "leg": "#74523e", "tail": "#86604a",
               "back": "#5a3e2c", "belly": "#d6c0a0", "spine": "#4a3022"}]
d["_about"] = ("MAMENCHISAURUS (2026-12-21, code/tools/creaturegen/rework/extinct2/mamenchisaurus.py) -- EXTINCT: a mamenchisaurid sauropod of the "
               "Late Jurassic of China (Oxfordian-Tithonian, ~160-145 million years ago; the Shaximiao Formation, Sichuan; M. hochuanensis, "
               "M. sinocanadorum). ~22 m. Built on the diplodocus, scaled 0.9: a VERY LONG slender NECK (~10 m, half the animal; the "
               "diplodocus's drawn out 1.55x about its root, the rig's arc with it, slimmer, raised 10 degrees); a short deep body; a SHORTER "
               "TAIL (0.72 of the diplodocus's) ending in a small bony CLUB (as in its kin Omeisaurus and Shunosaurus; the notes: 'very long "
               "neck, club on tail'); a small boxy head, short-snouted and deep. Dun with a dark back; grey with a banded neck; rusty. "
               "Region: none (extinct; Asia). Written whole by its script; nothing patches it after.")
save("dinosaurs/mamenchisaurus", d)
index("creatures/dinosaurs/mamenchisaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/mamenchisaurus"])
tris("creatures/dinosaurs/mamenchisaurus")
K4 = shape(d, "skull")["c"]
if "--shot" in sys.argv: shot("creatures/dinosaurs/mamenchisaurus", "mamenchisaurus", sys.argv[sys.argv.index("--shot") + 1], head=(K4[0] + 0.2, K4[1], 1.3))
