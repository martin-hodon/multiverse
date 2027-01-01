# BRACHIOSAURUS (2026-12-20, rework/mesozoic/brachiosaurus.py) -- the Giraffatitan-like brachiosaurid everyone pictures
# (Brachiosaurus altithorax of North America, its skull and build after its close kin Giraffatitan brancai, Paul's and
# Taylor's skeletals): ~22 m, the FORELIMBS LONGER THAN THE HIND, so the back slopes down from high shoulders to the
# hips; the NECK RAISED steeply (~55 deg at its root), the head some 12-13 m up; a short deep trunk; a short, thick tail
# held level; a small head with a HIGH ARCHED NASAL CREST over the eyes and a broad rounded muzzle with spoon teeth.
# Built on the diplodocus (dozen/dlib.py load): its columnar legs, feet and claws kept and stretched, the trunk pitched,
# the neck a new arc, the head new. Writes assets/creatures/dinosaurs/brachiosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

d = load("dinosaurs/diplodocus")
d["name"] = "brachiosaurus"
FORE = r"^(humerus|forearm|manus|thumb)$"
HIND = r"^(thigh|knee|shank|pes|claw\d)$"
BODY = r"^(torso|hips|chest|spine|belly|bspine\d|scapula)$"
TAIL = r"^(tail|tailBelly|tailTop|tspine\d)$"
# ---- 1. the legs: the fore 1.45x as tall, the hind 1.1x (about the ground)
FF, FH = 1.45, 1.1
for i in ids(d, FORE): squash_y(shape(d, i), FF)
for i in ids(d, HIND): squash_y(shape(d, i), FH)
L = d["legs"]
L["front"] = [L["front"][0], L["front"][1] * FF, L["front"][2], L["front"][3] * FF]
L["hind"] = [L["hind"][0], L["hind"][1] * FH, L["hind"][2], L["hind"][3] * FH]
# ---- 2. the trunk pitched up at the front onto the long forelegs: turned TH about the hips and raised UP
TH = 19.0; UP = (FH - 1) * 3.6; P0 = (-1.9, 3.6)
c, s_ = math.cos(math.radians(TH)), math.sin(math.radians(TH))
def T(p):
    x, y = p[0] - P0[0], p[1] - P0[1]
    return [P0[0] + x * c - y * s_, P0[1] + x * s_ + y * c + UP] + list(p[2:])
for i in ids(d, BODY):
    q = shape(d, i)
    for k in ("c", "a", "b"):
        if k in q and isinstance(q[k], list) and isinstance(q[k][0], (int, float)): q[k] = T(q[k])
    if q.get("type") in ("ell", "box"):
        r0 = q.get("rot", [0, 0, 0]); q["rot"] = [r0[0], r0[1], r0[2] + TH]
for k in ("front", "rear"): d[k] = T(d[k][:2]) + d[k][2:]
# (a big deep barrel: the trunk is most of the animal -- the torso ~3.5 m deep at the chest, twice the neck's root)
grow(d, "chest", 1.3, 1.5, 1.35)
grow(d, "hips", 1.15, 1.45, 1.15)
over(d, "torso", r=[2.75, 1.8, 1.45])
shape(d, "torso")["c"][1] += 0.1
grow(d, "belly", 1.1, 1.8, 1.3); move(d, "belly", 0.1, -0.3, 0)
grow(d, "spine", 1.1, 1.0, 1.2); move(d, "spine", 0, 0.45, 0)
# (the legs columns: thicker, so all four read as pillars)
for i in ("humerus", "forearm", "shank", "manus"):
    q = shape(d, i); q["ra"] *= 1.22; q["rb"] *= 1.22
grow(d, "knee", 1.2, 1.0, 1.2); grow(d, "pes", 1.15, 1.0, 1.15)
L["radii"] = [round(v * 1.22, 3) for v in L["radii"]]
th = shape(d, "thigh"); th["r"] = [th["r"][0] * 0.95, th["r"][1] * 0.95, th["r"][2] * 1.12]; th["c"][0] += 0.1
# ---- 3. the tail: shorter (0.58), thicker, raised with the hips and held off the ground
t0 = -2.0; TF = 0.58
for i in ids(d, TAIL):
    q = shape(d, i)
    if "pts" in q: q["pts"] = [[t0 + (p[0] - t0) * TF, p[1] + UP + 0.25 + (p[0] - t0) * TF * 0.03, p[2], p[3] * (1.4 if i == "tail" else 1.3)] for p in q["pts"]]
    for k in ("c", "a", "b"):
        if k in q and isinstance(q[k], list): q[k] = [t0 + (q[k][0] - t0) * TF, q[k][1] + UP + 0.25, q[k][2]]
