# RHAMPHORHYNCHUS MUENSTERI (2026-12-21, rework/extinct2/rhamphorhynchus.py) -- the long-tailed pterosaur of the Late
# Jurassic Solnhofen lagoons of Bavaria (the "rhamphorhynchoids" against Pterodactylus's short-tailed kind): ~1.5 m
# across the wings, a crow's body. What makes it a Rhamphorhynchus and not a pteranodon: NO CREST; a shorter, slender
# head whose long jaws hold big NEEDLE TEETH slanting forward (a fish-trap), the jaw tips toothless and pointed; and the
# LONG STIFF TAIL -- longer than body and neck together -- ending in a DIAMOND-SHAPED VANE held upright. Built on the
# pteranodon (dozen/dlib.py load): the crest dropped, the head shortened 0.55x and slimmed about its back, the teeth new
# (`horn`s, mlib.py cone_teeth), the tail a thin tube on a tail bone of its own (it keeps its line in flight: its
# `flyRot` undoes the body's), the vane two `fin` sheets (mlib.py sail_fin, up and down); scaled 0.25. Writes
# assets/creatures/dinosaurs/rhamphorhynchus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *

S = 0.25
d = load("dinosaurs/pteranodon")
d["name"] = "rhamphorhynchus"
drop(d, r"^(crest|crestCore|tail)$")
# ---- 1. the HEAD: 0.55x as long and 0.85x as deep about the skull's back; the eye kept its size
K = [0.24, 1.03]
e0 = d["sculpt"]["eyes"]["r"]
head_scale(d, K, 0.85, fx=0.55)
d["sculpt"]["eyes"]["r"] = round(e0 * 1.05, 5)
# the jaws' line (the mouth cut, as moved): the TEETH along it -- long, slender, slanting forward, upper and lower
# interlocking; the jaw tips (the last eighth) bare
mA, mB = shape(d, "mouthL")["a"], shape(d, "mouthL")["b"]          # (a the tip, b the gape's back)
def jaw(t, dy, z):
    return [mB[0] + (mA[0] - mB[0]) * t, mB[1] + (mA[1] - mB[1]) * t + dy, z]
up_line = lambda t: jaw(0.25 + 0.6 * t, 0.004, 0.034 - 0.022 * t)
lo_line = lambda t: jaw(0.22 + 0.6 * t, -0.006, 0.03 - 0.02 * t)
teeth = cone_teeth("toothU", up_line, 6, 0.03, 0.005, down=True, lean=0.7, big=(3, 4), splay=0.12, color="#ddd2b8") + \
        cone_teeth("toothL", lo_line, 5, 0.028, 0.0048, down=False, lean=0.7, big=(3,), splay=0.12, color="#ddd2b8")
d["sculpt"]["shape"] += teeth
# ---- 2. the LONG TAIL on a bone of its own: from the hips straight back and a touch down, ~2.4x the body's length
P = {p["id"]: p for p in d["parts"]}
B0 = P["body"]["pos"]; ROT = math.radians(P["body"]["rot"][2])
T0 = [-0.21, 0.465]
rel = [T0[0] - B0[0], T0[1] - B0[1]]
d["parts"].append({"id": "tail", "parent": "body", "shape": "sphere", "size": {"r": 0.01},
                   "pos": [round(rel[0] * math.cos(ROT) + rel[1] * math.sin(ROT), 4), round(-rel[0] * math.sin(ROT) + rel[1] * math.cos(ROT), 4), 0.0],
                   "rot": [0.0, 0.0, 0.0], "color": 8421504, "flyRot": [0.0, 0.0, -P["body"]["flyRot"][2]],
                   "anim": {"axis": "y", "deg": 3, "speed": 0.4, "phase": 0.5}})
