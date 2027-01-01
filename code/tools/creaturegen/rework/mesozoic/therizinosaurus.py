# THERIZINOSAURUS CHELONIFORMIS (2026-12-21, rework/mesozoic/therizinosaurus.py) -- the "scythe lizard" of the latest
# Cretaceous Gobi, the strangest theropod: ~9 m, a plant-eater -- a POT-BELLIED body carried upright (~35 deg) on short
# stout four-toed legs, a fairly short thick S-curved NECK, a SMALL HEAD with a toothless beak, long arms ending in the HUGE HAND CLAWS (the
# longest ~1 m), a short tail; feathered (therizinosaurs kept down and quills). Built on the ostrich (dozen/dlib.py
# load): its plumage kept, its legs made short and stout, its torso pitched up (mlib.py tilt), its belly a big pot, a
# short thick neck, long arms holding three great curved claws (`horn`s) forward, a shaggy feathered tail (mlib.py tail_fringe), scaled 2.3.
# Writes assets/creatures/dinosaurs/therizinosaurus.json whole.
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mlib import *

S = 2.3
d = load("birds/ostrich")
d["name"] = "therizinosaurus"
d.pop("variants", None)
P = {p["id"]: p for p in d["parts"]}
# ---- 0. SHORT STOUT LEGS: the shank and the foot bones 0.62x, the bird lowered by what they lose (DL), thick bones
FL = 0.62
t0, f0 = P["tarsL"]["pos"][1], P["footL"]["pos"][1]
DL = -(t0 + f0) * (FL - 1)      # (negative: down)
for k in ("tarsL", "tarsR", "footL", "footR"): P[k]["pos"] = [P[k]["pos"][0], P[k]["pos"][1] * FL, P[k]["pos"][2]]
P["body"]["pos"][1] += DL
LEG = r"^(tibia|ankle|tarsus|toe\w*|claw\w*)$"
for q in shapes(d):
    if re.search(LEG, q["id"]): continue
    if q["type"] == "feathers": continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = [q[k][0], q[k][1] + DL, q[k][2]]
    if "pts" in q: q["pts"] = [[p[0], p[1] + DL] + p[2:] for p in q["pts"]]
feathers_move(d, 0, DL, 0)
for k in ("at", "from"): d["sculpt"]["eyes"][k][1] += DL
hipY = 1.0831 + DL; ankY = 1.0831 + DL + t0 * FL
tb = shape(d, "tibia"); tb["a"][1] = hipY; tb["b"][1] = ankY; tb["ra"] *= 2.3; tb["rb"] *= 2.1
shape(d, "ankle")["c"][1] = ankY; grow(d, "ankle", 1.8)
ts = shape(d, "tarsus"); ts["a"][1] = ankY; ts["ra"] *= 2.0; ts["rb"] *= 2.0
grow(d, "thigh", 1.35, 1.1, 1.3)
for q in shapes(d):
    if q["id"].startswith("toe") and "ra" in q: q["ra"] *= 1.5; q["rb"] *= 1.5
# ---- 1. the POT BELLY: a deep round gut hanging forward of the hips, the chest broad
grow(d, "trunk", 1.15, 1.3, 1.35); grow(d, "breast", 1.25, 1.25, 1.35)
grow(d, "belly", 1.45, 1.9, 1.6); move(d, "belly", 0.08, -0.12, 0)
grow(d, "vent", 1.3, 1.3, 1.4); grow(d, "back", 1.1, 1.1, 1.3)
# ---- 2. the TORSO UPRIGHT: everything above the legs pitched 27 deg more nose-up (the trunk ~35 deg) about the hips, a
# shaggy coat over the body; then a SHORT, THICK, S-CURVED NECK (0.6 of the ostrich's) and the small head moved to its end
drop(d, r"^(neck)$")
B0 = list(P["body"]["pos"])                               # (the body bone's world origin)
HIP = [0.02, 1.0831 + DL]
R = tilt(d, HIP, 27, skip=LEG + r"|^(thigh)$")
for k in ("wingL", "wingR"):
    o = P[k]["pos"]; w = R([B0[0] + o[0], B0[1] + o[1]]); P[k]["pos"] = [round(w[0] - B0[0], 4), round(w[1] - B0[1], 4), o[2]]
