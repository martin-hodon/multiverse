# COELOPHYSIS BAURI (2026-12-21, rework/extinct2/coelophysis.py) -- the slender early theropod of the Late Triassic of
# New Mexico (the Chinle Formation; the Ghost Ranch quarry, hundreds of skeletons): ~3 m, ~20 kg -- a light, fast
# hunter: a LONG NARROW LOW HEAD with many small serrated teeth and a KINK (notch) in the upper jaw below the nostril, no
# crests; a long, thin S-CURVED NECK; a slim body, slender three-fingered arms, long thin legs, a long whippy tail.
# Built on the dilophosaurus (dozen/dlib.py load) -- its kin, the same build -- its crests dropped, everything slimmed,
# the neck drawn out 1.2x and thinned, the head made longer and narrower; scaled 0.43. Writes
# assets/creatures/dinosaurs/coelophysis.json whole.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlib import *
mlib.SHOTS = "/home/martin/store/apps/multiverse/temp/shots/extinct3"

S = 0.43
d = load("dinosaurs/dilophosaurus")
d["name"] = "coelophysis"
drop(d, r"^crest$")
d["extras"] = [e for e in d["extras"] if e.get("id") not in ("brow",)]
# ---- 1. the NECK drawn out NF about its root and thinned; the head carried to its new end
NF = 1.2
n0 = list(d["neck"][:2]); H = list(d["neck"][3:5])
H2 = [n0[0] + (H[0] - n0[0]) * NF, n0[1] + (H[1] - n0[1]) * NF]
D = [H2[0] - H[0], H2[1] - H[1]]
along(d, r"^(neck|nape|throat)$", n0, NF)
for i in ("neck", "nape", "throat"):
    q = shape(d, i); n = len(q["pts"])
    q["pts"] = [p[:3] + [round(p[3] * (0.95 - 0.2 * j / max(1, n - 1)), 4)] for j, p in enumerate(q["pts"])]
for q in shapes(d):
    if q.get("bone") != "head": continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list) and isinstance(q[k][0], (int, float)): q[k] = [q[k][0] + D[0], q[k][1] + D[1]] + q[k][2:]
    if "pts" in q: q["pts"] = [[p[0] + D[0], p[1] + D[1]] + p[2:] for p in q["pts"]]
    for k in ("root", "edge"):
        if k in q: q[k] = [[p[0] + D[0], p[1] + D[1]] + p[2:] for p in q[k]]
e = d["sculpt"]["eyes"]
for k in ("at", "from"): e[k] = [e[k][0] + D[0], e[k][1] + D[1], e[k][2]]
d["neck"][3], d["neck"][4] = H2; d["neck"][6] *= 0.85; d["neck"][7] *= 0.85
d["head"][0] += D[0]; d["head"][1] += D[1]; d["eyes"][0] += D[0]; d["eyes"][1] += D[1]
for x in d["extras"]:
    if x.get("parent") == "head":
        for k in ("from", "to"):
            if k in x: x[k] = [x[k][0] + D[0], x[k][1] + D[1]] + x[k][2:]
# ---- 2. the HEAD: longer (1.12x) and narrower/lower (0.85x) about the cranium; the subnarial notch deeper
C = shape(d, "cranium")["c"][:2]
head_scale(d, C, 0.85, fx=1.12)
d["eyes"] = d["sculpt"]["eyes"]["at"][:3] + [d["eyes"][3] * 0.9]
grow(d, "notch", 1.2, 1.4, 1.0)
grow(d, "cranium", 0.95, 0.95, 0.9)
grow(d, "premax", 0.9, 0.8, 0.8); move(d, "premax", -0.01, 0.0, 0)
# the MOUTH line and many small teeth (the dilophosaurus had none drawn): a slit along each side, conical teeth above and below
sn, jw, cr, pm = shape(d, "snout"), shape(d, "jaw"), shape(d, "cranium"), shape(d, "premax")
ym = (sn["c"][1] - sn["r"][1] + jw["c"][1] + jw["r"][1]) / 2
xa, xb = cr["c"][0] + 0.02, pm["c"][0] + 0.03
zw = sn["r"][2] * 0.95
d["sculpt"]["shape"].append(r4({"id": "mouth", "type": "box", "bone": "head", "c": [(xa + xb) / 2 - 0.02, ym, zw], "r": [(xb - xa) / 2 + 0.02, 0.005, 0.02], "rot": [0, 0, -2],
                                "k": 0.005, "color": "@mouth", "op": "sub", "round": 0.003, "mirror": True}))
up_line = lambda t: [xa + 0.03 + (xb - xa - 0.05) * t, ym + 0.006, zw * (0.92 - 0.25 * t)]
lo_line = lambda t: [xa + 0.04 + (xb - xa - 0.08) * t, ym - 0.006, zw * (0.85 - 0.25 * t)]
d["sculpt"]["shape"] += cone_teeth("toothU", up_line, 9, 0.024, 0.0055, down=True, big=(7,), lean=-0.15, color="#ece2c8") + \
                        cone_teeth("toothL", lo_line, 7, 0.02, 0.005, down=False, lean=-0.1, color="#ece2c8")
