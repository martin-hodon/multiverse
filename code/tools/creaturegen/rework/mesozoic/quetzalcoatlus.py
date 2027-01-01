# QUETZALCOATLUS NORTHROPI (2026-12-20, rework/mesozoic/quetzalcoatlus.py) -- the giant azhdarchid pterosaur (Witton &
# Naish's reconstruction): ~10.5 m across the wings, standing as tall as a giraffe -- a HUGE HEAD (2.5 m: a long, straight,
# deep-based, pointed toothless beak, a low crest over the skull) on a LONG STIFF NECK (~3 m, held up, nearly straight),
# a short stout shaggy trunk; on the ground a QUADRUPED, walking on the long metacarpals with the wings folded up beside the
# body (the pteranodon's fold and membrane). Built on the pteranodon (dozen/dlib.py load) in its units -- its neck bones
# re-set straight and 4.5x as long, its head rebuilt -- then scaled 1.8. Writes assets/creatures/dinosaurs/quetzalcoatlus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 1.8
d = load("dinosaurs/pteranodon")
d["name"] = "quetzalcoatlus"
P = {p["id"]: p for p in d["parts"]}
# ---- 1. the neck: three bones re-set in a straight line at NA degrees up, each SEG long (pteranodon units)
NA, SEG = 62.0, 0.54
J0 = [0.1222, 0.7133]                      # (nkA's joint: the neck's root on the shoulders, probe.mjs)
u = [math.cos(math.radians(NA)), math.sin(math.radians(NA))]
P["nkA"]["rot"] = [0.0, 0.0, NA - 90 - 30]; P["nkA"]["flyRot"] = [0.0, 0.0, -20.0]
for k in ("nkB", "nkC", "head"): P[k]["pos"] = [0.0, SEG, 0.0]
P["nkB"]["rot"] = [0.0, 0.0, 0.0]; P["nkB"]["flyRot"] = [0.0, 0.0, -4.0]
P["nkC"]["rot"] = [0.0, 0.0, 0.0]; P["nkC"]["flyRot"] = [0.0, 0.0, 4.0]
P["head"]["rot"] = [0.0, 0.0, -7 - 30 - (NA - 120)]   # (its cumulative angle the pteranodon's head's: -7)
P["head"]["flyRot"] = [0.0, 0.0, 50.0]
J = [[J0[0] + u[0] * SEG * i, J0[1] + u[1] * SEG * i] for i in range(4)]   # nkA, nkB, nkC, head
HX, HY = J[3]
# ---- 2. the neck's shapes: slender cones on the three bones, a little thicker at the root
drop(d, r"^(neck1|neck2|neck3|skull|rostrum|crestCore|crest|cheek[LR]\d|jawSide[LR]\d|mouth[LR]|culmen\d|keel\d)$")
neck = []
rr = [0.08, 0.066, 0.057, 0.052]
neck.append({"id": "neck", "type": "sweep", "bones": ["nkA", "nkB", "nkC", "head"], "pts": [[J[0][0] - u[0] * 0.04, J[0][1] - u[1] * 0.04, 0.0, rr[0]]] + [J[i] + [0.0, rr[i]] for i in range(1, 4)] + [[J[3][0] + u[0] * 0.03, J[3][1] + u[1] * 0.03, 0.0, rr[3]]],
             "aspect": 1.1, "k": 0.03, "color": "@neck", "pat": "agouti"})