for i in ("trunk", "breast", "belly", "back", "rump", "vent"): shape(d, i)["pat"] = "shag"
root = R([0.34, 1.4081 + DL])                             # (the neck's root, where the tilt put it)
dN = [0.1, 0.4]; dH = [0.18, 0.3]                         # (neck -> neck2 -> head: up, a little forward, then the head forward)
headW = [root[0] + dN[0] + dH[0], root[1] + dN[1] + dH[1]]
oldHead = R([0.59, 2.5381 + DL])                          # (the skull, after the tilt)
P["neck"]["pos"] = [round(root[0] - B0[0], 4), round(root[1] - B0[1], 4), 0.0]
P["neck2"]["pos"] = [dN[0], dN[1], 0.0]
P["head"]["pos"] = [dH[0], dH[1], 0.0]
mv = [headW[0] - oldHead[0], headW[1] - oldHead[1]]
for q in shapes(d):
    if q.get("bone") != "head": continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = [q[k][0] + mv[0], q[k][1] + mv[1], q[k][2]]
    if "pts" in q: q["pts"] = [[p[0] + mv[0], p[1] + mv[1]] + p[2:] for p in q["pts"]]
    if q.get("type") in ("ell", "box"): q["rot"] = [0, 0, (q.get("rot") or [0, 0, 0])[2] - 27]   # (the head level again)
for k in ("at", "from"): d["sculpt"]["eyes"][k] = [d["sculpt"]["eyes"][k][0] + mv[0], d["sculpt"]["eyes"][k][1] + mv[1], d["sculpt"]["eyes"][k][2]]
# (the head's shapes were pitched with the body: level them back about the skull)
hc = headW; a = math.radians(-27); ca, sa = math.cos(a), math.sin(a)
Rh = lambda p: [round(hc[0] + (p[0] - hc[0]) * ca - (p[1] - hc[1]) * sa, 5), round(hc[1] + (p[0] - hc[0]) * sa + (p[1] - hc[1]) * ca, 5)] + list(p[2:])
for q in shapes(d):
    if q.get("bone") != "head": continue
    for k in ("c", "a", "b"):
        if isinstance(q.get(k), list): q[k] = Rh(q[k])
    if "pts" in q: q["pts"] = [Rh(p) for p in q["pts"]]
for k in ("at", "from"): d["sculpt"]["eyes"][k] = Rh(d["sculpt"]["eyes"][k])
n0, n1 = root, [root[0] + dN[0], root[1] + dN[1]]
d["sculpt"]["shape"].append({"id": "neck", "type": "sweep", "bones": ["neck", "neck2"], "k": 0.05, "color": "@neck", "pat": "shag",
                             "pts": [[n0[0] - 0.04, n0[1] - 0.06, 0, 0.21], [n0[0] + 0.1, n0[1] + 0.16, 0, 0.17], [n1[0] - 0.01, n1[1] + 0.02, 0, 0.14],
                                     [n1[0] + 0.05, n1[1] + 0.2, 0, 0.115], [headW[0] - 0.07, headW[1] - 0.01, 0, 0.09]]})
ru = shape(d, "ruff"); ru["c"] = [root[0], root[1] + 0.02, 0]; grow(d, "ruff", 1.6, 1.4, 1.5)
for i in ("upperBill", "lowerBill"):
    q = shape(d, i); x0 = q["pts"][0][0]
    q["pts"] = [[x0 + (p[0] - x0) * 0.8, p[1]] + p[2:3] + [p[3] * 1.15] + p[4:] for p in q["pts"]]
# ---- 3. the tail: the ostrich's plumes out, a short stiff tail with a feather fringe
drop(d, r"^(tail|tuft|hemA|hemB)$")   # (and the ostrich's hanging flank plumes: they poke out under the pot belly)
T0 = R([-0.36, 1.27 + DL]); TL = 1.25; TA = math.radians(-24)
tu = [-math.cos(TA), math.sin(TA)]
tp = lambda s: [round(T0[0] + tu[0] * s, 4), round(T0[1] + tu[1] * s, 4)]
P["tail"]["rot"] = [0, 0, 90 - math.degrees(TA)]
P["tail"]["pos"] = [round(T0[0] - B0[0], 4), round(T0[1] - B0[1], 4), 0.0]
d["sculpt"]["shape"].append({"id": "tailBone", "type": "sweep", "bones": ["tail"], "end": "point", "k": 0.04, "color": "@back", "pat": "shag",
                             "pts": [tp(-0.05) + [0.0, 0.22], tp(0.35) + [0.0, 0.14], tp(0.8) + [0.0, 0.07], tp(TL) + [0.0, 0.015]]})
