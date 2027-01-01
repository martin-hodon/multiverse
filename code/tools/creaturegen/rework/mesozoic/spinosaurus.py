# SPINOSAURUS AEGYPTIACUS (2026-12-20, rework/mesozoic/spinosaurus.py) -- the modern reconstruction (Ibrahim et al.
# 2014 and 2020, the Kem Kem neotype; Sereno et al. 2022 for the posture): ~14 m, a long low CROCODILE-LIKE SNOUT
# with a rosette of big conical teeth at its tip and a notch behind it, the nostrils set far back, a small fluted crest
# before the eyes; a long neck; the tall SKIN SAIL over the back (neural spines to ~1.65 m), highest over the hips;
# SHORT HIND LEGS (the hips low for its length), broad flat-clawed feet; strong arms with a big thumb claw; a deep
# PADDLE TAIL (tall spines above, long chevrons below: a newt's). Built on the allosaurus (dozen/dlib.py load) in its
# units and scaled at the end. Writes assets/creatures/dinosaurs/spinosaurus.json whole.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.65                     # the allosaurus (8.5 m) -> ~14 m
d = load("dinosaurs/allosaurus")
d["name"] = "spinosaurus"
# ---- 1. short hind legs: the leg shapes 0.62 as tall, everything else lowered onto them
LEG = r"^(thigh|thighLow|knee|shin|calf|ankle|metatarsus|toe\d|claw\d)$"
F = 0.62
hipY = d["legs"]["hind"][1]
squash_legs(d, F, LEG)
DY = -(d["rear"][1] * (1 - F)) * 0.93
shift(d, 0, DY, keep=LEG)
for i in ("thigh", "thighLow"):   # (the thigh lifted into the lowered body: a short heavy drumstick)
    s = shape(d, i)
    if "c" in s: s["c"][1] += 0.05
grow(d, "thigh", 0.9, 0.95, 0.9)
# ---- 2. the neck drawn out 1.3x and raised a little (the head higher, held well forward)
n0 = [d["neck"][0], d["neck"][1]]
NF = 1.3
def nk(p): return [n0[0] + (p[0] - n0[0]) * NF, n0[1] + (p[1] - n0[1]) * NF * 1.05]
old_head = list(d["head"][:2])
along(d, r"^(neck|nape|throat)$", n0, NF)
new_head = nk(old_head)
d["neck"] = list(d["neck"][:3]) + nk(d["neck"][3:5]) + [0] + d["neck"][6:]
d["head"] = [new_head[0], new_head[1], 0, d["head"][3]]
HX, HY = new_head
# ---- 3. the head rebuilt: long, low, narrow; the rosette; the crest
drop(d, r"^(cranium|snoutBack|snout|muzzle|roof|upperLip|jawBack|jaw|jawPale|jugal|nostril|lacrimal|nasalRidge|lipLine|mouth|mouthBack|mouthFront|fossa|tooth\d|lidUp|lidLo)$")
sc = {"pat": "scales", "frame": {"o": [0, 0, 0], "u": [1, 0, 0], "v": [0, 1, 0], "r": 0.45}}
H = lambda x, y, z=0: [round(HX + x, 4), round(HY + y, 4), z]
def hb(s): s["bone"] = "head"; return s
head = [
    {"id": "cranium", "type": "box", "c": H(-0.01, 0.035), "r": [0.15, 0.13, 0.11], "round": 0.07, "k": 0.06, "color": "@head", **sc},
    {"id": "cheek", "type": "ell", "c": H(0.02, -0.07, 0), "r": [0.17, 0.09, 0.115], "k": 0.05, "color": "@head", **sc},
    {"id": "snout", "type": "tube", "pts": [H(0.1, 0.02) + [0.105], H(0.33, -0.025) + [0.072], H(0.58, -0.055) + [0.052], H(0.76, -0.07) + [0.044]], "k": 0.05, "color": "@head", **sc},
    {"id": "snoutTop", "type": "tube", "pts": [H(0.08, 0.075) + [0.06], H(0.35, 0.02) + [0.04], H(0.62, -0.02) + [0.03]], "k": 0.04, "kc": 0.02, "color": "@brow", **sc},
    {"id": "rosette", "type": "ell", "c": H(0.88, -0.092), "r": [0.09, 0.064, 0.068], "rot": [0, 0, -16], "k": 0.035, "color": "@head", **sc},
    {"id": "jaw", "type": "tube", "pts": [H(-0.08, -0.13) + [0.075], H(0.25, -0.15) + [0.052], H(0.6, -0.152) + [0.04], H(0.84, -0.148) + [0.042]], "k": 0.04, "color": "@lip", **sc},
    {"id": "chin", "type": "ell", "c": H(0.87, -0.148), "r": [0.065, 0.04, 0.056], "k": 0.025, "color": "@lip", **sc},
    {"id": "jawPale", "type": "tube", "pts": [H(-0.02, -0.17) + [0.05], H(0.4, -0.175) + [0.03], H(0.8, -0.165) + [0.026]], "k": 0.03, "kc": 0.015, "color": "@belly"},
    {"id": "crest", "type": "ell", "c": H(0.2, 0.12), "r": [0.12, 0.065, 0.016], "rot": [0, 0, -8], "k": 0.03, "color": "@crest"},
    {"id": "brow", "type": "ell", "c": H(0.02, 0.115, 0.075), "r": [0.075, 0.025, 0.03], "rot": [0, 0, -6], "k": 0.025, "color": "@brow", "mirror": True},
    {"id": "nostril", "type": "ell", "c": H(0.36, 0.035, 0.03), "r": [0.035, 0.012, 0.012], "rot": [0, 0, -8], "k": 0.006, "kc": 0.002, "color": "@nostril", "op": "sub", "mirror": True},
    {"id": "notch", "type": "ell", "c": H(0.77, -0.118, 0), "r": [0.035, 0.03, 0.08], "k": 0.01, "color": "@mouth", "op": "sub"},
    {"id": "mouth", "type": "box", "c": H(0.4, -0.118, 0.055), "r": [0.44, 0.006, 0.03], "rot": [0, 0, -3], "k": 0.006, "color": "@mouth", "op": "sub", "round": 0.004, "mirror": True},
    {"id": "mouthBack", "type": "box", "c": H(0.02, -0.105, 0.1), "r": [0.12, 0.007, 0.03], "rot": [0, 0, 8], "k": 0.006, "color": "@mouth", "op": "sub", "round": 0.004, "mirror": True},
    {"id": "lidUp", "type": "ell", "c": H(0.035, 0.088, 0.1), "r": [0.045, 0.013, 0.022], "k": 0.01, "kc": 0.004, "color": "@brow", "mirror": True},
    {"id": "lidLo", "type": "ell", "c": H(0.035, 0.032, 0.103), "r": [0.04, 0.01, 0.02], "k": 0.01, "kc": 0.004, "color": "@brow", "mirror": True},
]
for s in head: hb(s)
i0 = [s.get("id") for s in shapes(d)].index("throat") + 1
d["sculpt"]["shape"][i0:i0] = head
d["sculpt"]["eyes"] = {"at": H(0.035, 0.06, 0.11), "from": H(0.0, 0.05, 0), "r": 0.027, "iris": "@eye", "pupil": "round", "lid": "@lid"}
d["eyes"] = H(0.035, 0.06, 0.11) + [0.03]
# teeth: conical, straight, the rosette's three the biggest; upper down, lower up, interlocking
up_line = lambda t: H(0.14 + 0.78 * t, -0.075 - 0.045 * t - (0.012 if t > 0.86 else 0), 0.045 - 0.012 * t)
lo_line = lambda t: H(0.12 + 0.78 * t, -0.125, 0.038 - 0.006 * t)
teeth = cone_teeth("toothU", up_line, 9, 0.026, 0.0065, down=True, big=(7, 8), lean=0.15, color="#d8cdb0") + \
        cone_teeth("toothL", lo_line, 8, 0.024, 0.006, down=False, big=(6, 7), lean=0.2, color="#d8cdb0")
