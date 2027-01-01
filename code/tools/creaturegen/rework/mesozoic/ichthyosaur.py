# THE ICHTHYOSAUR (2026-12-20, rework/mesozoic/ichthyosaur.py) -- Ichthyosaurus communis of the Lower Jurassic seas
# (Lyme Regis, Mary Anning's finds), ~2.8 m: a DOLPHIN-SHAPED reptile -- a spindle body, a LONG NARROW SNOUT lined with
# small conical teeth, HUGE EYES ringed by bone (the sclerotic ring), a triangular fleshy DORSAL FIN, a VERTICAL
# CRESCENT TAIL FIN (the backbone bent down into its lower lobe), long front PADDLES and small hind ones; it swims by
# beating the tail from SIDE TO SIDE (a fish's stroke, not a dolphin's up-and-down). Built on the dolphin (dozen/dlib.py
# load): its spindle body, countershading and rig kept, the tail's bones turned to swing sideways, the head, fins and
# flippers new (mlib.py paddle, tail_fin, sail_fin, cone_teeth). Writes assets/creatures/sea/ichthyosaur.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.05
d = load("sea/dolphin")
d["name"] = "ichthyosaur"
d.pop("params", None)
P = {p["id"]: p for p in d["parts"]}
# ---- 1. the rig: the body and tail swing side to side (axis y); hind flipper bones
for k in ("body", "tail1", "tail2", "tail3", "fluke"):
    if P[k].get("anim"): P[k]["anim"]["axis"] = "y"
P["fluke"]["anim"]["deg"] = 18.0
for sd, sg in (("L", 1), ("R", -1)):
    d["parts"].append({"id": f"hind{sd}", "parent": "body", "shape": "sphere", "size": {"r": 0.02}, "pos": [-0.22, -0.12, 0.08 * sg], "color": "@cape",
                       "anim": {"axis": "x", "deg": 4 * sg, "speed": 0.55, "phase": 1.6}})
# ---- 2. the dolphin's head, beak, blowhole, keels, fins and flukes gone; the common dolphin's marks gone
drop(d, "trunk0", "melon", "jaw", "mouth", "blow", "blowLip", "keelD", "keelV", "flukes", "fin", "pect", "thor", "thorTip", "rear", "rearUp", "belly", "eyeRing", "flipStripe")
d["sculpt"]["shape"] = [q for q in shapes(d) if q.get("id") not in ("keelD", "keelV")]
# ---- 3. the HEAD: a rounded skull running into a long narrow rostrum; the lower jaw as long
head = [
    {"id": "skull", "type": "ell", "c": [0.83, 0.005, 0], "r": [0.21, 0.14, 0.125], "k": 0.05, "color": "@cape", "wet": 0.16},
    {"id": "temple", "type": "ell", "c": [0.74, 0.03, 0], "r": [0.14, 0.13, 0.14], "k": 0.05, "color": "@cape", "wet": 0.16},
    {"id": "rostrum", "type": "tube", "pts": [[0.97, -0.012, 0, 0.065], [1.12, -0.028, 0, 0.04], [1.3, -0.036, 0, 0.026], [1.47, -0.04, 0, 0.016], [1.55, -0.041, 0, 0.009]], "k": 0.03, "color": "@cape", "wet": 0.16},
    {"id": "jaw", "type": "tube", "pts": [[0.82, -0.075, 0, 0.075], [1.05, -0.07, 0, 0.042], [1.3, -0.062, 0, 0.024], [1.5, -0.056, 0, 0.011]], "k": 0.03, "color": "@pale", "wet": 0.16},
    {"id": "mouth", "type": "tube", "op": "paint", "pts": [[1.53, -0.052, 0.007, 0.004], [1.35, -0.058, 0.022, 0.004], [1.15, -0.062, 0.035, 0.0045], [0.98, -0.066, 0.058, 0.005], [0.86, -0.075, 0.088, 0.005]],
     "k": 0.003, "kc": 0.002, "color": "@dark", "mirror": True},
    {"id": "naris", "type": "ell", "c": [0.95, 0.03, 0.052], "r": [0.022, 0.006, 0.006], "k": 0.003, "color": "@dark", "op": "sub", "mirror": True},
    {"id": "ring", "type": "ell", "c": [0.82, 0.035, 0.118], "r": [0.062, 0.058, 0.03], "k": 0.01, "kc": 0.01, "color": "@ring", "op": "paint", "mirror": True},
]
for q in head: q["bone"] = "head"
RX = [(0.97, -0.012, 0.065), (1.12, -0.028, 0.04), (1.3, -0.036, 0.026), (1.47, -0.04, 0.016), (1.55, -0.041, 0.009)]
def rost(x):   # (the rostrum's centre height and radius at x)
    for (x0, y0, r0), (x1, y1, r1) in zip(RX, RX[1:]):
        if x0 <= x <= x1: t = (x - x0) / (x1 - x0); return y0 + (y1 - y0) * t, r0 + (r1 - r0) * t
    return RX[-1][1], RX[-1][2]
def gum(x, f=1.0, g=0.55):
    y, r = rost(x); return [x, y - g * r, f * r]