drop(d, r"^tspine[4-6]$")
Tl = d["tail"]; Tl["c"][1] += UP; Tl["c"][1] += 0.25; Tl["a1"] = Tl["a0"] + (Tl["a1"] - Tl["a0"]) * TF; Tl["r1"] = 1.0
# ---- 4. the NECK: a new arc rising steeply from the high shoulders (70 deg at its root easing to 45 at the head)
S0 = T([2.25, 3.95])
A0, A1, LEN = math.radians(158), math.radians(130), 7.9
R = LEN / (A0 - A1)
C = [S0[0] - R * math.cos(A0), S0[1] - R * math.sin(A0)]
arcp = lambda a: [C[0] + R * math.cos(a), C[1] + R * math.sin(a)]
E = arcp(A1)
for x in d["extras"]:
    if x.get("id") == "neck":
        x["arc"].update({"c": [round(C[0], 4), round(C[1], 4)], "R": round(R, 4), "a0": round(A0, 4), "a1": round(A1, 4), "r1": 0.75, "r2": 0.22, "sway": 5, "speed": 0.22})
drop(d, r"^(neck|neckBelly|neckTop|nspine\d)$", r"^(skull|nares|snout|muzzleTip|jaw|cheek|mouth|mouthFront|brow|nostril|peg\d)$")
sc = {"pat": "scales", "frame": {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.8}}
NS = 8
neck_pts, belly_pts, top_pts = [], [], []
rads = [1.2, 0.95, 0.76, 0.62, 0.51, 0.42, 0.36, 0.31, 0.27]
for k in range(NS + 1):
    a = A0 + (A1 - A0) * k / NS
    p = arcp(a); nrm_ = [math.cos(a), math.sin(a)]   # (outward from the centre, which is ahead and below: the neck's back)
    r = rads[k]
    neck_pts.append([p[0], p[1] - (0.25 if k == 0 else 0), 0, r])
    if k < NS: belly_pts.append([p[0] - nrm_[0] * r * 0.35, p[1] - nrm_[1] * r * 0.35 - (0.25 if k == 0 else 0), 0, r * 0.72])
    if k < NS: top_pts.append([p[0] + nrm_[0] * r * 0.4, p[1] + nrm_[1] * r * 0.4, 0, r * 0.55])
neck = [
    {"id": "neck", "type": "tube", "bone": "neck", "pts": neck_pts, "k": 0.16, "color": "@neck", **sc},
    {"id": "neckBelly", "type": "tube", "bone": "neck", "pts": belly_pts, "k": 0.14, "kc": 0.1, "color": "@belly", **sc},
    {"id": "neckTop", "type": "tube", "bone": "neck", "pts": top_pts, "k": 0.14, "kc": 0.1, "color": "@back", **sc},
]
# ---- 5. the HEAD (bone neckTuft): held level, a high nasal ARCH over and before the eyes, a broad round muzzle
HB = "neckTuft"
ex, ey = E
Hh = lambda x, y, z=0: [round(ex + x, 4), round(ey + y, 4), z]
head = [
    {"id": "skull", "type": "ell", "c": Hh(0.1, 0.06), "r": [0.2, 0.17, 0.15], "k": 0.06, "color": "@head", **sc},
    {"id": "arch", "type": "ell", "c": Hh(0.33, 0.15), "r": [0.2, 0.16, 0.12], "rot": [0, 0, 24], "k": 0.07, "color": "@crest", **sc},
    {"id": "archTop", "type": "ell", "c": Hh(0.26, 0.27), "r": [0.13, 0.07, 0.09], "rot": [0, 0, 32], "k": 0.05, "color": "@crest", **sc},
    {"id": "snout", "type": "box", "c": Hh(0.58, -0.01), "r": [0.3, 0.12, 0.13], "rot": [0, 0, -10], "round": 0.07, "k": 0.06, "color": "@head", **sc},
    {"id": "muzzleTip", "type": "ell", "c": Hh(0.84, -0.07), "r": [0.09, 0.1, 0.15], "k": 0.05, "color": "@head", **sc},
    {"id": "jaw", "type": "box", "c": Hh(0.5, -0.15), "r": [0.36, 0.05, 0.125], "rot": [0, 0, -6], "round": 0.04, "k": 0.04, "color": "@head", **sc},
    {"id": "jawPale", "type": "ell", "c": Hh(0.5, -0.19), "r": [0.34, 0.03, 0.1], "rot": [0, 0, -6], "k": 0.03, "kc": 0.02, "color": "@belly"},
    {"id": "cheek", "type": "ell", "c": Hh(0.2, -0.06, 0.1), "r": [0.15, 0.08, 0.05], "rot": [0, 0, -8], "k": 0.05, "color": "@head", "mirror": True},
    {"id": "brow", "type": "ell", "c": Hh(0.13, 0.15, 0.1), "r": [0.07, 0.03, 0.04], "k": 0.02, "color": "@head", "mirror": True},
    {"id": "nostril", "type": "ell", "c": Hh(0.36, 0.29, 0.06), "r": [0.07, 0.03, 0.025], "rot": [0, 0, 35], "k": 0.008, "kc": 0.003, "color": "@mouth", "op": "sub", "mirror": True},
    {"id": "mouth", "type": "box", "c": Hh(0.55, -0.112, 0.11), "r": [0.34, 0.012, 0.035], "rot": [0, 0, -7], "k": 0.008, "color": "@mouth", "op": "sub", "round": 0.006, "mirror": True},
    {"id": "mouthFront", "type": "box", "c": Hh(0.91, -0.14, 0), "r": [0.03, 0.013, 0.13], "k": 0.008, "color": "@mouth", "op": "sub", "round": 0.006},
]
for q in head: q["bone"] = HB
for j, z in enumerate((0.025, 0.06, 0.09, 0.115)):
    x0 = 0.9 - 0.07 * (z / 0.115) ** 2   # (round the muzzle's curve, just inside its front)
    head.append({"id": f"peg{j}", "type": "horn", "bone": HB, "pts": [Hh(x0 - 0.01, -0.11, z) + [0.008], Hh(x0, -0.135, z) + [0.007], Hh(x0 + 0.005, -0.158, z) + [0.0]], "color": "#d8d0b4", "mirror": True})
