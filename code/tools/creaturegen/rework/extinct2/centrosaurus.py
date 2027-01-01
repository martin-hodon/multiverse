# CENTROSAURUS APERTUS (2026-12-21, rework/extinct2/centrosaurus.py) -- the "pointed lizard", the namesake centrosaurine
# ceratopsian of the Late Cretaceous of Alberta (Dinosaur Park Formation; bonebeds of thousands): ~5.5 m, ~2.3 t. A
# LONG NOSE HORN curving a little forward, small brow knobs, a short frill with two big windows whose top carries ONE
# PAIR OF BIG HOOKS curling forward and DOWN over the frill and ONE PAIR OF SMALL HORNLETS pointing UP and back (the
# notes: "long nose horn, frill with hornlets (1 pair upward, 1 pair downward)"), small points round the rest of the
# rim. Built on the styracosaurus (dozen/dlib.py load) -- its close cousin, the same body and frill -- its six long
# frill spikes cut to small points and the two middle pairs made the hooks and hornlets. Writes
# assets/creatures/dinosaurs/centrosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

d = load("dinosaurs/styracosaurus")
d["name"] = "centrosaurus"
# the frill's own directions in the side plane: O outward along the frill (up and back), N its front face's normal
O = (-0.86, 0.51); N = (0.51, 0.86)
def curve(B, steps, r0, z1=0.0):
    """horn points from base B: steps = [(a along O, b along N)], radii tapering r0 -> 0, z drifting to z1"""
    n = len(steps); out = [[B[0], B[1], B[2], r0]]
    for j, (a, b) in enumerate(steps):
        t = (j + 1) / n
        out.append([round(B[0] + O[0] * a + N[0] * b, 4), round(B[1] + O[1] * a + N[1] * b, 4), round(B[2] + z1 * t, 4), round(r0 * (1 - t) ** 0.9, 4)])
    return out
# ---- 1. the DOWNWARD pair: big hooks from the frill's top, curling forward and down over the frill (P1)
q = shape(d, "hookP1"); B = q["pts"][0][:3]
q["pts"] = curve(B, [(0.1, 0.0), (0.19, 0.07), (0.23, 0.17), (0.2, 0.26), (0.12, 0.31), (0.05, 0.3)], 0.07, z1=-0.05)
q["color"] = "@horn"
# ---- 2. the UPWARD pair: short straight hornlets beside them, pointing up and back (P2)
q = shape(d, "hookP2"); B = q["pts"][0][:3]
q["pts"] = curve(B, [(0.08, -0.02), (0.16, -0.04), (0.24, -0.05), (0.3, -0.05)], 0.055, z1=-0.14)
q["color"] = "@horn"; q["tipAt"] = 0.12
# ---- 3. the styracosaurus's long spikes cut to small points round the rim (their bosses smaller)
for i in ("spikeP3", "spikeP4", "spikeP5", "spikeP6"):
    q = shape(d, i); P = q["pts"]; b0 = P[0]
    f = 0.16 if i != "spikeP3" else 0.3
    q["pts"] = [[round(b0[k] + (p[k] - b0[k]) * f, 4) for k in range(3)] + [round(p[3] * 0.8, 4)] for p in P]
    del q["pts"][1:3]     # (the stem's doubled base points: short horns need no stem)
for i in ("spikeBoss4", "spikeBoss5", "spikeBoss6"): grow(d, i, 0.6)
for x in d["extras"]:     # (the plain build's spikes too: short points)
    if x.get("id", "").startswith("spike"):
        x["to"] = [round(x["from"][k] + (x["to"][k] - x["from"][k]) * 0.25, 4) for k in range(3)]
# ---- 4. the NOSE HORN: a touch longer, curving forward at the tip
q = shape(d, "noseHorn"); P = q["pts"]; b0 = P[0]; n = len(P)
q["pts"] = [[round(b0[0] + (p[0] - b0[0]) * 1.05 + 0.12 * ((j / (n - 1)) ** 2), 4), round(b0[1] + (p[1] - b0[1]) * 1.08, 4), p[2], p[3]] for j, p in enumerate(P)]
# ---- 5. colours, coats
recolor(d, body="#7a6a4c", front="#7e6c4e", neck="#7e6c4e", head="#826e50", back="#5a4c36", belly="#bca884", frill="#6a7a5a", frillIn="#a8b080",
        rim="#3e3424", horn="#d8ccae", hornBase="#5e4e38", frillWin="#3e4a34")
d["coats"] = [{"name": "tawny, green frill"},
              {"name": "grey-brown, red frill", "body": "#6a6258", "front": "#6e665a", "neck": "#6e665a", "head": "#72695c", "leg": "#5c564c", "tail": "#645e54",
               "back": "#4a453e", "belly": "#a89e8c", "frill": "#9a3a2a", "frillIn": "#d08a5a", "frillWin": "#5a2a1e"},
              {"name": "olive, blue frill", "body": "#6a6c44", "front": "#6e7046", "neck": "#6e7046", "head": "#727448", "leg": "#5c5e3c", "tail": "#64663e",
               "back": "#4c4e30", "belly": "#b0ac7c", "frill": "#3e5a74", "frillIn": "#8aa8b8", "frillWin": "#2a3a4a"},
              {"name": "dark, banded frill", "body": "#54473a", "front": "#584a3c", "neck": "#584a3c", "head": "#5c4e3e", "leg": "#4a3e32", "tail": "#504236",
               "back": "#3c3228", "belly": "#9c8a6c", "frill": "#c0902a", "frillIn": "#e8c070", "frillWin": "#6a4a1e"}]
d["_about"] = ("CENTROSAURUS APERTUS (2026-12-21, code/tools/creaturegen/rework/extinct2/centrosaurus.py) -- EXTINCT: a centrosaurine ceratopsian "
               "of the Late Cretaceous of North America (Campanian, ~76.5-75.5 million years ago; the Dinosaur Park Formation, Alberta, its "
               "bonebeds holding herds of thousands). ~5.5 m. Built on the styracosaurus (its close cousin, the same body and short windowed "
               "frill): a LONG NOSE HORN curving a little forward at the tip, small brow knobs; on the frill's top ONE PAIR OF BIG HOOKS curling "
               "forward and DOWN over the frill and ONE PAIR OF SMALL HORNLETS pointing UP and back, the styracosaurus's long spikes cut to small "
               "points round the rest of the rim; a parrot beak. Tawny with a green frill; grey-brown with a red frill, olive with a blue one, "
               "dark with a gold one. (Pachyrhinosaurus -- a flat nose boss -- and Kosmoceratops -- long eye horns, a frill fringed with "
               "forward-curled hornlets -- are its kin, not built.) Region: none (extinct; North America). Written whole by its script; nothing "
               "patches it after.")
save("dinosaurs/centrosaurus", d)
index("creatures/dinosaurs/centrosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/centrosaurus"])
tris("creatures/dinosaurs/centrosaurus")
if "--shot" in sys.argv: shot("creatures/dinosaurs/centrosaurus", "centrosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(1.6, 1.5, 1.2))
