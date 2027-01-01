# GIGANOTOSAURUS CAROLINII (2026-12-21, rework/extinct2/giganotosaurus.py) -- the carcharodontosaurid of the Late
# Cretaceous of Patagonia (Candeleros Formation, Neuquen): ~12.5 m, one of the largest meat-eaters, "bigger than
# T. rex" in length. A LONG, fairly LOW, narrow skull (~1.6 m) with blade-like serrated teeth, a squared deep chin,
# rough (rugose) ridges along the nasals and a thick brow boss over each eye; a deep chest, a long tail, three-fingered
# arms, long legs. Built on the allosaurus (dozen/dlib.py load) -- its carnosaur cousin -- scaled 1.5, the head drawn
# out longer than the body's scale and given the brow bosses and rugose nasals. Writes
# assets/creatures/dinosaurs/giganotosaurus.json whole.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *

S = 1.5
d = load("dinosaurs/allosaurus")
d["name"] = "giganotosaurus"
d["extras"] = [e for e in d["extras"] if e.get("id") not in ("snout", "jaw", "brow")]
# ---- 1. the HEAD: 1.22x longer and 1.1x deeper about the skull's back (on top of the body's 1.5): ~1.6 m
C = [2.62, 2.9]
head_scale(d, C, 1.38, fx=1.42)
d["eyes"] = d["sculpt"]["eyes"]["at"][:3] + [d["eyes"][3] * 1.3]
# (a deep, squared chin and a deeper snout tip; the lacrimal horns low, the rugose nasal ridge thicker)
grow(d, "jaw", 1.0, 1.35, 1.0); move(d, "jaw", 0, -0.012, 0)
grow(d, "snout", 1.0, 1.12, 1.02); grow(d, "muzzle", 1.1, 1.25, 1.05); move(d, "muzzle", 0.02, 0.0, 0)
grow(d, "nasalRidge", 1.35)
lac = shape(d, "lacrimal")
lac["c"][1] -= 0.09; lac["r"] *= 1.3                    # (a low rough brow ridge, not the allosaurus's horn)
for q in [q for q in shapes(d) if q.get("type") == "horn" and q["id"].startswith("tooth")]:
    t0 = q["pts"][0]; q["pts"] = [[t0[0] + (p[0] - t0[0]) * 1.35, t0[1] + (p[1] - t0[1]) * 1.35, p[2], p[3] * 1.25] for p in q["pts"]]   # (bigger blade teeth)
bx, by = shape(d, "cranium")["c"][:2]
ex, ey, ez = d["sculpt"]["eyes"]["at"]
d["sculpt"]["shape"].append(r4({"id": "browBoss", "type": "ell", "bone": "head", "c": [ex + 0.01, ey + 0.07, ez - 0.015], "r": [0.1, 0.045, 0.055], "rot": [0, 0, -6],
                                "k": 0.03, "color": "@brow", "pat": "scales", "mirror": True}))
d["sculpt"]["shape"].append(r4({"id": "chin", "type": "ell", "bone": "head", "c": [3.48, 2.765, 0], "r": [0.08, 0.06, 0.07], "k": 0.03, "color": "@lip", "pat": "scales"}))
# rugose knobs along the nasal ridge (low bumps, both sides)
nr = shape(d, "nasalRidge")["pts"]
for i in range(4):
    t = (i + 0.5) / 4; a, b = nr[0], nr[-1]
    p = [a[k] + (b[k] - a[k]) * t for k in range(3)]
    d["sculpt"]["shape"].append(r4({"id": f"rugose{i}", "type": "ell", "bone": "head", "c": [p[0], p[1] + 0.018, p[2]], "r": [0.045, 0.022, 0.03],
                                    "k": 0.015, "color": "@ridge", "mirror": True}))
