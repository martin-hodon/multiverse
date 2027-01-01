# THE CHEETAH (2026-11-21, rework/carn/cheetah.py; replaces the kin "leopard recoloured"). What makes it a cheetah:
# a greyhound of a cat -- 80 cm at the shoulder on LONG THIN legs, a deep narrow chest over a tucked-up waist, a small
# ROUND head with a short muzzle, small low-set round ears, the black TEAR LINES from the inner eye down round the muzzle
# to the mouth's corner; solid round black spots (no rosettes) all over a tawny-gold ground, white belly; a long tail
# (70 cm) spotted at the root, then four or five black RINGS and a white tip. Base: the leopard (cat frame, the tiger's
# sculpt) at .9, every leg 55% longer, the trunk narrowed, the head at .78.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clib import *

d = load("mammals/leopard")
F = 0.9
scale_rig(d, F); scale_sculpt(d["sculpt"], F); d["params"]["s"] *= F
d["name"] = "cheetah"
d.pop("variants", None)

# ---- a narrow trunk on thin legs (before the lift: the legs' own z kept closer to the body)
region_map(d, ("body", "neck"), lambda p: [p[0], p[1], p[2] * 0.8], 1.0, [1, 1, 0.8])
for s in shapes(d):
    if region(s) in ("fore", "hind"): map_shape(s, lambda p: [p[0], p[1], p[2] * 0.82], 1.0, [0.74, 1, 0.72])
    if region(s) in ("fore", "hind") and s.get("type") == "cone": s["ra"] *= 0.74; s["rb"] *= 0.74
    if region(s) in ("fore", "hind") and s.get("type") == "tube": s["pts"] = [p[:3] + [p[3] * 0.74] for p in s["pts"]]
for k in ("front", "hind"): d["legs"][k][2] *= 0.82
d["legs"]["radii"] = [v * 0.72 for v in d["legs"]["radii"]]
d["legs"]["foot"] = [v * 0.8 for v in d["legs"]["foot"]]
for k in ("rear", "front"): d[k][5] *= 0.8
# the paws smaller (a cheetah's are narrow, the claws not sheathed)
for i in ("paw", "hpaw"): grow(d, i, 0.78, 0.9, 0.7)

# ---- long legs: shoulders up 22 cm, hips 21
lift(d, 0.22, 0.21)

# ---- the deep chest and the tucked waist
grow(d, "keel", 1.0, 1.55, 0.95); move(d, "keel", 0.0, -0.045, 0)
grow(d, "chest", 1.0, 1.08, 1.0); move(d, "chest", 0.0, -0.02, 0)
grow(d, "belly", 0.9, 0.55, 0.85); move(d, "belly", -0.03, 0.06, 0)
grow(d, "pouch", 0.85, 0.6, 0.8); move(d, "pouch", 0.0, 0.07, 0)
grow(d, "loin", 1.0, 0.8, 0.88); move(d, "loin", 0, 0.01, 0)
grow(d, "rump", 0.95, 0.92, 0.9)
# a slight arch over the loin (the spine band follows)
move(d, "spine", 0, 0.005, 0)
# the neck a little longer and slimmer
grow(d, "neck", 1.08, 0.9, 0.9)

# ---- the small round head
head_scale(d, 0.75)
# a short muzzle: the face drawn back toward the skull, the skull rounder (higher)
o = neck_end(d)
for i in ("muzzle", "pad", "chin", "nose", "whiskers", "lipL0", "lipL1", "lipL2"):
    if has(d, i): move(d, i, -0.02, 0, 0)
over(d, "bridge", b=[shape(d, "bridge")["b"][0] - 0.02, shape(d, "bridge")["b"][1], 0])
grow(d, "skull", 1.0, 1.12, 0.95); move(d, "skull", 0, 0.006, 0)
grow(d, "ruff", 0.7); grow(d, "jowl", 0.82, 0.82, 0.8); grow(d, "cheek", 0.95, 1.0, 0.9)
# the ears: small, round, set low and wide (the fins' outline scaled about their root)
for s in shapes(d):
    if s.get("id") == "ear":
        r0 = s["root"][0]; c0 = [sum(p[i] for p in s["root"]) / len(s["root"]) for i in range(3)]
        sq = lambda p: [c0[0] + (p[0] - c0[0]) * 0.85, c0[1] + (p[1] - c0[1]) * 0.85 - 0.002, c0[2] + (p[2] - c0[2]) * 0.95 + 0.002]
        map_shape(s, sq, 0.85)
        s["color"] = "@pale"; s["inner"] = "@white"; s["rimColor"] = "@black"
# the TEAR LINES: black, bold, from the inner corner of the eye down past the muzzle to the mouth's corner
# (paints, not the leopard's sunk decals: one clean line, a slight "C" forward round the whisker pad and back to the lip)
drop(d, "^tear")
# (round 2: the face's creases smoothed so the line lies on a surface, not in a valley; the small black corner decals made
# paints too; the head meshed finer so the line's edge is clean; the line one run of short overlapping paints)
for i in ("pad", "chin", "muzzle", "cheek", "bridge"): over(d, i, k=max(shape(d, i).get("k", 0.02), 0.04))
drop(d, "eyeOut")
for i in ("eyeIn", "lipL0", "lipL1", "lipL2"):
    sh = shape(d, i); sh["op"] = "paint"; sh["kc"] = 0.0015; sh.pop("k", None); sh["r"] = [sh["r"][0] * (1 if i == "eyeIn" else 0.8), sh["r"][1], 0.012]