d["sculpt"]["shape"] += tail_fringe("tailFeather", tp, TL, [(0.15, 0.22, 0.05), (0.5, 0.28, 0.055), (0.85, 0.28, 0.055), (TL - 0.02, 0.24, 0.05)], color="@tail", tip="@tailTip", n=10, bone="tail", droop=0.4)
# ---- 4. the ARMS and the great CLAWS: from the (tilted) shoulder each arm reaches down and forward, the forearm held
# out ahead, three long claws (the longest ~0.45 here, ~1 m at life size) pointing forward and curving down
SH = R([0.22, 1.25 + DL]) + [0.3]
EL = [SH[0] + 0.14, SH[1] - 0.22, 0.36]; WR = [EL[0] + 0.26, EL[1] - 0.02, 0.33]
arm = [{"id": "upperArm", "type": "cone", "a": SH, "b": EL, "ra": 0.08, "rb": 0.055},
       {"id": "foreArm", "type": "cone", "a": EL, "b": WR, "ra": 0.055, "rb": 0.042},
       {"id": "hand", "type": "ell", "c": [WR[0] + 0.03, WR[1], WR[2]], "r": [0.065, 0.04, 0.05]}]
for q in arm: q.update({"bone": "wingL", "k": 0.03, "color": "@arm", "mirror": True, "pat": "shag"})
d["sculpt"]["shape"] += arm
for j, (dz, L) in enumerate(((-0.035, 0.38), (0.0, 0.45), (0.035, 0.32))):
    b = [WR[0] + 0.07, WR[1], WR[2] + dz]
    pts = []
    for k in range(7):
        t = k / 6; a = math.radians(-8 - 72 * t)          # (forward, then curving down)
        if k == 0: x, y = b[0], b[1]
        else: x, y = pts[-1][0] + math.cos(a) * L / 6, pts[-1][1] + math.sin(a) * L / 6
        pts.append([round(x, 4), round(y, 4), b[2], round(0.022 * (1 - t) ** 0.8, 4) if k < 6 else 0.0])
    d["sculpt"]["shape"].append({"id": f"bigClaw{j}", "type": "horn", "bone": "wingL", "mirror": True, "color": "@claw", "tip": "@clawTip", "tipAt": 0.5,
                                 "aspect": 1.6, "up": [0, 1, 0], "pts": pts, "fair": {"r": 0.01, "skin": 0.3}})
# ---- 4b. a SHAGGY COAT: the ostrich's hanging wing plumes (they hung under the belly once pitched) out; strips of
# shaggy feathers down each flank (rows where rays from the side meet the body, each feather back and down) and a
# trailing fringe along each forearm
drop(d, r"^(plumeA|plumeB|pcov)$")
def strip(id, pts, L, w, n, color, tip, seed):
    rows = [{"at": [round(v, 4) for v in p], "to": [round(p[0] - L * 0.45, 4), round(p[1] - L * 0.85, 4), round(p[2] + math.copysign(L * 0.25, p[2]), 4)], "w": w, "up": [0.0, 0.0, 1.0]} for p in pts]
    return {"id": id, "type": "feathers", "rows": rows, "n": n, "outline": "round", "up": [0.0, 0.0, 1.0], "camber": 0.05, "curve": -0.1,
            "seed": seed, "color": color, "tip": tip, "jitter": 0.3, "vary": 0.3}
coat = []
for j, dy in enumerate((0.2, 0.0, -0.2)):
    for side, sg in (("L", 1), ("R", -1)):
        rays = [[R([sx, 1.25 + DL + dy]) + [0.0], R([sx, 1.25 + DL + dy]) + [sg * 2.0]] for sx in (0.3, 0.1, -0.1, -0.3)]
        rays = [[r[1], r[0]] for r in rays]                 # (from outside in)
        hits = [h for h in probe_rays(d, rays) if h]
        if len(hits) >= 2: coat.append(strip(f"coat{j}{side}", hits, 0.26 - 0.03 * j, 0.07, 9, "@back" if j < 2 else "@under", "@tailTip", 30 + j * 2 + (sg < 0)))
for side, sg in (("L", 1), ("R", -1)):
    coat.append(strip(f"armFringe{side}", [[EL[0], EL[1], sg * EL[2]], [(EL[0] + WR[0]) / 2, (EL[1] + WR[1]) / 2, sg * (EL[2] + WR[2]) / 2], [WR[0], WR[1], sg * WR[2]]],
                      0.3, 0.07, 8, "@sec", "@secTip", 40 + (sg < 0)))
    coat[-1]["rows"] = [dict(r, bone="wingL" if sg > 0 else "wingR") for r in coat[-1]["rows"]]