# (a SHORTER neck: the head pulled back and down along it, the neck's tubes ending there)
D = [-0.3, -0.12]
for q in [q for q in shapes(d) if q.get("bone") == "head"]:
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = [q[k][0] + D[0], q[k][1] + D[1]] + q[k][2:]
    if "pts" in q: q["pts"] = [[p[0] + D[0], p[1] + D[1]] + p[2:] for p in q["pts"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + D[0], e[k][1] + D[1], e[k][2]]
d["head"][0] += D[0]; d["head"][1] += D[1]; d["eyes"][0] += D[0]; d["eyes"][1] += D[1]
d["neck"][3] += D[0]; d["neck"][4] += D[1]
for i in ("neck", "nape", "throat"):
    q = shape(d, i); a0, a1 = q["pts"][0], q["pts"][-1]; L_ = (a1[0] - a0[0]) or 1
    q["pts"] = [[p[0] + D[0] * (p[0] - a0[0]) / L_, p[1] + D[1] * (p[0] - a0[0]) / L_, p[2], p[3]] for p in q["pts"]]
# ---- 2. a deeper chest and belly (the heavy carcharodontosaur trunk)
for i, f in (("torso", (1.0, 1.2, 1.15)), ("ribs", (1.04, 1.25, 1.18)), ("chest", (1.05, 1.22, 1.15)), ("belly", (1.0, 1.3, 1.15)), ("breast", (1.0, 1.2, 1.1)),
             ("hips", (1.05, 1.15, 1.15)), ("tailRoot", (1.0, 1.15, 1.15))):
    grow(d, i, *f)
move(d, "belly", 0, -0.1, 0); move(d, "breast", 0, -0.06, 0)
# (a thick, muscular neck to carry the big head)
for i, f in (("neck", 1.3), ("nape", 1.35), ("throat", 1.35)):
    q = shape(d, i); q["pts"] = [p[:3] + [p[3] * f] for p in q["pts"]]
# ---- 3. scale, colours, coats
scale_def(d, S)
d["mount"] = {"h": round(d["rear"][1] + 1.0, 2), "speed": 1.7}
recolor(d, body="#6c6658", front="#6c6658", neck="#6c6658", head="#5e584a", muzzle="#6c6658", leg="#60594b", foot="#3a352c", tail="#6c6658",
        back="#3e3a32", flank="#80796a", belly="#c8bea4", lip="#746c5a", brow="#4a443a", horn="#4a443a", ridge="#504838", eye="#d0a23a")
d["coats"] = [{"name": "grey-brown, dark back"}, {"name": "grey-brown, dark back"},
              {"name": "rust, banded", "body": "#86604a", "front": "#86604a", "neck": "#86604a", "head": "#76543e", "muzzle": "#86604a", "leg": "#74563f",
               "tail": "#86604a", "back": "#4e3426", "flank": "#986e52", "belly": "#d8c2a0", "lip": "#8a6650", "brow": "#5a3e2e", "ridge": "#5a3e2e"},
              {"name": "dusty olive", "body": "#6a6a4a", "front": "#6a6a4a", "neck": "#6a6a4a", "head": "#5e5e40", "muzzle": "#6a6a4a", "leg": "#5c5c40",
               "tail": "#6a6a4a", "back": "#3e3e2a", "flank": "#7c7c58", "belly": "#c4c09a", "lip": "#707052", "brow": "#48482e", "ridge": "#48482e"}]
d["_about"] = ("GIGANOTOSAURUS CAROLINII (2026-12-21, code/tools/creaturegen/rework/extinct2/giganotosaurus.py) -- EXTINCT: a carcharodontosaurid "
               "theropod of the Late Cretaceous of Patagonia (Cenomanian, ~99-97 million years ago; the Candeleros Formation, Neuquen, "
               "Argentina). ~12.5 m, one of the largest land carnivores, longer than T. rex. Built on the allosaurus (its carnosaur cousin), "
               "scaled 1.5, the head drawn out 1.24x longer and 1.1x deeper again: a LONG LOW narrow ~1.6 m skull with blade teeth, a "
               "squared deep chin, rugose knobs along the nasal ridges and a thick brow boss over each eye; a deeper chest and belly; "
               "three-fingered arms, long legs, a long level tail. Grey-brown with a dark back; rust-banded and dusty-olive coats. "
               "Region: none (extinct; South America). Written whole by its script; nothing patches it after.")
save("dinosaurs/giganotosaurus", d)
index("creatures/dinosaurs/giganotosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/giganotosaurus"])
tris("creatures/dinosaurs/giganotosaurus")
H = d["head"]
if "--shot" in sys.argv: shot("creatures/dinosaurs/giganotosaurus", "giganotosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(H[0] + 0.5 * S, H[1], 1.8))