d["sculpt"]["eyes"] = {"at": Hh(0.12, 0.1, 0.14), "from": Hh(0.06, 0.08, 0), "r": 0.033, "iris": "@eye", "pupil": "round", "lid": "@lid", "socket": 1.3, "bone": HB}
i0 = [q.get("id") for q in shapes(d)].index("belly") + 1
d["sculpt"]["shape"][i0:i0] = neck + head
for x in d["extras"]:
    if "raw" in x and x["raw"]["id"] in ("eyeL", "eyeR"): x["raw"]["pos"] = [0.12, 0.1, 0.14 if x["raw"]["id"] == "eyeL" else -0.14]
    if "raw" in x and x["raw"]["id"] == "snout": x["raw"]["pos"] = [0.5, 0.0, 0]
# a low row of keratin bumps on the back: none (brachiosaurs show no evidence); the diplodocid back spines dropped
drop(d, r"^bspine\d$", r"^tspine\d$")
# ---- 6. scale, colours, coats
d["mount"] = {"h": 6.0, "speed": 0.9}
d["headTurn"] = 8
recolor(d, body="#7a7564", front="#77725f", neck="#77725f", head="#77725f", leg="#696555", foot="#4a473d", tail="#77725f", back="#52503f",
        belly="#c0b89c", claw="#2e2c24", lid="#3c3a2e", mouth="#3a2e26", eye="#3a2a14", crest="#8a6a4a", spine=None)
d["coats"] = [{"name": "grey-brown"}, {"name": "grey-brown"},
              {"name": "olive", "body": "#6a6c4e", "front": "#686a4e", "neck": "#686a4e", "head": "#6a6c50", "leg": "#5c5e46", "tail": "#686a4e", "back": "#44462f", "belly": "#b6b48e", "crest": "#5a5c40"},
              {"name": "rust crest", "body": "#706858", "front": "#6e6656", "neck": "#6e6656", "head": "#6e6656", "leg": "#605a4c", "tail": "#6e6656", "back": "#4a4436", "belly": "#c4b496", "crest": "#a4462e"}]
d["_about"] = ("BRACHIOSAURUS (2026-12-20, code/tools/creaturegen/rework/mesozoic/brachiosaurus.py) -- EXTINCT: a brachiosaurid sauropod of the Late Jurassic "
               "(Kimmeridgian-Tithonian, ~154-150 million years ago: Brachiosaurus altithorax in the Morrison Formation of North America; its "
               "kin Giraffatitan brancai in Tendaguru, Tanzania), drawn Giraffatitan-like as people know it. ~22 m long, the shoulders ~6 m and the "
               "head ~12.5 m up. Built on the diplodocus: the FORELIMBS stretched 1.45x and the hind 1.1x (forelegs longer than hind), the trunk "
               "pitched up 15 deg so the back slopes from high shoulders to the hips, a short deep chest; the NECK a new arc rising at ~70 deg from "
               "the shoulders and easing to ~45 deg at the head; a small head with the HIGH ARCHED NASAL CREST over the eyes (the nostrils on top "
               "of it), a broad rounded muzzle, spoon teeth (`horn`s); the trunk a big deep barrel (the torso ~3.6 m deep), the legs thick columns; the tail shortened to 0.58, thickened and held off the ground. Grey-brown, pale below; olive "
               "and rust-crested coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/brachiosaurus", d)
index("creatures/dinosaurs/brachiosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/brachiosaurus"])
print("head at", E)
if "--shot" in sys.argv: shot("creatures/dinosaurs/brachiosaurus", "brachiosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(ex + 0.35, ey + 0.1, 1.0))