# ---- 3. a slim body, thin tail, slender legs and arms
for i, f in (("hips", (1.0, 0.88, 0.82)), ("torso", (1.0, 0.82, 0.8)), ("ribs", (1.0, 0.82, 0.8)), ("spine", (1.0, 0.85, 0.8)), ("belly", (1.0, 0.8, 0.8)),
             ("chest", (1.0, 0.85, 0.82)), ("breast", (1.0, 0.8, 0.8)), ("boot", (0.8, 0.8, 0.8)), ("tailRoot", (1.0, 0.82, 0.82))):
    grow(d, i, *f)
move(d, "belly", 0, 0.04, 0)
for i in ("tail", "tailRidge", "tailBelly"):
    q = shape(d, i); q["pts"] = [p[:3] + [round(p[3] * 0.82, 4)] for p in q["pts"]]
for i, f in (("thigh", (0.9, 0.95, 0.82)), ("calf", (0.85, 1.0, 0.85)), ("knee", (0.9, 0.9, 0.9))):
    grow(d, i, *f)
for q in shapes(d):
    if q.get("type") == "cone" and q["id"] in ("thighLow", "shin", "metatarsus", "arm", "fore"):
        q["ra"] = round(q["ra"] * 0.85, 4); q["rb"] = round(q["rb"] * 0.85, 4)
d["legs"]["radii"] = [round(r * 0.85, 4) for r in d["legs"]["radii"]]
# (the hand claws' hidden stems dropped, as spinosaurus.py: each starts at the stem's last point at .8 of the claw's girth)
for i in ("fclaw0", "fclaw1", "fclaw2"):
    P = shape(d, i)["pts"]
    if len(P) > 6: del P[:2]; P[0][3] = round(P[1][3] * 0.8, 4)
# ---- 4. scale, colours, coats
scale_def(d, S)
d.pop("mount", None)
recolor(d, body="#8a7a5a", front="#8a7a5a", neck="#8a7a5a", head="#82724f", muzzle="#8a7a5a", leg="#7a6c50", foot="#4a4232", tail="#8a7a5a",
        back="#4e4230", flank="#9a8a68", belly="#e0d4b4", lip="#8e7e5e", lid="#4a3e2c", eye="#d8b040")
d["coats"] = [{"name": "sand, dark-striped back"}, {"name": "sand, dark-striped back"},
              {"name": "rust, pale belly", "body": "#9a5a3a", "front": "#9a5a3a", "neck": "#9a5a3a", "head": "#8e5436", "muzzle": "#9a5a3a", "leg": "#86503a",
               "tail": "#9a5a3a", "back": "#5a3020", "flank": "#aa6a48", "belly": "#e8d0b0", "lip": "#9e6040"},
              {"name": "grey-green", "body": "#6a7260", "front": "#6a7260", "neck": "#6a7260", "head": "#646c5a", "muzzle": "#6a7260", "leg": "#5e6656",
               "tail": "#6a7260", "back": "#3a4234", "flank": "#7c8470", "belly": "#d8dcc8", "lip": "#6e7664"}]
d["_about"] = ("COELOPHYSIS BAURI (2026-12-21, code/tools/creaturegen/rework/extinct2/coelophysis.py) -- EXTINCT: an early coelophysid theropod of "
               "the Late Triassic of North America (Rhaetian-Norian, ~210-201 million years ago; the Chinle Formation, the Ghost Ranch quarry "
               "of New Mexico, hundreds of skeletons; Herrerasaurus of Argentina is an older cousin). ~3 m, ~20 kg. Built on the dilophosaurus "
               "(its kin), scaled 0.43, its crests dropped and everything slimmed: a LONG NARROW LOW HEAD (1.12x longer, 0.85x narrower) with "
               "many small teeth and a deeper notch in the upper jaw below the nostril; a long thin S-curved NECK (1.2x longer, thinner); a "
               "slim body, slender three-fingered arms, long thin legs, a long whippy tail. Sand with a dark back; rust and grey-green coats. "
               "Region: none (extinct; North America). Written whole by its script; nothing patches it after.")
save("dinosaurs/coelophysis", d)
index("creatures/dinosaurs/coelophysis", "creatures/dinosaurs/")
check(["creatures/dinosaurs/coelophysis"])
tris("creatures/dinosaurs/coelophysis")
Hh = d["head"]
if "--shot" in sys.argv: shot("creatures/dinosaurs/coelophysis", "coelophysis", sys.argv[sys.argv.index("--shot") + 1], head=(Hh[0] + 0.06, Hh[1], 0.35))
