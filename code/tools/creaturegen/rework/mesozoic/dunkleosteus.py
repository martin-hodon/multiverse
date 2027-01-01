# DUNKLEOSTEUS TERRELLI (2026-12-21, rework/mesozoic/dunkleosteus.py) -- the great armoured fish (an arthrodire
# placoderm) of the Late Devonian seas: ~4 m (recent estimates), the head and the front of the body cased in BONY
# PLATES -- an angular, wedge-shaped head shield hinged to a thoracic shield, big eyes ringed with plates -- and instead
# of teeth self-sharpening BONY BLADE JAWS ending in two pointed tooth-plates that meet as a beak; behind the armour a naked SHARK-LIKE body with a
# heterocercal tail. Built on the great white (sea/shark.json, dozen/dlib.py load): its body, fins and tail kept, its
# snout, mouth and gills dropped, the armour and blade jaws new; scaled 1.3. Writes assets/creatures/sea/dunkleosteus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.3
d = load("sea/shark")
d["name"] = "dunkleosteus"
d["variants"] = {}
d["params"] = {"pointed": False, "hm": 0, "spots": False}
drop(d, r"^(foil\w*|snout|snoutLow|nostril|mouth|gill\d|keel)$")
# ---- 1. the ARMOUR: an ANGULAR, wedge-shaped helmet (boxes, little rounding, joined with small blends so the edges stay
# sharp): a flat-topped head shield, a snout plate sloping down-forward, cheek plates with a sharp lower edge, a thoracic
# shield boxing the front of the body; the seams between plates dark grooves. (Boxes carry no coat pattern: one that does
# renders black.)
H = "head"
arm = [
    {"id": "headShield", "type": "box", "bone": H, "c": [1.08, 0.05, 0], "r": [0.3, 0.15, 0.235], "rot": [0, 0, -7], "round": 0.05, "k": 0.03},
    {"id": "headTaper", "type": "box", "bone": H, "c": [1.38, 0.24, 0], "r": [0.2, 0.12, 0.3], "rot": [0, 0, -38], "round": 0.01, "k": 0.03, "op": "sub"},   # (the wedge: the top slopes off forward)
    {"id": "snoutSide", "type": "box", "bone": H, "c": [1.38, 0.0, 0.3], "r": [0.24, 0.2, 0.1], "rot": [0, -30, 0], "round": 0.01, "k": 0.03, "op": "sub", "mirror": True},   # (and narrows in plan)
    {"id": "snoutShield", "type": "box", "bone": H, "c": [1.33, -0.04, 0], "r": [0.14, 0.11, 0.17], "rot": [0, 0, -24], "round": 0.04, "k": 0.03},
    {"id": "cheekPlate", "type": "box", "bone": H, "c": [1.16, -0.09, 0.15], "r": [0.27, 0.11, 0.07], "rot": [0, 9, 0], "round": 0.025, "k": 0.025, "mirror": True},
    {"id": "thoracic", "type": "box", "c": [0.68, -0.02, 0], "r": [0.24, 0.22, 0.265], "round": 0.1, "k": 0.06},
    {"id": "spinalPlate", "type": "horn", "mirror": True, "color": "@plate", "aspect": 1.6, "up": [0, 1, 0],
     "pts": [[0.82, -0.2, 0.22, 0.04], [0.7, -0.23, 0.27, 0.025], [0.56, -0.25, 0.3, 0.0]]},
]
for q in arm: q.update({"color": "@plate", "wet": 0.05})
def groove(id, pts, bone=H, r=0.011, mirror=False):
    q = {"id": id, "type": "tube", "bone": bone, "op": "sub", "color": "@seam", "k": 0.004, "pts": [[round(v, 4) for v in p] + [r] for p in pts]}
    if mirror: q["mirror"] = True
    return q
def ring(id, x, ry, rz, yc, bone, n=16, r=0.011):
    return groove(id, [[x, yc + ry * math.cos(2 * math.pi * k / n), rz * math.sin(2 * math.pi * k / n)] for k in range(n + 1)], bone, r)
seams = [ring("seamNeck", 0.92, 0.27, 0.3, 0.0, "body", r=0.014),
         groove("seamMid", [[0.84, 0.2, 0], [1.08, 0.205, 0], [1.3, 0.17, 0]]),
         groove("seamCheek", [[0.92, 0.02, 0.27], [1.1, 0.0, 0.27], [1.28, -0.03, 0.24]], r=0.014, mirror=True)]
