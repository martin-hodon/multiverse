# ARCHAEOPTERYX LITHOGRAPHICA (2026-12-20, rework/mesozoic/archaeopteryx.py) -- the "first bird" of the Solnhofen
# limestone, a crow-sized feathered dinosaur: ~0.5 m nose to tail. Built on the magpie (birds/nb.py's body plan, its
# folded wing and flight feathers kept: dozen/dlib.py load) and made its own: the bill gone for a TOOTHED SNOUT (skin
# jaws with small conical teeth, `horn`s); a LONG BONY TAIL (a `sweep` of some 20 vertebrae) carrying a FROND of paired
# feathers down both sides (a `feathers` shape a side, its rows root to tip); three CLAWED FINGERS free at the
# wrist of the folded wing (`horn` claws); feathered "trousers" on the legs, clawed toes. Matte black (Carney 2012:
# the covert's melanosomes), dark brown below. Writes assets/creatures/dinosaurs/archaeopteryx.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *
import re

S = 1.12
d = load("birds/magpie")
d["name"] = "archaeopteryx"
P = {p["id"]: p for p in d["parts"]}
# ---- 00. LONGER LEGS: the shank and the foot bones 1.45x, the rest of the bird raised by what they add (DL); a SLIMMER
# body (the trunk's shapes 0.8 as deep, 0.9 as wide, 1.08 as long). (The wing feathers' rows are world points too.)
FL = 1.45
t0, f0 = P["tarsL"]["pos"][1], P["footL"]["pos"][1]
DL = -(t0 + f0) * (FL - 1)
for k in ("tarsL", "tarsR", "footL", "footR"): P[k]["pos"] = [P[k]["pos"][0], P[k]["pos"][1] * FL, P[k]["pos"][2]]
P["body"]["pos"][1] += DL
LEG = r"^(tibia|ankle|tarsus|toe[MOI]|hallux)$"
for q in shapes(d):
    if re.search(LEG, q["id"]): continue
    if q["type"] == "feathers":
        for r in q["rows"]:
            for k in ("at", "to"): r[k] = [r[k][0], r[k][1] + DL, r[k][2]]
    else:
        for k in ("c", "a", "b"):
            if isinstance(q.get(k), list): q[k] = [q[k][0], q[k][1] + DL, q[k][2]]
        if "pts" in q: q["pts"] = [[p[0], p[1] + DL] + p[2:] for p in q["pts"]]
for k in ("at", "from"): d["sculpt"]["eyes"][k][1] += DL
yk = 0.0813 + DL; ya = 0.0813 + DL + (t0 * FL)    # (the knee's height, the ankle's)
tb = shape(d, "tibia"); tb["a"][1] = yk; tb["b"][1] = ya
shape(d, "ankle")["c"][1] = ya
shape(d, "tarsus")["a"][1] = ya
for i, f in (("trunk", (1.08, 0.8, 0.9)), ("breast", (1.0, 0.82, 0.88)), ("back", (1.08, 0.85, 0.9)), ("rump", (1.0, 0.85, 0.9)), ("vent", (1.0, 0.8, 0.9))):
    grow(d, i, *f)
bl = [q for q in shapes(d) if q["id"] == "belly"]
for q in bl: q["r"] = [q["r"][0] * 1.05, q["r"][1] * 0.75, q["r"][2] * 0.88]; q["c"][1] += 0.006
# ---- 0. a longer S-neck: the neck's second bone and the head set out 1.6x, the head's shapes with them
NK = 1.6
dv = [NK * (P["neck2"]["pos"][k] + P["head"]["pos"][k]) for k in range(2)]
for k in ("neck2", "head"): P[k]["pos"] = [P[k]["pos"][0] * (1 + NK), P[k]["pos"][1] * (1 + NK), 0.0]
for i in ("skull", "crown", "cheek", "throat", "upperBill", "lowerBill"): move(d, i, dv[0], dv[1], 0)
for k in ("at", "from"): d["sculpt"]["eyes"][k] = [d["sculpt"]["eyes"][k][0] + dv[0], d["sculpt"]["eyes"][k][1] + dv[1], d["sculpt"]["eyes"][k][2]]
d["sculpt"]["eyes"].update({"r": 0.0056, "sink": 0.85})
nA = shape(d, "neckA")["pts"]
over(d, "neckA", type="sweep", bones=["neck", "neck2", "head"], pts=[nA[0], [nA[1][0] + 0.006, nA[1][1] + 0.002, 0.0, 0.019], [nA[1][0] + dv[0] * 0.22 + 0.002, nA[1][1] + dv[1] * 0.55, 0.0, 0.0155],
                                                                          [nA[1][0] + dv[0] * 0.5 - 0.002, nA[1][1] + dv[1] * 0.95, 0.0, 0.0135], [nA[1][0] + dv[0] + 0.004, nA[1][1] + dv[1] + 0.002, 0.0, 0.0135]])
