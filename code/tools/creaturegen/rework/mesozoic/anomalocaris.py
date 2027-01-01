# ANOMALOCARIS CANADENSIS (2026-12-21, rework/mesozoic/anomalocaris.py) -- the "strange shrimp", a radiodont of the
# Cambrian seas (the Burgess Shale), one of the first great predators: ~0.6 m, a flattened segmented body with a row of
# overlapping SWIMMING LOBES (flaps) down each side, a head with a dorsal plate, big compound eyes on STALKS, a round
# ring-plated mouth (oral cone) underneath, two SPINY GRASPING APPENDAGES curling forward and down from the front of
# the head, and a FAN of three pairs of tail blades. Built on the great white's swimming rig (sea/shark.json, dozen/
# dlib.py load: body, head, pectoral and tail bones, its side-to-side strokes), every shark shape dropped and the
# animal drawn new (mlib.py paddle for the lobes and tail blades); scaled 0.22. Writes assets/creatures/sea/anomalocaris.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 0.22
d = load("sea/shark")
d["name"] = "anomalocaris"
d["variants"] = {}; d["params"] = {"pointed": False, "hm": 0, "spots": False}
d["sculpt"]["shape"] = []
d["sculpt"].pop("shade", None)
sh = d["sculpt"]["shape"]
def bone_at(x): return "head" if x > 0.92 else "body" if x > -0.35 else "tail1" if x > -0.75 else "tail2" if x > -1.08 else "tail3" if x > -1.3 else "tail"
# ---- 1. the BODY: segments, flattened, widest behind the head, tapering to the tail
xs = [0.82 - 0.16 * i for i in range(13)]         # 0.82 .. -1.1
W = lambda x: 0.34 * (1 - ((0.55 - x) / 2.0) ** 2) if x < 0.55 else 0.34
for i, x in enumerate(xs):
    w = max(0.05, W(x))
    sh.append({"id": f"seg{i}", "type": "ell", "c": [round(x, 3), 0.0, 0], "r": [0.1, round(0.22 * w + 0.02, 3), round(w, 3)], "k": 0.05, "color": "@body", "bone": bone_at(x)})
    if i: sh.append({"id": f"segLine{i}", "type": "ell", "op": "paint", "c": [round(x + 0.08, 3), 0.05, 0], "r": [0.008, 0.2, round(w * 1.1, 3)], "k": 0.004, "kc": 0.008, "color": "@seam", "bone": bone_at(x)})
sh.append({"id": "tailStock", "type": "ell", "c": [-1.25, 0.0, 0], "r": [0.14, 0.035, 0.07], "k": 0.04, "color": "@body", "bone": "tail3"})
# ---- 2. the HEAD: a broad head with a dorsal plate, the stalked eyes, the oral cone below
sh += [{"id": "headBody", "type": "ell", "c": [1.02, 0.0, 0], "r": [0.2, 0.08, 0.28], "k": 0.05, "color": "@body", "bone": "head"},
       {"id": "headPlate", "type": "ell", "c": [1.07, 0.075, 0], "r": [0.17, 0.03, 0.12], "k": 0.02, "color": "@plate", "bone": "head"},
       {"id": "eyeStalk", "type": "cone", "a": [1.0, 0.04, 0.24], "b": [0.98, 0.09, 0.4], "ra": 0.035, "rb": 0.025, "k": 0.02, "color": "@body", "bone": "head", "mirror": True},
       {"id": "eye", "type": "ell", "c": [0.98, 0.1, 0.44], "r": [0.065, 0.055, 0.055], "k": 0.01, "color": "@eye", "wet": 0.5, "bone": "head", "mirror": True},
       {"id": "oralCone", "type": "ell", "c": [1.04, -0.09, 0], "r": [0.08, 0.025, 0.08], "k": 0.02, "color": "@plate", "bone": "head"},
       {"id": "mouth", "type": "ell", "c": [1.04, -0.115, 0], "r": [0.03, 0.02, 0.03], "k": 0.004, "color": "@dark", "op": "sub", "bone": "head"}]
# ---- 3. the GRASPING APPENDAGES: a segmented arm forward from the head's front, curling down and back, a spine
# pointing in and down from every segment
pts = []
for k in range(13):
    t = k / 12
    if t <= 0.45: p = [1.18 + 0.4 * t / 0.45, 0.01 - 0.02 * t, 0.07]
    else:
        u = (t - 0.45) / 0.55; ang = math.radians(90 - 190 * u)
        p = [1.58 + 0.13 * math.cos(ang) - 0.0, -0.12 + 0.13 * math.sin(ang), 0.07]
    pts.append([round(p[0], 4), round(p[1], 4), 0.1, round(0.045 * (1 - 0.6 * t), 4)])