d["sculpt"]["shape"] += arm + seams
# ---- 2. the BLADE JAWS: a deep straight lower jaw plate, a long straight mouth line, bone blades along both edges ending
# at the front in two pointed tooth-plates (upper and lower) that meet as a beak
jaws = [
    {"id": "lowerJaw", "type": "box", "bone": H, "c": [1.2, -0.23, 0], "r": [0.31, 0.055, 0.165], "round": 0.03, "k": 0.025, "color": "@plate"},
    {"id": "mouthLine", "type": "box", "bone": H, "c": [1.26, -0.168, 0], "r": [0.29, 0.007, 0.2], "round": 0.004, "k": 0.003, "color": "@gape", "op": "sub"},
    {"id": "upperBlade", "type": "box", "bone": H, "c": [1.25, -0.15, 0.0], "r": [0.19, 0.016, 0.175], "round": 0.004, "k": 0.006, "color": "@blade"},
    {"id": "lowerBlade", "type": "box", "bone": H, "c": [1.25, -0.187, 0.0], "r": [0.19, 0.016, 0.16], "round": 0.004, "k": 0.006, "color": "@blade"},
]
beak = [{"id": "upperToothPlate", "type": "horn", "bone": H, "mirror": True, "color": "@blade", "tip": "@bladeTip", "tipAt": 0.5, "aspect": 1.1, "up": [1, 0, 0],
         "pts": [[1.42, -0.1, 0.04, 0.032], [1.46, -0.15, 0.036, 0.028], [1.485, -0.2, 0.032, 0.012], [1.495, -0.225, 0.03, 0.0]]},
        {"id": "lowerToothPlate", "type": "horn", "bone": H, "mirror": True, "color": "@blade", "tip": "@bladeTip", "tipAt": 0.5, "aspect": 1.1, "up": [1, 0, 0],
         "pts": [[1.44, -0.27, 0.035, 0.032], [1.48, -0.23, 0.032, 0.026], [1.505, -0.18, 0.03, 0.01], [1.512, -0.155, 0.028, 0.0]]}]
d["sculpt"]["shape"] += jaws + beak
# ---- 3. the eyes: big, on the shield's sides (where a ray out from the middle meets it), each ringed by a plate ring
hit = probe_rays(d, [[[1.2, 0.08, 0.0], [1.2, 0.08, 0.6]]])[0]
ez = hit[2] if hit else 0.22
d["sculpt"]["eyes"] = {"at": [1.2, round(hit[1] if hit else 0.08, 4), round(ez - 0.012, 4)], "from": [1.2, 0.08, 0], "r": 0.03, "color": "#0c0c0a", "iris": "@eye",
                       "pupil": "round", "lid": False, "sink": 0.45, "socket": 1.25, "bone": H}
d["sculpt"]["shape"].append({"id": "eyeRing", "type": "tube", "bone": H, "op": "paint", "color": "@seam", "k": 0.005, "mirror": True,
                             "pts": [[round(1.2 + 0.045 * math.cos(2 * math.pi * k / 14), 4), round((hit[1] if hit else 0.08) + 0.045 * math.sin(2 * math.pi * k / 14), 4), round(ez - 0.01, 4), 0.007] for k in range(15)]})
# ---- 4. the rear body a little shorter and stockier behind the armour; slower strokes
for p in d["parts"]:
    if p.get("anim"): p["anim"]["speed"] = p["anim"]["speed"] * 0.75
d["sculpt"].pop("shade", None)                      # (no pale shark belly: the naked hind body one even, lighter colour)
d["colors"].update({"plate": "#4e4434", "seam": "#1a1610", "blade": "#c8bc9c", "bladeTip": "#7a7058", "skin": "#7e8488", "fin": "#6a7074", "pale": "#8a8e90", "dark": "#141210", "eye": "#b89848", "gape": "#5a3a34"})
d["coats"] = [{"name": "bronze plates, grey body"}, {"name": "bronze plates, grey body"},
              {"name": "dark bronze, slate body", "plate": "#3a3226", "seam": "#120f0a", "skin": "#5a6268", "fin": "#4a5258", "pale": "#646c70"},
              {"name": "grey plates, sandy body", "plate": "#4a4a46", "seam": "#1a1a18", "skin": "#9a9280", "fin": "#848070", "pale": "#a49c8a"}]
d["flags"] = {"fly": {"alt": [0.5, 2.0], "speed": [0.8, 1.8], "hz": 0.5}}
scale_def(d, S)
d["_about"] = ("DUNKLEOSTEUS TERRELLI (2026-12-21, code/tools/creaturegen/rework/mesozoic/dunkleosteus.py) -- EXTINCT: an arthrodire placoderm, an armoured "
               "fish of the Late Devonian seas of North America, Europe and North Africa (Famennian, ~372-359 million years ago; the Cleveland "
               "Shale). ~4 m (recent estimates). Built on the great white shark (scaled 1.3): its naked shark-like rear body, fins and heterocercal "
               "tail kept; the front cased in BONY ARMOUR -- an angular wedge-shaped helmet (flat-topped head shield, sloping snout plate, sharp-edged cheek "
               "plates; `box`es) hinged to a thoracic shield, the seams dark grooves, big eyes ringed with plates -- and no teeth but self-sharpening "
               "BONY BLADE JAWS along a long straight mouth, ending in two pointed tooth-plates, upper and lower, that meet as a beak. Dark bronze "
               "armour on a lighter naked grey body; slate-bodied and grey-plated sandy coats. Written whole by its script; nothing patches it after.")
save("sea/dunkleosteus", d)
index("creatures/sea/dunkleosteus", "creatures/sea/")
check(["creatures/sea/dunkleosteus"])
if "--shot" in sys.argv: shot("creatures/sea/dunkleosteus", "dunkleosteus", sys.argv[sys.argv.index("--shot") + 1], head=(1.25 * S, -0.05 * S, 1.3))