for t in teeth: t["pts"] = [[p[0] + (0.04 if t["id"].startswith("toothL") else 0)] + p[1:] for p in t["pts"]]
d["sculpt"]["shape"][i0 + len(head):i0 + len(head)] = teeth
# ---- 4. the arms: robust, the thumb claw big
sh0 = list(shape(d, "arm")["a"])
along(d, r"^(arm|fore|palm|finger\d|fclaw\d)$", sh0, 0.8)
for e in d["extras"]:
    if e.get("id") in ("arm", "fore"):
        for k in ("from", "to"): e[k] = [sh0[0] + (e[k][0] - sh0[0]) * 0.8, sh0[1] + (e[k][1] - sh0[1]) * 0.8, e[k][2]]
for i in ("arm", "fore"): grow(d, i, 1.2)
grow(d, "fclaw0", 1.35)
# (the hand claws' hidden stem dropped -- 2026-12-21, the triangle budget: the allosaurus's claw horns run a thin stem up
#  inside the finger and jump to the claw's full girth at the knuckle, and that jump bunched ~100 rings x 12 sides into
#  each, 17k of 54k near; now each starts at the stem's last point at .8 of the claw's girth -- a short flare, not a step)
for i in ("fclaw0", "fclaw1", "fclaw2"):
    P = shape(d, i)["pts"]
    del P[:2]; P[0][3] = round(P[1][3] * 0.8, 4)
for e in d["extras"]:
    if e.get("id") in ("snout", "jaw", "brow"): pass