# (an S: the neck's foot forward, its middle upright, the head thrown forward again)
# ---- 1. the head: the bill dropped, a feathered skull a little longer and flatter, a toothed snout
drop(d, "upperBill", "lowerBill")
d["parts"] = [p for p in d["parts"] if p["id"] != "beak"]
grow(d, "skull", 1.12, 0.95, 1.0); move(d, "skull", 0.002, 0, 0)
SK = shape(d, "skull")["c"]
hx, hy = SK[0], SK[1]
H = lambda x, y, z=0.0: [round(hx + x, 4), round(hy + y, 4), z]
head = [
    {"id": "snout", "type": "ell", "c": H(0.03, -0.005), "r": [0.034, 0.0105, 0.0088], "rot": [0, 0, -9], "k": 0.006, "color": "@head"},
    {"id": "snoutTip", "type": "ell", "c": H(0.058, -0.0105), "r": [0.008, 0.006, 0.0055], "rot": [0, 0, -12], "k": 0.004, "color": "@skin"},
    {"id": "lip", "type": "ell", "c": H(0.035, -0.0115), "r": [0.03, 0.0035, 0.0082], "rot": [0, 0, -7], "k": 0.003, "kc": 0.002, "color": "@skin"},
    {"id": "jaw", "type": "ell", "c": H(0.029, -0.0165), "r": [0.032, 0.0055, 0.0078], "rot": [0, 0, -5], "k": 0.005, "color": "@skin"},
    {"id": "mouth", "type": "box", "c": H(0.03, -0.0128, 0.0075), "r": [0.028, 0.0007, 0.002], "rot": [0, 0, -6], "k": 0.0008, "color": "@mouth", "op": "sub", "round": 0.0005, "mirror": True},
    {"id": "nostril", "type": "ell", "c": H(0.045, -0.004, 0.005), "r": [0.0025, 0.0012, 0.0012], "k": 0.0008, "color": "@mouth", "op": "sub", "mirror": True},
]
for q in head: q["bone"] = "head"
up_line = lambda t: H(0.014 + 0.044 * t, -0.0128 - 0.004 * t, 0.0074 - 0.003 * t)
lo_line = lambda t: H(0.017 + 0.04 * t, -0.0138 - 0.003 * t, 0.0068 - 0.0025 * t)
teeth = cone_teeth("toothU", up_line, 6, 0.0034, 0.0009, down=True, lean=0.2, color="#eee6d2") + cone_teeth("toothL", lo_line, 5, 0.003, 0.0008, down=False, lean=0.2, color="#eee6d2")
i0 = [q.get("id") for q in shapes(d)].index("throat") + 1
d["sculpt"]["shape"][i0:i0] = head + teeth
# ---- 2. the TAIL: a long bony sweep on the tail bone, a frond of paired feathers down both sides
drop(d, "tail")
T0 = [-0.07, 0.118 + DL - 0.004]; TL = 0.235; TA = math.radians(-9)    # (its root on the rump, its length, its droop)
tu = [-math.cos(TA), math.sin(TA)]          # (backward and a little down)
tp = lambda s, dy=0.0: [round(T0[0] + tu[0] * s, 4), round(T0[1] + tu[1] * s + dy, 4)]
P["tail"]["rot"] = [0, 0, 90 - math.degrees(TA)]   # (the tail bone's own axis along it, backward and a little down)
d["sculpt"]["shape"].append({"id": "tailBone", "type": "sweep", "bones": ["tail"], "pts": [tp(-0.01) + [0.0, 0.011], tp(0.05) + [0.0, 0.0075], tp(0.12) + [0.0, 0.0055], tp(0.19) + [0.0, 0.004], tp(TL) + [0.0, 0.0028]],
                             "end": "point", "k": 0.004, "color": "@back"})