# a mane down the back of the neck (each side: rows just behind the neck's axis, feathers back and down)
npts = shape(d, "neck")["pts"]
for side, sg in (("L", 1), ("R", -1)):
    rows = [[p[0] - p[3] * 0.7, p[1], sg * p[3] * 0.6] for p in npts[1:]]
    coat.append(strip(f"mane{side}", rows, 0.2, 0.06, 10, "@neck", "@crown", 50 + (sg < 0)))
    coat[-1]["rows"] = [dict(r, bone="neck2" if r["at"][1] > n1[1] else "neck") for r in coat[-1]["rows"]]
d["sculpt"]["shape"] += coat
# ---- 5. colours, size
d["colors"].update({"back": "#4a3e30", "under": "#8a7a62", "rump": "#4a3e30", "vent": "#7a6a52", "neck": "#6a5a44", "head": "#6e5e48", "crown": "#3e3226", "cheek": "#7a6a52",
                    "throat": "#a8987a", "bill": "#2e2822", "billLo": "#2e2822", "thigh": "#5a4c3a", "leg": "#5a5040", "tail": "#4a3e30", "tailTip": "#2e261e",
                    "cov": "#3e3226", "covTip": "#4a3e30", "gcov": "#3e3226", "gcovTip": "#5a4c3a", "sec": "#5a4c3a", "secTip": "#2e261e", "prim": "#5a4c3a", "primTip": "#2a2018",
                    "wpad": "#3e3226", "collar": "#6a5a44", "tert": "#5a4c3a", "tertTip": "#2e261e", "arm": "#5a4c3a", "claw": "#cfc3a8", "clawTip": "#3a3026", "eye": "#3a2810"})
d["coats"] = [{"name": "dark brown"}, {"name": "dark brown"},
              {"name": "grey, pale neck", "colors": {"back": "#4a4a48", "rump": "#4a4a48", "neck": "#9a9890", "head": "#8a8880", "cheek": "#9a9890", "under": "#8a8a84", "tail": "#4a4a48",
                                                    "cov": "#3a3a38", "sec": "#5a5a56", "prim": "#5a5a56", "tert": "#5a5a56", "collar": "#9a9890", "thigh": "#5a5a56", "arm": "#5a5a56"}},
              {"name": "rufous", "colors": {"back": "#6a3e22", "rump": "#6a3e22", "neck": "#8a5a36", "head": "#8a5a36", "cheek": "#9a6a44", "tail": "#6a3e22", "cov": "#4e2c18",
                                            "sec": "#7a4a2a", "prim": "#7a4a2a", "tert": "#7a4a2a", "collar": "#8a5a36", "thigh": "#6a4024", "arm": "#7a4a2a"}}]
d["flags"] = {"print": "bird", "shy": 2}
d["mount"] = {"h": 3.0, "speed": 1.2}
scale_def(d, S)
d["_about"] = ("THERIZINOSAURUS CHELONIFORMIS (2026-12-21, code/tools/creaturegen/rework/mesozoic/therizinosaurus.py) -- EXTINCT: a therizinosaur, a "
               "plant-eating theropod of the Late Cretaceous Gobi of Mongolia (Nemegt Formation, Maastrichtian, ~70 million years ago). ~9 m. "
               "Built on the ostrich (scaled 2.3) and made its own: a shaggy POT-BELLIED torso carried upright (~35 deg) on SHORT STOUT legs "
               "(shanks and feet 0.62x, the bones twice as thick), a short thick S-curved shaggy NECK, a SMALL HEAD with a short deep toothless "
               "beak, long feathered arms holding the HUGE CURVED HAND CLAWS (`horn`s; the longest ~1 m) forward, a tail fringed with feathers; the ostrich's plumage "
               "for its feathers. Dark brown; grey pale-necked and rufous coats. Written whole by its script; nothing patches it after.")
save("dinosaurs/therizinosaurus", d)
index("creatures/dinosaurs/therizinosaurus", "creatures/dinosaurs/")
check(["creatures/dinosaurs/therizinosaurus"])
if "--shot" in sys.argv: shot("creatures/dinosaurs/therizinosaurus", "therizinosaurus", sys.argv[sys.argv.index("--shot") + 1], head=(headW[0] * S, headW[1] * S, 1.0))
