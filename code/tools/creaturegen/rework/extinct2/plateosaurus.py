# PLATEOSAURUS TROSSINGENSIS (2026-12-21, rework/extinct2/plateosaurus.py) -- THE German dinosaur (Trossingen,
# Halberstadt, Frick in Switzerland: hundreds of skeletons mired in mud), a "prosauropod" sauropodomorph of the Late
# Triassic of Europe: ~8 m, ~600-900 kg. A plant-eater that walked on its HIND LEGS only (its hands could not turn
# palm-down to walk on): a SMALL HEAD with a deep snout and leaf-shaped teeth, a LONG NECK (the sauropods' forerunner),
# a deep barrel of a body with a heavy gut, strong ARMS with grasping five-fingered hands and a big THUMB CLAW, sturdy
# legs, a long heavy tail held level. Built on the dilophosaurus (dozen/dlib.py load) -- a biped of the same length --
# the crests and notch dropped, the neck drawn out 1.55x and thickened, the head shrunk to 0.6 and deepened, the body
# deepened, the arms lengthened 1.4x with a big thumb claw; scaled 1.1. Writes assets/creatures/dinosaurs/plateosaurus.json whole.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

S = 1.1
d = load("dinosaurs/dilophosaurus")
d["name"] = "plateosaurus"
drop(d, r"^(crest|notch)$")
d["extras"] = [e for e in d["extras"] if e.get("id") not in ("brow",)]
# ---- 1. the NECK drawn out NF about its root (raised a little), thicker; the head carried to its new end
NF = 1.55
n0 = list(d["neck"][:2]); H = list(d["neck"][3:5])
H2 = [n0[0] + (H[0] - n0[0]) * NF, n0[1] + (H[1] - n0[1]) * NF * 0.92]
D = [H2[0] - H[0], H2[1] - H[1]]
FT = {"neck": (1.3, 0.55), "nape": (1.15, 0.35), "throat": (1.2, 0.5)}   # (thick at the root, thin at the small head)
for i in ("neck", "nape", "throat"):
    q = shape(d, i); n = len(q["pts"])
    q["pts"] = [[round(n0[0] + (p[0] - n0[0]) * NF, 4), round(n0[1] + (p[1] - n0[1]) * NF * 0.92, 4), p[2], round(p[3] * (FT[i][0] + (FT[i][1] - FT[i][0]) * j / max(1, n - 1)), 4)] for j, p in enumerate(q["pts"])]
for q in shapes(d):
    if q.get("bone") != "head": continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list) and isinstance(q[k][0], (int, float)): q[k] = [q[k][0] + D[0], q[k][1] + D[1]] + q[k][2:]
    if "pts" in q: q["pts"] = [[p[0] + D[0], p[1] + D[1]] + p[2:] for p in q["pts"]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + D[0], e[k][1] + D[1], e[k][2]]
d["neck"][3], d["neck"][4] = H2; d["neck"][6] *= 1.2
d["head"][0] += D[0]; d["head"][1] += D[1]; d["eyes"][0] += D[0]; d["eyes"][1] += D[1]
for x in d["extras"]:
    if x.get("parent") == "head":
        for k in ("from", "to"):
            if k in x: x[k] = [x[k][0] + D[0], x[k][1] + D[1]] + x[k][2:]
        if "ell" in x: x["ell"] = [x["ell"][0] + D[0], x["ell"][1] + D[1]] + x["ell"][2:]
# ---- 2. the HEAD: small (0.62), the snout shorter and deeper; a mouth line and leaf teeth
C = shape(d, "cranium")["c"][:2]
head_scale(d, C, 0.66, fx=0.58)
d["eyes"] = d["sculpt"]["eyes"]["at"][:3] + [d["eyes"][3] * 0.7]
d["head"][3] *= 0.65
grow(d, "snout", 1.0, 1.45, 1.15); grow(d, "premax", 1.1, 1.4, 1.2); move(d, "premax", 0, -0.008, 0)
grow(d, "jaw", 1.0, 1.4, 1.1); move(d, "jaw", 0, -0.005, 0)
sn, jw, cr, pm = shape(d, "snout"), shape(d, "jaw"), shape(d, "cranium"), shape(d, "premax")
# (the neck tubes' ends pulled into the small skull: the nape's would stick out behind it as a spike)
for i, dy in (("nape", 0.015), ("neck", -0.01), ("throat", -0.035)):
    P = shape(d, i)["pts"]; P[-1][0] = round(cr["c"][0] - 0.04, 4); P[-1][1] = round(cr["c"][1] + dy, 4)
ym = (sn["c"][1] - sn["r"][1] + jw["c"][1] + jw["r"][1]) / 2
xa, xb = cr["c"][0] + 0.02, pm["c"][0] + 0.03
zw = sn["r"][2] * 0.95
d["sculpt"]["shape"].append(r4({"id": "mouth", "type": "box", "bone": "head", "c": [(xa + xb) / 2 - 0.02, ym, zw], "r": [(xb - xa) / 2 + 0.02, 0.006, 0.025], "rot": [0, 0, -2],
                                "k": 0.006, "color": "@mouth", "op": "sub", "round": 0.003, "mirror": True}))
d["sculpt"]["shape"] += cone_teeth("toothU", lambda t: [xa + 0.03 + (xb - xa - 0.05) * t, ym + 0.006, zw * (0.92 - 0.2 * t)], 7, 0.01, 0.0075, down=True, color="#e4dcc4")
# ---- 3. a deep barrel body with a heavy gut; a thicker tail root; sturdier legs
for i, f in (("torso", (1.05, 1.22, 1.22)), ("ribs", (1.08, 1.3, 1.25)), ("belly", (1.12, 1.6, 1.3)), ("chest", (1.05, 1.15, 1.2)), ("breast", (1.0, 1.2, 1.15)),
             ("hips", (1.0, 1.12, 1.15)), ("spine", (1.0, 1.1, 1.15)), ("tailRoot", (1.0, 1.15, 1.15))):
    grow(d, i, *f)