up_line = lambda t: gum(1.02 + 0.46 * t)
lo_line = lambda t: [p + q for p, q in zip(gum(1.04 + 0.44 * t, 1.0, 1.0), [0, -0.004, 0])]
teeth = cone_teeth("toothU", up_line, 9, 0.016, 0.0038, down=True, lean=0.1, color="#e8e0cc") + cone_teeth("toothL", lo_line, 8, 0.014, 0.0034, down=False, lean=0.1, color="#e8e0cc")
d["sculpt"]["shape"][0:0] = head + teeth
d["sculpt"]["eyes"].update({"at": [0.82, 0.035, 0.12], "from": [0.8, 0.035, 0], "r": 0.038, "iris": "#c8a040", "color": "#0a0806", "sink": 0.45, "socket": 1.12, "lid": "@ring"})
# ---- 4. the tail: the backbone bent down into the lower lobe; the crescent fin
over(d, "trunk5", pts=[[-1.08, 0.0117, 0, 0.0306], [-1.13, 0.008, 0, 0.026], [-1.18, -0.004, 0, 0.02], [-1.23, -0.024, 0, 0.014], [-1.28, -0.05, 0, 0.009]])
d["sculpt"]["shape"].append(tail_fin("tailFin", [-1.07, 0.032, 0], [-1.07, -0.01, 0], [-1.43, 0.37, 0], [-1.25, -0.005, 0], [-1.41, -0.33, 0], "fluke",
                                     color="@cape", tip_color="@dark", thick=0.032, fair=0.02, swell=[0.03, 0.06, 1.2]))
# ---- 5. the dorsal fin: triangular, pointed, swept back, a little behind the middle
froot = [[0.29, 0.205, 0], [0.176, 0.2038, 0], [0.062, 0.1948, 0], [-0.052, 0.1813, 0], [-0.166, 0.1636, 0]]
d["sculpt"]["shape"].append(sail_fin("dorsal", froot, [0.0, 0.08, 0.17, 0.25, 0.0], bone="body", color="@cape", tip="@dark", tipAt=0.7, thick=0.03, slope=0.3, fair=0.02, lean=0.5, wet=0.16))
d["sculpt"]["shape"][-1]["corners"] = [3]
# ---- 6. the paddles: long front ones on the pectoral bones, small hind ones
d["sculpt"]["shape"].append(paddle("foreFlipper", [0.66, -0.13, 0.1], [0.52, -0.11, 0.105], [0.27, -0.31, 0.37], 0.06, "pectL", color="@cape", tip_color="@dark", thick=0.028, fair=0.015, wet=0.16))
d["sculpt"]["shape"].append(paddle("hindFlipper", [-0.12, -0.115, 0.08], [-0.2, -0.105, 0.08], [-0.36, -0.2, 0.21], 0.035, "hindL", color="@cape", tip_color="@dark", thick=0.02, fair=0.012, wet=0.16))
# ---- 7. colours, size
d["sculpt"]["shade"].pop("when", None)
d["sculpt"]["shade"].update({"back": "#3e4650", "belly": "#d8d6cc"})
d["colors"] = {"cape": "#4e5862", "pale": "#dcdad0", "dark": "#262c32", "ring": "#8c949a", "fin": "#3e4650"}
d["coats"] = [{"name": "slate, countershaded"}, {"name": "slate, countershaded"},
              {"name": "dark brown", "cape": "#4a4038", "dark": "#2a221c", "ring": "#8a7c68", "pale": "#d8ccb4"},
              {"name": "blue-grey, mottled", "cape": "#5a6c7a", "dark": "#34404a", "ring": "#a0aab2", "pale": "#e0e2de"}]
scale_def(d, S)
d["_about"] = ("THE ICHTHYOSAUR (2026-12-20, code/tools/creaturegen/rework/mesozoic/ichthyosaur.py) -- EXTINCT: Ichthyosaurus communis, a marine reptile "
               "(not a dinosaur) of the Early Jurassic seas of Europe (Hettangian-Sinemurian, ~200-190 million years ago: Lyme Regis, Mary Anning's "
               "finds). ~2.8 m, DOLPHIN-SHAPED: built on the dolphin (its spindle body, countershading and rig, scaled 1.05) with its own head -- a "
               "rounded skull running into a LONG NARROW SNOUT and as long a lower jaw, lined with small conical teeth (`horn`s); HUGE EYES (twice the "
               "dolphin's, 8 cm) in a pale-rimmed SCLEROTIC RING -- no blowhole, the nostrils before the eyes; a triangular pointed DORSAL FIN; a "
               "VERTICAL CRESCENT TAIL FIN (one `fin`, the backbone bent down into its lower lobe); long front PADDLES and small hind ones (`fin`s on "
               "their own bones). It swims with a fish's stroke: the body and tail swing SIDE TO SIDE (the dolphin's bones re-set to axis y). Slate, "
               "countershaded; dark brown and blue-grey coats. Written whole by its script; nothing patches it after.")
save("sea/ichthyosaur", d)
index("creatures/sea/ichthyosaur", "creatures/sea/")
check(["creatures/sea/ichthyosaur"])
if "--shot" in sys.argv: shot("creatures/sea/ichthyosaur", "ichthyosaur", sys.argv[sys.argv.index("--shot") + 1], head=(1.1 * S, 0.0, 0.55))
