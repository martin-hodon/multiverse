# AMBULOCETUS NATANS (2026-12-21, rework/extinct2/ambulocetus.py) -- the "walking-swimming whale" of the Eocene of
# Pakistan (the Kuldana Formation, ~49-48 million years ago): ~3 m with its tail, ~140 kg -- a whale's ancestor still on
# four legs, an ambush hunter in shallow brackish water like a crocodile (the notes: "crocodile-like, semi-aquatic, long
# snout"). A LONG NARROW CROCODILE-LIKE SNOUT with conical teeth, the EYES SET HIGH on top of the head (to peer out of
# the water), small ears; a long low furred body; short legs, the HIND FEET HUGE and webbed (its paddles); a long thick
# muscular tail (no flukes yet). Built on the otter (dozen/dlib.py load) -- a long low swimmer of the right build -- its
# head rebuilt with the long toothed snout and high eyes, the hind feet made big, the body and tail thickened; scaled
# 2.8. (Pakicetus, its wolf-like forerunner, is not built.) Writes assets/creatures/mammals/ambulocetus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

S = 2.8
d = load("mammals/otter")
d["name"] = "ambulocetus"
drop(d, r"^(muzzle|jaw|nose|whiskers|chinP)$")
# ---- 1. the HEAD: a long low narrow snout with teeth; the eyes high on the skull; small ears
grow(d, "cranium", 1.05, 1.35, 0.95); move(d, "cranium", 0, 0.002, 0)
grow(d, "cheek", 1.0, 1.2, 1.0); move(d, "cheek", 0, -0.004, 0)
hair = {"hair": 0.06}
HS = [
    {"id": "snout", "type": "tube", "bone": "head", "pts": [[0.268, 0.158, 0, 0.027], [0.325, 0.152, 0, 0.0195], [0.385, 0.146, 0, 0.0155], [0.435, 0.143, 0, 0.0145]], "k": 0.012, "color": "@body", **hair},
    {"id": "snoutTop", "type": "tube", "bone": "head", "pts": [[0.27, 0.172, 0, 0.012], [0.35, 0.159, 0, 0.008], [0.42, 0.153, 0, 0.007]], "k": 0.008, "color": "@back", **hair},
    {"id": "tip", "type": "ell", "bone": "head", "c": [0.445, 0.142, 0], "r": [0.02, 0.0135, 0.0165], "k": 0.008, "color": "@body", **hair},
    {"id": "lowJaw", "type": "tube", "bone": "head", "pts": [[0.235, 0.136, 0, 0.021], [0.33, 0.1305, 0, 0.0135], [0.44, 0.1295, 0, 0.0115]], "k": 0.01, "color": "@belly", **hair},
    {"id": "chin", "type": "ell", "bone": "head", "c": [0.445, 0.129, 0], "r": [0.015, 0.009, 0.0125], "k": 0.006, "color": "@belly", **hair},
    {"id": "mouth", "type": "box", "bone": "head", "c": [0.345, 0.1378, 0.0135], "r": [0.105, 0.0014, 0.006], "rot": [0, 0, -2], "k": 0.003, "color": "@mouth", "op": "sub", "round": 0.001, "mirror": True},
    {"id": "nostril", "type": "ell", "bone": "head", "c": [0.452, 0.1525, 0.006], "r": [0.006, 0.0025, 0.0035], "k": 0.002, "color": "@nose", "mirror": True},
    {"id": "browL", "type": "ell", "bone": "head", "c": [0.262, 0.1745, 0.024], "r": [0.022, 0.011, 0.014], "k": 0.008, "color": "@back", "mirror": True, **hair},
]
d["sculpt"]["shape"] += [r4(s) for s in HS]
up_line = lambda t: [0.292 + 0.15 * t, 0.1395 - 0.002 * t, 0.0135 - 0.002 * t]
lo_line = lambda t: [0.3 + 0.14 * t, 0.1365, 0.0118 - 0.002 * t]
d["sculpt"]["shape"] += cone_teeth("toothU", up_line, 7, 0.0068, 0.0019, down=True, big=(6,), lean=0.1, color="#e8e0cc") + \
                        cone_teeth("toothL", lo_line, 6, 0.006, 0.0017, down=False, big=(5,), lean=0.15, color="#e8e0cc")