sh.append({"id": "graspArm", "type": "sweep", "bones": ["head"], "pts": pts, "end": "point", "k": 0.01, "color": "@arm", "mirror": True})
for k in range(2, 12):
    p = pts[k]; q = pts[k + 1] if k + 1 < len(pts) else pts[k]
    dx, dy = q[0] - p[0], q[1] - p[1]; m = math.hypot(dx, dy) or 1
    nx, ny = dy / m, -dx / m                        # (the inner side of the curl)
    L = 0.06 * (1.1 - 0.5 * k / 12)
    sh.append({"id": f"armSpine{k}", "type": "horn", "bone": "head", "mirror": True, "color": "@spine", "aspect": 1.0,
               "pts": [[p[0], p[1], 0.09, 0.008], [round(p[0] + nx * L * 0.5, 4), round(p[1] + ny * L * 0.5, 4), 0.085, 0.005], [round(p[0] + nx * L, 4), round(p[1] + ny * L, 4), 0.08, 0.0]]})
    sh.append({"id": f"armRing{k}", "type": "ell", "op": "paint", "bone": "head", "mirror": True, "color": "@seam", "c": [p[0], p[1], 0.1], "r": [0.01, 0.01, 0.06], "k": 0.003, "kc": 0.004})
# ---- 4. the SWIMMING LOBES: eleven overlapping flaps down each side, longest mid-body, each a thin leaf out to the side
for i, x in enumerate([0.78 - 0.17 * j for j in range(11)]):
    w = max(0.06, W(x)); L = 0.3 * (1 - abs(i - 3) / 12) + 0.08
    a = [x + 0.11, 0.0, w * 0.8]; b = [x - 0.13, 0.0, w * 0.8]
    tip = [x - 0.12, 0.045 * (-1) ** i - 0.01, w * 0.8 + L]
    bn = "pectL" if i == 0 else bone_at(x)
    sh.append(paddle(f"lobe{i}", a, b, tip, 0.21, bn, color="@lobe", tip_color="@lobeEdge", thick=0.012, n=6, fair=0.01))
# ---- 5. the TAIL FAN: three pairs of long blades from the end, spread up and out in a V
for j, (ang, y, L) in enumerate(((18, 0.04, 0.55), (36, 0.08, 0.62), (54, 0.12, 0.55))):
    a = [-1.24, 0.01, 0.03]; b = [-1.36, 0.01, 0.03]
    t = math.radians(ang)
    tip = [round(-1.33 - L * math.cos(t), 3), y + 0.03, round(0.03 + L * math.sin(t), 3)]
    sh.append(paddle(f"tailBlade{j}", a, b, tip, 0.1, "tail", color="@lobe", tip_color="@lobeEdge", thick=0.01, n=5, fair=0.008))
# (the lobes and blades meshed coarser -- 2026-12-21, the triangle budget: sharp.js's default 36 rim samples x 7 rows
#  (+3 faired) made each flap ~1,500 triangles, 41k of 55k near; 28 x 6 on a ~10 cm flap)
for f in sh:
    if f["id"].startswith(("lobe", "tailBlade")): f.update({"n": 28, "across": 6})
# ---- 6. eyes (no sculpt eyes: they are the stalked shapes), colours, ways
d["sculpt"].pop("eyes", None)
d["colors"] = {"body": "#9a4e32", "plate": "#b06a42", "seam": "#5a2a18", "arm": "#a8603a", "spine": "#e0b080", "eye": "#141210", "dark": "#1a0e0a",
               "lobe": "#8a4a30", "lobeEdge": "#c88a5a"}
d["coats"] = [{"name": "red-brown"}, {"name": "red-brown"},
              {"name": "olive, pale lobes", "body": "#5e5e3c", "plate": "#7a7a4e", "seam": "#2e2e1e", "arm": "#6e6a42", "lobe": "#5a5a3a", "lobeEdge": "#a8a47a"},
              {"name": "dusky purple", "body": "#5a3a4a", "plate": "#7a5266", "seam": "#2a1a22", "arm": "#6a4456", "lobe": "#4e3442", "lobeEdge": "#9a7a8a"}]
d["flags"] = {"fly": {"alt": [0.3, 1.6], "speed": [0.3, 0.8], "hz": 0.9}}
for p in d["parts"]:
    a = p.get("anim")
    if a and p["id"].startswith("pect"): a.update({"deg": 14, "speed": 1.2})
scale_def(d, S)
d["_about"] = ("ANOMALOCARIS CANADENSIS (2026-12-21, code/tools/creaturegen/rework/mesozoic/anomalocaris.py) -- EXTINCT: a radiodont, a stem-group arthropod "
               "and one of the first large predators, of the middle Cambrian seas (Burgess Shale, British Columbia, ~508 million years ago; its kin in "
               "the Chengjiang of China and in Australia). ~0.6 m. A flat, wide (a third as wide as long) segmented body with eleven broad overlapping SWIMMING LOBES down each side "
               "(`fin`s, a wavy skirt), a head with a dorsal plate, big compound EYES ON STALKS, a ring-plated round mouth (oral cone) beneath, two SPINY GRASPING "
               "APPENDAGES curling forward and down from the front of the head, a FAN of three pairs of tail blades. On the shark's swimming rig "
               "(scaled 0.22). Red-brown; olive and dusky purple coats. Written whole by its script; nothing patches it after.")
save("sea/anomalocaris", d)
index("creatures/sea/anomalocaris", "creatures/sea/")
check(["creatures/sea/anomalocaris"])
if "--shot" in sys.argv: shot("creatures/sea/anomalocaris", "anomalocaris", sys.argv[sys.argv.index("--shot") + 1], head=(1.15 * S, 0.0, 0.4))