M = d["sculpt"].setdefault("mesh", {}); M["focus"] = {"head": 6}; M["tris"] = [16000, 3000]; M["cell"] = M.get("cell", 0.0086) * 0.82
ein, lip = shape(d, "eyeIn")["c"], shape(d, "lipL2")["c"]
# (a filler along the line's path: the valley between cheek and muzzle filled, so the line lies on a smooth surface)
add(d, {"id": "tearFill", "type": "cone", "bone": "head", "a": [ein[0] - 0.004, ein[1] - 0.012, ein[2] + 0.008], "b": [lip[0] + 0.002, lip[1] + 0.01, lip[2] + 0.006],
        "ra": 0.015, "rb": 0.016, "k": 0.024, "color": "@body", "mirror": True})
path = [[ein[0] + 0.002, ein[1] - 0.003], [ein[0] + 0.004, ein[1] - 0.026], [(ein[0] + lip[0]) / 2 + 0.002, ein[1] - 0.05], [lip[0] + 0.003, lip[1] + 0.003]]
pts = []
for i in range(3):
    a, b = path[i], path[i + 1]
    for j in range(4): t = j / 4; pts.append([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t])
pts.append(path[-1])
for i in range(len(pts) - 1):
    a, b = pts[i], pts[i + 1]; c = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
    L = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))
    w = 0.0046 - 0.0014 * i / (len(pts) - 2)
    add(d, {"id": f"tear{i}", "type": "ell", "op": "paint", "bone": "head", "c": [c[0], c[1], 0.045], "r": [w, L * 0.85, 0.03],
            "rot": [0, 0, ang], "kc": 0.0022, "color": "@black", "mirror": True})
over(d, "muzzle", color="@cream"); over(d, "pad", color="@white"); over(d, "chin", color="@white")

# ---- the TAIL: 70 cm, low then sweeping up at the end, spotted at the root, rings, a white tip
T0 = d["tail"]
root = [d["rear"][0] - d["rear"][3] * 0.95, d["rear"][1] + 0.02]
tail_arc(d, root, 0.55, -0.45, -2.35, 0.032, 0.026, n=6, sway=16, speed=0.8)
rings = [[0.6, 0.655, "@black"], [0.7, 0.75, "@black"], [0.79, 0.835, "@black"], [0.87, 0.91, "@black"], [0.94, 1.0, "@white"]]
tail_sweep(d, lambda t: 0.034 - 0.01 * t + (0.004 if t > 0.85 else 0), m=16, k=0.02, kc=0.004, hair=1, color="@body", bands=rings,
           pat=21, frame="body")

# ---- the COAT: solid spots everywhere (pat 21), smaller and denser than the leopard's
for s in shapes(d):
    if s.get("pat") == 18: s["pat"] = 21
d["pat"] = "dots"
d["sculpt"]["patScale"] = 0.5
drop(d, "^bspot")   # (the leopard's big belly spots: the cheetah's belly is plain white)
# the belly stays white and spotless; spots fade into it
d["colors"] = {"body": "#d4a75e", "muzzle": "#f0e2c4", "ear": "#241a10", "leg": "#d8b06a", "eye": "#b88a2a", "nose": "#1a1210",
               "back": "#c8964c", "tuft": "#d4a75e", "tail": "#d4a75e", "white": "#f4efe4", "cream": "#ecdcb8", "pale": "#e2c48a",
               "black": "#16110c", "tear": "#16110c"}
d["coats"] = [{"name": "spotted"}, {"name": "spotted"}, {"name": "spotted"},
              {"name": "pale (Saharan)", "body": "#e2c896", "back": "#d8bc86", "leg": "#e6d0a2", "tail": "#e2c896", "tuft": "#e2c896", "pale": "#ecdcb6", "black": "#5a4632", "tear": "#3a2c20"}]
d["params"]["tailSway"] = 16
d["_about"] = ("THE CHEETAH (2026-11-21, code/tools/creaturegen/rework/carn/cheetah.py): built from the leopard (cat frame, the tiger's "
               "sculpt) at .9 and reshaped -- every leg 55% longer and thinner (80 cm at the shoulder), the trunk narrowed to .8, a deep "
               "keel over a tucked-up waist, a longer slimmer neck, the head at .8 with a shorter muzzle and a rounder skull, small low "
               "round ears, the bold black tear lines from the eye to the mouth's corner; solid round spots (no rosettes) all over a "
               "tawny-gold ground and a white belly; a 70 cm tail (one sweep) spotted at the root, four black rings and a white tip. "
               "Written whole by its script.")
run("mammals/cheetah", "cheetah", d, head=0.2)
