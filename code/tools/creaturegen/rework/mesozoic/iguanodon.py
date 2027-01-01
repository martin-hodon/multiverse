# IGUANODON BERNISSARTENSIS (2026-12-21, rework/mesozoic/iguanodon.py) -- the bulky ornithopod of the Early Cretaceous
# of Europe (Bernissart, Belgium): ~10 m, a heavy deep body, walking on all fours or rising on its hind legs, a long
# horse-like head ending in a toothless beak, and the famous conical THUMB SPIKE on each hand. Built on the
# parasaurolophus (dozen/dlib.py load): its crest dropped, its face drawn out, its body made bulkier, the thumb spikes
# added (`horn`s on the hands), scaled 1.2. Writes assets/creatures/dinosaurs/iguanodon.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.2
d = load("dinosaurs/parasaurolophus")
d["name"] = "iguanodon"
# ---- 1. the head: no crest; a long, deep, horse-like face, a broad toothless beak
drop(d, r"^(crest|crestTop)$")
grow(d, "skull", 1.05, 1.1, 1.05); move(d, "skull", 0, 0.02, 0)
grow(d, "face", 1.25, 1.2, 1.05); move(d, "face", 0.1, -0.02, 0)
move(d, "bill", 0.2, -0.04, 0); grow(d, "bill", 1.2, 1.2, 0.95)
grow(d, "jaw", 1.25, 1.1, 1.0); move(d, "jaw", 0.08, -0.02, 0)
move(d, "nostril", 0.16, 0.0, 0); grow(d, "nostril", 1.4, 1.3, 1.2)
d["sculpt"]["shape"].append({"id": "snoutRidge", "type": "ell", "c": [2.95, 3.26, 0], "r": [0.32, 0.1, 0.11], "rot": [0, 0, -16], "k": 0.05, "color": "@head", "bone": "head"})
# (a thicker neck, a bigger head on it)
for i, f in (("neck", 1.35), ("throat", 1.4)):
    q = shape(d, i); q["pts"] = [p[:3] + [p[3] * f] for p in q["pts"]]
