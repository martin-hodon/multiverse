# GALLIMIMUS BULLATUS (2026-12-21, rework/mesozoic/gallimimus.py) -- the "chicken mimic", the largest well-known
# ornithomimid of the latest Cretaceous Gobi: ~6 m, an OSTRICH-LIKE runner -- long legs, a long slender neck, a small
# head with a long TOOTHLESS BEAK, large eyes -- but with a LONG STIFF TAIL and short clawed arms; feathered (ornithomimid
# fossils keep plumage and arm "wings"). Built on the ostrich (dozen/dlib.py load): its plumage, legs and neck kept, its
# tail plumes dropped for a long bony feathered tail (a `sweep` with a fringe of feathers, mlib.py tail_fringe), the beak
# drawn out, three-clawed hands at the wings, scaled 1.5. Writes assets/creatures/dinosaurs/gallimimus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.5
d = load("birds/ostrich")
d["name"] = "gallimimus"
d.pop("variants", None)
P = {p["id"]: p for p in d["parts"]}
# ---- 1. the tail: the ostrich's plumes out, a long stiff tail held level behind the hips, fringed with feathers
drop(d, r"^(tail|tuft)$")
T0 = [-0.33, 1.3]; TL = 1.95; TA = math.radians(-6)
tu = [-math.cos(TA), math.sin(TA)]
tp = lambda s: [round(T0[0] + tu[0] * s, 4), round(T0[1] + tu[1] * s, 4)]
P["tail"]["rot"] = [0, 0, 90 - math.degrees(TA)]
P["tail"]["anim"] = {"axis": "y", "deg": 4, "speed": 0.5, "phase": 0}
d["sculpt"]["shape"].append({"id": "tailBone", "type": "sweep", "bones": ["tail"], "end": "point", "k": 0.04, "color": "@back", "pat": "shag",
                             "pts": [tp(-0.05) + [0.0, 0.2], tp(0.3) + [0.0, 0.15], tp(0.8) + [0.0, 0.095], tp(1.3) + [0.0, 0.055], tp(1.7) + [0.0, 0.03], tp(TL) + [0.0, 0.012]]})
d["sculpt"]["shape"] += tail_fringe("tailFeather", tp, TL, [(0.25, 0.14, 0.045), (0.8, 0.2, 0.05), (1.4, 0.22, 0.05), (TL - 0.02, 0.2, 0.045)], color="@tail", tip="@tailTip", n=14, bone="tail")
# ---- 2. the head: the beak drawn out 1.45x, flatter (a goose-like toothless bill), the eye a little bigger
for i in ("upperBill", "lowerBill"):
    q = shape(d, i); x0 = q["pts"][0][0]
    q["pts"] = [[x0 + (p[0] - x0) * 1.45, p[1] - (p[0] - x0) * 0.1] + p[2:] for p in q["pts"]]
shape(d, "neck")["pat"] = "shag"   # (a feathered neck, not the ostrich's bare one)
# ---- 3. the hands: a forearm out of the wing's leading edge, three long straight claws
WR = [0.2, 1.17, 0.29]
d["sculpt"]["shape"].append({"id": "forearm", "type": "cone", "bone": "wingL", "a": WR, "b": [0.3, 1.0, 0.3], "ra": 0.035, "rb": 0.025, "k": 0.02, "color": "@leg", "mirror": True})
for j, dz in enumerate((-0.025, 0.0, 0.025)):
    b = [0.3, 1.0, 0.3 + dz]
    d["sculpt"]["shape"].append({"id": f"handClaw{j}", "type": "horn", "bone": "wingL", "mirror": True, "color": "@claw", "aspect": 1.4, "up": [1, 0, 0],
                                 "pts": [[b[0] - 0.01, b[1] + 0.01, b[2], 0.016], [b[0] + 0.02, b[1] - 0.05, b[2], 0.013], [b[0] + 0.035, b[1] - 0.11, b[2], 0.007], [b[0] + 0.04, b[1] - 0.15, b[2], 0.0]]})
# ---- 4. colours, size
d["colors"].update({"back": "#5e4c38", "under": "#c8b494", "rump": "#5e4c38", "vent": "#b4a080", "neck": "#7a644a", "head": "#7a644a", "crown": "#4e3e2e", "cheek": "#8a7458",
                    "throat": "#c8b494", "bill": "#38302a", "billLo": "#38302a", "thigh": "#6a5640", "leg": "#8a7a62", "tail": "#5e4c38", "tailTip": "#3a2e22", "cov": "#4e3e2e",
                    "covTip": "#5e4c38", "gcov": "#4e3e2e", "gcovTip": "#6a5640", "sec": "#6a5640", "secTip": "#3a2e22", "prim": "#6a5640", "primTip": "#2e241a",
                    "wpad": "#4e3e2e", "collar": "#7a644a", "tert": "#6a5640", "tertTip": "#3a2e22", "claw": "#2a241e", "eye": "#3a2a12"})
d["coats"] = [{"name": "brown, pale below"}, {"name": "brown, pale below"},
              {"name": "grey, white throat", "colors": {"back": "#4e4e4c", "rump": "#4e4e4c", "neck": "#6a6a66", "head": "#6a6a66", "cheek": "#7a7a74", "throat": "#e4e2dc", "under": "#d8d6d0",
                                                       "tail": "#4e4e4c", "cov": "#3e3e3c", "sec": "#5a5a56", "prim": "#5a5a56", "tert": "#5a5a56", "collar": "#6a6a66", "thigh": "#5a5a56"}},
              {"name": "rufous, barred wings", "colors": {"back": "#7a4a2a", "rump": "#7a4a2a", "neck": "#8a5a36", "head": "#8a5a36", "cheek": "#9a6a44", "tail": "#7a4a2a",
                                                         "cov": "#5a3420", "sec": "#8a5a36", "secTip": "#2e1a10", "prim": "#8a5a36", "tert": "#8a5a36", "collar": "#8a5a36", "thigh": "#6a4024"}}]
d["flags"] = {"print": "bird", "shy": 5, "peck": 0.3}
d["mount"] = {"h": 2.6, "speed": 2.8}
scale_def(d, S)
d["_about"] = ("GALLIMIMUS BULLATUS (2026-12-21, code/tools/creaturegen/rework/mesozoic/gallimimus.py) -- EXTINCT: an ornithomimid theropod of the "
               "Late Cretaceous Gobi of Mongolia (Nemegt Formation, Maastrichtian, ~70 million years ago). ~6 m long, ~1.9 m at the hips, a fast "
               "OSTRICH-LIKE runner. Built on the ostrich (scaled 1.5): long legs, a long slender neck, a small head with a long flat TOOTHLESS "
               "BEAK and large eyes; a LONG STIFF TAIL held level (a `sweep`, shaggy, with a fringe of feathers down both sides); short arms "
               "ending in three long straight claws, with feathered 'wings' (ornithomimid fossils keep plumage). Brown, pale below; grey "
               "white-throated and rufous coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/gallimimus", d)
index("creatures/dinosaurs/gallimimus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/gallimimus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/gallimimus", "gallimimus", sys.argv[sys.argv.index("--shot") + 1], head=(0.68 * S, 2.53 * S, 0.7))