TL, TA = 2.4, math.radians(-4)
tu = [-math.cos(TA), math.sin(TA)]
tp = lambda s: [round(T0[0] + tu[0] * s, 4), round(T0[1] + tu[1] * s, 4), 0.0]
d["sculpt"]["shape"].append({"id": "tailRoot", "type": "cone", "a": [-0.13, 0.5, 0.0], "b": tp(0.12), "ra": 0.03, "rb": 0.018, "k": 0.02, "color": "@back", "pat": "agouti"})
d["sculpt"]["shape"].append({"id": "tail", "type": "tube", "bone": "tail", "k": 0.006, "color": "@back",
                             "pts": [tp(0.0) + [0.022], tp(0.3) + [0.014], tp(1.0) + [0.01], tp(1.8) + [0.008], tp(TL - 0.3) + [0.007], tp(TL) + [0.004]]})
# the VANE: a diamond held upright at the tail's end -- two fins on the last stretch, one up, one down
VR = [tp(TL - 0.42 + 0.42 * k / 6) for k in range(7)]
HV = [0.0, 0.05, 0.1, 0.14, 0.11, 0.06, 0.0]
d["sculpt"]["shape"] += [
    sail_fin("vaneUp", VR, HV, bone="tail", color="@vane", tip="@vaneTip", tipAt=0.55, thick=0.008, slope=0.3, fair=0.006, n=20, across=4),
    sail_fin("vaneDown", VR, [h * 0.85 for h in HV], bone="tail", color="@vane", tip="@vaneTip", tipAt=0.55, thick=0.008, slope=0.3, fair=0.006, n=20, across=4, down=True),
]
# ---- 3. colours, scale
recolor(d, body="#6a5440", back="#4e3c2c", belly="#b8a486", neck="#6a5440", head="#6e5844", face="#705a44", beak="#c89a4a", jaw="#b88a40", beakTip="#3a2c1e",
        mem="#4a382a", arm="#5e4a38", bone="#5a4634", limb="#5e4c3a", leg="#6a5848", foot="#4a3e32", lid="#3e3026", vane="#8a3a24", vaneTip="#2a1a12",
        crest=None, crestBase=None, crestEdge=None)
d["coats"] = [{"name": "brown, red vane"}, {"name": "brown, red vane"},
              {"name": "grey, black vane", "body": "#6a6660", "back": "#4a4844", "neck": "#6a6660", "head": "#6e6a64", "face": "#706c66", "mem": "#3a3836",
               "arm": "#5a5650", "limb": "#5a5650", "vane": "#1e1c1a", "vaneTip": "#c8c0b0", "beak": "#d0b070"},
              {"name": "rufous, yellow beak", "body": "#8a5a36", "back": "#5e3a22", "neck": "#8a5a36", "head": "#8a5c3a", "face": "#8a5e3c", "mem": "#5a3422",
               "arm": "#704a30", "limb": "#704a30", "vane": "#c89a30", "vaneTip": "#3a2414", "beak": "#e0b840", "jaw": "#d0a830"}]
scale_def(d, S)
d["_about"] = ("RHAMPHORHYNCHUS MUENSTERI (2026-12-21, code/tools/creaturegen/rework/extinct2/rhamphorhynchus.py) -- EXTINCT: a long-tailed "
               "('rhamphorhynchoid') pterosaur of the Late Jurassic of Bavaria (Tithonian, ~150 million years ago; the Solnhofen limestone). "
               "~1.5 m across the wings. Built on the pteranodon, scaled 0.25: NO CREST; the head 0.55x as long and slimmer, its long jaws "
               "set with big NEEDLE TEETH slanting forward and interlocking (`horn`s), the tips bare and pointed; the LONG STIFF TAIL "
               "(~0.6 m, a thin tube on a tail bone of its own that keeps its line in flight) ending in an upright DIAMOND VANE (two `fin` "
               "sheets, up and down); the wing membranes, furred body and folded walking pose of the pteranodon. Brown with a red vane; grey "
               "with a black vane; rufous with a yellow beak. Region: none (extinct; Europe). Written whole by its script; nothing patches it after.")
save("dinosaurs/rhamphorhynchus", d)
index("creatures/dinosaurs/rhamphorhynchus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/rhamphorhynchus"])
tris("creatures/dinosaurs/rhamphorhynchus")
if "--shot" in sys.argv: shot("creatures/dinosaurs/rhamphorhynchus", "rhamphorhynchus", sys.argv[sys.argv.index("--shot") + 1], head=(0.5 * S, 0.98 * S, 0.22))