HC = [2.6, 3.3]
for q in [q for q in shapes(d) if q.get("bone") == "head"]:
    if "c" in q: q["c"] = [HC[0] + (q["c"][0] - HC[0]) * 1.15, HC[1] + (q["c"][1] - HC[1]) * 1.15, q["c"][2] * 1.15]
    if isinstance(q.get("r"), list): q["r"] = [v * 1.15 for v in q["r"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [HC[0] + (e[k][0] - HC[0]) * 1.15, HC[1] + (e[k][1] - HC[1]) * 1.15, e[k][2] * 1.15]
e["r"] *= 1.1
d["sculpt"]["shape"].append({"id": "mouth", "type": "box", "c": [3.0, 3.08, 0.12], "r": [0.36, 0.012, 0.04], "rot": [0, 0, -14], "k": 0.01, "round": 0.008,
                             "color": "@mouth", "op": "sub", "mirror": True, "bone": "head"})
# (round 2) a BIG LONG HORSE-LIKE HEAD: the head's shapes 1.15x more about the skull and the face, bill, jaw and snout
# drawn out 1.2x forward of it, the face deeper; then a SHORT THICK NECK: the head pulled back and down along the neck
# (by D), the neck's tubes ending there and thicker
K = shape(d, "skull")["c"][:2]
LONG = r"^(face|bill|jaw|snoutRidge|nostril|mouth)$"
def hs(p, fx): return [K[0] + (p[0] - K[0]) * 1.15 * fx, K[1] + (p[1] - K[1]) * 1.15, p[2] * 1.1]
for q in [q for q in shapes(d) if q.get("bone") == "head"]:
    fx = 1.2 if re.search(LONG, q["id"]) else 1.0
    if "c" in q: q["c"] = hs(q["c"], fx)
    if isinstance(q.get("r"), list): q["r"] = [q["r"][0] * 1.15 * fx, q["r"][1] * 1.15, q["r"][2] * 1.1]
grow(d, "face", 1.0, 1.5, 1.1); grow(d, "jaw", 1.0, 1.35, 1.05); grow(d, "bill", 0.85, 1.25, 1.0)
grow(d, "snoutRidge", 1.0, 1.4, 1.1); move(d, "snoutRidge", 0.0, 0.05, 0); move(d, "face", 0.0, 0.03, 0)   # (a deep face, the nose line convex: horse-like)
for k in ("at", "from"): e[k] = hs(e[k], 1.0)
D = [-0.5, -0.22]
for q in [q for q in shapes(d) if q.get("bone") == "head"]:
    if "c" in q: q["c"] = [q["c"][0] + D[0], q["c"][1] + D[1], q["c"][2]]
for k in ("at", "from"): e[k] = [e[k][0] + D[0], e[k][1] + D[1], e[k][2]]
d["head"][0] += D[0]; d["head"][1] += D[1]
d["eyes"][0] = e["at"][0]; d["eyes"][1] = e["at"][1]
d["neck"][3] += D[0]; d["neck"][4] += D[1]; d["neck"][6] *= 1.25; d["neck"][7] *= 1.3
for i, f, g in (("neck", 1.0, 1.2), ("throat", 0.9, 1.2)):
    q = shape(d, i); a0, a1 = q["pts"][0], q["pts"][-1]
    q["pts"] = [[p[0] + D[0] * f * (p[0] - a0[0]) / ((a1[0] - a0[0]) or 1), p[1] + D[1] * f * (p[0] - a0[0]) / ((a1[0] - a0[0]) or 1), p[2], p[3] * g] for p in q["pts"]]
# ---- 2. a bulkier, deeper body, thicker arms (it walked on them too)
for i, f in (("torso", (1.05, 1.32, 1.35)), ("chest", (1.12, 1.25, 1.3)), ("belly", (1.12, 1.6, 1.4)), ("hips", (1.1, 1.25, 1.3)), ("tailDeep", (1.0, 1.2, 1.25)),
             ("sacral", (1.0, 1.4, 1.6)), ("spine", (0.9, 1.0, 1.3))):
    grow(d, i, *f)
move(d, "belly", 0, -0.18, 0); move(d, "sacral", 0, 0.16, 0); move(d, "hips", 0, 0.14, 0); move(d, "chest", 0.0, -0.06, 0); move(d, "spine", -0.25, 0.0, 0)   # (the hips the highest point)
for i, f in (("tail", 1.3), ("tailTop", 1.25), ("tailBelly", 1.3)):
    q = shape(d, i); q["pts"] = [p[:3] + [p[3] * f] for p in q["pts"]]
for i, f in (("humerus", 1.75), ("forearm", 1.9), ("hand", 1.7), ("scapula", 1.25)):
    q = shape(d, i)
    if "ra" in q: q["ra"] *= f; q["rb"] *= f
    else: q["r"] = [v * f for v in q["r"]]
# (heavy hind legs to carry it)
grow(d, "thigh", 1.25, 1.05, 1.35); grow(d, "knee", 1.3, 1.2, 1.3); grow(d, "calf", 1.35, 1.1, 1.35)
for i, f in (("shin", 1.35), ("metatarsus", 1.3)):
    q = shape(d, i); q["ra"] *= f; q["rb"] *= f
# ---- 3. the THUMB SPIKE: a cone on each hand, pointing up, forward and in
h = shape(d, "hand")["c"]
base = [h[0] + 0.1, h[1] + 0.12, h[2] + 0.0]; tipv = [0.24, 0.24, 0.04]   # (forward and up off the wrist: it shows from the side)
L = math.sqrt(sum(v * v for v in tipv))
d["sculpt"]["shape"].append({"id": "thumbSpike", "type": "horn", "bone": "footFL", "mirror": True, "color": "@spike", "tip": "@spikeTip", "tipAt": 0.4,
                             "pts": [[round(base[k] + tipv[k] * t, 4) for k in range(3)] + [round(0.085 * (1 - t) ** 0.9, 4) if t < 1 else 0.0] for t in (0, 0.25, 0.5, 0.75, 1.0)],
                             "aspect": 1.0, "fair": {"r": 0.015, "skin": 0.3}})
# ---- 4. colours, coats, size
recolor(d, body="#6e6a52", front="#6e6a52", neck="#6e6a52", head="#706b52", leg="#5c5844", tail="#6e6a52", back="#4e4b38", belly="#bcb090",
        mouth="#2e241c", bill="#8a7e64", spike="#d8ccaa", spikeTip="#4a4234", crest=None, crestTop=None)
d["coats"] = [{"name": "olive-grey"}, {"name": "olive-grey"},
              {"name": "brown, banded back", "body": "#7a6248", "front": "#7a6248", "neck": "#7a6248", "head": "#7a644a", "leg": "#64503a", "tail": "#7a6248", "back": "#4a3a2a", "belly": "#c8b494"},
              {"name": "grey-green", "body": "#5c6656", "front": "#5c6656", "neck": "#5c6656", "head": "#5e6858", "leg": "#4c5446", "tail": "#5c6656", "back": "#3e463a", "belly": "#b4b8a0"}]
d["young"]["name"] = "iguanodon juvenile"
scale_def(d, S)
d["_about"] = ("IGUANODON BERNISSARTENSIS (2026-12-21, code/tools/creaturegen/rework/mesozoic/iguanodon.py) -- EXTINCT: a large iguanodontian ornithopod of "
               "the Early Cretaceous of Europe (Barremian-Aptian, ~126-122 million years ago; the herd of Bernissart, Belgium). ~10 m, ~3.5 t. "
               "Built on the parasaurolophus (scaled 1.2): the crest dropped, a big long deep horse-like head with a toothless beak on a short "
               "thick neck, a heavy deep body (the hips its highest point) and stout forelimbs (it walked on all fours and could rise on its hind legs), and the conical THUMB SPIKE on each hand (a `horn`). "
               "Olive-grey, pale below; brown banded and grey-green coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/iguanodon", d)
index("creatures/dinosaurs/iguanodon", "creatures/dinosaurs/")
check(["creatures/dinosaurs/iguanodon"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/iguanodon", "iguanodon", sys.argv[sys.argv.index("--shot") + 1], head=((2.85 + D[0]) * S, (3.25 + D[1]) * S, 1.7))