for side, sg in (("L", 1), ("R", -1)):   # (a shape a side, the rows on the body: the magpie's tail bone never moves)
    rows = []
    for s_, L, ang, w in ((0.03, 0.045, 52, 0.010), (0.08, 0.075, 40, 0.012), (0.14, 0.095, 32, 0.013), (0.2, 0.1, 24, 0.013), (TL - 0.005, 0.09, 10, 0.012)):
        a = math.radians(ang)
        root = tp(s_) + [0.003 * sg]
        to = [root[0] + tu[0] * L * math.cos(a), root[1] + tu[1] * L * math.cos(a) - 0.22 * L * math.sin(a), root[2] + sg * L * math.sin(a)]   # (a shallow V: one leaf, from the side a band under the bone)
        rows.append({"at": [round(v, 4) for v in root], "to": [round(v, 4) for v in to], "w": w, "up": [0.0, 1.0, 0.0]})
    d["sculpt"]["shape"].append({"id": "frond" + side, "type": "feathers", "rows": rows, "n": 11, "outline": "round", "up": [0.0, 1.0, 0.0], "camber": 0.03, "curve": 0.0,
                                 "seed": 7 if sg > 0 else 8, "color": "@tail", "tip": "@tailTip"})
# ---- 3. the wing's three clawed fingers, free at the wrist of the folded wing
WR = [0.034, 0.121 + DL, 0.052]
fing = [((0.0, 0.0, 0.0), (0.024, -0.017, 0.007), 0.003), ((0.002, -0.004, -0.001), (0.032, -0.024, 0.005), 0.0032), ((-0.001, -0.007, -0.003), (0.029, -0.031, 0.002), 0.003)]
for i, (o, e, r) in enumerate(fing):
    a = [WR[0] + o[0], WR[1] + o[1], WR[2] + o[2]]; b = [a[0] + e[0], a[1] + e[1], a[2] + e[2]]
    d["sculpt"]["shape"].append({"id": f"finger{i}", "type": "cone", "bone": "wingL", "a": [round(v, 4) for v in a], "b": [round(v, 4) for v in b], "ra": r, "rb": r * 0.75, "k": 0.0015, "color": "@skin", "mirror": True})
    dv = [b[k] - a[k] for k in range(3)]; Ld = math.sqrt(sum(v * v for v in dv)); du = [v / Ld for v in dv]
    pts = []
    for k in range(6):
        t = k / 5; L = 0.014
        p = [b[0] - du[0] * 0.002 + du[0] * L * t, b[1] - du[1] * 0.002 + du[1] * L * t - 0.006 * t * t, b[2] - du[2] * 0.002 + du[2] * L * t]
        pts.append([round(v, 5) for v in p] + [round(r * 0.8 * (1 - t) ** 0.8, 5) if k < 5 else 0.0])
    d["sculpt"]["shape"].append({"id": f"wclaw{i}", "type": "horn", "bone": "wingL", "pts": pts, "color": "@claw", "mirror": True, "aspect": 1.3, "up": [0, 1, 0], "fair": {"r": 0.001, "skin": 0.3}})
over(d, "wingP0", color="@cov")
# ---- 4. legs: feathered trousers, longer shanks, clawed toes
over(d, "thigh", r=[0.034, 0.042, 0.0235]); move(d, "thigh", 0, -0.004, 0)
over(d, "tibia", ra=0.0085, rb=0.006, color="@thigh")
for t in ("toeM", "toeO", "toeI", "hallux"):
    q = shape(d, t); b = q["b"]; a = q["a"]
    dv = [b[k] - a[k] for k in range(3)]; Ld = math.sqrt(sum(v * v for v in dv)); du = [v / Ld for v in dv]
    L = 0.008 if t != "hallux" else 0.006
    pts = [[round(b[0] - du[0] * 0.002 + du[0] * L * k / 4, 5), round(b[1] + 0.0008 - 0.0025 * (k / 4) ** 2, 5), round(b[2] - du[2] * 0.002 + du[2] * L * k / 4, 5), round(0.0014 * (1 - k / 4) ** 0.8, 5) if k < 4 else 0.0] for k in range(5)]
    d["sculpt"]["shape"].append({"id": "claw" + t[3:] if t != "hallux" else "clawH", "type": "horn", "bone": q["bone"], "pts": pts, "color": "@claw", "mirror": True, "aspect": 1.3})