move(d, "belly", 0.0, -0.1, 0); move(d, "torso", 0, -0.03, 0)
for i in ("tail", "tailRidge", "tailBelly"):
    q = shape(d, i); n = len(q["pts"]); q["pts"] = [p[:3] + [round(p[3] * (1.18 - 0.1 * j / max(1, n - 1)), 4)] for j, p in enumerate(q["pts"])]
for i, f in (("thigh", (1.08, 1.0, 1.12)), ("calf", (1.1, 1.0, 1.1)), ("knee", (1.1, 1.05, 1.1))):
    grow(d, i, *f)
for q in shapes(d):
    if q.get("type") == "cone" and q["id"] in ("thighLow", "shin", "metatarsus"): q["ra"] = round(q["ra"] * 1.12, 4); q["rb"] = round(q["rb"] * 1.12, 4)
d["legs"]["radii"] = [round(r * 1.1, 4) for r in d["legs"]["radii"]]
# ---- 4. the ARMS: 1.4x longer from the shoulder, thicker; a big THUMB CLAW (the others' hidden stems dropped)
sh0 = list(shape(d, "arm")["a"])
AF = 1.4
along(d, r"^(arm|fore|palm|finger\d|fclaw\d)$", sh0, AF)
for x in d["extras"]:
    if x.get("id") in ("arm", "fore"):
        for k in ("from", "to"): x[k] = [round(sh0[0] + (x[k][0] - sh0[0]) * AF, 4), round(sh0[1] + (x[k][1] - sh0[1]) * AF, 4), x[k][2]]
for i in ("arm", "fore"):
    q = shape(d, i); q["ra"] = round(q["ra"] * 1.5, 4); q["rb"] = round(q["rb"] * 1.5, 4)
grow(d, "palm", 1.5)
for i in ("finger0", "finger1", "finger2"):
    q = shape(d, i); q["pts"] = [p[:3] + [round(p[3] * 1.4, 4)] + p[4:] for p in q["pts"]]
for i in ("fclaw0", "fclaw1", "fclaw2"):
    P = shape(d, i)["pts"]
    if len(P) > 6: del P[:2]; P[0][3] = round(P[1][3] * 0.8, 4)
    b0 = P[0]; f = 2.0 if i == "fclaw0" else 1.3
    shape(d, i)["pts"] = [[round(b0[0] + (p[0] - b0[0]) * f, 4), round(b0[1] + (p[1] - b0[1]) * f, 4), p[2], round(p[3] * (1.6 if i == "fclaw0" else 1.3), 4)] + p[4:] for p in P]
# ---- 5. scale, colours, coats
scale_def(d, S)
d["mount"] = {"h": round(d["rear"][1] + 0.8, 2), "speed": 1.4}
recolor(d, body="#7a7048", front="#7a7048", neck="#7a7048", head="#746a46", muzzle="#7a7048", leg="#6a6040", foot="#40392a", tail="#7a7048",
        back="#4e4630", flank="#8a8058", belly="#d0c49a", lip="#807650", lid="#40382a", eye="#b88a30")
d["coats"] = [{"name": "olive, banded back"}, {"name": "olive, banded back"},
              {"name": "reddish brown", "body": "#86604a", "front": "#86604a", "neck": "#86604a", "head": "#7e5a44", "muzzle": "#86604a", "leg": "#74523e",
               "tail": "#86604a", "back": "#56382a", "flank": "#966e56", "belly": "#d8c2a2", "lip": "#8a6650"},
              {"name": "grey, pale belly", "body": "#6a6a64", "front": "#6a6a64", "neck": "#6a6a64", "head": "#64645e", "muzzle": "#6a6a64", "leg": "#5c5c56",
               "tail": "#6a6a64", "back": "#40403c", "flank": "#7a7a72", "belly": "#cfcdc0", "lip": "#6e6e66"}]
d["_about"] = ("PLATEOSAURUS TROSSINGENSIS (2026-12-21, code/tools/creaturegen/rework/extinct2/plateosaurus.py) -- EXTINCT: a plateosaurid "
               "sauropodomorph ('prosauropod') of the Late Triassic of Europe (Norian, ~214-204 million years ago; Trossingen and "
               "Halberstadt in Germany, Frick in Switzerland -- hundreds of skeletons, the German dinosaur). ~8 m, a herd plant-eater that "
               "walked on its HIND LEGS only. Built on the dilophosaurus (a biped of its length), scaled 1.1: the crests dropped; a LONG "
               "NECK (1.55x, thicker at its root); a SMALL HEAD (0.6x) with a short deep snout and leaf teeth; a deep barrel body with a "
               "heavy gut; strong ARMS (1.4x longer) with grasping hands and a big THUMB CLAW; sturdy legs; a long heavy tail held level. "
               "Olive with a banded back; reddish-brown and grey coats. Region: none (extinct; Europe). Written whole by its script; nothing "
               "patches it after.")
save("dinosaurs/plateosaurus", d)
index("creatures/dinosaurs/plateosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/plateosaurus"])
tris("creatures/dinosaurs/plateosaurus")
Hh = d["head"]
if "--shot" in sys.argv: shot("creatures/dinosaurs/plateosaurus", "plateosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(Hh[0] + 0.08, Hh[1], 0.6))