neck.append({"id": "throat", "type": "cone", "bone": "nkA", "a": [J[0][0] + 0.03, J[0][1] - 0.02, 0.0], "b": [J[1][0] + 0.02, J[1][1] - 0.02, 0.0], "ra": 0.06, "rb": 0.045, "k": 0.03, "color": "@belly", "pat": "agouti"})
# ---- 3. the HEAD: pointed down-forward HA degrees; the skull, a long deep-based straight beak (two mandibles), a low crest
HA = -28.0
a = [math.cos(math.radians(HA)), math.sin(math.radians(HA))]; n_ = [-a[1], a[0]]
Pt = lambda s, t, z=0.0: [round(HX + a[0] * s + n_[0] * t, 4), round(HY + a[1] * s + n_[1] * t, 4), z]
head = [
    {"id": "skullBack", "type": "ell", "c": Pt(0.03, -0.02), "r": [0.13, 0.09, 0.055], "rot": [0, 0, HA], "k": 0.03, "color": "@face", "pat": "agouti"},
    {"id": "skull", "type": "ell", "c": Pt(0.2, -0.035), "r": [0.27, 0.12, 0.058], "rot": [0, 0, HA], "k": 0.03, "color": "@face"},
    {"id": "cheek", "type": "ell", "c": Pt(0.26, -0.06, 0.0), "r": [0.17, 0.065, 0.045], "rot": [0, 0, HA], "k": 0.03, "color": "@face"},
]
# (the head as long as the neck, ~1.6: a long straight beak, deep at its base and tapering evenly to the point)
L = 1.55
up_b = [Pt(0.12, -0.02) + [0.068], Pt(0.42, -0.02) + [0.058], Pt(0.8, -0.045) + [0.038], Pt(1.18, -0.06) + [0.019], Pt(L, -0.075) + [0.0]]
lo_b = [Pt(0.16, -0.09) + [0.05], Pt(0.48, -0.088) + [0.042], Pt(0.85, -0.082) + [0.027], Pt(1.22, -0.078) + [0.012], Pt(L - 0.06, -0.078) + [0.0]]
upn = [round(v, 4) for v in n_] + [0.0]
head += [
    {"id": "beakUp", "type": "horn", "bone": "head", "pts": up_b, "up": upn, "aspect": 1.75, "flat": 0.5, "color": "@beak", "tip": "@beakTip", "tipAt": 0.72, "fair": {"r": 0.012, "skin": 0.3}},
    {"id": "beakLo", "type": "horn", "bone": "head", "pts": lo_b, "up": upn, "aspect": 1.1, "color": "@jaw", "tip": "@beakTip", "tipAt": 0.75, "fair": {"r": 0.01, "skin": 0.3}},
]
for q in head:
    q.setdefault("bone", "head")
crest_root = [Pt(s, 0.098 - 0.09 * max(0, s - 0.12)) for s in (-0.02, 0.08, 0.18, 0.28, 0.38, 0.5)]
crest = sail_fin("crest", crest_root, [0.0, 0.03, 0.045, 0.042, 0.028, 0.0], bone="head", color="@crest", tip="@crestEdge", tipAt=0.5, thick=0.012, slope=0.3, fair=0.008, lean=0.4)
i0 = [q.get("id") for q in shapes(d)].index("neckRoot") + 1
d["sculpt"]["shape"][i0:i0] = neck + head + [crest]
d["sculpt"]["eyes"].update({"at": Pt(0.04, 0.03, 0.05), "from": Pt(0.04, 0.03, 0.0), "r": 0.013})
# ---- 3b. a STOUT TRUNK: short but deep and broad, shaggy with pycnofibres
for i, f in (("torso", (1.4, 1.75, 1.55)), ("chest", (1.4, 1.7, 1.5)), ("keel", (1.2, 1.4, 1.3)), ("pectoral", (1.25, 1.4, 1.35)),
             ("notarium", (1.2, 1.3, 1.3)), ("shoulder", (1.2, 1.3, 1.3)), ("pelvis", (1.2, 1.4, 1.3)), ("neckRoot", (1.0, 1.0, 1.0))):
    grow(d, i, *f)
    shape(d, i)["pat"] = "shag"
for i in ("torso", "chest", "keel"): move(d, i, 0, -0.025, 0)
for i in ("pectoral", "shoulder"): move(d, i, 0, 0, 0.015)
# (the forelimbs the pillars it stands on: the arm bones thickened)
for i, f in (("humerus", 1.5), ("delto", 1.4), ("elbow", 1.6), ("forearm", 1.7), ("foreMuscle", 1.5), ("wrist", 1.6), ("metacarpal", 2.1), ("knuckle", 1.5), ("finger", 1.5)):
    q = shape(d, i)
    if "ra" in q: q["ra"] *= f; q["rb"] *= f
    elif isinstance(q.get("r"), list): q["r"] = [q["r"][0] * f, q["r"][1], q["r"][2] * f]
    else: q["r"] *= f