# ---- 5. life size, colours
scale_def(d, S)
cols = colours(d)
cols.update({"back": "#1e1a18", "under": "#3a3028", "rump": "#1e1a18", "vent": "#3a3028", "neck": "#2a2420", "head": "#1c1816", "crown": "#141210",
             "cheek": "#2a2420", "throat": "#4a3e32", "thigh": "#2a2420", "leg": "#3a342e", "tail": "#1a1714", "tailTip": "#0e0c0a", "cov": "#161412",
             "covTip": "#100e0c", "gcov": "#181614", "gcovTip": "#0e0c0b", "sec": "#141210", "secTip": "#0a0908", "prim": "#121010", "primTip": "#070606",
             "wpad": "#161412", "wht": "#3a3028", "tert": "#161412", "tertTip": "#0c0a09", "eye": "#3a2a10", "skin": "#6a5e52", "mouth": "#2a1a16", "claw": "#14110e"})
for k in ("bill", "billLo"): cols.pop(k, None)
d["coats"] = [{"name": "matte black"}, {"name": "matte black"},
              {"name": "brown, barred wings", "back": "#4a3a2a", "rump": "#4a3a2a", "neck": "#54422e", "head": "#3e3024", "crown": "#2e2418", "under": "#8a7458", "vent": "#8a7458",
               "throat": "#a08a68", "thigh": "#54422e", "tail": "#4a3a2a", "tailTip": "#2a2016", "cov": "#5a4632", "covTip": "#2e2418", "sec": "#4a3a2a", "secTip": "#2a2016",
               "prim": "#3e3024", "primTip": "#1e1810", "gcov": "#5a4632", "gcovTip": "#2e2418", "wpad": "#4a3a2a", "wht": "#8a7458", "tert": "#4a3a2a", "tertTip": "#2a2016"},
              {"name": "grey-black, pale throat", "back": "#2e2e30", "rump": "#2e2e30", "neck": "#3a3a3c", "head": "#28282a", "under": "#6a6a66", "vent": "#6a6a66", "throat": "#c8c4b8",
               "thigh": "#3a3a3c", "tail": "#222224", "cov": "#262628", "sec": "#1e1e20", "prim": "#18181a", "wht": "#6a6a66"}]
d["_about"] = ("ARCHAEOPTERYX LITHOGRAPHICA (2026-12-20, code/tools/creaturegen/rework/mesozoic/archaeopteryx.py) -- EXTINCT: the 'first bird', a "
               "feathered paravian dinosaur of the Late Jurassic Solnhofen lagoons of Bavaria (Tithonian, ~150 million years ago). Crow-sized: "
               "~0.5 m nose to tail, long-legged and slim, an S-curved neck. Built on the magpie (its body, folded wing and flight feathers, scaled 1.12) and made its own: no bill but a "
               "TOOTHED SNOUT (skin jaws, small conical teeth as `horn`s); a LONG BONY TAIL (a `sweep`) with a FROND of paired feathers down both "
               "sides (a `feathers` shape a side, five rows root to tip); three CLAWED FINGERS free at the wrist of the folded wing; feathered "
               "trousers and clawed toes. Matte black (Carney et al. 2012), dark brown below; brown and grey-black pale-throated coats. Written "
               "whole by its script; nothing patches it after.")
save("dinosaurs/archaeopteryx", d)
index("creatures/dinosaurs/archaeopteryx", "creatures/dinosaurs/")
check(["creatures/dinosaurs/archaeopteryx"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/archaeopteryx", "archaeopteryx", sys.argv[sys.argv.index("--shot") + 1], head=((hx + 0.03) * S, hy * S, 0.09))