d["sculpt"]["eyes"].update({"at": [0.266, 0.1795, 0.0235], "from": [0.258, 0.158, 0.0], "r": 0.0062})
d["eyes"] = [0.266, 0.1795, 0.0235, 0.0062]
d["muzzle"] = [0.28, 0.152, 0.0, 0.44, 0.14, 0.0, 0.03, 0.016]; d["nose"] = [0.452, 0.145, 0.0, 0.008]
q = shape(d, "ear"); R0 = q["root"][0]
for k in ("root", "edge"): q[k] = [[round(R0[i] + (p[i] - R0[i]) * 0.55, 4) for i in range(3)] + p[3:] for p in q[k]]
# ---- 2. a heavier, longer-bodied trunk; short legs; HUGE hind feet (webbed paddles)
for i, f in (("rump", (1.1, 1.15, 1.15)), ("loin", (1.1, 1.18, 1.18)), ("waist", (1.1, 1.18, 1.18)), ("chest", (1.05, 1.15, 1.15))):
    grow(d, i, *f)
grow(d, "foot", 2.1, 1.2, 1.7); move(d, "foot", 0.03, 0.0, 0.004)
grow(d, "paw", 1.3, 1.0, 1.25)
grow(d, "thigh", 1.15, 1.1, 1.15)
# ---- 3. the TAIL: 1.25x longer about its root (the rig's arc too), thicker -- a long muscular sculling tail
T = d["tail"]; T0 = [T["c"][0] + T["R"] * math.cos(T["a0"]), T["c"][1] + T["R"] * math.sin(T["a0"])]
TF = 1.25
T["c"] = [round(T0[0] + (T["c"][0] - T0[0]) * TF, 4), round(T0[1] + (T["c"][1] - T0[1]) * TF, 4)]; T["R"] = round(T["R"] * TF, 4)
T["r1"] = round(T["r1"] * 1.25, 4); T["r2"] = round(T["r2"] * 1.3, 4)
q = shape(d, "tail"); p0 = q["pts"][0]
q["pts"] = [[round(p0[0] + (p[0] - p0[0]) * TF, 4), round(p0[1] + (p[1] - p0[1]) * TF, 4), p[2], round(p[3] * 1.25, 4)] for p in q["pts"]]
# ---- 4. scale, colours, coats
scale_def(d, S)
d.pop("shy", None)
d["c"].update({"body": "#5a4a3a", "muzzle": "#5a4a3a", "ear": "#4a3a2c", "leg": "#4e3e30", "tail": "#4e3e30", "back": "#3a2e24", "belly": "#b8a68a",
               "paw": "#3a2e24", "nose": "#1a1410", "mouth": "#3a1e1a", "eye": "#2a1a0e"})
d["coats"] = [{"name": "dark brown, pale jaw"}, {"name": "dark brown, pale jaw"},
              {"name": "grey-olive, dappled", "body": "#5a5c4c", "muzzle": "#5a5c4c", "leg": "#4c4e40", "tail": "#4c4e40", "back": "#36382e", "belly": "#b0ae96"},
              {"name": "sandy, dark back", "body": "#7a6a50", "muzzle": "#7a6a50", "leg": "#6a5a44", "tail": "#6a5a44", "back": "#3e3428", "belly": "#d0c4a4"}]
d["_about"] = ("AMBULOCETUS NATANS (2026-12-21, code/tools/creaturegen/rework/extinct2/ambulocetus.py) -- EXTINCT: an early whale (Ambulocetidae) of "
               "the Eocene of Pakistan (Ypresian-Lutetian, ~49-48 million years ago; the Kuldana Formation, Punjab), the 'walking-swimming "
               "whale': still on four legs, an ambush hunter of shallow brackish water like a crocodile (Pakicetus, wolf-like, is its "
               "forerunner; the basilosaurus is where the line ends). ~3 m with the tail, ~140 kg. Built on the otter, scaled 2.8: a LONG "
               "NARROW CROCODILE-LIKE SNOUT with conical teeth (`horn`s) and nostrils at its tip; the EYES SET HIGH on the skull under "
               "raised brows; tiny ears; a heavy, long, low furred body; short legs with HUGE webbed hind feet (its paddles); a long, "
               "thick, muscular tail without flukes. Dark brown with a pale jaw; grey-olive and sandy coats. Region: none (extinct; South "
               "Asia). Written whole by its script; nothing patches it after.")
save("mammals/ambulocetus", d)
index("creatures/mammals/ambulocetus", "creatures/mammals/")
check(["creatures/mammals/ambulocetus"])
tris("creatures/mammals/ambulocetus")
if "--shot" in sys.argv: shot("creatures/mammals/ambulocetus", "ambulocetus", sys.argv[sys.argv.index("--shot") + 1], head=(0.34 * S, 0.15 * S, 0.45))
