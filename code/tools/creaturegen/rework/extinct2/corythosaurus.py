# CORYTHOSAURUS CASUARIUS (2026-12-21, rework/extinct2/corythosaurus.py) -- the "helmet lizard", a lambeosaurine
# hadrosaur of the Late Cretaceous of Alberta (Dinosaur Park Formation): ~9 m, a duck-billed plant-eater like the
# parasaurolophus but crowned with a tall, thin, rounded HELMET CREST (a hollow casque like a cassowary's) rising from
# above the beak over the eyes, high at its middle; a narrow beak, a deep tail, walking on two legs or four. Built on
# the parasaurolophus (dozen/dlib.py load): the backward tube crest dropped, the helmet built as a thin flattened plate
# (an `ell` narrow from side to side, half sunk into the skull) with a coloured rim; scaled 0.95. Writes
# assets/creatures/dinosaurs/corythosaurus.json whole.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *

S = 0.95
d = load("dinosaurs/parasaurolophus")
d["name"] = "corythosaurus"
drop(d, r"^(crest|crestTop)$")
# ---- 1. the HELMET: a semicircular plate over the skull, from the top of the snout back to behind the eyes
sc = {"pat": "scales", "frame": {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.45}}
d["sculpt"]["shape"] += [
    {"id": "helmet", "type": "ell", "bone": "head", "c": [2.7, 3.58, 0], "r": [0.29, 0.25, 0.042], "rot": [0, 0, -6], "k": 0.035, "color": "@crest", **sc},
    {"id": "helmetFoot", "type": "ell", "bone": "head", "c": [2.74, 3.44, 0], "r": [0.3, 0.1, 0.075], "rot": [0, 0, -12], "k": 0.04, "color": "@crest", **sc},
    # (the rim: the plate's top band painted in a second colour -- a big paint, then the middle back in the crest's)
    {"id": "helmetRim", "type": "ell", "op": "paint", "bone": "head", "c": [2.7, 3.66, 0], "r": [0.32, 0.2, 0.12], "rot": [0, 0, -6], "k": 0.01, "kc": 0.02, "color": "@crestTop"},
    {"id": "helmetMid", "type": "ell", "op": "paint", "bone": "head", "c": [2.7, 3.6, 0], "r": [0.23, 0.18, 0.12], "rot": [0, 0, -6], "k": 0.01, "kc": 0.02, "color": "@crest"},
]
# ---- 2. a narrower, shorter beak, the face a touch deeper
grow(d, "bill", 0.9, 1.0, 0.8); move(d, "bill", -0.03, 0.0, 0)
grow(d, "face", 0.95, 1.1, 0.95)
# ---- 3. scale, colours, coats
scale_def(d, S)
recolor(d, body="#6a6248", front="#6e6a4a", neck="#6e6a4a", head="#6c6448", muzzle="#b0a684", leg="#5a5440", tail="#6e6a4a", back="#4c4632",
        belly="#c4b892", crest="#3e5a6a", crestTop="#c8a03a")
d["coats"] = [{"name": "olive, blue helmet"}, {"name": "olive, blue helmet"},
              {"name": "tan, red helmet", "body": "#7b7257", "front": "#898057", "neck": "#898057", "head": "#7f7458", "muzzle": "#bab29c", "leg": "#69614b",
               "tail": "#898057", "back": "#615a43", "belly": "#c4b69b", "crest": "#a8402c", "crestTop": "#e0c070"},
              {"name": "grey-green, striped helmet", "body": "#56604a", "front": "#56604a", "neck": "#56604a", "head": "#58624a", "muzzle": "#a0a88a",
               "leg": "#4a5240", "tail": "#56604a", "back": "#3a4230", "belly": "#b4bc98", "crest": "#d0b048", "crestTop": "#3a2a1e"}]
d["young"]["name"] = "corythosaurus juvenile"
d["_about"] = ("CORYTHOSAURUS CASUARIUS (2026-12-21, code/tools/creaturegen/rework/extinct2/corythosaurus.py) -- EXTINCT: a lambeosaurine hadrosaur "
               "(duck-billed dinosaur) of the Late Cretaceous of North America (Campanian, ~77-75 million years ago; the Dinosaur Park Formation, "
               "Alberta). ~9 m. Built on the parasaurolophus, scaled 0.95: its backward tube crest swapped for the tall rounded HELMET CREST -- "
               "a thin plate (an `ell` narrow from side to side, sunk into the skull) rising from above the beak over the eyes like a "
               "cassowary's casque, its rim banded in a second colour -- the beak narrower. Olive with a slate-blue, gold-rimmed helmet; tan with "
               "a red helmet; grey-green with a striped helmet. Region: none (extinct; North America). Written whole by its script; nothing "
               "patches it after.")
save("dinosaurs/corythosaurus", d)
index("creatures/dinosaurs/corythosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/corythosaurus"])
tris("creatures/dinosaurs/corythosaurus")
if "--shot" in sys.argv: shot("creatures/dinosaurs/corythosaurus", "corythosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(2.7 * S, 3.35 * S, 1.2))
