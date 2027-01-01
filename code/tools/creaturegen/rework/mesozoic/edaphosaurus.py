# EDAPHOSAURUS POGONIAS (2026-12-21, rework/mesozoic/edaphosaurus.py) -- the plant-eating sail-backed SYNAPSID of the
# early Permian (not a dinosaur: on the line to the mammals), ~3 m: a broad deep barrel of a gut, a SMALL short head
# with blunt crushing jaws (no fangs), and the sail whose spines carry rows of short CROSS-BARS (lateral tubercles) like
# the yards of a mast. Built on the dimetrodon (code/tools/creaturegen/prehistoric/dimetrodon.py's asset, dozen/dlib.py
# load): its sail sheet and spines kept, cross-bars added on the spines (a `brush` of short horns), the head made small
# (0.6x) and its fangs dropped, the trunk made a wider barrel. Writes assets/creatures/dinosaurs/edaphosaurus.json whole.
import sys, os, math, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

d = load("dinosaurs/dimetrodon")
d["name"] = "edaphosaurus"
# ---- 1. the head small and short: every head shape 0.6x about the neck joint; no fangs, no tusk
drop(d, r"^(incisor\d|fang\d|cheek\d|tusk)$")
HJ = [0.8, 0.48]; F = 0.6
def hs(p): return [HJ[0] + (p[0] - HJ[0]) * F, HJ[1] + (p[1] - HJ[1]) * F, p[2] * F]
for q in [q for q in shapes(d) if q.get("bone") == "head"]:
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = hs(q[k])
    if isinstance(q.get("r"), list): q["r"] = [v * F for v in q["r"]]
    elif isinstance(q.get("r"), (int, float)): q["r"] *= F
for i in ("neckH", "throat"):        # (the neck's head-end shapes: back to near their old size, so the neck stays thick)
    grow(d, i, 1.35)
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = hs(e[k])
e["r"] *= 0.8
# (a blunter, shorter snout: the muzzle drawn back toward the cranium, the jaw deeper)
move(d, "muzzle", -0.03, 0.0, 0); move(d, "snout", -0.02, 0, 0); grow(d, "snout", 0.85, 1.1, 1.15); grow(d, "jaw", 0.9, 1.3, 1.15)
# ---- 2. a broad deep barrel of a gut
for i, f in (("trunk", (1.05, 1.15, 1.3)), ("belly", (1.05, 1.35, 1.35)), ("chest", (1.0, 1.08, 1.2)), ("hips", (1.0, 1.05, 1.2))):
    grow(d, i, *f)
move(d, "belly", 0, -0.02, 0)
# ---- 3. the CROSS-BARS: on every spine, short horizontal knobs out to both sides at even heights up its length
bars = []
for st in [q["pts"] for q in shapes(d) if re.match(r"^spine\d+$", q["id"])]:   # (dlib.load gives the spine brush back as horns spine0..)
    base, tip = st[1], st[-1]
    H = tip[1] - base[1]
    if H < 0.12: continue
    nb = max(2, int(H / 0.085))
    for k in range(nb):
        t = 0.2 + 0.68 * k / max(1, nb - 1)
        p = [base[j] + (tip[j] - base[j]) * t for j in range(3)]
        L = 0.03 * (1.15 - 0.5 * t)
        for sg in (1, -1):
            bars.append([[round(p[0], 4), round(p[1], 4), 0.0, 0.0062], [round(p[0], 4), round(p[1] + 0.002, 4), round(sg * L * 0.6, 4), 0.005],
                         [round(p[0], 4), round(p[1] + 0.004, 4), round(sg * L, 4), 0.0]])
d["sculpt"]["shape"].append({"id": "crossbars", "type": "brush", "kind": "horn", "bone": "body", "color": "@spine", "tip": "@spineTip", "tipAt": 0.5,
                             "strand": True, "n": 2, "sides": 5, "far": True, "strands": bars})
# (the bars are sharp.js STRANDS -- 2 segments past the root span, 5 round: ~25 triangles each, where a horn's rings
#  bunched at its root made ~210; 248 bars were 52k of its 83k near triangles. 2026-12-21, the triangle budget)
import dlib; dlib.bundle(d, r"^spine\d+$")
# ---- 4. colours, coats (a duller, greener plant-eater; the sail barred)
d["colors"].update({"back": "#55603e", "head": "#56603e", "limb": "#4e5838", "jaw": "#8a8a62", "belly": "#b4ae84", "stripe": "#2e3420",
                    "sail": "#5e5a3c", "sailMid": "#a89a5a", "sailRim": "#2a2a1c", "spine": "#a8986a", "spineTip": "#d8c89a"})
d["coats"] = [{"name": "green, pale sail"},
              {"name": "brown, rust sail", "colors": {"back": "#6a5640", "head": "#6a5640", "limb": "#5e4c38", "jaw": "#9a8462", "belly": "#c4b08a", "stripe": "#3a2a1c",
                                                     "sail": "#6a3e26", "sailMid": "#c07040", "sailRim": "#2a1810", "spine": "#a8845a", "spineTip": "#dcb888"}},
              {"name": "grey, barred", "colors": {"back": "#5a5c58", "head": "#5a5c58", "limb": "#4e504c", "jaw": "#8c8c84", "belly": "#bcbab0", "stripe": "#2a2c28",
                                                 "sail": "#4e5054", "sailMid": "#9a9a8a", "sailRim": "#22242a", "spine": "#9a968a", "spineTip": "#cac6b6"}}]
d["variants"] = {c["name"]: {"colors": c.get("colors", {})} for c in d["coats"]}
d["_about"] = ("EDAPHOSAURUS POGONIAS (2026-12-21, code/tools/creaturegen/rework/mesozoic/edaphosaurus.py) -- EXTINCT: an edaphosaurid SYNAPSID (not a "
               "dinosaur: on the line to the mammals) of the late Carboniferous to early Permian of North America and Europe (~303-280 million "
               "years ago), one of the first large plant-eating land animals. ~3 m, sprawling. Built on the dimetrodon (its sail sheet over the "
               "neural spines kept): every spine carries short CROSS-BARS out to both sides (the lateral tubercles; a `brush` of small horns); "
               "a SMALL short head (0.6x) with blunt crushing jaws and no fangs; a broad deep barrel of a gut. Green with a pale sail; brown "
               "rust-sailed and grey barred coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/edaphosaurus", d)
index("creatures/dinosaurs/edaphosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/edaphosaurus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/edaphosaurus", "edaphosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(0.92, 0.52, 0.55))