# ---- 3c. the folded wing TIGHT: azhdarchids' wing finger is short against their long metacarpals; the pteranodon's
# outer finger (wFing2L, its membrane panels and the shapes on it) scaled 0.32 toward its joint, so no flap of it
# stands up over the back folded (the membrane points wholly on it scaled with it, in the rest pose)
FS = 0.32
jw = plib.probe(d, {"joints": True})["joints"]
sub = {"wFing2L"} | {p["id"] for p in d["parts"] if p.get("parent") == "wFing2L"}
J2 = jw["wFing2L"]
for p in d["parts"]:
    if p.get("parent") == "wFing2L": p["pos"] = [v * FS for v in p["pos"]]
    if p.get("parent") == "wFing2R": p["pos"] = [v * FS for v in p["pos"]]
def sc(pt): return [J2[k] + (pt[k] - J2[k]) * FS for k in range(3)] + list(pt[3:])
for q in shapes(d):
    if q.get("bone") == "wFing2L" and "pts" in q: q["pts"] = [sc(p) for p in q["pts"]]
m = shape(d, "wings")
for i, e in enumerate(m["skin"]):
    bs = [m["bones"][e[0]], m["bones"][e[1]]] if isinstance(e, list) else [m["bones"][e]]
    if all(b in sub for b in bs): m["pts"][i] = sc(m["pts"][i])
d["sculpt"]["mesh"]["focus"] = {"head": 4}
# ---- 4. life size, colours
scale_def(d, S)
recolor(d, body="#d9d6cf", back="#9e9a92", belly="#ece9e2", neck="#d6d2ca", head="#d0cbc0", face="#d4cdbb", beak="#c9b48a", jaw="#bca478",
        beakTip="#5a4a36", crest="#b8402c", crestBase="#b8402c", crestEdge="#6a2418", mem="#4e443e", arm="#8f877d", limb="#7d746a", leg="#8f877d", foot="#5f574e")
d["coats"] = [{"name": "pale, red crest"}, {"name": "pale, red crest"},
              {"name": "grey, dark face", "body": "#a8a49c", "back": "#6e6a62", "belly": "#d4d0c8", "neck": "#a29e96", "face": "#3e3a36", "head": "#4a4640", "crest": "#d8a030", "crestEdge": "#7a5418", "mem": "#3a342e"},
              {"name": "ochre", "body": "#c8b490", "back": "#8a7656", "belly": "#e4d8be", "neck": "#c4b08c", "face": "#c8b08a", "crest": "#e0d8c8", "crestEdge": "#8a7a62", "mem": "#5a4636"}]
d["_about"] = ("QUETZALCOATLUS NORTHROPI (2026-12-20, code/tools/creaturegen/rework/mesozoic/quetzalcoatlus.py) -- EXTINCT: an azhdarchid pterosaur (not a "
               "dinosaur) of the latest Cretaceous of Texas (Maastrichtian, ~68-66 million years ago), one of the largest animals ever to fly. "
               "After Witton & Naish's reconstruction: ~10.5 m across the wings; on the ground a stalking QUADRUPED walking on its long "
               "metacarpals with the wings folded up beside the body (the pteranodon's fold and membrane, scaled 1.8), the head ~4.5 m up. A HUGE "
               "HEAD, ~2.3 m: a long straight pointed toothless beak, deep at its base (two `horn` mandibles), a low red crest over the skull "
               "(`fin`); a LONG STIFF NECK (~2.9 m: the three neck bones re-set in one straight line 62 deg up, 4.5x the pteranodon's); a short "
               "stout trunk shaggy with pycnofibres; the wing finger shortened to 0.32 so the folded wing lies tight along the arm. Pale with a red crest; grey dark-faced and ochre coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/quetzalcoatlus", d)
index("creatures/dinosaurs/quetzalcoatlus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/quetzalcoatlus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/quetzalcoatlus", "quetzalcoatlus", sys.argv[sys.argv.index("--shot") + 1], head=((HX + 0.5) * S, (HY - 0.2) * S, 1.6))