d["extras"] = [e for e in d["extras"] if e.get("id") not in ("snout", "jaw", "brow")]
# ---- 5. the SAIL (body) and the PADDLE TAIL's crests (tail): fins on the back line probed through the field
tmpd = json.loads(json.dumps(d))
xs_sail = [1.45, 1.25, 1.0, 0.75, 0.5, 0.25, 0.0, -0.25, -0.62]
xs_tail = [-0.62, -0.9, -1.4, -1.9, -2.4, -2.9, -3.4, -3.9, -4.3, -4.6]
top = back_line(tmpd, xs_sail + xs_tail, top=6.0, bottom=0.6)
bot = back_line(tmpd, xs_tail[1:], top=-0.5, bottom=3.5, down=False)
SINK = 0.035
rs = [[p[0], p[1] - SINK, 0] for p in top[:len(xs_sail)]]
rt = [[p[0], p[1] - SINK, 0] for p in top[len(xs_sail):]]
rb = [[p[0], p[1] + SINK, 0] for p in bot]
hs = [0.03, 0.3, 0.58, 0.8, 0.94, 1.0, 0.97, 0.8, 0.5]
ht = [0.5, 0.44, 0.38, 0.34, 0.3, 0.25, 0.19, 0.13, 0.07, 0.01]
hbm = [0.05, 0.2, 0.22, 0.2, 0.17, 0.13, 0.09, 0.04, 0.01]
d["sculpt"]["shape"] += [
    sail_fin("sail", rs, hs, bone="body", color="@sail", tip="@sailTip", tipAt=0.55, thick=0.05, slope=0.25, fair=0.05, pat="finrays", scallop=0.02, lean=0.03, n=40, across=8, square=(False, True)),
    sail_fin("tailCrest", rt, ht, bone="tail", color="@sail", tip="@sailTip", tipAt=0.6, thick=0.035, slope=0.3, fair=0.04, pat="finrays", n=40, across=6, square=(True, False)),
    sail_fin("tailKeel", rb, hbm, bone="tail", color="@belly", tip="@flank", tipAt=0.6, thick=0.03, slope=0.3, fair=0.035, down=True, n=32, across=5),
]
# the tail a little deeper from side to side flattened: its girth kept, the end longer
d["tail"]["sway"] = 9
# ---- 6. scale to life size, colours, coats
scale_def(d, S)
d["mount"] = {"h": round(d["rear"][1] + 0.9, 2), "speed": 1.6}
d["headTurn"] = 10
recolor(d, body="#6f6553", front="#6f6553", neck="#6f6553", head="#675d4a", muzzle="#6f6553", leg="#625946", foot="#3e3a30", tail="#6f6553",
        back="#463f32", flank="#82775f", belly="#cdbf9c", lip="#7a6e57", claw="#1e1a14", lid="#3a3226", brow="#544a3a", eye="#c99a2a",
        mouth="#4a2a22", nostril="#221a14", crest="#8a4a2c", sail="#9a5a34", sailTip="#4a2a1e", horn=None, ridge=None)
d["coats"] = [
    {"name": "dusky, rust sail"}, {"name": "dusky, rust sail"},
    {"name": "sand, dark sail", "body": "#9a8662", "front": "#9a8662", "neck": "#9a8662", "head": "#8c7a58", "muzzle": "#9a8662", "leg": "#8a7856", "tail": "#9a8662",
     "back": "#6a5a40", "flank": "#a8966e", "belly": "#e0d2ae", "lip": "#9a8866", "brow": "#76664a", "sail": "#5a4632", "sailTip": "#c09a5a", "crest": "#5a4632"},
    {"name": "river olive, slate sail", "body": "#5a604a", "front": "#5a604a", "neck": "#5a604a", "head": "#545a44", "muzzle": "#5a604a", "leg": "#50563f", "tail": "#5a604a",
     "back": "#363c2c", "flank": "#6c7258", "belly": "#c2c29e", "lip": "#646a50", "brow": "#444a36", "sail": "#4e5a66", "sailTip": "#a8463a", "crest": "#a8463a"},
]
d["_about"] = ("SPINOSAURUS AEGYPTIACUS (2026-12-20, code/tools/creaturegen/rework/mesozoic/spinosaurus.py) -- EXTINCT: a spinosaurid of the "
               "rivers of North Africa in the Cretaceous (Cenomanian, ~99-94 million years ago; the Kem Kem beds, the Bahariya oasis). "
               "The modern reconstruction (Ibrahim et al. 2014 and 2020, the neotype; Sereno 2022 for the stance): 14 m, built on the "
               "allosaurus and scaled 1.65. A long low CROCODILE-LIKE SNOUT ending in a rosette of big conical teeth with a notch behind "
               "it, straight conical interlocking teeth (`horn`s), the nostrils set far back, a small crest before the eyes; a long neck "
               "(the allosaurus's drawn out 1.3x); the tall SKIN SAIL over the back as one `fin` sheet (finrays, scalloped over the "
               "spines), highest over the hips at ~1.65 m; SHORT HIND LEGS (the leg shapes 0.62 as tall, the body lowered onto them: "
               "the hips ~2.3 m up); robust arms with a big thumb claw; a deep PADDLE TAIL -- a crest of tall spines above (`fin`, "
               "carrying on from the sail) and a keel of long chevrons below (`fin`). Dusky brown with a rust sail; sand and river-olive "
               "coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/spinosaurus", d)
index("creatures/dinosaurs/spinosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/spinosaurus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/spinosaurus", "spinosaurus", sys.argv[sys.argv.index("--shot") + 1], head=((HX + 0.4) * S, HY * S, 1.6 * 0.75))
